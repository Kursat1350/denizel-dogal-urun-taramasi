#!/usr/bin/env python3
"""a43_omur.py — A43 deneyinin ORTAK CETVELI.

NEDEN AYRI BIR DOSYA
====================
A43'un sorusu tek bir sayi degil, bir KARSILASTIRMA: yoklayan bir Colab
defteri, Gradio acan bir defterden daha mi uzun yasiyor?

Iki kol ayri ayri olculurse karsilastirma GECERSIZ olur: biri 30 saniyede
bir, oteki dakikada bir yazsa; biri sapmayi sayip oteki saymasa; biri
oturum oldugunde farkli bir sey bassa -- cikan iki sayi ayni seyi olcmus
olmaz. O yuzden olcum ALETI burada, tek yerde duruyor ve iki kol da bunu
kullaniyor. Kollar yalnizca "defter ne yapiyor" kisminda ayriliyor:

  - a43_yoklama.py : disariya dogru bir sunucuyu yokluyor.
  - a43_gradio.py  : BASLAT.py ile Gradio arayuzunu aciyor (kullanicilarin
                     gercekten kostugu yol).

NASIL OLCUYOR
=============
Her turda tek satir basar ve ayni satiri bir kutuge yazar. Oturum uyarisiz
kapatilirsa SON BASILAN SATIRIN saati, o kolun cevabidir.

Iki tur arasindaki GERCEK sure de yazilir. Beklenenden sapma, oturumun
oldurulmeden once yavaslatildigini gosterir -- "kapatildi"dan daha yumusak
ama ayni derecede onemli, ayri bir sonuc.

SAPMA OLCUMUNDE BIR TUZAK VAR ve burada cozuldu: geri cekilme sirasinda
beklenen sure zaten buyuyor. Sapmayi sabit `aralik` ile karsilastirmak, her
ag kesintisini sahte bir "Colab bizi yavaslatti" sinyaline cevirir. O yuzden
karsilastirma, BIR ONCEKI TURDA kararlastirilan beklemeyle yapiliyor.

CIKTI ASCII: Windows konsolu Turkce harfleri her kodlamada basamiyor; olcum
kutugunun okunamaz hale gelmemesi icin cikti sade harflerle yazilir. Not
defterlerinin aciklama metinleri tam Turkce.
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional, Tuple

# Ucretsiz Colab'da bir defter en fazla 12 saat kosar.
VARSAYILAN_SURE_SAAT = 12.0

# Ust uste basarisizlikta geri cekilme tavani (saniye).
GERI_CEKILME_TAVANI = 300


class OmurBitti(Exception):
    """Kol, olcumun bitmesi gerektigini soyluyor (sebebiyle birlikte)."""

    def __init__(self, sebep: str) -> None:
        super().__init__(sebep)
        self.sebep = sebep


def simdi() -> datetime:
    return datetime.now(timezone.utc).astimezone()


class Omur:
    """A43'un iki kolunun da kullandigi olcum aleti."""

    def __init__(self, ad: str, aralik: int,
                 sure_saat: float = VARSAYILAN_SURE_SAAT,
                 kutuk: str = "a43_kutuk.txt",
                 geri_cekilme: bool = True) -> None:
        self.ad = ad
        self.aralik = aralik
        self.sure_saat = sure_saat
        self.kutuk_yolu = Path(kutuk)
        self.geri_cekilme = geri_cekilme

        self.basladi: Optional[datetime] = None
        self.sira = 0
        self.basarisiz = 0
        self.ust_uste = 0
        self.sapma_sayisi = 0
        self.en_buyuk_sapma = 0.0
        # Bir onceki turda NE KADAR beklemeye karar verdigimiz. Sapma bununla
        # karsilastirilmali, sabit `aralik` ile DEGIL (yukaridaki tuzak).
        self.beklenen_aralik = aralik

    # ---------------------------------------------------------------- yazma
    def yaz(self, satir: str) -> None:
        print(satir, flush=True)      # flush: Colab ciktiyi aninda gostersin
        try:
            with self.kutuk_yolu.open("a", encoding="utf-8") as f:
                f.write(satir + "\n")
        except OSError:
            pass                      # kutuk yazilamazsa olcum yine de surer

    def baslik(self, ek_satirlar: Tuple[str, ...] = ()) -> None:
        self.basladi = simdi()
        self.yaz("=" * 68)
        self.yaz(f"A43 DENEYI -- {self.ad}")
        self.yaz("=" * 68)
        self.yaz(f"Baslangic : {self.basladi.isoformat(timespec='seconds')}")
        self.yaz(f"Olcum araligi: {self.aralik} saniye")
        self.yaz(f"Ust sinir : {self.sure_saat} saat")
        for s in ek_satirlar:
            self.yaz(s)
        self.yaz("-" * 68)
        self.yaz("Sutunlar: #sira | saat | gecen sure | durum | "
                 "onceki olcumden beri")
        self.yaz("-" * 68)

    # ----------------------------------------------------------------- tur
    def _satir(self, durum: str, gercek_aralik: float, ek: str) -> None:
        gecen = simdi() - self.basladi
        saat, kalan = divmod(int(gecen.total_seconds()), 3600)
        dakika, saniye = divmod(kalan, 60)

        sapma = ""
        if self.sira > 1 and gercek_aralik > self.beklenen_aralik * 1.5:
            self.sapma_sayisi += 1
            self.en_buyuk_sapma = max(self.en_buyuk_sapma, gercek_aralik)
            sapma = f"  <-- SAPMA (beklenen ~{self.beklenen_aralik}s)"

        satir = (f"#{self.sira:<5d} | {simdi().strftime('%H:%M:%S')} | "
                 f"{saat:02d}:{dakika:02d}:{saniye:02d} | "
                 f"{durum:>6} | {gercek_aralik:5.1f}s{sapma}")
        if ek:
            satir += f"  [{ek}]"
        self.yaz(satir)

    # --------------------------------------------------------------- dongu
    def dongu(self, tur: Callable[[], Tuple[str, bool, str]]) -> dict:
        """`tur()` her olcumde bir kez cagrilir.

        Donmesi gereken: (durum_etiketi, basarili_mi, ek_not).
        Olcumun bitmesi gerekiyorsa OmurBitti firlatir.
        """
        if self.basladi is None:
            self.baslik()
        bitis_zamani = time.monotonic() + self.sure_saat * 3600
        onceki = time.monotonic()
        sebep = "SURE DOLDU (ust sinira ulasildi)"

        try:
            while time.monotonic() < bitis_zamani:
                self.sira += 1
                try:
                    durum, basarili, ek = tur()
                except OmurBitti as b:
                    sebep = b.sebep
                    self._satir("BITTI", time.monotonic() - onceki, b.sebep)
                    break

                yeni = time.monotonic()
                gercek = yeni - onceki if self.sira > 1 else 0.0
                onceki = yeni

                if basarili:
                    self.ust_uste = 0
                else:
                    self.basarisiz += 1
                    self.ust_uste += 1

                self._satir(durum, gercek, ek)

                if self.ust_uste and self.geri_cekilme:
                    bekle = min(self.aralik * (2 ** (self.ust_uste - 1)),
                                GERI_CEKILME_TAVANI)
                    if bekle != self.aralik:
                        self.yaz(f"        geri cekilme: {bekle}s "
                                 f"({self.ust_uste} ust uste basarisiz)")
                else:
                    bekle = self.aralik

                self.beklenen_aralik = bekle
                if time.monotonic() + bekle >= bitis_zamani:
                    break
                time.sleep(bekle)
        except KeyboardInterrupt:
            sebep = "ELLE DURDURULDU (hucre durduruldu)"

        return self.bitir(sebep)

    # --------------------------------------------------------------- sonuc
    def bitir(self, sebep: str) -> dict:
        bitti = simdi()
        toplam = bitti - self.basladi
        sonuc = {
            "kol": self.ad,
            "baslangic": self.basladi.isoformat(timespec="seconds"),
            "bitis": bitti.isoformat(timespec="seconds"),
            "gecen_saat": round(toplam.total_seconds() / 3600, 3),
            "olcum": self.sira,
            "basarisiz": self.basarisiz,
            "sapma": self.sapma_sayisi,
            "en_buyuk_sapma_sn": round(self.en_buyuk_sapma, 1),
            "bitis_sebebi": sebep,
            "aralik_sn": self.aralik,
        }
        self.yaz("-" * 68)
        self.yaz("SONUC BLOGU -- bunu oldugu gibi kopyala")
        self.yaz("-" * 68)
        self.yaz(json.dumps(sonuc, indent=2, ensure_ascii=True))
        self.yaz("-" * 68)
        self.yaz("ONEMLI: bu blok yalnizca defter KENDILIGINDEN bittiyse")
        self.yaz("basilir. Colab oturumu uyarisiz kapattiysa blok HIC")
        self.yaz("BASILMAZ; o zaman cevap, yukaridaki SON '#sira' satirinin")
        self.yaz("saatidir. Bu bir basarisizlik degil, deneyin asil olcmek")
        self.yaz("istedigi seydir.")
        self.yaz("=" * 68)
        return sonuc
