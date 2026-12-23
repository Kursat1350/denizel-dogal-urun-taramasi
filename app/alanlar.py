#!/usr/bin/env python3
"""
alanlar.py — COK KULLANICILI calisma alanlari.

NEDEN BU DOSYA VAR
------------------
Arayuz basta TEK kullanicilik bir kumanda paneli olarak yazilmisti:
  * tek bir IsYoneticisi ornegi, sunucu capinda tek kosu,
  * tek bir GBM_ROOT, yani TEK sonuc klasoru.
Iki arastirmaci ayni siteye girdiginde bunun iki sessiz sonucu vardi:
  1. B'nin kosusu A'nin sonuclarinin UZERINE yazardi,
  2. herkes herkesin verisini "Sonuclar" sekmesinde gorurdu.
Hicbir uyari cikmazdi; tablolar dolu gorunurdu, sadece BASKASININ verisiyle.

COZUM: her tarayiciya bir "calisma alani" (alan) verilir. Alan = kendi
GBM_ROOT'u olan bir klasor. Ligandlar, ara dosyalar, sonuclar, gunlukler
alanin icinde kalir. Paylasilan tek sey `bin/` (vina/gnina ikilileri) —
kullaniciya gore degismez ve GNINA 1.9 GB'tir.

KIMLIK: hesap yok, veritabani yok. Alan anahtari 16 haneli onaltilik bir
dizge; tarayicida (localStorage) saklanir, boylece sayfa kapanip acilsa da
ayni alana donulur. Anahtari yazip baska bir bilgisayardan yapistiran kisi
de ayni alana doner — tasarim boyle, cunku bu arac bir ekip araci degil,
"ligandini birak, sonucunu al" araci. Anahtar bir SIR degildir: anahtari
bilen alanin icerigini gorur. Siteyi tanimadiginiz kisilere acacaksaniz
bunun yeterli olmadigini bilerek acin (bkz. ARAYUZ.md).

GUVENLIK: anahtar DOSYA YOLUNA giriyor. Bu yuzden anahtar_temizle() katı bir
beyaz liste uygular (yalnizca [0-9a-f], 8-64 hane). "..", "/", "\\" ya da
surucu harfi iceren bir anahtar REDDEDILIR; aksi halde anahtar kutusuna
"../../.." yazan biri sunucudaki herhangi bir klasoru okutabilirdi.
"""

from __future__ import annotations

import json
import re
import secrets
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, List, Optional

import config

# ---------------------------------------------------------------------------
# Sunucunun KENDI koku: alanlar bunun altina acilir, bin/ burada paylasilir.
# Import aninda bir kez yakalanir; config.PROJECT_ROOT daha sonra
# alan_baglami() tarafindan surekli degistirilecegi icin sonradan okunamaz.
# ---------------------------------------------------------------------------
SUNUCU_KOK: Path = Path(config.PROJECT_ROOT)
ALANLAR_DIZIN: Path = SUNUCU_KOK / "alanlar"
PAYLASILAN_BIN: Path = SUNUCU_KOK / "bin"

# HEDEFE BAGLI ONBELLEK de PAYLASILIR (bkz. src/onbellek.py). Ayni hedefle
# calisan alanlarin ChEMBL indirmesini, BBB egitimini, chemprop egitimini ve
# yapi hazirligini TEKRAR TEKRAR yapmasinin anlami yok; bu isler kullanicinin
# bilesiklerinden bagimsiz. Alan basina degil SUNUCU KOKUNDE duruyor.
PAYLASILAN_ONBELLEK: Path = SUNUCU_KOK / "onbellek"

# Yeni bir alanin baslangic hedefi: sunucunun acilista secili hedefi. Import
# aninda yakalanir, cunku config.HEDEF daha sonra her istekte alan_baglami
# tarafindan degistirilecek.
VARSAYILAN_HEDEF_ISTEK: str = config.HEDEF.kaynak_istek()

# Kunyeye ne siklikta dokunulacak. Arayuz durumu 2 saniyede bir yeniliyor;
# her yenilemede kunye yazmak alan basina saniyede yarim disk yazmasi demek.
DOKUNMA_ARALIGI = 300.0

ANAHTAR_HANE = 16                                  # secrets.token_hex(8)
RE_ANAHTAR = re.compile(r"^[0-9a-f]{8,64}$")
KUNYE_ADI = "alan.json"


def anahtar_uret() -> str:
    """Yeni alan anahtari. token_hex: tahmin edilemez, dosya adi guvenli."""
    return secrets.token_hex(ANAHTAR_HANE // 2)


def anahtar_temizle(ham: Optional[str]) -> Optional[str]:
    """Kullanicidan gelen anahtari dogrula. Gecersizse None.

    Bosluklar atilir, buyuk harf kucultulur. Bunun otesinde HICBIR duzeltme
    yapilmaz: beyaz listeye uymayan anahtar sessizce "duzeltilmez", reddedilir
    (bkz. modul basligindaki guvenlik notu).
    """
    if not ham:
        return None
    a = str(ham).strip().lower().replace(" ", "")
    return a if RE_ANAHTAR.match(a) else None


@dataclass(frozen=True)
class Alan:
    """Bir calisma alani: anahtar + kendi GBM_ROOT'u."""
    anahtar: str
    kok: Path

    @property
    def kunye_yolu(self) -> Path:
        return self.kok / KUNYE_ADI

    def kunye(self) -> dict:
        try:
            return json.loads(self.kunye_yolu.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def olusturma_zamani(self) -> Optional[float]:
        t = self.kunye().get("olusturuldu")
        return float(t) if isinstance(t, (int, float)) else None

    def hedef_istek(self) -> str:
        """Bu alanin HEDEF proteini (`--hedef` degeri).

        NEDEN ALAN BASINA: config.HEDEF bir modul degiskeni, yani sunucu
        capinda tekti. A kullanicisi hedefi VEGFR2 yapinca B kullanicisinin
        sayfasi da VEGFR2'ye gecer, B'nin kosusu baska bir proteinin
        klasorune yazardi; ekranda hicbir sey bozuk gorunmezdi. Hedef artik
        alanin kunyesinde durur.
        """
        h = self.kunye().get("hedef")
        return str(h) if h else VARSAYILAN_HEDEF_ISTEK

    def hedef_ayarla(self, istek: str) -> None:
        self._kunye_yaz({"hedef": str(istek)})

    def yan_hedefler(self) -> Optional[List[str]]:
        """Bu alanin YAN ETKI hedefleri; secim yapilmadiysa None (A49).

        None ile bos liste AYNI SEY DEGIL:
          None      -> kullanici secmedi, projenin varsayilani kullanilir
                       (`config.YAN_HEDEFLER`, yani ache + maob).
          []        -> kullanici "yan hedef taramasi ISTEMIYORUM" dedi;
                       asama 6'ya `--yan-hedef-yok` gecirilir.
        Ikisi `config.yan_hedefler()` seviyesinde ayirt EDILEMEZ: orada bos
        ortam degiskeni varsayilana duser. O yuzden ayrim burada, kunyede
        tutuluyor.

        NEDEN ALAN BASINA (hedefin kendisiyle ayni gerekce, A27): yan hedef
        listesi modul duzeyinde ya da ortam degiskeninde tutulsaydi bir
        arastirmacinin secimi sunucudaki herkesin secimi olurdu.
        """
        y = self.kunye().get("yan_hedefler")
        if y is None:
            return None
        if not isinstance(y, list):
            # Bozuk kunye SESSIZCE "secim yok" sayilmaz: varsayilana donmek
            # kullanicinin secimini yok saymak olurdu ama bozuk veriyle
            # kosmak daha kotu. Varsayilana donuyoruz ve bunu kunyeden
            # silerek bir daha okunmasini engelliyoruz.
            self._kunye_yaz({"yan_hedefler": None})
            return None
        return [str(h) for h in y if str(h).strip()]

    def yan_hedefler_ayarla(self, liste: Optional[List[str]]) -> None:
        """Secimi yaz. `None` = secimi kaldir (projenin varsayilanina don)."""
        if liste is None:
            self._kunye_yaz({"yan_hedefler": None})
            return
        temiz: List[str] = []
        for h in liste:
            h = str(h).strip()
            if h and h not in temiz:          # tekrar eden secim bir kez
                temiz.append(h)
        self._kunye_yaz({"yan_hedefler": temiz})

    def dokun(self, zorla: bool = False) -> None:
        """Son kullanim zamanini guncelle (eski alanlari temizleyebilmek icin).

        `zorla` degilse DOKUNMA_ARALIGI'ndan once tekrar yazilmaz: canli
        yenileme 2 saniyede bir cagiriyor.
        """
        if not zorla:
            son = self.kunye().get("son_kullanim")
            if isinstance(son, (int, float)) and \
                    time.time() - float(son) < DOKUNMA_ARALIGI:
                return
        self._kunye_yaz({})

    def _kunye_yaz(self, ek: dict) -> None:
        k = self.kunye()
        k.update(ek)
        k["son_kullanim"] = time.time()
        k.setdefault("anahtar", self.anahtar)
        k.setdefault("olusturuldu", time.time())
        try:
            self.kunye_yolu.parent.mkdir(parents=True, exist_ok=True)
            self.kunye_yolu.write_text(
                json.dumps(k, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass            # kunye yazilamadi: alan yine calisir, sadece
                            # "ne zaman kullanildi" bilinmez. Kosuyu bu
                            # yuzden reddetmek yanlis olur.


# ---------------------------------------------------------------------------
# Tarayici sirri
# ---------------------------------------------------------------------------
SIR_DOSYASI: Path = ALANLAR_DIZIN / ".tarayici_siri"


def tarayici_siri() -> str:
    """gr.BrowserState'in localStorage'daki degeri sifrelerken kullandigi anahtar.

    SABIT OLMAK ZORUNDA. Gradio bu anahtari vermezsen SUNUCU HER BASLADIGINDA
    rastgele uretiyor; o zaman eski deger cozulemez, bos sayilir ve kullaniciya
    YENI (bos) bir alan acilir. Yani sunucunun her yeniden baslamasi
    kullanicinin calisma alanini -- saatler suren kosusunun sonuclarini --
    GORUNMEZ yapardi. Veri silinmez, ama kullanici onu bir daha hic bulamaz.
    Bu hata yazilirken bir kez yasandi ve ancak sunucuyu yeniden baslatip
    sayfayi acarak goruldu (bkz. DEVAM.md).

    Sir dosyasi silinirse herkes anahtarini kaybeder (alanlar diskte durur,
    anahtari elle yapistiran yine ulasir). Depoya girmez: alanlar/ gitignore'da.
    """
    try:
        mevcut = SIR_DOSYASI.read_text(encoding="utf-8").strip()
        if len(mevcut) >= 16:
            return mevcut
    except OSError:
        pass
    sir = secrets.token_urlsafe(32)
    try:
        ALANLAR_DIZIN.mkdir(parents=True, exist_ok=True)
        SIR_DOSYASI.write_text(sir, encoding="utf-8")
        try:
            SIR_DOSYASI.chmod(0o600)        # Windows'ta etkisiz; zararsiz
        except OSError:
            pass
    except OSError:
        # Yazilamadi: sir bu kosuma ozel kalir. Sessizce gecmiyoruz, cunku
        # sonucu "kullanicilar her yeniden baslatmada alanini kaybeder".
        print("!! UYARI: tarayici sirri yazilamadi "
              f"({SIR_DOSYASI}). Sunucu yeniden baslayinca kullanicilar "
              f"alan anahtarlarini kaybeder; anahtarlarini elle "
              f"yapistirmalari gerekir.")
    return sir


# ---------------------------------------------------------------------------
# TEK SAHIPLI KIP: ayni kisi, baska cihaz
#
# KUSUR (20 Aralik 2026, Arat bildirdi): "ayni drive hesabini kullanan
# farkli cihazlardan giris yaparken ayni oturuma baglanmiyor."
#
# Sebebi tasarimin kendisiydi. Alan anahtari TARAYICIDA (localStorage)
# duruyor; baska bir cihazda o anahtar yok, dolayisiyla kullaniciya
# bos bir YENI alan aciliyordu. Sonuclar Drive'da, yani ayni diskte
# duruyordu -- ama kullanici onlara ulasamiyordu: ekranda hicbir sey
# bozuk gorunmuyor, sadece butun isi yok olmus gibi duruyordu.
#
# Ayrim su: Drive'a yazan bir kurulum TEK KISIYE aittir. Oraya
# "sonuclarimi kaydet" diyen kisi, Drive'inin sahibidir. Boyle bir
# kurulumda herkese ayri alan vermek yanlis: ayni kisinin ikinci
# cihazini yabanci sayiyor. Gecici kipte ise sunucu paylasimli olabilir
# ve alanlarin ayri durmasi DOGRUDUR (A18'in butun sebebi bu).
#
# O yuzden bu kip OTOMATIK degil KOKE BAGLI: sonuclar Drive'in icine
# yaziliyorsa acik, degilse kapali. Elle de ayarlanabilir:
# ONKO_TEK_ALAN=1 acar, ONKO_TEK_ALAN=0 kapatir.
# ---------------------------------------------------------------------------
KAPALI_DEGERLER = {"0", "hayir", "hayır", "kapali", "kapalı", "false", "no",
                   "off"}


def drive_kokunde_mi(kok: Optional[Path] = None) -> bool:
    yol = str(kok if kok is not None else SUNUCU_KOK).replace("\\", "/").lower()
    return "/content/drive/" in yol or "/drive/mydrive/" in yol


def tek_alan_kipi() -> bool:
    """Bu kurulumda herkes AYNI calisma alanina mi dusmeli?"""
    elle = config.ortam_oku("TEK_ALAN")
    if elle is not None and str(elle).strip() != "":
        return str(elle).strip().lower() not in KAPALI_DEGERLER
    return drive_kokunde_mi()


def ortak_alan() -> Optional[str]:
    """Tek sahipli kipte dusulecek alanin anahtari.

    EN SON KULLANILAN alan secilir, cunku kullanicinin aradigi sey
    birakmis oldugu istir. Hic alan yoksa None doner ve cagiran yeni bir
    tane acar.
    """
    mevcut = alan_listesi()
    return mevcut[0].anahtar if mevcut else None


def alan_yolu(anahtar: str) -> Path:
    """Anahtarin klasoru. Gecersiz anahtarda ValueError (yol KURULMAZ)."""
    temiz = anahtar_temizle(anahtar)
    if temiz is None:
        raise ValueError(f"gecersiz alan anahtari: {anahtar!r}")
    return ALANLAR_DIZIN / temiz


def alan_ac(anahtar: Optional[str] = None) -> tuple:
    """Alani al ya da yoktan olustur. Doner: (Alan, yeni_mi).

    Gecersiz ya da bos anahtar verilirse YENI bir anahtar uretilir; hata
    atilmaz. Neden: tarayicisinda henuz anahtar olmayan ilk ziyaretci de,
    anahtarini yanlis yapistiran kisi de calisan bir alan gormeli.
    """
    temiz = anahtar_temizle(anahtar)
    if temiz is None and tek_alan_kipi():
        # Ayni kisinin ikinci cihazi: anahtari yok ama isi burada duruyor.
        temiz = ortak_alan()
    yeni = temiz is None
    if temiz is None:
        temiz = anahtar_uret()
    kok = ALANLAR_DIZIN / temiz
    yeni = yeni or not kok.exists()
    kok.mkdir(parents=True, exist_ok=True)
    alan = Alan(anahtar=temiz, kok=kok)
    alan.dokun(zorla=yeni)
    return alan, yeni


def alan_listesi() -> List[Alan]:
    """Diskteki tum alanlar — en son kullanilan basta (yonetim/temizlik icin)."""
    if not ALANLAR_DIZIN.is_dir():
        return []
    bulunan = []
    for p in ALANLAR_DIZIN.iterdir():
        if not p.is_dir():
            continue
        if anahtar_temizle(p.name) != p.name:
            continue        # elle acilmis, anahtar bicimine uymayan klasor
        bulunan.append(Alan(anahtar=p.name, kok=p))
    bulunan.sort(key=lambda a: a.kunye().get("son_kullanim", 0.0), reverse=True)
    return bulunan


# ---------------------------------------------------------------------------
# config'i alana baglamak
#
# config bir MODUL ve yollari modul degiskeni olarak tutuyor; app/sonuclar.py
# bu degiskenleri 45'ten fazla yerde okuyor. Her okuma yolunu parametreye
# cevirmek yerine, okuma SIRASINDA config'in koku alana cekiliyor.
#
# Bu global durumu degistirdigi icin TEK bir kilit altinda yapilmali: iki
# istek araya girerse A kullanicisi B'nin sonuclarini gorurdu ve bu
# EKRANDA fark edilmezdi. Okumalar milisaniye surdugu icin kilidin
# maliyeti yok; kosular ayri alt surecler oldugu icin kilitten etkilenmez.
# ---------------------------------------------------------------------------
_KILIT = threading.RLock()


@contextmanager
def alan_baglami(alan: Alan, olustur: bool = True) -> Iterator[Alan]:
    """`with alan_baglami(alan):` icinde config bu alanin koku VE hedefine bakar.

    `olustur=False`: klasorleri acmaz. Canli yenileme saniyede bir kez
    cagriliyor; her seferinde sekiz klasore mkdir atmanin anlami yok.
    """
    with _KILIT:
        onceki_kok = Path(config.PROJECT_ROOT)
        onceki_hedef = config.HEDEF.kaynak_istek()
        # A49: yan hedef secimi de hedefin kendisi gibi alan basina.
        onceki_yan = config.yan_hedef_secimi()
        try:
            config.kok_sec(alan.kok)
            config.yan_hedef_sec(alan.yan_hedefler())
            istek = alan.hedef_istek()
            try:
                config.hedef_sec(istek)
            except Exception:                           # noqa: BLE001
                # Kunyedeki hedef cozulemiyor (ornek: silinmis bir .json).
                # Burada cokmek alani KALICI olarak kullanilamaz yapardi:
                # her istek ayni hatayla duserdi. Varsayilana donup devam
                # ediyoruz; kunye de duzeltiliyor ki uyari tekrarlamasin.
                config.hedef_sec(VARSAYILAN_HEDEF_ISTEK)
                alan.hedef_ayarla(VARSAYILAN_HEDEF_ISTEK)
            if olustur:
                config.ensure_dirs()
            yield alan
        finally:
            # Geri alinmazsa, alan parametresi gecmeyen eski bir cagri
            # SESSIZCE son kullanicinin kokunu okurdu.
            config.kok_sec(onceki_kok)
            config.yan_hedef_sec(onceki_yan)
            try:
                config.hedef_sec(onceki_hedef)
            except Exception:                           # noqa: BLE001
                config.hedef_sec(VARSAYILAN_HEDEF_ISTEK)


def alt_surec_ortami(alan: Alan) -> dict:
    """Alt surece gecirilecek ortam degiskenleri.

    GBM_ROOT alana ait; GBM_BIN ve GBM_ONBELLEK PAYLASILIR. Ikisi de
    sunucu kokunde: binary'ler (GNINA 1.9 GB) ve hedefe bagli hesaplar
    her alan icin yeniden inmesin/uretilmesin.
    """
    # HATA (18 Aralik 2026, uctan uca kosumda bulundu -- A18 fark 7):
    # burada YALNIZCA eski adlar (GBM_*) veriliyordu. Ama `ortam_oku`
    # ONCE yeni ada (ONKO_*) bakiyor. Sunucu `ONKO_ROOT=...` ile
    # baslatilmissa -- ki belgelerin onerdigi yol bu -- alt surec o
    # degiskeni MIRAS ALIYOR ve buradaki GBM_ROOT'u EZIYOR. Sonuc:
    # kullanicinin kosumu kendi calisma alanina degil ORTAK koke
    # yaziyordu; arayuzden yuklenen molekul dosyasi (alanin input/
    # klasorune gidiyor) boru hatti tarafindan HIC bulunamiyordu ve iki
    # kullanicinin kosumu ayni klasoru paylasiyordu.
    #
    # Hicbir sey cokmuyordu; bu yuzden testler de yakalamamisti. Artik
    # YENI adlar da veriliyor ve onceligi onlar aldigi icin alanin koku
    # her zaman kazaniyor. Eski adlar geriye donuk uyum icin duruyor.
    return {"ONKO_ROOT": str(alan.kok), "ONKO_BIN": str(PAYLASILAN_BIN),
            "ONKO_ONBELLEK": str(PAYLASILAN_ONBELLEK),
            "GBM_ROOT": str(alan.kok), "GBM_BIN": str(PAYLASILAN_BIN),
            "GBM_ONBELLEK": str(PAYLASILAN_ONBELLEK)}
