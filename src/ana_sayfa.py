#!/usr/bin/env python3
"""
ana_sayfa.py — onkosilico.me'nin GIRIS sayfasi (`docs/index.html`, A84).

Eskiden bu adreste sonuclar sayfasi duruyordu; o sayfa OLDUGU GIBI
`docs/sonuclar.html`e tasindi (bkz. `kapak.py`). Burada kalanlar: ne
yaptigimizi soyleyen kisa bir giris, iki kapi ("Molekulunu tara" ve
"Ogren"), molekulun izledigi yol ve kisa hedef listesi.

SINIRLAR (testle tutuluyor, `tests/test_ana_sayfa.py`):
  * Yan hedefler ("Guvenlik taramasi") ana hedef gibi sunulmaz ve
    "ilac aranmadi" cumlesi listenin hemen ustunde durur.
  * Hicbir cumle tedavi izlenimi vermez.
  * Sayilar elle yazilmaz: bilesik sayisi ve karsilastirma ilaci
    yayinlanmis kosumdan gelir (`kapak.kosum_bilgisi`).
  * Betik calismazsa sayfanin tamami okunur; betik yalnizca eski
    `#hedef` baglarini tasir ve kabugun okunan adimini yakar.

Tek basina kosmaz: `python src/kapak.py --cikti docs --kok docs`.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Dict, List

import kapak
import sayfa_dili as SD
import site_seridi as SS

BASLIK = "OnkoSilico: denizden gelen molekülleri bilgisayarda deniyoruz"
OZET = ("Deniz canlılarından elde edilmiş moleküllerin kanserle ilgili "
        "proteinlere tutunup tutunamayacağını bilgisayarda tahmin eden araç. "
        "Kendi molekülünü tara, örnek sonuçlara bak, yöntemi öğren.")

# (baslik, aciklama). SIRA GERCEK: molekul bu adimlardan bu sirayla geciyor.
YOL = (
    ("Denizden başlar",
     "Başlangıç listesi, deniz canlılarından elde edilmiş moleküllerin açık "
     "veri tabanı CMNPD'dir. Listeye kendi molekülünü de koyabilirsin."),
    ("Elemeden geçer",
     "Beyindeki hedefler için kan-beyin bariyerini aşması beklenmeyen "
     "moleküller, öteki hedefler için ilaca benzemeyenler ayrılır."),
    ("Proteine yerleştirilir",
     "Seçilen moleküller hedef proteinin cebine bilgisayarda oturtulur ve "
     "her biri bir skor alır."),
    ("Bilinen bir ilaçla karşılaştırılır",
     "Aynı hedefin bilinen bir ilacı da aynı hesaptan geçer. Adayın skoru "
     "onun skorunun yanında okunur."),
    ("Geriye bir aday listesi kalır",
     "Bu liste bir tahmindir. Laboratuvarda denenmeden hiçbiri ilaç "
     "sayılmaz."),
)

# Eski `onkosilico.me/#egfr` baglari. <head>de ve ERTELENMEDEN kosuyor:
# ziyaretci once girisi gorup sonra ziplamasin.
TASI_JS = """(function () {
  var hedefler = __HEDEFLER__;
  function tasi() {
    var h = location.hash.slice(1);
    if (hedefler.indexOf(h) >= 0) location.replace("__SAYFA__#" + h);
  }
  tasi();
  window.addEventListener("hashchange", tasi);
})();"""

# Okunan adim ekranin ortasindayken kabugun o parcasi yaniyor.
KABUK_JS = """(function () {
  var kabuk = document.getElementById("kabuk");
  var adimlar = document.querySelectorAll(".yol li");
  if (!kabuk || !adimlar.length || !window.IntersectionObserver) return;
  var gorunen = null;
  function yak(li) {
    if (gorunen) gorunen.classList.remove("okunan");
    gorunen = li;
    if (li) {
      li.classList.add("okunan");
      kabuk.setAttribute("data-adim", li.getAttribute("data-adim"));
    } else {
      kabuk.removeAttribute("data-adim");
    }
  }
  var g = new IntersectionObserver(function (olaylar) {
    olaylar.forEach(function (o) {
      if (o.isIntersecting) yak(o.target);
      else if (o.target === gorunen) yak(null);
    });
  }, { rootMargin: "-50% 0px -50% 0px" });
  adimlar.forEach(function (li) { g.observe(li); });
})();"""


def _ilac(ad: str) -> str:
    """`Erlotinib_control` -> `Erlotinib` (sonek kosumun ic isareti)."""
    return ad[:-len("_control")] if ad.endswith("_control") else ad


def _hedef_satiri(b: Dict) -> str:
    parca = [f"<h3>{html.escape(b['ad'])}</h3>"]
    if b.get("aday") is not None:
        parca.append(f"<p>{b['aday']} bileşik</p>")
    if b.get("referans"):
        parca.append('<p class="ilac-etiket">Karşılaştırma ilacı</p>'
                     f'<p class="ilac">{html.escape(_ilac(str(b["referans"])))}</p>')
    return (f'<li><a href="{kapak.SAYFA_ADI}#{html.escape(b["anahtar"])}">'
            + "".join(parca) + "</a></li>")


def _hedefler(kosumlar: List[Dict]) -> str:
    ana, yan = kapak.hedefleri_ayir(kosumlar)
    cikti = []
    if ana:
        cikti.append(
            '<section class="hedefler">\n<h2>Ana hedefler</h2>\n'
            "<p>Örnek taramalar bu proteinler için yapıldı. Birini seç, "
            "sonuçları açılsın.</p>\n<ul>\n"
            + "\n".join(_hedef_satiri(b) for b in ana) + "\n</ul>\n</section>")
    if yan:
        cikti.append(
            '<section class="hedefler yan">\n'
            "<h2>Güvenlik taraması (yan hedefler)</h2>\n"
            "<p>Bu proteinler için <em>ilaç aranmadı</em>. Adayların "
            "istenmeyen biçimde buralara da tutunup tutunmadığına bakıldı."
            "</p>\n<ul>\n"
            + "\n".join(_hedef_satiri(b) for b in yan) + "\n</ul>\n</section>")
    return "\n".join(cikti)


def _ogren_cumlesi(yazilar: List) -> str:
    # Olmayan yaziyi varmis gibi gosterme: sayi yayindaki yazilardan.
    if not yazilar:
        return "Konu konu, kaynaklı yazılar. İlk yazılar hazırlanıyor."
    return f"Konu konu, kaynaklı yazılar. Yayındaki yazı sayısı: {len(yazilar)}."


def _son_yazilar(yazilar: List) -> str:
    if not yazilar:
        return ""
    # En yeni ustte. Ayni gun cikan yazilar serideki sirasiyla: bes yazilik bir
    # seri ayni gun cikinca birinci yazi gorunmuyordu (27 Aralik 2026).
    sirali = sorted(yazilar, key=lambda y: (y.seri or "", y.sira or 0, y.ad))
    son = sorted(sirali, key=lambda y: y.ilk_yayin, reverse=True)[:3]
    satir = "\n".join(
        f'<li><a href="ogren/{y.ad}.html"><h3>{html.escape(y.baslik)}</h3>'
        f"<p>{html.escape(y.ozet)}</p></a></li>" for y in son)
    return ('<section class="son-yazilar">\n<h2>Son yazılar</h2>\n'
            f'{SD.DIL_YOK_BAS}<ul class="yazi-liste" lang="tr">\n{satir}\n</ul>'
            f"{SD.DIL_YOK_SON}\n</section>")


def sayfa_html(kosumlar: List[Dict], yazilar: List, alan: str = "") -> str:
    hedefler = json.dumps([b["anahtar"] for b in kosumlar])
    tasi = (TASI_JS.replace("__HEDEFLER__", hedefler.replace("</", "<\\/"))
            .replace("__SAYFA__", kapak.SAYFA_ADI))
    yol = "\n".join(
        f'<li data-adim="{i}"><h3>{html.escape(b, quote=False)}</h3>'
        f"<p>{html.escape(a, quote=False)}</p></li>"
        for i, (b, a) in enumerate(YOL, 1))
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
{SS.bas(BASLIK, OZET, SS.GIRIS, alan)}<script>{tasi}</script>
</head>
<body class="giris">
<div class="kutu">
{SS.serit("", SS.GIRIS)}
<main>
<div class="dalis">
<div class="kabuk-yeri">{SS.buyuk_kabuk()}</div>
<div class="karsilama">
<h1>Denizden gelen molekülleri bilgisayarda deniyoruz</h1>
<p class="giris-yazi">OnkoSilico, deniz canlılarından elde edilmiş moleküllerin kanserle ilgili proteinlere tutunup tutunamayacağını tahmin eden bir araç. İlk hedefi, bir beyin kanseri türü olan glioblastoma.</p>
<div class="kapilar">
<a class="kapi kapi-ana" href="{SS.ARAC}"><h2>{SS.ARAC_YAZISI}</h2><p>Taramayı burada kurarsın; hesap senin ücretsiz Google Colab hesabında koşar.</p></a>
<a class="kapi" href="{SS.OGREN}"><h2>Öğren</h2><p>{_ogren_cumlesi(yazilar)}</p></a>
</div>
<p class="soz">Buradaki her sonuç bir bilgisayar tahminidir, tedavi değildir.</p>
<p class="soz">Kendi molekülünü tarama yolu yeni; baştan sona şimdiye kadar yalnızca 10 molekülle denendi.</p>
</div>
<section class="yol">
<h2>Bir molekülün izlediği yol</h2>
<ol>
{yol}
</ol>
</section>
</div>
{_hedefler(kosumlar)}
{_son_yazilar(yazilar)}
</main>
{SS.altbilgi()}
</div>
<script>{KABUK_JS}</script>
</body>
</html>
"""


def yaz(cikti: Path, kosumlar: List[Dict], yazilar: List,
        alan: str = "") -> Path:
    yol = cikti / SS.GIRIS
    yol.write_text(SD.anahtarla_guvenli(sayfa_html(kosumlar, yazilar, alan)),
                   encoding="utf-8", newline="\n")
    print(f"  [ok] {yol}  (giris, {yol.stat().st_size / 1000:.0f} kB)")
    return yol
