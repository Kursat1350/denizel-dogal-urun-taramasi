#!/usr/bin/env python3
"""
site_seridi.py — sitenin ORTAK parcalari (A84): ust serit, altbilgi,
arama motoru etiketleri ve buyuk kabuk cizimi.

NEDEN AYRI DOSYA (A48, tek kaynak): giris sayfasi (`ana_sayfa.py`),
"Ogren" listesi ve her yazi (`ogren.py`) ayni seridi tasiyor. Uc yerde
ayri yazilsaydi biri duzeltilince otekiler eskirdi.

`docs/hesapla.html` ve sonuclar sayfasi bu seridi TASIMIYOR: Arat 27
Aralik 2026'da o iki sayfanin arayuzune dokunulmamasini istedi. Ayni gun
ikisinin en ustune TEK bir "Ana sayfa" bagi istedi (`class="ana-bag"`);
o bag kendi sayfalarinda yazili, buradan gelmiyor.

Serit SADE HTML BAGLANTISI: betik inmese de gorunur ve calisir. Renk
YOK; bicim `docs/site.css`te, renkler `docs/temalar.css`te.
"""
from __future__ import annotations

import html
from pathlib import Path

import sayfa_dili as SD
import simge_ciz as SC

GIRIS = "index.html"
OGREN = "ogren/index.html"
SONUCLAR = "sonuclar.html"       # kapak.SAYFA_ADI ile ayni (test olcuyor)
ARAC = "hesapla.html"
BAGLAR = ((OGREN, "Öğren"), (SONUCLAR, "Sonuçlar"))

# Google Search Console dogrulamasi. Belirteci Arat aldi ve verdi
# (27 Aralik 2026); sitenin aramada cikabilmesi icin Google'in mulku
# dogrulamasi gerekiyordu.
#
# YALNIZ GIRIS SAYFASINA konuyor (`bas()` bakiyor): mulk
# `https://onkosilico.me/` olarak dogrulaniyor ve Google etiketi orada
# ariyor. Her sayfaya koymak bosuna bayt olurdu.
#
# GIZLI DEGIL: dogrulama belirteci zaten herkese acik HTML'de duruyor,
# parola ya da anahtar degil. Tek yaptigi, bu alan adinin Search
# Console hesabina bagli oldugunu Google'a soylemek.
#
# SILINMEMELI: Google dogrulamayi araliklarla YENIDEN bakiyor. Etiket
# kalkarsa mulk "dogrulanmamis" sayiliyor, gonderilen site haritasi
# dusuyor ve dizine ekleme istekleri calismiyor.
GOOGLE_DOGRULAMA = ('<meta name="google-site-verification" '
                    'content="DSgk46EVJaq9X_3C1QBgnT61Nm3bzqKv-_f7_A4ISe0" />'
                    "\n")
ARAC_YAZISI = "Molekülünü tara"
SITE_ADI = "OnkoSilico"

# Adresin sonunda `index.html` DURUYOR: sayfa cift tiklanarak (`file://`)
# acildiginda `ogren/` bir klasor listesi acardi, sayfa degil.


def alan_oku(cikti: Path) -> str:
    """Alan adi `CNAME` dosyasindan; yoksa bos (elle yazilmiyor)."""
    try:
        return (cikti / "CNAME").read_text(
            encoding="utf-8").strip().splitlines()[0].strip()
    except (OSError, IndexError):
        return ""


def tam_adres(yol: str, alan: str) -> str:
    """`ogren/index.html` -> `https://alan/ogren/` (sitenin acik adresi)."""
    if yol == "index.html" or yol.endswith("/index.html"):
        yol = yol[:-len("index.html")]
    return f"https://{alan}/{yol}"


def seo(baslik: str, ozet: str, yol: str, alan: str,
        tur: str = "website") -> str:
    """Arama motoru ve paylasim etiketleri. Ekranda HICBIR SEY degismez.

    Alan adi bilinmiyorsa `canonical` ve `og:url` YAZILMIYOR: yanlis bir
    adres, hic adres olmamasindan kotudur.
    """
    def k(s: str) -> str:
        return html.escape(" ".join(s.split()), quote=True)

    satir = [f'<meta property="og:title" content="{k(baslik)}">',
             f'<meta property="og:description" content="{k(ozet)}">',
             f'<meta property="og:type" content="{tur}">',
             f'<meta property="og:site_name" content="{SITE_ADI}">',
             '<meta property="og:locale" content="tr_TR">']
    if alan:
        a = k(tam_adres(yol, alan))
        satir = [f'<link rel="canonical" href="{a}">',
                 f'<meta property="og:url" content="{a}">'] + satir
    return "\n".join(satir) + "\n"


def bas(baslik: str, ozet: str, yol: str, alan: str, onek: str = "",
        tur: str = "website", ek: str = "", cevir: bool = True) -> str:
    """Sayfanin <head>i. `onek`: alt klasordeki sayfada "../".

    `cevir=False`: baslik cevrilmez (yazilar simdilik yalnizca Turkce).

    BETIK SIRASI (27 Aralik 2026, olculerek konuldu):
      * `tema.js` ERTELENMEZ -- tema sinifini HEMEN yaziyor, yoksa sayfa
        once acik kipte boyanip sonra koyuya atlardi.
      * `dil.js` ERTELENMEZ -- `<html lang>` cizimden once yazilmali
        (tests/test_dil.py bunu tutuyor).
      * SOZLUKLER (`dil-en*.js`) ERTELENIR -- Turkce okuyan kisi hic
        kullanmiyor ve ertelenmemisken sayfanin ilk boyanmasi onlari
        BEKLIYORDU. Sozluk ceviri aninda okunuyor, ceviri de sayfa
        kurulunca; ertelenen betik ondan ONCE calistigi icin sira
        bozulmuyor.
    """
    unvan = f"<title>{html.escape(baslik)}</title>"
    if not cevir:
        unvan = SD.DIL_YOK_BAS + unvan + SD.DIL_YOK_SON
    return f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{GOOGLE_DOGRULAMA if yol == GIRIS else ""}{unvan}
<meta name="description" content="{html.escape(' '.join(ozet.split()), quote=True)}">
{seo(baslik, ozet, yol, alan, tur)}<link rel="icon" href="{onek}simge.svg" type="image/svg+xml">
<link rel="stylesheet" href="{onek}temalar.css">
<link rel="stylesheet" href="{onek}site.css">
<script src="{onek}tema.js"></script>
<script src="{onek}dil-en.js" defer></script>
<script src="{onek}dil-en-sayfa.js" defer></script>
<script src="{onek}dil.js"></script>
<script src="{onek}sahneler.js" defer></script>
{ek}"""


def serit(onek: str = "", burada: str = "") -> str:
    """Ust serit. `burada`: acik olan sayfanin yolu (isaretlenir)."""
    def bag(yol: str, yazi: str, sinif: str = "") -> str:
        s = f' class="{sinif}"' if sinif else ""
        b = ' aria-current="page"' if yol == burada else ""
        return f'<a{s} href="{onek}{yol}"{b}>{yazi}</a>'

    return f"""<header class="ust">
<nav class="serit" aria-label="{SITE_ADI}">
<a class="marka" href="{onek}{GIRIS}">{kucuk_kabuk()}<span>{SITE_ADI}</span></a>
{chr(10).join(bag(y, a) for y, a in BAGLAR)}
{bag(ARAC, ARAC_YAZISI, "tara-tus")}
</nav>
<div class="tema-yeri" id="tema-yeri"></div>
</header>"""


def altbilgi(onek: str = "") -> str:
    return f"""<footer class="alt-bilgi">
<p>OnkoSilico bir araştırma aracıdır. Sonuçları bilgisayar tahminidir; tedavi değildir ve doktor önerisinin yerine geçmez.</p>
<p>Molekül verisi CMNPD'den (CC BY-NC-SA 4.0, ticari kullanım yasak) ve ChEMBL'den (CC BY-SA 3.0) gelir. Atıflar <a href="{onek}{SONUCLAR}">Sonuçlar</a> sayfasının altındadır.</p>
</footer>"""


# ---------------------------------------------------------------------------
# Kabuk cizimi: sekil `simge_ciz.py`den (logonun tek kaynagi), renk temadan
# ---------------------------------------------------------------------------
def _renk(ton: float) -> str:
    """Odanin rengi iki tema renginin karisimi; karisimi `site.css` yapiyor."""
    a, b, yuzde = SC._ton(ton)
    return f"--a:var(--simge-{a});--b:var(--simge-{b});--y:{yuzde}%"


def kucuk_kabuk() -> str:
    """Seritteki kucuk logo (sade cizim)."""
    g = SC.geometri(True)
    odalar = "".join(f'<path class="oda" style="{_renk(o["ton"])}" d="{o["d"]}"/>'
                     for o in g["odalar"])
    return (f'<svg class="kabuk-kucuk" viewBox="{g["kutu"]}" width="34" '
            f'height="34" aria-hidden="true" focusable="false">'
            f'<path class="oda" style="{_renk(.72)}" d="{g["sedef"]}"/>{odalar}'
            f'<path class="duvar" d="{g["duvar"]}"/>'
            f'<path class="altigen" d="{g["altigen"]}"/></svg>')


def buyuk_kabuk() -> str:
    """Giris sayfasindaki buyuk kabuk, bes parcaya ayrilmis.

    Parcalar (`k1`..`k5`) molekulun izledigi yolun bes adimi: 1 agiz
    (deniz), 2-3-4 disaridan ice odalar, 5 ortadaki altigen (kalan aday).
    `docs/site.css` ve sayfadaki betik okunan adimin parcasini yakiyor;
    betik yoksa kabuk butunuyle yanik durur.
    """
    g = SC.geometri(False)
    n = len(g["odalar"])

    def gecis(ad, y, duraklar):
        d = "".join(f'<stop offset="{o}" stop-color="{r}" stop-opacity="{s}"/>'
                    for o, r, s in duraklar)
        x = [SC._s(v) for v in y]
        return (f'<linearGradient id="{ad}" gradientUnits="userSpaceOnUse" '
                f'x1="{x[0]}" y1="{x[1]}" x2="{x[2]}" y2="{x[3]}">{d}'
                "</linearGradient>")

    tanim = [gecis("kb-agiz", g["sedef_yon"], (
        (0, "black", .3), (.3, "black", 0), (.3, "white", 0),
        (.62, "white", .45), (.85, "white", .66), (1, "white", .8)))]
    parca = {1: [], 2: [], 3: [], 4: []}
    parca[1].append(f'<path class="oda" style="{_renk(.72)}" d="{g["sedef"]}"/>'
                    f'<path fill="url(#kb-agiz)" d="{g["sedef"]}"/>'
                    + "".join(f'<path class="cizgi" d="{d}"/>' for d in g["cizgi"]))
    for i, o in enumerate(g["odalar"]):
        disardan = n - 1 - i
        adim = 2 if disardan < 5 else 3 if disardan < 10 else 4
        tanim.append(gecis(f"kb-{i}", o["isik"], (
            (0, "white", .5), (.45, "white", 0), (.45, "black", 0),
            (1, "black", .28))))
        parca[adim].append(
            f'<g class="dogan" style="--sira:{i}">'
            f'<path class="oda ayrac" stroke-width="{o["kal"]:.2f}" '
            f'style="{_renk(o["ton"])}" d="{o["d"]}"/>'
            f'<path fill="url(#kb-{i})" d="{o["d"]}"/></g>')
    kose = "".join(f'<circle cx="{SC._s(x)}" cy="{SC._s(y)}" r="1.35"/>'
                   for x, y in g["kose"])
    return (
        f'<svg class="kabuk" id="kabuk" viewBox="{g["kutu"]}" aria-hidden="true" '
        f'focusable="false"><defs>{"".join(tanim)}</defs>'
        f'<g class="k1"><g class="dogan" style="--sira:{n}">{"".join(parca[1])}</g></g>'
        + "".join(f'<g class="k{a}">{"".join(parca[a])}</g>' for a in (2, 3, 4))
        + f'<path class="duvar" d="{g["duvar"]}"/>'
        f'<g class="k5"><path class="altigen-zemin" d="{g["altigen"]}"/>'
        f'<path class="altigen" d="{g["altigen"]}"/>{kose}</g></svg>')
