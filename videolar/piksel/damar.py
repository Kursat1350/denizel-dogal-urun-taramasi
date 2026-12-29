# -*- coding: utf-8 -*-
"""Beynin kilcal damari: solda kan, ortada duvar hucreleri, sagda beyin.

Tek ve surekli bir dunya; sahneler arasinda yalnizca kamera gezer.
  x < 100 kan   |   100..150 duvar   |   x > 150 beyin
Duvar 120 birimlik hucrelerden olusur. 3. hucrede seker kapisi, 5. hucrede
pompa, 7. hucrede Truva atinin gectigi yer vardir. Cizimler TEMSILIDIR.
"""
import math

import numpy as np

from karakter import (AGIZ_IC, AHSAP, BEYAZ, CEKIRDEK, CELIK, DIL, DUVAR, ILAC,
                      KAPI, POMPA, SIYAH, UC, alyuvar, sinir_hucresi, uyku, yuz)
from motor import (BAYER, BOY, DAMA, EN, PAY, birlestir, cokgen, don, egri, elips, genis, kesis,
                   renk, renkler, serit, sinir, yum)

X0, X1, H = 100, 150, 120
KAPI_K, POMPA_K, TRUVA_K = 3, 5, 7
KAPI_Y, POMPA_Y, TRUVA_Y = 420, 674, 900

KANZ = renkler("230512", "3a0919", "540e23", "6e152c", "861d34")
BEYZ = renkler("070f30", "0c1a4a", "132968", "1b3a86", "2650a4")
KUMAS = renkler("121a40", "23367c", "3450a8", "4a6cd0", "9ab8ff")
ALTIN = renkler("3a2410", "b07c2c", "ecb84c", "ffe28c", "fffbe0")
HUC2 = renkler("7a2f4a", "e98a70", "b8505c")            # hucre ici ayrinti renkleri


def yatay(T, kam, durak, x0=None, x1=None):
    """Dunya x'ine gore yatay renk gecisi (damali)."""
    c0 = 0 if x0 is None else max(0, kam.n(x0, 0)[0])
    c1 = EN if x1 is None else min(EN, kam.n(x1, 0)[0])
    if c1 <= c0:
        return
    x = (np.arange(c0, c1) - kam.ox) / kam.z
    xs = np.array([d[0] for d in durak], float)
    rs = np.array([d[1] for d in durak])
    i = np.clip(np.searchsorted(xs, x, "right") - 1, 0, len(xs) - 2)
    u = np.clip((x - xs[i]) / (xs[i + 1] - xs[i]), 0, 1)
    b = np.roll(BAYER, -(kam.ox % 4), 1)[:BOY, c0:c1]
    T.px[:, c0:c1] = rs[i[None, :] + (u[None, :] > b)]


# ---------------------------------------------------------------- kan
_z = np.random.default_rng(11)
_SERIT = [(-62, 15.5), (-30, 14.5), (2, 16), (34, 14.5), (62, 13)]
_HUC = [(x + _z.uniform(-6, 6), (j + .5 * (i % 2) + _z.uniform(-.13, .13)) * 58, r * _z.uniform(.92, 1.08), _z.uniform(-.8, .8), _z.uniform(.5, .95), i)
        for i, (x, r) in enumerate(_SERIT) for j in range(11)]
_ARKA = [(_z.uniform(-80, 90), _z.uniform(0, 640), _z.uniform(7, 10), _z.uniform(-1.4, 1.4)) for _ in range(58)]
_TOZ = [(_z.uniform(-80, 98), _z.uniform(0, 640), _z.uniform(.6, 1.3)) for _ in range(60)]


def _sar(y, kam):
    """Sonsuz akis: gorunmeyen ustten cikan alttan girer."""
    return kam.y + (y - kam.y + 320) % 640 - 320


def kan(T, kam, t, v=52, son=5, arka=True):
    """son: kac seridin alyuvarla dolu olacagi (duvara yakin yer bos kalabilir)."""
    k = KANZ
    yatay(T, kam, [(-90, k[1]), (-40, k[2]), (10, k[3]), (50, k[2]), (84, k[1]), (100, k[0])], None, X0 + 6)
    if arka:
        for x, y, r, a in _ARKA:
            yy = _sar(y - .55 * v * t, kam)
            alyuvar(T, *kam.e((x, yy)), r * kam.z, a + .5 * t, koyu=1)
    for i, (x, y, h) in enumerate(_TOZ[:14]):            # trombositler
        q = kam.e((x + 2 * math.sin(t + i), _sar(y * 1.7 - v * .8 * t, kam)))
        T.boya(elips(*q, 3.4 * kam.z, 2.2 * kam.z, i + .6 * t), renkler("2a0a2a", "8a5a8a", "c08cb8", "e8c0dc", "fff0f8"), g=1, i=1, benek=0)
    for x, y, h in _TOZ:
        px, py = kam.n(x, _sar(y - v * h * t, kam))
        T.nokta(px, py, k[4], 1, max(1, round(2 * kam.z)))
    for x, y, r, a, yan, s in _HUC:
        if s < son:
            yy = _sar(y - v * t, kam)
            alyuvar(T, *kam.e((x + 2.5 * math.sin(1.3 * t + y), yy)), r * kam.z, a + .35 * math.sin(.9 * t + x), yan=yan)


# ---------------------------------------------------------------- beyin tarafi
SINIRLER = [(207, -40, 12, 3), (241, 24, 10, 5), (203, 88, 13, 1), (240, 150, 11, 7), (202, 214, 12, 2), (239, 276, 11, 9), (203, 338, 12, 6),
            (243, 384, 11, 4), (200, 440, 13, 8), (238, 516, 11, 10), (203, 588, 12, 11), (240, 650, 11, 12), (204, 712, 12, 13), (241, 776, 11, 14),
            (204, 838, 12, 15), (239, 900, 12, 16), (203, 966, 12, 17), (241, 1030, 11, 18)]
_UZAK = [(_z.uniform(158, 300), 60 * i + _z.uniform(-20, 20), _z.uniform(4, 6.5), i) for i in range(-3, 19)]
_ISIL = [(_z.uniform(152, 300), _z.uniform(-150, 1100), _z.uniform(0, 9)) for _ in range(120)]
SOLUK = renkler("0a1644", "142c70", "1c3d8e", "2a55ac", "3a6cc4")


def beyin_tarafi(T, kam, t, goz="kapali", agiz="gul", isik=.35, z_=True, hal=None, uzak=True):
    """hal: {sinir_no: (goz, agiz, bak, isik)} tek tek degistirmek icin."""
    b = BEYZ
    yatay(T, kam, [(150, b[0]), (170, b[1]), (205, b[2]), (260, b[3]), (330, b[2])], X1 - 6, None)
    y0, y1 = (-20 - kam.oy) / kam.z, (BOY + 20 - kam.oy) / kam.z
    if uzak:
        for x, y, r, i in _UZAK:
            if y0 - 30 < y < y1 + 30:
                sinir_hucresi(T, *kam.e((x, y)), r * kam.z, 30 + i % 5, t * .5, goz="yok", agiz="", rr=SOLUK, boy=3.0, n=6)
    for x, y, f in _ISIL:
        if y0 < y < y1 and (t * .7 + f) % 3 < 1.2:
            T.nokta(*kam.n(x + 2 * math.sin(t + f), y + 3 * math.sin(.7 * t + f)), b[4], 1 if kam.z < 1.6 else 2)
    for i, (x, y, r, tohum) in enumerate(SINIRLER):
        if not y0 - 40 < y < y1 + 40:
            continue
        g, a, bak, s = (hal or {}).get(i, (goz, agiz, (0, 0), isik))
        q = kam.e((x, y + 1.2 * math.sin(1.4 * t + i)))
        sinir_hucresi(T, *q, r * kam.z, tohum, t + i, goz=g, agiz=a, isik=s, bak=bak)
        if g == "kapali" and z_:
            uyku(T, q[0] + r * kam.z * .7, q[1] - r * kam.z * .9, t + i * .37)


# ---------------------------------------------------------------- duvar hucresi
def hucre_p(y0, y1, t=0.0, ust=None, alt=None, x0=X0, x1=X1, sol=5.0, sag=3.0, i=0):
    """Hucrenin cevresi. ust(x), alt(x): kenarin x'e gore ek kaymasi."""
    ust, alt = ust or (lambda x: 0 * x), alt or (lambda x: 0 * x)
    s = .7 * math.sin(1.6 * t + i)
    r = 9
    a = np.linspace(0, math.pi / 2, 5)
    X = np.linspace(x0 + r, x1 - r, 16)
    V = np.linspace(0, 1, 13)[1:-1]
    yo, yi = y0 + .9, y1 - .9
    p = [np.stack([x0 + r - r * np.cos(a), yo + r - r * np.sin(a) + ust(x0 + r - r * np.cos(a))], 1), np.stack([X, yo + ust(X)], 1),
         np.stack([x1 - r + r * np.sin(a), yo + r - r * np.cos(a) + ust(x1 - r + r * np.sin(a))], 1),
         np.stack([x1 + (sag + s) * np.sin(math.pi * V), yo + r + (yi - yo - 2 * r) * V], 1),
         np.stack([x1 - r + r * np.cos(a), yi - r + r * np.sin(a) + alt(x1 - r + r * np.cos(a))], 1), np.stack([X[::-1], yi + alt(X[::-1])], 1),
         np.stack([x0 + r - r * np.sin(a), yi - r + r * np.cos(a) + alt(x0 + r - r * np.sin(a))], 1),
         np.stack([x0 - (sol - s) * np.sin(math.pi * V), yi - r - (yi - yo - 2 * r) * V], 1)]
    return np.vstack(p)


def _ic_doku(T, kam, y0, y1, tohum, m, bos=()):
    """Hucrenin icindeki kucuk parcalar: enerji santralleri, kesecikler."""
    r = np.random.default_rng(tohum + 50)
    z = kam.z
    for k in range(9):
        x, y, a = r.uniform(X0 + 9, X1 - 9), r.uniform(y0 + 12, y1 - 12), r.uniform(-1, 1)
        if any((x - bx) ** 2 + (y - by) ** 2 < br ** 2 for bx, by, br in bos):
            continue
        if k < 4 and z > 1.4:
            e = elips(*kam.e((x, y)), 4.6 * z, 2.4 * z, a)
            T.boya(e, (HUC2[0], HUC2[2], renk("e07a5a"), renk("ff9f74"), BEYAZ), g=1, i=1, benek=0)
            for s in (-.45, 0, .45):
                q = kam.e(don(np.array([[s * 4.6 - .4, -1.6], [s * 4.6 + .4, 1.4]]), a) + (x, y))
                T.duz(kesis(e, serit(q, .3)), HUC2[0])
        else:
            T.boya(kesis(elips(*kam.e((x, y)), 1.5 * z), m), (HUC2[2], HUC2[1], renk("ffd9a8"), BEYAZ, BEYAZ), g=1, i=0, benek=0)


def _bulut(x, y):
    """Yumusak lekeler (-1..1): hucre icinin duz gorunmemesi icin."""
    return (np.sin(.21 * x + 1.7 * np.sin(.09 * y)) + np.sin(.17 * y + 2.1 * np.sin(.13 * x + 1)) + np.sin(.11 * (x + y) + 2)) / 3


def cekirdek(T, kam, x, y, t, rx=12, ry=15):
    z = kam.z
    T.boya(elips(*kam.e((x, y)), rx * z, ry * z), CEKIRDEK, g=max(2, round(3 * z)), i=max(1, round(1.3 * z)))
    T.boya(elips(*kam.e((x + rx * .17, y + ry * .2)), rx * .33 * z, ry * .31 * z), (CEKIRDEK[1], CEKIRDEK[0], CEKIRDEK[1], CEKIRDEK[1], CEKIRDEK[2]), g=1, i=0, kontur=False)
    for a in range(5):
        T.nokta(*kam.n(x + rx * .62 * math.cos(a * 1.4 + 1), y + ry * .6 * math.sin(a * 1.4 + 1)), CEKIRDEK[3], max(1, round(z)))


def hucre(T, kam, k, t, ust=None, alt=None, goz="ac", agiz="duz", bak=(0, 0), yuzlu=True, vurgu=0.0, rr=DUVAR, bos=(), yuz_y=38, cek=(124, 86)):
    """k. duvar hucresi. yuz_y ve cek: yuzun ve cekirdegin hucre icindeki yeri."""
    y0, y1 = k * H, (k + 1) * H
    z = kam.z
    if kam.e((0, y1))[1] < -12 or kam.e((0, y0))[1] > BOY + 12:
        return None
    m = cokgen(kam.e(hucre_p(y0, y1, t, ust, alt, i=k)))
    if m is None:
        return None
    T.boya(m, rr, g=max(3, round(3.4 * z)), i=0, benek=max(2, round(2 * z)))
    h, w = m.a.shape
    n = max(1, round(1.5 * z))
    ic = ~genis(~m.a, n)
    X = (np.arange(w)[None, :] + m.x - kam.ox) / z
    Y = (np.arange(h)[:, None] + m.y - kam.oy) / z
    f = _bulut(X + 40 * k, Y)
    b = BAYER[(m.y + 4 * PAY) % 4:, (m.x + 4 * PAY) % 4:][:h, :w]
    T.bas(m, ic & (b < (f - .25) * .8), rr[3])
    T.bas(m, ic & (b < (-f - .35) * .7), rr[1])
    zar = m.a & ~ic                                      # cift katli zar
    T.bas(m, zar, rr[3])
    if n > 1:
        dama = DAMA[(m.y + PAY) % 2:, (m.x + PAY) % 2:][:h, :w]
        T.bas(m, zar & dama, rr[4])
        T.bas(m, ic & genis(~ic, 1), rr[1])
    if vurgu > 0:
        T.bas(m, m.a & (b < .55 * vurgu), rr[4])
    kapali = [(125, y0 + yuz_y + 2, 20)] if yuzlu else []
    if cek:
        kapali.append((cek[0], y0 + cek[1], 20))
    _ic_doku(T, kam, y0, y1, k, m, bos=kapali + list(bos))
    if cek:
        cekirdek(T, kam, cek[0] + .8 * math.sin(.8 * t + k), y0 + cek[1] + .8 * math.cos(t + k), t)
    if yuzlu:
        gz = "kirp" if goz == "ac" and (t * .8 + k * .37) % 2.6 < .12 else goz
        yuz(T, *kam.e((124, y0 + yuz_y)), 7.5 * z, gz, agiz, bak, yanak=True)
    return m


# ---------------------------------------------------------------- fermuar
def aralik(xs, G):
    """Fermuarin surgusu xs'te: saginda kapali, solunda G kadar acik."""
    return lambda x: G * np.clip((xs - np.asarray(x, float)) / 15, 0, 1) ** 1.3


def fermuar(T, kam, y, g=None, xs=None, t=0.0, titre=0.0):
    g = g or (lambda x: 0 * np.asarray(x, float))
    z = kam.z
    if not -20 < kam.e((0, y))[1] < BOY + 20:
        return
    X = np.linspace(X0 + 3, X1 - 3, 22)
    ga = g(X) / 2
    for s in (-1, 1):                                    # kumas
        p = np.vstack([np.stack([X, y + s * (ga + 1.0)], 1), np.stack([X, y + s * (ga + 7.5)], 1)[::-1]])
        T.boya(cokgen(kam.e(p)), (KUMAS[0], KUMAS[1], KUMAS[2], KUMAS[3], KUMAS[4]), g=0, i=0)
        if z > 1.5:
            for x, a in list(zip(X, ga))[1:-1:2]:        # dikis
                T.nokta(*kam.n(x, y + s * (a + 6.2)), KUMAS[4], 3, 1)
    n = 8 if z > 1.5 else 6
    X = np.linspace(X0 + 5, X1 - 5, 2 * n + 1)
    w = (X[1] - X[0]) * .74
    for i, x in enumerate(X):
        s = -1 if i % 2 else 1
        yc = y + s * (float(g(x)) / 2 + titre * abs(math.sin(40 * t + i)) * .8)
        p = [(x - w * .8, yc + s * 5.4), (x - w, yc + s * 1.0), (x - w * .95, yc - s * 2.4), (x - w * .3, yc - s * 3.6), (x + w * .3, yc - s * 3.6),
             (x + w * .95, yc - s * 2.4), (x + w, yc + s * 1.0), (x + w * .8, yc + s * 5.4)]
        T.boya(cokgen(kam.e(p)), CELIK if s < 0 else ALTIN, g=max(1, round(1.1 * z)), i=1, benek=0)
    if xs is not None:
        q = kam.e((xs, y))
        b = np.array([(-5, -8), (5, -5), (5, 5), (-5, 8), (-7, 4), (-7, -4)]) * z
        T.boya(cokgen(b + q), (CELIK[0], renk("a86a1c"), renk("f0b43c"), renk("ffe07a"), BEYAZ), g=max(1, round(1.6 * z)), i=max(1, round(z)))
        T.boya(serit([q + (-6 * z, 0), q + (-15 * z, 2.0 * z * math.sin(5 * t))], 2.2 * z), (CELIK[0], renk("a86a1c"), renk("f0b43c"), renk("ffe07a"), BEYAZ), g=1, i=1, benek=0)
        T.duz(elips(*(q + (-14 * z, 2.0 * z * math.sin(5 * t))), 1.2 * z), CELIK[0])


# ---------------------------------------------------------------- seker kapisi
def kapi(T, kam, t, sol=0.0, sag=0.0, goz="ac", agiz="gul", bak=(0, 0), lamba=None):
    """sol/sag: kapaklarin acikligi (0 kapali, 1 acik)."""
    z, y = kam.z, KAPI_Y
    e = lambda *p: cokgen(kam.e(p))
    T.duz(e((X0 - 6, y - 17), (X1 + 6, y - 17), (X1 + 6, y + 17), (X0 - 6, y + 17)), renk("0b3a34"), KAPI[0])
    for k in range(6):
        x = X0 + 2 + k * 9
        T.duz(e((x, y - 17), (x + 1.6, y - 17), (x + 1.6, y + 17), (x, y + 17)), renk("125448"))
    T.duz(e((X0 - 6, y + 12), (X1 + 6, y + 12), (X1 + 6, y + 17), (X0 - 6, y + 17)), renk("1a6a56"))
    for x, a in ((X0 - 4, sol), (X1 + 4, sag)):
        h = 34 * (1 - a)
        if h > 1.5:
            q = e((x - 4, y - 17), (x + 4, y - 17), (x + 4, y - 17 + h), (x - 4, y - 17 + h))
            T.boya(q, (KAPI[0], renk("1a8f68"), renk("5fe0a0"), renk("a8ffc8"), BEYAZ), g=max(1, round(2 * z)), i=1)
            for s in range(1, 5):
                if s * 7 < h:
                    T.cizgi(kam.e([(x - 3, y - 17 + s * 7), (x + 3, y - 17 + s * 7)]), renk("1a8f68"))
    ust = egri([(X0 - 12, y - 16), (X0 - 12, y - 26), (X0 + 4, y - 36), (125, y - 40), (X1 - 4, y - 36), (X1 + 12, y - 26), (X1 + 12, y - 16)], 5, False)
    T.boya(cokgen(kam.e(ust)), KAPI, g=max(2, round(3 * z)), i=max(1, round(1.4 * z)))
    alt = [(X0 - 12, y + 16), (X1 + 12, y + 16), (X1 + 10, y + 25), (X0 - 10, y + 25)]
    T.boya(e(*alt), KAPI, g=max(2, round(2.4 * z)), i=max(1, round(z)))
    for x in (X0 - 5, X0 + 12, 125, X1 - 12, X1 + 5):
        T.boya(elips(*kam.e((x, y + 20)), 1.7 * z), KAPI, g=1, i=0, benek=0)
    for x, a in ((X0 - 5, sol), (X1 + 5, sag)):          # isiklar: acikken yesil
        r_ = lamba if lamba is not None else renk("f4ff8a") if a > .5 else renk("ff5a4a")
        T.duz(elips(*kam.e((x, y - 23)), 2.5 * z), r_, KAPI[0])
    yuz(T, *kam.e((125, y - 29)), 5.6 * z, goz, agiz, bak)


# ---------------------------------------------------------------- pompa
def pompa(T, kam, t, yon=0.0, ac=0.0, goz="ac", x=X0 + 4, y=POMPA_Y, r=18, sis=0.0, uyuyor=False):
    """yon: 0 agiz hucrenin icine, 1 agiz kana bakar. ac: agzin acikligi. sis: yuttugu seyle sisme."""
    z = kam.z
    for s in (-1, 1):                                    # zara tutunan ayaklar
        p = egri([(x - 9, y + s * 13), (x + 9, y + s * 13), (x + 11, y + s * 28), (x, y + s * 32), (x - 11, y + s * 28)], 5)
        T.boya(cokgen(kam.e(p)), POMPA, g=max(2, round(2.4 * z)), i=max(1, round(z)))
        T.duz(elips(*kam.e((x, y + s * 25)), 1.8 * z), POMPA[1], POMPA[0])
    phi = math.pi * yon
    m = .04 + .74 * ac
    R = r * (1 + .10 * sis + .02 * math.sin(6 * t))
    c = np.array([x + 2, y], float)
    g_ = 1 if yon < .5 else -1
    duz_ = abs(math.cos(phi))                            # donerken yandan daralir
    a = np.linspace(m, 2 * math.pi - m, 40)
    p = np.vstack([[[-.18 * R * g_ if ac > .05 else .9 * R * g_ * (.35 + .65 * duz_), 0]], np.stack([np.cos(a) * g_ * (.35 + .65 * duz_), np.sin(a)], 1) * R]) + c
    ic = elips(*kam.e(c), R * .86 * z * (.35 + .65 * duz_), R * .86 * z)
    if ac > .05:
        T.duz(ic, renk("3a0b4a"), POMPA[0])
        T.duz(kesis(ic, elips(*kam.e(c + (g_ * R * .30, R * .62)), R * .50 * z, R * .30 * z)), DIL)
    T.boya(cokgen(kam.e(p)), POMPA, g=max(2, round(4 * z)), i=max(1, round(1.6 * z)))
    if ac > .12:                                         # dis: iki kucuk ucgen
        for s in (-1, 1):
            u = np.array([math.cos(m) * g_, s * math.sin(m)]) * R
            v = u * .72
            w = u * .82 + np.array([0, -s * R * .20])
            T.duz(cokgen(kam.e(np.array([u * .95, v, w]) + c)), BEYAZ, POMPA[0])
    q = kam.e(c + (-g_ * R * .10 * duz_, -R * .56))
    if uyuyor:
        yuz(T, *q, 5 * z, "kapali", "", yanak=False)
        uyku(T, q[0] + 8 * z, q[1] - 10 * z, t)
    else:
        yuz(T, *q, 5.2 * z, goz, "", (round(g_ * 1.4 * z * duz_), 0), yanak=False)
    if ac < .05 and not uyuyor:                          # kapali agiz: doldugunda yanaklari siser
        sx = .35 + .65 * duz_
        T.cizgi(kam.e([c + (g_ * R * .20 * sx, R * .16), c + (g_ * R * .55 * sx, R * .24), c + (g_ * R * .82 * sx, R * .10)]), POMPA[0], max(1, round(1.2 * z)))


# ---------------------------------------------------------------- Truva ati
def at(T, x, y, s, t=0.0, git=0.0, kapak=0.0, bakan=True, aci=0.0):
    """Tahta at (saga bakar). s: olcek (1: yaklasik 60 piksel). kapak: karnindaki kapagin acikligi."""
    m = np.array([x, y], float)
    e = lambda p: don(np.asarray(p, float), aci) * s + m
    rr = AHSAP
    kal = dict(g=max(2, round(3 * s)), i=max(1, round(1.4 * s)))
    T.boya(serit(e(egri([(-22, -4), (-31, 0), (-33, 12)], 5, False)), 3.6 * s, 1.6 * s), renkler("371a10", "5a2c14", "7c4420", "a0602c", "c8843c"), g=1, i=1)
    for u in (-15, 11):                                  # arka bacaklar
        T.boya(cokgen(e([(u + 5, 8), (u + 11, 8), (u + 10, 26), (u + 5, 26)])), (rr[0], rr[0], rr[1], rr[1], rr[1]), g=0, i=0)
    for u in (-19, 8):
        T.boya(cokgen(e([(u, 6), (u + 9, 6), (u + 7, 26), (u + 1, 26)])), rr, **kal)
    T.boya(cokgen(e([(-28, 25), (26, 25), (26, 30), (-28, 30)])), rr, g=max(1, round(1.4 * s)), i=1)
    for u in (-19, 17):                                  # tekerler
        c = e((u, 33))
        T.boya(elips(*c, 6.6 * s), rr, g=max(1, round(2 * s)), i=1)
        for k in range(2):
            a = git / 6.6 + k * math.pi / 2
            d = np.array([math.cos(a), math.sin(a)]) * 5.2 * s
            T.cizgi([c - d, c + d], rr[0])
        T.duz(elips(*c, 1.7 * s), rr[4], rr[0])
    yele = egri([(4, -8), (6, -24), (15, -36), (22, -37), (14, -24), (10, -8)], 5)
    boyun = egri([(4, 2), (10, -18), (18, -33), (29, -35), (40, -21), (39, -14), (30, -13), (24, -14), (22, -2), (20, 8)], 5)
    T.boya(cokgen(e(yele)), renkler("371a10", "5a2c14", "7c4420", "a0602c", "c8843c"), g=max(1, round(2 * s)), i=1)
    govde = egri([(-24, -4), (-14, -11), (6, -11), (20, -6), (22, 6), (10, 13), (-16, 13), (-25, 7)], 6)
    T.boya(birlestir(cokgen(e(govde)), cokgen(e(boyun))), rr, **kal)
    T.boya(cokgen(e([(17, -33), (20, -43), (25, -34)])), rr, g=1, i=1)
    for a, b in (((-24, 1), (20, 1)), ((-18, 7), (14, 7)), ((12, -14), (24, -19)), ((9, -7), (21, -9))):   # tahta aralari
        T.cizgi(e([a, b]), rr[1])
    for p in ((-20, -3), (17, -3), (-16, 10), (13, 10), (20, -28)):                                          # civiler
        T.nokta(*np.rint(e(p)).astype(int), rr[4], max(1, round(1.2 * s)))
    g = e((29, -26))
    T.duz(elips(*g, 2.7 * s, 3.2 * s), SIYAH)
    T.nokta(int(g[0] - s), int(g[1] - 2 * s), BEYAZ, max(1, round(1.4 * s)))
    T.cizgi(e([(33, -15.5), (38.5, -16)]), rr[0])
    c = e((-3, 1))
    T.duz(elips(*c, 8.4 * s), renk("2a1208"), rr[0])     # gizli pencere
    if bakan:
        T.duz(kesis(elips(*(c + (0, 3 * s)), 7.4 * s), elips(*c, 8.0 * s)), ILAC[2])
        yuz(T, c[0], c[1] + 1.2 * s, max(3, 5 * s), "ac", "", (round(1.2 * s), 0))
    if kapak < 1:
        k = elips(*(c + (-10 * s * kapak - 0, -11 * s * kapak)), 8.4 * s)
        if kapak > 0 or not bakan:
            T.boya(k, rr, g=max(1, round(2 * s)), i=1)


def kesecik(T, kam, cx, cy, R, duvar_m, renk_ic):
    """Hucre zarindan kopan torba; yalnizca duvarin icinde gorunur."""
    d = elips(*kam.e((cx, cy)), R * kam.z)
    z = max(2, round(1.6 * kam.z))
    dis = elips(*kam.e((cx, cy)), R * kam.z + z)
    T.duz(kesis(dis, duvar_m), DUVAR[4], None)
    c = elips(*kam.e((cx, cy)), R * kam.z + z + 1)
    T.duz(kesis(kesis(c, dis, cikar=True), duvar_m), DUVAR[0])
    T.duz(kesis(d, duvar_m), renk_ic)
