#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BU MAKİNEDE ÖLÇÜLEN HIZ — süre tahminini tahmin olmaktan çıkarır.

NEDEN (A40 madde 5, A38 madde 10-11).
Arayüz koşu başlamadan önce "bu iş ~X dakika sürer" diyor. O X,
`config.YERLESTIRME_SANIYE_PER_LIGAND` sabitinden geliyordu: 10 Aralık
2026'da BİR makinede (i7-5500U, 4 mantıksal çekirdek, WSL1) ölçülmüş
87.5 s/ligand. Ölçüm gerçek ama BAŞKA bir makineye ait. Kullanıcıların
çoğu Colab'da, çoğu zaman 2 vCPU ile koşuyor; orada aynı sayı doğru
olmak zorunda değil. Ekranda yine de "bu makinede ~X s" yazıyordu —
yani doğru ölçülmüş bir sayı, yanlış bir makine için sunuluyordu.

NE YAPIYOR. Her koşu bittiğinde o koşunun GERÇEKTEN ölçülen hızını
buraya yazıyor. İkinci koşudan itibaren ekrandaki tahmin, uydurma ya da
yabancı bir sabitten değil, KULLANICININ KENDİ makinesinde ölçülen
değerden geliyor; ölçüm yoksa bunu açıkça söylüyoruz.

Bunun ikinci bir faydası var: Colab'da aşama 4 ve aşama 5'in gerçek
süresi bugüne kadar hiç ölçülmedi (A38/10-11). Artık Arat'ın ya da
herhangi bir kullanıcının tek bir koşusu bu sayıyı kendiliğinden
üretiyor; kimsenin kronometre tutup bildirmesi gerekmiyor.

NEREYE YAZILIYOR. Paylaşılan önbellek dizinine (`src/onbellek.py`),
yani ÇALIŞMA ALANLARININ DIŞINA: hız makinenin özelliği, kullanıcının
değil. Önbellek kapalıysa proje kökündeki `olcumler/` klasörüne düşer.

NE YAZILMIYOR. Molekül, SMILES, ligand adı, dosya adı, hedef dışında
hiçbir şey. Dosyada yalnızca sayılar ve donanım adı var; hiçbir yere
GÖNDERİLMİYOR, diskte kalıyor.

SINIR. İki çalışma alanı aynı anda yazarsa biri ötekinin satırını
kaybedebilir (oku-değiştir-yaz arası kilit yok). Dosya bozulmaz —
yazma atomiktir — yalnızca bir ölçüm eksik kalır. Ölçüm biriktirmek
amaç olmadığı için bu kabul edildi; kilit eklemek her koşuya bir
kilit dosyası borcu yüklerdi.
"""
from __future__ import annotations

import json
import os
import platform
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import config
import kismi_kayit as KK

# Dosya biçimi değişirse artır: eski sürümlü kayıtlar okunmaz, sessizce
# karışmaz. (Hız ölçümü atılabilir bir veridir; taşımaya değmez.)
SURUM = 1

DOSYA_ADI = "hiz.json"

# İş başına saklanan en yeni ölçüm sayısı. Amaç ortalama almak değil,
# "bu makinede en son ne ölçüldü" sorusuna dürüst cevap vermek; dosya
# sınırsız büyümesin diye kesiliyor.
EN_COK = 20

# Bir ölçümün tahmin için kullanılabilmesi için en az kaç ligand/poz
# üzerinden alınmış olması gerektiği. Tek ligandlık ölçüm gürültüdür:
# ilk ligand her zaman en yavaşıdır (dosya önbellekleri soğuk).
EN_AZ_ADET = 3


# ---------------------------------------------------------------------------
# Dosyanın yeri
# ---------------------------------------------------------------------------
def dosya_yolu() -> Path:
    """Ölçüm dosyasının yolu. Önbellek açıksa orada, değilse proje kökünde."""
    try:
        import onbellek  # noqa: PLC0415  (dairesel içe aktarmayı önlemek için)

        kok = onbellek.kok()
    except Exception:  # noqa: BLE001  — önbellek yoksa ölçüm de durmamalı
        kok = None
    if kok is None:
        kok = Path(config.PROJECT_ROOT) / "olcumler"
    return Path(kok) / DOSYA_ADI


def _makine() -> Dict[str, Any]:
    """Ölçümün hangi donanımda alındığı. Kişisel bilgi YOK: makine adı,
    kullanıcı adı, yol gibi alanlar bilerek dışarıda bırakıldı."""
    try:
        cekirdek = os.cpu_count() or 0
    except Exception:  # noqa: BLE001
        cekirdek = 0
    return {
        "sistem": platform.system(),
        "islemci_mimarisi": platform.machine(),
        "cekirdek": int(cekirdek),
        "colab": bool(os.environ.get("COLAB_RELEASE_TAG")
                      or Path("/content").is_dir()),
    }


# ---------------------------------------------------------------------------
# Okuma / yazma
# ---------------------------------------------------------------------------
def _govde_oku() -> Dict[str, List[Dict[str, Any]]]:
    yol = dosya_yolu()
    try:
        ham = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(ham, dict) or int(ham.get("surum", 0)) != SURUM:
        return {}
    isler = ham.get("isler")
    if not isinstance(isler, dict):
        return {}
    temiz: Dict[str, List[Dict[str, Any]]] = {}
    for ad, satirlar in isler.items():
        if isinstance(satirlar, list):
            temiz[str(ad)] = [s for s in satirlar if isinstance(s, dict)]
    return temiz


def oku(is_adi: str) -> List[Dict[str, Any]]:
    """Bir işin saklanan ölçümleri, en yenisi EN SONDA."""
    return list(_govde_oku().get(str(is_adi), []))


def yaz(is_adi: str, *, saniye: float, adet: int, n_is: int = 1,
        exhaustiveness: Optional[int] = None,
        gpu: Optional[bool] = None) -> Optional[Path]:
    """Bir ölçümü ekler.

    `saniye`  : BİR ligandın (ya da bir pozun) ortalama süresi — paralellik
                BÖLÜNMEDEN, yani tek işçinin gördüğü süre.
    `adet`    : ölçüm kaç ligand/poz üzerinden alındı.
    `n_is`    : aynı anda kaç paralel iş koşuyordu.

    Hata halinde None döner ve hiçbir şey fırlatmaz: hız ölçümü bir
    kolaylıktır, yüzünden koşu düşmemeli.
    """
    try:
        saniye = float(saniye)
        adet = int(adet)
    except (TypeError, ValueError):
        return None
    if not (saniye > 0) or adet <= 0:
        return None
    if not KK.anahtar_gecerli(is_adi):
        return None

    satir: Dict[str, Any] = {
        "saniye": round(saniye, 3),
        "adet": adet,
        "n_is": max(1, int(n_is or 1)),
        "zaman": int(time.time()),
        "makine": _makine(),
    }
    if exhaustiveness:
        satir["exhaustiveness"] = int(exhaustiveness)
    if gpu is not None:
        satir["gpu"] = bool(gpu)

    govde = _govde_oku()
    govde.setdefault(str(is_adi), []).append(satir)
    govde[str(is_adi)] = govde[str(is_adi)][-EN_COK:]
    yol = dosya_yolu()
    try:
        KK.atomik_yaz(yol, json.dumps(
            {"surum": SURUM, "isler": govde}, ensure_ascii=False, indent=1))
    except OSError:
        return None
    return yol


def sil() -> bool:
    """Ölçüm dosyasını siler (test ve 'baştan ölç' için)."""
    try:
        dosya_yolu().unlink()
        return True
    except OSError:
        return False


# ---------------------------------------------------------------------------
# Tahmin
# ---------------------------------------------------------------------------
def son_olcum(is_adi: str) -> Optional[Dict[str, Any]]:
    """Kullanılabilir en yeni ölçüm (EN_AZ_ADET şartını geçen)."""
    for satir in reversed(oku(is_adi)):
        try:
            if int(satir.get("adet", 0)) >= EN_AZ_ADET \
                    and float(satir.get("saniye", 0)) > 0:
                return satir
        except (TypeError, ValueError):
            continue
    return None


def ligand_basi(exhaustiveness: Optional[int] = None
                ) -> Optional[Tuple[float, Dict[str, Any]]]:
    """Bu makinede yerleştirmenin ligand başına ölçülen süresi.

    Vina'nın süresi exhaustiveness ile doğru orantılıdır (exhaustiveness =
    bağımsız Monte Carlo koşusu sayısı), bu yüzden ölçüm başka bir
    exhaustiveness ile alındıysa oranlanır. Ölçüm yoksa None döner —
    çağıran taraf o zaman ölçülmediğini SÖYLEMEK zorundadır, uydurmak
    değil.
    """
    satir = son_olcum("vina")
    if satir is None:
        return None
    sn = float(satir["saniye"])
    eski_exh = satir.get("exhaustiveness")
    if exhaustiveness and eski_exh:
        try:
            sn = sn * (float(exhaustiveness) / float(eski_exh))
        except (TypeError, ValueError, ZeroDivisionError):
            pass
    return sn, satir


def _yas_cumlesi(zaman: Any) -> str:
    try:
        gecen = time.time() - float(zaman)
    except (TypeError, ValueError):
        return ""
    if gecen < 3600:
        return "bugun"
    gun = gecen / 86400.0
    if gun < 1:
        return f"{gecen / 3600:.0f} saat once"
    if gun < 30:
        return f"{gun:.0f} gun once"
    return f"{gun / 30:.0f} ay once"


def ozet_cumlesi() -> str:
    """Kullanıcıya gösterilecek tek cümlelik ölçüm özeti; yoksa boş dize."""
    parca: List[str] = []
    vina = son_olcum("vina")
    if vina:
        yas = _yas_cumlesi(vina.get("zaman"))
        exh = vina.get("exhaustiveness")
        parca.append(
            f"yerlestirme ligand basina ~{float(vina['saniye']):.0f} s "
            f"({int(vina['adet'])} ligand uzerinden olculdu"
            + (f", exhaustiveness {int(exh)}" if exh else "")
            + (f", {yas}" if yas else "") + ")")
    gnina = son_olcum("gnina")
    if gnina:
        yas = _yas_cumlesi(gnina.get("zaman"))
        nerede = "GPU" if gnina.get("gpu") else "islemci"
        parca.append(
            f"yeniden puanlama poz basina ~{float(gnina['saniye']):.2f} s "
            f"({nerede}, {int(gnina['adet'])} poz"
            + (f", {yas}" if yas else "") + ")")
    return "; ".join(parca)


def duvar_saati(exhaustiveness: Optional[int] = None
                ) -> Tuple[Optional[float], str]:
    """DUVAR SAATIYLE ligand basina saniye, VE bu sayinin nereden geldigi.

    Ekranda ve gunlukte "bu is ~X dk surer" diyen HER yer bu fonksiyonu
    cagirir. Tek kaynak olmasinin sebebi olculdu: arayuzde ust satir
    olculen degerden "~25 dk" derken, hemen altindaki butce cumlesi hala
    sabitten "~73 dk" diyordu. Ayni sayfada iki ayri sure, kullanicinin
    hangisine inanacagini bilememesi demekti.

    Donen ikinci deger uc halden biri:
      "bu makinede olculdu" / "baska bir makinede olculdu" / "olculmedi".
    Ucuncu halde sayi None'dir: uydurmuyoruz.
    """
    try:
        olcum = ligand_basi(exhaustiveness)
    except Exception:  # noqa: BLE001  — olcum dosyasi hicbir seyi dusurmemeli
        olcum = None
    if olcum:
        sn, satir = olcum
        n_is = max(1, int(satir.get("n_is", 1) or 1))
        return sn / n_is, "bu makinede olculdu"
    sabit = getattr(config, "YERLESTIRME_SANIYE_PER_LIGAND", None)
    if sabit:
        return float(sabit), "baska bir makinede olculdu"
    return None, "olculmedi"
