#!/usr/bin/env python3
"""a43_yoklama.py — A43 deneyi, YOKLAMA KOLU.

NE OLCUYOR
==========
A43'te Arat sunu onerdi: arayuz ana sitede dursun, hesaplama kullanicinin
KENDI Colab hesabinda kossun. O tasarimda Colab not defteri Gradio ACMAZ,
tunel ACMAZ; yalnizca disariya dogru bir sunucuyu YOKLAR ("is var mi?").

Colab'in SSS'i ucretsiz katmanda "not defteri arayuzunu atlayip web
arayuzuyle etkilesmek" ve "dagitik hesaplama iscisi" kullanimini kisitli
sayiyor ve oturumu UYARISIZ kapatabilecegini soyluyor. Yoklayan bir defter
bu tanima girer mi, girerse ne kadar surede kapatilir -- BU OLCULMEDI.
A43'un karari: "once deney, sonra tasarim." Bu dosya o deneyin bir kolu.

IKI KOL VAR, cunku A43'un sorusu bir KARSILASTIRMA:
  - a43_yoklama.py (bu dosya) : yalnizca yokluyor.
  - a43_gradio.py             : Gradio arayuzunu aciyor.
Ikisi de ayni olcum aletini (a43_omur.py) kullaniyor. Ayri ayri olculurse
cikan iki sayi ayni seyi olcmus olmaz ve karsilastirma gecersiz olur.

NE YAPMIYOR
===========
- Oturumu yapay olarak canli tutan HICBIR numara yok. Google boyle bir yol
  vermiyor ve kisitlari dolanmaya calismak oturumun kapatilmasina yol acar.
  Bu bir OLCUM; kisitlari asma denemesi degil.
- Hicbir molekul, hicbir kisisel veri gonderilmez. Yalnizca sunucunun
  herkese acik durum ucu (/v1/durum) okunur; o uc yalnizca doluluk sayilari
  dondurur.
- Gradio acilmaz, tunel acilmaz, Drive'a dokunulmaz.
"""
from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a43_omur import Omur, VARSAYILAN_SURE_SAAT      # noqa: E402

# OnkoSilico'nun kendi sunucusu (A41). Yalnizca OKUNUR.
VARSAYILAN_ADRES = "https://onkosilico-devam.onkosilico.workers.dev/v1/durum"

# Istemci kimligi: Cloudflare, Python'un varsayilan kimligini bot sayip 403
# donduruyor (kusur 41). Burada da gerekli.
KIMLIK = "OnkoSilico-A43-deney/1"

# Varsayilan yoklama araligi. Hesap asagida, butce_satirlari() icinde.
VARSAYILAN_ARALIK = 30

# Worker ucretsiz katmani: gunde 100 bin istek (asim HATA verir, fatura
# CIKARMAZ).
GUNLUK_ISTEK_TAVANI = 100_000


def butce_satirlari(aralik: int) -> tuple:
    """Istek butcesi: A43'teki sayilar dogrulanabilsin diye ACIKCA yazilir."""
    gunluk = round(86400 / aralik)
    esza = GUNLUK_ISTEK_TAVANI // gunluk if gunluk else 0
    satir = [f"Gunluk istek      : {gunluk} (bir defter icin)",
             f"Worker gunluk tavan: {GUNLUK_ISTEK_TAVANI}",
             f"Ayni anda kac defter sigar: ~{esza}"]
    if esza < 10:
        satir.append("UYARI: bu aralikla ayni anda 10 defter bile sigmiyor; "
                     "gercek tasarimda aralik buyutulmeli.")
    return tuple(satir)


def butce_yaz(aralik: int) -> None:
    for s in butce_satirlari(aralik):
        print(s)


def tek_yoklama(adres: str, zaman_asimi: int = 20):
    """Tek istek. (http_kodu, hata_metni); hata yoksa ikincisi ''."""
    istek = urllib.request.Request(adres, headers={"user-agent": KIMLIK})
    try:
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as c:
            c.read(2048)           # govdeyi tuket, ama hafizayi doldurma
            return c.status, ""
    except urllib.error.HTTPError as e:
        return e.code, f"HTTPError {e.code}"
    except Exception as e:                                   # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}"


def kos(adres: str = VARSAYILAN_ADRES,
        aralik: int = VARSAYILAN_ARALIK,
        sure_saat: float = VARSAYILAN_SURE_SAAT,
        kutuk: str = "a43_yoklama_kutugu.txt") -> dict:
    """Yoklama kolu. Oturum oldurulurse son satir sonucu verir."""
    o = Omur("YOKLAMA KOLU (Gradio yok, tunel yok)", aralik, sure_saat, kutuk)
    o.baslik((f"Adres     : {adres}",) + butce_satirlari(aralik))

    def tur():
        kod, hata = tek_yoklama(adres)
        return (str(kod) if kod else "HATA"), kod == 200, hata

    return o.dongu(tur)


def main(argv=None) -> int:
    a = argparse.ArgumentParser(
        description="A43 deneyi, yoklama kolu: defter ne kadar yasiyor?")
    a.add_argument("--adres", default=VARSAYILAN_ADRES)
    a.add_argument("--aralik", type=int, default=VARSAYILAN_ARALIK,
                   help="saniye (varsayilan 30)")
    a.add_argument("--sure", type=float, default=VARSAYILAN_SURE_SAAT,
                   help="ust sinir, saat (varsayilan 12)")
    a.add_argument("--kutuk", default="a43_yoklama_kutugu.txt")
    n = a.parse_args(argv)
    if n.aralik < 5:
        print("Aralik 5 saniyeden kucuk olamaz: sunucuya gereksiz yuk ve "
              "istek butcesini bosa harcar.")
        return 2
    kos(n.adres, n.aralik, n.sure, n.kutuk)
    return 0


if __name__ == "__main__":
    sys.exit(main())
