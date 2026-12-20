#!/usr/bin/env python3
"""
AŞAMA 4/5 duzeltmelerinin testi.

Test edilenler GERCEK koddur; yalnizca gnina binary'si ve pip taklit edilir
(bu makinede Linux binary'si yok, 1.9 GB indirme de yapilamaz).

  [1] config: statik varlik ve URL
  [2] soname -> tekerlek eslemesi (libnvToolsExt dahil)
  [3] cuda_tamamla: pip basarili olsa bile soname saglanmadiysa raporluyor mu
  [4] saglanan_sonames / cuda12_lib_dirs diskten gercekten okuyor mu
  [5] gnina skor-ligand hizalamasi (sessiz veri bozulmasi)
  [6] baslatamayan binary'de erken ve teshisli durma

Kullanim:  <python> test_asama45.py <proje_koku>
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import types
from pathlib import Path

GECEN, KALAN = 0, 0
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  - {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  - {ayrinti}" if ayrinti else ""))


KOK = Path(sys.argv[1]).resolve()
GECICI = Path(tempfile.mkdtemp(prefix="asama45_"))
os.environ["GBM_ROOT"] = str(GECICI)
sys.path.insert(0, str(KOK / "src"))

import config  # noqa: E402
import common as C  # noqa: E402

config.ensure_dirs()


def modul_yukle(ad: str, yol: Path):
    spec = importlib.util.spec_from_file_location(ad, yol)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[ad] = mod
    spec.loader.exec_module(mod)
    return mod


KUR = modul_yukle("kur00", KOK / "src" / "00_setup.py")
RESC = modul_yukle("resc05", KOK / "src" / "05_rescoring.py")

# ===========================================================================
print("\n[1] config: statik gnina varligi")
ok("surum 1.3.3", config.GNINA_VERSION == "1.3.3", config.GNINA_VERSION)
ok("varlik statik yapi", config.GNINA_ASSET == "gnina.cuda12.8.static",
   config.GNINA_ASSET)
ok("URL varligi iceriyor", config.GNINA_URL.endswith(
    "/v1.3.3/gnina.cuda12.8.static"), config.GNINA_URL)
ok("URL eski duz 'gnina' varligina gitmiyor",
   not config.GNINA_URL.endswith("/gnina"))
ok("asgari boyut statik yapiya gore", config.BINARY_MIN_BYTES["gnina"] >= 1_000_000_000,
   f"{config.BINARY_MIN_BYTES['gnina'] / 1e9:.2f} GB")
ok("yedek surum listesi var", len(config.GNINA_YEDEK_SURUMLER) >= 1,
   str(config.GNINA_YEDEK_SURUMLER))

# ===========================================================================
print("\n[2] soname -> tekerlek eslemesi")
ok("libcudart.so.12 -> cu12",
   KUR.tekerlek_sec("libcudart.so.12") == "nvidia-cuda-runtime-cu12",
   str(KUR.tekerlek_sec("libcudart.so.12")))
ok("libcudart.so.11.0 -> cu11 (major soname'den okunuyor)",
   KUR.tekerlek_sec("libcudart.so.11.0") == "nvidia-cuda-runtime-cu11",
   str(KUR.tekerlek_sec("libcudart.so.11.0")))
ok("libcublas.so.12 -> cu12",
   KUR.tekerlek_sec("libcublas.so.12") == "nvidia-cublas-cu12")
# ESAS DUZELTME: eskiden haritada yoktu -> hicbir sey kurulmuyordu.
ok("libnvToolsExt.so.1 artik eslesiyor",
   KUR.tekerlek_sec("libnvToolsExt.so.1") == "nvidia-nvtx-cu12",
   str(KUR.tekerlek_sec("libnvToolsExt.so.1")))
ok("libnvToolsExt CUDA major'u 1 sanmiyor",
   "cu1" != (KUR.tekerlek_sec("libnvToolsExt.so.1") or "")[-3:])
ok("libcudnn.so.8 -> 8.x pinli",
   KUR.tekerlek_sec("libcudnn.so.8") == "nvidia-cudnn-cu12==8.9.7.29",
   str(KUR.tekerlek_sec("libcudnn.so.8")))
ok("libcudnn.so.9 -> 9.x",
   "9" in (KUR.tekerlek_sec("libcudnn.so.9") or ""),
   str(KUR.tekerlek_sec("libcudnn.so.9")))
ok("libcudnn major'u CUDA major'u sanilmiyor",
   "cu8" not in (KUR.tekerlek_sec("libcudnn.so.8") or ""))
ok("bilinmeyen kutuphane None dondurur",
   KUR.tekerlek_sec("libmystery.so.3") is None)
ok("soname_coz major'u ayiriyor",
   KUR.soname_coz("libcudart.so.11.0") == ("libcudart", "11"),
   str(KUR.soname_coz("libcudart.so.11.0")))
ok("major'suz soname cokmuyor",
   KUR.soname_coz("libfoo.so") == ("libfoo", ""))

# ===========================================================================
print("\n[3] cuda_tamamla: kurulum != saglanmis")
cagrilan: list = []


def sahte_pip_basarili(paketler):
    cagrilan.append(list(paketler))
    return 0


def sahte_pip_basarisiz(paketler):
    cagrilan.append(list(paketler))
    return 1


gercek_pip = KUR.pip_install
gercek_sonames = C.saglanan_sonames

# (a) pip gecti ama soname yine yok -> saglanmayan dolu olmali
KUR.pip_install = sahte_pip_basarili
C.saglanan_sonames = lambda: {}
cagrilan.clear()
r = KUR.cuda_tamamla(["libnvToolsExt.so.1"])
ok("pip cagrildi", cagrilan and cagrilan[0] == ["nvidia-nvtx-cu12"], str(cagrilan))
ok("kurulan rapor ediliyor", r["kurulan"] == ["nvidia-nvtx-cu12"], str(r["kurulan"]))
ok("saglanmayan soname bildiriliyor (ESAS DUZELTME)",
   r["saglanmayan"] == ["libnvToolsExt.so.1"], str(r["saglanmayan"]))

# (b) pip gecti ve soname geldi -> saglanmayan bos
C.saglanan_sonames = lambda: {"libnvToolsExt.so.1": Path("/x/libnvToolsExt.so.1")}
r = KUR.cuda_tamamla(["libnvToolsExt.so.1"])
ok("soname geldiyse saglanmayan bos", r["saglanmayan"] == [], str(r["saglanmayan"]))

# (c) pip basarisiz
KUR.pip_install = sahte_pip_basarisiz
r = KUR.cuda_tamamla(["libcudart.so.12"])
ok("pip basarisizsa kurulan bos", r["kurulan"] == [], str(r["kurulan"]))
ok("pip basarisizsa eksik hala bildiriliyor",
   r["saglanmayan"] == ["libcudart.so.12"])

# (d) haritada olmayan kutuphane
C.saglanan_sonames = lambda: {}
KUR.pip_install = sahte_pip_basarili
r = KUR.cuda_tamamla(["libmystery.so.3"])
ok("eslesmeyen kutuphane ayrica listeleniyor",
   r["eslesmeyen"] == ["libmystery.so.3"], str(r["eslesmeyen"]))
ok("eslesmeyen icin pip cagrilmiyor", r["kurulan"] == [])

KUR.pip_install = gercek_pip
C.saglanan_sonames = gercek_sonames

# ===========================================================================
print("\n[4] saglanan_sonames diskten okuyor")
sahte_site = GECICI / "sahte_site"
(sahte_site / "nvidia" / "nvtx" / "lib").mkdir(parents=True, exist_ok=True)
(sahte_site / "nvidia" / "nvtx" / "lib" / "libnvToolsExt.so.1").write_bytes(b"x")
(sahte_site / "nvidia" / "cublas" / "lib").mkdir(parents=True, exist_ok=True)
(sahte_site / "nvidia" / "cublas" / "lib" / "libcublas.so.12").write_bytes(b"x")

gercek_dirs = C.cuda12_lib_dirs
C.cuda12_lib_dirs = lambda: [sahte_site / "nvidia" / "nvtx" / "lib",
                             sahte_site / "nvidia" / "cublas" / "lib"]
bulunan = C.saglanan_sonames()
ok("nvtx soname bulundu", "libnvToolsExt.so.1" in bulunan)
ok("cublas soname bulundu", "libcublas.so.12" in bulunan)
ok("olmayan soname bulunmadi", "libcudnn.so.8" not in bulunan)
C.cuda12_lib_dirs = gercek_dirs

ok("cuda12_lib_dirs cokmeden calisiyor",
   isinstance(C.cuda12_lib_dirs(), list))
ortam = C.cuda_env()
ok("cuda_env surecin kendi ortamini bozmuyor",
   os.environ.get("LD_LIBRARY_PATH") == ortam.get("LD_LIBRARY_PATH")
   or "LD_LIBRARY_PATH" not in os.environ)

# ===========================================================================
print("\n[5] gnina skor-ligand hizalamasi")
from rdkit import Chem  # noqa: E402
from rdkit.Chem import AllChem  # noqa: E402

# Reseptor dosyasi (icerigi onemsiz; yalnizca varligi araniyor)
(config.DOCKING_DIR / "receptor_h.pdb").write_text("ATOM\nEND\n", encoding="utf-8")

POZ = config.DOCKING_DIR / "poses_best.sdf"
w = Chem.SDWriter(str(POZ))
ADLAR = ["LIG_A", "LIG_B", "LIG_C"]
for ad in ADLAR:
    m = Chem.AddHs(Chem.MolFromSmiles("CCO"))
    AllChem.EmbedMolecule(m, randomSeed=1)
    m.SetProp("_Name", ad)
    m.SetProp("ligand_id", ad)
    w.write(m)
w.close()

def ara_kayitlari_sil() -> None:
    """Asama 5'in ara kayitlarini temizle.

    NEDEN GEREKLI (20 Aralik 2026). Asama 5 artik her parcayi diske
    yaziyor ve ayni ayarlarla ikinci kez CAGRILDIGINDA gnina'yi HIC
    calistirmiyor (A38 madde 12-a: kapanan oturum isi bastan yapmasin).
    Bu dosyadaki senaryolar ayni poz dosyasini art arda kullandigi icin
    ikinci senaryo birincinin kaydini okuyor ve gnina cagrilmiyordu:
    "stdout'tan okunuyor" denetimi GERCEKTE olcmedigi seyi olcer hale
    geldi. Her senaryodan once kayitlar siliniyor.
    """
    import shutil
    shutil.rmtree(config.DOCKING_DIR / "yarim", ignore_errors=True)


RESC.gnina_available = lambda: Path("sahte-gnina")
gercek_run = C.run_cmd
cagri_sayaci = [0]


def blok(cnn: float) -> str:
    return (f"Affinity: -7.0\nCNNscore: {cnn:.4f}\n"
            f"CNNaffinity: {cnn + 1:.4f}\nCNNvariance: 0.01\n")


def run_eksik_cikti(cmd, timeout=0, env=None, **kw):
    """gnina 3 pozdan 2'sini dondursun (ESKIDEN sessizce kayardi)."""
    cagri_sayaci[0] += 1
    if "-o" in cmd:
        hedef = Path(cmd[cmd.index("-o") + 1])
        w2 = Chem.SDWriter(str(hedef))
        for i in range(2):
            m = Chem.AddHs(Chem.MolFromSmiles("CCO"))
            AllChem.EmbedMolecule(m, randomSeed=1)
            m.SetProp("CNNscore", f"{0.5 + i:.4f}")
            m.SetProp("CNNaffinity", f"{6.0 + i:.4f}")
            w2.write(m)
        w2.close()
    return subprocess.CompletedProcess(cmd, 0, stdout=blok(0.5) + blok(1.5), stderr="")


C.run_cmd = run_eksik_cikti
ara_kayitlari_sil()
hata = ""
try:
    RESC.gnina_rescore(POZ, chunk_size=50)
    patladi = False
except RuntimeError as exc:
    patladi, hata = True, str(exc)
ok("eksik skor sessizce kaydirilmiyor (ESAS DUZELTME)", patladi, hata[:90])
ok("hata mesaji sayilari soyluyor", "2 skor" in hata and "3 poz" in hata, hata[:90])


def run_tam_cikti(cmd, timeout=0, env=None, **kw):
    cagri_sayaci[0] += 1
    if "-o" in cmd:
        hedef = Path(cmd[cmd.index("-o") + 1])
        w2 = Chem.SDWriter(str(hedef))
        for i in range(3):
            m = Chem.AddHs(Chem.MolFromSmiles("CCO"))
            AllChem.EmbedMolecule(m, randomSeed=1)
            m.SetProp("CNNscore", f"{0.10 * (i + 1):.4f}")
            m.SetProp("CNNaffinity", f"{6.0 + i:.4f}")
            w2.write(m)
        w2.close()
    return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")


C.run_cmd = run_tam_cikti
ara_kayitlari_sil()
df = RESC.gnina_rescore(POZ, chunk_size=50)
ok("tam cikti kabul ediliyor", len(df) == 3, f"{len(df)} satir")
ok("ligand sirasi korunuyor", list(df["ligand_id"]) == ADLAR,
   str(list(df["ligand_id"])))
ok("skorlar dogru liganda yazildi",
   abs(float(df.loc[df.ligand_id == "LIG_C", "gnina_CNNscore"].iloc[0]) - 0.30) < 1e-6,
   str(df.loc[df.ligand_id == "LIG_C", "gnina_CNNscore"].tolist()))

# A38 madde 12-a: ayni ayarlarla ikinci kez cagrilinca gnina HIC kosmamali.
# Colab oturumu kapanip kullanici yeniden baslattiginda saatlerce suren CNN
# puanlamasinin bastan yapilmamasinin olcumu budur.
_sayac_once = cagri_sayaci[0]
df_tekrar = RESC.gnina_rescore(POZ, chunk_size=50)
ok("ara kayit varken gnina YENIDEN kosmuyor", cagri_sayaci[0] == _sayac_once,
   f"{cagri_sayaci[0] - _sayac_once} yeni cagri")
ok("ara kayittan donen tablo ayni", len(df_tekrar) == 3
   and list(df_tekrar["ligand_id"]) == ADLAR, str(len(df_tekrar)))
ok("ara kayittan donen skorlar sayi (nesne degil)",
   str(df_tekrar["gnina_CNNscore"].dtype).startswith("float"),
   str(df_tekrar["gnina_CNNscore"].dtype))
ok("ara kayittan donen skor dogru liganda",
   abs(float(df_tekrar.loc[df_tekrar.ligand_id == "LIG_C",
                           "gnina_CNNscore"].iloc[0]) - 0.30) < 1e-6)
# Ayar degisince (parca boyutu) kayit yok sayilmali: gnina TEKRAR kosmali.
_sayac_once = cagri_sayaci[0]
RESC.gnina_rescore(POZ, chunk_size=2)
ok("ayar degisince ara kayit yok sayiliyor", cagri_sayaci[0] > _sayac_once,
   f"{cagri_sayaci[0] - _sayac_once} yeni cagri")

# stdout'a geri donus: -o dosyasi hic yazilmazsa stdout'tan okunmali
def run_sadece_stdout(cmd, timeout=0, env=None, **kw):
    cagri_sayaci[0] += 1
    return subprocess.CompletedProcess(
        cmd, 0, stdout=blok(0.2) + blok(0.4) + blok(0.6), stderr="")


C.run_cmd = run_sadece_stdout
ara_kayitlari_sil()
df2 = RESC.gnina_rescore(POZ, chunk_size=50)
ok("cikti dosyasi yoksa stdout'tan okunuyor", len(df2) == 3, f"{len(df2)} satir")
ok("stdout skorlari dogru", abs(float(df2["gnina_CNNscore"].iloc[0]) - 0.2) < 1e-6)

# ===========================================================================
print("\n[6] baslatilamayan binary")


def run_baglayici_hatasi(cmd, timeout=0, env=None, **kw):
    cagri_sayaci[0] += 1
    raise RuntimeError(
        "Komut basarisiz (rc=127): gnina: error while loading shared "
        "libraries: libnvToolsExt.so.1: cannot open shared object file")


C.run_cmd = run_baglayici_hatasi
ara_kayitlari_sil()
cagri_sayaci[0] = 0
hata2 = ""
try:
    RESC.gnina_rescore(POZ, chunk_size=50)
    patladi2 = False
except RuntimeError as exc:
    patladi2, hata2 = True, str(exc)
ok("baglayici hatasinda duruluyor", patladi2)
ok("ayni binary ikinci kez denenmiyor", cagri_sayaci[0] == 1,
   f"{cagri_sayaci[0]} cagri")
ok("hata teshis veriyor", "BASLATILAMIYOR" in hata2, hata2[:80])
ok("hata statik varligi isaret ediyor", "gnina.cuda12.8.static" in hata2)

C.run_cmd = gercek_run

# ===========================================================================
print("\n[9] 04_docking: reseptor PDBQT'sinde Vina'nin tanimadigi etiket")
# OLCULEN KUSUR (c-MET / 2WGJ, 16 Aralik 2026): meeko mk_prepare_receptor
# RuntimeError verince yedek yol OpenBabel -xr'ye dusuyor. OpenBabel ciktiya
# COMPND ve AUTHOR basligi yaziyor ve Vina 1.2.5 bunu gorur gormez
# "PDBQT parsing error: Unknown or inappropriate tag found in rigid receptor"
# deyip cikiyor. Yani YEDEK YOL, tam da ihtiyac duyuldugu makinede
# yerlestirmeyi HER ZAMAN dusuruyordu. VEGFR2'de gorulmedi cunku orada meeko
# calisti; kusur yalnizca en az kosulan yoldaydi.
DOCK = modul_yukle("dock04", KOK / "src" / "04_docking.py")
ok("pdbqt_etiket_temizle var", hasattr(DOCK, "pdbqt_etiket_temizle"))
ok("gecerli etiket kumesi tanimli", "ATOM" in DOCK.PDBQT_GECERLI_ETIKET
   and "COMPND" not in DOCK.PDBQT_GECERLI_ETIKET)

_pdbqt = GECICI / "receptor_test.pdbqt"
_pdbqt.write_text(
    "REMARK  Name = receptor_h.pdb\n"
    "COMPND    receptor_clean.pdb \n"
    "AUTHOR    GENERATED BY OPEN BABEL 3.2.1\n"
    "ATOM      1  C   ASP A 807     -41.251 -10.351   9.132  "
    "1.00  0.00    +0.274 C \n"
    "ATOM      2  O   ASP A 807     -40.258  -9.725   8.750  "
    "1.00  0.00    -0.272 OA\n"
    "TER\n"
    "COMPND    ikinci kopya\n"
    "END\n", encoding="utf-8", newline="\n")
_atilan = DOCK.pdbqt_etiket_temizle(_pdbqt)
_sonra = _pdbqt.read_text(encoding="utf-8").splitlines()
ok("COMPND atildi", _atilan.get("COMPND") == 2, str(_atilan))
ok("AUTHOR atildi", _atilan.get("AUTHOR") == 1, str(_atilan))
ok("ATOM satirlari KORUNDU",
   sum(1 for l in _sonra if l.startswith("ATOM")) == 2)
ok("REMARK korundu (Vina kabul ediyor)",
   any(l.startswith("REMARK") for l in _sonra))
ok("TER korundu", any(l.startswith("TER") for l in _sonra))
ok("END korundu", any(l.startswith("END") for l in _sonra))
ok("dosyada COMPND kalmadi",
   not any(l.startswith("COMPND") for l in _sonra))
ok("satir sonu LF (Vina CR'yi etiketin parcasi sayardi)",
   "\r" not in _pdbqt.read_text(encoding="utf-8"))

# Temiz dosya DEGISTIRILMIYOR: gereksiz yazma, dosya tarihini bozar ve
# "neden degisti" sorusunu doguru.
_temiz = GECICI / "temiz.pdbqt"
_icerik = ("ATOM      1  C   ASP A 807     -41.251 -10.351   9.132  "
           "1.00  0.00    +0.274 C \nEND\n")
_temiz.write_text(_icerik, encoding="utf-8", newline="\n")
_mtime = _temiz.stat().st_mtime_ns
ok("temiz dosyada atilan yok", DOCK.pdbqt_etiket_temizle(_temiz) == {})
ok("temiz dosya yeniden YAZILMADI", _temiz.stat().st_mtime_ns == _mtime)
ok("icerik aynen duruyor",
   _temiz.read_text(encoding="utf-8") == _icerik)

_yok = GECICI / "olmayan.pdbqt"
ok("olmayan dosyada cokmuyor", DOCK.pdbqt_etiket_temizle(_yok) == {})

ok("yedek yol temizligi CAGIRILIYOR",
   "pdbqt_etiket_temizle(out_pdbqt)" in
   (KOK / "src" / "04_docking.py").read_text(encoding="utf-8"),
   "fonksiyonun var olmasi yetmez, cagrilmasi gerek")
ok("atilan satirlar ozet JSON'a yaziliyor",
   "atilan satir:" in (KOK / "src" / "04_docking.py").read_text(
       encoding="utf-8"),
   "dosyadan satir silip soylememek iz birakmaz")

# ===========================================================================
print("\n" + "=" * 70)
print(f"GECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
import shutil  # noqa: E402

shutil.rmtree(GECICI, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
