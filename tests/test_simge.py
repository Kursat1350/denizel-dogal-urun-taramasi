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
INDEKS = (KOK / "docs" / "index.html").read_text(encoding="utf-8")

print("=" * 70)
print("  LOGO: SEKME SIMGESI ve BASLIK ISARETI (A73)")
print("=" * 70)

# ---------------------------------------------------------------------
baslik("1) DOSYALAR VAR")
ko("docs/simge.js var", len(JS) > 500)
ko("docs/simge.svg var", len(SVG) > 200)

# ---------------------------------------------------------------------
baslik("2) DORT SAYFA KAYNAGININ DORDUNE DE BAGLI (tek kaynak)")
for ad, metin in (("hesapla.html", HTML), ("index.html", INDEKS),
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
ko("baslik isareti --mur kullaniyor", "var(--mur)" in JS)
ko("cizgiler currentColor", 'stroke", "currentColor"' in JS)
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

# ---------------------------------------------------------------------
baslik("6) CIZIM AYNI: iki dosya ayni sekli ciziyor")
# Iki yerde ayri ayri duruyor (biri sayfa icin, biri tarayici icin);
# sekil farklilasirsa iki ayri logo ortaya cikardi.
_alt = "M16 11.5 L19.9 13.75 L19.9 18.25 L16 20.5 L12.1 18.25 L12.1 13.75 Z"
ko("altigen cekirdek: simge.svg", _alt in SVG)
ko("altigen cekirdek: simge.js", _alt in JS)
ko("kabuk spirali: iki dosyada da", "A13 13 0 0 1 16 29" in SVG
   and "A13 13 0 0 1 16 29" in JS)
ko("ikisi de ayni kutuda (viewBox 0 0 32 32)",
   '"0 0 32 32"' in SVG and '"0 0 32 32"' in JS)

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
