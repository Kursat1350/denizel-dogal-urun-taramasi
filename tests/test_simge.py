#!/usr/bin/env python3
"""
test_simge.py — LOGO: sekme simgesi ve baslik isareti (A73).

argv[1] = proje koku

Arat 25 Aralik 2026'da "B" taslagini secti: deniz kabugu spirali +
ortasinda altigen cekirdek. (Ayni gun bir bal porsugu taslagi da
cizilmisti, `A73_LOGO_TASLAK.svg`; Arat ikisini yan yana gorup B'yi
secti. Maskot yine bal porsugu ama LOGO B.)

Ne denetleniyor:
  * Isaret DORT sayfa kaynaginin dordune de bagli mi (tek kaynak, A48).
  * Baslik isareti basligin ICINDE degil ONUNDE mi: icinde olsaydi
    `dil.js` ceviri yaparken onu SILERDI.
  * Rengi sabit mi, yoksa temayi mi izliyor: sabit renk yazilsaydi
    yedi temanin altisinda yanlis renkte dururdu.
  * Sekme simgesi dosyasi acik/koyu ayrimini yapiyor mu.
  * `img-src 'self'`: bu olmadan tarayici sayfanin KENDI simgesini
    engelliyor (olculdu).
  * Cevrimdisi: ikisi de ORTAK_DOSYALAR'da mi? Degilse indirilen sonuc
    zip'i diskten acilinca simge kayip olurdu.
  * Sayfaya ham HTML yazan yollar (innerHTML ve kardesleri) yok mu.
"""
import os
import re
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(KOK / "src"))
import simge_ciz as SC  # noqa: E402  (logonun tek kaynagi)
os.environ["GBM_ROOT"] = str(KOK)

gecti = basarisiz = 0


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    if kosul:
        gecti += 1
        print(f"  [OK ] {ad}" + (f"  -- {ek}" if ek else ""))
    else:
        basarisiz += 1
        print(f"  [YOK] {ad}" + (f"  -- {ek}" if ek else ""))


def baslik(s):
    print("\n" + "-" * 70 + f"\n  {s}\n" + "-" * 70)


JS = (KOK / "docs" / "simge.js").read_text(encoding="utf-8")
SVG = (KOK / "docs" / "simge.svg").read_text(encoding="utf-8")
HTML = (KOK / "docs" / "hesapla.html").read_text(encoding="utf-8")
KAPAK = (KOK / "src" / "kapak.py").read_text(encoding="utf-8")
YAYIN = (KOK / "src" / "07_yayinla.py").read_text(encoding="utf-8")
# A84: sonuc sayfasinin adresi degisti (onceden `index.html`).
INDEKS = (KOK / "docs" / "sonuclar.html").read_text(encoding="utf-8")

print("=" * 70)
print("  LOGO: SEKME SIMGESI ve BASLIK ISARETI (A73)")
print("=" * 70)

# ---------------------------------------------------------------------
baslik("1) DOSYALAR VAR")
ko("docs/simge.js var", len(JS) > 500)
ko("docs/simge.svg var", len(SVG) > 200)

# ---------------------------------------------------------------------
baslik("2) DORT SAYFA KAYNAGININ DORDUNE DE BAGLI (tek kaynak)")
for ad, metin in (("hesapla.html", HTML), ("sonuclar.html", INDEKS),
                  ("kapak.py", KAPAK), ("07_yayinla.py", YAYIN)):
    ko(f"{ad}: baslik isareti betigi", '<script src="simge.js">' in metin)
    ko(f"{ad}: sekme simgesi baglantisi",
       'rel="icon" href="simge.svg"' in metin)

# ---------------------------------------------------------------------
baslik("3) ISARET BASLIGIN ONUNE KONUYOR (dil.js onu silmesin)")
# `dil.js` cevirirken basligin icindekileri bastan yaziyor. Isaret
# basligin ICINDE olsaydi dil degisince kaybolurdu.
ko("insertBefore ile basligin ONUNE", "insertBefore" in JS)
ko("basligin ICINE eklemiyor (appendChild(h1) yok)",
   not re.search(r"h\s*\.\s*appendChild", JS))
ko("h1 bulunuyor", 'querySelector("h1")' in JS)
ko("iki kez calisirsa ikinci isaret cikmiyor",
   'getElementById("onko-isaret")' in JS)

# ---------------------------------------------------------------------
baslik("4) RENK TEMAYI IZLIYOR (sabit renk degil)")
CSS = (KOK / "docs" / "temalar.css").read_text(encoding="utf-8")
ko("isaret, temanin logo renklerini kullaniyor",
   '"var(--simge-" + i' in JS and "var(--simge-kenar" in JS)
ko("renk bulunamazsa siyah degil yazi rengi (currentColor) cikiyor",
   JS.count(", currentColor)") >= 2)


def _renkler(basi):
    b = CSS[CSS.index(basi):]
    return dict(re.findall(r"(--[a-z0-9-]+):\s*(#[0-9a-f]{6})", b[:b.index("}")]))


def _parlak(h):
    k = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    k = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in k]
    return .2126 * k[0] + .7152 * k[1] + .0722 * k[2]


def _oran(a, b):
    a, b = sorted((_parlak(a), _parlak(b)), reverse=True)
    return (a + .05) / (b + .05)


TEMA = {"varsayilan": _renkler(":root {")}
TEMA.update({t: _renkler(f':root[data-tema="{t}"] {{') for t in
             ("koyu", "deniz", "yilbasi", "molekul", "gece", "karsitlik")})
_gorulen = set()
for t, r in TEMA.items():
    logo = [r.get(f"--simge-{i}") for i in (1, 2, 3, 4, 5, "kenar")]
    ko(f"{t}: alti logo renginin altisi da var", None not in logo, str(logo))
    if None not in logo:
        _gorulen.add(tuple(logo))
        # WCAG 1.4.11: anlam tasiyan sekil zeminden en az 3 kat ayrilmali.
        # Kabugun dis cizgisi ve ortadaki altigen birlikte sekli tasiyor.
        k = _oran(logo[5], r["--zemin"])
        ko(f"{t}: kabugun cizgisi zeminden ayriliyor ({k:.1f}, sinir 3)", k >= 3)
ko("yedi temanin logosu yedi AYRI renk takimi", len(_gorulen) == 7)
_ham = re.findall(r"#[0-9a-fA-F]{3,6}", JS)
ko("simge.js'te HAM RENK yok (temayla degismezdi)", not _ham,
   ", ".join(_ham) if _ham else "yok")

# ---------------------------------------------------------------------
baslik("5) SEKME SIMGESI kendi basina yukleniyor, temayi goremiyor")
# Tarayici bu dosyayi tek basina aliyor: sayfanin degiskenleri yok.
# O yuzden isletim sisteminin acik/koyu ayarina bakiyor.
ko("acik/koyu ayrimi var", "prefers-color-scheme" in SVG)
ko("iki renk de yazili",
   SVG.count("#") >= 2)
ko("neden boyle oldugu YAZILI (sayfa degiskenleri burada yok)",
   "temasini goremez" in SVG or "degiskenleri" in SVG)
for ad, palet in (("varsayilan", SC.ACIK), ("koyu", SC.KOYU)):
    ko(f"sekme simgesi '{ad}' temanin renkleriyle ayni", list(palet) == [
        TEMA[ad].get(f"--simge-{i}") for i in (1, 2, 3, 4, 5, "kenar")])
# SVG simgeyi bilmeyen tarayici `/favicon.ico`yu, iPhone ana ekrani
# `/apple-touch-icon.png`yi kendiliginden ister; sayfada baglanti gerekmez.
_ico = (KOK / "docs" / "favicon.ico")
_elma = (KOK / "docs" / "apple-touch-icon.png")
ko("yedek favicon.ico var ve uc boy tasiyor", _ico.is_file()
   and _ico.read_bytes()[:6] == b"\x00\x00\x01\x00\x03\x00")
ko("apple-touch-icon.png var ve 180x180", _elma.is_file()
   and _elma.read_bytes()[16:24] == (180).to_bytes(4, "big") * 2)

# ---------------------------------------------------------------------
baslik("6) CIZIM AYNI: iki dosya ayni sekli ciziyor")
# Iki yerde ayri ayri duruyor (biri sayfa icin, biri tarayici icin);
# sekil farklilasirsa iki ayri logo ortaya cikardi. Artik ikisi de tek
# betikten cikiyor (src/simge_ciz.py); burada YENIDEN uretilip bayt bayt
# karsilastiriliyor, yani elle degistirilen dosya da yakalanir.
ko("simge.svg, simge_ciz.py'nin urettiginin aynisi",
   (KOK / "docs" / "simge.svg").read_bytes() == SC.svg_dosyasi().encode())
ko("simge.js'in cizimi, simge_ciz.py'nin urettiginin aynisi",
   SC.js_bolumu() in JS)
_kucuk, _buyuk = SC.geometri(True), SC.geometri(False)
ko(f"kucuk hali daha sade ({len(_kucuk['odalar'])} oda, buyukte "
   f"{len(_buyuk['odalar'])})", 6 <= len(_kucuk["odalar"]) < len(_buyuk["odalar"]))
ko("ortada altigen var", len(_buyuk["kose"]) == 6)

# ---------------------------------------------------------------------
baslik("6b) YAYINDAKI BES SONUC SAYFASINDA DA LOGO VAR")
# 26 Aralik 2026'da olculdu: sablon logoyu yukluyordu ama yayindaki bes
# sayfa ondan ONCE uretilmisti; hicbirinde logo da simge de yoktu.
_sayfalar = sorted((KOK / "docs").glob("*/sonuc.html"))
ko("bes sonuc sayfasi bulundu", len(_sayfalar) == 5, str(len(_sayfalar)))
for p in _sayfalar:
    m = p.read_text(encoding="utf-8")
    ko(f"{p.parent.name}: sayfa logoyu ve simgeyi yukluyor",
       m.count('<script src="simge.js"></script>') == 1
       and m.count('<link rel="icon" href="simge.svg"') == 1)
    ko(f"{p.parent.name}: iki dosyanin kopyasi kaynakla ayni", all(
        (p.parent / a).is_file()
        and (p.parent / a).read_bytes() == (KOK / "docs" / a).read_bytes()
        for a in ("simge.js", "simge.svg")))

# ---------------------------------------------------------------------
baslik("6c) USTUNE GELINCE PARLAMA: bir kez, istemeyene hic")
ko("dalga yalniz ustune gelince (kendiliginden oynamiyor)",
   "#onko-isaret:hover .onko-isik" in CSS
   and not re.search(r"(?m)^\.onko-isik", CSS))
ko("sonsuz donmuyor", "infinite" not in CSS[CSS.index("LOGO (A80; docs"):])
ko("hareketi azaltan kullanicida kapali",
   re.search(r"prefers-reduced-motion: reduce\)\s*\{\s*#onko-isaret:hover "
             r"\.onko-isik \{ animation: none", CSS) is not None)

# ---------------------------------------------------------------------
baslik("7) GUVENLIK KURALI simgeyi engellemiyor")
_m = re.search(r"img-src ([^;]*);", HTML)
ko("img-src bulundu", bool(_m))
ko("img-src 'self' var (yoksa tarayici KENDI simgesini engelliyor)",
   bool(_m) and "'self'" in _m.group(1), _m.group(1) if _m else "")
ko("disaridan resim hala yasak (* yok, https: yok)",
   bool(_m) and "*" not in _m.group(1) and "https:" not in _m.group(1))

# ---------------------------------------------------------------------
baslik("8) CEVRIMDISI: indirilen zip'te de calisiyor")
_o = re.search(r"ORTAK_DOSYALAR = \(([^)]*)\)", YAYIN, re.S)
ko("ORTAK_DOSYALAR bulundu", bool(_o))
ko("simge.js listede", bool(_o) and '"simge.js"' in _o.group(1))
ko("simge.svg listede", bool(_o) and '"simge.svg"' in _o.group(1))

# ---------------------------------------------------------------------
baslik("9) SAYFAYA HAM HTML YAZILMIYOR")
for yasak in ("innerHTML", "outerHTML", "insertAdjacentHTML", "eval("):
    ko(f"{yasak} yok", yasak not in JS)
ko("ogeler createElementNS ile kuruluyor", "createElementNS" in JS)

# ---------------------------------------------------------------------
baslik("10) EKRAN OKUYUCU: ad iki kez okunmuyor")
# Baslik zaten "OnkoSilico" diyor; isaret AYRICA okunsaydi tekrar olurdu.
ko("baslik isareti sus olarak isaretli", 'aria-hidden", "true"' in JS)
ko("sekme simgesinin kendi adi var (dosya tek basina aciliyor)",
   "<title>" in SVG or 'aria-label' in SVG)

print("\n" + "=" * 70)
print(f"  GECTI: {gecti}   BASARISIZ: {basarisiz}")
print("  SONUC: " + ("GECTI" if basarisiz == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if basarisiz == 0 else 1)
