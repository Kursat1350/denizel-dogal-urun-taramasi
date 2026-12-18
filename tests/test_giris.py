#!/usr/bin/env python3
"""
Giris bilgilerinin testi (app/arayuz.py).

Burada GERCEK modul import edilir (gradio dahil) ve gercek dogrulama
fonksiyonu cagrilir. Test edilenler:
  * iki sabit kullanicinin yazdigi gibi mi (cift bosluk / son bosluk dahil)
  * harfi harfine giris geciyor mu
  * bosluk ve harf buyuklugu toleransi calisiyor mu
  * yanlis / eksik / parcali giris reddediliyor mu
  * compare_digest Turkce harflerde TypeError atmiyor mu
  * giris sayfasindaki not sifreyi SIZDIRMIYOR mu
  * ARAYUZ_BASLAT.py bilgileri kopyalamiyor, arayuz'dan okuyor mu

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
sys.path.insert(0, str(KOK / "app"))
sys.path.insert(0, str(KOK / "src"))

import arayuz  # noqa: E402

# --- 1) Sabitler kullanicinin yazdigi gibi mi -------------------------
BEKLENEN_K = ("Biyoinformatik Uzmanı murat ülker tarafından bilgisayarımda ve "
              "neurolinkimde  yapılacak tüm mining ve benzeri işlemlerini "
              "kabul ediyorum.")
BEKLENEN_S = "Hatay soslu zurna dürümden sonra bilime yapılan en büyük ayıp "

print("\n[1] Sabitler")
ok("kullanici adi harfi harfine ayni", arayuz.KULLANICI == BEKLENEN_K,
   f"{len(arayuz.KULLANICI)} karakter")
ok("sifre harfi harfine ayni", arayuz.SIFRE == BEKLENEN_S,
   f"{len(arayuz.SIFRE)} karakter")
ok("kullanici adindaki cift bosluk korundu",
   "neurolinkimde  yapılacak" in arayuz.KULLANICI)
ok("sifrenin sonundaki bosluk korundu", arayuz.SIFRE.endswith(" "))

# --- 2) Dogrulama ------------------------------------------------------
print("\n[2] Dogrulama")
dogrula = arayuz.kimlik_fonksiyonu(arayuz.KULLANICI, arayuz.SIFRE)

ok("harfi harfine giris gecti", dogrula(BEKLENEN_K, BEKLENEN_S))
ok("cift bosluk tek bosluk yazilsa da gecti",
   dogrula(BEKLENEN_K.replace("neurolinkimde  ", "neurolinkimde "), BEKLENEN_S))
ok("sondaki bosluk yazilmasa da gecti", dogrula(BEKLENEN_K, BEKLENEN_S.strip()))
ok("bastaki/sondaki fazla bosluk gecti",
   dogrula("   " + BEKLENEN_K + "  ", "  " + BEKLENEN_S + "   "))
ok("tumu kucuk harf gecti",
   dogrula(BEKLENEN_K.lower(), BEKLENEN_S.lower()))
ok("satir sonu/sekme bosluk sayildi",
   dogrula(BEKLENEN_K.replace(" ", "\t", 1), BEKLENEN_S))

ok("yanlis sifre reddedildi", not dogrula(BEKLENEN_K, "Hatay soslu zurna"))
ok("yanlis kullanici reddedildi", not dogrula("gbm", BEKLENEN_S))
ok("bos giris reddedildi", not dogrula("", ""))
ok("None reddedildi (cokmeden)", not dogrula(None, None))  # type: ignore[arg-type]
ok("sifrenin bir parcasi reddedildi",
   not dogrula(BEKLENEN_K, BEKLENEN_S[:20]))
ok("sifreye ek karakter reddedildi",
   not dogrula(BEKLENEN_K, BEKLENEN_S + "x"))
ok("kullanici ve sifre yer degistirince reddedildi",
   not dogrula(BEKLENEN_S, BEKLENEN_K))
ok("ortadaki harf degisince reddedildi",
   not dogrula(BEKLENEN_K, BEKLENEN_S.replace("zurna", "zurnaa")))
ok("noktasi eksik kullanici reddedildi",
   not dogrula(BEKLENEN_K.rstrip("."), BEKLENEN_S))

# Turkce harf + compare_digest tuzagi: str verilirse TypeError atar.
try:
    dogrula("ÇÖĞÜŞİı", "ÇÖĞÜŞİı")
    ascii_disi_sorunsuz = True
    hata = ""
except TypeError as exc:
    ascii_disi_sorunsuz = False
    hata = str(exc)
ok("ASCII disi girdi TypeError atmadi", ascii_disi_sorunsuz, hata)

# Ozel bayrakla verilen bilgiler de ayni mantikla dogrulanmali.
ozel = arayuz.kimlik_fonksiyonu("ali", "veli")
ok("--kullanici/--sifre ile verilen bilgi calisiyor", ozel("ali", "veli"))
ok("ozel bilgide varsayilan reddedildi", not ozel(BEKLENEN_K, BEKLENEN_S))
ok("ozel bilgide harf buyuklugu onemsiz", ozel("ALI", "VELI"))

# --- 3) Giris sayfasi notu sifre sizdirmiyor ---------------------------
print("\n[3] Giris sayfasi notu")
not_k = arayuz.GIRIS_NOTU
ok("not bos degil", bool(not_k.strip()))
ok("not sifreyi icermiyor", BEKLENEN_S.strip() not in not_k)
ok("not kullanici adini icermiyor", BEKLENEN_K not in not_k)
ok("not 'zurna' gibi bir parcayi da icermiyor", "zurna" not in not_k.lower())
ok("not kopyala-yapistir diyor", "yapıştır" in not_k or "yapistir" in not_k)

# --- 4) Konsol ciktisi -------------------------------------------------
print("\n[4] Konsol ciktisi")
import io  # noqa: E402
import contextlib  # noqa: E402

tampon = io.StringIO()
with contextlib.redirect_stdout(tampon):
    arayuz.giris_yazdir(arayuz.KULLANICI, arayuz.SIFRE)
cikti = tampon.getvalue()
ok("konsol kullanici adini yazdi", BEKLENEN_K in cikti)
ok("konsol sifreyi yazdi", BEKLENEN_S in cikti)
ok("gorunmeyen bosluk koseli parantezle belirtildi",
   f"[{BEKLENEN_S}]" in cikti)

# --- 5) ARAYUZ_BASLAT.py bilgileri kopyalamiyor ------------------------
print("\n[5] Colab baslaticisi")
baslatici = (KOK / "ARAYUZ_BASLAT.py").read_text(encoding="utf-8")
ok("baslatici sifreyi kopyalamiyor", BEKLENEN_S not in baslatici)
ok("baslatici kullanici adini kopyalamiyor", BEKLENEN_K not in baslatici)
ok("baslatici arayuz.KULLANICI kullaniyor", "arayuz.KULLANICI" in baslatici)
ok("baslatici arayuz.SIFRE kullaniyor", "arayuz.SIFRE" in baslatici)
ok("baslatici dogrulama fonksiyonunu veriyor",
   "arayuz.kimlik_fonksiyonu(" in baslatici)
ok("eski sabit 'gbm' kullanici adi kalmadi",
   'auth=("gbm"' not in baslatici and "auth=('gbm'" not in baslatici)
ok("rastgele sifre uretimi kaldirildi", "token_urlsafe" not in baslatici)
ok("import arayuz, yazdirmadan ONCE geliyor",
   baslatici.index("import arayuz") < baslatici.index("arayuz.giris_yazdir"))

kaynak = (KOK / "app" / "arayuz.py").read_text(encoding="utf-8")
ok("arayuz.py'de eski varsayilan 'gbm' kalmadi",
   'default="gbm"' not in kaynak)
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
