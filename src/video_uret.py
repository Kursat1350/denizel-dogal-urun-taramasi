#!/usr/bin/env python3
"""
video_uret.py — "Ogren" yazilarindan kisa, SESSIZ, ekran yazili dikey
videolar (A90).

    py -3 src/video_uret.py --yazi kan-beyin-bariyeri --dil tr
    py -3 src/video_uret.py --hepsi
    py -3 src/video_uret.py --yazi kan-beyin-bariyeri --dil tr --kare 5.0 k.png

Cikti: `videolar/cikti/<dil>/<yazi>.mp4` (1080x1920, 30 kare/sn, H.264,
ses izi yok). Yazisi hala `taslak: evet` olan dilin dosya adina `_ONAYSIZ`
eklenir. `videolar/cikti/` depoya GIRMEZ.

KURALLAR
  * Ekrandaki cumleler `videolar/sahneler/<yazi>.json` icinde. Her sahne,
    yayindaki yazinin hangi cumlesine dayandigini `yazi_cumlesi`nde tasir.
  * SAYI ELLE YAZILMAZ: metne `{ad}` yazilir, deger `sayi` alanindaki
    dosyadan okunur. Dosya yoksa uretim DURUR, sayi uydurulmaz.
  * Gorseller gercek veriden: yapilar ChEMBL'den, protein PDB dosyasindan,
    kapi noktalari kosumun kendi tablosundan. Tek sematik cizim damar;
    bunu video kendisi soyluyor.
  * Renkler `docs/temalar.css`ten okunur, burada renk yazili degil.

Bunlari `tests/test_video.py` olcuyor.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC = Path(__file__).resolve().parent
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import ogren  # noqa: E402

KOK = SRC.parent
SAHNELER = KOK / "videolar" / "sahneler"
YAPILAR = KOK / "videolar" / "veri" / "ilac_yapilari.json"
CIKTI = KOK / "videolar" / "cikti"

EN, BOY, FPS = 1080, 1920, 30

# PLATFORMLARIN DUGMELERI KENARLARA BINER. Bu paylar TAHMIN, platformlarin
# olcusu degil; degistirmek icin yalnizca bu satir yeter.
GUVENLI = {"ust": 250, "alt": 450, "sol": 90, "sag": 90}
X0, X1 = GUVENLI["sol"], EN - GUVENLI["sag"]
Y0, Y1 = GUVENLI["ust"], BOY - GUVENLI["alt"]

TEMA = "deniz"
SITE = "onkosilico.me"
SABIT = {
    "tr": {"seri": "Öğren", "kaynak": "Kaynak",
           "uyari": "Bilgisayar tahmini, tedavi değildir."},
    "en": {"seri": "Learn", "kaynak": "Source",
           "uyari": "A computer prediction, not a treatment."},
}
DILLER = tuple(SABIT)

EN_COK_KELIME_SN = 3.0
EN_AZ_SAHNE_SN = 2.5
TOPLAM_SN = (15.0, 20.0)

GRAFIK = (X0, 720, X1, 1230)          # sahne ciziminin kutusu
GRAFIK_KAPANIS = (X0, 690, X1, 1020)  # kapanista altta cagri ve adres var
DENIZ = 1560                          # susleme dalgasinin olagan yeri


class VideoHatasi(Exception):
    """Sahne dosyasinda ya da veride duzeltilmesi gereken bir sey var."""


# ---------------------------------------------------------------------------
# Renk
# ---------------------------------------------------------------------------
@lru_cache(None)
def renkler() -> Dict[str, Tuple[int, int, int]]:
    css = (KOK / "docs" / "temalar.css").read_text(encoding="utf-8")
    m = re.search(r':root\[data-tema="%s"\]\s*\{(.*?)\n\}' % TEMA, css, re.S)
    if not m:
        raise VideoHatasi(f"temalar.css icinde `{TEMA}` temasi yok")
    return {ad: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
            for ad, h in re.findall(r"--([\w-]+):\s*#([0-9a-fA-F]{6})\b",
                                    m.group(1))}


def karistir(a, b, oran: float) -> Tuple[int, int, int]:
    """oran 0 -> a, 1 -> b."""
    return tuple(int(round(x + (y - x) * oran)) for x, y in zip(a, b))


def parlaklik(rgb) -> np.ndarray:
    """WCAG bagil parlakligi; tek renk ya da (..., 3) dizi alir."""
    c = np.asarray(rgb, dtype=float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def kontrast(a, b) -> float:
    x, y = float(parlaklik(a)), float(parlaklik(b))
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


# ---------------------------------------------------------------------------
# Sahne dosyasi ve veri
# ---------------------------------------------------------------------------
@dataclass
class Video:
    ad: str
    dil: str
    ham: Dict
    yazi: "ogren.Yazi"
    sahneler: List[Dict]      # metni doldurulmus sahneler
    kaynak: str               # "Kaynak: Jimenez ve ark., 2018; ..."
    ek_not: str               # "Yapilar: ChEMBL" gibi ikinci kucuk satir
    seri: str

    @property
    def sure(self) -> float:
        return sum(s["sure_sn"] for s in self.sahneler)

    @property
    def kare_sayisi(self) -> int:
        return round(self.sure * FPS)

    @property
    def dosya(self) -> Path:
        ek = "_ONAYSIZ" if self.yazi.taslak else ""
        return CIKTI / self.dil / f"{self.ad}{ek}.mp4"


def yazi_yolu(ad: str, dil: str) -> Path:
    kok = KOK / "yazilar"
    return (kok if dil == "tr" else kok / dil) / f"{ad}.md"


def sahne_dosyasi(ad: str) -> Dict:
    yol = SAHNELER / f"{ad}.json"
    if not yol.exists():
        raise VideoHatasi(f"sahne dosyasi yok: {yol}")
    return json.loads(yol.read_text(encoding="utf-8"))


def bicimle(deger, tur: str, dil: str) -> str:
    if tur == "tamsayi":
        s = f"{int(deger):,}"
        return s.replace(",", ".") if dil == "tr" else s
    if tur == "tarih" and dil == "tr":
        y, a, g = deger.split("-")
        return f"{g}.{a}.{y}"
    return str(deger)


@lru_cache(None)
def _oku(dosya: str) -> str:
    yol = KOK / dosya
    if not yol.exists():
        raise VideoHatasi(f"veri dosyasi yok: {dosya}. Sayi uydurulmaz; "
                          "once ilgili kosumun ciktisi gerekli.")
    return yol.read_text(encoding="utf-8")


def sayi_oku(tanim: Dict):
    """`sayi` tanimindaki degeri DOSYADAN oku.

    .json icin `anahtar` noktali yol (`funnel.0.n`), digerleri icin tek
    grup tasiyan duzenli ifade.
    """
    ham, anahtar, tur = _oku(tanim["dosya"]), tanim["anahtar"], tanim["tur"]
    if tanim["dosya"].endswith(".json"):
        d = json.loads(ham)
        try:
            for p in anahtar.split("."):
                d = d[int(p)] if isinstance(d, list) else d[p]
        except (KeyError, IndexError, ValueError):
            raise VideoHatasi(f"{tanim['dosya']} icinde `{anahtar}` yok") \
                from None
    else:
        bulunan = re.findall(anahtar, ham, re.M)
        if len(bulunan) != 1:
            raise VideoHatasi(f"{tanim['dosya']} icinde `{anahtar}` "
                              f"{len(bulunan)} kez bulundu, 1 olmali")
        d = bulunan[0]
    if tur == "tamsayi":
        return int(str(d).replace(".", ""))
    if tur == "tarih":
        return re.match(r"\d{4}-\d{2}-\d{2}", str(d)).group(0)
    return str(d)


def sayilar(tanimlar: Optional[Dict], dil: str) -> Dict[str, str]:
    return {ad: bicimle(sayi_oku(t), t["tur"], dil)
            for ad, t in (tanimlar or {}).items()}


def doldur(metin, degerler: Dict[str, str]):
    """Metindeki `{ad}` yerlerini doldur (ic ice liste/sozluk olabilir)."""
    if isinstance(metin, str):
        try:
            return metin.format(**degerler)
        except KeyError as e:
            raise VideoHatasi(f"`{metin}` icindeki {e} icin `sayi` "
                              "tanimi yok") from None
    if isinstance(metin, list):
        return [doldur(m, degerler) for m in metin]
    return {k: doldur(m, degerler) for k, m in metin.items()}


def metin_parcalari(metin) -> List[str]:
    """Bir sahnenin ekrana yazilan butun metin parcalari."""
    if isinstance(metin, str):
        return [metin]
    ic = metin.values() if isinstance(metin, dict) else metin
    return [p for m in ic for p in metin_parcalari(m)]


def kelime_sayisi(parcalar) -> int:
    """Bosluklarla ayrilan, icinde harf ya da rakam olan her parca."""
    return sum(any(c.isalnum() for c in k)
               for p in parcalar for k in p.split())


def kisa_kaynak(baslik: str) -> str:
    """"Jimenez ve ark., Marine ..., Clinics (2018)" -> "Jimenez ve ark., 2018"."""
    yil = re.search(r"\((\d{4})\)\s*$", baslik)
    if not yil:
        raise VideoHatasi(f"kaynagin yili okunamadi: {baslik!r}")
    return f"{baslik.split(',')[0].strip()}, {yil.group(1)}"


def video_yukle(ad: str, dil: str) -> Video:
    ham = sahne_dosyasi(ad)
    y = ogren.yazi_oku(yazi_yolu(ad, dil))
    sahneler = []
    for s in ham["sahneler"]:
        degerler = sayilar(s.get("sayi"), dil)
        sahneler.append({**s, "metin": doldur(s[f"metin_{dil}"], degerler)})
    kaynak = (f"{SABIT[dil]['kaynak']}: "
              + "; ".join(kisa_kaynak(y.kaynaklar[i - 1][0])
                          for i in ham["kaynaklar"]))
    ek_not = doldur(ham[f"ek_not_{dil}"], sayilar(ham.get("sayi"), dil))
    return Video(ad=ad, dil=dil, ham=ham, yazi=y, sahneler=sahneler,
                 kaynak=kaynak, ek_not=ek_not,
                 seri=f"{SABIT[dil]['seri']} · {ham['seri_no']}")


# ---------------------------------------------------------------------------
# Hareket yardimcilari
# ---------------------------------------------------------------------------
def yumusat(x: float) -> float:
    """0-1 arasini yumusak baslayip yumusak bitir."""
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def sayac(bas: int, son: int, oran: float) -> int:
    """Sayac animasyonu: `bas`tan `son`a sayarak giden ara deger."""
    return round(bas + (son - bas) * yumusat(oran))


def sek(deger, aralik: float):
    """Duvarlar arasinda gidip gelen (ucgen dalga) konum, 0..aralik."""
    m = np.mod(deger, 2 * aralik)
    return np.where(m > aralik, 2 * aralik - m, m)


# ---------------------------------------------------------------------------
# Yazi
# ---------------------------------------------------------------------------
@lru_cache(None)
def yazi_tipi_yolu(kalin: bool = False) -> str:
    import matplotlib
    ad = "DejaVuSans-Bold.ttf" if kalin else "DejaVuSans.ttf"
    return str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / ad)


@lru_cache(None)
def yazi_tipi(boy: int, kalin: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(yazi_tipi_yolu(kalin), boy)


def satirla(metin: str, tip, genislik: int) -> List[str]:
    satirlar, su = [], ""
    for k in metin.split():
        aday = f"{su} {k}".strip()
        if su and tip.getlength(aday) > genislik:
            satirlar.append(su)
            su = k
        else:
            su = aday
    return satirlar + [su]


@lru_cache(None)
def sigdir(metin: str, boy: int, kalin: bool, genislik: int,
           en_cok_satir: int) -> Tuple[int, Tuple[str, ...]]:
    """Yazi kutuya sigana kadar punto kucult."""
    while True:
        tip = yazi_tipi(boy, kalin)
        satirlar = satirla(metin, tip, genislik)
        if len(satirlar) <= en_cok_satir \
                and max(map(tip.getlength, satirlar)) <= genislik:
            # Ayni satir sayisinda en DENGELI bolunusu sec: tek kelimelik
            # satir kalmasin.
            def dengesizlik(ss):
                return float(np.var([tip.getlength(x) for x in ss]))
            for dar in range(genislik, genislik // 3, -20):
                aday = satirla(metin, tip, dar)
                if len(aday) == len(satirlar) \
                        and dengesizlik(aday) < dengesizlik(satirlar):
                    satirlar = aday
            return boy, tuple(satirlar)
        boy -= 2
        if boy < 24:
            raise VideoHatasi(f"yazi sigmiyor: {metin!r}")


class Tuval:
    """Kare + uzerine yazilan her yazinin kutusu.

    `olc=True` iken her yazinin ALTINDAKI gercek pikseller okunup en kotu
    karsitlik da kaydedilir (testler icin; uretimde kapali, yavaslatir).
    """

    def __init__(self, resim: Image.Image, olc: bool = False):
        self.resim, self.olc = resim, olc
        self.d = ImageDraw.Draw(resim)
        self.kutular: List[Dict] = []

    def yaz(self, x, y, metin, boy, renk, kalin=False, gorunur=1.0,
            hiza="sol") -> Tuple[int, int, int, int]:
        """Satirin UST kenari y olacak sekilde yaz; kapladigi kutuyu dondur."""
        tip = yazi_tipi(boy, kalin)
        if hiza != "sol":
            en = math.ceil(tip.getlength(metin)) + 1
            x = x - en if hiza == "sag" else x - en / 2
        kutu = self.d.textbbox((x, y), metin, font=tip)
        if kutu[0] < X0:        # T, Y gibi harfler 1-2 piksel sola tasiyor
            x += X0 - kutu[0]
            kutu = self.d.textbbox((x, y), metin, font=tip)
        kayit = {"metin": metin, "kutu": kutu, "boy": boy, "gorunur": gorunur}
        if self.olc:
            p = np.asarray(self.resim.crop(tuple(map(int, kutu))))
            isik = parlaklik(p.reshape(-1, 3))
            y_isik = float(parlaklik(renk))
            kayit["kontrast"] = min(
                (max(y_isik, z) + 0.05) / (min(y_isik, z) + 0.05)
                for z in (float(isik.min()), float(isik.max())))
        self.kutular.append(kayit)
        if gorunur < 1.0:
            zemin = self.resim.getpixel((min(EN - 1, int(kutu[0])),
                                         min(BOY - 1, int(kutu[1]))))
            renk = karistir(zemin, renk, gorunur)
        self.d.text((x, y), metin, font=tip, fill=renk)
        return kutu

    def paragraf(self, x, y, metin, boy, renk, kalin=False, gorunur=1.0,
                 en_cok_satir=3, genislik=None) -> int:
        """Satirlara bol, yaz; bir sonraki satirin y'sini dondur."""
        boy, satirlar = sigdir(metin, boy, kalin, genislik or X1 - int(x),
                               en_cok_satir)
        for s in satirlar:
            self.yaz(x, y, s, boy, renk, kalin, gorunur)
            y += round(boy * 1.22)
        return y


# ---------------------------------------------------------------------------
# Zemin ve cizim katmani
# ---------------------------------------------------------------------------
@lru_cache(None)
def _zemin() -> np.ndarray:
    r = renkler()
    k = np.linspace(0, 1, BOY)[:, None]
    satir = np.array(r["zemin"]) * (1 - k) + np.array(r["kart"]) * k
    return np.repeat(np.rint(satir)[:, None, :], EN, axis=1).astype(np.uint8)


def zemin_ciz(t: float, seviye: float) -> Image.Image:
    """Koyudan aciga gecen zemin + `seviye`den asagisi dalgali deniz."""
    r, tam = renkler(), _zemin().copy()
    x = np.arange(EN, dtype=np.float32)
    for i, (oran, kayma, genlik, boyu, hiz) in enumerate(
            ((.35, 0, 16, 620, .9), (.62, 46, 13, 470, -1.2),
             (.9, 104, 11, 380, 1.5))):
        sinir = seviye + kayma + genlik * np.sin(
            2 * math.pi * x / boyu + hiz * t + i * 1.7)
        renk = karistir(r["kart"], r["kart-2"], oran)
        # Karistirma yalnizca dalganin gezdigi dar seritte; altini duz boya.
        y0 = min(BOY, int(seviye + kayma - genlik) - 1)
        y1 = min(BOY, int(seviye + kayma + genlik) + 2)
        ys = np.arange(y0, y1, dtype=np.float32)[:, None]
        a = np.clip(ys - sinir[None, :] + .5, 0, 1)[..., None]
        tam[y0:y1] = np.rint(tam[y0:y1] * (1 - a)
                             + np.array(renk, np.float32) * a)
        tam[y1:] = renk
    return Image.fromarray(tam)


class Katman:
    """Iki kat buyuk cizilip kucultulen katman: cizgi kenarlari puruzsuz."""
    K = 2

    def __init__(self, kutu):
        self.kutu = kutu
        self.en, self.boy = kutu[2] - kutu[0], kutu[3] - kutu[1]
        self.resim = Image.new("RGBA", (self.en * self.K, self.boy * self.K),
                               renkler()["zemin"] + (0,))
        self.d = ImageDraw.Draw(self.resim)

    def daire(self, x, y, yc, dolgu=None, cizgi=None, kalinlik=3):
        k = self.K
        self.d.ellipse([(x - yc) * k, (y - yc) * k, (x + yc) * k,
                        (y + yc) * k], fill=dolgu, outline=cizgi,
                       width=kalinlik * k)

    def cizgi(self, a, b, renk, kalinlik):
        k = self.K
        self.d.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=renk,
                    width=max(1, round(kalinlik * k)))

    def yapistir(self, tuval: Tuval, maske: Optional[Image.Image] = None):
        kucuk = self.resim.reduce(self.K)
        if maske is not None:
            a = np.asarray(kucuk.getchannel("A"), np.float32) \
                * np.asarray(maske, np.float32) / 255
            kucuk.putalpha(Image.fromarray(a.astype(np.uint8)))
        tuval.resim.paste(kucuk, self.kutu[:2], kucuk)


@lru_cache(None)
def kenar_maskesi(en: int, boy: int, pay: int = 60) -> Image.Image:
    """Cizimin kutu kenarinda bicakla kesilmis gibi durmasini onler."""
    def yon(n):
        i = np.arange(n, dtype=np.float32)
        return np.clip(np.minimum(i, n - 1 - i) / pay, 0, 1)
    return Image.fromarray((np.outer(yon(boy), yon(en)) * 255)
                           .astype(np.uint8))


# ---------------------------------------------------------------------------
# Gorseller. Imza: (tuval, kutu, sahne, dil, t, T)
#   t: sahnenin basindan beri gecen sure, T: videonun basindan beri.
# ---------------------------------------------------------------------------
@lru_cache(None)
def ilac(ad: str) -> Dict:
    return json.loads(YAPILAR.read_text(encoding="utf-8"))["ilaclar"][ad]


@lru_cache(None)
def yapi_molekulu(ad: str):
    """Yapinin iki boyuta yerlestirilmis hali (cizilen nesnenin kendisi)."""
    from rdkit import Chem
    from rdkit.Chem import rdDepictor, rdMolTransforms
    from rdkit.Chem.Draw import rdMolDraw2D

    # CoordGen: buyuk halkali yapilarda (trabektedin, eribulin) halkalar
    # ust uste binmiyor; RDKit'in kendi yerlesiminde biniyordu.
    rdDepictor.SetPreferCoordGen(True)
    mol = rdMolDraw2D.PrepareMolForDrawing(
        Chem.MolFromSmiles(ilac(ad)["smiles"]), addChiralHs=False)
    # Uzun ekseni yatay cevir (yalnizca dondurme; yapi ve kamalar ayni).
    kon = mol.GetConformer()
    xy = kon.GetPositions()[:, :2]
    ex = np.linalg.svd(xy - xy.mean(axis=0))[2][0]
    c4 = np.eye(4)
    c4[:2, :2] = [[ex[0], ex[1]], [-ex[1], ex[0]]]
    rdMolTransforms.TransformConformer(kon, c4)
    return mol


@lru_cache(None)
def yapi_resmi(ad: str, en: int, boy: int) -> Image.Image:
    """ChEMBL'den alinan yapinin iki boyutlu cizimi (RDKit)."""
    import io

    from rdkit.Chem.Draw import rdMolDraw2D

    r = {k: tuple(c / 255 for c in v) for k, v in renkler().items()}
    c = rdMolDraw2D.MolDraw2DCairo(en * 2, boy * 2)
    o = c.drawOptions()
    o.clearBackground = False
    o.fontFile = yazi_tipi_yolu()
    o.prepareMolsBeforeDrawing = False
    o.bondLineWidth = 7
    o.minFontSize, o.maxFontSize = 36, 64
    o.fixedBondLength = 130
    o.padding = .04
    o.setAtomPalette({-1: r["yazi"], 0: r["yazi"], 6: r["yazi"],
                      7: r["bag"], 8: r["simge-1"], 16: r["dikkat-yazi"]})
    c.DrawMolecule(yapi_molekulu(ad))
    c.FinishDrawing()
    return Image.open(io.BytesIO(c.GetDrawingText())).convert("RGBA").reduce(2)


def _yapistir(tuval, resim, x, y, gorunur=1.0):
    maske = resim.getchannel("A")
    if gorunur < 1:
        maske = maske.point(lambda a: int(a * gorunur))
    tuval.resim.paste(resim, (round(x), round(y)), maske)


def g_yapi(tuval, kutu, sahne, dil, t, T):
    """Onayli ilacin yapisi, denizden yukselir gibi gelir ve hafif salinir."""
    en, boy = kutu[2] - kutu[0], kutu[3] - kutu[1]
    g = yumusat(t / .5)
    _yapistir(tuval, yapi_resmi(sahne["secenek"]["ilac"], en, boy), kutu[0],
              kutu[1] + (1 - g) * 70 + 7 * math.sin(T * 2.1), .15 + .85 * g)


def g_deniz_molekul(tuval, kutu, sahne, dil, t, T):
    """Yapi suyun ustunde yuzer; altta kabarciklar."""
    en, boy = 620, 330
    _yapistir(tuval, yapi_resmi(sahne["secenek"]["ilac"], en, boy),
              (EN - en) / 2 + 10 * math.sin(T * 1.1),
              kutu[1] - 5 + 14 * math.sin(T * 1.9))
    if sahne.get("kapanis"):
        return                  # altta cagri yazisi var, kabarcik binmesin
    k = Katman((X0, kutu[1] + 330, X1, kutu[1] + 530))
    rng = np.random.default_rng(7)
    r = renkler()
    for x, faz, hiz, yc in zip(rng.uniform(0, k.en, 16), rng.uniform(0, 1, 16),
                               rng.uniform(.10, .22, 16),
                               rng.uniform(4, 10, 16)):
        f = (faz + hiz * T) % 1
        k.daire(x + 8 * math.sin(T * 2 + faz * 9), k.boy * (1 - f), yc,
                cizgi=r["simge-4"] + (int(150 * math.sin(math.pi * f)),),
                kalinlik=2)
    k.yapistir(tuval)


def g_nokta_denizi(tuval, kutu, sahne, dil, t, T):
    """Veri tabanindaki HER molekul bir nokta; sayacla birlikte dolar."""
    n = sayi_oku(sahne["sayi"]["molekul"])
    yanan = sayac(0, n, t / 1.1)
    adim, r = 4, renkler()
    sutun = EN // adim
    satir = math.ceil(n / sutun)
    no = np.arange(satir * sutun).reshape(satir, sutun)
    sy, sx = np.mgrid[0:satir, 0:sutun]
    dalga = .5 + .5 * np.sin(sx / 21 + 1.3 * np.sin(sy / 13 + T * .5)
                             + sy / 9 - T * .9)
    renk = (np.array(r["simge-5"]) * (1 - dalga[..., None])
            + np.array(r["mur"]) * dalga[..., None])
    ust = kutu[3] - satir * adim
    alan = np.asarray(tuval.resim).copy()
    nokta = np.where((no < yanan)[..., None], renk,
                     alan[ust:ust + satir * adim:adim, ::adim])
    for dy in range(adim - 1):
        for dx in range(adim - 1):
            alan[ust + dy:ust + satir * adim:adim, dx::adim] = nokta
    tuval.resim.paste(Image.fromarray(alan))


def _izgara(katman, adet, sutun, adim, yc, ciz):
    sol = (katman.en - sutun * adim) / 2 + adim / 2
    for i in range(adet):
        ciz(i, sol + (i % sutun) * adim, adim / 2 + (i // sutun) * adim, yc)


def g_nokta_izgara(tuval, kutu, sahne, dil, t, T):
    """Her nokta bir hedef; sayacla birlikte yanar."""
    n = sayi_oku(sahne["sayi"]["hedef"])
    yanan, r = sayac(0, n, t / 1.1), renkler()
    k = Katman(kutu)
    _izgara(k, n, 41, k.en / 41, 7, lambda i, x, y, yc: k.daire(
        x, y, yc, dolgu=(r["mur"] if i < yanan else r["kenar"]) + (255,)))
    k.yapistir(tuval)


def g_yuz_nokta(tuval, kutu, sahne, dil, t, T):
    """100 nokta: gecemeyen pay dolu, kalani acik renk."""
    n = sayi_oku(sahne["sayi"]["yuzde"])
    yanan, r = sayac(0, n, t / 1.0), renkler()
    k = Katman(kutu)
    _izgara(k, 100, 10, 51, 19, lambda i, x, y, yc: k.daire(
        x, y, yc, dolgu=(r["simge-1"] if i < yanan else r["mur"]) + (255,)))
    k.yapistir(tuval)


# --- protein (gercek koordinat) -------------------------------------------
PDB = "egfr/docking/1M17.pdb"
LIGAND = "egfr/docking/ligand_AQ4_crystal.sdf"


@lru_cache(None)
def protein() -> Dict:
    """1M17 A zincirinin ve kristaldeki ligandin koordinatlari."""
    atomlar = [(s[12:16].strip(), int(s[22:26]), s[76:78].strip(),
                [float(s[i:i + 8]) for i in (30, 38, 46)])
               for s in _oku(PDB).splitlines()
               if s.startswith("ATOM") and s[21] == "A" and s[16] in " A"]
    xyz = np.array([a[3] for a in atomlar])
    satir = _oku(LIGAND).splitlines()
    na, nb = int(satir[3][:3]), int(satir[3][3:6])
    lig = np.array([[float(p) for p in s.split()[:3]]
                    for s in satir[4:4 + na]])
    lig_el = [s.split()[3] for s in satir[4:4 + na]]
    lig_bag = [(int(s[:3]) - 1, int(s[3:6]) - 1)
               for s in satir[4 + na:4 + na + nb]]
    omurga = np.array([i for i, a in enumerate(atomlar)
                       if a[0] in ("N", "CA", "C")])
    ara = np.linalg.norm(np.diff(xyz[omurga], axis=0), axis=1)
    omurga_bag = [(omurga[i], omurga[i + 1]) for i in np.where(ara < 1.9)[0]]
    # Cep: ligandin 6 angstrom cevresindeki kalintilarin butun atomlari.
    uzak = np.linalg.norm(xyz[:, None] - lig[None], axis=2).min(axis=1)
    kalinti = {atomlar[i][1] for i in np.where(uzak < 6)[0]}
    cep = np.array([i for i, a in enumerate(atomlar) if a[1] in kalinti])
    mes = np.linalg.norm(xyz[cep][:, None] - xyz[cep][None], axis=2)
    cep_bag = [(cep[i], cep[j]) for i, j in zip(*np.where(mes < 1.95))
               if i < j]
    # Bakis yonu: ligandin uzun ekseni yatay, cep bize donuk.
    m_lig, m_pro = lig.mean(axis=0), xyz.mean(axis=0)
    ex = np.linalg.svd(lig - m_lig)[2][0]
    ez = (m_lig - m_pro) - ex * ((m_lig - m_pro) @ ex)
    ez /= np.linalg.norm(ez)
    eksen = np.array([ex, np.cross(ez, ex), ez])
    return {"xyz": xyz @ eksen.T, "lig": lig @ eksen.T, "lig_el": lig_el,
            "lig_bag": lig_bag, "omurga_bag": np.array(omurga_bag),
            "cep_bag": np.array(cep_bag), "m_lig": eksen @ m_lig,
            "m_pro": eksen @ m_pro}


def g_protein(tuval, kutu, sahne, dil, t, T):
    """EGFR'nin gercek atomlari yavasca doner; `yakinlik` 1'de cep."""
    p, r = protein(), renkler()
    a, b = sahne["secenek"]["yakinlik"]
    z = a + (b - a) * yumusat(t / 1.6)
    k = Katman(kutu)
    aci = math.radians(38 * math.sin(2 * math.pi * T / 11))
    don = np.array([[math.cos(aci), 0, math.sin(aci)], [0, 1, 0],
                    [-math.sin(aci), 0, math.cos(aci)]])
    merkez = p["m_pro"] * (1 - z) + p["m_lig"] * z
    boyu = np.ptp(p["xyz"][:, 1])
    olcek = math.exp(math.log(k.boy / boyu * .98) * (1 - z)
                     + math.log(k.en / 27) * z)

    def izdus(v):
        q = (v - merkez) @ don.T
        return np.column_stack([k.en / 2 + q[:, 0] * olcek,
                                k.boy / 2 - q[:, 1] * olcek, q[:, 2]])

    pro, lig = izdus(p["xyz"]), izdus(p["lig"])
    dip, yakin = np.percentile(pro[:, 2], (2, 98))

    def bag_ciz(baglar, kalin, guc):
        derin = pro[baglar[:, 0], 2]
        for n in np.argsort(derin):
            i, j = baglar[n]
            f = min(1., max(0., (derin[n] - dip) / (yakin - dip)))
            k.cizgi(pro[i], pro[j],
                    karistir(r["kenar"], r["soluk"], f)
                    + (int(255 * guc * (.35 + .65 * f)),),
                    kalin * (.6 + .6 * f))

    bag_ciz(p["omurga_bag"], 6 + z, 1 - .55 * z)
    if z > .2:
        bag_ciz(p["cep_bag"], 5, .75 * yumusat((z - .2) / .6))
    kal = 5 + 9 * z
    for i, j in p["lig_bag"]:
        k.cizgi(lig[i], lig[j], r["simge-1"] + (255,), kal)
    el = {"N": r["bag"], "O": r["simge-2"]}
    for (x, y, _), e in zip(lig, p["lig_el"]):
        k.daire(x, y, kal * (.5 if e == "C" else .85),
                dolgu=el.get(e, r["simge-1"]) + (255,))
    k.yapistir(tuval, kenar_maskesi(k.en, k.boy))


# --- damar (sematik; videoda boyle yaziyor) -------------------------------
def g_damar(tuval, kutu, sahne, dil, t, T):
    """Ustte kan, ortada sikica bagli hucreler, altta beyin.

    60 noktadan yalnizca BIRI karsiya geciyor: yazidaki "yuzde 98'inden
    fazlasi gecemiyor" ile celismesin.
    """
    r, k = renkler(), Katman(kutu)
    d1, d2 = k.boy * .50, k.boy * .66        # duvarin ust ve alt kenari
    K = k.K
    k.d.rounded_rectangle([0, 0, k.en * K, d1 * K], 26 * K,
                          fill=r["uyari-zemin"] + (255,))
    k.d.rounded_rectangle([0, d2 * K, k.en * K, k.boy * K], 26 * K,
                          fill=r["bilgi-zemin"] + (255,))
    hucre = k.en / 6
    for i in range(6):
        x = i * hucre
        k.d.rounded_rectangle([(x + 2) * K, d1 * K, (x + hucre - 2) * K,
                               d2 * K], 16 * K, fill=r["simge-5"] + (255,))
        k.d.ellipse([(x + hucre / 2 - 24) * K, ((d1 + d2) / 2 - 11) * K,
                     (x + hucre / 2 + 24) * K, ((d1 + d2) / 2 + 11) * K],
                    fill=r["kart"] + (255,))
        if i:
            for y in np.linspace(d1 + 12, d2 - 12, 4):
                k.cizgi((x - 9, y), (x + 9, y), r["mur"] + (255,), 5)
    n, yc = 60, 8
    rng = np.random.default_rng(3)
    x = np.mod(rng.uniform(0, k.en, n) + rng.uniform(40, 130, n) * T, k.en)
    y = yc + sek(rng.uniform(0, 2 * d1, n) + rng.uniform(50, 120, n) * T,
                 d1 - 2 * yc)
    for i in range(1, n):
        kenar = min(1., x[i] / 30, (k.en - x[i]) / 30)
        k.daire(x[i], y[i], yc, dolgu=karistir(
            r["uyari-zemin"], r["simge-1"], max(0., kenar)) + (255,))
    f = yumusat((t - .3) / 2.0)
    k.daire(3.2 * hucre, d1 - 20 + f * (d2 - d1 + 20 + (k.boy - d2) * .55), yc,
            dolgu=r["mur"] + (255,))
    k.yapistir(tuval)
    et = sahne["metin"].get("etiket")
    if et:
        for ad, y, zemin in (("kan", 14, "uyari-zemin"),
                             ("beyin", k.boy - 52, "bilgi-zemin")):
            yer = (kutu[0] + 22, kutu[1] + int(y))
            b = tuval.d.textbbox(yer, et[ad], font=yazi_tipi(32, True))
            # Noktalar yazinin arkasindan gecmesin: arkasina kendi zemini.
            tuval.d.rounded_rectangle([b[0] - 12, b[1] - 8, b[2] + 12,
                                       b[3] + 8], 10, fill=r[zemin])
            tuval.yaz(*yer, et[ad], 32, r["yazi"], True)


# --- kapi (kosumun kendi tablosu) -----------------------------------------
KAPI_TABLO = "egfr/results/cmnpd_admet_full.csv"
KAPI_ANLARI = ((1.2, .7), (3.4, .6), (4.9, .3))    # (baslangic, sure) sn


@lru_cache(None)
def kapi_durumlari(ozet: str) -> Tuple[int, ...]:
    """Kutuphanedeki her molekul: 0 iki parcayi da gecti, 1 kurali gecmedi,
    2 modeli gecmedi. Toplamlar kosumun ozetiyle TUTMAZSA uretim durur."""
    d = json.loads(_oku(ozet))
    esik = d["prob_threshold"]
    durum = []
    for s in csv.DictReader(_oku(KAPI_TABLO).lstrip("\ufeff").splitlines()):
        if s["is_control"] not in ("0", "False"):
            continue            # kontrol ilaci kutuphanenin parcasi degil
        durum.append(1 if s["bbb_rule_ok"] != "True"
                     else 2 if float(s["bbb_prob"]) < esik else 0)
    beklenen = [a["n"] for a in d["funnel"]]
    olculen = [len(durum), len(durum) - durum.count(1), durum.count(0)]
    if olculen != beklenen:
        raise VideoHatasi(f"kapi tablosu {olculen}, kosum ozeti {beklenen}: "
                          "ayni kosumdan degiller")
    return tuple(durum)


def kapi_sayaci(sahne, t: float) -> Tuple[int, int, int]:
    """(ekrandaki sayi, o an kacinci asama, etiketlenen molekul sayisi)."""
    n = [sayi_oku(sahne["sayi"][a]) for a in ("kutuphane", "kural", "model")]
    (b1, s1), (b2, s2), _ = KAPI_ANLARI
    if t < b1:
        return n[0], 0, 0
    if t < b2:
        v = sayac(n[0], n[1], (t - b1) / s1)
        return v, 1, n[0] - v
    v = sayac(n[1], n[2], (t - b2) / s2)
    return v, 2, n[0] - v


def g_kapi(tuval, kutu, sahne, dil, t, T):
    """Her nokta ornek kutuphanedeki bir molekul. Gecmeyen nokta YOK
    OLMUYOR, ici bosaliyor: kapi elemiyor, etiketliyor."""
    durum = kapi_durumlari(sahne["sayi"]["model"]["dosya"])
    _, _, etiketli = kapi_sayaci(sahne, t)
    sira = [i for d in (1, 2) for i, x in enumerate(durum) if x == d]
    bos, r = set(sira[:etiketli]), renkler()
    k = Katman((kutu[0], kutu[1], kutu[2], kutu[1] + 440))

    def ciz(i, x, y, yc):
        if i in bos:
            k.daire(x, y, yc, cizgi=r["simge-1"] + (255,), kalinlik=3)
        else:
            k.daire(x, y, yc, dolgu=r["mur"] + (255,))
    _izgara(k, len(durum), 20, 44, 15, ciz)
    k.yapistir(tuval)


GORSELLER = {"yapi": g_yapi, "deniz_molekul": g_deniz_molekul,
             "nokta_denizi": g_nokta_denizi, "nokta_izgara": g_nokta_izgara,
             "yuz_nokta": g_yuz_nokta, "protein": g_protein,
             "damar": g_damar, "kapi": g_kapi}


# ---------------------------------------------------------------------------
# Kare
# ---------------------------------------------------------------------------
def sahne_bul(v: Video, T: float) -> Tuple[int, float]:
    bas = 0.0
    for i, s in enumerate(v.sahneler):
        if T < bas + s["sure_sn"] - 1e-9 or i == len(v.sahneler) - 1:
            return i, T - bas
        bas += s["sure_sn"]
    raise AssertionError


def deniz_seviyesi(sahne: Dict) -> float:
    if sahne["gorsel"] != "deniz_molekul":
        return DENIZ
    return (GRAFIK_KAPANIS if sahne.get("kapanis") else GRAFIK)[1] + 250


def _buyuk_sayi(tv, y, sonuc, anlik, ek, g, r) -> int:
    """Buyuk sayac + yanina (sigmazsa altina) kucuk ek."""
    boy = 190
    en = yazi_tipi(boy, True).getlength(sonuc)
    yanyana = not ek or X0 + en + 14 + yazi_tipi(52, True).getlength(ek) <= X1
    if not yanyana:
        boy = 156               # ek alt satira iniyor, cizime yer kalsin
    tv.yaz(X0 - 4, y, anlik, boy, r["mur"], True, g)
    alt = y + round(boy * 1.12)
    if not ek:
        return alt
    if yanyana:
        # Iki yazinin tabani ayni cizgide.
        taban = (yazi_tipi(boy, True).getmetrics()[0]
                 - yazi_tipi(52, True).getmetrics()[0])
        tv.yaz(X0 + en + 6, y + taban, ek, 52, r["yazi"], True, g)
        return alt
    return tv.paragraf(X0, alt, ek, 52, r["yazi"], True, g, en_cok_satir=1)


def sahne_yazilari(tv: Tuval, v: Video, s: Dict, t: float, ilk: bool):
    r, m = renkler(), s["metin"]
    # Ilk kare BOS OLMASIN: kapak resmi olarak o kare gorunuyor.
    g = 1.0 if ilk else yumusat(t / .25)
    kay = 0 if ilk else round((1 - g) * 24)
    y = 345 + kay
    if s.get("kapanis"):
        tv.yaz(X0, 290, v.seri, 40, r["mur"], True)
        y = 370 + kay
    if "soru" in m:
        tv.paragraf(X0, y - 10, m["soru"], 98, r["yazi"], True, g)
    if "ust" in m:
        y = tv.paragraf(X0, y, m["ust"], 56, r["yazi"], True, g, 1) - 14
    if "buyuk" in m:
        (ad, tanim), = s["sayi"].items()
        n = sayi_oku(tanim)
        kalip = s[f"metin_{v.dil}"]["buyuk"]
        # `sayac: false` yuzde cumlesi icin. Ara deger ("%51'inden
        # fazlasi gecemiyor") ekranda bir an bile YANLIS bir iddia olurdu.
        doner = (s.get("secenek") or {}).get("sayac", True)
        anlik = kalip.format(**{ad: bicimle(
            sayac(0, n, t / 1.1) if doner else n, "tamsayi", v.dil)})
        y = _buyuk_sayi(tv, y, m["buyuk"], anlik, m.get("ek"), g, r)
    if "ana" in m:
        y = tv.paragraf(X0, y, m["ana"], 76, r["yazi"], True, g) + 14
    for a in m.get("alt", []):
        y = tv.paragraf(X0, y, a, 48, r["yazi"], False, g, 1) + 4
    if "asama" in m:
        anlik, no, _ = kapi_sayaci(s, t)
        sayi, etiket = m["asama"][no]
        # Etiket ancak sayac DURUNCA geliyor: "178 kurali gecti" gibi
        # yanlis bir ara cumle hic gorunmesin.
        bas = 0 if no == 0 else sum(KAPI_ANLARI[no - 1])
        _buyuk_sayi(tv, y - 30, sayi, bicimle(anlik, "tamsayi", v.dil), None,
                    g, r)
        if no == 0 or t >= bas:
            tv.paragraf(X0, y + 190, etiket, 60, r["yazi"], True,
                        g if no == 0 else yumusat((t - bas) / .2), 1)
        b, sure = KAPI_ANLARI[2]
        if t > b:
            tv.paragraf(X0, 1172, m["sonuc"], 46, r["simge-1"], True,
                        yumusat((t - b) / sure), 1)
    if "not" in m:
        tv.paragraf(X0, 1246, m["not"], 30, r["soluk"], False, g, 2)
    if "cagri" in m:
        tv.paragraf(X0, 1052, m["cagri"], 60, r["mur"], True, g, 1)
        tip = yazi_tipi(58, True)
        en = tip.getlength(SITE)
        tv.d.rounded_rectangle([X0, 1156, X0 + en + 72, 1156 + 104], 52,
                               fill=r["secili-zemin"])
        tv.yaz(X0 + 36, 1172, SITE, 58, r["secili-yazi"], True)


def cerceve(tv: Tuval, v: Video, kapanis: bool):
    """Her karede duran yazilar: seri, adres, kaynak, uyari."""
    r = renkler()
    if not kapanis:
        tv.yaz(X0, 262, v.seri, 36, r["mur"], True)
        tv.yaz(X1, 262, SITE, 36, r["yazi"], hiza="sag")
    tv.paragraf(X0, 1346, v.kaynak, 28, r["soluk"], en_cok_satir=1)
    tv.paragraf(X0, 1382, v.ek_not, 28, r["soluk"], en_cok_satir=1)
    tv.paragraf(X0, 1422, SABIT[v.dil]["uyari"], 34, r["dikkat-yazi"], True,
                en_cok_satir=1)


def kare_ciz(v: Video, T: float, olc: bool = False) -> Tuval:
    i, t = sahne_bul(v, T)
    s = v.sahneler[i]
    kapanis = bool(s.get("kapanis"))
    seviye = deniz_seviyesi(s)
    if i:
        once = deniz_seviyesi(v.sahneler[i - 1])
        seviye = once + (seviye - once) * yumusat(t / .5)
    tv = Tuval(zemin_ciz(T, seviye), olc)
    GORSELLER[s["gorsel"]](tv, GRAFIK_KAPANIS if kapanis else GRAFIK, s,
                           v.dil, t, T)
    sahne_yazilari(tv, v, s, t, ilk=i == 0)
    cerceve(tv, v, kapanis)
    return tv


# ---------------------------------------------------------------------------
# Kodlama
# ---------------------------------------------------------------------------
def ffmpeg_yolu() -> Optional[str]:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


def kodla(v: Video, cikti: Path, kare_siniri: Optional[int] = None) -> Path:
    """Kareleri ffmpeg'e akit. Yarim kalan dosya ASLA cikti adini almaz."""
    exe = ffmpeg_yolu()
    if not exe:
        raise VideoHatasi("ffmpeg yok. Kurmak icin: "
                          "py -3 -m pip install imageio-ffmpeg")
    cikti.parent.mkdir(parents=True, exist_ok=True)
    yarim = cikti.with_name(cikti.stem + ".yarim.mp4")
    komut = [exe, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt",
             "rgb24", "-s", f"{EN}x{BOY}", "-r", str(FPS), "-i", "-", "-an",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v",
             "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt",
             "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
             "-color_trc", "bt709", "-movflags", "+faststart", str(yarim)]
    p = subprocess.Popen(komut, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for n in range(min(v.kare_sayisi, kare_siniri or v.kare_sayisi)):
            p.stdin.write(kare_ciz(v, n / FPS).resim.tobytes())
        p.stdin.close()
        hata = p.stderr.read().decode("utf-8", "replace")
        if p.wait() != 0:
            raise VideoHatasi(f"ffmpeg hatasi: {hata[-800:]}")
        os.replace(yarim, cikti)
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()
        yarim.unlink(missing_ok=True)
    return cikti


def uret(ad: str, dil: str) -> str:
    v = video_yukle(ad, dil)
    kodla(v, v.dosya)
    # Yazinin onay durumu degistiyse eski adli kopya ortada kalmasin.
    diger = v.dosya.with_name(f"{ad}.mp4" if v.yazi.taslak
                              else f"{ad}_ONAYSIZ.mp4")
    diger.unlink(missing_ok=True)
    return (f"{v.dosya.relative_to(KOK)}  {v.sure:.1f} sn, "
            f"{v.dosya.stat().st_size / 1e6:.1f} MB")


def main() -> int:
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    a.add_argument("--yazi", help="yazinin dosya adi (uzantisiz)")
    a.add_argument("--dil", choices=DILLER)
    a.add_argument("--hepsi", action="store_true",
                   help="butun sahne dosyalari, iki dil")
    a.add_argument("--kare", nargs=2, metavar=("SANIYE", "PNG"),
                   help="video yerine tek bir kareyi resim olarak yaz")
    s = a.parse_args()
    if bool(s.yazi) == s.hepsi:
        a.error("ya --yazi ya --hepsi ver")
    adlar = sorted(p.stem for p in SAHNELER.glob("*.json")) if s.hepsi \
        else [s.yazi]
    diller = [s.dil] if s.dil else list(DILLER)
    try:
        if s.kare:
            v = video_yukle(adlar[0], diller[0])
            kare_ciz(v, float(s.kare[0])).resim.save(s.kare[1])
            return 0
        isler = [(ad, dil) for ad in adlar for dil in diller]
        # Bir cekirdek bilgisayarin kendisine kalsin.
        isci = max(1, min(len(isler), (os.cpu_count() or 2) - 1))
        with ProcessPoolExecutor(isci) as havuz:
            for satir in havuz.map(uret, *zip(*isler)):
                print(satir, flush=True)
    except (VideoHatasi, ogren.YaziHatasi) as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
