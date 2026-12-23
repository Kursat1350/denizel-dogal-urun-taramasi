"""embed_dataframe'in SERT zaman asimi gercekten kesiyor mu?

Kritik senaryo: bir molekul sonsuza kadar takilirsa pipeline durmamali, o
molekul atlanmali, digerleri gommeye DEVAM etmeli.

Betik 'spawn' icin import-guvenli olmak zorunda (alt surec __main__'i import
eder), o yuzden her sey main() icinde ve __main__ korumasi var. Takilan isci
ayri bir modulde (durdurucu.py) ki alt surec onu adiyla cozebilsin.
"""
import os
import sys
import time
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402


def main() -> int:
    SRC = Path(sys.argv[1])
    TMP = GD.dogrula(sys.argv[2], cagiran="test_zaman_asimi.py")
    TMP.mkdir(parents=True, exist_ok=True)

    import pandas as pd

    import common as C
    import config
    import durdurucu

    basarisiz = []

    def bildir(ad, kosul, ek=""):
        print(f"  [{'GECTI' if kosul else 'BASARISIZ'}] {ad}"
              + (f"  {ek}" if ek else ""))
        if not kosul:
            basarisiz.append(ad)

    # -------------------------------------------------------------- 1
    print("#" * 70)
    print("# 1) tqdm_kwargs(): boruda seyrek, tty'de varsayilan")
    print("#" * 70)
    kw = C.tqdm_kwargs()
    bildir("boruda mininterval ayarli",
           kw.get("mininterval") == float(config.PROGRESS_INTERVAL_S), str(kw))
    bildir("boruda ascii ve sabit genislik",
           kw.get("ascii") is True and kw.get("dynamic_ncols") is False)

    class _SahteTty:
        def isatty(self):
            return True

        def write(self, *a):
            pass

        def flush(self):
            pass

    _eski = sys.stderr
    sys.stderr = _SahteTty()
    try:
        kw_tty = C.tqdm_kwargs()
    finally:
        sys.stderr = _eski
    bildir("tty'de varsayilan (bos sozluk)", kw_tty == {}, str(kw_tty))

    # -------------------------------------------------------------- 2
    print()
    print("#" * 70)
    print("# 2) embed_molecule yumusak sure butcesi")
    print("#" * 70)
    zor = "C12C3C4C1C5C2C3C45"       # gomulmesi zor kafes
    t0 = time.time()
    C.embed_molecule(zor, budget_s=1.0)
    kisa = time.time() - t0
    t0 = time.time()
    C.embed_molecule(zor, budget_s=0)   # butce yok -> 10 deneme
    uzun = time.time() - t0
    # DUZELTME: burada "butceli kosum butcesizden uzun surmemeli" diye
    # kiyas yapiliyordu. ETKDG RASTGELE: butcesiz kosum ilk denemede
    # tutarsa 0.02 s surer, butceli kosum ise butcesi dolana kadar dener.
    # Yani bu kiyas bazen basarisiz oluyordu ve bu bir KOD hatasi degildi
    # (gorulen: butce=1s -> 0.72s, butcesiz -> 0.02s). Butcenin verdigi soz
    # "butcesizden hizli olurum" degil, "butceyi cok asmam"dir; sinanan da
    # artik bu. Pay buyuk tutuldu: makine yukluyken tek bir ETKDG denemesi
    # saniyeleri bulabilir ve bu testin yakalamasi gereken sey o degil.
    bildir("butce asilmiyor", kisa <= 1.0 + 4.0,
           f"butce=1s -> {kisa:.2f}s (butcesiz: {uzun:.2f}s, bilgi icin)")
    t0 = time.time()
    mol2, _ = C.embed_molecule("CCO", budget_s=5.0)
    bildir("normal molekul gomuluyor", mol2 is not None,
           f"{time.time()-t0:.2f} s")

    # -------------------------------------------------------------- 3
    print()
    print("#" * 70)
    print("# 3) SERT zaman asimi: takilan molekul kesilip atlaniyor mu?")
    print("#" * 70)
    C._embed_worker = durdurucu.takil      # pickle: 'durdurucu.takil'

    df = pd.DataFrame({
        "cmnpd_id": ["IYI_1", "TAKILAN", "IYI_2", "IYI_3"],
        "smiles": ["CCO", durdurucu.TAKILAN_SMILES, "c1ccccc1O",
                   "CC(=O)Oc1ccccc1C(=O)O"],
    })
    yontem = "fork" if hasattr(os, "fork") else "spawn"
    print(f"  multiprocessing yontemi: {yontem}")
    t0 = time.time()
    bilgi = C.embed_dataframe(df, TMP / "zaman_asimi.sdf", id_col="cmnpd_id",
                              timeout_s=12, mp_method=yontem)
    sure = time.time() - t0
    print(f"  sonuc: {bilgi}")
    print(f"  gecen sure: {sure:.1f} s")

    bildir("YALNIZCA takilan zaman asimina dustu", bilgi.get("timeout") == 1,
           f"timeout={bilgi.get('timeout')}")
    bildir("atlanan molekulun kimligi kayitli",
           bilgi.get("timeout_ids") == ["TAKILAN"], str(bilgi.get("timeout_ids")))
    bildir("diger 3 molekul gomuldu", bilgi.get("embedded") == 3,
           f"embedded={bilgi.get('embedded')}")
    bildir("sonsuz beklemedi", sure < 90.0, f"{sure:.1f} s")
    bildir("zaman asimi sonrasi havuz yenilendi (sonraki ikisi gecti)",
           bilgi.get("embedded") == 3 and bilgi.get("embed_errors") == 0)

    # fork yolu Windows'ta HIC kosmuyor (os.fork yok), o yuzden bu kusur
    # aylarca gorunmedi: durdurucu.takil gercek isciyi `C._embed_worker`
    # uzerinden cagiriyordu ve fork ile o deger ZATEN `takil`'di ->
    # sonsuz ozyineleme, embedded=0. Kaynak guvencesi ki geri gelmesin.
    _d_kaynak = (Path(__file__).resolve().parent / "durdurucu.py"
                 ).read_text(encoding="utf-8")
    bildir("durdurucu gercek isciyi IMPORT ANINDA yakaliyor",
           "_GERCEK_ISCI = _C._embed_worker" in _d_kaynak)
    # Dikkat: eski kalip dosyanin KUSUR ACIKLAMASINDA ornek olarak
    # duruyor, o yuzden duz metin aramasi yanlis sonuc verir (docstring'e
    # de carpar). Bu yuzden FONKSIYONUN GOVDESI ast ile okunuyor.
    import ast as _ast
    _govde = next(d for d in _ast.parse(_d_kaynak).body
                  if isinstance(d, _ast.FunctionDef) and d.name == "takil")
    _cagrilan = [n.func.id for n in _ast.walk(_govde)
                 if isinstance(n, _ast.Call) and isinstance(n.func, _ast.Name)]
    bildir("takil() gercek isciyi _GERCEK_ISCI ile cagiriyor",
           "_GERCEK_ISCI" in _cagrilan, str(_cagrilan))
    bildir("takil() govdesinde import YOK (fork'ta ozyinelemeye yol acardi)",
           not any(isinstance(n, (_ast.Import, _ast.ImportFrom))
                   for n in _ast.walk(_govde)))
    bildir("takil() govdesinde _embed_worker ERISIMI yok",
           not any(isinstance(n, _ast.Attribute) and n.attr == "_embed_worker"
                   for n in _ast.walk(_govde)))
    bildir("fork tuzaginin gerekcesi dosyada yazili",
           "fork" in _d_kaynak and "OZYINELEME" in _d_kaynak)

    try:
        from rdkit import Chem

        sup = list(Chem.SDMolSupplier(str(TMP / "zaman_asimi.sdf"),
                                      removeHs=False))
        adlar = [m.GetProp("_Name") for m in sup if m is not None]
        konf = [m.GetNumConformers() for m in sup if m is not None]
        bildir("SDF'teki isimler dogru",
               adlar == ["IYI_1", "IYI_2", "IYI_3"], str(adlar))
        bildir("3B koordinatlar tasindi (ToBinary)",
               bool(konf) and all(k > 0 for k in konf), str(konf))
        bildir("hidrojenler korundu",
               all(m.GetNumAtoms() > m.GetNumHeavyAtoms() for m in sup if m))
    except Exception as exc:  # noqa: BLE001
        bildir("SDF okunabildi", False, f"{type(exc).__name__}: {exc}")

    # -------------------------------------------------------------- 4
    print()
    print("#" * 70)
    print("# 4) CUDA yardimcilari")
    print("#" * 70)
    eksik = C.missing_shared_libs(Path(sys.executable))
    bildir("missing_shared_libs cokmuyor (ldd yoksa bos)",
           isinstance(eksik, list), str(eksik[:3]))
    onceki = os.environ.get("LD_LIBRARY_PATH")
    ortam = C.cuda_env()
    bildir("cuda_env ortam sozlugu donduruyor",
           isinstance(ortam, dict) and "PATH" in ortam)
    bildir("cuda_env os.environ'i DEGISTIRMIYOR",
           os.environ.get("LD_LIBRARY_PATH") == onceki)
    bildir("cuda12_lib_dirs liste donduruyor",
           isinstance(C.cuda12_lib_dirs(), list))

    print()
    print("=" * 70)
    print("SONUC:", "GECTI" if not basarisiz else f"BASARISIZ -> {basarisiz}")
    print("=" * 70)
    return 0 if not basarisiz else 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(sys.argv[1])))
    sys.path.insert(0, str(Path(__file__).parent))
    sys.exit(main())
