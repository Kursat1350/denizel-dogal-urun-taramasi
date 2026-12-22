#!/usr/bin/env python3
"""a43_gradio.py — A43 deneyi, GRADIO KOLU (karsilastirma kolu).

NEDEN BU KOL VAR
================
A43'un sorusu "yoklayan defter ne kadar yasiyor" DEGIL; soru bir
KARSILASTIRMA: yoklayan defter, Gradio acan defterden daha mi uzun yasiyor?

Tek bir sayiya bakip "yoklama daha iyi" demek, olculmeyeni olculdu saymak
olur. Bu kol o yuzden var: ayni hesapta, ayni olcum aletiyle (a43_omur.py),
bugun kullanicilarin GERCEKTEN kostugu yolu olcuyor.

NE YAPIYOR
==========
BASLAT.py'yi `--arayuz` kipiyle AYRI BIR SURECTE baslatiyor -- yani
`notebooks/BASLA.ipynb` ne yapiyorsa onu: Gradio aciliyor, paylasim tuneli
aciliyor. Sonra on planda omur olcumu kosuyor ve her turda surecin hala
yasadigini denetliyor.

BASLAT.py'ye HIC DOKUNULMADI. Olcum disarida duruyor; olculen sey,
kullanicinin kostugu kodun aynisi. Yoksa "olctugumuz sey kullanicinin
kostugu sey mi" sorusu cevapsiz kalirdi.

KURULUM SURESI OLCUME KARISMASIN DIYE
=====================================
BASLAT.py Colab'da once bagimliliklari kuruyor; bu dakikalar aliyor ve o
sirada ortada bir Gradio yok. Bu yuzden kol, paylasim baglantisi ilk
gorundugu ani AYRI BIR SATIR olarak basiyor. Boylece "defter ne kadar
yasadi" ile "Gradio ne kadar ayakta kaldi" ayri ayri okunabiliyor; ikisini
tek sayiya karistirmak karsilastirmayi bozardi.

NE YAPMIYOR
===========
- Oturumu yapay olarak canli tutan HICBIR numara yok. Bu bir OLCUM;
  Colab'in kisitlarini asma denemesi degil.
- Olcumun kendisi disariya hicbir sey gondermez. (Gradio'nun kendi tuneli
  acilir; o zaten olculen davranisin ta kendisi.)
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a43_omur import Omur, OmurBitti, VARSAYILAN_SURE_SAAT   # noqa: E402

VARSAYILAN_ARALIK = 30
VARSAYILAN_DEPO = "Kursat1350/denizel-dogal-urun-taramasi"
VARSAYILAN_DAL = "main"

# Gradio'nun paylasim baglantisi. Bunu YAKALAMAK onemli: baglantinin
# gorundugu an, "arayuz gercekten acildi" demektir.
BAGLANTI = re.compile(r"https://[0-9a-z]+\.gradio\.live\S*")


def baslat_getir(yol: Path, depo: str, dal: str) -> Path:
    """BASLAT.py yoksa depodan indir (defterin yaptiginin aynisi)."""
    if yol.exists():
        return yol
    ham = f"https://raw.githubusercontent.com/{depo}/{dal}/BASLAT.py"
    print(f"BASLAT.py iniyor: {ham}", flush=True)
    istek = urllib.request.Request(
        ham, headers={"user-agent": "OnkoSilico-A43-deney/1"})
    with urllib.request.urlopen(istek, timeout=120) as c:
        kaynak = c.read().decode("utf-8")
    # newline="": depodaki dosyayla birebir ayni kalsin.
    yol.write_text(kaynak, encoding="utf-8", newline="")
    print(f"Indi: {len(kaynak)} bayt", flush=True)
    return yol


def kos(aralik: int = VARSAYILAN_ARALIK,
        sure_saat: float = VARSAYILAN_SURE_SAAT,
        kutuk: str = "a43_gradio_kutugu.txt",
        baslat: str = "BASLAT.py",
        depo: str = VARSAYILAN_DEPO,
        dal: str = VARSAYILAN_DAL,
        komut: list | None = None) -> dict:
    """Gradio kolu. `komut` yalnizca sinama icindir (BASLAT.py yerine gecer)."""
    cikti_yolu = Path("a43_gradio_baslat_ciktisi.txt")

    if komut is None:
        yol = baslat_getir(Path(baslat), depo, dal)
        komut = [sys.executable, str(yol), "--arayuz",
                 "--depo", depo, "--dal", dal]

    print(f"Baslatiliyor: {' '.join(komut)}", flush=True)
    cikti = cikti_yolu.open("w", encoding="utf-8")
    surec = subprocess.Popen(komut, stdout=cikti, stderr=subprocess.STDOUT,
                             text=True)

    o = Omur("GRADIO KOLU (arayuz + paylasim tuneli acik)",
             aralik, sure_saat, kutuk, geri_cekilme=False)
    o.baslik((f"BASLAT.py ciktisi: {cikti_yolu}",
              f"Surec kimligi    : {surec.pid}",
              "Not: kurulum dakikalar surer; paylasim baglantisi gorununce",
              "     ayri bir satir basilir."))

    durum = {"baglanti": "", "bildirildi": False}

    def tur():
        kod = surec.poll()
        if kod is not None:
            # Surec oldu: olcum biter. Sebebi KAYDA GECER -- "Colab kapatti"
            # ile "BASLAT.py coktu" ayri sonuclardir ve karistirilmamali.
            son = ""
            try:
                metin = cikti_yolu.read_text(encoding="utf-8",
                                             errors="replace")
                son = metin.strip().splitlines()[-1][:120] if metin.strip() \
                    else ""
            except OSError:
                pass
            raise OmurBitti(
                f"BASLAT.py SURECI BITTI (cikis kodu {kod})"
                + (f" | son satir: {son}" if son else ""))

        # Paylasim baglantisi gorundu mu?
        if not durum["bildirildi"]:
            try:
                m = BAGLANTI.search(
                    cikti_yolu.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                m = None
            if m:
                durum["baglanti"] = m.group(0)
                durum["bildirildi"] = True
                o.yaz(f"        >>> ARAYUZ ACILDI: {m.group(0)}")
                o.yaz("        >>> Gradio'nun ayakta kaldigi sure BU ANDAN "
                      "itibaren sayilmali.")

        return ("CANLI", True, "" if durum["bildirildi"] else "kuruluyor")

    try:
        sonuc = o.dongu(tur)
    finally:
        if surec.poll() is None:
            surec.terminate()
            try:
                surec.wait(timeout=20)
            except subprocess.TimeoutExpired:
                surec.kill()
        cikti.close()

    sonuc["gradio_baglantisi_gorundu"] = bool(durum["bildirildi"])
    if durum["baglanti"]:
        sonuc["gradio_baglantisi"] = durum["baglanti"]
    return sonuc


def main(argv=None) -> int:
    a = argparse.ArgumentParser(
        description="A43 deneyi, Gradio kolu: defter ne kadar yasiyor?")
    a.add_argument("--aralik", type=int, default=VARSAYILAN_ARALIK)
    a.add_argument("--sure", type=float, default=VARSAYILAN_SURE_SAAT)
    a.add_argument("--kutuk", default="a43_gradio_kutugu.txt")
    a.add_argument("--baslat", default="BASLAT.py")
    a.add_argument("--depo", default=VARSAYILAN_DEPO)
    a.add_argument("--dal", default=VARSAYILAN_DAL)
    n = a.parse_args(argv)
    if n.aralik < 5:
        print("Aralik 5 saniyeden kucuk olamaz.")
        return 2
    kos(n.aralik, n.sure, n.kutuk, n.baslat, n.depo, n.dal)
    return 0


if __name__ == "__main__":
    sys.exit(main())
