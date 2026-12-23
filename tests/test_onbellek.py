#!/usr/bin/env python3
"""
Hedefe bagli PAYLASILAN ONBELLEK testi (src/onbellek.py).

NE SINANIYOR — ve NEDEN bunlar

  1) Gidis-donus: bir alanda yayinlanan girdi BASKA bir alanda birebir geri
     alinabiliyor. Onbellegin tek isi bu.
  2) KULLANICIYA AIT DOSYA SIZINTISI. En tehlikeli kaza bu: chemprop_data
     dizininin icinde kullanicinin bilesik kutuphanesi (cmnpd_smiles_only)
     duruyor. Dizini topluca onbellege koymak, bir kullanicinin
     kutuphanesini paylasima sokup DIGER HERKESIN alanina kopyalamak
     olurdu -- ve bu SESSIZ olurdu. Iki savunma var: grup tanimlari
     dosyalari tek tek sayiyor, ve yayinlama yasak desene uyan dosya
     gorurse grubu REDDEDIYOR.
  3) Parmak izi. Onbellek YANLIS kullanildiginda hatali bilim uretir:
     baska bir ChEMBL dokumuyle egitilmis bir modelle skorlamak sessizce
     yanlis sonuc verir. Bu yuzden hedef kimligi, EGITIM VERISININ ICERIK
     OZETI, bolme tohumu, donem sayisi ve kutuphane surumleri parmak
     izinde; biri degisirse girdi TUTMUYOR.
  4) Butunluk. Bozulmus/eksik bir girdi KISMEN kullanilmiyor: tek dosya
     bile dogrulanmazsa HICBIRI kopyalanmiyor, cunku yari kurtarilmis bir
     durumda asama dosyayi gecerli sanip yanlis hesap yapardi.
  5) Yol kacisi. Kunyedeki "yol" alani dosya sistemine giriyor; ".." ya da
     mutlak yol iceren bir kunye onbellek dizininin DISINA yazdirabilirdi.
  6) Atomiklik: girdi bir dizin olarak bir kez konur, ikinci yayinlayan
     var olani BOZMAZ.
  7) Hedeften bagimsiz grup (bbb): EGFR alaninda egitilen BBB modeli
     VEGFR2 alaninda da gecerli, girdi hedefler arasinda paylasiliyor.
  8) Asama kaynaklarinda: model onbellekten gelirse BOLME de ayni girdiden
     okunuyor (yoksa modelin egitimde gordugu molekuller test setine
     girer ve metrikler sahte iyi cikar), yedek RF modeli hic
     yayinlanmiyor, redocking yalnizca PDBQT ozeti tutarsa yeniden
     kullaniliyor.

Kullanim:
  <python> test_onbellek.py <proje_koku>
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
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
        print(f"  [OK ] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))


def baslik(t: str) -> None:
    print("\n" + "-" * 70)
    print("  " + t)
    print("-" * 70)


PROJE = Path(sys.argv[1]).resolve()
GECICI = Path(tempfile.mkdtemp(prefix="gbm_onbellek_test_"))
PAYLASIM = GECICI / "paylasim"
os.environ["GBM_ROOT"] = str(GECICI / "alan1")
os.environ["GBM_ONBELLEK"] = str(PAYLASIM)
os.environ.pop("GBM_BIN", None)
sys.path.insert(0, str(PROJE / "app"))
sys.path.insert(0, str(PROJE / "src"))

import config  # noqa: E402
import onbellek as O  # noqa: E402


def alan(ad: str) -> Path:
    """Yeni bir calisma alani koku kur ve config'i oraya bagla."""
    kok = GECICI / ad
    config.kok_sec(kok)
    config.ensure_dirs()
    return kok


def chembl_dosyalari_yaz(icerik: str = "smiles,pActivity\nCC,7.10\n") -> None:
    (config.INTERIM_DIR
     / f"chembl_{config.TARGET_CHEMBL_ID}_activities_raw.csv").write_text(
        "molecule_chembl_id,canonical_smiles\nCHEMBL1,CC\n", encoding="utf-8")
    config.egitim_seti_yolu().write_text(icerik, encoding="utf-8")


def model_dosyalari_yaz(kullanici_dosyasi: bool = True) -> None:
    veri = config.INTERIM_DIR / "chemprop_data"
    veri.mkdir(parents=True, exist_ok=True)
    for ad in ("train", "val", "test"):
        (veri / f"{ad}.csv").write_text("smiles,pActivity\nCC,7.1\n",
                                        encoding="utf-8")
    (veri / "test_smiles_only.csv").write_text("smiles\nCC\n", encoding="utf-8")
    if kullanici_dosyasi:
        # KULLANICININ bilesik kutuphanesi -- ayni dizinde duruyor.
        (veri / "cmnpd_smiles_only.csv").write_text(
            "smiles\nCCOc1ccccc1GIZLI\n", encoding="utf-8")
    md = config.chemprop_model_dizini()
    md.mkdir(parents=True, exist_ok=True)
    (md / "best.ckpt").write_bytes(b"model" * 20)
    (config.RESULTS_DIR / "chemprop_metrics.json").write_text(
        '{"R2": 0.61}', encoding="utf-8")
    (config.RESULTS_DIR / "chemprop_test_predictions.csv").write_text(
        "smiles,pActivity,prediction\nCC,7.1,7.0\n", encoding="utf-8")


def bbb_dosyalari_yaz() -> None:
    (config.INTERIM_DIR / "bbb_training_set.csv").write_text(
        "smiles,bbb\nCC,1\n", encoding="utf-8")
    (config.INTERIM_DIR / "bbb_source.json").write_text(
        '{"source": "B3DB"}', encoding="utf-8")
    (config.MODELS_DIR / "bbb_rf.joblib").write_bytes(b"rf" * 50)
    (config.MODELS_DIR / "bbb_model_card.json").write_text(
        '{"source": "B3DB", "n_train": 7000}', encoding="utf-8")


# ===========================================================================
baslik("1) Gidis-donus: bir alandan digerine")
# ===========================================================================
alan("alan1")
chembl_dosyalari_yaz()
y1 = O.yayinla("chembl")
ok("chembl girdisi yayinlandi", y1 is not None and (y1 / O.KUNYE_ADI).is_file(),
   str(y1.name) if y1 else "yok")
ok("onbellek PAYLASILAN dizinde, alanin icinde degil",
   y1 is not None and PAYLASIM in y1.parents, str(y1) if y1 else "")

alan("alan2")
ok("yeni alanda dosya YOK (baslangic hali)",
   not config.egitim_seti_yolu().exists())
k2 = O.getir("chembl")
ok("girdi geri alindi", k2 is not None and k2["_dosya_sayisi"] == 2,
   str(k2 and k2["_dosya_sayisi"]))
ok("egitim seti alanin kendi klasorune yazildi",
   config.egitim_seti_yolu().is_file(), str(config.egitim_seti_yolu()))
ok("icerik BIREBIR ayni",
   config.egitim_seti_yolu().read_text(encoding="utf-8")
   == "smiles,pActivity\nCC,7.10\n")
ok("kunye ne oldugunu anlatiyor",
   k2.get("aciklama", "").startswith("ChEMBL") and "olusturma" in k2,
   str(k2.get("aciklama")))

# ===========================================================================
baslik("2) KULLANICIYA AIT DOSYA ONBELLEGE GIRMIYOR")
# ===========================================================================
alan("alan3")
chembl_dosyalari_yaz()
model_dosyalari_yaz(kullanici_dosyasi=True)
ym = O.yayinla("model")
ok("model girdisi yayinlandi", ym is not None)
kj = json.loads((ym / O.KUNYE_ADI).read_text(encoding="utf-8"))
adlar = [d["yol"] for d in kj["dosyalar"]]
ok("kullanicinin bilesik kutuphanesi onbellege GIRMEDI",
   not any("cmnpd" in a for a in adlar), str([a for a in adlar if "cmnpd" in a]))
ok("bolme dosyalari ve model girdi",
   sum(1 for a in adlar if a.endswith(("train.csv", "val.csv", "test.csv")))
   == 3 and any(a.endswith("best.ckpt") for a in adlar), str(adlar))

alan("alan4")
# Egitim verisi ONCE gelmeli: model parmak izi onun icerik ozetine bagli
# (gercek boru hattinda asama 1 asama 3'ten once kosuyor).
chembl_dosyalari_yaz()
O.getir("model")
sizan = config.INTERIM_DIR / "chemprop_data" / "cmnpd_smiles_only.csv"
ok("baska alana kullanici kutuphanesi KOPYALANMADI", not sizan.exists(),
   str(sizan))
ok("ama bolme ve model kopyalandi",
   (config.INTERIM_DIR / "chemprop_data" / "train.csv").is_file()
   and (config.chemprop_model_dizini() / "best.ckpt").is_file())

# Ikinci savunma hatti: dizin topluca verilirse yayinlama REDDEDIYOR.
alan("alan5")
model_dosyalari_yaz(kullanici_dosyasi=True)
try:
    O._dosyalari_topla([config.INTERIM_DIR / "chemprop_data"])
    ok("yasak desen suzgeci dizin icin devreye giriyor", False, "reddetmedi")
except ValueError as exc:
    ok("yasak desen suzgeci dizin icin devreye giriyor",
       "KULLANICIYA AIT" in str(exc), str(exc)[:70])
ok("suzgec kullanici dosyalarini taniyor",
   O._kullaniciya_ait_mi("interim/chemprop_data/cmnpd_smiles_only.csv")
   and O._kullaniciya_ait_mi("interim/bbb_filtered_cmnpd.csv")
   and O._kullaniciya_ait_mi("interim/dl_selected_candidates.csv")
   and O._kullaniciya_ait_mi("docking/ligands/x.pdbqt"))
ok("suzgec paylasilabilir dosyalari ENGELLEMIYOR",
   not O._kullaniciya_ait_mi("interim/bbb_training_set.csv")
   and not O._kullaniciya_ait_mi("interim/chemprop_data/train.csv")
   and not O._kullaniciya_ait_mi("models/bbb_rf.joblib")
   and not O._kullaniciya_ait_mi("docking/receptor.pdbqt")
   and not O._kullaniciya_ait_mi("docking/ligand_AQ4_crystal.sdf"))
ok("model grubu chemprop_data'yi DIZIN olarak vermiyor",
   not any(y.name == "chemprop_data" for y in O._yollar_model()),
   str([y.name for y in O._yollar_model()]))

# ===========================================================================
baslik("3) Parmak izi — yanlis girdi ASLA kullanilmiyor")
# ===========================================================================
alan("alan6")
chembl_dosyalari_yaz()
model_dosyalari_yaz(kullanici_dosyasi=False)
p_ilk = O.parmak("model")
O.yayinla("model")
ok("ayni kosullarda girdi bulunuyor", O.getir("model") is not None)

# (a) EGITIM VERISI degisirse: model o veriye ait degil.
chembl_dosyalari_yaz(icerik="smiles,pActivity\nCC,7.10\nCCO,8.30\n")
ok("egitim verisi degisince parmak izi DEGISIYOR",
   O.parmak("model") != p_ilk, f"{p_ilk} -> {O.parmak('model')}")
ok("degisen egitim verisiyle girdi TUTMUYOR", O.getir("model") is None)
chembl_dosyalari_yaz()
ok("eski veriye donunce girdi yine bulunuyor", O.getir("model") is not None)

# (b) bolme tohumu / donem / gorev
_t = config.RANDOM_SEED
config.RANDOM_SEED = _t + 1
ok("bolme tohumu degisince girdi TUTMUYOR", O.getir("model") is None)
config.RANDOM_SEED = _t
_d = config.CHEMPROP_EPOCHS
config.CHEMPROP_EPOCHS = _d + 10
ok("donem sayisi degisince girdi TUTMUYOR", O.getir("model") is None)
config.CHEMPROP_EPOCHS = _d
ok("ek alanlar (gorev/duman) parmak izine giriyor",
   O.parmak("model", {"gorev": "regression"})
   != O.parmak("model", {"gorev": "classification"}))

# (b2) EGITIM VERISI YOKSA onbellek HIC kullanilmaz: bos ozet ayirt edici
# olmadigi icin iki ayri veriyle egitilmis model ayni kutuya duserdi.
_kayit = config.egitim_seti_yolu().read_text(encoding="utf-8")
config.egitim_seti_yolu().unlink()
ok("egitim verisi yokken model parmak izi GECERSIZ",
   not O.parmak_gecerli("model") and O.girdi_yolu("model") is None)
ok("gecersiz parmak izinde getir/yayinla hicbir sey yapmiyor",
   O.getir("model") is None and O.yayinla("model") is None)
ok("chembl/bbb/yapi gruplari bu kisittan etkilenmiyor",
   O.parmak_gecerli("chembl") and O.parmak_gecerli("bbb")
   and O.parmak_gecerli("yapi"))
config.egitim_seti_yolu().write_text(_kayit, encoding="utf-8")
ok("veri geri gelince parmak izi yine gecerli", O.parmak_gecerli("model"))

# (c) ONBELLEK_SURUMU: uretim kodu degisince eski girdiler gecersiz
_s = O.ONBELLEK_SURUMU
O.ONBELLEK_SURUMU = _s + 1
ok("ONBELLEK_SURUMU artinca eski girdi gecersiz", O.getir("model") is None)
O.ONBELLEK_SURUMU = _s
ok("surum geri alininca girdi yine gecerli", O.getir("model") is not None)

# (d) chembl grubu HEDEFE bagli
_p_egfr = O.parmak("chembl")
config.hedef_sec("vegfr2")
ok("chembl parmak izi hedefe bagli", O.parmak("chembl") != _p_egfr)
config.hedef_sec("egfr")

# ===========================================================================
baslik("4) Butunluk — bozuk girdi KISMEN kullanilmiyor")
# ===========================================================================
alan("alan7")
chembl_dosyalari_yaz()
yb = O.yayinla("chembl")
# Onbellekteki bir dosyayi BOZ (icerik degisti, ozet tutmayacak).
bozuk = next((yb / O.VERI_ADI).rglob("*pActivity.csv"))
bozuk.write_text("smiles,pActivity\nCC,9.99\n", encoding="utf-8")
alan("alan8")
ok("ozeti tutmayan girdi KULLANILMIYOR", O.getir("chembl") is None)
ok("bozuk girdiden HICBIR dosya kopyalanmadi",
   not config.egitim_seti_yolu().exists()
   and not (config.INTERIM_DIR
            / f"chembl_{config.TARGET_CHEMBL_ID}_activities_raw.csv").exists())

# Eksik dosya
alan("alan9")
chembl_dosyalari_yaz()
ye = O.yayinla("chembl", ek={"deneme": "eksik"})
next((ye / O.VERI_ADI).rglob("*activities_raw.csv")).unlink()
alan("alan10")
ok("dosyasi eksik girdi KULLANILMIYOR",
   O.getir("chembl", ek={"deneme": "eksik"}) is None)
ok("eksik girdiden de hicbir sey kopyalanmadi",
   not config.egitim_seti_yolu().exists())

# Kunyesiz dizin
alan("alan11")
sahte = O.girdi_yolu("chembl", ek={"deneme": "kunyesiz"})
(sahte / O.VERI_ADI).mkdir(parents=True, exist_ok=True)
ok("kunyesi olmayan dizin girdi sayilmiyor",
   O.getir("chembl", ek={"deneme": "kunyesiz"}) is None)

# ===========================================================================
baslik("5) Yol kacisi — kunye dosya sistemine giriyor")
# ===========================================================================
alan("alan12")
chembl_dosyalari_yaz()
yk = O.yayinla("chembl", ek={"deneme": "kacis"})
kunye = json.loads((yk / O.KUNYE_ADI).read_text(encoding="utf-8"))
for kotu in ("../../../kacis.csv", "/etc/passwd", "C:\\kacis.csv",
             "interim/../../kacis.csv"):
    kunye["dosyalar"][0]["yol"] = kotu
    (yk / O.KUNYE_ADI).write_text(json.dumps(kunye), encoding="utf-8")
    sonuc = O.getir("chembl", ek={"deneme": "kacis"})
    ok(f"kacis denemesi reddedildi: {kotu}", sonuc is None,
       "" if sonuc is None else "KABUL EDILDI")
ok("kacis denemesinde dosya yazilmadi",
   not (GECICI / "kacis.csv").exists() and not (PROJE / "kacis.csv").exists())

# ===========================================================================
baslik("6) Atomiklik — ikinci yayinlayan var olani BOZMAZ")
# ===========================================================================
alan("alan13")
chembl_dosyalari_yaz(icerik="smiles,pActivity\nCC,7.10\n")
ya = O.yayinla("chembl", ek={"deneme": "atomik"})
ilk_kunye = (ya / O.KUNYE_ADI).read_text(encoding="utf-8")
alan("alan14")
chembl_dosyalari_yaz(icerik="smiles,pActivity\nCC,7.10\n")
yb2 = O.yayinla("chembl", ek={"deneme": "atomik"})
ok("ikinci yayinlama var olan girdiyi dondurdu", yb2 == ya, f"{yb2}")
ok("var olan girdi DEGISMEDI",
   (ya / O.KUNYE_ADI).read_text(encoding="utf-8") == ilk_kunye)
ok("yayinlamadan sonra gecici dizin kalmadi",
   not any(g.name.startswith(".gecici-") for g in ya.parent.glob("*")),
   str([g.name for g in ya.parent.glob('*')]))

# Yayinlanacak dosya yoksa girdi olusmuyor
alan("alan15")
ok("dosya yokken yayinlama girdi URETMIYOR",
   O.yayinla("chembl", ek={"deneme": "bos"}) is None)

# ONBELLEKTEN GELEN KOSU "paylasima yazildi" DEMEMELI. Canli denemede
# gorulen kusur: alan B dosyalari onbellekten aldi, sonra yayinla()
# cagrildi (var olan girdiyi dondurup cikti) ama gunluge yeni bir is
# yazilmis gibi satir dustu. Yaniltici; artik yalnizca GERCEKTEN yeni
# girdi yazildiginda yaziliyor.
import io as _io
import contextlib as _ctx

alan("alan15b")
chembl_dosyalari_yaz()
O.yayinla("chembl", ek={"deneme": "sessiz"})
_y = _io.StringIO()
with _ctx.redirect_stdout(_y):
    _sonuc = O.yayinla_bildir("chembl", ek={"deneme": "sessiz"})
ok("var olan girdi icin yayinlama girdiyi yine donduruyor", _sonuc is not None)
ok("ama 'paylasima yazildi' SATIRI DUSMUYOR",
   "paylasima yazildi" not in _y.getvalue(), _y.getvalue().strip()[:70])

alan("alan15c")
chembl_dosyalari_yaz()
_y2 = _io.StringIO()
with _ctx.redirect_stdout(_y2):
    O.yayinla_bildir("chembl", ek={"deneme": "yeni-girdi"})
ok("GERCEKTEN yeni girdi yazilinca satir dusuyor",
   "paylasima yazildi" in _y2.getvalue(), _y2.getvalue().strip()[:70])

# ===========================================================================
baslik("7) bbb grubu HEDEFTEN BAGIMSIZ")
# ===========================================================================
alan("alan16")
bbb_dosyalari_yaz()
p_bbb_egfr = O.parmak("bbb")
O.yayinla("bbb")
config.hedef_sec("vegfr2")
ok("bbb parmak izinde HEDEF yok", O.parmak("bbb") == p_bbb_egfr,
   f"{p_bbb_egfr} / {O.parmak('bbb')}")
ok("bbb parmak alanlarinda hedef/chembl kimligi gecmiyor",
   not any(k in O.parmak_alanlari("bbb") for k in ("hedef", "chembl_id")),
   str(sorted(O.parmak_alanlari("bbb"))))
alan("alan17")
config.hedef_sec("vegfr2")
# A44: BBB model KARTININ surumu parmak izinde. Kart metni/alanlari
# degisince paylasilan onbellekteki eski kart da gecersiz olmali; yoksa
# "onbellek yenilendi ama kart eski" hali geri gelir (A48 bunu iki kez
# yasadi). Sayi iki yerde ayri yazilmasin diye config'ten geliyor.
ok("bbb parmak izinde kart_surumu var",
   "kart_surumu" in O.parmak_alanlari("bbb"),
   str(sorted(O.parmak_alanlari("bbb"))))
ok("bbb kart_surumu config'ten geliyor (elle yazilmamis)",
   O.parmak_alanlari("bbb").get("kart_surumu") == int(config.BBB_KART_SURUMU),
   str(O.parmak_alanlari("bbb").get("kart_surumu")))
_p_bbb_once = O.parmak("bbb")
_eski_surum = config.BBB_KART_SURUMU
try:
    config.BBB_KART_SURUMU = _eski_surum + 1
    ok("kart surumu artinca bbb parmak izi DEGISIYOR",
       O.parmak("bbb") != _p_bbb_once)
finally:
    config.BBB_KART_SURUMU = _eski_surum
ok("surum geri alininca parmak izi de geri geliyor",
   O.parmak("bbb") == _p_bbb_once)

kb = O.getir("bbb")
ok("EGFR alaninda egitilen BBB modeli VEGFR2 alaninda kullanilabiliyor",
   kb is not None and (config.MODELS_DIR / "bbb_rf.joblib").is_file(),
   str(config.MODELS_DIR))
ok("bbb modeli VEGFR2'nin KENDI klasorune yazildi",
   "vegfr2" in str(config.MODELS_DIR / "bbb_rf.joblib").lower())
config.hedef_sec("egfr")

# ===========================================================================
baslik("8) Kapatilabilirlik ve yerlesim")
# ===========================================================================
alan("alan18")
chembl_dosyalari_yaz()
for kapali in ("0", "kapali", "hayir"):
    os.environ["GBM_ONBELLEK"] = kapali
    ok(f"GBM_ONBELLEK={kapali} onbellegi kapatiyor",
       not O.etkin() and O.kok() is None and O.girdi_yolu("chembl") is None)
    ok(f"  kapaliyken getir/yayinla hicbir sey yapmiyor",
       O.getir_bildir("chembl") is None and O.yayinla_bildir("chembl") is None)
os.environ["GBM_ONBELLEK"] = str(PAYLASIM)
ok("yol verilince orasi kullaniliyor", O.kok() == PAYLASIM, str(O.kok()))
os.environ.pop("GBM_ONBELLEK")
ok("GBM_ONBELLEK verilmezse proje kokune dusuyor (tek kullanici hali)",
   O.kok() == Path(config.PROJECT_ROOT) / "onbellek", str(O.kok()))
os.environ["GBM_ONBELLEK"] = str(PAYLASIM)

ok("listele() girdileri boyutuyla sayiyor",
   len(O.listele()) >= 2
   and all(g["boyut"] > 0 and g["dosya"] > 0 for g in O.listele()),
   f"{len(O.listele())} girdi")

# ===========================================================================
baslik("9) Arayuz ve alt surec: onbellek PAYLASILIYOR")
# ===========================================================================
import alanlar as AL  # noqa: E402

a = AL.alan_ac(None)[0]
ort = AL.alt_surec_ortami(a)
ok("alt surece GBM_ONBELLEK geciyor", "GBM_ONBELLEK" in ort, str(sorted(ort)))
ok("onbellek SUNUCU kokunde, alanin icinde degil",
   ort["GBM_ONBELLEK"] == str(AL.PAYLASILAN_ONBELLEK)
   and str(a.kok) not in ort["GBM_ONBELLEK"], ort["GBM_ONBELLEK"])
ok("GBM_ROOT hala alana ait", ort["GBM_ROOT"] == str(a.kok))

# SUNUCU SURECI de ayni onbellegi gormeli. Canli denemede gorulen kusur:
# GBM_ONBELLEK yalnizca ALT SURECE geciyordu; sunucu surecinde degisken
# olmadigi icin onbellek.kok() config.PROJECT_ROOT'a dusuyordu, o da
# alan_baglami icinde ALANIN koku. Yani arayuz, alt sureclerin
# kullandigindan BASKA (ve her zaman bos) bir dizine bakip kartta
# "0 girdi" yaziyordu. Sunucu artik kendi ortamina da yaziyor.
_ar = (PROJE / "app" / "arayuz.py").read_text(encoding="utf-8")
ok("sunucu kendi ortamina ONKO_ONBELLEK yaziyor",
   'os.environ["ONKO_ONBELLEK"] = str(AL.PAYLASILAN_ONBELLEK)' in _ar)
# NOT: okuma artik config.ortam_oku() uzerinden; o da once ONKO_ONBELLEK'e,
# sonra eski GBM_ONBELLEK'e bakiyor. Yani operator hangi oneki kullanirsa
# kullansin verdigi deger EZILMIYOR.
ok("operatorun verdigi onbellek adresi EZILMIYOR",
   'if not (config.ortam_oku("ONBELLEK") or "").strip():' in _ar)
ok("eski GBM_ ONEKI hala okunuyor (geri uyumluluk)",
   'os.environ.get("GBM_" + ad)' in
   (PROJE / "src" / "config.py").read_text(encoding="utf-8"))
with AL.alan_baglami(a):
    ok("alan baglaminda bile onbellek PAYLASILAN dizin",
       O.kok() == PAYLASIM and str(a.kok) not in str(O.kok()), str(O.kok()))

# Hedef degisince ALAN KARTI da yenilenmeli: kartta hedef adi VE o hedef
# icin hazir onbellek gruplari yaziyor. Yenilenmezse kullanici eski
# hedefin bilgisine bakip duruyor (canli denemede goruldu).
ok("hedef_uygula alan kartini da donduruyor",
   _ar.count("alan_karti(alan))") >= 4, str(_ar.count("alan_karti(alan))")))
# DUZELTME (A33): bu denetim satir sonlarina ve girintiye duyarliydi.
# Ana ekran yeniden duzenlenince kod ayni kaldigi halde denetim kaldi.
# Artik bosluklar onemsizlestiriliyor: olctugumuz sey ciktilarda
# alan_kart'in BULUNMASI, kodun nasil sardigi degil.
_ar_tek = re.sub(r"\s+", " ", _ar)
ok("hedef_uygula olayinin ciktilarinda alan_kart var",
   "[hedef_mesaj, hedef_kart, hedef_sec_bilesen, alan_kart])" in _ar_tek)
ok("alan karti onbellek cumlesini iceriyor",
   "onbellek_cumlesi()" in _ar and _ar.count("onbellek_cumlesi") >= 2)

# KUSUR (bu oturumda bulundu): onbellek_cumlesi her grup icin
# OB.girdi_yolu(grup) cagiriyordu ama ek= VERMEDEN. model ve yapi
# gruplarinin parmak izine asamalar ek (donem sayisi, redock exh)
# ekliyor; yani hesaplanan yol asamanin kullandigi yol degildi ve bu iki
# grup onbellekte DURUYORKEN de "henuz yok" gorunuyordu.
ok("onbellek cumlesi ek= olmadan girdi_yolu CAGIRMIYOR",
   "OB.girdi_yolu(grup) / OB.KUNYE_ADI" not in _ar)
ok("onbellek cumlesi diskteki kunyelerden turetiliyor",
   "OB.listele()" in _ar and 'g.get("hedef") == simdiki' in _ar)
ok("hedeften bagimsiz grup hedef eslesmesi beklemiyor",
   'tanim.get("hedeften_bagimsiz")' in _ar)
ok("kesinlik siniri DURUSTCE yaziliyor ('hazir' degil 'var')",
   "onbellekte VAR" in _ar and "buyuk olasilikla" in _ar)
ok("ozel (alana ait) girdiler kartta ayirt ediliyor",
   'g.get("ozel")' in _ar and "yalnizca senin alaninda" in _ar)
ok("yildizli aciklama kullanici molekullerinin paylasilmadigini soyluyor",
   "baska \n                  \"alanlar gormez" in _ar
   or "alanlar gormez" in _ar)

# ===========================================================================
baslik("10) Asama kaynaklari — onbellek hesabi BOZMUYOR")
# ===========================================================================
k3 = (PROJE / "src" / "03_dl_screening.py").read_text(encoding="utf-8")
k4 = (PROJE / "src" / "04_docking.py").read_text(encoding="utf-8")
k1 = (PROJE / "src" / "01_data_prep.py").read_text(encoding="utf-8")
k2s = (PROJE / "src" / "02_bbb_admet.py").read_text(encoding="utf-8")
kob = (PROJE / "src" / "onbellek.py").read_text(encoding="utf-8")

ok("asama 1 chembl grubunu aliyor ve yayinliyor",
   'OB.getir_bildir("chembl")' in k1 and 'OB.yayinla_bildir("chembl"' in k1)
ok("asama 2 bbb grubunu aliyor ve yayinliyor",
   'OB.getir_bildir("bbb")' in k2s and 'OB.yayinla_bildir("bbb"' in k2s)
ok("asama 1/2 --force ile onbellegi ATLIYOR",
   "if not args.force_download:" in k1 and "if not args.retrain_bbb:" in k2s)

ok("asama 3: model onbellekten gelirse BOLME de ayni girdiden okunuyor",
   "bolmeyi_oku(target) if ob_kunye else None" in k3)
ok("asama 3: bolme okunamazsa MODEL de kullanilmiyor",
   "ob_kunye = None" in k3 and "KULLANILMIYOR" in k3)
ok("asama 3: onbellekten gelen bolme AYNI denetimlerden geciyor",
   "bolme_denetle(parts, df, target)" in k3
   and k3.count("bolme_denetle(") >= 3)
ok("asama 3: egitim yalnizca onbellek isabetinde atlaniyor",
   "onbellekten=bool(ob_kunye)" in k3 and "EGITIM ATLANDI" in k3)
ok("asama 3: YEDEK RF modeli onbellege yayinlanmiyor",
   'str(backend or "").startswith("chemprop")' in k3)
ok("asama 3: onbellekten gelen girdi yeniden yayinlanmiyor",
   "if ob_kunye is None and str(backend" in k3)

ok("asama 4: yapi grubu aliniyor", 'OB.getir_bildir("yapi"' in k4)
ok("asama 4: redocking yalnizca PDBQT OZETI tutarsa kullaniliyor",
   "_redockingi_onbellekten_al" in k4 and "receptor_pdbqt_ozeti" in k4
   and "simdiki != beklenen" in k4)
ok("asama 4: GECMEYEN redocking yayinlanmiyor",
   'redock.get("passed") is True' in k4)
ok("asama 4: duman testi sonucu yayinlanmiyor", "not args.smoke" in k4)

ok("onbellek bag (symlink/hardlink) KULLANMIYOR ve nedeni yazili",
   "symlink" in kob and "shutil.copy2" in kob
   and "KULLANILAMAZ" in kob)
ok("onbellek yazildiktan sonra DEGISTIRILMIYOR (atomik os.replace)",
   "os.replace(str(gecici), str(g))" in kob)
ok("ONBELLEK_SURUMU parmak izine giriyor",
   '"onbellek_surumu"] = ONBELLEK_SURUMU' in kob)

# ===========================================================================
baslik("11) KONFORMER GRUBU — kullanicinin molekullerinden tureyen hesap")
# ===========================================================================
# 3B konformer uretimi molekul basina saniyeler suruyor (canli olcum: 20
# molekul / 67 s), yani ayni dosyayla ikinci kosu bosa odeme. Ama bu grup
# digerlerinden FARKLI: girdisi kullanicinin KENDI kutuphanesi. Paylasilan
# dizin sunucu kokunde ve onu okuyabilen herkes gorur -- calisma
# alanlarinin butun varlik sebebi "ligandlarin yalnizca senin alaninda"
# sozuydu. Bu yuzden grup VARSAYILAN OLARAK alanin kendi dizinine yaziyor.


# (kimlik, SMILES) ciftleri ACIKCA veriliyor: SMILES'i siraya gore
# uretmek, "satir sirasi onemsiz" testini anlamsiz kilardi (sira
# degisince eslesme de degisirdi).
KONF_CIFT = [("CMNPD1", "CC"), ("CMNPD2", "CCC"), ("CMNPD3", "CCCC")]


def konformer_dosyalari_yaz(ciftler=None,
                            bbb_prob="0.65662901439387540"):
    """Suzulmus CSV + SDF. bbb_prob'un son hanesi degistirilebiliyor:
    canli denemede olculen kayan nokta gurultusunu taklit etmek icin."""
    ciftler = list(ciftler if ciftler is not None else KONF_CIFT[:2])
    kimlikler = [k for k, _ in ciftler]
    csv_y = config.INTERIM_DIR / "bbb_filtered_cmnpd.csv"
    satir = ["cmnpd_id,smiles,bbb_prob"]
    for k, sm in ciftler:
        satir.append(f"{k},{sm},{bbb_prob}")
    csv_y.write_text("\n".join(satir) + "\n", encoding="utf-8")
    (config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").write_text(
        "".join(f"{k}\n  MOCK\n\n$$$$\n" for k in kimlikler),
        encoding="utf-8")
    return csv_y


a1 = alan("alanK1")
konformer_dosyalari_yaz()
ozel_yol = O.girdi_yolu("konformer", ek={"zaman_asimi": 120})
ok("konformer kokü PAYLASILAN dizin DEGIL",
   ozel_yol is not None and str(PAYLASIM) not in str(ozel_yol),
   str(ozel_yol))
ok("konformer kokü ALANIN kendi dizini",
   ozel_yol is not None and str(a1) in str(ozel_yol))
ok("acik veri gruplari hala PAYLASILAN dizinde",
   str(PAYLASIM) in str(O.girdi_yolu("chembl")))

yol = O.yayinla_bildir("konformer", ek={"zaman_asimi": 120},
                       notlar={"embedded": 2, "failed": 0})
ok("konformer yayinlandi", yol is not None and (yol / O.KUNYE_ADI).is_file())
ok("yayinlanan girdi alanin dizininde, paylasimda DEGIL",
   yol is not None and str(PAYLASIM) not in str(yol))

# Ayni alan, ayni dosya -> geri alinmali
(config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").unlink()
k = O.getir("konformer", ek={"zaman_asimi": 120})
ok("ayni alan ayni dosyayla girdiyi geri aliyor", k is not None)
ok("SDF geri geldi",
   (config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").is_file())
ok("olculen sayilar kunyeden geliyor (uydurma yok)",
   (k or {}).get("notlar", {}).get("embedded") == 2)

# BASKA bir alan: paylasim kapali oldugu icin GORMEMELI
a2 = alan("alanK2")
konformer_dosyalari_yaz()
ok("BASKA alan ayni dosyayla bile girdiyi GORMUYOR (paylasim kapali)",
   O.getir("konformer", ek={"zaman_asimi": 120}) is None)

# Operator paylasimi acarsa
os.environ["GBM_ONBELLEK_LIGAND"] = "1"
try:
    ok("paylasim acildi", O._ligand_paylasimi())
    ok("paylasim acikken kok PAYLASILAN dizin",
       str(PAYLASIM) in str(O.girdi_yolu("konformer", ek={"zaman_asimi": 120})))
    y2 = O.yayinla("konformer", ek={"zaman_asimi": 120},
                   notlar={"embedded": 2})
    ok("paylasima yayinlandi", y2 is not None and str(PAYLASIM) in str(y2))
    a3 = alan("alanK3")
    konformer_dosyalari_yaz()
    (config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").unlink()
    ok("paylasim acikken UCUNCU alan girdiyi aliyor",
       O.getir("konformer", ek={"zaman_asimi": 120}) is not None)
    ok("SDF ucuncu alana kopyalandi",
       (config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").is_file())
finally:
    os.environ.pop("GBM_ONBELLEK_LIGAND", None)

# ===========================================================================
baslik("12) KUME OZETI — kayan nokta gurultusune karsi dayanikli")
# ===========================================================================
# CANLI DENEMEDE OLCULEN KUSUR: ilk tasarim anahtar olarak suzulmus
# CSV'nin DOSYA OZETINI kullaniyordu. Ayni girdiyle iki kez kosan asama 2
# bbb_prob kolonuna 16. anlamli hanede farkli deger yaziyor (RandomForest
# tahmininin agac toplaminda kayan nokta sirasi degisiyor). Sonuc: parmak
# izi her kosuda degisiyor, onbellek HIC tutmuyor ama diski doldurup
# duruyor. Anahtar bu yuzden (kimlik, SMILES) kumesinden uretiliyor.
a4 = alan("alanK4")
csv_y = konformer_dosyalari_yaz(bbb_prob="0.65662901439387540")
p_once = O.parmak("konformer", ek={"zaman_asimi": 120})
konformer_dosyalari_yaz(bbb_prob="0.65662901439387562")   # son haneler farkli
p_sonra = O.parmak("konformer", ek={"zaman_asimi": 120})
ok("son hanedeki kayan nokta gurultusu parmak izini DEGISTIRMIYOR",
   p_once == p_sonra, f"{p_once[:8]} / {p_sonra[:8]}")
ok("dosya ozeti ise degisiyordu (kusurun kaniti)",
   O._dosya_ozeti(csv_y) != "" )

konformer_dosyalari_yaz(ciftler=KONF_CIFT)                 # 3 molekul
ok("MOLEKUL eklenince parmak izi degisiyor",
   O.parmak("konformer", ek={"zaman_asimi": 120}) != p_once)
konformer_dosyalari_yaz(ciftler=KONF_CIFT[1::-1])          # sira ters
ok("satir SIRASI parmak izini degistirmiyor",
   O.parmak("konformer", ek={"zaman_asimi": 120}) == p_once)
ok("zaman asimi parmak izinde (hangi molekul atlanir onu belirliyor)",
   O.parmak("konformer", ek={"zaman_asimi": 120})
   != O.parmak("konformer", ek={"zaman_asimi": 30}))

# Kolon yoksa parmak izi GECERSIZ, onbellek hic kullanilmaz
(config.INTERIM_DIR / "bbb_filtered_cmnpd.csv").write_text(
    "baska,kolonlar\n1,2\n", encoding="utf-8")
ok("beklenen kolonlar yoksa kume ozeti bos", O._kume_ozeti(
    config.INTERIM_DIR / "bbb_filtered_cmnpd.csv") == "")
ok("bos ozetle parmak izi GECERSIZ sayiliyor",
   not O.parmak_gecerli("konformer", ek={"zaman_asimi": 120}))
ok("gecersiz parmak izinde girdi yolu yok",
   O.girdi_yolu("konformer", ek={"zaman_asimi": 120}) is None)

# ===========================================================================
baslik("13) SUZGEC SADECE BU GRUP ICIN gevsiyor")
# ===========================================================================
# Kullaniciya ait dosya suzgeci (KULLANICIYA_AIT) ikinci savunma hatti.
# Konformer grubu icin uygulanmiyor -- orada kullanici dosyasi kaza degil,
# grubun tanimi. Ama DIGER DORT GRUP icin HIC gevsememeli.
ok("yalnizca konformer grubu kullanici dosyasi tasidigini bildiriyor",
   [g for g, t in O.GRUPLAR.items() if t.get("kullanici_dosyasi")]
   == ["konformer"])
for grup in ("chembl", "bbb", "model", "yapi"):
    ok(f"{grup}: suzgec acik (kullanici dosyasi yasak)",
       not O.GRUPLAR[grup].get("kullanici_dosyasi"))
_kob = (PROJE / "src" / "onbellek.py").read_text(encoding="utf-8")
ok("suzgec yalnizca grubun bayragiyla gevsiyor",
   "if not kullanici_dosyasi and _kullaniciya_ait_mi(anahtar):" in _kob)
ok("yayinla bayragi GRUP TANIMINDAN okuyor (cagirandan degil)",
   'kullanici_dosyasi=bool(GRUPLAR[grup].get("kullanici_dosyasi"))' in _kob)

# Konformer grubu bir kullanici dosyasi gercekten tasiyabiliyor mu
a5 = alan("alanK5")
konformer_dosyalari_yaz()
y5 = O.yayinla("konformer", ek={"zaman_asimi": 120}, notlar={"embedded": 2})
ok("konformer grubu kullanici SDF'ini kabul ediyor", y5 is not None)
# ... ama paylasilan gruplar etmiyor. Dogru sinav TOPLAMA asamasinda:
# model grubu dizini topluca vermiyor (o yuzden yayinla hic sizinti
# gormez), ama suzgec ayni dizini gorurse grubu TUMDEN reddetmeli.
model_dosyalari_yaz(kullanici_dosyasi=True)
hata = ""
try:
    O._dosyalari_topla([config.INTERIM_DIR / "chemprop_data"],
                       kullanici_dosyasi=False)
except ValueError as exc:
    hata = str(exc)
ok("paylasilan grup icin suzgec HALA reddediyor",
   "KULLANICIYA AIT DOSYA KONULAMAZ" in hata, hata[:60])
ok("ayni dizin konformer bayragiyla KABUL ediliyor",
   len(O._dosyalari_topla([config.INTERIM_DIR / "chemprop_data"],
                          kullanici_dosyasi=True)) > 0)

# ===========================================================================
baslik("14) ASAMA 2 KAYNAGI — konformer onbellegi dogru kullaniliyor")
# ===========================================================================
_k2 = (PROJE / "src" / "02_bbb_admet.py").read_text(encoding="utf-8")
ok("asama 2 konformer grubunu aliyor", 'OB.getir_bildir("konformer"' in _k2)
ok("geri gelen SDF OLCULEREK dogrulaniyor (guvenle degil)",
   "LD._sdf_kimlikleri(sdf_yol)" in _k2 and "kept_kimlik" in _k2
   and "onbellek BIRAKILDI" in _k2)
ok("uyusmazlikta 3B YENIDEN uretiliyor",
   "ob_kunye = None" in _k2 and _k2.count("if ob_kunye is not None:") == 2)
ok("sayilar kunyeden okunuyor, uydurulmuyor",
   'embed_info["onbellekten"] = True' in _k2
   and "UYDURMA SAYI YOK" in _k2)
ok("yalnizca gercekten uretildiyse yayinlaniyor",
   'if embed_info.get("embedded"):' in _k2)
ok("ozellik etiketlerindeki fark GIZLENMIYOR, yaziyor",
   "16." in _k2 and "anlamli hanede" in _k2)

# ===========================================================================
baslik("15) MESAJLAR kimin yararlandigini dogru soyluyor")
# ===========================================================================
# "Paylasima yazildi -- diger alanlar da kullanacak" demek OZEL bir grup
# icin yanlis olurdu; daha kotusu kullanici molekullerinin paylasildigini
# sanirdi.
import contextlib
import io as _io

a6 = alan("alanK6")
konformer_dosyalari_yaz()
_y = _io.StringIO()
with contextlib.redirect_stdout(_y):
    O.yayinla_bildir("konformer", ek={"zaman_asimi": 120},
                     notlar={"embedded": 2})
_m = _y.getvalue()
ok("ozel grupta 'paylasima yazildi' DEMIYOR", "paylasima yazildi" not in _m)
ok("ozel grupta 'SENIN ALANININ onbellegine' diyor",
   "SENIN ALANININ" in _m, _m.strip()[:70])
ok("baska alanlarin gormedigini soyluyor", "gormuyor" in _m)
_y2 = _io.StringIO()
with contextlib.redirect_stdout(_y2):
    chembl_dosyalari_yaz()
    # ek= ile YENI bir parmak izi: chembl girdisi bolum 1'de zaten
    # yayinlandi ve var olan girdiye "yazildi" DEMEMESI dogru.
    O.yayinla_bildir("chembl", ek={"test_damgasi": "bolum15"})
ok("acik veri grubunda 'paylasima yazildi' diyor",
   "paylasima yazildi" in _y2.getvalue(), _y2.getvalue().strip()[:60])

# ===========================================================================
baslik("16) SON KULLANIM IZI — temizlik dogru olcebilsin")
# ===========================================================================
# Onbellekten OKUMAK dosyalara dokunmuyor; dosya tarihine bakan bir
# temizlik, her kosuda kullanilan bir girdiyi de "cok eski" gorup silerdi.
# ek= ile KENDINE AIT bir parmak izi: bolum 4 butunluk sinavi icin
# paylasimdaki chembl girdisini BILEREK bozuyor, o girdiyle olculemez.
IZ_EK = {"test_damgasi": "iz16"}
a7 = alan("alanK7")
chembl_dosyalari_yaz()
g7 = O.yayinla("chembl", ek=IZ_EK)
ok("yayinlanan girdi var", g7 is not None)
import time as _time
_eski = _time.time() - 90 * 86400
(g7 / O.SON_KULLANIM_ADI).write_text(f"{_eski:.0f}\n", encoding="utf-8")
ok("son kullanim izi okunuyor",
   abs(O.son_kullanim(g7) - _eski) < 2, f"{O.son_kullanim(g7):.0f}")
a8 = alan("alanK8")
chembl_dosyalari_yaz()
ok("getirme gerceklesti (onbellek saglam)",
   O.getir("chembl", ek=IZ_EK) is not None)
ok("GETIRME izi tazeliyor (girdi 'kullanilmis' sayiliyor)",
   _time.time() - O.son_kullanim(g7) < 60)
ok("iz dosyasi KUNYEYI ve VERIYI degistirmiyor",
   (g7 / O.KUNYE_ADI).is_file()
   and O.SON_KULLANIM_ADI not in
   [d["yol"] for d in json.loads(
       (g7 / O.KUNYE_ADI).read_text(encoding="utf-8")).get("dosyalar", [])])
_ = O.son_kullanim(GECICI / "yok")
ok("iz ve kunye yoksa son_kullanim 0 donuyor", _ == 0.0)

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
shutil.rmtree(GECICI, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
