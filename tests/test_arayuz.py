#!/usr/bin/env python3
"""
app/ katmanlarinin testi. Gradio'ya DOKUNMAZ; test edilen sey is mantigi:

  1) is_yoneticisi gercek bir alt surec baslatir, ciktisini borudan okur ve
     ayristirir. run_all.py yerine sahte_run_all.py kosar — ama ayristirici,
     borular, iplikler, kilit ve surec oldurme GERCEK koddur.
  2) sonuclar.py diskteki ciktilari okur: eksik dosya, bozuk dosya, var olan
     dosya; SDF blok ayirma; reseptor kirpma; 3B goruntuleyici HTML'i.
  3) Durdurma SUREC AGACINI olduruyor mu (torun surec gercekten oluyor mu).

Kullanim:
  <python> test_arayuz.py <proje_koku>
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

GECEN, KALAN = 0, 0

# Windows konsolu cp1254; arayuz metinlerinde emoji ve "—" var. Testin kendi
# ciktisi yuzunden cokmemesi icin stdout UTF-8'e alinir (urun kodunu degil,
# yalnizca bu testin yazdirmasini ilgilendirir).
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))


def baslik(t: str) -> None:
    print("\n" + "-" * 70)
    print("  " + t)
    print("-" * 70)


# ---------------------------------------------------------------------------
# Hazirlik: gecici proje koku + app/ modulleri
# ---------------------------------------------------------------------------
PROJE = Path(sys.argv[1]).resolve()
SAHTE_KAYNAK = Path(__file__).resolve().parent / "sahte_run_all.py"
if not SAHTE_KAYNAK.exists():
    sys.exit(f"sahte_run_all.py bulunamadi: {SAHTE_KAYNAK}\n"
             "Bu dosya testin yanindadir; tests/ klasorunu eksiksiz kopyala.")
KOK = Path(tempfile.mkdtemp(prefix="gbm_arayuz_test_"))
os.environ["GBM_ROOT"] = str(KOK)
sys.path.insert(0, str(PROJE / "app"))
sys.path.insert(0, str(PROJE / "src"))

import config  # noqa: E402
import is_yoneticisi as IY  # noqa: E402
import sonuclar as SON  # noqa: E402

assert config.PROJECT_ROOT == KOK, f"GBM_ROOT islemedi: {config.PROJECT_ROOT}"
config.ensure_dirs()
print(f"gecici kok: {KOK}")

# run_all.py yerine taklit — ayristirici gercek metin uzerinde sinanir.
# DIKKAT: taklit, testin YANINA degil gecici kokun icine kopyalanir. Daha once
# SAHTE.parent (yani tests/) kullaniliyordu; bu, proje agacina run_all.py
# yaziyor ve tests/ klasorunu kirletiyordu.
TAKLIT_SRC = KOK / "_taklit_src"
TAKLIT_SRC.mkdir(parents=True, exist_ok=True)
SAHTE = TAKLIT_SRC / "sahte_run_all.py"
shutil.copy2(SAHTE_KAYNAK, SAHTE)
IY.SRC_DIR = TAKLIT_SRC
SAHTE_HEDEF = TAKLIT_SRC / "run_all.py"
shutil.copy2(SAHTE, SAHTE_HEDEF)

Y = IY.IsYoneticisi()


def bekle(kosul, saniye: float = 30.0, aralik: float = 0.1,
          yonetici=None) -> bool:
    """Kosul saglanana kadar bekler.

    Zaman asimina ugrarsa SESSIZ kalmaz: alt surecin cikis kodunu ve son
    gunluk satirlarini basar. Yoksa tek bir zaman asimi, kendisinden sonraki
    on kadar denetimi de dusuruyor ve "9 denetim kaldi" diye gorunuyor —
    sebebi degil belirtisi okunuyordu.
    """
    t0 = time.time()
    while time.time() - t0 < saniye:
        if kosul():
            return True
        time.sleep(aralik)
    print(f"  !! BEKLEME ZAMAN ASIMI ({saniye:.0f} s) — makine cok mu yavas,"
          f" yoksa alt surec hic basladi mi?")
    if yonetici is not None:
        try:
            d = yonetici.durum()
            print(f"     calisiyor={d.get('calisiyor')}  rc={d.get('rc')}  "
                  f"asama={d.get('asama')}  plan={d.get('plan')}")
            for s in yonetici.log_metni(15).splitlines()[-15:]:
                print(f"     | {s}")
        except Exception as exc:  # noqa: BLE001
            print(f"     (durum okunamadi: {exc})")
    return False


# ===========================================================================
baslik("1) Kosu baslatma, ayristirma, bitis")
# ===========================================================================
basladi, mesaj = Y.baslat([1, 2, 4, 5], smoke=False)
ok("kosu basladi", basladi, mesaj)

ikinci, mesaj2 = Y.baslat([1])
ok("ayni anda ikinci kosu REDDEDILDI", not ikinci, mesaj2[:60])

bitti = bekle(lambda: not Y.calisiyor(), 120, yonetici=Y)
ok("kosu kendiliginden bitti", bitti)
if not bitti:
    # Bu bir denetim degil, teshis: devam eden on kadar denetimin hepsi bu
    # yuzden duser, okuyan kisi dokuz ayri hata sanmasin.
    print("  !! Kosu bitmedigi icin bu bolumdeki denetimler ANLAMSIZ —"
          " asagidaki [YOK] satirlarinin tek sebebi bu olabilir.")
d = Y.durum()
ok("cikis kodu 0", d["rc"] == 0, f"rc={d['rc']}")
ok("plan dogru kaydedildi", d["plan"] == [1, 2, 4, 5], str(d["plan"]))

log = Y.log_metni(1000)
ok("gunluk doldu", len(log.splitlines()) > 20, f"{len(log.splitlines())} satir")
ok("gunluk dosyasi diske yazildi",
   Path(d["log_yolu"]).exists() and Path(d["log_yolu"]).stat().st_size > 0,
   Path(d["log_yolu"]).name)

# --- denetim satirlari
etiketler = {e for e, _, _ in d["denetimler"]}
degerler = {e: v for e, v, _ in d["denetimler"]}
ok("check() satirlari ayristirildi", len(d["denetimler"]) >= 6,
   f"{len(d['denetimler'])} satir")
ok("redocking RMSD denetimi yakalandi",
   any("RMSD" in e for e in etiketler),
   next((f"{e} = {degerler[e]}" for e in etiketler if "RMSD" in e), ""))
ok("[OK] isareti dogru okundu",
   any(o is True for _, _, o in d["denetimler"]))
ok("[DIKKAT] isareti dogru okundu",
   any(o is False for _, _, o in d["denetimler"]))
ok("DIKKAT satiri uyari listesine girdi",
   any("GNINA" in u for u in d["uyarilar"]),
   next((u[:50] for u in d["uyarilar"] if "GNINA" in u), ""))
ok("!! satiri uyari listesine girdi",
   any("libcublas" in u for u in d["uyarilar"]))
ok("son asamaya kadar ilerledi", d["asama"] == 5, f"asama={d['asama']}")
# DUZELTME dogrulamasi: Windows'ta boru yerel kod sayfasini kullandigi icin
# "—" karakteri "â€" olarak geliyordu. Iki uc da UTF-8'e sabitlendi.
ok("Turkce/UTF-8 karakterler bozulmadan okundu",
   "—" in log and "â€" not in log,
   next((s for s in log.splitlines() if "TARAMASI" in s), "")[:60])
ok("sure olculdu", d["gecen_s"] > 0, f"{d['gecen_s']:.2f} s")

# ===========================================================================
baslik("2) Ilerleme ayristirma (tqdm + docking satirlari)")
# ===========================================================================
# Ayristiriciyi dogrudan sinayalim: canli durumda son satir kazanir, ama
# her iki bicimin de tanindigini gormemiz lazim.
Y2 = IY.IsYoneticisi()
Y2._ayristir("3B konformer (ETKDGv3+MMFF94):  50%|#####     | 713/1426 [00:30<00:30,  4.2it/s]")
a = Y2.durum()["alt"]
ok("tqdm cubugu ayristirildi",
   a and a["n"] == 713 and a["toplam"] == 1426, str(a))
ok("tqdm etiketi dogru",
   a and a["etiket"].startswith("3B konformer"), a and a["etiket"])

Y2._ayristir("    [  12/144] CMNPD12345                 -9.14 kcal/mol     87 s   ort 76 s")
a = Y2.durum()["alt"]
ok("docking ilerleme satiri ayristirildi",
   a and a["n"] == 12 and a["toplam"] == 144 and a["etiket"] == "docking", str(a))
ok("docking satirinda ligand kimligi var",
   a and "CMNPD12345" in a["ayrinti"], a and a["ayrinti"][:40])

Y2._ayristir("--- 5) Docking " + "-" * 58)
ok("adim (step) satiri ayristirildi",
   Y2.durum()["adim"] == "5) Docking", Y2.durum()["adim"])

Y2._ayristir("# ASAMA 5: 05_rescoring.py")
ok("asama gecisi ayristirildi", Y2.durum()["asama"] == 5)
ok("asama degisince alt ilerleme sifirlandi", Y2.durum()["alt"] is None)

Y2._ayristir("    > bos degerli denetim                          : ")
ok("bos degerli denetim cokmedi", len(Y2.durum()["denetimler"]) >= 1)

# ===========================================================================
baslik("3) Durdurma SUREC AGACINI olduruyor mu")
# ===========================================================================
nabiz_dosya = KOK / "torun_nabzi.txt"
# baslat() komutu kendisi kurdugu icin test bayraklarini (sonsuz kip + torun
# surec) gecici bir sarmalayici run_all.py uzerinden veriyoruz. Gercek
# run_all.py'de bu bayraklar yok; yalnizca testte var.
sarmal = SAHTE.parent / "run_all.py"
sarmal.write_text(
    "import subprocess,sys\n"
    f"sys.exit(subprocess.run([sys.executable, r'{SAHTE}', '--sonsuz',\n"
    f"    '--torun', r'{nabiz_dosya}', *sys.argv[1:]]).returncode)\n",
    encoding="utf-8")

Y4 = IY.IsYoneticisi()
basladi, mesaj = Y4.baslat([1])
ok("sonsuz kosu basladi", basladi, mesaj[:50])
ok("torun nabiz dosyasi olustu",
   bekle(lambda: nabiz_dosya.exists(), 60, yonetici=Y4))
ilk = nabiz_dosya.stat().st_mtime if nabiz_dosya.exists() else 0
time.sleep(1.0)
ikinci_zaman = nabiz_dosya.stat().st_mtime if nabiz_dosya.exists() else 0
ok("torun calisiyordu (dosya guncelleniyor)", ikinci_zaman > ilk)

oldu, mesaj = Y4.durdur()
ok("durdur() calisti", oldu, mesaj[:60])
ok("ana surec oldu", bekle(lambda: not Y4.calisiyor(), 60, yonetici=Y4))
time.sleep(1.5)
son = nabiz_dosya.stat().st_mtime
time.sleep(1.5)
ok("TORUN SUREC DE OLDU (nabiz durdu)",
   abs(nabiz_dosya.stat().st_mtime - son) < 0.001,
   "surec agaci olduruldu")
ok("durum 'durduruldu' olarak isaretlendi", Y4.durum()["durduruldu"])

# ===========================================================================
baslik("4) Hata kodu ve devam asamasi")
# ===========================================================================
sarmal.write_text(
    "import subprocess,sys\n"
    f"sys.exit(subprocess.run([sys.executable, r'{SAHTE}', '--cok', '3',\n"
    f"    *sys.argv[1:]]).returncode)\n",
    encoding="utf-8")
Y5 = IY.IsYoneticisi()
Y5.baslat([1, 2])
bekle(lambda: not Y5.calisiyor(), 120, yonetici=Y5)
ok("hatali kosu rc!=0 ile bitti", Y5.durum()["rc"] == 3, f"rc={Y5.durum()['rc']}")
ok("hata satiri uyari listesinde",
   any("BASARISIZ" in u for u in Y5.durum()["uyarilar"]))

# devam_asamasi: diskteki ozet dosyalarina bakar
for ad in ("01_data_prep", "02_bbb_admet"):
    (config.LOG_DIR / f"{ad}_summary.json").write_text("{}", encoding="utf-8")
ok("devam asamasi 3 (1-2 bitmis)", IY.IsYoneticisi.devam_asamasi() == 3,
   str(IY.IsYoneticisi.devam_asamasi()))
biten = IY.IsYoneticisi.biten_asamalar_diskten()
ok("biten asamalar diskten okundu", set(biten) == {1, 2}, str(sorted(biten)))

# REGRESYON: aralik `range(1, 7)` sabit yaziliydi; AŞAMA 7 eklendikten sonra
# "hepsi bitti" durumunda devam_asamasi() 7 yerine 6'yi doner ve "DEVAM ET"
# tusu konsensusu sonsuza kadar tekrar kosardi. Gecici ozetlerle olculur,
# sonra silinir — bu bolumden sonraki testler yine sadece 1-2 bitmis sayar.
_gecici_ozet = []
for _no in (3, 4, 5, 6):
    _p = config.LOG_DIR / f"{IY.ASAMA_OZET_ADI[_no]}_summary.json"
    _p.write_text("{}", encoding="utf-8")
    _gecici_ozet.append(_p)
ok("1-6 bitmisse devam asamasi 7 (sabit 6'da takilmiyor)",
   IY.IsYoneticisi.devam_asamasi() == 7,
   str(IY.IsYoneticisi.devam_asamasi()))
_p7 = config.LOG_DIR / f"{IY.ASAMA_OZET_ADI[7]}_summary.json"
_p7.write_text("{}", encoding="utf-8")
_gecici_ozet.append(_p7)
ok("hepsi bitmisse son asamayi doner (cokmez)",
   IY.IsYoneticisi.devam_asamasi() == max(IY.ASAMA_ADLARI),
   str(IY.IsYoneticisi.devam_asamasi()))
ok("devam asamasi ASAMA_ADLARI'ndan turetiliyor",
   IY.IsYoneticisi.devam_asamasi() in IY.ASAMA_ADLARI)
for _p in _gecici_ozet:
    _p.unlink()
ok("gecici ozetler silindi, devam asamasi yine 3",
   IY.IsYoneticisi.devam_asamasi() == 3)

# ===========================================================================
baslik("5) sonuclar.py — eksik dosya durumu")
# ===========================================================================
df, bilgi = SON.tablo_getir("Ilk 10 oncu aday")
ok("eksik tablo None dondu", df is None)
ok("eksik tablo aciklamasi uretildi", "henuz uretilmedi" in bilgi, bilgi[:50])
df, bilgi = SON.tablo_getir("olmayan tablo")
ok("bilinmeyen tablo adi cokmedi", df is None and "Bilinmeyen" in bilgi)

pk = SON.protokol_karti()
ok("protokol karti 'henuz yapilmadi' dedi", "Henuz yapilmadi" in pk)
ok("protokol karti uyari iceriyor",
   "yorumlanmamalidir" in pk or "yorumlanmamali" in pk)

durumlar = SON.asama_durumu()
# Sabit sayi yazmak yerine kaynagina baglanir: AŞAMA 7 (yayin) eklenince
# bu kontrol "7 satir" diye kaliyordu. Asama eklemek testi kirmamali.
ok(f"asama durumu {len(SON.ASAMA_OZET)} satir",
   len(durumlar) == len(SON.ASAMA_OZET))
ok("AŞAMA 7 (statik yayin) listede",
   any(s["asama"] == 7 for s in durumlar))
ok("bitmis asamalar 'bitti' isaretli",
   [s["durum"] for s in durumlar if s["asama"] in (1, 2)] == ["bitti", "bitti"])
ok("bitmemis asama 'bekliyor'",
   next(s for s in durumlar if s["asama"] == 6)["durum"] == "bekliyor")

yol, mesaj = SON.paket_yap()
ok("bos projede paket uretilmedi", yol is None, mesaj[:50])
ok("poz listesi bos", SON.poz_adlari() == [])
izle = SON.goruntuleyici_html(None)
ok("poz yoksa goruntuleyici aciklama veriyor", "AŞAMA 4" in izle)

# ===========================================================================
baslik("6) sonuclar.py — gercekci ciktilarla")
# ===========================================================================
import pandas as pd  # noqa: E402

# --- redocking dogrulamasi (GECTI)
(config.RESULTS_DIR / "redock_validation.json").write_text(json.dumps({
    "rmsd_top_pose": 1.48, "rmsd_best_pose": 1.13, "best_pose_index": 3,
    "cutoff": 2.0, "passed": True, "n_vina_modes": 9, "n_poses_converted": 9,
    "seconds": 128.4,
    "rmsd_method": "rdMolAlign.CalcRMS (simetri duzeltmeli, hizalamasiz)",
}), encoding="utf-8")
pk = SON.protokol_karti()
ok("protokol karti GECTI yazdi", "GECTI" in pk and "1.480" in pk)
ok("protokol karti hizalama notunu tasiyor", "hizalama" in pk.lower())
ok("protokol karti olculen sureyi gosterdi", "128" in pk)

# --- GECMEDI hali
(config.RESULTS_DIR / "redock_validation.json").write_text(json.dumps({
    "rmsd_top_pose": 4.2, "cutoff": 2.0, "passed": False}), encoding="utf-8")
ok("protokol karti GECMEDI yazdi", "GECMEDI" in SON.protokol_karti())

# --- atlandi hali
(config.RESULTS_DIR / "redock_validation.json").write_text(json.dumps({
    "skipped": True, "passed": None, "rmsd_top_pose": None,
    "cutoff": 2.0}), encoding="utf-8")
pk = SON.protokol_karti()
ok("atlanmis redocking ACIKCA isaretlendi", "ATLANDI" in pk, pk.splitlines()[0])

(config.RESULTS_DIR / "redock_validation.json").write_text(json.dumps({
    "rmsd_top_pose": 1.48, "cutoff": 2.0, "passed": True, "seconds": 128.4}),
    encoding="utf-8")

# --- tablolar
pd.DataFrame({
    "ligand_id": ["CMNPD1", "CMNPD2", "Erlotinib_control"],
    "consensus_rank": [1, 2, 3],
    "vina_affinity": [-9.8, -9.1, -8.4],
    "aktivite_tahmini": [7.9, 7.4, 7.45],
    "smiles": ["CCO", "CCN", config.ERLOTINIB_SMILES],
    "consensus_z": [1.4, 0.9, 0.5],
}).to_csv(config.RESULTS_DIR / "top10_lead_candidates.csv", index=False)
df, bilgi = SON.tablo_getir("Ilk 10 oncu aday")
ok("tablo okundu", df is not None and len(df) == 3)
ok("tercih edilen kolonlar one alindi",
   list(df.columns)[:3] == ["consensus_rank", "ligand_id", "consensus_z"],
   str(list(df.columns)))
ok("tablo bilgisi satir sayisi veriyor", "3 satir" in bilgi, bilgi[:40])

# kolon adi degisse de veri kaybolmasin
pd.DataFrame({"ligand_id": ["X"], "yeni_kolon": [1]}).to_csv(
    config.RESULTS_DIR / "docking_results.csv", index=False)
df, _ = SON.tablo_getir("Docking sonuclari")
ok("bilinmeyen kolon atilmadi", df is not None and "yeni_kolon" in df.columns)

# Cok kolonlu tablo: gosterim kirpilir ama kirpildigi ACIKCA yazilir
genis = pd.DataFrame({f"k{i}": [i] for i in range(40)})
genis["ligand_id"] = "CMNPD1"
genis.to_csv(config.RESULTS_DIR / "consensus_ranking.csv", index=False)
df, bilgi = SON.tablo_getir("Tum konsensus siralamasi")
ok("cok kolonlu tablo kirpildi",
   df is not None and len(df.columns) == SON.KOLON_SINIRI,
   f"{len(df.columns)} kolon gosteriliyor")
ok("kirpma kullaniciya bildirildi", "kolon daha dosyada" in bilgi)
ok("tam kolon sayisi yine de bildirildi", "41 kolon" in bilgi, bilgi[:70])

# bozuk CSV cokmesin
(config.RESULTS_DIR / "rescoring_results.csv").write_text(
    'a,b\n"bozuk,,,\n', encoding="utf-8")
df, bilgi = SON.tablo_getir("Yeniden skorlama (GNINA)")
ok("bozuk CSV cokmedi", True, f"df={'var' if df is not None else 'yok'}")

# --- asama ozetleri (gercek anahtar adlariyla)
(config.LOG_DIR / "03_dl_screening_summary.json").write_text(json.dumps({
    "model_backend": "chemprop",
    "test_metrics": {"RMSE": 0.9251, "R2": 0.5852, "n_test": 988},
    "split": {"type": "scaffold_balanced", "scaffold_overlap": {}},
    "n_selected_for_docking": 143,
}), encoding="utf-8")
(config.LOG_DIR / "02_bbb_admet_summary.json").write_text(json.dumps({
    "n_input": 2563, "n_passed": 1426, "pass_rate_pct": 55.64,
    "bbb_model_card": {"n_train": 6244, "test_roc_auc": 0.8871},
}), encoding="utf-8")
(config.LOG_DIR / "04_docking_summary.json").write_text(json.dumps({
    "redock_validation": {"rmsd_top_pose": 1.48, "passed": True},
    "n_docked_ok": 141, "n_failed": 3,
}), encoding="utf-8")
(config.LOG_DIR / "05_rescoring_summary.json").write_text(json.dumps({
    "gnina_used": False, "n_rescored": 0, "interaction_engine": "plip",
}), encoding="utf-8")

d3 = next(s for s in SON.asama_durumu() if s["asama"] == 3)
ok("asama 3 ozeti dogru anahtarlardan okundu",
   "0.9251" in d3["en onemli bulgu"] and "143" in d3["en onemli bulgu"],
   d3["en onemli bulgu"])
d2 = next(s for s in SON.asama_durumu() if s["asama"] == 2)
ok("asama 2 ozeti dogru", "1426" in d2["en onemli bulgu"], d2["en onemli bulgu"])
d5 = next(s for s in SON.asama_durumu() if s["asama"] == 5)
ok("GNINA kullanilmadigi ACIKCA yazildi", "GNINA YOK" in d5["en onemli bulgu"],
   d5["en onemli bulgu"])

mk = SON.model_karti()
ok("model karti 3 modeli listeledi",
   "D-MPNN" in mk and "RandomForest" in mk and "GNINA" in mk)
ok("model karti gercek olculeri gosterdi", "0.9251" in mk and "0.8871" in mk)
ok("model karti 'geri besleme yok' diyor", "Geri besleme" in mk)

adf = SON.asama_durumu_df()
ok("asama durumu DataFrame'e cevrildi",
   hasattr(adf, "columns") and len(adf) == len(SON.ASAMA_OZET))

# ===========================================================================
baslik("7) SDF blok ayirma + 3B goruntuleyici")
# ===========================================================================
# MDL V2000 atom satiri: x,y,z her biri %10.4f (RDKit tam boyle yazar).
SDF_BLOK = """{ad}
     RDKit          3D

  3  2  0  0  0  0  0  0  0  0999 V2000
{x:>10.4f}{y:>10.4f}{z:>10.4f} C   0  0  0  0  0  0  0  0  0  0  0  0
{x2:>10.4f}{y2:>10.4f}{z2:>10.4f} N   0  0  0  0  0  0  0  0  0  0  0  0
{x3:>10.4f}{y3:>10.4f}{z3:>10.4f} O   0  0  0  0  0  0  0  0  0  0  0  0
  1  2  1  0
  2  3  1  0
M  END
>  <vina_affinity>  (1)
{aff}

$$$$
"""


def sdf_blok(ad: str, x: float, aff: float) -> str:
    return SDF_BLOK.format(ad=ad, aff=aff,
                           x=x, y=20.0, z=30.0,
                           x2=x + 1.0, y2=20.5, z2=30.5,
                           x3=x + 2.0, y3=21.0, z3=31.0)
poz_sdf = config.DOCKING_DIR / "docking_poses_best.sdf"
poz_sdf.parent.mkdir(parents=True, exist_ok=True)
poz_sdf.write_text(sdf_blok("CMNPD2", 10.0, -9.1) +
                   sdf_blok("CMNPD1", 10.5, -9.8), encoding="utf-8")

# reseptor: biri ligandin yaninda, biri cok uzakta
rec_satir = ("ATOM  {i:>5}  CA  {rn} A{ri:>4}    "
             "{x:>8.3f}{y:>8.3f}{z:>8.3f}  1.00  0.00           C")
rec = [
    rec_satir.format(i=1, rn="LEU", ri=694, x=11.0, y=20.0, z=30.0),
    rec_satir.format(i=2, rn="THR", ri=766, x=12.0, y=21.0, z=31.0),
    rec_satir.format(i=3, rn="GLY", ri=999, x=500.0, y=500.0, z=500.0),
    "END",
]
(config.DOCKING_DIR / "receptor_clean.pdb").write_text(
    "\n".join(rec), encoding="utf-8")

bloklar = SON._sdf_bloklari()
ok("SDF iki bloga ayrildi", set(bloklar) == {"CMNPD1", "CMNPD2"},
   str(sorted(bloklar)))
ok("blok sonu $$$$ korundu", all(b.rstrip().endswith("$$$$")
                                 for b in bloklar.values()))

# poz sirasi: consensus_ranking varsa ona gore
pd.DataFrame({"ligand_id": ["CMNPD1", "CMNPD2"],
              "consensus_rank": [1, 2]}).to_csv(
    config.RESULTS_DIR / "consensus_ranking.csv", index=False)
ok("poz listesi konsensus sirasinda", SON.poz_adlari() == ["CMNPD1", "CMNPD2"],
   str(SON.poz_adlari()))

cep, yakin = SON._reseptor_kirp(bloklar["CMNPD1"], yaricap=16.0)
ok("uzak atom kirpildi", len(cep.strip().splitlines()) == 2,
   f"{len(cep.strip().splitlines())} atom kaldi")
ok("yakin reziduler bulundu", set(yakin) == {"LEU694", "THR766"}, str(yakin))

# Kolon kaymali (standart olmayan) SDF de islenebilmeli
kaymis = bloklar["CMNPD1"].replace("\n   10.5000", "\n     10.5000")
cep2, yakin2 = SON._reseptor_kirp(kaymis, yaricap=16.0)
ok("kolonlari kaymis SDF de ayristirildi", len(yakin2) == 2, str(yakin2))

izle = SON.goruntuleyici_html("CMNPD1")
ok("goruntuleyici iframe uretti", izle.startswith("<iframe"))
ok("3Dmol betigi gomuldu", "3Dmol-min.js" in izle)
ok("iframe sandbox'li", 'sandbox="allow-scripts"' in izle)
ok("ligand verisi iframe'e gomuldu", "RDKit" in izle)
ok("kilit rezidu adi arayuze yazildi", "LEU694" in izle)
ok("hidrojenler varsayilan olarak gizli", "hVar = false" in izle)
ok("H ac/kapa dugmesi var", "H goster" in izle and "hidrojen()" in izle)
ok("olmayan ligand icin nazik mesaj",
   "bulunamadi" in SON.goruntuleyici_html("YOK_BOYLE_BIRI"))

# HTML kacisi: ligand adi dogrudan HTML'e basilmasin
poz_sdf.write_text(sdf_blok("<img src=x onerror=alert(1)>", 10.0, -1.0),
                   encoding="utf-8")
izle = SON.goruntuleyici_html("<img src=x onerror=alert(1)>")
ok("ligand adi HTML'e kacisli gomuldu",
   "<img src=x" not in izle and "&lt;img" in izle)

# ===========================================================================
baslik("8) Paket ve yukleme")
# ===========================================================================
import zipfile  # noqa: E402

(config.FIG_DIR / "04_vina_affinity.png").write_bytes(b"\x89PNG\r\n\x1a\nsahte")

# AŞAMA 7'nin cikardigi statik yayin — pakete GIRMIYORDU (duzeltildi).
# Hedef secilebilir: yayin klasoru artik <hedef>/site (config.SITE_DIR).
_site = config.SITE_DIR
(_site / "veri").mkdir(parents=True, exist_ok=True)
(_site / "index.html").write_text("<html>sahte yayin</html>", encoding="utf-8")
(_site / "veri" / "tablo.json").write_text("[]", encoding="utf-8")

yol, mesaj = SON.paket_yap()
ok("paket uretildi", yol is not None, mesaj)
if yol:
    with zipfile.ZipFile(yol) as z:
        uyeler = z.namelist()
    # Uye adlari artik <hedef>/ ile basliyor: paketleme src/devam_paketi.py'ye
    # tasindi ve paket hangi hedefe ait oldugunu ICINDE tasiyor (yanlis hedefe
    # acilmasin diye). Onek testte de hedeften turetiliyor, elle yazilmiyor.
    _h = config.HEDEF.anahtar
    ok("pakette kunye var (hangi hedef, hangi surum)", "paket.json" in uyeler)
    for _alt in ("results", "figures", "logs"):
        ok(f"pakette {_alt}/ var",
           any(u.startswith(f"{_h}/{_alt}/") for u in uyeler))
    ok("pakette poz SDF'i var",
       f"{_h}/docking/docking_poses_best.sdf" in uyeler,
       str(len(uyeler)) + " uye")
    ok("pakette statik yayin var (site/index.html)",
       f"{_h}/site/index.html" in uyeler)
    ok("statik yayinin alt klasorleri de pakette",
       f"{_h}/site/veri/tablo.json" in uyeler)

figs = SON.figurler()
ok("figur listesi aciklamali", figs and "AŞAMA 4" in figs[0][1], str(figs[:1]))

# kutuphane yukleme
gecici = KOK / "gecici_kutuphane.sdf"
gecici.write_text("sahte sdf", encoding="utf-8")
mesaj = SON.kutuphane_kaydet(str(gecici))
ok("kabul edilen uzanti input/ icine yazildi",
   (config.INPUT_DIR / "gecici_kutuphane.sdf").exists(), mesaj[:60])
kotu = KOK / "resim.png"
kotu.write_bytes(b"x")
mesaj = SON.kutuphane_kaydet(str(kotu))
ok("kabul edilmeyen uzanti reddedildi", "kabul edilmedi" in mesaj, mesaj[:50])
ok("olmayan dosya nazik hata verdi",
   "bulunamadi" in SON.kutuphane_kaydet(str(KOK / "yok.sdf")))
ok("bos secim nazik hata verdi", "secilmedi" in SON.kutuphane_kaydet(""))

gd = SON.genel_durum()
ok("genel durum kutuphaneyi gordu", "gecici_kutuphane.sdf" in gd)
ok("genel durum tamamlanan asamalari sayiyor", "Tamamlanan asama" in gd)
# REGRESYON: bolen "/ 7" diye sabit yaziliydi; asama sayisi degisince
# kullaniciya yanlis oran gosteriyordu. Artik ASAMA_OZET'ten turetiliyor.
ok(f"genel durumda bolen len(ASAMA_OZET)={len(SON.ASAMA_OZET)}",
   f"/ {len(SON.ASAMA_OZET)}" in gd,
   next((s for s in gd.splitlines() if "Tamamlanan asama" in s), "")[:80])
# REGRESYON: AŞAMA 7 ciktisi genel durumda hic gorunmuyordu.
ok("genel durum statik yayini bildirdi",
   "Statik yayin" in gd and "Pages" in gd)

# Iki katmanli yayin: serit yoksa kullanici bunu ARAYUZDEN gormeli, yoksa
# sayfayi yayinlar ve butonun olmadigini sonra fark eder.
ok("serit yokken genel durum nasil eklenecegini yaziyor",
   "Kendi molekulunu dene seridi" in gd and "--colab-depo" in gd,
   next((s for s in gd.splitlines() if "serid" in s), "")[:90])
(config.LOG_DIR / "07_yayinla_summary.json").write_text(json.dumps({
    "n_compounds": 12, "output_dir": str(config.SITE_DIR),
    "gnina_used": False, "colab_repo": "kullanici/depo",
    "colab_url": ("https://colab.research.google.com/github/kullanici/depo/"
                  "blob/main/notebooks/KENDI_MOLEKULUNU_DENE.ipynb"),
}), encoding="utf-8")
gd2 = SON.genel_durum()
ok("serit varken deposu gosteriliyor",
   "kullanici/depo" in gd2 and "acik" in gd2,
   next((s for s in gd2.splitlines() if "serid" in s), "")[:90])
sat7 = next(s for s in SON.asama_durumu() if s["asama"] == 7)
ok("asama 7 satirinda Colab seridi yaziyor",
   "kullanici/depo" in sat7["en onemli bulgu"], sat7["en onemli bulgu"][:90])

# ===========================================================================
print("\n" + "=" * 70)
# ========================================================================
# ARAYUZ METINLERI OLCULEN SABITLERDEN TURETILIYOR MU
# ========================================================================
# OLCULEN KUSUR: kosu dugmesinin yanindaki sure "docking 2 cekirdekte
# ~2-4 saat" diye ELLE yazilmisti; hicbir olcume bagli degildi ve
# olctugumuz degerle (87.5 s/ligand) ortusmuyordu. Yukleme bolumu ise
# girdi sinirindan HIC soz etmiyordu: kullanici 700 ligand yukleyip
# hepsinin islenecegini saniyor, siniri ancak kosu basladiktan sonra
# ogreniyordu.
#
# gradio'yu import ETMEDEN sinariz: fonksiyonlar AST ile cikarilir.
print("\n--- Arayuz metinleri sabitlerden turetiliyor mu ---")
import ast as _ast
import types as _types

_ARAYUZ = Path(sys.argv[1]) / "app" / "arayuz.py"
_kaynak_a = _ARAYUZ.read_text(encoding="utf-8")
_agac = _ast.parse(_kaynak_a)
# 20 Aralik 2026: sure_metni artik hiz_kaynagi() uzerinden calisiyor
# (once BU makinede olculen deger, yoksa config'teki sabit). O yuzden
# o fonksiyon da cikariliyor ve olcum kaynagi SAHTELENIYOR: boylece
# "olcum var" ve "olcum yok" halleri ayri ayri sinanabiliyor.
_istenen = {"_dk", "sure_metni", "sinir_metni", "hiz_kaynagi"}
_parca = [d for d in _agac.body
          if isinstance(d, _ast.FunctionDef) and d.name in _istenen]
ok("dort metin fonksiyonu da kaynakta var", len(_parca) == 4,
   f"{len(_parca)}/4")


def _metinler(olcum=None, **sabitler):
    """Fonksiyonlari SAHTE bir config VE sahte bir olcum kaydiyla calistir.

    `olcum=None` -> bu makinede hic olcum yok (config sabiti kullanilir).
    `olcum=(sn, kaynak)` -> hiz_kaydi.duvar_saati oyle dondurmus gibi.
    """
    sahte = _types.SimpleNamespace(**sabitler)
    sahte_hk = _types.SimpleNamespace(
        duvar_saati=lambda exh=None: (
            olcum if olcum is not None
            else (getattr(sahte, "YERLESTIRME_SANIYE_PER_LIGAND", None),
                  "baska bir makinede olculdu")))
    ortam = {"config": sahte, "HK": sahte_hk}
    exec(compile(_ast.Module(body=_parca, type_ignores=[]), "<a>", "exec"),
         ortam)
    return ortam["sure_metni"](), ortam["sinir_metni"]()


# 1) Metin GERCEKTEN sabitten turiyor mu: sabiti degistir, metin degissin
_s1, _y1 = _metinler(YERLESTIRME_SANIYE_PER_LIGAND=87.5,
                     MAX_LIGAND_PER_KOSUM=200, HEPSINI_YERLESTIR_SINIRI=50,
                     TOP_N_MIN=20, TOP_N_MAX=200, TOP_FRACTION=0.10)
_s2, _y2 = _metinler(YERLESTIRME_SANIYE_PER_LIGAND=10.0,
                     MAX_LIGAND_PER_KOSUM=37, HEPSINI_YERLESTIR_SINIRI=50,
                     TOP_N_MIN=20, TOP_N_MAX=200, TOP_FRACTION=0.10)
ok("sure metni sabit degisince DEGISIYOR (elle yazili degil)",
   _s1 != _s2 and "~88 s" in _s1 and "~10 s" in _s2)
ok("sinir metni sabit degisince DEGISIYOR",
   "200 ligand islenir" in _y1 and "37 ligand islenir" in _y2)

# 1-b) 20 Aralik 2026: BU makinede olculen deger kazaniyor ve ekran
#      hangi makinenin sayisi oldugunu SOYLUYOR. Eskiden baska bir
#      bilgisayarin olcumu "bu makinede" diye sunuluyordu.
_s1b, _ = _metinler(olcum=(30.0, "bu makinede olculdu"),
                    YERLESTIRME_SANIYE_PER_LIGAND=87.5,
                    MAX_LIGAND_PER_KOSUM=200, HEPSINI_YERLESTIR_SINIRI=50,
                    TOP_N_MIN=20, TOP_N_MAX=200, TOP_FRACTION=0.10)
ok("olcum varsa config sabiti DEGIL olcum kullaniliyor",
   "~30 s" in _s1b and "~88 s" not in _s1b, _s1b[:120])
ok("olculunce 'senin kosunda olculdu' yaziyor",
   "senin kosunda olculdu" in _s1b, _s1b[:160])
ok("olcum yokken 'baska bir bilgisayarda' uyarisi var",
   "baska bir bilgisayarda" in _s1, _s1[:160])
ok("olcum yokken 'bu makinede ligand basina' DEMIYOR",
   "bu makinede ligand basina" not in _s1, _s1[:160])
_s1c, _ = _metinler(olcum=(None, "olculmedi"),
                    YERLESTIRME_SANIYE_PER_LIGAND=0,
                    MAX_LIGAND_PER_KOSUM=200, HEPSINI_YERLESTIR_SINIRI=50,
                    TOP_N_MIN=20, TOP_N_MAX=200, TOP_FRACTION=0.10)
ok("hicbir olcum yoksa sure UYDURULMUYOR",
   "olculmedi" in _s1c and " s</b>" not in _s1c, _s1c[:160])

# 2) ASIL GERILEME: aday tavani GIRDI SINIRIYLA sinirli olmali.
#    TOP_N_MAX tek basina yaniltir: 200 ligand sinirinda
#    clip(0.10*200, 20, 200) = 20 aday secilir, 200 degil.
ok("tarama tavani girdi sinirina uyuyor (200 degil 20 aday)",
   "20 aday" in _s1 and "200 aday" not in _s1, _s1[:0] or "")

# Girdi sinirini buyutunce tavan da buyur
_s3, _ = _metinler(YERLESTIRME_SANIYE_PER_LIGAND=87.5,
                   MAX_LIGAND_PER_KOSUM=5000, HEPSINI_YERLESTIR_SINIRI=50,
                   TOP_N_MIN=20, TOP_N_MAX=200, TOP_FRACTION=0.10)
ok("girdi sinirini buyutunce tavan TOP_N_MAX'e dayaniyor",
   "200 aday" in _s3)

# 3) Kontrol kipi tavani girdi sinirini ASAMAZ
_s4, _ = _metinler(YERLESTIRME_SANIYE_PER_LIGAND=87.5,
                   MAX_LIGAND_PER_KOSUM=10, HEPSINI_YERLESTIR_SINIRI=50,
                   TOP_N_MIN=20, TOP_N_MAX=200, TOP_FRACTION=0.10)
ok("kontrol tavani girdi sinirini asmiyor (50 degil 10)",
   "10 ligand" in _s4 and "50 ligand" not in _s4)

# 4) Kuyruk davranisi ONCEDEN soyleniyor
ok("yukleme metni kuyrugu ONCEDEN anlatiyor",
   "SIRAYA" in _y1 and "reddedilmez" in _y1)
ok("sinirin donanim kaynakli oldugu soyleniyor",
   "bilimsel bir tercih degil" in _y1)

# 5) Sabit yoksa metin cokmez
_s5, _y5 = _metinler()
ok("sabitler yoksa sure metni yine de bir sey yaziyor", bool(_s5.strip()))
ok("sabit yoksa sinir metni bos donuyor", _y5 == "")

# 6) Kaynakta elle yazili eski tahmin KALMADI
ok("'2-4 saat' elle yazili tahmini kaynaktan kalkti",
   "2-4 saat" not in _kaynak_a)
ok("kosu dugmesi metni sure_metni() cagiriyor",
   "sure_metni()" in _kaynak_a)
ok("yukleme bolumu sinir_metni() cagiriyor",
   "sinir_metni()" in _kaynak_a)

# 7) GERCEK config ile de tutarli
sys.path.insert(0, str(Path(sys.argv[1]) / "src"))
import config as _cfg  # noqa: E402
_sg, _yg = _metinler(
    YERLESTIRME_SANIYE_PER_LIGAND=_cfg.YERLESTIRME_SANIYE_PER_LIGAND,
    MAX_LIGAND_PER_KOSUM=_cfg.MAX_LIGAND_PER_KOSUM,
    HEPSINI_YERLESTIR_SINIRI=_cfg.HEPSINI_YERLESTIR_SINIRI,
    TOP_N_MIN=_cfg.TOP_N_MIN, TOP_N_MAX=_cfg.TOP_N_MAX,
    TOP_FRACTION=_cfg.TOP_FRACTION)
# "surer" (olculdu) ya da "surebilir" (baska makinenin olcumu): ikisi de
# gecerli; onemli olan sayinin SABITTEN turemesi ve sure yazilmasi.
ok("gercek config ile sure metni uretiliyor",
   ("s</b> surer" in _sg or "s</b> surebilir" in _sg)
   and ("dk" in _sg or "saat" in _sg), _sg[:70])
ok("gercek config ile sinir metni uretiliyor",
   str(_cfg.MAX_LIGAND_PER_KOSUM) in _yg)

# ===========================================================================
print("\n" + "-" * 70)
print("  CAPRAZ HEDEF SEKMESI -- alan yalitimi")
print("-" * 70)
# OLCULEN KUSUR: sekmenin bilesenleri ilk degerlerini MODUL IMPORT'unda,
# yani henuz hicbir kullanici yokken aliyor ve SUNUCUNUN kendi kokunu
# gosteriyor. demo.load zincirine girmezse kullanici, kendi alaninda hic
# kosmamis hedefleri "tamamlanmis" diye gorur. Bu, app/alanlar.py'nin
# onlemek icin yazildigi sizintinin ta kendisi.
_a = _kaynak_a
SON_KAYNAK = (Path(sys.argv[1]) / "app" / "sonuclar.py").read_text(encoding="utf-8")
ok("capraz sekmesi var", 'gr.Tab("Capraz hedef")' in _a)
ok("capraz_yenile acilis zincirinde (demo.load)",
   "acilis.then(capraz_yenile" in _a,
   "yoksa baska alanin kosum listesi gorunur")
ok("capraz_yenile alan degisimi zincirinde de var",
   "_olay.then(capraz_yenile" in _a,
   "alan degisince eski alanin listesi kalmaz")
for _fn in ("capraz_yenile", "capraz_hesapla", "yan_hedef_goster"):
    _i = _a.find(f"def {_fn}(")
    ok(f"{_fn} @alanli ile sarili", _i > 0 and "@alanli" in _a[max(0, _i - 60):_i],
       "alan baglamina girmeyen handler baskasinin klasorunu okur")
for _olay, _girdi in (("capraz_hesapla", "[alan_durum, capraz_sec"),
                      ("yan_hedef_goster", "[alan_durum, yan_esik]"),
                      ("capraz_yenile", "alan_durum,")):
    _i = _a.find(f"({_olay},")
    ok(f"{_olay} olayinda alan_durum ILK girdi",
       _i > 0 and _girdi in _a[_i:_i + 160],
       "@alanli ilk argumani alan anahtari sayar")
ok("hesap mantigi arayuzde DEGIL, src/capraz_hedef.py'de",
   "import capraz_hedef" in SON_KAYNAK and "def kesisim(" not in _a,
   "iki yerde tutulan mantik birinde sessizce eskir")

# ===========================================================================
baslik("A18 fark 9 — kullanici KENDI sonuc sayfasini arayuzde goruyor")
# REGRESYON: AŞAMA 7 kullanicinin alaninda da kosup site/index.html
# uretiyordu, ama arayuz onu yalnizca ANLATIYORDU ("bu klasoru GitHub'a
# koyabilirsin"). Projeyi kuran kisinin sonucu yayinda okunurken
# arastirmacininki bir dosya yolu olarak kaliyordu.
_site_yol = config.SITE_DIR / "index.html"
_site_yol.parent.mkdir(parents=True, exist_ok=True)
# Icinde TIRNAK ve < > olan bir sayfa: srcdoc bir HTML OZNITELIGI oldugu
# icin kacirilmazsa sayfa oznitelikten tasar ve iframe BOS gorunur --
# sessiz bir kusur olurdu, ekranda hata cikmaz.
_site_yol.write_text(
    '<html><body><h1 class="a">Sonuc "tirnakli" & <b>kalin</b></h1></body></html>',
    encoding="utf-8")
_cerceve, _not = SON.yayin_sayfasi()
ok("sayfa varken cerceve uretiliyor", "<iframe" in _cerceve and "srcdoc=" in _cerceve)
ok("srcdoc icindeki tirnaklar kacirildi",
   "&quot;" in _cerceve and '"tirnakli"' not in _cerceve,
   "kacirilmazsa iframe bos gorunur")
ok("srcdoc icindeki etiketler kacirildi", "&lt;h1" in _cerceve)
ok("cerceve TEK bir iframe (sayfa arayuzun icine dokulmuyor)",
   _cerceve.count("<iframe") == 1,
   "sitenin kendi CSS'i arayuzu boyamasin")
ok("mesaj dosyanin yolunu ve boyutunu soyluyor",
   str(_site_yol) in _not and "kB" in _not)
ok("mesaj ayni koddan uretildigini soyluyor", "ayni koddan" in _not)

_indir_yol, _indir_mesaj = SON.yayin_indir()
ok("sayfa indirilebiliyor", _indir_yol == str(_site_yol), str(_indir_yol))
ok("indirme mesaji tek dosya oldugunu soyluyor",
   "tek basina" in _indir_mesaj)

_site_yol.unlink()
_cerceve2, _not2 = SON.yayin_sayfasi()
ok("sayfa YOKKEN cerceve bos", _cerceve2 == "", repr(_cerceve2[:40]))
ok("sayfa YOKKEN sebebi yaziyor (bos ekran degil)",
   "AŞAMA 7" in _not2 and "henuz" in _not2, _not2)
_y2, _m2 = SON.yayin_indir()
ok("sayfa YOKKEN indirme yolu None", _y2 is None, str(_y2))
_site_yol.write_text("<html>sahte yayin</html>", encoding="utf-8")

# ===========================================================================
baslik("A18 fark 8 — asamaya OZEL bayrak gecirme (run_all --asama-ek)")
# NEDEN AYRI BIR BAYRAK: --extra bayraklari HER asamaya ekler. Arayuzden
# gelen `--prob-threshold` yalnizca AŞAMA 2'nin tanidigi bir bayrak; --extra
# ile gecirilseydi AŞAMA 1 "unrecognized arguments" ile coker ve kullanici
# kaydiriciyi oynattigi icin alakasiz bir hata gorurdu.
sys.path.insert(0, str(Path(sys.argv[1]) / "src"))
import run_all as RA  # noqa: E402

ok("tek asama ayristiriliyor",
   RA.asama_ek_ayristir(["2:--no-ml-bbb"]) == {2: ["--no-ml-bbb"]})
ok("degerli bayrak bolunmuyor",
   RA.asama_ek_ayristir(["2:--prob-threshold 0.7"])
   == {2: ["--prob-threshold", "0.7"]})
ok("ayni asama iki kez verilirse birikiyor",
   RA.asama_ek_ayristir(["2:--no-ml-bbb", "2:--retrain-bbb"])
   == {2: ["--no-ml-bbb", "--retrain-bbb"]})
ok("farkli asamalar ayri tutuluyor",
   RA.asama_ek_ayristir(["2:--no-ml-bbb", "4:--vina-timeout 900"])
   == {2: ["--no-ml-bbb"], 4: ["--vina-timeout", "900"]})
ok("bos girdi bos sozluk", RA.asama_ek_ayristir([]) == {}
   and RA.asama_ek_ayristir(None) == {})
for _bozuk in ("--no-ml-bbb", "x:--a", "99:--a", ":--a"):
    _hata = False
    try:
        RA.asama_ek_ayristir([_bozuk])
    except ValueError:
        _hata = True
    ok(f"bozuk girdi reddedildi: {_bozuk!r}", _hata,
       "sessizce yok saymak, kullanicinin ayarini yutmak olurdu")

# Yoneticinin GERCEKTEN bu bayragi komuta koydugu — ve gidis yolunun
# ucunun ucuna baglandigi — ayrica sinaniyor: ayrıstirici dogru olsa da
# baslat() bayragi koymazsa kullanicinin ayari yine yok sayilirdi.
_Y_ek = IY.IsYoneticisi(kok=KOK)
_ek_basladi, _ek_mesaj = _Y_ek.baslat(
    [1], asama_ek={2: ["--no-ml-bbb"], 4: ["--vina-timeout", "900"]})
ok("asama_ek verilen kosu basladi", _ek_basladi, _ek_mesaj[:60])
_komut = list(_Y_ek._komut or [])
ok("komutta --asama-ek var", "--asama-ek" in _komut, " ".join(_komut[-6:]))
ok("iki asama da ayri ayri gecirildi",
   "2:--no-ml-bbb" in _komut and "4:--vina-timeout 900" in _komut,
   " ".join(_komut[-4:]))
ok("bayraklar --extra'ya KONMADI (her asamaya gitmesin)",
   "--extra" not in _komut, " ".join(_komut))
# run_all.py bu komutu gercekten ayristirabiliyor mu: bayragi uretip
# okumamak, iki ayri yerde sessizce ayrisabilen bir ciftti.
_geri = RA.asama_ek_ayristir(
    [_komut[i + 1] for i, a in enumerate(_komut) if a == "--asama-ek"])
ok("uretilen bayrak run_all tarafindan geri okunabiliyor",
   _geri == {2: ["--no-ml-bbb"], 4: ["--vina-timeout", "900"]}, str(_geri))
bekle(lambda: not _Y_ek.calisiyor(), 120, yonetici=_Y_ek)
_bos_komut = IY.IsYoneticisi(kok=KOK)
_bos_komut.baslat([1])
ok("ayar verilmeyen kosunun komutu ESKISIYLE AYNI (--asama-ek yok)",
   "--asama-ek" not in (_bos_komut._komut or []),
   " ".join(_bos_komut._komut or []))
bekle(lambda: not _bos_komut.calisiyor(), 120, yonetici=_bos_komut)

# ---------------------------------------------------------------------------
# A27: KENDI HEDEFINI ARAYUZDEN EKLEME
#
# Gradio'ya dokunmadan sinanabilecek UC sey var ve ucu de gercek kusur
# sinifina karsilik geliyor:
#
#   1) Olay baglamasindaki CIKTI sayisi, isleyicinin DONDURDUGU deger
#      sayisiyla ayni olmali. Tutmazsa Gradio ya hata verir ya da degerleri
#      YANLIS bilesenlere yazar: hedef kartina mesaj, acilir listeye kart
#      metni dusebilir. Bu kusur bu ozellik yazilirken GERCEKTEN olustu.
#   2) Rol secimi metinden TAHMIN EDILMEMELI; acik bir eslemeden gelmeli.
#      Etiket metni degistiginde on eleme kapisinin sessizce yer
#      degistirmesi, projenin en tehlikeli kusur sinifi.
#   3) Eski "bu is arayuzden yapilamiyor" cumlesi kalkmis olmali; kalirsa
#      ozellik var ama kullanici yok saniyor.
# ---------------------------------------------------------------------------
print("\n--- A27: kendi hedefini ekleme formu ---")

_A27_ISLEYICI = {"ozel_hedef_ekle", "ozel_hedef_json_yukle",
                 "ozel_hedef_kaydet", "ilk_kosu_notu", "_rol_hatasi"}
_a27_bulunan = {d.name for d in _agac.body
                if isinstance(d, _ast.FunctionDef)} & _A27_ISLEYICI
ok("A27 islevlerinin hepsi kaynakta var",
   _a27_bulunan == _A27_ISLEYICI,
   f"eksik: {sorted(_A27_ISLEYICI - _a27_bulunan)}")


def _donus_sayilari(fn_adi: str):
    """Fonksiyonun her `return` deyiminde kac deger dondurdugu."""
    for d in _agac.body:
        if isinstance(d, _ast.FunctionDef) and d.name == fn_adi:
            sayilar = set()
            for n in _ast.walk(d):
                if isinstance(n, _ast.Return) and n.value is not None:
                    sayilar.add(len(n.value.elts)
                                if isinstance(n.value, _ast.Tuple) else 1)
            return sayilar
    return set()


def _cikti_sayisi(isleyici: str):
    """`.click(isleyici, [girdi...], [cikti...])` icindeki CIKTI sayisi."""
    for n in _ast.walk(_agac):
        if not isinstance(n, _ast.Call):
            continue
        if not (isinstance(n.func, _ast.Attribute) and n.func.attr == "click"):
            continue
        if not n.args or not isinstance(n.args[0], _ast.Name):
            continue
        if n.args[0].id != isleyici:
            continue
        if len(n.args) >= 3 and isinstance(n.args[2], _ast.List):
            return len(n.args[2].elts)
    return None


for _isl in ("ozel_hedef_ekle", "ozel_hedef_json_yukle", "hedef_uygula",
             "yan_hedef_uygula", "yan_hedef_varsayilana_don",
             "yan_hedef_yenile"):
    _dondurulen = _donus_sayilari(_isl)
    _beklenen = _cikti_sayisi(_isl)
    ok(f"{_isl}: her return AYNI sayida deger donduruyor",
       len(_dondurulen) == 1, f"donus sayilari: {sorted(_dondurulen)}")
    ok(f"{_isl}: donus sayisi olaydaki CIKTI sayisiyla ayni",
       _beklenen is not None and _dondurulen == {_beklenen},
       f"donus {sorted(_dondurulen)} / cikti {_beklenen}")
    # Ayni bilesen iki kez cikti olarak verilirse ikincisi birincisini
    # ezer; sessizce yanlis bilesen guncellenir.
    for _n in _ast.walk(_agac):
        if (isinstance(_n, _ast.Call)
                and isinstance(_n.func, _ast.Attribute)
                and _n.func.attr == "click" and _n.args
                and isinstance(_n.args[0], _ast.Name)
                and _n.args[0].id == _isl and len(_n.args) >= 3
                and isinstance(_n.args[2], _ast.List)):
            _adlar = [e.id for e in _n.args[2].elts
                      if isinstance(e, _ast.Name)]
            ok(f"{_isl}: ayni bilesen iki kez cikti DEGIL",
               len(_adlar) == len(set(_adlar)),
               ", ".join(_adlar))

# Rol -> kapi eslemesi: SOZLUKTEN geliyor, metinden tahmin edilmiyor.
ok("rol secenekleri sozlukten geliyor (metinden tahmin YOK)",
   "ROL_SECENEKLERI" in _kaynak_a
   and "choices=list(ROL_SECENEKLERI)" in _kaynak_a)
ok("rol secimi startswith/in ile TAHMIN EDILMIYOR",
   'rol_secimi or ""' not in _kaynak_a
   and ".startswith(\"Beyin\")" not in _kaynak_a)
_rol_sozluk = {}
for _n in _ast.walk(_agac):
    if (isinstance(_n, _ast.Assign) and _n.targets
            and isinstance(_n.targets[0], _ast.Name)
            and _n.targets[0].id == "ROL_SECENEKLERI"
            and isinstance(_n.value, _ast.Dict)):
        _rol_sozluk = {k.id if isinstance(k, _ast.Name) else "?":
                       v.value for k, v in zip(_n.value.keys,
                                               _n.value.values)}
ok("rol eslemesi TAM IKI secenek ve biri CNS biri degil",
   sorted(_rol_sozluk.values()) == [False, True], str(_rol_sozluk))
ok("rol secilmezse VARSAYILAN KONMUYOR (hata veriliyor)",
   "_rol_hatasi()" in _kaynak_a and "HedefHatasi" in _kaynak_a)

# Eski "yapilamiyor" cumlesi kalkti mi, yerine form tarif edildi mi.
ok("eski 'arayuzden yapilamiyor' cumlesi KALKTI",
   "bu is henuz arayuzden" not in _kaynak_a
   and "yapilamiyor ve **acik bir eksiklik" not in _kaynak_a)
ok("yeni metin kullaniciyi FORMA yonlendiriyor",
   "Listede olmayan bir protein ekle" in _kaynak_a)
ok("form iki kimligi de ve rolu de soruyor",
   all(x in _kaynak_a for x in ("ChEMBL hedef kimliği",
                                "PDB kimliği", "Bu hedefin rolü")))

# Ilk kosu notu: olcum yoksa UYDURMUYOR, oldugunu soylemiyor.
_notlar = [d for d in _agac.body
           if isinstance(d, _ast.FunctionDef) and d.name == "ilk_kosu_notu"]
if _notlar:
    def _not_metni(ozet: str, cns: bool = True):
        # A3: not artik kapinin GEREKCESINI de yaziyor; sahte config de
        # onu vermek zorunda, yoksa test gercekte olmayan bir hata uretir.
        sahte_cfg = _types.SimpleNamespace(
            HEDEF=_types.SimpleNamespace(cns=cns),
            kapi_adi=lambda: ("kan-beyin bariyeri" if cns
                              else "ilac benzerligi"),
            kapi_gerekcesi=lambda: ("SAHTE GEREKCE: hedef beyinde"
                                    if cns else
                                    "SAHTE GEREKCE: hedef kan tarafinda"),
            kapi_kaynagi=lambda: "")
        ortam = {"config": sahte_cfg,
                 "HK": _types.SimpleNamespace(ozet_cumlesi=lambda: ozet)}
        exec(compile(_ast.Module(body=_notlar, type_ignores=[]),
                     "<a>", "exec"), ortam)
        return ortam["ilk_kosu_notu"]()

    _m_olcum = _not_metni("yerlestirme ligand basina ~42 s")
    _m_yok = _not_metni("")
    ok("ilk kosu notu: olculmusse GERCEK sayiyi yaziyor",
       "~42 s" in _m_olcum, _m_olcum[-90:])
    ok("ilk kosu notu: olcum yoksa SURE UYDURMUYOR",
       "Süre tahmini yok" in _m_yok and "~" not in _m_yok.split(
           "Süre tahmini yok")[1], _m_yok[-90:])
    ok("ilk kosu notu: ChEMBL indirme ve model egitimi ANLATILIYOR",
       "ChEMBL" in _m_olcum and "eğitilecek" in _m_olcum)
    ok("ilk kosu notu: CNS DISI hedefte bariyer elemesinin YAPILMAYACAGI "
       "soyleniyor",
       "UYGULANMAYACAK" in _not_metni("", cns=False))
    ok("ilk kosu notu: CNS hedefte 'uygulanmayacak' DEMIYOR",
       "UYGULANMAYACAK" not in _m_olcum)
    # A3: kapinin ADI yetmiyor -- NEDEN o kapi oldugu da notta yaziyor.
    ok("ilk kosu notu: kapinin GEREKCESI yaziliyor (CNS)",
       "SAHTE GEREKCE: hedef beyinde" in _m_olcum, _m_olcum[-120:])
    ok("ilk kosu notu: kapinin GEREKCESI yaziliyor (CNS disi)",
       "SAHTE GEREKCE: hedef kan tarafinda" in _not_metni("", cns=False))

# ---------------------------------------------------------------------------
# A49: YAN ETKI HEDEFINI KULLANICI SECIYOR
#
# Sinanan sey yine Gradio degil, ARDINDAKI mantik ve iki durustluk kurali:
#   1) Secim KOSUYA gecmeli. Gecmezse ekranda bir sey secili gorunur ama
#      kosan asama baska bir listeyle yazar -- kullanici yan etki taramasini
#      kendi secimiyle yaptigini sanir.
#   2) Kosmamis bir hedef yan hedef secilebilir ama UYARI URETMEZ (kendi
#      sonuc tablosu ve referans esigi yok). Secenek bunu SOYLEMELI; yoksa
#      kullanici "sectim demek ki bakildi" sanar. Bu, kusur 31'in ("olculmedi"
#      ile "temiz" ayni sey degil) tekrari olurdu.
# ---------------------------------------------------------------------------
print("\n--- A49: yan etki hedefi secimi ---")

_A49_ISLEV = {"yan_hedef_secenekleri", "yan_hedef_secili_etiketler",
              "yan_hedef_karti", "yan_hedef_uygula",
              "yan_hedef_varsayilana_don", "yan_hedef_yenile",
              "_etiketten_yan_anahtar", "_yan_hedef_secili_anahtarlar"}
_a49_var = {d.name for d in _agac.body
            if isinstance(d, _ast.FunctionDef)} & _A49_ISLEV
ok("A49 islevlerinin hepsi kaynakta var", _a49_var == _A49_ISLEV,
   f"eksik: {sorted(_A49_ISLEV - _a49_var)}")

# Secim kosuya GERCEKTEN gecirilyor mu: _baslat, baslat()'a yan_hedefler
# veriyor mu ve degeri AKTIF ALANDAN mi aliyor?
_baslat_dugum = [d for d in _agac.body
                 if isinstance(d, _ast.FunctionDef) and d.name == "_baslat"]
ok("_baslat kaynakta var", len(_baslat_dugum) == 1)
if _baslat_dugum:
    _govde = _ast.dump(_baslat_dugum[0])
    ok("_baslat secimi AKTIF ALANDAN okuyor",
       "yan_hedefler" in _govde and "aktif_alan" in _govde)
    _kw = []
    for _n in _ast.walk(_baslat_dugum[0]):
        if (isinstance(_n, _ast.Call)
                and isinstance(_n.func, _ast.Attribute)
                and _n.func.attr == "baslat"):
            _kw = [k.arg for k in _n.keywords]
    ok("_baslat, baslat()'a yan_hedefler GECIRIYOR",
       "yan_hedefler" in _kw, str(_kw))

# is_yoneticisi tarafi: ortam degiskeni ve --yan-hedef-yok bayragi.
_IY_KAYNAK = (Path(sys.argv[1]) / "app" / "is_yoneticisi.py").read_text(
    encoding="utf-8")
ok("baslat() imzasinda yan_hedefler var",
   "yan_hedefler: Optional[List[str]] = None" in _IY_KAYNAK)
ok("secim ortama GBM_YAN_HEDEF olarak yaziliyor",
   'ortam["GBM_YAN_HEDEF"] = ",".join(yan_hedefler)' in _IY_KAYNAK)
ok("BOS secim asama 6'ya --yan-hedef-yok gecirliyor",
   "--yan-hedef-yok" in _IY_KAYNAK
   and "if yan_hedefler is not None and not yan_hedefler:" in _IY_KAYNAK)
# Cagiranin sozlugune yazmak, bayragi SONRAKI kosuya sizdirirdi.
ok("asama_ek kopyalaniyor (bayrak sonraki kosuya SIZMIYOR)",
   "asama_ek = {no: list(b) for no, b in (asama_ek or {}).items()}"
   in _IY_KAYNAK)
# Secim yokken ortam ELLENMEMELI: operatorun GBM_YAN_HEDEF'i iptal olmasin.
ok("secim yokken ortam degiskeni ELLENMIYOR",
   "if yan_hedefler:" in _IY_KAYNAK)

# config tarafi: secim > ortam > varsayilan sirasi ve bos/None ayrimi.
_CFG_KAYNAK = (Path(sys.argv[1]) / "src" / "config.py").read_text(
    encoding="utf-8")
ok("config'de baglam basina secim var",
   "def yan_hedef_sec(" in _CFG_KAYNAK
   and "def yan_hedef_secimi(" in _CFG_KAYNAK)
ok("secim ORTAM DEGISKENINDEN once geliyor",
   _CFG_KAYNAK.index("if _YAN_HEDEF_SECIM is not None:")
   < _CFG_KAYNAK.index('ortam = (ortam_oku("YAN_HEDEF")'))

# Secenek etiketleri KOSMUS olup olmadigini soyluyor mu?
ok("secenek etiketi kosmus/kosmamis durumunu YAZIYOR",
   'durum = "koşmuş" if a in kosmus else "koşmamış: uyarı üretmez"'
   in _kaynak_a)
ok("ana hedef yan hedef olarak sunulmuyor",
   "havuz.discard(config.HEDEF.anahtar)" in _kaynak_a)
ok("kosmamis secim icin UYARI metni var",
   "henüz koşmadı" in _kaynak_a and "ÜRETİLMEZ" in _kaynak_a)
ok("tarama kapatilirsa 'yan etkisi yok DEGILDIR' deniyor",
   "yan etkisi yok" in _kaynak_a and "demek DEĞİLDİR" in _kaynak_a)
ok("kosu mesajinda varsayilandan farkli secim YAZIYOR",
   "**Yan etki hedefleri:**" in _kaynak_a)
ok("kosu surerken secim degistirilemiyor",
   _kaynak_a.count("Koşu sürerken yan hedefler değiştirilemez") == 1)

# Etiket -> anahtar cevrimi: etiket bicimi degisse bile anahtar dogru mu?
_etiket_dugum = [d for d in _agac.body
                 if isinstance(d, _ast.FunctionDef)
                 and d.name == "_etiketten_yan_anahtar"]
if _etiket_dugum:
    _ort = {}
    exec(compile(_ast.Module(body=_etiket_dugum, type_ignores=[]),
                 "<a>", "exec"), _ort)
    _cev = _ort["_etiketten_yan_anahtar"]
    for _giris, _beklenen in (("ache — AChE (koşmuş)", "ache"),
                              ("maob — MAO-B (koşmamış: uyarı üretmez)",
                               "maob"),
                              ("benim-hedefim — Benim Hedefim (koşmuş)",
                               "benim-hedefim"),
                              ("ache", "ache")):
        ok(f"etiketten anahtar: {_giris[:26]!r} -> {_beklenen!r}",
           _cev(_giris) == _beklenen, _cev(_giris))

print(f"GECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
try:
    SAHTE_HEDEF.unlink(missing_ok=True)
except OSError:
    pass
shutil.rmtree(KOK, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
