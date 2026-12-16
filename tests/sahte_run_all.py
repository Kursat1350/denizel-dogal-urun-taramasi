#!/usr/bin/env python3
"""Testlerde src/run_all.py yerine kosan taklit.

GERCEK pipeline'in bastigi satir bicimlerini birebir uretir: asama basliklari,
common.step() cizgileri, common.check() satirlari, tqdm ascii cubuklari,
04_docking ilerleme satirlari ve [ozet] satiri. Boylece ayristirici gercek
metin uzerinde sinanir.

Kipler:
  (bayraksiz)        : kisa, basarili bir kosu taklidi
  --sonsuz           : hic bitmez; durdurma testinde kullanilir
  --torun <dosya>    : bir torun surec baslatir ve surekli <dosya>'ya yazar
  --cok <rc>         : verilen cikis koduyla hata vererek biter

Gercek run_all.py'nin hedef bayraklarini da TANIR (--hedef / --kristal-ligand
/ --zincir): is_yoneticisi bunlari her kosuya ekliyor; taklit tanimayinca
argparse hata veriyor ve test "kosu baslamadi" diye dusuyordu.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

TORUN_KOD = (
    "import sys,time\n"
    "p=sys.argv[1]\n"
    "while True:\n"
    "    open(p,'w').write(str(time.time()))\n"
    "    time.sleep(0.25)\n"
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=int, nargs="*", default=[])
    ap.add_argument("--from", dest="start", type=int, default=1)
    ap.add_argument("--to", type=int, default=6)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--extra", default="")
    ap.add_argument("--sonsuz", action="store_true")
    ap.add_argument("--torun", default="")
    ap.add_argument("--cok", type=int, default=0)
    ap.add_argument("--hedef", default="egfr")
    ap.add_argument("--kristal-ligand", dest="kristal_ligand", default=None)
    ap.add_argument("--zincir", default=None)
    a = ap.parse_args()

    asamalar = a.only or list(range(a.start, a.to + 1))
    print("=" * 78)
    print("  ONKOSILICO — DENIZEL DOGAL URUN TARAMASI, TAM PIPELINE")
    print("=" * 78)
    print(f"  hedef   : {a.hedef}")
    print(f"  asamalar: {asamalar}   smoke={a.smoke}")

    torun = None
    if a.torun:
        torun = subprocess.Popen([sys.executable, "-c", TORUN_KOD, a.torun])
        print(f"  torun pid: {torun.pid}")

    for no in asamalar:
        print()
        print("#" * 78)
        print(f"# ASAMA {no}: {no:02d}_sahte.py")
        print("#" * 78)
        sys.stdout.flush()

        if no == 2:
            print("\n--- 2) 3B konformer uretimi " + "-" * 45)
            for n in (1, 713, 1426):
                print(f"3B konformer (ETKDGv3+MMFF94):  {100*n//1426}%|"
                      f"{'#' * (n // 150)}      | {n}/1426 [00:30<01:10,  4.2it/s]")
                sys.stdout.flush()
            print("    > 3B uretilen molekul                         : 1426  [OK]")
            print("    > zaman asimindan atlanan                     : 0  [OK]")

        if no == 4:
            print("\n--- 3) Protokol dogrulama (redocking) " + "-" * 35)
            print("    > redocking Vina suresi (s)                   : 128")
            print("    > RMSD (en iyi SKORLU poz vs kristal)         : 1.480 A  [OK]")
            print("\n    >>> PROTOKOL DOGRULAMA: RMSD = 1.480 A  (esik < 2.0 A)  "
                  "->  GECTI (protokol gecerli)")
            print("\n--- 5) Docking " + "-" * 58)
            print("    ligand basina sinir: 600 s (asan ligand atlanir ve listelenir)")
            for n, (lid, skor) in enumerate(
                    [("CMNPD12345", "-9.14"), ("CMNPD23456", "-7.88"),
                     ("CMNPD34567", "ATLANDI")], start=1):
                if skor == "ATLANDI":
                    print(f"    [{n:>4}/3] {lid:<26} zaman_asimi "
                          f"   600 s")
                    print("    [UYARI] CMNPD34567: vina 600 s icinde bitmedi, "
                          "ligand atlandi")
                else:
                    print(f"    [{n:>4}/3] {lid:<26} {skor} kcal/mol "
                          f"    87 s   ort 87 s, kalan ~2 dk")
                sys.stdout.flush()
            print("    > docking tamamlanan ligand                   : 2  [OK]")
            print("    > docking hatasi                              : 1")

        if no == 5 and not a.smoke:
            print("    > GNINA kullanildi                            : False  [DIKKAT]")
            print("    !! gnina: hala eksik: libcublas.so.12")

        print(f"\n[ozet] /sahte/logs/{no:02d}_sahte_summary.json")
        sys.stdout.flush()

        if a.sonsuz and no == asamalar[-1]:
            while True:
                time.sleep(0.5)

    if a.cok:
        print(f"\n!! ASAMA {asamalar[-1]} BASARISIZ (rc={a.cok}) — pipeline durduruldu.")
        sys.exit(a.cok)

    print("\n" + "=" * 78)
    print("  SURE OZETI")
    print("=" * 78)
    print("\n  toplam: 0.1 dakika")
    if torun is not None:
        torun.wait()


if __name__ == "__main__":
    main()
