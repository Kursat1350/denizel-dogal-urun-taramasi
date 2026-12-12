#!/usr/bin/env python3
"""
app/hata_bildirimi.py denetimleri.

Bu modulun TEK isi bir seyi gondermemek: arastirmacinin kendi molekul
kutuphanesini tasiyan bir sunucudan ucuncu bir servise kazara veri
gitmesi geri alinamaz. O yuzden testlerin cogu "gitmedi mi" diye soruyor.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else \
    Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "app"))
sys.path.insert(0, str(KOK / "src"))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

GECEN = 0
KALAN = 0


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}")
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))


def bolum(ad: str) -> None:
    print(f"\n--- {ad} ---")


# DSN'i ONCE temizle: gercek ortamda tanimliysa testler yaniltici olurdu.
os.environ.pop("GBM_SENTRY_DSN", None)
os.environ.pop("GBM_SENTRY_ORTAM", None)

import hata_bildirimi as HB  # noqa: E402

KAYNAK = (KOK / "app" / "hata_bildirimi.py").read_text(encoding="utf-8")
ARAYUZ = (KOK / "app" / "arayuz.py").read_text(encoding="utf-8")
BASLAT = (KOK / "ARAYUZ_BASLAT.py").read_text(encoding="utf-8")

print("=" * 70)
print("  HATA BILDIRIMI DENETIMLERI")
print("=" * 70)

# ---------------------------------------------------------------- 1
bolum("1) DSN yoksa tamamen kapali")
d = HB.baslat()
ok("baslat() KAPALI bildiriyor", d.startswith("KAPALI"), d)
ok("sebebi yaziyor (DSN tanimli degil)", "GBM_SENTRY_DSN" in d, d)
ok("cokmelerin nerede kaldigini soyluyor", "log" in d.lower(), d)
ok("etkin() False", HB.etkin() is False)
ok("durum() baslat ile ayni", HB.durum() == d)
ok("kapaliyken bildir() False doner ve bir sey yapmaz",
   HB.bildir(ValueError("x")) is False)
ok("DSN yoksa sentry_sdk import EDILMIYOR",
   "sentry_sdk" not in sys.modules)

# ---------------------------------------------------------------- 2
bolum("2) Ev dizini yollari maskeleniyor (kullanici adi sizmiyor)")
for ham, gizlenen in (
        (r"C:\Users\Arat\Documents\proje\x.py", "Arat"),
        (r"D:\Users\BaskaBiri\a", "BaskaBiri"),
        ("/home/Ersinzade/venv/bin/python", "Ersinzade"),
        ("/Users/someone/proje", "someone"),
        ("/mnt/c/Users/Arat/proje", "Arat")):
    t = HB.temizle(ham)
    ok(f"{ham} -> ad gitti", gizlenen not in t, t)
ok("yerine isaret konuyor", HB.EV_YERINE in HB.temizle("/home/x/y"))

# ---------------------------------------------------------------- 3
bolum("3) Calisma alani anahtari maskeleniyor")
for anahtar in ("a3f9bc2e", "a3f9bc2e81d4", "23bfcba51470bdb9",
                "0" * 64):
    t = HB.temizle(f"alan {anahtar} icin kosu")
    ok(f"{len(anahtar)} haneli anahtar gitti", anahtar not in t, t)
ok("7 hane anahtar SAYILMIYOR (kisa onaltilik sayi maskelenmez)",
   "a3f9bc2" in HB.temizle("deger a3f9bc2"))
ok("anahtar yerine isaret konuyor",
   HB.ANAHTAR_YERINE in HB.temizle("x a3f9bc2e81d4 y"))

# ---------------------------------------------------------------- 4
bolum("4) temizle() metin olmayani bozmuyor")
for deger in (42, 3.5, None, True, b"ham"):
    ok(f"{type(deger).__name__} oldugu gibi doner",
       HB.temizle(deger) is deger)

# ---------------------------------------------------------------- 5
bolum("5) Derin temizlik: Sentry olayinin her kosesi")
olay = {
    "exception": {"values": [{"stacktrace": {"frames": [
        {"filename": r"C:\Users\Arat\app\arayuz.py", "function": "kos",
         "vars": {"yol": "/home/Ersinzade/x"}}]}}]},
    "tags": {"alan": "a3f9bc2e81d4"},
    "breadcrumbs": [{"message": "alan 23bfcba51470bdb9 acildi"}],
    "sayi": 42, "bos": None, "demet": ("a3f9bc2e81d4", 7),
}
tem = HB._once_gonder(olay, None)
metin = json.dumps(tem, default=str)
ok("yigin izindeki ev dizini gitti", "Arat" not in metin, metin[:160])
ok("ic ice degiskendeki ev dizini gitti", "Ersinzade" not in metin)
ok("etiketteki anahtar gitti", "a3f9bc2e81d4" not in metin)
ok("iz kaydindaki anahtar gitti", "23bfcba51470bdb9" not in metin)
ok("sayi korunuyor", tem["sayi"] == 42)
ok("None korunuyor", tem["bos"] is None)
ok("demet demet kaliyor", isinstance(tem["demet"], tuple))
ok("yapi bozulmuyor",
   isinstance(tem["exception"]["values"], list)
   and len(tem["exception"]["values"]) == 1)

bolum("5b) Derinlik siniri sonsuz dongu yapmiyor")
ic = {"a": "a3f9bc2e81d4"}
for _ in range(40):
    ic = {"x": ic}
try:
    HB._once_gonder(ic, None)
    ok("40 kat ic ice sozluk cokmuyor", True)
except RecursionError:
    ok("40 kat ic ice sozluk cokmuyor", False, "RecursionError")

bolum("5c) Temizlik basarisizsa olay HIC gonderilmiyor")


class Patlayan(dict):
    def items(self):  # noqa: D102
        raise RuntimeError("kasten")


ok("_once_gonder None doner (olayi dusurur)",
   HB._once_gonder(Patlayan(), None) is None)

# ---------------------------------------------------------------- 6
bolum("6) SMILES bilerek maskelenMIYOR -- ve bu belgelenmis")
ok("SMILES metni degismiyor",
   HB.temizle("CCO islenemedi") == "CCO islenemedi")
ok("yerel degiskenler KAPALI (sizintinin asil yolu)",
   "include_local_variables=False" in KAYNAK)
ok("gerekcesi yazili", "yerel degisken" in KAYNAK.lower())

# ---------------------------------------------------------------- 7
bolum("7) init ayarlari: ne gonderilmeyecegi kodda zorlanmis")
for parca, ad in (
        ("send_default_pii=False", "PII kapali"),
        ("include_local_variables=False", "yerel degiskenler kapali"),
        ("before_send=_once_gonder", "her olay temizlikten geciyor"),
        ("traces_sample_rate=0.0", "performans izleme kapali"),
        ("profiles_sample_rate=0.0", "profilleme kapali")):
    ok(ad, parca in KAYNAK, parca)

# ---------------------------------------------------------------- 8
bolum("8) DSN var, sentry-sdk yok -> GORUNUR not, cokme yok")
os.environ["GBM_SENTRY_DSN"] = "https://abc@o1.ingest.sentry.io/1"
d2 = HB.baslat()
try:
    import sentry_sdk  # noqa: F401,PLC0415
    kurulu = True
except ImportError:
    kurulu = False
if kurulu:
    ok("sentry-sdk kurulu: ACIK ya da anlasilir hata", d2.startswith(("ACIK", "KAPALI")), d2)
else:
    ok("kurulu degil diyor", "sentry-sdk kurulu degil" in d2, d2)
    ok("nasil kurulacagini soyluyor", "pip install sentry-sdk" in d2, d2)
    ok("etkin() hala False", HB.etkin() is False)
os.environ.pop("GBM_SENTRY_DSN", None)

# ---------------------------------------------------------------- 9
bolum("9) Arayuze bagli ve pakete giriyor")
ok("arayuz.py modulu import ediyor",
   "import hata_bildirimi as HB" in ARAYUZ)
ok("arayuz.py acilista durumu BASIYOR",
   "HB.baslat()" in ARAYUZ)
ok("durum satirinin etiketi var", "hata bildirimi" in ARAYUZ)
ok("ARAYUZ_BASLAT.py pakete koyuyor (zip'ten kuran da alsin)",
   '"hata_bildirimi.py"' in BASLAT)

# ---------------------------------------------------------------- 10
bolum("10) Kaynak guvenceleri")
ok("varsayilan kapali, gerekcesiyle",
   "VARSAYILAN KAPALI" in KAYNAK)
ok("alanlar.py'ye BAGIMLI DEGIL (o coktugunde de calismali)",
   "import alanlar" not in KAYNAK)
ok("bildir() kendi hatasini yutuyor (sunucu cokmemeli)",
   "sunucu cokmemeli" in KAYNAK)
ok("RE_ANAHTAR kopyalanma gerekcesi yazili",
   "KOPYALANIYOR" in KAYNAK)

print()
print("=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
