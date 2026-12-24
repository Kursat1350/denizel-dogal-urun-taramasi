#!/usr/bin/env python3
"""
AŞAMA 1 — Veri Toplama ve Standartlaştırma
===========================================

A) Seçilen hedefin ChEMBL biyoaktivite verisi (IC50 / Ki / Kd)
   -> nM birimine indirgenir -> pIC50 / pKi / pKd hesaplanır.
   Hedef --hedef ile seçilir (varsayılan: CHEMBL203 = insan EGFR).
   ChEMBL kimliği indirmeden ÖNCE doğrulanır: kimlik yanlışsa koşum durur,
   çünkü yanlış kimlik sessizce BAŞKA bir proteinin verisini indirir.
B) Bileşik kütüphanesi dosyası (input/ klasöründen otomatik bulunur).
C) RDKit ile standartlaştırma: tuz/çözücü temizliği, yük nötralizasyonu,
   kanonik SMILES, tekrar temizliği.
D) ETKDGv3 + MMFF94 ile 3B konformer (varsayılan: AŞAMA 2 çıktısına uygulanır;
   --embed-all ile tüm kütüphaneye de uygulanabilir).

Çıktılar (<hedef>/ klasörü altında):
  interim/chembl_<CHEMBL_ID>_activities_raw.csv
  interim/chembl_<hedef>_pActivity.csv     <- AŞAMA 3 eğitim verisi
  interim/cmnpd_standardized.csv           <- AŞAMA 2 girdisi
  interim/cmnpd_3d.sdf                     (yalnızca --embed-all ile)
  logs/01_data_prep_summary.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config
import onbellek as OB

STAGE = "01_data_prep"
TYPE_PRIORITY = {"IC50": 0, "Ki": 1, "Kd": 2}


# ---------------------------------------------------------------------------
# A) ChEMBL
# ---------------------------------------------------------------------------
def _chembl_hatasini_okunakli_yap(exc: Exception) -> str:
    """Sunucunun YANITININ TAMAMINI tasiyan istisnayi okunur hale getir.

    OLCULDU (24 Aralik 2026 — asama 1 gercek bir kosumda boyle dustu):
    `chembl_webresource_client` hata durumunda sunucunun govdesini OLDUGU GIBI
    istisnaya koyuyor:
      * `http_errors.py:113` -> `exception_class(request.url, request.text)`
      * `new_client.py:27`   -> `"...status {1} and msg {2}".format(..., res.text)`
    EBI arizalandiginda o govde bir WEB SAYFASI oluyor. O zaman kullanicinin
    gunlugune yuz kilobaytlik HTML dokuluyor ve ekranda gorunen son satirlar
    Google Analytics betikleri ile `</html>` oluyor. Boyle bir mesaj
    kullaniciya HICBIR SEY anlatmiyor; ustelik "kod bozuk" izlenimi veriyor,
    oysa bozuk olan karsi taraf.

    Burada yapilan sayfayi ATMAK degil, KISALTMAK ve ADINI KOYMAK: ham
    govdenin ilk 120 karakteri teshis icin mesajda kaliyor.
    """
    ham = str(exc)
    bas = ham.lstrip()[:4000].lower()
    html_mi = ("<html" in bas or "<!doctype html" in bas or "<body" in bas
               or "googletagmanager" in bas)
    kirpik = " ".join(ham.split())[:120]
    if html_mi:
        return ("ChEMBL sunucusu (www.ebi.ac.uk) veri yerine bir WEB SAYFASI "
                "dondurdu. Bu, sunucunun gecici olarak arizali ya da bakimda "
                "oldugu anlamina gelir; molekullerinizde ya da ayarlarinizda "
                "bir yanlislik YOK. Birkac dakika sonra yeniden deneyin. "
                f"[{type(exc).__name__}; yanitin basi: {kirpik}]")
    if len(ham) > 600:
        return (f"ChEMBL indirmesi basarisiz ({type(exc).__name__}). Sunucunun "
                f"yaniti cok uzun oldugu icin kisaltildi: {kirpik}")
    return f"ChEMBL indirmesi basarisiz ({type(exc).__name__}): {ham}"


def fetch_chembl(force: bool = False) -> pd.DataFrame:
    raw_path = config.INTERIM_DIR / f"chembl_{config.TARGET_CHEMBL_ID}_activities_raw.csv"
    if raw_path.exists() and not force:
        df = pd.read_csv(raw_path, low_memory=False)
        C.check("ChEMBL ham kayit (onbellekten)", len(df))
        return df

    # DÜZELTME (duman testinde ölçüldü): chembl_webresource_client'in sayfa
    # boyutu Settings.MAX_LIMIT'tir ve varsayılanı 20'dir. CHEMBL203 için
    # 28 371 kayıt = 1419 HTTP isteği -> ölçülen ~14 kayıt/s, ~35 dakika.
    # MAX_LIMIT=1000 ile ölçülen ~73 kayıt/s, ~6.5 dakika (5 kat).
    # Settings, new_client ÖNCE içe aktarılmadan ayarlanmak zorunda.
    try:
        from chembl_webresource_client.settings import Settings

        Settings.Instance().MAX_LIMIT = config.CHEMBL_PAGE_SIZE
    except Exception as exc:  # noqa: BLE001
        C.warn(f"ChEMBL sayfa boyutu ayarlanamadi ({type(exc).__name__}); "
               f"indirme varsayilan 20'lik sayfalarla cok daha yavas olacak")

    from chembl_webresource_client.new_client import new_client

    fields = [
        "molecule_chembl_id", "canonical_smiles", "standard_type", "standard_value",
        "standard_units", "standard_relation", "pchembl_value", "assay_type",
        "assay_chembl_id", "target_organism", "data_validity_comment",
        "activity_comment", "potential_duplicate", "document_year",
    ]
    activity = new_client.activity
    query = activity.filter(
        target_chembl_id=config.TARGET_CHEMBL_ID,
        standard_type__in=config.ACTIVITY_TYPES,
        standard_units="nM",
    ).only(fields)

    total = None
    try:
        total = len(query)
    except Exception:
        pass
    C.check("ChEMBL sorgu boyutu", total if total is not None else "bilinmiyor")

    rows: List[Dict] = []
    try:
        from tqdm.auto import tqdm

        iterator = tqdm(query, total=total, desc="ChEMBL indiriliyor",
                        unit="kayit", **C.tqdm_kwargs())
    except Exception:
        iterator = query
    for rec in iterator:
        rows.append({k: rec.get(k) for k in fields})

    if not rows:
        raise RuntimeError(
            "ChEMBL'den kayit gelmedi. Internet baglantisini ve "
            f"{config.TARGET_CHEMBL_ID} hedefini kontrol et."
        )
    df = pd.DataFrame(rows)
    df.to_csv(raw_path, index=False)
    C.check("ChEMBL ham kayit indirildi", len(df))
    C.check("ham dosya", raw_path.name)
    return df


def clean_chembl(df: pd.DataFrame) -> pd.DataFrame:
    funnel: List[tuple] = [("ham kayit", len(df))]

    df = df.copy()
    df["standard_value"] = pd.to_numeric(df["standard_value"], errors="coerce")
    df["pchembl_value"] = pd.to_numeric(df["pchembl_value"], errors="coerce")

    df = df[df["canonical_smiles"].notna() & (df["canonical_smiles"].astype(str) != "")]
    funnel.append(("SMILES var", len(df)))

    df = df[df["standard_units"].astype(str).str.strip() == "nM"]
    funnel.append(("birim = nM", len(df)))

    df = df[df["standard_relation"].astype(str).str.strip().isin(config.ALLOWED_RELATIONS)]
    funnel.append(("iliski '=' (sansursuz)", len(df)))

    if "assay_type" in df.columns:
        mask = df["assay_type"].isna() | df["assay_type"].isin(config.ASSAY_TYPES_KEEP)
        df = df[mask]
        funnel.append((f"assay_type {config.ASSAY_TYPES_KEEP}", len(df)))

    bad_validity = df["data_validity_comment"].notna() & (
        ~df["data_validity_comment"].astype(str).str.lower().isin(["manually validated"])
    )
    df = df[~bad_validity]
    funnel.append(("gecerlilik notu temiz", len(df)))

    if "potential_duplicate" in df.columns:
        dup = pd.to_numeric(df["potential_duplicate"], errors="coerce").fillna(0)
        df = df[dup != 1]
        funnel.append(("potansiyel kopya atildi", len(df)))

    df = df[df["standard_value"].notna() & (df["standard_value"] > 0)]
    funnel.append(("deger > 0", len(df)))

    # nM -> p-deger  (pX = 9 - log10(nM));  ChEMBL pchembl_value varsa o kullanılır
    computed = 9.0 - np.log10(df["standard_value"].astype(float))
    df["pActivity"] = df["pchembl_value"].where(df["pchembl_value"].notna(), computed)
    df = df[(df["pActivity"] >= config.PCHEMBL_MIN) & (df["pActivity"] <= config.PCHEMBL_MAX)]
    funnel.append((f"p-deger {config.PCHEMBL_MIN}-{config.PCHEMBL_MAX}", len(df)))

    # standartlaştırma
    uniq = df["canonical_smiles"].astype(str).unique()
    std_map = {s: C.standardize_smiles(s) for s in uniq}
    df["smiles"] = df["canonical_smiles"].astype(str).map(std_map)
    n_fail = int(df["smiles"].isna().sum())
    df = df[df["smiles"].notna()]
    funnel.append(("RDKit standartlastirma gecti", len(df)))

    # (molekul, olcum tipi) ortalaması + saçılma kontrolü
    grp = df.groupby(["smiles", "standard_type"]).agg(
        pActivity=("pActivity", "median"),
        n_records=("pActivity", "size"),
        spread=("pActivity", lambda x: float(x.max() - x.min())),
        molecule_chembl_id=("molecule_chembl_id", "first"),
    ).reset_index()
    before = len(grp)
    grp = grp[(grp["n_records"] == 1) | (grp["spread"] <= config.MAX_DUP_SPREAD)]
    funnel.append((f"celiskili tekrar atildi (>{config.MAX_DUP_SPREAD} log)",
                   f"{len(grp)} (atilan {before - len(grp)})"))

    # aynı molekül için ölçüm tipi önceliği: IC50 > Ki > Kd
    grp["type_rank"] = grp["standard_type"].map(TYPE_PRIORITY).fillna(9)
    grp = grp.sort_values(["smiles", "type_rank"]).drop_duplicates("smiles", keep="first")
    funnel.append(("benzersiz molekul (IC50>Ki>Kd)", len(grp)))

    grp["is_active"] = (grp["pActivity"] >= config.ACTIVE_THRESHOLD).astype(int)
    grp["scaffold"] = grp["smiles"].map(C.murcko_scaffold)
    out = grp[["molecule_chembl_id", "smiles", "scaffold", "standard_type",
               "pActivity", "n_records", "spread", "is_active"]].reset_index(drop=True)

    C.step("ChEMBL temizleme hunisi")
    for label, val in funnel:
        C.check(label, val)
    C.check("standartlastirmada basarisiz", n_fail)
    return out


# ---------------------------------------------------------------------------
# B) CMNPD
# ---------------------------------------------------------------------------
def prepare_cmnpd(max_records: Optional[int] = None,
                  input_file: Optional[str] = None,
                  parti: int = 1) -> tuple:
    """CMNPD kütüphanesini oku + standartlaştır. (df, provenance) döndürür."""
    src = C.find_input_file(explicit=input_file)
    sha = C.file_sha256(src)
    C.check("CMNPD kaynak dosyasi", src.name)
    C.check("dosya boyutu (MB)", f"{src.stat().st_size/1e6:.2f}")
    C.check("sha256 (ilk 16)", sha)
    # DÜZELTME: README "SHA-256 ön eki ... özete girer" diyordu ama yalnızca
    # ekrana basılıyordu. Artık gerçekten özet JSON'una yazılıyor.
    provenance: Dict[str, Any] = {
        "input_file": src.name,
        "input_path": str(src),
        "input_bytes": int(src.stat().st_size),
        "input_sha256_16": sha,
    }

    # ---------------------------------------------------------------------
    # ÜST SINIR VE KUYRUK
    # Kullanıcı kaç ligand getirirse getirsin (1, 5, 200, 700) boru hattı
    # çalışmalı; ama hepsini aynı koşumda işlemek donanımı aşıyor. Sınırı
    # aşan dosya REDDEDİLMEZ: bu koşumda bir parti işlenir, kalanı kuyruğa
    # YAZILIR ve kullanıcıya söylenir. Kuyruğa kendiliğinden dokunulmaz.
    # `--max-cmnpd` elle verildiyse kullanıcı sınırı kendi belirlemiştir;
    # o zaman parti mantığı devreye girmez.
    sinir = getattr(config, "MAX_LIGAND_PER_KOSUM", None)
    parti = max(1, int(parti or 1))
    elle_sinir = max_records is not None
    kuyruk: Dict[str, Any] = {}

    if elle_sinir or not sinir:
        records = C.read_compound_file(src, max_records=max_records)
        atlanacak = 0
    else:
        # parti K -> [ (K-1)*sinir : K*sinir ]. Kayıtlar sırayla okunduğu
        # için üst sınıra kadar okuyup baştan dilimlemek dosyayı birebir
        # korur (SDF'i yeniden serileştirmek yapıyı bozardı).
        atlanacak = (parti - 1) * sinir
        hepsi = C.read_compound_file(src, max_records=parti * sinir + 1)
        var_mi_devam = len(hepsi) > parti * sinir
        records = hepsi[atlanacak:parti * sinir]
        if not records and atlanacak:
            raise RuntimeError(
                f"parti {parti} bos: dosyada {len(hepsi)} kayit var, "
                f"{atlanacak}. kayittan sonrasi yok. Gecerli parti "
                f"araligi: 1..{max(1, (len(hepsi) + sinir - 1) // sinir)}")
        if var_mi_devam or atlanacak:
            # Kalan sayıyı bilmek için dosyanın tamamını SAYMAK gerekir;
            # bunu yalnızca sınır aşıldığında yapıyoruz.
            toplam = len(C.read_compound_file(src))
            kalan = max(0, toplam - parti * sinir)
            n_parti = (toplam + sinir - 1) // sinir
            kuyruk = {
                "dosyadaki_toplam_ligand": int(toplam),
                "bu_kosumda_islenen": int(len(records)),
                "parti": int(parti),
                "parti_sayisi": int(n_parti),
                "kuyrukta_bekleyen": int(kalan),
                "parti_boyutu": int(sinir),
                "siradaki_komut": (
                    f"python src/01_data_prep.py --parti {parti + 1}"
                    if kalan else None),
            }
            C.check("dosyadaki toplam ligand", toplam)
            C.check(f"bu kosumda islenen (parti {parti}/{n_parti})",
                    len(records))
            if kalan:
                C.warn(
                    f"{kalan} ligand KUYRUKTA bekliyor ve bu kosumda HIC "
                    f"islenmedi. Sinir {sinir} ligand/kosum "
                    f"(donanim siniri; olculen maliyet ~87.5 s/ligand "
                    f"yerlestirme). Siradaki partiyi koşmak icin: "
                    f"python src/01_data_prep.py --parti {parti + 1}")

    funnel = [("okunan kayit", len(records))]
    if not records:
        raise RuntimeError(f"{src} icinden hic molekul okunamadi.")

    df = pd.DataFrame(records)
    df = df[df["raw_smiles"].notna() & (df["raw_smiles"].astype(str).str.len() > 1)]
    funnel.append(("SMILES dolu", len(df)))

    try:
        from tqdm.auto import tqdm

        tqdm.pandas(desc="RDKit standartlastirma", **C.tqdm_kwargs())
        df["smiles"] = df["raw_smiles"].astype(str).progress_map(C.standardize_smiles)
    except Exception:
        df["smiles"] = df["raw_smiles"].astype(str).map(C.standardize_smiles)

    n_fail = int(df["smiles"].isna().sum())
    # Elenen moleküller DİSKE yazılıyor. Huni yalnızca "62 başarısız" diyordu;
    # hangi kayıtların düştüğü hiçbir yerde durmuyordu, dolayısıyla bir
    # bileşiğin neden listede olmadığı sorulduğunda cevap verilemiyordu.
    #
    # DÜZELTME (10 Aralık 2026) — BAYAT ESER KUSURU. Bu dosya eskiden yalnızca
    # `if n_fail:` koşuluyla yazılıyordu. Hiç başarısız kaydı olmayan bir koşum
    # dosyayı HİÇ YAZMIYOR, dolayısıyla ÖNCEKİ koşumun dosyasını diskte
    # bırakıyordu. Ölçülen hali: 200 bileşiklik koşumdan sonra dosyada
    # 4206'lık koşumun 62 kaydı duruyordu — örtüşme sıfır, zaman damgası
    # 3 saat eski. Bu dosyayı okuyan herkes (ligand defteri dahil) bu koşuma
    # ait OLMAYAN hayalet başarısızlıklar bildirirdi. Artık her koşumda
    # yazılıyor; başarısız yoksa yalnızca başlık satırı kalır. Kural: bir eser
    # diskte duruyorsa, DAİMA onu yazan koşumu anlatır.
    atilan = df[df["smiles"].isna()][["source_id", "source_name",
                                      "raw_smiles"]].copy()
    atilan_yol = config.INTERIM_DIR / "cmnpd_standartlastirilamayan.csv"
    atilan.to_csv(atilan_yol, index=False)
    provenance["rejected_file"] = atilan_yol.name
    provenance["rejected_n"] = int(n_fail)
    if n_fail:
        C.warn(f"{n_fail} molekul RDKit ile standartlastirilamadi; "
               f"kimlikleri ve ham SMILES'leri: {atilan_yol.name}")
    if kuyruk:
        provenance["kuyruk"] = kuyruk
    df = df[df["smiles"].notna()].copy()
    funnel.append(("standartlastirma gecti", len(df)))

    before = len(df)
    df = df.drop_duplicates("smiles", keep="first").reset_index(drop=True)
    funnel.append(("kanonik SMILES tekrarlari atildi", f"{len(df)} (atilan {before - len(df)})"))

    # ---- DÜZELTME: cmnpd_id TEKİL OLMAK ZORUNDA ----------------------------
    # Tekrar temizliği yalnızca SMILES üzerinden yapılıyordu. Aynı kaynak ID'si
    # farklı SMILES'lerle (stereoizomer, tuz varyantı) kaldığında ligand_id
    # tekrarlanıyor ve Aşama 4/6'daki merge(on="ligand_id") çağrıları SATIR
    # ÇOĞALTIYORDU -> ilk 10 listesinde aynı aday birkaç kez görünebiliyordu.
    df["cmnpd_id"] = df["source_id"].astype(str).str.strip()
    df.loc[df["cmnpd_id"].isin(["", "nan", "None"]), "cmnpd_id"] = pd.NA
    df["cmnpd_id"] = df["cmnpd_id"].fillna(
        pd.Series([f"CMNPD_ROW_{i}" for i in range(len(df))], index=df.index))
    dup_mask = df["cmnpd_id"].duplicated(keep=False)
    n_dup_ids = int(dup_mask.sum())
    if n_dup_ids:
        # tekrarlayanlara _1, _2 ... soneki ekle (hangi satirin hangisi oldugu kaybolmasin)
        suffix = df.groupby("cmnpd_id").cumcount()
        df.loc[dup_mask, "cmnpd_id"] = (
            df.loc[dup_mask, "cmnpd_id"] + "_dup" + (suffix[dup_mask] + 1).astype(str))
        C.warn(f"{n_dup_ids} satirda kaynak ID tekrarliyordu; '_dupN' soneki eklendi "
               f"(merge satir cogaltmasini onlemek icin)")
    assert df["cmnpd_id"].is_unique, "cmnpd_id tekilligi saglanamadi"
    funnel.append(("tekil cmnpd_id", f"{len(df)} (duzeltilen {n_dup_ids})"))

    df["scaffold"] = df["smiles"].map(C.murcko_scaffold)
    out = df[["cmnpd_id", "source_name", "smiles", "scaffold", "raw_smiles"]]

    C.step("CMNPD temizleme hunisi")
    for label, val in funnel:
        C.check(label, val)
    C.check("standartlastirmada basarisiz", n_fail)
    C.check("benzersiz Murcko iskeleti", out["scaffold"].nunique())
    provenance["funnel"] = [{"step": a, "n": b} for a, b in funnel]
    provenance["n_duplicate_ids_fixed"] = n_dup_ids
    return out, provenance


# ---------------------------------------------------------------------------
# C) 3B konformer
# ---------------------------------------------------------------------------
# 3B gömme işi common.embed_dataframe() içinde; Aşama 2 de aynı fonksiyonu kullanır.

# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 1: veri toplama ve standartlastirma")
    ap.add_argument("--smoke", action="store_true", help="hizli duman testi (az molekul)")
    ap.add_argument("--max-cmnpd", type=int, default=None, help="CMNPD kayit siniri")
    ap.add_argument("--parti", type=int, default=1,
                    help=f"kacinci parti islenecek (parti boyutu: "
                         f"config.MAX_LIGAND_PER_KOSUM). Sinirdan buyuk bir "
                         f"dosya verildiginde ilk parti islenir, kalani "
                         f"kuyruga yazilir; sirasiyla --parti 2, 3 ... ile "
                         f"devam edilir.")
    ap.add_argument("--input-file", type=str, default=None,
                    help="bilesik kutuphanesi dosyasini ELLE sec "
                         "(input/ icinde baska CSV'ler varsa onerilir)")
    ap.add_argument("--embed-all", action="store_true",
                    help="tum CMNPD kutuphanesi icin 3B konformer uret (yavas)")
    ap.add_argument("--skip-chembl", action="store_true")
    ap.add_argument("--skip-cmnpd", action="store_true")
    ap.add_argument("--force-download", action="store_true")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    config.ensure_dirs()
    C.set_seeds()
    C.get_logger(STAGE)
    max_cmnpd = config.SMOKE["max_cmnpd"] if args.smoke else args.max_cmnpd

    C.banner("ASAMA 1 | VERI TOPLAMA VE STANDARTLASTIRMA")
    print(f"  Hedef : {C.hedef_satiri()}")
    print(f"  Kok   : {config.HEDEF_KOK}")
    print(f"  Girdi : {config.INPUT_DIR}  (bilesik kutuphanesi SDF/CSV buraya)")

    summary: Dict = {"smoke": bool(args.smoke),
                     "hedef": config.HEDEF.to_dict()}

    # ---- A/B: ChEMBL
    chembl_path = config.egitim_seti_yolu()
    if not args.skip_chembl:
        C.step("A) ChEMBL biyoaktivite verisi")
        # PAYLASILAN ONBELLEK. Hedefin aktivite verisi kullanicinin
        # bilesiklerinden BAGIMSIZ; ayni hedefle calisan her alan icin
        # yeniden indirmek anlamsiz (EGFR icin olculen ~6.5 dk).
        # Dosyalar alanin icine KOPYALANIYOR, sonra fetch_chembl onlari
        # "onbellekten" diye okuyor: asama mantigi hic degismiyor ve
        # ekrandaki tum istatistikler YINE BU KOSUDA hesaplaniyor.
        if not args.force_download:
            OB.getir_bildir("chembl")
        # Kimlik doğrulaması indirmeden ÖNCE: yanlış bir CHEMBL kimliğiyle
        # koşmak başka bir proteinin verisiyle model eğitmek demektir ve
        # hiçbir aşama bunu fark etmez.
        dogrulama = C.chembl_hedef_dogrula(config.TARGET_CHEMBL_ID,
                                           config.HEDEF.gen,
                                           config.HEDEF.pdb_id)
        summary["chembl_dogrulama"] = dogrulama
        if dogrulama.get("durum") == "dogrulandi":
            C.check("ChEMBL hedefi",
                    f"{dogrulama.get('pref_name')} ({dogrulama.get('organism')}, "
                    f"{dogrulama.get('target_type')})")
            if dogrulama.get("pdb_listede") is False:
                C.warn(f"PDB {config.PDB_ID} bu ChEMBL hedefinin capraz "
                       "referanslarinda yok — yapi ile egitim verisi ayni "
                       "proteine ait mi, dogrula")
        else:
            C.warn("ChEMBL hedefi dogrulanamadi "
                   f"({dogrulama.get('hata', 'ag yok')})")
        try:
            raw = fetch_chembl(force=args.force_download)
        except Exception as exc:  # noqa: BLE001
            # `from None` bilerek: istisna zinciri ayni HTML'i BIR KEZ DAHA
            # basardi ("The above exception was the direct cause...") ve
            # kirpma bosa giderdi. Turu ve govdenin basi mesajda duruyor.
            raise RuntimeError(_chembl_hatasini_okunakli_yap(exc)) from None
        clean = clean_chembl(raw)
        clean.to_csv(chembl_path, index=False)
        C.check("egitim seti kaydedildi", chembl_path.name)
        C.check("molekul sayisi", len(clean), ok=len(clean) >= 200)
        C.check("pActivity ort / std",
                f"{clean['pActivity'].mean():.2f} / {clean['pActivity'].std():.2f}")
        C.check("pActivity min / maks",
                f"{clean['pActivity'].min():.2f} / {clean['pActivity'].max():.2f}")
        C.check(f"aktif (pActivity>={config.ACTIVE_THRESHOLD})",
                f"{int(clean['is_active'].sum())} / {len(clean)}")
        C.check("benzersiz Murcko iskeleti", clean["scaffold"].nunique())
        for t, n in clean["standard_type"].value_counts().items():
            C.check(f"  olcum tipi {t}", n)
        OB.yayinla_bildir("chembl", notlar={
            "n_molecules": int(len(clean)),
            "n_scaffolds": int(clean["scaffold"].nunique())})
        summary["chembl"] = {
            "n_molecules": int(len(clean)),
            "n_scaffolds": int(clean["scaffold"].nunique()),
            "pActivity_mean": float(clean["pActivity"].mean()),
            "pActivity_std": float(clean["pActivity"].std()),
            "n_active": int(clean["is_active"].sum()),
            "by_type": {str(k): int(v) for k, v in clean["standard_type"].value_counts().items()},
            "path": str(chembl_path),
        }
    else:
        print("  (ChEMBL adimi atlandi)")

    # ---- C: CMNPD
    cmnpd_path = config.INTERIM_DIR / "cmnpd_standardized.csv"
    if not args.skip_cmnpd:
        C.step("B) CMNPD denizel dogal urun kutuphanesi")
        cm, prov = prepare_cmnpd(max_records=max_cmnpd,
                                 input_file=args.input_file,
                                 parti=args.parti)
        cm.to_csv(cmnpd_path, index=False)
        C.check("standart kutuphane kaydedildi", cmnpd_path.name)
        C.check("molekul sayisi", len(cm), ok=len(cm) > 0)
        summary["cmnpd"] = {
            "n_molecules": int(len(cm)),
            "n_scaffolds": int(cm["scaffold"].nunique()),
            "path": str(cmnpd_path),
            **prov,                 # input_file / input_sha256_16 / huni ...
        }

        if args.embed_all:
            C.step("C) 3B konformer uretimi (tum kutuphane)")
            info = C.embed_dataframe(cm, config.INTERIM_DIR / "cmnpd_3d.sdf")
            C.check("3B uretilen molekul", info["embedded"], ok=info["embedded"] > 0)
            C.check("3B basarisiz", info["failed"])
            summary["cmnpd"]["embed"] = info
        else:
            print("\n  (3B konformerler AŞAMA 2 cikti kumesine uygulanacak:"
                  " cok daha kucuk, ayni kod yolu -> common.embed_dataframe())")
    else:
        print("  (CMNPD adimi atlandi)")

    C.write_summary(STAGE, summary)
    C.banner("ASAMA 1 TAMAM — siradaki: python src/02_bbb_admet.py")


if __name__ == "__main__":
    main()
