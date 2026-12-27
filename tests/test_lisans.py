#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lisans metinleri: doğru mu, ve YAYINLANAN sayfada gerçekten duruyor mu.

Kullanım: python tests/test_lisans.py <kok>

NEDEN BU DOSYA VAR
------------------
A34 (kodun lisansı) ve A35 (dış araç/veri lisansları) metinden ibaret
maddeler; "yazdım" demek kolay, yanlış olduğunu fark etmek zor. Üstelik
A48'de tam olarak şu kaza yaşandı: metin KAYNAKTA düzeltildi ama
YAYINLANAN sayfada eskisi kaldı, çünkü sayfa yeniden üretilmemişti.
Kimse fark etmedi. Bu suit o kazayı yakalamak için var.

NE ÖLÇÜLÜYOR
------------
1. LICENSE gerçekten Apache 2.0 ve DEĞİŞTİRİLMEMİŞ (apache.org'daki
   metnin sha256'sı birebir tutuyor). Lisans metnine tek harf dokunmak
   onu başka bir lisans yapar.
2. NOTICE'te her veri kaynağının lisansı KENDİ BLOĞUNDA yazıyor ve
   CMNPD'nin TİCARİ YASAĞI söyleniyor.
3. README'deki lisans bölümü var ve aynı sha256'yı yazıyor.
4. Sayfaları ÜRETEN kod (07_yayinla.py şablonu + kapak.py) CMNPD'nin
   CC BY-NC-SA 4.0'ını ve ticari yasağını yazıyor.
5. **YAYINLANAN sayfalar üreteçle AYNI metni taşıyor** (sonuç sayfaları
   ve kapak). Asıl denetim bu: kaynak düzelip sayfa eskidiyse patlar.
6. Eski, hiçbir şey söylemeyen cümle ("kendi kullanım koşullarına
   bakınız") hiçbir yerde kalmadı.
7. ornek_kutuphaneler/KAYNAK.json lisansı yazıyor, bu alanlar
   ÜRETEÇTEN geliyor, ve girdiye bağlı alanlar yerinde doğrulanıyor.
8. KAYNAKLAR_VE_LISANSLAR.md'de "hafızadan, doğrulanmadı" kalmadı.

BU SUİTİN KENDİ GEÇMİŞİ (23 Aralık 2026 incelemesi)
---------------------------------------------------
Suit yazıldığı gün 80/80 geçiyordu, ama üç denetimi SAHTEYDİ. Bozuk
hâlleri deneyle ölçüldü, sonra düzeltildi; her düzeltmenin yanında
hangi deneyin onu yakaladığı yazılı:

a) NOTICE denetimi "ad dosyada var VE lisans dosyada var" diye
   bakıyordu. CMNPD ile B3DB'nin lisansları TAKAS edilince, yani
   NOTICE "CMNPD: CC0 1.0 (hiçbir yasak yok)" dediğinde bile suit
   80/0 yeşil yanıyordu. Tam da engellemesi gereken hata buydu.
b) "KAYNAK.json üreteçten geliyor" denetimi DAİRESELDİ: diskteki
   değerleri üretece girdi verip çıktısını yine diskle karşılaştırıyordu.
   Diske elle "999999 molekül, uydurma-dosya.sdf" yazılınca geçiyordu.
c) Asıl A48 denetimi KENDİ KENDİNİ KAPATABİLİYORDU: altbilgi "tam 3
   paragraf" olacak diye bakılıyordu, masum bir 4. paragraf eklenince
   10 denetim birden sessizce yok oluyordu (80 -> 71) ve geriye kalan
   tek hata satırı "4 paragraf" diyordu. Onu okuyan kişi 3'ü 4 yapar,
   suit yeşile döner, koruma kalıcı olarak kapanmış olurdu.

Ders: "80/80 geçti" bir şey ispatlamaz. Bir denetimin işe yaradığı,
ancak YAKALAMASI GEREKEN ŞEY BİLEREK BOZULUP ölçülerek anlaşılır.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

GECEN = KALAN = 0


def ok(ad, kosul, ek=""):
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK]   {ad}")
    else:
        KALAN += 1
        print(f"  [HATA] {ad}  {ek}")


def oku(yol: Path) -> str:
    return yol.read_text(encoding="utf-8")


# apache.org/licenses/LICENSE-2.0.txt dosyasinin ozeti. Bu sayi
# EZBERDEN YAZILMADI: 23 Aralik 2026'da indirilen dosyadan olculdu.
# Satir sonlari LF'ye cevrildikten SONRAKI ozet budur.
APACHE_SHA256 = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"

# Artik kullanilmamasi gereken cumle: okuyucuya hicbir sey soylemiyordu.
ESKI_BULANIK = "kendi kullanım koşullarına bakınız"


# =========================================================================
print("\n== 1) LICENSE: Apache 2.0, degistirilmemis ==")
lic = KOK / "LICENSE"
ok("LICENSE dosyasi var", lic.exists())
if lic.exists():
    ham = lic.read_bytes()
    ok("LICENSE satir sonu LF (depo kurali)", ham.count(b"\r\n") == 0,
       f"{ham.count(b'\r\n')} CRLF")
    ozet = hashlib.sha256(ham).hexdigest()
    ok("LICENSE apache.org metniyle BIREBIR ayni", ozet == APACHE_SHA256,
       f"beklenen {APACHE_SHA256[:16]}..., bulunan {ozet[:16]}...")
    metin = ham.decode("utf-8")
    ok("basligi Apache License / Version 2.0",
       "Apache License" in metin and "Version 2.0, January 2004" in metin)

print("\n== 2) NOTICE: veri lisanslari ve ticari yasak ==")
noti = KOK / "NOTICE"
ok("NOTICE dosyasi var", noti.exists())
if noti.exists():
    n = oku(noti)
    ok("kodun Apache 2.0 oldugunu yaziyor", "Apache License 2.0" in n)
    # Telif SAHIBI yazili olmali. Takma adla telif hukuken gecerlidir,
    # ama ihlalde "bu kullanici adi kim" ayrica ispatlanmak zorunda
    # kalir; Arat 23 Aralik'ta gercek adi secti (A34).
    ok("NOTICE telif sahibini gercek adiyla yaziyor",
       "Copyright 2026 Arat Ersin Çil" in n)
    # Lisansin dosyanin BIR YERINDE gecmesi yetmez: DOGRU KAYNAGIN
    # kendi blogunda gecmeli. 23 Aralik 2026'da olculdu: eski denetim
    # ("ad dosyada var ve lisans dosyada var") CMNPD ile B3DB'nin
    # lisanslari TAKAS edilince de geciyordu. Yani NOTICE "CMNPD:
    # CC0 1.0" (hicbir yasak yok) dese bile suit 80/0 yesil yaniyordu
    # -- tam da bu suitin engellemek icin var oldugu hata.
    bloklar = {}
    for blok in re.split(r"\n(?=\d+\. )", n):
        bas = re.match(r"\d+\. ([^\s(]+)", blok)
        if bas:
            bloklar[bas.group(1)] = blok
    for ad, lisans in [
        ("CMNPD", "CC BY-NC-SA 4.0"),
        ("ChEMBL", "CC BY-SA 3.0"),
        ("B3DB", "CC0 1.0"),
        ("RCSB", "CC0 1.0 Universal"),
    ]:
        blok = bloklar.get(ad, "")
        ok(f"{ad} KENDI blogunda {lisans} yaziyor", lisans in blok,
           "blok bulunamadi" if not blok else "blok var, lisans yanlis")
    ok("CMNPD icin TICARI KULLANIM YASAK yaziyor",
       "TICARI KULLANIM YASAKTIR" in n.upper() or
       "TICARI KULLANIM YASAK" in n.upper())
    ok("kod lisansi ile veri lisansinin AYRI oldugunu soyluyor",
       "VERININ LISANSI DEGILDIR" in n.upper() or
       "verinin lisansi degildir" in n.lower())
    ok("GPL araclarin ayri program olarak cagrildigini yaziyor",
       "ayri program" in n.lower())
    # Atif DOI'leri: 23 Aralik 2026'da Crossref'ten dogrulandi.
    for doi in ["10.1093/nar/gkaa763", "10.1093/nar/gkad1004",
                "10.1038/s41597-021-01069-5", "10.1093/nar/28.1.235"]:
        ok(f"atif DOI'si var: {doi}", doi in n)

print("\n== 3) README lisans bolumu ==")
rd = oku(KOK / "README.md")
ok("README'de lisans bolumu var", "## 8. Lisans ve atıf" in rd)
ok("README kodun Apache 2.0 oldugunu yaziyor", "Apache License 2.0" in rd)
ok("README ayni sha256'yi yaziyor", APACHE_SHA256 in rd)
ok("README CMNPD'nin ticari yasagini yaziyor",
   "CC BY-NC-SA 4.0" in rd and "YASAK" in rd)
ok("README 'kodu satabilirsin, veriyle birlikte satamazsin' diyor",
   "satamazsın" in rd)
ok("README LICENSE ve NOTICE dosyalarina baglaniyor",
   "(LICENSE)" in rd and "(NOTICE)" in rd)
ok("README telif sahibini yaziyor", "Arat Ersin Çil" in rd)
ok("README atif cumlesi yazari aniyor", "Çil, A. E." in rd)

print("\n== 4) URETEC kod lisansi yaziyor mu ==")
yayinla = oku(KOK / "src" / "07_yayinla.py")
kapak = oku(KOK / "src" / "kapak.py")

def lisans_blogu(sablon: str, nereden: str) -> str:
    """Altbilgideki LISANS paragraflarini ureteç şablonundan çek.

    Paragraf SAYISINA gore calismaz. 23 Aralik 2026'da olculdu: eski
    surum "altbilgide tam 3 paragraf olacak" diye bakiyordu ve altbilgiye
    masum bir 4. paragraf eklenince 10 denetim birden SESSIZCE kapaniyordu
    -- asil A48 denetimi ("yayinlanan sayfa ureticin metnini birebir
    tasiyor") dahil. Geriye tek bir hata satiri kaliyordu: "4 paragraf".
    Onu okuyan kisi 3'u 4 yapar, suit yesile doner, koruma kalici olarak
    kapanmis olur. Yani denetim kendi kendini kapatabiliyordu.

    Simdi lisans isareti ("CC BY") tasiyan paragraflarin ilkinden
    sonuncusuna kadarki BITISIK dilim alinir: altbilginin sonuna paragraf
    eklemek denetimi kapatmaz, aralarina eklenen ise dilime dahil olur,
    yani yine birebir karsilastirilir. Cekim basarisizsa "" doner ve
    bunu kullanan denetimler GECMEK yerine PATLAR.
    """
    m = re.search(r"<footer>(.*?)</footer>", sablon, re.S)
    ok(f"{nereden} sablonunda <footer> bulundu", m is not None)
    if not m:
        return ""
    paragraflar = re.findall(r"[ \t]*<p>.*?</p>", m.group(1), re.S)
    isaretli = [i for i, par in enumerate(paragraflar) if "CC BY" in par]
    ok(f"{nereden} altbilgisinde en az 2 lisans paragrafi var",
       len(isaretli) >= 2, f"{len(isaretli)} lisans paragrafi bulundu")
    if len(isaretli) < 2:
        return ""
    return "\n".join(paragraflar[isaretli[0]:isaretli[-1] + 1])


# Sonuc sayfasinin altbilgisi: sablondan CEKILIYOR, elle yazilmiyor.
sablon_lisans = lisans_blogu(yayinla, "07_yayinla.py")
ok("sablon CC BY-NC-SA 4.0'i yaziyor", "CC BY-NC-SA 4.0" in sablon_lisans)
ok("sablon ticari yasagi yaziyor", "ticari kullanım yasaktır" in sablon_lisans)
ok("sablon ChEMBL CC BY-SA 3.0'i yaziyor", "CC BY-SA 3.0" in sablon_lisans)
ok("sablon CMNPD atfini (DOI) yaziyor",
   "10.1093/nar/gkaa763" in sablon_lisans)

# Kapak sayfasinin altbilgisi de ayni yoldan cekilir: boylece kapak da
# BIREBIR karsilastirilabilir (eskiden yalnizca "metin gecıyor mu" diye
# bakiliyordu, sayfanin eskidigi anlasilmazdi).
kapak_lisans = lisans_blogu(kapak, "kapak.py")
ok("kapak.py CC BY-NC-SA 4.0'i yaziyor", "CC BY-NC-SA 4.0" in kapak_lisans)
ok("kapak.py ticari yasagi yaziyor", "ticari kullanım yasaktır" in kapak_lisans)
ok("kapak.py ChEMBL CC BY-SA 3.0'i yaziyor", "CC BY-SA 3.0" in kapak_lisans)

print("\n== 5) YAYINLANAN sayfa ureticle AYNI mi (A48 kazasi) ==")
docs = KOK / "docs"
sonuclar = sorted(docs.glob("*/sonuc.html"))
ok("yayinlanmis sonuc sayfasi bulundu", len(sonuclar) > 0, f"{len(sonuclar)} sayfa")
def dil_izsiz(metin):
    """A72/4: yayındaki sayfaya çeviri anahtarı (`data-dil="s.…"`,
    `data-dil-s`, `data-dil-koru`) ekleniyor; metin AYNI kalıyor. Birebir
    karşılaştırma bu öznitelikler çıkarılarak yapılıyor."""
    return re.sub(r' data-dil(?:-s|-koru)?="[^"]*"', "", metin)


for yol in sonuclar:
    s = dil_izsiz(oku(yol))
    ad = yol.parent.name
    # ASIL DENETIM: uretecin metni sayfada BIREBIR duruyor mu. Sablon
    # cekilemediyse bu denetim ATLANMAZ, basarisiz olur.
    ok(f"{ad}/sonuc.html uretecin lisans metnini birebir tasiyor",
       bool(sablon_lisans) and sablon_lisans in s,
       "sablon cekilemedi" if not sablon_lisans else "sayfa eskimis")
    ok(f"{ad}/sonuc.html CC BY-NC-SA 4.0 yaziyor", "CC BY-NC-SA 4.0" in s)
    ok(f"{ad}/sonuc.html ticari yasagi yaziyor",
       "ticari kullanım yasaktır" in s)

kapak_html = docs / "sonuclar.html"   # A84: onceden index.html
ok("kapak sayfasi yayinlanmis", kapak_html.exists())
if kapak_html.exists():
    k = dil_izsiz(oku(kapak_html))
    ok("kapak sayfasi CC BY-NC-SA 4.0 yaziyor", "CC BY-NC-SA 4.0" in k)
    ok("kapak sayfasi ticari yasagi yaziyor", "ticari kullanım yasaktır" in k)
    ok("kapak sayfasi CMNPD atfini (DOI) yaziyor",
       "10.1093/nar/gkaa763" in k)
    ok("kapak sayfasi kapak.py'nin lisans metnini birebir tasiyor",
       bool(kapak_lisans) and kapak_lisans in k,
       "sablon cekilemedi" if not kapak_lisans else "sayfa eskimis")

print("\n== 6) eski bulanik cumle hicbir yerde kalmadi ==")
# KAYNAKLAR_VE_LISANSLAR.md bu listede YOK ve olmamali: o belge eski
# cumleyi TIRNAK ICINDE, "eskiden boyle diyordu" diye kayit olarak
# aliyor. Orada gecmesi kusur degil, kaydin ta kendisi. Denetim
# KULLANIMDAKI metinlere bakar: ureteclere ve yayinlanan sayfalara.
bakilan = [KOK / "src" / "07_yayinla.py", KOK / "src" / "kapak.py",
           KOK / "src" / "ornek_kutuphane.py"] + sonuclar
if kapak_html.exists():
    bakilan.append(kapak_html)
kalintili = [str(y.relative_to(KOK)) for y in bakilan if ESKI_BULANIK in oku(y)]
ok(f"'{ESKI_BULANIK}' cumlesi kullanimdaki hicbir metinde yok",
   not kalintili, str(kalintili))

print("\n== 7) KAYNAK.json lisansi URETECTEN geliyor ==")
sys.path.insert(0, str(KOK / "src"))
import ornek_kutuphane as OK  # noqa: E402

uretec_kaynak = oku(KOK / "src" / "ornek_kutuphane.py")
ok("uretec 'lisans' alanini yaziyor", '"lisans"' in uretec_kaynak)
ok("uretec CC BY-NC-SA 4.0'i yaziyor", "CC BY-NC-SA 4.0" in uretec_kaynak)
ok("uretec ticari yasagi yaziyor", "YASAK" in uretec_kaynak)

# Yol, modulun KENDI sabitlerinden kurulur. Eskiden burada
# `hasattr(OK, "KLASOR")` diye bir dal vardi; modulde KLASOR diye bir sabit
# YOK (adi KLASOR_ADI), yani o dal hic calismiyordu. Birisi sabiti
# KLASOR'a cevirseydi `Path("ornek_kutuphaneler")` GOREL bir yol olacak,
# depo kokune degil o anki calisma klasorune gore cozulecek, yani test
# BASKA bir dosyayi denetleyebilecekti.
kunye_yolu = KOK / OK.KLASOR_ADI / OK.KUNYE_ADI
ok("KAYNAK.json var", kunye_yolu.exists())
if kunye_yolu.exists():
    kj = json.loads(oku(kunye_yolu))
    ok("KAYNAK.json lisansi yaziyor",
       "CC BY-NC-SA 4.0" in kj.get("lisans", ""))
    ok("KAYNAK.json lisansin kaynagini (adres) yaziyor",
       "docs.cmnpd.org" in kj.get("lisans_kaynagi", ""))
    ok("KAYNAK.json ticari yasagi yaziyor",
       "YASAK" in kj.get("ticari_kullanim", "").upper())
    ok("KAYNAK.json ayni lisans (ShareAlike) kosulunu yaziyor",
       "CC BY-NC-SA 4.0" in kj.get("ayni_lisans", ""))
    ok("KAYNAK.json atfi hala duruyor",
       "10.1093/nar/gkaa763" in kj.get("atif", ""))
    # Disktekinin URETECTEN geldigini dogrula. Eski surum bunu DAIRESEL
    # yapiyordu: diskteki degerleri (kaynak_dosya, molekul sayisi, dosya
    # listesi) URETECE GIRDI olarak verip ciktisini yine diskle
    # karsilastiriyordu, yani girdiden turetilen her alan tanimi geregi
    # tutuyordu. 23 Aralik 2026'da olculdu: diske elle "999999 molekul,
    # uydurma-dosya.sdf" yazilinca denetim yine geciyordu -- oysa
    # yanindaki aciklama "elle duzeltilmis bir KAYNAK.json burada
    # yakalanir" diyordu. Simdi uretec BILEREK BASKA girdilerle cagriliyor.
    import tempfile
    SAHTE_AD, SAHTE_SAYI, SAHTE_LISTE = "SAHTE-girdi.sdf", 1, {7: "sahte.csv"}
    with tempfile.TemporaryDirectory() as gec:
        taze_yol = OK.kunye_yaz(Path(gec), Path(SAHTE_AD), SAHTE_SAYI,
                                dict(SAHTE_LISTE))
        taze = json.loads(taze_yol.read_text(encoding="utf-8"))
    GIRDIYE_BAGLI = {"kaynak_dosya", "kaynak_molekul_sayisi", "dosyalar"}
    ok("uretecin girdiye bagli alanlari gercekten girdiden geliyor",
       taze["kaynak_dosya"] == SAHTE_AD
       and taze["kaynak_molekul_sayisi"] == SAHTE_SAYI,
       f"{taze['kaynak_dosya']} / {taze['kaynak_molekul_sayisi']}")
    farkli = [a for a in taze
              if a not in GIRDIYE_BAGLI and taze[a] != kj.get(a)]
    ok("diskteki KAYNAK.json'un lisans alanlari URETECTEN geliyor",
       not farkli, f"farkli alanlar: {farkli}")
    fazla = [a for a in kj if a not in taze]
    ok("diskteki KAYNAK.json'da uretecin yazmadigi alan yok",
       not fazla, f"elle eklenmis gorunuyor: {fazla}")
    # Girdiye bagli alanlar yukaridaki yolla dogrulanamaz (daireselligi
    # kiramaz), onlari YERINDE denetle. Kaynak SDF depoya girmiyor, bu
    # yuzden molekul sayisi 23 Aralik 2026'da olculup buraya yazildi.
    ok("KAYNAK.json kaynak dosyayi dogru yaziyor",
       kj["kaynak_dosya"] == "CMNPD-birlesik-4269.sdf", kj["kaynak_dosya"])
    ok("KAYNAK.json kaynak molekul sayisi dogru",
       kj["kaynak_molekul_sayisi"] == 4269, str(kj["kaynak_molekul_sayisi"]))
    diskte = sorted(y.name for y in kunye_yolu.parent.glob("deneme_*.csv"))
    ok("KAYNAK.json'daki dosya listesi klasordekiyle ayni",
       sorted(kj["dosyalar"].values()) == diskte,
       f"json={sorted(kj['dosyalar'].values())} klasor={diskte}")

print("\n== 8) KAYNAKLAR_VE_LISANSLAR.md dogrulanmis mi ==")
kl = oku(KOK / "KAYNAKLAR_VE_LISANSLAR.md")
ok("'hafızadan, doğrulanmadı' satiri kalmadi",
   "hafızadan, **doğrulanmadı**" not in kl)
ok("CMNPD satiri artik 'BULUNAMADI' demiyor",
   "**BULUNAMADI**" not in kl)
ok("CMNPD CC BY-NC-SA 4.0 olarak yazili", "CC BY-NC-SA 4.0" in kl)
ok("CMNPD lisansinin adresi yazili", "docs.cmnpd.org/terms-and-conditions" in kl)
ok("PDB artik CC0 1.0 olarak yazili", "CC0 1.0 Universal" in kl)
for arac, lisans in [("RDKit", "BSD-3-Clause"), ("Chemprop", "MIT"),
                     ("Gradio", "Apache 2.0"), ("Open Babel", "GPL-2.0"),
                     ("PLIP", "GPL-2.0"), ("Meeko", "LGPL-2.1")]:
    ok(f"{arac} lisansi {lisans} olarak yazili", lisans in kl and arac in kl)
ok("kodun lisansi secildi diye yaziyor",
   "Apache License 2.0" in kl and "henüz seçilmedi" not in kl)
ok("acik kalan SA catismasi yazili", "ShareAlike" in kl or "aynı lisans" in kl)
# Belgenin isi KAYIT tutmak: eski bulanik cumlenin BURADA alinti olarak
# durmasi BEKLENIR. Silinirse "eskiden ne yaziyordu" bilgisi kaybolur.
ok("belge eski bulanik cumleyi kayit olarak sakliyor", ESKI_BULANIK in kl)

print("\n" + "=" * 60)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("=" * 60)
sys.exit(1 if KALAN else 0)
