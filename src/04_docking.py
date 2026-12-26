#!/usr/bin/env python3
"""
AŞAMA 4 — Hedef Hazırlığı, Redocking Doğrulaması ve Moleküler Docking
======================================================================

1. RCSB'den seçilen hedefin PDB yapısı otomatik indirilir (varsayılan 1M17).
2. Su molekülleri silinir, ko-kristal ligand ayrıştırılır (HET kodu hedef
   tanımında yoksa PDB dosyasından OTOMATİK seçilir — en çok ağır atomlu,
   çözücü/kofaktör/modifiye-rezidü olmayan HET grubu; seçim raporlanır),
   eksik hidrojenler eklenir (pdb2pqr/PROPKA varsa pH 7.4'te; yoksa OpenBabel).
3. Bağlanma cebinin merkezi AQ4'ün ağır atom ağırlık merkezinden OTOMATİK
   hesaplanır (center_x/y/z) ve grid kutusu boyutu ligand sınırlarına göre
   belirlenir -> docking/grid_box.json
4. Reseptör PDBQT'ye çevrilir (Meeko varsa onunla, yoksa OpenBabel -xr).
5. PROTOKOL DOĞRULAMA (REDOCKING): AQ4 kristal pozundan sökülüp aynı kutuda
   yeniden bağlanır; simetriyle düzeltilmiş, hizalama YAPILMAYAN RMSD
   hesaplanır ve RMSD < 2.0 Å kontrolü otomatik yazdırılır.
6. AŞAMA 3'ten gelen CMNPD adayları + kontrol olarak Erlotinib aynı grid
   kutusunda AutoDock Vina ile dock edilir (sabit tohum, paralel).

Çıktılar (Drive):
  docking/1M17.pdb, receptor_clean.pdb, receptor_h.pdb, receptor.pdbqt
  docking/ligand_AQ4_crystal.sdf, grid_box.json
  docking/redock/ + results/redock_validation.json
  docking/poses/<ligand>.pdbqt, docking/docking_poses_best.sdf
  results/docking_results.csv
  figures/04_vina_affinity.png
  logs/04_docking_summary.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config
import hiz_kaydi as HK
import kismi_kayit as KK
import onbellek as OB

STAGE = "04_docking"
LIG_DIR = config.DOCKING_DIR / "ligands"
POSE_DIR = config.DOCKING_DIR / "poses"
REDOCK_DIR = config.DOCKING_DIR / "redock"


# ---------------------------------------------------------------------------
# 1. Protein hazırlığı
# ---------------------------------------------------------------------------
def prepare_receptor(force: bool = False) -> Dict[str, Any]:
    """
    Reseptörü hazırla. HEDEFTEN BAĞIMSIZ: ko-kristal ligandın HET kodu ve
    reseptör zinciri hedef tanımında verilmemişse PDB dosyasının kendisinden
    çıkarılır (common.hedef_cozumle). Çıkarım sonucu ekrana basılır ve
    docking/hedef_cozum.json'a yazılır — hangi cebe docking yapıldığı
    raporlanabilir olsun.
    """
    config.DOCKING_DIR.mkdir(parents=True, exist_ok=True)
    cozum = C.hedef_cozumle(force=force)
    lig_resname = cozum["ligand_resname"]
    zincir = cozum["zincir"] or None
    pdb_raw = config.DOCKING_DIR / f"{config.PDB_ID}.pdb"
    C.download(config.PDB_URL, pdb_raw, force=force)

    lines = C.read_pdb_lines(pdb_raw)
    n_water = sum(1 for ln in lines if ln[:6] in ("ATOM  ", "HETATM")
                  and C.pdb_field(ln, 17, 20).upper() in C.WATER_NAMES)

    het_report: Dict[str, Any] = {}
    rec_lines = C.extract_receptor_lines(lines, chain=zincir,
                                         drop_waters=True, report=het_report)
    # Ligandın SEÇİLEN KOPYASI (resnum ile): 2HYY'de imatinib dört kez geçiyor,
    # hepsi birleşince grid kutusu tüm proteini kaplıyordu.
    lig_lines = C.extract_hetero_lines(lines, lig_resname,
                                       chain=cozum["ligand_zincir"],
                                       resnum=cozum["ligand_resnum"])
    if not lig_lines:
        lig_lines = C.extract_hetero_lines(lines, lig_resname, chain=zincir)
    if not lig_lines:
        lig_lines = C.extract_hetero_lines(lines, lig_resname)
    if not rec_lines:
        raise RuntimeError(
            f"{config.PDB_ID}: reseptor atomu bulunamadi"
            + (f" (zincir {zincir})" if zincir else "")
            + ". Zincir secimi yanlis olabilir: --zincir ile elle ver.")
    if not lig_lines:
        raise RuntimeError(f"{config.PDB_ID}: {lig_resname} ligandi bulunamadi.")

    rec_clean = C.write_pdb(C.renumber_pdb_serials(rec_lines),
                            config.DOCKING_DIR / "receptor_clean.pdb")
    lig_pdb = C.write_pdb(lig_lines,
                          config.DOCKING_DIR / f"ligand_{lig_resname}_crystal.pdb")

    n_res = len({(C.pdb_field(l, 21, 22), C.pdb_field(l, 22, 26)) for l in rec_lines})
    C.check("PDB", config.PDB_ID)
    C.check("silinen su molekulu (atom)", n_water)
    C.check("reseptor atomu / rezidu", f"{len(rec_lines)} / {n_res}")
    C.check(f"{lig_resname} ligand atomu", len(lig_lines))
    C.check("atilan altLoc != A satiri", het_report.get("n_altloc_dropped", 0))
    # DÜZELTME: eskiden TUM hetero rezidüler sessizce atılıyordu; artık
    # hangilerinin atıldığı/korunduğu ekrana ve özete yazılıyor.
    dropped_het = het_report.get("hetero_dropped") or {}
    kept_het = het_report.get("hetero_kept") or {}
    C.check("reseptorde korunan hetero rezidu", kept_het or "yok")
    C.check("reseptorden atilan hetero rezidu", dropped_het or "yok",
            ok=None if not dropped_het else True)
    if dropped_het:
        print(f"    (not: {', '.join(dropped_het)} atildi. Yapisal kofaktor "
              f"korumak icin config.KEEP_HETERO_RESNAMES'e ekle.)")

    # --- grid kutusu
    lig_coords = C.pdb_coords(lig_lines, heavy_only=True)
    box = C.compute_box(lig_coords)
    (config.DOCKING_DIR / "grid_box.json").write_text(json.dumps(box, indent=2))
    C.check("grid merkezi (x,y,z)",
            f"{box['center_x']}, {box['center_y']}, {box['center_z']}")
    C.check("grid boyutu (x,y,z) A",
            f"{box['size_x']} x {box['size_y']} x {box['size_z']}")
    C.check("kutu ligandi tam kapsiyor", box["contains_ligand"],
            ok=bool(box["contains_ligand"]))
    C.check("kutu min/max sinirina takildi", box["size_clamped"],
            ok=not box["size_clamped"])

    # --- hidrojen ekleme
    rec_h = config.DOCKING_DIR / "receptor_h.pdb"
    h_tool = add_hydrogens(rec_clean, rec_h)
    C.check("hidrojen ekleme araci", h_tool)
    n_h = sum(1 for ln in C.read_pdb_lines(rec_h)
              if ln[:6] in ("ATOM  ", "HETATM")
              and (C.pdb_field(ln, 76, 78).upper() == "H"
                   or C.pdb_field(ln, 12, 16).startswith("H")))
    C.check("eklenen hidrojen atomu", n_h, ok=n_h > 0)

    # --- PDBQT
    rec_pdbqt = config.DOCKING_DIR / "receptor.pdbqt"
    r_tool = receptor_to_pdbqt(rec_h, rec_pdbqt)
    n_pdbqt = sum(1 for ln in rec_pdbqt.read_text(errors="replace").splitlines()
                  if ln.startswith(("ATOM", "HETATM")))
    C.check("reseptor PDBQT araci", r_tool)
    C.check("PDBQT atom sayisi", n_pdbqt, ok=n_pdbqt > 1000)

    return {"pdb": str(pdb_raw), "receptor_clean": str(rec_clean),
            "receptor_h": str(rec_h), "receptor_pdbqt": str(rec_pdbqt),
            "ligand_pdb": str(lig_pdb), "box": box,
            "hedef": config.HEDEF.anahtar,
            "pdb_id": config.PDB_ID,
            "ligand_resname": lig_resname,
            "ligand_secim_yolu": cozum["ligand_secim_yolu"],
            "zincir": zincir, "zincir_secimi": cozum["zincir_secimi"],
            "kilit_rezidu": cozum["kilit_rezidu"],
            "kilit_rezidu_kaynagi": cozum["kilit_rezidu_kaynagi"],
            "chembl_dogrulama": cozum.get("chembl"),
            "n_waters_removed": n_water, "n_receptor_atoms": len(rec_lines),
            "n_residues": n_res, "h_tool": h_tool, "pdbqt_tool": r_tool,
            "n_hydrogens": n_h,
            "hetero_dropped": dropped_het, "hetero_kept": kept_het,
            "n_altloc_dropped": het_report.get("n_altloc_dropped", 0)}


def add_hydrogens(in_pdb: Path, out_pdb: Path) -> str:
    """pdb2pqr (PROPKA, pH 7.4) tercih edilir; yoksa OpenBabel -h -p 7.4."""
    import shutil as _sh

    pdb2pqr = _sh.which("pdb2pqr30") or _sh.which("pdb2pqr")
    if pdb2pqr:
        pqr = out_pdb.with_suffix(".pqr")
        variants = [
            [pdb2pqr, "--ff=AMBER", "--titration-state-method=propka",
             "--with-ph=7.4", "--keep-chain", "--drop-water",
             f"--pdb-output={out_pdb}", str(in_pdb), str(pqr)],
            [pdb2pqr, "--ff=AMBER", "--keep-chain", "--drop-water",
             f"--pdb-output={out_pdb}", str(in_pdb), str(pqr)],
        ]
        for cmd in variants:
            try:
                C.run_cmd(cmd, timeout=1800)
                if out_pdb.exists() and out_pdb.stat().st_size > 0:
                    return "pdb2pqr+propka (pH 7.4)" if "propka" in " ".join(cmd) else "pdb2pqr (AMBER)"
            except Exception as exc:  # noqa: BLE001
                print(f"    [uyari] pdb2pqr denemesi basarisiz: {type(exc).__name__}")
    obabel = C.find_binary("obabel")
    C.run_cmd([obabel, str(in_pdb), "-O", str(out_pdb), "-h", "-p", "7.4"], timeout=1800)
    return "openbabel (-h -p 7.4)"


def receptor_to_pdbqt(rec_h: Path, out_pdbqt: Path) -> str:
    """Meeko mk_prepare_receptor varsa onu dene, yoksa OpenBabel -xr."""
    import shutil as _sh

    mk = _sh.which("mk_prepare_receptor.py") or _sh.which("mk_prepare_receptor")
    if mk:
        try:
            C.run_cmd([mk, "--read_pdb", str(rec_h), "-o",
                       str(out_pdbqt.with_suffix("")), "-p"], timeout=1800)
            cand = out_pdbqt.with_suffix("").with_suffix(".pdbqt")
            if cand.exists() and cand != out_pdbqt:
                cand.replace(out_pdbqt)
            if out_pdbqt.exists() and out_pdbqt.stat().st_size > 0:
                return "meeko mk_prepare_receptor"
        except Exception as exc:  # noqa: BLE001
            print(f"    [uyari] Meeko reseptor hazirligi basarisiz: {type(exc).__name__}")
    obabel = C.find_binary("obabel")
    C.run_cmd([obabel, str(rec_h), "-O", str(out_pdbqt), "-xr",
               "--partialcharge", "gasteiger"], timeout=1800)
    atilan = pdbqt_etiket_temizle(out_pdbqt)
    if atilan:
        ayrinti = ", ".join(f"{k}x{v}" for k, v in sorted(atilan.items()))
        print(f"    [duzeltme] Vina'nin kabul etmedigi {sum(atilan.values())} "
              f"satir reseptor PDBQT'sinden atildi: {ayrinti}")
        # Arac adina yaziliyor ki ozet JSON'da da gorunsun: dosyadan satir
        # silindigini yalnizca konsola basmak, log kaybolunca iz birakmaz.
        return f"openbabel -xr (gasteiger; atilan satir: {ayrinti})"
    return "openbabel -xr (gasteiger)"


# Vina 1.2.5'in RIGID RESEPTORDE kabul ettigi satir etiketleri.
# OLCULEN KUSUR (c-MET / 2WGJ, 16 Aralik 2026): meeko mk_prepare_receptor
# RuntimeError verince yedek yol OpenBabel -xr'ye dustu. OpenBabel ciktiya
# COMPND ve AUTHOR basligi yaziyor; Vina bunu gorunce
#     PDBQT parsing error: Unknown or inappropriate tag found in rigid receptor.
#     > COMPND    .../receptor_clean.pdb
# deyip CIKIYOR. Yani yedek yol, tam da ihtiyac duyuldugu makinede
# (meeko'nun calismadigi makinede) yerlestirmeyi HER ZAMAN dusuruyordu.
# VEGFR2'de gorulmedi cunku orada meeko calisti ve ATOM'dan baska satir
# yazmadi -- kusur yalnizca yedek yolda, yani en az test edilen yolda.
PDBQT_GECERLI_ETIKET = frozenset({
    "ATOM", "HETATM", "TER", "END", "ENDMDL", "MODEL", "REMARK",
    "ROOT", "ENDROOT", "BRANCH", "ENDBRANCH", "TORSDOF", "TITLE",
})


def pdbqt_etiket_temizle(yol: Path) -> Dict[str, int]:
    """PDBQT'den Vina'nin tanimadigi satirlari at. Atilanlari sayarak dondur.

    Satirlar SESSIZCE atilmiyor: hangi etiketten kac satir atildigi hem
    donduruluyor hem de ozet JSON'a yaziliyor. Bir dosyadan satir silip
    bunu soylememek, sonraki kisiye gorunmeyen bir degisiklik birakmaktir.
    """
    try:
        satirlar = yol.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return {}
    tutulan: List[str] = []
    atilan: Dict[str, int] = {}
    for satir in satirlar:
        etiket = satir[:6].strip().upper()
        if not satir.strip() or etiket in PDBQT_GECERLI_ETIKET:
            tutulan.append(satir)
        else:
            atilan[etiket] = atilan.get(etiket, 0) + 1
    if atilan:
        yol.write_text("\n".join(tutulan) + "\n", encoding="utf-8",
                       newline="\n")
    return atilan


# ---------------------------------------------------------------------------
# 2. Kristal ligand -> RDKit (doğru bağ dereceleriyle)
# ---------------------------------------------------------------------------
def crystal_ligand_mol(lig_pdb: Path, resname: Optional[str] = None) -> Any:
    from rdkit import Chem
    from rdkit.Chem import AllChem

    resname = (resname or config.hedef_cozum().get("ligand_resname")
               or config.LIGAND_RESNAME or "LIG").upper()
    tpl_path = config.DOCKING_DIR / f"{resname}_ideal.sdf"
    template = None
    try:
        C.download(config.HEDEF.ligand_ideal_sdf_url(resname), tpl_path)
        supp = Chem.SDMolSupplier(str(tpl_path), removeHs=True)
        template = next((m for m in supp if m is not None), None)
    except Exception as exc:  # noqa: BLE001
        print(f"    [uyari] {resname}_ideal.sdf indirilemedi: {exc}")
    if template is None:
        # Yedek şablon: hedefin kontrol SMILES'i. EGFR'de bu Erlotinib'tir ve
        # AQ4 ile aynı moleküldür; başka bir hedefte kontrol ko-kristal
        # ligandın kendisinden türetildiği için yine uyumludur. Uyumsuzsa
        # AssignBondOrdersFromTemplate hata verir ve ham yapı kullanılır.
        yedek = config.kontrol_smiles()
        template = Chem.MolFromSmiles(yedek) if yedek else None
        if template is None:
            raise RuntimeError(
                f"{resname} icin bag derecesi sablonu yok: ideal SDF "
                "indirilemedi ve hedefin kontrol SMILES'i de yok. Internet "
                "baglantisini kontrol et ya da hedef tanimina kontrol_smiles "
                "ekle.")
        print("    [not] bag derecesi sablonu olarak hedefin kontrol "
              "SMILES'i kullanildi")

    raw = None
    for sanitize in (True, False):
        raw = Chem.MolFromPDBFile(str(lig_pdb), removeHs=True, sanitize=sanitize,
                                  proximityBonding=True)
        if raw is not None:
            if not sanitize:
                Chem.SanitizeMol(raw, Chem.SanitizeFlags.SANITIZE_ALL
                                 ^ Chem.SanitizeFlags.SANITIZE_PROPERTIES
                                 ^ Chem.SanitizeFlags.SANITIZE_KEKULIZE,
                                 catchErrors=True)
            break
    if raw is None:
        raise RuntimeError("Kristal ligand PDB'si RDKit ile okunamadi.")
    try:
        mol = AllChem.AssignBondOrdersFromTemplate(template, raw)
    except Exception as exc:  # noqa: BLE001
        print(f"    [uyari] bag derecesi atamasi basarisiz ({exc}); ham yapi kullanilacak")
        Chem.SanitizeMol(raw, Chem.SanitizeFlags.SANITIZE_ALL
                         ^ Chem.SanitizeFlags.SANITIZE_PROPERTIES, catchErrors=True)
        mol = raw
    mol.SetProp("_Name", f"{resname}_crystal")
    out = config.DOCKING_DIR / f"ligand_{resname}_crystal.sdf"
    w = Chem.SDWriter(str(out))
    w.write(mol)
    w.close()
    C.check("kristal ligand agir atom", mol.GetNumHeavyAtoms())
    C.check("kristal ligand SMILES", Chem.MolToSmiles(Chem.RemoveHs(mol)))
    return mol


# ---------------------------------------------------------------------------
# 3. Vina çalıştırma
# ---------------------------------------------------------------------------
_VINA_VERSION: Optional[str] = None


def vina_version() -> str:
    """Vina sürümü (bir kez sorulup önbelleğe alınır — eskiden her çağrıda
    ayrı bir alt süreç açılıyordu)."""
    global _VINA_VERSION
    if _VINA_VERSION is not None:
        return _VINA_VERSION
    try:
        vina = C.find_binary("vina")
        proc = C.run_cmd([vina, "--version"], timeout=120, check_rc=False)
        _VINA_VERSION = (proc.stdout or proc.stderr).strip().splitlines()[0]
    except Exception:
        _VINA_VERSION = "bilinmiyor"
    return _VINA_VERSION


def run_vina(ligand_pdbqt: Path, out_pdbqt: Path, box: Dict[str, float],
             exhaustiveness: int, num_modes: int = config.VINA_NUM_MODES,
             cpu: int = config.VINA_CPU_PER_JOB, seed: int = config.VINA_SEED,
             receptor_pdbqt: Optional[Path] = None,
             timeout: int = config.VINA_TIMEOUT_S) -> List[Dict[str, float]]:
    vina = C.find_binary("vina")
    rec = receptor_pdbqt or (config.DOCKING_DIR / "receptor.pdbqt")
    out_pdbqt.parent.mkdir(parents=True, exist_ok=True)
    log_path = out_pdbqt.with_suffix(".log")
    cmd = [
        vina,
        "--receptor", str(rec),
        "--ligand", str(ligand_pdbqt),
        "--center_x", box["center_x"], "--center_y", box["center_y"],
        "--center_z", box["center_z"],
        "--size_x", box["size_x"], "--size_y", box["size_y"],
        "--size_z", box["size_z"],
        "--exhaustiveness", exhaustiveness,
        "--num_modes", num_modes,
        "--seed", seed,
        "--cpu", cpu,
        "--out", str(out_pdbqt),
    ]
    # DÜZELTME: burada 7200 s (2 saat) yazıyordu. Bir ligand bu süreyi yerse
    # 2 işçili bir koşuda ilerlemenin yarısı 2 saat durur. Sınır artık
    # config.VINA_TIMEOUT_S ve aşan ligand atlanıp kimliğiyle raporlanır.
    proc = C.run_cmd(cmd, timeout=timeout)
    log_path.write_text((proc.stdout or "") + "\n" + (proc.stderr or ""), encoding="utf-8")
    scores = C.parse_vina_scores(out_pdbqt)
    if not scores:
        raise RuntimeError(f"Vina skoru okunamadi: {out_pdbqt}")
    return scores


# ---------------------------------------------------------------------------
# 4. Redocking doğrulaması
# ---------------------------------------------------------------------------
def redock_validation(crystal_mol: Any, box: Dict[str, float],
                      exhaustiveness: int) -> Dict[str, Any]:
    from rdkit import Chem
    from rdkit.Chem import AllChem

    REDOCK_DIR.mkdir(parents=True, exist_ok=True)
    ref = Chem.RemoveHs(Chem.Mol(crystal_mol))
    ref_smiles = Chem.MolToSmiles(ref)

    # Kristal konformasyonundan başlanır; Vina başlangıç pozunu/torsiyonları
    # kendisi rastgeleleştirir, dolayısıyla bu geçerli bir redocking testidir.
    probe = Chem.Mol(crystal_mol)
    probe = Chem.AddHs(probe, addCoords=True)
    try:
        AllChem.MMFFOptimizeMolecule(probe, maxIters=200)
    except Exception:
        pass

    lig_pdbqt, tool = C.mol_to_pdbqt(probe, REDOCK_DIR / "kristal_input.pdbqt")
    C.check("redocking ligand PDBQT araci", tool)

    out = REDOCK_DIR / "kristal_redocked.pdbqt"
    # Bu tek koşu aynı zamanda aday docking'i için SÜRE ÖLÇÜMÜDÜR: aşağıda
    # beklenen toplam süreyi bundan ölçekleyerek bildiriyoruz, böylece
    # kullanıcı saatler sonra değil hemen ne kadar süreceğini görüyor.
    # Sınır oranlı büyütülür (redocking'de exhaustiveness 32, adaylarda 16).
    t_vina = time.time()
    scores = run_vina(lig_pdbqt, out, box, exhaustiveness=exhaustiveness,
                      num_modes=config.VINA_NUM_MODES,
                      timeout=max(config.VINA_TIMEOUT_S * 4, 1800))
    redock_saniye = time.time() - t_vina
    C.check("redocking Vina suresi (s)", f"{redock_saniye:.0f}")

    # DÜZELTME (kritik): pdbqt_to_rdkit artik MODEL bloklariyla BIREBIR hizali
    # bir liste donduruyor ve cevrilemeyen poz icin None koyuyor. Eskiden
    # cevrilemeyen pozlar listeden sessizce dusuyor, poses[i] <-> scores[i]
    # eslesmesi kayiyor ve yanlis afinite/RMSD etiketleniyordu. Ayrica Meeko
    # yolunda 9 poz yerine tek poz goruluyor, "tum pozlar arasinda en dusuk
    # RMSD" olcutu anlamsiz kaliyordu.
    poses = C.pdbqt_to_rdkit(out, template_smiles=ref_smiles)
    if not any(p is not None for p in poses):
        raise RuntimeError("Redocking pozlarinin hicbiri RDKit'e cevrilemedi.")
    if len(poses) != len(scores):
        C.warn(f"poz sayisi ({len(poses)}) ile Vina skor sayisi ({len(scores)}) "
               f"farkli; ortak uzunluk kullanilacak")
    n = min(len(poses), len(scores))

    rmsds: List[float] = []
    for pose in poses[:n]:
        if pose is None:
            rmsds.append(float("nan"))
            continue
        try:
            rmsds.append(C.symmetry_rmsd(pose, ref))
        except Exception as exc:  # noqa: BLE001
            C.warn(f"poz RMSD'si hesaplanamadi: {exc}")
            rmsds.append(float("nan"))

    # Vina pozlarını sdf olarak sakla (indeks hizasi korunur)
    w = Chem.SDWriter(str(REDOCK_DIR / "kristal_redocked.sdf"))
    n_written = 0
    for i in range(n):
        pose = poses[i]
        if pose is None:
            continue
        pose.SetProp("pose_index", str(i + 1))
        pose.SetProp("vina_affinity", f"{scores[i]['affinity']:.3f}")
        pose.SetProp("rmsd_to_crystal", f"{rmsds[i]:.3f}")
        safe = C.sanitize_for_write(pose)
        if safe is None:
            continue
        w.write(safe)
        n_written += 1
    w.close()

    valid = [r for r in rmsds if np.isfinite(r)]
    top_rmsd = rmsds[0] if rmsds else float("nan")
    best_rmsd = float(np.nanmin(rmsds)) if valid else float("nan")
    best_idx = int(np.nanargmin(rmsds)) if valid else -1
    passed = bool(np.isfinite(top_rmsd) and top_rmsd < config.REDOCK_RMSD_CUTOFF)

    print()
    C.check("Vina poz (mod) sayisi", len(scores))
    C.check("RDKit'e cevrilen / SDF'e yazilan poz",
            f"{len(valid)} / {n_written}", ok=len(valid) > 0)
    C.check("en iyi skorlu poz afinitesi (kcal/mol)", f"{scores[0]['affinity']:.2f}")
    C.check("RMSD (en iyi SKORLU poz vs kristal)", f"{top_rmsd:.3f} A", ok=passed)
    C.check("RMSD (tum pozlar arasinda en dusuk)",
            f"{best_rmsd:.3f} A (poz #{best_idx + 1})" if valid else "hesaplanamadi")
    print(f"\n    >>> PROTOKOL DOGRULAMA: RMSD = {top_rmsd:.3f} A  "
          f"(esik < {config.REDOCK_RMSD_CUTOFF} A)  ->  "
          f"{'GECTI (protokol gecerli)' if passed else 'GECMEDI (asagidaki notlara bak)'}")
    if not passed:
        print("        Oneriler: --redock-exhaustiveness 64, grid kutusunu kucult"
              " (config.BOX_BUFFER), reseptor protonasyonunu pdb2pqr ile tekrarla.")

    result = {
        "rmsd_top_pose": None if not np.isfinite(top_rmsd) else round(float(top_rmsd), 3),
        "rmsd_best_pose": None if not np.isfinite(best_rmsd) else round(float(best_rmsd), 3),
        "best_pose_index": best_idx + 1,
        "cutoff": config.REDOCK_RMSD_CUTOFF,
        "passed": passed,
        "n_vina_modes": len(scores),
        "n_poses_converted": len(valid),
        "all_rmsd": [None if not np.isfinite(r) else round(float(r), 3) for r in rmsds],
        "affinities": [s["affinity"] for s in scores],
        "exhaustiveness": exhaustiveness,
        "ligand_pdbqt_tool": tool,
        "seconds": round(float(redock_saniye), 1),
        "rmsd_method": "rdMolAlign.CalcRMS (simetri duzeltmeli, hizalamasiz), agir atom",
    }
    (config.RESULTS_DIR / "redock_validation.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8")
    return result


# ---------------------------------------------------------------------------
# 5. Aday docking
# ---------------------------------------------------------------------------
def safe_name(lig_id: str) -> str:
    """
    Dosya adı için güvenli ligand kimliği.

    DÜZELTME: eskiden yalnızca ilk 60 karakter alınıyordu; özel karakterleri
    farklı ama temizlenmiş hali aynı olan (ya da 60. karakterden sonra ayrışan)
    iki CMNPD kimliği AYNI dosya adına düşüyor ve biri diğerinin PDBQT'sini
    kullanıyordu. Artık sonuna kimliğin kısa SHA-1'i ekleniyor -> çakışma yok.

    Gerçek uygulama common.guvenli_ad()'a taşındı: AŞAMA 5 de (PLIP kompleks
    ve rapor klasörleri) aynı şemayı kullanmak zorunda, iki yerde ayrı ayrı
    yazılınca biri düzeltilip öteki unutulmuştu.
    """
    return C.guvenli_ad(lig_id)


def build_ligand_inputs(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """3B konformer + PDBQT üretimi (ETKDGv3 + MMFF94 -> Meeko/OpenBabel)."""
    from rdkit import Chem

    LIG_DIR.mkdir(parents=True, exist_ok=True)
    jobs: List[Dict[str, Any]] = []
    failed = 0
    n_cached = 0
    n_stale = 0
    try:
        from tqdm.auto import tqdm

        it = tqdm(df.itertuples(index=False), total=len(df),
                  desc="Ligand hazirligi", **C.tqdm_kwargs())
    except Exception:
        it = df.itertuples(index=False)
    for row in it:
        lig_id = str(getattr(row, "ligand_id"))
        smi = getattr(row, "smiles")
        safe = safe_name(lig_id)
        pdbqt = LIG_DIR / f"{safe}.pdbqt"
        stamp = LIG_DIR / f"{safe}.smi"      # onbellegin hangi SMILES'e ait oldugu
        # DÜZELTME: eskiden önbellek yalnızca "dosya var ve boş değil" diye
        # kontrol ediliyordu; girdi dosyası değişip kimlikler yeniden
        # kullanıldığında ÖNCEKİ çalıştırmanın molekülü dock ediliyordu.
        if pdbqt.exists() and pdbqt.stat().st_size > 0:
            cached_smi = stamp.read_text(encoding="utf-8").strip() if stamp.exists() else None
            if cached_smi == str(smi):
                n_cached += 1
                jobs.append({"ligand_id": lig_id, "safe": safe, "smiles": smi,
                             "pdbqt": pdbqt, "tool": "onbellek"})
                continue
            n_stale += 1                     # SMILES uyusmuyor -> yeniden uret
        mol, energy = C.embed_molecule(smi)
        if mol is None:
            print(f"    [atlandi] 3B konformer uretilemedi: {lig_id}")
            failed += 1
            continue
        try:
            path, tool = C.mol_to_pdbqt(mol, pdbqt, name=safe)
        except Exception as exc:  # noqa: BLE001
            print(f"    [atlandi] PDBQT uretilemedi ({lig_id}): {exc}")
            failed += 1
            continue
        sdf = LIG_DIR / f"{safe}_3d.sdf"
        w = Chem.SDWriter(str(sdf))
        mol.SetProp("_Name", safe)
        mol.SetProp("ligand_id", lig_id)
        if energy is not None:
            mol.SetProp("mmff_energy", f"{energy:.3f}")
        w.write(mol)
        w.close()
        stamp.write_text(str(smi), encoding="utf-8")
        jobs.append({"ligand_id": lig_id, "safe": safe, "smiles": smi,
                     "pdbqt": path, "tool": tool})
    C.check("PDBQT hazir ligand", len(jobs), ok=len(jobs) > 0)
    C.check("onbellekten kullanilan ligand", n_cached)
    C.check("onbellegi gecersiz olup yeniden uretilen", n_stale)
    C.check("ligand hazirliginda basarisiz", failed)
    if not jobs:
        raise RuntimeError(
            "Hicbir ligand icin PDBQT uretilemedi. obabel/meeko kurulumunu ve "
            "girdi SMILES'lerini kontrol et (python src/00_setup.py).")
    return jobs


DOCK_COLUMNS = ["ligand_id", "smiles", "vina_affinity", "vina_affinity_worst",
                "n_modes", "pose_pdbqt", "status", "error", "seconds", "cached"]


def pose_stamp(box: Dict[str, float], exhaustiveness: int, smiles: str) -> str:
    """
    Kaydedilmiş bir pozun hangi koşuya ait olduğunu belirten parmak izi.

    Poz önbelleği ancak ligand, kutu ve arama ayarları AYNIYSA geçerlidir;
    aksi halde eski bir koşunun pozu yeni ayarların sonucu sanılır. Vina
    tohumu sabit (config.VINA_SEED) olduğu için aynı girdi aynı pozu verir,
    dolayısıyla önbellekten okumak tekrarlanabilirliği bozmaz.
    """
    anahtar = json.dumps(
        {"box": {k: round(float(v), 3) for k, v in sorted(box.items())},
         "exhaustiveness": int(exhaustiveness),
         "num_modes": int(config.VINA_NUM_MODES),
         "seed": int(config.VINA_SEED),
         "smiles": str(smiles)},
        sort_keys=True)
    return hashlib.sha1(anahtar.encode("utf-8")).hexdigest()


def dock_all(jobs: List[Dict[str, Any]], box: Dict[str, float], exhaustiveness: int,
             n_jobs: int, timeout_s: Optional[int] = None) -> pd.DataFrame:
    """
    Adayları paralel dock eder.

    DÜZELTME (KRİTİK — Colab koşusu AŞAMA 4'te takılmış göründü):
      1) ONBELLEK/DEVAM: tamamlanmış pozlar yeniden dock EDİLMEZ. Eskiden
         `poses/<ligand>_out.pdbqt` kontrol edilmiyordu; Colab oturumu düşünce
         (12 saat sınırı, sekme kapanması, Ctrl+C) saatlerce iş çöpe gidiyordu.
         Artık aynı komut kaldığı yerden devam ediyor.
      2) SERT ZAMAN AŞIMI: ligand başına config.VINA_TIMEOUT_S. Aşan ligand
         öldürülüp ATLANIR, kimliği basılır ve özete yazılır. Eski 7200 s'lik
         sınırla tek ligand iki işçiden birini 2 saat tutabiliyordu.
      3) GERÇEK İLERLEME: her ligand bittiğinde tek satır (süre + ortalama +
         kalan süre tahmini) basılır. Eskiden `len(jobs)//20` yüzünden 7
         ligandda bir satır vardı; 2 vCPU'lu Colab'da bu ~10 dakika sessizlik
         demekti ve donma gibi görünüyordu. Ayrıca sessizlik uzarsa hangi
         ligandın ne kadardır sürdüğünü söyleyen bir nabız satırı basılır.
    """
    POSE_DIR.mkdir(parents=True, exist_ok=True)
    sinir = int(timeout_s if timeout_s is not None else config.VINA_TIMEOUT_S)
    rows: List[Dict[str, Any]] = []

    kilit = threading.Lock()
    calisan: Dict[str, float] = {}      # suren ligandlar -> baslangic zamani
    sureler: List[float] = []           # gercekten dock edilenlerin sureleri
    tamamlanan = [0]
    son_cikti = [time.time()]
    bitti = threading.Event()

    def bos(job: Dict[str, Any], **ek: Any) -> Dict[str, Any]:
        satir = {"ligand_id": job["ligand_id"], "smiles": job["smiles"],
                 "vina_affinity": np.nan, "vina_affinity_worst": np.nan,
                 "n_modes": 0, "pose_pdbqt": "", "status": "hata",
                 "error": "", "seconds": 0.0, "cached": False}
        satir.update(ek)
        return satir

    def work(job: Dict[str, Any]) -> Dict[str, Any]:
        with kilit:
            calisan[job["ligand_id"]] = time.time()
        out = POSE_DIR / f"{job['safe']}_out.pdbqt"
        damga_yolu = POSE_DIR / f"{job['safe']}_out.stamp"
        damga = pose_stamp(box, exhaustiveness, job["smiles"])
        t0 = time.time()

        # --- 1) onbellek: ayni ayarlarla zaten dock edilmis mi? -------------
        if out.exists() and out.stat().st_size > 0 and damga_yolu.exists():
            try:
                eski = damga_yolu.read_text(encoding="utf-8").strip()
            except Exception:  # noqa: BLE001
                eski = ""
            if eski == damga:
                try:
                    scores = C.parse_vina_scores(out)
                except Exception:  # noqa: BLE001
                    scores = []
                if scores:
                    return bos(job, vina_affinity=scores[0]["affinity"],
                               vina_affinity_worst=scores[-1]["affinity"],
                               n_modes=len(scores), pose_pdbqt=str(out),
                               status="ok", cached=True)

        # --- 2) gercek docking ---------------------------------------------
        try:
            scores = run_vina(job["pdbqt"], out, box,
                              exhaustiveness=exhaustiveness, timeout=sinir)
            damga_yolu.write_text(damga, encoding="utf-8")
            return bos(job, vina_affinity=scores[0]["affinity"],
                       vina_affinity_worst=scores[-1]["affinity"],
                       n_modes=len(scores), pose_pdbqt=str(out),
                       status="ok", seconds=round(time.time() - t0, 1))
        except subprocess.TimeoutExpired:
            # Yarim kalan cikti dosyasi bir sonraki kosuda "tamamlanmis poz"
            # sanilmasin: damga YAZILMAZ, dosya da silinir.
            for p in (out, out.with_suffix(".log")):
                try:
                    p.unlink(missing_ok=True)
                except Exception:  # noqa: BLE001
                    pass
            return bos(job, status="zaman_asimi",
                       error=f"vina {sinir} s icinde bitmedi, ligand atlandi",
                       seconds=round(time.time() - t0, 1))
        except Exception as exc:  # noqa: BLE001
            return bos(job, status="hata", error=f"{type(exc).__name__}: {exc}",
                       seconds=round(time.time() - t0, 1))

    def nabiz() -> None:
        """Uzun sessizliklerde hangi ligandin ne kadardir surdugunu bildirir."""
        # DÜZELTME (testte yakalandı): yoklama aralığı sabit 15 s'ydi, bu yüzden
        # eşik ne olursa olsun ilk denetim 15 saniyeden önce yapılmıyordu.
        # Aralık artık eşiğin çeyreği (en az 2, en çok 15 s).
        aralik = max(2.0, min(15.0, float(config.VINA_HEARTBEAT_S) / 4.0))
        while not bitti.wait(aralik):
            if time.time() - son_cikti[0] < config.VINA_HEARTBEAT_S:
                continue
            with kilit:
                suren = sorted(((time.time() - t, k) for k, t in calisan.items()),
                               reverse=True)
                n = tamamlanan[0]
            if not suren:
                continue
            ozet = ", ".join(f"{k[:24]} {s:.0f} s" for s, k in suren[:3])
            print(f"    ... {n}/{len(jobs)} bitti, {len(suren)} ligand SURUYOR "
                  f"({ozet}); sinir {sinir} s/ligand", flush=True)
            son_cikti[0] = time.time()

    # KISMI SONUC (A38 madde 12-b). Pozlar zaten ligand ligand diske
    # yaziliyordu, ama TABLO yalnizca asamanin sonunda olusuyordu: oturum
    # son ligandda kapandiginda kullanicinin elinde hicbir tablo kalmiyordu.
    # Artik her birkac ligandta bir "su ana kadarki sonuclar" CSV'si
    # yaziliyor; indirilebilir ve atomik yazildigi icin yarim kalmaz.
    kismi_yol = config.RESULTS_DIR / "docking_results_kismi.csv"
    kismi_her = max(1, int(config.KISMI_YAZ_HER))

    def kismi_dok() -> None:
        try:
            config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
            KK.kismi_yaz(list(rows), kismi_yol, DOCK_COLUMNS)
        except OSError as exc:  # noqa: BLE001
            # Kismi yazma BIR KOLAYLIK: tutmazsa asama durmaz, ama sessiz de
            # kalmaz (kullanici indirme dugmesinde bos tablo gormesin).
            print(f"    [uyari] kismi sonuc yazilamadi: {exc}")

    print(f"    ligand basina sinir: {sinir} s (asan ligand atlanir ve listelenir)")
    print(f"    tamamlanan pozlar {POSE_DIR.name}/ icinde onbelleklenir; "
          f"kesilen kosu ayni komutla kaldigi yerden devam eder")
    print(f"    her {kismi_her} ligandta bir ara tablo yazilir: "
          f"{kismi_yol.name} (is yarim kalsa da indirilebilir)")
    nabiz_ipligi = threading.Thread(target=nabiz, daemon=True)
    nabiz_ipligi.start()
    try:
        with ThreadPoolExecutor(max_workers=n_jobs) as pool:
            futures = {pool.submit(work, j): j for j in jobs}
            for fut in as_completed(futures):
                satir = fut.result()
                rows.append(satir)
                with kilit:
                    calisan.pop(satir["ligand_id"], None)
                    tamamlanan[0] += 1
                    n = tamamlanan[0]
                    if satir["seconds"] and not satir["cached"]:
                        sureler.append(float(satir["seconds"]))
                    ort = (sum(sureler) / len(sureler)) if sureler else 0.0
                if satir["cached"]:
                    durum = "onbellek"
                elif satir["status"] == "ok":
                    durum = f"{satir['vina_affinity']:.2f} kcal/mol"
                else:
                    durum = satir["status"].upper()
                kuyruk = ""
                if ort > 0:
                    kalan = (len(jobs) - n) * ort / max(1, n_jobs)
                    kuyruk = f"   ort {ort:.0f} s, kalan ~{kalan / 60:.0f} dk"
                print(f"    [{n:>4}/{len(jobs)}] {str(satir['ligand_id'])[:26]:<26} "
                      f"{durum:<15} {satir['seconds']:>6.0f} s{kuyruk}", flush=True)
                son_cikti[0] = time.time()
                if n % kismi_her == 0:
                    kismi_dok()
    finally:
        bitti.set()
        # Asama durdurulsa ya da hata verse bile elimizdeki satirlar yazilir:
        # kapanmaya dayanikliligin butun amaci bu.
        kismi_dok()
        # BU MAKINEDE OLCULEN HIZ (A40/5, A38/11). Ekrandaki "bu is ~X dk
        # surer" yazisi bugune kadar BASKA bir makinede olculmus bir
        # sabitten geliyordu. Artik her kosu kendi hizini yaziyor ve bir
        # sonraki tahmin bu makinenin gercek sayisindan uretiliyor.
        # Onbellekten gelen ligandlar `sureler` listesine girmiyor, yani
        # olcum gercekten kosanlarin suresi.
        if sureler:
            HK.yaz("vina",
                   saniye=sum(sureler) / len(sureler), adet=len(sureler),
                   n_is=n_jobs, exhaustiveness=exhaustiveness)
    # DÜZELTME: jobs bos oldugunda pd.DataFrame([]) KOLONSUZ geliyor ve
    # res["status"] KeyError atiyordu. Kolonlar artik her zaman var.
    return pd.DataFrame(rows, columns=DOCK_COLUMNS) if not rows \
        else pd.DataFrame(rows).reindex(columns=DOCK_COLUMNS)


def docking_cost_report(jobs: List[Dict[str, Any]], exhaustiveness: int,
                        n_jobs: int, redock: Dict[str, Any],
                        redock_exh: Optional[int]) -> Dict[str, Any]:
    """
    Docking BAŞLAMADAN ÖNCE beklenen maliyeti bildirir.

    Neden gerekli: Colab'da 2 vCPU ile 143 ligandı exhaustiveness 16 ile dock
    etmek saatler sürer. Kullanıcı bunu saatler sonra değil en baştan bilmeli,
    yoksa normal çalışan bir koşu "donmuş" görünür. Tahminin dayanağı
    REDOCKING'de ölçülen gerçek Vina süresidir (uydurma bir sabit değil);
    yine de tek ölçümden ekstrapolasyon olduğu için KABA'dır — gerçek tahmin
    ilk ligandlar bittikten sonra her satırda basılan koşan ortalamadır.
    """
    from rdkit import Chem
    from rdkit.Chem import Descriptors

    rotb: List[int] = []
    yavas: List[Any] = []
    for job in jobs:
        mol = Chem.MolFromSmiles(str(job["smiles"]))
        if mol is None:
            continue
        r = int(Descriptors.NumRotatableBonds(mol))
        rotb.append(r)
        if r > config.ROTB_SLOW_WARN:
            yavas.append((job["ligand_id"], r))
    bilgi: Dict[str, Any] = {"n_ligand": len(jobs), "exhaustiveness": exhaustiveness,
                             "n_jobs": n_jobs, "rotb_median": None,
                             "n_slow": len(yavas), "slow_ids": [i for i, _ in yavas[:20]],
                             "estimate_minutes": None}
    if rotb:
        med = float(np.median(rotb))
        bilgi["rotb_median"] = med
        C.check("donebilen bag (medyan / en yuksek)", f"{med:.0f} / {max(rotb)}")
    if yavas:
        C.check(f"donebilen bagi >{config.ROTB_SLOW_WARN} olan ligand",
                f"{len(yavas)} (yavas; Vina poz dogrulugu da duser)", ok=None)
        print("        " + ", ".join(f"{i}({r})" for i, r in yavas[:8])
              + (" ..." if len(yavas) > 8 else ""))

    olculen = redock.get("seconds")
    if olculen and redock_exh:
        # Vina'nin suresi exhaustiveness ile dogru orantili (exhaustiveness =
        # bagimsiz Monte Carlo kosusu sayisi), tek cekirdekte paralellesmez.
        lig_basi = float(olculen) * (float(exhaustiveness) / float(redock_exh))
        toplam = len(jobs) * lig_basi / max(1, n_jobs)
        bilgi["estimate_minutes"] = round(toplam / 60, 1)
        C.check("kaba sure tahmini",
                f"~{toplam / 60:.0f} dk ({lig_basi:.0f} s/ligand x {len(jobs)} "
                f"/ {n_jobs} is)", ok=None)
        print("        (dayanak: redocking'de olculen gercek Vina suresi, "
              "exhaustiveness ile oranlandi. Kristal ligandtan daha esnek "
              "ligandlar daha uzun surer -> bu bir ALT sinir sayilmali.)")
        if toplam > 3 * 3600:
            C.warn("tahmin 3 saatten uzun; Colab oturumu bitebilir. Secenekler: "
                   "--exhaustiveness 8 (yarisi), --limit N (daha az aday). "
                   "Kesilirse ayni komut kaldigi yerden devam eder.")
    return bilgi


def export_best_poses(res: pd.DataFrame, out_sdf: Path) -> Dict[str, Any]:
    """
    Her ligandın EN İYİ SKORLU pozunu (Vina MODEL 1) SDF'e yazar.

    DÜZELTME (kritik): eskiden `mols[0]` alınıyordu ama pdbqt_to_rdkit
    çevrilemeyen pozları listeden düşürüyordu; MODEL 1 çevrilemediğinde
    `mols[0]` aslında MODEL 2 oluyor ve 1. pozun afinitesiyle etiketlenerek
    "en iyi poz" diye kaydediliyordu. Aşama 5 ve 6 bu yanlış eşleşme üzerine
    kuruluydu. Artık yalnızca MODEL 1 çevrilir (max_poses=1) ve çevrilemezse
    ligand atlanıp sayılır — sessiz kayma yok.

    A81 (26 Aralık 2026): yazılan her poz, girdideki stereoyu koruyup
    korumadığı bakımından DENETLENİR ve sonucu hem SDF'in kendi alanlarına
    hem de dönen sözlüğe yazılır. Denetim pozu ELEMEZ; değişmişse işaretler
    ve konsola uyarı basar, çünkü böyle bir pozun sıralamaya sessizce
    girmesi kural 7'ye aykırı olurdu.
    """
    from rdkit import Chem

    writer = Chem.SDWriter(str(out_sdf))
    n, n_fail = 0, 0
    stereo: Dict[str, Tuple[str, str]] = {}
    for row in res.itertuples(index=False):
        if row.status != "ok" or not row.pose_pdbqt:
            continue
        poses = C.pdbqt_to_rdkit(Path(row.pose_pdbqt), template_smiles=row.smiles,
                                 max_poses=1)
        mol = poses[0] if poses else None
        if mol is None:
            C.warn(f"{row.ligand_id}: en iyi poz (MODEL 1) RDKit'e cevrilemedi, atlandi")
            n_fail += 1
            continue
        mol = C.sanitize_for_write(mol)
        if mol is None:
            n_fail += 1
            continue
        # A81: denetim YAZILAN molekulun kendisi uzerinde yapilir.
        st_durum, st_not = C.poz_stereo_denetimi(mol, row.smiles)
        stereo[str(row.ligand_id)] = (st_durum, st_not)
        if st_durum == "degisti":
            C.warn(f"{row.ligand_id}: POZUN STEREOSU GIRDIDEN FARKLI "
                   f"({st_not}). Poz atilmadi, ISARETLENDI: "
                   "docking_results.csv -> poz_stereo.")
        mol.SetProp("_Name", str(row.ligand_id))
        mol.SetProp("ligand_id", str(row.ligand_id))
        mol.SetProp("smiles", str(row.smiles))
        mol.SetProp("vina_affinity", f"{row.vina_affinity:.3f}")
        mol.SetProp("pose_index", "1")
        mol.SetProp("poz_stereo", st_durum)
        mol.SetProp("poz_stereo_not", st_not)
        writer.write(mol)
        n += 1
    writer.close()
    return {"written": n, "failed": n_fail, "stereo": stereo}


def plot_affinities(res: pd.DataFrame) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ok = res[res["status"] == "ok"]
    if ok.empty:
        return
    ctrl = ok[ok["ligand_id"] == config.kontrol_adi()]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(ok["vina_affinity"], bins=30, color="#1f4e79")
    if not ctrl.empty:
        ax.axvline(float(ctrl["vina_affinity"].iloc[0]), color="crimson", ls="--",
                   label=f"{config.kontrol_adi()} = "
                         f"{float(ctrl['vina_affinity'].iloc[0]):.2f}")
        ax.legend()
    ax.set_xlabel("AutoDock Vina bağlanma afinitesi (kcal/mol)")
    ax.set_ylabel("bileşik sayısı")
    ax.set_title(f"Aday bileşiklerin {config.HEDEF.ad} ({config.PDB_ID}) "
                 "docking skorları")
    fig.tight_layout()
    C.save_fig(fig, "04_vina_affinity.png")


# ---------------------------------------------------------------------------
def _redockingi_onbellekten_al(kunye) -> Optional[Dict[str, Any]]:
    """Önbellekteki redocking sonucunu KULLANILABİLİRSE döndür, yoksa None.

    Tek koşul ve ölçülebilir: önbellek girdisinin künyesine yazılmış
    receptor.pdbqt özeti, BU KOŞUDA üretilen receptor.pdbqt'nin özetiyle
    birebir aynı olmalı. Hazırlık araçları (meeko/OpenBabel/reduce)
    sürüm değiştirmişse ya da PDB farklı gelmişse özet tutmaz ve
    redocking yeniden yapılır: doğrulama başka bir yapıya ait olamaz.
    """
    if not kunye:
        return None
    beklenen = str((kunye.get("notlar") or {}).get("receptor_pdbqt_ozeti", ""))
    yol = config.RESULTS_DIR / "redock_validation.json"
    if not beklenen or not yol.is_file():
        return None
    simdiki = OB._dosya_ozeti(config.DOCKING_DIR / "receptor.pdbqt")
    if not simdiki or simdiki != beklenen:
        C.warn("onbellekteki redocking BU kosuda uretilen reseptore ait "
               "degil (PDBQT ozeti tutmuyor); redocking yeniden yapiliyor")
        return None
    try:
        redock = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if redock.get("passed") is not True:
        return None
    C.check("ONBELLEK yapi",
            f"redocking ATLANDI — ayni reseptorle olculmus dogrulama "
            f"kullanildi (RMSD {redock.get('rmsd_top_pose')} A)")
    return redock


def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 4: hedef hazirligi + redocking + docking")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--exhaustiveness", type=int, default=config.VINA_EXHAUSTIVENESS)
    ap.add_argument("--redock-exhaustiveness", type=int,
                    default=config.REDOCK_EXHAUSTIVENESS)
    ap.add_argument("--n-jobs", type=int, default=0, help="0 = cpu sayisi")
    ap.add_argument("--vina-timeout", type=int, default=0,
                    help="ligand basina sert sinir (s); 0 = config.VINA_TIMEOUT_S")
    ap.add_argument("--redock-only", action="store_true",
                    help="sadece protokol dogrulamasini kos, aday docking'i yapma")
    ap.add_argument("--skip-redock", action="store_true")
    ap.add_argument("--continue-on-redock-fail", action="store_true",
                    help="RMSD >= 2 A olsa bile docking'e devam et")
    ap.add_argument("--force-download", action="store_true")
    ap.add_argument("--limit", type=int, default=None, help="aday sayisini sinirla")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    # Modül düzeyindeki alt klasörler config import anında hesaplandı;
    # --hedef dizinleri değiştirdiği için yeniden bağlanmaları gerekiyor
    # (yoksa pozlar yanlış hedefin klasörüne yazılır ve önbellek karışır).
    global LIG_DIR, POSE_DIR, REDOCK_DIR
    LIG_DIR = config.DOCKING_DIR / "ligands"
    POSE_DIR = config.DOCKING_DIR / "poses"
    REDOCK_DIR = config.DOCKING_DIR / "redock"
    config.ensure_dirs()
    C.set_seeds()
    C.get_logger(STAGE)
    C.banner("ASAMA 4 | PROTEIN HAZIRLIGI, REDOCKING DOGRULAMASI, DOCKING")
    print(f"  Hedef : {C.hedef_satiri()}")

    exh = config.SMOKE["exhaustiveness"] if args.smoke else args.exhaustiveness
    redock_exh = config.SMOKE["exhaustiveness"] if args.smoke else args.redock_exhaustiveness
    n_jobs = args.n_jobs or max(1, (os.cpu_count() or 2))
    vina_sinir = args.vina_timeout or int(
        config.SMOKE["vina_timeout_s"] if args.smoke else config.VINA_TIMEOUT_S)
    C.check("AutoDock Vina", vina_version())
    C.check("exhaustiveness (aday / redock)", f"{exh} / {redock_exh}")
    C.check("paralel is sayisi", n_jobs)
    C.check("ligand basina sinir (s)", vina_sinir)

    # PAYLASILAN ONBELLEK. PDB indirme, temizleme, kutu ve hazirlanmis
    # reseptor yalnizca HEDEFE bagli; kullanicinin ligandlariyla ilgisi yok.
    ob_ek = {"redock_exh": int(redock_exh)}
    ob_kunye = None
    if not args.force_download:
        ob_kunye = OB.getir_bildir("yapi", ek=ob_ek)

    C.step(f"1) Reseptor hazirligi ({config.PDB_ID}) ve grid kutusu")
    rec = prepare_receptor(force=args.force_download)
    box = rec["box"]
    lig_resname = rec["ligand_resname"]

    C.step(f"2) Ko-kristal ligand ({lig_resname}) yapisi")
    crystal = crystal_ligand_mol(Path(rec["ligand_pdb"]), lig_resname)

    redock: Dict[str, Any] = {"skipped": True}
    if not args.skip_redock:
        C.step(f"3) PROTOKOL DOGRULAMA — {lig_resname} redocking (RMSD < 2.0 A)")
        # REDOCKING ONBELLEKTEN ANCAK DOGRULANIRSA ALINIR. Guven degil
        # OLCUM: redocking sonucu BELLI bir receptor.pdbqt'ye aittir.
        # Hazirlik adimlari bu kosuda yeniden kostu (saniyeler surer ve
        # arac surumleri degismis olabilir), bu yuzden su anda uretilen
        # PDBQT'nin ozeti, onbellekteki girdinin kaydettigi ozetle BIREBIR
        # ayni degilse sonuc KULLANILMAZ ve redocking yeniden yapilir.
        redock = _redockingi_onbellekten_al(ob_kunye) or {}
        if not redock:
            redock = redock_validation(crystal, box, redock_exh)
        if not redock["passed"] and not args.continue_on_redock_fail:
            # anahtar adi 06_consensus_ranking.py'nin okudugu adla ayni olmali
            C.write_summary(STAGE, {"receptor": rec, "grid_box": box,
                                    "redock_validation": redock,
                                    "docking": "yapilmadi (redocking gecmedi)"})
            raise SystemExit(
                "\nRedocking dogrulamasi gecmedi (RMSD >= 2.0 A). Docking durduruldu.\n"
                "Yine de devam etmek icin: python src/04_docking.py --continue-on-redock-fail"
            )
    else:
        print("    (redocking atlandi — protokol dogrulanmamis sayilir)")
        # DÜZELTME: dosya hic yazilmadigi icin not defteri hucresi (0.17)
        # FileNotFoundError veriyordu. Artik atlandigini belirten bir JSON yazilir.
        redock = {"skipped": True, "passed": None, "rmsd_top_pose": None,
                  "rmsd_best_pose": None, "best_pose_index": 0,
                  "cutoff": config.REDOCK_RMSD_CUTOFF, "all_rmsd": [],
                  "affinities": [], "exhaustiveness": None,
                  "rmsd_method": "--skip-redock verildi, protokol dogrulanmadi"}
        (config.RESULTS_DIR / "redock_validation.json").write_text(
            json.dumps(redock, indent=2), encoding="utf-8")

    # PAYLASIMA YAZ: hazirlanmis yapi + (varsa) dogrulanmis redocking.
    # Gecmeyen bir redocking yayinlanmaz -- baska alanlar onu "dogrulanmis
    # protokol" sanmasin.
    if ob_kunye is None and not args.smoke and redock.get("passed") is True:
        OB.yayinla_bildir("yapi", ek=ob_ek, notlar={
            "receptor_pdbqt_ozeti": OB._dosya_ozeti(
                config.DOCKING_DIR / "receptor.pdbqt"),
            "redock_rmsd": redock.get("rmsd_top_pose"),
            "ligand": lig_resname})

    if args.redock_only:
        C.write_summary(STAGE, {"receptor": rec, "grid_box": box,
                                "redock_validation": redock,
                                "docking": "yapilmadi (--redock-only)"})
        C.banner("PROTOKOL DOGRULAMASI BITTI (--redock-only)")
        return

    C.step("4) Aday ligandlarin hazirligi")
    sel_path = config.INTERIM_DIR / "dl_selected_candidates.csv"
    if not sel_path.exists():
        raise FileNotFoundError(f"{sel_path} yok. Once 'python src/03_dl_screening.py' calistir.")
    sel = C.eski_sutun_adlarini_cevir(pd.read_csv(sel_path))
    if args.smoke:
        sel = sel.head(config.SMOKE["top_n"])
    if args.limit:
        sel = sel.head(args.limit)
    sel = sel[sel["smiles"].notna()].copy()
    sel["ligand_id"] = sel["cmnpd_id"].astype(str)
    # DÜZELTME: tekrarlayan ligand_id, asagidaki merge'de satir cogaltiyordu
    n_dup = int(sel["ligand_id"].duplicated().sum())
    if n_dup:
        C.warn(f"{n_dup} tekrarlayan ligand_id atildi (merge satir cogaltmasini onlemek icin)")
        sel = sel.drop_duplicates("ligand_id", keep="first")
    C.check("AŞAMA 3'ten gelen aday", len(sel))
    if sel.empty:
        raise RuntimeError(f"{sel_path} icinde dock edilecek aday yok.")

    # Pozitif kontrol: chemprop tahmini Asama 3'te hesaplanip kaydedildi.
    # DÜZELTME: eskiden burada NaN yaziliyordu, bu yuzden Asama 6'da kontrol
    # adaylardan daha az bilesenle skorlanıyordu (kiyaslanamaz siralama).
    ctrl_pred = np.nan
    ctrl_score_path = config.INTERIM_DIR / "control_dl_score.csv"
    if ctrl_score_path.exists():
        try:
            ctrl_pred = float(C.eski_sutun_adlarini_cevir(
                pd.read_csv(ctrl_score_path))["aktivite_tahmini"].iloc[0])
            C.check("kontrol chemprop tahmini (Asama 3'ten)", f"{ctrl_pred:.3f}")
        except Exception as exc:  # noqa: BLE001
            C.warn(f"{ctrl_score_path.name} okunamadi: {exc}")
    else:
        C.warn(f"{ctrl_score_path.name} yok -> kontrolun aktivite_tahmini'i NaN kalacak "
               "ve Asama 6'da siralamasi kiyaslanamaz olarak isaretlenecek")
    kontrol_ham = config.kontrol_smiles()
    kontrol_ad = config.kontrol_adi()
    if kontrol_ham:
        ctrl = pd.DataFrame([{
            "ligand_id": kontrol_ad,
            "cmnpd_id": kontrol_ad,
            "smiles": C.standardize_smiles(kontrol_ham) or kontrol_ham,
            "aktivite_tahmini": ctrl_pred}])
        lig_df = pd.concat([sel, ctrl], ignore_index=True)
        C.check("pozitif kontrol", kontrol_ad)
    else:
        lig_df = sel.copy()
        C.warn("pozitif kontrol YOK: docking skorlari mutlak olarak "
               "yorumlanamaz (kiyas noktasi olmayacak)")
    C.check("kontrol dahil toplam ligand", len(lig_df))
    jobs = build_ligand_inputs(lig_df[["ligand_id", "smiles"]])

    C.step("5) AutoDock Vina docking (ayni grid kutusu)")
    maliyet = docking_cost_report(jobs, exh, n_jobs, redock,
                                  None if redock.get("skipped") else redock_exh)
    t_dock = time.time()
    res = dock_all(jobs, box, exh, n_jobs, timeout_s=vina_sinir)
    dock_dk = (time.time() - t_dock) / 60
    print(f"\n    docking suresi: {dock_dk:.1f} dakika")
    n_onbellek = int(res["cached"].fillna(False).astype(bool).sum())
    zaman_asimi = res[res["status"] == "zaman_asimi"]
    C.check("onbellekten alinan poz (yeniden dock edilmedi)", n_onbellek)
    C.check("zaman asimindan atlanan ligand", len(zaman_asimi),
            ok=len(zaman_asimi) == 0)
    if not zaman_asimi.empty:
        print("        atlananlar: "
              + ", ".join(str(i) for i in zaman_asimi["ligand_id"].head(20)))
        print(f"        (sinir {vina_sinir} s. Daha fazla sure vermek icin: "
              f"--vina-timeout {vina_sinir * 2}. Bu ligandlar AŞAMA 5 ve 6'ya "
              "girmez.)")
    # A7 (25 Aralik 2026): KULLANILAN sinir kayda geciyor. Eskiden yalnizca
    # kac ligandin astigi yaziliyordu; sinirin kendisi yalnizca config'te
    # duruyordu ve yayin makinesinin config'i kosumunkinden farkli
    # olabilir (A63'te ayni tuzaga dusulmustu).
    maliyet["vina_timeout_s"] = int(vina_sinir)
    maliyet["actual_minutes"] = round(dock_dk, 1)
    maliyet["n_cached"] = n_onbellek
    maliyet["n_timeout"] = len(zaman_asimi)
    maliyet["timeout_ids"] = [str(i) for i in zaman_asimi["ligand_id"].head(50)]
    pred_map = lig_df[["ligand_id", "aktivite_tahmini"]].drop_duplicates("ligand_id")
    res = res.merge(pred_map, on="ligand_id", how="left")
    res = res.sort_values("vina_affinity", na_position="last").reset_index(drop=True)
    res["vina_rank"] = np.arange(1, len(res) + 1)
    out_csv = config.RESULTS_DIR / "docking_results.csv"
    res.to_csv(out_csv, index=False)

    ok = res[res["status"] == "ok"]
    C.check("docking tamamlanan ligand", len(ok), ok=len(ok) > 0)
    C.check("docking hatasi", int((res["status"] != "ok").sum()))
    if not ok.empty:
        C.check("en iyi afinite (kcal/mol)", f"{ok['vina_affinity'].min():.2f}")
        C.check("medyan afinite", f"{ok['vina_affinity'].median():.2f}")
        ctrl_row = ok[ok["ligand_id"] == kontrol_ad]
        if not ctrl_row.empty:
            ctrl_aff = float(ctrl_row["vina_affinity"].iloc[0])
            n_better = int((ok["vina_affinity"] < ctrl_aff).sum())
            C.check(f"{kontrol_ad} afinitesi", f"{ctrl_aff:.2f}")
            C.check("kontrolden daha iyi skorlayan bilesik",
                    f"{n_better} / {len(ok) - 1}")

    if ok.empty:
        raise RuntimeError(
            "Hicbir ligand dock edilemedi. docking_results.csv'deki 'error' "
            "kolonuna ve docking/poses/*.log dosyalarina bak.")

    C.step("6) En iyi pozlarin SDF cikisi")
    best_sdf = config.DOCKING_DIR / "docking_poses_best.sdf"
    pose_info = export_best_poses(res, best_sdf)
    C.check("SDF'e yazilan en iyi poz", pose_info["written"],
            ok=pose_info["written"] > 0)
    C.check("poz cevrilemedigi icin atlanan ligand", pose_info["failed"],
            ok=pose_info["failed"] == 0)
    C.check("poz dosyasi", best_sdf.name)
    if pose_info["written"] == 0:
        raise RuntimeError("docking_poses_best.sdf bos — Asama 5 calistirilamaz. "
                           "obabel/meeko kurulumunu kontrol et.")

    # --- A81 (26 Aralik 2026): poz stereosu molekul BASINA tabloya ---------
    # docking_results.csv yukarida BIR KEZ yazildi, cunku "hic ligand dock
    # edilemedi" hatasi kullaniciyi o dosyaya yonlendiriyor; dosya o hatadan
    # ONCE diskte olmali. Pozlar ancak o kontrolden sonra uretildigi icin
    # stereo sutunlari burada ekleniyor ve dosya ayni adla YENIDEN yaziliyor.
    _st: Dict[str, Tuple[str, str]] = pose_info.get("stereo", {})
    _yok = ("bakilmadi", "en iyi poz yazilmadi (yerlestirilmedi ya da "
            "poz RDKit'e cevrilemedi)")
    _anahtar = res["ligand_id"].astype(str)
    res["poz_stereo"] = [_st.get(k, _yok)[0] for k in _anahtar]
    res["poz_stereo_not"] = [_st.get(k, _yok)[1] for k in _anahtar]
    res.to_csv(out_csv, index=False)
    _dagilim: Dict[str, int] = {}
    for _d, _ in _st.values():
        _dagilim[_d] = _dagilim.get(_d, 0) + 1
    C.check("pozun stereosu girdideki gibi", _dagilim.get("korundu", 0))
    C.check("girdide belirtilmis stereo yoktu",
            _dagilim.get("girdide_belirtilmemis", 0))
    C.check("POZUN STEREOSU DEGISTI", _dagilim.get("degisti", 0),
            ok=_dagilim.get("degisti", 0) == 0)
    if _dagilim.get("bakilamadi", 0):
        C.check("stereo denetimi yapilamadi", _dagilim["bakilamadi"], ok=None)

    # A61/3a: sitedeki 3B goruntuleyici icin ligand basina birkac poz.
    # En iyi poz zaten yukaridaki dosyada; bu dosya "baska nereye
    # oturabilirdi" sorusunu da gosteriyor ve en iyisini ISARETLIYOR.
    # Mantik `src/poz_ciktilari.py`'de: bitmis bir kosum icin de yeniden
    # uretilebilsin diye (yoksa ornek kosum icin saatlerce yerlestirme
    # yeniden kosturulurdu).
    import poz_ciktilari as PC  # noqa: PLC0415
    top_sdf = config.DOCKING_DIR / PC.TOP_POZ_ADI
    top_bilgi = PC.top_pozlari_yaz(res.to_dict("records"), top_sdf,
                                   config.SITE_POZ_SAYISI)
    C.check(f"site icin poz (ligand basina {config.SITE_POZ_SAYISI})",
            f"{top_bilgi['yazilan']} poz yazildi, {top_bilgi['atlanan']} atlandi",
            ok=top_bilgi["yazilan"] > 0)
    plot_affinities(res)

    C.write_summary(STAGE, {
        "vina_version": vina_version(),
        "hedef": config.HEDEF.to_dict(),
        "receptor": {k: v for k, v in rec.items() if k != "box"},
        "grid_box": box,
        "redock_validation": redock,
        "n_ligands_prepared": len(jobs),
        "n_docked_ok": int(len(ok)),
        "n_failed": int((res["status"] != "ok").sum()),
        "n_best_poses_written": int(pose_info["written"]),
        "n_best_poses_unconvertible": int(pose_info["failed"]),
        # A81: "bakilmadi" ile "bakildi, temiz" AYRI sayilir (E3 ilkesi).
        "poz_stereo_dagilimi": _dagilim,
        "n_site_poses": int(top_bilgi["yazilan"]),
        "n_site_poses_skipped": int(top_bilgi["atlanan"]),
        "site_poses_per_ligand": int(config.SITE_POZ_SAYISI),
        "docking_cost": maliyet,
        "best_affinity": None if ok.empty else float(ok["vina_affinity"].min()),
        "median_affinity": None if ok.empty else float(ok["vina_affinity"].median()),
        # Anahtar adı geriye dönük uyumluluk için "erlotinib_control" kaldı
        # (Aşama 6/7 ve arayüz bunu okuyor); artık SEÇİLEN hedefin kontrolü.
        "control_name": kontrol_ad if kontrol_ham else None,
        "erlotinib_control": None if ok[ok["ligand_id"] == kontrol_ad].empty
        else float(ok[ok["ligand_id"] == kontrol_ad]["vina_affinity"].iloc[0]),
        "exhaustiveness": exh,
        "seed": config.VINA_SEED,
        # A83 (26 Aralik 2026): OpenBabel'in SURUMU. Ligand ve poz
        # donusumlerini bu asama obabel ile yapiyor (meeko yoksa yedek
        # yol), yani surumu bu kosumun kunyesine ait.
        "obabel_surum": C.arac_surumu("obabel"),
        "outputs": {"results_csv": str(out_csv), "poses_sdf": str(best_sdf)},
    })
    C.banner("ASAMA 4 TAMAM — siradaki: python src/05_rescoring.py")


if __name__ == "__main__":
    main()
