# -*- coding: utf-8 -*-
"""A50 OLCUMU: GNINA, karbonik anhidraz (ca2, ca9) redocking'ini kurtarir mi?

DURUST NOT: bu betik 23 Aralik 2026'da yazildi ve GNINA olmayan bir ortamda
YAZILDI; yani hic KOSMADI. Ilk kosumda bir hata verirse hata betikte olabilir.
Hicbir sayi uydurmaz: GNINA bir deger vermediyse "YOK" yazar ve durur.

Iki ayri soru olcer (ikisi FARKLI seydir):
  A) PUANLAMA: Vina'nin urettigi 9 pozu GNINA puanlarsa, dogru poz en uste
     cikar mi?  (Projedeki gercek kullanim bu: gnina --score_only.)
     ca9'da Vina'nin 9 pozu icinde 1,813 A'lik dogru poz VAR -> kurtarilabilir.
     ca2'de en yakin poz 6,169 A -> dogru poz yok; puanlama tek basina kurtarmaz.
  B) ARAMA: GNINA kendi basina poz arasa dogru yeri bulur mu?
     (Kutuyu kristal ligandin kendisinden aldigi icin hafif iyimser bir testtir.)

Kullanim (proje kokunden):
  python3 olcumler/a50_gnina_redock.py ca9 --no-gpu
  python3 olcumler/a50_gnina_redock.py ca2 --no-gpu
GPU'lu makinede (Colab) --no-gpu'yu kaldir. Mevcut hicbir dosyayi degistirmez;
yalnizca <hedef>/results/gnina_redock_olcum.json yazar.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import rdMolAlign

ESIK = 2.0  # A; config.REDOCK_RMSD_CUTOFF ile ayni


def sdf_oku(yol):
    mollar = [m for m in Chem.SDMolSupplier(str(yol), removeHs=False) if m is not None]
    if not mollar:
        sys.exit(f"HATA: {yol} icinde okunabilir molekul yok")
    return mollar


def gnina_calistir(gnina, args, zaman_asimi):
    print("  $", " ".join(str(a) for a in [gnina, *args]))
    r = subprocess.run([str(gnina), *map(str, args)], capture_output=True,
                       text=True, timeout=zaman_asimi)
    if r.returncode != 0:
        sys.exit(f"HATA: gnina rc={r.returncode}\n{r.stderr[-1500:]}")
    return r


def ozellik(mol, ad):
    return float(mol.GetProp(ad)) if mol.HasProp(ad) else None


def simetrik_rmsd(poz, ref):
    # Hidrojensiz, atom eslemesi simetriye gore; hizalama YAPMAZ (yerlestirme
    # koordinatlari ayni protein cercevesinde oldugu icin dogru olcu budur).
    return float(rdMolAlign.CalcRMS(Chem.RemoveHs(poz), Chem.RemoveHs(ref)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("hedef", help="ca2 veya ca9 (proje kokundeki klasor)")
    ap.add_argument("--gnina", default="bin/gnina")
    ap.add_argument("--no-gpu", action="store_true")
    ap.add_argument("--zaman-asimi", type=int, default=3600)
    a = ap.parse_args()

    h = Path(a.hedef)
    dock = h / "docking"
    rec = dock / "receptor_h.pdb"
    pozlar = dock / "redock" / "kristal_redocked.sdf"
    kristal_yolu = sorted(dock.glob("ligand_*_crystal.sdf"))
    for p in (rec, pozlar):
        if not p.exists():
            sys.exit(f"HATA: {p} yok (once bu hedefin aşama 4'u kosmus olmali)")
    if not kristal_yolu:
        sys.exit(f"HATA: {dock}/ligand_*_crystal.sdf yok")
    kristal = sdf_oku(kristal_yolu[0])[0]
    gpu = ["--no_gpu"] if a.no_gpu else []
    sonuc = {"hedef": a.hedef, "esik_A": ESIK, "no_gpu": a.no_gpu}

    # ---- A) PUANLAMA -----------------------------------------------------
    print("\n[A] Vina pozlarini GNINA ile puanla (--score_only)")
    giris = sdf_oku(pozlar)
    cikis_a = h / "docking" / "redock" / "gnina_score_only_OLCUM.sdf"
    gnina_calistir(a.gnina, ["-r", rec, "-l", pozlar, "--score_only", "--seed", 42,
                             "-o", cikis_a, *gpu], a.zaman_asimi)
    skorlu = sdf_oku(cikis_a)
    if len(skorlu) != len(giris):
        sys.exit(f"HATA: giris {len(giris)} poz, GNINA cikisi {len(skorlu)} poz; "
                 "eslesme guvenilmez, durduruldu")
    satirlar = []
    for i, (g, s) in enumerate(zip(giris, skorlu), 1):
        satirlar.append({
            "poz": i,
            "vina_affinity": ozellik(g, "vina_affinity"),
            "rmsd_A": ozellik(g, "rmsd_to_crystal"),
            "CNNscore": ozellik(s, "CNNscore"),
            "CNNaffinity": ozellik(s, "CNNaffinity"),
        })
    print(f"  {'poz':>3} {'vina':>8} {'RMSD':>7} {'CNNscore':>9} {'CNNaff':>8}")
    for r in satirlar:
        f = lambda v, n: ("YOK" if v is None else f"{v:.{n}f}")
        print(f"  {r['poz']:>3} {f(r['vina_affinity'],2):>8} {f(r['rmsd_A'],3):>7} "
              f"{f(r['CNNscore'],3):>9} {f(r['CNNaffinity'],2):>8}")
    if any(r["CNNscore"] is None or r["rmsd_A"] is None for r in satirlar):
        print("  UYARI: bazi degerler YOK; o sutunla siralama yapilmadi.")
    sonuc["puanlama_pozlar"] = satirlar
    for ad in ("CNNscore", "CNNaffinity"):
        gecerli = [r for r in satirlar if r[ad] is not None and r["rmsd_A"] is not None]
        if len(gecerli) == len(satirlar):
            ust = max(gecerli, key=lambda r: r[ad])
            sonuc[f"puanlama_{ad}_en_ust_poz"] = {
                "poz": ust["poz"], "rmsd_A": ust["rmsd_A"],
                "gecti": ust["rmsd_A"] < ESIK}
            print(f"  {ad} ile en ustteki poz: #{ust['poz']}, RMSD {ust['rmsd_A']:.3f} A "
                  f"-> {'GECTI' if ust['rmsd_A'] < ESIK else 'GECMEDI'}")
    en_iyi = min((r["rmsd_A"] for r in satirlar if r["rmsd_A"] is not None), default=None)
    sonuc["vina_pozlari_icindeki_en_iyi_rmsd_A"] = en_iyi
    print(f"  (Vina'nin 9 pozu icindeki en iyi RMSD: {en_iyi} A; "
          f"puanlama bunun altina inemez)")

    # ---- B) ARAMA --------------------------------------------------------
    print("\n[B] GNINA kendi pozunu arasin (kutu: kristal ligand +4 A)")
    cikis_b = h / "docking" / "redock" / "gnina_dock_OLCUM.sdf"
    gnina_calistir(a.gnina, ["-r", rec, "-l", kristal_yolu[0], "--autobox_ligand",
                             kristal_yolu[0], "--autobox_add", 4, "--num_modes", 9,
                             "--exhaustiveness", 32, "--seed", 42, "-o", cikis_b, *gpu],
                   a.zaman_asimi)
    dpozlar = sdf_oku(cikis_b)
    drms = []
    for i, p in enumerate(dpozlar, 1):
        try:
            drms.append({"poz": i, "rmsd_A": simetrik_rmsd(p, kristal),
                         "CNNscore": ozellik(p, "CNNscore"),
                         "CNNaffinity": ozellik(p, "CNNaffinity")})
        except Exception as e:  # noqa: BLE001
            drms.append({"poz": i, "rmsd_A": None, "hata": str(e)})
    for r in drms:
        print("  poz", r["poz"], "RMSD", r["rmsd_A"], "CNNscore", r.get("CNNscore"))
    sonuc["arama_pozlar"] = drms
    ilk = drms[0]["rmsd_A"] if drms else None
    sonuc["arama_ilk_poz_rmsd_A"] = ilk
    sonuc["arama_ilk_poz_gecti"] = (ilk is not None and ilk < ESIK)
    print(f"  GNINA'nin ilk pozu: {ilk} A -> "
          f"{'GECTI' if sonuc['arama_ilk_poz_gecti'] else 'GECMEDI / OLCULEMEDI'}")

    (h / "results").mkdir(exist_ok=True)
    (h / "results" / "gnina_redock_olcum.json").write_text(
        json.dumps(sonuc, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nYazildi: {h}/results/gnina_redock_olcum.json")


if __name__ == "__main__":
    main()
