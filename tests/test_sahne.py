#!/usr/bin/env python3
"""
test_sahne.py — TEMA SAHNELERI (A74).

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

METIN ARAMASI YETMEZ: betigin gercekten kostugunu olcmek icin
`tests/sahne_deneme.mjs` sahte bir DOM kuruyor ve `sahneler.js`i orada
kosturuyor. Node yoksa o bolum ATLANIR ve bu ACIKCA yazilir -- atlanan
sey "gecti" degildir.
"""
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
   re.search(r"@media print \{ \.onko-sahne \{ display: none", CSS) is not None)
ko("hareketi azalt kuralinda sahne ayrica soluk",
   re.search(r"prefers-reduced-motion: reduce\)\s*\{\s*\.onko-sahne", CSS)
   is not None)
ko("dar ekranda maske yerine genel solgunluk (kenar boslugu yok)",
   re.search(r"max-width: 900px\)\s*\{\s*\.onko-sahne", CSS) is not None)
# Maskenin SOLGUN PLATOSU metin sutununun tamamini ortmeli. Ortmezse
# sutunun dis kenarindaki yazi, figurun daha parlak oldugu rampaya
# denk gelir ve asagidaki karsitlik hesabi yaniltici olur. Iki sayi da
# dosyalardan okunuyor: sutun genisligi hesapla.html'den, plato
# temalar.css'ten.
_sutun = re.search(r"\.kutu \{ max-width:\s*([0-9.]+)rem",
                   oku("docs/hesapla.html"))
_plato = re.findall(r"rgba\(0, 0, 0, \.[0-9]+\) calc\(50% \+ ([0-9.]+)rem\)",
                    _sahne_blok)
ko("maskenin solgun platosu metin sutununu TAMAMEN ortuyor",
   bool(_sutun and _plato)
   and float(_plato[0]) >= float(_sutun.group(1)) / 2,
   f"sutun yarisi={float(_sutun.group(1)) / 2 if _sutun else '?'}rem, "
   f"plato={_plato[0] if _plato else '?'}rem")

# --------------------------------------------------------------------------
print("\n3) Pil, performans ve gizlilik")
# --------------------------------------------------------------------------
ko("sekme gizliyken dongu duruyor",
   "visibilitychange" in SAHNE_JS and "document.hidden" in SAHNE_JS
   and "cancelAnimationFrame" in SAHNE_JS)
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
       yasak not in SAHNE_JS)
ko("sahne kodu KLASIK betik (file:// ile acilan sayfada da calisir)",
   "import " not in SAHNE_JS and "export " not in SAHNE_JS)
ko("sahne kodunda innerHTML/eval yok",
   not any(x in SAHNE_JS for x in ("innerHTML", "eval(", "new Function")))
ko("sahne secimi sunucuya gitmiyor (localStorage'a bile yazmiyor)",
   "localStorage" not in SAHNE_JS)
# Boyut: sonuc paketi tavani 90 MiB; sahne dosyasi oranla kucuk kalmali.
# Tavan 25 Aralik ikinci turda 40 kB'den 75 kB'ye cikti: Arat sahneleri
# "sade" buldu ve her sahneye figur eklendi (yilbasina ren geyikli
# kizak, hediye, kar kumesi, kurabiye; denize kum, yildiz, kabuk,
# yengec, batik gemi, hazine, iki tur kaplumbaga, kopekbaligi,
# denizalti; gokyuzune ejderha; molekule benzen halkasi). Hepsi KOD
# olarak duruyor, yani disaridan hicbir sey inmiyor; dosya bir kez
# iniyor ve onbellege giriyor.
_boy = (KOK / "docs" / "sahneler.js").stat().st_size
ko(f"sahne dosyasi kucuk ({_boy // 1024} kB < 75 kB)", _boy < 75 * 1024,
   str(_boy))

# --------------------------------------------------------------------------
print("\n4) Uc sayfa da sahneyi yukluyor, paket cevrimdisi calisiyor")
# --------------------------------------------------------------------------
for yol in ("docs/hesapla.html", "src/07_yayinla.py", "src/kapak.py"):
    ko(f"{yol} sahne betigini yukluyor", 'src="sahneler.js"' in oku(yol))
ko("sahne betigi ERTELENMIS yukleniyor (sayfanin acilisi gecikmesin)",
   re.search(r'src="sahneler\.js" defer', oku("docs/hesapla.html")) is not None)
ko("sahne dosyasi ORTAK listede (indirilen paket cevrimdisi calissin)",
   '"sahneler.js"' in oku("src/07_yayinla.py"))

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
    for ad in ("tema.js", "temalar.css", "sahneler.js"):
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
# Hesap: figur, metnin arkasindaki zemini kendi rengine dogru ACAR. Ne
# kadar acacagi uc sayinin carpimi:
#     tuvalin opakligi (temalar.css)  x  maske (orta sutun)  x  EN_KOYU
# Sonra o YENI zemin ile metin rengi arasindaki WCAG karsitligi
# olculuyor. Butun temalar ve butun tema renkleri deneniyor (herhangi
# biri bir figur rengi olarak kullanilabilir).
#
# METNIN NEREDE OLDUGU (25 Aralik, ikinci tur): ilk turda kenar
# boslugundaki figur de metnin altindaymis gibi hesaplanmisti. Oysa
# sayfadaki butun metin `.kutu` icinde, yani ortadaki 48rem'lik
# sutunda; kenar boslugunda hicbir yazi YOK. Bunu varsaymiyoruz,
# ASAGIDA OLCUYORUZ: maskenin solgun platosu sutunun tamamini
# kapsiyor mu? Kapsiyorsa metin icin baglayici durum orta sutun ve
# dar ekran; kenar boslugu figurler icin serbest kaliyor. Arat
# sahneleri "sade" buldugu icin belirginlik oraya kondu.
_tavan = re.search(r"var EN_KOYU = ([0-9.]+);", SAHNE_JS)
ko("sahne kodunda olculmus bir saydamlik tavani var (EN_KOYU)",
   _tavan is not None)


def _oran(metin):
    """CSS'teki '.55' / '.3' gibi bir sayiyi okur."""
    return float("0." + metin) if metin else 0.0


_blok_sahne = CSS[CSS.index(".onko-sahne {"):]
_blok_sahne = _blok_sahne[:_blok_sahne.index("}")]
_opak = re.search(r"opacity: \.([0-9]+)", _blok_sahne)
_maske = re.search(r"rgba\(0, 0, 0, \.([0-9]+)\)", _blok_sahne)
_dar = re.search(r"max-width: 900px\)[^}]*?opacity: \.([0-9]+)", CSS, re.S)
ko("katmanin uc sayisi da CSS'ten okunabiliyor (opaklik, maske, dar ekran)",
   all((_opak, _maske, _dar)))

if _tavan and _opak and _maske and _dar:
    TAVAN = float(_tavan.group(1))
    KATMANLAR = {
        "genis ekran, orta sutun": _oran(_opak.group(1)) * _oran(_maske.group(1)),
        "dar ekran (maske yok)": _oran(_dar.group(1)),
    }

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
        _zemin = _renk(_p["--zemin"])
        _kotu = []
        for _yer, _ka in KATMANLAR.items():
            _a = _ka * TAVAN
            for _dv, _deger in _p.items():
                if not _deger.strip().startswith("#"):
                    continue          # gradyan vb. figur rengi olamaz
                _yeni = tuple(round(z * (1 - _a) + f * _a)
                              for z, f in zip(_zemin, _renk(_deger)))
                for _metin in ("--yazi", "--soluk"):
                    _o = _karsitlik(_renk(_p[_metin]), _yeni)
                    if _o < 4.5:
                        _kotu.append(f"{_yer}/{_dv}: {_metin}={_o:.2f}")
        ko(f"'{_s}' sahnesinde figurun ustundeki metin hala okunuyor "
           f"(en kotu durum >= 4.5)", not _kotu, "; ".join(_kotu[:3]))

# WCAG 2.3.1: saniyede uc kezden sik yanip sonen hicbir sey olmamali.
# Yildizin parlakligi `Math.sin(zaman * hiz)` ile degisiyor; en hizli
# yildizin `hiz`i 2.2 rad/sn, yani 2.2/(2*pi) = 0.35 Hz. Sinirin onda
# biri bile degil. Burada olculen sey o katsayinin buyumedigi.
_yildiz_hiz = re.search(r"hiz: rastgele\(0\.6, ([0-9.]+)\)", SAHNE_JS)
ko("yanip sonme 3 Hz'in COK altinda (WCAG 2.3.1)",
   _yildiz_hiz is not None and float(_yildiz_hiz.group(1)) / 6.2832 < 0.5,
   _yildiz_hiz.group(1) if _yildiz_hiz else "yildiz hizi bulunamadi")

# --------------------------------------------------------------------------
print("\n6) Arat'in istedigi figurler GERCEKTEN kodda ve cagriliyor mu")
# ---------------------------------------------------------------------
# Arat 25 Aralik'ta dort sahneyi de "sade" buldu ve tek tek figur
# istedi. Burada her figurun hem cizim islevi hem de o islevin
# CAGRILDIGI yer araniyor: yalnizca tanimlanip hic cagrilmayan bir
# figur sahnede GORUNMEZ, yani "yazdim" demek yetmez.
_bolum = {}
_sinir = [(ad, SAHNE_JS.index(f'SAHNE.{ad} = {{')) for ad in _sahneli
          if f'SAHNE.{ad} = {{' in SAHNE_JS]
_sinir.sort(key=lambda x: x[1])
for _i, (_ad, _bas) in enumerate(_sinir):
    _son = _sinir[_i + 1][1] if _i + 1 < len(_sinir) else len(SAHNE_JS)
    _bolum[_ad] = SAHNE_JS[_bas:_son]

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
    "gece": [("gece ejderhasi", "_ejder_ciz")],
}
for _s, _liste in ISTENEN.items():
    for _insan, _islev in _liste:
        ko(f"'{_s}': {_insan} hem tanimli hem CAGRILIYOR",
           f"function {_islev}(" in SAHNE_JS and _islev in _bolum.get(_s, ""))

ko("yilbasinda KAR KUMELERI var (figurler havada durmuyor)",
   "d.kume" in _bolum.get("yilbasi", ""))
ko("yilbasinda KIRMIZI kullaniliyor (Arat: 'kirmizi eksik')",
   "--uyari-kenar" in _bolum.get("yilbasi", ""))
ko("denizde KUM seridi var", "kum_tepe" in _bolum.get("deniz", ""))
ko("denizde hazine geminin ICINDE (ayri figur degil)",
   "hazine" in SAHNE_JS.lower() and "_gemi_ciz" in _bolum.get("deniz", ""))
ko("denizde IKI TUR kaplumbaga var (Caretta + Chelonia mydas)",
   "caretta" in SAHNE_JS.lower() and "mydas" in SAHNE_JS.lower()
   and "tur:" in _bolum.get("deniz", ""))
ko("kaplumbagalar artik SUREKLI sahnede (nadir degil)",
   "kaplumbaga_bekle" not in SAHNE_JS)
ko("molekulde benzen halkasi var", "halka" in _bolum.get("molekul", ""))
ko("gecede plazma atisi hedefe gidiyor",
   "plazma" in _bolum.get("gece", "") or "plazma" in SAHNE_JS)
# Tiklamaya karsilik: motor sahnenin kendi kancasini cagirmali.
ko("tiklama sahnenin kendi karsiligina ulasiyor",
   "SAHNE[sahne].tiklandi" in SAHNE_JS)
for _s in ("deniz", "yilbasi", "gece"):
    ko(f"'{_s}' sahnesinin tiklama karsiligi var",
       "tiklandi:" in _bolum.get(_s, ""))
# Ejderha BIZIM tasarimimiz: kodda bir filmin karakteri gecmemeli.
ko("ejderha ozgun (telifli karakter adi kodda yok)",
   not any(x in SAHNE_JS.lower()
           for x in ("toothless", "dissiz", "night fury", "httyd")))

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
           r.returncode == 0 and m.group(2) == "0" and int(m.group(1)) >= 40,
           "\n".join(l for l in r.stdout.splitlines() if "[HATA]" in l)[:600])
        gecti += int(m.group(1)) - 2     # denemenin kendi denetimleri
        print(f"  (yukaridaki {m.group(1)} denetim sahte DOM icinde kostu)")

print(f"\n{'=' * 60}")
print(f"  GECTI: {gecti}   BASARISIZ: {basarisiz}   ATLANDI: {atlandi}")
print("=" * 60)
sys.exit(1 if basarisiz else 0)
