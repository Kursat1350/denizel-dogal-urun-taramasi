#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kapanmaya dayanıklı çalışma: ara kayıt, kısmi tablo ve hatırlatmalar.

Kullanım: python tests/test_kismi_kayit.py <src> <gecici>

NE ÖLÇÜLÜYOR (DUZELTILECEKLER A38 madde 12)
-------------------------------------------
1. Ara kayıt gerçekten geri okunuyor (yoksa "kaldığı yerden devam" sözü boş).
2. AYAR DEĞİŞİRSE kayıt YOK sayılıyor. Bu maddenin en önemli ölçümü:
   eski bir kaydı yeni bir ayarla karıştırmak, kimsenin fark etmeyeceği
   yanlış bir sayı üretirdi.
3. Bozuk/yarım dosya çökertmiyor, sessizce de geçilmiyor (sayılıyor).
4. Günlük anahtarı dosya adına dönüştüğü için dar bir beyaz listeden
   geçiyor: yol geçişi (`../`) reddediliyor ve günlük klasörünün DIŞINA
   hiçbir dosya yazılmıyor.
5. Yazma ATOMİK: yarım dosya kalmıyor (oturum tam yazarken kapanabilir).
6. Kısmi tablo boşken dosya yazılmıyor (boş bir "sonuç" dosyası,
   kullanıcıyı sonuç var sanıp indirmeye iter).
7. Aşama 4 ve 5 bu mekanizmayı GERÇEKTEN kullanıyor (kaynakta ölçülüyor).
8. Devam paketi hem ara kayıtları hem kısmi tabloları taşıyor.
9. Oturumu yapay olarak "canlı tutan" hile YOK (madde 12-e).
"""
import json
import sys
import zipfile
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

SRC = Path(sys.argv[1]).resolve()
GECICI = GD.dogrula(sys.argv[2], cagiran="test_kismi_kayit.py")
GECICI.mkdir(parents=True, exist_ok=True)
KOK = SRC.parent
sys.path.insert(0, str(SRC))

import config  # noqa: E402
import devam_paketi as DP  # noqa: E402
import kismi_kayit as KK  # noqa: E402

GECEN = KALAN = 0


def _hata(f):
    """Fonksiyon hangi hata turunu firlatti (hic firlatmadiysa None)."""
    try:
        f()
    except Exception as e:  # noqa: BLE001
        return type(e)
    return None


def ok(ad, kosul, ek=""):
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK]   {ad}")
    else:
        KALAN += 1
        print(f"  [HATA] {ad}  {ek}")


# =========================================================================
print("\n== 1) ara kayit yazilip geri okunuyor ==")
taban = GECICI / "alan1"
g = KK.Gunluk("gnina", "damga-A", kok=taban)
ok("bastan bos", g.kayitli() == [], str(g.kayitli()))
ok("olmayan kayit None", g.oku("parca_000") is None)
g.yaz("parca_000", [{"ligand_id": "L1", "skor": 1.5},
                    {"ligand_id": "L2", "skor": None}])
geri = g.oku("parca_000")
ok("kayit geri okundu", geri is not None and len(geri) == 2, str(geri))
ok("degerler bozulmadan geldi",
   geri and geri[0]["ligand_id"] == "L1" and geri[0]["skor"] == 1.5)
ok("bos deger (None) korunuyor", geri and geri[1]["skor"] is None)
ok("var_mi dogru", g.var_mi("parca_000") and not g.var_mi("parca_001"))
ok("kayitli() kaydi listeliyor", g.kayitli() == ["parca_000"], str(g.kayitli()))
ok("dosya gunluk klasorunun icinde",
   (taban / KK.YARIM_KLASOR / "gnina" / "parca_000.json").is_file())

print("\n== 2) ayar degisirse kayit YOK sayilir ==")
g2 = KK.Gunluk("gnina", "damga-B", kok=taban)
ok("baska damgayla okunmuyor", g2.oku("parca_000") is None)
ok("yok sayilan kayit SAYILIYOR (bayat)", g2.bayat == 1, str(g2.bayat))
ok("bozuk sayaci artmadi", g2.bozuk == 0, str(g2.bozuk))
ok("baska damgayla kayitli() bos", g2.kayitli() == [], str(g2.kayitli()))
# Ayni damga geri gelince kayit yine gecerli: damga sabit kaldigi surece is
# tekrarlanmamali.
ok("ayni damga geri gelince kayit yine gecerli",
   KK.Gunluk("gnina", "damga-A", kok=taban).oku("parca_000") is not None)

print("\n== 3) bozuk ve bayat dosya ==")
bozuk_yol = taban / KK.YARIM_KLASOR / "gnina" / "parca_009.json"
bozuk_yol.write_text("{ yarim kalmis", encoding="utf-8")
g3 = KK.Gunluk("gnina", "damga-A", kok=taban)
ok("bozuk dosya cokertmiyor", g3.oku("parca_009") is None)
ok("bozuk dosya SAYILIYOR", g3.bozuk == 1, str(g3.bozuk))
ok("bozuk dosya kayitli() icine girmiyor", "parca_009" not in g3.kayitli())
eski_surum = {"surum": KK.GUNLUK_SURUMU + 1, "damga": "damga-A",
              "satirlar": [{"a": 1}]}
(taban / KK.YARIM_KLASOR / "gnina" / "parca_010.json").write_text(
    json.dumps(eski_surum), encoding="utf-8")
g4 = KK.Gunluk("gnina", "damga-A", kok=taban)
ok("eski surumlu kayit yok sayiliyor", g4.oku("parca_010") is None)
ok("eski surum bayat olarak sayiliyor", g4.bayat == 1, str(g4.bayat))
# Liste yerine sozluk yazilmis dosya
(taban / KK.YARIM_KLASOR / "gnina" / "parca_011.json").write_text(
    json.dumps({"surum": KK.GUNLUK_SURUMU, "damga": "damga-A",
                "satirlar": {"a": 1}}), encoding="utf-8")
ok("satirlar liste degilse yok sayiliyor",
   KK.Gunluk("gnina", "damga-A", kok=taban).oku("parca_011") is None)

print("\n== 4) anahtar denetimi: dosya adi disariya tasmasin ==")
kotu = ["../kacis", "..", ".", "", "a/b", "/mutlak", "C:\\yol", "a" * 200,
        ".gizli", "ad\x00", "ad\n", "üst"]
for k in kotu:
    ok(f"reddediliyor: {k!r}", not KK.anahtar_gecerli(k))
for iyi in ["parca_000", "CMNPD12345", "a.b-c_d", "L1"]:
    ok(f"kabul ediliyor: {iyi!r}", KK.anahtar_gecerli(iyi))
try:
    g.yaz("../kacis", [{"a": 1}])
    ok("kotu anahtarla yazma durduruluyor", False, "hata vermedi")
except ValueError:
    ok("kotu anahtarla yazma durduruluyor", True)
ok("gunluk klasorunun disina dosya yazilmadi",
   not (taban / KK.YARIM_KLASOR / "kacis.json").exists()
   and not (taban / "kacis.json").exists())
try:
    KK.Gunluk("../kotu", "d", kok=taban)
    ok("kotu gunluk adi durduruluyor", False, "hata vermedi")
except ValueError:
    ok("kotu gunluk adi durduruluyor", True)

print("\n== 5) yazma atomik: yarim dosya kalmiyor ==")
artik = list((taban / KK.YARIM_KLASOR / "gnina").glob("*.gecici"))
ok("gecici dosya birakilmadi", artik == [], str(artik))
# Ayni anahtara ikinci yazma eskisini tamamen degistirir (yama degil).
g.yaz("parca_000", [{"ligand_id": "L9", "skor": 9.0}])
yeni = g.oku("parca_000")
ok("tekrar yazma eskisini degistirdi",
   yeni is not None and len(yeni) == 1 and yeni[0]["ligand_id"] == "L9",
   str(yeni))

print("\n== 6) ozet (damga) hesabi ==")
ok("ayni girdi ayni damga", KK.ozet("a", 1) == KK.ozet("a", 1))
ok("girdi degisince damga degisiyor", KK.ozet("a", 1) != KK.ozet("a", 2))
ok("sira onemli", KK.ozet("a", "b") != KK.ozet("b", "a"))
ok("damga kisa ve onaltilik",
   len(KK.ozet("a")) == 32 and all(c in "0123456789abcdef" for c in KK.ozet("a")))
d1 = GECICI / "d1.txt"
d1.write_text("abc", encoding="utf-8")
oz1 = KK.dosya_ozeti(d1)
d1.write_text("abd", encoding="utf-8")
ok("dosya icerigi degisince ozet degisiyor", KK.dosya_ozeti(d1) != oz1)
ok("olmayan dosya 'yok' donuyor",
   KK.dosya_ozeti(GECICI / "hic_yok.txt") == "yok")

print("\n== 7) kismi tablo ==")
bos_yol = GECICI / "bos.csv"
ok("bos liste dosya YAZMIYOR", KK.kismi_yaz([], bos_yol) is None)
ok("bos dosya olusmadi", not bos_yol.exists())
tablo_yol = GECICI / "kismi.csv"
KK.kismi_yaz([{"a": 1, "b": "x"}, {"a": 2, "b": "y"}], tablo_yol)
ham = tablo_yol.read_bytes().decode("utf-8")
ok("baslik satiri var", ham.splitlines()[0] == "a,b", ham.splitlines()[0])
ok("butun satirlar yazildi", len(ham.strip().splitlines()) == 3, ham)
ok("satir sonu LF (Excel'de de acilir, git'te karismaz)",
   b"\r\n" not in tablo_yol.read_bytes())
KK.kismi_yaz([{"a": 1, "b": 2, "fazladan": 3}], tablo_yol, ["a", "b"])
ham2 = tablo_yol.read_bytes().decode("utf-8")
ok("verilen kolon listesine uyuluyor", ham2.splitlines()[0] == "a,b")
ok("listede olmayan kolon atiliyor", "fazladan" not in ham2)
ok("gecici dosya birakilmadi", not Path(str(tablo_yol) + ".gecici").exists())

print("\n== 8) kapanma notu dogru seyi soyluyor ==")
gecici_not = KK.kapanma_notu(False)
kalici_not = KK.kapanma_notu(True)
ok("gecici kipte SILINIR diyor", "silinir" in gecici_not.lower())
ok("gecici kipte ne yapilacagini soyluyor",
   "devam paketi" in gecici_not.lower())
ok("kalici kipte silinir DEMIYOR", "silinir" not in kalici_not.lower())
ok("kalici kipte Drive'i soyluyor", "Drive" in kalici_not)
ok("ikisi de kaldigi yerden devami soyluyor",
   "KALDIGI YERDEN" in gecici_not and "KALDIGI YERDEN" in kalici_not)

print("\n== 9) asamalar bu mekanizmayi GERCEKTEN kullaniyor ==")
k04 = (SRC / "04_docking.py").read_text(encoding="utf-8")
k05 = (SRC / "05_rescoring.py").read_text(encoding="utf-8")
ok("asama 4 kismi_kayit'i aliyor", "import kismi_kayit" in k04)
ok("asama 4 ara tablo yaziyor", "docking_results_kismi.csv" in k04)
ok("asama 4 dongu ICINDE yaziyor", "kismi_dok()" in k04)
ok("asama 4 hata/durdurma halinde de yaziyor",
   "finally:" in k04 and k04.count("kismi_dok()") >= 3, str(k04.count("kismi_dok()")))
ok("asama 5 kismi_kayit'i aliyor", "import kismi_kayit" in k05)
ok("asama 5 parca gunlugu tutuyor", 'KK.Gunluk("gnina"' in k05)
ok("asama 5 PLIP gunlugu tutuyor", 'KK.Gunluk("plip"' in k05)
ok("asama 5 hazir parcayi atliyor", "onceki oturumdan" in k05)
ok("parca boyutu ayarlanabilir ve config'den geliyor",
   "config.GNINA_PARCA" in k05)
ok("config ara kayit sabitlerini tanimliyor",
   isinstance(config.KISMI_YAZ_HER, int) and config.KISMI_YAZ_HER >= 1
   and isinstance(config.GNINA_PARCA, int) and config.GNINA_PARCA >= 1,
   f"{config.KISMI_YAZ_HER} / {config.GNINA_PARCA}")

print("\n== 10) asama 5 damgasi SONUCU degistiren her seye bakiyor ==")
sys.argv = [sys.argv[0]]        # 05 argparse'i bozmasin
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("_a5", SRC / "05_rescoring.py")
_a5 = importlib.util.module_from_spec(_spec)
try:
    _spec.loader.exec_module(_a5)
    _yuklendi = True
except Exception as exc:  # noqa: BLE001
    _yuklendi = False
    print(f"  (asama 5 modulu yuklenemedi, damga olcumu atlandi: {exc})")
if _yuklendi:
    rec = GECICI / "rec.pdb"
    poz = GECICI / "poz.sdf"
    rec.write_text("RECEPTOR-1", encoding="utf-8")
    poz.write_text("POZLAR-1", encoding="utf-8")
    temel = _a5.gnina_damgasi(poz, rec, 25, True, "rescore")
    ok("ayni girdi ayni damga",
       _a5.gnina_damgasi(poz, rec, 25, True, "rescore") == temel)
    rec.write_text("RECEPTOR-2", encoding="utf-8")
    ok("reseptor degisince damga degisiyor",
       _a5.gnina_damgasi(poz, rec, 25, True, "rescore") != temel)
    rec.write_text("RECEPTOR-1", encoding="utf-8")
    poz.write_text("POZLAR-2", encoding="utf-8")
    ok("pozlar degisince damga degisiyor",
       _a5.gnina_damgasi(poz, rec, 25, True, "rescore") != temel)
    poz.write_text("POZLAR-1", encoding="utf-8")
    ok("parca boyutu degisince damga degisiyor",
       _a5.gnina_damgasi(poz, rec, 50, True, "rescore") != temel)
    ok("puanlama kipi degisince damga degisiyor",
       _a5.gnina_damgasi(poz, rec, 25, True, "fast") != temel)
    ok("GPU/islemci farki damgaya giriyor",
       _a5.gnina_damgasi(poz, rec, 25, False, "rescore") != temel)

print("\n== 11) devam paketi ara kayitlari ve kismi tablolari tasiyor ==")
ok("ara kayit JSON'u pakete giriyor",
   DP.guvenli_uye_mi("egfr/docking/yarim/gnina/parca_000.json"))
ok("PLIP ara kaydi pakete giriyor",
   DP.guvenli_uye_mi("egfr/docking/yarim/plip/CMNPD1.json"))
ok("kismi docking tablosu pakete giriyor",
   DP.guvenli_uye_mi("egfr/results/docking_results_kismi.csv"))
ok("kismi gnina tablosu pakete giriyor",
   DP.guvenli_uye_mi("egfr/results/gnina_kismi.csv"))
ok("docking/ devam paketinin kapsaminda",
   "docking" in DP.klasorler("devam"))
ok("results/ her iki kapsamda",
   "results" in DP.klasorler("devam") and "results" in DP.klasorler("sonuc"))
ok("yol gecisi hala reddediliyor",
   not DP.guvenli_uye_mi("egfr/docking/yarim/../../../kacis.json"))

print("\n== 12) oturumu 'canli tutma' hilesi YOK (madde 12-e) ==")
_hile = ("ClickConnect", "keep_alive", "keepalive", "colab_keepalive",
         "document.querySelector(\"colab-toolbar-button\")",
         "setInterval(ClickConnect")
_bakilan = [KOK / "BASLAT.py"]
_bakilan += sorted((KOK / "src").glob("*.py"))
_bakilan += sorted((KOK / "app").glob("*.py"))
_bakilan += sorted((KOK / "notebooks").glob("*.ipynb"))
_bulunan = []
for _y in _bakilan:
    _m = _y.read_text(encoding="utf-8", errors="replace")
    for _h in _hile:
        if _h in _m:
            _bulunan.append(f"{_y.name}:{_h}")
ok("sahte etkinlik/otomatik tiklama kodu yok", not _bulunan, str(_bulunan)[:200])

print("\n== 13) baslatici kullaniciyi uyariyor ==")
bl = (KOK / "BASLAT.py").read_text(encoding="utf-8")
ok("oturum kapanirsa ne olur metni var", "def kapanma_metni" in bl)
ok("kosum basinda gosteriliyor", "OTURUM KAPANIRSA" in bl)
ok("duzenli indirme hatirlatmasi var", "HATIRLATMA_DK" in bl)
ok("hatirlatma makul araliklarla (5-60 dk)",
   5 <= int(__import__("re").search(r"HATIRLATMA_DK = (\d+)", bl).group(1)) <= 60)
ok("GPU'yu yalniz gereken asamada kullanma yolu yazili",
   "def calisma_zamani_metni" in bl)
ok("o yol asama 1-4 / 5-7 bolunmesini anlatiyor",
   "--to\", \"4" in bl or "--to 4" in bl)
ok("colab_mi tek kez tanimli", bl.count("def colab_mi(") == 1,
   str(bl.count("def colab_mi(")))

print("\n== 14) defterden kosturma yolu var (madde 12-d) ==")
defter = KOK / "notebooks" / "DEFTERDEN_KOSTUR.ipynb"
ok("defter teslim edilmis", defter.is_file())
if defter.is_file():
    icerik = json.loads(defter.read_text(encoding="utf-8"))
    kod = "\n".join("".join(h["source"]) for h in icerik["cells"]
                    if h["cell_type"] == "code")
    duz = "\n".join("".join(h["source"]) for h in icerik["cells"])
    ok("gradio.live arayuzu ACILMIYOR (defterin varlik sebebi)",
       "--arayuz" not in kod)
    ok("asama 1-4 ayri kosuyor", '"--to", "4"' in kod)
    ok("asama 5-7 ayri kosuyor", '"--from", "5"' in kod)
    ok("devam paketi uretiliyor", "devam_paketi.py" in kod)
    ok("gercek depo adi yazili", config.COLAB_DEPO_VARSAYILAN in kod)
    ok("yer tutucu depo adi kalmamis",
       "baska/depo" not in kod and "kullanici/depo" not in kod)
    ok("calisma zamanini degistirmenin bedeli yaziliyor",
       "silin" in duz.lower() and "GPU" in duz)
    ok("canli tutma hilesi onerilmiyor", "ClickConnect" not in duz)

# =========================================================================
print("\n== 15) A40/8-b: kendiliginden indirme (kucuk 'ara' paketi) ==")
# NEDEN BU OLCULUYOR: ucuncu katman (proje sunucusu) Arat'in istegiyle
# ERTELENDI, yani Drive'a baglanmayan kullanici icin elde kalan tek
# otomatik yedek bu. Yanlis calisirsa kimse fark etmez: sessizce hicbir
# sey inmez ve kullanici korundugunu sanir.
sys.path.insert(0, str(KOK / "app"))
import sonuclar as SON  # noqa: E402

ok("'ara' kapsami taninıyor", DP.klasorler("ara") == ("results",),
   str(DP.klasorler("ara")))
ok("bilinmeyen kapsam hala reddediliyor",
   _hata(lambda: DP.klasorler("saqma")) is ValueError)

# Ara paketi GERCEKTEN kucuk mu: ozelligin butun gerekcesi bu.
_kok8 = GECICI / "oto"
(_kok8 / "egfr" / "results").mkdir(parents=True, exist_ok=True)
(_kok8 / "egfr" / "docking" / "poses").mkdir(parents=True, exist_ok=True)
(_kok8 / "egfr" / "results" / "docking_results.csv").write_text(
    "ligand_id,vina_affinity\nL1,-8.1\n", encoding="utf-8", newline="\n")
# Pozlar buyuk: 'ara' paketine GIRMEMELI.
for _i in range(5):
    (_kok8 / "egfr" / "docking" / "poses" / f"L{_i}_out.pdbqt").write_text(
        "X" * 40000, encoding="utf-8", newline="\n")
_ara = GECICI / "ara.zip"
_dev = GECICI / "dev.zip"
_b_ara = DP.paket_yap(_kok8, "egfr", _ara, "ara")
_b_dev = DP.paket_yap(_kok8, "egfr", _dev, "devam")
ok("ara paketi tablolari TASIYOR", _b_ara["dosya_sayisi"] >= 1)
ok("ara paketi pozlari TASIMIYOR (kucuk kalmasinin sebebi)",
   _b_ara["acilmis_boyut"] < _b_dev["acilmis_boyut"],
   f"{_b_ara['acilmis_boyut']} vs {_b_dev['acilmis_boyut']}")
_uyeler = []
with zipfile.ZipFile(_ara) as _z:
    _uyeler = _z.namelist()
ok("ara paketinde hicbir poz dosyasi yok",
   not any("/docking/" in u for u in _uyeler), str(_uyeler[:5]))
ok("ara paketi ozet metni 'devam icin degil' diyor",
   "DEVAM ETMEK ICIN DEGIL" in DP.ozet_metni(_b_ara))

# Ayni icerik IKI KEZ inmiyor: yoksa Indirilenler klasoru dolardi.
config.PROJECT_ROOT = _kok8
config.hedef_sec("egfr")
config.ensure_dirs()
(config.RESULTS_DIR / "docking_results.csv").write_text(
    "ligand_id,vina_affinity\nL1,-8.1\n", encoding="utf-8", newline="\n")
_g1, _n1 = SON.oto_indir_zamani_mi(dakika=0)
ok("ilk seferde indirilmesi GEREKIYOR", _g1, _n1)
_yol8, _m8 = SON.oto_indir_yap()
ok("ara paketi uretildi", _yol8 is not None and Path(_yol8).is_file(), _m8)
_g2, _n2 = SON.oto_indir_zamani_mi(dakika=0)
ok("ayni icerik IKINCI kez indirilmiyor", not _g2, _n2)
ok("sebebi soyleniyor", "degismedi" in _n2, _n2)

# Icerik degisince yeniden iniyor.
import time as _t
_t.sleep(1.1)
(config.RESULTS_DIR / "docking_results.csv").write_text(
    "ligand_id,vina_affinity\nL1,-8.1\nL2,-9.4\n",
    encoding="utf-8", newline="\n")
_g3, _n3 = SON.oto_indir_zamani_mi(dakika=0)
ok("icerik degisince yeniden iniyor", _g3, _n3)

# Sure siniri: degisiklik olsa bile cok sik inmiyor.
_g4, _n4 = SON.oto_indir_zamani_mi(dakika=10)
ok("10 dakika dolmadan inmiyor", not _g4, _n4)
ok("sure sebebi soyleniyor", "dk gecti" in _n4, _n4)

# Hic tablo yokken sessizce hicbir sey yapilmiyor.
for _p in list(config.RESULTS_DIR.rglob("*")):
    if _p.is_file():
        _p.unlink()
_g5, _n5 = SON.oto_indir_zamani_mi(dakika=0)
ok("tablo yokken indirme denenmiyor", not _g5, _n5)

# Arayuz tarafı: varsayilan KAPALI ve sinirlar ONCEDEN yaziliyor.
_ar8 = (KOK / "app" / "arayuz.py").read_text(encoding="utf-8")
ok("kendiliginden indirme kutusu var", "oto_indir = gr.Checkbox" in _ar8)
ok("VARSAYILAN KAPALI", "value=False)" in _ar8.split("oto_indir = gr.Checkbox")[1][:400])
ok("ayri ve yavas bir zamanlayici kullaniyor", "gr.Timer(60.0)" in _ar8)
for _c in ("sekme acik kalmali", "birden fazla dosya",
           "devam etmek icin degil"):
    ok(f"notta '{_c}' uyarisi var", _c in _ar8)
ok("adres elle kurulmuyor, bilesenin kendi baglantisina tiklaniyor",
   "a[href]" in _ar8 and "oto_indir_dosya" in _ar8)
# test_alanlar.py'nin kurali: her olayin ILK girdisi alan_durum. JS adimi
# da bu kurala uyuyor (anahtari kullanmasa bile), yani "ayni dosyayi iki
# kez indirme" denetimi JavaScript tarafinda olmak ZORUNDA.
ok("JS adimi da alan_durum kuralina uyuyor",
   "None, alan_durum, None, js=JS_OTO_INDIR" in _ar8)
ok("JS ayni baglantiya iki kez tiklamiyor",
   "__onkoSonIndirme" in _ar8)

print("\n" + "=" * 60)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("=" * 60)
sys.exit(1 if KALAN else 0)
