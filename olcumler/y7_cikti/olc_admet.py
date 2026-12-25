"""Y7: uygulanabilirlik olcusunu HATAYA kalibre et.

Soru: "en yakin komsu Tanimoto < 0,30 => egitim kimyasinin disinda"
esigi, modelin GERCEKTEN daha cok yanildigi yeri mi gosteriyor?

Yontem: her uc noktanin KENDI sinav kumesinde (ayni iskelet bolmesi,
ayni egitilmis model -- yeniden egitim YOK), her sinav molekulunun
egitim setindeki en yakin komsusunun Tanimoto'su hesaplanir ve sinav
kumesi bu yakinliga gore dilimlenir. Her dilimde ROC-AUC ve dogruluk
ayri ayri olculur.
"""
import json
import os
import sys
from pathlib import Path

KOK = Path(os.environ["ONKO_ROOT"])
sys.path.insert(0, str(KOK / "src"))

import numpy as np
import pandas as pd
import joblib
from rdkit import DataStructs, RDLogger
from sklearn.metrics import roc_auc_score, accuracy_score, balanced_accuracy_score

RDLogger.DisableLog("rdApp.*")

import config                      # noqa: E402
import common as C                 # noqa: E402
import admet_modelleri as AM       # noqa: E402

DILIMLER = [(0.0, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 1.01)]
cikti = {}

for ad in AM.HEDEFLER:
    veri = config.INTERIM_DIR / f"{ad}_training_set.csv"
    m_yol = AM.model_yolu(ad)
    if not veri.exists() or not m_yol.exists():
        cikti[ad] = {"durum": "veri ya da model yok"}
        continue
    df = pd.read_csv(veri)
    smiles = df["smiles"].astype(str).tolist()
    tr, va, te = C.scaffold_split(smiles, sizes=(0.8, 0.0, 0.2))
    tr = tr + va
    X, _ = C.morgan_features(smiles)
    y = df["label"].to_numpy()
    clf = joblib.load(m_yol)
    p = clf.predict_proba(X[te])[:, 1]
    y_te = y[te]

    # Sinav molekullerinin EGITIM setine yakinligi (ayni islev, ama
    # egitim yalnizca `tr` satirlari -- dosyanin tamami degil; tamami
    # kullanilsaydi her sinav molekulu kendini bulurdu, yakinlik 1,0.)
    e_izler, _ = AM._parmak_izleri([smiles[i] for i in tr])
    s_izler, gecerli = AM._parmak_izleri([smiles[i] for i in te])
    yak = np.full(len(te), np.nan)
    for iz, i in zip(s_izler, gecerli):
        yak[i] = max(DataStructs.BulkTanimotoSimilarity(iz, e_izler))

    kayit = {"n_test": int(len(te)), "n_train": int(len(tr)),
             "yakinlik_ortanca": round(float(np.nanmedian(yak)), 3),
             "yakinlik_min": round(float(np.nanmin(yak)), 3),
             "yakinlik_max": round(float(np.nanmax(yak)), 3),
             "tam_roc_auc": round(float(roc_auc_score(y_te, p)), 4),
             "dilimler": []}
    for alt, ust in DILIMLER:
        m = (yak >= alt) & (yak < ust)
        n = int(m.sum())
        d = {"aralik": f"{alt:.1f}-{ust:.1f}" if ust <= 1 else f"{alt:.1f}+",
             "n": n}
        if n >= 10 and len(set(y_te[m].tolist())) >= 2:
            d["roc_auc"] = round(float(roc_auc_score(y_te[m], p[m])), 4)
            d["dengeli_dogruluk"] = round(
                float(balanced_accuracy_score(y_te[m], (p[m] >= 0.5))), 4)
        else:
            d["roc_auc"] = None
            d["sebep"] = ("dilimde 10'dan az molekul" if n < 10
                          else "dilim tek sinifli (ROC-AUC tanimsiz)")
        d["dogruluk"] = (round(float(accuracy_score(y_te[m], (p[m] >= 0.5))), 4)
                         if n else None)
        kayit["dilimler"].append(d)
    # Esigin kendisi: 0,30 altinda ve ustunde
    for ad2, m in (("esik_alti_0_30", yak < 0.30), ("esik_ustu_0_30", yak >= 0.30)):
        n = int(m.sum())
        kayit[ad2] = {"n": n}
        if n >= 10 and len(set(y_te[m].tolist())) >= 2:
            kayit[ad2]["roc_auc"] = round(float(roc_auc_score(y_te[m], p[m])), 4)
            kayit[ad2]["dogruluk"] = round(float(accuracy_score(y_te[m], (p[m] >= 0.5))), 4)
    cikti[ad] = kayit
    print(ad, json.dumps(kayit, ensure_ascii=False)[:160], flush=True)

(KOK / "olcumler" / "y7_cikti").mkdir(parents=True, exist_ok=True)
(KOK / "olcumler" / "y7_cikti" / "sonuc.json").write_text(
    json.dumps(cikti, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print("YAZILDI: olcumler/y7_cikti/sonuc.json")
