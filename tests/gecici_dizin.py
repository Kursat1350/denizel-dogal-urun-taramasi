"""Testin yazacagi GECICI dizin gercekten gecici mi? (A46)

NEDEN VAR
---------
Her test paketi kendi gecici kokunu disaridan aliyor (`sys.argv[2]`) ve
oraya bol bol yaziyor: sahte kosum agaclari, sahte defterler, sahte
sonuc tablolari. `tests/hepsini_kostur.py` oraya her zaman
`tempfile.mkdtemp()` veriyor, yani normalde sorun yok. Ama bir sueti ELLE
cagirirken argumani yanlis sirada yazmak kolay:

    py -3 tests/test_asama7.py src .        # <-- argv[2] DEPO KOKU

Bu cagri sessizce calisiyor ve "GECTI" diyordu. 23 Aralik 2026'da sahte
bir kok uzerinde olculdu; depo kokune verilseydi olacaklar:

  * `notebooks/BASLA.ipynb` SILINIYOR (test_asama7.py icindeki
    `nb.unlink()`; "defter yoksa ne oluyor" durumunu sinamak icin).
    O dosya depoda IZLENEN gercek bir defter.
  * `egfr/` agaci sahte bir kosumla doluyor: `egfr/logs/*_summary.json`,
    `egfr/site/index.html`, `egfr/site/veri.json`. Gercek depoda bunlar
    YAYINLANAN sitenin kaynagi; sahte 21 molekulluk fikstur onlarin
    uzerine yazardi ve `kapak.py` o sahte veriyi `docs/`e tasirdi.
  * `bin/`, `input/`, `nb_satir_sonu/` klasorleri aciliyor ve kaliyor.

Hicbiri hata vermiyordu. Testin kendisi de geciyordu (cikis 0), cunku
test acisindan her sey beklendigi gibi olmustu -- yalnizca YANLIS YERDE.

SECIM: SESSIZCE DUZELTMEK DEGIL, REDDETMEK
------------------------------------------
"Verilen yol depo koku ise kendi gecici dizinimi acarim" da olurdu. Ama o
zaman yanlis cagri calismaya devam eder, kimse yanlis yazdigini ogrenmez
ve bir dahaki sefere koruma konmamis baska bir yerde ayni sey olur.
Yanlis cagriyi yuzune soylemek daha iyi: paket koSMUYOR, ne yazildigini
ve dogrusunu yaziyor.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Bir dizinin "proje calisma kopyasi" oldugunu soyleyen isaretler. `.git`
# tek basina yetiyor; otekiler depo .git'siz kopyalandiginda (zip indirme,
# Colab) yakalamak icin.
ISARETLER = ("DEVAM.md", "DUZELTILECEKLER.md", "CLAUDE.md")

# Kac basamak yukari bakiliyor. Gecici dizin genelde kokun ta kendisi ya
# da bir iki alt klasoru; 6 basamak fazlasiyla yetiyor ve dosya sisteminin
# tepesine kadar tirmanmayi onluyor.
EN_FAZLA_BASAMAK = 6


def proje_kopyasi_mi(yol: Path) -> bool:
    """Bu dizinin KENDISI bir proje calisma kopyasi mi?"""
    if (yol / ".git").exists():
        return True
    return any((yol / ad).is_file() for ad in ISARETLER)


def iceren_proje(yol: Path) -> Path | None:
    """`yol` hangi proje kopyasinin icinde? Yoksa None.

    Yolun KENDISI de sayiliyor: en sik hata zaten gecici dizin diye depo
    kokunu vermek.
    """
    bakilan = yol
    for _ in range(EN_FAZLA_BASAMAK + 1):
        if proje_kopyasi_mi(bakilan):
            return bakilan
        if bakilan.parent == bakilan:        # dosya sisteminin tepesi
            return None
        bakilan = bakilan.parent
    return None


def dogrula(yol, *, cagiran: str = "", cikis: int = 2) -> Path:
    """Gecici dizini dogrula ve cozulmus halini dondur.

    Proje kopyasinin ICINDE bir yere isaret ediyorsa YAZMADAN cikar:
    dizini acmaz, dosya yaratmaz, hicbir seyi silmez.
    """
    cozulmus = Path(yol).resolve()
    proje = iceren_proje(cozulmus)
    if proje is None:
        return cozulmus

    ad = cagiran or Path(sys.argv[0]).name or "bu test"
    nerede = ("DEPO KOKUNUN KENDISI" if cozulmus == proje
              else f"depo kokunun icinde ({proje})")
    print(
        f"\nHATA: {ad} gecici dizin olarak depo icini aldi.\n"
        f"  verilen : {cozulmus}\n"
        f"  bu yol  : {nerede}\n"
        f"\n"
        f"  Bu testler verilen dizine sahte kosum agaclari yaziyor ve\n"
        f"  bazilari oradaki dosyalari SILIYOR (ornegin test_asama7.py\n"
        f"  notebooks/BASLA.ipynb dosyasini siler). Depo icine\n"
        f"  yazilsaydi izlenen dosyalar bozulurdu, o yuzden hicbir sey\n"
        f"  yazilmadan durduruldu.\n"
        f"\n"
        f"  Dogrusu, butun paketi kostur (kendi gecici dizinini acar):\n"
        f"      py -3 tests/hepsini_kostur.py\n"
        f"  Ya da tek sueti gercek bir gecici dizinle cagir:\n"
        f"      py -3 tests/{ad} <proje_koku> \"$(mktemp -d)\"\n",
        file=sys.stderr)
    raise SystemExit(cikis)
