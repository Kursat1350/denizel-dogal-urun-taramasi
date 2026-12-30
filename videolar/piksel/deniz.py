# -*- coding: utf-8 -*-
"""Denizden gelen ilaclar videosunun sahneleri (yazilar: denizden-gelen-ilaclar.json)."""
import math

import numpy as np

import arac
import karakter
from karakter import *                                   # noqa: F401,F403
from motor import *                                      # noqa: F401,F403

BEYAZ_, SARI = renk("fffdf0"), renk("ffe04a")
VURGU = {"ilac": renk("ffb347"), "deniz": renk("8ce8ff"), "sunger": renk("ffd84a"), "tulum": renk("9cf0d8"), "salyangoz": renk("ffb0c8"),
         "kotu": renk("ff8a9c"), "iyi": renk("7cf09c"), "sari": SARI, "arac": renk("8ff0ff"), "dna": renk("d0b0ff")}
SUNGER = renkler("4a2408", "c07818", "f4b830", "ffe070", "fff8c8")
MOR = renkler("2c1050", "6c34a8", "a060e0", "cc9cff", "f4e4ff")
TULUM = renkler("0c3c4c", "1c8c94", "48ccc0", "a0f4e0", "ffffff")
KABUK = renkler("3c1420", "b85a50", "f4a080", "ffd8b8", "ffffff")
ET = renkler("4a1c34", "c86088", "f49cb4", "ffd0dc", "ffffff")
YESIL = renkler("0c3c2c", "28a868", "5cd88a", "b4ffc8", "ffffff")
KOTU = renkler("2c0c30", "7c2860", "b84880", "e080a8", "ffc8d8")
ESKI = (renkler("0c3c2c", "28a868", "5cd88a", "b4ffc8", "ffffff"), renkler("0c3c2c", "80b840", "c8f070", "ecffb0", "ffffff"))
TAS = [renkler("1c2060", "3c50c0", "6c88f0", "a8c0ff", "ffffff"), renkler("501840", "b83c88", "f070b8", "ffb0dc", "ffffff"),
       renkler("0c3c2c", "28a868", "5cd88a", "b4ffc8", "ffffff"), renkler("4a1c60", "8c44c0", "b87cf0", "dcb8ff", "ffffff")]


def boyali(pal, T, *a, **k):
    """ilac karakterini baska renkle cizer (denizdeki ilk molekul gibi)."""
    eski = karakter.ILAC, karakter.UC
    karakter.ILAC, karakter.UC = pal
    try:
        ilac(T, *a, **k)
    finally:
        karakter.ILAC, karakter.UC = eski


def su(T, t, derin=0.0, kay_=0.0, taban=True):
    ust = [renk("38b8e8"), renk("1c6cb8"), renk("123c80")]
    alt = [renk("1878b8"), renk("103c80"), renk("0a1c4c")]
    c = [(a * (1 - derin) + b * derin).astype(np.uint8) for a, b in zip(ust, alt)]
    T.gecis([(0, c[0]), (220, c[1]), (480, c[2])])
    for k in range(5):                                   # yukaridan inen isik
        x = 20 + 62 * k + 14 * math.sin(.5 * t + k) - kay_ * .2
        T.benekle(cokgen([(x, -4), (x + 24, -4), (x - 26, 330), (x - 74, 330)]), renk("a8f0ff"), .10 * (1 - .6 * derin) + .03 * math.sin(t + 2 * k))
    for k in range(14):                                  # uzaktaki balik surusu
        x = (k * 23 + 16 * t + 9 * math.sin(k)) % 330 - 30
        y = 175 + 26 * math.sin(k * 1.7) + 4 * math.sin(2 * t + k)
        T.duz(elips(x, y, 4, 2), renk("0e4a8c"))
        T.nokta(int(x) - 6, int(y) - 2, renk("0e4a8c"), 2, 4)
    if taban:
        x = np.arange(-10, EN + 11, 6)
        for d, r, h in ((.4, "12407c", 372), (.7, "2c5c8c", 398)):
            T.duz(cokgen(np.vstack([np.stack([x, h + 10 * np.sin((x + kay_ * d) * .035 + d * 9)], 1), [(EN + 10, 500), (-10, 500)]])), renk(r))
        for k in range(9):                               # yosunlar
            bx = (k * 43 - kay_ + 20) % (EN + 60) - 30
            n = 9
            p = [(bx + 6 * math.sin(1.4 * t + i * .6 + k) * i / n, 436 - i * (7 + k % 3 * 2.4)) for i in range(n)]
            T.boya(serit(p, 4, 1), renkler("08343c", "148058", "2cb870", "84eca0", "ffffff"), g=1, i=1)
        T.boya(cokgen(np.vstack([np.stack([x, 428 + 5 * np.sin((x + kay_) * .05)], 1), [(EN + 10, 500), (-10, 500)]])),
               renkler("4c3c40", "c09868", "ecd098", "fff0c8", "ffffff"), g=0, i=3)
        for k in range(30):
            T.nokta(int((k * 37 - kay_) % EN), 440 + k * 17 % 38, renk("c09868"), 2, 1)
    for k in range(12):
        x = (k * 47 + 11) % EN + 4 * math.sin(2 * t + k)
        kabarcik(T, x, 480 - (t * (26 + k % 4 * 8) + k * 71) % 500, 1 + k % 4)


def sunger(T, x, y, r, t=0.0, goz="mutlu", agiz="gul", pal=SUNGER, bak=(0, 0)):
    """Boru sungeri: (x, y) tabaninin ortasi, r orta borunun yaricapi."""
    for dx, h, q in ((-1.7, 2.6, .62), (1.65, 3.1, .66), (-.95, 1.5, .5), (0, 4.0, 1.0), (1.05, 1.4, .48)):
        e = r * .10 * math.sin(1.6 * t + dx)
        tx, ty = x + dx * r * 1.12 + e, y - h * r
        R = r * q
        T.boya(serit([(x + dx * r * .72, y), (x + dx * r + e * .4, y - h * r * .5), (tx, ty)], [R * .92, R * .96, R * 1.08]), pal, g=max(2, r * .16), i=max(1, r * .08))
        for k in range(int(9 * q)):                      # gozenekler
            a = k * 2.4 + dx
            T.duz(elips(x + dx * r * .9 + math.cos(a) * R * .62, y - h * r * (.12 + .74 * (k * .37 % 1)), max(1, r * .07)), pal[1])
        T.duz(elips(tx, ty - R * .3, R * .95, R * .42), pal[3], pal[0])
        T.duz(elips(tx, ty - R * .25, R * .66, R * .26), pal[0])
    yuz(T, x, y - 2.1 * r, r * .42, goz, agiz, bak, yanak=True)


def tulumlu(T, x, y, r, t=0.0, goz="ac", agiz="gul", bak=(0, 0), k=0):
    """Tulumlu: iki agizli, suyu suzen torba."""
    s = 1 + .04 * math.sin(2.6 * t + k)
    p = egri([(-.62, 0), (-.98, -.9), (-.84, -1.8), (-.66, -2.5), (-.62, -3.05), (-.02, -3.05), (.02, -2.35), (.4, -2.1), (.86, -2.4), (1.14, -2.0),
              (.98, -1.3), (.92, -.6), (.6, 0)], 5) * (r * s, r * (2 - s)) + (x, y)
    T.boya(cokgen(p), TULUM, g=max(2, r * .22), i=max(1, r * .12))
    for ex, ey, a, b in ((-.32, -3.04, .32, .13), (1.02, -2.24, .22, .15)):
        T.duz(elips(x + ex * r * s, y + ey * r * (2 - s), a * r, b * r), TULUM[0], TULUM[3])
    yuz(T, x + .02 * r, y - 1.25 * r, r * .36, goz, agiz, bak, yanak=True)


def salyangoz(T, x, y, r, t=0.0, goz="ac", agiz="gul", ok=0.0):
    """Koni salyangozu: desenli sivri kabuk, uzanan hortum (ok: 0..1)."""
    g = .05 * r * math.sin(3 * t)
    T.boya(cokgen(egri([(1.75, .35), (1.5, .9), (0, 1.0), (-1.9, .92), (-1.2, .55), (.6, .1)], 6) * r + (x + g, y)), ET, g=r * .14, i=r * .07)
    T.boya(cokgen(egri([(1.35, .28), (.5, .68), (-.9, .5), (-1.62, .02), (-2.05, -.55), (-1.6, -.85), (-1.1, -1.05), (.1, -.72)], 6) * r + (x, y)), KABUK, g=r * .2, i=r * .1)
    for k in range(16):                                  # kabuk deseni
        u, v = (k * .618) % 1, (k * .755 + .2) % 1
        px, py = x + r * (-1.5 + 2.1 * u), y + r * (-.72 + .95 * v + .28 * u)
        T.duz(cokgen([(px, py - .12 * r), (px + .15 * r, py + .08 * r), (px - .15 * r, py + .08 * r)]), renk("8c3440"))
    if ok > 0:
        q = np.array([(1.55, .4), (1.55 + 1.0 * ok, .1), (1.55 + 1.9 * ok, .2)]) * r + (x + g, y)
        T.boya(serit(egri(q, 6, False), .14 * r, .07 * r), ET, g=1, i=1)
    T.boya(elips(x + 1.5 * r + g, y + .35 * r, .52 * r, .46 * r), ET, g=r * .12, i=r * .08)
    yuz(T, x + 1.52 * r + g, y + .26 * r, r * .24, goz, agiz, (1, 0), yanak=True)


def tas(T, x, y, r, i, goz="ac", agiz="gul", t=0.0):
    """DNA'nin yapi tasi: yuvarlak koseli kare, yaninda tutunma ucu."""
    k = r * .3
    T.boya(elips(x, y - r - 1, r * .36), TAS[i % 4], g=1, i=1)
    T.boya(cokgen([(x - r + k, y - r), (x + r - k, y - r), (x + r, y - r + k), (x + r, y + r - k), (x + r - k, y + r), (x - r + k, y + r), (x - r, y + r - k), (x - r, y - r + k)]),
           TAS[i % 4], g=max(1, r * .22), i=max(1, r * .12))
    yuz(T, x, y - r * .12, r * .5, goz, agiz)


def sarmal(T, x, y0, y1, r, t, hiz=1.2):
    """Donen DNA merdiveni."""
    ys = np.arange(y0, y1 + 1, 3.0)
    a = ys * .055 + hiz * t
    for k, (y, q) in enumerate(zip(ys, a)):
        if k % 5 == 0:
            c = math.cos(q) * r
            T.cizgi([(x - c, y), (x, y)], TAS[k // 5 % 4][2], 4, kontur=TAS[k // 5 % 4][0])
            T.cizgi([(x, y), (x + c, y)], TAS[(k // 5 + 1) % 4][3], 4, kontur=TAS[k // 5 % 4][0])
    for f in (math.pi, 0):
        p = np.stack([x + np.cos(a + f) * r, ys], 1)
        d = np.sin(a + f)
        for w in (d < 0, d >= 0):
            for i in np.flatnonzero(w[:-1]):
                T.boya(serit(p[i:i + 2], 4.5), TAS[3] if f else TAS[0], g=1, i=1, kontur=w[0] == (d[0] >= 0) and d[i] >= 0)


# ================================================================ sahneler
def acilis(T, t, s):
    dal = yavas(t, 2.6, s + .2)                          # yuzeyden derine dalis
    y0 = 270 - 430 * dal
    su(T, t, .3 * dal, taban=False)
    if y0 > -20:
        G = Tuval()
        G.gecis([(0, renk("ff8a78")), (150, renk("ffc48c")), (300, renk("ffe8b0")), (480, renk("ffe8b0"))])
        gy = y0 - 74
        G.duz(elips(135, gy, 44), renk("fff4b8"), renk("ffdc80"), 2)
        for k, (cx, cy) in enumerate(((36, 156), (226, 178), (190, 140))):
            for dx, r in ((-13, 8), (0, 12), (14, 9)):
                G.duz(elips(cx + dx + 3 * t, y0 - 270 + cy + 6, r + 4, r * .7), renk("fff0dc"))
        x = np.arange(EN)
        dalga = y0 + 5 * np.sin(x * .06 + 2.2 * t) + 2 * np.sin(x * .15 - 3 * t)
        ust = YY < dalga[None, :]
        T.px[ust] = G.px[ust]
        T.px[(YY >= dalga) & (YY < dalga + 3)] = BEYAZ_
        T.px[(YY >= dalga + 3) & (YY < dalga + 6)] = renk("8ce8ff")
        by = y0 + 5 * math.sin(135 * .06 + 2.2 * t)
        a = .06 * math.sin(2.2 * t)
        e = lambda p: cokgen(don(np.asarray(p, float), a) + (135, by))
        T.boya(e([(-2, -64), (2, -64), (2, -8), (-2, -8)]), renkler("3a1c14", "8c5030", "c08048", "e8b078", "ffffff"), g=1, i=0)
        T.boya(e([(4, -62), (42, -20), (4, -16)]), renkler("6a2c3c", "f0c8b0", "fffdf0", "ffffff", "ffffff"), g=3, i=1)
        T.boya(e([(-5, -56), (-32, -20), (-5, -16)]), renkler("6a2c3c", "d84858", "ff7a78", "ffb8a8", "ffffff"), g=3, i=1)
        T.boya(e(egri([(-44, -9), (44, -9), (32, 10), (-30, 10)], 3)), renkler("3a1c14", "8c5030", "c87c48", "f0b880", "ffffff"), g=4, i=2)
        yuz(T, 135, by - 1, 6, "mutlu", "ac", yanak=True)
    for k in range(3):
        balik(T, 60 + 80 * k + 24 * math.sin(.8 * t + k), y0 + 92 + 36 * k + 4 * math.sin(2 * t + k), 11 - k, t, k)


def balik(T, x, y, r, t, k=0, yon=1):
    pal = [renkler("5a2010", "e07828", "ffa848", "ffdc90", "ffffff"), renkler("401860", "9850d0", "c88cff", "e8ccff", "ffffff"), renkler("0c3c50", "20a0a8", "58dcd0", "b0fff0", "ffffff")][k % 3]
    a = .3 * math.sin(8 * t + k)
    T.boya(cokgen([(x - yon * r * .8, y), (x - yon * r * 1.8, y - r * (.75 + a)), (x - yon * r * 1.5, y), (x - yon * r * 1.8, y + r * (.75 - a))]), pal, g=1, i=1)
    T.boya(elips(x, y, r * 1.15, r * .78), pal, g=max(1, r * .2), i=max(1, r * .1))
    yuz(T, x + yon * r * .35, y - 1, r * .42, "ac", "gul", (yon, 0))


def sunger_(T, t, s):
    z = ara(t, [(0, 0.0), (1.2, 1.0), (s, 1.12)])
    su(T, t, .3, kay_=18 * t)
    balik(T, -20 + 42 * t, 196, 12, t, 1)
    sunger(T, 135, 432, round(38 * z + 1), t, "mutlu" if t > 2.2 else "ac", "ac" if t > 2.2 else "gul")
    r = 38 * z
    for k in range(5):                                   # icinden cikan molekuller
        u = t - 1.7 - .35 * k
        if u > 0:
            v = hizli(u, 0, 1.6)
            x = 135 + (k - 2) * 44 * v
            boyali(ESKI, T, round(x), round(430 - 4.3 * r - 58 * v + 12 * abs(k - 2) * v + 3 * math.sin(3 * t + k)), 5 + 5 * v, .2 * math.sin(2 * t + k), "mutlu", "gul", t=t, i=k)


def dna(T, t, s):
    su(T, t, 1.0, taban=False)
    sarmal(T, 70, 120, 500, 34, t)
    x, y = 194, 246
    u = yay(t, .3, .9)
    boyali(ESKI, T, x, round(y - 34 + 2 * math.sin(2.4 * t)), 27 * u, .08 * math.sin(2 * t), "ac", "gul", (-2, 1), t=t)
    v = yay(t, 1.4, 2.0)
    if v > 0:
        tas(T, x, round(y + 62 - 2 * math.sin(2.4 * t)), 25 * v, 0, "ac", "gul", t)
    if t > 2.3:                                          # iki yonlu ok: benzerlik
        yy = y + 14
        for k in (-4, 4):
            T.duz(cokgen([(x - 10, yy + k - 1), (x + 10, yy + k - 1), (x + 10, yy + k + 2), (x - 10, yy + k + 2)]), SARI, renk("10091c"), 2)
    if t > 3:
        patlama(T, x, y + 14, (t - 3) / .5, 26, 10)


def benzeri(T, t, s):
    """Laboratuvar: yesil molekule bakip turuncusunu yaparlar."""
    lab(T, t)
    u = yum(t, .2, 1.0)
    boyali(ESKI, T, round(karis(-30, 66, u)), round(272 + 2 * math.sin(3 * t)), 22, .06 * math.sin(2 * t), "ac", "gul", (2, 0), t=t)
    v = yay(t, 2.0, 2.7)
    tup(T, 188, 332, 44, t, kaynar=t > .9, bos=v > .3)
    if v > 0:
        ilac(T, 188, round(300 - 52 * v), 24 * v, .1 * math.sin(3 * t), "mutlu", "ac", t=t)
        patlama(T, 188, 248, (t - 2.3) / .6, 34, 12)
    if 1.0 < t < 2.4:
        for k in range(4):
            w = (t * 1.3 + k / 4) % 1
            T.duz(elips(karis(92, 172, w), 272 - 34 * math.sin(math.pi * w), 2.2), renk("b4ffc8"), renk("0c3c2c"))


def lab(T, t):
    T.gecis([(0, renk("142848")), (300, renk("284c78")), (376, renk("3a6490")), (480, renk("3a6490"))])
    for k in range(9):
        for j in range(12):
            if (k + j) % 2 == 0:
                T.nokta(k * 32 - 2, j * 32 + 8, renk("2c4c78"), 3, 1)
    for y, n in ((158, 5),):                             # raftaki siseler
        T.boya(cokgen([(20, y), (250, y), (250, y + 6), (20, y + 6)]), renkler("1c1430", "6a4030", "a86c44", "e0a070", "ffffff"), g=2, i=1)
        for k in range(n):
            x = 42 + 46 * k
            T.boya(cokgen([(x - 4, y - 25), (x + 4, y - 25), (x + 4, y - 18), (x + 10, y - 1), (x - 10, y - 1), (x - 4, y - 18)]), TAS[k % 4], g=2, i=1)
    T.duz(cokgen([(0, 376), (EN, 376), (EN, 480), (0, 480)]), renk("b8c8e8"), renk("142040"))
    T.duz(cokgen([(0, 376), (EN, 376), (EN, 383), (0, 383)]), renk("ecf4ff"))
    T.duz(cokgen([(0, 404), (EN, 404), (EN, 480), (0, 480)]), renk("8ca0cc"))


def tup(T, x, y, r, t, kaynar=True, bos=False):
    """Yuvarlak cam balon, icinde turuncu sivi."""
    T.duz(cokgen([(x - 9, y - r * 1.75), (x + 9, y - r * 1.75), (x + 9, y - r * .6), (x - 9, y - r * .6)]), renk("4c7cac"), renk("142040"), 2)
    m = elips(x, y, r)
    T.duz(m, renk("4c7cac"), renk("142040"), 2)
    dalga = y + (r * .3 if bos else -2) + 2 * np.sin(np.arange(EN) * .2 + 5 * t)
    T.duz(m.ile(m.a & (np.arange(m.y, m.y + m.a.shape[0])[:, None] > dalga[np.clip(np.arange(m.x, m.x + m.a.shape[1]), 0, EN - 1)][None, :])), renk("ffa030"))
    if kaynar:
        for k in range(7):
            w = (t * .9 + k / 7) % 1
            T.duz(elips(x + 20 * math.sin(k * 2.2), y + r * .8 - 34 * w, 1.5 + k % 3), renk("ffe098"))
    T.duz(elips(x - r * .5, y - r * .45, r * .13, r * .24, .6), BEYAZ_)
    T.boya(cokgen([(x - 13, y - r * 1.75 - 5), (x + 13, y - r * 1.75 - 5), (x + 13, y - r * 1.75), (x - 13, y - r * 1.75)]), renkler("142040", "88a8cc", "d0e4ff", "ffffff", "ffffff"), g=1, i=1)
    yuz(T, x, y + r * .42, 7, "mutlu", "gul", yanak=True)


def kopya(T, t, s):
    """Kopyalama makinesi zinciri uzatir; turuncu tas girince durur."""
    T.gecis([(0, renk("2c0c34")), (240, renk("5c1c54")), (480, renk("8c3468"))])
    for k in range(26):
        T.duz(elips((k * 71 + 5 * t) % 300 - 15, (k * 113) % 480, 3 + k % 7), renk("6c2860"))
    D, HIZ = 48, .85                                     # tas araligi, bir tasin suresi
    n = min(t / HIZ, 3.0)
    dur = t > 3 * HIZ
    kam = -30 + D * n
    tit = 2 * math.sin(40 * t) if dur and t < 3 * HIZ + 1.0 else 0
    X = lambda i: i * D - kam + 58
    yu, ya = 226, 300
    T.cizgi([(0, yu - 22), (EN, yu - 22)], renk("c0a0ff"), 6, kontur=renk("2c1050"))
    for i in range(-3, 9):
        tas(T, round(X(i)), yu, 17, i * 7 + 1, "ac", "gul", t)
    uc = X(min(int(n), 3))
    T.cizgi([(0, ya + 23), (uc, ya + 23)], renk("ffd0a0"), 6, kontur=renk("4a1c34"))
    for i in range(-3, 4):
        w = 1 if i < 0 else hizli(t, i * HIZ, (i + .8) * HIZ)
        if w <= 0:
            continue
        x, y = round(X(i)), round(karis(430, ya, w))
        if i == 3:
            ilac(T, x + tit, y, 18, .5 * (1 - w), "mutlu" if dur and w == 1 else "ac", "ac" if w == 1 else "gul", t=t)
        else:
            tas(T, x, y, 17, i * 7 + 2, "ac" if w == 1 else "mutlu", "gul", t)
    ex = X(n + .1) + 62 + tit                            # kopyalayan enzim
    T.boya(cokgen(egri([(-24, -66), (10, -74), (38, -48), (42, 0), (38, 50), (8, 74), (-24, 62), (-14, 30), (-22, 0), (-14, -30)], 5) + (ex, 262)), KOTU, g=6, i=3)
    yuz(T, ex + 13, 256, 12, "x" if dur and t > 3 * HIZ + 1 else "ac", "uz" if dur else "gul", (-2, 0), yanak=not dur)
    if t > 3 * HIZ + 1.2:                                # yeni tas takilamaz
        w = (t - 3 * HIZ - 1.2) % 1.5
        vur = min(w / .5, 1) - .35 * hizli(w, .5, .9)
        tas(T, round(X(4) + 4), round(karis(420, ya + 42, vur)), 15, 2, "ac" if w < .5 else "x", "o", t)
        patlama(T, X(4), ya + 24, (w - .5) / .3, 14, 8)
    if t > 3 * HIZ + .9:
        T.yazi("DUR!", ex + 12, 178, SARI)


def onay(T, t, s):
    """Losemi: kanda cogalan bozuk hucreler, onlari durduran sitarabin."""
    T.gecis([(0, renk("3c0818")), (240, renk("6c1028")), (480, renk("3c0818"))])
    for k in range(11):
        alyuvar(T, (k * 61 + 22 * t) % 330 - 30, 130 + (k * 97) % 330, 13 + k % 3 * 4, .4 * math.sin(t + k), None, t=t, koyu=k % 2)
    for k in range(6):
        x, y = 78 + 66 * (k % 3) + 5 * math.sin(1.5 * t + k), 218 + 86 * (k // 3) + 5 * math.sin(1.8 * t + 2 * k)
        vur = 1.0 + .32 * k
        if t < vur:
            mikrop_hucre(T, x, y, 25, t, k)
        else:
            w = t - vur
            patlama(T, x, y, w / .4, 28, 10, c=("ffb347", "ffffff"))
            if w > .1:
                ilac(T, round(x), round(y - 3 * abs(math.sin(5 * t + k))), 15 * yay(w, .1, .5), 0, "mutlu", "ac", t=t, i=k)


def mikrop_hucre(T, x, y, r, t, k):
    a = np.arange(40) / 40 * 2 * math.pi
    rr = r * (1 + .06 * np.sin(5 * a + 3 * t + k))
    T.boya(cokgen(np.stack([x + rr * np.cos(a), y + rr * np.sin(a)], 1)), KOTU, g=5, i=3)
    T.duz(elips(x, y + 8, r * .55, r * .4), KOTU[1])
    yuz(T, x, y - 6, 9, "kiz", "dis", yanak=False)


def _cikis(T, t, x, y, bas, r=17):
    """Canlidan cikip one gelen ilac."""
    u = hizli(t, bas, bas + 1.1)
    if u > 0:
        ilac(T, round(karis(x, 135, u)), round(karis(y, 184, u) + 2 * math.sin(3 * t)), 5 + r * u, .1 * math.sin(3 * t), "mutlu", "ac", t=t)
        patlama(T, 135, 184, (t - bas - 1.0) / .5, 34, 12)


def tulum(T, t, s):
    su(T, t, .5, kay_=60 + 10 * t)
    T.boya(cokgen(egri([(20, 470), (36, 420), (90, 398), (160, 402), (226, 390), (262, 430), (268, 470)], 5)), renkler("1c2440", "4c5478", "7c88ac", "b0bcd8", "ffffff"), g=6, i=3)
    for k, (x, y, r) in enumerate(((64, 412, 24), (208, 404, 27), (135, 414, 40))):
        tulumlu(T, x, y, r, t, "mutlu" if k == 2 and t > 1.4 else "ac", "ac" if k == 2 and t > 1.4 else "gul", k=k)
        for j in range(4):                               # suyu cekip birakir
            w = (t * .8 + j / 4 + k * .2) % 1
            T.nokta(int(x - .3 * r + 18 * (1 - w) * math.sin(j * 2)), int(y - 3.1 * r - 34 * (1 - w)), renk("c4fbff"), 2)
    _cikis(T, t, 125, 290, 1.3)


def japon(T, t, s):
    su(T, t, .8, kay_=150 + 10 * t)
    sunger(T, 135, 440, 31, t, "mutlu" if t > 1.4 else "ac", "ac" if t > 1.4 else "gul", pal=MOR)
    balik(T, 300 - 46 * t, 250, 10, t, 2, -1)
    _cikis(T, t, 135, 310, 1.3)


def zehirli(T, t, s):
    su(T, t, .9, kay_=240 + 10 * t)
    ok = yum(t, .9, 1.6)
    salyangoz(T, 116, 392, 38, t, "mutlu" if t > 2 else "kiz", "gul", ok)
    for k in range(3):
        w = (t - 1.6 - .2 * k) / .9
        if 0 < w < 1:
            zehir(T, 244 - 60 * w, 392 - 120 * w - 10 * k, 6, t)
    _cikis(T, t, 200, 330, 2.0)


def gram(T, t, s):
    """Terazi: bir ton tulumlu, bir gram molekul."""
    T.gecis([(0, renk("0c2c50")), (300, renk("185078")), (480, renk("0c2c50"))])
    e = .20 * yay(t, 2.2, 3.0)
    m = np.array([135, 262])
    ah = renkler("3a1c14", "9c6028", "e0a040", "ffdc80", "ffffff")
    T.boya(cokgen([(126, 262), (144, 262), (150, 404), (120, 404)]), ah, g=3, i=2)
    T.boya(cokgen([(84, 404), (186, 404), (194, 420), (76, 420)]), ah, g=3, i=2)
    kol = don([(-82, 0), (82, 0)], -e) + m
    T.boya(serit(kol, 4), ah, g=1, i=1)
    T.boya(elips(135, 262, 10), ah, g=2, i=2)
    for j, (x, y) in enumerate(kol):
        for d in (-34, 34):
            T.cizgi([(x, y), (x + d, y + 62)], renk("ffdc80"), 1, kontur=renk("3a1c14"))
        if j == 0:
            n = min(12, int(max(0, t - .3) * 9))
            for k in range(n):
                q = k - (0 if k < 5 else 5 if k < 9 else 9)
                kat = 0 if k < 5 else 1 if k < 9 else 2
                dus = 90 * (1 - hizli(t, .3 + k / 9, .3 + k / 9 + .3))
                tulumlu(T, x + (q - (4 - kat) / 2) * 13, y + 62 - 16 * kat - dus, 9, t, k=k)
        elif t > 1.8:
            ilac(T, round(x), round(y + 48 - 80 * (1 - hizli(t, 1.8, 2.2))), 8, 0, "ac", "o", t=t)
        T.boya(cokgen(egri([(-38, 0), (38, 0), (22, 13), (-22, 13)], 3) + (x, y + 62)), ah, g=2, i=1)
        if t > (1.6 if j == 0 else 2.3):
            T.yazi(("1 TON", "1 GRAM")[j], int(x) + (4 if j == 0 else -4), int(y) + 82, SARI)


def lab_(T, t, s):
    """Bakteriler baslangici yapar, laboratuvar tamamlar."""
    lab(T, t)
    tup(T, 135, 318, 56, t, True, True)
    for k in range(5):
        a = 1.1 * t + k * 1.26
        x, y = 135 + 32 * math.cos(a), 314 + 12 * math.sin(a)
        T.boya(serit([(x - 6, y), (x + 6, y + 2 * math.sin(6 * t + k))], 4), YESIL, g=1, i=1)
        T.nokta(int(x) - 2, int(y) - 1, renk("0c2018"), 1, 2)
        T.nokta(int(x) + 2, int(y) - 1, renk("0c2018"), 1, 2)
    for k in range(14):                                  # balondan cogalan ilaclar
        w = t - .9 - .17 * k
        if w > 0:
            u = hizli(w, 0, .9)
            x = karis(135, 34 + 34 * (k % 7), u)
            y = karis(220, 196 + 30 * (k // 7), u) - 40 * math.sin(math.pi * u)
            ilac(T, round(x), round(y - 2 * abs(math.sin(4 * t + k))), 4 + 6 * u, .2 * math.sin(3 * t + k), "mutlu", "ac", t=t, i=k)


def liste(T, t, s):
    """Sayisiz molekul: her nokta bir molekul degil, yalnizca kalabalik."""
    su(T, t, 1.0, taban=False)
    z = ara(t, [(0, 2.6), (2.2, 1.0), (s, .9)])
    for k in range(230):
        a, r = k * 2.39996, 13.5 * math.sqrt(k)
        x = 135 + r * z * math.cos(a + .06 * t)
        y = 274 + r * z * math.sin(a + .06 * t)
        if not (-12 < x < EN + 12 and 128 < y < BOY + 12) or 338 < y < 374:
            continue
        if k % 4 == 0:
            ilac(T, round(x), round(y), max(2.5, 5 * z), 0, "ac", "gul", t=t, i=k)
        elif k % 4 == 2:
            boyali(ESKI, T, round(x), round(y), max(2.5, 5 * z), 0, "ac", "gul", t=t, i=k)
        else:
            boyali((TAS[k % 4], TAS[(k + 1) % 4]), T, round(x), round(y), max(2.5, 5 * z), 0, "ac", "gul", t=t, i=k)


def son(T, t, s):
    geri = yum(t, s - 1.1, s - .1)                       # denizden yuzeye: basa baglanir
    if geri > 0:
        acilis(T, t - s + 9e-9 if t >= s else 0, 5)
        A = T.px.copy()
    su(T, t, .4, kay_=300 + 8 * t)
    sunger(T, 58, 436, 21, t, "mutlu", "ac")
    tulumlu(T, 134, 436, 27, t, "mutlu", "ac")
    salyangoz(T, 206, 414, 20, t, "mutlu", "gul")
    for k in range(3):
        ilac(T, [58, 134, 214][k], round([312, 316, 338][k] - 5 * abs(math.sin(4 * t + k))), 13, .1 * math.sin(3 * t + k), "mutlu", "ac", t=t, i=k)
    if geri > 0:
        T.px = gec(T.px, A, geri)


SAHNE = {f.__name__.rstrip("_"): f for f in (acilis, sunger_, dna, benzeri, kopya, onay, tulum, japon, zehirli, gram, lab_, liste, son)}
SAHNE.update(arac=arac.sahne(arac.cep), onko=arac.sahne(arac.tarama))
