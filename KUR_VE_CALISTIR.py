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
#  TEK HUCRE: zip'i al -> src/ guncelle -> pipeline'i baslat
#  Colab'da bos bir hucreye yapistir ve calistir.
#  ONCE: Runtime -> Change runtime type -> T4 GPU -> Save
# =====================================================================
import io
import os
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path

from google.colab import drive, files  # type: ignore

ROOT = Path("/content/drive/MyDrive/OnkoSilico")
STAGE_FILES = ["common.py", "config.py", "00_setup.py", "01_data_prep.py",
               "02_bbb_admet.py", "03_dl_screening.py", "04_docking.py",
               "05_rescoring.py", "06_consensus_ranking.py", "07_yayinla.py",
               "run_all.py"]
# src/run_all.py'nin GUNCEL surumunde mutlaka bulunan iz: ASAMA 0'a verilen
# bayrak listesi. Eski surumde bu liste BOSTU, yani kurulum yalnizca
# dogrulaniyor, pip paketleri KURULMUYORDU. Dikkat: duz "--install-deps"
# aramak yetmez, o dizgi dosyanin aciklama satirinda da geciyor.
IZ = '["--install-deps"]'


def temel_ad(uye: str) -> str:
    """Zip uye adindan dosya adini cikar.

    DUZELTME (KRITIK): eskiden `Path(uye).name` kullaniliyordu. Windows'ta
    yapilmis bir zip'in uye adlari TERS BOLU ile ayrilabiliyor
    ('src\\00_setup.py'). Linux'ta (Colab) `Path` ters boluyu ayirici
    SAYMAZ, dolayisiyla .name butun dizgiyi dondurur ve hicbir dosya
    STAGE_FILES ile eslesmezdi -> "src/ guncellendi: 0 / 10 dosya".
    Windows'ta ayni kod 10/10 verdigi icin yerel test bunu yakalamadi.
    """
    return uye.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]


# --- 1) Drive ---------------------------------------------------------
if not Path("/content/drive/MyDrive").exists():
    print("Drive baglaniyor — acilan pencerede izin ver.")
    drive.mount("/content/drive")
# Asama klasorleri (interim/results/...) ARTIK BURADA ACILMIYOR: hedef
# secilebilir oldugu icin her hedefin ciktisi kendi klasorune gidiyor
# (<hedef>/results ...). Bunlari burada bos bos acmak, EGFR'yi eski duz
# duzene sabitliyordu. Klasorleri asamalar config.ensure_dirs() ile
# kendileri aciyor; var olan eski kurulumlar oldugu gibi korunuyor.
for d in ("src", "input", "bin", "notebooks"):
    (ROOT / d).mkdir(parents=True, exist_ok=True)

# --- 2) GPU uyarisi ---------------------------------------------------
try:
    import torch

    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("\n!! GPU KAPALI — ASAMA 1-4 calisir ama GNINA (ASAMA 5) calismaz.")
        print("   Istersen simdi durdur: Runtime -> Change runtime type")
        print("   -> T4 GPU -> Save, sonra bu hucreyi tekrar calistir.")
        print("   (Runtime degistirmek paketleri siler, o yuzden ONCE o yapilir.)")
except ImportError:
    pass

# --- 3) zip'i al ve src/'yi GUNCELLE (eski dosyalar uzerine yazilir) --
print("\n>>> OnkoSilico_FIXED.zip dosyasini sec:")
yuklenen = files.upload()
zipler = [a for a in yuklenen if a.lower().endswith(".zip")]
if not zipler:
    sys.exit("Zip secilmedi. Hucreyi tekrar calistir.")

yazilan: list = []
tum_uyeler: list = []
for ad in zipler:
    # Diskteki dosya adi yerine DOGRUDAN yuklenen baytlar kullaniliyor:
    # Colab ayni adli bir dosya varsa diske 'ad (1).zip' olarak yaziyor,
    # o durumda dosya adiyla acmak yanlis/eski zip'i acabilirdi.
    with zipfile.ZipFile(io.BytesIO(yuklenen[ad])) as z:
        for uye in z.namelist():
            tum_uyeler.append(uye)
            if uye.endswith(("/", "\\")):
                continue
            nm = temel_ad(uye)
            if nm.endswith(".ipynb"):
                hedef = ROOT / "notebooks" / nm
            elif nm.endswith(".md") or nm in ("COLAB_BASLAT.py",
                                              "KUR_VE_CALISTIR.py"):
                hedef = ROOT / nm
            elif nm in STAGE_FILES:
                hedef = ROOT / "src" / nm
                yazilan.append(nm)
            else:
                continue
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_bytes(z.read(uye))
    try:
        os.remove(ad)
    except OSError:
        pass

print(f"  src/ guncellendi: {len(set(yazilan))} / {len(STAGE_FILES)} dosya")

# DUZELTME: eskiden 0 dosya yazilsa bile devam ediliyordu; Drive'daki ESKI
# kod kosuyor ve ayni hatayla cokuyordu. Artik burada duruyoruz.
eksik = [f for f in STAGE_FILES if f not in set(yazilan)]
if eksik:
    print("\n!! Zip'ten su dosyalar ALINAMADI:")
    print(f"   {eksik}")
    print("\n   Zip'in icinde bulunanlar:")
    for uye in tum_uyeler[:40]:
        print(f"     {uye}")
    sys.exit("\nYanlis ya da eski zip secilmis olabilir. Dogru dosya: "
             "OnkoSilico_FIXED.zip (500 KB civari).")

# Icerik dogrulamasi: dosya adlari dogru olsa bile surum eski olabilir.
if IZ not in (ROOT / "src" / "run_all.py").read_text(errors="replace"):
    sys.exit("src/run_all.py ESKI surum (kurulum adimi eksik). Yeni "
             "OnkoSilico_FIXED.zip ile tekrar dene.")
print("  surum dogrulandi: run_all.py kurulumu da yapiyor")

# --- 4) CMNPD var mi --------------------------------------------------
DISLA = ("admet", "swissadme", "bbb_", "consensus", "chembl", "top10")
UZANTI = (".sdf", ".sdf.gz", ".csv", ".csv.gz", ".tsv", ".txt", ".smi", ".zip")
adaylar = [p for p in (ROOT / "input").iterdir()
           if p.is_file() and p.name.lower().endswith(UZANTI)
           and not any(x in p.name.lower() for x in DISLA)]
if not adaylar:
    sys.exit(f"input/ BOS. CMNPD dosyasini buraya koy: {ROOT / 'input'}\n"
             "cmnpd.org -> Downloads")
print(f"  CMNPD: {max(adaylar, key=lambda p: p.stat().st_size).name}")

# --- 5) Pipeline ------------------------------------------------------
print("\n" + "=" * 70)
print("PIPELINE BASLIYOR — ilk kurulum birkac dakika surer")
print("=" * 70 + "\n")
os.chdir(ROOT)

# DUZELTME (KRITIK): eskiden `subprocess.run([...])` kullaniliyordu.
# Jupyter/Colab yalnizca Python duzeyindeki sys.stdout'u hucreye yonlendirir;
# alt surecin 1 numarali dosya tanimlayicisi cekirdek gunlugune gider.
# Sonuc: pipeline'in TUM ciktisi (ve hata mesajlari) kaybolup kullaniciya
# yalnizca "rc=1" goruntulenmesiydi. Artik ciktiyi boruyla okuyup
# satir satir basiyoruz, boylece hatalar hucrede gorunuyor.
ortam = dict(os.environ, PYTHONUNBUFFERED="1")
t_bas = time.time()
surec = subprocess.Popen(
    [sys.executable, "-u", "src/run_all.py", "--from", "0", "--smoke"],
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    text=True, bufsize=1, errors="replace", env=ortam)
assert surec.stdout is not None

# NABIZ: apt-get / pip / 1.28 GB indirme gibi adimlar dakikalarca surebiliyor.
# Cikti akmazsa "takildi mi, calisiyor mu" ayirt edilemiyordu; artik 60 saniye
# sessizlikten sonra gecen sure basiliyor.
son_satir_zamani = [time.time()]
son_satir_metni = [""]
bitti = threading.Event()


def nabiz() -> None:
    while not bitti.wait(20):
        sessiz = time.time() - son_satir_zamani[0]
        if sessiz >= 60:
            # DUZELTME: eskiden hep "apt/pip/indirme" yaziyordu, oysa takilma
            # AŞAMA 2'deki konformer uretimindeydi. Artik en son gelen satir
            # gosteriliyor; nerede beklendigi dogrudan okunabiliyor.
            print(f"    ... {sessiz:.0f} s sessiz, surec CALISIYOR "
                  f"(toplam {(time.time() - t_bas)/60:.1f} dk). "
                  f"Son satir: {son_satir_metni[0][:90] or '(yok)'}",
                  flush=True)
            son_satir_zamani[0] = time.time()


nabiz_ipligi = threading.Thread(target=nabiz, daemon=True)
nabiz_ipligi.start()
try:
    for satir in surec.stdout:
        son_satir_zamani[0] = time.time()
        if satir.strip():
            son_satir_metni[0] = satir.strip()
        print(satir, end="", flush=True)
    rc = surec.wait()
finally:
    bitti.set()
print(f"\n(toplam sure: {(time.time() - t_bas)/60:.1f} dakika)")

print("\n" + "=" * 70)
if rc == 0:
    print("DUMAN TESTI GECTI. Tam kosu icin yeni hucrede:")
    print("  !cd /content/drive/MyDrive/OnkoSilico && "
          "python src/run_all.py --from 0\n"
      "Baska bir reseptor: python src/run_all.py --hedef vegfr2 "
      "(liste: python src/hedefler.py)")
else:
    print(f"HATA (rc={rc}). Yukaridaki [DIKKAT] / [UYARI] satirlarina bak.")
    print("Colab 'Restart session' dediyse: yeniden baslat ve bu hucreyi")
    print("tekrar calistir (binary'ler Drive'da kaldi, yeniden inmez).")
print("=" * 70)
