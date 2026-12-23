#!/usr/bin/env python3
"""Aday secim kipi ve ADMET kapisi KULLANICIYA gorunuyor mu?

NE SINANIYOR -- ve NEDEN (DUZELTILECEKLER A18 fark 2 ve 3)

Boru hatti girdinin BUYUKLUGUNE gore iki ayri sekilde davraniyor:

  2) Yerlestirilebilir havuz `HEPSINI_YERLESTIR_SINIRI`nin altindaysa kip
     `kontrol`dur ve havuzun HEPSI yerlestirilir; ustundeyse kip
     `tarama`dir ve yalnizca ust dilim yerlestirilir.
  3) ADMET/BBB kapisindan `tamamlama_esigi`nden az molekul gecerse
     "guvenlik agi" devreye girip birlesik skora gore molekul geri alir;
     yeterince gecerse hic calismaz.

Ikisi de DOGRU davranis ve ikisi de degistirilmedi. Sorun sundu:
kullanici bunlari hicbir yerden goremiyordu. Ayni araci iki kere farkli
sayida molekulle kosan biri farkli davranis goruyor ve sebebini
bilemiyordu. Sayilar zaten asama 2 ve 3'un ozet JSON'larinda duruyordu;
eksik olan, URUNDE (sayfada ve arayuzde) yazmalariydi.

Bu suit o gorunurlugun geri gitmedigini korur: metinlerin SAYILARI
icerdigini, iki kipin birbirine karismadigini ve kipi bilmeyen eski bir
kosumda sessizce yanlis bir sey yazilmadigini denetler.

Kullanim:
  <python> test_secim_gorunurlugu.py <proje_koku>
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

GECEN, KALAN = 0, 0

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  -- {ayrinti}" if ayrinti else ""))


def baslik(t: str) -> None:
    print("\n" + "-" * 70)
    print("  " + t)
    print("-" * 70)


KOK = Path(sys.argv[1]).resolve()
GECICI = Path(tempfile.mkdtemp(prefix="onko_secim_"))
os.environ["GBM_ROOT"] = str(GECICI)
sys.path.insert(0, str(KOK / "src"))
sys.path.insert(0, str(KOK / "app"))


def _modul(ad: str, yol: Path):
    spec = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


Y7 = _modul("y7", KOK / "src" / "07_yayinla.py")

# --------------------------------------------------------------- 1) kipler
baslik("1) secim_aciklamasi: iki kip birbirine karismiyor")

kisa, uzun = Y7.secim_aciklamasi("kontrol", havuz=8, secilen=8,
                                 sinir=50, taranan=120)
ok("kontrol kipi KONTROL diyor", "KONTROL" in kisa, kisa)
ok("kontrol kipinde havuz sayisi yaziyor", "8" in uzun)
ok("kontrol kipinde SINIR yaziyor (neden bu kip secildi)", "50" in uzun)
ok("kontrol kipinde 'hepsi yerlestirildi' deniyor",
   "hepsi yerleştirildi" in uzun)
# Kip adlari karisirsa kullanici tam ters bir sey okur.
ok("kontrol metninde 'tarama kipinde' GECMIYOR", "tarama kipinde" not in uzun)

kisa, uzun = Y7.secim_aciklamasi("tarama", havuz=400, secilen=40,
                                 sinir=50, taranan=4268)
ok("tarama kipi TARAMA diyor", "TARAMA" in kisa, kisa)
ok("tarama kipinde taranan sayisi yaziyor", "4268" in uzun)
ok("tarama kipinde secilen sayisi yaziyor", "40" in uzun)
ok("tarama kipinde SINIR yaziyor", "50" in uzun)
# EN ONEMLI CUMLE: yerlestirilmeyen molekul SILINMEDI. Bu cumle
# dusersse kullanici 4228 molekulunu kaybettigini sanir.
ok("tarama kipinde 'atilmadi' guvencesi var", "atılmadı" in uzun)
ok("tarama metninde 'kontrol kipinde' GECMIYOR", "kontrol kipinde" not in uzun)

kisa, uzun = Y7.secim_aciklamasi("elle", 400, 12, 50, 4268)
ok("elle kipi ELLE diyor", "ELLE" in kisa, kisa)
kisa, uzun = Y7.secim_aciklamasi("smoke", 400, 3, 50, 4268)
ok("duman testi oldugu soyleniyor", "duman testi" in uzun.lower())
ok("duman testinde 'bilimsel olarak okumayin' uyarisi var",
   "okumayın" in uzun)

# Kipi olmayan ESKI bir kosumda uydurma bir cumle yazilmamali.
ok("kip yoksa hic metin uretilmiyor",
   Y7.secim_aciklamasi(None, 8, 8, 50, 120) == ("", ""))
ok("kip bos metinse hic metin uretilmiyor",
   Y7.secim_aciklamasi("", 8, 8, 50, 120) == ("", ""))
# Sayilar eksikse cokmemeli: eski ozetlerde bu alanlar yok.
try:
    k2, u2 = Y7.secim_aciklamasi("kontrol", None, None, None, None)
    ok("sayilar None iken cokmuyor", bool(k2) and bool(u2))
except Exception as exc:  # noqa: BLE001
    ok("sayilar None iken cokmuyor", False, repr(exc))
try:
    k3, u3 = Y7.secim_aciklamasi("tarama", "400", "40", "50", "4268")
    ok("sayilar metin olarak gelse de calisiyor", "4268" in u3)
except Exception as exc:  # noqa: BLE001
    ok("sayilar metin olarak gelse de calisiyor", False, repr(exc))
ok("bilinmeyen kip adi da yaziliyor",
   "YENIKIP" in Y7.secim_aciklamasi("yenikip", 1, 1, 1, 1)[0])

baslik("2) kunye: 'Aday secimi' satiri sayfada")
kunye = {"hedef": "X", "ligand_kaynagi": "Y", "gnina_kullanildi": False,
         "secim_kipi": "kontrol", "yerlestirilebilir_havuz": 8,
         "docking_secilen": 8, "hepsini_yerlestir_siniri": 50,
         "taranan_molekul": 120}
blok = Y7.kunye_blogu(kunye)
ok("kunyede 'Aday seçimi' satiri var", "Aday seçimi" in blok)
ok("kunyede kip adi geciyor", "KONTROL" in blok)
# Kipi olmayan bir kunye BOS bir satir basmamali.
kunye2 = dict(kunye)
kunye2["secim_kipi"] = None
ok("kip yoksa 'Aday seçimi' satiri hic basilmiyor",
   "Aday seçimi" not in Y7.kunye_blogu(kunye2))

baslik("3) defter_blogu kunyeyi aliyor (cagri yeri bozulmasin)")
import inspect  # noqa: E402
imza = inspect.signature(Y7.defter_blogu)
ok("defter_blogu kunye parametresi aliyor", "kunye" in imza.parameters)
ok("kunye istege bagli (eski cagri kirilmaz)",
   imza.parameters["kunye"].default is None)
kaynak = (KOK / "src" / "07_yayinla.py").read_text(encoding="utf-8")
# Denetim duz metin yerine AST ile yapiliyor: 23 Aralik 2026'da fonksiyona
# ikinci bir parametre (defter uretim notu, A31) eklenince "defter_blogu(kunye)"
# metni kayboldu ve denetim, cagri yeri HALA dogru oldugu halde kaldi. Onemli
# olan ILK argumanin kunye olmasi; kac arguman oldugu degil.
_agac = ast.parse(kaynak)
_cagrilar = [d for d in ast.walk(_agac)
             if isinstance(d, ast.Call)
             and isinstance(d.func, ast.Name) and d.func.id == "defter_blogu"]
ok("sayfa uretilirken defter_blogu'na kunye GERCEKTEN veriliyor",
   any(c.args and isinstance(c.args[0], ast.Name)
       and c.args[0].id == "kunye" for c in _cagrilar))
ok("A31: defter_blogu'na uretim notu da veriliyor",
   any(len(c.args) >= 2 for c in _cagrilar))
ok("07 ozetine secim_kipi yaziliyor", '"secim_kipi": s3.get' in kaynak)
ok("07 ozetine tamamlama esigi yaziliyor", '"tamamlama_esigi": s2.get' in kaynak)

# --------------------------------------------------- 4) arayuz karti
baslik("4) secim_karti: arayuzde de ayni iki sey yaziyor")
import config  # noqa: E402
config.ensure_dirs()
import sonuclar as SON  # noqa: E402


def ozet_yaz(ad, veri):
    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    (config.LOG_DIR / f"{ad}_summary.json").write_text(
        json.dumps(veri), encoding="utf-8")


# Hic kosum yokken uydurma bir sey yazmamali.
kart = SON.secim_karti()
ok("ozet yokken 'henuz kosmadi' deniyor", "henuz kosmadi" in kart, kart[:80])
ok("ozet yokken kip uydurulmuyor",
   "KONTROL" not in kart and "TARAMA" not in kart)

ozet_yaz("03_dl_screening", {"secim_kipi": "kontrol",
                             "yerlestirilebilir_havuz": 8,
                             "hepsini_yerlestir_siniri": 50,
                             "n_selected_for_docking": 8,
                             "n_candidates_scored": 120})
ozet_yaz("02_bbb_admet", {"tamamlama_esigi": 20, "n_tamamlama": 12,
                          "n_filtreden_gecen": 8})
kart = SON.secim_karti()
ok("arayuz kartinda kip KONTROL yaziyor", "KONTROL" in kart)
ok("arayuz kartinda sinir yaziyor", "50" in kart)
ok("arayuz kartinda guvenlik agi CALISTI deniyor", "geri alindi" in kart)
ok("arayuz kartinda tamamlama sayisi yaziyor", "12" in kart)
ok("arayuz kartinda pass_mode etiketi aciklaniyor", "pass_mode" in kart)
ok("arayuz karti 'atilmadilar' diyor", "atilmadilar" in kart.lower())
ok("davranisin girdi buyukligune bagli oldugu yaziliyor",
   "BUYUKLUGUNE" in kart)

ozet_yaz("03_dl_screening", {"secim_kipi": "tarama",
                             "yerlestirilebilir_havuz": 400,
                             "hepsini_yerlestir_siniri": 50,
                             "n_selected_for_docking": 40,
                             "n_candidates_scored": 4268})
ozet_yaz("02_bbb_admet", {"tamamlama_esigi": 20, "n_tamamlama": 0,
                          "n_filtreden_gecen": 2240})
kart = SON.secim_karti()
ok("arayuz kartinda kip TARAMA yaziyor", "TARAMA" in kart)
ok("TARAMA kartinda KONTROL kipi anlatilmiyor", "Kip: KONTROL" not in kart)
ok("guvenlik agi calismayinca bunu SOYLUYOR",
   "hic calismadi" in kart)
ok("calismayan guvenlik aginda 'geri alindi' YAZMIYOR",
   "geri alindi" not in kart)
ok("TARAMA kartinda yerlestirilmeyenlerin atilmadigi yaziyor",
   "atilmadi" in kart.lower())

# Eski bir kosum (kip alani yok) sessizce "kontrol" sayilmamali.
ozet_yaz("03_dl_screening", {"n_selected_for_docking": 5})
kart = SON.secim_karti()
ok("kipi olmayan eski kosumda kip UYDURULMUYOR",
   "Kip: KONTROL" not in kart and "Kip: TARAMA" not in kart)
ok("kipi olmayan eski kosumda bunu soyluyor", "eski kosum" in kart)


# --------------------------------------------------------------- A18 fark 4
# NEDEN: projenin bir "operator yolu" vardi (ortam degiskenleri, butce,
# onbellek paylasimi, temizlik, Colab deposu) ve hicbiri arayuzde
# gorunmuyordu. A18'in ilkesi "Arat ve dis kullanici AYNI deneyimi
# yasar": bir ayar kullanicinin kosumunu etkiliyorsa, onu degistiremese
# bile GORMELI. En onemlisi butce: kullanicinin molekullerinin bir
# kismi SESSIZCE yerlestirilmeden kalabiliyordu.
print("\n== A18 fark 7 hatasi: kip aciklamasi DEFTERE BAGLI DEGIL ==")
# HATA (18 Aralik 2026, uctan uca kosumda bulundu): kip aciklamasi
# `defter_blogu` icinde, defter dosyasi OKUNDUKTAN SONRA hesaplaniyordu.
# Defteri `run_all.py` uretmiyor (ayrica ligand_defteri.py kosmak
# gerekiyor), yani SIRADAN bir kosumda fonksiyon erken return'den
# donuyor ve aciklama sayfaya HIC girmiyordu. Hicbir sey cokmedigi icin
# fark edilmiyordu -- sayfa sessizce eksik cikiyordu.
_kaynak = open(str(KOK / "src" / "07_yayinla.py"),
               encoding="utf-8").read()
_govde = _kaynak[_kaynak.index("def defter_blogu"):
                 _kaynak.index("def figur_blogu")]
# Dikkat: dosya adini ARAMA, kodu ara -- aciklama satirlari da dosya
# adini aniyor ve arama onlara takilir.
_oku = 'yol = config.RESULTS_DIR / "tum_ligandlar_durum.csv"'
ok("secim_blok defter dosyasi OKUNMADAN once hesaplaniyor",
   _govde.index("secim_blok = ") < _govde.index(_oku),
   "defterden sonra hesaplaniyor")
ok("defter_blogu'nun her return'unde secim_blok var",
   _govde.count("secim_blok") >= 5, f"{_govde.count('secim_blok')} kez geciyor")

# Gercek davranis: defter dosyasi YOKKEN bile aciklama cikmali.
import importlib  # noqa: E402
_k = {"secim_kipi": "tarama", "yerlestirilebilir_havuz": 400,
      "docking_secilen": 40, "hepsini_yerlestir_siniri": 50,
      "taranan_molekul": 4268}
_defter_yolu = Y7.config.RESULTS_DIR / "tum_ligandlar_durum.csv"
ok("deneme ortaminda defter dosyasi gercekten yok",
   not _defter_yolu.exists(), str(_defter_yolu))
_blok = Y7.defter_blogu(_k)
ok("defter yokken de 'Adaylar nasıl seçildi?' yaziyor",
   "Adaylar nasıl seçildi?" in _blok, _blok[:160])
ok("defter yokken de kip adi yaziyor", "tarama kipinde" in _blok)
ok("defter yokken de 'atılmadı' guvencesi duruyor", "atılmadı" in _blok)
ok("defterin eksik oldugu da ayrica soyleniyor",
   "Ligand defteri" in _blok)
# Duman testi kipi de bos birakilmamali (kosumun cogu boyle deneniyor).
_bd = Y7.defter_blogu({"secim_kipi": "smoke", "docking_secilen": 6})
ok("duman testinde de aciklama cikiyor",
   "Adaylar nasıl seçildi?" in _bd and "duman testi" in _bd)
ok("duman testinde bilimsel okuma uyarisi var",
   "bilimsel olarak okumayın" in _bd)

print("\n== A18 fark 4: sunucu butcesi kosumda gorunuyor ==")
ozet_yaz("02_bbb_admet", {"tamamlama_esigi": 20, "n_filtreden_gecen": 400,
                          "n_tamamlama": 0})
ozet_yaz("03_dl_screening", {
    "secim_kipi": "tarama", "yerlestirilebilir_havuz": 400,
    "hepsini_yerlestir_siniri": 50, "n_selected_for_docking": 12,
    "n_candidates_scored": 400, "sunucu_butcesi": 12,
    "butcesiz_secilecekti": 40, "butce_yuzunden_yerlestirilmeyen": 28})
kart = SON.secim_karti()
ok("butce kesmisse bu yaziliyor", "Sunucu butcesi" in kart)
ok("butcesiz kac molekul yerlestirilecegi yaziliyor", "40" in kart)
ok("kac molekulun kesildigi yaziliyor", "28" in kart)
# EN ONEMLI CUMLE: kesilen molekuller ELENMEDI. Bu dusers e kullanici
# molekullerini kaybettigini saniyor.
ok("kesilenlerin elenmedigi soyleniyor", "elenmedi" in kart)
ok("butcenin bilimsel bir karar OLMADIGI soyleniyor",
   "bilimsel karar degil" in kart)
ok("ayarin adi veriliyor", "GBM_BUTCE" in kart)

ozet_yaz("03_dl_screening", {
    "secim_kipi": "kontrol", "yerlestirilebilir_havuz": 10,
    "hepsini_yerlestir_siniri": 50, "n_selected_for_docking": 10,
    "sunucu_butcesi": 50, "butce_yuzunden_yerlestirilmeyen": 0})
kart = SON.secim_karti()
ok("butce varken kesmediyse bu da yaziliyor",
   "butce hicbir molekulu kesmedi" in kart)
ozet_yaz("03_dl_screening", {"secim_kipi": "kontrol",
                             "n_selected_for_docking": 10})
kart = SON.secim_karti()
ok("butce kapaliysa 'kapali' deniyor", "butcesi:** kapali" in kart
   or "Sunucu butcesi:** kapali" in kart, kart[-300:])

print("\n== A18 fark 4: kurulum ayarlari karti ==")
kk = SON.kurulum_karti()
ok("kart baslikli", "Bu kurulumun ayarlari" in kk)
ok("ayarlarin KIMIN oldugu yaziyor", "sunucuyu kuran kisi" in kk)
ok("buradan degistirilemedigi soyleniyor", "degistirilemez" in kk)
# Markdown tablosu TEK PARCA olmali: satir arasina bos satir girerse
# tablo duz metin olarak gorunur.
ok("tablo basligi var", "| Ayar | Bu kurulumda | Kosumuna etkisi |" in kk)
ok("tablo satirlari arasinda bos satir YOK",
   "|\n\n|" not in kk, repr(kk[kk.find("| Ayar"):][:120]))
for ad in ("Yerlestirme butcesi", "Olculen yan hedefler",
           "CNN yeniden skorlama", "Ligand onbellegi paylasimi",
           "Cikti koku", "Calisma alaninin omru", "Colab deposu"):
    ok(f"ayar listede: {ad}", ad in kk)
# Gizlilik ve veri omru: kullanicinin BILMESI gereken iki sey.
ok("onbellek paylasimi gizlilik diliyle anlatiliyor",
   "kimse gormez" in kk or "PAYLASILIR" in kk)
ok("alanin silinebilecegi soyleniyor", "silinebilir" in kk)
ok("saklamak isteyene ne yapacagi soyleniyor", "indir" in kk)
ok("degistirilebilir olmasinin acik is oldugu yaziyor", "A27" in kk)

print("\n== A9 / A38 madde 6: TEK baslatici ==")
# ESKIDEN burasi UC baslatici dosyasindaki "HANGI HUCREYI SECMELIYIM?"
# blogunun uc dosyada BIREBIR AYNI kalmasini zorluyordu. O blok, cevabi
# normal kullanici icin her zaman ayni olan bir soruydu; A38 ile uc dosya
# BASLAT.py'de birlesti ve soru da denetim de birlikte kalkti. Denetimin
# yeni isi: birlesmenin GERI ALINMADIGINI sabitlemek.
import io as _io
_bs = _io.open(KOK / "BASLAT.py", encoding="utf-8", newline="").read()
ok("tek baslatici var", (KOK / "BASLAT.py").is_file())
ok("ucu de tek dosyada: kipler yazili",
   all(k in _bs for k in ("--arayuz", "--kosum", "--yalniz-kurulum")))
ok("kipsiz cagri arayuzu aciyor", 'return verilen[0] if verilen else "--arayuz"'
   in _bs)
for _ad in ("COLAB_BASLAT.py", "KUR_VE_CALISTIR.py", "ARAYUZ_BASLAT.py"):
    _m = _io.open(KOK / _ad, encoding="utf-8", newline="").read()
    # Eski dosyalar SILINMEDI: eski not defterlerinde ve Drive kopyalarinda
    # hala duruyor olabilirler. Ise devrediyorlar, kendi kurulumlarini
    # yapmiyorlar -- yoksa iki ayri kurulum mantigi tutulurdu.
    ok(f"{_ad} ise devrediyor", "BASLAT.py" in _m and "runpy" in _m)
    ok(f"{_ad} 'hangisini secmeliyim' sorusunu sormuyor",
       "HANGI HUCREYI" not in _m.upper())

print("\n" + "=" * 70)
# ------------------------------------------------- A53) CELISKI COZUMU
baslik("A53) BBB celiskili etiketleri: cogunluk kazaniyor, berabere dusuyor")
# Politika OLCULEREK secildi: A53'te onerilen "cogunluk etiketiyle
# birlestir" tek basina calismiyordu, cunku 131 celiskili grubun 66'si
# BERABERE (60'i tam 1-1). Berabere grupta etiket secmek etiket UYDURMAK
# olur; o yuzden o gruplar dusuruluyor. Bu test politikanin iki parcasini
# da kilitliyor, sayilari degil -- sayilar veriye bagli.
import numpy as _np  # noqa: E402

B2 = _modul("bbb2", KOK / "src" / "02_bbb_admet.py")

# Elle kurulmus girdi: dort grup.
#   A (satir 0,1,2): ayni girdi, etiket 1,1,0 -> COGUNLUK 1, bir molekul
#                    yeniden etiketlenir
#   B (satir 3,4)  : ayni girdi, etiket 0,1   -> BERABERE, ikisi de duser
#   C (satir 5,6)  : ayni girdi, ayni etiket  -> CELISKI YOK, DOKUNULMAZ
#   D (satir 7)    : tek basina               -> dokunulmaz
_X = _np.array([
    [1.0, 0.0], [1.0, 0.0], [1.0, 0.0],
    [2.0, 0.0], [2.0, 0.0],
    [3.0, 0.0], [3.0, 0.0],
    [4.0, 0.0],
])
_y = _np.array([1, 1, 0, 0, 1, 1, 1, 0])
_tut, _yeni, _rapor = B2._celiski_coz(_X, _y)

ok("cogunlugu olan grup sayisi dogru", _rapor["n_grup_cogunluk"] == 1,
   str(_rapor))
ok("berabere grup sayisi dogru", _rapor["n_grup_berabere"] == 1, str(_rapor))
ok("azinliktaki molekul YENIDEN ETIKETLENDI",
   _rapor["n_yeniden_etiketlenen"] == 1 and int(_yeni[2]) == 1,
   f"{_rapor['n_yeniden_etiketlenen']} / {_yeni.tolist()}")
ok("berabere grubun IKI uyesi de dusuruldu",
   _rapor["n_dusen_molekul"] == 2 and not _tut[3] and not _tut[4],
   str(_tut.tolist()))
ok("cogunluk grubunun uyeleri DUSURULMEDI",
   all(_tut[i] for i in (0, 1, 2)), str(_tut.tolist()))
ok("CELISKISIZ tekrar eden satirlara DOKUNULMADI (silinmedi)",
   _tut[5] and _tut[6] and int(_yeni[5]) == 1 and int(_yeni[6]) == 1,
   "celiskisiz tekrarlar ayri bir karar; burada yalnizca CELISKI kalkar")
ok("tek basina duran satira dokunulmadi",
   _tut[7] and int(_yeni[7]) == 0)
ok("rapor once/sonra sayilarini veriyor",
   _rapor["n_once"] == 8 and _rapor["n_sonra"] == 6, str(_rapor))
ok("politika metni kartta okunabilir duruyor",
   "DUSURULDU" in _rapor["politika"] and
   "YENIDEN ETIKETLENDI" in _rapor["politika"], _rapor["politika"])

# Cozumden SONRA celiski kalmamali: olcum bunu dogruluyor.
_X2 = _X[_tut]
_y2 = _yeni[_tut]
_olcum = B2._celiski_olc(_X2, _y2, range(len(_y2)))
ok("cozumden SONRA celiskili grup KALMADI",
   _olcum["n_celiskili_grup"] == 0, str(_olcum))
ok("cozumden SONRA tavan %100", _olcum["tavan_dogruluk"] == 1.0,
   str(_olcum["tavan_dogruluk"]))

# Kart surumu: model DEGISTI, yani surum artmak ZORUNDA (yoksa eski model
# ve eski kart oldugu gibi kullanilirdi -- A48'in tuzagi).
ok("BBB kart surumu A53 icin artirildi", config.BBB_KART_SURUMU >= 3,
   str(config.BBB_KART_SURUMU))

print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
shutil.rmtree(GECICI, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
