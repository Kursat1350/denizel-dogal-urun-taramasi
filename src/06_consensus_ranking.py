#!/usr/bin/env python3
"""
AŞAMA 6 — Konsensüs Sıralama ve Önceliklendirme
================================================

Bileşenler Z-score ile normalize edilip AĞIRLIKLI ORTALAMASI alınır
(ağırlıklı toplam DEĞİL: eksik bileşeni olan satırlar cezalandırılmasın diye
mevcut bileşenlerin ağırlık toplamına bölünür — config.py ile aynı tanım):
  + aktivite_tahmini        (D-MPNN tahmini pActivity)        yön: büyük iyi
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


# --------------------------------------------------------------------------
# ADMET ETIKET UC NOKTALARI — TEK KAYNAK (A2, 23 Aralik 2026)
#
# NEDEN BOYLE: bu kolon adlari eskiden uc ayri yerde ELLE yaziliydi
# ("pgp_prob", "herg_prob", ...). A2'nin "M" harfi icin bes CYP eklenince
# uc yerin ucunu de ayri ayri guncellemek gerekti; biri unutulsa yeni
# olcum SESSIZCE rapora girmezdi -- yani olculmus bir sey olculmemis gibi
# gorunurdu. Artik liste admet_modelleri.HEDEFLER'den geliyor.
#
# ICE AKTARIM BASARISIZ OLURSA: eski iki uc noktaya duseriz ve bu bir
# TAHMIN degil, bilinen en kucuk dogru kume. Cokmek yerine az bilgi
# gostermek dogru; ama sessiz kalmamak icin uyari basiyoruz.
try:
    import admet_modelleri as _AM
    _ETIKET_ADLARI = sorted(_AM.HEDEFLER)
    _ETIKET_BASLIK = [_AM.HEDEFLER[_a]["kisa"] for _a in _ETIKET_ADLARI]
except Exception as _exc:                                    # noqa: BLE001
    print(f"  [UYARI] admet_modelleri okunamadi ({_exc}); etiket kolonlari "
          "eski iki uc noktaya dusuruldu", file=sys.stderr)
    _ETIKET_ADLARI = ["herg", "pgp"]
    _ETIKET_BASLIK = ["hERG", "P-gp"]

_ETIKET_KOLONLARI = [f"{_a}_{_k}" for _a in _ETIKET_ADLARI
                     for _k in ("prob", "yakinlik", "etiket")]


REPORT_COLS = [
    "consensus_rank", "ligand_id", "source_name", "smiles",
    "aktivite_tahmini", "vina_affinity", "gnina_CNNscore", "gnina_CNNaffinity",
    # bbb_yakinlik (A44): BBB modelinin bu molekule ne kadar yakin bir sey
    # gordugu. P-gp/hERG'de bu kolon bastan beri tasiniyordu; BBB'de
    # YOKTU -- oysa BBB bu projede ELEME yapan tek ADMET olcutu. Kolon
    # burada olmazsa sayfaya hic ulasmaz, yani A44'un istedigi "molekul
    # basina yakinlik" sessizce bos cikardi.
    "bbb_composite", "bbb_prob", "bbb_yakinlik", "cns_mpo4_norm",
    "MW", "cLogP", "TPSA",
    # P-gp (A22) ve hERG (A23) ETIKETLERI. HICBIRI ELEMEZ (bkz. A2-T).
    # `*_yakinlik` ZORUNLU: modelin bu molekule ne kadar yakin bir sey
    # gordugu. Olculdu ki deniz dogal urunleri ChEMBL'in sentetik
    # kimyasindan uzak; yakinlik olmadan "uyari yok" tasiyamayacagi bir
    # guvence verir.
    *_ETIKET_KOLONLARI,
    "HBD", "HBA", "RotB", "QED", "lipinski_violations", "pains",
    # Etiket filtreleri: HICBIRI ELEMEZ, hepsi rapora cikar (src/filtreler.py)
    "brenk", "nih", "ghose_ok", "muegge_ok", "sa_skoru", "np_skoru",
    "filtre_etiketleri",
    "n_hbond", "n_hydrophobic", "key_residue_hits", "key_residue_fraction",
    "consensus_z", "n_components_used", "components_used", "model_backend",
    "pass_mode",
    # Referans (pozitif kontrol) eşiği: mutlak, her N'de geçerli.
    "ref_vina", "ref_delta", "ref_ustunde",
    # Yan hedef (off-target) işareti. Satır SİLİNMEZ, yalnızca işaretlenir.
    # `yan_hedef_durum` ZORUNLU: "işaret yok" iki ayrı şey demek olabiliyor
    # ("ölçüldü ve temiz" / "hiç ölçülmedi"), bkz. kusur 31.
    "yan_hedef_uyari", "yan_hedef_liste", "yan_hedef_durum",
    "yan_hedef_olculen", "yan_hedef_olculmeyen",
]


def referans_esigi_uygula(df: pd.DataFrame, kontrol_ad: str
                          ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Her adayı referans (pozitif kontrol) eşiğine göre işaretle.

    NEDEN MUTLAK (kcal/mol) ÖLÇÜT:
    Konsensüs Z göreli bir skordur ve az molekülde hiç hesaplanamaz
    (bkz. GORELI_SKOR_EN_AZ_MOLEKUL). Referans eşiği ise kullanıcının asıl
    sorduğu şeyi yanıtlamalı: "bu denizel molekül, klinikte kullanılan
    ilaçtan daha iyi mi bağlanıyor?" Bu soru 1 molekülde de 700 molekülde
    de aynı biçimde yanıtlanabilmeli, o yüzden eşik Vina afinitesidir.

    Vina'da DAHA NEGATİF = DAHA İYİ. Bu yüzden:
        ref_delta = adayin_afinitesi - referansin_afinitesi
    negatifse aday referanstan İYİ bağlanıyor demektir.

    DÜRÜST SINIR — ve bu rapora da yazılıyor: "referanstan iyi bağlanıyor"
    ile "referanstan iyi bir ilaç" AYNI ŞEY DEĞİLDİR. Vina skoru ne
    seçicilik, ne BBB geçişi, ne farmakokinetik, ne de toksisite ölçer;
    tek bir yapıya, tek bir konformasyona ve rijit reseptör varsayımına
    koşulludur.

    Döndürülen: (işaretlenmiş df, özet sözlüğü).
    """
    ozet: Dict[str, Any] = {"var": False, "kontrol_adi": kontrol_ad}
    for k in ("ref_vina", "ref_delta", "ref_ustunde"):
        if k in df.columns:
            df = df.drop(columns=[k])
    if "vina_affinity" not in df.columns:
        ozet["sebep"] = "vina_affinity kolonu yok"
        return df, ozet
    ctrl = df[df["ligand_id"] == kontrol_ad]
    if ctrl.empty:
        ozet["sebep"] = "kontrol satiri yok"
        return df, ozet
    ref = ctrl["vina_affinity"].iloc[0]
    if ref is None or not np.isfinite(ref):
        ozet["sebep"] = "kontrolun vina_affinity degeri yok"
        return df, ozet
    ref = float(ref)
    df["ref_vina"] = ref
    # 3 ondalik: iki kayan noktali sayinin farki -1.1419999999999995 gibi
    # cikiyor ve bu hem CSV'ye hem de arayuze aynen gidiyordu. Vina'nin
    # kendi cozunurlugu zaten 0.001 kcal/mol; fazlasi gurultu.
    df["ref_delta"] = (df["vina_affinity"].astype(float) - ref).round(3)
    # Kontrolün KENDİSİ eşiğin üstünde/altında sayılmaz: delta'sı tanımı
    # gereği 0. Aksi halde "referanstan iyi N aday" sayısı 1 fazla çıkardı.
    aday = df["ligand_id"] != kontrol_ad
    df["ref_ustunde"] = np.where(
        aday & df["ref_delta"].notna() & (df["ref_delta"] < 0), 1,
        np.where(aday & df["ref_delta"].notna(), 0, np.nan))
    gecerli = df.loc[aday, "ref_delta"].notna()
    ozet.update({
        "var": True,
        "ref_vina": ref,
        "n_aday": int(gecerli.sum()),
        "n_ustunde": int((df.loc[aday & df["ref_delta"].notna(),
                                 "ref_delta"] < 0).sum()),
        "en_iyi_delta": (float(df.loc[aday, "ref_delta"].min())
                         if gecerli.any() else None),
    })
    return df, ozet


def load_tables() -> pd.DataFrame:
    resc = config.RESULTS_DIR / "rescoring_results.csv"
    dock = config.RESULTS_DIR / "docking_results.csv"
    src = resc if resc.exists() else dock
    if not src.exists():
        raise FileNotFoundError(
            "Ne rescoring_results.csv ne docking_results.csv var. "
            "Once 04_docking.py (ve mumkunse 05_rescoring.py) calistir.")
    # A75: eski adli (chemprop_pred) dosyalar da okunabilsin.
    df = C.eski_sutun_adlarini_cevir(pd.read_csv(src))
    C.check("temel tablo", src.name)
    C.check("satir sayisi", len(df))

    admet = config.RESULTS_DIR / "cmnpd_admet_full.csv"
    if admet.exists():
        a = pd.read_csv(admet)
        keep = [c for c in ("cmnpd_id", "source_name", "bbb_composite", "bbb_prob",
                            # A44: yakinlik da ASAMA 2'den buraya tasiniyor
                            "bbb_yakinlik",
                            "cns_mpo4_norm", "MW", "cLogP", "TPSA", "HBD", "HBA",
                            "RotB", "QED", "lipinski_violations", "pains",
                            # ETIKET FILTRELERI (ELEMEZ) -- aday basina
                            # GORUNUR olmak zorunda: kullanici "bu aday
                            # Brenk uyarisi tasiyor" bilgisini gormeli ama
                            # karari kendisi vermeli (A2 karar tablosu).
                            "brenk", "nih", "ghose_ok", "muegge_ok",
                            "sa_skoru", "np_skoru", "filtre_etiketleri",
                            # ADMET etiketleri (A22 P-gp, A23 hERG,
                            # A2 bes CYP): ELEMEZ, yalnizca gorunur olur.
                            *_ETIKET_KOLONLARI,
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
        raw = C.eski_sutun_adlarini_cevir(pd.read_csv(dl))
        want = ["cmnpd_id"] + [c for c in ("aktivite_tahmini", "model_backend")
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


# Göreli skorun hesaplanabilmesi için bir bileşende gereken en az molekül
# sayısı. 3 keyfi değil: 2 molekülde z-skorları zorunlu olarak tam +1/-1
# olur (hangi iki sayı olursa olsun), yani bilgi taşımaz.
GORELI_SKOR_EN_AZ_MOLEKUL = 3


def build_consensus(df: pd.DataFrame, min_components: int = 2
                    ) -> Tuple[pd.DataFrame, List[Dict[str, Any]],
                               Dict[str, Any]]:
    """Bilesen Z-skorlarinin agirlikli ortalamasi.

    ESKI DAVRANIS (kusur): hicbir bilesen kullanilamazsa RuntimeError
    atiyordu -- mesaji da "Onceki asamalarin ciktilarini kontrol et"
    diyordu. Oysa en sik sebep onceki asamalarin bozuk olmasi DEGIL,
    molekul sayisinin azligiydi: tek ligandla kosan biri asamanin
    coktugunu ve kendi kurulumunun bozuk oldugunu saniyordu.

    Iki sebebi artik AYIRIYOR:
      * kolon hic yok  -> gercek kusur, eskisi gibi RuntimeError
      * veri sekli      -> GORELI SKOR HESAPLANAMAZ; bu bir kusur DEGIL,
                           dogru cevap. Asama cokmez, consensus_z NaN
                           kalir ve siralama MUTLAK capaya (Vina kcal/mol)
                           gore yapilir.

    Neden 0.0 yazmak yanlisti: z-skoru 0.0 "ortalama" demektir. Tek
    molekulde "ortalama" diye bir sey yoktur; dogru cevap "hesaplanamaz".
    common.zscore 2'den az degerde 0.0 donduruyor (cokmemek icin) --
    o deger buraya hic ulasmasin diye esik burada tutuluyor.
    """
    used: List[Dict[str, Any]] = []
    zcols: List[Tuple[str, float]] = []
    atlanan: List[Dict[str, str]] = []
    for col, direction, weight in config.CONSENSUS_COMPONENTS:
        if col not in df.columns:
            print(f"    [atlandi] '{col}' kolonu yok")
            atlanan.append({"bilesen": col, "sebep": "kolon_yok"})
            continue
        vals = pd.to_numeric(df[col], errors="coerce")
        n_ok = int(vals.notna().sum())
        if n_ok < GORELI_SKOR_EN_AZ_MOLEKUL or vals.dropna().nunique() < 2:
            sebep = ("molekul_az" if n_ok < GORELI_SKOR_EN_AZ_MOLEKUL
                     else "degisim_yok")
            print(f"    [atlandi] '{col}': yeterli/degisken veri yok (n={n_ok})")
            atlanan.append({"bilesen": col, "sebep": sebep})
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
    durum: Dict[str, Any] = {"hesaplanabilir": True, "sebep": "",
                             "aciklama": "", "aciklama_tr": "",
                             "atlanan": atlanan,
                             "en_az_bilesen": int(min_components),
                             "en_az_molekul": GORELI_SKOR_EN_AZ_MOLEKUL}
    if len(zcols) < min_components:
        eksik_kolon = [a["bilesen"] for a in atlanan
                       if a["sebep"] == "kolon_yok"]
        if eksik_kolon:
            # GERCEK KUSUR: onceki asamalarin ciktisi yok. Eskisi gibi cok.
            raise RuntimeError(
                f"Konsensus icin en az {min_components} bilesen gerekli, "
                f"{len(zcols)} bulundu; su kolonlar hic yok: "
                f"{', '.join(eksik_kolon)}. Onceki asamalarin ciktilarini "
                "kontrol et.")
        # VERI SEKLI: hesaplanamaz, ama kusur yok.
        az = sum(1 for a in atlanan if a["sebep"] == "molekul_az")
        if az >= len(atlanan):
            sebep = "molekul_az"
            aciklama = (
                f"Siralanabilen molekul sayisi {len(df)}; goreli (Z) skor "
                f"icin en az {GORELI_SKOR_EN_AZ_MOLEKUL} gerekli. Z-skoru "
                "bir molekulun DIGER molekullere gore yerini soyler; "
                "kiyaslanacak molekul yoksa tanimsizdir.")
            aciklama_tr = (
                f"Sıralanabilen molekül sayısı {len(df)}; göreli (Z) skor "
                f"için en az {GORELI_SKOR_EN_AZ_MOLEKUL} gerekli. Z-skoru "
                "bir molekülün DİĞER moleküllere göre yerini söyler; "
                "kıyaslanacak molekül yoksa tanımsızdır.")
        else:
            sebep = "degisim_yok"
            aciklama = (
                "Molekuller bu bilesenlerde birbirinden ayrismiyor "
                "(skorlarin hepsi ayni). Z-skoru farki olcer; fark yoksa "
                "tanimsizdir.")
            aciklama_tr = (
                "Moleküller bu bileşenlerde birbirinden ayrışmıyor "
                "(skorların hepsi aynı). Z-skoru farkı ölçer; fark yoksa "
                "tanımsızdır.")
        durum.update({"hesaplanabilir": False, "sebep": sebep,
                      "aciklama": aciklama, "aciklama_tr": aciklama_tr})
        df["consensus_z"] = np.nan
        df["n_components_used"] = 0
        df["components_used"] = ""
        return df, used, durum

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
    return df, used, durum


def plot_top(df: pd.DataFrame, n: int = 15) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    top = df.head(n).iloc[::-1]
    # Hic sonlu consensus_z yoksa cubuk grafigi NaN cizer ve etiketlere
    # "nan" yazar. Yer tutucu, SEBEBI yaziyor.
    if top.empty or not np.isfinite(
            pd.to_numeric(top["consensus_z"], errors="coerce")).any():
        C.save_placeholder_fig(
            "06_consensus_top.png",
            "Konsensus Z-skoru HESAPLANAMADI (goreli skor icin molekul "
            "sayisi yetersiz ya da skorlar arasinda fark yok). Siralama "
            "mutlak capaya (Vina kcal/mol) gore yapildi.")
        return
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
    # ASAMA 2'nin ozeti: o kosumda GERCEKTEN uygulanan kapi ve kullanicinin
    # test secimi orada yazili (A69). Dosya yoksa bos sozluk doner ve
    # asagisi bugunku katalogtan okur.
    _s2 = C.read_summary("02_bbb_admet") or {}
    h = config.HEDEF
    cozum = config.hedef_cozum()
    lig = cozum.get("ligand_resname") or config.LIGAND_RESNAME or "?"
    # A26: baslik `hastalik` ile kurulmuyor artik -- bkz. config.hedef_baglami
    lines = [
        f"# {config.hedef_baglami()} / {h.ad} — Doğal Ürün Öncü Adayları",
        "",
        f"- Hedef: {h.gorunur_ad} (ChEMBL `{config.TARGET_CHEMBL_ID}`, "
        f"PDB `{config.PDB_ID}`, ko-kristal ligand `{lig}`)",
        f"- Ko-kristal ligand seçimi: {cozum.get('ligand_secim_yolu', '-')}",
        f"- Kilit cep rezidüleri: {len(config.kilit_rezidular())} "
        f"({config.kilit_rezidu_kaynagi()})",
        # A69: kapiyi kullanici da secebiliyor, bu yuzden ADI kosumun
        # kendi ASAMA 2 OZETINDEN okunuyor; yoksa (eski kosum) bugunku
        # katalogtan. Kodun bugunku varsayilanini yazmak, kapisi elle
        # degistirilmis bir kosumun raporuna YANLIS kapi adi koyardi.
        f"- Ön eleme kapısı: {_s2.get('kapi_adi') or config.kapi_adi()} "
        + ("(hedef CNS)" if config.BBB_GEREKLI
           else "(hedef CNS DEĞİL — BBB filtresi UYGULANMADI)"),
        # A3: kapinin ADI yetmiyor, NEDEN o kapi oldugu da raporda yazsin.
        f"- Bu kapı neden: {config.kapi_gerekcesi()}"
        + (f" Kaynak: {config.kapi_kaynagi()}"
           if config.kapi_kaynagi() else ""),
        f"- Bileşik kaynağı: CMNPD (https://www.cmnpd.org/)",
        f"- Redocking doğrulaması: {extra.get('redock_text', 'yapılmadı')}",
        f"- D-MPNN modeli: {extra.get('model_backend', '-')} | "
        f"test R² = {extra.get('test_r2', '-')} , RMSE = {extra.get('test_rmse', '-')}",
        f"- Konsensüs skoru: bileşen Z-skorlarının **ağırlıklı ortalaması** "
        f"(ağırlıklı toplam değil; eksik bileşenler ağırlık toplamından düşülür)",
        f"- Konsensüs bileşenleri: "
        + (", ".join(f"{u['component']}({'+' if u['direction'] > 0 else '-'}, "
                     f"w={u['weight']})" for u in used)
           or "**hiçbiri kullanılamadı**"),
        f"- Pozitif kontrol ({config.kontrol_adi()}) kalibrasyonu: "
        f"{extra.get('control_text', '-')}",
    ]
    if h.notlar:
        lines.append(f"- Hedefe özgü not: {h.notlar}")
    # A69: KULLANICININ KAPATTIGI TESTLER RAPORDA YAZAR. Kapali bir test
    # "temiz" degildir; raporu okuyan kisi hangi sorunun hic sorulmadigini
    # gormek zorunda. Hicbir sey kapatilmadiysa bu da YAZILIYOR -- sessiz
    # bir rapor, okuyanin "demek ki hepsi kosmus" diye varsaymasina
    # birakilamaz.
    _kapali = list(_s2.get("kapali_ozeti") or [])
    if _kapali:
        lines.append("- **BU KOŞUMDA VARSAYILANDAN AYRILAN AYARLAR:**")
        for _k in _kapali:
            lines.append(f"  - {_k}")
        lines.append("  - Farklı ayarlarla yapılmış iki koşumun sıraları "
                     "**birbiriyle kıyaslanamaz** (konsensüs skoru aynı "
                     "koşumdaki moleküllere göre hesaplanan göreli bir "
                     "skordur).")
    elif _s2:
        lines.append("- Test seçimi: varsayılan (hiçbir test kapatılmadı, "
                     "kapı katalogtaki kapıdır)")
    # Göreli skor hesaplanamadıysa bunu tablodan ÖNCE söyle: kullanıcı boş
    # bir kolona bakıp "hesap tutmamış" sanmasın.
    if extra.get("consensus_durumu"):
        lines.append(str(extra["consensus_durumu"]))
    if extra.get("referans_blogu"):
        lines.append(str(extra["referans_blogu"]))
    lines += [
        "",
        "## İlk 10 öncü aday",
        "",
        "| # | CMNPD ID | Chemprop pAct | Vina (kcal/mol) | CNNscore | CNNaffinity "
        "| MW | TPSA | "
        + ("BBB olasılık" if config.BBB_GEREKLI else "BBB olasılık (yok)")
        + " | " + " | ".join(_ETIKET_BASLIK) + " | kilit rezidü | "
        + ("Konsensüs Z — HESAPLANAMAZ"
           if extra.get("consensus_durumu") else "Konsensüs Z")
        + " |",
        "|---|----------|---------------|-----------------|----------|-------------"
        "|----|------|------|" + "---|" * len(_ETIKET_BASLIK)
        + "--------------|-------------|",
    ]

    def fmt(v, nd=2):
        try:
            if v is None or (isinstance(v, float) and not np.isfinite(v)):
                return "-"
            return f"{float(v):.{nd}f}"
        except (TypeError, ValueError):
            return "-" if v is None else str(v)

    def _etiket_hucresi(olasilik, yakinlik) -> str:
        """P-gp / hERG hucresi: olasilik + modelin bu molekule uzakligi.

        BOS HUCRE ILE 'BAKILMADI' AYRI. Model hic kosmadiysa "?" yaziyor;
        0.00 yazsaydik "olculdu ve temiz cikti" demis olurduk. Yildiz (*),
        modelin egitim kimyasinin DISINDA kalan molekulu isaretliyor: o
        satirdaki sayi bir olcum degil, bir ekstrapolasyon.
        """
        s = fmt(olasilik, 2)
        if s == "-":
            return "?"
        try:
            if yakinlik is not None and float(yakinlik) == float(yakinlik) \
                    and float(yakinlik) < 0.30:
                return s + " *"
        except (TypeError, ValueError):
            pass
        return s

    for row in top.itertuples(index=False):
        lines.append(
            f"| {getattr(row, 'consensus_rank', '-')} | {row.ligand_id} "
            f"| {fmt(getattr(row, 'aktivite_tahmini', None))} "
            f"| {fmt(getattr(row, 'vina_affinity', None))} "
            f"| {fmt(getattr(row, 'gnina_CNNscore', None), 3)} "
            f"| {fmt(getattr(row, 'gnina_CNNaffinity', None))} "
            f"| {fmt(getattr(row, 'MW', None), 1)} "
            f"| {fmt(getattr(row, 'TPSA', None), 1)} "
            f"| {fmt(getattr(row, 'bbb_prob', None), 2)} "
            + "".join(
                f"| {_etiket_hucresi(getattr(row, _a + '_prob', None), getattr(row, _a + '_yakinlik', None))} "
                for _a in _ETIKET_ADLARI)
            + (
            f"| {getattr(row, 'key_residue_hits', '-')} "
            f"| {fmt(getattr(row, 'consensus_z', None), 3)} |"))

    # ISARET ACIKLANMAZSA ISARET DEGIL. Tablodaki "*" ve "?" burada
    # tanimlaniyor; tanimsiz bir yildiz okuyucuyu yanlis yone goturur.
    lines += [
        "",
        "**ADMET etiket kolonları hakkında.** Bu sayılar OLASILIK "
        "tahminidir ve **hiçbir molekülü elemez** — adaylar listede bu "
        "sayılara bakılmadan sıralandı. P-gp (ABCB1) beyin damarı "
        "hücrelerindeki dışarı atma pompasıdır: bir molekül kan-beyin "
        "bariyerini geçse bile bu pompa onu kana geri atabilir, yani BBB "
        "geçişi tek başına \"beyinde kalıyor\" demek değildir. hERG (KCNH2) "
        "kalp ritmini düzenleyen potasyum kanalıdır ve tıkanması ciddi bir "
        "güvenlik sorunudur. Yüksek sayı = modelin \"etkiler\" dediği; "
        "`?` = model bu koşumda HİÇ ÇALIŞMADI (\"uyarı yok\" DEĞİL, "
        "\"bakılmadı\").",
        "",
        "**CYP kolonları ne ölçüyor, ne ölçmüyor.** CYP3A4, CYP2D6, "
        "CYP2C9, CYP2C19 ve CYP1A2 karaciğerde ilaçları parçalayan "
        "enzimlerdir. Buradaki sayı, molekülün o enzimi **baskılayıp** "
        "baskılamadığının tahminidir — yani bir **ilaç-ilaç etkileşimi** "
        "sorusu: \"bu molekül, hastanın aldığı başka bir ilacın yıkımını "
        "yavaşlatır mı?\" **Molekülün o enzimde yıkılıp yıkılmadığı "
        "ÖLÇÜLMEDİ.** O ayrı bir deney türüdür (metabolik kararlılık / "
        "substrat ölçümü) ve bu koşumun verisinde yoktur. Kolon adında "
        "bunun için \"inhibisyonu\" yazıyor.",
        "",
        "`*` **işareti önemlidir:** o molekül modelin eğitim kimyasının "
        "DIŞINDA kalıyor (eğitim setindeki en benzer moleküle Tanimoto "
        "benzerliği 0,30'un altında). Yanındaki sayı bir ölçüm değil, bir "
        "**ekstrapolasyondur** ve düşük olması güvence anlamına gelmez. "
        "Modeller ChEMBL'deki sentetik ilaç kimyasıyla eğitildi; deniz "
        "doğal ürünleri bu kimyadan yapısal olarak uzaktır. Ayrıntı ve "
        "ölçülen başarı: her uç nokta için `models/<ad>_model_card.json` "
        "(bu koşumda: "
        + ", ".join(f"`{_a}`" for _a in _ETIKET_ADLARI) + ").",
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
    ap.add_argument("--yan-hedef-yok", action="store_true",
                    help="Yan hedef (off-target) isaretlemesini atla")
    ap.add_argument("--yan-esik", type=float, default=config.YAN_HEDEF_ESIK,
                    help="Yan hedef uyari esigi, kcal/mol "
                         f"(varsayilan {config.YAN_HEDEF_ESIK})")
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
    df, used, zdurum = build_consensus(df)
    zcols = [f"z_{u['component']}" for u in used]
    if zdurum["hesaplanabilir"]:
        df = df.sort_values("consensus_z",
                            ascending=False).reset_index(drop=True)
        siralama_olcutu = "consensus_z (goreli)"
    else:
        # Goreli skor yok; MUTLAK capaya gore sirala. Vina afinitesi
        # kcal/mol: kucuk olan daha iyi. Vina da yoksa tabloyu oldugu gibi
        # birak -- uydurma bir sira vermektense sirasiz birakmak dogru.
        C.check("KONSENSUS Z-SKORU", "HESAPLANAMAZ", ok=False)
        print(f"        {zdurum['aciklama']}")
        print("        Bu bir cokme ya da kurulum hatasi DEGIL: az "
              "molekulde dogru cevap budur.")
        if "vina_affinity" in df.columns and df["vina_affinity"].notna().any():
            df = df.sort_values("vina_affinity",
                                ascending=True).reset_index(drop=True)
            siralama_olcutu = "vina_affinity (mutlak, kcal/mol)"
        else:
            df = df.reset_index(drop=True)
            siralama_olcutu = "siralanmadi (ne goreli ne mutlak olcut yok)"
        C.check("siralama olcutu", siralama_olcutu)
        C.warn("Rapordaki sira GORELI konsensuse gore DEGIL; "
               f"{siralama_olcutu} olcutune gore. Konsensus kolonu bos.")
    df["consensus_rank"] = np.arange(1, len(df) + 1)

    full_path = config.RESULTS_DIR / "consensus_ranking.csv"
    C.check("kullanilan bilesen sayisi", len(used), ok=len(used) >= 3)
    C.check("siralanan ligand", len(df))
    # NOT: `df` DISKE BURADA YAZILMIYOR. Referans esigi (2c) ve yan hedef
    # isaretlemesi (2d) kolon EKLIYOR; burada yazilsaydi o kolonlar
    # dosyaya hic girmezdi. Ilk yazdigimda tam olarak bu oldu: asama
    # dogru calisti, CSV eksik cikti. Yazim 2d'den sonra.

    # ---- Pozitif kontrol kalibrasyonu + KIYASLANABİLİRLİK DENETİMİ ----------
    # DÜZELTME (kritik): konsensüs, bileşen Z-skorlarının ağırlıklı ortalaması.
    # Kontrolün bazı bileşenleri NaN ise (eskiden aktivite_tahmini ve tüm BBB
    # kolonları NaN'dı) kontrol 2, adaylar 5 bileşenle skorlanıyor ve
    # "Erlotinib'in konsensüs sırası" bilimsel olarak yorumlanamıyordu.
    # Aşama 2 ve 3 artık kontrolü de aynı kod yolundan geçiriyor; burada
    # gerçekten öyle olup olmadığı DENETLENİYOR ve sonuç açıkça etiketleniyor.
    ctrl = df[df["is_control"] == 1]
    control_info: Dict[str, Any] = {"present": bool(not ctrl.empty)}
    if not ctrl.empty and not zdurum["hesaplanabilir"]:
        # Konsensus yoksa "kontrolun konsensus sirasi" diye bir sey de yok.
        # Ama MUTLAK kiyas her N'de gecerli: kontrolun kendi kcal/mol'u.
        control_info["comparable"] = False
        control_info["rank"] = int(ctrl["consensus_rank"].iloc[0])
        control_info["of"] = int(len(df))
        control_info["sebep"] = zdurum["sebep"]
        C.check(f"{kontrol_ad} var mi", "evet")
        if "vina_affinity" in ctrl.columns:
            kv = pd.to_numeric(ctrl["vina_affinity"], errors="coerce").iloc[0]
            if np.isfinite(kv):
                control_info["vina_affinity"] = float(kv)
                C.check(f"{kontrol_ad} Vina afinitesi",
                        f"{kv:.2f} kcal/mol (MUTLAK kiyas noktasi)")
                aday = pd.to_numeric(
                    df[df["is_control"] == 0]["vina_affinity"],
                    errors="coerce").dropna()
                if len(aday):
                    ustun = int((aday < kv).sum())
                    control_info["n_better_vina"] = ustun
                    C.check(f"{kontrol_ad}'den daha iyi baglanan aday",
                            f"{ustun} / {len(aday)} (yalnizca kcal/mol)")
        C.check("KONTROLUN KONSENSUS SIRASI", "YOK (konsensus hesaplanamadi)",
                ok=False)
    elif not ctrl.empty:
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

    # ---- REFERANS (POZITIF KONTROL) ESIGI ---------------------------------
    # Kullanicinin asil sordugu soru: "bu denizel molekul, klinikte
    # kullanilan ilactan iyi mi bagliyor?" Bu MUTLAK bir soru, o yuzden
    # konsensus hesaplanamasa bile yanitlanabiliyor.
    df, ref_ozet = referans_esigi_uygula(df, kontrol_ad)
    C.step("2c) Referans esigi")
    C.check("referans", f"{kontrol_ad} ({config.kontrol_kaynak_metni()})")
    if config.kontrol_chembl():
        C.check("referans kaynagi", config.kontrol_chembl())
    if ref_ozet["var"]:
        C.check("referans Vina afinitesi",
                f"{ref_ozet['ref_vina']:.2f} kcal/mol (ESIK)")
        C.check("esigin USTUNDE baglanan aday",
                f"{ref_ozet['n_ustunde']} / {ref_ozet['n_aday']}")
        if ref_ozet["en_iyi_delta"] is not None:
            C.check("en iyi fark",
                    f"{ref_ozet['en_iyi_delta']:+.2f} kcal/mol "
                    "(negatif = referanstan iyi)")
        C.warn("\"Referanstan iyi BAGLANIYOR\" ile \"referanstan iyi ILAC\" "
               "ayni sey DEGIL: Vina skoru secicilik, BBB gecisi, "
               "farmakokinetik ve toksisite olcmez.")
    else:
        C.check("referans esigi", f"YOK -- {ref_ozet.get('sebep', 'sebep yok')}",
                ok=False)

    # ---- YAN HEDEF (OFF-TARGET) ISARETLEMESI ------------------------------
    # Ayri bir hedefin TAMAMLANMIS kosumu varsa adaylar isaretlenir.
    # HICBIR SATIR SILINMEZ: bir adayi yan hedef uyarisi yuzunden atmak,
    # arastirmacinin goremedigi bir karar vermek olurdu.
    yan_ozet: Dict[str, Any] = {"atlandi": True, "sebep": "--yan-hedef-yok"}
    if not args.yan_hedef_yok:
        yanlar = config.yan_hedefler()
        try:
            import capraz_hedef as CH  # noqa: PLC0415
            df, yan_ozet = CH.yan_hedef_isaretle(df, yanlar, args.yan_esik)
            yan_ozet["atlandi"] = False
        except Exception as exc:  # noqa: BLE001
            # Yan hedef taramasi bir EK bilgidir; coktugunde asamayi
            # dusurmesi anlamsiz olurdu. Ama sessiz de kalmaz.
            yan_ozet = {"atlandi": True,
                        "sebep": f"{type(exc).__name__}: {exc}"}
        C.step("2d) Yan hedef (off-target) isaretlemesi")
        if yan_ozet.get("atlandi"):
            C.check("yan hedef taramasi", f"ATLANDI -- {yan_ozet['sebep']}",
                    ok=False)
        else:
            C.check("bakilan yan hedef",
                    ", ".join(yan_ozet["bakilan"]) or "HICBIRI",
                    ok=bool(yan_ozet["bakilan"]))
            # A71 / A21(a): "dogrudan yerlestirildi" ile "baska bir kosumun
            # tablosuyla birlestirildi" AYNI GUVENDE DEGIL. Ikisi tek bir
            # "bakildi" sozcugunde kaybolmasin.
            _dog = yan_ozet.get("dogrudan") or []
            _bir = [y for y in yan_ozet["bakilan"] if y not in _dog]
            if _dog:
                C.check("  DOGRUDAN yerlestirilerek olculen",
                        ", ".join(_dog) + " (gercek olcum: her aday "
                        "yerlestirildi)")
            if _bir:
                C.check("  baska bir kosumun tablosuyla BIRLESTIRILEN",
                        ", ".join(_bir) + " (olcum degil: aday ancak o "
                        "hedefin kendi elemesinden gectiyse gorunur)",
                        ok=None)
            for _h, _sebep in (yan_ozet.get("atlanan") or {}).items():
                C.check(f"  {_h}", f"atlandi -- {_sebep}", ok=False)
            # KAPSAM once yazilir: "0 isaret" cumlesi tek basina yaniltici.
            # Bir aday yan hedefin havuzuna hic girmediyse o aday icin
            # olcum YOKTUR; eski kod onu sessizce temiz sayiyordu (kusur 31).
            C.check("yan hedefte HIC olculmeyen aday",
                    f"{yan_ozet.get('n_hic_olculmeyen', 0)} / "
                    f"{yan_ozet['n_aday']} (bunlar icin 'temiz' DENMEZ)",
                    ok=yan_ozet.get("n_hic_olculmeyen", 0) == 0)
            C.check("kismen olculen aday",
                    f"{yan_ozet.get('n_kismen_olculen', 0)} / "
                    f"{yan_ozet['n_aday']}")
            for _h, _n in (yan_ozet.get("olcum_kapsami") or {}).items():
                C.check(f"  {_h} kapsami",
                        f"{_n} / {yan_ozet['n_aday']} aday olculdu",
                        ok=_n > 0)
            C.check("yan hedefte de siki baglanan aday",
                    f"{yan_ozet['n_isaretli']} / {yan_ozet['n_aday']} "
                    "(ISARETLENDI, silinmedi)")
            if yan_ozet.get("n_hic_olculmeyen"):
                C.warn("Olculmeyen adaylar 'temiz' DEGIL, 'bilinmiyor'. Yan "
                       "hedef taramasi iki BAGIMSIZ kosumu birlestiriyor; bir "
                       "aday yan hedefin kendi elemesinden ve ML siralamasindan "
                       "gecmediyse o hedefe hic yerlestirilmemistir. Gercekten "
                       "olcmek icin adaylari yan hedeflere dogrudan yerlestirmek "
                       "gerekir (DUZELTILECEKLER.md A20/A21).")
            if yan_ozet["n_isaretli"]:
                C.warn("Isaretli adaylar ELENMEDI. Yan hedef baglanmasi bir "
                       "UYARIDIR, bir hukum degil: ayni cebe baglanan iki "
                       "protein arasinda secicilik deneyle olculur.")

    # Butun kolonlar tamam: SIMDI yazilabilir.
    df.to_csv(full_path, index=False)
    C.check("konsensus dosyasi", full_path.name)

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
        show = [c for c in ("consensus_rank", "ligand_id", "aktivite_tahmini",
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
    if "aktivite_tahmini" in top:
        C.check("ilk 10 tahmini pActivity araligi",
                f"{top['aktivite_tahmini'].min():.2f} .. {top['aktivite_tahmini'].max():.2f}")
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
    extra["consensus_durumu"] = (
        "" if zdurum["hesaplanabilir"] else
        f"\n> **Konsensüs (göreli) skor bu koşuda HESAPLANAMADI.** "
        f"{zdurum.get('aciklama_tr') or zdurum['aciklama']}\n>\n> "
        f"Tablodaki `consensus_z` kolonu bu "
        f"yüzden boştur — **0.000 değil, yok**. Sıralama `{siralama_olcutu}` "
        f"ölçütüne göre yapıldı. Mutlak değerlendirme (kcal/mol ve pozitif "
        f"kontrolle kıyas) her molekül sayısında geçerlidir; bu koşuda da "
        f"tek güvenilir okuma odur.\n")
    # Referans esigi blogu: tablodan ONCE, cunku tablodaki ref_delta
    # kolonu neyin esigi oldugunu bilmeden okunamaz.
    if ref_ozet["var"]:
        _kc = config.kontrol_chembl()
        extra["referans_blogu"] = (
            f"\n> **Referans eşiği: {kontrol_ad}** "
            f"({config.kontrol_kaynak_metni()}"
            + (f", `{_kc}`" if _kc else "") + f") — "
            f"**{ref_ozet['ref_vina']:.2f} kcal/mol**.\n>\n"
            f"> Denizel adayların **{ref_ozet['n_ustunde']} / "
            f"{ref_ozet['n_aday']}** tanesi bu eşiğin ÜSTÜNDE bağlanıyor "
            f"(yani daha negatif afinite). Tablodaki `ref_delta` kolonu "
            f"adayın eşikten farkıdır: **negatif = referanstan iyi**.\n>\n"
            f"> Bu MUTLAK bir ölçüttür, konsensüs hesaplanamasa bile "
            f"geçerlidir. Ama sınırı da mutlaktır: *referanstan iyi "
            f"BAĞLANIYOR*, *referanstan iyi İLAÇ* demek değildir — Vina "
            f"skoru seçicilik, BBB geçişi, farmakokinetik ve toksisite "
            f"ölçmez.\n")
    else:
        extra["referans_blogu"] = (
            f"\n> **Referans eşiği YOK** — {ref_ozet.get('sebep', 'sebep yok')}. "
            f"Adayların klinikte kullanılan bir molekülle kıyası bu koşuda "
            f"YAPILAMADI; tablodaki skorlar yalnızca birbirleriyle "
            f"kıyaslanabilir.\n")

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
        # Referans esigi: MUTLAK, konsensus hesaplanamasa bile gecerli.
        "yan_hedef": yan_ozet,
        "referans": {**ref_ozet,
                     "kaynak": config.kontrol_kaynagi(),
                     "kaynak_metni": config.kontrol_kaynak_metni(),
                     "chembl": config.kontrol_chembl()},
        "consensus_durumu": ("hesaplandi" if zdurum["hesaplanabilir"]
                             else "HESAPLANAMAZ"),
        "consensus_hesaplanamama_sebebi": zdurum["sebep"] or None,
        "consensus_aciklama": (zdurum.get("aciklama_tr")
                               or zdurum["aciklama"] or None),
        "siralama_olcutu": siralama_olcutu,
        "atlanan_bilesenler": zdurum["atlanan"],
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
