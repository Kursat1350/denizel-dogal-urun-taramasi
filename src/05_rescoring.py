#!/usr/bin/env python3
"""
AŞAMA 5 — Derin Öğrenme Tabanlı Yeniden Skorlama ve Etkileşim Analizi
======================================================================

1. AŞAMA 4'ün Vina pozları GNINA 1.3.3 ile CNN tabanlı yeniden skorlanır
   (--score_only --cnn_scoring rescore) -> CNNscore, CNNaffinity,
   minimizedAffinity.
2. En iyi pozların hedef aktif cebindeki etkileşimleri PLIP (varsayılan) veya
   ProLIF ile çıkarılır:
      - hidrojen bağları, hidrofobik temaslar, pi-yığılma, tuz köprüleri,
        halojen bağları, su köprüleri
   ve referans profillerle kıyaslanır. Referans olarak İKİ profil kullanılır:
      (a) hedefin ko-kristal ligand pozu (altın standart; EGFR'de 1M17/AQ4)
      (b) docking ile üretilen pozitif kontrol pozu
   Kıyaslama: rezidü kümesi Jaccard benzerliği + kilit cep rezidüsü kapsamı.
   Kilit rezidü listesi hedeften gelir: EGFR'de literatür listesi, diğer
   hedeflerde ko-kristal ligandın temas kabuğundan OTOMATİK (etiketli).

Çıktılar (Drive):
  results/rescoring_results.csv
  results/interaction_profiles.csv
  results/interaction_comparison.csv
  docking/gnina/*.sdf, docking/complexes/*.pdb, docking/plip/*
  figures/05_gnina_vs_vina.png, 05_interaction_heatmap.png
  logs/05_rescoring_summary.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config
import hiz_kaydi as HK
import kismi_kayit as KK

STAGE = "05_rescoring"
GNINA_DIR = config.DOCKING_DIR / "gnina"
CPLX_DIR = config.DOCKING_DIR / "complexes"
PLIP_DIR = config.DOCKING_DIR / "plip"

# A61/3a: etkilesim turleri ve sade adlari artik `src/poz_ciktilari.py`'de
# TEK yerde duruyor. Sitenin 3B goruntuleyicisi icin yazilan kucuk dosya da
# ayni tablodan uretiliyor; iki kopya olsaydi biri degisince oteki eskirdi
# (A48). Eski adlar burada duruyor ki bu dosyanin geri kalani degismesin.
import poz_ciktilari as PC  # noqa: E402

INTERACTION_TAGS = PC.ETKILESIM_ETIKETLERI
SHORT = PC.KISA_AD


# ---------------------------------------------------------------------------
# 1. GNINA yeniden skorlama
# ---------------------------------------------------------------------------
def gnina_available() -> Optional[Path]:
    return C.find_binary("gnina", required=False)


def read_poses(pose_sdf: Path) -> List[Any]:
    """
    Poz SDF'ini oku.

    Önce sanitize=True denenir (RDKit'in halka bilgisi kurulur, SDWriter ve
    PLIP yolu güvenli olur); sanitize başarısız olan kayıtlar için sanitize=False
    ile ikinci bir geçiş yapılır ve C.sanitize_for_write ile kurtarılır.
    Kaç kaydın hangi yolla okunduğu raporlanır — sessiz kayıp yok.
    """
    from rdkit import Chem

    strict = [m for m in Chem.SDMolSupplier(str(pose_sdf), removeHs=False,
                                            sanitize=True) if m is not None]
    loose = [m for m in Chem.SDMolSupplier(str(pose_sdf), removeHs=False,
                                           sanitize=False) if m is not None]
    if len(strict) == len(loose):
        return strict
    C.warn(f"{pose_sdf.name}: {len(loose) - len(strict)} poz sanitize edilemedi, "
           f"kurtarma yoluna dusuluyor ({len(strict)}/{len(loose)} temiz)")
    out = []
    for m in loose:
        safe = C.sanitize_for_write(m)
        if safe is not None:
            out.append(safe)
    return out


def receptor_for_gnina() -> Path:
    for name in ("receptor_h.pdb", "receptor.pdbqt", "receptor_clean.pdb"):
        p = config.DOCKING_DIR / name
        if p.exists():
            return p
    raise FileNotFoundError("Reseptor dosyasi yok. Once 04_docking.py calistir.")


_FLOAT = r"(-?\d+\.?\d*(?:[eE][-+]?\d+)?)"


def parse_gnina_stdout(text: str) -> List[Dict[str, float]]:
    """gnina --score_only stdout bloklarını ayrıştır."""
    blocks: List[Dict[str, float]] = []
    cur: Dict[str, float] = {}
    for ln in text.splitlines():
        s = ln.strip()
        for key, label in (("Affinity", "minimizedAffinity"),
                           ("CNNscore", "CNNscore"),
                           ("CNNaffinity", "CNNaffinity"),
                           ("CNNvariance", "CNNvariance")):
            m = re.match(rf"^{key}:\s*{_FLOAT}", s)
            if m:
                if label in cur:          # yeni molekul blogu basladi
                    blocks.append(cur)
                    cur = {}
                cur[label] = float(m.group(1))
    if cur:
        blocks.append(cur)
    return blocks


def gnina_damgasi(pose_sdf: Path, rec: Path, chunk_size: int, use_gpu: bool,
                  cnn_scoring: str) -> str:
    """Ara kayitlarin gecerlilik damgasi — SONUCU DEGISTIREN her sey icinde.

    Icerigi: reseptor dosyasinin ozeti, poz dosyasinin ozeti, parca boyutu,
    CNN puanlama kipi, CNN modeli, tohum ve GPU kullanilip kullanilmadigi.
    Bunlardan biri degisirse eski kayitlar YOK sayilir ve puanlama yeniden
    yapilir. GPU'nun damgada olmasi bilincli: ayni modelin islemci ve ekran
    kartindaki sayilari birebir ayni cikmayabilir, karisik bir tablo
    uretmektense isi yeniden yapmak dogrudur.
    """
    return KK.ozet("gnina", KK.dosya_ozeti(rec), KK.dosya_ozeti(pose_sdf),
                   int(chunk_size), str(cnn_scoring),
                   str(config.GNINA_CNN_MODEL), int(config.GNINA_SEED),
                   bool(use_gpu))


def gnina_rescore(pose_sdf: Path, chunk_size: int = config.GNINA_PARCA,
                  use_gpu: bool = True,
                  cnn_scoring: str = config.GNINA_CNN_SCORING) -> pd.DataFrame:
    """Pozlari GNINA CNN'i ile yeniden puanlar.

    KAPANMAYA DAYANIKLI (A38 madde 12-a). Her parca bitince sonuclari
    `docking/yarim/gnina/` icine yaziliyor. Colab oturumu kapanir da kullanici
    ayni isi yeniden baslatirsa, damgasi tutan parcalar YENIDEN PUANLANMIYOR;
    en fazla yarim kalan tek parca kadar is yineleniyor. Eskiden bu asama
    hicbir ara kayit tutmuyordu: son parcada kapanan bir oturum butun CNN
    puanlamasini cope atiyordu.
    """
    from rdkit import Chem

    gnina = gnina_available()
    if gnina is None:
        raise FileNotFoundError(
            "gnina binary bulunamadi. Colab kurulum hucresini calistir "
            "(GNINA statik binary indirilir)."
        )
    GNINA_DIR.mkdir(parents=True, exist_ok=True)
    rec = receptor_for_gnina()
    C.check("gnina reseptoru", rec.name)

    mols = read_poses(pose_sdf)
    if not mols:
        raise RuntimeError(f"{pose_sdf} icinde poz yok.")
    C.check("yeniden skorlanacak poz", len(mols))

    rows: List[Dict[str, Any]] = []
    n_chunks = (len(mols) + chunk_size - 1) // chunk_size

    # --- ARA KAYIT: kapanan oturumdan kalan parcalar ----------------------
    gunluk = KK.Gunluk("gnina", gnina_damgasi(pose_sdf, rec, chunk_size,
                                              use_gpu, cnn_scoring))
    kismi_yol = config.RESULTS_DIR / "gnina_kismi.csv"
    hazir = len(gunluk.kayitli())
    if hazir:
        C.check("onceki oturumdan hazir gelen parca",
                f"{hazir}/{n_chunks} (yeniden puanlanmayacak)")
    if gunluk.bayat:
        C.check("ayarlar degistigi icin yok sayilan ara kayit",
                gunluk.bayat, ok=None)
    if gunluk.bozuk:
        C.check("okunamadigi icin yok sayilan ara kayit", gunluk.bozuk, ok=None)
    print(f"    parca boyutu {chunk_size} poz; her parca bitince sonucu diske "
          f"yazilir (oturum kapanirsa en fazla bir parca yinelenir)")

    # BU MAKINEDE OLCULEN HIZ (A40/5, A38/10). Yeniden puanlamanin poz
    # basina ne kadar surdugu bugune kadar hic olculmedi; ozellikle
    # Colab'da bilinmiyordu. Yalnizca GERCEKTEN kosan parcalar sayiliyor:
    # onceki oturumdan hazir gelen parca sure harcamadigi icin olcume
    # girerse hizi oldugundan iyi gosterirdi.
    olculen_sure = 0.0
    olculen_poz = 0

    for ci in range(n_chunks):
        chunk = mols[ci * chunk_size:(ci + 1) * chunk_size]
        anahtar = f"parca_{ci:03d}"
        eski = gunluk.oku(anahtar)
        if eski is not None and len(eski) == len(chunk):
            # Kayit var VE uzunlugu parcayla tutuyor. Uzunluk denetimi sart:
            # tutmayan bir kayit skorlari bir sonraki liganda kaydirabilir,
            # yani sessizce YANLIS sonuc verir (ayni tuzak asagida gnina
            # ciktisi icin de denetleniyor).
            rows.extend(eski)
            KK.kismi_yaz(rows, kismi_yol)
            print(f"    gnina {min((ci+1)*chunk_size, len(mols))}/{len(mols)}"
                  f"  (onceki oturumdan)")
            continue
        if eski is not None:
            print(f"    [uyari] {anahtar} ara kaydinda {len(eski)} satir var, "
                  f"parcada {len(chunk)} poz; kayit yok sayildi")
        parca_t0 = time.time()
        in_sdf = GNINA_DIR / f"chunk_{ci:03d}_in.sdf"
        out_sdf = GNINA_DIR / f"chunk_{ci:03d}_scored.sdf"
        # DÜZELTME (kritik): sanitize=False ile okunan moleküllerde RingInfo
        # kurulmadığı için SDWriter.write() "RingInfo not initialized" ile
        # patlıyordu -> GNINA aşaması ilk parçada çöküyordu.
        # DÜZELTME 2: eski çıktı dosyası diskte kalmışsa (önceki çalıştırma)
        # ve gnina bu kez -o olmadan koşarsa, BAYAT skorlar okunuyordu.
        out_sdf.unlink(missing_ok=True)
        w = Chem.SDWriter(str(in_sdf))
        n_written = 0
        for m in chunk:
            safe = C.sanitize_for_write(m)
            if safe is None:
                continue
            w.write(safe)
            n_written += 1
        w.close()
        if n_written != len(chunk):
            raise RuntimeError(
                f"GNINA girdisi yazilirken {len(chunk) - n_written} poz kayboldu; "
                "skorlar yanlis ligandlara atanmasin diye durduruldu.")

        base = [gnina, "-r", str(rec), "-l", str(in_sdf), "--score_only",
                "--cnn_scoring", cnn_scoring, "--seed", str(config.GNINA_SEED)]
        if config.GNINA_CNN_MODEL and config.GNINA_CNN_MODEL != "default":
            base += ["--cnn", config.GNINA_CNN_MODEL]
        if not use_gpu:
            base += ["--no_gpu"]

        proc = None
        # Dinamik bir gnina yapisi kullaniliyorsa cu12 tekerleklerinin lib
        # klasorleri YALNIZCA bu alt surece LD_LIBRARY_PATH olarak veriliyor
        # (surecteki torch etkilenmez). Statik yapida etkisizdir, zarari yok.
        gnina_ortam = C.cuda_env()
        for cmd in ([*base, "-o", str(out_sdf)], base):
            try:
                proc = C.run_cmd(cmd, timeout=7200, env=gnina_ortam)
                break
            except Exception as exc:  # noqa: BLE001
                mesaj = str(exc)
                print(f"    [uyari] gnina denemesi basarisiz: {type(exc).__name__}: "
                      f"{mesaj[:200]}")
                proc = None
                # DUZELTME: binary HIC baslayamiyorsa (dinamik baglayici hatasi)
                # ikinci varyanti denemek ayni hatayi tekrarlamaktan baska ise
                # yaramiyor, sadece bekletiyordu. Hemen ve teshisle duruluyor.
                if "while loading shared libraries" in mesaj or \
                        isinstance(exc, (FileNotFoundError, PermissionError)):
                    raise RuntimeError(
                        "gnina binary'si BASLATILAMIYOR (dinamik baglayici "
                        f"hatasi): {mesaj[:300]}\n"
                        "    -> AŞAMA 0'i `--install-deps` ile tekrar kos; "
                        "statik yapi kullanildigindan emin ol "
                        f"(config.GNINA_ASSET={config.GNINA_ASSET})."
                    ) from exc
        if proc is None:
            raise RuntimeError("gnina her iki komut varyantiyla da basarisiz oldu.")

        scored: List[Dict[str, float]] = []
        if out_sdf.exists() and out_sdf.stat().st_size > 0:
            sup2 = Chem.SDMolSupplier(str(out_sdf), removeHs=False, sanitize=False)
            for m in sup2:
                if m is None:
                    scored.append({})
                    continue
                props = m.GetPropsAsDict()
                scored.append({k: float(props[k]) for k in
                               ("CNNscore", "CNNaffinity", "CNNvariance",
                                "minimizedAffinity")
                               if k in props})
        if not any(scored):
            scored = parse_gnina_stdout(proc.stdout or "")

        # DUZELTME (KRITIK — sessiz veri bozulmasi): skorlar asagida SIRAYLA
        # ligandlara atandigi icin, gnina girdideki 50 pozdan 49'unu
        # dondurdugunde atlanan pozdan sonraki her skor BIR SONRAKI liganda
        # yaziliyordu. Yanlis molekule yazilmis bir CNN skoru asama 6
        # konsensusuna girer ve hicbir yerde fark edilmezdi. Girdi tarafinda
        # ayni koruma zaten vardi (yukaridaki n_written denetimi), cikti
        # tarafinda yoktu. Uzunluk tutmuyorsa stdout'a donulur; o da
        # tutmuyorsa durulur — eksik skor, yanlis skordan iyidir.
        if scored and len(scored) != len(chunk):
            print(f"    [uyari] gnina {len(scored)} skor dondurdu ama parcada "
                  f"{len(chunk)} poz var; stdout'tan okumaya donuluyor")
            scored = parse_gnina_stdout(proc.stdout or "")
        if scored and len(scored) != len(chunk):
            raise RuntimeError(
                f"gnina {len(scored)} skor dondurdu, {len(chunk)} poz "
                "bekleniyordu. Skorlar yanlis ligandlara kaymasin diye "
                "durduruldu (parca: " + in_sdf.name + ")."
            )

        parca_satirlari: List[Dict[str, Any]] = []
        for i, m in enumerate(chunk):
            lig_id = m.GetProp("ligand_id") if m.HasProp("ligand_id") else (
                m.GetProp("_Name") if m.HasProp("_Name") else f"mol_{ci}_{i}")
            sc = scored[i] if i < len(scored) else {}
            parca_satirlari.append({
                "ligand_id": lig_id,
                "gnina_CNNscore": sc.get("CNNscore", np.nan),
                "gnina_CNNaffinity": sc.get("CNNaffinity", np.nan),
                "gnina_CNNvariance": sc.get("CNNvariance", np.nan),
                "gnina_minimizedAffinity": sc.get("minimizedAffinity", np.nan),
            })
        rows.extend(parca_satirlari)
        # NaN'li satirlar JSON'a yazilamaz: once duz sayilara ceviriyoruz.
        gunluk.yaz(anahtar, [{k: (None if isinstance(v, float) and v != v else v)
                              for k, v in s.items()} for s in parca_satirlari])
        KK.kismi_yaz(rows, kismi_yol)
        olculen_sure += time.time() - parca_t0
        olculen_poz += len(chunk)
        print(f"    gnina {min((ci+1)*chunk_size, len(mols))}/{len(mols)}")

    if olculen_poz and olculen_sure > 0:
        HK.yaz("gnina", saniye=olculen_sure / olculen_poz,
               adet=olculen_poz, exhaustiveness=None, gpu=bool(use_gpu))
        C.check("yeniden puanlama olculen hiz",
                f"{olculen_sure / olculen_poz:.2f} s/poz "
                f"({'GPU' if use_gpu else 'islemci'}, {olculen_poz} poz)")
    df = pd.DataFrame(rows)
    # Ara kayittan donen bos degerler None olarak geliyor; kolon o zaman
    # "nesne" tipinde kaliyor ve ortalama/en buyuk hesabi patliyordu.
    # Sayiya cevrilemeyen her deger NaN olur, yani "skor yok" demektir.
    for kol in ("gnina_CNNscore", "gnina_CNNaffinity", "gnina_CNNvariance",
                "gnina_minimizedAffinity"):
        if kol in df:
            df[kol] = pd.to_numeric(df[kol], errors="coerce")
    return df


# ---------------------------------------------------------------------------
# 2. Kompleks oluşturma + PLIP
# ---------------------------------------------------------------------------
LIG_RESNAME = "LIG"


def build_complex(mol, out_pdb: Path, resname: str = LIG_RESNAME) -> Path:
    """
    Reseptör + ligand kompleksini PLIP için PDB olarak yaz.

    DÜZELTME: protein ile ligand arasına TER kaydı konmuyordu; TER olmadan
    OpenBabel/PLIP son protein atomunu ligandın ilk atomuna bağlayabiliyor ve
    ligandı proteinin devamı sayabiliyordu.
    (Ligand satırlarının kolon hizası hatası common.mol_to_hetatm_pdb'de
     düzeltildi — PLIP artık hetid'i 'IG' değil 'LIG' okuyor.)
    """
    rec_h = config.DOCKING_DIR / "receptor_h.pdb"
    if not rec_h.exists():
        rec_h = config.DOCKING_DIR / "receptor_clean.pdb"
    prot = [ln for ln in C.read_pdb_lines(rec_h)
            if ln[:6] in ("ATOM  ", "HETATM")
            and C.pdb_field(ln, 17, 20).upper() not in C.WATER_NAMES]
    if not prot:
        raise RuntimeError(f"{rec_h} icinde reseptor atomu yok.")
    lig = C.mol_to_hetatm_pdb(mol, resname=resname, chain="Z", resnum=1)
    lines = prot + [C.ter_record(prot[-1])] + lig
    return C.write_pdb(C.renumber_pdb_serials(lines), out_pdb)


def run_plip(complex_pdb: Path, tag: str) -> Optional[Path]:
    """PLIP'i kos ve XML raporunun yolunu dondur; basarisizsa None.

    DÜZELTME (sessiz veri bozulmasi): eski kod eski XML'leri SILMIYORDU.
    `plip/<tag>/report.xml` onceki bir kosumdan kalmissa ve PLIP bu kez
    basarisiz olursa (obabel eksik, kompleks bozuk, zaman asimi), glob eski
    dosyayi buluyor ve fonksiyon "basardi" diyerek ONU donduruyordu. Yani
    BAYAT bir etkilesim profili, bu kosumun pozuna aitmis gibi tabloya ve
    yayin raporuna giriyordu — ayni hata sinifi gnina parcalarinda
    `out_sdf.unlink()` ile zaten duzeltilmisti, burada atlanmis.
    Artik kosumdan ONCE klasordeki XML'ler silinir: dosya varsa gerçekten
    bu kosumun urunudur.
    """
    import shutil as _sh

    plip = _sh.which("plip")
    outdir = PLIP_DIR / tag
    outdir.mkdir(parents=True, exist_ok=True)
    for eski in outdir.glob("*.xml"):
        try:
            eski.unlink()
        except OSError:  # noqa: PERF203
            C.warn(f"eski PLIP raporu silinemedi: {eski}")
    cmds = []
    if plip:
        cmds.append([plip, "-f", str(complex_pdb), "-x", "-o", str(outdir),
                     "--name", "report"])
    cmds.append([sys.executable, "-m", "plip.plipcmd", "-f", str(complex_pdb),
                 "-x", "-o", str(outdir), "--name", "report"])
    for cmd in cmds:
        try:
            C.run_cmd(cmd, timeout=1800)
        except Exception as exc:  # noqa: BLE001
            print(f"    [uyari] PLIP basarisiz ({tag}): {type(exc).__name__}: "
                  f"{str(exc)[:160]}")
            continue
        xmls = sorted(outdir.glob("*.xml"))
        if xmls:
            return xmls[0]
    return None


def _collect_interactions(sites: List[Any]) -> List[Dict[str, str]]:
    """Etkilesim listesi (tur + rezidu + zincir).

    Govde `poz_ciktilari.etkilesimleri_topla`'ya tasindi (A61/3a): ayni
    XML'den sitenin 3B dosyasi da uretiliyor ve iki ayristirici yazmak
    birinin sessizce eskimesi demekti.
    """
    return PC.etkilesimleri_topla(sites)


def parse_plip_xml(xml_path: Path, hetid: str = LIG_RESNAME) -> Dict[str, Any]:
    """
    PLIP XML raporunu ayrıştır.

    DÜZELTME: `het != hetid` filtresi, ligand HET kodu beklenenden farklı
    çıktığında TÜM bağlanma bölgelerini sessizce atıyor ve bomboş bir profil
    döndürüyordu (common.mol_to_hetatm_pdb'deki kolon kayması yüzünden PLIP
    'LIG' yerine 'IG' görüyordu; o hata düzeltildi). Artık hetid eşleşmesi
    hiçbir bölge bırakmazsa TÜM bölgelere düşülür ve durum UYARI ile bildirilir
    — hiçbir koşulda sessizce boş profil üretilmez.
    """
    root = ET.parse(xml_path).getroot()
    all_sites = list(root.iter("bindingsite"))
    matched = [bs for bs in all_sites
               if (bs.findtext("identifiers/hetid") or "").strip().upper()
               == hetid.upper()]
    used, fallback = matched, False
    if not matched and all_sites:
        found = sorted({(bs.findtext("identifiers/hetid") or "?").strip().upper()
                        for bs in all_sites})
        C.warn(f"{xml_path.parent.name}: PLIP raporunda '{hetid}' hetid'i yok "
               f"(bulunan: {found}); tum baglanma bolgeleri kullanilacak")
        used, fallback = all_sites, True
    inter = _collect_interactions(used)
    counts: Dict[str, int] = {}
    for it in inter:
        counts[it["type"]] = counts.get(it["type"], 0) + 1
    residues = sorted({it["residue"] for it in inter})
    hb = sorted({it["residue"] for it in inter if it["type"] == "H-bagi"})
    hp = sorted({it["residue"] for it in inter if it["type"] == "hidrofobik"})
    return {"interactions": inter, "counts": counts, "residues": residues,
            "hbond_residues": hb, "hydrophobic_residues": hp,
            "n_interactions": len(inter),
            "hetid_fallback": fallback, "n_bindingsites": len(used)}


def profile_prolif(pose_sdf: Path) -> Optional[pd.DataFrame]:
    """ProLIF alternatifi (engine=prolif|both). Başarısızsa None döner."""
    try:
        import MDAnalysis as mda
        import prolif as plf

        rec_h = config.DOCKING_DIR / "receptor_h.pdb"
        u = mda.Universe(str(rec_h))
        prot = plf.Molecule.from_mda(u.select_atoms("protein"), NoImplicit=False)
        ligs = list(plf.sdf_supplier(str(pose_sdf)))
        fp = plf.Fingerprint()
        fp.run_from_iterable(ligs, prot, progress=False)
        df = fp.to_dataframe()
        out = config.RESULTS_DIR / "prolif_fingerprint.csv"
        df.to_csv(out)
        print(f"    ProLIF parmak izi: {out}")
        return df
    except Exception as exc:  # noqa: BLE001
        print(f"    [uyari] ProLIF kullanilamadi: {type(exc).__name__}: {str(exc)[:200]}")
        return None


# ---------------------------------------------------------------------------
# 3. Kıyaslama + grafikler
# ---------------------------------------------------------------------------
def jaccard(a: Set[str], b: Set[str]) -> float:
    """Jaccard benzerliği. DÜZELTME: iki küme de boşken 0.0 dönüyordu, yani
    "profil çıkarılamadı" ile "hiç örtüşme yok" ayırt edilemiyordu; artık NaN."""
    if not a and not b:
        return float("nan")
    if not (a | b):
        return float("nan")
    return len(a & b) / len(a | b)


def kilit_rezidular() -> List[str]:
    """
    Kilit cep rezidüleri: hedefin literatür listesi ya da ko-kristal ligandın
    temas kabuğundan otomatik çıkarılmış liste. config.KEY_POCKET_RESIDUES
    artık her hedefte dolu DEĞİL (yalnızca EGFR'de literatür listesi var).
    """
    return config.kilit_rezidular()


def key_coverage(residues: Set[str]) -> Tuple[int, List[str]]:
    hits = [r for r in kilit_rezidular() if r in residues]
    return len(hits), hits


def plot_gnina_vs_vina(df: pd.DataFrame) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sub = df.dropna(subset=["vina_affinity", "gnina_CNNaffinity"])
    if sub.empty:
        # DÜZELTME: sessizce return ediliyordu -> not defteri hucresi
        # FileNotFoundError veriyordu. Artik sebebini yazan figur uretilir.
        C.save_placeholder_fig(
            "05_gnina_vs_vina.png",
            "GNINA CNN skorlari yok (gnina kurulamadi veya --skip-gnina).\n"
            "Asama 6 konsensusu GNINA bilesenleri olmadan calisir.")
        return
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, ycol, ylab in ((axes[0], "gnina_CNNaffinity", "GNINA CNNaffinity (pK)"),
                           (axes[1], "gnina_CNNscore", "GNINA CNNscore (poz kalitesi)")):
        s = df.dropna(subset=["vina_affinity", ycol])
        ax.scatter(s["vina_affinity"], s[ycol], s=26, alpha=0.7,
                   color="#1f4e79", edgecolor="none")
        ctrl = s[s["ligand_id"] == config.kontrol_adi()]
        if not ctrl.empty:
            ax.scatter(ctrl["vina_affinity"], ctrl[ycol], s=120, marker="*",
                       color="crimson", label=config.kontrol_adi())
            ax.legend()
        ax.set_xlabel("Vina afinitesi (kcal/mol)")
        ax.set_ylabel(ylab)
        if len(s) > 2:
            r = np.corrcoef(s["vina_affinity"], s[ycol])[0, 1]
            ax.set_title(f"Pearson r = {r:.3f}  (n={len(s)})")
    fig.suptitle("Vina fiziksel skoru ve GNINA CNN yeniden skorlaması")
    fig.tight_layout()
    C.save_fig(fig, "05_gnina_vs_vina.png")


def plot_interaction_heatmap(profiles: Dict[str, Dict[str, Any]],
                             max_ligands: int = 20) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(profiles)[:max_ligands]
    residues: List[str] = []
    for n in names:
        for r in profiles[n]["residues"]:
            if r not in residues:
                residues.append(r)
    kilit = kilit_rezidular()
    order = [r for r in kilit if r in residues]
    order += [r for r in residues if r not in order]
    if not names or not order:
        # DÜZELTME: sessiz return -> not defterinde FileNotFoundError
        C.save_placeholder_fig(
            "05_interaction_heatmap.png",
            "Etkilesim profili cikarilamadi.\n"
            "PLIP kurulumunu kontrol et: pip install plip && which obabel\n"
            "(alternatif: python src/05_rescoring.py --engine prolif)")
        return
    mat = np.zeros((len(names), len(order)))
    for i, n in enumerate(names):
        hb = set(profiles[n]["hbond_residues"])
        hp = set(profiles[n]["hydrophobic_residues"])
        allr = set(profiles[n]["residues"])
        for j, r in enumerate(order):
            mat[i, j] = 3 if r in hb else (2 if r in hp else (1 if r in allr else 0))
    fig, ax = plt.subplots(figsize=(max(7, 0.42 * len(order)), max(4, 0.35 * len(names))))
    im = ax.imshow(mat, aspect="auto", cmap="YlGnBu", vmin=0, vmax=3)
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels(order, rotation=90, fontsize=7)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=7)
    for j, r in enumerate(order):
        if r in kilit:
            ax.get_xticklabels()[j].set_color("crimson")
    cbar = fig.colorbar(im, ax=ax, ticks=[0, 1, 2, 3])
    cbar.ax.set_yticklabels(["yok", "diğer", "hidrofobik", "H-bağı"], fontsize=7)
    ax.set_title(f"{config.HEDEF.ad} cebi etkileşim profilleri "
                 "(kırmızı eksen etiketi = kilit rezidü)")
    fig.tight_layout()
    C.save_fig(fig, "05_interaction_heatmap.png")


# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 5: GNINA yeniden skorlama + etkilesim")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--engine", choices=["plip", "prolif", "both"],
                    default=config.INTERACTION_ENGINE)
    ap.add_argument("--top-interactions", type=int, default=20,
                    help="kac en iyi poz icin etkilesim analizi yapilsin")
    ap.add_argument("--no-gpu", action="store_true")
    ap.add_argument("--skip-gnina", action="store_true")
    # A70 — EK KOSUM KIPI. Ek kosum (GPU'lu ikinci kosum) yalnizca CNN
    # yeniden skorlamasi icin kosuyor: PLIP etkilesim analizi ANA KOSUMDA
    # zaten yapildi ve ciktisi (results/interaction_profiles.csv,
    # docking/interactions.json) devam paketinde geliyor. OLCULDU: paketin
    # tasidiklari `devam_paketi.TUM_KLASORLER` -- results, figures, site,
    # logs, interim, docking; disarida kalan yalnizca PLIP'in 19 MB'lik
    # ham ciktisi ile 10 MB'lik birlesikler, ki bu kip onlara dokunmuyor.
    # Bu yuzden PLIP yeniden kosturulmuyor: ayni isi ikinci kez yapmak
    # GPU oturumunun dakikalarini harcar ve SONUCU DEGISTIRMEZ.
    ap.add_argument("--yalniz-gnina", action="store_true",
                    help="Yalnizca GNINA CNN yeniden skorlamasi kossun; "
                         "etkilesim analizi ANA KOSUMDAN oldugu gibi "
                         "korunsun (ek kosum kipi, A70)")
    ap.add_argument("--chunk-size", type=int, default=config.GNINA_PARCA,
                    help="GNINA kac pozluk parcalar halinde kossun. Parca ayni "
                         "zamanda ARA KAYIT birimi: oturum kapanirsa en fazla "
                         "bir parca kadar is yinelenir (sonucu degistirmez).")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    # Modül düzeyindeki alt klasörleri --hedef'e göre yeniden bağla.
    global GNINA_DIR, CPLX_DIR, PLIP_DIR
    GNINA_DIR = config.DOCKING_DIR / "gnina"
    CPLX_DIR = config.DOCKING_DIR / "complexes"
    PLIP_DIR = config.DOCKING_DIR / "plip"
    config.ensure_dirs()
    C.set_seeds()
    C.get_logger(STAGE)
    C.banner("ASAMA 5 | GNINA CNN YENIDEN SKORLAMA VE ETKILESIM ANALIZI")
    print(f"  Hedef : {C.hedef_satiri()}")
    kilit = kilit_rezidular()
    print(f"  Kilit rezidu: {len(kilit)} ({config.kilit_rezidu_kaynagi()})")
    if not kilit:
        C.warn("kilit rezidu listesi BOS: kilit rezidu kapsami hesaplanamaz. "
               "Once asama 4 kosmali (ko-kristal ligandin temas kabugunu o "
               "cikariyor) ya da hedef tanimina kilit_rezidu yazilmali.")

    # Iki bayrak birlikte anlamsiz: biri "GNINA kosmasin", oteki "YALNIZ
    # GNINA kossun" diyor. Sessizce birini kazandirmak yerine reddediliyor.
    if args.yalniz_gnina and args.skip_gnina:
        raise SystemExit("--yalniz-gnina ile --skip-gnina birlikte "
                         "verilemez: biri 'GNINA kosmasin', oteki 'yalniz "
                         "GNINA kossun' demek.")

    dock_csv = config.RESULTS_DIR / "docking_results.csv"
    pose_sdf = config.DOCKING_DIR / "docking_poses_best.sdf"
    for p in (dock_csv, pose_sdf):
        if not p.exists():
            raise FileNotFoundError(f"{p} yok. Once 'python src/04_docking.py' calistir.")
    dock = pd.read_csv(dock_csv)
    C.check("docking sonucu", len(dock))

    # ---- 1) GNINA
    # GNINA'SIZ MOD: config.GNINA_ETKIN (GBM_GNINA=0 / --gnina-yok) kapaliysa
    # CNN yeniden skorlama hic denenmez. DIKKAT: bu asamanin TAMAMI atlanmaz —
    # PLIP etkilesim analizi SALT CPU'dur ve calismaya devam eder. GPU'suz bir
    # makinede en degerli kisim zaten o: anahtar cep kalintilariyla temas
    # haritasi. rescoring_results.csv yine yazilir, yalnizca CNN kolonlari bos
    # kalir ve AŞAMA 6 onlari otomatik disarida birakir.
    gnina_df = pd.DataFrame(columns=["ligand_id"])
    gnina_ok = False
    gnina_atlandi_sebep = ""
    if args.skip_gnina:
        gnina_atlandi_sebep = "--skip-gnina"
    elif not config.GNINA_ETKIN:
        gnina_atlandi_sebep = "GNINA'siz mod (GBM_GNINA=0 / --gnina-yok)"
    if gnina_atlandi_sebep:
        C.step("1) GNINA CNN yeniden skorlama — ATLANDI")
        print(f"    sebep: {gnina_atlandi_sebep}")
        print("    etkilesim analizi (PLIP, salt CPU) YINE KOSACAK")
    if not gnina_atlandi_sebep:
        C.step("1) GNINA CNN yeniden skorlama")
        try:
            gnina_df = gnina_rescore(
                pose_sdf, chunk_size=args.chunk_size,
                use_gpu=config.GNINA_USE_GPU and not args.no_gpu)
            gnina_ok = bool(gnina_df["gnina_CNNscore"].notna().any())
            C.check("CNNscore hesaplanan poz",
                    int(gnina_df["gnina_CNNscore"].notna().sum()), ok=gnina_ok)
            if gnina_ok:
                C.check("CNNscore ort / maks",
                        f"{gnina_df['gnina_CNNscore'].mean():.3f} / "
                        f"{gnina_df['gnina_CNNscore'].max():.3f}")
                C.check("CNNaffinity ort / maks",
                        f"{gnina_df['gnina_CNNaffinity'].mean():.3f} / "
                        f"{gnina_df['gnina_CNNaffinity'].max():.3f}")
        except Exception as exc:  # noqa: BLE001
            print(f"    [UYARI] GNINA yeniden skorlama yapilamadi: {exc}")
            print("    -> AŞAMA 6 konsensusu GNINA kolonlari olmadan calisacak.")
    else:
        print("    (gnina atlandi)")

    merged = dock.merge(gnina_df, on="ligand_id", how="left") if not gnina_df.empty else dock.copy()
    for col in ("gnina_CNNscore", "gnina_CNNaffinity", "gnina_CNNvariance",
                "gnina_minimizedAffinity"):
        if col not in merged:
            merged[col] = np.nan
    if gnina_ok:
        merged["gnina_rank"] = merged["gnina_CNNaffinity"].rank(ascending=False,
                                                                 na_option="bottom")
    out_csv = config.RESULTS_DIR / "rescoring_results.csv"
    merged.to_csv(out_csv, index=False)
    C.check("yeniden skorlama cikti", out_csv.name)

    # ---- 2) Etkileşim analizi
    lig_resname = (config.hedef_cozum().get("ligand_resname")
                   or config.LIGAND_RESNAME or "LIG")
    kristal_ref_adi = f"{lig_resname}_kristal_referans"
    if args.yalniz_gnina:
        # EK KOSUM: etkilesim analizi ATLANIYOR ve ANA KOSUMUN ciktisina
        # DOKUNULMUYOR. "Atlandi" ile "yapilmadi" ayni sey degil: burada
        # yapildi, sadece bu kosumda degil. Ozete de oyle yaziliyor.
        C.step("2) Etkilesim analizi — BU KOSUMDA KOSMADI (--yalniz-gnina)")
        print("    Etkilesim analizi ANA KOSUMDA yapildi; ciktisi devam "
              "paketinden geldi ve DEGISTIRILMEDI.")
        _eski_prof = config.RESULTS_DIR / "interaction_profiles.csv"
        _var = _eski_prof.is_file()
        C.check("ana kosumun etkilesim tablosu", _eski_prof.name if _var
                else "YOK -- sayfa etkilesim bolumunu bos gosterecek",
                ok=_var)
        if not _var:
            C.warn("Ana kosumun etkilesim tablosu bu agacta YOK. Ek kosum "
                   "yine de gecerli (CNN skorlari hesaplanir) ama sonuc "
                   "sayfasinda etkilesim bolumu bos kalir; sebebi budur, "
                   "'etkilesim bulunamadi' demek DEGILDIR.")
        # Eski tablodaki etkilesim kolonlari KORUNUYOR: asama 6'nin
        # konsensusu onlari kullanmiyor ama asama 7'nin sayfasi
        # gosteriyor; silinseydi ek kosum sonrasi sayfa, ana kosumda
        # OLCULEN etkilesimleri yitirirdi.
        _onceki = config.RESULTS_DIR / "rescoring_results.csv"
        if _onceki.is_file():
            try:
                _o = pd.read_csv(_onceki)
                _tasi = [c for c in _o.columns
                         if c.startswith("jaccard_vs_")
                         or c in ("n_hbond", "n_hydrophobic",
                                  "key_residue_hits", "key_residue_fraction")]
                _tasi = [c for c in _tasi if c not in merged.columns]
                if _tasi:
                    merged = merged.merge(
                        _o[["ligand_id"] + _tasi], on="ligand_id", how="left")
                    C.check("ana kosumdan tasinan etkilesim kolonu",
                            ", ".join(_tasi))
            except (OSError, ValueError, KeyError) as _exc:
                C.warn(f"Onceki yeniden skorlama tablosu okunamadi ({_exc}); "
                       "etkilesim kolonlari bu kosumda tasinmadi.")
        merged.to_csv(out_csv, index=False)
        C.step("3) Grafikler")
        plot_gnina_vs_vina(merged)
        C.write_summary(STAGE, {
            "gnina_used": bool(gnina_ok),
            "gnina_skipped_reason": gnina_atlandi_sebep or None,
            "gnina_binary": ("ATLANDI" if gnina_atlandi_sebep
                             else str(gnina_available() or "YOK")),
            "gnina_cnn_scoring": config.GNINA_CNN_SCORING,
            # A83 (26 Aralik 2026): GNINA'nin SURUMU. Kunyede yalnizca yol
            # vardi; ayni yolda baska bir surum durabilir. Surumu, araci
            # gercekten kullanan asama yaziyor (bkz. common.arac_surumu).
            "gnina_surum": (C.arac_surumu("gnina") if gnina_ok
                            else "KOSMADI"),
            "n_rescored": int(merged["gnina_CNNscore"].notna().sum()),
            "cnn_score_mean": (None if not gnina_ok
                               else float(merged["gnina_CNNscore"].mean())),
            "cnn_affinity_max": (None if not gnina_ok
                                 else float(merged["gnina_CNNaffinity"].max())),
            # Bu kosumda etkilesim analizi KOSMADI; sayi uydurulmuyor.
            "interaction_engine": "KOSMADI (--yalniz-gnina)",
            "n_profiles": None,
            "etkilesim_onceki_kosumdan": bool(_var),
            "yalniz_gnina": True,
            "reference_profiles": [],
            "hedef": config.HEDEF.anahtar,
            "crystal_ligand": lig_resname,
            "control_name": config.kontrol_adi(),
            "key_pocket_residues": kilit,
            "key_pocket_source": config.kilit_rezidu_kaynagi(),
            "outputs": {"rescoring": str(out_csv)},
        })
        C.banner("ASAMA 5 TAMAM (yalniz GNINA) — siradaki: "
                 "python src/06_consensus_ranking.py")
        return
    C.step(f"2) Etkilesim analizi (referans: {config.PDB_ID} kristal "
           f"{lig_resname} + dock edilmis kontrol)")
    from rdkit import Chem

    profiles: Dict[str, Dict[str, Any]] = {}
    use_plip = args.engine in ("plip", "both")

    # referans A: kristal poz
    crystal_sdf = config.DOCKING_DIR / f"ligand_{lig_resname}_crystal.sdf"
    ref_crystal: Optional[Dict[str, Any]] = None
    if use_plip and crystal_sdf.exists():
        cm = next((m for m in Chem.SDMolSupplier(str(crystal_sdf), removeHs=False,
                                                 sanitize=False) if m is not None), None)
        if cm is not None:
            cpx = build_complex(cm, CPLX_DIR / f"{lig_resname}_crystal_complex.pdb")
            xml = run_plip(cpx, f"{lig_resname}_crystal")
            if xml:
                ref_crystal = parse_plip_xml(xml)
                profiles[kristal_ref_adi] = ref_crystal
                n_key, hits = key_coverage(set(ref_crystal["residues"]))
                C.check(f"kristal {lig_resname} toplam etkilesim",
                        ref_crystal["n_interactions"])
                C.check(f"kristal {lig_resname} H-bagi rezidusu",
                        ", ".join(ref_crystal["hbond_residues"]) or "-")
                C.check(f"kristal {lig_resname} kilit rezidu kapsami",
                        f"{n_key}/{len(kilit)}")

    # analiz edilecek pozlar: en iyi N (GNINA varsa CNNaffinity'ye göre) + kontrol
    rank_col = "gnina_CNNaffinity" if gnina_ok else "vina_affinity"
    asc = not gnina_ok
    cand = merged[merged["status"] == "ok"] if "status" in merged else merged
    top = cand.sort_values(rank_col, ascending=asc).head(
        config.SMOKE["top_n"] if args.smoke else args.top_interactions)
    kontrol_ad = config.kontrol_adi()
    ids = list(dict.fromkeys(top["ligand_id"].tolist() + [kontrol_ad]))
    C.check("etkilesim analizi yapilacak poz", len(ids))
    C.check("siralama kolonu", rank_col)

    pose_map: Dict[str, Any] = {}
    for m in Chem.SDMolSupplier(str(pose_sdf), removeHs=False, sanitize=False):
        if m is None:
            continue
        key = m.GetProp("ligand_id") if m.HasProp("ligand_id") else m.GetProp("_Name")
        pose_map[key] = m

    if use_plip:
        # ARA KAYIT (A38 madde 12-a). PLIP her ligand icin ayri kosuyor ve
        # her kosu dakikalar surebiliyor. Cikarilan profil ligand ligand
        # diske yaziliyor: oturum kapanirsa yeniden baslatan kosu, daha once
        # cozulmus ligandlari TEKRAR cozmuyor. Damgaya poz dosyasinin ozeti
        # giriyor — pozlar degisirse eski profiller yok sayilir.
        plip_gunluk = KK.Gunluk("plip", KK.ozet("plip", KK.dosya_ozeti(pose_sdf),
                                                str(config.PDB_ID)))
        hazir_profil = 0
        for lid in ids:
            mol = pose_map.get(lid)
            if mol is None:
                continue
            kayitli = plip_gunluk.oku(C.guvenli_ad(lid))
            if kayitli:
                profiles[str(lid)] = kayitli[0]
                hazir_profil += 1
                continue
            # DÜZELTME: burada `[:60]` kirpmasi vardi ve ozet eklenmiyordu.
            # Temizlenmis hali ayni olan iki CMNPD kimligi tek bir
            # plip/<tag>/ klasorunu paylasiyor, raporlar birbirinin uzerine
            # yaziliyordu. AŞAMA 4 ayni hatayi coktan duzeltmisti; artik iki
            # asama da common.guvenli_ad() kullaniyor.
            safe = C.guvenli_ad(lid)
            cpx = build_complex(mol, CPLX_DIR / f"{safe}_complex.pdb")
            xml = run_plip(cpx, safe)
            if xml is None:
                continue
            prof = parse_plip_xml(xml)
            profiles[str(lid)] = prof
            plip_gunluk.yaz(safe, [prof])
        if hazir_profil:
            C.check("onceki oturumdan hazir gelen etkilesim profili",
                    f"{hazir_profil}/{len(ids)} (PLIP yeniden kosmadi)")

    # A61/3a: sitenin 3B goruntuleyicisi icin KUCUK etkilesim dosyasi.
    # PLIP'in kendi ciktisi gercek bir kosumda 19 MB (her ligand icin tam
    # XML + protonlanmis kompleks) ve pakete giremez; bu dosya yalnizca
    # cizgiyi cizmeye yeteni tasiyor. Etkilesimler EN IYI POZ icin
    # cikarildi ve dosya bunu kendi icinde yaziyor.
    # Esleme: PLIP klasoru -> ligand kimligi. Klasor adlari
    # `C.guvenli_ad()` ile uretiliyor; sayfa tablodaki KIMLIKLE arayacak.
    _adlar = {C.guvenli_ad(k): k for k in profiles}
    etk = PC.etkilesimleri_yaz(PLIP_DIR, config.DOCKING_DIR / PC.ETKILESIM_ADI,
                               hetid=LIG_RESNAME, poz_no=1, adlar=_adlar)
    C.check("site icin etkilesim dosyasi",
            f"{etk['ligand']} ligand, {etk['etkilesim']} etkilesim"
            + (f", {etk['okunamayan']} rapor okunamadi" if etk["okunamayan"] else ""),
            ok=etk["ligand"] > 0)

    if args.engine in ("prolif", "both"):
        C.step("2b) ProLIF parmak izi (alternatif motor)")
        profile_prolif(pose_sdf)

    # ---- 3) Kıyaslama tablosu
    C.step("3) Referans profillerle kiyaslama (kristal ligand + kontrol)")
    ref_names = [n for n in (kristal_ref_adi, kontrol_ad) if n in profiles]
    ref_sets = {n: set(profiles[n]["residues"]) for n in ref_names}
    rows: List[Dict[str, Any]] = []
    for lid, prof in profiles.items():
        res = set(prof["residues"])
        n_key, hits = key_coverage(res)
        row = {
            "ligand_id": lid,
            "n_interactions": prof["n_interactions"],
            "n_hbond": prof["counts"].get("H-bagi", 0),
            "n_hydrophobic": prof["counts"].get("hidrofobik", 0),
            "n_pi_stack": prof["counts"].get("pi_yigilma", 0),
            "n_salt_bridge": prof["counts"].get("tuz_koprusu", 0),
            "n_halogen": prof["counts"].get("halojen", 0),
            "hbond_residues": "; ".join(prof["hbond_residues"]),
            "hydrophobic_residues": "; ".join(prof["hydrophobic_residues"]),
            "all_residues": "; ".join(prof["residues"]),
            "key_residue_hits": n_key,
            "key_residues_matched": "; ".join(hits),
            # DÜZELTME: payda sabit 11 (EGFR literatur listesi) olarak
            # yaziliydi; liste hedefe gore degistigi icin artik gercek
            # uzunluk kullaniliyor. Liste bossa oran NaN — 0 degil, cunku
            # "hic kilit rezidu tutmadi" ile "kilit rezidu bilinmiyor" ayni
            # sey degil.
            "key_residue_fraction": (round(n_key / len(kilit), 3) if kilit
                                     else float("nan")),
        }
        # Hedefe özgü imza H-bağları (EGFR'de MET769 / THR830). Kolon adı
        # rezidüyü içerir: hangi hedefte neye bakıldığı tablodan okunabilir.
        for imza in config.HEDEF.imza_hbond:
            row[f"hbond_{imza}"] = int(any(r.startswith(imza)
                                           for r in prof["hbond_residues"]))
        for rn, rs in ref_sets.items():
            row[f"jaccard_vs_{rn}"] = round(jaccard(res, rs), 3)
            row[f"shared_with_{rn}"] = "; ".join(sorted(res & rs))
        rows.append(row)

    prof_df = pd.DataFrame(rows)
    if not prof_df.empty:
        prof_path = config.RESULTS_DIR / "interaction_profiles.csv"
        prof_df.to_csv(prof_path, index=False)
        C.check("etkilesim profili cikarilan ligand", len(prof_df), ok=len(prof_df) > 0)
        main_ref = ref_names[0] if ref_names else None
        if main_ref:
            jc = f"jaccard_vs_{main_ref}"
            sub = prof_df[prof_df["ligand_id"] != main_ref]
            if not sub.empty:
                C.check(f"referans profil", main_ref)
                C.check("Jaccard medyan / maks",
                        f"{sub[jc].median():.3f} / {sub[jc].max():.3f}")
                best = sub.loc[sub[jc].idxmax()]
                C.check("en benzer etkilesim profili",
                        f"{best['ligand_id']} (J={best[jc]:.3f}, "
                        f"kilit rezidu {int(best['key_residue_hits'])}"
                        f"/{len(kilit)})")
                for imza in config.HEDEF.imza_hbond:
                    kolon = f"hbond_{imza}"
                    if kolon in sub:
                        C.check(f"{imza} H-bagi kuran ligand",
                                int(sub[kolon].sum()))
        C.check("profil dosyasi", prof_path.name)
        # konsensus icin birlestir
        merged = merged.merge(
            prof_df[["ligand_id", "n_hbond", "n_hydrophobic", "key_residue_hits",
                     "key_residue_fraction"]
                    + [c for c in prof_df.columns if c.startswith("jaccard_vs_")]],
            on="ligand_id", how="left")
        merged.to_csv(out_csv, index=False)
        prof_df.to_csv(config.RESULTS_DIR / "interaction_comparison.csv", index=False)
    else:
        C.warn("Hic etkilesim profili cikarilamadi (PLIP kurulumunu kontrol et).")
        # DÜZELTME: dosya hic yazilmadigi icin not defteri hucresi (0.20)
        # patliyordu. Artik bos ama gecerli bir tablo yazilir.
        empty = pd.DataFrame(columns=[
            "ligand_id", "n_interactions", "n_hbond", "n_hydrophobic",
            "key_residue_hits", "key_residue_fraction", "hbond_residues"]
            + [f"hbond_{i}" for i in config.HEDEF.imza_hbond])
        empty.to_csv(config.RESULTS_DIR / "interaction_profiles.csv", index=False)
        empty.to_csv(config.RESULTS_DIR / "interaction_comparison.csv", index=False)

    C.step("4) Grafikler")
    plot_gnina_vs_vina(merged)
    plot_interaction_heatmap(profiles, max_ligands=args.top_interactions + 2)

    C.write_summary(STAGE, {
        "gnina_used": bool(gnina_ok),
        # AŞAMA 7 (yayin) bu alani okuyup raporda sebebi aynen yaziyor.
        "gnina_skipped_reason": gnina_atlandi_sebep or None,
        "gnina_binary": ("ATLANDI" if gnina_atlandi_sebep
                         else str(gnina_available() or "YOK")),
        "gnina_cnn_scoring": config.GNINA_CNN_SCORING,
        # A83 (26 Aralik 2026): GNINA'nin SURUMU. Kunyede yalnizca yol
        # vardi; ayni yolda baska bir surum durabilir. Surumu, araci
        # gercekten kullanan asama yaziyor (bkz. common.arac_surumu).
        "gnina_surum": (C.arac_surumu("gnina") if gnina_ok else "KOSMADI"),
        "n_rescored": int(merged["gnina_CNNscore"].notna().sum()),
        "cnn_score_mean": None if not gnina_ok else float(merged["gnina_CNNscore"].mean()),
        "cnn_affinity_max": None if not gnina_ok else float(merged["gnina_CNNaffinity"].max()),
        "interaction_engine": args.engine,
        "n_profiles": int(len(profiles)),
        "reference_profiles": ref_names,
        "hedef": config.HEDEF.anahtar,
        "crystal_ligand": lig_resname,
        "control_name": kontrol_ad,
        "key_pocket_residues": kilit,
        "key_pocket_source": config.kilit_rezidu_kaynagi(),
        "outputs": {"rescoring": str(out_csv),
                    "profiles": str(config.RESULTS_DIR / 'interaction_profiles.csv')},
    })
    C.banner("ASAMA 5 TAMAM — siradaki: python src/06_consensus_ranking.py")


if __name__ == "__main__":
    main()
