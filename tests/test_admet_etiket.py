#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P-gp (A22) ve hERG (A23) etiket modelleri.

EN ONEMLI DENETIM: bu modeller HICBIR MOLEKULU ELEMIYOR. A22 ve A23
maddelerinin kendi sozu "ETIKET olarak ekle, eleme degil" ve A2-T karari da
bunu soyluyor. Bir gun biri bu olasiligi bir kapiya baglarsa, asagidaki
denetimler kalir.

Ikinci onemli denetim: "uyari yok" ciktisinin GUVENCE SANILMAMASI. Olculdu ki
deniz dogal urun kutuphanesinin %90'indan fazlasi modellerin egitim
kimyasinin disinda; o molekuller icin etiket bunu soylemek ZORUNDA.

Kullanim: py -3 tests/test_admet_etiket.py <proje_kok> [gecici_dizin]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
sys.path.insert(0, str(KOK / "src"))

GECEN = 0
KALAN = 0


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [GECTI] {etiket}")
    else:
        KALAN += 1
        print(f"  [BASARISIZ] {etiket}" + (f" -> {ayrinti}" if ayrinti else ""))


AM_KAYNAK = (KOK / "src" / "admet_modelleri.py").read_text(encoding="utf-8")
ASAMA2 = (KOK / "src" / "02_bbb_admet.py").read_text(encoding="utf-8")
FILTRELER = (KOK / "src" / "filtreler.py").read_text(encoding="utf-8")
CONFIG = (KOK / "src" / "config.py").read_text(encoding="utf-8")
ONBELLEK = (KOK / "src" / "onbellek.py").read_text(encoding="utf-8")

import admet_modelleri as AM            # noqa: E402

# ===========================================================================
print("\n== A) ELEME DEGIL, ETIKET ==")
# ===========================================================================
# Asama 2'deki blok yalnizca kolon eklemeli. `passed`, `bbb_composite` ve
# kapilar bu olasiliga ASLA bagli olmamali.
_blok_ham = ASAMA2[ASAMA2.index("P-gp (A22) ve hERG (A23) ETIKETLERI"):
                   ASAMA2.index("if args.external_admet:")]
# YORUMLAR AYIKLANIYOR: blogun kendi aciklamasi zaten "`passed` maskesine ve
# `bbb_composite` skoruna HIC DOKUNMAZ" diyor. Yorumlu metinde arama
# yapilirsa denetim kendi aciklamasini yakalar ve bosuna kalir -- ilk
# kosumda tam bu oldu. Aranan sey KODDA bu adlarin gecmemesi.
_blok = "\n".join(s.split("#")[0] for s in _blok_ham.splitlines())
ok("etiket blogu `passed` maskesine dokunmuyor", "passed" not in _blok,
   "passed gecti")
ok("etiket blogu bbb_composite'e dokunmuyor",
   "bbb_composite" not in _blok)
ok("etiket blogu eleme yapmiyor (drop/loc atama yok)",
   not re.search(r"\.drop\(|df\s*=\s*df\[", _blok))
ok("blok 'ELEME DEGIL' diye yaziyor", "ELEME DEGIL" in _blok_ham)
ok("kullaniciya da 'ELEMEDI' basiliyor", "ELEMEDI" in _blok_ham)
# Kapilarin kurulduğu yerde bu kolonlar gecmemeli.
_kapi = "\n".join(s.split("#")[0] for s in
                  ASAMA2[ASAMA2.index("4) Birlesik skor ve eleme"):]
                  .splitlines())
ok("kapi/skor bolumu pgp_prob kullanmiyor", "pgp_prob" not in _kapi)
ok("kapi/skor bolumu herg_prob kullanmiyor", "herg_prob" not in _kapi)
ok("model karti 'ETIKET (eleme DEGIL)' diyor",
   "ETİKET (eleme DEĞİL)" in AM_KAYNAK)

# ===========================================================================
print("\n== B) HEDEF KIMLIKLERI ChEMBL'DEN DOGRULANMIS ==")
# ===========================================================================
ok("P-gp hedefi CHEMBL4302", AM.HEDEFLER["pgp"]["chembl"] == "CHEMBL4302",
   AM.HEDEFLER["pgp"]["chembl"])
ok("P-gp UniProt P08183", AM.HEDEFLER["pgp"]["uniprot"] == "P08183")
ok("P-gp geni ABCB1", AM.HEDEFLER["pgp"]["gen"] == "ABCB1")
ok("hERG hedefi CHEMBL240", AM.HEDEFLER["herg"]["chembl"] == "CHEMBL240")
ok("hERG UniProt Q12809", AM.HEDEFLER["herg"]["uniprot"] == "Q12809")
ok("hERG geni KCNH2", AM.HEDEFLER["herg"]["gen"] == "KCNH2")
ok("ikisi de A22/A23'e bagli",
   AM.HEDEFLER["pgp"]["madde"] == "A22"
   and AM.HEDEFLER["herg"]["madde"] == "A23")

# ===========================================================================
print("\n== C) ESIK BIR SOZLESME: KAYNAGI VE SINIRI YAZILI ==")
# ===========================================================================
ok("esik 10 uM", AM.ESIK_UM == 10.0, str(AM.ESIK_UM))
ok("P-gp esik notu Broccatelli'yi ve boslugu soyluyor",
   "Broccatelli" in AM.HEDEFLER["pgp"]["esik_notu"]
   and "BOŞLUK" in AM.HEDEFLER["pgp"]["esik_notu"])
ok("P-gp esik notu 10 uM'nin nereden geldigini soyluyor",
   "2021" in AM.HEDEFLER["pgp"]["esik_notu"])
ok("hERG esik notu 'tek bir yetkili esik YOK' diyor",
   "yetkili eşik YOK" in AM.HEDEFLER["herg"]["esik_notu"])
ok("hERG esik notu 1 uM savunusunu da aniyor",
   "1 µM" in AM.HEDEFLER["herg"]["esik_notu"])
ok("modul esigin olcum degil sozlesme oldugunu yaziyor",
   "SÖZLEŞME" in AM_KAYNAK)

# ===========================================================================
print("\n== D) ETIKET KADEMELERI ==")
# ===========================================================================
ok("yuksek olasilik UYARI", "UYARI" in AM.etiket_metni("herg", 0.95))
ok("orta olasilik 'sinirda'", "sınırda" in AM.etiket_metni("herg", 0.55))
ok("dusuk olasilik 'uyari yok'",
   "uyarı yok" in AM.etiket_metni("herg", 0.10))
ok("olasilik etikette gorunuyor", "0.95" in AM.etiket_metni("herg", 0.95))
ok("uc kademe birbirinden farkli",
   len({AM.etiket_metni("pgp", v).split("(")[0]
        for v in (0.95, 0.55, 0.10)}) == 3)

# ===========================================================================
print("\n== E) UYGULANABILIRLIK: 'UYARI YOK' GUVENCE DEGIL ==")
# ===========================================================================
# Olculdu: egitim ici en yakin komsu ortancasi 0.80-0.82 iken bu kutuphanenin
# %90'indan fazlasi 0.30'un altinda. Etiket bunu SOYLEMEK zorunda.
ok("uzaklik esigi 0.30", AM.UZAK_TANIMOTO == 0.30, str(AM.UZAK_TANIMOTO))
_uzak = AM.etiket_metni("herg", 0.10, 0.15)
_yakin = AM.etiket_metni("herg", 0.10, 0.85)
ok("uzak molekulde ekstrapolasyon uyarisi var",
   "EĞİTİM KİMYASININ DIŞINDA" in _uzak, _uzak)
ok("uzak molekulde 'guvence degildir' yazili",
   "güvence değildir" in _uzak)
ok("en yakin komsu degeri etikette", "0.15" in _uzak)
ok("yakin molekulde bu uyari YOK",
   "EGITIM KIMYASININ DISINDA" not in _yakin, _yakin)
ok("yakinlik verilmezse etiket yine calisiyor",
   "uyarı yok" in AM.etiket_metni("herg", 0.10))
ok("NaN yakinlik cokmuyor",
   "uyarı yok" in AM.etiket_metni("herg", 0.10, float("nan")))
ok("uygulanabilirlik olcusu modulde var",
   "def uygulanabilirlik" in AM_KAYNAK)
ok("asama 2 yakinlik kolonu yaziyor", "_yakinlik" in ASAMA2)
ok("asama 2 yakinligi etikete geciriyor",
   "AM.etiket_metni(_ad, float(v), float(w))" in ASAMA2)
ok("olculen ekstrapolasyon bulgusu kodda yazili",
   "0.197" in AM_KAYNAK and "%90" in AM_KAYNAK)

# ===========================================================================
print("\n== F) BAKILMADI ile UYARI YOK AYRI ==")
# ===========================================================================
# Model kosmadiysa "uyari yok" DEGIL "bakilmadi" yazmali; ikisini ayni
# gostermek, sorulmayan soruyu cevaplanmis gibi gostermek olurdu.
ok("model yoksa 'bakilmadi' yaziliyor", '"bakilmadi"' in ASAMA2)
ok("hata halinde SORULMADI diye uyariliyor", "SORULMADI" in ASAMA2)
ok("hata sessizce yutulmuyor (C.warn var)",
   "C.warn(f\"ADMET etiket modelleri kullanilamadi" in ASAMA2)

# ===========================================================================
print("\n== G) AYARLAR VE ONBELLEK ==")
# ===========================================================================
import config                                              # noqa: E402
ok("USE_ADMET_ETIKET ayari var", hasattr(config, "USE_ADMET_ETIKET"))
ok("varsayilan ACIK", config.USE_ADMET_ETIKET is True)
ok("kapatma bayragi var", "--no-admet-etiket" in ASAMA2)
ok("yeniden egitme bayragi var", "--retrain-admet-etiket" in ASAMA2)
ok("ayarda maliyet ACIKCA yazili",
   "hERG ~4 dakika" in CONFIG or "~4 dakika" in CONFIG)
ok("onbellek grubu kayitli", "admet_etiket" in ONBELLEK)
import onbellek as OB                                      # noqa: E402
ok("onbellek grubu tanimli", "admet_etiket" in OB.GRUPLAR)
ok("grup hedeften bagimsiz (hedefler arasi paylasiliyor)",
   OB.GRUPLAR["admet_etiket"].get("hedeften_bagimsiz") is True)
_parmak = OB._parmak_admet_etiket()
ok("parmak izinde esik var (esik degisince onbellek duser)",
   "esik_um" in _parmak and _parmak["esik_um"] == AM.ESIK_UM)
# A2 (23 Aralik 2026): eskiden burada {"pgp", "herg"} sabit yaziliydi.
# Bes CYP eklenince bu denetim dustu -- ve DOGRU dustu, cunku parmak izi
# gercekten degismisti. Ama sabit kume yanlis soruyu soruyordu: dogru
# soru "iki hedef var mi" degil, "HEPSI var mi". Parmak izi eksik
# kalirsa onbellek yeni bir uc nokta eklendiginde DUSMEZ ve eski
# modeller sessizce yeniden kullanilir.
ok("parmak izinde uc noktalarin HEPSI var",
   set(_parmak["hedefler"]) == set(AM.HEDEFLER),
   f"parmak={sorted(_parmak['hedefler'])} hedefler={sorted(AM.HEDEFLER)}")
ok("parmak izi en az yedi uc nokta tasiyor (P-gp, hERG, bes CYP)",
   len(_parmak["hedefler"]) >= 7, str(len(_parmak["hedefler"])))

# ===========================================================================
print("\n== H) KAYIT DEFTERI GUNCEL ==")
# ===========================================================================
import filtreler as F                                      # noqa: E402
ok("pgp artik EKLENMEYENLER'de degil", "pgp" not in F.EKLENMEYENLER,
   str(list(F.EKLENMEYENLER)))
ok("herg artik EKLENMEYENLER'de degil", "herg" not in F.EKLENMEYENLER)
ok("ETIKET_MODELLERI defteri var", hasattr(F, "ETIKET_MODELLERI"))
ok("pgp etiket defterinde", "pgp" in F.ETIKET_MODELLERI)
ok("herg etiket defterinde", "herg" in F.ETIKET_MODELLERI)
ok("defter 'eleme değil' diyor",
   all("eleme değil" in v for v in F.ETIKET_MODELLERI.values()))
ok("defter ChEMBL kimligini aniyor",
   "CHEMBL4302" in F.ETIKET_MODELLERI["pgp"]
   and "CHEMBL240" in F.ETIKET_MODELLERI["herg"])

# ===========================================================================
print("\n== I) VERI ETIKETLEME KURALI ==")
# ===========================================================================
# Sansurlu olcumler ('>' ve '<') cope atilmiyor: "IC50 > 50 uM" bir molekulun
# INAKTIF oldugunu kesin soyler ve bu gercek bilgidir.
_satirlar = [
    {"molecule_chembl_id": "A", "canonical_smiles": "CCO",
     "standard_value": "1000", "standard_units": "nM", "standard_relation": "="},
    {"molecule_chembl_id": "B", "canonical_smiles": "CCC",
     "standard_value": "50000", "standard_units": "nM", "standard_relation": ">"},
    {"molecule_chembl_id": "C", "canonical_smiles": "CCN",
     "standard_value": "5", "standard_units": "uM", "standard_relation": "="},
    {"molecule_chembl_id": "D", "canonical_smiles": "CCCl",
     "standard_value": "100", "standard_units": "nM", "standard_relation": "<"},
]
_etiketli, _sayac = AM.etiketle(_satirlar)
_harita = {d["molecule_chembl_id"]: d for d in _etiketli}
ok("1 uM '=' -> aktif", _harita["A"]["label"] == 1)
ok("50 uM '>' -> inaktif (sansurlu kayit cope atilmadi)",
   _harita["B"]["label"] == 0)
ok("nM disi birim atildi ve SAYILDI",
   "C" not in _harita and _sayac["birim_disi"] == 1)
ok("0.1 uM '<' -> aktif", _harita["D"]["label"] == 1)
ok("atilanlar sessizce kaybolmuyor",
   {"kayit", "birim_disi", "etiketsiz"} <= set(_sayac))
# Ortanca: tek bir aykiri deney etiketi cevirmesin.
_cok = [{"molecule_chembl_id": "E", "canonical_smiles": "CCO",
         "standard_value": v, "standard_units": "nM",
         "standard_relation": "="} for v in ("100", "200", "900000")]
_e, _ = AM.etiketle(_cok)
ok("coklu olcumde ORTANCA aliniyor (aykiri deger etiketi cevirmiyor)",
   _e[0]["label"] == 1 and _e[0]["ic50_nm"] == 200.0,
   str(_e[0]))

# ===========================================================================
print("\n== J) MODEL KARTLARI (varsa) ==")
# ===========================================================================
_kartlar = [p for ad in ("pgp", "herg")
            for p in [AM.kart_yolu(ad)] if p.exists()]
if not _kartlar:
    print("  (model karti yok: modeller bu makinede henuz egitilmedi;")
    print("   kart alanlari SIMDI OLCULMEDI)")
else:
    for yol in _kartlar:
        k = json.loads(yol.read_text(encoding="utf-8"))
        ad = yol.name.split("_")[0]
        for alan in ("source", "uniprot", "sorgu", "esik_um", "esik_notu",
                     "split", "test_roc_auc", "test_balanced_accuracy",
                     "test_mcc", "n_total", "n_aktif", "n_inaktif",
                     "kullanim", "uygulanabilirlik_notu",
                     "uygulanabilirlik_esigi_tanimoto"):
            ok(f"{ad} kartinda '{alan}' var", alan in k)
        ok(f"{ad} kartinda sorgu yeniden uretilebilir",
           str(k.get("sorgu", "")).startswith("https://www.ebi.ac.uk/chembl"))
        ok(f"{ad} ROC-AUC 0.70 uzerinde",
           float(k.get("test_roc_auc", 0)) >= 0.70, str(k.get("test_roc_auc")))
        ok(f"{ad} karti 'uyari yok' guvence degil diyor",
           "GUVENCE DEGILDIR" in str(k.get("uygulanabilirlik_notu", "")))

# ===========================================================================
print("\n== K) RAPORA VE SITEYE CIKIYOR (A22'nin kendi istegi) ==")
# ===========================================================================
# A22: "Kaynagi ve kapsami SITEDE yazsin." Model kartinda yazmasi yetmez;
# arastirmaci kartlari acmaz, siteye bakar.
ASAMA6 = (KOK / "src" / "06_consensus_ranking.py").read_text(encoding="utf-8")
ASAMA7 = (KOK / "src" / "07_yayinla.py").read_text(encoding="utf-8")

# A2 (23 Aralik 2026): bu blok eskiden alti kolon adini ELLE sayiyordu.
# Kolonlar artik tek kaynaktan (AM.HEDEFLER) uretildigi icin testin de
# oradan saymasi gerekiyor -- yoksa yeni bir uc nokta eklendiginde test
# "gecti" der ama kolon sayfada olmaz.
#
# KAYNAKTA KOLON ADI ARAMIYORUZ cunku artik yazili degil, uretiliyor.
# Onun yerine URETEN MEKANIZMANIN yerinde oldugunu denetliyoruz, sonra
# da uretilen listeyi gercekten calistirip iceriyor mu diye bakiyoruz.
ok("asama 6 etiket kolonlarini TEK KAYNAKTAN uretiyor",
   "_ETIKET_KOLONLARI" in ASAMA6 and "admet_modelleri" in ASAMA6)
ok("asama 6 uretilen listeyi REPORT_COLS'a koyuyor",
   "*_ETIKET_KOLONLARI," in ASAMA6)
ok("asama 6 etiketleri yan tablodan ALIYOR (merge listesinde)",
   ASAMA6.count("*_ETIKET_KOLONLARI,") >= 2)
ok("asama 6 tablo basligini uc noktalardan kuruyor",
   '" | ".join(_ETIKET_BASLIK)' in ASAMA6)

# Uretilen listeyi GERCEKTEN calistirip her uc noktanin uc kolonunu
# bekliyoruz: kaynakta metin aramak yeterli degil, liste yanlis
# uretilebilir.
import importlib.util as _iu6                               # noqa: E402
_sp6 = _iu6.spec_from_file_location("a6", KOK / "src" / "06_consensus_ranking.py")
_m6 = _iu6.module_from_spec(_sp6)
try:
    _sp6.loader.exec_module(_m6)
    _uretilen = set(_m6._ETIKET_KOLONLARI)
    _beklenen = {f"{a}_{k}" for a in AM.HEDEFLER
                 for k in ("prob", "yakinlik", "etiket")}
    ok("asama 6 her uc nokta icin uc kolon uretiyor",
       _beklenen <= _uretilen, str(sorted(_beklenen - _uretilen))[:200])
    ok("uretilen kolonlar REPORT_COLS icinde",
       _beklenen <= set(_m6.REPORT_COLS),
       str(sorted(_beklenen - set(_m6.REPORT_COLS)))[:200])
except Exception as _e6:                                     # noqa: BLE001
    ok("asama 6 ice aktarilabiliyor", False, f"{type(_e6).__name__}: {_e6}")
ok("yildiz isareti TANIMLANMIS (tanimsiz isaret isaret degil)",
   "`*` **işareti önemlidir" in ASAMA6)
ok("rapor 'hicbir molekulu elemez' diyor",
   "hiçbir molekülü elemez" in ASAMA6)
ok("rapor '?' isaretini 'bakilmadi' diye tanimliyor",
   "bakılmadı" in ASAMA6)
ok("rapor ekstrapolasyonu aciklıyor", "ekstrapolasyon" in ASAMA6.lower())

# A2 (23 Aralik 2026): burasi da kolon BASLIKLARINI elle ariyordu.
# Basliklar artik uretiliyor, o yuzden ureteni CALISTIRIP sonucuna
# bakiyoruz -- metin aramak yanlis uretilen bir listeyi yakalamaz.
import importlib.util as _iu7                               # noqa: E402
_sp7 = _iu7.spec_from_file_location("a7", KOK / "src" / "07_yayinla.py")
_m7 = _iu7.module_from_spec(_sp7)
try:
    _sp7.loader.exec_module(_m7)
    _kol = {k for k, _b, _o in _m7.KOLONLAR}
    _eks_e = {f"{a}_etiket" for a in AM.HEDEFLER} - _kol
    _eks_y = {f"{a}_yakinlik" for a in AM.HEDEFLER} - _kol
    ok("site HER uc nokta icin etiket kolonu gosteriyor",
       not _eks_e, str(sorted(_eks_e)))
    ok("site HER uc nokta icin yakinlik kolonu gosteriyor",
       not _eks_y, str(sorted(_eks_y)))
    _bas = {b for _k, b, _o in _m7.KOLONLAR}
    ok("kolon basliklarinda CYP'lerin 'inhibisyonu' dedigi yaziyor",
       all(any(f"CYP{_c} inhibisyonu" in b for b in _bas)
           for _c in ("3A4", "2D6", "2C9", "2C19", "1A2")),
       str(sorted(b for b in _bas if "CYP" in b)))
except Exception as _e7:                                     # noqa: BLE001
    ok("asama 7 ice aktarilabiliyor", False, f"{type(_e7).__name__}: {_e7}")
ok("site kunyesi asama 2'nin olcumunu okuyor",
   "admet_etiket_sayilari" in ASAMA7 and "admet_etiket_kartlari" in ASAMA7)
ok("asama 2 bu olcumleri ozete YAZIYOR",
   "admet_etiket_sayilari" in ASAMA2 and "admet_etiket_acik" in ASAMA2)

# Metnin kendisi: gercek kartlarla uretilip ICERIGI denetleniyor. Kolonun
# listede olmasi, dogru seyin yazildigini gostermez.
sys.path.insert(0, str(KOK / "src"))
import importlib                                           # noqa: E402
Y = importlib.import_module("07_yayinla")


class _Bos(dict):
    def __missing__(self, anahtar):      # eksik kunye alani cokmesin
        return None


_temel = _Bos(hedef="EGFR", ligand_kaynagi="CMNPD", vina_surum="1.2.5",
              vina_exhaustiveness=16)
_kartlar = {}
for _a in ("pgp", "herg"):
    _y = AM.kart_yolu(_a)
    if _y.exists():
        _kartlar[_a] = json.loads(_y.read_text(encoding="utf-8"))

_acik = _Bos(_temel)
_acik.update({
    "admet_etiket_acik": True,
    "admet_etiket_kartlari": _kartlar or {
        "pgp": {"source": "ChEMBL REST API, hedef CHEMBL4302 (ABCB1)",
                "uniprot": "P08183", "n_total": 1473, "n_aktif": 990,
                "n_inaktif": 483, "test_roc_auc": 0.8846, "esik_um": 10.0},
        "herg": {"source": "ChEMBL REST API, hedef CHEMBL240 (KCNH2)",
                 "uniprot": "Q12809", "n_total": 13798, "n_aktif": 6556,
                 "n_inaktif": 7242, "test_roc_auc": 0.8301, "esik_um": 10.0}},
    "admet_etiket_sayilari": {
        "pgp": {"n_molekul": 200, "n_egitim_disinda": 181,
                "yakinlik_ortanca": 0.197, "en_yuksek_olasilik": 0.664,
                "n_uyari": 0},
        "herg": {"n_molekul": 200, "n_egitim_disinda": 186,
                 "yakinlik_ortanca": 0.197, "en_yuksek_olasilik": 0.589,
                 "n_uyari": 0}},
})
M = " ".join(Y.yontem_metni(_acik))

ok("sitede 'HİÇBİR MOLEKÜLÜ ELEMEDİ' yaziyor", "HİÇBİR MOLEKÜLÜ ELEMEDİ" in M)
ok("sitede P-gp'nin NE OLDUGU anlatiliyor (pompa)",
   "dışarı atma pompası" in M)
ok("sitede BBB gecisinin yetmedigi soyleniyor",
   "beyinde kalıyor" in M)
ok("sitede hERG'in NE OLDUGU anlatiliyor (kalp)",
   "kalp ritmini düzenleyen" in M)
ok("sitede KAYNAK yaziyor (A22'nin istegi)",
   "CHEMBL4302" in M and "CHEMBL240" in M)
ok("sitede UniProt kimlikleri yaziyor", "P08183" in M and "Q12809" in M)
ok("sitede olculen basari yaziyor", "0.8846" in M and "0.8301" in M)
ok("sitede egitim seti buyuklugu yaziyor", "1473" in M and "13798" in M)
ok("sitede bolme yonteminin adi geciyor", "Bemis-Murcko" in M)
ok("sitede esigin SOZLESME oldugu yaziyor", "SÖZLEŞMEDİR" in M)
ok("sitede 'tek bir yetkili esik yoktur' yaziyor",
   "tek bir yetkili eşik yoktur" in M)
ok("sitede Broccatelli boslugu aniliyor", "Broccatelli" in M and "BOŞLUK" in M)
ok("esik '10 µM' diye yaziliyor, '10.0' degil", "10 µM'de yapıldı" in M)
# En onemlisi: ekstrapolasyon bulgusu sitede, OLCULEN sayilarla.
ok("sitede 'BU KÜTÜPHANE MODELLERİN TANIDIĞI KİMYA DEĞİL' yaziyor",
   "TANIDIĞI KİMYA DEĞİL" in M)
ok("sitede olculen uzaklik sayisi var (181/200 ve 186/200)",
   "181 / 200" in M and "186 / 200" in M)
ok("sitede yuzdeler yaziyor", "%90" in M and "%93" in M)
ok("sitede en yuksek olasilik yaziyor", "0.664" in M and "0.589" in M)
ok("sitede EKSTRAPOLASYON kelimesi geciyor", "EKSTRAPOLASYON" in M)
ok("sitede 'risk OLMADIĞI anlamına GELMEZ' yaziyor",
   "risk OLMADIĞI anlamına GELMEZ" in M)
ok("sitede 0,30 sinirinin OLCULDUGU yaziyor",
   "uydurulmadı, ölçüldü" in M)
ok("sitede gercek kararin DENEYLE verildigi yaziyor",
   "patch-clamp" in M)
# Sayilar sabit yazilmamis olmali: baska sayi versek metin DEGISMELI.
_baska = _Bos(_acik)
_baska["admet_etiket_sayilari"] = {
    "pgp": {"n_molekul": 50, "n_egitim_disinda": 5, "yakinlik_ortanca": 0.6,
            "en_yuksek_olasilik": 0.91, "n_uyari": 7}}
M2 = " ".join(Y.yontem_metni(_baska))
ok("sayilar SABIT YAZILMAMIS (kosumdan geliyor)",
   "5 / 50" in M2 and "%10" in M2 and "181 / 200" not in M2, M2[-200:])
ok("uyari esigini gecen aday sayisi da kosumdan",
   "uyarı eşiğini geçen aday 7" in M2)

# Kapali hal: "bakilmadi" ile "uyari yok" AYRI.
_kapali = _Bos(_temel)
_kapali.update({"admet_etiket_acik": False})
MK = " ".join(Y.yontem_metni(_kapali))
ok("kapaliyken site 'HESAPLANMADI' diyor", "HESAPLANMADI" in MK)
ok("kapaliyken 'uyarı çıkmadı DEĞİL, bakılmadı' ayrimi yapiliyor",
   "DEĞİL" in MK and "bakılmadı" in MK)
ok("kapaliyken sonuc cikarilamayacagi soyleniyor",
   "hiçbir sonuç çıkarılamaz" in MK)
ok("kapaliyken esik/basari metni YAZILMIYOR (olmayan sey anlatilmaz)",
   "SÖZLEŞMEDİR" not in MK and "0.8846" not in MK)

# ===========================================================================
# A2'nin "T" harfi: TOKSISITE (DILI, Ames) — IKINCI VERI YOLU
#
# Bu uc noktalar ChEMBL'de bir protein hedefine KARSILIK GELMIYOR: etiket
# deneyin kendisinden ikili geliyor. Asagidaki denetimler iki seyi kilitliyor:
#   (1) olmayan bir esigin VARMIS GIBI yazilmamasi,
#   (2) uc nokta listelerinin bir daha ELLE yazilmamasi.
# Ikincisi bos bir titizlik degil: elle yazilmis bir liste yuzunden bes CYP
# modeli paylasilan onbellege HIC konulmadi ve her hedefte bastan egitildi
# (olculdu: hedef basina ~16 dakika). Hicbir hata mesaji cikmamisti.
# ===========================================================================
import admet_modelleri as _AMT                                   # noqa: E402

ok("dokuz uc nokta var", len(_AMT.HEDEFLER) == 9, str(sorted(_AMT.HEDEFLER)))
ok("DILI ve Ames HEDEFLER'de",
   {"dili", "ames"} <= set(_AMT.HEDEFLER))
ok("ikisi de derleme yolundan",
   _AMT.kaynak_turu("dili") == _AMT.KAYNAK_VERI_KUMESI
   and _AMT.kaynak_turu("ames") == _AMT.KAYNAK_VERI_KUMESI)
ok("alan yazmayan uc nokta ChEMBL sayiliyor (geriye donuk uyum)",
   _AMT.kaynak_turu("pgp") == _AMT.KAYNAK_CHEMBL
   and "kaynak_turu" not in _AMT.HEDEFLER["pgp"])

for _ad in ("dili", "ames"):
    _h = _AMT.HEDEFLER[_ad]
    ok(f"{_ad}: veri adresi, kolon adlari ve kaynak yazili",
       bool(_h.get("veri_url")) and _h.get("smiles_kolonu")
       and _h.get("etiket_kolonu") and _h.get("veri_kaynagi"))
    ok(f"{_ad}: etiketin NE ANLAMA GELDIGI yazili",
       "1 =" in _h.get("etiket_anlami", "") and "0 =" in _h.get("etiket_anlami", ""))
    ok(f"{_ad}: ChEMBL alanlari YOK (olmayan hedef uydurulmuyor)",
       "chembl" not in _h and "uniprot" not in _h)
    ok(f"{_ad}: esik notu 'ESIK YOK' diyor",
       "EŞİK YOK" in _h["esik_notu"], _h["esik_notu"][:60])

# DILI'nin kendi sinirini SOYLEMESI: 475 molekul, projenin kendi 500
# olcutunun altinda. Bunu gizlemek, zayif bir modeli saglammis gibi gostermek
# olurdu.
ok("DILI kucuk veri uyarisi esik notunda",
   "475" in _AMT.HEDEFLER["dili"]["esik_notu"]
   and "ALTINDA" in _AMT.HEDEFLER["dili"]["esik_notu"])
ok("DILI 'hasar bildirilmemis' = 'guvenli' DEGIL diyor",
   "güvenli" in _AMT.HEDEFLER["dili"]["esik_notu"])
ok("Ames bakteri/insan ayrimini soyluyor",
   "BAKTERİDE" in _AMT.HEDEFLER["ames"]["esik_notu"]
   and "kanser" in _AMT.HEDEFLER["ames"]["esik_notu"])

# Veri inmezse SESSIZCE bos donmemeli: bos egitim seti "model egitildi ama
# hicbir sey ogrenmedi" demektir.
ok("butun adresler duserse HATA veriliyor (sessizce bos donmuyor)",
   "raise RuntimeError" in AM_KAYNAK.split("def veri_kumesi_indir")[1]
   .split("def ")[0])

# Celiskili etiket: ayni molekule iki farkli cevap verilmisse hangisini
# sectigimizi sessizce yapmak olcumu bozar.
_derleme_govde = AM_KAYNAK.split("def _veri_seti_derleme")[1].split("\ndef ")[0]
ok("celiskili etiketli gruplar olculuyor ve BILDIRILIYOR",
   "C.warn" in _derleme_govde and "celiskili" in _derleme_govde)
ok("atilan tekrar sayisi da kayda geciyor",
   "tekrar_eden_atilan" in _derleme_govde)

# Model karti: derleme yolunda esik YAZILMAMALI.
_kart_govde = AM_KAYNAK.split("def egit(")[1]
ok("kart esik alanlarini kaynak turune gore yaziyor",
   "KAYNAK_CHEMBL else" in _kart_govde)
ok("derleme yolunda esik_um None",
   '"esik_um": None' in _kart_govde)

# Guven araligi: tek bir ROC-AUC sayisi kucuk kumede savrulur.
ok("ROC-AUC guven araligi hesaplaniyor",
   "_roc_auc_guven_araligi" in AM_KAYNAK
   and '"test_roc_auc_95_aralik"' in AM_KAYNAK)
ok("aralik hesaplanamazsa None donuyor (uydurma aralik yok)",
   "return None" in AM_KAYNAK.split("def _roc_auc_guven_araligi")[1]
   .split("\ndef ")[0])
ok("aralik tohumlu, yani tekrarlanabilir",
   "config.RANDOM_SEED" in AM_KAYNAK.split("def _roc_auc_guven_araligi")[1]
   .split("\ndef ")[0])

# ONBELLEK: dosya listesi ARTIK ELLE YAZILMIYOR.
import onbellek as _OB                                           # noqa: E402

_yollar = [y.name for y in _OB._yollar_admet_etiket()]
ok("onbellek listesi her uc nokta icin dort dosya uretiyor",
   len(_yollar) == 4 * len(_AMT.HEDEFLER), f"{len(_yollar)} dosya")
for _ad in sorted(_AMT.HEDEFLER):
    ok(f"onbellek {_ad} modelini de tasiyor",
       f"{_ad}_rf.joblib" in _yollar and f"{_ad}_model_card.json" in _yollar)
ok("onbellek listesi HEDEFLER'den ureriliyor (elle yazilmis ad yok)",
   "HEDEFLER" in ONBELLEK.split("def _yollar_admet_etiket")[1].split("\ndef ")[0])

# Parmak izi: veri adresi degisirse eski onbellek kullanilmamali.
_parmak = _OB._parmak_admet_etiket()
ok("parmak izinde butun uc noktalar var",
   set(_parmak["hedefler"]) == set(_AMT.HEDEFLER))
ok("derleme uc noktasinin parmak izi VERI ADRESINI tasiyor",
   any("huggingface" in str(v) for v in _parmak["hedefler"].values()))
ok("ChEMBL uc noktasinin parmak izi hedef kimligini tasiyor",
   _parmak["hedefler"]["pgp"] == "CHEMBL4302")


# ===========================================================================
print("\n== I) A48: METIN TURKCE VE KART ESKIDIGINDE YENILENIYOR ==")
# A48 iki ayri sey sinaniyor:
#   1) Kullaniciya gorunen METINLERDE Turkce harf var mi. Sayfanin geri
#      kalani duzgun Turkce yazildigi icin ASCII etiketler goze batiyordu.
#   2) Daha onemlisi: kart metnini degistirmek SAYFAYI gercekten degistiriyor
#      mu. Degistirmiyordu -- kart, metinleri EGITIM ANINDA yaziyor ve diskte
#      kaliyor; `egit()` model+kart gorunce erken donuyordu. Metin kaynakta
#      duzeltilse bile sayfa eskisini yazmaya devam ediyordu, ustelik o kosum
#      eski kartlari YENI parmak izi altinda onbellege yayinliyordu. Bu kusur
#      ayni gun IKI kez isirdi; artik surum kartin icinde.
_TR_HARF = set("ğĞıİüÜöÖşŞçÇ")

# 1) Kullaniciya gorunen alanlarin hepsinde Turkce harf var mi?
_GORUNEN = ("kisa", "soru", "veri_kaynagi", "etiket_anlami", "esik_notu")
_ascii_kalan = []
for _ad in sorted(AM.HEDEFLER):
    for _alan in _GORUNEN:
        _v = AM.HEDEFLER[_ad].get(_alan)
        # Kisa adlarin bir kismi (hERG, P-gp, CYP1A2 inhibisyonu) Turkce
        # harf GEREKTIRMIYOR; yalnizca uzun metinler denetleniyor.
        if isinstance(_v, str) and len(_v) > 25 and not (_TR_HARF & set(_v)):
            _ascii_kalan.append(f"{_ad}.{_alan}")
ok("gorunen ADMET metinlerinin hepsinde Turkce harf var",
   not _ascii_kalan, ", ".join(_ascii_kalan[:5]))

# 2) Etiket cumlesinin KENDISI Turkce mi (molekul basina sayfada gorunen).
_e = AM.etiket_metni("dili", 0.10, 0.15)
ok("etiket cumlesi Turkce yazilmis",
   all(x in _e for x in ("uyarı yok", "olasılık",
                         "MODELİN EĞİTİM KİMYASININ DIŞINDA",
                         "güvence değildir")), _e[:70])
ok("etiket cumlesinde ESKI ASCII bicim KALMADI",
   not any(x in _e for x in ("uyari yok", "olasilik",
                             "MODELIN EGITIM", "guvence degildir")), _e[:70])
for _o, _beklenen in ((0.95, "UYARI"), (0.55, "sınırda"), (0.10, "uyarı yok")):
    ok(f"kademe {_o} -> {_beklenen!r}",
       _beklenen in AM.etiket_metni("herg", _o))

# 3) KART SURUMU: tek kaynak, kartin icinde, ve eskiyi fark ediyor.
ok("KART_SURUMU sabiti var ve tam sayi",
   isinstance(getattr(AM, "KART_SURUMU", None), int)
   and AM.KART_SURUMU >= 3, repr(getattr(AM, "KART_SURUMU", None)))
ok("kart_surumu KARTIN ICINE yaziliyor",
   '"kart_surumu": KART_SURUMU,' in AM_KAYNAK)
for _kart, _beklenen, _not in (
        ({"kart_surumu": AM.KART_SURUMU}, True, "bugunku surum"),
        ({"kart_surumu": AM.KART_SURUMU - 1}, False, "eski surum"),
        ({}, False, "surum alani YOK (eski kart)"),
        ({"kart_surumu": str(AM.KART_SURUMU)}, True, "metin olarak surum"),
        ({"kart_surumu": None}, False, "bozuk: None"),
        ({"kart_surumu": "abc"}, False, "bozuk: metin")):
    ok(f"kart_guncel -> {_beklenen} ({_not})",
       AM.kart_guncel(_kart) is _beklenen, repr(_kart))

# Erken donus SURUM DENETIMINE bagli mi? (Kusurun ta kendisi buydu:
# model+kart varsa surum sorulmadan donuluyordu.)
import ast as _ast2
_agac2 = _ast2.parse(AM_KAYNAK)
_egit = [d for d in _agac2.body
         if isinstance(d, _ast2.FunctionDef) and d.name == "egit"]
ok("egit() kaynakta bulundu", len(_egit) == 1)
if _egit:
    _korumali = False
    for _n in _ast2.walk(_egit[0]):
        if isinstance(_n, _ast2.If) and "kart_guncel" in _ast2.dump(_n.test):
            if any(isinstance(_x, _ast2.Return) for _x in _ast2.walk(_n)):
                _korumali = True
    ok("egit()'in erken donusu kart_guncel() ile KORUNUYOR", _korumali)
    ok("kart eskiyse SESSIZ kalmiyor (uyari veriliyor)",
       "model karti ESKI" in AM_KAYNAK)

# Onbellek parmak izi ayni sabiti okuyor mu? Iki yerde ayri sayi durursa
# biri artirilip oteki unutulur ve kusur geri gelir.
_OB_KAYNAK = (KOK / "src" / "onbellek.py").read_text(encoding="utf-8")
ok("onbellek parmak izi AM.KART_SURUMU'nu okuyor (sabit sayi DEGIL)",
   '"kart_surumu": AM.KART_SURUMU' in _OB_KAYNAK)
ok("onbellekte elle yazilmis kart surumu sayisi KALMADI",
   '"kart_surumu": 3' not in _OB_KAYNAK
   and '"kart_surumu": 2' not in _OB_KAYNAK)


# ===========================================================================
# == L) A67: UYGULANABILIRLIK ESIGININ OLCULMUS KARSILIGI ==
#
# Sayfa "0,30'un alti egitim kimyasinin disinda sayilir ve bu sinir
# uydurulmadi, OLCULDU" diyordu, ama dayanak olarak yalnizca egitim setinin
# kendi ici yakinligini gosteriyordu -- o sayi esigin NEREDE durdugunu
# anlatir, esigin HATAYA karsilik geldigini anlatmaz. Asagidaki denetimler
# (1) olcumun yapildigini, (2) sayinin UYDURULMADIGINI, (3) ayni hesabin iki
# yerde ayri yazilmadigini ve (4) kayitta yoksa sayfanin "yazmiyor"
# dedigini sinar.
# ===========================================================================
print("\n== L) A67: ESIGIN OLCULMUS KARSILIGI ==")

ok("admet_modelleri'nde esik_basarisi() var",
   "def esik_basarisi(" in AM_KAYNAK)
ok("kart surumu A67 icin artirildi (eski kart sessizce kullanilmaz)",
   "KART_SURUMU = 4" in AM_KAYNAK)
ok("egit() olcumu KARTA yaziyor",
   '"uygulanabilirlik_basarisi": esik_basarisi(' in AM_KAYNAK)
ok("egit() esigin iki yanini KONSOLA yan yana basiyor",
   "egitim kimyasinin DISINDA / icinde" in AM_KAYNAK)

# Hesap IKI YERDE AYRI YAZILMASIN: BBB tarafi ayni islevi cagirmali.
_B2 = (KOK / "src" / "02_bbb_admet.py").read_text(encoding="utf-8")
ok("BBB karti AYNI islevi cagiriyor (kendi kopyasini yazmiyor)",
   "_AM.esik_basarisi(" in _B2 and "def esik_basarisi(" not in _B2)
ok("BBB karti olcumu tasiyor",
   '"uygulanabilirlik_basarisi": _AM.esik_basarisi(' in _B2)
_CFG = (KOK / "src" / "config.py").read_text(encoding="utf-8")
ok("BBB kart surumu de artirildi",
   "BBB_KART_SURUMU = 4" in _CFG)
ok("BBB esigi ADMET tarafindan geliyor (sabit 0.30 yazilmamis)",
   '"uygulanabilirlik_esigi_tanimoto": _AM.UZAK_TANIMOTO' in _B2)

# --- Islevin KENDISI: gercek molekullerle ---
try:
    import numpy as _np
    import admet_modelleri as _AM2

    # Egitim: benzen turevleri. Sinav: 12 benzen turevi (YAKIN) + 12
    # alifatik poliol (UZAK). Esigin iki yanina da 10'dan cok molekul
    # dussun ki ROC-AUC tanimli olsun.
    _egitim = ["c1ccccc1" + k for k in
               ("C", "CC", "CCC", "O", "N", "Cl", "Br", "F", "CO", "CN",
                "CCO", "CCN", "C(C)C", "OC", "NC")]
    _yakin = ["c1ccccc1" + k for k in
              ("CCCC", "CCCCC", "CCO", "CCN", "COC", "CNC", "CCl", "CBr",
               "CF", "C(O)C", "C(N)C", "CCCO")]
    _uzak = ["OCC(O)CO", "OCC(O)C(O)CO", "OCC(O)C(O)C(O)CO",
             "OCCCCO", "OCCCCCO", "OCCCCCCO", "NCCCCN", "NCCCCCN",
             "OCCOCCO", "OCCOCCOCCO", "CC(O)CC(O)C", "CC(N)CC(N)C"]
    _test = _yakin + _uzak
    _y = _np.array([1, 0] * 12)
    # YAKIN yarida olasiliklar etiketi tam siraliyor (ROC-AUC 1,0);
    # UZAK yarida hepsi ayni, yani hicbir bilgi tasimiyor (ROC-AUC 0,5).
    # ROC-AUC SIRALAMA olcer, buyukluk degil: ilk denemede uzak yariya
    # 0,55/0,45 vermistim ve o da TAM siraliyordu, yani iki yan da 1,0
    # cikmisti -- testin kurgusu yanlisti, kod degil.
    _p = _np.array([0.9, 0.1] * 6 + [0.5] * 12)
    _g = _AM2.esik_basarisi(_egitim, _test, _y, _p)

    ok("esik_basarisi() esigi kartina yaziyor",
       _g.get("esik") == _AM2.UZAK_TANIMOTO, str(_g.get("esik")))
    ok("esik iki yani da ayri sayiyor",
       (_g["esik_alti"]["n"] + _g["esik_ustu"]["n"]) == len(_test),
       f"{_g['esik_alti']['n']} + {_g['esik_ustu']['n']} != {len(_test)}")
    ok("uzak molekuller esigin ALTINDA sayildi",
       _g["esik_alti"]["n"] >= 10, str(_g["esik_alti"]["n"]))
    ok("yakin molekuller esigin USTUNDE sayildi",
       _g["esik_ustu"]["n"] >= 10, str(_g["esik_ustu"]["n"]))
    # Olasiliklar ustte ayirt edici, altta neredeyse rastgele secildi:
    # olcum bu farki gormeli.
    ok("esigin ustunde basari daha yuksek olcusuldu (kurulan ornekte)",
       (_g["esik_ustu"].get("roc_auc") or 0)
       > (_g["esik_alti"].get("roc_auc") or 1),
       f"alt={_g['esik_alti'].get('roc_auc')} "
       f"ust={_g['esik_ustu'].get('roc_auc')}")
    ok("bilgi tasimayan yanda ROC-AUC 0,5 cikiyor (yazi tura)",
       _g["esik_alti"].get("roc_auc") == 0.5,
       str(_g["esik_alti"].get("roc_auc")))
    ok("iki yanda da ROC-AUC gercek sayi (None degil)",
       _g["esik_alti"].get("roc_auc") is not None
       and _g["esik_ustu"].get("roc_auc") is not None)

    # SAYI UYDURULMUYOR: bir yanda 10'dan az molekul kalirsa ROC-AUC None
    # ve SEBEBI yazili olmali. "Bakilmadi" ile "bakildi, sonuc su" ayri.
    _az = _AM2.esik_basarisi(_egitim, _yakin[:3] + _uzak[:3],
                             _np.array([1, 0, 1, 0, 1, 0]),
                             _np.array([0.9, 0.1, 0.8, 0.2, 0.7, 0.3]))
    ok("10'dan az molekulde ROC-AUC UYDURULMUYOR",
       _az["esik_alti"].get("roc_auc") is None
       and _az["esik_ustu"].get("roc_auc") is None)
    ok("uydurulmayan sayinin SEBEBI yazili",
       "10'dan az" in str(_az["esik_alti"].get("sebep")),
       str(_az["esik_alti"].get("sebep")))

    # Tek sinifli yan: ROC-AUC tanimsiz, sebebi ayri yazilmali.
    _tek = _AM2.esik_basarisi(_egitim, _uzak + _yakin,
                              _np.array([0] * 12 + [1] * 12),
                              _np.array([0.4] * 12 + [0.6] * 12))
    ok("tek sinifli yanda sebep 'tek sinifli' diyor",
       "tek sinifli" in str(_tek["esik_alti"].get("sebep")),
       str(_tek["esik_alti"].get("sebep")))

    # Egitim SMILES'i sinav molekulunu icermemeli: icerirse her molekul
    # kendini bulur ve yakinlik 1,0 cikar, olcum hicbir sey olcmez.
    _kendi = _AM2.esik_basarisi(_uzak, _uzak, _np.array([1, 0] * 6),
                               _np.array([0.9, 0.1] * 6))
    ok("molekul kendi egitim setindeyse yakinlik 1,0 cikiyor (olcumun "
       "neden sadece egitim katlamasiyla yapildigini gosterir)",
       _kendi.get("test_yakinlik_ortanca") == 1.0,
       str(_kendi.get("test_yakinlik_ortanca")))
except Exception as _exc:  # noqa: BLE001
    ok("A67 islev denetimleri kosabildi", False, f"{type(_exc).__name__}: {_exc}")

# --- SAYFADA GORUNUYOR MU ---
_Y7 = (KOK / "src" / "07_yayinla.py").read_text(encoding="utf-8")
ok("asama 7 cumleyi KOSUMUN kartlarindan kuruyor",
   "_esik_basarisi_metni(_et_kart, _adlar)" in _Y7)
ok("asama 7 sayfada 'esigin olculmus karsiligi' diyor",
   "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI" in _Y7)
ok("kayitta yoksa asama 7 'yazmiyor' diyor (uydurmuyor)",
   "bu koşumun kaydında YAZMIYOR" in _Y7)
ok("asama 7 ROC-AUC 0,5'in ne demek oldugunu da yaziyor",
   "yazı tura kadar" in _Y7)

_HJ = (KOK / "docs" / "hesapla.js").read_text(encoding="utf-8")
ok("hesapla sayfasi olcumu KOSUMUN kartlarindan okuyor",
   "uygulanabilirlik_basarisi" in _HJ
   and "k.admet_etiket_kartlari" in _HJ)
ok("hesapla sayfasinda sabit yazilmis ROC-AUC sayisi yok",
   "0.536" not in _HJ and "0,536" not in _HJ)
ok("hesapla sayfasi kayit yoksa 'bu kosumun kaydinda yazmiyor' diyor",
   "kunye.esik-basarisi-yok" in _HJ)
_EN = (KOK / "docs" / "dil-en.js").read_text(encoding="utf-8")
for _k in ("kunye.esik-basarisi", "kunye.esik-basarisi-deger",
           "kunye.esik-basarisi-yok"):
    ok(f"hesapla satirinin Ingilizcesi var: {_k}", f'"{_k}":' in _EN)


print(f"\nGECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
sys.exit(0 if KALAN == 0 else 1)
