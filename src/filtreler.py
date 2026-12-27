#!/usr/bin/env python3
"""
FİLTRELER — ilaç benzerliği kuralları, yapısal uyarılar, doğal ürün skorları
============================================================================

Bu modül, bir molekülün ADMET/ilaç-benzerliği ETİKETLERİNİ hesaplar.

┌──────────────────────────────────────────────────────────────────────┐
│ EN ÖNEMLİ KURAL: BURADAKİ HİÇBİR FİLTRE MOLEKÜL ELEMEZ.              │
│ Hepsi ETİKETTİR. Eleyen tek kapı AŞAMA 2'dedir (CNS hedeflerinde BBB │
│ kural kapısı + ML BBB modeli, CNS dışı hedeflerde Lipinski + Veber). │
└──────────────────────────────────────────────────────────────────────┘

NEDEN ELEMİYORLAR — ÖLÇÜLDÜ, TAHMİN DEĞİL (18 Aralık 2026; Veber satırı
26 Aralık 2026'da A64 ile yeniden ölçüldü: makalenin "ya da" dalı
uygulanınca 3153'ten 3262'ye çıktı, 109 molekül geri geldi).
Gerçek kütüphanenin tamamında (`input/CMNPD-birlesik-4269.sdf`, 4268
okunabilir molekül) her aday kural TEK BAŞINA koşturuldu. Kuralı tek başına
uygulasak geçecek molekül sayısı:

    Lipinski (<=1 ihlal) ... 3409  (%79.9)
    Veber .................. 3262  (%76.4)   <- A64, 26 Aralık 2026
    BBB kural kapısı ....... 2701  (%63.3)   <- ELEYEN kapı
    Muegge ................. 2227  (%52.2)
    QED >= 0.50 ............ 1654  (%38.8)
    Ghose .................. 1284  (%30.1)
    SA <= 6 ................ 3621  (%84.8)
    NP >= 1 ................ 3779  (%88.5)
    PAINS bayraklı ......... 229   (%5.4)
    Brenk bayraklı ......... 3815  (%89.4)   <- ELESEK kütüphane biter
    NIH bayraklı ........... 1878  (%44.0)

Brenk molekullerin %89.4'ünü, NIH %44'ünü işaretliyor. Bunlar ELEME olarak
kullanılsa denizel doğal ürün kütüphanesinin neredeyse tamamı giderdi.
Doğal ürünler zaten Lipinski'yi sık aşar ve reaktif/alışılmadık gruplar
taşır; kural körlemesine uygulanırsa iyi adaylar haksız yere kaybolur.
Bu yüzden karar: her molekül için HESAPLA, RAPORDA GÖSTER, ELEME.

KAYNAĞI GÖSTERİLEMEYEN EŞİK EŞİK SAYILMAZ (DUZELTILECEKLER.md kural 7).
Her eşiğin yanında `kaynak` alanı var ve o metin rapora/siteye çıkıyor.

DIŞARIDA BIRAKILANLAR VE SEBEBİ (gizlenmiyor, uydurulmadı):
  * EGAN — sayısal sınırları (PSA 131.6 / logP 5.88) erişilebilir hiçbir
    kaynakta DOĞRULANAMADI. Egan'ın özgün yöntemi bir KUTU değil, iki
    değişkenli bir ELİPS (Mahalanobis uzaklığı); yaygın "131.6 / 5.88"
    kutusu sonraki uygulamaların yorumu. Makale okunup sınır denklemi
    doğrulanmadan eklenmeyecek.
  * LEAD-LIKENESS — belgelenen sürümü pH 7.4'te **LogD** istiyor
    (Oprea 2001). LogD açık kaynaklı RDKit ile güvenilir hesaplanamıyor;
    tam CNS-MPO'nun eklenememe sebebiyle aynı sınır. Ayrıca ölçüldü:
    kütüphanenin yalnızca %8.6'sı geçiyor, çünkü kural başlangıç
    (lead) molekülleri içindir, tam moleküller için değil.
  * ÜÇLER KURALI (Rule of 3) — fragman taraması kuralı. Ölçüldü: %3.1.
    Bu proje fragman taraması değil; eklenmesi yanıltıcı olurdu.

Bu üçü `DUZELTILECEKLER.md` A2-T'de de "eklenmedi, sebebiyle" diye yazılı.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, Optional

# ---------------------------------------------------------------------------
# EŞİKLER — her birinin KAYNAĞI yanında
# ---------------------------------------------------------------------------
# `kapi: False` = bu filtre ELEMEZ, yalnızca etiketler. Şu an hepsi False;
# alan yine de var ki ileride biri eleyen yapılmak istenirse karar tek
# yerde, görünür biçimde verilsin (kodun içine dağılmasın).

GHOSE = {
    "ad": "Ghose",
    "ne_ise_yarar": "Lipinski'nin daha dar hâli: bilinen ilaçların "
                    "fizikokimyasal aralığı (6304 bileşikle çıkarıldı)",
    "mw_min": 160.0, "mw_max": 480.0,
    "clogp_min": -0.4, "clogp_max": 5.6,
    "mr_min": 40.0, "mr_max": 130.0,
    "atom_min": 20, "atom_max": 70,
    "kaynak": "Ghose A.K. ve ark., J. Comb. Chem. 1999, 1(1), 55-68 "
              "(sınır değerleri ChemAxon JChem belgesinden birebir alındı, "
              "21 Aralık 2022 sürümü)",
    "dogal_urunde": "GÜVENİLMEZ — tek başına kütüphanenin %30.1'i geçiyor",
    "kapi": False,
}

VEBER = {
    "ad": "Veber",
    "ne_ise_yarar": "ağızdan alımda bağırsaktan geçiş; molekülün "
                    "esnekliğini ve kutupsal yüzeyini cezalandırır",
    "rotb_max": 10, "tpsa_max": 140.0,
    "kaynak": ("Veber D.F. ve ark., J. Med. Chem. 2002, 45(12), 2615-2623, "
               "doi:10.1021/jm020017n (PubMed 12036371)"),
    "dogal_urunde": "KISMEN — makrosiklikler esneklik yüzünden haksız düşer",
    # DIKKAT: Veber yalnizca CNS DISI hedeflerde (Lipinski ile birlikte)
    # eleyen kapinin parcasi; CNS hedeflerinde eleyen kapi BBB'dir ve Veber
    # orada yalnizca etikettir. Bu yuzden `kapi` sabit True OLAMAZ: hangi
    # kapinin eledigi KOSUMA baglidir ve rapor onu `kapi_adi`'ndan okur.
    # (Ilk yazdigimda True'ydu ve EGFR sayfasi "eleyen: Veber" diyordu --
    # yanlisti, EGFR'de eleyen BBB kapisi.)
    "kapi": False,
    "kapi_notu": "CNS DIŞI hedeflerde Lipinski ile birlikte eleyen kapıdır; "
                 "CNS hedeflerinde yalnızca etikettir",
    # SINIR DOGRULANDI (25 Aralik 2026, A24). Ozgun makalenin ozeti
    # (PubMed 12036371, doi:10.1021/jm020017n) aynen soyle diyor:
    # "compounds which meet only the two criteria of (1) 10 or fewer
    # rotatable bonds and (2) polar surface area equal to or less than
    # 140 A(2) (or 12 or fewer H-bond donors and acceptors) will have a
    # high probability of good oral bioavailability in the rat".
    # Yani buradaki 10 ve 140 DOGRU. Karisikligin sebebi de ortaya cikti:
    # ChemAxon'un yazdigi "12", donebilen bag degil, kutupsal yuzeye
    # ALTERNATIF olan hidrojen bagi sayisidir (verici + alici <= 12).
    "not": ("Sınır özgün makaleden doğrulandı (25 Aralık 2026): dönebilen "
            "bağ ≤ 10 VE (TPSA ≤ 140 Å² YA DA hidrojen bağı verici + alıcı "
            "≤ 12). Karışıklığın sebebi: başka kaynaklarda geçen '12', "
            "dönebilen bağ değil, TPSA'ya ALTERNATİF olan hidrojen bağı "
            "sayısıdır. 26 Aralık 2026'da Arat'ın kararıyla o alternatif "
            "dal UYGULANDI, yani kural artık makaledekiyle BİREBİR aynı "
            "(önceden yalnızca TPSA dalı vardı ve kural daha sıkıydı). "
            "Ölçüldü: 4 268 moleküllük CMNPD kütüphanesinde alternatif dal "
            "109 molekülü (%2,55) geri getiriyor. Yalnızca bu daldan geçen "
            "moleküller `veber_alternatif_dal` sütununda molekül başına "
            "işaretlenir, yani gevşeme gizli kalmaz "
            "(DUZELTILECEKLER.md A64)."),
    # Makalenin alternatif dali: TPSA yerine hidrojen bagi sayisi.
    # KULLANILIYOR -- `common.rule_flags()` bunu "ya da" dali olarak
    # okuyor (A64, 26 Aralik 2026).
    "hbd_hba_toplam_max": 12,
}

MUEGGE = {
    "ad": "Muegge",
    "ne_ise_yarar": "ilaç / ilaç-olmayan ayrımı; Lipinski'ye göre "
                    "molekülün iskelet çeşitliliğine de bakar",
    "mw_min": 200.0, "mw_max": 600.0,
    "clogp_min": -2.0, "clogp_max": 5.0,
    "tpsa_max": 150.0,
    "ring_max": 7, "rotb_max": 15,
    "hbd_max": 5, "hba_max": 10,
    "karbon_min": 5, "heteroatom_min": 2,
    "kaynak": "Muegge I. ve ark., J. Med. Chem. 2001, 44(12), 1841-1846 "
              "(sınır değerleri ChemAxon JChem belgesinden birebir alındı; "
              "o sayfa kuralı veriyor ama kaynak künyesi vermiyor, künye "
              "ayrıca doğrulanacak)",
    "dogal_urunde": "KISMEN — %52.2 geçiyor",
    "kapi": False,
}

# RDKit'in FilterCatalog'unda hazır olan yapısal uyarı katalogları.
# Hepsi SAYI döndürür (kaç desen eşleşti); 0 = uyarı yok.
YAPISAL_UYARILAR = {
    "pains": {
        "katalog": "PAINS",
        "ne_ise_yarar": "deneylerde sahte 'etkili' görünen yapılar "
                        "(girişim yapan boyalar, çelat yapıcılar, reaktifler)",
        "kaynak": "Baell J.B., Holloway G.A., J. Med. Chem. 2010, 53(7), "
                  "2719-2740 (RDKit FilterCatalog PAINS)",
        "dogal_urunde": "UYGUN — kütüphanenin %5.4'ünü işaretliyor",
    },
    "brenk": {
        "katalog": "BRENK",
        "ne_ise_yarar": "reaktif, kararsız ya da toksisiteyle ilişkili "
                        "istenmeyen kimyasal gruplar (105 desen)",
        "kaynak": "Brenk R. ve ark., ChemMedChem 2008, 3(3), 435-444 "
                  "(RDKit FilterCatalog BRENK)",
        "dogal_urunde": "ELEME OLARAK KULLANILAMAZ — %89.4'ü işaretli",
    },
    "nih": {
        "katalog": "NIH",
        "ne_ise_yarar": "NIH'in tarama kütüphanelerinde istenmeyen yapı "
                        "listesi (reaktif ve girişim yapan gruplar)",
        "kaynak": "Jadhav A. ve ark. / NIH MLSMR istenmeyen yapı listesi "
                  "(RDKit FilterCatalog NIH)",
        "dogal_urunde": "ELEME OLARAK KULLANILAMAZ — %44'ü işaretli",
    },
}

DOGAL_URUN_SKORLARI = {
    "sa_skoru": {
        "ne_ise_yarar": "sentetik ulaşılabilirlik: molekülü laboratuvarda "
                        "yapmak ne kadar zor (1 = kolay, 10 = çok zor)",
        "kaynak": "Ertl P., Schuffenhauer A., J. Cheminform. 2009, 1:8 "
                  "(RDKit Contrib/SA_Score)",
        "yorum": "Doğal ürün zaten doğadan elde edilebilir; yüksek SA "
                 "skoru bir ELEME sebebi DEĞİL, yalnızca 'sentezi zor, "
                 "izolasyon gerekebilir' bilgisidir.",
    },
    "np_skoru": {
        "ne_ise_yarar": "doğal ürün benzerliği: molekül ne kadar 'doğal "
                        "ürün' görünümlü (kabaca -5 ile +5 arası)",
        "kaynak": "Ertl P. ve ark., J. Chem. Inf. Model. 2008, 48(1), 68-74 "
                  "(RDKit Contrib/NP_Score)",
        "yorum": "Kütüphanemizin gerçekten doğal ürün olduğunu doğrulayan "
                 "sağlık kontrolü. Ölçüldü: %88.5'i >= 1.",
    },
}

# QED ve Lipinski zaten `common.descriptors` / `common.rule_flags` içinde
# hesaplanıyor; kaynakları burada toplanıyor ki rapor tek yerden okusun.
MEVCUT_FILTRELER = {
    "lipinski": {
        "ad": "Lipinski (beşler kuralı)",
        "ne_ise_yarar": "ağızdan alınan ilaçlarda emilim; en yaygın "
                        "ilaç-benzerliği ölçütü",
        "esik": "MW<=500, cLogP<=5, HBD<=5, HBA<=10; en fazla 1 ihlal",
        "kaynak": "Lipinski C.A. ve ark., Adv. Drug Deliv. Rev. 2001, 46, "
                  "3-26 (ilk yayın 1997, Adv. Drug Deliv. Rev. 23, 3-25)",
        "dogal_urunde": "KISMEN — bu yüzden 1 ihlale izin veriliyor",
    },
    "qed": {
        "ad": "QED (nicel ilaç benzerliği)",
        "ne_ise_yarar": "sekiz özelliği tek bir 0-1 skoruna sıkıştırır",
        "esik": "eşik YOK — skor olarak kullanılıyor",
        "kaynak": "Bickerton G.R. ve ark., Nat. Chem. 2012, 4(2), 90-98 "
                  "(RDKit QED)",
        "dogal_urunde": "skor olarak uygun, eşik olarak değil "
                        "(eşik 0.5 olsa kütüphanenin %38.8'i kalırdı)",
    },
}


# ---------------------------------------------------------------------------
# Hesaplama
# ---------------------------------------------------------------------------
def _contrib_yolu() -> None:
    """RDKit Contrib betiklerini import edilebilir hale getir.

    SA_Score ve NP_Score RDKit ile BİRLİKTE gelir ama `Contrib` klasörü
    `sys.path`'te değildir; eklenmezse `import sascorer` düşer.
    """
    try:
        from rdkit import RDConfig
    except ImportError:
        return
    for alt in ("SA_Score", "NP_Score"):
        yol = os.path.join(RDConfig.RDContribDir, alt)
        if os.path.isdir(yol) and yol not in sys.path:
            sys.path.append(yol)


_NP_MODEL: Any = None


def _np_model() -> Any:
    """NP skoru modeli bir kez okunur: her molekülde okumak çok yavaş."""
    global _NP_MODEL
    if _NP_MODEL is None:
        _contrib_yolu()
        import npscorer  # noqa: PLC0415

        _NP_MODEL = npscorer.readNPModel()
    return _NP_MODEL


def dogal_urun_skorlari(mol: Any) -> Dict[str, Optional[float]]:
    """SA (sentez zorluğu) ve NP (doğal ürün benzerliği) skorları.

    Hesaplanamazsa None döner ve sebebi ÇAĞIRANA bırakılır: uydurma bir
    sayı yazmaktansa "hesaplanamadı" demek doğrudur.
    """
    out: Dict[str, Optional[float]] = {"sa_skoru": None, "np_skoru": None}
    if mol is None:
        return out
    try:
        _contrib_yolu()
        import sascorer  # noqa: PLC0415

        out["sa_skoru"] = round(float(sascorer.calculateScore(mol)), 3)
    except Exception:  # noqa: BLE001
        pass
    try:
        import npscorer  # noqa: PLC0415

        out["np_skoru"] = round(float(npscorer.scoreMol(mol, _np_model())), 3)
    except Exception:  # noqa: BLE001
        pass
    return out


def ghose_ok(d: Dict[str, Any]) -> Optional[bool]:
    """Ghose kuralı. Gerekli tanımlayıcı yoksa None (bilinmiyor) döner.

    `atom_sayisi` TÜM atomları sayar (hidrojen dahil): Ghose'un özgün
    ölçütü "number of atoms"tır. Ağır atom sayısıyla karıştırmak kuralı
    sistematik olarak gevşetir — hidrojenler sayılmayınca küçük görünen
    molekül alt sınırı (20) kolayca aşar.
    """
    g = GHOSE
    gerekli = ("MW", "cLogP", "MolMR", "atom_sayisi")
    if any(d.get(k) is None for k in gerekli):
        return None
    return bool(
        g["mw_min"] <= d["MW"] <= g["mw_max"]
        and g["clogp_min"] <= d["cLogP"] <= g["clogp_max"]
        and g["mr_min"] <= d["MolMR"] <= g["mr_max"]
        and g["atom_min"] <= d["atom_sayisi"] <= g["atom_max"]
    )


def muegge_ok(d: Dict[str, Any]) -> Optional[bool]:
    """Muegge kuralı. Gerekli tanımlayıcı yoksa None döner."""
    m = MUEGGE
    gerekli = ("MW", "cLogP", "TPSA", "RingCount", "RotB", "HBD", "HBA",
               "karbon_sayisi", "heteroatom_sayisi")
    if any(d.get(k) is None for k in gerekli):
        return None
    return bool(
        m["mw_min"] <= d["MW"] <= m["mw_max"]
        and m["clogp_min"] <= d["cLogP"] <= m["clogp_max"]
        and d["TPSA"] <= m["tpsa_max"]
        and d["RingCount"] <= m["ring_max"]
        and d["RotB"] <= m["rotb_max"]
        and d["HBD"] <= m["hbd_max"]
        and d["HBA"] <= m["hba_max"]
        and d["karbon_sayisi"] >= m["karbon_min"]
        and d["heteroatom_sayisi"] >= m["heteroatom_min"]
    )


def etiket_ozeti(d: Dict[str, Any]) -> str:
    """Molekül başına tek satırlık insan okuyacak özet.

    Rapora ve siteye bu çıkıyor. "Neye takıldı" bilgisi molekül başına
    GÖRÜNÜR olmak zorunda (DUZELTILECEKLER.md kural 7): hiçbir filtre bir
    molekülü sessizce kaybettirmez, ama etiketi de gizlenmez.
    """
    parcalar = []
    for anahtar, ad in (("ghose_ok", "Ghose"), ("muegge_ok", "Muegge")):
        v = d.get(anahtar)
        if v is None:
            continue
        parcalar.append(f"{ad}:{'gecti' if v else 'gecmedi'}")
    for anahtar, ad in (("pains", "PAINS"), ("brenk", "Brenk"), ("nih", "NIH")):
        v = d.get(anahtar)
        if v is None or (isinstance(v, (int, float)) and v < 0):
            continue
        if v:
            parcalar.append(f"{ad}:{int(v)} uyari")
    # A64 (26 Aralik 2026): Veber'in makaledeki "ya da" dali uygulandi.
    # Kutupsal yuzeyden GECEMEYIP hidrojen bagi sayisindan gecen molekul
    # kapidan "gevsetilmis" bir dalla geciyor; bu molekul basina GORUNUR
    # olmak zorunda (kural 7), yoksa kapinin neden actigi gizli kalir.
    if d.get("veber_alternatif_dal"):
        parcalar.append("Veber:alternatif daldan gecti (TPSA>140, HBD+HBA<=12)")
    return " | ".join(parcalar)


def kaynak_tablosu() -> Dict[str, Dict[str, Any]]:
    """Rapor ve site için: hangi filtre, ne işe yarar, eşiği nereden geliyor.

    Tek kaynak burası; aşama 2, 6 ve 7 bu tabloyu okuyor ki üç yerde üç
    farklı metin oluşmasın.
    """
    tablo: Dict[str, Dict[str, Any]] = {}
    for anahtar, bilgi in MEVCUT_FILTRELER.items():
        tablo[anahtar] = dict(bilgi, eler=False if anahtar == "qed" else None)
    for anahtar, bilgi in (("ghose", GHOSE), ("veber", VEBER),
                           ("muegge", MUEGGE)):
        tablo[anahtar] = {
            "ad": bilgi["ad"],
            "ne_ise_yarar": bilgi["ne_ise_yarar"],
            "kaynak": bilgi["kaynak"],
            "dogal_urunde": bilgi["dogal_urunde"],
            "eler": bool(bilgi["kapi"]),
        }
    # 27 Aralik 2026: Veber burada False cikiyordu ve arac sayfasindaki tablo
    # "hayir, yalnizca etiket" yaziyordu; ayni sekmenin ustu ise beyin disi
    # hedeflerde Lipinski + Veber kapisinin eledigini soyluyordu. Dogrusu
    # ustteki (`common.rule_flags`, `ilac_benzeri_ok`). None = hedefe bagli,
    # Lipinski'deki gibi.
    tablo["veber"]["eler"] = None
    tablo["veber"]["esik"] = (
        f"dönebilen bağ<={VEBER['rotb_max']} ve "
        f"(TPSA<={VEBER['tpsa_max']:g} Å² ya da "
        f"HBD+HBA<={VEBER['hbd_hba_toplam_max']})")
    for anahtar, bilgi in YAPISAL_UYARILAR.items():
        tablo[anahtar] = {
            "ad": {"pains": "PAINS", "brenk": "Brenk",
                   "nih": "NIH uyarıları"}[anahtar],
            "ne_ise_yarar": bilgi["ne_ise_yarar"],
            "kaynak": bilgi["kaynak"],
            "dogal_urunde": bilgi["dogal_urunde"],
            "eler": False,
        }
    for anahtar, bilgi in DOGAL_URUN_SKORLARI.items():
        tablo[anahtar] = {
            "ad": {"sa_skoru": "SA skoru (sentez zorluğu)",
                   "np_skoru": "NP skoru (doğal ürün benzerliği)"}[anahtar],
            "ne_ise_yarar": bilgi["ne_ise_yarar"],
            "kaynak": bilgi["kaynak"],
            "dogal_urunde": bilgi["yorum"],
            "eler": False,
        }
    return tablo


# Eklenmeyenler: rapor bunları da YAZIYOR. "Bakmadık" ile "bakmaya karar
# vermedik, sebebi şu" aynı şey değil (kusur 31'in dersi).
# 22 Aralık 2026 (A22, A23): P-gp ve hERG artık VAR. Eğitilmiş birer model
# olarak eklendiler ve çıktıları ETİKET; hiçbir molekülü elemiyorlar.
# Ayrıntı: `src/admet_modelleri.py` ve model kartları
# (`<hedef>/models/pgp_model_card.json`, `herg_model_card.json`).
ETIKET_MODELLERI = {
    "pgp": "P-gp (ABCB1) inhibisyonu — ChEMBL CHEMBL4302, eşik 10 µM, "
           "iskelet bölmesinde test ROC-AUC 0.885 (A22). ETİKET, eleme değil.",
    "herg": "hERG (KCNH2) blokajı — ChEMBL CHEMBL240, eşik 10 µM, iskelet "
            "bölmesinde test ROC-AUC 0.830 (A23). ETİKET, eleme değil.",
}

EKLENMEYENLER = {
    "egan": "Sayısal sınırı (PSA 131.6 / logP 5.88) erişilebilir kaynakta "
            "doğrulanamadı; Egan'ın özgün yöntemi kutu değil elips. "
            "Kaynağı gösterilemeyen eşik eklenmiyor.",
    "lead_likeness": "Belgelenen sürümü pH 7.4'te LogD istiyor; LogD açık "
                     "kaynakla güvenilir hesaplanamıyor (tam CNS-MPO ile "
                     "aynı sınır). Ayrıca kütüphanenin yalnızca %8.6'sı "
                     "geçiyor: kural başlangıç molekülleri için.",
    "rule_of_3": "Fragman taraması kuralı; bu proje fragman taraması değil "
                 "(kütüphanenin %3.1'i geçiyor).",
    "admet_kalan": "Emilim (HIA, Caco-2, logS), dağılım (plazma proteinine "
                   "bağlanma, dağılım hacmi), atılım (klerens, yarı ömür) ve "
                   "toksisite (DILI, Ames) tahminleri YOK; her biri ayrı bir "
                   "eğitilmiş model ve ayrı bir veri kümesi gerektiriyor. "
                   "Bunlar ChEMBL'in hedef-IC50 sorgusuyla GELMEZ: protein "
                   "hedefi değil, molekül özelliğidirler ve çoğu sayı "
                   "tahmini (regresyon) ister, evet/hayır değil. "
                   "METABOLİZMA (CYP450) 23 Aralık 2026'da EKLENDİ: beş "
                   "enzim (CYP3A4, 2D6, 2C9, 2C19, 1A2) için inhibisyon "
                   "etiketi var — ama YALNIZCA inhibisyon (ilaç-ilaç "
                   "etkileşimi); molekülün o enzimde YIKILIP yıkılmadığı "
                   "(substrat olması) hâlâ ölçülmüyor. "
                   "TOKSİSİTENİN İKİ UCU da 23 Aralık 2026'da EKLENDİ: "
                   "karaciğer hasarı (DILI) ve mutasyon riski (Ames). "
                   "İkisinin de kendi sınırı var: DILI yalnızca 475 "
                   "molekülle eğitildi (projenin kendi 500 ölçütünün "
                   "altında) ve etiketi insandaki bildirimlerden geliyor, "
                   "yani hiç denenmemiş bir molekülde 'bildirilmemiş' "
                   "demek 'güvenli' demek değildir; Ames ise bakteride "
                   "mutasyon ölçer, insanda kanser yapıp yapmadığını "
                   "SÖYLEMEZ. Toksisitenin kalanı (kalp dışı organ "
                   "toksisitesi, üreme toksisitesi, uzun süreli maruziyet) "
                   "hâlâ YOK. "
                   "Harici CSV ile verilebilir: --external-admet.",
}
