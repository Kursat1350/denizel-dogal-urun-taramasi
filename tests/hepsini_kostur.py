#!/usr/bin/env python3
"""Butun regresyon testlerini sirayla kosturur ve tek bir ozet basar.

Her test kendi argv imzasina sahip (kimi proje kokunu, kimi src/ yolunu ve
gecici klasor istiyor); bu betik o imzalari tek yerde tutar, boylece hangi
testin nasil cagrildigini akilda tutmak gerekmez.

Eksik paket (rdkit / gradio) yuzunden kosamayan test BASARISIZ sayilmaz,
ATLANDI diye isaretlenir — ama ozet bunu acikca yazar, sessizce gecirmez.
Hicbir test projeye yazmaz; hepsi kendi gecici klasorunu kurar.

Kullanim:
    python tests/hepsini_kostur.py            # proje kokunden
    python tests/hepsini_kostur.py --hizli    # yavas olanlari (surec/zaman) atla
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
HIZLI = "--hizli" in sys.argv

# Cok sureclilik (fork + import) yuzunden -I ile kosmayan testler
IZOLE_OLMAZ = {"test_zaman_asimi.py", "test_entegre.py"}
# Dakikalar surebilen, --hizli ile atlanan testler
YAVAS = {"test_zaman_asimi.py", "test_arayuz.py"}


def plan(gecici: Path):
    """[(dosya, argv listesi, kisa aciklama)] — tek dogruluk kaynagi."""
    zip_yolu = next(iter(sorted(KOK.glob("*.zip"))), None)
    isler = [
        ("test_hedefler.py", [str(KOK), str(gecici / "hedef")],
         "hedef katalogu + cozumleyici"),
        ("test_girdi_okuma.py", [str(KOK), str(gecici / "girdi")],
         "girdi kutuphanesi okuma (SDF/CSV/ZIP)"),
        ("test_asama45.py", [str(KOK)], "docking/rescoring yardimcilari"),
        ("test_asama7.py", [str(KOK / "src"), str(gecici / "a7")],
         "statik yayin kunyesi"),
        ("test_docking_sinir.py", [str(KOK / "src")], "docking sinir durumlari"),
        ("test_defter.py", [str(KOK / "src"), str(gecici / "defter")],
         "ligand defteri: hicbir ligand sessizce dusmez"),
        ("test_entegre.py", [str(KOK / "src"), str(gecici / "ent")],
         "asamalar arasi veri akisi"),
        ("test_giris.py", [str(KOK)], "giris + buton planlari"),
        ("test_arayuz.py", [str(KOK)], "arayuz ve sonuc sekmeleri"),
        ("test_alanlar.py", [str(KOK)],
         "cok kullanicili calisma alanlari + kuyruk"),
        ("test_onbellek.py", [str(KOK)],
         "paylasilan hedefe bagli onbellek"),
        ("test_temizlik.py", [str(KOK)],
         "eski alan / onbellek temizligi"),
        ("test_konsensus.py", [str(KOK)],
         "konsensus kucuk girdide (hesaplanamaz)"),
        ("test_zaman_asimi.py", [str(KOK / "src"), str(gecici / "za")],
         "zaman asimi + surec agaci"),
    ]
    if zip_yolu is not None:
        isler.append(("test_baslatici.py",
                      [str(KOK / "ARAYUZ_BASLAT.py"), str(zip_yolu)],
                      f"zip yonlendirmesi ({zip_yolu.name})"))
    else:
        # ESKIDEN: zip yoksa bu suite listeye hic girmiyordu, yani ozette
        # ne GECTI ne ATLANDI diye gorunuyordu — toplam suite sayisi
        # sessizce 9'dan 8'e dusuyordu. Simdi gorunur bir ATLANDI.
        isler.append(("test_baslatici.py", None,
                      "ATLANDI: proje kokunde .zip yok "
                      "(bu test zip'in nereye acildigini sinar)"))
    return isler


# Iki ozet bicimi var: "GECEN: n   KALAN: m" ve "GECTI: n   BASARISIZ: m".
RE_SAYAC = re.compile(r"(?:GECEN|GECTI):\s*(\d+)\s+(?:KALAN|BASARISIZ):\s*(\d+)")
# "rdkit kurulu degil" / "gradio kurulu degil" / ModuleNotFoundError
RE_ATLA = re.compile(r"(kurulu degil|ModuleNotFoundError)", re.I)


def main() -> int:
    # Her suite'in TAM ciktisi diske yazilir. Ara sira bir suite, makine
    # yuklu oldugu icin bekleme zaman asimina ugrayabiliyor; ekranda yalnizca
    # ozeti goren biri sebebi hic goremezdi.
    kayit_dizini = BURASI / "_son_kosu"
    kayit_dizini.mkdir(exist_ok=True)
    gecici = Path(tempfile.mkdtemp(prefix="gbm_testler_"))
    for alt in ("a7", "ent", "za", "hedef", "girdi"):
        (gecici / alt).mkdir(parents=True, exist_ok=True)

    satirlar = []
    toplam_gecen = toplam_kalan = 0
    basarisiz = atlanan = 0
    try:
        for dosya, argv, aciklama in plan(gecici):
            yol = BURASI / dosya
            if not yol.exists():
                satirlar.append(("YOK    ", dosya, "dosya bulunamadi", 0.0))
                basarisiz += 1
                continue
            if HIZLI and dosya in YAVAS:
                satirlar.append(("ATLANDI", dosya, "--hizli ile atlandi", 0.0))
                atlanan += 1
                continue
            if argv is None:
                # plan() bu suite'i kosturamayacagini bildirdi; sebebi
                # aciklamada yaziyor. Sessizce listeden dusurmuyoruz.
                satirlar.append(("ATLANDI", dosya, aciklama, 0.0))
                atlanan += 1
                continue

            komut = [sys.executable]
            if dosya not in IZOLE_OLMAZ:
                komut.append("-I")
            komut += [str(yol), *argv]

            print(f"\n{'=' * 70}\n>>> {dosya}  ({aciklama})\n{'=' * 70}",
                  flush=True)
            bas = time.time()
            # Testler kendi gecici kokunu GBM_ROOT ile kuruyor; miras kalan
            # bir GBM_ROOT testleri birbirine baglardi.
            ortam = dict(os.environ)
            ortam.pop("GBM_ROOT", None)
            sonuc = subprocess.run(komut, cwd=str(KOK), env=ortam,
                                   capture_output=True, text=True,
                                   encoding="utf-8", errors="replace")
            gecen_s = time.time() - bas
            cikti = (sonuc.stdout or "") + (sonuc.stderr or "")
            print(cikti.rstrip(), flush=True)
            kayit = kayit_dizini / f"{Path(dosya).stem}.log"
            kayit.write_text(
                f"komut: {' '.join(komut)}\nrc: {sonuc.returncode}\n"
                f"sure: {gecen_s:.1f} s\n{'-' * 70}\n{cikti}",
                encoding="utf-8", errors="replace")

            m = RE_SAYAC.search(cikti)
            if m:
                toplam_gecen += int(m.group(1))
                toplam_kalan += int(m.group(2))
            if sonuc.returncode == 0:
                durum, notu = "GECTI  ", m.group(0) if m else "gecti"
            elif RE_ATLA.search(cikti) and not m:
                durum, notu = "ATLANDI", "gereken paket kurulu degil"
                atlanan += 1
            else:
                durum, notu = "KALDI  ", (m.group(0) if m
                                          else f"rc={sonuc.returncode}")
                basarisiz += 1
            satirlar.append((durum, dosya, notu, gecen_s))
    finally:
        shutil.rmtree(gecici, ignore_errors=True)

    print("\n" + "=" * 70)
    print("OZET")
    print("=" * 70)
    for durum, dosya, notu, sure in satirlar:
        print(f"  [{durum}] {dosya:<24s} {notu:<34s} {sure:5.1f} s")
    print("-" * 70)
    print(f"  tekil kontrol: {toplam_gecen} gecti, {toplam_kalan} kaldi")
    print(f"  suite: {len(satirlar) - basarisiz - atlanan} gecti, "
          f"{basarisiz} basarisiz, {atlanan} atlandi")
    if atlanan:
        print("  ! ATLANDI olan suite'ler o kodu SINAMADI — eksik paketi kurup"
              " tekrar kostur.")
    print(f"  tam cikti: {kayit_dizini}")
    if basarisiz:
        print("  ! Bir suite kaldiysa once o dosyanin .log'una bak: bekleme"
              " zaman asimi, tek basina ondan sonraki denetimleri de dusurur.")
    print("SONUC: " + ("GECTI" if basarisiz == 0 else "BASARISIZ"))
    print("=" * 70)
    return 0 if basarisiz == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
