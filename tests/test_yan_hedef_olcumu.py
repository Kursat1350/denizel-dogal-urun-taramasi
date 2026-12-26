#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YAN HEDEFE DOĞRUDAN YERLEŞTİRME ve EK ANALİZLER — A71 / A21(a) süiti.

A71'in asıl işi: yan hedef taraması artık GERÇEK bir ölçüm. Eskiden
`capraz_hedef.yan_hedef_isaretle` başka hedeflerin **tamamlanmış**
koşumlarının tablolarını ligand kimliğinden birleştiriyordu; bir adayın
orada bulunması tesadüfe kalıyordu.

ÖLÇÜLDÜ (25 Aralık 2026):
  * Eski yol, tek hedefli bir ağaçta: 20 adayın 20'si "hiç ölçülmedi",
    bakılan yan hedef 0, işaretli aday 0.
  * Doğrudan yerleştirme tablosu konunca: 0/20 ölçülmemiş, 20/20 tam
    ölçülmüş, dört durum ayrımı korunuyor.

NE SABİTLİYOR:
  1. **İki yol birbirine karışmıyor.** Özet ve sonuç sayfası hangi yan
     hedefin DOĞRUDAN ölçüldüğünü, hangisinin başka bir koşumla
     BİRLEŞTİRİLDİĞİNİ ayrı ayrı yazıyor — ikisi aynı güvende değil.
  2. **Uydurma eşik yok.** Yan hedefin kontrol ilacı yerleşmediyse
     `ref_delta` kolonu HİÇ yazılmıyor; işaretleme o hedefi atlıyor ve
     sebebini yazıyor. "Temiz" demiyor.
  3. **Ölçü çubuğu AYNI koşumdan.** Kontrol, adaylarla aynı kutuda, aynı
     exhaustiveness ile yerleşiyor.
  4. **"Aynı koşumda / ayrı koşumda" seçimi gerçekten işliyor** ve alan
     gönderilmeyen eski bir sayfa bugünkü davranışı alıyor.
  5. **Her seçenek yalnızca BİR yerde.** Yan hedef seçimi "Tara"da;
     "Ek analizler" sekmesinde yinelenmiyor.
  6. **Gizli kalan ayar sessiz kalmıyor** (A33): sekmedeki değişiklik hem
     sekme başlığında hem "Ne olacak?" kutusunda görünüyor.
  7. **Aşama 4 yeniden yazılmadı:** yerleştirmeyi yine `04_docking.py`
     yapıyor (tek kaynak).

Kullanım: python tests/test_yan_hedef_olcumu.py <proje kökü>
"""
from __future__ import annotations

import json
import shutil
import re
import sys
from pathlib import Path

import pandas as pd

GECEN, KALAN = 0, 0


def panel_etiketi(kimlik: str) -> str:
    """Panelin ACILIS ETIKETINI dondurur.

    Rozet denetimi eskiden ozniteliklerin YAN YANA yazilmasini sarta
    bagliyordu; A72'de araya `data-sekme-en` girince denetim kaldi ama
    sayfada bir sey bozulmamisti. Denetimin niyeti "bu panelde rozet
    ozniteligi VAR" -- sirasi degil.
    """
    m = re.search(r'<[a-z]+ id="' + re.escape(kimlik) + r'"[^>]*>', K_HTML)
    return m.group(0) if m else ""


def ok(ad: str, kosul: bool, ek: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {ad}" + (f"  -- {ek}" if ek else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {ad}" + (f"  -- {ek}" if ek else ""))


def baslik(s: str) -> None:
    print("\n" + "-" * 70)
    print(f"  {s}")
    print("-" * 70)


PROJE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()

# A46 KORUMASI: bu suit kendi gecici dizinini SILIYOR. Verilen yol depo
# icini gosteriyorsa gercek dosyalar gidebilirdi; `dogrula` o durumda
# HICBIR SEY YAZMADAN duruyor. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

GECICI = GD.dogrula(sys.argv[2], cagiran="test_yan_hedef_olcumu.py")
sys.path.insert(0, str(PROJE / "src"))

import config                      # noqa: E402
import ek_kosum as EK              # noqa: E402
import yan_hedef_kosumu as YK      # noqa: E402

K_YK = (PROJE / "src" / "yan_hedef_kosumu.py").read_text(encoding="utf-8")
K_CH = (PROJE / "src" / "capraz_hedef.py").read_text(encoding="utf-8")
K_EK = (PROJE / "src" / "ek_kosum.py").read_text(encoding="utf-8")
K_ISCI = (PROJE / "src" / "is_isci.py").read_text(encoding="utf-8")
K_A6 = (PROJE / "src" / "06_consensus_ranking.py").read_text(encoding="utf-8")
K_A7 = (PROJE / "src" / "07_yayinla.py").read_text(encoding="utf-8")
K_HTML = (PROJE / "docs" / "hesapla.html").read_text(encoding="utf-8")
K_JS = (PROJE / "docs" / "hesapla.js").read_text(encoding="utf-8")
K_SEKME = (PROJE / "docs" / "sekme.js").read_text(encoding="utf-8")
K_DEVAM = (PROJE / "src" / "devam_paketi.py").read_text(encoding="utf-8")
K_AA = (PROJE / "src" / "adim_araligi.py").read_text(encoding="utf-8")
JSON_YOL = PROJE / "docs" / "hesapla-hedefler.json"

print("=" * 70)
print("  YAN HEDEFE DOGRUDAN YERLESTIRME ve EK ANALIZLER (A71 / A21-a)")
print("=" * 70)

# ===========================================================================
baslik("1) ASAMA 4 YENIDEN YAZILMADI (tek kaynak)")
ok("yerlestirmeyi yine 04_docking.py yapiyor",
   "04_docking.py" in K_YK)
ok("alt surec olarak cagiriliyor (--hedef ile)",
   'subprocess.run(komut' in K_YK and '"--hedef", yan' in K_YK)
ok("gerekcesi kodda yazili (iki kopya eskirdi)",
   "A48" in K_YK and "kopya" in K_YK)
ok("redocking dogrulamasi ATLANMIYOR (varsayilan)",
   '"--skip-redock"' in K_YK and "ONERILMEZ" in K_YK,
   "A50: kristal ligandini geri uretemeyen hedef kullanilmaz")
ok("tablo adi TEK KAYNAKTA",
   YK.tablo_adi("ache") == "yan_hedef_docking_ache.csv"
   and "YK.tablo_adi(" in K_CH)

# ===========================================================================
baslik("2) OLCU CUBUGU AYNI KOSUMDAN, UYDURMA ESIK YOK")
ok("kontrol satiri '_control' son ekiyle araniyor",
   EK is not None and YK.KONTROL_SON_EKI == "_control")
ok("kontrol ADAY olarak yan hedefe GONDERILMIYOR",
   "Kontrol bir aday degil" in K_YK)
ok("kontrol yerlesmediyse ref_delta kolonu HIC yazilmiyor",
   "UYDURMA ESIK YOK" in K_YK and "URETILMEDI" in K_YK)
ok("sebep ozete yaziliyor", 'bilgi["sebep"]' in K_YK)
ok("isaretleme ref_delta'siz hedefi ATLIYOR",
   "referans esigi yok" in K_CH)

# Gercek tablo kurulumu: kontrollu ve kontrolsuz.
GECICI.mkdir(parents=True, exist_ok=True)
_k = GECICI / "tablo"
shutil.rmtree(_k, ignore_errors=True)
for _h in ("egfr", "ache"):
    (_k / _h / "results").mkdir(parents=True)
pd.DataFrame({
    "ligand_id": ["L1", "L2", "Donepezil_control"],
    "vina_affinity": [-9.5, -7.0, -8.3],
    "status": ["ok", "ok", "ok"],
}).to_csv(_k / "ache" / "results" / "docking_results.csv", index=False)
_b = YK._tabloyu_kur(_k, "egfr", "ache")
_t = pd.read_csv(_k / "egfr" / "results" / YK.tablo_adi("ache"))
ok("kontrollu tabloda ref_delta VAR", _b["ref_delta_var"] is True)
ok("kontrol satiri tabloya ADAY olarak girmedi",
   not any(str(x).endswith("_control") for x in _t["ligand_id"]))
ok("ref_delta dogru hesaplandi (aday - kontrol)",
   abs(float(_t.loc[_t["ligand_id"] == "L1", "ref_delta"].iloc[0])
       - (-9.5 - -8.3)) < 1e-6,
   f"{float(_t.loc[_t['ligand_id'] == 'L1', 'ref_delta'].iloc[0]):+.3f}")
ok("referanstan iyi aday sayisi dogru", _b.get("n_referanstan_iyi") == 1,
   "L1 iyi, L2 degil")

pd.DataFrame({"ligand_id": ["L1", "L2"], "vina_affinity": [-9.5, -7.0],
              "status": ["ok", "ok"]}).to_csv(
    _k / "ache" / "results" / "docking_results.csv", index=False)
_b2 = YK._tabloyu_kur(_k, "egfr", "ache")
_t2 = pd.read_csv(_k / "egfr" / "results" / YK.tablo_adi("ache"))
ok("KONTROLSUZ tabloda ref_delta YOK", "ref_delta" not in _t2.columns)
ok("ve sebebi yazili", "uydurma" in str(_b2.get("sebep", "")).lower())

# ===========================================================================
baslik("3) IKI YOL BIRBIRINE KARISMIYOR")
ok("isaretleme once DOGRUDAN tabloyu ariyor",
   "dogrudan_tablo(yan, kok, ana)" in K_CH
   and K_CH.index("dogrudan_tablo(yan, kok, ana)")
   < K_CH.index("ydf = hedef_tablosu(yan, kok)"))
ok("ana hedef ACIKCA gecirilebiliyor (ortuk degil)",
   "ana: Optional[str] = None" in K_CH)
ok("hangi hedefin dogrudan olculdugu OZETTE",
   'ozet["dogrudan"]' in K_CH)
ok("tablo nereden geldigini TASIYOR",
   '"dogrudan_yerlestirme"' in K_CH)
ok("asama 6 ikisini AYRI yaziyor",
   "DOGRUDAN yerlestirilerek olculen" in K_A6
   and "BIRLESTIRILEN" in K_A6)
ok("sonuc sayfasi ikisini AYRI yaziyor",
   "DOĞRUDAN yerleştirildi" in K_A7
   and "doğrudan yerleştirme YAPILMADI" in K_A7)
ok("birlestirme icin 'olcum degildir' deniyor",
   "ölçüm değildir" in K_A7 and "tesadüfe" in K_A7)

# ===========================================================================
baslik("4) GERCEK VERIYLE: 'olculmedi' -> 'olculdu' (asil olcum)")
_y = GECICI / "isaret"
shutil.rmtree(_y, ignore_errors=True)
(_y / "egfr" / "results").mkdir(parents=True)
_ana = pd.DataFrame({
    "ligand_id": [f"L{i}" for i in range(1, 11)],
    "vina_affinity": [-9.0 - i * 0.1 for i in range(10)],
})
_eski_kok = getattr(config, "ROOT", None)
config.ROOT = _y
import capraz_hedef as CH          # noqa: E402
_eski_hk = CH.hedef_kokleri
CH.hedef_kokleri = lambda kok=None: Path(kok) if kok else _y
try:
    _d1, _o1 = CH.yan_hedef_isaretle(_ana, ["ache", "maob"], kok=_y,
                                     ana="egfr")
    ok("ESKI YOL: hicbir yan hedefe bakilamiyor", _o1["bakilan"] == [])
    ok("ESKI YOL: her aday 'hic olculmedi'",
       _o1["n_hic_olculmeyen"] == len(_ana),
       f"{_o1['n_hic_olculmeyen']} / {_o1['n_aday']}")
    ok("ESKI YOL: atlanma sebebi yazili",
       all("kosum yok" in v for v in _o1["atlanan"].values()))

    for _h, _ref in (("ache", -8.5), ("maob", -9.4)):
        pd.DataFrame({
            "ligand_id": _ana["ligand_id"],
            "vina_affinity": _ana["vina_affinity"],
            "ref_vina": _ref,
            "ref_delta": (_ana["vina_affinity"] - _ref).round(3),
        }).to_csv(_y / "egfr" / "results" / YK.tablo_adi(_h), index=False)
    _d2, _o2 = CH.yan_hedef_isaretle(_ana, ["ache", "maob"], kok=_y,
                                     ana="egfr")
    ok("DOGRUDAN: iki hedef de olculdu", _o2["dogrudan"] == ["ache", "maob"])
    ok("DOGRUDAN: hic olculmeyen aday KALMADI",
       _o2["n_hic_olculmeyen"] == 0)
    ok("DOGRUDAN: her aday TAM olculdu",
       _o2["n_tam_olculen"] == len(_ana),
       f"{_o2['n_tam_olculen']} / {_o2['n_aday']}")
    ok("DOGRUDAN: kapsam her hedefte tam",
       all(v == len(_ana) for v in _o2["olcum_kapsami"].values()),
       str(_o2["olcum_kapsami"]))
    ok("DORT DURUM AYRIMI KORUNUYOR (A21/kusur 31)",
       set(_d2["yan_hedef_durum"]) <= {"olculdu_uyari", "olculdu_temiz",
                                       "kismen_olculdu", "olculmedi"}
       and "olculmedi" not in set(_d2["yan_hedef_durum"]),
       str(_d2["yan_hedef_durum"].value_counts().to_dict()))
finally:
    CH.hedef_kokleri = _eski_hk
    if _eski_kok is not None:
        config.ROOT = _eski_kok

# ===========================================================================
baslik("5) KAYIT: ortam, siralama etkisi, calisma bicimleri")
ok("iki ek analiz kayitli", set(EK.EKLER) == {"cnn", "yan_hedef"})
ok("yan hedef ISLEMCI isi", EK.EKLER["yan_hedef"]["ortam"] == "islemci")
ok("CNN GPU isi", EK.EKLER["cnn"]["ortam"] == "gpu")
ok("yan hedef siralamayi DEGISTIRMIYOR",
   EK.EKLER["yan_hedef"]["siralamayi_degistirir"] is False)
ok("CNN siralamayi DEGISTIRIYOR",
   EK.EKLER["cnn"]["siralamayi_degistirir"] is True)
ok("yan hedef iki bicimi de destekliyor",
   set(EK.EKLER["yan_hedef"]["bicimler"]) == {"ayni", "ayri"})
ok("CNN yalnizca ayri kosumda", EK.EKLER["cnn"]["bicimler"] == ("ayri",))
ok("CNN'in neden ayri oldugu YAZILI",
   "1,9 GB" in EK.EKLER["cnn"]["ayri_sebebi"])
ok("aralik EK ANALIZE gore degisiyor",
   EK.araligi("cnn")["basla"] == 5 and EK.araligi("yan_hedef")["basla"] == 6,
   "yan hedef yerlestirmesi numarali asama DEGIL")
ok("yan hedef betigi asama 6'dan ONCE kosuyor",
   EK.asama_oncesi_betik({"skorlama": "yan_hedef"}, 6)
   == "yan_hedef_kosumu.py"
   and EK.asama_oncesi_betik({"skorlama": "yan_hedef"}, 5) is None)
ok("ortamlar defterleriyle birlikte kayitli",
   EK.ORTAMLAR["islemci"]["defter"] == "BASLA.ipynb"
   and EK.ORTAMLAR["gpu"]["defter"] == "BASLA_GPU.ipynb")

# ===========================================================================
baslik("6) 'AYNI / AYRI' SECIMI -- eski sayfa bugunku davranisi aliyor")
_u: list = []
ok("alan yoksa bos sozluk", EK.bicimleri_dogrula(None, _u) == {} and not _u)
ok("alan YOKKEN yan hedef ANA KOSUMDA kosar",
   EK.ayni_kosumda_mi(None, "yan_hedef") is True,
   "eski sayfa davranis degistirmiyor")
ok("'ayri' secilince ana kosumda kosmaz",
   EK.ayni_kosumda_mi({"yan_hedef": "ayri"}, "yan_hedef") is False)
ok("CNN hicbir zaman ana kosumda kosmaz",
   EK.ayni_kosumda_mi(None, "cnn") is False)
_u = []
ok("desteklenmeyen bicim UYARIYA yaziliyor, atilmiyor",
   EK.bicimleri_dogrula({"cnn": "ayni"}, _u) == {} and len(_u) == 1
   and "desteklemiyor" in _u[0])
_u = []
ok("taninmayan ek analiz UYARIYA yaziliyor",
   EK.bicimleri_dogrula({"xx": "ayni"}, _u) == {} and len(_u) == 1
   and "taninmadi" in _u[0])
_u = []
ok("nesne degilse yok sayiliyor ama sessiz degil",
   EK.bicimleri_dogrula("dize", _u) == {} and len(_u) == 1)
ok("REDDETME ile ATMA farkinin gerekcesi kodda",
   "Sebep farkı" in K_EK or "Sebep farki" in K_EK)

# ===========================================================================
baslik("7) ISCI: ne zaman kosuyor, dusunce ne oluyor")
ok("isci yan hedef betigini taniyor", "yan_hedef_kosumu.py" in K_ISCI)
ok("ana kosumda asama 4'ten SONRA",
   "if no == 4 and yan and not _ek and _yan_ayni:" in K_ISCI)
ok("ek kosumda kendi asamasindan ONCE",
   "EK.asama_oncesi_betik(_ek, no)" in K_ISCI)
ok("'ayri' secilince BU KOSUMDA yapilmadigi yaziliyor",
   "BU KOSUMDA YAPILMADI" in K_ISCI)
ok("dusunce kosum durmuyor (zorunlu=False)",
   "zorunlu=False" in K_ISCI)
ok("ama dustugu SESSIZ kalmiyor",
   "dogrudan yerlestirme KOSAMADI" in K_ISCI)
ok("yan hedef istenip hedef gelmezse de sessiz kalmiyor",
   "HICBIR yan hedef" in K_ISCI)
ok("isci notlari DOGRUDAN kumesinden aliyor",
   "yan_hedef_durust_notlar(dogrudan=True)" in K_ISCI)

# ===========================================================================
baslik("8) KOSUMU DURDURMAYAN ama SONUCU DEGISTIREN eksikler (olculdu)")
ok("ikinci tablo devam_paketi'nde",
   "ASAMA_SONUCU_DEGISTIREN_GIRDILER" in K_DEVAM)
ok("asama 6 icin ADMET dosyasi kayitli",
   "results/cmnpd_admet_full.csv" in K_DEVAM)
ok("etkisi YAZILI (BBB bileseni duser)",
   "BBB bileseni konsensusten DUSER" in K_DEVAM)
ok("ureten asama da yazili", "asama 2 uretir" in K_DEVAM)
ok("olcumun kendisi kodda anlatiliyor",
   "IKI bilesenle kurdu" in K_DEVAM)
ok("kosumu DURDURMUYOR, uyari uretiyor",
   "DURDURMAZ" in K_DEVAM and "UYARI" in K_DEVAM)
ok("adim_araligi bu tabloyu okuyor",
   "sonucu_degistiren_eksikler" in K_AA)
ok("isci uyariyi yaziyor",
   "SONUC FARKLI olacak" in K_ISCI)

# ===========================================================================
baslik("9) SAYFA: 'Ek analizler' sekmesi")
ok("sekme HTML'de", 'data-sekme="Ek analizler"' in K_HTML)
_pea = panel_etiketi("panel-ek-analiz")
ok("sekmenin rozeti var",
   'data-rozet="1"' in _pea and 'class="sekme-bolum"' in _pea
   and 'data-sekme="Ek analizler"' in _pea)
ok("sekme 'Tara' ile 'Sonuclar' arasinda",
   K_HTML.index('id="panel-tara"') < K_HTML.index('id="panel-ek-analiz"')
   < K_HTML.index('id="panel-sonuc"'))
_bolme = K_HTML.split('id="panel-ek-analiz"')[1].split("</section>")[0]
ok("KURAL (i): yan hedef SECIMI sekmede YINELENMIYOR",
   'name="yan"' not in _bolme,
   "iki kopya birbirinden ayrisirdi")
ok("sekme 'Tara'ya yonlendiriyor",
   "&ldquo;Tara&rdquo; sekmesinde" in _bolme)
ok("'Tara'daki bolme de sekmeye yonlendiriyor",
   'id="ek-analize-git"' in K_HTML)
ok("kural gerekcesi HTML'de yazili", "KURAL (i)" in K_HTML)
ok("KURAL (iii): sekme adi adrese yazilmiyor",
   "ADRESE YAZILMIYOR" in K_HTML)
ok("liste KAYITTAN kuruluyor (elle yazilmiyor)",
   "ek_analizleri_kur" in K_JS and "kayit.ekler" in K_JS)
ok("kayit yoksa UYDURMA liste gosterilmiyor",
   "Uydurma bir liste" in K_JS)
ok("tek bicim varsa radyo KONMUYOR",
   "bicimler.length > 1" in K_JS and "bicimler.length === 1" in K_JS,
   "tek secenekli radyo secim yaptigini sandirirdi")
ok("sayfada innerHTML yok (A43 kurali)", "innerHTML" not in K_JS)

# ===========================================================================
baslik("10) KURAL (ii): gizli ayar SESSIZ kalmiyor (A33)")
ok("sekme basliginda rozet var", "ek_analiz_rozetini_yenile" in K_JS)
ok("'N ayar degisti' yaziyor", "ayar değişti" in K_JS)
ok("'Ne olacak?' kutusunda da yaziyor",
   "varsayılandan farklı" in K_JS)
ok("hangi ayarlar oldugu TEK TEK yazili",
   "_degisen.join" in K_JS)
ok("sekme.js artik BIRDEN COK rozet tasiyabiliyor",
   "g.rozetler" in K_SEKME)
ok("eski cagrilar bozulmadi (g.rozet ILK rozet)",
   "if (!g.rozet) g.rozet = r;" in K_SEKME)
ok("rozet sekme adiyla secilebiliyor",
   "function rozet(grup_adi, metin, sekme_adi)" in K_SEKME)

# ===========================================================================
baslik("11) SAYFA: is bitince hangi ek kosumlar teklif ediliyor")
ok("ayri kosabilen EK ANALIZLERIN HEPSI teklif ediliyor",
   "ayrilabilir" in K_JS and 'b.includes("ayri")' in K_JS)
ok("ana kosumda ayni oturumda kosmus olan TEKRAR teklif edilmiyor",
   'ek_analiz_secim[k] === "ayni"' in K_JS,
   "yapilmis isi yapilmamis gibi gostermek olurdu")
ok("her ek analizin KENDI dugmesi var",
   "ek_kosumu_birak(anahtar)" in K_JS)
ok("defter ek analizin ORTAMINA gore aciliyor",
   '_ek2.ortam === "gpu"' in K_JS and "GPU gerekmez" in K_JS)
ok("yan hedef ek kosumunda HEDEFLER de gonderiliyor",
   'skorlama === "yan_hedef"' in K_JS
   and "yan_hedefler_degeri() || []" in K_JS)

# ===========================================================================
baslik("12) KAYIT -> SAYFA (tek kaynak gercekten isliyor)")
if JSON_YOL.exists():
    _kat = json.loads(JSON_YOL.read_text(encoding="utf-8"))
    _ea = _kat.get("ek_analizler") or {}
    ok("`ek_analizler` kaydi uretilmis", bool(_ea))
    ok("iki ek analiz de kayitta",
       set(_ea.get("ekler") or {}) == {"cnn", "yan_hedef"})
    ok("bicimler kayitta", set(_ea.get("bicimler") or {}) == {"ayni", "ayri"})
    ok("ortamlar kayitta", set(_ea.get("ortamlar") or {})
       == {"islemci", "gpu"})
    ok("kayittaki bicimler modulunkiyle AYNI",
       tuple(_ea["ekler"]["yan_hedef"]["bicimler"])
       == EK.EKLER["yan_hedef"]["bicimler"])
    ok("yan hedef notlari DOGRUDAN yolu anlatiyor",
       any("DOĞRUDAN yerleştirir" in n
           for n in (_kat.get("yan_hedef_notlari") or [])))
    ok("sayfada artik 'sure EKLEMEZ' yazmiyor",
       not any("EKLEMEZ" in n
               for n in (_kat.get("yan_hedef_notlari") or [])),
       "yerlestirme gercekten sure ekliyor")
    ok("sure icin UYDURMA sayi yok, olculen sayi kosullariyla var",
       any("ölçülmedi" in n and "87,5" in n
           for n in (_kat.get("yan_hedef_notlari") or [])))
else:
    ok("kayit dosyasi var", False, str(JSON_YOL))

# ===========================================================================
baslik("13) KUNYE: bu sonuc KAC kosumda uretildi (A71 madde 8-iii)")
# Arat onayladi (25 Aralik 2026, 15:09): dosya tek kosumun urunu gibi
# dursun ama kunyede bir satir kalsin. Satir ayrica OLCULEN bir kusuru
# kapatiyor: ek kosumda asama 0 yeniden kosuyor ve kendi ozetini yaziyor,
# bu yuzden kunyedeki "Kosum tarihi" SESSIZCE ek kosumun tarihi oluyordu.
_kk = GECICI / "kunye"
shutil.rmtree(_kk, ignore_errors=True)
_kk.mkdir(parents=True)
ok("ek kosum YOKKEN satir HIC cikmiyor",
   EK.kunye_satiri([]) is None,
   "her sonuca '1 kosum' yazmak gurultu olurdu")
ok("kayit dosyasi yoksa bos liste", EK.kosum_kaydini_oku(_kk) == [])
_l1 = EK.kosumu_kaydet(_kk, "yan_hedef")
ok("kayit diske yazildi", (_kk / EK.KOSUM_KAYDI_ADI).is_file())
_s1 = EK.kunye_satiri(_l1, "2026-12-23 16:18:32")
ok("satir ANA kosumun tarihini yaziyor", "2026-12-23 16:18:32" in _s1)
ok("satir EK kosumu adiyla yaziyor",
   EK.EKLER["yan_hedef"]["ad"] in _s1)
ok("satir ek kosumun ORTAMINI yaziyor", "İşlemci" in _s1)
ok("satir 'iki kosum' diyor", "iki koşumda üretildi" in _s1)
_l2 = EK.kosumu_kaydet(_kk, "cnn")
_s2 = EK.kunye_satiri(_l2, "2026-12-23 16:18:32")
ok("ZINCIR: ikinci ek kosum EKLENIYOR, ezmiyor", len(_l2) == 2)
ok("ZINCIR: satir 'uc kosum' diyor", "üç koşumda üretildi" in _s2)
ok("ZINCIR: iki ek kosum da yazili",
   EK.EKLER["yan_hedef"]["ad"] in _s2 and EK.EKLER["cnn"]["ad"] in _s2)
ok("ana tarih bilinmiyorsa UYDURMUYOR",
   "yazmıyor" in (EK.kunye_satiri(_l2) or ""))
ok("bozuk kayit kosumu DURDURMUYOR",
   ((_kk / EK.KOSUM_KAYDI_ADI).write_text("{bozuk", encoding="utf-8") or True)
   and EK.kosum_kaydini_oku(_kk) == [])
ok("ana kosumun tarihi kayitta IKINCI KEZ tutulmuyor",
   "PLATFORM_ASAMALARI" in K_EK,
   "iki liste zamanla ayrisirdi (A48)")

K_A7b = (PROJE / "src" / "07_yayinla.py").read_text(encoding="utf-8")
ok("asama 7 kaydi okuyor", "kosum_kaydini_oku(config.LOG_DIR)" in K_A7b)
ok("EK KOSUMDA asama 0'in ozeti kullanilmiyor",
   'if s0.get("platform") and not ek_kosum_mu:' in K_A7b,
   "yoksa kunye ana kosumun tarihini kaybediyordu")
ok("kusur kodda OLCUMUYLA yazili", "2026-12-25 gosteriyordu" in K_A7b)
ok("kunyede satir var", '("Kaç koşumda üretildi"' in K_A7b)
ok("isci kaydi ek kosumun BASINDA yaziyor",
   "EK.kosumu_kaydet(" in K_ISCI
   and K_ISCI.index("EK.kosumu_kaydet(") < K_ISCI.index("for no, betik"))
ok("kayit yazilamazsa kosum durmuyor ama sessiz de kalmiyor",
   "Ek kosum kaydi yazilamadi" in K_ISCI)

# ===========================================================================
baslik("14) TEK, EKSIKSIZ SON DOSYA (A71 madde 8) -- olculuyor")
# Ek kosumun sonuc zip'i, ana kosumun zip'indeki HER SEYI tasimali;
# yoksa kullanicinin iki dosyayi birlikte saklamasi gerekirdi.
import devam_paketi as _DP            # noqa: E402
_td = GECICI / "tamdosya"
shutil.rmtree(_td, ignore_errors=True)
_ANA, _H = _td / "ana", "egfr"
for _d in ("results/consensus_ranking.csv", "results/docking_results.csv",
           "results/cmnpd_admet_full.csv", "results/top10_summary.md",
           "figures/02_bbb_funnel.png", "site/index.html", "site/veri.json",
           "site/cizimler/01-X.svg", "logs/04_docking_summary.json",
           "logs/06_consensus_ranking.log",
           "interim/dl_selected_candidates.csv",
           "docking/docking_poses_best.sdf", "docking/docking_poses_top3.sdf",
           "docking/interactions.json", "docking/grid_box.json",
           "docking/receptor_clean.pdb", "docking/ligand_AQ4_crystal.sdf",
           "docking/poses/L1_out.pdbqt", "docking/plip/rapor.txt",
           "docking/complexes/L1.pdb"):
    _p = _ANA / _H / _d
    _p.parent.mkdir(parents=True, exist_ok=True)
    _p.write_text("x", encoding="utf-8")

_ana_sonuc = sorted(a for a, _ in _DP.icindekiler(_ANA, _H, "sonuc"))
_ana_kosum = sorted(a for a, _ in _DP.icindekiler(_ANA, _H, "kosum"))
ok("ana kosumun sonuc zip'i dolu", len(_ana_sonuc) >= 15,
   f"{len(_ana_sonuc)} dosya")
# EK KOSUM: sunucudaki devam paketi yeni bir agaca aciliyor.
_EKK = _td / "ek"
for _ad in _ana_kosum:
    _p = _EKK / _ad
    _p.parent.mkdir(parents=True, exist_ok=True)
    _p.write_text("x", encoding="utf-8")
for _yeni in ("results/" + EK.ONCEKI_SIRALAMA_ADI,
              "logs/" + EK.KOSUM_KAYDI_ADI):
    _p = _EKK / _H / _yeni
    _p.parent.mkdir(parents=True, exist_ok=True)
    _p.write_text("x", encoding="utf-8")
_ek_sonuc = sorted(a for a, _ in _DP.icindekiler(_EKK, _H, "sonuc"))
_eksik = [a for a in _ana_sonuc if a not in _ek_sonuc]
ok("ANA zip'teki HER DOSYA ek kosumun zip'inde de var", not _eksik,
   "eksik: " + ", ".join(_eksik[:4]) if _eksik
   else f"{len(_ana_sonuc)} dosyanin {len(_ana_sonuc)}'i")
ok("ek kosumun zip'i ustune ESKI SIRALAMAYI da tasiyor",
   any(a.endswith(EK.ONCEKI_SIRALAMA_ADI) for a in _ek_sonuc))
ok("ve kosum kaydini", any(a.endswith(EK.KOSUM_KAYDI_ADI)
                           for a in _ek_sonuc))
ok("PLIP ve complexes ZATEN sonuc zip'inde degildi (kayip sayilmaz)",
   not any("/plip/" in a or "/complexes/" in a for a in _ana_sonuc))

# ===========================================================================
baslik("15) 'GELISMIS' SEKMESI (A71 madde 6, Arat'in karari)")
_tara = K_HTML[K_HTML.index('id="panel-tara"'):
               K_HTML.index('id="panel-ek-analiz"')]
_gel = K_HTML[K_HTML.index('id="panel-gelismis"'):
              K_HTML.index('id="panel-sonuc"')]
ok("sekme var", 'data-sekme="Gelişmiş"' in K_HTML)
_pge = panel_etiketi("panel-gelismis")
ok("sekmenin rozeti var",
   'data-rozet="1"' in _pge and 'class="sekme-bolum"' in _pge
   and 'data-sekme="Gelişmiş"' in _pge)
ok("sekme 'Ek analizler' ile 'Sonuclar' arasinda",
   K_HTML.index('id="panel-ek-analiz"') < K_HTML.index('id="panel-gelismis"')
   < K_HTML.index('id="panel-sonuc"'))
ok("KURAL (i): A69 test secimi artik 'Tara'da DEGIL",
   'id="kapi-liste"' not in _tara and 'id="admet-liste"' not in _tara)
ok("KURAL (i): A68 adim araligi artik 'Tara'da DEGIL",
   'id="adim-alani"' not in _tara)
ok("ikisi de 'Gelismis' sekmesinde",
   'id="kapi-liste"' in _gel and 'id="adim-alani"' in _gel)
ok("KURAL (i): 'Tara'da YONLENDIRME var", 'id="gelismise-git"' in _tara)
ok("sekmeden 'Tara'ya donus var", 'id="taraya-don"' in _gel)
ok("KURAL (iv): panel VARSAYILAN KAPALI",
   "<details id=\"gelismis-testler\">" in _gel
   and "<details id=\"gelismis-testler\" open" not in _gel)
ok("KURAL (ii): sekme basliginda rozet",
   '"Gelişmiş");' in K_JS and "ayar değişti" in K_JS)
ok("KURAL (ii): 'Ne olacak?' kutusunda da yaziyor",
   "“Gelişmiş” sekmesinde varsayılandan farklı" in K_JS)
ok("hangi ayarlar oldugu TEK TEK yazili (sayi degil)",
   "gelismis_degisenler" in K_JS and "_gel.join" in K_JS)
ok("ayar adlari kayittan geliyor (elle yazilmiyor)",
   "testler_kaydi.kapilar" in K_JS and "adim_kaydi.adimlar" in K_JS)
ok("'Ne olacak?' kutusu hala 'Tara' sekmesinde",
   'id="ne-olacak"' in _tara,
   "'Sifreli gonder'e basilan yerde gorunmeli")
ok("ayar degisince kutu da yenileniyor",
   K_JS.count("gelismis_rozeti_yenile(); ne_olacak_yenile();") >= 4)

# ===========================================================================
baslik("16) ESKI IS 'YERINE YENISI GECTI' DIYE ISARETLENIYOR")
ok("kutu 'Sonuclar' sekmesinde", 'id="yerine-yenisi"' in K_HTML
   and K_HTML.index('id="panel-sonuc"') < K_HTML.index('id="yerine-yenisi"')
   < K_HTML.index('id="sonuc-bos"'))
ok("kutu VARSAYILAN GIZLI", 'id="yerine-yenisi" role="note"' in K_HTML
   and 'class="kart uyari gizli" id="yerine-yenisi"' in K_HTML)
ok("ek kosum birakilinca aciliyor",
   "yerine_yenisini_isaretle(j.dize, skorlama)" in K_JS)
ok("indirilecek DOGRU dosyanin hangisi oldugu yazili",
   "İNDİRİLECEK DOĞRU DOSYA" in K_JS)
# A72/2: ikisi de metnin YAZILISINI sabitliyordu. Birincide cumle `T()`
# ile sarilinca "ek koşum bitmeyebilir" iki satira bolundu; ikincide rozet
# METNI `T()`ye girdi, ama sekmenin KIMLIGI ("Sonuçlar") el degmeden
# duruyor -- asil olculecek olan da o.
ok("eski sonuc EKRANDAN KALDIRILMIYOR (ek kosum bitmeyebilir)",
   '"yerine.dogru-dosya"' in K_JS and "bitmeyebilir" in K_JS)
ok("'Sonuclar' sekmesine de rozet dusuyor",
   '"yerine yenisi geçti"' in K_JS and '"Sonuçlar")' in K_JS)
ok("ana kosumun dizesini silmeme uyarisi duruyor",
   "Ana koşumun dizesini SİLME" in K_JS)

# ===========================================================================
baslik("17) ELLE YUKLEME YOLU (A71 madde 8) -- gercek paketle olculuyor")
# Ek kosum normalde ana kosumun devam paketini SUNUCUDAN okuyor; o paket
# isin 7 gunluk suresi dolunca siliniyor. 7 gunu gecmis bir is ya da
# baska bir bilgisayarda indirilmis bir sonuc icin elle yol gerekiyor.
_ornek_zip = PROJE / "docs" / "ornek" / "sonuc-paketi.zip"
ok("iki duzen de taniniyor",
   hasattr(_DP, "zip_duzeni") and hasattr(_DP, "sonuc_zipini_ac"))
if _ornek_zip.is_file():
    ok("indirilen SONUC paketi 'sonuc' duzeni olarak taniniyor",
       _DP.zip_duzeni(_ornek_zip) == "sonuc")
    _ey = GECICI / "elle"
    shutil.rmtree(_ey, ignore_errors=True)
    _ey.mkdir(parents=True)
    _b = _DP.sonuc_zipini_ac(_ornek_zip, _ey, "egfr")
    ok("gercek paket aciliyor", _b["dosya_sayisi"] > 50,
       f"{_b['dosya_sayisi']} dosya, {_b['boyut']/1e6:.1f} MB")
    ok("EK KOSUMUN istedigi asamalar bu dosyadan SURULEBILIYOR",
       set(EK.araligi("cnn").values()) <= set(
           _b["devam_edilebilir_asamalar"] + [7]),
       str(_b["devam_edilebilir_asamalar"]))
    for _g in ("results/docking_results.csv", "docking/docking_poses_best.sdf",
               "docking/receptor_clean.pdb", "docking/grid_box.json"):
        ok(f"  {_g} acildi", (_ey / "egfr" / _g).is_file())
    ok("interim/ YOK (durust sinir: asama 1-4 bu dosyadan kosturulamaz)",
       not (_ey / "egfr" / "interim").exists())
else:
    ok("ornek paket var", False, str(_ornek_zip))

# GUVENLIK: yuklenen zip GUVENILMEZ girdi.
import zipfile as _zf2                                    # noqa: E402
_kz = GECICI / "kotu"
shutil.rmtree(_kz, ignore_errors=True)
_kz.mkdir(parents=True)
_kotu = _kz / "kotu.zip"
with _zf2.ZipFile(_kotu, "w") as _z:
    _z.writestr("../../kacti.csv", "x")
    _z.writestr("results/../../kacti2.csv", "x")
    _z.writestr("C:/kacti3.csv", "x")
    _z.writestr("results/kotu.exe", "x")
    _z.writestr("results/iyi.csv", "x")
_bk = _DP.sonuc_zipini_ac(_kotu, _kz / "varis", "egfr")
ok("yol kacisi ENGELLENIYOR", _bk["yazilan"] == ["results/iyi.csv"],
   f"yazilan: {_bk['yazilan']}")
ok("izinsiz uzanti ENGELLENIYOR",
   any(a.endswith(".exe") for a in _bk["atlanan"]))
ok("kok disina HICBIR dosya cikmadi",
   not list(_kz.glob("kacti*")) and not list(_kz.glob("**/kacti*")))

K_ISCI2 = (PROJE / "src" / "is_isci.py").read_text(encoding="utf-8")
ok("isci --ana-paket alıyor", '"--ana-paket"' in K_ISCI2)
ok("elle paket varsa SUNUCUYA HIC GIDILMIYOR",
   "if isci.ana_paket is not None:" in K_ISCI2
   and K_ISCI2.index("if isci.ana_paket is not None:")
   < K_ISCI2.index('kod = str(ek["ana_is"])'))
ok("dosya SUNUCUYA GITMIYOR, gerekcesi yazili",
   "sunucuya hic\n    gitmiyor" in K_ISCI2
   or "DOSYA SUNUCUYA GITMIYOR" in K_ISCI2)
ok("sunucudaki paket yoksa ELLE YOL oneriliyor",
   "ELLE YOL:" in K_ISCI2)
ok("yanlis dosya yuklenirse sebebi yaziliyor",
   "ne SONUC paketine ne DEVAM paketine benziyor" in K_ISCI2)
ok("bos/bitmemis paket REDDEDILIYOR",
   "hicbir asama surulemiyor" in K_ISCI2)
ok("elle yol kosumun UYARILARINA giriyor",
   "ELLE YUKLENEN dosyadan acildi" in K_ISCI2,
   "sonucu okuyan, paketin nereden geldigini bilmeli")

import json as _js2                                        # noqa: E402
for _nb in ("BASLA.ipynb", "BASLA_GPU.ipynb"):
    _kay = _js2.loads((PROJE / "notebooks" / _nb).read_text(encoding="utf-8"))
    _h = "".join(_kay["cells"][1]["source"])
    ok(f"{_nb}: dosya kutusu var", "ana_kosum_zip" in _h)
    ok(f"{_nb}: isciye --ana-paket gecirilyor", "--ana-paket" in _h)
    ok(f"{_nb}: yol yanlissa ISCI BASLAMADAN soyluyor",
       "Yazdigin dosya yok" in _h)
    ok(f"{_nb}: dosyanin sunucuya gitmedigi yaziyor",
       "SUNUCUYA GITMEZ" in _h or "sunucuya gitmez" in _h)

# UCTAN UCA: sunucu KASITLI olarak patlayici yapiliyor. Paket yine de
# acilirsa, "dosya sunucuya gitmiyor" iddiasi KANITLANMIS olur -- koda
# bakarak degil, kosturarak.
sys.path.insert(0, str(PROJE / "src"))
import is_isci as _W                                       # noqa: E402

_ck = GECICI / "cli"
shutil.rmtree(_ck, ignore_errors=True)
_ck.mkdir(parents=True)


class _PatlayiciSunucu:
    adres = "http://127.0.0.1:1/BURAYA-GIDILMEMELI"

    def ara_paket_al(self, *a, **k):
        raise AssertionError("sunucuya gidildi")

    def paket_al(self, *a, **k):
        raise AssertionError("sunucuya gidildi")


if _ornek_zip.is_file():
    _satir = []
    _i = _W.Isci(_PatlayiciSunucu(), b"\0" * 32, PROJE / "src", _ck,
                 hizli=True, gnina=False, gunluk=_satir.append,
                 ana_paket=_ornek_zip)
    try:
        _bb = _W.ana_isin_paketini_al(
            _i, "egfr", {"skorlama": "cnn", "ana_is": "ABCD1234",
                         "ana_anahtar": "x" * 26})
        ok("UCTAN UCA: sunucuya HIC gidilmeden paket acildi",
           _bb.get("elle") is True and _bb["dosya_sayisi"] > 50,
           f"{_bb['dosya_sayisi']} dosya")
        ok("  isci ne yaptigini EKRANA yaziyor",
           any("ELLE YUKLENEN" in x for x in _satir))
        ok("  'sunucuya gidilmiyor' ekranda",
           any("Sunucuya gidilmiyor" in x for x in _satir))
        ok("  surulebilen asamalar ekranda",
           any("surulebilen asamalar" in x for x in _satir))
        ok("  dürüst sinir kosumun UYARILARINA girdi",
           any("ELLE YUKLENEN dosyadan acildi" in u for u in _i.uyarilar))
    except AssertionError:
        ok("UCTAN UCA: sunucuya HIC gidilmeden paket acildi", False,
           "SUNUCUYA GIDILDI")

_bosz = _ck / "bos.zip"
with _zf2.ZipFile(_bosz, "w") as _z:
    _z.writestr("results/bos.csv", "x")
_i2 = _W.Isci(_PatlayiciSunucu(), b"\0" * 32, PROJE / "src", _ck / "b2",
              hizli=True, gnina=False, gunluk=lambda *_: None,
              ana_paket=_bosz)
try:
    _W.ana_isin_paketini_al(_i2, "egfr", {"skorlama": "cnn"})
    ok("BITMEMIS paket reddediliyor", False, "kabul edildi")
except ValueError as _e3:
    ok("BITMEMIS paket reddediliyor",
       "hicbir asama surulemiyor" in str(_e3))
except AssertionError:
    ok("BITMEMIS paket reddediliyor", False, "sunucuya gidildi")

# ===========================================================================
baslik("18) EK KOSUM ZINCIRI (A71 madde 8-iv)")
# is 1 -> is 2 (yan hedef, islemci) -> is 3 (CNN, GPU). Her halka bir
# oncekinin devam paketini okuyor; SON isin sonucu tek dosya oluyor.
_zk = GECICI / "zincir"
shutil.rmtree(_zk, ignore_errors=True)
_IS1, _H2 = _zk / "is1", "egfr"
for _d in ("results/consensus_ranking.csv", "results/docking_results.csv",
           "results/rescoring_results.csv", "results/cmnpd_admet_full.csv",
           "figures/06.png", "site/veri.json",
           "logs/04_docking_summary.json",
           "interim/dl_selected_candidates.csv",
           "docking/docking_poses_best.sdf", "docking/receptor_clean.pdb",
           "docking/grid_box.json", "docking/interactions.json",
           "docking/poses/L1_out.pdbqt", "docking/plip/r.txt"):
    _p = _IS1 / _H2 / _d
    _p.parent.mkdir(parents=True, exist_ok=True)
    _p.write_text("x", encoding="utf-8")
_p1 = sorted(a for a, _ in _DP.icindekiler(_IS1, _H2, "kosum"))
_IS2 = _zk / "is2"
for _a in _p1:
    _p = _IS2 / _a
    _p.parent.mkdir(parents=True, exist_ok=True)
    _p.write_text("x", encoding="utf-8")
for _y in ("results/yan_hedef_docking_ache.csv", "logs/" + EK.KOSUM_KAYDI_ADI):
    _p = _IS2 / _H2 / _y
    _p.parent.mkdir(parents=True, exist_ok=True)
    _p.write_text("x", encoding="utf-8")
_p2 = sorted(a for a, _ in _DP.icindekiler(_IS2, _H2, "kosum"))
ok("IS 2'nin devam paketi IS 1'inkinin her dosyasini tasiyor",
   not [a for a in _p1 if a not in _p2],
   f"{len(_p1)} -> {len(_p2)} dosya")
_IS3 = _zk / "is3"
for _a in _p2:
    _p = _IS3 / _a
    _p.parent.mkdir(parents=True, exist_ok=True)
    _p.write_text("x", encoding="utf-8")
_sur3 = _DP.devam_edilebilir_asamalar(_IS3, _H2)
ok("IS 3 (CNN) kendi baslangic asamasindan SURULEBILIYOR",
   EK.araligi("cnn")["basla"] in _sur3, f"surulebilen: {_sur3}")
for _g in ("docking/docking_poses_best.sdf", "docking/receptor_clean.pdb",
           "docking/grid_box.json"):
    ok(f"  GNINA'nin ihtiyaci zincirin sonunda duruyor: {_g}",
       (_IS3 / _H2 / _g).is_file())

ok("ek kosum da her asamadan sonra devam paketi birakiyor",
   "devam_paketi_yaz(isci, hedef)" in K_ISCI2,
   "yoksa zincirin ikinci halkasi okunamazdi")
ok("ZINCIR ARTIK GIZLENMIYOR (kusur: kart ek kosumda bastan kapaniyordu)",
   "const zaten = !!(ozet && ozet.kosum && ozet.kosum.ek_kosum);" not in K_JS)
ok("bu isin KENDI ozeti kosmus analizi dusuruyor",
   "ozet.kosum.ek_kosum.skorlama" in K_JS)
ok("paketin kaydi da dusuruyor (zincirin TUM gecmisi)",
   "paket.ek_kosumlar" in K_JS and "_kosmus.has(k)" in K_JS)
ok("iki kaynagin NEDEN birlikte durdugu yazili",
   "yalnizca son\n  // halkayi bilir" in K_JS)
ok("hepsi kostuysa kart SESSIZCE kaybolmuyor",
   "Ek analizlerin hepsi koştu" in K_JS)
ok("zincirde nerede oldugumuz yaziliyor",
   "Bu sonuç zaten" in K_JS and "Sıradaki ek koşum" in K_JS)
ok("eski (artik YANLIS) aciklama kodda kalmadi",
   "ek kosumun ek kosumu diye bir sey" not in K_JS,
   "kodla celisen yorum, kusurun ta kendisi")
ok("gizlenen dugme geri aciliyor",
   '_dg.classList.remove("gizli")' in K_JS,
   "yoksa ayni sayfada baska bir is acilinca dugme gizli kalirdi")
K_SON = (PROJE / "docs" / "hesapla-sonuc.js").read_text(encoding="utf-8")
ok("paket okuyucu kaydi cikariyor", "ek_kosumlar" in K_SON)
ok("bozuk kayit SESSIZCE 'hic kosmadi' diye okunmuyor",
   "BİLİNMİYOR" in K_SON)

shutil.rmtree(GECICI, ignore_errors=True)

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
