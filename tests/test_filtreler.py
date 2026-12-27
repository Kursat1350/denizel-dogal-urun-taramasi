#!/usr/bin/env python3
"""
FİLTRELER — etiket filtrelerinin regresyon süiti (A2, 18 Aralık 2026).

NE SABİTLİYOR:
  1. Etiket filtrelerinin HİÇBİRİ molekül ELEMİYOR. Bu süitin asıl işi bu:
     biri Brenk'i ya da NIH'i eleyen kapıya bağlarsa test kalır. Ölçüldü:
     Brenk gerçek kütüphanenin %89.4'ünü işaretliyor, yani eleme olarak
     bağlanması kütüphaneyi yok eder ve bu HİÇBİR hata vermeden olur.
  2. Her eşiğin KAYNAĞI yazılı (DUZELTILECEKLER.md kural 7).
  3. Ghose "number of atoms" ölçütünü HİDROJEN DAHİL sayıyor; ağır atom
     sayısıyla karıştırmak kuralı sistematik olarak gevşetir.
  4. Hesaplanamayan değer 0 ile KARIŞTIRILMIYOR (-1 / None = bakılamadı).
  5. Bilerek eklenmeyen filtreler sebebiyle yazılı.

Kullanım: python tests/test_filtreler.py <proje kökü>
"""
from __future__ import annotations

import sys
from pathlib import Path

GECEN, KALAN = 0, 0


def ok(ad: str, kosul: bool, ek: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {ad}" + (f"  -- {ek}" if ek else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {ad}" + (f"  -- {ek}" if ek else ""))


def baslik(s: str) -> None:
    print("\n" + "-" * 70)
    print(f"  {s}")
    print("-" * 70)


PROJE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
sys.path.insert(0, str(PROJE / "src"))

import filtreler as FL  # noqa: E402
import common as C  # noqa: E402

K_FL = (PROJE / "src" / "filtreler.py").read_text(encoding="utf-8")
K_A2 = (PROJE / "src" / "02_bbb_admet.py").read_text(encoding="utf-8")
K_A6 = (PROJE / "src" / "06_consensus_ranking.py").read_text(encoding="utf-8")
K_A7 = (PROJE / "src" / "07_yayinla.py").read_text(encoding="utf-8")

print("=" * 70)
print("  FILTRELER (A2) — etiket filtreleri")
print("=" * 70)

# ===========================================================================
baslik("1) HICBIRI ELEMIYOR — bu suitin asil isi")
# Eleyen kapi AŞAMA 2'de ve YALNIZCA iki kolon: bbb_rule_ok (CNS) ya da
# ilac_benzeri_ok (CNS disi). Baska hicbir etiket kolonu kapiya baglanamaz.
ok("kapi kolonu yalnizca iki secenek",
   'return "bbb_rule_ok" if BBB_GEREKLI else "ilac_benzeri_ok"'
   in (PROJE / "src" / "config.py").read_text(encoding="utf-8"),
   "config.kapi_kolonu()")
for kolon in ("ghose_ok", "muegge_ok", "brenk", "nih", "sa_skoru",
              "np_skoru", "pains"):
    # Etiket kolonu `passed` maskesine girmemeli. `passed` yalnizca kapi
    # kolonundan ve ML BBB olasiligindan kuruluyor.
    ok(f"{kolon} eleme maskesine BAGLANMAMIS",
       f'passed & df["{kolon}"]' not in K_A2
       and f'm_rule & df["{kolon}"]' not in K_A2
       and f'df["{kolon}"].astype(bool) &' not in K_A2)
ok("eleme maskesi yalnizca kapi kolonu + ML BBB",
   'm_rule = df[kapi_kolon].astype(bool) & ~is_ctrl' in K_A2)
ok("asama 2 'hicbiri elemedi' cumlesini EKRANA basiyor",
   "HICBIRI molekul elemedi" in K_A2)
ok("filtreler modulu bunu bastan yaziyor",
   "HİÇBİR FİLTRE MOLEKÜL ELEMEZ" in K_FL)

# ===========================================================================
baslik("2) Her esigin KAYNAGI yazili (kural 7)")
tablo = FL.kaynak_tablosu()
ok("kunye tablosu dolu", len(tablo) >= 9, f"{len(tablo)} filtre")
kaynaksiz = [a for a, b in tablo.items() if not str(b.get("kaynak", "")).strip()]
ok("KAYNAKSIZ filtre YOK", not kaynaksiz, str(kaynaksiz))
for a, b in tablo.items():
    ok(f"  {a}: ne ise yaradigi yazili",
       bool(str(b.get("ne_ise_yarar", "")).strip()))
ok("Ghose kaynaginda makale kunyesi var",
   "Ghose A.K." in FL.GHOSE["kaynak"] and "1999" in FL.GHOSE["kaynak"])
ok("Veber kaynaginda makale kunyesi var",
   "Veber D.F." in FL.VEBER["kaynak"] and "2002" in FL.VEBER["kaynak"])
# 27 Aralik 2026: tabloda Veber "yalnizca etiket" diye cikiyordu, oysa beyin
# disi hedeflerde Lipinski ile birlikte kapinin parcasi.
ok("Lipinski ve Veber tabloda HEDEFE BAGLI (None), 'elemez' degil",
   tablo["lipinski"]["eler"] is None and tablo["veber"]["eler"] is None,
   f"{tablo['lipinski']['eler']} / {tablo['veber']['eler']}")
ok("Veber'in esigi tabloda ve kodun kullandigi sayilarla ayni",
   all(f"<={FL.VEBER[a]:g}" in tablo["veber"].get("esik", "")
       for a in ("rotb_max", "tpsa_max", "hbd_hba_toplam_max")),
   tablo["veber"].get("esik", ""))
ok("ikincil kaynak OLDUGU yaziyor (ChemAxon)",
   "ChemAxon" in FL.GHOSE["kaynak"] and "ChemAxon" in FL.MUEGGE["kaynak"],
   "sinir degerleri makaleden degil belgeden alindi, bu gizlenmiyor")
# A24 (25 Aralik 2026): sinir OZGUN MAKALEDEN dogrulandi. Ozet aynen
# "10 or fewer rotatable bonds" ve "polar surface area equal to or less
# than 140 A(2) (or 12 or fewer H-bond donors and acceptors)" diyor.
ok("Veber sinirlari makaledeki gibi", FL.VEBER["rotb_max"] == 10
   and FL.VEBER["tpsa_max"] == 140.0,
   f"{FL.VEBER['rotb_max']} / {FL.VEBER['tpsa_max']}")
ok("Veber kaynaginda MAKALENIN kimligi (doi) var",
   "10.1021/jm020017n" in FL.VEBER["kaynak"])
ok("'12' karisikligi COZULMUS olarak yazili (donebilen bag degil, H-bagi)",
   "hidrojen bağı" in FL.VEBER.get("not", "")
   and "doğrulandı" in FL.VEBER.get("not", ""))
# A64 (26 Aralik 2026, Arat'in karari): alternatif dal UYGULANDI, kural
# artik makaledekiyle birebir ayni.
ok("alternatif dal SAYIYLA yazili ve uygulandigi belirtilmis",
   FL.VEBER.get("hbd_hba_toplam_max") == 12
   and "109" in FL.VEBER.get("not", "")
   and "UYGULANDI" in FL.VEBER.get("not", ""))
# Makaledeki "ya da": TPSA dalindan DUSEN ama hidrojen bagi dalindan
# GECEN gercek bir molekul. CMNPD24316 (A64'te olculdu): TPSA 147,8 >
# 140 ama HBD 1 + HBA 11 = 12 <= 12, donebilen bag 6 <= 10.
_v_alt = C.rule_flags({"MW": 500, "cLogP": 1.0, "TPSA": 147.8,
                       "HBD": 1, "HBA": 11, "RotB": 6, "FormalCharge": 0})
ok("TPSA 147,8 ama HBD+HBA 12 olan molekul Veber'den GECIYOR",
   _v_alt["veber_ok"] is True, str(_v_alt))
ok("yalnizca alternatif daldan gecen molekul isaretleniyor",
   _v_alt["veber_alternatif_dal"] is True)
# Iki daldan da dusen molekul yine dusuyor (dal eklemek kapiyi
# TAMAMEN acmadi).
_v_yok = C.rule_flags({"MW": 500, "cLogP": 1.0, "TPSA": 147.8,
                       "HBD": 4, "HBA": 11, "RotB": 6, "FormalCharge": 0})
ok("iki daldan da dusen molekul Veber'den GECMIYOR",
   _v_yok["veber_ok"] is False, str(_v_yok))
# Donebilen bag dali hala "VE" ile bagli: 11 don. bag her hal\u00fckarda duser.
_v_rotb = C.rule_flags({"MW": 400, "cLogP": 1.0, "TPSA": 60.0,
                        "HBD": 1, "HBA": 4, "RotB": 11, "FormalCharge": 0})
ok("donebilen bag 11 olan molekul yine duser ('ya da' orada degil)",
   _v_rotb["veber_ok"] is False, str(_v_rotb))
# Normal yoldan (TPSA dalindan) gecen molekul alternatif dal diye
# isaretlenMEZ.
_v_tpsa = C.rule_flags({"MW": 400, "cLogP": 1.0, "TPSA": 60.0,
                        "HBD": 1, "HBA": 4, "RotB": 6, "FormalCharge": 0})
ok("TPSA dalindan gecen molekul alternatif dal diye isaretlenmiyor",
   _v_tpsa["veber_ok"] is True
   and _v_tpsa["veber_alternatif_dal"] is False, str(_v_tpsa))
ok("common.py alternatif dali filtreler.py'den okuyor",
   'VEBER["hbd_hba_toplam_max"]' in
   (PROJE / "src" / "common.py").read_text(encoding="utf-8"))
# TEK KAYNAK: common.py esikleri kendi icine yazmamali.
_common = (PROJE / "src" / "common.py").read_text(encoding="utf-8")
ok("common.py Veber esiklerini filtreler.py'den okuyor",
   'desc["RotB"] <= 10' not in _common
   and 'VEBER["rotb_max"]' in _common and 'VEBER["tpsa_max"]' in _common)

# ===========================================================================
baslik("3) Ghose: HIDROJEN DAHIL atom sayisi")
ok("common.descriptors atom_sayisi uretiyor",
   "atom_sayisi" in K_FL and "AddHs" in
   (PROJE / "src" / "common.py").read_text(encoding="utf-8"))
d_asp = C.descriptors("CC(=O)Oc1ccccc1C(=O)O")      # aspirin, C9H8O4
ok("aspirin atom sayisi 21 (H dahil)", d_asp["atom_sayisi"] == 21,
   str(d_asp["atom_sayisi"]))
ok("agir atom sayisi 13 (ayri deger)", d_asp["HeavyAtoms"] == 13,
   str(d_asp["HeavyAtoms"]))
ok("ikisi KARISTIRILMAMIS", d_asp["atom_sayisi"] != d_asp["HeavyAtoms"])
ok("aspirin karbon sayisi 9", d_asp["karbon_sayisi"] == 9,
   str(d_asp["karbon_sayisi"]))
ok("aspirin heteroatom sayisi 4 (O)", d_asp["heteroatom_sayisi"] == 4,
   str(d_asp["heteroatom_sayisi"]))
# Aspirin Ghose'un MW alt sinirinin (160) ustunde ama atom sayisi 21 > 20:
# sinirda bir molekul, tam da sinir hatasini yakalayacak yerde.
ok("aspirin Ghose sonucu hesaplanabiliyor",
   FL.ghose_ok(d_asp) in (True, False), str(FL.ghose_ok(d_asp)))

# Eksik tanimlayici: None donmeli, False DEGIL. False "kurali gecmedi"
# demek; None "hesaplanamadi" demek ve ikisi ayri seyler.
ok("eksik tanimlayicida Ghose None donuyor",
   FL.ghose_ok({"MW": 300.0}) is None)
ok("eksik tanimlayicida Muegge None donuyor",
   FL.muegge_ok({"MW": 300.0}) is None)

# ===========================================================================
baslik("4) Muegge ve Ghose gercekten ayirt ediyor mu")
# Cok buyuk ve cok yagli bir molekul: iki kurali da gecmemeli.
d_buyuk = C.descriptors("CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC(=O)OCCCCCCCCCCCCCCCC")
if d_buyuk:
    ok("cok buyuk molekul Ghose'u GECMIYOR", FL.ghose_ok(d_buyuk) is False)
    ok("cok buyuk molekul Muegge'yi GECMIYOR", FL.muegge_ok(d_buyuk) is False)
# Kafein (MW 194): Muegge'nin ALT sinirinin (200) altinda kaliyor, yani
# GECMEMELI. Ilk yazdigimda "geciyor" diye sinadim ve test dustu -- kod
# dogruydu, benim beklentim yanlisti. Alt sinir da bir sinirdir: Muegge
# cok kucuk molekulleri de ilac-disi sayar.
d_kaf = C.descriptors("Cn1cnc2c1c(=O)n(C)c(=O)n2C")
ok("kafein Muegge'yi GECMIYOR (MW 194 < 200 alt sinir)",
   FL.muegge_ok(d_kaf) is False, f"MW={d_kaf['MW']:.0f}")
# Naproksen (MW 230): alt sinirin ustunde, ilac benzeri -> gecmeli.
d_nap = C.descriptors("COc1ccc2cc(ccc2c1)C(C)C(=O)O")
ok("naproksen Muegge'yi geciyor", FL.muegge_ok(d_nap) is True,
   f"MW={d_nap['MW']:.0f}")
ok("naproksen Ghose'u da geciyor", FL.ghose_ok(d_nap) is True,
   str(FL.ghose_ok(d_nap)))

# ===========================================================================
baslik("5) Yapisal uyarilar: 0 ile -1 KARISTIRILMIYOR")
u = C.structural_alerts("CC(=O)Oc1ccccc1C(=O)O")
ok("uc katalog da donuyor", set(u) == {"pains", "brenk", "nih"}, str(set(u)))
ok("NIH katalogu EKLENDI", "nih" in u and u["nih"] >= 0, str(u))
bozuk = C.structural_alerts("bu bir SMILES degil")
ok("okunamayan molekulde -1 donuyor (0 DEGIL)",
   all(v == -1 for v in bozuk.values()), str(bozuk))
ok("fark kodda yaziyor",
   "0 \"uyarı yok\", -1 \"bakılamadı\"" in
   (PROJE / "src" / "common.py").read_text(encoding="utf-8"))

# ===========================================================================
baslik("6) Dogal urun skorlari")
try:
    from rdkit import Chem

    mol = Chem.MolFromSmiles("CC(=O)Oc1ccccc1C(=O)O")
    s = FL.dogal_urun_skorlari(mol)
    ok("SA skoru hesaplaniyor", isinstance(s["sa_skoru"], float), str(s))
    ok("SA skoru 1-10 araliginda", 1.0 <= float(s["sa_skoru"]) <= 10.0,
       str(s["sa_skoru"]))
    ok("NP skoru hesaplaniyor", isinstance(s["np_skoru"], float), str(s))
except ImportError:
    ok("RDKit yok, skor testleri atlandi", True)
ok("molekul None ise None donuyor",
   FL.dogal_urun_skorlari(None) == {"sa_skoru": None, "np_skoru": None})

# ===========================================================================
baslik("7) Etiket ozeti molekul basina GORUNUR")
ozet = FL.etiket_ozeti({"ghose_ok": False, "muegge_ok": True,
                        "pains": 0, "brenk": 2, "nih": -1})
ok("gecmeyen kural yaziliyor", "Ghose:gecmedi" in ozet, ozet)
ok("gecen kural yaziliyor", "Muegge:gecti" in ozet, ozet)
ok("uyari sayisi yaziliyor", "Brenk:2 uyari" in ozet, ozet)
ok("sifir uyari YAZILMIYOR (gurultu olurdu)", "PAINS" not in ozet, ozet)
ok("HESAPLANAMADI (-1) uyari gibi yazilmiyor", "NIH" not in ozet, ozet)

# ===========================================================================
baslik("8) Aşama 2/6/7 baglantilari")
ok("asama 2 filtreler modulunu kullaniyor", "import filtreler as FL" in K_A2)
ok("asama 2 etiketleri her molekule hesapliyor",
   'd["ghose_ok"] = FL.ghose_ok(d)' in K_A2)
ok("asama 2 kunyeyi ozete yaziyor", '"filtre_kunyesi": FL.kaynak_tablosu()' in K_A2)
ok("asama 2 EKLENMEYENLERI de ozete yaziyor",
   '"filtre_eklenmeyenler": FL.EKLENMEYENLER' in K_A2)
ok("asama 6 etiket kolonlarini CSV'ye tasiyor",
   '"ghose_ok"' in K_A6 and '"np_skoru"' in K_A6)
ok("asama 6 etiketleri ADMET merge'inde aliyor",
   '"brenk", "nih", "ghose_ok", "muegge_ok",' in K_A6)
ok("asama 7 etiket kolonunu tabloda gosteriyor",
   '("filtre_etiketleri"' in K_A7)
ok("asama 7 ELEYEN/ETIKETLEYEN ayrimini yaziyor",
   "ELEYEN ve ETİKETLEYEN ayrımı" in K_A7)
ok("asama 7 kaynaklari sitede yaziyor",
   "Filtre eşiklerinin kaynakları" in K_A7)
ok("asama 7 EKLENMEYENLERI de yaziyor", "Bilerek EKLENMEYEN" in K_A7)
# KUSUR (bu oturumda kendi kodumda cikti): eleyen kapiyi filtre
# listesinden turetiyordum ve EGFR sayfasi "eleyen: Veber" diyordu.
# Eleyen kapi KOSUMDAN okunmali.
ok("eleyen kapi KOSUMDAN okunuyor, listeden degil",
   'k.get("kapi_adi") or "—"' in K_A7
   and 'if b.get("eler")]' not in K_A7,
   "EGFR'de eleyen BBB kapisi, Veber degil")
ok("Veber'in kapi bayragi KOSUMA bagli oldugu yazili",
   FL.VEBER["kapi"] is False and "CNS DIŞI" in FL.VEBER.get("kapi_notu", ""))

# ===========================================================================
baslik("9) Eklenmeyenler sebebiyle yazili")
ok("egan eklenmedi ve sebebi yazili", "egan" in FL.EKLENMEYENLER
   and "doğrulanamadı" in FL.EKLENMEYENLER["egan"])
ok("lead-likeness eklenmedi ve sebebi yazili",
   "LogD" in FL.EKLENMEYENLER["lead_likeness"])
ok("rule of 3 eklenmedi ve sebebi yazili",
   "fragman" in FL.EKLENMEYENLER["rule_of_3"].lower())
# 22 Aralik 2026: A22 ve A23 KAPANDI. P-gp ve hERG artik birer egitilmis
# ETIKET modeli (src/admet_modelleri.py). Bu iki denetim silinmedi, TERSINE
# CEVRILDI: artik "acik is" degil, "eklendi ve ETIKET" olduklari sinaniyor.
# Biri onlari sessizce EKLENMEYENLER'e geri koyarsa bu denetimler kalir.
ok("P-gp artik acik is DEGIL", "pgp" not in FL.EKLENMEYENLER)
ok("hERG artik acik is DEGIL", "herg" not in FL.EKLENMEYENLER)
ok("P-gp etiket modeli olarak kayitli",
   "pgp" in FL.ETIKET_MODELLERI and "eleme değil" in FL.ETIKET_MODELLERI["pgp"])
ok("hERG etiket modeli olarak kayitli",
   "herg" in FL.ETIKET_MODELLERI and "eleme değil" in FL.ETIKET_MODELLERI["herg"])
ok("kalan ADMET ailesi 'YOK' diye yazili",
   "YOK" in FL.EKLENMEYENLER["admet_kalan"])

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
