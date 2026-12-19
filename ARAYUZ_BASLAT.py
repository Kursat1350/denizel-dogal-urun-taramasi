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
#  TEK HUCRE: web arayuzunu baslat
#
#  Bunu Colab'da bos bir hucreye yapistir ve calistir. Hucre bir
#  https://....gradio.live baglantisi basar; bundan sonra Colab'a bir daha
#  dokunmak gerekmez — herkes o baglantiya girip TUSA BASARAK kosturur.
#
#  ONCE: Runtime -> Change runtime type -> T4 GPU -> Save
#  (runtime degistirmek paketleri siler, o yuzden ONCE o yapilir)
#
#  NOT: hucre CALISIR DURUMDA kalmalidir — sunucu bu hucrenin icinde kosar.
#  Hucreyi durdurursan baglanti kapanir (pipeline'in tamamlanmis isi
#  Drive'da kalir, kaybolmaz).
# =====================================================================
import io
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path("/content/drive/MyDrive/OnkoSilico")
STAGE_FILES = ["common.py", "config.py", "00_setup.py", "01_data_prep.py",
               "02_bbb_admet.py", "03_dl_screening.py", "04_docking.py",
               "05_rescoring.py", "06_consensus_ranking.py", "07_yayinla.py",
               "run_all.py",
               # config.py bunu import eder -> YOKSA HICBIR ASAMA CALISMAZ
               "hedefler.py",
               # AŞAMA 3 bunu import eder; AŞAMA 7 ligand defterini ondan okur
               "ligand_defteri.py",
               # AŞAMA 1/2/3/4 bunu import eder (paylaşılan önbellek)
               "onbellek.py",
               # AŞAMA 6 ve app/sonuclar.py bunu import eder (çapraz hedef
               # analizi). tests/test_baslatici.py bu modülü listede
               # bulamayınca DÜŞTÜ: listeye girmeyen yeni bir src modülü
               # Colab'a hiç kopyalanmıyor ve ilk import'ta çöküyor.
               "capraz_hedef.py", "kapak.py",
               # AŞAMA 2 bunu import eder (etiket filtreleri ve eşiklerin
               # kaynakları). Aynı tuzak üçüncü kez: listeye girmeyen yeni
               # bir src modülü Colab'a kopyalanmıyor.
               "filtreler.py",
               # kapak.py bunu import eder (tek ana sayfanın hedef
               # bölümlerini yayınlanmış sayfalardan çıkarıyor, A33).
               # Aynı tuzak DÖRDÜNCÜ kez kuruldu ve yine aynı test
               # yakaladı: listeye girmeyen yeni bir src modülü Colab'a
               # hiç kopyalanmıyor, kapak.py ilk import'ta çöküyor.
               "sonuc_gorunumu.py"]
# alanlar.py EKSİKTİ ve bu sessiz bir çökmeydi: arayuz.py onu import ediyor,
# yani Colab yolu ilk import'ta çökerdi. Testin src/ için yaptığı kapsama
# denetimi app/ için yoktu; artık var.
APP_FILES = ["arayuz.py", "is_yoneticisi.py", "sonuclar.py",
             "alanlar.py", "temizlik.py", "hata_bildirimi.py"]
# Belge yonlendirmesi ADA degil, KLASORE de bakmali. Yoksa zip'e eklenen
# tests/README.md, koktaki README.md'nin UZERINE yaziliyordu — yonlendirme
# yalnizca dosya adina bakiyordu ve iki dosyanin adi ayni.
ALT_KLASORLER = ("src", "app", "tests", "notebooks")
# Zip'in ARAYUZLU surum oldugunun izi. Dosya adlarina bakmak yetmez:
# eski bir zip'te app/ klasoru hic yoktur.
IZ_RUN = '["--install-deps"]'


def temel_ad(uye: str) -> str:
    """Zip uye adindan dosya adi. Windows'ta yapilmis zip'te ayirici TERS
    BOLU olabilir; Linux'ta Path bunu ayirici saymaz, bu yuzden elle."""
    return uye.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]


def uye_dizini(uye: str) -> str:
    parcalar = uye.replace("\\", "/").rstrip("/").split("/")
    return parcalar[-2] if len(parcalar) >= 2 else ""


# --- 1) Drive ---------------------------------------------------------
try:
    from google.colab import drive, files  # type: ignore

    COLAB = True
except ImportError:
    COLAB = False
    print("(Colab disinda calisiyor — Drive baglanmayacak)")

if COLAB and not Path("/content/drive/MyDrive").exists():
    print("Drive baglaniyor — acilan pencerede izin ver.")
    drive.mount("/content/drive")

# Asama klasorleri (interim/results/...) ARTIK BURADA ACILMIYOR: hedef
# secilebilir oldugu icin her hedefin ciktisi kendi klasorune gidiyor
# (<hedef>/results ...). Bunlari burada bos bos acmak, EGFR'yi eski duz
# duzene sabitliyordu. Klasorleri asamalar config.ensure_dirs() ile
# kendileri aciyor; var olan eski kurulumlar oldugu gibi korunuyor.
for d in ("src", "app", "tests", "input", "bin", "notebooks"):
    (ROOT / d).mkdir(parents=True, exist_ok=True)

# --- 2) GPU ----------------------------------------------------------
try:
    import torch

    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("\n!! GPU KAPALI — AŞAMA 1-4 calisir ama GNINA (AŞAMA 5) calismaz.")
        print("   Runtime -> Change runtime type -> T4 GPU -> Save")
except ImportError:
    pass

# --- 3) Zip'i al: src/ ve app/ guncelle ------------------------------
if COLAB:
    print("\n>>> OnkoSilico_FIXED.zip dosyasini sec:")
    yuklenen = files.upload()
    zipler = [a for a in yuklenen if a.lower().endswith(".zip")]
    if not zipler:
        sys.exit("Zip secilmedi. Hucreyi tekrar calistir.")

    yazilan_src: list = []
    yazilan_app: list = []
    tum_uyeler: list = []
    for ad in zipler:
        # Diskteki ada degil, YUKLENEN BAYTLARA bakiyoruz: Colab ayni adli
        # dosya varsa diske 'ad (1).zip' yaziyor ve eski zip acilabiliyordu.
        with zipfile.ZipFile(io.BytesIO(yuklenen[ad])) as z:
            for uye in z.namelist():
                tum_uyeler.append(uye)
                if uye.endswith(("/", "\\")):
                    continue
                nm = temel_ad(uye)
                dz = uye_dizini(uye)
                if nm.endswith(".ipynb"):
                    hedef = ROOT / "notebooks" / nm
                elif dz == "app" and nm in APP_FILES:
                    hedef = ROOT / "app" / nm
                    yazilan_app.append(nm)
                elif dz == "src" and nm.endswith(".py"):
                    # YAPISAL yonlendirme. ESKIDEN burada yalnizca
                    # STAGE_FILES izin listesi vardi ve listede olmayan yeni
                    # bir modul SESSIZCE dusuyordu -- ustelik baslatici
                    # "src/: 11/11 dosya" diye BASARILI rapor veriyordu.
                    # OLCULEN SONUC: src/hedefler.py (config.py onu import
                    # eder, yani her asama) ve src/ligand_defteri.py
                    # (AŞAMA 3 onu import eder) Colab'a HIC kopyalanmiyordu.
                    # Yani 560dc58'den beri Colab yolu ilk import'ta
                    # ModuleNotFoundError ile cokuyordu.
                    # Artik src/ icindeki her .py gider; izin listesi yalnizca
                    # EKSIKLIK RAPORU icin kullanilir.
                    hedef = ROOT / "src" / nm
                    yazilan_src.append(nm)
                elif dz != "tests" and nm in STAGE_FILES:
                    # Duz (klasorsuz) eski zip'ler icin geriye donuk yol.
                    hedef = ROOT / "src" / nm
                    yazilan_src.append(nm)
                elif dz == "tests":
                    hedef = ROOT / "tests" / nm
                elif (nm.endswith(".md") or nm in ("COLAB_BASLAT.py",
                                                   "KUR_VE_CALISTIR.py",
                                                   "ARAYUZ_BASLAT.py")) \
                        and dz not in ALT_KLASORLER:
                    hedef = ROOT / nm
                else:
                    continue
                hedef.parent.mkdir(parents=True, exist_ok=True)
                hedef.write_bytes(z.read(uye))
        try:
            os.remove(ad)
        except OSError:
            pass

    print(f"  src/ : {len(set(yazilan_src))} / {len(STAGE_FILES)} dosya")
    print(f"  app/ : {len(set(yazilan_app))} / {len(APP_FILES)} dosya")

    eksik_src = [f for f in STAGE_FILES if f not in set(yazilan_src)]
    eksik_app = [f for f in APP_FILES if f not in set(yazilan_app)]
    if eksik_src or eksik_app:
        print("\n!! Zip'ten su dosyalar ALINAMADI:")
        if eksik_src:
            print(f"   src/: {eksik_src}")
        if eksik_app:
            print(f"   app/: {eksik_app}  <-- arayuzsuz (eski) zip olabilir")
        print("\n   Zip'in icinde bulunanlar:")
        for uye in tum_uyeler[:50]:
            print(f"     {uye}")
        sys.exit("\nArayuzlu OnkoSilico_FIXED.zip ile tekrar dene.")

    if IZ_RUN not in (ROOT / "src" / "run_all.py").read_text(errors="replace"):
        sys.exit("src/run_all.py ESKI surum. Yeni zip ile tekrar dene.")
    print("  surum dogrulandi")

# --- 4) Arayuzun ihtiyaci: gradio -------------------------------------
# Pipeline'in kendi paketleri AŞAMA 0'da kuruluyor; burada yalnizca arayuz
# icin gerekli olan kurulur, boylece sayfa hemen acilir.
print("\ngradio kuruluyor (ilk kurulumda ~1 dakika)…")
kur = subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                      "gradio>=4.44"], capture_output=True, text=True)
if kur.returncode != 0:
    print(kur.stdout[-2000:])
    print(kur.stderr[-2000:])
    sys.exit("gradio kurulamadi.")
try:
    import gradio  # noqa: F401

    print(f"  gradio {gradio.__version__}")
except ImportError:
    sys.exit("gradio kuruldu ama import edilemedi. Runtime -> Restart session "
             "yap ve bu hucreyi tekrar calistir.")

# --- 5) Sunucuyu BU hucrenin icinde baslat ----------------------------
# Alt surec olarak baslatmiyoruz: hucre bittiginde Colab alt surecleri
# oldurebiliyor ve baglanti sessizce kopuyordu. Burada dogrudan kosuyor.
os.environ["GBM_ROOT"] = str(ROOT)
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)

import arayuz  # noqa: E402  (ROOT/app icinden)

# VARSAYILAN: SIFRE YOK. Istersen bu hucreden ONCE ONKO_KULLANICI ve
# ONKO_SIFRE ortam degiskenlerini ver; ikisi de doluysa giris sorulur.
# Giris bilgisi kodda/depoda TUTULMAZ (DUZELTILECEKLER A37).
if bool(arayuz.KULLANICI) != bool(arayuz.SIFRE):
    raise SystemExit("Giris bilgisi YARIM: ONKO_KULLANICI ve ONKO_SIFRE "
                     "IKISI BIRDEN verilmeli (ya da ikisi de bos birakilmali).")
_giris = arayuz.giris_gerekli(arayuz.KULLANICI, arayuz.SIFRE)

print("\n" + "=" * 70)
print("  ARAYUZ BASLIYOR")
print("  Asagida 'Running on public URL: https://....gradio.live' satirini bul.")
print("  O baglantiyi paylasabilirsin (yaklasik 72 saat gecerli).")
if _giris:
    arayuz.giris_yazdir(arayuz.KULLANICI)
else:
    print("  Giris sifresi YOK: baglantiyi bilen herkes bu oturumda kosu")
    print("  baslatabilir. Baglantiyi yalniz guvendigin kisilerle paylas.")
print()

demo = arayuz.arayuz_kur()
demo.queue(max_size=32).launch(
    share=True,
    auth=(arayuz.kimlik_fonksiyonu(arayuz.KULLANICI, arayuz.SIFRE)
          if _giris else None),
    auth_message=arayuz.GIRIS_NOTU if _giris else None, show_error=True,
    allowed_paths=arayuz.INDIRILEBILIR_YOLLAR)
