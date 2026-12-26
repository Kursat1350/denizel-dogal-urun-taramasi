#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TEST SEÇİMİ — A69'un regresyon süiti (25 Aralık 2026).

A69: kullanıcı hangi testlerin koşacağını seçebiliyor (ön eleme kapısı,
dokuz ADMET uç noktası, ilaç benzerliği etiketleri).

NE SABİTLİYOR — beşi de bozulursa kullanıcı YANLIŞ okur:

  1. **Varsayılan = bugünkü davranış.** Hiçbir şey seçmeyen kullanıcı için
     tek bir bayrak bile üretilmiyor. Bu süitin en önemli denetimi: biri
     varsayılanı değiştirirse (ör. ADMET'i kapalıya çekerse) bütün
     kullanıcılar haberi olmadan başka bir araç kullanmaya başlardı.
  2. **Kapalı test "temiz" DEĞİLDİR.** Kapatılan uç nokta "KAPATILDI"
     diyor, "uyarı yok" demiyor; ve "kullanıcı kapattı" ile "model tahmin
     edemedi" AYRI sözler.
  3. **ELEYEN TEK ŞEY KAPIDIR.** ADMET ve etiket seçimleri eleme
     maskesine bağlanamaz.
  4. **Seçenek listeleri KAYITTAN üretiliyor**, sayfaya ya da modüle elle
     yazılmıyor; kayda eklenen bir test kendiliğinden seçenek oluyor.
  5. **Beyin kapısı kapalıysa sonuç "beyne geçebilir" iddiası taşımaz**
     (A4) — şerit zorunlu.

Kullanım: python tests/test_testler.py <proje kökü>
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

import testler as T              # noqa: E402
import admet_modelleri as AM     # noqa: E402
import filtreler as FL           # noqa: E402
import config                    # noqa: E402

K_T = (PROJE / "src" / "testler.py").read_text(encoding="utf-8")
K_A2 = (PROJE / "src" / "02_bbb_admet.py").read_text(encoding="utf-8")
K_A6 = (PROJE / "src" / "06_consensus_ranking.py").read_text(encoding="utf-8")
K_A7 = (PROJE / "src" / "07_yayinla.py").read_text(encoding="utf-8")
K_ISCI = (PROJE / "src" / "is_isci.py").read_text(encoding="utf-8")
K_HTML = (PROJE / "docs" / "hesapla.html").read_text(encoding="utf-8")
K_JS = (PROJE / "docs" / "hesapla.js").read_text(encoding="utf-8")
K_BICIM = (PROJE / "sunucu" / "IS_BICIMI.md").read_text(encoding="utf-8")

print("=" * 70)
print("  TEST SECIMI (A69) — kapi, ADMET uc noktalari, ilac benzerligi")
print("=" * 70)

# ===========================================================================
baslik("1) VARSAYILAN = BUGUNKU DAVRANIS (suitin en onemli denetimi)")
V = T.varsayilan()
ok("varsayilan kapi KATALOG (hedefin kendi kapisi)", V["kapi"] == T.KAPI_KATALOG,
   str(V["kapi"]))
ok("varsayilan ADMET 'hepsi' (None), liste DEGIL", V["admet"] is None,
   repr(V["admet"]))
ok("varsayilan ilac benzerligi ACIK", V["ilac_benzerligi"] is True)
ok("varsayilan HICBIR bayrak uretmiyor", T.bayraklar(V) == [], str(T.bayraklar(V)))
ok("secim YOKSA da hicbir bayrak uretilmiyor", T.bayraklar(None) == [])
ok("dogrula(None) = varsayilan", T.dogrula(None) == V)
ok("bos nesne de varsayilana esit", T.dogrula({}) == V)
ok("varsayilanda 'degisen ayar' sayisi 0", T.degisen_ayarlar(V) == [])
ok("varsayilanda kapali ozeti BOS", T.kapali_ozeti(V, True) == [])
# `admet: None` secilince liste GONDERILMIYOR: yarin kayda yeni bir uc
# nokta eklenirse o is de yeni uc noktayi kosturmali.
ok("sayfa hepsi secili iken 'null' gonderiyor (liste degil)",
   "secili.length === hepsi.length ? null : secili" in K_JS)

# ===========================================================================
baslik("2) KAPALI TEST 'TEMIZ' DEGIL")
ok("'KAPATILDI' sozu tek kaynakta", "KAPATILDI = " in K_T)
ok("kapatildi sozu 'kullanici' diyor", "kullanıcı" in T.KAPATILDI)
ok("kapatildi sozu 'uyari yok' DEMIYOR",
   AM.KADEME_UYARI_YOK not in T.KAPATILDI)
# Asama 2: kullanici kapattiysa KAPATILDI, model kosamadiysa 'bakilmadi'.
ok("asama 2 iki sebebi AYRI yaziyor",
   "T.KAPATILDI if _kapali_kullanici" in K_A2 and '"bakilmadi"' in K_A2)
ok("asama 2 kapali uc noktayi bos birakmiyor (kolon olusuyor)",
   'df[f"{_ad}_etiket"] = (T.KAPATILDI' in K_A2)
# Kart: kapatilan uc nokta UYARI sayilmiyor ama TEMIZ de sayilmiyor.
ok("kart 'kapatilan' icin AYRI sayac tutuyor",
   "kapatilan: List[str] = []" in K_A7 and "kapatilan.append" in K_A7)
ok("sayfa da ayni ayrimi yapiyor",
   "kapatildi_sozu" in K_JS and "kapatilan += 1" in K_JS)
_sec = {"kapi": T.KAPI_KATALOG, "admet": ["herg"], "ilac_benzerligi": True}
_oz = T.kapali_ozeti(_sec, False)
# Cumle kademe sozcugunu OLUMSUZLAYARAK kullaniyor ("'uyari yok' DEGIL,
# 'bakilmadi'"): sozcuk metinde GECMELI ama olumsuzlanmis halde. Sozcugu
# `admet_modelleri`den okudugunu da denetliyoruz -- elle yazilsaydi,
# sozcuk degisince cumle eski sozu arardi.
ok("kapali ozeti 'bakilmadi' diyor, kademe sozcugunu OLUMSUZLUYOR",
   any("bakılmadı" in x and f'"{AM.KADEME_UYARI_YOK}" DEĞİL' in x
       for x in _oz), str(_oz))
ok("kademe sozcugu testler.py'ye elle yazilmamis",
   f'"{AM.KADEME_UYARI_YOK}"' not in K_T
   and "_AM.KADEME_UYARI_YOK" in K_T)

# ===========================================================================
baslik("3) ELEYEN TEK SEY KAPI")
# `passed` maskesi YALNIZCA kapidan ve (BBB kapisinda) ML olasiligindan
# kuruluyor. ADMET ya da etiket kolonu maskeye girerse bu denetim kalir.
_pass_satirlari = [l.strip() for l in K_A2.split("\n")
                   if l.strip().startswith("passed = ")]
ok("passed maskesi yalnizca kapidan kuruluyor",
   set(_pass_satirlari) == {"passed = m_rule & m_ml", "passed = m_rule",
                            "passed = ~is_ctrl",
                            'passed = df["pass_mode"].isin(["filtre", "tamamlama"])'},
   str(_pass_satirlari))
for _kol in [u["anahtar"] + "_prob" for u in T.admet_uclari()] + \
            [e["anahtar"] for e in T.ilac_benzerligi_etiketleri()]:
    ok(f"{_kol} eleme maskesine baglanmamis",
       f'passed & df["{_kol}"]' not in K_A2 and f'df["{_kol}"] & passed' not in K_A2)
ok("kapi kolonu yalnizca iki secenek (A69'dan sonra da)",
   'kapi_kolon = ("bbb_rule_ok" if _karsilastirma_mod == T.KAPI_BBB' in K_A2
   and 'else "ilac_benzeri_ok")' in K_A2)
# OLCULEREK BULUNAN KUSUR (25 Aralik 2026): kapi kapaliyken huninin
# "kapi acik olsaydi N kalirdi" sayisi ILAC-BENZERLIGI kolonundan
# hesaplaniyordu. EGFR'de olculdu: gercek kapi (BBB) 26, ilac benzerligi
# 30 -- kullanici kapattigi kapiyi yanlis sayiyla okuyordu.
ok("kapi kapaliyken karsilastirma KATALOGTAKI kapidan",
   "_karsilastirma_mod = (kapi_mod if kapi_eliyor else" in K_A2
   and "T.KAPI_BBB if config.BBB_GEREKLI else T.KAPI_ILAC" in K_A2)
ok("kapi kapaliyken eleyen kolon None yaziliyor",
   '"kapi_kolonu": kapi_kolon if kapi_eliyor else None' in K_A2)
ok("kapi 'yok' ise HICBIR molekul elenmiyor",
   "passed = ~is_ctrl" in K_A2)
ok("kapi 'yok' iken ML BBB olasiligi da elemiyor",
   "if use_ml and kapi_eliyor and kapi_mod == T.KAPI_BBB" in K_A2)
ok("ilac benzerligi kapaliyken ELEYEN kolonlar yine hesaplaniyor",
   "d.update(C.rule_flags(d))" in K_A2
   and K_A2.index("d.update(C.rule_flags(d))")
       < K_A2.index('if ilac_benzerligi:'),
   "rule_flags kosulun DISINDA")
ok("Lipinski/Veber/QED kapatilabilir etiket listesinde DEGIL",
   not {"lipinski", "veber", "qed"} & {
       e["anahtar"] for e in T.ilac_benzerligi_etiketleri()},
   "ikisi kapinin parcasi, QED birlesik skorun kendisi")

# ===========================================================================
baslik("4) SECENEKLER KAYITTAN URETILIYOR (elle yazilmiyor)")
ok("ADMET uc noktalari admet_modelleri'nden",
   [u["anahtar"] for u in T.admet_uclari()] == sorted(AM.HEDEFLER),
   f"{len(AM.HEDEFLER)} uc nokta")
ok("etiketler filtreler.kaynak_tablosu()'ndan",
   {e["anahtar"] for e in T.ilac_benzerligi_etiketleri()}
   <= set(FL.kaynak_tablosu()))
# Sayfanin HTML'inde uc nokta ADI gecmemeli: listeyi JSON'dan kuruyor.
for _ad in ("hERG", "CYP3A4", "Ames", "P-gp"):
    ok(f"'{_ad}' sayfanin HTML'ine elle yazilmamis",
       _ad not in K_HTML.split('<section id="panel-sonuc"')[0],
       "secim listesi JSON'dan kuruluyor")
ok("kapi adlarinin METNI config'te tek yerde",
   "def kapi_adi_modla" in (PROJE / "src" / "config.py").read_text(encoding="utf-8")
   and "config.kapi_adi_modla" in K_T)
ok("testler kaydi sayfa JSON'una giriyor",
   '"testler": TS.kayit()' in
   (PROJE / "src" / "hesapla_hedef_listesi.py").read_text(encoding="utf-8"))

# ===========================================================================
baslik("5) BEYIN KAPISI KAPALIYSA SERIT ZORUNLU (A4)")
ok("CNS hedefte varsayilan kapi BBB", T.uygulanan_kapi(V, True) == T.KAPI_BBB)
ok("CNS olmayan hedefte varsayilan kapi ilac benzerligi",
   T.uygulanan_kapi(V, False) == T.KAPI_ILAC)
ok("CNS hedefte varsayilan iken serit YOK",
   T.beyin_kapisi_kapali_mi(V, True) is False)
ok("CNS hedefte kapi kapaliysa serit VAR",
   T.beyin_kapisi_kapali_mi({"kapi": T.KAPI_YOK}, True) is True)
ok("CNS hedefte ilac benzerligi secilirse serit VAR",
   T.beyin_kapisi_kapali_mi({"kapi": T.KAPI_ILAC}, True) is True)
ok("CNS OLMAYAN hedefte serit YOK (yanlis uyari basilmiyor)",
   T.beyin_kapisi_kapali_mi({"kapi": T.KAPI_YOK}, False) is False)
_oz2 = T.kapali_ozeti({"kapi": T.KAPI_YOK}, True)
ok("serit metni 'beyne gecebilir' iddiasini reddediyor",
   any("beyne geç" in x for x in _oz2), str(_oz2))
ok("asama 7 seridi sekmelerin DISINDA basiyor",
   "__AYAR_SERIDI__" in K_A7
   and K_A7.index("__AYAR_SERIDI__") < K_A7.index('<div class="sekme-grubu"'))
ok("serit bos ayarda HIC uretilmiyor",
   'if not satirlar:\n        return ""' in K_A7)

# ===========================================================================
baslik("6) DOGRULAMA: taninmayan ad SESSIZCE ATILMIYOR")
_u = []
_s = T.dogrula({"admet": ["herg", "kalp_krizi"]}, _u)
ok("taninmayan uc nokta alinmadi", _s["admet"] == ["herg"], str(_s["admet"]))
ok("taninmayan uc nokta SEBEBIYLE yazildi",
   any("kalp_krizi" in x for x in _u), str(_u))
_u = []
T.dogrula({"kapi": "hepsini_ele"}, _u)
ok("taninmayan kapi degeri sebebiyle yazildi", any("hepsini_ele" in x for x in _u))
_u = []
T.dogrula({"bilinmeyen_alan": 1}, _u)
ok("taninmayan ALAN sebebiyle yazildi", any("bilinmeyen_alan" in x for x in _u))
_u = []
_s = T.dogrula({"admet": []}, _u)
ok("hepsi kapaliysa uyari 'uyari yok demek degildir' diyor",
   any("DEĞİLDİR" in x for x in _u), str(_u))
ok("hepsi kapali secimi liste olarak donuyor", _s["admet"] == [])
_u = []
T.dogrula({"ilac_benzerligi": "evet"}, _u)
ok("bool olmayan ilac_benzerligi reddedildi ve yazildi",
   any("true/false" in x for x in _u))
try:
    T.dogrula("kapat hepsini")
    ok("nesne olmayan 'testler' reddediliyor", False)
except ValueError as e:
    ok("nesne olmayan 'testler' reddediliyor", "JSON nesnesi" in str(e))
# Komut satirinda tam tersi: yazim hatasi SESSIZCE gecmemeli, HATA olmali.
try:
    T.admet_secimi_ayristir("kalp")
    ok("komut satirinda yanlis ad HATA veriyor", False)
except ValueError:
    ok("komut satirinda yanlis ad HATA veriyor", True)
ok("eski --no-admet-etiket bayragi 'hicbiri' demek",
   T.admet_secimi_ayristir(None, True) == []
   and T.admet_secimi_ayristir("herg", True) == [],
   "iki bayrak celisirse KAPATAN kazanir")

# ===========================================================================
baslik("7) BAYRAKLAR: secim -> asama 2")
ok("kapi bayragi", T.bayraklar({"kapi": T.KAPI_YOK}) == ["--kapi", "yok"])
ok("ADMET alt kumesi bayragi",
   T.bayraklar({"admet": ["herg", "dili"]}) == ["--admet-uc", "herg,dili"])
ok("ADMET hicbiri bayragi",
   T.bayraklar({"admet": []}) == ["--admet-uc", "yok"])
ok("ilac benzerligi bayragi",
   T.bayraklar({"ilac_benzerligi": False}) == ["--ilac-benzerligi-yok"])
for _b in ("--kapi", "--admet-uc", "--ilac-benzerligi-yok"):
    ok(f"asama 2 '{_b}' bayragini taniyor", f'"{_b}"' in K_A2)
ok("isci bayraklari YALNIZCA asama 2'ye veriyor",
   "elif no == 2:" in K_ISCI and "T.bayraklar(dogrulanan" in K_ISCI)
ok("isci kendi bayrak dizesi kurmuyor",
   "--admet-uc" not in K_ISCI and "--kapi" not in K_ISCI,
   "hepsi testler.bayraklar()'dan")

# ===========================================================================
baslik("8) KOSUMLA BIRLIKTE SAKLANIYOR (eski kosum yeniden yayinlanabilsin)")
ok("asama 2 secimi ozetine yaziyor", '"test_secimi": dict(secim)' in K_A2)
ok("asama 2 UYGULANAN kapi adini yaziyor",
   '"kapi_adi": kapi_adi_uygulanan' in K_A2)
ok("asama 6 kapi adini kosumun ozetinden okuyor",
   "_s2.get('kapi_adi') or config.kapi_adi()" in K_A6)
ok("asama 7 kapi adini kosumun ozetinden okuyor",
   's2.get("kapi_adi") or config.kapi_adi()' in K_A7)
ok("kayit YOKSA 'hicbiri' denmiyor (bilmiyoruz)",
   'if "kapali_ozeti" in s2 else None' in K_A7)
ok("isci secimi ozete yaziyor", '"testler": d.get("testler")' in K_ISCI)
ok("sonuc ekrani kunyesinde satir var",
   "Bu koşumda kapalı olanlar" in K_JS and "Bu koşumda kapalı olanlar" in K_A7)

# ===========================================================================
baslik("9) ARAYUZ: gelismis, varsayilan KAPALI, uyari USTTE")
_form = K_HTML.split('<section id="panel-sonuc"')[0]
ok("gelismis bolum bir 'details'", 'details id="gelismis-testler"' in _form)
ok("gelismis bolum VARSAYILAN KAPALI",
   'details id="gelismis-testler" open' not in _form
   and 'id="gelismis-testler" open' not in _form)
ok("kirmizi uyari kutusu secimin USTUNDE",
   _form.index('id="testler-uyari"') < _form.index('id="kapi-liste"'))
ok("uyari kutusu 'uyari' siniflu (kirmizi)",
   'class="kart uyari" id="testler-uyari"' in _form)
ok("baslikta 'N ayar degistirildi' gostergesi var",
   'id="gelismis-rozet"' in _form and "ayar değiştirildi" in K_JS)
ok("uyarinin METNI sayfada degil, kayitta",
   "kıyaslanamaz" not in _form and "kıyaslanamaz" in K_T)
ok("uyari dort maddeyi de iceriyor", len(T.uyari_maddeleri()) >= 4)
_m = " ".join(T.uyari_maddeleri())
for _parca, _ad in (("sonucunu değiştirir", "sonucu degistirir"),
                    ("DEĞİLDİR", "kapali temiz degil"),
                    ("KIYASLANAMAZ", "kiyaslanamaz"),
                    ("beyne geçebilir", "beyin kapisi")):
    ok(f"uyari maddesi: {_ad}", _parca in _m)
ok("'Ne olacak?' kutusu secimi yansitiyor",
   "const t_secim = testler_degeri();" in K_JS
   and "uygulanan_kapi" in K_JS)
ok("kapi kapaliyken 'oran' cumlesi kullanilmiyor",
   'Kapı kapalı olduğu için' in K_JS)
ok("eski JSON ile bolum HIC gosterilmiyor",
   'bolum.classList.add("gizli")' in K_JS)

# ===========================================================================
baslik("10) ASAMA 7'NIN URETTIGI HTML (fonksiyonu CAGIRARAK, iddia degil)")
import importlib.util as _iu  # noqa: E402
_spec7 = _iu.spec_from_file_location("y7a69", PROJE / "src" / "07_yayinla.py")
_y7 = _iu.module_from_spec(_spec7)
_spec7.loader.exec_module(_y7)

# Kayit YOK (eski kosum): serit de satir da CIKMIYOR.
ok("kayit yoksa serit uretilmiyor", _y7.ayar_seridi({}) == "")
ok("kayit yoksa kunye satiri da yok", _y7._test_secimi_metni({}) is None)
# Kayit VAR, hicbir sey kapali degil: serit yok ama kunye "hicbiri" diyor.
_k_bos = {"test_secimi": T.varsayilan(), "test_kapali_ozeti": []}
ok("hicbir sey kapali degilse serit yok", _y7.ayar_seridi(_k_bos) == "")
ok("hicbir sey kapali degilse kunye 'hicbiri' diyor",
   "hiçbiri" in (_y7._test_secimi_metni(_k_bos) or ""))
# Kapali VAR: serit cikiyor ve dort seyi birden soyluyor.
_sec_k = {"kapi": T.KAPI_YOK, "admet": [], "ilac_benzerligi": False}
_k_dolu = {"test_secimi": _sec_k,
           "test_kapali_ozeti": T.kapali_ozeti(_sec_k, True)}
_serit = _y7.ayar_seridi(_k_dolu)
ok("serit uretildi ve uyari sinifinda", 'class="uyari"' in _serit)
ok("serit 'varsayilan ayarlarla yapilmadi' diyor",
   "varsayılan ayarlarla" in _serit)
ok("serit 'kiyaslanamaz' diyor", "kıyaslanamaz" in _serit)
ok("serit 'temiz demek degildir' diyor", "demek değildir" in _serit)
ok("serit beyin kapisini soyluyor", "beyne geç" in _serit)
ok("serit kapali uc noktalari sayiyor", "ADMET" in _serit)

# ===========================================================================
baslik("11) ISCININ DOGRULAMASI (fonksiyonu CAGIRARAK)")
# Alanin kendisi burada sinaniyor: tests/test_is_kuyrugu.py is bicimini
# denetliyor ama `testler` alanina bakmiyor.
try:
    import is_isci as W  # noqa: E402
    _temel = {"surum": 1, "hedef": "egfr",
              "ligandlar": [{"ad": "a", "smiles": "CCO"}]}
    def _dog(ek):
        # rdkit_ile=False: bu suit molekul kimyasini degil ALAN dogrulamasini
        # sinar; rdkit kurulu olmayan bir ortamda da kosmali.
        return W.girdiyi_dogrula(dict(_temel, **ek), ["egfr"], rdkit_ile=False)

    _d = _dog({"testler": {"kapi": "yok"}})
    ok("isci secimi aliyor", _d["testler"]["kapi"] == T.KAPI_YOK)
    ok("isci secimden bayrak kuruyor",
       T.bayraklar(_d["testler"]) == ["--kapi", "yok"])
    # BOZUK alan ISI DUSURMUYOR: alan atiliyor, is kosuyor, sebebi yaziliyor.
    _d2 = _dog({"testler": "hepsini kapat"})
    ok("bozuk 'testler' ISI dusurmuyor, ALANI dusuruyor",
       _d2["testler"] == T.varsayilan() and _d2["hedef"] == "egfr",
       "alan yok sayildi, kosum VARSAYILAN ayarlarla yapiliyor")
    ok("bozuk alan SESSIZCE dusurulmuyor (sebebi yaziliyor)",
       any("'testler' alani okunamadi" in u for u in _d2.get("uyarilar", [])),
       str([u[:60] for u in _d2.get("uyarilar", [])])[:120])
    # Alan HIC YOKSA (eski sayfa): varsayilan, yani bugunku davranis.
    _d3 = _dog({})
    ok("alan yoksa hicbir bayrak uretilmiyor",
       T.bayraklar(_d3.get("testler")) == [])
except ModuleNotFoundError as _e:  # pragma: no cover
    ok("is_isci ice aktarilabiliyor", False, repr(_e))

# ===========================================================================
baslik("12) 'NE OLACAK?' KUTUSU KENDINI TEKRARLAMIYOR (tarayicida olculdu)")
# 25 Aralik 2026, yerel sunucuda olculdu: kutuda "Elenmemis olmak 'uygun'
# demek degildir" cumlesi IKI KEZ, "kiyaslanamaz" sozu IKI KEZ cikiyordu.
# Sebep: ayni metin hem kayitta hem sayfada elle yaziliydi.
_yok = T.KAPI_SECENEKLERI[T.KAPI_YOK]
ok("'elenmemis olmak' cumlesi YALNIZCA kayitta",
   "Elenmemiş olmak" in (_yok["ne_yapar"] + _yok["sinir"])
   and K_JS.count("Elenmemiş olmak") <= 1,
   f"hesapla.js'te {K_JS.count('Elenmemiş olmak')} kez")
ok("'kiyaslanamaz' sozu kapi secenegine YAZILMAMIS",
   "kıyaslanamaz" not in (_yok["ne_yapar"] + _yok["sinir"]),
   "uyarinin 3. maddesinde ve sayfanin tek cumlesinde duruyor")
ok("kapi kutusu metinleri kayittan okuyor",
   "_k.ne_yapar" in K_JS and "kapi_sec_kaydi" in K_JS)
# A72/2: metin artik `T("anahtar", ...)` ile yaziliyor, yani satir
# kirilimlari degisti. Bu denetim eskiden iki satirin YAN YANA yazilisini
# sabitliyordu -- niyeti degil BICIMI olcuyordu. Niyet: etiketler
# KAPALIYKEN kutu "hesaplanir" DEMEMELI, "KAPATILDI" demeli.
_kapali_anahtar = '"neolacak.kayipsiz-kapali"'
_acik_anahtar = '"neolacak.kayipsiz"'
ok("etiketler kapaliyken AYRI bir metin yaziliyor",
   _kapali_anahtar in K_JS and _acik_anahtar in K_JS)
# Pencere O CAGRININ sonunda kesiliyor: sabit uzunluk alsaydik komsu
# `else` dalina tasardi ve oradaki "hesaplanır" bu denetimi yaniltirdi
# (olculdu).
_i = K_JS.find(_kapali_anahtar)
_son = K_JS.find('"));', _i) if _i >= 0 else -1
_kapali_metin = K_JS[_i:_son] if (_i >= 0 and _son > _i) else ""
ok("etiketler kapaliyken 'hesaplanir' denmiyor",
   "KAPATILDI" in _kapali_metin and "hesaplanır" not in _kapali_metin)
ok("etiket adlari kutuya elle yazilmiyor",
   "testler_kaydi.ilac_benzerligi_etiketleri.map" in K_JS)

# ===========================================================================
baslik("13) IS BICIMI BELGESI")
ok("`testler` alani belgede", "`testler`" in K_BICIM)
ok("izin listesi belgede", "ilac_benzerligi" in K_BICIM and "`yok`" in K_BICIM)
ok("surumun neden artmadigi yazili",
   "Sürüm neden artmadı" in K_BICIM or "Sürüm neden artmadı:" in K_BICIM)
ok("eleyen tek seyin kapi oldugu belgede",
   "ELEYEN TEK ŞEY KAPIDIR" in K_BICIM)

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
