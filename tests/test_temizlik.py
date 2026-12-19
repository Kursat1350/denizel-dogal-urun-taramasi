#!/usr/bin/env python3
"""
Disk temizligi testi (app/temizlik.py).

NE SINANIYOR — ve NEDEN bunlar

  1) VARSAYILAN OLARAK HICBIR SEY SILINMEZ. Bu bir uslup tercihi degil:
     alanin icindeki sey bir arastirmacinin SAATLER suren kosusunun
     sonucu, hesabi yok, e-postasi yok, yedegi yok. Yanlis silinen geri
     gelmiyor ve kimseye haber verilemiyor. --uygula olmadan silme
     olmadigini test ETMEK gerekiyor.
  2) YALNIZCA ALAN ANAHTARI DESENINE uyan dizinler silinebiliyor.
     alanlar/ icinde .tarayici_siri gibi baska seyler de var; o dosya
     silinirse HERKES alan anahtarini kaybeder (localStorage cozulemez).
  3) YASI BILINMEYEN alan silinmiyor. Kunyesi okunamayan bir alan "cok
     eski" sayilip silinseydi, kunye yazma hatasi alan silinmesine
     donusurdu.
  4) KORUNAN anahtarlar (kosusu suren / kuyrukta bekleyen alanlar)
     silinmiyor -- ve kontrol silme anina birakilmiyor, aday listesinde
     yapiliyor.
  5) ONBELLEK girdisinin yasi SON KULLANIM izinden olculuyor. Girdiyi
     okumak dosyalara dokunmadigi icin dosya tarihine bakan bir temizlik,
     HER KOSUDA kullanilan bir girdiyi de silerdi.
  6) Yarim kalmis yayinlama artiklari (.gecici-*) taniniyor.
  7) Raporda gecen MB'lar olculuyor, tahmin edilmiyor.

Kullanim:
  <python> test_temizlik.py <proje_koku>
"""
from __future__ import annotations

import json
import os
import shutil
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
GECICI = Path(tempfile.mkdtemp(prefix="gbm_temizlik_test_"))
os.environ["GBM_ROOT"] = str(GECICI)
os.environ["GBM_ONBELLEK"] = str(GECICI / "onbellek")
os.environ.pop("GBM_ONBELLEK_LIGAND", None)
sys.path.insert(0, str(PROJE / "app"))
sys.path.insert(0, str(PROJE / "src"))

import config  # noqa: E402
import onbellek as OB  # noqa: E402

config.kok_sec(GECICI)
import alanlar as AL  # noqa: E402
import temizlik as T  # noqa: E402

SIMDI = time.time()
GUN = 86400.0


def alan_kur(anahtar: str, yas_gun, bayt: int = 200_000,
             kunye: bool = True) -> Path:
    """Yas damgasi verilmis sahte bir calisma alani."""
    d = AL.ALANLAR_DIZIN / anahtar
    (d / "egfr" / "results").mkdir(parents=True, exist_ok=True)
    (d / "egfr" / "results" / "sonuc.csv").write_bytes(b"x" * bayt)
    if kunye:
        t = SIMDI - float(yas_gun) * GUN
        (d / AL.KUNYE_ADI).write_text(json.dumps(
            {"anahtar": anahtar, "olusturuldu": t, "son_kullanim": t}),
            encoding="utf-8")
    return d


def onbellek_kur(grup: str, ad: str, yas_gun, bayt: int = 50_000,
                 kunye: bool = True) -> Path:
    g = (OB.kok() or GECICI) / grup / ad
    (g / OB.VERI_ADI).mkdir(parents=True, exist_ok=True)
    (g / OB.VERI_ADI / "d.csv").write_bytes(b"y" * bayt)
    if kunye:
        (g / OB.KUNYE_ADI).write_text(json.dumps({"grup": grup}),
                                      encoding="utf-8")
    if yas_gun is not None:
        (g / OB.SON_KULLANIM_ADI).write_text(
            f"{SIMDI - float(yas_gun) * GUN:.0f}\n", encoding="utf-8")
    return g


# ===========================================================================
baslik("1) Aday secimi: yas esigi")
# ===========================================================================
eski = alan_kur("aaaaaaaaaaaaaaa1", 90)
yeni = alan_kur("bbbbbbbbbbbbbbb2", 3)
cok_eski = alan_kur("ccccccccccccccc3", 400)
adlar = sorted(a.ad for a in T.alan_adaylari(60))
ok("esigin ustundeki alanlar aday", adlar == ["aaaaaaaaaaaaaaa1",
                                              "ccccccccccccccc3"], str(adlar))
ok("esigin altindaki alan aday DEGIL", "bbbbbbbbbbbbbbb2" not in adlar)
ok("esik yukseltilince aday azaliyor",
   [a.ad for a in T.alan_adaylari(200)] == ["ccccccccccccccc3"])
ok("yas gun olarak dogru olculuyor",
   abs(next(a for a in T.alan_adaylari(60)
            if a.ad == "aaaaaaaaaaaaaaa1").yas_gun - 90) < 1)
ok("boyut OLCULUYOR (tahmin degil)",
   next(a for a in T.alan_adaylari(60)
        if a.ad == "aaaaaaaaaaaaaaa1").boyut >= 200_000)

# ===========================================================================
baslik("2) Dokunulmayacaklar")
# ===========================================================================
(AL.ALANLAR_DIZIN / ".tarayici_siri").write_text("SIR", encoding="utf-8")
(AL.ALANLAR_DIZIN / "not-a-key").mkdir(exist_ok=True)
(AL.ALANLAR_DIZIN / "not-a-key" / "x.txt").write_text("x", encoding="utf-8")
(AL.ALANLAR_DIZIN / "ZZZZ-buyuk-harf").mkdir(exist_ok=True)
(AL.ALANLAR_DIZIN / "..gizli").mkdir(exist_ok=True)
adlar = [a.ad for a in T.alan_adaylari(1)]
ok("anahtar desenine uymayan dizin aday DEGIL",
   "not-a-key" not in adlar and "ZZZZ-buyuk-harf" not in adlar
   and "..gizli" not in adlar, str(adlar))
ok("tarayici sirri dosyasi aday DEGIL", ".tarayici_siri" not in adlar)
# Kunyesi olmayan alan: yasi BILINMIYOR -> silinmiyor
alan_kur("ddddddddddddddd4", 0, kunye=False)
ok("yasi bilinmeyen alan aday DEGIL",
   "ddddddddddddddd4" not in [a.ad for a in T.alan_adaylari(1)])

# ===========================================================================
baslik("3) Korunan alanlar (kosusu suren / kuyrukta bekleyen)")
# ===========================================================================
ok("koru listesindeki alan aday DEGIL",
   "aaaaaaaaaaaaaaa1" not in
   [a.ad for a in T.alan_adaylari(60, koru=["aaaaaaaaaaaaaaa1"])])
ok("koru buyuk/kucuk harf ve bosluga dayanikli",
   "aaaaaaaaaaaaaaa1" not in
   [a.ad for a in T.alan_adaylari(60, koru=[" AAAAAAAAAAAAAAA1 "])])
ok("koru bos deger iceriyorsa cokmuyor",
   len(T.alan_adaylari(60, koru=[None, "", "  "])) == 2)

# ===========================================================================
baslik("4) Onbellek adaylari — yas SON KULLANIM izinden")
# ===========================================================================
ob_eski = onbellek_kur("chembl", "1" * 16, 60)
ob_yeni = onbellek_kur("chembl", "2" * 16, 2)
ob_artik = (OB.kok() / "chembl" / ".gecici-yarim")
(ob_artik).mkdir(parents=True, exist_ok=True)
(ob_artik / "z").write_bytes(b"z" * 1000)
ob_adlar = sorted(a.ad for a in T.onbellek_adaylari(30))
ok("kullanilmayan girdi aday", f"chembl/{'1' * 16}" in ob_adlar, str(ob_adlar))
ok("yeni kullanilmis girdi aday DEGIL", f"chembl/{'2' * 16}" not in ob_adlar)
ok("yarim kalmis yayinlama artigi taniniyor",
   "chembl/.gecici-yarim" in ob_adlar)
ok("artigin yasi 'bilinmiyor' olarak isaretli",
   next(a for a in T.onbellek_adaylari(30)
        if a.ad.endswith(".gecici-yarim")).yas_gun is None)
# Kunyesi olmayan (yarim) dizin: artik degil, atlanmali
onbellek_kur("chembl", "3" * 16, 60, kunye=False)
ok("kunyesi olmayan girdi aday DEGIL (yarim ama .gecici- degil)",
   f"chembl/{'3' * 16}" not in [a.ad for a in T.onbellek_adaylari(30)])

# IZ YOKSA kunye tarihine dusuyor; o da taze oldugu icin aday olmamali
onbellek_kur("bbb", "4" * 16, None)
ok("izi olmayan TAZE girdi aday DEGIL",
   f"bbb/{'4' * 16}" not in [a.ad for a in T.onbellek_adaylari(30)])

# ===========================================================================
baslik("5) VARSAYILAN: hicbir sey silinmiyor")
# ===========================================================================
sayi_once = len(list(AL.ALANLAR_DIZIN.iterdir()))
cikti_yolu = GECICI / "rapor.txt"
import contextlib
import io as _io
_y = _io.StringIO()
with contextlib.redirect_stdout(_y):
    kod = T.main(["--kok", str(GECICI), "--gun", "60"])
rapor = _y.getvalue()
ok("rapor kipi 0 donuyor", kod == 0)
ok("rapor kipinde DISKTEN HICBIR SEY silinmedi",
   len(list(AL.ALANLAR_DIZIN.iterdir())) == sayi_once)
ok("eski alan hala yerinde", eski.is_dir() and cok_eski.is_dir())
ok("onbellek girdisi hala yerinde", ob_eski.is_dir())
ok("rapor 'SILINMEDI' diyor", "SILINMEDI" in rapor, rapor.strip()[-80:])
ok("rapor nasil silinecegini soyluyor", "--uygula" in rapor)
ok("rapor yedegi olmadigini soyluyor", "yedegi yoktur" in rapor)
ok("rapor MB yaziyor", "MB" in rapor)

_y = _io.StringIO()
with contextlib.redirect_stdout(_y):
    T.main(["--kok", str(GECICI), "--json"])
_j = json.loads(_y.getvalue())
ok("json ciktisi uygulandi=false diyor", _j["uygulandi"] is False)
ok("json ciktisi adaylari listeliyor",
   len(_j["alan"]) >= 1 and len(_j["onbellek"]) >= 1)

# NEREYE BAKILDIGINI YAZMAK ZORUNDA. Canli denemede olculen kusur:
# AL.ALANLAR_DIZIN import aninda yakalaniyor, --kok ise importlardan
# sonra isleniyordu; dahasi GBM_ROOT yoksa varsayilan kok bu depo degil.
# Betik OLMAYAN bir dizine bakip "0 silinmeye aday" diyordu ve bu cikti
# "temiz" gibi okunuyordu.
ok("rapor hangi alanlar dizinine baktigini yaziyor",
   str(alanlar_dizini_metni := str(T.alanlar_dizini())) in rapor,
   alanlar_dizini_metni)
ok("rapor hangi onbellege baktigini yaziyor", str(OB.kok()) in rapor)
_y = _io.StringIO()
with contextlib.redirect_stdout(_y):
    T.main(["--kok", str(GECICI / "boyle-bir-yer-yok"), "--gun", "0"])
_bos = _y.getvalue()
ok("olmayan dizin ACIKCA isaretleniyor ('temiz' sanilmasin)",
   "[DIZIN YOK]" in _bos, _bos.splitlines()[0][:70])
ok("--kok importlardan sonra bile ETKILI (dizin yeniden turetiliyor)",
   "boyle-bir-yer-yok" in _bos)
# --kok'u geri al: sonraki bolumler GECICI'de calisiyor
config.kok_sec(GECICI)
ok("kok geri alindi", str(GECICI) in str(T.alanlar_dizini()))

# ===========================================================================
baslik("6) --yalniz-* bayraklari")
# ===========================================================================
_y = _io.StringIO()
with contextlib.redirect_stdout(_y):
    T.main(["--kok", str(GECICI), "--json", "--yalniz-onbellek"])
_j = json.loads(_y.getvalue())
ok("--yalniz-onbellek alanlara dokunmuyor", _j["alan"] == [])
_y = _io.StringIO()
with contextlib.redirect_stdout(_y):
    T.main(["--kok", str(GECICI), "--json", "--yalniz-alan"])
_j = json.loads(_y.getvalue())
ok("--yalniz-alan onbellege dokunmuyor", _j["onbellek"] == [])

# ===========================================================================
baslik("7) --uygula gercekten siliyor, DOGRU seyleri")
# ===========================================================================
_y = _io.StringIO()
with contextlib.redirect_stdout(_y):
    T.main(["--kok", str(GECICI), "--gun", "60", "--uygula"])
rapor2 = _y.getvalue()
ok("uygula kipinde 'SILINDI' yaziyor", "SILINDI" in rapor2)
ok("eski alanlar silindi", not eski.is_dir() and not cok_eski.is_dir())
ok("YENI alan silinmedi", yeni.is_dir())
ok("kunyesiz (yasi bilinmeyen) alan silinmedi",
   (AL.ALANLAR_DIZIN / "ddddddddddddddd4").is_dir())
ok("tarayici sirri silinmedi",
   (AL.ALANLAR_DIZIN / ".tarayici_siri").read_text(encoding="utf-8") == "SIR")
ok("anahtar olmayan dizin silinmedi",
   (AL.ALANLAR_DIZIN / "not-a-key" / "x.txt").is_file())
ok("kullanilmayan onbellek girdisi silindi", not ob_eski.is_dir())
ok("yeni kullanilmis onbellek girdisi silinmedi", ob_yeni.is_dir())
ok("yarim yayinlama artigi silindi", not ob_artik.is_dir())

# ===========================================================================
baslik("8) Kaynak denetimleri")
# ===========================================================================
_kt = (PROJE / "app" / "temizlik.py").read_text(encoding="utf-8")
ok("silme yalnizca --uygula ile cagriliyor",
   _kt.count("T.sil(") == 0 and "if args.uygula:" in _kt
   and _kt.count("sil(list(alan_ad)") == 1)
ok("anahtar dogrulamasi AL.anahtar_temizle ile yapiliyor",
   "AL.anahtar_temizle(d.name)" in _kt and "anahtar != d.name" in _kt)
ok("yasi bilinmeyen alanin atlandigi kodda yazili",
   "yasi bilinmiyor; silmiyoruz" in _kt)
ok("onbellek yasi son_kullanim ile olculuyor", "OB.son_kullanim(g)" in _kt)
ok("alanlar dizini HER CAGRIDA turetiliyor (import aninda degil)",
   "def alanlar_dizini()" in _kt and "AL.ALANLAR_DIZIN" not in _kt)
ok("kok verilmezse BU DEPO kullaniliyor",
   "config.kok_sec(_BURASI.parent)" in _kt)
_ka = (PROJE / "app" / "arayuz.py").read_text(encoding="utf-8")
ok("sunucu acilista DISK raporu basiyor",
   "TEM.alan_adaylari" in _ka and "DISK:" in _ka)
ok("sunucu kendiliginden SILMIYOR",
   "TEM.sil(" not in _ka and "--uygula" in _ka)
# ESKIDEN: baslaticinin dosya listesinde temizlik.py yaziyor mu diye
# bakiliyordu (Colab'a yalnizca listedekiler kopyalaniyordu). A38 ile kod
# GitHub'dan indigi icin liste diye bir sey kalmadi; modulun teslimde
# bulunmasi yeterli ve baslaticinin liste TUTMAMASI gerekiyor.
_kb = (PROJE / "BASLAT.py").read_text(encoding="utf-8")
ok("baslatici dosya izin listesi tutmuyor",
   "STAGE_FILES" not in _kb and "APP_FILES" not in _kb)
ok("temizlik.py teslimde duruyor", (PROJE / "app" / "temizlik.py").is_file())

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
shutil.rmtree(GECICI, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
