#!/usr/bin/env python3
"""BASLAT.py — tek baslaticinin sinanmasi.

Bu dosya eskiden `ARAYUZ_BASLAT.py`'nin ZIP YONLENDIRMESINI sinardi: zip
uyelerinin bir izin listesine gore dogru klasorlere dagitilmasini. O duzen
dort ayri kez sessizce kirildi (listeye eklenmeyen yeni bir modul Colab'a
hic kopyalanmiyor, ilk import'ta cokuyordu) ve her seferinde bu test
yakaladi. A38 ile zip yukleme TAMAMEN kalkti: kod artik GitHub'dan
indiriliyor, yani inen kopyada depodaki her dosya var ve o tuzak YAPISAL
OLARAK yok. Testin isi da degisti: artik tuzagin geri gelmedigini ve
baslaticinin kullaniciya ne soyledigini olcuyor.

Betigin tamami Colab'a bagli oldugu icin kosturulamaz; saf fonksiyonlar
AST'den cikarilip gercek kodla calistiriliyor.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

BETIK = Path(sys.argv[1])
KOK = BETIK.parent
GECEN, KALAN = 0, 0


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))


METIN = BETIK.read_text(encoding="utf-8")
agac = ast.parse(METIN)

istenen_fn = {"sorun_metni", "gpu_mesaji", "kok_sec", "kalicilik_metni",
              "kipi_coz", "bayrak_degeri", "kutu"}
istenen_sabit = {"KIPLER", "DEPO", "KOD_DIZINI", "GECICI_KOK", "DRIVE_KOK"}
parcalar = []
for dugum in agac.body:
    if isinstance(dugum, ast.FunctionDef) and dugum.name in istenen_fn:
        parcalar.append(dugum)
    elif isinstance(dugum, ast.Assign):
        adlar = {t.id for t in dugum.targets if isinstance(t, ast.Name)}
        if adlar & istenen_sabit:
            parcalar.append(dugum)
ortam: dict = {"Path": Path, "annotations": None,
               "GPU_BASLIK_YOK": "", "GPU_BASLIK_VAR": ""}
exec(compile(ast.Module(body=parcalar, type_ignores=[]), "<baslatici>",
             "exec"), ortam)

kutu = ortam["kutu"]
sorun_metni = ortam["sorun_metni"]
gpu_mesaji = ortam["gpu_mesaji"]
kok_sec = ortam["kok_sec"]
kalicilik_metni = ortam["kalicilik_metni"]
kipi_coz = ortam["kipi_coz"]
bayrak_degeri = ortam["bayrak_degeri"]
KIPLER = ortam["KIPLER"]

print("\n--- 1) Kip secimi ---")
ok("kipsiz cagri arayuzu acar", kipi_coz([]) == "--arayuz")
ok("kipsiz ama bayrakli cagri da arayuz",
   kipi_coz(["--kalici", "--dal", "main"]) == "--arayuz")
for k in KIPLER:
    ok(f"{k} taniniyor", kipi_coz([k]) == k)
try:
    kipi_coz(["--kosum", "--arayuz"])
    ok("iki kip birden REDDEDILIYOR", False, "hata atmadi")
except ValueError as e:
    # Sessizce birini secmek en kotusu olurdu: kullanici iki sey
    # istedigini sanir, biri hic olmaz.
    ok("iki kip birden REDDEDILIYOR", True, str(e)[:50])

print("\n--- 2) Bayrak okuma ---")
ok("--dal <deger>", bayrak_degeri(["--dal", "deneme"], "--dal") == "deneme")
ok("--dal=<deger>", bayrak_degeri(["--dal=deneme"], "--dal") == "deneme")
ok("yoksa varsayilan",
   bayrak_degeri([], "--dal", "main") == "main")
ok("degeri olmayan bayrak varsayilana duser",
   bayrak_degeri(["--dal"], "--dal", "main") == "main")

print("\n--- 3) Drive istege bagli (A38 madde 5) ---")
gecici = str(kok_sec(False))
kalici = str(kok_sec(True))
ok("varsayilan kok Drive DEGIL", "drive" not in gecici.lower(), gecici)
ok("kalici kok Drive'da", "drive" in kalici.lower(), kalici)
ok("iki kok ayri", gecici != kalici)

g = kalicilik_metni(False)
k = kalicilik_metni(True)
ok("gecici kipte verinin silinecegi yaziyor", "SILINEC" in g.upper(), "")
ok("gecici kipte Drive izninin ISTENMEYECEGI yaziyor",
   "ISTENMEYECEK" in g.upper())
ok("gecici kipte indirme caresi gosteriliyor", "indir" in g.lower())
ok("kalici kipte izin penceresinin NEDENI yaziyor",
   "izin" in k.lower() and "drive" in k.lower())
ok("kalici kipte kaldigi yerden devam sozu var",
   "kaldigi yerden" in k.lower())
# Varsayilanin gecici olmasi bir tercih degil, Arat'in karari: eskiden her
# baslangicta neden istendigi yazmayan bir Google izin penceresi aciliyordu.
ok("iki metin birbirine karismiyor",
   "SILINEC" not in k.upper() and "ISTENMEYECEK" not in k.upper())

print("\n--- 4) GPU mesaji (A38 madde 4) ---")
yok = gpu_mesaji(None)
var = gpu_mesaji("Tesla T4")
ok("GPU yoksa acikca soyleniyor", "GPU YOK" in yok.upper())
ok("GPU yoksa asama 5'in etkilendigi yaziyor", "asama 5" in yok)
ok("GPU yoksa asama 1-4'un calistigi yaziyor", "1-4" in yok)
ok("GPU yoksa IKI secenek veriliyor",
   "1)" in yok and "2)" in yok)
ok("GPU yoksa atlama secenegi var", "atla" in yok.lower())
ok("once runtime degistirmek gerektigi yaziyor",
   "Change runtime type" in yok and "once" in yok.lower())
# Arat'in istegi: olculmemis sure TAHMIN EDILMEZ. GPU'suz GNINA bu projede
# hic olculmedi; buraya bir sayi girerse kullaniciya yanlis soz verilir.
ok("GPU'suz sure SAYISI uydurulmuyor",
   "olculmedi" in yok.lower().replace("ö", "o").replace("ü", "u"),
   "olcum A38 madde 10'da ayri is")
ok("mesajda 'dakika/saat' vaadi yok",
   not any(x in yok.lower() for x in ("dakika", "saat sur", "kat yavas")))
ok("GPU varsa kartin adi da yaziliyor", "Tesla T4" in var)
ok("GPU varsa olumlu cumle", "GPU VAR" in var.upper())
# Metinde 'T4' yerine 'GPU' denmesi kurali: YONLENDIRME cumlesi T4 dememeli.
ok("yonlendirme 'T4 sec' demiyor, 'GPU' diyor",
   "T4" not in yok, "GPU yok mesajinda T4 gecmemeli")

print("\n--- 5) Hata mesajlari sade dille (A38 madde 8) ---")
m = sorun_metni("Kod inmedi.", "Birkac dakika sonra tekrar dene.")
ok("iki satir da cikiyor", "OLMADI" in m and "NE YAPMALISIN" in m)
for bos in (("", "yap"), ("oldu", "")):
    try:
        sorun_metni(*bos)
        ok(f"eksik satir reddediliyor {bos}", False, "hata atmadi")
    except ValueError:
        # 'Ne yapmali' satiri olmayan bir hata mesaji kullaniciyi ekrandaki
        # metni arama motoruna yapistirmaya birakir.
        ok(f"eksik satir reddediliyor {bos}", True)

# Her dur() cagrisi IKI arguman almali: yoksa tavsiyesiz bir hata ciplak
# kalir ve bunu kimse fark etmez.
dur_cagrilari = [d for d in ast.walk(agac)
                 if isinstance(d, ast.Call) and isinstance(d.func, ast.Name)
                 and d.func.id == "dur"]
ok("betikte dur() cagrisi var", len(dur_cagrilari) >= 4,
   f"{len(dur_cagrilari)} cagri")
ok("her dur() cagrisinda 'ne yapmali' satiri var",
   all(len(d.args) == 2 for d in dur_cagrilari),
   f"eksik: {[ast.dump(d)[:40] for d in dur_cagrilari if len(d.args) != 2]}")

print("\n--- 6) Zip yukleme ve izin listesi geri gelmedi ---")
# ESKI TUZAK: zip uyeleri bir izin listesine gore dagitiliyordu ve listeye
# eklenmeyen yeni bir modul SESSIZCE dusuyordu. Dort kez oldu. Artik kod
# indiriliyor; asagidaki denetimler o duzenin geri gelmedigini sabitler.
ok("files.upload cagrisi YOK", "files.upload" not in METIN)
ok("zipfile kullanilmiyor", "zipfile" not in METIN)
ok("STAGE_FILES izin listesi YOK", "STAGE_FILES" not in METIN)
ok("APP_FILES izin listesi YOK", "APP_FILES" not in METIN)
ok("kod git ile indiriliyor", '"clone"' in METIN or "'clone'" in METIN)
ok("depo adresi yazili", "github.com/Kursat1350" in ortam["DEPO"])
ok("kod dizini ile sonuc koku AYRI",
   str(ortam["KOD_DIZINI"]) != str(ortam["GECICI_KOK"]))
# Dogrulama dosya SAYMAMALI: eski duzende sayim "11/11 tamam" diyor ama
# eksik modul yine de cokertiyordu.
ok("dogrulama giris noktalarina bakiyor",
   "run_all.py" in METIN and "arayuz.py" in METIN)

print("\n--- 7) GPU'yu bulmak icin torch import edilmiyor ---")
# Eski kod torch import ediyordu; torch kurulu degilse `except ImportError:
# pass` ile GPU sorusu HIC sorulmuyordu, yani kullanici GPU'suz oldugunu
# ogrenmeden kosuyordu.
ok("nvidia-smi kullaniliyor", "nvidia-smi" in METIN)
ok("import torch yok", "import torch" not in METIN)

print("\n--- 8) Eski uc dosya ise devrediyor (A9 / A38 madde 6) ---")
eski = {"ARAYUZ_BASLAT.py": "--arayuz",
        "KUR_VE_CALISTIR.py": "--kosum",
        "COLAB_BASLAT.py": "--yalniz-kurulum"}
for ad, kip in eski.items():
    p = KOK / ad
    if not p.is_file():
        ok(f"{ad} duruyor", False, "dosya yok")
        continue
    t = p.read_text(encoding="utf-8")
    ok(f"{ad} BASLAT.py'ye devrediyor", "BASLAT.py" in t)
    ok(f"{ad} kendi eski kipini veriyor", f'KIP = "{kip}"' in t)
    # "Hangisini secmeliyim?" blogu ve onu UC DOSYADA AYNI tutmayi zorunlu
    # kilan denetim birlikte kalkti: soru artik yok, cunku secenek yok.
    ok(f"{ad} 'hangisini secmeliyim' blogunu tasimiyor",
       "HANGI HUCREYI" not in t.upper())
    ok(f"{ad} kendi basina kurulum yapmiyor (kopya mantik yok)",
       "pip" not in t and "clone" not in t)

print("\n--- 9) Tek baslatici gercekten tek ---")
ok("BASLAT.py kokte", (KOK / "BASLAT.py").is_file())
ok("baslatici arayuz/kosum/kurulum kiplerinin ucunu de biliyor",
   set(KIPLER) == {"--arayuz", "--kosum", "--yalniz-kurulum"}, str(KIPLER))

print("\n--- 10) GPU uyarisi KACIRILAMAZ olmali ---")
# KUSUR (20 Aralik 2026, Arat bildirdi): "T4 secilmedi" uyarisi duz bir
# satirdi ve kurulum ciktisinin icinde kayboluyordu -- projeyi yazan kisi
# bile kacirdi. Olculen: uyari cerceveli, buyuk harfli ve TEKRARLANIYOR.
cerceve = kutu("BASLIK", "govde metni", "!")
_satirlar = cerceve.splitlines()
ok("cerceve ciziliyor", len(_satirlar) >= 5)
ok("cerceve satirlari esit uzunlukta (bozuk gorunmuyor)",
   len({len(s) for s in _satirlar}) == 1,
   str(sorted({len(s) for s in _satirlar})))
ok("baslik cercevenin icinde", "BASLIK" in cerceve)
ok("govde cercevenin icinde", "govde metni" in cerceve)
# Uzun satir kirpilmiyor, SARMALANIYOR: eskiden kirpilsa bilgi kaybolurdu.
uzun = kutu("B", "x" * 400, "!")
ok("uzun metin sarmalaniyor, kirpilmiyor",
   uzun.count("x") == 400, str(uzun.count("x")))

ok("GPU durumu kutulu gosteriliyor (gpu_goster var)",
   "def gpu_goster(" in METIN)
ok("GPU yoksa baslik BUYUK harfle", "GPU YOK" in METIN)
# Colab'da duz metin yetmiyor: renkli HTML kutu da ciziliyor.
ok("Colab'da renkli HTML uyari var",
   "IPython.display" in METIN and "border" in METIN)
ok("HTML uyari kirmizi (dikkat rengi)", "#b3261e" in METIN)
ok("Colab tespiti torch'a DEGIL ortama bakiyor",
   "COLAB_RELEASE_TAG" in METIN)

# EN ONEMLISI: tek sefer gostermek yetmiyordu. Ilk kutunun ustune onlarca
# satir kurulum ciktisi biniyor; kullanicinin gozu ekranin ALT ucundaki
# arayuz baglantisinda oluyor. Uyari orada TEKRAR gosterilmeli.
ok("GPU uyarisi birden fazla yerde gosteriliyor",
   METIN.count("gpu_goster(") >= 3, str(METIN.count("gpu_goster(")))
_arayuz_yeri = METIN.index("arayuzu_baslat(kod, kok)")
ok("uyari arayuz baglantisindan HEMEN once tekrarlaniyor",
   "gpu_goster(_gpu)" in METIN[max(0, _arayuz_yeri - 400):_arayuz_yeri])

print("\n" + "=" * 70)
print(f"GECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
