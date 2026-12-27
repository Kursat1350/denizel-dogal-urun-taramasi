"""Tek ana sayfa denetimleri (src/sonuc_gorunumu.py + src/kapak.py).

NEDEN BU SUIT VAR (DUZELTILECEKLER A33, 2. parca): Arat hedef basina
ayri sayfa istemiyor -- "hedef bir SECIMDIR, ayri bir yer degil". Artik
tek bir sonuc sayfasi var ve bes hedefin sonucu o sayfanin icinde.
(A84'ten beri adresi `docs/sonuclar.html`; onceden ana sayfaydi.)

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
# A61/2: yapi cizimleri de tasinmali. Tasinmazsa tek sayfa cizimleri
# `docs/cizimler/...` adresinde arar ve HEPSI KIRIK RESIM olur; sayfa
# cokmedigi icin bu yalnizca BAKARAK gorulur.
_yc = SG._yollari_tasi('<img src="cizimler/01-X.svg">', "egfr")
ko("yapi cizimi yolu hedef klasorune tasindi",
   'src="egfr/cizimler/01-X.svg"' in _yc, _yc)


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
    # A58'de bu sayfa TEK KIPE sabitlenmisti: iki CSS birlesince karanlik
    # kipte govde okunamaz hale geliyordu. A62'de sebep ortadan kalkti --
    # butun renkler `temalar.css`teki degiskenlerden geliyor -- ve sayfa
    # artik hem cihazin ayarina uyuyor hem de tema secmeye izin veriyor.
    ko("sayfa ortak tema dosyasini kullaniyor", 'href="temalar.css"' in sayfa)
    ko("tema secici yeri var", 'id="tema-yeri"' in sayfa)
    ko("sayfa tek kipe SABITLENMIS DEGIL", "color-scheme: light;" not in sayfa)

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
        ko("yonlendirme DOGRU hedefe gidiyor",
           "../sonuclar.html#egfr" in yon, yon[:200])
        ko("yonlendirme eski ana sayfa adresine GITMIYOR (A84)",
           "../#egfr" not in yon)
        ko("yonlendirmede tiklanabilir bag da var",
           'href="../sonuclar.html#egfr"' in yon)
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
ana = docs / "sonuclar.html" if docs.is_dir() else None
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
               f"../sonuclar.html#{a}" in t, t[:120])
            ko(f"{a}: gercek sayfa sonuc.html olarak duruyor",
               (docs / a / "sonuc.html").exists())
            ko(f"{a}: veri.json yerinde duruyor",
               (docs / a / "veri.json").exists(),
               "tek sayfa kendini buradan yeniden uretiyor (A25)")
else:
    print("  [ATLANDI] docs/sonuclar.html yok")

# ===========================================================================
baslik("9) ANA YOL: site + kullanicinin kendi Colab'i (A56)")
# A56 (23 Aralik 2026, Arat'in karari) bu bolumun SOZUNU degistirdi; eski
# denetimler eski sozu olcuyordu, bu yuzden BILEREK degistirildi.
#   ESKI SOZ (18 Aralik): sayfanin uc hali var; "acik" halde Arat'in kendi
#   bilgisayarindaki GRADIO arayuzu cerceve icinde gomulu; "kapali" halde
#   TEK secenek Colab ve "kendi bilgisayarinda calistir" HIC SUNULMUYOR.
#   YENI SOZ (23 Aralik): ANA YOL = bu sitede kurulan tarama + kullanicinin
#   KENDI Colab'i (A43). Gradio arayuzu kullanici yolundan TAMAMEN kalkti,
#   yani gomulecek bir sey yok; yoklama ve ornek gorunum da kalkti.
#   "Kendi bilgisayarinda calistir" IKINCI SECENEK olarak GORUNUYOR ama
#   acikca "simdilik kapali" yaziyor.
_hb = kapak.hesapla_blogu()
_hb_tek = re.sub(r"\s+", " ", _hb)
ko("kutu sayfada var", 'id="hesapla-kutu"' in _hb)
# TEK HAL: JavaScript kapali bir tarayicida da AYNI sey goruluyor. Eskiden
# "hidden" halleri vardi ve dogru halin secimi betige kalmisti.
ko("gizlenmis hal YOK (JavaScript gerekmiyor)", "hidden" not in _hb)
ko("ana yol dugmesi AYNI SITEDEKI hesapla.html'e gidiyor",
   'id="hesapla-bag"' in _hb and 'href="hesapla.html"' in _hb)
ko("hesaplamanin KULLANICININ KENDI Colab'inda kostugu yaziyor",
   "kendi Google Colab hesabında" in _hb)
ko("anahtarin sunucuya gitmedigi yaziyor",
   "anahtarı sunucuya hiç gitmez" in _hb_tek)
ko("sira / bekleme yeri / takip kodu VAAT EDILMIYOR",
   "Sıra yok" in _hb_tek and "takip kodu yok" in _hb_tek)
ko("molekulun saklanmadigi yaziliyor",
   "hiçbir yere yüklenmez ve hiçbir yerde saklanmaz" in _hb_tek)
# DURUSTLUK: bu yol gercek Cloudflare'a, gercek tarayiciya ve gercek
# Colab'a karsi HIC denenmedi. Sayfa bunu saklamiyor.
# 24 Aralik 2026: arac uctan uca BIR KEZ kostu, uyari da ona gore
# dogrulandi. Kapak hem OLCULENI hem OLCULMEYENI soylemeli; yalnizca
# birini soylemek (ya "denenmedi" ya "calisiyor") yanlis olurdu.
ko("kapak: uctan uca bir kez kostugunu yaziyor",
   "uçtan uca bir kez" in _hb and "32 dakika" in _hb)
ko("kapak: sinirlari da yaziyor (ne denendi, ne denenmedi)",
   "10 molekül" in _hb and "hâlâ denenmedi" in _hb)
ko("kutuda dosya yukleme ALANI yok", "<input" not in _hb)
# GRADIO ARTIK YOK: ne cerceve, ne yoklama, ne cansiz taklit.
for _olu in ('id="hesapla-cerceve"', 'id="hesapla-acik"',
             'id="hesapla-yeni-sekme"', 'class="tanitim"'):
    ko(f"kalkti: {_olu}", _olu not in _hb)
ko("yoklama betigi bos (gomulecek arayuz kalmadi)", kapak.SUNUCU_JS == "")
ko("olu cerceve bicimi de kalkti",
   "hesapla-pencere" not in kapak.CSS_HESAPLA
   and "tanitim" not in kapak.CSS_HESAPLA)

baslik("9d) IKINCI SECENEK: kendi bilgisayarinda calistir (A32, kapali)")
# A56'nin 3. maddesi: bu secenek tasarimda IKINCI SIRADA yeri olacak ama
# bugun kapali. 18 Aralik'ta hic sunulmuyordu; denetim tersine dondu.
ko("ikinci secenek GORUNUYOR", 'id="hesapla-ikinci"' in _hb)
ko("basligi kendi bilgisayarini soyluyor",
   "kendi bilgisayarında çalıştır" in _hb_tek.lower())
ko("acikca KAPALI yaziyor", "Şimdilik kapalı" in _hb)
ko("neden kapali oldugu yaziyor (olculmedi)", "ölçülmedi" in _hb)
# SIRA ONEMLI: ana yol once, ikinci secenek SONRA.
ko("ana yol ikinci secenekten ONCE geliyor",
   _hb.index('id="hesapla-bag"') < _hb.index('id="hesapla-ikinci"'))
ko("ikinci secenekte tiklanacak bir sey YOK (kapali demek)",
   "<a" not in _hb[_hb.index('id="hesapla-ikinci"'):])

baslik("9e) Kusur 38 — sayfanin ekseni kaymasin")
ko("tablolar kaydirma kutusunda", 'class="tablo-kaydir"' in kapak._tablo([]))
ko("sutun genislikleri sabit", "table-layout:fixed" in kapak.CSS)
ko("uzun parcalar bolunebiliyor", "overflow-wrap:anywhere" in kapak.CSS)
# Asil sebep: hedef sayfalarinin bicimi kapagin tablolarini da eziyordu.
ko("hedef biciminin nowrap kurali geri aliniyor",
   ".tablo-kaydir th, .tablo-kaydir td { white-space:normal" in kapak.CSS)
ko("sayi sutunlari yine saga dayali",
   ".tablo-kaydir td.sayi { text-align:right" in kapak.CSS)
if (docs / "sonuclar.html").exists():
    _m3 = (docs / "sonuclar.html").read_text(encoding="utf-8")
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
    if (docs / "sonuclar.html").exists():
        _m2 = (docs / "sonuclar.html").read_text(encoding="utf-8")
        ko("yayindaki sayfada hesapla kutusu var",
           'id="hesapla-kutu"' in _m2)
        # A56: sayfa artik sunucu.json'u OKUMUYOR (yoklanacak bir arayuz
        # yok). Dosya duruyor: A32 ikinci secenek acilirsa yeniden gerekecek,
        # ve icine kazara bir makine adresi girmedigi YINE denetleniyor
        # (yukaridaki "yayindaki adres BOS" satiri).
        ko("yayindaki sayfa sunucu.json'u ARTIK OKUMUYOR (A56)",
           "sunucu.json" not in _m2)
else:
    print("  [ATLANDI] docs/sunucu.json yok")


# ===========================================================================
baslik("9) A61/2: yayinlanan ornek kosumlarda yapi cizimleri")
_tek = (docs / "sonuclar.html").read_text(encoding="utf-8") if (docs / "sonuclar.html").exists() else ""
if not _tek:
    print("  [ATLANDI] docs/sonuclar.html yok")
else:
    _cizim_yollari = re.findall(r'src="([^"]*cizimler/[^"]+)"', _tek)
    ko("tek sayfada yapi cizimleri var", len(_cizim_yollari) >= 10,
       str(len(_cizim_yollari)))
    # Her yol bir HEDEF klasoruyle baslamali; kok `cizimler/...` kalmissa
    # resim kirilir.
    ko("her cizim yolu hedef klasoruyle basliyor",
       all(re.match(r"^[a-z0-9]+/cizimler/", y) for y in _cizim_yollari),
       str([y for y in _cizim_yollari if not re.match(r"^[a-z0-9]+/cizimler/", y)][:3]))
    # DOSYALAR GERCEKTEN ORADA MI: sayfada bag var ama dosya yoksa
    # ziyaretci kirik resim gorur ve sebebini anlayamaz.
    _eksik = [y for y in _cizim_yollari if not (docs / y).exists()]
    ko("sayfanin gosterdigi her cizim dosyasi yerinde", not _eksik,
       str(_eksik[:3]))
    # Cizim BIR POZ DEGIL: bu cumle sayfada durmali.
    ko("tek sayfa cizimin POZ OLMADIGINI yaziyor",
       "düz şemasıdır" in _tek and "yerleştirme pozu ayrı bir şeydir" in _tek)
    # A61/4: kartlar tablonun YERINE gecmiyor, OZET oldugunu kendisi soyluyor.
    ko("tek sayfada ilk aday kartlari var", 'class="kart-aday"' in _tek)
    ko("kartin bir OZET oldugu yaziyor",
       "özetidir" in _tek and "tabloda da var" in _tek)
    ko("kartlar tablonun yerine GECMIYOR (tablo duruyor)",
       _tek.count('id="tablo"') or 'class="kaydir"' in _tek)
    # Her hedefin cizimi KENDI klasorunden gelmeli (kopyala-yapistir
    # hatasinda hepsi ayni hedefi gosterirdi).
    _hedefler = {y.split("/")[0] for y in _cizim_yollari}
    ko(f"cizimler hedef basina ayri ({len(_hedefler)} hedef)",
       len(_hedefler) >= 2, str(sorted(_hedefler)))


# --------------------------------------------------------------------------
# A61/3b: tek sayfada bes hedefin 3B bolumu
# --------------------------------------------------------------------------
print("\n--- A61/3b: tek sayfada 3B poz bolumleri")

_kp = (KOK / "src" / "kapak.py").read_text(encoding="utf-8")
_sg_kaynak = (KOK / "src" / "sonuc_gorunumu.py").read_text(encoding="utf-8")
_pb = (docs / "poz-bolum.js").read_text(encoding="utf-8")

# Bes hedefin bolumu yan yana duruyor: kimlikler sonek ALMAZSA tarayici
# ilkini bulur, oteki dort hedefin dugmeleri OLU kalir.
for _id in ("poz-ac", "poz-goruntu", "poz-ligand", "poz-durustluk-ek",
            "poz-png", "poz-sdf", "poz-pdb"):
    ko(f"{_id} tek sayfada cakisan id listesinde", _id in SG.CAKISAN_IDLER)
ko("poz bolumunu baglayan betik var", "def poz_betigi" in _kp)
ko("tek sayfa da AYNI modulu kullaniyor (ikinci kopya yok)",
   "./poz-bolum.js" in _kp and "function dosyalari_isle" not in _kp)
ko("dosyalar hedefin KENDI klasorunden iniyor",
   'anahtar + "/docking/"' in _kp)
ko("dosyalar ANCAK 'ac' deyince iniyor", "yukle: () => PB.kaynagi_indir" in _kp)
ko("dosyadan acilinca sebebi yaziliyor",
   'location.protocol === "file:"' in _kp)
# Gomulu kunye: 3B'nin okudugu alanlar modulle AYNI olmali.
ko("gomulu kunye alanlari modulle ayni",
   all(a in _pb for a in SG.POZ_KUNYE_ALANLARI), str(SG.POZ_KUNYE_ALANLARI))
ko("kunyenin TAMAMI gomulmuyor (ADMET kartlari 3B'nin isine yaramaz)",
   "admet_etiket_kartlari" not in _sg_kaynak.split("def veri_blogu")[1][:1500])

if _tek:
    import re as _re2
    _poz_id = set(_re2.findall(r'id="(poz-goruntu--[a-z0-9]+)"', _tek))
    ko(f"tek sayfada hedef basina ayri 3B bolumu ({len(_poz_id)})",
       len(_poz_id) >= 2, str(sorted(_poz_id)))
    ko("her bolumun kimligi AYRI (cakisma yok)",
       _tek.count('id="poz-goruntu-') == len(_poz_id))
    # Sayfanin indirmeye calistigi her dosya GERCEKTEN orada mi: yoksa
    # dugme calisir gibi gorunur, sonra sessizce bos kalirdi.
    _harita = _re2.search(r"const POZ_HARITA = (\{.*?\});", _tek, _re2.S)
    ko("poz haritasi sayfada", bool(_harita))
    if _harita:
        import json as _json2
        _h = _json2.loads(_harita.group(1).replace("<\\/", "</"))
        _eksik = [f"{a}/docking/{ad}" for a, b in _h.items()
                  for ad in b["adlar"] if not (docs / a / "docking" / ad).exists()]
        ko("sayfanin indirecegi her poz dosyasi yerinde", not _eksik,
           str(_eksik[:3]))
        ko("her hedefin ozetinde kac dosya/kac kB yaziyor",
           all("poz dosyası yayında" in b["ozet"] and "kB)" in b["ozet"]
               for b in _h.values()))
    ko("tek sayfada durustluk kutusu da var",
       _tek.count("Bu bir TAHMİNDİR") >= 2)

    # ---------------------------------------------------------------
    # DOSYA DISKTE OLMASI YETMEZ: DEPOYA DA GIRMELI.
    #
    # 24 Aralik 2026'da tam bu oldu: `.gitignore` icindeki `*.sdf`
    # kurali (kosum ciktilari depoya girmesin diye) yayindaki poz
    # dosyalarini da eledi. Testler GECTI (dosyalar diskte vardi),
    # commit atildi, site yayinlandi ve "3B'yi ac" dugmesi 404 aldi.
    # Artik yayinin parcasi olan her dosya icin git'e SORULUYOR.
    # ---------------------------------------------------------------
    import shutil as _sh, subprocess as _sp
    if not _sh.which("git") or not (KOK / ".git").exists():
        print("  [ATLANDI] git yok: yayin dosyalarinin depoda olup "
              "olmadigi DENETLENMEDI")
    elif _harita:
        _yollar = [f"docs/{a}/docking/{ad}" for a, b in _h.items()
                   for ad in b["adlar"]]
        _c = _sp.run(["git", "check-ignore"] + _yollar, cwd=str(KOK),
                     capture_output=True, text=True)
        _dis = [y for y in _c.stdout.splitlines() if y.strip()]
        ko("yayindaki poz dosyalarinin hicbiri .gitignore ile elenmiyor",
           not _dis, str(_dis[:3]))

# -----------------------------------------------------------------
# 6) HICBIR SAYFANIN <head>INDE ACIKTA YAZI YOK
# -----------------------------------------------------------------
# 27 Aralik 2026: `docs/hesapla.html`e konan bir aciklama yorumu
# `<!--` ile ACILMAMISTI, yalnizca `-->` ile kapatilmisti. Sonuc:
# aciklamanin butun metni sayfanin EN USTUNDE, basligin uzerinde,
# ziyaretciye gorunur halde yayinlandi. Hicbir test bunu yakalamadi
# cunku etiketler ve metin dogruydu; yanlis olan tek sey yorumun
# acilmamasiydi. Artik her yayin sayfasi icin iki sey olculuyor:
# yorum isaretleri dengeli mi, ve <head> icinde etiket disinda yazi
# kaliyor mu.
import re as _re2
_sayfalar = sorted((KOK / "docs").rglob("*.html"))
ko("yayin sayfalari bulundu", len(_sayfalar) >= 10, str(len(_sayfalar)))
for _p in _sayfalar:
    _ad = _p.relative_to(KOK / "docs").as_posix()
    _s = _p.read_text(encoding="utf-8", errors="replace")
    ko(f"{_ad}: yorum isaretleri dengeli",
       _s.count("<!--") == _s.count("-->"),
       f"<!--={_s.count('<!--')} -->={_s.count('-->')}")
    _m = _re2.search(r"<head[^>]*>(.*?)</head>", _s, _re2.S | _re2.I)
    if not _m:
        continue
    _bas = _re2.sub(r"<!--.*?-->", "", _m.group(1), flags=_re2.S)
    _bas = _re2.sub(r"<(script|style|title)\b[^>]*>.*?</\1>", "", _bas,
                    flags=_re2.S | _re2.I)
    _bas = _re2.sub(r"<[^>]*>", "", _bas).strip()
    ko(f"{_ad}: <head> icinde acikta yazi yok", not _bas,
       _bas[:120].replace("\n", " "))

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
