#!/usr/bin/env python3
"""
sonuc_gorunumu.py — YAYINLANMIS bir hedef sayfasindan sonuc govdesini cikarir.

NEDEN BOYLE (A33, 2. parca):
Arat hedef basina ayri sayfa istemiyor. Hedef bir SECIMDIR, ayri bir yer
degil. Yani `docs/egfr/index.html`, `docs/vegfr2/index.html` ... yerine TEK
bir `docs/sonuclar.html` olacak ve hedefler o sayfanin icinde secilecek.

Tek sayfayi kurmanin iki yolu vardi:

  (1) Her blogu (kunye, yontem, suzgec, defter, figurler) SIFIRDAN yeniden
      uretmek. Bunun icin `07_yayinla.py`'nin yarisini ikinci kez cagirmak
      ve bazi bloklarin ihtiyac duydugu kosum dosyalarina (ornek:
      `results/tum_ligandlar_durum.csv`) yeniden ulasmak gerekiyordu. O
      dosyalar yayinlanmis `docs/` agacinda YOK. Yani yeniden uretim,
      bugun yayinda GORUNEN bazi bolumleri sessizce dusururdu.

  (2) Yayinlanmis sayfanin KENDISINDEN okumak. Her sey zaten orada ve
      zaten dogru: o sayfa gercek kosum sirasinda, gercek dosyalarla
      uretildi.

Ikincisi secildi. Ayni karar A25'te de verilmisti (kapak artik yayindan
yeniden uretiliyor) ve sebebi aynidir: **tek kaynak**. Ayni sayiyi iki
ayri yerde yeniden hesaplamak, ikisinden birinin sessizce eskimesi
demektir.

SINIR (gizlenmiyor): bu modul HTML icinde metin ariyor, yani
`07_yayinla.py`'nin sayfa iskeletine bagli. Iskelet degisirse burasi da
degismeli. Bu yuzden her cikarim BASARISIZ OLDUGUNDA sessizce bos donmez,
`GovdeYok` atar -- eksik bir bolumu fark etmeden yayinlamaktansa uretim
dursun.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Dict, List, Optional

# Sayfa iskeletindeki sabit isaretler. 07_yayinla.SAYFA ile AYNI olmak
# zorundalar; tests/test_tek_sayfa.py ikisini karsilastiriyor, yani bu
# ikisi birbirinden sessizce ayrilamaz.
# A62: govde artik SEKME GRUBUYLA basliyor. Isaret kunye karti kalsaydi,
# cikarilan parca grup etiketinin ICINDEN baslardi: acilmamis bir div
# tek sayfaya girer, sekmeler kurulmaz ve sayfanin yapisi bozulurdu.
# `tests/test_tek_sayfa.py` bu isaretin sablonda gercekten gectigini
# olcuyor, yani ikisi sessizce ayrilamaz.
BAS_ISARET = '<div class="sekme-grubu"'
SON_ISARET = "<footer>"
STIL_BAS = "<style>"
# A64 NOTU: yayindaki sayfalara ELLE konmus "bu sonuclar eski eleme
# kapisiyla kostu" uyarisi (bkz. `yayin_notu`).
YAYIN_NOTU = re.compile(
    r"[ \t]*<!-- A64 NOTU.*?-->\s*<p class=\"capa\".*?</p>\n", re.S)
STIL_SON = "</style>"

# Sayfa govdesinde gecen ve TEK SAYFADA cakisacak id'ler. Bes hedefin
# govdesi yan yana konunca bes tane `id="tablo"` olurdu; tarayici ilkini
# bulur, otekiler olu kalir. Her id'nin sonuna hedef anahtari ekleniyor.
CAKISAN_IDLER = (
    "tablo", "ara", "sayi", "refsuz", "offsuz", "veri",
    # A61/3b: 3B poz bolumunun kimlikleri. Bes hedefin bolumu yan yana
    # durdugu icin bunlar da cakisir; sonek EKLENMEZSE tarayici ilkini
    # bulur ve oteki dort hedefin dugmeleri OLU kalir -- sayfa cokmedigi
    # icin bu yalnizca deneyerek gorulur.
    "poz-ac", "poz-durum", "poz-not", "poz-alan", "poz-ligand",
    "poz-pozlar", "poz-goruntu", "poz-bilgi", "poz-durustluk-ek",
    "poz-kristal", "poz-etkilesim", "poz-rezidu", "poz-yuzey",
    "poz-hidrojen", "poz-tam", "poz-png", "poz-sdf", "poz-pdb",
)


# A61/3b: 3B bolumunun durustluk kutusunun okudugu kunye alanlari.
# `docs/poz-bolum.js` icindeki `durustluk_yaz` ile AYNI olmali: orada
# `kunye.hedef_anahtari` katalogdaki hedefi buluyor, `kunye.hedef_notu`
# da o kosumun kendi uyarisini (ornek: MAO-B'de FAD kofaktoru) yaziyor.
POZ_KUNYE_ALANLARI = ("hedef_anahtari", "hedef_notu")


class GovdeYok(Exception):
    """Yayinlanmis sayfadan sonuc govdesi cikarilamadi."""


def _stil(sayfa: str) -> str:
    """Sayfanin kendi CSS'i. Bes hedef ayni CSS'i kullaniyor; tek sayfada
    bir kez yaziliyor."""
    i = sayfa.find(STIL_BAS)
    j = sayfa.find(STIL_SON, i + 1)
    if i < 0 or j < 0:
        raise GovdeYok("sayfada <style> blogu bulunamadi")
    return sayfa[i + len(STIL_BAS):j]


def _idleri_ayir(parca: str, anahtar: str) -> str:
    """id="tablo" -> id="tablo--egfr" (ve ona bakan her secici).

    YALNIZCA bilinen id'ler degistiriliyor. Metnin icinde gecen rastgele
    bir kelimeye dokunulmuyor: desen `id="..."` ve `for="..."` bicimine
    sabitlenmis durumda.
    """
    for ad in CAKISAN_IDLER:
        parca = re.sub(rf'(\bid=")({re.escape(ad)})(")',
                       rf'\1\2--{anahtar}\3', parca)
        parca = re.sub(rf'(\bfor=")({re.escape(ad)})(")',
                       rf'\1\2--{anahtar}\3', parca)
    return parca


def _yollari_tasi(parca: str, anahtar: str) -> str:
    """Goreli yollari bir ust klasore gore duzeltir.

    Hedefin sayfasi `docs/<hedef>/index.html` idi; oradaki
    `figures/x.png` bagi `docs/<hedef>/figures/x.png` demekti. Tek sayfa
    `docs/sonuclar.html` oldugu icin ayni bag artik `<hedef>/figures/x.png`
    olmali. Duzeltilmezse figurler sessizce KIRIK gorunur -- kirik resim
    hic resim olmamasindan kotudur.
    """
    parca = parca.replace('src="figures/', f'src="{anahtar}/figures/')
    parca = parca.replace('href="figures/', f'href="{anahtar}/figures/')
    # A61/2 (24 Aralik 2026): yapi cizimleri de ayni yolu izliyor. Bu satir
    # OLMAZSA cizimler tek sayfada KIRIK RESIM olarak cikar -- sayfa
    # cokmedigi icin yalnizca BAKARAK gorulur.
    parca = parca.replace('src="cizimler/', f'src="{anahtar}/cizimler/')
    parca = parca.replace('href="veri.json"', f'href="{anahtar}/veri.json"')
    return parca


def govde_cikar(sayfa: str, anahtar: str) -> str:
    """Yayinlanmis sayfanin SONUC govdesini dondurur.

    Alinan: kunye kartindan footer'a kadar olan her sey (kunye, yontem,
    siralama araclari, tablo, ligand defteri, figurler).
    Alinmayan: h1 basligi, alt baslik, Colab seridi ve footer -- bunlar
    tek sayfada BIR KEZ, en ustte ve en altta duruyor; hedef basina
    tekrarlanmalari ekrani bes kat uzatmaktan baska is gormezdi.
    """
    i = sayfa.find(BAS_ISARET)
    if i < 0:
        raise GovdeYok(f"'{BAS_ISARET}' bulunamadi — sayfa iskeleti degismis "
                       f"olabilir (bkz. 07_yayinla.SAYFA)")
    j = sayfa.find(SON_ISARET, i)
    if j < 0:
        raise GovdeYok(f"'{SON_ISARET}' bulunamadi — sayfa iskeleti degismis "
                       f"olabilir (bkz. 07_yayinla.SAYFA)")
    parca = sayfa[i:j].rstrip()
    # footer'i acan `<` ile biten artik satiri at.
    parca = re.sub(r"<\s*$", "", parca).rstrip()
    return _yollari_tasi(_idleri_ayir(parca, anahtar), anahtar)


def yayin_notu(sayfa: str) -> str:
    """Yayindaki sayfada duran elle konmus uyari notu; yoksa "".

    NEDEN GEREKTI (A84, 27 Aralik 2026'da OLCULDU): "Bu sayfadaki sonuclar
    26 Aralik 2026'dan onceki eleme kapisiyla kostu" uyarisi hedef
    sayfalarinda ve tek sayfada duruyordu, ama uretici onu BILMIYORDU:
    `kapak.py` yeniden kosunca uyari tek sayfadan SESSIZCE siliniyordu.
    Artik hedefin kendi sayfasindan okunuyor. Hedef yeni kapiyla yeniden
    kosup yayinlaninca yeni sayfada not olmayacak ve buradan da
    kendiliginden kalkacak.
    """
    m = YAYIN_NOTU.search(sayfa)
    return m.group(0) if m else ""


def veri_oku(yol: Path) -> Dict:
    """Hedefin veri.json'u. Bozuksa SESSIZ gecmez."""
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise GovdeYok(f"{yol} okunamadi: {exc}") from exc


def hedef_paketi(anahtar: str, sayfa_yolu: Path,
                 veri_yolu: Path) -> Dict:
    """Tek sayfaya girecek bir hedefin her seyi: govde + veri + baslik."""
    try:
        ham = sayfa_yolu.read_text(encoding="utf-8")
    except OSError as exc:
        raise GovdeYok(f"{sayfa_yolu} okunamadi: {exc}") from exc
    veri = veri_oku(veri_yolu)
    kunye = veri.get("kunye") or {}
    # A61/3b: poz dosyalari sayfanin YANINDA, `docking/` altinda duruyor
    # (asama 7 oraya kopyaladi). Tek sayfa onlari `<hedef>/docking/`
    # adresinden indirecek; burada yalnizca NE OLDUGU okunuyor, dosya
    # okunmuyor -- tek sayfa megabaytlarca pozu icine gomemez.
    poz_dizin = sayfa_yolu.parent / "docking"
    poz_adlar = (sorted(q.name for q in poz_dizin.iterdir() if q.is_file())
                 if poz_dizin.is_dir() else [])
    poz_bayt = sum((poz_dizin / ad).stat().st_size for ad in poz_adlar)
    return {
        "anahtar": anahtar,
        "govde": govde_cikar(ham, anahtar),
        "poz_adlar": poz_adlar,
        "poz_bayt": poz_bayt,
        "stil": _stil(ham),
        "yayin_notu": yayin_notu(ham),
        "veri": veri,
        "hedef_adi": kunye.get("hedef_adi") or anahtar.upper(),
        "hedef_satiri": kunye.get("hedef") or "",
        "tarih": kunye.get("tarih") or "",
        "n": veri.get("n"),
    }


def veri_blogu(paketler: List[Dict]) -> str:
    """Butun hedeflerin verisini TEK bir JSON olarak gomer.

    NEDEN GOMULU, neden `fetch` degil: bu sayfa cift tiklanarak da
    acilabilmeli (bugunku sayfalarin da sozu bu: "sunucu gerekmez").
    `file://` ile acilan bir sayfada `fetch` tarayici tarafindan
    engellenir; tablo bos gorunur ve sebebi yalnizca gelistirici
    konsolunda yazar. Gomulu veri bu tuzagi tamamen ortadan kaldirir.
    Karsiligi: sayfa buyur (bes hedefte ~70 kB JSON). Kabul edildi.
    """
    paket = {p["anahtar"]: {"kolonlar": p["veri"].get("kolonlar", []),
                            "satirlar": p["veri"].get("satirlar", []),
                            # A61/3b: 3B bolumunun durustluk cumleleri
                            # kunyeden okunuyor. KUNYENIN TAMAMI DEGIL:
                            # tamami hedef basina 32 kB ve buyugu ADMET
                            # kartlari -- 3B'nin isine yaramayan 160 kB
                            # her ziyaretciye inerdi. Alinan alanlar
                            # asagida ADIYLA yaziyor.
                            "kunye": {a: (p["veri"].get("kunye") or {}).get(a)
                                      for a in POZ_KUNYE_ALANLARI},
                            "n": p["veri"].get("n")}
             for p in paketler}
    gomulu = json.dumps(paket, ensure_ascii=False, allow_nan=False)
    # `</script>` gomulu JSON icinde gecerse HTML ayristiricisi script'i
    # ERKEN kapatir ve sayfanin tamami bozulur.
    return gomulu.replace("</", "<\\/")


def notlar_blogu(paketler: List[Dict]) -> str:
    """Hedef sayfalarindaki uyari notlari, her biri BIR kez.

    Tek bir hedef bile notu tasiyorsa gosteriliyor: eski kapiyla kosmus
    bir sonuc sayfada dururken uyariyi kaldirmak, fazladan uyarmaktan
    daha kotu.
    """
    goruldu: List[str] = []
    for p in paketler:
        n = p.get("yayin_notu") or ""
        if n and n not in goruldu:
            goruldu.append(n)
    return "\n" + "".join(goruldu) if goruldu else ""


def _stil_ortak(paketler: List[Dict]) -> str:
    """Hedef sayfalarinin CSS'i. Bes hedef AYNI CSS'ten geliyor; tek
    sayfaya bir kez yaziliyor.

    Farkli cikarsa (ornek: biri eski bir surumle uretilmis) hepsi
    yaziliyor ve son yazilan kazaniyor. Sessizce yalnizca ilkini alip
    otekilerin gorunumunu bozmaktansa, bu durus daha dogru.
    """
    goruldu: List[str] = []
    for p in paketler:
        s = p.get("stil") or ""
        if s and s not in goruldu:
            goruldu.append(s)
    return "\n".join(goruldu)


def secici_blogu(paketler: List[Dict], yanlar: Optional[set] = None) -> str:
    """Hedef secici: sayfanin icinde, bagsiz. Hedef bir SECIMDIR.

    Eskiden burada her hedefe giden bir <a> vardi ve tiklayan baska bir
    sayfaya gidiyordu. Artik dugme: ayni sayfada bolum degistiriyor.
    """
    yanlar = yanlar or set()
    dugmeler = []
    for p in paketler:
        yan = p["anahtar"] in yanlar
        etiket = html.escape(p["hedef_adi"])
        if yan:
            etiket += ' <span class="rozet">güvenlik</span>'
        dugmeler.append(
            f'<button type="button" class="hedef-tus" '
            f'data-hedef="{html.escape(p["anahtar"])}">{etiket}</button>')
    return '<div class="hedef-secici" role="tablist">' \
           + "".join(dugmeler) + "</div>"
