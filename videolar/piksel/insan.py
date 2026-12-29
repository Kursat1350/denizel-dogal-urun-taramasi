# -*- coding: utf-8 -*-
"""Onden gorunen kucuk insan: normal hali, rontgen hali, organlari ve odasi.

Karakterlerle ayni dil: yuvarlak bicim, buyuk kafa, ayni gozler. Dunya
koordinatinda cizilir; kamera yaklasinca ayni sekil daha ayrintili gorunur.
Organlarin yeri ve bicimi TEMSILIDIR (anlatim icin sadelestirildi).
"""
import math

import numpy as np

from karakter import (AGIZ_IC, BEYAZ, BEYIN, DIL, KAN, KREM, SIYAH, TEN, YANAK, yuz)
from motor import (BAYER8, BOY, EN, XX, YY, birlestir, cokgen, don, egri, elips, genis, kay, kesis,
                   renk, renkler, serit, sinir, yolda)

KIL = renkler("22100f", "4a2320", "7a3f2e", "a8623c", "dc9a58")           # sac
KAP = renkler("08303c", "12747c", "1fa79c", "55dcbc", "c4ffe8")          # kapsonlu
RON = renkler("5cc8ff", "0f1c4c", "172a66", "213a84", "3a66c4")
KEMIK = renkler("10205a", "3458a4", "4a74c0", "7aa4e4", "b4d4fc")
MIDE = renkler("4a1030", "b8405c", "ec7088", "ffa3a8", "ffdcd2")
BORU = renkler("4a1030", "a8506c", "d87f94", "f4aab2", "ffd9d4")
BAGIRSAK = renkler("4a1a30", "c0605c", "f09a7a", "ffc49c", "ffe6c8")
KALIN = renkler("3c1634", "8c3f5c", "b85e74", "d8848c", "f4b0ac")
CIGER = renkler("2e0a1c", "6e1c2c", "983038", "bc4c48", "e07c68")
AHS = renkler("24101c", "5c2c2c", "8a4a34", "b46c44", "dc9c60")

M = np.array([135.0, 262.0])                             # basin merkezi
AGIZ = np.array([135.0, 294.0])
EL = np.array([203.0, 322.0])                            # kaldirilmis elin yeri
BEYIN_M, BEYIN_O = np.array([135.0, 246.0]), 43.0


def ayna(p):
    """Sag yarinin noktalarindan (ustten alta) kapali simetrik cevre."""
    p = np.asarray(p, float)
    return np.vstack([p, p[::-1][1:-1] * (-1, 1)])


_BAS = egri(ayna([(0, -50), (25, -48), (46, -34), (57, -10), (58, 10), (51, 31), (37, 45), (19, 51), (0, 52)]), 6)
_GOVDE = egri(ayna([(0, 44), (18, 47), (34, 55), (43, 72), (47, 104), (50, 160), (51, 240), (0, 242)]), 6)
_ARKASAC = egri(ayna([(0, -62), (32, -59), (59, -40), (70, -8), (71, 20), (64, 42), (52, 50), (40, 44), (0, 40)]), 6)
_KUBBE = egri([(-63, 8), (-67, -14), (-56, -43), (-30, -61), (0, -66), (30, -61), (56, -43), (67, -14), (63, 8)], 6, False)


def _tutam(p, k=.16):
    """Percem: her tutam ucuna dogru hafif kavisle sivrilir."""
    p = np.asarray(p, float)
    r = [p[0]]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        d = b - a
        r += [a + d * .5 + np.array([-d[1], d[0]]) * k * (1 if i % 2 else -1) * (1 if d[0] < 0 else -1), b]
    return np.array(r)


_PERCEM = _tutam([(57, 8), (49, -14), (41, 0), (27, -24), (9, -3), (-3, -27), (-19, -8), (-28, -23), (-43, 1), (-50, -15), (-57, 8)])


# ---------------------------------------------------------------- beyin (onden)
def _kabarik(p, k=.17, n=6):
    """Noktalar arasini disari dogru sisirir: bulut gibi kenar."""
    p = np.asarray(p, float)
    r = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        d = b - a
        u = np.linspace(0, 1, n, endpoint=False)[:, None]
        r.append(a + d * u + np.array([d[1], -d[0]]) * k * 4 * u * (1 - u))
    return np.vstack(r)


_BEY = _kabarik(ayna([(0, -.86), (.27, -1.0), (.56, -.92), (.82, -.68), (1.0, -.34), (1.06, .02), (1.0, .36), (.78, .62), (.48, .76), (.20, .80), (0, .74)]))
_OLUK = [egri(p, 6, False) for p in (
    [(.27, -.99), (.22, -.80), (.38, -.68), (.34, -.50)], [(.56, -.91), (.54, -.74), (.68, -.62), (.62, -.44)],
    [(.82, -.67), (.80, -.52), (.92, -.40)], [(.04, -.60), (.18, -.56), (.20, -.38), (.36, -.30)], [(1.0, -.33), (.84, -.28), (.78, -.10), (.88, .02)],
    [(.50, -.30), (.60, -.22), (.58, -.06)], [(1.05, .03), (.92, .14), (.80, .12)], [(1.0, .36), (.84, .32), (.76, .44)], [(.78, .61), (.68, .50), (.54, .54)],
    [(.48, .75), (.44, .62)], [(.72, .22), (.66, .32)])]


def beyin(T, kam, t=0.0, m=BEYIN_M, o=BEYIN_O, rr=BEYIN, goz="ac", agiz="gul", bak=(0, 0), sap=True, sis=0.0):
    z = kam.z
    s = o * (1 + .014 * math.sin(3 * t) + sis)
    m = np.asarray(m, float)
    e = lambda p: kam.e(np.asarray(p, float) * s + m)
    kal = max(1, round(.9 * z))
    if sap:
        T.boya(serit(e([(0, .55), (0, .80), (0, 1.0)]), .13 * s * z, .10 * s * z), BEYIN if rr is BEYIN else rr, g=max(1, round(2 * z)), i=1)
        for k in (-1, 1):                                # beyincik
            b = elips(*e((k * .34, .72)), .34 * s * z, .22 * s * z, k * .25)
            T.boya(b, (rr[0], renk("a8486c"), renk("cc6a86"), renk("ee98a0"), rr[4]), g=max(1, round(2.4 * z)), i=1)
            for j in (-1, 0, 1):
                T.duz(kesis(b, serit(e(egri([(k * .06, .74 + j * .09), (k * .34, .80 + j * .10), (k * .64, .70 + j * .09)], 5, False)), .3)), renk("a8486c"))
    g = cokgen(e(_BEY))
    T.boya(g, rr, g=max(2, round(4.5 * z)), i=max(1, round(1.8 * z)), benek=max(2, round(3 * z)))
    for p in _OLUK:
        for k in (1, -1):
            q = e(p * (k, 1))
            T.duz(kesis(g, serit(q + (kal, kal), kal * .55 + .2)), rr[3])
            T.duz(kesis(g, serit(q, kal * .75, kal * .4)), rr[1] if z < 1.5 else rr[0])
    yar = egri([(0, -.88), (.02, -.70), (-.015, -.50), (.0, -.34)], 6, False)
    T.duz(kesis(g, serit(e(yar) + (kal, kal), kal * .8)), rr[3])
    T.duz(kesis(g, serit(e(yar), kal * 1.2, kal * .5)), rr[0])
    T.duz(kesis(g, elips(*e((-.55, -.62)), .16 * s * z, .07 * s * z, -.6)), rr[4])
    if goz:
        yuz(T, *e((0, .10)), .29 * s * z, goz, agiz, bak, acik=max(3, round(.30 * s * z)), yanak=True)
    return g


# ---------------------------------------------------------------- organlar
OMURGA = [(135, 312 + 11.5 * k) for k in range(20)]
MIDE_P = np.array([(136, 370), (146, 375), (157, 366), (171, 370), (178, 386), (173, 405), (157, 418), (136, 420), (121, 414), (120, 404), (132, 405),
                   (144, 400), (147, 390), (141, 381), (132, 377)], float)
MIDE_M = np.array([160.0, 392.0])
BOGAZ = egri([(135, 292), (135, 312), (134, 338), (134, 358), (139, 374)], 6, False)
KALP_M = np.array([123.0, 350.0])
BAGIR = egri([(122, 409), (109, 416), (110, 431), (132, 431), (157, 434), (162, 445), (148, 453), (122, 450), (109, 458), (114, 470), (138, 468), (159, 473), (160, 485),
              (142, 490), (118, 487), (112, 498), (128, 506)], 5, False)
KOLON = egri([(103, 512), (97, 482), (98, 446), (104, 425), (124, 421), (150, 424), (170, 426), (175, 446), (174, 480), (170, 500), (152, 514)], 6, False)
CIGER_P = np.array([(96, 372), (112, 364), (134, 366), (146, 374), (134, 384), (120, 398), (102, 406), (94, 394)], float)
DAMAR1 = egri([(114, 470), (103, 456), (100, 432), (104, 408), (110, 384), (116, 366), (122, 354)], 6, False)     # bagirsak -> kalp
DAMAR2 = egri([(124, 344), (120, 326), (121, 308), (117, 292), (120, 278)], 6, False)                              # kalp -> beyin
DAMAR3 = [egri(p, 6, False) for p in ([(120, 278), (106, 276), (92, 266), (85, 250)], [(120, 278), (138, 283), (160, 278), (178, 266), (185, 250)])]
YOL = np.vstack([DAMAR1, [KALP_M], DAMAR2, DAMAR3[1]])


def damar_ciz(T, kam, p, r, t, rr=KAN, hiz=26, akis=True):
    """Icinden acik renkli noktalar akan kirmizi damar."""
    z = kam.z
    T.boya(serit(kam.e(p), r * z), rr, g=max(1, round(r * z * .5)), i=1, benek=0)
    if akis:
        d = np.hypot(*np.diff(p, axis=0).T).sum()
        n = max(2, int(d / 8))
        for k in range(n):
            q, _ = yolda(p, (k / n + t * hiz / d) % 1)
            x, y = kam.n(*q)
            e = max(1, round(r * z * .5))
            T.nokta(x - e // 2, y - e // 2, rr[4], e)


def kemik(T, kam, a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    v = (b - a) / np.hypot(*(b - a))
    n = np.array([-v[1], v[0]])
    z = kam.z
    uc = [elips(*kam.e(p + n * s * r * .9), r * 1.05 * z) for p in (a, b) for s in (-1, 1)]
    T.boya(birlestir(serit(kam.e([a, b]), r * .85 * z), *uc), KEMIK, g=1, i=1, benek=0, kontur=False)


def iskelet(T, kam, kolu):
    z = kam.z
    for k in range(5):                                   # kaburgalar
        y = 336 + k * 12.5
        g = (30, 35, 38, 39, 37)[k]
        for s in (-1, 1):
            p = egri([(135 + s * 4, y), (135 + s * g * .6, y - 3), (135 + s * g, y + 6), (135 + s * g * .84, y + 14), (135 + s * g * .42, y + 15)], 6, False)
            T.boya(serit(kam.e(p), 2.0 * z, 1.4 * z), KEMIK, g=1, i=0, kontur=False, benek=0)
    for x, y in OMURGA:
        T.boya(cokgen(kam.e([(x - 5, y), (x + 5, y), (x + 4, y + 8), (x - 4, y + 8)])), KEMIK, g=1, i=1, benek=0, kontur=False)
        T.boya(cokgen(kam.e([(x - 8, y + 3), (x + 8, y + 3), (x + 5, y + 6), (x - 5, y + 6)])), KEMIK, g=0, i=0, kontur=False)
    for s in (-1, 1):
        T.boya(serit(kam.e([(135 + s * 6, 327), (135 + s * 36, 328)]), 2.0 * z), KEMIK, g=1, i=0, kontur=False, benek=0)
    for a, b in kolu:
        kemik(T, kam, a, b, 2.6)


def kalp_organ(T, kam, t, yuzlu=True):
    v = 1 + .12 * max(0, math.sin(7.4 * t)) ** 3
    p = egri([(0, -.55), (.55, -.92), (1.02, -.42), (.78, .32), (0, 1.02), (-.78, .32), (-1.02, -.42), (-.55, -.92)], 6) * 14 * v
    T.boya(cokgen(kam.e(p + KALP_M)), KAN, g=max(2, round(3 * kam.z)), i=max(1, round(1.4 * kam.z)))
    if yuzlu:
        yuz(T, *kam.e(KALP_M + (0, -1)), max(3, 5 * kam.z), "mutlu", "gul")


def mide_organ(T, kam, t, goz="ac", agiz="gul"):
    z = kam.z
    p = MIDE_P + np.stack([.7 * np.sin(2.5 * t + MIDE_P[:, 1] / 9), .7 * np.cos(2 * t + MIDE_P[:, 0] / 9)], 1)
    m = cokgen(kam.e(egri(p, 6)))
    T.boya(m, MIDE, g=max(2, round(4.5 * z)), i=max(1, round(1.8 * z)), benek=max(2, round(2 * z)))
    T.duz(kesis(m, elips(*kam.e((157, 374)), 6 * z, 2 * z, .2)), MIDE[4])
    if goz:
        yuz(T, *kam.e(MIDE_M), 6.5 * z, goz, agiz, yanak=True)


def mide_acik(T, kam, t, u=1.0, ici=None):
    """On duvari kesilmis mide: icinde asit. ici(maske): mideye cizilecekler."""
    z = kam.z
    p = MIDE_P + np.stack([.7 * np.sin(2.5 * t + MIDE_P[:, 1] / 9), .7 * np.cos(2 * t + MIDE_P[:, 0] / 9)], 1)
    m = cokgen(kam.e(egri(p, 6)))
    if m is None:
        return
    ic = m.ile(~genis(~m.a, max(2, round(4.0 * z)), kose=False))
    es = np.zeros((BOY, EN), bool)
    y0, x0 = max(0, m.y), max(0, m.x)
    a = ic.a[y0 - m.y:BOY - m.y, x0 - m.x:EN - m.x]
    es[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    es &= BAYER8[:BOY, :EN] < u
    eski, T.kirp = T.kirp, es
    T.px[es] = renk("4a0f2c")
    for k in range(5):                                   # mide duvarinin kivrimlari
        q = egri([(140 + 9 * k, 370 + 2 * k), (146 + 7 * k, 384 + 3 * k), (140 + 7 * k, 400 + 2 * k), (128 + 8 * k, 412 + 2 * k)], 5, False)
        T.duz(serit(kam.e(q), 1.5 * z), renk("681a3a"))
        T.duz(serit(kam.e(q + (-.6, -.6)), .5 * z), renk("8c2c4c"))
    yu = kam.e((0, 394))[1] + 2.2 * np.sin(XX / 11 + 3.2 * t) + 1.2 * np.sin(XX / 5 - 4.1 * t)
    asit = es & (YY > yu)
    T.px[asit] = renk("a4c430")
    T.px[asit & (YY > yu + 14) & (BAYER8[:BOY, :EN] < np.clip((YY - yu - 14) / 46, 0, .9))] = renk("7ca020")
    T.px[asit & (YY < yu + 2.4)] = renk("f0ff9c")
    for k in range(12):                                  # kabarciklar
        f = (t * (.35 + .05 * (k % 4)) + k * .37) % 1
        x, y = kam.e((124 + (k * 37) % 50, 416 - 24 * f))
        r = 1.4 + (k % 3)
        if y > kam.e((0, 394))[1] + 3:
            T.duz(kesis(elips(x + 2 * math.sin(5 * t + k), y, r + 1), elips(x + 2 * math.sin(5 * t + k), y, r), cikar=True), renk("e4ff80"))
    if ici:
        ici()
    T.kirp = eski
    kn = ic.ile(genis(ic.a, 1) & ~ic.a)
    b = kn.a & (BAYER8[(kn.y + 8) % 8:, (kn.x + 8) % 8:][:kn.a.shape[0], :kn.a.shape[1]] < u)
    T.bas(kn, b, MIDE[0])


def bagirsak_organ(T, kam, t):
    z = kam.z
    T.boya(serit(kam.e(KOLON), 7.4 * z), KALIN, g=max(1, round(3 * z)), i=max(1, round(1.2 * z)))
    for k in range(3, len(KOLON) - 1, 3):
        q, r = KOLON[k], KOLON[k + 1] - KOLON[k]
        n = np.array([-r[1], r[0]]) / (np.hypot(*r) + 1e-9) * 6
        T.cizgi(kam.e([q - n, q + n]), KALIN[1])
    p = BAGIR + np.stack([.6 * np.sin(2 * t + BAGIR[:, 1] / 6), .6 * np.cos(2.3 * t + BAGIR[:, 0] / 8)], 1)
    T.boya(serit(kam.e(p), 6.0 * z), BAGIRSAK, g=max(1, round(2.4 * z)), i=max(1, round(1.3 * z)))
    for k in range(4, len(p) - 1, 3):
        q, r = p[k], p[k + 1] - p[k]
        n = np.array([-r[1], r[0]]) / (np.hypot(*r) + 1e-9) * 5
        T.cizgi(kam.e([q - n * .2, q + n]), BAGIRSAK[1])


# ---------------------------------------------------------------- insan
def _kollar(el, nef):
    """el: 0 sag el masada, 1 havada. (sol kol, sag kol) yollari."""
    sol = np.array([(98, 334 + nef), (84, 372 + nef), (92, 414), (112, 430)], float)
    a = np.array([(172, 334 + nef), (187, 372 + nef), (178, 414), (158, 430)], float)
    b = np.array([(172, 334 + nef), (194, 366 + nef), (207, 350), EL + (0, 6)], float)
    return sol, a + (b - a) * el


def _el(T, kam, p, rr, yon=1, acik=0.0):
    """Yumuk/acik kucuk el."""
    z = kam.z
    ps = [elips(*kam.e(p), 8.5 * z, 8 * z)]
    for k, a in enumerate((-2.3, -1.65, -1.0)):
        ps.append(elips(*kam.e(p + np.array([math.cos(a), math.sin(a)]) * (6 + 3.5 * acik)), 3.4 * z))
    ps.append(elips(*kam.e(p + np.array([-yon * (7 + 2 * acik), -1])), 3.2 * z))
    T.boya(birlestir(*ps), rr, g=max(1, round(2.4 * z)), i=max(1, round(1.2 * z)))


def insan(T, kam, t=0.0, goz="ac", agiz="gul", agzi=0.0, bak=(0, 0), el=1.0, rontgen=False, organ=True, beyin_=None, mide_=None):
    """agzi: 0 kapali .. 1 kocaman acik. el: 1 sag el havada."""
    z = kam.z
    nef = .8 * math.sin(2.0 * t)
    b = kam.e(_BAS + M + (0, nef))
    g = kam.e(_GOVDE + M + (0, nef))
    boyun = serit(kam.e([(135, 300), (135, 322 + nef)]), 13 * z)
    solk, sagk = _kollar(el, nef)
    kollar = [egri(p, 6, False) for p in (solk, sagk)]
    if rontgen:
        km = [serit(kam.e(p), np.linspace(12.5, 9.5, len(p)) * z) for p in kollar]
        for m in km + [cokgen(g), boyun, cokgen(b)]:
            T.duz(m, RON[2], RON[0], kal=2)
        for m in km + [cokgen(g), cokgen(b)]:
            T.boya(m, (RON[2], RON[1], RON[2], RON[3], RON[4]), g=max(4, round(7 * z)), i=max(2, round(2.5 * z)), kontur=False, benek=4)
        T.duz(boyun, RON[2])
        for p in (solk[-1], sagk[-1]):
            _el(T, kam, p, (RON[0], RON[1], RON[2], RON[3], RON[4]), 1 if p is solk[-1] else -1)
        if organ:
            _organlar(T, kam, t, nef, solk, sagk, b, agzi, beyin_ or {}, mide_ or {})
        return
    T.boya(cokgen(kam.e(_ARKASAC + M + (0, nef))), (KIL[0], KIL[0], KIL[1], KIL[2], KIL[3]), g=max(3, round(5 * z)), i=max(1, round(1.4 * z)))
    T.boya(elips(*kam.e((135, 318 + nef)), 33 * z, 12 * z), (KAP[0], KAP[0], KAP[1], KAP[2], KAP[3]), g=2, i=1)
    T.boya(boyun, TEN, g=max(3, round(6 * z)), i=0)
    gm = cokgen(g)
    T.boya(gm, KAP, g=max(3, round(7 * z)), i=max(1, round(2 * z)), benek=4)
    ya = cokgen(kam.e(egri([(113, 312 + nef), (124, 324 + nef), (135, 327 + nef), (146, 324 + nef), (157, 312 + nef), (150, 306), (120, 306)], 5)))
    T.duz(kesis(ya, gm), TEN[1])
    T.boya(serit(kam.e(egri([(108, 310 + nef), (119, 325 + nef), (135, 330 + nef), (151, 325 + nef), (162, 310 + nef)], 6, False)), 3.4 * z), KAP, g=1, i=1)
    for s in (-1, 1):                                    # kapson ipleri
        p = egri([(135 + s * 9, 330 + nef), (135 + s * 11, 342 + nef), (135 + s * (9 + .6 * math.sin(2 * t)), 354 + nef)], 5, False)
        T.duz(serit(kam.e(p), .8 * z), BEYAZ, KAP[0])
        T.duz(elips(*kam.e(p[-1]), 1.8 * z), KREM[2], KAP[0])
    cep = cokgen(kam.e([(108, 402), (162, 402), (171, 438), (99, 438)]))
    T.boya(cep, KAP, g=max(2, round(3 * z)), i=1)
    k1 = np.array([(0, -.45), (.5, -.85), (.95, -.3), (.6, .4), (0, 1), (-.6, .4), (-.95, -.3), (-.5, -.85)]) * 8 + (135, 376 + nef)
    T.boya(cokgen(kam.e(egri(k1, 5))), (KAP[0], KAP[3], KAP[4], BEYAZ, BEYAZ), g=max(1, round(1.6 * z)), i=1)
    for p, y in ((kollar[0], 1), (kollar[1], -1)):
        n = len(p)
        T.boya(serit(kam.e(p[:n - 3]), np.linspace(13, 11, n - 3) * z), KAP, g=max(2, round(4.5 * z)), i=max(1, round(1.8 * z)))
        T.boya(serit(kam.e(p[n - 6:n - 3]), 11.4 * z), (KAP[0], KAP[2], KAP[3], KAP[4], KAP[4]), g=max(1, round(3 * z)), i=1)
        _el(T, kam, p[-1], TEN, y, acik=el if y < 0 else 0)
    # -- bas
    for s in (-1, 1):
        kl = elips(*kam.e((135 + s * 58, 272 + nef)), 8 * z, 10 * z)
        T.boya(kl, TEN, g=max(1, round(2 * z)), i=1)
        T.duz(elips(*kam.e((135 + s * 59, 273 + nef)), 4 * z, 5.4 * z), TEN[1])
    bm = cokgen(b)
    T.boya(bm, TEN, g=max(3, round(6 * z)), i=max(1, round(2 * z)), benek=4)
    percem = np.vstack([_KUBBE, _PERCEM]) + M + (0, nef)
    pm = cokgen(kam.e(percem))
    T.duz(kesis(kesis(pm.ile(kay(pm.a, 0, max(2, round(4 * z)))), bm), pm, cikar=True), TEN[1])      # percemin golgesi
    for s in (-1, 1):                                    # yanaklar
        y = elips(*kam.e((135 + s * 38, 288 + nef)), 9 * z, 5 * z)
        T.duz(kesis(y, bm), renk("ff9c84"))
        T.benekle(kesis(y, bm), YANAK, .5)
    ex, ey = kam.e((135, 273 + nef))
    yuz(T, ex, ey, 16 * z, goz, "", bak, acik=round(24 * z), renk_=SIYAH)
    T.nokta(int(ex) - max(1, round(z)), int(ey + 10 * z), TEN[1], max(2, round(3 * z)), max(1, round(1.5 * z)))
    if agzi > .05:
        a = elips(*kam.e(AGIZ + (0, nef + 1.5 * agzi)), (7 + 7 * agzi) * z, (2 + 11 * agzi) * z)
        T.duz(a, AGIZ_IC, SIYAH)
        T.duz(kesis(a, elips(*kam.e(AGIZ + (0, nef + 11 * agzi + 2)), 9 * z, 6.5 * z)), DIL)
        T.duz(kesis(a, cokgen(kam.e([(125, 280 + nef), (145, 280 + nef), (145, 287 + nef - 2 * agzi + 1), (125, 287 + nef - 2 * agzi + 1)]))), BEYAZ)
    else:
        q = {"gul": [(127, 291), (131, 295), (139, 295), (143, 291)], "duz": [(129, 294), (141, 294)], "uz": [(128, 297), (132, 293), (138, 293), (142, 297)]}[agiz]
        T.cizgi(kam.e(np.array(q, float) + (0, nef)), SIYAH, max(1, round(1.8 * z)))
    # -- sac
    T.boya(pm, KIL, g=max(3, round(5 * z)), i=max(1, round(2 * z)), benek=3)
    for a, c in (((-6, -60), (-14, -30)), ((4, -61), (12, -31)), ((-24, -56), (-36, -28)), ((22, -57), (35, -28)), ((-42, -46), (-54, -20)), ((42, -46), (54, -20))):
        T.cizgi(kam.e(np.array([a, c], float) + M + (0, nef)), KIL[1])
    for p in ([(-50, -31), (-40, -42), (-27, -48)], [(-20, -50), (-8, -53)], [(20, -50), (32, -46)]):          # sac parlagi
        T.duz(kesis(serit(kam.e(np.array(p, float) + M + (0, nef)), 2.6 * z), pm), KIL[3])
        T.duz(kesis(serit(kam.e(np.array(p, float) + M + (-1, nef - 1)), 1.0 * z), pm), KIL[4])
    for s in (-1, 1):                                    # yan tutamlar
        p = egri([(s * 61, -8), (s * 64, 12), (s * 61, 30), (s * 55, 41)], 5, False) + M + (0, nef)
        T.boya(serit(kam.e(p), 6.5 * z, 1.4 * z), KIL, g=max(1, round(2.4 * z)), i=1)


def _organlar(T, kam, t, nef, solk, sagk, bas, agzi, beyin_, mide_):
    mide_ = dict(mide_)
    acik = mide_.pop('acik', None)
    z = kam.z
    kaf = egri(ayna([(0, -58), (28, -54), (50, -34), (53, -4), (44, 24), (20, 33), (0, 34)]), 6) + BEYIN_M + (0, 6 + nef)
    T.duz(cokgen(kam.e(kaf)), renk("0a1338"), KEMIK[2], kal=max(1, round(1.6 * z)))
    iskelet(T, kam, [(solk[0], solk[1] + (0, 2)), (solk[1] + (1, 9), solk[2] + (4, 4)), (sagk[0], sagk[1] + (0, 2)), (sagk[1] + (1, 0), sagk[2] + (0, 0))])
    T.boya(cokgen(kam.e(egri(CIGER_P, 6))), CIGER, g=max(2, round(4 * z)), i=max(1, round(1.6 * z)))
    bagirsak_organ(T, kam, t)
    T.boya(serit(kam.e(BOGAZ), 5.4 * z), BORU, g=max(1, round(2 * z)), i=1, benek=0)
    T.duz(serit(kam.e(BOGAZ), 2.4 * z), BORU[0])
    mide_organ(T, kam, t, **mide_)
    if acik:
        mide_acik(T, kam, t, **acik)
    damar_ciz(T, kam, DAMAR1, 2.8, t)
    damar_ciz(T, kam, DAMAR2, 2.8, t)
    kalp_organ(T, kam, t)
    beyin(T, kam, t, m=BEYIN_M + (0, nef), **beyin_)
    for d in DAMAR3:
        damar_ciz(T, kam, d + (0, nef), 2.0, t, hiz=18)
    T.boya(serit(kam.e(BOGAZ[:9]), 5.4 * z), BORU, g=max(1, round(2 * z)), i=1, benek=0)
    T.duz(serit(kam.e(BOGAZ[:10]), 2.4 * z), BORU[0])
    a = elips(*kam.e(AGIZ + (0, nef + 1.5 * agzi)), (9 + 5 * agzi) * z, (4 + 8 * agzi) * z)
    T.boya(a, (BORU[0], BORU[1], BORU[2], BORU[3], BORU[4]), g=1, i=1, benek=0)
    T.duz(elips(*kam.e(AGIZ + (0, nef + 1.5 * agzi)), (7 + 5 * agzi) * z, (2 + 8 * agzi) * z), BORU[0])


# ---------------------------------------------------------------- oda
_YILDIZ = [(16, 178), (30, 190), (50, 176), (24, 214), (58, 200), (44, 226), (18, 236), (60, 232)]


def oda(T, kam, t=0.0, karanlik=0.0):
    """Gece odasi: duvar kagidi, pencere, raf, lamba."""
    T.gecis([(0, renk("170f38")), (150, renk("2a1a58")), (320, renk("4a2a78")), (430, renk("6a3a86")), (480, renk("6a3a86"))])
    z = kam.z
    e = lambda p: cokgen(kam.e(p))
    c1 = renk("3c2470")
    for i in range(-1, 9):                               # duvar kagidi
        for j in range(-2, 16):
            x, y = kam.n(18 + 34 * i + 17 * (j % 2), 30 + 30 * j)
            T.nokta(x, y - 2, c1, 1, 5)
            T.nokta(x - 2, y, c1, 5, 1)
    isik = np.hypot(XX - (kam.e((233, 330))[0]), (YY - kam.e((233, 330))[1]) * 1.1) / z     # lamba isigi
    for r, c in ((92, "7a4688"), (64, "a86484"), (40, "d88c7c")):
        T.px[(isik < r) & (BAYER8[:BOY, :EN] < np.clip((r - isik) / 34, 0, .75))] = renk(c)
    # pencere
    cam = [(10, 166), (68, 166), (68, 250), (10, 250)]
    T.duz(e(cam), renk("10245c"), renk("e8dcf8"), kal=max(2, round(3 * z)))
    T.duz(kesis(e(cam), elips(*kam.e((30, 262)), 34 * z, 26 * z)), renk("1a3478"))
    for i, (x, y) in enumerate(_YILDIZ):
        if (t * .8 + i * .37) % 1.5 > .2:
            T.nokta(*kam.n(x, y), renk("f8f4d0"), 1 + (i % 3 == 0))
    T.duz(elips(*kam.e((50, 190)), 10 * z), renk("fff2c0"))
    T.duz(elips(*kam.e((54, 187)), 8.6 * z), renk("10245c"))
    T.duz(e([(38, 166), (40, 166), (40, 250), (38, 250)]), renk("e8dcf8"))
    T.duz(e([(10, 208), (68, 208), (68, 210), (10, 210)]), renk("e8dcf8"))
    T.boya(e([(4, 252), (74, 252), (74, 259), (4, 259)]), renkler("2a1a50", "a898d0", "e8dcf8", "ffffff", "ffffff"), g=2, i=1)
    for s in (-1, 1):                                    # perdeler
        x = 39 + s * 34
        p = egri([(x - s * 16, 158), (x - s * 10, 182), (x - s * 3, 208), (x - s * 2, 228), (x + s * 7, 230), (x + s * 7, 158)], 5)
        T.boya(cokgen(kam.e(p)), renkler("3a1030", "a03060", "d0507c", "f07c98", "ffb4bc"), g=max(2, round(3 * z)), i=1)
    T.boya(serit(kam.e([(0, 158), (80, 158)]), 1.8 * z), AHS, g=1, i=1)
    # raf
    T.boya(e([(206, 244), (274, 244), (274, 250), (206, 250)]), AHS, g=2, i=1)
    for x, w, h, c in ((212, 7, 26, ("5a1a3a", "c04060", "e8687c")), (220, 6, 30, ("123a5a", "2a7ab0", "54b4e0")), (227, 8, 23, ("4a3a10", "c09030", "f0c850"))):
        T.boya(e([(x, 244 - h), (x + w, 244 - h), (x + w, 243), (x, 243)]), renkler(c[0], c[1], c[2], "ffffff", "ffffff"), g=1, i=0)
        T.duz(e([(x + 1, 244 - h + 5), (x + w - 1, 244 - h + 5), (x + w - 1, 244 - h + 7), (x + 1, 244 - h + 7)]), renk("fff4d8"))
    for k, a in enumerate((-2.6, -2.1, -1.57, -1.0, -.5)):                                             # saksi bitkisi
        p = egri([(251, 226), (251 + 9 * math.cos(a), 226 + 11 * math.sin(a)), (251 + 17 * math.cos(a) + .8 * math.sin(t + k), 226 + 17 * math.sin(a) + 4)], 5, False)
        T.boya(serit(kam.e(p), [1.5 * z] * 4 + [3.6 * z] * 4 + [2 * z] * (len(p) - 8)), renkler("0e3428", "208048", "44b45c", "8ce07c", "d0ffb0"), g=1, i=1)
    T.boya(e([(243, 227), (259, 227), (257, 243), (245, 243)]), renkler("4a1c1c", "b45038", "e07c4c", "ffa870", "ffd4a0"), g=max(1, round(2 * z)), i=1)


def masa(T, kam, t=0.0):
    z = kam.z
    e = lambda p: cokgen(kam.e(p))
    # lamba
    T.boya(serit(kam.e([(233, 344), (233, 428)]), 2.2 * z), renkler("24101c", "7a5a30", "c89848", "ffd880", "fff4c0"), g=1, i=1)
    T.boya(e(egri([(216, 432), (218, 427), (233, 425), (248, 427), (250, 432)], 4, False)), renkler("24101c", "7a5a30", "c89848", "ffd880", "fff4c0"), g=1, i=1)
    T.boya(e([(220, 308), (246, 308), (258, 346), (208, 346)]), renkler("5a2a1c", "f0a040", "ffd070", "fff0b0", "ffffff"), g=max(2, round(4 * z)), i=max(1, round(2 * z)))
    # masa
    T.boya(e([(-60, 431), (330, 431), (330, 443), (-60, 443)]), AHS, g=2, i=2, benek=0)
    T.boya(e([(-60, 444), (330, 444), (330, 620), (-60, 620)]), (AHS[0], AHS[0], AHS[1], AHS[2], AHS[3]), g=0, i=2)
    for k in range(5):
        y = 452 + 9 * k
        T.cizgi(kam.e([(-40 + 23 * k, y), (60 + 31 * k, y)]), AHS[0])
        T.cizgi(kam.e([(110 + 17 * k, y + 3), (190 + 21 * k, y + 3)]), AHS[0])
    # su bardagi
    bd = [(28, 392), (54, 392), (51, 434), (31, 434)]
    m = e(bd)
    T.duz(m, renk("8fb8e8"), renk("e4f6ff"))
    T.duz(kesis(m, e([(20, 404 + .6 * math.sin(3 * t)), (60, 404 - .6 * math.sin(3 * t)), (60, 436), (20, 436)])), renk("3f8fe0"))
    T.duz(e([(31, 394), (34, 394), (35, 430), (33, 430)]), renk("e4f6ff"))
    T.duz(e([(30, 403), (53, 403), (53, 405), (30, 405)]), renk("9ad8ff"))
    # hap kutusu
    T.boya(e([(190, 402), (214, 402), (214, 434), (190, 434)]), renkler("5a2008", "d0601c", "f48c30", "ffbc60", "fff0c0"), g=max(2, round(4 * z)), i=max(1, round(2 * z)))
    T.boya(e([(187, 393), (217, 393), (217, 402), (187, 402)]), KREM, g=2, i=1)
    T.duz(e([(191, 411), (213, 411), (213, 426), (191, 426)]), KREM[3])
    T.duz(e([(200, 413), (204, 413), (204, 424), (200, 424)]), renk("e04848"))
    T.duz(e([(197, 416), (207, 416), (207, 421), (197, 421)]), renk("e04848"))


def rontgen_zemin(T, kam, t):
    T.px[:] = renk("0a1236")
    T.gecis([(0, renk("0a1030")), (240, renk("0e1a48")), (480, renk("0a1236"))])
    a = 24 * kam.z
    for k in range(int(-kam.ox % a) - int(a), EN, max(8, int(a))):
        T.px[::2, max(0, k):k + 1] = renk("1a2c6c") if k >= 0 else T.px[::2, max(0, k):k + 1]
    for k in range(int(kam.oy % a), BOY, max(8, int(a))):
        T.px[k:k + 1, ::2] = renk("1a2c6c")
