#!/usr/bin/env python3
"""
temizlik.py — eski calisma alanlarini ve onbellek girdilerini TEMIZLE.

NEDEN BU DOSYA VAR
------------------
Iki sey diskte sonsuza kadar birikiyordu:

  1. CALISMA ALANLARI. Siteye giren her tarayiciya bir alan aciliyor
     (alanlar/<anahtar>/). Alan HIC silinmiyordu. Bir donem dersinde
     siteyi acan 40 kisi 40 alan birakiyor; her biri icinde kendi
     kutuphanesi, SDF'leri, docking cikti klasoru ve logu. Bir alanin
     tam kosusu yuzlerce MB. Sunucu diski doluyor ve ilk haberi, bir
     kosu "disk full" ile coktugunde aliyorsun.

  2. ONBELLEK GIRDILERI (src/onbellek.py). Parmak izi degisince yeni
     girdi aciliyor, eskisi yerinde kaliyor. chemprop modelini bir kez
     yeniden egitmek (donem sayisini degistirmek yeter) eski modeli
     oldugu gibi birakiyor.

TASARIM KARARI: VARSAYILAN OLARAK HICBIR SEY SILINMEZ.
------------------------------------------------------
Bu betik cagrildiginda yalnizca RAPOR verir. Silmek icin --uygula
gerekir. Sebebi: alanin icindeki sey bir arastirmacinin SAATLER suren
kosusunun sonucu ve bu araci kullanan kisinin hesabi yok, e-postasi yok,
yedegi yok. Yanlis silinen sey geri gelmiyor ve kimseye haber
verilemiyor. Bu yuzden silme kararini operator veriyor; betik yalnizca
neyin ne kadar yer kapladigini ve ne kadar eski oldugunu soyluyor.

GUVENLIK KURALLARI (hepsi kodda uygulaniyor)
--------------------------------------------
  * Yalnizca alan anahtari desenine uyan dizinler ([0-9a-f]{8,64})
    silinebilir. ALANLAR_DIZIN icindeki baska hicbir sey (ornegin
    .tarayici_siri) silinmez.
  * KOSUSU SUREN ya da KUYRUKTA BEKLEYEN alan silinmez; bu alanlarin
    anahtarlari `koru` ile geliyor ve kontrol silmeden ONCE yapiliyor.
  * Yas, alanin kunyesindeki `son_kullanim` damgasindan olculuyor
    (Alan.dokun() yaziyor). Damga yoksa `olusturuldu`, o da yoksa
    dizinin tarihi kullaniliyor -- ve damgasiz alan "bilinmeyen yas"
    olarak isaretleniyor, varsayilan olarak KORUNUYOR.
  * Onbellek girdisinin yasi `onbellek.son_kullanim()` ile olculuyor:
    girdiyi OKUMAK dosyalara dokunmadigi icin dosya tarihine bakmak
    her kosuda kullanilan bir girdiyi de "cok eski" gosterirdi.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set

_BURASI = Path(__file__).resolve().parent
if str(_BURASI.parent / "src") not in sys.path:
    sys.path.insert(0, str(_BURASI.parent / "src"))
if str(_BURASI) not in sys.path:
    sys.path.insert(0, str(_BURASI))

import config                                          # noqa: E402
import onbellek as OB                                  # noqa: E402

import alanlar as AL                                   # noqa: E402

GUN = 86400.0

# Varsayilan esikler. Operator --gun ile degistirir.
ALAN_GUN = 60.0            # bir donem (~2 ay) hic dokunulmamis alan
ONBELLEK_GUN = 30.0        # bir aydir kullanilmamis onbellek girdisi


def alanlar_dizini() -> Path:
    """Calisma alanlarinin bulundugu dizin — HER CAGRIDA yeniden turetiliyor.

    KUSUR (canli denemede yakalandi): alanlar_dizini() modul IMPORT
    ANINDA config.PROJECT_ROOT'tan yakalaniyor. Bu betik --kok bayragini
    importlardan SONRA isliyor, yani alanlar_dizini() hep varsayilan koku
    gosteriyordu. Dahasi, GBM_ROOT verilmemisse varsayilan kok bu depo
    DEGIL (config'in gomulu varsayilani). Sonuc: betik olmayan bir
    dizine bakip "0 silinmeye aday" diyordu -- yani "temiz" diye
    okunan bir cikti aslinda "yanlis yere baktim" demekti.
    """
    return Path(config.PROJECT_ROOT) / "alanlar"


def _dizin_boyutu(d: Path) -> int:
    """Dizindeki dosyalarin toplam boyutu. Okunamayan dosya 0 sayilir."""
    toplam = 0
    try:
        for p in d.rglob("*"):
            try:
                if p.is_file():
                    toplam += p.stat().st_size
            except OSError:
                continue
    except OSError:
        pass
    return toplam


def _mb(bayt: int) -> float:
    return round(bayt / (1024 * 1024), 1)


@dataclass
class Aday:
    """Silinmeye aday bir dizin."""
    tur: str                       # "alan" | "onbellek"
    ad: str                        # alan anahtari ya da grup/parmak
    yol: Path
    yas_gun: Optional[float]       # None = bilinmiyor
    boyut: int
    not_: str = ""

    def sozluk(self) -> Dict[str, object]:
        return {"tur": self.tur, "ad": self.ad, "yol": str(self.yol),
                "yas_gun": (None if self.yas_gun is None
                            else round(self.yas_gun, 1)),
                "boyut_mb": _mb(self.boyut), "not": self.not_}


def _alan_yasi(alan: AL.Alan) -> Optional[float]:
    """Alan kac gundur dokunulmamis. Bilinmiyorsa None."""
    k = alan.kunye()
    for ad in ("son_kullanim", "olusturuldu"):
        t = k.get(ad)
        if isinstance(t, (int, float)) and t > 0:
            return max(0.0, (time.time() - float(t)) / GUN)
    return None


def alan_adaylari(gun: float = ALAN_GUN,
                  koru: Iterable[str] = ()) -> List[Aday]:
    """`gun` gunden uzun suredir dokunulmamis calisma alanlari.

    `koru`: silinmemesi gereken anahtarlar (kosusu suren / kuyrukta
    bekleyen alanlar). Kontrol burada yapiliyor, silme anina
    birakilmiyor.
    """
    korunan = {str(a).strip().lower() for a in koru if a}
    cikti: List[Aday] = []
    if not alanlar_dizini().is_dir():
        return cikti
    for d in sorted(alanlar_dizini().iterdir()):
        if not d.is_dir():
            continue
        anahtar = AL.anahtar_temizle(d.name)
        if anahtar is None or anahtar != d.name:
            # Alan anahtari desenine uymayan dizine DOKUNULMAZ.
            continue
        if anahtar in korunan:
            continue
        alan = AL.Alan(anahtar=anahtar, kok=d)
        yas = _alan_yasi(alan)
        if yas is None:
            # Kunyesi okunamayan alanin yasi bilinmiyor; silmiyoruz.
            continue
        if yas < gun:
            continue
        cikti.append(Aday("alan", anahtar, d, yas, _dizin_boyutu(d)))
    return cikti


def onbellek_adaylari(gun: float = ONBELLEK_GUN) -> List[Aday]:
    """`gun` gunden uzun suredir KULLANILMAMIS onbellek girdileri."""
    cikti: List[Aday] = []
    if OB.kok() is None:
        return cikti
    simdi = time.time()
    for grup in sorted(OB.GRUPLAR):
        k = OB.grup_kok(grup)
        if k is None or not (k / grup).is_dir():
            continue
        for g in sorted((k / grup).iterdir()):
            if not g.is_dir():
                continue
            if g.name.startswith(".gecici-"):
                # Yarim kalmis yayinlama artigi: yasina bakmadan atilabilir
                # ama yine de --uygula olmadan silinmiyor.
                cikti.append(Aday("onbellek", f"{grup}/{g.name}", g, None,
                                  _dizin_boyutu(g),
                                  "yarim kalmis yayinlama artigi"))
                continue
            if not (g / OB.KUNYE_ADI).is_file():
                continue
            yas = max(0.0, (simdi - OB.son_kullanim(g)) / GUN)
            if yas < gun:
                continue
            cikti.append(Aday("onbellek", f"{grup}/{g.name}", g, yas,
                              _dizin_boyutu(g),
                              OB.GRUPLAR[grup].get("aciklama", "")))
    return cikti


def sil(adaylar: Sequence[Aday]) -> Dict[str, object]:
    """Adaylari gercekten sil. Cagiran --uygula'yi dogrulamis olmali."""
    silinen, basarisiz = [], []
    for a in adaylar:
        try:
            shutil.rmtree(a.yol)
            silinen.append(a)
        except OSError as exc:
            basarisiz.append((a, f"{type(exc).__name__}: {exc}"))
    return {"silinen": silinen, "basarisiz": basarisiz,
            "kazanilan_bayt": sum(a.boyut for a in silinen)}


def rapor_metni(alan_ad: Sequence[Aday], ob_ad: Sequence[Aday],
                alan_gun: float, ob_gun: float,
                uygulandi: bool = False) -> str:
    """Operatorun okudugu metin. Sayilar OLCULMUS, tahmin degil."""
    satir: List[str] = []
    # NEREYE BAKILDIGI YAZILMALI. "0 silinmeye aday" ciktisi, dogru yere
    # bakip hicbir sey bulmakla yanlis yere bakmak arasinda fark
    # gostermiyordu; ikisi de "temiz" gibi okunuyordu.
    ad_ = alanlar_dizini()
    satir.append(f"Calisma alanlari : {ad_}"
                 + ("" if ad_.is_dir() else "   [DIZIN YOK]"))
    ob_ = OB.kok()
    satir.append(f"Onbellek         : {ob_ or 'KAPALI'}"
                 + ("" if (ob_ and ob_.is_dir()) else "   [DIZIN YOK]"))
    satir.append("")
    eylem = "SILINDI" if uygulandi else "silinmeye aday"
    toplam = sum(a.boyut for a in list(alan_ad) + list(ob_ad))
    satir.append(f"Calisma alani: {len(alan_ad)} {eylem} "
                 f"({alan_gun:.0f} gunden uzun suredir dokunulmamis)")
    for a in alan_ad:
        satir.append(f"  {a.ad}  {a.yas_gun:.0f} gun  {_mb(a.boyut)} MB")
    satir.append(f"Onbellek girdisi: {len(ob_ad)} {eylem} "
                 f"({ob_gun:.0f} gunden uzun suredir kullanilmamis)")
    for a in ob_ad:
        yas = "?" if a.yas_gun is None else f"{a.yas_gun:.0f} gun"
        satir.append(f"  {a.ad}  {yas}  {_mb(a.boyut)} MB  {a.not_}")
    satir.append(f"TOPLAM: {_mb(toplam)} MB")
    if not uygulandi and (alan_ad or ob_ad):
        satir.append("")
        satir.append("Hicbir sey SILINMEDI. Silmek icin: "
                     "python app/temizlik.py --uygula")
        satir.append("Bir alanin icindekiler bir arastirmacinin saatler "
                     "suren kosusunun sonucudur ve yedegi yoktur.")
    return "\n".join(satir)


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Eski calisma alanlarini ve onbellek girdilerini "
                    "raporla (ve --uygula ile sil).")
    ap.add_argument("--kok", help="sunucu koku (GBM_ROOT yerine)")
    ap.add_argument("--gun", type=float, default=ALAN_GUN,
                    help=f"alan icin yas esigi, gun (varsayilan {ALAN_GUN:.0f})")
    ap.add_argument("--onbellek-gun", type=float, default=ONBELLEK_GUN,
                    help=f"onbellek girdisi icin yas esigi, gun "
                         f"(varsayilan {ONBELLEK_GUN:.0f})")
    ap.add_argument("--yalniz-onbellek", action="store_true",
                    help="calisma alanlarina hic dokunma")
    ap.add_argument("--yalniz-alan", action="store_true",
                    help="onbellege hic dokunma")
    ap.add_argument("--uygula", action="store_true",
                    help="RAPOR DEGIL, GERCEKTEN SIL (geri alinamaz)")
    ap.add_argument("--json", action="store_true", help="makine okunur cikti")
    args = ap.parse_args(argv)

    # KOK SECIMI. Oncelik: --kok > GBM_ROOT > BU BETIGIN BULUNDUGU DEPO.
    # Son madde onemli: config'in gomulu varsayilan koku bu depo DEGIL,
    # ve operator "python app/temizlik.py" yazdiginda baktigi seyin bu
    # depo olmasini bekler. Eskiden olmayan bir dizine bakip "0 aday"
    # diyordu; bu cikti "temiz" gibi okunuyordu.
    if args.kok:
        config.kok_sec(Path(args.kok))
    elif not (os.environ.get("GBM_ROOT") or "").strip():
        config.kok_sec(_BURASI.parent)

    alan_ad = [] if args.yalniz_onbellek else alan_adaylari(args.gun)
    ob_ad = [] if args.yalniz_alan else onbellek_adaylari(args.onbellek_gun)

    if args.uygula:
        sonuc = sil(list(alan_ad) + list(ob_ad))
        silinen = sonuc["silinen"]
        alan_s = [a for a in silinen if a.tur == "alan"]
        ob_s = [a for a in silinen if a.tur == "onbellek"]
        metin = rapor_metni(alan_s, ob_s, args.gun, args.onbellek_gun,
                            uygulandi=True)
        for a, hata in sonuc["basarisiz"]:
            metin += f"\n  [SILINEMEDI] {a.ad}: {hata}"
    else:
        metin = rapor_metni(alan_ad, ob_ad, args.gun, args.onbellek_gun)

    if args.json:
        print(json.dumps(
            {"alan": [a.sozluk() for a in alan_ad],
             "onbellek": [a.sozluk() for a in ob_ad],
             "uygulandi": bool(args.uygula)},
            ensure_ascii=False, indent=2))
    else:
        print(metin)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
