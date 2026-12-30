# -*- coding: utf-8 -*-
"""Piksel cizim motoru: 270x480'lik tuval; her piksel videoda 4x4 kare olur.

Sekiller cokgen ya da elips olarak verilir, YUMUSATMASIZ boyanir. Isik hep sol
ustten gelir: sekil kendi maskesinin kaydirilmisiyla kesistirilince kenar isigi
ve golgesi ortaya cikar, aradaki gecis damali noktayla (dithering) yumusar.
Kamera yaklasinca piksel boyu DEGISMEZ, sekil daha ayrintili cizilir.
"""
import math
import re

import numpy as np
from PIL import Image, ImageDraw

import harf

EN, BOY, KAT = 270, 480, 4
PAY = 14                       # tuvalin disinda da hesaplanan serit

_B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
_B8 = np.block([[4 * _B4, 4 * _B4 + 2], [4 * _B4 + 3, 4 * _B4 + 1]])
BAYER = (np.tile(_B4, (BOY // 4 + 10, EN // 4 + 10)) + .5) / 16
BAYER8 = (np.tile(_B8, (BOY // 8 + 5, EN // 8 + 5)) + .5) / 64
DAMA = np.indices((BOY + 2 * PAY + 4, EN + 2 * PAY + 4)).sum(0) % 2 == 0
XX, YY = np.meshgrid(np.arange(EN), np.arange(BOY))


def renkler(*h):
    return np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in h], np.uint8)


def renk(h):
    return renkler(h)[0]


# ---------------------------------------------------------------- hareket
def sinir(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def yum(t, a=0.0, b=1.0):
    """a'dan b'ye 0->1; basi ve sonu yumusak."""
    x = sinir((t - a) / (b - a)) if b != a else float(t >= a)
    return x * x * (3 - 2 * x)


def hizli(t, a=0.0, b=1.0):
    """Hizli baslar, yavaslayarak durur."""
    x = sinir((t - a) / (b - a))
    return 1 - (1 - x) ** 3


def yavas(t, a=0.0, b=1.0):
    """Yavas baslar, hizlanir."""
    return sinir((t - a) / (b - a)) ** 2.4


def yay(t, a=0.0, b=1.0):
    """0->1; hedefi hafif asip geri oturur."""
    x = sinir((t - a) / (b - a))
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def karis(a, b, x):
    return a + (b - a) * x


def ara(t, liste):
    """[(an, deger), ...] arasinda yumusak gecis; deger sayi ya da demet."""
    if t <= liste[0][0]:
        return np.asarray(liste[0][1], float)
    for (a, x), (b, y) in zip(liste, liste[1:]):
        if t <= b:
            return np.asarray(x, float) + (np.asarray(y, float) - np.asarray(x, float)) * yum(t, a, b)
    return np.asarray(liste[-1][1], float)


def gurultu(i, t, hiz=1.0):
    """Tekrari belli olmayan, puruzsuz -1..1 salinim."""
    a = i * 12.9898
    return (math.sin(t * 1.7 * hiz + a) + .6 * math.sin(t * 2.9 * hiz + a * 1.7) + .4 * math.sin(t * 4.3 * hiz + a * .6)) / 2


# ---------------------------------------------------------------- maske
class Maske:
    """Ekranin (x, y) kosesinden baslayan bool dizi."""
    __slots__ = ("x", "y", "a")

    def __init__(self, x, y, a):
        self.x, self.y, self.a = x, y, a

    def kay(self, dx, dy):
        return kay(self.a, dx, dy)

    def ile(self, a):
        return Maske(self.x, self.y, a)


def kay(a, dx, dy):
    """Diziyi kaydirir; disaridan gelen yere kenardaki deger yayilir."""
    h, w = a.shape
    if dy:
        a = a[np.clip(np.arange(h) - dy, 0, h - 1)]
    if dx:
        a = a[:, np.clip(np.arange(w) - dx, 0, w - 1)]
    return a


def genis(a, n=1, kose=False):
    for _ in range(n):
        b = a.copy()
        b[1:] |= a[:-1]
        b[:-1] |= a[1:]
        b[:, 1:] |= a[:, :-1]
        b[:, :-1] |= a[:, 1:]
        if kose:
            b[1:, 1:] |= a[:-1, :-1]
            b[1:, :-1] |= a[:-1, 1:]
            b[:-1, 1:] |= a[1:, :-1]
            b[:-1, :-1] |= a[1:, 1:]
        a = b
    return a


def _kutu(x0, y0, x1, y1, pay):
    x0, y0 = max(-PAY, int(math.floor(x0)) - pay), max(-PAY, int(math.floor(y0)) - pay)
    x1, y1 = min(EN + PAY, int(math.ceil(x1)) + pay + 1), min(BOY + PAY, int(math.ceil(y1)) + pay + 1)
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def cokgen(*ps, pay=4):
    """Bir ya da daha cok cokgenin birlesimi (ekran koordinati)."""
    ps = [np.asarray(p, float) for p in ps]
    mn = np.min([p.min(0) for p in ps], 0)
    mx = np.max([p.max(0) for p in ps], 0)
    k = _kutu(*mn, *mx, pay)
    if k is None:
        return None
    im = Image.new("L", (k[2] - k[0], k[3] - k[1]), 0)
    d = ImageDraw.Draw(im)
    for p in ps:
        d.polygon([tuple(q) for q in np.rint(p - k[:2]).astype(int).tolist()], fill=1)
    return Maske(k[0], k[1], np.array(im, bool))


def elips(cx, cy, rx, ry=None, aci=0.0, pay=4):
    ry = rx if ry is None else ry
    e = max(rx, ry) if aci else None
    k = _kutu(cx - (e or rx), cy - (e or ry), cx + (e or rx), cy + (e or ry), pay)
    if k is None or rx <= 0 or ry <= 0:
        return None
    x = np.arange(k[0], k[2])[None, :] - cx
    y = np.arange(k[1], k[3])[:, None] - cy
    if aci:
        c, s = math.cos(aci), math.sin(aci)
        x, y = x * c + y * s, y * c - x * s
    return Maske(k[0], k[1], (x / rx) ** 2 + (y / ry) ** 2 <= 1)


def serit(p, r0, r1=None, pay=4):
    """Noktalardan gecen kalin cizgi; kalinligi r0'dan r1'e degisir."""
    p = np.asarray(p, float)
    n = len(p)
    r = np.asarray(r0, float) if np.ndim(r0) else np.linspace(r0, r0 if r1 is None else r1, n)
    b = r.max() + 1
    k = _kutu(*(p.min(0) - b), *(p.max(0) + b), pay)
    if k is None:
        return None
    im = Image.new("L", (k[2] - k[0], k[3] - k[1]), 0)
    d = ImageDraw.Draw(im)
    q = p - k[:2]
    for i in range(n):
        x, y, s = q[i, 0], q[i, 1], r[i]
        if s >= .8:
            d.ellipse((round(x - s), round(y - s), round(x + s), round(y + s)), fill=1)
        if i + 1 < n:
            v = q[i + 1] - q[i]
            u = math.hypot(*v)
            if u < 1e-6:
                continue
            if s < .8:
                d.line((round(x), round(y), round(q[i + 1, 0]), round(q[i + 1, 1])), fill=1)
                continue
            dik = np.array([-v[1], v[0]]) / u
            a, c = dik * s, dik * r[i + 1]
            d.polygon([tuple(np.rint(z).astype(int).tolist()) for z in (q[i] + a, q[i + 1] + c, q[i + 1] - c, q[i] - a)], fill=1)
    return Maske(k[0], k[1], np.array(im, bool))


def birlestir(*ms):
    ms = [m for m in ms if m is not None]
    if not ms:
        return None
    x0, y0 = min(m.x for m in ms), min(m.y for m in ms)
    x1, y1 = max(m.x + m.a.shape[1] for m in ms), max(m.y + m.a.shape[0] for m in ms)
    a = np.zeros((y1 - y0, x1 - x0), bool)
    for m in ms:
        a[m.y - y0:m.y - y0 + m.a.shape[0], m.x - x0:m.x - x0 + m.a.shape[1]] |= m.a
    return Maske(x0, y0, a)


def kesis(m, *ds, cikar=False):
    """m ile digerlerinin kesisimi (cikar=True: m eksi digerleri)."""
    if m is None:
        return None
    b = np.zeros_like(m.a)
    for d in ds:
        if d is None:
            continue
        x0, y0 = max(m.x, d.x), max(m.y, d.y)
        x1, y1 = min(m.x + m.a.shape[1], d.x + d.a.shape[1]), min(m.y + m.a.shape[0], d.y + d.a.shape[0])
        if x1 > x0 and y1 > y0:
            b[y0 - m.y:y1 - m.y, x0 - m.x:x1 - m.x] |= d.a[y0 - d.y:y1 - d.y, x0 - d.x:x1 - d.x]
    return m.ile(m.a & ~b if cikar else m.a & b)


def egri(p, n=8, kapali=True):
    """Noktalardan gecen yumusak egri (Catmull-Rom)."""
    p = np.asarray(p, float)
    if kapali:
        a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0)
    else:
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        a, b, c, d = q[:-3], q[1:-2], q[2:-1], q[3:]
    t = (np.arange(n) / n)[None, :, None]
    a, b, c, d = (x[:, None, :] for x in (a, b, c, d))
    r = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    r = r.reshape(-1, 2)
    return r if kapali else np.vstack([r, p[-1:]])


def don(p, aci, merkez=(0, 0)):
    c, s = math.cos(aci), math.sin(aci)
    p = np.asarray(p, float) - merkez
    return p @ np.array([[c, s], [-s, c]]) + merkez


def yolda(p, u):
    """Kirik cizginin uzunluguna gore u (0..1) noktasi ve yonu."""
    p = np.asarray(p, float)
    d = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    x = sinir(u) * s[-1]
    i = min(int(np.searchsorted(s, x, "right")) - 1, len(d) - 1)
    k = (x - s[i]) / max(d[i], 1e-9)
    return p[i] + (p[i + 1] - p[i]) * k, math.atan2(*(p[i + 1] - p[i])[::-1])


# ---------------------------------------------------------------- kamera
class Kam:
    """Dunya -> ekran. Kaydirma tam piksele oturur; duran sekil titremez."""

    def __init__(self, x=EN / 2, y=BOY / 2, z=1.0):
        self.x, self.y, self.z = x, y, z
        self.ox, self.oy = round(EN / 2 - x * z), round(BOY / 2 - y * z)

    def e(self, p):
        return np.asarray(p, float) * self.z + (self.ox, self.oy)

    def n(self, x, y):
        return int(round(x * self.z + self.ox)), int(round(y * self.z + self.oy))

    def ters(self):
        """Her pikselin dunya koordinati (doku ornekleme icin)."""
        return (XX - self.ox) / self.z, (YY - self.oy) / self.z


# ---------------------------------------------------------------- tuval
class Tuval:
    def __init__(self):
        self.px = np.zeros((BOY, EN, 3), np.uint8)
        self.kirp = None

    def bas(self, m, a, renk_):
        """a maskesini (m'nin kosesine gore) tek renk ya da RGB dizi ile boyar."""
        h, w = a.shape
        x0, y0, x1, y1 = max(m.x, 0), max(m.y, 0), min(m.x + w, EN), min(m.y + h, BOY)
        if x0 >= x1 or y0 >= y1:
            return
        b = a[y0 - m.y:y1 - m.y, x0 - m.x:x1 - m.x]
        if self.kirp is not None:
            b = b & self.kirp[y0:y1, x0:x1]
        if getattr(renk_, "ndim", 1) == 3:
            self.px[y0:y1, x0:x1][b] = renk_[y0 - m.y:y1 - m.y, x0 - m.x:x1 - m.x][b]
        else:
            self.px[y0:y1, x0:x1][b] = renk_

    def boya(self, m, r, g=3, i=2, kontur=True, kal=1, benek=2, yon=(1, 1), dis=None):
        """Sekli isikli-golgeli boyar. r: (kontur, golge, ana, isik, parlak)."""
        if m is None or not m.a.any():
            return
        a, g, i = m.a, int(round(g)), int(round(i))
        if kontur:
            self.bas(m, genis(a, kal) & ~a, r[0] if dis is None else dis)
        self.bas(m, a, r[2])
        dx, dy = yon
        dama = DAMA[(m.y + PAY) % 2:, (m.x + PAY) % 2:][:a.shape[0], :a.shape[1]]
        if g:
            if benek:
                self.bas(m, a & ~kay(a, -dx * (g + benek), -dy * (g + benek)) & dama, r[1])
            self.bas(m, a & ~kay(a, -dx * g, -dy * g), r[1])
        if i:
            self.bas(m, a & ~kay(a, dx * i, dy * i), r[3])

    def duz(self, m, renk_, kontur=None, kal=1, kose=False):
        if m is None:
            return
        if kontur is not None:
            self.bas(m, genis(m.a, kal, kose) & ~m.a, kontur)
        self.bas(m, m.a, renk_)

    def benekle(self, m, renk_, oran=.5):
        """Sekli damali noktalarla ortup yari saydam gosterir."""
        if m is None:
            return
        h, w = m.a.shape
        b = BAYER[(m.y + 4 * PAY) % 4:, (m.x + 4 * PAY) % 4:][:h, :w] < oran
        self.bas(m, m.a & b, renk_)

    def nokta(self, x, y, renk_, en=1, boy=None):
        boy = en if boy is None else boy
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + en, EN), min(y + boy, BOY)
        if x0 < x1 and y0 < y1:
            if self.kirp is None:
                self.px[y0:y1, x0:x1] = renk_
            else:
                self.px[y0:y1, x0:x1][self.kirp[y0:y1, x0:x1]] = renk_

    def cizgi(self, p, renk_, kal=1, kontur=None):
        p = np.rint(np.asarray(p, float)).astype(int)
        k = _kutu(*p.min(0), *p.max(0), 3 + kal)
        if k is None:
            return
        im = Image.new("L", (k[2] - k[0], k[3] - k[1]), 0)
        ImageDraw.Draw(im).line([tuple(q) for q in (p - k[:2]).tolist()], fill=1, width=kal)
        self.duz(Maske(k[0], k[1], np.array(im, bool)), renk_, kontur)

    def gecis(self, durak):
        """Dusey renk gecisi: [(y, renk), ...]; aralar damali noktayla karisir."""
        y = np.arange(BOY)
        ys = np.array([d[0] for d in durak], float)
        rs = np.array([d[1] for d in durak])
        i = np.clip(np.searchsorted(ys, y, "right") - 1, 0, len(ys) - 2)
        u = np.clip((y - ys[i]) / (ys[i + 1] - ys[i]), 0, 1)
        ust = u[:, None] > BAYER[:BOY, :EN]
        self.px[:] = rs[i[:, None] + ust]

    # -- yazi
    def yazi(self, metin, x, y, renk_=(255, 253, 240), tip="K", hiza="orta", say=None, kontur=(16, 9, 28), kal=2, vurgu=None, kat=1):
        """Yaziyi basar; '{ad:SOZ}' parcalari vurgu[ad] renginde olur. (x0, x1) dondurur."""
        parca = [(m.group(2), m.group(1)) if m.group(1) else (m.group(3), None)
                 for m in re.finditer(r"\{(\w+):([^}]*)\}|([^{}]+)", metin)]
        duz = "".join(p for p, _ in parca)
        a, yer = harf.dizi(duz, tip)
        y = int(round(y))
        h, w = a.shape
        x0 = int(round(x - (w * kat) / 2)) if hiza == "orta" else int(x - w * kat) if hiza == "sag" else int(x)
        rgb = np.zeros((h, w, 3), np.uint8)
        rgb[:] = renk_
        i = 0
        for s, ad in parca:
            if ad:
                son = yer[i + len(s)] if i + len(s) < len(yer) else w
                rgb[:, yer[i]:son] = vurgu[ad]
            i += len(s)
        if say is not None and say < len(duz):
            a = a.copy()
            a[:, yer[max(0, int(say))]:] = False
        if kat > 1:
            a, rgb = a.repeat(kat, 0).repeat(kat, 1), rgb.repeat(kat, 0).repeat(kat, 1)
        b = np.pad(a, kal + 2)
        m = Maske(x0 - kal - 2, y - harf.UST * kat - kal - 2, b)
        d = b
        for k in range(kal):
            d = genis(d, 1, kose=k == 0)
        self.bas(m, d | kay(d, 0, 1), np.array(kontur, np.uint8))
        self.bas(m, b, np.pad(rgb, ((kal + 2,) * 2, (kal + 2,) * 2, (0, 0))))
        return x0, x0 + w * kat


def gec(a, b, u):
    """a goruntusunden b'ye damali eriyis."""
    if u <= 0:
        return a
    if u >= 1:
        return b
    r = a.copy()
    k = BAYER8[:BOY, :EN] < u
    r[k] = b[k]
    return r


def buyut(px):
    return px.repeat(KAT, 0).repeat(KAT, 1)
