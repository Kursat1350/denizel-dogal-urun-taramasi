#!/usr/bin/env python3
"""LIGAND DEFTERI — 'hicbir ligand sessizce dusmez' degismezinin testi.

Bu suite uc GERCEK kusuru sabitler:

1) BAYAT ESER. 01_data_prep.py, standartlastirilamayan kayitlar dosyasini
   ESKIDEN yalnizca `if n_fail:` oldugunda yaziyordu. Hic basarisiz kaydi
   olmayan bir kosum dosyayi yazmiyor, ONCEKI kosumun dosyasini diskte
   birakiyordu: olculen hali, 200 bilesiklik kosumdan sonra dosyada
   4206'lik kosumun 62 kaydi duruyordu (ortusme sifir).

2) SDF ETIKET AYRISTIRMA. Defterin ilk surumu etiket satirini duz esitlikle
   ariyordu. RDKit'in yazdigi gercek bicim ">  <cmnpd_id>  (1) " oldugu icin
   189 molekulun 188'i gorunmez oldu ve defter 185 molekulu yanlislikla
   "3B konformeri yok" saydi. Oranlar bu yuzden 8.2 kat yanlis cikmisti.

3) DEGISMEZ. Girdideki her ligand defterde tam olarak bir satir almali.
   Kullanici 20 ligand verip 7 sonuc gordugunde kalan 13'un ne oldugunu
   OGRENEBILMELI; bu, kodun degil verinin garantisi olmali.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

SRC = Path(sys.argv[1]).resolve()
GECICI = GD.dogrula(sys.argv[2], cagiran="test_defter.py")
GECEN, KALAN = 0, 0


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))


# --- Ortami kur: config'i GECICI kok uzerine oturt -----------------------
GECICI.mkdir(parents=True, exist_ok=True)
os.environ["GBM_ROOT"] = str(GECICI)
sys.path.insert(0, str(SRC))
import config  # noqa: E402
import ligand_defteri as LD  # noqa: E402

config.hedef_sec("egfr")
for d in (config.INTERIM_DIR, config.RESULTS_DIR, config.LOG_DIR):
    d.mkdir(parents=True, exist_ok=True)


# ========================================================================
# 1) SDF etiket ayristirma — GERCEK RDKit bicimi
# ========================================================================
print("\n--- SDF etiket ayristirma (kusur 2) ---")

sdf_yol = config.INTERIM_DIR / "etiket_denemesi.sdf"
sdf_yol.write_text(
    "CMNPD804\n     RDKit          3D\n\n"
    "  0  0  0  0  0  0  0  0  0  0999 V2000\n"
    "M  END\n"
    ">  <cmnpd_id>  (1) \n"
    "CMNPD804\n\n"
    "$$$$\n"
    "CMNPD999\n     RDKit          3D\n\n"
    "  0  0  0  0  0  0  0  0  0  0999 V2000\n"
    "M  END\n"
    ">  <cmnpd_id>  (2) \n"
    "CMNPD999\n\n"
    "$$$$\n", encoding="utf-8")
bulunan = LD._sdf_kimlikleri(sdf_yol)
ok("RDKit'in '>  <cmnpd_id>  (1) ' bicimi okunuyor",
   bulunan == {"CMNPD804", "CMNPD999"}, f"bulunan={sorted(bulunan)}")

# Etiketi olmayan SDF: baslik satirina dusmeli
sdf2 = config.INTERIM_DIR / "etiketsiz.sdf"
sdf2.write_text("LIGAND_A\n     RDKit          3D\n\nM  END\n$$$$\n",
                encoding="utf-8")
ok("etiket yoksa SDF baslik satiri kullaniliyor",
   LD._sdf_kimlikleri(sdf2) == {"LIGAND_A"})

ok("olmayan SDF bos kume dondurur",
   LD._sdf_kimlikleri(config.INTERIM_DIR / "yok.sdf") == set())


# ========================================================================
# 2) Bayat eser koruması
# ========================================================================
print("\n--- Bayat eser korumasi (kusur 1) ---")

(config.LOG_DIR / "01_data_prep_summary.json").write_text(json.dumps({
    "cmnpd": {"funnel": [{"step": "okunan kayit", "n": 3},
                         {"step": "SMILES dolu", "n": 3},
                         {"step": "standartlastirma gecti", "n": 3}]}
}), encoding="utf-8")

# Kosum 0 basarisiz bildirdi ama dosyada 2 kayit var -> BAYAT
(config.INTERIM_DIR / "cmnpd_standartlastirilamayan.csv").write_text(
    "source_id,source_name,raw_smiles\nESKI1,eski,CC\nESKI2,eski,CCC\n",
    encoding="utf-8")
uyari = LD._bayat_mi()
ok("tutarsiz basarisiz dosyasi BAYAT olarak isaretlenir",
   uyari is not None and "ait degil" in uyari, (uyari or "")[:60])

# Tutarli hale getir -> bayat olmamali
(config.INTERIM_DIR / "cmnpd_standartlastirilamayan.csv").write_text(
    "source_id,source_name,raw_smiles\n", encoding="utf-8")
ok("tutarli (bos) basarisiz dosyasi bayat sayilmaz", LD._bayat_mi() is None)

# Kaynak duzeyinde: yazim artik `if n_fail:` korumasi ALTINDA olmamali
kaynak = (SRC / "01_data_prep.py").read_text(encoding="utf-8")
i = kaynak.index('cmnpd_standartlastirilamayan.csv')
onceki = kaynak[max(0, i - 400):i]
ok("01_data_prep.py bu dosyayi her kosumda yaziyor",
   "if n_fail:" not in onceki.split("atilan =")[-1],
   "yazim kosulsuz")


# ========================================================================
# 3) DEGISMEZ: girdi == defter satiri, ve durum onceligi
# ========================================================================
print("\n--- Degismez ve durum onceligi (kusur 3) ---")

# 6 ligandli yapay bir kosum kur:
#   L1 nihai raporda            -> tamam
#   L2 yerlestirildi, rapor yok -> yerlestirildi_raporda_yok
#   L3 vina zaman asimi         -> yerlestirme_zaman_asimi
#   L4 kapidan gecmedi          -> elemeden_gecmedi
#   L5 3B uretilemedi           -> 3b_konformer_uretilemedi
#   L6 secilmedi                -> ml_siralamasinda_secilmedi
def yaz(ad: str, basliklar: str, satirlar: list[str], dizin=None) -> None:
    (dizin or config.INTERIM_DIR).joinpath(ad).write_text(
        basliklar + "\n" + "\n".join(satirlar) + ("\n" if satirlar else ""),
        encoding="utf-8")


hepsi = [f"L{i}" for i in range(1, 7)]
yaz("cmnpd_standardized.csv", "cmnpd_id,source_name,smiles",
    [f"{x},ad_{x},CC" for x in hepsi])
yaz("bbb_filtered_cmnpd.csv", "cmnpd_id,source_name,smiles",
    [f"{x},ad_{x},CC" for x in hepsi if x != "L4"])          # L4 elendi
(config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").write_text(
    "".join(f"{x}\n     RDKit          3D\n\nM  END\n"
            f">  <cmnpd_id>  (1) \n{x}\n\n$$$$\n"
            for x in hepsi if x not in ("L4", "L5")), encoding="utf-8")
yaz("dl_selected_candidates.csv", "cmnpd_id,source_name,smiles",
    [f"{x},ad_{x},CC" for x in ("L1", "L2", "L3")])          # L6 secilmedi
yaz("docking_results.csv",
    "ligand_id,smiles,vina_affinity,status,error,seconds",
    ["L1,CC,-8.1,ok,,120", "L2,CC,-6.0,ok,,130",
     "L3,CC,,timeout,sure asildi,600"], dizin=config.RESULTS_DIR)
yaz("top10_lead_candidates.csv", "ligand_id,smiles,vina_affinity",
    ["L1,CC,-8.1"], dizin=config.RESULTS_DIR)
(config.LOG_DIR / "04_docking_summary.json").write_text(
    json.dumps({"docking_cost": {"timeout_ids": ["L3"]}}), encoding="utf-8")
(config.LOG_DIR / "02_bbb_admet_summary.json").write_text(
    json.dumps({"embed": {"timeout_ids": []}}), encoding="utf-8")

defter, ozet = LD.defter_olustur()
durum = dict(zip(defter["ligand_id"].astype(str), defter["durum"]))

ok("defter satiri == girdi ligandi", len(defter) == 6, f"{len(defter)} satir")
ok("L1 -> tamam", durum.get("L1") == "tamam", durum.get("L1"))
ok("L2 -> yerlestirildi_raporda_yok",
   durum.get("L2") == "yerlestirildi_raporda_yok", durum.get("L2"))
ok("L3 -> yerlestirme_zaman_asimi",
   durum.get("L3") == "yerlestirme_zaman_asimi", durum.get("L3"))
ok("L4 -> elemeden_gecmedi", durum.get("L4") == "elemeden_gecmedi",
   durum.get("L4"))
ok("L5 -> 3b_konformer_uretilemedi",
   durum.get("L5") == "3b_konformer_uretilemedi", durum.get("L5"))
ok("L6 -> ml_siralamasinda_secilmedi",
   durum.get("L6") == "ml_siralamasinda_secilmedi", durum.get("L6"))

ok("hicbir ligand 'islenmedi' kalmadi",
   "islenmedi" not in set(defter["durum"]),
   f"durumlar={sorted(set(defter['durum']))}")
ok("her durumun Turkce aciklamasi var",
   defter["aciklama"].notna().all() and
   (defter["aciklama"].astype(str).str.len() > 10).all())
ok("her ligand durdugu asamayi bildiriyor",
   (defter["durdugu_asama"].astype(str) != "?").all())
ok("dogrula() saglam defterde sorun bulmuyor",
   LD.dogrula(defter, 6) == [], str(LD.dogrula(defter, 6)))

# Degismez BOZULDUGUNDA yakalanmali
bozuk = defter.iloc[:4].copy()
ok("dogrula() eksik defteri yakalar", LD.dogrula(bozuk, 6) != [])
cift = defter.copy()
cift.loc[len(cift)] = cift.iloc[0]
ok("dogrula() tekrarlanan ligandi yakalar",
   any("birden fazla" in s for s in LD.dogrula(cift, 7)))

# N=1: tek ligandli kosum da defter uretmeli
yaz("cmnpd_standardized.csv", "cmnpd_id,source_name,smiles", ["T1,tek,CC"])
yaz("bbb_filtered_cmnpd.csv", "cmnpd_id,source_name,smiles", ["T1,tek,CC"])
(config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").write_text(
    "T1\n     RDKit          3D\n\nM  END\n>  <cmnpd_id>  (1) \nT1\n\n$$$$\n",
    encoding="utf-8")
yaz("dl_selected_candidates.csv", "cmnpd_id,source_name,smiles", ["T1,tek,CC"])
yaz("docking_results.csv",
    "ligand_id,smiles,vina_affinity,status,error,seconds",
    ["T1,CC,-7.0,ok,,100"], dizin=config.RESULTS_DIR)
yaz("top10_lead_candidates.csv", "ligand_id,smiles,vina_affinity",
    ["T1,CC,-7.0"], dizin=config.RESULTS_DIR)
d1, _ = LD.defter_olustur()
ok("N=1 kosumunda defter 1 satir ve durum 'tamam'",
   len(d1) == 1 and d1.iloc[0]["durum"] == "tamam",
   f"{len(d1)} satir, durum={d1.iloc[0]['durum']}")


# ========================================================================
# 3b) KUSUR 42 — aday secildi ama AŞAMA 4 onun icin hic kosmadi
# ========================================================================
# OLCULEN KUSUR (23 Aralik 2026, GERCEK egfr eserleri uzerinde): aday
# secilmis ama yerlestirme kaydi olmayan 16 ligand, kodun son 'else'
# dalina dusup "islenmedi" oluyordu. "islenmedi" sozlukte YOKTU, yani:
#   - aciklama sutununa "Durum eslenemedi; boru hatti beklenmedik bir
#     yolda sonlandi." yaziliyordu (kullaniciya hicbir sey anlatmiyor),
#   - durdugu asama "?" kaliyordu,
#   - dogrula() "sozlukte olmayan durum" deyip DEGISMEZI BOZUK ilan
#     ediyordu -- oysa degismez SAGLAMDI (200 girdi, 200 satir).
# Yani kullanici, gercek bir tutarsizlik olmadigi halde "bu defter
# guvenilmez" uyarisi goruyordu. Sahte uyari, bir sure sonra gercek
# uyarinin da ciddiye alinmamasina yol acar.
print("\n--- Aday secildi ama yerlestirilmedi (kusur 42) ---")

hepsi2 = [f"K{i}" for i in range(1, 5)]
yaz("cmnpd_standardized.csv", "cmnpd_id,source_name,smiles",
    [f"{x},ad_{x},CC" for x in hepsi2])
yaz("bbb_filtered_cmnpd.csv", "cmnpd_id,source_name,smiles",
    [f"{x},ad_{x},CC" for x in hepsi2])
(config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").write_text(
    "".join(f"{x}\n     RDKit          3D\n\nM  END\n"
            f">  <cmnpd_id>  (1) \n{x}\n\n$$$$\n" for x in hepsi2),
    encoding="utf-8")
# K1 ve K2 aday secildi; yalnizca K1 yerlestirildi. K2 = kusur 42'nin durumu.
yaz("dl_selected_candidates.csv", "cmnpd_id,source_name,smiles",
    [f"{x},ad_{x},CC" for x in ("K1", "K2")])
yaz("docking_results.csv",
    "ligand_id,smiles,vina_affinity,status,error,seconds",
    ["K1,CC,-8.0,ok,,100"], dizin=config.RESULTS_DIR)
yaz("top10_lead_candidates.csv", "ligand_id,smiles,vina_affinity",
    ["K1,CC,-8.0"], dizin=config.RESULTS_DIR)
(config.LOG_DIR / "04_docking_summary.json").write_text(
    json.dumps({"docking_cost": {"timeout_ids": []}}), encoding="utf-8")

d32, o32 = LD.defter_olustur()
dur32 = dict(zip(d32["ligand_id"].astype(str), d32["durum"]))
ok("secilip yerlestirilmeyen ligand artik 'islenmedi' DEGIL",
   dur32.get("K2") == "aday_secildi_yerlestirilmedi", dur32.get("K2"))
ok("secilmeyenler hala ml_siralamasinda_secilmedi",
   dur32.get("K3") == "ml_siralamasinda_secilmedi", dur32.get("K3"))
ok("kusur 42 durumu DEGISMEZI bozmuyor", LD.dogrula(d32, 4) == [],
   str(LD.dogrula(d32, 4)))
_s32 = d32[d32["durum"] == "aday_secildi_yerlestirilmedi"].iloc[0]
ok("yeni durumun gercek bir Turkce aciklamasi var",
   "eslenemedi" not in str(_s32["aciklama"]) and
   len(str(_s32["aciklama"])) > 40, str(_s32["aciklama"])[:50])
ok("yeni durum durdugu asamayi biliyor ('?' degil)",
   str(_s32["durdugu_asama"]) == "AŞAMA 4", str(_s32["durdugu_asama"]))
ok("ligand ATILMADI diye yaziyor (kullanici yeniden kosabilir)",
   "ATILMADI" in str(_s32["aciklama"]))
# Gizlenmesin: degismez saglam olsa bile kosumun eksik kaldigi SOYLENMELI.
ok("ozet, eksik kalan kosumu uyari olarak bildiriyor",
   any("aday_secildi_yerlestirilmedi" in u for u in o32["uyarilar"]),
   "; ".join(o32["uyarilar"])[:80])
# Her iki yeni durum da sozlukte olmali, yoksa dogrula() yine yanlis alarm verir.
for _yd in ("aday_secildi_yerlestirilmedi", "islenmedi"):
    ok(f"'{_yd}' sozlukte tanimli",
       _yd in LD.DURUM_ACIKLAMA and _yd in LD.DURUM_ASAMA)


# ========================================================================
# 4) ASAMA 3 aday secimi 3B konformeri GOZETMELI
# ========================================================================
# OLCULEN KUSUR: secim yalnizca skora bakiyordu ve `bbb_filtered_cmnpd.csv`
# uzerinden yapiliyordu, 3B'leri tutan SDF uzerinden degil. 200 bilesiklik
# kosumda secilen 20 adayin 9'unun 3B'si yoktu: kutuphane genelinde 3B
# eksikligi %5.5 iken ilk 20'de %45, yani 8.2 KAT zenginlesme. Yerlestirme
# kotasi bos kaliyordu (20 istenip 11 yerlestirilebiliyordu).
print("\n--- ASAMA 3: aday secimi 3B gozetimi (kusur 4) ---")

import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("asama3", SRC / "03_dl_screening.py")
_a3 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_a3)
sec = _a3.konformerli_aday_sec


def _cand(skorlar: dict):
    import pandas as _pd
    return _pd.DataFrame([{"cmnpd_id": k, "aktivite_tahmini": v}
                          for k, v in skorlar.items()])


# Hepsinin 3B'si var -> duz skor sirasi
c = _cand({"A": 9.0, "B": 8.0, "C": 7.0, "D": 6.0})
s, atl = sec(c, 2, {"A", "B", "C", "D"})
ok("hepsinin 3B'si varsa en yuksek skorlu ikisi secilir",
   list(s["cmnpd_id"]) == ["A", "B"] and atl == [],
   f"secilen={list(s['cmnpd_id'])}")

# En yuksek ikisinin 3B'si YOK -> kota yerlestirilebilirlerden dolar
s, atl = sec(c, 2, {"C", "D"})
ok("3B'si olmayan yuksek skorlular kotayi bos BIRAKMAZ",
   list(s["cmnpd_id"]) == ["C", "D"],
   f"secilen={list(s['cmnpd_id'])}")
ok("atlanan yuksek skorlular ADIYLA bildirilir",
   [a["cmnpd_id"] for a in atl] == ["A", "B"],
   f"atlanan={[a['cmnpd_id'] for a in atl]}")
ok("atlananlarin skoru da bildirilir",
   atl and atl[0]["aktivite_tahmini"] == 9.0, str(atl[:1]))

# DEGISMEZ: secilenlerin hepsinin 3B'si olmali
uc = {"B", "D"}
s, atl = sec(c, 3, uc)
ok("DEGISMEZ: secilen her adayin 3B konformeri var",
   set(s["cmnpd_id"]).issubset(uc), f"secilen={list(s['cmnpd_id'])}")

# Havuz istenenden kucuk -> cokme yok, eldeki kadari doner
s, atl = sec(c, 10, {"A"})
ok("havuz yetersizse cokmeden eldeki kadari doner",
   list(s["cmnpd_id"]) == ["A"] and len(atl) == 3,
   f"secilen={list(s['cmnpd_id'])}, atlanan={len(atl)}")

# Hic 3B yok -> bos secim, hepsi atlanan olarak bildirilir
s, atl = sec(c, 2, set())
ok("hic 3B yoksa secim bos ve hepsi atlanan diye bildirilir",
   len(s) == 0 and len(atl) == 2, f"secilen={len(s)}, atlanan={len(atl)}")

# OLCULEN SENARYO: 20 istenir, skora gore ilk 20'nin 9'unun 3B'si yok
skor = {f"M{i:03d}": 9.0 - i * 0.01 for i in range(60)}
c2 = _cand(skor)
uc_yok = {f"M{i:03d}" for i in (0, 2, 5, 7, 9, 11, 13, 15, 17)}   # ilk 20'den 9
uc2 = set(skor) - uc_yok
s, atl = sec(c2, 20, uc2)
ok("olculen senaryo: 20 istenir, 20 YERLESTIRILEBILIR aday doner",
   len(s) == 20 and set(s["cmnpd_id"]).issubset(uc2), f"secilen={len(s)}")
ok("olculen senaryo: 9 yuksek skorlu atlanan bildirilir",
   len(atl) == 9, f"atlanan={len(atl)}")
ok("olculen senaryo: secim esigi duser (daha derine inilir)",
   float(s["aktivite_tahmini"].min()) < 9.0 - 19 * 0.01,
   f"esik={float(s['aktivite_tahmini'].min()):.4f}")

# Kaynak duzeyinde: gozetim main() icinde gercekten kullaniliyor mu
_kaynak = (SRC / "03_dl_screening.py").read_text(encoding="utf-8")
ok("main() konformerli_aday_sec cagiriyor",
   "konformerli_aday_sec(" in _kaynak.split("def main")[-1])
ok("3B kimlikleri SDF'ten okunuyor",
   "_sdf_kimlikleri" in _kaynak)
ok("gozetimi kapatan bayrak var (--konformersiz-de-sec)",
   "--konformersiz-de-sec" in _kaynak)

# ========================================================================
# 5) KONTROL KIPI -- kucuk girdide HEPSI yerlestirilmeli
# ========================================================================
# OLCULEN KUSUR: `TOP_N_MIN = 20` yuzunden 50 ligand getiren kullanici
# yalnizca 20 sonuc aliyordu; 30 ligandi "ust dilime girmedi" diye HIC
# yerlestirilmiyordu. Kendi ligandlarini kontrol eden arastirmaci icin
# bu yanlis: orada eleme degil KONTROL isteniyor.
print("\n--- KONTROL kipi: kucuk girdide hepsi (kusur 5) ---")

belirle = _a3.aday_sayisi_belirle

# ASIL GERILEME: 50 ligand, hepsi yerlestirilebilir, sinir 50
n, kip = belirle(50, 50, hepsi_siniri=50, n_min=20, n_max=200)
ok("50 ligandin HEPSI yerlestirilir (eskiden 20 idi)",
   n == 50 and kip == "kontrol", f"n={n}, kip={kip}")

# Kucuk girdi
n, kip = belirle(7, 7, hepsi_siniri=50, n_min=20, n_max=200)
ok("7 ligandin hepsi yerlestirilir, kota 20'ye SISIRILMEZ",
   n == 7 and kip == "kontrol", f"n={n}, kip={kip}")

n, kip = belirle(1, 1, hepsi_siniri=50, n_min=20, n_max=200)
ok("N=1 -> 1 aday, kontrol kipi", n == 1 and kip == "kontrol",
   f"n={n}, kip={kip}")

# Sinirin ustu -> tarama kipi, ust dilim
n, kip = belirle(189, 200, hepsi_siniri=50, top_fraction=0.10,
                 n_min=20, n_max=200)
ok("buyuk havuz -> TARAMA kipi, ust dilim (200'un %10'u = 20)",
   n == 20 and kip == "tarama", f"n={n}, kip={kip}")

n, kip = belirle(5000, 5000, hepsi_siniri=50, top_fraction=0.10,
                 n_min=20, n_max=200)
ok("tarama kipinde n_max tavani uygulanir", n == 200 and kip == "tarama",
   f"n={n}, kip={kip}")

# Sinir degeri davranisi
n1, k1 = belirle(50, 50, hepsi_siniri=50, n_min=20, n_max=200)
n2, k2 = belirle(51, 51, hepsi_siniri=50, top_fraction=0.10,
                 n_min=20, n_max=200)
ok("sinirin tam uzerinde kontrol, bir fazlasinda tarama",
   k1 == "kontrol" and k2 == "tarama", f"{k1} / {k2}")

# Elle verilen sayi kazanir
n, kip = belirle(7, 7, elle=3, hepsi_siniri=50)
ok("--top-n kullanicinin sayisi kazanir", n == 3 and kip == "elle",
   f"n={n}, kip={kip}")
n, kip = belirle(500, 500, elle=5, hepsi_siniri=50)
ok("--top-n tarama kipini de ezer", n == 5 and kip == "elle",
   f"n={n}, kip={kip}")

# Smoke
n, kip = belirle(500, 500, smoke_n=6, hepsi_siniri=50)
ok("smoke kipi kendi sayisini kullanir", n == 6 and kip == "smoke",
   f"n={n}, kip={kip}")

# n_top asla aday sayisini gecmez
n, kip = belirle(200, 4, hepsi_siniri=0, top_fraction=0.10,
                 n_min=20, n_max=200)
ok("n_top aday sayisini ASLA gecmez", n == 4, f"n={n}, kip={kip}")

# Sinir 0 -> ozellik kapali, hep tarama
n, kip = belirle(3, 3, hepsi_siniri=0, n_min=20, n_max=200)
ok("sinir 0 ise ozellik kapali (tarama kipi)", kip == "tarama",
   f"kip={kip}")

# Kaynak duzeyinde baglanti
ok("main() aday_sayisi_belirle cagiriyor",
   "aday_sayisi_belirle(" in _kaynak.split("def main")[-1])
ok("config HEPSINI_YERLESTIR_SINIRI tanimli",
   isinstance(getattr(config, "HEPSINI_YERLESTIR_SINIRI", None), int),
   f"deger={getattr(config, 'HEPSINI_YERLESTIR_SINIRI', None)}")
ok("olculen yerlestirme maliyeti config'te kayitli",
   float(getattr(config, "YERLESTIRME_SANIYE_PER_LIGAND", 0)) > 0,
   f"{getattr(config, 'YERLESTIRME_SANIYE_PER_LIGAND', None)} s/ligand")

# ========================================================================
# 6) TAMAMLAMA ESIGI -- kapinin karari korunmali
# ========================================================================
# OLCULEN KUSUR: `BBB_MIN_KEEP = 300` bir HEDEF gibi kullaniliyordu.
# Olculen hali: girdi 200 -> kural 139 -> ML BBB 105 -> tamamlama 200,
# yani gecis %100 olup ROC-AUC 0.9125'lik modelin isi tamamen cope
# gidiyordu. Artik BBB_MIN_KEEP bir TAVAN, hedef degil.
print("\n--- tamamlama esigi: kapinin karari korunur (kusur 6) ---")

_spec2 = _ilu.spec_from_file_location("asama2", SRC / "02_bbb_admet.py")
_a2 = _ilu.module_from_spec(_spec2)
_spec2.loader.exec_module(_a2)
plan = _a2.tamamlama_plani

# ASIL GERILEME: olculen senaryo
esik, ekle = plan(105, 95, bbb_min_keep=300, top_n_min=20)
ok("olculen senaryo: 105 gecen -> tamamlama CALISMAZ (eskiden 200'e cikardi)",
   ekle == 0 and esik == 20, f"esik={esik}, eklenecek={ekle}")

# Cok az molekul gecerse guvenlik agi YINE calisir
esik, ekle = plan(3, 50, bbb_min_keep=300, top_n_min=20)
ok("3 gecen -> guvenlik agi calisir, 20'ye tamamlar",
   ekle == 17 and esik == 20, f"esik={esik}, eklenecek={ekle}")

# Yedek havuz yetmezse olani ekler, hata vermez
esik, ekle = plan(3, 2, bbb_min_keep=300, top_n_min=20)
ok("yedek yetmezse olani ekler (asla yedek sayisini gecmez)",
   ekle == 2, f"eklenecek={ekle}")

esik, ekle = plan(0, 0, bbb_min_keep=300, top_n_min=20)
ok("hic molekul yoksa eklenecek 0 (cagiran taraf hata yukseltir)",
   ekle == 0, f"eklenecek={ekle}")

# Kucuk girdi: kullanicinin molekulu ATILMAZ
esik, ekle = plan(2, 3, bbb_min_keep=300, top_n_min=20)
ok("5 ligandli girdide 2 gecerse kalan 3 de eklenir (hicbiri atilmaz)",
   ekle == 3, f"eklenecek={ekle}")

# Esik tam sinirda
esik, ekle = plan(20, 100, bbb_min_keep=300, top_n_min=20)
ok("tam esikte tamamlama calismaz", ekle == 0, f"eklenecek={ekle}")
esik, ekle = plan(19, 100, bbb_min_keep=300, top_n_min=20)
ok("esigin bir altinda tek molekul eklenir", ekle == 1, f"eklenecek={ekle}")

# BBB_MIN_KEEP bir TAVAN: TOP_N_MIN'den kucukse o kazanir
esik, _ = plan(0, 100, bbb_min_keep=5, top_n_min=20)
ok("BBB_MIN_KEEP tavan: 5 < 20 ise esik 5", esik == 5, f"esik={esik}")

# Smoke kendi sayisini kullanir
esik, ekle = plan(0, 100, bbb_min_keep=300, top_n_min=20, smoke_n=6)
ok("smoke kipi kendi esigini kullanir", esik == 6 and ekle == 6,
   f"esik={esik}, eklenecek={ekle}")

# Gercek config ile: esik 300 DEGIL
esik, _ = plan(105, 95, bbb_min_keep=config.BBB_MIN_KEEP,
               top_n_min=config.TOP_N_MIN)
ok("gercek config ile esik 300 degil (tavan davranisi)",
   esik == config.TOP_N_MIN and esik < config.BBB_MIN_KEEP,
   f"esik={esik}, BBB_MIN_KEEP={config.BBB_MIN_KEEP}")

# Kaynak duzeyinde baglanti
_k2 = (SRC / "02_bbb_admet.py").read_text(encoding="utf-8")
ok("main() tamamlama_plani cagiriyor",
   "tamamlama_plani(" in _k2.split("def main")[-1])
ok("tamamlama calismadiginda da kullaniciya SOYLENIYOR",
   "kapinin karari korundu" in _k2)
ok("ozet JSON tamamlama sayisini kaydediyor",
   '"n_tamamlama"' in _k2 and '"tamamlama_esigi"' in _k2)

# ========================================================================
# A81 (26 Aralik 2026): DEFTERDE STEREO ETIKETI
# ========================================================================
print("\n--- A81: stereo etiketi defterde (elemez, bilgi verir) ---")

# Bir onceki bolumun yapay kosumunun uzerine, stereosu BILINEN SMILES'lerle
# yeni bir kucuk kosum kur. S1'in iki merkezi de belirtilmemis, S2'ninki
# belirtilmis, S3'un hic stereo ogesi yok.
_SM = {"S1": "CC(O)C(N)CC",          # iki merkez de BELIRTILMEMIS
       "S2": "C[C@H](O)[C@@H](N)CC",  # ikisi de belirtilmis
       "S3": "c1ccccc1"}              # stereo ogesi yok
yaz("cmnpd_standardized.csv", "cmnpd_id,source_name,smiles",
    [f"{k},ad_{k},{v}" for k, v in _SM.items()])
yaz("bbb_filtered_cmnpd.csv", "cmnpd_id,source_name,smiles",
    [f"{k},ad_{k},{v}" for k, v in _SM.items()])
(config.INTERIM_DIR / "bbb_filtered_cmnpd.sdf").write_text(
    "".join(f"{x}\n     RDKit          3D\n\nM  END\n"
            f">  <cmnpd_id>  (1) \n{x}\n\n$$$$\n" for x in _SM),
    encoding="utf-8")
yaz("dl_selected_candidates.csv", "cmnpd_id,source_name,smiles",
    [f"{k},ad_{k},{v}" for k, v in _SM.items()])
# S1 yerlestirildi ve pozunun stereosu DENETLENDI; S2 yerlestirildi ama o
# kosum denetim tasimiyordu (eski kosum); S3 hic yerlestirilmedi.
yaz("docking_results.csv",
    "ligand_id,smiles,vina_affinity,status,error,seconds,poz_stereo,"
    "poz_stereo_not",
    [f"S1,{_SM['S1']},-8.1,ok,,120,girdide_belirtilmemis,sablonda yok",
     f"S2,{_SM['S2']},-7.0,ok,,100,,"], dizin=config.RESULTS_DIR)
yaz("top10_lead_candidates.csv", "ligand_id,smiles,vina_affinity",
    [f"S1,{_SM['S1']},-8.1"], dizin=config.RESULTS_DIR)
(config.LOG_DIR / "04_docking_summary.json").write_text(
    json.dumps({"docking_cost": {"timeout_ids": []}}), encoding="utf-8")

_ds, _os = LD.defter_olustur()
_not = dict(zip(_ds["ligand_id"].astype(str), _ds["stereo_notu"]))
_bel = dict(zip(_ds["ligand_id"].astype(str),
                _ds["stereo_merkez_belirsiz"]))
ok("defterde stereo_notu sutunu var", "stereo_notu" in _ds.columns)
ok("belirtilmemis merkez sayiliyor", int(_bel.get("S1", -9)) == 2,
   f"S1 -> {_bel.get('S1')}")
ok("belirtilmis stereolu molekulde belirsiz 0", int(_bel.get("S2", -9)) == 0)
ok("S1 notu 'BELIRSIZ' diyor",
   str(_not.get("S1", "")).startswith("stereo BELIRSIZ"), _not.get("S1"))
ok("S2 notu 'tam belirtilmis' diyor",
   str(_not.get("S2", "")).startswith("stereo tam belirtilmis"),
   _not.get("S2"))
ok("S3 notu 'merkezi yok' diyor", _not.get("S3") == "stereo merkezi yok",
   _not.get("S3"))
ok("stereo ELEMIYOR: uc ligandin ucu de defterde",
   len(_ds) == 3 and LD.dogrula(_ds, 3) == [], str(LD.dogrula(_ds, 3)))

_pz = dict(zip(_ds["ligand_id"].astype(str), _ds["poz_stereo"]))
ok("denetlenmis poz kendi sonucunu tasiyor",
   _pz.get("S1") == "girdide_belirtilmemis", _pz.get("S1"))
ok("sutunu olmayan eski kosum 'bakilmadi' diyor, 'temiz' DEMIYOR",
   _pz.get("S2") == "bakilmadi", _pz.get("S2"))
ok("hic yerlestirilmeyen ligand 'yerlestirilmedi' diyor",
   _pz.get("S3") == "yerlestirilmedi", _pz.get("S3"))
ok("poz_stereo sutununda BOS hucre yok",
   _ds["poz_stereo"].notna().all() and (_ds["poz_stereo"] != "").all())
ok("ozet belirsiz stereolu ligand sayisini yaziyor",
   _os.get("stereo_belirsiz_ligand") == 1,
   str(_os.get("stereo_belirsiz_ligand")))
ok("ozet poz stereo dagilimini yaziyor",
   isinstance(_os.get("poz_stereo_dagilimi"), dict)
   and sum(_os["poz_stereo_dagilimi"].values()) == 3,
   str(_os.get("poz_stereo_dagilimi")))

_k7 = (SRC / "07_yayinla.py").read_text(encoding="utf-8")
ok("sayfa stereoyu 'eleme degil etiket' diye yaziyor",
   "bir eleme sebebi <b>değildir</b>, bir etikettir" in _k7)
ok("sayfa stereo blogunu defter bolumune koyuyor",
   "stereo_blok" in _k7 and "kapi_blok + stereo_blok" in _k7)

print(f"\n  GECEN: {GECEN}   KALAN: {KALAN}")
sys.exit(0 if KALAN == 0 else 1)
