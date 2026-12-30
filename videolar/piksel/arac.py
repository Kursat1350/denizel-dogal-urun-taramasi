# -*- coding: utf-8 -*-
"""Videolarin sonundaki "bunu bilgisayarda hangi arac hesaplar" sahneleri.

Kural (Arat, 30 Aralik 2026): her videoda konuyu hesaplayan EN COK KULLANILAN
arac gosterilir, OnkoSilico alternatif olarak gelir. Araclarin gercek ekrani ya
da logosu cizilmez; ekrandaki hesap semboliktir.
"""
import math

from karakter import *                                   # noqa: F401,F403
from motor import *                                      # noqa: F401,F403

EKRAN = (38, 156, 232, 300)                              # camin kosesi: x0, y0, x1, y1


def dik(x0, y0, x1, y1, k=0):
    return cokgen([(x0 + k, y0), (x1 - k, y0), (x1, y0 + k), (x1, y1 - k), (x1 - k, y1), (x0 + k, y1), (x0, y1 - k), (x0, y0 + k)])


def bilgisayar(T, t, icerik, goz="ac"):
    """Masadaki sevimli bilgisayar; icerik(T, t) yalnizca camin icine cizer."""
    T.gecis([(0, renk("120a2e")), (250, renk("241450")), (384, renk("3a2068")), (480, renk("3a2068"))])
    for k in range(34):                                  # arkada yavas noktalar
        T.nokta((k * 67 + int(3 * t)) % EN, (k * 101) % 370, renk("4a3080"), 1 + k % 2)
    x0, y0, x1, y1 = EKRAN
    T.duz(cokgen([(0, 384), (EN, 384), (EN, BOY), (0, BOY)]), renk("5a3020"), renk("24101c"))
    T.duz(cokgen([(0, 384), (EN, 384), (EN, 388), (0, 388)]), renk("a8643c"))
    for y in (404, 428, 456):
        T.cizgi([(0, y), (EN, y)], renk("45241a"), 1)
    r = renkler("171030", "7a86b8", "b8c4ec", "e4ecff", "ffffff")
    T.boya(dik(112, 336, 158, 376), renkler("171030", "55608c", "8a96c4", "b8c4ec", "ffffff"), g=5, i=2)
    T.boya(dik(84, 372, 186, 384, 3), r, g=3, i=2)
    T.boya(dik(x0 - 11, y0 - 11, x1 + 11, y1 + 40, 7), r, g=4, i=2)
    yuz(T, 135, y1 + 19, 9, goz, "gul", yanak=True)
    T.duz(elips(x1 - 4, y1 + 20, 3), renk("5cf08a") if t % 1 < .6 else renk("2c8a54"), renk("171030"))
    cam = dik(x0, y0, x1, y1, 4)
    T.duz(cam, renk("0c1436"), renk("171030"), 2)
    eski, T.kirp = T.kirp, np.zeros((BOY, EN), bool)
    T.kirp[y0:y1, x0:x1] = True
    icerik(T, t)
    for y in range(y0, y1, 3):                           # eski ekran cizgileri
        T.px[y, x0:x1] = (T.px[y, x0:x1] * .88).astype(np.uint8)
    T.kirp = eski


def izgara(T):
    x0, y0, x1, y1 = EKRAN
    for x in range(x0 + 7, x1, 18):
        T.cizgi([(x, y0), (x, y1)], renk("16245a"), 1)
    for y in range(y0 + 9, y1, 18):
        T.cizgi([(x0, y), (x1, y)], renk("16245a"), 1)


def yumurta(T, t):
    """Haslanmis yumurta grafigi: sariya dusen molekul icin 'beyne gecer' denir."""
    izgara(T)
    u = yay(t, .3, .9)
    if u <= 0:
        return
    a = np.arange(48) / 48 * 2 * math.pi
    ak = np.stack([135 + 88 * u * np.cos(a) * (1 + .05 * np.sin(2 * a + 1)), 226 + 60 * u * np.sin(a) * (1 + .05 * np.cos(3 * a))], 1)
    T.boya(cokgen(ak), renkler("3a4c80", "b8c4e4", "f4f0e4", "ffffff", "ffffff"), g=5, i=2)
    v = yay(t, .7, 1.2)
    if v > 0:
        T.boya(elips(103, 230, 40 * v, 33 * v), renkler("b86a14", "f0a428", "ffcc48", "ffe88c", "ffffff"), g=4, i=3)
        T.duz(elips(90, 215, 7 * v, 4 * v, -.5), renk("fff6cc"))
    if t > 1.2:
        T.yazi("GEÇER", 103, 247, renk("7cf09c"), say=int((t - 1.2) * 20))
        T.yazi("GEÇEMEZ", 181, 247, renk("ff9aa8"), say=int((t - 1.4) * 20))
    for k, (hx, hy, bas) in enumerate(((103, 222, 1.9), (183, 222, 3.4))):
        w = sinir((t - bas) / .75)
        if w <= 0:
            continue
        x, y = karis(135, hx, w), karis(140, hy, w) - 26 * math.sin(math.pi * w)
        oturdu = t > bas + .75
        s = 1.6 * abs(math.sin(5 * t)) * (oturdu and k == 0)
        ilac(T, round(x), round(y - s), 9, .5 * (1 - w), ("mutlu" if k == 0 else "ac") if oturdu else "ac",
             ("ac" if k == 0 else "uz") if oturdu else "gul", t=t, i=k)
        patlama(T, hx, hy, (t - bas - .75) / .3, 19, 9, c=("5cf08a", "ffffff") if k == 0 else ("ff7a8c", "ffffff"))


def tarama(T, t):
    """Yan yana molekuller; isik gectikce her birinin sonuc cubugu dolar."""
    izgara(T)
    x0, y0, x1, y1 = EKRAN
    isin = karis(x0 - 6, x1 + 10, yum(t, .7, 2.7))
    boy = (30, 52, 18, 40)
    for k, h in enumerate(boy):
        x = 62 + 48.7 * k
        v = yay(t, .1 + .1 * k, .5 + .1 * k)
        gec_ = isin > x
        u = hizli(t, .7 + .5 * k + .2, 1.3 + .5 * k)
        y = 192 - (3 * abs(math.sin(5 * t + k)) if gec_ else 0)
        if v > 0:
            ilac(T, round(x), round(y), 10 * v, .1 * math.sin(3 * t + k), "mutlu" if gec_ else "ac", "ac" if gec_ else "gul", t=t, i=k)
        T.duz(dik(round(x) - 9, 224, round(x) + 9, 288, 2), renk("16245a"), renk("3a56a8"))
        if u > 0 and h * u > 5:
            r = [renkler("0c3c2c", "28a868", "5cf08a", "b4ffc8", "ffffff"), renkler("5a3c10", "d89428", "ffc848", "ffec9c", "ffffff")][h < 25]
            T.boya(dik(round(x) - 7, round(286 - h * u), round(x) + 7, 286, 1), r, g=2, i=1, kontur=False)
    if x0 < isin < x1:
        T.duz(dik(int(isin) - 1, y0, int(isin) + 1, y1), renk("c4fbff"))
        T.benekle(dik(int(isin) - 12, y0, int(isin) - 2, y1), renk("3fb8ff"), .3)


def sahne(icerik):
    return lambda T, t, s: bilgisayar(T, t, icerik, "mutlu" if t > s - 1.3 else "ac")


def cep(T, t):
    """Yerlestirme (docking): molekuller proteinin cebine denenir, uyan oturur."""
    izgara(T)
    x0, y0, x1, y1 = EKRAN
    r = renkler("1c1050", "5a48b8", "8c7cf0", "c0b4ff", "ffffff")
    p = egri([(44, 304), (46, 246), (66, 226), (92, 232), (106, 238), (110, 258), (122, 272), (148, 272), (160, 258), (164, 238), (178, 230), (206, 224), (224, 248), (228, 304)], 5)
    T.boya(cokgen(p), r, g=4, i=3)
    yuz(T, 78, 262, 8, "mutlu" if t > 4.7 else "ac", "ac" if t > 4.7 else "gul", (2, -1), yanak=True)
    for k, bas in enumerate((.3, 1.7, 3.1)):
        w = t - bas
        if w < 0:
            continue
        if k < 2:                                        # uymayanlar seker, sonra yana dizilir
            u = yavas(w, .1, .6)
            g = hizli(w, .6, 1.2)
            x = karis(135, (62, 206)[k], g)
            y = karis(karis(150, 228, u), 186, g)
            b = 15 - 1 * k
            if k == 0:
                seker(T, round(x), round(y), b + 3, .3 * g, "ac" if g < .2 else "x", "uz", t=t)
            else:
                mikrop(T, round(x), round(y), b, t, "ac", "uz", k)
            patlama(T, 135, 240, (w - .6) / .3, 24, 9, c=("ff7a8c", "ffffff"))
        else:
            u = yavas(w, .2, 1.0)
            y = karis(158, 251, u)
            ilac(T, 135, round(y), 13, .25 * math.sin(5 * t) * (1 - u), "mutlu" if u == 1 else "ac", "ac" if u == 1 else "gul", t=t)
            patlama(T, 135, 250, (w - 1.0) / .45, 32, 12, c=("5cf08a", "ffffff"))
