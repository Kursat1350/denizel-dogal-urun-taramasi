"""Kapak sayfasi denetimleri (src/kapak.py).

NEDEN BU SUIT VAR: kapak.py 17 Aralik'ta yayina ciktiginda hic testi yoktu
ve iki sey birden yanlis gorunuyordu (DUZELTILECEKLER A1 + A18 fark 1):
(1) AChE ve MAO-B otekilerle ayni tabloda listelendigi icin site "Alzheimer
ilaci da ariyoruz" diye okunuyordu, (2) sayfa "tamamlanmis kosumlar"
diyerek bunlari bitmis bir calismanin sonucu gibi sunuyordu. Ikisi de
tek bir HTML metni; testsiz kalirsa bir sonraki duzenlemede sessizce
geri gelir.

argv[1] = proje koku
"""
import os
import sys
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()
os.environ["GBM_ROOT"] = str(KOK)
sys.path.insert(0, str(KOK / "src"))

gecti = basarisiz = 0


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    if kosul:
        gecti += 1
        print(f"  [OK]   {ad}")
    else:
        basarisiz += 1
        print(f"  [HATA] {ad}  {ek}")


import config  # noqa: E402
import kapak  # noqa: E402


def sahte(anahtar, ad=None, hastalik="X hastaligi",
          rol="GBMde su ise yariyor", kaynak="Biri ve ark. 2020, doi:10/x",
          gerekceli=True):
    return {"anahtar": anahtar, "ad": ad or anahtar.upper(),
            "hastalik": hastalik, "aday": 12, "referans": "ref",
            "ref_vina": -9.5, "esik_gecen": 3, "ref_aday": 12,
            "gbm_rolu_metni": rol, "gbm_kaynak": kaynak,
            "gbm_gerekceli": gerekceli}


# ------------------------------------------------- ayirma
print("\n== hedefleri_ayir: ana hedef / yan hedef ==")
hepsi = [sahte("egfr"), sahte("ache"), sahte("met"), sahte("maob")]
ana, yan = kapak.hedefleri_ayir(hepsi)
ko("yan hedefler config.YAN_HEDEFLER'den geliyor",
   [b["anahtar"] for b in yan] == ["ache", "maob"],
   str([b["anahtar"] for b in yan]))
ko("ana hedefler geri kalanlar",
   [b["anahtar"] for b in ana] == ["egfr", "met"],
   str([b["anahtar"] for b in ana]))
# HICBIRI SESSIZCE KAYBOLMASIN (proje kurali): ayirma bir eleme degil.
ko("hicbir kosum kaybolmuyor", len(ana) + len(yan) == len(hepsi))
ko("hicbir kosum iki kere sayilmiyor",
   len({b["anahtar"] for b in ana} & {b["anahtar"] for b in yan}) == 0)
ko("yan hedef listesi gercekten ache+maob",
   tuple(config.YAN_HEDEFLER) == ("ache", "maob"),
   str(config.YAN_HEDEFLER))
# Katalogda olmayan bir anahtar (kullanicinin kendi CHEMBL/PDB hedefi)
# ANA hedef sayilmali: bilmedigimiz bir hedefi "guvenlik taramasi" diye
# etiketlemek, kullanicinin asil isini kontrol kutusuna dusururdu.
a2, y2 = kapak.hedefleri_ayir([sahte("chembl203_1m17")])
ko("katalog disi hedef ANA sayiliyor", len(a2) == 1 and not y2)
a3, y3 = kapak.hedefleri_ayir(hepsi, yanlar=[])
ko("yanlar=[] verilince hepsi ana", len(a3) == 4 and not y3)
a4, y4 = kapak.hedefleri_ayir(hepsi, yanlar=["egfr"])
ko("yan liste disaridan degistirilebiliyor",
   [b["anahtar"] for b in y4] == ["egfr"])

# ------------------------------------------------- HTML
print("\n== kapak_html: iki baslik, dogru cerceve ==")
h = kapak.kapak_html(hepsi)
ko("'Ana hedefler' basligi var", "Ana hedefler" in h)
ko("'Güvenlik taraması' basligi var", "Güvenlik taraması" in h)
ko("iki tablo uretiliyor", h.count("<table>") == 2, str(h.count("<table>")))
ko("yan hedef bolumunde 'ilaç aranmadı' yaziyor", "ilaç aranmadı" in h)
for b in hepsi:
    ko(f"{b['anahtar']} sayfasina link var", f'href="{b["anahtar"]}/"' in h)
# Yan hedef basligi, ANA hedef tablosundan SONRA gelmeli: once ne arandigi,
# sonra kontrol. Ters sirada sayfa yine kontrolleri one cikarirdi.
ko("yan hedef bolumu ana hedeflerden sonra",
   h.index("Ana hedefler") < h.index("Güvenlik taraması"))

print("\n== kapak_html: 'ornek kosum' cercevesi (A18 fark 1) ==")
ko("'örnek koşum' cercevesi var", "örnek koşum" in h)
ko("bir kesif iddiasi olmadigi yaziyor", "iddia" in h)
# ESKI METIN: "Denizel dogal urun sanal tarama boru hatti -- tamamlanmis
# kosumlar". Bu, kosumlari bitmis bir CALISMANIN sonucu gibi sunuyordu.
ko("eski 'tamamlanmış koşumlar' metni gitti",
   "tamamlanmış koşumlar" not in h and "Tamamlanmış koşumların" not in h)
ko("sayfa kendini 'araç' diye tanitiyor", "arac" in h or "araç" in h)
ko("skor uyarisi hala duruyor",
   "deneysel" in h and "serbest enerji" in h)

print("\n== kapak_html: bos ve tek tarafli durumlar ==")
yalniz_ana = kapak.kapak_html([sahte("egfr")])
ko("yan hedef yokken BOS 'Güvenlik taraması' tablosu yok",
   "Güvenlik taraması" not in yalniz_ana)
ko("yan hedef yokken tek tablo", yalniz_ana.count("<table>") == 1)
yalniz_yan = kapak.kapak_html([sahte("ache")])
ko("ana hedef yokken BOS 'Ana hedefler' tablosu yok",
   "Ana hedefler" not in yalniz_yan)
ko("ana hedef yokken yan tablo yine de var",
   "Güvenlik taraması" in yalniz_yan)
bos = kapak.kapak_html([])
ko("hic kosum yokken sayfa yine de gecerli HTML",
   bos.startswith("<!DOCTYPE html>") and "</html>" in bos)
ko("hic kosum yokken hic tablo yok", bos.count("<table>") == 0)
ko("hic kosum yokken bunu soyluyor", "Henüz yayınlanmış koşum yok" in bos)

print("\n== kapak_html: kacis (HTML enjeksiyonu) ==")
kotu = sahte("egfr", ad='<script>"x"&y')
kotu["gbm_rolu_metni"] = "<b>bold</b>"
kotu["gbm_kaynak"] = "<i>kaynak</i>"
hk = kapak.kapak_html([kotu])
ko("hedef adindaki etiket kaciriliyor", "<script>" not in hk)
ko("rol alanindaki etiket kaciriliyor", "<b>bold</b>" not in hk)
ko("kaynak alanindaki etiket kaciriliyor", "<i>kaynak</i>" not in hk)
ko("kacirilmis hali sayfada duruyor", "&lt;script&gt;" in hk)
ha = kapak.kapak_html([sahte("egfr")], alan_adi='x"><b>')
ko("alan adi kaciriliyor", '"><b>' not in ha and "&gt;" in ha)

print("\n== kosum_bilgisi: olmayan sayfaya link verilmiyor ==")
gecici = KOK / "tests" / "_gecici_kapak"
(gecici / "egfr" / "site").mkdir(parents=True, exist_ok=True)
(gecici / "egfr" / "site" / "index.html").write_text("x", encoding="utf-8")
(gecici / "maob").mkdir(parents=True, exist_ok=True)
ko("sitesi olan hedef bilgi donduruyor",
   kapak.kosum_bilgisi("egfr", gecici) is not None)
ko("sitesi OLMAYAN hedef None donduruyor",
   kapak.kosum_bilgisi("maob", gecici) is None)
ko("hic klasoru olmayan hedef None donduruyor",
   kapak.kosum_bilgisi("braf", gecici) is None)

# ------------------------------------------------- A25: iki yerlesim
# NEDEN: kapak once YALNIZCA kosum kokune bakiyordu. Kosum kokleri
# silinince ya da baska bir bilgisayara gecilince kapak yeniden
# uretilemiyordu (18 Aralik 2026'da tam olarak bu oldu). Artik
# yayinlanmis klasoru de okuyor. Bu testler o ikinci yolun kapanmasini
# engelliyor: kapanirsa hicbir sey cokmez, kapak sessizce "hedef YOK"
# der ve sebebi aranir.
print("\n== yerlesim_bul: kosum koku ve yayinlanmis klasor ==")
import json  # noqa: E402

(gecici / "yayin" / "vegfr2").mkdir(parents=True, exist_ok=True)
yv = gecici / "yayin" / "vegfr2"
(yv / "index.html").write_text("x", encoding="utf-8")
(yv / "veri.json").write_text(json.dumps({
    "n": 20,
    "kunye": {"referans": {"kontrol_adi": "Axitinib_control",
                           "ref_vina": -9.737, "n_ustunde": 0,
                           "n_aday": 19}}}), encoding="utf-8")

y = kapak.yerlesim_bul("vegfr2", gecici / "yayin")
ko("yayinlanmis klasor bulunuyor", y is not None)
ko("yayinlanmis klasorun bicimi 'yayin'", y and y["bicim"] == "yayin")
ko("yayinda ozet dosyasi veri.json",
   y and y["ozet"].name == "veri.json", str(y and y["ozet"]))

yk = kapak.yerlesim_bul("egfr", gecici)
ko("kosum koku bulunuyor", yk is not None)
ko("kosum kokunun bicimi 'kosum'", yk and yk["bicim"] == "kosum")
ko("kosumda ozet dosyasi 06 ozeti",
   yk and yk["ozet"].name == "06_consensus_ranking_summary.json")
ko("hicbiri yoksa None", kapak.yerlesim_bul("braf", gecici) is None)

# Ikisi birden varsa kosum koku kazanmali: daha ayrintili kaynak odur.
(gecici / "egfr" / "index.html").write_text("x", encoding="utf-8")
ki = kapak.yerlesim_bul("egfr", gecici)
ko("ikisi birden varsa kosum koku seciliyor",
   ki and ki["bicim"] == "kosum", str(ki and ki["bicim"]))

print("\n== kosum_bilgisi: yayinlanmis veri.json'dan okuma ==")
b = kapak.kosum_bilgisi("vegfr2", gecici / "yayin")
ko("yayindan bilgi okunuyor", b is not None)
ko("aday sayisi veri.json'daki n", b and b["aday"] == 20, str(b and b["aday"]))
ko("referans ilac adi okunuyor",
   b and b["referans"] == "Axitinib_control", str(b and b["referans"]))
ko("referans Vina skoru okunuyor", b and b["ref_vina"] == -9.737)
ko("esigi gecen sayisi okunuyor", b and b["esik_gecen"] == 0)
ko("referans aday sayisi okunuyor", b and b["ref_aday"] == 19)
ko("sayinin nereden okundugu yaziyor", b and b["kaynak"] == "yayin")
ko("yayindan okunan satir HTML'de cikiyor",
   "Axitinib_control" in kapak.kapak_html([b]))

# Bozuk/eksik ozet SAYI UYDURMAMALI.
(gecici / "yayin" / "met").mkdir(parents=True, exist_ok=True)
(gecici / "yayin" / "met" / "index.html").write_text("x", encoding="utf-8")
bm = kapak.kosum_bilgisi("met", gecici / "yayin")
ko("veri.json yoksa yine de sayfa listeleniyor", bm is not None)
ko("veri.json yoksa aday sayisi uydurulmuyor",
   bm and bm["aday"] is None, str(bm and bm["aday"]))
(gecici / "yayin" / "met" / "veri.json").write_text(
    "{bozuk", encoding="utf-8")
bb = kapak.kosum_bilgisi("met", gecici / "yayin")
ko("bozuk veri.json cokertmiyor", bb is not None)
ko("bozuk veri.json'dan sayi uydurulmuyor", bb and bb["aday"] is None)

print("\n== A25: gercek docs/ klasorunden yeniden uretim ==")
docs = KOK / "docs"
if (docs / "egfr" / "veri.json").exists():
    import hedefler as HH  # noqa: E402
    gercek = [x for x in (kapak.kosum_bilgisi(a, docs) for a in HH.KATALOG)
              if x]
    ko("yayindan en az bes hedef okunuyor", len(gercek) >= 5, str(len(gercek)))
    ko("hepsinin kaynagi yayin",
       all(x["kaynak"] == "yayin" for x in gercek))
    ko("hicbirinin aday sayisi bos degil",
       all(x["aday"] is not None for x in gercek),
       str([(x["anahtar"], x["aday"]) for x in gercek]))
    ko("hepsinin referans ilaci var",
       all(x["referans"] for x in gercek),
       str([(x["anahtar"], x["referans"]) for x in gercek]))
    eg = [x for x in gercek if x["anahtar"] == "egfr"]
    # YAYINLANMIS SAYI: EGFR 21 aday, esigi gecen 5/20. Bu satir yayindaki
    # kapakta birebir boyle duruyor; degisirse yeniden uretim yayindan
    # SAPMIS demektir.
    #
    # 23 Aralik 2026'da GUNCELLENDI (eski deger: 8 aday, 2/7). Sebep bir
    # sapma DEGIL: EGFR'nin ASAMA 4'u yeniden kostu ve ML'in aday sectigi
    # ama hic yerlestirilmemis 16 molekul ilk kez yerlestirildi. Yani
    # yayindaki sayi gercekten degisti, test de onu takip etti.
    #
    # BU SAYI NEDEN ELLE YAZILI: amaci tam olarak ELLE guncellenmek.
    # veri.json'dan okusaydik test kendi kendini dogrulardi (kosum_bilgisi
    # zaten oradan okuyor) ve hicbir sey olcmezdi. Donmus sayi, yayindaki
    # rakamlarin BILMEDEN degismesini yakalar; bilerek degistiginde de
    # insanin buraya gelip gerekceyi yazmasini zorunlu kilar.
    ko("EGFR satiri yayindakiyle ayni",
       eg and eg[0]["aday"] == 21 and eg[0]["esik_gecen"] == 5
       and eg[0]["ref_aday"] == 20, str(eg))
else:
    print("  [ATLANDI] docs/egfr/veri.json yok -- yayinlanmis kopya "
          "bu agacta bulunmadigi icin gercek veri denetimi kosmadi")


# ------------------------------------------------- A26: rol sutunu
# NEDEN: kapakta "Hastalık" sutunu vardi ve AChE icin "Alzheimer
# hastaligi", BRAF icin "melanom", CA II icin "glokom" yaziyordu. Bilgi
# dogruydu ama SORULAN SORU degildi; site baska hastaliklara bakiyormus
# gibi okunuyordu. Sutun geri gelirse hicbir sey cokmez -- bu yuzden
# testle tutuluyor.
print("\n== A26: 'Hastalık' sutunu gitti, rol sutunu geldi ==")
h26 = kapak.kapak_html([sahte("egfr"), sahte("ache")])
ko("eski 'Hastalık' sutunu YOK", "<th>Hastalık</th>" not in h26)
ko("ana tabloda 'Glioblastomadaki rolü' sutunu var",
   "<th>Glioblastomadaki rolü</th>" in h26)
ko("yan hedef tablosunda 'Nörolojik yan etki kontrolü' sutunu var",
   "<th>Nörolojik yan etki kontrolü</th>" in h26)
ko("iki tablonun sutun basligi FARKLI (karismamis)",
   h26.count("<th>Glioblastomadaki rolü</th>") == 1
   and h26.count("<th>Nörolojik yan etki kontrolü</th>") == 1)
ko("rol metni sayfada basiliyor", "GBMde su ise yariyor" in h26)
ko("kaynak sayfada basiliyor", "Biri ve ark. 2020" in h26)
ko("hastalik metni artik tabloda DEGIL", "X hastaligi" not in h26)

print("\n== A26: gerekcesi olmayan hedef acikca isaretleniyor ==")
hg = kapak.kapak_html([
    sahte("egfr"),
    sahte("cdk2", rol="Kaynaklı beyin tümörü gerekçesi bulunamadı — "
                       "yöntem örneği olarak duruyor.",
          kaynak="", gerekceli=False)])
ko("gerekcesizlik metni sayfada duruyor", "yöntem örneği" in hg)
ko("gerekcesiz hedef vurgulaniyor (<em>)", "<em>Kaynaklı" in hg)
ko("baslikta hangi hedefin gerekcesiz oldugu yaziliyor",
   "CDK2 için kaynaklı bir glioblastoma gerekçesi bulunamadı" in hg)
ko("katalogdan cikarilmadigi soyleniyor", "çıkarılmadılar" in hg)
# Gerekcesi olan hedef varken o cumle CIKMAMALI: her kosumda cikarsa
# okuyan onu arka plan gurultusu sayar ve gercekten gerekceli olmayan
# bir hedef geldiginde fark etmez.
hs = kapak.kapak_html([sahte("egfr"), sahte("met")])
ko("hepsi gerekceliyse uyari cumlesi CIKMIYOR",
   "gerekçesi bulunamadı" not in hs)

print("\n== A26: kosum_bilgisi katalogdan rolu tasiyor ==")
bk = kapak.kosum_bilgisi("vegfr2", gecici / "yayin")
ko("rol metni dolduruluyor", bool((bk or {}).get("gbm_rolu_metni")))
ko("vegfr2 gerekceli", bk and bk["gbm_gerekceli"] is True)
ko("vegfr2 kaynagi tasiniyor", bk and "doi" in bk["gbm_kaynak"].lower(),
   str(bk and bk.get("gbm_kaynak"))[:60])
# Yan hedefte metin FARKLI olmali: "gerekce bulunamadi" demek yanlis.
(gecici / "yayin" / "ache").mkdir(parents=True, exist_ok=True)
(gecici / "yayin" / "ache" / "index.html").write_text("x", encoding="utf-8")
ba = kapak.kosum_bilgisi("ache", gecici / "yayin")
ko("yan hedefte 'bulunamadı' DEMIYOR",
   ba and "bulunamadı" not in ba["gbm_rolu_metni"],
   str(ba and ba["gbm_rolu_metni"])[:60])
ko("yan hedefte yan etki yaziyor",
   ba and "yan etki" in ba["gbm_rolu_metni"].lower())
# Katalogda OLMAYAN hedef: rol uydurulmaz.
(gecici / "yayin" / "bilinmeyen").mkdir(parents=True, exist_ok=True)
(gecici / "yayin" / "bilinmeyen" / "index.html").write_text(
    "x", encoding="utf-8")
bb2 = kapak.kosum_bilgisi("bilinmeyen", gecici / "yayin")
ko("katalogda olmayan hedefte rol uydurulmuyor",
   bb2 and "kayıtlı değil" in bb2["gbm_rolu_metni"],
   str(bb2 and bb2.get("gbm_rolu_metni"))[:60])


# ------------------------------------------------- A18 fark 6 / A3
# NEDEN: bes hedef ayni tabloda yan yana duruyordu ve okuyan hepsinin
# ayni elemeden gectigini varsayiyordu. Oysa CNS isaretli olmayan
# hedefte (VEGFR2) beyne gecis HIC OLCULMEDI. Sayilar o yuzden
# dogrudan kiyaslanamaz; kapak bunu artik soyluyor.
print("\n== A18 fark 6: hangi kapidan gecildigi kapakta yaziyor ==")
bbb = sahte("egfr"); bbb["cns"] = True
ilac = sahte("vegfr2"); ilac["cns"] = False
h6 = kapak.kapak_html([bbb, ilac])
ko("kapi sutunu var", "<th>Ön eleme kapısı</th>" in h6)
ko("BBB kapisi yaziyor", "BBB (kan-beyin bariyeri)" in h6)
ko("ilac-benzerligi kapisi yaziyor", "ilaç-benzerliği</td>" in h6)
ko("kapilar farkliysa UYARI cikiyor",
   "Hedefler aynı kapıdan geçmedi" in h6)
ko("uyarida hangi hedefin olculmedigi yaziyor", "VEGFR2" in h6)
ko("uyari 'hiç ölçülmedi' diyor", "ölçülmedi" in h6)
ko("uyari kiyaslamayin diyor", "kıyaslamayın" in h6)
# A3 KAPANDI: uyari artik "acik is A3" demiyor -- kapinin NEDEN oyle
# secildigini yaziyor. Eski hali okuyana "duzeltilmeyi bekleyen bir hata"
# gibi gorunuyordu; oysa VEGFR2'de kapi bilerek boyle (hedef damarin KAN
# tarafinda). Metin katalogtan geliyor, kapakta ikinci kopyasi yok.
ko("uyari kapinin GEREKCESINI yaziyor",
   "Bu kapı neden böyle seçildi" in h6)
ko("gerekce VEGFR2'nin kendi cumlesi (katalogtan)",
   "ENDOTEL" in h6)
ko("gerekce kapak kaynagina KOPYALANMADI",
   "ENDOTEL" not in (KOK / "src" / "kapak.py").read_text(encoding="utf-8"))
ko("gerekce bilinmeyen hedefte UYDURULMUYOR",
   kapak._kapi_gerekceleri([{"ad": "X", "anahtar": "yok", "cns": False}])
   == "")
# Hepsi AYNI kapidaysa uyari CIKMAMALI: her kosumda cikarsa okuyan
# onu arka plan gurultusu sayar.
b2 = sahte("met"); b2["cns"] = True
ha6 = kapak.kapak_html([bbb, b2])
ko("hepsi ayni kapidaysa uyari CIKMIYOR",
   "aynı kapıdan geçmedi" not in ha6)
# Katalogda olmayan hedefte kapi UYDURULMAZ.
bil = sahte("yok"); bil["cns"] = None
hb6 = kapak.kapak_html([bil])
ko("kapisi bilinmeyen hedefte kapi uydurulmuyor",
   "BBB" not in hb6 and "ilaç-benzerliği</td>" not in hb6)

print("\n== A18 fark 6: kosum_bilgisi kapiyi katalogdan tasiyor ==")
bv = kapak.kosum_bilgisi("vegfr2", gecici / "yayin")
ko("vegfr2 CNS DEGIL (A3'un bulgusu)", bv and bv["cns"] is False,
   str(bv and bv.get("cns")))
ba6 = kapak.kosum_bilgisi("ache", gecici / "yayin")
ko("ache CNS", ba6 and ba6["cns"] is True)

print("\n== A25: alan adi CNAME'den okunuyor ==")
# Yeniden uretimde --alan-adi unutulunca adres satiri SESSIZCE dusuyordu.
cn = docs / "CNAME"
if cn.exists():
    ad = cn.read_text(encoding="utf-8").strip().splitlines()[0]
    ko("CNAME tek satir ve bos degil", bool(ad), repr(ad))
    ko("alan adi kapakta gosterilebiliyor", ad in kapak.kapak_html(
        [sahte("egfr")], alan_adi=ad))
    kaynak = (KOK / "src" / "kapak.py").read_text(encoding="utf-8")
    ko("kapak.py CNAME dosyasina bakiyor", '"CNAME"' in kaynak)
else:
    print("  [ATLANDI] docs/CNAME yok")

# ---------------------------------------------------------------- A38
print("\n== A38: siteden acilan defter ==")
# Baglantinin DEPOSU ve DALI yayinlanmis kunyeden gelir (tek kaynak), ama
# hangi defterin giris noktasi oldugu bir KOD karari ve degisti. Kunyeler
# kosum gunundeki defteri yaziyor; guncellenmezse site ziyaretciyi ileri
# duzey deftere gonderir -- kirik bir bag degil, yanlis deneyim, yani
# kimse fark etmez.
_eski = ("https://colab.research.google.com/github/kullanici/depo/blob/"
         "main/notebooks/ESKI_DEFTER.ipynb")
_yeni = kapak.defteri_guncelle(_eski)
ko("defter yolu bugunku giris defteriyle degistiriliyor",
   _yeni.endswith(config.COLAB_NOTEBOOK), _yeni)
ko("depo adi korunuyor", "/github/kullanici/depo/" in _yeni, _yeni)
ko("dal adi korunuyor", "/blob/main/" in _yeni, _yeni)
ko("baska dal da korunuyor",
   "/blob/deneme/" in kapak.defteri_guncelle(_eski.replace("/main/",
                                                           "/deneme/")))
for _bozuk in ("", "https://ornek.com/x", "https://colab.research.google.com/"
               "github/kullanici/depo"):
    ko(f"bicimsiz adrese dokunulmuyor: {_bozuk[:40]!r}",
       kapak.defteri_guncelle(_bozuk) == _bozuk)

# A56: ANA dugme artik ayni sitedeki hesapla.html'e gidiyor; Colab defteri
# IKINCIL bir baglanti. Colab adresi bos gelirse o baglanti HIC basilmiyor
# -- eskiden href="#" yaziliyordu, yani hicbir yere gitmeyen bir baglanti
# duruyordu. Olmayan baglanti, olu baglantidan iyidir.
_hb = kapak.hesapla_blogu(_yeni)
ko("ana dugme hesapla.html'e gidiyor", 'href="hesapla.html"' in _hb)
ko("defter adresi HTML'e yaziliyor", f'href="{_yeni}"' in _hb, "")
ko("bag yoksa yer tutucu kalmiyor",
   "__DEFTER__" not in kapak.hesapla_blogu("")
   and "__KOLAB_BAG__" not in kapak.hesapla_blogu(""))
ko("bag yoksa olu baglanti HIC basilmiyor",
   "hesapla-defter" not in kapak.hesapla_blogu(""))
_kotu = ('https://colab.research.google.com/github/a"><script>x</script>/'
         'blob/main/x.ipynb')
ko("adres HTML'e kacirilarak yaziliyor",
   "<script>" not in kapak.hesapla_blogu(_kotu))

try:
    import shutil
    shutil.rmtree(gecici)
except OSError:
    pass

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
