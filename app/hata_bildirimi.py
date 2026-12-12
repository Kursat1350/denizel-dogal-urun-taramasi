#!/usr/bin/env python3
"""
Hata bildirimi (Sentry) — VARSAYILAN KAPALI, ve kapaliyken hicbir sey yok.

NEDEN BU DOSYA VAR
------------------
Arayuz cok kullanicili bir sunucu. Bir arastirmacinin kosusu cokunce bugune
kadar olan sey su: kullanici "calismadi" diyor, sebep yalnizca sunucunun
log dosyasinda duruyor ve o log'a bakan kisi hatayi bilmiyorsa aramiyor.
Hangi aşamada, hangi girdiyle, hangi satirda cokdugu kayboluyor.

NEDEN VARSAYILAN KAPALI
-----------------------
Cunku bu projenin tasidigi veri arastirmacinin KENDI molekul kutuphanesi.
Yayinlanmamis bir ligand listesi, ucuncu bir servise kazara gonderilirse
geri alinamaz. Onbellek kararinda da ayni sebeple paylasimi kapali
tuttuk (bkz. ARAYUZ.md, konformer onbellegi). Bu yuzden:
  * GBM_SENTRY_DSN tanimli DEGILSE bu modul hicbir sey yapmaz, sentry_sdk'yi
    import etmeye bile kalkmaz;
  * sentry_sdk kurulu degilse sessizce degil, GORUNUR bir not basar;
  * acildiginda bile veri kisitlamalari ZORLA uygulanir (asagi bak).

ACIK OLDUGUNDA NE GONDERILMEZ
-----------------------------
  * YEREL DEGISKENLER (include_local_variables=False). Sizintinin asil
    yolu bu: bir cokme anindaki yigin cercevesinde "smiles", "df", "kept"
    gibi degiskenler duruyor olurdu. Kapali.
  * PII (send_default_pii=False): kullanici adi, IP, cerez.
  * CALISMA ALANI ANAHTARI: metinde gorunen anahtar maskeleniyor. Anahtar
    bir arastirmacinin alanina erisim demek -- bir hata raporunda durmasi
    o alani ucuncu bir servise aciyor olurdu.
  * EV DIZINI YOLLARI: "C:\\Users\\<ad>" ve "/home/<ad>" maskeleniyor;
    yoksa her yigin izi kullanicinin adini tasiyordu.

Acmak icin (sunucuyu isleten kisinin karari, kullanicinin degil):
    pip install sentry-sdk
    export GBM_SENTRY_DSN="https://...@...ingest.sentry.io/..."
    export GBM_SENTRY_ORTAM="uretim"      # istege bagli, varsayilan "yerel"
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, Optional

# Calisma alani anahtari: alanlar.py'deki RE_ANAHTAR ile ayni bicim.
# Burada KOPYALANIYOR cunku bu modul app/alanlar.py'ye bagimli olmamali:
# hata bildirimi, alanlar modulunun import'u coktugunde de calismali.
RE_ANAHTAR = re.compile(r"\b[0-9a-f]{8,64}\b")
RE_EV_WIN = re.compile(r"[A-Za-z]:\\\\?Users\\\\?[^\\\\/:*?\"<>|\r\n]+",
                       re.IGNORECASE)
RE_EV_NIX = re.compile(r"/(?:home|Users)/[^/\s:]+")

ANAHTAR_YERINE = "<alan-anahtari>"
EV_YERINE = "<ev-dizini>"

_ETKIN = False
_SON_DURUM = "baslatilmadi"


def dsn() -> str:
    return (os.environ.get("GBM_SENTRY_DSN") or "").strip()


def etkin() -> bool:
    return _ETKIN


def durum() -> str:
    return _SON_DURUM


def temizle(metin: Any) -> Any:
    """Bir metindeki alan anahtarlarini ve ev dizini yollarini maskele.

    Metin degilse oldugu gibi dondurulur (sayi, None, liste ...).
    """
    if not isinstance(metin, str):
        return metin
    metin = RE_EV_WIN.sub(EV_YERINE, metin)
    metin = RE_EV_NIX.sub(EV_YERINE, metin)
    return RE_ANAHTAR.sub(ANAHTAR_YERINE, metin)


def _derin_temizle(nesne: Any, derinlik: int = 0) -> Any:
    """Sozluk/liste icinde gezerek her metni temizle.

    derinlik siniri var: Sentry olayi cok ic ice olabiliyor ve bir hata
    bildirimi ugruna sunucuyu yavaslatmak anlamsiz olurdu.
    """
    if derinlik > 12:
        return nesne
    if isinstance(nesne, str):
        return temizle(nesne)
    if isinstance(nesne, dict):
        return {k: _derin_temizle(v, derinlik + 1) for k, v in nesne.items()}
    if isinstance(nesne, (list, tuple)):
        tur = type(nesne)
        return tur(_derin_temizle(v, derinlik + 1) for v in nesne)
    return nesne


def _once_gonder(olay: Dict[str, Any], ipucu: Any) -> Optional[Dict[str, Any]]:
    """Sentry'ye giden her olay BURADAN geciyor.

    Hata yutulmuyor ama olayi da dusurmuyoruz: temizlik basarisizsa olay
    HIC gonderilmez. "Belki temizlenmistir" diye gondermek, bu modulun
    varlik sebebine aykiri.
    """
    try:
        return _derin_temizle(olay)
    except Exception:  # noqa: BLE001
        return None


def baslat(surum: str = "") -> str:
    """Hata bildirimini baslat. Her durumda okunabilir bir durum metni doner.

    Cagiran taraf bu metni kullaniciya basmali: "kapali" oldugunu bilmek,
    kapali oldugunu bilmemekten iyidir.
    """
    global _ETKIN, _SON_DURUM
    d = dsn()
    if not d:
        _ETKIN = False
        _SON_DURUM = ("KAPALI (GBM_SENTRY_DSN tanimli degil) -- cokme "
                      "ayrintilari yalnizca sunucu log'unda kalir")
        return _SON_DURUM
    try:
        import sentry_sdk  # noqa: PLC0415
    except ImportError:
        _ETKIN = False
        _SON_DURUM = ("KAPALI: GBM_SENTRY_DSN verilmis ama sentry-sdk kurulu "
                      "degil. Kurmak icin: pip install sentry-sdk")
        return _SON_DURUM
    try:
        sentry_sdk.init(
            dsn=d,
            environment=(os.environ.get("GBM_SENTRY_ORTAM") or "yerel").strip(),
            release=surum or None,
            # --- VERI KISITLAMALARI (modul docstring'inde gerekcesi) ---
            send_default_pii=False,
            include_local_variables=False,
            max_breadcrumbs=25,
            before_send=_once_gonder,
            # Ornekleme: cokme nadir, hepsini istiyoruz. Performans izleme
            # ise KAPALI -- her istegi izlemek bu sunucuda yalnizca
            # gurultu ve fazladan veri demek.
            sample_rate=1.0,
            traces_sample_rate=0.0,
            profiles_sample_rate=0.0,
        )
    except Exception as exc:  # noqa: BLE001
        _ETKIN = False
        _SON_DURUM = f"KAPALI: sentry baslatilamadi ({type(exc).__name__})"
        return _SON_DURUM
    _ETKIN = True
    _SON_DURUM = (f"ACIK (ortam: {os.environ.get('GBM_SENTRY_ORTAM') or 'yerel'})"
                  " -- yerel degiskenler, PII, alan anahtarlari ve ev "
                  "dizini yollari gonderilmiyor")
    return _SON_DURUM


def bildir(exc: BaseException, baglam: Optional[Dict[str, Any]] = None) -> bool:
    """Bir istisnayi bildir. Kapaliysa False doner ve hicbir sey yapmaz."""
    if not _ETKIN:
        return False
    try:
        import sentry_sdk  # noqa: PLC0415
        if baglam:
            with sentry_sdk.push_scope() as kapsam:
                for k, v in _derin_temizle(dict(baglam)).items():
                    kapsam.set_tag(k, v)
                sentry_sdk.capture_exception(exc)
        else:
            sentry_sdk.capture_exception(exc)
        return True
    except Exception:  # noqa: BLE001
        # Hata bildirimi coktugu icin sunucu cokmemeli.
        return False
