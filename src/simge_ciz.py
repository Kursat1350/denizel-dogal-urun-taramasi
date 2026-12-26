#!/usr/bin/env python3
"""simge_ciz.py — LOGONUN TEK KAYNAGI: sedefli kabuk (A80).

Logo iki yerde duruyor ve ikisi de buradan uretiliyor:

  * docs/simge.js   basliktaki isaret. Renkleri `temalar.css`ten
                    (`--simge-1..5`, `--simge-kenar`), yani temayla degisir.
                    Betigin yalniz CIZIM bolumu yazilir, gerisi elle.
  * docs/simge.svg  tarayici sekmesindeki kucuk hali. Tarayici onu tek
                    basina yukler, sayfanin degiskenlerini goremez;
                    rengini isletim sisteminin acik/koyu ayarindan secer.
                    Daha az oda, daha kalin cizgi: 16 pikselde ayrinti
                    camurlasiyor.

SEKIL: ortadan kesilmis notilus. Kabuk logaritmik sarmal (tur basina
2,75 kat buyur), odalar sabit aciyla ilerler; ortadaki altigen benzen
halkasi. Arat dort yeni cizim arasindan secti (26 Aralik 2026).

    py -3 src/simge_ciz.py             iki dosyayi yazar, bes hedef
                                       klasorune kopyalar
    py -3 src/simge_ciz.py --denetle   yazmaz; dosyalar guncel degilse 1
    py -3 src/simge_ciz.py --resim     favicon.ico ve apple-touch-icon.png
                                       (Chrome ve Pillow gerekir)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from math import cos, exp, log, pi, sin
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DOCS = KOK / "docs"
BAS, SON = "  /* CIZIM BASI */", "  /* CIZIM SONU */"

# Sekme simgesinin renkleri (icten disa bes durak + kabuk cizgisi).
# Acik olan `temalar.css`teki varsayilanla, koyu olan `koyu` ile ayni;
# `tests/test_simge.py` karsilastiriyor.
ACIK = ("#ff8a5c", "#f2557a", "#6a55c8", "#1c7fb0", "#0d4a7a", "#0b3b63")
KOYU = ("#ffb27a", "#ff7d95", "#a48bff", "#58b7f2", "#3a7fd0", "#a6c5ea")
ZEMIN = ("#fafafa", "#15161a")


def _s(v):
    return f"{v:.1f}".rstrip("0").rstrip(".").replace("-0", "0", 1) \
        if abs(v) < 0.05 else f"{v:.1f}".rstrip("0").rstrip(".")


def _n(p):
    return f"{_s(p[0])} {_s(p[1])}"


def _egri(ps, ilk="M"):
    """Noktalardan gecen yumusak egri (Catmull-Rom -> Bezier)."""
    yol = ilk + _n(ps[0])
    for i in range(len(ps) - 1):
        a, b, c, d = (ps[max(i - 1, 0)], ps[i], ps[i + 1],
                      ps[min(i + 2, len(ps) - 1)])
        yol += (f"C{_n((b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6))}"
                f" {_n((c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6))}"
                f" {_n(c)}")
    return yol


def geometri(kucuk: bool) -> dict:
    """Butun sekiller; renk yok, yalniz `ton` (0 = ic, 1 = dis)."""
    tur = 2 * pi
    b, son = log(2.75) / tur, tur * 2.6
    R = 53.0
    a, donus = R / exp(b * son), -0.42 - son

    def r(t):
        return a * exp(b * t)

    def n(yaricap, t):
        return (yaricap * cos(t + donus), yaricap * sin(t + donus))

    def yay(t0, t1, ic, adet):
        kay = tur if ic else 0
        return [n(r(t0 + (t1 - t0) * k / adet - kay), t0 + (t1 - t0) * k / adet)
                for k in range(adet + 1)]

    def bolme(t, bel=-0.34, u0=0.0, u1=1.0):
        """Iki oda arasindaki kavisli duvar (distan ice)."""
        cik = []
        for k in range(7):
            u = u0 + (u1 - u0) * k / 6
            cik.append(n(r(t) * (1 - u) + r(t - tur) * u, t + bel * sin(pi * u)))
        return cik

    adim = tur / (9 if kucuk else 13)
    agiz = son - tur * 0.27                # son odanin (hayvanin yeri) basi
    acilar, t = [], agiz
    while r(t) > (9.5 if kucuk else 6.6):
        acilar.append(t)
        t -= adim
    acilar.reverse()

    sedef = (_egri(yay(agiz, son, False, 6)) + _egri(bolme(son, 0.16), "L")
             + _egri(yay(son, agiz, True, 6), "L")
             + _egri(bolme(agiz)[::-1], "L") + "Z")
    cizgi = [_egri(bolme(agiz + (son - agiz) * (0.12 + 0.145 * q),
                         -(0.3 - 0.075 * q), 0.04, 0.96)) for q in range(1, 6)]
    odalar = []
    m = len(acilar) - 1
    for i in range(m):
        t0, t1 = acilar[i], acilar[i + 1]
        odalar.append({
            "d": (_egri(yay(t0, t1, False, 2)) + _egri(bolme(t1), "L")
                  + _egri(yay(t1, t0, True, 2), "L")
                  + _egri(bolme(t0)[::-1], "L") + "Z"),
            "ton": 0.02 + 0.93 * i / (m - 1),
            "kal": (2.2 if kucuk else 1.0) * (0.35 + 0.65 * r(t1) / R),
            "isik": n(r(t0) * 0.8, t0 - 0.2) + n(r(t1) * 0.8, t1 - 0.1)})
    kal = 0.055 if kucuk else 0.035
    N = 40
    dis = [n(r(acilar[0] + (son - acilar[0]) * k / N) * (1 + kal),
             acilar[0] + (son - acilar[0]) * k / N) for k in range(N + 1)]
    ic = [n(r(acilar[0] + (son - acilar[0]) * k / N) * 0.988,
            acilar[0] + (son - acilar[0]) * k / N) for k in range(N, -1, -1)]
    h = r(acilar[0]) * 1.02
    kose = [(h * cos(pi / 6 + 0.1 + k * pi / 3), h * sin(pi / 6 + 0.1 + k * pi / 3))
            for k in range(6)]
    xs, ys = [p[0] for p in dis], [p[1] for p in dis]
    boy = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.03
    kutu = ((max(xs) + min(xs) - boy) / 2, (max(ys) + min(ys) - boy) / 2, boy, boy)
    return {"kutu": " ".join(_s(v) for v in kutu), "sedef": sedef,
            "sedef_yon": n(r(agiz) * 0.8, agiz) + n(R * 0.75, son),
            "cizgi": cizgi, "odalar": odalar,
            "duvar": _egri(dis) + _egri(ic, "L") + "Z",
            "altigen": "M" + "L".join(_n(p) for p in kose) + "Z", "kose": kose}


def _ton(t):
    """0..1 -> (durak, sonraki durak, yuzde)."""
    x = max(0.0, min(1.0, t)) * 4
    i = min(int(x), 3)
    return i + 1, i + 2, round((x - i) * 100)


def js_bolumu() -> str:
    g = geometri(False)

    def j(v):
        return json.dumps(v, separators=(", ", ": "))

    sat = [BAS + "   /* src/simge_ciz.py yazar; elle degistirme */",
           f"  var KUTU = {j(g['kutu'])};",
           f"  var SEDEF = {j(g['sedef'])};",
           f"  var SEDEF_YON = {j([round(v, 1) for v in g['sedef_yon']])};",
           "  var CIZGI = [\n    " + ",\n    ".join(j(c) for c in g["cizgi"]) + "\n  ];",
           "  /* her oda: yol, ara cizgi kalinligi, renk (durak, durak, %), isik yonu */",
           "  var ODA = ["]
    sat.append(",\n".join(
        f"    [{j(o['d'])},\n      {o['kal']:.2f}, {j(list(_ton(o['ton'])))}, "
        f"{j([round(v, 1) for v in o['isik']])}]" for o in g["odalar"]))
    sat += ["  ];", f"  var DUVAR = {j(g['duvar'])};",
            f"  var ALTIGEN = {j(g['altigen'])};",
            f"  var KOSE = {j([[round(v, 1) for v in k] for k in g['kose']])};", SON]
    return "\n".join(sat)


def _hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))


def _kar(a, b, t):
    return tuple(x * (1 - t) + y * t for x, y in zip(a, b))


def _renk(palet, t):
    i, k, y = _ton(t)
    return _kar(_hx(palet[i - 1]), _hx(palet[k - 1]), y / 100)


def _yaz(c):
    return "#%02x%02x%02x" % tuple(round(v) for v in c)


def svg_dosyasi() -> str:
    g = geometri(True)
    beyaz, siyah = (255, 255, 255), (0, 0, 0)

    def kurallar(p, zemin):
        k = [f".o{i}{{fill:{_yaz(_renk(p, o['ton']))}}}"
             for i, o in enumerate(g["odalar"])]
        for i, (t, hedef, oran) in enumerate((
                (1, siyah, .3), (.86, siyah, 0), (.6, beyaz, .45),
                (.15, beyaz, .66), (0, beyaz, .8))):
            k.append(f".s{i}{{stop-color:{_yaz(_kar(_renk(p, t), hedef, oran))}}}")
        k.append(f".z{{stroke:{zemin}}}.k{{fill:{p[5]}}}"
                 f".h{{fill:{_yaz(_kar(_hx(p[0]), beyaz, .25))};stroke:{p[0]}}}")
        return "".join(k)

    x = [_s(v) for v in g["sedef_yon"]]
    dur = "".join(f'<stop class="s{i}" offset="{o}"/>'
                  for i, o in enumerate((0, .3, .62, .85, 1)))
    oda = "\n".join(f'<path class="o{i} z" stroke-width="{o["kal"]:.1f}" d="{o["d"]}"/>'
                    for i, o in enumerate(g["odalar"]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="{g['kutu']}" role="img" aria-label="OnkoSilico">
<title>OnkoSilico</title>
<!-- src/simge_ciz.py URETIR, elle degistirme. Sekme simgesi SAYFANIN
     temasini goremez: tarayici bu dosyayi tek basina yukluyor, sayfanin
     CSS degiskenleri burada yok. Renk, isletim sisteminin acik/koyu
     ayarina gore secilir; basliktaki isaret (simge.js) temayi izler. -->
<style>
{kurallar(ACIK, ZEMIN[0])}
@media (prefers-color-scheme: dark) {{
{kurallar(KOYU, ZEMIN[1])}
}}
</style>
<defs><linearGradient id="s" gradientUnits="userSpaceOnUse" x1="{x[0]}" y1="{x[1]}" x2="{x[2]}" y2="{x[3]}">{dur}</linearGradient></defs>
<g stroke-linejoin="round">
<path fill="url(#s)" d="{g['sedef']}"/>
{oda}
<path class="k" d="{g['duvar']}"/>
<path class="z" fill="none" stroke-width="4" d="{g['altigen']}"/>
<path class="h" stroke-width="2.4" d="{g['altigen']}"/>
</g>
</svg>
"""


def js_dosyasi(eski: str) -> str:
    i, k = eski.index(BAS), eski.index(SON) + len(SON)
    return eski[:i] + js_bolumu() + eski[k:]


def resimler() -> None:
    """SVG simgeyi bilmeyen tarayicilar ve iPhone ana ekrani icin."""
    from PIL import Image
    chrome = next(p for p in (
        Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
        Path("/usr/bin/google-chrome")) if p.exists())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as g:
        g = Path(g)
        # Koyu kurali cikariliyor: yoksa resim, uretildigi bilgisayarin
        # koyu ayarini alir (26 Aralik 2026'da oyle oldu).
        (g / "acik.svg").write_text(re.sub(
            r"@media \(prefers-color-scheme: dark\) \{.*?\n\}\n", "",
            svg_dosyasi(), flags=re.S), encoding="utf-8")

        def cek(boy, pay, zemin):
            (g / "a.html").write_text(
                f'<body style="margin:0;background:{zemin}"><img style="display:'
                f'block;box-sizing:border-box;padding:{pay}px;width:{boy}px" src="'
                f'{(g / "acik.svg").as_uri()}">', encoding="utf-8")
            subprocess.run([str(chrome), "--headless=new", "--hide-scrollbars",
                            f"--user-data-dir={g / 'p'}", f"--window-size={boy},{boy}",
                            "--default-background-color=00000000",
                            f"--screenshot={g / 'a.png'}", (g / "a.html").as_uri()],
                           check=True, capture_output=True, timeout=60)
            return Image.open(g / "a.png").convert("RGBA").copy()
        cek(512, 0, "transparent").save(DOCS / "favicon.ico",
                                        sizes=[(16, 16), (32, 32), (48, 48)])
        cek(720, 72, ZEMIN[0]).resize((180, 180), Image.LANCZOS).convert(
            "RGB").save(DOCS / "apple-touch-icon.png", optimize=True)


def main(argv) -> int:
    js = DOCS / "simge.js"
    eski = js.read_bytes().decode("utf-8")
    yeni = {"simge.js": js_dosyasi(eski), "simge.svg": svg_dosyasi()}
    if "--denetle" in argv:
        kotu = [a for a, m in yeni.items()
                if (DOCS / a).read_bytes() != m.encode("utf-8")]
        print("guncel degil: " + ", ".join(kotu) if kotu else "guncel")
        return 1 if kotu else 0
    klasorler = [DOCS] + sorted(p.parent for p in DOCS.glob("*/sonuc.html"))
    for a, m in yeni.items():
        for k in klasorler:
            (k / a).write_bytes(m.encode("utf-8"))
        print(f"{a}: {len(m)} bayt, {len(klasorler)} klasor")
    if "--resim" in argv:
        resimler()
        print("favicon.ico, apple-touch-icon.png yazildi")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
