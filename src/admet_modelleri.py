#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""admet_modelleri.py — P-gp (A22) ve hERG (A23) için eğitilmiş ETİKET modelleri.

NE İŞE YARIYOR
==============
İki soru soruluyor, ikisi de beyin tümörü hedefli bir araçta gerçekten
önemli:

**P-gp (ABCB1, "dışarı atma pompası") — A22.** Bir molekül kan-beyin
bariyerini geçse bile, beyin damarı hücresindeki P-glikoprotein pompası onu
kanın içine geri atabilir. Yani BBB geçişi tek başına "beyinde kalıyor"
demek değildir. Bu araç bugüne kadar bu soruyu hiç sormuyordu: adayın
beyinde kalıp kalmadığını bilmiyorduk.

**hERG (KCNH2, kalp ritmi) — A23.** hERG kanalını bloke eden moleküller
ölümcül kalp ritmi bozukluğuna yol açabilir ve bu, ilaç geliştirmede en sık
eleme sebeplerinden biridir. Projede hiçbir toksisite tahmini yoktu.

ELEME DEĞİL, ETİKET
===================
Bu iki modelin çıktısı hiçbir molekülü listeden ATMAZ (A2-T kararı, A22 ve
A23 maddelerinin kendi sözü: "ETİKET olarak ekle, eleme değil"). Sebep: bir
tahmin, ölçüm değildir. Araştırmacı uyarıyı görür, kararı kendi verir.
Sessizce molekül kaybettirmek bu projenin açık yasaklarından biri.

VERİ NEREDEN GELİYOR
====================
ChEMBL'in herkese açık REST arayüzünden, koşum anında. Hedefler ChEMBL'in
kendisinden doğrulandı (ezberden yazılmadı):

  - P-gp : CHEMBL4302 = "ATP-dependent translocase ABCB1", Homo sapiens,
           UniProt P08183
  - hERG : CHEMBL240  = "Voltage-gated inwardly rectifying potassium
           channel KCNH2", Homo sapiens, UniProt Q12809

Mirror/kopya dosya yerine ChEMBL'in kendi arayüzü kullanılıyor: kaynak
belli, sürümü sorulabiliyor ve üçüncü bir kopyanın kaybolmasına bağlı
değil. Kullanılan sorgu model kartına olduğu gibi yazılıyor, yani ölçüm
yeniden üretilebilir.

EŞİK: 10 µM — VE BU EŞİĞİN DÜRÜST HİKÂYESİ
==========================================
Aktif/inaktif ayrımı IC50 = 10 µM'de yapılıyor. Bu sayının durumu
araştırıldı ve ŞU ÇIKTI — tek bir yetkili eşik YOK:

  - hERG: 10 µM, ikili sınıflandırmada en yaygın varsayılan ve son
    çalışmalarda (ChEMBL ve Tox21 temelli QSAR modelleri) kullanılıyor. Ama
    bazı gruplar bunu fazla gevşek buluyor: ilaç geliştirmede asıl kritik
    sayılan bileşikler IC50 < 1 µM olanlar. Birden çok eşikle (1, 5, 10, 20,
    30, 40 µM) çalışan yayınlar da var. Hiçbir düzenleyici kılavuz eşiği
    sabitlemiyor.
  - P-gp: özgün Broccatelli (2011) derlemesi ikili eşik DEĞİL, bir BOŞLUK
    kullanıyor: inhibitör ≤ 15 µM, inhibitör olmayan ≥ 100 µM (arası
    dışarıda bırakılıyor). 10 µM'lik ikili eşik başka bir yerden geliyor:
    2021 tarihli çok hedefli ABCB1/ABCC1/ABCG2 derlemesi (aktif < 10 µM,
    inaktif ≥ 10 µM).

Yani 10 µM bir ÖLÇÜM değil, bir SÖZLEŞME. Bu yüzden:
  (a) eşik model kartına ve arayüze açıkça yazılıyor,
  (b) sınıra yakın moleküller ayrıca işaretleniyor,
  (c) modelin ham olasılığı da veriliyor, böylece araştırmacı kendi
      eşiğiyle bakabiliyor.
Eşiği gizleyip tek bir "uyarı var/yok" basmak, sözleşmeyi ölçüm gibi
göstermek olurdu.

MODEL
=====
BBB modeliyle AYNI yoldan (A22'nin kendi sözü: "BBB modeliyle aynı yoldan
eğit"): Morgan sayım parmak izi + 8 fizikokimyasal tanımlayıcı, iskelet
(Bemis-Murcko) bölmesi 80/20, RandomForest, ROC-AUC raporlanır. Aynı yol
seçildi ki iki modelin sayıları BBB'ninkiyle karşılaştırılabilsin.
"""
from __future__ import annotations

import json
import statistics
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import config                                             # noqa: E402
import common as C                                        # noqa: E402

CHEMBL_KOK = "https://www.ebi.ac.uk/chembl/api/data/activity.json"

# Sayfa basina kayit. ChEMBL'in ust siniri 1000; olculdu: sayfa basina
# ~0,28 MB ve ~8 saniye.
SAYFA = 1000

# Aktif/inaktif esigi (mikromolar). Yukaridaki "dürüst hikaye" bolumune bak:
# bu bir sozlesme, olcum degil.
ESIK_UM = 10.0

# Sinira yakin sayilan bant: esigin yarisi ile iki kati arasi. Bu bantta
# kalan molekuller ayrica isaretleniyor, cunku 10 µM sozlesmesinin tam
# sinirindaki bir molekule "uyari var" ya da "yok" demek, olcumun
# tasiyamayacagi bir kesinlik iddiasi olur.
SINIR_ALT_UM = ESIK_UM / 2
SINIR_UST_UM = ESIK_UM * 2

# Egitim seti bundan kucukse model kartina ve ekrana UYARI yazilir
# (BBB ile ayni esik: config.BBB_MIN_TRAIN_ROWS).
EN_AZ_SATIR = 500

HEDEFLER: Dict[str, Dict[str, Any]] = {
    "pgp": {
        "chembl": "CHEMBL4302",
        "hedef_adi": "ATP-dependent translocase ABCB1 (P-gp)",
        "uniprot": "P08183",
        "gen": "ABCB1",
        "kisa": "P-gp",
        "soru": "Molekul beyinden geri atiliyor olabilir mi?",
        "madde": "A22",
        "esik_notu": (
            "Ozgun Broccatelli (2011) derlemesi ikili esik degil BOSLUK "
            "kullanir (inhibitor <= 15 uM, inhibitor olmayan >= 100 uM). "
            "Buradaki 10 uM ikili esigi 2021 tarihli cok hedefli "
            "ABCB1/ABCC1/ABCG2 derlemesinin olcutudur."),
    },
    "herg": {
        "chembl": "CHEMBL240",
        "hedef_adi": "Voltage-gated potassium channel KCNH2 (hERG)",
        "uniprot": "Q12809",
        "gen": "KCNH2",
        "kisa": "hERG",
        "soru": "Molekul kalp ritmi icin risk tasiyor olabilir mi?",
        "madde": "A23",
        "esik_notu": (
            "10 uM ikili siniflandirmada en yaygin varsayilan, ama tek bir "
            "yetkili esik YOK: bazi gruplar 1 uM'yi savunuyor, birden cok "
            "esikle calisan yayinlar var ve hicbir duzenleyici kilavuz "
            "esigi sabitlemiyor."),
    },
    # ------------------------------------------------------------------
    # A2'nin "M" harfi: METABOLIZMA. Bes CYP450 enzimi (23 Aralik 2026).
    #
    # NE OLCULUYOR, NE OLCULMUYOR -- BU AYRIM ONEMLI:
    # ChEMBL'den cekilen IC50 kayitlari molekulun enzimi BASKILAYIP
    # baskilamadigini soyler (INHIBISYON). Bu bir ILAC-ILAC ETKILESIMI
    # sorusudur: "bu molekul, hastanin aldigi baska bir ilacin yikimini
    # yavaslatir mi?"
    #
    # A2 maddesi metabolizma basliginda iki ayri sey istiyordu: (1) bu
    # enzimlerde YIKILMA (molekul enzimin SUBSTRATI mi?) ve (2) ILAC
    # ETKILESIMI (molekul enzimi BASKILIYOR mu?). Burada yalnizca
    # IKINCISI olculuyor. Birincisi BASKA bir veri turudur -- IC50 degil,
    # metabolik kararlilik/substrat deneyleri -- ve bu sorguda YOKTUR.
    # O yuzden `kisa` adlarin hepsinde "inhibisyonu" kelimesi var:
    # etiket sayfada "CYP3A4 inhibisyonu: UYARI" diye cikar, "CYP3A4
    # yikimi" diye DEGIL. Olculmeyen seyi olculmus gibi adlandirmak,
    # bu projenin reddettigi tek sey.
    #
    # NEDEN BU BES ENZIM: insanda ilaclarin buyuk cogunlugunun birinci
    # faz metabolizmasini bu bes izoform yurutur; A2 maddesi de bu besini
    # adiyla sayiyor (CYP3A4, 2D6, 2C9, 2C19, 1A2).
    #
    # ELEME YOK: P-gp ve hERG'de oldugu gibi bu kolonlar da yalnizca
    # ETIKET. Hicbir molekul bu sayilara bakilarak listeden dusurulmuyor.
    #
    # VERI HACMI (23 Aralik 2026'da ChEMBL'e sorularak olculdu, IC50
    # kaydi): 3A4 13887, 2D6 8684, 2C9 7520, 2C19 5102, 1A2 5924.
    # Hepsi EN_AZ_SATIR (500) esiginin cok ustunde.
    # ------------------------------------------------------------------
    "cyp3a4": {
        "chembl": "CHEMBL340",
        "hedef_adi": "Cytochrome P450 3A4",
        "uniprot": "P08684",
        "gen": "CYP3A4",
        "kisa": "CYP3A4 inhibisyonu",
        "soru": ("Molekul CYP3A4'u baskilayarak baska ilaclarin yikimini "
                 "yavaslatabilir mi? Bu enzim insan ilaclarinin en buyuk "
                 "bolumunu metabolize eder, yani etkilesim riski en genis "
                 "olan izoform budur."),
        "madde": "A2",
        "esik_notu": (
            "KAPSAM: olculen sey INHIBISYON (ilac-ilac etkilesimi), "
            "molekulun bu enzimde YIKILIP yikilmadigi DEGIL; substrat "
            "olma baska bir deney turudur ve bu sorguda yoktur. ESIK: "
            "10 uM, CYP inhibisyonu ikili siniflandirmasinda yerlesik "
            "varsayilan. Yetkili ya da duzenleyici bir esik DEGIL: bir "
            "sozlesme, olcum degil."),
    },
    "cyp2d6": {
        "chembl": "CHEMBL289",
        "hedef_adi": "Cytochrome P450 2D6",
        "uniprot": "P10635",
        "gen": "CYP2D6",
        "kisa": "CYP2D6 inhibisyonu",
        "soru": ("Molekul CYP2D6'yi baskilayabilir mi? Bu enzimin "
                 "etkinligi kisiden kisiye genetik olarak cok degisir, "
                 "yani ayni doz farkli hastalarda farkli sonuc verebilir."),
        "madde": "A2",
        "esik_notu": (
            "KAPSAM: olculen sey INHIBISYON (ilac-ilac etkilesimi), "
            "yikilma DEGIL. ESIK: 10 uM, CYP inhibisyonu ikili "
            "siniflandirmasinda yerlesik varsayilan; yetkili bir esik "
            "degil, bir sozlesme."),
    },
    "cyp2c9": {
        "chembl": "CHEMBL3397",
        "hedef_adi": "Cytochrome P450 2C9",
        "uniprot": "P11712",
        "gen": "CYP2C9",
        "kisa": "CYP2C9 inhibisyonu",
        "soru": ("Molekul CYP2C9'u baskilayabilir mi? Bu enzim dar "
                 "guvenlik araligi olan ilaclari metabolize eder, yani "
                 "kucuk bir etkilesim bile sonucu degistirebilir."),
        "madde": "A2",
        "esik_notu": (
            "KAPSAM: olculen sey INHIBISYON (ilac-ilac etkilesimi), "
            "yikilma DEGIL. ESIK: 10 uM, CYP inhibisyonu ikili "
            "siniflandirmasinda yerlesik varsayilan; yetkili bir esik "
            "degil, bir sozlesme."),
    },
    "cyp2c19": {
        "chembl": "CHEMBL3622",
        "hedef_adi": "Cytochrome P450 2C19",
        "uniprot": "P33261",
        "gen": "CYP2C19",
        "kisa": "CYP2C19 inhibisyonu",
        "soru": "Molekul CYP2C19'u baskilayabilir mi?",
        "madde": "A2",
        "esik_notu": (
            "KAPSAM: olculen sey INHIBISYON (ilac-ilac etkilesimi), "
            "yikilma DEGIL. ESIK: 10 uM, CYP inhibisyonu ikili "
            "siniflandirmasinda yerlesik varsayilan; yetkili bir esik "
            "degil, bir sozlesme."),
    },
    "cyp1a2": {
        "chembl": "CHEMBL3356",
        "hedef_adi": "Cytochrome P450 1A2",
        "uniprot": "P05177",
        "gen": "CYP1A2",
        "kisa": "CYP1A2 inhibisyonu",
        "soru": "Molekul CYP1A2'yi baskilayabilir mi?",
        "madde": "A2",
        "esik_notu": (
            "KAPSAM: olculen sey INHIBISYON (ilac-ilac etkilesimi), "
            "yikilma DEGIL. ESIK: 10 uM, CYP inhibisyonu ikili "
            "siniflandirmasinda yerlesik varsayilan; yetkili bir esik "
            "degil, bir sozlesme."),
    },
}


def _yol(ad: str, uzanti: str) -> Path:
    return config.MODELS_DIR / f"{ad}_rf.{uzanti}"


def model_yolu(ad: str) -> Path:
    return _yol(ad, "joblib")


def kart_yolu(ad: str) -> Path:
    return config.MODELS_DIR / f"{ad}_model_card.json"


# ---------------------------------------------------------------------------
# 1) VERI: ChEMBL'den indir, etiketle
# ---------------------------------------------------------------------------
def chembl_sorgusu(hedef: str, offset: int = 0) -> str:
    """Kullanilan sorgu model kartina yazilacak: yeniden uretilebilir olsun."""
    p = {
        "target_chembl_id": hedef,
        "standard_type": "IC50",
        "limit": SAYFA,
        "offset": offset,
        "only": ("canonical_smiles,standard_value,standard_units,"
                 "standard_relation,molecule_chembl_id"),
    }
    return CHEMBL_KOK + "?" + urllib.parse.urlencode(p)


def aktiviteleri_indir(hedef: str) -> List[dict]:
    """Hedefin butun IC50 kayitlarini sayfa sayfa indir."""
    satirlar: List[dict] = []
    offset = 0
    toplam: Optional[int] = None
    while True:
        ham = C.fetch_text(chembl_sorgusu(hedef, offset))
        d = json.loads(ham)
        sayfa = d.get("activities", [])
        satirlar.extend(sayfa)
        if toplam is None:
            toplam = int(d.get("page_meta", {}).get("total_count", 0))
            C.check(f"ChEMBL {hedef} IC50 kaydi", toplam)
        offset += SAYFA
        if not sayfa or offset >= (toplam or 0):
            break
    return satirlar


def _nm(satir: dict) -> Optional[float]:
    """Yalnizca nM birimli, sayiya cevrilebilen degeri al."""
    if (satir.get("standard_units") or "").strip() != "nM":
        return None
    try:
        v = float(satir.get("standard_value"))
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


def etiketle(satirlar: List[dict]) -> Tuple[List[dict], Dict[str, int]]:
    """Molekul basina tek etiket uret.

    KURAL — ve neden boyle:
      - Yalnizca nM birimli kayitlar kullanilir.
      - relation '=' olanlar dogrudan kullanilir; bir molekulun birden cok
        olcumu varsa ORTANCA alinir (tek bir aykiri deney sonucu etiketi
        tek basina cevirmesin).
      - relation '>' olan bir kayit ("IC50 su degerden buyuk") esikten
        buyuk ya da esitse, molekulun INAKTIF oldugunu kesin soyler. Bu
        kayitlari atmak gercek bilgiyi cope atmak olurdu.
      - relation '<' olan bir kayit esikten kucuk ya da esitse AKTIF
        oldugunu soyler.
      - Hicbiri olmayan molekul DUSURULUR ve sayisi raporlanir (sessizce
        kaybolmaz).
    """
    esik_nm = ESIK_UM * 1000.0
    per: Dict[str, Dict[str, Any]] = {}
    sayac = {"kayit": len(satirlar), "birim_disi": 0, "smiles_yok": 0}

    for s in satirlar:
        smi = (s.get("canonical_smiles") or "").strip()
        mol = (s.get("molecule_chembl_id") or "").strip()
        if not smi or not mol:
            sayac["smiles_yok"] += 1
            continue
        v = _nm(s)
        if v is None:
            sayac["birim_disi"] += 1
            continue
        kayit = per.setdefault(mol, {"smiles": smi, "esit": [],
                                     "buyuk": [], "kucuk": []})
        rel = (s.get("standard_relation") or "=").strip()
        if rel == "=":
            kayit["esit"].append(v)
        elif rel in (">", ">="):
            kayit["buyuk"].append(v)
        elif rel in ("<", "<="):
            kayit["kucuk"].append(v)

    cikti: List[dict] = []
    sayac["etiketsiz"] = 0
    for mol, k in per.items():
        if k["esit"]:
            deger = statistics.median(k["esit"])
            etiket = 1 if deger <= esik_nm else 0
            kaynak = "="
        elif k["buyuk"] and max(k["buyuk"]) >= esik_nm:
            deger = max(k["buyuk"])
            etiket = 0
            kaynak = ">"
        elif k["kucuk"] and min(k["kucuk"]) <= esik_nm:
            deger = min(k["kucuk"])
            etiket = 1
            kaynak = "<"
        else:
            sayac["etiketsiz"] += 1
            continue
        cikti.append({"molecule_chembl_id": mol, "raw_smiles": k["smiles"],
                      "ic50_nm": deger, "label": etiket, "kaynak": kaynak})
    return cikti, sayac


def veri_seti(ad: str, force: bool = False):
    """Etiketli egitim setini getir (onbellekli)."""
    import pandas as pd

    h = HEDEFLER[ad]
    onbellek = config.INTERIM_DIR / f"{ad}_training_set.csv"
    bilgi_yolu = config.INTERIM_DIR / f"{ad}_source.json"
    if onbellek.exists() and bilgi_yolu.exists() and not force:
        bilgi = json.loads(bilgi_yolu.read_text(encoding="utf-8"))
        return pd.read_csv(onbellek), bilgi

    satirlar = aktiviteleri_indir(h["chembl"])
    etiketli, sayac = etiketle(satirlar)
    if not etiketli:
        raise RuntimeError(
            f"{h['kisa']} icin ChEMBL'den etiketlenebilir kayit cikmadi. "
            "Internet yoksa ya da ChEMBL arayuzu degistiyse bu olur; "
            f"model egitilemez ({h['madde']}).")

    df = pd.DataFrame(etiketli)
    df["smiles"] = df["raw_smiles"].map(C.standardize_smiles)
    gecersiz = int(df["smiles"].isna().sum())
    df = df[df["smiles"].notna()].drop_duplicates("smiles")
    df = df[["smiles", "label", "ic50_nm", "kaynak"]].reset_index(drop=True)

    bilgi = {
        "source": f"ChEMBL REST API, hedef {h['chembl']} ({h['gen']})",
        "hedef_adi": h["hedef_adi"],
        "uniprot": h["uniprot"],
        "sorgu": chembl_sorgusu(h["chembl"], 0),
        "esik_um": ESIK_UM,
        "esik_notu": h["esik_notu"],
        "ham_kayit": sayac["kayit"],
        "birim_disi_atilan": sayac["birim_disi"],
        "smilessiz_atilan": sayac["smiles_yok"],
        "etiketlenemeyen_molekul": sayac["etiketsiz"],
        "gecersiz_smiles": gecersiz,
        "molekul": int(len(df)),
        "aktif": int(df["label"].sum()),
        "inaktif": int((1 - df["label"]).sum()),
    }
    config.INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(onbellek, index=False)
    bilgi_yolu.write_text(json.dumps(bilgi, indent=2, ensure_ascii=False),
                          encoding="utf-8")
    return df, bilgi


# ---------------------------------------------------------------------------
# 2) EGITIM — BBB ile AYNI tarif
# ---------------------------------------------------------------------------
def egit(ad: str, force: bool = False) -> Tuple[Any, Dict[str, Any]]:
    import joblib
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                                 matthews_corrcoef, roc_auc_score)

    h = HEDEFLER[ad]
    m_yol, k_yol = model_yolu(ad), kart_yolu(ad)
    if m_yol.exists() and k_yol.exists() and not force:
        kart = json.loads(k_yol.read_text(encoding="utf-8"))
        print(f"    (onbellek) egitilmis {h['kisa']} modeli yuklendi")
        C.check(f"{h['kisa']} test ROC-AUC", kart.get("test_roc_auc"))
        return joblib.load(m_yol), kart

    df, bilgi = veri_seti(ad, force=force)
    C.check(f"{h['kisa']} egitim molekul sayisi", len(df))
    C.check(f"{h['kisa']} aktif / inaktif",
            f"{bilgi['aktif']} / {bilgi['inaktif']}")
    if len(df) < EN_AZ_SATIR:
        C.warn(f"{h['kisa']} egitim seti kucuk ({len(df)} molekul < "
               f"{EN_AZ_SATIR}); model zayif olacak, model kartina not "
               f"dusuluyor.")

    tr, va, te = C.scaffold_split(df["smiles"].tolist(), sizes=(0.8, 0.0, 0.2))
    tr = tr + va
    if len(tr) < 50 or len(te) < 20:
        raise RuntimeError(
            f"{h['kisa']} bolmesi kullanilamaz (train={len(tr)}, "
            f"test={len(te)}): egitim seti kucuk ya da iskelet cesitliligi "
            "yetersiz.")

    X, bozuk = C.morgan_features(df["smiles"].tolist())
    y = df["label"].to_numpy()
    if len(set(y[te].tolist())) < 2:
        raise RuntimeError(
            f"{h['kisa']} test seti tek sinifli; ROC-AUC tanimsiz. Iskelet "
            "bolmesi sinif dengesini bozdu.")

    clf = RandomForestClassifier(
        n_estimators=500, min_samples_leaf=2, class_weight="balanced",
        n_jobs=-1, random_state=config.RANDOM_SEED)
    clf.fit(X[tr], y[tr])
    p = clf.predict_proba(X[te])[:, 1]
    tahmin_sinif = (p >= 0.5).astype(int)

    kart = {
        "madde": h["madde"],
        "soru": h["soru"],
        "kullanim": "ETIKET (eleme DEGIL): hicbir molekulu listeden atmaz",
        "source": bilgi["source"],
        "hedef_adi": bilgi["hedef_adi"],
        "uniprot": bilgi["uniprot"],
        "sorgu": bilgi["sorgu"],
        "esik_um": ESIK_UM,
        "esik_notu": bilgi["esik_notu"],
        "esik_uyarisi": ("Bu esik bir SOZLESME, olcum degil; tek bir yetkili "
                         "esik yoktur. Sinira yakin moleküller ayrica "
                         "isaretlenir."),
        "sinir_bandi_um": [SINIR_ALT_UM, SINIR_UST_UM],
        "n_total": int(len(df)),
        "n_train": len(tr), "n_test": len(te),
        "n_aktif": bilgi["aktif"], "n_inaktif": bilgi["inaktif"],
        "split": "scaffold (Bemis-Murcko), 80/20",
        "features": ("Morgan count FP (r=2, 2048) + 8 fizikokimyasal "
                     "tanimlayici"),
        "model": ("RandomForestClassifier(n_estimators=500, "
                  "class_weight=balanced)"),
        "test_roc_auc": round(float(roc_auc_score(y[te], p)), 4),
        "test_accuracy": round(float(accuracy_score(y[te], tahmin_sinif)), 4),
        "test_balanced_accuracy": round(
            float(balanced_accuracy_score(y[te], tahmin_sinif)), 4),
        "test_mcc": round(float(matthews_corrcoef(y[te], tahmin_sinif)), 4),
        "ham_kayit": bilgi["ham_kayit"],
        "birim_disi_atilan": bilgi["birim_disi_atilan"],
        "etiketlenemeyen_molekul": bilgi["etiketlenemeyen_molekul"],
        "n_invalid_smiles": len(bozuk) + bilgi["gecersiz_smiles"],
        "threshold": 0.5,
        "uygulanabilirlik_esigi_tanimoto": UZAK_TANIMOTO,
        "egitim_ici_en_yakin_komsu_ortanca": _egitim_ici_benzerlik(
            df["smiles"].astype(str).tolist()),
        "uygulanabilirlik_notu": (
            "Tahmin edilen her molekul icin egitim setindeki en yakin "
            "komsunun Tanimoto benzerligi hesaplanir. Yukaridaki "
            "'egitim_ici_en_yakin_komsu_ortanca' karsilastirma noktasidir: "
            "bir molekulun yakinligi bundan cok dusukse model o molekule "
            "benzer bir sey gormemis demektir ve tahmin EKSTRAPOLASYONDUR. "
            "Olculdu: deniz dogal urun kutuphanesinin %90'indan fazlasi "
            f"{UZAK_TANIMOTO}'un altinda kaliyor, yani bu modeller bu "
            "kutuphane icin neredeyse her molekulde ekstrapolasyon yapiyor. "
            "'uyari yok' ciktisi bu yuzden GUVENCE DEGILDIR."),
        "warning": (None if len(df) >= EN_AZ_SATIR else
                    f"egitim seti kucuk ({len(df)} molekul) - model zayif"),
    }

    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf, m_yol)
    k_yol.write_text(json.dumps(kart, indent=2, ensure_ascii=False),
                     encoding="utf-8")
    C.check(f"{h['kisa']} test ROC-AUC (iskelet bolme)", kart["test_roc_auc"],
            ok=kart["test_roc_auc"] >= 0.70)
    C.check(f"{h['kisa']} test dengeli dogruluk",
            kart["test_balanced_accuracy"])
    C.check(f"{h['kisa']} test MCC", kart["test_mcc"])
    return clf, kart


# ---------------------------------------------------------------------------
# 3) UYGULANABILIRLIK ALANI — "model bu molekulu taniyor mu?"
#
# BU BOLUM, OLCUM SONUCU EKLENDI (22 Aralik 2026). Modeller egitildikten
# sonra gercek kutuphanede olculdu ve su cikti:
#
#   - Egitim setinin KENDI icinde en yakin komsu Tanimoto benzerligi:
#     ortanca 0.836 (P-gp) ve 0.756 (hERG).
#   - Deniz dogal urun kutuphanesinden egitim setine en yakin komsu:
#     ortanca 0.197 (ikisinde de), en yuksegi 0.46.
#   - Kutuphane molekullerinin %90'i (P-gp) ve %93'u (hERG) 0.30'un altinda.
#   - Sonuc: egitim setinde molekullerin %46'si (P-gp) / %31'i (hERG) UYARI
#     esigini gecerken, deniz kutuphanesinde HICBIRI gecmiyor; en yuksek
#     olasilik 0.664 ve 0.589'da kaliyor.
#
# Yani modeller kendi kimyasinda calisiyor (ROC-AUC 0.88 / 0.83) ama BU
# KUTUPHANE ONLARIN KIMYASI DEGIL. Deniz dogal urunleri ChEMBL'deki sentetik
# ilac kimyasindan yapisal olarak uzak.
#
# Bu yuzden "uyari yok" ciktisini oldugu gibi basmak YANILTICI olurdu:
# arastirmaci bunu "bu molekulde hERG riski yok" diye okur, oysa dogrusu
# "model bu molekul hakkinda guvenle konusamiyor". Esigi dusurup yapay uyari
# uretmek de yanlis olurdu -- o, sayilari istenen cevaba gore egmek olur.
# Dogru olan sey: uzakligi OLCUP her molekulun yaninda SOYLEMEK.
#
# 0.30 esigi: olculdu, uydurulmadi. Egitim ici ortanca 0.75-0.84 iken bu
# kutuphanenin %90'indan fazlasi 0.30'un altinda kaliyor.
# ---------------------------------------------------------------------------
UZAK_TANIMOTO = 0.30


def _parmak_izleri(smiles_listesi):
    from rdkit import Chem
    from rdkit.Chem import rdFingerprintGenerator as rfg
    g = rfg.GetMorganGenerator(radius=2, fpSize=2048)
    izler, gecerli = [], []
    for i, s in enumerate(smiles_listesi):
        m = Chem.MolFromSmiles(str(s))
        if m is None:
            continue
        izler.append(g.GetFingerprint(m))
        gecerli.append(i)
    return izler, gecerli


def _egitim_ici_benzerlik(egitim_smiles, ornek: int = 400) -> Optional[float]:
    """Egitim setinin KENDI icinde en yakin komsu benzerliginin ortancasi.

    Karsilastirma noktasi olarak model kartina yaziliyor. Butun ciftlere
    bakmak 13 bin molekulde ~190 milyon karsilastirma eder; bu yuzden
    ORNEKLEM alinir (varsayilan 400 molekul) ve bu, kartta da yazili.
    """
    import numpy as np
    from rdkit import DataStructs

    izler, _ = _parmak_izleri(egitim_smiles)
    if len(izler) < 3:
        return None
    adim = max(1, len(izler) // ornek)
    secilen = izler[::adim][:ornek]
    en_yakin = []
    for iz in secilen:
        b = sorted(DataStructs.BulkTanimotoSimilarity(iz, izler))
        if len(b) >= 2:
            en_yakin.append(b[-2])          # kendisi haric en yakin
    return round(float(np.median(en_yakin)), 3) if en_yakin else None


def uygulanabilirlik(ad: str, smiles_listesi) -> "Any":
    """Her molekul icin egitim setindeki EN YAKIN komsunun Tanimoto'su.

    Dusuk deger: model bu molekule benzer bir sey gormemis, yani tahmini
    bir tahmin degil, bir EKSTRAPOLASYON. Hesaplanamayan molekul icin NaN.
    """
    import numpy as np
    import pandas as pd
    from rdkit import DataStructs

    onbellek = config.INTERIM_DIR / f"{ad}_training_set.csv"
    if not onbellek.exists():
        return np.full(len(list(smiles_listesi)), np.nan)
    egitim = pd.read_csv(onbellek)["smiles"].astype(str).tolist()
    e_izler, _ = _parmak_izleri(egitim)
    s_listesi = list(smiles_listesi)
    s_izler, gecerli = _parmak_izleri(s_listesi)
    sonuc = np.full(len(s_listesi), np.nan)
    if not e_izler:
        return sonuc
    for iz, i in zip(s_izler, gecerli):
        sonuc[i] = max(DataStructs.BulkTanimotoSimilarity(iz, e_izler))
    return sonuc


# ---------------------------------------------------------------------------
# 4) TAHMIN ve ETIKET
# ---------------------------------------------------------------------------
def tahmin(clf, smiles_listesi):
    X, _ = C.morgan_features(list(smiles_listesi))
    return clf.predict_proba(X)[:, 1]


def etiket_metni(ad: str, olasilik: float,
                yakinlik: Optional[float] = None) -> str:
    """Kullaniciya gosterilecek kisa etiket.

    UC KADEME, iki degil: ortadaki kademe modelin kararsiz oldugu yeri
    acikca soyluyor. Iki kademeye sikistirmak, 0,51 ile 0,95 olasiligi ayni
    gostermek olurdu.

    YAKINLIK verilirse ve dusukse, etikete "model bu molekule uzak" notu
    EKLENIYOR. Bu not sus degil: olculdu ki bu kutuphanenin %90'indan
    fazlasi modelin egitim kimyasinin disinda ve o molekuller icin "uyari
    yok" cumlesi, tasiyamayacagi bir guvence verir.
    """
    h = HEDEFLER[ad]
    if olasilik >= 0.70:
        govde = f"{h['kisa']}: UYARI (olasilik {olasilik:.2f})"
    elif olasilik >= 0.40:
        govde = f"{h['kisa']}: sinirda (olasilik {olasilik:.2f})"
    else:
        govde = f"{h['kisa']}: uyari yok (olasilik {olasilik:.2f})"
    if yakinlik is not None and yakinlik == yakinlik:   # NaN degilse
        if yakinlik < UZAK_TANIMOTO:
            govde += (f" -- MODELIN EGITIM KIMYASININ DISINDA "
                      f"(en yakin komsu {yakinlik:.2f}); bu tahmin "
                      f"ekstrapolasyondur, guvence degildir")
    return govde


def main(argv=None) -> int:
    import argparse
    a = argparse.ArgumentParser(
        description="P-gp (A22) ve hERG (A23) etiket modellerini egit.")
    a.add_argument("--hedef", choices=sorted(HEDEFLER) + ["hepsi"],
                   default="hepsi")
    a.add_argument("--force", action="store_true",
                   help="onbellegi yok say, yeniden indir ve egit")
    n = a.parse_args(argv)
    adlar = sorted(HEDEFLER) if n.hedef == "hepsi" else [n.hedef]
    for ad in adlar:
        print(f"\n=== {HEDEFLER[ad]['kisa']} ({HEDEFLER[ad]['madde']}) ===")
        egit(ad, force=n.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
