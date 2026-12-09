"""
is_yoneticisi.py — pipeline'i arka planda kosturan ve ciktisini ayristiran katman.

NEDEN AYRI BIR DOSYA: arayuzun (Gradio) hicbir is mantigi tasimamasi gerekiyor.
Burasi gradio OLMADAN da import edilip test edilebilir; testler gercek bir alt
surec baslatip ciktisini ayristirmayi dogrular.

Tasarim kararlari:
  * Durum SUNUCU TARAFINDA tutulur, tarayici oturumunda degil. Kullanici sayfayi
    kapatsa, yenilese ya da baska bir bilgisayardan baglansa da kosu devam eder
    ve ayni durumu gorur. 4 saatlik bir docking kosusunda bu sart.
  * Ayni anda TEK is kosar. Docking 2 cekirdekte zar zor siginiyor; ikinci bir
    kosu ikisini de yavaslatir ve ayni dosyalara yazar.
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


class IsYoneticisi:
    """Tek bir pipeline kosusunu baslatir, izler ve durdurur."""

    # Surec cikis koduyla bittikten sonra, cikti okuyucu ipligine borudaki
    # son satirlari yazmasi icin taninan sure. Bu kadar beklendikten sonra
    # iplik hala yasiyorsa (ornek: cikti borusunu tutmaya devam eden bir
    # torun surec) kosu bitmis sayilir, yoksa arayuz sonsuza kadar
    # "suruyor" gorunurdu.
    DRENAJ_SINIRI = 10.0

    def __init__(self, log_satir_siniri: int = 5000) -> None:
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

    # -- kosu baslatma -----------------------------------------------------
    def baslat(self, asamalar: List[int], smoke: bool = False,
               ek: Optional[List[str]] = None,
               hedef: Optional[str] = None) -> Tuple[bool, str]:
        """Secilen asamalari kos. Donen: (basladi_mi, mesaj).

        `hedef` verilmezse arayuzun o anki aktif hedefi (config.HEDEF)
        kullanilir. Alt surece HEM --hedef bayragi HEM GBM_HEDEF ortam
        degiskeni gecirilir: biri eksik kalirsa asamalar sessizce BASKA bir
        proteinin klasorune yazar.
        """
        with self._kilit:
            if self.calisiyor():
                return False, ("Zaten bir kosu suruyor. Once DURDUR'a bas ya da "
                               "bitmesini bekle — ayni anda tek kosu yapilir.")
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
            self._komut = komut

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
                         GBM_ROOT=str(config.PROJECT_ROOT),
                         GBM_HEDEF=hedef_istek)
            kw: Dict[str, Any] = {}
            if os.name == "nt":
                kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
            else:
                # Kendi surec grubu: durdurma butonu Vina'ya kadar inebilsin.
                kw["start_new_session"] = True
            try:
                self._surec = subprocess.Popen(
                    komut, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, bufsize=1, encoding="utf-8", errors="replace",
                    cwd=str(config.PROJECT_ROOT), env=ortam, **kw)
            except OSError as exc:
                return False, f"Surec baslatilamadi: {exc}"

            self._baslama = time.time()
            self._iplik = threading.Thread(target=self._oku, daemon=True)
            self._iplik.start()
            etiketler = ", ".join(str(a) for a in asamalar)
            return True, (f"Kosu basladi — asama {etiketler}"
                          f"{' (duman testi)' if smoke else ''}. "
                          f"Gunluk: {self._log_yolu.name}")

    def durdur(self) -> Tuple[bool, str]:
        with self._kilit:
            surec = self._surec
            if surec is None or surec.poll() is not None:
                return False, "Suren bir kosu yok."
            self._durduruldu = True
        sonuc = _oldur(surec)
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


YONETICI = IsYoneticisi()
