"""Test icin: belirli bir SMILES'ta SONSUZA KADAR takilan gomme iscisi.

Ayri bir modulde olmasi sart: 'spawn' ile baslatilan alt surec fonksiyonu
ADIYLA (durdurucu.takil) cozuyor, yani modulu kendisi import ediyor.
Ana betikteki monkeypatch alt surece gecmez, bu modul gecer.

KUSUR (11 Aralik 2026, CI'nin ILK kosusunda yakalandi)
------------------------------------------------------
Eskiden `takil` gercek isciyi su sekilde cagiriyordu:

    import common as C
    return C._embed_worker(args)

Bu YALNIZCA 'spawn' ile dogru. Testin kendisi su yamayi yapiyor:

    C._embed_worker = durdurucu.takil

* spawn: alt surec `common`'i SIFIRDAN import eder, `_embed_worker` gercek
  iscidir, `takil` onu cagirir. Calisir.
* fork: alt surec ana surecin BELLEGINI miras alir, yani `_embed_worker`
  ZATEN `takil`'dir -> `takil` kendini cagirir, SONSUZ OZYINELEME.
  Dort molekulun hicbiri gomulmez (embedded=0) ve SDF bos kalir.

Windows'ta `os.fork` olmadigi icin test hep 'spawn' kosuyordu ve bu yol
HIC SINANMAMISTI. Linux'ta (CI ve asil kosum ortami WSL) 'fork' secilince
cikti. Not: kusur TESTIN kendisinde, boru hattinda degil --
`embed_dataframe`'in fork yolu dogru calisiyor.

Duzeltme: gercek isciye IMPORT ANINDA, yani yama yapilmadan once
baglaniyoruz. Fork ile miras alinan sey artik gercek isci.
"""
import time

import common as _C

# IMPORT ANINDA yakalaniyor: bu satir, testteki
# `C._embed_worker = durdurucu.takil` yamasindan ONCE kosar (yama bu
# modulu import etmeden yapilamaz). Fork ile alt surece bu deger gecer.
_GERCEK_ISCI = _C._embed_worker

TAKILAN_SMILES = "CCCCCCCCO"


def takil(args):
    smi = args[0]
    if smi == TAKILAN_SMILES:
        while True:                      # oldurulmekten baska cikis yok
            time.sleep(0.05)
    return _GERCEK_ISCI(args)            # digerleri icin GERCEK isci
