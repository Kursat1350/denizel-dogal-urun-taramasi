"""
is_yoneticisi.py — pipeline'i arka planda kosturan ve ciktisini ayristiran katman.

NEDEN AYRI BIR DOSYA: arayuzun (Gradio) hicbir is mantigi tasimamasi gerekiyor.
Burasi gradio OLMADAN da import edilip test edilebilir; testler gercek bir alt
surec baslatip ciktisini ayristirmayi dogrular.

Tasarim kararlari:
  * Durum SUNUCU TARAFINDA tutulur, tarayici oturumunda degil. Kullanici sayfayi
    kapatsa, yenilese ya da baska bir bilgisayardan baglansa da kosu devam eder
    ve ayni durumu gorur. 4 saatlik bir docking kosusunda bu sart.
  * Her CALISMA ALANI'nin kendi yoneticisi var (bkz. app/alanlar.py). Alan =
    kendi GBM_ROOT'u olan klasor. ESKIDEN modul duzeyinde TEK bir YONETICI
    vardi: iki arastirmaci ayni siteye girdiginde biri digerinin sonuclarinin
    uzerine yazardi ve ikisi de ayni "Sonuclar" sekmesini gorurdu.
  * Es zamanli kosu sayisi SINIRLI ama istek REDDEDILMEZ: sinir dolu ise istek
    KUYRUGA alinir ve sirasi soylenir. Eskiden ikinci kullaniciya "zaten bir
    kosu suruyor" denip istek dusurulurdu; kullanici elle beklemek ve tekrar
    denemek zorundaydi. Sinirin sebebi donanim: Vina tum cekirdekleri kullanir,
    es zamanli iki kosu ikisini de yavaslatir. Varsayilan 1; GBM_ES_ZAMANLI
    ortam degiskeniyle degistirilir.
  * Ilerleme UYDURULMAZ. Yuzde yalnizca pipeline'in kendi bastigi "n/toplam"
    satirlarindan okunur; o satir yoksa yuzde gosterilmez.
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Deque, Dict, List, Optional, Tuple

APP_DIR = Path(__file__).resolve().parent
PROJE_KOK = APP_DIR.parent
SRC_DIR = PROJE_KOK / "src"
sys.path.insert(0, str(SRC_DIR))

import config  # noqa: E402  (src/config.py — tek ayar kaynagi)

# ---------------------------------------------------------------------------
# Asama tanimlari (run_all.py ile birebir ayni numaralar)
# ---------------------------------------------------------------------------
ASAMA_ADLARI: Dict[int, str] = {
    0: "Kurulum ve ortam dogrulama",
    1: "Veri hazirlama (ChEMBL + CMNPD)",
    2: "BBB / ADMET on elemesi",
    3: "Derin ogrenme taramasi (D-MPNN)",
    4: "Docking (AutoDock Vina)",
    5: "Yeniden skorlama (GNINA + PLIP)",
    6: "Konsensus siralama",
    7: "Statik yayin (site/)",
}
ASAMA_OZET_ADI: Dict[int, str] = {
    0: "00_setup", 1: "01_data_prep", 2: "02_bbb_admet", 3: "03_dl_screening",
    4: "04_docking", 5: "05_rescoring", 6: "06_consensus_ranking",
    7: "07_yayinla",
}
# Kaba sure agirliklari — SADECE "ne kadar kaldi" tahmini icin, bilimsel bir
# anlami yok. Gercek olcumler Colab T4 (2 vCPU) kosusundan alindi.
ASAMA_AGIRLIK: Dict[int, float] = {
    0: 6.0, 1: 10.0, 2: 20.0, 3: 8.0, 4: 180.0, 5: 25.0, 6: 1.0, 7: 0.5,
}

# ---------------------------------------------------------------------------
# Cikti ayristirma kaliplari — hepsi pipeline'in GERCEKTEN bastigi satirlar
# ---------------------------------------------------------------------------
# run_all.py:  "# ASAMA 4: 04_docking.py"
RE_ASAMA = re.compile(r"^#\s*ASAMA\s+(\d+)\s*:\s*(\S+)")
# common.step():  "--- 2) Ligand hazirligi ------"
RE_ADIM = re.compile(r"^---\s+(.+?)\s+-{3,}\s*$")
# common.check():  "    > redocking RMSD (A)        : 1.480  [OK]"
RE_DENETIM = re.compile(r"^\s{2,}>\s(.+?)\s*:\s(.*?)\s*(?:\[(OK|DIKKAT)\])?\s*$")
# tqdm (ascii=True):  "Ligand hazirligi:  45%|#####   | 64/143 [00:30<00:40, ...]"
RE_TQDM = re.compile(r"^\s*(?P<etiket>[^|:]+?):\s*(?P<yuzde>\d+)%\|[^|]*\|\s*"
                     r"(?P<n>\d+)/(?P<toplam>\d+)")
# 04_docking.dock_all():  "    [  12/144] CMNPD12345   -9.14 kcal/mol   87 s ..."
RE_DOCK = re.compile(r"^\s*\[\s*(?P<n>\d+)\s*/\s*(?P<toplam>\d+)\]\s+(?P<id>\S+)\s*(?P<kalan>.*)$")
# common.warn() ve run_all hata satirlari
RE_UYARI = re.compile(r"(^\s*!!|UYARI|\[DIKKAT\])")
# common.write_summary():  "[ozet] /content/.../logs/04_docking_summary.json"
RE_OZET = re.compile(r"^\[ozet\]\s+(.+\.json)\s*$")


def _oldur(surec: subprocess.Popen) -> str:
    """Alt sureci ve ONUN cocuklarini oldur.

    run_all.py her asamayi kendi alt sureci olarak baslatir, Vina da onun
    altinda kosar. Yalnizca run_all'i oldurmek Vina'yi hayatta birakir ve
    cekirdekleri mesgul etmeye devam eder; bu yuzden SUREC AGACI oldurulur.
    """
    if surec.poll() is not None:
        return "surec zaten bitmis"
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(surec.pid)],
                           capture_output=True, timeout=30)
        else:
            os.killpg(os.getpgid(surec.pid), signal.SIGTERM)
            try:
                surec.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(surec.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError) as exc:
        return f"oldurme hatasi: {exc}"
    try:
        surec.wait(timeout=15)
    except subprocess.TimeoutExpired:
        return "surec sinyale yanit vermedi"
    return "durduruldu"


# ---------------------------------------------------------------------------
# Kuyruk
# ---------------------------------------------------------------------------
# NEDEN KUYRUK: sinir donanim kaynakli (Vina tum cekirdekleri kullanir), ama
# sinirin bedelini kullaniciya "reddedildin" diye odetmek gereksiz. Istek
# siraya girer, sirasi soylenir, yeri bosalinca kendiliginden baslar.
ES_ZAMANLI_SINIR = max(1, int((config.ortam_oku("ES_ZAMANLI") or "1").strip()
                              or 1))


def etkin_kullanici_sayisi(kendisi: Any = None) -> int:
    """Su an kosan + kuyrukta bekleyen CALISMA ALANI sayisi.

    `kendisi` listede yoksa (henuz kuyruga girmemis) o da sayilir: butce
    hesabi "benim de dahil oldugum kalabaliga" gore yapilmali.
    """
    etkin = etkin_yoneticiler()
    n = len(etkin)
    if kendisi is not None and kendisi not in etkin:
        n += 1
    return max(1, n)


@dataclass
class Istek:
    """Kuyruktaki bir kosu. KOMUT VE ORTAM BURADA DONDURULUR.

    Neden: istek kuyruga girdiginde cagiran kullanicinin alani config'e
    baglidir (bkz. alanlar.alan_baglami), ama kuyruktan CIKTIGINDA config
    pekala BASKA bir kullanicinin alanina bakiyor olabilir. Komut, ortam ve
    gunluk yolu o yuzden kuyruga girerken hesaplanip burada saklanir; kosu
    baslarken global durumdan hicbir sey okunmaz.
    """
    yonetici: Any
    komut: List[str] = field(default_factory=list)
    ortam: Dict[str, str] = field(default_factory=dict)
    log_yolu: Optional[Path] = None
    kok: Optional[Path] = None
    asamalar: List[int] = field(default_factory=list)
    zaman: float = 0.0
    butce: int = 0              # bu kosuma dusen yerlestirme sayisi (0 = sinirsiz)
    aktif_kullanici: int = 1
    tam: bool = False           # butceden feragat: hepsi yerlestirilsin


class Kuyruk:
    """Tum alanlar icin ortak bekleme sirasi (FIFO).

    KILIT SIRASI — her yerde once Kuyruk._kilit, SONRA IsYoneticisi._kilit.
    Tersi kilitlenme uretir, bu yuzden IsYoneticisi kendi kilidini tutarken
    buranin hicbir metodunu cagirmaz.
    """

    def __init__(self, sinir: int = ES_ZAMANLI_SINIR) -> None:
        self.sinir = max(1, int(sinir))
        self._kilit = threading.Lock()
        self._bekleyen: List[Istek] = []
        self._kosanlar: List[Any] = []
        self._bekci: Optional[threading.Thread] = None

    def _aktif_kilitli(self) -> List[Any]:
        """Hala kosan yoneticiler. Sayac tutmak yerine GERCEK duruma bakilir:
        cokmus bir kosu sayaci sizdirip kuyrugu sonsuza kilitleyemesin."""
        self._kosanlar = [y for y in self._kosanlar if y.calisiyor()]
        return self._kosanlar

    def ekle(self, istek: Istek) -> int:
        """Istegi siraya koy ve mumkunse hemen baslat.

        Doner: 0 = hemen basladi, n >= 1 = kuyrukta n. sirada.
        """
        with self._kilit:
            self._bekleyen.append(istek)
            self._dagit_kilitli()
            if self._bekleyen:
                self._bekci_baslat_kilitli()
            for i, b in enumerate(self._bekleyen, start=1):
                if b.yonetici is istek.yonetici:
                    return i
            return 0

    def cikar(self, yonetici: Any) -> bool:
        """Bekleyen istegi iptal et. Doner: iptal edildi mi."""
        with self._kilit:
            once = len(self._bekleyen)
            self._bekleyen = [b for b in self._bekleyen
                              if b.yonetici is not yonetici]
            return len(self._bekleyen) != once

    def sira(self, yonetici: Any) -> int:
        """Kacinci sirada bekliyor? 0 = kuyrukta degil."""
        with self._kilit:
            for i, b in enumerate(self._bekleyen, start=1):
                if b.yonetici is yonetici:
                    return i
            return 0

    def bitti(self, yonetici: Any = None) -> None:
        """Bir kosu bitti ya da durduruldu: bosalan yeri siradakine ver."""
        with self._kilit:
            self._dagit_kilitli()

    def _bekci_baslat_kilitli(self) -> None:
        """Bekleyen istek varken calisan tek bir dagitici iplik kur.

        NEDEN AYRI IPLIK — dagitimi yalnizca "kosu bitti" olayina baglamak
        YETMIYOR. Kosu bittiginde haber veren cagri (_oku'nun finally'si)
        okuyucu iplik HENUZ yasarken geliyor; o anda calisiyor() drenaj
        payi yuzunden hala True, yani yer bos gorunmuyor. Tek haberci
        bu olsa kuyruktaki istek SONSUZA kadar beklerdi: hicbir hata
        cikmaz, kullanici sadece sirasinin hic gelmedigini gorurdu.
        """
        if self._bekci is not None and self._bekci.is_alive():
            return
        self._bekci = threading.Thread(target=self._bekci_dongu, daemon=True)
        self._bekci.start()

    def _bekci_dongu(self) -> None:
        while True:
            time.sleep(0.4)
            with self._kilit:
                if not self._bekleyen:
                    self._bekci = None
                    return
                self._dagit_kilitli()

    def _secilebilir_kilitli(self, aktif_sayi: int) -> Optional[int]:
        """Simdi baslatilabilecek ilk istegin indeksi; yoksa None.

        TAM kipli istek butceden feragat ettigi icin sunucunun TAMAMINI
        ister. Bedeli baskasina degil KENDISINE yikilsin diye iki kosulu
        var: hicbir kosu surmuyor olmali VE kuyrukta normal kipli bekleyen
        olmamali. Yani tam kip herkese yol verir, karsiliginda hic kisinti
        gormez.

        "normal bekleyen yok" kosulu `len(self._bekleyen) == 1` degil,
        cunku o zaman iki tam kipli istek birbirini SONSUZA kilitlerdi:
        ikisi de "kuyrukta baska biri var" diye bekler, kimse baslamazdi.
        Boyle yazilinca tam kipliler kendi aralarinda FIFO kosar.
        """
        normal_bekleyen = any(not b.tam for b in self._bekleyen)
        for i, istek in enumerate(self._bekleyen):
            if not istek.tam:
                return i
            if aktif_sayi == 0 and not normal_bekleyen:
                return i
        return None

    def _dagit_kilitli(self) -> None:
        while self._bekleyen:
            aktif = len(self._aktif_kilitli())
            if aktif >= self.sinir:
                return
            i = self._secilebilir_kilitli(aktif)
            if i is None:
                return          # bekleyen var ama hicbiri simdi uygun degil
            istek = self._bekleyen.pop(i)
            if istek.yonetici._gercekten_baslat(istek):
                self._kosanlar.append(istek.yonetici)
            # Baslatilamadiysa (ornek: surec acilamadi) istek dusurulur ve
            # siradakine gecilir; yoksa bozuk bir istek kuyrugu tikardi.

    def durum(self) -> Dict[str, int]:
        with self._kilit:
            return {"sinir": self.sinir, "kosan": len(self._aktif_kilitli()),
                    "bekleyen": len(self._bekleyen),
                    "bekleyen_tam": sum(1 for b in self._bekleyen if b.tam)}


KUYRUK = Kuyruk()


class IsYoneticisi:
    """Tek bir pipeline kosusunu baslatir, izler ve durdurur."""

    # Surec cikis koduyla bittikten sonra, cikti okuyucu ipligine borudaki
    # son satirlari yazmasi icin taninan sure. Bu kadar beklendikten sonra
    # iplik hala yasiyorsa (ornek: cikti borusunu tutmaya devam eden bir
    # torun surec) kosu bitmis sayilir, yoksa arayuz sonsuza kadar
    # "suruyor" gorunurdu.
    DRENAJ_SINIRI = 10.0

    def __init__(self, kok: Optional[Path] = None,
                 ortam_ek: Optional[Dict[str, str]] = None,
                 log_satir_siniri: int = 5000) -> None:
        # kok: bu yoneticinin alt sureclerine verilecek GBM_ROOT. None ise
        # config'in o anki koku kullanilir (tek kullanicilik eski davranis ve
        # testler icin). ortam_ek: paylasilan GBM_BIN gibi ek degiskenler.
        self.kok: Optional[Path] = Path(kok) if kok else None
        self._ortam_ek: Dict[str, str] = dict(ortam_ek or {})
        self._kilit = threading.RLock()
        self._surec: Optional[subprocess.Popen] = None
        self._iplik: Optional[threading.Thread] = None
        self._satirlar: Deque[str] = deque(maxlen=log_satir_siniri)
        self._denetimler: Deque[Tuple[str, str, Optional[bool]]] = deque(maxlen=400)
        self._uyarilar: Deque[str] = deque(maxlen=200)
        self._sifirla()

    # -- ic durum ----------------------------------------------------------
    def _sifirla(self) -> None:
        self._satirlar.clear()
        self._denetimler.clear()
        self._uyarilar.clear()
        self._komut: List[str] = []
        self._plan: List[int] = []
        self._asama: Optional[int] = None
        self._adim: str = ""
        self._alt: Optional[Dict[str, Any]] = None
        self._baslama: Optional[float] = None
        self._bitis: Optional[float] = None
        self._rc: Optional[int] = None
        self._cikis_t: Optional[float] = None
        self._son_satir: str = ""
        self._son_satir_t: float = time.time()
        self._durduruldu: bool = False
        self._log_yolu: Optional[Path] = None
        self._biten_asamalar: List[int] = []
        self._kuyrukta: bool = False
        self._kuyruga_giris: Optional[float] = None
        self._butce: int = 0
        self._aktif_kullanici: int = 1
        self._tam: bool = False

    # -- kosu baslatma -----------------------------------------------------
    def baslat(self, asamalar: List[int], smoke: bool = False,
               ek: Optional[List[str]] = None,
               hedef: Optional[str] = None,
               tam: bool = False,
               asama_ek: Optional[Dict[int, List[str]]] = None,
               yan_hedefler: Optional[List[str]] = None,
               ) -> Tuple[bool, str]:
        """Secilen asamalari KUYRUGA al. Donen: (kabul_edildi_mi, mesaj).

        `hedef` verilmezse o anki aktif hedef (config.HEDEF) kullanilir. Alt
        surece HEM --hedef bayragi HEM GBM_HEDEF ortam degiskeni gecirilir:
        biri eksik kalirsa asamalar sessizce BASKA bir proteinin klasorune
        yazar.

        `yan_hedefler` (A49): YAN ETKI olarak isaretlenecek hedefler.
          None -> kullanici secmedi; projenin varsayilani (config.YAN_HEDEFLER)
                  isler, yani davranis DEGISMEZ.
          []   -> kullanici yan hedef taramasi istemiyor; asama 6'ya
                  `--yan-hedef-yok` gecirilir.
          dolu -> alt surece GBM_YAN_HEDEF olarak gecirilir. Ortam
                  degiskeni kullaniliyor cunku config.yan_hedefler() zaten
                  oradan okuyor; ayri bir bayrak eklemek ayni ayari iki
                  yerden okutmak olurdu.

        BU METOT SURECI BASLATMAZ. Komutu, ortami ve gunluk yolunu hesaplar
        (bunlar cagiranin alanina baglidir, bkz. Istek) ve istegi kuyruga
        koyar. Yer varsa kuyruk ayni cagri icinde baslatir; yoksa istek
        bekler ve sirasi mesajda bildirilir.
        """
        # BUTCE, kendi kilidimizi almadan ONCE hesaplaniyor:
        # etkin_yoneticiler() diger yoneticilerin durum()'unu cagiriyor, o da
        # Kuyruk kilidini aliyor. Kilit sirasi her yerde Kuyruk ->
        # IsYoneticisi; burada kendi kilidimizi tutarken sorsaydik ters
        # siraya dusup kilitlenebilirdik.
        aktif = etkin_kullanici_sayisi(self)
        # TAM kip butceyi tamamen kaldirir (0 = sinirsiz). Bunun karsiligi
        # kuyrukta en arkaya dusmektir, bkz. Kuyruk._secilebilir_kilitli.
        butce = 0 if tam else int(config.kullanici_butcesi(aktif))

        with self._kilit:
            if self.calisiyor():
                return False, ("Bu calisma alaninda zaten bir kosu suruyor. "
                               "Once DURDUR'a bas ya da bitmesini bekle.")
            if self._kuyrukta:
                return False, ("Bu calisma alaninin istegi kuyrukta bekliyor. "
                               "Iptal etmek icin DURDUR'a bas.")
            if not asamalar:
                return False, "Hicbir asama secilmedi."
            gecersiz = sorted(set(asamalar) - set(ASAMA_ADLARI))
            if gecersiz:
                return False, f"Gecersiz asama: {gecersiz}"

            self._sifirla()
            asamalar = sorted(set(asamalar))
            self._plan = asamalar

            hedef_istek = hedef or config.HEDEF.kaynak_istek()
            # run_all.py --only ile ardisik olmayan secimler de kosulabilir.
            komut = [sys.executable, "-u", str(SRC_DIR / "run_all.py"),
                     "--only", *[str(a) for a in asamalar],
                     "--hedef", hedef_istek]
            if smoke:
                komut.append("--smoke")
            if ek:
                komut += ["--extra", " ".join(ek)]
            # Arayuzdeki bilimsel ayarlar. `--extra` DEGIL: o bayraklari her
            # asamaya ekler ve `--prob-threshold` gibi tek asamaya ait bir
            # bayrak AŞAMA 1'i `unrecognized arguments` ile dusururdu.
            # A49: "yan hedef istemiyorum" secimi asama 6'nin bayragi.
            # asama_ek KOPYALANIYOR: cagiranin sozlugune yazmak, ayni
            # sozlugu tekrar kullanan bir sonraki kosuya bayragi sizdirirdi.
            if yan_hedefler is not None and not yan_hedefler:
                asama_ek = {no: list(b) for no, b in (asama_ek or {}).items()}
                asama_ek.setdefault(6, [])
                if "--yan-hedef-yok" not in asama_ek[6]:
                    asama_ek[6].append("--yan-hedef-yok")
            for no in sorted(asama_ek or {}):
                bayraklar = [str(b) for b in (asama_ek or {})[no] if str(b)]
                if bayraklar:
                    komut += ["--asama-ek", f"{int(no)}:" + " ".join(bayraklar)]
            self._komut = komut

            kok = self.kok or Path(config.PROJECT_ROOT)
            config.ensure_dirs()
            log_dizin = config.LOG_DIR / "arayuz"
            log_dizin.mkdir(parents=True, exist_ok=True)
            self._log_yolu = log_dizin / time.strftime("kosu_%Y%m%d_%H%M%S.log")

            # PYTHONIOENCODING + encoding="utf-8": pipeline'in ciktisi Turkce
            # karakter doludur. Windows'ta borunun iki ucu da yerel kod
            # sayfasini (cp1252) kullandigi icin "—" karakteri "â€" olarak
            # gorunuyordu; tarayicida bu metin okunamiyordu. Iki tarafi da
            # UTF-8'e sabitliyoruz, cozulemeyen bayt icin errors="replace".
            ortam = dict(os.environ, PYTHONUNBUFFERED="1",
                         PYTHONIOENCODING="utf-8",
                         GBM_ROOT=str(kok),
                         GBM_HEDEF=hedef_istek,
                         GBM_BUTCE=str(butce))
            # A49: secim varsa alt surece gecir. Secim YOKSA degisken
            # ELLENMIYOR: os.environ'dan gelen bir deger varsa (operator
            # yolu) onu silmek, operatorun ayarini sessizce iptal ederdi.
            if yan_hedefler:
                ortam["GBM_YAN_HEDEF"] = ",".join(yan_hedefler)
            ortam.update(self._ortam_ek)
            self._butce = butce
            self._aktif_kullanici = aktif
            self._tam = bool(tam)
            istek = Istek(yonetici=self, komut=komut, ortam=ortam,
                          log_yolu=self._log_yolu, kok=kok,
                          asamalar=list(asamalar), zaman=time.time(),
                          butce=butce, aktif_kullanici=aktif, tam=bool(tam))
            self._kuyrukta = True
            self._kuyruga_giris = istek.zaman

        # Kilit BIRAKILDI: kilit sirasi her yerde Kuyruk -> IsYoneticisi.
        yer = KUYRUK.ekle(istek)
        etiketler = ", ".join(str(a) for a in asamalar)
        duman = " (duman testi)" if smoke else ""
        butce_not = ""
        if tam:
            butce_not = (" **Tam kip:** butce uygulanmadi, ligandlarinin "
                         "hepsi yerlestirilecek. Karsiligi bekleme: "
                         "kuyruga giren her istek senden ONCE kosar, bu "
                         "kosu ancak sunucu bosaldiginda baslar.")
        elif butce:
            butce_not = (f" Su an **{aktif}** calisma alani etkin; bu kosuma "
                         f"**{butce}** yerlestirme hakki dustu. Ligandin "
                         f"bundan coksa en iyileri yerlestirilir ve kacinin "
                         f"disarida kaldigi gunlukte SAYIYLA yazar; "
                         f"molekullerin silinmez.")
        if yer == 0:
            return True, (f"Kosu basladi — asama {etiketler}{duman}. "
                          f"Gunluk: {istek.log_yolu.name}.{butce_not}")
        return True, (f"Kuyruga alindi — asama {etiketler}{duman}. "
                      f"Sirada **{yer}.** istek sensin; su an "
                      f"{KUYRUK.sinir} kosu es zamanli yapiliyor. Sayfayi "
                      f"kapatabilirsin, sira gelince kendiliginden baslar."
                      + butce_not)

    def _gercekten_baslat(self, istek: Istek) -> bool:
        """Kuyruk cagirir: sureci simdi baslat. Doner: basladi mi.

        GLOBAL DURUMDAN HICBIR SEY OKUNMAZ — komut, ortam ve gunluk yolu
        istegin icinde donmus haldedir (bkz. Istek). Aksi halde kuyruktan
        cikan kosu, o anda config'e bagli olan BASKA kullanicinin klasorune
        yazabilirdi.
        """
        with self._kilit:
            self._kuyrukta = False
            kw: Dict[str, Any] = {}
            if os.name == "nt":
                kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
            else:
                # Kendi surec grubu: durdurma butonu Vina'ya kadar inebilsin.
                kw["start_new_session"] = True
            try:
                self._surec = subprocess.Popen(
                    istek.komut, stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True, bufsize=1,
                    encoding="utf-8", errors="replace",
                    cwd=str(istek.kok), env=istek.ortam, **kw)
            except OSError as exc:
                self._satirlar.append(f"[arayuz] surec baslatilamadi: {exc}")
                self._uyarilar.append(f"surec baslatilamadi: {exc}")
                self._rc = -1
                self._bitis = time.time()
                return False
            self._log_yolu = istek.log_yolu
            self._baslama = time.time()
            self._iplik = threading.Thread(target=self._oku, daemon=True)
            self._iplik.start()
            return True

    def durdur(self) -> Tuple[bool, str]:
        """Suren kosuyu oldur, ya da KUYRUKTA bekleyen istegi iptal et."""
        with self._kilit:
            kuyrukta = self._kuyrukta
            surec = self._surec
        if kuyrukta:
            KUYRUK.cikar(self)
            with self._kilit:
                self._kuyrukta = False
                self._durduruldu = True
            return True, ("Kuyruktaki istek iptal edildi. Hicbir hesap "
                          "baslamamisti, kaybedilen is yok.")
        if surec is None or surec.poll() is not None:
            return False, "Suren bir kosu yok."
        with self._kilit:
            self._durduruldu = True
        sonuc = _oldur(surec)
        # Bosalan yeri siradakine ver. Kilit DISINDA: Kuyruk -> IsYoneticisi.
        KUYRUK.bitti(self)
        return True, (f"Kosu {sonuc}. Tamamlanmis is kaybolmadi: AŞAMA 4'teki "
                      f"pozlar onbellekte, ayni asamayi yeniden baslattiginda "
                      f"kaldigi yerden devam eder.")

    def calisiyor(self) -> bool:
        """Kosu suruyor mu — CIKTISI TAMAMEN OKUNANA KADAR 'suruyor' sayilir.

        Eskiden yalnizca surecin cikip cikmadigina bakiliyordu. Surec cikis
        kodunu verdikten sonra okuyucu iplik borudaki son satirlari henuz
        yazmamis olabiliyor; o aralikta arayuz "bitti" diyor ama gunluk
        YARIM, rc ise None goruntuluyordu. Daha kotusu: baslat() bu
        fonksiyona guvendigi icin eski kosunun ipligi hala yazarken yeni bir
        kosu baslatilabiliyor, iki kosunun ciktilari ic ice giriyordu.
        """
        s = self._surec
        if s is None:
            return False
        if s.poll() is None:
            return True
        ip = self._iplik
        if ip is None or not ip.is_alive():
            return False
        simdi = time.time()
        if self._cikis_t is None:
            self._cikis_t = simdi
        return (simdi - self._cikis_t) < self.DRENAJ_SINIRI

    # -- cikti okuma ve ayristirma ----------------------------------------
    def _oku(self) -> None:
        surec = self._surec
        assert surec is not None and surec.stdout is not None
        dosya = None
        try:
            if self._log_yolu is not None:
                dosya = open(self._log_yolu, "w", encoding="utf-8", errors="replace")
            for satir in surec.stdout:
                satir = satir.rstrip("\n")
                if dosya is not None:
                    dosya.write(satir + "\n")
                    dosya.flush()
                with self._kilit:
                    self._satirlar.append(satir)
                    self._ayristir(satir)
        except Exception as exc:  # noqa: BLE001
            with self._kilit:
                self._satirlar.append(f"[arayuz] cikti okunamadi: {exc}")
        finally:
            if dosya is not None:
                dosya.close()
            rc = surec.wait()
            with self._kilit:
                self._rc = rc
                self._bitis = time.time()
                self._alt = None
        # Kosu bitti: bosalan yeri kuyruktaki ilk istege ver. KILIT DISINDA
        # cagriliyor -- kilit sirasi her yerde Kuyruk -> IsYoneticisi olmali.
        KUYRUK.bitti(self)

    def _ayristir(self, satir: str) -> None:
        """Satirdan durum cikar. Sirasi onemli: en ozgul kalip once denenir."""
        duz = satir.strip()
        if duz:
            self._son_satir = duz
            self._son_satir_t = time.time()

        m = RE_ASAMA.match(duz)
        if m:
            yeni = int(m.group(1))
            if self._asama is not None and self._asama != yeni:
                self._biten_asamalar.append(self._asama)
            self._asama = yeni
            self._adim = ""
            self._alt = None
            return

        m = RE_ADIM.match(duz)
        if m:
            self._adim = m.group(1)
            self._alt = None
            return

        m = RE_DOCK.match(satir)
        if m:
            self._alt = {"etiket": "docking", "n": int(m.group("n")),
                         "toplam": int(m.group("toplam")),
                         "ayrinti": f"{m.group('id')} {m.group('kalan')}".strip()}
            return

        m = RE_TQDM.match(satir)
        if m:
            self._alt = {"etiket": m.group("etiket").strip(),
                         "n": int(m.group("n")), "toplam": int(m.group("toplam")),
                         "ayrinti": ""}
            return

        m = RE_OZET.match(duz)
        if m:
            return

        m = RE_DENETIM.match(satir)
        if m:
            etiket, deger, isaret = m.group(1), m.group(2), m.group(3)
            ok: Optional[bool] = None
            if isaret == "OK":
                ok = True
            elif isaret == "DIKKAT":
                ok = False
            self._denetimler.append((etiket.strip(), deger.strip(), ok))
            if ok is False:
                self._uyarilar.append(f"{etiket.strip()}: {deger.strip()}")
            return

        if RE_UYARI.search(satir):
            self._uyarilar.append(duz[:300])

    # -- durum okuma -------------------------------------------------------
    def durum(self) -> Dict[str, Any]:
        # Kuyruk kilidi ONCE alinip birakilir; kendi kilidimizi tutarken
        # Kuyruk'a dokunmak kilitlenme uretir (bkz. Kuyruk docstring).
        sira = KUYRUK.sira(self)
        kuyruk_durum = KUYRUK.durum()
        with self._kilit:
            calisiyor = self.calisiyor()
            gecen = (time.time() - self._baslama) if self._baslama else 0.0
            if not calisiyor and self._baslama and self._bitis:
                gecen = self._bitis - self._baslama
            return {
                "calisiyor": calisiyor,
                "plan": list(self._plan),
                "asama": self._asama,
                "asama_adi": ASAMA_ADLARI.get(self._asama or -1, ""),
                "adim": self._adim,
                "alt": dict(self._alt) if self._alt else None,
                "gecen_s": gecen,
                "kalan_tahmin_s": self._kalan_tahmin(gecen),
                "rc": self._rc,
                "durduruldu": self._durduruldu,
                "son_satir": self._son_satir,
                "sessizlik_s": time.time() - self._son_satir_t if calisiyor else 0.0,
                "denetimler": list(self._denetimler),
                "uyarilar": list(self._uyarilar),
                "komut": list(self._komut),
                "log_yolu": str(self._log_yolu) if self._log_yolu else "",
                "baslatildi_mi": self._baslama is not None,
                "kuyrukta": bool(self._kuyrukta),
                "sira": sira,
                "bekleyen_s": (time.time() - self._kuyruga_giris
                               if self._kuyrukta and self._kuyruga_giris
                               else 0.0),
                "kuyruk": kuyruk_durum,
                "butce": int(self._butce),
                "aktif_kullanici": int(self._aktif_kullanici),
                "tam": bool(self._tam),
                "kok": str(self.kok) if self.kok else "",
            }

    def _kalan_tahmin(self, gecen: float) -> Optional[float]:
        """Kalan sure KABA tahmini.

        Yalnizca suren asamanin kendi n/toplam orani ve asama agirliklari
        kullanilir. Hicbir alt ilerleme satiri gelmediyse None doner — bos bir
        sayi uydurmaktan iyidir.
        """
        if not self.calisiyor() or self._asama is None or not self._plan:
            return None
        toplam_agirlik = sum(ASAMA_AGIRLIK.get(a, 10.0) for a in self._plan)
        biten_agirlik = sum(ASAMA_AGIRLIK.get(a, 10.0) for a in self._plan
                            if a < self._asama)
        suren = ASAMA_AGIRLIK.get(self._asama, 10.0)
        oran = 0.0
        if self._alt and self._alt.get("toplam"):
            oran = min(1.0, self._alt["n"] / max(1, self._alt["toplam"]))
        ilerleme = (biten_agirlik + suren * oran) / max(toplam_agirlik, 1e-9)
        if ilerleme <= 0.02:
            return None
        return max(0.0, gecen / ilerleme - gecen)

    def log_metni(self, son_n: int = 400) -> str:
        with self._kilit:
            if not self._satirlar:
                return "(henuz cikti yok)"
            return "\n".join(list(self._satirlar)[-son_n:])

    # -- disk uzerinden asama durumu (kosu olmasa da calisir) --------------
    @staticmethod
    def biten_asamalar_diskten() -> Dict[int, Optional[float]]:
        """logs/NN_*_summary.json dosyalarindan hangi asamanin bittigini oku.

        Donen: {asama_no: ozet_dosyasinin_zamani} — dosya yoksa anahtar yok.
        Bu sayede sunucu yeniden baslasa bile "nereden devam edeyim" sorusuna
        dogru cevap verilir.
        """
        out: Dict[int, Optional[float]] = {}
        for no, ad in ASAMA_OZET_ADI.items():
            p = config.LOG_DIR / f"{ad}_summary.json"
            if p.exists():
                try:
                    out[no] = p.stat().st_mtime
                except OSError:
                    out[no] = None
        return out

    @classmethod
    def devam_asamasi(cls) -> int:
        """Kaldigi yerden devam icin ilk EKSIK asama.

        DÜZELTME: aralik `range(1, 7)` olarak SABIT yaziliydi, yani AŞAMA 7
        (statik yayin) eklendikten sonra bile "devam et" hicbir zaman 7'ye
        ulasmiyor, hepsi bittiginde 6'yi tekrarliyordu. Aralik artik
        ASAMA_ADLARI'ndan turetiliyor (AŞAMA 0 kurulum oldugu icin disarida).
        """
        biten = cls.biten_asamalar_diskten()
        sira = [n for n in sorted(ASAMA_ADLARI) if n >= 1]
        for no in sira:
            if no not in biten:
                return no
        return sira[-1]   # hepsi bitmis: son asamayi tekrarlamak zararsiz


# ---------------------------------------------------------------------------
# Alan basina yonetici deposu
# ---------------------------------------------------------------------------
# ESKIDEN burada tek bir satir vardi: YONETICI = IsYoneticisi(). Modul duzeyinde
# TEK ornek demek, siteye giren HERKESIN ayni kosuyu ve ayni durumu paylasmasi
# demekti. Artik her calisma alaninin kendi yoneticisi var; durum yine SUNUCU
# tarafinda tutuldugu icin ayni alana iki tarayicidan baglanan kisi ayni
# kosuyu gorur (sayfayi kapatmak kosuyu durdurmaz).
_DEPO: Dict[str, "IsYoneticisi"] = {}
_DEPO_KILIT = threading.Lock()


def yonetici_al(kok: Optional[Path],
                ortam_ek: Optional[Dict[str, str]] = None) -> "IsYoneticisi":
    """Bu kok (calisma alani) icin yoneticiyi getir; yoksa olustur."""
    if kok is None:
        return YONETICI
    anahtar = str(Path(kok))
    with _DEPO_KILIT:
        y = _DEPO.get(anahtar)
        if y is None:
            y = IsYoneticisi(kok=Path(kok), ortam_ek=ortam_ek)
            _DEPO[anahtar] = y
        return y


def yonetici_sayisi() -> int:
    """Kac calisma alani icin yonetici acilmis (arayuzde gosterilir)."""
    with _DEPO_KILIT:
        return len(_DEPO)


def etkin_yoneticiler() -> List["IsYoneticisi"]:
    """Su an kosan ya da kuyrukta bekleyen yoneticiler."""
    with _DEPO_KILIT:
        hepsi = list(_DEPO.values())
    return [y for y in hepsi if y.calisiyor() or y.durum()["kuyrukta"]]


# Geriye donuk: kok verilmeyen (tek kullanicilik) eski davranis ve testler.
YONETICI = IsYoneticisi()
