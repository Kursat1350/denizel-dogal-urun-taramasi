# -*- coding: utf-8 -*-
"""Piksel (8-bit) tarzinda kisa, sessiz, ekran yazili video uretir.

  py -3 src/video_piksel.py --bak 1.0 2.5 40 --cikti bak.png   # kare tabakasi
  py -3 src/video_piksel.py                                    # videoyu uretir (yaklasik 6 dk)
  py -3 src/video_piksel.py --sahne truva                      # yalnizca degisen sahneyi yeniler

Sahneler videolar/piksel/ icindedir. Cikti: videolar/cikti/piksel-<ad>.mp4
(1080x1920, 30 kare/sn, H.264, SES IZI YOK). Ses, muzik ya da disaridan
alinmis gorsel kullanilmaz; her piksel kodla cizilir.
"""
import argparse
import importlib
import json
import os
import subprocess
import sys
from multiprocessing import Pool

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIKSEL = os.path.join(KOK, "videolar", "piksel")
CIKTI = os.path.join(KOK, "videolar", "cikti")
for _p in (PIKSEL, os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

import harf  # noqa: E402
import motor  # noqa: E402

EN, BOY = motor.EN * motor.KAT, motor.BOY * motor.KAT


class Video:
    def __init__(self, ad="kan-beyin-bariyeri"):
        self.ad = ad
        with open(os.path.join(PIKSEL, ad + ".json"), encoding="utf-8") as f:
            self.v = json.load(f)
        self.hiz = self.v["kare_hizi"]
        self.sahneler = self.v["sahneler"]
        self.bas = np.concatenate([[0], np.cumsum([s["sure"] for s in self.sahneler])])
        self.sure = float(self.bas[-1])
        self.kare = int(round(self.sure * self.hiz))
        self.mod = importlib.import_module({"kan-beyin-bariyeri": "kan_beyin", "denizden-gelen-ilaclar": "deniz", "hedef-protein-nedir": "hedef"}[ad])

    def yer(self, t):
        """t anindaki sahnenin sirasi ve sahne ici an."""
        i = min(int(np.searchsorted(self.bas, t + 1e-9, "right")) - 1, len(self.sahneler) - 1)
        return i, t - self.bas[i]

    def ciz(self, i, t):
        s = self.sahneler[i]
        T = motor.Tuval()
        self.mod.SAHNE[s["ad"]](T, t, s["sure"])
        T.kirp = None
        return T

    def cizim(self, t):
        i, ti = self.yer(t)
        T = self.ciz(i, ti)
        g = self.sahneler[i].get("gecis", 0)
        if i and ti < g:                                 # onceki sahneden damali eriyis
            once = self.ciz(i - 1, self.sahneler[i - 1]["sure"] + ti)
            T.px = motor.gec(once.px, T.px, motor.yum(ti, 0, g))
        self.yazilar(T, i, ti)
        return T.px

    def yazilar(self, T, i, t):
        for y in self.sahneler[i].get("yazilar", ()):
            if not y["bas"] <= t < y["son"]:
                continue
            tip, renk = y.get("tip", "K"), y.get("renk", [255, 253, 240])
            yy, n = y.get("y", 66), 0
            for satir in y["satir"]:
                kat = y.get("kat", 1)
                if isinstance(satir, dict):
                    kat, satir = satir["kat"], satir["m"]
                say = int((t - y["bas"]) * 55) - n if y["bas"] > 0 else None
                duz = duz_yazi(satir)
                if say is None or say > 0:
                    T.yazi(satir, motor.EN // 2, yy, renk, tip=tip, say=say if say is not None and say < len(duz) else None,
                           vurgu=self.mod.VURGU, kat=kat, kal=3 if kat > 1 else 1 if tip == "I" else 2)
                n += len(duz)
                yy += {("K", 1): 18, ("K", 2): 31, ("I", 1): 11}[tip, kat]


def duz_yazi(s):
    import re
    return re.sub(r"\{\w+:([^}]*)\}", r"\1", s)


def tabaka(kareler, sutun=6, kat=2):
    """Kareleri yan yana dizer (bakmak icin)."""
    while len(kareler) % sutun:
        kareler = kareler + [np.zeros_like(kareler[0])]
    s = [np.concatenate(kareler[i:i + sutun], 1) for i in range(0, len(kareler), sutun)]
    return np.concatenate(s).repeat(kat, 0).repeat(kat, 1)


_V = None


def _hazirla(ad):
    global _V
    _V = Video(ad)


def _kare(n):
    return _V.cizim(n / _V.hiz)


def _ffmpeg(*arg, **kw):
    from video_uret import ffmpeg_yolu
    return subprocess.Popen([ffmpeg_yolu(), "-y", "-loglevel", "error", *arg], **kw)


def kodla(ad, hedef, surec=3, yalniz=None):
    """Her sahneyi ayri parca olarak kodlar, sonra parcalari birlestirir.

    yalniz: yalnizca bu sahneleri (ve onlardan eriyerek acilan bir sonrakini)
    yeniden cizer. Yarim kalan dosya asil adi almaz."""
    V = Video(ad)
    adlar = [s["ad"] for s in V.sahneler]
    klasor = os.path.join(os.path.dirname(hedef), "parca-" + ad)
    os.makedirs(klasor, exist_ok=True)
    yol = [os.path.join(klasor, f"{i:02d}-{a}.mp4") for i, a in enumerate(adlar)]
    sinir = [int(round(b * V.hiz)) for b in V.bas]
    bilinmeyen = set(yalniz or ()) - set(adlar)
    if bilinmeyen:
        raise SystemExit(f"boyle sahne yok: {sorted(bilinmeyen)}")
    is_ = [i for i, a in enumerate(adlar) if not yalniz or a in yalniz or not os.path.exists(yol[i])
           or (i and adlar[i - 1] in yalniz and V.sahneler[i].get("gecis"))]
    with Pool(surec, _hazirla, (ad,)) as havuz:
        for i in is_:
            yarim = yol[i] + ".yarim.mp4"
            p = _ffmpeg("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{motor.EN}x{motor.BOY}", "-r", str(V.hiz), "-i", "-", "-an", "-vf",
                        f"scale={EN}:{BOY}:flags=neighbor,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "17", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-video_track_timescale", "15360", yarim, stdin=subprocess.PIPE)
            for px in havuz.imap(_kare, range(sinir[i], sinir[i + 1]), chunksize=6):
                p.stdin.write(px.tobytes())
            p.stdin.close()
            if p.wait():
                raise RuntimeError("ffmpeg hata verdi")
            os.replace(yarim, yol[i])
            print(adlar[i], flush=True)
    liste = os.path.join(klasor, "liste.txt")
    with open(liste, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(f"file '{os.path.basename(y)}'\n" for y in yol)
    yarim = hedef + ".yarim.mp4"
    if _ffmpeg("-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", "-an", "-movflags", "+faststart", yarim).wait():
        raise RuntimeError("parcalar birlesmedi")
    os.replace(yarim, hedef)
    return hedef


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("ad", nargs="?", default="kan-beyin-bariyeri")
    a.add_argument("--bak", nargs="+", help="su anlarin (sn) karelerini tek resimde topla; sahne:an da yazilabilir")
    a.add_argument("--sahne", nargs="+", help="yalnizca bu sahneleri yeniden ciz, kalan parcalari oldugu gibi kullan")
    a.add_argument("--sutun", type=int, default=6)
    a.add_argument("--kat", type=int, default=2)
    a.add_argument("--surec", type=int, default=3)
    a.add_argument("--cikti")
    o = a.parse_args()
    if o.bak:
        from PIL import Image
        V = Video(o.ad)
        ad = [s["ad"] for s in V.sahneler]
        an = [V.bas[ad.index(b.split(":")[0])] + float(b.split(":")[1]) if ":" in b else float(b) for b in o.bak]
        Image.fromarray(tabaka([V.cizim(t) for t in an], min(o.sutun, len(an)), o.kat)).save(o.cikti or "bak.png")
        return
    print(kodla(o.ad, o.cikti or os.path.join(CIKTI, f"piksel-{o.ad}.mp4"), o.surec, o.sahne))


if __name__ == "__main__":
    main()
