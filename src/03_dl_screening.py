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
  figures/03_aktivite_tahmini_parity.png, 03_score_distribution.png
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
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config
import model_motoru as MM
import hiz_kaydi as HK
import onbellek as OB
import ligand_defteri as LD


def aday_sayisi_belirle(havuz: int, n_cand: int,
                        elle: Any = None, smoke_n: Any = None,
                        hepsi_siniri: int = 0, top_fraction: float = 0.10,
                        n_min: int = 20, n_max: int = 200,
                        ) -> Tuple[int, str]:
    """Kac aday yerlestirilecek? Doner: (n_top, kip).

    Kipler:
      elle    -- kullanici --top-n verdi; onun sayisi kazanir.
      smoke   -- duman testi.
      kontrol -- yerlestirilebilir havuz `hepsi_siniri`nin ALTINDA:
                 kullanicinin kendi ligandlari, HEPSI yerlestirilir.
      tarama  -- havuz buyuk: ust dilim secilir.

    NEDEN: `TOP_N_MIN` yuzunden 50 ligand getiren kullanici yalnizca 20
    sonuc aliyordu; 30 ligandi "ust dilime girmedi" diye hic
    yerlestirilmiyordu. Kucuk girdide istenen eleme degil KONTROL.

    Saf fonksiyon: dosya okumaz, ekrana basmaz (bkz. tests/test_defter.py).
    """
    if elle:
        return int(min(int(elle), n_cand)), "elle"
    if smoke_n:
        return int(min(int(smoke_n), n_cand)), "smoke"
    if hepsi_siniri and havuz <= hepsi_siniri:
        return int(min(havuz, n_cand)), "kontrol"
    n = int(np.clip(round(top_fraction * n_cand), n_min, n_max))
    return int(min(n, n_cand)), "tarama"


def konformerli_aday_sec(cand, n_top: int, uc_boyutlu: Set[str],
                         kimlik_kolonu: str = "cmnpd_id",
                         ) -> Tuple[Any, List[Dict[str, Any]]]:
    """Skora gore sirala ve 3B konformeri OLANLARDAN n_top aday sec.

    Doner: (secilenler, atlanan_yuksek_skorlular)

    `atlanan_yuksek_skorlular`, SKORA GORE ilk n_top icinde olup 3B
    konformeri olmadigi icin disarida kalanlardir. Bunlar cagirana
    bildirilmek UZERE dondurulur; sessizce yutulmaz.

    Saf fonksiyon: dosya okumaz, ekrana basmaz. Boylece dogrudan
    sinanabilir (bkz. tests/test_defter.py).
    """
    sirali = cand.sort_values("aktivite_tahmini", ascending=False)
    n_top = int(max(0, min(n_top, len(sirali))))
    ham_ilk = sirali.head(n_top)
    var = sirali[kimlik_kolonu].astype(str).isin(uc_boyutlu)
    atlanan = ham_ilk[~ham_ilk[kimlik_kolonu].astype(str).isin(uc_boyutlu)]
    atlanan_yuksek = [
        {"cmnpd_id": str(s[kimlik_kolonu]),
         "aktivite_tahmini": round(float(s["aktivite_tahmini"]), 4)}
        for s in atlanan.to_dict("records")]
    yerlestirilebilir = sirali[var]
    sel = yerlestirilebilir.head(int(min(n_top, len(yerlestirilebilir))))
    return sel, atlanan_yuksek

STAGE = "03_dl_screening"
DATA_DIR = config.INTERIM_DIR / "chemprop_data"
# Hedef başına ayrı model klasörü: EGFR için eğitilmiş bir checkpoint VEGFR2
# koşumunda "onbellek" sayılırsa sayfa yanlış modelin skorunu yayınlar.
MODEL_DIR = config.chemprop_model_dizini()


# ---------------------------------------------------------------------------
# Chemprop sürüm/komut tespiti
# ---------------------------------------------------------------------------
def _chemprop_konsol_betigi() -> Optional[str]:
    """Calisan yorumlayicinin YANINDAKI `chemprop` betigi, varsa.

    NEDEN (A5, 25 Aralik 2026): `shutil.which("chemprop")` yalnizca PATH'e
    bakar. Boru hatti sanal ortami ETKINLESTIRMEDEN cagriliyor
    (`~/venv/bin/python3 src/03_dl_screening.py`), bu yuzden `~/venv/bin`
    PATH'te olmuyor ve which None donuyor -- betik orada DURDUGU HALDE.
    """
    kok = Path(sys.executable).parent
    for ad in ("chemprop", "chemprop.exe"):
        aday = kok / ad
        if aday.exists():
            return str(aday)
    return shutil.which("chemprop")


def chemprop_info() -> Dict[str, Any]:
    try:
        import chemprop  # noqa: F401

        version = getattr(chemprop, "__version__", "0")
    except Exception as exc:  # noqa: BLE001
        # SEBEBI YAZ. Eskiden yalnizca {"available": False} donuyordu;
        # ozete ve siteye "chemprop yok" diye geciyor ama NEDEN yok
        # (kurulu degil mi, torch mu bozuk) hic yazmiyordu. Kullanici
        # duzeltebilecegi bir seyi goremiyordu (kusur 35 ailesi).
        return {"available": False,
                "sebep": f"{type(exc).__name__}: {exc}"[:300]}
    major = 0
    m = re.match(r"(\d+)", str(version))
    if m:
        major = int(m.group(1))
    if major >= 2:
        betik = _chemprop_konsol_betigi()
        if betik:
            train_cmd = [betik, "train"]
            pred_cmd = [betik, "predict"]
        else:
            # KUSUR (A5, 25 Aralik 2026): burada
            # `-m chemprop.cli.main` yaziyordu. chemprop 2.x'te o
            # modulde `if __name__ == "__main__"` SATIRI YOK: komut
            # hicbir sey yapmadan 0 ile cikiyor, cikti da vermiyor.
            # Sonuc: egitim kosmus gibi gorunup checkpoint uretmiyordu,
            # kod da "checkpoint bulunamadi" deyip sessizce yedek
            # Random Forest'a dusuyordu. BES YAYIN KOSUMUNUN HEPSI bu
            # yuzden D-MPNN'siz kaldi. Dogru cagri: islevi dogrudan
            # cagiran bir -c.
            cagri = "from chemprop.cli.main import main; main()"
            train_cmd = [sys.executable, "-c", cagri, "train"]
            pred_cmd = [sys.executable, "-c", cagri, "predict"]
    else:
        train_cmd = [shutil.which("chemprop_train") or "chemprop_train"]
        pred_cmd = [shutil.which("chemprop_predict") or "chemprop_predict"]
    return {"available": True, "version": str(version), "major": major,
            "train_cmd": train_cmd, "pred_cmd": pred_cmd}


_UNRECOGNIZED = re.compile(r"unrecognized arguments:\s*(.+)")


# Bu bayraklar atilirsa MODEL BASKA BIR SEY olur: hangi veriyle, hangi
# bolmeyle, hangi hedef kolonla egitildigi degisir. Surum farkina
# "dayaniklilik" diye sessizce dusurmek, sonucu sessizce degistirmektir
# (A5, 25 Aralik 2026: --separate-val-path/--separate-test-path chemprop
# 2.x'te taninmadigi icin ELENIYORDU; chemprop bizim iskelet tabanli
# bolmemizi hic gormeden kendi rastgele bolmesini yapiyordu).
KRITIK_BAYRAKLAR = {
    "--splits-column", "--separate-val-path", "--separate-test-path",
    "--separate_val_path", "--separate_test_path",
    "--target-columns", "--target_columns", "--task-type", "--dataset-type",
    "--data-path", "--data_path",
}

# Bu kosumda surum farki yuzunden dusurulen bayraklar; ozete yaziliyor ki
# sayfaya bakan kisi modelin hangi ayarlarla egitildigini gorebilsin.
ATILAN_BAYRAKLAR: List[str] = []


def run_pruning(cmd: List[str], optional: List[str], max_retries: int = 6,
                timeout: int = 36000) -> subprocess.CompletedProcess:
    """
    Komutu çalıştır; argparse 'unrecognized arguments' derse o bayrakları
    (ve değerlerini) atıp yeniden dene. Chemprop sürüm farklarına dayanıklılık.
    KRITIK_BAYRAKLAR bunun DISINDA: biri tanınmazsa aşama durur.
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
        kritik = sorted(bad_flags & KRITIK_BAYRAKLAR)
        if kritik:
            print(blob[-2000:], file=sys.stderr)
            raise RuntimeError(
                f"Chemprop bu surumde su bayraklari tanimiyor: {kritik}. "
                "Bunlar modelin NE ILE egitildigini belirler; sessizce "
                "atilsalardi model baska bir sey olurdu. Asama burada "
                "duruyor: chemprop surumune uygun bayraklari yaz.")
        ATILAN_BAYRAKLAR.extend(
            f for f in sorted(bad_flags) if f not in ATILAN_BAYRAKLAR)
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
    # AYNI BOLME, TEK DOSYADA (A5, 25 Aralik 2026). chemprop 1.x ucuncu
    # dosyayi `--separate_val_path/--separate_test_path` ile aliyordu;
    # 2.x'te o bayraklar YOK, yerine girdinin icinde 'train'/'val'/'test'
    # yazan bir kolon isteniyor (--splits-column). Bu dosya olmadan 2.x
    # bizim iskelet tabanli bolmemizi GORMEZ, kendi rastgele bolmesini
    # yapar ve ozetteki "scaffold_balanced" yazisi gercegi anlatmaz.
    birlesik = pd.concat(
        [part[["smiles", target]].assign(split=ad)
         for ad, part in parts.items()], ignore_index=True)
    birlesik.to_csv(DATA_DIR / "tum_bolmeli.csv", index=False)
    return bolme_denetle(parts, df, target)


def bolmeyi_oku(target: str) -> Optional[Dict[str, pd.DataFrame]]:
    """Diskteki (ONBELLEKTEN gelen) bölme dosyalarını oku; olmazsa None.

    NEDEN GEREKLİ: önbellekten gelen model TAM OLARAK bu bölmeyle
    eğitildi. Bölmeyi yeniden hesaplayıp o modelle ölçmek, modelin
    EĞİTİMDE gördüğü molekülleri test setine sokabilirdi -- metrikler
    sahte biçimde iyi çıkardı. Bu yüzden model önbellekten geldiğinde
    bölme de aynı girdiden okunuyor; ikisi tek parça.
    """
    try:
        parts = {}
        for ad in ("train", "val", "test"):
            yol = DATA_DIR / f"{ad}.csv"
            if not yol.is_file():
                return None
            kume = pd.read_csv(yol)
            if "smiles" not in kume.columns or target not in kume.columns:
                return None
            if kume.empty:
                return None
            parts[ad] = kume
        return parts
    except (OSError, ValueError):
        return None


def bolme_denetle(parts: Dict[str, pd.DataFrame], df: Optional[pd.DataFrame],
                  target: str) -> Dict[str, pd.DataFrame]:
    """Bölme denetimleri. Bölme yeni hesaplandı da olsa ÖNBELLEKTEN geldi de
    olsa AYNI denetimlerden geçiyor: sızıntı denetimini önbellek atlatmasın."""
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
        _n = len(df) if df is not None else sum(len(v) for v in parts.values())
        _isk = (df["smiles"].map(C.murcko_scaffold).nunique()
                if df is not None else "?")
        raise RuntimeError(
            f"Iskelet tabanli bolme kullanilamaz: {tiny} "
            f"(her kume en az {config.MIN_SPLIT_SIZE} molekul olmali).\n"
            f"Egitim verisi {_n} molekul, {_isk} benzersiz iskelet. "
            "Iskelet cesitliligi yetersiz — config.SPLIT_SIZES'i degistir ya da "
            "daha fazla ChEMBL verisi topla.")
    if any(v != 0 for v in overlap.values()):
        raise RuntimeError(f"Kumeler arasi iskelet ortusmesi SIFIR degil: {overlap} "
                           "(veri sizintisi) — bolme kodu bozuk.")
    return parts


# ---------------------------------------------------------------------------
# Chemprop eğitimi / tahmini
# ---------------------------------------------------------------------------
def train_chemprop(info: Dict[str, Any], target: str, task: str, epochs: int,
                   onbellekten: bool = False) -> Path:
    """`onbellekten` True ise EĞİTİM YAPILMAZ: paylaşılan girdiden gelen
    checkpoint kullanılır. Checkpoint yoksa sessizce eğitime düşülür --
    yarım bir önbellek girdisi yüzünden aşama durmasın."""
    if onbellekten:
        try:
            ckpt = find_checkpoint(MODEL_DIR)
            print(f"    (EGITIM ATLANDI — model paylasilan onbellekten: "
                  f"{ckpt.name})")
            return ckpt
        except FileNotFoundError:
            C.warn("onbellekte chemprop checkpoint bulunamadi; "
                   "model YENIDEN egitiliyor")
    if MODEL_DIR.exists():
        shutil.rmtree(MODEL_DIR)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    if info["major"] >= 2:
        task_type = "regression" if task == "regression" else "classification"
        optional = [
            # BIZIM BOLMEMIZ (iskelet tabanli, %80/10/10) chemprop 2.x'e
            # boyle gecirilir; eskiden --separate-val-path/-test-path
            # yaziliyordu, 2.x onlari tanimadigi icin bayraklar ELENIYOR
            # ve chemprop egitim dosyasini kendi rastgele bolmesiyle
            # ikiye ayiriyordu (A5, 25 Aralik 2026).
            "--data-path", DATA_DIR / "tum_bolmeli.csv",
            "--splits-column", "split",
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
    diziyi doğrudan `cand["aktivite_tahmini"] = ...` ile atıyordu. Uzunluk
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
    C.save_fig(fig, "03_aktivite_tahmini_parity.png")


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
    ap.add_argument("--konformersiz-de-sec", action="store_true",
                    help="3B konformeri olmayan molekulleri de aday sec. "
                         "VARSAYILAN KAPALI: AŞAMA 4 yalnizca 3B konformeri "
                         "olan molekulu yerlestirebilir, bu yuzden aday "
                         "havuzu 3B'si olanlarla sinirlanir.")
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

    # PAYLASILAN ONBELLEK. Egitim verisi hedefe bagli ve kullanicinin
    # bilesiklerinden BAGIMSIZ, bu yuzden bolme + egitilmis model ayni
    # hedefle calisan tum alanlarda ortak. Parmak izine EGITIM VERISININ
    # ICERIK OZETI giriyor: ChEMBL dokumu degistiyse eski model o veriye
    # ait DEGIL ve onbellek tutmuyor.
    #
    # Yedek (RF) modelle kosarken onbellek HIC kullanilmiyor: o bir D-MPNN
    # degil ve ayni parmak izi altinda saklanamaz.
    ob_ek = {"gorev": args.task, "donem": int(epochs),
             "duman": bool(args.smoke)}
    ob_kunye = None
    if not args.force_fallback:
        ob_kunye = OB.getir_bildir("model", ek=ob_ek)

    C.step("1) Iskelet tabanli dengeli bolme (scaffold_balanced)")
    parts = bolmeyi_oku(target) if ob_kunye else None
    if parts is None:
        if ob_kunye:
            # Onbellekten BOLME okunamadiysa MODELI de kullanmiyoruz:
            # yeniden hesaplanan bolme ile eski modeli eslestirmek,
            # modelin egitimde gordugu molekulleri test setine sokabilir.
            C.warn("onbellekteki bolme dosyalari okunamadi; bolme yeniden "
                   "hesaplaniyor ve onbellekteki model KULLANILMIYOR")
            ob_kunye = None
        parts = make_split(df, target)
    else:
        C.check("bolme kaynagi",
                "ONBELLEK — modelin egitimde gordugu bolmenin AYNISI")
        bolme_denetle(parts, df, target)

    C.step("2) Model egitimi")
    info = chemprop_info()
    backend = None
    # YEDEK MODELE NEDEN DUSULDUGU (A5, 25 Aralik 2026). Eskiden yalnizca
    # "model_backend: rf_morgan_fallback" yaziliyordu; sayfa da bunu
    # "Chemprop kurulamadi" diye YORUMLUYORDU -- oysa kurulu olup
    # cagrilamiyor da olabilir (bes yayin kosumunda tam bu oldu).
    # Sebep artik kosumun kendi kaydinda duruyor.
    yedek_sebep: Optional[str] = None
    y_test = parts["test"][target].to_numpy(dtype=float)
    # A70 (Arat'in karari, 25 Aralik 2026): "D-MPNN olmasin." chemprop
    # HICBIR YOLDAN denenmiyor. Bu bir ariza degil SECIM: asagidaki sebep
    # metni de oyle yaziyor, cunku "yedege dusuldu" demek yanlis olurdu.
    _chemprop_acik = bool(getattr(config, "CHEMPROP_DENENSIN", False))
    if not _chemprop_acik:
        yedek_sebep = MM.KARAR_NOTU
        print("    " + MM.KARAR_NOTU)
    elif info.get("available") and not args.force_fallback:
        C.check("chemprop surumu", info["version"])
        try:
            ckpt = train_chemprop(info, target, args.task, epochs,
                                  onbellekten=bool(ob_kunye))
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
            yedek_sebep = (f"chemprop {info.get('version')} kurulu ama "
                           f"calismadi: {type(exc).__name__}: {exc}")[:400]
    elif args.force_fallback:
        yedek_sebep = "kullanici --force-fallback dedi (chemprop denenmedi)"
        print("    [UYARI] chemprop DENENMEDI (--force-fallback)")
    else:
        yedek_sebep = ("chemprop import edilemedi: "
                       + str(info.get("sebep") or "sebep kaydedilmemis"))[:400]
        print(f"    [UYARI] {yedek_sebep}")

    if backend is None:
        if not config.ALLOW_FALLBACK_MODEL:
            raise RuntimeError("Chemprop kullanilamadi ve yedek model kapali.")
        # A70: baslik artik "YEDEK MODEL" demiyor. chemprop kapaliyken
        # bu ASIL model; acikken (ve basarisizken) gercekten yedek. Iki
        # durumun sozu AYRI, cunku biri secim oteki ariza.
        C.step("2b) AKTIVITE TAHMINI MODELI: Random Forest + Morgan parmak izi"
               if not _chemprop_acik
               else "2b) YEDEK MODEL: Random Forest + Morgan parmak izi")
        print(f"    model_backend='{MM.RF_ANAHTAR}' olarak etiketlenir "
              "(bu dize bes yayin kosumuyla ayni kalsin diye degismedi).")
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

    # PAYLASIMA YAZ. Yalnizca GERCEK chemprop modeli yayinlanir: yedek RF
    # bir D-MPNN degil ve ayni parmak izi altinda saklanirsa baska alanlar
    # onu D-MPNN sanarak kullanirdi. Onbellekten gelen bir girdiyi yeniden
    # yayinlamak zararsiz (yayinla() var olan girdiye dokunmuyor), ama
    # gereksiz is oldugu icin atliyoruz.
    if ob_kunye is None and str(backend or "").startswith("chemprop"):
        OB.yayinla_bildir("model", ek=ob_ek,
                          notlar={"backend": backend,
                                  "egitim_molekulu": int(len(parts["train"])),
                                  "test_molekulu": int(len(parts["test"]))})

    C.step("4) CMNPD adaylarinin skorlanmasi")
    cand = C.eski_sutun_adlarini_cevir(pd.read_csv(cand_src))
    if args.smoke:
        cand = cand.head(config.SMOKE["max_cmnpd"])
    cand = cand[cand["smiles"].notna()].reset_index(drop=True)
    if cand.empty:
        raise RuntimeError(f"{cand_src} icinde skorlanacak aday yok "
                           "(Asama 2 filtresinden hic molekul gecmemis).")
    C.check("skorlanacak aday", len(cand))

    # DÜZELTME: pozitif kontrol de AYNI modelle skorlanir. Eskiden Asama 4
    # kontrol satirina aktivite_tahmini=NaN yaziyordu; bu yuzden Asama 6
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
    cand["aktivite_tahmini"] = all_pred[:len(cand)]
    cand["model_backend"] = backend

    ctrl_pred = None
    ctrl_path = config.INTERIM_DIR / "control_dl_score.csv"
    if ctrl_smiles:
        ctrl_pred = float(all_pred[-1])
        kontrol_ad = config.kontrol_adi()
        pd.DataFrame([{"ligand_id": kontrol_ad,
                       "cmnpd_id": kontrol_ad,
                       "smiles": ctrl_smiles,
                       "aktivite_tahmini": ctrl_pred,
                       "model_backend": backend}]).to_csv(ctrl_path, index=False)
        C.check(f"{kontrol_ad} tahmini (pActivity)", f"{ctrl_pred:.3f}")
        C.check("kontrol skoru kaydedildi", ctrl_path.name)
    elif ctrl_path.exists():
        # Önceki (kontrollü) bir koşumun dosyası kalmışsa Aşama 4 onu
        # bu koşuma aitmiş gibi okuyabilir.
        ctrl_path.unlink()
        C.warn("eski control_dl_score.csv silindi (bu kosumda kontrol yok)")

    # ---------------------------------------------------------------------
    # 3B KONFORMER GOZETIMI
    #
    # OLCULEN KUSUR (10 Aralik 2026): aday secimi yalnizca skora bakiyordu,
    # oysa AŞAMA 4 yalnizca 3B konformeri OLAN molekulu yerlestirebilir.
    # Ayrica bu secim `bbb_filtered_cmnpd.csv`'den yapiliyor, 3B'leri tutan
    # `bbb_filtered_cmnpd.sdf`'den degil -- yani konformeri olmayan bir
    # molekul rahatca aday secilebiliyordu.
    #
    # 200 bilesiklik kosumda secilen 20 adayin 9'unun 3B'si yoktu.
    # Kutuphane genelinde 3B eksikligi %5.5 (11/200) iken ML'in sectigi
    # ilk 20'de %45 (9/20): 8.2 KAT zenginlesme. Sebep, modelin buyuk ve
    # esnek denizel molekulleri yuksek skorlamasi; ETKDGv3 tam o
    # moleküllerde konformer uretemiyor. Sonuc: boru hatti en umut verici
    # adaylarini sistematik olarak kaybediyor ve yerlestirme kotasi bos
    # kaliyordu (20 istenip 11 yerlestirilebiliyordu).
    #
    # Duzeltme: aday havuzu 3B'si OLANLARLA sinirlanir, boylece kota
    # gercekten dolar. Yuksek skorlu ama yerlestirilemeyen molekuller
    # SESSIZCE atlanmaz: adlariyla bildirilir, ozet JSON'a yazilir ve
    # ligand defterinde '3b_konformer_uretilemedi' olarak gorunur.
    sdf_yol = config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf"
    uc_boyutlu = LD._sdf_kimlikleri(sdf_yol)
    kimlik_k = "cmnpd_id" if "cmnpd_id" in cand.columns else cand.columns[0]
    sirali = cand.sort_values("aktivite_tahmini", ascending=False)
    atlanan_yuksek: List[Dict[str, Any]] = []
    gozetim = "acik"

    # ---------------------------------------------------------------------
    # KAC ADAY YERLESTIRILECEK? -- "tarama" ve "kontrol" kipleri
    #
    # Bu boru hatti TARAMA icin yazildi: buyuk kutuphanenin ust dilimini
    # sec. Ama aracin ASIL kullanicisi kendi ligandlarini kontrol eden
    # arastirmaci; 43 ligand getiren biri 43'unun de sonucunu ister.
    # `TOP_N_MIN = 20` yuzunden 50 ligand getiren kullanici yalnizca 20
    # sonuc aliyordu: 30 ligandi "ust dilime girmedi" diye HIC
    # yerlestirilmiyordu. Kucuk girdide bu yanlis -- orada eleme degil
    # KONTROL isteniyor.
    #
    # Karar, yerlestirilebilir HAVUZA gore verilir (3B'si olmayan molekul
    # zaten yerlestirilemez), bu yuzden 3B gozetiminden SONRA gelir.
    gozetim_acik = bool(uc_boyutlu) and not args.konformersiz_de_sec
    havuz = (int(cand[kimlik_k].astype(str).isin(uc_boyutlu).sum())
             if gozetim_acik else len(cand))

    # SUNUCU BUTCESI. Cok kullanicili arayuzde herkesi siraya dizip
    # bekletmek yerine herkesin kosusunu KISALTMA secenegi var: alt surece
    # GBM_BUTCE geliyor ve asagidaki UC sinir ona gore kisiliyor. Ayri bir
    # kod yolu acilmiyor -- secim, kip karari ve "su molekul
    # yerlestirilemedi" raporu sinanmis tek yoldan gecmeye devam ediyor.
    _butce = int(getattr(config, "AKTIF_BUTCE", 0) or 0)
    _b_hepsi, _b_min, _b_max = config.butce_sinirlari(_butce)

    _ortak = dict(elle=args.top_n,
                  smoke_n=config.SMOKE["top_n"] if args.smoke else None,
                  top_fraction=config.TOP_FRACTION)
    n_top, kip = aday_sayisi_belirle(
        havuz, len(cand), hepsi_siniri=_b_hepsi,
        n_min=_b_min, n_max=_b_max, **_ortak)

    # Butce OLMASAYDI ne olurdu? Farki uydurmak yerine AYNI saf fonksiyonu
    # bir kez daha cagirip olcuyoruz; boylece kullaniciya kac molekulunun
    # bu kosumda yerlestirilmedigi SAYIYLA soylenebiliyor.
    n_butcesiz, kip_butcesiz = aday_sayisi_belirle(
        havuz, len(cand),
        hepsi_siniri=getattr(config, "HEPSINI_YERLESTIR_SINIRI", 0),
        n_min=config.TOP_N_MIN, n_max=config.TOP_N_MAX, **_ortak)

    # Sure tahmini tek kaynaktan geliyor (src/hiz_kaydi.py): once BU
    # makinede olculen deger, yoksa config'teki baska makinenin olcumu,
    # o da yoksa sayi YAZILMIYOR.
    _sn, _kaynak = HK.duvar_saati(getattr(config, "VINA_EXHAUSTIVENESS", None))
    _tahmin = (f", ~{n_top * _sn / 60:.0f} dk ({_sn:.0f} s/ligand, {_kaynak})"
               if _sn else "")
    if kip == "kontrol":
        C.check("KIP", f"KONTROL -- yerlestirilebilir {havuz} ligandin "
                       f"HEPSI yerlestirilecek{_tahmin}")
    elif kip == "tarama":
        C.check("KIP", f"TARAMA -- {len(cand)} molekulun en iyi {n_top} "
                       f"tanesi{_tahmin}")
    else:
        C.check("KIP", f"{kip.upper()} -- {n_top} aday{_tahmin}")

    if _butce:
        C.check("BUTCE", f"sunucu paylasimli -- bu kosuma {_butce} "
                         f"yerlestirme hakki dustu")
    if _butce and n_butcesiz > n_top:
        # SESSIZ KISINTI OLMAZ. Kullanici kac molekulunun bu kosumda
        # yerlestirilmedigini ve bunun gecici oldugunu bilmeli.
        C.warn(f"SUNUCU YOGUN: butce olmasa {n_butcesiz} molekul "
               f"yerlestirilecekti ({kip_butcesiz} kipi); bu kosumda "
               f"{n_top} tanesi yerlestiriliyor, {n_butcesiz - n_top} "
               f"tanesi yerlestirilmiyor. Molekuller SILINMEDI -- sunucu "
               f"bosaldiginda ayni ligandlarla yeniden kosarsan hepsi "
               f"yerlestirilir.")

    if args.konformersiz_de_sec or not uc_boyutlu:
        if not uc_boyutlu:
            gozetim = "yapilamadi"
            C.warn(f"{sdf_yol.name} okunamadi ya da bos; 3B gozetimi "
                   "YAPILAMADI. Secilen adaylarin bir kismi "
                   "yerlestirilemeyebilir.")
        else:
            gozetim = "kapali"
            C.check("3B gozetimi", "KAPALI (--konformersiz-de-sec)", ok=None)
        sel = sirali.head(n_top)
    else:
        sel, atlanan_yuksek = konformerli_aday_sec(
            cand, n_top, uc_boyutlu, kimlik_k)
        C.check("3B konformeri olan aday havuzu",
                int(cand[kimlik_k].astype(str).isin(uc_boyutlu).sum()))
        if atlanan_yuksek:
            adlar = ", ".join(a["cmnpd_id"] for a in atlanan_yuksek[:10])
            C.warn(f"{len(atlanan_yuksek)} YUKSEK SKORLU molekul 3B "
                   f"konformeri olmadigi icin yerlestirilemez ve aday "
                   f"listesine ALINMADI; yerlerine siradaki "
                   f"yerlestirilebilir adaylar secildi. Kimlikleri: {adlar}"
                   + (" ..." if len(atlanan_yuksek) > 10 else "")
                   + ". Bunlar ligand defterinde "
                   "'3b_konformer_uretilemedi' olarak gorunur; konformer "
                   "suresini artirmak icin AŞAMA 2'de --embed-timeout.")
        if len(sel) < n_top:
            C.warn(f"yerlestirilebilir aday {len(sel)}, istenen {n_top}: "
                   "havuz yetersiz, kota doldurulamadi.")
    if sel.empty:
        raise RuntimeError(
            "yerlestirilebilir aday YOK: 3B konformeri olan molekul "
            "bulunamadi. AŞAMA 2'yi 3B uretimiyle kostur ya da "
            "--konformersiz-de-sec ile bu gozetimi kapat.")
    sel = sel.reset_index(drop=True)
    sel["dl_rank"] = np.arange(1, len(sel) + 1)
    out = config.INTERIM_DIR / "dl_selected_candidates.csv"
    sel.to_csv(out, index=False)

    C.check("skor ort / std",
            f"{cand['aktivite_tahmini'].mean():.3f} / {cand['aktivite_tahmini'].std():.3f}")
    C.check("skor min / maks",
            f"{cand['aktivite_tahmini'].min():.3f} / {cand['aktivite_tahmini'].max():.3f}")
    C.check("DOCKING'E AKTARILAN BILESIK", len(sel), ok=len(sel) > 0)
    C.check("secim esigi (en dusuk skor)", f"{sel['aktivite_tahmini'].min():.3f}")
    C.check("secilenlerde benzersiz iskelet", sel["scaffold"].nunique()
            if "scaffold" in sel else "-")
    C.check("cikti", out.name)
    plot_scores(cand["aktivite_tahmini"].to_numpy(dtype=float),
                float(sel["aktivite_tahmini"].min()), len(sel))

    cand.to_csv(config.RESULTS_DIR / "cmnpd_dl_scores_all.csv", index=False)

    C.write_summary(STAGE, {
        "task": args.task,
        "hedef": config.HEDEF.anahtar,
        "target_chembl_id": config.TARGET_CHEMBL_ID,
        "model_backend": backend,
        "chemprop_info": {k: v for k, v in info.items() if k != "train_cmd"},
        # Yedege dusulduyse SEBEBI; dusulmediyse None (bos degil: yok).
        "yedek_model_sebebi": yedek_sebep,
        # Surum farki yuzunden dusurulen bayraklar (kritik olanlar zaten
        # asamayi durdurur); bos liste "hicbiri dusurulmedi" demek.
        "atilan_chemprop_bayraklari": list(ATILAN_BAYRAKLAR),
        "epochs": epochs,
        "split": {"type": config.SPLIT_TYPE, "sizes": list(config.SPLIT_SIZES),
                  "n_train": len(parts["train"]), "n_val": len(parts["val"]),
                  "n_test": len(parts["test"]),
                  "scaffold_overlap": C.scaffold_overlap(
                      {k: v["smiles"].tolist() for k, v in parts.items()})},
        "test_metrics": metrics,
        "n_candidates_scored": int(len(cand)),
        "n_selected_for_docking": int(len(sel)),
        "konformer_gozetimi": gozetim,
        "secim_kipi": kip,
        "yerlestirilebilir_havuz": int(havuz),
        "hepsini_yerlestir_siniri": int(
            getattr(config, "HEPSINI_YERLESTIR_SINIRI", 0)),
        "sunucu_butcesi": int(_butce),
        "butcesiz_secilecekti": int(n_butcesiz),
        "butce_yuzunden_yerlestirilmeyen": int(max(0, n_butcesiz - n_top)),
        "n_3b_konformeri_olan": int(len(uc_boyutlu)),
        "atlanan_yuksek_skorlu": atlanan_yuksek,
        "selection_cutoff": float(sel["aktivite_tahmini"].min()),
        "control_prediction": ctrl_pred,
        "control_name": config.kontrol_adi() if ctrl_smiles else None,
        "outputs": {"selected": str(out),
                    "control_score": str(ctrl_path) if ctrl_smiles else None,
                    "all_scores": str(config.RESULTS_DIR / 'cmnpd_dl_scores_all.csv')},
    })
    C.banner("ASAMA 3 TAMAM — siradaki: python src/04_docking.py")


if __name__ == "__main__":
    main()
