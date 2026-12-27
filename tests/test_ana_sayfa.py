"""Giris sayfasi ve sitenin ortak parcalari (A84).

Olculenler: src/ana_sayfa.py, src/site_seridi.py, src/site_haritasi.py ve
bunlarin docs/ altindaki ciktilari.

NEDEN BU SUIT VAR: 27 Aralik 2026'da eski ana sayfa `sonuclar.html`ye
tasindi ve yerine kisa bir giris geldi. Uc sey sessizce bozulabilir:

  1. PAYLASILMIS ADRESLER (`onkosilico.me/#egfr`) yanlis yere duser.
  2. Giris sayfasi yanlis IZLENIM verir: yan hedefler ana hedef gibi
     gorunur, bir cumle tedavi vaadi gibi okunur, sayi elle yazilir.
  3. Tasinan sayfa ile arac sayfasi (Arat: "arayuzlerine dokunma")
     farkinda olmadan degisir.

argv[1] = proje koku
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree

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
    print("\n" + "-" * 70 + f"\n  {s}\n" + "-" * 70)


import ana_sayfa  # noqa: E402
import kapak  # noqa: E402
import sayfa_dili as SD  # noqa: E402
import site_haritasi  # noqa: E402
import site_seridi as SS  # noqa: E402
import sonuc_gorunumu as SG  # noqa: E402

DOCS = KOK / "docs"


def oku(ad):
    return (DOCS / ad).read_text(encoding="utf-8")


def dil_izsiz(s):
    return re.sub(r' data-dil(?:-s|-koru)?="[^"]*"', "", s)


def duz(s):
    s = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


GIRIS, SONUC, ARAC = oku("index.html"), oku("sonuclar.html"), oku("hesapla.html")
OGREN = {"ogren/" + p.name: p.read_text(encoding="utf-8")
         for p in sorted((DOCS / "ogren").glob("*.html"))}
YENI = {"index.html": GIRIS, **OGREN}
HEDEFLER = [a for a in kapak.H.KATALOG if kapak.yerlesim_bul(a, DOCS)]

# ---------------------------------------------------------------------
baslik("1) Yayindaki giris, ureticinin ciktisiyla ayni")
ko("yayinda bes hedef var", len(HEDEFLER) == 5, str(HEDEFLER))
kosumlar = [kapak.kosum_bilgisi(a, DOCS) for a in HEDEFLER]
if "ogren/index.html" in OGREN and len(OGREN) == 1:
    yeni = SD.anahtarla_guvenli(ana_sayfa.sayfa_html(
        kosumlar, [], SS.alan_oku(DOCS)))
    # Hedeflerin SIRASI kapak.main'den geliyor; burada satirlar kume olarak
    # karsilastiriliyor ki test sirayi ikinci kez tanimlamasin.
    def satirlar(s):
        s = re.sub(r"var hedefler = \[[^\]]*\]", "", s)
        return sorted(re.findall(r"<li><a href=.*?</a></li>|[^\n]+", s))
    ko("elle degistirilmemis ve eskimemis",
       satirlar(yeni) == satirlar(GIRIS),
       "python src/kapak.py --cikti docs --kok docs")
ko("tasinan sayfanin adi iki dosyada ayni (tek kaynak)",
   SS.SONUCLAR == kapak.SAYFA_ADI)

# ---------------------------------------------------------------------
baslik("2) Iki kapi ve serit")
for hedef, ad in ((SS.ARAC, "Molekülünü tara"), (SS.OGREN, "Öğren")):
    ko(f"kapi: {ad} -> {hedef}", re.search(
        rf'<a class="kapi[^"]*" href="{re.escape(hedef)}"><h2>{ad}</h2>',
        dil_izsiz(GIRIS)) is not None)
for ad, s in YENI.items():
    onek = "../" if "/" in ad else ""
    d = dil_izsiz(s)
    serit = re.search(r'<nav class="serit".*?</nav>', d, re.S)
    baglar = re.findall(r'<a [^>]*href="([^"]+)"', serit.group(0)) if serit else []
    ko(f"{ad}: seritte ana sayfa, Ogren, Sonuclar ve arac",
       baglar == [onek + y for y in
                  (SS.GIRIS, SS.OGREN, SS.SONUCLAR, SS.ARAC)], str(baglar))
    kirik = [b for b in re.findall(r'(?:href|src)="([^"#]+)', d)
             if not re.match(r"https?:", b)
             and not (DOCS / ad).parent.joinpath(b.split("?")[0]).is_file()]
    ko(f"{ad}: kirik bag yok", not kirik, str(kirik[:5]))

# ---------------------------------------------------------------------
baslik("3) Eski adresler")
betik = re.search(r"<head>.*?<script>(\(function.*?)</script>", GIRIS, re.S)
ko("tasima betigi <head>de ve ertelenmeden", betik is not None)
gomulu = json.loads(re.search(r"var hedefler = (\[[^\]]*\])",
                              betik.group(1)).group(1)) if betik else []
ko("betikteki hedefler yayindakilerle ayni", sorted(gomulu) == sorted(HEDEFLER))
node = shutil.which("node")
if node and betik:
    sahte = """
const sonuc = {};
for (const h of %s) {
  let gidilen = null; const dinleyen = {};
  const location = {hash: h, search: "", replace: u => { gidilen = u; }};
  Object.defineProperty(location, "href", {set: u => { gidilen = u; }});
  const window = {location, addEventListener: (a, f) => { dinleyen[a] = f; }};
  new Function("window", "location", "addEventListener", %s)(
      window, location, window.addEventListener);
  sonuc[h] = gidilen;
}
console.log(JSON.stringify(sonuc));
"""
    denenen = ["#" + a for a in HEDEFLER] + ["", "#", "#yok", "#constructor"]
    r = subprocess.run([node, "-e", sahte % (json.dumps(denenen),
                                             json.dumps(betik.group(1)))],
                       capture_output=True, encoding="utf-8", timeout=60)
    s = json.loads(r.stdout) if r.returncode == 0 else {}
    for a in HEDEFLER:
        ko(f"/#{a} -> sonuclar.html#{a}",
           s.get("#" + a) == f"{SS.SONUCLAR}#{a}", s.get("#" + a) or r.stderr[-300:])
    ko("baska bir # isareti ziyaretciyi tasimiyor",
       bool(s) and all(s[h] is None for h in ("", "#", "#yok", "#constructor")),
       str(s))
else:
    print("  [ATLANDI] node yok: tasima betigi KOSTURULMADI")

# ---------------------------------------------------------------------
baslik("4) Giris yanlis izlenim vermiyor")
d = dil_izsiz(GIRIS)
yan = re.search(r'<section class="hedefler yan">(.*?)</section>', d, re.S)
ana = re.search(r'<section class="hedefler">(.*?)</section>', d, re.S)
ko("ana ve yan hedefler AYRI bolumlerde", bool(yan) and bool(ana))
if yan and ana:
    ana_l, yan_l = ([re.search(r"#(\w+)", b).group(1) for b in
                     re.findall(r'href="([^"]+)"', x.group(1))]
                    for x in (ana, yan))
    ab, yb = kapak.hedefleri_ayir(kosumlar)[:2]
    ko("ayrim katalogdaki ayrim",
       sorted(ana_l) == sorted(b["anahtar"] for b in ab)
       and sorted(yan_l) == sorted(b["anahtar"] for b in yb),
       f"{ana_l} {yan_l}")
    ko("yan hedeflerin ustunde 'ilac aranmadi' yaziyor",
       "ilaç aranmadı" in yan.group(1).split("<ul")[0])
ko("tedavi degildir uyarisi sayfada",
   "bilgisayar tahminidir, tedavi değildir" in duz(GIRIS))
ko("tarama yolunun yeni oldugu ve kac molekulle denendigi yaziyor",
   "yalnızca 10 molekülle denendi" in duz(GIRIS))
for b in kosumlar:
    satir = re.search(rf'<a href="sonuclar\.html#{b["anahtar"]}">(.*?)</a>', d,
                      re.S)
    y = duz(satir.group(1)) if satir else ""
    ko(f"{b['anahtar']}: bilesik sayisi ve ilac kosumdan",
       f"{b['aday']} bileşik" in y
       and b["referans"].replace("_control", "") in y, y)
    ko(f"{b['anahtar']}: ic isaret (_control) gosterilmiyor", "_control" not in y)
VAAT = re.compile(r"(?i)tedavi ed(er|iyor|en)|iyileştir|şifa|çaresi|"
                  r"ilaç bulduk|ilacı bulduk|kanseri yen")
for ad, s in YENI.items():
    b = VAAT.search(duz(s))
    ko(f"{ad}: tedavi vaadi yok", b is None, b.group(0) if b else "")

# ---------------------------------------------------------------------
baslik("5) Betiksiz, dis isteksiz, temaya bagli")
CSS = oku("site.css")
sade = re.sub(r"/\*.*?\*/", "", CSS, flags=re.S)
# Yalnizca { } ICI okunuyor: secicideki `#dil-sec` bir renk degil.
_renk = re.findall(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklch)\(|"
                   r"(?<![\w-])(?:white|black|red|green|blue|gray|grey|orange|"
                   r"yellow|purple|navy|teal)(?![\w-])",
                   " ".join(re.findall(r"\{([^{}]*)\}", sade)))
ko("site.css icinde sabit renk yok (hepsi temadan)", not _renk, str(_renk[:3]))
tema = oku("temalar.css")
kullanilan = set(re.findall(r"var\((--[\w-]+)", sade + GIRIS))
tanimli = set(re.findall(r"(--[\w-]+)\s*:", tema + sade + GIRIS))
ko("kullanilan her renk degiskeni tanimli", kullanilan <= tanimli,
   str(sorted(kullanilan - tanimli)))
ko("site.css baska yerden dosya cekmiyor",
   "@import" not in sade and "url(" not in sade)
for ad, s in {**YENI, "sonuclar.html": SONUC}.items():
    dis = [u for u in re.findall(
        r'<(?:script|img|iframe|source|video|audio)\b[^>]*\bsrc="([^"]+)"', s)
        + re.findall(r'<link\b[^>]*rel="(?:stylesheet|icon|preload|preconnect)"'
                     r'[^>]*href="([^"]+)"', s) if re.match(r"(https?:)?//", u)]
    ko(f"{ad}: acilirken baska siteye istek yok", not dis, str(dis[:3]))
for ad, s in YENI.items():
    ko(f"{ad}: betik modul degil (cift tiklayinca da calisir)",
       'type="module"' not in s)
    govde = s.split("<body", 1)[1]
    ko(f"{ad}: betik olmadan gizli kalan bolum yok",
       " hidden" not in re.sub(r"<script.*?</script>", "", govde, flags=re.S))
    ko(f"{ad}: tek h1, dil ve ekran olcusu yazili",
       len(re.findall(r"<h1\b", s)) == 1 and '<html lang="tr">' in s
       and 'name="viewport"' in s)
ko("kabuk cizimi ekran okuyucudan gizli (susleme)",
   re.search(r'<svg[^>]*id="kabuk"[^>]*aria-hidden="true"|'
             r'<svg[^>]*aria-hidden="true"[^>]*id="kabuk"', GIRIS) is not None)
# Telefonda kabugun alti ve sag yani kesik gorunuyordu (Arat, 28 Aralik 2026):
# kutusunun boyu cizimden kisaydi, tasani gizliyordu, cizim de eksi kenar
# boslukla ekranin disina itiliyordu. Uc yol da hicbir genislikte acilmasin.
_kural = [([x.strip() for x in sec.split(",")], g)
          for sec, g in re.findall(r"([^{}]+)\{([^{}]*)\}", sade)]
_yer = " ".join(g for sec, g in _kural if ".kabuk-yeri" in sec)
_ciz = " ".join(g for sec, g in _kural if ".kabuk" in sec)
ko("buyuk kabugun kutusu hicbir genislikte cizimi kesmiyor",
   bool(_yer) and not re.search(
       r"overflow|clip-path|(?<![\w-])(?:max-)?height\s*:", _yer), _yer)
ko("buyuk kabuk eksi bosluklarla ekranin disina itilmiyor",
   bool(_ciz) and not re.search(r"margin[\w-]*\s*:[^;]*(?<![\w)])-[\d.]",
                                _ciz + ";" + _yer), _ciz)
ko("hareket azaltma ayarina uyuluyor", "prefers-reduced-motion" in CSS)

# ---------------------------------------------------------------------
baslik("6) Arama motoru etiketleri ve site haritasi")
alan = SS.alan_oku(DOCS)
ko("alan adi CNAME'den okunuyor", alan == oku("CNAME").strip() and bool(alan))
adresler = set()
for ad, s in {**YENI, "sonuclar.html": SONUC}.items():
    asil = re.search(r'<link rel="canonical" href="([^"]+)">', s)
    beklenen = SS.tam_adres(ad, alan)
    adresler.add(beklenen)
    ko(f"{ad}: asil adres dogru", bool(asil) and asil.group(1) == beklenen,
       asil.group(1) if asil else "yok")
    ko(f"{ad}: baslik, ozet ve paylasim etiketleri dolu", all(
        re.search(k, s) for k in (
            r"<title[^>]*>[^<]+</title>",
            r'<meta name="description" content="[^"]{20,}">',
            r'<meta property="og:title" content="[^"]+">',
            r'<meta property="og:description" content="[^"]{20,}">')))
ko("hicbir iki sayfanin basligi ayni degil", len({
    re.search(r"<title[^>]*>([^<]+)", s).group(1)
    for s in {**YENI, "s": SONUC}.values()}) == len(YENI) + 1)
harita = ElementTree.parse(DOCS / "sitemap.xml").getroot()
konum = [e.text for e in harita.iter(
    "{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
if site_haritasi.aranabilir(DOCS / SS.ARAC):
    adresler.add(SS.tam_adres(SS.ARAC, alan))
ko("haritadaki adresler acik sayfalarin tamami", sorted(konum) == sorted(adresler),
   str(konum))
ko("kendini gizleyen sayfa haritada yok",
   not any(SS.ARAC in k for k in konum) if "noindex" in ARAC else True)
# 27 Aralik 2026: arac sayfasi artik aramaya ACIK (Arat "beni listeleme"
# satirini kaldirdi). Aciklama ve canonical olmazsa Google kendi ozetini
# sayfa metninden uydurur ve `?` ekli adresleri ayri sayfa sayar. Oteki
# sayfalarda bunlari `site_seridi.seo()` yaziyor; arac sayfasi ELLE
# yazildigi icin orada unutulabilir, o yuzden olculuyor.
if site_haritasi.aranabilir(DOCS / SS.ARAC):
    ko("arac sayfasi haritada", SS.tam_adres(SS.ARAC, alan) in konum)
    ko("arac sayfasinda arama ozeti (description) var",
       'name="description"' in ARAC)
    ko("arac sayfasinda canonical var ve dogru adresi gosteriyor",
       f'<link rel="canonical" href="{SS.tam_adres(SS.ARAC, alan)}">' in ARAC)
ko("robots.txt haritayi gosteriyor ve kimseyi kovmuyor",
   f"Sitemap: https://{alan}/sitemap.xml" in oku("robots.txt")
   and "Disallow: /" not in oku("robots.txt"))
gecici = Path(tempfile.mkdtemp(prefix="onko_harita_"))
try:
    ko("alan adi yoksa harita YAZILMIYOR",
       site_haritasi.yaz(gecici, [], "") is False and not any(gecici.iterdir()))
finally:
    shutil.rmtree(gecici, ignore_errors=True)
ko("alan adi yoksa uydurma asil adres yok",
   "canonical" not in SS.seo("a", "b", "index.html", "")
   and "og:url" not in SS.seo("a", "b", "index.html", ""))

# ---------------------------------------------------------------------
baslik("7) Dokunulmamasi istenen iki sayfa")
for ad, s in (("sonuclar.html", SONUC), ("hesapla.html", ARAC)):
    ko(f"{ad}: yeni serit ve yeni bicim girmemis",
       'class="serit"' not in s and "site.css" not in s)
    # 27 Aralik 2026, Arat: "Ekle". Seridin tamami degil, TEK bir bag.
    ko(f"{ad}: girise donus bagi var ve iki dilli", re.search(
        r'<div class="tema-yeri" id="tema-yeri"><a class="ana-bag" '
        r'href="index\.html"(?: data-dil="[^"]+">Ana sayfa|><span class="tr">'
        r'Ana sayfa</span><span class="en" lang="en">Home</span>)</a></div>', s)
       is not None)
# A64 uyarisi eskiden yayindaki sayfaya ELLE konmustu; uretici onu
# bilmedigi icin sayfa yeniden uretilince sessizce dusuyordu.
notlar = {SG.yayin_notu((DOCS / a / "sonuc.html").read_text(encoding="utf-8"))
          for a in HEDEFLER} - {"", None}
ko("hedef sayfalarindaki yayin uyarisi tasinan sayfada da duruyor",
   all(duz(n).strip() in duz(SONUC) for n in notlar), str(len(notlar)))
_n = SG.YAYIN_NOTU.search(SONUC)
ko("ve hedef dugmelerinden once geliyor", not notlar or (
    _n is not None and _n.start() < SONUC.find('class="hedef-secici"')))

# ---------------------------------------------------------------------
# GOOGLE SEARCH CONSOLE DOGRULAMASI (27 Aralik 2026)
# ---------------------------------------------------------------------
# Site Google'da hic cikmiyordu; sebebi engel degil, Google'in siteyi
# hic gormemis olmasiydi. Arat Search Console'da mulku acti ve
# dogrulama etiketini verdi. Etiket DUSERSE Google mulku
# "dogrulanmamis" sayar, gonderilen site haritasi duser ve dizine
# ekleme istekleri calismaz -- hicbir hata mesaji da gelmez. Bu yuzden
# test ediliyor.
ko("giris sayfasinda Google dogrulama etiketi var",
   SS.GOOGLE_DOGRULAMA.strip() in GIRIS)
ko("etiket <head> icinde (Google govdedekini saymaz)",
   GIRIS.index(SS.GOOGLE_DOGRULAMA.strip()) < GIRIS.index("</head>"))
# Mulk `https://onkosilico.me/` olarak dogrulandi, yani etiket yalniz
# giris sayfasinda gerekiyor. Otekilere koymak bosuna bayt olurdu.
_fazla = [a for a, m in (list(OGREN.items())
                         + [("sonuclar.html", SONUC), ("hesapla.html", ARAC)])
          if "google-site-verification" in m]
ko("yalnizca giris sayfasinda (oteki sayfalarda yok)", not _fazla,
   str(_fazla))

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
