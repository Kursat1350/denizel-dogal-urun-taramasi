#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kismi_kayit.py — YARIM KALAN IS DISKTE DURSUN.

NEDEN VAR (DUZELTILECEKLER A38 madde 12). Arat, Colab'in is bitmeden
oturumu kapattigini gozledi. Colab SSS'si boyle bir kapanmanin olabilecegini
soyluyor ama olcutleri yayimlamiyor; yani KAPANMAYI ONLEYEMIYORUZ. Yapilacak
tek saglam sey, kapanmanin BEDELINI kucultmek: kapanirsa bir asamanin
tamami degil, son birkac ligand kaybolsun.

ONCESI. Asama 4 (Vina) ligand basina dayanikliydi: her tamamlanan poz
`docking/poses/` icine yaziliyor ve bir sonraki kosu onu yeniden
hesaplamiyordu. Asama 5 (GNINA + PLIP) BOYLE DEGILDI: 50'lik parcalar
halinde kosuyor, hicbir ara sonuc yazilmiyordu. Oturum son parcada
kapandiginda butun CNN yeniden puanlamasi bastan yapiliyordu.

BU MODUL IKI SEY YAPAR.

  1. GUNLUK (`Gunluk`): bir asamanin PARCA PARCA urettigi satirlari diske
     yazar ve sonraki kosuda geri okur. Her parca kendi dosyasinda durur;
     bir dosyanin bozulmasi otekileri goturmez.
  2. KISMI TABLO (`kismi_yaz`): o ana kadarki satirlari, kullanicinin
     indirebilecegi gercek bir CSV olarak yazar. "Tamamlandi" demeden once
     de elinde bir tablo olsun diye.

DAMGA — SESSIZ YANLIS SONUCUN ONU. Bir gunluk kaydi, YALNIZCA onu ureten
ayarlar birebir ayniysa geri kullanilir. Damgaya hesabin sonucunu
degistirecek her sey girer (reseptor dosyasinin ozeti, puanlama secenekleri,
tohum, parcadaki ligand kimlikleri). Ayar degisirse damga tutmaz, kayit YOK
sayilir ve hesap yeniden yapilir. Eski bir kayitla yeni bir ayari
karistirmak, kaybedilen zamandan cok daha kotudur: kimsenin fark etmeyecegi
yanlis bir sayi uretir.

ATOMIK YAZMA. Her dosya once `.gecici` adiyla yazilir, sonra `os.replace`
ile yerine konur. Sebep dogrudan bu maddedir: oturum tam yazarken kapanirsa
yarim bir JSON dosyasi kalmaz. Yarim dosya, hic dosya olmamasindan kotudur.

ANAHTAR DENETIMI. Gunluk anahtari dosya adi olarak kullanildigi icin dar bir
beyaz listeden geciyor (harf, rakam, `_`, `-`, `.`; `..` yok). Anahtarlar bu
projede kod tarafindan uretiliyor, ama ligand kimligi kullanicinin yukledigi
dosyadan geliyor: yani disaridan gelen bir metin dosya adina donusuyor.
Beyaz liste tam da bunun icin.

YAPILMAYAN. Oturumu "canli tutan" sahte etkinlik, otomatik tiklama gibi
hileler bu projede YOK ve olmayacak (A38 madde 12-e). Google boyle bir yol
vermiyor; ucretsiz katmanin sinirlarini dolanmaya calismak oturumun
sonlandirilmasina yol acabilir. Cozum kapanmayi engellemek degil, kapanmaya
DAYANMAK.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

# Gunluk bicimi degisirse BUNU ARTIR: eski kayitlar o an gecersizlesir.
GUNLUK_SURUMU = 1

# Gunlukler buranin altinda durur: <hedef kok>/docking/yarim/<ad>/
YARIM_KLASOR = "yarim"

# Anahtar dosya adi olacak; liste bilerek DAR.
# DIKKAT: kalip `$` ile DEGIL `\Z` ile bitiyor. Python'da `$`, dizenin
# sonundaki tek bir satir sonundan ONCE de eslesir; yani "ad\n" gecerli
# sayilirdi ve dosya adina satir sonu girerdi.
ANAHTAR_KALIBI = re.compile(r"\A[A-Za-z0-9][A-Za-z0-9_.-]{0,79}\Z")


def anahtar_gecerli(anahtar: str) -> bool:
    """Bu anahtar dosya adi olarak yazilabilir mi.

    Tek bir 'hayir' sebebi yeter; burada gevsetme yok. `..` ve uzanti
    oyunlari kaliba takilir, ayrica `..` ayrica elenir.
    """
    a = str(anahtar)
    if not ANAHTAR_KALIBI.match(a):
        return False
    return ".." not in a


def ozet(*parcalar: Any) -> str:
    """Verilen parcalardan kisa ve kararli bir ozet (damga) uretir.

    Saf fonksiyon: ayni girdi her zaman ayni ciktiyi verir, diske dokunmaz.
    """
    h = hashlib.sha256()
    h.update(f"v{GUNLUK_SURUMU}".encode("utf-8"))
    for p in parcalar:
        h.update(b"\x1f")
        h.update(str(p).encode("utf-8", "replace"))
    return h.hexdigest()[:32]


def dosya_ozeti(yol: Path) -> str:
    """Bir dosyanin icerik ozeti; yoksa 'yok'.

    Reseptor dosyasi degisirse GNINA skorlari da degisir — damgaya adi
    degil ICERIGI giriyor, cunku ayni adli iki reseptor ayni dosya demek
    degil.
    """
    try:
        h = hashlib.sha256()
        with open(yol, "rb") as f:
            for blok in iter(lambda: f.read(1 << 20), b""):
                h.update(blok)
        return h.hexdigest()[:32]
    except OSError:
        return "yok"


def _atomik_yaz(yol: Path, metin: str) -> None:
    gecici = yol.with_suffix(yol.suffix + ".gecici")
    gecici.parent.mkdir(parents=True, exist_ok=True)
    with open(gecici, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)
        f.flush()
        os.fsync(f.fileno())
    os.replace(gecici, yol)


# Baska moduller de atomik yazmak istiyor (ornek: src/hiz_kaydi.py).
# Ayni isi ikinci kez yazmak yerine ayni fonksiyon paylasiliyor; alt
# cizgili ad, bu dosyanin kendi cagrilari bozulmasin diye duruyor.
atomik_yaz = _atomik_yaz


class Gunluk:
    """Bir asamanin parca parca urettigi satirlari diske yazar ve geri okur.

    Kullanim:
        g = Gunluk("gnina", damga)
        if g.var_mi("parca_000"): satirlar = g.oku("parca_000")
        else: ...hesapla...; g.yaz("parca_000", satirlar)
    """

    def __init__(self, ad: str, damga: str, kok: Optional[Path] = None) -> None:
        if not anahtar_gecerli(ad):
            raise ValueError(f"gunluk adi gecersiz: {ad!r}")
        taban = Path(kok) if kok is not None else config.DOCKING_DIR
        self.ad = ad
        self.damga = str(damga)
        self.dizin = taban / YARIM_KLASOR / ad
        # Damgasi tutmayan kayitlar sayiliyor: kullaniciya "ayar degisti,
        # bu is yeniden yapiliyor" diyebilmek icin.
        self.bayat = 0
        self.bozuk = 0

    # -- yol ---------------------------------------------------------------
    def _yol(self, anahtar: str) -> Path:
        if not anahtar_gecerli(anahtar):
            raise ValueError(f"gunluk anahtari gecersiz: {anahtar!r}")
        return self.dizin / f"{anahtar}.json"

    # -- okuma -------------------------------------------------------------
    def oku(self, anahtar: str) -> Optional[List[Dict[str, Any]]]:
        """Kayitli satirlar; kayit yoksa, damga tutmazsa ya da dosya
        bozuksa None (o zaman hesap normal yolla yapilir)."""
        yol = self._yol(anahtar)
        if not yol.is_file():
            return None
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.bozuk += 1
            return None
        if not isinstance(veri, dict):
            self.bozuk += 1
            return None
        if int(veri.get("surum", 0)) != GUNLUK_SURUMU:
            self.bayat += 1
            return None
        if str(veri.get("damga", "")) != self.damga:
            self.bayat += 1
            return None
        satirlar = veri.get("satirlar")
        if not isinstance(satirlar, list):
            self.bozuk += 1
            return None
        return [s for s in satirlar if isinstance(s, dict)]

    def var_mi(self, anahtar: str) -> bool:
        return self.oku(anahtar) is not None

    def kayitli(self) -> List[str]:
        """Damgasi TUTAN kayitlarin anahtarlari, sirali."""
        if not self.dizin.is_dir():
            return []
        out: List[str] = []
        for p in sorted(self.dizin.glob("*.json")):
            ad = p.stem
            if anahtar_gecerli(ad) and self.oku(ad) is not None:
                out.append(ad)
        return out

    # -- yazma -------------------------------------------------------------
    def yaz(self, anahtar: str, satirlar: Iterable[Dict[str, Any]]) -> None:
        yol = self._yol(anahtar)
        govde = {"surum": GUNLUK_SURUMU, "damga": self.damga,
                 "anahtar": anahtar, "satirlar": list(satirlar)}
        _atomik_yaz(yol, json.dumps(govde, ensure_ascii=False, default=str))

    def sil(self) -> int:
        """Butun kayitlari siler; silinen dosya sayisini dondurur.

        Asama bastan basliyorsa ve damga degistiyse eski kayitlar zaten yok
        sayilir; bu, diski bosaltmak icin.
        """
        if not self.dizin.is_dir():
            return 0
        n = 0
        for p in list(self.dizin.glob("*.json")) + list(self.dizin.glob("*.gecici")):
            try:
                p.unlink()
                n += 1
            except OSError:
                pass
        return n


def kismi_yaz(satirlar: Sequence[Dict[str, Any]], yol: Path,
              kolonlar: Optional[Sequence[str]] = None) -> Optional[Path]:
    """O ana kadarki satirlari indirilebilir bir CSV olarak yazar.

    Bos liste gelirse DOSYA YAZILMAZ ve None doner: bos bir "kismi sonuc"
    dosyasi, kullaniciyi sonuc var sanip indirmeye yoneltir.

    Atomik yazilir: oturum tam bu sirada kapanirsa yarim satirli bir CSV
    kalmaz.
    """
    if not satirlar:
        return None
    import csv  # noqa: PLC0415
    import io  # noqa: PLC0415

    if kolonlar is None:
        gorulen: List[str] = []
        for s in satirlar:
            for k in s:
                if k not in gorulen:
                    gorulen.append(k)
        kolonlar = gorulen
    tampon = io.StringIO()
    yazici = csv.DictWriter(tampon, fieldnames=list(kolonlar),
                            extrasaction="ignore", lineterminator="\n")
    yazici.writeheader()
    for s in satirlar:
        yazici.writerow(s)
    _atomik_yaz(Path(yol), tampon.getvalue())
    return Path(yol)


def kapanma_notu(kalici: bool, ne_duruyor: str = "") -> str:
    """Oturum kapanirsa ne kaybolur — tek paragraf, sade dil.

    Bu metin iki yerde kullaniliyor (asama ciktisi ve arayuz karti); iki
    yerde iki ayri dogru olmasin diye tek kaynak burasi.
    """
    bas = ("Bu kosu yarim kalirsa: tamamlanan her parca diske yazildigi icin "
           "yeniden baslattiginda KALDIGI YERDEN surer, bastan baslamaz.")
    if ne_duruyor:
        bas += f" {ne_duruyor}"
    if kalici:
        return (bas + " Sonuclarin Google Drive'inda durdugu icin Colab "
                "oturumu kapansa bile dosyalar yerinde kalir.")
    return (bas + " AMA sonuclarin bu Colab oturumunun icinde duruyor: oturum "
            "kapanirsa dosyalarin da silinir. Uzun bir taramada arada bir "
            "'Devam paketini indir' dugmesine bas; o zip'i yeni bir oturumda "
            "geri yukleyince tarama kaldigi yerden surer.")
