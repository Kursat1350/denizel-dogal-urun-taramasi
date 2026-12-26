#!/usr/bin/env python3
"""
test_sahne.py — TEMA SAHNELERI (A74, A78).

argv[1] = proje koku

A74 bir temaya "sahne" ekledi: metnin ARKASINDA duran, kendi
cizdigimiz figurlerden olusan ince bir katman (docs/sahneler.js).
Burada denetlenen sey, A74 maddesinin SABIT kurallari:

  * Acik, Koyu, "Cihazimin ayari" ve Yuksek karsitlik SAHNESIZ kalmali.
  * Sahne varsayilan KAPALI; yalnizca o tema secilince cikar.
  * Figurler metnin ARKASINDA, tiklamayi calmadan.
  * Hareketi azalt ayarinda duragan.
  * Sekme gizliyken dur.
  * Disaridan kutuphane/resim YOK.
  * Indirilen sonuc paketinde de calissin (dosya ORTAK listede).
  * Paket boyutunu anlamli sisirmesin.

A78 sahneleri bastan yazdi ve her birini KENDI dosyasina ayirdi
(docs/sahne-<ad>.js); docs/sahneler.js ortak motor olarak kaldi. Eklenen
kurallar:

  * Hangi dosyanin indigi SECILEN TEMAYI ele vermemeli (site "tema
    secimin sunucuya gonderilmez" diyor).
  * Uc sayfanin metin sutunu uc ayri genislikte; metnin arkasi HEPSINDE
    soluk olmali, sutun olculmeli.
  * Kenar boslugu yoksa sahne metnin arkasina hic girmemeli (serit).

METIN ARAMASI YETMEZ: betigin gercekten kostugunu olcmek icin
`tests/sahne_deneme.mjs` sahte bir DOM kuruyor ve `sahneler.js`i orada
kosturuyor. Node yoksa o bolum ATLANIR ve bu ACIKCA yazilir -- atlanan
sey "gecti" degildir.
"""
import gzip
import re
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()

gecti = basarisiz = atlandi = 0


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    if kosul:
        gecti += 1
        print(f"  [OK]   {ad}")
    else:
        basarisiz += 1
        print(f"  [HATA] {ad}  {ek}")


def oku(yol):
    return (KOK / yol).read_text(encoding="utf-8")


SAHNE_JS = oku("docs/sahneler.js")
CSS = oku("docs/temalar.css")
TEMA_JS = oku("docs/tema.js")

print("=" * 60)
print("  TEMA SAHNELERI (A74)")
print("=" * 60)

# --------------------------------------------------------------------------
print("\n1) Hangi temanin sahnesi var (uc dosya ayni seyi soylemeli)")
# --------------------------------------------------------------------------
# Kod oturumunun sectigi sahneler. Bu liste bir TERCIH degil KAYIT:
# degisirse asagidaki denetimler de bilerek guncellenmeli.
BEKLENEN = ["deniz", "gece", "molekul", "yilbasi"]

_js_liste = re.search(r"var SAHNELI = \[(.*?)\];", SAHNE_JS, re.S)
_sahneli = sorted(re.findall(r'"([a-z]+)"', _js_liste.group(1))) if _js_liste else []
ko(f"sahneler.js dort sahne sayiyor: {', '.join(_sahneli)}",
   _sahneli == BEKLENEN, str(_sahneli))

# A78: her sahne kendi dosyasinda ve kendini dogru adla tanitiyor.
SAHNE_DOSYA = {}
for _s in BEKLENEN:
    _q = KOK / "docs" / f"sahne-{_s}.js"
    SAHNE_DOSYA[_s] = _q.read_text(encoding="utf-8") if _q.is_file() else ""
    ko(f"docs/sahne-{_s}.js var ve kendini '{_s}' diye tanitiyor",
       f'window.OnkoSahne.ekle("{_s}", ' in SAHNE_DOSYA[_s])
TUM_JS = SAHNE_JS + "".join(SAHNE_DOSYA.values())

_css_temalar = sorted(set(re.findall(r':root\[data-tema="([a-z]+)"\]', CSS)))
_eksik = [s for s in _sahneli if s not in _css_temalar]
ko("her sahnenin temalar.css'te bir temasi var", not _eksik, str(_eksik))

_js_temalar = sorted(a for a in re.findall(r'ad:\s*"([a-z]*)"', TEMA_JS) if a)
_eksik2 = [s for s in _sahneli if s not in _js_temalar]
ko("her sahne tema.js listesinde de var (secilebiliyor)", not _eksik2,
   str(_eksik2))

# A74'un SABIT kurallari: bu uc tema sahnesiz kalacak.
for yasak in ("karsitlik", "acik", "koyu"):
    ko(f"'{yasak}' temasinin sahnesi YOK (A74 sabit kurali)",
       yasak not in _sahneli)

# Yeni temalar gercekten eklendi mi (renk tarafi test_tema.py'de olculuyor)
for yeni in ("molekul", "gece"):
    ko(f"'{yeni}' temasi CSS'te var", yeni in _css_temalar)

# --------------------------------------------------------------------------
print("\n2) Sahne varsayilan KAPALI, figurler metnin ARKASINDA")
# --------------------------------------------------------------------------
# Tuval yalnizca `data-sahne` varken cikiyor; onu da betik, tema
# secilince yaziyor. CSS tarafinda olculen sey: katmanin yeri.
_sahne_blok = CSS[CSS.index(".onko-sahne {"):]
_sahne_blok = _sahne_blok[:_sahne_blok.index("}")]
ko("tuval en arkada (z-index negatif)", "z-index: -1" in _sahne_blok)
ko("tuval tiklamayi CALMIYOR (pointer-events: none)",
   "pointer-events: none" in _sahne_blok)
ko("tuval sayfaya sabit (kaydirinca metnin onune gecmiyor)",
   "position: fixed" in _sahne_blok)
ko("orta sutun (metnin durdugu yer) ayrica solduruluyor",
   "mask-image" in _sahne_blok and "calc(50%" in _sahne_blok)
ko("sahne acikken zemin <html>e geciyor (yoksa figurler orterdi)",
   ":root[data-sahne] { background: var(--zemin); }" in CSS
   and ":root[data-sahne] body { background: transparent; }" in CSS)
ko("yazdirirken sahne yok (murekkep ve okunurluk)",
   re.search(r"@media print \{\s*\.onko-sahne, \.sahne-ipucu \{ display: none",
             CSS) is not None)
ko("hareketi azalt kuralinda belirme animasyonu da kapali",
   re.search(r"prefers-reduced-motion: reduce\)\s*\{\s*\.onko-sahne, "
             r"\.sahne-ipucu \{ animation: none", CSS) is not None)

# METIN SUTUNU. Uc sayfanin sutunu uc ayri genislikte; A74'un maskesi
# yalniz birine gore sabitti ve obur ikisinde figur metnin altina parlak
# giriyordu. Artik motor sutunu OLCUP `--sahne-yari`ye yaziyor. Betik
# olcemezse kullanilacak yedek deger EN GENIS sutunu da ortmeli.
_yedek = re.search(r"--i: calc\(var\(--sahne-yari, ([0-9.]+)rem\) \+ 1rem\)",
                   _sahne_blok)
ko("maske, OLCULEN sutun genisligine bagli",
   _yedek is not None and '"--sahne-yari"' in SAHNE_JS
   and '".kutu, .sarmal"' in SAHNE_JS)
_sutunlar = {}
for _yol in ("docs/hesapla.html", "src/kapak.py", "src/07_yayinla.py"):
    _m = re.search(r"\.(?:kutu|sarmal)\s*\{\{?[^}]*?max-width:\s*([0-9.]+)(rem|px)",
                   oku(_yol))
    if _m:
        _sutunlar[_yol] = float(_m.group(1)) * (16 if _m.group(2) == "rem" else 1)
ko("uc sayfanin da metin sutunu okunabildi", len(_sutunlar) == 3, str(_sutunlar))
ko("yedek deger en genis sutunu da TAMAMEN ortuyor",
   bool(_yedek and _sutunlar)
   and (float(_yedek.group(1)) + 1) * 16 >= max(_sutunlar.values()) / 2,
   f"{_sutunlar}")

# SERIT: kenar boslugu yoksa sahne sayfanin ustunde ayri bir pencere.
_bant = CSS[CSS.index(':root[data-sahne-yer="bant"] .onko-sahne {'):]
_bant = _bant[:_bant.index("}")]
ko("seritte sahne sayfayla birlikte kayiyor (metnin arkasinda durmuyor)",
   "position: absolute" in _bant and "height: var(--sahne-bant" in _bant)
ko("seritte sayfa sahnenin ALTINDAN basliyor (ust uste binme yok)",
   re.search(r'data-sahne-yer="bant"\] body \{ padding-top: '
             r'calc\(var\(--sahne-bant', CSS) is not None)

# --------------------------------------------------------------------------
print("\n3) Pil, performans ve gizlilik")
# --------------------------------------------------------------------------
ko("sekme gizliyken dongu duruyor",
   "visibilitychange" in SAHNE_JS and "document.hidden" in SAHNE_JS
   and "cancelAnimationFrame" in SAHNE_JS)
ko("dongu yalnizca motorda (sahne dosyasi kendi basina kosamaz)",
   not any("requestAnimationFrame" in v or "setInterval" in v
           for v in SAHNE_DOSYA.values()))
ko("hareketi azalt ayari okunuyor",
   "prefers-reduced-motion" in SAHNE_JS)
ko("kare sayisi sinirli (saniyede en cok 30)",
   "33" in SAHNE_JS and "requestAnimationFrame" in SAHNE_JS)
ko("zayif cihaz / dar ekran icin sade kip var",
   "hardwareConcurrency" in SAHNE_JS and "sade" in SAHNE_JS)
# A74 kurali: disaridan hicbir sey inmez. Gizlilik bolumu "tema secimin
# tarayicinda kalir" diyor; bir resim istegi bile sunucuya iz birakirdi.
for yasak in ("fetch(", "XMLHttpRequest", "new Image(", "http://", "https://",
              "import(", "importScripts"):
    ko(f"sahne kodunda '{yasak}' YOK (disaridan dosya inmiyor)",
       yasak not in TUM_JS)
ko("sahne kodu KLASIK betik (file:// ile acilan sayfada da calisir)",
   "import " not in TUM_JS and "export " not in TUM_JS)
ko("sahne kodunda innerHTML/eval yok",
   not any(x in TUM_JS for x in ("innerHTML", "eval(", "new Function")))
ko("sahne secimi sunucuya gitmiyor (localStorage'a bile yazmiyor)",
   "localStorage" not in TUM_JS)
# GIZLILIK (A78): site "tema secimin yalnizca bu tarayicida, sunucuya
# gonderilmez" diyor. Yalniz secilen temanin dosyasini indirmek o sozu
# bozardi: istegin adi temayi soyler. Dordu de herkese iniyor. Davranisi
# `sahne_deneme.mjs` olcuyor (7 tema durumunda istek listesi ayni mi);
# burada sozun sayfada durdugu olculuyor ki ikisi birlikte dussun.
ko("sayfadaki soz duruyor: tema secimi sunucuya gonderilmez",
   re.search(r"Tema se\u00e7imin.*?sunucuya g\u00f6nderilmez",
             oku("docs/hesapla.html"), re.S) is not None)
ko("sahne dosyalari temaya BAKILMADAN isteniyor",
   "SAHNELI.forEach(function (ad) {" in SAHNE_JS)
# Boyut. Dosya her ziyaretciye iniyor, o yuzden olculen sey ag uzerinden
# GIDEN bayt (sikistirilmis). Ham boyut da sinirli: indirilen sonuc
# paketine giriyor (tavan 90 MiB).
_ham = _zip = 0
for _ad in ["sahneler.js"] + [f"sahne-{x}.js" for x in BEKLENEN]:
    _b = (KOK / "docs" / _ad).read_bytes()
    _ham += len(_b)
    _zip += len(gzip.compress(_b, 9))
ko(f"bes dosya birlikte, inen boyut ({_zip / 1000:.0f} kB < 80 kB)",
   _zip < 80_000, str(_zip))
ko(f"bes dosya birlikte, ham boyut ({_ham / 1000:.0f} kB < 250 kB)",
   _ham < 250_000, str(_ham))

# --------------------------------------------------------------------------
print("\n4) Uc sayfa da sahneyi yukluyor, paket cevrimdisi calisiyor")
# --------------------------------------------------------------------------
for yol in ("docs/hesapla.html", "src/07_yayinla.py", "src/kapak.py"):
    ko(f"{yol} sahne betigini yukluyor", 'src="sahneler.js"' in oku(yol))
ko("sahne betigi ERTELENMIS yukleniyor (sayfanin acilisi gecikmesin)",
   re.search(r'src="sahneler\.js" defer', oku("docs/hesapla.html")) is not None)
ko("sahne dosyasi ORTAK listede (indirilen paket cevrimdisi calissin)",
   '"sahneler.js"' in oku("src/07_yayinla.py"))
_ortak = re.search(r"ORTAK_DOSYALAR = \(([^)]*)\)", oku("src/07_yayinla.py"))
for _s in BEKLENEN:
    ko(f"sahne-{_s}.js de ORTAK listede",
       _ortak is not None and f'"sahne-{_s}.js"' in _ortak.group(1))

# Yayindaki ornek sayfalar: hem betigi yuklemeli hem de kopyalari TAZE
# olmali. Bu denetim 25 Aralik'ta gercek bir bayatlik buldu:
# `docs/<hedef>/tema.js` kopyalari 66 satir geride kalmisti (A72'nin dil
# destegi o sayfalara hic gitmemis), ve bunu olcen hicbir sey yoktu.
HEDEFLER = ["ache", "egfr", "maob", "met", "vegfr2"]
for h in HEDEFLER:
    s = KOK / "docs" / h / "sonuc.html"
    if not s.is_file():
        continue
    ko(f"docs/{h}/sonuc.html sahne betigini yukluyor",
       'src="sahneler.js"' in s.read_text(encoding="utf-8"))
    for ad in ["tema.js", "temalar.css", "sahneler.js"] + [
            f"sahne-{x}.js" for x in BEKLENEN]:
        q = KOK / "docs" / h / ad
        ko(f"docs/{h}/{ad} kaynakla BIREBIR ayni (bayat kopya yok)",
           q.is_file() and q.read_bytes() == (KOK / "docs" / ad).read_bytes(),
           "yok" if not q.is_file() else "icerik farkli")

# --------------------------------------------------------------------------
print("\n5) FIGURUN USTUNDEKI METIN okunuyor mu (WCAG 2.1 AA, olculuyor)")
# --------------------------------------------------------------------------
# A74 maddesi bunu acikca istiyordu: "test_tema.py metin ile zemin ciftini
# olcuyor; FIGURUN USTUNE BINEN metni olcmez, kod oturumu bunu ayrica ele
# almali."
#
# A78'E KADAR hesap figurun RENGINE dayaniyordu: "hicbir figur EN_KOYU'dan
# koyu cizilmez". Yeni sahnelerin beyaz kari, gunes isini, ay isigi var;
# o varsayim artik tutmaz. Yerine daha siki ve daha sade bir hesap kondu:
# metnin arkasinda BEMBEYAZ, tam opak bir figur dursun. Maske onu ne
# kadar kisarsa zemin beyaza o kadar yaklasir; metin yine okunmali.
# Boylece sahnenin icine hangi renk konursa konsun sonuc degismez.
_duz = _sahne_blok[_sahne_blok.index("  mask-image"):]
_platolar = [float("0." + x) for x in re.findall(
    r"rgba\(0, 0, 0, \.([0-9]+)\) calc\(50% [-+] var\(--i\)\)", _duz)]
ko("maskenin metin arkasindaki gucu CSS'ten okunabiliyor (iki kenar esit)",
   len(_platolar) == 2 and _platolar[0] == _platolar[1], str(_platolar))
ko("-webkit- onekli maske ile oneksiz olan AYNI",
   re.sub(r"\s+", " ", _duz.split("mask-image:")[1].split(";")[0])
   == re.sub(r"\s+", " ",
             _sahne_blok.split("-webkit-mask-image:")[1].split(";")[0]))

if _platolar:
    GUC = max(_platolar)

    def _renk(d):
        d = d.strip().lstrip("#")
        return tuple(int(d[i:i + 2], 16) for i in (0, 2, 4))

    def _parlaklik(r):
        def f(x):
            x = x / 255
            return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
        a, b, c = (f(v) for v in r)
        return 0.2126 * a + 0.7152 * b + 0.0722 * c

    def _karsitlik(a, b):
        la, lb = _parlaklik(a), _parlaklik(b)
        return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)

    def _blok(secici):
        i = CSS.find(secici)
        j = CSS.index("{", i)
        k = CSS.index("}", j)
        return dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", CSS[j:k]))

    _TEMEL = _blok(":root {")
    for _s in _sahneli:
        _p = {**_TEMEL, **_blok(f':root[data-tema="{_s}"] {{')}
        _yeni = tuple(round(z * (1 - GUC) + 255 * GUC) for z in _renk(_p["--zemin"]))
        _sonuc = {m: _karsitlik(_renk(_p[m]), _yeni)
                  for m in ("--yazi", "--soluk", "--bag", "--mur")}
        ko(f"'{_s}': arkada BEMBEYAZ figur dursa bile metin okunuyor "
           f"(en dusuk {min(_sonuc.values()):.2f}, sinir 4.5)",
           min(_sonuc.values()) >= 4.5,
           ", ".join(f"{a}={b:.2f}" for a, b in _sonuc.items()))

# Sekme seridi sahnede yari saydam (buzlu cam). En kotu durum figur
# degil SAYFANIN KENDISI: altindan beyaz zeminli molekul cizimi geciyor.
_serit = re.search(r"\.sekme-serit \{\s*background: color-mix\(in srgb, "
                   r"var\(--zemin\) (\d+)%, transparent\)", CSS)
ko("sekme seridinin dolulugu CSS'ten okunabiliyor", _serit is not None)
if _serit:
    _acik = 1 - int(_serit.group(1)) / 100
    for _s in _sahneli:
        _p = {**_TEMEL, **_blok(f':root[data-tema="{_s}"] {{')}
        _alt = tuple(round(z * (1 - _acik) + 255 * _acik)
                     for z in _renk(_p["--zemin"]))
        _k = min(_karsitlik(_renk(_p[m]), _alt) for m in ("--yazi", "--soluk"))
        ko(f"'{_s}': altindan bembeyaz cizim gecerken sekme adi okunuyor "
           f"({_k:.2f}, sinir 4.5)", _k >= 4.5)

# WCAG 2.3.1: saniyede uc kezden sik yanip sonen hicbir sey olmamali.
# Parlaklik `sin(zaman * hiz)` ile degisiyor; hiz / (2*pi) = saniyedeki
# yanip sonme. Dosyadaki en hizli iki kaynak: yildiz pariltisi ve havai
# fisegin sonundaki citirdama.
_yildiz_hiz = re.search(r"h: r\(1, ([0-9.]+)\)", SAHNE_DOSYA["gece"])
_citir_hiz = re.search(r"sin\(f\.t \* ([0-9.]+) \+ p\.f \* 9\)",
                       SAHNE_DOSYA["yilbasi"])
for _ad, _m in (("yildiz pariltisi", _yildiz_hiz),
                ("havai fisek citirtisi", _citir_hiz)):
    ko(f"{_ad} 3 Hz'in altinda (WCAG 2.3.1)",
       _m is not None and float(_m.group(1)) / 6.2832 < 3,
       _m.group(1) if _m else "hiz bulunamadi")

# --------------------------------------------------------------------------
print("\n6) Arat'in istedigi figurler GERCEKTEN kodda ve cagriliyor mu")
# ---------------------------------------------------------------------
# Arat 25 Aralik'ta dort sahneyi de "sade" buldu ve tek tek figur
# istedi. Burada her figurun hem cizim islevi hem de o islevin
# CAGRILDIGI yer araniyor: yalnizca tanimlanip hic cagrilmayan bir
# figur sahnede GORUNMEZ, yani "yazdim" demek yetmez.
# A78'den beri her sahne kendi dosyasinda; bolum = dosya.
_bolum = SAHNE_DOSYA


def _cagriliyor(kaynak, islev):
    """Tanimi disinda en az bir kez geciyor mu."""
    return (f"function {islev}(" in kaynak
            and len(re.findall(rf"\b{islev}\(", kaynak)) >= 2)


ISTENEN = {
    "yilbasi": [("ren geyikli kizak", "_kizak_ciz"),
                ("hediye kutusu", "_hediye_ciz"),
                ("zencefilli kurabiye", "_kurabiye_ciz")],
    "deniz": [("batik tahta gemi", "_gemi_ciz"),
              ("deniz yildizi", "_deniz_yildizi"),
              ("deniz kabugu", "_kabuk_ciz"),
              ("yengec", "_yengec_ciz"),
              ("kopekbaligi", "_kopek_ciz"),
              ("denizalti", "_denizalti_ciz")],
    "gece": [("gece ejderhasi", "_ejder_ciz"),
             ("ejderhanin kanadi", "_kanat")],
    "molekul": [("uc boyutlu molekul", "_molekul_ciz"),
                ("DNA sarmali", "_dna_ciz")],
}
for _s, _liste in ISTENEN.items():
    for _insan, _islev in _liste:
        ko(f"'{_s}': {_insan} hem tanimli hem CAGRILIYOR",
           _cagriliyor(_bolum[_s], _islev))

ko("yilbasinda KAR ZEMINI var (figurler havada durmuyor)",
   "d.kum = function" in _bolum["yilbasi"]
   and _bolum["yilbasi"].count("yer + kum(") >= 6)
ko("yilbasinda KIRMIZI kullaniliyor (Arat: 'kirmizi eksik')",
   all(x in _bolum["yilbasi"] for x in ('"#c9242b"', '"#d63a3a"')))
ko("denizde KUM seridi var", "kum(x)" in _bolum["deniz"])
ko("denizde hazine geminin ICINDE (ayri figur degil)",
   _cagriliyor(_bolum["deniz"], "_sandik_ciz")
   and _cagriliyor(_bolum["deniz"], "_gemi_ciz"))
ko("denizde IKI TUR kaplumbaga var (Caretta + Chelonia mydas)",
   "caretta" in _bolum["deniz"].lower() and "mydas" in _bolum["deniz"].lower()
   and _cagriliyor(_bolum["deniz"], "_kaplumbaga_ciz"))
ko("kaplumbagalar artik SUREKLI sahnede (nadir degil)",
   "kaplumbaga_bekle" not in TUM_JS)
ko("molekulde benzen halkasi var", "benzen:" in _bolum["molekul"])
ko("gecede plazma atisi hedefe gidiyor",
   "d.plazma.push" in _bolum["gece"] and "hx: n.x" in _bolum["gece"])
# Tiklamaya karsilik: motor sahnenin kendi kancasini cagirmali.
ko("tiklama sahnenin kendi karsiligina ulasiyor",
   "SAHNE[sahne].tiklandi" in SAHNE_JS)
for _s in BEKLENEN:
    ko(f"'{_s}' sahnesinin tiklama karsiligi var",
       "tiklandi:" in _bolum.get(_s, ""))
# Ejderha BIZIM tasarimimiz: kodda bir filmin karakteri gecmemeli.
ko("ejderha ozgun (telifli karakter adi kodda yok)",
   not any(x in TUM_JS.lower()
           for x in ("toothless", "dissiz", "night fury", "httyd")))

# --------------------------------------------------------------------------
print("\n6b) Ekranda BILGI diye duran seyler dogru mu (A78)")
# --------------------------------------------------------------------------
# Moleküller sahnesi molekul adi ve bir cumle gosteriyor; Gece sahnesi
# takimyildiz adi ve ayin evresini. Bunlar sus degil IDDIA: yanlis
# cizilmis bir molekul, kimya bilen bir ziyaretci icin sitenin geri
# kalanini da supheli yapar. Atomlar dosyadan sayilip formulle
# karsilastiriliyor; her atomun bag sayisi da denetleniyor.
FORMUL = {"temozolomid": "C6H6N6O2", "marizomib": "C15H20ClNO4",
          "sitarabin": "C9H13N3O5", "fascaplysin": "C18H11N2O",
          "aeroplysinin": "C9H9Br2NO3", "benzen": "C6H6"}
# Fascaplysin bir katyon: halkadaki dort bagli azot N+ olarak 4 bag tasir.
DEGER = {"C": {4}, "H": {1}, "N": {3}, "O": {2}, "Br": {1}, "Cl": {1}}
_ham_mol = dict((a, (b, c)) for a, b, c in re.findall(
    r'^    ([a-z]+): \["([^"]+)",\s*"([^"]+)"\],', _bolum["molekul"], re.M))
ko("alti molekulun hepsi dosyadan okunabildi",
   sorted(_ham_mol) == sorted(FORMUL), str(sorted(_ham_mol)))
for _ad, (_atom, _bag) in sorted(_ham_mol.items()):
    _e = [x.split()[0] for x in _atom.split(";")]
    _say = {}
    for x in _e:
        _say[x] = _say.get(x, 0) + 1
    _bekl = {a: int(n or 1) for a, n in
             re.findall(r"([A-Z][a-z]?)(\d*)", FORMUL[_ad])}
    ko(f"{_ad}: atom sayilari {FORMUL[_ad]} ile ayni", _say == _bekl, str(_say))
    _top = [0] * len(_e)
    for x in _bag.split(";"):
        _i, _j, _n = map(int, x.split())
        _top[_i] += _n
        _top[_j] += _n
    _izin = {**DEGER, "N": {3, 4}} if _ad == "fascaplysin" else DEGER
    _bozuk = [f"{e}{i}={t}" for i, (e, t) in enumerate(zip(_e, _top))
              if t not in _izin[e]]
    ko(f"{_ad}: her atomun bag sayisi dogru", not _bozuk, str(_bozuk))
ko("glioblastom ilaci icin SONUC da yaziyor (marizomib yasam suresini "
   "uzatmadi: DOI 10.1093/neuonc/noae053)",
   "uzatmad\u0131" in _bolum["molekul"] and "did not extend survival" in _bolum["molekul"])
# Ayin evresi: bilinen iki dolunay ve bir yeni ay ile sinaniyor.
_ev = re.search(r"Date\.now\(\) / 864e5 - ([0-9.]+)\) / ([0-9.]+)", _bolum["gece"])
ko("ay evresi formulu okunabildi", _ev is not None)
if _ev:
    from datetime import datetime, timezone

    def _evre(*t):
        g = datetime(*t, tzinfo=timezone.utc).timestamp() / 86400
        return ((g - float(_ev.group(1))) / float(_ev.group(2))) % 1

    # 21 Ocak 2000 04:40 ve 28 Agustos 2026 04:18 dolunay; 12 Agustos
    # 2026 17:37 yeni ay (tam gunes tutulmasi). Ortalama ay kullanildigi
    # icin yarim gune yakin sapma normal: sinir 0.03 evre = 0,9 gun.
    for _t, _h, _isim in (((2000, 1, 21, 4, 40), 0.5, "dolunay 21.01.2000"),
                          ((2026, 8, 28, 4, 18), 0.5, "dolunay 28.08.2026"),
                          ((2026, 8, 12, 17, 37), 0.0, "yeni ay 12.08.2026")):
        _f = abs((_evre(*_t) - _h + 0.5) % 1 - 0.5)
        ko(f"ay evresi {_isim} icin tutuyor (sapma {_f * 29.53:.1f} gun)",
           _f < 0.03)
# Ekrandaki her ad ve cumle iki dilde de var mi (A72).
_yazi = re.search(r"const YAZI = \{(.*?)\n  \};", _bolum["molekul"], re.S)
ko("her molekulun dort metni var (tr ad, tr cumle, en ad, en cumle)",
   _yazi is not None and sorted(
       a for a, b in re.findall(r"^    ([a-z]+): \[(.*)\],$", _yazi.group(1), re.M)
       if len(re.findall(r'"[^"]+"', b)) == 4) == sorted(FORMUL))

# --------------------------------------------------------------------------
print("\n7) Betik GERCEKTEN kosuyor mu (sahte DOM icinde)")
# --------------------------------------------------------------------------
node = shutil.which("node")
if not node:
    atlandi += 1
    print("  [ATLANDI] node bulunamadi: sahne betigi KOSTURULMADI "
          "(bu 'gecti' DEGILDIR)")
else:
    r = subprocess.run([node, str(KOK / "tests" / "sahne_deneme.mjs"), str(KOK)],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=300)
    son = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    m = re.search(r"(\d+) denetim, (\d+) basarisiz", son)
    ko("sahne denemesi bitti (son satir okunabildi)", bool(m),
       (r.stderr or r.stdout)[-400:])
    if m:
        ko(f"sahne denemesi: {m.group(1)} denetimin hepsi gecti",
           r.returncode == 0 and m.group(2) == "0" and int(m.group(1)) >= 80,
           "\n".join(l for l in r.stdout.splitlines() if "[HATA]" in l)[:600])
        gecti += int(m.group(1)) - 2     # denemenin kendi denetimleri
        print(f"  (yukaridaki {m.group(1)} denetim sahte DOM icinde kostu)")

print(f"\n{'=' * 60}")
print(f"  GECTI: {gecti}   BASARISIZ: {basarisiz}   ATLANDI: {atlandi}")
print("=" * 60)
sys.exit(1 if basarisiz else 0)
