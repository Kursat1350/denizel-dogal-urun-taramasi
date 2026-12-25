#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YAN HEDEFE DOĞRUDAN YERLEŞTİRME — A21(a) / A71 (25 Aralık 2026).

NİÇİN VAR
─────────
Bugüne dek "yan hedef taraması" dediğimiz şey ölçüm değildi:
`capraz_hedef.yan_hedef_isaretle`, **başka hedeflerin tamamlanmış
koşumlarının** sonuç tablolarını ligand kimliğinden birleştiriyordu. Bir
adayın o tabloda bulunması için, o yan hedefin kendi elemesinden geçmiş,
kendi ML sıralamasında üst dilime girmiş ve o hedefe yerleştirilmiş olması
gerekiyordu — yani tesadüfe kalıyordu.

ÖLÇÜLDÜ (25 Aralık 2026): tek hedefli bir çalışma ağacında (Colab
işçisinin kurduğunun aynısı) EGFR'nin bitmiş sonuçlarıyla yan hedefler
açıkken koşturulduğunda `ache` ve `maob` **"koşum yok" diye atlandı**,
21 adayın **21'i** "hiç ölçülmedi" çıktı, işaretlenen aday 0. Yani
kullanıcı yan hedef seçse bile Colab yolunda hiçbir şey ölçülmüyordu.

Bu betik o eksiği kapatıyor: adayları yan hedeflere **gerçekten
yerleştiriyor** (AutoDock Vina, işlemci; GPU gerekmez).

NASIL — AŞAMA 4 YENİDEN YAZILMIYOR
───────────────────────────────────
Yerleştirmeyi `src/04_docking.py` yapıyor ve o dosyada reseptör indirme,
temizleme, kutu hesabı, **redocking doğrulaması** (A50: kristal ligandı
RMSD < 2 Å ile geri üretemeyen hedef kullanılmaz), önbellek, maliyet
raporu ve poz dışa aktarımı zaten var. İkinci bir kopya yazsaydık biri
düzeltilip öteki unutulurdu — bu projede tam bu kusur birkaç kez ölçüldü
(A48'in dersi). Bu yüzden burada yapılan şey şu:

  1. Ana hedefin yerleştirilmiş adayları okunuyor
     (`results/docking_results.csv`; kontrol satırı ayıklanıyor).
  2. Her yan hedef için o adaylar, yan hedefin kendi çalışma ağacına
     `interim/dl_selected_candidates.csv` olarak yazılıyor — aşama 4'ün
     okuduğu dosya bu.
  3. `04_docking.py --hedef <yan>` **olduğu gibi** çağrılıyor.
  4. Çıkan tablodan ana ağaca `results/yan_hedef_docking_<yan>.csv`
     yazılıyor: `ligand_id`, `vina_affinity`, `ref_delta`.

ÖLÇÜ ÇUBUĞU AYNI KOŞUMDAN
──────────────────────────
`ref_delta` = adayın afinitesi − **o yan hedefin kendi kontrol ilacının**
afinitesi. Kontrolü aşama 4 zaten yerleştiriyor (`config.kontrol_smiles()`,
tabloda `<Ad>_control` satırı), yani ölçü çubuğu adaylarla **aynı
koşumdan, aynı kutuda, aynı exhaustiveness ile** çıkıyor. Başka bir
koşumdan alınmış bir referansla kıyaslamak, reseptörler arası cep
kaymasını adayın hanesine yazardı.

Kontrol satırı yoksa `ref_delta` ÜRETİLMİYOR ve sebebi özete yazılıyor:
uydurma bir eşikle "temiz" demek, hiç bakmamaktan kötüdür.

NE YAPMIYOR
───────────
* Yan hedef için ADMET/BBB süzgeci ya da ML sıralaması koşmuyor: adaylar
  zaten ana hedefin süzgecinden geçti, ikinci bir eleme onları seyreltirdi.
* Yan hedefin konsensüs sıralamasını kurmuyor: yan hedef bir **etiket**
  kaynağı, bir sıralama değil (A71 madde 4).
* GPU istemiyor.

Kullanım:
    python src/yan_hedef_kosumu.py --yan ache,maob
    python src/yan_hedef_kosumu.py --yan ache --limit 5
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import config                       # noqa: E402
import common as C                  # noqa: E402

STAGE = "yan_hedef_kosumu"

# Ana ağaca yazılan tablonun adı. TEK KAYNAK: `capraz_hedef` de bunu
# kullanıyor, iki yerde ayrı yazılsaydı biri değişince öteki eskirdi.
TABLO_ONEKI = "yan_hedef_docking_"

# Aşama 4'ün okuduğu dosya. Buraya adayları yazıyoruz.
ASAMA4_GIRDISI = "interim/dl_selected_candidates.csv"

# Kontrol satırının adı bu son eki taşıyor (aşama 4'ün kendi biçimi).
KONTROL_SON_EKI = "_control"


def tablo_adi(yan: str) -> str:
    return f"{TABLO_ONEKI}{yan}.csv"


def _adaylari_oku(kok: Path, hedef: str) -> pd.DataFrame:
    """Ana hedefin YERLEŞTİRİLMİŞ adayları (kontrol satırı ayıklanmış).

    Niçin `docking_results.csv`, `consensus_ranking.csv` değil: yan hedefe
    yerleştirilecek şey, ana hedefte yerleştirilmiş olan moleküllerin ta
    kendisi olmalı. Konsensüs tablosu da aynı kümeyi taşır, ama aşama 6
    koşmamışsa yoktur; bu betik aşama 6'dan ÖNCE de koşabilmeli.
    """
    yol = Path(kok) / hedef / "results" / "docking_results.csv"
    if not yol.is_file():
        raise FileNotFoundError(
            f"Ana hedefin yerlestirme tablosu yok: {yol}. Once asama 4 kossun "
            "(yan hedefe yerlestirilecek molekuller oradan geliyor).")
    df = pd.read_csv(yol)
    for k in ("ligand_id", "smiles"):
        if k not in df.columns:
            raise ValueError(f"{yol} icinde '{k}' kolonu yok.")
    df["ligand_id"] = df["ligand_id"].astype(str)
    # Kontrol bir aday degil, olcu cubugudur: yan hedefe ADAY olarak
    # gitmez. Yan hedefin KENDI kontrolunu asama 4 kendisi ekliyor.
    df = df[~df["ligand_id"].str.endswith(KONTROL_SON_EKI)]
    # Yerlestirilememis molekul yan hedefe de gonderilmez: Vina'nin
    # okuyamadigi bir girdiyi ikinci kez denemek bos is.
    if "status" in df.columns:
        df = df[df["status"].astype(str).str.lower().isin(("ok", "cached"))]
    return df[["ligand_id", "smiles"]].drop_duplicates("ligand_id"
                                                       ).reset_index(drop=True)


def _girdiyi_yaz(adaylar: pd.DataFrame, kok: Path, yan: str) -> Path:
    """Adayları yan hedefin ağacına aşama 4'ün beklediği adla yaz."""
    yol = Path(kok) / yan / ASAMA4_GIRDISI
    yol.parent.mkdir(parents=True, exist_ok=True)
    d = adaylar.copy()
    # Asama 4 `cmnpd_id` de kabul ediyor; ikisini de yaziyoruz ki hangi
    # kolonu okursa okusun ayni kumeyi bulsun.
    d["cmnpd_id"] = d["ligand_id"]
    d.to_csv(yol, index=False)
    return yol


def _asama4_kostur(kaynak: Path, yan: str, kok: Path, exh: Optional[int],
                   limit: Optional[int], ek: List[str]) -> int:
    """`04_docking.py --hedef <yan>` — olduğu gibi, alt süreç olarak.

    Alt süreç, çünkü aşama 4 modül düzeyinde `config`'in dizinlerine
    bağlanıyor ve `--hedef` onları yeniden bağlıyor. Aynı Python
    sürecinde iki hedefi sırayla koşturmak, ikinci hedefin pozlarını
    birincinin klasörüne yazma riskini taşırdı.
    """
    komut = [sys.executable, "-u", str(kaynak / "src" / "04_docking.py"),
             "--hedef", yan]
    if exh:
        komut += ["--exhaustiveness", str(int(exh))]
    if limit:
        komut += ["--limit", str(int(limit))]
    komut += ek
    print(f"    >> {' '.join(komut)}", flush=True)
    return subprocess.run(komut, cwd=str(kaynak)).returncode


def _tabloyu_kur(kok: Path, ana: str, yan: str) -> Dict[str, Any]:
    """Yan hedefin yerleştirme sonucundan ana ağaca etiket tablosu yaz."""
    kaynak = Path(kok) / yan / "results" / "docking_results.csv"
    bilgi: Dict[str, Any] = {"yan": yan, "tablo": None, "n_aday": 0,
                             "ref_delta_var": False, "sebep": None}
    if not kaynak.is_file():
        bilgi["sebep"] = f"yan hedefin yerlestirme tablosu olusmadi ({kaynak})"
        return bilgi
    df = pd.read_csv(kaynak)
    if "ligand_id" not in df.columns or "vina_affinity" not in df.columns:
        bilgi["sebep"] = "yan hedefin tablosunda ligand_id/vina_affinity yok"
        return bilgi
    df["ligand_id"] = df["ligand_id"].astype(str)
    kontrol = df[df["ligand_id"].str.endswith(KONTROL_SON_EKI)]
    adaylar = df[~df["ligand_id"].str.endswith(KONTROL_SON_EKI)].copy()
    bilgi["n_aday"] = int(len(adaylar))

    # ÖLÇÜ ÇUBUĞU: yan hedefin KENDİ kontrolü, AYNI koşumdan.
    ref = None
    if not kontrol.empty:
        try:
            _r = float(kontrol["vina_affinity"].iloc[0])
            if _r == _r:                      # NaN degil
                ref = _r
                bilgi["kontrol"] = str(kontrol["ligand_id"].iloc[0])
                bilgi["ref_vina"] = round(_r, 3)
        except (TypeError, ValueError):
            ref = None
    if ref is None:
        # UYDURMA ESIK YOK. `ref_delta` kolonu HIC yazilmiyor; boylece
        # `yan_hedef_isaretle` bu hedefi "referans esigi yok" diye ATLAR
        # ve sebebini yazar -- "temiz" demez.
        bilgi["sebep"] = ("yan hedefin kontrol ilaci yerlesmedi; esik "
                          "URETILMEDI (uydurma esikle 'temiz' demek, "
                          "bakmamaktan kotudur)")
    else:
        adaylar["ref_vina"] = ref
        adaylar["ref_delta"] = (adaylar["vina_affinity"].astype(float)
                                - ref).round(3)
        bilgi["ref_delta_var"] = True
        bilgi["n_referanstan_iyi"] = int((adaylar["ref_delta"] < 0).sum())

    kolonlar = [c for c in ("ligand_id", "vina_affinity", "ref_vina",
                            "ref_delta", "status") if c in adaylar.columns]
    hedef_yol = Path(kok) / ana / "results" / tablo_adi(yan)
    hedef_yol.parent.mkdir(parents=True, exist_ok=True)
    adaylar[kolonlar].to_csv(hedef_yol, index=False)
    bilgi["tablo"] = hedef_yol.name
    return bilgi


def kostur(yan_hedefler: List[str], kok: Optional[Path] = None,
           kaynak: Optional[Path] = None, exh: Optional[int] = None,
           limit: Optional[int] = None,
           ek_bayraklar: Optional[List[str]] = None) -> Dict[str, Any]:
    """Adayları her yan hedefe yerleştir ve etiket tablolarını yaz."""
    kok = Path(kok) if kok else config.ROOT
    kaynak = Path(kaynak) if kaynak else Path(__file__).resolve().parent.parent
    ana = config.HEDEF.anahtar
    adaylar = _adaylari_oku(kok, ana)
    ozet: Dict[str, Any] = {
        "ana_hedef": ana, "yan_hedefler": list(yan_hedefler),
        "n_aday": int(len(adaylar)), "hedefler": [], "atlanan": {},
        "saniye": 0.0}
    C.check("ana hedef", ana)
    C.check("yan hedefe yerlestirilecek aday", len(adaylar))
    if not len(adaylar):
        ozet["sebep"] = "ana hedefte yerlestirilmis aday yok"
        return ozet

    t0 = time.time()
    for yan in yan_hedefler:
        if yan == ana:
            ozet["atlanan"][yan] = "ana hedefin kendisi"
            C.warn(f"{yan}: ana hedefin kendisi, atlandi")
            continue
        print(f"\n  -- yan hedef: {yan}", flush=True)
        _girdiyi_yaz(adaylar, kok, yan)
        rc = _asama4_kostur(kaynak, yan, kok, exh, limit, ek_bayraklar or [])
        if rc != 0:
            # KOSUMU DUSURMUYOR: bir yan hedef dusunce otekiler yine
            # olculsun. Ama SESSIZ de kalmiyor -- atlanan hedef ozete ve
            # ekrana yaziliyor, yoksa "bakildi, temiz" sanilirdi.
            ozet["atlanan"][yan] = f"asama 4 hata verdi (cikis {rc})"
            C.warn(f"{yan}: asama 4 cikis kodu {rc}; bu yan hedef ATLANDI")
            continue
        bilgi = _tabloyu_kur(kok, ana, yan)
        ozet["hedefler"].append(bilgi)
        if bilgi.get("sebep"):
            C.warn(f"{yan}: {bilgi['sebep']}")
        else:
            C.check(f"{yan} tablosu",
                    f"{bilgi['tablo']} ({bilgi['n_aday']} aday, "
                    f"referanstan iyi {bilgi.get('n_referanstan_iyi', 0)})")
    ozet["saniye"] = round(time.time() - t0, 1)
    ozet["n_olculen_hedef"] = sum(1 for h in ozet["hedefler"]
                                  if h.get("ref_delta_var"))
    return ozet


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Adaylari yan hedeflere DOGRUDAN yerlestir (A21/a)")
    ap.add_argument("--yan", required=True,
                    help="virgulle ayrilmis yan hedef anahtarlari (ache,maob)")
    ap.add_argument("--exhaustiveness", type=int, default=None)
    ap.add_argument("--limit", type=int, default=None,
                    help="aday sayisini sinirla (deneme icin)")
    ap.add_argument("--skip-redock", action="store_true",
                    help="yan hedefin redocking dogrulamasini atla "
                         "(A50: ONERILMEZ, hedefin protokolu dogrulanmaz)")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args(argv)
    C.hedef_bayragini_isle(args)
    config.ensure_dirs()
    C.get_logger(STAGE)
    C.banner("YAN HEDEFE DOGRUDAN YERLESTIRME (A21/a)")
    print(f"  Ana hedef : {C.hedef_satiri()}")

    yan = [y.strip() for y in str(args.yan).split(",") if y.strip()]
    if not yan:
        print("  Yan hedef verilmedi.")
        return 2
    ek = ["--skip-redock"] if args.skip_redock else []
    ozet = kostur(yan, exh=args.exhaustiveness, limit=args.limit,
                  ek_bayraklar=ek)
    yol = config.LOG_DIR / f"{STAGE}_summary.json"
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(ozet, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    C.check("ozet", str(yol))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
