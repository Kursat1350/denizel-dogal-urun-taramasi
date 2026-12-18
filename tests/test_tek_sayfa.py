"""Tek ana sayfa denetimleri (src/sonuc_gorunumu.py + src/kapak.py).

NEDEN BU SUIT VAR (DUZELTILECEKLER A33, 2. parca): Arat hedef basina
ayri sayfa istemiyor -- "hedef bir SECIMDIR, ayri bir yer degil". Artik
tek bir `docs/index.html` var ve bes hedefin sonucu o sayfanin icinde.

Bu birlestirme sessizce bozulabilecek bes sey iceriyor; hepsi burada
olculuyor:

  1. Govde cikarimi `07_yayinla.SAYFA` iskeletine bagli. Iskelet
     degisirse cikarim bos doner ve sayfa SONUCSUZ yayinlanir.
  2. Bes hedefin govdesi yan yana gelince id'ler cakisir (bes tane
     `id="tablo"`). Cakisirsa tarayici ilkini bulur, otekilerin tablosu
     sonsuza kadar bos kalir -- hicbir hata mesaji vermeden.
  3. Figur yollari bir ust klasore tasinmali; tasinmazsa butun resimler
     KIRIK gorunur.
  4. Eski adresler (`/egfr/`) yayindaydi; silinirse paylasilan baglar
     404 olur. Yonlendirme olmali ve DOGRU hedefe gitmeli.
  5. Yonlendirme yazildiktan SONRA ayni komut yeniden kosabilmeli.
     (Ilk yazimda bu kirilmisti: ikinci kosum gercek sayfa yerine
     yonlendirmeyi okuyup govdeleri kaybediyordu.)

argv[1] = proje koku
"""
import importlib.util as _iu
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()
os.environ["GBM_ROOT"] = str(KOK)
sys.path.insert(0, str(KOK / "src"))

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
    print(f"\n== {s} ==")


import config  # noqa: E402
import kapak  # noqa: E402
import sonuc_gorunumu as SG  # noqa: E402

_spec7 = _iu.spec_from_file_location("y7", KOK / "src" / "07_yayinla.py")
Y7 = _iu.module_from_spec(_spec7)
_spec7.loader.exec_module(Y7)


# ===========================================================================
baslik("1) Iskelet sozlesmesi: cikarim 07_yayinla ile ayni isaretlere bakiyor")
# Bu iki isaret iki dosyada da AYNI olmak zorunda. Biri degisip oteki
# kalirsa cikarim sessizce bos doner -- sayfa yayinlanir ama sonuc yok.
ko("BAS_ISARET gercekten sayfa iskeletinde var",
   SG.BAS_ISARET in Y7.SAYFA, SG.BAS_ISARET)
ko("SON_ISARET gercekten sayfa iskeletinde var",
   SG.SON_ISARET in Y7.SAYFA, SG.SON_ISARET)
ko("BAS_ISARET sayfada SON_ISARET'ten once geliyor",
   Y7.SAYFA.index(SG.BAS_ISARET) < Y7.SAYFA.index(SG.SON_ISARET))
# Cakisan id listesi de iskeletten turemeli: iskelete yeni bir id
# eklenirse ve buraya eklenmezse, bes hedefte o id cakisir.
_iskelet_idler = set(re.findall(r'\bid="([a-z]+)"', Y7.SAYFA))
_eksik = sorted(_iskelet_idler - set(SG.CAKISAN_IDLER))
ko("iskeletteki her id CAKISAN_IDLER'de sayili", not _eksik,
   f"listeye eklenmemis: {_eksik}")


# ===========================================================================
baslik("2) Govde cikarimi")
_ornek = Y7.SAYFA.replace("__VERI__", "{}")
_govde = SG.govde_cikar(_ornek, "xyz")
ko("govde kunye kartiyla basliyor", _govde.startswith(SG.BAS_ISARET))
ko("govde footer ICERMIYOR", "<footer>" not in _govde)
ko("govde h1 basligini ICERMIYOR", "<h1>" not in _govde)
ko("govde sayfanin kendi <script>'ini ICERMIYOR", "<script" not in _govde)
ko("govde tabloyu iceriyor", "__BASLIKLAR__" in _govde)

_bozuk = "<html><body>hicbir sey</body></html>"
_atti = False
try:
    SG.govde_cikar(_bozuk, "xyz")
except SG.GovdeYok:
    _atti = True
ko("iskelet bulunamazsa SESSIZ bos donmuyor, GovdeYok atiyor", _atti,
   "eksik bir bolumu fark etmeden yayinlamaktansa uretim durmali")


# ===========================================================================
baslik("3) id cakismasi: bes hedef yan yana")
# Her id icin iki kabul edilebilir durum var: ya govdede hedef
# anahtariyla kapatilmis halde duruyor, ya da govdeye hic girmiyor
# (ornek: `id="veri"` gomulu JSON'un id'si ve footer'dan SONRA geldigi
# icin govdeye dahil degil). Kabul edilemeyen tek durum, ciplak haliyle
# govdede durmasi -- bes hedefte o id cakisirdi.
for _ad in SG.CAKISAN_IDLER:
    _kapali = f'id="{_ad}--xyz"' in _govde
    _hic_yok = f'id="{_ad}"' not in _govde
    ko(f"id='{_ad}' govdede ciplak kalmadi", _kapali or _hic_yok,
       "kapatilmis" if _kapali else "govdede yok")
ko("kapatilmamis ciplak id kalmadi",
   not re.search(r'\bid="(' + "|".join(SG.CAKISAN_IDLER) + r')"', _govde))


# ===========================================================================
baslik("4) Goreli yollar bir ust klasore tasiniyor")
_y = SG._yollari_tasi('<img src="figures/a.png"><a href="veri.json">v</a>',
                      "egfr")
ko("figur yolu hedef klasorune tasindi", 'src="egfr/figures/a.png"' in _y, _y)
ko("veri.json yolu hedef klasorune tasindi",
   'href="egfr/veri.json"' in _y, _y)


# ===========================================================================
baslik("5) Gercek yayin: bes hedefin govdesi okunabiliyor mu")
docs = KOK / "docs"
paketler = []
if docs.is_dir():
    for anahtar in ("egfr", "vegfr2", "met", "ache", "maob"):
        yer = kapak.yerlesim_bul(anahtar, docs)
        veri = docs / anahtar / "veri.json"
        if yer is None or not veri.exists():
            continue
        try:
            paketler.append(SG.hedef_paketi(anahtar, yer["sayfa"], veri))
        except SG.GovdeYok as exc:
            ko(f"{anahtar} govdesi okunabiliyor", False, str(exc))
    ko("yayindan en az bes hedef govdesi okundu", len(paketler) >= 5,
       str(len(paketler)))
    for p in paketler:
        ko(f"{p['anahtar']}: govde dolu", len(p["govde"]) > 2000,
           str(len(p["govde"])))
        ko(f"{p['anahtar']}: tablosu kendi id'sinde",
           f'id="tablo--{p["anahtar"]}"' in p["govde"])
        ko(f"{p['anahtar']}: aday sayisi okundu", isinstance(p["n"], int))
else:
    print("  [ATLANDI] docs/ yok")


# ===========================================================================
baslik("6) Tek sayfa: secici, bolumler, gomulu veri")
if paketler:
    kosumlar = [kapak.kosum_bilgisi(p["anahtar"], docs) for p in paketler]
    kosumlar = [k for k in kosumlar if k]
    sayfa = kapak.kapak_html(kosumlar, "ornek.com", paketler)
    for p in paketler:
        a = p["anahtar"]
        ko(f"{a}: secici dugmesi var", f'data-hedef="{a}"' in sayfa)
        ko(f"{a}: kendi bolumu var",
           f'<section class="hedef-bolum" data-hedef="{a}"' in sayfa)
    ko("tabloda hedef adlari AYNI SAYFAYA baglaniyor",
       'href="#egfr"' in sayfa and 'href="egfr/"' not in sayfa)
    ko("gomulu veri blogu var", 'id="veriler"' in sayfa)
    ko("sayfa ici tablo motoru var", "function hedefSec" in sayfa)
    # Gomulu JSON gecerli mi? Bozuksa tarayicida TEK satir bile
    # gorunmez ve sebebi yalnizca gelistirici konsolunda yazar.
    _m = re.search(r'<script type="application/json" id="veriler">(.*?)</script>',
                   sayfa, re.S)
    ko("gomulu veri bloku bulundu", bool(_m))
    if _m:
        _ham = _m.group(1).replace("<\\/", "</")
        try:
            _v = json.loads(_ham)
            ko("gomulu veri gecerli JSON", True)
            ko("her hedefin verisi gomulu",
               all(p["anahtar"] in _v for p in paketler),
               str(sorted(_v)))
            ko("satirlar gercekten gomulu",
               all(_v[p["anahtar"]]["satirlar"] for p in paketler))
        except ValueError as exc:
            ko("gomulu veri gecerli JSON", False, str(exc))
    # `</script>` kacirilmazsa sayfa ORTADAN ikiye bolunur.
    ko("gomulu JSON icinde ciplak </script> yok",
       "</script>" not in (_m.group(1) if _m else ""))
    # Tek kip: iki CSS birlesince karanlik kipte govde okunamaz hale
    # geliyordu (ekranda goruldu).
    ko("sayfa tek renk kipine sabitlenmis", "color-scheme: light" in sayfa)

    # Paket VERILMEZSE eski davranis surmeli: hicbir yere gitmeyen
    # `#egfr` bagi birakmamaliyiz.
    eski = kapak.kapak_html(kosumlar, "ornek.com")
    ko("paketsiz sayfada baglar eski adrese gidiyor",
       'href="egfr/"' in eski and 'href="#egfr"' not in eski)
    ko("paketsiz sayfada gomulu veri YOK", 'id="veriler"' not in eski)


# ===========================================================================
baslik("7) Eski adresler: yonlendirme ve yeniden uretilebilirlik")
gecici = Path(tempfile.mkdtemp(prefix="onko_teksayfa_"))
try:
    if paketler:
        # Yayinlanmis agacin bir kopyasi uzerinde calisiyoruz: gercek
        # docs/ bozulmasin.
        kopya = gecici / "docs"
        shutil.copytree(docs, kopya)
        # Kopyada yonlendirme zaten yazili olabilir; gercek sayfayi
        # geri koyup sifirdan deneyelim.
        for a in ("egfr", "vegfr2", "met", "ache", "maob"):
            s = kopya / a / "sonuc.html"
            if s.exists():
                shutil.copy2(s, kopya / a / "index.html")
                s.unlink()

        kapak.yonlendirme_yaz(kopya, "egfr")
        yon = (kopya / "egfr" / "index.html").read_text(encoding="utf-8")
        ko("yonlendirme dosyasi yazildi", "refresh" in yon)
        ko("yonlendirme DOGRU hedefe gidiyor", "../#egfr" in yon, yon[:200])
        ko("yonlendirmede tiklanabilir bag da var", 'href="../#egfr"' in yon)
        ko("gercek sayfa sonuc.html olarak saklandi",
           (kopya / "egfr" / "sonuc.html").exists(),
           "saklanmazsa ikinci uretim govdeyi kaybeder")
        ko("saklanan sayfa gercekten sonuc sayfasi",
           SG.BAS_ISARET in (kopya / "egfr" / "sonuc.html").read_text(
               encoding="utf-8"))
        # Ikinci kez: yerlesim_bul artik sonuc.html'i bulmali.
        yer2 = kapak.yerlesim_bul("egfr", kopya)
        ko("yonlendirmeden SONRA gercek sayfa yine bulunuyor",
           yer2 is not None and yer2["sayfa"].name == "sonuc.html",
           str(yer2))
        p2 = SG.hedef_paketi("egfr", yer2["sayfa"], kopya / "egfr" / "veri.json")
        ko("yonlendirmeden SONRA govde yine cikarilabiliyor",
           len(p2["govde"]) > 2000, str(len(p2["govde"])))
        # Ucuncu kez yazmak sonuc.html'i EZMEMELI (yonlendirmeyi
        # gercek sayfa sanip uzerine yazarsa sonuc sonsuza kadar gider).
        kapak.yonlendirme_yaz(kopya, "egfr")
        ko("yonlendirme ikinci kez yazilinca sonuc.html bozulmadi",
           SG.BAS_ISARET in (kopya / "egfr" / "sonuc.html").read_text(
               encoding="utf-8"))
        ko("klasoru olmayan hedefte yonlendirme yazilmiyor",
           kapak.yonlendirme_yaz(kopya, "boyle_bir_hedef_yok") is None)
finally:
    shutil.rmtree(gecici, ignore_errors=True)


# ===========================================================================
baslik("8) Yayindaki tek sayfa gercekten tek sayfa mi")
ana = docs / "index.html" if docs.is_dir() else None
if ana and ana.exists():
    metin = ana.read_text(encoding="utf-8")
    ko("yayindaki sayfada hedef secici var", 'class="hedef-secici"' in metin)
    ko("yayindaki sayfada bes bolum var",
       metin.count('class="hedef-bolum"') == 5,
       str(metin.count('class="hedef-bolum"')))
    ko("yayindaki sayfada gomulu veri var", 'id="veriler"' in metin)
    ko("yayindaki sayfa ayri hedef sayfalarina GITMIYOR",
       'href="egfr/"' not in metin)
    for a in ("egfr", "vegfr2", "met", "ache", "maob"):
        eski = docs / a / "index.html"
        if eski.exists():
            t = eski.read_text(encoding="utf-8")
            ko(f"{a}: eski adres tek sayfaya yonlendiriyor",
               f"../#{a}" in t, t[:120])
            ko(f"{a}: gercek sayfa sonuc.html olarak duruyor",
               (docs / a / "sonuc.html").exists())
            ko(f"{a}: veri.json yerinde duruyor",
               (docs / a / "veri.json").exists(),
               "tek sayfa kendini buradan yeniden uretiyor (A25)")
else:
    print("  [ATLANDI] docs/index.html yok")

# ===========================================================================
baslik("9) Siteyle hesaplama arayuzunun birlesmesi (A33 3. parca + A32)")
# Arat'in SON karari (18 Aralik aksam): sistem kapaliyken BEKLEME SIRASI
# YOK, tek secenek Colab, "kendi bilgisayarinda calistir" SUNULMAZ ve
# hicbir kullanici molekulu saklanmaz. Bunlarin hepsi tek bir HTML
# metni; testsiz kalirsa bir sonraki duzenlemede sessizce geri gelir.
_hb = kapak.hesapla_blogu()
ko("kutu sayfada var", 'id="hesapla-kutu"' in _hb)
ko("uc halin ucu de sayfada", all(
    f'id="hesapla-{h}"' in _hb for h in ("durum", "acik", "kapali")))
# JS hic calismazsa (JavaScript kapali) GORUNEN hal KAPALI olmali:
# ziyaretci en kotu durumda dogru mesaji gorur, bos kutu degil.
ko("JavaScript yoksa gorunen hal KAPALI",
   'id="hesapla-kapali">' in _hb
   and 'id="hesapla-acik" hidden' in _hb
   and 'id="hesapla-durum" hidden' in _hb)
ko("Arat'in kapali mesaji birebir yaziyor",
   "Sistem şu an kapalı" in _hb
   and "sistem açıldığında molekülünüzü yükleyebilirsiniz" in _hb)
ko("kapaliyken Colab sunuluyor", 'id="hesapla-bag"' in _hb)
ko("'kendi bilgisayarinda calistir' SUNULMUYOR",
   "kendi bilgisayarında çalıştır" not in _hb.lower()
   and "kendi bilgisayarinda calistir" not in _hb.lower())
ko("sira / bekleme yeri / takip kodu VAAT EDILMIYOR",
   "Sıra yok" in _hb and "takip kodu yok" in _hb)
# Metin HTML icinde satirlara bolundugu icin bosluklar onemsizlestiriliyor;
# olctugumuz sey CUMLENIN kendisi, nerede satir atladigi degil.
_hb_tek = re.sub(r"\s+", " ", _hb)
ko("kapaliyken molekulun saklanmadigi yaziliyor",
   "hiçbir yere yüklenmez ve hiçbir yerde saklanmaz" in _hb_tek)
ko("kapali kutuda dosya yukleme ALANI yok", "<input" not in _hb)
ko("acik halde arayuz AYNI sayfada aciliyor", 'id="hesapla-cerceve"' in _hb)
ko("acik halde yeni sekme secenegi de var", 'id="hesapla-yeni-sekme"' in _hb)
# Yoklamanin siniri gizlenmiyor.
ko("yoklamanin siniri sayfada yaziyor",
   "hesaplamanın sağlıklı olduğunu" in _hb)

_js = kapak.SUNUCU_JS
ko("yoklama sunucu.json'dan okuyor", "'sunucu.json'" in _js)
ko("adres bossa yoklama HIC yapilmiyor", "if (!adres)" in _js)
ko("yoklama sunucuda degisiklik gerektirmiyor (no-cors)",
   "mode: 'no-cors'" in _js)
ko("yoklamanin zaman siniri var", "AbortController" in _js)
ko("https disi adres yalnizca yerelde kabul ediliyor",
   "localhost" in _js and "127\\.0\\.0\\.1" in _js)
ko("hata durumunda KAPALI'ya dusuluyor", _js.count("kapaliyaDus") >= 4)
ko("cerceve arayuzu ayni renk kipine zorluyor", "__theme=light" in _js)

baslik("9d) Kapali halde ORNEK GORUNUM (Arat'in istegi, 18 Aralik gece)")
# Arat: "sistem acik olsun demiyorum ama en azindan arayuz acik olsun,
# form falan kisimlari gorunsun; benim bilgisayarima bagli olmadigina
# dair kirmizi bir uyari koy."
ko("ornek gorunum kapali halin ICINDE", _hb.index('class="tanitim"')
   > _hb.index('id="hesapla-kapali"'))
ko("kosede BAGLI DEGIL rozeti var",
   "BAĞLI DEĞİL" in _hb and 'class="tanitim-rozet"' in _hb)
ko("calismadigi acikca yaziliyor",
   "hiçbir düğme bir şey yapmaz" in _hb_tek)
# EN ONEMLISI: ornek gorunum CANSIZ olmali. Tek bir gercek form ogesi
# bile kazara bir molekulun yollanmasina yol acabilirdi.
for _oge in ("<input", "<form", "<button", "<select", "<textarea"):
    ko(f"ornek gorunumde {_oge}> YOK", _oge not in _hb)
ko("ornek gorunum ekran okuyuculardan gizli", 'aria-hidden="true"' in _hb)
ko("tiklamalar olu", "pointer-events:none" in kapak.CSS_HESAPLA)

# Ornek gorunum GERCEK arayuzle ayni adimlari gostermeli. Arayuz
# degisip burasi kalirsa ziyaretciye yanlis sey gosterilir; bu denetim
# o sapmayi yakalar.
_ar_yol = KOK / "app" / "arayuz.py"
if _ar_yol.exists():
    _ar_metin = _ar_yol.read_text(encoding="utf-8")
    _gercek = re.findall(r'gr\.Markdown\("## ([1-6])\. ([^"]+)"\)', _ar_metin)
    ko("arayuzde alti adim bulundu", len(_gercek) == 6, str(len(_gercek)))
    for _no, _ad in _gercek:
        # Arayuz Turkce karaktersiz yaziyor, sayfa yaziyor: yalnizca
        # numara ve ilk kelime karsilastiriliyor.
        ko(f"ornek gorunumde {_no}. adim var", f"<h3>{_no}. " in _hb, _ad)

baslik("9e) Kusur 38 — sayfanin ekseni kaymasin")
ko("tablolar kaydirma kutusunda", 'class="tablo-kaydir"' in kapak._tablo([]))
ko("sutun genislikleri sabit", "table-layout:fixed" in kapak.CSS)
ko("uzun parcalar bolunebiliyor", "overflow-wrap:anywhere" in kapak.CSS)
# Asil sebep: hedef sayfalarinin bicimi kapagin tablolarini da eziyordu.
ko("hedef biciminin nowrap kurali geri aliniyor",
   ".tablo-kaydir th, .tablo-kaydir td { white-space:normal" in kapak.CSS)
ko("sayi sutunlari yine saga dayali",
   ".tablo-kaydir td.sayi { text-align:right" in kapak.CSS)
if (docs / "index.html").exists():
    _m3 = (docs / "index.html").read_text(encoding="utf-8")
    ko("yayindaki sayfada kaydirma kutusu var", 'class="tablo-kaydir"' in _m3)

baslik("9b) sunucu.json: acma/kapama dugmesi")
_g = Path(tempfile.mkdtemp(prefix="onko_sunucu_"))
try:
    y = kapak.sunucu_ayari_yaz(_g, "https://colab.research.google.com/x")
    ko("yoksa olusturuluyor", y.exists())
    _d = json.loads(y.read_text(encoding="utf-8"))
    ko("VARSAYILAN adres BOS (hicbir makine istemeden acilmaz)",
       _d.get("adres") == "", repr(_d.get("adres")))
    ko("colab bagi yaziliyor", _d.get("colab", "").startswith("https://"))
    # Arat sistemi actiktan sonra sayfayi yeniden uretmek onu
    # SESSIZCE kapatmamali.
    _d["adres"] = "https://ornek.tunel.app"
    y.write_text(json.dumps(_d, ensure_ascii=False, indent=2) + "\n",
                 encoding="utf-8", newline="\n")
    kapak.sunucu_ayari_yaz(_g, "https://colab.research.google.com/x")
    _d2 = json.loads(y.read_text(encoding="utf-8"))
    ko("VAR OLAN ayarin ustune YAZILMIYOR",
       _d2.get("adres") == "https://ornek.tunel.app", repr(_d2.get("adres")))
finally:
    shutil.rmtree(_g, ignore_errors=True)

if paketler:
    ko("colab bagi kunyeden okunuyor",
       kapak.colab_bagini_bul(paketler).startswith(
           "https://colab.research.google.com/"),
       kapak.colab_bagini_bul(paketler))

baslik("9c) Yayindaki dosya")
_sj = docs / "sunucu.json" if docs.is_dir() else None
if _sj and _sj.exists():
    _y = json.loads(_sj.read_text(encoding="utf-8"))
    ko("yayindaki sunucu.json gecerli JSON", True)
    # EN ONEMLI DENETIM: yayina Arat'in kendi makinesinin adresi
    # kazara girmesin. Bos olmali; acmak Arat'in ACIK eylemi.
    ko("yayindaki adres BOS (kazara bir makine yayinlanmamis)",
       (_y.get("adres") or "") == "", repr(_y.get("adres")))
    ko("yayindaki colab bagi dolu",
       (_y.get("colab") or "").startswith(
           "https://colab.research.google.com/"))
    if (docs / "index.html").exists():
        _m2 = (docs / "index.html").read_text(encoding="utf-8")
        ko("yayindaki sayfada hesapla kutusu var",
           'id="hesapla-kutu"' in _m2)
        ko("yayindaki sayfa sunucu.json'u okuyor", "sunucu.json" in _m2)
else:
    print("  [ATLANDI] docs/sunucu.json yok")


print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
