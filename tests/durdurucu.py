"""Test icin: belirli bir SMILES'ta SONSUZA KADAR takilan gomme iscisi.

Ayri bir modulde olmasi sart: 'spawn' ile baslatilan alt surec fonksiyonu
ADIYLA (durdurucu.takil) cozuyor, yani modulu kendisi import ediyor.
Ana betikteki monkeypatch alt surece gecmez, bu modul gecer.
"""
import time

TAKILAN_SMILES = "CCCCCCCCO"


def takil(args):
    smi = args[0]
    if smi == TAKILAN_SMILES:
        while True:                      # oldurulmekten baska cikis yok
            time.sleep(0.05)
    import common as C

    return C._embed_worker(args)         # digerleri icin gercek isci
