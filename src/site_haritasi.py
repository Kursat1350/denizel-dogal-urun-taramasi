#!/usr/bin/env python3
"""
site_haritasi.py — `docs/sitemap.xml` ve `docs/robots.txt` (A84).

Arama motorlarina sitenin sayfalarini bildirir. Alan adi `docs/CNAME`den
gelir; yoksa dosyalar YAZILMAZ (yanlis adres, hic adres olmamasindan
kotudur).

HANGI SAYFA LISTEYE GIRER: kendini gizlemeyen her sayfa
(`<meta name="robots" content="noindex">` tasimayan). Ayni sayfayi hem
haritaya koyup hem gizlemek celiskidir ve arama motoru bunu hata sayar,
o yuzden karar sayfanin KENDISINE birakildi; burada ayrica liste
tutulmuyor.

ARAC SAYFASI (`hesapla.html`) 27 Aralik 2026'ya kadar listede YOKTU,
cunku o satiri tasiyordu. Arat satiri kaldirdi (arac sitenin asil isi,
aramada cikmasi gerekiyor) ve sayfa haritaya kendiliginden girdi.

`lastmod` yalnizca yazilarda var: onlarin "son gozden gecirme" tarihi
gercek. Oteki sayfalara uretim gununu yazmak "degisti" demek olurdu.
"""
from __future__ import annotations

import html
import re
from pathlib import Path
from typing import List

import site_seridi as SS

GIZLI = re.compile(r'<meta\s+name="robots"\s+content="[^"]*noindex', re.I)


def aranabilir(yol: Path) -> bool:
    """Sayfa var mi ve arama motoruna acik mi."""
    try:
        return not GIZLI.search(yol.read_text(encoding="utf-8"))
    except OSError:
        return False


def yaz(cikti: Path, yazilar: List, alan: str = "") -> bool:
    if not alan:
        print("    [DIKKAT] alan adi yok (CNAME); site haritasi yazilmadi")
        return False
    sayfalar = [(y, "") for y in (SS.GIRIS, SS.SONUCLAR, SS.OGREN, SS.ARAC)
                if aranabilir(cikti / y)]
    sayfalar += [(f"ogren/{y.ad}.html", y.son_gozden_gecirme.isoformat())
                 for y in yazilar]
    satir = []
    for yol, tarih in sayfalar:
        ek = f"<lastmod>{tarih}</lastmod>" if tarih else ""
        satir.append(f"  <url><loc>{html.escape(SS.tam_adres(yol, alan))}"
                     f"</loc>{ek}</url>")
    (cikti / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(satir) + "\n</urlset>\n", encoding="utf-8", newline="\n")
    (cikti / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {SS.tam_adres('sitemap.xml', alan)}\n",
        encoding="utf-8", newline="\n")
    print(f"  [ok] {cikti / 'sitemap.xml'}  ({len(sayfalar)} adres), robots.txt")
    return True
