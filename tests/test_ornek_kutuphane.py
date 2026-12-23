#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hazır deneme kütüphaneleri: üretim, seçim ve teslim edilen dosyalar.

Kullanım: python tests/test_ornek_kutuphane.py <src> <gecici>

NE ÖLÇÜLÜYOR
------------
1. Seçim BELİRLENMİŞ: aynı kaynaktan iki kez üretince aynı dosya çıkar.
2. Alt kümeler İÇ İÇE: 10'luk küme 50'liğin içindedir.
3. Kütüphane sırasından bağımsız: dosyanın ilk N molekülü alınmıyor.
4. SMILES'i olmayan kayıt alınmıyor (yoksa aşama 1'de sahte hata).
5. Teslim edilen dosyalar gerçekten var, okunabiliyor ve künyeleri
   kaynağı söylüyor. 23 Aralık 2026'da (A35) CMNPD'nin lisansı
   DOĞRULANDI: CC BY-NC-SA 4.0, yani atıf zorunlu ve ticari kullanım
   yasak. Künyenin lisansı da yazması gerektiği için bu suit artık
   `lisans` alanlarını da arıyor; metinlerin doğruluğu ayrıca
   `test_lisans.py`'de sınanıyor.
6. Açılır listedeki metin ile dosya eşleşmesi doğru.
"""
import json
import sys
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

SRC = Path(sys.argv[1]).resolve()
GECICI = GD.dogrula(sys.argv[2], cagiran="test_ornek_kutuphane.py")
GECICI.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SRC))

import ornek_kutuphane as OK  # noqa: E402

GECEN = KALAN = 0


def ok(ad, kosul, ek=""):
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK]   {ad}")
    else:
        KALAN += 1
        print(f"  [HATA] {ad}  {ek}")


def sahte_sdf(yol: Path, n: int, smilessiz: int = 0) -> Path:
    """n molekullu, CMNPD bicimli kucuk bir SDF uret."""
    parcalar = []
    for i in range(n):
        govde = ("\n  Deneme\n\n  0  0  0  0  0  0            999 V2000\n"
                 "M  END\n"
                 f"> <COMPOUND_ID>\nCMNPD{i:05d}\n\n")
        if i >= smilessiz:
            govde += f"> <SMILES>\nC{'C' * (i % 7)}O\n\n"
        parcalar.append(govde + "$$$$\n")
    yol.write_text("".join(parcalar), encoding="utf-8", newline="\n")
    return yol


# =========================================================================
print("\n== 1) secim belirlenmis ve ic ice ==")
kaynak = sahte_sdf(GECICI / "kaynak.sdf", 400)
mol = OK.molekulleri_cikar(kaynak)
ok("butun molekuller okundu", len(mol) == 400, str(len(mol)))

k10 = [m[0] for m in OK.alt_kume(mol, 10)]
k50 = [m[0] for m in OK.alt_kume(mol, 50)]
k250 = [m[0] for m in OK.alt_kume(mol, 250)]
ok("ayni cagri ayni sonucu veriyor",
   k10 == [m[0] for m in OK.alt_kume(mol, 10)])
ok("10 kumesi 50'nin icinde", set(k10) <= set(k50))
ok("50 kumesi 250'nin icinde", set(k50) <= set(k250))
ok("tekrar yok", len(set(k250)) == len(k250))

# Kaynak dosyanin sirasi degisse bile AYNI kume cikmali: secim kimlige
# bagli, dosya sirasina degil. (Ilk N molekulu almak, kutuphanenin bir
# ucundan ornek almak olurdu.)
ters = list(reversed(mol))
ok("kaynak sirasi degisince kume degismiyor",
   [m[0] for m in OK.alt_kume(ters, 50)] == k50)
ok("ilk N molekul DEGIL (dosya sirasindan bagimsiz)",
   k10 != [m[0] for m in mol[:10]])

print("\n== 2) eksik veri ==")
eksikli = sahte_sdf(GECICI / "eksikli.sdf", 20, smilessiz=5)
m2 = OK.molekulleri_cikar(eksikli)
ok("SMILES'i olmayan kayit alinmadi", len(m2) == 15, str(len(m2)))
ok("alinanlarin hepsinde SMILES var", all(s for _, s in m2))
hata = ""
try:
    OK.alt_kume(m2, 999)
except ValueError as e:
    hata = str(e)
ok("kaynaktan buyuk kume istenince acik hata", "999" in hata, hata)

print("\n== 3) uretilen dosyalar ==")
cikti = GECICI / "uretim"
yazilan = OK.uret(kaynak, cikti, (5, 25))
ok("istenen boyutlar uretildi", sorted(yazilan) == [5, 25])
satirlar = (cikti / OK.dosya_adi(25)).read_text(encoding="utf-8").splitlines()
ok("basliklar dogru", satirlar[0] == "compound_id,smiles", satirlar[0])
ok("satir sayisi = molekul + baslik", len(satirlar) == 26, str(len(satirlar)))
ok("LF satir sonu", b"\r\n" not in (cikti / OK.dosya_adi(25)).read_bytes())

ilk = (cikti / OK.dosya_adi(5)).read_bytes()
OK.uret(kaynak, cikti, (5, 25))
ok("iki kez uretince dosya AYNI (bos diff)",
   ilk == (cikti / OK.dosya_adi(5)).read_bytes())

kunye = json.loads((cikti / OK.KUNYE_ADI).read_text(encoding="utf-8"))
ok("kunye kaynagi soyluyor", kunye.get("kaynak_dosya") == "kaynak.sdf")
ok("kunye CMNPD atfini tasiyor", "gkaa763" in kunye.get("atif", ""))
ok("kunye 'sonuc degildir' diyor",
   "sonuc degildir" in kunye.get("ne_degil", "").lower())
# A35: lisans kunyenin ZORUNLU parcasi. CC BY-NC-SA 4.0'in "BY" kosulu
# tam olarak budur; veriyi tasiyan dosyanin yaninda durmak zorunda.
ok("kunye CMNPD'nin lisansini yaziyor",
   "CC BY-NC-SA 4.0" in kunye.get("lisans", ""), kunye.get("lisans", ""))
ok("kunye lisansin nereden dogrulandigini yaziyor",
   "docs.cmnpd.org" in kunye.get("lisans_kaynagi", ""))
ok("kunye TICARI KULLANIM YASAK diyor",
   "YASAK" in kunye.get("ticari_kullanim", "").upper())
ok("kunye ayni lisans (ShareAlike) kosulunu yaziyor",
   "CC BY-NC-SA 4.0" in kunye.get("ayni_lisans", ""))

print("\n== 4) teslim edilen dosyalar (depoda duranlar) ==")
# Bunlar depoyla birlikte geliyor: Colab kullanicisi indirme yapmadan
# kosabilsin diye. Eksiklerse arayuzdeki bolum hic gorunmez.
var = OK.mevcutlar()
ok("en az iki boyut teslim ediliyor", len(var) >= 2, str(len(var)))
ok("boyutlar kucukten buyuge", [n for n, _ in var] == sorted(n for n, _ in var))
for n, yol in var:
    metin = yol.read_text(encoding="utf-8").splitlines()
    ok(f"{yol.name}: {n} molekul + baslik",
       len(metin) == n + 1, str(len(metin)))
    ok(f"{yol.name}: her satirda SMILES var",
       all(len(s.split(",")) >= 2 and s.split(",")[1].strip()
           for s in metin[1:]))
if var:
    kimlikler = {}
    for n, yol in var:
        metin = yol.read_text(encoding="utf-8").splitlines()[1:]
        kimlikler[n] = {s.split(",")[0] for s in metin}
    boyutlar = sorted(kimlikler)
    ok("teslim edilen kumeler de ic ice",
       all(kimlikler[a] <= kimlikler[b]
           for a, b in zip(boyutlar, boyutlar[1:])))
    kunye_yolu = OK.klasor() / OK.KUNYE_ADI
    ok("teslimde kaynak kunyesi var", kunye_yolu.exists(), str(kunye_yolu))
    if kunye_yolu.exists():
        k = json.loads(kunye_yolu.read_text(encoding="utf-8"))
        ok("kunye CMNPD'yi ve adresini yaziyor",
           "CMNPD" in k.get("veritabani", "") and "cmnpd.org" in k.get("adres", ""))

print("\n== 5) arayuzun gordugu secenekler ==")
secenekler = OK.secenekler()
ok("her dosya icin bir secenek", len(secenekler) == len(var))
ok("secenek metni molekul sayisini yaziyor",
   all(any(str(n) in s for s in secenekler) for n, _ in var))
for n, yol in var:
    ok(f"'{OK.secenek_adi(n)}' dogru dosyaya gidiyor",
       OK.secimden_yol(OK.secenek_adi(n)) == yol)
ok("taninmayan secim None donuyor", OK.secimden_yol("boyle bir sey yok") is None)
ok("bos secim None donuyor", OK.secimden_yol("") is None)

print("\n" + "=" * 60)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("=" * 60)
sys.exit(1 if KALAN else 0)
