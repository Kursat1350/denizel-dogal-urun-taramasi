#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hazır deneme kütüphaneleri: CMNPD'den küçük, sabit alt kümeler.

NEDEN VAR
---------
Aracı ilk kez deneyen kişinin önünde bir engel vardı: koşuyu başlatmadan
önce cmnpd.org'a gidip hesap açması, 11 MB'lık bir dosya indirmesi ve onu
yüklemesi gerekiyordu. Bir şeyin çalışıp çalışmadığını görmek için fazla
uzun bir yol. Artık depoyla birlikte gelen küçük deneme dosyaları var:
tek tıkla seçilir, koşu hemen başlar.

NASIL SEÇİLİYOR
---------------
Rastgele değil, **belirlenmiş** bir sıra kullanılıyor: her molekülün
kimliğinin sha256 özeti. Bunun üç sonucu var:

  * Aynı kaynak dosyadan her zaman aynı alt küme çıkar (aynı dosyayı iki
    kez üretirsen diff boş olur).
  * Alt kümeler **iç içedir**: 10'luk küme 50'likin içindedir, 50'lik
    250'likin içindedir. Yani "10 molekülde gördüğüm molekül 250'de niye
    yok?" sorusu doğmaz.
  * Seçim kütüphanenin dosya sırasından (kimlik numarası, alfabe,
    eklenme tarihi) bağımsızdır. İlk N molekülü almak, kütüphanenin bir
    ucundan örnek almak olurdu.

NE DEĞİLDİR
-----------
Bu dosyalar bir **sonuç** değildir ve bilimsel bir iddia taşımazlar.
Amaçları yalnızca boru hattının çalıştığını göstermek ve süre ölçmeyi
kolaylaştırmaktır. Gerçek bir tarama için tam kütüphane kullanılır.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional, Tuple

# Üretilecek boyutlar. "Birkaç farklı sayıda" (Arat, 20 Aralık 2026):
#   10   — boru hattı çalışıyor mu? En hızlı cevap.
#   50   — küçük ama gerçek bir koşu; eleme basamakları görünür olur.
#   250  — aşama 4'ün süresini ölçmeye yeten büyüklük.
#   1000 — yarım gerçek tarama; makinenin kaldırıp kaldırmadığını gösterir.
BOYUTLAR: Tuple[int, ...] = (10, 50, 250, 1000)

KLASOR_ADI = "ornek_kutuphaneler"
KUNYE_ADI = "KAYNAK.json"
DOSYA_BICIMI = "deneme_{n}_molekul.csv"

# CMNPD SDF'inde kullanılan alan adları.
KIMLIK_ALANLARI = ("COMPOUND_ID", "CMNPD_ID", "ID")
SMILES_ALANLARI = ("SMILES", "CANONICAL_SMILES", "canonical_smiles", "smiles")


# ---------------------------------------------------------------------------
# Okuma
# ---------------------------------------------------------------------------
def _ac(yol: Path):
    if yol.suffix.lower() == ".gz":
        return gzip.open(yol, "rt", encoding="utf-8", errors="replace")
    return yol.open("r", encoding="utf-8", errors="replace")


def sdf_oku(yol: Path) -> Iterator[Dict[str, str]]:
    """SDF'ten yalnızca veri alanlarını oku (RDKit gerekmez).

    RDKit'e bilerek bağlanmıyoruz: bu betik kurulumdan ÖNCE de, sade bir
    Python'la da koşabilmeli. Molekülün 3B yapısı burada kullanılmıyor,
    yalnızca kimlik ve SMILES taşınıyor; standartlaştırmayı aşama 1 zaten
    kendisi yapıyor.
    """
    alanlar: Dict[str, str] = {}
    ad: Optional[str] = None
    with _ac(yol) as f:
        for ham in f:
            s = ham.rstrip("\n").rstrip("\r")
            if s.startswith("$$$$"):
                if alanlar:
                    yield alanlar
                alanlar, ad = {}, None
                continue
            if s.startswith("> <") and s.endswith(">"):
                ad = s[3:-1]
                continue
            if ad is not None:
                if s.strip():
                    alanlar[ad] = (alanlar.get(ad, "") + s).strip()
                else:
                    ad = None
    if alanlar:
        yield alanlar


def tablo_oku(yol: Path) -> Iterator[Dict[str, str]]:
    """CSV/TSV kaynağı (kütüphane CSV olarak da indirilebiliyor)."""
    ayirac = "\t" if yol.suffix.lower().startswith(".ts") else ","
    with _ac(yol) as f:
        for satir in csv.DictReader(f, delimiter=ayirac):
            yield {k: (v or "") for k, v in satir.items() if k}


def kayitlari_oku(yol: Path) -> Iterator[Dict[str, str]]:
    ad = yol.name.lower()
    if ".sdf" in ad:
        return sdf_oku(yol)
    return tablo_oku(yol)


def _ilk(kayit: Dict[str, str], adaylar: Iterable[str]) -> str:
    for a in adaylar:
        deger = (kayit.get(a) or "").strip()
        if deger:
            return deger
    return ""


def molekulleri_cikar(yol: Path) -> List[Tuple[str, str]]:
    """(kimlik, smiles) ikilileri. Tekrarlar ve eksikler atılır.

    SMILES'i olmayan kayıt alınmaz: boru hattına girip aşama 1'de
    "okunamadı" diye düşecek bir satırı deneme dosyasına koymak,
    kullanıcıya sahte bir hata göstermek olurdu.
    """
    gorulen = set()
    cikti: List[Tuple[str, str]] = []
    for kayit in kayitlari_oku(yol):
        smiles = _ilk(kayit, SMILES_ALANLARI)
        kimlik = _ilk(kayit, KIMLIK_ALANLARI)
        if not smiles:
            continue
        if not kimlik:
            kimlik = "MOL" + hashlib.sha256(
                smiles.encode("utf-8")).hexdigest()[:10].upper()
        if kimlik in gorulen:
            continue
        gorulen.add(kimlik)
        cikti.append((kimlik, smiles))
    return cikti


# ---------------------------------------------------------------------------
# Seçim
# ---------------------------------------------------------------------------
def sirala(molekuller: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
    """Belirlenmiş, kütüphane sırasından bağımsız bir sıra üret.

    Kimliğin sha256 özetine göre sıralıyoruz. Rastgele sayı üreteci
    kullanmıyoruz: tohum verilse bile Python sürümleri arasında sonucun
    aynı kalacağının garantisi yoktur, sha256'nınki vardır.
    """
    return sorted(
        molekuller,
        key=lambda m: hashlib.sha256(m[0].encode("utf-8")).hexdigest())


def alt_kume(molekuller: List[Tuple[str, str]], n: int) -> List[Tuple[str, str]]:
    if n <= 0:
        raise ValueError("Boyut 1 ya da daha buyuk olmali.")
    sirali = sirala(molekuller)
    if n > len(sirali):
        raise ValueError(
            f"Kaynakta {len(sirali)} molekul var, {n} istendi.")
    return sirali[:n]


# ---------------------------------------------------------------------------
# Yazma
# ---------------------------------------------------------------------------
def dosya_adi(n: int) -> str:
    return DOSYA_BICIMI.format(n=n)


def csv_yaz(yol: Path, molekuller: List[Tuple[str, str]]) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    with yol.open("w", encoding="utf-8", newline="") as f:
        y = csv.writer(f, lineterminator="\n")
        y.writerow(["compound_id", "smiles"])
        y.writerows(molekuller)


def kunye_yaz(klasor: Path, kaynak: Path, toplam: int,
              uretilen: Dict[int, str]) -> Path:
    """Hangi dosyanın neyden üretildiğini ve HANGİ LİSANSLA geldiğini yaz.

    Kaynağı yazmak zorunluluk: bu moleküller CMNPD'den geliyor.
    23 Aralık 2026'da (A35) CMNPD'nin lisansı DOĞRULANDI ve
    **CC BY-NC-SA 4.0** çıktı, yani ticari kullanım yasak. Lisansın üç
    koşulundan biri (BY) tam olarak budur: veriyi taşıyan dosyanın
    yanında kaynağı ve koşulu yazmak. Nereden geldiği ve ne koşulla
    geldiği dosyanın yanında durmazsa, üç ay sonra kimse bilemez ve
    birisi bu dosyaları ticari bir işte kullanır.

    `lisans` ve `ticari_kullanim` alanları BURADAN gelir; diskteki
    KAYNAK.json elle düzeltilirse bir sonraki üretimde geri silinir
    (A48'de model kartlarında tam olarak bu olmuştu).
    """
    yol = klasor / KUNYE_ADI
    yol.write_text(json.dumps({
        "kaynak_dosya": kaynak.name,
        "kaynak_molekul_sayisi": toplam,
        "veritabani": "CMNPD (Comprehensive Marine Natural Products Database)",
        "adres": "https://www.cmnpd.org/",
        "lisans": "CC BY-NC-SA 4.0 (Attribution-NonCommercial-ShareAlike 4.0 International)",
        "lisans_kaynagi": "https://docs.cmnpd.org/terms-and-conditions",
        "lisans_dogrulandi": "23 Aralik 2026",
        "ticari_kullanim": ("YASAK. CMNPD verisi ticari olarak "
                            "kullanilamaz. OnkoSilico'nun KODU Apache 2.0 "
                            "ile serbesttir, ama bu dosyalar kodun "
                            "lisansina degil CMNPD'nin lisansina tabidir. "
                            "Ticari bir kullanim icin bu klasor silinmeli "
                            "ve kendi molekul kutuphaneniz konmalidir."),
        "ayni_lisans": ("Bu dosyalardan turetilen veri de CC BY-NC-SA 4.0 "
                        "ile verilmelidir (ShareAlike kosulu)."),
        "atif": ("Lyu ve ark., CMNPD: a comprehensive marine natural "
                 "products database towards facilitating drug discovery "
                 "from the ocean, Nucleic Acids Res. 49(D1):D509-D515 "
                 "(2021), doi:10.1093/nar/gkaa763"),
        "secim": ("Kimligin sha256 ozetine gore belirlenmis sira; alt "
                  "kumeler ic icedir (10 ⊂ 50 ⊂ 250 ⊂ 1000)."),
        "ne_degil": ("Bu dosyalar bir sonuc degildir ve bilimsel bir iddia "
                     "tasimazlar; boru hattini denemek icindir."),
        "dosyalar": {str(n): ad for n, ad in sorted(uretilen.items())},
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return yol


def uret(kaynak: Path, klasor: Path,
         boyutlar: Iterable[int] = BOYUTLAR) -> Dict[int, Path]:
    molekuller = molekulleri_cikar(kaynak)
    if not molekuller:
        raise ValueError(
            f"{kaynak.name} icinde SMILES'i olan molekul bulunamadi.")
    yazilan: Dict[int, Path] = {}
    for n in sorted(boyutlar):
        yol = klasor / dosya_adi(n)
        csv_yaz(yol, alt_kume(molekuller, n))
        yazilan[n] = yol
    kunye_yaz(klasor, kaynak, len(molekuller),
              {n: y.name for n, y in yazilan.items()})
    return yazilan


# ---------------------------------------------------------------------------
# Kullanım tarafı (arayüz ve başlatıcı buradan okur)
# ---------------------------------------------------------------------------
def klasor(kok: Optional[Path] = None) -> Path:
    """Deneme dosyalarının durduğu klasör.

    Bu klasör KODUN yanındadır, sonuçların yanında değil: dosyalar depoyla
    birlikte geliyor, kullanıcının çalışma alanına ait değiller.
    """
    if kok is not None:
        return Path(kok) / KLASOR_ADI
    return Path(__file__).resolve().parent.parent / KLASOR_ADI


def mevcutlar(kok: Optional[Path] = None) -> List[Tuple[int, Path]]:
    """(molekul_sayisi, dosya) listesi, küçükten büyüğe."""
    k = klasor(kok)
    if not k.is_dir():
        return []
    bulunan: List[Tuple[int, Path]] = []
    for yol in k.glob("deneme_*_molekul.csv"):
        parca = yol.name.split("_")
        if len(parca) >= 2 and parca[1].isdigit():
            bulunan.append((int(parca[1]), yol))
    return sorted(bulunan)


def secenek_adi(n: int) -> str:
    """Arayüzdeki açılır listede görünen metin."""
    if n <= 10:
        sure = "en hizli deneme"
    elif n <= 50:
        sure = "kucuk ama gercek bir kosu"
    elif n <= 250:
        sure = "sureyi olcmeye yeter"
    else:
        sure = "yarim gercek tarama"
    return f"{n} molekul — {sure}"


def secenekler(kok: Optional[Path] = None) -> List[str]:
    return [secenek_adi(n) for n, _ in mevcutlar(kok)]


def secimden_yol(secim: str, kok: Optional[Path] = None) -> Optional[Path]:
    """Açılır listedeki metinden dosyayı bul.

    Metni ayrıştırmak yerine listeyle karşılaştırıyoruz: metin bir gün
    değişirse burası sessizce yanlış dosya seçmesin.
    """
    for n, yol in mevcutlar(kok):
        if secim == secenek_adi(n):
            return yol
    return None


# ---------------------------------------------------------------------------
def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="CMNPD kaynagindan hazir deneme kutuphaneleri uret.")
    ap.add_argument("--kaynak", required=True,
                    help="Tam CMNPD dosyasi (.sdf/.sdf.gz/.csv)")
    ap.add_argument("--klasor", default=None,
                    help=f"Cikti klasoru (varsayilan: {KLASOR_ADI}/)")
    ap.add_argument("--boyut", type=int, action="append", default=None,
                    help="Uretilecek boyut; birden cok kez verilebilir.")
    a = ap.parse_args(argv)

    kaynak = Path(a.kaynak)
    if not kaynak.exists():
        print(f"OLMADI — kaynak dosya yok: {kaynak}")
        print("NE YAPMALISIN: --kaynak ile tam CMNPD dosyasinin yolunu ver.")
        return 2
    hedef = Path(a.klasor) if a.klasor else klasor()
    try:
        yazilan = uret(kaynak, hedef, a.boyut or BOYUTLAR)
    except ValueError as e:
        print(f"OLMADI — {e}")
        print("NE YAPMALISIN: daha kucuk bir boyut iste ya da daha buyuk "
              "bir kaynak dosya ver.")
        return 1
    for n, yol in sorted(yazilan.items()):
        print(f"  {yol.name:34} {n:5} molekul  "
              f"{yol.stat().st_size / 1024:.0f} KB")
    print(f"  {KUNYE_ADI}: kaynak ve atif bilgisi yazildi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
