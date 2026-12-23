#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HEDEFE BAĞLI ÖNBELLEK — çalışma alanları arasında paylaşılan hesaplar.

NEDEN. Arayüz çok kullanıcılı olunca her çalışma alanı kendi kökünü aldı
(bkz. app/alanlar.py). Bu doğru ama bir bedeli vardı: aynı hedefle çalışan
dört kişi, SADECE hedefe bağlı olan ve kullanıcının bileşiklerinden
BAĞIMSIZ olan işi dört kez yapıyordu:

  * ChEMBL'den aktivite indirme   (EGFR icin olculen ~6.5 dk)
  * B3DB indirme + BBB RF egitimi (hedeften TAMAMEN bagimsiz)
  * chemprop D-MPNN egitimi       (asamanin en pahali adimi)
  * PDB indirme + redocking dogrulamasi

Bu modül o işleri bir kez yapıp paylaşıyor.

KULLANICIYA AİT OLAN HİÇBİR ŞEY BURAYA GİRMEZ. Bileşik kütüphanesinden
türeyen her dosya (cmnpd_*, bbb_filtered_*, dl_selected_candidates,
docking sonuçları) çalışma alanında kalır. Önbellekte yalnızca "hedef ne
olursa olsun aynı çıkacak" dosyalar bulunur.

TASARIMIN ÇEKİRDEĞİ — ÖNBELLEK HİÇ DEĞİŞTİRİLMEZ.
Bir dizin olarak BİR KEZ, atomik biçimde yayınlanır (geçici dizine yazılır,
sonra os.replace ile yerine konur) ve bir daha asla yazılmaz. Geri alma
KOPYALAMA ile yapılır.

  DİKKAT — sembolik bağ (symlink) ya da sabit bağ (hardlink) BU İŞTE
  KULLANILAMAZ. Aşamalar bu dosyaların üzerine yazıyor: 03 modeli her
  koşuda `shutil.rmtree(MODEL_DIR)` ile siliyor, 04 receptor.pdbqt'yi
  yeniden üretiyor. Bağlanmış bir dosyanın üzerine yazmak önbelleği ve
  ONU KULLANAN HER ALANI bozardı. Disk ödüyoruz, CPU kazanıyoruz.

HATADA SESSİZ DEĞİL, AMA HESABI DA BOZMAZ. Parmak izi tutmazsa, bir dosya
eksikse, özet eşleşmezse ya da okuma hata verirse önbellek YOK sayılır ve
aşama hesabı normal yolla yapar. Kısmi kullanım hiç yok: bir girdinin TÜM
dosyaları doğrulanmadan hiçbiri kopyalanmaz.

PARMAK İZİ. Her grubun kendi parmak izi var ve içinde yalnızca SONUCU
DEĞİŞTİREN şeyler bulunur (hedef kimliği, eğitim verisinin içerik özeti,
bölme tohumu, dönem sayısı, kütüphane sürümleri). Üretim kodu değişince
`ONBELLEK_SURUMU` ELLE artırılır: eski girdiler o an geçersizleşir.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import config

# Üretim kodu (indirme filtreleri, eğitim kurgusu, hazırlık adımları)
# değişince BUNU ARTIR. Parmak izine giriyor, yani eski girdiler o anda
# geçersizleşir ve hesap yeniden yapılır.
ONBELLEK_SURUMU = 1

KUNYE_ADI = "kunye.json"
SON_KULLANIM_ADI = "son_kullanim"
VERI_ADI = "veri"
OZET_HANE = 16


# ---------------------------------------------------------------------------
# Yerleşim
# ---------------------------------------------------------------------------
def _ortam() -> str:
    return (config.ortam_oku("ONBELLEK") or "").strip()


def etkin() -> bool:
    """Önbellek açık mı. GBM_ONBELLEK=0 (ya da kapali/hayir) kapatır."""
    return _ortam().lower() not in ("0", "kapali", "kapalı", "hayir", "hayır")


def _ligand_paylasimi() -> bool:
    """Kullanıcının KENDİ molekülleriyle yapılan hesap paylaşılsın mı.

    VARSAYILAN HAYIR, ve bu bilinçli. Paylaşılan önbellek dizini sunucu
    kökünde duruyor: oraya giren her şeyi o diski okuyabilen HERKES
    görür. ChEMBL/B3DB/PDB için sorun yok (hepsi zaten açık veri), ama
    kullanıcının yüklediği kütüphaneden türeyen bir SDF için var --
    çalışma alanlarının bütün varlık sebebi "ligandların yalnızca senin
    alanında" sözü. Bu yüzden ligand türevi hesaplar VARSAYILAN OLARAK
    ALANIN KENDİ önbelleğine yazılır: aynı kullanıcı aynı dosyayla
    yeniden koştuğunda bedava, ama kimse kimsenin molekülünü görmüyor.

    Operatör, yalnızca açık kütüphanelerle çalışılan bir kurulumda
    GBM_ONBELLEK_LIGAND=1 ile paylaşımı AÇIKÇA açabilir. O zaman aynı
    dosyayı yükleyen iki araştırmacı 3B üretimini bir kez öder.
    """
    v = (config.ortam_oku("ONBELLEK_LIGAND") or "").strip().lower()
    return v in ("1", "acik", "açık", "evet", "paylas", "paylaş")


def grup_kok(grup: str) -> Optional[Path]:
    """Bu GRUBUN önbellek kökü.

    Gruplar iki sınıf: açık veriden türeyenler paylaşılan köke, kullanıcı
    dosyasından türeyenler (bkz. _ligand_paylasimi) alanın kendi köküne.
    """
    k = kok()
    if k is None:
        return None
    if GRUPLAR.get(grup, {}).get("kullanici_dosyasi") and not _ligand_paylasimi():
        # ALANIN KENDI onbellegi: config.PROJECT_ROOT alan baglaminda
        # alanin kokudur, yani bu dizin alanla birlikte gelir ve gider.
        return Path(config.PROJECT_ROOT) / "onbellek-ozel"
    return k


def kok() -> Optional[Path]:
    """Paylaşılan önbellek dizini; kapalıysa None.

    GBM_ONBELLEK bir yol verirse orası kullanılır (arayüz, bin/ gibi bunu
    sunucu kökünden veriyor ki her alan için yeniden inmesin). Verilmezse
    PROJECT_ROOT/onbellek — tek kullanıcılı komut satırı kullanımında
    davranış bugünküyle aynı kalsın diye proje köküne düşüyor.
    """
    if not etkin():
        return None
    ham = _ortam()
    if ham and ham.lower() not in ("1", "acik", "açık", "evet"):
        return Path(ham).expanduser()
    return Path(config.PROJECT_ROOT) / "onbellek"


# ---------------------------------------------------------------------------
# Özetler
# ---------------------------------------------------------------------------
def _dosya_ozeti(yol: Path) -> str:
    """SHA-256. Dosya yoksa/okunmazsa bos metin -- cagiran karar verir."""
    try:
        h = hashlib.sha256()
        with open(yol, "rb") as f:
            for parca in iter(lambda: f.read(1 << 20), b""):
                h.update(parca)
        return h.hexdigest()
    except OSError:
        return ""


def _surum(modul: str) -> str:
    """Kurulu paket sürümü; bulunamazsa "?". Parmak izine giriyor: farklı
    sürüm farklı model üretir, o yüzden önbellek paylaşılmamalı."""
    try:
        from importlib import metadata
        return str(metadata.version(modul))
    except Exception:  # noqa: BLE001
        return "?"


# ---------------------------------------------------------------------------
# Gruplar — yollar GEÇ bağlanıyor (config.kok_sec kökü değiştirebilir)
# ---------------------------------------------------------------------------
def _yollar_chembl() -> List[Path]:
    return [config.INTERIM_DIR
            / f"chembl_{config.TARGET_CHEMBL_ID}_activities_raw.csv",
            config.egitim_seti_yolu()]


def _parmak_chembl() -> Dict[str, Any]:
    # Yalnızca içeriği belirleyen şey: hangi hedefin aktiviteleri. Sayfa
    # boyutu (CHEMBL_PAGE_SIZE) BİLEREK yok -- o sadece indirme hızını
    # etkiliyor, girmesi gereksiz ıskalama üretirdi.
    return {"chembl_id": config.TARGET_CHEMBL_ID}


def _yollar_bbb() -> List[Path]:
    return [config.INTERIM_DIR / "bbb_training_set.csv",
            config.INTERIM_DIR / "bbb_source.json",
            config.MODELS_DIR / "bbb_rf.joblib",
            config.MODELS_DIR / "bbb_model_card.json"]


def _parmak_bbb() -> Dict[str, Any]:
    # HEDEF YOK: BBB modeli kan-beyin bariyerini öğreniyor, proteini değil.
    # Bu yüzden EGFR için eğitilen model VEGFR2 alanında da geçerli ve
    # girdi farklı hedefler arasında da paylaşılıyor.
    # kart_surumu PARMAK IZINDE (A44): kart metni/alanlari degisince
    # paylasilan onbellekteki ESKI kart da gecersiz olmali. Sayi elle
    # yazilmiyor, config'ten geliyor -- iki yerde ayri dursaydi biri
    # artirilip oteki unutulurdu (A48'in dersi).
    return {"kaynaklar": list(config.B3DB_URLS),
            "kart_surumu": int(config.BBB_KART_SURUMU),
            "sklearn": _surum("scikit-learn"),
            "rdkit": _surum("rdkit")}


def _yollar_admet_etiket() -> List[Path]:
    """Paylasilan onbellege girecek dosyalar: HER uc nokta icin dort tane.

    BU LISTE ELLE YAZILIYORDU ve yalnizca pgp ile herg'i sayiyordu. Bes
    CYP450 eklendiginde (23 Aralik 2026) sonuc sessiz ve pahali oldu: yeni
    modeller onbellege hic KONULMADI, dolayisiyla her hedef alaninda
    BASTAN egitildiler. Olculen bedel: asama 2 hedef basina ~16 dakika,
    bes hedef icin ~80 dakika -- hepsi ayni bes modeli tekrar tekrar
    egitmek icin. Hicbir hata mesaji cikmadi, cunku eksik onbellek bir
    hata degil, yalnizca yavaslik olarak gorunuyor.

    Artik liste HEDEFLER'den ureriliyor: yeni bir uc nokta eklemek icin
    burada yapilacak is YOK.
    """
    import admet_modelleri as AM

    yollar: List[Path] = []
    for ad in sorted(AM.HEDEFLER):
        yollar += [config.INTERIM_DIR / f"{ad}_training_set.csv",
                   config.INTERIM_DIR / f"{ad}_source.json",
                   config.MODELS_DIR / f"{ad}_rf.joblib",
                   config.MODELS_DIR / f"{ad}_model_card.json"]
    return yollar


def _parmak_admet_etiket() -> Dict[str, Any]:
    # HEDEF YOK: P-gp ve hERG modelleri molekülün kendi özelliğini öğreniyor,
    # taranan proteini değil. BBB modelinde olduğu gibi, EGFR alanında
    # eğitilen model VEGFR2 alanında da geçerli ve hedefler ARASINDA
    # paylaşılıyor. Eşik parmak izine giriyor: eşik değişirse etiketlerin
    # anlamı değişir, o yüzden eski önbellek kullanılmamalı.
    # KAYNAK PARMAK IZE GIRER: bir uc noktanin ChEMBL hedefi ya da veri
    # kumesi adresi degisirse etiketlerin anlami degisir, o yuzden eski
    # onbellek kullanilmamali. Her uc nokta kendi kaynagini bildiriyor --
    # ChEMBL olanlar hedef kimligini, derleme olanlar (DILI, Ames) indirme
    # adresini. Burada "chembl" alanini herkeste varmis gibi okumak,
    # derleme uc noktalari eklenince COKERDI.
    import admet_modelleri as AM

    def _kaynak(a: str) -> Any:
        h = AM.HEDEFLER[a]
        if AM.kaynak_turu(a) == AM.KAYNAK_VERI_KUMESI:
            return list(h["veri_url"])
        return h["chembl"]

    return {"hedefler": {a: _kaynak(a) for a in sorted(AM.HEDEFLER)},
            # MODEL KARTININ BICIMI degisince BUNU ARTIR. Genel
            # ONBELLEK_SURUMU'nu artirmak da ise yarardi ama o BUTUN
            # girdileri dusurur (konformerler, BBB, yerlestirme hazirligi) --
            # kart bicimi degistigi icin saatlerce 3B konformer yeniden
            # uretmek gereksiz. Bu alan yalnizca ADMET etiket girdisini
            # dusuruyor.
            #   2 = ROC-AUC %95 guven araligi eklendi (23 Aralik 2026).
            #       Artirmasaydim yedi eski kart araliksiz kalirdi ve okuyan
            #       araligi olan 0,914 ile araligi olmayan 0,885'i ayni
            #       guvenilirlikte sanirdi -- tam da araligin onlemek icin
            #       eklendigi sey.
            #   3 = kart METINLERI Turkcelestirildi (A48, 23 Aralik 2026).
            #       Kart, "soru" / "esik_notu" / "etiket_anlami" alanlarini
            #       EGITIM ANINDA yaziyor ve kart onbellekte duruyor. Metni
            #       kaynakta duzeltmek tek basina yetmedi: onbellekteki
            #       kartlar eski ASCII metni tasidigi icin sayfa yine
            #       "uyari yok" / "KAPSAM: olculen sey" diye yazardi.
            #       Artirmanin bedeli dokuz modelin yeniden egitilmesi
            #       (olculdu: ~8 dakika); karsiligi, sayfadaki metnin
            #       gercekten degismesi.
            # Sabit SAYI yazilmiyor: tek kaynak admet_modelleri.KART_SURUMU.
            # Iki yerde ayri ayri durursa biri artirilip oteki unutulur ve
            # "onbellek yenilendi ama kart eski" hali geri gelir (A48).
            "kart_surumu": AM.KART_SURUMU,
            "esik_um": AM.ESIK_UM,
            "sklearn": _surum("scikit-learn"),
            "rdkit": _surum("rdkit")}


def _yollar_model() -> List[Path]:
    # chemprop_data DIZINI OLARAK VERILMEZ. Icinde aynı zamanda
    # cmnpd_smiles_only.csv var: o KULLANICININ bilesik kutuphanesi.
    # Dizini topluca onbellege koymak, bir kullanicinin kutuphanesini
    # paylasima ve diger herkesin alanina kopyalamak olurdu. Bolme
    # dosyalari bu yuzden TEK TEK sayiliyor (asagidaki KULLANICIYA_AIT
    # suzgeci de ayni kazayi ikinci kez yakaliyor).
    veri = config.INTERIM_DIR / "chemprop_data"
    return [veri / "train.csv", veri / "val.csv", veri / "test.csv",
            veri / "test_smiles_only.csv",
            config.chemprop_model_dizini(),
            config.RESULTS_DIR / "chemprop_metrics.json",
            config.RESULTS_DIR / "chemprop_test_predictions.csv"]


def _parmak_model() -> Dict[str, Any]:
    # EĞİTİM VERİSİNİN İÇERİK ÖZETİ parmak izinin en önemli parçası: ChEMBL
    # dökümü değiştiyse (yeni sürüm, farklı filtre) eski model o veriye ait
    # DEĞİL. Özet boş gelirse (dosya yok) parmak izi tutmaz, hesap yapılır.
    return {"chembl_id": config.TARGET_CHEMBL_ID,
            "egitim_ozeti": _dosya_ozeti(config.egitim_seti_yolu()),
            "tohum": config.RANDOM_SEED,
            "bolme": f"{config.SPLIT_TYPE} {list(config.SPLIT_SIZES)}",
            "donem": config.CHEMPROP_EPOCHS,
            "yigin": config.CHEMPROP_BATCH_SIZE,
            "chemprop": _surum("chemprop"),
            "torch": _surum("torch")}


def _yollar_yapi() -> List[Path]:
    d = config.DOCKING_DIR
    yollar = [d / f"{config.PDB_ID}.pdb", d / "receptor_clean.pdb",
              d / "receptor_h.pdb", d / "receptor.pdbqt",
              d / "grid_box.json", config.hedef_cozum_yolu(),
              config.RESULTS_DIR / "redock_validation.json"]
    # Ko-kristal ligand dosyalarinin adi cozumlenen resname'e bagli.
    if d.is_dir():
        yollar += sorted(d.glob("ligand_*_crystal.pdb"))
        yollar += sorted(d.glob("ligand_*_crystal.sdf"))
        yollar += sorted(d.glob("*_ideal.sdf"))
    return yollar


def _parmak_yapi() -> Dict[str, Any]:
    h = config.HEDEF
    return {"pdb": config.PDB_ID,
            "ligand": (h.ligand_resname or "").upper(),
            "zincir": h.zincir or "",
            "kutu": [config.BOX_BUFFER, config.BOX_MIN_SIZE,
                     config.BOX_MAX_SIZE],
            "redock": [config.REDOCK_EXHAUSTIVENESS,
                       config.REDOCK_RMSD_CUTOFF]}


def _yollar_konformer() -> List[Path]:
    # Yalnizca SDF. Kaynak CSV (bbb_filtered_cmnpd.csv) onbellege
    # KONULMUYOR: o kullanicinin kutuphanesinin suzulmus hali ve parmak
    # izinin ta kendisi -- geri alirken zaten elimizde olmasi gerekiyor.
    return [config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf"]


def _kume_ozeti(csv_yolu: Path, id_kolon: str = "cmnpd_id",
                smiles_kolon: str = "smiles") -> str:
    """Bir CSV'deki (kimlik, SMILES) kumesinin ozeti.

    NEDEN DOSYA OZETI DEGIL: canli denemede olculdu -- ayni girdiyle iki
    kez kosan asama 2, bbb_prob gibi kolonlarda 16. anlamli hanede
    farkli deger yaziyor (RandomForest tahmininin agac toplaminda kayan
    nokta sirasi degisiyor). Dosya ozeti bu yuzden HER KOSUDA degisiyor,
    yani onbellek hic tutmuyor ama diski doldurup duruyordu. Konformer
    geometrisini belirleyen sey o gurultu degil, MOLEKUL KUMESI: hangi
    kimlik, hangi SMILES. Ozet bu yuzden yalnizca o iki kolondan
    uretiliyor ve siralamadan bagimsiz olsun diye siralanarak hashleniyor.
    """
    try:
        with open(csv_yolu, "r", encoding="utf-8", newline="") as f:
            okuyucu = csv.DictReader(f)
            if (okuyucu.fieldnames or []) and (
                    id_kolon not in okuyucu.fieldnames
                    or smiles_kolon not in okuyucu.fieldnames):
                return ""          # kolon yok -> parmak izi gecersiz
            satirlar = sorted(
                f"{(r.get(id_kolon) or '').strip()}\t"
                f"{(r.get(smiles_kolon) or '').strip()}"
                for r in okuyucu)
    except OSError:
        return ""
    if not satirlar:
        return ""
    h = hashlib.sha256()
    for satir in satirlar:
        h.update(satir.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def _parmak_konformer() -> Dict[str, Any]:
    """3B konformer uretiminin parmak izi.

    HEDEF YOK: konformer molekulun kendi geometrisi; hangi proteine
    bakildigiyla ilgisi yok. Suzulmus kume hedefe bagli olabilir (kapi
    modu hedefe gore degisir), ama onu dolayli tanimlamiyoruz: anahtar
    dogrudan MOLEKUL KUMESININ ozeti (bkz. _kume_ozeti). Esik, kapi
    modu, BBB modeli -- hepsinin etkisi hangi molekulun kumede olduguna
    yansiyor, o da ozete giriyor.

    Zaman asimi da parmak izinde (ek olarak geliyor): HANGI molekullerin
    atlandigini belirliyor, yani SDF'in icerigini degistiriyor.
    """
    return {"kume_ozeti": _kume_ozeti(
                config.INTERIM_DIR / "bbb_filtered_cmnpd.csv"),
            "rdkit": _surum("rdkit")}


GRUPLAR: Dict[str, Dict[str, Any]] = {
    "chembl": {"yollar": _yollar_chembl, "parmak": _parmak_chembl,
               "asama": 1, "aciklama": "ChEMBL aktivite verisi"},
    "bbb": {"yollar": _yollar_bbb, "parmak": _parmak_bbb,
            "asama": 2, "aciklama": "B3DB egitim seti + BBB RF modeli",
            "hedeften_bagimsiz": True},
    # "zorunlu": bos olmasi YASAK parmak izi alanlari. Egitim verisinin
    # ozeti bos demek "dosya yok" demektir; o halde parmak izi aslinda
    # HICBIR seyi tanimlamiyor ve iki ayri veriyle egitilmis model ayni
    # kutuya duserdi. Boyle bir durumda onbellek hic kullanilmaz.
    "admet_etiket": {"yollar": _yollar_admet_etiket,
                     "parmak": _parmak_admet_etiket, "asama": 2,
                     "aciklama": "ADMET etiket modelleri (A22 P-gp, A23 hERG, A2 CYP450 + DILI/Ames)",
                     "hedeften_bagimsiz": True},
    "model": {"yollar": _yollar_model, "parmak": _parmak_model,
              "asama": 3, "aciklama": "chemprop bolmesi + egitilmis model",
              "zorunlu": ("egitim_ozeti",)},
    "yapi": {"yollar": _yollar_yapi, "parmak": _parmak_yapi,
             "asama": 4, "aciklama": "PDB yapisi + hazirlanmis reseptor"},
    # "kullanici_dosyasi": bu grup KULLANICININ molekullerinden turuyor.
    # Iki sonucu var: (1) kok varsayilan olarak ALANIN kendi onbellegi,
    # paylasilan dizin degil (bkz. _ligand_paylasimi); (2) asagidaki
    # KULLANICIYA_AIT suzgeci bu grup icin uygulanmaz -- cunku burada
    # kullanici dosyasi kazara girmis bir sey degil, grubun ta kendisi.
    # Suzgec diger dort grup icin HIC gevsemiyor.
    "konformer": {"yollar": _yollar_konformer, "parmak": _parmak_konformer,
                  "asama": 2, "aciklama": "3B konformerler (ETKDGv3+MMFF94)",
                  "hedeften_bagimsiz": True, "kullanici_dosyasi": True,
                  "zorunlu": ("kume_ozeti",)},
}


# ---------------------------------------------------------------------------
# Parmak izi / girdi yolu
# ---------------------------------------------------------------------------
def parmak_alanlari(grup: str, ek: Optional[Dict[str, Any]] = None
                    ) -> Dict[str, Any]:
    if grup not in GRUPLAR:
        raise KeyError(f"bilinmeyen onbellek grubu: {grup}")
    alanlar = dict(GRUPLAR[grup]["parmak"]())
    alanlar["onbellek_surumu"] = ONBELLEK_SURUMU
    if ek:
        alanlar.update({str(k): v for k, v in ek.items()})
    return alanlar


def parmak(grup: str, ek: Optional[Dict[str, Any]] = None) -> str:
    metin = json.dumps(parmak_alanlari(grup, ek), sort_keys=True,
                       ensure_ascii=False, default=str)
    return hashlib.sha256(metin.encode("utf-8")).hexdigest()[:OZET_HANE]


def parmak_gecerli(grup: str, ek: Optional[Dict[str, Any]] = None
                   ) -> bool:
    """Parmak izi gercekten bir seyi tanimliyor mu.

    Grup "zorunlu" alan bildirmisse ve o alan bos gelmisse parmak izi
    AYIRT EDICI DEGIL: farkli verilerle uretilmis girdiler ayni kutuya
    duserdi. Bu durumda onbellek kullanilmaz.
    """
    zorunlu = GRUPLAR[grup].get("zorunlu") or ()
    if not zorunlu:
        return True
    alanlar = parmak_alanlari(grup, ek)
    return all(str(alanlar.get(ad, "")).strip() for ad in zorunlu)


def girdi_yolu(grup: str, ek: Optional[Dict[str, Any]] = None
               ) -> Optional[Path]:
    if grup not in GRUPLAR:
        raise KeyError(f"bilinmeyen onbellek grubu: {grup}")
    k = grup_kok(grup)
    if k is None or not parmak_gecerli(grup, ek):
        return None
    return k / grup / parmak(grup, ek)


# ---------------------------------------------------------------------------
# Dosya listesi
# ---------------------------------------------------------------------------
# KULLANICIYA AİT DOSYA SÜZGECİ — ikinci savunma hattı.
#
# Gruplardaki yollar elle seçiliyor, ama bir dizin eklemek ya da bir aşamanın
# yeni bir dosyayı var olan bir dizine yazmaya başlaması, kullanıcının
# bileşik kütüphanesini paylaşıma sokmaya yeter. Böyle bir kaza SESSİZ
# olurdu: önbellek çalışmaya devam eder, kimse fark etmez. Bu yüzden
# yayınlama bu desenlerden birine uyan dosya görürse grubu REDDEDİYOR
# (atlamıyor: eksik bir girdi sonradan "geçerli" diye geri alınırdı).
KULLANICIYA_AIT = ("cmnpd", "bbb_filtered", "dl_selected", "docking_results",
                   "docking_poses", "control_dl_score", "ligand_defteri",
                   "selected", "poses", "ligands")


def _kullaniciya_ait_mi(anahtar: str) -> bool:
    ad = anahtar.replace("\\", "/").lower()
    return any(desen in ad for desen in KULLANICIYA_AIT)


def _taban() -> Path:
    """Arşiv anahtarlarının göreli olduğu kök: hedefin çıktı klasörü."""
    return Path(config.HEDEF_KOK)


def _dosyalari_topla(yollar: List[Path],
                     kullanici_dosyasi: bool = False
                     ) -> List[Tuple[str, Path]]:
    """(goreli_anahtar, mutlak_yol) ciftleri. Dizinler duz listeye acilir.

    kullanici_dosyasi=True yalnizca kendisini "kullanici dosyasi tasir"
    diye bildiren gruplar icin gelir (bkz. GRUPLAR). O gruplarda suzgec
    uygulanmaz: kullanici dosyasi kaza degil, grubun tanimi. Diger
    gruplarda suzgec HIC gevsemez.
    """
    taban = _taban()
    cikti: List[Tuple[str, Path]] = []
    for y in yollar:
        try:
            if y.is_dir():
                adaylar = sorted(p for p in y.rglob("*") if p.is_file())
            elif y.is_file():
                adaylar = [y]
            else:
                continue
            for p in adaylar:
                try:
                    anahtar = p.relative_to(taban).as_posix()
                except ValueError:
                    # Hedef klasörünün DIŞINDA kalan bir yol önbelleğe
                    # girmez: başka bir alana geri alırken nereye
                    # yazacağımızı bilemezdik.
                    continue
                if not kullanici_dosyasi and _kullaniciya_ait_mi(anahtar):
                    raise ValueError(
                        f"ONBELLEGE KULLANICIYA AIT DOSYA KONULAMAZ: "
                        f"{anahtar}. Grup tanimi duzeltilmeli; bu dosya "
                        f"kullanicinin bilesik kutuphanesinden turiyor ve "
                        f"paylasima girerse diger alanlara kopyalanir.")
                cikti.append((anahtar, p))
        except OSError:
            continue
    return cikti


# ---------------------------------------------------------------------------
# Geri alma
# ---------------------------------------------------------------------------
def getir(grup: str, ek: Optional[Dict[str, Any]] = None
          ) -> Optional[Dict[str, Any]]:
    """Önbellekten dosyaları çalışma alanına KOPYALA. Döner: künye ya da None.

    Önce girdinin TÜM dosyaları doğrulanır, sonra kopyalama başlar: yarı
    kurtarılmış bir durumda aşama dosyayı geçerli sanıp yanlış hesap
    yapmasın.
    """
    g = girdi_yolu(grup, ek)
    if g is None or not (g / KUNYE_ADI).is_file():
        return None
    try:
        kunye = json.loads((g / KUNYE_ADI).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if int(kunye.get("onbellek_surumu", -1)) != ONBELLEK_SURUMU:
        return None

    kayitlar = kunye.get("dosyalar") or []
    if not kayitlar:
        return None

    # 1) Hepsini DOGRULA (tek dosya bile tutmazsa girdi yok sayilir).
    plan: List[Tuple[Path, Path]] = []
    taban = _taban()
    for kayit in kayitlar:
        anahtar = str(kayit.get("yol", ""))
        if not anahtar or anahtar.startswith(("/", "\\")) or ".." in anahtar:
            return None                      # bozuk ya da kacis denemesi
        kaynak = g / VERI_ADI / anahtar
        if not kaynak.is_file():
            return None
        if int(kayit.get("boyut", -1)) != kaynak.stat().st_size:
            return None
        if _dosya_ozeti(kaynak) != str(kayit.get("ozet", "")):
            return None
        plan.append((kaynak, taban / anahtar))

    # 2) Kopyala.
    try:
        for kaynak, hedef in plan:
            hedef.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(kaynak, hedef)
    except OSError:
        return None

    _kullanimi_isaretle(g)
    kunye["_girdi"] = str(g)
    kunye["_dosya_sayisi"] = len(plan)
    return kunye


def _kullanimi_isaretle(g: Path) -> None:
    """Girdinin SON KULLANIM zamanini isaretle.

    NEDEN AYRI DOSYA: onbellek girdisinin verisi ve kunyesi bir daha ASLA
    yazilmiyor (bkz. yayinla). Kullanim izi ayri bir dosyaya yaziliyor ki
    bu kural bozulmasin; dosya silinse de girdi gecerli kalir.

    NEDEN GEREKLI: temizlik (app/temizlik.py) eski girdileri siliyor.
    "Eski"yi dosya tarihine bakarak olcemezdik: onbellekten OKUMAK
    dosyalara dokunmuyor, yani her kosuda kullanilan bir girdi de yillik
    gorunurdu ve silinirdi. Yazma hatasi onemsiz: en kotusu girdi
    gereginden erken silinir ve bir kez yeniden hesaplanir.
    """
    try:
        (g / SON_KULLANIM_ADI).write_text(
            f"{time.time():.0f}\n", encoding="utf-8")
    except OSError:
        pass


def son_kullanim(g: Path) -> float:
    """Girdinin son kullanim zamani (epoch). Iz yoksa kunyenin tarihi."""
    try:
        return float((g / SON_KULLANIM_ADI).read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        pass
    try:
        return float((g / KUNYE_ADI).stat().st_mtime)
    except OSError:
        return 0.0


# ---------------------------------------------------------------------------
# Yayınlama
# ---------------------------------------------------------------------------
def yayinla(grup: str, ek: Optional[Dict[str, Any]] = None,
            notlar: Optional[Dict[str, Any]] = None) -> Optional[Path]:
    """Çalışma alanındaki grup dosyalarını önbelleğe ATOMİK olarak koy.

    Girdi zaten varsa dokunulmaz (ilk yayınlayan kazanır; iki alan aynı
    anda bitirirse ikincisi kendi geçici dizinini atar). Önbellek bir daha
    asla yazılmadığı için okuyan taraf yarım girdi görmez.
    """
    g = girdi_yolu(grup, ek)
    if g is None:
        return None
    if (g / KUNYE_ADI).is_file():
        return g                             # baskasi yayinlamis, iyi

    dosyalar = _dosyalari_topla(
        GRUPLAR[grup]["yollar"](),
        kullanici_dosyasi=bool(GRUPLAR[grup].get("kullanici_dosyasi")))
    if not dosyalar:
        return None

    g.parent.mkdir(parents=True, exist_ok=True)
    gecici = Path(tempfile.mkdtemp(prefix=".gecici-", dir=str(g.parent)))
    try:
        kayitlar = []
        for anahtar, yol in dosyalar:
            varis = gecici / VERI_ADI / anahtar
            varis.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(yol, varis)
            kayitlar.append({"yol": anahtar, "boyut": varis.stat().st_size,
                             "ozet": _dosya_ozeti(varis)})
        kunye = {"grup": grup, "parmak": parmak(grup, ek),
                 "onbellek_surumu": ONBELLEK_SURUMU,
                 "olusturma": time.strftime("%Y-%m-%d %H:%M:%S"),
                 "hedef": config.HEDEF.anahtar,
                 "aciklama": GRUPLAR[grup]["aciklama"],
                 "parmak_alanlari": parmak_alanlari(grup, ek),
                 "notlar": dict(notlar or {}),
                 "dosyalar": kayitlar}
        (gecici / KUNYE_ADI).write_text(
            json.dumps(kunye, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8")
        try:
            os.replace(str(gecici), str(g))
        except OSError:
            # Araya baska bir alan girdi (ya da dizin tasinamadi): onun
            # girdisi bizimki kadar iyi, kendi gecicimizi atiyoruz.
            shutil.rmtree(gecici, ignore_errors=True)
            return g if (g / KUNYE_ADI).is_file() else None
        return g
    except OSError:
        shutil.rmtree(gecici, ignore_errors=True)
        return None


# ---------------------------------------------------------------------------
# Durum (arayüz / günlük için)
# ---------------------------------------------------------------------------
def listele() -> List[Dict[str, Any]]:
    """Önbellekteki girdiler — arayüzde göstermek ve elle bakmak için.

    Her grup kendi köküne bakılıyor: ligand türevi gruplar paylaşılan
    dizinde DEĞİL, alanın kendi dizininde olabilir.
    """
    if kok() is None:
        return []
    cikti = []
    for grup in sorted(GRUPLAR):
        k = grup_kok(grup)
        if k is None or not k.is_dir():
            continue
        for g in sorted((k / grup).glob("*")) if (k / grup).is_dir() else []:
            kj = g / KUNYE_ADI
            if not kj.is_file():
                continue
            try:
                kunye = json.loads(kj.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            boyut = sum(int(d.get("boyut", 0))
                        for d in kunye.get("dosyalar") or [])
            cikti.append({"grup": grup, "parmak": g.name,
                          "hedef": kunye.get("hedef", "?"),
                          "olusturma": kunye.get("olusturma", "?"),
                          "aciklama": kunye.get("aciklama", ""),
                          "dosya": len(kunye.get("dosyalar") or []),
                          "boyut": boyut, "yol": str(g),
                          # arayuz "senin alanina ait" ile "herkesle
                          # paylasilan" girdiyi ayirt edebilsin
                          "ozel": _ozel_mi(grup)})
    return cikti


# ---------------------------------------------------------------------------
# Aşamaların kullandığı iki satırlık arayüz
# ---------------------------------------------------------------------------
def _c():
    # common'u GEÇ içe aktarıyoruz: onbellek'i yalnızca yol/özet hesabı için
    # kullanan testler ve arayüz, common'un ağır bağımlılıklarını
    # yüklemek zorunda kalmasın.
    import common
    return common


def _ozel_mi(grup: str) -> bool:
    """Bu grubun girdileri yalnizca kendi alaninda mi duruyor."""
    return bool(GRUPLAR.get(grup, {}).get("kullanici_dosyasi")
                and not _ligand_paylasimi())


def _kaynak_adi(grup: str) -> str:
    return "alanina ait onbellekteki" if _ozel_mi(grup) else "paylasilan"


def getir_bildir(grup: str, ek: Optional[Dict[str, Any]] = None
                 ) -> Optional[Dict[str, Any]]:
    """getir() + günlüğe DENETİM satırı. Aşamalar bunu çağırıyor.

    Önbellekten gelindiğinde bunu SÖYLEMEK zorunlu: kullanıcı ekranda
    gördüğü sayının o an mı hesaplandığını yoksa paylaşılan bir girdiden
    mi geldiğini bilmeli.
    """
    if not etkin():
        return None
    try:
        kunye = getir(grup, ek)
    except Exception as exc:  # noqa: BLE001
        _c().warn(f"onbellek okunamadi ({type(exc).__name__}); "
                  f"{grup} hesabi normal yolla yapilacak")
        return None
    if kunye:
        _c().check(f"ONBELLEK {grup}",
                   f"{kunye['_dosya_sayisi']} dosya {_kaynak_adi(grup)} "
                   f"girdiden alindi ({kunye.get('olusturma', '?')} "
                   f"tarihli) — {GRUPLAR[grup]['aciklama']} YENIDEN "
                   f"URETILMEYECEK")
    return kunye


def yayinla_bildir(grup: str, ek: Optional[Dict[str, Any]] = None,
                   notlar: Optional[Dict[str, Any]] = None) -> Optional[Path]:
    """yayinla() + günlüğe DENETİM satırı; hata asla aşamayı düşürmez."""
    if not etkin():
        return None
    # ZATEN VARSA SESSIZ KAL. Onbellekten geri alan bir kosu da yayinlamayi
    # cagiriyor (yayinla() var olan girdiye dokunmuyor, dondurup cikiyor) ama
    # "paylasima yazildi" demek YANILTICI olurdu: yeni bir is yazilmadi.
    try:
        onceden = girdi_yolu(grup, ek)
        vardi = bool(onceden and (onceden / KUNYE_ADI).is_file())
    except Exception:  # noqa: BLE001
        vardi = False
    try:
        yol = yayinla(grup, ek, notlar)
    except Exception as exc:  # noqa: BLE001
        _c().warn(f"onbellege yazilamadi ({type(exc).__name__}); "
                  f"sonuclar etkilenmedi, sadece sonraki kosu bu isi "
                  f"yeniden yapar")
        return None
    if yol and not vardi:
        # KIMIN YARARLANDIGINI DOGRU SOYLE. "Paylasima yazildi -- diger
        # alanlar da kullanacak" demek, ozel (alana ait) bir grup icin
        # YANLIS olurdu: o girdiyi kimse gormuyor. Daha kotusu, kullanici
        # molekullerinin paylasildigini sanirdi.
        if _ozel_mi(grup):
            _c().check(f"ONBELLEK {grup}",
                       f"SENIN ALANININ onbellegine yazildi — ayni dosyayla "
                       f"yeniden kostugunda {GRUPLAR[grup]['aciklama']} isi "
                       f"tekrar yapilmayacak (baska alanlar gormuyor)")
        else:
            _c().check(f"ONBELLEK {grup}",
                       f"paylasima yazildi — ayni hedefle calisan diger "
                       f"alanlar {GRUPLAR[grup]['aciklama']} isini "
                       f"yeniden yapmayacak")
    return yol
