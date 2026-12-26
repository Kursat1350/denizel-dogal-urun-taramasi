# -*- coding: utf-8 -*-
"""A81 OLCUMU: kac molekulde stereo BELIRTILMEMIS, pozlarda stereo korundu mu?

NEDEN (A81, 26 Aralik 2026). Denizel dogal urunler stereo merkez bakimindan
zengin. Bir SMILES'ta merkez BELIRTILMEMISSE 3B konformer uretimi o merkez
icin kendiliginden bir yon secer ve molekul, hicbir etiket tasimadan, KEYFI
bir stereoizomer olarak yerlestirilir. A81'in 1. adimi "once olc, karar bu
sayidan ciksin" diyordu; bu betik o olcumun ta kendisi.

Iki ayri soru olcer:
  A) KUTUPHANE: standartlastirilmis molekullerde ve her hedefin ML havuzunda
     kac stereo ogesi (atom merkezi + E/Z cift bagi) belirtilmemis.
  B) POZ: yayindaki poz dosyalarinda, girdide BELIRTILMIS olan stereo
     korunmus mu. Yol uzun: SDF -> PDBQT -> RDKit, ve PDBQT stereo BAYRAGI
     tasimaz (stereo 3B koordinatlardan yeniden cikarilir).

OLCULDU (26 Aralik 2026, bu betikle):
  A) 4206 standartlastirilmis molekul: 1319'unda (%31,36) en az bir
     belirtilmemis stereo ogesi var. 21657 atom merkezinin 3693'u, 4154
     cift bagin 51'i belirtilmemis. 261 molekulde hic stereo ogesi yok.
     ML havuzlarinda (hedef basina 20 aday): ache 4, egfr 6, maob 2,
     met 7, vegfr2 7 molekulde en az bir belirsiz oge.
  B) docking_poses_best.sdf  -> 104 poz: 83 korundu, 21 girdide
     belirtilmemis, 0 DEGISTI, 0 bakilamadi.
     docking_poses_top3.sdf  -> 312 poz: 249 korundu, 63 girdide
     belirtilmemis, 0 DEGISTI, 0 bakilamadi.
  Yani: kutuphanenin ucte birinde eksik stereo VAR (etiketlenmesi gerekir),
  ama donusum yolu stereoyu BOZMUYOR (denetim bir nobetci).

Kullanim (proje kokunden):
  py -3 -X utf8 olcumler/a81_stereo_sayimi.py
Hicbir dosyayi degistirmez; yalnizca ekrana yazar.
"""
import csv
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "src"))

from rdkit import Chem, RDLogger  # noqa: E402

import common as C  # noqa: E402

RDLogger.DisableLog("rdApp.*")

# Tam kutuphanenin standartlastirilmis hali: yayin kosumlari 200 molekullukti,
# 4206'lik tam kume bu yedekte duruyor.
TAM_KUTUPHANE = KOK / "egfr" / "_yedek_tam_4206" / "interim" / \
    "cmnpd_standardized.csv"
HEDEFLER = ("ache", "egfr", "maob", "met", "vegfr2")


def _oku(yol: Path):
    with open(yol, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def kutuphaneyi_olc(ad: str, satirlar, sutun: str = "smiles") -> None:
    n = okunamayan = stereo_yok = 0
    mol_atom = mol_bag = mol_herhangi = 0
    t_at = t_atb = t_bg = t_bgb = 0
    ornek = []
    for r in satirlar:
        s = (r.get(sutun) or "").strip()
        if not s:
            continue
        n += 1
        d = C.stereo_durumu(s)
        if d["stereo_merkez_toplam"] < 0:
            okunamayan += 1
            continue
        a_t = d["stereo_merkez_toplam"]
        a_b = d["stereo_merkez_belirsiz"]
        b_t = d["stereo_bag_toplam"]
        b_b = d["stereo_bag_belirsiz"]
        t_at += a_t
        t_atb += a_b
        t_bg += b_t
        t_bgb += b_b
        if a_t == 0 and b_t == 0:
            stereo_yok += 1
        if a_b:
            mol_atom += 1
        if b_b:
            mol_bag += 1
        if a_b or b_b:
            mol_herhangi += 1
            if len(ornek) < 3:
                ornek.append(f"{r.get('cmnpd_id') or '?'}: {C.stereo_notu(d)}")
    print(f"\n### {ad}")
    print(f"  molekul                        : {n} (okunamayan {okunamayan})")
    print(f"  hic stereo ogesi olmayan       : {stereo_yok}")
    print(f"  ATOM merkezi toplam            : {t_at}  BELIRTILMEMIS: {t_atb}")
    print(f"  CIFT BAG (E/Z) toplam          : {t_bg}  BELIRTILMEMIS: {t_bgb}")
    if n:
        print(f"  >=1 belirsiz ATOM merkezli mol : {mol_atom} "
              f"(%{100 * mol_atom / n:.2f})")
        print(f"  >=1 belirsiz E/Z bagli mol     : {mol_bag} "
              f"(%{100 * mol_bag / n:.2f})")
        print(f"  >=1 belirsiz HERHANGI mol      : {mol_herhangi} "
              f"(%{100 * mol_herhangi / n:.2f})")
    for o in ornek:
        print(f"    ornek: {o}")


def pozlari_olc(dosya_adi: str) -> None:
    genel = {}
    for hedef in HEDEFLER:
        yol = KOK / hedef / "docking" / dosya_adi
        if not yol.is_file():
            continue
        for mol in Chem.SDMolSupplier(str(yol), removeHs=False, sanitize=True):
            if mol is None:
                genel["okunamadi"] = genel.get("okunamadi", 0) + 1
                continue
            sablon = mol.GetProp("smiles") if mol.HasProp("smiles") else None
            durum, _ = C.poz_stereo_denetimi(mol, sablon)
            genel[durum] = genel.get(durum, 0) + 1
    toplam = sum(genel.values())
    print(f"\n### POZLAR — {dosya_adi} ({toplam} poz)")
    for d in sorted(genel):
        print(f"  {d:24s}: {genel[d]}")
    if not toplam:
        print("  (poz dosyasi bulunamadi)")


def main() -> int:
    print("A81 STEREO OLCUMU")
    if TAM_KUTUPHANE.is_file():
        kutuphaneyi_olc(f"TAM KUTUPHANE — {TAM_KUTUPHANE.relative_to(KOK)}",
                        _oku(TAM_KUTUPHANE))
    else:
        print(f"\n(yok: {TAM_KUTUPHANE})")
    for hedef in HEDEFLER:
        yol = KOK / hedef / "interim" / "dl_selected_candidates.csv"
        if yol.is_file():
            kutuphaneyi_olc(f"ML HAVUZU (kenetlemeye giren) — {hedef}",
                            _oku(yol))
    for ad in ("docking_poses_best.sdf", "docking_poses_top3.sdf"):
        pozlari_olc(ad)
    return 0


if __name__ == "__main__":
    sys.exit(main())
