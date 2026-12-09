#!/usr/bin/env python3
"""
hedefler.py — HEDEF (reseptör) tanımları. Proje artık EGFR'ye sabit DEĞİL.
=========================================================================

Bu dosya yalnızca standart kütüphaneyi kullanır (config.py onu import ettiği
için RDKit/pandas'a bağımlı olamaz). Ağ erişimi ve PDB çözümlemesi
common.hedef_cozumle() içindedir.

HEDEF ÜÇ YOLDAN SEÇİLİR
-----------------------
  1) Gömülü katalog:   --hedef vegfr2
  2) Kısa biçim:       --hedef CHEMBL279/4ASD        (katalogda olmayan hedef)
  3) Kendi tanımın:    --hedef hedefim.json
  Ortam değişkeni:     GBM_HEDEF=vegfr2             (arayüz ve run_all buna bakar)

`python src/hedefler.py` komutu katalogu listeler;
`python src/hedefler.py --sablon hedefim.json` doldurulacak boş bir tanım yazar.

NE UYDURULMADI
--------------
Katalogdaki her satır 2026-12-09'da GERÇEK API'lerle doğrulandı:
  * ChEMBL REST (`/target/<id>.json`) -> pref_name, organism, target_type ve
    HGNC gen simgesi beklenenle eşleşti,
  * aynı JSON'un PDBe capraz referanslarında seçilen PDB kimliği LİSTELİ,
  * RCSB'den inen PDB dosyasında ko-kristal ligandı otomatik seçim algoritması
    (en çok ağır atomlu, çözücü/kofaktör/modifiye-rezidü olmayan HET grubu)
    beklenen ligandı buldu.
Bu doğrulama koşum sırasında da TEKRAR yapılır (common.hedef_cozumle):
kimlikler bir gün değişirse koşum sessizce yanlış hedefe gitmez, HATA verir.

KİLİT REZİDÜLER
---------------
Yalnızca EGFR için literatürden gelen elle seçilmiş bir liste var. Diğer
hedeflerde kilit rezidüler ko-kristal ligandın 4.5 A temas kabuğundan
OTOMATİK çıkarılır ve raporlarda "otomatik" olarak etiketlenir — literatür
listesi gibi sunulmaz.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

# ---------------------------------------------------------------------------
# Düzen denetimleri. ANAHTAR bir KLASÖR ADI olarak kullanılıyor (her hedefin
# kendi results/docking/logs klasörü var), bu yüzden ayırıcı ve ".." kabul
# edilmez — yoksa "--hedef ../../bir_yer" proje dışına yazabilirdi.
# ---------------------------------------------------------------------------
ANAHTAR_KALIBI = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
CHEMBL_KALIBI = re.compile(r"^CHEMBL\d+$")
PDB_KALIBI = re.compile(r"^[0-9][A-Za-z0-9]{3}$")
RESNAME_KALIBI = re.compile(r"^[A-Z0-9]{1,3}$")
ZINCIR_KALIBI = re.compile(r"^[A-Za-z0-9]$")
REZIDU_KALIBI = re.compile(r"^[A-Z]{1,3}-?\d+[A-Z]?$")

KISA_BICIM = re.compile(r"^(CHEMBL\d+)\s*[/:]\s*([0-9][A-Za-z0-9]{3})$", re.I)


class HedefHatasi(ValueError):
    """Hedef tanımı geçersiz."""


@dataclass(frozen=True)
class Hedef:
    """Tek bir hedef (reseptör) tanımı."""

    anahtar: str                     # klasör adı + dosya öneki ("egfr")
    ad: str                          # kısa ad ("EGFR")
    chembl_id: str                   # eğitim verisi hedefi ("CHEMBL203")
    pdb_id: str                      # docking yapısı ("1M17")
    tam_ad: str = ""                 # "insan EGFR kinaz alanı"
    gen: str = ""                    # HGNC gen simgesi ("EGFR") — doğrulama için
    ligand_resname: Optional[str] = None   # None -> PDB'den otomatik seç
    # DİKKAT: zincir kimliği BÜYÜK HARFE ÇEVRİLMEZ. PDB'de zincir kimliği
    # harf büyüklüğüne duyarlıdır ('A' ile 'a' farklı zincirlerdir; büyük
    # komplekslerde küçük harfli zincirler kullanılır). ligand_resname ise
    # çevrilir, çünkü HET kodları PDB'de her zaman büyük harftir.
    zincir: Optional[str] = None           # None -> temas eden zincirden otomatik
    kontrol_smiles: Optional[str] = None   # None -> ko-kristal liganddan türet
    kontrol_adi: Optional[str] = None
    kilit_rezidu: Tuple[str, ...] = ()     # boş -> temas kabuğundan otomatik
    kilit_rezidu_kaynagi: str = ""         # "literatur" | "" (otomatik)
    imza_hbond: Tuple[str, ...] = ()       # bu rezidülerle H-bağı ayrı raporlanır
    koru_hetero: Tuple[str, ...] = ()      # reseptörde KALACAK kofaktörler
    hastalik: str = ""                     # rapor metni için
    cns: bool = False                      # True -> BBB kapısı uygulanır
    deney_notu: str = ""                   # hedefe özgü ıslak laboratuvar notu
    notlar: str = ""                       # bilinen sınırlar
    kaynak: str = "katalog"                # katalog | json:<yol> | kisa-bicim

    # -- kolaylıklar ---------------------------------------------------------
    @property
    def pdb_url(self) -> str:
        return f"https://files.rcsb.org/download/{self.pdb_id}.pdb"

    @property
    def gorunur_ad(self) -> str:
        return self.tam_ad or self.ad

    @property
    def kapi_modu(self) -> str:
        """AŞAMA 2'nin eleme kapısı: CNS hedefinde BBB, değilse ilaç-benzerliği."""
        return "bbb" if self.cns else "ilac_benzeri"

    def kaynak_istek(self) -> str:
        """Bu hedefi yeniden üretecek `--hedef` değeri.

        Arayüz ve run_all, alt süreçlere hedefi aktarırken bunu kullanıyor:
        katalog hedefinde anahtar, JSON hedefinde dosya yolu, kısa biçimde
        `CHEMBL.../PDB`. Anahtarı doğrudan geçirmek JSON hedeflerini
        bozuyordu (anahtar katalogda yok -> alt süreç "bilinmeyen hedef").
        """
        if self.kaynak.startswith("json:"):
            return self.kaynak.split(":", 1)[1]
        if self.kaynak == "kisa-bicim":
            return f"{self.chembl_id}/{self.pdb_id}"
        return self.anahtar

    def ligand_ideal_sdf_url(self, resname: Optional[str] = None) -> str:
        ad = (resname or self.ligand_resname or "").upper()
        return f"https://files.rcsb.org/ligands/view/{ad}_ideal.sdf"

    def to_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {}
        for f in fields(self):
            v = getattr(self, f.name)
            d[f.name] = list(v) if isinstance(v, tuple) else v
        return d

    # -- doğrulama ----------------------------------------------------------
    def dogrula(self) -> "Hedef":
        if not ANAHTAR_KALIBI.match(self.anahtar or ""):
            raise HedefHatasi(
                f"hedef anahtari gecersiz: {self.anahtar!r}. Yalnizca kucuk "
                "harf, rakam, '-' ve '_' kullan (en fazla 32 karakter). Bu ad "
                "bir KLASOR adi olarak kullaniliyor.")
        if not CHEMBL_KALIBI.match((self.chembl_id or "").upper()):
            raise HedefHatasi(
                f"chembl_id gecersiz: {self.chembl_id!r} (ornek: CHEMBL203)")
        if not PDB_KALIBI.match(self.pdb_id or ""):
            raise HedefHatasi(
                f"pdb_id gecersiz: {self.pdb_id!r} (4 karakter, ornek: 1M17)")
        # Doldurulmamış şablon: biçim olarak geçerli ama var olmayan bir
        # hedefi gösterir. Burada söylenmezse hata ChEMBL 404'ü olarak
        # dakikalar sonra ve anlaşılmaz biçimde çıkar.
        doldurulmayan = [ad for ad, deger in (
            ("chembl_id", "CHEMBL0000"), ("pdb_id", "0XXX"),
            ("ad", "KISA_AD"), ("gen", "GEN_SIMGESI"))
            if str(getattr(self, ad, "")).upper() == deger]
        if doldurulmayan:
            raise HedefHatasi(
                "hedef tanimi doldurulmamis — su alanlar hala sablon degeri "
                f"tasiyor: {', '.join(doldurulmayan)}. Aciklama icin "
                "<dosya>.aciklama.txt dosyasina bak.")
        if self.ligand_resname is not None and not RESNAME_KALIBI.match(
                self.ligand_resname.upper()):
            raise HedefHatasi(
                f"ligand_resname gecersiz: {self.ligand_resname!r} "
                "(PDB HET kodu, 1-3 karakter; otomatik secim icin bos birak)")
        if self.zincir is not None and not ZINCIR_KALIBI.match(self.zincir):
            raise HedefHatasi(
                f"zincir gecersiz: {self.zincir!r} (tek karakter; otomatik "
                "secim icin bos birak)")
        for r in tuple(self.kilit_rezidu) + tuple(self.imza_hbond):
            if not REZIDU_KALIBI.match(str(r).upper()):
                raise HedefHatasi(
                    f"rezidu adi gecersiz: {r!r} (ornek: LEU694)")
        for h in self.koru_hetero:
            if not RESNAME_KALIBI.match(str(h).upper()):
                raise HedefHatasi(f"koru_hetero ogesi gecersiz: {h!r}")
        if self.kilit_rezidu and not self.kilit_rezidu_kaynagi:
            raise HedefHatasi(
                "kilit_rezidu verildiyse kilit_rezidu_kaynagi da yazilmali "
                "(ornek: 'literatur: Stamos 2002, PDB 1M17'). Kaynagi "
                "yazilmayan liste raporda literatur gibi gorunur.")
        return self

    @staticmethod
    def from_dict(veri: Dict[str, Any], kaynak: str = "json") -> "Hedef":
        if not isinstance(veri, dict):
            raise HedefHatasi("hedef tanimi bir JSON nesnesi olmali")
        gecerli = {f.name for f in fields(Hedef)}
        bilinmeyen = sorted(set(veri) - gecerli)
        if bilinmeyen:
            # Sessizce yoksaymak tehlikeli: "cns" yerine "CNS" yazilsa BBB
            # kapisi farkinda olmadan kapanirdi.
            raise HedefHatasi(
                f"taninmayan alan(lar): {bilinmeyen}. Gecerli alanlar: "
                f"{sorted(gecerli)}")
        temiz = dict(veri)
        temiz.pop("kaynak", None)
        for anahtar in ("kilit_rezidu", "koru_hetero"):
            if anahtar in temiz and temiz[anahtar] is not None:
                if isinstance(temiz[anahtar], str):
                    raise HedefHatasi(f"{anahtar} bir liste olmali")
                temiz[anahtar] = tuple(str(x).upper() for x in temiz[anahtar])
        for anahtar in ("chembl_id", "pdb_id"):
            if temiz.get(anahtar):
                temiz[anahtar] = str(temiz[anahtar]).upper()
        if temiz.get("ligand_resname"):
            temiz["ligand_resname"] = str(temiz["ligand_resname"]).upper()
        eksik = [a for a in ("anahtar", "ad", "chembl_id", "pdb_id")
                 if not temiz.get(a)]
        if eksik:
            raise HedefHatasi(f"zorunlu alan(lar) eksik: {eksik}")
        return Hedef(**temiz, kaynak=kaynak).dogrula()


# ---------------------------------------------------------------------------
# Gömülü katalog — her satır gerçek API ile doğrulandı (dosya başlığına bak).
# ---------------------------------------------------------------------------
_EGFR_LITERATUR = (
    "LEU694", "VAL702", "ALA719", "LYS721", "LEU764",
    "THR766", "GLN767", "MET769", "LEU820", "THR830", "ASP831",
)

KATALOG: Dict[str, Hedef] = {h.anahtar: h for h in (
    Hedef(
        anahtar="egfr", ad="EGFR", chembl_id="CHEMBL203", pdb_id="1M17",
        tam_ad="insan EGFR kinaz alanı", gen="EGFR",
        ligand_resname="AQ4", zincir="A",
        kontrol_smiles="C#Cc1cccc(Nc2ncnc3cc(OCCOC)c(OCCOC)cc23)c1",
        kontrol_adi="Erlotinib_control",
        kilit_rezidu=_EGFR_LITERATUR,
        kilit_rezidu_kaynagi="literatur (1M17 numaralandirmasi, Erlotinib cebi)",
        imza_hbond=("MET769", "THR830"),
        hastalik="Glioblastoma (GBM)", cns=True,
        deney_notu=(
            "In vitro: U87MG ve T98G hücre hatlarında MTT/CellTiter-Glo ile "
            "IC50; EGFR fosforilasyonu için Western blot (p-EGFR Tyr1068); "
            "kontrol olarak Erlotinib. Seçicilik: normal astrosit (NHA) "
            "karşılaştırması. BBB: PAMPA-BBB veya hCMEC/D3 geçirgenlik testi."),
        notlar=("Projenin doğrulanmış varsayılan hedefi: redocking RMSD 1.480 A, "
                "2497 reseptör atomu / 312 rezidü."),
    ),
    Hedef(
        anahtar="vegfr2", ad="VEGFR2", chembl_id="CHEMBL279", pdb_id="4ASD",
        tam_ad="insan VEGFR2 (KDR) kinaz alanı", gen="KDR",
        ligand_resname="BAX",
        hastalik="anjiyogeneze bağımlı solid tümörler", cns=False,
        notlar=("Ko-kristal ligand sorafenib (BAX), tip-II (DFG-out) bağlanma "
                "kipi. Tip-II cep yalnızca bu konformasyonda açıktır; sonuçlar "
                "bu yapıya koşulludur."),
    ),
    Hedef(
        anahtar="braf", ad="BRAF", chembl_id="CHEMBL5145", pdb_id="3OG7",
        tam_ad="insan BRAF V600E kinaz alanı", gen="BRAF",
        ligand_resname="032",
        hastalik="BRAF V600E mutant melanom", cns=False,
        notlar=("Yapı V600E ONKOJENİK MUTANTIDIR; yabanıl tip BRAF için uygun "
                "değildir. ChEMBL verisi ise mutant/yabanıl ayrımı yapmaz."),
    ),
    Hedef(
        anahtar="abl1", ad="ABL1", chembl_id="CHEMBL1862", pdb_id="2HYY",
        tam_ad="insan ABL1 tirozin kinaz alanı", gen="ABL1",
        ligand_resname="STI",
        hastalik="kronik miyeloid lösemi (KML)", cns=False,
        notlar=("İmatinib (STI) ko-kristali, DFG-out. Yapıda ligandın 4 kopyası "
                "var; zincir otomatik seçilir."),
    ),
    Hedef(
        anahtar="ache", ad="AChE", chembl_id="CHEMBL220", pdb_id="4EY7",
        tam_ad="insan asetilkolinesteraz", gen="ACHE",
        ligand_resname="E20",
        hastalik="Alzheimer hastalığı", cns=True,
        notlar=("Donepezil ko-kristali. Yapıda N-glikan (NAG/FUC) zincirleri "
                "vardır; ligand seçiminde şeker kalıntıları ayıklanır."),
    ),
    Hedef(
        anahtar="maob", ad="MAO-B", chembl_id="CHEMBL2039", pdb_id="2V5Z",
        tam_ad="insan monoamin oksidaz B", gen="MAOB",
        ligand_resname="SAG", koru_hetero=("FAD",),
        hastalik="Parkinson hastalığı", cns=True,
        notlar=("FAD kofaktörü reseptörde KORUNUR (katalitik cebin parçası) ama "
                "Vina kofaktörü RİJİT kabul eder. FAD, Cys397'ye kovalent "
                "bağlıdır; bu bağ modellenmez."),
    ),
    Hedef(
        anahtar="cdk2", ad="CDK2", chembl_id="CHEMBL301", pdb_id="1H1S",
        tam_ad="insan siklin bağımlı kinaz 2", gen="CDK2",
        ligand_resname="4SP",
        hastalik="hücre döngüsü bağımlı tümörler", cns=False,
        notlar=("Yapı siklin A ile kompleks ve Thr160 fosforile (TPO): "
                "modifiye rezidü reseptörde korunur, ligand sayılmaz."),
    ),
    Hedef(
        anahtar="parp1", ad="PARP1", chembl_id="CHEMBL3105", pdb_id="7KK4",
        tam_ad="insan PARP1 katalitik alanı", gen="PARP1",
        ligand_resname="09L",
        hastalik="BRCA-mutant meme/over tümörleri", cns=False,
        notlar="Nikotinamid cebine bağlanan inhibitör ko-kristali.",
    ),
    Hedef(
        anahtar="ca2", ad="CA II", chembl_id="CHEMBL205", pdb_id="3K34",
        tam_ad="insan karbonik anhidraz II", gen="CA2",
        ligand_resname="SUA", koru_hetero=("ZN",),
        hastalik="glokom / ödem", cns=False,
        notlar=("Katalitik Zn(II) reseptörde KORUNUR. Sülfonamid inhibitörleri "
                "çinkoya KOORDİNE olur; Vina bu metal koordinasyonunu doğru "
                "puanlamaz — skorlar bu hedefte yanıltıcı olabilir."),
    ),
)}

VARSAYILAN_ANAHTAR = "egfr"


# ---------------------------------------------------------------------------
# Çözümleme
# ---------------------------------------------------------------------------
def coz(istek: Optional[str] = None) -> Hedef:
    """Katalog anahtarı, 'CHEMBLxxx/PDBID' kısa biçimi veya JSON yolu çöz."""
    if istek is None or not str(istek).strip():
        return KATALOG[VARSAYILAN_ANAHTAR]
    ham = str(istek).strip()

    anahtar = ham.lower()
    if anahtar in KATALOG:
        return KATALOG[anahtar]

    m = KISA_BICIM.match(ham)
    if m:
        chembl, pdb = m.group(1).upper(), m.group(2).upper()
        return Hedef(
            anahtar=f"{chembl.lower()}-{pdb.lower()}",
            ad=chembl, chembl_id=chembl, pdb_id=pdb,
            tam_ad=f"{chembl} / PDB {pdb} (adi cevrimici dogrulamada doldurulur)",
            kaynak="kisa-bicim",
            notlar=("Kisa bicimle verildi: ko-kristal ligand, zincir, kilit "
                    "rezidu ve pozitif kontrol OTOMATIK belirlenir."),
        ).dogrula()

    yol = Path(ham).expanduser()
    if yol.suffix.lower() == ".json" or yol.exists():
        return json_oku(yol)

    raise HedefHatasi(
        f"hedef taninmadi: {ham!r}\n"
        f"  katalog: {', '.join(sorted(KATALOG))}\n"
        f"  kisa bicim: CHEMBL279/4ASD\n"
        f"  kendi tanimin: bir .json dosyasinin yolu "
        f"(sablon: python src/hedefler.py --sablon hedefim.json)")


def json_oku(yol: Path) -> Hedef:
    yol = Path(yol).expanduser()
    if not yol.exists():
        raise HedefHatasi(f"hedef tanim dosyasi yok: {yol}")
    try:
        veri = json.loads(yol.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise HedefHatasi(f"{yol}: gecersiz JSON ({exc})") from exc
    return Hedef.from_dict(veri, kaynak=f"json:{yol}")


def json_yaz(hedef: Hedef, yol: Path) -> Path:
    yol = Path(yol).expanduser()
    yol.parent.mkdir(parents=True, exist_ok=True)
    veri = hedef.to_dict()
    veri.pop("kaynak", None)
    yol.write_text(json.dumps(veri, indent=2, ensure_ascii=False) + "\n",
                   encoding="utf-8")
    return yol


SABLON = {
    "anahtar": "hedefim",
    "ad": "KISA_AD",
    "tam_ad": "hedefin tam adi (raporlarda gorunur)",
    "chembl_id": "CHEMBL0000",
    "pdb_id": "0XXX",
    "gen": "GEN_SIMGESI",
    "ligand_resname": None,
    "zincir": None,
    "kontrol_smiles": None,
    "kontrol_adi": None,
    "kilit_rezidu": [],
    "kilit_rezidu_kaynagi": "",
    "imza_hbond": [],
    "koru_hetero": [],
    "hastalik": "hangi hastalik baglami",
    "cns": False,
    "deney_notu": "",
    "notlar": "bilinen sinirlar (rapora yazilir)",
}

SABLON_ACIKLAMA = """\
# Alan alan ne demek:
#   anahtar     : klasor adi olur -> results/<anahtar>/... (kucuk harf, '-', '_')
#   chembl_id   : ASAMA 3'un egitim verisi bu hedeften cekilir
#   pdb_id      : ASAMA 4'un docking yapisi
#   gen         : HGNC gen simgesi. Verilirse cevrimici dogrulama bunu
#                 ChEMBL'in dondurdugu simgeyle KARSILASTIRIR; yanlis
#                 chembl_id sessizce gecmez.
#   ligand_resname : ko-kristal ligandin HET kodu. null -> otomatik secim
#                 (en cok agir atomlu, cozucu/kofaktor olmayan HET grubu).
#                 Ligand birden fazla HET koduna bolunmusse (ornek: 6LU7'deki
#                 kovalent peptit) otomatik secim YANLIS yapar; elle yaz.
#   zincir      : null -> ligandla en cok temas eden protein zinciri
#   kontrol_smiles : pozitif kontrol. null -> ko-kristal ligandin kendisi
#                 (o yapinin dogrulanmis baglayicisi)
#   kilit_rezidu : bos -> ligandin 4.5 A temas kabugundan otomatik.
#                 Elle yazarsan kilit_rezidu_kaynagi'ni da doldur.
#   imza_hbond  : bu rezidulerle kurulan H-bagi ayri kolonda raporlanir
#                 (ornek EGFR: MET769, THR830). Bos birakilabilir.
#   koru_hetero : reseptorde KALACAK kofaktorler (FAD, HEM, NAP...). Metal
#                 iyonlari zaten korunur.
#   cns         : true -> ASAMA 2 BBB kapisini uygular. false -> BBB yerine
#                 ilac-benzerligi (Lipinski+Veber, QED) kapisi uygulanir.
"""


def listele(ayrintili: bool = False) -> str:
    satirlar = ["Gomulu hedef katalogu:", ""]
    for a, h in sorted(KATALOG.items()):
        yildiz = " (varsayilan)" if a == VARSAYILAN_ANAHTAR else ""
        kapi = "BBB" if h.cns else "ilac-benzerligi"
        satirlar.append(f"  {a:<8s} {h.ad:<8s} {h.chembl_id:<12s} PDB {h.pdb_id}"
                        f"  kapi={kapi:<16s}{yildiz}")
        if ayrintili:
            satirlar.append(f"           {h.gorunur_ad} — {h.hastalik}")
            if h.notlar:
                satirlar.append(f"           not: {h.notlar}")
    satirlar += [
        "",
        "Katalogda olmayan hedef:  --hedef CHEMBL279/4ASD",
        "Kendi tanimin          :  --hedef hedefim.json",
        "Sablon (dosyaya)       :  python src/hedefler.py --sablon hedefim.json",
        "Sablon (ekrana)        :  python src/hedefler.py --sablon",
    ]
    return "\n".join(satirlar)


def _main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description="Hedef katalogu")
    # nargs="?": "--sablon hedefim.json" dosyaya yazar, yalin "--sablon"
    # ise EKRANA basar. Belgelerde `--sablon > hedefim.json` yazıyordu ve
    # deger zorunlu oldugu icin bu komut argparse hatasi veriyordu.
    ap.add_argument("--sablon", type=str, nargs="?", const="-", default=None,
                    metavar="DOSYA",
                    help="doldurulacak bos hedef tanimi; dosya adi "
                         "verilmezse ekrana basar")
    ap.add_argument("--ayrintili", action="store_true")
    ap.add_argument("--goster", type=str, default=None,
                    help="bir hedefi coz ve JSON olarak bas")
    args = ap.parse_args()

    if args.sablon == "-":
        # Boru hattina yonlendirilebilsin diye SADECE JSON basiliyor;
        # aciklama metni stderr'e gidiyor ki dosyayi kirletmesin.
        print(json.dumps(SABLON, indent=2, ensure_ascii=False))
        print(SABLON_ACIKLAMA, file=sys.stderr)
        return

    if args.sablon:
        yol = Path(args.sablon).expanduser()
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(
            json.dumps(SABLON, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
        aciklama = yol.with_suffix(yol.suffix + ".aciklama.txt")
        aciklama.write_text(SABLON_ACIKLAMA, encoding="utf-8")
        print(f"sablon yazildi : {yol}")
        print(f"aciklama       : {aciklama}")
        print("Doldurduktan sonra: python src/run_all.py --hedef " + str(yol))
        return

    if args.goster:
        print(json.dumps(coz(args.goster).to_dict(), indent=2, ensure_ascii=False))
        return

    print(listele(ayrintili=args.ayrintili))


if __name__ == "__main__":
    _main()
