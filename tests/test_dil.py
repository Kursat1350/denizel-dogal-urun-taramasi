#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_dil.py — SİTENİN İKİNCİ DİLİ: İNGİLİZCE (A72).

argv[1] = proje kökü

Ne denetleniyor:
  * TR ve EN anahtar kümeleri BİREBİR aynı mı. Eksik çeviri sayfada
    boşluk ya da anahtar adı olarak görünmemeli (A72 test önerisi a).
  * Parçalı metinlerde KORUNAN FORM KUTULARI iki dilde de aynı yerde mi.
    Kayarsa İngilizce sayfada onay kutusu kaybolur ya da iki kez çıkar.
  * İngilizce sözlükte Türkçe harf ya da ham HTML varlığı kalmış mı.
    Varlık `textContent` ile harfi harfine görünürdü.
  * Dil seçimi ADRESE yazılmıyor mu. Adresin "#" kısmı eşleştirme
    dizesini (şifre anahtarını) taşıyor; oraya dil yazılsa dize bozulur
    (A72 tasarım notu 2, A71 madde 6-iii).
  * Dil dosyaları ORTAK DOSYALAR listesinde mi. Değilse kullanıcının
    indirdiği sonuç zip'i diskten açılınca dil düğmesi çalışmaz
    (A72 test önerisi d).
  * Sayfa dil dosyalarını yüklüyor mu ve sözlük mekanizmadan ÖNCE mi.
  * Karşılığı olmayan metin SESSİZCE Türkçe gösterilmiyor mu: yanında
    "(Türkçe)" işareti olmalı.
  * Çevirinin KAPSAMI sayfada yazılı mı: bugün betiklerin ürettiği metin
    çevrilmedi ve bunu söylemek gerekiyor (kusur 31 ailesi).
  * Bilimsel terimler çevrilmemiş mi (ADMET, Lipinski, hERG...).
  * Sayılar ve eşikler iki dilde aynı mı.
"""
import json
import os
import re
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()
os.environ["GBM_ROOT"] = str(KOK)

gecti = basarisiz = 0


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    if kosul:
        gecti += 1
        print(f"  [OK]   {ad}")
    else:
        basarisiz += 1
        print(f"  [HATA] {ad}  {ek}")


def baslik(s):
    print("\n" + s)
    print("-" * min(len(s), 70))


SAYFA = (KOK / "docs" / "hesapla.html").read_text(encoding="utf-8")
DIL_JS = (KOK / "docs" / "dil.js").read_text(encoding="utf-8")
EN_JS = (KOK / "docs" / "dil-en.js").read_text(encoding="utf-8")
TEMA_JS = (KOK / "docs" / "tema.js").read_text(encoding="utf-8")
SEKME_JS = (KOK / "docs" / "sekme.js").read_text(encoding="utf-8")
# `ceviri/` altinda, `docs/` altinda DEGIL: `docs/` yayinlanan sitenin
# kendisi ve bu dosyayi sayfa okumuyor.
KAYNAK = json.loads(
    (KOK / "ceviri" / "dil-kaynak.json").read_text(encoding="utf-8"))

# `dil-en.js` yalnizca veri: `window.OnkoDilEN = {...};` govdesini JSON
# olarak okuyoruz. JavaScript calistirmiyoruz -- test icin gerekmiyor.
_m = re.search(r"window\.OnkoDilEN\s*=\s*(\{[\s\S]*\});\s*$", EN_JS)
EN = json.loads(_m.group(1)) if _m else {}


def duz(deger):
    """Bir sözlük değerinin bütün metnini tek dizede topla."""
    if isinstance(deger, str):
        return deger
    parcalar = []
    for p in deger:
        if isinstance(p, str):
            parcalar.append(p)
        elif isinstance(p, dict):
            for a, v in p.items():
                if a != "x":
                    parcalar.append(str(v))
    return " ".join(parcalar)


def kutu_yerleri(deger):
    """Parçalı değerdeki korunan form kutularının sırası."""
    if not isinstance(deger, list):
        return []
    return [p["x"] for p in deger if isinstance(p, dict) and "x" in p]


# A72 ikinci tur: sözlükte artık İKİ KAYNAKTAN anahtar var.
#  * sayfanın HTML'inden gelenler (`ceviri/dil-kaynak.json`),
#  * betiğin ÜRETTİĞİ metinler (`hesapla.js` içindeki `T(...)` çağrıları).
# İkisini ayırmazsak "fazla anahtar" denetimi betik anahtarlarını yanlışlıkla
# fazlalık sayar.
# A72/2 dorduncu dilim: metin yazan dosya ARTIK BIR TANE DEGIL. Yardimci
# dosyalar da `T()` kullaniyor; yalnizca `hesapla.js`e baksaydik onlarin
# anahtarlari "sahipsiz ceviri" sayilirdi.
BETIK_DOSYALARI = ("hesapla.js", "poz-bolum.js", "hesapla-hedef.js",
                   "hesapla-dosya.js", "hesapla-sifre.js",
                   "hesapla-sonuc.js", "hesapla-poz.js")
H_JS = "\n".join((KOK / "docs" / d).read_text(encoding="utf-8")
                 for d in BETIK_DOSYALARI)
# Yorumları ÇIKAR: yardımcının açıklamasında örnek olarak
# `T("anahtar", "Türkçesi")` yazıyor; o bir çağrı değil.
_kod = re.sub(r"/\*.*?\*/", "", H_JS, flags=re.S)
_kod = "\n".join(l for l in _kod.split("\n")
                 if not l.lstrip().startswith("//"))
BETIK_ANAHTAR = set(re.findall(r'T\(\s*"([^"]+)"', _kod))

# ===========================================================================
baslik("1) İKİ SÖZLÜK BİREBİR EŞLEŞİYOR MU")
ko("Türkçe kaynak okundu", len(KAYNAK) > 100, f"{len(KAYNAK)} anahtar")
ko("İngilizce sözlük okundu", len(EN) > 100, f"{len(EN)} anahtar")
_tumu = set(KAYNAK) | BETIK_ANAHTAR
_eksik = sorted(_tumu - set(EN))
_fazla = sorted(set(EN) - _tumu)
ko("İngilizcede EKSİK anahtar yok", not _eksik, str(_eksik[:5]))
ko("İngilizcede FAZLA anahtar yok (sahipsiz çeviri)",
   not _fazla, str(_fazla[:5]))
ko("anahtar sayıları eşit", len(_tumu) == len(EN),
   f"sayfa {len(KAYNAK)} + betik {len(BETIK_ANAHTAR)} = {len(_tumu)} "
   f"/ EN {len(EN)}")

# ===========================================================================
baslik("2) FORM KUTULARI iki dilde AYNI YERDE")
# Kayarsa Ingilizce sayfada onay kutusu kaybolur ya da iki kez cikar.
_kayan = [k for k in KAYNAK
          if k in EN and kutu_yerleri(KAYNAK[k]) != kutu_yerleri(EN[k])]
ko("korunan kutuların sırası tutuyor", not _kayan, str(_kayan[:5]))
_kutulu = [k for k in KAYNAK if kutu_yerleri(KAYNAK[k])]
ko("kutu koruyan anahtar VAR (denetim boşa çalışmıyor)",
   len(_kutulu) >= 10, f"{len(_kutulu)} anahtar")

# ===========================================================================
baslik("3) İNGİLİZCE SÖZLÜK TEMİZ Mİ")
_tr_harf = set("çğışÇĞİŞ")
# Bir anahtarda Türkçe harf KALMAK ZORUNDA: `paket.satirlar-yok` sonuç
# paketindeki alanın ADINI yazıyor ("satırlar"). O bir cümle değil, veri
# dosyasındaki gerçek alan adı; çevirmek okuyucuyu olmayan bir alana
# yönlendirirdi.
VERI_ADI_TASIYAN = {"paket.satirlar-yok"}
_turkceli = [k for k, v in EN.items()
             if k not in VERI_ADI_TASIYAN
             and any(c in _tr_harf for c in duz(v))]
ko("İngilizcede Türkçe harf kalmamış (veri alan adları hariç)",
   not _turkceli, str(_turkceli[:5]))
ko("ayrıcalıklı anahtar gerçekten alan adı taşıyor",
   all('"satırlar"' in EN[k] for k in VERI_ADI_TASIYAN if k in EN))
_varlik = [k for k, v in EN.items()
           if re.search(r"&[a-zA-Z]+;|&#\d+;", duz(v))]
ko("ham HTML varlığı yok (textContent harfi harfine gösterirdi)",
   not _varlik, str(_varlik[:5]))
_bos = [k for k, v in EN.items() if not duz(v).strip()]
ko("boş çeviri yok", not _bos, str(_bos[:5]))

# ===========================================================================
baslik("4) BİLİMSEL TERİMLER ÇEVRİLMEMİŞ (A72 tasarım notu 4)")
TERIMLER = ("ADMET", "Lipinski", "Veber", "hERG", "RDKit", "ChEMBL",
            "PDB", "SMILES", "SDF", "Vina", "GNINA", "CMNPD",
            "redocking", "ROC-AUC", "AES-256-GCM")
_tum_tr = " ".join(duz(v) for v in KAYNAK.values())
_tum_en = " ".join(duz(v) for v in EN.values())
for _t in TERIMLER:
    if _t.lower() not in _tum_tr.lower():
        continue
    ko(f"  {_t} İngilizcede de duruyor", _t.lower() in _tum_en.lower())

# ===========================================================================
baslik("5) SAYILAR VE EŞİKLER AYNEN KALIYOR")
# Bu projenin kurali: sayi uydurulmaz, degistirilmez. Ceviride bir
# sayinin kaybolmasi ya da degismesi, olcumu degistirmek demektir.
_sayi = re.compile(r"\d+(?:[.,]\d+)?")
_bozuk = []
for _k in KAYNAK:
    if _k not in EN:
        continue
    # Turkce ondalik virgul, Ingilizce nokta olabilir: ikisini de
    # noktaya cevirip karsilastiriyoruz.
    _a = sorted(x.replace(",", ".") for x in _sayi.findall(duz(KAYNAK[_k])))
    _b = sorted(x.replace(",", ".") for x in _sayi.findall(duz(EN[_k])))
    if _a != _b:
        _bozuk.append((_k, _a, _b))
ko("her anahtarda sayılar birebir aynı", not _bozuk,
   str(_bozuk[:3]))

# ===========================================================================
baslik("6) DÜRÜSTLÜK: ölçülmedi / ölçüldü ayrımı korunuyor")
# "olculmedi" ile "olculdu, temiz" ayri seylerdir; ceviride birbirine
# karismasi, bu araci yanlis gosterir.
_olcumsuz_tr = [k for k in KAYNAK
                if re.search(r"ölçülmedi|denenmedi|ÖLÇÜLMEDİ|ölçülmeyen",
                             duz(KAYNAK[k]))]
ko("Türkçede 'ölçülmedi' geçen anahtar var", len(_olcumsuz_tr) >= 5,
   f"{len(_olcumsuz_tr)} anahtar")
_kayip = [k for k in _olcumsuz_tr
          if k in EN and not re.search(
              r"not (?:be )?measured|never (?:been )?measured|"
              r"never (?:been )?tried|not been measured|"
              r"has never|was never|do(?:es)? not know",
              duz(EN[k]), re.I)]
ko("hepsinin İngilizcesinde de olumsuzluk duruyor", not _kayip,
   str(_kayip[:5]))

# ===========================================================================
baslik("7) EKSİK ÇEVİRİ SESSİZCE TÜRKÇE GÖSTERİLMİYOR")
ko("karşılığı olmayan metne işaret ekleniyor",
   'ISARET = " (Türkçe)"' in DIL_JS)
ko("işaret düz metinde kullanılıyor", "tr + ISARET" in DIL_JS)
ko("işaret parçalı metinde de kullanılıyor",
   "createTextNode(ISARET)" in DIL_JS)
ko("betiklerin metni için de aynı kural", "turkcesi + ISARET" in DIL_JS)
ko("eksikler sayılıyor ve bildiriliyor",
   "eksikler.push" in DIL_JS and "eksik: eksikler.length" in DIL_JS)

# ===========================================================================
baslik("8) ÇEVİRİNİN KAPSAMI SAYFADA YAZILI (kusur 31 ailesi)")
ko("kapsam kutusu HTML'de", 'id="dil-eksik"' in SAYFA)
ko("kutu varsayılan GİZLİ", 'id="dil-eksik"' in SAYFA
   and 'class="kart uyari gizli" id="dil-eksik"' in SAYFA)
ko("kutuyu dil.js dolduruyor", "kapsam_notunu_yenile" in DIL_JS)
ko("çevrilmeyen parçalar TEK TEK sayılıyor", "KAPSAM_DISI" in DIL_JS)
# A72/2: "step list" ve "What will happen?" ARTIK cevrildi, bu yuzden
# kapsam notundan cikti. Notun dogru olmasi demek, cevrilmemis olani
# saymasi demek -- cevrilmisi saymaya devam etseydi not YANLIS olurdu.
for _p in ("worker sentence this page does not know", "result package"):
    ko(f"  kapsam dışı yazılı: {_p}", _p in DIL_JS)
ko("kutu yalnızca İngilizce kipte görünüyor",
   'if (dil !== "en")' in DIL_JS)

# ===========================================================================
baslik("9) DİL ADRESE YAZILMIYOR (eşleştirme dizesi bozulmasın)")
# Adresin "#" kismi sifre anahtarini tasiyor.
for _ad, _kaynak in (("dil.js", DIL_JS), ("tema.js", TEMA_JS),
                     ("sekme.js", SEKME_JS)):
    ko(f"  {_ad}: location.hash'e yazmıyor",
       not re.search(r"location\.hash\s*=|hash\s*=\s*[\"']", _kaynak))
    ko(f"  {_ad}: history'ye yazmıyor",
       "pushState" not in _kaynak and "replaceState" not in _kaynak)
ko("dil yalnızca localStorage'da", 'localStorage.setItem(ANAHTAR' in DIL_JS)
ko("saklanamıyorsa çökmüyor", "catch (e)" in DIL_JS)

# ===========================================================================
baslik("10) ÇEVRİMDIŞI ÇALIŞIR MI (indirilen sonuç zip'i)")
YAYIN = (KOK / "src" / "07_yayinla.py").read_text(encoding="utf-8")
_m2 = re.search(r"ORTAK_DOSYALAR = \(([^)]*)\)", YAYIN)
_ortak = _m2.group(1) if _m2 else ""
ko("dil.js ORTAK dosyalarda", '"dil.js"' in _ortak, _ortak)
ko("dil-en.js ORTAK dosyalarda", '"dil-en.js"' in _ortak, _ortak)
ko("betikler KLASİK (modül değil): file:// ile de çalışır",
   "import " not in DIL_JS.split("*/")[-1]
   and "export " not in DIL_JS)
ko("sayfa dil dosyalarını yüklüyor",
   'src="dil.js"' in SAYFA and 'src="dil-en.js"' in SAYFA)
ko("SÖZLÜK mekanizmadan ÖNCE yükleniyor",
   SAYFA.index('src="dil-en.js"') < SAYFA.index('src="dil.js"'),
   "sonra olsaydı ilk çeviride sözlük bulunamaz, her metin eksik sayılırdı")
ko("dil.js ERTELENMEDEN (defer yok): <html lang> çizimden önce",
   'src="dil.js" defer' not in SAYFA)
# 27 Aralık 2026: sözlükler ERTELENDİ. Ölçüm: ertelenmemişken
# `hesapla.html`de yedi dosya sayfanın ilk boyanmasını engelliyordu ve
# zincir 671 ms'de bitiyordu; sözlükler engelleyenlerin en büyüğüydü.
# Mekanizma değil, YALNIZCA VERİ oldukları için ertelenebiliyorlar:
# `sozluk()` onları çeviri anında okuyor, çeviri de `DOMContentLoaded`te
# yapılıyor ve ertelenen betikler ondan ÖNCE çalışıyor.
for _sz in ("dil-en.js", "dil-en-katalog.js", "dil-en-sayfa.js"):
    ko(f"{_sz} ERTELENMİŞ (defer): ilk boyamayı bekletmesin",
       f'src="{_sz}" defer' in SAYFA,
       "sözlük yalnızca VERİ; çeviri zaten sayfa kurulunca yapılıyor")
# Üreticiler de ertelenmiş etiket yazmalı, yoksa ilk koşumda kazanç
# sessizce kaybolur. `src="..."` içindeki yol önekiyle (`{onek}`) birlikte
# eşleşiyor: alt klasördeki sayfada "../dil-en.js" yazılıyor.
for _dosya in ("src/kapak.py", "src/07_yayinla.py", "src/site_seridi.py",
               "src/sayfa_dili.py", "docs/hesapla.html"):
    _m = (KOK / _dosya).read_text(encoding="utf-8")
    _engelleyen = [t for t in re.findall(r"<script [^>]*>", _m)
                   if re.search(r'src="[^"]*dil-en[^"]*\.js"', t)
                   and "defer" not in t]
    ko(f"{_dosya}: bütün sözlük etiketleri ERTELENMİŞ",
       not _engelleyen, _engelleyen)
# İlk açılışta Türkçe için sayfa GEZİLMİYOR (27 Aralık 2026): HTML zaten
# Türkçe, her ögeye aynı yazıyı geri koymak sayfanın açılışını geciktiren
# boş bir işti (`sonuclar.html`de 2229 öge, ölçülen 42 ms).
ko("ilk açılışta Türkçe gezinti atlanıyor",
   '_uygulandi = false' in DIL_JS
   and 'var atla = dil === "tr" && !_uygulandi;' in DIL_JS)
ko("atlama YALNIZCA ilk koşumda: Türkçeye dönüşte sayfa geziliyor",
   '_uygulandi = true;' in DIL_JS
   and DIL_JS.index('var atla = dil === "tr" && !_uygulandi;')
       < DIL_JS.index("_uygulandi = true;"),
   "ikinci kez 'tr' gelince metin GERİ KONMALI, yoksa İngilizce kalırdı")

# ===========================================================================
baslik("11) İLK AÇILIŞ DİLİ: tarayıcıya göre (Arat'ın kararı)")
ko("tarayıcı dili okunuyor", "navigator.languages" in DIL_JS)
ko("Türkçe VARSAYILAN (tanımadığı dilde Türkçe)",
   'return "tr";' in DIL_JS)
ko("tercih SIRASI gözetiliyor", "SIRA ÖNEMLİ" in DIL_JS)
ko("saklanan seçim tarayıcı dilinden ÖNCE geliyor",
   DIL_JS.index("getItem(ANAHTAR)") < DIL_JS.index("return tarayici_dili()"))

# ===========================================================================
baslik("12) SAYFADAKİ HER TÜRKÇE BLOĞUN ANAHTARI VAR")
_anahtarli = len(re.findall(r'data-dil="', SAYFA))
ko("sayfadaki anahtar sayısı kaynakla aynı", _anahtarli == len(KAYNAK),
   f"sayfa {_anahtarli} / kaynak {len(KAYNAK)}")
_sayfadaki = set(re.findall(r'data-dil="([^"]+)"', SAYFA))
ko("sayfadaki her anahtar sözlükte var",
   not (_sayfadaki - set(EN)), str(sorted(_sayfadaki - set(EN))[:5]))
# Betik anahtarlari sayfanin HTML'inde DURMAZ: onlari `hesapla.js` yaziyor.
_sahipsiz = sorted(set(EN) - _sayfadaki - BETIK_ANAHTAR)
ko("sözlükteki her anahtarın bir sahibi var (sayfa ya da betik)",
   not _sahipsiz, str(_sahipsiz[:5]))

# ===========================================================================
baslik("13) SEKME ADLARI: görünen ad çevriliyor, KİMLİK Türkçe kalıyor")
# `data-sekme` ayni zamanda sekmenin kimligi: `ac()` onunla buluyor,
# rozetler onunla saklaniyor. Cevrilseydi dil degisince acik sekme
# kaybolur, rozet baska bir ada yazilirdi.
ko("İngilizce sekme adı ayrı öznitelikte", "data-sekme-en" in SAYFA)
ko("sekme.js görünen adı ayırıyor", "gosterilen_ad" in SEKME_JS)
ko("kimlik olarak hâlâ data-sekme kullanılıyor",
   'getAttribute("data-sekme")' in SEKME_JS
   and "g.rozetler[baslik]" in SEKME_JS)
ko("dil değişince sekme yazıları yenileniyor",
   'addEventListener("onko-dil"' in SEKME_JS)
ko("İngilizce adı olmayan sekme Türkçe kalıyor (üretilen sayfalar)",
   "return baslik;" in SEKME_JS)
_sekme_tr = set(re.findall(r'data-sekme="([^"]+)"', SAYFA))
_sekme_en = len(re.findall(r'data-sekme-en="', SAYFA))
ko("her sekmenin İngilizcesi var", _sekme_en == len(_sekme_tr),
   f"TR {len(_sekme_tr)} / EN {_sekme_en}")

# ===========================================================================
baslik("14) SEÇİCİLERİN KENDİ YAZILARI DA ÇEVRİLİYOR")
ko("dil seçicinin etiketi iki dilde", "SECICI_YAZISI" in DIL_JS
   and "Language:" in DIL_JS)
ko("tema seçicinin etiketi iki dilde", '"Theme:"' in TEMA_JS)
ko("tema adlarının İngilizcesi var", '"High contrast"' in TEMA_JS)
ko("tema adları tema.js'te kalıyor (tek kaynak, test_tema.py eşliyor)",
   "High contrast" not in EN_JS)
ko("dil.js yoksa tema seçici Türkçe çalışmaya devam eder",
   "window.OnkoDil &&" in TEMA_JS)

# ===========================================================================
baslik("15) SAYFAYA HAM HTML YAZILMIYOR")
for _ad, _k in (("dil.js", DIL_JS), ("dil-en.js", EN_JS),
                ("tema.js", TEMA_JS), ("sekme.js", SEKME_JS)):
    ko(f"  {_ad}: temiz",
       "innerHTML" not in _k and "outerHTML" not in _k
       and "insertAdjacentHTML" not in _k and "eval(" not in _k)

# ===========================================================================
baslik("16) ANAHTAR ÜRETİCİSİ TEKRAR KOŞTURULABİLİR")
URETICI = (KOK / "src" / "dil_anahtarlari.py").read_text(encoding="utf-8")
ko("üretici var", len(URETICI) > 1000)
ko("çeviri kaynağı docs/ İÇİNDE DEĞİL (site yayınlanıyor)",
   not (KOK / "docs" / "dil-kaynak.json").exists()
   and (KOK / "ceviri" / "dil-kaynak.json").is_file())
ko("var olan anahtara DOKUNMUYOR", 'if b["vardi"]:' in URETICI)
ko("anahtar metinden türetilmiyor (metin değişince kaymasın)",
   "Metinden TÜRETİLMİYOR" in URETICI or "TÜRETİLMİYOR" in URETICI)
ko("form kutuları korunuyor", "KONTROL_ETIKET" in URETICI)

# ===========================================================================
baslik("17) BETIGIN URETTIGI METIN (A72 ikinci tur)")
# `hesapla.js`in ekrana yazdigi metinler sayfanin HTML'inde durmuyor, yani
# `dil.js` onlara ulasamaz. Her biri `T("anahtar", "Turkcesi")` ile yaziliyor.
# A72/2 dorduncu dilim: `T()` ARTIK kendi dosyasinda. Yardimci dosyalar
# da onu kullaniyor; `hesapla.js`ten almalari DAIRESEL bagimlilik olurdu.
T_JS = (KOK / "docs" / "dil-metin.js").read_text(encoding="utf-8")
ko("T() yardimcisi kendi dosyasinda",
   "export function T(anahtar, tr, degerler)" in T_JS)
ko("T() hesapla.js'te KALMAMIS (tek kaynak)",
   "function T(anahtar, tr, degerler)"
   not in (KOK / "docs" / "hesapla.js").read_text(encoding="utf-8"))
ko("Turkcesi de kodda duruyor (eksik ceviri metni YOK ETMESIN)",
   "SESSİZCE KAYBOLMASIN" in T_JS)
# Bu dosyayi alan moduller TESTLERDE Node'da kosuyor; orada `window`
# TANIMSIZDIR. Yalnizca `window.OnkoDil` diye bakmak testleri
# "window is not defined" ile dusururdu (olculdu).
ko("T() tarayici DISINDA da calisiyor",
   'typeof window !== "undefined"' in T_JS)
# Metin yazan her dosya yardimciyi ALMALI; almazsa `T` tanimsiz olur ve
# o dosyanin ekranlari calismaz.
for _d in BETIK_DOSYALARI:
    _icerik = (KOK / "docs" / _d).read_text(encoding="utf-8")
    if 'T("' not in _icerik:
        continue
    ko(f"  {_d} ceviri yardimcisini aliyor",
       'from "./dil-metin.js"' in _icerik)
ko("dil degisince yeniden ciziliyor",
   'addEventListener("onko-dil"' in H_JS and "ne_olacak_yenile()" in H_JS)

_t_anahtar = BETIK_ANAHTAR
ko("T() cagrilari bulundu", len(_t_anahtar) >= 25, str(len(_t_anahtar)))
_eksik_en = sorted(k for k in _t_anahtar if k not in EN)
ko("her T() anahtarinin INGILIZCESI var", not _eksik_en,
   ", ".join(_eksik_en[:5]) if _eksik_en else "eksik yok")

# `{ad}` yerleri: Ingilizcede olup kodda hic gecmeyen bir yer tutucu,
# ekranda HAM `{ad}` olarak gorunurdu.
_kotu = []
for _k in sorted(_t_anahtar):
    for _y in set(re.findall(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", EN.get(_k, ""))):
        if ("{" + _y + "}") not in _kod:
            _kotu.append(_k + " -> {" + _y + "}")
ko("Ingilizcedeki her {yer-tutucu} kodda da var",
   not _kotu, ", ".join(_kotu[:4]) if _kotu else "hepsi eslesiyor")

# Sekme KIMLIGI cevrilmemeli: cevrilseydi dil degisince acik sekme
# kaybolur, rozet baska bir ada yazilirdi.
for _kimlik in ('"Sonuçlar"', '"Gelişmiş"'):
    ko(f"sekme kimligi {_kimlik} T() ile SARILMAMIS",
       f"T({_kimlik}" not in H_JS)
# Adim adi KARSILASTIRMASI da cevrilmemeli.
ko("adim adi karsilastirmasi cevrilmemis",
   'String(x.kisa) === "Yerleştirme"' in H_JS)

# Yuklenirken BIR KEZ kurulan sabit, dili DONDURUR: `T()` o anda
# calisir ve dil sonradan degisince metin eski dilde kalir. `DURUM_METNI`
# bu yuzden islev yapildi (olculdu).
ko("durum metinleri SABIT nesnede degil, islevde",
   "DURUM_METNI" not in H_JS and "function durum_metni(durum)" in H_JS)

# Dil degisince kutular yeniden kuruluyor; kuran islevler radyo/kutu da
# yarattigi icin KULLANICININ SECIMI once kopyalanip sonra geri konuyor.
# Sessizce sifirlanan bir ayar en kotusu olurdu.
ko("dil degisince kullanicinin secimi KORUNUYOR",
   "const onceki = { ...ek_analiz_secim };" in H_JS
   and "ek_analiz_secim[anahtar] = deger;" in H_JS)
ko("kapi/ADMET kutusu dil degisince BASTAN KURULMUYOR",
   "function ib_kapsamini_yaz()" in H_JS
   and "ib_kapsamini_yaz();" in H_JS
   and "testleri_kur(testler_kaydi);" not in _kod.split(
       'addEventListener("onko-dil"')[-1])

# Cevrilmis bir bolumu "eksik" diye saymak, sayfanin kendi durumu
# hakkinda YANLIS soz soylemesi olurdu.
ko("kapsam notu 'Ne olacak?' kutusunu ARTIK eksik saymiyor",
   "What will happen?" not in DIL_JS)
ko("kapsam notu adim listesini ARTIK eksik saymiyor",
   "the step list and the stage descriptions" not in DIL_JS)
# A72/4: katalog (ucuncu tur) ve isci cumleleri ARTIK cevriliyor.
_kapsam = DIL_JS.split("var KAPSAM_DISI = [")[1].split("];")[0]
ko("kapsam notu KATALOGU artik eksik saymiyor",
   "target catalogue" not in _kapsam)
ko("kapsam notu isci cumlelerini artik eksik saymiyor",
   "progress and warning sentences" not in _kapsam)

# Acilmis PAKETIN ekranlari da dil degisince yeniden ciziliyor; ikisi de
# once bosaltip bastan yaziyor, yani bir SECIM tasimiyorlar.
ko("kunye tablosu ve aday kartlari dil degisince yenileniyor",
   "kunyeyi_ciz(paket.veri.kunye);" in _kod.split(
       'addEventListener("onko-dil"')[-1]
   and "adaylari_ciz();" in _kod.split(
       'addEventListener("onko-dil"')[-1])
# Ornek seridi yeniden yazilabilsin diye paketin BOYUTU saklaniyor;
# saklanmasaydi serit tek dilde donup kalirdi.
ko("ornek seridi yeniden yazilabiliyor (boyut saklaniyor)",
   "let ornek_bayt = 0;" in H_JS
   and "ornek_serit_yaz(paket.veri && paket.veri.kunye, ornek_bayt);"
       in H_JS)

# ===========================================================================
baslik("9) HEDEF KATALOGUNUN CEVIRISI (A72/3)")

_KAT_JS = KOK / "docs" / "dil-en-katalog.js"
ko("uretilen katalog sozlugu var", _KAT_JS.exists())
_kat_ham = _KAT_JS.read_text(encoding="utf-8") if _KAT_JS.exists() else ""
ko("ELLE DUZENLEME uyarisi dosyanin basinda",
   "URETILEN DOSYA" in _kat_ham and "ELLE DUZENLEME" in _kat_ham)
ko("yeniden uretme komutu yaziyor",
   "src/hesapla_hedef_listesi.py --yaz" in _kat_ham)

# Govdesi SAF VERI: JSON olarak okunabilmeli. Icine yorum girerse bu
# cozulme duser -- `dil-en.js`te bir kez oldu (A72/1'in dersi).
_kat_en = {}
_m_kat = re.search(r"window\.OnkoDilENKatalog\s*=\s*(\{.*?\});\n",
                    _kat_ham, re.S)
ko("katalog sozlugu saf veri (JSON olarak cozuluyor)", bool(_m_kat))
if _m_kat:
    _kat_en = json.loads(_m_kat.group(1))
ko("katalog sozlugu dolu", len(_kat_en) > 200, f"{len(_kat_en)} anahtar")
ko("butun anahtarlar 'kat.' ile basliyor",
   all(k.startswith("kat.") for k in _kat_en))
_kat_bos = [k for k, v in _kat_en.items() if not str(v).strip()]
ko("bos ceviri yok", not _kat_bos, str(_kat_bos[:3]))

# Cevirisi BEKLEYEN yollar ayri bir liste: sayfa onlari Turkcesiyle ve
# " (Türkçe)" isaretiyle gosteriyor, yani eksik ceviri GOZE CARPIYOR.
_m_bek = re.search(r"window\.OnkoDilENKatalogCevrilecek\s*=\s*(\[.*?\]);",
                    _kat_ham, re.S)
ko("bekleyen yollar listesi var", bool(_m_bek))
if _m_bek:
    ko("su an bekleyen yol YOK (ceviri tam)",
       json.loads(_m_bek.group(1)) == [],
       str(json.loads(_m_bek.group(1))[:3]))

# Uretici ile sayfa AYNI yolu uretmeli; yoksa anahtarlar eslesmez ve
# sayfa Turkce kalir. Ikisini de burada kosturup kiyasliyoruz.
sys.path.insert(0, str(KOK / "src"))
import hesapla_hedef_listesi as _G  # noqa: E402
import katalog_ingilizce as _KEN  # noqa: E402
_katalog = _G.uret()
_tr_yollar = _G.turkce_metinler(_katalog)
_en_yollar = _KEN.tumu()
ko("katalogdaki her metnin ingilizcesi var",
   not (set(_tr_yollar) - set(_en_yollar)),
   str(sorted(set(_tr_yollar) - set(_en_yollar))[:5]))
ko("katalogda olmayan OLU ceviri yok",
   not (set(_en_yollar) - set(_tr_yollar)),
   str(sorted(set(_en_yollar) - set(_tr_yollar))[:5]))
ko("uretilen dosya butun yollari tasiyor",
   {k[len("kat."):] for k in _kat_en} == set(_tr_yollar))

# OLCUT TERSINE: her metin cevrilecek sayiliyor, yalnizca kimlik alanlari
# disinda. Once "Turkce harf tasiyor" olcutu vardi ve ASCII yazilmis 32
# Turkce metin ondan kaciyordu (olculdu).
ko("cevrilmeyen alanlar ACIKCA sayiliyor",
   "CEVRILMEYEN_ALANLAR" in (KOK / "src" / "hesapla_hedef_listesi.py")
   .read_text(encoding="utf-8"))
for _alan in ("anahtar", "kapi_modu", "betik", "veri_adresleri"):
    ko(f"  '{_alan}' cevrilmiyor (kimlik)",
       _alan in _G.CEVRILMEYEN_ALANLAR)
for _alan in ("ad", "tam_ad", "kisa", "nicin", "teknik", "soru", "kaynak"):
    ko(f"  '{_alan}' CEVRILIYOR (metin)",
       _alan not in _G.CEVRILMEYEN_ALANLAR)

# Sayfa tarafi: yolu KIMLIKTEN uretiyor, sira numarasindan degil. Sira
# kullansaydik kataloga bir hedef eklendiginde butun ceviriler kayardi.
ko("sayfa katalogu yuruyerek ceviriyor", "function katalogu_cevir" in H_JS)
ko("yol KIMLIKTEN uretiliyor (sira degil)",
   "v.anahtar != null ? v.anahtar" in H_JS)
ko("Turkce asil saklaniyor (geri donus icin)",
   "let katalog_asil = null;" in H_JS)
# SIRA: ceviri, katalogu OKUYAN cizimlerden ONCE olmali. Blok once en
# sondaydi ve hedef kutusu Turkce kaliyordu (olculdu).
_dinleyici = H_JS.split('addEventListener("onko-dil"')[-1]
# Aranan sey CAGRININ kendisi: yalnizca "hedef_bilgisi()" arasaydik
# bloğun KENDI ACIKLAMASINDAKI gecisi yakalanirdi (bir kez oldu).
ko("katalog cevirisi dinleyicinin BASINDA",
   _dinleyici.index("son_katalog = katalogu_cevir(null);")
   < _dinleyici.index("try { hedef_bilgisi();"))
# Yukleme aninda kopyalanan kayitlar da tazeleniyor; yoksa kapi/ADMET
# listesi ve ek kosum kutulari sonsuza dek Turkce kalirdi (olculdu).
for _kayit in ("testler_kaydi", "adim_kaydi", "ek_kosum_kaydi",
               "ek_analiz_kaydi"):
    ko(f"  {_kayit} dil degisince tazeleniyor",
       f"{_kayit} = son_katalog." in _dinleyici)

ko("katalog sozlugu dil.js'te birlesiyor",
   "OnkoDilENKatalog" in DIL_JS)
ko("katalog sozlugu ORTAK dosyalarda",
   '"dil-en-katalog.js"' in _ortak, _ortak)
ko("sayfa katalog sozlugunu yukluyor",
   'src="dil-en-katalog.js"' in SAYFA)

print("\n" + "=" * 70)
print(f"  GECEN: {gecti}   KALAN: {basarisiz}")
print("  SONUC: " + ("GECTI" if basarisiz == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(1 if basarisiz else 0)
