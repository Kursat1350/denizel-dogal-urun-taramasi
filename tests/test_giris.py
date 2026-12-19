#!/usr/bin/env python3
"""
Giris bilgilerinin testi (app/arayuz.py).

Burada GERCEK modul import edilir (gradio dahil) ve gercek dogrulama
fonksiyonu cagrilir. Test edilenler:
  * KAYNAKTA SIFRE YOK (A37): eski kullanici adi/sifre hicbir dosyada kalmadi
  * giris VARSAYILAN olarak istenmiyor; ONKO_KULLANICI + ONKO_SIFRE ile isteniyor
  * yarim bilgi (yalniz biri) sessizce sifresiz sayilmiyor
  * dogrulama fonksiyonu: bosluk/harf toleransi, yanlis giris reddi, Turkce harf
  * konsol ciktisi sifreyi YAZMIYOR
  * BASLAT.py girisi arayuz'dan alip sifresiz yolu da biliyor

Kullanim:  <python> test_giris.py <proje_koku>
"""
from __future__ import annotations

import os
import sys
import tempfile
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
        print(f"  [OK ] {etiket}" + (f"  - {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  - {ayrinti}" if ayrinti else ""))


KOK = Path(sys.argv[1]).resolve()
GECICI = Path(tempfile.mkdtemp(prefix="giris_testi_"))
os.environ["GBM_ROOT"] = str(GECICI)
for _ad in ("ONKO_KULLANICI", "ONKO_SIFRE", "GBM_KULLANICI", "GBM_SIFRE"):
    os.environ.pop(_ad, None)          # test, makinenin ortamina bagli olmasin
sys.path.insert(0, str(KOK / "app"))
sys.path.insert(0, str(KOK / "src"))

import arayuz  # noqa: E402

# --- 1) Kaynakta sifre yok (A37) --------------------------------------
# Eski kullanici adi/sifre depoda DUZ METIN yaziliydi; depo herkese acik.
# Parcalar BILEREK bolunmus: bu test dosyasinin kendisi taramaya takilmasin.
import re  # noqa: E402

ESKI_PARCALAR = ["Hatay sos" + "lu", "murat " + "ülker", "neurolink" + "imde",
                 "zurna dür" + "üm"]
print("\n[1] Kaynakta sifre yok")
taranan = []
for _desen in ("app/*.py", "src/*.py", "tests/*.py", "*.py", "*.md",
               "notebooks/*.ipynb", "app/Dockerfile"):
    taranan += sorted(KOK.glob(_desen))
# DUZELTMELER.md GECMIS kaydidir (eski hatayi anlatir); o tarihi bozulmaz.
taranan = [t for t in taranan if t.name != "DUZELTMELER.md"]
bulunan = []
for _dosya in taranan:
    _metin = _dosya.read_text(encoding="utf-8", errors="replace").casefold()
    for _p in ESKI_PARCALAR:
        if _p.casefold() in _metin:
            bulunan.append(f"{_dosya.name}: {_p[:8]}...")
ok("eski kullanici adi/sifre hicbir dosyada kalmadi", not bulunan,
   f"{len(taranan)} dosya tarandi; bulunan: {bulunan}")
ok("tarama gercekten dosya buldu (bos tarama sahte basari olmasin)",
   len(taranan) > 20, str(len(taranan)))
ok("arayuz.KULLANICI ortam bos iken None", arayuz.KULLANICI is None)
ok("arayuz.SIFRE ortam bos iken None", arayuz.SIFRE is None)

# Ortam degiskeni verilince OKUNUYOR mu? Ayri surecte: modul import'ta okuyor.
import subprocess  # noqa: E402

_ortam = dict(os.environ, GBM_ROOT=str(GECICI),
              ONKO_KULLANICI="deneme-k", ONKO_SIFRE="deneme-s")
_cikti = subprocess.run(
    [sys.executable, "-c",
     "import sys; sys.path[:0]=[sys.argv[1], sys.argv[2]]; import arayuz; "
     "print(arayuz.KULLANICI, arayuz.SIFRE)", str(KOK / "app"), str(KOK / "src")],
    env=_ortam, capture_output=True, text=True, timeout=120)
ok("ONKO_KULLANICI/ONKO_SIFRE verilince okunuyor",
   _cikti.stdout.strip().endswith("deneme-k deneme-s"),
   (_cikti.stdout + _cikti.stderr)[-120:])

# --- 2) Giris ne zaman soruluyor ---------------------------------------
print("\n[2] Giris ne zaman soruluyor")
ok("ikisi de dolu -> giris sorulur", arayuz.giris_gerekli("a", "b") is True)
ok("ikisi de None -> sorulmaz", arayuz.giris_gerekli(None, None) is False)
ok("ikisi de bos -> sorulmaz", arayuz.giris_gerekli("", "") is False)
ok("yalniz kullanici -> sorulmaz (yarimlik main'de reddedilir)",
   arayuz.giris_gerekli("a", None) is False)
ok("yalniz sifre -> sorulmaz (yarimlik main'de reddedilir)",
   arayuz.giris_gerekli(None, "b") is False)

# --- 3) Dogrulama fonksiyonu -------------------------------------------
print("\n[3] Dogrulama")
K_, S_ = "Ali Veli  Deneme", "Gizli Sifre "
dogrula = arayuz.kimlik_fonksiyonu(K_, S_)
ok("harfi harfine giris gecti", dogrula(K_, S_))
ok("cift bosluk tek bosluk yazilsa da gecti", dogrula("Ali Veli Deneme", S_))
ok("sondaki bosluk yazilmasa da gecti", dogrula(K_, S_.strip()))
ok("bastaki/sondaki fazla bosluk gecti",
   dogrula("   " + K_ + "  ", "  " + S_ + "   "))
ok("tumu kucuk harf gecti", dogrula(K_.lower(), S_.lower()))
ok("satir sonu/sekme bosluk sayildi", dogrula(K_.replace(" ", "\t", 1), S_))
ok("yanlis sifre reddedildi", not dogrula(K_, "Gizli"))
ok("yanlis kullanici reddedildi", not dogrula("gbm", S_))
ok("bos giris reddedildi", not dogrula("", ""))
ok("None reddedildi (cokmeden)", not dogrula(None, None))  # type: ignore[arg-type]
ok("sifrenin bir parcasi reddedildi", not dogrula(K_, S_[:5]))
ok("sifreye ek karakter reddedildi", not dogrula(K_, S_ + "x"))
ok("kullanici ve sifre yer degistirince reddedildi", not dogrula(S_, K_))
# Turkce harf + compare_digest tuzagi: str verilirse TypeError atar.
try:
    arayuz.kimlik_fonksiyonu("ÇÖĞÜŞİı", "ÇÖĞÜŞİı")("ÇÖĞÜŞİı", "ÇÖĞÜŞİı")
    ascii_disi_sorunsuz, hata = True, ""
except TypeError as exc:
    ascii_disi_sorunsuz, hata = False, str(exc)
ok("ASCII disi girdi TypeError atmadi", ascii_disi_sorunsuz, hata)

# --- 4) Giris sayfasi notu ---------------------------------------------
print("\n[4] Giris sayfasi notu")
not_k = arayuz.GIRIS_NOTU
ok("not bos degil", bool(not_k.strip()))
ok("not kullanici adi/sifre icermiyor",
   K_ not in not_k and S_.strip() not in not_k)

# --- 5) Konsol ciktisi SIFREYI YAZMIYOR ---------------------------------
print("\n[5] Konsol ciktisi")
import io  # noqa: E402
import contextlib  # noqa: E402

tampon = io.StringIO()
with contextlib.redirect_stdout(tampon):
    arayuz.giris_yazdir("kullanici-ornek", "cok-gizli-parola-123")
cikti = tampon.getvalue()
ok("konsol kullanici adini yazdi", "kullanici-ornek" in cikti)
ok("konsol SIFREYI YAZMADI", "cok-gizli-parola-123" not in cikti, cikti[-80:])
tampon = io.StringIO()
with contextlib.redirect_stdout(tampon):
    arayuz.giris_yazdir("yalniz-kullanici")        # sifre parametresi yok
ok("sifresiz cagri da calisiyor", "yalniz-kullanici" in tampon.getvalue())

# --- 5b) Kaynak: yarim bilgi reddi + sifresiz uyari ---------------------
kaynak = (KOK / "app" / "arayuz.py").read_text(encoding="utf-8")
ok("yarim bilgi sunucuyu BASLATMIYOR (sys.exit)",
   "Giris bilgisi YARIM" in kaynak and
   "bool(args.kullanici) != bool(args.sifre)" in kaynak)
ok("sifresiz ve disariya acikken uyari var",
   "giris sifresi YOK ve arayuz disariya aciliyor" in kaynak)
ok("giris yalnizca iki bilgi de doluysa kuruluyor",
   "giris_gerekli(args.kullanici, args.sifre)" in kaynak)

# --- 5c) BASLAT.py -------------------------------------------------------
# A38: uc baslatici tek dosyada birlesti (A9 kapandi). Giris mantigi artik
# BASLAT.py icinde; eski uc dosya yalnizca ise devrediyor.
print("\n[5c] Tek baslatici (BASLAT.py)")
baslatici = (KOK / "BASLAT.py").read_text(encoding="utf-8")
ok("baslatici arayuz.KULLANICI/SIFRE'yi arayuz'dan okuyor",
   "arayuz.KULLANICI" in baslatici and "arayuz.SIFRE" in baslatici)
ok("baslatici girisi giris_gerekli ile sartli kuruyor",
   "arayuz.giris_gerekli(" in baslatici)
# Sifresiz yolda auth KESINLIKLE None olmali: giris_gerekli False donerken
# bos bir kullanici/sifre ciftini Gradio'ya vermek, kimsenin giremedigi bir
# sayfa uretirdi. Degisken adina degil, verilen degere bakiyoruz.
ok("baslatici sifresiz yolda auth=None veriyor",
   "if giris else None" in baslatici or "if _giris else None" in baslatici)
ok("baslatici yarim bilgide duruyor",
   "Giris bilgisi yarim" in baslatici)
ok("baslatici sifresiz oldugunu ekrana yaziyor", "Giris sifresi YOK" in baslatici)
ok("eski sabit 'gbm' kullanici adi kalmadi",
   'auth=("gbm"' not in baslatici and "auth=('gbm'" not in baslatici)
ok("rastgele sifre uretimi yok", "token_urlsafe" not in baslatici)
ok("import arayuz, yazdirmadan ONCE geliyor",
   baslatici.index("import arayuz") < baslatici.index("arayuz.giris_yazdir"))
ok("arayuz.py'de eski varsayilan 'gbm' kalmadi", 'default="gbm"' not in kaynak)
ok("auth_message launch'a veriliyor", "auth_message=" in kaynak)

# --- 6) Butonlar AŞAMA 7'yi (statik yayin) kapsiyor mu ----------------
# REGRESYON: tus_tam/tus_duman/tus_devam listeleri [0..6] diye SABIT
# yaziliydi. Asama 7 run_all.py'ye ve sonuc sekmesine eklenmisti ama
# butonlara eklenmemisti; "TUM TARAMAYI BASLAT" site/ klasorunu hic
# uretmiyordu. Listeler artik IY.ASAMA_ADLARI'ndan turetilmeli.
print("\n[6] Buton planlari AŞAMA 7'yi kapsiyor")
import is_yoneticisi as IY  # noqa: E402

ok("TUM_ASAMALAR ASAMA_ADLARI'ndan turetiliyor",
   arayuz.TUM_ASAMALAR == sorted(IY.ASAMA_ADLARI),
   str(arayuz.TUM_ASAMALAR))
ok("AŞAMA 7 buton planinda var", 7 in arayuz.TUM_ASAMALAR)
ok("SON_ASAMA son asama numarasi",
   arayuz.SON_ASAMA == max(IY.ASAMA_ADLARI), str(arayuz.SON_ASAMA))

# _baslat'i yakalayarak her tusun GERCEKTEN hangi plani gonderdigine bakilir.
kayit: list = []
kipler: list = []
bilimler: list = []
_gercek_baslat = arayuz._baslat
arayuz._baslat = lambda asamalar, smoke=False, kip="hizli", bilimsel=None: (
    kayit.append((list(asamalar), smoke)) or kipler.append(kip)
    or bilimler.append(bilimsel) or "")
try:
    arayuz.tus_tam()
    ok("tus_tam tum asamalari gonderdi (7 dahil)",
       kayit[-1] == (sorted(IY.ASAMA_ADLARI), False), str(kayit[-1]))
    arayuz.tus_duman()
    ok("tus_duman duman modunda tum asamalari gonderdi (7 dahil)",
       kayit[-1] == (sorted(IY.ASAMA_ADLARI), True), str(kayit[-1]))

    _gercek_devam = IY.IsYoneticisi.devam_asamasi
    IY.IsYoneticisi.devam_asamasi = staticmethod(lambda: 7)  # type: ignore[assignment]
    try:
        arayuz.tus_devam()
        ok("tus_devam 7'den devam edebiliyor", kayit[-1] == ([7], False),
           str(kayit[-1]))
    finally:
        IY.IsYoneticisi.devam_asamasi = _gercek_devam  # type: ignore[assignment]

    IY.IsYoneticisi.devam_asamasi = staticmethod(lambda: 5)  # type: ignore[assignment]
    try:
        arayuz.tus_devam()
        ok("tus_devam 5'ten sonunu kapsiyor", kayit[-1] == ([5, 6, 7], False),
           str(kayit[-1]))
    finally:
        IY.IsYoneticisi.devam_asamasi = _gercek_devam  # type: ignore[assignment]

    # YERLESTIRME KIPI dort tusun HEPSINDEN gecmeli. Biri atlanirsa o tus
    # kullanicinin secimini sessizce yok sayar ve "Tam" diyen biri
    # butceli kosar -- ekranda hicbir hata gorunmez.
    # ILK argument @alanli'nin yuttugu CALISMA ALANI ANAHTARI, kip ikinci
    # sirada. Gradio girdileri de boyle: [alan_durum, kip_sec].
    arayuz.tus_tam(None, "tam")
    ok("tus_tam kipi gecirdi", kipler[-1] == "tam", str(kipler[-1]))
    arayuz.tus_duman(None, "tam")
    ok("tus_duman kipi gecirdi", kipler[-1] == "tam", str(kipler[-1]))
    arayuz.tus_devam(None, "tam")
    ok("tus_devam kipi gecirdi", kipler[-1] == "tam", str(kipler[-1]))
    arayuz.tus_secili(None, ["1 - veri"], "tam")
    ok("tus_secili kipi gecirdi", kipler[-1] == "tam", str(kipler[-1]))
    arayuz.tus_tam()
    ok("kip verilmezse varsayilan HIZLI", kipler[-1] == "hizli",
       str(kipler[-1]))

    # BILIMSEL AYARLAR da dort tusun HEPSINDEN gecmeli (A18 fark 8).
    # Kipte oldugu gibi: biri atlanirsa kullanicinin oynattigi kaydirici
    # sessizce yok sayilir ve ekranda hicbir hata gorunmez.
    # Sira: [alan_durum, kip, bbb_esik, sadece_kural, yeniden_egit,
    #        top_n, konformersiz, vina_sure]
    _ornek = (0.7, True, False, 12, False, 900)
    _bekle = dict(zip(arayuz.BILIMSEL_SIRA, _ornek))
    arayuz.tus_tam(None, "hizli", *_ornek)
    ok("tus_tam bilimsel ayarlari gecirdi", bilimler[-1] == _bekle,
       str(bilimler[-1]))
    arayuz.tus_duman(None, "hizli", *_ornek)
    ok("tus_duman bilimsel ayarlari gecirdi", bilimler[-1] == _bekle,
       str(bilimler[-1]))
    arayuz.tus_devam(None, "hizli", *_ornek)
    ok("tus_devam bilimsel ayarlari gecirdi", bilimler[-1] == _bekle,
       str(bilimler[-1]))
    arayuz.tus_secili(None, ["1 - veri"], "hizli", *_ornek)
    ok("tus_secili bilimsel ayarlari gecirdi", bilimler[-1] == _bekle,
       str(bilimler[-1]))
    arayuz.tus_tam()
    ok("ayar verilmezse bilimsel sozluk BOS (varsayilan davranis)",
       bilimler[-1] == {}, str(bilimler[-1]))
finally:
    arayuz._baslat = _gercek_baslat

# --- 7) Bilimsel ayarlar -> asamaya ozel bayrak (A18 fark 8) ----------
# EN ONEMLI DENETIM: hicbir seye dokunmayan kullanicinin komutu ESKISIYLE
# BIREBIR AYNI kalmali. Ayni degeri "varsayilan" diye tekrar gondermek
# zararsiz gorunur ama davranisi degistirebilir (argparse varsayilani ile
# acikca verilen deger ayni kod yolundan gecmez) ve gunluge yanlis bir
# "kullanici bunu degistirdi" satiri dusurur.
print("\n[7] Bilimsel ayarlar bayraga cevriliyor")
_bos_ek, _bos_ozet = arayuz.bilimsel_bayraklar()
ok("hicbir ayar degismediyse HIC bayrak yok", _bos_ek == {}, str(_bos_ek))
ok("hicbir ayar degismediyse ozet de bos", _bos_ozet == [], str(_bos_ozet))
_v = arayuz.BILIMSEL_VARSAYILAN
_ayni, _ = arayuz.bilimsel_bayraklar(
    bbb_esik=_v["bbb_esik"], sadece_kural=False, yeniden_egit=False,
    top_n=0, konformersiz=False, vina_sure=0)
ok("varsayilan degerler ACIKCA verilse de bayrak uretmiyor", _ayni == {},
   str(_ayni))

_ek, _ozet = arayuz.bilimsel_bayraklar(bbb_esik=0.75)
ok("esik AŞAMA 2'ye gidiyor", _ek == {2: ["--prob-threshold", "0.75"]},
   str(_ek))
ok("esik degisikligi ozete yaziliyor (sessiz ayar olmaz)",
   len(_ozet) == 1 and "0.75" in _ozet[0], str(_ozet))
ok("aday sayisi AŞAMA 3'e gidiyor",
   arayuz.bilimsel_bayraklar(top_n=12)[0] == {3: ["--top-n", "12"]})
ok("zaman siniri AŞAMA 4'e gidiyor",
   arayuz.bilimsel_bayraklar(vina_sure=900)[0]
   == {4: ["--vina-timeout", "900"]})
ok("kutular AŞAMA 2 ve 3'e dogru dagiliyor",
   arayuz.bilimsel_bayraklar(sadece_kural=True, yeniden_egit=True,
                             konformersiz=True)[0]
   == {2: ["--no-ml-bbb", "--retrain-bbb"], 3: ["--konformersiz-de-sec"]})
# BAYRAKLARIN ASAMASI KARISMAMALI: --prob-threshold AŞAMA 1'e giderse
# pipeline ilk adimda "unrecognized arguments" ile coker.
_hepsi, _hepsi_ozet = arayuz.bilimsel_bayraklar(
    bbb_esik=0.6, sadece_kural=True, yeniden_egit=True,
    top_n=7, konformersiz=True, vina_sure=1200)
ok("hicbir bayrak AŞAMA 1'e ya da 5-7'ye sizmiyor",
   set(_hepsi) == {2, 3, 4}, str(sorted(_hepsi)))
ok("degistirilen her ayar ozette tek tek yaziyor", len(_hepsi_ozet) == 6,
   str(len(_hepsi_ozet)))
# Bos alan / None: Gradio bos bir sayi kutusunu None gonderir.
ok("bos (None) deger varsayilan sayiliyor, cokmuyor",
   arayuz.bilimsel_bayraklar(bbb_esik=None, top_n=None,
                             vina_sure=None)[0] == {})
ok("metin olarak gelen sayi da calisiyor",
   arayuz.bilimsel_bayraklar(top_n="15")[0] == {3: ["--top-n", "15"]})
for _bozuk in ({"bbb_esik": 1.5}, {"bbb_esik": -0.2},
               {"top_n": -3}, {"vina_sure": -1}):
    _atti = False
    try:
        arayuz.bilimsel_bayraklar(**_bozuk)
    except ValueError:
        _atti = True
    ok(f"gecersiz deger reddedildi: {_bozuk}", _atti,
       "kosu baslamadan durmali; yoksa alt surec alakasiz bir hata verir")
# Gecersiz ayarla basilan buton KOSU BASLATMAMALI.
_cagrildi = []
_ger = arayuz.YON
arayuz.YON = lambda: _cagrildi.append(1)          # type: ignore[assignment]
try:
    _m = arayuz._baslat([1], bilimsel={"bbb_esik": 2.0})
finally:
    arayuz.YON = _ger                              # type: ignore[assignment]
ok("gecersiz ayarda kosu HIC baslatilmiyor", not _cagrildi, str(_cagrildi))
ok("gecersiz ayarda sebep kullaniciya yaziliyor",
   "Bilimsel ayar gecersiz" in _m, _m)

# DEGISTI (A33): eskiden buyuk buton "TUM TARAMAYI BASLAT (asama 0→7)"
# yaziyordu ve bu denetim araligin KAYNAKTAN turedigini olcuyordu.
# A33 asama numaralarini ana akistan kaldirdi: buton artik yalnizca
# "TARAMAYI BASLAT". Denetim de buna gore degisti — olculen sey artik
# numaranin ana butonda OLMAMASI.
_buton_satiri = [s for s in kaynak.splitlines() if "TARAMAYI BASLAT" in s]
ok("ana baslatma butonu var", bool(_buton_satiri), str(_buton_satiri))
ok("ana baslatma butonunda asama numarasi YOK",
   all("asama" not in s.lower() for s in _buton_satiri),
   str(_buton_satiri))
# Numaralar silinmedi, yer degistirdi: sade adlar tablosu her asamayi
# karsilamali, yoksa ekranda "Adim 5" gibi ciplak numara gorunur.
ok("her asamanin sade bir adi var",
   set(arayuz.SADE_ADIMLAR) >= set(arayuz.IY.ASAMA_ADLARI),
   str(sorted(set(arayuz.IY.ASAMA_ADLARI) - set(arayuz.SADE_ADIMLAR))))
ok("her sade adimin gerekcesi de yazili",
   all(len(v) == 2 and v[1].strip() for v in arayuz.SADE_ADIMLAR.values()))
# A33 adim 3: basmadan once okunan kutu BOS olamaz ve kapiyi yazmali.
_ne = arayuz.ne_olacak_metni()
ok("'ne olacak?' kutusu kapiyi yaziyor", "kapi" in _ne.lower(), _ne[:120])
ok("'ne olacak?' kutusu ilk indirmeyi yaziyor",
   "gigabayt" in _ne.lower(), _ne[:120])
ok("'ne olacak?' kutusu eleme yapmayan olcumleri de yaziyor",
   "eleme yapmaz" in _ne.lower())
ok("NASIL tablosunda AŞAMA 7 satiri var", "| **7** |" in kaynak)
ok("sinirlar bolumu site/index.html'i anlatiyor",
   "site/index.html" in kaynak)

# ===========================================================================
print("\n" + "=" * 70)
print(f"GECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
import shutil  # noqa: E402

shutil.rmtree(GECICI, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
