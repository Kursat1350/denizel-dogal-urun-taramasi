#!/usr/bin/env python3
"""src/devam_paketi.py — indirme ve kaldigi yerden devam etme.

Kullanim: python tests/test_devam_paketi.py <src dizini> <gecici dizin>

NE SINANIYOR VE NEDEN. Bu modulun iki isi var ve ikisinin de sessiz
bozulma bicimi kotu:
  * **Indirme:** paketin ICINDE olmayan bir sey, kullanicinin kaybettigi
    seydir. Paket bos cikarsa (yalnizca gunlukler), kullanici sonuclarini
    indirdigini SANIR.
  * **Geri yukleme:** yuklenen zip GUVENILMEZ bir girdidir. Yol gecisi,
    zip bombasi ve taninmayan dosya turleri reddedilmeli; hedef
    uyusmazligi SESSIZCE gecilmemeli, cunku yanlis hedefe acmak hatasiz
    ama yanlis bir kosum uretir.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

SRC = Path(sys.argv[1]).resolve()
GECICI = GD.dogrula(sys.argv[2], cagiran="test_devam_paketi.py")
if GECICI.exists():
    shutil.rmtree(GECICI, ignore_errors=True)
GECICI.mkdir(parents=True, exist_ok=True)

os.environ["ONKO_ROOT"] = str(GECICI / "kok")
sys.path.insert(0, str(SRC))
import devam_paketi as DP  # noqa: E402

GECEN, KALAN = 0, 0


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))


# --- Sahte bir kosum kur ----------------------------------------------
KOK = GECICI / "kok"
HEDEF = "egfr"


def yaz(bagil: str, icerik: str = "veri") -> Path:
    p = KOK / HEDEF / bagil
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(icerik, encoding="utf-8")
    return p


print("\n--- 1) Guvenli uye denetimi ---")
iyi = [f"{HEDEF}/results/consensus_ranking.csv",
       f"{HEDEF}/interim/bbb_filtered_cmnpd.sdf",
       f"{HEDEF}/site/veri/tablo.json", "paket.json"]
for a in iyi:
    ok(f"kabul: {a}", DP.guvenli_uye_mi(a))
kotu = [
    f"../{HEDEF}/results/x.csv",            # yol gecisi
    f"{HEDEF}/../../gizli.csv",             # icerde yol gecisi
    f"/etc/passwd",                         # mutlak yol
    "C:/Windows/system32/x.csv",            # surucu harfi
    f"{HEDEF}/bin/vina",                    # izinsiz klasor
    f"{HEDEF}/models/bbb_rf.joblib",        # izinsiz klasor (70 MB)
    f"{HEDEF}/input/CMNPD.sdf",             # kullanicinin kutuphanesi
    f"{HEDEF}/results/kotu.exe",            # izinsiz uzanti
    f"{HEDEF}/results/",                    # klasor girdisi
    "results/x.csv",                        # hedef oneki yok
    "",
]
for a in kotu:
    ok(f"ret: {a!r}", not DP.guvenli_uye_mi(a))
# TERS BOLU: Windows'ta yapilmis bir zip'in uye adlari ters bolulu olabilir
# ve o dosya GERCEKTEN egfr/results/x.csv'ye aittir; reddetmek mesru bir
# paketi acilamaz yapardi (eski baslaticida tam bu yuzden hicbir dosya
# yerine gitmiyordu). Bu yuzden ters bolu once egik cizgiye cevriliyor.
# Onemli olan, cevirdikten SONRA denetimin yine de yapilmasi:
ok("ters bolulu mesru uye kabul ediliyor (cevrilerek)",
   DP.guvenli_uye_mi(f"{HEDEF}\\results\\x.csv"))
ok("ters bolulu YOL GECISI yine de reddediliyor",
   not DP.guvenli_uye_mi(f"..\\..\\{HEDEF}\\results\\x.csv"))
ok("ters bolulu izinsiz klasor yine de reddediliyor",
   not DP.guvenli_uye_mi(f"{HEDEF}\\models\\bbb_rf.joblib"))

print("\n--- 2) Bos / yarim kosumda paket URETILMIYOR ---")
yaz("logs/01_data_prep_summary.json", "{}")
try:
    DP.paket_yap(KOK, HEDEF, GECICI / "bos.zip", "sonuc")
    ok("yalnizca gunluk varken paket uretilmiyor", False, "uretildi")
except FileNotFoundError as e:
    # Bir kosu baslayip hemen dustuyse yalnizca ozet json'lar olusur;
    # bunlari "sonuc" saymak ICI BOS bir zip indirtirdi.
    ok("yalnizca gunluk varken paket uretilmiyor", True, str(e)[:60])
ok("zip dosyasi diskte BIRAKILMIYOR", not (GECICI / "bos.zip").exists())

print("\n--- 3) Gercek cikti ile paket ---")
yaz("results/consensus_ranking.csv", "ligand_id\\nCMNPD1\\n")
yaz("results/docking_results.csv", "ligand_id,vina_affinity\\nCMNPD1,-8.5\\n")
yaz("results/top10_lead_candidates.csv", "x\\n")
yaz("figures/huni.png", "PNG")
yaz("site/index.html", "<html>sonuc</html>")
yaz("site/veri/tablo.json", "[]")
yaz("interim/cmnpd_standardized.csv", "smiles\\nCCO\\n")
yaz("interim/bbb_filtered_cmnpd.csv", "smiles\\nCCO\\n")
yaz("interim/dl_selected_candidates.csv", "smiles\\nCCO\\n")
yaz("docking/docking_poses_best.sdf", "poz")
yaz("docking/grid_box.json", "{}")
yaz("docking/ligands/CMNPD1.pdbqt", "ATOM")
yaz("models/bbb_rf.joblib", "model")       # pakete GIRMEMELI
(KOK / "input").mkdir(parents=True, exist_ok=True)
(KOK / "input" / "CMNPD.sdf").write_text("kutuphane", encoding="utf-8")

s_bilgi = DP.paket_yap(KOK, HEDEF, GECICI / "sonuc.zip", "sonuc")
d_bilgi = DP.paket_yap(KOK, HEDEF, GECICI / "devam.zip", "devam")
with zipfile.ZipFile(GECICI / "sonuc.zip") as z:
    s_uye = z.namelist()
with zipfile.ZipFile(GECICI / "devam.zip") as z:
    d_uye = z.namelist()

ok("kunye pakette", "paket.json" in s_uye and "paket.json" in d_uye)
ok("sonuc paketinde tablolar var",
   f"{HEDEF}/results/consensus_ranking.csv" in s_uye)
ok("sonuc paketinde grafik var", f"{HEDEF}/figures/huni.png" in s_uye)
ok("sonuc paketinde sonuc sayfasi var", f"{HEDEF}/site/index.html" in s_uye)
ok("sayfanin alt klasoru de var", f"{HEDEF}/site/veri/tablo.json" in s_uye)
# Poz dosyasi sonucun KENDISI: 3B goruntuleyici onu okuyor ve kucuk.
ok("sonuc paketinde en iyi pozlar var",
   f"{HEDEF}/docking/docking_poses_best.sdf" in s_uye)
# Ama docking'in TAMAMI sonuc paketinde OLMAMALI: 12 ligandlik kosumda
# 12,8 MB, 200 ligandda yuz megabaytlari buluyor.
ok("sonuc paketinde docking'in tamami YOK",
   f"{HEDEF}/docking/ligands/CMNPD1.pdbqt" not in s_uye)
ok("sonuc paketinde ara dosyalar YOK",
   not any(u.startswith(f"{HEDEF}/interim/") for u in s_uye))
ok("devam paketinde ara dosyalar VAR",
   f"{HEDEF}/interim/dl_selected_candidates.csv" in d_uye)
ok("devam paketinde docking'in tamami VAR",
   f"{HEDEF}/docking/ligands/CMNPD1.pdbqt" in d_uye)

print("\n--- 4) Pakete ASLA girmeyecekler ---")
for ad, sebep in ((f"{HEDEF}/models/bbb_rf.joblib", "70 MB, yeniden egitilir"),
                  ("input/CMNPD.sdf", "kullanicinin kutuphanesi")):
    ok(f"{ad} yok ({sebep})",
       not any(ad.split('/')[-1] == u.split('/')[-1] for u in d_uye))
ok("kunyede ne girmedigi YAZILI",
   set(("models/", "input/", "bin/")) <= set(
       json.loads(zipfile.ZipFile(GECICI / "devam.zip").read("paket.json")
                  .decode("utf-8"))["iceri_girmeyenler"]))

print("\n--- 5) Hangi asamadan devam edilebilir ---")
devam = DP.devam_edilebilir_asamalar(KOK, HEDEF)
ok("asama 2 devam edilebilir (standart kutuphane var)", 2 in devam)
ok("asama 4 devam edilebilir (aday listesi var)", 4 in devam)
ok("asama 6 devam edilebilir (docking tablosu var)", 6 in devam)
ok("asama 7 devam edilebilir (konsensus var)", 7 in devam)
_bos = GECICI / "bos_kok"
(_bos / HEDEF / "logs").mkdir(parents=True, exist_ok=True)
ok("bos kokten hicbir asamadan devam edilemiyor",
   DP.devam_edilebilir_asamalar(_bos, HEDEF) == [])

print("\n--- 6) Geri yukleme: dogru paket ---")
YENI = GECICI / "yeni_alan"
YENI.mkdir(parents=True, exist_ok=True)
bilgi = DP.paketi_ac(GECICI / "devam.zip", YENI)
ok("dosyalar yeni alana yazildi",
   (YENI / HEDEF / "interim" / "dl_selected_candidates.csv").is_file())
ok("hedef kunyeden okundu", bilgi["hedef"] == HEDEF)
ok("hicbir dosya atlanmadi", not bilgi["atlanan"], str(bilgi["atlanan"][:3]))
ok("devam edilebilir asamalar bildiriliyor",
   7 in bilgi["devam_edilebilir_asamalar"])
ok("acilis metni onerilen asamayi yaziyor",
   "Onerilen" in DP.acilis_metni(bilgi))

print("\n--- 7) Geri yukleme: REDDEDILMESI gerekenler ---")
# (a) kunyesiz zip
kunyesiz = GECICI / "kunyesiz.zip"
with zipfile.ZipFile(kunyesiz, "w") as z:
    z.writestr(f"{HEDEF}/results/x.csv", "x")
try:
    DP.paketi_ac(kunyesiz, YENI)
    ok("kunyesiz zip reddediliyor", False, "acildi")
except ValueError as e:
    ok("kunyesiz zip reddediliyor", True, str(e)[:55])

# (b) baska hedefin paketi — SESSIZCE acilmamali
try:
    DP.paketi_ac(GECICI / "devam.zip", YENI, beklenen_hedef="vegfr2")
    ok("baska hedefin paketi reddediliyor", False, "acildi")
except ValueError as e:
    ok("baska hedefin paketi reddediliyor", True, str(e)[:55])
    ok("mesaj ne yapmasi gerektigini soyluyor",
       "dogru paketi" in str(e) or "hedefi" in str(e))

# (c) yol gecisi tasiyan zip: uye ATLANMALI, dosya disari YAZILMAMALI
kotu_zip = GECICI / "kotu.zip"
with zipfile.ZipFile(kotu_zip, "w") as z:
    z.writestr("paket.json", json.dumps({"surum": 1, "hedef": HEDEF}))
    z.writestr(f"{HEDEF}/results/iyi.csv", "iyi")
    z.writestr("../disari.csv", "kotu")
    z.writestr(f"{HEDEF}/../../disari2.csv", "kotu")
    z.writestr(f"{HEDEF}/bin/vina", "ikili")
    z.writestr(f"{HEDEF}/results/zararli.exe", "MZ")
HEDEF_ALAN = GECICI / "kotu_alan"
HEDEF_ALAN.mkdir(parents=True, exist_ok=True)
kb = DP.paketi_ac(kotu_zip, HEDEF_ALAN)
ok("iyi dosya yazildi", (HEDEF_ALAN / HEDEF / "results" / "iyi.csv").is_file())
ok("yol gecisi diske YAZILMADI",
   not (GECICI / "disari.csv").exists() and not (GECICI / "disari2.csv").exists())
ok("izinsiz klasor yazilmadi",
   not (HEDEF_ALAN / HEDEF / "bin").exists())
ok("izinsiz uzanti yazilmadi",
   not (HEDEF_ALAN / HEDEF / "results" / "zararli.exe").exists())
ok("atlananlar SAYILIYOR (sessizce atilmiyor)", len(kb["atlanan"]) == 4,
   f"{len(kb['atlanan'])} atlandi: {kb['atlanan']}")
ok("atlananlar kullaniciya yaziliyor",
   "ATLANDI" in DP.acilis_metni(kb))

# (d) daha yeni surumle uretilmis paket
yeni_surum = GECICI / "yeni_surum.zip"
with zipfile.ZipFile(yeni_surum, "w") as z:
    z.writestr("paket.json", json.dumps({"surum": DP.PAKET_SURUMU + 1,
                                         "hedef": HEDEF}))
try:
    DP.paketi_ac(yeni_surum, YENI)
    ok("daha yeni surum reddediliyor", False, "acildi")
except ValueError as e:
    ok("daha yeni surum reddediliyor", True, str(e)[:55])

# (e) zip bombasi: cok fazla uye
ok("uye sayisi sinirli", DP.EN_COK_UYE <= 100_000, str(DP.EN_COK_UYE))
ok("acilmis boyut sinirli",
   DP.EN_COK_ACILMIS <= 4 * 1024 ** 3, f"{DP.EN_COK_ACILMIS/1e9:.1f} GB")
# Gercek bir 2 GB'lik zip uretmek yerine SINIRI kuculterek olculuyor:
# sinanan sey sinirin degeri degil, sinirin GERCEKTEN uygulanip
# uygulanmadigi. Denetim acmadan ONCE, kunye okunduktan sonra yapiliyor.
bomba = GECICI / "bomba.zip"
with zipfile.ZipFile(bomba, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("paket.json", json.dumps({"surum": 1, "hedef": HEDEF}))
    z.writestr(f"{HEDEF}/results/kocaman.csv", "x" * 5000)
_eski_sinir = DP.EN_COK_ACILMIS
DP.EN_COK_ACILMIS = 100
try:
    DP.paketi_ac(bomba, GECICI / "bomba_alan")
    ok("sisirilmis paket reddediliyor", False, "acildi")
except ValueError as e:
    ok("sisirilmis paket reddediliyor", True, str(e)[:55])
finally:
    DP.EN_COK_ACILMIS = _eski_sinir
ok("sinir asilinca hicbir dosya yazilmadi",
   not (GECICI / "bomba_alan" / HEDEF).exists())
_eski_uye = DP.EN_COK_UYE
DP.EN_COK_UYE = 1
try:
    DP.paketi_ac(bomba, GECICI / "bomba_alan2")
    ok("cok uyeli paket reddediliyor", False, "acildi")
except ValueError as e:
    ok("cok uyeli paket reddediliyor", True, str(e)[:55])
finally:
    DP.EN_COK_UYE = _eski_uye

print("\n--- 8) Kullaniciya ne soyleniyor ---")
m = DP.ozet_metni(d_bilgi)
ok("indirilecek BOYUT yaziliyor", "MB" in m)
ok("dosya sayisi yaziliyor", "Dosya sayisi" in m)
ok("icinde olmayanlar yaziliyor", "OLMAYANLAR" in m)
ok("devam paketinde hangi asamalardan devam edilebilecegi yaziliyor",
   "devam edilebilir" in m)
ms = DP.ozet_metni(s_bilgi)
ok("sonuc paketinin DEVAM ICIN OLMADIGI yaziliyor",
   "DEVAM ETMEK ICIN DEGIL" in ms)
ok("iki metin birbirine karismiyor",
   ("DEVAM ETMEK ICIN DEGIL" in ms) and ("DEVAM ETMEK ICIN DEGIL" not in m))
_bos_bilgi = dict(bilgi, devam_edilebilir_asamalar=[])
ok("devam edilemeyen pakette bu ACIKCA soyleniyor",
   "DIKKAT" in DP.acilis_metni(_bos_bilgi))

print("\n" + "=" * 70)
print(f"GECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
