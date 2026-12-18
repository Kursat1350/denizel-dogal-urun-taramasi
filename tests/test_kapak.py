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


def sahte(anahtar, ad=None, hastalik="X hastaligi"):
    return {"anahtar": anahtar, "ad": ad or anahtar.upper(),
            "hastalik": hastalik, "aday": 12, "referans": "ref",
            "ref_vina": -9.5, "esik_gecen": 3, "ref_aday": 12}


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
kotu["hastalik"] = "<b>bold</b>"
hk = kapak.kapak_html([kotu])
ko("hedef adindaki etiket kaciriliyor", "<script>" not in hk)
ko("hastalik alanindaki etiket kaciriliyor", "<b>bold</b>" not in hk)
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
try:
    import shutil
    shutil.rmtree(gecici)
except OSError:
    pass

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
