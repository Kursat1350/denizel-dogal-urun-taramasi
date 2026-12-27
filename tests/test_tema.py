#!/usr/bin/env python3
"""
test_tema.py — TEMALAR ve SEKMELER (A62).

argv[1] = proje koku

Ne denetleniyor:
  * Her temada BUTUN renk degiskenleri var mi (eksik degisken, o temada
    bir kutunun okunmaz kalmasi demektir).
  * Renk ciftlerinin KARSITLIK ORANI olculuyor (WCAG 2.1): govde yazisi
    icin en az 4.5, buyuk/ikincil yazi ve kenar icin en az 3.0. Bu
    projede "guzel gorunsun" yetmez: olculmeyen sey iddia edilmez.
  * `tema.js`teki tema listesiyle `temalar.css`teki temalar AYNI mi.
  * Uc sayfa da ORTAK dosyalari kullaniyor mu ve kendi icine ham renk
    yazmis mi (yazarsa o renk temalarla degismez).
  * `sekme.js` sayfaya ARIA sekme kalibini kuruyor mu, innerHTML/eval
    kullaniyor mu.
"""
import os
import re
import sys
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


def oku(yol):
    return (KOK / yol).read_text(encoding="utf-8")


CSS = oku("docs/temalar.css")
TEMA_JS = oku("docs/tema.js")
SEKME_JS = oku("docs/sekme.js")

print("=" * 60)
print("  TEMALAR VE SEKMELER (A62)")
print("=" * 60)

# --------------------------------------------------------------------------
# 1) Degiskenler: her tema HEPSINI vermeli
# --------------------------------------------------------------------------
print("\n1) Tema degiskenleri")


def _blok(secici):
    """Bir CSS bloklarinin icindeki degiskenler."""
    i = CSS.find(secici)
    if i < 0:
        return {}
    j = CSS.index("{", i)
    k = CSS.index("}", j)
    return dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", CSS[j:k]))


TEMEL = _blok(":root {")
ko(f"varsayilan temada {len(TEMEL)} degisken var", len(TEMEL) >= 20,
   str(sorted(TEMEL))[:120])

# Renk olmayan degiskenler (ornek: --susleme bir gradyan) ayri tutuluyor.
# --susleme bir gradyan, --tuval ise 3B sahnenin zemini: sahne ACIK
# temada da koyu kaliyor (seritler ve etkilesim cizgileri koyu zemine
# gore secildi), bu yuzden temalar onu degistirmiyor.
RENK_DISI = {"--susleme", "--tuval"}
TEMALAR = sorted(set(re.findall(r':root\[data-tema="([a-z]+)"\]', CSS)))
ko(f"CSS'te {len(TEMALAR)} tema var: {', '.join(TEMALAR)}", len(TEMALAR) >= 4)

for t in TEMALAR:
    if t == "acik":
        continue          # acik tema varsayilanin kendisi
    b = _blok(f':root[data-tema="{t}"] {{')
    eksik = sorted(set(TEMEL) - set(b) - RENK_DISI)
    ko(f"'{t}' temasinda eksik degisken yok", not eksik, str(eksik))

# Cihaz koyu diyorsa (tema secilmemisken) da hepsi verilmeli.
_oto = _blok(":root:not([data-tema]) {")
ko("cihaz koyu kipinde eksik degisken yok",
   not sorted(set(TEMEL) - set(_oto) - RENK_DISI - {"--tuval"}),
   str(sorted(set(TEMEL) - set(_oto) - RENK_DISI - {"--tuval"})))


# --------------------------------------------------------------------------
# 2) KARSITLIK (WCAG 2.1 goreli parlaklik)
# --------------------------------------------------------------------------
print("\n2) Okunabilirlik (olculuyor, iddia edilmiyor)")


def _rgb(renk):
    r = renk.strip().lstrip("#")
    if len(r) == 3:
        r = "".join(c * 2 for c in r)
    return tuple(int(r[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _parlaklik(renk):
    def k(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (k(c) for c in _rgb(renk))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def karsitlik(a, b):
    la, lb = _parlaklik(a), _parlaklik(b)
    yuksek, alcak = max(la, lb), min(la, lb)
    return (yuksek + 0.05) / (alcak + 0.05)


# (yazi, zemin, en az) — govde yazisi 4.5, ikincil/buyuk yazi 3.0
CIFTLER = [
    ("--yazi", "--zemin", 4.5), ("--yazi", "--kart", 4.5),
    ("--yazi", "--kart-2", 4.5), ("--soluk", "--kart", 4.5),
    ("--soluk", "--zemin", 4.5), ("--mur", "--kart", 3.0),
    ("--bag", "--kart", 4.5), ("--bag", "--zemin", 4.5),
    ("--secili-yazi", "--secili-zemin", 4.5),
    ("--uyari-yazi", "--uyari-zemin", 4.5),
    ("--dikkat-yazi", "--dikkat-zemin", 4.5),
    ("--iyi-yazi", "--iyi-zemin", 4.5),
    ("--bilgi-yazi", "--bilgi-zemin", 4.5),
    ("--tus-yazi", "--tus-zemin", 4.5),
]
_kipler = [("açık (varsayılan)", TEMEL),
           ("cihaz koyu", {**TEMEL, **_oto})]
for t in TEMALAR:
    _kipler.append((t, {**TEMEL, **_blok(f':root[data-tema="{t}"] {{')}))

for ad, pal in _kipler:
    kotu = []
    for yazi, zemin, en_az in CIFTLER:
        if yazi not in pal or zemin not in pal:
            continue
        o = karsitlik(pal[yazi], pal[zemin])
        if o < en_az:
            kotu.append(f"{yazi}/{zemin}={o:.2f}<{en_az}")
    ko(f"'{ad}' temasinda okunamayan renk cifti yok", not kotu,
       "; ".join(kotu))


# --------------------------------------------------------------------------
# 3) Tek kaynak: liste iki yerde ayri olamaz
# --------------------------------------------------------------------------
print("\n3) Tek kaynak")

_js_temalar = sorted(a for a in re.findall(r'ad:\s*"([a-z]*)"', TEMA_JS) if a)
ko("tema.js listesi CSS ile ayni", _js_temalar == TEMALAR,
   f"js={_js_temalar} css={TEMALAR}")
ko("tema.js'te 'cihazin ayari' secenegi var (bos ad)",
   're.search' or 'ad: ""' in TEMA_JS)
ko("secim tarayicida saklaniyor (sunucuya gitmiyor)",
   "localStorage" in TEMA_JS and "fetch(" not in TEMA_JS)
ko("saklama kapaliysa cokmuyor (okurken de yazarken de try/catch)",
   TEMA_JS.count("catch") >= 2)
ko("gizlilik bolumu temanin saklandigini SOYLUYOR",
   "Tema seçimin" in oku("docs/hesapla.html"))

for yol in ("docs/hesapla.html", "src/07_yayinla.py", "src/kapak.py"):
    ko(f"{yol} ortak tema dosyasini kullaniyor", "temalar.css" in oku(yol))
    ko(f"{yol} ortak sekme kodunu kullaniyor", "sekme.js" in oku(yol))

# Ham renk: yalnizca BEYAZ cizim zemini kalabilir (SVG baglari siyah).
for yol, izin in (("docs/hesapla.html", {"#fff"}),
                  ("src/07_yayinla.py", {"#fff"}),
                  ("src/kapak.py", set())):
    metin = oku(yol)
    if yol.endswith(".py"):
        # Python dosyasinda yalnizca CSS metinlerine bakiyoruz: yorumlarda
        # ve ornek dizelerde renk gecebilir.
        parcalar = re.findall(r'CSS[A-Z_]*\s*=\s*"""(.*?)"""', metin, re.S)
        parcalar += re.findall(r"<style>(.*?)</style>", metin, re.S)
        metin = "\n".join(parcalar)
    else:
        metin = metin[metin.index("<style>"):metin.index("</style>")]
    renkler = sorted(set(re.findall(r"#[0-9a-fA-F]{3,8}\b", metin)) - izin)
    ko(f"{yol} kendi icine ham renk yazmiyor", not renkler, str(renkler))

ko("tek sayfa artik karanlik kipi kapatmiyor (CSS_TEK_KIP kalkti)",
   "CSS_TEK_KIP = " not in oku("src/kapak.py"))
ko("3B penceresinin olcusu TEK yerde (temalar.css)",
   ".poz-goruntu {" in CSS
   and "height: 440px" not in oku("src/07_yayinla.py")
   and "height:440px" not in oku("docs/hesapla.html"))
ko("pencere BUYUK (ekranin cogu) ve tam ekrani var",
   "72vh" in CSS and "poz-genis" in CSS and "poz-genis" in oku("docs/poz-bolum.js"))


# --------------------------------------------------------------------------
# 4) Sekmeler
# --------------------------------------------------------------------------
print("\n4) Sekmeler")

ko("sekme.js ARIA sekme kalibini kuruyor",
   all(x in SEKME_JS for x in ('"tablist"', '"tab"', '"tabpanel"',
                               "aria-selected", "aria-controls")))
ko("ok tuslariyla gezinme var",
   "ArrowRight" in SEKME_JS and "ArrowLeft" in SEKME_JS)
ko("sekme kodunda innerHTML/eval yok",
   not any(x in SEKME_JS for x in ("innerHTML", "eval(", "new Function")))
ko("tema kodunda innerHTML/eval yok",
   not any(x in TEMA_JS for x in ("innerHTML", "eval(", "new Function")))
ko("betikler KLASIK (file:// ile acilan sayfada da calissin)",
   "import " not in SEKME_JS and "export " not in SEKME_JS
   and "import " not in TEMA_JS and "export " not in TEMA_JS)
# Bolumler GORUNUR basliyor: betik inmezse sayfa tek akisa doner.
_hes = oku("docs/hesapla.html")
ko("bolumler HTML'de gizli baslamiyor (betik inmezse hicbir sey kaybolmaz)",
   'class="sekme-bolum" hidden' not in _hes and "hidden=" not in
   " hidden" not in re.sub(r"aria-hidden", "", _hes[
       _hes.index('data-sekme-ad="ana"'):_hes.index('id="panel-nasil"')]))
ko("sekme kodu TEK dosyada (sayfalar kendi kopyasini tasimiyor)",
   "function grubu_kur" not in _hes
   and "function grubu_kur" not in oku("docs/hesapla.js")
   and "function grubu_kur" not in oku("src/kapak.py"))

_sira = re.findall(r'data-sekme="([^"]+)"', _hes)
# Denetlenen sey SONUC ALT SEKMELERININ SIRASI. Eskiden sabit indisle
# (2:5) bakiliyordu; "Ek analizler" sekmesi eklenince indis kaydi ve
# denetim, sira bozulmadigi halde kaldi. Artik "Özet"in durdugu yerden
# olculuyor: yeni bir UST sekme bunu bir daha kirmasin.
_i_ozet = _sira.index("Özet") if "Özet" in _sira else -1
ko("kendi kosum sayfasinda sekme sirasi: Ozet, Adaylar, Yapilar, Grafikler",
   _i_ozet >= 0
   and _sira[_i_ozet:_i_ozet + 3] == ["Özet", "Adaylar", "Yapılar"],
   str(_sira))
_y7 = oku("src/07_yayinla.py")
_sira7 = [a for a in re.findall(r'data-sekme="([^"]+)"', _y7)
          if a not in ("2B çizimler", "3B poz")]   # bunlar IC sekme
ko("yayin sayfasinda ayni sira", _sira7[:3] == ["Özet", "Adaylar", "Yapılar"],
   str(_sira7))
_ic7 = re.findall(r'data-sekme-ad="([A-Za-z_-]+-yapi)"', _y7)
ko("2B ve 3B IC sekme (Arat'in karari: sekme icinde sekme)",
   bool(_ic7) and "2B çizimler" in _y7 and "3B poz" in _y7
   and "2B çizimler" in _sira and "3B poz" in _sira
   and 'data-sekme-ad="rapor-yapi"' in _hes)
# Sekme adlari kilavuzla ayni olmali: kilavuz "Grafikler" derken sekme
# "Figurler" olsaydi okuyan kisi aradigini bulamazdi.
import importlib.util as _ilu  # noqa: E402
_sp = _ilu.spec_from_file_location("y7", KOK / "src" / "07_yayinla.py")
_ym = _ilu.module_from_spec(_sp)
_sp.loader.exec_module(_ym)
_kilavuz = [a for a, _ in _ym.SEKME_KILAVUZU]
ko("kilavuzdaki adlar sekme adlariyla ayni", _kilavuz == _sira7[:5],
   f"kilavuz={_kilavuz} sekme={_sira7[:5]}")

# A79: telefonda sayfa yana kayiyordu (375 pikselde 425 olculdu).
print("\nTelefonda yana tasma (A79)")
ko("acilir liste satiri dar ekranda daralabiliyor",
   re.search(r"\.satir select \{[^}]*min-width:0;[^}]*max-width:100%",
             oku("docs/hesapla.html")) is not None)
for _y in ["src/07_yayinla.py", "docs/sonuclar.html"] + [
        f"docs/{h}/sonuc.html" for h in ("ache", "egfr", "maob", "met", "vegfr2")]:
    ko(f"{_y}: grafik izgarasi ekrandan genis olamiyor",
       "minmax(min(330px, 100%), 1fr)" in oku(_y)
       and "minmax(330px" not in oku(_y))

# A77: govde yazisi 16 px'e civiliydi, kullanicinin tarayicidaki "buyuk
# yazi" ayari sayfayi buyutmuyordu (WCAG 1.4.4). Yazi boyutlari artik
# `rem`; `rem` kok yazi boyutundan turer, yani kullanici 24 px derse
# sayfa da buyur. Tek bir `px` yazi boyutu geri gelirse o satir
# kullanicinin ayarini yok sayar, o yuzden hicbirine izin verilmiyor.
print("\nBuyuk yazi ayarina uyum (A77)")
_PX_YAZI = re.compile(r"font(?:-size)?:\s*[0-9.]+px")
for _y in ["src/07_yayinla.py", "src/kapak.py", "app/sonuclar.py",
           "docs/hesapla.html", "docs/sonuclar.html",
           "docs/index.html", "docs/ogren/index.html", "docs/site.css"] + [
        f"docs/{h}/sonuc.html" for h in ("ache", "egfr", "maob", "met", "vegfr2")]:
    _bulgu = _PX_YAZI.findall(oku(_y))
    ko(f"{_y}: yazi boyutu px'e civili degil", not _bulgu, f"bulunan={_bulgu[:3]}")
for _y in ["src/kapak.py", "docs/sonuclar.html", "docs/hesapla.html",
           "docs/site.css"]:
    ko(f"{_y}: govde yazisi 1rem",
       re.search(r"font:\s?1rem/1\.6", oku(_y)) is not None)
for _y in ["src/07_yayinla.py"] + [
        f"docs/{h}/sonuc.html" for h in ("ache", "egfr", "maob", "met", "vegfr2")]:
    ko(f"{_y}: govde yazisi 0.9375rem (15 px karsiligi)",
       "font: 0.9375rem/1.6" in oku(_y))

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
