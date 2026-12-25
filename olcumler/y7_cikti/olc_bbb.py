"""Y7'nin BBB ayagi: kapinin KENDISI bu model, ayri olculmeli.

BBB'de bolmeden once bir adim daha var (A53 celiski cozumu: satir dusurur
ve yeniden etiketler). O yuzden asama 2'nin kendi islevleri kullaniliyor;
yeniden egitim YOK, diskteki model yukleniyor.
"""
import importlib.util, json, os, sys
from pathlib import Path

KOK = Path(os.environ["ONKO_ROOT"])
sys.path.insert(0, str(KOK / "src"))

import numpy as np
import pandas as pd
import joblib
from rdkit import DataStructs, RDLogger
from sklearn.metrics import roc_auc_score, accuracy_score, balanced_accuracy_score
RDLogger.DisableLog("rdApp.*")

import config
import common as C
import admet_modelleri as AM

sp = importlib.util.spec_from_file_location("a2", str(KOK / "src" / "02_bbb_admet.py"))
A2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(A2)

veri = config.INTERIM_DIR / "bbb_training_set.csv"
model = config.MODELS_DIR / "bbb_rf.joblib"
data = pd.read_csv(veri)
X, _ = C.morgan_features(data["smiles"].tolist())
y = data["label"].to_numpy()
_tut, y, _coz = A2._celiski_coz(X, y)
if not _tut.all():
    data = data.loc[_tut].reset_index(drop=True)
    X = X[_tut]
    y = y[_tut]
smiles = data["smiles"].astype(str).tolist()
tr, va, te = C.scaffold_split(smiles, sizes=(0.8, 0.0, 0.2))
tr = tr + va
clf = joblib.load(model)
p = clf.predict_proba(X[te])[:, 1]
y_te = y[te]
print("n_train", len(tr), "n_test", len(te), "tam ROC-AUC",
      round(float(roc_auc_score(y_te, p)), 4), flush=True)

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
for alt, ust in [(0.0, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 1.01)]:
    m = (yak >= alt) & (yak < ust)
    n = int(m.sum())
    d = {"aralik": f"{alt:.1f}-{ust:.1f}", "n": n}
    if n >= 10 and len(set(y_te[m].tolist())) >= 2:
        d["roc_auc"] = round(float(roc_auc_score(y_te[m], p[m])), 4)
        d["dengeli_dogruluk"] = round(float(balanced_accuracy_score(y_te[m], (p[m] >= 0.5))), 4)
    else:
        d["roc_auc"] = None
        d["sebep"] = "dilimde 10'dan az molekul" if n < 10 else "dilim tek sinifli"
    d["dogruluk"] = round(float(accuracy_score(y_te[m], (p[m] >= 0.5))), 4) if n else None
    kayit["dilimler"].append(d)
for ad2, m in (("esik_alti_0_30", yak < 0.30), ("esik_ustu_0_30", yak >= 0.30)):
    n = int(m.sum()); kayit[ad2] = {"n": n}
    if n >= 10 and len(set(y_te[m].tolist())) >= 2:
        kayit[ad2]["roc_auc"] = round(float(roc_auc_score(y_te[m], p[m])), 4)
        kayit[ad2]["dogruluk"] = round(float(accuracy_score(y_te[m], (p[m] >= 0.5))), 4)

yol = KOK / "olcumler" / "y7_cikti" / "sonuc.json"
hepsi = json.loads(yol.read_text(encoding="utf-8"))
# DIKKAT: {"bbb": kayit, **hepsi} YANLIS -- sozlukte sonra gelen kazanir,
# yani dosyadaki ESKI bbb kaydi yeniyi ezer. 25 Aralik'ta tam bu oldu.
hepsi["bbb"] = kayit
yol.write_text(json.dumps(hepsi, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print(json.dumps(kayit, ensure_ascii=False))
