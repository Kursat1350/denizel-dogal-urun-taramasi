# -*- coding: utf-8 -*-
"""Kan-beyin bariyeri videosunun sahneleri.

Her sahne bir islev: islev(T, t, s) -> T'ye t anini cizer (s: sahnenin suresi).
Yazilar ve sureler kan-beyin-bariyeri.json'da; burada yalnizca hareket var.
"""
import json
import math
import os

import numpy as np

import arac

from damar import *                                      # noqa: F401,F403  (sahneler ayni dunyayi kullanir)
from insan import *                                      # noqa: F401,F403
from karakter import *                                   # noqa: F401,F403
from motor import *                                      # noqa: F401,F403

BEYAZ_, SARI, CAM = renk("fffdf0"), renk("ffe04a"), renk("8ff0ff")
VURGU = {"ilac": renk("ffb347"), "beyin": renk("8ccffa"), "kan": renk("ff7a6e"), "duvar": renk("ffc498"), "kapi": renk("7cf09c"),
         "seker": renk("b8fff0"), "pompa": renk("c99bff"), "zehir": renk("d59bff"), "mikrop": renk("b5e858"), "tumor": renk("ff7aa0"), "at": renk("ffc46a"),
         "sari": SARI, "arac": renk("8ff0ff")}


def isaret(T, metin, x, y, hx, hy, u, renk_=BEYAZ_, hiza="orta"):
    """Bir seyin adini gosteren ince cizgi: ucunda kucuk kare (u: 0..1 acilir)."""
    if u <= 0:
        return
    w = harf_genislik(metin)
    sol, sag = (x - w / 2, x + w / 2) if hiza == "orta" else (x, x + w)
    bx = min(max(hx, sol + 2), sag - 2)
    by = y + 11 if hy > y else y - 3
    v = hizli(u, 0, .6)
    ex, ey = bx + (hx - bx) * v, by + (hy - by) * v
    T.cizgi([(bx, by), (ex, ey)], renk_, 1, kontur=SIYAH)
    T.nokta(int(round(ex)) - 2, int(round(ey)) - 2, SIYAH, 5)
    T.nokta(int(round(ex)) - 1, int(round(ey)) - 1, renk_, 3)
    T.yazi(metin, sol, y, renk_, hiza="sol", say=int(u * 3 * len(metin)) if u < .34 else None)


def harf_genislik(m):
    import harf
    return harf.genislik(m)


# ================================================================ 1. acilis
def acilis(T, t, s):
    kam = Kam(*ara(t, [(3.4, (135, 240, 1.0)), (s, (135, 262, 1.12))]))
    x = yum(t, 1.15, 1.95)
    agz = yum(t, .95, 1.35) * (1 - yum(t, 1.93, 2.08))
    if t < 1.15:
        hap, aci, r = np.array([203, 306 - 3 * abs(math.sin(5.5 * t))]), -.5 + .12 * math.sin(5.5 * t), 10
        bak, goz = (3, 2), "ac"
    else:
        hap = np.array([karis(203, 135, x), karis(306, 293, x) - 100 * 4 * x * (1 - x)])
        aci, r = -.5 - 2 * math.pi * x, karis(10, 8, x)
        bak, goz = ((hap[0] - 135) / 22, (hap[1] - 268) / 18), "ac"
    if 1.9 < t < 2.75:
        goz = "mutlu"
    if t >= 2.75:
        bak = (0, 0)
    el = 1 - yum(t, 1.35, 2.1)
    oda(T, kam, t)
    insan(T, kam, t, goz=goz, agzi=agz, bak=bak, el=el)
    masa(T, kam, t)
    if t < 1.93:
        for k in range(3):                               # hareket izi
            u = x - .05 * (k + 1)
            if 0 < u < 1 and t > 1.15:
                T.nokta(*kam.n(karis(203, 135, u), karis(306, 293, u) - 400 * u * (1 - u)), BEYAZ_, 3 - k)
        kapsul(T, *kam.e(hap), r * kam.z, aci, "mutlu" if t < 1.2 else "ac", "ac", t=t)
    if t > 2.25:                                         # rontgen perdesi yukaridan iner
        ys = int(karis(158, 492, yum(t, 2.25, 3.35)))
        R = Tuval()
        rontgen_zemin(R, kam, t)
        insan(R, kam, t, rontgen=True, el=el, beyin_=dict(goz="ac", agiz="gul"))
        _hap_icte(R, kam, t, 0.0)
        ust = 158 if t < 2.6 else int(karis(158, 0, yum(t, 2.6, 3.1)))
        T.px[ust:ys] = R.px[ust:ys]
        if ust > 0:
            T.px[ust - 1:ust] = CAM
        if ys < BOY:
            T.px[max(0, ys - 9):ys][BAYER[max(0, ys - 9):ys, :EN] < .35] = renk("3fb8ff")
            T.px[ys:ys + 2] = BEYAZ_
            T.px[ys + 2:ys + 3] = CAM


def hap_yolu(u):
    """0: agiz, 1: mide."""
    p = np.vstack([[AGIZ], BOGAZ[3:], [(150, 384), (157, 396)]])
    return yolda(p, u)


def _hap_icte(T, kam, t, u, r=5.6):
    (x, y), a = hap_yolu(u)
    if .06 < u < .74:                                    # yemek borusunda siskinlik
        T.boya(elips(*kam.e((x, y)), 8.2 * kam.z, 9.5 * kam.z), BORU, g=max(1, round(2 * kam.z)), i=1)
        T.duz(elips(*kam.e((x, y)), 6.2 * kam.z, 8.4 * kam.z), BORU[0])
    kapsul(T, *kam.e((x, y)), r * kam.z, a, "ac", "o" if u > 0 else "gul", t=t)


# ================================================================ 2. mide
_z2 = np.random.default_rng(3)
_YAVRU = [(a, _z2.uniform(9, 17), _z2.uniform(2.0, 2.7), _z2.uniform(0, 6)) for a in np.linspace(.25, 2 * math.pi + .1, 10)[:-1]]


def mide(T, t, s):
    kam = Kam(*ara(t, [(0, (135, 262, 1.12)), (.5, (137, 300, 1.4)), (1.5, (151, 384, 3.0)), (4.2, (152, 386, 3.15)), (s, (136, 404, 3.6))]))
    rontgen_zemin(T, kam, t)
    u = yum(t, 0, 1.35) if t < 1.35 else 1.0
    ac = yum(t, 1.05, 1.45)
    er = yum(t, 2.1, 3.0)                                # hapin erimesi
    (hx, hy), _ = hap_yolu(1)
    yuz_ = 1.3 * math.sin(3.2 * t)

    def ici():
        m = np.array([hx - 1, hy + yuz_])
        if 1.35 <= t < 3.05:
            e = kam.e(m + (0, 2.0 * math.exp(-4 * (t - 1.35)) * math.sin(14 * (t - 1.35)) * 3))
            eski = T.kirp
            T.kirp = eski & (BAYER8[:BOY, :EN] > er * 1.05)
            kapsul(T, *e, 6.0 * kam.z, .25 + .2 * math.sin(2 * t), "ac" if t < 1.9 else "buyuk", "gul" if t < 1.9 else "o",
                   acik=0 if t < 2.35 else 5 * kam.z * yum(t, 2.35, 3.0), t=t)
            T.kirp = eski
        if t > 2.3:
            for a, uz, r, f in _YAVRU:
                v = hizli(t, 2.3 + .06 * f, 3.4 + .06 * f)
                p = m + np.array([math.cos(a + .25 * (t - 2.3)) * uz * 1.05, -6 + math.sin(a + .25 * (t - 2.3)) * uz * .62]) * v
                ilac(T, *kam.e(p + (0, .8 * math.sin(3 * t + f))), r * kam.z * min(1, v * 1.6), .3 * math.sin(2 * t + f), "ac", "gul", t=t, i=int(f))
            v = yay(t, 2.55, 3.15)
            ilac(T, *kam.e(m + (0, -3 - 1.2 * abs(math.sin(4.5 * t)))), max(1, 5.4 * kam.z * v), .08 * math.sin(4 * t), "ac" if t < 3.3 else "mutlu", "ac", t=t)
        if 1.35 < t < 1.9:                               # sicrayan damlalar
            for k in range(9):
                a, w = -2.6 + k * .26, t - 1.35
                p = m + np.array([math.cos(a) * 26 * w, math.sin(a) * 34 * w + 60 * w * w])
                T.duz(elips(*kam.e(p), 2.6), renk("e4ff80"), renk("5a7a10"))

    mide_ = dict(goz=None if t > 1.1 else "buyuk", agiz="o" if t > .7 else "gul")
    if ac > 0:
        mide_["acik"] = dict(u=ac, ici=ici)
    insan(T, kam, t, rontgen=True, el=0, mide_=mide_)
    if t < 1.35:
        _hap_icte(T, kam, t, u)
    if 3.35 < t < s - .25:
        isaret(T, "İLAÇ", 205, 330, *kam.e((hx + 3.5, hy + 1)), sinir((t - 3.35) / .5), VURGU["ilac"])


# ================================================================ 3. bagirsak
_z3 = np.random.default_rng(8)
_PARMAK = [(-26, 236, 42), (27, 214, 44), (81, 232, 42), (135, 206, 46), (189, 228, 42), (243, 212, 44), (296, 234, 42)]
_YEMEK = [(_z3.uniform(-20, 290), _z3.uniform(20, 200), _z3.uniform(2.5, 6), _z3.integers(0, 3), _z3.uniform(0, 6)) for _ in range(26)]
_AKH = [(i * 41 + _z3.uniform(-7, 7), (398, 424, 411)[i % 3] + _z3.uniform(-4, 4), _z3.uniform(10, 12.5), _z3.uniform(-.7, .7)) for i in range(11)]


def _parmak(T, kam, x, tip, w, t, yan=0.0):
    z, taban = kam.z, 336
    s = 1.5 * math.sin(1.3 * t + x)
    c = egri([(x - w * .56, taban + 6), (x - w * .46, taban - 30), (x - w * .46 + s * .5, tip + w * .5), (x - w * .30 + s, tip + 5), (x + s, tip),
              (x + w * .30 + s, tip + 5), (x + w * .46 + s * .5, tip + w * .5), (x + w * .46, taban - 30), (x + w * .56, taban + 6)], 7, False)
    m = cokgen(kam.e(c))
    if m is None:
        return
    T.boya(m, BAGIRSAK, g=max(3, round(4 * z)), i=max(1, round(1.5 * z)))
    ic = cokgen(kam.e((c - (x + s * .5, tip + 40)) * (.60, .86) + (x + s * .5, tip + 45)))
    if ic is not None:
        T.duz(kesis(ic, m), renk("ffcfae"))
        T.duz(kesis(ic.ile(ic.a & ~kay(ic.a, -3, -3)), m), renk("f4b090"))
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    for k, u in enumerate(np.arange(4, d[-1] - 3, 7.4)):  # epitel hucreleri: bolme cizgisi ve cekirdek
        q, a = yolda(c, u / d[-1])
        n = np.array([-math.sin(a), math.cos(a)])
        T.cizgi(kam.e([q, q + n * 8]), BAGIRSAK[1])
        q2, a2 = yolda(c, (u + 3.7) / d[-1])
        n2 = np.array([-math.sin(a2), math.cos(a2)])
        T.duz(elips(*kam.e(q2 + n2 * 5.4), 1.7 * z), CEKIRDEK[2])
        for f in (1.2, 3.7, 6.2):                        # firca kenar
            q3, a3 = yolda(c, (u + f) / d[-1])
            T.nokta(*np.rint(kam.e(q3 - np.array([-math.sin(a3), math.cos(a3)]) * 2.2)).astype(int), BAGIRSAK[4], 1, 2)
    p = _kilcal(x, tip, s)
    damar_ciz(T, kam, p, 4.0, t, hiz=34)


def _kilcal(x, tip, s=0.0):
    return egri([(x - 8, 372), (x - 8, 320), (x - 8 + s * .6, tip + 34), (x + s, tip + 18), (x + 8 + s * .6, tip + 34), (x + 8, 320), (x + 8, 376)], 7, False)


def _gecen(t, x, tip, b, y0=96):
    """Bagirsaktan kana gecen ilacin yeri: (konum, evre). b: baslangic ani."""
    w = t - b
    if w < 0:
        return np.array([x + 6 * math.sin(2 * t + x), y0 + 3 * math.sin(3 * t + x)]), 0
    if w < .75:
        u = yavas(w, 0, .75)
        return np.array([x + 6 * math.sin(2 * b + x) * (1 - u), karis(y0, tip - 12, u)]), 0
    if w < 1.15:
        return np.array([x, karis(tip - 12, tip + 19, yum(w, .75, 1.15))]), 1
    p = _kilcal(x, tip)[14:]
    if w < 2.2:
        return yolda(p, yum(w, 1.15, 2.2))[0], 2
    u = w - 2.2
    return np.array([x + 8 + 62 * u ** 1.4 + 14 * u, 376 + 36 * hizli(u, 0, .7)]), 3


def bagirsak(T, t, s):
    kam = Kam(*ara(t, [(0, (135, 214, 1.12)), (1.5, (135, 226, 1.12)), (3.6, (150, 306, 1.22)), (s, (166, 330, 1.35))]))
    z = kam.z
    T.gecis([(0, renk("2a1016")), (kam.e((0, 60))[1], renk("4a2020")), (kam.e((0, 190))[1], renk("7a3c30")), (kam.e((0, 330))[1], renk("9a5440"))])
    for x, y, r, c, f in _YEMEK:                         # sindirilen besin parcalari
        rr = (renkler("2a1410", "8a5a2c", "c08a44", "e4b868", "fff0b0"), renkler("1c2a10", "4c7a2c", "74a840", "a8d468", "e8ffb8"), renkler("3a1418", "a04838", "d87850", "f8a878", "ffe0c0"))[c]
        p = egri([(1, 0), (.4, .8), (-.6, .7), (-1, -.1), (-.3, -.9), (.6, -.7)], 4) * r
        T.boya(cokgen(kam.e(don(p, .5 * t + f) + (x + 5 * math.sin(.6 * t + f), y + 6 * math.sin(.8 * t + f)))), rr, g=1, i=1)
    # -- alttaki doku ve buyuk damar
    T.boya(cokgen(kam.e([(-60, 330), (400, 330), (400, 384), (-60, 384)])), (BAGIRSAK[0], renk("d88a78"), renk("f0ac92"), renk("ffcfae"), BEYAZ), g=0, i=1, kontur=False)
    for k in range(40):
        x, y = -40 + (k * 53) % 400, 340 + (k * 17) % 30
        T.duz(elips(*kam.e((x, y)), 2.6 * z, 1.4 * z, k), renk("e0917c"))
        T.nokta(*kam.n(x, y), CEKIRDEK[2], max(1, round(1.4 * z)))
    for x, tip, w in _PARMAK:
        _parmak(T, kam, x, tip, w, t)
    T.duz(cokgen(kam.e([(-60, 380), (400, 380), (400, 442), (-60, 442)])), renk("5a0f24"), KAN[0])
    T.duz(cokgen(kam.e([(-60, 384), (400, 384), (400, 392), (-60, 392)])), renk("3e0a1a"))
    for x, tip, w in _PARMAK:
        T.duz(cokgen(kam.e([(x + 5, 372), (x + 11, 372), (x + 13, 386), (x + 3, 386)])), renk("5a0f24"))
    for x, y, r, a in _AKH:
        xx = kam.x + (x + 62 * t - kam.x + 225) % 451 - 225
        alyuvar(T, *kam.e((xx, y + 2 * math.sin(2 * t + x))), r * z, a + .4 * math.sin(t + x))
    for y0, y1 in ((374, 381), (441, 449)):              # damarin duvari
        T.boya(cokgen(kam.e([(-60, y0), (400, y0), (400, y1), (-60, y1)])), DUVAR, g=2, i=1)
        for k in range(12):
            T.cizgi(kam.e([(-50 + 38 * k, y0), (-46 + 38 * k, y1)]), DUVAR[0])
            T.duz(elips(*kam.e((-30 + 38 * k, (y0 + y1) / 2)), 5 * z, 1.9 * z), CEKIRDEK[2])
    for x, tip, w in _PARMAK:                            # kilcalin buyuk damara acildigi yer
        T.duz(cokgen(kam.e([(x + 5, 371), (x + 11, 371), (x + 12, 384), (x + 4, 384)])), renk("9e1430"), KAN[0])
        T.duz(cokgen(kam.e([(x + 5, 369), (x + 11, 369), (x + 11, 386), (x + 5, 386)])), renk("9e1430"))
    T.boya(cokgen(kam.e([(-60, 450), (400, 450), (400, 560), (-60, 560)])), (BAGIRSAK[0], renk("8c3f4c"), renk("b05c60"), renk("d07c74"), BEYAZ), g=0, i=2)
    for k in range(9):
        T.cizgi(kam.e(egri([(-60, 460 + 9 * k), (60, 457 + 9 * k), (180, 462 + 9 * k), (300, 458 + 9 * k), (400, 461 + 9 * k)], 6, False)), renk("8c3f4c"))
    # -- ilaclar
    for k, (x, tip, b, r, y0) in enumerate([(27, 214, .9, 5, 70), (81, 232, 1.5, 5.5, 118), (189, 228, .7, 5, 90), (243, 212, 1.7, 5, 130), (81, 232, .3, 4.6, 60),
                                            (189, 228, 2.0, 4.6, 40), (27, 214, 2.1, 5, 30), (243, 212, .5, 5, 60)]):
        p, e = _gecen(t, x, tip, b, y0)
        ilac(T, *kam.e(p), r * z, .3 * math.sin(3 * t + k), "ac", "gul", t=t, i=k)
    p, e = _gecen(t, 135, 206, .95, 128)
    if e == 1:
        w = (t - .95 - .75) / .4
        patlama(T, *kam.e((135, 206)), w, 20 * z, 10)
    r = (11.5, 9.5, 7.5, 11)[e] if t < 2.9 or e < 3 else karis(7.5, 11, yum(t, 3.1, 3.6))
    if e == 3:
        r = karis(7.5, 11.5, yum(t, 3.15, 3.7))
    ez = (1, 1) if e != 1 else (.82, 1.16)
    ilac(T, *kam.e(p), r * z, .1 * math.sin(4 * t), "ac" if e != 3 else "mutlu", ("gul", "o", "gul", "ac")[e], bak=(0, 1), ez=ez, t=t)
    if .5 < t < 2.4:
        isaret(T, "BAĞIRSAK", 60, 330, *kam.e((81, 262)), sinir((t - .5) / .5) if t < 2.2 else 1)
    if t > 3.2:
        isaret(T, "KAN", 60, 340, *kam.e((104, 404)), sinir((t - 3.2) / .5), VURGU["kan"])


# ================================================================ 4. kan yolculugu
_TR = renkler("12030b", "300818", "561022", "82202f", "b0343c", "d6524c", "f07a60")
_TC = renkler("12030b", "2a0a26", "4a143e", "702460", "963a80", "b85298", "d878b4")
_z4 = np.random.default_rng(21)
_UCAN = [(2.399 * i + _z4.uniform(-.3, .3), _z4.uniform(80, 128), _z4.uniform(23, 31), i / 17, _z4.uniform(-2, 2)) for i in range(17)]


def tunel(T, t, hiz=1.25, merkez=(135, 250)):
    """Damarin icinden ileri bakis: duvar hucreleri uzerimize dogru akar."""
    cx, cy = merkez
    dx, dy = XX - cx, YY - cy
    r = np.hypot(dx, dy) + .5
    a = np.arctan2(dy, dx) / (2 * math.pi)
    d = 280 / r
    v = d + hiz * t
    kat_ = np.floor(v)
    u = a * 12 + .5 * (kat_ % 2)
    fu, fv = u % 1 - .5, v % 1 - .5
    cizgi = (np.abs(fu) > .5 - 12 / (2 * math.pi * r) * .9) | (np.abs(fv) > .5 - 280 / r ** 2 * .9)
    isik = np.clip(r / 205, 0, 1) ** 1.05 * 6.0 - np.clip((r - 190) / 80, 0, 1) * 2.4 - .9 * (fv + fu * .5)
    b = BAYER8[:BOY, :EN]
    s = np.clip(np.floor(isik + b * .9), 0, 6).astype(int)
    cek = (fu / .24) ** 2 + ((fv + .02) / .26) ** 2
    T.px[:] = _TR[np.where(cizgi, np.maximum(s - 2, 0), s)]
    n = cek < 1
    T.px[n] = _TC[np.clip(s + (cek < .35) - ((fu + fv) > .16), 0, 6)][n]
    T.px[r < 24] = _TR[0]


def yolculuk(T, t, s):
    m = np.array([135 + 20 * math.sin(1.2 * t), 236 + 14 * math.sin(1.7 * t + 1)])
    tunel(T, t, merkez=m)
    uc = []
    for a, R, r, f, dn in _UCAN:
        ph = (t * .40 + f) % 1
        zc = 6.5 * (.42 / 6.5) ** ph
        uc.append((zc, a, R, r, dn))
    onde = []
    for zc, a, R, r, dn in sorted(uc, reverse=True):
        p = m + np.array([math.cos(a), math.sin(a) * 1.25]) * R / zc
        if zc < .95:
            onde.append((p, r / zc, dn, zc))
            continue
        alyuvar(T, *p, r / zc, dn + .8 * t, yan=.66, koyu=1 if zc > 2.4 else 0)
    for k in range(14):                                  # hiz cizgileri
        a = 2.399 * k + .3
        ph = (t * 1.5 + k * .29) % 1
        q = np.array([math.cos(a), math.sin(a)])
        r0 = 60 + 190 * ph
        T.cizgi([m + q * r0, m + q * (r0 + 8 + 22 * ph)], renk("ffb7a0") if k % 2 else renk("fff1e0"))
    x, y = 135 + 14 * math.sin(1.9 * t), 306 + 7 * math.sin(2.6 * t)
    eg = .16 * math.sin(1.9 * t + .8)
    for k, (dx, dy, r) in enumerate(((-66, 26, 6.5), (62, 34, 6.5), (-40, 66, 7), (74, -18, 5))):              # yol arkadaslari
        px, py = x + dx + 5 * math.sin(2 * t + k), y + dy + 5 * math.sin(2.6 * t + 2 * k)
        alyuvar(T, px, py + r * 1.9, r * 2.7, eg + .1 * k, yan=.5)
        ilac(T, px, py - 1, r, eg, "mutlu" if k % 2 else "ac", "ac" if k % 2 else "gul", t=t, i=k)
    alyuvar(T, x, y + 30, 45, eg, yan=.46)
    z = abs(math.sin(5 * t))
    ilac(T, x + 2 * math.sin(eg), y - 2 - 2 * z, 19, eg * .8, "ac", "ac", bak=(round(2 * math.sin(1.2 * t)), -1), t=t)
    for p, r, dn, zc in onde:
        if abs(p[0] - x) > 58 or abs(p[1] - y) > 80:
            alyuvar(T, *p, r, dn + .8 * t, yan=.66)


# ================================================================ 5. beyne varis
def varis(T, t, s):
    kam = Kam(*ara(t, [(0, (125, 372, 1.7)), (.5, (125, 366, 1.75)), (2.3, (135, 268, 2.05)), (3.2, (138, 262, 2.15)), (s, (176, 262, 9))]))
    rontgen_zemin(T, kam, t)
    u = ara(t, [(0, .18), (2.5, .80), (s, .93)]) + 0
    lider, _ = yolda(YOL, float(u))
    h = kam.e(lider) - kam.e(BEYIN_M)
    b = np.clip(h / 26, -4, 4)
    insan(T, kam, t, rontgen=True, el=0, beyin_=dict(goz="buyuk" if t > 1.4 else "ac", agiz="ac" if t > 1.6 else "gul", bak=(b[0], b[1])), mide_=dict(goz="mutlu"))
    for k in range(11):
        v = float(u) - .034 * (k + 1)
        if v > .02:
            q, _ = yolda(YOL, v)
            ilac(T, *kam.e(q + np.array([math.sin(5 * t + k), math.cos(4 * t + k)]) * 1.2), 2.5 * min(kam.z, 3.2), .3 * math.sin(3 * t + k), "ac", "gul", t=t, i=k)
    ilac(T, *kam.e(lider), 5.6 * min(kam.z, 3.4), .1 * math.sin(4 * t), "ac" if t < 2.6 else "mutlu", "ac", t=t)
    if 1.7 < t < 3.3:
        isaret(T, "BEYİN", 214, 142, *kam.e(BEYIN_M + (30, -26)), sinir((t - 1.7) / .5), VURGU["beyin"])



# ================================================================ duvar dunyasi (6-14 ve 17)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kan-beyin-bariyeri.json"), encoding="utf-8") as _f:
    _S = json.load(_f)["sahneler"]
BASLAR = {s_["ad"]: sum(q["sure"] for q in _S[:i]) for i, s_ in enumerate(_S)}


def alan(T, kam, g, son=4, beyin_=None, hucreler=None, ac=None, titre=None, kapi_=None, pompa_=None, v=52, arada=None):
    """Damar + duvar + beyin. g: videonun genel ani (akis sahneler arasi surer).
    ac: (k, xs, G) k. sinirdaki fermuarin acikligi. Duvar maskelerini dondurur."""
    beyin_tarafi(T, kam, g, **(beyin_ or {}))
    kan(T, kam, g, v=v, son=son)
    if arada:
        arada()
    y0, y1 = (-20 - kam.oy) / kam.z, (BOY + 20 - kam.oy) / kam.z
    gf = aralik(ac[1], ac[2]) if ac else None
    ms = {}
    ks = range(int(y0 // H), int(y1 // H) + 1)
    for k in ks:
        d = dict(yuzlu=False, cek=None) if k == KAPI_K else dict(yuzlu=False, cek=(136, 98)) if k == POMPA_K else dict(yuz_y=20, cek=(130, 101)) if k == TRUVA_K else dict(yuz_y=62, cek=(124, 95)) if k == 1 else {}
        d.update((hucreler or {}).get(k, {}))
        if ac and k == ac[0]:
            d["ust"] = lambda x: gf(x) / 2
        if ac and k == ac[0] - 1:
            d["alt"] = lambda x: -gf(x) / 2
        ms[k] = hucre(T, kam, k, g, **d)
    for k in ks:
        fermuar(T, kam, k * H, gf if ac and k == ac[0] else None, ac[1] if ac and k == ac[0] and ac[2] > 0 else None, g, (titre or {}).get(k, 0))
    if KAPI_K in ks:
        kapi(T, kam, g, **(kapi_ or {}))
    if POMPA_K in ks:
        pompa(T, kam, g, **(pompa_ or dict(uyuyor=True)))
    return ms


def canlar(T, x, y, kalan, u):
    """Kahramanin ustunde beliren can gostergesi; u: 0..1, son kalp soner."""
    if not 0 < u < 1:
        return
    y = int(y - 10 * yay(u, 0, .2))
    x = min(max(x, 40), EN - 40)
    for k in range(3):
        dolu = k < kalan or (k == kalan and u < .5 and (int(u * 30) % 2 or u < .15))
        kalp(T, int(x - 30 + 19 * k), y - (2 if k == kalan and .15 < u < .5 else 0), bool(dolu), b=2)


def unlem(T, x, y, u, m="!"):
    if 0 < u < 1:
        T.yazi(m, x, int(y - 6 * yay(u, 0, .3)), SARI, kat=2, kal=2)


def sarsinti(t, an, guc=3.0):
    w = t - an
    return (0, 0) if not 0 <= w < .35 else (guc * math.sin(70 * w) * (1 - w / .35), guc * .6 * math.cos(55 * w) * (1 - w / .35))


def _kam(t, liste, *sars):
    x, y, z = ara(t, liste)
    for a in sars:
        dx, dy = sarsinti(t, a)
        x, y = x + dx / z, y + dy / z
    return Kam(x, y, z)


_YOLDAS = [(-26, 34, 6), (-40, -6, 5), (-14, -36, 5.5), (-52, 26, 5)]


def yoldaslar(T, kam, x, y, t, goz="ac", agiz="gul", bak=(1, 0), n=4):
    for k, (dx, dy, r) in enumerate(_YOLDAS[:n]):
        ilac(T, *kam.e((x + dx + 2 * math.sin(1.6 * t + k), y + dy + 2 * math.cos(1.9 * t + 2 * k))), r * kam.z, .2 * math.sin(2 * t + k), goz, agiz, bak, t=t, i=k)


def duvar(T, t, s):
    g = BASLAR["duvar"] + t
    kam = _kam(t, [(0, (40, 262, 1.75)), (.7, (44, 256, 1.7)), (2.2, (135, 240, 1.0)), (s, (133, 240, 1.02))])
    durdu = t > 1.0
    x, y = ara(t, [(0, (36, 318)), (1.1, (52, 246)), (1.6, (60, 240)), (s, (58, 241))])
    alan(T, kam, g, son=3, hucreler={k: dict(goz="ac", bak=(-2 * kam.z, 0)) for k in range(-1, 5)}, v=52)
    yoldaslar(T, kam, x, y, t, "buyuk" if durdu else "ac", "o" if durdu else "gul")
    if t < 1.2:
        alyuvar(T, *kam.e((x, y + 17)), 22 * kam.z, .1 * math.sin(3 * t), yan=.46)
    ilac(T, *kam.e((x, y - 2 * abs(math.sin(5 * t)) * (t < 1.1))), karis(12, 15, yum(t, .8, 2)) * kam.z, .06 * math.sin(3 * t), "buyuk" if durdu else "ac", "o" if durdu else "ac", bak=(1, 0), t=t)
    unlem(T, *(kam.e((x, y)) + (0, -52)), (t - 1.25) / 1.5)
    if t > 2.0:
        isaret(T, "BEYİN", 214, 330, *kam.e((SINIRLER[5][0] - 4, SINIRLER[5][1] + 10)), sinir((t - 2.0) / .5), VURGU["beyin"])


KZ = (111, 240, 2.2)                                     # fermuara yakin bakis


def fermuar_(T, t, s):
    g = BASLAR["fermuar"] + t
    kam = _kam(t, [(0, (133, 240, 1.02)), (.95, KZ), (s, KZ)], 2.72)
    G = 15 * yum(t, .55, 1.15)
    xs = karis(147, 101, yum(t, 1.45, 2.7))
    x, y = ara(t, [(0, (58, 241)), (.9, (66, 240)), (1.4, (80, 240)), (1.9, (84, 240)), (2.6, (74, 240)), (s, (70, 240))])
    kapandi = t > 2.72
    h = dict(goz="mutlu" if kapandi else "ac", agiz="gul" if kapandi else "duz", bak=(-3, 0))
    alan(T, kam, g, son=3, hucreler={1: h, 2: h}, ac=(2, xs, G if not kapandi else 0), titre={2: .6 if kapandi and t < 3.0 else 0})
    if kapandi and t < 3.4:                              # kapanma pariltisi
        u = (t - 2.72) / .68
        for k in range(3):
            q = kam.n(X0 + 6 + 44 * u - 5 * k, 240)
            T.nokta(q[0], q[1] - 10, BEYAZ, 2, 20)
    ilac(T, *kam.e((x, y + .8 * math.sin(4 * t))), 15.5, .08 * math.sin(3 * t), "ac" if t < 1.45 else "buyuk" if not kapandi else "end", "ac" if t < 1.45 else "o" if t < 3.1 else "uz", bak=(1, 0), t=t)
    if t < 1.2:
        yoldaslar(T, kam, 60, 240, t, "buyuk", "o", n=2)


def sizamaz(T, t, s):
    g = BASLAR["sizamaz"] + t
    kam = _kam(t, [(0, KZ), (s, (103, 240, 2.2))], .82, 1.92)
    x = float(ara(t, [(0, 70), (.45, 60), (.56, 60)]))
    for b in (.56, 1.66):
        if t >= b:
            x = karis(60, 87.5, yavas(t, b, b + .26)) if t < b + .26 else karis(87.5, 62, hizli(t, b + .26, b + .85))
    sersem = t > 2.0
    vur = [t - .82, t - 1.92]
    ez = (1, 1)
    for w in vur:
        if 0 <= w < .16:
            ez = (.68, 1.28)
    kiz = dict(goz="kiz", agiz="duz", bak=(-3, 0)) if t > .8 else dict(goz="ac", agiz="duz", bak=(-3, 0))
    alan(T, kam, g, son=3, hucreler={1: kiz, 2: kiz}, titre={2: max(0, 1 - 4 * min(w for w in vur if w >= 0)) if any(w >= 0 for w in vur) else 0})
    for w in vur:
        patlama(T, *kam.e((97, 240)), w / .4, 24, 9)
    p = kam.e((x, 240 + (3 * yum(t, 2.1, 3) if sersem else 0)))
    ilac(T, *p, 15.5, .25 * math.sin(3 * t) if sersem else .1 * math.sin(5 * t), "x" if sersem else "kiz", "uz" if sersem else "duz", bak=(1, 0), ez=ez, t=t)
    if sersem:
        yildizlar(T, p[0], p[1] - 27, 20, t)
    canlar(T, p[0], p[1] - 46, 2, (t - 2.05) / 1.9)


def ad(T, t, s):
    g = BASLAR["ad"] + t
    kam = _kam(t, [(0, (108, 240, 2.2)), (.9, (135, 240, 1.0)), (s, (135, 244, 1.0))])
    v = max(0, math.sin(5 * (t - .8))) * (t > .8) * .6
    alan(T, kam, g, son=4, hucreler={k: dict(goz="mutlu", agiz="gul", vurgu=v) for k in range(-1, 5)})
    p = kam.e((62, 246))
    ilac(T, *p, 13, .15 * math.sin(2 * t), "end", "uz", bak=(1, 0), t=t)
    if t > 1.1:
        for k in (-1, 1):                                # duvari cizgiyle belirt
            q = [kam.e((X0 - 9 if k < 0 else X1 + 8, y)) for y in (150, 420)]
            for y in range(int(q[0][1]), int(q[1][1]), 6):
                T.nokta(int(q[0][0]), y + int(6 * t) % 6, SARI, 1, 3)
        isaret(T, "KAN", 44, 338, *kam.e((30, 286)), sinir((t - 1.3) / .5), VURGU["kan"])
        isaret(T, "BEYİN", 222, 338, *kam.e((SINIRLER[5][0], SINIRLER[5][1] + 8)), sinir((t - 1.6) / .5), VURGU["beyin"])


_DAVETSIZ = [("m", .1, -20, 170, 196, 15), ("z", .55, -20, 300, 262, 14), ("m", 1.15, -24, 420, 330, 13), ("z", 1.6, -20, 120, 176, 13), ("m", 2.05, -20, 330, 288, 14), ("z", 2.5, -20, 250, 226, 13), ("m", 2.9, -20, 150, 200, 14), ("z", 3.2, -20, 400, 340, 13)]


def korur(T, t, s):
    g = BASLAR["korur"] + t
    vurus = [b + .85 for _, b, *_ in _DAVETSIZ]
    kam = _kam(t, [(0, (135, 244, 1.0)), (1.0, (132, 250, 1.12)), (s, (132, 250, 1.12))])
    kiz = {k: dict(goz="kiz", agiz="duz", bak=(-2, 0)) if t < 3.3 else dict(goz="mutlu", agiz="gul") for k in range(-1, 5)}
    alan(T, kam, g, son=2, hucreler=kiz, beyin_=dict(hal={3: ("mutlu", "gul", (0, 0), 1.0)} if t > 3.2 else None))
    ilac(T, *kam.e((26 - 60 * yum(t, 0, .8), 250)), 13, 0, "end", "uz", bak=(1, 0), t=t)
    for i, (c, b, x0, y0, y1, r) in enumerate(_DAVETSIZ):
        w = t - b
        if w < 0:
            continue
        if w < .85:
            u = yavas(w, 0, .85)
            p = (karis(x0, 84, u), karis(y0, y1, yum(w, 0, .85)))
        else:
            v = w - .85
            p = (84 - 120 * v, y1 - 40 * v + 150 * v * v)
        q = kam.e(p)
        carpti = w >= .85
        (mikrop if c == "m" else zehir)(T, *q, r * (1.0 if not .85 <= w < .97 else .85), t + i, "x" if carpti else "kiz", "uz" if carpti else "dis")
        patlama(T, *kam.e((95, y1)), (w - .85) / .35, 17, 8)


KG1 = (138, 422, 1.75)                                   # seker kapisi ve beyin tarafi
KG = (111, 420, 2.0)                                     # kapinin kan tarafi


def _kutu_yol(t, b):
    """Kup sekerin yolu ve kapaklarin acikligi (b: varis ani)."""
    w = t - b
    x = float(ara(w, [(0, 34), (.75, 82), (1.05, 82), (1.6, 124), (2.15, 124), (2.8, 172), (3.1, 183)]))
    return x, yum(w, .70, .95) - yum(w, 1.55, 1.8), yum(w, 1.8, 2.05) - yum(w, 2.6, 2.85)


def seker_(T, t, s):
    g = BASLAR["seker"] + t
    kam = _kam(t, [(0, (132, 250, 1.12)), (.9, KG1), (s, KG1)])
    x1, a1, b1 = _kutu_yol(t, .45)
    x2, a2, b2 = _kutu_yol(t, 2.9)
    doy = t > 3.2
    alan(T, kam, g, son=3, kapi_=dict(sol=max(a1, a2), sag=max(b1, b2), goz="mutlu" if .9 < t < 3.0 else "ac", bak=(round((x1 - 125) / 20), 0)),
         beyin_=dict(hal={7: ("mutlu" if doy else "ac", "ac" if doy else "gul", (0, 0) if doy else (-2, 1), 1.0), 8: ("mutlu" if doy else "ac", "gul", (-2, -1), 1.0)}))
    for x, i in ((x1, 0), (x2, 1)):
        if 36 < x < 182.5:
            y = 423 - 2.2 * abs(math.sin(7 * t + i))
            seker(T, *kam.e((x, y)), 15, .06 * math.sin(6 * t), "mutlu", "gul", t=t)
    if doy:                                              # hucreler enerji alir
        for k in range(8):
            a = k * .785 + t
            r = 16 + 10 * ((t * 1.6 + k * .13) % 1)
            q = kam.e((np.array(SINIRLER[8][:2]) + np.array([math.cos(a), math.sin(a)]) * r))
            T.nokta(int(q[0]), int(q[1]), SARI if k % 2 else BEYAZ, 2)
    if 1.0 < t < 3.0:
        isaret(T, "ŞEKER", 52, 326, *kam.e((x1 - 2, 432)), sinir((t - 1.0) / .5), VURGU["seker"])


def uymaz(T, t, s):
    g = BASLAR["uymaz"] + t
    kam = _kam(t, [(0, KG1), (.6, KG), (s, KG)], 1.12, 1.72)
    ac = .92 * yum(t, .35, .7) * (1 - yavas(t, 1.95, 2.15))
    x = float(ara(t, [(0, 28), (.7, 68), (.9, 66)]))
    for b in (.9, 1.5):
        if t >= b:
            x = karis(66, 80, yavas(t, b, b + .22)) if t < b + .22 else karis(80, 68, hizli(t, b + .22, b + .55))
    if t > 2.05:
        x = karis(68, 62, hizli(t, 2.05, 2.5))
    red = t > 1.95
    lamba = (renk("ff3a3a") if int(t * 8) % 2 else renk("7a1020")) if red else None
    alan(T, kam, g, son=2, titre={}, kapi_=dict(sol=ac, sag=0, goz="kiz" if t > 1.1 else "ac", agiz="duz" if t > 1.1 else "gul", bak=(-2, 0), lamba=lamba))
    p = kam.e((x, 420))
    ez = (.80, 1.16) if any(0 <= t - b < .14 for b in (1.12, 1.72)) else (1, 1)
    for b in (1.12, 1.72):
        patlama(T, *kam.e((94, 420)), (t - b) / .35, 26, 9)
    ilac(T, *p, 22, .12 * math.sin(3 * t), "kiz" if .9 < t < 1.95 else "end" if red else "ac", "duz" if .9 < t < 1.95 else "uz" if red else "gul", bak=(2, 0), ez=ez, t=t)
    if t > 2.15:                                         # carpi isareti
        q = kam.e((125, 421))
        u = yay(t, 2.15, 2.45)
        for k in (-1, 1):
            T.boya(serit([q + (-15 * u, -15 * k * u), q + (15 * u, 15 * k * u)], 4.2), KAN, g=1, i=1)
    canlar(T, p[0], p[1] - 56, 1, (t - 2.1) / 1.7)


KP = (111, 656, 2.2)                                     # pompaya bakis


def _halka(T, kam, x, y, u):
    for k in range(3):
        v = u * 1.4 - k * .2
        if 0 < v < 1:
            m = elips(*kam.e((x, y)), (4 + 13 * v) * kam.z * .55, (4 + 13 * v) * kam.z)
            T.duz(kesis(m, elips(*kam.e((x, y)), (4 + 13 * v) * kam.z * .55 - 1.4, (4 + 13 * v) * kam.z - 1.4), cikar=True), renk("fff3dc"))


def sizsa(T, t, s):
    g = BASLAR["sizsa"] + t
    kam = _kam(t, [(0, KG), (.9, KP), (s, KP)])
    x, y = ara(t, [(0, (66, 560)), (.95, (76, 622)), (1.25, (80, 624)), (2.0, (116, 626)), (s, (134, 640))])
    alan(T, kam, g, son=3, pompa_=dict(uyuyor=True, yon=0.0), hucreler={6: dict(goz="kapali", agiz="gul"), 4: dict(goz="kapali", agiz="gul")})
    icte = 1.3 < t < 1.95
    ez = (1.25, .72) if icte else (1, 1)
    _halka(T, kam, 98, 625, (t - 1.35) / .9)
    ilac(T, *kam.e((x, y - (1.5 * abs(math.sin(6 * t)) if t > 2 else 0))), 15.5, .08 * math.sin(4 * t), "kiz" if icte else "ac" if t < 2.1 else "mutlu", "duz" if icte else "gul", bak=(1, 0), ez=ez, t=t)


def pompa_(T, t, s):
    g = BASLAR["pompa"] + t
    kam = _kam(t, [(0, KP), (s, (98, 654, 2.2))], 1.78, 2.72)
    cek_ = yavas(t, 1.0, 1.72)
    ac = yum(t, .55, .9) - yum(t, 1.72, 1.82) + yum(t, 2.45, 2.65) - yum(t, 3.3, 3.6)
    yon = yum(t, 2.0, 2.45)
    sis = yum(t, 1.75, 1.9) - yum(t, 2.62, 2.75)
    goz = "kapali" if t < .3 else "buyuk" if t < .6 else "kiz" if t < 3.3 else "ac"
    alan(T, kam, g, son=2, pompa_=dict(yon=yon, ac=max(0, ac), goz=goz, sis=sis), hucreler={6: dict(goz="ac", bak=(-2, -3)), 4: dict(goz="ac", bak=(0, 3))})
    ag = np.array([X0 + 8, POMPA_Y + 1.0])
    if t < 1.74:
        b = np.array([134, 640.0])
        p = b + (ag - b) * cek_
        r = 15.5 * (1 - .45 * cek_)
        if t > .75:                                      # emis cizgileri
            for k in range(7):
                u = 1 - (t * 2.2 + k / 7) % 1
                a = -.62 + .2 * k
                q0 = ag + np.array([math.cos(a), math.sin(a)]) * (12 + 34 * u)
                T.cizgi([kam.e(q0), kam.e(q0 + np.array([math.cos(a), math.sin(a)]) * 5)], renk("f2dcff"))
        ilac(T, *kam.e(p), r, .5 * cek_ * math.sin(20 * t), "ac" if t < .5 else "end", "gul" if t < .5 else "ac", bak=(-2, 2), t=t)
        unlem(T, *(kam.e(p) + (0, -48)), (t - .45) / .8)
    elif t > 2.65:
        w = t - 2.65
        p = np.array([82, 672.0]) + np.array([-25 * hizli(w, 0, .8), -22 * hizli(w, 0, .9) + 3 * math.sin(3 * w)])
        q = kam.e(p)
        patlama(T, *kam.e((84, 673)), w / .4, 26, 10)
        don_ = -7 * (1 - min(1, w / .9)) ** 2
        ilac(T, *q, 15.5, don_ + .15 * math.sin(3 * t), "x", "uz", t=t)
        if w > .7:
            yildizlar(T, q[0], q[1] - 27, 20, t)
        canlar(T, max(26, q[0]), q[1] - 46, 0, (w - .45) / 1.7)
    if .9 < t < 3.2:
        isaret(T, "POMPA", 204, 330, *kam.e((X0 + 14, POMPA_Y + 14)), sinir((t - .9) / .5), VURGU["pompa"])



# ================================================================ 15. yuz ilactan kaci
_SIRA = np.random.default_rng(12).permutation(100)
_SAG = 34                                                # gecebilen tek ilac (satir 3, sutun 4)
_AN = {int(k): 1.0 + 2.1 * (i / 98) ** .8 for i, k in enumerate(k for k in _SIRA if k != _SAG)}


def yuzde(T, t, s):
    T.gecis([(0, renk("140a30")), (240, renk("2a1350")), (480, renk("3c1c5c"))])
    for k in range(40):
        T.nokta((k * 67 + int(4 * t)) % EN, (k * 101) % BOY, renk("5a3a8c"), 1 + k % 2)
    x0, y0, x1, y1 = 33, 143, 237, 346
    T.boya(cokgen([(x0 - 8, y0 - 6), (x1 + 8, y0 - 6), (x1 + 8, y1 + 6), (x0 - 8, y1 + 6)]), renkler("0a0618", "4a5a94", "7c92cc", "b8ccf4", "ffffff"), g=3, i=2)
    T.duz(cokgen([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), renk("1a0c2e"), renk("0a0618"))
    for x, y in ((x0 - 4, y0 - 2), (x1 + 4, y0 - 2), (x0 - 4, y1 + 2), (x1 + 4, y1 + 2)):
        T.duz(elips(x, y, 1.6), renk("33406e"))
    T.px[y0:y1, x0:x1][::3] = np.minimum(T.px[y0:y1, x0:x1][::3] + 7, 255)
    son = None
    for k in range(100):
        i, j = k % 10, k // 10
        x, y = 135 + (i - 4.5) * 19.6, 245 + (j - 4.5) * 19.6
        v = yay(t, .02 * (i + j), .02 * (i + j) + .3)
        if v <= 0:
            continue
        a = _AN.get(k, 99)
        if t < a:
            q = (x, y - 1.6 * abs(math.sin(5 * t + .5 * (i + j))), 5 * v)
            if k == _SAG:
                son = q
            else:
                ilac(T, *q, 0, "ac", "gul", t=t, i=k)
        else:
            w = t - a
            ilac(T, x, y + 1.5 * min(1, w * 5), 4.6, .2 * (k % 3 - 1), "x", "uz", gri=True, t=0, i=k)
            if w < .22:
                patlama(T, x, y, w / .22, 8, 6, c=("ffb347", "ffffff"))
    if son:
        x, y, r = son
        u = yay(t, 3.3, 3.8)
        x, y, r = karis(x, 135, u * .0), y, r + 8 * u
        if u > 0:
            for k in range(12):                          # tek kalanin isigi
                a = k * math.pi / 6 + .6 * t
                R = 24 + 3 * math.sin(6 * t + k)
                T.cizgi([(x + math.cos(a) * 19, y + math.sin(a) * 19), (x + math.cos(a) * R, y + math.sin(a) * R)], SARI if k % 2 else BEYAZ_, 1)
            T.duz(elips(x, y, 18 * min(1, u)), renk("3a1c4c"), SARI)
        ilac(T, x, y - 2 * abs(math.sin(6 * t)) * (u > 0), r, .1 * math.sin(4 * t), "mutlu" if u > .5 else "ac", "ac" if u > .5 else "gul", t=t)


# ================================================================ 16. beyin tumoru
_TUM = [(0, 0, 8.2), (7, -3, 6.2), (-6, -4, 6.4), (4, 6.5, 6.4), (-5, 6, 6.0), (0, -8, 5.6), (11, 4, 4.4), (-11, 2, 4.6), (9, -9, 3.8), (-9, 10, 3.8)]
_TDAMAR = egri([(120, 280), (136, 286), (156, 284), (174, 275), (186, 262), (189, 246), (184, 232), (172, 224), (158, 214), (140, 206), (120, 205), (102, 212), (90, 228), (86, 248), (91, 266), (104, 277)], 7, False)


def tumor(T, kam, x, y, t, r=1.0):
    """Duzensiz buyuyen doku. Ciddi: yuzu yok."""
    z = kam.z
    n = r * (1 + .03 * math.sin(2.4 * t))
    ms = [elips(*kam.e((x + a * n + .5 * math.sin(1.7 * t + i), y + b * n + .5 * math.cos(1.5 * t + i))), c * n * z) for i, (a, b, c) in enumerate(_TUM)]
    T.boya(birlestir(*ms), TUMOR, g=max(2, round(3 * z)), i=max(1, round(1.2 * z)))
    for i in (5, 8, 6, 9, 7, 1, 2, 3, 4, 0):             # ust uste binmis hucreler
        a, b, c = _TUM[i]
        T.boya(ms[i], TUMOR, g=max(2, round(1.8 * z)), i=max(1, round(.9 * z)), kontur=False)
        T.duz(elips(*kam.e((x + a * n + .4, y + b * n + .3)), c * .42 * z, c * .36 * z), TUMOR[1])
        T.duz(elips(*kam.e((x + a * n, y + b * n - .1)), c * .16 * z), TUMOR[0])


def damar_kesit(T, kam, p, r, t):
    """Duvari gorunen damar: disi duvar hucreleri, ici kan."""
    z = kam.z
    T.boya(serit(kam.e(p), (r + 1.9) * z), DUVAR, g=max(1, round(1.2 * z)), i=1, benek=0)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    for u in np.arange(3, d[-1], 7.5):
        q, a = yolda(p, u / d[-1])
        n = np.array([-math.sin(a), math.cos(a)])
        T.cizgi(kam.e([q - n * (r + 1.9), q + n * (r + 1.9)]), DUVAR[0])
    T.boya(serit(kam.e(p), r * z), (DUVAR[0], KAN[1], renk("b0203a"), KAN[2], KAN[3]), g=max(1, round(z)), i=0, benek=0)


def tumor_(T, t, s):
    kam = _kam(t, [(0, (135, 262, 1.9)), (1.2, (150, 246, 2.75)), (s, (153, 243, 2.9))])
    rontgen_zemin(T, kam, t)
    insan(T, kam, t, rontgen=True, el=0, beyin_=dict(goz=None))              # ciddi konu: yuz yok
    # damarin duvari ve icindeki ilaclar
    tx, ty = 163, 243
    damar_kesit(T, kam, _TDAMAR, 4.0, t)
    tumor(T, kam, tx, ty, t, .98)
    for k in range(24):
        u = (t * .09 + k / 24) % 1
        q, a = yolda(_TDAMAR, u)
        n = np.array([-math.sin(a), math.cos(a)])
        yakin = math.exp(-((np.hypot(q[0] - tx, q[1] - ty) - 21) / 7) ** 2)
        q = q + n * (1.1 * math.sin(4 * t + k) + 1.4 * yakin * abs(math.sin(6 * t + k)))
        ilac(T, *kam.e(q), 2.15 * kam.z, .3 * math.sin(3 * t + k), "end" if yakin > .4 else "ac", "uz" if yakin > .4 else "gul", t=t, i=k)
        if yakin > .55 and (t * 2 + k * .31) % 1 < .3:   # duvara carpan ilaclar
            patlama(T, *kam.e(q + (np.array([tx, ty]) - q) * .16), ((t * 2 + k * .31) % 1) / .3, 7, 6)
    if t > 1.0:
        isaret(T, "TÜMÖR", 58, 330, *kam.e((tx - 7, ty + 6)), sinir((t - 1.0) / .5), VURGU["tumor"])
    if t > 1.9:
        isaret(T, "İLAÇ", 216, 330, *kam.e((187, 256)), sinir((t - 1.9) / .5), VURGU["ilac"])


# ================================================================ 17. Truva ati
def _alici(T, kam, t, y, parlak=0.0):
    """Hucre zarindaki ozel tutunma yeri (alici)."""
    z = kam.z
    rr = renkler("10304a", "1f7fa8", "3fc0dc", "9cf0f4", "ffffff")
    for s in (-1, 1):
        yy = y + s * 15
        T.boya(serit(kam.e([(X0 + 5, yy), (X0 - 6, yy)]), 2.0 * z), rr, g=1, i=1)
        for k in (-1, 1):
            T.boya(serit(kam.e([(X0 - 6, yy), (X0 - 12, yy + 4 * k)]), 1.7 * z), rr, g=1, i=1)
        if parlak:
            patlama(T, *kam.e((X0 - 10, yy)), parlak, 14, 8)


def truva(T, t, s):
    g = BASLAR["truva"] + t
    kam = _kam(t, [(0, (92, 896, 1.5)), (1.6, (104, 896, 1.85)), (3.6, (126, 896, 1.85)), (5.0, (160, 892, 1.75)), (s, (163, 890, 1.75))])
    z = kam.z
    x = float(ara(t, [(0, 8), (1.9, 70), (2.4, 78), (2.7, 80), (4.5, 166), (4.9, 176), (s, 178)]))
    y = TRUVA_Y
    R = 24
    icte = 2.35 < t < 4.95
    uyan = t > 5.5
    hal = {i: ("mutlu", "ac", (0, 0), 1.0) if uyan else ("ac" if t > 5.0 else "kapali", "gul", (-2, 0), .5) for i in (14, 15, 16)}
    guler = dict(goz="mutlu" if .9 < t < 5 else "ac", agiz="gul")
    ms = alan(T, kam, g, son=3, beyin_=dict(hal=hal), hucreler={TRUVA_K: guler, 6: dict(goz="ac", bak=(-2, 2)), 8: dict(goz="ac", bak=(-2, -2))})
    if t < 2.9:
        _alici(T, kam, g, y, (t - 2.05) / .5)
    if icte and ms.get(TRUVA_K) is not None:             # zardan kesecik olusur, icinde at
        u = sinir((x - 84) / 78)
        renk_ic = KANZ[2] if u < .55 else renk("2a1a4a") if u < .8 else BEYZ[2]
        kesecik(T, kam, x, y, R * yum(t, 2.35, 2.8), ms[TRUVA_K], renk_ic)
    kapak = yum(t, 5.05, 5.4)
    sal = .8 * math.sin(3 * t) if t > 2.2 else 0
    at(T, *(kam.e((x, y - 3)) + (0, sal)), .66 * z / 1.0, t=t, git=x * 2.2, kapak=kapak, bakan=t < 5.45, aci=.03 * math.sin(7 * t) if t < 2 else .05 * math.sin(2 * t))
    if t > 5.35:                                         # ilac disari cikar
        u = hizli(t, 5.35, 6.0)
        p = (karis(176, 217, u), karis(896, 872, u) - 14 * 4 * u * (1 - u) * .6)
        q = kam.e(p)
        ilac(T, q[0], q[1] - 2.5 * abs(math.sin(6 * t)), karis(6, 15, u), .12 * math.sin(4 * t), "mutlu", "ac", t=t)
        patlama(T, *q, (t - 5.4) / .5, 28, 12)
        for k in range(26):                              # konfeti
            w = t - 5.45 - .02 * (k % 5)
            if w > 0:
                a = 2.399 * k
                qx, qy = q[0] + math.cos(a) * 70 * hizli(w, 0, 1.0), q[1] - 20 + math.sin(a) * 60 * hizli(w, 0, 1.0) + 34 * w * w
                T.nokta(int(qx), int(qy), (SARI, VURGU["ilac"], VURGU["beyin"], VURGU["kapi"], VURGU["tumor"])[k % 5], 3 if k % 2 else 2, 2)


# ================================================================ 18. son
def son(T, t, s):
    kam = Kam(*ara(t, [(0, (135, 262, 1.3)), (1.1, (135, 240, 1.0)), (s, (135, 240, 1.0))]))
    don_ = yum(t, s - 1.9, s - 1.0)                      # rontgen perdesi yukari kalkar
    el = yum(t, s - .9, s - .35)
    hapli = t > s - .75
    oda(T, kam, t - s)
    insan(T, kam, t - s, goz="mutlu" if t < s - .7 else "ac", agiz="gul", el=el, bak=(3, 2) if hapli else (0, 0))
    masa(T, kam, t - s)
    if hapli:
        v = yay(t, s - .75, s - .35)
        kapsul(T, *kam.e((203, 306 - 3 * abs(math.sin(5.5 * (t - s))))), max(1, 10 * v), -.5 + .12 * math.sin(5.5 * (t - s)), "mutlu", "ac", t=t)
    if don_ < 1:
        ys = int(karis(492, 0, don_))
        R = Tuval()
        rontgen_zemin(R, kam, t)
        insan(R, kam, t, rontgen=True, el=el, beyin_=dict(goz="mutlu", agiz="ac"), mide_=dict(goz="mutlu"))
        for k in range(5):                               # beynin cevresinde mutlu ilaclar
            a = 1.3 * t + k * 2 * math.pi / 5
            ilac(R, *kam.e((135 + 57 * math.cos(a), 238 + 47 * math.sin(a))), 6 * kam.z, .2 * math.sin(4 * t + k), "mutlu", "ac", t=t, i=k)
        T.px[:ys] = R.px[:ys]
        if don_ > 0 and ys < BOY:
            T.px[max(0, ys - 9):ys][BAYER[max(0, ys - 9):ys, :EN] < .35] = renk("3fb8ff")
            T.px[ys:ys + 2] = BEYAZ_


SAHNE = {f.__name__.rstrip("_"): f for f in (acilis, mide, bagirsak, yolculuk, varis, duvar, fermuar_, sizamaz, ad, korur, seker_, uymaz, sizsa, pompa_,
                                             yuzde, tumor_, truva, son)}
SAHNE.update(arac=arac.sahne(arac.yumurta), onko=arac.sahne(arac.tarama))
