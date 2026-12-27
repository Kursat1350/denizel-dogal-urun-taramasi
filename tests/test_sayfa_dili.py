#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_sayfa_dili.py — ÜRETİLEN SAYFALARIN VE İŞÇİ MESAJLARININ İNGİLİZCESİ (A72/4).

argv[1] = proje kökü

Ne denetleniyor:
  * Python (`src/sayfa_dili.py`) ile tarayıcı (`docs/dil.js`) AYNI anahtarı
    hesaplıyor mu. Ayrışırsa sayfa bütün metinleri "(Türkçe)" gösterir;
    hiçbir Python testi bunu fark etmez (Node ile koşuluyor).
  * Sayıların yer tutucuya çevrilmesi: tanıtıcıların içindeki sayılar
    (CYP3A4, CHEMBL203, Erlotinib_control) DOKUNULMADAN kalıyor mu.
  * Anahtarlama iki kez koşunca aynı sonucu veriyor mu (kapak her
    üretimde yayındaki anahtarlı sayfaları yeniden okuyor).
  * Bağlantılar ve form kutuları İngilizcede korunuyor mu.
  * Yayındaki sayfaların HER anahtarının sözlükte karşılığı var mı.
  * İşçi kalıpları: işçinin kaynak kodundaki her cümlenin İngilizcesi
    var mı, artık işçide olmayan çeviri kalmış mı; yer tutucu sayıları
    iki dilde aynı mı; kalıp düzenli ifadesi gerçek bir mesajı tutuyor mu.
  * Dil dosyaları sonuç sayfalarının yanında ve ORTAK dosyalarda mı.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()
os.environ["GBM_ROOT"] = str(KOK)
sys.path.insert(0, str(KOK / "src"))

import sayfa_dili as SD  # noqa: E402
import isci_dili as ID  # noqa: E402
from isci_ingilizce import ISCI_EN  # noqa: E402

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
    print("\n" + s)
    print("-" * min(len(s), 70))


# ---------------------------------------------------------------------------
baslik("1. Anahtar: Python ile dil.js ayni")
ORNEKLER = ["Özet", "Hedefe özgü sınır: {0} ve {1}", "çğıöşü ÇĞİÖŞÜ — ✓ ⚠",
            "", "a" * 500, "Mutasyon riski (Ames): UYARI (olasılık {0})"]
node = shutil.which("node")
if not node:
    ko("node bulunamadi: anahtar karsilastirmasi KOSMADI", False)
else:
    betik = (
        "const bos=new Proxy(function(){},{get:(h,k)=>k===Symbol.toPrimitive?"
        "(()=>''):bos,apply:()=>bos});"
        "global.window={addEventListener(){},dispatchEvent(){}};"
        "global.CustomEvent=function(){};global.Event=function(){};"
        "global.document={readyState:'complete',body:bos,"
        "documentElement:bos,addEventListener(){},getElementById(){return null},"
        "querySelectorAll(){return []}};global.localStorage={getItem(){return null},"
        "setItem(){}};global.navigator={languages:[]};"
        "require(process.argv[1]);"
        "const o=JSON.parse(process.argv[2]);"
        "console.log(JSON.stringify(o.map(s=>window.OnkoDil.anahtar(s))));")
    try:
        cik = subprocess.run(
            [node, "-e", betik, str(KOK / "docs" / "dil.js"),
             json.dumps(ORNEKLER, ensure_ascii=False)],
            capture_output=True, text=True, encoding="utf-8", timeout=60)
        js = json.loads(cik.stdout.strip().splitlines()[-1])
        py = [SD.anahtar(s) for s in ORNEKLER]
        ko("6 ornekte anahtarlar birebir ayni", js == py,
           f"\n    js={js}\n    py={py}\n    {cik.stderr[-400:]}")
    except Exception as e:  # noqa: BLE001
        ko("node calistirilamadi", False, repr(e))

# ---------------------------------------------------------------------------
baslik("2. Sayilar yer tutucuya, taniticilar dokunulmadan")
y, s = SD.sablon("CYP3A4 inhibisyonu: 0.31, CHEMBL203 ve Erlotinib_control; 21 bilesik")
ko("CYP3A4 bozulmadi", "CYP3A4" in y, y)
ko("CHEMBL203 ve _control tutucuya gitti",
   "CHEMBL203" in s and "Erlotinib_control" in s, str(s))
ko("ondalik ve tam sayi tutucuya gitti", "0.31" in s and "21" in s, str(s))

# ---------------------------------------------------------------------------
baslik("3. Anahtarlama: iki kez kosmak ayni sonucu verir, kutu ve baglanti korunur")
ORNEK = ("<html><body><section><h2>Yöntem ve sınırlar</h2>"
         "<p>Bu sayfa <a href='x'>CC BY-NC-SA 4.0</a> ile verilmektedir; "
         "21 bileşik var.</p>"
         "<div class=\"kunye\"><div><b>Hedef</b>insan EGFR kinaz alanı</div></div>"
         "<label><input type='checkbox' id='k'> Yalnızca referanstan iyi bağlananlar</label>"
         "</section></body></html>")
bilinen = set(SD.sozluk())
bir = SD.anahtarla(ORNEK, bilinen, {})
iki = SD.anahtarla(bir, bilinen, {})
ko("ikinci kosum degistirmiyor", bir == iki)
ko("baglanti korunuyor (data-dil-koru)", 'data-dil-koru="1"' in bir, bir[:400])
ko("form kutusu yerinde", "id='k'" in bir)
ko("kunyenin ILK satiri da anahtarli",
   re.search(r'<b data-dil="s\.[0-9a-f]{16}">Hedef</b>', bir) is not None, bir)
ko("sayi data-dil-s ile saklaniyor", 'data-dil-s="' in bir)

# ---------------------------------------------------------------------------
baslik("4. Yayindaki sayfalarin her anahtari sozlukte")
# A84: sonuc tablolari `sonuclar.html`ye tasindi; giris ve "Ogren" sayfalari
# da ayni denetimden geciyor.
HEDEF_SAYFALARI = sorted((KOK / "docs").glob("*/sonuc.html"))
SAYFALAR = ([KOK / "docs" / "sonuclar.html", KOK / "docs" / "index.html"]
            + sorted((KOK / "docs" / "ogren").glob("*.html"))
            + HEDEF_SAYFALARI)
eksik, _ = SD.eksikler(SAYFALAR)
ko(f"{len(SAYFALAR)} sayfada cevirisi olmayan metin yok", not eksik,
   "\n    " + "\n    ".join(eksik[:10]))
EN_SAYFA = (KOK / "docs" / "dil-en-sayfa.js").read_bytes()
for f in HEDEF_SAYFALARI:
    h = f.read_text(encoding="utf-8")
    d = f.parent
    ko(f"{d.name}: dil dosyalari yaninda ve sayfa yukluyor",
       all((d / a).exists() for a in ("dil.js", "dil-en.js", "dil-en-sayfa.js"))
       and 'src="dil-en-sayfa.js"' in h and 'src="dil.js"' in h)
    ko(f"{d.name}: sozluk kopyasi guncel",
       (d / "dil-en-sayfa.js").read_bytes() == EN_SAYFA)
    ko(f"{d.name}: tablo dil degisince yeniden ciziliyor",
       "onko-dil" in h and "OnkoDil.deger" in h)
YAYIN = (KOK / "src" / "07_yayinla.py").read_text(encoding="utf-8")
ko("dil-en-sayfa.js ORTAK dosyalarda", '"dil-en-sayfa.js"' in YAYIN)
KAPAK = (KOK / "docs" / "sonuclar.html").read_text(encoding="utf-8")
ko("kapak sozlugu yukluyor", 'src="dil-en-sayfa.js"' in KAPAK)
ko("kapakta Turkce sekme adinin Ingilizcesi var",
   'data-sekme-en="Candidates"' in KAPAK)

# ---------------------------------------------------------------------------
baslik("5. Isci mesajlari")
kaliplar = ID.isci_kaliplari()
ko(f"isci kodundan kalip cikti ({len(kaliplar)})", len(kaliplar) > 50)
e = ID.eksikler()
ko("her isci cumlesinin Ingilizcesi var", not e, "\n    " + "\n    ".join(e[:8]))
o = ID.olu_ceviriler()
ko("iscide artik olmayan ceviri yok", not o, "\n    " + "\n    ".join(o[:8]))
tutmayan = [k for k, v in ISCI_EN.items()
            if sorted(set(re.findall(r"\{\d+\}", k)))
            != sorted(set(re.findall(r"\{\d+\}", v)))]
ko("yer tutucular iki dilde ayni", not tutmayan, str(tutmayan[:3]))
turkce = [v for v in ISCI_EN.values() if re.search(r"[çğıöşüÇĞİÖŞÜ]", v)]
ko("Ingilizcelerde Turkce harf yok", not turkce, str(turkce[:3]))
liste = ID.ingilizce_listesi()
ornek = "12 molekul, hedef egfr"
tutan = [en for desen, en in liste if re.match(desen, ornek)]
ko("kalip gercek bir mesaji tutuyor", tutan[:1] == ["{0} molecules, target {1}"],
   str(tutan))
SAYFA = (KOK / "docs" / "hesapla.html").read_text(encoding="utf-8")
HJS = (KOK / "docs" / "hesapla.js").read_text(encoding="utf-8")
ko("hesap sayfasi kalip dosyasini yukluyor", 'src="dil-en-sayfa.js"' in SAYFA)
ko("ilerleme mesaji ceviriden geciyor", "ISCI(p.mesaj" in HJS)
ko("isci uyarilari ceviriden geciyor", "o.uyarilar.map(ISCI)" in HJS)
ko("kalip listesi sozluk dosyasinda", b"window.OnkoDilENIsci" in EN_SAYFA)

print("\n" + "=" * 70)
print(f"  GECEN: {gecti}   KALAN: {basarisiz}")
print("  SONUC: " + ("GECTI" if basarisiz == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(1 if basarisiz else 0)
