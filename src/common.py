"""
common.py — Tüm aşamaların paylaştığı altyapı.

Burada tutulanlar:
  * log / adım başlıkları / doğrulama özeti (summary json)
  * dosya okuma (SDF, SDF.GZ, CSV, TSV, SMI, ZIP) + SMILES kolonu otomatik tespiti
  * RDKit standartlaştırma ve ETKDGv3 + MMFF94 3B konformer üretimi
  * fizikokimyasal tanımlayıcılar, CNS MPO istenirlik fonksiyonları
  * Murcko iskeleti ve scaffold_balanced bölme (Chemprop algoritmasıyla aynı)
  * harici binary bulma (vina, gnina, obabel, plip) ve komut çalıştırma
  * PDB ayrıştırma, grid kutusu hesabı, PDBQT poz/skor ayrıştırma
  * Meeko ile ligand PDBQT üretimi ve PDBQT -> RDKit geri dönüşü

HİÇBİR YERDE SAHTE/SİMÜLE VERİ ÜRETİLMEZ. Bir araç yoksa fonksiyon hata verir
veya açıkça etiketlenmiş bir yedek yola düşer ve bunu ekrana basar.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import logging
import multiprocessing
import os
import platform
import random
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

# ============================================================================
# 1. Log / adım başlığı / özet
# ============================================================================

_LOGGERS: Dict[str, logging.Logger] = {}


def get_logger(stage: str) -> logging.Logger:
    """
    Hem ekrana hem Drive'daki log dosyasına yazan logger.
    DÜZELTME: eskiden tek bir global logger önbelleğe alınıyordu; ikinci çağrıda
    'stage' yok sayılıyor ve log yanlış dosyaya yazılıyordu. Artık aşama başına
    ayrı logger tutuluyor.
    """
    if stage in _LOGGERS:
        return _LOGGERS[stage]
    config.ensure_dirs()
    logger = logging.getLogger(f"gbm.{stage}")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s", "%H:%M:%S")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)
    fh = logging.FileHandler(config.LOG_DIR / f"{stage}.log", mode="a", encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.propagate = False
    _LOGGERS[stage] = logger
    return logger


def warn(text: str) -> None:
    """Göze çarpan uyarı satırı (sessiz hata bırakmamak için)."""
    print(f"    [UYARI] {text}")


def banner(text: str) -> None:
    line = "=" * 78
    print(f"\n{line}\n  {text}\n{line}")


def step(text: str) -> None:
    print(f"\n--- {text} " + "-" * max(0, 72 - len(text)))


def check(label: str, value: Any, ok: Optional[bool] = None) -> None:
    """Doğrulama çıktısı: 'kaç molekül kaldı', 'RMSD kaç', 'R2 kaç' vb."""
    mark = "" if ok is None else ("  [OK]" if ok else "  [DIKKAT]")
    print(f"    > {label:<46s}: {value}{mark}")


def set_seeds(seed: int = config.RANDOM_SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except Exception:
        pass


def package_versions() -> Dict[str, str]:
    out: Dict[str, str] = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
    }
    for name in ("numpy", "pandas", "rdkit", "sklearn", "torch", "chemprop",
                 "meeko", "plip", "prolif", "chembl_webresource_client"):
        try:
            mod = __import__(name)
            out[name] = getattr(mod, "__version__", "bilinmiyor")
        except Exception:
            out[name] = "YOK"
    for exe in ("vina", "gnina", "obabel"):
        p = find_binary(exe, required=False)
        # Eski anahtar DEGISMEDI (yol): arayuz ve kurulum onu okuyor.
        out[exe] = str(p) if p else "YOK"
    return out


# --- A83 (26 Aralik 2026): dis araclarin SURUMU ----------------------------
# Bulunan bosluk: `package_versions` python paketlerinin surumunu yaziyordu
# ama vina/gnina/obabel icin yalnizca DOSYA YOLUNU. Yol yeniden
# uretilebilirlik icin yetmez: ayni yolda baska bir surum durabilir.
#
# Surum sorusu `package_versions` icinde SORULMUYOR, cunku o her
# `write_summary` cagrisinda kosuyor ve her seferinde uc alt surec acmak
# (ozellikle gnina, CUDA'yi yukledigi icin) asamalari yavaslatirdi. Bunun
# yerine araci GERCEKTEN KULLANAN asama kendi ozetine yaziyor: vina ve
# obabel asama 4, gnina asama 5. Boylece kunye, sayfayi URETEN makinenin
# degil KOSUMUN araclarini anlatir (ayni tuzaga "platform" alaninda
# dusulmustu, bkz. 07_yayinla.koken_bilgisi).
_ARAC_SURUM: Dict[str, str] = {}


def arac_surumu(exe: str, timeout: int = 120) -> str:
    """Dis aracin surum satiri. Bulunamazsa "YOK", okunamazsa "bilinmiyor".

    Bayrak zinciri 00_setup.py'deki sondanin aynisi: once --version, sonra
    -V (OpenBabel bunu kullaniyor), sonra --help; ve rc == 0 SARTI var.
    O sart orada bir hatayi yakalamisti: gnina baglayici hatasini stderr'e
    yazip rc != 0 donuyordu ve o hata satiri SURUM diye kaydediliyordu.

    DURUSTCE: bu islevin kendisi `git --version` ile dogrulandi (mekanizma
    calisiyor). vina/gnina/obabel ile DOGRULANMADI, cunku bu makinede
    ucu de kurulu degil. Araci gercekten kuran bir kosumda cikan deger
    kunyede gorunur; okunamazsa alan "bilinmiyor" der, uydurmaz.
    """
    if exe in _ARAC_SURUM:
        return _ARAC_SURUM[exe]
    p = find_binary(exe, required=False)
    if p is None:
        _ARAC_SURUM[exe] = "YOK"
        return _ARAC_SURUM[exe]
    sonuc = "bilinmiyor"
    for bayrak in ("--version", "-V", "--help"):
        try:
            proc = subprocess.run([str(p), bayrak], capture_output=True,
                                  text=True, timeout=timeout, errors="replace")
        except Exception:  # noqa: BLE001
            continue
        metin = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        ilk = metin.splitlines()[0][:120] if metin else ""
        if proc.returncode == 0 and ilk:
            sonuc = ilk
            break
    _ARAC_SURUM[exe] = sonuc
    return sonuc


_DEPO_SURUMU: Optional[Dict[str, Any]] = None


def depo_surumu() -> Dict[str, Any]:
    """Kodun git surumu: hangi commit, calisma agaci temiz mi.

    NEDEN KUNYEDE OLMALI (A83): "bu sonuc hangi kodla uretildi" sorusunun
    tek kesin cevabi commit kimligidir. Surum numarasi yok, etiket de her
    zaman yok; commit her zaman var.

    KODUN kendi klasorunde sorulur (`src/`in ustu), kosum verisinin
    klasorunde degil: ikisi ayri yerde olabilir (ONKO_ROOT). Git yoksa ya
    da klasor bir depo degilse (zip indirilmis kurulum) alanlar None olur
    ve "bilinmiyor" denir -- yanlis bir commit yazmaktansa.
    """
    global _DEPO_SURUMU
    if _DEPO_SURUMU is not None:
        return _DEPO_SURUMU
    kod_koku = Path(__file__).resolve().parent.parent
    bilgi: Dict[str, Any] = {"commit": None, "kirli": None, "kaynak": None}
    try:
        proc = subprocess.run(["git", "-C", str(kod_koku), "rev-parse",
                               "--short", "HEAD"],
                              capture_output=True, text=True, timeout=30,
                              errors="replace")
        if proc.returncode == 0 and (proc.stdout or "").strip():
            bilgi["commit"] = proc.stdout.strip().splitlines()[0]
            bilgi["kaynak"] = "git"
            durum = subprocess.run(["git", "-C", str(kod_koku), "status",
                                    "--porcelain"],
                                   capture_output=True, text=True, timeout=60,
                                   errors="replace")
            if durum.returncode == 0:
                # Izlenmeyen dosyalar kirli SAYILMAZ: kosum ciktilari ve
                # girdi kutuphanesi depoda degil, her kosumda "kirli"
                # yazmak bilgi tasimazdi. Sayilan sey IZLENEN dosyalarda
                # commit'lenmemis degisiklik olmasi.
                satirlar = [s for s in durum.stdout.splitlines()
                            if s.strip() and not s.startswith("??")]
                bilgi["kirli"] = bool(satirlar)
    except Exception:  # noqa: BLE001
        pass
    _DEPO_SURUMU = bilgi
    return bilgi


def write_summary(stage: str, payload: Dict[str, Any]) -> Path:
    """Her aşamanın sonunda makine-okunur doğrulama özeti."""
    config.ensure_dirs()
    payload = dict(payload)
    payload["_stage"] = stage
    payload["_timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
    payload["_seed"] = config.RANDOM_SEED
    payload.setdefault("_versions", package_versions())
    # A83 (26 Aralik 2026): "bu sonuc hangi kodla uretildi" sorusu her
    # ozette cevaplaniyor. Tek bir git cagrisi, surec basina onbellekli.
    payload.setdefault("_depo", depo_surumu())
    path = config.LOG_DIR / f"{stage}_summary.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str),
                    encoding="utf-8")
    print(f"\n[ozet] {path}")
    return path


def read_summary(stage: str) -> Dict[str, Any]:
    path = config.LOG_DIR / f"{stage}_summary.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def guvenli_ad(kimlik: Any, govde: int = 48) -> str:
    """Dosya/klasor adi icin CAKISMASIZ ligand kimligi.

    Ozel karakterler alt cizgiye donusur ve ad kirpilir; kirpma yuzunden iki
    ayri kimlik ayni ada dusmesin diye sona kimligin kisa SHA-1'i eklenir.

    Burada duruyor cunku AŞAMA 4 (ligand PDBQT'leri, poz dosyalari) ve
    AŞAMA 5 (PLIP kompleks/rapor klasorleri) AYNI semayi kullanmak zorunda.
    Eskiden AŞAMA 5 kendi icinde `[:60]` kirpmasi yapiyordu, ozet yoktu:
    temizlenmis hali ayni olan iki CMNPD kimligi tek bir PLIP klasorunu
    paylasiyordu ve birinin raporu otekine mal edilebiliyordu.
    """
    metin = str(kimlik)
    temiz = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in metin)
    ozet = hashlib.sha1(metin.encode("utf-8")).hexdigest()[:8]
    return f"{temiz[:govde]}_{ozet}"


def sha256_full(path: Path) -> str:
    """Dosyanın TAMAMININ SHA-256'sı (bütünlük doğrulaması için)."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def file_sha256(path: Path, limit_mb: int = 512) -> str:
    """İlk limit_mb için kısaltılmış SHA-256 (hızlı kimlik etiketi)."""
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            h.update(chunk)
            size += len(chunk)
            if size > limit_mb * (1 << 20):
                break
    return h.hexdigest()[:16]


# ============================================================================
# 2. Harici binary / komut çalıştırma
# ============================================================================

def find_binary(name: str, required: bool = True) -> Optional[Path]:
    """vina / gnina / obabel / plip ikilisini PATH + Drive bin/ içinde ara."""
    candidates = [
        shutil.which(name),
        str(config.BIN_DIR / name),
        f"/usr/local/bin/{name}",
        f"/content/bin/{name}",
    ]
    for c in candidates:
        if c and Path(c).exists() and os.access(c, os.X_OK):
            return Path(c)
    if required:
        # A8: eski mesaj TEK bir sebep gosteriyordu ("Colab kurulum
        # hucresini calistir"). Oysa olculen sebep cogu zaman baskaydi:
        # kurulum kosmustu ama SANAL ORTAM ETKIN DEGILDI, bu yuzden kurulan
        # ikili PATH'te gorunmuyordu (bkz. DEVAM.md 2.5 ve 2.9). Yanlis yeri
        # suclayan bir hata, kullaniciyi yanlis yere bakmaya gonderir: o da
        # kurulumu bir kez daha kosar, yine olmaz ve sebebi ogrenemez.
        #
        # Artik NEREYE BAKILDIGI yaziliyor -- teshisin yarisi bu -- ve iki
        # olagan sebep de ayri ayri soyleniyor. Hangisi oldugunu SOYLEMIYORUZ,
        # cunku bilmiyoruz; uydurmak yerine ikisini de gosteriyoruz.
        nerede = "\n".join(f"      - {c}" for c in candidates if c)
        if not shutil.which(name):
            nerede = "      - PATH (bulunamadi)\n" + nerede
        venv = os.environ.get("VIRTUAL_ENV") or os.environ.get("CONDA_PREFIX")
        ortam = (f"Etkin sanal ortam: {venv}" if venv else
                 "Etkin bir sanal ortam GORUNMUYOR "
                 "(VIRTUAL_ENV ve CONDA_PREFIX bos).")
        raise FileNotFoundError(
            f"'{name}' bulunamadi.\n"
            f"    Bakilan yerler:\n{nerede}\n"
            f"    {ortam}\n"
            "    Iki olagan sebep var:\n"
            "      1) Kurulum hic kosmadi -> Colab'da 00_setup hucresini\n"
            "         (ya da `python src/00_setup.py --install-deps`) calistir.\n"
            "      2) Kurulum kostu ama SANAL ORTAM ETKIN DEGIL; kurulan\n"
            "         ikili bu yuzden PATH'te yok -> ortami etkinlestirip\n"
            "         yeniden dene."
        )
    return None


def missing_shared_libs(binary: Path) -> List[str]:
    """`ldd` ile bir binary'nin BULUNAMAYAN paylasimli kutuphanelerini listeler.

    Teshis icindir, salt okunurdur. ldd yoksa (Windows/macOS) bos liste doner.
    """
    if not shutil.which("ldd"):
        return []
    try:
        proc = subprocess.run(["ldd", str(binary)], capture_output=True,
                              text=True, timeout=120, errors="replace")
    except Exception:  # noqa: BLE001
        return []
    eksik = []
    for satir in ((proc.stdout or "") + "\n" + (proc.stderr or "")).splitlines():
        if "not found" in satir:
            ad = satir.strip().split("=>")[0].strip()
            if ad:
                eksik.append(ad)
    return sorted(set(eksik))


def cuda12_lib_dirs() -> List[Path]:
    """pip ile kurulan nvidia-*-cu12 tekerleklerinin lib klasorleri.

    GNINA'nin STATIK yapisinda (varsayilan) buna gerek yoktur. Dinamik bir
    yapiya dusulurse (config.GNINA_YEDEK_SURUMLER) eksik cu12 kutuphaneleri
    pip tekerleklerinden saglanabiliyor; bu fonksiyon onlarin yerlerini bulur.
    """
    import site

    adaylar: List[str] = []
    try:
        adaylar += list(site.getsitepackages())
    except Exception:  # noqa: BLE001
        pass
    try:
        adaylar.append(site.getusersitepackages())
    except Exception:  # noqa: BLE001
        pass
    adaylar.append(str(Path(sys.prefix) / "lib"))
    # DUZELTME: Colab pip'i /usr/local/lib/pythonX.Y/dist-packages'a kuruyor ve
    # site.getsitepackages() bunu her zaman listelemiyordu; o durumda cu12
    # klasorleri hic bulunamiyor, LD_LIBRARY_PATH bos kaliyordu. En kesin yol
    # paketin kendisini bulmak:
    try:
        import importlib.util

        spec = importlib.util.find_spec("nvidia")
        for yer in (spec.submodule_search_locations or []) if spec else []:
            adaylar.append(str(Path(yer).parent))
    except Exception:  # noqa: BLE001
        pass
    try:
        import sysconfig

        for anahtar in ("purelib", "platlib"):
            yol = sysconfig.get_paths().get(anahtar)
            if yol:
                adaylar.append(yol)
    except Exception:  # noqa: BLE001
        pass
    bulunan: List[Path] = []
    for taban in dict.fromkeys(adaylar):
        nv = Path(taban) / "nvidia"
        if nv.is_dir():
            bulunan += [p for p in nv.glob("*/lib") if p.is_dir()]
    return sorted(set(bulunan))


def saglanan_sonames() -> Dict[str, Path]:
    """cu12 lib klasorlerindeki .so dosyalarini {soname: yol} olarak dondurur.

    Tekerlek kurulduktan SONRA gercekten hangi sonameler saglandigini gormek
    icin. "nvidia-cudnn-cu12 kuruldu" demek "libcudnn.so.8 var" demek degil:
    o tekerlegin guncel surumu libcudnn.so.9 tasiyor. Eskiden bu dogrulama
    yoktu, kurulum "tamam" deyip gnina yine yuklenemiyordu.
    """
    bulunan: Dict[str, Path] = {}
    for d in cuda12_lib_dirs():
        try:
            for p in d.glob("*.so*"):
                bulunan.setdefault(p.name, p)
        except OSError:
            continue
    return bulunan


def cuda_env(base: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    """cu12 lib klasorleri LD_LIBRARY_PATH'e EKLENMIS bir ortam sozlugu.

    Surecin kendi ortamini DEGISTIRMEZ: yalnizca gnina gibi CUDA 12'ye bagli
    alt sureclere verilir. Boylece ayni surecteki torch (cu130) etkilenmez.
    """
    ortam = dict(os.environ if base is None else base)
    dizinler = [str(p) for p in cuda12_lib_dirs()]
    if not dizinler:
        return ortam
    mevcut = ortam.get("LD_LIBRARY_PATH", "")
    parcalar = [p for p in mevcut.split(os.pathsep) if p]
    for d in dizinler:
        if d not in parcalar:
            parcalar.append(d)
    ortam["LD_LIBRARY_PATH"] = os.pathsep.join(parcalar)
    return ortam


def run_cmd(cmd: Sequence[str], timeout: int = 3600, check_rc: bool = True,
            cwd: Optional[Path] = None, quiet: bool = True,
            env: Optional[Dict[str, str]] = None) -> subprocess.CompletedProcess:
    cmd = [str(c) for c in cmd]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                          cwd=str(cwd) if cwd else None, env=env)
    if not quiet:
        if proc.stdout:
            print(proc.stdout[-4000:])
        if proc.stderr:
            print(proc.stderr[-4000:], file=sys.stderr)
    if check_rc and proc.returncode != 0:
        raise RuntimeError(
            f"Komut basarisiz (rc={proc.returncode}): {' '.join(cmd[:6])} ...\n"
            f"STDOUT:\n{proc.stdout[-2000:]}\nSTDERR:\n{proc.stderr[-2000:]}"
        )
    return proc


_UA = {"User-Agent": "gbm-screening-pipeline/1.0"}


def remote_size(url: str, timeout: int = 60) -> Optional[int]:
    """HEAD ile uzak dosya boyutu; sunucu desteklemezse None."""
    try:
        req = urllib.request.Request(url, headers=_UA, method="HEAD")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            n = resp.headers.get("Content-Length")
        return int(n) if n else None
    except Exception:
        return None


def download(url: str, dest: Path, force: bool = False, timeout: int = 180,
             min_bytes: int = 1, expected_sha256: Optional[str] = None,
             verify_cached: bool = True) -> Path:
    """
    Dosya indirir ve BÜTÜNLÜĞÜNÜ DOĞRULAR.

    DÜZELTME (kritik): eskiden `dest.exists() and size > 0` yeterli sayılıyordu.
    Yarıda kesilen bir indirme (ör. 1.3 GB'lık GNINA binary'si) kalıcı olarak
    "önbellek" kabul ediliyor ve bozuk dosya sessizce kullanılıyordu. Artık:
      * indirme geçici '.part' dosyasına yapılır, ancak doğrulanınca taşınır
      * Content-Length ile indirilen bayt sayısı karşılaştırılır
      * min_bytes ve (verilirse) SHA-256 kontrol edilir
      * önbellekteki dosyanın boyutu da uzak boyutla karşılaştırılır
    """
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")

    if dest.exists() and not force:
        have = dest.stat().st_size
        want = remote_size(url, timeout=30) if verify_cached else None
        if have < min_bytes:
            warn(f"{dest.name} onbellekte ama cok kucuk ({have} bayt) -> yeniden indirilecek")
        elif want is not None and want != have:
            warn(f"{dest.name} onbellekteki boyut ({have}) uzak boyutla ({want}) "
                 f"uyusmuyor -> yarim inmis, yeniden indirilecek")
        elif expected_sha256 and sha256_full(dest) != expected_sha256:
            warn(f"{dest.name} onbellek SHA-256 uyusmuyor -> yeniden indirilecek")
        else:
            print(f"    (onbellek) {dest.name} zaten var ve dogrulandi "
                  f"({have/1e6:.1f} MB), indirilmedi")
            return dest

    req = urllib.request.Request(url, headers=_UA)
    declared = None
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as fh:
            n = resp.headers.get("Content-Length")
            declared = int(n) if n else None
            # DÜZELTME: eskiden `shutil.copyfileobj(resp, fh)` idi; 1.28 GB'lık
            # GNINA binary'si Drive'a yazılırken DAKİKALARCA tek satır çıktı
            # olmuyordu ve Colab'da pipeline takılmış gibi görünüyordu.
            # Artık 15 saniyede bir ilerleme, hız ve kalan süre basılıyor.
            buyuk = declared is None or declared > 20_000_000
            okunan = 0
            t_bas = t_son = time.time()
            while True:
                parca = resp.read(1 << 20)
                if not parca:
                    break
                fh.write(parca)
                okunan += len(parca)
                if buyuk and time.time() - t_son >= 15:
                    t_son = time.time()
                    hiz = okunan / max(t_son - t_bas, 1e-6) / 1e6
                    if declared:
                        kalan = (declared - okunan) / 1e6 / max(hiz, 1e-6)
                        print(f"    {dest.name}: {okunan/1e6:7.0f} / "
                              f"{declared/1e6:.0f} MB ({100*okunan/declared:4.1f}%) "
                              f"{hiz:4.1f} MB/s, ~{kalan/60:.0f} dk kaldi",
                              flush=True)
                    else:
                        print(f"    {dest.name}: {okunan/1e6:7.0f} MB indi "
                              f"({hiz:4.1f} MB/s)", flush=True)
            if buyuk and okunan > 20_000_000:
                print(f"    {dest.name}: indirme tamam, {okunan/1e6:.0f} MB, "
                      f"{(time.time() - t_bas)/60:.1f} dakika", flush=True)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

    got = tmp.stat().st_size
    problems = []
    if declared is not None and declared != got:
        problems.append(f"beklenen {declared} bayt, inen {got} bayt (indirme yarim kaldi)")
    if got < min_bytes:
        problems.append(f"dosya cok kucuk: {got} bayt (en az {min_bytes} bekleniyordu)")
    if expected_sha256:
        actual = sha256_full(tmp)
        if actual != expected_sha256:
            problems.append(f"SHA-256 uyusmuyor (beklenen {expected_sha256[:16]}..., "
                            f"gelen {actual[:16]}...)")
    if problems:
        tmp.unlink(missing_ok=True)
        raise IOError(f"'{url}' indirilemedi / bozuk: " + "; ".join(problems))

    tmp.replace(dest)
    print(f"    indirildi + dogrulandi: {url} -> {dest} ({got/1e6:.2f} MB)")
    return dest


def fetch_text(url: str, timeout: int = 120, max_mb: int = 128) -> str:
    """Metin indir. max_mb aşılırsa hata verir (belleği patlatan 68 MB'lık
    .gz dosyalarının sessizce çekilmesini engeller)."""
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read(max_mb * (1 << 20) + 1)
    if len(raw) > max_mb * (1 << 20):
        raise IOError(f"{url}: dosya {max_mb} MB sinirini asiyor, atlandi")
    if url.endswith(".gz"):
        raw = gzip.decompress(raw)
    return raw.decode("utf-8", errors="replace")


# ============================================================================
# 3. Molekül dosyası okuma (CMNPD indirmesi SDF veya CSV olabilir)
# ============================================================================

SMILES_COL_CANDIDATES = [
    "smiles", "canonical_smiles", "canonicalsmiles", "smile", "isomeric_smiles",
    "structure", "smiles_string", "cmnpd_smiles",
]
NAME_COL_CANDIDATES = [
    "cmnpd_id", "cmnpdid", "compound_id", "molecule_id", "database_id",
    "preferred_name", "compound_name", "molecule_name", "name", "title",
    "pubchem_cid", "id",
]


def _norm(s: str) -> str:
    return "".join(ch for ch in str(s).lower() if ch.isalnum() or ch == "_")


def pick_column(columns: Iterable[str], candidates: Sequence[str]) -> Optional[str]:
    """
    Kolon adı eşleştirme.

    DÜZELTME: eskiden son aşama düz alt dize karşılaştırmasıydı; 2 harfli "id"
    adayı yüzünden 'Lipid_Class', 'Oxidation_State', 'Solid_Form' gibi kolonlar
    kimlik kolonu olarak seçiliyordu. Artık sıra:
      1) tam eşleşme
      2) alt çizgiyle ayrılmış TAM parça eşleşmesi  ('cmnpd_id' -> 'id' ✓,
         'lipid_class' -> 'id' ✗)
      3) >=4 karakterli adaylar için önek/sonek
      4) >=5 karakterli adaylar için alt dize (son çare)
    """
    norm_map = {_norm(c): c for c in columns}
    for cand in candidates:                                   # 1
        if cand in norm_map:
            return norm_map[cand]
    for cand in candidates:                                   # 2
        for key, orig in norm_map.items():
            if cand in key.split("_"):
                return orig
    for cand in candidates:                                   # 3
        if len(cand) < 4:
            continue
        for key, orig in norm_map.items():
            if key.startswith(cand) or key.endswith(cand):
                return orig
    for cand in candidates:                                   # 4
        if len(cand) < 5:
            continue
        for key, orig in norm_map.items():
            if cand in key:
                return orig
    return None


# ---------------------------------------------------------------------------
# A75 (26 Aralik 2026, Arat'in karari): ESKI SUTUN ADI UYUMU
# ---------------------------------------------------------------------------
# Aktivite tahmini sutununun eski adi "chemprop" + "_pred" idi. O ad
# yanlis bir izlenim veriyordu: chemprop (D-MPNN) kutuphanesi bu
# kosumlarda KOSMUYOR, tahmini baska bir motor uretiyor (bkz. A70).
# Ad bu yuzden tarafsiz `aktivite_tahmini` oldu.
#
# AMA eski adli dosyalar DURUYOR: yayindaki bes hedefin sonuc dosyalari,
# kullanicilarin indirdigi paketler ve onbellekteki ara ciktilar hep
# eski adi yaziyor. O dosyalari okuyan kod yeni adi arayinca sutunu
# bulamaz ve siralama sessizce bozulurdu. Bu yuzden CSV okuyan her yer
# once bu gecis destegini cagiriyor: eski ad varsa YENI ada cevrilir,
# yeni ad zaten varsa eskiye dokunulmaz.
#
# ANAHTAR PARCALI YAZILIYOR: bu sozluk eski adin kodda kalan TEK yeri.
# Duz yazilsaydi "artik hicbir yerde eski ad yok" diye kosturulacak bir
# toplu degistirme bu satiri da bozardi -- 26 Aralik 2026'da tam bu oldu
# ve sozluk {"aktivite_tahmini": "aktivite_tahmini"} haline gelip gecis
# destegini sessizce etkisiz birakti (testle yakalandi).
ESKI_SUTUN_ADLARI = {"chemprop" "_pred": "aktivite_tahmini"}

# Grafik dosyasinin adi da degisti. Eski kosumlarin paketinde eski ad
# duruyor; paket okuyan yerler ikisini de taniyor.
ESKI_DOSYA_ADLARI = {
    "03_chemprop_parity.png": "03_aktivite_tahmini_parity.png",
}


def eski_sutun_adlarini_cevir(df):
    """Eski adli sutunlari yeni adlarina cevirir (yerinde DEGIL, kopya).

    Dosya DEGISMEZ: yalnizca bellekteki tablo. Hangi sutunun cevrildigi
    gizlenmiyor -- cevirme olunca ekrana bir satir basiliyor, cunku
    sessiz bir ad degisimi "ayni veri" sanilabilir.
    """
    if df is None or not hasattr(df, "columns"):
        return df
    cevrilecek = {eski: yeni for eski, yeni in ESKI_SUTUN_ADLARI.items()
                  if eski in df.columns and yeni not in df.columns}
    if not cevrilecek:
        return df
    for eski, yeni in cevrilecek.items():
        print(f"  [UYUM] eski sutun adi '{eski}' -> '{yeni}' "
              "(A75; dosya degismedi, yalnizca okunan tablo)")
    return df.rename(columns=cevrilecek)


def find_input_file(patterns: Sequence[str] = ("*.sdf", "*.sdf.gz", "*.csv", "*.csv.gz",
                                               "*.tsv", "*.txt", "*.smi", "*.zip"),
                    explicit: Optional[Path] = None) -> Path:
    """
    input/ klasöründeki bileşik kütüphanesi dosyasını bul.

    DÜZELTME: eskiden koşulsuz olarak EN BÜYÜK dosya seçiliyordu. Dokümanlar
    kullanıcıya harici ADMET tablosunu da (`--external-admet input/admetlab3.csv`)
    aynı klasöre koymasını söylediği için, o dosya CMNPD'den büyük olduğunda
    Aşama 1 yanlış dosyayı bileşik kütüphanesi sanıyordu. Artık:
      * `explicit` (CLI: --input-file) her şeyin önünde gelir
      * adında 'cmnpd' geçen dosyalar tercih edilir
      * config.INPUT_EXCLUDE_PATTERNS ile eşleşen dosyalar (admet, swissadme,
        bbb, consensus...) aday listesinden çıkarılır
      * hangi dosyanın hangi gerekçeyle seçildiği ekrana basılır
    """
    config.ensure_dirs()
    if explicit is not None:
        p = Path(explicit)
        if not p.is_absolute() and not p.exists():
            p = config.INPUT_DIR / p.name
        if not p.exists():
            raise FileNotFoundError(f"--input-file ile verilen dosya yok: {explicit}")
        print(f"    girdi dosyasi (elle secildi): {p}")
        return p

    found: List[Path] = []
    for pat in patterns:
        found.extend(config.INPUT_DIR.glob(pat))
    found = sorted({p for p in found if p.is_file() and not p.name.startswith(".")})
    if not found:
        raise FileNotFoundError(
            "Bilesik kutuphanesi dosyasi bulunamadi.\n"
            f"https://www.cmnpd.org/ -> Downloads sayfasindan indirdigin SDF/CSV dosyasini\n"
            f"su klasore koy: {config.INPUT_DIR}/\n"
            "(ya da: python src/01_data_prep.py --input-file <yol>)"
        )

    def excluded(p: Path) -> bool:
        low = p.name.lower()
        return any(x in low for x in config.INPUT_EXCLUDE_PATTERNS)

    # DÜZELTME (duman testinde yakalandi): 'cmnpd' tercihi dislama listesinin
    # ONUNE geciyordu, bu yuzden boru hattinin KENDI ciktilari secilebiliyordu
    # (ornek: 'bbb_filtered_cmnpd.csv' hem 'bbb_' ile dislanir hem 'cmnpd'
    #  icerir -> eskiden SECILIYORDU ve Asama 1 zaten filtrelenmis, kucuk bir
    #  kutuphaneyi tum CMNPD sanip sessizce devam ediyordu).
    # Artik tercih YALNIZCA dislanmayanlar arasindan yapilir.
    allowed = [p for p in found if not excluded(p)]
    preferred = [p for p in allowed if "cmnpd" in p.name.lower()]
    if preferred:
        pool, why = preferred, "adinda 'cmnpd' geciyor"
    elif allowed:
        pool, why = allowed, "en buyuk (dislanmayan) dosya"
    else:
        pool, why = found, "TUM dosyalar dislanmis olsa da en buyugu"
        warn("input/ icindeki tum dosyalar dislama listesiyle esledi; "
             "yanlis dosya okunuyor olabilir. --input-file kullan.")
    pool = sorted(pool, key=lambda p: p.stat().st_size, reverse=True)

    if len(found) > 1:
        print(f"    input/ icinde {len(found)} dosya var:")
        for p in found:
            tag = []
            if p in preferred:
                tag.append("cmnpd")
            if excluded(p):
                tag.append("DISLANDI")
            if p == pool[0]:
                tag.append("<== SECILEN")
            print(f"      - {p.name} ({p.stat().st_size/1e6:.2f} MB) "
                  f"{' '.join(tag)}")
    print(f"    secim gerekcesi: {why}")
    return pool[0]


def _open_maybe_gz(path: Path):
    if str(path).endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, "r", encoding="utf-8", errors="replace")


def _unzip_single(path: Path, workdir: Path) -> Path:
    workdir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as zf:
        members = [m for m in zf.namelist() if not m.endswith("/")]
        members.sort(key=lambda m: zf.getinfo(m).file_size, reverse=True)
        if not members:
            raise ValueError(f"{path} bos bir zip.")
        target = workdir / Path(members[0]).name
        with zf.open(members[0]) as src, open(target, "wb") as dst:
            shutil.copyfileobj(src, dst)
    print(f"    zip acildi: {members[0]} -> {target}")
    return target


def read_compound_file(path: Path, max_records: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    CMNPD dosyasını (SDF / SDF.GZ / CSV / TSV / SMI / ZIP) okuyup
    [{'raw_smiles':..., 'source_id':..., 'source_name':...}, ...] döndürür.
    """
    path = Path(path)
    if path.suffix.lower() == ".zip":
        path = _unzip_single(path, config.INTERIM_DIR / "unzipped_input")

    name_l = path.name.lower()
    records: List[Dict[str, Any]] = []

    if ".sdf" in name_l:
        from rdkit import Chem

        if name_l.endswith(".gz"):
            plain = config.INTERIM_DIR / path.name[:-3]
            if not plain.exists():
                with gzip.open(path, "rb") as src, open(plain, "wb") as dst:
                    shutil.copyfileobj(src, dst)
            path = plain
        supplier = Chem.SDMolSupplier(str(path), sanitize=False, removeHs=False)
        okunamayan = 0          # mol blogu RDKit tarafindan ayristirilamadi
        sarma_duzeltilen = 0    # SMILES alani satirlara bolunmus geldi
        for i, mol in enumerate(supplier):
            if max_records and len(records) >= max_records:
                break
            if mol is None:
                # ESKIDEN sessizce atlaniyordu: 4269 kayitlik gercek bir
                # CMNPD ihracatinda 1 kayit boyle kayboldu ve huni "4268
                # okundu" diyordu, farkin nereye gittigi hicbir yerde
                # yazmiyordu. Artik sayiliyor ve sonunda bildiriliyor.
                okunamayan += 1
                continue
            props = mol.GetPropsAsDict()
            smi = None
            for key in ("SMILES", "smiles", "Canonical_SMILES", "canonical_smiles"):
                if key in props and props[key]:
                    smi = str(props[key])
                    break
            # DUZELTME (gercek CMNPD ihracatinda yakalandi): SDF veri
            # alanlari 80 karakterde satira sariliyor, uzun SMILES'ler de
            # boylece satirlara bolunuyor (4269 kaydin 159'u, biri 7 satir).
            # Satir sonu iceren SMILES RDKit'te "extra open parentheses" ile
            # patliyordu: molekuller sessizce DEGIL, ama sebebi anlasilmaz
            # bicimde eleniyordu. SMILES'te bosluk karakteri olamaz, bu
            # yuzden tum bosluklari atmak guvenli.
            if smi is not None and any(c.isspace() for c in smi):
                smi = "".join(smi.split())
                sarma_duzeltilen += 1
            if smi is None:
                try:
                    Chem.SanitizeMol(mol)
                    smi = Chem.MolToSmiles(mol)
                except Exception:
                    continue
            ident = None
            # DUZELTME (gercek CMNPD indirmesinde yakalandi): cmnpd.org'un
            # SDF ihracati kimlik alanini "COMPOUND_ID" diye yaziyor; liste
            # yalnizca CMNPD_ID/ID aradigi icin hicbiri eslesmiyor, baslik
            # satiri da BOS oldugundan butun kimlikler SDF_0, SDF_1 ...
            # oluyordu. Yani 4269 molekulun gercek CMNPD kimligi sessizce
            # kayboluyor, sonuc tablosundaki aday bir veritabani kaydina
            # geri baglanamiyordu.
            for key in ("CMNPD_ID", "cmnpd_id", "COMPOUND_ID", "compound_id",
                        "ID", "id", "DATABASE_ID", "database_id"):
                if key in props and str(props[key]).strip():
                    ident = str(props[key]).strip()
                    break
            if ident is None:
                # _Name var ama BOS olabilir ("" -> falsy); o zaman da sira
                # numarasina dusuyoruz.
                ad = mol.GetProp("_Name").strip() if mol.HasProp("_Name") else ""
                ident = ad or f"SDF_{i}"
            nm = None
            for key in ("NAME", "Name", "name", "COMPOUND_NAME", "preferred_name"):
                if key in props and props[key]:
                    nm = str(props[key])
                    break
            records.append({"raw_smiles": smi, "source_id": ident or f"SDF_{i}",
                            "source_name": nm or ""})
        if sarma_duzeltilen:
            print(f"    SDF: {sarma_duzeltilen} SMILES alani satirlara "
                  "bolunmus geldi, birlestirildi")
        if okunamayan:
            warn(f"SDF: {okunamayan} kayit RDKit tarafindan OKUNAMADI ve "
                 f"atlandi (okunan: {len(records)}). Bozuk mol blogu ya da "
                 "desteklenmeyen ozellik olabilir.")
        return records

    # tablo formatları
    with _open_maybe_gz(path) as fh:
        sample = fh.read(64 * 1024)
        fh.seek(0)
        if name_l.endswith(".smi"):
            delim = None
        else:
            try:
                delim = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
            except Exception:
                delim = "\t" if "\t" in sample.split("\n")[0] else ","
        if delim is None:  # .smi: SMILES [ws] ad/kimlik
            for i, line in enumerate(fh):
                if max_records and len(records) >= max_records:
                    break
                parts = line.split()
                if not parts:
                    continue
                # OLCULDU (24 Aralik 2026, ilk gercek uctan uca kosum):
                # burasi `source_name`'i HER ZAMAN bos birakiyordu, bu yuzden
                # yayinlanan sayfadaki "Ad" sutunu her satirda bos cikiyordu.
                # Is kuyrugundan kosan tarama tam da bu yolu kullaniyor
                # (isci molekulleri `is_kuyrugu_molekulleri.smi` olarak
                # yaziyor), yani sayfada molekullerine ad veren kullanici o
                # adlari sonucta HIC goremiyordu. Bos sutun "veri yok" diye
                # okunur (kusur 35'in ailesi).
                #
                # .smi'de ikinci alan, bicimin tanimi geregi molekulun
                # ADI/kimligi; baska bir ad alani YOK. Bu yuzden ayni etiket
                # ikisine de yaziliyor. Alan yoksa ad UYDURULMUYOR: kimlik
                # uretilmis bir sira numarasi aliyor, ad BOS kaliyor --
                # bos hucre, uydurma bir addan durusttur.
                etiket = parts[1] if len(parts) > 1 else ""
                records.append({"raw_smiles": parts[0],
                                "source_id": etiket or f"SMI_{i}",
                                "source_name": etiket})
            return records

        reader = csv.DictReader(fh, delimiter=delim)
        cols = reader.fieldnames or []
        smi_col = pick_column(cols, SMILES_COL_CANDIDATES)
        if smi_col is None:
            raise ValueError(
                f"{path.name} icinde SMILES kolonu bulunamadi. Kolonlar: {cols[:25]}"
            )
        id_col = pick_column([c for c in cols if c != smi_col], NAME_COL_CANDIDATES)
        print(f"    tablo okundu: ayirici='{delim}' smiles='{smi_col}' id='{id_col}'")
        for i, row in enumerate(reader):
            if max_records and len(records) >= max_records:
                break
            smi = (row.get(smi_col) or "").strip()
            if not smi:
                continue
            records.append({
                "raw_smiles": smi,
                "source_id": (row.get(id_col) or f"ROW_{i}").strip() if id_col else f"ROW_{i}",
                "source_name": (row.get("name") or row.get("Name") or "").strip(),
            })
    return records


# ============================================================================
# 4. RDKit standartlaştırma + 3B konformer
# ============================================================================

_STD_CACHE: Dict[str, Any] = {}


def _standardizers():
    if "ready" not in _STD_CACHE:
        from rdkit.Chem.MolStandardize import rdMolStandardize

        _STD_CACHE["lfc"] = rdMolStandardize.LargestFragmentChooser()
        _STD_CACHE["uncharger"] = rdMolStandardize.Uncharger()
        _STD_CACHE["ready"] = True
    return _STD_CACHE


def standardize_smiles(smiles: str, neutralize: bool = True) -> Optional[str]:
    """
    Tuz/çözücü temizliği + yük nötralizasyonu + kanonik SMILES.
    Başarısızsa None döner (sessizce atılır, sayısı rapor edilir).
    """
    from rdkit import Chem
    from rdkit.Chem.MolStandardize import rdMolStandardize

    if not smiles or not isinstance(smiles, str):
        return None
    try:
        mol = Chem.MolFromSmiles(smiles.strip())
        if mol is None:
            return None
        mol = rdMolStandardize.Cleanup(mol)          # normalize + metal ayirma + sanitize
        st = _standardizers()
        mol = st["lfc"].choose(mol)                  # en buyuk parca = tuz/cozucu atildi
        if neutralize:
            mol = st["uncharger"].uncharge(mol)
        Chem.SanitizeMol(mol)
        if mol.GetNumAtoms() == 0:
            return None
        # element ve boyut kontrolu
        heavy = mol.GetNumHeavyAtoms()
        if heavy < config.MIN_HEAVY_ATOMS or heavy > config.MAX_HEAVY_ATOMS:
            return None
        for atom in mol.GetAtoms():
            if atom.GetSymbol() not in config.ALLOWED_ELEMENTS:
                return None
        Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
        return Chem.MolToSmiles(mol, isomericSmiles=True, canonical=True)
    except Exception:
        return None


def tqdm_kwargs() -> Dict[str, Any]:
    """tqdm icin ortama gore ek ayarlar.

    DÜZELTME: tqdm ilerlemeyi '\\r' ile yeniler. Çıktı bir boruya gidince
    (Colab'da öyle) her yenileme AYRI SATIR olarak görünüyor ve tek bir
    ilerleme çubuğu günlüğe yüzlerce satır basıyordu. tty yoksa yenileme
    aralığı config.PROGRESS_INTERVAL_S'ye çekilir.
    """
    try:
        tty = bool(sys.stderr.isatty())
    except Exception:  # noqa: BLE001
        tty = False
    if tty:
        return {}
    return {"mininterval": float(config.PROGRESS_INTERVAL_S), "miniters": 1,
            "ascii": True, "ncols": 72, "dynamic_ncols": False}


def embed_molecule(smiles: str, seed: int = config.RANDOM_SEED,
                   n_confs: int = config.N_CONFORMERS, add_hs: bool = True,
                   budget_s: Optional[float] = None):
    """
    ETKDGv3 ile 3B gömme + MMFF94 optimizasyonu.
    Dönen: (mol_with_3D, enerji) veya (None, None).

    budget_s: denemeler ARASINDA kontrol edilen yumuşak süre bütçesi. Süre
    dolmuşsa kalan denemeler yapılmaz. Tek bir denemenin kendisi uzun sürerse
    bu sınır yetmez; sert sınır embed_dataframe'deki alt süreç zaman aşımıdır.
    """
    from rdkit import Chem
    from rdkit.Chem import AllChem

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None, None
    mol = Chem.AddHs(mol) if add_hs else mol

    def _params(rnd: bool, s: int):
        p = AllChem.ETKDGv3()
        p.randomSeed = int(s)
        p.useSmallRingTorsions = True
        p.maxIterations = 0           # 0 = RDKit varsayilani (10 x atom sayisi)
        p.enforceChirality = True
        p.useRandomCoords = rnd
        return p

    # DÜZELTME: config.EMBED_MAX_ATTEMPTS artik gercekten kullaniliyor; zor
    # makrosiklik dogal urunlerde tek deneme sik sik basarisiz oluyordu.
    if budget_s is None:
        budget_s = float(getattr(config, "EMBED_ATTEMPT_BUDGET_S", 45))
    t_bas = time.time()
    cids: Any = []
    for attempt in range(max(1, int(config.EMBED_MAX_ATTEMPTS))):
        rnd = attempt > 0                     # ilk deneme ETKDG, sonrakiler rastgele koordinat
        cids = AllChem.EmbedMultipleConfs(
            mol, numConfs=max(1, n_confs), params=_params(rnd, seed + attempt))
        if len(cids) > 0:
            break
        # DÜZELTME: süre bütçesi dolduysa kalan denemeleri yapma. 10 deneme x
        # (10 x atom sayısı) iterasyon, zor makrosikliklerde tek molekülü
        # 15+ dakika sürdürüyordu.
        if budget_s > 0 and (time.time() - t_bas) >= budget_s:
            break
    if len(cids) == 0:
        return None, None
    energy = None
    try:
        if AllChem.MMFFHasAllMoleculeParams(mol):
            res = AllChem.MMFFOptimizeMoleculeConfs(
                mol, maxIters=config.MMFF_MAX_ITERS, mmffVariant="MMFF94s")
            energies = [e for conv, e in res]
            best = int(np.argmin(energies))
            energy = float(energies[best])
            if len(cids) > 1:
                keep = cids[best]
                conf = Chem.Conformer(mol.GetConformer(keep))
                mol.RemoveAllConformers()
                conf.SetId(0)
                mol.AddConformer(conf, assignId=True)
        else:  # MMFF parametresi yoksa UFF ile
            AllChem.UFFOptimizeMoleculeConfs(mol, maxIters=config.MMFF_MAX_ITERS)
    except Exception:
        pass
    return mol, energy


def _embed_worker(args):
    """Alt süreçte koşan gömme işi. Modül düzeyinde olmalı (pickle edilebilsin).

    RDKit Mol nesnesi yerine ToBinary() döndürülür: konformerler dahil her şeyi
    taşır ve sürüm/pickle ayarlarına bağlı değildir.
    """
    smi, seed, n_confs, butce = args
    mol, energy = embed_molecule(smi, seed=seed, n_confs=n_confs, budget_s=butce)
    if mol is None:
        return None
    return mol.ToBinary(), energy


def _embed_pool(baglam):
    """Tek iscilik havuz ac ve ISIT.

    DÜZELTME: 'spawn' kullanan platformlarda işçi, ilk görevde rdkit'i içe
    aktarıyor (saniyeler sürer). Isıtma olmadan bu süre ilk molekülün zaman
    aşımına yazılıp molekül haksız yere atlanıyordu. 'fork'ta isıtma neredeyse
    bedava, o yüzden her iki yolda da yapılıyor.
    """
    havuz = baglam.Pool(processes=1)
    try:
        havuz.apply_async(_embed_worker, (("CCO", 42, 1, 1.0),)).get(300)
    except Exception:  # noqa: BLE001
        pass
    return havuz


def embed_dataframe(df, out_sdf: Path, smiles_col: str = "smiles",
                    id_col: str = "cmnpd_id",
                    prop_cols: Sequence[str] = (),
                    timeout_s: Optional[float] = None,
                    mp_method: Optional[str] = None) -> Dict[str, Any]:
    """
    Bir DataFrame'in tüm satırları için ETKDGv3 + MMFF94 3B konformer üretip
    SDF'e yazar. Aşama 1 ve Aşama 2 aynı kod yolunu kullanır.

    DÜZELTME (KRİTİK): her molekül ayrı bir alt süreçte gömülür ve timeout_s
    saniyede bitmezse süreç ÖLDÜRÜLÜR. Eskiden tek bir zor makrosiklik tüm
    pipeline'ı süresiz kilitliyordu (Colab'da 13+ dakika gözlendi). RDKit'in
    C++ döngüsü Python sinyal işleyicilerini çalıştırmadığı için signal.alarm
    ya da thread ile kesmek işe yaramaz; süreç öldürmek tek güvenilir yoldur.

    Atlanan moleküller sessizce kaybolmaz: kimlikleri hem uyarı olarak basılır
    hem dönen sözlükte 'timeout_ids' olarak verilir.
    """
    from rdkit import Chem

    if timeout_s is None:
        timeout_s = float(getattr(config, "EMBED_TIMEOUT_S", 120))
    butce = min(float(getattr(config, "EMBED_ATTEMPT_BUDGET_S", 45)),
                max(1.0, timeout_s * 0.6))

    # Sert zaman asimi icin alt surec havuzu. fork en ucuzu (Linux/Colab);
    # Windows'ta fork yok, orada yumusak butce ile devam edilir.
    baglam = None
    havuz = None
    if timeout_s and timeout_s > 0:
        # fork en ucuzu (Linux/Colab). Windows'ta fork yok; spawn da calisiyor
        # (isitma sayesinde), cagiran modulde __main__ korumasi oldugu icin.
        # Havuz kurulamazsa asagida yumusak butceye dusuluyor.
        yontem = mp_method or ("fork" if hasattr(os, "fork") else "spawn")
        if yontem:
            try:
                baglam = multiprocessing.get_context(yontem)
                havuz = _embed_pool(baglam)
            except Exception as exc:  # noqa: BLE001
                warn(f"alt surec havuzu kurulamadi ({type(exc).__name__}: {exc}); "
                     f"sert zaman asimi devre disi")
                baglam = havuz = None
    if havuz is None:
        warn(f"molekul basina SERT zaman asimi yok (bu platformda fork yok); "
             f"yalnizca {butce:.0f}s yumusak butce uygulanacak")

    mols: List[Any] = []
    props: List[Dict[str, Any]] = []
    zaman_asimi: List[str] = []
    hatali: List[str] = []
    try:
        from tqdm.auto import tqdm

        it = tqdm(df.itertuples(index=False), total=len(df),
                  desc="3B konformer (ETKDGv3+MMFF94)", **tqdm_kwargs())
    except Exception:
        it = df.itertuples(index=False)

    try:
        for sira, row in enumerate(it):
            smi = getattr(row, smiles_col, None)
            if not smi:
                continue
            name = str(getattr(row, id_col, f"MOL_{sira}"))
            istek = (smi, int(config.RANDOM_SEED), max(1, int(config.N_CONFORMERS)),
                     butce)
            if havuz is not None:
                try:
                    sonuc = havuz.apply_async(_embed_worker, (istek,)).get(timeout_s)
                except multiprocessing.TimeoutError:
                    # Takilan surec oldurulur ve havuz yenilenir.
                    zaman_asimi.append(name)
                    try:
                        havuz.terminate()
                        havuz.join()
                    except Exception:  # noqa: BLE001
                        pass
                    try:
                        havuz = _embed_pool(baglam)
                    except Exception as exc:  # noqa: BLE001
                        warn(f"havuz yenilenemedi ({type(exc).__name__}); "
                             f"kalan molekuller ayni surecte gomulecek")
                        havuz = None
                    continue
                except Exception as exc:  # noqa: BLE001
                    hatali.append(f"{name} ({type(exc).__name__})")
                    continue
            else:
                try:
                    sonuc = _embed_worker(istek)
                except Exception as exc:  # noqa: BLE001
                    hatali.append(f"{name} ({type(exc).__name__})")
                    continue
            if sonuc is None:
                continue
            ikili, energy = sonuc
            mol = Chem.Mol(ikili)
            mol.SetProp("_Name", name)
            p = {id_col: name, "smiles": smi,
                 "mmff_energy": "" if energy is None else f"{energy:.3f}"}
            for c in prop_cols:
                if hasattr(row, c):
                    p[c] = getattr(row, c)
            mols.append(mol)
            props.append(p)
    finally:
        if havuz is not None:
            try:
                havuz.terminate()
                havuz.join()
            except Exception:  # noqa: BLE001
                pass

    if zaman_asimi:
        warn(f"{len(zaman_asimi)} molekul {timeout_s:.0f}s icinde 3B konformer "
             f"uretemedi ve ATLANDI (docking'e girmeyecek): "
             + ", ".join(zaman_asimi[:8])
             + (" ..." if len(zaman_asimi) > 8 else ""))
    if hatali:
        warn(f"{len(hatali)} molekulde gomme hatasi: " + ", ".join(hatali[:8]))

    n = write_sdf(mols, out_sdf, props)
    return {"embedded": int(n), "failed": int(len(df) - n), "sdf": str(out_sdf),
            "timeout": len(zaman_asimi), "timeout_ids": zaman_asimi[:50],
            "embed_errors": len(hatali),
            "timeout_s": float(timeout_s), "budget_s": float(butce)}


def save_fig(fig, name: str, dpi: int = 150) -> Path:
    config.ensure_dirs()
    path = config.FIG_DIR / name
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    try:
        import matplotlib.pyplot as plt

        plt.close(fig)
    except Exception:
        pass
    print(f"    grafik: {path}")
    return path


def save_placeholder_fig(name: str, message: str) -> Optional[Path]:
    """
    Veri olmadığı için üretilemeyen grafiğin yerine, nedenini yazan bir figür
    kaydeder.

    DÜZELTME: çizim fonksiyonları veri yoksa sessizce `return` ediyordu; bu
    yüzden not defteri hücreleri (GNINA/PLIP kurulamadığında, yani belgelerin
    "zarif düşer" dediği senaryoda) FileNotFoundError ile patlıyordu. Artık her
    zaman bir dosya oluşur ve üzerinde sebebi yazar.
    """
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(8, 3))
        ax.axis("off")
        ax.text(0.5, 0.6, "GRAFIK URETILEMEDI", ha="center", va="center",
                fontsize=15, color="crimson", weight="bold")
        ax.text(0.5, 0.3, message, ha="center", va="center", fontsize=10,
                wrap=True)
        return save_fig(fig, name)
    except Exception as exc:  # noqa: BLE001
        warn(f"yer tutucu grafik yazilamadi ({name}): {exc}")
        return None


def sanitize_for_write(mol) -> Optional[Any]:
    """
    SDWriter'ın ihtiyaç duyduğu halka bilgisini garanti eder.

    DÜZELTME (kritik): `SDMolSupplier(sanitize=False)` ile okunan moleküllerde
    RingInfo kurulmaz; `SDWriter.write()` kekülizasyon sırasında
    "Pre-condition Violation: RingInfo not initialized" ile patlar. Aşama 5
    GNINA parçalarını tam olarak böyle yazıyordu.
    """
    from rdkit import Chem

    if mol is None:
        return None
    try:
        m = Chem.Mol(mol)
        Chem.SanitizeMol(m)
        return m
    except Exception:
        pass
    try:                                   # en azindan yazilabilir hale getir
        m = Chem.Mol(mol)
        m.UpdatePropertyCache(strict=False)
        Chem.FastFindRings(m)
        return m
    except Exception as exc:  # noqa: BLE001
        warn(f"molekul yazilabilir hale getirilemedi: {type(exc).__name__}")
        return None


def write_sdf(mols: Sequence[Any], path: Path, props: Optional[List[Dict[str, Any]]] = None) -> int:
    from rdkit import Chem

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = Chem.SDWriter(str(path))
    n = 0
    for i, mol in enumerate(mols):
        if mol is None:
            continue
        if props and i < len(props):
            for k, v in props[i].items():
                if v is None:
                    continue
                mol.SetProp(str(k), str(v))
        safe = sanitize_for_write(mol)
        if safe is None:
            continue
        try:
            writer.write(safe)
        except Exception as exc:  # noqa: BLE001
            warn(f"SDF'e yazilamadi ({i}. molekul): {type(exc).__name__}: {exc}")
            continue
        n += 1
    writer.close()
    return n


# ============================================================================
# 5. Tanımlayıcılar + CNS MPO istenirlik
# ============================================================================

def descriptors(smiles: str) -> Optional[Dict[str, float]]:
    from rdkit import Chem
    from rdkit.Chem import Crippen, Descriptors, Lipinski, rdMolDescriptors

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    d = {
        "MW": float(Descriptors.MolWt(mol)),
        "cLogP": float(Crippen.MolLogP(mol)),
        "TPSA": float(rdMolDescriptors.CalcTPSA(mol)),
        "HBD": int(Lipinski.NumHDonors(mol)),
        "HBA": int(Lipinski.NumHAcceptors(mol)),
        "RotB": int(Lipinski.NumRotatableBonds(mol)),
        "RingCount": int(rdMolDescriptors.CalcNumRings(mol)),
        "AromaticRings": int(rdMolDescriptors.CalcNumAromaticRings(mol)),
        "HeavyAtoms": int(mol.GetNumHeavyAtoms()),
        "FormalCharge": int(Chem.GetFormalCharge(mol)),
        "FractionCSP3": float(rdMolDescriptors.CalcFractionCSP3(mol)),
        "MolMR": float(Crippen.MolMR(mol)),
        "QED": float(_qed(mol)),
        "StereoCenters": int(rdMolDescriptors.CalcNumAtomStereoCenters(mol))
        if _can_count_stereo(mol) else -1,
    }
    # A81 (26 Aralik 2026): belirtilmemis stereo ogeleri molekul BASINA
    # gorunur oluyor. ELEMEZ, yalnizca etiketler. Ayrinti: stereo_durumu().
    d.update(_stereo_say(mol))
    # Ghose ve Muegge kurallari icin gereken sayimlar (bkz. src/filtreler.py).
    # DIKKAT: Ghose'un olcutu "number of atoms", yani HIDROJEN DAHIL tum
    # atomlar. `GetNumHeavyAtoms` ile karistirmak kurali sistematik olarak
    # gevsetir: hidrojenler sayilmayinca molekul alt sinira (20) daha kolay
    # uyar. Bu yuzden hidrojenler ACIKCA ekleniyor.
    molh = Chem.AddHs(mol)
    d["atom_sayisi"] = int(molh.GetNumAtoms())
    d["karbon_sayisi"] = int(sum(1 for a in mol.GetAtoms()
                                 if a.GetSymbol() == "C"))
    # Heteroatom = karbon ve hidrojen DISINDAKI atomlar (Muegge'nin olcutu).
    d["heteroatom_sayisi"] = int(sum(1 for a in mol.GetAtoms()
                                     if a.GetSymbol() not in ("C", "H")))
    return d


def _can_count_stereo(mol) -> bool:
    try:
        from rdkit.Chem import rdMolDescriptors

        rdMolDescriptors.CalcNumAtomStereoCenters(mol)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# A81 (26 Aralik 2026) — STEREO GORUNURLUGU
# ---------------------------------------------------------------------------

STEREO_ALANLARI = ("stereo_merkez_toplam", "stereo_merkez_belirsiz",
                   "stereo_bag_toplam", "stereo_bag_belirsiz")


def _stereo_say(mol) -> Dict[str, int]:
    """Bir RDKit molekulunde stereo ogelerini sayar (okunamazsa hepsi -1).

    -1 "bakilamadi" demektir, 0 "bakildi, temiz" demektir. Ikisi AYRI
    yazilir (YENILIK_DENETIMI.md E3 ilkesi): "bakilmadi" ile "bakildi,
    bir sey yok" ayni sey degildir ve ayni sayiya sikistirilmaz.
    """
    from rdkit import Chem

    bos = {k: -1 for k in STEREO_ALANLARI}
    if mol is None:
        return bos
    try:
        ogeler = Chem.FindPotentialStereo(mol)
    except Exception:  # noqa: BLE001
        return bos
    a_t = a_b = b_t = b_b = 0
    for oge in ogeler:
        tur = str(oge.type)
        belirtilmis = str(oge.specified) == "Specified"
        if tur.startswith("Atom"):
            a_t += 1
            if not belirtilmis:
                a_b += 1
        elif tur.startswith("Bond"):
            b_t += 1
            if not belirtilmis:
                b_b += 1
    return {"stereo_merkez_toplam": int(a_t),
            "stereo_merkez_belirsiz": int(a_b),
            "stereo_bag_toplam": int(b_t),
            "stereo_bag_belirsiz": int(b_b)}


def stereo_durumu(smiles: Optional[str]) -> Dict[str, int]:
    """SMILES'taki stereo ogelerini sayar: kac tane var, kaci BELIRTILMEMIS.

    NEDEN VAR (A81, 26 Aralik 2026). Denizel dogal urunler stereo merkez
    bakimindan zengin. Bir SMILES'ta merkez BELIRTILMEMISSE 3B konformer
    uretimi (`embed_molecule`, `enforceChirality = True`) o merkez icin
    kendiliginden bir yon secer; molekul, hicbir etiket tasimadan, KEYFI
    bir stereoizomer olarak yerlestirilir. Kural 7 "hicbir molekul
    sessizce kaybolmaz/kazanmaz" dedigi icin bu sayi molekul BASINA
    yaziliyor. Bu bir KAPI DEGIL, bir ETIKETTIR: hicbir molekul bu yuzden
    elenmez.

    OLCULDU (26 Aralik 2026, 4206 standartlastirilmis molekul,
    `egfr/_yedek_tam_4206/interim/cmnpd_standardized.csv`):
      * 1319 molekulde (%31,36) en az bir belirtilmemis stereo ogesi var
      * 3693 atom merkezi belirtilmemis (toplam 21657 merkezin icinden)
      * 51 cift bag (E/Z) belirtilmemis (toplam 4154 bagin icinden)
      * 261 molekulde hic stereo ogesi yok
    Yani bu kucuk bir kose durumu degil, kutuphanenin ucte biri.

    Donen sozluk (SMILES okunamazsa her alan -1 = "bakilamadi"):
      stereo_merkez_toplam   -- olasi atom stereo merkezi (belirtilmis + degil)
      stereo_merkez_belirsiz -- bunlardan BELIRTILMEMIS olanlar
      stereo_bag_toplam      -- olasi cift bag (E/Z) stereosu
      stereo_bag_belirsiz    -- bunlardan BELIRTILMEMIS olanlar

    `Chem.FindPotentialStereo` kullaniliyor, cunku atomu da bagi da TEK
    cagrida veriyor (eski `CalcNumUnspecifiedAtomStereoCenters` yalnizca
    atoma bakiyor, E/Z'yi hic gormuyor). Atom tarafinda ikisi 4206
    molekulun 4206'sinda birebir ayni cikti (olculdu). TOPLAM sayida
    `CalcNumAtomStereoCenters` 3 molekulde sifir diyor (CMNPD19627,
    CMNPD19628, CMNPD14674 -- simetrik disulfur makrosiklikleri), bu
    yuzden "ikisi ayni sey" diye yazmiyorum; burada FindPotentialStereo
    esas aliniyor.
    """
    from rdkit import Chem

    if not smiles or not isinstance(smiles, str):
        return {k: -1 for k in STEREO_ALANLARI}
    return _stereo_say(Chem.MolFromSmiles(smiles.strip()))


def stereo_notu(d: Optional[Dict[str, Any]]) -> str:
    """Sayilari kullanicinin okuyacagi tek cumleye cevirir."""
    if not d:
        return "stereo: bakilmadi"
    try:
        a_t = int(d.get("stereo_merkez_toplam", -1))
        a_b = int(d.get("stereo_merkez_belirsiz", -1))
        b_t = int(d.get("stereo_bag_toplam", -1))
        b_b = int(d.get("stereo_bag_belirsiz", -1))
    except (TypeError, ValueError):
        return "stereo: bakilmadi"
    if a_b < 0 or a_t < 0:
        return "stereo: bakilmadi"
    if a_t == 0 and b_t == 0:
        return "stereo merkezi yok"
    if a_b == 0 and b_b <= 0:
        return f"stereo tam belirtilmis ({a_t} merkez, {b_t} cift bag)"
    parcalar = []
    if a_b > 0:
        parcalar.append(f"{a_b}/{a_t} merkez")
    if b_b > 0:
        parcalar.append(f"{b_b}/{b_t} cift bag")
    return "stereo BELIRSIZ: " + ", ".join(parcalar)


def _qed(mol) -> float:
    try:
        from rdkit.Chem import QED

        return QED.qed(mol)
    except Exception:
        return float("nan")


def _desir_decreasing(x: float, good: float, bad: float) -> float:
    """x<=good -> 1.0, x>=bad -> 0.0, arada doğrusal."""
    if x <= good:
        return 1.0
    if x >= bad:
        return 0.0
    return float((bad - x) / (bad - good))


def _desir_hump(x: float, a: float, b: float, c: float, d: float) -> float:
    """<=a -> 0, [b,c] -> 1, >=d -> 0 (trapez)."""
    if x <= a or x >= d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if a < x < b:
        return float((x - a) / (b - a))
    return float((d - x) / (d - c))


def cns_mpo4(desc: Dict[str, float]) -> Dict[str, float]:
    """
    CNS MPO (Wager ve ark. 2010) — 4 parametreli YÜZEY (surrogate) versiyonu.
    Orijinal 6 parametreli skor ClogD(7.4) ve en bazik pKa ister; bu iki değer
    deneysel/ticari tahmin aracı gerektirdiği için burada HESAPLANMAZ ve
    skor 0-4 aralığında (normalize 0-1) 'cns_mpo4' olarak AÇIKÇA etiketlenir.
    Tam 6 parametreli MPO isteyen kullanıcı SwissADME/ADMETlab CSV'sini
    02_bbb_admet.py --external-admet ile birleştirebilir.
    """
    d_mw = _desir_decreasing(desc["MW"], 360.0, 500.0)
    d_logp = _desir_decreasing(desc["cLogP"], 3.0, 5.0)
    d_tpsa = _desir_hump(desc["TPSA"], 20.0, 40.0, 90.0, 120.0)
    d_hbd = _desir_decreasing(float(desc["HBD"]), 0.5, 3.5)
    total = d_mw + d_logp + d_tpsa + d_hbd
    return {
        "mpo_d_MW": d_mw, "mpo_d_cLogP": d_logp,
        "mpo_d_TPSA": d_tpsa, "mpo_d_HBD": d_hbd,
        "cns_mpo4": float(total), "cns_mpo4_norm": float(total / 4.0),
    }


def rule_flags(desc: Dict[str, float]) -> Dict[str, Any]:
    """
    Lipinski / Veber / BBB kural kapısı + ilaç-benzerliği kapısı.

    `ilac_benzeri_ok` CNS OLMAYAN hedefler için eleme kapısıdır: BBB kapısını
    beyin dışı bir hedefe uygulamak molekülleri YANLIŞ gerekçeyle eler
    (TPSA<=120 sınırı bir VEGFR2 inhibitörü için bir kusur değildir).
    """
    r = config.BBB_RULES
    lip_viol = sum([
        desc["MW"] > 500, desc["cLogP"] > 5,
        desc["HBD"] > 5, desc["HBA"] > 10,
    ])
    # TEK KAYNAK (A48): esikler `src/filtreler.py` icindeki VEBER
    # sozlugunden okunuyor. Eskiden 10 ve 140 BURAYA da elle yazilmisti;
    # biri degisse oteki sessizce eski sinirla olcmeye devam ederdi.
    # `filtreler` yalnizca standart kutuphaneyi import ediyor, dongu yok.
    import filtreler as _filt  # noqa: PLC0415
    # A64 (26 Aralik 2026, Arat'in karari): makalenin olcutu (2) bir
    # "YA DA"dir -- kutupsal yuzey <= 140 A^2 YA DA hidrojen bagi
    # verici+alici <= 12. Eskiden yalnizca birinci dal uygulaniyordu,
    # yani kural makaledekinden daha sikiydi ve 4 268 moleküllük CMNPD
    # kutuphanesinde 109 molekulu (%2,55) haksiz yere dusuruyordu.
    # Artik iki dal da var. `veber_alternatif_dal` molekul BASINA
    # gorunur: kutupsal yuzeyden gecemeyip hidrojen bagi sayisindan
    # gecen molekuller isaretlenir, boylece gevseme gizli kalmaz.
    _tpsa_dali = desc["TPSA"] <= _filt.VEBER["tpsa_max"]
    _hbag_dali = (desc["HBD"] + desc["HBA"]
                  <= _filt.VEBER["hbd_hba_toplam_max"])
    veber_ok = (desc["RotB"] <= _filt.VEBER["rotb_max"]
                and (_tpsa_dali or _hbag_dali))
    bbb_rule_ok = (
        desc["MW"] <= r["mw_max"]
        and desc["TPSA"] <= r["tpsa_max"]
        and desc["HBD"] <= r["hbd_max"]
        and desc["HBA"] <= r["hba_max"]
        and r["clogp_min"] <= desc["cLogP"] <= r["clogp_max"]
        and desc["RotB"] <= r["rotb_max"]
        and abs(desc["FormalCharge"]) <= r["abs_charge_max"]
    )
    return {
        "lipinski_violations": int(lip_viol),
        "lipinski_ok": bool(lip_viol <= 1),
        "veber_ok": bool(veber_ok),
        "veber_alternatif_dal": bool(veber_ok and not _tpsa_dali),
        "bbb_rule_ok": bool(bbb_rule_ok),
        "ilac_benzeri_ok": bool(lip_viol <= 1 and veber_ok),
    }


def structural_alerts(smiles: str) -> Dict[str, int]:
    """PAINS / Brenk / NIH uyarıları — doğal ürünlerde sık tetiklenir.

    FİLTRE DEĞİL, BAYRAK. Ölçüldü (4268 molekül, 18 Aralık 2026): PAINS
    %5.4, Brenk %89.4, NIH %44 işaretliyor. Brenk ya da NIH eleme olarak
    kullanılsa denizel kütüphanenin neredeyse tamamı giderdi; gerekçe ve
    kaynaklar `src/filtreler.py` içinde.

    -1 = HESAPLANAMADI (molekül okunamadı ya da RDKit kataloğu yok).
    0 ile karıştırılmamalı: 0 "uyarı yok", -1 "bakılamadı" demek.
    """
    bos = {"pains": -1, "brenk": -1, "nih": -1}
    try:
        from rdkit import Chem
        from rdkit.Chem import FilterCatalog

        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return dict(bos)
        kataloglar = FilterCatalog.FilterCatalogParams.FilterCatalogs
        out = {}
        for key, cat in (("pains", kataloglar.PAINS),
                         ("brenk", kataloglar.BRENK),
                         ("nih", kataloglar.NIH)):
            params = FilterCatalog.FilterCatalogParams()
            params.AddCatalog(cat)
            catalog = FilterCatalog.FilterCatalog(params)
            out[key] = len(catalog.GetMatches(mol))
        return out
    except Exception:
        return dict(bos)


# ============================================================================
# 6. Murcko iskeleti + scaffold_balanced bölme
# ============================================================================

def murcko_scaffold(smiles: str, include_chirality: bool = False) -> str:
    from rdkit.Chem.Scaffolds import MurckoScaffold

    try:
        return MurckoScaffold.MurckoScaffoldSmiles(
            smiles=smiles, includeChirality=include_chirality)
    except Exception:
        return ""


def scaffold_split(smiles_list: Sequence[str],
                   sizes: Tuple[float, float, float] = config.SPLIT_SIZES,
                   balanced: bool = True,
                   seed: int = config.RANDOM_SEED,
                   quiet: bool = False) -> Tuple[List[int], List[int], List[int]]:
    """
    Chemprop'un 'scaffold_balanced' algoritması + iki düzeltme.

    Bileşikler Bemis-Murcko iskeletine göre gruplanır; hiçbir iskelet iki küme
    arasında paylaşılmaz -> sızıntı yok.

    DÜZELTME 1: eşik `n * sizes[1] / 2` idi. `sizes=(0.8, 0.0, 0.2)` ile
    çağrıldığında (Aşama 2'nin BBB modeli tam böyle çağırıyor) eşik 0 oluyor,
    her grup "büyük" sayılıyor ve dengeleme tamamen devre dışı kalıyordu.
    Chemprop'un gerçek kuralı `len(s) > val_size/2 or len(s) > test_size/2`,
    yani eşik `max(val, test)/2`.

    DÜZELTME 2: tek bir iskelet grubu eğitim bütçesinden büyük olduğunda
    (CHEMBL203 kinazolin grubunda gerçekçi bir durum) o grup doğrudan TEST
    setine düşüyor, train boşalıyor ve eğitim çöküyordu. Artık eğitim bütçesini
    tek başına aşan gruplar zorunlu olarak train'e konur (train hedeflenenden
    büyür ama val/test asla boş kalmaz) ve bu durum ekrana basılır.
    """
    n = len(smiles_list)
    groups: Dict[str, List[int]] = defaultdict(list)
    for i, smi in enumerate(smiles_list):
        groups[murcko_scaffold(smi)].append(i)
    index_sets = list(groups.values())

    n_train = sizes[0] * n
    n_val = sizes[1] * n

    # train butcesini tek basina asan gruplar -> zorunlu train
    oversized = [s for s in index_sets if len(s) > n_train]
    index_sets = [s for s in index_sets if len(s) <= n_train]

    if balanced:
        cutoff = max(sizes[1], sizes[2]) * n / 2.0
        big, small = [], []
        for s in index_sets:
            (big if len(s) > cutoff else small).append(s)
        rng = random.Random(seed)
        rng.shuffle(big)
        rng.shuffle(small)
        index_sets = big + small
    else:
        index_sets = sorted(index_sets, key=len, reverse=True)

    train: List[int] = []
    val: List[int] = []
    test: List[int] = []
    for s in oversized:
        train += s
    for s in index_sets:
        if len(train) + len(s) <= n_train:
            train += s
        elif len(val) + len(s) <= n_val:
            val += s
        else:
            test += s

    if not quiet:
        if oversized:
            warn(f"{len(oversized)} iskelet grubu tek basina egitim butcesinden "
                 f"buyuk (en buyugu {max(len(s) for s in oversized)} molekul); "
                 f"val/test bos kalmasin diye zorunlu olarak train'e konuldu. "
                 f"Gercek oran {len(train)}/{len(val)}/{len(test)}.")
        for name, part, want in (("train", train, sizes[0]), ("val", val, sizes[1]),
                                 ("test", test, sizes[2])):
            if want > 0 and len(part) == 0:
                warn(f"'{name}' kumesi BOS kaldi (hedef {want:.0%}); iskelet "
                     f"cesitliligi bu bolme icin yetersiz.")
    return sorted(train), sorted(val), sorted(test)


def scaffold_overlap(sets: Dict[str, Sequence[str]]) -> Dict[str, int]:
    """Kümeler arası paylaşılan iskelet sayısı (0 olmalı)."""
    scaff = {k: {murcko_scaffold(s) for s in v} for k, v in sets.items()}
    keys = list(scaff)
    out = {}
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            out[f"{keys[i]}_vs_{keys[j]}"] = len(scaff[keys[i]] & scaff[keys[j]])
    return out


def morgan_features(smiles_list: Sequence[str], n_bits: int = 2048, radius: int = 2,
                    with_descriptors: bool = True) -> Tuple[np.ndarray, List[int]]:
    """
    Yedek (fallback) model için özellik matrisi: Morgan sayım parmak izi
    (+ 8 fizikokimyasal tanımlayıcı). Geçersiz SMILES'lerin indeksi döner.
    """
    from rdkit import Chem
    from rdkit.Chem import rdFingerprintGenerator

    gen = rdFingerprintGenerator.GetMorganGenerator(radius=radius, fpSize=n_bits)
    rows, bad = [], []
    desc_keys = ["MW", "cLogP", "TPSA", "HBD", "HBA", "RotB", "AromaticRings", "FractionCSP3"]
    for i, smi in enumerate(smiles_list):
        mol = Chem.MolFromSmiles(smi) if smi else None
        if mol is None:
            bad.append(i)
            rows.append(np.zeros(n_bits + (len(desc_keys) if with_descriptors else 0)))
            continue
        fp = np.asarray(gen.GetCountFingerprintAsNumPy(mol), dtype=np.float32)
        if with_descriptors:
            d = descriptors(smi) or {k: 0.0 for k in desc_keys}
            fp = np.concatenate([fp, np.asarray([float(d[k]) for k in desc_keys],
                                                dtype=np.float32)])
        rows.append(fp)
    return np.vstack(rows), bad


def zscore(values: Sequence[float]) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    mask = np.isfinite(arr)
    out = np.full(arr.shape, np.nan)
    if mask.sum() < 2:
        out[mask] = 0.0
        return out
    mu, sd = arr[mask].mean(), arr[mask].std(ddof=0)
    out[mask] = 0.0 if sd == 0 else (arr[mask] - mu) / sd
    return out


# ============================================================================
# 7. PDB / PDBQT yardımcıları
# ============================================================================

WATER_NAMES = {"HOH", "DOD", "WAT", "H2O", "TIP", "SOL"}


def read_pdb_lines(path: Path) -> List[str]:
    return Path(path).read_text(errors="replace").splitlines()


def pdb_field(line: str, start: int, end: int) -> str:
    return line[start:end].strip() if len(line) >= end else line[start:].strip()


def extract_receptor_lines(lines: Sequence[str], chain: Optional[str] = None,
                           drop_waters: bool = True,
                           keep_hetero: Optional[Sequence[str]] = None,
                           report: Optional[Dict[str, Any]] = None) -> List[str]:
    """
    Protein atomları (+ keep_hetero listesindeki HETATM'lar). Su ve ligand atılır.

    DÜZELTME: `keep_hetero` hiçbir çağrı tarafından doldurulmuyordu, yani TÜM
    HETATM kayıtları (yapısal Zn/Mg gibi kofaktörler dahil) SESSİZCE atılıyordu.
    Artık varsayılan liste config.KEEP_HETERO_RESNAMES'ten gelir ve atılan
    hetero rezidü adları `report` sözlüğüne yazılıp çağıran tarafından
    raporlanır — hiçbir şey sessizce kaybolmaz. (1M17'de yalnızca AQ4 + 20 su
    bulunduğu için doğrulanmış atom/rezidü sayıları değişmez.)
    """
    out: List[str] = []
    if keep_hetero is None:
        keep_hetero = config.KEEP_HETERO_RESNAMES
    keep = {h.upper() for h in keep_hetero}
    dropped: Dict[str, int] = defaultdict(int)
    kept_het: Dict[str, int] = defaultdict(int)
    n_altloc = 0
    for ln in lines:
        rec = ln[:6]
        if rec not in ("ATOM  ", "HETATM"):
            continue
        resname = pdb_field(ln, 17, 20).upper()
        ch = pdb_field(ln, 21, 22)
        altloc = ln[16:17].strip()
        if altloc not in ("", "A"):
            n_altloc += 1
            continue
        if drop_waters and resname in WATER_NAMES:
            continue
        if chain and ch and ch != chain:
            continue
        if rec == "HETATM":
            if resname in keep:
                kept_het[resname] += 1
            else:
                dropped[resname] += 1
                continue
        out.append(ln)
    if report is not None:
        report["hetero_dropped"] = dict(dropped)
        report["hetero_kept"] = dict(kept_het)
        report["n_altloc_dropped"] = n_altloc
    return out


def extract_hetero_lines(lines: Sequence[str], resname: str,
                         chain: Optional[str] = None,
                         resnum: Optional[str] = None) -> List[str]:
    """
    Belirli bir HET rezidüsünün atom satırları.

    `resnum` verilmezse AYNI ADI taşıyan TÜM kopyalar döner. Tek zincirli
    1M17'de bu sorun değildi; ama 2HYY'de imatinib (STI) dört kez geçiyor ve
    hepsi birleşince grid kutusu tüm proteini kaplıyordu. Artık kopya seçimi
    yapılabiliyor (bkz. kristal_ligand_sec).
    """
    out = []
    for ln in lines:
        if ln[:6] != "HETATM":
            continue
        if pdb_field(ln, 17, 20).upper() != resname.upper():
            continue
        if chain and pdb_field(ln, 21, 22) and pdb_field(ln, 21, 22) != chain:
            continue
        if resnum is not None and pdb_field(ln, 22, 27) != str(resnum):
            continue
        if ln[16:17].strip() not in ("", "A"):
            continue
        out.append(ln)
    return out


# ===========================================================================
# HEDEF ÇÖZÜMLEME — "hangi ligand, hangi zincir, hangi cep, hangi kontrol"
# ===========================================================================
# Proje artık her reseptörle koşabildiği için bu dört şey SABİT YAZILAMAZ.
# Hedef tanımı bunları verebilir; vermediğinde PDB dosyasının KENDİSİNDEN
# çıkarılır. Çıkarım sonucu docking/hedef_cozum.json'a yazılır: her aşama
# aynı seçimi kullanır, seçimin nasıl yapıldığı raporlanır.

# Kristalizasyon katkıları / tamponlar / kriyoprotektanlar / şekerler:
# ko-kristal ligand DEĞİLLER. Listede olmayan bir katkı maddesi ligand
# sanılabilir — bu yüzden seçim her zaman ekrana basılır ve ikinci aday da
# gösterilir (kullanıcı --kristal-ligand ile düzeltebilir).
COZUCU_HETERO = {
    "GOL", "EDO", "PEG", "PG4", "PGE", "P6G", "1PE", "2PE", "7PE", "12P",
    "MPD", "DMS", "DMF", "SO4", "PO4", "EPE", "TRS", "MES", "IMD", "FMT",
    "ACT", "ACY", "CIT", "FLC", "TLA", "MLA", "MLI", "SCN", "AZI", "NO3",
    "CO3", "BCT", "IOD", "BR", "CL", "FLU", "NA", "K", "LI", "CS", "RB",
    "MG", "CA", "MN", "ZN", "FE", "FE2", "CO", "CU", "CU1", "NI", "CD",
    "HG", "AU", "PT", "GD", "SR", "BA", "AG", "PB", "TL", "YB", "SM", "EU",
    "EOH", "IPA", "ACN", "BME", "DTT", "MRD", "OLC", "LDA", "C8E", "SDS",
    "BOG", "LMT", "HEZ", "PE4", "P33", "D10", "DOD", "ETX", "BU1", "BU3",
    "NAG", "NDG", "BMA", "MAN", "GAL", "GLC", "FUC", "XYS", "SIA", "A2G",
    "UNX", "UNL", "UNK", "DMU", "SIN", "OXL", "PYR", "ACE", "NH2", "NH4",
}

# Kofaktörler: ligand DEĞİLLER ama reseptörde KALMALARI gerekir (katalitik
# cebin parçası). config.KEEP_HETERO_RESNAMES'e hedefin koru_hetero listesi
# üzerinden eklenirler; buradaki liste yalnızca "ligand sanma" filtresidir.
KOFAKTOR_HETERO = {
    "FAD", "FMN", "NAD", "NAI", "NAP", "NDP", "NADPH", "SAM", "SAH", "HEM",
    "HEC", "HEB", "COA", "ACO", "ATP", "ADP", "AMP", "ANP", "ACP", "AGS",
    "GTP", "GDP", "GNP", "PLP", "TPP", "B12", "BTN", "THF", "MTE", "MGD",
    "F43", "SF4", "FES", "FE3", "PQQ", "TDP", "UDP", "UTP", "CTP", "GSH",
    "PLM", "MYR", "RET", "CLA", "BCL", "PHO",
}

LIGAND_MIN_AGIR_ATOM = 6      # bundan küçük HET grubu ligand sayılmaz


def _modifiye_rezidu_kumesi() -> set:
    return {str(r).upper() for r in getattr(config, "MODIFIYE_REZIDULER", ())}


def het_gruplari(lines: Sequence[str]) -> Dict[Tuple[str, str, str], List[str]]:
    """HETATM satırlarını (resname, zincir, rezidü numarası) grubuna böl."""
    gruplar: Dict[Tuple[str, str, str], List[str]] = defaultdict(list)
    for ln in lines:
        if ln[:6] != "HETATM":
            continue
        resname = pdb_field(ln, 17, 20).upper()
        if resname in WATER_NAMES:
            continue
        if ln[16:17].strip() not in ("", "A"):
            continue
        if pdb_field(ln, 76, 78).upper() == "H":
            continue
        gruplar[(resname, pdb_field(ln, 21, 22), pdb_field(ln, 22, 27))].append(ln)
    return dict(gruplar)


def kristal_ligand_adaylari(lines: Sequence[str]) -> List[Dict[str, Any]]:
    """
    Ko-kristal ligand adaylarını büyükten küçüğe sırala.

    Elenme nedeni her aday için saklanır ('neden'), böylece seçim bir kara
    kutu olmaz: ekrana "SO4 atlandi (cozucu)" diye basılabilir.
    """
    modifiye = _modifiye_rezidu_kumesi()
    adaylar: List[Dict[str, Any]] = []
    for (resname, zincir, resnum), grup in het_gruplari(lines).items():
        neden = ""
        if resname in COZUCU_HETERO:
            neden = "cozucu/iyon/seker"
        elif resname in KOFAKTOR_HETERO:
            neden = "kofaktor (reseptorde kalir)"
        elif resname in modifiye:
            neden = "modifiye aminoasit (proteinin parcasi)"
        elif len(grup) < LIGAND_MIN_AGIR_ATOM:
            neden = f"cok kucuk ({len(grup)} agir atom)"
        adaylar.append({
            "resname": resname, "zincir": zincir, "resnum": resnum,
            "n_agir_atom": len(grup), "elendi": bool(neden), "neden": neden,
        })
    adaylar.sort(key=lambda a: (a["elendi"], -a["n_agir_atom"], a["resname"],
                                a["zincir"], a["resnum"]))
    return adaylar


def kristal_ligand_sec(lines: Sequence[str], resname: Optional[str] = None,
                       zincir: Optional[str] = None) -> Dict[str, Any]:
    """
    Ko-kristal ligandı seç. `resname` verilirse yalnızca o aranır (ve
    bulunamazsa HATA verilir — sessizce başka bir ligandla docking yapılmaz).
    """
    adaylar = kristal_ligand_adaylari(lines)
    if resname:
        istenen = resname.upper()
        uygun = [a for a in adaylar if a["resname"] == istenen
                 and (not zincir or a["zincir"] == zincir)]
        if not uygun:
            bulunan = ", ".join(sorted({a['resname'] for a in adaylar})) or "yok"
            raise RuntimeError(
                f"{istenen} ligandi PDB dosyasinda bulunamadi"
                + (f" (zincir {zincir})" if zincir else "")
                + f". Dosyadaki HET kodlari: {bulunan}. "
                "Hedef tanimindaki ligand_resname'i duzelt ya da otomatik "
                "secim icin bos birak.")
        # dict(...) ile KOPYALANIYOR: `adaylar` listesinin bir ogesini
        # dogrudan dondurup icine ayni listeyi koymak dairesel bir yapi
        # uretiyordu ve json.dumps "Circular reference detected" ile
        # patliyordu (onbellek hic yazilamiyordu).
        secim = dict(uygun[0])
        secim["secim_yolu"] = "hedef taniminda verildi"
        secim["kopya_sayisi"] = len(uygun)
        secim["adaylar"] = adaylar
        return secim

    uygun = [a for a in adaylar if not a["elendi"]]
    if not uygun:
        dokum = ", ".join(f"{a['resname']}({a['n_agir_atom']}, {a['neden']})"
                          for a in adaylar[:10]) or "hic HET grubu yok"
        raise RuntimeError(
            "Ko-kristal ligand OTOMATIK secilemedi. Dosyadaki HET gruplari: "
            f"{dokum}. Apo (ligandsiz) bir yapi secmis olabilirsin — grid "
            "kutusu ligandsiz tanimlanamaz. Ligandli bir PDB sec ya da "
            "--kristal-ligand ile HET kodunu elle ver.")
    secim = dict(uygun[0])
    secim["secim_yolu"] = f"otomatik (en cok agir atomlu HET grubu)"
    secim["kopya_sayisi"] = sum(1 for a in uygun
                                if a["resname"] == secim["resname"])
    secim["adaylar"] = adaylar
    return secim


def ligand_zinciri_sec(lines: Sequence[str], lig_lines: Sequence[str],
                       kesme: float = 6.0) -> Dict[str, Any]:
    """
    Ligandla EN ÇOK TEMAS EDEN protein zincirini bul.

    Ligandın kendi zincir harfini kullanmak yeterli değil: bazı yapılarda
    ligand kendi zincirine (örnek 6LU7'de zincir C) yazılır ve o zincirde
    protein atomu neredeyse yoktur. Böyle bir durumda reseptör boş çıkar.
    """
    lig = pdb_coords(lig_lines, heavy_only=True)
    if lig.size == 0:
        return {"zincir": pdb_field(lig_lines[0], 21, 22) if lig_lines else "",
                "temas_sayisi": {}, "secim_yolu": "ligand koordinati yok"}
    sayim: Dict[str, int] = defaultdict(int)
    protein_atom: Dict[str, int] = defaultdict(int)
    for ln in lines:
        if ln[:6] != "ATOM  ":
            continue
        if pdb_field(ln, 76, 78).upper() == "H":
            continue
        ch = pdb_field(ln, 21, 22)
        protein_atom[ch] += 1
        try:
            p = np.array([float(ln[30:38]), float(ln[38:46]), float(ln[46:54])])
        except ValueError:
            continue
        if float(np.min(np.linalg.norm(lig - p, axis=1))) <= kesme:
            sayim[ch] += 1
    if not sayim:
        en_buyuk = max(protein_atom, key=lambda c: protein_atom[c]) if protein_atom else ""
        return {"zincir": en_buyuk, "temas_sayisi": {},
                "secim_yolu": "ligand hicbir zincire temas etmiyor -> en buyuk zincir"}
    sirali = sorted(sayim.items(), key=lambda kv: (-kv[1], kv[0]))
    secili, n = sirali[0]
    sonuc = {"zincir": secili, "temas_sayisi": dict(sirali),
             "secim_yolu": f"ligandla en cok temas eden zincir ({n} atom <= {kesme} A)"}
    if len(sirali) > 1 and sirali[1][1] >= 0.4 * n:
        sonuc["uyari"] = (
            f"ligand zincir arayuzunde: {secili}={n} ama {sirali[1][0]}="
            f"{sirali[1][1]} temas. Tek zincir alinirsa cebin bir yani eksik "
            "kalir; hedef tanimina zincir yazarak sec.")
    return sonuc


def temas_rezidulari(lines: Sequence[str], lig_lines: Sequence[str],
                     kesme: Optional[float] = None,
                     zincir: Optional[str] = None) -> List[str]:
    """Ligandın `kesme` A içindeki protein rezidüleri (yakından uzağa)."""
    if kesme is None:
        kesme = float(getattr(config, "TEMAS_KESME", 4.5))
    lig = pdb_coords(lig_lines, heavy_only=True)
    if lig.size == 0:
        return []
    enyakin: Dict[str, float] = {}
    for ln in lines:
        if ln[:6] != "ATOM  ":
            continue
        if pdb_field(ln, 76, 78).upper() == "H":
            continue
        if zincir and pdb_field(ln, 21, 22) and pdb_field(ln, 21, 22) != zincir:
            continue
        try:
            p = np.array([float(ln[30:38]), float(ln[38:46]), float(ln[46:54])])
        except ValueError:
            continue
        d = float(np.min(np.linalg.norm(lig - p, axis=1)))
        if d > kesme:
            continue
        etiket = f"{pdb_field(ln, 17, 20).upper()}{pdb_field(ln, 22, 26)}"
        if d < enyakin.get(etiket, 1e9):
            enyakin[etiket] = d
    return sorted(enyakin, key=lambda k: enyakin[k])


CHEMBL_HEDEF_URL = "https://www.ebi.ac.uk/chembl/api/data/target/{}.json"


def chembl_hedef_dogrula(chembl_id: str, gen: str = "",
                         pdb_id: str = "") -> Dict[str, Any]:
    """
    ChEMBL kimliğinin GERÇEKTEN beklenen hedef olduğunu doğrula.

    Neden: yanlış bir CHEMBL kimliği sessizce BAŞKA bir proteinin
    biyoaktivite verisini indirir. Model eğitilir, skor üretir, rapor
    yazılır — hiçbir aşama hata vermez. Tek koruma, kimliğin ne olduğunu
    kaynağa sormak.

    `gen` verilmişse ve ChEMBL'in HGNC simgesiyle uyuşmazsa HATA atar.
    Ağ yoksa durum 'dogrulanamadi' olur (koşum durmaz, ama rapora yazılır).
    """
    sonuc: Dict[str, Any] = {"chembl_id": chembl_id, "durum": "dogrulanamadi"}
    try:
        ham = fetch_text(CHEMBL_HEDEF_URL.format(chembl_id), timeout=60, max_mb=16)
        veri = json.loads(ham)
    except Exception as exc:  # noqa: BLE001
        sonuc["hata"] = f"{type(exc).__name__}: {str(exc)[:200]}"
        return sonuc

    bilesenler = veri.get("target_components") or []
    simgeler, pdbler = [], set()
    for b in bilesenler:
        for x in b.get("target_component_xrefs") or []:
            kaynak = x.get("xref_src_db")
            if kaynak in ("PDBe", "PDB"):
                pdbler.add(str(x.get("xref_id") or "").upper())
            elif kaynak == "HGNC":
                simgeler.append(str(x.get("xref_name") or "").upper())
    sonuc.update({
        "durum": "dogrulandi",
        "pref_name": veri.get("pref_name"),
        "organism": veri.get("organism"),
        "target_type": veri.get("target_type"),
        "hgnc": simgeler,
        "n_pdb_xref": len(pdbler),
        "pdb_listede": (pdb_id.upper() in pdbler) if pdb_id else None,
    })
    if gen and simgeler and gen.upper() not in simgeler:
        raise RuntimeError(
            f"HEDEF UYUSMUYOR: {chembl_id} ChEMBL'de '{veri.get('pref_name')}' "
            f"(gen {simgeler}) olarak geciyor, ama hedef tanimi gen={gen} "
            "diyor. Biri yanlis — yanlis kimlikle kosmak BASKA bir proteinin "
            "verisiyle model egitmek demek. Hedef tanimini duzelt.")
    return sonuc


def _kontrol_smiles_liganddan(resname: str, hedef_dizin: Path) -> Optional[str]:
    """Ko-kristal ligandın ideal SDF'inden kanonik SMILES türet."""
    try:
        from rdkit import Chem
    except Exception:  # noqa: BLE001
        return None
    yol = hedef_dizin / f"{resname}_ideal.sdf"
    try:
        if not yol.exists():
            download(f"https://files.rcsb.org/ligands/view/{resname}_ideal.sdf",
                     yol)
        supp = Chem.SDMolSupplier(str(yol), removeHs=True)
        mol = next((m for m in supp if m is not None), None)
        if mol is None:
            return None
        return standardize_smiles(Chem.MolToSmiles(mol)) or Chem.MolToSmiles(mol)
    except Exception as exc:  # noqa: BLE001
        warn(f"{resname} ideal SDF'inden kontrol SMILES'i turetilemedi: "
             f"{type(exc).__name__}")
        return None


def hedef_imzasi() -> Dict[str, Any]:
    h = config.HEDEF
    return {"anahtar": h.anahtar, "chembl_id": h.chembl_id, "pdb_id": h.pdb_id,
            "istenen_ligand": h.ligand_resname, "istenen_zincir": h.zincir,
            "istenen_kontrol": bool(h.kontrol_smiles)}


def hedef_cozumle(force: bool = False, sessiz: bool = False,
                  cevrimici_dogrula: bool = True) -> Dict[str, Any]:
    """
    Hedefin PDB tarafını çözümle ve docking/hedef_cozum.json'a yaz.

    Döndürülen/yazılan alanlar:
      ligand_resname, ligand_zincir, ligand_resnum, ligand_n_atom
      zincir, zincir_secimi, ligand_secim_yolu, ligand_adaylari
      kilit_rezidu (+ temas_kesme), kontrol_smiles, kontrol_adi
      chembl (doğrulama sonucu), korunmayan_kofaktorler
    Önbellek hedef imzası değişmediği sürece yeniden kullanılır.
    """
    config.DOCKING_DIR.mkdir(parents=True, exist_ok=True)
    yol = config.hedef_cozum_yolu()
    imza = hedef_imzasi()
    if yol.exists() and not force:
        try:
            eski = json.loads(yol.read_text(encoding="utf-8"))
            if eski.get("imza") == imza:
                return eski
        except (OSError, ValueError):
            pass

    h = config.HEDEF
    pdb_raw = config.DOCKING_DIR / f"{h.pdb_id}.pdb"
    download(h.pdb_url, pdb_raw, force=force)
    lines = read_pdb_lines(pdb_raw)

    secim = kristal_ligand_sec(lines, h.ligand_resname, h.zincir)
    lig_lines = extract_hetero_lines(lines, secim["resname"],
                                     chain=secim["zincir"],
                                     resnum=secim["resnum"])
    zincir_bilgi = ({"zincir": h.zincir, "temas_sayisi": {},
                     "secim_yolu": "hedef taniminda verildi"} if h.zincir
                    else ligand_zinciri_sec(lines, lig_lines))
    rezidu = temas_rezidulari(lines, lig_lines, zincir=zincir_bilgi["zincir"])

    kontrol_smi = h.kontrol_smiles or _kontrol_smiles_liganddan(
        secim["resname"], config.DOCKING_DIR)
    kontrol_ad = (h.kontrol_adi or
                  (f"{secim['resname']}_kokristal_kontrol" if kontrol_smi
                   else f"{h.ad}_kontrol"))

    korunan = {x.upper() for x in config.KEEP_HETERO_RESNAMES}
    kacirilan = sorted({a["resname"] for a in secim["adaylar"]
                        if a["resname"] in KOFAKTOR_HETERO
                        and a["resname"] not in korunan})

    cozum: Dict[str, Any] = {
        "imza": imza,
        "hedef": h.to_dict(),
        "pdb_id": h.pdb_id,
        "ligand_resname": secim["resname"],
        "ligand_zincir": secim["zincir"],
        "ligand_resnum": secim["resnum"],
        "ligand_n_atom": secim["n_agir_atom"],
        "ligand_kopya_sayisi": secim.get("kopya_sayisi"),
        "ligand_secim_yolu": secim["secim_yolu"],
        "ligand_adaylari": secim["adaylar"][:12],
        "zincir": zincir_bilgi["zincir"],
        "zincir_secimi": zincir_bilgi,
        # DÜZELTME: tek bir "kilit_rezidu" alanı vardı ve kaynağı hedefin
        # literatür etiketiyle yazılıyordu — yani EGFR'de OTOMATİK liste
        # "literatür" diye raporlanıyordu. Artık iki liste ayrı tutuluyor:
        #   temas_rezidu : her hedefte ligandın temas kabuğu (otomatik)
        #   kilit_rezidu : kullanılan liste (literatür varsa o)
        "temas_rezidu": rezidu,
        "kilit_rezidu": list(h.kilit_rezidu) if h.kilit_rezidu else rezidu,
        "temas_kesme": float(getattr(config, "TEMAS_KESME", 4.5)),
        "kilit_rezidu_kaynagi": (h.kilit_rezidu_kaynagi if h.kilit_rezidu
                                 else "otomatik (temas kabugu)"),
        # Literatür listesi varsa otomatik listeyle ÖRTÜŞMESİ: literatür
        # listesinin bu PDB numaralandırmasına uyup uymadığını gösterir.
        "literatur_temas_ortusmesi": (
            sorted(set(h.kilit_rezidu) & set(rezidu)) if h.kilit_rezidu
            else None),
        "literatur_temas_disinda": (
            sorted(set(h.kilit_rezidu) - set(rezidu)) if h.kilit_rezidu
            else None),
        "kontrol_smiles": kontrol_smi,
        "kontrol_adi": kontrol_ad,
        "korunmayan_kofaktorler": kacirilan,
    }
    if cevrimici_dogrula:
        cozum["chembl"] = chembl_hedef_dogrula(h.chembl_id, h.gen, h.pdb_id)

    yol.write_text(json.dumps(cozum, indent=2, ensure_ascii=False),
                   encoding="utf-8")
    if not sessiz:
        hedef_cozum_bildir(cozum)
    return cozum


def hedef_cozum_bildir(cozum: Dict[str, Any]) -> None:
    """Çözümlemeyi ekrana yaz — seçimler sessiz kalmasın."""
    ch = cozum.get("chembl") or {}
    if ch.get("durum") == "dogrulandi":
        check("ChEMBL hedefi", f"{ch.get('pref_name')} ({ch.get('organism')})")
        if ch.get("pdb_listede") is False:
            warn(f"PDB {cozum.get('pdb_id')} bu ChEMBL hedefinin capraz "
                 f"referanslarinda YOK ({ch.get('n_pdb_xref')} yapi listeli). "
                 "Yapi ile biyoaktivite verisi ayni proteine ait olmayabilir — "
                 "dogrula.")
    else:
        warn("ChEMBL hedefi cevrimici DOGRULANAMADI "
             f"({ch.get('hata', 'ag yok')}); kimligin dogru oldugu "
             "VARSAYILIYOR")
    check("ko-kristal ligand",
          f"{cozum['ligand_resname']} (zincir {cozum['ligand_zincir']}, "
          f"{cozum['ligand_n_atom']} agir atom) — {cozum['ligand_secim_yolu']}")
    digerleri = [a for a in cozum.get("ligand_adaylari", [])
                 if not a.get("elendi")
                 and a["resname"] != cozum["ligand_resname"]]
    if digerleri:
        check("secilmeyen ligand adaylari",
              ", ".join(f"{a['resname']}({a['n_agir_atom']})"
                        for a in digerleri[:5]))
        print("    (yanlissa: --kristal-ligand HETKODU)")
    check("reseptor zinciri",
          f"{cozum['zincir']} — {cozum['zincir_secimi'].get('secim_yolu')}")
    if cozum["zincir_secimi"].get("uyari"):
        warn(cozum["zincir_secimi"]["uyari"])
    temas = cozum.get("temas_rezidu") or []
    check(f"ligand temas kabugu ({cozum.get('temas_kesme')} A)",
          f"{len(temas)} rezidu: {', '.join(temas[:8])}"
          + (" ..." if len(temas) > 8 else ""))
    check(f"KULLANILAN kilit rezidu ({cozum['kilit_rezidu_kaynagi']})",
          f"{len(cozum['kilit_rezidu'])} rezidu: "
          f"{', '.join(cozum['kilit_rezidu'][:8])}"
          + (" ..." if len(cozum["kilit_rezidu"]) > 8 else ""))
    disinda = cozum.get("literatur_temas_disinda")
    if disinda is not None:
        ortusen = cozum.get("literatur_temas_ortusmesi") or []
        check("literatur listesi temas kabuguyla ortusuyor",
              f"{len(ortusen)}/{len(cozum['kilit_rezidu'])}",
              ok=not disinda)
        if disinda:
            warn("literatur listesindeki su rezidüler ligandin temas "
                 f"kabugunda DEGIL: {', '.join(disinda)}. Numaralandirma bu "
                 "PDB ile uyusmuyor olabilir ya da bu rezidüler ikinci kabukta.")
    check("pozitif kontrol",
          f"{cozum['kontrol_adi']}" if cozum.get("kontrol_smiles")
          else "YOK (kontrol SMILES'i uretilemedi)",
          ok=bool(cozum.get("kontrol_smiles")))
    if cozum.get("korunmayan_kofaktorler"):
        warn("yapida kofaktor var ama reseptorde KORUNMUYOR: "
             + ", ".join(cozum["korunmayan_kofaktorler"])
             + ". Katalitik cebin parcasiysa hedef tanimina koru_hetero "
               "olarak ekle.")


# ---------------------------------------------------------------------------
# --hedef bayrağı: her aşama betiği aynı şekilde kabul etsin
# ---------------------------------------------------------------------------
def hedef_bayragi_ekle(ap) -> None:
    ap.add_argument("--hedef", type=str, default=None,
                    help="hedef reseptor: katalog anahtari (egfr, vegfr2...), "
                         "CHEMBL279/4ASD kisa bicimi ya da .json dosyasi. "
                         "Liste: python src/hedefler.py")
    ap.add_argument("--kristal-ligand", type=str, default=None,
                    help="ko-kristal ligandin HET kodunu elle ver "
                         "(otomatik secim yanlis sectiyse)")
    ap.add_argument("--zincir", type=str, default=None,
                    help="reseptor zincirini elle ver")


def hedef_bayragini_isle(args, sessiz: bool = True):
    """
    --hedef / --kristal-ligand / --zincir bayraklarını uygula.

    config import anında GBM_HEDEF'e bakar; bayrak argparse'tan SONRA gelir,
    o yüzden hedef burada yeniden bağlanır. Alt süreçlere de aktarılabilmesi
    için GBM_HEDEF ortam değişkeni de güncellenir.
    """
    import dataclasses
    import os as _os

    istek = getattr(args, "hedef", None)
    hedef = config.hedef_sec(istek, sessiz=sessiz)
    degisiklik: Dict[str, Any] = {}
    if getattr(args, "kristal_ligand", None):
        degisiklik["ligand_resname"] = str(args.kristal_ligand).upper()
    if getattr(args, "zincir", None):
        degisiklik["zincir"] = str(args.zincir)
    if degisiklik:
        hedef = dataclasses.replace(hedef, **degisiklik).dogrula()
        config.HEDEF = hedef
        config.LIGAND_RESNAME = hedef.ligand_resname
        config.RECEPTOR_CHAIN = hedef.zincir
        config.LIGAND_IDEAL_SDF_URL = (hedef.ligand_ideal_sdf_url()
                                       if hedef.ligand_resname else None)
    if istek:
        _os.environ["GBM_HEDEF"] = str(istek)
    return hedef


def hedef_satiri() -> str:
    """Banner'larda kullanılan tek satırlık hedef özeti."""
    h = config.HEDEF
    kapi = "BBB" if h.cns else "ilac-benzerligi"
    return (f"{h.ad} — {h.gorunur_ad} | ChEMBL {h.chembl_id} | PDB {h.pdb_id}"
            f" | kapi: {kapi}")


def pdb_coords(lines: Sequence[str], heavy_only: bool = True) -> np.ndarray:
    pts = []
    for ln in lines:
        if ln[:6] not in ("ATOM  ", "HETATM"):
            continue
        elem = pdb_field(ln, 76, 78).upper()
        name = pdb_field(ln, 12, 16)
        if heavy_only and (elem == "H" or (not elem and name.lstrip("0123456789").startswith("H"))):
            continue
        try:
            pts.append([float(ln[30:38]), float(ln[38:46]), float(ln[46:54])])
        except ValueError:
            continue
    return np.asarray(pts, dtype=float)


def compute_box(coords: np.ndarray, buffer: float = config.BOX_BUFFER,
                min_size: float = config.BOX_MIN_SIZE,
                max_size: float = config.BOX_MAX_SIZE) -> Dict[str, float]:
    """
    Grid kutusu: merkez = ligandın ağır atom ağırlık merkezi (belgelenen seçim),
    boyut = o merkezden ligandın EN UZAK atomuna olan mesafe + buffer, iki yöne.

    DÜZELTME: eskiden merkez centroid'den, boyut ise min/max uzanımından
    hesaplanıyordu. İki referans aynı noktaya oturmadığı için, asimetrik
    ligandlarda kutu ligandı (ve dolayısıyla cebin bir kısmını) kapsamıyordu.
    Örnek: x ekseninde 0..20 arası uzanan bir ligandda eski kod
    merkez=3.86 / boyut=30 veriyor, yani kutu -11.1..18.9 — ligandın ucu dışarıda.
    Yeni formül merkezi değiştirmeden kapsamayı garanti eder.

    `size_clamped` alanı, min/max sınırına takılıp kapsamanın bozulup
    bozulmadığını çağıranın denetlemesi için döner.
    """
    if coords.size == 0:
        raise ValueError("Grid kutusu icin koordinat yok (ligand bulunamadi?).")
    center = coords.mean(axis=0)
    half_needed = np.maximum(coords.max(axis=0) - center,
                             center - coords.min(axis=0)) + buffer
    raw = 2.0 * half_needed
    size = np.clip(raw, min_size, max_size)
    clamped = bool(np.any(size < raw - 1e-6))
    lo, hi = center - size / 2.0, center + size / 2.0
    contains = bool(np.all(coords.min(axis=0) >= lo - 1e-6)
                    and np.all(coords.max(axis=0) <= hi + 1e-6))
    if not contains:
        warn(f"grid kutusu ligandi tam kapsamiyor (max_size={max_size} A sinirina "
             f"takildi). config.BOX_MAX_SIZE'i buyut veya BOX_BUFFER'i kucult.")
    return {
        "center_x": round(float(center[0]), 3),
        "center_y": round(float(center[1]), 3),
        "center_z": round(float(center[2]), 3),
        "size_x": round(float(size[0]), 2),
        "size_y": round(float(size[1]), 2),
        "size_z": round(float(size[2]), 2),
        "buffer": float(buffer),
        "size_clamped": clamped,
        "contains_ligand": contains,
    }


def write_pdb(lines: Sequence[str], path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        for i, ln in enumerate(lines, start=1):
            fh.write(ln.rstrip("\n") + "\n")
        fh.write("END\n")
    return path


def split_pdbqt_models(path: Path) -> List[List[str]]:
    """Vina çıktısındaki MODEL bloklarını, dosyadaki sırasıyla ayır."""
    models: List[List[str]] = []
    cur: List[str] = []
    in_model = False
    for ln in Path(path).read_text(errors="replace").splitlines():
        if ln.startswith("MODEL"):
            in_model = True
            cur = []
        elif ln.startswith("ENDMDL"):
            if cur:
                models.append(cur)
            cur = []
            in_model = False
        else:
            cur.append(ln)
    if cur and (not models or in_model):
        models.append(cur)
    return models


def parse_vina_scores(path: Path) -> List[Dict[str, float]]:
    """'REMARK VINA RESULT:  affinity  rmsd_lb  rmsd_ub' satırlarını oku."""
    out = []
    for ln in Path(path).read_text(errors="replace").splitlines():
        if ln.startswith("REMARK VINA RESULT"):
            parts = ln.split(":")[-1].split()
            try:
                out.append({"affinity": float(parts[0]),
                            "rmsd_lb": float(parts[1]),
                            "rmsd_ub": float(parts[2])})
            except (ValueError, IndexError):
                continue
    return out


# ============================================================================
# 8. Meeko: ligand PDBQT üretimi ve PDBQT -> RDKit
# ============================================================================

def mol_to_pdbqt(mol, out_path: Path, name: str = "LIG") -> Tuple[Path, str]:
    """
    3B + hidrojenli RDKit molekülünü PDBQT'ye çevir.
    Yol 1: Meeko (tercih edilen, torsiyon ağacı doğru).
    Yol 2: OpenBabel (yedek).
    Dönen: (yol, kullanılan_arac)
    """
    from rdkit import Chem

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        from meeko import MoleculePreparation

        prep = MoleculePreparation()
        setups = prep.prepare(mol)
        setup = setups[0] if isinstance(setups, (list, tuple)) else setups
        pdbqt_str = None
        try:  # meeko >= 0.5
            from meeko import PDBQTWriterLegacy

            pdbqt_str, ok, err = PDBQTWriterLegacy.write_string(setup)
            if not ok:
                raise RuntimeError(err)
        except ImportError:  # meeko 0.4.x
            pdbqt_str = prep.write_pdbqt_string()
        if pdbqt_str and "ATOM" in pdbqt_str:
            out_path.write_text(pdbqt_str)
            return out_path, "meeko"
    except Exception as exc:  # noqa: BLE001
        print(f"    [uyari] Meeko basarisiz ({type(exc).__name__}: {exc}); OpenBabel'a dusuluyor")

    tmp_sdf = out_path.with_suffix(".sdf")
    w = Chem.SDWriter(str(tmp_sdf))
    w.write(mol)
    w.close()
    obabel = find_binary("obabel")
    run_cmd([obabel, str(tmp_sdf), "-O", str(out_path), "--partialcharge", "gasteiger"])
    return out_path, "obabel"


def _single_model_to_rdkit(model_lines: Sequence[str], workdir: Path, tag: str,
                           template: Optional[Any]) -> Optional[Any]:
    """Tek bir MODEL bloğunu RDKit molekülüne çevir (Meeko -> OpenBabel)."""
    from rdkit import Chem

    one = workdir / f"{tag}.pdbqt"
    one.write_text("\n".join(model_lines) + "\n")

    mol = None
    try:
        from meeko import PDBQTMolecule, RDKitMolCreate

        try:
            pm = PDBQTMolecule.from_file(str(one), skip_typing=True)
        except TypeError:                      # yeni meeko: skip_typing kaldirildi
            pm = PDBQTMolecule.from_file(str(one))
        created = RDKitMolCreate.from_pdbqt_mol(pm)
        mol = next((m for m in created if m is not None), None)
    except Exception:
        mol = None

    if mol is None:                            # OpenBabel yedegi
        obabel = find_binary("obabel", required=False)
        if obabel is not None:
            sdf = one.with_name(one.stem + "_ob.sdf")
            run_cmd([obabel, str(one), "-O", str(sdf)], check_rc=False)
            if sdf.exists() and sdf.stat().st_size > 0:
                sup = Chem.SDMolSupplier(str(sdf), removeHs=False, sanitize=True)
                mol = next((m for m in sup if m is not None), None)
    if mol is None:
        return None

    if template is not None:
        from rdkit.Chem import AllChem

        try:
            return AllChem.AssignBondOrdersFromTemplate(template, Chem.RemoveHs(mol))
        except Exception:
            return mol                         # bag dereceleri atanamadi, ham yapi
    return mol


def pdbqt_to_rdkit(path: Path, template_smiles: Optional[str] = None,
                   max_poses: Optional[int] = None) -> List[Optional[Any]]:
    """
    Vina çıktı PDBQT'sini RDKit moleküllerine çevirir.

    DÖNEN LİSTE DOSYADAKİ 'MODEL' BLOKLARIYLA BİREBİR HİZALIDIR; çevrilemeyen
    poz için None döner. `max_poses` verilirse yalnızca ilk N poz çevrilir
    (sadece en iyi poza ihtiyaç duyan çağrılar için hızlı yol).

    DÜZELTME (kritik): eskiden `[m for m in created if m is not None]` yapılıyor,
    yani çevrilemeyen pozlar listeden SESSİZCE düşüyordu. Çağıran taraflar ise
    `poses[i]` ile `scores[i]`'in aynı Vina moduna ait olduğunu varsayıyordu:
      * 04_docking.redock_validation -> poza YANLIŞ afinite/RMSD etiketleniyordu
      * 04_docking.export_best_poses -> 1. model çevrilemediyse 2. poz, 1. pozun
        skoruyla "en iyi poz" olarak kaydediliyor ve Aşama 5/6 buna dayanıyordu
    Ayrıca Meeko'nun `RDKitMolCreate.from_pdbqt_mol()` fonksiyonu ligand başına
    TEK molekül + poz sayısı kadar conformer döndürür; eski kod bu yüzden
    Meeko yolunda 9 poz yerine 1 poz görüyordu ("tüm pozlar arasında en düşük
    RMSD" ölçütü anlamsızdı). Artık her MODEL tek tek çevrilir.
    """
    from rdkit import Chem

    path = Path(path)
    models = split_pdbqt_models(path)
    if not models:
        return []
    if max_poses is not None:
        models = models[:max_poses]

    template = Chem.MolFromSmiles(template_smiles) if template_smiles else None
    if template_smiles and template is None:
        warn(f"sablon SMILES ayristirilamadi, bag dereceleri atanmayacak: {template_smiles[:60]}")

    out: List[Optional[Any]] = []
    with tempfile.TemporaryDirectory(prefix="pdbqt_poses_") as td:
        wd = Path(td)
        for i, model in enumerate(models):
            out.append(_single_model_to_rdkit(model, wd, f"pose_{i:02d}", template))
    n_bad = sum(1 for m in out if m is None)
    if n_bad:
        warn(f"{path.name}: {n_bad}/{len(out)} poz RDKit'e cevrilemedi "
             f"(liste hizasi korundu, bu pozlar None)")
    return out


# --- A81 (26 Aralik 2026): pozun stereosu girdiyle ayni mi? -----------------
#
# NEDEN VAR. Vina ligandin kovalent yapisini degistirmez; ama poz diske
# PDBQT olarak yazilip geri okunurken yol uzun: SDF -> (Meeko/OpenBabel)
# -> PDBQT -> (Meeko/OpenBabel) -> RDKit. PDBQT'de stereo BAYRAGI YOKTUR,
# yalnizca koordinat vardir; stereo geri okunurken 3B koordinatlardan
# yeniden cikarilir. Bu yolda bir yerde kiralite donerse, molekul girdide
# istenenin AYNASI olarak siralanir ve bunu kimse gormez. Kural 7: hicbir
# sey sessizce olmaz.
#
# OLCULDU (26 Aralik 2026, bes yayin kosumunun pozlari):
#   docking_poses_best.sdf  -> 104 poz: 83 korundu, 21 girdide belirtilmemis,
#                              0 degisti, 0 bakilamadi
#   docking_poses_top3.sdf  -> 312 poz: 249 korundu, 63 girdide belirtilmemis,
#                              0 degisti, 0 bakilamadi
# Yani bugunku kurulumda yol stereoyu KORUYOR. Denetim bir onarim degil,
# bir NOBETCI: sessizce bozulursa haber versin diye duruyor.

STEREO_POZ_DURUMLARI = ("korundu", "degisti", "girdide_belirtilmemis",
                        "bakilamadi", "bakilmadi")


def _belirtilmis_stereo(mol) -> Tuple[Dict[int, str], Dict[Tuple[int, int], str]]:
    """Yalnizca BELIRTILMIS stereo: {atom_idx: 'R'/'S'}, {(i,j): 'STEREOE'...}.

    Belirtilmemis merkezler KASITLI olarak disarida: sablonda belirtilmemis
    bir merkez icin poz zaten kendiliginden bir yon secmistir, onu
    "degisti" saymak yanlis alarm olurdu. O eksiklik ayri bir yerde
    (stereo_durumu) sayiliyor.
    """
    from rdkit import Chem

    Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
    atomlar: Dict[int, str] = {}
    baglar: Dict[Tuple[int, int], str] = {}
    for a in mol.GetAtoms():
        if a.HasProp("_CIPCode"):
            atomlar[a.GetIdx()] = a.GetProp("_CIPCode")
    belirli_bag = (Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOZ,
                   Chem.BondStereo.STEREOCIS, Chem.BondStereo.STEREOTRANS)
    for b in mol.GetBonds():
        if b.GetStereo() in belirli_bag:
            baglar[(b.GetBeginAtomIdx(), b.GetEndAtomIdx())] = str(b.GetStereo())
    return atomlar, baglar


def poz_stereo_denetimi(poz: Optional[Any], template_smiles: Optional[str],
                        en_fazla_eslesme: int = 64) -> Tuple[str, str]:
    """Pozun stereosu girdi SMILES'indakiyle ayni mi? (durum, aciklama).

    Durumlar:
      korundu                -- sablonda belirtilmis her merkez pozda da ayni
      degisti                -- en az biri farkli (poz isaretlenir)
      girdide_belirtilmemis  -- sablonda karsilastirilacak stereo yok
      bakilamadi             -- poz/sablon okunamadi ya da grafikler eslesmedi

    Simetrik molekullerde altyapi eslesmesi birden cok olabilir; o zaman
    HERHANGI biri stereoyu koruyorsa "korundu" denir. Bu bilerek
    TEMKINLI yon: "degisti" ancak hicbir eslesme korumadiginda yazilir,
    yani yanlis alarm vermemeye calisir.
    """
    from rdkit import Chem

    if poz is None or not template_smiles:
        return "bakilamadi", "poz ya da sablon SMILES yok"
    sablon = Chem.MolFromSmiles(str(template_smiles))
    if sablon is None:
        return "bakilamadi", "sablon SMILES okunamadi"
    try:
        p = Chem.RemoveHs(Chem.Mol(poz))
    except Exception:  # noqa: BLE001
        p = Chem.Mol(poz)
    if p.GetNumConformers() == 0:
        return "bakilamadi", "pozda 3B konformer yok"
    try:
        # PDBQT stereo BAYRAGI tasimaz: tek dogru kaynak koordinatlardir.
        Chem.AssignStereochemistryFrom3D(p)
    except Exception as exc:  # noqa: BLE001
        return "bakilamadi", f"3B'den stereo okunamadi: {type(exc).__name__}"

    s_atom, s_bag = _belirtilmis_stereo(sablon)
    if not s_atom and not s_bag:
        return "girdide_belirtilmemis", "sablonda belirtilmis stereo yok"
    p_atom, _ = _belirtilmis_stereo(p)

    try:
        eslesmeler = p.GetSubstructMatches(sablon, uniquify=False,
                                           useChirality=False,
                                           maxMatches=int(en_fazla_eslesme))
    except Exception as exc:  # noqa: BLE001
        return "bakilamadi", f"altyapi eslesmesi yapilamadi: {type(exc).__name__}"
    if not eslesmeler:
        return "bakilamadi", "poz ile sablon grafikleri eslesmedi"

    en_iyi: Optional[Tuple[int, int, int]] = None
    for es in eslesmeler:
        kotu_atom = sum(1 for i, kod in s_atom.items()
                        if p_atom.get(es[i]) != kod)
        kotu_bag = 0
        for (i, j), st in s_bag.items():
            b = p.GetBondBetweenAtoms(es[i], es[j])
            if b is None or str(b.GetStereo()) != st:
                kotu_bag += 1
        toplam = kotu_atom + kotu_bag
        if en_iyi is None or toplam < en_iyi[0]:
            en_iyi = (toplam, kotu_atom, kotu_bag)
        if toplam == 0:
            break
    assert en_iyi is not None
    toplam, kotu_atom, kotu_bag = en_iyi
    if toplam == 0:
        return "korundu", (f"{len(s_atom)} merkez + {len(s_bag)} cift bag "
                           "girdideki gibi")
    return "degisti", (f"{kotu_atom}/{len(s_atom)} merkez ve "
                       f"{kotu_bag}/{len(s_bag)} cift bag girdiden FARKLI")


def symmetry_rmsd(probe, ref) -> float:
    """
    Simetriyle düzeltilmiş, ÜST ÜSTE BİNDİRME YAPMAYAN RMSD (redocking için doğru olan).
    rdMolAlign.CalcRMS hizalama yapmaz; GetBestRMS yapar (kullanılmaz).

    CalcRMS iki molekül arasında altyapı eşleşmesi ister. Bağ dereceleri
    atanamamış bir pozda ilk çağrı başarısız olabileceği için ters sıra da
    denenir; ikisi de olmazsa anlaşılır bir hata yükseltilir (sessizce NaN
    dönülmez).
    """
    from rdkit import Chem
    from rdkit.Chem import rdMolAlign

    p = Chem.RemoveHs(Chem.Mol(probe))
    r = Chem.RemoveHs(Chem.Mol(ref))
    try:
        return float(rdMolAlign.CalcRMS(p, r))
    except Exception as first:
        try:
            return float(rdMolAlign.CalcRMS(r, p))
        except Exception as second:
            raise ValueError(
                f"RMSD hesaplanamadi: poz ve referans molekul grafikleri "
                f"eslesmiyor ({type(first).__name__} / {type(second).__name__}). "
                f"poz atom={p.GetNumAtoms()} ref atom={r.GetNumAtoms()}"
            ) from second


_B36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _tasma_eki(n: int, genislik: int) -> str:
    """Sayaci `genislik` karakterlik, ILK KARAKTERI HARF olan bir eke cevirir.

    Ilk karakterin harf olmasi sart: ondalik yol element harfinden hemen sonra
    her zaman RAKAM yazar, dolayisiyla bu ek hicbir ondalik adla kesismez.
    Onceki deneme duz 36 tabani kullaniyordu ve `_tasma_eki(108, 2)` = "30"
    cikip ondalik "CL30" ile CAKISIYORDU (kendi testim yakaladi).
    """
    taban = 36 ** (genislik - 1)
    kapasite = 26 * taban
    if n >= kapasite:
        raise ValueError(
            f"PDB atom adi sayaci tasti (n={n}, kapasite={kapasite}); "
            f"tekil ad uretilemez.")
    ek = _B36[10 + (n // taban) % 26]          # ilk karakter: A-Z
    k, kuyruk = n % taban, ""
    for _ in range(genislik - 1):              # kalan basamaklar: 36 tabani
        k, mod = divmod(k, 36)
        kuyruk = _B36[mod] + kuyruk
    return ek + kuyruk


def _pdb_atom_name(element: str, index: int) -> str:
    """
    PDB atom adı alanı (kolon 13-16) kuralı: tek harfli element sembolleri
    14. kolondan başlar (" C1 "), iki harfli olanlar 13. kolondan ("CL1 ").
    OpenBabel/PLIP elementi bu hizalamadan çıkarır.

    DÜZELTME (sessiz ad çakışması): sayaç alana sığmadığında ad KIRPILIYORDU.
    Tek harfli elementte alan 3 karakter, yani 120. karbon "C120" yerine
    "C12" oluyor ve 12. karbonla AYNI ada düşüyordu; 100'den fazla hidrojeni
    olan bir lipid (CMNPD'de bol) için bu kaçınılmaz. PDB'de atom adı rezidü
    içinde TEKİL olmak zorundadır, aksi halde bazı ayrıştırıcılar atomları
    birleştirir. Artık sayaç sığmazsa ilk karakteri HARF olan bir taşma eki
    kullanılır; harf/rakam ayrımı sayesinde iki yol birbirine karışamaz.
    Kapasite: tek harfli element 26x1296 = 33 696, iki harfli 26x36 = 936 ad
    (MAX_HEAVY_ATOMS = 120 olduğu için fazlasıyla).
    """
    el = element.upper()[:2]
    if len(el) >= 2:
        ad = f"{el}{index}"
        if len(ad) > 4:
            ad = f"{el}{_tasma_eki(index, 2)}"
        return f"{ad:<4.4s}"
    ad = f"{el}{index}"
    if len(ad) > 4:                      # 4 karakterli ad 13. kolondan baslar
        ad = f"{el}{_tasma_eki(index, 3)}"
    if len(ad) == 4:
        return ad                        # ornek: "C120" / "CA0Z"
    return f" {ad:<3.3s}"


def mol_to_hetatm_pdb(mol, resname: str = "LIG", chain: str = "Z",
                      resnum: int = 1, start_serial: int = 1) -> List[str]:
    """
    RDKit molekülünü PLIP için HETATM satırlarına çevirir.

    DÜZELTME (KRİTİK): eski format dizesinde altLoc (kolon 17) alanı atlanmıştı,
    bu yüzden 17. kolondan sonraki HER alan bir karakter sola kaymıştı:
        resName  -> kolon 17-19  (olmasi gereken 18-20)  => PLIP ligandi 'IG' goruyordu
        chainID  -> kolon 21     (olmasi gereken 22)     => zincir bilgisi BOS kaliyordu
        x/y/z    -> kolon 30-53  (olmasi gereken 31-54)
        element  -> kolon 76-77  (olmasi gereken 77-78)
    PLIP sabit kolonla okuduğu için hetid 'LIG' yerine 'IG' oluyor,
    05_rescoring.parse_plip_xml()'deki `het != "LIG"` filtresi TÜM bağlanma
    bölgelerini atlıyor ve etkileşim profilleri (Jaccard, Met769 H-bağı, kilit
    rezidü kapsamı, ısı haritası) boş çıkıyordu. Ayrıca 8 karakteri tam dolduran
    bir koordinat (ör. -100.123) işaret kaybına yol açıyordu.

    Format artık PDB v3.3'e tam uyumlu ve satırlar 80 karaktere tamamlanıyor.
    """
    conf = mol.GetConformer()
    lines = []
    counts: Dict[str, int] = defaultdict(int)
    resname = f"{str(resname).upper():>3.3s}"
    chain = (str(chain)[:1] or " ")
    for i, atom in enumerate(mol.GetAtoms()):
        pos = conf.GetAtomPosition(i)
        el = atom.GetSymbol()
        counts[el] += 1
        aname = _pdb_atom_name(el, counts[el])
        serial = (start_serial + i) % 100000
        for v, lbl in ((pos.x, "x"), (pos.y, "y"), (pos.z, "z")):
            if not (-999.999 <= v <= 9999.999):
                raise ValueError(
                    f"{lbl} koordinati PDB alanina sigmiyor ({v}); "
                    "molekul kutu disinda olabilir.")
        line = (
            f"HETATM"            # 1-6   kayit adi
            f"{serial:5d}"       # 7-11  serial
            f" "                 # 12    bosluk
            f"{aname}"           # 13-16 atom adi
            f" "                 # 17    altLoc
            f"{resname}"         # 18-20 resName
            f" "                 # 21    bosluk
            f"{chain}"           # 22    chainID
            f"{resnum:4d}"       # 23-26 resSeq
            f" "                 # 27    iCode
            f"   "               # 28-30 bosluk
            f"{pos.x:8.3f}"      # 31-38 x
            f"{pos.y:8.3f}"      # 39-46 y
            f"{pos.z:8.3f}"      # 47-54 z
            f"{1.00:6.2f}"       # 55-60 occupancy
            f"{0.00:6.2f}"       # 61-66 tempFactor
            f"          "        # 67-76 bosluk
            f"{el.upper():>2.2s}"  # 77-78 element
            f"  "                # 79-80 charge
        )
        assert len(line) == 80, f"PDB satiri 80 karakter olmali, {len(line)} uretildi"
        lines.append(line)
    return lines


def renumber_pdb_serials(lines: Sequence[str], start: int = 1) -> List[str]:
    """ATOM/HETATM seri numaralarını 1'den itibaren yeniden numaralandır.

    TER kaydı da PDB v3.3'e göre bir seri numarası TÜKETİR (değeri kendinden
    önceki atomun numarası + 1'dir), bu yüzden burada o numara TER'e de
    yazılır. (Duman testinde yakalandı: ter_record() serial alanını 0 olarak
    bırakıyordu ve hiçbir yerde doldurulmadığı için dosyada 0 kalıyordu.)
    Diğer kayıtlar olduğu gibi korunur."""
    out, serial = [], start
    for ln in lines:
        if ln[:6] in ("ATOM  ", "HETATM"):
            out.append(f"{ln[:6]}{serial % 100000:5d}{ln[11:]}")
            serial += 1
        elif ln[:3] == "TER":
            out.append(f"TER   {serial % 100000:5d}{ln[11:]}")
            serial += 1
        else:
            out.append(ln)
    return out


def ter_record(prev_atom_line: str) -> str:
    """
    Önceki ATOM satırından PDB 'TER' kaydı üret.

    Protein ile ligandı ayırmak için gerekli: TER yoksa bazı ayrıştırıcılar
    (OpenBabel dahil) son protein atomunu ligandın ilk atomuna bağlayabilir ve
    PLIP ligandı proteinin devamı sayar.
    """
    if prev_atom_line[:6] not in ("ATOM  ", "HETATM"):
        raise ValueError(
            "ter_record() yalnizca ATOM/HETATM satiri ile cagrilabilir; "
            f"gelen: {prev_atom_line[:6]!r}. (write_pdb dosyaya 'END' ekler; "
            "read_pdb_lines sonucunu ATOM/HETATM'a filtrelemeyi unutma.)")
    resname = pdb_field(prev_atom_line, 17, 20)
    chain = pdb_field(prev_atom_line, 21, 22) or " "
    resseq_raw = pdb_field(prev_atom_line, 22, 26) or "1"
    icode = prev_atom_line[26:27] if len(prev_atom_line) > 26 else " "
    # resSeq'te ekleme kodu (iCode) veya sayisal olmayan icerik olabilir
    digits = "".join(ch for ch in resseq_raw if ch.isdigit() or ch == "-")
    resseq = int(digits) if digits else 1
    # TER serial alani renumber_pdb_serials() tarafindan doldurulur; buradaki
    # 0 yalnizca yer tutucudur.
    line = (f"TER   {0:5d}      {resname:>3s} {chain:1s}{resseq:4d}"
            f"{icode or ' ':1s}")
    return f"{line:<80.80s}".rstrip()
