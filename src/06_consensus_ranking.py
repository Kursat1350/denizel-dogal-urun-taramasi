#!/usr/bin/env python3
"""
AŞAMA 6 — Konsensüs Sıralama ve Önceliklendirme
================================================

Bileşenler Z-score ile normalize edilip AĞIRLIKLI ORTALAMASI alınır
(ağırlıklı toplam DEĞİL: eksik bileşeni olan satırlar cezalandırılmasın diye
mevcut bileşenlerin ağırlık toplamına bölünür — config.py ile aynı tanım):
  + chemprop_pred        (D-MPNN tahmini pActivity)        yön: büyük iyi
  - vina_affinity        (kcal/mol)                        yön: küçük iyi
  + gnina_CNNscore       (poz kalitesi, 0-1)               yön: büyük iyi
  + gnina_CNNaffinity    (CNN pK tahmini)                  yön: büyük iyi
  + bbb_composite        (CNS hedefi: CNS-MPO + BBB olasılığı;
                          CNS olmayan hedef: QED)           yön: büyük iyi

Eksik bileşen (ör. gnina kurulamadıysa) otomatik olarak dışarıda bırakılır;
hangi bileşenlerin kullanıldığı ve ağırlıkları ekrana ve özet JSON'a yazılır.
Pozitif kontrol (hedefin bilinen inhibitörü ya da ko-kristal ligandı)
tabloda kalır ama 'lead' listesine girmez.

Rapor başlığı, hedef adı, kapı modu ve deneysel öneriler HEDEFTEN gelir
(--hedef / GBM_HEDEF); bkz. src/hedefler.py.

Pozitif kontrol kalibrasyonu: kontrolün sırası ancak adaylarla AYNI bileşen
kümesiyle skorlandıysa anlamlıdır. Bu denetlenir; uyumsuzluk varsa sıralama
"kiyaslanamaz" olarak işaretlenir (bkz. config.CONTROL_REQUIRE_SAME_COMPONENTS).

Çıktılar (Drive):
  results/consensus_ranking.csv
  results/top10_lead_candidates.csv      <- NİHAİ TESLİM
  results/top10_summary.md
  figures/06_consensus_top.png, 06_zscore_heatmap.png, 06_score_correlation.png
  logs/06_consensus_ranking_summary.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config

STAGE = "06_consensus_ranking"

REPORT_COLS = [
    "consensus_rank", "ligand_id", "source_name", "smiles",
    "chemprop_pred", "vina_affinity", "gnina_CNNscore", "gnina_CNNaffinity",
    "bbb_composite", "bbb_prob", "cns_mpo4_norm", "MW", "cLogP", "TPSA",
    "HBD", "HBA", "RotB", "QED", "lipinski_violations", "pains",
    "n_hbond", "n_hydrophobic", "key_residue_hits", "key_residue_fraction",
    "consensus_z", "n_components_used", "components_used", "model_backend",
    "pass_mode",
]


def load_tables() -> pd.DataFrame:
    resc = config.RESULTS_DIR / "rescoring_results.csv"
    dock = config.RESULTS_DIR / "docking_results.csv"
    src = resc if resc.exists() else dock
    if not src.exists():
        raise FileNotFoundError(
            "Ne rescoring_results.csv ne docking_results.csv var. "
            "Once 04_docking.py (ve mumkunse 05_rescoring.py) calistir.")
    df = pd.read_csv(src)
    C.check("temel tablo", src.name)
    C.check("satir sayisi", len(df))

    admet = config.RESULTS_DIR / "cmnpd_admet_full.csv"
    if admet.exists():
        a = pd.read_csv(admet)
        keep = [c for c in ("cmnpd_id", "source_name", "bbb_composite", "bbb_prob",
                            "cns_mpo4_norm", "MW", "cLogP", "TPSA", "HBD", "HBA",
                            "RotB", "QED", "lipinski_violations", "pains",
                            "scaffold", "pass_mode") if c in a.columns]
        a = a[keep].rename(columns={"cmnpd_id": "ligand_id"})
        a["ligand_id"] = a["ligand_id"].astype(str)
        df["ligand_id"] = df["ligand_id"].astype(str)
        # DÜZELTME: yan tabloda tekrarlayan ligand_id merge'de SATIR ÇOĞALTIYOR
        # ve aynı aday ilk 10 listesinde birkaç kez görünebiliyordu.
        a = _dedup(a, "cmnpd_admet_full.csv")
        before = len(df)
        df = df.merge(a, on="ligand_id", how="left")
        if len(df) != before:
            raise RuntimeError(f"ADMET birlesimi satir sayisini degistirdi "
                               f"({before} -> {len(df)}); tekrarlayan ligand_id var.")
        C.check("ADMET/BBB kolonu eklendi", len(keep) - 1)
        C.check("ADMET satiri eslesen ligand",
                int(df["bbb_composite"].notna().sum()) if "bbb_composite" in df else 0)
    else:
        C.warn("cmnpd_admet_full.csv yok -> BBB bileseni konsensuste kullanilmayacak")

    dl = config.RESULTS_DIR / "cmnpd_dl_scores_all.csv"
    if dl.exists():
        raw = pd.read_csv(dl)
        want = ["cmnpd_id"] + [c for c in ("chemprop_pred", "model_backend")
                               if c in raw.columns and c not in df.columns]
        if len(want) > 1:
            d = raw[want].rename(columns={"cmnpd_id": "ligand_id"})
            d["ligand_id"] = d["ligand_id"].astype(str)
            d = _dedup(d, "cmnpd_dl_scores_all.csv")
            before = len(df)
            df = df.merge(d, on="ligand_id", how="left")
            if len(df) != before:
                raise RuntimeError(f"D-MPNN birlesimi satir sayisini degistirdi "
                                   f"({before} -> {len(df)}).")
    return df


def _dedup(frame: pd.DataFrame, label: str) -> pd.DataFrame:
    n = int(frame["ligand_id"].duplicated().sum())
    if n:
        C.warn(f"{label}: {n} tekrarlayan ligand_id vardi, ilki tutuldu")
        frame = frame.drop_duplicates("ligand_id", keep="first")
    return frame


def build_consensus(df: pd.DataFrame, min_components: int = 2
                    ) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    used: List[Dict[str, Any]] = []
    zcols: List[Tuple[str, float]] = []
    for col, direction, weight in config.CONSENSUS_COMPONENTS:
        if col not in df.columns:
            print(f"    [atlandi] '{col}' kolonu yok")
            continue
        vals = pd.to_numeric(df[col], errors="coerce")
        n_ok = int(vals.notna().sum())
        if n_ok < 3 or vals.dropna().nunique() < 2:
            print(f"    [atlandi] '{col}': yeterli/degisken veri yok (n={n_ok})")
            continue
        z = C.zscore(vals.to_numpy(dtype=float)) * direction
        zname = f"z_{col}"
        df[zname] = z
        zcols.append((zname, weight))
        used.append({"component": col, "direction": int(direction),
                     "weight": float(weight), "n_valid": n_ok,
                     "mean": round(float(vals.mean()), 4),
                     "std": round(float(vals.std()), 4)})
        C.check(f"bilesen {col}",
                f"yon={'+' if direction > 0 else '-'} agirlik={weight} n={n_ok}")
    if len(zcols) < min_components:
        raise RuntimeError(
            f"Konsensus icin en az {min_components} bilesen gerekli, {len(zcols)} bulundu. "
            "Onceki asamalarin ciktilarini kontrol et.")

    zmat = df[[z for z, _ in zcols]].to_numpy(dtype=float)
    weights = np.asarray([w for _, w in zcols], dtype=float)
    mask = np.isfinite(zmat)
    wmat = np.where(mask, weights[None, :], 0.0)
    num = np.nansum(np.where(mask, zmat, 0.0) * wmat, axis=1)
    den = wmat.sum(axis=1)
    # AĞIRLIKLI ORTALAMA (ağırlıklı toplam değil) — eksik bileşeni olan satır
    # otomatik cezalandırılmasın diye mevcut ağırlıkların toplamına bölünür.
    df["consensus_z"] = np.where(den > 0, num / den, np.nan)
    df["n_components_used"] = mask.sum(axis=1)
    # hangi bilesenlerin kullanildigini satir bazinda kaydet (kiyaslanabilirlik denetimi)
    names = [z[2:] for z, _ in zcols]           # "z_" onekini at
    df["components_used"] = ["|".join(n for n, ok in zip(names, row) if ok)
                             for row in mask]
    return df, used


def plot_top(df: pd.DataFrame, n: int = 15) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    top = df.head(n).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, max(4, 0.45 * len(top) + 1.5)))
    colors = ["crimson" if lid == config.kontrol_adi() else "#1f4e79"
              for lid in top["ligand_id"]]
    ax.barh(range(len(top)), top["consensus_z"], color=colors)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(top["ligand_id"], fontsize=8)
    ax.set_xlabel("Konsensüs Z-skoru (ağırlıklı ortalama)")
    ax.set_title(f"Konsensüs sıralaması — ilk adaylar "
                 f"(kırmızı = {config.kontrol_adi()})")
    for i, v in enumerate(top["consensus_z"]):
        ax.text(v, i, f" {v:.2f}", va="center", fontsize=8)
    fig.tight_layout()
    C.save_fig(fig, "06_consensus_top.png")


def plot_zheatmap(df: pd.DataFrame, zcols: List[str], n: int = 15) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    top = df.head(n)
    mat = top[zcols].to_numpy(dtype=float) if zcols else np.zeros((0, 0))
    if mat.size == 0:
        C.save_placeholder_fig("06_zscore_heatmap.png",
                               "Bilesen Z-skoru matrisi bos (hic bilesen kullanilamadi).")
        return
    fig, ax = plt.subplots(figsize=(1.6 * len(zcols) + 3, 0.42 * len(top) + 2))
    vmax = float(np.nanmax(np.abs(mat))) or 1.0
    im = ax.imshow(mat, cmap="RdYlGn", vmin=-vmax, vmax=vmax, aspect="auto")
    ax.set_xticks(range(len(zcols)))
    ax.set_xticklabels([c.replace("z_", "") for c in zcols], rotation=30,
                       ha="right", fontsize=8)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(top["ligand_id"], fontsize=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if np.isfinite(mat[i, j]):
                ax.text(j, i, f"{mat[i, j]:.1f}", ha="center", va="center", fontsize=7)
    fig.colorbar(im, ax=ax, label="Z-skoru (yön düzeltilmiş, + = daha iyi)")
    ax.set_title("Bileşen bazında normalize skorlar")
    fig.tight_layout()
    C.save_fig(fig, "06_zscore_heatmap.png")


def plot_correlation(df: pd.DataFrame, cols: List[str]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sub = df[cols].apply(pd.to_numeric, errors="coerce").dropna()
    if len(sub) < 4 or len(cols) < 2:
        # DÜZELTME: sessiz return -> not defteri hucresi FileNotFoundError veriyordu
        C.save_placeholder_fig(
            "06_score_correlation.png",
            f"Yontemler arasi uyum hesaplanamadi: tum bilesenleri dolu olan "
            f"ligand sayisi {len(sub)} (en az 4 gerekli), bilesen sayisi {len(cols)}.")
        return
    corr = sub.corr(method="spearman").to_numpy()
    fig, ax = plt.subplots(figsize=(1.3 * len(cols) + 3, 1.3 * len(cols) + 2))
    im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=35, ha="right", fontsize=8)
    ax.set_yticks(range(len(cols)))
    ax.set_yticklabels(cols, fontsize=8)
    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(j, i, f"{corr[i, j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="Spearman rho")
    ax.set_title(f"Skorlama yöntemleri arası uyum (n={len(sub)})")
    fig.tight_layout()
    C.save_fig(fig, "06_score_correlation.png")


def write_markdown(top: pd.DataFrame, used: List[Dict[str, Any]],
                   extra: Dict[str, Any]) -> Path:
    h = config.HEDEF
    cozum = config.hedef_cozum()
    lig = cozum.get("ligand_resname") or config.LIGAND_RESNAME or "?"
    hastalik = h.hastalik or "belirtilmedi"
    lines = [
        f"# {hastalik} / {h.ad} — Doğal Ürün Öncü Adayları",
        "",
        f"- Hedef: {h.gorunur_ad} (ChEMBL `{config.TARGET_CHEMBL_ID}`, "
        f"PDB `{config.PDB_ID}`, ko-kristal ligand `{lig}`)",
        f"- Ko-kristal ligand seçimi: {cozum.get('ligand_secim_yolu', '-')}",
        f"- Kilit cep rezidüleri: {len(config.kilit_rezidular())} "
        f"({config.kilit_rezidu_kaynagi()})",
        f"- Ön eleme kapısı: {config.kapi_adi()} "
        + ("(hedef CNS)" if config.BBB_GEREKLI
           else "(hedef CNS DEĞİL — BBB filtresi UYGULANMADI)"),
        f"- Bileşik kaynağı: CMNPD (https://www.cmnpd.org/)",
        f"- Redocking doğrulaması: {extra.get('redock_text', 'yapılmadı')}",
        f"- D-MPNN modeli: {extra.get('model_backend', '-')} | "
        f"test R² = {extra.get('test_r2', '-')} , RMSE = {extra.get('test_rmse', '-')}",
        f"- Konsensüs skoru: bileşen Z-skorlarının **ağırlıklı ortalaması** "
        f"(ağırlıklı toplam değil; eksik bileşenler ağırlık toplamından düşülür)",
        f"- Konsensüs bileşenleri: "
        + ", ".join(f"{u['component']}({'+' if u['direction'] > 0 else '-'}, w={u['weight']})"
                    for u in used),
        f"- Pozitif kontrol ({config.kontrol_adi()}) kalibrasyonu: "
        f"{extra.get('control_text', '-')}",
    ]
    if h.notlar:
        lines.append(f"- Hedefe özgü not: {h.notlar}")
    lines += [
        "",
        "## İlk 10 öncü aday",
        "",
        "| # | CMNPD ID | Chemprop pAct | Vina (kcal/mol) | CNNscore | CNNaffinity "
        "| MW | TPSA | "
        + ("BBB olasılık" if config.BBB_GEREKLI else "BBB olasılık (yok)")
        + " | kilit rezidü | Konsensüs Z |",
        "|---|----------|---------------|-----------------|----------|-------------"
        "|----|------|--------------|--------------|-------------|",
    ]

    def fmt(v, nd=2):
        try:
            if v is None or (isinstance(v, float) and not np.isfinite(v)):
                return "-"
            return f"{float(v):.{nd}f}"
        except (TypeError, ValueError):
            return "-" if v is None else str(v)

    for row in top.itertuples(index=False):
        lines.append(
            f"| {getattr(row, 'consensus_rank', '-')} | {row.ligand_id} "
            f"| {fmt(getattr(row, 'chemprop_pred', None))} "
            f"| {fmt(getattr(row, 'vina_affinity', None))} "
            f"| {fmt(getattr(row, 'gnina_CNNscore', None), 3)} "
            f"| {fmt(getattr(row, 'gnina_CNNaffinity', None))} "
            f"| {fmt(getattr(row, 'MW', None), 1)} "
            f"| {fmt(getattr(row, 'TPSA', None), 1)} "
            f"| {fmt(getattr(row, 'bbb_prob', None), 2)} "
            f"| {getattr(row, 'key_residue_hits', '-')} "
            f"| {fmt(getattr(row, 'consensus_z', None), 3)} |")

    lines += [
        "",
        "## Önerilen sonraki adımlar",
        "",
        f"1. **Moleküler dinamik (MD):** ilk {len(top)} aday için {h.ad} "
        "kompleksinin 100-200 ns MD simülasyonu (GROMACS/OpenMM, CHARMM36m "
        "veya AMBER ff14SB), ardından MM/PBSA veya MM/GBSA ile bağlanma "
        "serbest enerjisi ve poz kararlılığı (RMSD/RMSF, H-bağı kalıcılığı) "
        "analizi.",
        f"2. **Biyokimyasal doğrulama:** {h.ad} için uygun bir enzim/bağlanma "
        f"testinde IC50 ölçümü; kontrol olarak {config.kontrol_adi()}.",
        f"3. **Seçicilik ve güvenlik:** {h.ad}'nin ait olduğu protein "
        "ailesinde seçicilik paneli, hERG ve hepatotoksisite ön "
        "değerlendirmesi.",
    ]
    if config.BBB_GEREKLI:
        lines.append(
            "4. **BBB doğrulaması:** PAMPA-BBB veya in vitro hCMEC/D3 "
            "geçirgenlik testi (hesaplamalı BBB tahmini yalnızca ön elemedir).")
    else:
        lines.append(
            "4. **Hedef dokuya ulaşım:** bu hedef CNS hedefi olmadığı için "
            "BBB elemesi uygulanmadı; ilgili dokuya maruziyet ayrıca "
            "değerlendirilmelidir.")
    if h.deney_notu:
        lines += ["", f"**Hedefe özgü deney notu:** {h.deney_notu}"]
    lines += [
        "",
        "> Not: Bu liste hesaplamalı bir ÖN ELEME çıktısıdır; deneysel doğrulama "
        "yapılmadan aktivite iddiası içermez.",
    ]
    path = config.RESULTS_DIR / "top10_summary.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 6: konsensus siralama")
    ap.add_argument("--top", type=int, default=config.TOP_LEADS)
    ap.add_argument("--keep-control-in-leads", action="store_true")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    config.ensure_dirs()
    C.set_seeds()
    C.get_logger(STAGE)
    C.banner("ASAMA 6 | KONSENSUS SIRALAMA VE ONCELIKLENDIRME")
    print(f"  Hedef : {C.hedef_satiri()}")

    C.step("1) Tablolari birlestir")
    df = load_tables()
    if "status" in df.columns:
        before = len(df)
        df = df[df["status"] == "ok"].copy()
        C.check("docking'i basarili olan ligand", f"{len(df)} / {before}")
    df["ligand_id"] = df["ligand_id"].astype(str)
    kontrol_ad = config.kontrol_adi()
    df["is_control"] = (df["ligand_id"] == kontrol_ad).astype(int)

    C.step("2) Z-score normalizasyonu ve konsensus")
    df, used = build_consensus(df)
    zcols = [f"z_{u['component']}" for u in used]
    df = df.sort_values("consensus_z", ascending=False).reset_index(drop=True)
    df["consensus_rank"] = np.arange(1, len(df) + 1)

    full_path = config.RESULTS_DIR / "consensus_ranking.csv"
    df.to_csv(full_path, index=False)
    C.check("kullanilan bilesen sayisi", len(used), ok=len(used) >= 3)
    C.check("siralanan ligand", len(df))
    C.check("konsensus dosyasi", full_path.name)

    # ---- Pozitif kontrol kalibrasyonu + KIYASLANABİLİRLİK DENETİMİ ----------
    # DÜZELTME (kritik): konsensüs, bileşen Z-skorlarının ağırlıklı ortalaması.
    # Kontrolün bazı bileşenleri NaN ise (eskiden chemprop_pred ve tüm BBB
    # kolonları NaN'dı) kontrol 2, adaylar 5 bileşenle skorlanıyor ve
    # "Erlotinib'in konsensüs sırası" bilimsel olarak yorumlanamıyordu.
    # Aşama 2 ve 3 artık kontrolü de aynı kod yolundan geçiriyor; burada
    # gerçekten öyle olup olmadığı DENETLENİYOR ve sonuç açıkça etiketleniyor.
    ctrl = df[df["is_control"] == 1]
    control_info: Dict[str, Any] = {"present": bool(not ctrl.empty)}
    if not ctrl.empty:
        crank = int(ctrl["consensus_rank"].iloc[0])
        ctrl_comp = str(ctrl["components_used"].iloc[0])
        cand_rows = df[df["is_control"] == 0]
        cand_comp = (cand_rows["components_used"].mode().iloc[0]
                     if not cand_rows.empty else "")
        comparable = (ctrl_comp == cand_comp)
        C.check(f"{kontrol_ad} konsensus sirasi", f"{crank} / {len(df)}")
        C.check("kontrolun bilesenleri", ctrl_comp or "yok")
        C.check("adaylarin tipik bilesenleri", cand_comp or "yok")
        C.check("KONTROL SIRALAMASI KIYASLANABILIR", comparable, ok=comparable)
        if comparable:
            C.check("kontrolden ustun bilesik", crank - 1)
        else:
            missing = sorted(set(cand_comp.split("|")) - set(ctrl_comp.split("|")))
            C.warn(f"Kontrol adaylarla AYNI bilesen kumesiyle skorlanmadi "
                   f"(eksik: {missing or '-'}). Siralamasi pozitif kontrol "
                   f"kalibrasyonu olarak KULLANILMAMALI.")
            if config.CONTROL_REQUIRE_SAME_COMPONENTS:
                print("        Duzeltmek icin: 02_bbb_admet.py ve 03_dl_screening.py'yi "
                      "yeniden calistir (kontrolu de skorluyorlar).")
        control_info.update({
            "rank": crank, "of": int(len(df)),
            "components": ctrl_comp, "candidate_components": cand_comp,
            "comparable": bool(comparable),
            "n_better_candidates": int(crank - 1) if comparable else None,
        })

    C.step("3) Ilk 10 oncu aday")
    pool = df if args.keep_control_in_leads else df[df["is_control"] == 0]
    top = pool.head(args.top).copy()
    top["consensus_rank"] = np.arange(1, len(top) + 1)
    top["target"] = (f"{config.HEDEF.ad} ({config.TARGET_CHEMBL_ID} / PDB "
                     f"{config.PDB_ID})")
    top["recommended_next"] = ("MD (100-200 ns) + MM/PBSA; ardindan "
                               f"{config.HEDEF.ad} icin biyokimyasal IC50")
    cols = [c for c in REPORT_COLS if c in top.columns] + \
           [c for c in top.columns if c.startswith("jaccard_vs_")] + \
           ["target", "recommended_next"]
    cols = list(dict.fromkeys(cols))
    out = config.RESULTS_DIR / "top10_lead_candidates.csv"
    top[cols].to_csv(out, index=False)

    with pd.option_context("display.width", 200, "display.max_columns", 30):
        show = [c for c in ("consensus_rank", "ligand_id", "chemprop_pred",
                            "vina_affinity", "gnina_CNNscore", "gnina_CNNaffinity",
                            "MW", "TPSA", "bbb_prob", "key_residue_hits",
                            "consensus_z") if c in top.columns]
        print()
        print(top[show].to_string(index=False, float_format=lambda v: f"{v:.3f}"))

    C.check("NIHAI LISTE", out.name, ok=len(top) > 0)
    C.check("oncu aday sayisi", len(top), ok=len(top) > 0)
    if "vina_affinity" in top:
        C.check("ilk 10 Vina afinite araligi",
                f"{top['vina_affinity'].min():.2f} .. {top['vina_affinity'].max():.2f}")
    if "chemprop_pred" in top:
        C.check("ilk 10 tahmini pActivity araligi",
                f"{top['chemprop_pred'].min():.2f} .. {top['chemprop_pred'].max():.2f}")
    if "scaffold" in top:
        C.check("ilk 10 benzersiz iskelet", top["scaffold"].nunique())

    C.step("4) Grafikler ve ozet rapor")
    plot_top(df, n=max(args.top + 5, 15))
    plot_zheatmap(df, zcols, n=max(args.top + 5, 15))
    plot_correlation(df, [u["component"] for u in used])

    s3 = C.read_summary("03_dl_screening")
    s4 = C.read_summary("04_docking")
    redock = (s4.get("redock_validation") or {})
    extra = {
        "model_backend": (s3.get("test_metrics") or {}).get("model_backend", "-"),
        "test_r2": (s3.get("test_metrics") or {}).get("R2", "-"),
        "test_rmse": (s3.get("test_metrics") or {}).get("RMSE", "-"),
        "redock_text": (
            f"RMSD = {redock.get('rmsd_top_pose')} Å (eşik < {config.REDOCK_RMSD_CUTOFF} Å) -> "
            f"{'GEÇTİ' if redock.get('passed') else 'GEÇMEDİ'}"
            if redock.get("rmsd_top_pose") is not None else "yapılmadı"),
        "control_text": (
            "kontrol tabloda yok" if not control_info.get("present") else
            (f"sıra {control_info['rank']}/{control_info['of']}, "
             f"{control_info['n_better_candidates']} aday bileşik daha iyi "
             f"(bileşenler: {control_info['components']})"
             if control_info.get("comparable") else
             f"sıra {control_info['rank']}/{control_info['of']} ancak "
             f"**KIYASLANAMAZ** — kontrol `{control_info['components']}`, "
             f"adaylar `{control_info['candidate_components']}` bileşenleriyle "
             f"skorlandı")),
    }
    md = write_markdown(top, used, extra)
    C.check("ozet rapor", md.name)

    C.write_summary(STAGE, {
        "consensus_definition": "bilesen Z-skorlarinin AGIRLIKLI ORTALAMASI "
                                "(mevcut bilesenlerin agirlik toplamina bolunur)",
        "hedef": config.HEDEF.to_dict(),
        "control_name": kontrol_ad,
        "components_used": used,
        "n_ranked": int(len(df)),
        "n_leads": int(len(top)),
        "control": control_info,
        "control_rank": None if ctrl.empty else int(ctrl["consensus_rank"].iloc[0]),
        "top_ligands": top["ligand_id"].tolist(),
        "pipeline_provenance": {
            "01": C.read_summary("01_data_prep").get("cmnpd", {}).get("n_molecules"),
            "02": C.read_summary("02_bbb_admet").get("n_passed"),
            "03": s3.get("n_selected_for_docking"),
            "04_docked_ok": s4.get("n_docked_ok"),
            "04_redock_rmsd": redock.get("rmsd_top_pose"),
            "05_rescored": C.read_summary("05_rescoring").get("n_rescored"),
        },
        "outputs": {"ranking": str(full_path), "leads": str(out), "markdown": str(md)},
    })

    C.banner("PIPELINE TAMAMLANDI")
    prov = C.read_summary(STAGE)["pipeline_provenance"]
    print("  Huni ozeti (molekul sayilari):")
    print(f"    CMNPD standart           : {prov['01']}")
    print(f"    BBB/ADMET filtresi gecen : {prov['02']}")
    print(f"    D-MPNN ile secilen       : {prov['03']}")
    print(f"    docking tamamlanan       : {prov['04_docked_ok']}")
    print(f"    GNINA yeniden skorlanan  : {prov['05_rescored']}")
    print(f"    nihai oncu aday          : {len(top)}")
    print(f"\n  Redocking RMSD           : {prov['04_redock_rmsd']} A")
    print(f"  Teslim dosyasi           : {out}")


if __name__ == "__main__":
    main()
