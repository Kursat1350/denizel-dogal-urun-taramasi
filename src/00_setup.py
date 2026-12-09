#!/usr/bin/env python3
"""
AŞAMA 0 — Kurulum ve Ortam Doğrulaması (Colab T4 + Google Drive)
=================================================================

Yaptıkları:
  * Drive altındaki proje klasörlerini oluşturur
  * AutoDock Vina 1.2.5 ve GNINA 1.3.3 statik binary'lerini Drive'daki bin/
    klasörüne indirir (bir kez indirilir, sonraki oturumlarda yeniden
    indirilmez) ve /usr/local/bin'e kopyalar
  * Python paketlerini doğrular ve sürümlerini yazdırır
  * GPU durumunu ve her aracın çalıştığını kontrol eder
  * CMNPD dosyasının nereye konulacağını yazdırır

Kullanım:
  python src/00_setup.py                 # dogrulama + binary indirme
  python src/00_setup.py --install-deps  # pip paketlerini de kurar
"""

from __future__ import annotations

import argparse
import importlib
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config

STAGE = "00_setup"

PIP_PACKAGES = [
    "rdkit",
    "pandas", "numpy", "scipy", "scikit-learn", "matplotlib", "tqdm", "joblib",
    "chembl_webresource_client",
    "openbabel-wheel",          # obabel binary + python baglamalari
    "meeko",                    # ligand PDBQT hazirligi
    "pdb2pqr", "propka",        # reseptor protonasyonu (pH 7.4)
    "plip",                     # etkilesim analizi
    "prolif", "MDAnalysis",     # alternatif etkilesim motoru
    "chemprop",                 # D-MPNN
]
APT_PACKAGES = ["libboost-all-dev", "libopenblas-dev", "libgomp1"]


def pip_install(packages: List[str]) -> int:
    """pip ile kur.

    DÜZELTME 1: eskiden `-q` + `check=False` ile hata TAMAMEN sessizdi;
    kurulum başarısız olsa bile hiçbir şey belli olmuyordu.
    DÜZELTME 2 (bu turda): `capture_output=True` yüzünden kurulum boyunca
    (3-10 dakika) hiçbir çıktı basılmıyordu. Colab'da pipeline hiç ilerleme
    göstermediği için TAKILMIŞ gibi görünüyordu. Artık pip'in çıktısı satır
    satır aktarılıyor; hata raporu için son satırlar ayrıca tutuluyor.
    """
    cmd = [sys.executable, "-m", "pip", "install", "--progress-bar", "off",
           *packages]
    print(f"    $ pip install ... ({len(packages)} paket, 3-10 dakika surer)")
    t0 = time.time()
    son: List[str] = []
    ilginc = ("Collecting", "Downloading", "Building wheel",
              "Installing collected", "Successfully installed",
              "ERROR", "error:", "Killed")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True,
                            bufsize=1, errors="replace")
    assert proc.stdout is not None
    for satir in proc.stdout:
        satir = satir.rstrip()
        if not satir:
            continue
        son.append(satir)
        del son[:-40]
        # Her satiri basmak cikti'yi bogar; ilerlemeyi gosterenleri basiyoruz
        if satir.startswith(ilginc):
            print(f"      {satir[:150]}", flush=True)
    rc = proc.wait()
    if rc != 0:
        C.warn(f"pip install basarisiz (rc={rc}). Son satirlar:")
        for satir in son[-12:]:
            print(f"        {satir[:160]}")
        print("        Tek tek kurmayi dene: pip install rdkit "
              "chembl_webresource_client meeko plip")
    else:
        print(f"    pip kurulumu tamam ({(time.time() - t0) / 60:.1f} dakika)")
    # Yeni kurulan paketler bu surecte de import edilebilsin
    importlib.invalidate_caches()
    return rc


def apt_install(packages: List[str]) -> None:
    """Sistem paketlerini kur.

    DÜZELTME: eskiden iki apt çağrısı da DEVNULL'a yazıyordu, yani
    libboost-all-dev kurulumu dakikalarca sürerken tek satır çıktı yoktu ve
    hata da görünmüyordu. Artık başı/sonu ve süresi basılıyor, hata raporlanıyor.
    """
    if not shutil.which("apt-get"):
        return
    print(f"    $ apt-get install {' '.join(packages)} (1-3 dakika)")
    t0 = time.time()
    subprocess.run(["apt-get", "-qq", "update"], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    proc = subprocess.run(["apt-get", "-qq", "install", "-y", *packages],
                          check=False, capture_output=True, text=True,
                          errors="replace")
    if proc.returncode != 0:
        C.warn(f"apt-get basarisiz (rc={proc.returncode}):")
        for satir in (proc.stderr or proc.stdout or "").strip().splitlines()[-8:]:
            print(f"        {satir[:160]}")
    print(f"    apt kurulumu tamam ({(time.time() - t0) / 60:.1f} dakika)")


# Eksik CUDA kutuphanesi -> onu saglayan pip tekerlegi (adin "-cu<major>"
# soneki sonradan eklenir).
#
# DUZELTME (AŞAMA 5 hic kosamamisti): eski haritada `libnvToolsExt` YOKTU.
# gnina 1.3/1.3.1 dinamik yapilari bu kutuphaneye bagli, CUDA 12.9 ise onu
# KALDIRDI (gnina/gnina#326). Yani Colab'da eksik listesinde cikiyor, hicbir
# tekerlege eslenmiyor, kurulum "yapacak bir sey yok" deyip geciyor ve binary
# yine yuklenemiyordu. Artik eslesiyor; eslesse de saglanamazsa bu ACIKCA
# raporlaniyor (bkz. cuda_tamamla'nin dogrulama adimi).
CUDA_TEKERLEK_KOKU = {
    "libcudart": "nvidia-cuda-runtime",
    "libcublas": "nvidia-cublas",
    "libcublasLt": "nvidia-cublas",
    "libcurand": "nvidia-curand",
    "libcusolver": "nvidia-cusolver",
    "libcusparse": "nvidia-cusparse",
    "libcufft": "nvidia-cufft",
    "libnvrtc": "nvidia-cuda-nvrtc",
    "libnvJitLink": "nvidia-nvjitlink",
    "libcudnn": "nvidia-cudnn",
    "libnvToolsExt": "nvidia-nvtx",
    "libcupti": "nvidia-cuda-cupti",
    "libnccl": "nvidia-nccl",
}

# Bu koklerde soname'deki major DOGRUDAN CUDA major'udur (libcudart.so.11.0
# -> CUDA 11). Digerlerinde degildir (libcudnn.so.8 cudnn 8'dir, CUDA 8 degil;
# libnvToolsExt.so.1'deki 1 de CUDA surumu degildir) -> onlar cu12 varsayilir.
SONAME_MAJORU_CUDA_MAJORU = {
    "libcudart", "libcublas", "libcublasLt", "libcurand",
    "libcusolver", "libcusparse", "libnvrtc", "libnvJitLink",
}

# cudnn'de tekerlek adi degil SURUM secer: libcudnn.so.8 isteyen bir binary'ye
# nvidia-cudnn-cu12'nin guncel surumu (libcudnn.so.9) yaramaz.
CUDNN_PIN = {"8": "nvidia-cudnn-cu12==8.9.7.29", "9": "nvidia-cudnn-cu12>=9,<10"}


def soname_coz(so: str) -> tuple:
    """'libcudart.so.12' -> ('libcudart', '12'). Major yoksa ''."""
    kok, _, kalan = so.partition(".so")
    return kok.strip(), kalan.lstrip(".").split(".")[0]


def tekerlek_sec(so: str) -> Optional[str]:
    """Bir soname icin kurulacak pip paketi (surum pini dahil)."""
    kok, major = soname_coz(so)
    taban = CUDA_TEKERLEK_KOKU.get(kok)
    if not taban:
        return None
    if kok == "libcudnn":
        return CUDNN_PIN.get(major, "nvidia-cudnn-cu12")
    sonek = f"-cu{major}" if (kok in SONAME_MAJORU_CUDA_MAJORU and major) else "-cu12"
    return taban + sonek


def cuda_tamamla(eksik: List[str]) -> Dict[str, Any]:
    """Eksik .so'lara karsilik gelen nvidia tekerleklerini kurar ve DOGRULAR.

    DUZELTME: eskiden yalnizca "pip install basarili mi" bakiliyordu. Bu
    yetmiyor — tekerlek kurulup da istenen soname'i saglamayabilir (ornegin
    nvidia-cudnn-cu12 artik libcudnn.so.9 tasiyor, libcudnn.so.8 degil).
    Artik kurulumdan sonra sonameler diskte GERCEKTEN aranir; hangisinin hala
    saglanmadigi ad ad raporlanir. Boylece "kuruldu ama yine calismiyor"
    sessizligi yerine nedeni yazan bir cikti olusur.
    """
    gerekli: List[str] = []
    eslesmeyen: List[str] = []
    for so in eksik:
        paket = tekerlek_sec(so)
        if paket is None:
            eslesmeyen.append(so)
        elif paket not in gerekli:
            gerekli.append(paket)
    sonuc: Dict[str, Any] = {"kurulan": [], "eslesmeyen": eslesmeyen,
                             "saglanmayan": list(eksik)}
    if not gerekli:
        return sonuc
    print(f"    CUDA kutuphaneleri kuruluyor: {', '.join(gerekli)}")
    print("    (yuzlerce MB inebilir)")
    if pip_install(gerekli) != 0:
        C.warn("CUDA tekerlekleri kurulamadi; ASAMA 5 calismayacak")
        return sonuc
    sonuc["kurulan"] = gerekli
    mevcut = C.saglanan_sonames()
    hala = [so for so in eksik if so not in mevcut]
    sonuc["saglanmayan"] = hala
    if hala:
        print(f"    tekerlekler kuruldu ama su soname(ler) HALA yok: "
              f"{', '.join(hala)}")
    return sonuc


def install_binary(url: str, name: str, force: bool = False,
                   cuda_fix: bool = False) -> Dict[str, Any]:
    """
    Binary'yi Drive'daki bin/ klasorune indir, calistirilabilir yap, PATH'e koy.

    DUZELTME: C.download artik Content-Length + asgari boyut dogrulamasi yapiyor
    ve gecici .part dosyasi uzerinden calisiyor. GNINA ~1.9 GB oldugu icin
    Colab/Drive'da yarida kesilme cok olasiydi; eski kod yarim dosyayi kalici
    olarak "onbellek" sayip bozuk binary'yi sessizce kullaniyordu.
    Ayrica yerel kopya artik gercek boyut uzerinden dogrulaniyor ve
    surum kontrolunun zaman asimi 600 s'ye cikarildi (gnina ilk calismada
    CUDA kutuphanelerini yukluyor).
    """
    target = config.BIN_DIR / name
    min_bytes = config.BINARY_MIN_BYTES.get(name, 1)
    try:
        C.download(url, target, force=force, timeout=3600, min_bytes=min_bytes)
        target.chmod(target.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    except Exception as exc:  # noqa: BLE001
        return {"name": name, "ok": False, "error": f"{type(exc).__name__}: {exc}",
                "size_mb": round(target.stat().st_size / 1e6, 1) if target.exists() else 0.0}

    size = target.stat().st_size
    # Drive'da exec bayragi tutulmayabilir -> yerel diske kopyala
    local = Path("/usr/local/bin") / name
    resolved = target
    try:
        if not local.exists() or force or local.stat().st_size != size:
            print(f"    {name}: /usr/local/bin'e kopyalaniyor ({size/1e6:.0f} MB)...")
            shutil.copy2(target, local)
        if local.stat().st_size != size:
            raise IOError(f"kopya boyutu uyusmuyor ({local.stat().st_size} != {size})")
        local.chmod(local.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
        resolved = local
    except Exception as exc:  # noqa: BLE001
        C.warn(f"{name} /usr/local/bin'e kopyalanamadi ({type(exc).__name__}); "
               f"Drive'daki kopya kullanilacak (yavas olabilir)")
        resolved = target

    # DÜZELTME (KRİTİK): eskiden stdout VEYA stderr'de herhangi bir metin
    # olması "ok = True" sayılıyordu; returncode'a hiç bakılmıyordu. Dinamik
    # bağlayıcı hatası stderr'e yazıp rc != 0 döndürdüğü için
    #   "gnina: error while loading shared libraries: libcudart.so.12 ..."
    # satırı SÜRÜM olarak kaydedilip binary [OK] işaretleniyordu. Çalışmayan
    # bir GNINA sağlam sayılıyor, hata ancak AŞAMA 5'te anlaşılmaz biçimde
    # ortaya çıkıyordu. Artık rc == 0 şartı var ve bilinen hatalar teşhis edilir.
    def _sonda(ortam: Dict[str, str]) -> tuple:
        son_hata = ""
        for flag in ("--version", "--help"):
            try:
                proc = subprocess.run([str(resolved), flag], capture_output=True,
                                      text=True, timeout=600, env=ortam,
                                      errors="replace")
                metin = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
                ilk = metin.splitlines()[0][:120] if metin else ""
                if proc.returncode == 0 and ilk:
                    return True, ilk, ""
                son_hata = f"rc={proc.returncode}: {ilk or 'bos cikti'}"
            except Exception as exc:  # noqa: BLE001
                son_hata = f"{type(exc).__name__}: {str(exc)[:120]}"
        return False, "bilinmiyor", son_hata

    # DUZELTME: sonda artik cu12 kutuphaneleri LD_LIBRARY_PATH'te olacak sekilde
    # kosuyor. Varsa gnina dogrudan calisir; yoksa ldd ile eksikler listelenir.
    ok, version, err = _sonda(C.cuda_env())
    cuda_kurulan: List[str] = []
    if not ok:
        eksik = C.missing_shared_libs(resolved)
        if eksik:
            print(f"    {name}: eksik kutuphane(ler): {', '.join(eksik)}")
        # Eksiklere karsilik gelen tekerlekleri kur ve DOGRULA, sonra tekrar dene
        if cuda_fix and any(tekerlek_sec(so) for so in eksik):
            tamamlama = cuda_tamamla(eksik)
            cuda_kurulan = tamamlama["kurulan"]
            if cuda_kurulan:
                ok, version, err = _sonda(C.cuda_env())
                if ok:
                    print(f"    {name}: CUDA kutuphaneleri eklendikten sonra CALISTI")
                else:
                    kalan = C.missing_shared_libs(resolved)
                    if kalan:
                        print(f"    {name}: hala eksik: {', '.join(kalan)}")
    # DUZELTME: ~1.9 GB'lik dosyanin ilk 512 MB'i Drive uzerinden okunuyor,
    # bu da dakika alabiliyor. Eskiden burada hic cikti yoktu.
    if size > 100_000_000:
        print(f"    {name}: sha256 hesaplaniyor (ilk 512 MB, Drive'dan okunur)...",
              flush=True)
    out = {"name": name, "ok": ok, "path": str(resolved), "version": version,
           "size_mb": round(size / 1e6, 1), "sha256_16": C.file_sha256(target)}
    if cuda_kurulan:
        out["cuda12_wheels"] = cuda_kurulan
    if not ok:
        out["error"] = err or "surum komutu calismadi"
        low = err.lower()
        eksik = C.missing_shared_libs(resolved)
        if eksik:
            out["missing_libs"] = eksik
        cuda_eksik = [so for so in eksik if tekerlek_sec(so)]
        # DÜZELTME: eski ipucu "GPU'suz çalıştırılamaz, T4 GPU aç" diyordu. Bu
        # YANLIŞ teşhisti: kullanıcının T4'ü açıkken de aynı hata geliyordu.
        # Gerçek sebep SÜRÜM UYUŞMAZLIĞI — Colab görüntüsü yeni CUDA ile
        # geliyor, gnina'nin DINAMIK yapisi ise eski sonameleri ariyor.
        # libnvToolsExt.so.1 CUDA 12.9'da tamamen kaldirildi: hicbir tekerlek
        # saglamaz, tek cozum STATIK yapiyi kullanmaktir.
        nvtx_sorunu = any(so.startswith("libnvToolsExt") for so in eksik) \
            or "libnvtoolsext" in low
        if nvtx_sorunu:
            out["hint"] = (
                "libnvToolsExt.so.1 CUDA 12.9'da KALDIRILDI; gnina'nin dinamik "
                "yapisi hala ona bagli ve hicbir pip tekerlegi bunu saglamiyor "
                "(gnina/gnina#326). Cozum: STATIK yapiyi kullan — "
                f"config.GNINA_VERSION='{config.GNINA_VERSION}', "
                f"config.GNINA_ASSET='{config.GNINA_ASSET}'. Bu dosya zaten "
                "statik ayarla indirilmis olmaliydi; eski bir bin/gnina "
                "kalmissa `--force` ile tekrar indir.")
        elif cuda_eksik or "libcudart" in low or "libcublas" in low:
            gerekli = sorted({t for t in (tekerlek_sec(so) for so in cuda_eksik) if t}
                             or {"nvidia-cuda-runtime-cu12"})
            out["hint"] = (
                "gnina CUDA kutuphanelerine dinamik bagli; "
                + (", ".join(cuda_eksik) or "libcudart.so.12")
                + " bulunamiyor. Bu bir GPU EKSIKLIGI DEGIL, surum uyusmazligi. "
                "Cozum: pip install " + " ".join(gerekli)
                + "  ve bu asamayi `--install-deps` ile tekrar kos (otomatik "
                "denenir). GPU ayrica kapaliysa: Runtime -> Change runtime type "
                "-> T4 GPU -> Save.")
        elif "shared libraries" in low or eksik:
            out["hint"] = ("eksik sistem kutuphanesi: "
                           "apt-get install -y libboost-all-dev libopenblas-dev libgomp1")
    return out


def check_python_packages() -> Dict[str, str]:
    versions = C.package_versions()
    for k, v in versions.items():
        if k in ("platform",):
            continue
        C.check(k, v, ok=None if k == "python" else (v != "YOK"))
    return versions


def check_gpu() -> Dict[str, Any]:
    info: Dict[str, Any] = {"cuda": False}
    try:
        import torch

        info["torch"] = torch.__version__
        info["cuda"] = bool(torch.cuda.is_available())
        if info["cuda"]:
            info["device"] = torch.cuda.get_device_name(0)
            info["memory_gb"] = round(
                torch.cuda.get_device_properties(0).total_memory / 1e9, 1)
    except Exception as exc:  # noqa: BLE001
        info["error"] = str(exc)
    C.check("CUDA GPU", info.get("device", "YOK (CPU modunda calisir, yavas)"),
            ok=info["cuda"])
    if info.get("memory_gb"):
        C.check("GPU bellek (GB)", info["memory_gb"])
    return info


def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 0: kurulum ve dogrulama")
    ap.add_argument("--install-deps", action="store_true",
                    help="pip ve apt paketlerini kur (Colab'da ilk hucre)")
    ap.add_argument("--force", action="store_true", help="binary'leri yeniden indir")
    ap.add_argument("--skip-binaries", action="store_true")
    # Statik yapi calismazsa baska bir surum/varlik denemek icin; secenekler
    # config.GNINA_YEDEK_SURUMLER icinde listeli. Otomatik gecis YAPILMIYOR:
    # her deneme ~1.3-1.9 GB indirme demek, bunu kullanici secmeli.
    ap.add_argument("--gnina-version", default=None,
                    help=f"varsayilan: {config.GNINA_VERSION}")
    ap.add_argument("--gnina-asset", default=None,
                    help=f"varsayilan: {config.GNINA_ASSET}; yedekler: "
                         + ", ".join(f"{s}/{a}"
                                     for s, a in config.GNINA_YEDEK_SURUMLER))
    # GPU'suz / yerel koşum: 1.9 GB indirme hiç yapılmaz, AŞAMA 5 atlanır ve
    # bu bir eksiklik olarak RAPORLANIR ama HATA sayılmaz.
    ap.add_argument("--gnina-yok", action="store_true",
                    help="GNINA'siz mod: 1.9 GB binary indirilmez, ASAMA 5 "
                         "atlanir (GBM_GNINA=0 ile ayni)")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    gnina_etkin = config.GNINA_ETKIN and not args.gnina_yok

    if config.IS_WINDOWS:
        C.banner("BU PLATFORMDA KOSULAMAZ")
        print("  " + config.WINDOWS_MESAJI)
        sys.exit(2)

    config.ensure_dirs()
    C.get_logger(STAGE)
    C.banner("ASAMA 0 | KURULUM VE ORTAM DOGRULAMASI")
    print(f"  Platform   : {config.platform_adi()}")
    print(f"  Proje kokü : {config.PROJECT_ROOT}")
    print(f"  Hedef      : {C.hedef_satiri()}")
    print(f"  Hedef kokü : {config.HEDEF_KOK}"
          + ("  (eski duz duzen)" if config.duz_duzen() else ""))
    if not gnina_etkin:
        print("  Mod        : GNINA'SIZ (ASAMA 5 atlanacak, GPU gerekmez)")

    pip_rc = 0
    if args.install_deps:
        C.step("1) Sistem ve Python paketleri")
        apt_install(APT_PACKAGES)
        pip_rc = pip_install(PIP_PACKAGES)
    else:
        print("\n  (paket kurulumu atlandi — kurmak icin --install-deps)")

    gnina_surum = args.gnina_version or config.GNINA_VERSION
    gnina_varlik = args.gnina_asset or config.GNINA_ASSET
    gnina_url = (f"https://github.com/gnina/gnina/releases/download/"
                 f"v{gnina_surum}/{gnina_varlik}")

    C.step(f"2) Harici binary'ler (Vina {config.VINA_VERSION}"
           + (f" + GNINA {gnina_surum})" if gnina_etkin else " — GNINA yok)"))
    bins: List[Dict[str, Any]] = []
    if not args.skip_binaries:
        print(f"    vina varligi : {config.vina_varligi()}")
        if gnina_etkin:
            print(f"    gnina varligi: {gnina_varlik}")
            print("    not: ~1.9 GB'dir; ilk indirme uzun surer ve Drive'da +\n"
                  "         Colab diskinde ikiser kopya yer kaplar.")
            if ".static" in gnina_varlik:
                print("    (statik yapi: CUDA kutuphaneleri binary'nin icinde, "
                      "LD_LIBRARY_PATH gerekmez)")
        else:
            print("    gnina       : ATLANDI (GNINA'siz mod) — 1.9 GB "
                  "indirilmiyor")
        bins.append(install_binary(config.vina_url(), "vina", force=args.force))
        if gnina_etkin:
            bins.append(install_binary(gnina_url, "gnina", force=args.force,
                                       cuda_fix=args.install_deps))
        for b in bins:
            C.check(f"{b['name']}", b.get("version", b.get("error", "?")), ok=b["ok"])
            C.check(f"  {b['name']} boyut (MB) / sha256",
                    f"{b.get('size_mb', 0)} / {b.get('sha256_16', '-')}")
    obabel = C.find_binary("obabel", required=False)
    C.check("obabel", str(obabel) if obabel else "YOK (openbabel-wheel kur)",
            ok=obabel is not None)

    C.step("3) Python paketleri")
    versions = check_python_packages()

    C.step("4) GPU")
    gpu = check_gpu()

    C.step("5) Klasor yapisi")
    for d in config.ALL_DIRS:
        n = len(list(d.glob("*"))) if d.exists() else -1
        C.check(d.name + "/", f"{n} dosya" if n >= 0 else "YOK", ok=d.exists())

    C.step("6) CMNPD girdi dosyasi")
    try:
        src = C.find_input_file()
        C.check("bulundu", src.name, ok=True)
        C.check("boyut (MB)", f"{src.stat().st_size/1e6:.2f}")
    except FileNotFoundError as exc:
        print(f"    {exc}")
        C.check("CMNPD dosyasi", "YOK", ok=False)

    # ---- DÜZELTME: eksiklik raporu artık HANGİ AŞAMANIN kırılacağını söyler
    # ve aşama sıfır olmayan çıkış kodu döndürür. Eskiden "KURULUM EKSIK"
    # yazıp rc=0 ile çıkıyordu; run_all.py bunu başarı sayıp AŞAMA 1'e geçiyor,
    # pipeline `ModuleNotFoundError` ile çöküyordu.
    C.step("7) Eksiklik raporu")
    have = lambda k: versions.get(k, "YOK") != "YOK"          # noqa: E731
    bin_ok = {b["name"]: b["ok"] for b in bins}

    zorunlu = [p for p in ("rdkit", "pandas", "numpy", "sklearn",
                           "chembl_webresource_client") if not have(p)]
    dock_eksik = ([] if bin_ok.get("vina", True) else ["vina binary"]) + \
                 ([] if (have("meeko") or obabel) else ["meeko veya obabel"])
    resc_eksik = ([] if bin_ok.get("gnina", True) else ["gnina binary"]) + \
                 ([] if obabel else ["obabel"]) + \
                 ([] if (have("plip") or have("prolif")) else ["plip veya prolif"])

    bloklayan: List[str] = []
    if zorunlu:
        bloklayan.append(f"ASAMA 1-3 CALISMAZ — eksik paket: {', '.join(zorunlu)}")
    if dock_eksik:
        bloklayan.append(f"ASAMA 4 (docking) CALISMAZ — eksik: {', '.join(dock_eksik)}")
    if resc_eksik and gnina_etkin:
        bloklayan.append(f"ASAMA 5 (GNINA/PLIP) CALISMAZ — eksik: {', '.join(resc_eksik)}")

    if not gnina_etkin:
        # Bilerek secilmis bir eksiltme; [DIKKAT] degil bilgi satiri.
        C.check("ASAMA 5 (GNINA)", "ATLANACAK — GNINA'siz mod", ok=None)
        print("        konsensus CNN bilesenleri OLMADAN kurulacak; "
              "yayin raporunda bu acikca yazar")

    if not have("chemprop"):
        C.check("chemprop", "YOK -> etiketli yedek RF modeli kullanilacak", ok=None)
    if not gpu.get("cuda"):
        # DÜZELTME: eskiden "docking cok yavas olur" yaziyordu. Vina SALT
        # CPU'dur; GPU'nun docking hiziyla hicbir ilgisi yok. Yanlis beklenti
        # yaratiyordu ("GPU yok, demek ki AŞAMA 4 kosmaz").
        C.check("CUDA GPU", "YOK -> AŞAMA 5 (GNINA) kosmaz; AŞAMA 4 (Vina) "
                            "etkilenmez, o salt CPU'dur",
                ok=None if not gnina_etkin else False)
        if gnina_etkin:
            print("        Colab: Runtime -> Change runtime type -> T4 GPU -> Save")
            print("        GPU'suz devam etmek icin: --gnina-yok")

    for b in bins:
        if not b["ok"]:
            C.warn(f"{b['name']}: {b.get('error', '?')}")
            if b.get("hint"):
                print(f"        -> {b['hint']}")

    for satir in bloklayan:
        C.warn(satir)
    if not bloklayan:
        C.check("tum zorunlu bilesenler", "TAMAM", ok=True)
    if not args.install_deps and bloklayan:
        print("\n    Paketleri kurmak icin: python src/00_setup.py --install-deps")
    elif args.install_deps and zorunlu and pip_rc == 0:
        # pip basariyla kurdu ama bu surec hala import edemiyor: Colab'in
        # klasik "oturumu yeniden baslat" durumu. Kullanici "kurdum ama
        # yok diyor" ikilemine dusmesin.
        print("\n    !! pip kurulumu BASARILI ama bu surec paketleri henuz")
        print("       goremiyor. Colab'da bu normaldir:")
        print("       Runtime -> Restart session, sonra TEKRAR calistir:")
        print("         !python src/run_all.py --from 0 --smoke")
        print("       (binary'ler Drive'da kaldi, yeniden indirilmez)")

    ready = not zorunlu and bool(bin_ok.get("vina", True))
    C.write_summary(STAGE, {"binaries": bins, "versions": versions, "gpu": gpu,
                            "ready": bool(ready),
                            "platform": config.platform_adi(),
                            # AŞAMA 7 (yayin) bunu okuyup rapora "CNN yeniden
                            # skorlama YAPILMADI" satirini basiyor.
                            "gnina_etkin": bool(gnina_etkin),
                            "missing_required": zorunlu,
                            "docking_missing": dock_eksik,
                            "rescoring_missing": resc_eksik,
                            "blocking": bloklayan})
    C.banner("KURULUM " + ("TAMAM" if ready else "EKSIK — yukaridaki [DIKKAT] satirlarina bak"))
    print(f"  >>> CMNPD dosyasini buraya koy: {config.INPUT_DIR}/")
    print("  >>> Sonra: python src/01_data_prep.py")
    # rc != 0 -> run_all.py pipeline'i burada durdurur (eskiden devam ediyordu)
    sys.exit(0 if ready else 1)


if __name__ == "__main__":
    main()
