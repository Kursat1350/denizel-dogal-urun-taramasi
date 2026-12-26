"""
config.py — OnkoSilico: tüm ayarlar tek yerde.

HEDEF ARTIK SEÇİLEBİLİR. Varsayılan hâlâ EGFR/GBM'dir (projenin doğrulanmış
hedefi), ama istenen her reseptörle koşulabilir:
  --hedef vegfr2                 # gömülü katalog (python src/hedefler.py)
  --hedef CHEMBL279/4ASD         # katalogda olmayan hedef
  --hedef hedefim.json           # kendi tanımın
  export GBM_HEDEF=vegfr2        # bayrak geçilmeyen her yerde geçerli

Varsayılan hedef:
  Hastalık      : Glioblastoma (GBM)
  Hedef         : İnsan EGFR kinaz alanı
  ChEMBL target : CHEMBL203
  PDB           : 1M17 (2.6 A, ko-kristal ligand AQ4 = Erlotinib)
  Ligand kaynağı: CMNPD (https://www.cmnpd.org/ -> Downloads)

Ortam değişkeni ile kök dizin değiştirilebilir:
  export GBM_ROOT=/content/drive/MyDrive/OnkoSilico
  export GBM_ROOT=~/OnkoSilico        # yerel / WSL2
GNINA'sız (GPU'suz) mod:
  export GBM_GNINA=0

DİZİN DÜZENİ: her hedefin kendi klasörü var (results/docking/logs birbirine
karışmasın diye) — bkz. "0b. Dizinler".
"""

from __future__ import annotations

import os
import platform as _platform
import sys as _sys
from pathlib import Path
from typing import Any, Dict, List, Optional

_sys.path.insert(0, str(Path(__file__).resolve().parent))
import hedefler  # noqa: E402  (yalnızca standart kütüphane kullanır)

# ----------------------------------------------------------------------------
# 0. Platform
# ----------------------------------------------------------------------------
# DÜZELTME: proje yalnızca Colab varsayıyordu. Artık yerel Linux/WSL2'de de
# koşuyor, çünkü AŞAMA 4 (Vina, salt CPU) sıradan bir dizüstünde bir gecede
# bitiyor ve Colab'ın ücretsiz katmanı yalnızca 2 vCPU veriyor — yani yerel
# makine çoğu zaman DAHA HIZLI. GPU gereken tek aşama 5'tir.
IS_WINDOWS = _sys.platform.startswith("win")
IS_MACOS = _sys.platform == "darwin"
IS_WSL = "microsoft" in _platform.uname().release.lower()
# DÜZELTME: tespit yalnizca `Path("/content").is_dir()` idi. Windows'ta
# "/content" GECERLI bir yoldur ve gecerli surucunun kokune cozulur; test
# makinesinde C:\content vardi ve proje kendini "Colab" sandi — yayinlanan
# raporun kunyesine yanlis platform yazildi. Artik once Colab'in kendi
# imzalari aranir, "/content" yalnizca Windows DISINDA delil sayilir.
def _colab_mu() -> bool:
    if "google.colab" in _sys.modules:
        return True
    if os.environ.get("COLAB_RELEASE_TAG"):       # Colab'in kendi degiskeni
        return True
    try:                                          # modul kurulu mu
        import importlib.util as _iu
        if _iu.find_spec("google.colab") is not None:
            return True
    except Exception:                             # noqa: BLE001
        pass
    return not IS_WINDOWS and Path("/content/drive").is_dir()


IS_COLAB = _colab_mu()


def platform_adi() -> str:
    if IS_COLAB:
        return "Colab"
    if IS_WSL:
        return "WSL2"
    if IS_WINDOWS:
        return "Windows"
    if IS_MACOS:
        return "macOS"
    return "Linux"


# ----------------------------------------------------------------------------
# 0b. Dizinler
# ----------------------------------------------------------------------------
# GBM_ROOT verilmemişse: Colab'da Drive, başka her yerde ev dizini. Eskiden
# yerel bir koşum /content/drive/... altına yazmaya çalışıp çöküyordu.
# ORTAM DEGISKENI ADLARI -- ONKO_ yeni, GBM_ eski ama CALISIR.
# Proje 17 Aralik 2026'da OnkoSilico adini aldi; degiskenler de ONKO_
# onekine gecti. GBM_ oneki SILINMEDI, cunku kullanicinin kendi kabuk
# profilinde, WSL betiklerinde ve Colab hucrelerinde yazili duruyor
# olabilir. Sessizce calismayi birakan bir ortam degiskeni, hatasiz ama
# YANLIS bir kosuma yol acar: ornegin GBM_ROOT yok sayilinca ev dizinine
# yazmaya baslanir ve eski sonuclar 'kayboldu' gibi gorunur. O yuzden
# eski ad okunuyor ama BIR KEZ uyari basiliyor.
_ESKI_ONEK_UYARILDI: set = set()


def ortam_oku(ad: str, varsayilan: Optional[str] = None) -> Optional[str]:
    """ONKO_<ad>'i oku; tanimli degilse eski GBM_<ad>'e dus.

    `ad` onek ICERMEZ: ortam_oku('ROOT') -> once ONKO_ROOT, sonra
    GBM_ROOT. Tanimli olmak ile bos olmak ayri seyler; bos string de bir
    degerdir ve varsayilani EZER (eski os.environ.get davranisi buydu).
    """
    yeni = os.environ.get("ONKO_" + ad)
    if yeni is not None:
        return yeni
    eski = os.environ.get("GBM_" + ad)
    if eski is not None:
        if ad not in _ESKI_ONEK_UYARILDI:
            _ESKI_ONEK_UYARILDI.add(ad)
            # stderr: stdout VERIDIR, ayristirilir (bkz. asagidaki not).
            print(f"  [eski ad] GBM_{ad} okundu. Yeni adi ONKO_{ad}; "
                  "eski ad calismaya devam ediyor.", file=_sys.stderr)
        return eski
    return varsayilan


_VARSAYILAN_KOK = ("/content/drive/MyDrive/OnkoSilico" if IS_COLAB
                   else str(Path.home() / "OnkoSilico"))
PROJECT_ROOT = Path(ortam_oku("ROOT", _VARSAYILAN_KOK)).expanduser()

# ESKI KOK ADI -- 17 Aralik 2026'da varsayilan klasor adi
# GBM_Marine_Screening'den OnkoSilico'ya dondu. Bir kullanicinin butun
# kosumlari eski klasorde duruyorsa, yeni ad SESSIZCE bos bir kok acar:
# hata yok, ama "sonuclarim kayboldu" denir. Tam da bu durumda -- yeni
# kok yok, eskisi var ve kullanici kok adresini kendisi VERMEMIS -- bir
# kez soyluyoruz. Klasoru kendiliginden tasimiyoruz: 700 ligandlik bir
# kosumu izinsiz tasimak, bulamamaktan daha kotu olabilir.
_ESKI_KOK_ADI = "GBM_Marine_Screening"


def _eski_kok_uyarisi() -> str:
    """Eski adli kok duruyorsa aciklayici metni dondur, yoksa bos."""
    if ortam_oku("ROOT") is not None:
        return ""                      # kullanici kokunu kendi verdi
    if PROJECT_ROOT.exists():
        return ""                      # yeni kok zaten duruyor
    eski = PROJECT_ROOT.parent / _ESKI_KOK_ADI
    if not eski.exists():
        return ""
    return (f"  [ad degisti] Varsayilan kok artik '{PROJECT_ROOT}'. "
            f"Eski adli klasor duruyor:\n"
            f"    {eski}\n"
            f"  Eski kosumlari kullanmak icin ya klasoru yeniden adlandir "
            f"ya da ONKO_ROOT ile adresi ver:\n"
            f"    export ONKO_ROOT=\"{eski}\"")


_UYARI = _eski_kok_uyarisi()
if _UYARI:
    # NEDEN stderr: 17 Aralik 2026'da bu iki uyari stdout'a basiliyordu ve
    # suit alti ayri yerde dustu -- cunku testler (ve betikler) asamalarin
    # ciktisini AYRISTIRIYOR; "print(GNINA_ETKIN)" gibi tek satirlik bir
    # ciktinin basina uyari girince deger okunamaz oldu. Tavsiye metni
    # stderr'e gider, stdout veri olarak kalir.
    print(_UYARI, file=_sys.stderr)

# Hedeften BAĞIMSIZ olan iki klasör paylaşılır:
#   input/ bileşik kütüphanesi (hangi reseptöre bakıldığıyla ilgisi yok)
#   bin/   vina / gnina binary'leri (1.9 GB'lik GNINA hedef başına inmesin)
INPUT_DIR = PROJECT_ROOT / "input"        # <-- bileşik dosyasını BURAYA koy

# bin/ ÇOK KULLANICILI kurulumda PAYLAŞILIR: GBM_BIN verilmişse BIN_DIR kökten
# bağımsız olur. Neden: her araştırmacının kendi çalışma alanı (= kendi
# GBM_ROOT'u) var, ama vina/gnina ikilileri kullanıcıya göre değişmez.
# Paylaşılmazsa GNINA 1.9 GB olarak her alan için yeniden inerdi. GBM_BIN
# verilmezse davranış eskisi gibidir (PROJECT_ROOT/bin).
_BIN_ORTAM = (ortam_oku("BIN") or "").strip()
BIN_DIR = (Path(_BIN_ORTAM).expanduser() if _BIN_ORTAM
           else PROJECT_ROOT / "bin")     # vina / gnina binary (kalıcı)

# DİZİN DÜZENİ — hedefe göre ayrılır:
#   PROJECT_ROOT/<hedef>/{interim,results,models,docking,figures,logs,site}
# Neden: aynı kök içinde iki hedef koşulduğunda docking/receptor.pdbqt,
# results/consensus_ranking.csv ve logs/*_summary.json ÇAKIŞIR. Üstelik
# çakışma sessizdir: EGFR için hazırlanmış reseptör dosyası VEGFR2 koşumunda
# "önbellek" sayılıp yeniden kullanılır ve sayfa yanlış hedefin sonucunu
# doğru hedefin adıyla yayınlar. Hiçbir denetim bunu yakalayamaz.
#
# GERİYE DÖNÜK UYUMLULUK: 2026-12 öncesi koşumlar düz düzen kullanıyordu
# (PROJECT_ROOT/results, .../logs). Varsayılan hedef (EGFR) seçiliyken ve kökte
# eski klasörler duruyorken düz düzen KORUNUR — eski koşum kaybolmasın.
# Başka bir hedefte düz düzen ASLA kullanılmaz (çakışma riski).
_ESKI_IZLER = ("interim", "results", "docking", "logs", "models")
_ALT_ADLAR = ("interim", "results", "models", "docking", "figures", "logs", "site")


def _duzen_koku(anahtar: str) -> Path:
    """Verilen hedef için alt kökü döndür (düz düzen uygunsa PROJECT_ROOT)."""
    hedef_dizin = PROJECT_ROOT / anahtar
    if hedef_dizin.exists():
        return hedef_dizin
    if anahtar == hedefler.VARSAYILAN_ANAHTAR:
        try:
            if any((PROJECT_ROOT / ad).is_dir() for ad in _ESKI_IZLER):
                return PROJECT_ROOT          # eski düz düzen korunuyor
        except OSError:
            pass
    return hedef_dizin


def duz_duzen() -> bool:
    """Düz (hedef klasörü olmayan) eski düzen mi kullanılıyor?"""
    return HEDEF_KOK == PROJECT_ROOT


# ----------------------------------------------------------------------------
# 1. Tekrarlanabilirlik
# ----------------------------------------------------------------------------
RANDOM_SEED = 42
VINA_SEED = 42
GNINA_SEED = 42

# ----------------------------------------------------------------------------
# 2. Hedef (reseptör) + hedefe bağlı dizinler
# ----------------------------------------------------------------------------
# Hedef tanımları hedefler.py'de. Burada yapılan iş: seçilen hedefi modül
# düzeyindeki adlara BAĞLAMAK, böylece aşama betikleri eskisi gibi
# `config.PDB_ID` yazmaya devam edebilir.
#
# Bir aşama betiği --hedef bayrağıyla çağrıldığında argparse config import
# edildikten SONRA çalışır; o yüzden hedef_sec() bağları yeniden kurar
# (common.hedef_bayragini_isle bunu yapar).

# Metal iyonları her hedefte reseptörde korunur; hedefin kendi koru_hetero
# listesi (FAD, HEM...) buna EKLENİR. Listede olmayan hetero rezidüler atılır
# AMA sessizce değil: adları raporlanır.
METAL_HETERO = ["ZN", "MG", "MN", "CA", "FE", "FE2", "CO", "CU", "NI"]

# Modifiye aminoasitler PROTEİNİN PARÇASIDIR: atılırsa zincirde boşluk kalır
# ve ligand sayılırsa yanlış cep seçilir (örnek: 1H1S'de fosfo-Thr160 = TPO).
MODIFIYE_REZIDULER = [
    "MSE", "SEP", "TPO", "PTR", "CSO", "CME", "CSD", "KCX", "LLP", "MLY",
    "M3L", "ALY", "HIC", "HYP", "SAC", "CSS", "OCS", "SNN", "PCA", "FME",
    "CGU", "NEP", "AGM", "DAL", "MEN", "TYS", "SMC", "CAS",
]

HEDEF: hedefler.Hedef
HEDEF_KOK: Path
INTERIM_DIR: Path
RESULTS_DIR: Path
MODELS_DIR: Path
DOCKING_DIR: Path
FIG_DIR: Path
LOG_DIR: Path
SITE_DIR: Path
ALL_DIRS: List[Path]


def hedef_sec(istek: Optional[str] = None, *, sessiz: bool = True
              ) -> hedefler.Hedef:
    """
    Hedefi seç ve hedefe bağlı tüm modül değişkenlerini yeniden bağla.

    `istek`: katalog anahtarı ('vegfr2'), 'CHEMBL279/4ASD' kısa biçimi veya
    bir .json dosyasının yolu. None -> GBM_HEDEF ortam değişkeni -> EGFR.
    """
    global HEDEF, HEDEF_KOK, INTERIM_DIR, RESULTS_DIR, MODELS_DIR
    global DOCKING_DIR, FIG_DIR, LOG_DIR, SITE_DIR, ALL_DIRS
    global TARGET_CHEMBL_ID, PDB_ID, LIGAND_RESNAME, RECEPTOR_CHAIN
    global PDB_URL, LIGAND_IDEAL_SDF_URL, KEEP_HETERO_RESNAMES
    global KONTROL_SMILES, KONTROL_ADI, ERLOTINIB_SMILES, ERLOTINIB_NAME
    global KEY_POCKET_RESIDUES, BBB_GEREKLI, KAPI_MODU

    if istek is None:
        istek = (ortam_oku("HEDEF") or "").strip() or None
    HEDEF = hedefler.coz(istek)

    HEDEF_KOK = _duzen_koku(HEDEF.anahtar)
    INTERIM_DIR = HEDEF_KOK / "interim"      # ara CSV/SDF dosyaları
    RESULTS_DIR = HEDEF_KOK / "results"      # nihai tablolar
    MODELS_DIR = HEDEF_KOK / "models"        # chemprop / BBB modelleri
    DOCKING_DIR = HEDEF_KOK / "docking"      # receptor, pdbqt, pozlar
    FIG_DIR = HEDEF_KOK / "figures"          # grafikler
    LOG_DIR = HEDEF_KOK / "logs"             # log + summary json
    SITE_DIR = HEDEF_KOK / "site"            # AŞAMA 7 statik yayın
    ALL_DIRS = [INPUT_DIR, BIN_DIR, INTERIM_DIR, RESULTS_DIR, MODELS_DIR,
                DOCKING_DIR, FIG_DIR, LOG_DIR]

    # --- eski adlar: aşama betikleri bunları okumaya devam ediyor
    TARGET_CHEMBL_ID = HEDEF.chembl_id
    PDB_ID = HEDEF.pdb_id
    LIGAND_RESNAME = HEDEF.ligand_resname      # None olabilir -> otomatik seçim
    RECEPTOR_CHAIN = HEDEF.zincir              # None olabilir -> otomatik seçim
    PDB_URL = HEDEF.pdb_url
    LIGAND_IDEAL_SDF_URL = (HEDEF.ligand_ideal_sdf_url()
                            if HEDEF.ligand_resname else None)
    KEEP_HETERO_RESNAMES = (list(METAL_HETERO) + list(MODIFIYE_REZIDULER)
                            + [h for h in HEDEF.koru_hetero
                               if h not in METAL_HETERO])
    KONTROL_SMILES = HEDEF.kontrol_smiles
    KONTROL_ADI = HEDEF.kontrol_adi or f"{HEDEF.ad}_kontrol"
    # Geriye dönük adlar (eski kod ve testler ERLOTINIB_* okuyordu). EGFR
    # dışında bir hedefte bunlar o hedefin kontrolünü gösterir.
    ERLOTINIB_SMILES = KONTROL_SMILES
    ERLOTINIB_NAME = KONTROL_ADI
    KEY_POCKET_RESIDUES = list(HEDEF.kilit_rezidu)
    BBB_GEREKLI = bool(HEDEF.cns)
    KAPI_MODU = HEDEF.kapi_modu

    if not sessiz:
        print(f"  hedef : {HEDEF.ad} ({HEDEF.chembl_id} / PDB {HEDEF.pdb_id})"
              f"  [{HEDEF.kaynak}]")
        print(f"  klasor: {HEDEF_KOK}")
    return HEDEF


hedef_sec()          # import anında: GBM_HEDEF ya da varsayılan (EGFR)


def kok_sec(yeni_kok, *, sessiz: bool = True) -> Path:
    """PROJECT_ROOT'u çalışma anında değiştir ve TÜM yolları yeniden bağla.

    ÇOK KULLANICILI ARAYÜZ İÇİN. Her araştırmacının kendi çalışma alanı =
    kendi GBM_ROOT'u. Aşamaları koşturan alt süreçler bunu ortam
    değişkeniyle alıyor; ama arayüzün KENDİ süreci sonuç dosyalarını okurken
    config'in modül değişkenlerine bakıyor (app/sonuclar.py'de 45'ten fazla
    yerde). O yüzden okuma anında kök buradan değiştiriliyor.

    DİKKAT -- bu GLOBAL durumu değiştirir. İki isteğin araya girmesi A
    kullanıcısına B'nin sonuçlarını SESSİZCE gösterirdi. Bu yüzden çağıran
    taraf bir kilit altında çağırmak ZORUNDADIR; arayüzde bunu
    app/alanlar.py:alan_baglami() yapıyor. Doğrudan çağırma.
    """
    global PROJECT_ROOT, INPUT_DIR, BIN_DIR
    PROJECT_ROOT = Path(yeni_kok).expanduser()
    INPUT_DIR = PROJECT_ROOT / "input"
    if not _BIN_ORTAM:
        BIN_DIR = PROJECT_ROOT / "bin"
    hedef_sec(HEDEF.kaynak_istek(), sessiz=sessiz)
    return PROJECT_ROOT


def ensure_dirs() -> None:
    for d in ALL_DIRS:
        d.mkdir(parents=True, exist_ok=True)


def hedef_dizinleri(anahtar: str) -> Dict[str, Path]:
    """Bir hedefin çıktı klasörleri — AKTİF hedefi değiştirmeden.

    Arayüz, Gradio'ya indirilebilir yolları açarken bunu kullanıyor: hedef
    seçicide listelenen HER hedefin klasörü baştan izin listesine girmeli,
    yoksa kullanıcı hedefi değiştirince indirme bağlantıları sessizce
    çalışmaz (dosya diskte vardır ama Gradio sunmaz).
    """
    kok = _duzen_koku(anahtar)
    return {
        "kok": kok,
        "interim": kok / "interim",
        "results": kok / "results",
        "models": kok / "models",
        "docking": kok / "docking",
        "figures": kok / "figures",
        "logs": kok / "logs",
        "site": kok / "site",
    }


def hedef_cozum_yolu() -> Path:
    """common.hedef_cozumle()'nin yazdığı önbellek (ligand/zincir/kontrol)."""
    return DOCKING_DIR / "hedef_cozum.json"


def hedef_cozum(sessizce: bool = True) -> Dict[str, Any]:
    """Çözümleme önbelleğini oku (yoksa boş sözlük; AĞ ERİŞİMİ YAPMAZ)."""
    import json as _json

    yol = hedef_cozum_yolu()
    if not yol.exists():
        return {}
    try:
        veri = _json.loads(yol.read_text(encoding="utf-8"))
        return veri if isinstance(veri, dict) else {}
    except (OSError, ValueError):
        if not sessizce:
            print(f"    [uyari] {yol} okunamadi")
        return {}


def kilit_rezidular() -> List[str]:
    """
    Kilit cep rezidüleri. Önce hedefin literatür listesi, yoksa ko-kristal
    ligandın temas kabuğundan OTOMATİK çıkarılmış liste (önbellekten).
    Kaynağı kilit_rezidu_kaynagi() söyler; rapor ikisini ayırt eder.
    """
    if HEDEF.kilit_rezidu:
        return list(HEDEF.kilit_rezidu)
    coz = hedef_cozum().get("kilit_rezidu")
    return [str(r) for r in coz] if isinstance(coz, list) else []


def kilit_rezidu_kaynagi() -> str:
    if HEDEF.kilit_rezidu:
        return HEDEF.kilit_rezidu_kaynagi or "elle verildi"
    coz = hedef_cozum()
    if coz.get("kilit_rezidu"):
        return (f"otomatik: ko-kristal ligandin "
                f"{coz.get('temas_kesme', TEMAS_KESME)} A temas kabugu")
    return "belirlenmedi"


def kontrol_smiles() -> Optional[str]:
    """Pozitif kontrol SMILES'i: hedefin kendi tanımı, yoksa ko-kristal ligand."""
    if HEDEF.kontrol_smiles:
        return HEDEF.kontrol_smiles
    return hedef_cozum().get("kontrol_smiles") or None


def kontrol_adi() -> str:
    if HEDEF.kontrol_adi:
        return HEDEF.kontrol_adi
    coz = hedef_cozum()
    lig = coz.get("ligand_resname") or HEDEF.ligand_resname
    return f"{lig}_kokristal_kontrol" if lig else f"{HEDEF.ad}_kontrol"


def kontrol_chembl() -> Optional[str]:
    """Referans ilacın ChEMBL kimliği; ko-kristalden türetilen kontrolde None."""
    return HEDEF.kontrol_chembl or None


def kontrol_kaynagi() -> str:
    """Kontrolün NE OLDUĞU: klinik referans ilaç mı, ko-kristal ligand mı?

    Bu ayrım raporda durmak zorunda. İkisi de geçerli bir kıyas noktasıdır
    ama aynı şey değildir: klinik bir ilaç "bu eşiğin üstü klinikte işe
    yarayan bir molekülden iyi" demektir; ko-kristal ligand bir araç
    bileşiği de olabilir ve o zaman eşik yalnızca "yapıdaki ligandan iyi"
    anlamına gelir. İkisini tek kelimeyle "kontrol" diye anmak, okuyanı
    birinciyi varsaymaya iter.
    """
    if HEDEF.kontrol_smiles:
        return "klinik" if HEDEF.kontrol_chembl else "tanimli"
    return "kokristal"


def kontrol_kaynak_metni() -> str:
    """kontrol_kaynagi()'nin insan okuyacak hali."""
    return {
        "klinik": "klinik referans ilaç",
        "tanimli": "hedef tanımında verilen molekül",
        "kokristal": "yapıdaki ko-kristal ligand",
    }.get(kontrol_kaynagi(), kontrol_kaynagi())


def egitim_seti_yolu() -> Path:
    """AŞAMA 1'in yazdığı / AŞAMA 3'ün okuduğu eğitim CSV'si."""
    return INTERIM_DIR / f"chembl_{HEDEF.anahtar}_pActivity.csv"


def chemprop_model_dizini() -> Path:
    return MODELS_DIR / f"chemprop_{HEDEF.anahtar}"


# Ko-kristal ligandın çevresinde kilit rezidü sayılacak mesafe
TEMAS_KESME = 4.5

# ----------------------------------------------------------------------------
# 3. Aşama 1 — veri hazırlama
# ----------------------------------------------------------------------------
ACTIVITY_TYPES = ["IC50", "Ki", "Kd"]
# chembl_webresource_client sayfa boyutu (Settings.MAX_LIMIT). Varsayılanı
# 20'dir; CHEMBL203'ün ~28 400 kaydı için bu 1400'den fazla HTTP isteği demek.
# ÖLÇÜM: 20 -> ~14 kayıt/s (~35 dk), 1000 -> ~73 kayıt/s (~6.5 dk).
# ChEMBL API üst sınırı 1000.
CHEMBL_PAGE_SIZE = 1000
ASSAY_TYPES_KEEP = ["B"]              # sadece binding/biochemical assay
ALLOWED_RELATIONS = ["="]             # sansürlü (>, <) veriyi atla
PCHEMBL_MIN, PCHEMBL_MAX = 3.0, 12.0  # 1 mM .. 1 pM
MAX_DUP_SPREAD = 1.5                  # aynı molekül için log birim saçılma sınırı
ACTIVE_THRESHOLD = 6.0                # sınıflandırma modu için pIC50 eşiği (1 uM)

# RDKit standartlaştırma
ALLOWED_ELEMENTS = {"H", "B", "C", "N", "O", "F", "Si", "P", "S", "Cl", "Se", "Br", "I"}
MAX_HEAVY_ATOMS = 120
MIN_HEAVY_ATOMS = 6

# 3B konformer üretimi (ETKDGv3 + MMFF94)
N_CONFORMERS = 1
MMFF_MAX_ITERS = 500
EMBED_MAX_ATTEMPTS = 10     # common.embed_molecule: 1. deneme ETKDG, sonrakiler
                            # useRandomCoords=True (zor makrosiklikler için)

# DÜZELTME (KRİTİK): EMBED_MAX_ATTEMPTS=10 ile ETKDG'nin varsayılan
# maxIterations'ı (10 × atom sayısı) çarpıldığında, tek bir zor makrosiklik için
# en kötü durum ~15.000 gömme denemesi oluyor. Colab'da 172 molekülün 168.'si
# 13+ dakika takıldı ve pipeline fiilen kilitlendi. İki sınır eklendi:
#   * yumuşak: denemeler ARASINDA süre bütçesi kontrol edilir (ucuz, Python'da)
#   * sert   : molekül ayrı bir süreçte gömülür, süre dolarsa süreç ÖLDÜRÜLÜR
# RDKit'in C++ döngüsü Python sinyallerini görmediği için tek güvenilir sert
# sınır süreç öldürmektir. Zaman aşımına düşen moleküller ATLANIR ve
# aşama özetine kimlikleriyle yazılır (sessizce kaybolmazlar).
EMBED_ATTEMPT_BUDGET_S = 45   # denemeler arası yumuşak bütçe (saniye)
EMBED_TIMEOUT_S = 120         # molekül başına sert sınır (saniye)

# Boru (tty olmayan) çıktıda tqdm her güncellemede yeni satır üretiyor;
# Colab günlüğü yüzlerce satırla boğuluyordu. tty yoksa bu aralık kullanılır.
PROGRESS_INTERVAL_S = 15

# input/ klasöründe bileşik kütüphanesi SAYILMAYACAK dosya adı parçaları.
# (Dokümanlar harici ADMET tablosunun da input/ içine konmasını söylüyor;
#  bu liste olmadan o dosya kütüphane sanılabiliyordu.)
INPUT_EXCLUDE_PATTERNS = [
    "admet", "swissadme", "admetlab", "bbb_", "consensus", "docking_results",
    "rescoring", "top10", "chembl", "_summary", "prolif", "interaction",
    # Kutuphane dosyasinin yanina konan kaynak/koken notlari. find_input_file
    # *.txt dosyalarina da bakiyor; "cmnpd_birlesik.sdf.kaynak.txt" gibi bir
    # not dosyasi adinda 'cmnpd' gectigi icin kutuphanenin KENDISI sanilip
    # secilebiliyordu (icinde molekul yok -> "hic molekul okunamadi").
    "kaynak", "readme", "okubeni", "provenance",
]

# ----------------------------------------------------------------------------
# 4. Aşama 2 — ön eleme (docking ÖNCESİ): BBB ya da ilaç-benzerliği
# ----------------------------------------------------------------------------
# HEDEFE BAĞLI: BBB (kan-beyin bariyeri) kapısı yalnızca CNS hedeflerinde
# anlamlıdır. Hedef beyin dışıysa (örnek: VEGFR2, PARP1) BBB filtresi bilimsel
# olarak YANLIŞTIR — beyne geçmeyen bir molekül o hedef için kusurlu değildir.
# O yüzden kapı hedefin `cns` alanına göre seçilir:
#   cns=True  -> BBB kural kapısı + ML BBB olasılığı   (bbb_rule_ok)
#   cns=False -> ilaç-benzerliği kapısı: Lipinski + Veber  (ilac_benzeri_ok)
# Birleşik skor da buna göre değişir: CNS'te 0.5*CNS-MPO + 0.5*BBB olasılığı,
# değilse QED (RDKit'in ilaç-benzerliği skoru). Kolon adı iki durumda da
# `bbb_composite`'tir (aşağı akış kodu değişmesin) ama raporlarda hangi
# anlamda kullanıldığı AÇIKÇA yazılır.


def kapi_kolonu() -> str:
    """AŞAMA 2'nin eleme kapısı olarak kullanacağı kolon."""
    return "bbb_rule_ok" if BBB_GEREKLI else "ilac_benzeri_ok"


# A69 (25 Aralik 2026): kapiyi artik KULLANICI da secebiliyor, yani kapi
# adi yalnizca hedefin `cns` alanindan turemiyor. Ad uretimi bu yuzden
# MODA gore yapiliyor ve iki standart adin METNI yine TEK yerde (burada)
# duruyor: `src/testler.py` bu fonksiyonu cagiriyor, kendi kopyasini
# yazmiyor. Ikinci bir kopya birakilsaydi, biri duzeltilip oteki
# unutulurdu -- A48'in dersi.
def kapi_adi_modla(mod: str) -> str:
    """Kapi adi, UYGULANAN moda gore ('bbb' | 'ilac_benzeri' | 'yok')."""
    if mod == "yok":
        return "kapi YOK (bu kosumda eleme yapilmadi)"
    return ("BBB kural kapisi" if mod == "bbb"
            else "ilac-benzerligi kapisi (Lipinski+Veber)")


def kapi_adi() -> str:
    return kapi_adi_modla("bbb" if BBB_GEREKLI else "ilac_benzeri")


def kapi_gerekcesi() -> str:
    """A3: kapi NEDEN bu kapi -- hedefin kendi gerekcesi.

    Metin tek yerde (katalogta) duruyor; rapor, site, kapak ve arayuz
    buradan okuyor. Uc ayri yerde ayri cumle yazilsaydi biri duzeltilip
    oteki unutulurdu -- A48'in dersi tam olarak buydu.
    """
    return HEDEF.kapi_gerekce_metni()


def kapi_kaynagi() -> str:
    """Kapi gerekcesinin kaynagi (yoksa bos)."""
    return HEDEF.kapi_kaynak


def birlesik_skor_adi() -> str:
    return ("BBB birlesik skoru (0.5*CNS-MPO4 + 0.5*ML BBB)" if BBB_GEREKLI
            else "ilac-benzerligi skoru (QED)")


# Kural tabanlı BBB kapısı (denizel NP'ler için bilinçli olarak gevşetilmiş)
BBB_RULES = {
    "mw_max": 600.0,
    "tpsa_max": 120.0,
    "hbd_max": 5,
    "hba_max": 12,
    "clogp_min": -1.0,
    "clogp_max": 6.0,
    "rotb_max": 12,
    "abs_charge_max": 1,
}
# ML BBB sınıflandırıcısı (B3DB / BBBP üzerinde pipeline içinde eğitilir)
USE_ML_BBB = True
BBB_PROB_THRESHOLD = 0.50
# DÜZELTME: ikinci URL'deki dosya adı yanlıştı (HTTP 404). Depodaki gerçek
# adlar: B3DB_classification.tsv (2.6 MB, 7805 molekül) ve
# B3DB_classification_extended.tsv.GZ (68 MB — fetch_text sınırını aştığı için
# kullanılmaz). Yedek olarak depodaki küçük harici doğrulama seti kullanılır.
B3DB_URLS = [
    "https://raw.githubusercontent.com/theochem/B3DB/main/B3DB/B3DB_classification.tsv",
    "https://raw.githubusercontent.com/theochem/B3DB/main/B3DB/B3DB_classification_external.tsv",
]
BBBP_FALLBACK_URL = (
    "https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/BBBP.csv"
)
# Eğitim seti bundan küçükse model kartına ve ekrana UYARI yazılır
BBB_MIN_TRAIN_ROWS = 500

# BBB MODEL KARTININ SURUMU (A44, 23 Aralik 2026).
#
# Kart, modelin kaynagini / bolmesini / olculen basarisini YAZAN dosya ve
# EGITIM ANINDA yaziliyor; sonra diskte kaliyor. Karta yeni bir alan
# eklemek (ya da bir metnini duzeltmek) tek basina hicbir seyi
# degistirmez: `train_bbb_model` diskte model+kart gorunce erken doner ve
# sayfa eski karti yazmaya devam eder. Ayni tuzak ADMET etiket
# kartlarinda ayni gun IKI kez isirdi (A48); oradaki cozumun aynisi:
# surum KARTIN ICINDE duruyor, tutmuyorsa model yeniden egitiliyor.
#
# Burada duruyor cunku IKI yerden okunuyor: 02_bbb_admet.py (karti yazan)
# ve onbellek.py (paylasilan onbellegin parmak izi). Iki yerde ayri sayi
# dursaydi biri artirilip oteki unutulurdu ve "onbellek yenilendi ama
# kart eski" hali geri gelirdi.
#   1 = ilk surum (ortulu; bu alani TASIMAYAN her kart 1 sayilir)
#   2 = uygulanabilirlik + celiskili satir / tavan olcumu eklendi (A44)
#   3 = celiskili gruplar COZULDU (A53): cogunlugu olanda azinlik yeniden
#       etiketlendi, berabere kalanlar dusuruldu. MODELIN KENDISI degisti,
#       yani yalnizca kart degil egitim de yenilenmek zorunda.
# 4 (27 Aralik 2026, A67): karta "esik alti / ustu test ROC-AUC"
# eklendi. Eski kart sessizce kullanilmaz; model yeniden egitilir
# (veri diskte onbellekli, tohum sabit -- ayni model yeniden ciker).
BBB_KART_SURUMU = 4

# ---------------------------------------------------------------------------
# ADMET ETİKET MODELLERİ — P-gp (A22) ve hERG (A23)
# ---------------------------------------------------------------------------
# Bu iki model hiçbir molekülü ELEMEZ; yalnızca etiket basar (A2-T kararı ve
# A22/A23 maddelerinin kendi sözü). Araştırmacı uyarıyı görür, kararı kendi
# verir. Bir tahmin ölçüm değildir; tahmine bakıp molekül atmak, bu projenin
# açık yasaklarından biri.
#
# MALİYETİ AÇIKÇA: ilk koşumda ChEMBL'den veri iniyor (P-gp ~2.7 bin kayıt,
# hERG ~19 bin kayıt) ve iki model eğitiliyor. Ölçülen: P-gp ~1 dakika,
# hERG ~4 dakika. Sonrası önbellekten geliyor ve hedefler arasında
# PAYLAŞILIYOR (modeller molekülün kendisini öğreniyor, proteini değil).
# Kapatmak istersen: USE_ADMET_ETIKET = False ya da --no-admet-etiket.
USE_ADMET_ETIKET = True
# Etiket kademelerinin olasılık sınırları (bkz. admet_modelleri.etiket_metni)
ADMET_ETIKET_UYARI = 0.70
ADMET_ETIKET_SINIRDA = 0.40
# Filtre sonrası en az bu kadar molekül kalsın; kalmazsa skora göre doldur
# ---------------------------------------------------------------------------
# ÜST SINIR — bir koşumda işlenecek en fazla ligand
# ---------------------------------------------------------------------------
# Bu BİLİMSEL bir ölçek tercihi DEĞİL, donanım sınırı. Bu araç, beyin tümörü
# reseptörlerinin inhibisyonunu çalışan araştırmacının kendi ligandlarını tek
# bir siteden geçirmesi için var; kullanıcı 1 ligand da getirebilir, 700 de.
# Hepsinde DOĞRU çalışması gerekir, ama hepsini AYNI koşumda işlemek bizim
# işlem gücümüzü aşıyor.
#
# ÖLÇÜLEN maliyet (10 Aralık 2026, i7-5500U / 4 çekirdek, WSL1):
#   yerleştirme duvar saatiyle ligand başına ~87.5 s (4 paralel iş)
#   3B konformer                            ~0.78 s/molekül
# Sınırı aşan dosya REDDEDİLMEZ: ilk parti işlenir, kalanı kuyruğa yazılır ve
# kullanıcıya düz bir dille söylenir. Kuyruğa HİÇ dokunulmaz; sıradaki parti
# ancak `--parti 2` ile, kullanıcı isterse koşar.
MAX_LIGAND_PER_KOSUM = 200

# ---------------------------------------------------------------------------
# SİTEDEKİ 2B MOLEKÜL ÇİZİMLERİ (A61 madde 2, 24 Aralık 2026)
# ---------------------------------------------------------------------------
# Aşama 7, sıralamanın ilk N adayının yapısını SVG olarak çiziyor (RDKit) ve
# hem rapora hem sonuç paketine koyuyor. Sayı BURADA duruyor çünkü iki yer
# okuyor: çizimi üreten aşama 7 ve "kaç çizim bekleniyor" diyen testler.
#
# NEDEN 10: Arat'ın isteği "ilk 10 aday" (A61 madde 2). Tavan var, çünkü her
# çizim ayrı bir dosya ve sonuç paketi kullanıcının Colab'ından sunucuya
# yükleniyor — 200 adayın hepsini çizmek paketi gereksiz büyütürdü. Kalan
# adaylar KAYBOLMUYOR: tabloda SMILES'ları ve bütün sayıları duruyor.
SITE_CIZIM_SAYISI = 10
# Çizimin kendi koordinat kutusu (piksel). SVG olduğu için büyütünce
# bozulmaz; bu sayı yalnızca en-boy oranını belirliyor.
SITE_CIZIM_BOYUTU = (320, 240)

# Sitedeki 3B goruntuleyiciye ligand basina kac poz gider (A61/3a).
# Vina her ligand icin 9 poz uretiyor; hepsini tasimak paketi
# gereksiz buyutur, TEK poz ise "baska nereye oturabilirdi"
# sorusunu goremez hale getirir. UC poz Arat'in karari
# (24 Aralik 2026): en iyisi isaretli, digerleri yaninda.
# OLCULDU (gercek EGFR kosumu): ligand basina poz ~2 kB ham.
SITE_POZ_SAYISI = 3

# ---------------------------------------------------------------------------
# KONTROL KİPİ — küçük girdide HEPSİNİ yerleştir
# ---------------------------------------------------------------------------
# Bu boru hattı TARAMA için yazıldı: büyük kütüphanenin üst dilimini seç.
# Ama aracın asıl kullanıcısı kendi ligandlarını kontrol eden araştırmacı;
# 43 ligand getiren biri 43'ünün de sonucunu ister. `TOP_N_MIN = 20`
# yüzünden 50 ligand getiren kullanıcı yalnızca 20 sonuç alıyordu: 30
# ligandı "üst dilime girmedi" diye hiç yerleştirilmiyordu. Küçük girdide
# bu YANLIŞ — orada eleme değil kontrol isteniyor.
#
# Yerleştirilebilir havuz bu sınırın ALTINDAYSA hepsi yerleştirilir
# (kontrol kipi); üstündeyse TOP_FRACTION/TOP_N_MIN/TOP_N_MAX ile üst dilim
# seçilir (tarama kipi). `--top-n` verilirse kullanıcının sayısı kazanır.
HEPSINI_YERLESTIR_SINIRI = 50

# Yerleştirmenin ÖLÇÜLEN maliyeti: 10 Aralık 2026, i7-5500U / 4 mantıksal
# çekirdek, WSL1, exhaustiveness 16, 4 paralel iş. 12 ligand 17.5 dakika
# sürdü -> duvar saatiyle ligand başına 87.5 s. Yalnızca kullanıcıya süre
# tahmini göstermek için; hesabı etkilemez. Donanım değişirse güncelle.
YERLESTIRME_SANIYE_PER_LIGAND = 87.5

# Kapidan GECEN molekul orani (%) -- OLCULDU (18 Aralik 2026), tahmin degil:
# CMNPD birlesik kutuphanesinin tamaminda (4268 okunabilir molekul) her
# kural TEK BASINA kosturuldu. Olcumun tam dokumu `src/filtreler.py`
# basindaki tabloda duruyor; buraya SAYI olarak cikarildi, cunku ayni
# oranlar arayuzde, `docs/hesapla.html` sayfasinda ve hedef kataloguyla
# birlikte uc ayri yerde gosteriliyor ve elle yazilmis uc kopya
# AYRISABILIRDI (A48'in dersi). Donanimla degil kutuphaneyle ilgilidir:
# kutuphane degisirse yeniden olculmeli.
# A64 (26 Aralik 2026): Veber'in makaledeki "ya da" dali uygulaninca
# Veber orani 73.9 -> 76.4 oldu (ayni kutuphanede yeniden olculdu,
# 4 268 okunabilir molekul: 3 153 -> 3 262, yani 109 molekul geri geldi).
KAPI_GECME_ORANI = {"bbb": 63.3, "lipinski": 79.9, "veber": 76.4}

# ---------------------------------------------------------------------------
# YERLEŞTİRME BÜTÇESİ — çok kullanıcılı sunucuda yükü paylaştırmak
# ---------------------------------------------------------------------------
# Sıraya almak tek çözüm değil: kalabalıkta herkesi bekletmek yerine herkesin
# koşusunu KISALTABİLİRİZ. Ama kısılacak şey "bileşik sayısı" DEĞİL,
# YERLEŞTİRME sayısıdır. Ölçülen (10 Aralık 2026) ilişki hiç sezgisel değil:
#
#   girdi 200 -> havuz ~105 -> TARAMA kipi -> yerleştirilen  20   (~29 dk)
#   girdi  50 -> havuz  ~26 -> KONTROL kipi -> yerleştirilen 26   (~38 dk)
#   girdi   5 -> havuz    5 -> KONTROL kipi -> yerleştirilen  5    (~7 dk)
#
# Yani 4 kullanıcı x 50 bileşik = 104 yerleştirme, 1 kullanıcı x 200 bileşik
# ise yalnızca 20. Küçük girdi KONTROL kipine düştüğü için bileşik başına
# DAHA PAHALI. Girdi sayısını kısmak bu yüzden yükü doğru ölçmez.
#
# YERLESTIRME_BUTCESI: sunucunun BİR KUYRUK TURUNDA üstlendiği toplam
# yerleştirme. "Aynı anda" demiyoruz, çünkü eş zamanlı sınır 1 iken
# koşular ARDIŞIK; bütçenin gerçek işlevi, kuyruğun kaç kişi olursa olsun
# ~bu kadar yerleştirmede bir tur atması -- yani kimsenin beklemesinin
# kullanıcı sayısıyla büyümemesi. Eş zamanlı sınır 1'den büyükse aynı
# zamanda CPU paylaşımını da sınırlar.
# HEPSINI_YERLESTIR_SINIRI ile aynı seçildi (50) ki TEK kullanıcı varken
# davranış HİÇ DEĞİŞMESİN: bütçe ancak kalabalıkta devreye girer.
YERLESTIRME_BUTCESI = 50

# Taban: kaç kişi olursa olsun bir kullanıcıya bundan azı verilmez. Kendi 5
# ligandını kontrol eden araştırmacıya 2 sonuç vermek, hiç sonuç vermemekle
# aynı kapıya çıkar. Taban yüzünden bütçe yetmezse fazlası KUYRUĞA kalır —
# iki mekanizma birbirinin yerine değil, arka arkaya çalışır.
KULLANICI_BASINA_EN_AZ_YERLESTIRME = 5

# Alt sürece GBM_BUTCE ile geçirilir. 0 / verilmemiş = bütçe YOK (komut
# satırından koşan tek kullanıcı; eski davranış birebir korunur).
_BUTCE_ORTAM = (ortam_oku("BUTCE") or "").strip()
AKTIF_BUTCE = int(_BUTCE_ORTAM) if _BUTCE_ORTAM.isdigit() else 0


def kullanici_butcesi(aktif_kullanici: int) -> int:
    """Bu kadar kullanıcı etkinken BİR koşuma düşen yerleştirme sayısı.

    Saf fonksiyon; sınanabilsin diye ayrı. Tavan HEPSINI_YERLESTIR_SINIRI:
    tek kullanıcı bile bütçe yüzünden bugünkünden FAZLA yerleştirme
    alamasın (bütçe bir kısıttır, bir yetki değil).
    """
    if YERLESTIRME_BUTCESI <= 0:
        return 0                 # bütçe kapalı (operatörün tercihi)
    n = max(1, int(aktif_kullanici))
    pay = YERLESTIRME_BUTCESI // n
    return int(max(KULLANICI_BASINA_EN_AZ_YERLESTIRME,
                   min(pay, HEPSINI_YERLESTIR_SINIRI)))


def butce_sinirlari(butce=None):
    """(hepsi_siniri, n_min, n_max) — bütçeye göre kısılmış aday sınırları.

    AŞAMA 3 aday seçimini bu üç sayıyla yapıyor; bütçe ayrı bir kod yolu
    açmak yerine bunları kısıyor. Böylece seçim, kip kararı ve "şu molekül
    yerleştirilemedi" raporu SINANMIŞ tek yoldan geçmeye devam ediyor.

    n_min de kısılmalı: TOP_N_MIN 20 iken bütçe 12 olsa, clip(.., 20, 12)
    ters sınırlarla çağrılır ve numpy ALT sınırı uygular — bütçe sessizce
    aşılırdı.
    """
    b = AKTIF_BUTCE if butce is None else int(butce or 0)
    if b <= 0:
        return HEPSINI_YERLESTIR_SINIRI, TOP_N_MIN, TOP_N_MAX
    return (min(HEPSINI_YERLESTIR_SINIRI, b), min(TOP_N_MIN, b),
            min(TOP_N_MAX, b))


BBB_MIN_KEEP = 300

# ----------------------------------------------------------------------------
# 5. Aşama 3 — Chemprop (D-MPNN)
# ----------------------------------------------------------------------------
TASK_TYPE = "regression"          # "regression" | "classification"
TARGET_COLUMN = "pActivity"       # regresyon hedefi (pIC50/pKi birleşik)
SPLIT_SIZES = (0.8, 0.1, 0.1)
SPLIT_TYPE = "scaffold_balanced"  # RASTGELE BÖLME KULLANILMIYOR
CHEMPROP_EPOCHS = 50
CHEMPROP_BATCH_SIZE = 64
CHEMPROP_HIDDEN = 300
CHEMPROP_DEPTH = 3
CHEMPROP_DROPOUT = 0.0
CHEMPROP_ENSEMBLE = 1        # >1 ise Chemprop'a --ensemble-size olarak geçer
# ---------------------------------------------------------------------------
# AKTİVİTE TAHMİNİ MOTORU (A70, Arat'ın kararı 25 Aralık 2026)
# ---------------------------------------------------------------------------
# "D-MPNN olmasın." Aşama 3 Random Forest ile koşar; chemprop (D-MPNN)
# HİÇBİR YOLDAN denenmez. Seçenek olarak da sunulmuyor.
#
# NEDEN BİR ANAHTAR, NEDEN KOD SİLİNMEDİ: chemprop kodu A5'te düzeltilmişti;
# silinmesi Arat'a sorulmadı, o yüzden yerinde duruyor ama kapalı. Anahtarı
# açan biri D-MPNN'i yine deneyebilir — ama varsayılan KAPALI ve bu, arıza
# değil SEÇİM olduğu için "yedeğe düşüldü" diye anlatılmıyor
# (bkz. src/model_motoru.py).
CHEMPROP_DENENSIN = False
# Chemprop denenir de başarısız olursa açıkça etiketlenen model kullanılır.
# CHEMPROP_DENENSIN=False iken bu alanın hiçbir etkisi yoktur.
ALLOW_FALLBACK_MODEL = True
# Bölmede herhangi bir küme bu kadar molekülün altına düşerse Aşama 3 durur
MIN_SPLIT_SIZE = 5

# Docking'e aktarılacak alt küme
TOP_FRACTION = 0.10              # en iyi %10
TOP_N_MAX = 200                  # ama en fazla 200 bileşik
TOP_N_MIN = 20

# ----------------------------------------------------------------------------
# 6. Aşama 4 — Docking
# ----------------------------------------------------------------------------
BOX_BUFFER = 5.0                 # ligand sınır kutusuna eklenecek pay (A)
BOX_MIN_SIZE = 20.0
BOX_MAX_SIZE = 30.0
VINA_EXHAUSTIVENESS = 16
VINA_NUM_MODES = 9
VINA_CPU_PER_JOB = 1
REDOCK_RMSD_CUTOFF = 2.0         # protokol doğrulama eşiği
REDOCK_EXHAUSTIVENESS = 32       # redocking'de daha yüksek tutuyoruz

# DÜZELTME (KRİTİK): Colab koşusunda AŞAMA 4 "docking 7/143" satırında takılmış
# GÖRÜNDÜ. Gerçekte üç ayrı kusur üst üste binmişti:
#   1) İlerleme satırı `len(jobs)//20` = 7 ligandda bir basılıyordu. 2 vCPU'lu
#      Colab'da bu satırlar arası ~10 dakika TAM SESSİZLİK demek.
#   2) Vina'nın ligand başına sınırı 7200 s (2 saat) idi. Tek patolojik ligand
#      iki işçiden birini 2 saat tutabiliyordu -> ilerleme fiilen duruyordu.
#   3) Tamamlanan pozlar önbelleğe ALINMIYORDU. Colab oturumu düştüğünde
#      (ya da kullanıcı Ctrl+C yaptığında) saatlerce iş çöpe gidiyordu.
# Üçü de aşağıdaki ayarlarla sınırlandı; ayrıntı için 04_docking.py/dock_all.
# OLCULDU VE KARAR VERILDI (25 Aralik 2026, DUZELTILECEKLER A7). 600 s
# sorgulandi; olcum: bes yayin kosumunun 105 ligandindan 1'i siniri asti,
# tamamlananlarin ortancasi 56 s / en uzunu 513 s. Asan ligand (CMNPD15870)
# TEK BASINA 465 s'de bitiyor, yani sinirin altinda -- dusme sebebi dort
# ligandin dort cekirdegi paylasmasi (sinir duvar saatiyle olculuyor).
# O ligand -5,675 kcal/mol alirdi: 21 ligandlik siralamada 14. sira, yani
# "en iyi adaylari kaybettiriyor" DOGRULANMADI. 900 s onerildi, Arat
# 600'de kalmasina karar verdi. DEGISTIRMEDEN ONCE A7'yi ve olcum
# betigini (olcumler/a7_zaman_asimi.sh) oku.
VINA_TIMEOUT_S = 600             # ligand basina sert sinir (asan ligand atlanir)
VINA_HEARTBEAT_S = 60            # bu kadar sessizlikten sonra "suruyor" satiri
# Bu kadarin uzerinde donebilen bagi olan ligandlar Vina'da hem cok yavastir hem
# de poz dogrulugu dusuktur; FILTRE DEGIL, yalnizca uyari olarak bildirilir.
ROTB_SLOW_WARN = 10

# ARA KAYIT (DUZELTILECEKLER A38 madde 12). Colab oturumu is bitmeden
# kapanabiliyor ve Google olcutlerini yayimlamiyor; kapanmayi ONLEYEMIYORUZ,
# bedelini kucultuyoruz. Bu sayi, asama 4'un kac ligandta bir 'su ana kadarki
# sonuclar' tablosunu diske yazacagini soyler. Kucultmek daha sik yazmak
# demek (kayip azalir, disk yazmasi artar); 10 ligand, 2 vCPU'lu Colab'da
# birkac dakikaya denk geliyor.
KISMI_YAZ_HER = 10

# Asama 5 (GNINA) kac pozluk parcalar halinde kosar. Parca ayni zamanda ARA
# KAYIT birimidir: oturum kapanirsa en fazla bir parca kadar is yinelenir.
# Parca boyutu SONUCU DEGISTIRMEZ (her poz tek tek puanlanir), yalnizca
# kayip buyuklugunu belirler.
GNINA_PARCA = 25

VINA_VERSION = "1.2.5"
# DÜZELTME: varlık adı "linux_x86_64" olarak SABİT yazılıydı; yerel bir
# makinede (macOS) yanlış binary iniyordu. Windows'ta Vina sürüm varlığı
# yayınlanmıyor ve ayrıca common.py'deki ligand başına SERT zaman aşımı
# `fork` gerektirdiği için Windows'ta çalışmıyor (bkz. common.py, "bu
# platformda fork yok" uyarısı) — o yüzden Windows'ta açık hata veriyoruz
# ve WSL2'ye yönlendiriyoruz.
VINA_VARLIKLARI = {
    "linux": f"vina_{VINA_VERSION}_linux_x86_64",
    "darwin": f"vina_{VINA_VERSION}_mac_x86_64",
}
WINDOWS_MESAJI = (
    "Windows'ta dogrudan kosulamaz: AutoDock Vina bu surum icin Windows "
    "varligi yayinlamiyor ve ligand basina sert zaman asimi `fork` "
    "gerektiriyor. WSL2 (Ubuntu) kur ve projeyi orada kos — tek satir kod "
    "degismez. Rehber: WSL_KURULUM.md"
)


def vina_varligi() -> str:
    if IS_WINDOWS:
        raise RuntimeError(WINDOWS_MESAJI)
    anahtar = "darwin" if IS_MACOS else "linux"
    return VINA_VARLIKLARI[anahtar]


def vina_url() -> str:
    return ("https://github.com/ccsb-scripps/AutoDock-Vina/releases/download/"
            f"v{VINA_VERSION}/{vina_varligi()}")


# Geriye dönük uyumluluk: eski kod `config.VINA_URL` okuyordu. Windows'ta
# import sirasinda patlamasin diye bos birakiliyor; cagri yerleri
# vina_url() kullanir.
VINA_URL = "" if IS_WINDOWS else vina_url()

# Binary'lerin EN AZ bu kadar olması beklenir. Yarıda kesilen bir indirmenin
# kalıcı olarak "önbellek" sayılmasını engeller (GNINA ~1.9 GB!).
BINARY_MIN_BYTES = {
    "vina": 2_000_000,          # gercek: ~4.1 MB
    "gnina": 1_500_000_000,     # gercek: ~1.91 GB (1.3.3 statik yapi)
}

# ----------------------------------------------------------------------------
# 7. Aşama 5 — GNINA yeniden skorlama + etkileşim analizi
# ----------------------------------------------------------------------------
# DÜZELTME (KRİTİK — AŞAMA 5 hiç koşamamıştı): eskiden v1.3'ün `gnina`
# varlığı indiriliyordu. O yapı CUDA 12 kütüphanelerine DİNAMİK bağlı ve
# bağımlılıklarından biri `libnvToolsExt.so.1`. Bu kütüphane CUDA 12.9'da
# KALDIRILDI (gnina/gnina#326) ve hiçbir `nvidia-*-cu12` tekerleğinde de
# yok; yani Colab görüntüsünde binary hiçbir şekilde yüklenemiyordu.
# v1.3.3 yalnızca STATİK bir yapı yayınlıyor (`gnina.cuda12.8.static`):
# CUDA kütüphaneleri binary'nin içinde, dinamik bağlayıcı sorunu ortadan
# kalkıyor. Varlık adı sürümden ayrı tutuluyor çünkü ikisi birlikte
# değişmiyor (1.3 -> "gnina", 1.3.2 -> "gnina.1.3.2", 1.3.3 -> statik).
GNINA_VERSION = "1.3.3"
GNINA_ASSET = "gnina.cuda12.8.static"
GNINA_URL = (f"https://github.com/gnina/gnina/releases/download/"
             f"v{GNINA_VERSION}/{GNINA_ASSET}")
# Statik yapı yüklenemezse sırayla denenecek yedekler (ad, sürüm, varlık).
# Dinamik bağlı oldukları için cu12 tekerlekleri gerekebilir.
GNINA_YEDEK_SURUMLER = [
    ("1.3.2", "gnina.1.3.2"),          # "daha eski CUDA ile uyumluluk yapisi"
    ("1.3.2", "gnina.1.3.2.cuda12.8"),
]
# GNINA'SIZ MOD. GNINA'nin calismasi icin CUDA'li bir GPU sart; eski Maxwell
# kartlar (ornek: GTX 850M) ve CPU-only makineler bunu kosamaz. Bu mod ACIK
# BIRAKILDIGINDA (GBM_GNINA=0 veya --gnina-yok) AŞAMA 5 hic denenmez:
#   * 1.9 GB'lik binary indirilmez,
#   * AŞAMA 5 atlanir ve bu bir HATA sayilmaz,
#   * AŞAMA 6 konsensusu yalnizca mevcut bilesenlerle kurar (zaten boyle
#     davraniyordu: eksik bilesen otomatik disarida birakilir),
#   * yayinlanan raporda "CNN yeniden skorlama YAPILMADI" acikca yazar.
# Bilimsel olarak bu bir eksiltmedir, gizlenmez: Vina + redocking
# dogrulamasi (RMSD 1.480 A) ile biten bir tarama basli basina gecerlidir,
# GNINA bir IYILESTIRMEDIR, on kosul degil.
GNINA_ETKIN = (ortam_oku("GNINA", "1") or "1").strip() not in ("0", "hayir",
                                                               "no", "false")
# A29 (23 Aralik 2026): "kullanici bunu ACIKCA mi secti?" sorusunun cevabi.
# AŞAMA 0, ekran karti bulunmayan makinede GNINA'yi VARSAYILAN OLARAK atliyor
# (1.9 GB + CUDA paketleri bos yere iniyordu). Ama kullanici GPU'lu bir
# makinede bunu acikca istediyse karari biz ezmemeliyiz; tersine, GPU'suz
# bir makinede acikca "yine de indir" dediyse de ezmemeliyiz. Varsayilani
# degistirmek ile kullanicinin secimini yok saymak ayri seylerdir.
GNINA_ACIKCA_AYARLANDI = ortam_oku("GNINA") is not None
GNINA_CNN_SCORING = "rescore"    # score_only ile birlikte CNN yeniden skorlama
GNINA_CNN_MODEL = "default"      # "crossdock_default2018_ensemble" vb.
GNINA_USE_GPU = True
INTERACTION_ENGINE = "plip"      # "plip" | "prolif" | "both"

# ----------------------------------------------------------------------------
# 8. Aşama 6 — Konsensüs sıralama
# ----------------------------------------------------------------------------
# Konsensüs skoru = bileşen Z-skorlarının AĞIRLIKLI ORTALAMASI
# (ağırlıklı toplam DEĞİL: eksik bileşeni olan satırlar cezalandırılmasın diye
#  mevcut bileşenlerin ağırlık toplamına bölünür).
# (kolon adı, yön, ağırlık)  yön=+1 -> büyük iyi, yön=-1 -> küçük iyi
CONSENSUS_COMPONENTS = [
    ("aktivite_tahmini", +1, 1.0),
    ("vina_affinity", -1, 1.0),
    ("gnina_CNNscore", +1, 1.0),
    ("gnina_CNNaffinity", +1, 1.0),
    ("bbb_composite", +1, 0.5),
]
TOP_LEADS = 10
# Pozitif kontrolün (Erlotinib) sıralaması, adaylarla AYNI bileşen kümesiyle
# skorlanmadıysa anlamlı değildir. Aşama 6 bunu denetler ve uyumsuzluk varsa
# kontrolün sırasını "kiyaslanamaz" olarak işaretler.
CONTROL_REQUIRE_SAME_COMPONENTS = True

# ---------------------------------------------------------------------------
# YAN HEDEF (OFF-TARGET) İŞARETLEMESİ
# ---------------------------------------------------------------------------
# Beyin içi yan hedefler. CNS hedefli bir molekülün kolinerjik (AChE) ya da
# monoaminerjik (MAO-B) sistemi de vurması bir yan etki sinyalidir.
#
# BU LİSTE SİLME SEBEBİ DEĞİL, İŞARET SEBEBİDİR. AŞAMA 6 bu hedeflerin
# TAMAMLANMIŞ koşumu varsa adayları işaretler; koşum yoksa kolon hiç
# oluşmaz (uydurma bir "temiz" raporu üretmek, bakmamaktan kötüdür).
YAN_HEDEFLER = ("ache", "maob")

# Yan hedef uyarısı eşiği, kcal/mol: aday, YAN HEDEFİN kendi referans
# ilacından bu kadar iyi (ya da daha iyi) bağlanıyorsa işaretlenir.
# 0.0 = "referansla aynı ya da daha iyi".
YAN_HEDEF_ESIK = 0.0


# A49: ÇALIŞMA ALANININ yan hedef seçimi. `None` = seçim yok.
# Hedefin kendisi gibi (bkz. `hedef_sec`) bağlam başına ayarlanıyor:
# `alanlar.alan_baglami()` bunu alanın künyesinden kurar ve çıkarken geri
# alır. Böylece ayarı okuyan HER YER (kurulum kartı, sonuç paneli, aşama
# raporları) aynı seçimi görür; her çağrı yerine ayrı parametre eklemek
# gerekmez ve bir yerin unutulup eski listeyi yazması mümkün olmaz.
_YAN_HEDEF_SECIM: Optional[List[str]] = None


def yan_hedef_sec(liste: Optional[List[str]]) -> None:
    """Bu bağlamın yan hedeflerini ayarla. `None` = seçimi kaldır.

    BOŞ LİSTE ile `None` AYNI ŞEY DEĞİL: boş liste "yan hedef taraması
    istemiyorum" demek, `None` ise "seçmedim, proje varsayılanı işlesin".
    """
    global _YAN_HEDEF_SECIM
    _YAN_HEDEF_SECIM = None if liste is None else [str(h) for h in liste]


def yan_hedef_secimi() -> Optional[List[str]]:
    """Bağlamda ayarlı seçim (yoksa None) — geri almak için."""
    return None if _YAN_HEDEF_SECIM is None else list(_YAN_HEDEF_SECIM)


def yan_hedefler() -> List[str]:
    """İşaretlenecek yan hedefler; ana hedefin KENDİSİ listeden çıkarılır.

    Ana hedef aynı zamanda yan hedef listesindeyse (ör. AChE taraması),
    molekülün kendi hedefine bağlanması "yan etki" olarak işaretlenirdi.

    Sıra (A49): önce çalışma alanının seçimi, sonra ortam değişkeni
    (operatör yolu), sonra projenin varsayılanı. Alanın seçimi öne geçiyor
    çünkü o, kullanıcının arayüzde kendi eliyle yaptığı seçim.
    """
    if _YAN_HEDEF_SECIM is not None:
        liste = list(_YAN_HEDEF_SECIM)
    else:
        ortam = (ortam_oku("YAN_HEDEF") or "").strip()
        if ortam:
            liste = [h.strip() for h in ortam.split(",") if h.strip()]
        else:
            liste = list(YAN_HEDEFLER)
    return [h for h in liste if h != HEDEF.anahtar]


def hedef_baglami() -> str:
    """Rapor ve site başlığının önüne gelecek KISA bağlam.

    NEDEN (DUZELTILECEKLER A26): başlık eskiden `HEDEF.hastalik` ile
    kuruluyordu, yani AChE koşumunun raporu "Alzheimer hastalığı / AChE"
    diye başlıyordu. O reseptör Alzheimer ilacı için koşmuyor; yan etki
    kontrolü için koşuyor. BRAF koşumu da "BRAF V600E mutant melanom"
    diye başlıyordu. İkisi de doğru bilgiydi ama koşumun NE OLDUĞUNU
    yanlış anlatıyordu.

    Bağlam burada ÜRETİLİYOR, elle yazılmıyor: tek kaynak `gbm_rolu`
    alanının dolu olup olmaması ve `YAN_HEDEFLER` listesi.
    """
    if HEDEF.anahtar in set(YAN_HEDEFLER):
        return "Yan etki kontrolü"
    if HEDEF.gbm_gerekceli:
        return "Glioblastoma"
    return "Yöntem örneği"

# ----------------------------------------------------------------------------
# 8b. Aşama 7 — yayın + "kendi molekülünü dene" bağlantısı
# ----------------------------------------------------------------------------
# Yayın modeli: SONUÇ statiktir (site/index.html, hesaplama yok, trafik sınırı
# yok, sunucu yok), KOŞMAK isteyen ziyaretçi kendi Colab kotasıyla koşar.
# Yani bu projenin sahibine hiçbir koşulda sunucu/fatura/kuyruk çıkmaz.
#
# Colab bağlantısı şu biçimdedir ve bir GitHub deposu gerektirir:
#   https://colab.research.google.com/github/<depo>/blob/<dal>/<notebook>
# Depo adı sırayla şuradan çözülür (07_yayinla.py):
#   1) --colab-depo kullanici/depo
#   2) GBM_COLAB_DEPO ortam değişkeni
#   3) proje kökündeki git deposunun `origin` adresi
# Hiçbiri yoksa şerit SAYFAYA EKLENMEZ (ölü bağlantı yayınlamaktan iyidir) ve
# konsolda nasıl verileceği yazar.
COLAB_DEPO = (ortam_oku("COLAB_DEPO") or "").strip() or None
COLAB_DAL = (ortam_oku("COLAB_DAL") or "main").strip() or "main"
COLAB_NOTEBOOK = (ortam_oku("COLAB_NOTEBOOK") or "").strip() \
    or "notebooks/BASLA.ipynb"
# NEDEN ORTAMDAN OKUNABILIYOR (A45, 23 Aralik 2026): bunu TESTLER icin
# ekledik, kullanici icin degil. Eskiden "defter yoksa ne oluyor" durumunu
# sinayan tek yol, DEPODAKI GERCEK dosyayi kenara tasiyip (shutil.move)
# sonra `finally` ile geri koymakti. O pencere acikken kosum yarida
# kalirsa -- ya da ayni depoda IKI test paketi birden koşarsa -- dosya
# geri gelmiyordu. 23 Aralik gecesi tam bu oldu: iki oturum ayni anda tam
# paketi kosturdu ve notebooks/BASLA.ipynb depodan kayboldu (icerigi
# git'te durdugu icin veri kaybi olmadi, ama depo kirmizi kaldi ve iki
# suit dustu). Artik test kendi gecici yolunu veriyor; HICBIR test gercek
# agaca dokunmuyor. Degeri verilmezse davranis aynen eskisi gibi.
# Ziyaretçi notebook'u içinde deponun yazılı olduğu satırın anahtarı. AŞAMA 7
# depo adını çözdüğünde bu satırı notebook'a da yazar; iki yerde elle
# güncellemek gerekmesin (biri güncellenip diğeri unutulursa buton açılıyor
# ama notebook yanlış depoyu klonluyor olurdu).
COLAB_NOTEBOOK_ANAHTAR = "DEPO = "
COLAB_NOTEBOOK_YERTUTUCU = "KULLANICI/DEPO"
# Depodaki defterlerde YAZILI duran depo adi. Bu bir yedek degil, dogru
# cevaptir: defteri GitHub uzerinden acan ziyaretci icin AŞAMA 7 hic
# kosmaz, yani dosyada ne yaziyorsa o kullanilir. Yer tutucu kalirsa
# defter var olmayan bir depodan indirmeye calisir (HTTP 404).
COLAB_DEPO_VARSAYILAN = "Kursat1350/denizel-dogal-urun-taramasi"

# ----------------------------------------------------------------------------
# 9. Hızlı duman testi (plumbing kontrolü — veri uydurmaz, sadece küçültür)
# ----------------------------------------------------------------------------
SMOKE = {
    "max_cmnpd": 300,
    "top_n": 6,
    "epochs": 5,
    "exhaustiveness": 4,
    "embed_timeout_s": 45,     # duman testinde molekul basina sert sinir
    "vina_timeout_s": 180,     # duman testinde docking ligand basina sert sinir
}
