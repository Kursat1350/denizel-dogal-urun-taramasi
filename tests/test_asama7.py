"""AŞAMA 7 (statik yayin) + platform/GNINA'siz mod denetimleri.

argv[1] = src dizini, argv[2] = gecici proje koku
"""
import ast
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

SRC = Path(sys.argv[1]).resolve()
KOK = GD.dogrula(sys.argv[2], cagiran="test_asama7.py")
KOK.mkdir(parents=True, exist_ok=True)

gecti = basarisiz = 0


def dil_izsiz(metin):
    """A72/4: üretici sayfaya çeviri anahtarı (`data-dil="s.…"`,
    `data-dil-s`, `data-dil-koru`) ekliyor; metin aynı. Birebir aramalar
    bu öznitelikler çıkarılarak yapılıyor."""
    return re.sub(r' data-dil(?:-s|-koru)?="[^"]*"', "", metin)


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    if kosul:
        gecti += 1
        print(f"  [OK]   {ad}")
    else:
        basarisiz += 1
        print(f"  [HATA] {ad}  {ek}")


os.environ["GBM_ROOT"] = str(KOK)
sys.path.insert(0, str(SRC))

# ---------------------------------------------------------------- config
import config  # noqa: E402

print("\n== config: platform ve yollar ==")
ko("platform_adi() bir sey donduruyor", bool(config.platform_adi()),
   config.platform_adi())
ko("PROJECT_ROOT GBM_ROOT'u dinliyor",
   config.PROJECT_ROOT == KOK, f"{config.PROJECT_ROOT} != {KOK}")
ko("IS_WINDOWS dogru", config.IS_WINDOWS == sys.platform.startswith("win"))
# REGRESYON: tespit `Path("/content").is_dir()` idi; Windows'ta bu yol
# gecerli surucunun kokune cozuluyor ve C:\content varsa proje kendini
# Colab saniyordu (yayin kunyesine yanlis platform yaziliyordu).
ko("Windows'ta Colab sanilmiyor (C:\\content tuzagi)",
   not (config.IS_WINDOWS and config.IS_COLAB),
   f"IS_COLAB={config.IS_COLAB} platform={config.platform_adi()}")
ko("Windows'ta platform_adi() = Windows",
   (not config.IS_WINDOWS) or config.platform_adi() == "Windows",
   config.platform_adi())

if config.IS_WINDOWS:
    ko("Windows'ta VINA_URL bos (import patlamiyor)", config.VINA_URL == "")
    try:
        config.vina_varligi()
        ko("Windows'ta vina_varligi() hata veriyor", False, "hata vermedi")
    except RuntimeError as e:
        ko("Windows'ta vina_varligi() hata veriyor", True)
        ko("hata WSL2'ye yonlendiriyor", "WSL" in str(e), str(e)[:80])
else:
    ko("vina varligi platforma uygun",
       "linux" in config.vina_varligi() or "mac" in config.vina_varligi(),
       config.vina_varligi())
    ko("VINA_URL dolu", config.VINA_URL.startswith("https://"))

print("\n== config: GNINA'siz mod ==")
ko("GBM_GNINA yoksa varsayilan ACIK", config.GNINA_ETKIN is True)

# GBM_GNINA=0 ayri bir surecte dogrulanir (modul bir kez yuklenir)
kod = (f"import sys; sys.path.insert(0, r'{SRC}'); import config; "
       "sys.stdout.write(str(config.GNINA_ETKIN))")
for deger, beklenen in (("0", "False"), ("hayir", "False"),
                        ("1", "True"), ("", "True")):
    ort = dict(os.environ, GBM_GNINA=deger, GBM_ROOT=str(KOK))
    r = subprocess.run([sys.executable, "-I", "-c", kod], cwd=str(SRC),
                       capture_output=True, text=True, errors="replace",
                       env=ort)
    ko(f"GBM_GNINA={deger!r} -> GNINA_ETKIN={beklenen}",
       r.stdout.strip() == beklenen, f"cikti={r.stdout.strip()!r} {r.stderr[:120]}")

# ---------------------------------------------------------- AŞAMA 7 kosumu
print("\n== AŞAMA 7: sentetik veriyle gercek kosum ==")
config.ensure_dirs()

# NaN, bos, cok uzun SMILES ve </script> tuzagi iceren bir tablo
csv = config.RESULTS_DIR / "consensus_ranking.csv"
# NOT: kolon adi `source_name` — consensus_ranking.csv'de gercekten bu var.
# Bu test eskiden `name` yaziyordu ve 07_yayinla.py de `name` okuyordu; ikisi
# de yanlisti, bu yuzden hata testten gecebiliyordu.
csv.write_text(
    "consensus_rank,ligand_id,source_name,consensus_z,aktivite_tahmini,vina_affinity,"
    "gnina_CNNscore,MW,bbb_prob,scaffold,smiles,is_control\n"
    "1,CMNPD1,Alfa,2.51,7.42,-9.81,,412.5,0.71,c1ccccc1,CCO,0\n"
    "2,CMNPD2,\"Beta </script> & <b> tuzagi\",1.80,6.90,-9.10,,380.1,,c1ccncc1,CC(=O)O,0\n"
    "3,CMNPD3,,,,-8.44,,,0.33,,C#N,0\n"
    "4,Erlotinib_control,Erlotinib,1.10,8.10,-8.90,,393.4,0.62,,C#Cc1cccc(N)c1,1\n",
    encoding="utf-8")

# AŞAMA 5 kunyesi: GNINA atlandi
(config.LOG_DIR / "05_rescoring_summary.json").write_text(json.dumps({
    "gnina_used": False,
    "gnina_skipped_reason": "GNINA'siz mod (GBM_GNINA=0 / --gnina-yok)",
    "n_rescored": 0, "interaction_engine": "plip", "n_profiles": 4,
}), encoding="utf-8")
# REGRESYON (bu testin KENDISI hatayi kopyalamisti): burada eskiden
# {"n_docked": 143, "redock_rmsd": 1.48} yaziliydi. 04_docking.py hicbir zaman
# bu adlarla yazmiyor; gercek sema asagidaki gibi. Test fiktif anahtarlari
# kullandigi icin 07_yayinla.py'nin ayni fiktif anahtarlari okumasi hata
# olarak gorunmuyordu — gercek kosumda ise kunye bos kaliyor ve sayfa
# "protokol dogrulamasi kayitli degil" yaziyordu.
(config.LOG_DIR / "04_docking_summary.json").write_text(json.dumps({
    "n_docked_ok": 143,
    "n_failed": 2,
    "vina_version": "AutoDock Vina v1.2.5",
    "exhaustiveness": 4,
    "redock_validation": {"rmsd_top_pose": 1.48, "passed": True,
                          "cutoff": 2.0, "seconds": 61.0},
}), encoding="utf-8")
(config.LOG_DIR / "01_data_prep_summary.json").write_text(json.dumps({
    "chembl": {"n_molecules": 4217}, "cmnpd": {"n_molecules": 31561},
}), encoding="utf-8")
(config.LOG_DIR / "03_dl_screening_summary.json").write_text(json.dumps({
    "n_candidates_scored": 1204, "n_selected_for_docking": 120,
    "test_metrics": {"model_backend": "rf_morgan_fallback", "R2": 0.51},
}), encoding="utf-8")
(config.LOG_DIR / "06_consensus_ranking_summary.json").write_text(json.dumps({
    "components_used": [
        {"component": "aktivite_tahmini", "direction": 1, "weight": 1.0},
        {"component": "vina_affinity", "direction": -1, "weight": 1.0},
        {"component": "bbb_composite", "direction": 1, "weight": 0.5}],
}), encoding="utf-8")

# A60 (24 Aralik 2026) -- NEDEN `errors="replace"`:
# Bu suit `py -3 -X utf8 tests/test_asama7.py ...` diye cagrilinca
# cokuyordu. UTF-8 kipinde `text=True` okumasi UTF-8'i KATI uyguluyor;
# 07_yayinla.py'nin ciktisi ise Windows'un yerel kodlamasinda bir bayt
# tasiyor (0x97 = uzun tire). Cozme subprocess'in okuma is parcaciginda
# patliyor, `r.stdout` None kaliyor ve ASAGIDAKI satir onu dilimleyince
# `TypeError: 'NoneType' object is not subscriptable` geliyordu -- yani
# hata sebebinden uzakta ve tamamen ilgisiz gorunuyordu (DEVAM.md 2.54
# bunu bir gun "sebebi bulunamadi" diye tasidi; sebep koda degil CAGRIYA
# bagliymis). `errors="replace"` `hepsini_kostur.py`'nin zaten kullandigi
# kalip. `encoding` BILEREK verilmiyor: vermek, UTF-8 kipi olmayan normal
# cagrida bugun dogru cozulen Turkce harfleri bozardi.
r = subprocess.run([sys.executable, "-I", str(SRC / "07_yayinla.py")],
                   capture_output=True, text=True, errors="replace",
                   env=dict(os.environ, GBM_ROOT=str(KOK), GBM_GNINA="0"),
                   cwd=str(SRC))
ko("07_yayinla.py rc=0", r.returncode == 0,
   (r.stdout[-700:] + r.stderr[-700:]))

# Hedef secilebilir oldugundan ciktilar KOK/<hedef>/ altinda; sabit
# "KOK/site" yazmak bu testi yanlis yerde aratiyordu.
site = config.SITE_DIR
idx = site / "index.html"
vj = site / "veri.json"
ko("site/index.html uretildi", idx.exists())
ko("site/veri.json uretildi", vj.exists())

# --- A31: ligand defteri AŞAMA 7'de uretiliyor -------------------------
# Bu kosumda AŞAMA 1/2'nin eserleri YOK (yalnizca sentetik sonuc tablosu
# ve ozetler var), yani defter URETILEMEZ. Kilitlenen davranis: AŞAMA 7
# bu yuzden COKMEZ (yukaridaki rc=0 denetimi) ve sayfa "uretilmedi" deyip
# SEBEBINI yazar. Eski kod sessizce atliyordu; o zaman kullanici "Her
# ligandin akibeti" bolumunu bos goruyor ve ne yapacagini bilmiyordu.
print("\n== A31: ligand defteri (eser yokken cokmez, sebebini yazar) ==")
_defter_yolu = config.RESULTS_DIR / "tum_ligandlar_durum.csv"
ko("eserler yokken defter zorla yazilmadi", not _defter_yolu.exists())
if idx.exists():
    _h = idx.read_text(encoding="utf-8")
    ko("sayfada 'Her ligandın akıbeti' bolumu var",
       "Her ligandın akıbeti" in _h)
    ko("defter uretilemediyse SEBEBI sayfada yaziyor",
       "üretilemedi" in _h and "Sebep:" in _h,
       _h[_h.find("Her ligandın akıbeti"):][:300])
_oz7 = json.loads((config.LOG_DIR / "07_yayinla_summary.json")
                  .read_text(encoding="utf-8"))
ko("07 ozetine defterin akibeti yaziliyor",
   "ligand_defteri_notu" in _oz7 and _oz7["ligand_defteri_uretildi"] is False,
   str(_oz7.get("ligand_defteri_notu"))[:80])

# Defter VARSA uzerine yazilmamali: kullanici onu elle, baska ayarlarla
# uretmis olabilir. Burasi yalnizca boslugu doldurur.
_defter_yolu.parent.mkdir(parents=True, exist_ok=True)
_defter_yolu.write_text("ligand_id,durum\nELLE1,tamam\n", encoding="utf-8")
import importlib.util as _iu31  # noqa: E402
_spec31 = _iu31.spec_from_file_location("y7_a31", SRC / "07_yayinla.py")
_y31 = _iu31.module_from_spec(_spec31)
_spec31.loader.exec_module(_y31)
_ur, _not = _y31.defteri_gerekirse_uret()
ko("var olan deftere DOKUNULMUYOR", _ur is False and "zaten" in _not, _not)
ko("elle yazilan defter bozulmadi",
   "ELLE1" in _defter_yolu.read_text(encoding="utf-8"))
_defter_yolu.unlink()
_ur2, _not2 = _y31.defteri_gerekirse_uret()
ko("eser yokken sessizce degil, SEBEPLI basarisiz oluyor",
   _ur2 is False and len(_not2) > 10 and not _defter_yolu.exists(), _not2[:90])

if vj.exists():
    paket = json.loads(vj.read_text(encoding="utf-8"))
    ko("veri.json gecerli JSON ve 4 satir", paket["n"] == 4, paket.get("n"))
    ko("NaN yok -> None'a cevrildi",
       paket["satirlar"][2]["consensus_z"] is None,
       paket["satirlar"][2].get("consensus_z"))
    ko("kunyede gnina_kullanildi False",
       paket["kunye"]["gnina_kullanildi"] is False)
    ko("kunyede atlanma sebebi yazili",
       "GBM_GNINA=0" in (paket["kunye"]["gnina_atlanma_sebebi"] or ""))
    kn = paket["kunye"]
    # REGRESYON: asagidaki alti alan GERCEK ozet anahtarlarindan okunmak
    # zorunda. Hepsi bir donem None donuyordu ve kimse fark etmiyordu.
    ko("redocking RMSD redock_validation'dan okunuyor", kn["redock_rmsd"] == 1.48,
       kn.get("redock_rmsd"))
    ko("redocking 'gecti' bilgisi tasiniyor", kn["redock_gecti"] is True,
       kn.get("redock_gecti"))
    ko("docking sayisi n_docked_ok'tan okunuyor", kn["docking_yapilan"] == 143,
       kn.get("docking_yapilan"))
    ko("taranan molekul n_candidates_scored'dan", kn["taranan_molekul"] == 1204,
       kn.get("taranan_molekul"))
    ko("egitim verisi chembl.n_molecules'tan", kn["egitim_verisi"] == 4217,
       kn.get("egitim_verisi"))
    # Kosum --smoke'tu (exh 4); config 16 diyor. Rapor KOSUMU yazmali.
    ko("exhaustiveness config'ten DEGIL kosumdan", kn["vina_exhaustiveness"] == 4,
       f"{kn.get('vina_exhaustiveness')} (config={config.VINA_EXHAUSTIVENESS})")
    ko("vina surumu kosumdan", "1.2.5" in str(kn.get("vina_surum")),
       kn.get("vina_surum"))
    ko("konsensus bilesenleri metne cevrildi",
       "vina_affinity(-, w=1.0)" in (kn.get("konsensus_bilesen_metni") or ""),
       kn.get("konsensus_bilesen_metni"))
    ko("yedek model acikca etiketli",
       kn.get("model_motoru") == "rf_morgan_fallback", kn.get("model_motoru"))
    ko("ham JSON'da literal NaN yok",
       "NaN" not in vj.read_text(encoding="utf-8"))
    # Tamsayilar JSON'da SAYI olmali (metin degil): yoksa tarayicida
    # siralama alfabetik oluyor ve ilk-10 kalinlastirmasi calismiyor.
    ko("consensus_rank JSON'da sayi",
       isinstance(paket["satirlar"][0]["consensus_rank"], int),
       type(paket["satirlar"][0]["consensus_rank"]).__name__)
    ko("source_name kolonu tabloda var",
       any(k["anahtar"] == "source_name" for k in paket["kolonlar"]),
       [k["anahtar"] for k in paket["kolonlar"]])

if idx.exists():
    html = idx.read_text(encoding="utf-8")
    ko("baslik yer tutucusu kalmadi",
       not re.search(r"__[A-Z]+__", html),
       str(re.findall(r"__[A-Z]+__", html))[:120])
    ko("CNN YAPILMADI acikca yaziyor", "YAPILMADI" in html)
    ko("sinir/uyari blogu var", 'class="sinir"' in html)
    ko("arastirma prototipi uyarisi var", "PROTOT" in html.upper())
    ko("ChEMBL lisans atfi var", "CC BY-SA" in html)
    ko("redocking cumlesi var", "1.48" in html)
    ko("redocking GECTI yaziyor", "GEÇTİ" in html)
    # REGRESYON: kunye anahtarlari yanlisken sayfa redocking yapilmis olmasina
    # ragmen "kayitli degil" yaziyordu.
    ko("'kayitli degil' YAZMIYOR (redocking var)",
       "kayıtlı değil" not in html)
    ko("kunyede Vina exhaustiveness 4 goruunuyor",
       "exhaustiveness 4" in html)
    # A70 (25 Aralik 2026): burada "Random Forest yedek" araniyordu. O
    # sozcuk artik YANLIS: "yedek" demek, D-MPNN'in denenip basarisiz
    # oldugunu ima ediyor; oysa bu projede D-MPNN hic denenmiyor, aktivite
    # modeli SECILEREK Random Forest. Denetimin amaci degismedi: sayfa,
    # hangi modelin kostugunu ve D-MPNN'in kullanilmadigini SOYLEMELI.
    ko("aktivite modelinin adi sayfada",
       "Aktivite tahmini motoru: Random Forest" in html)
    ko("kayittaki ham ad da sayfada (iz surulebilsin)",
       "rf_morgan_fallback" in html)
    ko("D-MPNN'in KULLANILMADIGI sayfada yaziyor",
       "KULLANILMIYOR" in html)
    # Ad kolonundaki '&' ve '<b>' HTML'e KACIRILMIS olarak gommeli; sayfa
    # isaretlemesi bozulmamali. (Veri JSON'a gidiyor; burada aranan sey
    # kunye/baslik kaciriminin calistigi.)
    ko("kunye/baslik kacirimi var (ciplak <b> enjekte edilmemis)",
       "<b>Hedef</b>" in dil_izsiz(html))
    # </script> tuzagi: gomulu JSON script'i erken KAPATMAMALI
    gomulu = re.search(r'id="veri">(.*?)</script>', html, re.S)
    ko("gomulu JSON script'i erken kapatmiyor", gomulu is not None)
    if gomulu:
        icerik = gomulu.group(1).replace("<\\/", "</")
        try:
            p2 = json.loads(icerik)
            ko("gomulu JSON tarayicida ayristirilabilir", p2["n"] == 4)
            ko("tuzakli ad korunmus",
               "</script>" in p2["satirlar"][1]["source_name"],
               p2["satirlar"][1].get("source_name"))
        except Exception as e:  # noqa: BLE001
            ko("gomulu JSON tarayicida ayristirilabilir", False, str(e)[:120])
    ko("kolon basliklarinda data-anahtar var", 'data-anahtar="ligand_id"' in html)
    ko("veri.json baglantisi var", 'href="veri.json"' in html)

# =========================================================================
# "Kendi molekulunu dene" seridi (Colab) — iki katmanli yayin
# =========================================================================
# Model: sonuc STATIK (sunucu yok), kosmak isteyen ziyaretci KENDI Colab
# kotasinda kosar. Buradaki denetimler iki seyi koruyor:
#   1) olu ya da YANLIS YERE giden bir baglanti yayinlanmasin,
#   2) butonun isaret ettigi notebook ile butonun deposu AYNI olsun.
print("\n== Colab seridi ==")
import importlib.util as _iu  # noqa: E402

_spec7 = _iu.spec_from_file_location("y7", SRC / "07_yayinla.py")
y7 = _iu.module_from_spec(_spec7)
_spec7.loader.exec_module(y7)

# --- KOSUM PLATFORMU (kusur, 25 Aralik 2026) -------------------------------
# Kunyedeki "Koşum platformu" alani, asama 0'in ozeti yoksa SAYFAYI
# URETEN makinenin adini yaziyordu (`or config.platform_adi()`).
# Yayindaki bes ornek sayfanin hepsinde "WSL2" yaziyordu; oysa o makine
# yalnizca sayfayi uretmisti. Artik deger yalnizca kosumun kendi
# ozetlerinden geliyor.
print("\n== kunye: kosum platformu kosumun kendisinden ==")
ko("yayin makinesine DUSULMUYOR (kaynak kodda `or platform_adi()` yok)",
   's0.get("platform") or config.platform_adi()'
   not in (SRC / "07_yayinla.py").read_text(encoding="utf-8"))


class _SahteC:
    """Yalnizca read_summary veren sahte `common`."""

    def __init__(self, ozetler):
        self._o = ozetler

    def read_summary(self, asama):
        return self._o.get(asama, {})


_bos = y7._kosum_platformu(_SahteC({}), {})
ko("hicbir ozet yoksa hicbir sey uydurulmuyor", _bos == (None, None, None),
   str(_bos))
_s0 = y7._kosum_platformu(_SahteC({}), {"platform": "Colab",
                                        "_timestamp": "2026-12-20 10:00:00"})
ko("asama 0 varsa ondan okunuyor",
   _s0 == ("Colab", "2026-12-20 10:00:00", "aşama 0 özeti"), str(_s0))
_s4 = y7._kosum_platformu(
    _SahteC({"04_docking": {"_timestamp": "2026-12-23 04:12:04",
                            "_versions": {"platform": "Linux-6.6-WSL2"}}}), {})
ko("asama 0 yoksa asama 4'un kaydindan okunuyor",
   _s4 == ("Linux-6.6-WSL2", "2026-12-23 04:12:04",
           "aşama 4 (yerleştirme) özeti"), str(_s4))
# Sira onemli: asama 0'in okunakli adi ("Colab") digerlerini yenmeli.
_sira = y7._kosum_platformu(
    _SahteC({"04_docking": {"_versions": {"platform": "Linux-6.6-WSL2"}}}),
    {"platform": "Colab"})
ko("asama 0 digerlerinden once geliyor", _sira[0] == "Colab", str(_sira))
# Kunye blogu: bos birakmiyor, sebebini yaziyor (kusur 35 ailesi).
_temel = {"hedef": "X", "gnina_kullanildi": False, "ligand_kaynagi": "CMNPD"}
_kb = y7.kunye_blogu({**_temel, "platform": None, "platform_kaynagi": None,
                      "kosum_tarihi": None, "yayin_platformu": "WSL2"})
ko("platform bilinmiyorsa SEBEBI yaziyor",
   "bilinmiyor" in _kb and "aşama özetlerinde yazmıyor" in _kb)
ko("ureten makine AYRI satirda", "Sayfayı üreten makine" in _kb
   and "WSL2" in _kb)
_kb2 = y7.kunye_blogu({**_temel, "platform": "Colab",
                       "platform_kaynagi": "aşama 0 özeti",
                       "kosum_tarihi": "2026-12-20 10:00:00",
                       "yayin_platformu": "WSL2"})
ko("platform biliniyorsa NEREDEN okundugu da yaziyor",
   "Colab — kaynak: aşama 0 özeti" in _kb2)
# KOSUM tarihi, sayfanin uretim tarihinden AYRI bir satir.
ko("kosum tarihi ayri satirda ve saatin ne oldugu yaziyor",
   "Koşum tarihi" in _kb2 and "2026-12-20 10:00:00" in _kb2
   and "yerel saati" in _kb2)
ko("kosum tarihi bilinmiyorsa satir KONMUYOR (uydurulmuyor)",
   "Koşum tarihi" not in _kb)
# Kosum tarihi ile URETIM tarihi karismasin.
_y7_kaynak = (SRC / "07_yayinla.py").read_text(encoding="utf-8")
ko("alt baslikta tarihin ne oldugu yaziyor (uretim)",
   "sayfa üretimi {kunye['tarih']}" in _y7_kaynak)

# --- YERLESTIRME ZAMAN SINIRI (A7, 25 Aralik 2026) -------------------------
# Siniri asan ligand yerlestirilmeden atiliyor ve asama 5-6'ya girmiyor.
# Defterde sebebiyle duruyordu ama KUNYEDE hic yazmiyordu: "Yerlestirilen
# 20" satirini goren kisi hepsinin yerlestirildigini saniyordu.
print("\n== kunye: yerlestirme zaman siniri ==")
_zam = y7.zaman_asimi_metni
ko("asan ligand varsa SAYIYLA ve KIMLIKLE yaziyor",
   "1 ligand aştı" in (_zam({"vina_zaman_siniri_s": 600, "zaman_asimi_n": 1,
                             "zaman_asimi_idler": ["CMNPD15870"]}) or "")
   and "CMNPD15870" in (_zam({"vina_zaman_siniri_s": 600, "zaman_asimi_n": 1,
                              "zaman_asimi_idler": ["CMNPD15870"]}) or ""))
ko("asan yoksa bu da YAZILIYOR (bos birakilmiyor)",
   _zam({"vina_zaman_siniri_s": 600, "zaman_asimi_n": 0,
         "zaman_asimi_idler": []}) == "ligand başına 600 s — aşan ligand yok")
# A63'un dersi: kosumun kaydinda olmayan bir sayiyi KOSUMUN sayisi gibi
# gostermek yanlistir. Sinir kayitli degilse bu acikca yaziliyor.
_eski = _zam({"vina_zaman_siniri_s": None, "zaman_asimi_n": 1,
              "zaman_asimi_idler": ["X"]}) or ""
ko("sinir kayitli degilse bugunku varsayilan OYLE oldugu soylenerek yaziliyor",
   "bu koşumun kaydında yazmıyor" in _eski and "varsayılan" in _eski)
ko("hicbir kayit yoksa satir KONMUYOR",
   _zam({"vina_zaman_siniri_s": None, "zaman_asimi_n": None}) is None)
ko("kunyede 'Yerleştirme zaman sınırı' satiri var",
   "Yerleştirme zaman sınırı" in (SRC / "07_yayinla.py").read_text(encoding="utf-8"))
# Asama 4 kullandigi siniri KAYDETMELI, yoksa yayin onu bilemez.
ko("asama 4 kullandigi siniri ozetine yaziyor",
   'maliyet["vina_timeout_s"] = int(vina_sinir)'
   in (SRC / "04_docking.py").read_text(encoding="utf-8"))

# --- BAYAT DEFTER (A7 olcumu sirasinda bulunan kusur, 25 Aralik 2026) ----
# Defter yerlestirme sonuclarindan once yazilmissa onceki bir denemeyi
# anlatir. EGFR sayfasinda tam bu oldu: tablo "21 yerlestirildi" derken
# defter "4'u zaman asimindan dustu, 16 aday yerlestirilmedi" diyordu.
print("\n== bayat defter ==")
_y7 = (SRC / "07_yayinla.py").read_text(encoding="utf-8")
ko("defterin yasi yerlestirme sonuclariyla KARSILASTIRILIYOR",
   "docking_results.csv" in _y7 and "st_mtime <" in _y7)
ko("bayat defter yeniden uretiliyor (var diye atlanmiyor)",
   "if yol.exists() and not bayat:" in _y7)
ko("yeniden uretilemezse sayfa BAYAT oldugunu yaziyor",
   'uretim_notu.startswith("BAYAT")' in _y7
   and "yerleştirme sonuçlarından" in _y7)
ko("yeniden uretildiyse SEBEBI kayitta yaziyor",
   "yerlestirme sonuclarindan ESKIYDI, yeniden uretildi" in _y7)

# --- "RAPORA GIRMEDI" IKI AYRI SEY DEMEKTI (25 Aralik 2026) -------------
# Defter top10_lead_candidates.csv ile karsilastiriyor, ama sayfanin
# siralama tablosunda yerlestirilen BUTUN ligandlar duruyor. Eski ozet
# cumlesi, okuyanin tabloda GORDUGU molekul icin "rapora girmedi" diyordu.
print("\n== defter ozeti: yerlestirilen vs ilk-10 ==")
ko("ozet cumlesi 'ilk-10 kisa listesi' ayrimini yapiyor",
   "ilk-10 kısa listesine girdi" in _y7 and "hiç yerleştirilmedi" in _y7)
ko("yerlestirilen sayisi tamam + raporda_yok olarak hesaplaniyor",
   "n_yerles = n_tamam + n_raporda_yok" in _y7)
ko("ozet, pozitif kontrolun defterde olmadigini soyluyor",
   "pozitif kontrol kütüphaneye dahil değildir" in _y7)
ko("durum aciklamasi da tabloda DURDUGUNU soyluyor",
   "sonuç tablosunda yer alıyor, ama ilk-10 kısa"
   in (SRC / "ligand_defteri.py").read_text(encoding="utf-8"))

# --- DAMGASIZ ASAMA OZETI (25 Aralik 2026) ------------------------------
# write_summary her ozete _stage/_timestamp basar. Damgasiz dosya boru
# hattinin yazdigi ozet degildir: yayindaki EGFR sayfasi, uc satirlik elle
# yazilmis bir asama 3 ozetinden "Taranan molekul 1204 / Aday secimi 120"
# yaziyordu -- o kosum 200 ligandla kosmustu.
print("\n== damgasiz asama ozeti ==")
ko("damgasiz ozetler toplaniyor", 'if oz and not oz.get("_stage")' in _y7)
ko("kunyede 'Damgasız aşama özeti' satiri var",
   "Damgasız aşama özeti" in _y7)
ko("metin dosyalarin damgasiz oldugunu ACIKCA soyluyor",
   "_stage/_timestamp" in _y7 and "bu koşumu anlatmayabilir" in _y7)
ko("damga varsa satir KONMUYOR (bos deger)",
   "if damgasiz else None" in _y7)

# --- Y4: metal uyarisi SAYFADA (25 Aralik 2026) --------------------------
print("\n== sayfada metal koordinasyonu uyarisi ==")
ko("yontem satirlari metal uyarisini basiyor",
   'if k.get("metal_uyarisi"):' in _y7)
ko("kunye metal uyarisini hedeften okuyor",
   "H.metal_uyarisi(H.korunan_metaller(config.HEDEF))" in _y7)
ko("metin asama 7'de IKINCI kez yazilmamis",
   "MODELLENMİYOR: Vina" not in _y7)

# --- depo adi cozumleme sirasi
d, nereden = y7.colab_depo_coz("kullanici/depo")
ko("--colab-depo once gelir", (d, nereden) == ("kullanici/depo", "--colab-depo"),
   f"{d} / {nereden}")
d, _ = y7.colab_depo_coz("https://github.com/kullanici/depo.git")
ko("tam URL verilse de kullanici/depo'ya iniyor", d == "kullanici/depo", str(d))
d, _ = y7.colab_depo_coz("kullanici/depo/")
ko("sondaki egik cizgi kirpiliyor", d == "kullanici/depo", str(d))
for kotu in ("depo", "kullanici/depo?x=1", "kullanici/../gizli",
             'kullanici/de"po', "kullanici/depo adi", "/depo"):
    try:
        y7.colab_depo_coz(kotu)
        ko(f"gecersiz depo reddedildi: {kotu!r}", False, "kabul edildi")
    except ValueError:
        ko(f"gecersiz depo reddedildi: {kotu!r}", True)
# Depo cozulemeyince None donmeli (git deposu olmayan gecici kok)
d, nereden = y7.colab_depo_coz(None, kok=KOK)
ko("git deposu olmayan kokte depo cozulemiyor", d is None, f"{d} / {nereden}")

# --- baglanti bicimi
# Bicim denetimi SABIT bir yolla yapiliyor (adres kalibi degismesin diye),
# gercek kosumla karsilastirilan baglanti ise config'ten geliyor: siteden
# acilan defter degistiginde testin iki yerde elle guncellenmesi gerekmesin.
ko("Colab URL'si beklenen bicimde",
   y7.colab_baglantisi("kullanici/depo", "main", "notebooks/X.ipynb")
   == ("https://colab.research.google.com/github/kullanici/depo/"
       "blob/main/notebooks/X.ipynb"))
baglanti = y7.colab_baglantisi("kullanici/depo", "main", config.COLAB_NOTEBOOK)
for dal, nb in (("..", "notebooks/x.ipynb"), ("main", "../gizli.ipynb"),
                ("main", "notebooks/x.py"), ("ma in", "notebooks/x.ipynb")):
    try:
        y7.colab_baglantisi("kullanici/depo", dal, nb)
        ko(f"gecersiz dal/notebook reddedildi: {dal!r} {nb!r}", False,
           "kabul edildi")
    except ValueError:
        ko(f"gecersiz dal/notebook reddedildi: {dal!r} {nb!r}", True)
ko("baglanti yoksa serit BOS string", y7.colab_blogu(None) == "")
# A56: seridin ANA dugmesi artik sitenin kendi sayfasina gidiyor, dogrudan
# Colab'a degil. Defter baglantisi ikincil olarak duruyor.
_serit = y7.colab_blogu(baglanti)
ko("serit ANA dugmesi hesapla.html'e gidiyor",
   'href="../hesapla.html"' in _serit, _serit[:120])
ko("serit defter baglantisini da tasiyor", baglanti in _serit)
# DENENME DURUMU SERITTE YAZMIYOR (24 Aralik 2026). Eski hali "bu yol
# henuz uctan uca denenmedi" diyordu; yol o gun bastan sona kostu, yani
# cumle yanlis oldu ve bu sayfalar yeniden uretilmedigi icin yanlis hali
# yayina cikmamisti. Olcum tek yerde (hesapla.html) duruyor; serit oraya
# goturuyor. Bu denetim cumlenin GERI GELMESINI engelliyor.
ko("serit ESKIMEYE ACIK bir denenme iddiasi tasimiyor",
   "denenmedi" not in _serit and "ÖNİZLEME" not in _serit, _serit[:200])
ko("durumun yazdigi sayfa seritten ERISILEBILIR",
   'href="../hesapla.html"' in _serit)

# --- gercek kosum: serit sayfaya girdi mi
# KUSUR (19 Aralik 2026, Arat'in Colab'inda patladi): asama 7 depo adini
# KAYNAK AGACINDAKI deftere yaziyor. Bu test onu sahte bir depo adiyla
# ("baska/depo") kosturuyordu; defter bozulmus hali ile depoya commit'lendi
# ve siteden Colab'i acan herkes HTTP 404 aldi. Test kendi cop'unu
# temizlemiyordu. Artik dokunulan defterlerin ILK hali saklaniyor ve her
# yayin denemesinden sonra geri yaziliyor.
_DEFTERLER = {y: y.read_bytes()
              for y in (SRC.parent / "notebooks").glob("*.ipynb")}


def _defterleri_geri_al():
    for y, ham in _DEFTERLER.items():
        # A45 (23 Aralik 2026) BU SATIRI SIKILASTIRDI. Eskiden burada
        # `if y.exists() and ...` vardi: dosya YOKSA geri konmuyordu,
        # cunku asagidaki bir bolum defteri bilerek kenara tasiyordu. O
        # istisna, defteri gercekten kaybettigimiz gece kapimizi acik
        # birakan seydi. Artik hicbir test gercek defteri kaldirmiyor,
        # yani "dosya yok" demek "bir sey ters gitti" demek: geri koy.
        if not y.exists():
            y.parent.mkdir(parents=True, exist_ok=True)
            y.write_bytes(ham)
        elif y.read_bytes() != ham:
            y.write_bytes(ham)


def _yayinla(*bayraklar, ortam=None):
    cevre = dict(os.environ, GBM_ROOT=str(KOK), GBM_GNINA="0")
    cevre.pop("GBM_COLAB_DEPO", None)
    cevre.update(ortam or {})
    try:
        return subprocess.run(
            [sys.executable, "-I", str(SRC / "07_yayinla.py"), *bayraklar],
            capture_output=True, text=True, errors="replace",   # A60
            env=cevre, cwd=str(SRC))
    finally:
        _defterleri_geri_al()


rk = _yayinla("--colab-depo", "kullanici/depo")
ko("serit ile 07_yayinla rc=0", rk.returncode == 0,
   (rk.stdout[-500:] + rk.stderr[-500:]))
hk = dil_izsiz(idx.read_text(encoding="utf-8"))
ko("serit sayfada", 'class="kolab"' in hk)
ko("serit dogru URL'yi tasiyor", f'href="{baglanti}"' in hk,
   str(re.findall(r'href="https://colab[^"]*"', hk))[:160])
# Serit BASLIGIN USTUNDE olmali ama ince kalmali: ziyaretcinin %95'i sonuca
# bakmaya geliyor, tablo ilk ekrandan dusmesin.
ko("serit <h1>'den ONCE geliyor",
   hk.index('class="kolab"') < hk.index("<h1>"))
ko("seritte 'kendi kotanla' uyarisi var", "kendi ücretsiz kotanla" in hk)
ko("serit yeni sekmede aciliyor (noopener)",
   'rel="noopener noreferrer"' in hk)
ko("dis rozet gorseli YOK (ziyaretci IP'si Google'a gitmiyor)",
   "colab-badge" not in hk and "githubusercontent" not in hk)
ko("tekrarlanabilirlik maddesi yontem listesine eklendi",
   "Tekrarlanabilirlik" in hk)
oz7 = json.loads((config.LOG_DIR / "07_yayinla_summary.json").read_text(
    encoding="utf-8"))
ko("ozet colab_repo yaziyor", oz7.get("colab_repo") == "kullanici/depo",
   str(oz7.get("colab_repo")))
ko("ozet colab_url yaziyor",
   str(oz7.get("colab_url", "")).endswith(Path(config.COLAB_NOTEBOOK).name),
   str(oz7.get("colab_url")))
ko("veri.json kunyesinde baglanti var",
   json.loads(vj.read_text(encoding="utf-8"))["kunye"]["colab_baglanti"]
   == baglanti)

# --- ortam degiskeni yolu (run_all / arayuz bu yoldan gecer)
rk2 = _yayinla(ortam={"GBM_COLAB_DEPO": "baska/depo"})
ko("GBM_COLAB_DEPO ile de serit eklendi",
   rk2.returncode == 0 and "baska/depo" in idx.read_text(encoding="utf-8"),
   (rk2.stdout[-300:]))

# --- depo yoksa OLU BAGLANTI yayinlanmasin
rk3 = _yayinla()
h3 = idx.read_text(encoding="utf-8")
ko("depo yoksa serit EKLENMEDI", 'class="kolab"' not in h3)
ko("depo yoksa sayfada yer tutucu kalmadi",
   not re.search(r"__[A-Z]+__", h3), str(re.findall(r"__[A-Z]+__", h3))[:80])
ko("depo yoksa konsol nasil verilecegini yaziyor",
   "--colab-depo" in (rk3.stdout + rk3.stderr))
ko("depo yoksa bu bir DENETIM hatasi olarak gorunuyor",
   "EKLENMEDI" in (rk3.stdout + rk3.stderr))

# --- --colab-yok
rk4 = _yayinla("--colab-yok", "--colab-depo", "kullanici/depo")
ko("--colab-yok seridi kapatiyor",
   'class="kolab"' not in idx.read_text(encoding="utf-8"))

# --- notebook'un deposu buton ile AYNI yere isaret etmeli
nb_dizin = KOK / "notebooks"
nb_dizin.mkdir(parents=True, exist_ok=True)
# Hangi defterin guncellendigi config'ten gelir; ad sabitlenirse
# defter degistiginde test yanlis dosyaya bakar.
nb = nb_dizin / Path(config.COLAB_NOTEBOOK).name
nb.write_text(json.dumps({
    "cells": [{"cell_type": "code", "execution_count": None, "metadata": {},
               "outputs": [],
               "source": ['DEPO = "KULLANICI/DEPO"   # aciklama\n',
                          'DAL = "main"\n', "print(DEPO)"]}],
    "metadata": {}, "nbformat": 4, "nbformat_minor": 0,
}, ensure_ascii=False), encoding="utf-8")
rk5 = _yayinla("--colab-depo", "kullanici/depo")
nb_belge = json.loads(nb.read_text(encoding="utf-8"))
nb_satirlar = [s for h in nb_belge["cells"] for s in h["source"]]
ko("notebook'un DEPO satiri butonla ayni depoyu gosteriyor",
   any(s.startswith('DEPO = "kullanici/depo"') for s in nb_satirlar),
   str(nb_satirlar[:1]))
ko("satir sonundaki aciklama korundu",
   any("# aciklama" in s for s in nb_satirlar), str(nb_satirlar[:1]))
ko("diger satirlara dokunulmadi", 'DAL = "main"\n' in nb_satirlar)
ko("notebook hala gecerli JSON ve 1 hucre", len(nb_belge["cells"]) == 1)
ko("notebook guncellemesi konsolda bildirildi",
   "notebook deposu guncellendi" in (rk5.stdout + rk5.stderr),
   (rk5.stdout[-200:]))
# Ikinci kosum ayni degerle: degisiklik yok, tekrar yazilmamali
rk6 = _yayinla("--colab-depo", "kullanici/depo")
ko("ayni depoyla ikinci kosum notebook'u tekrar yazmiyor",
   "notebook deposu guncellendi" not in (rk6.stdout + rk6.stderr))
# Notebook yoksa serit yine yayinlanir ama UYARI verir.
#
# KUSUR 43 (A45, 23 Aralik 2026) BURADAYDI: bu denetim eskiden DEPODAKI
# GERCEK notebooks/BASLA.ipynb dosyasini shutil.move ile kenara tasiyip
# `finally` ile geri koyuyordu. O pencere acikken kosum yarida kalirsa --
# ya da ayni calisma agacinda IKI test paketi birden kosarsa -- dosya geri
# gelmiyordu. 23 Aralik gecesi tam bu oldu: iki Claude oturumu ayni anda
# tam paketi kosturdu, BASLA.ipynb depodan kayboldu, iki suit dustu ve
# iki oturum da silmeyi otekine atfetti. Icerik git'te durdugu icin veri
# kaybi olmadi; kaybolan guvendi.
#
# DOGRU YOL: hicbir test gercek calisma agacina dokunmaz. Artik asama 7'ye
# ONKO_COLAB_NOTEBOOK ile VAR OLMAYAN gecici bir yol veriyoruz; "dosya
# yok" dali boylece depoya hic dokunmadan sinanmis oluyor.
nb.unlink()
# GORELI yol olmak ZORUNDA: bu deger GitHub adresine giriyor ve
# colab_baglantisi() mutlak yolu hakli olarak reddediyor (denendi).
# Depoda BOYLE bir dosya yok; "defter yok" dali boylece gercek
# dosyaya hic dokunmadan kosuyor.
_yok_yol = "notebooks/BU_DEFTER_YOK_TEST.ipynb"
rk7 = _yayinla("--colab-depo", "kullanici/depo",
               ortam={"ONKO_COLAB_NOTEBOOK": _yok_yol})
ko("notebook yoksa UYARI veriliyor",
   "BULUNAMADI" in (rk7.stdout + rk7.stderr), (rk7.stdout[-300:]))
ko("notebook yoksa serit yine yayinlaniyor (404'u gormek icin)",
   'class="kolab"' in idx.read_text(encoding="utf-8"))
ko("A45: bu denetim depodaki gercek defteri YERINDE birakti",
   (SRC.parent / "notebooks" / "BASLA.ipynb").exists())
# Kusur geri gelmesin: kaynakta gercek agaci tasiyan cagri KALMAMALI.
#
# NEDEN DUZ METIN ARAMASI DEGIL: bu projede ayni tuzaga iki kez dusuldu
# (kusur 16, 11 Aralik). "shutil.move gecmiyor" diye metin arayan bir
# denetim, ARAMA SATIRININ KENDISINDEKI kelimeye carpip hep kaliyor.
# AST yalniz GERCEK cagrilara bakar; yorumlar ve dizgeler sayilmaz.
_agac = ast.parse(Path(__file__).read_text(encoding="utf-8"))
_tasima_cagrilari = []
for _d in ast.walk(_agac):
    if not isinstance(_d, ast.Call):
        continue
    _f = _d.func
    _ad = (f"{getattr(_f.value, 'id', '')}.{_f.attr}"
           if isinstance(_f, ast.Attribute) else getattr(_f, "id", ""))
    if _ad.endswith(("shutil.move", "_sh.move", "os.replace", "os.rename")):
        _tasima_cagrilari.append(_ad)
ko("A45: testler gercek defteri tasimiyor (AST ile olculdu)",
   not _tasima_cagrilari, str(_tasima_cagrilari))

# A60: bu dosyadaki HER alt surec okumasi `errors=` tasimali. Metin aramasi
# degil AST: yorumdaki ornek kod denetime carpmasin (kusur 16'nin dersi).
_srun_sayisi = 0
_kati_okuma = []
for _d in ast.walk(_agac):
    if not isinstance(_d, ast.Call):
        continue
    _f = _d.func
    _ad = (f"{getattr(_f.value, 'id', '')}.{_f.attr}"
           if isinstance(_f, ast.Attribute) else getattr(_f, "id", ""))
    if not _ad.endswith("subprocess.run"):
        continue
    _srun_sayisi += 1
    _anahtarlar = {k.arg for k in _d.keywords}
    if "text" in _anahtarlar and "errors" not in _anahtarlar:
        _kati_okuma.append(_d.lineno)
# Bos tarama sahte basari olmasin: cagrilar gercekten bulunmus olmali.
ko("A60: AST gercekten subprocess.run cagrilarini buldu",
   _srun_sayisi >= 4, f"bulunan: {_srun_sayisi}")
ko("A60: alt surec okumalari errors='replace' tasiyor (-X utf8 cokmesin)",
   not _kati_okuma, f"eksik satirlar: {_kati_okuma}")

# --- teslimdeki gercek notebook saglam mi
print("\n== ziyaretci notebook'u ==")
# ILERI DUZEY defter: siteden acilan defter artik BASLA.ipynb (asagida
# ayri olcumleri var), ama bu defter teslimde durmaya ve calismaya
# devam ediyor -- asama asama ilerlemek isteyen onu kullaniyor.
gercek_nb = SRC.parent / "notebooks" / "KENDI_MOLEKULUNU_DENE.ipynb"
ko("notebook teslimde var", gercek_nb.exists(), str(gercek_nb))
if gercek_nb.exists():
    import ast  # noqa: E402
    belge_nb = json.loads(gercek_nb.read_text(encoding="utf-8"))
    kod_hucreler = [h for h in belge_nb["cells"] if h["cell_type"] == "code"]
    ko("notebook gecerli ipynb (nbformat 4)", belge_nb.get("nbformat") == 4)
    ko("kod hucresi var", len(kod_hucreler) >= 5, str(len(kod_hucreler)))
    hatali = []
    for i, h in enumerate(kod_hucreler):
        try:
            ast.parse("".join(h["source"]))
        except SyntaxError as e:
            hatali.append(f"hucre{i}:{e.lineno}:{e.msg}")
    ko("tum kod hucreleri ayristirilabiliyor", not hatali, str(hatali)[:200])
    tum = "".join("".join(h["source"]) for h in belge_nb["cells"])
    ko("DEPO satiri AŞAMA 7'nin aradigi bicimde",
       any(s.startswith(config.COLAB_NOTEBOOK_ANAHTAR)
           for h in kod_hucreler for s in h["source"]))
    ko("notebook kendi kotasini kullandigini yaziyor", "kotan" in tum)
    ko("notebook hesaplamali tahmin uyarisi veriyor",
       "hesaplamalı tahmin" in tum.lower())
    ko("notebook Drive'a baglanmiyor",
       "drive.mount" not in tum and "google.colab import drive" not in tum)
    ko("notebook en az 5 molekul sarti koyuyor", "en az 5" in tum)
    ko("notebook redocking dogrulamasini anlatiyor", "redocking" in tum.lower())
    ko("notebook kendi sayfasini uretirken serit istemiyor",
       "--colab-yok" in tum)

    # Notebook Colab'da kosar, burada KOSTURULAMAZ. Kosturulamayan bir betigin
    # en sessiz bozulma bicimi: bir asamanin bayragini yeniden adlandirmak.
    # O yuzden notebook'un cagirdigi her bayrak, ilgili asamanin argparse
    # tanimlarinda GERCEKTEN var mi diye bakiliyor.
    cagrilar = re.findall(r"kos\(\s*'(\d\d_[a-z_]+\.py)'((?:[^)]|\n)*?)\)", tum)
    ko("notebook asama cagrilari bulundu", len(cagrilar) >= 7,
       str([c[0] for c in cagrilar]))
    eksik_bayrak = []
    for betik, kuyruk in cagrilar:
        kaynak_yolu = SRC / betik
        if not kaynak_yolu.exists():
            eksik_bayrak.append(f"{betik}: asama dosyasi YOK")
            continue
        metin = kaynak_yolu.read_text(encoding="utf-8")
        for bayrak in re.findall(r"'(--[a-z][a-z0-9-]*)'", kuyruk):
            if f'"{bayrak}"' not in metin and f"'{bayrak}'" not in metin:
                eksik_bayrak.append(f"{betik} {bayrak}")
    ko("notebook'un kullandigi tum bayraklar asamalarda var",
       not eksik_bayrak, str(eksik_bayrak))
    # Degisken uzerinden gecen bayraklar (hizli / bes listeleri) de ayni
    # sekilde gercek olmali.
    for bayrak, betik in (("--smoke", "03_dl_screening.py"),
                          ("--skip-gnina", "05_rescoring.py"),
                          ("--input-file", "01_data_prep.py"),
                          ("--top-n", "03_dl_screening.py"),
                          ("--install-deps", "00_setup.py"),
                          ("--gnina-yok", "00_setup.py")):
        ko(f"{betik} {bayrak} bayragini taniyor",
           f'"{bayrak}"' in (SRC / betik).read_text(encoding="utf-8"))
        ko(f"notebook {bayrak} bayragini kullaniyor", f"'{bayrak}'" in tum)

# ------------------- SITEDEN ACILAN DEFTER (BASLA.ipynb) -------------
# A38: kullanicinin gordugu ilk sey bu defter. Sozu su: TEK hucre, hicbir
# yere kod yapistirmak yok, Drive sorulmuyor. Defter Colab'da kosar, burada
# KOSTURULAMAZ; o yuzden sozun kendisi olculuyor.
print("\n== siteden acilan defter ==")
_basla = SRC.parent / config.COLAB_NOTEBOOK
ko("config'teki defter teslimde var", _basla.exists(), config.COLAB_NOTEBOOK)
if _basla.exists():
    import ast as _ast  # noqa: E402
    _b = json.loads(_basla.read_text(encoding="utf-8"))
    _kod = [h for h in _b["cells"] if h["cell_type"] == "code"]
    _tum = "".join("".join(h["source"]) for h in _b["cells"])
    _kodmetni = "".join("".join(h["source"]) for h in _kod)
    ko("gecerli ipynb (nbformat 4)", _b.get("nbformat") == 4)
    # TEK hucre sarti A38'in birinci maddesi: "hangi hucreyi calistirayim"
    # sorusu bir daha dogmasin diye.
    ko("TEK kod hucresi var", len(_kod) == 1, f"{len(_kod)} hucre")
    _hata = ""
    try:
        _ast.parse(_kodmetni)
    except SyntaxError as e:
        _hata = f"{e.lineno}: {e.msg}"
    ko("kod hucresi ayristirilabiliyor", not _hata, _hata)
    ko("DEPO satiri AŞAMA 7'nin aradigi bicimde",
       any(s.startswith(config.COLAB_NOTEBOOK_ANAHTAR)
           for h in _kod for s in h["source"]))
    # A56 (23 Aralik 2026, Arat'in karari): ANA YOL artik site + kullanicinin
    # kendi Colab'i. Bu defter eskiden BASLAT.py'yi cagirip Gradio arayuzunu
    # gradio.live tuneliyle aciyordu; Arat "Gradio arayuzu tamamen kalksin"
    # dedi. Defter simdi ISCI: sitede birakilan sifreli isi alip kosturuyor.
    # "Is tek yerde" sarti DEGISMEDI, yeri degisti: src/is_isci.py.
    ko("defter isciyi cagiriyor (is tek yerde)", "is_isci.py" in _kodmetni)
    ko("defter GRADIO ACMIYOR (A56: ana yol site)",
       "gradio" not in _kodmetni.lower() and "share=True" not in _kodmetni)
    ko("defter eslestirme dizesini GIZLI kutuda soruyor (anahtar deftere "
       "kaydedilmesin)", "getpass" in _kodmetni)

# --- TESLIM EDILEN DEFTERLERDE GERCEK DEPO ADI YAZIYOR MU? --------------
# KUSUR (19 Aralik 2026): depoda duran defterlerde "baska/depo" yaziyordu
# (testin birakip gittigi deger). Defteri GitHub'dan acan ziyaretci icin
# AŞAMA 7 hic kosmaz: dosyada NE YAZIYORSA o kullanilir. Sonuc, daha ilk
# hucrede HTTP 404 -- ve kod hatasiz oldugu icin baska hicbir test bunu
# gormuyordu. Bu bolum, yer tutucu bir adin bir daha teslim edilmesini
# engelliyor.
print("\n== teslim edilen defterlerde depo adi ==")
_yer_tutucular = ("baska/depo", "KULLANICI/DEPO", "kullanici/depo",
                  "ornek/depo", "user/repo")
ko("config gercek depo adini biliyor",
   "/" in getattr(config, "COLAB_DEPO_VARSAYILAN", ""),
   getattr(config, "COLAB_DEPO_VARSAYILAN", "(yok)"))
for _ad in sorted((SRC.parent / "notebooks").glob("*.ipynb")):
    _metin = _ad.read_text(encoding="utf-8")
    _satirlar = [s.strip() for s in _metin.splitlines()
                 if config.COLAB_NOTEBOOK_ANAHTAR in s]
    if not _satirlar:
        continue           # o defterde depo adi gecmiyor, sorun degil
    # Yalnizca ATAMA satirlarina bakiyoruz: hata mesajinin icindeki
    # "ornek: DEPO = ..." metni mesru, onu yer tutucu sanmayalim.
    # .ipynb bir JSON: satirlar tirnak icinde durur, once onu soyuyoruz.
    _atama = [s.lstrip('" ') for s in _satirlar
              if s.lstrip('" ').startswith(config.COLAB_NOTEBOOK_ANAHTAR)]
    _kotu = [y for y in _yer_tutucular
             if any(y in s for s in _atama)]
    ko(f"{_ad.name}: yer tutucu depo adi YOK", not _kotu, str(_kotu))
    ko(f"{_ad.name}: gercek depo adi yazili",
       any(config.COLAB_DEPO_VARSAYILAN in s for s in _atama),
       str(_atama)[:140])

# --- 404'u internet sorunundan AYIRIYOR MU? -----------------------------
# Ilk hatada kullaniciya "birkac dakika sonra tekrar dene" deniyordu; depo
# adi yanlis oldugu icin tekrar denemek hicbir zaman ise yaramayacakti.
if _basla.exists():
    # A56 (23 Aralik 2026): DEFTERIN ISI DEGISTI, bu yuzden sozu de
    # degisti ve asagidaki denetimler BILEREK yeniden yazildi.
    #   ESKI: defter BASLAT.py'yi urllib ile indirip Gradio arayuzunu
    #   gradio.live tuneliyle aciyordu; "sonuclarimi_kaydet" kutusu ve
    #   "--kalici" kipi vardi.
    #   YENI: defter ISCI. Kodu `git clone` ile GitHub'dan aliyor, sitede
    #   birakilan sifreli isi aliyor, kullanicinin kendi Colab'inda
    #   kosturuyor. Drive'a dokunma YOLU BILE yok.
    ko("kod GitHub'dan KLONLANIYOR (isle kod gelmez)",
       "git" in _kodmetni and "clone" in _kodmetni)
    ko("klonlama basarisiz olursa ne yapmali yaziyor",
       "Depo adi ve dal dogru mu" in _kodmetni)
    ko("isci cagriliyor (arayuz DEGIL)",
       "is_isci.py" in _kodmetni and "--arayuz" not in _kodmetni)
    ko("GRADIO ACILMIYOR",
       "gradio" not in _kodmetni.lower() and "share=True" not in _kodmetni)
    # Drive'a dokunulmuyor: artik bir kutu bile yok, baglanma YOLU yok.
    ko("defter Drive baglamiyor (yol bile yok)",
       "drive.mount" not in _kodmetni
       and "google.colab" not in _kodmetni)
    ko("eslestirme dizesi GIZLI kutuda soruluyor", "getpass" in _kodmetni)
    ko("anahtar ekrana basilmiyor (komutta yildizlaniyor)",
       '"***"' in _kodmetni or "'***'" in _kodmetni)
    # Oturum kapanmasinin BEDELI defterde yaziyor.
    ko("oturum kapanirsa isin yarida kalacagi yaziyor",
       "YARIDA" in _tum or "yarıda" in _tum)
    ko("buradaki kopyanin silinecegi yaziyor", "silinir" in _tum.lower())
    ko("yapistirilacak kod olmadigi yaziyor",
       "yapıştırman gerekmiyor" in _tum or "yapistirman gerekmiyor" in _tum)
    ko("ileri duzey defterlere yol gosteriliyor",
       "KENDI_MOLEKULUNU_DENE" in _tum and "OnkoSilico_Colab" in _tum)
    ko("hucre durdurulursa isin durdugu yaziyor",
       "durdurursan" in _tum)
    # DURUSTLUK: bu yol gercek ortamda hic denenmedi, defter bunu saklamiyor.
    ko("uctan uca denenmedigi defterde yaziyor", "denenmedi" in _tum)

# ------------------- 07: notebook guncellemesi SATIR SONUNU KORUYOR
print("\n== 07_yayinla: notebook yazilirken satir sonu korunuyor ==")
# KUSUR (11 Aralik 2026): colab_notebook_guncelle read_text + write_text
# kullaniyordu. read_text CRLF'i \n'e cevirir, write_text da PLATFORMUN
# varsayilanini yazar. Windows'ta gidip geliyordu, hic belli olmuyordu;
# LINUX'ta (CI) depoda CRLF duran notebook'u butunuyle LF'ye ceviriyordu --
# 460 satirlik sahte diff. CI'nin ilk kosusunda yakalandi.
# Bu test HER IKI platformda ayni sonucu vermeli; onun icin var.
_nb_dizin = KOK / "nb_satir_sonu"
_nb_dizin.mkdir(parents=True, exist_ok=True)


def _nb_yaz(yol, satir_sonu):
    belge = {"cells": [{"cell_type": "code", "source": [
        'DEPO = "eski/depo"  # degistirilecek\n', 'DAL = "main"\n']}],
        "metadata": {}, "nbformat": 4, "nbformat_minor": 5}
    metin = json.dumps(belge, ensure_ascii=False, indent=1) + "\n"
    yol.write_bytes(metin.replace("\n", satir_sonu).encode("utf-8"))


def _satir_sonu_say(yol):
    b = yol.read_bytes()
    crlf = b.count(b"\r\n")
    return crlf, b.count(b"\n") - crlf


for _ad, _ss, _etiket in (("crlf.ipynb", "\r\n", "CRLF"),
                          ("lf.ipynb", "\n", "LF")):
    _y = _nb_dizin / _ad
    _nb_yaz(_y, _ss)
    _once = _satir_sonu_say(_y)
    _sonuc = y7.colab_notebook_guncelle("yeni/depo", notebook=_y)
    ko(f"{_etiket}: notebook gercekten guncellendi", _sonuc is not None, str(_sonuc))
    _sonra = _satir_sonu_say(_y)
    ko(f"{_etiket}: satir sonu DEGISMEDI", _sonra[0] > 0 if _ss == "\r\n"
       else _sonra[0] == 0, f"once={_once} sonra={_sonra}")
    ko(f"{_etiket}: dosya kendi icinde karisik DEGIL",
       _sonra[0] == 0 or _sonra[1] == 0, f"once={_once} sonra={_sonra}")
    _belge = json.loads(_y.read_text(encoding="utf-8"))
    ko(f"{_etiket}: depo adi yazildi",
       any('"yeni/depo"' in sat for sat in _belge["cells"][0]["source"]),
       str(_belge["cells"][0]["source"]))
    ko(f"{_etiket}: diger satira dokunulmadi",
       any(sat.startswith('DAL = "main"') for sat in _belge["cells"][0]["source"]))
    ko(f"{_etiket}: aciklama korundu",
       any("degistirilecek" in sat for sat in _belge["cells"][0]["source"]))

ko("kaynakta read_text ile notebook OKUNMUYOR",
   "json.loads(yol.read_text(" not in
   (SRC / "07_yayinla.py").read_text(encoding="utf-8"))
ko("kaynakta newline= ACIKCA veriliyor",
   "newline=satir_sonu" in (SRC / "07_yayinla.py").read_text(encoding="utf-8"))

# ----------------------------------- 07: ozel alan adi (CNAME) + .nojekyll
print("\n== 07_yayinla: GitHub Pages ozel alan adi ==")

# --- bicim dogrulama (ag gerektirmiyor)
for _ad in ("ornek.com", "ORNEK.COM", "tarama.ornek.com", "a-b.dev",
            "proje.me", "x.software", "ornek.com."):
    _t, _h = y7._alan_adi_dogrula(_ad)
    ko(f"gecerli alan adi kabul: {_ad}", bool(_t) and not _h, f"{_t!r} / {_h}")
ko("buyuk harf kucultuluyor",
   y7._alan_adi_dogrula("ORNEK.COM")[0] == "ornek.com")
ko("sondaki nokta atiliyor",
   y7._alan_adi_dogrula("ornek.com.")[0] == "ornek.com")

# Bunlarin HEPSI gecerli gorunuyor ama CNAME dosyasina yazilirsa GitHub
# Pages sayfayi yayindan dusurur ve sebebi hicbir yerde gorunmez.
for _ad, _bekle in (("https://ornek.com", "sema"),
                    ("http://x.com", "sema"),
                    ("ornek.com/yol", "yol"),
                    ("ornek.com:8080", "port"),
                    ("ornek", "gecerli bir alan adi degil"),
                    ("-x.com", "gecerli bir alan adi degil"),
                    ("x..com", "gecerli bir alan adi degil"),
                    ("", "gecerli bir alan adi degil")):
    _t, _h = y7._alan_adi_dogrula(_ad)
    ko(f"reddedildi ({_bekle}): {_ad!r}", not _t and _bekle in _h, f"{_t!r} / {_h}")
ko("hata metni ornek veriyor",
   "ornek.com" in y7._alan_adi_dogrula("ornek")[1])

# --- gercek kosum: dosyalar diske dustu mu
_ra = _yayinla("--alan-adi", "tarama.ornek.com")
ko("--alan-adi ile 07_yayinla rc=0", _ra.returncode == 0,
   (_ra.stdout[-500:] + _ra.stderr[-500:]))
_cname = config.SITE_DIR / "CNAME"
ko("CNAME yazildi", _cname.exists())
if _cname.exists():
    ko("CNAME SADECE alan adini iceriyor",
       _cname.read_text(encoding="utf-8").strip() == "tarama.ornek.com",
       repr(_cname.read_text(encoding="utf-8")))
    ko("CNAME satir sonuyla bitiyor (Pages boylesini bekliyor)",
       _cname.read_text(encoding="utf-8").endswith("\n"))
ko(".nojekyll her kosuda yazildi", (config.SITE_DIR / ".nojekyll").exists())
ko("CNAME ciktida bildirildi", "CNAME" in _ra.stdout, _ra.stdout[-400:])

# --- ortam degiskeni de calisiyor
_cname.unlink(missing_ok=True)
_ro = _yayinla(ortam={"GBM_ALAN_ADI": "proje.me"})
ko("GBM_ALAN_ADI ile de yaziliyor", _cname.exists() and
   _cname.read_text(encoding="utf-8").strip() == "proje.me",
   _ro.stdout[-300:])

# --- GECERSIZ alan adi: CNAME YAZILMAMALI ve sebep GORUNMELI
_cname.unlink(missing_ok=True)
_rb = _yayinla("--alan-adi", "https://ornek.com")
ko("gecersiz alan adinda bile rc=0 (yayin dusmuyor)", _rb.returncode == 0,
   _rb.stderr[-300:])
ko("gecersiz alan adinda CNAME YAZILMIYOR", not _cname.exists())
ko("sebep ciktida GORUNUYOR",
   "YAZILMADI" in _rb.stdout and "sema" in _rb.stdout, _rb.stdout[-400:])

# --- alan adi verilmezse CNAME hic olusmamali
_rn = _yayinla()
ko("alan adi verilmezse CNAME olusmuyor", not _cname.exists())
ko("ama .nojekyll yine var", (config.SITE_DIR / ".nojekyll").exists())

# kontrol: consensus_ranking.csv yoksa anlasilir hata
csv.unlink()
r2 = subprocess.run([sys.executable, "-I", str(SRC / "07_yayinla.py")],
                    capture_output=True, text=True, errors="replace",  # A60
                    env=dict(os.environ, GBM_ROOT=str(KOK)), cwd=str(SRC))
ko("tablo yoksa rc!=0", r2.returncode != 0)
ko("tablo yoksa 06'ya yonlendiriyor",
   "06_consensus_ranking" in (r2.stdout + r2.stderr))

# ------------------------------------------------------------ run_all
print("\n== run_all: GNINA'siz bayrak dagitimi ==")
sys.path.insert(0, str(SRC))
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location("ra", SRC / "run_all.py")
ra = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ra)
ko("AŞAMA 7 kayitli", 7 in ra.STAGES and ra.STAGES[7][0] == "07_yayinla.py")
ko("GNINA'siz: asama 0 --gnina-yok aliyor",
   ra.GNINA_YOK_BAYRAKLARI[0] == ["--gnina-yok"])
ko("GNINA'siz: asama 5 ATLANMIYOR, --skip-gnina aliyor",
   ra.GNINA_YOK_BAYRAKLARI[5] == ["--skip-gnina"])
ko("GNINA'siz: asama 4'e bayrak eklenmiyor",
   4 not in ra.GNINA_YOK_BAYRAKLARI)

# ------------------------------------------------- common: PDB atom adi
print("\n== common: PDB atom adi cakismasi ==")
import common as C  # noqa: E402

ko("tek harf, kisa sayac: ' C1 '", C._pdb_atom_name("C", 1) == " C1 ",
   repr(C._pdb_atom_name("C", 1)))
ko("iki harf, kisa sayac: 'CL1 '", C._pdb_atom_name("Cl", 1) == "CL1 ",
   repr(C._pdb_atom_name("Cl", 1)))
# Kapasite: tek harfli element 33 696, iki harfli 936 ad (MAX_HEAVY_ATOMS=120
# oldugu icin ikisi de fazlasiyla yeterli).
ko("her ad tam 4 karakter (tek harfli element)",
   all(len(C._pdb_atom_name(e, i)) == 4
       for e in ("C", "H", "N", "O", "S", "P", "F", "I", "B")
       for i in (1, 9, 10, 99, 100, 120, 999, 1000, 5000, 33695)))
ko("her ad tam 4 karakter (iki harfli element)",
   all(len(C._pdb_atom_name(e, i)) == 4
       for e in ("Cl", "Br", "Se", "Si")
       for i in (1, 9, 10, 99, 100, 120, 500, 935)))
# REGRESYON: eskiden tek harfli elementte alan 3 karaktere kirpiliyordu,
# yani C100/C110/C120 -> ' C10'/' C11'/' C12' ve 12. karbonla CAKISIYORDU.
# PDB'de atom adi rezidu icinde tekil olmak zorundadir.
for element, n in (("C", 900), ("H", 900), ("Cl", 900), ("Br", 400),
                   ("Se", 120), ("N", 121), ("O", 99), ("Si", 935)):
    adlar = [C._pdb_atom_name(element, i) for i in range(1, n + 1)]
    ko(f"{element}: {n} sayacin hepsi TEKIL",
       len(set(adlar)) == n, f"{n - len(set(adlar))} cakisma")
# Kapasite asilirsa SESSIZCE cakismak yerine anlasilir hata verilmeli.
try:
    C._pdb_atom_name("Cl", 5000)
    ko("kapasite asiminda hata veriyor", False, "hata vermedi")
except ValueError as e:
    ko("kapasite asiminda hata veriyor", "tasti" in str(e), str(e)[:60])
ko("C120 ile C12 artik ayri",
   C._pdb_atom_name("C", 120) != C._pdb_atom_name("C", 12),
   f"{C._pdb_atom_name('C', 120)!r} vs {C._pdb_atom_name('C', 12)!r}")

# --------------------------------------------- common: guvenli_ad paylasimi
print("\n== common: guvenli_ad (asama 4 ve 5 ayni semayi kullanir) ==")
a = C.guvenli_ad("CMNPD" + "x" * 80 + "_A")
b = C.guvenli_ad("CMNPD" + "x" * 80 + "_B")
ko("uzun kimlikler kirpilsa da cakismiyor", a != b, f"{a} / {b}")
ko("ozel karakterler temizlendi", "/" not in C.guvenli_ad("a/b:c*d"))
ko("ayni kimlik ayni ad (deterministik)",
   C.guvenli_ad("CMNPD1") == C.guvenli_ad("CMNPD1"))
spec4 = importlib.util.spec_from_file_location("d4", SRC / "04_docking.py")
d4 = importlib.util.module_from_spec(spec4)
spec4.loader.exec_module(d4)
ko("04_docking.safe_name == common.guvenli_ad",
   d4.safe_name("CMNPD1") == C.guvenli_ad("CMNPD1"))

# -------------------------------------------- 05: PLIP bayat XML okumuyor
print("\n== 05_rescoring: bayat PLIP raporu kullanilmiyor ==")
spec5 = importlib.util.spec_from_file_location("r5", SRC / "05_rescoring.py")
r5 = importlib.util.module_from_spec(spec5)
spec5.loader.exec_module(r5)
etiket = "bayat_test"
dizin = r5.PLIP_DIR / etiket
dizin.mkdir(parents=True, exist_ok=True)
bayat = dizin / "report.xml"
bayat.write_text("<report><bindingsite/></report>", encoding="utf-8")
# PLIP'i var olmayan bir kompleksle kosturuyoruz -> her iki komut da basarisiz.
# ESKI DAVRANIS: glob bayat dosyayi bulur ve "basardi" diye ONU dondururdu,
# yani onceki kosumun profili bu kosumun pozuna mal edilirdi.
sonuc = r5.run_plip(Path(str(KOK / "olmayan_kompleks.pdb")), etiket)
ko("PLIP basarisizken bayat XML DONDURULMUYOR", sonuc is None, str(sonuc))
ko("bayat XML kosumdan once silindi", not bayat.exists())

# ===================================================================
# A30 — molekul kutuphanesi yoksa kosum HIC BASLAMAZ
# ===================================================================
# OLCULEN KUSUR (18 Aralik 2026): asama 0 `> CMNPD dosyasi : YOK [DIKKAT]`
# diye GORDU ve YAZDI, ama bu `ready` hesabina girmedigi icin rc=0 ile
# cikti; run_all.py devam etti, ChEMBL'i 6,5 DAKIKA indirdi ve asama 1
# FileNotFoundError ile coktu. 9 dakika, sifir sonuc.
print("\n== A30: kutuphane yoksa kosum baslamiyor ==")
_s0 = (SRC / "00_setup.py").read_text(encoding="utf-8")
_ra = (SRC / "run_all.py").read_text(encoding="utf-8")
ko("00_setup.py --girdi-gerekli bayragini taniyor", '"--girdi-gerekli"' in _s0)
ko("run_all.py bu bayragi geciyor", '"--girdi-gerekli"' in _ra)
# Bayrak SADECE boru hatti devam edecekse verilmeli: "yalnizca kurulum yap"
# diye cagrilan asama 0 (Colab'in ilk hucresi, dosya henuz yuklenmemis)
# engellenmemeli.
ko("bayrak yalnizca AŞAMA 1+ varken veriliyor",
   "idx == 0 and any(i >= 1 for i in todo)" in _ra)
# EN KRITIK YAPISAL DENETIM: kontrol, indirmelerden ONCE olmali. Kusur
# tarifte degil SIRADAYDI -- gec yapilan bir kontrol gigabaytlari
# engellemiyor.
_i_kontrol = _s0.index("args.girdi_gerekli")
_i_pip = _s0.index("pip_install(paketler)")
_i_bin = _s0.index("2) Harici binary")
ko("kutuphane kontrolu pip kurulumundan ONCE", _i_kontrol < _i_pip,
   f"kontrol@{_i_kontrol} pip@{_i_pip}")
ko("kutuphane kontrolu binary indirmesinden ONCE", _i_kontrol < _i_bin,
   f"kontrol@{_i_kontrol} bin@{_i_bin}")
ko("girdi dosyasi artik 'ready' hesabina giriyor",
   "and girdi_var" in _s0)
ko("ozete girdi_kutuphanesi_var yaziliyor",
   '"girdi_kutuphanesi_var"' in _s0)
# Mesaj kullanicinin GERCEKTEN yapabilecegi seyi gostermeli: web kullanicisi
# sunucudaki input/ klasorune dosya koyamaz.
ko("mesaj 'Dosya yukle' / hazir kume yolunu gosteriyor",
   "Dosya yukle" in _s0 and "deneme kumesi" in _s0)

# ===================================================================
# A29 — GPU yoksa 1.9 GB + CUDA bos yere inmesin; ne inecegi ONCEDEN yazilsin
# ===================================================================
print("\n== A29: indirme once soyleniyor, GPU yoksa atlaniyor ==")
import importlib.util as _iu29  # noqa: E402
_spec29 = _iu29.spec_from_file_location("s0_a29", SRC / "00_setup.py")
_s0m = _iu29.module_from_spec(_spec29)
_spec29.loader.exec_module(_s0m)

# GPU tespiti TORCH'A DAYANAMAZ: torch, kurulum sirasinda inen paketlerden
# biri. `check_gpu()` kararini `import torch` ile veriyor, yani kurulumdan
# ONCE cagrilsa GPU'lu bir Colab T4 oturumunda bile "GPU yok" derdi.
import ast as _ast29  # noqa: E402
_fn = next(d for d in _ast29.walk(_ast29.parse(_s0))
           if isinstance(d, _ast29.FunctionDef) and d.name == "gpu_var_mi_hizli")
_fnmetin = _ast29.unparse(_fn)
# DIKKAT: duz metin aramasi burada YANILTIR -- fonksiyonun kendi aciklamasi
# "torch gerektirmez" diyor, yani "torch" kelimesi gecer. Kusur 16'da (11
# Aralik 2026) aynen bu tuzaga dusulmustu. Bu yuzden AST'ye bakiyoruz:
# onemli olan gercek bir import/kullanim olup olmadigi.
_torch_kullanimi = [
    d for d in _ast29.walk(_fn)
    if (isinstance(d, _ast29.Import)
        and any(a.name.split(".")[0] == "torch" for a in d.names))
    or (isinstance(d, _ast29.ImportFrom) and (d.module or "").startswith("torch"))
    or (isinstance(d, _ast29.Name) and d.id == "torch")]
ko("hizli GPU tespiti torch'a DAYANMIYOR", not _torch_kullanimi,
   str(_torch_kullanimi))
ko("hizli GPU tespiti nvidia-smi kullaniyor", "nvidia-smi" in _fnmetin)

import shutil as _sh29  # noqa: E402
_eski_which = _sh29.which
try:
    _s0m.shutil.which = lambda ad: None
    ko("nvidia-smi yoksa 'GPU yok' (False) donuyor",
       _s0m.gpu_var_mi_hizli() is False)
finally:
    _s0m.shutil.which = _eski_which

# Kullanicinin ACIK secimi ezilmemeli: varsayilani degistirmek baska,
# kullanicinin dedigini yok saymak baska.
ko("acik secim korunuyor (GNINA_ACIKCA_AYARLANDI)",
   "config.GNINA_ACIKCA_AYARLANDI" in _s0)
ko("config bu bayragi uretiyor",
   "GNINA_ACIKCA_AYARLANDI" in (SRC / "config.py").read_text(encoding="utf-8"))
ko("--gnina ile yine de indirilebiliyor", '"--gnina"' in _s0)
ko("--chemprop ile yine de kurulabiliyor", '"--chemprop"' in _s0)
# Atlama SESSIZ olmamali.
ko("atlama sebebi ekrana yaziliyor",
   "ekran karti bulunamadi" in _s0)
ko("ozete gnina_varsayilan_atlandi yaziliyor",
   '"gnina_varsayilan_atlandi"' in _s0)
ko("ozete kurulum plani yaziliyor", '"kurulum_plani"' in _s0)

# Boyut sayilarinin KAYNAGI yaninda olmali (projenin 7 numarali kurali).
ko("olculen boyutlarin kaynagi yazili",
   all(len(k) > 15 for _, _, k in _s0m.KURULUM_BOYUTLARI),
   str(_s0m.KURULUM_BOYUTLARI))
ko("olculmeyen kismin bilinmedigi soyleniyor", "OLCULMEDI" in _s0)

# Plan, hic paket eksik degilken "indirme yok" demeli.
_plan_hazir = _s0m.kurulum_plani_yaz(["sys"], gnina_inecek=False)
ko("her sey kuruluyken ilk_kurulum False",
   _plan_hazir["ilk_kurulum"] is False, str(_plan_hazir))
_plan_eksik = _s0m.kurulum_plani_yaz(["boyle_bir_paket_yok_12345"],
                                     gnina_inecek=True)
ko("eksik paket varken ilk_kurulum True",
   _plan_eksik["ilk_kurulum"] is True, str(_plan_eksik))
ko("GNINA inecekse olculen toplama giriyor",
   _plan_eksik.get("olculen_inecek_mb", 0) >= 1900,
   str(_plan_eksik.get("olculen_inecek_mb")))

# Arayuzdeki yanlis vaat kalkmali.
_ar = (SRC.parent / "app" / "arayuz.py").read_text(encoding="utf-8")
ko("arayuzde kosulsuz '10-20 dk' vaadi kalmadi",
   "(10-20 dk)" not in _ar)
ko("arayuz kurulum uyarisini basiyor", "kurulum_uyarisi()" in _ar)

# ---------------------------------------------------------------------
# A44: BBB MODELININ KUNYESI SAYFADA YAZIYOR MU
#
# Eskiden sayfada yalnizca "BBB olasilik" sayisi vardi; o sayinin hangi
# veriyle egitilmis bir modelden geldigi, ne kadar isabetli oldugu ve
# hangi esikle kullanildigi HICBIR YERDE yazmiyordu. Ustelik P-gp ve hERG
# bunlari yaziyordu -- ve BBB bu projede ELEME yapan tek ADMET olcutu.
#
# Testin sayilari FIKSTURDEN geliyor, gercek kosumdan degil: amac
# "sayfa 0,9125 yaziyor mu" degil, "sayfa KENDI kosumunun kartini mi
# yaziyor" sorusu. Sabit sayi aransaydi, model degisince test yanlis
# yerde kirmizi yanardi.
# ---------------------------------------------------------------------
print("\n== A44: BBB model kunyesi sayfada ==")
# Sonuc tablosu testin onceki bir kisminda SILINIYOR (csv.unlink()).
# Yeniden kuruluyor, yoksa asama 7 "tablo yok" deyip hic calismaz ve
# asagidaki kontroller ESKI index.html'i okur -- yani sessizce yalan
# soylerdi. Tabloda bbb_yakinlik kolonu da var: kolonun sayfaya cikmasi
# icin veride bulunmasi gerekiyor.
csv.write_text(
    "consensus_rank,ligand_id,source_name,consensus_z,aktivite_tahmini,"
    "vina_affinity,gnina_CNNscore,MW,bbb_prob,bbb_yakinlik,scaffold,"
    "smiles,is_control\n"
    "1,CMNPD1,Alfa,2.51,7.42,-9.81,,412.5,0.71,0.18,c1ccccc1,CCO,0\n"
    "2,CMNPD2,Beta,1.80,6.90,-9.10,,380.1,0.44,0.80,c1ccncc1,CC(=O)O,0\n"
    "3,CMNPD3,Gama,0.90,6.10,-8.44,,350.0,0.33,,c1ccsc1,C#N,0\n",
    encoding="utf-8")
_bbb_ozet = config.LOG_DIR / "02_bbb_admet_summary.json"
_fikstur = {
    "bbb_model_card": {
        "kart_surumu": 2,
        "source": "SAHTE-B3DB (test)",
        "n_total": 7742, "n_train": 6193, "n_test": 1549,
        "split": "scaffold (Bemis-Murcko), 80/20",
        "features": "Morgan count FP (r=2, 2048) + 8 tanimlayici",
        "test_roc_auc": 0.8811, "test_balanced_accuracy": 0.8012,
        "test_mcc": 0.6033, "threshold": 0.5,
        # A53: UC alan birden. "once ne vardi / ne yapildi / sonra ne kaldi"
        # ucu birden yazilmazsa, cozumden sonraki %100'luk tavan modelin
        # basarisi gibi okunur.
        "celiski_once": {
            "n_celiskili_grup": 131, "n_celiskili_molekul": 429,
            "yuzde_celiskili": 5.54, "test_kacinilmaz_yanlis": 45,
            "tavan_dogruluk": 0.9709,
            "sebep": "stereoizomerler ayni girdiye dusuyor",
        },
        "celiski_cozumu": {
            "politika": "cogunlukta azinlik yeniden etiketlendi, "
                        "berabere dusuruldu",
            "n_grup_cogunluk": 65, "n_yeniden_etiketlenen": 76,
            "n_grup_berabere": 66, "n_dusen_molekul": 150,
            "n_once": 7742, "n_sonra": 7592,
        },
        "celiski": {
            "n_celiskili_grup": 0, "n_celiskili_molekul": 0,
            "yuzde_celiskili": 0.0, "test_celiskili": 0,
            "test_kacinilmaz_yanlis": 0, "tavan_dogruluk": 1.0,
            "sebep": "stereoizomerler ayni girdiye dusuyor",
        },
    },
    "bbb_uygulanabilirlik": {
        "n_molekul": 200, "n_kutuphane": 199, "n_egitim_disinda": 150,
        "yakinlik_ortanca": 0.21, "yakinlik_en_yuksek": 0.80,
        # Olculerek bulundu: pozitif kontrol (onayli ilac) B3DB'nin
        # icinde, yakinligi 1,0. Kutuphanenin tavani ise 0,80.
        "kontrol_yakinlik": 1.0,
        "uzak_esigi": 0.3,
    },
}
_bbb_ozet.write_text(json.dumps(_fikstur), encoding="utf-8")
try:
    _rb = _yayinla()
    ko("BBB kunyesiyle 07_yayinla rc=0", _rb.returncode == 0,
       (_rb.stdout[-400:] + _rb.stderr[-400:]))
    _hb = idx.read_text(encoding="utf-8")
    # 1) Kunye: kaynak + bolme + olculen basari + esik
    ko("sayfa BBB modelinin KAYNAGINI yaziyor", "SAHTE-B3DB (test)" in _hb)
    ko("sayfa BBB egitim/test bolmesini yaziyor",
       "6193" in _hb and "1549" in _hb)
    ko("sayfa BBB test ROC-AUC'sini yaziyor (fiksturden)", "0.8811" in _hb)
    ko("sayfa BBB dengeli dogrulugunu ve MCC'sini yaziyor",
       "0.8012" in _hb and "0.6033" in _hb)
    ko("sayfa BBB'nin ELEME yaptigini soyluyor",
       "ELEME YAPAN" in _hb)
    ko("sayfa BBB esiginin SOZLESME oldugunu soyluyor",
       "SÖZLEŞMEDİR" in _hb)
    # 2) Tavan: %91'lik bir skoru dogru okumak icin sart
    ko("sayfa HAM veride kac celiskili molekul oldugunu yaziyor",
       "429" in _hb)
    # A53: veri DEGISTIRILDI; ne yapildigi sayiyla yazilmak zorunda.
    ko("sayfa KAC molekulun yeniden etiketlendigini yaziyor", "76" in _hb)
    ko("sayfa KAC molekulun egitimden CIKARILDIGINI yaziyor", "150" in _hb)
    ko("sayfa cikarmanin SEBEBINI yaziyor (etiket uydurmamak)",
       "etiket uydurmak olurdu" in _hb)
    ko("sayfa egitim verisinin kactan kaca indigini yaziyor",
       "7742" in _hb and "7592" in _hb)
    ko("sayfa ULASILABILIR EN IYI dogrulugu (tavan) yaziyor",
       "%100.0" in _hb or "%100" in _hb, "tavan yazmiyor")
    # EN ONEMLI CUMLE: tavanin yukselmesi modelin iyilesmesi DEGIL.
    ko("sayfa tavan yukselisinin MODELIN iyilesmesi OLMADIGINI soyluyor",
       "modelin iyileşmesi DEĞİLDİR" in _hb)
    ko("sayfa eski kosumlarla kiyaslanamayacagini soyluyor",
       "doğrudan kıyaslanamaz" in _hb)
    # 3) Uygulanabilirlik: molekul basina kolon + ozet
    ko("sayfa kac molekulun egitim kimyasi DISINDA oldugunu yaziyor",
       "150 / 200" in _hb)
    ko("sayfa yakinlik ortancasini yaziyor", "0.21" in _hb)
    ko("sayfa EKSTRAPOLASYON kelimesini kullaniyor",
       "EKSTRAPOLASYON" in _hb)
    ko("tabloda 'BBB modeline yakinlik' kolonu var",
       "BBB modeline yakınlık" in _hb)
    ko("sayfa KUTUPHANENIN en yakinini yaziyor (kontrolu degil)",
       "kütüphanenin en yakın" in _hb and "0.8" in _hb)
    # Kontrol egitim verisinin icindeyse sayfa bunu SOYLEMELI: referans
    # esigi kontrolden hesaplaniyor, okuyan iki sayiyi ayni turden
    # sanmamali.
    ko("sayfa kontrolun BBB sayisinin TAHMIN OLMADIGINI soyluyor",
       "BİR TAHMİN DEĞİL" in _hb)
    ko("sayfa kontrolun EZBERDEN gelebilecegini soyluyor",
       "EZBERİNDEN" in _hb)
    ko("sayfa docking referansinin bundan ETKILENMEDIGINI soyluyor",
       "orada ölçülen şey bağlanma" in _hb)
    # 4) DURUSTLUK: kart YOKSA sayfa bunu soylemeli ("olculmedi" != "temiz")
    _bbb_ozet.unlink()
    _rb2 = _yayinla()
    _hb2 = idx.read_text(encoding="utf-8")
    ko("kart yoksa sayfa KUNYE YOK diyor",
       "BBB model künyesi YOK" in _hb2)
    # Tek tirnak HTML'de &#x27; olarak kaciyor; metin oyle araniyor.
    ko("kart yoksa sayfa 'bilinmiyor' diyor, 'model iyi' demiyor",
       "bilinmiyor&#x27;dur" in _hb2 or "'bilinmiyor'dur" in _hb2)
    ko("kart yoksa eski kunye cumlesi SIZMIYOR",
       "SAHTE-B3DB (test)" not in _hb2)
finally:
    if _bbb_ozet.exists():
        _bbb_ozet.unlink()

# A44: kartin ESKIMESI yakalaniyor mu (A48'in ayni tuzagi).
_b2 = (SRC / "02_bbb_admet.py").read_text(encoding="utf-8")
ko("BBB karti kendi surumunu TASIYOR",
   '"kart_surumu": int(config.BBB_KART_SURUMU)' in _b2)
ko("BBB egitiminin erken donusu surum denetimiyle KORUNUYOR",
   "if _kart_guncel(card):" in _b2)
ko("eski BBB karti SESSIZCE kullanilmiyor",
   "BBB model karti ESKI" in _b2)
_ob = (SRC / "onbellek.py").read_text(encoding="utf-8")
ko("paylasilan onbellek de ayni surumu okuyor",
   '"kart_surumu": int(config.BBB_KART_SURUMU)' in _ob)

# ---------------------------------------------------------------------------
# A61 madde 2: ILK ADAYLARIN 2B YAPI CIZIMI (24 Aralik 2026)
# ---------------------------------------------------------------------------
# Arat'in karari: cizimi ISCI yapar (asama 7, RDKit), tarayici yalnizca
# gosterir. Burada olculen: cizim GERCEKTEN dosyaya dusuyor mu, veri.json
# satiri cizimi gosteriyor mu, ve cizilemeyen molekul SESSIZCE kaybolmuyor mu.
print("\n== A61/2: ilk adaylarin 2B yapi cizimi ==")

_cz = site / "cizimler"
_svgler = sorted(_cz.glob("*.svg")) if _cz.is_dir() else []
_vd0 = json.loads(vj.read_text(encoding="utf-8"))
ko("asama 7 cizim klasoru acti", _cz.is_dir())
# Tavan 10, bu kosumun tablosu daha kisa: her satir cizilmeli.
ko(f"her aday icin SVG yazildi ({len(_svgler)}/{len(_vd0['satirlar'])})",
   len(_svgler) == len(_vd0["satirlar"]),
   str([p.name for p in _svgler]))
# ONCEKI KOSUMUN CIZIMI KALMIYOR. Bu testte gercekten oldu: ilk kosum 4
# satirliydi, sonraki 3; dorduncu molekulun resmi klasorde kaliyor ve
# pakete giriyordu. O resim BU kosumda olmayan bir molekule ait olurdu.
ko("onceki kosumdan artik cizim KALMIYOR",
   {p.name for p in _svgler}
   == {str(s0["cizim"]).split("/")[-1] for s0 in _vd0["satirlar"]
       if s0.get("cizim")},
   str([p.name for p in _svgler]))
ko("dosya adi sira numarasiyla basliyor (ayni kimlik cakismasin)",
   all(re.match(r"^\d\d-", p.name) for p in _svgler),
   str([p.name for p in _svgler]))
if _svgler:
    _svg = _svgler[0].read_text(encoding="utf-8")
    ko("SVG gercekten cizim (yol verisi var)", "<path" in _svg)
    # SVG sayfaya <img> ile konuyor; yine de icerigi temiz olmali: betik
    # ya da disaridan kaynak cagiran bir SVG, bir gun birisi onu gomulu
    # gosterirse calisirdi.
    ko("SVG'de betik / disaridan kaynak YOK",
       not re.search(r"<script|<image|<foreignObject|href=", _svg, re.I))
    ko("SVG'nin kodlama beyani dosyanin GERCEGIYLE ayni (UTF-8)",
       "iso-8859-1" not in _svg.lower())

_vd = json.loads(vj.read_text(encoding="utf-8"))
_satir = _vd["satirlar"][0]
ko("veri.json satiri kendi cizimini gosteriyor",
   str(_satir.get("cizim", "")).startswith("cizimler/"), str(_satir.get("cizim")))
ko("kunye kac cizim uretildigini tasiyor",
   _vd["kunye"].get("cizim_sayisi") == len(_svgler),
   str(_vd["kunye"].get("cizim_sayisi")))
_h7 = dil_izsiz(idx.read_text(encoding="utf-8"))
_k7 = (SRC / "07_yayinla.py").read_text(encoding="utf-8")
ko("sayfada ilk adaylar bolumu var", 'class="kartlar"' in _h7
   and "İlk adaylar" in _h7)
ko("sayfa cizimin POZ OLMADIGINI soyluyor (karistirilmasin)",
   "düz şemasıdır" in _h7 and "yerleştirme pozu ayrı bir şeydir" in _h7)
ko("kart sayisi sayfaya ELLE yazilmiyor (tek kaynak config)",
   f"ilk {config.SITE_CIZIM_SAYISI} satırının" in _h7)

# --- cizilemeyen molekul: SEBEBI yaziliyor (kusur 35 ailesi) -------------
# Dogrudan fonksiyonu cagiriyoruz: bozuk SMILES'i boru hattina sokmak
# gereksiz, burada olculen sey cizicinin davranisi.
_y7 = Path(sys.argv[1]) / "07_yayinla.py"
import importlib.util as _ilu  # noqa: E402
_sp = _ilu.spec_from_file_location("yayinla_modul", _y7)
_ym = _ilu.module_from_spec(_sp)
_sp.loader.exec_module(_ym)

_deneme = KOK / "cizim_denemesi"
_veri = {"satirlar": [
    {"ligand_id": "IYI", "smiles": "CCO", "consensus_rank": 1},
    {"ligand_id": "BOZUK", "smiles": "C1CC(", "consensus_rank": 2},
    {"ligand_id": "BOS", "smiles": "", "consensus_rank": 3},
    {"ligand_id": "SIRADISI/ad*", "smiles": "c1ccccc1", "consensus_rank": 4},
]}
_n, _not = _ym.cizimleri_uret(_deneme, _veri, 10)
ko("cizilebilen molekuller cizildi", _n == 2, f"{_n} / not: {_not}")
ko("bozuk SMILES COKMUYOR, sebebi satirda yaziyor",
   "cizim" not in _veri["satirlar"][1]
   and "okuyamadı" in str(_veri["satirlar"][1].get("cizim_notu")),
   str(_veri["satirlar"][1]))
ko("SMILES'i olmayan satirin sebebi yaziyor",
   "SMILES yok" in str(_veri["satirlar"][2].get("cizim_notu")),
   str(_veri["satirlar"][2]))
ko("cizilemeyenlerin sayisi NOTTA gorunuyor (sessiz gecilmiyor)",
   "çizilemedi" in _not, _not)
ko("dosya adinda tehlikeli karakter kalmiyor",
   all(c.isalnum() or c in "-_." for c in
       Path(str(_veri["satirlar"][3]["cizim"])).name),
   str(_veri["satirlar"][3].get("cizim")))
_blok = _ym.kart_blogu(_veri, {"kontrol_adi": "IYI"})
ko("cizilemeyen molekul SAYFADA da sebebiyle duruyor",
   "okuyamadı" in _blok and "SMILES yok" in _blok)
ko("kart bloku kontrolu isaretliyor", "referans ilaç (aday değil)" in _blok)
ko("veri yoksa blok BOS donuyor (bos basliga yer yok)",
   _ym.kart_blogu({"satirlar": []}) == "")

# --- A61/4: KART GORUNUMU ------------------------------------------------
# AM7 BURADA ithal ediliyor, dosyanin basinda DEGIL: `admet_modelleri`
# `config`i ithal ediyor ve config koku ITHAL ANINDA donduruyor. Basta
# ithal edilince butun suit gercek proje koku yerine varsayilan koke
# bakiyordu (24 Aralik 2026'da bir kez oldu).
import admet_modelleri as AM7  # noqa: E402
# Kart tablonun YERINE GECMIYOR; bir OZET ve bunu kendisi soyluyor.
ko("kartlar sayfada var", 'class="kart-aday"' in _h7 and "İlk adaylar" in _h7)
ko("kartin bir OZET oldugu yaziyor",
   "özetidir" in _h7 and "tabloda da var" in _h7)
# Sayilarin BASLIGI ve ondaligi KOLONLAR'dan geliyor, karta elle yazilmiyor.
ko("kart sayilari kolon basliklariyla yaziliyor",
   "<dt>Konsensüs Z</dt>" in _h7 and "<dt>Vina (kcal/mol)</dt>" in _h7)
ko("kart sayilarinin listesi veriye de yaziliyor (sayfa ayni sayilari gostersin)",
   _vd.get("kart_sayilari") == list(_ym.KART_SAYILARI),
   str(_vd.get("kart_sayilari")))
ko("kart sayilari 07_yayinla'da TEK listede",
   "KART_SAYILARI" in _k7 and _k7.count("KART_SAYILARI = (") == 1)

# Kademe sozcukleri TEK KAYNAKTAN (admet_modelleri); 07_yayinla elle
# yazmiyor. Yazsaydi, sozcuk degisince kart "uyari yok" diyeni uyari
# sanardi ve kimse fark etmezdi.
ko("kademe sozcukleri admet_modelleri'nden okunuyor",
   "AM.KADEME_UYARI_YOK" in _k7 and "AM.EKSTRAPOLASYON_ISARETI" in _k7)
_k7_kod = "\n".join(l for l in _k7.split("\n")
                    if not l.strip().startswith("#"))
ko("kademe sozcukleri 07_yayinla'ya ELLE yazilmamis",
   AM7.KADEME_UYARI_YOK not in _k7_kod
   and AM7.EKSTRAPOLASYON_ISARETI not in _k7_kod,
   [l.strip()[:70] for l in _k7_kod.split("\n")
    if AM7.KADEME_UYARI_YOK in l or AM7.EKSTRAPOLASYON_ISARETI in l][:2])

# Etiket ozeti: uyari TEK TEK yaziliyor, temizlerin SAYISI veriliyor,
# olculmeyen "temiz" sayilmiyor.
_sat = {"pgp_etiket": f"P-gp: {AM7.KADEME_UYARI_YOK} (olasılık 0.10)",
        "herg_etiket": f"hERG: {AM7.KADEME_SINIRDA} (olasılık 0.55) — "
                       f"{AM7.EKSTRAPOLASYON_ISARETI} (en yakın komşu 0.10)"}
_uy, _no = _ym._kart_etiket_ozeti(_sat)
ko("uyari tasiyan etiket KARTA yaziliyor",
   any("hERG" in u for u in _uy), str(_uy))
ko("uyari yok olan etiket karta YAZILMIYOR (sayisi yaziliyor)",
   not any("P-gp" in u for u in _uy) and any("uyarı yok" in n for n in _no),
   str(_uy) + str(_no))
ko("olculmeyen uc nokta 'temiz' sayilmiyor, adiyla yaziliyor",
   any("ölçülmedi" in n for n in _no), str(_no))
ko("ekstrapolasyon kartta soyleniyor",
   any("DIŞINDA" in n for n in _no), str(_no))

# "olculmedi" bir TEMIZLIK BELGESI DEGILDIR: bolum basinda bir kez yaziyor.
_blok2 = _ym.kart_blogu({"satirlar": [
    {"ligand_id": "A", "cizim": "cizimler/01-A.svg",
     "yan_hedef_durum": "ölçülmedi"}]})
ko("'yan hedef olculmedi' karta YAZILIYOR",
   "Yan hedef taraması: ölçülmedi" in _blok2)
ko("'olculmedi'nin ne demek OLMADIGI da yaziliyor",
   "GELMEZ" in _blok2, _blok2[-300:])

# Tek kaynak: sayi config'de, baska yerde ELLE yazili degil.
ko("cizim sayisi 07_yayinla'da elle yazili degil",
   "config.SITE_CIZIM_SAYISI" in _k7 and "en_cok = 10" not in _k7)

# --------------------------------------------------------------------------
# A61/3b: yayinlanan sayfada 3B poz bolumu
# --------------------------------------------------------------------------
print("\n--- A61/3b: yayin sayfasinda 3B poz bolumu")

ko("poz bolumu asama 7'de var", "def poz_blogu" in _k7)
# DOSYA LISTESI TEK KAYNAK: iscinin sonuc paketine koydugu listeyle ayni.
ko("dosya listesi devam_paketi'nden geliyor",
   "devam_paketi.sonuc_docking_dosyalari" in _k7
   and "receptor_clean.pdb" not in _k7_kod)
# A62: modulun yolu uretim sirasinda konuyor (`__MODUL__`). Sayfa ust
# klasorde duruyorsa "../", kendi klasorune kopyalandiysa "./".
ko("ekran mantigi ortak modulden (ikinci kopya yok)",
   "__MODUL__poz-bolum.js" in _k7 and "function dosyalari_isle" not in _k7)
# Kimlikler `hesapla.html` ile AYNI olmali; biri degisip oteki kalirsa
# yayindaki bolum SESSIZCE olu kalir.
_hes = (SRC.parent / "docs" / "hesapla.html").read_text(encoding="utf-8")
for _id in ("poz-ac", "poz-durum", "poz-not", "poz-alan", "poz-ligand",
            "poz-pozlar", "poz-goruntu", "poz-bilgi", "poz-durustluk-ek",
            "poz-kristal", "poz-etkilesim", "poz-rezidu", "poz-yuzey",
            "poz-hidrojen", "poz-png", "poz-sdf", "poz-pdb"):
    ko(f"yayin sayfasinda {_id} var (hesapla.html ile ayni)",
       f'id="{_id}"' in _k7 and f'id="{_id}"' in _hes)
ko("dosyalar ANCAK 'ac' deyince iniyor (her ziyarette 2 MB inmesin)",
   "yukle: () => PB.kaynagi_indir" in _k7)
ko("inmeden once NE OLDUGU yaziliyor (kac dosya, kac kB)",
   "poz dosyası yayında" in _k7 and "kB)" in _k7)
ko("dosyadan (file://) acilinca sebebi yaziliyor",
   'location.protocol === "file:"' in _k7 and "guvenlik kurali" in _k7)
ko("poz dosyasi yoksa bolum KONMUYOR ve sebebi yaziliyor",
   "poz dosyası yok, bölüm konmadı" in _k7)
# A62: olcu ORTAK dosyada (temalar.css); sayfa kendi icine ikinci bir
# olcu yazmiyor, yoksa ikisi ayrilirdi.
_tema = (SRC.parent / "docs" / "temalar.css").read_text(encoding="utf-8")
ko("goruntu kutusunun olcusu var (0x0 tuval gorunmez olurdu)",
   ".poz-goruntu {" in _tema and "height: clamp(" in _tema
   and "height: 440px" not in _k7)
# Tek sayfada kimlige `--<hedef>` ekleniyor: olcu kurali kimlige bagliysa
# hicbir seye uymaz ve pencere 0 piksel kalir (24 Aralik, canli sitede).
ko("olcu kurali SINIFA bagli (kimlige degil)",
   'id="poz-goruntu" class="poz-goruntu"' in _k7 and "#poz-goruntu" not in _k7)

# ===========================================================================
# A83 (26 Aralik 2026): MAKINE OKUNUR KUNYENIN EKSIK ALANLARI
# ===========================================================================
print("\n--- A83: kunyede tohum, girdi ozeti, depo surumu, atif ---")

ko("kunye tohumlari KOSUMUN ozetinden okuyor (config'ten DEGIL)",
   '"tohumlar": {' in _y7_kaynak and 's4.get("seed")' in _y7_kaynak
   and 'config.VINA_SEED' not in _y7_kaynak.split('"tohumlar"')[1][:400],
   "config'in bugunku tohumunu yazmak, tohumu degistirilmis bir kosumu "
   "yanlis anlatirdi")
ko("kunye girdi kutuphanesinin ozetini (sha256) tasiyor",
   '"girdi_kunyesi": {' in _y7_kaynak
   and 'cmnpd.get("input_sha256_16")' in _y7_kaynak)
ko("kunye kodun git surumunu tasiyor",
   '"depo_surumu":' in _y7_kaynak and 's6.get("_depo")' in _y7_kaynak)
ko("atif metni KASITLI olarak bos (Y8 kararina bagli)",
   '"atif_metni": None' in _y7_kaynak and "Y8 kararina bagli" in _y7_kaynak)
ko("gnina ve obabel surumleri kunyede okunuyor",
   's4.get("obabel_surum")' in _y7_kaynak
   and 's5.get("gnina_surum")' in _y7_kaynak)

# Insan okunur satirlar
ko("tohum satiri degisken adlariyla yaziliyor",
   y7._tohum_metni({"tohumlar": {"random_seed": 42, "vina_seed": 7}})
   == "random_seed=42 · vina_seed=7")
ko("tohum kayitli degilse satir HIC cikmiyor",
   y7._tohum_metni({}) is None
   and y7._tohum_metni({"tohumlar": {}}) is None)
ko("tek tohum kayitliysa yalnizca o yaziliyor",
   y7._tohum_metni({"tohumlar": {"vina_seed": 7}}) == "vina_seed=7")
ko("calisma agaci kirliyse SOYLENIYOR",
   y7._calisma_agaci_metni({"depo_surumu": {"commit": "abc1234",
                                            "kirli": True}})
   == "commit'lenmemiş değişiklik vardı")
ko("calisma agaci temizse AYRI cumle",
   y7._calisma_agaci_metni({"depo_surumu": {"commit": "abc1234",
                                            "kirli": False}}) == "temizdi")
ko("commit bilinmiyorsa calisma agaci satiri cikmiyor",
   y7._calisma_agaci_metni({"depo_surumu": {}}) is None
   and y7._calisma_agaci_metni({}) is None)
ko("kirlilik bilinmiyorsa uydurulmuyor",
   y7._calisma_agaci_metni({"depo_surumu": {"commit": "abc1234",
                                            "kirli": None}}) is None)

# Ceviri: yeni etiketlerin ve degerlerin Ingilizcesi VAR MI
import sys as _sys  # noqa: E402

_sys.path.insert(0, str(SRC))
import sayfa_dili as _SD  # noqa: E402

_sz = _SD.sozluk()
for _metin in ("Rastgelelik tohumu", "Kodun çalışma ağacı",
               "random_seed={0} · vina_seed={1}",
               "commit'lenmemiş değişiklik vardı", "temizdi"):
    ko(f"A83 cevirisi var: {_metin[:34]}", _metin in _sz)


# ---------------------------------------------------------------------------
# A67 (27 Aralik 2026): uygulanabilirlik esiginin OLCULMUS karsiligi
#
# Sayfa "bu sinir uydurulmadi, olculdu" diyordu ama dayanak olarak yalnizca
# egitim setinin kendi ici yakinligini gosteriyordu. Asagidakiler cumlenin
# KOSUMUN KENDI kartlarindan kuruldugunu, sayinin uydurulmadigini ve
# kayit yoksa "yazmiyor" dendigini sinar.
# ---------------------------------------------------------------------------
print("\n--- A67: esigin olculmus karsiligi ---")

_adlar67 = y7._admet_uzun_adlar()
_kart67 = {ad: {"uygulanabilirlik_basarisi": {
    "esik_alti": {"roc_auc": 0.5364}, "esik_ustu": {"roc_auc": 0.8968}}}
    for ad in sorted(_adlar67)}
_eb67 = y7._esik_basarisi_metni(_kart67, _adlar67)
ko("kartlar olcumu tasiyinca cumlenin parcalari uretiliyor",
   bool(_eb67) and len(_eb67) == 2, str(_eb67)[:60])
ko("kac uc noktanin kacinda dustugu sayiliyor",
   _eb67[0] == f"{len(_adlar67)} / {len(_adlar67)}", str(_eb67[0]))
ko("her uc nokta kendi iki sayisiyla yaziliyor",
   _eb67[1].count("0.536 / 0.897") == len(_adlar67), _eb67[1][:60])

# DUSMEYEN uc nokta "dusenler" sayisina GIRMEMELI: olcum ne diyorsa o.
_kart67b = dict(_kart67)
_ilk = sorted(_adlar67)[0]
_kart67b[_ilk] = {"uygulanabilirlik_basarisi": {
    "esik_alti": {"roc_auc": 0.95}, "esik_ustu": {"roc_auc": 0.90}}}
_eb67b = y7._esik_basarisi_metni(_kart67b, _adlar67)
ko("esigin altinda DUSMEYEN uc nokta ayri sayiliyor (sayi yuvarlanmiyor)",
   _eb67b[0] == f"{len(_adlar67) - 1} / {len(_adlar67)}", str(_eb67b[0]))

# OLCULEMEYEN uc nokta ne "dusen" ne "dusmeyen": hic sayilmamali.
_kart67c = {_ilk: {"uygulanabilirlik_basarisi": {
    "esik_alti": {"roc_auc": None, "sebep": "10'dan az"},
    "esik_ustu": {"roc_auc": 0.9}}}}
ko("olculemeyen uc nokta hic sayilmiyor ('bakilmadi' ile 'dustu' ayri)",
   y7._esik_basarisi_metni(_kart67c, _adlar67) == "",
   str(y7._esik_basarisi_metni(_kart67c, _adlar67)))
ko("kart hic yoksa cumle KURULMUYOR (uydurma sayi cikmiyor)",
   y7._esik_basarisi_metni({}, _adlar67) == "")

for _metin in ("EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI — {0} sınırının gerçekten",
               "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI — {0} sınırının hataya karşılık "
               "gelip gelmediği"):
    ko(f"A67 cevirisi var: {_metin[-30:]}",
       any(_a.startswith(_metin) for _a in _sz))

print(f"\n{'=' * 60}\n  GECTI: {gecti}   BASARISIZ: {basarisiz}\n{'=' * 60}")
sys.exit(1 if basarisiz else 0)
