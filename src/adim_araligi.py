#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ADIM ARALIĞI — koşum hangi aşamadan başlasın, hangisinde bitsin (A68).

Arat'ın kararı (25 Aralık 2026): adım seçimi bir ARALIK olsun (nereden –
nereye); başlangıç noktası kendiliğinden seçilsin ama ELLE de
seçilebilsin ("yalnızca yerleştirme yaptırmak isteyen biri yalnızca onu
yaptırabilmeli"); seçim GELİŞMİŞ bölümde, VARSAYILAN KAPALI dursun.

NE SABİTLİYOR (bu modülün bütün işi bu dört şey):

  1. **VARSAYILAN = BUGÜNKÜ DAVRANIŞ.** Seçim yapılmazsa hiçbir bayrak
     üretilmez: koşum aşama 1'den (devam paketi varsa kaldığı yerden)
     7'ye gider. Bir alan eklemek, hiç kimsenin davranışını değiştirmemeli.

  2. **İMKÂNSIZ SEÇİM KOŞUM BAŞLAMADAN REDDEDİLİR.** Her aşamanın zorunlu
     girdisi var (`devam_paketi.ASAMA_GIRDILERI`): aşama 4 için
     `interim/dl_selected_candidates.csv` gerekiyor ve onu aşama 3
     üretiyor. Sıfırdan "yalnız 4" koşmak isteyen biri eskiden aşama 4'te
     `FileNotFoundError` ile ÇÖKERDİ — saatlerce bekledikten sonra değil,
     ama yine de bir çöküşle. Artık koşum hiç başlamadan, hangi dosyanın
     eksik olduğu ve onu hangi aşamanın ürettiği yazılarak reddediliyor.

  3. **YAPILMAYAN AŞAMA SESSİZ KALMAZ.** Aralık 7'den önce bitiyorsa
     SONUÇ SAYFASI ÜRETİLMEZ (onu aşama 7 yazıyor); sıralama isteniyorsa
     aşama 6 gerekir. Bunlar koşumun özetine ve sonuç sayfasına yazılıyor.
     "Aşama koşmadı" ile "aşama koştu ve bir şey bulamadı" aynı şey
     değildir.

  4. **AŞAMA 0 HER ZAMAN KOŞAR.** Kurulum aşaması paketleri ve Vina'yı
     kuruyor, çalışma klasörlerini açıyor; onsuz hiçbir aşama koşamaz.
     Bu yüzden aralığın başı 0 verilse de 1 verilse de aynı şey olur ve
     aralık aslında 1–7 arasındadır.

A69'un (`src/testler.py`) kardeşi: seçenekler ve metinler TEK YERDE, sayfa
listeyi kayıttan üretiyor, doğrulama izin listesine karşı yapılıyor ve
tanınmayan bir değer sessizce atılmıyor.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Aşama numaralarının tek kaynağı: sade adım listesi. Burada 0-7 diye bir
# sayı YAZMIYORUZ; listeye bir aşama eklenirse aralık da kendiliğinden
# büyür.
import sade_adimlar as SA  # noqa: E402

# Aşama 0 her koşumda koşar (kurulum). Aralık onun DIŞINDA tanımlı.
ILK_SECILEBILIR = 1


def _asama_nolari() -> List[int]:
    return sorted(int(n) for n in SA.SADE_ADIMLAR)


def _adlar() -> Dict[int, str]:
    """Aşama numarası -> sade ad. Tek kaynak: `sade_adimlar.SADE_ADIMLAR`."""
    return {int(n): str(v[0]) for n, v in SA.SADE_ADIMLAR.items()}


def ilk_asama() -> int:
    """Seçilebilecek en küçük aşama (kurulum hariç)."""
    nolar = [n for n in _asama_nolari() if n >= ILK_SECILEBILIR]
    return min(nolar) if nolar else ILK_SECILEBILIR


def son_asama() -> int:
    nolar = _asama_nolari()
    return max(nolar) if nolar else 7


def varsayilan() -> Dict[str, Any]:
    """Bugünkü davranış: başlangıç kendiliğinden, bitiş son aşama.

    `basla: None` "kendiliğinden" demek: devam paketi varsa kaldığı
    yerden, yoksa baştan. Bir SAYI yazmak ELLE seçim demektir.
    """
    return {"basla": None, "bitir": son_asama()}


def varsayilan_mi(secim: Optional[Dict[str, Any]]) -> bool:
    return (secim or varsayilan()) == varsayilan()


def dogrula(ham: Any, uyarilar: Optional[List[str]] = None) -> Dict[str, Any]:
    """İşten gelen `adim_araligi` alanını izin listesine karşı denetle.

    Hata (ValueError) yalnızca alan bir JSON NESNESİ değilse atılır. Alanın
    içindeki bozuk bir değer işi DÜŞÜRMEZ: o değer alınmaz, sebebi yazılır
    ve koşum varsayılanla sürer (`hizli_mod` ve `testler` ile aynı kalıp).
    """
    uyarilar = uyarilar if uyarilar is not None else []
    if ham is None:
        return varsayilan()
    if not isinstance(ham, dict):
        raise ValueError(
            "'adim_araligi' bir JSON nesnesi olmalı "
            '(ör. {"basla": 4, "bitir": 4}); '
            f"{type(ham).__name__} geldi.")

    secim = varsayilan()
    ilk, son = ilk_asama(), son_asama()
    for alan in ham:
        if alan not in secim:
            uyarilar.append(
                f"'adim_araligi' icindeki '{alan}' alani TANINMADI ve yok "
                f"sayildi; taninanlar: {', '.join(sorted(secim))}.")

    for alan in ("basla", "bitir"):
        if alan not in ham:
            continue
        deger = ham[alan]
        if deger is None:
            # "basla: null" = kendiliginden. "bitir: null" da son asama
            # demek; ikisi de varsayilanin kendisi.
            continue
        # `bool` da `int`tir: True yazan birinin "1. asama" demek istedigi
        # varsayilamaz, reddediliyor.
        if isinstance(deger, bool) or not isinstance(deger, int):
            uyarilar.append(
                f"'adim_araligi.{alan}' bir TAM SAYI olmali ({ilk}-{son}); "
                f"{type(deger).__name__} geldi ve yok sayildi.")
            continue
        if deger < ilk or deger > son:
            uyarilar.append(
                f"'adim_araligi.{alan}' {deger} olamaz: asamalar {ilk} ile "
                f"{son} arasinda (asama 0 kurulumdur, her kosumda kosar). "
                "Yok sayildi.")
            continue
        secim[alan] = int(deger)

    if secim["basla"] is not None and secim["bitir"] < secim["basla"]:
        uyarilar.append(
            f"'adim_araligi' tersine donmus (basla={secim['basla']}, "
            f"bitir={secim['bitir']}): bitis baslangictan kucuk olamaz. "
            "ARALIK YOK SAYILDI, kosum bastan sona yapiliyor.")
        return varsayilan()
    return secim


def _girdi_tablosu() -> Dict[int, Tuple[str, ...]]:
    """Her aşamanın zorunlu girdisi. Tek kaynak: `devam_paketi`."""
    import devam_paketi as D  # noqa: PLC0415
    return dict(D.ASAMA_GIRDILERI)


def ureten_asama(dosya: str) -> Optional[int]:
    """Bu dosyayı hangi aşama üretiyor? (Girdi tablosundan çıkarılıyor.)

    Tabloda dosya, onu İSTEYEN aşamanın yanında duruyor; üreten aşama
    sıradan bir önceki. Elle bir eşleme yazmıyoruz ki tablo değişince
    burası eskimesin.
    """
    tablo = _girdi_tablosu()
    isteyen = sorted(a for a, gs in tablo.items() if dosya in gs)
    if not isteyen:
        return None
    onceki = [n for n in _asama_nolari() if n < isteyen[0]]
    return max(onceki) if onceki else None


def eksik_girdiler(basla: int, kok: Path, hedef: str) -> List[Dict[str, Any]]:
    """`basla` aşamasının diskte BULUNMAYAN zorunlu girdileri."""
    eksik = []
    for g in _girdi_tablosu().get(int(basla), ()):
        if not (Path(kok) / hedef / g).is_file():
            eksik.append({"dosya": g, "ureten": ureten_asama(g)})
    return eksik


def sonucu_degistiren_eksikler(basla: int, kok: Path,
                               hedef: str) -> List[Dict[str, Any]]:
    """`basla` aşamasının KOŞUMU DURDURMAYAN ama sonucu değiştiren eksikleri.

    A71 (25 Aralık 2026) — ölçüldü: yalnızca `results/docking_results.csv`
    varken aşama 6 **koştu** ama konsensüsü üç bileşen yerine iki bileşenle
    kurdu (BBB bileşeni düştü). `eksik_girdiler` bunu göremez, çünkü o
    "bu aşama koşar mı" sorusunu yanıtlıyor; bu işlev "aynı sonucu mu
    verir" sorusunu yanıtlıyor.

    Koşumu DURDURMUYOR, yalnızca uyarı üretiyor: bilerek küçük bir paketle
    devam etmek isteyen kişiyi engellemek doğru olmazdı.
    """
    import devam_paketi as _D  # noqa: PLC0415
    tablo = getattr(_D, "ASAMA_SONUCU_DEGISTIREN_GIRDILER", {})
    cikti = []
    for dosya, etki in (tablo.get(int(basla)) or {}).items():
        if not (Path(kok) / hedef / dosya).is_file():
            cikti.append({"dosya": dosya, "etki": etki,
                          "ureten": ureten_asama(dosya)})
    return cikti


def baslangici_coz(secim: Optional[Dict[str, Any]],
                   surulebilir: List[int]) -> Tuple[int, str]:
    """Koşum hangi aşamadan başlayacak ve NEDEN.

    `surulebilir`: devam paketine/diske bakarak bulunan, başlatılabilir
    aşamalar (`devam_paketi.devam_edilebilir_asamalar`).

    Geri döner: (asama, sebep). Sebep özete ve ekrana yazılıyor; "neden bu
    aşamadan başladı" sorusunun cevabı koşumun kaydında dursun diye.
    """
    s = secim or varsayilan()
    if s.get("basla") is None:
        if surulebilir:
            return max(surulebilir), ("kendiliginden: devam paketindeki en "
                                      "ileri asamadan suruldu")
        return ilk_asama(), "kendiliginden: devam paketi yok, bastan kosuyor"
    return int(s["basla"]), "ELLE SECILDI (kullanici bu asamadan baslatti)"


def bos_aralik_notu(baslanacak: int, bitis: int) -> Optional[str]:
    """Aralıkta koşacak aşama kalmadıysa bunun İNSAN DİLİNDE sebebi.

    ÖLÇÜLDÜ (25 Aralık 2026) ve düzeltildi: başlangıç "kendiliğinden"
    bırakılıp bitiş erken bir aşamaya çekilirse (ör. devam paketi aşama
    3'e kadar bitmişken "aşama 3'te dur" denirse) hiçbir aşama koşmuyordu
    ve ekranda "aşama 4-3" yazıyordu — koşum da "aşama 3 sonunda
    DURDURULDU" diyordu, oysa aşama 3 bu koşumda hiç koşmamıştı. Yapılmayan
    işi yapılmış gibi göstermek, bu projenin kaçındığı tam o kusur.
    """
    if baslanacak <= bitis:
        return None
    return (f"Bu aralıkta koşacak aşama YOK: bu iş zaten aşama "
            f"{baslanacak - 1}'e kadar bitmiş (devam paketi diskte), sen "
            f"ise aşama {bitis} sonunda durmak istedin. HİÇBİR AŞAMA "
            "KOŞMADI; elindeki sonuçlar bu koşumun değil, önceki koşumun "
            "sonuçlarıdır. Daha ileri bir bitiş seç ya da başlangıcı elle "
            "geriye al.")


def kosacak_asamalar(basla: int, bitir: int) -> List[int]:
    return [n for n in _asama_nolari()
            if n >= ILK_SECILEBILIR and basla <= n <= bitir]


def bayraklar(secim: Optional[Dict[str, Any]]) -> List[str]:
    """Aşamalara verilecek bayraklar.

    BOŞ: aralık bir aşamanın İÇİNİ değiştirmiyor, hangi aşamaların
    koşacağını değiştiriyor; o da işçinin kendi döngüsünde oluyor. Yine de
    `testler.bayraklar()` ile aynı imzayı taşıyor: çağıran taraf iki alanı
    aynı biçimde kullanabilsin.
    """
    return []


def kapali_ozeti(secim: Optional[Dict[str, Any]],
                 basla: Optional[int] = None) -> List[str]:
    """Varsayılandan ayrılan aralığın İNSAN DİLİNDE özeti.

    Sonuç sayfasının şeridine, künyeye ve işçinin uyarı listesine aynı
    cümleler gidiyor (tek kaynak).
    """
    s = secim or varsayilan()
    if varsayilan_mi(s) and basla is None:
        return []
    son = son_asama()
    adlar = _adlar()
    cikti: List[str] = []

    if s.get("basla") is not None:
        b = int(s["basla"])
        atlanan = [n for n in _asama_nolari()
                   if ILK_SECILEBILIR <= n < b]
        if atlanan:
            cikti.append(
                f"Koşum ELLE aşama {b} ({adlar.get(b, '?')}) ile başlatıldı: "
                f"aşama {', '.join(str(a) for a in atlanan)} bu koşumda "
                "KOŞMADI. O aşamaların çıktıları önceki bir koşumdan geldi; "
                "bu koşum onları yeniden üretmedi ve denetlemedi.")

    if int(s.get("bitir", son)) < son:
        bt = int(s["bitir"])
        kalan = [n for n in _asama_nolari() if n > bt]
        cikti.append(
            f"Koşum aşama {bt} ({adlar.get(bt, '?')}) sonunda DURDURULDU: "
            f"aşama {', '.join(str(a) for a in kalan)} hiç koşmadı.")
        if son in kalan:
            cikti.append(
                "Sonuç sayfası ÜRETİLMEDİ: onu son aşama yazıyor. Elindeki "
                "paket ham tabloları taşır, okunmuş bir sonuç sayfasını "
                "değil.")
        # Siralamayi yapan asama ELLE yazilmiyor: son asamanin zorunlu
        # girdisini (siralama tablosunu) hangi asama uretiyorsa odur.
        siralayan = ureten_asama((_girdi_tablosu().get(son) or ("",))[0])
        if siralayan is not None and siralayan in kalan:
            cikti.append(
                f"Aşama {siralayan} ({adlar.get(siralayan, '?')}) "
                "koşmadığı için konsensüs sıralaması YAPILMADI: tablodaki "
                "moleküller ölçülmüştür ama sıralanmamıştır.")
    return cikti


def kayit() -> Dict[str, Any]:
    """Sayfanın "Gelişmiş" bölümünde kullandığı seçenek kaydı (A69 yolu).

    Aşama adları ve numaraları `sade_adimlar`dan geliyor; sayfaya elle
    yazılmıyor ki listeye bir aşama eklenince seçenekler de büyüsün.
    """
    return {
        "ilk": ilk_asama(),
        "son": son_asama(),
        "varsayilan": varsayilan(),
        "kurulum_notu": (
            "Aşama 0 (hazırlık) her koşumda koşar: gereken programları ve "
            "klasörleri o kuruyor. Aralık onun dışındadır."),
        "kendiliginden_notu": (
            "Başlangıç \"kendiliğinden\" bırakılırsa: bu iş daha önce yarım "
            "kaldıysa sunucudaki devam paketindeki en ileri aşamadan "
            "sürülür, yoksa baştan koşar. Bugünkü davranış budur."),
        "elle_notu": (
            "Elle bir başlangıç seçersen o aşamanın zorunlu girdisi diskte "
            "YOKSA koşum hiç başlamadan reddedilir ve hangi dosyanın eksik "
            "olduğu yazılır. Sıfırdan başlayan bir koşumda yalnızca ilk "
            "aşamadan başlanabilir: önceki aşamaların çıktısını kimse "
            "üretmemiştir."),
        "adimlar": [{"no": n, "ad": _adlar()[n],
                     "kisa": str(SA.KISA_ADLAR.get(n) or _adlar()[n])}
                    for n in _asama_nolari() if n >= ILK_SECILEBILIR],
    }
