"""`Ogren` yazilari denetimleri (src/ogren.py, A84).

NEDEN BU SUIT VAR: yazilar elle yazilan metin dosyalari ve siteye tek
komutla giriyor. Sessizce bozulabilecek seyler burada olculuyor:

  1. TASLAK bir yazi yayina, listeye, giris sayfasina ya da site
     haritasina sizmasin.
  2. KAYNAKSIZ yazi yayina cikamasin; uretici durup sebebini yazsin ve
     arkasinda yarim bir klasor birakmasin.
  3. Zorunlu cumleler (yapay zeka notu, "tedavi degildir" uyarisi) her
     yazida KELIMESI KELIMESINE dursun.
  4. "Bizim olctugumuz sayilar" gercekten kosumdan gelsin; kosumda
     olmayan sayi uydurulmasin.
  5. Kirik bag, olmayan hedef, baska siteden resim gecmesin.
  6. Yazinin govdesi Turkce kalirken cevresindeki dugmeler Ingilizceye
     donebilsin (cevirisi unutulan cumle kalmasin).

argv[1] = proje koku
"""
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
from dataclasses import replace
from datetime import timedelta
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
    print("\n" + "-" * 70 + f"\n  {s}\n" + "-" * 70)


import ana_sayfa  # noqa: E402
import kapak  # noqa: E402
import ogren  # noqa: E402
import sayfa_dili as SD  # noqa: E402
import site_haritasi  # noqa: E402

DOCS = KOK / "docs"
GECICI = Path(tempfile.mkdtemp(prefix="onko_ogren_"))
TAM = {
    "baslik": "Deneme yazısı", "ozet": "Kısa bir özet.",
    "ilk_yayin": "2026-12-01", "son_gozden_gecirme": "2026-12-20",
    "taslak": "hayir",
}
KAYNAK = "kaynaklar:\n  - Örnek kaynak | https://ornek.org/makale\n"
GOVDE = "İlk cümle [1].\n\n## Alt başlık\n\n- bir\n- iki"
sayac = 0


def yazi(alanlar=None, ek=KAYNAK, govde=GOVDE, cikar=()):
    a = {**TAM, **(alanlar or {})}
    for c in cikar:
        a.pop(c)
    return "---\n" + "".join(f"{k}: {v}\n" for k, v in a.items()) + ek \
        + "---\n\n" + govde + "\n"


def kostur(dosyalar, taslaklar=False, cikti=None):
    """({ad: sayfa}, hata metni, ekran ciktisi, yayindaki yazilar, dizin)"""
    global sayac
    sayac += 1
    klasor = GECICI / f"yazilar{sayac}"
    klasor.mkdir()
    for ad, metin in dosyalar.items():
        (klasor / f"{ad}.md").write_text(metin, encoding="utf-8", newline="\n")
    cikti = cikti or GECICI / f"cikti{sayac}"
    cikti.mkdir(exist_ok=True)
    ekran, hata, liste = io.StringIO(), "", []
    with contextlib.redirect_stdout(ekran):
        try:
            liste = ogren.uret(cikti, kok=DOCS, alan="ornek.test",
                               klasor=klasor, taslaklar=taslaklar)
        except SystemExit as exc:
            hata = str(exc)
    sayfalar = {p.name: p.read_text(encoding="utf-8")
                for p in (cikti / "ogren").glob("*.html")}
    return sayfalar, hata, ekran.getvalue(), liste, cikti


def duz(sayfa):
    """Sayfanin gorunen yazisi (etiketler ve cevrilme isaretleri olmadan)."""
    s = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", " ", sayfa, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))


try:
    # -------------------------------------------------------------------
    baslik("1) Tam bir yazi yayina cikiyor ve zorunlu bolumleri tasiyor")
    s, hata, _, liste, _ = kostur({"ilk-yazi": yazi()})
    ko("uretim hatasiz", not hata, hata)
    y = s.get("ilk-yazi.html", "")
    ko("yazinin sayfasi var", bool(y))
    ko("listede baslik ve bag var",
       'href="ilk-yazi.html"' in s["index.html"]
       and "Deneme yazısı" in s["index.html"])
    ko("yapay zeka cumlesi kelimesi kelimesine",
       "Bu yazı yapay zekâ yardımıyla hazırlandı, Arat kontrol etti." in y)
    ko("tedavi uyarisi kelimesi kelimesine",
       "Bu bir bilgisayar tahminidir, tedavi değildir." in y)
    ko("son gozden gecirme tarihi yazili",
       "Son gözden geçirme: 20.12.2026" in y)
    ko("kaynak listesi ve metindeki numara birbirine bagli",
       'id="kaynak-1"' in y and 'href="#kaynak-1"' in y
       and "https://ornek.org/makale" in y)
    ko("arama motoru etiketleri: baslik, ozet, asil adres",
       "<title>Deneme yazısı | OnkoSilico</title>" in re.sub(
           r' data-dil[^=]*="[^"]*"', "", y).replace(
           SD.DIL_YOK_BAS, "").replace(SD.DIL_YOK_SON, "")
       and '<meta name="description" content="Kısa bir özet.">' in y
       and '<link rel="canonical" href="https://ornek.test/ogren/ilk-yazi.html">' in y
       and 'property="og:title"' in y and 'property="og:description"' in y)
    ko("alan yazilmamissa kutusu da yok (istege bagli alanlar)",
       "olculen" not in y and "ogreneceksin" not in y
       and "canli-ornek" not in y and 'class="seri"' not in y)

    # -------------------------------------------------------------------
    baslik("2) Taslak hicbir yere sizmiyor")
    ikisi = {"yayinda": yazi(), "gizli": yazi({"taslak": "evet",
                                               "baslik": "GİZLİ TASLAK"})}
    s, hata, _, liste, cikti = kostur(ikisi)
    ko("taslagin sayfasi yok", not hata and "gizli.html" not in s, hata)
    ko("taslak listede yok", "GİZLİ TASLAK" not in s["index.html"])
    giris = ana_sayfa.sayfa_html([], liste, "ornek.test")
    ko("taslak giris sayfasinda yok, yayindaki var",
       "GİZLİ TASLAK" not in giris and "Deneme yazısı" in giris)
    with contextlib.redirect_stdout(io.StringIO()):
        site_haritasi.yaz(cikti, liste, "ornek.test")
    harita = (cikti / "sitemap.xml").read_text(encoding="utf-8")
    ko("taslak site haritasinda yok, yayindaki tarihiyle var",
       "gizli" not in harita
       and "ogren/yayinda.html</loc><lastmod>2026-12-20" in harita, harita)
    s, hata, _, _, _ = kostur(ikisi, taslaklar=True)
    ko("onizlemede taslak goruluyor ve taslak oldugu yaziyor",
       "Taslak önizlemesi" in s.get("gizli.html", "")
       and 'content="noindex"' in s.get("gizli.html", ""))
    s, hata, _, _, _ = kostur({"unutulmus": yazi(cikar=["taslak"])})
    ko("`taslak` alani unutulursa yayinlanmiyor, sebep yaziliyor",
       "taslak" in hata and not s, hata)

    # Yayindan cekilen yazinin eski sayfasi kalmasin; baskasinin dosyasina
    # dokunulmasin.
    _, _, _, _, cikti = kostur({"cekilecek": yazi()})
    (cikti / "ogren" / "elle.html").write_text("elle", encoding="utf-8")
    s, _, _, _, _ = kostur({"cekilecek": yazi({"taslak": "evet"})}, cikti=cikti)
    ko("taslaga cekilen yazinin eski sayfasi kaldiriliyor",
       "cekilecek.html" not in s)
    ko("uretmedigimiz dosya silinmiyor", s.get("elle.html") == "elle")

    # -------------------------------------------------------------------
    baslik("3) Eksik ya da hatali yazi uretimi DURDURUYOR")
    for ad, metin, aranan in (
        ("kaynaksiz yazi", yazi(ek=""), "kaynak"),
        ("kaynak listesi bos", yazi(ek="kaynaklar:\n"), "kaynak"),
        ("kaynagin adresi yok", yazi(ek="kaynaklar:\n  - Yalnız ad\n"), "kaynak"),
        ("tarihsiz yazi", yazi(cikar=["son_gozden_gecirme"]),
         "son_gozden_gecirme"),
        ("bozuk tarih", yazi({"ilk_yayin": "27.12.2026"}), "YIL-AY-GUN"),
        ("gozden gecirme yayindan once",
         yazi({"son_gozden_gecirme": "2026-11-01"}), "once"),
        ("gelecek tarihli gozden gecirme",
         yazi({"son_gozden_gecirme": "2999-01-01"}), "gelecekte"),
        ("bilinmeyen alan", yazi({"kaynakca": "x"}), "kaynakca"),
        ("listede olmayan kaynak numarasi", yazi(govde="Cümle [7]."), "[7]"),
        ("kirik ic bag", yazi(govde="[x](olmayan.html) [1]"), "kirik bag"),
        ("betik adresi", yazi(govde="[x](javascript:alert(1)) [1]"),
         "kullanilamaz"),
        ("baska siteden resim",
         yazi(govde="![a](https://ornek.org/a.png)"), "resim"),
        ("aciklamasiz resim", yazi(govde="![](../simge.svg)"), "aciklama"),
        ("olmayan hedef", yazi({"canli_ornek_hedef": "boyle_yok"}),
         "boyle_yok"),
        ("elle yazilmis olcum",
         yazi(ek=KAYNAK + "olculen_sayilar:\n  - 21 bileşik\n"), "sayi yazilmaz"),
        ("tek maddelik ogreneceksin kutusu",
         yazi(ek=KAYNAK + "ogreneceksin:\n  - tek\n"), "2 ile 4"),
        ("sirasiz seri", yazi({"seri": "Seri"}), "sira"),
    ):
        s, hata, _, _, _ = kostur({"saglam": yazi(), "bozuk": metin})
        ko(f"{ad}: durdu, dosyayi ve sebebi soyledi",
           "bozuk.md" in hata and aranan in hata, hata[:200])
        ko(f"{ad}: yarim klasor kalmadi", not s, str(list(s)))
    s, hata, _, _, _ = kostur({"Büyük Ad": yazi()})
    ko("adrese uymayan dosya adi reddediliyor", "adresin parcasi" in hata, hata)

    # -------------------------------------------------------------------
    baslik("4) Olculen sayilar kosumdan geliyor")
    b = kapak.kosum_bilgisi("egfr", DOCS)
    s, hata, ekran, _, _ = kostur({"olcum": yazi(
        {"canli_ornek_hedef": "egfr"},
        ek=KAYNAK + "olculen_sayilar:\n  - egfr.bilesik\n  - egfr.ilac\n"
                    "  - egfr.ilac_skoru\n")})
    y = duz(s.get("olcum.html", ""))
    ko("kutudaki sayilar kosumdakiyle ayni", not hata
       and f"Sonuç tablosundaki bileşik sayısı {b['aday']}" in y
       and f"{b['ref_vina']:.2f}" in y, hata or y[-900:])
    ko("sonek ziyaretciye gosterilmiyor", "_control" not in s["olcum.html"])
    ko("canli ornek bagi dogru hedefe gidiyor",
       'href="../sonuclar.html#egfr"' in s["olcum.html"])
    veri = json.loads((DOCS / "egfr" / "veri.json").read_text(encoding="utf-8"))
    gun = str((veri.get("kunye") or {}).get("tarih") or "")[:10]
    ko("kosumun tarihi kutuda", bool(gun)
       and ".".join(reversed(gun.split("-"))) in y, gun)
    # Kosum sayiyi tasimiyorsa kutu HIC gorunmemeli (uydurma yok).
    asil = kapak.kosum_bilgisi
    kapak.kosum_bilgisi = lambda h, k: {"ad": "EGFR"}
    try:
        s, hata, ekran, _, _ = kostur({"bos": yazi(
            ek=KAYNAK + "olculen_sayilar:\n  - egfr.ilac_skoru\n")})
    finally:
        kapak.kosum_bilgisi = asil
    ko("kosumda sayi yoksa kutu gizli", not hata
       and "Bizim ölçtüğümüz" not in s["bos.html"], hata)
    ko("ve sebebi ekrana yaziliyor", "egfr.ilac_skoru" in ekran, ekran)

    # -------------------------------------------------------------------
    baslik("5) Yazilan metin sayfaya HTML olarak karismiyor")
    s, hata, _, _, _ = kostur({"kacis": yazi(
        {"baslik": "A <b>& B"},
        govde='<script>alert(1)</script> **kalın** `a<b` [1]\n\n'
              "| a | b |\n| --- | --- |\n| 1 | <i>x</i> |")})
    y = s.get("kacis.html", "")
    ko("betik calistirilabilir halde girmiyor",
       "<script>alert" not in y and "&lt;script&gt;" in y, hata)
    ko("baslikta ve tabloda da kaciriliyor",
       "A &lt;b&gt;&amp; B" in y and "&lt;i&gt;x&lt;/i&gt;" in y)
    ko("isaretler calisiyor", "<strong>kalın</strong>" in y
       and "<code>a&lt;b</code>" in y)

    # -------------------------------------------------------------------
    baslik("6) Seri, bos liste ve Ingilizce")
    seri = {f"seri-{i}": yazi({"seri": "Bir seri", "sira": i,
                               "baslik": f"{i}. yazı"},
                              ek=KAYNAK + "ogreneceksin:\n  - bir\n  - iki\n"
                              "olculen_sayilar:\n  - egfr.bilesik\n"
                              "  - egfr.ilac\n  - egfr.ilac_skoru\n"
                              "  - egfr.ilaci_gecen\n")
            for i in (1, 2, 3)}
    seri["tek"] = yazi({"canli_ornek_hedef": "ache"})
    s, hata, _, liste, _ = kostur(seri)
    ko("onceki ve sonraki yazi bagi", not hata
       and 'href="seri-1.html"' in s["seri-2.html"]
       and 'href="seri-3.html"' in s["seri-2.html"], hata)
    ko("serinin ilk yazisinda onceki yok",
       "Önceki yazı" not in s["seri-1.html"])
    # 27 Aralik 2026: bes yazilik seri ayni gun yayinlaninca giris sayfasi
    # adlari tersten siraliyor, serinin birinci yazisi hic gorunmuyordu.
    def giriste(yazilar):
        return re.findall(r'href="ogren/(seri-\d)\.html"',
                          ana_sayfa.sayfa_html([], yazilar, "ornek.test"))
    uclu = [y for y in liste if y.seri]
    ko("giris: ayni gun cikanlar serideki sirasiyla",
       giriste(uclu[::-1]) == ["seri-1", "seri-2", "seri-3"], giriste(uclu))
    yeni = [replace(y, ilk_yayin=y.ilk_yayin + timedelta(days=1))
            if y.sira == 3 else y for y in uclu]
    ko("giris: daha yeni yazi en ustte",
       giriste(yeni) == ["seri-3", "seri-1", "seri-2"], giriste(yeni))
    s2, hata, _, _, _ = kostur({"a": seri["seri-1"], "b": seri["seri-1"]})
    ko("ayni sirada iki yazi reddediliyor", "serisinde 1. sira" in hata, hata)
    bos, _, _, _, _ = kostur({})
    ko("yazi yokken liste bos gorunmuyor, durumu soyluyor",
       "İlk yazılar hazırlanıyor" in bos["index.html"]
       and "../sonuclar.html" in bos["index.html"])
    var_olan = {SD.anahtar(t) for t in SD.sozluk()}
    toplu = {**s, "bos-liste.html": bos["index.html"],
             "giris.html": SD.anahtarla_guvenli(
                 ana_sayfa.sayfa_html([], liste, "ornek.test"))}
    for ad, sayfa in sorted(toplu.items()):
        eksik = [a for a in re.findall(r'data-dil="(s\.[0-9a-f]+)"', sayfa)
                 if a not in var_olan]
        # Turkceye ozgu harf tasimayan cumle ("Ana hedefler") anahtar bile
        # almiyordu; o yuzden anahtarsiz kalan yazilar da ayrica okunuyor.
        cevrilen = re.sub(re.escape(SD.DIL_YOK_BAS) + ".*?"
                          + re.escape(SD.DIL_YOK_SON), "", sayfa, flags=re.S)
        cevrilen = re.sub(r'<p class="en-not".*?</p>', "", cevrilen, flags=re.S)
        anahtarsiz = [h for h in re.findall(
            r"<(?:h[1-6]|p|li|a|th|td|button)>([^<]*[a-zçğıöşü]{3}[^<]*)<",
            cevrilen) if h.strip() not in ("Erlotinib", "Donepezil")]
        ko(f"{ad}: cevirisi olmayan yazi yok", not eksik and not anahtarsiz,
           f"{eksik[:3]} {anahtarsiz[:3]}")
    ko("yazinin govdesi cevrilmiyor (yalnizca Turkce yayin)",
       re.search(r'<div class="govde" lang="tr">\s*<p>İlk cümle',
                 s["tek.html"]) is not None)
    ko("Ingilizce okuyana bunun sebebi yazili",
       ogren.INGILIZCE_NOT in s["tek.html"])

    # -------------------------------------------------------------------
    baslik("7) Depodaki yazilar ve yayindaki sayfalar")
    hedefler = [a for a in kapak.H.KATALOG if kapak.yerlesim_bul(a, DOCS)]
    try:
        gercek, hata = ogren.hepsini_oku(KOK / "yazilar", hedefler), ""
    except ogren.YaziHatasi as exc:
        gercek, hata = [], str(exc)
    ko("yazilar/ klasorundeki her yazi gecerli", not hata, hata)
    yayinda = {y.ad for y in gercek if not y.taslak}
    ko("docs/ogren tam olarak yayindaki yazilari tasiyor",
       {p.stem for p in (DOCS / "ogren").glob("*.html")} - {"index"} == yayinda,
       str(yayinda))
    ko("sablon dosyasi duruyor ve yayina karismiyor",
       (KOK / "yazilar" / "_SABLON.md").exists() and "_SABLON" not in yayinda)
    try:
        ogren.onizle(DOCS / "onizleme")
        durdu = False
    except SystemExit:
        durdu = True
    ko("onizleme docs/ icine yazilamiyor",
       durdu and not (DOCS / "onizleme").exists())
finally:
    shutil.rmtree(GECICI, ignore_errors=True)

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
