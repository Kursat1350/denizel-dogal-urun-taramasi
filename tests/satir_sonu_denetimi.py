#!/usr/bin/env python3
"""
Satir sonu denetimi — depoda CRLF/LF karisikligini yakalar.

NEDEN BU DOSYA VAR
------------------
Bu depo BILEREK karisik: `src/config.py` CRLF, diger her sey LF.
`core.autocrlf=false` oldugu icin git bunu duzeltmiyor, yani her commit'te
elle dogrulanmasi gerekiyordu ("py -c ... b.count(b'\\r\\n')"). Elle yapilan
her denetim bir gun atlanir.

IKI AYRI SEYI SINIYOR:

  1) BIR DOSYANIN ICINDE karisiklik. Bir dosyada hem CRLF hem tek basina LF
     varsa, o dosya bir duzenleyicinin yarisini donusturdugu anlamina gelir.
     Boyle bir dosyada `git diff` her satiri degismis gosterir ve gercek
     degisiklik gorunmez olur. Bu HER dosya icin hata.

  2) BEKLENEN BICIM. config.py'nin CRLF kalmasi gerekiyor: depo gecmisinde
     oyle ve LF'ye cevirmek tek commit'te 775 satirlik sahte bir diff
     uretir, yani o commit'te yapilan gercek degisiklik okunamaz hale
     gelir. Tersi de dogru: LF olan bir dosya CRLF'ye donerse ayni sahte
     diff cikar.

Kullanim:
  python tests/satir_sonu_denetimi.py            # depo kokunu kendi bulur
  python tests/satir_sonu_denetimi.py <kok>
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# CRLF OLAN dosyalar (depo yolu olarak). Bu liste bir TERCIH degil, bir
# KAYIT: bu dosyalar depo gecmisinde CRLF ve oyle kalmalari gerekiyor.
# LF'ye cevirmek tek commit'te binlerce satirlik sahte bir diff uretir ve
# o commit'teki gercek degisikligi okunamaz hale getirir.
#
# Bu liste OLCULEREK dolduruldu (11 Aralik 2026). Denetimi ilk kez
# yazdigimda yalnizca config.py'yi bekliyordum; git HEAD'e bakinca uc
# dosya daha cikti. Yani "config.py disinda her sey LF" varsayimim
# yanlisti -- denetim ilk kosusunda kendi varsayimimi duzeltti.
#
# YENI dosyalar LF olmali: listeye ekleme yapma, yalnizca gecmisi koru.
CRLF_BEKLENEN = {
    "src/config.py",                            # HEAD: 775 CRLF, 0 LF
    "src/00_setup.py",                          # HEAD: 560 CRLF, 0 LF
    "DUZELTMELER.md",                           # HEAD: 1308 CRLF, 0 LF
    "notebooks/KENDI_MOLEKULUNU_DENE.ipynb",    # HEAD: 460 CRLF, 0 LF
}

# Satir sonu kavrami olmayan uzantilar.
IKILI_UZANTI = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip",
                ".gz", ".joblib", ".pkl", ".ckpt", ".pt", ".sdf.gz",
                ".woff", ".woff2", ".ttf", ".pdbqt"}

GECEN = 0
KALAN = 0

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))


def izlenen_dosyalar(kok: Path) -> list[str]:
    """git'in izledigi dosyalar. git yoksa bos liste (denetim atlanir)."""
    try:
        c = subprocess.run(["git", "ls-files", "-z"], cwd=str(kok),
                           capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return []
    return [p for p in c.stdout.decode("utf-8", "replace").split("\0") if p]


def ikili_mi(yol: Path, ham: bytes) -> bool:
    if yol.suffix.lower() in IKILI_UZANTI:
        return True
    return b"\0" in ham[:8192]


def main(argv: list[str]) -> int:
    kok = Path(argv[1]).resolve() if len(argv) > 1 else \
        Path(__file__).resolve().parent.parent
    print("=" * 70)
    print("  SATIR SONU DENETIMI")
    print(f"  kok: {kok}")
    print("=" * 70)

    dosyalar = izlenen_dosyalar(kok)
    if not dosyalar:
        print("  git ls-files calismadi (git yok ya da depo degil).")
        print("  SONUC: ATLANDI")
        return 0

    karisik: list[str] = []
    crlf: list[str] = []
    lf: list[str] = []
    sonsuz: list[str] = []          # hic satir sonu yok (tek satirlik dosya)

    for ad in dosyalar:
        y = kok / ad
        try:
            ham = y.read_bytes()
        except OSError:
            continue
        if ikili_mi(y, ham):
            continue
        n_crlf = ham.count(b"\r\n")
        n_lf = ham.count(b"\n") - n_crlf
        if n_crlf and n_lf:
            karisik.append(f"{ad} (CRLF={n_crlf}, LF={n_lf})")
        elif n_crlf:
            crlf.append(ad)
        elif n_lf:
            lf.append(ad)
        else:
            sonsuz.append(ad)

    print(f"\n  metin dosyasi : {len(crlf) + len(lf) + len(karisik) + len(sonsuz)}")
    print(f"  LF            : {len(lf)}")
    print(f"  CRLF          : {len(crlf)}  {crlf if crlf else ''}")
    if sonsuz:
        print(f"  satir sonu yok: {len(sonsuz)}  {sonsuz}")
    print()

    # 1) Dosya ICINDE karisiklik olmasin.
    ok("hicbir dosya KENDI ICINDE karisik degil", not karisik,
       "; ".join(karisik) if karisik else "")
    if karisik:
        print("        Duzeltme: dosyayi tek bicime cevir. Bir dosyada hem")
        print("        CRLF hem LF varsa git diff her satiri degismis")
        print("        gosterir ve gercek degisiklik okunamaz.")

    # 2) Beklenen bicim korunuyor mu.
    for ad in sorted(CRLF_BEKLENEN):
        if ad not in dosyalar:
            ok(f"{ad} depoda var", False, "dosya izlenmiyor")
            continue
        ok(f"{ad} CRLF kalmis", ad in crlf,
           "LF'ye donmus" if ad in lf else
           ("kendi icinde karisik" if any(k.startswith(ad) for k in karisik)
            else "beklenen bicimde"))
    beklenmeyen_crlf = sorted(set(crlf) - CRLF_BEKLENEN)
    ok("baska hicbir dosya CRLF'ye donmemis", not beklenmeyen_crlf,
       "; ".join(beklenmeyen_crlf) if beklenmeyen_crlf else "")
    if beklenmeyen_crlf:
        print("        Bu dosyalar LF olmali. CRLF'ye donen bir dosya tek")
        print("        commit'te butun satirlari degismis gosterir.")

    # -----------------------------------------------------------------
    # 7) Katalogdaki HER hedefin cikti klasoru .gitignore'da mi?
    # -----------------------------------------------------------------
    # OLCULEN TUZAK (16 Aralik 2026): .gitignore hedefleri TEK TEK
    # sayiyordu. Kataloga c-MET eklendi, listeye eklenmedi ve ilk gercek
    # kosumdan sonra `git add -A` yuzlerce megabayt PDBQT/PLIP ciktisini
    # SESSIZCE indeksledi. Bir kez fark edilmeseydi depoya girerdi.
    print()
    print("-" * 70)
    print("  7) Katalogdaki her hedefin ciktisi yok sayiliyor mu")
    print("-" * 70)
    try:
        sys.path.insert(0, str(kok / "src"))
        import hedefler as _HD
        anahtarlar = sorted(_HD.KATALOG)
    except Exception as exc:  # noqa: BLE001
        ok("hedef katalogu okunabildi", False, f"{type(exc).__name__}: {exc}")
        anahtarlar = []
    kacan = []
    for _a in anahtarlar:
        # results/ bir ORNEK; boru hattinin urettigi her alt klasor ayni
        # desene giriyor. Biri kaciyorsa hepsini tek tek sinamaya gerek yok.
        sonuc = subprocess.run(
            ["git", "check-ignore", "-q", f"{_a}/results/ornek.csv"],
            cwd=kok, capture_output=True)
        if sonuc.returncode != 0:
            kacan.append(_a)
    if anahtarlar:
        ok(f"{len(anahtarlar)} hedefin tamami .gitignore kapsaminda",
           not kacan, f"kacan: {kacan or 'yok'}")
        if kacan:
            print("        Bu hedeflerin kosum ciktisi (yuzlerce MB PDBQT,")
            print("        PLIP raporu, model dosyasi) `git add -A` ile")
            print("        SESSIZCE indekse girer. .gitignore'a bak.")

    # ---------------------------------------------------------------- 8
    # YAYIN KLASORU yok sayilMAMALI.
    # OLCULEN KUSUR (17 Aralik 2026): .gitignore hedef klasorlerini
    # `egfr/` diye sayiyordu. Git'te bu desen HER derinlikte eslesir,
    # yani yayin agacindaki `docs/egfr/` de yok sayiliyordu. Kapak
    # sayfasi EGFR'ye link verirken o sayfa depoya hic girmeyecekti:
    # canlida 404, `git status` ise tertemiz. Kokteki klasor yok
    # sayilmaya devam etmeli, `docs/` altindaki ise ASLA.
    print()
    print("  8) Yayin klasoru (docs/) yok sayilmiyor")
    print("-" * 70)
    kacan_docs, tutmayan_kok = [], []
    for _a in anahtarlar:
        y = subprocess.run(
            ["git", "check-ignore", "-q", f"docs/{_a}/index.html"],
            cwd=kok, capture_output=True)
        if y.returncode == 0:                 # 0 = YOK SAYILIYOR
            kacan_docs.append(_a)
        k = subprocess.run(
            ["git", "check-ignore", "-q", f"{_a}/site/index.html"],
            cwd=kok, capture_output=True)
        if k.returncode != 0:                 # kokteki yok sayilMIYORsa
            tutmayan_kok.append(_a)
    if anahtarlar:
        ok("docs/<hedef>/ yok SAYILMIYOR (yayin buradan gidiyor)",
           not kacan_docs, f"yok sayilan: {kacan_docs or 'yok'}")
        ok("kokteki <hedef>/site/ yok SAYILIYOR (kosum ciktisi)",
           not tutmayan_kok, f"kacan: {tutmayan_kok or 'yok'}")
        ok("desenler koke sabitlenmis (`/egfr/`, `egfr/` degil)",
           "\n/egfr/\n" in (kok / ".gitignore").read_text(encoding="utf-8"))

    print()
    print("=" * 70)
    print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
    print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
    print("=" * 70)
    return 0 if KALAN == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
