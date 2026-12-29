# -*- coding: utf-8 -*-
"""Piksel karakterler. Hepsi ekran koordinatinda (x, y) merkezine cizilir.

Cizimler TEMSILIDIR: ilac, seker, pompa gibi seylerin gercek bicimi degildir.
Renk dili videonun her yerinde ayni: ilac turuncu, seker acik yesil-beyaz,
kan kirmizi, beyin tarafi mavi, pompa mor, kapi yesil.
"""
import math

import numpy as np

from motor import (Maske, birlestir, cokgen, don, egri, elips, gurultu, kay,
                   kesis, renk, renkler, serit)

# (kontur, golge, ana, isik, parlak)
ILAC = renkler("43130f", "c2481c", "f4842a", "ffb845", "fff1b5")
UC = renkler("43130f", "d58a2a", "ffcf57", "ffe998", "ffffff")
KREM = renkler("43130f", "c7a184", "f5e2c4", "fff6e0", "ffffff")
GRI = renkler("171a2e", "2c3150", "434a70", "5b6490", "8a94c0")
GRI_UC = renkler("171a2e", "363c5e", "525a82", "6b75a2", "9aa4cc")
KAN = renkler("3a0716", "9e1430", "d92f3c", "f4675c", "ffb7a0")
DUVAR = renkler("571a34", "d86c5f", "f59b78", "ffc498", "ffefcf")
CEKIRDEK = renkler("3d1552", "77308f", "a550b8", "d58ae2", "ffe4ff")
BEYIN = renkler("5a173a", "cc5a7a", "ee8a98", "ffb9b2", "ffe8de")
SINIR = renkler("0f1c4a", "2b5db4", "4b98e6", "8ccffa", "e6fcff")
SEKER = renkler("1c4a57", "86cfca", "dffaf0", "ffffff", "ffffff")
POMPA = renkler("280c52", "6428b4", "9450ea", "c58eff", "f2dcff")
KAPI = renkler("0a3831", "1b8a59", "3ecb7a", "92f09c", "e8ffd2")
CELIK = renkler("1b2a4a", "7893bd", "c2d7ee", "f0faff", "ffffff")
TUMOR = renkler("330727", "841649", "bf2c62", "ec5a83", "ffb0bf")
AHSAP = renkler("371a10", "85451f", "bb6e2f", "e39f4c", "ffd88c")
MIKROP = renkler("15391a", "3b8a2a", "72c03a", "b5e858", "f0ffb4")
ZEHIR = renkler("2a0f3e", "5e2a86", "8b46b8", "bd7fe0", "f0d0ff")
TEN = renkler("5a2420", "d07e5a", "f4ae80", "ffd2a6", "ffecd2")
SAC = renkler("1c1024", "33204c", "4c3170", "6d4a98", "9a78c8")

SIYAH, BEYAZ, YANAK = renk("1b0b1c"), renk("ffffff"), renk("ff7d6b")
AGIZ_IC, DIL = renk("7a1430"), renk("ff7a84")


# ---------------------------------------------------------------- yuz
def yuz(T, x, y, b, goz="ac", agiz="gul", bak=(0, 0), acik=None, renk_=SIYAH, yanak=False):
    """(x, y): iki gozun orta noktasi; b: goz yuksekligi (piksel)."""
    x, y, b = int(round(x)), int(round(y)), int(round(b))
    gx, gy = int(round(bak[0])), int(round(bak[1]))
    en = max(1, int(round(b * .72)))
    ay = acik if acik is not None else max(2, int(round(b * .95)))
    for s in (-1, 1):
        sx = x + s * ay - (en // 2 if s < 0 else (en - 1) // 2) + gx
        sy = y - b // 2 + gy
        if goz in ("ac", "kiz", "end", "buyuk"):
            h = b + (1 if goz == "buyuk" else 0)
            if b >= 11:                                  # iri goz: yuvarlak, iki parlak
                cx_, cy_ = sx + en / 2 - .5, sy + h / 2 - .5
                T.duz(elips(cx_, cy_, en / 2 + .6, h / 2 + .4), renk_)
                T.duz(elips(cx_ - en * .16, cy_ - h * .20, en * .21, h * .17), BEYAZ)
                T.duz(elips(cx_ + en * .22, cy_ + h * .24, en * .11, h * .09), BEYAZ)
                if yanak:
                    T.duz(elips(sx + en / 2 + s * en * .75, sy + b * 1.12, b * .30, b * .14), YANAK)
                if goz in ("kiz", "end"):
                    yk = 1 if goz == "kiz" else -1
                    T.cizgi([(cx_ - en * .62, cy_ - h * .78 - yk * s * -en * .20), (cx_ + en * .62, cy_ - h * .78 + yk * s * -en * .20)], renk_, max(2, b // 7))
                continue
            T.nokta(sx, sy, renk_, en, h)
            if en >= 4:                                  # koseleri yuvarla
                T.nokta(sx - 1, sy + 1, renk_, en + 2, h - 2)
            pr = max(1, b // 4)
            if b >= 3:
                T.nokta(sx + (0 if en < 3 else 1) - (1 if en >= 4 else 0), sy + 1, BEYAZ, pr, pr + (1 if b >= 6 else 0))
            if b >= 7:
                T.nokta(sx + en - 1, sy + h - 3, BEYAZ, max(1, pr - 1))
            if goz in ("kiz", "end"):                    # kas
                yk = 1 if goz == "kiz" else -1
                for k in range(en + 2):
                    u = k if s < 0 else en + 1 - k
                    T.nokta(sx - 1 + k, sy - 2 - (b >= 6) + int(round(yk * (u - (en + 1) / 2) * .6)), renk_, 1, max(1, b // 4))
        elif goz == "kapali":                            # uyuyan
            T.nokta(sx - 1, sy + b // 2, renk_, 1)
            T.nokta(sx, sy + b // 2 + 1, renk_, en, max(1, b // 5))
            T.nokta(sx + en, sy + b // 2, renk_, 1)
        elif goz == "mutlu":                             # ^ ^
            for k in range(en + 2):
                T.nokta(sx - 1 + k, sy + int(round(abs(k - (en + 1) / 2) * .9)) + b // 4, renk_, 1, max(1, b // 4 + 1))
        elif goz == "x":
            n = max(3, en + (en % 2 == 0))
            for k in range(n):
                T.nokta(sx + k, sy + k + (b - n) // 2, renk_, 1, max(1, b // 5))
                T.nokta(sx + k, sy + n - 1 - k + (b - n) // 2, renk_, 1, max(1, b // 5))
        elif goz == "kirp":
            T.nokta(sx - 1, sy + b // 2, renk_, en + 2, max(1, b // 5))
        if yanak:
            T.nokta(sx + (-2 if s < 0 else en - 1) + s, sy + b + 1, YANAK, max(2, b // 2), max(1, b // 4))
    mx, my = x + gx, y + b // 2 + max(1, b // 3) + gy
    k = max(1, b // 5)
    if agiz in ("gul", "uz") and b >= 11:
        q = np.linspace(-1, 1, 9)
        yy = (1 - q ** 2) * b * .22 * (1 if agiz == "gul" else -1) + (0 if agiz == "gul" else b * .22)
        T.cizgi(np.stack([mx + q * b * .42, my + yy], 1), renk_, max(2, round(b * .12)))
    elif agiz == "gul":
        m = max(1, int(round(b * .45)))
        for i in range(-m, m + 1):
            T.nokta(mx + i, my + (0 if abs(i) == m else k), renk_, 1, k)
    elif agiz == "uz":
        m = max(1, int(round(b * .45)))
        for i in range(-m, m + 1):
            T.nokta(mx + i, my + (k if abs(i) == m else 0) + 1, renk_, 1, k)
    elif agiz == "duz":
        T.nokta(mx - max(1, b // 3), my + 1, renk_, 2 * max(1, b // 3) + 1, k)
    elif agiz == "o":
        r = max(1, b // 3)
        T.duz(elips(mx, my + r + 1, r + .4, r + .9), renk_ if b < 5 else AGIZ_IC, None if b < 5 else renk_)
    elif agiz == "ac":
        r = max(1.6, b * .55)
        e = elips(mx, my, r, r * 1.15)
        if e is not None:
            a = e.a.copy()
            a[:max(0, my - e.y)] = False
            e = e.ile(a)
            T.duz(e, AGIZ_IC if b >= 4 else renk_, renk_ if b >= 4 else None)
            if b >= 5:
                d = elips(mx, my + r * 1.15, r * .7, r * .55)
                T.duz(kesis(e, d), DIL)
    elif agiz == "dis":
        w = max(3, int(round(b * .8)))
        T.nokta(mx - w // 2 - 1, my, renk_, w + 2, k + 3)
        T.nokta(mx - w // 2, my + 1, BEYAZ, w, k + 1)
        for i in range(1, w, 2):
            T.nokta(mx - w // 2 + i, my + 1, renk_, 1, k + 1)


def altigen(r, aci=0.0, yuvarlak=.45, n=60, sx=1.0, sy=1.0):
    t = np.arange(n) / n * 2 * math.pi
    k = math.cos(math.pi / 6) / np.cos(t % (math.pi / 3) - math.pi / 6)
    rr = r * (k * (1 - yuvarlak) + yuvarlak * .95)
    p = np.stack([np.cos(t) * rr, np.sin(t) * rr], 1)
    return don(p, aci + math.pi / 6) * (sx, sy)


# ---------------------------------------------------------------- ilac
def ilac(T, x, y, r, aci=0.0, goz="ac", agiz="gul", bak=(0, 0), ez=(1, 1), t=0.0, i=0, gri=False, yanak=True, parlak=True):
    """Kahraman: altigen govde, uc kucuk atom (iki kulak, bir ayak)."""
    g, u = (GRI, GRI_UC) if gri else (ILAC, UC)
    m = np.array([x, y], float)
    ra = r * .40
    for k, a in enumerate((-math.pi * .80, -math.pi * .20, math.pi / 2)):
        s = aci + a + .10 * math.sin(6 * t + 2.1 * k + i)
        uz = r * (1.42 + .05 * math.sin(7 * t + k + i))
        p = m + np.array([math.cos(s) * uz * ez[0], math.sin(s) * uz * ez[1]])
        T.boya(serit([m, p], max(1, r * .17)), g, g=0, i=0)
        T.boya(elips(round(p[0]), round(p[1]), ra + .3), u, g=max(1, round(ra * .5)), i=max(1, round(ra * .25)), benek=0)
        if ra >= 3:
            T.nokta(int(round(p[0] - ra * .45)), int(round(p[1] - ra * .5)), u[4], max(1, round(ra * .3)))
    b = altigen(r, aci, sx=ez[0], sy=ez[1]) + m
    mb = cokgen(b)
    T.boya(mb, g, g=max(1, round(r * .20)), i=max(1, round(r * .11)), benek=max(1, round(r * .12)))
    if parlak and r >= 7:
        T.duz(kesis(mb, elips(x - r * .42 * ez[0], y - r * .55 * ez[1], r * .20, r * .10, -.5)), g[4])
    if r >= 5:
        yuz(T, x, y - r * .02, max(3, r * .40), goz, agiz, bak, yanak=yanak and not gri and r >= 9,
            renk_=SIYAH if not gri else renk("0c0e1e"))
    elif r >= 3:
        T.nokta(int(x) - 2, int(y) - 1, SIYAH, 1, 2)
        T.nokta(int(x) + 1, int(y) - 1, SIYAH, 1, 2)


def kapsul(T, x, y, r, aci=0.0, goz="ac", agiz="gul", bak=(0, 0), acik=0.0, t=0.0, yanak=True):
    """Hap: iki yarim kapsul. acik>0: yarimlar birbirinden ayrilir."""
    m = np.array([x, y], float)
    uz = r * .95
    yon = np.array([math.cos(aci), math.sin(aci)])
    a = np.linspace(-math.pi / 2, math.pi / 2, 14)
    uc = np.stack([np.cos(a) * r + uz, np.sin(a) * r], 1)
    yari = np.vstack([[0, -r], uc, [0, r]])
    for isa, rr in ((-1, KREM), (1, ILAC)):
        p = don(yari * (isa, 1), aci) + m + yon * isa * acik
        q = cokgen(p)
        T.boya(q, rr, g=max(1, round(r * .30)), i=max(1, round(r * .16)), benek=max(1, round(r * .12)))
        T.duz(kesis(q, cokgen(don(np.array([[r * .15, -r * .62], [uz * .95, -r * .62], [uz * .95, -r * .40], [r * .15, -r * .40]]) * (isa, 1), aci)
                              + m + yon * isa * acik)), rr[4])
        if acik > .5:                                    # acik agiz: ic karanlik
            e = elips(*(m + yon * isa * acik), r * .28, r * .92, aci)
            T.duz(e, rr[1] if isa > 0 else renk("a07c68"), rr[0])
    if acik <= .5 and r >= 5:
        yuz(T, x, y, max(3, r * .50), goz, agiz, bak, yanak=yanak and r >= 9)


# ---------------------------------------------------------------- kan
def alyuvar(T, x, y, r, aci=0.0, goz=None, agiz="gul", yan=.62, t=0.0, bak=(0, 0), koyu=0):
    """Alyuvar: ortasi cukur disk. koyu: arkada kalanlar icin golgeli renk."""
    rr = KAN if not koyu else renkler("2c0614", "6d0f28", "9c1c34", "b83440", "d65a58")
    m = elips(round(x), round(y), r, r * yan, aci)
    T.boya(m, rr, g=max(1, round(r * .18)), i=max(1, round(r * .10)), benek=max(1, round(r * .1)))
    if goz is None:
        c, s = math.cos(aci), math.sin(aci)
        ic = elips(round(x + .04 * r * c), round(y + .04 * r), r * .52, r * .52 * yan, aci)
        if ic is not None:
            T.bas(ic, ic.a, rr[1])
            T.bas(ic, ic.a & ~kay(ic.a, -1, -max(1, round(r * .08))), rr[3])
            T.bas(ic, ic.a & ~kay(ic.a, 1, max(1, round(r * .10))), rr[0] if r > 12 else rr[1])
    T.duz(kesis(m, elips(x - r * .50, y - r * yan * .52, r * .20, r * .09, aci - .4)), rr[4])
    if goz:
        yuz(T, x, y, max(3, r * .30), goz, agiz, bak)


# ---------------------------------------------------------------- seker
def seker(T, x, y, r, aci=0.0, goz="mutlu", agiz="gul", t=0.0, bak=(0, 0)):
    """Kup seker: on yuz + ust + yan."""
    m = np.array([x, y], float)
    d = r * .55
    on = np.array([[-r, -r * .78], [r * .72, -r * .78], [r * .72, r], [-r, r]])
    ust = np.array([[-r, -r * .78], [-r + d, -r * .78 - d], [r * .72 + d, -r * .78 - d], [r * .72, -r * .78]])
    yan = np.array([[r * .72, -r * .78], [r * .72 + d, -r * .78 - d], [r * .72 + d, r - d], [r * .72, r]])
    on, ust, yan = (don(p, aci) + m for p in (on, ust, yan))
    T.boya(cokgen(on, ust, yan), SEKER, g=0, i=0)
    T.duz(cokgen(yan), SEKER[1])
    T.duz(cokgen(ust), SEKER[3])
    q = cokgen(on)
    T.boya(q, (SEKER[0], renk("b9ebe0"), SEKER[2], SEKER[3], SEKER[3]), g=max(1, round(r * .18)), i=0, kontur=False)
    T.cizgi([on[0], on[1], on[2]], renk("9ad8d2"))
    for k, (u, v) in enumerate(((-.7, -.5), (.35, -.45), (-.75, .65), (.3, .7), (-.1, -.62))):
        p = don(np.array([[u * r, v * r]]), aci)[0] + m
        T.nokta(int(p[0]), int(p[1]), SEKER[1], 1)
    f = (int(t * 5 + x) % 9)
    if f < 3 and r >= 6:                                 # parilti
        px, py = int(x + r * .9), int(y - r * 1.25)
        T.nokta(px, py - 1, BEYAZ, 1, 3)
        T.nokta(px - 1, py, BEYAZ, 3, 1)
    yuz(T, x - r * .14, y + r * .02, max(3, r * .42), goz, agiz, bak, yanak=r >= 9)


# ---------------------------------------------------------------- davetsizler
def mikrop(T, x, y, r, t=0.0, goz="kiz", agiz="dis", i=0):
    n = 11
    a = np.arange(n * 6) / (n * 6) * 2 * math.pi
    d = 1 + .20 * np.maximum(0, np.cos(a * n)) ** 2 + .03 * np.sin(5 * t + 3 * a)
    p = np.stack([np.cos(a + .3 * math.sin(t + i)), np.sin(a + .3 * math.sin(t + i))], 1) * (r * d)[:, None]
    m = cokgen(p + (x, y))
    T.boya(m, MIKROP, g=max(1, round(r * .22)), i=max(1, round(r * .12)))
    for k in range(4):
        s = k * 1.9 + 1
        T.duz(kesis(m, elips(x + math.cos(s) * r * .68, y + math.sin(s) * r * .68, r * .13)), MIKROP[1])
    yuz(T, x, y, max(3, r * .42), goz, agiz)


def zehir(T, x, y, r, t=0.0, goz="kiz", agiz="dis"):
    p = egri([(0, -1.55), (.38, -.75), (.88, .05), (.72, .78), (0, 1.02), (-.72, .78), (-.88, .05), (-.38, -.75)], 8) * r
    p[:, 0] += .10 * r * np.sin(4 * t + p[:, 1] / r * 2)
    m = cokgen(p + (x, y))
    T.boya(m, ZEHIR, g=max(1, round(r * .24)), i=max(1, round(r * .13)))
    T.duz(kesis(m, elips(x - r * .42, y - r * .12, r * .12, r * .26, .3)), ZEHIR[4])
    yuz(T, x, y + r * .18, max(3, r * .42), goz, agiz)


# ---------------------------------------------------------------- sinir hucresi
def sinir_yollari(tohum, n=7, boy=2.4):
    """Uzantilarin birim govde yaricapina gore yollari (bir kez uretilir)."""
    z = np.random.default_rng(tohum)
    yol = []
    for i in range(n):
        a = 2 * math.pi * (i + z.uniform(-.22, .22)) / n + .3
        p, y = [np.array([math.cos(a), math.sin(a)]) * .7], a
        for _ in range(7):
            y += z.normal(0, .30)
            p.append(p[-1] + np.array([math.cos(y), math.sin(y)]) * boy * z.uniform(.8, 1.2) / 7)
        yol.append((np.array(p), .30))
        for s in (-1, 1):                                # her uzanti ikiye ayrilir
            q, w = [p[4 if s < 0 else 5]], y + s * z.uniform(.5, .9)
            for _ in range(4):
                w += z.normal(0, .25)
                q.append(q[-1] + np.array([math.cos(w), math.sin(w)]) * boy * .11)
            yol.append((np.array(q), .15))
    return yol


_YOL = {}


def sinir_hucresi(T, x, y, r, tohum=1, t=0.0, goz="kapali", agiz="gul", isik=0.0, bak=(0, 0), rr=SINIR, boy=2.4, n=7):
    """Beyin hucresi. isik: uzantilarinda gezen kivilcim miktari (0..1)."""
    k = (tohum, boy, n)
    if k not in _YOL:
        _YOL[k] = sinir_yollari(tohum, n, boy)
    m = np.array([x, y], float)
    s = []
    for j, (p, kal) in enumerate(_YOL[k]):
        q = p * r
        u = np.linspace(0, 1, len(q))[:, None]
        q = q + u * r * .10 * np.array([math.sin(1.3 * t + j), math.cos(1.1 * t + 2 * j)])
        s.append((q + m, kal * r))
    govde = elips(x, y, r * 1.02, r * .94)
    T.boya(birlestir(*[serit(q, k_, k_ * .35) for q, k_ in s], govde), rr, g=max(1, round(r * .12)), i=1, benek=0)
    T.boya(govde, rr, g=max(1, round(r * .26)), i=max(1, round(r * .14)), kontur=False)
    T.duz(elips(x - r * .45, y - r * .5, r * .20, r * .11, -.5), rr[4])
    if isik > 0:
        for j, (q, k_) in enumerate(s):
            if k_ < r * .2:
                continue
            u = (t * 1.1 + j * .37) % 1.6
            if u < 1:
                i_ = min(int(u * (len(q) - 1)), len(q) - 2)
                p = q[i_] + (q[i_ + 1] - q[i_]) * (u * (len(q) - 1) - i_)
                e = max(1, int(round(r * .16 * (1 + isik))))
                T.nokta(int(p[0]) - e // 2, int(p[1]) - e // 2, renk("fffbd0"), e)
    yuz(T, x, y + r * .05, max(3, r * .42), goz, agiz, bak, yanak=r >= 9, renk_=renk("0a1236"))


def uyku(T, x, y, t):
    """Z z z"""
    for k in range(3):
        u = (t * .55 + k / 3) % 1
        a = 3 + int(u * 3)
        px, py = int(x + 10 * u + 2 * math.sin(6 * u)), int(y - 22 * u)
        if u > .92:
            continue
        for d in ((1, 1), (0, 0)):
            c = renk("0a1236") if d[0] else renk("d8f2ff")
            T.nokta(px + d[0], py + d[1], c, a, 1)
            T.nokta(px + d[0], py + a - 1 + d[1], c, a, 1)
            for i in range(a):
                T.nokta(px + a - 1 - i + d[0], py + i + d[1], c, 1)


def yildizlar(T, x, y, r, t, n=4):
    """Kafasi donen kahramanin cevresindeki yildizlar."""
    for k in range(n):
        a = 5 * t + 2 * math.pi * k / n
        px, py = int(round(x + math.cos(a) * r)), int(round(y + math.sin(a) * r * .32))
        c = renk("ffe04a") if k % 2 else BEYAZ
        T.nokta(px - 1, py - 2, SIYAH, 3, 5)
        T.nokta(px - 2, py - 1, SIYAH, 5, 3)
        T.nokta(px, py - 1, c, 1, 3)
        T.nokta(px - 1, py, c, 3, 1)


def kalp(T, x, y, dolu=True, b=1):
    """Can gostergesi: 9x8 piksel."""
    s = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]
    a = np.array([[c == "#" for c in q] for q in s]).repeat(b, 0).repeat(b, 1)
    m = Maske(int(x), int(y), np.pad(a, 2))
    r = KAN if dolu else GRI
    T.boya(m, (SIYAH, r[1], r[2] if dolu else r[1], r[3] if dolu else r[1], r[4]), g=1, i=0, benek=0, kal=2 if b > 1 else 1)
    if dolu:
        T.nokta(int(x) + 2 + b, int(y) + 2 + b, r[4], b)


def patlama(T, x, y, u, r=10, n=8, c=("ffffff", "ffe98a"), tohum=0):
    """Carpma ani: disari acilan kisa cizgiler. u: 0..1"""
    if not 0 <= u < 1:
        return
    for k in range(n):
        a = 2 * math.pi * k / n + tohum
        r0, r1 = r * (.45 + .75 * u), r * (.75 + .85 * min(1, u * 1.6))
        if r0 >= r1:
            continue
        T.cizgi([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], renk(c[k % len(c)]))


def kabarcik(T, x, y, r, c=("bff3ff", "5fb8d8")):
    x, y = int(round(x)), int(round(y))
    if r < 1.2:
        T.nokta(x, y, renk(c[0]))
        return
    m = elips(x, y, r)
    ic = elips(x, y, r - 1)
    T.duz(kesis(m, ic, cikar=True), renk(c[1]))
    T.nokta(int(x - r * .5), int(y - r * .5), renk(c[0]), max(1, round(r * .3)))
