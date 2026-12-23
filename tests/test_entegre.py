"""02_bbb_admet.py'nin embed_dataframe'i cagirdigi SEKILDE calisiyor mu?

Asama 2 su imzayi kullaniyor:
    C.embed_dataframe(kept, sdf, id_col="cmnpd_id",
                      prop_cols=("MW","cLogP","TPSA","cns_mpo4_norm","bbb_prob"),
                      timeout_s=...)
prop_cols yolu embed_dataframe'i yeniden yazdigimda bozulmus olabilir; SDF
ozelliklerinin gercekten yazildigini dogrula.
"""
import sys
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402


def main() -> int:
    SRC = Path(sys.argv[1])
    TMP = GD.dogrula(sys.argv[2], cagiran="test_entegre.py")
    TMP.mkdir(parents=True, exist_ok=True)
    import pandas as pd
    from rdkit import Chem

    import common as C

    basarisiz = []

    def bildir(ad, kosul, ek=""):
        print(f"  [{'GECTI' if kosul else 'BASARISIZ'}] {ad}"
              + (f"  {ek}" if ek else ""))
        if not kosul:
            basarisiz.append(ad)

    df = pd.DataFrame({
        "cmnpd_id": ["CMNPD1", "CMNPD2"],
        "smiles": ["CCO", "c1ccccc1O"],
        "MW": [46.07, 94.11],
        "cLogP": [-0.001, 1.39],
        "TPSA": [20.23, 20.23],
        "cns_mpo4_norm": [0.75, 0.80],
        "bbb_prob": [0.61, 0.72],
    })
    sdf = TMP / "entegre.sdf"
    bilgi = C.embed_dataframe(
        df, sdf, id_col="cmnpd_id",
        prop_cols=("MW", "cLogP", "TPSA", "cns_mpo4_norm", "bbb_prob"),
        timeout_s=60)
    print(f"  sonuc: {bilgi}")
    bildir("iki molekul de gomuldu", bilgi.get("embedded") == 2)
    bildir("zaman asimi yok", bilgi.get("timeout") == 0)

    mols = [m for m in Chem.SDMolSupplier(str(sdf), removeHs=False) if m]
    bildir("SDF iki molekul", len(mols) == 2, str(len(mols)))
    if mols:
        m = mols[0]
        for kolon in ("MW", "cLogP", "TPSA", "cns_mpo4_norm", "bbb_prob",
                      "cmnpd_id", "smiles", "mmff_energy"):
            bildir(f"SDF ozelligi '{kolon}' var", m.HasProp(kolon),
                   m.GetProp(kolon) if m.HasProp(kolon) else "YOK")
        bildir("MW degeri dogru", abs(float(m.GetProp("MW")) - 46.07) < 0.01,
               m.GetProp("MW") if m.HasProp("MW") else "-")
        bildir("_Name = cmnpd_id", m.GetProp("_Name") == "CMNPD1",
               m.GetProp("_Name"))
        bildir("3B konformer var", m.GetNumConformers() == 1)

    print()
    print("SONUC:", "GECTI" if not basarisiz else f"BASARISIZ -> {basarisiz}")
    return 0 if not basarisiz else 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(sys.argv[1])))
    sys.exit(main())
