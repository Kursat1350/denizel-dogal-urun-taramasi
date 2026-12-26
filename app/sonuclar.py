"""
sonuclar.py — pipeline ciktilarini arayuz icin okuyan katman.

HESAP YAPMAZ. Yalnizca results/ , logs/ , figures/ ve docking/ altindaki
dosyalari okur ve gosterilebilir hale getirir. Bir dosya yoksa "henuz
uretilmedi" der; asla varsayilan/uydurma deger uretmez.

Gradio'dan bagimsizdir: testler bu dosyayi dogrudan import eder.
"""

from __future__ import annotations

import html
import json
import sys
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

APP_DIR = Path(__file__).resolve().parent
SRC_DIR = APP_DIR.parent / "src"
sys.path.insert(0, str(SRC_DIR))

import config  # noqa: E402
import devam_paketi as DP  # noqa: E402

# ---------------------------------------------------------------------------
# Gosterilecek tablolar: arayuz adi -> (dosya, aciklama, tercih edilen kolonlar)
# ---------------------------------------------------------------------------
TABLOLAR: Dict[str, Tuple[Path, str, List[str]]] = {
    "Ilk 10 oncu aday": (
        config.RESULTS_DIR / "top10_lead_candidates.csv",
        "AŞAMA 6 cikisi — konsensus siralamasinin tepesi. Nihai liste budur.",
        ["consensus_rank", "ligand_id", "consensus_z", "aktivite_tahmini",
         # bbb_yakinlik (A44): BBB olasiligi TEK BASINA gosterilmiyor.
         # Dusuk yakinlik, o olasiligin bir tahmin degil bir
         # EKSTRAPOLASYON oldugu anlamina geliyor. Sitede yazdigi halde
         # burada yazmasaydi, Arat disaridan bakan bir kullanicidan DAHA
         # AZ sey gorurdu (A18: herkes ayni deneyimi yasar).
         "vina_affinity", "gnina_CNNscore", "gnina_CNNaffinity", "bbb_prob",
         "bbb_yakinlik", "MW", "TPSA", "key_residue_hits", "smiles"],
    ),
    "Tum konsensus siralamasi": (
        config.RESULTS_DIR / "consensus_ranking.csv",
        "Docking'i tamamlanan her ligand, konsensus skoruna gore sirali.",
        ["consensus_rank", "ligand_id", "consensus_z", "components_used",
         "aktivite_tahmini", "vina_affinity", "gnina_CNNscore", "bbb_prob",
         "bbb_yakinlik", "MW"],
    ),
    "Docking sonuclari": (
        config.RESULTS_DIR / "docking_results.csv",
        "AŞAMA 4 — Vina afiniteleri (kcal/mol, kucuk = iyi) ve kosu durumu.",
        ["vina_rank", "ligand_id", "vina_affinity", "vina_affinity_worst",
         "n_modes", "aktivite_tahmini", "status", "seconds", "cached", "error"],
    ),
    "Yeniden skorlama (GNINA)": (
        config.RESULTS_DIR / "rescoring_results.csv",
        "AŞAMA 5 — GNINA CNN skorlari ve PLIP etkilesim sayilari.",
        ["ligand_id", "vina_affinity", "gnina_CNNscore", "gnina_CNNaffinity",
         "n_hbond", "n_hydrophobic", "key_residue_hits"],
    ),
    # DUZELTME: asagidaki iki tabloda tercih edilen kolon adlari YANLISTI
    # (`ligand_id`, `clogp`, `rotb`, `bbb_pass`). Bu dosyalarda kimlik kolonu
    # `cmnpd_id`, tanimlayicilar `cLogP` / `RotB`, eleme etiketi `pass_mode`.
    # Hicbiri eslesmedigi icin siralama tercihi sessizce hicbir sey yapmiyor,
    # sonra 14 kolon siniri gelisigüzel kolonlari kirpiyordu.
    "Derin ogrenme skorlari": (
        config.RESULTS_DIR / "cmnpd_dl_scores_all.csv",
        "AŞAMA 3 — D-MPNN'in BBB filtresini gecen her bilesik icin tahmini.",
        ["cmnpd_id", "aktivite_tahmini", "model_backend", "source_name", "smiles"],
    ),
    "ADMET / BBB tablosu": (
        config.RESULTS_DIR / "cmnpd_admet_full.csv",
        "AŞAMA 2 — hesaplanan tanimlayicilar, kural kapisi ve BBB olasiligi.",
        ["cmnpd_id", "pass_mode", "bbb_composite", "bbb_prob", "cns_mpo4_norm",
         "MW", "cLogP", "TPSA", "HBD", "HBA", "RotB", "QED",
         "lipinski_violations", "bbb_rule_ok"],
    ),
    "Etkilesim profilleri": (
        config.RESULTS_DIR / "interaction_profiles.csv",
        "AŞAMA 5 — PLIP'in bulduğu rezidu bazli etkilesimler.",
        [],
    ),
    "Chemprop test tahminleri": (
        config.RESULTS_DIR / "chemprop_test_predictions.csv",
        "AŞAMA 3 — modelin HIC GORMEDIGI test kumesi: gercek vs tahmin.",
        [],
    ),
}

FIGUR_ACIKLAMA: Dict[str, str] = {
    "02_bbb_properties.png": "AŞAMA 2 — fizikokimyasal dagilimlar ve BBB sinirlari",
    "02_bbb_funnel.png": "AŞAMA 2 — eleme hunisi: hangi kuralda kac molekul dustu",
    # A75 (26 Aralik 2026): grafigin adi `03_chemprop_parity.png` idi.
    # chemprop bu kosumlarda kosmuyor (A70), ad yaniltiyordu; tarafsiz
    # ada cevrildi. ESKI AD DA BURADA: yayindaki bes hedefin ve daha
    # once indirilmis paketlerin grafigi hala eski adli ve o paketler
    # acildiginda aciklamasiz kalmamali.
    "03_aktivite_tahmini_parity.png":
        "AŞAMA 3 — test kumesi gercek vs tahmin (parite grafigi)",
    "03_chemprop_parity.png":
        "AŞAMA 3 — test kumesi gercek vs tahmin (parite grafigi; "
        "ESKI AD, 26 Aralik 2026'dan onceki kosumlar)",
    "03_score_distribution.png": "AŞAMA 3 — aday skorlarinin dagilimi",
    "04_vina_affinity.png": "AŞAMA 4 — Vina afinite dagilimi, kontrol isaretli",
    "05_gnina_vs_vina.png": "AŞAMA 5 — GNINA CNN skoru ile Vina afinitesi uyumu",
    "05_interaction_heatmap.png": "AŞAMA 5 — rezidu/ligand etkilesim isi haritasi",
    "06_consensus_top.png": "AŞAMA 6 — ilk adaylarin konsensus skorlari",
    "06_zscore_heatmap.png": "AŞAMA 6 — bilesen Z-skorlari isi haritasi",
    # DUZELTME: 06_consensus_ranking.py bu grafigi de uretiyor ama aciklamasi
    # yoktu, galeride ciplak dosya adiyla goruunuyordu.
    "06_score_correlation.png": "AŞAMA 6 — skorlama yontemleri arasi uyum "
                                "(Spearman)",
}

ASAMA_OZET: List[Tuple[int, str, str]] = [
    (0, "00_setup", "Kurulum ve ortam dogrulama"),
    (1, "01_data_prep", "Veri hazirlama (ChEMBL + CMNPD)"),
    (2, "02_bbb_admet", "BBB / ADMET on elemesi"),
    (3, "03_dl_screening", "Derin ogrenme taramasi (D-MPNN)"),
    (4, "04_docking", "Docking (AutoDock Vina)"),
    (5, "05_rescoring", "Yeniden skorlama (GNINA + PLIP)"),
    (6, "06_consensus_ranking", "Konsensus siralama"),
    (7, "07_yayinla", "Statik yayin (site/)"),
]


# ---------------------------------------------------------------------------
# Temel okuyucular
# ---------------------------------------------------------------------------
def _json_oku(yol: Path) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(yol.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return None


def ozet_oku(asama_adi: str) -> Optional[Dict[str, Any]]:
    return _json_oku(config.LOG_DIR / f"{asama_adi}_summary.json")


KOLON_SINIRI = 14     # ekranda gosterilecek en fazla kolon


def csv_oku(yol: Path, tercih: Optional[List[str]] = None,
            satir_siniri: int = 3000, kolon_siniri: Optional[int] = None):
    """CSV'yi DataFrame olarak oku; yoksa None.

    Tercih edilen kolonlar ONE alinir. Cok kolonlu tablolarda (konsensus
    tablosunun 31 kolonu var) basliklar okunamaz hale geldigi icin gosterim
    kirpilir — AMA kirpildigi tablo aciklamasinda ACIKCA yazilir ve tam dosya
    her zaman indirme paketinde bulunur.
    """
    import pandas as pd

    yol = Path(yol)
    if not yol.exists() or yol.stat().st_size == 0:
        return None
    try:
        df = pd.read_csv(yol)
    except Exception:  # noqa: BLE001
        return None
    # A75 (26 Aralik 2026): sutunun eski adi `chemprop_pred` idi. Daha
    # once indirilmis paketler ve yayindaki bes hedefin dosyalari hala
    # eski adi tasiyor; yeni adi arayan gosterim onlari bulamazdi.
    # Kural `src/common.py` icindeki ESKI_SUTUN_ADLARI ile AYNI; burada
    # elle duruyor cunku bu modul rdkit'li `common`i import etmiyor.
    if "chemprop_pred" in df.columns and "aktivite_tahmini" not in df.columns:
        df = df.rename(columns={"chemprop_pred": "aktivite_tahmini"})
    if tercih:
        onde = [c for c in tercih if c in df.columns]
        arka = [c for c in df.columns if c not in onde]
        df = df[onde + arka]
    if kolon_siniri and len(df.columns) > kolon_siniri:
        df = df.iloc[:, :kolon_siniri]
    if len(df) > satir_siniri:
        df = df.head(satir_siniri)
    return df


def tablo_getir(ad: str):
    """(DataFrame|None, aciklama_markdown) dondurur."""
    if ad not in TABLOLAR:
        return None, f"Bilinmeyen tablo: {ad}"
    yol, aciklama, tercih = TABLOLAR[ad]
    tam = csv_oku(yol, tercih)
    if tam is None:
        return None, (f"**{ad}** — henuz uretilmedi.\n\n`{yol.name}` yok. "
                      f"{aciklama}")
    df = csv_oku(yol, tercih, kolon_siniri=KOLON_SINIRI)
    kirpik = len(tam.columns) - len(df.columns)
    not_satiri = ""
    if kirpik > 0:
        not_satiri = (f"  \n<sub>Ekranda ilk {len(df.columns)} kolon var; "
                      f"{kirpik} kolon daha dosyada duruyor (indirme paketinde "
                      f"tamami).</sub>")
    satir_notu = ""
    if len(tam) >= 3000:
        satir_notu = "  \n<sub>Ilk 3000 satir gosteriliyor.</sub>"
    bilgi = (f"**{ad}** — {len(tam)} satir, {len(tam.columns)} kolon  \n"
             f"{aciklama}  \n"
             f"<sub>kaynak: `{yol}`</sub>{not_satiri}{satir_notu}")
    return df, bilgi


# ---------------------------------------------------------------------------
# Genel durum karti
# ---------------------------------------------------------------------------
def _yas(yol: Path) -> str:
    try:
        dk = (time.time() - yol.stat().st_mtime) / 60.0
    except OSError:
        return ""
    if dk < 60:
        return f"{dk:.0f} dk once"
    if dk < 1440:
        return f"{dk/60:.1f} saat once"
    return f"{dk/1440:.0f} gun once"


def asama_durumu() -> List[Dict[str, Any]]:
    """Her asama icin: bitti mi, ne zaman, en onemli bulgusu."""
    satirlar = []
    for no, ad, baslik in ASAMA_OZET:
        p = config.LOG_DIR / f"{ad}_summary.json"
        ozet = ozet_oku(ad) if p.exists() else None
        # DUZELTME (testte yakalandi): "bitti" karari `if ozet:` ile veriliyordu,
        # bu yuzden GECERLI ama bos bir ozet ({}) "ozet bozuk" olarak
        # gorunuyordu. Okunabilirlik ile dolulugu ayirmak gerekiyor.
        if not p.exists():
            durum = "bekliyor"
        elif ozet is None:
            durum = "ozet okunamadi"
        else:
            durum = "bitti"
        onemli = ""
        if ozet:
            if no == 0:
                eksik = ozet.get("blocking") or ozet.get("missing_required") or []
                onemli = ("ortam hazir" if ozet.get("ready")
                          else f"eksik: {', '.join(map(str, eksik)) or 'bilinmiyor'}")
            elif no == 1:
                ch = ozet.get("chembl") or {}
                cm = ozet.get("cmnpd") or {}
                onemli = (f"ChEMBL {ch.get('n_molecules', '?')} molekul, "
                          f"CMNPD {cm.get('n_molecules', '?')} bilesik")
            elif no == 2:
                onemli = (f"filtreyi gecen {ozet.get('n_passed', '?')} / "
                          f"{ozet.get('n_input', '?')} "
                          f"({ozet.get('pass_rate_pct', '?')}%)")
            elif no == 3:
                m = ozet.get("test_metrics") or {}
                onemli = (f"test RMSE {m.get('RMSE', '?')}, R² {m.get('R2', '?')}, "
                          f"docking'e {ozet.get('n_selected_for_docking', '?')} aday")
            elif no == 4:
                rd = ozet.get("redock_validation") or {}
                rmsd = rd.get("rmsd_top_pose")
                onemli = (f"redocking RMSD "
                          f"{'?' if rmsd is None else f'{float(rmsd):.3f}'} A, "
                          f"dock edilen {ozet.get('n_docked_ok', '?')}, "
                          f"basarisiz {ozet.get('n_failed', '?')}")
            elif no == 5:
                onemli = (f"GNINA skorlanan {ozet.get('n_rescored', '?')}"
                          f"{'' if ozet.get('gnina_used') else ' (GNINA YOK)'}, "
                          f"etkilesim motoru {ozet.get('interaction_engine', '?')}")
            elif no == 6:
                ci = ozet.get("control") or {}
                kiyas = ci.get("comparable")
                onemli = (f"siralanan {ozet.get('n_ranked', '?')}, "
                          f"kontrol sirasi {ci.get('rank', '?')}"
                          f"{'' if kiyas is not False else ' (KIYASLANAMAZ)'}")
            elif no == 7:
                # DUZELTME: AŞAMA 7 icin hic dal yoktu, "en onemli bulgu"
                # kolonu bos kaliyordu.
                onemli = (f"{ozet.get('n_compounds', '?')} bilesik yayinlandi"
                          f"{'' if ozet.get('gnina_used') else ' (CNN YOK)'}, "
                          f"klasor {ozet.get('output_dir', '?')}"
                          + (f", Colab seridi {ozet['colab_repo']}"
                             if ozet.get("colab_repo")
                             else ", Colab seridi YOK"))
        satirlar.append({
            "asama": no,
            "ad": baslik,
            "durum": durum,
            "ne zaman": _yas(p) if p.exists() else "",
            "en onemli bulgu": onemli,
        })
    return satirlar


def asama_durumu_df():
    """asama_durumu()'nun Gradio Dataframe'ine verilebilir hali."""
    import pandas as pd

    return pd.DataFrame(asama_durumu())


def protokol_karti() -> str:
    """Redocking dogrulamasi — bilimsel gecerliligin kapisi, en ustte durur."""
    rd = _json_oku(config.RESULTS_DIR / "redock_validation.json")
    if not rd:
        ozet = ozet_oku("04_docking") or {}
        rd = ozet.get("redock_validation") or None
    if not rd:
        return ("### Protokol dogrulamasi\n"
                "Henuz yapilmadi. AŞAMA 4 kosunca burada redocking RMSD'si "
                "cikacak. **Bu test gecmeden hicbir skor yorumlanmamalidir.**")
    if rd.get("skipped"):
        return ("### ⚠️ Protokol dogrulamasi ATLANDI\n"
                "`--skip-redock` verilmis. Docking kurulumunun deneysel pozu "
                "yeniden uretebildigi **gosterilmedi**; bu kosunun skorlari "
                "protokol dogrulamasi olmadan yorumlanmamalidir.")
    rmsd = rd.get("rmsd_top_pose")
    esik = rd.get("cutoff", config.REDOCK_RMSD_CUTOFF)
    gecti = rd.get("passed")
    if rmsd is None:
        return ("### Protokol dogrulamasi\nRedocking kosmus ama RMSD "
                "hesaplanamadi (poz RDKit'e cevrilemedi). Skorlar "
                "dogrulanmamis sayilir.")
    isaret = "GECTI" if gecti else "GECMEDI"
    renk = "✅" if gecti else "❌"
    sure = rd.get("seconds")
    ek = f"  \nRedocking Vina suresi: **{sure:.0f} s** (maliyet tahmini bundan turetiliyor)" if sure else ""
    return (f"### {renk} Protokol dogrulamasi: {isaret}\n"
            f"Kristal ligand "
            f"({config.hedef_cozum().get('ligand_resname') or config.LIGAND_RESNAME or '?'})"
            f" kendi cebinden "
            f"sokulup sifirdan geri baglandi.  \n"
            f"**RMSD = {float(rmsd):.3f} A** (esik < {float(esik):.1f} A), "
            f"simetri duzeltmeli ve **hizalama yapilmadan** olculdu.{ek}\n\n"
            f"<sub>Hizalayarak olculen RMSD yalnizca sekli karsilastirir; cebin "
            f"dogru yerinin bulundugunu gostermez. Bu yuzden hizalama yok.</sub>")


def genel_durum() -> str:
    parcalar: List[str] = []
    kok = config.PROJECT_ROOT
    parcalar.append(f"**Proje klasoru:** `{kok}`")
    parcalar.append(
        f"**Hedef:** {config.HEDEF.gorunur_ad} "
        f"(ChEMBL `{config.HEDEF.chembl_id}`, PDB `{config.HEDEF.pdb_id}`) "
        f"— on eleme kapisi: {config.kapi_adi()}"
        + ("" if config.BBB_GEREKLI else " (BBB elemesi UYGULANMAZ)"))
    # A3: kapinin gerekcesi ozet metninde de yaziyor.
    parcalar.append(f"**Bu kapi neden:** {config.kapi_gerekcesi()}")
    parcalar.append(f"**Bu hedefin klasoru:** `{config.HEDEF_KOK}`")

    girdi = []
    if config.INPUT_DIR.exists():
        disla = tuple(config.INPUT_EXCLUDE_PATTERNS)
        for p in sorted(config.INPUT_DIR.iterdir()):
            if p.is_file() and not any(x in p.name.lower() for x in disla):
                girdi.append(f"`{p.name}` ({p.stat().st_size/1e6:.1f} MB)")
    parcalar.append("**Bilesik kutuphanesi (input/):** " +
                    (", ".join(girdi) if girdi else
                     "**YOK** — CMNPD dosyasini yuklemeden AŞAMA 1 kosmaz."))

    # DUZELTME: bolen "7" olarak SABIT yaziliydi; AŞAMA 7 eklendikten sonra
    # 8 asama var, yani hepsi bittiginde "8 / 7" yaziyordu.
    biten = [s for s in asama_durumu() if s["durum"] == "bitti"]
    parcalar.append(f"**Tamamlanan asama:** {len(biten)} / {len(ASAMA_OZET)} "
                    f"({', '.join(str(s['asama']) for s in biten) or 'hicbiri'})")

    yayin = config.SITE_DIR / "index.html"
    if yayin.exists():
        parcalar.append(
            f"**Statik yayin (AŞAMA 7):** `{yayin}` hazir "
            f"({yayin.stat().st_size/1000:.0f} kB, {_yas(yayin)}). "
            f"Bu klasoru bir GitHub deposuna koyup Pages'i acmak yeterli.")
        # Iki katmanli yayinin ikinci katmani: ziyaretci kendi Colab
        # kotasiyla kosar. Serit eklenmediyse bunu burada da soyle, yoksa
        # kullanici sayfayi yayinlar ve butonun olmadigini sonra fark eder.
        oz7 = ozet_oku("07_yayinla") or {}
        if oz7.get("colab_repo"):
            parcalar.append(
                f"**Kendi molekulunu dene seridi:** acik → "
                f"`{oz7['colab_repo']}` ({oz7.get('colab_url', '')})")
        else:
            parcalar.append(
                "**Kendi molekulunu dene seridi:** YOK. Eklemek icin depo "
                "adini ver: `python src/07_yayinla.py --colab-depo "
                "kullanici/depo` (ya da GBM_COLAB_DEPO ortam degiskeni). "
                "Olu baglanti yayinlamamak icin serit otomatik eklenmiyor.")

    # Onbellege alinmis poz sayisi — kesilen kosunun ne kadarini kurtardigini
    # gosterir, kullanici "bastan mi basliyor" sorusunu kendisi yanitlayabilir.
    poz_dizin = config.DOCKING_DIR / "poses"
    if poz_dizin.exists():
        damga = len(list(poz_dizin.glob("*.stamp")))
        if damga:
            parcalar.append(f"**Onbellekteki docking pozu:** {damga} ligand "
                            f"(yeniden baslatsan bunlar tekrar dock edilmez)")
    return "\n\n".join(parcalar)


def secim_karti() -> str:
    """Bu kosumun HANGI KIPTE kostugunu ve kapinin ne yaptigini anlatir.

    NEDEN VAR (DUZELTILECEKLER A18 fark 2 ve 3): boru hatti girdi
    buyukligune gore iki ayri kipte calisiyor (havuz <= sinir ise
    `kontrol`: hepsi yerlestirilir; ustunde ise `tarama`: ust dilim) ve
    ADMET kapisi kucuk girdide "tamamlama" ile molekul geri aliyor,
    buyukte almiyor. Ikisi de dogru davranis, ama kullanici bunlari
    hicbir yerden GOREMIYORDU: ayni araci iki kere kullanip farkli
    davranis goruyor, sebebini bilemiyordu. Sayilar zaten asama 2 ve 3'un
    ozet JSON'larinda duruyordu; eksik olan, URUNDE yazmalariydi.
    """
    m2 = ozet_oku("02_bbb_admet") or {}
    m3 = ozet_oku("03_dl_screening") or {}
    if not m2 and not m3:
        return ("### Bu kosum nasil secildi\n"
                "AŞAMA 2 ve 3 henuz kosmadi; kostuklarinda burada hangi "
                "kipte calisildigi ve kapinin ne yaptigi yazacak.")

    satir = ["### Bu kosum nasil secildi"]

    kip = str(m3.get("secim_kipi") or "")
    havuz = m3.get("yerlestirilebilir_havuz")
    sinir = m3.get("hepsini_yerlestir_siniri")
    secilen = m3.get("n_selected_for_docking")
    taranan = m3.get("n_candidates_scored")
    if kip == "kontrol":
        satir.append(
            f"**Kip: KONTROL.** Yerlestirilebilir havuzda **{havuz}** "
            f"ligand vardi ve **hepsi yerlestirildi** — hicbiri siralamayla "
            f"elenmedi. Kip boyle secildi cunku havuz **{sinir}** ligandin "
            f"ALTINDA. Kendi molekullerini kontrol eden biri icin dogru "
            f"davranis budur: az sayida molekulde \"ust dilime girmedi\" "
            f"diye bir sey olmamali.")
    elif kip == "tarama":
        satir.append(
            f"**Kip: TARAMA.** Skorlanan **{taranan}** molekulun yalnizca "
            f"en iyi **{secilen}** tanesi yerlestirildi. Kip boyle secildi "
            f"cunku yerlestirilebilir havuz (**{havuz}** ligand) **{sinir}** "
            f"sinirinin USTUNDE; hepsini yerlestirmek gunler surerdi. "
            f"Yerlestirilmeyen molekuller **atilmadi**, skorlari tabloda "
            f"duruyor — yalnizca uc boyutlu yerlestirme yapilmadi.")
    elif kip == "elle":
        satir.append(f"**Kip: ELLE.** Aday sayisi elle verildi "
                     f"(**{secilen}**); kip otomatik secilmedi.")
    elif kip == "smoke":
        satir.append(f"**Kip: DUMAN TESTI.** Boru hattinin bastan sona "
                     f"calistigini gormek icin **{secilen}** molekulle "
                     f"kosuldu. Sonuclari bilimsel olarak okumayin.")
    elif m3:
        satir.append("**Kip:** bu kosumun ozetinde yazmiyor (eski kosum).")

    esik = m2.get("tamamlama_esigi")
    n_tam = m2.get("n_tamamlama")
    n_filtre = m2.get("n_filtreden_gecen")
    if esik is not None:
        if n_tam:
            satir.append(
                f"**ADMET/BBB kapisi:** kurali **{n_filtre}** ligand gecti. "
                f"Guvenlik agi esigi **{esik}** oldugu icin, kurali "
                f"gecmeyenlerden **{n_tam}** tanesi birlesik skora gore "
                f"geri alindi ve yine islendi. Bunlarin satirinda "
                f"`pass_mode = tamamlama` yazar — **atilmadilar**, ama "
                f"\"kurali gecti\" de sayilmazlar.")
        else:
            satir.append(
                f"**ADMET/BBB kapisi:** kurali **{n_filtre}** ligand gecti; "
                f"bu sayi guvenlik agi esiginin (**{esik}**) ustunde "
                f"oldugu icin **guvenlik agi hic calismadi**. Daha az "
                f"molekul gecseydi, kalanlar birlesik skora gore "
                f"tamamlanacakti.")

    # A18 fark 4: SUNUCU BUTCESI kullanicinin kosumunu kisabiliyor ve bu
    # hicbir yerde yazmiyordu. Butce bir operator ayari (GBM_BUTCE);
    # kullanici onu degistiremez ama kosumunda KAC MOLEKULUN
    # yerlestirilmedigini bilmek hakki. Sayilar zaten asama 3'un
    # ozetinde duruyordu.
    butce = m3.get("sunucu_butcesi")
    kesilen = m3.get("butce_yuzunden_yerlestirilmeyen")
    butcesiz = m3.get("butcesiz_secilecekti")
    if butce:
        if kesilen:
            satir.append(
                f"**Sunucu butcesi:** bu kurulum paylasimli ve koşum basina "
                f"**{butce}** yerlestirme ayrilmis. Butce olmasaydi "
                f"**{butcesiz}** molekul yerlestirilecekti; **{kesilen}** "
                f"tanesi SUNUCU YOGUN oldugu icin yerlestirilmedi. Bunlar "
                f"elenmedi — skorlari tabloda duruyor, yalnizca uc boyutlu "
                f"yerlestirme yapilmadi. Bu bir bilimsel karar degil, "
                f"kurulumun kapasite siniri; sunucuyu kuran kisi belirler "
                f"(`GBM_BUTCE`).")
        else:
            satir.append(
                f"**Sunucu butcesi:** bu kurulum paylasimli (kosum basina "
                f"**{butce}** yerlestirme), ama bu kosumda butce hicbir "
                f"molekulu kesmedi.")
    elif m3:
        satir.append("**Sunucu butcesi:** kapali — yerlestirme sayisini "
                     "yalnizca yukaridaki kip belirledi.")

    satir.append("<sub>Bu iki karar da girdinin BUYUKLUGUNE gore degisir. "
                 "Ayni araci farkli sayida molekulle kosarsan davranis "
                 "farkli olabilir; sebebi burada yazar.</sub>")
    return "\n\n".join(satir)


def kurulum_karti() -> str:
    """Bu KURULUMUN ayarlari: sunucuyu kuran kisinin verdigi kararlar.

    NEDEN VAR (DUZELTILECEKLER A18 fark 4): projenin bir "operator yolu"
    vardi -- ortam degiskenleri, butce, onbellek paylasimi, temizlik,
    Colab deposu -- ve hicbiri arayuzde gorunmuyordu. A18'in ilkesi
    "Arat ve dis kullanici AYNI deneyimi yasar": bir ayar kullanicinin
    kosumunu etkiliyorsa, onu degistiremese bile GORMELI.

    Bu kart hicbir sey degistirmiyor; yalnizca yaziyor. Degistirilebilir
    olmasi gerekenler ayri bir is (A27 ve A20).
    """
    satir = ["### Bu kurulumun ayarlari",
             "Asagidakileri **sunucuyu kuran kisi** belirler. Buradan "
             "degistirilemezler, ama kosumunu nasil etkilediklerini "
             "bilmen icin yaziyorlar."]
    # TABLO TEK PARCA olmali: satirlar "\n\n" ile birlestirilirse
    # aralarina bos satir girer ve Markdown tabloyu tablo olarak
    # gostermez (duz metin olur).
    tablo = ["| Ayar | Bu kurulumda | Kosumuna etkisi |",
             "|---|---|---|"]

    butce = int(getattr(config, "YERLESTIRME_BUTCESI", 0) or 0)
    tablo.append(
        f"| Yerlestirme butcesi | "
        f"{'**' + str(butce) + '** / tur' if butce else 'kapali'} | "
        + ("Sunucu paylasimli: ayni anda cok kullanici varsa kosum basina "
           "dusen yerlestirme sayisi kisilir. Kesilen molekuller ELENMEZ."
           if butce else
           "Yerlestirme sayisini yalnizca girdinin buyuklugu belirler.")
        + " |")

    yanlar = config.yan_hedefler()
    tablo.append(
        f"| Olculen yan hedefler | "
        f"{', '.join(y.upper() for y in yanlar) if yanlar else 'yok'} | "
        "Adaylarin istenmeyen sekilde baglanip baglanmadigi bu "
        "hedeflerde olculur. Listede olmayan bir yan etki OLCULMEZ. |")

    tablo.append(
        f"| CNN yeniden skorlama | "
        f"{'acik' if getattr(config, 'GNINA_ETKIN', True) else 'KAPALI'} | "
        "Acikken GNINA/PLIP ile ikinci bir skor hesaplanir. Kapaliysa "
        "siralama yalnizca Vina skoruna dayanir. |")

    try:
        import onbellek as OB
        paylasim = OB._ligand_paylasimi()
    except Exception:
        paylasim = None
    tablo.append(
        f"| Ligand onbellegi paylasimi | "
        f"{'ACIK' if paylasim else 'kapali' if paylasim is not None else '—'}"
        " | "
        + ("ACIK: yukledigin dosyadan turetilen 3B yapilar baska "
           "kullanicilarla PAYLASILIR. Acik kutuphanelerle calisan "
           "kurulumlar icindir."
           if paylasim else
           "Kapali: yukledigin molekullerden turetilen 3B yapilar yalnizca "
           "senin alaninda kalir; kimse gormez.")
        + " |")

    tablo.append(
        f"| Cikti koku | `{config.PROJECT_ROOT}` | "
        "Kosumun dosyalari bu makinede buraya yazilir. |")

    # Veri omru: kullanicinin BILMESI GEREKEN sey. Alani bir sure sonra
    # silinecekse bunu once soylemek gerekir, silindikten sonra degil.
    try:
        import temizlik as TEM
        alan_gun = getattr(TEM, "ALAN_GUN", None)
        onb_gun = getattr(TEM, "ONBELLEK_GUN", None)
    except Exception:
        alan_gun = onb_gun = None
    if alan_gun:
        tablo.append(
            f"| Calisma alaninin omru | **{int(alan_gun)}** gun | "
            f"Bu kadar gun hic dokunulmayan calisma alanlari temizlikte "
            f"silinebilir (onbellek girdileri: {int(onb_gun)} gun). "
            f"Kosusu SUREN ya da kuyrukta bekleyen alan silinmez. "
            f"Saklamak istedigin sonuclari indir. |")

    depo = getattr(config, "COLAB_DEPO", None)
    tablo.append(
        f"| Colab deposu | {('`' + depo + '`') if depo else 'ayarlanmamis'} | "
        + ("Yayinlanan sayfadaki \"kendi molekulunu dene\" dugmesi bu "
           "depoya gider." if depo else
           "\"Kendi molekulunu dene\" seridi yayinlanmaz: olu bir "
           "baglanti koymaktansa hic koymamak secildi.")
        + " |")

    satir.append("\n".join(tablo))
    satir.append("<sub>Bu ayarlarin kullanici tarafindan secilebilir olmasi "
                 "ayri bir acik is (DUZELTILECEKLER A20 ve A27).</sub>")
    return "\n\n".join(satir)


def model_karti() -> str:
    """Hangi model nasil egitildi — arayuzde en cok sorulan sey bu."""
    m3 = ozet_oku("03_dl_screening") or {}
    m2 = ozet_oku("02_bbb_admet") or {}
    m5 = ozet_oku("05_rescoring") or {}
    met = m3.get("test_metrics") or {}
    bolme = m3.get("split") or {}
    kart = m2.get("bbb_model_card") or {}
    satir = [
        "| Model | Ne yapar | Nasil egitilir | Bu kosudaki durumu |",
        "|---|---|---|---|",
        (f"| **Chemprop D-MPNN** | ChEMBL {config.HEDEF.ad} verisinden "
         "pActivity tahmini | "
         "HER kosuda sifirdan egitilir (model klasoru silinir) | "
         f"motor `{m3.get('model_backend', '—')}`, test RMSE "
         f"{met.get('RMSE', '—')}, R² {met.get('R2', '—')}, "
         f"bolme {bolme.get('type', config.SPLIT_TYPE)} |"),
        # BBB modeli yalnizca CNS hedeflerinde egitilir; CNS olmayan bir
        # hedefte "egitim — molekul" yazmak modelin kosulup basarisiz
        # oldugu izlenimi veriyordu. Artik sebebi yaziyor.
        ("| **BBB RandomForest** | kan-beyin bariyeri gecisi olasiligi | "
         "BIR KEZ egitilip `models/bbb_rf.joblib` icine yazilir, sonraki "
         "kosularda yeniden kullanilir | "
         + (f"egitim {kart.get('n_train', '—')} molekul, "
            f"test ROC-AUC {kart.get('test_roc_auc', '—')}"
            if config.BBB_GEREKLI else
            f"KULLANILMADI — {config.HEDEF.ad} bir CNS hedefi degil, "
            f"eleme {config.kapi_adi()} ile yapildi")
         + " |"),
        ("| **GNINA CNN** | pozu 3B evrisimli ag ile yeniden skorlar | "
         "HIC egitilmez — agirliklar binary'nin icinde donmus gelir | "
         f"{'kullanildi' if m5.get('gnina_used') else 'henuz kullanilmadi'}, "
         "yalnizca cikarim |"),
    ]
    return ("### Icindeki uc model\n" + "\n".join(satir) +
            "\n\n<sub>Geri besleme dongusu **yoktur**: arayuzu kac kez "
            "kullanirsan kullan model kendi kendini iyilestirmez. Bu bilincli "
            "bir tercih — ayni girdi ayni cikti, tekrarlanabilirlik icin.</sub>")


# ---------------------------------------------------------------------------
# 3B poz goruntuleyici (3Dmol.js)
# ---------------------------------------------------------------------------
def _sdf_bloklari() -> Dict[str, str]:
    """docking_poses_best.sdf'i ligand adina gore bloklara ayir.

    RDKit kullanmaz: SDF'in '$$$$' ayiricisi ve ilk satirdaki basliga (export
    sirasinda _Name = ligand_id yaziliyor) dayanir. Arayuzun agir kimya
    paketlerine ihtiyac duymamasi icin boyle.
    """
    yol = config.DOCKING_DIR / "docking_poses_best.sdf"
    if not yol.exists():
        return {}
    try:
        metin = yol.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    out: Dict[str, str] = {}
    for parca in metin.split("$$$$"):
        if not parca.strip():
            continue
        satirlar = parca.lstrip("\n").splitlines()
        if not satirlar:
            continue
        ad = satirlar[0].strip() or f"poz_{len(out)+1}"
        out[ad] = parca.lstrip("\n").rstrip() + "\n$$$$\n"
    return out


def poz_adlari() -> List[str]:
    """Pozu olan ligandlar — mumkunse konsensus/afinite sirasinda."""
    bloklar = _sdf_bloklari()
    if not bloklar:
        return []
    sirali: List[str] = []
    for yol, kolon, artan in (
            (config.RESULTS_DIR / "consensus_ranking.csv", "consensus_rank", True),
            (config.RESULTS_DIR / "docking_results.csv", "vina_affinity", True)):
        df = csv_oku(yol)
        if df is not None and "ligand_id" in df.columns and kolon in df.columns:
            df = df.sort_values(kolon, ascending=artan, na_position="last")
            sirali = [str(x) for x in df["ligand_id"].tolist()]
            break
    sonuc = [ad for ad in sirali if ad in bloklar]
    sonuc += [ad for ad in bloklar if ad not in sonuc]
    return sonuc


def _reseptor_kirp(ligand_sdf: str, yaricap: float = 16.0) -> Tuple[str, List[str]]:
    """Reseptorden yalnizca ligandin yakinindaki rezidulerin atomlarini al.

    Tum reseptoru (2497 atom) her goruntulemede tarayiciya gommek gereksiz;
    hem yavas hem de cebi gormeyi zorlastiriyor. Saf Python PDB ayristirma —
    ek paket yok.
    """
    rec = config.DOCKING_DIR / "receptor_clean.pdb"
    if not rec.exists():
        rec = config.DOCKING_DIR / "receptor_h.pdb"
    if not rec.exists():
        return "", []

    # Ligand koordinatlari: SDF sayac satirindan sonraki atom bloku.
    # MDL V2000 atom satiri %10.4f x3 sabit kolonludur; RDKit boyle yazar.
    # Yine de kolon kaymasina DAYANIKLI olmasi icin kolon dilimi tutmazsa
    # bosluga gore ayirmaya dusulur (baska araclarin yazdigi SDF'ler icin).
    nokta: List[Tuple[float, float, float]] = []
    satirlar = ligand_sdf.splitlines()
    if len(satirlar) > 4:
        try:
            n_atom = int(satirlar[3][0:3])
        except (ValueError, IndexError):
            n_atom = 0
        for ln in satirlar[4:4 + n_atom]:
            try:
                nokta.append((float(ln[0:10]), float(ln[10:20]), float(ln[20:30])))
                continue
            except (ValueError, IndexError):
                pass
            parcalar = ln.split()
            if len(parcalar) >= 4:
                try:
                    nokta.append((float(parcalar[0]), float(parcalar[1]),
                                  float(parcalar[2])))
                except ValueError:
                    continue
    if not nokta:
        return "", []

    r2 = yaricap * yaricap
    tutulan: List[str] = []
    yakin_rez: set = set()
    try:
        ham = rec.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return "", []
    for ln in ham:
        if not ln.startswith(("ATOM", "HETATM")):
            continue
        try:
            x, y, z = float(ln[30:38]), float(ln[38:46]), float(ln[46:54])
        except ValueError:
            continue
        for lx, ly, lz in nokta:
            if (x - lx) ** 2 + (y - ly) ** 2 + (z - lz) ** 2 <= r2:
                tutulan.append(ln)
                yakin_rez.add(f"{ln[17:20].strip()}{ln[22:26].strip()}")
                break
    return "\n".join(tutulan) + "\n", sorted(yakin_rez)


def goruntuleyici_html(ligand_id: Optional[str]) -> str:
    """3Dmol.js ile cep + poz goruntuleyici (iframe srcdoc icinde)."""
    if not ligand_id:
        return ("<div style='padding:1rem;opacity:.7'>Poz yok. AŞAMA 4 kosunca "
                "<code>docking/docking_poses_best.sdf</code> uretilir ve "
                "buradan 3B olarak incelenir.</div>")
    bloklar = _sdf_bloklari()
    lig = bloklar.get(ligand_id)
    if lig is None:
        return f"<div style='padding:1rem'>'{html.escape(ligand_id)}' icin poz bulunamadi.</div>"

    cep, yakin = _reseptor_kirp(lig)
    kilit = [r for r in config.kilit_rezidular() if r in yakin]
    # 3Dmol'un JS dizgi literaline guvenli gomme
    lig_js = json.dumps(lig)
    cep_js = json.dumps(cep)
    kilit_js = json.dumps(kilit)

    belge = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<script src="https://cdn.jsdelivr.net/npm/3dmol@2.4.0/build/3Dmol-min.js"></script>
<style>
 html,body{{margin:0;padding:0;height:100%;background:#0b0f14;color:#dfe6ee;
   font:0.8125rem/1.5 system-ui,-apple-system,Segoe UI,sans-serif}}
 #gv{{position:absolute;inset:0}}
 #bilgi{{position:absolute;left:10px;top:10px;z-index:9;background:rgba(10,14,20,.78);
   padding:8px 11px;border-radius:8px;max-width:62%;backdrop-filter:blur(4px)}}
 #dugmeler{{position:absolute;right:10px;top:10px;z-index:9;display:flex;gap:6px}}
 button{{background:#1b2735;color:#dfe6ee;border:1px solid #2f4258;border-radius:6px;
   padding:5px 9px;cursor:pointer;font:0.75rem system-ui}}
 button:hover{{background:#24344a}}
 .k{{color:#7fd4a2}}
</style></head><body>
<div id="gv"></div>
<div id="bilgi"><b>{html.escape(ligand_id)}</b><br>
  Cepteki rezidu: {len(yakin)} &nbsp;|&nbsp; kilit rezidu teması:
  <span class="k">{html.escape(', '.join(kilit)) or 'yok'}</span></div>
<div id="dugmeler">
  <button onclick="mod('cubuk')">cubuk</button>
  <button onclick="mod('cizgi')">cizgi</button>
  <button onclick="mod('yuzey')">yuzey</button>
  <button id="hdug" onclick="hidrojen()">H goster</button>
  <button onclick="gv.zoomTo({{model: lm}});gv.zoom(0.8);gv.render()">ortala</button>
</div>
<script>
var gv = $3Dmol.createViewer("gv", {{backgroundColor: "#0b0f14"}});
var CEP = {cep_js}, LIG = {lig_js}, KILIT = {kilit_js};
if (CEP.length) gv.addModel(CEP, "pdb");
gv.setStyle({{}}, {{cartoon: {{color: "#3d5a73", opacity: 0.55}}}});
gv.addStyle({{resn: KILIT.map(function(s){{return s.replace(/[0-9]/g,"");}})}},
            {{stick: {{radius: 0.12, colorscheme: "grayCarbon"}}}});
var lm = gv.addModel(LIG, "sdf");
// Hidrojenler varsayilan olarak GIZLI: docking pozunda bilgi tasimazlar ve
// agir atom iskeletini okunmaz hale getiriyorlar. Dugmeyle acilir.
var hVar = true, bicim = "cubuk";

function ligandSecimi() {{
  return hVar ? {{model: lm}} : {{model: lm, not: {{elem: "H"}}}};
}}

function ligandCiz() {{
  gv.setStyle({{model: lm}}, {{}});
  var sec = ligandSecimi();
  if (bicim === "cizgi") {{
    gv.setStyle(sec, {{line: {{linewidth: 2.5, colorscheme: "cyanCarbon"}}}});
  }} else {{
    gv.setStyle(sec, {{stick: {{radius: 0.19, colorscheme: "cyanCarbon"}}}});
    gv.addStyle(sec, {{sphere: {{radius: 0.28, colorscheme: "cyanCarbon"}}}});
  }}
  gv.render();
}}

function mod(t) {{
  if (t === "yuzey") {{
    gv.removeAllSurfaces();
    if (CEP.length)
      gv.addSurface($3Dmol.SurfaceType.VDW,
                    {{opacity: 0.72, color: "#4a6b86"}}, {{model: 0}});
    gv.render();
    return;
  }}
  bicim = t;
  ligandCiz();
}}

function hidrojen() {{
  hVar = !hVar;
  document.getElementById("hdug").textContent = hVar ? "H gizle" : "H goster";
  ligandCiz();
}}

hVar = false;
ligandCiz();
gv.zoomTo({{model: lm}});
gv.zoom(0.8);
gv.render();
</script></body></html>"""
    kacis = html.escape(belge, quote=True)
    return (f'<iframe srcdoc="{kacis}" style="width:100%;height:520px;border:0;'
            f'border-radius:10px" sandbox="allow-scripts"></iframe>')


# ---------------------------------------------------------------------------
# Figurler ve indirme paketi
# ---------------------------------------------------------------------------
def figurler() -> List[Tuple[str, str]]:
    """(dosya_yolu, aciklama) — var olan PNG'ler, uretilme sirasinda."""
    out: List[Tuple[str, str]] = []
    if not config.FIG_DIR.exists():
        return out
    for p in sorted(config.FIG_DIR.glob("*.png")):
        out.append((str(p), FIGUR_ACIKLAMA.get(p.name, p.name)))
    return out


def top10_metni() -> str:
    p = config.RESULTS_DIR / "top10_summary.md"
    if not p.exists():
        return ("`results/top10_summary.md` henuz yok — AŞAMA 6 kosmadi.\n\n"
                "Bu dosya ilk 10 adayi, hangi bilesenlerle siralandiklarini ve "
                "onerilen deneysel sonraki adimlari icerir.")
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return f"Okunamadi: {exc}"


def yayin_yolu() -> Path:
    """Bu calisma alaninin AŞAMA 7 ciktisi."""
    return config.SITE_DIR / "index.html"


def yayin_sayfasi() -> Tuple[str, str]:
    """Kullanicinin KENDI sonuc sayfasi. Doner: (goruntuleme HTML'i, mesaj).

    NEDEN VAR (A18 fark 9): AŞAMA 7 kullanicinin alaninda da kosuyor ve
    `<alan>/site/index.html` uretiyor, yani rapor ZATEN vardi. Ama arayuz
    onu yalnizca "bu klasoru bir GitHub deposuna koyabilirsin" diye
    ANLATIYORDU. Sonuc: projeyi kuran kisinin sonuclari onkosilico.me'de
    okunabilir haldeyken, arastirmacininki bir dosya yolu olarak kaliyordu.
    Ayni arac, iki ayri deneyim.

    SAYFA IFRAME ICINE KONUYOR, arayuzun icine dokulmuyor. Sebep olculebilir:
    site kendi <style> blogunu tasiyor ve Gradio sayfasina dogrudan
    gomuldugunde o CSS arayuzun kendi bilesenlerini de boyar. iframe ayrica
    sayfayi kendi kaynaginda tutar.
    """
    p = yayin_yolu()
    if not p.exists():
        return ("", "Bu calisma alaninda henuz bir sonuc sayfasi yok. "
                    "AŞAMA 7 (statik yayin) kostugunda burada gorunecek.")
    try:
        icerik = p.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return "", f"Sayfa okunamadi: {exc}"
    # srcdoc bir HTML OZNITELIGI; icerigin tirnaklari kacirilmazsa sayfa
    # oznitelikten tasar ve iframe bos gorunur (sessiz bir kusur olurdu).
    kacirilmis = html.escape(icerik, quote=True)
    cerceve = (
        f'<iframe srcdoc="{kacirilmis}" '
        f'style="width:100%;height:70vh;border:1px solid #d0d7de;'
        f'border-radius:8px;background:#fff" '
        f'title="Bu calisma alaninin sonuc sayfasi"></iframe>')
    return cerceve, (f"`{p}` — {p.stat().st_size/1000:.0f} kB, {_yas(p)}. "
                     f"Asagidaki sayfa, bu araci kuran kisinin "
                     f"onkosilico.me'de yayinladigi sayfayla **ayni koddan** "
                     f"uretildi; tek fark icindeki molekullerin senin "
                     f"olmasi.")


def yayin_indir() -> Tuple[Optional[str], str]:
    """Sonuc sayfasini tek dosya olarak indirilebilir yap. (yol, mesaj)."""
    p = yayin_yolu()
    if not p.exists():
        return None, ("Sonuc sayfasi henuz uretilmedi (AŞAMA 7 kosmadi).")
    return str(p), (f"`index.html` tek basina acilabilir: icinde tablolar, "
                    f"yontem ve sinirlar var, disaridan hicbir dosya "
                    f"istemiyor.")


def _paket_hedefi(kapsam: str) -> Path:
    dizin = config.LOG_DIR / "arayuz"
    dizin.mkdir(parents=True, exist_ok=True)
    return dizin / (f"onkosilico_{config.HEDEF.anahtar}_{kapsam}_"
                    f"{time.strftime('%Y%m%d_%H%M')}.zip")


def _paketle(kapsam: str) -> Tuple[Optional[str], str]:
    """Paketlemenin TEK yolu: src/devam_paketi.py.

    ESKIDEN burada ayri bir zip uretici vardi ve paketin icinde ne oldugunu
    yalnizca o biliyordu. Iki ayri paketleyici tutmak, yuklenen bir paketin
    "taninmayan dosya" diye atlanmasina ya da -- daha kotusu -- kunyesiz
    acilmasina yol acardi. Artik tek kod yolu var: indiren de, geri yukleyen
    de ayni listeye bakiyor.
    """
    try:
        bilgi = DP.paket_yap(config.PROJECT_ROOT, config.HEDEF.anahtar,
                             _paket_hedefi(kapsam), kapsam)
    except FileNotFoundError:
        return None, ("Paketlenecek sonuc yok: bu calisma alaninda henuz "
                      "tamamlanmis bir asama cikti uretmemis. Once bir kosu "
                      "baslat.")
    except (OSError, ValueError) as e:
        return None, f"Paket uretilemedi: {e}"
    return bilgi["zip_yolu"], DP.ozet_metni(bilgi)


def paket_yap() -> Tuple[Optional[str], str]:
    """Sonuc paketi: tablolar, grafikler, sonuc sayfasi, en iyi pozlar."""
    return _paketle("sonuc")


def devam_paketi_yap() -> Tuple[Optional[str], str]:
    """Devam paketi: sonuclara EK olarak ara dosyalar (A38 madde 9b).

    Bunu indiren kullanici, Colab oturumu kapandiktan sonra yeni bir
    oturumda paketi geri yukleyip kaldigi asamadan devam edebiliyor.
    """
    return _paketle("devam")


def ara_paketi_yap() -> Tuple[Optional[str], str]:
    """Yalnizca sonuc tablolari — kendiliginden indirme icin kucuk paket.

    A40 madde 8-b. Neden tam devam paketi DEGIL: olculdu, 12 ligandlik bir
    devam paketi 4,7 MB zip ediyor (ligand basina ~0,4 MB), ayni veriden
    'ara' paketi 89 KB. 200 ligandlik bir kosuda devam paketi ~80 MB'a
    cikar; onu her on dakikada bir gradio.live tunelinden indirtmek hem
    yavas hem anlamsiz olurdu. Kosunun CEVABI tablolarda ve o tablolar
    kucuk. Devam ETMEK icin gereken buyuk paket elle indiriliyor.
    """
    return _paketle("ara")


# ---------------------------------------------------------------------------
# A40 madde 8-b: KENDILIGINDEN INDIRME (yedek katman)
# ---------------------------------------------------------------------------
# Uc katmanli kaydetmenin ikinci katmani. Birinci katman Drive (acikken en
# iyisi), ucuncu katman proje sunucusu (Arat'in istegiyle ERTELENDI). Bu
# katman arada duruyor: Drive'a baglanmayan kullanicinin elinde, oturum
# kapandiginda, en azindan son tablolar kalsin.
#
# DURUSTCE SINIRLARI: (1) sekme acik olmali, kapanirsa indirme de durur;
# (2) tarayici "bu site birden fazla dosya indirmek istiyor" diye izin
# sorabilir ve kullanici izin vermezse SESSIZCE calismaz -- bu yuzden
# ekranda her indirmenin kaydi yaziliyor; (3) ayni icerik iki kez
# indirilmiyor (ozet karsilastiriliyor), yoksa Indirilenler klasoru ayni
# dosyadan onlarca kopyayla dolardi. Varsayilan KAPALI.
OTO_INDIR_DK = 10
_OTO_DURUM_ADI = ".oto_indir_son.json"


def _oto_durum_yolu() -> Path:
    return Path(config.PROJECT_ROOT) / _OTO_DURUM_ADI


def _oto_durum_oku() -> Dict[str, Any]:
    try:
        ham = json.loads(_oto_durum_yolu().read_text(encoding="utf-8"))
        return ham if isinstance(ham, dict) else {}
    except (OSError, ValueError):
        return {}


def _oto_durum_yaz(ozet: str) -> None:
    try:
        _oto_durum_yolu().parent.mkdir(parents=True, exist_ok=True)
        _oto_durum_yolu().write_text(
            json.dumps({"zaman": int(time.time()), "ozet": ozet}),
            encoding="utf-8")
    except OSError:
        pass


def _tablolarin_ozeti() -> str:
    """Sonuc tablolarinin icerik ozeti — degismediyse yeniden indirmeyiz."""
    import hashlib  # noqa: PLC0415

    h = hashlib.sha256()
    kok = Path(config.RESULTS_DIR)
    if not kok.is_dir():
        return ""
    # TESTTE YAKALANDI: sayac olmadan, HIC dosya yokken de gecerli bir
    # ozet donuyordu (bos girdinin sha256'si). Sonuc: tablo uretmemis bir
    # alanda "indirilecek yeni icerik var" sanilip her seferinde bos bir
    # paket uretilmeye calisiliyordu.
    bulunan = 0
    for p in sorted(kok.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".csv", ".json", ".md"):
            continue
        try:
            st = p.stat()
        except OSError:
            continue
        h.update(p.name.encode("utf-8"))
        h.update(str(st.st_size).encode("ascii"))
        h.update(str(int(st.st_mtime)).encode("ascii"))
        bulunan += 1
    return h.hexdigest()[:32] if bulunan else ""


def oto_indir_zamani_mi(dakika: int = OTO_INDIR_DK) -> Tuple[bool, str]:
    """Simdi kendiliginden indirilsin mi, ve indirilmeyecekse NEDEN.

    Ikinci deger bos degilse ekranda yazilmiyor (gurultu olur); yalnizca
    testin ve hata aramanin okuyabilmesi icin donuyor.
    """
    ozet = _tablolarin_ozeti()
    if not ozet:
        return False, "henuz hicbir tablo yok"
    durum = _oto_durum_oku()
    if durum.get("ozet") == ozet:
        return False, "tablolar son indirmeden beri degismedi"
    gecen = time.time() - float(durum.get("zaman", 0) or 0)
    if durum and gecen < dakika * 60:
        return False, f"son indirmeden beri {gecen / 60:.0f} dk gecti"
    return True, ""


def oto_indir_yap() -> Tuple[Optional[str], str]:
    """Kucuk ara paketi uretir ve 'indirildi' damgasini atar."""
    yol, mesaj = ara_paketi_yap()
    if yol is None:
        return None, mesaj
    _oto_durum_yaz(_tablolarin_ozeti())
    return yol, mesaj


# ---------------------------------------------------------------------------
# DEVAM KODU (A41/1) — paketi sunucuya birakip kodla geri alma
#
# NEDEN AYRI BIR KATMAN: yukleme KENDILIGINDEN OLMAZ. Gonderilen sey
# kullanicinin MOLEKULLERI ve SONUCLARIDIR; hata bildirimi ya da anonim olcum
# toplamakla ayni kefeye konmaz. Bu yuzden her yol kullanicinin acik bir
# tiklamasiyla basliyor ve ne gonderildigi tiklamadan ONCE ekranda yaziyor.
#
# Sunucu adresi ONKO_SUNUCU ile verilir. VERILMEZSE bu bolum hicbir yere
# baglanmaz ve arayuzde "kapali" yazar -- sessizce bir yere veri gitmesin.
# ---------------------------------------------------------------------------

# Yazma anahtari nerede durur. Kullanicinin kendi alaninda, cunku o anahtar
# PAKETI SILME yetkisi tasiyor ve baska alanlar gormemeli. Paketin icine
# GIRMEZ: paketler yalnizca `<hedef>/<klasor>/...` uyelerini aliyor, bu dosya
# alanin kokunde. Ekranda da hic gosterilmiyor.
DEVAM_KODU_DOSYASI = ".devam_kodu.json"


def _devam_kodu_yolu() -> Path:
    return config.PROJECT_ROOT / DEVAM_KODU_DOSYASI


def _SI():
    import sunucu_istemci as SI  # noqa: PLC0415
    return SI


def sunucu_acik_mi() -> bool:
    """Bu kurulumda uzak saklama tanimli mi (ONKO_SUNUCU)."""
    try:
        _SI().sunucu_adresi()
        return True
    except Exception:  # noqa: BLE001
        return False


def sunucu_durum_metni() -> str:
    """Sunucunun durumu — kullaniciya DUZ DILLE.

    Uc hal AYRI AYRI yaziliyor: kapali / acik ama ulasilamiyor / acik ve
    dolulugu su kadar. Ucunu tek cumleye sikistirmak, "dolu" ile
    "hic kurulmamis" halini ayni gosterirdi.
    """
    SI = _SI()
    try:
        adres = SI.sunucu_adresi()
    except Exception as e:  # noqa: BLE001
        return ("**Uzak saklama bu kurulumda kapali.** " + str(e) +
                "\n\nSonuclarini yukaridaki **Devam paketi** dugmesiyle "
                "kendi bilgisayarina indirebilirsin; iki yol da ayni zip'i "
                "uretir.")
    try:
        d = SI.durum(adres)
    except Exception as e:  # noqa: BLE001
        return (f"**Sunucu tanimli ama su an ulasilamiyor** ({e}). "
                f"Paketini kendi bilgisayarina indirebilirsin.")
    gun = d.get("saklama_gun", 7)
    satir = [f"Sunucu acik. Paketler **{gun} gun** saklanip kendiliginden "
             f"siliniyor.",
             f"Doluluk: %{d.get('doluluk_yuzde', 0)} "
             f"({d.get('toplam_bayt', 0)/1e6:.0f} MB / "
             f"{d.get('tavan_bayt', 0)/1e6:.0f} MB), "
             f"{d.get('oturum_sayisi', 0)} paket duruyor."]
    if not d.get("yeni_oturum_kabul", True):
        satir.append("**DOLU:** su anda yeni paket kabul edilmiyor. "
                     "Paketini kendi bilgisayarina indir; alan bosaldiginda "
                     "yeniden deneyebilirsin.")
    return "\n\n".join(satir)


def devam_kodu_al(kapsam: str = "devam") -> str:
    """Paketi uretip sunucuya yukler ve devam kodunu dondurur.

    Paket uretimi `_paketle` ile AYNI yoldan geciyor; ikinci bir paketleyici
    tutmuyoruz (sebebi `_paketle`'nin kendi aciklamasinda).
    """
    SI = _SI()
    try:
        adres = SI.sunucu_adresi()
    except Exception as e:  # noqa: BLE001
        return "⚠️ " + str(e)

    yol, mesaj = _paketle(kapsam)
    if yol is None:
        return "⚠️ " + mesaj

    try:
        bilgi = SI.yukle(Path(yol), config.HEDEF.anahtar, kapsam, adres)
    except Exception as e:  # noqa: BLE001 — yukleme arayuzu dusurmemeli
        return (f"⚠️ Yukleme yapilamadi: {e}\n\nPaket **yine de uretildi**; "
                f"yukaridaki **Devam paketi** dugmesiyle kendi bilgisayarina "
                f"indirebilirsin.")

    # Yazma anahtarini sakla: kullanici sonradan paketini SILEBILSIN diye.
    # Ekranda gosterilmiyor.
    try:
        _devam_kodu_yolu().write_text(json.dumps({
            "kod": bilgi["kod"],
            "yazma_anahtari": bilgi["yazma_anahtari"],
            "hedef": config.HEDEF.anahtar,
            "kapsam": kapsam,
            "biter": bilgi.get("biter"),
        }), encoding="utf-8")
    except OSError:
        # Anahtar kaydedilemese bile KOD gecerli: kullanici paketini geri
        # alabilir, yalnizca arayuzden silemez. Bunu gizlemiyoruz.
        return (SI.kod_metni(bilgi) +
                "\n\n(Not: silme anahtari bu alana kaydedilemedi; paketi "
                "arayuzden silemezsin, ama 7 gun sonra kendiliginden "
                "silinecek.)")
    return SI.kod_metni(bilgi)


def devam_kodu_ile_getir(kod: str) -> str:
    """Devam koduyla paketi indirir ve BU calisma alanina acar.

    Indirme ve acma TEK dugmede birlesik: indirilen zip'i kullaniciya verip
    "simdi bunu yukle" demek, iki adimli ve kaybolmaya acik bir yol olurdu.
    """
    kod = (kod or "").strip()
    if not kod:
        return "⚠️ Devam kodu yazilmadi."
    SI = _SI()
    try:
        adres = SI.sunucu_adresi()
    except Exception as e:  # noqa: BLE001
        return "⚠️ " + str(e)

    try:
        k = SI.kunye(kod, adres)
    except Exception as e:  # noqa: BLE001
        return f"⚠️ {e}"

    # Hedef uyusmazligini INDIRMEDEN once soyluyoruz: 80 MB indirip sonra
    # "bu baska hedefin paketi" demek kullanicinin zamanini bosa harcar.
    if k.get("hedef") != config.HEDEF.anahtar:
        return (f"⚠️ Bu paket **{k.get('hedef')}** hedefine ait, sen "
                f"**{config.HEDEF.anahtar}** calisiyorsun. Once hedefi "
                f"`{k.get('hedef')}` yap, sonra kodu yeniden gir. "
                f"(Yanlis hedefe acmak hatasiz ama YANLIS bir kosum "
                f"uretirdi.)")

    dizin = config.LOG_DIR / "arayuz"
    try:
        dizin.mkdir(parents=True, exist_ok=True)
        inen = dizin / f"devam_{kod}.zip"
        SI.indir(kod, inen, adres)
    except Exception as e:  # noqa: BLE001
        return f"⚠️ Indirilemedi: {e}"

    acilis = devam_paketi_ac(str(inen))
    return (f"✅ Paket indirildi ({k.get('yuklenen', 0)/1e6:.1f} MB) ve bu "
            f"calisma alanina acildi.\n\n{acilis}")


def devam_kodu_bilgisi() -> str:
    """Bu alandan daha once yuklenmis bir paket var mi."""
    p = _devam_kodu_yolu()
    if not p.is_file():
        return ""
    try:
        k = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    kod = str(k.get("kod", ""))
    if not kod:
        return ""
    gosterilen = f"{kod[:4]}-{kod[4:8]}-{kod[8:]}" if len(kod) == 12 else kod
    return (f"Bu alandan daha once bir paket yuklenmis — devam kodu: "
            f"**{gosterilen}** (hedef: {k.get('hedef')}).")


def devam_kodu_sil() -> str:
    """Kullanicinin kendi paketini sunucudan silmesi."""
    p = _devam_kodu_yolu()
    if not p.is_file():
        return "⚠️ Bu alandan yuklenmis bir paket kaydi yok."
    try:
        k = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return f"⚠️ Kayit okunamadi: {e}"
    SI = _SI()
    try:
        SI.sil(k["kod"], k["yazma_anahtari"], SI.sunucu_adresi())
    except Exception as e:  # noqa: BLE001
        return f"⚠️ Silinemedi: {e}"
    try:
        p.unlink()
    except OSError:
        pass
    return "✅ Paket sunucudan silindi."


def devam_paketi_ac(gecici_yol: str) -> str:
    """Yuklenen devam paketini bu calisma alanina acar.

    Yuklenen zip'e GUVENILMEZ: yol gecisi, zip bombasi ve taninmayan dosya
    turleri devam_paketi.py tarafindan reddediliyor; hedef uyusmazligi da
    sessizce gecilmiyor, cunku EGFR sonuclarini VEGFR2 klasorune dokmek
    hatasiz ama YANLIS bir kosum uretirdi.
    """
    if not gecici_yol:
        return "Dosya secilmedi."
    kaynak = Path(gecici_yol)
    if not kaynak.exists():
        return f"Dosya bulunamadi: {gecici_yol}"
    config.ensure_dirs()
    try:
        bilgi = DP.paketi_ac(kaynak, config.PROJECT_ROOT,
                             config.HEDEF.anahtar)
    except (ValueError, OSError, zipfile.BadZipFile) as e:
        return f"Paket acilamadi. {e}"
    return DP.acilis_metni(bilgi)


def _ornek():
    import ornek_kutuphane as OK  # noqa: PLC0415
    return OK


def ornek_secenekler() -> List[str]:
    """Depoyla gelen hazir deneme kutuphaneleri."""
    try:
        return _ornek().secenekler()
    except Exception:  # noqa: BLE001
        return []


def ornek_kutuphane_kullan(secim: str) -> str:
    """Secilen hazir deneme kutuphanesini input/ icine kopyala.

    NEDEN: araci ilk kez deneyen kisi, bir seyin calisip calismadigini
    gormek icin once cmnpd.org'dan 11 MB'lik bir dosya indirmek
    zorundaydi. Bu dosyalar depoyla birlikte geliyor; tek secimle kosu
    baslayabiliyor.
    """
    import shutil  # noqa: PLC0415

    if not secim:
        return "Once listeden bir boyut sec."
    yol = _ornek().secimden_yol(secim)
    if yol is None or not yol.exists():
        return (f"'{secim}' bulunamadi. Depoda "
                f"{_ornek().KLASOR_ADI}/ klasoru eksik olabilir.")
    config.ensure_dirs()
    hedef = config.INPUT_DIR / yol.name
    shutil.copy2(yol, hedef)
    sayi = max(0, sum(1 for _ in hedef.open(encoding="utf-8")) - 1)
    return (f"✅ `{hedef.name}` kullanilacak ({sayi} molekul). "
            "Bu bir DENEME kumesidir: CMNPD'den alinmis kucuk bir alt "
            "kume, bilimsel bir sonuc degil. Gercek tarama icin tam "
            "kutuphaneyi yukle.")


# ---------------------------------------------------------------------------
# KAPANMAYA DAYANIKLILIK (DUZELTILECEKLER A38 madde 12)
# ---------------------------------------------------------------------------
# Colab oturumu is bitmeden kapanabiliyor. Kapanmayi engelleyemiyoruz; iki sey
# yapiyoruz: (1) asamalar ara kayit tutuyor (src/kismi_kayit.py), (2) kullanici
# DUZENLI olarak indirmeye cagriliyor. Asagidaki iki fonksiyon ikinci kisim.

# Hatirlatmanin sertlestigi esik (dakika). Ilk yirmi dakikada yesil bir not
# ("sonuclarin burada duruyor"), sonrasinda kirmizi ve kacirilmasi zor bir
# kutu: o noktadan sonra kaybedilecek is ciddi.
HATIRLATMA_ESIK_DK = 20


def gecici_oturum_mu() -> bool:
    """Sonuclar oturum kapaninca silinecek mi?

    Drive'a yazan bir kurulumda silinmez; Colab'in kendi diskine yazan
    kurulumda silinir. Karar YOLA bakilarak veriliyor, cunku kullaniciya
    "kaybolur" demek ancak gercekten kaybolacaksa dogrudur.
    """
    yol = str(config.PROJECT_ROOT).replace("\\", "/").lower()
    if "/content/drive/" in yol or "/drive/mydrive/" in yol:
        return False
    return "/content" in yol or bool(getattr(config, "IS_COLAB", False))


def kismi_dosyalar() -> List[Tuple[str, int]]:
    """Yarim kalmis isten BUGUN indirilebilecek tablolar: (ad, bayt).

    Bu dosyalar asamalar tamamlanmadan yaziliyor (bkz. src/kismi_kayit.py).
    Tamamlanmis asamanin kendi tablosu zaten `results/` icinde; burada
    yalnizca 'su ana kadar' dosyalari var.
    """
    out: List[Tuple[str, int]] = []
    for ad in ("docking_results_kismi.csv", "gnina_kismi.csv"):
        p = config.RESULTS_DIR / ad
        try:
            if p.is_file() and p.stat().st_size > 0:
                out.append((ad, p.stat().st_size))
        except OSError:
            continue
    return out


def hatirlatma_karti(gecen_s: float = 0.0, calisiyor: bool = False) -> str:
    """Kosu surerken gosterilen 'simdi indir' hatirlatmasi.

    Saf fonksiyon degil (diske bakiyor) ama karari TEK yerde veriyor:
    metnin iki ayri kopyasi olmasin. Kosu yoksa ve indirilecek kismi dosya
    yoksa BOS doner — bos yere kutu cizmiyoruz.
    """
    kismi = kismi_dosyalar()
    gecici = gecici_oturum_mu()
    dk = int(max(0.0, gecen_s) // 60)
    if not calisiyor and not kismi:
        return ""
    if not gecici:
        if not calisiyor:
            return ""
        return ("<div class='gbm-gpu gbm-gpu-var'>💾 <b>Sonuclarin Google "
                "Drive'ina yaziliyor.</b> Colab oturumu kapansa bile dosyalar "
                "yerinde kalir; yeniden baslatinca kaldigi yerden devam "
                "eder.</div>")
    satir = []
    # Renk, basligi IZLER: "ARA SONUCU INDIR" diye bagiran bir baslik yesil
    # bir kutunun icinde durursa kullanici onu bilgi notu sanar.
    sert = calisiyor and dk >= HATIRLATMA_ESIK_DK
    if calisiyor and dk >= HATIRLATMA_ESIK_DK:
        satir.append(f"<div class='gbm-gpu-bas'>⚠️ {dk} DAKIKADIR CALISIYOR — "
                     f"ARA SONUCU INDIR</div>")
    elif calisiyor:
        satir.append("<b>💾 Sonuclar bu Colab oturumunun icinde.</b>")
    else:
        satir.append("<b>💾 Yarim kalmis is duruyor.</b>")
    satir.append(
        "Oturum kapanirsa <b>bu oturumdaki butun dosyalar silinir</b> "
        "(Drive'a baglanmadin). Tamamlanan isin diskteki ara kayitlari "
        "sayesinde yeniden baslatirsan <b>kaldigi yerden</b> devam eder — ama "
        "o diskin kendisi oturumla birlikte gider.")
    satir.append(
        "<b>Ne yapmalisin:</b> asagidaki <b>Devam paketini indir</b> dugmesine "
        "bas. O zip'i yeni bir oturumda geri yukleyince tarama kaldigi yerden "
        "surer."
        + (" Kosu surerken basabilirsin, kosu durmaz." if calisiyor else ""))
    if kismi:
        # "0 KB" bir hata gibi duruyordu (kucuk dosyalarda); 1 KB'nin altinda
        # bayt yaziliyor.
        liste = ", ".join(
            f"<code>{html.escape(a)}</code> "
            + (f"({b} bayt)" if b < 1024 else f"({b / 1024:.0f} KB)")
            for a, b in kismi)
        satir.append(f"<b>Su ana kadarki tablolar:</b> {liste} — pakete "
                     f"bunlar da giriyor.")
    sinif = "gbm-gpu-yok" if sert else "gbm-gpu-var"
    return f"<div class='gbm-gpu {sinif}'>" + "<br><br>".join(satir) + "</div>"


def gpu_var_mi() -> "str | None":
    """Bu makinede ekran karti var mi? Varsa adi.

    nvidia-smi okunuyor, torch DEGIL: torch kurulu degilken `import torch`
    ile bakmak "GPU yok" degil "bilmiyorum" demektir ve eskiden soru hic
    sorulmuyordu (BASLAT.py'de ayni kusur vardi).
    """
    import shutil  # noqa: PLC0415
    import subprocess  # noqa: PLC0415

    arac = shutil.which("nvidia-smi")
    if not arac:
        return None
    try:
        c = subprocess.run([arac, "--query-gpu=name",
                            "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    ad = (c.stdout or "").strip().splitlines()
    return ad[0].strip() if c.returncode == 0 and ad and ad[0].strip() else None


def gpu_karti() -> str:
    """Sayfanin EN USTUNDE duran GPU uyarisi.

    KUSUR (20 Aralik 2026, Arat bildirdi): uyari yalnizca kurulum
    ciktisinda, kucuk bir satir olarak gorunuyordu ve kaciriliyordu.
    Kullanicinin asil baktigi yer bu sayfa; uyari burada da, kosu
    baslamadan ONCE duruyor.
    """
    ad = gpu_var_mi()
    if ad:
        return (f"<div class='gbm-gpu gbm-gpu-var'>✅ <b>Ekran karti (GPU) "
                f"bulundu:</b> {html.escape(ad)} — butun asamalar calisir.</div>")
    return (
        "<div class='gbm-gpu gbm-gpu-yok'>"
        "<div class='gbm-gpu-bas'>⚠️ EKRAN KARTI (GPU) YOK</div>"
        "<b>AŞAMA 1-4 normal calisir.</b> Yalnizca AŞAMA 5 (yerlesimlerin "
        "GNINA ile yeniden puanlanmasi) islemcide <b>cok yavas</b> kosar. "
        "Ne kadar yavas oldugu bu projede henuz olculmedi, o yuzden buraya "
        "bir sure yazmiyoruz.<br><br>"
        "<b>Colab'daysan:</b> ustteki menuden <b>Runtime → Change runtime "
        "type → GPU → Save</b>, sonra baslatma hucresini <b>tekrar "
        "calistir</b>. (Calisma zamanini degistirmek kurulan paketleri "
        "siler, o yuzden once bunu yap.)<br>"
        "<b>Boyle devam edersen:</b> kosu yine calisir, yalnizca ikinci "
        "puanlama yapilmaz. Yayindaki bes ornek kosumun hepsi zaten "
        "GNINA'siz yapildi."
        "</div>")


def kutuphane_kaydet(gecici_yol: str) -> str:
    """Yuklenen bilesik kutuphanesini input/ icine kopyala."""
    import shutil

    if not gecici_yol:
        return "Dosya secilmedi."
    kaynak = Path(gecici_yol)
    if not kaynak.exists():
        return f"Dosya bulunamadi: {gecici_yol}"
    uzanti = "".join(kaynak.suffixes[-2:]).lower()
    kabul = (".sdf", ".sdf.gz", ".csv", ".csv.gz", ".tsv", ".tsv.gz",
             ".txt", ".smi", ".zip")
    if not any(uzanti.endswith(u) or kaynak.name.lower().endswith(u) for u in kabul):
        return (f"'{kaynak.name}' kabul edilmedi. Beklenen uzantilar: "
                f"{', '.join(kabul)}")
    config.ensure_dirs()
    hedef = config.INPUT_DIR / kaynak.name
    shutil.copy2(kaynak, hedef)
    return (f"`{hedef.name}` input/ icine yazildi "
            f"({hedef.stat().st_size/1e6:.1f} MB). AŞAMA 1 artik kosabilir.")


# ===========================================================================
# CAPRAZ HEDEF: polifarmakoloji kesisimi ve yan hedef (off-target) isareti
# ===========================================================================
# Hesabin tamami src/capraz_hedef.py'de. Burada YALNIZCA arayuz sarmalayicisi
# var: hesap mantigini iki yerde tutmak, ikisinden birinin sessizce
# eskimesi demekti.
def _capraz():
    import capraz_hedef as CH  # noqa: PLC0415
    return CH


def capraz_hedef_secenekleri() -> List[str]:
    """Bu alanda SONUCU OLAN hedefler. Katalogda olup kosulmamis olan gelmez."""
    try:
        return [k["anahtar"] for k in _capraz().kosulan_hedefler()]
    except Exception:  # noqa: BLE001
        return []


def capraz_durum_metni() -> str:
    """Hangi hedeflerin hazir oldugunu ve neyin eksik oldugunu anlatir."""
    try:
        kayitlar = _capraz().kosulan_hedefler()
    except Exception as exc:  # noqa: BLE001
        return f"Kosum listesi okunamadi: `{type(exc).__name__}: {exc}`"
    if not kayitlar:
        return ("**Henuz tamamlanmis hedef yok.** Capraz analiz icin en az "
                "**iki** hedefin 6. asamaya kadar kosmus olmasi gerekiyor. "
                "`Calistir` sekmesinden bir hedef secip kostur, sonra "
                "digerini.")
    satirlar = ["| hedef | aday | referans esigi |", "|---|---:|---|"]
    for k in kayitlar:
        ref = ("—" if k["referans_vina"] is None
               else f"{k['referans_adi']} = {k['referans_vina']:.2f} kcal/mol")
        satirlar.append(f"| `{k['anahtar']}` — {k['ad']} | "
                        f"{k['n'] if k['n'] is not None else '?'} | {ref} |")
    uyari = ""
    if len(kayitlar) < 2:
        uyari = ("\n\n**Kesisim icin tek hedef yetmiyor.** En az iki "
                 "tamamlanmis hedef gerekiyor.")
    return ("Bu alanda tamamlanmis kosumlar:\n\n" + "\n".join(satirlar)
            + uyari)


def capraz_kesisim(hedefler: Optional[List[str]], top: int = 50,
                   en_az: int = 2):
    """(DataFrame|None, markdown) — birden fazla hedefte ust sirada olanlar."""
    hedefler = [h for h in (hedefler or []) if h]
    if len(hedefler) < 2:
        return None, ("En az **iki** hedef sec. Kesisim, bir molekulun "
                      "birden fazla hedefte ust sirada olup olmadigini "
                      "sorar; tek hedefle bu sorunun karsiligi yok.")
    try:
        df, ozet = _capraz().kesisim(hedefler, top=top, en_az=en_az)
    except FileNotFoundError as exc:
        return None, f"**Eksik kosum.** {exc}"
    except Exception as exc:  # noqa: BLE001
        return None, f"**Hesaplanamadi:** `{type(exc).__name__}: {exc}`"

    bas = [f"**{', '.join(hedefler)}** — her hedefin ilk **{top}** adayi "
           f"kiyaslandi."]
    for h, b in ozet["hedef_bilgi"].items():
        bas.append(f"- `{h}`: {b['n_ust']} / {b['n_toplam']} aday "
                   f"(olcut: **{b['olcut']}**)")
    for u in ozet.get("uyari", []):
        bas.append(f"- DIKKAT — {u}")
    if df is None or df.empty:
        bas.append(f"\n**En az {en_az} hedefte ortak aday YOK.** Bu bir "
                   "kusur degil, bir sonuc: secilen hedeflerin ust "
                   "dilimleri ayrisiyor. `Ust dilim` degerini buyuterek "
                   "daha genis bakabilirsin.")
        return None, "\n".join(bas)
    n_hep = int(df["hepsinde_referans_ustu"].sum())
    bas.append(f"\n**{len(df)} ortak aday.** Bunlardan **{n_hep}** tanesi "
               "bulundugu HER hedefte o hedefin referans ilacindan daha iyi "
               "bagliyor.")
    bas.append("\n**SINIR** — Vina skorlari farkli reseptorler arasinda "
               "dogrudan kiyaslanamaz (cep hacmi skoru sistematik kaydirir). "
               "Bu tablo her hedefin KENDI referansina ya da KENDI "
               "siralamasina gore kurulmustur; mutlak kcal/mol farki "
               "hedefler arasi olcut olarak kullanilmamistir.")
    return df, "\n".join(bas)


def yan_hedef_raporu(yan_hedefler: Optional[List[str]] = None,
                     esik: Optional[float] = None):
    """(DataFrame|None, markdown) — aktif hedefin yan hedef isaretleri.

    Isaretli adaylar SILINMEZ; burada yalnizca ayri bir listede gosterilir.
    """
    CH = _capraz()
    hedef = config.HEDEF.anahtar
    yanlar = [h for h in (yan_hedefler or config.yan_hedefler()) if h != hedef]
    if not yanlar:
        return None, "Taranacak yan hedef secilmedi."
    try:
        ana = CH.hedef_tablosu(hedef)
    except (FileNotFoundError, ValueError) as exc:
        return None, (f"**{hedef} kosumu yok.** Once bu hedefi kostur.\n\n"
                      f"`{exc}`")
    df, ozet = CH.yan_hedef_isaretle(ana, yanlar, esik
                                     if esik is not None
                                     else config.YAN_HEDEF_ESIK)
    bas = [f"Ana hedef **{hedef}** — {ozet['n_aday']} aday."]
    if ozet["bakilan"]:
        bas.append(f"- Bakilan yan hedef: **{', '.join(ozet['bakilan'])}**")
    else:
        bas.append("- **Hicbir yan hedefe bakilamadi.**")
    for h, sebep in (ozet.get("atlanan") or {}).items():
        bas.append(f"- `{h}` atlandi — {sebep}")
    bas.append(f"- Isaretlenen aday: **{ozet['n_isaretli']} / "
               f"{ozet['n_aday']}**")
    bas.append("\n**Hicbir satir silinmedi.** Yan hedef baglanmasi bir "
               "UYARIDIR, bir hukum degil: ayni cebe baglanan iki protein "
               "arasinda secicilik deneyle olculur. Olcut mutlak kcal/mol "
               "degil, YAN HEDEFIN KENDI referans ilacina gore farktir.")
    if not ozet["bakilan"]:
        bas.append("\nYan hedefi de kostur (ornek: `Calistir` sekmesinde "
                   "hedef olarak `ache` sec) — sonra bu sekme dolar.")
        return None, "\n".join(bas)
    isaretli = df[df["yan_hedef_uyari"] > 0]
    if isaretli.empty:
        bas.append("\n**Isaretli aday yok:** bakilan yan hedeflerde hicbir "
                   "aday o hedefin referans ilacini gecmedi.")
        return None, "\n".join(bas)
    kolon = [k for k in ("ligand_id", "source_name", "consensus_rank",
                         "vina_affinity", "ref_delta", "yan_hedef_liste")
             if k in isaretli.columns]
    return isaretli[kolon].reset_index(drop=True), "\n".join(bas)
