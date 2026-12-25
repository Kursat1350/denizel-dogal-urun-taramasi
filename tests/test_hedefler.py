#!/usr/bin/env python3
"""Hedef secimi: katalog, cozumleyici, dizin duzeni, ligand/zincir secimi.

    python tests/test_hedefler.py <proje_kokü> [gecici_dizin]

Ag ERISIMI YOK: ChEMBL/RCSB'ye gidilmez. Sinanan sey, "yanlis hedefe
sessizce kosma" riskine karsi konan mantik:
  * katalogdaki her satir kendi dogrulamasindan geciyor mu,
  * bilinmeyen/yanlis yazilmis JSON alani SESSIZCE yok sayiliyor mu (hayir),
  * hedef degisince KLASORLER ve dosya adlari gercekten degisiyor mu,
  * ko-kristal ligand secimi suyu/cozucuyu/kofaktoru/modifiye aminoasidi
    atip dogru grubu seciyor mu, kopyalar birbirine karisiyor mu,
  * reseptor zinciri ligandin KENDI zincir harfinden degil TEMASTAN mi
    seciliyor,
  * CNS olmayan hedefte BBB kapisi gercekten kapaniyor mu.
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

basarisiz: list = []
gecen = 0


def bildir(ad: str, kosul: bool, ek: str = "") -> None:
    global gecen
    print(f"  [{'GECTI' if kosul else 'BASARISIZ'}] {ad}"
          + (f"  {ek}" if ek else ""))
    if kosul:
        gecen += 1
    else:
        basarisiz.append(ad)


def _json_dene(metin: str):
    """Ayristirilamazsa None dondurur (testi patlatmadan BASARISIZ yazsin)."""
    try:
        return json.loads(metin)
    except Exception:                                       # noqa: BLE001
        return None


def hata_bekle(ad: str, cagri, *tipler, icinde: str = "") -> None:
    """Cagri HATA vermeli. Vermezse sessiz bir kabul demektir."""
    try:
        sonuc = cagri()
    except tipler as exc:                                   # noqa: PERF203
        metin = str(exc)
        bildir(ad, (icinde.lower() in metin.lower()) if icinde else True,
               metin[:90])
        return
    except Exception as exc:                                # noqa: BLE001
        bildir(ad, False, f"beklenmeyen hata tipi: {type(exc).__name__}: {exc}")
        return
    bildir(ad, False, f"hata VERMEDI, dondu: {str(sonuc)[:60]}")


# ---------------------------------------------------------------------------
# Sahte PDB uretimi (gercek dosya indirmeden ligand/zincir mantigini sinamak)
# ---------------------------------------------------------------------------
def _satir(kayit: str, seri: int, ad: str, resad: str, zincir: str, resno: int,
           x: float, y: float, z: float, element: str) -> str:
    return (f"{kayit:<6s}{seri:>5d} {ad:^4s}{'':1s}{resad:>3s} {zincir:1s}"
            f"{resno:>4d}{'':1s}   {x:>8.3f}{y:>8.3f}{z:>8.3f}"
            f"{1.0:>6.2f}{0.0:>6.2f}          {element:>2s}")


def sahte_pdb() -> list:
    """6LU7 benzeri tuzak: ligand ZINCIR C'de, protein A'da, B uzakta.

    Icerik: A zincirinde ligandin yaninda 3 rezidu, B zincirinde UZAKTA
    daha fazla atom, su, SO4 (cozucu), FAD (kofaktor), TPO (modifiye
    aminoasit), ve LIG'in iki kopyasi (resnum 1 ve 2 — ikincisi uzakta).
    """
    satirlar = []
    n = 0
    # --- ligand: 8 agir atom, zincir C, resnum 1, orijin cevresinde
    for i in range(8):
        n += 1
        satirlar.append(_satir("HETATM", n, f"C{i}", "LIG", "C", 1,
                               0.5 * i, 0.0, 0.0, "C"))
    # --- ligandin IKINCI kopyasi: cok uzakta (grid kutusunu bozan durum)
    for i in range(8):
        n += 1
        satirlar.append(_satir("HETATM", n, f"C{i}", "LIG", "C", 2,
                               60.0 + 0.5 * i, 60.0, 60.0, "C"))
    # --- zincir A: ligandin 4 A icinde 3 rezidu (toplam 9 atom)
    for k, (resad, resno) in enumerate((("MET", 769), ("THR", 830),
                                        ("ASP", 831))):
        for j in range(3):
            n += 1
            satirlar.append(_satir("ATOM  ", n, ("N", "CA", "CB")[j], resad,
                                   "A", resno, 1.0 + k, 2.0 + 0.3 * j, 1.0,
                                   "N" if j == 0 else "C"))
    # --- zincir B: daha COK atom ama ligandtan 50 A uzakta
    for k in range(10):
        for j in range(3):
            n += 1
            satirlar.append(_satir("ATOM  ", n, ("N", "CA", "CB")[j], "ALA",
                                   "B", 100 + k, 50.0 + k, 50.0 + j, 50.0,
                                   "N" if j == 0 else "C"))
    # --- su, cozucu, kofaktor, modifiye aminoasit
    for i in range(4):
        n += 1
        satirlar.append(_satir("HETATM", n, "O", "HOH", "A", 500 + i,
                               3.0 + i, 3.0, 3.0, "O"))
    for i in range(5):                      # SO4: 5 atom, zaten cok kucuk
        n += 1
        satirlar.append(_satir("HETATM", n, f"O{i}", "SO4", "A", 600,
                               8.0 + i, 8.0, 8.0, "O"))
    for i in range(53):                     # FAD: EN BUYUK grup (tuzak)
        n += 1
        satirlar.append(_satir("HETATM", n, f"C{i % 10}", "FAD", "A", 700,
                               -10.0 - 0.3 * i, -10.0, -10.0, "C"))
    for i in range(11):                     # TPO: modifiye aminoasit
        n += 1
        satirlar.append(_satir("HETATM", n, f"C{i}", "TPO", "A", 160,
                               20.0 + 0.3 * i, 20.0, 20.0, "C"))
    return satirlar


def main() -> int:
    KOK = Path(sys.argv[1]).resolve()
    SRC = KOK / "src" if (KOK / "src").exists() else KOK
    GECICI = (GD.dogrula(sys.argv[2], cagiran="test_hedefler.py")
              if len(sys.argv) > 2
              else Path(tempfile.mkdtemp(prefix="gbm_hedef_test_")))
    GECICI.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(SRC))

    # config, PROJECT_ROOT'u import aninda GBM_ROOT'tan okuyor: testler
    # projeye YAZMASIN diye gecici bir kok veriyoruz.
    os.environ["GBM_ROOT"] = str(GECICI / "kok")
    os.environ.pop("GBM_HEDEF", None)

    import hedefler as H
    import config

    print("\n--- 1) Katalog butunlugu ---")
    bildir("katalog bos degil", len(H.KATALOG) >= 5, f"{len(H.KATALOG)} hedef")
    bildir("varsayilan anahtar katalogda",
           H.VARSAYILAN_ANAHTAR in H.KATALOG, H.VARSAYILAN_ANAHTAR)
    anahtar_tutarli = all(a == h.anahtar for a, h in H.KATALOG.items())
    bildir("sozluk anahtari ile Hedef.anahtar ayni", anahtar_tutarli)
    try:
        for h in H.KATALOG.values():
            h.dogrula()
        bildir("katalogdaki her satir dogrulamadan geciyor", True)
    except Exception as exc:                                # noqa: BLE001
        bildir("katalogdaki her satir dogrulamadan geciyor", False, str(exc))

    ciftler = [(h.chembl_id, h.pdb_id) for h in H.KATALOG.values()]
    bildir("ChEMBL/PDB cifti tekil", len(set(ciftler)) == len(ciftler))
    kaynaksiz = [h.anahtar for h in H.KATALOG.values()
                 if h.kilit_rezidu and not h.kilit_rezidu_kaynagi]
    bildir("kilit rezidu listesi olan her hedefin KAYNAGI var",
           not kaynaksiz, str(kaynaksiz))
    # Literatur listesi yalnizca kaynagi yazilabilen hedefte olmali
    lit = [h.anahtar for h in H.KATALOG.values() if h.kilit_rezidu]
    bildir("literatur cep listesi yalnizca belirli hedeflerde", bool(lit),
           f"literatur listesi olan: {lit}")
    cns = sorted(h.anahtar for h in H.KATALOG.values() if h.cns)
    bildir("hem CNS hem CNS-olmayan hedef var",
           0 < len(cns) < len(H.KATALOG), f"CNS: {cns}")

    print("\n--- 2) coz(): istek bicimleri ---")
    bildir("anahtar ile", H.coz("vegfr2").chembl_id == "CHEMBL279")
    bildir("buyuk harf/bosluk toleransi",
           H.coz("  VEGFR2 ").anahtar == "vegfr2")
    bildir("None -> varsayilan", H.coz(None).anahtar == H.VARSAYILAN_ANAHTAR)
    kisa = H.coz("CHEMBL279/4ASD")
    bildir("kisa bicim CHEMBL../PDB",
           kisa.chembl_id == "CHEMBL279" and kisa.pdb_id == "4ASD",
           f"{kisa.anahtar} {kisa.kaynak}")
    bildir("kisa bicimde ligand otomatige kaliyor",
           kisa.ligand_resname is None and kisa.kilit_rezidu == ())
    hata_bekle("bilinmeyen anahtar hata veriyor",
               lambda: H.coz("boylebirhedefyok"), H.HedefHatasi,
               icinde="boylebirhedefyok")
    bildir("bos istek varsayilan hedefe dusuyor",
           H.coz("   ").anahtar == H.VARSAYILAN_ANAHTAR)
    hata_bekle("eksik .json dosyasi anlasilir hata veriyor",
               lambda: H.coz("olmayan_hedef.json"),
               H.HedefHatasi, FileNotFoundError, icinde="olmayan_hedef")

    print("\n--- 3) JSON tanimi ---")
    jsonlu = GECICI / "hedefim.json"
    jsonlu.write_text(json.dumps({
        "anahtar": "hedefim", "ad": "HEDEFIM",
        "chembl_id": "CHEMBL1234", "pdb_id": "1ABC",
        "cns": True, "ligand_resname": "lig", "zincir": "b",
        "kilit_rezidu": ["ALA10", "GLY11"],
        "kilit_rezidu_kaynagi": "deneme",
    }, ensure_ascii=False), encoding="utf-8")
    jh = H.coz(str(jsonlu))
    bildir("json yolu cozuluyor", jh.anahtar == "hedefim")
    # HET kodu buyuk harfe cevrilir (PDB'de daima buyuktur); ZINCIR
    # cevrilmez, cunku PDB zincir kimligi harf buyuklugune duyarlidir.
    bildir("json'da ligand HET kodu buyuk harfe cevriliyor",
           jh.ligand_resname == "LIG", str(jh.ligand_resname))
    bildir("zincir kimligi OLDUGU GIBI korunuyor (PDB'de 'a' != 'A')",
           jh.zincir == "b", str(jh.zincir))
    bildir("kaynak_istek() json yolunu geri veriyor",
           jh.kaynak_istek() == str(jsonlu), jh.kaynak_istek())
    bildir("kaynak_istek() katalogda anahtari veriyor",
           H.coz("maob").kaynak_istek() == "maob")
    bildir("kaynak_istek() kisa bicimi geri veriyor",
           H.coz("CHEMBL279/4ASD").kaynak_istek() == "CHEMBL279/4ASD")

    # BILINMEYEN ALAN: 'CNS' yazan biri BBB kapisini sessizce kapatiyordu
    bozuk = GECICI / "bozuk.json"
    bozuk.write_text(json.dumps({
        "anahtar": "bozuk", "ad": "BOZUK", "chembl_id": "CHEMBL1",
        "pdb_id": "1ABC", "CNS": True}), encoding="utf-8")
    hata_bekle("bilinmeyen JSON alani SESSIZCE yok sayilmiyor",
               lambda: H.coz(str(bozuk)), H.HedefHatasi, icinde="CNS")

    for ad, veri, parca in (
        ("anahtar klasor adina uygun degilse hata",
         {"anahtar": "Buyuk Harf!", "ad": "X", "chembl_id": "CHEMBL1",
          "pdb_id": "1ABC"}, "anahtar"),
        ("chembl_id bicimi denetleniyor",
         {"anahtar": "x", "ad": "X", "chembl_id": "203", "pdb_id": "1ABC"},
         "chembl_id"),
        ("pdb_id bicimi denetleniyor",
         {"anahtar": "x", "ad": "X", "chembl_id": "CHEMBL1", "pdb_id": "1M"},
         "pdb_id"),
        ("kaynaksiz kilit rezidu listesi kabul edilmiyor",
         {"anahtar": "x", "ad": "X", "chembl_id": "CHEMBL1", "pdb_id": "1ABC",
          "kilit_rezidu": ["ALA10"]}, "kaynag"),
    ):
        hata_bekle(ad, lambda v=veri: H.Hedef.from_dict(v), H.HedefHatasi,
                   icinde=parca)

    # sablon gercekten cozulebilir bir iskelet mi
    sablon = json.loads(H.SABLON) if isinstance(H.SABLON, str) else dict(H.SABLON)
    bildir("sablon JSON ayristirilabiliyor", isinstance(sablon, dict))
    yol2 = GECICI / "sablon.json"
    sablon_tam = dict(sablon)
    sablon_tam.update({"anahtar": "sablonhedef", "ad": "SBL",
                       "chembl_id": "CHEMBL9", "pdb_id": "2ABC",
                       "gen": "SBLGEN"})
    sablon_tam = {k: v for k, v in sablon_tam.items() if v not in (None, "", [])}
    yol2.write_text(json.dumps(sablon_tam), encoding="utf-8")
    try:
        H.coz(str(yol2))
        bildir("doldurulmus sablon cozuluyor", True)
    except Exception as exc:                                # noqa: BLE001
        bildir("doldurulmus sablon cozuluyor", False, str(exc)[:120])

    # DOLDURULMAMIS sablon: bicim olarak gecerli ama var olmayan bir hedef.
    # Sessizce kabul edilirse hata, dakikalar sonra ChEMBL 404'u olarak
    # ve anlasilmaz bicimde cikiyordu.
    yol3 = GECICI / "sablon_bos.json"
    yol3.write_text(json.dumps({k: v for k, v in sablon.items()
                                if v not in (None, "", [])}), encoding="utf-8")
    hata_bekle("doldurulmamis sablon reddediliyor",
               lambda: H.coz(str(yol3)), H.HedefHatasi, icinde="doldurulmam")

    print("\n--- 4) config: hedefe gore yeniden baglanma ---")
    config.hedef_sec("egfr")
    egfr_results = config.RESULTS_DIR
    egfr_egitim = config.egitim_seti_yolu()
    bildir("EGFR: BBB kapisi acik", config.BBB_GEREKLI
           and config.KAPI_MODU == "bbb")
    bildir("EGFR: kapi kolonu bbb_rule_ok",
           config.kapi_kolonu() == "bbb_rule_ok", config.kapi_kolonu())
    bildir("EGFR: literatur cep listesi kullaniliyor",
           len(config.kilit_rezidular()) == 11
           and "literatur" in config.kilit_rezidu_kaynagi(),
           config.kilit_rezidu_kaynagi())
    bildir("EGFR: kontrol adi Erlotinib_control",
           config.kontrol_adi() == "Erlotinib_control", config.kontrol_adi())
    bildir("geriye donuk ERLOTINIB_* adlari duruyor",
           config.ERLOTINIB_NAME == config.kontrol_adi()
           and config.ERLOTINIB_SMILES == config.kontrol_smiles())

    config.hedef_sec("vegfr2")
    bildir("hedef degisince RESULTS_DIR degisiyor",
           config.RESULTS_DIR != egfr_results, str(config.RESULTS_DIR))
    bildir("hedef degisince egitim seti dosya adi degisiyor",
           config.egitim_seti_yolu() != egfr_egitim,
           config.egitim_seti_yolu().name)
    bildir("hedef adi dosya adinda geciyor",
           "vegfr2" in config.egitim_seti_yolu().name)
    bildir("chemprop model dizini hedefe ozel",
           "vegfr2" in config.chemprop_model_dizini().name,
           config.chemprop_model_dizini().name)
    bildir("VEGFR2: CNS DEGIL -> BBB kapisi kapali",
           not config.BBB_GEREKLI and config.KAPI_MODU == "ilac_benzeri")
    bildir("VEGFR2: kapi kolonu ilac_benzeri_ok",
           config.kapi_kolonu() == "ilac_benzeri_ok", config.kapi_kolonu())
    bildir("VEGFR2: bilesik skor QED tabanli",
           "QED" in config.birlesik_skor_adi().upper(),
           config.birlesik_skor_adi())
    bildir("VEGFR2: cep listesi literatur DEGIL",
           not config.HEDEF.kilit_rezidu)
    bildir("VEGFR2: kontrol adi hedefe ozel",
           config.kontrol_adi() != "Erlotinib_control", config.kontrol_adi())
    bildir("ALL_DIRS hedefin kokunun altinda",
           all(str(d).startswith(str(config.HEDEF_KOK))
               or d in (config.INPUT_DIR, config.BIN_DIR)
               for d in config.ALL_DIRS))
    bildir("input/ ve bin/ PAYLASILIYOR (hedefe gore degismiyor)",
           config.INPUT_DIR == config.PROJECT_ROOT / "input"
           and config.BIN_DIR == config.PROJECT_ROOT / "bin")

    config.hedef_sec("maob")
    bildir("MAO-B: FAD kofaktoru reseptorde korunuyor",
           "FAD" in config.KEEP_HETERO_RESNAMES)
    bildir("modifiye aminoasitler (TPO) her hedefte korunuyor",
           "TPO" in config.KEEP_HETERO_RESNAMES
           and "SEP" in config.KEEP_HETERO_RESNAMES)
    bildir("metaller korunuyor", "ZN" in config.KEEP_HETERO_RESNAMES
           and "MG" in config.KEEP_HETERO_RESNAMES)

    # hedef_dizinleri AKTIF hedefi bozmamali (arayuz buna guveniyor)
    aktif = config.HEDEF.anahtar
    d = config.hedef_dizinleri("cdk2")
    bildir("hedef_dizinleri aktif hedefi degistirmiyor",
           config.HEDEF.anahtar == aktif, config.HEDEF.anahtar)
    bildir("hedef_dizinleri dogru klasoru veriyor",
           d["results"] == config.PROJECT_ROOT / "cdk2" / "results",
           str(d["results"]))

    print("\n--- 5) Dizin duzeni: eski duz yerlesim ---")
    # Eski kurulumda PROJECT_ROOT/results zaten varsa VARSAYILAN hedef
    # oraya yazmaya devam etmeli; yoksa kullanicinin eski ciktilari
    # "kayip" gorunur.
    eski_kok = GECICI / "eski"
    (eski_kok / "results").mkdir(parents=True, exist_ok=True)
    (eski_kok / "docking").mkdir(parents=True, exist_ok=True)
    os.environ["GBM_ROOT"] = str(eski_kok)
    import importlib
    importlib.reload(config)
    bildir("eski duz duzen varsayilan hedefte korunuyor",
           config.duz_duzen() and config.RESULTS_DIR == eski_kok / "results",
           str(config.RESULTS_DIR))
    config.hedef_sec("braf")
    bildir("baska hedef eski duz duzene YAZMIYOR",
           not config.duz_duzen()
           and config.RESULTS_DIR == eski_kok / "braf" / "results",
           str(config.RESULTS_DIR))
    os.environ["GBM_ROOT"] = str(GECICI / "kok")
    importlib.reload(config)

    print("\n--- 6) common: ligand ve zincir secimi (sahte PDB) ---")
    try:
        import common as C
    except ImportError as exc:                              # noqa: BLE001
        print(f"  common ice aktarilamadi ({exc}) -> 6-8 atlandi")
        C = None

    if C is not None:
        satirlar = sahte_pdb()
        adaylar = C.kristal_ligand_adaylari(satirlar)
        ad_neden = {(a["resname"], a["resnum"]): a for a in adaylar}
        bildir("su (HOH) aday listesine bile girmiyor",
               not any(a["resname"] == "HOH" for a in adaylar))
        bildir("SO4 elendi (cozucu)",
               ad_neden[("SO4", "600")]["elendi"]
               and "cozucu" in ad_neden[("SO4", "600")]["neden"],
               ad_neden[("SO4", "600")]["neden"])
        bildir("FAD elendi (kofaktor) — en buyuk grup olmasina ragmen",
               ad_neden[("FAD", "700")]["elendi"]
               and "kofaktor" in ad_neden[("FAD", "700")]["neden"],
               f"{ad_neden[('FAD', '700')]['n_agir_atom']} atom, "
               f"{ad_neden[('FAD', '700')]['neden']}")
        bildir("TPO elendi (modifiye aminoasit)",
               ad_neden[("TPO", "160")]["elendi"]
               and "modifiye" in ad_neden[("TPO", "160")]["neden"])

        secim = C.kristal_ligand_sec(satirlar)
        bildir("otomatik secim LIG'i buluyor", secim["resname"] == "LIG",
               f"{secim['resname']} ({secim['secim_yolu']})")
        bildir("kopya sayisi bildiriliyor", secim.get("kopya_sayisi") == 2,
               str(secim.get("kopya_sayisi")))
        bildir("secim JSON'a yazilabiliyor (dairesel referans yok)",
               isinstance(json.dumps(secim), str))

        lig = C.extract_hetero_lines(satirlar, "LIG",
                                     resnum=secim["resnum"])
        hepsi = C.extract_hetero_lines(satirlar, "LIG")
        bildir("resnum ile TEK kopya aliniyor",
               len(lig) == 8 and len(hepsi) == 16,
               f"tek={len(lig)} hepsi={len(hepsi)}")

        zincir = C.ligand_zinciri_sec(satirlar, lig)
        bildir("reseptor zinciri TEMASA gore seciliyor (C degil A)",
               zincir["zincir"] == "A",
               f"{zincir['zincir']} | {zincir.get('secim_yolu')}")
        bildir("uzaktaki kalabalik zincir (B) secilmiyor",
               zincir["zincir"] != "B")

        rez = C.temas_rezidulari(satirlar, lig, kesme=4.5, zincir="A")
        bildir("temas rezidusu bulunuyor", len(rez) >= 2, str(rez))
        bildir("temas listesinde uzak zincirin rezidusu yok",
               not any(r.startswith("ALA") for r in rez), str(rez))

        hata_bekle("verilen ligand yoksa SESSIZCE baskasi secilmiyor",
                   lambda: C.kristal_ligand_sec(satirlar, resname="XYZ"),
                   RuntimeError, icinde="XYZ")

        apo = [ln for ln in satirlar if ln[:6] == "ATOM  "]
        hata_bekle("apo yapida anlasilir hata",
                   lambda: C.kristal_ligand_sec(apo), RuntimeError,
                   icinde="apo")

        print("\n--- 7) common: kapi bayraklari ve hedef imzasi ---")
        bayrak = C.rule_flags({"MW": 300, "cLogP": 2.0, "TPSA": 60, "HBD": 1,
                               "HBA": 4, "RotB": 3, "FormalCharge": 0})
        bildir("rule_flags ilac_benzeri_ok uretiyor",
               "ilac_benzeri_ok" in bayrak, str(bayrak))
        buyuk = C.rule_flags({"MW": 900, "cLogP": 8.0, "TPSA": 250, "HBD": 9,
                              "HBA": 20, "RotB": 15, "FormalCharge": 0})
        bildir("ilac_benzeri_ok buyuk molekulu eliyor",
               not buyuk["ilac_benzeri_ok"])
        bildir("BBB kurali ile ilac-benzerligi AYNI SEY DEGIL",
               set(bayrak) >= {"bbb_rule_ok", "ilac_benzeri_ok"})

        config.hedef_sec("egfr")
        imza1 = C.hedef_imzasi()
        config.hedef_sec("cdk2")
        imza2 = C.hedef_imzasi()
        bildir("hedef imzasi hedefe gore degisiyor (onbellek bayatlamaz)",
               imza1 != imza2)

        print("\n--- 8) common: --hedef bayragi ---")
        import argparse
        ap = argparse.ArgumentParser()
        C.hedef_bayragi_ekle(ap)
        a = ap.parse_args(["--hedef", "ache"])
        C.hedef_bayragini_isle(a)
        bildir("--hedef config'i yeniden bagliyor",
               config.HEDEF.anahtar == "ache", config.HEDEF.anahtar)
        bildir("--hedef GBM_HEDEF ortam degiskenini de kuruyor "
               "(alt surecler icin)",
               os.environ.get("GBM_HEDEF") == "ache",
               str(os.environ.get("GBM_HEDEF")))
        a2 = ap.parse_args(["--hedef", "ache", "--kristal-ligand", "abc",
                            "--zincir", "d"])
        C.hedef_bayragini_isle(a2)
        bildir("--kristal-ligand / --zincir elle gecersiz kiliyor",
               config.LIGAND_RESNAME == "ABC" and config.RECEPTOR_CHAIN == "d",
               f"{config.LIGAND_RESNAME}/{config.RECEPTOR_CHAIN}")
        bildir("elle verilen ligand SDF adresine de yansiyor",
               "ABC_ideal" in (config.LIGAND_IDEAL_SDF_URL or ""),
               str(config.LIGAND_IDEAL_SDF_URL))
        bildir("hedef_satiri() hedefi tek satirda ozetliyor",
               "AChE" in C.hedef_satiri(), C.hedef_satiri())

    # --- 9) hedefler.py komut satiri ------------------------------------
    # Belgelerde `--sablon > hedefim.json` yaziliyordu; deger zorunlu
    # oldugu icin bu komut argparse hatasi veriyordu.
    print("\n--- 9) hedefler.py komut satiri ---")
    import subprocess
    hp = str(SRC / "hedefler.py")
    s1 = subprocess.run([sys.executable, "-I", hp, "--sablon"],
                        capture_output=True, text=True, timeout=60)
    bildir("yalin --sablon ekrana gecerli JSON basiyor",
           s1.returncode == 0 and isinstance(
               _json_dene(s1.stdout), dict),
           f"rc={s1.returncode} {s1.stderr.strip()[:60]}")
    hedef_dosya = GECICI / "cli_sablon.json"
    s2 = subprocess.run([sys.executable, "-I", hp, "--sablon",
                         str(hedef_dosya)],
                        capture_output=True, text=True, timeout=60)
    bildir("--sablon DOSYA dosyaya yaziyor",
           s2.returncode == 0 and hedef_dosya.is_file()
           and isinstance(_json_dene(hedef_dosya.read_text(encoding="utf-8")),
                          dict),
           f"rc={s2.returncode} {s2.stderr.strip()[:60]}")
    bildir("sablonun yaninda aciklama dosyasi da olusuyor",
           (GECICI / "cli_sablon.json.aciklama.txt").is_file())
    s3 = subprocess.run([sys.executable, "-I", hp], capture_output=True,
                        text=True, timeout=60)
    bildir("yalin cagri butun katalogu listeliyor",
           s3.returncode == 0 and all(
               a in s3.stdout for a in H.KATALOG),
           f"rc={s3.returncode}")

    # --- 10) A26: glioblastomadaki rol, KAYNAKLI -------------------------
    # NEDEN: katalog her hedefe bir `hastalik` metni koyuyordu ve kapakta
    # "Hastalık" sutunu diye basiliyordu. Site "Alzheimer ilaci da
    # ariyoruz" (AChE), "melanom" (BRAF), "glokom" (CA II) diye
    # okunuyordu -- kimse boyle bir sey iddia etmemisti. Asagidaki
    # kurallar bu bosluklarin SESSIZCE geri gelmesini engelliyor.
    print("\n--- 10) A26: glioblastomadaki rol kaynakli mi ---")
    YAN = ("ache", "maob")
    for a, h in sorted(H.KATALOG.items()):
        # HICBIR HEDEF BOS KALMAZ: ya kaynakli bir gerekcesi vardir, ya
        # da gerekcesinin NEDEN olmadigi yazilidir. Ikisi de yoksa
        # kullanici bos bir hucre gorur ve "unutulmus mu, bilinmiyor mu"
        # ayirt edemez.
        bildir(f"{a}: ya gerekce ya gerekcesizlik notu var",
               bool(h.gbm_rolu.strip()) or bool(h.gbm_notu.strip()),
               "ikisi de bos")
        # Gerekce varsa KAYNAKSIZ olamaz. Proje kurali: her esik ve her
        # iddia kaynakli.
        if h.gbm_rolu.strip():
            bildir(f"{a}: gerekcesinin kaynagi var",
                   bool(h.gbm_kaynak.strip()), "kaynak bos")
            bildir(f"{a}: kaynakta doi geciyor",
                   "doi" in h.gbm_kaynak.lower(), h.gbm_kaynak[:60])
        # Gosterilecek metin HICBIR ZAMAN bos olmaz.
        bildir(f"{a}: gosterilecek metin bos degil",
               bool(h.gbm_rolu_metni(a in YAN).strip()))
        bildir(f"{a}: gbm_gerekceli alani metinle tutarli",
               h.gbm_gerekceli == bool(h.gbm_rolu.strip()))

    # Arat'in 18 Aralik 2026 karari: bu ucu katalogta KALIYOR ama
    # "yontem ornegi" diye isaretleniyor. Biri sessizce "gerekceli"
    # yapilirsa site yine yanlis sey anlatmaya baslar.
    for a, akraba in (("abl1", "PDGFR"), ("cdk2", "CDK4"), ("ca2", "CA IX")):
        h = H.KATALOG[a]
        bildir(f"{a}: gerekceli DEGIL (Arat'in karari)",
               not h.gbm_gerekceli)
        bildir(f"{a}: notunda beyin tumorundeki dogru akraba yaziyor "
               f"({akraba})", akraba.lower() in h.gbm_notu.lower(),
               h.gbm_notu[:80])
        bildir(f"{a}: notu kaynakli", "doi" in h.gbm_notu.lower(),
               h.gbm_notu[:80])
        bildir(f"{a}: gosterilen metin 'yontem ornegi' diyor",
               "yöntem örneği" in h.gbm_rolu_metni())

    # Yan hedeflerde "gerekce bulunamadi" demek YANLIS olur: orada
    # gerekce ARANMADI, cunku o hedef ilac icin kosmuyor.
    for a in YAN:
        h = H.KATALOG[a]
        bildir(f"{a}: yan hedef metni 'gerekce bulunamadi' DEMIYOR",
               "bulunamadı" not in h.gbm_rolu_metni(True))
        bildir(f"{a}: yan hedef metni yan etkiyi anlatiyor",
               "yan etki" in h.gbm_rolu_metni(True).lower())
        bildir(f"{a}: notu 'ilac ARANMIYOR' diyor",
               "ARANMIYOR" in h.gbm_notu, h.gbm_notu[:60])

    # Gercekten glioblastoma gerekcesi olanlar: metinde beyin tumoru
    # gecmeli, yoksa gerekce baska bir hastaligi anlatiyordur.
    for a in ("egfr", "vegfr2", "braf", "parp1", "met"):
        h = H.KATALOG[a]
        bildir(f"{a}: gerekceli", h.gbm_gerekceli)
        bildir(f"{a}: gerekcesi glioblastomadan soz ediyor",
               "glioblastom" in h.gbm_rolu.lower(), h.gbm_rolu[:70])

    # `hastalik` SILINMEDI: o bilgi dogru, yalnizca sorulan soru degil.
    bildir("hastalik alani korunuyor (bilgi silinmedi)",
           all(H.KATALOG[a].hastalik for a in ("braf", "abl1", "ca2")))

    # --- 10b) A28: yanlis aile uyesinin DOGRU AKRABASI katalogta ---------
    # NEDEN: A26 olctu ki ABL1, CDK2 ve CA II'nin ucu de, glioblastomada
    # gercekten onemli olan ailenin YANLIS uyesi. O zaman dogru uyeyi
    # gostermek yetmisti ("notunda yaziyor"); A28 onlari katalogta
    # kullanilabilir hale getirdi. Asagidaki kurallar, bu dort satirin
    # sessizce bozulmasini (kimlik degismesi, gerekcenin kaynaksiz
    # kalmasi, kilit rezidunun ezberden yazilmasi) engelliyor.
    print("\n--- 10b) A28: dogru akrabalar katalogta ---")
    A28 = {
        "pdgfra": ("CHEMBL2007", "6JOL", "STI", "CHEMBL941"),
        "cdk4":   ("CHEMBL331",  "7SJ3", "6ZV", "CHEMBL3301610"),
        "cdk6":   ("CHEMBL2508", "5L2S", "6ZV", "CHEMBL3301610"),
        "ca9":    ("CHEMBL3594", "3IAI", "AZM", "CHEMBL20"),
    }
    for a, (chembl, pdb, lig, kontrol) in sorted(A28.items()):
        bildir(f"{a}: katalogta var", a in H.KATALOG)
        h = H.KATALOG[a]
        # Kimlikler 23 Aralik 2026'da CANLI ChEMBL ve RCSB'ye karsi
        # dogrulandi. Degistirilirse yeniden dogrulanmasi gerekir.
        bildir(f"{a}: ChEMBL kimligi {chembl}", h.chembl_id == chembl,
               h.chembl_id)
        bildir(f"{a}: PDB kimligi {pdb}", h.pdb_id == pdb, h.pdb_id)
        bildir(f"{a}: ko-kristal ligand {lig}", h.ligand_resname == lig,
               str(h.ligand_resname))
        bildir(f"{a}: referans ilacin ChEMBL kimligi {kontrol}",
               h.kontrol_chembl == kontrol, str(h.kontrol_chembl))
        bildir(f"{a}: referans ilacin YAPISI var",
               bool(h.kontrol_smiles))
        # Bu dordu gercek bir GBM gerekcesiyle girdi; "yontem ornegi"
        # DEGILLER. Biri gerekcesiz kalirsa katalog yine eski halindeki
        # gibi "neden burada?" sorusunu cevapsiz birakir.
        bildir(f"{a}: gerekceli (yontem ornegi DEGIL)", h.gbm_gerekceli)
        bildir(f"{a}: kaynakta doi geciyor",
               "doi" in h.gbm_kaynak.lower(), h.gbm_kaynak[:60])
        # Amac beyin tumoru: dordu de BBB kapisindan gecmeli.
        bildir(f"{a}: CNS kapisi acik (beyin hedefi)", h.cns)
        bildir(f"{a}: kapi modu bbb", h.kapi_modu == "bbb", h.kapi_modu)
        # Kilit rezidu EZBERDEN yazilmadi: kaynagi "olculdu" diyor ve
        # hangi yapidan olculdugu yaziyor.
        bildir(f"{a}: kilit rezidu listesi dolu", len(h.kilit_rezidu) >= 9,
               str(len(h.kilit_rezidu)))
        bildir(f"{a}: kilit rezidunun kaynagi OLCUM",
               "olculdu" in h.kilit_rezidu_kaynagi.lower(),
               h.kilit_rezidu_kaynagi[:60])
        bildir(f"{a}: kaynakta olculen yapi yaziyor ({pdb})",
               pdb in h.kilit_rezidu_kaynagi, h.kilit_rezidu_kaynagi[:60])
        bildir(f"{a}: imza H-bagi listesi dolu", bool(h.imza_hbond))
        # Olculen her imza rezidusu kilit rezidu listesinde de olmali:
        # olmazsa rapor, cebin tarifinde gecmeyen bir rezidu icin
        # "imza etkilesim" der.
        bildir(f"{a}: imza rezidulerinin hepsi kilit listede",
               set(h.imza_hbond) <= set(h.kilit_rezidu),
               str(set(h.imza_hbond) - set(h.kilit_rezidu)))

    # CDK4 ile CDK6 AYNI cebi paylasir ama numaralandirma BES KAYIKTIR.
    # Iki listeyi karistirmak sessizce yanlis rezidu secer; bu yuzden
    # listelerin AYNI OLMADIGI ayrica siniliyor.
    bildir("cdk4 ve cdk6 kilit rezidu listeleri AYNI DEGIL",
           H.KATALOG["cdk4"].kilit_rezidu != H.KATALOG["cdk6"].kilit_rezidu)
    bildir("cdk6 mentesesi VAL101", "VAL101" in H.KATALOG["cdk6"].kilit_rezidu)
    bildir("cdk4 mentesesi VAL96", "VAL96" in H.KATALOG["cdk4"].kilit_rezidu)
    bildir("cdk4 ve cdk6 ayni referans ilaci kullaniyor (abemasiklib)",
           H.KATALOG["cdk4"].kontrol_chembl == H.KATALOG["cdk6"].kontrol_chembl)

    # CA IX katalitik cinko TASIR: kofaktor reseptorde kalmazsa
    # sulfonamid cebi diye bir sey kalmaz.
    bildir("ca9: katalitik cinko korunuyor",
           "ZN" in H.KATALOG["ca9"].koru_hetero,
           str(H.KATALOG["ca9"].koru_hetero))
    bildir("ca9: cinko ucgeni kilit rezidulerde",
           {"HIS94", "HIS96", "HIS119"} <= set(H.KATALOG["ca9"].kilit_rezidu))

    # Eski uc hedefin notu artik dogru akrabanin KATALOG ANAHTARINI
    # veriyor. Kullanici "PDGFR onemliymis" deyip nereye bakacagini
    # bilemiyordu; artik yazili.
    for a, anahtar in (("abl1", "pdgfra"), ("cdk2", "cdk4"),
                       ("cdk2", "cdk6"), ("ca2", "ca9")):
        bildir(f"{a}: notu `{anahtar}` anahtarini gosteriyor",
               anahtar in H.KATALOG[a].gbm_notu,
               H.KATALOG[a].gbm_notu[-90:])
        bildir(f"{a}: gosterilen akraba katalogta gercekten var",
               anahtar in H.KATALOG)

    # Egitim verisi sinirlari KAYITLI: bu dort hedefin ChEMBL kaydi
    # katalogtaki eskilerden az. Sayiyi gizlemek, siralamayi oldugundan
    # guvenilir gosterirdi.
    for a in ("pdgfra", "cdk4", "cdk6"):
        bildir(f"{a}: egitim verisi sinirini YAZIYOR",
               "EĞİTİM VERİSİ SINIRI" in H.KATALOG[a].notlar,
               H.KATALOG[a].notlar[:60])

    # REDOCKING SONUCU NOTTA YAZILI OLMAK ZORUNDA.
    # NEDEN: A28 dort hedefi katalogta kullanilabilir yapti, ama ucu
    # protokol dogrulamasindan GECTI, biri (ca9) GECMEDI. Gecmeyeni
    # "eklendi" diye yazip sonucu gizlemek, kullaniciya dogrulanmamis bir
    # siralamayi dogrulanmis gibi gosterirdi. Asagidakiler o cumlelerin
    # sessizce silinmesini engelliyor.
    for a, rmsd in (("pdgfra", "0.505"), ("cdk4", "1.711"), ("cdk6", "1.510")):
        bildir(f"{a}: redocking GECTIGI ve RMSD'si notta yaziyor",
               "REDOCKING DOĞRULANDI" in H.KATALOG[a].notlar
               and rmsd in H.KATALOG[a].notlar,
               H.KATALOG[a].notlar[:70])
    for a in ("ca9", "ca2"):
        bildir(f"{a}: redocking GECMEDIGI notta yaziyor",
               "REDOCKING GEÇMEDİ" in H.KATALOG[a].notlar,
               H.KATALOG[a].notlar[:70])
        bildir(f"{a}: olculen RMSD notta yaziyor",
               ("5.944" if a == "ca9" else "7.919") in H.KATALOG[a].notlar)
        bildir(f"{a}: A50 maddesine yonlendiriyor",
               "A50" in H.KATALOG[a].notlar)

    # A50 OLCUMU (23 Aralik 2026): GNINA iki hedefte de kosuldu; `ca9`
    # kurtuldu, `ca2` kurtulmadi. NEDEN DENETLENIYOR: "GNINA kurtarir"
    # cumlesi 23 Aralik oglene kadar TAHMINDI. Olculdu; simdi sayilari
    # notlardan silmek, tahminle olcumu yeniden birbirine karistirirdi.
    _ca9 = H.KATALOG["ca9"].notlar
    bildir("ca9: GNINA'nin KURTARDIGI yaziyor", "GNINA BU HEDEFİ KURTARDI" in _ca9)
    bildir("ca9: puanlama yolunun sayisi var (1.813)", "1.813" in _ca9)
    bildir("ca9: arama yolunun sayisi var (0.989)", "0.989" in _ca9)
    # EN ONEMLI SATIR: iki GNINA olcusu ayni seyi SOYLEMIYOR. CNNaffinity
    # yanlis pozu uste koydu ve asama 6 onu konsensus bileseni kullaniyor.
    # Bu uyari notta kalmazsa, siralama sessizce yanlis pozu odullendirir.
    bildir("ca9: CNNscore ile CNNaffinity'nin AYRILDIGI yaziyor",
           "CNNaffinity" in _ca9 and "CNNscore" in _ca9
           and "3.967" in _ca9)
    bildir("ca9: olcumun SINIRI yaziyor (tek tohum, tek ligand)",
           "TEK tohumla" in _ca9)
    bildir("ca9: asama 4'un HALA durdugu yaziyor", "HÂLÂ duruyor" in _ca9)

    _ca2 = H.KATALOG["ca2"].notlar
    bildir("ca2: GNINA'nin da KURTARMADIGI yaziyor", "KURTULMADI" in _ca2)
    bildir("ca2: aramanin dogru pozu bulup siralayamadigi yaziyor",
           "1.175" in _ca2 and "5.104" in _ca2)
    # ca2'de Vina dokuz poza da 0.00 kcal/mol verdi: bu bir skor degil,
    # skorun hesaplanamadiginin isareti. Ayri bir kusur olabilir ve
    # OLCULMEDI -- notun bunu "olculmedi" diye soylemesi sart.
    bildir("ca2: 0.00 kcal/mol bulgusu notta, 'olculmedi' diyerek",
           "0.00 kcal/mol" in _ca2 and "ÖLÇÜLMEDİ" in _ca2)

    # PDGFRA yapisinin makalesi YOK; bu, notta yazili olmak zorunda.
    bildir("pdgfra: yapinin makalesizligi notta yaziyor",
           "To be published" in H.KATALOG["pdgfra"].notlar)
    # CDK4 yapisi iki zincirli (siklin D3); reseptore siklin DAHIL DEGIL.
    bildir("cdk4: siklin zinciri notta aciklaniyor",
           "siklin" in H.KATALOG["cdk4"].notlar.lower()
           and H.KATALOG["cdk4"].zincir == "A",
           str(H.KATALOG["cdk4"].zincir))

    # JSON sablonu da yeni alanlari tanitmali, yoksa kendi hedefini
    # tanimlayan kullanici bu alanlari hic ogrenemez.
    bildir("JSON sablonunda gbm_rolu var", "gbm_rolu" in H.SABLON)
    bildir("JSON sablonunda gbm_kaynak var", "gbm_kaynak" in H.SABLON)

    # config.hedef_baglami(): rapor/site basliginin onune gelen baglam.
    import importlib
    import config as _cfg
    for a, beklenen in (("egfr", "Glioblastoma"),
                        ("ache", "Yan etki kontrolü"),
                        ("cdk2", "Yöntem örneği")):
        os.environ["GBM_HEDEF"] = a
        importlib.reload(_cfg)
        bildir(f"hedef_baglami({a}) = {beklenen!r}",
               _cfg.hedef_baglami() == beklenen, _cfg.hedef_baglami())
    os.environ.pop("GBM_HEDEF", None)
    importlib.reload(_cfg)

    # -----------------------------------------------------------------
    # A27: ARAYUZDEKI FORMDAN HEDEF EKLEME
    #
    # Sinanan sey, formun kendisi degil (o Gradio'ya bagli): formun
    # cagirdigi MANTIK. En onemli iki risk:
    #   1) Kullanicinin yazdigi kisa addan uretilen KLASOR adi katalogdaki
    #      bir anahtarla cakisirsa, kosu baska bir hedefin klasorune yazar
    #      ve iki hedefin sonuclari birbirine karisir.
    #   2) Formdan kurulan hedef diske yazilmadan calistirilirsa alt surec
    #      onu katalogda arar, bulamaz ve dakikalar sonra anlamsiz bir
    #      hatayla doner.
    # -----------------------------------------------------------------
    print("A27: formdan hedef ekleme")

    h_form = H.formdan(ad="EGFR deneme #2", chembl_id="chembl203",
                       pdb_id="1M17", gen="EGFR", cns=True)
    bildir("formdan: anahtar klasor adi olarak gecerli",
           bool(H.ANAHTAR_KALIBI.match(h_form.anahtar)), h_form.anahtar)
    bildir("formdan: ChEMBL kimligi BUYUK harfe cevrildi",
           h_form.chembl_id == "CHEMBL203", h_form.chembl_id)
    bildir("formdan: cns secimi korundu (BBB kapisi)", h_form.cns is True)
    bildir("formdan: gerekce yoksa gbm_notu DOLDURULDU",
           "gerekçe girilmedi" in h_form.gbm_notu, h_form.gbm_notu[:50])

    # Cakisma: katalogdaki bir anahtari ASLA ele gecirmemeli.
    for _ad in ("EGFR", "egfr", "ache", "MAO-B", "Cdk2"):
        _a = H.anahtar_uret(_ad, "CHEMBL999")
        bildir(f"anahtar_uret({_ad!r}) katalogdaki anahtari ele GECIRMIYOR",
               _a not in H.KATALOG, _a)

    # Bozuk/uc girdiler de gecerli bir klasor adi vermeli.
    for _ad in ("!!!", "   ", "Türkçe Hedef Adı", "a" * 80,
                "---", "99 bottles"):
        _a = H.anahtar_uret(_ad, "CHEMBL1")
        bildir(f"anahtar_uret({_ad[:14]!r}) gecerli klasor adi",
               bool(H.ANAHTAR_KALIBI.match(_a)), _a)

    # Yanlis girdi SESSIZCE kabul edilmemeli; her biri nedenini soylemeli.
    hata_bekle("formdan: ChEMBL kimligi bozuksa durur",
               lambda: H.formdan(ad="X", chembl_id="203", pdb_id="1M17"),
               H.HedefHatasi, icinde="chembl_id")
    hata_bekle("formdan: PDB kimligi bozuksa durur",
               lambda: H.formdan(ad="X", chembl_id="CHEMBL203", pdb_id="XX"),
               H.HedefHatasi, icinde="pdb_id")
    hata_bekle("formdan: kisa ad bossa durur",
               lambda: H.formdan(ad="  ", chembl_id="CHEMBL203",
                                 pdb_id="1M17"),
               H.HedefHatasi, icinde="Kısa ad")
    hata_bekle("formdan: referans ilacin YAPISI yoksa durur",
               lambda: H.formdan(ad="X", chembl_id="CHEMBL203", pdb_id="1M17",
                                 kontrol_chembl="CHEMBL553"),
               H.HedefHatasi, icinde="kontrol_smiles")
    hata_bekle("formdan: KAYNAKSIZ rol cumlesi kabul EDILMIYOR",
               lambda: H.formdan(ad="X", chembl_id="CHEMBL203", pdb_id="1M17",
                                 gbm_rolu="onemli bir hedeftir"),
               H.HedefHatasi, icinde="Rol açıklaması")

    # Kaynakli rol KABUL edilmeli (kural, bilgi girmeyi engellememeli).
    _h_rol = H.formdan(ad="X", chembl_id="CHEMBL203", pdb_id="1M17",
                       gbm_rolu="GBM'de siklikla degisir",
                       gbm_kaynak="Le Rhun ve ark. 2019")
    bildir("formdan: KAYNAKLI rol kabul ediliyor",
           _h_rol.gbm_gerekceli and not _h_rol.gbm_notu,
           _h_rol.gbm_kaynak)

    # Yazilmadan calistirilirsa YUKSEK SESLE durmali (sessiz anahtar degil).
    hata_bekle("yazilmamis form hedefi kaynak_istek() vermiyor",
               h_form.kaynak_istek, H.HedefHatasi, icinde="json")

    # Yaz -> oku: alt surece gidecek deger artik DOSYA YOLU.
    _d = Path(tempfile.mkdtemp())
    _y = H.json_yaz(h_form, _d / "hedefim.json")
    _h2 = H.json_oku(_y)
    bildir("yazildiktan sonra kaynak_istek() dosya yolu",
           Path(_h2.kaynak_istek()) == _y, _h2.kaynak_istek())
    bildir("gidis-donus: cns korundu", _h2.cns is True)
    bildir("gidis-donus: ad ve anahtar korundu",
           (_h2.ad, _h2.anahtar) == (h_form.ad, h_form.anahtar))
    bildir("coz() form dosyasini geri okuyabiliyor",
           H.coz(str(_y)).chembl_id == "CHEMBL203")

    # ---------------------------------------------------------------- A3
    # NEDEN: `cns` isareti ASAMA 2'nin kapisini mekanik olarak seciyor
    # (True -> kan-beyin bariyeri, False -> ilac-benzerligi) ama o
    # isaretin NEDEN oyle konuldugu hicbir yerde yazmiyordu. Amac beyin
    # tumoru oldugu icin, VEGFR2'de cikan "beyne gecis olculmedi"
    # cumlesi okuyana unutulmus bir ayar gibi gorunuyordu. Asagidaki
    # kurallar gerekcenin sessizce bosalmasini engelliyor.
    # --- Y4: METAL KOORDINASYONU UYARISI (25 Aralik 2026) --------------
    # Reseptorde iyonu KORUMAK, Vina'nin o koordinasyonu dogru puanladigi
    # anlamina gelmez (A50'de olculdu). Uyari metni tek kaynakta.
    # TUZAK: `koru_hetero` kofaktor de tasiyabilir -- MAO-B'de FAD. FAD
    # metal DEGILDIR; ilk yazimda uyari ona da cikiyordu ve yayindaki bes
    # sayfadan birine yanlis cumle koyacakti.
    print("\n--- 10b-2) Y4: metal koordinasyonu uyarisi ---")
    bildir("ca9 korunan metali ZN olarak buluyor",
           H.korunan_metaller(H.KATALOG["ca9"]) == ("ZN",))
    bildir("ca2 korunan metali ZN olarak buluyor",
           H.korunan_metaller(H.KATALOG["ca2"]) == ("ZN",))
    bildir("maob'daki FAD METAL SAYILMIYOR",
           H.korunan_metaller(H.KATALOG["maob"]) == ())
    bildir("FAD metal listesinde degil", "FAD" not in H.METAL_IYONLARI)
    _mu = H.metal_uyarisi(H.korunan_metaller(H.KATALOG["ca9"]))
    bildir("metal uyarisi modellenmedigini ACIKCA soyluyor",
           "MODELLENMİYOR" in _mu and "ZN" in _mu)
    bildir("metal uyarisi mutlak skorun yaniltici oldugunu yaziyor",
           "yanıltıcıdır" in _mu and "referansla kıyas" in _mu)
    bildir("metalsiz hedefte uyari BOS (uydurma cumle yok)",
           H.metal_uyarisi(H.korunan_metaller(H.KATALOG["egfr"])) == "")
    # Tek kaynak: metni iki ayri yerde yazmak yasak.
    for _dosya in ("src/07_yayinla.py", "src/hesapla_hedef_listesi.py"):
        _ic = (KOK / _dosya).read_text(encoding="utf-8")
        bildir(f"{_dosya}: metal uyarisini hedeften okuyor",
               "metal_uyarisi" in _ic)
        bildir(f"{_dosya}: uyari metninin IKINCI kopyasi yok",
               "MODELLENMİYOR: Vina" not in _ic)

    print("\n--- 10c) A3: kapinin gerekcesi yaziyor mu ---")
    for a, h in sorted(H.KATALOG.items()):
        bildir(f"{a}: kapi gerekcesi yazili", bool(h.kapi_gerekce.strip()),
               "gerekce bos")
        bildir(f"{a}: gosterilecek gerekce metni bos degil",
               bool(h.kapi_gerekce_metni().strip()))
        # Gerekce bir yayina atif yapiyorsa (icinde yil geciyorsa)
        # kaynagi da yazili olmali -- kilit_rezidu kuralinin aynisi.
        if re.search(r"\b(19|20)\d{2}\b", h.kapi_gerekce):
            bildir(f"{a}: yayina atif yapan gerekcenin kaynagi var",
                   bool(h.kapi_kaynak.strip()), "kaynak bos")
            bildir(f"{a}: kapi kaynaginda doi geciyor",
                   "doi" in h.kapi_kaynak.lower(), h.kapi_kaynak[:60])
        # CNS OLMAYAN hedefte gerekce, beyne gecisin OLCULMEDIGINI
        # soylemek zorunda: A3'un asil sikayeti buydu.
        if not h.cns:
            bildir(f"{a}: gerekce 'olculmuyor' diyor",
                   "ÖLÇÜLMÜYOR" in h.kapi_gerekce, h.kapi_gerekce[:70])
    # Gerekce YAZILMAMISSA bos birakilmaz: "yazilmadi" denir.
    _bos = H.Hedef(anahtar="bos", ad="BOS", chembl_id="CHEMBL1",
                   pdb_id="1ABC", cns=False)
    bildir("gerekce yoksa metin 'yazilmadi' diyor",
           "GEREKÇESİ yazılmadı" in _bos.kapi_gerekce_metni(),
           _bos.kapi_gerekce_metni()[:70])
    _bos_cns = H.Hedef(anahtar="bos2", ad="BOS2", chembl_id="CHEMBL1",
                       pdb_id="1ABC", cns=True)
    bildir("CNS hedefinde de gerekcesizlik yaziyor",
           "GEREKÇESİ yazılmadı" in _bos_cns.kapi_gerekce_metni())
    bildir("bos gerekcede iki metin AYRI (kapi farkli)",
           _bos.kapi_gerekce_metni() != _bos_cns.kapi_gerekce_metni())
    # Kaynaksiz, yayina atif yapan gerekce REDDEDILIR.
    hata_bekle("yayina atif yapan kaynaksiz gerekce reddediliyor",
               lambda: H.Hedef(anahtar="k", ad="K", chembl_id="CHEMBL1",
                               pdb_id="1ABC",
                               kapi_gerekce="Biri ve ark. 2019 boyle diyor"
                               ).dogrula(),
               H.HedefHatasi, icinde="kapi_kaynak")
    # JSON gidis-donusu alanlari KAYBETMEMELI.
    _jy = GECICI / "kapi_gerekce.json"
    H.json_yaz(H.KATALOG["vegfr2"], _jy)
    _jg = H.json_oku(_jy)
    bildir("JSON gidis-donusu kapi gerekcesini koruyor",
           _jg.kapi_gerekce == H.KATALOG["vegfr2"].kapi_gerekce)
    bildir("JSON gidis-donusu kapi kaynagini koruyor",
           _jg.kapi_kaynak == H.KATALOG["vegfr2"].kapi_kaynak)
    # Sablonda da olmali: kendi hedefini yazan bu alani gorsun.
    bildir("sablonda kapi_gerekce alani var", "kapi_gerekce" in H.SABLON)
    bildir("sablon aciklamasi kapi_gerekce'yi anlatiyor",
           "kapi_gerekce" in H.SABLON_ACIKLAMA)
    # TEK KAYNAK (A48'in dersi): gerekce metni yalnizca katalogta durur.
    # Site/kapak kendi kopyasini tasirsa biri duzeltilip oteki unutulur.
    for _dosya in ("src/07_yayinla.py", "src/kapak.py",
                   "src/06_consensus_ranking.py", "app/arayuz.py"):
        _ic = (KOK / _dosya).read_text(encoding="utf-8")
        bildir(f"{_dosya}: gerekceyi hedeften okuyor",
               "kapi_gerekce" in _ic)
        bildir(f"{_dosya}: gerekce metninin IKINCI kopyasi yok",
               "ENDOTEL" not in _ic)

    print("\n--- 10d) A52: braf ve parp1 bariyer kapisina alindi ---")
    # Arat 23 Aralik 2026'da "evet" dedi: ikisinin de hedefi hucrenin
    # ICINDE (BRAF kinaz, PARP1 cekirdekte onarim enzimi), oraya varmak
    # icin bariyerin arkasina gecmek gerek. Bu denetim, isaretin bir
    # gun sessizce geri alinmasini yakalar.
    for _a, _iz in (("braf", "İÇİNDE"), ("parp1", "ÇEKİRDEĞİNDE")):
        _h = H.KATALOG[_a]
        bildir(f"{_a}: beyin hedefi diye isaretli", _h.cns is True)
        bildir(f"{_a}: kapi modu bbb", _h.kapi_modu == "bbb", _h.kapi_modu)
        bildir(f"{_a}: gerekce hedefin YERINI soyluyor",
               _iz in _h.kapi_gerekce, _h.kapi_gerekce[:70])
        # Karar kimin oldugu ve hangi maddeden geldigi yazili olmali:
        # yarin "bu neden boyle?" diye soran biri cevabi burada bulsun.
        bildir(f"{_a}: gerekce karari ve maddeyi aniyor",
               "A52" in _h.kapi_gerekce)
        # Bedeli de yazili: kapi aday havuzunu kucultuyor.
        bildir(f"{_a}: gerekce havuzun kuculdugunu yaziyor",
               "KÜÇÜLTÜR" in _h.kapi_gerekce)
        # Ikisi de yayina atif yapiyor -> kaynak ZORUNLU (yukaridaki
        # genel denetim de bunu goruyor, burada acikca tekrarlaniyor).
        bildir(f"{_a}: kapi kaynaginda doi var",
               "doi" in _h.kapi_kaynak.lower(), _h.kapi_kaynak[:60])
    # Bu is A3'un acik ucuydu: artik hicbir hedefin gerekcesinde
    # "gozden gecirilmeli" diye bekleyen bir uyari KALMAMALI.
    _bekleyen = sorted(h.anahtar for h in H.KATALOG.values()
                       if "gözden geçirilmeli" in h.kapi_gerekce)
    bildir("hicbir kapida 'gozden gecirilmeli' uyarisi kalmadi",
           not _bekleyen, str(_bekleyen))
    # Kapi dagilimi: 10 bariyer / 4 ilac-benzerligi. Sayi degisirse
    # birinin isareti degismis demektir; o zaman belgeler de guncellenmeli.
    _bbb = sorted(h.anahtar for h in H.KATALOG.values() if h.cns)
    bildir("bariyer kapili hedef sayisi 10", len(_bbb) == 10, str(len(_bbb)))
    bildir("ilac-benzerligi kapili hedef sayisi 4",
           len(H.KATALOG) - len(_bbb) == 4)

    print()
    print(f"GECTI: {gecen}   BASARISIZ: {len(basarisiz)}")
    if basarisiz:
        print("SONUC: BASARISIZ ->")
        for ad in basarisiz:
            print(f"   - {ad}")
    else:
        print("SONUC: GECTI")
    return 0 if not basarisiz else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main())
