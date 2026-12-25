#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DİL ANAHTARLARI — `docs/hesapla.html` içindeki Türkçe metne anahtar koyar
ve çevrilecek metni çıkarır (A72).

NİÇİN BETİK, NİÇİN ELLE DEĞİL: sayfada çevrilecek 150'den fazla öge var.
Elle anahtar yazılsaydı biri unutulur, sayfa değişince de liste bayatlardı.
Bu betiğin iki işi var ve ikisi de tekrar koşturulabilir:

  1. `--yaz`: metin taşıyan her bloğa `data-dil="anahtar"` ekler. Zaten
     anahtarı olan bloğa DOKUNMAZ, yani ikinci koşumda hiçbir şey
     değişmez (değişseydi anahtarlar her koşumda kayar, çeviri düşerdi).
  2. `--cikar`: her anahtarın Türkçesini `docs/dil-kaynak.json`a yazar.
     Çeviri bu listeden yapılıyor.

ANAHTAR ADI: ögenin içinde bulunduğu panelin kimliği + etiket adı + o
panel içindeki sırası. Örnek: `tara.h2-1`. Metinden TÜRETİLMİYOR; metin
düzeltilince anahtar değişir ve çeviri sessizce düşerdi.

PARÇALI METİN: paragrafların çoğu cümle ortasında `<strong>` taşıyor
(ölçüldü: `hesapla.html` içinde 37 paragraf). Böyle bir blok tek anahtar
alıyor ve Türkçesi parça listesi olarak çıkıyor:
`["düz metin", {"b": "kalın"}, " devamı"]`. Çeviri aynı biçimde yazılıyor;
`docs/dil.js` parçaları `createElement` ile yeniden kuruyor. Her parçayı
ayrı anahtar yapsaydık İngilizce kopuk parçalar hâlinde çıkardı; tek
anahtar yapıp düz metin yazsaydık vurgular kaybolurdu.

Kullanım:
    py -3 -X utf8 src/dil_anahtarlari.py --cikar
    py -3 -X utf8 src/dil_anahtarlari.py --yaz
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Union

KOK = Path(__file__).resolve().parent.parent
SAYFA = KOK / "docs" / "hesapla.html"
# `docs/` SITENIN KENDISI: oraya konan her dosya yayinlanir. Bu dosya
# sayfanin okudugu bir dosya DEGIL -- yalnizca cevirinin kaynagi ve
# `tests/test_dil.py` onu denetliyor. Bu yuzden `ceviri/` altinda.
CIKTI = KOK / "ceviri" / "dil-kaynak.json"

# Metin TAŞIYAN bloklar. `div` ve `section` BİLEREK yok: onlar kapsayıcı,
# metinleri çocuklarında. `option` var çünkü açılır listede görünüyor.
BLOKLAR = ("h1", "h2", "h3", "h4", "p", "li", "summary", "button",
           "label", "option", "th", "dt", "dd", "caption", "figcaption")
# Blok İÇİNDE durabilen, kendi anahtarı OLMAYAN etiketler ve parça harfi.
IC_ETIKET = {"strong": "b", "b": "b", "em": "i", "i": "i", "code": "k"}
# Parça harfi olmayan, metni DÜZ sayılan iç etiketler.
DUZ_ETIKET = ("span", "small", "abbr", "a", "sub", "sup", "wbr", "br")
# FORM KUTULARI. Bunlar metin değil, kullanıcının tıkladığı ögeler;
# çeviri sırasında KORUNUYOR, yeniden kurulmuyor. Sebebi ölçüldü:
# sayfada 13 `<label>` bir kutuyu sarıyor (`<input> Bu hedef ...`) ve
# kutu yeniden kurulsaydı iki şey bozulurdu: işaretli/işaretsiz durumu
# ve `hesapla.js`in o ögeye tuttuğu bağ (`id` ile bulduğu öge artık
# sayfadaki öge olmazdı).
KONTROL_ETIKET = ("input", "select", "textarea")
TR_HARF = set("çğıöşüÇĞİÖŞÜ")

# `<script>` ve `<style>` gövdeleri taranmıyor: oradaki metin sayfada
# görünmüyor, JavaScript dizeleri ayrı yoldan çevriliyor.
GOVDESIZ = re.compile(r"<(script|style)\b[\s\S]*?</\1>", re.I)
YORUM = re.compile(r"<!--[\s\S]*?-->")


def turkce_mi(metin: str) -> bool:
    """Çevrilmesi gereken metin mi: Türkçe harf ya da Türkçe kelime."""
    g = re.sub(r"\s+", " ", metin).strip()
    if len(g) < 3:
        return False
    if any(c in TR_HARF for c in g):
        return True
    return bool(re.search(
        r"\b(ve|ile|bir|bu|için|olan|var|yok|ama|daha|sonuç|hedef|"
        r"koşum|aşama|molekül|sayfa|dosya|tablo|liste|adım|kapı)\b",
        g, re.I))


def _yok_sayilan_araliklar(ham: str) -> List[range]:
    """Taranmayacak bölgeler: betik, biçem ve yorumlar."""
    ar = []
    for desen in (GOVDESIZ, YORUM):
        for m in desen.finditer(ham):
            ar.append(range(m.start(), m.end()))
    return ar


def _icerde_mi(konum: int, araliklar: List[range]) -> bool:
    return any(konum in a for a in araliklar)


def bloklari_bul(ham: str) -> List[Dict]:
    """Metin taşıyan EN İÇTEKİ blokları, kaynaktaki yerleriyle bul.

    En içteki: içinde başka bir BLOK etiketi olmayan. İç içe blok
    (örneğin `<li>` içinde `<p>`) ikisine birden anahtar verirdi ve metin
    iki kez çevrilirdi.
    """
    atla = _yok_sayilan_araliklar(ham)
    bulunan = []
    for etiket in BLOKLAR:
        desen = re.compile(
            rf"<{etiket}(\s[^>]*)?>([\s\S]*?)</{etiket}\s*>", re.I)
        for m in desen.finditer(ham):
            if _icerde_mi(m.start(), atla):
                continue
            ic = m.group(2)
            # İçinde başka blok varsa bu blok EN İÇTEKİ değil.
            if re.search(r"<(" + "|".join(BLOKLAR) + r")\b", ic, re.I):
                continue
            bulunan.append({
                "etiket": etiket,
                "bas": m.start(),
                "son": m.end(),
                "oznitelik": m.group(1) or "",
                "ic": ic,
            })
    bulunan.sort(key=lambda b: b["bas"])
    return bulunan


def panel_adi(ham: str, konum: int) -> str:
    """Bloğun içinde bulunduğu panelin kısa adı (anahtarın ön eki)."""
    son = "genel"
    for m in re.finditer(r'id="panel-([a-z0-9-]+)"', ham[:konum]):
        son = m.group(1)
    return son


def parcalara_ayir(ic: str) -> Union[str, List]:
    """Blok içeriğini çeviri biçimine çevir: düz metin ya da parça listesi.

    Düz metin: içinde vurgu etiketi ve form kutusu yoksa.
    Parça listesi: varsa. Form kutusu `{"x": sıra}` olarak duruyor —
    "burada ASLI dursun" demek; `docs/dil.js` o yere sayfadaki ögenin
    KENDİSİNİ koyuyor, kopyasını değil.
    """
    temiz = re.sub(r"<(" + "|".join(DUZ_ETIKET) + r")\b[^>]*>|</("
                   + "|".join(DUZ_ETIKET) + r")\s*>", "", ic, flags=re.I)
    vurgu = re.search(r"<(" + "|".join(IC_ETIKET) + r")\b", temiz, re.I)
    kontrol = re.search(r"<(" + "|".join(KONTROL_ETIKET) + r")\b",
                        temiz, re.I)
    if not vurgu and not kontrol:
        return _duzelt(temiz)
    parcalar: List = []
    desen = re.compile(
        r"<(" + "|".join(IC_ETIKET) + r")\b[^>]*>([\s\S]*?)</\1\s*>"
        r"|<(" + "|".join(KONTROL_ETIKET) + r")\b[^>]*?/?>", re.I)
    yer = 0
    kontrol_sirasi = 0
    for m in desen.finditer(temiz):
        onu = _duzelt(temiz[yer:m.start()])
        if onu:
            parcalar.append(onu)
        if m.group(3):
            # Form kutusu: metni yok, yeri var.
            parcalar.append({"x": kontrol_sirasi})
            kontrol_sirasi += 1
        else:
            harf = IC_ETIKET[m.group(1).lower()]
            parcalar.append({harf: _duzelt(m.group(2))})
        yer = m.end()
    kuyruk = _duzelt(temiz[yer:])
    if kuyruk:
        parcalar.append(kuyruk)
    return parcalar


def _duzelt(s: str) -> str:
    """Boşlukları tek boşluğa indir; HTML varlıklarını OLDUĞU GİBİ bırak.

    Varlıklar (`&#9655;` gibi) çözülmüyor: çeviriye de aynen girsinler,
    yoksa oklar ve özel işaretler kaybolur.
    """
    return re.sub(r"\s+", " ", s)


def anahtarlari_uret(ham: str) -> List[Dict]:
    """Her Türkçe bloğa anahtar ver; var olanı KORU."""
    sayac: Dict[str, int] = {}
    cikti = []
    for b in bloklari_bul(ham):
        if not turkce_mi(re.sub(r"<[^>]+>", " ", b["ic"])):
            continue
        var = re.search(r'data-dil="([^"]+)"', b["oznitelik"])
        panel = panel_adi(ham, b["bas"])
        kok = f"{panel}.{b['etiket']}"
        sayac[kok] = sayac.get(kok, 0) + 1
        b["anahtar"] = var.group(1) if var else f"{kok}-{sayac[kok]}"
        b["vardi"] = bool(var)
        b["deger"] = parcalara_ayir(b["ic"])
        cikti.append(b)
    return cikti


def yaz(ham: str, bloklar: List[Dict]) -> str:
    """`data-dil` özniteliklerini kaynağa ekle (SONDAN BAŞA)."""
    # Sondan başa: baştan eklenseydi her ekleme sonraki konumları kaydırırdı.
    for b in sorted(bloklar, key=lambda x: x["bas"], reverse=True):
        if b["vardi"]:
            continue
        ac = ham[b["bas"]:]
        kapanis = ac.index(">")
        yeni = (f'<{b["etiket"]}{b["oznitelik"]} '
                f'data-dil="{b["anahtar"]}">')
        ham = ham[:b["bas"]] + yeni + ham[b["bas"] + kapanis + 1:]
    return ham


def main(argv: List[str]) -> int:
    ham = SAYFA.read_text(encoding="utf-8")
    bloklar = anahtarlari_uret(ham)
    yeni_sayisi = sum(1 for b in bloklar if not b["vardi"])
    print(f"Turkce blok    : {len(bloklar)}")
    print(f"  anahtari olan: {len(bloklar) - yeni_sayisi}")
    print(f"  yeni anahtar : {yeni_sayisi}")
    parcali = sum(1 for b in bloklar if isinstance(b["deger"], list))
    print(f"  parcali metin: {parcali}")
    if "--yaz" in argv:
        SAYFA.write_bytes(yaz(ham, bloklar).encode("utf-8")
                          .replace(b"\r\n", b"\n"))
        print(f"yazildi: {SAYFA}")
    if "--cikar" in argv:
        CIKTI.parent.mkdir(parents=True, exist_ok=True)
        kaynak = {b["anahtar"]: b["deger"] for b in bloklar}
        CIKTI.write_bytes(
            (json.dumps(kaynak, ensure_ascii=False, indent=1) + "\n")
            .encode("utf-8").replace(b"\r\n", b"\n"))
        print(f"cikarildi: {CIKTI} ({len(kaynak)} anahtar)")
    if "--yaz" not in argv and "--cikar" not in argv:
        print("\n(bir sey yazilmadi; --yaz ya da --cikar ver)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
