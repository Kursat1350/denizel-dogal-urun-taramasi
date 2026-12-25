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


# Reseptorde KORUNAN heteroatomlarin metal iyonu olanlari (Y4, 25 Aralik
# 2026). `koru_hetero` kofaktor de tasiyabilir -- MAO-B'de FAD gibi; FAD
# metal DEGILDIR ve ona metal demek yayinlanan sayfaya yanlis bir cumle
# koyardi. Tek kaynak burasi: hem katalog listesi hem asama 7 bunu okur.
METAL_IYONLARI = frozenset({
    "ZN", "MG", "MN", "FE", "FE2", "FE3", "CU", "CU1", "CA",
    "NI", "CO", "CD", "HG", "NA", "K",
})


def korunan_metaller(hedef: "Hedef") -> Tuple[str, ...]:
    """Hedefin reseptorunde korunan METAL iyonlari (kofaktorler haric)."""
    return tuple(str(x).strip().upper()
                 for x in (hedef.koru_hetero or ())
                 if str(x).strip().upper() in METAL_IYONLARI)


# Metal koordinasyonu uyarisinin TEK METNI. Vina'nin puanlama islevi
# metale baglanmayi hesaba katmaz; bu olculdu (A50: ca2/ca9 redocking).
def metal_uyarisi(metaller: Tuple[str, ...]) -> str:
    if not metaller:
        return ""
    return (f"Bu hedefte metal iyonu ({', '.join(metaller)}) reseptörde "
            "korunuyor, ama METAL KOORDİNASYONU MODELLENMİYOR: Vina'nın "
            "puanlama işlevi metale bağlanmayı hesaba katmaz, bu yüzden "
            "mutlak kcal/mol bu hedefte yanıltıcıdır; referansla kıyas "
            "daha güvenilirdir.")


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
    # Referans ilacın ChEMBL kimliği. SMILES'in NEREDEN geldiği raporda
    # yazsın diye var: bir kıyas eşiği, kaynağı gösterilemiyorsa kıyas
    # eşiği değildir. Ko-kristalden türetilen kontrolde boş kalır.
    kontrol_chembl: Optional[str] = None
    kilit_rezidu: Tuple[str, ...] = ()     # boş -> temas kabuğundan otomatik
    kilit_rezidu_kaynagi: str = ""         # "literatur" | "" (otomatik)
    imza_hbond: Tuple[str, ...] = ()       # bu rezidülerle H-bağı ayrı raporlanır
    koru_hetero: Tuple[str, ...] = ()      # reseptörde KALACAK kofaktörler
    hastalik: str = ""                     # bu reseptörün BİLİNEN ilaç alanı
    # --- A26: glioblastomadaki rol, KAYNAKLI -------------------------------
    # NEDEN BU ALANLAR VAR: `hastalik` alanı kapakta "Hastalık" sütunu diye
    # basılıyordu ve site başka hastalıklara bakıyormuş gibi görünüyordu
    # (AChE "Alzheimer", BRAF "melanom", CA II "glokom"...). Oysa niyet
    # tek: katalogdaki reseptörler BEYİN TÜMÖRÜ çalışacak araştırmacılar
    # için. `hastalik` silinmedi -- o bilgi doğru ve kaynaklı, yalnızca
    # SORU değil. Sorulan soru "bu reseptör glioblastomada ne işe yarıyor"
    # ve cevabı artık ayrı bir alanda, kaynağıyla duruyor.
    #
    # gbm_rolu BOŞ ise: kaynaklı bir beyin tümörü gerekçesi BULUNAMADI.
    # Bu durumda hedef "yöntem örneği" diye işaretlenir. Kaynak bulunmadan
    # ne "ilgili" ne "ilgisiz" denir -- ikisi de uydurma olur.
    gbm_rolu: str = ""                     # tek cümle, kaynaklı
    gbm_kaynak: str = ""                   # yukarıdaki cümlenin kaynağı
    gbm_notu: str = ""                     # gerekçe yoksa: neden yok
    cns: bool = False                      # True -> BBB kapısı uygulanır
    # --- A3: KAPININ GEREKÇESİ, hedefin yanında ---------------------------
    # NEDEN BU ALAN VAR: `cns` tek başına bir evet/hayır. Aşama 2 ona bakıp
    # ya kan-beyin bariyeri kapısını ya ilaç-benzerliği kapısını uyguluyor,
    # ama o işaretin NEDEN öyle konduğu hiçbir yerde yazmıyordu. Amaç beyin
    # tümörü olduğu için, CNS olmayan hedefte çıkan "beyne geçiş ölçülmedi"
    # cümlesi okuyana unutulmuş bir ayar gibi görünüyordu (A3). Gerekçe
    # artık hedefin yanında duruyor; rapor, site, kapak ve arayüz onu
    # buradan okuyor -- metni üç yerde ayrı ayrı yazmak yerine.
    # BOŞSA: "gerekçesi YAZILMADI" denir. "Sebebi var ama yazmadık" ile
    # "sebebini kimse yazmamış" aynı şey değildir.
    kapi_gerekce: str = ""                 # tek cümle: bu kapı neden
    kapi_kaynak: str = ""                  # gerekçe literatüre dayanıyorsa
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
    def gbm_gerekceli(self) -> bool:
        """Bu hedefin KAYNAKLI bir glioblastoma gerekçesi var mı?"""
        return bool(self.gbm_rolu.strip())

    def gbm_rolu_metni(self, yan_etki: bool = False) -> str:
        """Kapakta/arayüzde gösterilecek metin -- boşluk BIRAKMADAN.

        NEDEN: gerekçe yoksa hücreyi boş bırakmak, okuyana "bilinmiyor" ile
        "yazılmamış" arasındaki farkı göstermez. Proje kuralı: hiçbir
        sınır gizlenmez, hiçbir boşluk tahminle doldurulmaz. Onun için
        gerekçesizlik AÇIKÇA yazılıyor.
        """
        if self.gbm_gerekceli:
            return self.gbm_rolu
        if yan_etki:
            return ("Beyin tümörü hedefi değil — adayların nörolojik yan "
                    "etkisini ölçmek için koşuyor.")
        return ("Kaynaklı beyin tümörü gerekçesi bulunamadı — yöntem örneği "
                "olarak duruyor.")

    @property
    def kapi_modu(self) -> str:
        """AŞAMA 2'nin eleme kapısı: CNS hedefinde BBB, değilse ilaç-benzerliği."""
        return "bbb" if self.cns else "ilac_benzeri"

    def kapi_gerekce_metni(self) -> str:
        """Kapı seçiminin gerekçesi -- boşluk BIRAKMADAN (A3).

        `gbm_rolu_metni` ile aynı kural: gerekçe yazılmamışsa hücreyi boş
        bırakmak, okuyana "sebebi yok" ile "sebebini kimse yazmamış"
        arasındaki farkı göstermez.
        """
        if self.kapi_gerekce.strip():
            return self.kapi_gerekce.strip()
        if self.cns:
            return ("Bu hedef beyin hedefi diye işaretli (cns=true), bu "
                    "yüzden ön eleme kan-beyin bariyeri kuralıyla "
                    "yapılıyor. İşaretin GEREKÇESİ yazılmadı.")
        return ("Bu hedef beyin hedefi diye işaretlenmedi (cns=false), bu "
                "yüzden ön eleme ilaç-benzerliği kuralıyla yapılıyor ve "
                "adayların beyne geçip geçemeyeceği ÖLÇÜLMÜYOR. İşaretin "
                "GEREKÇESİ yazılmadı.")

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
        if self.kaynak == "form" and self.anahtar not in KATALOG:
            # A27 TUZAGI. Formdan kurulan hedef daha diske YAZILMAMIS. Burada
            # anahtari dondurursek alt surec onu katalogda arar, bulamaz ve
            # "hedef taninmadi" der -- kullanici formu dogru doldurmusken,
            # dakikalar sonra, anlamsiz bir hatayla. Dogrusu: once
            # json_yaz(), sonra json_oku(); o zaman kaynak "json:<yol>" olur
            # ve bu dal hic calismaz.
            raise HedefHatasi(
                "Formdan kurulan hedef once bir .json dosyasina YAZILMALI "
                "(hedefler.json_yaz), sonra o dosyadan okunmali "
                "(hedefler.json_oku). Yazilmadan calistirilirsa alt surec "
                "bu hedefi bulamaz.")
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
        if self.kontrol_chembl and not CHEMBL_KALIBI.match(
                self.kontrol_chembl.upper()):
            raise HedefHatasi(
                f"kontrol_chembl gecersiz: {self.kontrol_chembl!r} "
                "(ornek: CHEMBL553)")
        if self.kontrol_chembl and not self.kontrol_smiles:
            # Kimlik var ama yapi yok: rapor "referans ilac" der, oysa
            # kontrol ko-kristalden turetilir. Sessiz bir yalan olurdu.
            raise HedefHatasi(
                "kontrol_chembl verildi ama kontrol_smiles verilmedi. "
                "Referans ilacin YAPISI olmadan kimligi tek basina bir "
                "kiyas esigi uretmez.")
        # A3: kapı gerekçesi bir YAYINA dayanıyorsa kaynağı da yazılmalı.
        # Kural kilit_rezidu/kilit_rezidu_kaynagi ile aynı: kaynağı
        # gösterilmeyen bir cümle raporda literatür gibi görünür. Yıl
        # geçmesi ("van Tellingen 2015") bunun ölçülebilir işareti.
        if (re.search(r"\b(19|20)\d{2}\b", self.kapi_gerekce or "")
                and not self.kapi_kaynak.strip()):
            raise HedefHatasi(
                "kapi_gerekce bir yayina atif yapiyor ama kapi_kaynak "
                "bos. Kaynagi gosterilmeyen bir gerekce raporda "
                "literatur gibi gorunur.")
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

# --- A28: uc yeni hedefin kilit rezidulari -----------------------------------
# NEDEN LISTE BURADA VE NEREDEN GELDI: bu uc liste EZBERDEN yazilmadi,
# ko-kristal yapinin KENDISINDEN olculdu (23 Aralik 2026). Olcum: ligandin
# herhangi bir atomuna 4.5 A'dan yakin butun rezidler, sonra bunlarin icinden
# cebin tanimlayici noktalari secildi (kapici, mentese, DFG, katalitik lizin,
# alfa-C glutamati; CA IX'ta cinko ucgeni ve Thr199/Thr200).
# Olculen tam listeler DUZELTILECEKLER A28'de duruyor; burada kisaltilmis
# hali var cunku kilit_rezidu "cebi tarif eden" listedir, temas listesi degil.
_PDGFRA_OLCULEN = (
    "LYS627", "GLU644", "MET648", "ILE672", "THR674", "CYS677",
    "CYS835", "ASP836", "PHE837",
)
_CDK6_OLCULEN = (
    "ILE19", "VAL27", "LYS43", "PHE98", "VAL101", "ASP104",
    "THR107", "GLN149", "ASP163",
)
# CDK4 ile CDK6 ayni cebi paylasir ama numaralandirma BES KAYIKTIR
# (CDK6 Val101 mentesesi = CDK4 Val96). Iki liste bu yuzden ayri; birinin
# numaralarini otekine uygulamak sessizce yanlis rezidu secerdi.
_CDK4_OLCULEN = (
    "ILE12", "VAL20", "LYS35", "PHE93", "VAL96", "ASP99",
    "THR102", "GLU144", "ASP158",
)
_CA9_OLCULEN = (
    "GLN92", "HIS94", "HIS96", "HIS119", "VAL121", "VAL131",
    "LEU198", "THR199", "THR200", "TRP209",
)

KATALOG: Dict[str, Hedef] = {h.anahtar: h for h in (
    Hedef(
        anahtar="egfr", ad="EGFR", chembl_id="CHEMBL203", pdb_id="1M17",
        tam_ad="insan EGFR kinaz alanı", gen="EGFR",
        ligand_resname="AQ4", zincir="A",
        kontrol_smiles="C#Cc1cccc(Nc2ncnc3cc(OCCOC)c(OCCOC)cc23)c1",
        kontrol_adi="Erlotinib_control", kontrol_chembl="CHEMBL553",
        kilit_rezidu=_EGFR_LITERATUR,
        kilit_rezidu_kaynagi="literatur (1M17 numaralandirmasi, Erlotinib cebi)",
        imza_hbond=("MET769", "THR830"),
        hastalik="Glioblastoma (GBM)", cns=True,
        kapi_gerekce=("EGFR glioblastoma hücresinin KENDİ zarında duran bir "
                      "reseptör; molekülün etki edebilmesi için tümör "
                      "dokusuna, yani kan-beyin bariyerinin arkasına geçmesi "
                      "gerekir. Bu yüzden ön eleme bariyer kuralıyla "
                      "yapılıyor."),
        gbm_rolu=("Glioblastomada en sık değişen büyüme sinyali: EGFR geni "
                  "çoğalması/mutasyonu sık görülür. SINIR: bugüne kadar "
                  "EGFR'yi hedefleyen ilaçlar GBM'de sağkalımı uzatmadı."),
        gbm_kaynak=("Le Rhun ve ark. 2019, Cancer Treat Rev 80:101896, "
                    "doi:10.1016/j.ctrv.2019.101896 (PubMed)"),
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
        kontrol_smiles="CNC(=O)c1ccccc1Sc1ccc2c(/C=C/c3ccccn3)n[nH]c2c1",
        kontrol_adi="Axitinib_control", kontrol_chembl="CHEMBL1289926",
        hastalik="anjiyogeneze bağımlı solid tümörler", cns=False,
        kapi_gerekce=("VEGFR2 tümör damarını döşeyen ENDOTEL hücresinin kan "
                      "tarafındaki yüzeyinde çalışır; molekülün hedefine "
                      "ulaşması için beyin dokusuna geçmesi şart değildir. "
                      "Glioblastomada damar sinyalini kesen bevasizumab bir "
                      "ANTİKORDUR — antikorlar sağlam bariyerden etkili "
                      "biçimde geçemez (van Tellingen ve ark. 2015) — buna "
                      "rağmen progresyonsuz sağkalımı uzatır (Le Rhun ve "
                      "ark. 2019); yani bu hedef kan tarafından "
                      "erişilebiliyor. İki olgudan bu sonucu çıkaran cümle "
                      "PROJENİN KENDİ YORUMUDUR, kaynaklar olguları ayrı "
                      "ayrı veriyor. SINIR: bariyer tümörün çekirdeğinde "
                      "sızdırır ama tümörün yayıldığı kenarda sağlam "
                      "bariyere benzer (van Tellingen ve ark. 2015); bu kapı "
                      "bariyerin önemsiz olduğu anlamına GELMEZ, adayların "
                      "beyne geçişi bu hedefte ÖLÇÜLMÜYOR."),
        kapi_kaynak=("Le Rhun ve ark. 2019, Cancer Treat Rev 80:101896, "
                     "doi:10.1016/j.ctrv.2019.101896; van Tellingen ve ark. "
                     "2015, Drug Resist Updat 19:1-12, "
                     "doi:10.1016/j.drup.2015.02.002 (ikisi de PubMed)"),
        gbm_rolu=("Glioblastoma yoğun damarlanan bir tümördür; damar "
                  "sinyalini kesen bevasizumab GBM'de progresyonsuz "
                  "sağkalımı uzatıyor. SINIR: genel sağkalımı uzatmıyor."),
        gbm_kaynak=("Le Rhun ve ark. 2019, Cancer Treat Rev 80:101896, "
                    "doi:10.1016/j.ctrv.2019.101896 (PubMed)"),
        notlar=("Ko-kristal ligand sorafenib (BAX), tip-II (DFG-out) bağlanma "
                "kipi. Tip-II cep yalnızca bu konformasyonda açıktır; sonuçlar "
                "bu yapıya koşulludur. Referans ilaç olarak AKSITINIB "
                "alınıyor (onaylı VEGFR2 inhibitörü, o da tip-II); yani "
                "referans, yapıdaki ko-kristal ligandın KENDİSİ DEĞİL. "
                "Aksitinib bu yapıya yerleştirilip kıyas eşiği olarak "
                "kullanılıyor."),
    ),
    Hedef(
        anahtar="braf", ad="BRAF", chembl_id="CHEMBL5145", pdb_id="3OG7",
        tam_ad="insan BRAF V600E kinaz alanı", gen="BRAF",
        ligand_resname="032",
        kontrol_smiles=("CCCS(=O)(=O)Nc1ccc(F)c(C(=O)c2c[nH]c3ncc(-c4ccc(Cl)"
                        "cc4)cc23)c1F"),
        kontrol_adi="Vemurafenib_control", kontrol_chembl="CHEMBL1229517",
        hastalik="BRAF V600E mutant melanom", cns=True,
        kapi_gerekce=("Beyin hedefi diye İŞARETLENDİ (Arat'ın kararı, "
                      "23 Aralık 2026; DUZELTILECEKLER A52), bu yüzden ön "
                      "eleme kan-beyin bariyeri kuralıyla yapılıyor. SEBEP: "
                      "BRAF hücrenin İÇİNDE çalışan bir kinazdır ve bu "
                      "hedefin glioblastoma gerekçesi kafatasının içindeki "
                      "bir tümörü gösteriyor; molekülün hedefine varması "
                      "için bariyerin arkasına geçmesi ŞART. Bunun "
                      "olabildiği biliniyor: BRAF V600E taşıyan yüksek "
                      "dereceli gliomda dabrafenib+trametinib hastaların "
                      "%33'ünde yanıt verdi (Wen ve ark. 2022), yani küçük "
                      "moleküller bu hedefe kafatasının içinde "
                      "ulaşabiliyor. SINIR: bu kapı aday havuzunu "
                      "KÜÇÜLTÜR — ölçülen kütüphanede bariyer kapısından "
                      "~%63, ilaç-benzerliği kapısından ~%80 molekül "
                      "geçiyor. Bu hedef henüz HİÇ KOŞMADI, yani seçim "
                      "yayınlanmış hiçbir sonucu değiştirmiyor."),
        kapi_kaynak=("Wen ve ark. 2022, Lancet Oncol 23(1):53-64 (ROAR "
                     "faz 2), doi:10.1016/S1470-2045(21)00578-7 (PubMed)"),
        gbm_rolu=("NADİR bir glioblastoma alt grubu: BRAF V600E taşıyan "
                  "yüksek dereceli gliomda dabrafenib+trametinib ile "
                  "hastaların %33'ünde yanıt alındı (45 hastanın 31'i "
                  "glioblastoma). Yalnızca mutasyonu taşıyanlar için."),
        gbm_kaynak=("Wen ve ark. 2022, Lancet Oncol 23(1):53-64 (ROAR "
                    "faz 2), doi:10.1016/S1470-2045(21)00578-7 (PubMed)"),
        notlar=("Yapı V600E ONKOJENİK MUTANTIDIR; yabanıl tip BRAF için uygun "
                "değildir. ChEMBL verisi ise mutant/yabanıl ayrımı yapmaz."),
    ),
    Hedef(
        anahtar="abl1", ad="ABL1", chembl_id="CHEMBL1862", pdb_id="2HYY",
        tam_ad="insan ABL1 tirozin kinaz alanı", gen="ABL1",
        ligand_resname="STI",
        kontrol_smiles=("Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc"
                        "(-c2cccnc2)n1"),
        kontrol_adi="Imatinib_control", kontrol_chembl="CHEMBL941",
        hastalik="kronik miyeloid lösemi (KML)", cns=False,
        kapi_gerekce=("Bu hedefin kaynaklı bir glioblastoma gerekçesi yok "
                      "(yöntem örneği olarak duruyor) ve beyin hedefi "
                      "işaretlenmedi; ön eleme ilaç-benzerliği kuralıyla "
                      "yapılıyor, beyne geçiş ÖLÇÜLMÜYOR. Glioblastomadaki "
                      "doğru akrabası PDGFRA katalogta ve orada bariyer "
                      "kapısı açık (A28)."),
        gbm_rolu="",
        gbm_notu=("ABL1 icin kaynakli bir glioblastoma gerekcesi "
                  "BULUNAMADI. Imatinib malign gliomda denendi, ama "
                  "gerekcesi PDGFR'ydi -- ABL1 degil; imatinib ikisini "
                  "birden tutuyor. Beyin tumorunde onemli olan aile uyesi "
                  "PDGFR. Bu hedef katalogta YONTEM ORNEGI olarak duruyor "
                  "(Arat'in 18 Aralik 2026 karari, DUZELTILECEKLER A26). "
                  "Kaynak: Reardon ve ark. 2008, Neuro Oncol 10(3):330-40, "
                  "doi:10.1215/15228517-2008-003 (PubMed). "
                  "A28 (23 Aralik 2026): o aile uyesi artik katalogta -- "
                  "`pdgfra`. Beyin tumoru calisiyorsan ABL1 yerine onu sec."),
        notlar=("İmatinib (STI) ko-kristali, DFG-out. Yapıda ligandın 4 kopyası "
                "var; zincir otomatik seçilir. Referans ilaç imatinibin "
                "KENDİSİ: yani kıyas eşiği aynı zamanda redocking "
                "doğrulamasının ligandı — eşik bu yüzden burada en "
                "güvenilir halinde."),
    ),
    Hedef(
        anahtar="ache", ad="AChE", chembl_id="CHEMBL220", pdb_id="4EY7",
        tam_ad="insan asetilkolinesteraz", gen="ACHE",
        ligand_resname="E20",
        kontrol_smiles="COc1cc2c(cc1OC)C(=O)C(CC1CCN(Cc3ccccc3)CC1)C2",
        kontrol_adi="Donepezil_control", kontrol_chembl="CHEMBL502",
        hastalik="Alzheimer hastalığı", cns=True,
        kapi_gerekce=("YAN ETKİ hedefi: asetilkolinesteraz beyin dokusunda "
                      "çalışır, bir adayın buradaki istenmeyen etkisi ancak "
                      "molekül bariyeri geçerse ortaya çıkar. Bu yüzden "
                      "bariyer kapısı açık — burada bariyeri geçebiliyor "
                      "olmak İYİ haber değildir, kontrol edilmesi gereken "
                      "şeydir."),
        gbm_rolu="",
        gbm_notu=("Beyin tumoru hedefi DEGIL. Katalogta yalnizca YAN ETKI "
                  "KONTROLU icin var: asetilkolinesteraz inhibisyonu "
                  "kolinerjik yan etki yapar, bu yuzden glioblastoma "
                  "adaylarinin buraya istenmeden baglanip baglanmadigi "
                  "olculuyor. Alzheimer ilaci ARANMIYOR."),
        notlar=("Donepezil ko-kristali. Yapıda N-glikan (NAG/FUC) zincirleri "
                "vardır; ligand seçiminde şeker kalıntıları ayıklanır."),
    ),
    Hedef(
        anahtar="maob", ad="MAO-B", chembl_id="CHEMBL2039", pdb_id="2V5Z",
        tam_ad="insan monoamin oksidaz B", gen="MAOB",
        ligand_resname="SAG", koru_hetero=("FAD",),
        kontrol_smiles="C[C@H](NCc1ccc(OCc2cccc(F)c2)cc1)C(N)=O",
        kontrol_adi="Safinamide_control", kontrol_chembl="CHEMBL396778",
        hastalik="Parkinson hastalığı", cns=True,
        kapi_gerekce=("YAN ETKİ hedefi: MAO-B beyin dokusunda çalışır, bir "
                      "adayın buradaki istenmeyen etkisi ancak molekül "
                      "bariyeri geçerse ortaya çıkar. Bu yüzden bariyer "
                      "kapısı açık — burada bariyeri geçebiliyor olmak İYİ "
                      "haber değildir, kontrol edilmesi gereken şeydir."),
        gbm_rolu="",
        gbm_notu=("Beyin tumoru hedefi DEGIL. Katalogta yalnizca YAN ETKI "
                  "KONTROLU icin var: MAO-B inhibisyonu norolojik ve "
                  "tansiyonla ilgili yan etki yapar, bu yuzden adaylarin "
                  "buraya istenmeden baglanip baglanmadigi olculuyor. "
                  "Parkinson ilaci ARANMIYOR."),
        notlar=("FAD kofaktörü reseptörde KORUNUR (katalitik cebin parçası) ama "
                "Vina kofaktörü RİJİT kabul eder. FAD, Cys397'ye kovalent "
                "bağlıdır; bu bağ modellenmez."),
    ),
    Hedef(
        anahtar="cdk2", ad="CDK2", chembl_id="CHEMBL301", pdb_id="1H1S",
        tam_ad="insan siklin bağımlı kinaz 2", gen="CDK2",
        ligand_resname="4SP",
        hastalik="hücre döngüsü bağımlı tümörler", cns=False,
        kapi_gerekce=("Bu hedefin kaynaklı bir glioblastoma gerekçesi yok "
                      "(yöntem örneği olarak duruyor) ve beyin hedefi "
                      "işaretlenmedi; beyne geçiş ÖLÇÜLMÜYOR. "
                      "Glioblastomadaki doğru akrabaları CDK4 ve CDK6 "
                      "katalogta ve ikisinde de bariyer kapısı açık (A28)."),
        gbm_rolu="",
        gbm_notu=("CDK2 icin kaynakli bir glioblastoma gerekcesi "
                  "BULUNAMADI. Glioblastomada bozulan hucre dongusu "
                  "kinazlari CDK4 ve CDK6 (CDKN2A/CCND2/CDK4/CDK6 yolagi "
                  "sik bozuk). Beyne gecen CDK4/6 inhibitoru tasariminda "
                  "CDK2 bilerek ANTI-HEDEF tutuluyor -- yani CDK2'yi "
                  "tutmamak istenen bir ozellik. Bu hedef katalogta "
                  "YONTEM ORNEGI olarak duruyor (Arat'in 18 Aralik 2026 "
                  "karari, DUZELTILECEKLER A26). Kaynak: Bronner ve ark. "
                  "2019, Bioorg Med Chem Lett 29(16):2294-2301, "
                  "doi:10.1016/j.bmcl.2019.06.021 (PubMed). "
                  "A28 (23 Aralik 2026): o iki uye artik katalogta -- "
                  "`cdk4` ve `cdk6`. Beyin tumoru calisiyorsan CDK2 "
                  "yerine onlari sec."),
        notlar=("Yapı siklin A ile kompleks ve Thr160 fosforile (TPO): "
                "modifiye rezidü reseptörde korunur, ligand sayılmaz. "
                "REFERANS İLAÇ YOK — bilerek: onaylı CDK inhibitörleri "
                "(palbosiklib, ribosiklib, abemasiklib) CDK4/6 hedefler, "
                "CDK2 değil. Uydurma bir 'referans' koymak yerine kontrol "
                "ko-kristal liganddan (4SP) türetiliyor; bu bir ilaç değil, "
                "bir araç bileşiğidir ve rapor bunu böyle yazar."),
    ),
    Hedef(
        anahtar="parp1", ad="PARP1", chembl_id="CHEMBL3105", pdb_id="7KK4",
        tam_ad="insan PARP1 katalitik alanı", gen="PARP1",
        ligand_resname="09L",
        kontrol_smiles=("O=C(c1cc(Cc2n[nH]c(=O)c3ccccc23)ccc1F)N1CCN(C(=O)"
                        "C2CC2)CC1"),
        kontrol_adi="Olaparib_control", kontrol_chembl="CHEMBL521686",
        hastalik="BRCA-mutant meme/over tümörleri", cns=True,
        kapi_gerekce=("Beyin hedefi diye İŞARETLENDİ (Arat'ın kararı, "
                      "23 Aralık 2026; DUZELTILECEKLER A52), bu yüzden ön "
                      "eleme kan-beyin bariyeri kuralıyla yapılıyor. SEBEP: "
                      "PARP1 hücre ÇEKİRDEĞİNDE çalışan bir DNA onarım "
                      "enzimidir ve glioblastomada temozolomidin bıraktığı "
                      "hasarı orada onarır; molekülün işini görmesi için "
                      "bariyerin arkasına geçmesi ŞART. Bu, kâğıt üstünde "
                      "bir kaygı değil ÖLÇÜLMÜŞ bir engeldir: fare glioma "
                      "modellerinde yeterli beyin geçişi etkinliğin ÖN "
                      "KOŞULU, ama bugüne dek geliştirilen PARP "
                      "inhibitörlerinin ÇOĞU bariyerdeki P-gp ve BCRP "
                      "pompaları yüzünden beyne az geçiyor (de Gooijer ve "
                      "ark. 2018). Bu yüzden beyin tümörü için ÖZELLİKLE "
                      "bariyeri geçsin diye tasarlanmış PARP1 "
                      "inhibitörleri yapılıyor (AZD9574; Staniszewska ve "
                      "ark. 2024). Kaynak 'çoğu' diyor, bu projenin "
                      "pozitif kontrolü OLAPARİBİ tek tek ölçmüyor: "
                      "olaparibin bu kapıdan geçip geçmediği hedef "
                      "koşunca GÖRÜLECEK, geçmezse bu bir yazılım hatası "
                      "değil bu ilaç sınıfının bilinen sorunudur. SINIR: "
                      "kapı aday havuzunu KÜÇÜLTÜR — ölçülen kütüphanede "
                      "bariyer kapısından ~%63, ilaç-benzerliği kapısından "
                      "~%80 molekül geçiyor. Bu hedef henüz HİÇ KOŞMADI."),
        kapi_kaynak=("de Gooijer ve ark. 2018, Mol Pharm 15(11):5236-5243, "
                     "doi:10.1021/acs.molpharmaceut.8b00742; Staniszewska "
                     "ve ark. 2024, Clin Cancer Res 30(7):1338-1351, "
                     "doi:10.1158/1078-0432.CCR-23-2094 (ikisi de PubMed)"),
        gbm_rolu=("Glioblastomanın standart kemoterapisi temozolomid DNA'da "
                  "hasar bırakıyor; PARP1 o hasarı onarıyor. PARP1 "
                  "inhibitörleri temozolomidin etkisini artırmak için "
                  "glioblastomada klinik denemelere alındı."),
        gbm_kaynak=("Miramova ve ark. 2024, Front Cell Dev Biol 12:1436563, "
                    "doi:10.3389/fcell.2024.1436563 (PubMed)"),
        notlar=("Nikotinamid cebine bağlanan inhibitör ko-kristali. Referans "
                "ilaç olaparib; ko-kristal ligand (09L) ondan farklı bir "
                "inhibitördür."),
    ),
    Hedef(
        anahtar="met", ad="c-MET", chembl_id="CHEMBL3717", pdb_id="2WGJ",
        tam_ad="insan c-MET (HGF reseptörü) kinaz alanı", gen="MET",
        ligand_resname="VGH", zincir="A",
        kontrol_smiles=("C[C@@H](Oc1cc(-c2cnn(C3CCNCC3)c2)cnc1N)c1c(Cl)ccc"
                        "(F)c1Cl"),
        kontrol_adi="Crizotinib_control", kontrol_chembl="CHEMBL601719",
        hastalik="MET-amplifiye glioblastoma; MET-değişimli NSCLC", cns=True,
        kapi_gerekce=("c-MET glioblastoma hücresinin KENDİ zarında duran bir "
                      "reseptör; etki için bariyerin arkasına geçmek "
                      "gerekir, bu yüzden bariyer kapısı açık. SINIR: "
                      "referans ilaç krizotinibin kendi beyin geçişi de "
                      "sınırlıdır (hedefin notuna bak), yani eşik de bu "
                      "sınırdan etkilenir."),
        gbm_rolu=("EGFR kapatılınca devreye giren telafi yolu: MET geni "
                  "çoğalması ya da füzyonu, hedeflenebilir bir "
                  "glioblastoma alt grubu olarak sayılıyor."),
        gbm_kaynak=("Le Rhun ve ark. 2019, Cancer Treat Rev 80:101896, "
                    "doi:10.1016/j.ctrv.2019.101896 (PubMed)"),
        deney_notu=(
            "In vitro: MET-amplifiye GBM hattı (ör. U87MG-MET veya hasta "
            "türevi MET-amp kültür) + MTT/CellTiter-Glo IC50; p-MET "
            "(Tyr1234/1235) Western blot. Kontrol olarak krizotinib. "
            "BBB: PAMPA-BBB — krizotinibin kendi BBB geçişi SINIRLIDIR, "
            "bu yüzden beyin hedefinde referans eşiği aşmak tek başına "
            "yetmez."),
        notlar=("2WGJ = krizotinibin (PF-02341066) c-MET kinaz alanına "
                "bağlı X-ışını yapısı, 2.0 A. Ko-kristal ligand (VGH) "
                "referans ilacın KENDİSİ, yani kıyas eşiği bu hedefte en "
                "güvenilir halinde. Yapı DFG-in / otoinhibe benzeri "
                "konformasyondadır; tip-II MET inhibitörleri için uygun "
                "değildir. GBM'de MET amplifikasyonu EGFR'ye kıyasla daha "
                "seyrektir — polifarmakoloji kesişiminde ikincil hedef "
                "olarak daha anlamlı."),
    ),
    Hedef(
        anahtar="ca2", ad="CA II", chembl_id="CHEMBL205", pdb_id="3K34",
        tam_ad="insan karbonik anhidraz II", gen="CA2",
        ligand_resname="SUA", koru_hetero=("ZN",),
        kontrol_smiles="CC(=O)Nc1nnc(S(N)(=O)=O)s1",
        kontrol_adi="Acetazolamide_control", kontrol_chembl="CHEMBL20",
        hastalik="glokom / ödem", cns=False,
        kapi_gerekce=("Bu hedefin bilinen ilaç alanı glokom/ödem; kaynaklı "
                      "bir glioblastoma gerekçesi yok (yöntem örneği) ve "
                      "beyin hedefi işaretlenmedi, beyne geçiş ÖLÇÜLMÜYOR. "
                      "Glioblastomadaki doğru akrabası CA IX katalogta ve "
                      "orada bariyer kapısı açık (A28); CA II ayrıca CA IX "
                      "adaylarının SEÇİCİLİK karşılaştırması için duruyor."),
        gbm_rolu="",
        gbm_notu=("CA II icin kaynakli bir glioblastoma gerekcesi "
                  "BULUNAMADI. Glioblastomada one cikan karbonik anhidraz "
                  "CA IX: hipoksi belirteci, GBM'de yuksek olmasi kisa "
                  "sagkalimla iliskili. CA II glokom/odem isoformudur. "
                  "Bu hedef katalogta YONTEM ORNEGI olarak duruyor "
                  "(Arat'in 18 Aralik 2026 karari, DUZELTILECEKLER A26). "
                  "Kaynak: Cetin ve ark. 2018, Neuropathology 38(5):457-462, "
                  "doi:10.1111/neup.12485 (PubMed). "
                  "A28 (23 Aralik 2026): CA IX artik katalogta -- `ca9`. "
                  "CA II yine de ise yariyor: bir CA IX adayinin CA II'ye "
                  "karsi SECICILIGI bu hedefle olculur."),
        notlar=("*** REDOCKING GEÇMEDİ — 23 Aralık 2026'da ÖLÇÜLDÜ. *** "
                "Asetazolamid kendi kristal pozuna geri oturmadı: en iyi "
                "skorlu poz 7.919 A sapmış, HİÇBİR poz 6.169 A'nın altına "
                "inmemiş, en iyi afinite 0.00 kcal/mol — yani Vina bu "
                "hedefte büsbütün başarısız. Aşama 4 kendiliğinden durur. "
                "Aşağıdaki metal uyarısı 9 Aralık'tan beri yazılıydı ama "
                "ÖLÇÜLMEMİŞTİ, çünkü bu hedef hiç koşmamıştı; ölçüm "
                "uyarının sandığından da kötü çıktı. CA IX (`ca9`) aynı "
                "testte 5.944 A verdi ve doğru pozu 4. sırada buldu, yani "
                "bu ikisinden DAHA İYİ olanı CA IX. "
                "GNINA İLE DE ÖLÇÜLDÜ (23 Aralık 2026) ve KURTULMADI: Vina'nın "
                "pozlarını GNINA puanlayınca üste çıkan poz yine 7.919 A "
                "(havuzda doğru poz yok, kurtarılamazdı); GNINA kendi "
                "aramasını yapınca doğru pozu BULUYOR (1.175 A) ama 4. "
                "sıraya koyuyor, ilk pozu 5.104 A. AYRICA: Vina bu hedefte "
                "dokuz pozun dokuzuna da 0.00 kcal/mol verdi — bu bir skor "
                "değil, skorun hesaplanamadığının işareti; ligand (SUA) ya "
                "da reseptör hazırlığında ayrı bir kusur olabilir, "
                "ÖLÇÜLMEDİ. "
                "Ayrıntı ve karar: DUZELTILECEKLER A50. "
                "Katalitik Zn(II) reseptörde KORUNUR. Sülfonamid inhibitörleri "
                "çinkoya KOORDİNE olur; Vina bu metal koordinasyonunu doğru "
                "puanlamaz — skorlar bu hedefte yanıltıcı olabilir. Referans "
                "ilaç asetazolamid de bir sülfonamiddir, yani EŞİĞİN KENDİSİ "
                "de aynı hatadan etkilenir: bu hedefte referansla kıyas, "
                "mutlak kcal/mol'den daha güvenilir ama yine de ihtiyatla "
                "okunmalı."),
    ),
    # -----------------------------------------------------------------------
    # A28 (23 Aralik 2026): ABL1, CDK2 ve CA II'nin DOGRU AKRABALARI.
    # A26'da olculen sey suydu: bu uc hedefin ucu de, glioblastomada gercekten
    # onemli olan bir protein ailesinin YANLIS uyesi. Dogru uyeler asagida.
    # Yanlis uyeler katalogtan CIKARILMADI -- "yontem ornegi" diye duruyorlar
    # ve gbm_notu'nda dogru akrabasini gosteriyorlar; artik o akraba da burada.
    # Her ucu de 23 Aralik 2026'da CANLI ChEMBL ve RCSB'ye karsi dogrulandi.
    # -----------------------------------------------------------------------
    Hedef(
        anahtar="pdgfra", ad="PDGFRA", chembl_id="CHEMBL2007", pdb_id="6JOL",
        tam_ad="insan PDGFRA kinaz alanı", gen="PDGFRA",
        ligand_resname="STI", zincir="A",
        kontrol_smiles=("Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc"
                        "(-c2cccnc2)n1"),
        kontrol_adi="Imatinib_control", kontrol_chembl="CHEMBL941",
        kilit_rezidu=_PDGFRA_OLCULEN,
        kilit_rezidu_kaynagi=("olculdu (6JOL ko-kristal temas kabugu 4.5 A, "
                              "23 Aralik 2026) + tip-II belirtecleri"),
        imza_hbond=("CYS677", "GLU644", "ASP836", "THR674"),
        hastalik="gastrointestinal stromal tümör (GIST); PDGFRA-değişimli "
                 "glioma", cns=True,
        kapi_gerekce=("PDGFRA tümör hücresinin kendi zarında duran bir "
                      "kinaz; etki için bariyerin arkasına geçmek gerekir, "
                      "bu yüzden bariyer kapısı açık."),
        gbm_rolu=("İmatinibin malign gliomda denenmesinin ASIL gerekçesi: "
                  "ilaç ABL1 ile PDGFR'yi birden tutuyor, glioma "
                  "tarafındaki hedef ise PDGFR. PDGFRA geni çoğalması "
                  "glioblastomanın tanımlı alt gruplarından birinde görülür."),
        gbm_kaynak=("Reardon ve ark. 2008, Neuro Oncol 10(3):330-40, "
                    "doi:10.1215/15228517-2008-003 (PubMed)"),
        deney_notu=(
            "In vitro: PDGFRA-amplifiye GBM hattı ya da hasta türevi kültür "
            "+ MTT/CellTiter-Glo IC50; p-PDGFRA (Tyr754) Western blot. "
            "Kontrol olarak imatinib. SINIR, deneyi tasarlarken bilinmeli: "
            "imatinibin malign gliomdaki klinik sonucu ZAYIFTI; bu hedef "
            "'işe yarayacağı kanıtlanmış' diye değil, 'glioma tarafındaki "
            "gerçek hedef bu' diye katalogta."),
        notlar=("6JOL = YABANIL TİP PDGFRA kinaz alanı + imatinib, 1.90 A. "
                "Ko-kristal ligand (STI) referans ilacın KENDİSİ, yani kıyas "
                "eşiği bu hedefte en güvenilir hâlinde. "
                "DÜRÜSTLÜK NOTU: bu yapı RCSB'de 'To be published' "
                "durumunda — çökeltilmiş ama makalesi yok (23 Aralık 2026'da "
                "bakıldı). Makalesi olan PDGFRA+ilaç yapılarının hepsi "
                "T674I DİRENÇ MUTANTI (8PQH avapritinib, Nat Commun 2024; "
                "9GZH ponatinib türevi, J Med Chem 2025). Genel bir tarama "
                "için direnç mutantını varsayılan yapmak yanlış olurdu, bu "
                "yüzden yabanıl tip seçildi ve yapının makalesizliği burada "
                "yazıyor. "
                "Bağlanma kipi TİP-II (DFG-out): ölçülen H-bağı adayları "
                "Cys677 menteşe NH (2.88 A), Asp836 DFG omurga NH (2.94 A), "
                "Glu644 alfa-C (3.00 A) ve kapıcı Thr674 OG1 (3.00 A). "
                "Tip-II cep yalnızca bu konformasyonda açıktır; sonuçlar bu "
                "yapıya koşulludur. "
                "REDOCKING DOĞRULANDI (23 Aralık 2026, WSL): imatinib kendi "
                "kristal pozuna RMSD 0.505 A ile geri oturdu — eşik 2.0 A, "
                "yani protokol bu hedefte GEÇERLİ ve katalogtaki en temiz "
                "redocking sonucu bu. Vina skoru -12.25 kcal/mol. "
                "EĞİTİM VERİSİ SINIRI: ChEMBL'de IC50/Ki/Kd kaydı 1743 "
                "(23 Aralık 2026) — katalogtaki EN AZ veriye sahip iki "
                "hedeften biri (karşılaştırma: EGFR 30661, CA IX 8298, "
                "CDK2 5367). Aşama 3'ün modeli bu hedefte daha az veriyle "
                "eğitiliyor; sıralama buna göre okunmalı."),
    ),
    Hedef(
        anahtar="cdk6", ad="CDK6", chembl_id="CHEMBL2508", pdb_id="5L2S",
        tam_ad="insan siklin bağımlı kinaz 6", gen="CDK6",
        ligand_resname="6ZV", zincir="A",
        kontrol_smiles=("CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)"
                        "c5c4)n3)nc2)CC1"),
        kontrol_adi="Abemaciclib_control", kontrol_chembl="CHEMBL3301610",
        kilit_rezidu=_CDK6_OLCULEN,
        kilit_rezidu_kaynagi=("olculdu (5L2S ko-kristal temas kabugu 4.5 A, "
                              "23 Aralik 2026)"),
        imza_hbond=("VAL101", "LYS43"),
        hastalik="hormon reseptörü pozitif meme kanseri", cns=True,
        kapi_gerekce=("CDK6 hücre İÇİNDE, bölünme döngüsünü süren bir "
                      "kinazdır; etki için bariyerin arkasına geçmek "
                      "gerekir, bu yüzden bariyer kapısı açık."),
        gbm_rolu=("Glioblastomada sık bozulan hücre döngüsü yolağının "
                  "hedeflenebilir ucu: CDKN2A kaybı / CCND2 ve CDK4-CDK6 "
                  "çoğalması. Beyne geçen CDK4/6 inhibitörü tasarımı bu "
                  "ikiliyi hedefler; CDK2 o tasarımda bilerek ANTİ-HEDEF "
                  "tutulur."),
        gbm_kaynak=("Bronner ve ark. 2019, Bioorg Med Chem Lett "
                    "29(16):2294-2301, doi:10.1016/j.bmcl.2019.06.021 "
                    "(PubMed)"),
        deney_notu=(
            "In vitro: RB1-sağlam GBM hattı (RB1 kaybında CDK4/6 inhibisyonu "
            "etkisizdir — hat seçimi bu yüzden kritik) + MTT/CellTiter-Glo "
            "IC50; p-RB (Ser807/811) Western blot. Kontrol olarak "
            "abemasiklib. BBB: PAMPA-BBB; abemasiklibin kendisi beyne geçen "
            "CDK4/6 inhibitörüdür, yani bu hedefte referans hem aktivite hem "
            "geçirgenlik için anlamlı bir eşiktir."),
        notlar=("5L2S = insan CDK6 + ABEMASİKLİB, 2.27 A (Chen ve ark. 2016, "
                "Mol Cancer Ther 15:2273, PMID 27496135). Ko-kristal ligand "
                "(6ZV) referans ilacın KENDİSİ. Abemasiklib bilerek seçildi: "
                "onaylı üç CDK4/6 inhibitöründen BEYNE GEÇENİ odur "
                "(palbosiklib 5L2I ve ribosiklib 5L2T yapıları da var ama "
                "beyin tümörü için uygun referans değiller). "
                "Ölçülen H-bağı adayları: Val101 menteşe karbonili (2.95 A) "
                "ve katalitik Lys43 NZ (2.91 A); kapıcı Phe98 cebin "
                "tabanında. "
                "Yolağın öbür yarısı CDK4 ve o da katalogta: `cdk4` "
                "(7SJ3, aynı ilaç). CDK4/6 inhibitörleri ikisini birden "
                "tutar; ikisini ayrı hedef tutmak, bir adayın hangisine "
                "daha iyi bağlandığını görmeyi sağlar. "
                "REDOCKING DOĞRULANDI (23 Aralık 2026, WSL): RMSD 1.510 A, "
                "eşik 2.0 A -> GEÇTİ. Vina skoru -10.85 kcal/mol. "
                "PDGFRA'nın 0.505 A'sı kadar temiz değil ama eşiğin "
                "altında. "
                "EĞİTİM VERİSİ SINIRI: ChEMBL'de IC50/Ki/Kd kaydı 1384 "
                "(23 Aralık 2026) — katalogtaki EN AZ veri. Aşama 3 modeli "
                "bu hedefte en zayıf eğitilen modeldir."),
    ),
    Hedef(
        anahtar="cdk4", ad="CDK4", chembl_id="CHEMBL331", pdb_id="7SJ3",
        tam_ad="insan siklin bağımlı kinaz 4 (siklin D3 ile kompleks)",
        gen="CDK4",
        ligand_resname="6ZV", zincir="A",
        kontrol_smiles=("CCN1CCN(Cc2ccc(Nc3ncc(F)c(-c4cc(F)c5nc(C)n(C(C)C)"
                        "c5c4)n3)nc2)CC1"),
        kontrol_adi="Abemaciclib_control", kontrol_chembl="CHEMBL3301610",
        kilit_rezidu=_CDK4_OLCULEN,
        kilit_rezidu_kaynagi=("olculdu (7SJ3 ko-kristal temas kabugu 4.5 A, "
                              "23 Aralik 2026)"),
        imza_hbond=("VAL96", "LYS35"),
        hastalik="hormon reseptörü pozitif meme kanseri", cns=True,
        kapi_gerekce=("CDK4 hücre İÇİNDE, bölünme döngüsünü süren bir "
                      "kinazdır; etki için bariyerin arkasına geçmek "
                      "gerekir, bu yüzden bariyer kapısı açık."),
        gbm_rolu=("Glioblastomada sık bozulan hücre döngüsü yolağının öbür "
                  "ucu: CDKN2A kaybı / CCND2 ve CDK4-CDK6 çoğalması. CDK4 "
                  "bu ikilinin GBM'de en sık çoğalan üyesidir."),
        gbm_kaynak=("Bronner ve ark. 2019, Bioorg Med Chem Lett "
                    "29(16):2294-2301, doi:10.1016/j.bmcl.2019.06.021 "
                    "(PubMed)"),
        deney_notu=(
            "CDK6 ile AYNI deney kurgusu (RB1-sağlam hat, p-RB Western "
            "blot, abemasiklib kontrolü). İkisi ayrı hedef olarak "
            "koşturulduğunda asıl soru şu: aday hangisine daha iyi "
            "bağlanıyor? Çapraz karşılaştırma sekmesi bu soruyu cevaplar."),
        notlar=("7SJ3 = CDK4 + siklin D3 + ABEMASİKLİB, 2.51 A (Chen ve "
                "ark. 2022, NPJ Breast Cancer; RCSB birincil atfı). "
                "Ko-kristal ligand (6ZV) referans ilacın KENDİSİ, CDK6 "
                "yapısındakiyle AYNI ligand — iki hedefin kıyas eşiği bu "
                "yüzden birbiriyle karşılaştırılabilir. "
                "Yapı İKİ ZİNCİRLİDİR: A = CDK4, B = siklin D3. Kinaz tek "
                "başına aktif değildir, siklin olmadan kristalleşmez; "
                "zincir A kullanılıyor ve siklin reseptöre DAHİL DEĞİL. "
                "Bu, cebin siklinle temas eden kenarının modellenmediği "
                "anlamına gelir — CDK6 yapısında (5L2S) bu sorun yok, "
                "orası tek zincir. "
                "Ölçülen H-bağı adayları: Val96 menteşe karbonili (3.06 A) "
                "ve katalitik Lys35 NZ (3.06 A); kapıcı Phe93. CDK6'nın "
                "Val101/Lys43/Phe98 üçlüsünün tam karşılığı, numaralandırma "
                "BEŞ KAYIK. "
                "REDOCKING DOĞRULANDI (23 Aralık 2026, WSL): RMSD 1.711 A, "
                "eşik 2.0 A -> GEÇTİ, ama EŞİĞE EN YAKIN olan bu. "
                "Vina skoru -11.46 kcal/mol. Muhtemel sebep yukarıda "
                "yazan siklin kenarının modellenmemiş olması; CDK6 aynı "
                "ligandla 1.510 A veriyor. Bu hedefin pozlarını CDK6'ya "
                "göre daha ihtiyatlı oku. "
                "EĞİTİM VERİSİ SINIRI: ChEMBL'de IC50/Ki/Kd kaydı 2294 "
                "(23 Aralık 2026) — CDK6'dan (1384) fazla, ama katalogtaki "
                "eski hedeflerin hepsinden az."),
    ),
    Hedef(
        anahtar="ca9", ad="CA IX", chembl_id="CHEMBL3594", pdb_id="3IAI",
        tam_ad="insan karbonik anhidraz IX katalitik alanı", gen="CA9",
        ligand_resname="AZM", zincir="A", koru_hetero=("ZN",),
        kontrol_smiles="CC(=O)Nc1nnc(S(N)(=O)=O)s1",
        kontrol_adi="Acetazolamide_control", kontrol_chembl="CHEMBL20",
        kilit_rezidu=_CA9_OLCULEN,
        kilit_rezidu_kaynagi=("olculdu (3IAI ko-kristal temas kabugu 4.5 A, "
                              "23 Aralik 2026)"),
        imza_hbond=("THR199", "THR200", "HIS94", "HIS96", "HIS119"),
        hastalik="hipoksik solid tümörler", cns=True,
        kapi_gerekce=("CA IX'un katalitik alanı hücre DIŞINDA durur, yani "
                      "adayın hücre zarını geçmesi gerekmez — ama beyin "
                      "tümörüne ulaşması için kan-beyin bariyerini yine de "
                      "geçmesi gerekir; bu yüzden bariyer kapısı açık."),
        gbm_rolu=("Hipoksi belirteci: glioblastomada CA IX'un yüksek olması "
                  "kısa sağkalımla ilişkili bulundu. Tümörün oksijensiz "
                  "kalan bölgelerinde asit dengesini tutan enzim."),
        gbm_kaynak=("Cetin ve ark. 2018, Neuropathology 38(5):457-462, "
                    "doi:10.1111/neup.12485 (PubMed)"),
        deney_notu=(
            "In vitro: GBM hattını HİPOKSİDE (%1 O2) büyüt — CA IX "
            "normokside eksprese EDİLMEZ, normokside ölçüm yapmak hedefi "
            "ıskalar. Enzim inhibisyonu için durmuş akış CO2 hidrasyon "
            "deneyi; hücre tarafında hipoksik CA IX Western blot. Kontrol "
            "olarak asetazolamid. SEÇİCİLİK ŞART: CA II her yerde bulunur, "
            "bir CA IX adayının CA II'ye karşı seçiciliği ölçülmeden "
            "anlamlı değildir — katalogtaki `ca2` hedefi tam da bu "
            "karşılaştırma için kullanılabilir."),
        notlar=("3IAI = tümörle ilişkili insan CA IX'un KATALİTİK ALANI + "
                "asetazolamid, 2.20 A (Alterio ve ark. 2009, PNAS "
                "106:16233, doi:10.1073/pnas.0908301106). Ko-kristal ligand "
                "(AZM) referans ilacın KENDİSİ. Yapı dört zincir içerir "
                "(A-D); zincir A kullanılıyor. "
                "Katalitik Zn(II) reseptörde KORUNUR. "
                "CA II İLE AYNI UYARI, aynı sebeple: sülfonamid "
                "inhibitörleri çinkoya KOORDİNE olur, Vina bu metal "
                "koordinasyonunu doğru puanlamaz — mutlak kcal/mol bu "
                "hedefte yanıltıcıdır. Referans asetazolamid de bir "
                "sülfonamiddir, yani eşiğin kendisi de aynı hatadan "
                "etkilenir; referansla KIYAS, mutlak skordan daha "
                "güvenilirdir ama yine de ihtiyatla okunmalı. "
                "Ölçülen polar temaslar: Thr199 OG1 (2.75 A), Thr200 OG1 "
                "(2.84 A) ve çinko üçgeni His94 / His96 / His119 "
                "(3.16-3.47 A). "
                "ÖNEMLİ FARK: CA IX hücre YÜZEYİNDE, katalitik alanı "
                "HÜCRE DIŞINDA duran bir enzimdir. Yani adayın hücre zarını "
                "geçmesi gerekmez — ama beyin tümörüne ulaşması için kan-"
                "beyin bariyerini yine de geçmesi gerekir, bu yüzden CNS "
                "kapısı açık (cns=True). "
                "*** REDOCKING GEÇMEDİ — BU HEDEF KOŞMAYA HAZIR DEĞİL. *** "
                "23 Aralık 2026'da WSL'de ölçüldü: asetazolamid kendi "
                "kristal pozuna geri OTURMADI. En iyi SKORLU poz 5.944 A "
                "sapmış (eşik 2.0 A), skoru yalnızca -6.55 kcal/mol. "
                "Yukarıdaki metal uyarısının ÖLÇÜLMÜŞ hâli budur: Vina "
                "doğru pozu buluyor (9 pozdan 4. sıradaki 1.813 A) ama "
                "çinko koordinasyonunu puanlayamadığı için onu en üste "
                "koyamıyor. Yani sorun arama değil, SKORLAMA. "
                "Aşama 4 bu yüzden bu hedefte KENDİLİĞİNDEN DURUR; koşmak "
                "isteyen `--continue-on-redock-fail` demek zorunda ve "
                "çıkan sıralamanın doğrulanmamış bir protokolden geldiğini "
                "bilmek zorunda. "
                "BU, YENİ HEDEFİN KUSURU DEĞİL, AİLENİN SINIRI: aynı ölçüm "
                "katalogtaki `ca2` için de yapıldı ve o DAHA KÖTÜ çıktı "
                "(üst poz 7.919 A, hiçbir pozu 6.169 A'nın altına inmedi, "
                "en iyi afinite 0.00 kcal/mol — yani Vina orada büsbütün "
                "başarısız). CA IX en azından doğru pozu buluyor. "
                "*** GNINA BU HEDEFİ KURTARDI (23 Aralık 2026, ölçüldü). *** "
                "Çinkoyu bilen puanlayıcıyla ölçüldü ve iki yoldan da geçti: "
                "(1) Vina'nın dokuz pozunu GNINA puanlayınca CNNscore doğru "
                "pozu (1.813 A) EN ÜSTE aldı — 0.880'e karşı yanlış pozlarda "
                "0.10-0.18, yani ayrım kıl payı değil; (2) GNINA kendi pozunu "
                "arayınca ilk poz 0.989 A çıktı, Vina'nın en iyisinden de iyi. "
                "UYARI, ÖNEMLİ: GNINA'nın İKİ ölçüsü aynı şeyi söylemiyor. "
                "CNNscore (poz kalitesi) doğru pozu buldu, CNNaffinity "
                "(bağlanma gücü) YANLIŞ pozu üste koydu (3.967 A). Aşama 6 şu "
                "an ikisini de konsensüs bileşeni kullanıyor; bu hedefte "
                "CNNaffinity'ye güvenmek yanlış pozu ödüllendirir. "
                "Ölçüm TEK tohumla (42), TEK ligandla, bir kez yapıldı: "
                "'GNINA bu aileyi çözdü' demeye yetmez. "
                "Aşama 4 HÂLÂ duruyor; kapının GNINA ile koşup koşmayacağı "
                "Arat'ın kararını bekliyor. "
                "Ayrıntı ve karar: DUZELTILECEKLER A50."),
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


def anahtar_uret(ad: str, chembl_id: str = "") -> str:
    """Kullanicinin yazdigi kisa addan KLASOR adi uret.

    NEDEN DIKKATLI: bu ad bir klasor adi olarak kullaniliyor. Elden gelise
    guzel gorunen bir ad ("EGFR deneme #2") dosya sisteminde ise yaramaz,
    ustelik katalogdaki bir anahtarla CAKISIRSA kullanicinin kosusu baska
    bir hedefin klasorune yazar ve iki hedefin sonuclari birbirine karisir.
    Projenin en temel sozu buna aykiri olurdu.

    Cakisma olursa ChEMBL kimligi ekleniyor: sonuc hala tahmin edilebilir
    (ayni girdi hep ayni anahtari verir) ve kullaniciya ne yapildigi
    soyleniyor.
    """
    taban = re.sub(r"[^a-z0-9_-]+", "-", (ad or "").strip().lower())
    taban = taban.strip("-_")[:32].rstrip("-_")
    if not taban or not ANAHTAR_KALIBI.match(taban):
        taban = "hedefim"
    if taban in KATALOG:
        ek = re.sub(r"[^a-z0-9]+", "", (chembl_id or "").lower()) or "ozel"
        taban = f"{taban[:32 - len(ek) - 1]}-{ek}"
    return taban


def formdan(*, ad: str, chembl_id: str, pdb_id: str, gen: str = "",
            cns: bool = False, tam_ad: str = "",
            kontrol_smiles: Optional[str] = None,
            kontrol_adi: Optional[str] = None,
            kontrol_chembl: Optional[str] = None,
            ligand_resname: Optional[str] = None,
            zincir: Optional[str] = None,
            gbm_rolu: str = "", gbm_kaynak: str = "",
            anahtar: Optional[str] = None) -> Hedef:
    """Arayuzdeki formdan bir Hedef kur ve DOGRULA (A27).

    Bu fonksiyon, komut satirindaki `--hedef hedefim.json` yolunun
    arayuzdeki karsiligidir. Dogrulama AYNI dogrulamadir (`Hedef.dogrula`):
    arayuz kendine ayri, gevsek bir kontrol yazmiyor — yazsaydi iki yol
    farkli seyleri kabul eder, komut satirinda calisan bir tanim arayuzde
    reddedilir (ya da tersi) olurdu.

    Bos birakilan alanlar None olarak gecer, yani "otomatik belirlenecek"
    demektir; bos metin ("") ile None'u ayirmak onemli, cunku dogrulama
    bos metni gecersiz bir deger sayar.
    """
    def _bos_none(v: Optional[str]) -> Optional[str]:
        s = (v or "").strip()
        return s or None

    rol = (gbm_rolu or "").strip()
    kaynak_c = (gbm_kaynak or "").strip()
    # Kaynaksiz bir rol cumlesi raporda literatur gibi gorunur. Katalogdaki
    # hedeflerde bu kural zaten var (kilit_rezidu / kilit_rezidu_kaynagi);
    # kullanicinin yazdigi rol icin de ayni kural isliyor.
    if rol and not kaynak_c:
        raise HedefHatasi(
            "Rol açıklaması yazdın ama kaynağını yazmadın. Kaynağı "
            "gösterilmeyen bir cümle raporda literatür gibi görünür. "
            "Ya kaynağı yaz (örnek: 'Le Rhun ve ark. 2019, Cancer Treat "
            "Rev 80:101896') ya da rol kutusunu boş bırak.")

    h = Hedef(
        anahtar=(anahtar or anahtar_uret(ad, chembl_id)),
        ad=(ad or "").strip(),
        chembl_id=(chembl_id or "").strip().upper(),
        pdb_id=(pdb_id or "").strip(),
        tam_ad=(tam_ad or "").strip(),
        gen=(gen or "").strip(),
        cns=bool(cns),
        ligand_resname=_bos_none(ligand_resname),
        zincir=_bos_none(zincir),
        kontrol_smiles=_bos_none(kontrol_smiles),
        kontrol_adi=_bos_none(kontrol_adi),
        kontrol_chembl=_bos_none(kontrol_chembl),
        gbm_rolu=rol,
        gbm_kaynak=kaynak_c,
        gbm_notu=("" if rol else
                  "Bu hedefi kullanıcı kendisi ekledi; glioblastomadaki rolü "
                  "için kaynaklı bir gerekçe girilmedi."),
        kaynak="form",
        notlar=("Arayüzdeki formdan eklendi. Ko-kristal ligand, zincir ve "
                "kilit rezidüler verilmediyse OTOMATİK belirlenir."),
    )
    if not h.ad:
        raise HedefHatasi(
            "Kısa ad boş. Bu ad ekranda ve raporlarda görünüyor "
            "(örnek: EGFR).")
    return h.dogrula()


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
    "hastalik": "bu reseptorun BILINEN ilac alani",
    # A26: kendi hedefini tanimlayan da glioblastomadaki rolu yazabilsin.
    # Bos birakmak serbesttir -- o zaman "gerekce bulunamadi" diye
    # isaretlenir, sessizce ilgiliymis gibi gosterilmez.
    "gbm_rolu": "",
    "gbm_kaynak": "",
    "gbm_notu": "",
    "cns": False,
    # A3: kapinin gerekcesi. Bos birakilabilir -- o zaman "gerekcesi
    # yazilmadi" diye isaretlenir, sessizce dogru bir sebep varmis gibi
    # gosterilmez.
    "kapi_gerekce": "",
    "kapi_kaynak": "",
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
#   kapi_gerekce: yukaridaki isaret NEDEN boyle konuldu (tek cumle).
#                 Rapora, siteye ve arayuze oldugu gibi gecer. Bos
#                 birakilirsa "gerekcesi yazilmadi" yazar. Cumle bir
#                 yayina dayaniyorsa (icinde yil geciyorsa) kapi_kaynak
#                 ZORUNLUDUR.
#   kapi_kaynak : gerekcenin kaynagi (ornek: "Le Rhun ve ark. 2019, ...").
"""


def listele(ayrintili: bool = False) -> str:
    satirlar = ["Gomulu hedef katalogu:", ""]
    for a, h in sorted(KATALOG.items()):
        yildiz = " (varsayilan)" if a == VARSAYILAN_ANAHTAR else ""
        kapi = "BBB" if h.cns else "ilac-benzerligi"
        satirlar.append(f"  {a:<8s} {h.ad:<8s} {h.chembl_id:<12s} PDB {h.pdb_id}"
                        f"  kapi={kapi:<16s}{yildiz}")
        if ayrintili:
            satirlar.append(f"           {h.gorunur_ad}")
            # A26: once glioblastomadaki rol, sonra bilinen ilac alani.
            satirlar.append(f"           GBM'deki rolu: "
                            f"{h.gbm_rolu_metni()}")
            if h.gbm_kaynak:
                satirlar.append(f"           kaynak: {h.gbm_kaynak}")
            if h.gbm_notu:
                satirlar.append(f"           gerekce notu: {h.gbm_notu}")
            # A3: kapi neden o kapi -- katalogu okuyan burada gorsun.
            satirlar.append(f"           kapi gerekcesi: "
                            f"{h.kapi_gerekce_metni()}")
            if h.kapi_kaynak:
                satirlar.append(f"           kapi kaynagi: {h.kapi_kaynak}")
            if h.hastalik:
                satirlar.append(f"           bilinen ilac alani: "
                                f"{h.hastalik}")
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
