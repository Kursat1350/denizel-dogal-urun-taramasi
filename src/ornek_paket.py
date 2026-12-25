# -*- coding: utf-8 -*-
"""Sitedeki "Örnek sonucu aç" düğmesinin açtığı paketi üretir (A61/4).

NEDEN VAR: `docs/hesapla.html` sayfasına ilk gelen kişi, bir iş bırakıp
Colab'da yarım saat beklemeden sonuç ekranının neye benzediğini
göremiyordu. Düğme, bitmiş GERÇEK bir koşumun paketini açıyor.

NEDEN AYRI BİR BETİK (elle ZIP'lemek yerine): paket, işçinin kendi
paketleme koduyla (`is_isci.sonuc_paketi`) hazırlanıyor. Böylece örnek,
kullanıcının gerçekten alacağı paketin AYNISI oluyor — elle toplanmış bir
klasör olsaydı, işçinin paketi değişince örnek sessizce ayrışırdı (A48).

NEDEN ŞİFRESİZ: bu paket herkese açık bir örnektir, sunucuya hiç uğramaz
ve bir anahtarı yoktur. Kullanıcının kendi paketi şifrelenir; sayfadaki
şerit bu farkı yazıyor.

TEK DEĞİŞİKLİK — DOSYA YOLLARI: gerçek bir paketin içindeki CSV'ler ve
günlükler, koşumun yapıldığı makinenin TAM YOLLARINI taşır
(`/mnt/c/Users/<ad>/...`, `/home/<ad>/...`). Bu paket herkese açık bir
sitede duracağı için o yollar `<yol-gizlendi>` ile değiştiriliyor.
SAYILARA DOKUNULMUYOR; sayfadaki şerit de bu tek değişikliği yazıyor.
Kullanıcının kendi paketinde böyle bir temizlik yoktur ve gerekmez:
o paket hiçbir yere gitmez.

Kullanım:
    python src/ornek_paket.py --hedef egfr
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Tuple

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "src"))

import is_isci  # noqa: E402

# Paketin yayinda durdugu yer. Sayfa (`hesapla.js` -> ORNEK_YOL) bu yolu
# ariyor; iki yerde ayri yazildigi icin test ikisinin ayni oldugunu
# denetliyor.
CIKTI = Path("docs") / "ornek" / "sonuc-paketi.zip"


# Mutlak yol deseni: Windows surucusu, WSL baglamasi, Linux/macOS ev
# klasoru. Yalnizca MUTLAK yollar eslesiyor; "results/x.csv" gibi goreli
# yollar oldugu gibi kaliyor (onlar paketin kendi ici duzeni).
# KUSUR (olculdu, 25 Aralik 2026): once desen `[A-Za-z]:[\\/]` yaziyordu
# ve bu, Windows surucu harfinin yani sira HER ADRESIN sema ayracini da
# yakaliyordu: "http://www.w3.org/2000/svg" icinde `p://...` esleserek
# "htt<yol-gizlendi>" kaliyordu. Sonucu: ornek paketteki 10 yapi ciziminin
# HEPSI bozuldu (SVG ad alani yok olunca tarayici resmi cizemez) ve
# site/index.html ile site/veri.json icindeki baglantilar kirildi --
# toplam 191 yerde 33'u adres kirilmasiydi.
#
# IKI KOSUL EKLENDI:
#   (?<![A-Za-z0-9])  surucu harfi tek harftir; "http" icindeki "p" gibi
#                     bir harfin ardindan gelen harf surucu olamaz.
#   (?!/)             Windows yolunda ":" den sonra tek bolu gelir;
#                     "://" her zaman bir adrestir.
# Tek basina her biri bu kusuru kapatiyor; ikisi birden duruyor cunku
# ikisi AYRI seyi soyluyor ve biri ileride gevsetilirse oteki tutar.
YOL_DESENI = re.compile(
    r"(?:(?<![A-Za-z0-9])[A-Za-z]:[\\/](?!/)"
    r"|/mnt/[a-z]/|/home/|/Users/)[^\s\"',;]*")
GIZLI = "<yol-gizlendi>"
# Icerigi temizlenmeyen dosyalar: resimlerde yol yok. SVG de buraya
# ALINDI -- metin olmasina ragmen: cizimleri RDKit molekulden uretiyor,
# icinde makine yolu YOK, ama ad alani adresleri VAR. Deseni gezdirmek
# kazanc getirmeyip kirilma riski tasiyordu; nitekim kirdi da.
IKILI_UZANTILAR = (".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".svg")


def yollari_gizle(bayt: bytes) -> Tuple[bytes, int]:
    """Metin icindeki MUTLAK yollari gizle; (yeni bayt, kac tane) dondur."""
    try:
        metin = bayt.decode("utf-8")
    except UnicodeDecodeError:
        return bayt, 0                      # cozulemiyorsa dokunma
    yeni, sayi = YOL_DESENI.subn(GIZLI, metin)
    return yeni.encode("utf-8"), sayi


def uret(kok: Path, hedef: str, cikti: Path) -> int:
    """`<kok>/<hedef>` kosumundan ornek paketi yaz, boyutunu dondur."""
    hedef_kok = kok / hedef
    if not (hedef_kok / "site" / "veri.json").is_file():
        raise SystemExit(
            f"{hedef_kok}/site/veri.json yok. Once 'python src/07_yayinla.py "
            f"--hedef {hedef}' calistir.")
    cikti.parent.mkdir(parents=True, exist_ok=True)
    # 1) Paketi ISCININ kendi koduyla topla (gecici dosyaya).
    #    Isci gunlukleri BILEREK disarida: yayina cikacak bir dosyada
    #    uretim makinesinin yollari ve kullanici adi gorunmesin.
    with tempfile.TemporaryDirectory() as gecici:
        ham = Path(gecici) / "ham.zip"
        is_isci.sonuc_paketi(hedef_kok, kok / "_yok_", ham)
        # 2) Metin dosyalarindaki mutlak yollari gizle.
        temizlenen = 0
        with zipfile.ZipFile(ham) as giris, \
                zipfile.ZipFile(cikti, "w", zipfile.ZIP_DEFLATED,
                                compresslevel=6) as c:
            for bilgi in giris.infolist():
                veri = giris.read(bilgi.filename)
                if not bilgi.filename.lower().endswith(IKILI_UZANTILAR):
                    veri, n = yollari_gizle(veri)
                    temizlenen += n
                c.writestr(bilgi.filename, veri)
        print(f"  yol gizlendi: {temizlenen} yerde")
    return cikti.stat().st_size


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--hedef", default="egfr", help="kosum klasoru (varsayilan: egfr)")
    a.add_argument("--kok", default=str(KOK), help="proje koku")
    a.add_argument("--cikti", default=None, help="yazilacak zip")
    n = a.parse_args()
    kok = Path(n.kok)
    cikti = Path(n.cikti) if n.cikti else kok / CIKTI
    boyut = uret(kok, n.hedef, cikti)
    print(f"yazildi: {cikti}  ({boyut / 1024:.1f} kB)")


if __name__ == "__main__":
    main()
