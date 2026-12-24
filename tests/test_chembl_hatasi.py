#!/usr/bin/env python3
"""
ChEMBL sunucusu veri yerine WEB SAYFASI donduruyor: hata OKUNUR MU?

NEDEN BU SUIT VAR (olculdu: 24 Aralik 2026, gercek bir kosumda)
  Aracin ilk kesip-devam denemesinde asama 1 duser ve kullanicinin ekraninda
  son satirlar olarak Google Analytics betikleri ile `</html>` gorunur.
  Sebep: `chembl_webresource_client` hata durumunda sunucunun govdesini
  OLDUGU GIBI istisnaya koyuyor (`http_errors.py:113`, `new_client.py:27`),
  EBI arizalandiginda o govde de bir web sayfasi oluyor. Olculen govde
  122 843 karakterdi.

  Kullanici acisindan bu, "kod bozuldu" demektir. Oysa bozuk olan karsi
  taraf ve yapilacak sey beklemek. Mesajin bunu SOYLEMESI gerekiyor.

NE SINANIYOR
  1) Yardimci, yuz kilobaytlik bir HTML sayfasini tek satirlik, kisa ve
     sade Turkce bir mesaja ceviriyor.
  2) Mesaj sucu dogru yere atiyor: kullanicinin molekulleri/ayarlari degil.
  3) Teshis icin govdenin basi KORUNUYOR (sayfayi atmak degil kisaltmak).
  4) HTML OLMAYAN hatalar bozulmadan geciyor; her hatayi "sunucu arizali"
     diye etiketlemek yeni bir yalan olurdu.
  5) Cagri yeri GERCEKTEN sarmalanmis. Bu AST ile bakiliyor, metin
     aramasiyla DEGIL (kusur 16'nin dersi): `fetch_chembl` cagrisi bir
     `try` govdesinde olmali, yakalayici da yardimciyi kullanip `from None`
     ile firlatmali -- zincir birakilirsa ayni HTML bir kez daha basilir ve
     butun kirpma bosa gider.
"""
from __future__ import annotations

import ast as _ast
import importlib.util
import sys
from pathlib import Path

SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else \
    Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

GECEN = 0
KALAN = 0


def ok(ad: str, kosul: bool) -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [TAMAM] {ad}")
    else:
        KALAN += 1
        print(f"  [HATA ] {ad}")


DOSYA = SRC / "01_data_prep.py"
print(f"\n--- {DOSYA.name}: sunucu HTML dondurunce ---")
ok("betik duruyor", DOSYA.exists())

spec = importlib.util.spec_from_file_location("_dp", DOSYA)
mod = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(mod)
except SystemExit:
    pass

f = getattr(mod, "_chembl_hatasini_okunakli_yap", None)
ok("yardimci var", callable(f))

if callable(f):
    # EBI'nin gercek hata sayfasinin kalibi: uzun HTML + Analytics betigi.
    # Bas kismi bilerek 120 karakterden UZUN: teshis alintisi yalnizca
    # basi aliyor, boylece dolgu metni alintiya hic girmiyor ve asagida
    # "govde hic dokulmedi mi" diye NET soru sorulabiliyor.
    SAYFA = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head><title>Error</title>\n"
             "<meta name=\"generator\" content=\"" + ("e" * 200) + "\">\n"
             "</head>\n<body>\n" + ("<p>sunucu bakimda</p>\n" * 6000) +
             "<!-- Google Analytics -->\n"
             "<script async src=\"https://www.googletagmanager.com/gtag/js?id=G-DGQJ9J085B\">"
             "</script>\n</body>\n</html>\n")
    ok("deneme sayfasi gercekci (>100 bin karakter)", len(SAYFA) > 100_000)

    m = f(Exception(SAYFA))
    ok("mesaj kisaldi (600 karakterin altinda)", len(m) < 600)
    ok("mesaj TEK SATIR", m.count("\n") == 0)
    # Sayfada 6000 kopya var; mesajda bir tane bile olmamali.
    ok("govde hic dokulmedi", "sunucu bakimda" not in m)
    ok("kapanis etiketi dokulmedi", "</html>" not in m)
    ok("'WEB SAYFASI' dendi", "WEB SAYFASI" in m)
    ok("sunucu adi yazili", "ebi.ac.uk" in m)
    ok("suc kullaniciya atilmadi", "yanlislik YOK" in m)
    ok("ne yapacagi yazili", "yeniden deneyin" in m)
    ok("teshis icin govdenin basi kaldi", "DOCTYPE" in m or "<html" in m)

    # HTML OLMAYAN hata bozulmadan gecmeli.
    d = f(ValueError("baglanti kurulamadi"))
    ok("sade hata bozulmadan geciyor", "baglanti kurulamadi" in d)
    ok("sade hataya 'web sayfasi' denmiyor", "WEB SAYFASI" not in d)
    ok("sade hatada tur adi var", "ValueError" in d)

    # Cok uzun ama HTML OLMAYAN hata da kirpilmali.
    u = f(RuntimeError("x" * 5000))
    ok("uzun sade hata da kirpildi", len(u) < 600)
    ok("uzun sade hataya 'web sayfasi' denmiyor", "WEB SAYFASI" not in u)

print("\n--- cagri yeri gercekten sarmalanmis mi (AST) ---")
agac = _ast.parse(DOSYA.read_text(encoding="utf-8"))

sarmali = False
from_none = False
yardimci_kullanildi = False
for d in _ast.walk(agac):
    if not isinstance(d, _ast.Try):
        continue
    cagriyor = any(
        isinstance(c, _ast.Call) and isinstance(c.func, _ast.Name)
        and c.func.id == "fetch_chembl"
        for g in d.body for c in _ast.walk(g))
    if not cagriyor:
        continue
    sarmali = True
    for h in d.handlers:
        for r in _ast.walk(h):
            if isinstance(r, _ast.Raise):
                # `from None` -> cause None ama `raise X from None` ayirt
                # edilsin diye: ast'te cause = Constant(None).
                if isinstance(r.cause, _ast.Constant) and r.cause.value is None:
                    from_none = True
                if any(isinstance(c, _ast.Name)
                       and c.id == "_chembl_hatasini_okunakli_yap"
                       for c in _ast.walk(r)):
                    yardimci_kullanildi = True

ok("fetch_chembl cagrisi bir try govdesinde", sarmali)
ok("yakalayici yardimciyi kullaniyor", yardimci_kullanildi)
ok("`from None` ile firlatiliyor (zincir HTML'i tekrar basmasin)", from_none)

print()
print("=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
