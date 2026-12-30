# -*- coding: utf-8 -*-
"""Hedef protein videosunun sahneleri (yazilar: hedef-protein-nedir.json)."""
import math

import numpy as np

import arac
from insan import *                                      # noqa: F401,F403
from karakter import *                                   # noqa: F401,F403
from motor import *                                      # noqa: F401,F403

BEYAZ_, SARI = renk("fffdf0"), renk("ffe04a")
VURGU = {"ilac": renk("ffb347"), "hedef": renk("ff8a9c"), "protein": renk("c0a8ff"), "haber": renk("ffe04a"), "tumor": renk("ff7aa0"),
         "cep": renk("8ff0ff"), "sari": SARI, "arac": renk("8ff0ff"), "iyi": renk("7cf09c")}
PROT = renkler("1c1050", "5a48b8", "8c7cf0", "c0b4ff", "ffffff")
CAMG = renkler("0c3c4c", "1c8c94", "48ccc0", "a0f4e0", "ffffff")
PEMBE = renkler("501840", "b83c88", "f070b8", "ffb0dc", "ffffff")
YES = renkler("0c3c2c", "28a868", "5cd88a", "b4ffc8", "ffffff")
TUM = renkler("3c0828", "8c1c50", "d03c78", "ff80a8", "ffc8d8")
SOLUK = renkler("20203c", "44486c", "686c94", "9498bc", "c4c8e0")


def protein(T, x, y, r, pal=PROT, goz="ac", agiz="gul", t=0.0, bak=(0, 0), aci=0.0, cep=1.0):
    """Katlanmis protein: tepesinde ilacin oturdugu cep (cep: derinligi 0..1)."""
    c = 1 - cep
    p = egri([(-.98, .1), (-.92, -.52), (-.6, -.86), (-.36, -.74), (-.3, -.32 - .5 * c), (0, -.16 - .7 * c), (.3, -.32 - .5 * c), (.36, -.74), (.62, -.88), (.95, -.5),
              (1.0, .14), (.72, .74), (.1, .95), (-.6, .8)], 5) * r
    p = p * (1 + .012 * math.sin(3 * t))
    T.boya(cokgen(don(p, aci) + (x, y)), pal, g=r * .13, i=r * .07)
    for k in range(3):                                   # katlanma cizgileri
        q = np.array([(-.72 + .1 * k, .12 + .2 * k), (-.56 + .1 * k, .3 + .17 * k), (-.34 + .1 * k, .36 + .17 * k)]) * r
        T.cizgi(egri(don(q, aci) + (x, y), 4, False), pal[1], max(1, int(r * .05)))
    e = don([(.1, .28)], aci)[0] * r
    yuz(T, x + e[0], y + e[1], r * .3, goz, agiz, bak, yanak=True)


def zemin(T, t, a="0c1c40", b="1c3c78", n="2c549c"):
    T.gecis([(0, renk(a)), (260, renk(b)), (480, renk(a))])
    for k in range(26):
        x, y = (k * 71 + 7 * t) % 300 - 15, (k * 113 + 5 * t * (1 + k % 3)) % 500 - 10
        T.duz(elips(x, y, 2 + k % 6), renk(n))


def zar(T, y, t, x0=0, x1=EN):
    """Hucre zari: iki sira yuvarlak bas, aralarinda kuyruklar."""
    T.duz(cokgen([(x0, y + 2), (x1, y + 2), (x1, y + 34), (x0, y + 34)]), renk("c87c50"))
    for k in range(int(x0 // 13), int(x1 // 13) + 2):
        x = k * 13 + 3
        d = 1.5 * math.sin(2 * t + k * .7)
        for w in (-2, 2):
            T.cizgi([(x + w, y + 5 + d), (x + w - 1, y + 16)], renk("8c4830"), 1)
            T.cizgi([(x + w, y + 31 + d), (x + w + 1, y + 20)], renk("8c4830"), 1)
        for yy in (y, y + 36):
            T.boya(elips(x, yy + d, 6), renkler("4a1c24", "d88858", "ffb888", "ffe0c0", "ffffff"), g=2, i=1)


def anten(T, x, y, t, pal=PROT, acik=0.0, goz="ac", agiz="gul", durdu=False, b=1.0):
    """EGFR: disarida catal bas, zardan gecen sap, icerde calisan bolum (y: zarin ustu)."""
    if acik > 0:                                         # calisirken cevresi parlar
        for k in range(10):
            a = k * math.pi / 5 + 2 * t
            r = 40 * b + 4 * math.sin(9 * t + k)
            T.cizgi([(x + r * math.cos(a), y + 84 * b + r * .85 * math.sin(a)), (x + (r + 7) * math.cos(a), y + 84 * b + (r + 7) * .85 * math.sin(a))], SARI, 2)
    T.boya(serit([(x, y - 26 * b), (x, y + 64 * b)], 6 * b), pal, g=2, i=1)
    for s in (-1, 1):
        T.boya(serit(egri([(x, y - 24 * b), (x + s * 17 * b, y - 36 * b), (x + s * 22 * b, y - 60 * b)], 5, False), 8 * b, 9.5 * b), pal, g=3, i=2)
    T.boya(elips(x, y - 25 * b, 11 * b, 9 * b), pal, g=2, i=2)
    protein(T, x, y + 90 * b, 30 * b, pal, goz, agiz, t, aci=-.0)


def haberci(T, x, y, r, t, k=0):
    """Buyume faktoru: haberi getiren sari yuvarlak (mektup rozetli)."""
    T.boya(elips(x, y, r, r * .92), renkler("5a3c08", "d8a020", "ffe04a", "fff4a0", "ffffff"), g=r * .25, i=r * .12)
    yuz(T, x, y - 1, r * .5, "mutlu", "gul", yanak=True)


def cekirdek(T, x, y, r, t, goz="kapali", parlak=False, pal=None):
    T.boya(elips(x, y, r * 1.25, r), renkler("28104c", "5c2c90", "8c50c8", "bc8cf0", "ffffff") if pal is None else pal, g=r * .15, i=r * .07)
    yuz(T, x, y - r * .1, r * .26, goz, "ac" if parlak else "gul", yanak=True)


def nisan(T, x, y, r, u, t):
    """Hedef isareti: donen dort kose ve halka."""
    if u <= 0:
        return
    R = r * (2 - u)
    for k in range(4):
        a = .6 * t + k * math.pi / 2
        q = np.linspace(a, a + 1.0, 8)
        T.cizgi(np.stack([x + R * np.cos(q), y + R * np.sin(q)], 1), renk("ff5a78"), 3, kontur=SIYAH)
        T.cizgi([(x + (R - 6) * math.cos(a + .5), y + (R - 6) * math.sin(a + .5)), (x + (R + 8) * math.cos(a + .5), y + (R + 8) * math.sin(a + .5))], BEYAZ_, 2)


# ================================================================ sahneler
_YER = [(k * 2.39996, .25 + .75 * ((k * .618) % 1)) for k in range(26)]


def _govde(T, t, kam, goz="ac"):
    rontgen_zemin(T, kam, t)
    insan(T, kam, t, rontgen=True, el=0, beyin_=dict(goz=goz, agiz="gul"), mide_=dict(goz="mutlu"))


def acilis(T, t, s):
    kam = Kam(*ara(t, [(0, (135, 286, 1.0)), (s, (135, 288, 1.02))]))
    _govde(T, t, kam)
    x, y = kam.e((135 + 3 * math.sin(2 * t), 330))
    r = 25 + 2 * math.sin(4 * t)
    T.duz(elips(x, y, r + 11), renk("0a1236"), SARI, 2)
    ilac(T, round(x), round(y), r * .72, .12 * math.sin(3 * t), "buyuk", "o", (3 * math.sin(2.4 * t), 0), t=t)
    for k, (dx, dy) in enumerate(((-62, -34), (62, -40), (-70, 30), (72, 26))):
        if math.sin(3 * t + k * 1.6) > -.4:              # cevresinde soru isaretleri
            T.yazi("?", x + dx, y + dy + 3 * math.sin(4 * t + k), SARI, kat=2)


def dagil(T, t, s):
    kam = Kam(*ara(t, [(0, (135, 288, 1.02)), (1.4, (135, 292, .92)), (s, (135, 292, .9))]))
    _govde(T, t, kam, "mutlu")
    for k, (a, q) in enumerate(_YER):
        u = hizli(t, .3 + .05 * k, 1.8 + .05 * k)
        hx = 135 + 58 * q * math.cos(a)
        hy = (214 + 30 * math.sin(a) * q) if k % 4 == 0 else 312 + 200 * ((k * .755) % 1)
        x, y = kam.e((karis(135, hx, u), karis(330, hy, u)))
        ilac(T, round(x + 2 * math.sin(2 * t + k)), round(y + 2 * math.cos(2.3 * t + k)), 7, .3 * math.sin(2 * t + k), "ac" if k % 3 else "mutlu", "gul", t=t, i=k)


def tutun(T, t, s):
    zemin(T, t)
    zar(T, 376, t)
    T.duz(cokgen([(0, 418), (EN, 418), (EN, 480), (0, 480)]), renk("5c2c6c"))
    otur = t > 2.7
    protein(T, 46, 352, 34, CAMG, "ac", "gul", t, (1, -1), cep=.12)
    protein(T, 224, 352, 34, YES, "ac", "gul", t, (-1, -1), cep=.12)
    protein(T, 135, 346, 42, PROT, "mutlu" if otur else "ac", "ac" if otur else "gul", t, (0, -1))
    p = ara(t, [(.0, (20, 190)), (.8, (46, 304)), (1.2, (110, 230)), (1.8, (222, 304)), (2.2, (170, 226)), (2.75, (135, 320))])
    for an, x in ((.8, 46), (1.8, 222)):
        patlama(T, x, 318, (t - an) / .3, 20, 8, c=("ff7a8c", "ffffff"))
    ilac(T, round(p[0]), round(p[1]), 14, 0 if otur else .2 * math.sin(6 * t), "mutlu" if otur else "ac", "ac" if otur else "gul", t=t)
    patlama(T, 135, 318, (t - 2.75) / .5, 36, 12, c=("5cf08a", "ffffff"))
    nisan(T, 135, 336, 62, yay(t, 3.0, 3.5) if t > 3 else 0, t)


def katlan(T, t, s):
    """Boncuk zinciri katlanip protein olur."""
    zemin(T, t, "180c3c", "3c2474", "503490")
    n = 26
    u = yum(t, .7, 2.0)
    i = np.arange(n)
    duz = np.stack([-20 + i * 12.4, 270 + 24 * np.sin(i * .55 + 3 * t)], 1)
    a = i * 2.39996
    top = np.stack([135 + 9.5 * np.sqrt(i) * np.cos(a), 270 + 9.5 * np.sqrt(i) * np.sin(a)], 1)
    p = duz + (top - duz) * u
    v = yay(t, 2.0, 2.6)
    if v < .9:
        T.cizgi(p, renk("fff0c0"), 3, kontur=SIYAH)
        for k in range(n):
            T.boya(elips(*p[k], 8.5), (PROT, CAMG, PEMBE, YES)[k % 4], g=2, i=2)
            yuz(T, p[k, 0], p[k, 1] - 1, 4, "ac", "gul")
    if v > 0:
        protein(T, 135, 276, 66 * v, PROT, "mutlu", "ac", t)
        patlama(T, 135, 270, (t - 2.1) / .5, 82, 14)


def _haber(T, x, t, ilk, son_=406):
    """Icerideki bolumden cekirdege kosan haber kivilcimlari."""
    for k in range(5):
        w = ((t - ilk) * 1.3 + k / 5) % 1
        if t > ilk + w / 1.3:
            y = karis(352, son_, w)
            T.duz(cokgen([(x + 7 * math.sin(k * 2 + w * 6), y - 5), (x + 5 + 7 * math.sin(k * 2 + w * 6), y), (x + 7 * math.sin(k * 2 + w * 6), y + 5), (x - 5 + 7 * math.sin(k * 2 + w * 6), y)]),
                  SARI, SIYAH)


def _ic(T, y=246):
    T.gecis([(0, renk("0c1c40")), (y, renk("1c3c78")), (y + 1, renk("6c3468")), (480, renk("40184c"))])


def egfr(T, t, s):
    _ic(T)
    zar(T, 226, t)
    w = yay(t, 1.4, 1.9)
    acik = float(t > 1.9)
    cekirdek(T, 135, 440, 36, t, "mutlu" if t > 2.8 else "kapali", t > 2.8)
    if acik:
        _haber(T, 135, t, 1.9)
    anten(T, 135, 226, t, PROT, acik, "mutlu" if acik else "ac", "ac" if acik else "gul")
    haberci(T, round(karis(248, 135, w)), round(karis(130, 170, w)), 15, t)
    patlama(T, 135, 172, (t - 1.8) / .4, 26, 10)
    if t > 2.9:                                          # hucre cogalir: yanlarda kucuk hucreler
        for k in range(4):
            v = yay(t, 2.9 + .3 * k, 3.4 + .3 * k)
            if v > 0:
                x, y = (30, 240, 46, 226)[k], (322, 322, 392, 392)[k]
                T.boya(elips(x, y, 21 * v, 19 * v), renkler("4a1c24", "d88858", "ffb888", "ffe0c0", "ffffff"), g=3, i=2)
                yuz(T, x, y - 2, 8 * v, "mutlu", "ac", yanak=True)


def tumor(T, t, s):
    _ic(T)
    zar(T, 226, t)
    cekirdek(T, 135, 440, 38, t, "x", False, TUM)
    for j, x in enumerate((48, 135, 222)):
        v = yay(t, .2 + .25 * j, .7 + .25 * j)
        if v > 0:
            _haber(T, x, t, .8 + .2 * j, 420)
            anten(T, x, 226, t, TUM, 1.0 if t > .8 + .2 * j else 0, "kiz", "dis", b=.9 * min(v, 1))
    for k in range(9):                                   # yagmur gibi haber
        w = (t * .9 + k * .37) % 1
        haberci(T, 24 + (k * 83) % 226, round(karis(112, 176, w)), 6, t)


def yuzde(T, t, s):
    T.gecis([(0, renk("240c30")), (240, renk("4a1848")), (480, renk("240c30"))])
    n = int(sinir((t - .8) / 1.6) * 57)
    for k in range(100):
        i, j = k % 10, k // 10
        x, y = 135 + (i - 4.5) * 20, 246 + (j - 4.5) * 19
        v = yay(t, .02 * (i + j), .02 * (i + j) + .3)
        if v <= 0:
            continue
        dolu = k < n
        a = np.arange(12) / 12 * 2 * math.pi
        rr = 8.2 * v * (1 + .12 * np.cos(3 * a + k))
        z = 1.5 * abs(math.sin(5 * t + .5 * (i + j))) if dolu else 0
        T.boya(cokgen(np.stack([x + rr * np.cos(a), y - z + rr * np.sin(a)], 1)), TUM if dolu else SOLUK, g=2, i=1)
        yuz(T, x, y - z - 1, 4, "kiz" if dolu else "kapali", "uz" if dolu else "gul")


def cep(T, t, s):
    zemin(T, t, "180c3c", "3c2474", "503490")
    r = float(ara(t, [(0, 54), (1.2, 92), (s, 97)]))
    protein(T, 135, 300, round(r), PROT, "ac", "gul", t, (0, -3 if t > 1.3 else 0))
    if t > 1.3:                                          # cebi gosteren parlak halka ve ok
        q = 3 * math.sin(5 * t)
        ex, ey = 135, 300 - .52 * r
        if math.sin(7 * t) > -.5:
            for k in range(16):
                a = k * math.pi / 8 + t
                T.nokta(int(ex + .42 * r * math.cos(a)), int(ey + .42 * r * math.sin(a)), renk("8ff0ff"), 3)
        T.duz(cokgen([(ex - 5, 150 + q), (ex + 5, 150 + q), (ex + 5, 178 + q), (ex + 13, 178 + q), (ex, 194 + q), (ex - 13, 178 + q), (ex - 5, 178 + q)]), renk("8ff0ff"), SIYAH, 2)


def otur(T, t, s):
    _ic(T, 190)
    zar(T, 168, t)
    bitti = t > 2.4
    if t < 2.4:
        _haber(T, 135, t, -2, 440)
    cekirdek(T, 135, 452, 34, t, "kapali" if t > 3.0 else "x", False, None if t > 3.0 else TUM)
    T.boya(serit([(135, 160), (135, 270)], 9), PROT if bitti else TUM, g=2, i=2)
    if not bitti:
        for k in range(12):
            a = k * math.pi / 6 + 2 * t
            T.cizgi([(135 + 74 * math.cos(a), 318 + 66 * math.sin(a)), (135 + 84 * math.cos(a), 318 + 75 * math.sin(a))], SARI, 2)
    tit = 2 * math.sin(40 * t) if 2.2 < t < 2.7 else 0
    protein(T, 135 + tit, 326, 62, SOLUK if t > 3.0 else PROT if bitti else TUM, "kapali" if t > 3.0 else "buyuk" if bitti else "kiz", "gul" if t > 3 else "o" if bitti else "dis", t)
    p = ara(t, [(.3, (292, 200)), (1.5, (196, 222)), (2.4, (135, 289))])
    ilac(T, round(p[0] + tit), round(p[1]), 20, 0 if bitti else .15 * math.sin(5 * t), "mutlu" if bitti else "ac", "ac" if bitti else "gul", (-2, 1) if not bitti else (0, 0), t=t)
    patlama(T, 135, 290, (t - 2.4) / .5, 48, 14, c=("5cf08a", "ffffff"))
    if t > 3.0:
        uyku(T, 184, 300, t)


def yollar(T, t, s):
    _ic(T)
    zar(T, 226, t)
    ac_ = t > 1.6
    cekirdek(T, 135, 440, 38, t, "kiz" if ac_ else "kapali", False, TUM if ac_ else None)
    anten(T, 72, 226, t, SOLUK, 0, "kapali", "gul")
    ilac(T, 72, 291, 9, 0, "ac" if ac_ else "mutlu", "o" if ac_ else "gul", (2, 0), t=t)
    if ac_:
        _haber(T, 196, t, 1.6, 424)
    v = yay(t, .8, 1.3)
    if v > 0:
        anten(T, 196, 226, t, PEMBE, float(ac_), "kiz", "dis", b=min(v, 1.05))
        w = yay(t, 1.2, 1.6)
        haberci(T, round(karis(280, 196, w)), round(karis(130, 170, w)), 13, t)


def yan(T, t, s):
    zemin(T, t)
    zar(T, 386, t)
    T.duz(cokgen([(0, 428), (EN, 428), (EN, 480), (0, 480)]), renk("5c2c6c"))
    o = t > 2.2
    protein(T, 76, 352, 44, PROT, "mutlu", "gul", t)
    ilac(T, 76, 326, 14, 0, "mutlu", "ac", t=t)
    protein(T, 200, 352, 44, CAMG, "x" if o else "ac", "uz" if o else "gul", t, (0, -2))
    p = ara(t, [(.4, (200, 130 + 40)), (1.4, (170, 236)), (2.2, (200, 326))])
    ilac(T, round(p[0]), round(p[1]), 14, 0 if o else .2 * math.sin(5 * t), "ac", "o" if o else "gul", t=t, i=1)
    patlama(T, 200, 326, (t - 2.2) / .4, 36, 11, c=("ff7a8c", "ffffff"))
    if o and math.sin(8 * t) > -.5:                      # uyari ucgeni
        y = 246
        T.duz(cokgen([(200, y - 20), (222, y + 16), (178, y + 16)]), SARI, SIYAH, 2)
        T.duz(cokgen([(198, y - 7), (202, y - 7), (202, y + 5), (198, y + 5)]), SIYAH)
        T.nokta(198, y + 8, SIYAH, 5, 4)


def son(T, t, s):
    geri = yum(t, s - .9, s - .1)
    zemin(T, t)
    zar(T, 376, t)
    T.duz(cokgen([(0, 418), (EN, 418), (EN, 480), (0, 480)]), renk("5c2c6c"))
    protein(T, 135, 326, 60, PROT, "mutlu", "ac", t)
    ilac(T, 135, round(290 - 2 * abs(math.sin(4 * t))), 20, 0, "mutlu", "ac", t=t)
    nisan(T, 135, 312, 84, yay(t, .3, .9), t)
    if geri > 0:
        A = Tuval()
        acilis(A, max(0, t - s), 4.4)
        T.px = gec(T.px, A.px, geri)


SAHNE = {f.__name__: f for f in (acilis, dagil, tutun, katlan, egfr, tumor, yuzde, cep, otur, yollar, yan, son)}
SAHNE.update(arac=arac.sahne(arac.cep), onko=arac.sahne(arac.tarama))
