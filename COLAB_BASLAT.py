# =====================================================================
#  HANGI HUCREYI SECMELIYIM?  (bu blok UC DOSYADA DA AYNIDIR)
#
#    ARAYUZ_BASLAT.py   <-- NORMALDE BUNU SEC.
#                           Kurulumu da yapar, sonra bir web baglantisi
#                           basar. Bundan sonra kimse komut yazmaz:
#                           hedefi sec, molekulunu yukle, tusa bas.
#
#    KUR_VE_CALISTIR.py     Web arayuzu ISTEMIYORSAN. Kurulumu yapar ve
#                           TEK bir kosumu dogrudan baslatir. Ayarlari
#                           komut satirindan vermek isteyenler icin.
#
#    COLAB_BASLAT.py        YALNIZCA kurulum; hicbir sey kosturmaz.
#                           Klasorleri hazirlar, zip'i yerine acar.
#                           Once kurup sonra kendi komutunu yazacaksan.
#
#  Ucu de ayni araci kurar ve ayni sonuclari uretir; fark yalnizca
#  kurulumdan SONRA ne oldugudur. Emin degilsen ARAYUZ_BASLAT.py.
#
#  (Ucunun TEK dosyada birlesmesi ayri bir acik is: DUZELTILECEKLER A9.
#   O birlesme Colab'da denenmeden yapilamaz, bu yuzden simdilik uc
#   dosya duruyor ama hangisinin secilecegi artik yaziyor -- A18 fark 5.)
# =====================================================================
# =====================================================================
#  OnkoSilico — TEK HUCRELIK KURULUM
#  Bu hucreyi bos bir Colab not defterine yapistir ve calistir.
#  Drive'i baglar, klasorleri kurar, zip'i ister, yerine acar.
# =====================================================================
import os
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path("/content/drive/MyDrive/OnkoSilico")
# Asama klasorleri (interim/results/...) ARTIK BURADA ACILMIYOR: hedef
# secilebilir oldugu icin her hedefin ciktisi kendi klasorune gidiyor
# (<hedef>/results ...). Bunlari burada bos bos acmak, EGFR'yi eski duz
# duzene sabitliyordu. Klasorleri asamalar config.ensure_dirs() ile
# kendileri aciyor; var olan eski kurulumlar oldugu gibi korunuyor.
SUBDIRS = ["src", "input", "bin"]
STAGE_FILES = ["common.py", "config.py", "00_setup.py", "01_data_prep.py",
               "02_bbb_admet.py", "03_dl_screening.py", "04_docking.py",
               "05_rescoring.py", "06_consensus_ranking.py", "07_yayinla.py",
               "run_all.py"]

print("=" * 66)

# --- 1) Colab mi? ----------------------------------------------------
try:
    from google.colab import drive, files  # type: ignore
except ImportError:
    sys.exit("Bu hucre Google Colab icin yazildi. "
             "colab.research.google.com uzerinde calistir.")

# --- 2) Drive'i bagla ------------------------------------------------
if not Path("/content/drive/MyDrive").exists():
    print("Google Drive baglaniyor — acilan pencerede hesabini sec ve izin ver.")
    drive.mount("/content/drive")
else:
    print("Google Drive zaten bagli.")

# --- 3) Klasorleri kur -----------------------------------------------
for d in SUBDIRS:
    (ROOT / d).mkdir(parents=True, exist_ok=True)
print(f"Klasorler hazir: {ROOT}")

# --- 4) src/ eksikse zip iste ----------------------------------------
def missing_files():
    return [f for f in STAGE_FILES if not (ROOT / "src" / f).exists()]


eksik = missing_files()
if eksik:
    print(f"\nsrc/ icinde {len(eksik)} dosya eksik: {', '.join(eksik[:3])}...")
    print(">>> OnkoSilico_FIXED.zip dosyasini SEC (Dosya Sec dugmesi):")
    yuklenen = files.upload()
    if not yuklenen:
        sys.exit("Hic dosya yuklenmedi. Hucreyi tekrar calistir.")

    for ad in yuklenen:
        if not ad.lower().endswith(".zip"):
            print(f"  atlandi (zip degil): {ad}")
            continue
        print(f"\n{ad} aciliyor...")
        with zipfile.ZipFile(ad) as z:
            kopyalanan = 0
            for uye in z.namelist():
                if uye.endswith("/"):
                    continue
                parcalar = Path(uye).parts
                tabanad = Path(uye).name
                # zip'in icinde src/<dosya> veya dogrudan <dosya> olabilir
                if tabanad in STAGE_FILES:
                    hedef = ROOT / "src" / tabanad
                elif tabanad.endswith(".ipynb"):
                    hedef = ROOT / "notebooks" / tabanad
                    hedef.parent.mkdir(parents=True, exist_ok=True)
                elif tabanad.endswith(".md") or tabanad == "COLAB_BASLAT.py":
                    # belgeler ve bu betigin kendisi kokte dursun
                    hedef = ROOT / tabanad
                else:
                    continue
                with z.open(uye) as kaynak, open(hedef, "wb") as cikti:
                    shutil.copyfileobj(kaynak, cikti)
                kopyalanan += 1
            print(f"  {kopyalanan} dosya yerine kopyalandi")
        os.remove(ad)
else:
    print("\nsrc/ zaten tam — zip yuklemeye gerek yok.")

# --- 5) Denetim ------------------------------------------------------
print("\n" + "=" * 66)
eksik = missing_files()
if eksik:
    print(f"!! HALA EKSIK ({len(eksik)}): {', '.join(eksik)}")
    print("   Dogru zip'i (OnkoSilico_FIXED.zip) yukledigini kontrol et.")
else:
    print(f"src/ TAM — {len(STAGE_FILES)} dosya yerinde.")

# CMNPD kutuphanesi var mi?
UZANTILAR = (".sdf", ".sdf.gz", ".csv", ".csv.gz", ".tsv", ".txt", ".smi", ".zip")
DISLA = ("admet", "swissadme", "bbb_", "consensus", "chembl", "top10")
adaylar = [p for p in (ROOT / "input").iterdir()
           if p.is_file() and p.name.lower().endswith(UZANTILAR)
           and not any(x in p.name.lower() for x in DISLA)]
if adaylar:
    print("\ninput/ icindeki bilesik kutuphanesi adaylari:")
    for p in sorted(adaylar, key=lambda q: -q.stat().st_size):
        print(f"   {p.stat().st_size/1e6:8.2f} MB  {p.name}")
else:
    print("\n!! input/ BOS — CMNPD dosyasi gerekli.")
    print("   cmnpd.org -> Downloads'tan indirip su klasore koy:")
    print(f"   {ROOT / 'input'}")
    print("   (Drive'a tarayicidan surukle-birak ile yukleyebilirsin.)")

# --- 6) Ortam degiskeni + sonraki adim -------------------------------
os.environ["GBM_ROOT"] = str(ROOT)
print("\n" + "=" * 66)
if eksik or not adaylar:
    print("EKSIKLER VAR — yukaridaki '!!' satirlarini hallet, sonra bu hucreyi")
    print("tekrar calistir. src/ tamamsa zip bir daha istenmez.")
else:
    print("HER SEY HAZIR.")
print("\nSIRADAKI HUCRE (yeni hucre ac, bunu yapistir — 10-15 dk):")
print()
print("  %cd /content/drive/MyDrive/OnkoSilico")
print("  !python src/run_all.py --from 0 --smoke")
print()
print("Duman testi gectikten SONRA tam kosu:")
print()
print("  !python src/run_all.py --from 0")
print()
print("Nihai cikti: <hedef>/results/top10_lead_candidates.csv")
print()
print("Baska bir reseptore kosmak icin:")
print("  !python src/hedefler.py                      # hedef katalogu")
print("  !python src/run_all.py --hedef vegfr2        # ornek")
print("  !python src/run_all.py --hedef hedefim.json  # kendi tanimin")
print("=" * 66)
