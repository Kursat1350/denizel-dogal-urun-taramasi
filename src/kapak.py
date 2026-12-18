#!/usr/bin/env python3
"""
kapak.py — OnkoSilico kapak sayfasi (birden fazla hedef kosumunu listeler).

NEDEN AYRI BIR MODUL: 07_yayinla.py TEK bir hedefin sitesini uretir ve
oyle kalmali -- bir hedefi yayinlamak icin otekilerin kosmus olmasi
gerekmiyor. Ama bes hedef kosunca `docs/` kokunde rastgele bir hedefin
sayfasini acmak kafa karistirici oluyor. Bu modul yalnizca bir ICINDEKILER
sayfasi yazar; hicbir skor hesaplamaz, hicbir tabloyu yeniden yorumlamaz.

Kosum: python src/kapak.py --cikti docs
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

SRC = Path(__file__).resolve().parent
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import config  # noqa: E402
import hedefler as H  # noqa: E402

CSS = """
:root { color-scheme: light dark; }
* { box-sizing: border-box; }
body { margin:0; padding:2rem 1rem; font:16px/1.6 system-ui,-apple-system,
       "Segoe UI",Roboto,sans-serif; background:#fafafa; color:#1a1a1a; }
@media (prefers-color-scheme: dark){ body{background:#15161a;color:#e8e8ea} }
.kutu { max-width: 56rem; margin: 0 auto; }
h1 { font-size: 2rem; margin:0 0 .25rem; letter-spacing:-.02em; }
h2 { font-size: 1.15rem; margin:2.5rem 0 .25rem; letter-spacing:-.01em; }
.alt { color:#666; margin:0 0 2rem; }
h2 + .alt { margin-bottom:.9rem; font-size:.9rem; }
@media (prefers-color-scheme: dark){ .alt{color:#9a9aa2} }
table { border-collapse: collapse; width:100%; font-size:.95rem; }
th,td { padding:.6rem .7rem; border-bottom:1px solid #e3e3e6; text-align:left; }
@media (prefers-color-scheme: dark){ th,td{border-bottom-color:#2a2b31} }
th { font-weight:600; font-size:.8rem; text-transform:uppercase;
     letter-spacing:.04em; color:#666; }
@media (prefers-color-scheme: dark){ th{color:#9a9aa2} }
td.sayi { text-align:right; font-variant-numeric: tabular-nums; }
a { color:#0b66c3; text-decoration:none; }
a:hover { text-decoration:underline; }
@media (prefers-color-scheme: dark){ a{color:#5aa9f0} }
.not { margin-top:2rem; padding:1rem 1.1rem; border-left:3px solid #d0d0d4;
       background:#f2f2f4; font-size:.9rem; }
@media (prefers-color-scheme: dark){
  .not{background:#1d1e23;border-left-color:#3a3b42} }
footer { margin-top:2.5rem; font-size:.85rem; color:#777; }
"""


def yerlesim_bul(hedef: str, kok: Path) -> Optional[Dict[str, Path]]:
    """Bir hedefin sayfasini ve ozet dosyasini iki yerlesimde de arar.

    NEDEN IKI YERLESIM (DUZELTILECEKLER A25): kapak once yalnizca
    KOSUM KOKUNE bakiyordu (`<hedef>/site/index.html` +
    `<hedef>/logs/06_consensus_ranking_summary.json`). Kosum kokleri
    silinince ya da baska bir bilgisayara gecilince kapak yeniden
    uretilemiyordu; 18 Aralik 2026'da tam olarak bu oldu ve kapak tek
    seferlik bir betikle uretilmek zorunda kalindi.

    YAYINLANMIS yerlesimde (`docs/<hedef>/index.html` + `veri.json`)
    kapagin ihtiyac duydugu her sayi ZATEN var: aday sayisi `n`
    alaninda, referans ilac ve esigi gecen sayisi
    `kunye.referans` icinde. Yani yeni bir dosya uretmeye gerek yok --
    eksik olan, kapagin oraya BAKMAMASIYDI. Boylece ayni sayi iki
    dosyaya yazilmiyor, tek kaynak korunuyor.

    Oncelik kosum kokunde: elinde gercek kosum varsa en ayrintili
    kaynak odur (`n_leads` gibi alanlar yalnizca orada).
    """
    taban = kok / hedef
    kosum = taban / "site" / "index.html"
    if kosum.exists():
        return {"sayfa": kosum, "bicim": "kosum",
                "ozet": taban / "logs" / "06_consensus_ranking_summary.json"}
    yayin = taban / "index.html"
    if yayin.exists():
        return {"sayfa": yayin, "bicim": "yayin",
                "ozet": taban / "veri.json"}
    return None


def _ozetten_doldur(bilgi: Dict, bicim: str, o: Dict) -> None:
    """Okunan JSON'dan kapak alanlarini doldurur (bicime gore)."""
    if bicim == "kosum":
        # OLCULDU: kosum ozetinde aday sayisi "n_ranked" adiyla duruyor
        # (referans blogundaki "n_aday" kontrol satirini DISLAYAN
        # sayidir, ayri bir sey).
        bilgi["aday"] = o.get("n_ranked")
        bilgi["lider"] = o.get("n_leads")
        ref = o.get("referans") or {}
    else:
        # Yayinlanmis veri.json: tablodaki bilesik sayisi "n", referans
        # blogu da kunyenin icinde. `n_leads` burada YOK -- uydurmak
        # yerine None birakiliyor (kapak zaten kullanmiyor).
        bilgi["aday"] = o.get("n")
        ref = ((o.get("kunye") or {}).get("referans")) or {}
    if ref.get("kontrol_adi"):
        bilgi["referans"] = ref["kontrol_adi"]
        bilgi["ref_vina"] = ref.get("ref_vina")
        bilgi["esik_gecen"] = ref.get("n_ustunde")
        bilgi["ref_aday"] = ref.get("n_aday")


def kosum_bilgisi(hedef: str, kok: Path) -> Optional[Dict]:
    """Bir hedefin kosumundan kapak icin gereken ozeti cikar.

    Sayfa YOKSA None doner: olmayan bir sayfaya link vermek, linki hic
    vermemekten kotudur.
    """
    yer = yerlesim_bul(hedef, kok)
    if yer is None:
        return None
    bilgi: Dict = {"anahtar": hedef, "ad": hedef, "aday": None,
                   "referans": None, "esik_gecen": None, "tarih": None,
                   "kaynak": yer["bicim"]}
    # Yan hedef mi? Gerekce metni buna gore degisiyor: yan hedefte
    # "gerekce bulunamadi" demek YANLIS olur -- orada gerekce aranmadi,
    # cunku o hedef zaten ilac icin kosmuyor.
    yan_etki = hedef in set(config.YAN_HEDEFLER)
    tanim = H.KATALOG.get(hedef)
    if tanim is not None:
        bilgi["ad"] = tanim.ad
        bilgi["hastalik"] = getattr(tanim, "hastalik", "") or ""
        bilgi["gbm_gerekceli"] = tanim.gbm_gerekceli
        bilgi["gbm_rolu_metni"] = tanim.gbm_rolu_metni(yan_etki)
        bilgi["gbm_kaynak"] = tanim.gbm_kaynak or ""
        # A18 fark 6 / A3: her hedef AYNI kapidan gecmiyor. CNS hedefinde
        # kan-beyin bariyeri kapisi, otekilerde ilac-benzerligi kapisi
        # calisiyor. Kapakta bu hic yazmiyordu; bes hedef ayni tabloda
        # yan yana durdugu icin ayni olcutle elenmis gibi okunuyordu.
        bilgi["cns"] = bool(tanim.cns)
    else:
        # Katalogda olmayan hedef (kisa bicim / JSON): rolu bilemeyiz.
        # Uydurmak yerine bilmedigimizi yaziyoruz.
        bilgi["hastalik"] = ""
        bilgi["gbm_gerekceli"] = False
        bilgi["gbm_rolu_metni"] = ("Katalogda tanımlı değil — "
                                   "glioblastomadaki rolü kayıtlı değil.")
        bilgi["gbm_kaynak"] = ""
        bilgi["cns"] = None
    if yer["ozet"].exists():
        try:
            _ozetten_doldur(bilgi, yer["bicim"],
                            json.loads(yer["ozet"].read_text(
                                encoding="utf-8")))
        except (OSError, ValueError):
            pass
    try:
        bilgi["tarih"] = datetime.fromtimestamp(
            yer["sayfa"].stat().st_mtime,
            timezone.utc).strftime("%d.%m.%Y")
    except OSError:
        pass
    return bilgi


def _satir(b: Dict) -> str:
    ad = html.escape(b["ad"])
    anahtar = html.escape(b["anahtar"])
    # A26: sutun artik "Hastalık" degil, "Glioblastomadaki rolü". Eski
    # haliyle kapak AChE icin "Alzheimer hastaligi", BRAF icin "melanom",
    # CA II icin "glokom" yaziyordu ve site baska hastaliklara bakiyormus
    # gibi gorunuyordu. Bilgi dogruydu ama SORULAN SORU degildi.
    rol = html.escape(b.get("gbm_rolu_metni") or "")
    if not b.get("gbm_gerekceli"):
        # Gerekcesizlik soluk yazilmiyor: ayni puntoda, acikca.
        rol = f'<em>{rol}</em>'
    if b.get("gbm_kaynak"):
        rol += (f'<br><span style="color:#777;font-size:.85em">'
                f'{html.escape(b["gbm_kaynak"])}</span>')
    aday = "—" if b.get("aday") is None else str(b["aday"])
    if b.get("referans") and b.get("ref_vina") is not None:
        ref = (f'{html.escape(str(b["referans"]))}<br>'
               f'<span style="color:#777">{b["ref_vina"]:.2f} kcal/mol</span>')
    else:
        ref = "—"
    if b.get("esik_gecen") is None:
        gecen = "—"
    else:
        gecen = f'{b["esik_gecen"]} / {b.get("ref_aday") or "?"}'
    # A18 fark 6 / A3: hangi kapidan gectigi satirda yaziyor.
    if b.get("cns") is True:
        kapi = "BBB (kan-beyin bariyeri)"
    elif b.get("cns") is False:
        kapi = "ilaç-benzerliği"
    else:
        kapi = "—"
    return (f'    <tr><td><a href="{anahtar}/">{ad}</a></td>'
            f'<td>{rol or "—"}</td>'
            f'<td>{kapi}</td>'
            f'<td class="sayi">{aday}</td><td>{ref}</td>'
            f'<td class="sayi">{gecen}</td></tr>')


def hedefleri_ayir(kosumlar: List[Dict],
                   yanlar: Optional[List[str]] = None) -> tuple:
    """Kosumlari (ana hedefler, yan hedefler) diye ikiye ayirir.

    NEDEN: AChE (Alzheimer) ve MAO-B (Parkinson) bugun yalnizca
    glioblastoma adaylarinin YAN ETKI KONTROLU icin kosuyor. Kapakta
    otekilerle ayni tabloda listelendiklerinde site "Alzheimer ilaci da
    ariyoruz" diye okunuyordu -- kimse boyle bir sey iddia etmemisti.
    Ayirmak hicbir kosumu gizlemiyor, yalnizca hangisinin NE ICIN
    kostugunu yaziyor. Ileride bu ikisi baska bir hastalik profilinin
    ANA hedefi olursa (DUZELTILECEKLER A19), yalnizca `YAN_HEDEFLER`
    degisir, bu fonksiyon degismez.
    """
    kume = set(yanlar if yanlar is not None else config.YAN_HEDEFLER)
    ana = [b for b in kosumlar if b.get("anahtar") not in kume]
    yan = [b for b in kosumlar if b.get("anahtar") in kume]
    return ana, yan


def _tablo(kosumlar: List[Dict], sutun: str = "Glioblastomadaki rolü") -> str:
    satirlar = "\n".join(_satir(b) for b in kosumlar)
    return f"""<table>
  <thead><tr>
    <th>Hedef</th><th>{html.escape(sutun)}</th><th>Ön eleme kapısı</th>
    <th class="sayi">Aday</th>
    <th>Referans ilaç eşiği</th><th class="sayi">Eşiği geçen</th>
  </tr></thead>
  <tbody>
{satirlar}
  </tbody>
</table>"""


def kapak_html(kosumlar: List[Dict], alan_adi: str = "") -> str:
    ana, yan = hedefleri_ayir(kosumlar)
    bolumler = []
    if ana:
        # Gerekcesi olmayan hedef varsa bunu BASLIKTA soyle. Tabloda
        # "yontem ornegi" yazip sebebini hic anlatmamak, okuyanı
        # tabloya bakip tahmin etmeye birakir.
        gerekcesiz = [b for b in ana if not b.get("gbm_gerekceli")]
        ek = ""
        if gerekcesiz:
            adlar = ", ".join(html.escape(b["ad"]) for b in gerekcesiz)
            ek = (f" {adlar} için kaynaklı bir glioblastoma gerekçesi "
                  "bulunamadı; katalogdan çıkarılmadılar ama "
                  "<em>yöntem örneği</em> diye işaretlendiler — kaynak "
                  "bulunmadan &quot;ilgili&quot; de &quot;ilgisiz&quot; de "
                  "denmiyor.")
        bolumler.append("<h2>Ana hedefler</h2>\n"
                        '<p class="alt">Tarama bu hedefler için yapıldı.'
                        + ek + "</p>\n"
                        + _tablo(ana))
    if yan:
        bolumler.append(
            "<h2>Güvenlik taraması (yan hedefler)</h2>\n"
            '<p class="alt">Bu hedeflerde <em>ilaç aranmadı</em>. Yukarıdaki '
            "adayların istenmeyen bir şekilde buralara da bağlanıp "
            "bağlanmadığını ölçmek için koşuldu; sonuçlar kontrol amaçlıdır."
            "</p>\n" + _tablo(yan, "Nörolojik yan etki kontrolü"))
    if not bolumler:
        bolumler.append("<p>Henüz yayınlanmış koşum yok.</p>")
    # A18 fark 6 / A3: hedeflerin HEPSI ayni kapidan gecmiyorsa bunu
    # sayla. Bes hedef yan yana listelendiginde okuyan hepsinin ayni
    # olcutle elendigini varsayiyor; oysa CNS olmayan hedefte beyne
    # gecis HIC OLCULMUYOR. Bu, sayilari karsilastirilabilir sanmaya
    # yol aciyordu.
    kapilar = {b.get("cns") for b in kosumlar if b.get("cns") is not None}
    if len(kapilar) > 1:
        disi = [html.escape(b["ad"]) for b in kosumlar
                if b.get("cns") is False]
        bolumler.append(
            '<div class="not"><strong>Hedefler aynı kapıdan geçmedi.</strong> '
            "Beyin hedefi işaretli olanlarda ön eleme <em>kan-beyin "
            "bariyeri</em> kuralıyla, ötekilerde <em>ilaç-benzerliği</em> "
            "(Lipinski+Veber) kuralıyla yapıldı. Yani "
            + ", ".join(disi) +
            " adaylarının beyne geçip geçemeyeceği <strong>hiç "
            "ölçülmedi</strong>. Bu hedeflerin &quot;eşiği geçen&quot; "
            "sayıları, beyin hedefleriyle aynı elemeden geçmiş sayılar "
            "değildir; yan yana koyup doğrudan kıyaslamayın. "
            "(Açık iş: DUZELTILECEKLER A3.)</div>")
    govde = "\n\n".join(bolumler)
    bugun = datetime.now(timezone.utc).strftime("%d.%m.%Y")
    adres = (f'<p class="alt">{html.escape(alan_adi)}</p>' if alan_adi else "")
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OnkoSilico — denizel doğal ürün sanal taraması</title>
<meta name="description" content="Hedefi seçilebilir denizel doğal ürün
sanal tarama aracı. Aşağıdakiler bu araçla yapılmış örnek koşumlardır.">
<style>{CSS}</style>
</head>
<body>
<div class="kutu">
<h1>OnkoSilico</h1>
<p class="alt">Hedefi seçilebilir denizel doğal ürün sanal tarama
<strong>aracı</strong>. İlk hedefi glioblastoma.</p>
{adres}

<div class="not">
<strong>Aşağıdakiler bu araçla yapılmış örnek koşumlardır.</strong>
Bir keşif iddiası, bir bulgu duyurusu ya da bitmiş bir çalışma değildir;
aracın ne ürettiğini göstermek için buradalar. Aynı koşumu kendi
molekülünüzle siz de yapabilirsiniz — her hedefin sayfasında bağlantısı var.
</div>

{govde}

<div class="not">
<strong>Bu sayılar ne demek değil.</strong> &quot;Eşiği geçen&quot;, adayın
o hedefte klinik referans ilaçtan daha iyi bir Vina skoru aldığı anlamına
gelir — <em>ilaç olacağı</em> anlamına gelmez. Docking skoru bir sıralama
aracıdır, bağlanma serbest enerjisinin ölçümü değildir. Vina skorları
farklı reseptörler arasında doğrudan kıyaslanamaz; her hedef yalnızca
<em>kendi</em> referansıyla karşılaştırılır. Hiçbir sonuç deneysel
doğrulama yerine geçmez.
</div>

<footer>
Üretim: <code>python src/kapak.py</code> — {bugun}.
Yöntem, sınırlar ve ham tablolar her hedefin kendi sayfasında.
</footer>
</div>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="OnkoSilico kapak sayfasi")
    ap.add_argument("--cikti", default="docs", help="varsayilan: docs")
    ap.add_argument("--kok", default=None,
                    help="kosumlarin bulundugu kok (varsayilan: proje koku)")
    ap.add_argument("--alan-adi", default=None)
    args = ap.parse_args()

    kok = Path(args.kok).expanduser().resolve() if args.kok \
        else config.PROJECT_ROOT
    cikti = Path(args.cikti).expanduser().resolve()
    # Alan adi ucuncu bir yerden de okunuyor: yayin klasorundeki CNAME.
    # NEDEN (A25'in ikinci yarisi): kapak yayindan yeniden uretilirken
    # --alan-adi unutulunca adres satiri SESSIZCE dusuyordu. Alan adi
    # zaten `docs/CNAME` dosyasinda yaziyor -- GitHub Pages onu okuyor,
    # kapak da okuyabilir. Boylece yeniden uretim hicbir bayrak
    # gerektirmiyor.
    alan = args.alan_adi or (config.ortam_oku("ALAN_ADI") or "")
    if not alan:
        cname = cikti / "CNAME"
        if cname.exists():
            try:
                alan = cname.read_text(encoding="utf-8").strip().splitlines()[0]
            except (OSError, IndexError):
                alan = ""

    kosumlar = []
    for anahtar in H.KATALOG:
        b = kosum_bilgisi(anahtar, kok)
        if b:
            kosumlar.append(b)
    if not kosumlar:
        sys.exit(
            f"[HATA] {kok} altinda sitesi uretilmis hedef YOK.\n"
            "  Iki yerlesim araniyor:\n"
            f"    - kosum koku  : {kok}/<hedef>/site/index.html\n"
            f"    - yayinlanmis : {kok}/<hedef>/index.html\n"
            "  Kosum kokun baska bir yerdeyse --kok ile goster; yayindan\n"
            "  uretmek icin: python src/kapak.py --kok docs --cikti docs\n"
            "  Hic kosum yoksa once 07_yayinla.py kostur.")

    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / "index.html").write_text(kapak_html(kosumlar, alan),
                                      encoding="utf-8", newline="\n")
    print(f"  [ok] {cikti / 'index.html'}  ({len(kosumlar)} hedef)")
    for b in kosumlar:
        # Sayilarin NEREDEN okundugu yaziliyor: ayni kapak iki farkli
        # kaynaktan uretilebiliyor, hangisinin kullanildigi gorunmezse
        # eksik bir sayinin sebebi aranamaz.
        print(f"    - {b['ad']:10s} aday={b.get('aday')}  "
              f"esigi gecen={b.get('esik_gecen')}  "
              f"[{b.get('kaynak')}]")


if __name__ == "__main__":
    main()
