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
_gercek_baslat = arayuz._baslat
arayuz._baslat = lambda asamalar, smoke=False, kip="hizli": (
    kayit.append((list(asamalar), smoke)) or kipler.append(kip) or "")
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
finally:
    arayuz._baslat = _gercek_baslat

ok("buton etiketi asama araligini kaynaktan yaziyor",
   "TUM_ASAMALAR[0]" in kaynak and "SON_ASAMA" in kaynak)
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
