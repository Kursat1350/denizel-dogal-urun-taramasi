#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAYFA DİLİ — ÜRETİLEN sayfaların (kapak ve sonuç sayfası) İngilizcesi (A72).

`docs/hesapla.html` elle yazılıyor ve anahtarları bir kez konup sayfada
duruyor (`src/dil_anahtarlari.py`). Kapak (`src/kapak.py`) ve sonuç
sayfası (`src/07_yayinla.py`) ise HER KOŞUMDA YENİDEN ÜRETİLİYOR. Oraya
elle anahtar konamaz; bu modül sayfa yazılırken çağrılıyor ve her
Türkçe bloğa anahtarı kendisi koyuyor.

ANAHTAR METİNDEN TÜRETİLİYOR, SIRADAN DEĞİL. `hesapla.html` için tersi
seçilmişti (metin düzeltilince çeviri düşmesin diye). Burada sıra
kullanılamaz: sonuç sayfasının içeriği hedefe ve koşuma göre değişiyor;
sıra anahtarı EGFR sayfasında bir cümleye, AChE sayfasında başka bir
cümleye denk gelir ve İngilizce YANLIŞ cümleye yapışırdı. Metinden
türeyen anahtarda en kötü durum, metin değişince çevirinin bulunamaması:
o zaman Türkçesi " (Türkçe)" işaretiyle görünür. Yanlış çeviri yerine
görünen bir eksik.

SAYILAR ANAHTARA GİRMİYOR. "Girdide 200 ligand vardı" ile "Girdide 5000
ligand vardı" aynı cümle. Sayılar `{0}`, `{1}`… yer tutucusuna çevriliyor
ve bloğun `data-dil-s` özniteliğinde (`200|20|10`) saklanıyor; `dil.js`
İngilizcede yer tutucuları o sayılarla dolduruyor. Böylece kullanıcının
kendi koşumunun sayfası da, sayıları farklı olsa bile, çevrilmiş çıkıyor.
İngilizcede sıra değişebilir: `{1}`, `{0}`'dan önce gelebilir.

KÜNYE SATIRI (`<div><b>Etiket</b>değer</div>`) İKİ AYRI ANAHTAR alıyor:
etiket ve değer. Tek blok olsaydı her etiket-değer ikilisi ayrı bir
çeviri isterdi (beş hedef × on dört satır); ayrılınca etiket bir kez,
değer (çoğu katalogdan gelen bir cümle) bir kez çevriliyor.

ÇEVİRİNİN KENDİSİ `src/sayfa_ingilizce.py`de. Anahtarın Türkçesi orada
okunur biçimde yazılıyor: `**kalın**`, `*eğik*`, `` `kod` ``.
Katalogdan gelen cümlelerin İngilizcesi ayrıca yazılmıyor:
`src/katalog_ingilizce.py`den otomatik alınıyor.

Kullanım:
    py -3 -X utf8 src/sayfa_dili.py --eksik docs/sonuclar.html docs/index.html docs/*/sonuc.html
    py -3 -X utf8 src/sayfa_dili.py --yaz   (docs/dil-en-sayfa.js üretir)
    py -3 -X utf8 src/sayfa_dili.py --sayfaya docs/*/sonuc.html
        (YAYINDAKİ sayfaya, baştan üretmeden, anahtar ve dil betiği koyar)
"""
from __future__ import annotations

import struct
import html
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dil_anahtarlari as D  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
EN_YOL = KOK / "docs" / "dil-en-sayfa.js"

# Metin taşıyan bloklar: `hesapla.html`dekilerin hepsi, artı tablo hücresi
# (`td`: sonuç tablolarının açıklama sütunları), sekme başlığı (`title`)
# ve YAPRAK `div` (içinde başka blok olmayan; künye satırları böyle).
BLOKLAR = D.BLOKLAR + ("td", "title", "div")
# Bunları taşıyan blok ÇEVRİLMİYOR, Türkçe kalıyor. Sebep: çeviri bloğun
# içini yeniden kuruyor ve bu ögeleri düz metne indirirdi — bağlantı
# tıklanmaz olur, resim kaybolurdu. Sayısı `--eksik` çıktısında yazıyor.
DOKUNMA = re.compile(r"<(?:img|svg|canvas|button|select|textarea)\b", re.I)
# KORUNAN ögeler: blok çevrilirken yeniden KURULMUYOR, sayfadaki ögenin
# kendisi yerine konuyor (bağlantının adresi, rozetin rengi kaybolmasın).
# Form kutusu da korunuyor ama ona `data-dil-koru` gerekmiyor: `dil.js`
# kutuları zaten tanıyor.
KORUNAN = re.compile(r"<(a)\b[^>]*>([\s\S]*?)</a\s*>"
                     r"|<(span)\s[^>]*class=[^>]*>([^<]*)</span\s*>", re.I)
KUTU = re.compile(r"<input\b[^>]*>", re.I)
SINIFLI_SPAN = r"<span\s[^>]*class=[^>]*>[^<]*<(?!/span)"
BICIM = {"strong": "b", "b": "b", "em": "i", "i": "i", "code": "k"}
# Yer tutucuya giden parçalar. Sayı (tek başına duran: "VEGFR2"deki 2
# değil, "200 ligand"daki 200), pozitif kontrolün adı ("Erlotinib_control")
# ve ChEMBL kimliği. Üçü de koşuma göre değişiyor, cümle değişmiyor.
SAYI = re.compile(r"(?<![A-Za-z0-9_])(?:\d+(?:[.,]\d+)*|[A-Z][A-Za-z]*_control"
                  r"|CHEMBL\d+)(?![A-Za-z_0-9])")
KUNYE = re.compile(r"^\s*<b>([^<]+)</b>([^<]+)$")
# " · " ile dizilmiş düz metin (ADMET uyarı satırı, sayfa alt yazısı):
# her parça AYRI anahtar alıyor. Tek anahtar olsaydı her uyarı birleşimi
# (dokuz uç nokta, iki düzey) ayrı bir çeviri isterdi.
AYRAC = " · "
# ÇEVRİLMEYECEK bölge (A84): "Öğren" yazılarının gövdesi şimdilik yalnızca
# Türkçe (Arat'ın kararı). Bu iki işaretin arasına anahtar KONMUYOR; konsaydı
# İngilizce kipte her paragrafın sonuna " (Türkçe)" eklenirdi. Sayfa bunun
# yerine başta tek bir not gösteriyor (`src/ogren.py`).
DIL_YOK_BAS = "<!--dil-yok-->"
DIL_YOK_SON = "<!--/dil-yok-->"
_DIL_YOK = re.compile(re.escape(DIL_YOK_BAS) + r"[\s\S]*?"
                      + re.escape(DIL_YOK_SON))


def _cevrilmez(ham: str) -> List[range]:
    return [range(m.start(), m.end()) for m in _DIL_YOK.finditer(ham)]


# ---------------------------------------------------------------------------
# Şablon: blok içeriği -> (sayısız şablon, sayılar)
# ---------------------------------------------------------------------------
def _coz(deger):
    """HTML varlıklarını çöz: `dil.js` metni `textContent` ile yazıyor."""
    if isinstance(deger, str):
        return html.unescape(deger)
    cikti = []
    for p in deger:
        if isinstance(p, str):
            cikti.append(html.unescape(p))
        else:
            cikti.append({k: (html.unescape(v) if isinstance(v, str) else v)
                          for k, v in p.items()})
    return cikti


def sablon(deger) -> Tuple[Union[str, list], List[str]]:
    """Sayıları `{0}`, `{1}`… ile değiştir; sayıları sırayla döndür."""
    sayilar: List[str] = []

    def degistir(m):
        sayilar.append(m.group(0))
        return "{%d}" % (len(sayilar) - 1)

    def tek(s):
        return SAYI.sub(degistir, s)

    if isinstance(deger, str):
        return tek(deger).strip(), sayilar
    cikti = []
    for p in deger:
        if isinstance(p, str):
            cikti.append(tek(p))
        else:
            cikti.append({k: (tek(v) if isinstance(v, str) else v)
                          for k, v in p.items()})
    # Baştaki ve sondaki boşluk anahtarı değiştirmesin.
    if cikti and isinstance(cikti[0], str):
        cikti[0] = cikti[0].lstrip()
    if cikti and isinstance(cikti[-1], str):
        cikti[-1] = cikti[-1].rstrip()
    cikti = [p for p in cikti if p != ""]
    return cikti, sayilar


PARCA_ISARET = {"b": "**", "i": "*", "k": "`"}


def yaziya(s) -> str:
    """Şablonu okunur tek satıra çevir (çeviri tablosunun anahtarı).

    Korunan öge (bağlantı, rozet, form kutusu) `[[0]]`, `[[1]]`… olarak
    yazılıyor: "burada sayfadaki öge dursun".
    """
    if isinstance(s, str):
        return s
    parca = []
    for p in s:
        if isinstance(p, str):
            parca.append(p)
        elif "x" in p:
            parca.append("[[%d]]" % p["x"])
        else:
            for harf, isaret in PARCA_ISARET.items():
                if harf in p:
                    parca.append(isaret + p[harf] + isaret)
                    break
    return "".join(parca)


_ISARET_DESENI = re.compile(
    r"\*\*(.+?)\*\*|`(.+?)`|\*(.+?)\*|\[\[(\d+)\]\]")


def yazidan(metin: str):
    """`yaziya`nın tersi: İngilizce yazıyı `dil.js`in parça biçimine çevir."""
    if not _ISARET_DESENI.search(metin):
        return metin
    parcalar: list = []
    yer = 0
    for m in _ISARET_DESENI.finditer(metin):
        if m.start() > yer:
            parcalar.append(metin[yer:m.start()])
        if m.group(1) is not None:
            parcalar.append({"b": m.group(1)})
        elif m.group(2) is not None:
            parcalar.append({"k": m.group(2)})
        elif m.group(4) is not None:
            parcalar.append({"x": int(m.group(4))})
        else:
            parcalar.append({"i": m.group(3)})
        yer = m.end()
    if yer < len(metin):
        parcalar.append(metin[yer:])
    return parcalar


def _parcalar(ic: str):
    """Blok içeriği -> (parça listesi ya da düz metin, korunan ögeler).

    `dil_anahtarlari.parcalara_ayir`ın aynısı, iki farkla: bağlantı ve
    sınıflı `span` KORUNAN öge oluyor (`{"x": sıra}`), ve biçim etiketinin
    içindeki etiketler düz metne iniyor (`<strong>… <u>…</u></strong>`).
    Korunan ögeler yalnızca bloğun DOĞRUDAN çocuğuysa korunuyor; `dil.js`
    de yalnızca doğrudan çocuklara bakıyor.
    Döner: korunanlar = [(başlangıç, bitiş, iç metin), …] (`ic` içinde).
    """
    desen = re.compile(
        r"<(strong|b|em|i|code)\b[^>]*>([\s\S]*?)</\1\s*>"
        r"|" + KORUNAN.pattern + r"|" + KUTU.pattern, re.I)
    parcalar: list = []
    korunan = []
    sira = 0
    yer = 0
    bicimli = False

    def duz(s):
        return D._duzelt(re.sub(r"<[^>]+>", "", s))

    for m in desen.finditer(ic):
        on = duz(ic[yer:m.start()])
        if on:
            parcalar.append(on)
        if m.group(1):
            parcalar.append({BICIM[m.group(1).lower()]: duz(m.group(2))})
            bicimli = True
        elif m.group(3) or m.group(5):
            parcalar.append({"x": sira})
            korunan.append((m.start(), m.end(), m.group(4) if m.group(3)
                            else m.group(6)))
            sira += 1
        else:
            parcalar.append({"x": sira})
            sira += 1
        yer = m.end()
    kuyruk = duz(ic[yer:])
    if kuyruk:
        parcalar.append(kuyruk)
    if not bicimli and sira == 0:
        return "".join(parcalar), korunan
    # Yalnızca baştaki form kutusu + metin: düz metin say. `dil.js` düz
    # çeviride kutuyu kendisi başa koyuyor (`hesapla.html` de böyle).
    if (not bicimli and sira == 1 and not korunan and parcalar
            and parcalar[0] == {"x": 0}):
        return "".join(p for p in parcalar[1:] if isinstance(p, str)), korunan
    return parcalar, korunan


def _fnv(birimler, h: int) -> str:
    for c in birimler:
        h ^= c
        h = (h * 16777619) & 0xFFFFFFFF
    return "%08x" % h


def anahtar(yazi: str) -> str:
    """Türkçe yazının anahtarı.

    NİÇİN FNV, NİÇİN SHA1 DEĞİL: aynı anahtarı TARAYICI da hesaplıyor
    (`dil.js` içindeki `anahtar`). Tablo hücreleri ve 3B görüntüleyicinin
    notları sayfa açıldıktan sonra betikle yazılıyor; onları çevirmek için
    tarayıcının da metinden anahtarı bulması gerekiyor. FNV-1a birkaç
    satırla iki dilde aynı yazılıyor. Çakışma olmasın diye iki geçiş var
    (düz ve ters sırayla), anahtar 16 onaltılık hane.
    Birimler UTF-16: JavaScript dizeleri öyle sayıyor.
    """
    ham = yazi.encode("utf-16-le")
    birimler = struct.unpack("<%dH" % (len(ham) // 2), ham)
    return ("s." + _fnv(birimler, 0x811C9DC5)
            + _fnv(reversed(birimler), 0x811C9DC5))


def normal(yazi: str) -> str:
    """Tablo karşılaştırması için boşlukları tek boşluğa indir."""
    return re.sub(r"\s+", " ", yazi).strip()


# ---------------------------------------------------------------------------
# Sayfaya anahtar koyma
# ---------------------------------------------------------------------------
def _bloklar(ham: str) -> List[Dict]:
    atla = D._yok_sayilan_araliklar(ham)
    cevrilmez = _cevrilmez(ham)
    # İçinde etiket taşıyan SINIFLI `span` da bir blok sayılıyor
    # (`<span class="kolab-metin"><b>…</b> … <a>…</a></span>`): o span
    # düz metne indirilseydi içindeki bağlantı bloğun doğrudan çocuğu
    # olmaz, `dil.js` onu koruyamaz ve İngilizcede kaybolurdu.
    ic_desen = re.compile(r"<(" + "|".join(BLOKLAR) + r")\b"
                          + r"|" + SINIFLI_SPAN, re.I)
    bulunan = []
    for etiket in BLOKLAR + ("span",):
        # ÇAKIŞAN arama: her açılış etiketinden ilk kapanışa kadar. Tek
        # bir `finditer` kullanılsaydı `<div class="kunye"><div>…</div>`
        # dış eşleşmesi içteki ilk `<div>`i YUTARDI ve künyenin ilk satırı
        # anahtarsız kalırdı (tarayıcıda görüldü: "Hedef" satırı Türkçe).
        acilis = re.compile(rf"<{etiket}(\s[^>]*)?>", re.I)
        kapanis = re.compile(rf"</{etiket}\s*>", re.I)
        for m in acilis.finditer(ham):
            if etiket != "title" and D._icerde_mi(m.start(), atla):
                continue
            if D._icerde_mi(m.start(), cevrilmez):
                continue
            k = kapanis.search(ham, m.end())
            if not k:
                continue
            ic = ham[m.end():k.start()]
            if etiket == "span" and not (
                    "class=" in (m.group(1) or "") and "<" in ic):
                continue
            if ic_desen.search(ic):
                continue
            bulunan.append({"etiket": etiket, "bas": m.start(),
                            "son": k.end(), "oznitelik": m.group(1) or "",
                            "ic": ic})
    bulunan.sort(key=lambda b: b["bas"])
    return bulunan


def _turkce(yazi: str, bilinen: set) -> bool:
    return normal(yazi) in bilinen or D.turkce_mi(yazi)


def _oznitelik(yazi: str, sayilar: List[str]) -> str:
    s = ' data-dil="%s"' % anahtar(normal(yazi))
    if sayilar:
        s += ' data-dil-s="%s"' % html.escape("|".join(sayilar))
    return s


def anahtarla(ham: str, bilinen: Optional[set] = None,
              sayac: Optional[Dict] = None) -> str:
    """Üretilen sayfanın Türkçe bloklarına `data-dil` koy.

    Zaten anahtarı olan bloğa dokunmaz, yani iki kez çağrılması sayfayı
    değiştirmez. `sayac` verilirse içine sayımlar yazılır.
    """
    if bilinen is None:
        bilinen = bilinen_turkce()
    sayac = sayac if sayac is not None else {}
    degisim = []  # (bas, son, yeni)
    for b in _bloklar(ham):
        # Anahtarı olan blok ya da içine anahtar konmuş blok (künye
        # satırı, " · " dizisi): ikinci geçişte DOKUNULMUYOR.
        if "data-dil" in b["oznitelik"] or "data-dil" in b["ic"]:
            continue
        duz = re.sub(r"<[^>]+>", " ", b["ic"])
        if not normal(html.unescape(duz)):
            continue
        k = KUNYE.match(b["ic"]) if b["etiket"] == "div" else None
        if k:
            etiket_y, etiket_s = sablon(_coz(normal(k.group(1))))
            deger_y, deger_s = sablon(_coz(normal(k.group(2))))
            if not (_turkce(etiket_y, bilinen) or _turkce(deger_y, bilinen)):
                continue
            yeni_ic = ("<b%s>%s</b><span%s>%s</span>" % (
                _oznitelik(etiket_y, etiket_s), k.group(1),
                _oznitelik(deger_y, deger_s), k.group(2)))
            ac = "<%s%s>" % (b["etiket"], b["oznitelik"])
            degisim.append((b["bas"], b["son"],
                            ac + yeni_ic + "</%s>" % b["etiket"]))
            _kaydet(sayac, etiket_y)
            _kaydet(sayac, deger_y)
            sayac["kunye"] = sayac.get("kunye", 0) + 1
            continue
        if "<" not in b["ic"] and AYRAC in normal(b["ic"]) and \
                D.turkce_mi(html.unescape(duz)):
            parcalar = []
            for seg in normal(b["ic"]).split(AYRAC):
                on = ""
                if seg.startswith("⚠ "):
                    on, seg = "⚠ ", seg[2:]
                sy, ss = sablon(_coz(seg))
                if _turkce(sy, bilinen):
                    parcalar.append("%s<span%s>%s</span>" % (
                        on, _oznitelik(sy, ss), seg))
                    _kaydet(sayac, sy)
                else:
                    parcalar.append(on + seg)
            ac = "<%s%s>" % (b["etiket"], b["oznitelik"])
            degisim.append((b["bas"], b["son"], ac + AYRAC.join(parcalar)
                            + "</%s>" % b["etiket"]))
            sayac["dizi"] = sayac.get("dizi", 0) + 1
            continue
        if DOKUNMA.search(b["ic"]):
            sayac["dokunulmadi"] = sayac.get("dokunulmadi", 0) + 1
            continue
        deger, korunan = _parcalar(b["ic"])
        s, sayilar = sablon(_coz(deger))
        yazi = normal(yaziya(s))
        metin_var = normal(re.sub(r"\[\[\d+\]\]", "", yazi))
        blok_cevrilir = bool(metin_var) and (
            D.turkce_mi(metin_var) or yazi in bilinen)
        # Korunan ögeler (bağlantı, rozet): blok çevrilirken YERİNDE
        # kalıyorlar (`data-dil-koru`). Kendi metinleri Türkçeyse kendi
        # anahtarlarını da alıyorlar.
        ic = b["ic"]
        for bas_k, son_k, oge_ic in sorted(korunan, reverse=True):
            ek = ' data-dil-koru="1"' if blok_cevrilir else ""
            if "<" not in oge_ic:
                ky, ks = sablon(_coz(normal(oge_ic)))
                if ky and _turkce(ky, bilinen):
                    ek += _oznitelik(ky, ks)
                    _kaydet(sayac, ky)
            if ek:
                acilis = ic.index(">", bas_k)
                ic = ic[:acilis] + ek + ic[acilis:]
        if not blok_cevrilir and ic == b["ic"]:
            continue
        ac = "<%s%s%s>" % (b["etiket"], b["oznitelik"],
                           _oznitelik(yazi, sayilar) if blok_cevrilir else "")
        degisim.append((b["bas"], b["son"],
                        ac + ic + "</%s>" % b["etiket"]))
        if blok_cevrilir:
            _kaydet(sayac, yazi)
            sayac["blok"] = sayac.get("blok", 0) + 1
    for bas, son, yeni in sorted(degisim, reverse=True):
        ham = ham[:bas] + yeni + ham[son:]
    return _sekme_adlari(_yetim_baglantilar(ham, bilinen, sayac))


def _yetim_baglantilar(ham: str, bilinen: set, sayac: Dict) -> str:
    """Anahtarlı bir bloğun içinde OLMAYAN Türkçe bağlantıya anahtar koy.

    Örnek: `<div class="kolab"><span>…</span><a class="kolab-tus">Kendi
    molekülünü tara</a></div>`. Bloğun içindeki bağlantı zaten anahtarını
    bloğu işlerken alıyor; burada yalnızca kalanlar.
    """
    atla = D._yok_sayilan_araliklar(ham) + _cevrilmez(ham)

    def koy(m):
        if "data-dil" in m.group(1) or D._icerde_mi(m.start(), atla):
            return m.group(0)
        y, ss = sablon(_coz(normal(m.group(2))))
        if not y or not _turkce(y, bilinen):
            return m.group(0)
        _kaydet(sayac, y)
        return "<a%s%s>%s</a>" % (m.group(1), _oznitelik(y, ss), m.group(2))

    return re.sub(r"<a(\s[^>]*)?>([^<]+)</a\s*>", koy, ham)


def _sekme_adlari(ham: str) -> str:
    """Sekme başlıklarına İngilizce ad (`data-sekme-en`) koy.

    `sekme.js` başlığı `data-sekme`den yazıyor ve o öznitelik sekmenin
    KİMLİĞİ de (açık sekme onunla hatırlanıyor); çevrilemez. İngilizce ad
    ayrı öznitelikte duruyor, `hesapla.html`deki gibi.
    """
    try:
        s = sozluk()
    except Exception:
        return ham

    def koy(m):
        if "data-sekme-en" in m.group(0):
            return m.group(0)
        tr = html.unescape(m.group(1))
        en = s.get(normal(tr))
        if not isinstance(en, str) or not en:
            return m.group(0)
        return m.group(0) + ' data-sekme-en="%s"' % html.escape(en)

    return re.sub(r'data-sekme="([^"]+)"(?:\s+data-sekme-en="[^"]*")?',
                  koy, ham)


def _kaydet(sayac: Dict, yazi: str) -> None:
    """Anahtarlanan Türkçe yazıyı say (`--eksik` buradan okuyor)."""
    m = sayac.setdefault("metinler", {})
    m[normal(yazi)] = m.get(normal(yazi), 0) + 1


def anahtarla_guvenli(ham: str) -> str:
    """Üreticilerin çağırdığı yol: hata olursa sayfayı OLDUĞU GİBİ döndür.

    Çeviri bir eklenti; o bozuldu diye sonuç sayfası yazılmamazlık
    etmesin. Sebep ekrana yazılıyor, sessiz kalmıyor.
    """
    try:
        return anahtarla(ham)
    except Exception as exc:  # pragma: no cover - savunma
        print("  [uyari] dil anahtarlari konamadi (sayfa yalniz Turkce "
              "kalacak): %s" % exc)
        return ham


# ---------------------------------------------------------------------------
# Sözlük
# ---------------------------------------------------------------------------
def _katalog_ciftleri() -> Dict[str, str]:
    """Katalogdaki her Türkçe metnin İngilizcesi (şablon hâlinde)."""
    try:
        import hesapla_hedef_listesi as HL
        import katalog_ingilizce as KEN
    except Exception:
        return {}
    tr = HL.turkce_metinler(HL.uret())
    en = KEN.tumu()
    cikti = {}
    for yol, t in tr.items():
        if yol not in en:
            continue
        ts, tsay = sablon(normal(t))
        es, esay = sablon(normal(en[yol]))
        # Sayılar aynı sırada değilse şablon eşleşmesi güvenli değil.
        if tsay != esay:
            continue
        cikti[normal(ts)] = es
    return cikti


def sozluk() -> Dict[str, str]:
    """{Türkçe yazı: İngilizce yazı}. Elle yazılan, kataloğu ezer."""
    import sayfa_ingilizce as SEN
    s = _katalog_ciftleri()
    for tr, en in getattr(SEN, "DEGERLER", {}).items():
        s[normal(tr)] = en
    for tr, en in SEN.CEVIRI.items():
        s[normal(tr)] = en
    return s


def bilinen_turkce() -> set:
    try:
        return set(sozluk())
    except Exception:
        return set()


def ingilizce_yaz() -> int:
    import isci_dili as ID
    s = sozluk()
    kayit = {}
    for tr, en in sorted(s.items()):
        kayit[anahtar(tr)] = yazidan(en)
    govde = json.dumps(kayit, ensure_ascii=False, indent=0)
    metin = (
        "// URETILEN DOSYA -- ELLE DUZENLEME.\n"
        "// Kaynak: src/sayfa_ingilizce.py ve src/katalog_ingilizce.py.\n"
        "// Yeniden uretmek icin: py -3 -X utf8 src/sayfa_dili.py --yaz\n"
        "// Anahtar, Turkce metnin (sayilari {0},{1}.. yapilmis) ozetidir.\n"
        "window.OnkoDilENSayfa = " + govde + ";\n"
        "// Isci mesajlarinin kaliplari (src/isci_dili.py, isci_ingilizce.py).\n"
        "window.OnkoDilENIsci = " + json.dumps(
            ID.ingilizce_listesi(), ensure_ascii=False, indent=0) + ";\n")
    veri = metin.encode("utf-8").replace(b"\r\n", b"\n")
    EN_YOL.write_bytes(veri)
    # Yayındaki hedef klasörlerindeki kopyalar da (bkz. `sayfaya_uygula`).
    for kopya in EN_YOL.parent.glob("*/dil-en-sayfa.js"):
        kopya.write_bytes(veri)
    return len(kayit)


def eksikler(dosyalar: List[Path]) -> Tuple[List[str], Dict]:
    s = sozluk()
    bilinen = set(s)
    var_olan = {anahtar(t) for t in bilinen}
    gorulen: Dict[str, int] = {}
    sayac: Dict = {}
    for f in dosyalar:
        ham = anahtarla(f.read_text(encoding="utf-8"), bilinen, sayac)
        # Sayfada ZATEN duran anahtarlar da denetleniyor (yayındaki
        # sayfalar anahtarlı geliyor): sözlükte karşılığı olmayan anahtar,
        # çevresindeki metinle birlikte yazılıyor.
        for m in re.finditer(r'data-dil="(s\.[0-9a-f]+)"[^>]*>([^<]{0,80})',
                             ham):
            if m.group(1) not in var_olan:
                gorulen.setdefault("(anahtar %s) %s" % (
                    m.group(1), m.group(2).strip()), 1)
    for t in sayac.pop("metinler", {}):
        gorulen.setdefault(t, 1)
    return sorted(t for t in gorulen if t not in bilinen), sayac


DIL_BETIKLERI = ('<script src="dil-en.js" defer></script>\n'
                 '<script src="dil-en-sayfa.js" defer></script>\n'
                 '<script src="dil.js"></script>\n')
# 27 Aralik 2026: sozlukler ERTELENDI (`defer`). Ertelenmemisken sayfanin
# ilk boyanmasi bu dosyalari BEKLIYORDU; olculen deger ~0,7 saniye bos
# ekran (hesapla.html, 7 engelleyen dosya). Sozlukler yalnizca ceviri
# aninda (`sozluk()`) okunuyor ve ceviri `DOMContentLoaded`te yapiliyor;
# ertelenen betikler ondan ONCE calistigi icin sira bozulmuyor.
# `dil.js` ERTELENMEDI: `<html lang>` cizimden once yazilmali.
# Yayindaki sayfalarda duran ESKI (engelleyen) etiketler de bu yoldan
# duzeltiliyor; bkz. `sayfaya_uygula`.
ERTELE_BETIKLERI = ("dil-en.js", "dil-en-katalog.js", "dil-en-sayfa.js")
# Yayındaki sonuç sayfasının tablo betiğine `src/07_yayinla.py`deki
# değişikliğin AYNISI: metin değerleri seçili dilde, dil değişince
# tablo yeniden çiziliyor. (eski, yeni) çiftleri; eski yoksa atlanıyor.
MOTOR_YAMALARI = (
    ("  if (ondalik === null || typeof deger !== 'number') return String(deger);",
     "  // A72/4: metin degerler (ADMET notu, yan hedef durumu) secili dilde.\n"
     "  if (ondalik === null || typeof deger !== 'number')\n"
     "    return (window.OnkoDil && OnkoDil.deger) ? OnkoDil.deger(String(deger))\n"
     "                                             : String(deger);"),
    ("  sayiEl.textContent = satirlar.length + ' / ' + VERI.n + ' bileşik';",
     "  const yazi = satirlar.length + ' / ' + VERI.n + ' bileşik';\n"
     "  sayiEl.textContent = (window.OnkoDil && OnkoDil.deger) ? "
     "OnkoDil.deger(yazi) : yazi;"),
    ("    satirlar: VERI_3B.satirlar, kunye: VERI_3B.kunye || {}, katalog,\n"
     "  });\n}",
     "    satirlar: VERI_3B.satirlar, kunye: VERI_3B.kunye || {}, katalog,\n"
     "  });\n  // A72/4: dil degisince 3B bolumunun yazilari secili dilde.\n"
     "  document.addEventListener(\"onko-dil\", () => "
     "PB.yazilari_yenile(\"\"));\n}"),
    ("\nciz(suzgecli());\n",
     "\nciz(suzgecli());\n// A72/4: dil degisince tablo hucreleri yeniden "
     "yaziliyor.\ndocument.addEventListener('onko-dil', () => "
     "ciz(suzgecli()));\n"),
)


def sayfaya_uygula(yol: Path) -> Dict:
    """YAYINDAKİ bir sayfaya dil anahtarlarını sonradan koy.

    Yayındaki sonuç sayfaları (`docs/<hedef>/sonuc.html`) bir koşumun
    kaydı; onları baştan üretmek koşumdan bu yana koda giren HER şeyi
    sessizce yayına sokar (ve künyedeki "üreten makine" satırını
    değiştirir). Bu yol yalnızca iki şey ekliyor: dil betikleri ve
    anahtarlar. Metne dokunmuyor. İki kez koşturulması bir şey değiştirmez.
    """
    ham = yol.read_text(encoding="utf-8")
    # 27 Aralık 2026: sözlük etiketlerini ERTELENMİŞ yap. Yayındaki
    # sayfalarda engelleyen (`defer`siz) etiket duruyordu, yani sayfanın
    # ilk boyanması bu dosyaları BEKLİYORDU. Yalnızca ETİKET değişiyor,
    # sayfanın metnine dokunulmuyor. İki kez koşturulması bir şey
    # değiştirmez: ikinci koşumda eşleşecek etiket kalmaz.
    #
    # EN BAŞTA duruyor: aşağıdaki iki adım artık ERTELENMİŞ etiket arıyor,
    # yani önce buradan geçmeleri gerekiyor.
    for ad in ERTELE_BETIKLERI:
        ham = ham.replace(f'<script src="{ad}"></script>',
                          f'<script src="{ad}" defer></script>')
    if 'src="dil.js"' in ham and 'src="dil-en.js"' not in ham:
        ham = ham.replace('<script src="dil-en-sayfa.js" defer></script>\n',
                          '<script src="dil-en.js" defer></script>\n'
                          '<script src="dil-en-sayfa.js" defer></script>\n', 1)
    if 'src="dil.js"' not in ham:
        isaret = '<script src="sahneler.js" defer></script>\n'
        if isaret not in ham:
            isaret = "</head>"
            ham = ham.replace(isaret, DIL_BETIKLERI + isaret, 1)
        else:
            ham = ham.replace(isaret, isaret + DIL_BETIKLERI, 1)
    for eski, yeni in MOTOR_YAMALARI:
        if yeni not in ham and ham.count(eski) == 1:
            ham = ham.replace(eski, yeni)
    sayac: Dict = {}
    ham = anahtarla(ham, None, sayac)
    yol.write_bytes(ham.encode("utf-8").replace(b"\r\n", b"\n"))
    # Sayfa bir alt klasördeyse (`docs/egfr/`) betikleri yanına kopyala:
    # sayfa çift tıklanarak da açılabiliyor ve göreli adres arıyor.
    kok_docs = KOK / "docs"
    if yol.parent.resolve() != kok_docs.resolve():
        # `sekme.js` de: yayındaki kopyası A72'den eski ve İngilizce sekme
        # adını (`data-sekme-en`) tanımıyordu (tarayıcıda görüldü).
        for ad in ("dil.js", "dil-en.js", "dil-en-sayfa.js", "sekme.js"):
            kaynak = kok_docs / ad
            if kaynak.exists():
                (yol.parent / ad).write_bytes(kaynak.read_bytes())
    sayac.pop("metinler", None)
    return sayac


def main(argv: List[str]) -> int:
    if "--sayfaya" in argv:
        for a in argv:
            if not a.startswith("--"):
                print(a, sayfaya_uygula(Path(a)))
        return 0
    if "--yaz" in argv:
        print("yazildi:", EN_YOL, ingilizce_yaz(), "anahtar")
    if "--eksik" in argv:
        dosyalar = [Path(a) for a in argv if not a.startswith("--")]
        eks, sayac = eksikler(dosyalar)
        print("sayim:", sayac)

        print("CEVIRISI YOK:", len(eks))
        for t in eks:
            print(json.dumps(t, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
