# -*- coding: utf-8 -*-
"""Yerleştirme pozlarının SİTEYE giden küçük çıktıları (A61 madde 3a).

NEDEN AYRI BİR MODÜL. 3B görüntüleyicinin ihtiyacı olan iki dosya iki ayrı
aşamada üretiliyor: pozlar aşama 4'te (yerleştirme), etkileşimler aşama
5'te (PLIP). İkisinin de mantığı burada tek yerde duruyor, çünkü:

  * Aşama 4 ve 5 bunları koşum sırasında yazıyor (normal yol).
  * BİTMİŞ bir koşum için de yeniden üretilebilmeleri gerekiyor —
    yoksa sitedeki örnek koşum için yerleştirmeyi (saatler) yeniden
    koşturmak gerekirdi. Bu dosya `--kok ... --hedef ...` ile
    doğrudan çalıştırılabilir ve diskte duran çıktılardan üretir.

KAYIPSIZLIK İLKESİ (Arat'ın kararı, 24 Aralık 2026): pozun koordinatları
işçiden siteye DEĞİŞMEDEN taşınır. Burada hiçbir enerji düşürme, hiçbir
yeniden hizalama, hiçbir yuvarlama yapılmaz: Vina'nın yazdığı PDBQT
modeli ne ise SDF'e o yazılır. Denetim, SDF'teki ağır atom koordinatlarının
PDBQT'dekilerle birebir aynı olduğunu sınıyor.
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

# PLIP XML'indeki etkileşim türleri ve sade Türkçe adları. Aşama 5 de bu
# tabloyu buradan okuyor; iki kopya olsaydı biri değişince öteki eskirdi.
ETKILESIM_ETIKETLERI = [
    "hydrophobic_interactions", "hydrogen_bonds", "water_bridges",
    "salt_bridges", "pi_stacks", "pi_cation_interactions",
    "halogen_bonds", "metal_complexes",
]
KISA_AD = {
    "hydrophobic_interactions": "hidrofobik",
    "hydrogen_bonds": "H-bagi",
    "water_bridges": "su_koprusu",
    "salt_bridges": "tuz_koprusu",
    "pi_stacks": "pi_yigilma",
    "pi_cation_interactions": "pi_katyon",
    "halogen_bonds": "halojen",
    "metal_complexes": "metal",
}

TOP_POZ_ADI = "docking_poses_top3.sdf"
ETKILESIM_ADI = "interactions.json"


def _koordinat(dugum) -> Optional[List[float]]:
    """PLIP'in <ligcoo>/<protcoo> düğümünü [x, y, z]'ye çevir."""
    if dugum is None:
        return None
    try:
        return [float(dugum.findtext("x")), float(dugum.findtext("y")),
                float(dugum.findtext("z"))]
    except (TypeError, ValueError):
        return None


def etkilesimleri_topla(bolgeler: List[Any],
                        koordinatli: bool = False) -> List[Dict[str, Any]]:
    """PLIP bağlanma bölgelerinden etkileşim listesi çıkar.

    `koordinatli=False` eski davranış (tür + rezidü + zincir): aşama 5'in
    profil tablosu bunu kullanıyor. `True` ise mesafe ve iki uç noktanın
    koordinatları da gelir — 3B görüntüleyici çizgiyi onlarla çiziyor.
    Koordinat bulunamazsa alan `null` olur; UYDURULMAZ.
    """
    cikti: List[Dict[str, Any]] = []
    for bs in bolgeler:
        dugum = bs.find("interactions")
        if dugum is None:
            continue
        for grup in dugum:
            if grup.tag not in ETKILESIM_ETIKETLERI:
                continue
            for kayit in grup:
                restype = (kayit.findtext("restype") or "").strip().upper()
                resnr = (kayit.findtext("resnr") or "").strip()
                zincir = (kayit.findtext("reschain") or "").strip()
                if not restype or not resnr:
                    continue
                e: Dict[str, Any] = {"type": KISA_AD.get(grup.tag, grup.tag),
                                     "residue": f"{restype}{resnr}",
                                     "chain": zincir}
                if koordinatli:
                    try:
                        e["mesafe"] = float(kayit.findtext("dist"))
                    except (TypeError, ValueError):
                        e["mesafe"] = None
                    e["ligand_xyz"] = _koordinat(kayit.find("ligcoo"))
                    e["protein_xyz"] = _koordinat(kayit.find("protcoo"))
                cikti.append(e)
    return cikti


def _bolgeler(xml_yolu: Path, hetid: str) -> List[Any]:
    """Ligandın bağlanma bölgeleri; hetid tutmazsa HEPSİ (aşama 5 ile aynı
    kural: hiçbir koşulda sessizce boş profil üretilmez)."""
    kok = ET.parse(xml_yolu).getroot()
    hepsi = list(kok.iter("bindingsite"))
    eslesen = [bs for bs in hepsi
               if (bs.findtext("identifiers/hetid") or "").strip().upper()
               == hetid.upper()]
    return eslesen or hepsi


def etkilesimleri_yaz(plip_dir: Path, cikti: Path, hetid: str = "LIG",
                      poz_no: int = 1,
                      adlar: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """PLIP raporlarından KÜÇÜK bir etkileşim dosyası yaz.

    PLIP'in kendi çıktısı (`docking/plip/`) gerçek bir koşumda 19 MB:
    her ligand için tam XML raporu ve protonlanmış kompleks. Pakete
    giremez. Buradaki dosya yalnızca çizgiyi çizmeye yetecek kadarını
    taşıyor: tür, rezidü, mesafe ve iki uç noktanın koordinatı.

    `poz_no` BİLEREK yazılıyor: aşama 5 etkileşimleri YALNIZCA en iyi poz
    için çıkarıyor. Dosyada bu yazmasaydı, görüntüleyici 2. pozu
    gösterirken 1. pozun çizgilerini çizer ve kimse fark etmezdi.
    """
    # KLASOR ADI LIGAND KIMLIGI DEGILDIR: PLIP klasorleri `guvenli_ad()`
    # ile adlandiriliyor (CMNPD31530 -> CMNPD31530_68b7eaa6). Sayfa
    # tablodaki kimlikle arayacak, bu yuzden anahtar LIGAND KIMLIGI olmali
    # ve esleme burada yapilmali -- sayfanin klasor adindan kimlik TAHMIN
    # ETMESI, bu projenin kacindigi seyin ta kendisi olurdu.
    adlar = adlar or {}
    ligandlar: Dict[str, Dict[str, Any]] = {}
    okunamayan: List[str] = []
    raporsuz: List[str] = []
    if plip_dir.is_dir():
        for klasor in sorted(q for q in plip_dir.iterdir() if q.is_dir()):
            rapor = klasor / "report.xml"
            kimlik = adlar.get(klasor.name)
            if not rapor.is_file():
                # Bilinen bir ligandin raporu YOKSA bu bir eksiktir ve
                # yaziliyor. Tanimadigimiz bos bir klasor (eski bir
                # denemeden kalma) ligand degildir; onu "eksik" diye
                # yazmak yanlis alarm olurdu.
                if kimlik:
                    raporsuz.append(kimlik)
                continue
            try:
                etkilesimler = etkilesimleri_topla(_bolgeler(rapor, hetid),
                                                   koordinatli=True)
            except ET.ParseError:
                okunamayan.append(kimlik or klasor.name)
                continue
            ligandlar[kimlik or klasor.name] = {
                "klasor": klasor.name,
                # Kimligi BILMIYORSAK soyluyoruz; uydurmuyoruz.
                "ligand_id": kimlik,
                "etkilesimler": etkilesimler,
            }
    paket = {
        "kaynak": "PLIP",
        "hangi_poz": poz_no,
        "not": ("Etkileşimler YALNIZCA bu poz için çıkarıldı; başka bir poz "
                "gösterilirken bu çizgiler geçerli değildir."),
        "okunamayan": okunamayan,
        "raporsuz": raporsuz,
        "ligandlar": ligandlar,
    }
    cikti.parent.mkdir(parents=True, exist_ok=True)
    cikti.write_text(json.dumps(paket, ensure_ascii=False), encoding="utf-8")
    return {"ligand": len(ligandlar), "okunamayan": len(okunamayan),
            "raporsuz": len(raporsuz),
            "etkilesim": sum(len(v["etkilesimler"]) for v in ligandlar.values())}


def top_pozlari_yaz(satirlar, cikti: Path, en_cok: int) -> Dict[str, int]:
    """Her ligandın ilk `en_cok` pozunu tek SDF'e yaz.

    `satirlar`: yerleştirme sonucu satırları (ligand_id, smiles,
    pose_pdbqt, status). Vina modelleri zaten SKORA GÖRE sıralı yazar,
    yani 1. model en iyisidir; yine de her pozun kendi skoru yazılıyor ve
    1. poz `en_iyi=1` ile işaretleniyor — görüntüleyici "en iyisi hangisi"
    sorusunu TAHMİN ETMESİN diye.
    """
    import common as C  # noqa: PLC0415  (RDKit'i yalnızca gerekince yükle)
    from rdkit import Chem  # noqa: PLC0415

    cikti.parent.mkdir(parents=True, exist_ok=True)
    yazici = Chem.SDWriter(str(cikti))
    yazilan = atlanan = 0
    try:
        for satir in satirlar:
            durum = str(satir.get("status") or "")
            yol = satir.get("pose_pdbqt")
            if durum != "ok" or not yol:
                continue
            yol = Path(yol)
            if not yol.is_file():
                atlanan += 1
                continue
            skorlar = C.parse_vina_scores(yol)
            mols = C.pdbqt_to_rdkit(yol, template_smiles=satir.get("smiles"),
                                    max_poses=en_cok)
            for i, mol in enumerate(mols):
                if mol is None:                 # cevrilemeyen poz SESSIZ degil
                    atlanan += 1
                    continue
                mol = C.sanitize_for_write(mol)
                if mol is None:
                    atlanan += 1
                    continue
                mol.SetProp("_Name", f"{satir['ligand_id']}_poz{i + 1}")
                mol.SetProp("ligand_id", str(satir["ligand_id"]))
                mol.SetProp("pose_index", str(i + 1))
                mol.SetProp("en_iyi", "1" if i == 0 else "0")
                if i < len(skorlar):
                    mol.SetProp("vina_affinity", f"{skorlar[i]['affinity']:.3f}")
                else:
                    # Skoru OKUYAMADIYSAK uydurmuyoruz; alan bos kaliyor ve
                    # sayfa "skor yok" diyecek.
                    mol.SetProp("vina_affinity", "")
                if satir.get("smiles"):
                    mol.SetProp("smiles", str(satir["smiles"]))
                # A81 (26 Aralik 2026): her poz, girdinin stereosunu koruyup
                # korumadigi bakimindan AYRI AYRI denetlenir. Burasi en iyi
                # pozla yetinmiyor, cunku sitedeki 3B goruntuleyici bu
                # dosyadaki her pozu gosteriyor; "ikinci poz" de kullaniciya
                # bir sey iddia ediyor. Poz ELENMEZ, yalnizca isaretlenir.
                st_durum, st_not = C.poz_stereo_denetimi(
                    mol, satir.get("smiles"))
                mol.SetProp("poz_stereo", st_durum)
                mol.SetProp("poz_stereo_not", st_not)
                if st_durum == "degisti":
                    C.warn(f"{satir['ligand_id']} poz{i + 1}: pozun stereosu "
                           f"girdiden FARKLI ({st_not}); poz atilmadi, "
                           "SDF'te poz_stereo alaniyla isaretlendi.")
                yazici.write(mol)
                yazilan += 1
    finally:
        yazici.close()
    return {"yazilan": yazilan, "atlanan": atlanan}


def _ana() -> None:
    import argparse
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--kok", required=True, help="proje koku")
    a.add_argument("--hedef", required=True, help="kosum klasoru (orn. egfr)")
    a.add_argument("--poz", type=int, default=None,
                   help="ligand basina poz sayisi (varsayilan: config)")
    n = a.parse_args()
    kok = Path(n.kok) / n.hedef
    docking = kok / "docking"
    import csv
    sayi = n.poz
    if sayi is None:
        import config  # noqa: PLC0415
        sayi = config.SITE_POZ_SAYISI
    with (kok / "results" / "docking_results.csv").open(encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    print("top pozlar:", top_pozlari_yaz(satirlar, docking / TOP_POZ_ADI, sayi))
    # PLIP klasor adi -> ligand kimligi eslemesi, asama 5'in kullandigi
    # fonksiyonun ta kendisiyle kuruluyor.
    import common as C  # noqa: PLC0415
    adlar = {C.guvenli_ad(r["ligand_id"]): r["ligand_id"] for r in satirlar}
    kristal = [q.name for q in (docking / "plip").glob("*_crystal")]
    adlar.update({k: k for k in kristal})
    print("etkilesimler:", etkilesimleri_yaz(docking / "plip",
                                             docking / ETKILESIM_ADI,
                                             adlar=adlar))


if __name__ == "__main__":
    _ana()
