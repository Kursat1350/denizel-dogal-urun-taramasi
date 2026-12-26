#!/usr/bin/env python3
"""
Konsensus siralamasi kucuk girdide (src/06_consensus_ranking.py).

NE SINANIYOR — ve NEDEN bunlar

GORELI SKOR KUCUK GIRDIDE ANLAMSIZDIR. Z-skoru bir molekulun DIGER
molekullere gore yerini soyler; kiyaslanacak molekul yoksa tanimsizdir.
`common.zscore` 2'den az degerde 0.0 donduruyor (cokmemek icin) ve 0.0
"ortalama" gibi okunur -- oysa anlami "hesaplanamaz".

OLCULEN ESKI DAVRANIS: asama 6, hicbir bilesen kullanilamadiginda
RuntimeError atiyordu ve mesaji "Onceki asamalarin ciktilarini kontrol
et" diyordu. Ama en sik sebep onceki asamalarin bozuk olmasi DEGIL,
molekul sayisinin azligiydi; tek ligandla kosan biri asamanin coktugunu
ve kendi kurulumunun bozuk oldugunu saniyordu.

  1) N<3 ve "hepsi ayni deger" durumlarinda asama COKMUYOR, "hesaplanamaz"
     diyor ve sebebini soyluyor.
  2) GERCEK kusur (kolonlar hic yok) HALA cokuyor -- o mesaj dogruydu.
  3) Hesaplanamadiginda consensus_z 0.0 DEGIL, NaN.
  4) Siralama MUTLAK capaya (Vina kcal/mol) dusuyor ve bu acikca yaziliyor.
  5) Rapor, ozet JSON ve YAYINLANAN SITE sebebi yaziyor; site metni
     duzgun Turkce (konsol metni ASCII, cunku bazi terminaller bozuyor).
  6) Kontrolun "konsensus sirasi" yoksa uydurulmuyor; yerine mutlak
     kiyas (kcal/mol) veriliyor.

Kullanim:
  <python> test_konsensus.py <proje_koku>
"""
from __future__ import annotations

import ast
import contextlib
import io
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


PROJE = Path(sys.argv[1]).resolve()
GECICI = Path(tempfile.mkdtemp(prefix="gbm_konsensus_test_"))
import os  # noqa: E402

os.environ["GBM_ROOT"] = str(GECICI)
os.environ["GBM_ONBELLEK"] = "0"
sys.path.insert(0, str(PROJE / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import common as C  # noqa: E402
import config  # noqa: E402

config.kok_sec(GECICI)
config.ensure_dirs()

KAYNAK = (PROJE / "src" / "06_consensus_ranking.py").read_text(
    encoding="utf-8")

# Asama dosyasinin adi sayiyla basliyor: import edilemiyor. Gereken
# fonksiyonlar AST'den aliniyor (projedeki diger testlerin de yolu).
_agac = ast.parse(KAYNAK)
NS = {"np": np, "pd": pd, "config": config, "C": C,
      "Tuple": tuple, "List": list, "Dict": dict, "Any": object,
      "Path": Path}
_govde = [n for n in _agac.body
          if (isinstance(n, ast.FunctionDef)
              and n.name in {"build_consensus"})
          or (isinstance(n, ast.Assign)
              and any(getattr(t, "id", "") == "GORELI_SKOR_EN_AZ_MOLEKUL"
                      for t in n.targets))]
exec(compile(ast.Module(_govde, []), "<06>", "exec"), NS)
build_consensus = NS["build_consensus"]
EN_AZ = NS["GORELI_SKOR_EN_AZ_MOLEKUL"]


def tablo(n: int, ayni: bool = False, atilan=()) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    d = {"ligand_id": [f"L{i}" for i in range(n)],
         "aktivite_tahmini": np.full(n, 7.0) if ayni else 6 + rng.random(n),
         "vina_affinity": np.full(n, -8.0) if ayni else -9 + rng.random(n),
         "gnina_CNNscore": np.full(n, 0.5) if ayni else rng.random(n),
         "gnina_CNNaffinity": np.full(n, 6.0) if ayni else 5 + rng.random(n),
         "bbb_composite": np.full(n, 0.4) if ayni else rng.random(n)}
    for k in atilan:
        d.pop(k, None)
    return pd.DataFrame(d)


def kos(df):
    """build_consensus'u sessizce kostur."""
    y = io.StringIO()
    with contextlib.redirect_stdout(y):
        out, used, durum = build_consensus(df.copy())
    return out, used, durum, y.getvalue()


# ===========================================================================
baslik("1) common.zscore: dejenere durumda 0.0 donduruyor (kusurun kaynagi)")
# ===========================================================================
ok("tek degerde 0.0 donuyor (cokmuyor)",
   float(C.zscore([5.0])[0]) == 0.0)
ok("hepsi ayniysa 0.0 donuyor", list(C.zscore([3.0, 3.0, 3.0])) == [0, 0, 0])
ok("bu yuzden esik ASAMA 6'da tutuluyor",
   EN_AZ >= 3 and f"n_ok < GORELI_SKOR_EN_AZ_MOLEKUL" in KAYNAK,
   f"en az {EN_AZ} molekul")

# ===========================================================================
baslik("2) Az molekul: COKMUYOR, 'hesaplanamaz' diyor")
# ===========================================================================
for n in (1, 2):
    out, used, durum, cikti = kos(tablo(n))
    ok(f"N={n}: cokmedi", True)
    ok(f"N={n}: hesaplanabilir=False", durum["hesaplanabilir"] is False)
    ok(f"N={n}: sebep 'molekul_az'", durum["sebep"] == "molekul_az",
       durum["sebep"])
    z = pd.to_numeric(out["consensus_z"], errors="coerce")
    ok(f"N={n}: consensus_z 0.0 DEGIL, NaN",
       bool((~np.isfinite(z)).all()) and not bool((z == 0).any()))
    ok(f"N={n}: kullanilan bilesen yok", used == [])
    ok(f"N={n}: n_components_used 0", int(out["n_components_used"].iloc[0]) == 0)
    ok(f"N={n}: aciklama molekul sayisini yaziyor", str(n) in durum["aciklama"])
    ok(f"N={n}: Turkce aciklama da var",
       "molekül" in durum.get("aciklama_tr", ""))

out, used, durum, _ = kos(tablo(5, ayni=True))
ok("hepsi ayni deger: hesaplanamaz", durum["hesaplanabilir"] is False)
ok("hepsi ayni deger: sebep 'degisim_yok'", durum["sebep"] == "degisim_yok")
ok("sebep farki aciklamada goruluyor",
   "fark" in durum["aciklama"] or "ayrismiyor" in durum["aciklama"])

# ===========================================================================
baslik("3) Yeterli molekul: eskisi gibi hesaplaniyor")
# ===========================================================================
for n in (3, 5, 20):
    out, used, durum, _ = kos(tablo(n))
    z = pd.to_numeric(out["consensus_z"], errors="coerce")
    ok(f"N={n}: hesaplandi", durum["hesaplanabilir"] is True)
    ok(f"N={n}: tum bilesenler kullanildi", len(used) == 5, str(len(used)))
    ok(f"N={n}: consensus_z sonlu", bool(np.isfinite(z).all()))
ok("hesaplanabilirken sebep bos", kos(tablo(20))[2]["sebep"] == "")

# ===========================================================================
baslik("4) GERCEK kusur hala cokuyor (o mesaj dogruydu)")
# ===========================================================================
hata = ""
try:
    kos(tablo(20, atilan=("aktivite_tahmini", "gnina_CNNscore",
                          "gnina_CNNaffinity", "bbb_composite")))
except RuntimeError as exc:
    hata = str(exc)
ok("kolonlar yoksa RuntimeError", bool(hata), hata[:60])
ok("hata mesaji EKSIK KOLONLARI sayiyor",
   "aktivite_tahmini" in hata and "gnina_CNNscore" in hata)
ok("hata mesaji onceki asamalara isaret ediyor",
   "Onceki asamalarin" in hata)
# Kolon VAR ama veri az -> cokmemeli (ayrim gercekten yapiliyor mu)
_, _, d2, _ = kos(tablo(1))
ok("kolon var ama veri az: COKMUYOR", d2["hesaplanabilir"] is False)
ok("atlama sebepleri tek tek kaydediliyor",
   {a["sebep"] for a in d2["atlanan"]} == {"molekul_az"},
   str(d2["atlanan"][:2]))

# ===========================================================================
baslik("5) Asama kaynagi: siralama mutlak capaya dusuyor")
# ===========================================================================
ok("hesaplanamazsa vina_affinity'e gore siralaniyor",
   'df.sort_values("vina_affinity",' in KAYNAK
   and "mutlak, kcal/mol" in KAYNAK)
ok("vina da yoksa SIRALANMIYOR (uydurma sira verilmiyor)",
   "siralanmadi (ne goreli ne mutlak olcut yok)" in KAYNAK)
ok("siralama olcutu ozet JSON'a yaziliyor", '"siralama_olcutu"' in KAYNAK)
ok("gunluge 'HESAPLANAMAZ' denetim satiri dusuyor",
   'C.check("KONSENSUS Z-SKORU", "HESAPLANAMAZ"' in KAYNAK)
ok("bunun bir cokme OLMADIGI acikca yaziliyor",
   "cokme ya da kurulum hatasi DEGIL" in KAYNAK)
ok("kullanici uyariliyor: sira goreli skora gore degil",
   "Rapordaki sira GORELI konsensuse gore DEGIL" in KAYNAK)

# ===========================================================================
baslik("6) Kontrol kiyasi: sira uydurulmuyor, mutlak deger veriliyor")
# ===========================================================================
ok("konsensus yoksa 'kiyaslanabilir' FALSE",
   'control_info["comparable"] = False' in KAYNAK)
ok("kontrolun kcal/mol'u MUTLAK kiyas olarak veriliyor",
   "MUTLAK kiyas noktasi" in KAYNAK)
ok("kontrolden iyi baglanan aday SAYISI olculuyor",
   "n_better_vina" in KAYNAK)
ok("kontrolun konsensus sirasinin YOK oldugu soyleniyor",
   '"YOK (konsensus hesaplanamadi)"' in KAYNAK)

# ===========================================================================
baslik("7) Rapor ve site sebebi yaziyor")
# ===========================================================================
ok("markdown raporda 'HESAPLANAMADI' uyarisi var",
   "HESAPLANAMADI" in KAYNAK)
ok("raporda '0.000 degil, yok' deniyor", "0.000 değil, yok" in KAYNAK)
ok("uyari TABLODAN ONCE basiliyor",
   'lines.append(str(extra["consensus_durumu"]))' in KAYNAK)
ok("tablo basligi da durumu soyluyor",
   "Konsensüs Z — HESAPLANAMAZ" in KAYNAK)
ok("bos bilesen listesi acikca yaziliyor",
   "**hiçbiri kullanılamadı**" in KAYNAK)
ok("grafik yer tutucusu NaN cubuk cizmek yerine sebebi yaziyor",
   "06_consensus_top.png" in KAYNAK
   and "Konsensus Z-skoru HESAPLANAMADI" in KAYNAK)

_k7 = (PROJE / "src" / "07_yayinla.py").read_text(encoding="utf-8")
ok("site kunyesine konsensus durumu giriyor", '"konsensus_durumu"' in _k7)
ok("sitede SINIR notu olarak gorunuyor",
   "Konsensüs (göreli Z) skoru bu koşuda HESAPLANAMADI" in _k7)
ok("sitede 'sifir degil, yok' deniyor", "sıfır değil, yok" in _k7)
ok("site, mutlak degerlendirmenin her N'de gecerli oldugunu soyluyor",
   "her molekül sayısında geçerlidir" in _k7)

# ===========================================================================
baslik("8) Konsol ASCII, belgeler Turkce")
# ===========================================================================
_satir = [s for s in KAYNAK.splitlines()
          if "Siralanabilen molekul sayisi" in s]
ok("konsol metni ASCII (bazi terminaller Turkce harfi bozuyor)",
   bool(_satir) and all(s.isascii() for s in _satir), str(_satir[:1]))
ok("belge metni ayri ve Turkce", "aciklama_tr" in KAYNAK
   and "Sıralanabilen molekül sayısı" in KAYNAK)
ok("ozet JSON Turkce olani tasiyor",
   'zdurum.get("aciklama_tr")' in KAYNAK)

# ===========================================================================
# A75 (26 Aralik 2026): aktivite tahmini sutununun adi tarafsiz oldu
# ("chemprop_pred" -> "aktivite_tahmini"). ESKI ADLI DOSYALAR DURUYOR:
# yayindaki bes hedefin dosyalari ve kullanicilarin daha once indirdigi
# paketler. Gecis destegi olmazsa o dosyalarda siralama sutunu
# BULUNAMAZ ve sessizce bozulurdu.
print("\n== A75: eski sutun adi uyumu ==")
import pandas as _pd  # noqa: E402

_eski_ad = "chemprop" + "_pred"      # toplu degistirme bu satiri bozmasin
ok("sozlukte eski ad -> yeni ad yaziyor",
   C.ESKI_SUTUN_ADLARI.get(_eski_ad) == "aktivite_tahmini",
   str(C.ESKI_SUTUN_ADLARI))
_d1 = _pd.DataFrame({"ligand_id": ["a"], _eski_ad: [7.5]})
_c1 = C.eski_sutun_adlarini_cevir(_d1)
ok("eski adli dosya yeni ada cevriliyor",
   "aktivite_tahmini" in _c1.columns and _eski_ad not in _c1.columns,
   str(list(_c1.columns)))
ok("deger KORUNUYOR (cevirme veriyi degistirmiyor)",
   float(_c1["aktivite_tahmini"].iloc[0]) == 7.5)
_d2 = _pd.DataFrame({"ligand_id": ["a"], "aktivite_tahmini": [7.5]})
ok("yeni adli dosyaya dokunulmuyor",
   list(C.eski_sutun_adlarini_cevir(_d2).columns) == list(_d2.columns))
_d3 = _pd.DataFrame({"ligand_id": ["a"], _eski_ad: [1.0],
                     "aktivite_tahmini": [7.5]})
_c3 = C.eski_sutun_adlarini_cevir(_d3)
ok("iki ad da varsa YENI ad eziliMIyor",
   float(_c3["aktivite_tahmini"].iloc[0]) == 7.5 and _eski_ad in _c3.columns)
ok("tablo yoksa cokmuyor", C.eski_sutun_adlarini_cevir(None) is None)
# Grafik dosyasinin eski adi da taniniyor (indirilmis paketler).
_son = (PROJE / "app" / "sonuclar.py").read_text(encoding="utf-8")
ok("indirme paketi eski grafik adini da taniyor",
   "03_" + _eski_ad.split("_")[0] + "_parity.png" in _son
   and "03_aktivite_tahmini_parity.png" in _son)
# ASAMA 6 ve 7 gercekten cagiriyor mu (sozluk var ama kullanilmiyorsa
# gecis destegi YOK demektir).
for _y, _ad in (("06_consensus_ranking.py", "asama 6"),
                ("07_yayinla.py", "asama 7"),
                ("ligand_defteri.py", "ligand defteri"),
                ("04_docking.py", "asama 4")):
    ok(f"{_ad} gecis destegini cagiriyor",
       "eski_sutun_adlarini_cevir" in
       (PROJE / "src" / _y).read_text(encoding="utf-8"))

print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
shutil.rmtree(GECICI, ignore_errors=True)
sys.exit(0 if KALAN == 0 else 1)
