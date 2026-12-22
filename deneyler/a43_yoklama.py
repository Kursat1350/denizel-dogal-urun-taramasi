#!/usr/bin/env python3
"""a43_yoklama.py — A43 deneyi: yoklayan bir not defteri ne kadar yasiyor?

NE OLCUYOR
==========
A43'te Arat sunu onerdi: arayuz ana sitede dursun, hesaplama kullanicinin
KENDI Colab hesabinda kossun. O tasarimda Colab not defteri Gradio ACMAZ,
tunel ACMAZ; yalnizca disariya dogru bir sunucuyu YOKLAR ("is var mi?").

Colab'in SSS'i ucretsiz katmanda "not defteri arayuzunu atlayip web
arayuzuyle etkilesmek" ve "dagitik hesaplama iscisi" kullanimini kisitli
sayiyor ve oturumu UYARISIZ kapatabilecegini soyluyor. Yoklayan bir defter
bu tanima girer mi, girerse ne kadar surede kapatilir -- BU OLCULMEDI.
A43'un karari: "once deney, sonra tasarim." Bu dosya o deney.

NE YAPMIYOR
===========
- Oturumu yapay olarak canli tutan HICBIR numara yok. Google boyle bir yol
  vermiyor ve kisitlari dolanmaya calismak oturumun kapatilmasina yol acar.
  Bu bir OLCUM; kisitlari asma denemesi degil.
- Hicbir molekul, hicbir kisisel veri gonderilmez. Yalnizca sunucunun
  herkese acik durum ucu (/v1/durum) okunur; o uc da yalnizca doluluk
  sayilari dondurur.
- Gradio acilmaz, tunel acilmaz, Drive'a dokunulmaz.

NASIL OLCUYOR
=============
Her yoklamada tek satir basar ve ayni satiri bir kutuge de yazar. Oturum
uyarisiz kapatilirsa SON BASILAN SATIRIN saati, deneyin cevabidir.

Ayrica iki yoklama arasindaki GERCEK sureyi de yazar. Beklenen aralikdan
belirgin sapma, oturumun oldurulmeden once yavaslatildigini/dondurdugunu
gosterir -- bu, "kapatildi"dan daha yumusak ama ayni derecede onemli bir
sonuctur ve yalnizca bu olcumle gorunur.

CIKTI ASCII: Windows konsolu Turkce harfleri her kodlamada basamiyor;
olcum kutugunun okunamaz hale gelmemesi icin cikti sade harflerle yazilir.
Not defterinin aciklama metinleri tam Turkce.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# OnkoSilico'nun kendi sunucusu (A41). Yalnizca OKUNUR.
VARSAYILAN_ADRES = "https://onkosilico-devam.onkosilico.workers.dev/v1/durum"

# Istemci kimligi: Cloudflare, Python'un varsayilan kimligini bot sayip 403
# donduruyor (kusur 41). Burada da gerekli.
KIMLIK = "OnkoSilico-A43-deney/1"

# Varsayilan yoklama araligi. Hesap asagida, butce_yaz() icinde.
VARSAYILAN_ARALIK = 30

# Ucretsiz Colab'da bir defter en fazla 12 saat kosar; deneyin kendiliginden
# bitmesi icin ust sinir.
VARSAYILAN_SURE_SAAT = 12.0

# Worker ucretsiz katmani: gunde 100 bin istek (asim HATA verir, fatura
# CIKARMAZ).
GUNLUK_ISTEK_TAVANI = 100_000

# Ust uste basarisizlikta geri cekilme (backoff). Sunucu ya da ag gecici
# olarak dusunce saniyede bir vurmak hem anlamsiz hem de istek butcesini
# yakar.
GERI_CEKILME_TAVANI = 300


def _simdi() -> datetime:
    return datetime.now(timezone.utc).astimezone()


def butce_yaz(aralik: int) -> None:
    """Istek butcesini ACIKCA yaz: A43'teki sayilar dogrulanabilsin."""
    gunluk = round(86400 / aralik)
    esza = GUNLUK_ISTEK_TAVANI // gunluk if gunluk else 0
    print(f"Yoklama araligi   : {aralik} saniye")
    print(f"Gunluk istek      : {gunluk} (bir defter icin)")
    print(f"Worker gunluk tavan: {GUNLUK_ISTEK_TAVANI}")
    print(f"Ayni anda kac defter sigar: ~{esza}")
    if esza < 10:
        print("UYARI: bu aralikla ayni anda 10 defter bile sigmiyor; "
              "gercek tasarimda aralik buyutulmeli.")


def tek_yoklama(adres: str, zaman_asimi: int = 20):
    """Tek istek. (http_kodu, hata_metni) dondurur; hata yoksa ikincisi ''."""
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
    """Yoklama dongusu. Oturum oldurulurse son satir sonucu verir."""
    kutuk_yolu = Path(kutuk)
    basladi = _simdi()
    bitis_zamani = time.monotonic() + sure_saat * 3600

    def yaz(satir: str) -> None:
        print(satir, flush=True)        # flush: Colab ciktiyi aninda gostersin
        try:
            with kutuk_yolu.open("a", encoding="utf-8") as f:
                f.write(satir + "\n")
        except OSError:
            pass                        # kutuk yazilamazsa olcum yine de surer

    yaz("=" * 68)
    yaz("A43 DENEYI -- yoklayan not defteri ne kadar yasiyor?")
    yaz("=" * 68)
    yaz(f"Baslangic : {basladi.isoformat(timespec='seconds')}")
    yaz(f"Adres     : {adres}")
    yaz(f"Ust sinir : {sure_saat} saat")
    butce_yaz(aralik)
    yaz("-" * 68)
    yaz("Sutunlar: #sira | saat | gecen sure | HTTP | onceki yoklamadan beri")
    yaz("-" * 68)

    sira = 0
    basarisiz = 0
    ust_uste = 0
    sapma_sayisi = 0
    en_buyuk_sapma = 0.0
    onceki = time.monotonic()
    # Bir onceki turda NE KADAR beklemeye karar verdigimiz. Sapma bununla
    # karsilastirilmali, `aralik` ile DEGIL: geri cekilme sirasinda beklenen
    # sure zaten buyuk oluyor ve `aralik` ile karsilastirmak her geri
    # cekilmeyi sahte bir "Colab bizi yavaslatti" sinyaline cevirir. Ilk
    # olcumde bu hata vardi; kutuk yanlis sinyalle dolup sonucu yanlis
    # okutabilirdi.
    beklenen_aralik = aralik

    try:
        while time.monotonic() < bitis_zamani:
            sira += 1
            kod, hata = tek_yoklama(adres)
            simdi_m = time.monotonic()
            arali_gercek = simdi_m - onceki if sira > 1 else 0.0
            onceki = simdi_m

            if kod == 200:
                ust_uste = 0
            else:
                basarisiz += 1
                ust_uste += 1

            gecen = _simdi() - basladi
            saat, kalan = divmod(int(gecen.total_seconds()), 3600)
            dakika, saniye = divmod(kalan, 60)

            # Beklenenden %50 fazla gecikme = oturum yavaslatilmis olabilir.
            # Bunu AYRICA sayiyoruz: "kapatildi" ile "dondurdu" ayri sonuclar.
            sapma = ""
            if sira > 1 and arali_gercek > beklenen_aralik * 1.5:
                sapma_sayisi += 1
                en_buyuk_sapma = max(en_buyuk_sapma, arali_gercek)
                sapma = f"  <-- SAPMA (beklenen ~{beklenen_aralik}s)"

            satir = (f"#{sira:<5d} | {_simdi().strftime('%H:%M:%S')} | "
                     f"{saat:02d}:{dakika:02d}:{saniye:02d} | "
                     f"{kod if kod else 'HATA':>4} | "
                     f"{arali_gercek:5.1f}s{sapma}")
            if hata:
                satir += f"  [{hata}]"
            yaz(satir)

            if ust_uste:
                bekle = min(aralik * (2 ** (ust_uste - 1)), GERI_CEKILME_TAVANI)
                if bekle != aralik:
                    yaz(f"        geri cekilme: {bekle}s "
                        f"({ust_uste} ust uste basarisiz)")
            else:
                bekle = aralik

            beklenen_aralik = bekle
            if time.monotonic() + bekle >= bitis_zamani:
                break
            time.sleep(bekle)

        bitis_sebebi = "SURE DOLDU (ust sinira ulasildi)"
    except KeyboardInterrupt:
        bitis_sebebi = "ELLE DURDURULDU (hucre durduruldu)"

    bitti = _simdi()
    toplam = bitti - basladi
    saat, kalan = divmod(int(toplam.total_seconds()), 3600)
    dakika, saniye = divmod(kalan, 60)

    sonuc = {
        "baslangic": basladi.isoformat(timespec="seconds"),
        "bitis": bitti.isoformat(timespec="seconds"),
        "gecen_saat": round(toplam.total_seconds() / 3600, 3),
        "yoklama": sira,
        "basarisiz": basarisiz,
        "sapma": sapma_sayisi,
        "en_buyuk_sapma_sn": round(en_buyuk_sapma, 1),
        "bitis_sebebi": bitis_sebebi,
        "aralik_sn": aralik,
        "adres": adres,
    }

    yaz("-" * 68)
    yaz("SONUC BLOGU -- bunu oldugu gibi kopyala")
    yaz("-" * 68)
    yaz(json.dumps(sonuc, indent=2, ensure_ascii=True))
    yaz("-" * 68)
    yaz("ONEMLI: bu blok yalnizca defter KENDILIGINDEN bittiyse basilir.")
    yaz("Colab oturumu uyarisiz kapattiysa bu blok HIC BASILMAZ; o zaman")
    yaz("cevap, yukaridaki SON '#sira' satirinin saatidir. Bu bir")
    yaz("basarisizlik degil, deneyin asil olcmek istedigi seydir.")
    yaz("=" * 68)
    return sonuc


def main(argv=None) -> int:
    a = argparse.ArgumentParser(
        description="A43 deneyi: yoklayan not defteri ne kadar yasiyor?")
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
