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
from typing import Any, Dict, Optional, Tuple

# Calisma alani anahtari: alanlar.py'deki RE_ANAHTAR ile ayni bicim.
# Burada KOPYALANIYOR cunku bu modul app/alanlar.py'ye bagimli olmamali:
# hata bildirimi, alanlar modulunun import'u coktugunde de calismali.
RE_ANAHTAR = re.compile(r"\b[0-9a-f]{8,64}\b")
RE_EV_WIN = re.compile(r"[A-Za-z]:\\\\?Users\\\\?[^\\\\/:*?\"<>|\r\n]+",
                       re.IGNORECASE)
RE_EV_NIX = re.compile(r"/(?:home|Users)/[^/\s:]+")

ANAHTAR_YERINE = "<alan-anahtari>"
EV_YERINE = "<ev-dizini>"

# ---------------------------------------------------------------------
# DOKUNULMAZ ANAHTARLAR -- Sentry protokolunun KIMLIK alanlari.
#
# 17 Aralik 2026, ilk canli sinama: her olay Sentry'den `HTTP 400` ile
# geri dondu ve HICBIR olay hesaba ulasmadi. Sebep buydu: RE_ANAHTAR
# ("\b[0-9a-f]{8,64}\b") calisma alani anahtarini maskelemek icin
# yazilmisti, ama `event_id`, `trace_id`, `span_id` de tam olarak o
# bicimde -- 32 haneli onaltilik. Temizleyici olayin KENDI kimligini
# `<alan-anahtari>` yapiyordu; Sentry de haklı olarak zarfi reddediyordu.
#
# Modulun 53 denetimi bunu yakalamadi cunku hepsi ICERIK alanlarini
# sinariyordu; kimlik alanlari hic denenmemisti. Belgede de "canli bir
# hesaba karsi denenmedi" yaziyordu -- denenince ilk is bu cikti.
# ---------------------------------------------------------------------
DOKUNULMAZ = frozenset({
    "event_id", "trace_id", "span_id", "parent_span_id", "segment_id",
    "replay_id", "profile_id", "check_in_id", "monitor_slug",
    "trace", "sentry_trace", "baggage", "timestamp", "start_timestamp",
})

_ETKIN = False
_SON_DURUM = "baslatilmadi"

# ---------------------------------------------------------------------
# SURUM FARKI -- OLCULDU, TAHMIN DEGIL (17 Aralik 2026, sentry-sdk 3.1.0)
#
# sentry-sdk 3.x `send_default_pii`, `include_local_variables` ve
# `profiles_sample_rate` secenklerini KALDIRDI; verilince init
# `TypeError: Unknown option 'send_default_pii'` firlatiyor. Yerine tek
# bir `data_collection` sozlugu geldi.
#
# TEHLIKE BURADA: 3.x'in VARSAYILANLARI bu modulun sozunun TERSI --
# `_resolve_data_collection({})` ile olculdu:
#     user_info              = True   (2.x'te send_default_pii=False idi)
#     stack_frame_variables  = True   (2.x'te include_local_variables=False)
#     http_bodies            = hepsi
#     frame_context_lines    = 5      (kaynak kod satirlari)
# Yani "bilinmeyen secenegi silelim" diye duzeltmek, modulun engellemek
# icin var oldugu sizintiyi TAM OLARAK acar ve basarili bir duzeltme
# gibi gorunur. O yuzden burasi surumu okuyup acik acik kapatiyor;
# kapatamazsa HIC BASLAMIYOR (fail-closed).
# ---------------------------------------------------------------------
VERI_TOPLAMA_KAPALI: Dict[str, Any] = {
    "user_info": False,
    "cookies": {"mode": "off"},
    "http_headers": {"request": {"mode": "off"}},
    "http_bodies": [],
    "url_query_params": {"mode": "off"},
    "graphql": {"document": False, "variables": False},
    "gen_ai": {"inputs": False, "outputs": False},
    "mcp": {"inputs": False, "outputs": False},
    "database_query_data": False,
    "queues": False,
    "stack_frame_variables": False,
    "frame_context_lines": 0,
}

# 2.x'te kullanilan anahtarlar.
GIZLILIK_2X: Dict[str, Any] = {
    "send_default_pii": False,
    "include_local_variables": False,
    "profiles_sample_rate": 0.0,
}


def _gizlilik_secenekleri() -> Tuple[Dict[str, Any], str]:
    """Kurulu sentry-sdk'ye uygun gizlilik anahtarlarini dondur.

    (secenekler, hata_metni) doner. Hata bos degilse init DENENMEMELI:
    gizliligi kuramadigimiz bir SDK'ye veri gondermektense hic
    gondermemek dogrusu.
    """
    try:
        from sentry_sdk.consts import DEFAULT_OPTIONS  # noqa: PLC0415
        mevcut = set(DEFAULT_OPTIONS)
    except Exception:  # noqa: BLE001
        mevcut = set()

    if "data_collection" in mevcut:                      # 3.x ve sonrasi
        return {"data_collection": dict(VERI_TOPLAMA_KAPALI)}, ""
    if mevcut and not mevcut.issuperset(GIZLILIK_2X):
        eksik = sorted(set(GIZLILIK_2X) - mevcut)
        return {}, ("bu sentry-sdk surumu gizlilik anahtarlarini "
                    f"tanimiyor (eksik: {', '.join(eksik)}; "
                    "data_collection da yok)")
    if not mevcut:
        # DEFAULT_OPTIONS okunamadi. Korlemesine 2.x varsayip PII acik
        # birakmaktansa durmak daha iyi.
        return {}, ("sentry-sdk secenek listesi okunamadi; hangi gizlilik "
                    "anahtarlarinin gecerli oldugu dogrulanamadi")
    return dict(GIZLILIK_2X), ""


def _sentry_ortam() -> str:
    """ONKO_SENTRY_ORTAM, yoksa GBM_SENTRY_ORTAM, yoksa 'yerel'."""
    for _ad in ("ONKO_SENTRY_ORTAM", "GBM_SENTRY_ORTAM"):
        _v = (os.environ.get(_ad) or "").strip()
        if _v:
            return _v
    return "yerel"


def dsn() -> str:
    # config'e BILEREK bagimli degiliz (modul docstring'ine bak), o
    # yuzden ONKO_/GBM_ ikilisi burada elle. Yeni ad once denenir.
    for _ad in ("ONKO_SENTRY_DSN", "GBM_SENTRY_DSN"):
        _d = (os.environ.get(_ad) or "").strip()
        if _d:
            return _d
    return ""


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
        # DOKUNULMAZ anahtarlarin DEGERI hic temizlenmez (yukaridaki nota
        # bak): maskelenirse olay gecersiz olur ve Sentry 400 doner.
        return {k: (v if k in DOKUNULMAZ else _derin_temizle(v, derinlik + 1))
                for k, v in nesne.items()}
    if isinstance(nesne, (list, tuple)):
        tur = type(nesne)
        return tur(_derin_temizle(v, derinlik + 1) for v in nesne)
    return nesne


def _cikar_toplananlar(olay: Dict[str, Any]) -> Dict[str, Any]:
    """SDK'nin hic toplamamasi gereken alanlari olaydan SOK.

    Neden iki kat: yerel degiskenlerin, cerezlerin ve PII'nin
    gonderilmemesi `sentry_sdk.init` secenklerine dayaniyordu. 17 Aralik
    2026'da olcduk ki sentry-sdk 3.x tam o varsayilanlari TERSINE
    cevirmis (`stack_frame_variables=True`, `user_info=True`). Surum
    yukseltmesi sessizce sizinti acabiliyorsa, tek katman yetmez: burasi
    SDK ne ayarlanmis olursa olsun ayni alanlari siler.
    """
    for deger in (olay.get("exception"), olay.get("threads")):
        if not isinstance(deger, dict):
            continue
        for giris in deger.get("values") or []:
            if not isinstance(giris, dict):
                continue
            iz = giris.get("stacktrace")
            if not isinstance(iz, dict):
                continue
            for cerceve in iz.get("frames") or []:
                if isinstance(cerceve, dict):
                    for alan in ("vars", "pre_context", "post_context",
                                 "context_line"):
                        cerceve.pop(alan, None)
    istek = olay.get("request")
    if isinstance(istek, dict):
        for alan in ("cookies", "env", "data", "headers"):
            istek.pop(alan, None)
    olay.pop("user", None)
    return olay


def _once_gonder(olay: Dict[str, Any], ipucu: Any) -> Optional[Dict[str, Any]]:
    """Sentry'ye giden her olay BURADAN geciyor.

    Hata yutulmuyor ama olayi da dusurmuyoruz: temizlik basarisizsa olay
    HIC gonderilmez. "Belki temizlenmistir" diye gondermek, bu modulun
    varlik sebebine aykiri.
    """
    try:
        return _derin_temizle(_cikar_toplananlar(olay))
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
    gizlilik, gizlilik_hatasi = _gizlilik_secenekleri()
    if gizlilik_hatasi:
        _ETKIN = False
        _SON_DURUM = (f"KAPALI: {gizlilik_hatasi}. Veri kisitlamalari "
                      "kurulamadigi icin HIC baslatilmadi (fail-closed). "
                      "Cozum: pip install -U sentry-sdk")
        return _SON_DURUM
    try:
        sentry_sdk.init(
            dsn=d,
            environment=_sentry_ortam(),
            release=surum or None,
            # --- VERI KISITLAMALARI (modul docstring'inde gerekcesi) ---
            # Surume gore degisen anahtarlar _gizlilik_secenekleri()'nden
            # geliyor; yukaridaki uzun nota bak.
            **gizlilik,
            max_breadcrumbs=25,
            before_send=_once_gonder,
            # Ornekleme: cokme nadir, hepsini istiyoruz. Performans izleme
            # ise KAPALI -- her istegi izlemek bu sunucuda yalnizca
            # gurultu ve fazladan veri demek.
            sample_rate=1.0,
            traces_sample_rate=0.0,
        )
    except Exception as exc:  # noqa: BLE001
        _ETKIN = False
        # Mesaji da bas: yalnizca "(TypeError)" demek, 17 Aralik'ta
        # hangi secenegin reddedildigini bulmak icin ayrica elle SDK
        # kurcalamayi gerektirdi. Ama once DSN'i cikar -- bazi
        # istisnalar onu metne koyuyor ve DSN log'a dusmemeli.
        _mesaj = str(exc)
        _d = dsn()
        if _d and _d in _mesaj:
            _mesaj = _mesaj.replace(_d, "<dsn>")
        _SON_DURUM = (f"KAPALI: sentry baslatilamadi "
                      f"({type(exc).__name__}: {_mesaj[:200]})")
        return _SON_DURUM
    _ETKIN = True
    _SON_DURUM = (f"ACIK (ortam: {_sentry_ortam()})"
                  " -- yerel degiskenler, PII, alan anahtarlari ve ev "
                  "dizini yollari gonderilmiyor")
    return _SON_DURUM


def bildir(exc: BaseException, baglam: Optional[Dict[str, Any]] = None) -> bool:
    """Bir istisnayi bildir. Kapaliysa False doner ve hicbir sey yapmaz."""
    if not _ETKIN:
        return False
    global _SON_DURUM
    try:
        import sentry_sdk  # noqa: PLC0415
        # push_scope sentry-sdk 3.x'te KALDIRILDI; yerine new_scope geldi.
        # 17 Aralik 2026'da olculdu: eski ad cagrilinca bildir() sessizce
        # False donuyordu, yani sunucu cokmuyor ama hata da HIC
        # bildirilmiyordu. Sessiz basarisizlik, bu modulun en kotu hali.
        kapsam_ac = getattr(sentry_sdk, "new_scope", None) or \
            getattr(sentry_sdk, "push_scope", None)
        if baglam and kapsam_ac is not None:
            with kapsam_ac() as kapsam:
                for k, v in _derin_temizle(dict(baglam)).items():
                    kapsam.set_tag(k, v)
                sentry_sdk.capture_exception(exc)
        else:
            sentry_sdk.capture_exception(exc)
        return True
    except Exception as hata:  # noqa: BLE001
        # Hata bildirimi coktugu icin sunucu cokmemeli -- ama sessiz de
        # kalmamali: durum metnine yaz ki arayuzde gorunsun.
        _SON_DURUM = (f"ACIK ama GONDERIM BASARISIZ "
                      f"({type(hata).__name__}) -- cokmeler Sentry'ye "
                      "ulasmiyor olabilir")
        return False
