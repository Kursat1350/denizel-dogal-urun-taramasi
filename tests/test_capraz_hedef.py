#!/usr/bin/env python3
"""
Referans ilac esigi, capraz hedef kesisimi ve yan hedef isaretlemesi.

NE SINANIYOR -- ve NEDEN bunlar

1) REFERANS ILAC ON ELEMEYE TAKILMAMALI.
   Kullanicinin istegi acikti: "referans ilac tanimliysa, %10'luk on eleme
   kesmesine takilmadan ayni skorlama ve docking surecinden gecsin".
   Altyapi bunu zaten yapiyordu (asama 3 kontrolu aday havuzunun DISINDA
   ek satir olarak ekliyor, asama 4 secimden SONRA concat ediyor) ama
   hicbir sey bunu KORUMUYORDU. Birinin kontrolu `sel`'in icine almasi
   yeterdi: kontrol ilk %10'a girmezse sessizce dusen bir esik olurdu ve
   rapor "referans yok" derdi. Bu yuzden yapisal denetim var.

2) ESIK HESABI YONU. Vina'da DAHA NEGATIF = DAHA IYI. `ref_delta`
   aday - referans oldugu icin NEGATIF olan iyidir. Isaret bir kez ters
   yazilirsa butun rapor tersine doner ve hicbir sey cokmedigi icin
   kimse fark etmez.

3) KONTROL SATIRININ KENDISI ESIGIN "USTUNDE" SAYILMAMALI. Kendisiyle
   kiyaslanan bir molekul her zaman beraberedir; sayiya katilirsa
   "7 adaydan 3'u referansi gecti" yerine 4 yazardi.

4) HEDEFLER ARASI KIYAS MUTLAK kcal/mol ILE YAPILMAMALI. Vina skoru cep
   hacmine gore sistematik kayar. capraz_hedef.py bu yuzden once
   `ref_delta`, yoksa `consensus_rank` kullanir; hangisini kullandigini
   ozette yazar. Bu TERCIH SIRASI sinaniyor.

5) YAN HEDEFTE REFERANS YOKSA UYARI URETILMEMELI. Uydurma bir esikle
   "temiz" raporu vermek, hic bakmamaktan kotudur: arastirmaci bakildigini
   sanir. Atlama ve SEBEBI ozete yazilmali.

6) HICBIR SATIR SILINMEMELI. Istegin kendi cumlesi: "ham veriden
   silinmesin, ancak uyari etiketiyle isaretlensin".

Kullanim:
  <python> test_capraz_hedef.py <proje_koku>
"""
from __future__ import annotations

import ast
import os
import shutil
import sys
import tempfile
from pathlib import Path

GECEN, KALAN = 0, 0

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))


def baslik(t: str) -> None:
    print("\n" + "-" * 70)
    print("  " + t)
    print("-" * 70)


PROJE = Path(sys.argv[1]).resolve()
GECICI = Path(tempfile.mkdtemp(prefix="gbm_capraz_test_"))
os.environ["GBM_ROOT"] = str(GECICI)
os.environ["GBM_ONBELLEK"] = "0"
sys.path.insert(0, str(PROJE / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import config  # noqa: E402
import hedefler as HD  # noqa: E402
import capraz_hedef as CH  # noqa: E402

config.kok_sec(GECICI)

SRC = PROJE / "src"
K_A3 = (SRC / "03_dl_screening.py").read_text(encoding="utf-8")
K_A4 = (SRC / "04_docking.py").read_text(encoding="utf-8")
K_A6 = (SRC / "06_consensus_ranking.py").read_text(encoding="utf-8")
K_A7 = (SRC / "07_yayinla.py").read_text(encoding="utf-8")
K_CH = (SRC / "capraz_hedef.py").read_text(encoding="utf-8")

# `06_consensus_ranking` sayiyla basliyor, import edilemiyor. Modulu
# dosyadan calistirip referans_esigi_uygula'yi aliyoruz.
_ns: dict = {}
_govde = ast.parse(K_A6)
_istenen = {"referans_esigi_uygula"}
_parca = [d for d in _govde.body
          if (isinstance(d, ast.FunctionDef) and d.name in _istenen)
          or isinstance(d, (ast.Import, ast.ImportFrom))]
exec(compile(ast.Module(body=_parca, type_ignores=[]), "<a6>", "exec"), _ns)
referans_esigi_uygula = _ns["referans_esigi_uygula"]


def _tablo(hedef: str, satirlar, ref=None, kontrol_adi=None):
    """Bir hedefin tamamlanmis kosumunu diske yaz."""
    d = GECICI / hedef / "results"
    d.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(satirlar)
    df["is_control"] = 0
    if ref is not None:
        df["ref_vina"] = ref
        df["ref_delta"] = df["vina_affinity"] - ref
        df = pd.concat([df, pd.DataFrame([{
            "ligand_id": kontrol_adi or f"{hedef}_control",
            "vina_affinity": ref, "consensus_rank": len(df) + 1,
            "is_control": 1, "ref_vina": ref, "ref_delta": 0.0}])],
            ignore_index=True)
    df.to_csv(d / "consensus_ranking.csv", index=False)
    return df


# ===========================================================================
baslik("1) Referans ilac ON ELEMEYE TAKILMIYOR (yapisal)")
# Asama 3: kontrol aday havuzunun DISINDA, ayri bir parca olarak ekleniyor.
ok("asama 3 kontrolu ayri bir parca olarak ekliyor",
   "parcalar.append" in K_A3 and "ctrl_smiles" in K_A3)
ok("asama 3'te kontrol, siralama/kesme yapilan df'e DAHIL DEGIL",
   "ctrl_smiles" in K_A3 and "head(" not in K_A3.split("ctrl_smiles")[-1][:600],
   "kontrolden sonra kesme yok")
# Asama 4: secim YAPILDIKTAN sonra concat.
_a4 = K_A4
ok("asama 4 kontrolu SECIMDEN SONRA ekliyor",
   "pd.concat([sel, ctrl]" in _a4.replace(" ", "").replace(
       "pd.concat([sel,ctrl]", "pd.concat([sel, ctrl]"),
   "pd.concat([sel, ctrl])")
_i_sec = _a4.find("sel =")
_i_ctrl = _a4.find("lig_df = pd.concat")
ok("secim (sel) kontrol birlesiminden ONCE geliyor",
   0 <= _i_sec < _i_ctrl, f"sel@{_i_sec} < concat@{_i_ctrl}")
K_A2 = (SRC / "02_bbb_admet.py").read_text(encoding="utf-8")
ok("kontrol satiri is_control ile isaretleniyor (asama 2)",
   'df["is_control"] = 0' in K_A2 and '"is_control": 1' in K_A2)
ok("asama 6 kontrolu aday havuzundan AYIRIYOR",
   'df[df["is_control"] == 0]' in K_A6)

# ===========================================================================
baslik("2) referans_esigi_uygula -- yon, isaret ve kontrol satiri")
df = pd.DataFrame({
    "ligand_id": ["A", "B", "C", "REF"],
    "vina_affinity": [-9.5, -8.0, -7.0, -8.5],
    "is_control": [0, 0, 0, 1],
})
out, oz = referans_esigi_uygula(df, "REF")
ok("referans bulundu", oz["var"] is True, str(oz.get("sebep")))
ok("esik dogru", float(oz["ref_vina"]) == -8.5)
ok("ref_delta = aday - referans",
   list(np.round(out["ref_delta"], 3)) == [-1.0, 0.5, 1.5, 0.0])
ok("NEGATIF delta = referanstan IYI (A)",
   out.loc[0, "ref_delta"] < 0 and out.loc[0, "ref_ustunde"] == 1)
ok("POZITIF delta = referanstan kotu (B, C)",
   out.loc[1, "ref_ustunde"] == 0 and out.loc[2, "ref_ustunde"] == 0)
ok("KONTROL SATIRI kendisiyle kiyaslanmiyor (NaN)",
   pd.isna(out.loc[3, "ref_ustunde"]), str(out.loc[3, "ref_ustunde"]))
ok("ustunde sayisi kontrolu SAYMIYOR", int(oz["n_ustunde"]) == 1,
   f"n_ustunde={oz['n_ustunde']}")
ok("aday sayisi kontrolu SAYMIYOR", int(oz["n_aday"]) == 3)
ok("en iyi fark en NEGATIF olan", float(oz["en_iyi_delta"]) == -1.0)

# Referans YOKSA
out2, oz2 = referans_esigi_uygula(df.drop(index=3), "REF")
ok("kontrol satiri yoksa var=False", oz2["var"] is False)
ok("sebebi yaziliyor", bool(oz2.get("sebep")), str(oz2.get("sebep")))
ok("eski ref_* kolonlari birakilmiyor",
   not any(k.startswith("ref_") for k in out2.columns),
   str([k for k in out2.columns if k.startswith("ref_")]))

# Afinite NaN
df3 = df.copy()
df3.loc[3, "vina_affinity"] = np.nan
_, oz3 = referans_esigi_uygula(df3, "REF")
ok("kontrolun afinitesi NaN ise esik URETILMIYOR", oz3["var"] is False)

# Tek aday
df4 = pd.DataFrame({"ligand_id": ["A", "REF"], "vina_affinity": [-9.0, -8.0],
                    "is_control": [0, 1]})
out4, oz4 = referans_esigi_uygula(df4, "REF")
ok("N=1 adayda da calisiyor (kucuk girdi)",
   oz4["var"] and int(oz4["n_aday"]) == 1 and int(oz4["n_ustunde"]) == 1)

# ===========================================================================
baslik("3) Katalog: c-MET ve referans ilaclar")
ok("c-MET katalogda", "met" in HD.KATALOG)
_met = HD.KATALOG["met"]
ok("c-MET PDB kimligi var", bool(_met.pdb_id), _met.pdb_id)
ok("c-MET referans ligandi var", bool(_met.kontrol_smiles))
ok("c-MET referansinin ChEMBL kimligi var", bool(_met.kontrol_chembl),
   str(_met.kontrol_chembl))
_met.dogrula()
ok("c-MET tanimi dogrulamadan geciyor", True)
_refli = [h for h in HD.KATALOG.values() if h.kontrol_chembl]
ok("klinik referansi olan hedef sayisi >= 8", len(_refli) >= 8,
   f"{len(_refli)} hedef")
ok("ChEMBL kimlikleri bicime uyuyor",
   all(h.kontrol_chembl.startswith("CHEMBL") for h in _refli))
ok("ChEMBL kimligi olan her hedefin SMILES'i da var",
   all(h.kontrol_smiles for h in _refli))
_ad_bozuk = [h.anahtar for h in _refli if not h.kontrol_adi]
ok("referansli her hedefin kontrol adi var", not _ad_bozuk, str(_ad_bozuk))

# kontrol_chembl TEK BASINA verilemez: kaynagi gosterilemeyen esik, esik degil.
import dataclasses  # noqa: E402
try:
    _bozuk = dataclasses.replace(_met, kontrol_smiles=None)
    _bozuk.dogrula()
    ok("SMILES'siz ChEMBL kimligi REDDEDILIYOR", False, "kabul edildi")
except Exception as exc:  # noqa: BLE001
    ok("SMILES'siz ChEMBL kimligi REDDEDILIYOR", True, type(exc).__name__)

# config sarmalayicilari
config.hedef_sec("met")
ok("config.kontrol_chembl() calisiyor",
   config.kontrol_chembl() == _met.kontrol_chembl)
ok("config.kontrol_kaynagi() klinik diyor",
   config.kontrol_kaynagi() == "klinik", config.kontrol_kaynagi())
ok("kaynak metni Turkce", "klinik" in config.kontrol_kaynak_metni())
config.hedef_sec("cdk2")
ok("referansi OLMAYAN hedefte kaynak 'kokristal'",
   config.kontrol_kaynagi() in ("kokristal", "tanimli"),
   config.kontrol_kaynagi())

# ===========================================================================
baslik("4) Capraz hedef: kosum bulma")
config.hedef_sec("egfr")
ok("hic kosum yokken bos liste", CH.kosulan_hedefler() == [])
_tablo("egfr", [{"ligand_id": "L1", "vina_affinity": -9.5, "consensus_rank": 1},
                {"ligand_id": "L2", "vina_affinity": -9.0, "consensus_rank": 2},
                {"ligand_id": "L3", "vina_affinity": -7.0, "consensus_rank": 3}],
       ref=-8.5)
_tablo("vegfr2", [{"ligand_id": "L2", "vina_affinity": -10.2, "consensus_rank": 1},
                  {"ligand_id": "L1", "vina_affinity": -9.1, "consensus_rank": 2},
                  {"ligand_id": "L9", "vina_affinity": -8.0, "consensus_rank": 3}],
       ref=-9.3)
_tablo("met", [{"ligand_id": "L1", "vina_affinity": -11.0, "consensus_rank": 1},
               {"ligand_id": "L9", "vina_affinity": -8.5, "consensus_rank": 2}],
       ref=-10.0)
_bulunan = CH.kosulan_hedefler()
ok("uc kosum bulundu", len(_bulunan) == 3, str([k["anahtar"] for k in _bulunan]))
ok("hepsi katalogda isaretli", all(k["katalogda"] for k in _bulunan))

_ana = CH.hedef_tablosu("egfr")
ok("KONTROL SATIRI aday tablosundan ayiklandi", len(_ana) == 3,
   f"{len(_ana)} satir")
ok("kontrol gercekten yok", "egfr_control" not in list(_ana["ligand_id"]))
try:
    CH.hedef_tablosu("abl1")
    ok("kosulmamis hedef hata veriyor", False)
except FileNotFoundError as exc:
    ok("kosulmamis hedef hata veriyor", "run_all" in str(exc),
       "cozum yolu da yaziyor")

# ===========================================================================
baslik("5) Polifarmakoloji kesisimi")
kes, koz = CH.kesisim(["egfr", "vegfr2", "met"], top=3)
ok("uc hedefte de olan aday bulundu",
   int(kes[kes.ligand_id == "L1"]["n_hedef"].iloc[0]) == 3)
ok("iki hedefte olan da listede",
   int(kes[kes.ligand_id == "L2"]["n_hedef"].iloc[0]) == 2)
ok("kontroller ortak aday sayilmadi",
   not any(str(x).endswith("_control") for x in kes["ligand_id"]),
   str(list(kes["ligand_id"])))
ok("en cok hedefli ustte", kes.iloc[0]["ligand_id"] == "L1")
# L1: egfr -1.0, vegfr2 +0.2 (axitinib'in ALTINDA), met -1.0
ok("hepsinde referans ustu YANLIS olabiliyor (L1 vegfr2'de altinda)",
   not bool(kes[kes.ligand_id == "L1"]["hepsinde_referans_ustu"].iloc[0]))
ok("hepsinde referans ustu DOGRU olabiliyor (L2)",
   bool(kes[kes.ligand_id == "L2"]["hepsinde_referans_ustu"].iloc[0]))
ok("olcut 'referans' secildi",
   all(b["olcut"] == "referans" for b in koz["hedef_bilgi"].values()),
   str({h: b["olcut"] for h, b in koz["hedef_bilgi"].items()}))

kes3, _ = CH.kesisim(["egfr", "vegfr2", "met"], top=3, en_az=3)
ok("en_az=3 suzuyor", list(kes3["ligand_id"]) == ["L1"])
try:
    CH.kesisim(["egfr"], top=3)
    ok("tek hedefle kesisim REDDEDILIYOR", False)
except ValueError:
    ok("tek hedefle kesisim REDDEDILIYOR", True)

# Olcut tercihi: ref_delta yoksa consensus_rank'e DUSMELI
_tablo("braf", [{"ligand_id": "L1", "vina_affinity": -9.9, "consensus_rank": 1},
                {"ligand_id": "L7", "vina_affinity": -8.0, "consensus_rank": 2}])
_, koz2 = CH.kesisim(["egfr", "braf"], top=3)
ok("referans yoksa olcut 'sira'ya dusuyor",
   koz2["hedef_bilgi"]["braf"]["olcut"] == "sira",
   koz2["hedef_bilgi"]["braf"]["olcut"])
ok("ve bu ozette ACIKCA yaziyor", "olcut" in str(koz2["hedef_bilgi"]))

# ===========================================================================
baslik("6) Yan hedef (off-target) isaretlemesi")
# AChE: L1 donepezil esigini geciyor, L3 gecmiyor. MAO-B: referansi YOK.
_tablo("ache", [{"ligand_id": "L1", "vina_affinity": -11.4, "consensus_rank": 1},
                {"ligand_id": "L3", "vina_affinity": -8.0, "consensus_rank": 2}],
       ref=-10.6)
_tablo("maob", [{"ligand_id": "L1", "vina_affinity": -9.9, "consensus_rank": 1}])
isaretli, yoz = CH.yan_hedef_isaretle(_ana, ["ache", "maob"])
ok("HICBIR SATIR SILINMEDI", len(isaretli) == len(_ana),
   f"{len(_ana)} -> {len(isaretli)}")
ok("bakilan yan hedef ache", yoz["bakilan"] == ["ache"], str(yoz["bakilan"]))
ok("referansi olmayan yan hedef ATLANDI", "maob" in yoz["atlanan"])
ok("atlama SEBEBI yaziyor", "referans esigi yok" in yoz["atlanan"]["maob"],
   yoz["atlanan"]["maob"][:46])
ok("esigi gecen aday isaretlendi",
   int(isaretli[isaretli.ligand_id == "L1"]["yan_hedef_uyari"].iloc[0]) == 1)
ok("gecmeyen aday isaretlenmedi",
   int(isaretli[isaretli.ligand_id == "L3"]["yan_hedef_uyari"].iloc[0]) == 0)
ok("hangi hedef ve FARK yaziyor",
   isaretli[isaretli.ligand_id == "L1"]["yan_hedef_liste"].iloc[0]
   == "ache:-0.80",
   str(isaretli[isaretli.ligand_id == "L1"]["yan_hedef_liste"].iloc[0]))
ok("ozet sayisi dogru", int(yoz["n_isaretli"]) == 1)
ok("bakilan yan hedef sayisi kolonu var",
   int(isaretli["yan_hedef_bakilan"].iloc[0]) == 1)

# -------------------------------------------------------------------------
# KUSUR 31 — "OLCULMEDI" ile "OLCULDU VE TEMIZ" AYRI OLMAK ZORUNDA
# -------------------------------------------------------------------------
# Eski kod, yan hedefin tablosunda BULUNMAYAN ligandi sessizce atliyor ve
# ligand 0 uyariyla (yani TEMIZ gibi) tabloya giriyordu. Gercek kosumda
# olculdu: EGFR'nin 7 adayindan 0'i AChE/MAO-B'de olculmustu, buna ragmen
# site "tarama kostu ve sonucu temiz cikti" diyordu.
#
# Duzenekteki ache tablosunda L1 ve L3 var, L2 YOK. Yani:
#   L1 -> olculdu, esigi gecti   -> olculdu_uyari
#   L3 -> olculdu, esigi gecmedi -> olculdu_temiz
#   L2 -> HIC olculmedi          -> olculmedi      (eskiden "temiz" idi)
_d = isaretli.set_index(isaretli["ligand_id"].astype(str))["yan_hedef_durum"]
ok("olculup esigi gecen aday 'olculdu_uyari'", _d.loc["L1"] == "olculdu_uyari",
   str(_d.loc["L1"]))
ok("olculup temiz cikan aday 'olculdu_temiz'", _d.loc["L3"] == "olculdu_temiz",
   str(_d.loc["L3"]))
ok("YAN HEDEFTE HIC BULUNMAYAN aday 'olculmedi'", _d.loc["L2"] == "olculmedi",
   f"{_d.loc['L2']} -- kusur 31: eskiden sessizce 'temiz' sayiliyordu")
_o = isaretli.set_index(isaretli["ligand_id"].astype(str))["yan_hedef_olculen"]
ok("olculen yan hedef sayisi molekul basina", int(_o.loc["L1"]) == 1
   and int(_o.loc["L2"]) == 0, f"L1={_o.loc['L1']} L2={_o.loc['L2']}")
ok("olculmeyen yan hedefin ADI yaziyor",
   isaretli.set_index(isaretli["ligand_id"].astype(str))
   ["yan_hedef_olculmeyen"].loc["L2"] == "ache",
   "hangi hedefte olculmedigi gorunmeli")
ok("ozette HIC olculmeyen aday sayisi var", int(yoz["n_hic_olculmeyen"]) == 1,
   str(yoz.get("n_hic_olculmeyen")))
ok("ozette yan hedef basina kapsam var",
   yoz["olcum_kapsami"] == {"ache": 2}, str(yoz.get("olcum_kapsami")))
ok("uyari sayisi ile kapsam KARISTIRILMIYOR",
   int(yoz["n_isaretli"]) == 1 and int(yoz["n_hic_olculmeyen"]) == 1,
   "ikisi ayri sayi: biri 'isaret var mi', digeri 'bakildi mi'")

# Hicbir adayin olculmedigi hal: tek basina en tehlikeli durum, cunku
# tablo tertemiz gorunur ama hicbir sey olculmemistir.
_tablo("cdk2", [{"ligand_id": "YOK1", "vina_affinity": -9.0,
                  "consensus_rank": 1}], ref=-10.0)
_hic, _hicoz = CH.yan_hedef_isaretle(_ana, ["cdk2"])
ok("hicbiri olculmediyse HEPSI 'olculmedi'",
   set(_hic["yan_hedef_durum"]) == {"olculmedi"},
   str(set(_hic["yan_hedef_durum"])))
ok("ve ozet bunu sayiyla soyluyor",
   int(_hicoz["n_hic_olculmeyen"]) == len(_ana) and int(_hicoz["n_isaretli"]) == 0,
   f"{_hicoz['n_hic_olculmeyen']} / {len(_ana)}")

# Esik gevsetilince daha cok aday isaretlenir
_, yoz2 = CH.yan_hedef_isaretle(_ana, ["ache"], esik=3.0)
ok("esik gevseyince daha cok aday isaretleniyor",
   int(yoz2["n_isaretli"]) >= int(yoz["n_isaretli"]),
   f"{yoz['n_isaretli']} -> {yoz2['n_isaretli']}")

# Hic yan hedef kosmamissa
_, yoz3 = CH.yan_hedef_isaretle(_ana, ["parp1"])
ok("kosulmamis yan hedef ATLANIYOR, cokmuyor", "parp1" in yoz3["atlanan"])
ok("ve isaret uretilmiyor", int(yoz3["n_isaretli"]) == 0)

# Ana hedef kendi yan hedefi olamaz
config.hedef_sec("ache")
ok("ana hedef kendi yan hedef listesinden cikariliyor",
   "ache" not in config.yan_hedefler(), str(config.yan_hedefler()))
config.hedef_sec("egfr")
ok("baska hedefte ache yan hedef olarak duruyor",
   "ache" in config.yan_hedefler(), str(config.yan_hedefler()))

# ===========================================================================
baslik("7) Asama 6 ve 7 baglantilari (yapisal)")
ok("asama 6 referans esigini uyguluyor", "referans_esigi_uygula(" in K_A6)
ok("asama 6 yan hedef isaretliyor", "yan_hedef_isaretle(" in K_A6)
ok("CSV, referans ve yan hedef kolonlari EKLENDIKTEN SONRA yaziliyor",
   K_A6.find("yan_hedef_isaretle(") < K_A6.find("df.to_csv(full_path"),
   "ilk yazdigimda tersti ve kolonlar dosyaya hic girmedi")
ok("rapor kolonlarinda ref_delta var", '"ref_delta"' in K_A6)
ok("rapor kolonlarinda yan_hedef_uyari var", '"yan_hedef_uyari"' in K_A6)
ok("yan hedef cokerse asama DUSMUYOR",
   "yan_ozet = {\"atlandi\": True" in K_A6)
ok("asama 7 ref_delta kolonunu gosteriyor", '("ref_delta"' in K_A7)
ok("asama 7 yan hedef kolonunu gosteriyor", '("yan_hedef_liste"' in K_A7)
ok("asama 7'de referans suzgeci var", 'id="refsuz"' in K_A7)
ok("asama 7'de yan hedef suzgeci var", 'id="offsuz"' in K_A7)
ok("suzgec YALNIZCA verisi varsa ciziliyor",
   "def suzgec_blogu" in K_A7 and "any(" in K_A7.split("def suzgec_blogu")[1][:900],
   "calismayan onay kutusu, olmayan suzgecten kotudur")
ok("suzgec ve satir isareti AYNI anahtara bakiyor",
   "r.yan_hedef_liste" in K_A7 and "s.yan_hedef_liste" in K_A7,
   "ilk yazdigimda biri sayiya, digeri listeye bakiyordu")
ok("JS suzgeci ref_delta < 0 kullaniyor", "r.ref_delta < 0" in K_A7)

# ===========================================================================
baslik("7b) BAKILDI-ama-temiz ile BAKILMADI ayri yaziliyor mu")
# OLCULEN KUSUR (16 Aralik 2026, gercek bes hedefli kosumdan sonra):
# sifir isaretli adayda site "Adaylarin 0 / 21 tanesi ... tabloda uyari
# isaretiyle isaretlendi" diyordu. Sayfada hicbir isaret yok; okuyan
# "isaret kayip mi?" diye dusunuyor. Daha onemlisi: BAKILDI-ve-temiz ile
# BAKILMADI ikisi de bos tablo gosteriyor ama bilimsel degerleri
# bambaska. Ikisi ayri cumle olmak ZORUNDA.
ok("sifir durumu ayri yaziliyor", "uyarı işareti alan aday yok" in K_A7
   or "hiçbiri bu yan hedeflerde" in K_A7)
ok("sifir durumu 'bakilmadi sanilmasin' diyor",
   "bakılmadığı anlamına GELMEZ" in K_A7)
ok("isaretli durum hala uyari isaretini aciklıyor",
   "⚠ ile işaretlendi" in K_A7)
ok("iki yol da ATLANDI'dan ayri", '"atlandi"' in K_A7)

# KUSUR 31 (18 Aralik 2026) — yukaridaki "bakilmadigi anlamina GELMEZ"
# cumlesi KOSULSUZ yaziliyordu. Gercek kosumda olculdu: EGFR'de adaylarin
# 0/7'si yan hedefte olculmustu, yani cumle tam TERSINI soyluyordu. Artik
# o cumle YALNIZCA gercekten olculen aday varsa yazilabilir.
_sifir_dal = K_A7.split("if _n_olculen == 0:")
ok("asama 7, gercekten olculen aday sayisini hesapliyor",
   "_n_olculen = _n_aday - _n_hic" in K_A7)
ok("hic olculmeyen hal icin AYRI dal var", len(_sifir_dal) == 2)
ok("o dalda 'temiz' DEGIL 'BAKILMADI' yaziyor",
   "'temiz çıktı' DEĞİL" in _sifir_dal[1][:700]
   and "BAKILMADI" in _sifir_dal[1][:700])
ok("'bakilmadigi anlamina GELMEZ' cumlesi o dalda YOK",
   "bakılmadığı anlamına GELMEZ" not in _sifir_dal[1][:700],
   "kusur 31: tam bu cumle olculmemis adaylar icin yaziliyordu")
ok("kapsam cumlesi her kosumda yaziliyor",
   "KAPSAM — Bu koşumda her yan hedefte ölçülen aday sayısı" in K_A7,
   "A71: cumle yeniden yazildi -- dogrudan yolda her aday OLCULUYOR, "
   "yani 'her adayi olcmez' demek artik yanlis olurdu")
ok("kapsam cumlesi yan hedef BASINA sayi veriyor",
   "_kapsam.items()" in K_A7)
ok("asama 7 molekul basina durum kolonunu gosteriyor",
   '("yan_hedef_durum"' in K_A7)
ok("durum degeri sayfada TURKCE yaziliyor", "YAN_DURUM_METNI" in K_A7)
ok("asama 6 durum kolonunu CSV'ye yaziyor", '"yan_hedef_durum"' in K_A6)
ok("asama 6 HIC olculmeyen adayi ekrana basiyor",
   "HIC olculmeyen" in K_A6)

# ===========================================================================
baslik("8) Dürüst sinirlar yazili mi")
ok("capraz modulu reseptorler arasi kiyas sinirini yaziyor",
   "FARKLI RESEPTÖRLER ARASINDA" in K_CH)
ok("asama 6 'iyi baglanir' != 'iyi ilac' uyarisini basiyor",
   "referanstan iyi ILAC" in K_A6)
ok("asama 7 sitede ayni siniri yaziyor",
   "referanstan iyi İLAÇ" in K_A7)
ok("yan hedef uyarisinin HUKUM olmadigi yaziliyor",
   "bir hukum degil" in K_A6 or "bir hüküm değil" in K_A7)
ok("hicbir satirin silinmedigi yaziliyor",
   "silinmedi" in K_A7 and ("SİLİNMEZ" in K_CH or "SILINMEZ" in K_CH))

# ===========================================================================
baslik("9) A71: SAYFA, YAPILMAYAN OLCUMU YAPILMIS GIBI GOSTERMIYOR")
# OLCULDU (25 Aralik 2026): tek hedefli bir agacta (Colab iscisinin kurdugu
# agacin aynisi) yan hedef secili asama 6 kostu. ache ve maob "kosum yok"
# diye atlandi, 21 adayin 21'i "hic olculmedi" cikti. Sayfa ise "her ek
# hedef taramayi yaklasik yarim saat uzatir" diyordu: kullanici sure
# odeyecegini ve sonuc alacagini saniyordu. Kusur 31/35 ailesi.
import json as _json  # noqa: E402

_HTML = (PROJE / "docs" / "hesapla.html").read_text(encoding="utf-8")
_JS = (PROJE / "docs" / "hesapla.js").read_text(encoding="utf-8")
_KAT = _json.loads((PROJE / "docs" / "hesapla-hedefler.json")
                   .read_text(encoding="utf-8"))

# A71 / A21(a) — 25 Aralik 2026: BURADAKI BEKLENTILER DEGISTI, cunku
# gercek degisti. Adaylar artik yan hedeflere DOGRUDAN yerlestiriliyor
# (`src/yan_hedef_kosumu.py`), yani "yerlestirme YAPMAZ" cumlesi artik
# yanlis olurdu. Denetimlerin NIYETI degismedi: notlar (1) yolun ne
# yaptigini dogru anlatmali, (2) olcum yapilmayan yolu da anlatmali,
# (3) olcumun tarihini ve sayisini vermeli, (4) uydurma esik
# kullanilmadigini soylemeli.
ok("durust notlar capraz_hedef'te (tek kaynak)",
   len(CH.yan_hedef_durust_notlar(dogrudan=True)) == 4
   and len(CH.yan_hedef_durust_notlar(dogrudan=False)) == 3)
ok("notlar artik 'DOGRUDAN yerlestirir' diyor",
   "DOĞRUDAN yerleştirir" in CH.YAN_HEDEF_NE_YAPAR)
ok("notlar ortami soyluyor (islemci, GPU gerekmez)",
   "işlemci" in CH.YAN_HEDEF_NE_YAPAR
   and "GPU gerekmez" in CH.YAN_HEDEF_NE_YAPAR)
ok("ESKI YOL (olcum olmayan) hala anlatiliyor",
   "ölçüm değildir" in CH.YAN_HEDEF_ESKI_YOL
   and "tesadüfe" in CH.YAN_HEDEF_ESKI_YOL)
ok("notlar 'hicbir sey OLCMEZ' diyor (eski yol kumesinde)",
   "hiçbir şey ÖLÇMEZ" in CH.YAN_HEDEF_COLAB_SINIRI
   and CH.YAN_HEDEF_COLAB_SINIRI in CH.yan_hedef_durust_notlar(dogrudan=False))
ok("notlar olcumun TARIHINI ve SAYISINI veriyor",
   "25 Aralık 2026" in CH.YAN_HEDEF_COLAB_SINIRI
   and "21" in CH.YAN_HEDEF_COLAB_SINIRI)
ok("notlar UYDURMA ESIK kullanilmadigini soyluyor",
   "ÜRETİLMEZ" in CH.YAN_HEDEF_GERCEK_OLCUM
   and "AYNI koşumda" in CH.YAN_HEDEF_GERCEK_OLCUM)
ok("notlar sureyi OLCULMEDI diye soyluyor (uydurma sayi yok)",
   "ölçülmedi" in CH.YAN_HEDEF_SURE and "87,5" in CH.YAN_HEDEF_SURE,
   "olculen tek sayi, kosullariyla birlikte")
ok("kisa not, uzun notlarin BIRI (ikinci kopya degil)",
   CH.yan_hedef_kisa_not() in CH.yan_hedef_durust_notlar())

# Sayfanin KENDI metninde artik o sayi YOK. (Kayittan gelen cumle o sayiyi
# "eskiden boyle yaziyordu" diye anlatiyor; o AYRI ve dogru bir cumle.)
ok("sayfanin HTML'inde 'yarim saat' sozu YOK",
   "yarım saat" not in _HTML,
   "metin artik kayittan geliyor")
ok("sayfanin betiginde de elle yazilmis 'yarim saat' YOK",
   "yarım saat" not in _JS)
# A71: "eskiden burada yarim saat yaziyordu" cumlesi KALKTI. Artik yan
# hedef gercekten sure EKLIYOR, yani o tarihsel not kullaniciya bir sey
# anlatmiyor; yerine OLCULEN sayi ve kosullari duruyor. Yukaridaki
# "sayfada 'yarim saat' YOK" kurali DURUYOR: o sayi hicbir yerde vaat
# edilmemeli.
ok("'yarim saat' sozu kaynak metinlerin HICBIRINDE yok",
   not any("yarım saat" in n
           for n in CH.yan_hedef_durust_notlar(dogrudan=True)
           + CH.yan_hedef_durust_notlar(dogrudan=False)))

ok("notlar sayfa kaydina (JSON) giriyor",
   _KAT.get("yan_hedef_notlari") == CH.yan_hedef_durust_notlar())
ok("kisa not da JSON'da", _KAT.get("yan_hedef_kisa") == CH.yan_hedef_kisa_not())
ok("sayfada kutu var ve UYARI sinifli",
   'class="kart uyari" id="yan-gercek"' in _HTML)
ok("kutuyu betik dolduruyor (kayit yoksa GIZLI)",
   "function yan_gercegi_kur" in _JS
   and 'kutu.classList.add("gizli")' in _JS)
ok("kutu HTML olarak basilmiyor (metin dugumu)",
   "li.textContent = String(n)" in _JS)
ok("'Ne olacak?' kutusu kisa notu kullaniyor",
   "son_katalog.yan_hedef_kisa" in _JS)

# Isci: ACIKCA yan hedef secen kullanici da uyariyi gormeli. Bu dalda
# eskiden HICBIR uyari yoktu.
_KISCI = (SRC / "is_isci.py").read_text(encoding="utf-8")
ok("isci, secim yapan kullaniciya da uyariyi yaziyor",
   "SECTIGIN YAN HEDEFLER" in _KISCI
   and "_CH.yan_hedef_durust_notlar(dogrudan=True)" in _KISCI,
   "A71: artik DOGRUDAN yol kumesini yaziyor")
# A71 / A21(a): isci yan hedef secilince gercekten yerlestirme kosturuyor.
ok("isci yan hedefe DOGRUDAN yerlestirme kosturuyor",
   "yan_hedef_kosumu.py" in _KISCI)
ok("yerlestirme asama 4'ten SONRA, asama 6'dan ONCE",
   "if no == 4 and yan and not _ek and _yan_ayni:" in _KISCI,
   "A71: 'ayni kosumda' secildiyse; 'ayri' secildiyse kosmuyor")
ok("dusunce kosum durmuyor ama SESSIZ de kalmiyor",
   "Yan hedeflere dogrudan yerlestirme KOSAMADI" in _KISCI
   and "zorunlu=False" in _KISCI)
ok("isci uyariyi yazamazsa SESSIZ kalmiyor",
   "Yan hedef taramasinin sinirlari yazilamadi" in _KISCI)

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
shutil.rmtree(GECICI, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
