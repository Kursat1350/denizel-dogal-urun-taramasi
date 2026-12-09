#!/usr/bin/env python3
"""
AŞAMA 3 — Derin Öğrenme ile Aktivite/Afinite Tahmini (Chemprop D-MPNN)
=======================================================================

1. Seçilen hedefin (varsayılan CHEMBL203 = EGFR) pIC50/pKi verisi üzerinde
   Chemprop (D-MPNN) regresyon
   modeli eğitilir.  İSTEĞE BAĞLI: --task classification (pActivity >= 6).
2. Bölme RASTGELE DEĞİL: Bemis-Murcko İSKELET TABANLI DENGELİ BÖLME
   (scaffold_balanced, 80/10/10). Bölme bu script içinde yapılır ve
   train/val/test dosyaları Chemprop'a --separate-val-path / --separate-test-path
   ile verilir; böylece test seti bizim kontrolümüzde kalır ve metrikler
   bağımsız olarak yeniden hesaplanabilir. Kümeler arası iskelet örtüşmesinin
   SIFIR olduğu ekrana basılır.
3. Test seti performansı: RMSE, MAE, R², Pearson r, Spearman rho + grafik.
4. BBB filtresini geçen CMNPD adayları skorlanır; en iyi %10 (en çok 200)
   bileşik AŞAMA 4'e aktarılır.

Chemprop kurulu değilse / CLI hata verirse: config.ALLOW_FALLBACK_MODEL=True
ise AÇIKÇA 'rf_morgan_fallback' olarak etiketlenen Random Forest yedek modeli
aynı iskelet bölmesiyle eğitilir. Hangi modelin kullanıldığı tüm çıktılarda
'model_backend' kolonunda/alanında yazılıdır.

Çıktılar (Drive):
  interim/chemprop_data/{train,val,test}.csv
  models/chemprop_egfr/...                     (checkpoint)
  results/chemprop_test_predictions.csv
  results/chemprop_metrics.json
  interim/dl_selected_candidates.csv           <- AŞAMA 4 girdisi
  figures/03_chemprop_parity.png, 03_score_distribution.png
  logs/03_dl_screening_summary.json
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config

STAGE = "03_dl_screening"
DATA_DIR = config.INTERIM_DIR / "chemprop_data"
# Hedef başına ayrı model klasörü: EGFR için eğitilmiş bir checkpoint VEGFR2
# koşumunda "onbellek" sayılırsa sayfa yanlış modelin skorunu yayınlar.
MODEL_DIR = config.chemprop_model_dizini()


# ---------------------------------------------------------------------------
# Chemprop sürüm/komut tespiti
# ---------------------------------------------------------------------------
def chemprop_info() -> Dict[str, Any]:
    try:
        import chemprop  # noqa: F401

        version = getattr(chemprop, "__version__", "0")
    except Exception:
        return {"available": False}
    major = 0
    m = re.match(r"(\d+)", str(version))
    if m:
        major = int(m.group(1))
    if major >= 2:
        if shutil.which("chemprop"):
            train_cmd = ["chemprop", "train"]
            pred_cmd = ["chemprop", "predict"]
        else:
            train_cmd = [sys.executable, "-m", "chemprop.cli.main", "train"]
            pred_cmd = [sys.executable, "-m", "chemprop.cli.main", "predict"]
    else:
        train_cmd = [shutil.which("chemprop_train") or "chemprop_train"]
        pred_cmd = [shutil.which("chemprop_predict") or "chemprop_predict"]
    return {"available": True, "version": str(version), "major": major,
            "train_cmd": train_cmd, "pred_cmd": pred_cmd}


_UNRECOGNIZED = re.compile(r"unrecognized arguments:\s*(.+)")


def run_pruning(cmd: List[str], optional: List[str], max_retries: int = 6,
                timeout: int = 36000) -> subprocess.CompletedProcess:
    """
    Komutu çalıştır; argparse 'unrecognized arguments' derse o bayrakları
    (ve değerlerini) atıp yeniden dene. Chemprop sürüm farklarına dayanıklılık.
    """
    args = list(optional)
    for attempt in range(max_retries + 1):
        full = cmd + args
        print("    $ " + " ".join(str(a) for a in full))
        proc = subprocess.run([str(a) for a in full], capture_output=True,
                              text=True, timeout=timeout)
        if proc.returncode == 0:
            if proc.stdout:
                print(proc.stdout[-3000:])
            return proc
        blob = (proc.stderr or "") + (proc.stdout or "")
        m = _UNRECOGNIZED.search(blob)
        if not m or attempt == max_retries:
            print(blob[-4000:], file=sys.stderr)
            raise RuntimeError(f"Chemprop komutu basarisiz (rc={proc.returncode}).")
        bad_flags = {tok for tok in m.group(1).split() if tok.startswith("--")}
        print(f"    [uyari] bu surumde taninmayan bayraklar atiliyor: {sorted(bad_flags)}")
        pruned, skip = [], False
        for tok in args:
            tok_s = str(tok)
            if tok_s.startswith("--"):
                skip = tok_s.split("=")[0] in bad_flags
                if skip:
                    continue
                pruned.append(tok)
            else:
                if not skip:
                    pruned.append(tok)
        if pruned == args:
            print(blob[-4000:], file=sys.stderr)
            raise RuntimeError("Chemprop bayraklari budanamadi.")
        args = pruned
    raise RuntimeError("Chemprop komutu tekrar denemelerden sonra basarisiz.")


# ---------------------------------------------------------------------------
# Bölme
# ---------------------------------------------------------------------------
def make_split(df: pd.DataFrame, target: str) -> Dict[str, pd.DataFrame]:
    tr, va, te = C.scaffold_split(df["smiles"].tolist(), sizes=config.SPLIT_SIZES,
                                  balanced=True, seed=config.RANDOM_SEED)
    parts = {"train": df.iloc[tr].reset_index(drop=True),
             "val": df.iloc[va].reset_index(drop=True),
             "test": df.iloc[te].reset_index(drop=True)}
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name, part in parts.items():
        part[["smiles", target]].to_csv(DATA_DIR / f"{name}.csv", index=False)
    parts["test"][["smiles"]].to_csv(DATA_DIR / "test_smiles_only.csv", index=False)

    C.check("bolme tipi", f"{config.SPLIT_TYPE} (RASTGELE DEGIL)")
    for name, part in parts.items():
        C.check(f"{name} molekul / iskelet",
                f"{len(part)} / {part['smiles'].map(C.murcko_scaffold).nunique()}",
                ok=len(part) >= config.MIN_SPLIT_SIZE)
    overlap = C.scaffold_overlap({k: v["smiles"].tolist() for k, v in parts.items()})
    for k, v in overlap.items():
        C.check(f"iskelet ortusmesi {k}", v, ok=(v == 0))

    # DÜZELTME: eskiden bölme boyutları hiç denetlenmiyordu. Tek bir büyük
    # iskelet grubu train bütçesini aştığında train boşalıyor ve eğitim
    # anlamsız/çökmüş halde devam ediyordu. Artık burada açık bir hata var.
    tiny = {k: len(v) for k, v in parts.items() if len(v) < config.MIN_SPLIT_SIZE}
    if tiny:
        raise RuntimeError(
            f"Iskelet tabanli bolme kullanilamaz: {tiny} "
            f"(her kume en az {config.MIN_SPLIT_SIZE} molekul olmali).\n"
            f"Egitim verisi {len(df)} molekul, "
            f"{df['smiles'].map(C.murcko_scaffold).nunique()} benzersiz iskelet. "
            "Iskelet cesitliligi yetersiz — config.SPLIT_SIZES'i degistir ya da "
            "daha fazla ChEMBL verisi topla.")
    if any(v != 0 for v in overlap.values()):
        raise RuntimeError(f"Kumeler arasi iskelet ortusmesi SIFIR degil: {overlap} "
                           "(veri sizintisi) — bolme kodu bozuk.")
    return parts


# ---------------------------------------------------------------------------
# Chemprop eğitimi / tahmini
# ---------------------------------------------------------------------------
def train_chemprop(info: Dict[str, Any], target: str, task: str, epochs: int) -> Path:
    if MODEL_DIR.exists():
        shutil.rmtree(MODEL_DIR)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    if info["major"] >= 2:
        task_type = "regression" if task == "regression" else "classification"
        optional = [
            "--data-path", DATA_DIR / "train.csv",
            "--separate-val-path", DATA_DIR / "val.csv",
            "--separate-test-path", DATA_DIR / "test.csv",
            "--smiles-columns", "smiles",
            "--target-columns", target,
            "--task-type", task_type,
            "--save-dir", MODEL_DIR,
            "--epochs", epochs,
            "--batch-size", config.CHEMPROP_BATCH_SIZE,
            "--message-hidden-dim", config.CHEMPROP_HIDDEN,
            "--depth", config.CHEMPROP_DEPTH,
            "--dropout", config.CHEMPROP_DROPOUT,
            "--num-workers", 0,
            "--pytorch-seed", config.RANDOM_SEED,
            "--data-seed", config.RANDOM_SEED,
        ]
        if int(config.CHEMPROP_ENSEMBLE) > 1:   # config artik gercekten kullaniliyor
            optional += ["--ensemble-size", config.CHEMPROP_ENSEMBLE]
    else:
        optional = [
            "--data_path", DATA_DIR / "train.csv",
            "--separate_val_path", DATA_DIR / "val.csv",
            "--separate_test_path", DATA_DIR / "test.csv",
            "--smiles_columns", "smiles",
            "--target_columns", target,
            "--dataset_type", "regression" if task == "regression" else "classification",
            "--save_dir", MODEL_DIR,
            "--epochs", epochs,
            "--batch_size", config.CHEMPROP_BATCH_SIZE,
            "--hidden_size", config.CHEMPROP_HIDDEN,
            "--depth", config.CHEMPROP_DEPTH,
            "--dropout", config.CHEMPROP_DROPOUT,
            "--num_workers", 0,
            "--seed", config.RANDOM_SEED,
            "--quiet",
        ]
        if int(config.CHEMPROP_ENSEMBLE) > 1:
            optional += ["--ensemble_size", config.CHEMPROP_ENSEMBLE]
    run_pruning(info["train_cmd"], optional)
    ckpt = find_checkpoint(MODEL_DIR)
    C.check("checkpoint", ckpt.relative_to(config.MODELS_DIR))
    return ckpt


def find_checkpoint(root: Path) -> Path:
    cands = sorted(list(root.rglob("*.ckpt")) + list(root.rglob("*.pt")))
    if not cands:
        raise FileNotFoundError(f"{root} icinde chemprop checkpoint bulunamadi.")
    best = [c for c in cands if "best" in c.name.lower()]
    pool = best or cands
    return max(pool, key=lambda p: p.stat().st_mtime)


def predict_chemprop(info: Dict[str, Any], ckpt: Path, in_csv: Path,
                     out_csv: Path, expect_n: int | None = None) -> np.ndarray:
    """
    Chemprop ile tahmin. `expect_n` verilirse dönen tahmin sayısı girdiyle
    birebir eşleşmek zorundadır.

    DÜZELTME: Chemprop ayrıştıramadığı SMILES'leri atabiliyor; eski kod dönen
    diziyi doğrudan `cand["chemprop_pred"] = ...` ile atıyordu. Uzunluk
    uyuşmazlığında pandas ya hata veriyor ya da (hizalama senaryolarında)
    skorlar YANLIŞ MOLEKÜLLERE kayıyordu. Artık açıkça denetleniyor.
    """
    if out_csv.exists():
        out_csv.unlink()
    if info["major"] >= 2:
        optional = ["--test-path", in_csv, "--model-path", ckpt,
                    "--preds-path", out_csv, "--smiles-columns", "smiles"]
    else:
        optional = ["--test_path", in_csv, "--checkpoint_dir", MODEL_DIR,
                    "--preds_path", out_csv, "--smiles_columns", "smiles"]
    run_pruning(info["pred_cmd"], optional)
    if not out_csv.exists():
        hits = sorted(out_csv.parent.glob(out_csv.stem + "*"))
        if not hits:
            raise FileNotFoundError(f"Chemprop tahmin dosyasi uretilmedi: {out_csv}")
        out_csv = hits[0]
    preds = pd.read_csv(out_csv)
    num_cols = [c for c in preds.columns
                if c != "smiles" and pd.api.types.is_numeric_dtype(preds[c])]
    if not num_cols:
        for c in preds.columns:
            if c == "smiles":
                continue
            conv = pd.to_numeric(preds[c], errors="coerce")
            if conv.notna().mean() > 0.9:
                num_cols = [c]
                preds[c] = conv
                break
    if not num_cols:
        raise ValueError(f"Tahmin kolonu bulunamadi: {list(preds.columns)}")
    arr = preds[num_cols[0]].to_numpy(dtype=float)
    if expect_n is not None and len(arr) != expect_n:
        raise RuntimeError(
            f"Chemprop {expect_n} molekul icin cagrildi ama {len(arr)} tahmin "
            f"dondurdu ({out_csv.name}). Skorlar yanlis moleküllere atanmasin "
            "diye durduruldu — ayristirilamayan SMILES'leri kontrol et.")
    n_bad = int(np.sum(~np.isfinite(arr)))
    if n_bad:
        C.warn(f"{n_bad}/{len(arr)} tahmin NaN/inf geldi ({out_csv.name})")
    return arr


# ---------------------------------------------------------------------------
# Yedek model (açıkça etiketli)
# ---------------------------------------------------------------------------
class FallbackModel:
    backend = "rf_morgan_fallback"

    def __init__(self, task: str):
        self.task = task
        self.model = None

    def fit(self, smiles: Sequence[str], y: np.ndarray):
        from sklearn.ensemble import (RandomForestClassifier,
                                      RandomForestRegressor)

        X, _ = C.morgan_features(list(smiles))
        if self.task == "regression":
            self.model = RandomForestRegressor(
                n_estimators=500, min_samples_leaf=2, n_jobs=-1,
                random_state=config.RANDOM_SEED)
        else:
            self.model = RandomForestClassifier(
                n_estimators=500, min_samples_leaf=2, class_weight="balanced",
                n_jobs=-1, random_state=config.RANDOM_SEED)
        self.model.fit(X, y)
        return self

    def predict(self, smiles: Sequence[str]) -> np.ndarray:
        X, _ = C.morgan_features(list(smiles))
        if self.task == "regression":
            return self.model.predict(X)
        return self.model.predict_proba(X)[:, 1]


# ---------------------------------------------------------------------------
# Metrikler + grafikler
# ---------------------------------------------------------------------------
def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    from scipy.stats import pearsonr, spearmanr
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    return {
        "n_test": int(len(y_true)),
        "RMSE": round(rmse, 4),
        "MAE": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "R2": round(float(r2_score(y_true, y_pred)), 4),
        "Pearson_r": round(float(pearsonr(y_true, y_pred)[0]), 4),
        "Spearman_rho": round(float(spearmanr(y_true, y_pred)[0]), 4),
    }


def classification_metrics(y_true: np.ndarray, y_prob: np.ndarray) -> Dict[str, float]:
    from sklearn.metrics import (accuracy_score, average_precision_score,
                                 balanced_accuracy_score, matthews_corrcoef,
                                 roc_auc_score)

    pred = (y_prob >= 0.5).astype(int)
    return {
        "n_test": int(len(y_true)),
        "ROC_AUC": round(float(roc_auc_score(y_true, y_prob)), 4),
        "PR_AUC": round(float(average_precision_score(y_true, y_prob)), 4),
        "Accuracy": round(float(accuracy_score(y_true, pred)), 4),
        "Balanced_accuracy": round(float(balanced_accuracy_score(y_true, pred)), 4),
        "MCC": round(float(matthews_corrcoef(y_true, pred)), 4),
    }


def plot_parity(y_true: np.ndarray, y_pred: np.ndarray, metrics: Dict[str, float],
                backend: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6.2, 6))
    ax.scatter(y_true, y_pred, s=22, alpha=0.65, color="#1f4e79", edgecolor="none")
    lo = float(min(y_true.min(), y_pred.min())) - 0.3
    hi = float(max(y_true.max(), y_pred.max())) + 0.3
    ax.plot([lo, hi], [lo, hi], "k--", lw=1)
    ax.plot([lo, hi], [lo + 1, hi + 1], color="grey", ls=":", lw=0.8)
    ax.plot([lo, hi], [lo - 1, hi - 1], color="grey", ls=":", lw=0.8)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel("Deneysel pActivity (ChEMBL)")
    ax.set_ylabel("Tahmin edilen pActivity")
    txt = (f"n = {metrics['n_test']}\nRMSE = {metrics['RMSE']}\n"
           f"R² = {metrics['R2']}\nPearson r = {metrics['Pearson_r']}")
    ax.text(0.04, 0.96, txt, transform=ax.transAxes, va="top", fontsize=10,
            bbox=dict(fc="white", ec="grey", alpha=0.9))
    ax.set_title(f"{config.HEDEF.ad} ({config.TARGET_CHEMBL_ID}) — iskelet "
                 f"tabanlı test seti\nmodel: {backend}")
    fig.tight_layout()
    C.save_fig(fig, "03_chemprop_parity.png")


def plot_scores(scores: np.ndarray, cutoff: float, n_sel: int) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(scores, bins=50, color="#9fb6cd")
    ax.axvline(cutoff, color="crimson", ls="--",
               label=f"seçim eşiği = {cutoff:.3f}  (n={n_sel})")
    ax.set_xlabel("Chemprop tahmini (pActivity)")
    ax.set_ylabel("CMNPD molekül sayısı")
    ax.set_title("BBB filtresini geçen denizel bileşiklerin D-MPNN skor dağılımı")
    ax.legend()
    fig.tight_layout()
    C.save_fig(fig, "03_score_distribution.png")


# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 3: Chemprop D-MPNN tarama")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--task", choices=["regression", "classification"],
                    default=config.TASK_TYPE)
    ap.add_argument("--epochs", type=int, default=config.CHEMPROP_EPOCHS)
    ap.add_argument("--top-n", type=int, default=None)
    ap.add_argument("--force-fallback", action="store_true",
                    help="Chemprop yerine dogrudan RF yedek modelini kullan")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    # Modül düzeyindeki yollar config import anında hesaplandı; --hedef
    # dizinleri değiştirdiği için yeniden bağlanmaları gerekiyor.
    global MODEL_DIR, DATA_DIR
    MODEL_DIR = config.chemprop_model_dizini()
    DATA_DIR = config.INTERIM_DIR / "chemprop_data"
    config.ensure_dirs()
    C.set_seeds()
    C.get_logger(STAGE)
    C.banner("ASAMA 3 | DERIN OGRENME ILE AKTIVITE TAHMINI (Chemprop D-MPNN)")
    print(f"  Hedef : {C.hedef_satiri()}")

    epochs = config.SMOKE["epochs"] if args.smoke else args.epochs
    target = config.TARGET_COLUMN if args.task == "regression" else "is_active"

    train_src = config.egitim_seti_yolu()
    cand_src = config.INTERIM_DIR / "bbb_filtered_cmnpd.csv"
    for p, hint in ((train_src, "01_data_prep.py"), (cand_src, "02_bbb_admet.py")):
        if not p.exists():
            raise FileNotFoundError(f"{p} yok. Once 'python src/{hint}' calistir.")

    df = pd.read_csv(train_src)
    df = df[df["smiles"].notna() & df[target].notna()].reset_index(drop=True)
    C.check(f"egitim verisi ({config.TARGET_CHEMBL_ID})", len(df))
    C.check("hedef kolon", f"{target} ({args.task})")

    C.step("1) Iskelet tabanli dengeli bolme (scaffold_balanced)")
    parts = make_split(df, target)

    C.step("2) Model egitimi")
    info = chemprop_info()
    backend = None
    y_test = parts["test"][target].to_numpy(dtype=float)
    if info.get("available") and not args.force_fallback:
        C.check("chemprop surumu", info["version"])
        try:
            ckpt = train_chemprop(info, target, args.task, epochs)
            y_pred = predict_chemprop(
                info, ckpt, DATA_DIR / "test_smiles_only.csv",
                config.INTERIM_DIR / "chemprop_test_raw.csv",
                expect_n=len(parts["test"]))
            backend = f"chemprop-{info['version']} (D-MPNN)"
        except Exception as exc:  # noqa: BLE001
            print(f"\n    [UYARI] Chemprop basarisiz: {type(exc).__name__}: {exc}")
            if not config.ALLOW_FALLBACK_MODEL:
                raise
            backend = None
    else:
        print("    [UYARI] chemprop import edilemedi "
              f"({'--force-fallback' if args.force_fallback else 'kurulu degil'})")

    if backend is None:
        if not config.ALLOW_FALLBACK_MODEL:
            raise RuntimeError("Chemprop kullanilamadi ve yedek model kapali.")
        C.step("2b) YEDEK MODEL: Random Forest + Morgan parmak izi")
        print("    !! Bu bir D-MPNN DEGILDIR. Tum ciktilarda "
              "model_backend='rf_morgan_fallback' olarak etiketlenir.")
        fb = FallbackModel(args.task).fit(parts["train"]["smiles"],
                                          parts["train"][target].to_numpy())
        y_pred = fb.predict(parts["test"]["smiles"])
        backend = FallbackModel.backend

    C.step("3) Test seti performansi (iskelet tabanli, gorulmemis iskeletler)")
    if args.task == "regression":
        metrics = regression_metrics(y_test, y_pred)
        for k, v in metrics.items():
            ok = None
            if k == "R2":
                ok = v > 0.40
            elif k == "RMSE":
                ok = v < 1.20
            C.check(k, v, ok=ok)
        plot_parity(y_test, np.asarray(y_pred, dtype=float), metrics, backend)
    else:
        metrics = classification_metrics(y_test.astype(int), np.asarray(y_pred, dtype=float))
        for k, v in metrics.items():
            C.check(k, v)
    metrics["model_backend"] = backend
    metrics["split"] = f"{config.SPLIT_TYPE} {config.SPLIT_SIZES}"
    (config.RESULTS_DIR / "chemprop_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8")

    test_out = parts["test"][["smiles", target]].copy()
    test_out["prediction"] = y_pred
    test_out["model_backend"] = backend
    test_out.to_csv(config.RESULTS_DIR / "chemprop_test_predictions.csv", index=False)

    C.step("4) CMNPD adaylarinin skorlanmasi")
    cand = pd.read_csv(cand_src)
    if args.smoke:
        cand = cand.head(config.SMOKE["max_cmnpd"])
    cand = cand[cand["smiles"].notna()].reset_index(drop=True)
    if cand.empty:
        raise RuntimeError(f"{cand_src} icinde skorlanacak aday yok "
                           "(Asama 2 filtresinden hic molekul gecmemis).")
    C.check("skorlanacak aday", len(cand))

    # DÜZELTME: pozitif kontrol de AYNI modelle skorlanir. Eskiden Asama 4
    # kontrol satirina chemprop_pred=NaN yaziyordu; bu yuzden Asama 6
    # konsensusunde kontrol 2, adaylar 5 bilesenle skorlaniyor ve
    # "Erlotinib'in konsensus sirasi" kiyaslanamaz hale geliyordu.
    # Kontrol hedefe göre: hedef tanımındaki SMILES ya da ko-kristal ligand.
    # Kontrol YOKSA uydurulmaz; kontrol satırı hiç yazılmaz ve bu bildirilir.
    kontrol_ham = config.kontrol_smiles()
    ctrl_smiles = ((C.standardize_smiles(kontrol_ham) or kontrol_ham)
                   if kontrol_ham else None)
    parcalar = [cand[["smiles"]]]
    if ctrl_smiles:
        parcalar.append(pd.DataFrame([{"smiles": ctrl_smiles}]))
    else:
        C.warn("pozitif kontrol yok (hedef taniminda kontrol_smiles verilmedi "
               "ve ko-kristal liganddan turetilemedi); kontrol skoru "
               "URETILMEYECEK")
    score_df = pd.concat(parcalar, ignore_index=True)
    score_df.to_csv(DATA_DIR / "cmnpd_smiles_only.csv", index=False)

    if backend.startswith("chemprop"):
        all_pred = predict_chemprop(
            info, find_checkpoint(MODEL_DIR), DATA_DIR / "cmnpd_smiles_only.csv",
            config.INTERIM_DIR / "chemprop_cmnpd_raw.csv", expect_n=len(score_df))
    else:
        all_pred = np.asarray(fb.predict(score_df["smiles"]), dtype=float)
        if len(all_pred) != len(score_df):
            raise RuntimeError("Yedek model tahmin sayisi girdiyle uyusmuyor.")
    cand["chemprop_pred"] = all_pred[:len(cand)]
    cand["model_backend"] = backend

    ctrl_pred = None
    ctrl_path = config.INTERIM_DIR / "control_dl_score.csv"
    if ctrl_smiles:
        ctrl_pred = float(all_pred[-1])
        kontrol_ad = config.kontrol_adi()
        pd.DataFrame([{"ligand_id": kontrol_ad,
                       "cmnpd_id": kontrol_ad,
                       "smiles": ctrl_smiles,
                       "chemprop_pred": ctrl_pred,
                       "model_backend": backend}]).to_csv(ctrl_path, index=False)
        C.check(f"{kontrol_ad} tahmini (pActivity)", f"{ctrl_pred:.3f}")
        C.check("kontrol skoru kaydedildi", ctrl_path.name)
    elif ctrl_path.exists():
        # Önceki (kontrollü) bir koşumun dosyası kalmışsa Aşama 4 onu
        # bu koşuma aitmiş gibi okuyabilir.
        ctrl_path.unlink()
        C.warn("eski control_dl_score.csv silindi (bu kosumda kontrol yok)")

    n_top = args.top_n or (config.SMOKE["top_n"] if args.smoke else None)
    if n_top is None:
        n_top = int(np.clip(round(config.TOP_FRACTION * len(cand)),
                            config.TOP_N_MIN, config.TOP_N_MAX))
    n_top = int(min(n_top, len(cand)))
    sel = cand.sort_values("chemprop_pred", ascending=False).head(n_top).reset_index(drop=True)
    sel["dl_rank"] = np.arange(1, len(sel) + 1)
    out = config.INTERIM_DIR / "dl_selected_candidates.csv"
    sel.to_csv(out, index=False)

    C.check("skor ort / std",
            f"{cand['chemprop_pred'].mean():.3f} / {cand['chemprop_pred'].std():.3f}")
    C.check("skor min / maks",
            f"{cand['chemprop_pred'].min():.3f} / {cand['chemprop_pred'].max():.3f}")
    C.check("DOCKING'E AKTARILAN BILESIK", len(sel), ok=len(sel) > 0)
    C.check("secim esigi (en dusuk skor)", f"{sel['chemprop_pred'].min():.3f}")
    C.check("secilenlerde benzersiz iskelet", sel["scaffold"].nunique()
            if "scaffold" in sel else "-")
    C.check("cikti", out.name)
    plot_scores(cand["chemprop_pred"].to_numpy(dtype=float),
                float(sel["chemprop_pred"].min()), len(sel))

    cand.to_csv(config.RESULTS_DIR / "cmnpd_dl_scores_all.csv", index=False)

    C.write_summary(STAGE, {
        "task": args.task,
        "hedef": config.HEDEF.anahtar,
        "target_chembl_id": config.TARGET_CHEMBL_ID,
        "model_backend": backend,
        "chemprop_info": {k: v for k, v in info.items() if k != "train_cmd"},
        "epochs": epochs,
        "split": {"type": config.SPLIT_TYPE, "sizes": list(config.SPLIT_SIZES),
                  "n_train": len(parts["train"]), "n_val": len(parts["val"]),
                  "n_test": len(parts["test"]),
                  "scaffold_overlap": C.scaffold_overlap(
                      {k: v["smiles"].tolist() for k, v in parts.items()})},
        "test_metrics": metrics,
        "n_candidates_scored": int(len(cand)),
        "n_selected_for_docking": int(len(sel)),
        "selection_cutoff": float(sel["chemprop_pred"].min()),
        "control_prediction": ctrl_pred,
        "control_name": config.kontrol_adi() if ctrl_smiles else None,
        "outputs": {"selected": str(out),
                    "control_score": str(ctrl_path) if ctrl_smiles else None,
                    "all_scores": str(config.RESULTS_DIR / 'cmnpd_dl_scores_all.csv')},
    })
    C.banner("ASAMA 3 TAMAM — siradaki: python src/04_docking.py")


if __name__ == "__main__":
    main()
