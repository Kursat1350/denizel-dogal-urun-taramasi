#!/usr/bin/env python3
"""
AŞAMA 2 — ADMET Ön Elemesi (BBB ya da ilaç-benzerliği)  [DOCKING ÖNCESİ]
========================================================================

Neden burada: denizel doğal ürünler yüksek MW/TPSA eğilimindedir. Docking
maliyetini düşürmek için eleme docking'den ÖNCE yapılır.

KAPI HEDEFE GÖRE DEĞİŞİR (DÜZELTME — proje artık EGFR'ye sabit değil):
  hedef CNS ise (egfr, ache, maob...)  -> BBB kural kapısı + ML BBB olasılığı
  hedef CNS değilse (vegfr2, parp1...) -> ilaç-benzerliği kapısı (Lipinski+Veber)
Beyin dışı bir hedefe BBB filtresi uygulamak molekülleri YANLIŞ gerekçeyle
eler: TPSA<=120 sınırı bir VEGFR2 inhibitörü için kusur değildir. CNS olmayan
hedeflerde ML BBB modeli hiç eğitilmez (gereksiz indirme + yanlış sinyal) ve
birleşik skor CNS MPO yerine QED (RDKit ilaç-benzerliği) olur.

Yapılanlar
  1. RDKit ile fizikokimyasal tanımlayıcılar (MW, cLogP, TPSA, HBD, HBA, RotB...)
  2. Lipinski + Veber + CNS MPO (4 parametreli yüzey versiyonu — bkz. not)
  3. Açık kaynaklı BBB geçirgenlik sınıflandırıcısı: B3DB (ya da MoleculeNet
     BBBP) veri setini indirir, Morgan + tanımlayıcı özellikleriyle Random
     Forest eğitir, performansı ISKELET TABANLI bölmede raporlar, sonra CMNPD
     moleküllerine olasılık atar. (Model Drive'a kaydedilir, tekrar eğitilmez.)
  4. İsteğe bağlı harici katman: SwissADME / ADMETlab 3.0 CSV birleştirme
     (--external-admet dosya.csv)
  5. PAINS / Brenk yapısal uyarıları — FİLTRE DEĞİL, yalnızca bayrak
     (doğal ürünlerde sık yanlış pozitif verir).

CNS MPO notu: orijinal 6 parametreli skor (Wager 2010) ClogD(7.4) ve en bazik
pKa gerektirir; bunlar açık kaynaklı RDKit ile güvenilir hesaplanamadığı için
burada 4 parametreli (MW, cLogP, TPSA, HBD) versiyon kullanılır ve kolon adı
'cns_mpo4' ile AÇIKÇA etiketlenir. Tam MPO için --external-admet kullan.

Çıktılar (Drive):
  results/cmnpd_admet_full.csv          (tüm moleküller + tüm tanımlayıcılar)
  interim/bbb_filtered_cmnpd.csv        <- AŞAMA 3 girdisi
  interim/bbb_filtered_cmnpd.sdf        (3B konformerli, ETKDGv3 + MMFF94)
  models/bbb_rf.joblib + bbb_model_card.json
  figures/02_bbb_properties.png, 02_bbb_funnel.png
  logs/02_bbb_admet_summary.json
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config
import filtreler as FL
import ligand_defteri as LD
import onbellek as OB
import testler as T

STAGE = "02_bbb_admet"
BBB_MODEL_PATH = config.MODELS_DIR / "bbb_rf.joblib"
BBB_CARD_PATH = config.MODELS_DIR / "bbb_model_card.json"


# ---------------------------------------------------------------------------
# 1. Tanımlayıcılar
# ---------------------------------------------------------------------------
def compute_properties(df: pd.DataFrame,
                       ilac_benzerligi: bool = True) -> pd.DataFrame:
    """Tanımlayıcılar + kurallar + (isteğe bağlı) ilaç benzerliği etiketleri.

    `ilac_benzerligi=False` (A69): Ghose, Muegge, PAINS, Brenk, NIH, SA ve
    NP HESAPLANMAZ. Kolonlar yine de OLUŞUR ama boş kalır ve
    `filtre_etiketleri` "KAPATILDI" der — kolonu hiç yazmamak aşağı akışta
    `KeyError`, boş bırakmak ise "uyarı yok" diye okunurdu; ikisi de yanlış.
    ELEYEN kapının kolonları (`lipinski_ok`, `veber_ok`, `bbb_rule_ok`,
    `ilac_benzeri_ok`) HER ZAMAN hesaplanır: onlar bu başlığa değil, kapı
    başlığına bağlı.
    """
    rows: List[Dict[str, Any]] = []
    try:
        from tqdm.auto import tqdm

        it = tqdm(df["smiles"].tolist(), desc="Tanimlayicilar (RDKit)",
                  **C.tqdm_kwargs())
    except Exception:
        it = df["smiles"].tolist()
    for smi in it:
        d = C.descriptors(smi)
        if d is None:
            rows.append({})
            continue
        d.update(C.cns_mpo4(d))
        d.update(C.rule_flags(d))
        # ETIKET FILTRELERI (ELEMEZ, bkz. src/filtreler.py). Ayri modulde
        # cunku her esigin KAYNAGI yaninda duruyor ve rapor/site o tek
        # kaynaktan okuyor; ucu bir arada kalsin diye.
        if ilac_benzerligi:
            d.update(C.structural_alerts(smi))
            d["ghose_ok"] = FL.ghose_ok(d)
            d["muegge_ok"] = FL.muegge_ok(d)
            try:
                from rdkit import Chem as _Chem  # noqa: PLC0415

                d.update(FL.dogal_urun_skorlari(_Chem.MolFromSmiles(smi)))
            except Exception:  # noqa: BLE001
                d["sa_skoru"] = None
                d["np_skoru"] = None
            d["filtre_etiketleri"] = FL.etiket_ozeti(d)
        else:
            # A69: kullanici bu etiketleri istemedi. Kolonlar OLUSUYOR ama
            # bos; etiket satiri "KAPATILDI" diyor ki tabloda bos bir hucre
            # "temiz" diye okunmasin.
            for _k in ("pains", "brenk", "nih", "ghose_ok", "muegge_ok",
                       "sa_skoru", "np_skoru"):
                d[_k] = None
            d["filtre_etiketleri"] = T.KAPATILDI
        rows.append(d)
    props = pd.DataFrame(rows, index=df.index)
    if "MW" not in props.columns:
        raise RuntimeError(
            "Hicbir molekul icin tanimlayici hesaplanamadi — girdi SMILES'lerini "
            "kontrol et (interim/cmnpd_standardized.csv).")
    return pd.concat([df.reset_index(drop=True), props.reset_index(drop=True)], axis=1)


# ---------------------------------------------------------------------------
# 2. Açık kaynaklı BBB sınıflandırıcısı
# ---------------------------------------------------------------------------
def load_bbb_dataset() -> Tuple[pd.DataFrame, str]:
    """B3DB (tercih) veya MoleculeNet BBBP; indirip standartlaştırır."""
    cache = config.INTERIM_DIR / "bbb_training_set.csv"
    src_json = config.INTERIM_DIR / "bbb_source.json"
    if cache.exists():
        name = "onbellek"
        if src_json.exists():
            name = str(json.loads(src_json.read_text(encoding="utf-8")).get("source", name))
        return pd.read_csv(cache), name

    source = None
    frame: Optional[pd.DataFrame] = None
    for url in config.B3DB_URLS:
        try:
            txt = C.fetch_text(url)
            raw = pd.read_csv(io.StringIO(txt), sep="\t", low_memory=False)
            smi_col = C.pick_column(raw.columns, ["smiles", "canonicalsmiles"])
            lab_col = None
            for cand in raw.columns:
                if "bbb" in str(cand).lower():
                    lab_col = cand
                    break
            if smi_col and lab_col:
                frame = pd.DataFrame({
                    "raw_smiles": raw[smi_col].astype(str),
                    "label": raw[lab_col].astype(str).str.upper().map(
                        lambda v: 1 if "BBB+" in v or v.strip() in ("1", "1.0", "P") else 0),
                })
                source = f"B3DB ({url.rsplit('/', 1)[-1]})"
                break
        except Exception as exc:  # noqa: BLE001
            print(f"    [uyari] B3DB indirilemedi ({type(exc).__name__}): {url}")

    if frame is None:
        try:
            txt = C.fetch_text(config.BBBP_FALLBACK_URL)
            raw = pd.read_csv(io.StringIO(txt))
            frame = pd.DataFrame({
                "raw_smiles": raw["smiles"].astype(str),
                "label": pd.to_numeric(raw["p_np"], errors="coerce").fillna(0).astype(int),
            })
            source = "MoleculeNet BBBP"
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(
                "BBB egitim veri seti indirilemedi (B3DB ve BBBP). "
                "Internet yoksa config.USE_ML_BBB = False yaparak yalnizca "
                f"kural tabanli elemeyle devam edebilirsin. Hata: {exc}"
            ) from exc

    frame["smiles"] = frame["raw_smiles"].map(C.standardize_smiles)
    frame = frame[frame["smiles"].notna()].drop_duplicates("smiles")
    frame = frame[["smiles", "label"]].reset_index(drop=True)
    if len(frame) < config.BBB_MIN_TRAIN_ROWS:
        C.warn(f"BBB egitim seti cok kucuk ({len(frame)} molekul < "
               f"{config.BBB_MIN_TRAIN_ROWS}); kaynak '{source}'. Model zayif "
               f"olacak, model kartina not dusuluyor.")
    frame.to_csv(cache, index=False)
    (config.INTERIM_DIR / "bbb_source.json").write_text(
        json.dumps({"source": source}), encoding="utf-8")
    return frame, source or "bilinmiyor"


def _kart_guncel(kart: Dict[str, Any]) -> bool:
    """Diskteki BBB karti BUGUNKU surumle mi yazilmis? (A44/A48)

    Alani OLMAYAN kart 1 sayiliyor: surum alani 23 Aralik 2026'da eklendi.
    "Yok" ile "guncel" ayni sayilsaydi eski kartlar sonsuza kadar guncel
    gorunurdu -- duzeltmenin onlemek icin kondugu seyin ta kendisi.
    """
    try:
        return int(kart.get("kart_surumu", 1)) == int(config.BBB_KART_SURUMU)
    except (TypeError, ValueError):
        return False


def _celiski_olc(X, y, test_idx) -> Dict[str, Any]:
    """Ayni girdi satirina dusup ZIT etiket tasiyan molekulleri say.

    NEDEN OLCULUYOR (A44, 23 Aralik 2026). B3DB stereoizomerleri ve E/Z
    izomerlerini ayri satir sayip farkli BBB etiketi veriyor; modelin
    girdisi (Morgan sayim parmak izi, kiralite kapali) ise bunlari ayirt
    edemiyor. Yani ayni girdiye zit iki dogru cevap var. Bu bir olcum
    hatasi degil, bir TEMSIL eksikligi: modelin girdisi, veri kaynaginin
    anlamli saydigi bir bilgiyi gormuyor.

    ETKI TERS YONDE: celiskili satirlar skoru SISIRMEZ, dusururler --
    model ikisini birden dogru bilemez. Bu yuzden burada hesaplanan sey
    bir "tavan": model ne kadar iyi olursa olsun test setinde asamayacagi
    dogruluk. Sayfanin bu tavani yazmasi gerekiyor, yoksa okuyan %91'lik
    bir skoru %100'e giden yolun ortasi sanir.

    Satirlar HASLENEREK gruplaniyor (np.unique(axis=0) degil): 7 742 x
    2 056'lik matriste satir siralamak gereksiz pahali, hash O(n).
    """
    import hashlib
    from collections import defaultdict

    gruplar: Dict[bytes, list] = defaultdict(list)
    for i in range(X.shape[0]):
        anahtar = hashlib.blake2b(X[i].tobytes(), digest_size=16).digest()
        gruplar[anahtar].append(i)

    test_kume = set(int(i) for i in test_idx)
    n_cakisan = n_celiskili_molekul = n_celiskili_grup = 0
    test_celiskili = test_kacinilmaz = 0
    for uyeler in gruplar.values():
        if len(uyeler) > 1:
            n_cakisan += len(uyeler)
        etiketler = [int(y[i]) for i in uyeler]
        if len(set(etiketler)) < 2:
            continue
        n_celiskili_grup += 1
        n_celiskili_molekul += len(uyeler)
        # Tavan YALNIZCA test setinden hesaplaniyor: ROC-AUC de orada
        # olculuyor, ikisi ayni kumeden konusmali.
        t_uyeler = [i for i in uyeler if i in test_kume]
        if len(t_uyeler) > 1:
            t_etiket = [int(y[i]) for i in t_uyeler]
            if len(set(t_etiket)) > 1:
                test_celiskili += len(t_uyeler)
                # En iyi model her grupta COGUNLUGU secer; azinlik
                # kacinilmaz yanlistir.
                test_kacinilmaz += min(t_etiket.count(0), t_etiket.count(1))
    n = int(X.shape[0])
    n_test = len(test_kume)
    return {
        "n_benzersiz_girdi": len(gruplar),
        "n_cakisan": n_cakisan,
        "yuzde_cakisan": round(100.0 * n_cakisan / n, 2) if n else None,
        "n_celiskili_grup": n_celiskili_grup,
        "n_celiskili_molekul": n_celiskili_molekul,
        "yuzde_celiskili": (round(100.0 * n_celiskili_molekul / n, 2)
                            if n else None),
        "test_celiskili": test_celiskili,
        "test_kacinilmaz_yanlis": test_kacinilmaz,
        "tavan_dogruluk": (round(1.0 - test_kacinilmaz / n_test, 4)
                           if n_test else None),
        "sebep": ("B3DB stereoizomerleri ve E/Z izomerlerini ayri satir "
                  "sayiyor; Morgan parmak izi (kiralite kapali) onlari "
                  "ayirt edemiyor"),
    }


def _celiski_coz(X, y) -> Tuple[Any, Any, Dict[str, Any]]:
    """Ayni girdiye ZIT etiket tasiyan gruplari coz (A53).

    POLITIKA (olculerek secildi, 23 Aralik 2026). A53'te onerilen yol
    "cogunluk etiketiyle birlestir"di. Uygulamadan once sayildi ve o yol
    TEK BASINA calismiyor: 131 celiskili grubun **66'si BERABERE**
    (60'i tam 1-1, yani bir molekul 0, bir molekul 1). Berabere bir grupta
    cogunluk yoktur; etiket secmek etiket UYDURMAK olur. O yuzden politika
    melez ve iki parcasi da acikca kartta yaziyor:

      * cogunlugu OLAN grup (65 grup)  -> azinliktaki molekuller cogunluk
        etiketine cekiliyor (76 molekul yeniden etiketlendi)
      * BERABERE grup (66 grup)        -> grup butunuyle DUSURULUYOR
        (150 molekul), cunku dogru etiket bilinmiyor

    NEDEN DUSURMEK, "oldugu gibi birakmak" DEGIL: ayni girdiye zit iki
    cevap, modelin ogrenmesi gereken seyi ogrenilemez kiliyor. Birakilsa
    model o satirlarda zorunlu olarak yaniliyor ve bu yanlis, modelin
    kendi basarisizligi gibi okunuyordu.

    NEDEN HEPSINI TEK SATIRA INDIRMEK DEGIL: veride 5 250 molekul bir
    baskasiyla ayni girdi satirini paylasiyor ama coGu CELISKILI DEGIL
    (ayni girdi, ayni etiket). Onlari tek satira indirmek, parmak izinin
    ayirt edemedigi AYRI molekulleri silmek olurdu -- bu baska bir karar
    ve veriyi 7 742'den 3 975'e dusururdu. Burada yalnizca CELISKI
    kaldiriliyor.

    Donen: (tutulacak maske, duzeltilmis etiketler, rapor).
    """
    import hashlib
    from collections import Counter, defaultdict

    import numpy as _np

    gruplar: Dict[bytes, list] = defaultdict(list)
    for i in range(X.shape[0]):
        anahtar = hashlib.blake2b(X[i].tobytes(), digest_size=16).digest()
        gruplar[anahtar].append(i)

    yeni_y = _np.array(y, copy=True)
    tut = _np.ones(X.shape[0], dtype=bool)
    n_cog = n_etiket = n_ber = n_dusen = 0
    for uyeler in gruplar.values():
        sayim = Counter(int(y[i]) for i in uyeler)
        if len(sayim) < 2:
            continue
        if sayim[0] == sayim[1]:
            n_ber += 1
            n_dusen += len(uyeler)
            for i in uyeler:
                tut[i] = False
            continue
        n_cog += 1
        kazanan = 0 if sayim[0] > sayim[1] else 1
        for i in uyeler:
            if int(y[i]) != kazanan:
                yeni_y[i] = kazanan
                n_etiket += 1
    rapor = {
        "politika": ("cogunlugu olan grupta azinlik YENIDEN ETIKETLENDI; "
                     "berabere grup DUSURULDU"),
        "n_grup_cogunluk": n_cog,
        "n_yeniden_etiketlenen": n_etiket,
        "n_grup_berabere": n_ber,
        "n_dusen_molekul": n_dusen,
        "n_once": int(X.shape[0]),
        "n_sonra": int(tut.sum()),
    }
    return tut, yeni_y, rapor


def train_bbb_model(force: bool = False) -> Tuple[Any, Dict[str, Any]]:
    import joblib
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                                 matthews_corrcoef, roc_auc_score)

    if BBB_MODEL_PATH.exists() and BBB_CARD_PATH.exists() and not force:
        card = json.loads(BBB_CARD_PATH.read_text(encoding="utf-8"))
        if _kart_guncel(card):
            print("    (onbellek) egitilmis BBB modeli yuklendi")
            C.check("BBB egitim kaynagi", card.get("source"))
            C.check("BBB test ROC-AUC (iskelet bolme)",
                    card.get("test_roc_auc"))
            return joblib.load(BBB_MODEL_PATH), card
        # SESSIZCE kullanmak yasak: eski kart sayfaya eksik kunye yazar.
        C.warn(f"BBB model karti ESKI (surum "
               f"{card.get('kart_surumu', 1)}, beklenen "
               f"{config.BBB_KART_SURUMU}); model YENIDEN egitiliyor.")

    data, source = load_bbb_dataset()
    C.check("BBB egitim veri seti", source)
    C.check("BBB egitim molekul sayisi", len(data))
    C.check("BBB+ / BBB- dagilimi",
            f"{int(data['label'].sum())} / {int((1 - data['label']).sum())}")

    # SIRA DEGISTI (A53): ozellikler BOLMEDEN ONCE hesaplaniyor, cunku
    # celiski ancak girdi satirlari uzerinden gorulebiliyor ve cozum satir
    # DUSUREBILIYOR. Bolme, veri temizlendikten sonra yapilmali; yoksa
    # bolme dusen satirlari da sayar.
    X, bad = C.morgan_features(data["smiles"].tolist())
    y = data["label"].to_numpy()

    # CELISKI COZUMU (A53). Arat 23 Aralik'ta "onerdigini yap" dedi; onerilen
    # yol "cogunluk etiketiyle birlestir"di ve olculdu ki tek basina
    # calismiyor (131 grubun 66'si berabere). Melez politika uygulaniyor ve
    # her iki parcasi da kartta sayiyla yaziyor -- sessiz temizlik YASAK.
    celiski_once = _celiski_olc(X, y, range(len(y)))
    _tut, y, _coz = _celiski_coz(X, y)
    if _coz["n_dusen_molekul"] or _coz["n_yeniden_etiketlenen"]:
        C.check("BBB celiskili grup: cogunluk / berabere",
                f"{_coz['n_grup_cogunluk']} / {_coz['n_grup_berabere']}")
        C.check("BBB yeniden etiketlenen molekul",
                _coz["n_yeniden_etiketlenen"])
        C.warn(f"BBB: berabere kalan {_coz['n_grup_berabere']} grup "
               f"({_coz['n_dusen_molekul']} molekul) egitimden DUSURULDU; "
               "dogru etiketleri bilinmiyor. Sayilar model kartinda.")
    if not _tut.all():
        data = data.loc[_tut].reset_index(drop=True)
        X = X[_tut]
        y = y[_tut]
    C.check("BBB egitim molekulu (celiski cozumunden sonra)", len(data))

    # NOT: C.scaffold_split'teki esik hatasi duzeltildi; sizes=(0.8, 0.0, 0.2)
    # ile artik esik max(0.0, 0.2)*n/2 = 0.1n oluyor, yani "balanced" davranis
    # gercekten calisiyor (eskiden esik 0 ciktigi icin dengeleme yoktu).
    tr, va, te = C.scaffold_split(data["smiles"].tolist(), sizes=(0.8, 0.0, 0.2))
    tr = tr + va
    if len(tr) < 50 or len(te) < 20:
        raise RuntimeError(
            f"BBB bolmesi kullanilamaz (train={len(tr)}, test={len(te)}). "
            "Egitim veri seti cok kucuk veya iskelet cesitliligi yetersiz.")
    if len(set(y[te].tolist())) < 2:
        raise RuntimeError(
            "BBB test seti tek sinifli; ROC-AUC tanimsiz. Iskelet bolmesi "
            "sinif dengesini bozdu — farkli bir tohum/veri seti gerekir.")
    clf = RandomForestClassifier(
        n_estimators=500, min_samples_leaf=2, class_weight="balanced",
        n_jobs=-1, random_state=config.RANDOM_SEED)
    clf.fit(X[tr], y[tr])
    p = clf.predict_proba(X[te])[:, 1]
    pred = (p >= 0.5).astype(int)
    celiski = _celiski_olc(X, y, te)
    import admet_modelleri as _AM
    _smi = data["smiles"].astype(str).tolist()
    card = {
        "kart_surumu": int(config.BBB_KART_SURUMU),
        "source": source,
        "n_total": int(len(data)),
        "n_train": len(tr), "n_test": len(te),
        "split": "scaffold (Bemis-Murcko), 80/20",
        "features": "Morgan count FP (r=2, 2048) + 8 fizikokimyasal tanimlayici",
        "model": "RandomForestClassifier(n_estimators=500, class_weight=balanced)",
        "test_roc_auc": round(float(roc_auc_score(y[te], p)), 4),
        "test_accuracy": round(float(accuracy_score(y[te], pred)), 4),
        "test_balanced_accuracy": round(float(balanced_accuracy_score(y[te], pred)), 4),
        "test_mcc": round(float(matthews_corrcoef(y[te], pred)), 4),
        "n_invalid_smiles": len(bad),
        "threshold": config.BBB_PROB_THRESHOLD,
        # CELISKI ve TAVAN: sayfanin skoru dogru okuyabilmesi icin gereken
        # baglam. HER KOSUMDA yeniden olculuyor, sabit yazilmiyor.
        # UC alan birden duruyor, cunku "once ne vardi / ne yapildi / sonra
        # ne kaldi" ucu birden bilinmeden sayilar yanlis okunur: cozumden
        # sonra tavan %100 cikiyor ve bu, MODELIN iyilesmesi DEGIL.
        "celiski_once": celiski_once,
        "celiski_cozumu": _coz,
        "celiski": celiski,
        # A67 (27 Aralik 2026): yakinlik esiginin OLCULMUS karsiligi.
        # Sayfa "0,30'un alti egitim kimyasinin disinda sayilir ve bu sinir
        # uydurulmadi, olculdu" diyordu, ama dayanak olarak yalnizca egitim
        # setinin kendi ici yakinligini gosteriyordu. Bu alan esigin HATAYA
        # karsilik geldigini (ya da gelmedigini) her kosumda olcuyor.
        # Hesabi yapan islev ADMET tarafiyla AYNI (iki yere yazilsaydi biri
        # degisince ikisi farkli sey olcerdi); esik de oradan geliyor.
        "uygulanabilirlik_esigi_tanimoto": _AM.UZAK_TANIMOTO,
        "uygulanabilirlik_basarisi": _AM.esik_basarisi(
            [_smi[i] for i in tr], [_smi[i] for i in te], y[te], p),
        "warning": (None if len(data) >= config.BBB_MIN_TRAIN_ROWS else
                    f"egitim seti kucuk ({len(data)} molekul) - model zayif"),
    }
    joblib.dump(clf, BBB_MODEL_PATH)
    BBB_CARD_PATH.write_text(json.dumps(card, indent=2), encoding="utf-8")
    C.check("BBB test ROC-AUC (iskelet bolme)", card["test_roc_auc"],
            ok=card["test_roc_auc"] >= 0.70)
    C.check("BBB test dengeli dogruluk", card["test_balanced_accuracy"])
    C.check("BBB test MCC", card["test_mcc"])
    # A67: esigin iki yanindaki basari YAN YANA. Tek bir ROC-AUC sayisi,
    # modelin tanimadigi kimyada da o kadar iyi oldugu izlenimini verir.
    _ub = card.get("uygulanabilirlik_basarisi") or {}
    _alt = (_ub.get("esik_alti") or {}).get("roc_auc")
    _ust = (_ub.get("esik_ustu") or {}).get("roc_auc")
    if _alt is not None and _ust is not None:
        C.check("BBB ROC-AUC: egitim kimyasinin DISINDA / icinde",
                f"{_alt} / {_ust} (yakinlik esigi {_AM.UZAK_TANIMOTO})",
                ok=_alt <= _ust)
    else:
        C.check("BBB esik alti/ustu ROC-AUC",
                "olculemedi: "
                + str((_ub.get("esik_alti") or {}).get("sebep")
                      or (_ub.get("esik_ustu") or {}).get("sebep")
                      or _ub.get("durum") or "sebep yazilmadi"))
    C.check("BBB ayni girdiye ZIT etiket tasiyan molekul",
            f"{celiski['n_celiskili_molekul']} / {len(data)} "
            f"(%{celiski['yuzde_celiskili']})")
    C.check("BBB test setinde ulasilabilir en iyi dogruluk (TAVAN)",
            celiski["tavan_dogruluk"])
    C.check("model kaydedildi", BBB_MODEL_PATH.name)
    return clf, card


def predict_bbb(clf, smiles: List[str]) -> np.ndarray:
    X, _ = C.morgan_features(smiles)
    return clf.predict_proba(X)[:, 1]


# ---------------------------------------------------------------------------
# 3. Harici ADMET katmanı (SwissADME / ADMETlab 3.0)
# ---------------------------------------------------------------------------
def merge_external_admet(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    ext = pd.read_csv(path)
    smi_col = C.pick_column(ext.columns, C.SMILES_COL_CANDIDATES)
    if smi_col is None:
        raise ValueError(f"{path.name} icinde SMILES kolonu yok. Kolonlar: {list(ext.columns)[:20]}")
    ext["_std"] = ext[smi_col].astype(str).map(C.standardize_smiles)
    ext = ext[ext["_std"].notna()].drop_duplicates("_std")
    keep = [c for c in ext.columns if c not in ("_std", smi_col)]
    # DÜZELTME: keep boşsa eski kod keep[0] ile IndexError veriyordu
    if not keep:
        C.warn(f"{path.name} icinde SMILES disinda hic kolon yok; harici ADMET "
               f"katmani atlandi.")
        return df
    ext = ext[["_std"] + keep].rename(columns={c: f"ext_{c}" for c in keep})
    merged = df.merge(ext, left_on="smiles", right_on="_std", how="left").drop(columns=["_std"])
    n_match = int(merged[f"ext_{keep[0]}"].notna().sum())
    C.check("harici ADMET eslesen molekul", n_match, ok=n_match > 0)
    C.check("harici ADMET kolonu", len(keep))
    if n_match == 0:
        C.warn("harici ADMET dosyasindan hicbir molekul eslesmedi "
               "(kanonik SMILES uyusmuyor olabilir)")
    return merged


# ---------------------------------------------------------------------------
# 4. Grafikler
# ---------------------------------------------------------------------------
def plot_properties(df: pd.DataFrame, passed_mask: pd.Series) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    panels = [("MW", "Molekül ağırlığı (Da)", config.BBB_RULES["mw_max"]),
              ("cLogP", "cLogP", config.BBB_RULES["clogp_max"]),
              ("TPSA", "TPSA (Å²)", config.BBB_RULES["tpsa_max"]),
              ("HBD", "H-bağ vericisi", config.BBB_RULES["hbd_max"]),
              ("RotB", "Dönebilen bağ", config.BBB_RULES["rotb_max"]),
              ("cns_mpo4_norm", "CNS MPO (4p, normalize)", None)]
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    for ax, (col, label, cut) in zip(axes.ravel(), panels):
        if col not in df:
            ax.axis("off")
            continue
        ax.hist(df[col].dropna(), bins=40, color="#9fb6cd", label="tümü")
        ax.hist(df.loc[passed_mask, col].dropna(), bins=40, color="#1f4e79", label="filtreyi geçen")
        if cut is not None:
            ax.axvline(cut, color="crimson", ls="--", lw=1.2, label=f"sınır {cut:g}")
        ax.set_xlabel(label)
        ax.set_ylabel("molekül sayısı")
        ax.legend(fontsize=7)
    fig.suptitle("CMNPD denizel doğal ürünleri — BBB/ADMET özellik dağılımı", fontsize=13)
    fig.tight_layout()
    C.save_fig(fig, "02_bbb_properties.png")


def plot_funnel(funnel: List[Tuple[str, int]],
                kapi_adi: Optional[str] = None) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    labels = [f[0] for f in funnel]
    values = [f[1] for f in funnel]
    fig, ax = plt.subplots(figsize=(9, 0.6 * len(labels) + 2))
    ax.barh(range(len(labels)), values, color="#1f4e79")
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("kalan molekül sayısı")
    for i, v in enumerate(values):
        ax.text(v, i, f" {v}", va="center", fontsize=9)
    ax.set_title(f"AŞAMA 2 — ADMET eleme hunisi ({config.HEDEF.ad}, "
                 f"{kapi_adi or config.kapi_adi()})")
    fig.tight_layout()
    C.save_fig(fig, "02_bbb_funnel.png")


# ---------------------------------------------------------------------------
def tamamlama_plani(n_gecen: int, n_yedek: int, bbb_min_keep: int,
                    top_n_min: int, smoke_n: Any = None) -> Tuple[int, int]:
    """Guvenlik agi plani. Doner: (esik, eklenecek_molekul_sayisi).

    `eklenecek` 0 ise tamamlama HIC calismaz, yani kapinin karari aynen
    korunur.

    NEDEN BOYLE: `BBB_MIN_KEEP = 300` eskiden bir HEDEF gibi
    kullaniliyordu; olculen hali 200 girdi -> kural 139 -> ML BBB 105 ->
    tamamlama 200, yani gecis %100 olup ROC-AUC 0.9125'lik modelin isi
    tamamen cope gidiyordu. Tamamlamanin gercek amaci AŞAMA 3'u bos
    CSV'den korumak; asagi akista gercekten gereken sayi `TOP_N_MIN`.
    AŞAMA 3 modelini ChEMBL ile egitir, BU molekullerle degil, bu yuzden
    hayatta kalan sayisi model kalitesini etkilemez. Artik BBB_MIN_KEEP
    bir TAVAN, hedef degil.

    Saf fonksiyon: dosya okumaz, ekrana basmaz (bkz. tests/test_defter.py).
    """
    esik = int(smoke_n) if smoke_n else int(min(bbb_min_keep, top_n_min))
    eklenecek = int(max(0, min(esik - int(n_gecen), int(n_yedek))))
    return esik, eklenecek


def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 2: BBB/ADMET on elemesi")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--external-admet", type=str, default=None,
                    help="SwissADME / ADMETlab 3.0 CSV dosyasi (istege bagli katman)")
    ap.add_argument("--no-ml-bbb", action="store_true", help="sadece kural tabanli eleme")
    ap.add_argument("--retrain-bbb", action="store_true")
    # P-gp (A22) ve hERG (A23) etiketleri. Varsayilan ACIK; kapatmak
    # isteyen icin bayrak var, cunku ilk kosumda ChEMBL'den veri iniyor
    # (olculen: P-gp ~1 dk, hERG ~4 dk) ve her kullanicinin beklemek
    # istemeyebilecegi bir sure bu.
    ap.add_argument("--no-admet-etiket", action="store_true",
                    help="P-gp ve hERG etiketlerini hesaplama")
    # --- A69: KULLANICININ TEST SECIMI ---------------------------------
    # Uc bayrak da ISTEGE BAGLI ve varsayilanlari BUGUNKU DAVRANIS. Hicbiri
    # verilmezse asama 2 eskisi gibi kosar; eski komutlar aynen calisir.
    ap.add_argument("--kapi", choices=sorted(T.KAPI_SECENEKLERI),
                    default=T.KAPI_KATALOG,
                    help="on eleme kapisi: katalog (hedefin kendi kapisi), "
                         "bbb, ilac_benzeri ya da yok (eleme yapma)")
    ap.add_argument("--admet-uc", dest="admet_uc", type=str, default=None,
                    metavar="AD,AD,...",
                    help="yalnizca bu ADMET uc noktalari hesaplansin; "
                         "'yok' = hicbiri, verilmezse hepsi")
    ap.add_argument("--ilac-benzerligi-yok", dest="ilac_benzerligi_yok",
                    action="store_true",
                    help="Ghose/Muegge/PAINS/Brenk/NIH/SA/NP etiketlerini "
                         "hesaplama (hicbiri ELEME yapmiyordu)")
    ap.add_argument("--retrain-admet-etiket", action="store_true",
                    help="P-gp/hERG modellerini yeniden indir ve egit")
    ap.add_argument("--prob-threshold", type=float, default=config.BBB_PROB_THRESHOLD)
    ap.add_argument("--no-embed", action="store_true", help="SDF/3B konformer uretmeyi atla")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    config.ensure_dirs()
    C.set_seeds()
    C.get_logger(STAGE)
    C.banner("ASAMA 2 | ADMET ON ELEMESI (DOCKING ONCESI)")
    print(f"  Hedef : {C.hedef_satiri()}")

    # --- A69: BU KOSUMDA HANGI TESTLER YAPILACAK ------------------------
    # Secim TEK YERDEN (src/testler.py) cozuluyor: sayfa, isci ve bu asama
    # ayni kaydi okuyor. `--no-admet-etiket` eski bayragi korunuyor ve
    # "hicbiri" anlamina geliyor; iki bayrak celisirse KAPATAN kazanir.
    secim = {
        "kapi": args.kapi,
        "admet": T.admet_secimi_ayristir(args.admet_uc, args.no_admet_etiket),
        "ilac_benzerligi": not args.ilac_benzerligi_yok,
    }
    kapi_mod = T.uygulanan_kapi(secim, bool(config.BBB_GEREKLI))
    kapi_adi_uygulanan = config.kapi_adi_modla(kapi_mod)
    print(f"  Kapi  : {kapi_adi_uygulanan}  |  birlesik skor: "
          f"{config.birlesik_skor_adi()}")
    # A3: kapinin NEDEN o kapi oldugu kosumun en basinda yaziyor. Eskiden
    # yalnizca kapinin ADI yazardi; amac beyin tumoru oldugu icin CNS
    # olmayan bir hedefte bu, unutulmus bir ayar gibi gorunuyordu.
    print(f"  Neden : {config.kapi_gerekcesi()}")
    if config.kapi_kaynagi():
        print(f"  Kaynak: {config.kapi_kaynagi()}")
    # SESSIZ AYAR OLMAZ: kullanici varsayilandan ayrildiysa kosumun en
    # basinda, gunlukte yaziyor. Yoksa gunluge sonradan bakan kisi
    # sayilari varsayilan ayarin sayilari sanir.
    kapali_satirlar = T.kapali_ozeti(secim, bool(config.BBB_GEREKLI))
    if kapali_satirlar:
        print("  !! BU KOSUMDA VARSAYILANDAN AYRILAN AYARLAR VAR:")
        for _s in kapali_satirlar:
            print(f"     - {_s}")

    # BBB_MODEL_PATH / BBB_CARD_PATH modül düzeyinde, config import anındaki
    # MODELS_DIR'e göre hesaplanmıştı; --hedef bayrağı dizinleri değiştirdiği
    # için yeniden bağlanmaları gerekiyor (yoksa model yanlış hedefin
    # klasörüne yazılır).
    global BBB_MODEL_PATH, BBB_CARD_PATH
    BBB_MODEL_PATH = config.MODELS_DIR / "bbb_rf.joblib"
    BBB_CARD_PATH = config.MODELS_DIR / "bbb_model_card.json"

    src = config.INTERIM_DIR / "cmnpd_standardized.csv"
    if not src.exists():
        raise FileNotFoundError(f"{src} yok. Once 'python src/01_data_prep.py' calistir.")
    df = pd.read_csv(src)
    if args.smoke:
        df = df.head(config.SMOKE["max_cmnpd"])
    C.check("girdi molekul sayisi", len(df))
    df["is_control"] = 0

    # ---- DÜZELTME (kritik): pozitif kontrolü de ADMET tablosuna kat ----------
    # Aşama 6'da konsensüs, bileşen Z-skorlarının AĞIRLIKLI ORTALAMASI.
    # Erlotinib kontrolünün ADMET tablosunda satırı olmadığı için bbb_composite,
    # bbb_prob ve cns_mpo4_norm'u NaN kalıyordu; yani kontrol 2 bileşenle,
    # adaylar 5 bileşenle skorlanıyordu. "Erlotinib'in konsensüs sırası"
    # (README'nin pozitif kontrol kalibrasyonu) bu yüzden kıyaslanamazdı.
    # Kontrol artık adaylarla AYNI kod yolundan geçiyor, ama filtre çıktısına
    # (yani Aşama 3'ün aday havuzuna) GİRMİYOR.
    # Pozitif kontrol hedefe göre belirlenir: hedef tanımında SMILES varsa o
    # (EGFR'de Erlotinib), yoksa PDB yapısının KO-KRİSTAL LİGANDI — o yapının
    # doğrulanmış bağlayıcısı olduğu için en savunulabilir kontroldür.
    kontrol_smi = config.kontrol_smiles()
    if kontrol_smi is None:
        try:
            C.step("0) Hedef cozumleme (ko-kristal ligand = pozitif kontrol)")
            C.hedef_cozumle()
            kontrol_smi = config.kontrol_smiles()
        except Exception as exc:  # noqa: BLE001
            C.warn(f"hedef cozumlenemedi ({type(exc).__name__}: "
                   f"{str(exc)[:160]})")
    kontrol_ad = config.kontrol_adi()
    ctrl_std = C.standardize_smiles(kontrol_smi) if kontrol_smi else None
    if kontrol_smi and ctrl_std is None:
        raise RuntimeError(
            f"pozitif kontrol SMILES'i standartlastirilamadi: {kontrol_smi!r}")
    if ctrl_std is None:
        # Kontrol UYDURULMAZ. Yok ise yok olduğu yazılır: AŞAMA 6'daki
        # "kontrolün sırası" kalibrasyonu bu koşumda yapılamaz.
        C.warn("POZITIF KONTROL YOK: hedef taniminda kontrol_smiles verilmedi "
               "ve ko-kristal liganddan turetilemedi. Asama 6 kalibrasyonu "
               "(kontrolun siralamasi) bu kosumda YAPILAMAZ.")
    elif (df["smiles"].astype(str) == ctrl_std).any():
        C.warn(f"{kontrol_ad} kutuphanede de var; kontrol satiri ayrica "
               "eklenmiyor")
    else:
        df = pd.concat([df, pd.DataFrame([{
            "cmnpd_id": kontrol_ad,
            "source_name": f"{kontrol_ad} (pozitif kontrol, kutuphane disi)",
            "smiles": ctrl_std,
            "scaffold": C.murcko_scaffold(ctrl_std),
            "raw_smiles": kontrol_smi,
            "is_control": 1,
        }])], ignore_index=True)
        C.check("pozitif kontrol eklendi", kontrol_ad)

    C.step("1) Fizikokimyasal tanimlayicilar + CNS MPO + kurallar")
    df = compute_properties(df, ilac_benzerligi=secim["ilac_benzerligi"])
    df = df[df["MW"].notna()].reset_index(drop=True)
    C.check("tanimlayici hesaplanan molekul", len(df))
    C.check("MW medyan / 90. yuzdelik",
            f"{df['MW'].median():.1f} / {df['MW'].quantile(0.9):.1f}")
    C.check("TPSA medyan / 90. yuzdelik",
            f"{df['TPSA'].median():.1f} / {df['TPSA'].quantile(0.9):.1f}")
    C.check("cLogP medyan", f"{df['cLogP'].median():.2f}")
    C.check("Lipinski uyumlu (<=1 ihlal)", f"{int(df['lipinski_ok'].sum())} / {len(df)}")
    C.check("Veber uyumlu", f"{int(df['veber_ok'].sum())} / {len(df)}")
    C.check("BBB kural kapisini gecen", f"{int(df['bbb_rule_ok'].sum())} / {len(df)}")
    C.check("ilac-benzerligi kapisini gecen",
            f"{int(df['ilac_benzeri_ok'].sum())} / {len(df)}")
    C.check("UYGULANAN kapi", kapi_adi_uygulanan)

    # ---- ETIKET FILTRELERI: HICBIRI ELEMEZ -------------------------------
    # Olculdu (4268 molekullük gercek kutuphane, 18 Aralik 2026): Brenk
    # molekullerin %89.4'unu, NIH %44'unu isaretliyor. Bunlar eleme olarak
    # kullanilsa denizel kutuphane biterdi. Karar ve kaynaklar:
    # src/filtreler.py; karar tablosu: DUZELTILECEKLER.md A2-T.
    if not secim["ilac_benzerligi"]:
        # A69: kullanici bu grubu kapatti. SESSIZ GECILMIYOR -- bos bir
        # bolum, "hesaplandi, hepsi temiz" diye okunabilirdi.
        C.check("ilac benzerligi etiketleri",
                "KAPATILDI (kullanici istemedi); hicbiri zaten ELEME "
                "yapmiyordu, yalnizca tablodaki etiketler eksildi")
    print("    --- etiket filtreleri (ELEMEZ, yalnizca isaretler) ---"
          if secim["ilac_benzerligi"] else
          "    --- etiket filtreleri KAPALI ---")
    if secim["ilac_benzerligi"]:
        for _kol, _ad in (("ghose_ok", "Ghose uyumlu"),
                          ("muegge_ok", "Muegge uyumlu")):
            if _kol in df.columns:
                _gecen = int(df[_kol].fillna(False).astype(bool).sum())
                _bilinmeyen = int(df[_kol].isna().sum())
                C.check(f"    {_ad}", f"{_gecen} / {len(df)}"
                        + (f"  ({_bilinmeyen} hesaplanamadi)" if _bilinmeyen else ""))
        for _kol, _ad in (("pains", "PAINS"), ("brenk", "Brenk"), ("nih", "NIH")):
            if _kol in df.columns:
                _s = pd.to_numeric(df[_kol], errors="coerce")
                # -1 = HESAPLANAMADI; 0 ile karistirilmamali.
                C.check(f"    {_ad} uyarisi olan", f"{int((_s > 0).sum())} / {len(df)}"
                        + (f"  ({int((_s < 0).sum())} hesaplanamadi)"
                           if int((_s < 0).sum()) else ""))
        for _kol, _ad in (("sa_skoru", "SA skoru (sentez zorlugu) medyan"),
                          ("np_skoru", "NP skoru (dogal urun benzerligi) medyan")):
            if _kol in df.columns:
                _s = pd.to_numeric(df[_kol], errors="coerce")
                if _s.notna().any():
                    C.check(f"    {_ad}", f"{_s.median():.2f}")
                else:
                    C.check(f"    {_ad}", "HESAPLANAMADI", ok=False)
        print("    (bu satirlarin HICBIRI molekul elemedi; eleyen tek kapi "
              f"yukarida: {kapi_adi_uygulanan})")

    # ML BBB modeli yalnızca CNS hedeflerinde eğitilir: beyin dışı bir hedef
    # için BBB olasılığı bir eleme ölçütü DEĞİLDİR, model indirip eğitmek de
    # boş maliyettir.
    use_ml = config.USE_ML_BBB and not args.no_ml_bbb and config.BBB_GEREKLI
    if config.USE_ML_BBB and not args.no_ml_bbb and not config.BBB_GEREKLI:
        print(f"    (ML BBB modeli egitilmedi: hedef '{config.HEDEF.ad}' CNS "
              "hedefi degil; BBB gecirgenligi bu hedef icin eleme olcutu "
              "degil)")
    bbb_card: Dict[str, Any] = {}
    bbb_uygulanabilirlik: Dict[str, Any] = {}
    if use_ml:
        C.step("2) Acik kaynakli BBB gecirgenlik modeli (B3DB/BBBP + RF)")
        # PAYLASILAN ONBELLEK — bu grup HEDEFTEN TAMAMEN BAGIMSIZ. Model
        # kan-beyin bariyerini ogreniyor, proteini degil; bu yuzden EGFR
        # alaninda egitilen model VEGFR2 alaninda da gecerli ve girdi
        # hedefler ARASINDA da paylasiliyor. Dosyalar kopyalaninca
        # load_bbb_dataset ve train_bbb_model kendi "dosya var mi"
        # yollarindan gidiyor: asama mantigi degismiyor.
        if not args.retrain_bbb:
            OB.getir_bildir("bbb")
        try:
            clf, bbb_card = train_bbb_model(force=args.retrain_bbb)
            OB.yayinla_bildir("bbb", notlar={
                "kaynak": str(bbb_card.get("source", "?")),
                "egitim_molekulu": bbb_card.get("n_train")})
            df["bbb_prob"] = predict_bbb(clf, df["smiles"].tolist())
            C.check("BBB olasiligi hesaplanan molekul", int(df["bbb_prob"].notna().sum()))
            C.check(f"BBB+ tahmini (p>={args.prob_threshold})",
                    int((df["bbb_prob"] >= args.prob_threshold).sum()))
            # UYGULANABILIRLIK (A44). P-gp ve hERG'de molekul basina
            # "modelin egitim setindeki en yakin komsusu" yaziliyordu, BBB'de
            # yazmiyordu -- oysa BBB bu projede ELEME yapan tek ADMET
            # olcutu, yani daha agir bir sorumluluk tasiyor ve daha az
            # seffafti. Olculdu (23 Aralik): kutuphanenin BBB egitim setine
            # yakinlik TAVANI 0,80 (P-gp/hERG'de 0,46), yani kutuphanenin
            # KUCUK bir kismi gercekten bu modelin kimyasina yakin. O ayrim
            # molekul basina gorunmeli; tek bir genel cumle yetmez.
            #
            # Hazir makine kullaniliyor: AM.uygulanabilirlik egitim setini
            # `<INTERIM>/<ad>_training_set.csv` dosyasindan okuyor ve BBB
            # egitim seti zaten tam o adla duruyor (bbb_training_set.csv),
            # paylasilan onbellekte de o dosya var.
            try:
                import admet_modelleri as _AMB
                _by = _AMB.uygulanabilirlik("bbb", df["smiles"].tolist())
                df["bbb_yakinlik"] = _by
                _buzak = int((_by < _AMB.UZAK_TANIMOTO).sum())
                # KONTROL AYRI SAYILIYOR (23 Aralik 2026'da olculerek
                # bulundu). Pozitif kontrol (Erlotinib gibi onayli bir
                # ilac) B3DB'nin ICINDE: yakinligi tam 1,0 cikiyor. Bu sayi
                # "kutuphanenin en yakin molekulu" diye yazilsaydi
                # kutuphaneyi modelin kimyasina oldugundan cok daha yakin
                # gosterirdi -- kutuphanenin gercek tavani 0,80. Dahasi,
                # kontrolun BBB olasiligi bir TAHMIN degil: model o
                # molekulu egitimde gormus olabilir. Referans esigi
                # kontrolden hesaplandigi icin bunun soylenmesi gerekiyor.
                _ktrl = df["is_control"].astype(bool).to_numpy()
                _kutuphane = _by[~_ktrl]
                _kontrol_y = _by[_ktrl]
                bbb_uygulanabilirlik = {
                    "n_molekul": int(len(df)),
                    "n_kutuphane": int((~_ktrl).sum()),
                    "n_egitim_disinda": _buzak,
                    "yakinlik_ortanca": round(float(np.nanmedian(_by)), 3),
                    # EN YUKSEK: yalnizca kutuphane molekulleri.
                    "yakinlik_en_yuksek": (
                        round(float(np.nanmax(_kutuphane)), 3)
                        if len(_kutuphane) else None),
                    "kontrol_yakinlik": (
                        round(float(np.nanmax(_kontrol_y)), 3)
                        if len(_kontrol_y) else None),
                    "uzak_esigi": _AMB.UZAK_TANIMOTO,
                }
                C.check("BBB egitim kimyasinin DISINDA kalan molekul",
                        f"{_buzak} / {len(df)}")
                C.check("BBB yakinlik (ortanca / kutuphanenin en yakini)",
                        f"{bbb_uygulanabilirlik['yakinlik_ortanca']} / "
                        f"{bbb_uygulanabilirlik['yakinlik_en_yuksek']}")
                if bbb_uygulanabilirlik["kontrol_yakinlik"] is not None:
                    C.check("pozitif kontrolun BBB egitim setine yakinligi",
                            bbb_uygulanabilirlik["kontrol_yakinlik"],
                            ok=bbb_uygulanabilirlik["kontrol_yakinlik"] < 0.99)
            except Exception as _exc:  # noqa: BLE001
                # Sessiz gecmek YASAK: bos kolon "model yakin" diye
                # okunur. Olculemediyse oyle yazilir.
                C.warn(f"BBB uygulanabilirligi olculemedi: {_exc}")
                df["bbb_yakinlik"] = np.nan
        except Exception as exc:  # noqa: BLE001
            print(f"    [UYARI] ML BBB modeli kullanilamadi: {exc}")
            print("    -> yalnizca kural tabanli eleme ile devam ediliyor")
            use_ml = False
    if not use_ml:
        df["bbb_prob"] = np.nan
        # Kolon HER KOSUMDA var: eksik kolon, asagi akista sessizce
        # "yakinlik sorulmadi" ile "yakinlik dusuk"u ayni gosterir.
        df["bbb_yakinlik"] = np.nan

    # -----------------------------------------------------------------
    # P-gp (A22) ve hERG (A23) ETIKETLERI
    #
    # ELEME DEGIL. Bu blok `passed` maskesine, `bbb_composite` skoruna ve
    # kapilara HIC DOKUNMAZ; yalnizca kolon ekler. A22/A23'un kendi sozu:
    # "ETIKET olarak ekle, eleme degil". Bir tahmin olcum degildir;
    # arastirmaci uyariyi gorur, karari kendi verir.
    #
    # Modeller HEDEFTEN BAGIMSIZ (molekulun kendi ozelligini ogreniyorlar,
    # taranan proteini degil), o yuzden BBB gibi paylasilan onbellekten
    # geliyorlar.
    # -----------------------------------------------------------------
    etiket_kartlari: Dict[str, Any] = {}
    etiket_sayim: Dict[str, Any] = {}
    # A69: artik HANGI uc noktalarin kosacagini kullanici seciyor.
    # `secim["admet"]`: None = hepsi (varsayilan), [] = hicbiri, liste =
    # yalnizca onlar. Secilmeyenler asagida "KAPATILDI" ile isaretleniyor
    # ve "bakilmadi"dan AYRI tutuluyor: biri kullanicinin karari, oteki
    # modelin basarisizligi.
    admet_secili = (T.admet_anahtarlari() if secim["admet"] is None
                    else list(secim["admet"]))
    etiket_ac = config.USE_ADMET_ETIKET and bool(admet_secili)
    if secim["admet"] is not None:
        C.check("ADMET uc noktalari",
                f"{len(admet_secili)} secildi, "
                f"{len(T.admet_anahtarlari()) - len(admet_secili)} KAPATILDI "
                "(kullanicinin secimi)")
    if etiket_ac:
        C.step("2b) ADMET etiket modelleri (ChEMBL + RF) — ELEME DEGIL")
        try:
            import admet_modelleri as AM
            if not args.retrain_admet_etiket:
                OB.getir_bildir("admet_etiket")
            for _ad in sorted(admet_secili):
                _clf, _kart = AM.egit(_ad, force=args.retrain_admet_etiket)
                etiket_kartlari[_ad] = _kart
                _p = AM.tahmin(_clf, df["smiles"].tolist())
                # UYGULANABILIRLIK: modelin bu molekule ne kadar yakin bir
                # sey gordugu. Olculdu ki deniz dogal urunleri ChEMBL'in
                # sentetik kimyasindan uzak; bu kolon olmadan "uyari yok"
                # tasiyamayacagi bir guvence verirdi.
                _y = AM.uygulanabilirlik(_ad, df["smiles"].tolist())
                df[f"{_ad}_prob"] = _p
                df[f"{_ad}_yakinlik"] = _y
                df[f"{_ad}_etiket"] = [
                    AM.etiket_metni(_ad, float(v), float(w))
                    for v, w in zip(_p, _y)]
                _uzak = int((_y < AM.UZAK_TANIMOTO).sum())
                C.check(f"{AM.HEDEFLER[_ad]['kisa']} egitim kimyasinin "
                        f"DISINDA kalan molekul",
                        f"{_uzak} / {len(df)}")
                # OLCUMLER OZETE: site ve rapor bu sayilari buradan okuyor.
                # Sabit yazilmiyorlar; HER KOSUMDA yeniden olculuyorlar,
                # cunku kutuphane degisirse bu sayilar da degisir.
                etiket_sayim[_ad] = {
                    "n_molekul": int(len(df)),
                    "n_uyari": int((_p >= config.ADMET_ETIKET_UYARI).sum()),
                    "n_sinirda": int(((_p >= config.ADMET_ETIKET_SINIRDA)
                                      & (_p < config.ADMET_ETIKET_UYARI)).sum()),
                    "n_uyari_yok": int((_p < config.ADMET_ETIKET_SINIRDA).sum()),
                    "n_egitim_disinda": _uzak,
                    "en_yuksek_olasilik": round(float(_p.max()), 3),
                    "yakinlik_ortanca": round(float(np.nanmedian(_y)), 3),
                    "uzak_esigi": AM.UZAK_TANIMOTO,
                }
                _kisa = AM.HEDEFLER[_ad]["kisa"]
                C.check(f"{_kisa} UYARI etiketi alan molekul",
                        int((_p >= config.ADMET_ETIKET_UYARI).sum()))
                C.check(f"{_kisa} sinirda etiketi alan molekul",
                        int(((_p >= config.ADMET_ETIKET_SINIRDA)
                             & (_p < config.ADMET_ETIKET_UYARI)).sum()))
            # NOT GENEL: uc nokta adlari ELLE YAZILMIYOR. A2'nin "M"
            # harfi icin bes CYP eklendiginde (23 Aralik 2026) burasi
            # "pgp_roc_auc"/"herg_roc_auc" diye sabit yaziliydi ve yeni
            # modeller onbellek notuna hic girmiyordu -- sessizce.
            OB.yayinla_bildir("admet_etiket", notlar={
                f"{_a}_roc_auc": _k.get("test_roc_auc")
                for _a, _k in etiket_kartlari.items()})
            print("    NOT: bu etiketler hicbir molekulu ELEMEDI; "
                  "yalnizca isaretlendi.")
        except Exception as exc:  # noqa: BLE001
            # Sessizce gecmek YASAK: etiket yoksa kullanici bunu bilmeli,
            # yoksa "uyari yok" ile "bakilmadi" ayni gorunur.
            C.warn(f"ADMET etiket modelleri kullanilamadi: {exc}")
            print("    -> bu kosumda ADMET etiketleri SORULMADI "
                  "('uyarı yok' DEĞİL, 'bakılmadı')")
            etiket_ac = False
    # KOLON HER KOSUMDA VAR. Uc nokta adlari ELLE YAZILMIYOR: liste tek
    # yerde (admet_modelleri.HEDEFLER) duruyor. Burasi sabit kalsaydi yeni
    # bir uc nokta eklendiginde kolon hic olusmaz ve asagisi KeyError
    # verirdi -- ya da daha kotusu, kolon eksik oldugu icin rapor o uc
    # noktayi hic yazmazdi.
    #
    # IKI AYRI SEBEP, IKI AYRI SOZ (A69 tasarim maddesi 3):
    #   * kullanici kapattiysa  -> "KAPATILDI (kullanici bu testi istemedi)"
    #   * model kosamadiysa     -> "bakilmadi"
    # Ikisini tek kelimeye sikistirmak, kullanicinin kendi kararini
    # modelin basarisizligi gibi gostermek olurdu.
    for _ad in T.admet_anahtarlari():
        _kapali_kullanici = _ad not in admet_secili
        if f"{_ad}_etiket" in df.columns and not _kapali_kullanici and etiket_ac:
            continue
        df[f"{_ad}_prob"] = np.nan
        df[f"{_ad}_yakinlik"] = np.nan
        df[f"{_ad}_etiket"] = (T.KAPATILDI if _kapali_kullanici
                               else "bakilmadi")

    if args.external_admet:
        C.step("3) Harici ADMET katmani (SwissADME / ADMETlab 3.0)")
        df = merge_external_admet(df, Path(args.external_admet))

    C.step(f"4) Birlesik skor ve eleme — {config.birlesik_skor_adi()}")
    # Kolon adı iki kipte de `bbb_composite`: aşağı akış (Aşama 3/6) değişmesin.
    # Ne anlama geldiği summary'ye ve rapora yazılır.
    if config.BBB_GEREKLI:
        if use_ml:
            df["bbb_composite"] = (0.5 * df["cns_mpo4_norm"]
                                   + 0.5 * df["bbb_prob"].fillna(0.0))
        else:
            df["bbb_composite"] = df["cns_mpo4_norm"]
    else:
        qed = pd.to_numeric(df.get("QED"), errors="coerce")
        if qed is None or qed.notna().sum() == 0:
            C.warn("QED hesaplanamadi; ilac-benzerligi skoru yerine CNS-MPO4 "
                   "kullanilacak (hedef CNS olmadigi icin bu skor YANILTICI "
                   "olabilir)")
            df["bbb_composite"] = df["cns_mpo4_norm"]
        else:
            df["bbb_composite"] = qed.fillna(0.0)

    # KAPI (A69): kolon artik yalnizca hedefin `cns` alanindan degil,
    # KULLANICININ seciminden de geliyor. "yok" secildiyse hicbir molekul
    # elenmez; kolon yine de secilir ki huni tablosu kapinin NE YAPARDI
    # oldugunu gosterebilsin -- sessizce kaybolan bir satir birakmiyoruz.
    kapi_eliyor = kapi_mod != T.KAPI_YOK
    # OLCULEREK BULUNAN KUSUR (25 Aralik 2026, bu maddeyi yazarken):
    # kapi "yok" iken huninin "kapi acik olsaydi N molekul kalirdi" satiri
    # ILAC-BENZERLIGI kolonundan hesaplaniyordu, cunku kolon secimi
    # "BBB degilse ilac benzerligi" diye yazilmisti. EGFR'de olculdu:
    # gercek kapi (BBB) 26 molekul birakiyor, ilac benzerligi 30 --
    # yani kullanici kapattigi kapinin ne yapacagini YANLIS sayiyla
    # okuyordu. Karsilastirma kapisi artik KATALOGTAKI kapidir.
    _karsilastirma_mod = (kapi_mod if kapi_eliyor else
                          (T.KAPI_BBB if config.BBB_GEREKLI else T.KAPI_ILAC))
    kapi_kolon = ("bbb_rule_ok" if _karsilastirma_mod == T.KAPI_BBB
                  else "ilac_benzeri_ok")
    is_ctrl = df["is_control"].astype(bool)
    funnel: List[Tuple[str, int]] = [("girdi (standart kutuphane)",
                                      int((~is_ctrl).sum()))]
    m_rule = df[kapi_kolon].astype(bool) & ~is_ctrl
    if kapi_eliyor:
        funnel.append((kapi_adi_uygulanan, int(m_rule.sum())))
    else:
        # Kapi kapali: huni "elenmedi" diyor ve kapinin eleyecegi sayiyi
        # PARANTEZ ICINDE gosteriyor. Kullanici neyi kapattigini gormeli.
        funnel.append((f"kapi KAPALI ({config.kapi_adi_modla(_karsilastirma_mod)} "
                       f"acik olsaydi {int(m_rule.sum())} molekul kalirdi)",
                       int((~is_ctrl).sum())))
    # ML BBB olasiligi yalnizca BBB kapisi UYGULANIYORSA eler. Kapi kapaliysa
    # olasilik yine hesaplaniyor (birlesik skorun bileseni) ama kimseyi
    # elemiyor -- "eleme yok" dedikten sonra arka kapidan elemek olurdu.
    if use_ml and kapi_eliyor and kapi_mod == T.KAPI_BBB:
        m_ml = df["bbb_prob"] >= args.prob_threshold
        funnel.append((f"+ ML BBB p>={args.prob_threshold}", int((m_rule & m_ml).sum())))
        passed = m_rule & m_ml
    elif kapi_eliyor:
        passed = m_rule
    else:
        passed = ~is_ctrl
        if use_ml:
            print("    (ML BBB olasiligi hesaplandi ama ELEMEDI: kapi "
                  "kullanicinin secimiyle kapali)")
    df["pass_mode"] = np.where(passed, "filtre", "elendi")
    df.loc[is_ctrl, "pass_mode"] = "kontrol"      # filtreye girmez, tabloda kalir

    # Güvenlik ağı: çok az molekül kalırsa birleşik skora göre tamamla (açıkça etiketli)
    # DÜZELTME: --smoke modunda tamamlama tamamen atlaniyordu; 0 molekul gecerse
    # Asama 3 bos CSV ile calisiyordu. Artik duman testinde de en az
    # SMOKE['top_n'] kadar molekul garanti ediliyor.
    #
    # DUZELTME (10 Aralik 2026) -- SABIT 300 KAPIYI IPTAL EDIYORDU.
    # `BBB_MIN_KEEP = 300` bir HEDEF gibi kullaniliyordu. Olculen hali:
    #   girdi 200 -> kural 139 -> ML BBB 105 -> tamamlama 200
    # yani gecis %100 olup ROC-AUC 0.9125'lik modelin isi TAMAMEN cope
    # gidiyordu; nihai 7 oncu adayin 2'si kuralin eledigi molekullerdi.
    #
    # Tamamlamanin GERCEK amaci AŞAMA 3'u bos CSV'den korumak. Asagi
    # akista gercekten gereken sayi `TOP_N_MIN` (yerlestirilecek en az
    # aday). AŞAMA 3 modelini ChEMBL ile egitiyor, BU molekullerle degil
    # -- yani hayatta kalan sayisi model kalitesini hic etkilemiyor.
    # Bu yuzden BBB_MIN_KEEP artik bir TAVAN, hedef degil:
    #   * kapidan >= TOP_N_MIN molekul gectiyse tamamlama HIC calismaz,
    #     kapinin karari korunur (tarama: kapi gercekten eler);
    #   * cok az gectiyse yalnizca o esige kadar tamamlanir ve eklenenler
    #     'tamamlama' etiketi tasir (kontrol: kullanicinin molekulu
    #     ATILMAZ ama "gecti" diye de etiketlenmez).
    n_filtre = int((df["pass_mode"] == "filtre").sum())
    yedek = df.loc[~passed & ~is_ctrl]
    min_keep, n_ekle = tamamlama_plani(
        int(passed.sum()), len(yedek),
        config.BBB_MIN_KEEP, config.TOP_N_MIN,
        smoke_n=config.SMOKE["top_n"] if args.smoke else None)
    if n_ekle:
        pool = (yedek.sort_values("bbb_composite", ascending=False)
                     .head(n_ekle).index)
        df.loc[pool, "pass_mode"] = "tamamlama"
        passed = df["pass_mode"].isin(["filtre", "tamamlama"])
        print(f"    [not] Filtreden sadece {int((df['pass_mode']=='filtre').sum())} molekul gecti; "
              f"birlesik skora gore {len(pool)} molekul 'tamamlama' olarak eklendi "
              f"(pass_mode kolonunda etiketli).")
        funnel.append((f"+ tamamlama (min {min_keep})", int(passed.sum())))
    else:
        # Sessiz kalmak yanlis olurdu: kullanici kapinin KARARININ
        # korundugunu gormeli.
        C.check(f"tamamlama (esik {min_keep})",
                f"CALISMADI -- kapidan {n_filtre} molekul gecti, "
                f"kapinin karari korundu")
    if int(passed.sum()) == 0:
        raise RuntimeError(
            f"ADMET elemesinden ({kapi_adi_uygulanan}) HIC molekul gecmedi "
            "ve tamamlama da bos. config.BBB_RULES sinirlarini gevset, "
            "--no-ml-bbb ile dene ya da kapiyi kapat (--kapi yok).")

    out_all = config.RESULTS_DIR / "cmnpd_admet_full.csv"
    df.to_csv(out_all, index=False)

    kept = df.loc[passed].copy().sort_values("bbb_composite", ascending=False)
    kept_csv = config.INTERIM_DIR / "bbb_filtered_cmnpd.csv"
    kept.to_csv(kept_csv, index=False)

    n_lib = int((~is_ctrl).sum())
    C.check("tum tanimlayicilar (kontrol dahil)", out_all.name)
    C.check("FILTREDEN GECEN MOLEKUL SAYISI", len(kept), ok=len(kept) > 0)
    C.check("gecis orani", f"{100.0*len(kept)/max(1, n_lib):.1f} %")
    C.check("gecenlerde MW medyan", f"{kept['MW'].median():.1f}")
    C.check("gecenlerde TPSA medyan", f"{kept['TPSA'].median():.1f}")
    C.check("gecenlerde CNS MPO4 medyan", f"{kept['cns_mpo4_norm'].median():.3f}")
    C.check(f"gecenlerde birlesik skor medyan ({config.birlesik_skor_adi()})",
            f"{kept['bbb_composite'].median():.3f}")
    C.check("benzersiz iskelet (gecenler)", kept["scaffold"].nunique())
    C.check("filtre cikti dosyasi", kept_csv.name)

    embed_info = {}
    if not args.no_embed and len(kept) > 0:
        C.step("5) Gecen adaylar icin 3B konformer (ETKDGv3 + MMFF94)")
        # DUZELTME: molekul basina sert zaman asimi. Duman testinde daha kisa:
        # amac boru hattini dogrulamak, zor makrosiklikleri cozmek degil.
        zaman_asimi = (config.SMOKE.get("embed_timeout_s", config.EMBED_TIMEOUT_S)
                       if args.smoke else config.EMBED_TIMEOUT_S)
        # ONBELLEK: 3B uretimi molekul basina saniyeler suruyor, yani ayni
        # dosyayla ikinci kosu bosa odeme. Parmak izi suzulmus CSV'nin
        # ICERIK OZETI oldugu icin getirme ancak kume BIREBIR ayniysa
        # tutuyor. Bu grup kullanicinin molekullerinden turedigi icin
        # VARSAYILAN OLARAK alanin kendi onbellegine yaziliyor; paylasim
        # operatorun acik tercihine bagli (GBM_ONBELLEK_LIGAND=1).
        ob_ek = {"zaman_asimi": int(zaman_asimi)}
        ob_kunye = OB.getir_bildir("konformer", ek=ob_ek)
        if ob_kunye is not None:
            # GUVENE DEGIL OLCUME DAYAN: parmak izi tuttu diye yetinmiyoruz,
            # geri gelen SDF'in ICINDEKI kimlikler bu kosunun suzgecinden
            # gecen kumeyle karsilastiriliyor. Tutmazsa onbellek birakilip
            # uretim yapiliyor.
            sdf_yol = config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf"
            sdf_kimlik = LD._sdf_kimlikleri(sdf_yol)
            kept_kimlik = set(kept["cmnpd_id"].astype(str))
            fazla = sdf_kimlik - kept_kimlik
            if fazla or not sdf_kimlik:
                C.warn(f"onbellekten gelen SDF bu kosunun kumesiyle "
                       f"uyusmuyor (kumede olmayan {len(fazla)} kimlik, "
                       f"toplam {len(sdf_kimlik)}); onbellek BIRAKILDI ve "
                       f"3B yeniden uretiliyor")
                ob_kunye = None
        if ob_kunye is not None:
            # UYDURMA SAYI YOK: sayilar onbellege yazan kosunun olctugu
            # sayilar, kunyeden okunuyor ve kaynagi acikca yaziliyor.
            #
            # NOT (gizlenmiyor): SDF'e yazilan ozellik etiketleri (MW,
            # cLogP, TPSA, cns_mpo4_norm, bbb_prob) onbellege yazan
            # kosunun degerleri. Bu kosunun CSV'sindeki degerlerden 16.
            # anlamli hanede farkli olabilirler (RandomForest tahmini
            # kayan nokta toplama sirasina duyarli). Sonraki asamalar bu
            # SDF'ten yalnizca KIMLIK ve 3B koordinat okuyor -- ozellikler
            # CSV'den geliyor -- bu yuzden fark hicbir sayiya girmiyor.
            notlar = dict(ob_kunye.get("notlar") or {})
            embed_info = {k: v for k, v in notlar.items()
                          if k in ("embedded", "failed", "timeout",
                                   "timeout_ids")}
            embed_info["onbellekten"] = True
            C.check("3B uretim", "ATLANDI -- konformerler onbellekten geldi")
            C.check("3B uretilen molekul (onbellekteki kosudan)",
                    embed_info.get("embedded", "?"),
                    ok=bool(embed_info.get("embedded")))
            C.check("SDF kimlikleri bu kosunun kumesinde",
                    f"{len(sdf_kimlik)} / {len(kept_kimlik)}", ok=True)
        else:
            print(f"    molekul basina sinir: {zaman_asimi:.0f} s "
                  f"(asan molekul atlanir ve asagida listelenir)")
            embed_info = C.embed_dataframe(
                kept, config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf",
                id_col="cmnpd_id", prop_cols=("MW", "cLogP", "TPSA", "cns_mpo4_norm", "bbb_prob"),
                timeout_s=zaman_asimi)
            C.check("3B uretilen molekul", embed_info["embedded"], ok=embed_info["embedded"] > 0)
            C.check("3B basarisiz", embed_info["failed"])
            C.check("zaman asimindan atlanan", embed_info.get("timeout", 0),
                    ok=embed_info.get("timeout", 0) == 0)
            # Yalnizca gercekten uretildiyse yayinla.
            if embed_info.get("embedded"):
                OB.yayinla_bildir("konformer", ek=ob_ek, notlar={
                    "embedded": int(embed_info.get("embedded") or 0),
                    "failed": int(embed_info.get("failed") or 0),
                    "timeout": int(embed_info.get("timeout") or 0),
                    "timeout_ids": list(embed_info.get("timeout_ids") or []),
                    "molekul": int(len(kept))})

    C.step("6) Grafikler")
    plot_properties(df.loc[~is_ctrl], passed.loc[~is_ctrl])
    plot_funnel(funnel, kapi_adi_uygulanan)

    C.write_summary(STAGE, {
        "n_input": n_lib,
        "n_passed": int(len(kept)),
        "control_in_admet_table": bool(is_ctrl.any()),
        "control_name": kontrol_ad if ctrl_std is not None else None,
        "pass_rate_pct": round(100.0 * len(kept) / max(1, n_lib), 2),
        "funnel": [{"step": a, "n": b} for a, b in funnel],
        "hedef": config.HEDEF.anahtar,
        "kapi_modu": config.KAPI_MODU,
        # Kapi KAPALIYSA eleyen bir kolon YOK: None yaziyoruz. Kolon adini
        # yazmak, sonradan okuyana "su kolon eledi" diye okunurdu.
        # Karsilastirma kolonu ("kapi acik olsaydi") ayri alanda.
        "kapi_kolonu": kapi_kolon if kapi_eliyor else None,
        "kapi_karsilastirma_kolonu": kapi_kolon,
        "kapi_adi": kapi_adi_uygulanan,
        # A69: KULLANICININ SECIMI KOSUMLA BIRLIKTE SAKLANIYOR. Asama 6, 7
        # ve sonuc sayfasi bunu buradan okuyor; kodun BUGUNKU varsayilanina
        # bakmiyor. Eski bir kosum yeniden yayinlanirsa o kosumda gecerli
        # olan secim cikar.
        "test_secimi": dict(secim),
        "kapi_modu_uygulanan": kapi_mod,
        "kapi_eliyor": bool(kapi_eliyor),
        "kapi_elle_secildi": bool(secim["kapi"] != T.KAPI_KATALOG),
        # Insan okuyacak hal: "bu kosumda kapali olanlar" satiri. BOS LISTE
        # DE ANLAMLI: hicbir sey kapatilmadi demek, ve kunye bunu da yaziyor
        # -- sessiz bir alan "demek ki sorulmamis" diye okunurdu.
        "kapali_ozeti": kapali_satirlar,
        "beyin_kapisi_kapali": bool(
            T.beyin_kapisi_kapali_mi(secim, bool(config.BBB_GEREKLI))),
        "ilac_benzerligi_etiketleri_acik": bool(secim["ilac_benzerligi"]),
        "admet_secili_uclar": sorted(admet_secili),
        "admet_kapali_uclar": sorted(
            a for a in T.admet_anahtarlari() if a not in admet_secili),
        "birlesik_skor": config.birlesik_skor_adi(),
        "bbb_uygulandi": bool(config.BBB_GEREKLI),
        # A3: kapinin gerekcesi KOSUMLA BIRLIKTE saklaniyor. Site ve rapor
        # bunu kosum ozetinden okuyor; eski bir kosum yeniden yayinlanirsa
        # o kosumda gecerli olan gerekce cikar, bugunku katalog degil.
        "kapi_gerekce": config.kapi_gerekcesi(),
        "kapi_kaynak": config.kapi_kaynagi() or None,
        "ml_bbb_used": bool(use_ml),
        "tamamlama_esigi": int(min_keep),
        "n_filtreden_gecen": int((df["pass_mode"] == "filtre").sum()),
        "n_tamamlama": int((df["pass_mode"] == "tamamlama").sum()),
        "bbb_model_card": bbb_card,
        # Molekul basina olculen yakinligin ozeti. ASAMA 7 bunu okuyup
        # sayfaya yaziyor; sabit sayi yok, kutuphane degisirse bu da
        # degisir.
        "bbb_uygulanabilirlik": bbb_uygulanabilirlik,
        # P-gp (A22) ve hERG (A23) ETIKET modelleri. Hem kunye (kaynak,
        # esik, esigin nereden geldigi, olculen basari) hem de BU KOSUMDA
        # olculen sayilar yaziliyor; site ikisini de buradan okuyor.
        # `etiket_acik` ZORUNLU: etiket kolonunun bos olmasi iki ayri sey
        # demek olabilir ("model kostu, uyari yok" / "model hic kosmadi")
        # ve ikisi bambaska seyler -- kusur 31'in dersi.
        "admet_etiket_acik": bool(etiket_ac),
        "admet_etiket_kartlari": etiket_kartlari,
        "admet_etiket_sayilari": etiket_sayim,
        "prob_threshold": args.prob_threshold,
        "cns_mpo_note": "4 parametreli yuzey versiyonu (ClogD ve pKa dahil DEGIL)",
        # FILTRE KUNYESI: hangi filtre calisti, esigi nereden geliyor,
        # ELER mi ETIKETLER mi. Kaynagi gosterilemeyen esik esik sayilmaz
        # (DUZELTILECEKLER.md kural 7), bu yuzden kaynak listesi ozete de
        # yaziliyor -- rapor ve site buradan okuyor.
        "filtre_kunyesi": FL.kaynak_tablosu(),
        # Bilerek EKLENMEYENLER de yaziliyor: "bakmadik" ile "bakmamaya
        # karar verdik, sebebi su" ayni sey degil (kusur 31'in dersi).
        "filtre_eklenmeyenler": FL.EKLENMEYENLER,
        "etiket_sayilari": {
            k: int(pd.to_numeric(df[k], errors="coerce").gt(0).sum())
            for k in ("pains", "brenk", "nih") if k in df.columns},
        "embed": embed_info,
        "outputs": {"all": str(out_all), "filtered_csv": str(kept_csv),
                    "filtered_sdf": str(config.INTERIM_DIR / 'bbb_filtered_cmnpd.sdf')},
    })
    C.banner("ASAMA 2 TAMAM — siradaki: python src/03_dl_screening.py")


if __name__ == "__main__":
    main()
