#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bu makinede ölçülen hız: kayıt, geri okuma ve dürüst süre yazısı.

Kullanım: python tests/test_hiz_kaydi.py <src> <gecici>

NE ÖLÇÜLÜYOR (DUZELTILECEKLER A40 madde 5-6, A38 madde 10-11)
-------------------------------------------------------------
1. Ölçüm yazılıp geri okunuyor ve en yenisi kazanıyor.
2. Saçma ölçüm (sıfır, eksi, metin, tek ligand) tahmine GİRMİYOR.
   Tek ligandlık ölçüm gürültüdür: ilk ligand her zaman en yavaşıdır.
3. Bozuk / eski sürümlü dosya çökertmiyor, yok sayılıyor.
4. exhaustiveness farklıysa ölçüm ORANLANIYOR (Vina'nın süresi
   exhaustiveness ile doğru orantılı).
5. Yazma atomik: yarım dosya kalmıyor.
6. Dosyada MOLEKÜL YOK — yalnızca sayılar ve donanım türü.
7. Arayüzdeki süre yazısı üç hali de AYIRIYOR: bu makinede ölçüldü /
   başka makinede ölçüldü / hiç ölçülmedi. Eskiden başka bir makinenin
   ölçümü "bu makinede" diye sunuluyordu.
8. Paralel iş sayısına BÖLÜNÜYOR (ölçüm tek işçinin süresi).
9. Aşama 4 ve aşama 5 ölçümü gerçekten yazıyor (kaynakta ölçülüyor).
10. Dürüst Colab notu var ve "canlı tutma" hilesi önermiyor.
"""
import json
import os
import sys
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

SRC = Path(sys.argv[1]).resolve()
GECICI = GD.dogrula(sys.argv[2], cagiran="test_hiz_kaydi.py")
GECICI.mkdir(parents=True, exist_ok=True)
KOK = SRC.parent
sys.path.insert(0, str(SRC))

# Ölçüm dosyası proje köküne değil, geçici klasöre yazılsın.
os.environ["GBM_ONBELLEK"] = str(GECICI / "onbellek")

import config  # noqa: E402
import hiz_kaydi as HK  # noqa: E402

GECEN = KALAN = 0


def ok(ad, kosul, ek=""):
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK]   {ad}")
    else:
        KALAN += 1
        print(f"  [HATA] {ad}  {ek}")


def temizle():
    HK.sil()


# =========================================================================
print("\n== 1) olcum yazilip geri okunuyor ==")
temizle()
ok("bastan bos", HK.oku("vina") == [], str(HK.oku("vina")))
ok("olcum yokken tahmin YOK", HK.ligand_basi() is None)
yol = HK.yaz("vina", saniye=40.0, adet=12, n_is=4, exhaustiveness=16)
ok("yazma bir yol dondurdu", yol is not None and Path(yol).is_file(), str(yol))
satirlar = HK.oku("vina")
ok("tek satir var", len(satirlar) == 1, str(satirlar))
ok("saniye dogru", satirlar and satirlar[0]["saniye"] == 40.0)
ok("n_is saklandi", satirlar and satirlar[0]["n_is"] == 4)

HK.yaz("vina", saniye=20.0, adet=30, n_is=4, exhaustiveness=16)
ok("ikinci olcum eklendi", len(HK.oku("vina")) == 2)
son = HK.son_olcum("vina")
ok("EN YENI olcum kazaniyor", son and son["saniye"] == 20.0, str(son))

print("\n== 2) sacma olcum tahmine girmiyor ==")
temizle()
ok("sifir reddedildi", HK.yaz("vina", saniye=0, adet=10) is None)
ok("eksi reddedildi", HK.yaz("vina", saniye=-5, adet=10) is None)
ok("metin reddedildi", HK.yaz("vina", saniye="hizli", adet=10) is None)
ok("adet sifir reddedildi", HK.yaz("vina", saniye=10, adet=0) is None)
ok("hicbiri yazilmadi", HK.oku("vina") == [])
HK.yaz("vina", saniye=500.0, adet=1, n_is=1, exhaustiveness=16)
ok("tek ligandlik olcum DOSYAYA giriyor", len(HK.oku("vina")) == 1)
ok("ama TAHMINE girmiyor", HK.son_olcum("vina") is None,
   str(HK.son_olcum("vina")))
HK.yaz("vina", saniye=60.0, adet=HK.EN_AZ_ADET, n_is=1, exhaustiveness=16)
ok("esigi gecen olcum tahmine giriyor",
   HK.son_olcum("vina") is not None and HK.son_olcum("vina")["saniye"] == 60.0)

print("\n== 3) bozuk / eski surumlu dosya ==")
temizle()
HK.dosya_yolu().parent.mkdir(parents=True, exist_ok=True)
HK.dosya_yolu().write_text("{bu json degil", encoding="utf-8")
ok("bozuk dosya cokertmiyor", HK.oku("vina") == [])
ok("bozukken tahmin yok", HK.ligand_basi() is None)
HK.dosya_yolu().write_text(json.dumps(
    {"surum": HK.SURUM + 99, "isler": {"vina": [{"saniye": 1, "adet": 99}]}}),
    encoding="utf-8")
ok("eski surumlu kayit yok sayiliyor", HK.oku("vina") == [])
# Bozuk dosyanin UZERINE yazilabiliyor mu: yoksa makine bir kez bozulunca
# bir daha hic olcum toplanmazdi.
ok("bozuk dosyanin uzerine yazilabiliyor",
   HK.yaz("vina", saniye=30.0, adet=10, n_is=2) is not None)
ok("yazdiktan sonra okunuyor", len(HK.oku("vina")) == 1)

print("\n== 4) exhaustiveness oranlaniyor ==")
temizle()
HK.yaz("vina", saniye=40.0, adet=10, n_is=1, exhaustiveness=16)
sonuc = HK.ligand_basi(32)
ok("iki kati exhaustiveness iki kati sure",
   sonuc is not None and abs(sonuc[0] - 80.0) < 1e-6, str(sonuc))
sonuc = HK.ligand_basi(8)
ok("yarisi exhaustiveness yarisi sure",
   sonuc is not None and abs(sonuc[0] - 20.0) < 1e-6, str(sonuc))
sonuc = HK.ligand_basi(None)
ok("exhaustiveness verilmezse olcum oldugu gibi",
   sonuc is not None and abs(sonuc[0] - 40.0) < 1e-6, str(sonuc))

print("\n== 5) atomik yazma ==")
temizle()
HK.yaz("vina", saniye=11.0, adet=10)
artik = list(HK.dosya_yolu().parent.glob("*.gecici"))
ok("gecici dosya birakilmadi", artik == [], str(artik))
ok("dosya butun bir JSON", isinstance(
    json.loads(HK.dosya_yolu().read_text(encoding="utf-8")), dict))

print("\n== 6) dosyada molekul YOK ==")
temizle()
HK.yaz("vina", saniye=11.0, adet=10, n_is=2, exhaustiveness=16)
HK.yaz("gnina", saniye=0.4, adet=50, gpu=True)
ham = HK.dosya_yolu().read_text(encoding="utf-8")
for yasak in ("smiles", "SMILES", "ligand_id", "CMNPD", "@"):
    ok(f"dosyada '{yasak}' gecmiyor", yasak not in ham)
govde = json.loads(ham)
alanlar = set()
for satirlar in govde["isler"].values():
    for s in satirlar:
        alanlar |= set(s.keys())
ok("yalnizca beklenen alanlar var",
   alanlar <= {"saniye", "adet", "n_is", "zaman", "makine",
               "exhaustiveness", "gpu"}, str(alanlar))
ok("ozet cumlesi iki olcumu de aniyor",
   "yerlestirme" in HK.ozet_cumlesi() and "puanlama" in HK.ozet_cumlesi(),
   HK.ozet_cumlesi())
ok("ozet GPU'yu soyluyor", "GPU" in HK.ozet_cumlesi(), HK.ozet_cumlesi())

print("\n== 7) en cok EN_COK olcum saklaniyor ==")
temizle()
for i in range(HK.EN_COK + 7):
    HK.yaz("vina", saniye=float(i + 1), adet=10)
ok("dosya sinirsiz buyumuyor", len(HK.oku("vina")) == HK.EN_COK,
   str(len(HK.oku("vina"))))
ok("saklanan EN YENILER", HK.oku("vina")[-1]["saniye"] == float(HK.EN_COK + 7))

# =========================================================================
print("\n== 8) arayuzun sure yazisi uc hali ayiriyor ==")
sys.path.insert(0, str(KOK / "app"))
temizle()
import arayuz as AR  # noqa: E402

sn, kaynak = AR.hiz_kaynagi()
ok("olcum yokken sabit kullaniliyor",
   kaynak == "baska bir makinede olculdu", kaynak)
metin = AR.sure_metni()
ok("sabit kullanilirken 'bu makinede' DEMIYOR",
   "bu makinede ligand basina" not in metin, metin[:160])
ok("sabitin baska makineden oldugu yaziyor",
   "baska bir bilgisayarda" in metin, metin[:200])

HK.yaz("vina", saniye=120.0, adet=20, n_is=4,
       exhaustiveness=config.VINA_EXHAUSTIVENESS)
sn, kaynak = AR.hiz_kaynagi()
ok("olcum varsa olcum kazaniyor", kaynak == "bu makinede olculdu", kaynak)
ok("paralel is sayisina bolunuyor (120/4=30)",
   sn is not None and abs(sn - 30.0) < 1e-6, str(sn))
metin = AR.sure_metni()
ok("olculunce 'senin kosunda olculdu' yaziyor",
   "senin kosunda olculdu" in metin, metin[:200])
ok("olculunce ~30 s yaziyor", "~30 s" in metin, metin[:200])

# Hic olcum olmayan hal: sabiti de kaldirinca sayi UYDURULMUYOR.
temizle()
_eski = config.YERLESTIRME_SANIYE_PER_LIGAND
config.YERLESTIRME_SANIYE_PER_LIGAND = 0
sn, kaynak = AR.hiz_kaynagi()
ok("hicbir olcum yoksa sayi YOK", sn is None and kaynak == "olculmedi", kaynak)
ok("hicbir olcum yoksa 'henuz olculmedi' yaziyor",
   "olculmedi" in AR.sure_metni(), AR.sure_metni()[:160])
config.YERLESTIRME_SANIYE_PER_LIGAND = _eski

# =========================================================================
print("\n== 9) asama 4 ve 5 olcumu gercekten yaziyor ==")
d4 = (SRC / "04_docking.py").read_text(encoding="utf-8")
d5 = (SRC / "05_rescoring.py").read_text(encoding="utf-8")
ok("asama 4 hiz_kaydi'ni ice aktariyor", "import hiz_kaydi" in d4)
ok("asama 4 vina olcumu yaziyor", 'HK.yaz("vina"' in d4)
ok("asama 4 olcumu onbellekten gelenleri SAYMIYOR",
   "if sureler:" in d4 and "not satir[\"cached\"]" in d4)
ok("asama 5 hiz_kaydi'ni ice aktariyor", "import hiz_kaydi" in d5)
ok("asama 5 gnina olcumu yaziyor", 'HK.yaz("gnina"' in d5)
ok("asama 5 yalnizca GERCEKTEN kosan parcayi oluyor",
   "olculen_poz" in d5 and "parca_t0" in d5)
ok("asama 5 GPU mu islemci mi oldugunu kaydediyor", "gpu=bool(use_gpu)" in d5)

print("\n== 10) durust Colab notu ==")
kaynak_ar = (KOK / "app" / "arayuz.py").read_text(encoding="utf-8")
ok("colab_notu fonksiyonu var", "def colab_notu" in kaynak_ar)
ok("not 'ne olacak' kutusuna bagli", "colab_notu()" in kaynak_ar)
for cumle in ("GARANTISINI vermiyor", "12 saat", "Sekmeyi kapatma",
              "Colab Pro"):
    ok(f"notta '{cumle}' geciyor", cumle in kaynak_ar)
ok("not hile ONERMIYOR, hile eklemedigini soyluyor",
   "canli tutan hicbir numara eklemedik" in kaynak_ar)

# A40 madde 7 / A38 madde 12-e: bu dosyalarda canli tutma hilesi OLMAYACAK.
# NOT: burada "document.querySelector" ARANMIYOR. Canli tutma hilelerinde
# gecer ama yayinlanan sitenin kendi JavaScript'inde de gecer (07_yayinla,
# kapak); aramak iki dogru dosyayi suclu gosteriyordu. Aranan sey hilenin
# KENDISI: Colab'in baglan dugmesine sahte tiklama ve benzerleri.
HILE = ("ClickConnect", "keep_alive", "keepalive", "colab-toolbar-button",
        "connect_button", "colab-connect")
tarandi = 0
for yol_ in list((KOK / "src").rglob("*.py")) + \
        list((KOK / "app").rglob("*.py")) + \
        list((KOK / "notebooks").rglob("*.ipynb")) + [KOK / "BASLAT.py"]:
    if not yol_.is_file():
        continue
    tarandi += 1
    govde = yol_.read_text(encoding="utf-8", errors="replace")
    for h in HILE:
        if h in govde:
            ok(f"{yol_.name} icinde '{h}' YOK", False, "hile bulundu")
ok(f"hicbir dosyada canli tutma hilesi yok ({tarandi} dosya)", True)

print("\n== 11) BASLA.ipynb varsayilani Drive'a BAGLANMIYOR ==")
nb = json.loads((KOK / "notebooks" / "BASLA.ipynb").read_text(encoding="utf-8"))
kod = "".join("".join(c["source"]) for c in nb["cells"]
              if c["cell_type"] == "code")
md = "".join("".join(c["source"]) for c in nb["cells"]
             if c["cell_type"] == "markdown")
# A56 (23 Aralik 2026): defter artik ISCI. Eskiden bir "sonuclarimi_kaydet"
# kutusu vardi ve varsayilani False olmasi onemliydi; isci Drive'a HIC
# dokunmuyor, yani soz daha da gucluydu artik -- kutu yok, baglanma yolu da
# yok. Denetim bunu olcuyor: varsayilan degil, HIC.
ok("Drive'a baglanma YOLU YOK (mount cagrisi hic gecmiyor)",
   "drive.mount" not in kod and "google.colab" not in kod, kod[:200])
ok("metinle tutarli ('Drive'a hic baglanilmaz')",
   "hic baglanilmaz" in md or "hiç bağlanılmaz" in md)
ok("defterde kayitli cikti yok",
   all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code"))
ok("defterde durust Colab notu var", "durust not" in md)

# BICIM ZORUNLU: hepsini_kostur.py'nin RE_SAYAC deseni tam olarak
# "GECEN: n   KALAN: m" bekliyor. Bu dosya once "64 gecti, 0 kaldi" diye
# yaziyordu; suit GECTI goruluyordu (karar donus koduyla veriliyor) ama 64
# denetim TOPLAMA HIC GIRMIYORDU. Ayni tuzak DEVAM.md 2.4'te 10 Aralik'ta
# yasanmis ve yazilmisti; bu dosya yazilirken yine dusuldu. Bicimi degistirme.
print(f"\nGECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
sys.exit(1 if KALAN else 0)
