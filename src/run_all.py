#!/usr/bin/env python3
"""
Pipeline'ı sırayla çalıştırır ve her aşamanın süresini raporlar.

VARSAYILAN ARALIK 1 -> 6'dır; AŞAMA 0 (kurulum) dahil DEĞİLDİR.
Aşama 0'ı da koşmak için `--from 0` ya da `--only 0` kullan
(ya da doğrudan: python src/00_setup.py --install-deps).

  python src/run_all.py                 # 1 -> 7
  python src/run_all.py --from 0        # 0 -> 7 (kurulum dahil)
  python src/run_all.py --smoke         # hizli duman testi (az molekul, az epoch)
  python src/run_all.py --from 3        # 3. asamadan devam et
  python src/run_all.py --only 4 5      # sadece belirli asamalar
  python src/run_all.py --from 0 --gnina-yok    # GPU'suz / yerel tam kosum
  python src/run_all.py --hedef vegfr2          # baska bir reseptor
  python src/run_all.py --hedef hedefim.json    # kendi hedef tanimin

Hedef listesi: python src/hedefler.py
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config

SRC = Path(__file__).resolve().parent
STAGES = {
    # DÜZELTME (KRİTİK): burada bayrak listesi BOŞTU, yani `run_all.py --from 0`
    # kurulumu yalnızca DOĞRULUYOR, pip paketlerini KURMUYORDU. Temiz bir Colab
    # oturumunda rdkit/chembl_webresource_client/meeko/plip hiç kurulmadığı için
    # AŞAMA 1 her seferinde `ModuleNotFoundError: chembl_webresource_client` ile
    # çöküyordu. `--from 0`ın tek anlamı kurulumu yapmaktır; artık yapıyor.
    0: ("00_setup.py", ["--install-deps"]),
    1: ("01_data_prep.py", []),
    2: ("02_bbb_admet.py", []),
    3: ("03_dl_screening.py", []),
    4: ("04_docking.py", []),
    5: ("05_rescoring.py", []),
    6: ("06_consensus_ranking.py", []),
    7: ("07_yayinla.py", []),
}
SMOKE_OK = {1, 2, 3, 4, 5}   # --smoke bayragini kabul eden asamalar


def asama_ek_ayristir(girdiler) -> dict:
    """`--asama-ek "2:--no-ml-bbb"` degerlerini {asama: [bayrak, ...]} yapar.

    NEDEN AYRI BIR BAYRAK: `--extra` bayraklari HER asamaya ekler. Arayuzden
    gelen bilimsel ayarlar (ornek `--prob-threshold`) yalnizca TEK bir
    asamanin tanidigi bayraklardir; `--extra` ile gecirilse AŞAMA 1 onu
    tanimaz ve pipeline ilk adimda `unrecognized arguments` ile coker.
    Kullanici arayuzde bir kaydirici oynatmis olur, ekranda ise alakasiz bir
    hata gorur.

    Ayni asama birden cok kez verilebilir; bayraklar SIRAYLA birikir.
    Saf fonksiyon: dosya okumaz, ekrana basmaz (bkz. tests/test_arayuz.py).
    """
    import shlex
    ek: dict = {}
    for ham in (girdiler or []):
        metin = str(ham)
        if ":" not in metin:
            raise ValueError(
                f"--asama-ek bicimi: '<asama no>:<bayraklar>' olmali, "
                f"su verildi: {metin!r}")
        no_metin, bayrak_metni = metin.split(":", 1)
        no_metin = no_metin.strip()
        if not no_metin.isdigit() or int(no_metin) not in STAGES:
            raise ValueError(
                f"--asama-ek icinde gecersiz asama numarasi: {no_metin!r} "
                f"(gecerli: {sorted(STAGES)})")
        # shlex: tirnakli degerler (dosya yolu vb.) bolunmesin.
        ek.setdefault(int(no_metin), []).extend(shlex.split(bayrak_metni))
    return ek
# GNINA'sız modda aşamalara eklenecek bayraklar. AŞAMA 5 ATLANMAZ: PLIP
# etkileşim analizi salt CPU'dur ve GPU'suz makinenin en değerli çıktısıdır.
GNINA_YOK_BAYRAKLARI = {0: ["--gnina-yok"], 5: ["--skip-gnina"]}


def main() -> None:
    ap = argparse.ArgumentParser(description="Tum pipeline")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--from", dest="start", type=int, default=1)
    ap.add_argument("--to", type=int, default=7)
    ap.add_argument("--gnina-yok", action="store_true",
                    help="GPU'suz mod: 1.9 GB GNINA indirilmez, CNN yeniden "
                         "skorlama yapilmaz; PLIP etkilesim analizi KOSAR")
    ap.add_argument("--only", type=int, nargs="*", default=None)
    ap.add_argument("--extra", type=str, default="",
                    help="tum asamalara eklenecek ek bayraklar (tirnak icinde). "
                         "DIKKAT: bayrak HER asamaya eklenir; bir asama onu "
                         "taniyamazsa o asama hata verir.")
    ap.add_argument("--asama-ek", dest="asama_ek", action="append", default=[],
                    metavar="N:BAYRAKLAR",
                    help="YALNIZCA N numarali asamaya eklenecek bayraklar, "
                         "ornek: --asama-ek \"2:--prob-threshold 0.6\". "
                         "Birden cok kez verilebilir. --extra'dan farki: "
                         "bayrak her asamaya degil, yalnizca o asamaya gider.")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    # Hedef bayraklari TUM alt asamalara aktarilir. Ayrica GBM_HEDEF ortam
    # degiskeni de kurulur: bir asama bayragi almasa bile (ornek: kullanicinin
    # elle kostugu bir komut) ayni hedefi gorur.
    C.hedef_bayragini_isle(args)
    try:
        asama_ek = asama_ek_ayristir(args.asama_ek)
    except ValueError as exc:
        ap.error(str(exc))
    hedef_bayraklari: list = []
    if args.hedef:
        hedef_bayraklari += ["--hedef", str(args.hedef)]
    if getattr(args, "kristal_ligand", None):
        hedef_bayraklari += ["--kristal-ligand", str(args.kristal_ligand)]
    if getattr(args, "zincir", None):
        hedef_bayraklari += ["--zincir", str(args.zincir)]

    # DÜZELTME: gecersiz --only degeri STAGES[idx] ile cig bir KeyError
    # veriyordu; ayrica bos todo listesi sonunda sum()/all() uzerinde
    # anlamsiz bir "0.0 dakika, basarili" ciktisi uretiyordu.
    if args.only:
        bad = sorted(set(args.only) - set(STAGES))
        if bad:
            ap.error(f"gecersiz asama numarasi: {bad} (gecerli: {sorted(STAGES)})")
        todo = sorted(set(args.only))
    else:
        todo = [i for i in sorted(STAGES) if args.start <= i <= args.to]
    if not todo:
        ap.error(f"calistirilacak asama yok (--from {args.start} --to {args.to}); "
                 f"gecerli asamalar: {sorted(STAGES)}")

    gnina_yok = args.gnina_yok or not config.GNINA_ETKIN

    C.banner("ONKOSILICO — DENIZEL DOGAL URUN TARAMASI, TAM PIPELINE")
    print(f"  hedef    : {C.hedef_satiri()}")
    print(f"  asamalar : {todo}   smoke={args.smoke}")
    print(f"  platform : {config.platform_adi()}")
    print(f"  kok      : {config.PROJECT_ROOT}")
    print(f"  cikti    : {config.HEDEF_KOK}"
          + ("  (eski duz duzen)" if config.duz_duzen() else ""))
    if gnina_yok:
        print("  mod      : GNINA'SIZ — CNN yeniden skorlama YAPILMAYACAK")
        print("             (PLIP etkilesim analizi kosar; konsensus CNN")
        print("              bilesenleri olmadan kurulur)")

    timings = []
    for idx in todo:
        script, base = STAGES[idx]
        cmd = [sys.executable, str(SRC / script), *base, *hedef_bayraklari]
        # A30: bu kosumda AŞAMA 1 ya da sonrasi gelecekse, molekul
        # kutuphanesi SARTTIR ve bunu asama 0 EN BASTA denetler. Bayrak
        # yalnizca burada veriliyor: "sadece kurulum yap" diye dogrudan
        # cagrilan asama 0 (Colab'in ilk hucresi, dosya henuz yuklenmemis)
        # engellenmemeli.
        if idx == 0 and any(i >= 1 for i in todo):
            cmd.append("--girdi-gerekli")
        if gnina_yok:
            cmd += GNINA_YOK_BAYRAKLARI.get(idx, [])
        if args.smoke and idx in SMOKE_OK:
            cmd.append("--smoke")
        if args.extra:
            cmd += args.extra.split()
        # Asamaya ozel bayraklar EN SONA gelir: ayni bayrak hem varsayilanda
        # hem burada varsa argparse sonuncuyu kullanir, yani kullanicinin
        # arayuzde verdigi deger kazanir.
        cmd += asama_ek.get(idx, [])
        print(f"\n\n{'#' * 78}\n# ASAMA {idx}: {script}\n{'#' * 78}")
        if asama_ek.get(idx):
            # Sessiz ayar olmaz: kullanici kaydiriciyi oynattiysa gunlukte
            # hangi degerle kostugu YAZMALI, yoksa sonraki okuyan kisi
            # sayilari varsayilan sanir.
            print("#  ek bayraklar: " + " ".join(asama_ek[idx]))
        t0 = time.time()
        proc = subprocess.run(cmd)
        dt = time.time() - t0
        timings.append((idx, script, round(dt, 1), proc.returncode))
        if proc.returncode != 0:
            print(f"\n!! ASAMA {idx} BASARISIZ (rc={proc.returncode}) — pipeline durduruldu.")
            break

    C.banner("SURE OZETI")
    for idx, script, dt, rc in timings:
        mark = "OK " if rc == 0 else "HATA"
        print(f"  [{mark}] asama {idx}  {script:<26s} {dt:>8.1f} s")
    total = sum(t[2] for t in timings)
    print(f"\n  toplam: {total/60:.1f} dakika")
    sys.exit(0 if all(t[3] == 0 for t in timings) else 1)


if __name__ == "__main__":
    main()
