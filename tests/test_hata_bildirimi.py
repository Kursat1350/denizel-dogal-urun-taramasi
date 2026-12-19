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
BASLAT = (KOK / "BASLAT.py").read_text(encoding="utf-8")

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
# NOT: PII / yerel degisken / profil anahtarlari artik dogrudan
# init cagrisinda DEGIL, _gizlilik_secenekleri()'nde duruyor -- cunku
# sentry-sdk 3.x o anahtarlarin adlarini degistirdi (asagidaki "CANLI
# SINAMA" bolumune bak). Burada SOZLUKLERI siniyoruz, metni degil.
for parca, ad in (
        ("before_send=_once_gonder", "her olay temizlikten geciyor"),
        ("traces_sample_rate=0.0", "performans izleme kapali")):
    ok(ad, parca in KAYNAK, parca)
ok("PII kapali (2.x anahtari)", HB.GIZLILIK_2X["send_default_pii"] is False)
ok("yerel degiskenler kapali (2.x anahtari)",
   HB.GIZLILIK_2X["include_local_variables"] is False)
ok("profilleme kapali (2.x anahtari)",
   HB.GIZLILIK_2X["profiles_sample_rate"] == 0.0)
ok("profilleme kapali (3.x karsiligi)",
   HB.VERI_TOPLAMA_KAPALI["frame_context_lines"] == 0)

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
# ESKIDEN: baslaticinin dosya listesinde "hata_bildirimi.py" yaziyor mu diye
# bakiliyordu, cunku Colab'a yalnizca listedeki dosyalar kopyalaniyordu ve
# listeye girmeyen modul sessizce dusuyordu. A38 ile zip yukleme kalkti: kod
# GitHub'dan iniyor, yani depodaki HER dosya gidiyor. Dogru denetim artik
# "liste guncel mi" degil, "baslatici boyle bir liste TUTMUYOR mu".
ok("baslatici dosya izin listesi TUTMUYOR (modul sessizce dusemez)",
   "STAGE_FILES" not in BASLAT and "APP_FILES" not in BASLAT)
ok("modul teslimde duruyor", (KOK / "app" / "hata_bildirimi.py").is_file())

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

# =====================================================================
bolum("CANLI SINAMADA BULUNAN UC KUSUR (17 Aralik 2026)")
# Bu bolumun tamami, modul ILK KEZ gercek bir Sentry hesabina karsi
# kosturulunca ortaya cikti. Oncesinde 53 denetim geciyordu ve belgede
# "canli bir hesaba karsi denenmedi" yaziyordu; denenince uc ayri kusur
# cikti ve ucu de sessizdi.

# --- Kusur A: temizleyici olayin KENDI kimligini yiyordu -------------
# Her olay HTTP 400 ile geri donuyordu, yani HICBIR olay ulasmiyordu.
_olay = {
    "event_id": "9f8e7d6c5b4a39281716151413121110",
    "contexts": {"trace": {"trace_id": "aabbccddeeff00112233445566778899",
                           "span_id": "1122334455667788"}},
    "extra": {"alan_anahtari": "a1b2c3d4e5f6a7b8"},
}
_t = HB._derin_temizle(_olay)
ok("event_id KORUNUYOR (maskelenirse Sentry 400 doner)",
   _t["event_id"] == "9f8e7d6c5b4a39281716151413121110",
   f"geldi: {_t['event_id']!r}")
ok("trace_id korunuyor",
   _t["contexts"]["trace"]["trace_id"] == "aabbccddeeff00112233445566778899")
ok("span_id korunuyor",
   _t["contexts"]["trace"]["span_id"] == "1122334455667788")
ok("ama alan anahtari HALA maskeleniyor",
   _t["extra"]["alan_anahtari"] == HB.ANAHTAR_YERINE,
   f"geldi: {_t['extra']['alan_anahtari']!r}")
ok("DOKUNULMAZ listesi kimlik alanlarini sayiyor",
   {"event_id", "trace_id", "span_id"} <= set(HB.DOKUNULMAZ))
ok("kusurun gerekcesi kodda yazili", "HTTP 400" in KAYNAK)

# --- Kusur B: SDK 3.x gizlilik varsayilanlarini TERSINE cevirdi ------
try:
    import sentry_sdk as _sdk  # noqa: F401
    _SDK_VAR = True
except ImportError:
    _SDK_VAR = False

_giz, _hata = HB._gizlilik_secenekleri()
if not _SDK_VAR:
    # sentry-sdk kurulu degil: FAIL-CLOSED yolu sinaniyor. Bos bir
    # secenek sozlugu dondurup "2.x'tir herhalde" demek, PII'yi varsayilan
    # olarak ACIK birakirdi -- asil tehlike o.
    ok("sentry-sdk yokken gizlilik KURULAMIYOR diyor", bool(_hata), _hata)
    ok("sentry-sdk yokken bos secenekle devam ETMIYOR", _giz == {})
    ok("fail-closed gerekcesi kodda yazili", "fail-closed" in KAYNAK)
    ok("surum farki kodda belgelenmis", "TERSINE" in KAYNAK)
    ok("3.x kilidi yine de tanimli",
       HB.VERI_TOPLAMA_KAPALI["stack_frame_variables"] is False)
elif "data_collection" in _giz:                    # sentry-sdk 3.x
    _dc = _giz["data_collection"]
    ok("3.x: yerel degiskenler KAPALI",
       _dc.get("stack_frame_variables") is False)
    ok("3.x: user_info (PII) KAPALI", _dc.get("user_info") is False)
    ok("3.x: kaynak kod satiri gonderilmiyor",
       _dc.get("frame_context_lines") == 0)
    ok("3.x: HTTP govdesi gonderilmiyor", _dc.get("http_bodies") == [])
    ok("3.x: cerez KAPALI", _dc.get("cookies", {}).get("mode") == "off")
else:                                              # sentry-sdk 2.x
    ok("2.x: send_default_pii False", _giz.get("send_default_pii") is False)
    ok("2.x: include_local_variables False",
       _giz.get("include_local_variables") is False)
    ok("2.x: profil ornekleme 0", _giz.get("profiles_sample_rate") == 0.0)
    ok("2.x: data_collection anahtari gonderilmiyor",
       "data_collection" not in _giz)
    ok("2.x yolu 3.x anahtarlarini karistirmiyor",
       "stack_frame_variables" not in _giz)
ok("bilinmeyen secenegi 'silip gecme' yolu YOK -- surum okunuyor",
   "DEFAULT_OPTIONS" in KAYNAK and "fail-closed" in KAYNAK)
ok("3.x kilidinde acik kalan kategori yok",
   not [k for k, v in HB.VERI_TOPLAMA_KAPALI.items() if v is True])
ok("3.x varsayilanlarinin TERS oldugu kodda yazili",
   "TERSINE" in KAYNAK and "stack_frame_variables" in KAYNAK)

# --- Kusur C: push_scope 3.x'te kaldirildi, bildir() sessizce coktu --
ok("bildir() tek bir kapsam adina baglanmiyor",
   "new_scope" in KAYNAK and "push_scope" in KAYNAK)
ok("bildir() basarisizligi artik SESSIZ degil",
   "GONDERIM BASARISIZ" in KAYNAK)

# --- Ikinci katman: SDK ne derse desin, bunlar olaydan sokuluyor -----
_ham = {
    "exception": {"values": [{"stacktrace": {"frames": [{
        "filename": "x.py",
        "vars": {"smiles": "CCO"},
        "context_line": "gizli = 1",
        "pre_context": ["a"], "post_context": ["b"],
    }]}}]},
    "request": {"cookies": {"session": "s"}, "env": {"REMOTE_ADDR": "1.2.3.4"},
                "data": {"x": 1}, "headers": {"Authorization": "Bearer x"}},
    "user": {"id": 5, "ip_address": "1.2.3.4"},
}
_c = HB._cikar_toplananlar(_ham)
_cerceve = _c["exception"]["values"][0]["stacktrace"]["frames"][0]
ok("cerceve 'vars' sokuldu", "vars" not in _cerceve)
ok("context_line sokuldu", "context_line" not in _cerceve)
ok("pre/post_context sokuldu",
   "pre_context" not in _cerceve and "post_context" not in _cerceve)
ok("filename KALDI (yigin izi okunabilir kalmali)",
   _cerceve.get("filename") == "x.py")
ok("cerez sokuldu", "cookies" not in _c["request"])
ok("env (IP) sokuldu", "env" not in _c["request"])
ok("istek govdesi sokuldu", "data" not in _c["request"])
ok("Authorization basligi sokuldu", "headers" not in _c["request"])
ok("user alani tamamen sokuldu", "user" not in _c)
ok("iki kat olmasinin gerekcesi yazili", "tek katman yetmez" in KAYNAK)

print()
print("=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
