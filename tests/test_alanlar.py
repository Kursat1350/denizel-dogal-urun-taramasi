#!/usr/bin/env python3
"""
Cok kullanicili calisma alanlari + kuyruk testi.

NE SINANIYOR
  1) Anahtar dogrulama — anahtar DOSYA YOLUNA giriyor; ".." ya da surucu
     harfi iceren bir anahtar kabul edilirse sunucudaki herhangi bir klasor
     okutulabilir. Bu yuzden beyaz liste harfi harfine sinaniyor.
  2) alan_baglami() config'in kokunu alana cekiyor VE cikista geri aliyor.
     Geri alinmazsa bir sonraki istek SESSIZCE son kullanicinin klasorunu
     okur; ekranda hicbir sey bozuk gorunmez, sadece veri BASKASININ olur.
  3) Iki alan GERCEKTEN ayri yaziyor: ayni anda degil, ard arda iki kosu
     baslatilip her birinin gunlugunun KENDI alaninda olustugu dogrulaniyor.
  4) Kuyruk: sinir dolu ise istek reddedilmiyor, siraya giriyor; yer
     bosaldiginda KENDILIGINDEN basliyor; kuyruktaki istek iptal edilebiliyor.
  5) Alt surec ortami: GBM_ROOT alanin koku, GBM_BIN ise PAYLASILAN klasor
     (yoksa GNINA 1.9 GB olarak her alan icin yeniden inerdi).

Kullanim:
  <python> test_alanlar.py <proje_koku>
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

GECEN, KALAN = 0, 0

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))


def baslik(t: str) -> None:
    print("\n" + "-" * 70)
    print("  " + t)
    print("-" * 70)


PROJE = Path(sys.argv[1]).resolve()
SUNUCU_KOK = Path(tempfile.mkdtemp(prefix="gbm_alan_test_"))
os.environ["GBM_ROOT"] = str(SUNUCU_KOK)
os.environ.pop("GBM_BIN", None)
os.environ["GBM_ES_ZAMANLI"] = "1"
sys.path.insert(0, str(PROJE / "app"))
sys.path.insert(0, str(PROJE / "src"))

import config  # noqa: E402
import alanlar as AL  # noqa: E402
import is_yoneticisi as IY  # noqa: E402

assert config.PROJECT_ROOT == SUNUCU_KOK, f"GBM_ROOT islemedi: {config.PROJECT_ROOT}"
print(f"sunucu koku: {SUNUCU_KOK}")


def bekle(kosul, saniye: float = 30.0, aralik: float = 0.1) -> bool:
    t0 = time.time()
    while time.time() - t0 < saniye:
        if kosul():
            return True
        time.sleep(aralik)
    return False


# ===========================================================================
baslik("1) Anahtar dogrulama (yol kacisi)")
# ===========================================================================
KOTU = ["..", "../..", "../../etc/passwd", "..\\..\\Windows", "/etc/passwd",
        "C:/Windows", "c:\\windows", "a/b", "a\\b", "deadbeef/..",
        "ZZZZZZZZ", "dead beef!", "dead-beef", "", "   ", None,
        "abc", "0123456", "." * 16, "deadbeef" * 9]
for k in KOTU:
    ok(f"reddedildi: {k!r}", AL.anahtar_temizle(k) is None,
       str(AL.anahtar_temizle(k)))

IYI = {"deadbeef": "deadbeef", "DEADBEEF": "deadbeef",
       "  deadbeef  ": "deadbeef", "dead beef": "deadbeef",
       "a" * 64: "a" * 64}
for ham, bek in IYI.items():
    ok(f"kabul edildi: {ham!r}", AL.anahtar_temizle(ham) == bek,
       str(AL.anahtar_temizle(ham)))

ok("uretilen anahtar kendi dogrulamasini geciyor",
   all(AL.anahtar_temizle(AL.anahtar_uret()) is not None for _ in range(50)))
ok("uretilen anahtarlar tekrarlamiyor",
   len({AL.anahtar_uret() for _ in range(200)}) == 200)

_hata = None
try:
    AL.alan_yolu("../../gizli")
except ValueError as exc:
    _hata = exc
ok("alan_yolu gecersiz anahtarda ValueError atiyor (yol KURULMUYOR)",
   isinstance(_hata, ValueError), str(_hata))

# ===========================================================================
baslik("2) Alan acma")
# ===========================================================================
a1, yeni1 = AL.alan_ac(None)
ok("anahtarsiz cagri yeni alan uretti", yeni1 and a1.kok.is_dir(), a1.anahtar)
ok("alan sunucu kokunun ALTINDA", AL.ALANLAR_DIZIN in a1.kok.parents,
   str(a1.kok))

a1b, yeni1b = AL.alan_ac(a1.anahtar)
ok("ayni anahtar ayni alani veriyor",
   a1b.kok == a1.kok and not yeni1b, str(a1b.kok))

a2, _ = AL.alan_ac(None)
ok("ikinci alan farkli klasor", a2.kok != a1.kok, f"{a1.anahtar} / {a2.anahtar}")

a3, yeni3 = AL.alan_ac("../../kacis")
ok("gecersiz anahtar HATA degil, YENI alan veriyor",
   yeni3 and AL.anahtar_temizle(a3.anahtar) == a3.anahtar, a3.anahtar)

ok("kunye yazildi", a1.kunye_yolu.exists() and a1.kunye().get("anahtar") == a1.anahtar)
# --- tarayici sirri: SUNUCU YENIDEN BASLAYINCA DEGISMEMELI ---------------
# gr.BrowserState sir verilmezse her baslangicta rastgele anahtar uretir;
# o zaman kullanicinin tarayicisindaki alan anahtari cozulemez ve kisi
# kendini BOS bir alanda bulur. Bu, ayri bir SUREC kosarak sinaniyor:
# ayni surecte sabit olmasi hicbir sey kanitlamaz.
import subprocess as _sp  # noqa: E402
_sir_kod = (
    "import sys; sys.path.insert(0, r'%s'); sys.path.insert(0, r'%s'); "
    "import alanlar; print(alanlar.tarayici_siri())"
    % (PROJE / "app", PROJE / "src"))
_sirlar = []
for _ in range(2):
    _r = _sp.run([sys.executable, "-c", _sir_kod], capture_output=True,
                 text=True, env=dict(os.environ, GBM_ROOT=str(SUNUCU_KOK)))
    _sirlar.append(_r.stdout.strip())
ok("tarayici sirri AYRI sureclerde ayni (sunucu yeniden baslayabilir)",
   _sirlar[0] and _sirlar[0] == _sirlar[1], f"{_sirlar[0][:12]}... / {_sirlar[1][:12]}...")
ok("tarayici sirri yeterince uzun", len(_sirlar[0]) >= 16, str(len(_sirlar[0])))
ok("sir dosyasi alanlar klasorunde (gitignore kapsaminda)",
   AL.SIR_DOSYASI.parent == AL.ALANLAR_DIZIN, str(AL.SIR_DOSYASI))

ok("alan_listesi acilan alanlari goruyor",
   {x.anahtar for x in AL.alan_listesi()} >= {a1.anahtar, a2.anahtar, a3.anahtar},
   str(len(AL.alan_listesi())))

# ===========================================================================
baslik("3) alan_baglami: config'i cekiyor VE geri aliyor")
# ===========================================================================
_once = Path(config.PROJECT_ROOT)
with AL.alan_baglami(a1):
    ok("baglam icinde PROJECT_ROOT alanin koku",
       Path(config.PROJECT_ROOT) == a1.kok, str(config.PROJECT_ROOT))
    ok("RESULTS_DIR alanin icinde", a1.kok in config.RESULTS_DIR.parents,
       str(config.RESULTS_DIR))
    ok("INPUT_DIR alanin icinde (ligandlar paylasilmaz)",
       config.INPUT_DIR == a1.kok / "input", str(config.INPUT_DIR))
    ok("ensure_dirs klasorleri actı", config.RESULTS_DIR.is_dir())
    _a1_results = config.RESULTS_DIR
ok("baglam cikisinda PROJECT_ROOT GERI ALINDI",
   Path(config.PROJECT_ROOT) == _once, str(config.PROJECT_ROOT))

with AL.alan_baglami(a2):
    _a2_results = config.RESULTS_DIR
ok("iki alanin RESULTS_DIR'i FARKLI", _a1_results != _a2_results,
   f"{_a1_results.parent.parent.name} != {_a2_results.parent.parent.name}")

# Hata atan bir gövdede de geri alinmali
try:
    with AL.alan_baglami(a2):
        raise RuntimeError("kasitli")
except RuntimeError:
    pass
ok("govde HATA atsa bile PROJECT_ROOT geri alindi",
   Path(config.PROJECT_ROOT) == _once, str(config.PROJECT_ROOT))

# Ic ice baglam (RLock) kilitlenmiyor
with AL.alan_baglami(a1):
    with AL.alan_baglami(a2):
        _ic = Path(config.PROJECT_ROOT)
    _dis = Path(config.PROJECT_ROOT)
ok("ic ice baglam kilitlenmiyor ve sira dogru",
   _ic == a2.kok and _dis == a1.kok, f"{_ic.name} / {_dis.name}")

# ===========================================================================
baslik("4) Alt surec ortami: GBM_ROOT alanin, GBM_BIN paylasilan")
# ===========================================================================
ort = AL.alt_surec_ortami(a1)
ok("GBM_ROOT alanin koku", ort["GBM_ROOT"] == str(a1.kok), ort["GBM_ROOT"])
ok("GBM_BIN sunucunun paylasilan bin'i",
   ort["GBM_BIN"] == str(SUNUCU_KOK / "bin"), ort["GBM_BIN"])
ok("GBM_BIN alanin ICINDE DEGIL (GNINA her alana yeniden inmesin)",
   not str(ort["GBM_BIN"]).startswith(str(a1.kok)))

# --- HATA 18 Aralik 2026 (uctan uca kosumda bulundu, A18 fark 7) --------
# Burada YALNIZCA eski adlar (GBM_*) veriliyordu. Ama config.ortam_oku
# ONCE yeni ada (ONKO_*) bakiyor. Sunucu `ONKO_ROOT=...` ile
# baslatilmissa alt surec o degiskeni MIRAS ALIYOR ve GBM_ROOT'u
# EZIYOR; kullanicinin kosumu kendi alanina degil ORTAK koke yaziyor,
# arayuzden yuklenen molekul dosyasi hic bulunamiyor. Hicbir sey
# cokmedigi icin testler yakalamamisti.
ok("ONKO_ROOT de veriliyor (yeni ad ONCELIKLI)",
   ort.get("ONKO_ROOT") == str(a1.kok), str(ort.get("ONKO_ROOT")))
ok("ONKO_BIN de veriliyor", ort.get("ONKO_BIN") == ort["GBM_BIN"])
ok("ONKO_ONBELLEK de veriliyor",
   ort.get("ONKO_ONBELLEK") == ort["GBM_ONBELLEK"])
ok("yeni ve eski ad AYNI degeri gosteriyor (ikisi ayrismaz)",
   all(ort[f"ONKO_{k}"] == ort[f"GBM_{k}"]
       for k in ("ROOT", "BIN", "ONBELLEK")))
# ASIL DENETIM: ortamda ONKO_ROOT varken bile alanin koku kazanmali.
_sahte_ortam = {"ONKO_ROOT": "/ortak/kok", "GBM_ROOT": "/ortak/kok"}
_sahte_ortam.update(AL.alt_surec_ortami(a1))
ok("ortamdaki ONKO_ROOT alanin koku ile EZILIYOR",
   _sahte_ortam["ONKO_ROOT"] == str(a1.kok), _sahte_ortam["ONKO_ROOT"])
ok("ortamdaki GBM_ROOT da eziliyor",
   _sahte_ortam["GBM_ROOT"] == str(a1.kok))

# config GBM_BIN'e uyuyor mu — ayri bir surecte sinaniyor cunku _BIN_ORTAM
# import aninda okunuyor.
import subprocess  # noqa: E402
_kod = ("import sys; sys.path.insert(0, r'%s'); import config; "
        "print(config.BIN_DIR)" % (PROJE / "src"))
_ort = dict(os.environ, GBM_ROOT=str(a1.kok), GBM_BIN=str(SUNUCU_KOK / "bin"))
_ck = subprocess.run([sys.executable, "-c", _kod], capture_output=True,
                     text=True, env=_ort)
ok("config GBM_BIN'i onurlandiriyor",
   _ck.returncode == 0 and _ck.stdout.strip() == str(SUNUCU_KOK / "bin"),
   (_ck.stdout + _ck.stderr).strip()[:160])

# ===========================================================================
baslik("5) Yonetici deposu: alan basina BIR yonetici")
# ===========================================================================
y1 = IY.yonetici_al(a1.kok, AL.alt_surec_ortami(a1))
y1b = IY.yonetici_al(a1.kok, AL.alt_surec_ortami(a1))
y2 = IY.yonetici_al(a2.kok, AL.alt_surec_ortami(a2))
ok("ayni alan ayni yonetici (sayfa yenilense de kosu kaybolmaz)", y1 is y1b)
ok("farkli alan farkli yonetici", y1 is not y2)
ok("yonetici kendi kokunu biliyor", y1.kok == a1.kok and y2.kok == a2.kok)
ok("modul duzeyinde tek ornege GUVENILMIYOR",
   y1 is not IY.YONETICI and y2 is not IY.YONETICI)

# ===========================================================================
baslik("6) Kuyruk mantigi (sahte yoneticiyle, dakikalar beklemeden)")
# ===========================================================================
class SahteYonetici:
    """Kuyrugun kendi mantigini sinamak icin en kucuk yonetici taklidi."""
    def __init__(self, ad: str) -> None:
        self.ad = ad
        self.basladi = False
        self._bitti = False
        self.basarisiz = False

    def calisiyor(self) -> bool:
        return self.basladi and not self._bitti

    def _gercekten_baslat(self, istek) -> bool:
        if self.basarisiz:
            return False
        self.basladi = True
        return True

    def bitir(self) -> None:
        self._bitti = True


K = IY.Kuyruk(sinir=1)
A, B, C = SahteYonetici("A"), SahteYonetici("B"), SahteYonetici("C")
yA = K.ekle(IY.Istek(yonetici=A))
yB = K.ekle(IY.Istek(yonetici=B))
yC = K.ekle(IY.Istek(yonetici=C))
ok("ilk istek hemen basladi (yer 0)", yA == 0 and A.basladi, f"yer={yA}")
ok("ikinci istek REDDEDILMEDI, siraya girdi", yB == 1 and not B.basladi,
   f"yer={yB}")
ok("ucuncu istek 2. sirada", yC == 2 and not C.basladi, f"yer={yC}")
ok("kuyruk durumu dogru sayiyor",
   K.durum() == {"sinir": 1, "kosan": 1, "bekleyen": 2, "bekleyen_tam": 0},
   str(K.durum()))
ok("sira() bekleyenin yerini veriyor",
   K.sira(B) == 1 and K.sira(C) == 2 and K.sira(A) == 0)

A.bitir()
ok("yer bosalinca siradaki KENDILIGINDEN basladi (bekci ipligi)",
   bekle(lambda: B.basladi, 6.0), f"B.basladi={B.basladi}")
ok("sira kaydi: B artik kuyrukta degil, C 1. sirada",
   K.sira(B) == 0 and K.sira(C) == 1, f"B={K.sira(B)} C={K.sira(C)}")

ok("C hala beklerken baslamadi", not C.basladi)
ok("kuyruktan cikarma calisiyor", K.cikar(C) and K.sira(C) == 0)
ok("iptal edilen istek hic baslamadi", not C.basladi)
B.bitir()

# Baslatilamayan istek kuyrugu TIKAMIYOR
K2 = IY.Kuyruk(sinir=1)
D, E = SahteYonetici("D"), SahteYonetici("E")
D.basarisiz = True
K2.ekle(IY.Istek(yonetici=D))
yE = K2.ekle(IY.Istek(yonetici=E))
ok("baslatilamayan istek dusuruldu, siradaki basladi",
   yE == 0 and E.basladi and not D.basladi, f"yer={yE}")
E.bitir()

ok("es zamanli sinir GBM_ES_ZAMANLI'dan okunuyor",
   IY.ES_ZAMANLI_SINIR == 1, str(IY.ES_ZAMANLI_SINIR))
K3 = IY.Kuyruk(sinir=2)
F, G, H = SahteYonetici("F"), SahteYonetici("G"), SahteYonetici("H")
ok("sinir 2 iken iki kosu birlikte basliyor",
   K3.ekle(IY.Istek(yonetici=F)) == 0 and K3.ekle(IY.Istek(yonetici=G)) == 0
   and F.basladi and G.basladi)
ok("sinir 2 iken ucuncu bekliyor",
   K3.ekle(IY.Istek(yonetici=H)) == 1 and not H.basladi)
F.bitir(); G.bitir(); H.bitir()
ok("sinir en az 1'e cekiliyor (0 ya da negatif kuyrugu kilitlemesin)",
   IY.Kuyruk(sinir=0).sinir == 1 and IY.Kuyruk(sinir=-5).sinir == 1)

# ===========================================================================
baslik("7) GERCEK alt surecler: iki alan birbirinin uzerine yazmiyor")
# ===========================================================================
# Kendi run_all.py taklidimizi yaziyoruz: ne zaman bitecegini biz
# belirleyecegiz ki kuyruk davranisi gercek sureclerle de gorulebilsin.
TAKLIT = SUNUCU_KOK / "_taklit"
TAKLIT.mkdir(parents=True, exist_ok=True)
(TAKLIT / "run_all.py").write_text(
    "import argparse, os, sys, time\n"
    "ap = argparse.ArgumentParser()\n"
    "ap.add_argument('--only', type=int, nargs='*', default=[])\n"
    "ap.add_argument('--hedef', default='egfr')\n"
    "ap.add_argument('--smoke', action='store_true')\n"
    "ap.add_argument('--extra', default='')\n"
    "a = ap.parse_args()\n"
    "print('# ASAMA 1: 01_data_prep.py')\n"
    "print('kok=' + os.environ.get('GBM_ROOT', '?'))\n"
    "print('bin=' + os.environ.get('GBM_BIN', '?'))\n"
    "print('butce=' + os.environ.get('GBM_BUTCE', '?'))\n"
    "sys.stdout.flush()\n"
    "bekle = float(os.environ.get('TAKLIT_BEKLE', '0.3'))\n"
    "time.sleep(bekle)\n"
    "print('    > bitti : tamam  [OK]')\n",
    encoding="utf-8")
IY.SRC_DIR = TAKLIT

b1, _ = AL.alan_ac(None)
b2, _ = AL.alan_ac(None)
yy1 = IY.yonetici_al(b1.kok, AL.alt_surec_ortami(b1))
yy2 = IY.yonetici_al(b2.kok, AL.alt_surec_ortami(b2))

os.environ["TAKLIT_BEKLE"] = "4"
with AL.alan_baglami(b1):
    o1, m1 = yy1.baslat([1])
ok("1. alan kosusu basladi", o1 and "basladi" in m1, m1[:90])

with AL.alan_baglami(b2):
    o2, m2 = yy2.baslat([1])
ok("2. alan REDDEDILMEDI (eski kod 'zaten bir kosu suruyor' diyordu)", o2,
   m2[:90])
ok("2. alan KUYRUGA alindi ve sirasi soylendi",
   "Kuyruga alindi" in m2 and yy2.durum()["kuyrukta"]
   and yy2.durum()["sira"] == 1, f"sira={yy2.durum()['sira']}")
ok("kuyruktaki alan icin 'calisiyor' DEGIL (durum uydurulmuyor)",
   not yy2.durum()["calisiyor"])

ok("1. kosu bitti", bekle(lambda: not yy1.calisiyor() and yy1.durum()["rc"] == 0,
                          40.0), str(yy1.durum()["rc"]))
ok("2. kosu KENDILIGINDEN basladi (kullanici tekrar tusa basmadi)",
   bekle(lambda: yy2.durum()["baslatildi_mi"], 15.0),
   f"kuyrukta={yy2.durum()['kuyrukta']}")
ok("2. kosu bitti", bekle(lambda: not yy2.calisiyor() and yy2.durum()["rc"] == 0,
                          40.0), str(yy2.durum()["rc"]))

g1 = sorted((b1.kok / "egfr" / "logs" / "arayuz").glob("kosu_*.log"))
g2 = sorted((b2.kok / "egfr" / "logs" / "arayuz").glob("kosu_*.log"))
ok("1. alanin gunlugu KENDI klasorunde", len(g1) == 1, str(len(g1)))
ok("2. alanin gunlugu KENDI klasorunde", len(g2) == 1, str(len(g2)))
ok("sunucu kokune kosu gunlugu YAZILMADI",
   not (SUNUCU_KOK / "egfr" / "logs" / "arayuz").exists()
   or not any((SUNUCU_KOK / "egfr" / "logs" / "arayuz").glob("kosu_*.log")))

t1 = g1[0].read_text(encoding="utf-8") if g1 else ""
t2 = g2[0].read_text(encoding="utf-8") if g2 else ""
ok("1. alanin alt sureci KENDI GBM_ROOT'unu aldi",
   f"kok={b1.kok}" in t1, t1.splitlines()[1] if len(t1.splitlines()) > 1 else "")
ok("2. alanin alt sureci KENDI GBM_ROOT'unu aldi", f"kok={b2.kok}" in t2)
ok("iki alt surec AYNI paylasilan bin'i aldi",
   f"bin={SUNUCU_KOK / 'bin'}" in t1 and f"bin={SUNUCU_KOK / 'bin'}" in t2)

# Kuyruktaki istegi IPTAL etmek
os.environ["TAKLIT_BEKLE"] = "5"
b3, _ = AL.alan_ac(None)
yy3 = IY.yonetici_al(b3.kok, AL.alt_surec_ortami(b3))
with AL.alan_baglami(b1):
    yy1.baslat([1])
with AL.alan_baglami(b3):
    yy3.baslat([1])
ok("3. alan kuyrukta", yy3.durum()["kuyrukta"], str(yy3.durum()["sira"]))
iptal, imesaj = yy3.durdur()
ok("kuyruktaki istek iptal edilebiliyor", iptal and "iptal" in imesaj.lower(),
   imesaj[:80])
ok("iptalden sonra kuyrukta degil", not yy3.durum()["kuyrukta"])
time.sleep(1.0)
# DIKKAT: baslat() gunluk KLASORUNU istek kuyruga girerken aciyor; o yuzden
# klasorun varligi "kosu basladi" demek DEGIL. Olcut gunluk DOSYASI: onu
# yalnizca okuyucu iplik, yani gercekten baslayan bir surec olusturur.
_g3 = sorted((b3.kok / "egfr" / "logs" / "arayuz").glob("kosu_*.log"))
ok("iptal edilen alan icin HIC surec baslamadi",
   not yy3.durum()["baslatildi_mi"] and yy3.durum()["rc"] is None
   and not _g3,
   f"baslatildi={yy3.durum()['baslatildi_mi']} gunluk={len(_g3)}")
yy1.durdur()

# ===========================================================================
baslik("8) Kaynak duzeyinde: eski tek-kullanici kaliplari geri gelmesin")
# ===========================================================================
_isy = (PROJE / "app" / "is_yoneticisi.py").read_text(encoding="utf-8")
ok("'ayni anda tek kosu yapilir' reddi kaldirildi",
   "ayni anda tek kosu yapilir" not in _isy)
ok("baslat() kuyruga koyuyor", "KUYRUK.ekle(istek)" in _isy)
ok("_gercekten_baslat global config'ten komut OKUMUYOR",
   "istek.komut" in _isy and "istek.ortam" in _isy)
ok("kilit sirasi yazili olarak uyariliyor",
   "Kuyruk -> IsYoneticisi" in _isy)
_al = (PROJE / "app" / "alanlar.py").read_text(encoding="utf-8")
ok("alan_baglami kilit kullaniyor", "_KILIT" in _al and "finally" in _al)
_cfg = (PROJE / "src" / "config.py").read_text(encoding="utf-8")
ok("config.kok_sec var ve kilit uyarisini tasiyor",
   "def kok_sec(" in _cfg and "alan_baglami" in _cfg
   and "ZORUNDADIR" in _cfg)

# ===========================================================================
baslik("9) Hedef protein ALAN BASINA (eskiden sunucu capinda tekti)")
# ===========================================================================
h1, _ = AL.alan_ac(None)
h2, _ = AL.alan_ac(None)
ok("yeni alan sunucunun varsayilan hedefiyle basliyor",
   h1.hedef_istek() == AL.VARSAYILAN_HEDEF_ISTEK, h1.hedef_istek())

h1.hedef_ayarla("vegfr2")
ok("hedef kunyeye yazildi (sunucu yeniden baslasa da kalir)",
   h1.hedef_istek() == "vegfr2", h1.hedef_istek())

with AL.alan_baglami(h1):
    _h1_anahtar = config.HEDEF.anahtar
    _h1_results = config.RESULTS_DIR
with AL.alan_baglami(h2):
    _h2_anahtar = config.HEDEF.anahtar
    _h2_results = config.RESULTS_DIR
ok("1. alan kendi hedefini goruyor", _h1_anahtar == "vegfr2", _h1_anahtar)
ok("2. alan HALA varsayilan hedefte (A'nin secimi B'yi etkilemedi)",
   _h2_anahtar == config.HEDEF.anahtar or _h2_anahtar != "vegfr2",
   _h2_anahtar)
ok("iki alanin sonuc klasoru hem alana hem hedefe gore ayri",
   _h1_results != _h2_results and "vegfr2" in str(_h1_results),
   f"{_h1_results} | {_h2_results}")
ok("baglam cikisinda sunucunun hedefi geri alindi",
   config.HEDEF.kaynak_istek() == AL.VARSAYILAN_HEDEF_ISTEK,
   config.HEDEF.kaynak_istek())

# Kunyedeki hedef bozuksa alan KALICI olarak kullanilamaz hale gelmemeli
h3, _ = AL.alan_ac(None)
h3.hedef_ayarla("/olmayan/bir/hedef.json")
_patladi = False
try:
    with AL.alan_baglami(h3):
        _h3_anahtar = config.HEDEF.anahtar
except Exception as exc:  # noqa: BLE001
    _patladi = True
    _h3_anahtar = f"HATA: {exc}"
ok("cozulemeyen hedef alani kilitlemiyor (varsayilana donuyor)",
   not _patladi and _h3_anahtar == config.HEDEF.anahtar, str(_h3_anahtar))
ok("bozuk hedef kunyede DUZELTILDI (uyari tekrarlamasin)",
   h3.hedef_istek() == AL.VARSAYILAN_HEDEF_ISTEK, h3.hedef_istek())

# ===========================================================================
baslik("10) YAPISAL: her arayuz olayinin ilk girdisi alan_durum mu?")
# ===========================================================================
# Bu bolum gradio'yu IMPORT ETMEZ; arayuz.py'yi AST olarak okur. Neden yapisal:
# tek bir olayda alan_durum'u yazmayi unutmak, o olayin EN SON istek yapan
# kullanicinin klasorune bakmasina yol acar. Ekranda hicbir sey bozuk
# gorunmez -- sadece veri baskasinin olur. Bunu ancak boyle bir denetim
# yakalayabilir; gozle okumak yakalamadi (bkz. DEVAM.md defect 8).
import ast  # noqa: E402

_kaynak = (PROJE / "app" / "arayuz.py").read_text(encoding="utf-8")
_agac = ast.parse(_kaynak)

ALANLI_ADLAR = set()
ALANLI_ARITE = {}          # ic fonksiyonun KENDI parametre sayisi
for _d in ast.walk(_agac):
    if isinstance(_d, ast.FunctionDef):
        for _dek in _d.decorator_list:
            _ad = (_dek.func.id if isinstance(_dek, ast.Call)
                   and isinstance(_dek.func, ast.Name)
                   else _dek.id if isinstance(_dek, ast.Name) else None)
            if _ad == "alanli":
                ALANLI_ADLAR.add(_d.name)
                # (sabit parametre sayisi, *args var mi). *args'li bir
                # handler (ornek: tus_tam, bilimsel ayarlari *bilim ile
                # alir) girdi sayisi-1'e EŞİT olmak zorunda degil, ama
                # FAZLA da olamaz: eksik parametre hala TypeError'dur.
                ALANLI_ARITE[_d.name] = (len(_d.args.args),
                                         _d.args.vararg is not None)
ok("@alanli sarilmis handler bulundu", len(ALANLI_ADLAR) >= 12,
   f"{len(ALANLI_ADLAR)} adet")

OLAY_ADLARI = {"click", "change", "tick", "load", "then", "submit", "select"}
_kur = next((n for n in ast.walk(_agac)
             if isinstance(n, ast.FunctionDef) and n.name == "arayuz_kur"), None)
ok("arayuz_kur() bulundu", _kur is not None)


def _girdi_sayisi(dugum):
    """inputs argumaninin kac bilesen tasidigi."""
    if dugum is None or (isinstance(dugum, ast.Constant) and dugum.value is None):
        return 0
    if isinstance(dugum, (ast.List, ast.Tuple)):
        return len(dugum.elts)
    return 1


def _ilk_girdi_adi(dugum):
    """inputs argumaninin ILK bileseninin adi (yoksa None)."""
    if dugum is None or (isinstance(dugum, ast.Constant) and dugum.value is None):
        return None
    if isinstance(dugum, ast.Name):
        return dugum.id
    if isinstance(dugum, (ast.List, ast.Tuple)) and dugum.elts:
        e = dugum.elts[0]
        return e.id if isinstance(e, ast.Name) else "<?>"
    return "<?>"


_olaylar = []
for _n in ast.walk(_kur):
    if not (isinstance(_n, ast.Call) and isinstance(_n.func, ast.Attribute)):
        continue
    if _n.func.attr not in OLAY_ADLARI:
        continue
    if not _n.args:
        continue
    _h = _n.args[0]
    _inp = _n.args[1] if len(_n.args) > 1 else None
    for _kw in _n.keywords:
        if _kw.arg == "inputs":
            _inp = _kw.value
    _hadi = (_h.id if isinstance(_h, ast.Name)
             else "<lambda>" if isinstance(_h, ast.Lambda)
             else "<?>")
    _olaylar.append((_n.func.attr, _hadi, _ilk_girdi_adi(_inp), _n.lineno,
                     _girdi_sayisi(_inp)))

ok("arayuzde olay baglantisi bulundu", len(_olaylar) >= 20, f"{len(_olaylar)} olay")

# IKI bilinen istisna, ADIYLA. alan_degistir kullanicinin YAPISTIRDIGI
# anahtari almak zorunda (alan_durum'u alsa hep ayni alanda kalirdi);
# alan_sifirla ise bilerek girdi almaz, cunku anahtarsiz cagri YENI alan
# acar. Liste KAPALI: asagidaki son denetim, listeye ucuncu bir ad
# eklendiginde kirilir -- yani kural sessizce gevsetilemez.
ISTISNA = {"alan_degistir", "alan_sifirla"}
_girdi_eksik = [(a, h, g, ln) for (a, h, g, ln, ns) in _olaylar
                if g != "alan_durum" and h not in ISTISNA]
ok("HER olayin ilk girdisi alan_durum (iki adli istisna disinda)",
   not _girdi_eksik,
   "; ".join(f"satir {ln}: {h}.{a} ilk girdi={g}" for a, h, g, ln in _girdi_eksik)
   or f"{len(_olaylar)} olaydan {len(_olaylar) - 2} tanesi")

_sarilmamis = [(h, ln) for (a, h, g, ln, ns) in _olaylar
               if h not in ("<lambda>", "<?>") and h not in ALANLI_ADLAR]
ok("HER handler @alanli ile sarili (istisnalar DAHIL)", not _sarilmamis,
   "; ".join(f"satir {ln}: {h}" for h, ln in _sarilmamis)
   or f"{len(ALANLI_ADLAR)} sarili handler")
ok("istisna listesi kapali: tam olarak iki ad",
   ISTISNA == {"alan_degistir", "alan_sifirla"} and len(ISTISNA) == 2)
ok("istisnalarin ikisi de @alanli (baglamdan kacmiyorlar)",
   ISTISNA <= ALANLI_ADLAR, str(sorted(ISTISNA - ALANLI_ADLAR)))

# ARITE DENETIMI. Sarmalayici ILK girdiyi alan anahtari olarak TUKETIR, geri
# kalani ic fonksiyona gecer. Ic fonksiyonun parametre sayisi girdi sayisi-1
# degilse Gradio calisma aninda TypeError atar -- ve bu ancak o butona
# basildiginda ortaya cikar. Nitekim alan_degistir'de tam olarak bu oldu.
_arite_hata = []
for (a, h, g, ln, ns) in _olaylar:
    if h not in ALANLI_ARITE:
        continue
    beklenen = 0 if h in ISTISNA else max(0, ns - 1)
    sabit, yildizli = ALANLI_ARITE[h]
    # *args varsa fazla girdi oraya akar; EKSIK girdi yine hatadir.
    uyuyor = (sabit <= beklenen) if yildizli else (sabit == beklenen)
    if not uyuyor:
        _arite_hata.append(f"satir {ln}: {h} {sabit} sabit parametre "
                           f"aliyor{' + *args' if yildizli else ''} ama "
                           f"{ns} girdiye bagli (beklenen {beklenen})")
ok("her handler'in parametre sayisi girdi sayisiyla uyuyor",
   not _arite_hata, "; ".join(_arite_hata) or f"{len(ALANLI_ARITE)} handler")
ok("istisna handlerlari parametresiz (ham anahtari contextvar'dan okur)",
   all(ALANLI_ARITE.get(h) == (0, False) for h in ISTISNA),
   str({h: ALANLI_ARITE.get(h) for h in ISTISNA}))
ok("ham anahtar contextvar'i var", "_HAM_ANAHTAR" in _kaynak)

# sonuclar.py fonksiyonlari DOGRUDAN handler olarak baglanamaz: alan
# baglamina girmezler ve son kullanicinin klasorunu okurlar.
_dogrudan = [(h, ln) for (a, h, g, ln, ns) in _olaylar if h.startswith("SON.")]
ok("SON.* fonksiyonlari dogrudan handler DEGIL", not _dogrudan, str(_dogrudan))
ok("kaynakta 'SON.top10_metni, None' kalibi kalmadi",
   "SON.top10_metni, None" not in _kaynak and "SON.model_karti, None" not in _kaynak)
ok("kaynakta 'SON.goruntuleyici_html, poz_sec' kalibi kalmadi",
   "SON.goruntuleyici_html, poz_sec" not in _kaynak)
ok("modul duzeyinde YONETICI sabiti arayuzde KULLANILMIYOR",
   "YONETICI = IY.YONETICI" not in _kaynak and "YONETICI." not in _kaynak)
ok("alan anahtari tarayicida saklaniyor (BrowserState)",
   "gr.BrowserState(" in _kaynak and "gbm_alan_anahtari" in _kaynak)
ok("BrowserState'e SABIT sir veriliyor (yoksa restart alanlari gorunmez yapar)",
   "secret=AL.tarayici_siri()" in _kaynak)
ok("indirme izni alanlar klasorunu kapsiyor",
   "AL.ALANLAR_DIZIN" in _kaynak)
ok("alanli() functools sarmalayicisi KULLANMIYOR (gradio imzayi oradan okur)",
   "@functools" not in _kaynak and "import functools" not in _kaynak)


# ===========================================================================
baslik("11) Yerlestirme butcesi — kalabalikta kosuyu kisaltmak")
# ===========================================================================
# NEDEN BUTCE: siraya dizip bekletmek tek secenek degil. Ama kisilacak sey
# "bilesik sayisi" DEGIL, YERLESTIRME sayisi. Olculen iliski sezgisel degil:
# kucuk girdi KONTROL kipine dustugu icin bilesik basina DAHA PAHALI.
_a3 = ast.parse((PROJE / "src" / "03_dl_screening.py").read_text(encoding="utf-8"))
_fn = next(n for n in _a3.body
           if isinstance(n, ast.FunctionDef) and n.name == "aday_sayisi_belirle")
_ns = {"np": __import__("numpy"), "Any": object, "Tuple": tuple}
exec(compile(ast.Module([_fn], []), "<secim>", "exec"), _ns)
sec = _ns["aday_sayisi_belirle"]

_H = config.HEPSINI_YERLESTIR_SINIRI
_N0, _N1 = config.TOP_N_MIN, config.TOP_N_MAX
_F = config.TOP_FRACTION


def _secim(havuz, butce=0):
    h, nmin, nmax = config.butce_sinirlari(butce)
    return sec(havuz, havuz, hepsi_siniri=h, top_fraction=_F,
               n_min=nmin, n_max=nmax)


# --- once BELGELENEN sasirtici gercegi cakiyoruz -------------------------
_n200, _k200 = _secim(105)          # girdi 200 -> havuz ~105
_n50, _k50 = _secim(26)             # girdi  50 -> havuz  ~26
_n5, _k5 = _secim(5)                # girdi   5 -> havuz    5
ok("200 bilesik TARAMA kipine dusuyor", _k200 == "tarama", f"{_n200} aday")
ok("50 bilesik KONTROL kipine dusuyor", _k50 == "kontrol", f"{_n50} aday")
ok("4 kullanici x 50 bilesik, 1 kullanici x 200 bilesikten PAHALI",
   4 * _n50 > _n200, f"{4 * _n50} yerlestirme > {_n200}")
ok("8 kullanici x 5 bilesik de 1 x 200'den pahali",
   8 * _n5 > _n200, f"{8 * _n5} > {_n200}")

# --- kullanici_butcesi ---------------------------------------------------
_eski_butce = config.YERLESTIRME_BUTCESI
config.YERLESTIRME_BUTCESI = 50
_paylar = [config.kullanici_butcesi(n) for n in range(1, 21)]
ok("tek kullanicida butce bugunku tavanla AYNI (davranis degismiyor)",
   config.kullanici_butcesi(1) == _H, f"{config.kullanici_butcesi(1)} == {_H}")
ok("kullanici arttikca pay azaliyor (hic artmiyor)",
   all(a >= b for a, b in zip(_paylar, _paylar[1:])), str(_paylar[:8]))
ok("taban asilmiyor: kimseye tabandan az verilmiyor",
   min(_paylar) >= config.KULLANICI_BASINA_EN_AZ_YERLESTIRME, str(min(_paylar)))
ok("tavan asilmiyor: kimseye bugunku tavandan fazla verilmiyor",
   max(_paylar) <= _H, str(max(_paylar)))
ok("4 kullanici -> 12, 8 kullanici -> 6",
   config.kullanici_butcesi(4) == 12 and config.kullanici_butcesi(8) == 6,
   f"{config.kullanici_butcesi(4)} / {config.kullanici_butcesi(8)}")
ok("gecersiz kullanici sayisi coktermiyor",
   config.kullanici_butcesi(0) == _H and config.kullanici_butcesi(-3) == _H)

config.YERLESTIRME_BUTCESI = 0
ok("butce 0 iken KAPALI (0 doner, kimse kisilmaz)",
   config.kullanici_butcesi(8) == 0, str(config.kullanici_butcesi(8)))
ok("butce kapaliyken sinirlar bugunku degerler",
   config.butce_sinirlari(0) == (_H, _N0, _N1), str(config.butce_sinirlari(0)))
config.YERLESTIRME_BUTCESI = _eski_butce

# --- butce_sinirlari: numpy clip tuzagi ----------------------------------
# TOP_N_MIN 20 iken butce 12 olsa, clip(.., 20, 12) TERS sinirlarla
# cagrilir ve numpy ALT siniri uygular -> butce sessizce asilirdi.
_ters = [b for b in range(1, 60) if config.butce_sinirlari(b)[1]
         > config.butce_sinirlari(b)[2]]
ok("hicbir butcede n_min > n_max olmuyor (sessiz asma yok)", not _ters,
   str(_ters))

# --- ASIL DENETIM: secilen aday butceyi ASMIYOR --------------------------
_asan = []
for _butce in (5, 6, 10, 12, 16, 25, 50):
    for _havuz in (1, 3, 5, 12, 20, 26, 50, 105, 200):
        _n, _k = _secim(_havuz, _butce)
        if _n > _butce:
            _asan.append(f"butce={_butce} havuz={_havuz} -> {_n} ({_k})")
ok("secilen aday sayisi HICBIR durumda butceyi asmiyor", not _asan,
   "; ".join(_asan[:4]) or "63 bilesim denendi")

_az = [(b, h) for b in (5, 12, 25) for h in (1, 2, 3)
       if _secim(h, b)[0] != h]
ok("butce liganddan coksa hepsi yine yerlestiriliyor", not _az, str(_az))

_kesildi = _secim(26, 12)
ok("kalabalikta 26 liganddan 12'si yerlestiriliyor",
   _kesildi[0] == 12, f"{_kesildi[0]} ({_kesildi[1]})")
ok("ayni havuz butcesiz 26'sini da yerlestiriyor",
   _secim(26, 0)[0] == 26, str(_secim(26, 0)[0]))

# --- alt surece gercekten geciyor mu -------------------------------------
_eski_butce = config.YERLESTIRME_BUTCESI
config.YERLESTIRME_BUTCESI = 50
bb, _ = AL.alan_ac(None)
ybb = IY.yonetici_al(bb.kok, AL.alt_surec_ortami(bb))
with AL.alan_baglami(bb):
    ybb.baslat([1])
_ort = {}
for _i in range(60):
    if ybb._komut:
        break
    time.sleep(0.1)
_d = ybb.durum()
ok("durum() butceyi ve etkin kullanici sayisini bildiriyor",
   _d["butce"] > 0 and _d["aktif_kullanici"] >= 1,
   f"butce={_d['butce']} aktif={_d['aktif_kullanici']}")
ok("butce etkin kullanici sayisiyla tutarli",
   _d["butce"] == config.kullanici_butcesi(_d["aktif_kullanici"]),
   f"{_d['butce']} vs {config.kullanici_butcesi(_d['aktif_kullanici'])}")
ok("1. kosu bitti (butce testi)",
   bekle(lambda: not ybb.calisiyor(), 40.0), str(ybb.durum()["rc"]))
_gbb = sorted((bb.kok / "egfr" / "logs" / "arayuz").glob("kosu_*.log"))
_tbb = _gbb[0].read_text(encoding="utf-8") if _gbb else ""
ok("alt surec GBM_BUTCE'yi ALDI", f"butce={_d['butce']}" in _tbb,
   [l for l in _tbb.splitlines() if l.startswith("butce=")][:1])
config.YERLESTIRME_BUTCESI = _eski_butce

# --- kaynak duzeyinde ----------------------------------------------------
_k3 = (PROJE / "src" / "03_dl_screening.py").read_text(encoding="utf-8")
ok("asama 3 butce sinirlarini kullaniyor", "config.butce_sinirlari(" in _k3)
ok("asama 3 butce OLMASAYDI ne olurdu diye OLCUYOR (uydurmuyor)",
   "n_butcesiz" in _k3 and _k3.count("aday_sayisi_belirle(") >= 3)
ok("butce kisinti yaptiginda kullaniciya SAYIYLA soyleniyor",
   "SUNUCU YOGUN" in _k3 and "yerlestirilmiyor" in _k3)
ok("molekullerin silinmedigi acikca yaziliyor", "SILINMEDI" in _k3)
ok("ozet JSON butceyi kaydediyor",
   '"sunucu_butcesi"' in _k3 and '"butce_yuzunden_yerlestirilmeyen"' in _k3)
_ki = (PROJE / "app" / "is_yoneticisi.py").read_text(encoding="utf-8")
ok("butce kendi kilidimizi almadan ONCE hesaplaniyor (kilit sirasi)",
   _ki.index("aktif = etkin_kullanici_sayisi(self)")
   < _ki.index("        with self._kilit:\n            if self.calisiyor():"))
ok("GBM_BUTCE alt surec ortamina yaziliyor", "GBM_BUTCE=str(butce)" in _ki)


# ===========================================================================
baslik("12) TAM kip — butce yerine beklemeyi secmek")
# ===========================================================================
# Operatorun --butce 0'i TUM sunucuyu kuyruk kipine alir. Bu secenek
# ARASTIRMACININ kendi kosusu icin: "ligandlarim az, hepsinin
# yerlestirilmesini isterim, beklerim". Bedeli BASKASINA yikilmamali.

# --- kuyruk mantigi (taklit yonetici: hizli ve belirlenimci) -------------
KT = IY.Kuyruk(sinir=1)
T1 = SahteYonetici("T1")
ok("tam kipli istek BOS sunucuda hemen basliyor",
   KT.ekle(IY.Istek(yonetici=T1, tam=True)) == 0 and T1.basladi)
T1.bitir()

# Tam kipli istek, ARKADAN gelen normal istege yol veriyor.
KT2 = IY.Kuyruk(sinir=1)
M0 = SahteYonetici("M0")          # sunucuyu mesgul eden kosu
TT = SahteYonetici("TT")          # tam kipli, once kuyruga giren
NN = SahteYonetici("NN")          # normal, SONRA kuyruga giren
KT2.ekle(IY.Istek(yonetici=M0))
KT2.ekle(IY.Istek(yonetici=TT, tam=True))
KT2.ekle(IY.Istek(yonetici=NN))
ok("tam kipli istek kuyrukta bekliyor", not TT.basladi and not NN.basladi)
ok("kuyruk kac tam kipli bekledigini bildiriyor",
   KT2.durum()["bekleyen_tam"] == 1, str(KT2.durum()))
M0.bitir()
ok("yer bosalinca ONCE normal istek basladi (tam kip yol verdi)",
   bekle(lambda: NN.basladi, 6.0) and not TT.basladi,
   f"NN={NN.basladi} TT={TT.basladi}")
NN.bitir()
ok("normal istekler bitince tam kipli istek basladi",
   bekle(lambda: TT.basladi, 6.0), f"TT={TT.basladi}")
TT.bitir()

# IKI tam kipli istek birbirini KILITLEMIYOR. Bu, "normal bekleyen yok"
# kosulunu len(bekleyen)==1 diye yazmanin dogrudan sonucuydu: ikisi de
# "kuyrukta baska biri var" deyip sonsuza beklerdi.
KT3 = IY.Kuyruk(sinir=1)
P1, P2 = SahteYonetici("P1"), SahteYonetici("P2")
ok("ilk tam kipli bos sunucuda basladi",
   KT3.ekle(IY.Istek(yonetici=P1, tam=True)) == 0 and P1.basladi)
KT3.ekle(IY.Istek(yonetici=P2, tam=True))
ok("ikinci tam kipli bekliyor", not P2.basladi)
P1.bitir()
ok("iki tam kipli istek birbirini KILITLEMIYOR (FIFO kosuyorlar)",
   bekle(lambda: P2.basladi, 6.0), f"P2={P2.basladi}")
P2.bitir()

# Tam kipli istek, KOSAN bir isin yanina sokulmuyor (sinir 2 olsa bile):
# butceden feragat ettigi icin sunucunun tamamini istiyor.
KT4 = IY.Kuyruk(sinir=2)
R0, RT = SahteYonetici("R0"), SahteYonetici("RT")
KT4.ekle(IY.Istek(yonetici=R0))
ok("sinir 2 iken bile tam kipli istek kosan isin yanina girmiyor",
   KT4.ekle(IY.Istek(yonetici=RT, tam=True)) == 1 and not RT.basladi)
R0.bitir()
ok("kosu bitince tam kipli istek basladi", bekle(lambda: RT.basladi, 6.0))
RT.bitir()

# --- butce gercekten kaldiriliyor mu (GERCEK alt surec) -----------------
_eski_butce = config.YERLESTIRME_BUTCESI
config.YERLESTIRME_BUTCESI = 50
tk, _ = AL.alan_ac(None)
ytk = IY.yonetici_al(tk.kok, AL.alt_surec_ortami(tk))
with AL.alan_baglami(tk):
    _oldu, _mesaj = ytk.baslat([1], tam=True)
ok("tam kipli kosu kabul edildi", _oldu, _mesaj[:60])
ok("mesaj tam kipi ve BEDELINI soyluyor",
   "Tam kip" in _mesaj and "senden ONCE kosar" in _mesaj, _mesaj[-90:])
_dt = ytk.durum()
ok("durum() tam kipi bildiriyor ve butce 0",
   _dt["tam"] is True and _dt["butce"] == 0,
   f"tam={_dt['tam']} butce={_dt['butce']}")
ok("tam kipli kosu bitti", bekle(lambda: not ytk.calisiyor(), 40.0),
   str(ytk.durum()["rc"]))
_gtk = sorted((tk.kok / "egfr" / "logs" / "arayuz").glob("kosu_*.log"))
_ttk = _gtk[0].read_text(encoding="utf-8") if _gtk else ""
ok("alt surece GBM_BUTCE=0 (sinirsiz) gecti", "butce=0" in _ttk,
   [l for l in _ttk.splitlines() if l.startswith("butce=")][:1])
ok("butce 0 iken asama 3 sinirlari bugunku degerler",
   config.butce_sinirlari(0) == (config.HEPSINI_YERLESTIR_SINIRI,
                                 config.TOP_N_MIN, config.TOP_N_MAX))
config.YERLESTIRME_BUTCESI = _eski_butce

# --- arayuz: kip degerinin yorumu ---------------------------------------
# arayuz.py BURADA ICE AKTARILMIYOR (gradio'yu yuklemek gerekirdi);
# bolum 10'daki gibi AST'den yalnizca ilgili parcalar cikariliyor.
_aar = ast.parse((PROJE / "app" / "arayuz.py").read_text(encoding="utf-8"))
_par = [n for n in _aar.body
        if (isinstance(n, ast.FunctionDef) and n.name == "tam_mi")
        or (isinstance(n, ast.Assign)
            and getattr(n.targets[0], "id", "") == "KIP_SECENEK")]
_nsa = {}
exec(compile(ast.Module(_par, []), "<kip>", "exec"), _nsa)
tam_mi, KIP_SECENEK = _nsa["tam_mi"], _nsa["KIP_SECENEK"]

ok("tam_mi: yalnizca 'tam' tam kip",
   tam_mi("tam") and tam_mi(" TAM ") and not tam_mi("hizli"))
ok("tam_mi: TANIMADIGI deger hizli sayiliyor (kaza ile sunucu kilitlenmesin)",
   not tam_mi(None) and not tam_mi("") and not tam_mi("Tam — hepsi")
   and not tam_mi(True), "bilinmeyen -> hizli")
ok("radyo secenekleri (etiket, deger) ciftleri ve varsayilan hizli",
   [d for _e, d in KIP_SECENEK] == ["hizli", "tam"], str(KIP_SECENEK))

# --- kaynak duzeyinde ----------------------------------------------------
ok("tam kip kuyrukta en arkaya dusuyor (belgelenmis)",
   "_secilebilir_kilitli" in _ki and "SONSUZA kilitlerdi" in _ki)
ok("tam kipte butce 0 veriliyor", "butce = 0 if tam else" in _ki)
import re  # noqa: E402

_kar = (PROJE / "app" / "arayuz.py").read_text(encoding="utf-8")
ok("dort baslatma tusu da kipi aliyor",
   _kar.count("kip=kip") == 4, str(_kar.count("kip=kip")))
# Metin sayma DEGIL, AST: girdi listesi artik [alan_durum, kip_sec,
# *bilimsel_bilesenler] oldugu icin "kip_sec]" satir sonu araması yanlis
# sonuc verirdi -- nitekim verdi. Olaylar agactan okunuyor.
_bilim_bekle = {"b_esik", "b_kural", "b_egit", "b_topn", "b_konf", "b_sure"}


def _girdi_adlari(dugum) -> set:
    """inputs listesindeki bilesen adlari (*yildizli olanlar dahil)."""
    if dugum is None:
        return set()
    ogeler = (dugum.elts if isinstance(dugum, (ast.List, ast.Tuple))
              else [dugum])
    adlar = set()
    for o in ogeler:
        if isinstance(o, ast.Starred):
            o = o.value
        if isinstance(o, ast.Name):
            adlar.add(o.id)
    return adlar


BASLATMA_TUSLARI = {"tus_tam", "tus_duman", "tus_devam", "tus_secili"}
_baslatma_olaylari = {}
for _n in ast.walk(ast.parse(_kar)):
    if not (isinstance(_n, ast.Call) and isinstance(_n.func, ast.Attribute)
            and _n.func.attr == "click"):
        continue
    _h = _n.args[0] if _n.args else None
    if not (isinstance(_h, ast.Name) and _h.id in BASLATMA_TUSLARI):
        continue
    _inp = _n.args[1] if len(_n.args) > 1 else None
    for _kw in _n.keywords:
        if _kw.arg == "inputs":
            _inp = _kw.value
    _baslatma_olaylari[_h.id] = _girdi_adlari(_inp)

ok("dort baslatma olayi da bulundu", set(_baslatma_olaylari) == BASLATMA_TUSLARI,
   str(sorted(_baslatma_olaylari)))
_kipsiz = sorted(h for h, g in _baslatma_olaylari.items() if "kip_sec" not in g)
ok("kip radyosu dort baslatma olayina da bagli", not _kipsiz, str(_kipsiz))
# A18 fark 8: bilimsel ayarlar da DORDUNE birden bagli olmali. Biri
# atlanirsa o tusa basan kullanicinin ayari sessizce yok sayilir.
_bilimsiz = sorted(h for h, g in _baslatma_olaylari.items()
                   if not ("bilimsel_bilesenler" in g or _bilim_bekle <= g))
ok("bilimsel ayarlar dort baslatma olayina da bagli", not _bilimsiz,
   str(_bilimsiz))
ok("bilimsel bilesen listesi tam alti ayar tasiyor",
   _bilim_bekle == set(re.findall(r"\bb_(?:esik|kural|egit|topn|konf|sure)\b",
                                  _kar)) and
   _kar.count("bilimsel_bilesenler = [") == 1,
   str(sorted(_bilim_bekle)))
ok("tam kipte sira numarasi gosterilmiyor (yaniltici olurdu)",
   "sira numarasi YANILTICI" in _kar)


# ===========================================================================
# AYNI KISI, BASKA CIHAZ (20 Aralik 2026 — Arat bildirdi)
#
# "Ayni drive hesabini kullanan farkli cihazlardan giris yaparken ayni
# oturuma baglanmiyor." Sebep: anahtar TARAYICIDA duruyor; ikinci cihazda
# o anahtar yok, dolayisiyla bos bir YENI alan aciliyordu. Sonuclar
# Drive'da, yani ayni diskteydi -- ama kullanici onlara ulasamiyordu.
# ===========================================================================
print("\n--- ayni kisi, baska cihaz ---")
_eski_tek = os.environ.pop("ONKO_TEK_ALAN", None)
os.environ.pop("GBM_TEK_ALAN", None)

ok("gecici kipte tek alan kipi KAPALI (sunucu paylasimli olabilir)",
   not AL.tek_alan_kipi())
ok("Drive yolu taniniyor",
   AL.drive_kokunde_mi("/content/drive/MyDrive/OnkoSilico"))
ok("Drive yolu Windows ters bolu ile de taniniyor",
   AL.drive_kokunde_mi("C:\\content\\drive\\MyDrive\\OnkoSilico"))
ok("siradan yol Drive sayilmiyor", not AL.drive_kokunde_mi("/content/OnkoSilico"))

# Gecici kipte iki ayri cihaz AYRI alan almali: A18'in butun sebebi bu.
_a, _ = AL.alan_ac(None)
_b, _ = AL.alan_ac(None)
ok("gecici kipte iki cihaz AYRI alan aliyor", _a.anahtar != _b.anahtar)

# Elle acma: ortam degiskeni koke bakmadan kipi acar.
os.environ["ONKO_TEK_ALAN"] = "1"
ok("ONKO_TEK_ALAN=1 kipi aciyor", AL.tek_alan_kipi())
_c, _ = AL.alan_ac(None)
_d, _ = AL.alan_ac(None)
ok("tek alan kipinde iki cihaz AYNI alana dusuyor",
   _c.anahtar == _d.anahtar, f"{_c.anahtar} / {_d.anahtar}")
ok("dusulen alan EN SON kullanilan alan", _c.anahtar == AL.ortak_alan())

# Anahtar yapistirmak her kipte ONCELIKLI: kullanici bilerek sectiyse
# "tek alan" kipi onu ezmemeli.
_e, _ = AL.alan_ac(_a.anahtar)
ok("tek alan kipinde bile yapistirilan anahtar kazaniyor",
   _e.anahtar == _a.anahtar)

# GUVENLIK: kip, anahtar dogrulamasini ATLAMAZ. Yoksa tek alan kipinde
# "../../.." yazan biri sunucudaki baska bir klasoru actirabilirdi.
_f, _ = AL.alan_ac("../../../etc")
ok("tek alan kipinde de gecersiz anahtar reddediliyor",
   AL.anahtar_temizle(_f.anahtar) == _f.anahtar and ".." not in _f.anahtar,
   _f.anahtar)

os.environ["ONKO_TEK_ALAN"] = "0"
ok("ONKO_TEK_ALAN=0 kipi kapatiyor", not AL.tek_alan_kipi())
_g, _ = AL.alan_ac(None)
_h, _ = AL.alan_ac(None)
ok("kapaliyken yine ayri alanlar", _g.anahtar != _h.anahtar)
if _eski_tek is None:
    os.environ.pop("ONKO_TEK_ALAN", None)
else:
    os.environ["ONKO_TEK_ALAN"] = _eski_tek

# --- anahtarin ADRESTE tasinmasi (yapisal) -----------------------------
# Ikinci cihaza anahtari tasimanin yolu: adresi kopyalamak. Bu ancak
# anahtar adrese YAZILIRSA ve acilista adresten OKUNURSA calisir.
print("\n--- anahtar adres cubugunda ---")
ok("adresten okuma js'i var", "JS_ADRESTEN_OKU" in _kaynak)
ok("adrese yazma js'i var", "JS_ADRESE_YAZ" in _kaynak)
ok("okuma 'alan' parametresine bakiyor",
   "searchParams" in _kaynak and "'alan'" in _kaynak)
ok("acilis zinciri adresten okuyor",
   "js=JS_ADRESTEN_OKU" in _kaynak)
ok("adres yeni gecmis kaydi birakmiyor (geri tusu bozulmuyor)",
   "replaceState" in _kaynak)
# Alan degisince adres de degismeli: degismezse sayfa yenilendiginde
# adresteki ESKI anahtar okunur ve kullanici cikti sandigi alana doner.
ok("alan degisiminde de adres guncelleniyor",
   _kaynak.count("js=JS_ADRESE_YAZ") >= 2,
   str(_kaynak.count("js=JS_ADRESE_YAZ")))
ok("tek alan kipi EKRANDA yaziyor (sessiz davranis degisikligi yok)",
   "def tek_alan_notu(" in _kaynak and "tek_alan_notu()" in _kaynak)
ok("baska cihaz anlatimi alan kartinda",
   "def baska_cihaz_notu(" in _kaynak)
# Kutularin icindeki kalin yazi GORUNMEZ olmustu (koyu temada <b> acik
# renk aliyor, bizim kutularimizin zemini acik).
ok("kutulardaki kalin yazi rengi zorlaniyor",
   ".gbm-gpu b" in _kaynak and "color: inherit" in _kaynak)


# ---------------------------------------------------------------------------
# A49: YAN ETKI HEDEFLERI ALAN BASINA
#
# Hedefin kendisiyle ayni risk: liste modul duzeyinde ya da ortam
# degiskeninde tutulsaydi bir arastirmacinin secimi herkesin secimi olurdu.
# Ayrica "secmedim" (None) ile "hicbirini istemiyorum" ([]) AYNI SEY DEGIL:
# ilki projenin varsayilanina duser, ikincisi taramayi KAPATIR.
# ---------------------------------------------------------------------------
print("\n--- A49: yan etki hedefleri alan basina ---")

ya1, _ = AL.alan_ac(None)
ya2, _ = AL.alan_ac(None)

ok("yeni alanda secim YOK (None)", ya1.yan_hedefler() is None,
   repr(ya1.yan_hedefler()))

ya1.yan_hedefler_ayarla(["ache", "maob"])
ok("secim yazildi ve geri okunuyor",
   ya1.yan_hedefler() == ["ache", "maob"], str(ya1.yan_hedefler()))
ok("BIR alanin secimi otekini ETKILEMIYOR",
   ya2.yan_hedefler() is None, repr(ya2.yan_hedefler()))

ya1.yan_hedefler_ayarla([])
ok("bos liste SAKLANDI (None'a donusmedi)",
   ya1.yan_hedefler() == [], repr(ya1.yan_hedefler()))
ok("bos liste ile None AYIRT EDILEBILIYOR",
   ya1.yan_hedefler() is not None)

ya1.yan_hedefler_ayarla(None)
ok("secim KALDIRILABILIYOR (varsayilana donus)",
   ya1.yan_hedefler() is None, repr(ya1.yan_hedefler()))

ya1.yan_hedefler_ayarla(["ache", "ache", " maob ", "", "  "])
ok("tekrar eden secim bir kez, bosluklar kirpildi",
   ya1.yan_hedefler() == ["ache", "maob"], str(ya1.yan_hedefler()))

# Bozuk kunye: sessizce "secim var" sayilmamali, varsayilana donmeli.
ya1._kunye_yaz({"yan_hedefler": "ache,maob"})       # liste DEGIL, metin
ok("bozuk kunye varsayilana donuyor (cokmuyor)",
   ya1.yan_hedefler() is None, repr(ya1.yan_hedefler()))
ok("bozuk deger kunyeden TEMIZLENDI (tekrar okunmuyor)",
   ya1.kunye().get("yan_hedefler") is None,
   repr(ya1.kunye().get("yan_hedefler")))

# alan_baglami secimi config'e KURUYOR ve cikarken GERI ALIYOR.
ya2.yan_hedefler_ayarla(["maob"])
_onceki = config.yan_hedef_secimi()
with AL.alan_baglami(ya2, olustur=False):
    _icerde = config.yan_hedef_secimi()
    _etkin = config.yan_hedefler()
ok("alan baglaminda secim config'e kuruldu",
   _icerde == ["maob"], str(_icerde))
ok("config.yan_hedefler() alanin secimini veriyor",
   _etkin == ["maob"], str(_etkin))
ok("baglamdan CIKINCA secim geri alindi",
   config.yan_hedef_secimi() == _onceki,
   f"{config.yan_hedef_secimi()} != {_onceki}")

# Secim yoksa baglam da secim kurmamali (varsayilan islemeli).
ya1.yan_hedefler_ayarla(None)
with AL.alan_baglami(ya1, olustur=False):
    ok("secimsiz alanda varsayilan isliyor",
       config.yan_hedef_secimi() is None
       and config.yan_hedefler() == [h for h in config.YAN_HEDEFLER
                                     if h != config.HEDEF.anahtar],
       str(config.yan_hedefler()))

# Bos secim baglamda da BOS kalmali (varsayilana DUSMEMELI).
ya1.yan_hedefler_ayarla([])
with AL.alan_baglami(ya1, olustur=False):
    ok("bos secim baglamda varsayilana DUSMUYOR",
       config.yan_hedefler() == [], str(config.yan_hedefler()))
ya1.yan_hedefler_ayarla(None)


print(f"\n  GECEN: {GECEN}   KALAN: {KALAN}")
sys.exit(0 if KALAN == 0 else 1)
