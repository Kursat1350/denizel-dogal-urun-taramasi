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
import importlib.util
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


# A29 — KURULUMDA GERCEKTEN INEN SEYLER. Sayilarin KAYNAGI yaninda yaziyor;
# kaynagi olmayan sayi yazilmaz (projenin 7 numarali kurali: kaynagi
# gosterilemeyen bir esik esik degildir; tahmini bir indirme boyutu da oyle).
# Burada yalnizca OLCULMUS olanlar var; geri kalan paketlerin toplami
# OLCULMEDI ve rapor bunu acikca soyluyor.
KURULUM_BOYUTLARI = [
    # (ad, MB, kaynak)
    ("torch (chemprop'un bagimliligi) + CUDA paketleri", 547,
     "18 Aralik 2026, uctan uca kosumda indirilirken olculdu"),
    (f"GNINA binary ({config.GNINA_ASSET})", 1900,
     "config.py; GNINA surum varligi"),
]
# 18 Aralik 2026'da olculen GERCEK durum: indirme 4,5 GB'a ulasti ve HALA
# bitmemisti (orada durduruldu). Yani asagidaki iki kalem alt sinirdir,
# toplam degil. Kullaniciya "10-20 dakika" demek bu yuzden yanlisti.
KURULUM_OLCULEN_TOPLAM_MB = 4500
KURULUM_OLCUM_NOTU = ("18 Aralik 2026'da ekran kartsiz bir makinede indirme "
                      "4,5 GB'a ulasti ve hala bitmemisti (orada durduruldu)")


def gpu_var_mi_hizli() -> Optional[bool]:
    """CUDA'li ekran karti var mi? TORCH GEREKTIRMEZ.

    NEDEN AYRI BIR KONTROL: `check_gpu()` karari `import torch` ile veriyor,
    ama torch KURULUM SIRASINDA inen paketlerden biri. Yani kurulumdan ONCE
    cagrildiginda her zaman "GPU yok" diyordu -- GPU'lu bir Colab T4
    oturumunda bile. GPU'ya bakip indirme karari verecek kod bu yuzden
    torch'a dayanamaz. `nvidia-smi` surucuyle birlikte gelir ve GPU'lu
    Colab calisma zamanlarinda hazirdir.

    Donus: True (GPU var), False (yok), None (karar verilemedi -- ornek
    nvidia-smi kurulu degil). None'i False gibi davranmak yanlis olurdu:
    "bilmiyorum" ile "yok" ayri seylerdir.
    """
    yol = shutil.which("nvidia-smi")
    if not yol:
        # Surucu yoksa CUDA'li bir GPU da yoktur; Colab'in GPU'suz
        # calisma zamaninda da, yerel CPU makinesinde de boyle.
        return False
    try:
        p = subprocess.run([yol, "--query-gpu=name", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=30)
    except Exception:  # noqa: BLE001
        return None
    if p.returncode != 0:
        return None
    return bool(p.stdout.strip())


def kurulum_plani_yaz(paketler: List[str], gnina_inecek: bool) -> Dict[str, Any]:
    """Kurulumdan ONCE ne inecegini soyle. A29.

    NEDEN: arayuzdeki tusun ustunde "10-20 dk" yaziyordu. Ilk kurulumda bu
    YANLIS ve kullanici ne kadar veri inecegini, ne kadar disk gidecegini
    onceden GOREMIYORDU. Olculen hali: tusa basildi, 4,5 GB indi, hala
    bitmemisti ve indirilenlerin hicbiri (GPU olmadigi icin) kullanilmayacakti.
    """
    kurulu, eksik = [], []
    for ad in paketler:
        modul = {"scikit-learn": "sklearn", "openbabel-wheel": "openbabel",
                 "MDAnalysis": "MDAnalysis"}.get(ad, ad.replace("-", "_"))
        (kurulu if importlib.util.find_spec(modul) else eksik).append(ad)

    C.step("0) Ne inecek? (indirmeden ONCE)")
    C.check("zaten kurulu paket", f"{len(kurulu)} / {len(paketler)}")
    C.check("inecek paket", f"{len(eksik)}" + (f" — {', '.join(eksik)}"
                                               if eksik else ""))
    if not eksik and not gnina_inecek:
        C.check("indirilecek veri", "YOK — her sey kurulu", ok=True)
        C.check("beklenen sure", "1 dakikadan az (yalnizca dogrulama)")
        return {"kurulu": kurulu, "eksik": eksik, "ilk_kurulum": False}

    print("    Olculen buyuk kalemler (kaynagiyla):")
    toplam = 0
    for ad, mb, kaynak in KURULUM_BOYUTLARI:
        iner = ("chemprop" in ad and "chemprop" in eksik) or \
               ("GNINA" in ad and gnina_inecek)
        durum = "INECEK" if iner else "inmeyecek"
        if iner:
            toplam += mb
        print(f"      - {ad}: ~{mb/1000:.2f} GB  [{durum}]  ({kaynak})")
    C.check("olculen kalemlerin toplami",
            f"~{toplam/1000:.2f} GB" if toplam else "0 GB")
    if eksik:
        # Durustluk: geri kalanin toplami OLCULMEDI. Uydurma bir sayi
        # vermektense bilinmedigini soylemek daha iyidir.
        print(f"    Geri kalan {len(eksik)} paketin toplam boyutu OLCULMEDI.")
        print(f"    Gercek gozlem: {KURULUM_OLCUM_NOTU}.")
        C.check("ilk kurulum suresi",
                "olculmedi; gozlenen: 4,5 GB'ta hala bitmemisti", ok=None)
    return {"kurulu": kurulu, "eksik": eksik, "ilk_kurulum": bool(eksik),
            "olculen_inecek_mb": toplam}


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
    # A29: ekran karti bulunmayan makinede GNINA artik VARSAYILAN OLARAK
    # atlaniyor. Bu bayrak kullanicinin "yine de indir" demesini saglar;
    # varsayilani degistirmek, kullanicinin secimini elinden almak degildir.
    ap.add_argument("--gnina", dest="gnina_zorla", action="store_true",
                    help="ekran karti bulunamasa bile GNINA'yi indir "
                         "(1.9 GB) ve ASAMA 5'i dene")
    ap.add_argument("--chemprop", dest="chemprop_zorla", action="store_true",
                    help="ekran karti bulunamasa bile chemprop'u (ve torch'u, "
                         "~547 MB) kur; GPU'suz makinede varsayilan olarak "
                         "kurulmuyor, yerine etiketli yedek RF modeli gecer")
    # A30: boru hatti devam edecekse molekul kutuphanesi SART. run_all.py bu
    # bayragi yalnizca ardindan AŞAMA 1+ gelecekse gecer; "sadece kurulum
    # yap" diye cagiran (Colab'in ilk hucresi gibi) kullanici engellenmez,
    # cunku orada dosya daha sonra yukleniyor.
    ap.add_argument("--girdi-gerekli", action="store_true",
                    help="molekul kutuphanesi yoksa HICBIR indirme yapmadan "
                         "dur (boru hatti kosumlari icin)")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    gnina_etkin = config.GNINA_ETKIN and not args.gnina_yok

    # ---- A29: EKRAN KARTI YOKSA 1.9 GB + CUDA BOS YERE INMESIN ----------
    # Olculen kusur (18 Aralik 2026): ekran karti OLMAYAN bir makinede tusa
    # basildi; kod torch (547 MB) + CUDA paketlerini, ardindan GNINA'yi
    # (1.9 GB) ve IKINCI bir CUDA takimini indirmeye basladi. 4,5 GB'ta
    # durduruldu, hala bitmemisti ve indirilenlerin HICBIRI kullanilmayacakti,
    # cunku GNINA CUDA'li bir GPU olmadan kosmuyor.
    #
    # KULLANICININ SECIMI EZILMEZ: `--gnina`, `--gnina-yok` ya da
    # ONKO_GNINA/GBM_GNINA verilmisse karar onundur. Varsayilan yalnizca
    # HICBIR sey soylenmemisse degisiyor.
    gpu_hizli = gpu_var_mi_hizli()
    gnina_varsayilan_atlandi = False
    if (gnina_etkin and not args.gnina_zorla
            and not config.GNINA_ACIKCA_AYARLANDI and gpu_hizli is False):
        gnina_etkin = False
        gnina_varsayilan_atlandi = True

    if config.IS_WINDOWS:
        C.banner("BU PLATFORMDA KOSULAMAZ")
        print("  " + config.WINDOWS_MESAJI)
        sys.exit(2)

    config.ensure_dirs()
    C.get_logger(STAGE)

    # ---- A30: EN UCUZ KONTROL EN BASTA -----------------------------------
    # Olculen kusur (18 Aralik 2026): kutuphanenin yoklugu asama 0'in 6.
    # adiminda gorulup YAZILIYORDU, ama o noktaya gelmeden once pip paketleri
    # (ilk kurulumda gigabaytlar) ve binary'ler iniyordu; sonra ChEMBL 6,5
    # dakika indiriliyor ve asama 1 `FileNotFoundError` ile cokuyordu.
    # Hicbir indirme, tarayacak molekul oldugu bilinmeden yapilmamali.
    # (23 Aralik 2026: bu kontrolu yazarken kendim de ayni tuzaga dustum --
    # bos bir kok uzerinde asama 0'i denedim ve kod 1,9 GB'lik GNINA
    # indirmeye basladi. Kusur tarifte degil, sirada.)
    if args.girdi_gerekli:
        try:
            _girdi = C.find_input_file()
            print(f"  Kutuphane  : {_girdi.name} "
                  f"({_girdi.stat().st_size/1e6:.1f} MB)")
        except FileNotFoundError as exc:
            C.banner("KOSUM BASLAMADI — MOLEKUL KUTUPHANESI YOK")
            print(f"  {exc}")
            print("\n  Tarayacak molekul olmadan kosum anlamsiz; bu yuzden")
            print("  HICBIR indirme yapilmadan burada duruldu.")
            print("\n  Yapilacak:")
            print("   * Web arayuzunde: 'Dosya yukle' sekmesinden kendi")
            print("     molekullerini yukle, ya da hazir bir deneme kumesi sec")
            try:
                import ornek_kutuphane as _OK  # noqa: PLC0415
                _h = [n for n, _ in _OK.mevcutlar()]
                if _h:
                    print(f"     (hazir kumeler: {_h} molekul)")
            except Exception:  # noqa: BLE001
                pass
            print(f"   * Komut satirinda: dosyayi {config.INPUT_DIR}/ "
                  "icine koy")
            C.write_summary(STAGE, {"ready": False,
                                    "girdi_kutuphanesi_var": False,
                                    "blocking": [
                                        "ASAMA 1 CALISMAZ — molekul "
                                        "kutuphanesi yok; kosum hic "
                                        "baslatilmadi"]})
            sys.exit(1)

    C.banner("ASAMA 0 | KURULUM VE ORTAM DOGRULAMASI")
    print(f"  Platform   : {config.platform_adi()}")
    print(f"  Proje kokü : {config.PROJECT_ROOT}")
    print(f"  Hedef      : {C.hedef_satiri()}")
    print(f"  Hedef kokü : {config.HEDEF_KOK}"
          + ("  (eski duz duzen)" if config.duz_duzen() else ""))
    print("  Ekran karti: " + {True: "VAR (nvidia-smi gordu)",
                               False: "YOK (nvidia-smi yok ya da kart yok)",
                               None: "KARAR VERILEMEDI"}[gpu_hizli])
    if not gnina_etkin:
        print("  Mod        : GNINA'SIZ (ASAMA 5 atlanacak, GPU gerekmez)")
    if gnina_varsayilan_atlandi:
        # A29: SESSIZ ATLAMA YOK. Atlandigini, SEBEBINI ve nasil geri
        # alinacagini soyluyoruz; sayfaya da yaziliyor (asama 7 zaten
        # "CNN yeniden skorlama YAPILMADI" satirini basiyor).
        print("               sebep: ekran karti bulunamadi; GNINA CUDA'li")
        print("               bir GPU olmadan kosmuyor, 1.9 GB bos yere inerdi")
        print("               yine de indirmek icin: --gnina")

    # A29: ekran karti yokken chemprop da ISTENMEDIKCE kurulmuyor. SEBEP:
    # chemprop torch'u (547 MB, 18 Aralik 2026'da olculdu) ve onunla
    # birlikte CUDA paketlerini getiriyor. GPU yoksa D-MPNN egitimi CPU'da
    # koseydi de saatler surerdi; yayindaki bes kosumun hepsi zaten
    # `rf_morgan_fallback` ile yapildi.
    # BU BILIMSEL BIR EKSILTMEDIR VE GIZLENMIYOR: model adi her koşumda
    # ciktida, ozet JSON'da ve yayinlanan sayfada yaziyor. Isteyen
    # `--chemprop` ile kurdurur.
    # A70 (Arat'in karari, 25 Aralik 2026): "D-MPNN olmasin." chemprop
    # artik GPU'lu makinede de, --chemprop ile de kurulmuyor; kurulum
    # `config.CHEMPROP_DENENSIN` anahtarina bagli ve o KAPALI. Boylece
    # kurulum ile kullanim ayni yerden karar aliyor: asama 3 kullanmayacak
    # bir paketi indirmek 547 MB'lik bos is olurdu.
    paketler = list(PIP_PACKAGES)
    chemprop_atlandi = False
    _chemprop_acik = bool(getattr(config, "CHEMPROP_DENENSIN", False))
    if not _chemprop_acik and "chemprop" in paketler:
        paketler.remove("chemprop")
        chemprop_atlandi = True
    elif (not args.chemprop_zorla and gpu_hizli is False
            and "chemprop" in paketler):
        paketler.remove("chemprop")
        chemprop_atlandi = True

    pip_rc = 0
    plan = kurulum_plani_yaz(paketler, gnina_inecek=gnina_etkin)
    if chemprop_atlandi:
        # Zaten kuruluysa "kurulmayacak" demek yaniltici olurdu: paket orada
        # duruyor ve AŞAMA 3 onu kullanabilir. Atlanan sey KURULUM, kullanim
        # degil. Iki durumu ayri yaziyoruz.
        if importlib.util.find_spec("chemprop"):
            C.check("chemprop", "kurulum listesinden cikarildi ama ZATEN "
                                "KURULU — kullanilabilir", ok=None)
        else:
            if not _chemprop_acik:
                # Sebep ekran karti DEGIL, projenin karari: oyle yaziyor.
                C.check("chemprop", "KURULMUYOR — bu projede D-MPNN "
                                    "kullanilmiyor (Arat'in karari)", ok=None)
                print("        asama 3 Random Forest ile kosuyor; bu bir "
                      "ariza degil SECIM.")
            else:
                C.check("chemprop", "KURULMAYACAK — ekran karti yok", ok=None)
                print("        yerine etiketli yedek model "
                      "(rf_morgan_fallback) kullanilir;")
                print("        bu, raporda ve yayinlanan sayfada ACIKCA yazar")
                print("        yine de kurmak icin: --chemprop")
    if args.install_deps:
        C.step("1) Sistem ve Python paketleri")
        apt_install(APT_PACKAGES)
        pip_rc = pip_install(paketler)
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

    C.step("6) Molekul kutuphanesi (girdi dosyasi)")
    # A30 (23 Aralik 2026): BU KONTROL ESKIDEN YALNIZCA RAPORLUYORDU.
    # Olculen davranis (18 Aralik 2026, uctan uca kosum): asama 0 burada
    # `> CMNPD dosyasi : YOK [DIKKAT]` yazdi, ama `ready` hesabina girmedigi
    # icin rc=0 ile cikti; run_all.py bunu basari sayip devam etti, ChEMBL
    # verisini 6,5 DAKIKA indirdi ve asama 1'de `FileNotFoundError` ile
    # coktu. Eksiklik en basta BILINIYORKEN kosumun baslamasi saf kayip:
    # kullanici 9 dakika bekleyip hicbir sey alamadi.
    girdi_var = False
    try:
        src = C.find_input_file()
        girdi_var = True
        C.check("bulundu", src.name, ok=True)
        C.check("boyut (MB)", f"{src.stat().st_size/1e6:.2f}")
    except FileNotFoundError as exc:
        print(f"    {exc}")
        # Kutuphanenin YOKLUGU her cagiran icin kusur DEGIL; karari asagidaki
        # `kutuphane_bloklar` veriyor. Bayrak yoksa bu bir bilgi satiridir.
        C.check("molekul kutuphanesi", "YOK",
                ok=False if args.girdi_gerekli else None)

    # TEK KAYNAK (A48): "kutuphanenin yoklugu bu kosumu bloklar mi?" sorusu
    # bir kez burada yanitlaniyor; eksiklik raporu, `ready` ve ekranin son
    # satirlari hep bunu okuyor. Daha once yanit UC AYRI yerde ortuk duruyordu
    # ve biri -- `ready` -- bayragi unutmustu.
    #
    # 24 Aralik 2026, GERCEK UCTAN UCA KOSUMDA OLCULDU: `--girdi-gerekli`
    # VERILMEDEN cagrilan asama 0 da cikis kodu 1 donuyordu. Oysa bayragin
    # kendi yardim metni o cagiranin "engellenmez" oldugunu soyluyor. Iki
    # cagiran birden kiriliyordu:
    #   * Is kuyrugundan kosan isci: molekulleri asama 0'DAN SONRA yaziyor
    #     (RDKit'i o asama kuruyor, SMILES'lar ancak ondan sonra gercekten
    #     okunabiliyor -- bkz. `src/is_isci.py`). Gercek bir Colab kosumu bu
    #     yuzden asama 0'da, hicbir molekul taranmadan durdu.
    #   * Komut satiri: kodun bu dosyada ekrana yazdigi
    #     `python src/00_setup.py --install-deps` komutu da kutuphanesiz
    #     kosuldugunda 1 donuyordu.
    kutuphane_bloklar = (not girdi_var) and args.girdi_gerekli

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
    if kutuphane_bloklar:
        # A30: eksiklik en basta soylenir ve kosum BASLAMAZ. Mesaj, kisinin
        # gercekten yapabilecegi seyi gosterir: web kullanicisi sunucudaki
        # `input/` klasorune dosya koyamaz, ama ya kendi dosyasini
        # yukleyebilir ya da depoyla gelen hazir deneme kumelerinden birini
        # secebilir. "Su klasore koy" demek onu cikmaza sokuyordu.
        _secenek = "kendi dosyani yukle ya da hazir bir deneme kumesi sec"
        try:
            import ornek_kutuphane as OK  # noqa: PLC0415
            _hazir = [n for n, _ in OK.mevcutlar()]
            if _hazir:
                _secenek = ("kendi dosyani yukle ya da hazir deneme "
                            f"kumelerinden birini sec ({_hazir} molekul)")
        except Exception:  # noqa: BLE001
            pass
        bloklayan.append(
            "ASAMA 1 CALISMAZ — molekul kutuphanesi YOK. Tarayacak molekul "
            f"olmadan kosum anlamsiz, bu yuzden BASLAMIYOR. Yapilacak: {_secenek}. "
            f"Komut satirinda: dosyayi {config.INPUT_DIR}/ icine koy.")

    if not gnina_etkin:
        # Bilerek secilmis bir eksiltme; [DIKKAT] degil bilgi satiri.
        C.check("ASAMA 5 (GNINA)",
                "ATLANACAK — ekran karti yok (varsayilan)"
                if gnina_varsayilan_atlandi else "ATLANACAK — GNINA'siz mod",
                ok=None)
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
        elif gnina_varsayilan_atlandi:
            # A29: artik elle bayrak gerekmiyor; kod kendisi atladi.
            print("        GNINA ZATEN ATLANDI (varsayilan): 1.9 GB inmedi")
            print("        GPU'lu kosmak icin Colab: Runtime -> Change "
                  "runtime type -> T4 GPU")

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

    # A30: girdi dosyasi artik HAZIRLIGIN parcasi. Eskiden `ready` yalnizca
    # paketlere ve vina'ya bakiyordu; kutuphane yoksa "KURULUM TAMAM" yazip
    # rc=0 donuyordu ve kosum bos yere basliyordu.
    # IKI AYRI SORU, IKI AYRI CEVAP. Bunlari tek degiskende birlestirmek
    # Kusur 44'nin ta kendisiydi:
    #   * `ready`  : "asama 1 SU AN kosabilir mi?" -- OLGU. A30 kutuphaneyi
    #                bilerek bu hesaba soktu (18 Aralik 2026'da olculen kusur:
    #                kutuphane yokken rc=0 donuyordu, run_all devam ediyor,
    #                ChEMBL 6,5 dakika iniyor, asama 1 cokuyordu). Degismedi.
    #   * cikis kodu: "BU CAGRI dusmeli mi?" -- KARAR. Kutuphanesi olmayan ama
    #                 `--girdi-gerekli` DEMEYEN cagiran (is kuyrugundan kosan
    #                 isci, ya da `--install-deps` ile kurulum yapan kisi)
    #                 dusmemeli; dosyayi bu asamadan SONRA koyacagini zaten
    #                 soylemis oluyor.
    # Ortak kosul tek yerde duruyor (A48): `ortam_tamam`.
    ortam_tamam = not zorunlu and bool(bin_ok.get("vina", True))
    ready = ortam_tamam and girdi_var
    bu_cagri_gecti = ortam_tamam and not kutuphane_bloklar
    C.write_summary(STAGE, {"binaries": bins, "versions": versions, "gpu": gpu,
                            "ready": bool(ready),
                            "platform": config.platform_adi(),
                            # AŞAMA 7 (yayin) bunu okuyup rapora "CNN yeniden
                            # skorlama YAPILMADI" satirini basiyor.
                            "gnina_etkin": bool(gnina_etkin),
                            "missing_required": zorunlu,
                            # A30: kutuphanenin varligi kayda geciyor ki
                            # arayuz ve sonraki asamalar sebebi okuyabilsin.
                            "girdi_kutuphanesi_var": bool(girdi_var),
                            # A29: ne inecekti, ne indi, ne atlandi.
                            "kurulum_plani": plan,
                            "gpu_hizli_tespit": gpu_hizli,
                            "gnina_varsayilan_atlandi": gnina_varsayilan_atlandi,
                            "chemprop_atlandi": chemprop_atlandi,
                            "docking_missing": dock_eksik,
                            "rescoring_missing": resc_eksik,
                            "blocking": bloklayan})
    # Banner CIKIS KODUYLA ayni seyi soylemeli: dosyasini sonra koyacagini
    # soyleyen cagirana "EKSIK" demek, olmayan bir hatayi aratir.
    C.banner("KURULUM " + ("TAMAM" if bu_cagri_gecti
                           else "EKSIK — yukaridaki [DIKKAT] satirlarina bak"))
    if not girdi_var:
        if kutuphane_bloklar:
            print(f"  >>> Molekul kutuphanesini buraya koy: {config.INPUT_DIR}/")
            print("  >>> Web arayuzunde: 'Dosya yukle' sekmesi ya da hazir "
                  "deneme kumeleri")
        else:
            # Cagiran dosyayi sonra koyacagini soyledi; "eksik" demek yanlis
            # olurdu ve kullaniciyi olmayan bir hatayi aramaya gonderirdi.
            print("  >>> Molekul kutuphanesi HENUZ yok; cagiran onu bu")
            print("      asamadan SONRA koyacak (is kuyrugundan kosan")
            print("      tarama boyle calisir).")
    print("  >>> Sonra: python src/01_data_prep.py")
    # rc != 0 -> run_all.py pipeline'i burada durdurur (eskiden devam ediyordu)
    sys.exit(0 if bu_cagri_gecti else 1)


if __name__ == "__main__":
    main()
