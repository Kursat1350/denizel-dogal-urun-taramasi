#!/usr/bin/env python3
"""AŞAMA 4 docking: poz onbellegi + sert zaman asimi + ilerleme testi.

Gercek vina binary'si yok; `run_vina` taklit ediliyor. Taklit edilen SADECE
vina cagrisi — onbellek damgasi, parse_vina_scores, ilerleme ve zaman asimi
yollari GERCEK koddur.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SRC = Path(sys.argv[1]).resolve()
KOK = Path(tempfile.mkdtemp(prefix="gbm_dock_"))
os.environ["GBM_ROOT"] = str(KOK)
sys.path.insert(0, str(SRC))

import common as C      # noqa: E402
import config           # noqa: E402

config.ensure_dirs()

_spec = importlib.util.spec_from_file_location("dock4", SRC / "04_docking.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)

GECTI, KALDI = [], []


def denetle(ad: str, kosul: bool, not_: str = "") -> None:
    (GECTI if kosul else KALDI).append(ad)
    print(f"  [{'OK ' if kosul else 'HATA'}] {ad}" + (f"  -> {not_}" if not_ else ""))


# ---------------------------------------------------------------------------
TAKILAN = "LIG_TAKILAN"
CAGRI = {"n": 0, "sinirlar": []}
GERCEK_RUN_VINA = D.run_vina


def taklit_run_vina(ligand_pdbqt, out_pdbqt, box, exhaustiveness,
                    num_modes=None, cpu=None, seed=None, receptor_pdbqt=None,
                    timeout=None):
    CAGRI["n"] += 1
    CAGRI["sinirlar"].append(timeout)
    out_pdbqt = Path(out_pdbqt)
    if TAKILAN in str(ligand_pdbqt):
        time.sleep(0.2)
        # vina'nin yarim biraktigi cikti: sonraki kosuda "tamam" sanilmamali
        out_pdbqt.parent.mkdir(parents=True, exist_ok=True)
        out_pdbqt.write_text("MODEL 1\n(yarim)\n", encoding="utf-8")
        raise subprocess.TimeoutExpired(cmd=["vina"], timeout=timeout or 0)
    out_pdbqt.parent.mkdir(parents=True, exist_ok=True)
    out_pdbqt.write_text(
        "MODEL 1\nREMARK VINA RESULT:      -8.400      0.000      0.000\nENDMDL\n"
        "MODEL 2\nREMARK VINA RESULT:      -6.100      1.820      3.400\nENDMDL\n",
        encoding="utf-8")
    out_pdbqt.with_suffix(".log").write_text("taklit vina log\n", encoding="utf-8")
    time.sleep(0.05)
    return C.parse_vina_scores(out_pdbqt)


D.run_vina = taklit_run_vina

KUTU = {"center_x": 22.014, "center_y": 0.253, "center_z": 52.794,
        "size_x": 26.34, "size_y": 20.0, "size_z": 20.0}
SMI = {"LIG_A": "CCOc1ccccc1", "LIG_B": "CC(=O)Oc1ccccc1C(=O)O",
       # 14 donebilen bag: ROTB_SLOW_WARN (10) esigini gercekten gecsin
       TAKILAN: "CCCCCCCCCCCCCCCCO", "LIG_C": "c1ccc2[nH]ccc2c1"}
# Yollar config'ten okunuyor: hedef secilebilir olunca ciktilar
# KOK/docking degil KOK/<hedef>/docking altina gidiyor. Sabit yazilmis yol
# bu testi "0 damga" diye dusuruyordu — hata kodda degil testteydi.
ISLER = [{"ligand_id": k, "safe": D.safe_name(k), "smiles": v,
          "pdbqt": config.DOCKING_DIR / "ligands" / f"{D.safe_name(k)}.pdbqt"}
         for k, v in SMI.items()]

print("=== 1) ILK KOSU (hepsi yeniden dock edilir) ===")
t0 = time.time()
res1 = D.dock_all(ISLER, KUTU, exhaustiveness=16, n_jobs=2, timeout_s=5)
sure1 = time.time() - t0
# A42: ikinci kosunun "daha az is yaptigi" ARTIK SUREYLE DEGIL cagri
# sayisiyla olculuyor; ilk kosunun sayisi burada saklaniyor.
cagri1 = CAGRI["n"]
print(f"  sure: {sure1:.1f} s, vina cagrisi: {CAGRI['n']}")

denetle("4 ligandin hepsi sonuclandi", len(res1) == 4, f"{len(res1)}")
denetle("vina 4 kez cagrildi", CAGRI["n"] == 4, f"{CAGRI['n']}")
denetle("zaman asimi sinir olarak gecti", set(CAGRI["sinirlar"]) == {5},
        str(set(CAGRI["sinirlar"])))
ok1 = res1[res1["status"] == "ok"]
denetle("3 ligand basarili", len(ok1) == 3, f"{len(ok1)}")
za = res1[res1["status"] == "zaman_asimi"]
denetle("takilan ligand zaman_asimi olarak isaretlendi",
        len(za) == 1 and za["ligand_id"].iloc[0] == TAKILAN, str(list(za["ligand_id"])))
denetle("zaman asimi satirinda aciklama var",
        bool(za["error"].iloc[0]) and "5 s" in za["error"].iloc[0], za["error"].iloc[0])
denetle("basarili satirlarda afinite dogru",
        set(ok1["vina_affinity"]) == {-8.4}, str(sorted(set(ok1["vina_affinity"]))))
denetle("en kotu mod da okundu", set(ok1["vina_affinity_worst"]) == {-6.1})
denetle("ilk kosuda hicbiri onbellekten gelmedi",
        not ok1["cached"].any())
denetle("sureler kaydedildi", (ok1["seconds"] > 0).all(), str(list(ok1["seconds"])))

POZ = config.DOCKING_DIR / "poses"
damgalar = sorted(p.name for p in POZ.glob("*.stamp"))
denetle("yalnizca basarili 3 ligand icin damga yazildi", len(damgalar) == 3,
        f"{len(damgalar)}")
denetle("zaman asimina dusen ligandin damgasi YOK",
        not any(D.safe_name(TAKILAN) in d for d in damgalar))
denetle("zaman asimina dusen ligandin yarim cikti dosyasi SILINDI",
        not (POZ / f"{D.safe_name(TAKILAN)}_out.pdbqt").exists())

print("\n=== 2) IKINCI KOSU (onbellek: yeniden dock ETMEMELI) ===")
CAGRI["n"] = 0
t0 = time.time()
res2 = D.dock_all(ISLER, KUTU, exhaustiveness=16, n_jobs=2, timeout_s=5)
sure2 = time.time() - t0
print(f"  sure: {sure2:.1f} s, vina cagrisi: {CAGRI['n']}")

ok2 = res2[res2["status"] == "ok"]
denetle("basarili 3 ligand onbellekten geldi",
        len(ok2) == 3 and bool(ok2["cached"].all()), f"{len(ok2)}")
denetle("vina yalnizca takilan ligand icin cagrildi", CAGRI["n"] == 1,
        f"{CAGRI['n']}")
denetle("onbellekten gelen afiniteler ayni", set(ok2["vina_affinity"]) == {-8.4})
# A42 (21 ve 23 Aralik 2026'da IKI KEZ goruldu): burada eskiden
# `sure2 < sure1` vardi -- DUVAR SAATINE bakan bir denetim. Tam paket
# kosarken (otuzdan fazla suit arka arkaya) makine yuklu oluyor ve
# onbellekli ikinci kosum birincisinden YAVAS olculebiliyor; suit sebepsiz
# dusuyor, tek basina kosunca temiz cikiyordu. Kaybolan basarisizlik
# avlamak, olmayan bir kusurun pesinde kosmaktir.
#
# Onbellegin isi SURE KISALTMAK degil, IS ATLAMAK. Olculmesi gereken de bu:
# ayni soru artik bir OLGUYA soruluyor. Makine yukunden etkilenmiyor.
denetle("ikinci kosu daha AZ is yapti (vina cagrisi dustu)",
        CAGRI["n"] < cagri1, f"{CAGRI['n']} < {cagri1}")
# Sure yine EKRANA yaziliyor (yukarida), ama artik bir denetim degil:
# bilgi olarak degerli, hukum olarak guvenilmez.

print("\n=== 3) AYARLAR DEGISINCE ONBELLEK GECERSIZ ===")
CAGRI["n"] = 0
res3 = D.dock_all(ISLER, KUTU, exhaustiveness=8, n_jobs=2, timeout_s=5)
denetle("exhaustiveness degisti -> hepsi yeniden dock edildi", CAGRI["n"] == 4,
        f"{CAGRI['n']}")
denetle("yeni ayarla gelen satirlar onbellek degil",
        not res3[res3["status"] == "ok"]["cached"].any())

CAGRI["n"] = 0
KUTU2 = dict(KUTU, center_x=30.0)
D.dock_all(ISLER, KUTU2, exhaustiveness=8, n_jobs=2, timeout_s=5)
denetle("grid kutusu degisti -> hepsi yeniden dock edildi", CAGRI["n"] == 4,
        f"{CAGRI['n']}")

CAGRI["n"] = 0
ISLER_YENI = [dict(j) for j in ISLER]
ISLER_YENI[0]["smiles"] = "CCCOc1ccccc1"      # ayni kimlik, BASKA molekul
D.dock_all(ISLER_YENI, KUTU2, exhaustiveness=8, n_jobs=2, timeout_s=5)
denetle("SMILES degisen ligand yeniden dock edildi (sessiz eski poz yok)",
        CAGRI["n"] >= 2, f"{CAGRI['n']}")

print("\n=== 4) MALIYET RAPORU (gercek kod, rdkit ile) ===")
maliyet = D.docking_cost_report(ISLER, exhaustiveness=16, n_jobs=2,
                               redock={"seconds": 128.0}, redock_exh=32)
denetle("ligand sayisi raporlandi", maliyet["n_ligand"] == 4, str(maliyet["n_ligand"]))
denetle("medyan donebilen bag hesaplandi", maliyet["rotb_median"] is not None,
        str(maliyet["rotb_median"]))
# 128 s x (16/32) = 64 s/ligand; 4 ligand / 2 is = 128 s = 2.1 dk
denetle("sure tahmini olculen redocking suresinden tureyor",
        abs(maliyet["estimate_minutes"] - 2.1) < 0.2, str(maliyet["estimate_minutes"]))
denetle("yavas ligand (>10 burulma) bulundu", maliyet["n_slow"] >= 1,
        f"{maliyet['n_slow']} {maliyet['slow_ids']}")

maliyet_yok = D.docking_cost_report(ISLER, 16, 2, {"skipped": True}, None)
denetle("redocking atlandiysa tahmin uretilmez (uydurma yok)",
        maliyet_yok["estimate_minutes"] is None)

print("\n=== 5) NABIZ: uzun suren ligand bildiriliyor mu ===")
config.VINA_HEARTBEAT_S = 1


def yavas_run_vina(ligand_pdbqt, out_pdbqt, box, exhaustiveness, num_modes=None,
                   cpu=None, seed=None, receptor_pdbqt=None, timeout=None):
    time.sleep(3.0)
    return taklit_run_vina(ligand_pdbqt, out_pdbqt, box, exhaustiveness,
                           timeout=timeout)


D.run_vina = yavas_run_vina
import io                                            # noqa: E402
import contextlib                                    # noqa: E402

tampon = io.StringIO()
with contextlib.redirect_stdout(tampon):
    D.dock_all([ISLER[1]], dict(KUTU, center_y=9.0), exhaustiveness=16,
               n_jobs=1, timeout_s=30)
cikti = tampon.getvalue()
print("  --- yakalanan cikti ---")
for satir in cikti.splitlines():
    print("  " + satir)
denetle("nabiz satiri basildi", "SURUYOR" in cikti)
denetle("nabiz hangi ligandin surdugunu soyluyor", "LIG_B" in cikti)
denetle("ilerleme satirinda afinite var", "-8.40 kcal/mol" in cikti)

print("\n" + "=" * 70)
print(f"GECEN: {len(GECTI)}   KALAN: {len(KALDI)}")
if KALDI:
    for ad in KALDI:
        print(f"  !! {ad}")
print("SONUC:", "GECTI" if not KALDI else "BASARISIZ")
sys.exit(0 if not KALDI else 1)
