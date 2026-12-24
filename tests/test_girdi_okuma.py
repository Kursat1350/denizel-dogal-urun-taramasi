#!/usr/bin/env python3
"""Girdi kütüphanesi okuma testleri — `common.read_compound_file` ve
`common.find_input_file`.

NEDEN BU SÜİT VAR: bu iki fonksiyonun hiç testi yoktu ve gerçek bir CMNPD
indirmesi denendiğinde şu ortaya çıktı — cmnpd.org'un SDF ihracatı kimlik
alanını `COMPOUND_ID` diye yazıyor, okuyucu ise yalnızca `CMNPD_ID`/`ID`
arıyordu. SDF başlık satırı da boş olduğu için bütün moleküller `SDF_0`,
`SDF_1` ... kimliğini alıyordu: 4269 bileşiğin gerçek veritabanı kimliği
sessizce kayboluyor, nihai listedeki aday CMNPD kaydına geri bağlanamıyordu.
Hiçbir aşama hata vermiyordu, çünkü kimlik yine tekil ve yine doluydu.

Kullanım:  python tests/test_girdi_okuma.py <proje_kok> [gecici_klasor]
"""
from __future__ import annotations

import gzip
import sys
import tempfile
import zipfile
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

basarisiz: list = []
gecen = 0


def bildir(ad: str, kosul: bool, ek: str = "") -> None:
    global gecen
    print(f"  [{'GECTI' if kosul else 'BASARISIZ'}] {ad}" + (f"  {ek}" if ek else ""))
    if kosul:
        gecen += 1
    else:
        basarisiz.append(ad)


def main() -> int:
    kok = Path(sys.argv[1]).resolve()
    src = kok / "src" if (kok / "src").exists() else kok
    gecici = (GD.dogrula(sys.argv[2], cagiran="test_girdi_okuma.py")
              if len(sys.argv) > 2
              else Path(tempfile.mkdtemp(prefix="gbm_girdi_test_")))
    gecici.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(src))

    import os
    os.environ["GBM_ROOT"] = str(gecici)

    try:
        from rdkit import Chem
        from rdkit.Chem import AllChem
    except ImportError:
        print("rdkit kurulu degil — bu suite SINANAMADI")
        return 0

    import common as C
    import config

    config.ensure_dirs()
    girdi = config.INPUT_DIR

    # ---------------------------------------------------------------
    # Yardimci: istenen ozelliklerle kucuk bir SDF yaz
    # ---------------------------------------------------------------
    def sdf_yaz(yol: Path, kayitlar: list, baslik: str = "") -> Path:
        w = Chem.SDWriter(str(yol))
        for smi, ozellikler in kayitlar:
            m = Chem.MolFromSmiles(smi)
            assert m is not None, smi
            AllChem.Compute2DCoords(m)
            m.SetProp("_Name", baslik)      # CMNPD ihracatinda BOS geliyor
            for ad, deger in ozellikler.items():
                m.SetProp(ad, str(deger))
            w.write(m)
        w.close()
        return yol

    print("\n--- 1) SDF: kimlik alani adlari ---")
    # CMNPD'nin gercek bicimi: COMPOUND_ID + bos baslik satiri
    y = sdf_yaz(girdi / "cmnpd_compound_id.sdf", [
        ("CCO", {"COMPOUND_ID": "CMNPD102", "SMILES": "CCO"}),
        ("c1ccccc1O", {"COMPOUND_ID": "CMNPD8799", "SMILES": "c1ccccc1O"}),
    ])
    kayitlar = C.read_compound_file(y)
    kimlikler = [k["source_id"] for k in kayitlar]
    bildir("COMPOUND_ID kimlik olarak okunuyor (REGRESYON)",
           kimlikler == ["CMNPD102", "CMNPD8799"], str(kimlikler))
    bildir("COMPOUND_ID varken SDF_0'a dusmuyor",
           not any(k.startswith("SDF_") for k in kimlikler), str(kimlikler))
    bildir("SMILES alani okunuyor",
           [k["raw_smiles"] for k in kayitlar] == ["CCO", "c1ccccc1O"],
           str([k["raw_smiles"] for k in kayitlar]))

    for alan in ("CMNPD_ID", "cmnpd_id", "compound_id", "ID", "DATABASE_ID"):
        y2 = sdf_yaz(gecici / f"k_{alan}.sdf",
                     [("CCO", {alan: "X1", "SMILES": "CCO"})])
        kk = C.read_compound_file(y2)
        bildir(f"{alan} de kimlik sayiliyor",
               kk and kk[0]["source_id"] == "X1",
               str(kk[0]["source_id"]) if kk else "kayit yok")

    print("\n--- 2) SDF: kimlik yoksa ne oluyor ---")
    y3 = sdf_yaz(gecici / "kimliksiz.sdf", [("CCO", {"SMILES": "CCO"})])
    kk = C.read_compound_file(y3)
    bildir("kimlik alani ve basligi olmayan kayit SDF_0 oluyor",
           kk and kk[0]["source_id"] == "SDF_0",
           str(kk[0]["source_id"]) if kk else "kayit yok")
    y4 = sdf_yaz(gecici / "baslikli.sdf", [("CCO", {"SMILES": "CCO"})],
                 baslik="BASLIKTAN")
    kk = C.read_compound_file(y4)
    bildir("kimlik alani yoksa baslik satiri kullaniliyor",
           kk and kk[0]["source_id"] == "BASLIKTAN",
           str(kk[0]["source_id"]) if kk else "kayit yok")
    # BOS baslik, dolu kimlik alani yok -> sira numarasi; bos baslik
    # "ident = ''" olarak gecmemeli
    y5 = sdf_yaz(gecici / "bos_kimlik.sdf",
                 [("CCO", {"COMPOUND_ID": "   ", "SMILES": "CCO"})])
    kk = C.read_compound_file(y5)
    bildir("sadece bosluktan olusan kimlik kabul edilmiyor",
           kk and kk[0]["source_id"] == "SDF_0",
           str(kk[0]["source_id"]) if kk else "kayit yok")

    print("\n--- 2b) SDF: satirlara bolunmus SMILES ---")
    # GERCEK VERIDE YAKALANDI: SDF veri alanlari 80 karakterde satira
    # sariliyor. 4269 kayitlik CMNPD ihracatinin 159'unda SMILES birden cok
    # satira bolunmustu (biri 7 satir) ve RDKit bunlari "extra open
    # parentheses" ile reddediyordu -> 121 molekul bosuna eleniyordu.
    uzun = ("CC(C)C[C@H](NC(=O)[C@@H](N)CCCCN)C(=O)N[C@@H](Cc1ccccc1)"
            "C(=O)N[C@@H](CO)C(=O)O")
    bolunmus = uzun[:30] + "\n" + uzun[30:60] + "\n" + uzun[60:]
    y8 = sdf_yaz(gecici / "sarmali.sdf",
                 [("CCO", {"COMPOUND_ID": "W1", "SMILES": bolunmus})])
    kk = C.read_compound_file(y8)
    bildir("satirlara bolunmus SMILES birlestiriliyor (REGRESYON)",
           bool(kk) and kk[0]["raw_smiles"] == uzun,
           repr(kk[0]["raw_smiles"][:40]) if kk else "kayit yok")
    bildir("birlestirilen SMILES RDKit ile ayristirilabiliyor",
           bool(kk) and Chem.MolFromSmiles(kk[0]["raw_smiles"]) is not None)
    # Bosluklu hali de ayni sekilde temizlenmeli (sekme, CR)
    y9 = sdf_yaz(gecici / "bosluklu.sdf",
                 [("CCO", {"COMPOUND_ID": "W2", "SMILES": "CC\tO\r\nC"})])
    kk = C.read_compound_file(y9)
    bildir("sekme/CR gibi bosluklar da atiliyor",
           bool(kk) and kk[0]["raw_smiles"] == "CCOC",
           repr(kk[0]["raw_smiles"]) if kk else "kayit yok")

    print("\n--- 3) SDF: SMILES alani yoksa koordinattan turetiliyor ---")
    y6 = sdf_yaz(gecici / "smilessiz.sdf", [("CCO", {"COMPOUND_ID": "Y1"})])
    kk = C.read_compound_file(y6)
    ok = bool(kk) and Chem.CanonSmiles(kk[0]["raw_smiles"]) == Chem.CanonSmiles("CCO")
    bildir("SMILES alani yokken molekulden turetiliyor", ok,
           str(kk[0]["raw_smiles"]) if kk else "kayit yok")

    print("\n--- 3b) Okunamayan kayit sayiliyor mu ---")
    # Gercek ihracatta 1 kayit RDKit tarafindan okunamadi ve eskiden
    # SESSIZCE atlaniyordu: huni "4268 okundu" diyor, eksik 1 kaydin
    # nereye gittigi hicbir yerde yazmiyordu.
    saglam = (gecici / "sarmali.sdf").read_text(encoding="utf-8")
    bozuk_blok = ("BOZUK\n     RDKit          2D\n"
                  "  bu satirlar gecerli bir mol blogu DEGIL\n$$$$\n")
    y10 = gecici / "bir_bozuk.sdf"
    # Bozuk blok SONA konuyor: basa konursa RDKit'in okuyucusu kayit
    # sinirini kaybedip ardindaki SAGLAM kaydi da yutuyor (o da gercek bir
    # davranis, ama burada sayma mantigini sinamak istiyoruz).
    y10.write_text(saglam.rstrip() + "\n" + bozuk_blok, encoding="utf-8")
    import io as _io
    import contextlib as _ctx
    tampon = _io.StringIO()
    with _ctx.redirect_stdout(tampon):
        kk = C.read_compound_file(y10)
    chikti = tampon.getvalue()
    bildir("bozuk kayit okunan listeye girmiyor", len(kk) == 1, str(len(kk)))
    bildir("okunamayan kayit UYARI olarak bildiriliyor",
           "OKUNAMADI" in chikti.upper(), chikti.strip()[:80])

    print("\n--- 4) Tablo bicimleri ---")
    (gecici / "t.csv").write_text(
        "cmnpd_id,smiles,name\nA1,CCO,etanol\nA2,c1ccccc1O,fenol\n",
        encoding="utf-8")
    kk = C.read_compound_file(gecici / "t.csv")
    bildir("CSV: kimlik + SMILES + ad okunuyor",
           [k["source_id"] for k in kk] == ["A1", "A2"]
           and kk[0]["source_name"] == "etanol",
           str(kk[:1]))
    (gecici / "t.tsv").write_text("id\tSMILES\nB1\tCCO\n", encoding="utf-8")
    kk = C.read_compound_file(gecici / "t.tsv")
    bildir("TSV: sekme ayirici bulunuyor",
           kk and kk[0]["source_id"] == "B1", str(kk[:1]))
    (gecici / "t.smi").write_text("CCO C1\nc1ccccc1O C2\n", encoding="utf-8")
    kk = C.read_compound_file(gecici / "t.smi")
    bildir("SMI: 'SMILES kimlik' bicimi",
           [k["source_id"] for k in kk] == ["C1", "C2"], str(kk))
    # OLCULDU (24 Aralik 2026, ilk gercek uctan uca kosum): `source_name`
    # burada HER ZAMAN bos birakiliyordu. Is kuyrugundan kosan tarama tam da
    # bu yolu kullandigi icin yayinlanan sayfadaki "Ad" sutunu her satirda
    # bos cikiyor, kullanici molekullerine verdigi adlari hic goremiyordu.
    bildir("SMI: ad alani da doluyor (sayfadaki 'Ad' sutunu bos kalmasin)",
           [k["source_name"] for k in kk] == ["C1", "C2"], str(kk))
    (gecici / "adsiz.smi").write_text("CCO\nCCC\n", encoding="utf-8")
    ka = C.read_compound_file(gecici / "adsiz.smi")
    bildir("SMI: ikinci alan yoksa kimlik uretiliyor",
           [k["source_id"] for k in ka] == ["SMI_0", "SMI_1"], str(ka))
    # Uretilmis kimligi ad diye gostermek UYDURMA olurdu; bos hucre durust.
    bildir("SMI: ikinci alan yoksa ad UYDURULMUYOR",
           [k["source_name"] for k in ka] == ["", ""], str(ka))
    with gzip.open(gecici / "t2.csv.gz", "wt", encoding="utf-8") as fh:
        fh.write("cmnpd_id,smiles\nD1,CCO\n")
    kk = C.read_compound_file(gecici / "t2.csv.gz")
    bildir("CSV.GZ aciliyor", kk and kk[0]["source_id"] == "D1", str(kk))
    with zipfile.ZipFile(gecici / "t3.zip", "w") as z:
        z.writestr("ic.csv", "cmnpd_id,smiles\nE1,CCO\n")
    kk = C.read_compound_file(gecici / "t3.zip")
    bildir("ZIP icindeki tek dosya aciliyor",
           kk and kk[0]["source_id"] == "E1", str(kk))

    # --- 4b) A8: 'ikili bulunamadi' hatasi DOGRU yeri gosteriyor mu ---
    # Eski mesaj tek bir sebep soyluyordu ("kurulum hucresini calistir"),
    # oysa olculen sebep cogu zaman sanal ortamin etkin olmamasiydi; mesaj
    # kullaniciyi yanlis yere gonderiyordu. `common.py` bir girdi okuyucusu
    # degil ama bu suit zaten o modulun yardimcilarini kosturuyor.
    print("\n--- 4b) ikili bulunamadi hatasi (A8) ---")
    try:
        C.find_binary("boyle-bir-ikili-asla-yok")
        _m = ""
    except FileNotFoundError as _e:
        _m = str(_e)
    bildir("ikili yoksa hata veriliyor", bool(_m), _m[:60])
    bildir("hata BAKILAN YERLERI sayiyor", "Bakilan yerler:" in _m, _m[:80])
    bildir("hata PATH'i de anıyor", "PATH" in _m, _m[:80])
    bildir("hata sanal ortam sorusunu soruyor",
           "sanal ortam" in _m.lower(), _m[:80])
    bildir("hata TEK sebep dayatmiyor (iki olasilik)",
           "Iki olagan sebep" in _m, _m[:80])
    bildir("kurulum secenegi hala yazili",
           "00_setup" in _m, _m[:80])
    # `required=False` sessizce None donmeli: cagiranin kendi karari var.
    bildir("required=False iken hata YOK, None donuyor",
           C.find_binary("boyle-bir-ikili-asla-yok", required=False) is None)

    print("\n--- 5) max_records siniri ---")
    y7 = sdf_yaz(gecici / "cok.sdf",
                 [("CCO", {"COMPOUND_ID": f"Z{i}", "SMILES": "CCO"})
                  for i in range(10)])
    bildir("max_records kayit sayisini siniriyor",
           len(C.read_compound_file(y7, max_records=3)) == 3,
           str(len(C.read_compound_file(y7, max_records=3))))

    print("\n--- 6) find_input_file secimi ---")
    # input/ icinde hem kutuphane hem ADMET tablosu varken dogru dosya
    (girdi / "admetlab3.csv").write_text("x\n" + "y\n" * 100000,
                                         encoding="utf-8")
    secilen = C.find_input_file()
    bildir("ADMET tablosu BUYUK olsa da kutuphane seciliyor",
           "cmnpd" in secilen.name.lower(), secilen.name)
    # Kutuphanenin yanina konan koken notu kutuphane SANILMAMALI: adinda
    # 'cmnpd' geciyor ve find_input_file *.txt dosyalarina da bakiyor.
    (girdi / "cmnpd_birlesik.sdf.kaynak.txt").write_text(
        "kaynak notu, molekul yok\n", encoding="utf-8")
    secilen2 = C.find_input_file()
    bildir("kaynak/koken notu kutuphane sanilmiyor",
           secilen2.suffix.lower() == ".sdf", secilen2.name)

    elle = C.find_input_file(explicit=str(y))
    bildir("--input-file her seyin onunde geliyor",
           elle.resolve() == y.resolve(), elle.name)
    try:
        C.find_input_file(explicit=str(gecici / "yok_boyle_dosya.csv"))
        bildir("olmayan --input-file hata veriyor", False, "hata VERMEDI")
    except FileNotFoundError as exc:
        bildir("olmayan --input-file hata veriyor", True, str(exc)[:60])

    print()
    print(f"GECEN: {gecen}   KALAN: {len(basarisiz)}")
    if basarisiz:
        print("SONUC: BASARISIZ ->")
        for ad in basarisiz:
            print(f"   - {ad}")
    else:
        print("SONUC: GECTI")
    return 1 if basarisiz else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main())
