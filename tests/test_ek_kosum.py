#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EK KOŞUM ve AKTİVİTE MODELİ — A70'in regresyon süiti (25 Aralık 2026).

A70 iki ayrı kararı birden uyguluyor:

  (a) **D-MPNN (Chemprop) KULLANILMIYOR.** Aşama 3 Random Forest ile
      koşuyor ve bu bir arıza değil SEÇİM. Eskiden kod chemprop'u kurmaya
      çalışıyor, başaramıyor ve sonuca "fallback" (yedek) diye yazıyordu;
      yayınlanan beş koşumun sayfası da "akış: D-MPNN ön taraması" diyordu.
      İkisi birden yanlıştı: hiçbir koşumda D-MPNN koşmadı.
  (b) **CNN yeniden skorlaması (GNINA) EK KOŞUM oldu.** Ana koşum GPU
      istemiyor; CNN isteyen, ana koşum bittikten sonra GPU'lu bir
      Colab'da ikinci bir iş bırakıyor.

NE SABİTLİYOR — hepsi "yapılmayanı yapılmış göstermek" ailesinden:

  1. **Model adı TEK KAYNAKTAN** (`src/model_motoru.py`). Sayfada,
     README'de ve sonuç sayfasında elle yazılı bir "D-MPNN" kalmıyor.
  2. **Eksik alanlı ek koşum REDDEDİLİR**, sessizce normal koşuma
     düşmez: düşseydi kullanıcının CNN için bıraktığı iş saatlerce
     baştan sona tarama koşturur ve istediği şeyi yapmazdı.
  3. **Ek koşum yerleştirmeyi TEKRARLAMAZ** (aşama 5-7) ve aşama 5
     `--yalniz-gnina` alır; iş kendi aralığını göndermiş olsa bile
     yok sayılır ve SEBEBİ yazılır.
  4. **Ana koşumun sıralaması silinmez.** Aşama 6 dosyayı üzerine
     yazdığı için ek koşum onu önce kopyalıyor; sonuç sayfası iki
     sıralamayı da gösteriyor, eskisi "Gelişmiş" altında ve KAPALI.
  5. **Ana defter artık GPU İSTEMİYOR**, GPU'lu defter ayrı ve
     `BASLA.ipynb`'den TÜRETİLİYOR (iki kopya elle tutulmuyor).

Kullanım: python tests/test_ek_kosum.py <proje kökü>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

GECEN, KALAN = 0, 0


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
sys.path.insert(0, str(PROJE / "src"))

import adim_araligi as AA        # noqa: E402
import ek_kosum as EK            # noqa: E402
import model_motoru as MM        # noqa: E402

K_EK = (PROJE / "src" / "ek_kosum.py").read_text(encoding="utf-8")
K_MM = (PROJE / "src" / "model_motoru.py").read_text(encoding="utf-8")
K_ISCI = (PROJE / "src" / "is_isci.py").read_text(encoding="utf-8")
K_A3 = (PROJE / "src" / "03_dl_screening.py").read_text(encoding="utf-8")
K_A5 = (PROJE / "src" / "05_rescoring.py").read_text(encoding="utf-8")
K_A7 = (PROJE / "src" / "07_yayinla.py").read_text(encoding="utf-8")
K_KURULUM = (PROJE / "src" / "00_setup.py").read_text(encoding="utf-8")
K_AYAR = (PROJE / "src" / "config.py").read_text(encoding="utf-8")
K_HTML = (PROJE / "docs" / "hesapla.html").read_text(encoding="utf-8")
K_JS = (PROJE / "docs" / "hesapla.js").read_text(encoding="utf-8")
K_BICIM = (PROJE / "sunucu" / "IS_BICIMI.md").read_text(encoding="utf-8")
K_BENIOKU = (PROJE / "README.md").read_text(encoding="utf-8")
K_URETEC = (PROJE / "src" / "defter_uret.py").read_text(encoding="utf-8")
JSON_YOL = PROJE / "docs" / "hesapla-hedefler.json"

print("=" * 70)
print("  EK KOSUM ve AKTIVITE MODELI (A70)")
print("=" * 70)

# ===========================================================================
baslik("1) MODEL ADI TEK KAYNAKTAN -- 'D-MPNN' iddiasi kalmadi")
ok("kayittaki ad sade ada cevriliyor",
   MM.sade_ad("rf_morgan_fallback") == MM.RF_ADI,
   MM.sade_ad("rf_morgan_fallback"))
ok("kayit YOKSA uydurmuyor", MM.sade_ad(None) == MM.KAYIT_YOK,
   "bos kayit 'Random Forest' diye okunmuyor")
ok("taninmayan ad AYNEN gecuyor (uydurma yok)",
   MM.sade_ad("chemprop-2.3.1 (D-MPNN)") == "chemprop-2.3.1 (D-MPNN)")
ok("dmpnn_mi: RF icin False", MM.dmpnn_mi("rf_morgan_fallback") is False)
ok("dmpnn_mi: chemprop icin True", MM.dmpnn_mi("chemprop-2.3.1") is True)
ok("karar notu 'KULLANILMIYOR' diyor", "KULLANILMIYOR" in MM.KARAR_NOTU)
ok("asama 7 modul uzerinden yaziyor", "MM.sade_ad(" in K_A7)
ok("asama 7'de elle yazilmis D-MPNN cumlesi YOK",
   "D-MPNN (Chemprop) ön taraması" not in K_A7)
ok("asama 3 modulu kullaniyor", "import model_motoru as MM" in K_A3)
ok("README'de D-MPNN yalnizca 'kullanilmiyor' derken geciyor",
   K_BENIOKU.count("D-MPNN") == 1 and "KULLANILMIYOR" in K_BENIOKU)

# ===========================================================================
baslik("2) CHEMPROP ARTIK DENENMIYOR (kurulum da, asama 3 de)")
ok("ayar dosyasinda anahtar var", "CHEMPROP_DENENSIN" in K_AYAR)
ok("varsayilani KAPALI", "CHEMPROP_DENENSIN = False" in K_AYAR)
ok("asama 3 anahtara bakiyor", "CHEMPROP_DENENSIN" in K_A3)
ok("kurulum anahtara bakiyor", "CHEMPROP_DENENSIN" in K_KURULUM)
ok("kurulum 'ariza degil SECIM' diyor",
   "ariza degil SECIM" in K_KURULUM
   and "bu projede D-MPNN " in K_KURULUM)
ok("asama 3 kapaliyken 'YEDEK MODEL' demiyor",
   "AKTIVITE TAHMINI MODELI" in K_A3,
   "yedek demek, denenip basarisiz olundugunu ima ederdi")

# ===========================================================================
baslik("3) EKSIK ALANLI EK KOSUM REDDEDILIR (sessizce dusmez)")
uy: list = []
ok("alan YOKSA normal kosum", EK.dogrula(None, uy) is None and not uy)
for ham, ad in (({"skorlama": "cnn"}, "ana_is yok"),
                ({"skorlama": "cnn", "ana_is": "A"}, "ana_anahtar yok"),
                ({"ana_is": "A", "ana_anahtar": "K"}, "skorlama yok"),
                ({"skorlama": "yok-boyle", "ana_is": "A",
                  "ana_anahtar": "K"}, "taninmayan skorlama"),
                ("dize", "nesne degil")):
    try:
        EK.dogrula(ham, [])
        ok(f"reddediliyor: {ad}", False, "KABUL EDILDI")
    except ValueError:
        ok(f"reddediliyor: {ad}", True)
tam = {"skorlama": "cnn", "ana_is": "ABC", "ana_anahtar": "KKK"}
ok("tam nesne kabul ediliyor", EK.dogrula(tam, []) is not None)
ok("zorunlu alanlar modulde yazili",
   EK.ZORUNLU_ALANLAR == ("ana_is", "ana_anahtar"))
ok("reddetmenin GEREKCESI kodda yazili",
   "SESSİZCE normal" in K_EK)

# ===========================================================================
baslik("4) EK KOSUM YERLESTIRMEYI TEKRARLAMIYOR")
ar = EK.araligi()
ok("ilk asama 5", ar["basla"] == 5, "yerlestirme (4) tekrarlanmiyor")
ok("son asama ADIM ARALIGINDAN geliyor (elle yazili degil)",
   ar["bitir"] == AA.son_asama() and "son_asama()" in K_EK)
ok("asama 5'e --yalniz-gnina gidiyor",
   EK.bayraklar(tam, 5) == ["--yalniz-gnina"])
ok("baska asamaya bayrak GITMIYOR",
   EK.bayraklar(tam, 6) == [] and EK.bayraklar(tam, 7) == [])
ok("normal kosumda hic bayrak yok", EK.bayraklar(None, 5) == [])
ok("asama 5 bayragi taniyor", "--yalniz-gnina" in K_A5)
ok("asama 5 iki bayrak CAKISIRSA duruyor",
   "yalniz_gnina" in K_A5 and "skip_gnina" in K_A5
   and "SystemExit" in K_A5)
ok("asama 5 PLIP'in kosmadigini YAZIYOR",
   "KOSMADI (--yalniz-gnina)" in K_A5)
ok("asama 5 etkilesimi onceki kosumdan tasidigini kaydediyor",
   "etkilesim_onceki_kosumdan" in K_A5)
ok("isci aralgi GONDERILSE BILE yok sayiyor",
   "EK.araligi(_ek.get(\"skorlama\"))" in K_ISCI
   and "yok sayildi" in K_ISCI,
   "A71: aralik artik EK ANALIZE gore (CNN 5'ten, yan hedef 6'dan)")
ok("isci CNN'i ZORLUYOR (iki celisen bayrak gitmesin)",
   "isci.gnina = True" in K_ISCI and "CNN acildi" in K_ISCI)

# ===========================================================================
baslik("5) GPU KAPISI -- 1,9 GB indirmeden ONCE")
ok("gpu_var_mi uc degerli (True/False/None)",
   EK.gpu_var_mi() in (True, False, None))
ok("ANLASILMIYORSA kosum DURMUYOR",
   EK.gpu_kapisi(tam) is None or EK.gpu_var_mi() is False,
   "anlasilmayani 'yok' saymak calisacak kosumu engellerdi")
ok("normal kosumda kapi yok", EK.gpu_kapisi(None) is None)
ok("sebep 1,9 GB'i soyluyor", "1,9 GB" in EK.GPU_YOK_SEBEBI)
ok("kapi asama 0'DAN ONCE", K_ISCI.index("EK.gpu_kapisi")
   < K_ISCI.index("ortam = isci.ortam_kur"),
   "sonra olsaydi kurulum bosuna kosardi")

# ===========================================================================
baslik("6) ANA KOSUMUN SIRALAMASI SILINMIYOR (Arat'in karari)")
ok("kopya adi tek kaynakta",
   EK.ONCEKI_SIRALAMA_ADI == "consensus_ranking_onceki.csv")
ok("isci asama 6'dan ONCE kopyaliyor", "onceki_siralamayi_sakla" in K_ISCI)
ok("kopyalanamazsa SESSIZ kalmiyor",
   "siralamasi saklanamadi" in K_ISCI)
ok("asama 7 bolumu ciziyor", "onceki_siralama_blogu" in K_A7)
ok("bolum KAPALI aciliyor (details, open YOK)",
   "<details class=\"gelismis-siralama\">" in K_A7
   and "gelismis-siralama\" open" not in K_A7)
ok("hangi bilesenlerle kuruldugu yaziliyor",
   "toplam ağırlık 4,5" in EK.ONCEKI_SIRALAMA_NOTU
   and "2,5" in EK.ONCEKI_SIRALAMA_NOTU)
ok("hangisinin DOGRU oldugu ÖLÇÜLMEDİ deniyor",
   "ÖLÇÜLMEDİ" in EK.ONCEKI_SIRALAMA_NOTU)
ok("dosya yoksa bolum HIC cikmiyor",
   'return ""' in K_A7.split("def onceki_siralama_blogu")[1][:900])

# ===========================================================================
baslik("7) DEFTERLER -- ana defter artik GPU ISTEMIYOR")
ana = json.loads((PROJE / "notebooks" / "BASLA.ipynb")
                 .read_text(encoding="utf-8"))
gpu = json.loads((PROJE / "notebooks" / "BASLA_GPU.ipynb")
                 .read_text(encoding="utf-8"))
ok("ana defterde accelerator YOK", "accelerator" not in ana["metadata"])
ok("ana defterde gpuType YOK", "gpuType" not in ana["metadata"]["colab"])
ok("GPU defteri GPU istiyor", gpu["metadata"].get("accelerator") == "GPU")
ok("GPU defteri T4 istiyor", gpu["metadata"]["colab"].get("gpuType") == "T4")


def _kod(d: dict) -> str:
    return "".join("".join(h["source"]) for h in d["cells"]
                   if h["cell_type"] == "code")


ok("GPU defterinde CNN kutusu ACIK",
   "cnn_yeniden_skorlama = True" in _kod(gpu))
ok("ana defterde CNN kutusu KAPALI",
   "cnn_yeniden_skorlama = False" in _kod(ana))
ok("iki defterin GOVDESI birebir ayni (tek fark CNN kutusu)",
   _kod(gpu).replace("cnn_yeniden_skorlama = True",
                     "cnn_yeniden_skorlama = False") == _kod(ana),
   "iki kopya elle tutulsaydi biri degisince oteki eskirdi")
ok("GPU defteri TURETILIYOR, elle yazilmiyor",
   "BASLA_GPU.ipynb" in K_URETEC and "uret()" in K_URETEC)
ok("uretec beklenen satiri bulamazsa DURUYOR",
   "bulunamadi" in K_URETEC and "SystemExit" in K_URETEC)
ok("GPU defteri ana deftere baglanti veriyor",
   "BASLA.ipynb" in "".join("".join(h["source"]) for h in gpu["cells"]
                            if h["cell_type"] == "markdown"))

# ===========================================================================
baslik("8) SAYFA -- 'Ek skorlamalar' bolmesi ve dugme")
ok("bolme HTML'de", 'id="ek-skorlama-bolme"' in K_HTML)
ok("bolme yan hedeflerle AYNI kartta (Arat'in istegi)",
   K_HTML.index('id="yan-liste"') < K_HTML.index('id="ek-skorlama-bolme"')
   < K_HTML.index("4. Derinlik"))
ok("bolmede ISARETLENEBILIR kutu YOK",
   "<input" not in K_HTML.split('id="ek-skorlama-bolme"')[1]
   .split("</div>")[0],
   "kutu, 'bu kosumda olacak' sanisi uretirdi")
ok("gerekcesi HTML'de yazili", "KUTU YOK, bilerek" in K_HTML)
ok("ek kosum karti HTML'de", 'id="ek-kosum-karti"' in K_HTML)
ok("kart varsayilan GIZLI",
   'id="ek-kosum-karti" class="kart uyari gizli"' in K_HTML)
ok("js bolmeyi kayittan kuruyor", "ek_skorlamalari_kur" in K_JS)
ok("js kayit yoksa bolmeyi GIZLIYOR",
   'if (!ekler.length) { bolme.classList.add("gizli"); return; }' in K_JS)
ok("js ek kosumu YENI IS olarak birakiyor", "ek_kosumu_birak" in K_JS)
ok("gonderilen alanlar: skorlama, ana_is, ana_anahtar",
   "skorlama: skorlama" in K_JS and "ana_is: ana.kod" in K_JS
   and "ana_anahtar: S.base32_kodla" in K_JS)
# A70'te kural "ek kosumun ek kosumu TEKLIF EDILMEZ"di: o zaman zincir
# diye bir tasarim yoktu ve kart, is bir ek kosumsa bastan gizleniyordu.
# A71 madde 8-iv zinciri ISTIYOR (is 1 -> is 2 islemci -> is 3 GPU), yani
# o kural artik gecerli degil. Yerine gecen kural: AYNI ek analiz iki kez
# teklif edilmiyor; kosmus olanlar listeden dusuyor.
ok("AYNI ek analiz iki kez teklif edilmiyor (A71 zinciri)",
   "ozet.kosum.ek_kosum.skorlama" in K_JS and "_kosmus.has(k)" in K_JS)
ok("kart ek kosumda artik BASTAN gizlenmiyor",
   "const zaten =" not in K_JS,
   "A70'in kurali A71 madde 8-iv ile degisti")
ok("hepsi kostuysa SESSIZ kalmiyor", "Ek analizlerin hepsi koştu" in K_JS)
ok("ana isin silinmemesi gerektigi YAZIYOR",
   "Ana koşumun dizesini SİLME" in K_JS)
ok("GPU defterinin adresi ANA DEFTERDEN turetiliyor",
   "colab_gpu_bag" in K_JS and 'replace("BASLA.ipynb", "BASLA_GPU.ipynb")'
   in K_JS, "iki yerde ayri yazilsaydi biri eskirdi")
ok("sayfada innerHTML yok (A43 kurali)", "innerHTML" not in K_JS)

# ===========================================================================
baslik("9) KAYIT -> SAYFA (tek kaynak gercekten ISLIYOR)")
if JSON_YOL.exists():
    kayit = json.loads(JSON_YOL.read_text(encoding="utf-8"))
    ok("`ek_kosum` kaydi uretilmis", "ek_kosum" in kayit)
    ok("`model_motoru` kaydi uretilmis", "model_motoru" in kayit)
    e = kayit.get("ek_kosum", {})
    ok("kayitta 'cnn' var", "cnn" in (e.get("ekler") or {}))
    ok("kayittaki aralik modulunkiyle AYNI", e.get("aralik") == EK.araligi())
    ok("kayittaki model adi modulunkiyle AYNI",
       (kayit.get("model_motoru") or {}).get("ad") == MM.RF_ADI)
    a3 = [a for a in kayit.get("adimlar", []) if a.get("no") == 3]
    ok("adim 3'un teknik adi Random Forest diyor",
       bool(a3) and "Random Forest" in (a3[0].get("teknik") or ""),
       a3[0].get("teknik") if a3 else "adim 3 yok")
    _ham = JSON_YOL.read_text(encoding="utf-8")
    ok("kayitta D-MPNN YALNIZCA 'kullanilmiyor' derken geciyor",
       _ham.count("D-MPNN") == 1
       and "D-MPNN / Chemprop) KULLANILMIYOR" in _ham,
       "iddia olarak gecseydi sayfa yapilmayani vadederdi")
else:
    ok("kayit dosyasi var", False, str(JSON_YOL))

# ===========================================================================
baslik("10) YAYINLANAN SAYFALAR -- yanlis cumle duzeltildi mi")
for ad in ("egfr", "vegfr2", "met", "ache", "maob"):
    y = PROJE / "docs" / ad / "sonuc.html"
    if not y.exists():
        continue
    m = y.read_text(encoding="utf-8")
    ok(f"{ad}: 'akis: D-MPNN on taramasi' cumlesi KALKTI",
       "D-MPNN (Chemprop) ön taraması" not in m)
    ok(f"{ad}: siralama cumlesi duzeldi",
       "D-MPNN tahmini ve ADMET" not in m)
    ok(f"{ad}: 'bu bir D-MPNN DEGIL' cumlesi DURUYOR",
       "D-MPNN DEĞİL" in m,
       "o kosumlar gercekten yedege dustu; tarih silinmiyor")

# ===========================================================================
baslik("11) IS BICIMI BELGESI")
ok("`ek_kosum` semada", "ek_kosum: {...}|yok" in K_BICIM)
ok("alanin kendi bolumu var", "`ek_kosum`, A70" in K_BICIM)
ok("ZORUNLU oldugu yazili", "ZORUNLU ve eksikse iş REDDEDİLİR" in K_BICIM)
ok("istisnanin gerekcesi yazili", "sessizce" in K_BICIM)
ok("8 MB / 20 MB gerekcesi yazili",
   "8 MB" in K_BICIM and "20 MB" in K_BICIM)
ok("sunucunun DEGISMEDIGI yazili", "Sunucu DEĞİŞMEDİ" in K_BICIM)
ok("blob_oku'nun duruma bakmadigi OLCUM olarak yazili",
   "canlı sunucuya" in K_BICIM and "ölçülmedi" in K_BICIM)
ok("anahtarin nerede durdugu yazili", "Anahtar nerede duruyor" in K_BICIM)
ok("GPU kapisi belgede", "GPU kapısı" in K_BICIM)
ok("surumun neden artmadigi yazili",
   K_BICIM.count("Sürüm neden artmadı") >= 3, "A68, A69 ve A70 icin")

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
