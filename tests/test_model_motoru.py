#!/usr/bin/env python3
"""
test_model_motoru.py — AŞAMA 3'ÜN MODELİ GERÇEKTEN KOŞUYOR MU (A5).

argv[1] = proje koku

NEDEN VAR (25 Aralik 2026). Bes yayin kosumunun BESINDE de
`model_backend = rf_morgan_fallback` yaziyordu: D-MPNN hic kosmadi.
Sebebi "chemprop kurulu degil" sanilmisti; olculunce baska cikti:

  1. `shutil.which("chemprop")` konsol betigini BULAMIYOR, cunku boru
     hatti sanal ortami etkinlestirmeden cagriliyor (`~/venv/bin/python3
     src/03_dl_screening.py`) ve `~/venv/bin` PATH'te olmuyor.
  2. Yedek cagri `python -m chemprop.cli.main train` idi. chemprop 2.x'te
     o modulde `if __name__ == "__main__"` SATIRI YOK: komut hicbir sey
     yapmadan 0 ile cikiyor, cikti da vermiyor. Egitim kosmus gorunup
     checkpoint uretmiyor, kod da "checkpoint bulunamadi" deyip sessizce
     Random Forest'a dusuyordu.
  3. `--separate-val-path` / `--separate-test-path` chemprop 2.x'te yok.
     "Surum farkina dayaniklilik" kodu bu bayraklari ELEYIP komutu
     yeniden kosuyordu; chemprop bizim iskelet tabanli bolmemizi hic
     gormeden kendi rastgele bolmesini yapiyordu.

Bu dosya ucunun de geri gelmesini engelliyor, ve "yedege dusuldu" ise
SEBEBININ kayda gecmesini sarta baglıyor (bos sebep, sebepsizlik
anlamina gelir; kusur 35 ailesi).
"""
import re
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()
SRC = KOK / "src"
A3 = (SRC / "03_dl_screening.py").read_text(encoding="utf-8")
A7 = (SRC / "07_yayinla.py").read_text(encoding="utf-8")

gecti = basarisiz = 0


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    if kosul:
        gecti += 1
        print(f"  [OK]   {ad}")
    else:
        basarisiz += 1
        print(f"  [HATA] {ad}  {ek}")


print("== 1) chemprop nasil cagriliyor ==")
ko("konsol betigi once yorumlayicinin YANINDA araniyor",
   "_chemprop_konsol_betigi" in A3
   and "Path(sys.executable).parent" in A3)
ko("PATH'e de bakiliyor (son care)", 'shutil.which("chemprop")' in A3)
ko("calismayan '-m chemprop.cli.main' cagrisi KALMADI",
   "-m\", \"chemprop.cli.main" not in A3
   and "'-m', 'chemprop.cli.main'" not in A3)
ko("modul yolu gerekirse islevi DOGRUDAN cagiriyor",
   "from chemprop.cli.main import main; main()" in A3)

print("\n== 2) chemprop yoksa SEBEBI yaziliyor ==")
ko("import hatasi sebebiyle birlikte donuyor",
   re.search(r'return \{"available": False,\s*\n?\s*"sebep"', A3)
   is not None)
ko("ozette 'yedek_model_sebebi' alani var",
   '"yedek_model_sebebi": yedek_sebep' in A3)
ko("uc yol da sebep yaziyor (import yok / force-fallback / calismadi)",
   A3.count("yedek_sebep = ") >= 3)
ko("--force-fallback ayri bir sebep olarak yaziliyor",
   "--force-fallback dedi" in A3)

print("\n== 3) bolme chemprop'a GERCEKTEN veriliyor ==")
ko("tek dosyali bolme yaziliyor (tum_bolmeli.csv)",
   'DATA_DIR / "tum_bolmeli.csv"' in A3)
ko("chemprop 2.x komutu --splits-column kullaniyor",
   '"--splits-column", "split"' in A3)
# Bayrak adi KRITIK_BAYRAKLAR listesinde (nobetci olarak) geciyor; asil
# soru 2.x KOMUTUNUN onu kullanip kullanmadigi, o yuzden yalnizca
# `if info["major"] >= 2:` blogunun icine bakiliyor.
_blok2 = A3.split('if info["major"] >= 2:', 1)[1].split("    else:", 1)[0]
# Aciklama satirinda adi gecebilir; aranan sey ARGUMAN olarak
# verilmesi, yani tirnak icinde gecmesi.
ko("2.x komutunda artik --separate-val-path yok",
   '"--separate-val-path"' not in _blok2
   and '"--separate-test-path"' not in _blok2)
ko("2.x komutu bolmeli tek dosyayi veriyor", "tum_bolmeli.csv" in _blok2)
ko("1.x yolu (alt tireli) duruyor -- eski surum kullanan bozulmasin",
   '"--separate_val_path"' in A3)

print("\n== 4) kritik bayraklar SESSIZCE atilamaz ==")
ko("KRITIK_BAYRAKLAR listesi var", "KRITIK_BAYRAKLAR = {" in A3)
for bayrak in ("--splits-column", "--separate-val-path", "--target-columns",
               "--task-type", "--data-path"):
    ko(f"kritik liste {bayrak} iceriyor",
       f'"{bayrak}"' in A3.split("KRITIK_BAYRAKLAR = {", 1)[1].split("}", 1)[0])
ko("kritik bayrak taninmazsa asama DURUYOR",
   "bayraklari tanimiyor" in A3 and "raise RuntimeError" in A3)
ko("atilan bayraklar kaydediliyor", "ATILAN_BAYRAKLAR" in A3)
ko("atilan bayraklar OZETE giriyor",
   '"atilan_chemprop_bayraklari"' in A3)

print("\n== 5) sayfa sebebi UYDURMUYOR ==")
ko("sayfa artik 'Chemprop kurulamadi' demiyor",
   "Chemprop kurulamadı" not in A7)
ko("sayfa kosumun kaydettigi sebebi yaziyor",
   '"yedek_model_sebebi": s3.get("yedek_model_sebebi")' in A7)
ko("sebep kayitli degilse bunu da soyluyor",
   "bu koşumun kaydında yazmıyor (aşama 3" in A7)

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
