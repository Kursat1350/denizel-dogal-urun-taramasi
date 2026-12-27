#!/usr/bin/env python3
"""
ogren.py — "Ogren" bolumu: `yazilar/*.md` -> `docs/ogren/*.html` (A84).

Her yazi tek bir metin dosyasi. Ustte alanlar, altta govde; ornegi ve
aciklamasi `yazilar/_SABLON.md`de (`_` ile baslayan dosyalar okunmaz).

KURALLAR. Uymayan yazi SESSIZ GECILMIYOR: uretici sebebini yazip durur,
yani yarim bir site yayina cikmaz.
  * `taslak: evet` olan yazi yayinlanmaz; listede, giris sayfasinda ve
    site haritasinda gorunmez. `taslak` alani hic yazilmazsa HATA: bir
    yazi unutularak yayina cikmasin.
  * Yayindaki yazinin kaynak listesi bos olamaz, tarihleri olmali.
  * "Bizim olctugumuz sayilar" kutusuna SAYI YAZILAMAZ; yalnizca hangi
    hedefin hangi olcumu oldugu yazilir (`egfr.bilesik`), sayiyi uretici
    yayinlanmis kosumdan okur. Kosumda yoksa satir (hepsi yoksa kutu)
    hic gorunmez ve sebebi ekrana yazilir.
  * Resim yalnizca sitenin KENDI dosyasi olabilir (disari istek yok) ve
    aciklama yazisi zorunlu.

Govde HTML DEGIL, sade isaretleme: `## baslik`, `### alt baslik`,
`**kalin**`, `*egik*`, `` `kod` ``, `[yazi](adres)`, `[1]` (kaynak
numarasi), `- madde`, `1. madde`, `> alinti`, `| tablo |`,
`![aciklama](resim.svg "alt yazi")`. Yazilan her sey kacirilir.

    py -3 -X utf8 src/kapak.py --cikti docs --kok docs    butun site
    py -3 -X utf8 src/ogren.py --onizle                   taslaklar DAHIL,
                          yayina girmeyen onizleme kopyasi (`onizleme/`)
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SRC = Path(__file__).resolve().parent
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import kapak  # noqa: E402
import sayfa_dili as SD  # noqa: E402
import site_seridi as SS  # noqa: E402
import sonuc_gorunumu as SG  # noqa: E402

KOK = SRC.parent
YAZILAR = KOK / "yazilar"
IMZA = "<!-- src/ogren.py URETIR, elle duzenleme -->"
AD_BICIMI = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
TEK = ("baslik", "ozet", "ilk_yayin", "son_gozden_gecirme", "taslak",
       "seri", "sira", "canli_ornek_hedef")
LISTE = ("kaynaklar", "ogreneceksin", "olculen_sayilar")

YAPAY_ZEKA = "Bu yazı yapay zekâ yardımıyla hazırlandı, Arat kontrol etti."
UYARI = "Bu bir bilgisayar tahminidir, tedavi değildir."
INGILIZCE_NOT = ("This article is only available in Turkish for now. "
                 "The menu and the buttons are in English.")
INGILIZCE_LISTE_NOTU = "The articles are only available in Turkish for now."


class YaziHatasi(Exception):
    """Yazi dosyasinda duzeltilmesi gereken bir sey var."""


@dataclass
class Yazi:
    ad: str
    baslik: str = ""
    ozet: str = ""
    ilk_yayin: Optional[date] = None
    son_gozden_gecirme: Optional[date] = None
    taslak: bool = True
    seri: str = ""
    sira: Optional[int] = None
    canli_ornek_hedef: str = ""
    kaynaklar: List[Tuple[str, str]] = field(default_factory=list)
    ogreneceksin: List[str] = field(default_factory=list)
    olculen_sayilar: List[Tuple[str, str]] = field(default_factory=list)
    govde: str = ""


# ---------------------------------------------------------------------------
# Okuma
# ---------------------------------------------------------------------------
def alanlari_ayir(ham: str) -> Tuple[Dict, str]:
    """Dosyayi (alanlar, govde) diye ayir."""
    satirlar = ham.lstrip("\ufeff").replace("\r\n", "\n").split("\n")
    if not satirlar or satirlar[0].strip() != "---":
        raise YaziHatasi("dosya `---` satiriyla baslamali (alanlar bolumu)")
    try:
        son = next(i for i, s in enumerate(satirlar[1:], 1)
                   if s.strip() == "---")
    except StopIteration:
        raise YaziHatasi("alanlar bolumunu kapatan ikinci `---` yok") from None
    alan: Dict = {}
    acik = None
    for no, s in enumerate(satirlar[1:son], 2):
        if not s.strip() or s.lstrip().startswith("#"):
            continue
        madde = re.match(r"\s+-\s+(.*\S)\s*$", s)
        if madde:
            if acik is None:
                raise YaziHatasi(f"{no}. satir: madde var ama ustunde liste "
                                 "alani yok")
            alan[acik].append(madde.group(1))
            continue
        m = re.match(r"([a-z_]+)\s*:\s*(.*?)\s*$", s)
        if not m:
            raise YaziHatasi(f"{no}. satir anlasilamadi: {s.strip()!r}")
        ad, deger = m.groups()
        if ad not in TEK + LISTE:
            raise YaziHatasi(f"{no}. satir: `{ad}` diye bir alan yok. Alanlar: "
                             + ", ".join(TEK + LISTE))
        if ad in alan:
            raise YaziHatasi(f"{no}. satir: `{ad}` iki kez yazilmis")
        if ad in LISTE:
            if deger:
                raise YaziHatasi(f"{no}. satir: `{ad}` bir liste; maddeleri "
                                 "alt satirlara `  - ` ile yaz")
            alan[ad], acik = [], ad
        else:
            alan[ad], acik = deger, None
    return alan, "\n".join(satirlar[son + 1:]).strip()


def _tarih(alan: Dict, ad: str) -> Optional[date]:
    d = alan.get(ad) or ""
    if not d:
        return None
    try:
        return date.fromisoformat(d)
    except ValueError:
        raise YaziHatasi(f"`{ad}` YIL-AY-GUN olmali (2026-12-27), "
                         f"yazilan: {d!r}") from None


def yazi_oku(yol: Path) -> Yazi:
    ad = yol.stem
    if not AD_BICIMI.fullmatch(ad) or ad == "index":
        raise YaziHatasi("dosya adi adresin parcasi olur: yalnizca kucuk harf "
                         "(Turkce harf yok), rakam ve tire; `index` olamaz")
    a, govde = alanlari_ayir(yol.read_text(encoding="utf-8"))
    if a.get("taslak") not in ("evet", "hayir", "hayır"):
        raise YaziHatasi("`taslak` alani `evet` ya da `hayir` olmali")
    y = Yazi(ad=ad, govde=govde, taslak=a["taslak"] == "evet",
             baslik=a.get("baslik", ""), ozet=a.get("ozet", ""),
             ilk_yayin=_tarih(a, "ilk_yayin"),
             son_gozden_gecirme=_tarih(a, "son_gozden_gecirme"),
             seri=a.get("seri", ""),
             canli_ornek_hedef=a.get("canli_ornek_hedef", ""),
             ogreneceksin=a.get("ogreneceksin", []))
    if a.get("sira"):
        if not a["sira"].isdigit() or not y.seri:
            raise YaziHatasi("`sira` bir sayi olmali ve `seri` ile birlikte "
                             "yazilmali")
        y.sira = int(a["sira"])
    elif y.seri:
        raise YaziHatasi("`seri` yazilmis ama `sira` yok")
    for k in a.get("kaynaklar", []):
        baslik, ayrac, adres = k.rpartition("|")
        adres = adres.strip()
        if not ayrac or not baslik.strip() \
                or not re.match(r"https?://\S+$", adres):
            raise YaziHatasi("kaynak `Baslik | https://adres` biciminde "
                             f"olmali, yazilan: {k!r}")
        y.kaynaklar.append((baslik.strip(), adres))
    for o in a.get("olculen_sayilar", []):
        hedef, _, olcu = o.partition(".")
        if olcu not in OLCULER:
            raise YaziHatasi(
                f"`olculen_sayilar` icine sayi yazilmaz; `hedef.olcum` yazilir "
                f"(ornek: egfr.bilesik). Olcumler: {', '.join(OLCULER)}. "
                f"Yazilan: {o!r}")
        y.olculen_sayilar.append((hedef, olcu))
    return y


def denetle(y: Yazi, hedefler) -> None:
    """Hedef adlari her yazida, zorunlu alanlar yayindaki yazida."""
    for h in [y.canli_ornek_hedef] + [h for h, _ in y.olculen_sayilar]:
        if h and h not in hedefler:
            raise YaziHatasi(f"`{h}` diye yayinda bir hedef yok. Hedefler: "
                             + ", ".join(hedefler))
    if y.ogreneceksin and not 2 <= len(y.ogreneceksin) <= 4:
        raise YaziHatasi("`ogreneceksin` 2 ile 4 madde arasinda olmali")
    if not y.baslik:
        raise YaziHatasi("`baslik` bos")
    if y.taslak:
        return
    eksik = [a for a in ("ozet", "ilk_yayin", "son_gozden_gecirme", "govde")
             if not getattr(y, a)]
    if eksik:
        raise YaziHatasi("yayindaki yazida bos olamaz: " + ", ".join(eksik))
    if not y.kaynaklar:
        raise YaziHatasi("kaynak listesi bos; kaynaksiz yazi yayinlanmaz")
    if y.son_gozden_gecirme < y.ilk_yayin:
        raise YaziHatasi("son gozden gecirme, ilk yayindan once olamaz")
    # Bir gunluk pay: uretimin kostugu makinenin saati geride olabilir.
    if y.son_gozden_gecirme > date.today() + timedelta(days=1):
        raise YaziHatasi("son gozden gecirme tarihi gelecekte")


# ---------------------------------------------------------------------------
# Olculen sayilar: her zaman yayinlanmis kosumdan
# ---------------------------------------------------------------------------
def _ilac_adi(b: Dict) -> Optional[str]:
    ad = b.get("referans")
    return ad.replace("_control", "") if ad else None


OLCULER = {
    "bilesik": ("Sonuç tablosundaki bileşik sayısı",
                lambda b: b.get("aday")),
    "ilac": ("Karşılaştırma ilacı", _ilac_adi),
    "ilac_skoru": ("Karşılaştırma ilacının Vina skoru (kcal/mol)",
                   lambda b: (f"{b['ref_vina']:.2f}"
                              if b.get("ref_vina") is not None else None)),
    "ilaci_gecen": ("Karşılaştırma ilacından iyi skor alan aday",
                    lambda b: (f"{b['esik_gecen']} / {b['ref_aday']}"
                               if b.get("esik_gecen") is not None
                               and b.get("ref_aday") else None)),
}


def olculen_kutu(y: Yazi, kok: Path) -> str:
    """"Bizim olctugumuz sayilar" kutusu; tek bir sayi bile yoksa "". """
    gruplar: Dict[str, List[Tuple[str, str]]] = {}
    for hedef, olcu in y.olculen_sayilar:
        b = kapak.kosum_bilgisi(hedef, kok) or {}
        etiket, oku = OLCULER[olcu]
        deger = oku(b)
        if deger is None:
            print(f"    [DIKKAT] {y.ad}: {hedef}.{olcu} kosumda yok; satir "
                  "gosterilmiyor")
            continue
        gruplar.setdefault(hedef, []).append((etiket, str(deger)))
    if not gruplar:
        return ""
    parca = ['<section class="olculen">', "<h2>Bizim ölçtüğümüz sayılar</h2>"]
    for hedef, satirlar in gruplar.items():
        yer = kapak.yerlesim_bul(hedef, kok)
        veri = yer["sayfa"].parent / "veri.json"
        kunye = {}
        if veri.exists():
            kunye = json.loads(veri.read_text(encoding="utf-8")).get("kunye") or {}
        ad = html.escape((kapak.kosum_bilgisi(hedef, kok) or {}).get("ad", hedef))
        gun = str(kunye.get("tarih") or "")[:10]
        parca.append("<table>")
        parca += [f'<tr><th scope="row">{html.escape(e)}</th>'
                  f"<td>{html.escape(d)}</td></tr>" for e, d in satirlar]
        parca.append("</table>")
        try:
            gun = date.fromisoformat(gun).strftime("%d.%m.%Y")
        except ValueError:
            gun = ""
        parca.append('<p class="olculen-kaynak">Bu sayılar elle yazılmadı; '
                     "yayınlanmış koşumdan okundu.</p>")
        parca.append(f'<p class="olculen-kaynak">{ad}'
                     + (f", {gun}" if gun else "") + "</p>")
        if SG.yayin_notu(yer["sayfa"].read_text(encoding="utf-8")):
            parca.append('<p class="olculen-kaynak">Bu koşum için bir uyarı '
                         "var; Sonuçlar sayfasında hedef düğmelerinin hemen "
                         "üstünde yazıyor.</p>")
    parca.append("</section>")
    return "\n".join(parca)


# ---------------------------------------------------------------------------
# Govde: sade isaretleme -> HTML
# ---------------------------------------------------------------------------
class Cevirici:
    def __init__(self, y: Yazi, cikti: Path, adlar: set):
        self.y, self.cikti, self.adlar = y, cikti, adlar

    def _adres(self, adres: str) -> Tuple[str, bool]:
        """(adres, disari mi). Kirik ic bag HATA."""
        if re.match(r"https?://", adres):
            return adres, True
        if adres.startswith("#"):
            return adres, False
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//|/", adres):
            raise YaziHatasi(f"bu adres kullanilamaz: {adres!r} (https:// ile "
                             "baslayan ya da yazinin klasorune gore goreli)")
        yol = adres.split("#")[0].split("?")[0]
        hedef = (self.cikti / "ogren" / yol).resolve()
        yazi = hedef.parent == (self.cikti / "ogren").resolve() \
            and hedef.suffix == ".html" and hedef.stem in self.adlar
        if not yazi and not hedef.is_file() \
                and adres.split("#")[0] not in SITE_SAYFALARI:
            raise YaziHatasi(f"kirik bag: {adres!r} sitede yok (yayinda olmayan "
                             "bir yaziya da bag verilemez)")
        return adres, False

    def satir_ici(self, metin: str) -> str:
        """Tek satirdaki isaretler. ONCE kacirma, sonra isaret."""
        kodlar: List[str] = []

        def kod(m):
            kodlar.append(f"<code>{m.group(1)}</code>")
            return f"\x00{len(kodlar) - 1}\x00"

        s = re.sub(r"`([^`]+)`", kod, html.escape(metin, quote=False))

        def bag(m):
            adres, disari = self._adres(html.unescape(m.group(2)))
            ek = ' target="_blank" rel="noopener noreferrer"' if disari else ""
            kodlar.append(f'<a href="{html.escape(adres, quote=True)}"{ek}>')
            return f"\x00{len(kodlar) - 1}\x00{m.group(1)}</a>"

        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", bag, s)

        def kaynak(m):
            n = int(m.group(1))
            if not 1 <= n <= len(self.y.kaynaklar):
                raise YaziHatasi(f"[{n}] diye bir kaynak yok; listede "
                                 f"{len(self.y.kaynaklar)} kaynak var")
            return f'<a class="kaynak-no" href="#kaynak-{n}">[{n}]</a>'

        s = re.sub(r"\[(\d+)\]", kaynak, s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*([^*\s](?:[^*]*[^*\s])?)\*(?!\w)",
                   r"<em>\1</em>", s)
        return re.sub(r"\x00(\d+)\x00", lambda m: kodlar[int(m.group(1))], s)

    def _resim(self, m) -> str:
        aciklama, adres, alt = m.group(1).strip(), m.group(2), m.group(3)
        if not aciklama:
            raise YaziHatasi(f"resmin aciklamasi yok: {adres} "
                             "(`![aciklama](resim)`; ekran okuyucu bunu okur)")
        if self._adres(adres)[1]:
            raise YaziHatasi(f"resim baska siteden alinamaz: {adres}. "
                             "Dosyayi docs/ogren/ altina koy")
        yazi = f"<figcaption>{self.satir_ici(alt)}</figcaption>" if alt else ""
        return (f'<figure><img src="{html.escape(adres, quote=True)}" '
                f'alt="{html.escape(aciklama, quote=True)}" loading="lazy">'
                f"{yazi}</figure>")

    def _tablo(self, satirlar: List[str]) -> str:
        hucre = [[h.strip() for h in s.strip().strip("|").split("|")]
                 for s in satirlar]
        if len(hucre) < 3 or not all(re.fullmatch(r":?-+:?", h)
                                     for h in hucre[1]):
            raise YaziHatasi("tablonun ikinci satiri `| --- | --- |` olmali: "
                             + satirlar[0])
        bas = "".join(f'<th scope="col">{self.satir_ici(h)}</th>'
                      for h in hucre[0])
        govde = "".join("<tr>" + "".join(f"<td>{self.satir_ici(h)}</td>"
                                         for h in r) + "</tr>"
                        for r in hucre[2:])
        return (f'<div class="tablo-kaydir" tabindex="0"><table><thead><tr>{bas}'
                f"</tr></thead><tbody>{govde}</tbody></table></div>")

    def govde(self) -> str:
        cikti = []
        for blok in re.split(r"\n\s*\n", self.y.govde.strip()):
            satirlar = [s.rstrip() for s in blok.split("\n") if s.strip()]
            if not satirlar:
                continue
            ilk = satirlar[0].strip()
            if re.match(r"#\s|#{4,}|```", ilk):
                raise YaziHatasi(
                    f"desteklenmeyen isaret: {ilk[:40]!r}. Basliklar `##` ve "
                    "`###` ile yazilir (en ustteki baslik `baslik` alanindan)")
            b = re.match(r"(#{2,3})\s+(.+)$", ilk)
            if b:
                if len(satirlar) > 1:
                    raise YaziHatasi(f"basliktan sonra bos satir birak: {ilk!r}")
                d = len(b.group(1))
                cikti.append(f"<h{d}>{self.satir_ici(b.group(2))}</h{d}>")
                continue
            r = re.fullmatch(r'!\[([^\]]*)\]\((\S+?)(?:\s+"([^"]*)")?\)', ilk)
            if r and len(satirlar) == 1:
                cikti.append(self._resim(r))
                continue
            if ilk.startswith("|"):
                cikti.append(self._tablo(satirlar))
                continue
            for desen, etiket in ((r"[-*]\s+", "ul"), (r"\d+[.)]\s+", "ol")):
                if re.match(desen, ilk):
                    maddeler: List[str] = []
                    for s in satirlar:
                        if re.match(desen, s.strip()):
                            maddeler.append(re.sub("^" + desen, "", s.strip()))
                        else:
                            maddeler[-1] += " " + s.strip()
                    cikti.append(f"<{etiket}>" + "".join(
                        f"<li>{self.satir_ici(m)}</li>" for m in maddeler)
                        + f"</{etiket}>")
                    break
            else:
                if ilk.startswith(">"):
                    ic = " ".join(s.strip().lstrip(">").strip() for s in satirlar)
                    cikti.append(f"<blockquote><p>{self.satir_ici(ic)}</p>"
                                 "</blockquote>")
                    continue
                metin = " ".join(s.strip() for s in satirlar)
                if re.search(r"\d", re.sub(r"\[\d+\]", "", metin)) \
                        and not re.search(r"\[\d+\]", metin) \
                        and not self.y.taslak:
                    print(f"    [DIKKAT] {self.y.ad}: paragrafta sayi var ama "
                          f"kaynak numarasi yok: {metin[:60]!r}")
                cikti.append(f"<p>{self.satir_ici(metin)}</p>")
        return "\n".join(cikti)


SITE_SAYFALARI = {"../" + y for y in (SS.GIRIS, SS.SONUCLAR, SS.ARAC)} \
    | {"index.html"}


# ---------------------------------------------------------------------------
# Sayfalar
# ---------------------------------------------------------------------------
def _tr(parca: str) -> str:
    """Cevrilmeyecek (yalnizca Turkce) parca."""
    return SD.DIL_YOK_BAS + parca + SD.DIL_YOK_SON


def _iskelet(bas: str, sinif: str, burada: str, govde: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
{IMZA}
{bas}</head>
<body class="{sinif}">
<div class="kutu">
{SS.serit("../", burada)}
<main>
{govde}
</main>
{SS.altbilgi("../")}
</div>
</body>
</html>
"""


def _seri_komsulari(y: Yazi, hepsi: List[Yazi]):
    if not y.seri:
        return None, None
    seri = sorted((x for x in hepsi if x.seri == y.seri), key=lambda x: x.sira)
    i = next(i for i, x in enumerate(seri) if x.ad == y.ad)
    return (seri[i - 1] if i else None,
            seri[i + 1] if i + 1 < len(seri) else None)


def yazi_html(y: Yazi, hepsi: List[Yazi], cikti: Path, kok: Path,
              alan: str) -> str:
    c = Cevirici(y, cikti, {x.ad for x in hepsi})
    p: List[str] = []
    if y.taslak:
        p.append('<p class="taslak-serit">Taslak önizlemesi. Bu yazı yayında '
                 "değil.</p>")
    p.append(f'<p class="en-not" lang="en">{INGILIZCE_NOT}</p>')
    p.append('<article>\n<header class="yazi-bas">')
    if y.seri:
        p.append(_tr(f'<p class="seri" lang="tr">{html.escape(y.seri)}</p>'))
        p.append(f'<p class="seri-sira">Bu yazı serinin {y.sira}. yazısıdır.</p>')
    p.append(_tr(f'<h1 lang="tr">{html.escape(y.baslik)}</h1>'
                 f'<p class="giris-yazi" lang="tr">{html.escape(y.ozet)}</p>'))
    p.append("</header>")
    if y.ogreneceksin:
        maddeler = "".join(f"<li>{c.satir_ici(m)}</li>" for m in y.ogreneceksin)
        p.append('<section class="ogreneceksin">\n'
                 "<h2>Bu yazıda neler öğreneceksin?</h2>\n"
                 + _tr(f'<ul lang="tr">{maddeler}</ul>') + "\n</section>")
    p.append(_tr(f'<div class="govde" lang="tr">\n{c.govde()}\n</div>'))
    kutu = olculen_kutu(y, kok)
    if kutu:
        p.append(kutu)
    if y.canli_ornek_hedef:
        ad = (kapak.kosum_bilgisi(y.canli_ornek_hedef, kok) or {}).get(
            "ad", y.canli_ornek_hedef)
        p.append(f'<p class="canli-ornek"><a href="../{SS.SONUCLAR}#'
                 f'{y.canli_ornek_hedef}">Bu hedefin gerçek sonuçları</a> '
                 f"({html.escape(ad)})</p>")
    if y.kaynaklar:
        satir = "\n".join(
            f'<li id="kaynak-{i}"><a href="{html.escape(a, quote=True)}" '
            f'target="_blank" rel="noopener noreferrer">{html.escape(b)}</a></li>'
            for i, (b, a) in enumerate(y.kaynaklar, 1))
        p.append('<section class="kaynaklar">\n<h2>Kaynaklar</h2>\n'
                 + _tr(f'<ol lang="tr">\n{satir}\n</ol>') + "\n</section>")
    p.append('<section class="yazi-kunye">')
    for etiket, t in (("İlk yayın", y.ilk_yayin),
                      ("Son gözden geçirme", y.son_gozden_gecirme)):
        if t:
            p.append(f"<p>{etiket}: {t.strftime('%d.%m.%Y')}</p>")
    p.append(f"<p>{YAPAY_ZEKA}</p>\n<p class=\"uyari\">{UYARI}</p>\n</section>")
    once, sonra = _seri_komsulari(y, hepsi)
    if once or sonra:
        p.append('<nav class="komsu">')
        for x, etiket in ((once, "Önceki yazı"), (sonra, "Sonraki yazı")):
            if x:
                p.append(f'<a href="{x.ad}.html"><p>{etiket}</p>'
                         + _tr(f'<p class="komsu-ad" lang="tr">'
                               f"{html.escape(x.baslik)}</p>") + "</a>")
        p.append("</nav>")
    p.append('</article>\n<aside class="cagri">\n'
             "<h2>Kendi molekülünle dene</h2>\n"
             "<p>Taramayı burada kurarsın; hesap senin ücretsiz Google Colab "
             "hesabında koşar.</p>\n"
             f'<p><a class="tara-tus" href="../{SS.ARAC}">{SS.ARAC_YAZISI}</a>'
             "</p>\n</aside>")
    gizle = '<meta name="robots" content="noindex">\n' if y.taslak else ""
    return _iskelet(
        SS.bas(f"{y.baslik} | {SS.SITE_ADI}", y.ozet or y.baslik,
               f"ogren/{y.ad}.html", alan, "../", "article", gizle,
               cevir=False),
        "yazi", "", "\n".join(p))


def _liste_maddesi(y: Yazi) -> str:
    return (f'<li><a href="{y.ad}.html"><h3>{html.escape(y.baslik)}</h3>'
            f"<p>{html.escape(y.ozet)}</p></a></li>")


def liste_html(yazilar: List[Yazi], alan: str) -> str:
    p = ['<header class="yazi-bas">\n<h1>Öğren</h1>\n'
         '<p class="giris-yazi">Bir molekül bilgisayarda nasıl denenir, çıkan '
         "sayı ne anlatır, ne anlatmaz? Burada konu konu, kaynaklarıyla "
         "yazıyoruz.</p>\n</header>"]
    if yazilar:
        p.append(f'<p class="en-not" lang="en">{INGILIZCE_LISTE_NOTU}</p>')
        seriler: Dict[str, List[Yazi]] = {}
        tekler = []
        for y in yazilar:
            if y.seri:
                seriler.setdefault(y.seri, []).append(y)
            else:
                tekler.append(y)
        for ad, liste in sorted(seriler.items()):
            liste.sort(key=lambda y: y.sira)
            p.append(_tr(
                f'<section class="seri-kutu" lang="tr"><h2>{html.escape(ad)}'
                '</h2><ol class="yazi-liste">\n'
                + "\n".join(_liste_maddesi(y) for y in liste)
                + "\n</ol></section>"))
        if tekler:
            tekler.sort(key=lambda y: (y.ilk_yayin or date.min, y.ad),
                        reverse=True)
            if seriler:
                p.append("<h2>Tek yazılar</h2>")
            p.append(_tr('<ul class="yazi-liste" lang="tr">\n'
                         + "\n".join(_liste_maddesi(y) for y in tekler)
                         + "\n</ul>"))
    else:
        p.append(
            '<section class="bos-liste">\n<h2>İlk yazılar hazırlanıyor</h2>\n'
            "<p>Yayınlanan yazılar burada sıralanacak. O zamana kadar gerçek "
            "bir taramanın neye benzediğini örnek sonuçlarda görebilirsin.</p>\n"
            f'<p><a href="../{SS.SONUCLAR}">Örnek sonuçlara bak</a></p>\n'
            "</section>")
    p.append(
        '<section class="soz-listesi">\n<h2>Her yazıda ne bulacaksın?</h2>\n<ul>\n'
        "<li><strong>Kaynak listesi.</strong> Kaynağı olmayan yazı burada "
        "yayınlanmaz.</li>\n"
        "<li><strong>Son gözden geçirme tarihi.</strong> Yazının ne kadar "
        "güncel olduğunu görürsün.</li>\n"
        "<li><strong>Kendi ölçümlerimiz.</strong> Bizim sayılarımız elle "
        "yazılmaz, yayınlanmış koşumdan okunur ve ayrı bir kutuda durur.</li>\n"
        "<li><strong>Yapay zekâ notu.</strong> Yazılar yapay zekâ yardımıyla "
        "hazırlanır, Arat kontrol eder.</li>\n</ul>\n</section>")
    return _iskelet(
        SS.bas("Öğren | OnkoSilico",
               "Bilgisayarda molekül taramanın nasıl yapıldığını, sayıların ne "
               "anlattığını ve ne anlatmadığını konu konu, kaynaklarıyla "
               "anlatan yazılar.", SS.OGREN, alan, "../"),
        "yazi liste", SS.OGREN, "\n".join(p))


# ---------------------------------------------------------------------------
# Uretim
# ---------------------------------------------------------------------------
def hepsini_oku(klasor: Path, hedefler) -> List[Yazi]:
    """Butun yazilari oku ve denetle; TEK bir hata bile uretimi durdurur."""
    yazilar, hatalar = [], []
    for yol in sorted(klasor.glob("*.md")) if klasor.is_dir() else []:
        if yol.name.startswith("_"):
            continue
        try:
            y = yazi_oku(yol)
            denetle(y, hedefler)
            yazilar.append(y)
        except YaziHatasi as exc:
            hatalar.append(f"{yol.name}: {exc}")
    gorulen: Dict[Tuple[str, int], str] = {}
    for y in yazilar:
        if y.seri and not y.taslak:
            if (y.seri, y.sira) in gorulen:
                hatalar.append(f"{y.ad}.md: `{y.seri}` serisinde {y.sira}. "
                               f"sira {gorulen[(y.seri, y.sira)]}.md'de de var")
            gorulen[(y.seri, y.sira)] = y.ad
    if hatalar:
        raise YaziHatasi("\n  ".join(hatalar))
    return yazilar


def uret(cikti: Path, kok: Optional[Path] = None, alan: str = "",
         klasor: Path = YAZILAR, taslaklar: bool = False) -> List[Yazi]:
    """`docs/ogren/`i uretir, YAYINDAKI yazilari dondurur.

    Once butun sayfalar bellekte kuruluyor, sonra yaziliyor: bir yazidaki
    hata yarim bir klasor birakmasin.
    """
    kok = kok or cikti
    hedefler = [a for a in kapak.H.KATALOG if kapak.yerlesim_bul(a, kok)]
    try:
        yazilar = [y for y in hepsini_oku(klasor, hedefler)
                   if taslaklar or not y.taslak]
        sayfalar = {}
        for y in yazilar:
            try:
                sayfalar[f"{y.ad}.html"] = yazi_html(y, yazilar, cikti, kok, alan)
            except YaziHatasi as exc:
                raise YaziHatasi(f"{y.ad}.md: {exc}") from None
    except YaziHatasi as exc:
        sys.exit(f"[HATA] yazi yayinlanamadi, site URETILMEDI:\n  {exc}")
    sayfalar["index.html"] = liste_html(yazilar, alan)
    dizin = cikti / "ogren"
    dizin.mkdir(parents=True, exist_ok=True)
    for ad, sayfa in sayfalar.items():
        (dizin / ad).write_text(SD.anahtarla_guvenli(sayfa), encoding="utf-8",
                                newline="\n")
    # Taslaga cekilen ya da silinen yazinin ESKI sayfasi yayinda kalmasin.
    # Yalnizca bu betigin urettigi dosyalar siliniyor (imzasindan belli).
    for eski in dizin.glob("*.html"):
        if eski.name not in sayfalar and IMZA in eski.read_text(encoding="utf-8"):
            eski.unlink()
            print(f"    [kaldirildi] {eski}")
    print(f"  [ok] {dizin}  ({len(yazilar)} yazi)")
    return yazilar


def onizle(hedef: Path) -> None:
    """Taslaklar dahil, YAYINA GIRMEYEN bir kopya."""
    docs = KOK / "docs"
    hedef = hedef.resolve()
    if hedef == docs or docs in hedef.parents:
        sys.exit("[HATA] onizleme docs/ icine yazilamaz: orasi yayinin kendisi.")
    hedef.mkdir(parents=True, exist_ok=True)
    for ad in ("temalar.css", "site.css", "tema.js", "dil.js", "dil-en.js",
               "dil-en-sayfa.js", "simge.svg", "sahneler.js"):
        shutil.copyfile(docs / ad, hedef / ad)
    for f in docs.glob("sahne-*.js"):
        shutil.copyfile(f, hedef / f.name)
    uret(hedef, kok=docs, taslaklar=True)
    print(f"  Ac: {hedef / 'ogren' / 'index.html'}")


def main() -> None:
    ap = argparse.ArgumentParser(description="'Ogren' yazilari")
    ap.add_argument("--onizle", metavar="KLASOR", nargs="?", required=True,
                    const=str(KOK / "onizleme"),
                    help="taslaklar dahil onizleme kopyasi (varsayilan: "
                         "onizleme/, depoya girmez)")
    onizle(Path(ap.parse_args().onizle))


if __name__ == "__main__":
    main()
