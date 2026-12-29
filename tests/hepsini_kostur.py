#!/usr/bin/env python3
"""Butun regresyon testlerini sirayla kosturur ve tek bir ozet basar.

Her test kendi argv imzasina sahip (kimi proje kokunu, kimi src/ yolunu ve
gecici klasor istiyor); bu betik o imzalari tek yerde tutar, boylece hangi
testin nasil cagrildigini akilda tutmak gerekmez.

Eksik paket (rdkit / gradio) yuzunden kosamayan test BASARISIZ sayilmaz,
ATLANDI diye isaretlenir — ama ozet bunu acikca yazar, sessizce gecirmez.
Hicbir test projeye yazmaz; hepsi kendi gecici klasorunu kurar.

Kullanim:
    python tests/hepsini_kostur.py            # proje kokunden
    python tests/hepsini_kostur.py --hizli    # yavas olanlari (surec/zaman) atla
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
HIZLI = "--hizli" in sys.argv
# KAPSAM OLCUMU. Her suite AYRI BIR ALT SUREC olarak kosuyor (testler kendi
# GBM_ROOT'unu kuruyor, birbirine karismamalari gerekiyor). coverage'in alt
# surecleri kendiliginden izlemesi icin site-packages'a bir .pth koymak
# gerekiyor; bunun yerine her komutun basina ACIKCA "coverage run" konuyor.
# Sihir yok: hangi surecin olculdugu komutta gorunuyor.
KAPSAM = "--kapsam" in sys.argv

# Cok sureclilik (fork + import) yuzunden -I ile kosmayan testler
IZOLE_OLMAZ = {"test_zaman_asimi.py", "test_entegre.py"}
# Dakikalar surebilen, --hizli ile atlanan testler
YAVAS = {"test_zaman_asimi.py", "test_arayuz.py"}


def plan(gecici: Path):
    """[(dosya, argv listesi, kisa aciklama)] — tek dogruluk kaynagi."""
    zip_yolu = next(iter(sorted(KOK.glob("*.zip"))), None)
    isler = [
        ("test_hedefler.py", [str(KOK), str(gecici / "hedef")],
         "hedef katalogu + cozumleyici"),
        ("test_girdi_okuma.py", [str(KOK), str(gecici / "girdi")],
         "girdi kutuphanesi okuma (SDF/CSV/ZIP)"),
        ("test_gecici_dizin.py", [str(KOK)],
         "testler depo kokunu kirletemiyor (A46)"),
        ("test_asama45.py", [str(KOK)], "docking/rescoring yardimcilari"),
        ("test_asama7.py", [str(KOK / "src"), str(gecici / "a7")],
         "statik yayin kunyesi"),
        ("test_docking_sinir.py", [str(KOK / "src")], "docking sinir durumlari"),
        ("test_kismi_kayit.py", [str(KOK / "src"), str(gecici / "kismi")],
         "kapanmaya dayanikli calisma: ara kayit + kismi tablo"),
        ("test_hiz_kaydi.py", [str(KOK / "src"), str(gecici / "hiz")],
         "bu makinede olculen hiz: durust sure tahmini"),
        ("test_defter.py", [str(KOK / "src"), str(gecici / "defter")],
         "ligand defteri: hicbir ligand sessizce dusmez"),
        ("test_entegre.py", [str(KOK / "src"), str(gecici / "ent")],
         "asamalar arasi veri akisi"),
        ("test_giris.py", [str(KOK)], "giris + buton planlari"),
        ("test_arayuz.py", [str(KOK)], "arayuz ve sonuc sekmeleri"),
        ("test_alanlar.py", [str(KOK)],
         "cok kullanicili calisma alanlari + kuyruk"),
        ("test_onbellek.py", [str(KOK)],
         "paylasilan hedefe bagli onbellek"),
        ("test_temizlik.py", [str(KOK)],
         "eski alan / onbellek temizligi"),
        ("test_konsensus.py", [str(KOK)],
         "konsensus kucuk girdide (hesaplanamaz)"),
        ("test_chembl_hatasi.py", [str(KOK / "src")],
         "ChEMBL sunucusu web sayfasi dondurunce hata okunur mu"),
        ("test_hata_bildirimi.py", [str(KOK)],
         "hata bildirimi (varsayilan kapali, veri sizmiyor)"),
        ("test_capraz_hedef.py", [str(KOK)],
         "referans ilac esigi, capraz hedef kesisimi, yan hedef isareti"),
        ("test_filtreler.py", [str(KOK)],
         "etiket filtreleri: hicbiri elemiyor, her esigin kaynagi yazili"),
        ("test_testler.py", [str(KOK)],
         "kullanicinin test secimi (A69): varsayilan bugunku davranis, "
         "kapali test 'temiz' degil, eleyen tek sey kapi"),
        ("test_adim_araligi.py", [str(KOK)],
         "kullanicinin adim araligi (A68): varsayilan bugunku davranis, "
         "imkansiz secim kosum baslamadan reddediliyor, kosmayan adim "
         "sessiz kalmiyor"),
        ("test_yan_hedef_olcumu.py", [str(KOK), str(gecici / "a71")],
         "yan hedefe DOGRUDAN yerlestirme (A21/a, A71): olcum gercek, iki "
         "yol birbirine karismiyor, uydurma esik yok, 'ayni/ayri' secimi "
         "isliyor, 'Ek analizler' sekmesi kayittan kuruluyor"),
        ("test_ek_kosum.py", [str(KOK)],
         "ek kosum ve aktivite modeli (A70): D-MPNN iddiasi kalkti, eksik "
         "alanli ek kosum reddediliyor, yerlestirme tekrarlanmiyor, ana "
         "kosumun siralamasi silinmiyor, ana defter GPU istemiyor"),
        ("test_secim_gorunurlugu.py", [str(KOK)],
         "secim kipi ve ADMET kapisi kullaniciya gorunuyor mu"),
        ("test_kapak.py", [str(KOK)],
         "kapak sayfasi: ana hedef / yan hedef ayrimi, 'ornek kosum' cercevesi"),
        ("test_tema.py", [str(KOK)],
         "temalar ve sekmeler: okunabilirlik olcumu, tek kaynak"),
        # A74: sahne betigi SAHTE BIR DOM ICINDE gercekten kosturuluyor
        # (tests/sahne_deneme.mjs). Node yoksa o bolum atlandigini ACIKCA
        # yaziyor.
        ("test_sahne.py", [str(KOK)],
         "tema sahneleri (A74, A78): figur katmani gercekten cizilyor mu, "
         "hareket azaltilinca duruyor mu, yayindaki kopyalar taze mi"),
        ("test_simge.py", [str(KOK)],
         "logo (A73): sekme simgesi ve baslik isareti, dort kaynakta da "
         "bagli mi, rengi temayi mi izliyor"),
        ("test_dil.py", [str(KOK)],
         "ikinci dil (Ingilizce): iki sozluk esit mi, eksik ceviri "
         "sessizce Turkce gosteriliyor mu, dil adrese yaziliyor mu"),
        ("test_sayfa_dili.py", [str(KOK)],
         "uretilen sayfalarin ve isci mesajlarinin Ingilizcesi: anahtar "
         "Python ile tarayicida ayni mi, her metnin cevirisi var mi"),
        ("test_model_motoru.py", [str(KOK)],
         "asama 3: chemprop gercekten cagriliyor mu, yedege dusme sebebi"),
        ("test_tek_sayfa.py", [str(KOK)],
         "tek sonuc sayfasi: hedef secici, gomulu sonuclar, eski adres "
         "yonlendirmeleri"),
        ("test_ana_sayfa.py", [str(KOK)],
         "giris sayfasi (A84): eski #hedef baglari, yan hedef ayrimi, "
         "arama motoru etiketleri, dokunulmayan iki sayfa"),
        ("test_ogren.py", [str(KOK)],
         "'Ogren' yazilari (A84): taslak sizmiyor, kaynaksiz yazi "
         "yayinlanmiyor, olculen sayilar kosumdan"),
        ("test_video.py", [str(KOK)],
         "'Ogren' videolari (A90): sayilar veriden, cumleler yazidan, "
         "okuma hizi, guvenli alan, ses izi yok"),
        ("test_video_piksel.py", [str(KOK)],
         "piksel video (A90): en az 60 sn, okuma hizi, guvenli alan, "
         "kaynaklar, arac gecmiyor, ses izi yok"),
        # Suit dosyasi degil ama ayni yerden kossun: depoda CRLF/LF
        # karisikligi elle dogrulanmak zorundaydi, her commit'te
        # gozden kacabilirdi.
        ("satir_sonu_denetimi.py", [str(KOK)], "satir sonlari (CRLF/LF)"),
        ("test_zaman_asimi.py", [str(KOK / "src"), str(gecici / "za")],
         "zaman asimi + surec agaci"),
        # Bu suitin CANLI bolumu yalnizca yerel Worker acikken kosar
        # (ONKO_SUNUCU_TEST). Kapaliyken atlandigini ACIKCA yaziyor; "gecti"
        # diye gostermiyor. Acmak icin: cd sunucu && npm run sema && npm run yerel
        ("test_sunucu.py", [str(KOK), str(gecici / "sunucu")],
         "devam kodu sunucusu: fatura frenleri + uctan uca"),
        ("test_is_kuyrugu.py", [str(KOK), str(gecici / "is")],
         "sifreli is kuyrugu (A43): Worker + tarayici/Python sifreleme + sayfa"),
        ("test_admet_etiket.py", [str(KOK)],
         "P-gp (A22) ve hERG (A23): etiket, eleme degil"),
        ("test_devam_paketi.py", [str(KOK / "src"), str(gecici / "dp")],
         "sonuclari indirme ve kaldigi yerden devam (paket guvenligi)"),
        ("test_ornek_kutuphane.py", [str(KOK / "src"), str(gecici / "ok")],
         "hazir deneme kutuphaneleri (ic ice, belirlenmis secim)"),
        # A34/A35: lisans metinleri DOGRU mu ve YAYINLANAN sayfada
        # gercekten duruyor mu. Ikincisi asil sebep: A48'de metin
        # kaynakta duzelmis, sayfada eski kalmisti ve kimse gormemisti.
        ("test_lisans.py", [str(KOK)],
         "lisanslar: Apache 2.0 bozulmamis, CMNPD'nin ticari yasagi "
         "yayinlanan sayfada duruyor"),
    ]
    # ESKIDEN bu suite proje kokunde bir .zip bulunmasina BAGLIYDI; zip yoksa
    # atlaniyordu, yani denetimlerin bir kismi cogu makinede hic kosmuyordu.
    # A38 ile zip yukleme kalkti (kod GitHub'dan iniyor), bu yuzden test artik
    # hicbir dis dosyaya bagli degil ve HER ZAMAN kosuyor.
    isler.append(("test_baslatici.py", [str(KOK / "BASLAT.py")],
                  "tek baslatici: kipler, Drive istege bagliligi, GPU mesaji"))
    return isler


# Iki ozet bicimi var: "GECEN: n   KALAN: m" ve "GECTI: n   BASARISIZ: m".
RE_SAYAC = re.compile(r"(?:GECEN|GECTI):\s*(\d+)\s+(?:KALAN|BASARISIZ):\s*(\d+)")
# "rdkit kurulu degil" / "gradio kurulu degil" / ModuleNotFoundError
RE_ATLA = re.compile(r"(kurulu degil|ModuleNotFoundError)", re.I)


def main() -> int:
    # Her suite'in TAM ciktisi diske yazilir. Ara sira bir suite, makine
    # yuklu oldugu icin bekleme zaman asimina ugrayabiliyor; ekranda yalnizca
    # ozeti goren biri sebebi hic goremezdi.
    kayit_dizini = BURASI / "_son_kosu"
    kayit_dizini.mkdir(exist_ok=True)
    gecici = Path(tempfile.mkdtemp(prefix="gbm_testler_"))
    for alt in ("a7", "ent", "za", "hedef", "girdi"):
        (gecici / alt).mkdir(parents=True, exist_ok=True)

    satirlar = []
    toplam_gecen = toplam_kalan = 0
    basarisiz = atlanan = 0
    try:
        for dosya, argv, aciklama in plan(gecici):
            yol = BURASI / dosya
            if not yol.exists():
                satirlar.append(("YOK    ", dosya, "dosya bulunamadi", 0.0))
                basarisiz += 1
                continue
            if HIZLI and dosya in YAVAS:
                satirlar.append(("ATLANDI", dosya, "--hizli ile atlandi", 0.0))
                atlanan += 1
                continue
            if argv is None:
                # plan() bu suite'i kosturamayacagini bildirdi; sebebi
                # aciklamada yaziyor. Sessizce listeden dusurmuyoruz.
                satirlar.append(("ATLANDI", dosya, aciklama, 0.0))
                atlanan += 1
                continue

            komut = [sys.executable]
            if dosya not in IZOLE_OLMAZ:
                komut.append("-I")
            if KAPSAM:
                # --rcfile ACIKCA veriliyor: -I ortam degiskenlerini yok
                # saydigi icin COVERAGE_* ile ugrasmak kirilgan olurdu.
                komut += ["-m", "coverage", "run", "--parallel-mode",
                          f"--rcfile={KOK / '.coveragerc'}"]
            komut += [str(yol), *argv]

            print(f"\n{'=' * 70}\n>>> {dosya}  ({aciklama})\n{'=' * 70}",
                  flush=True)
            bas = time.time()
            # Testler kendi gecici kokunu GBM_ROOT ile kuruyor; miras kalan
            # bir GBM_ROOT testleri birbirine baglardi.
            ortam = dict(os.environ)
            ortam.pop("GBM_ROOT", None)
            sonuc = subprocess.run(komut, cwd=str(KOK), env=ortam,
                                   capture_output=True, text=True,
                                   encoding="utf-8", errors="replace")
            gecen_s = time.time() - bas
            cikti = (sonuc.stdout or "") + (sonuc.stderr or "")
            print(cikti.rstrip(), flush=True)
            kayit = kayit_dizini / f"{Path(dosya).stem}.log"
            kayit.write_text(
                f"komut: {' '.join(komut)}\nrc: {sonuc.returncode}\n"
                f"sure: {gecen_s:.1f} s\n{'-' * 70}\n{cikti}",
                encoding="utf-8", errors="replace")

            m = RE_SAYAC.search(cikti)
            if m:
                toplam_gecen += int(m.group(1))
                toplam_kalan += int(m.group(2))
            if sonuc.returncode == 0:
                durum, notu = "GECTI  ", m.group(0) if m else "gecti"
            elif RE_ATLA.search(cikti) and not m:
                durum, notu = "ATLANDI", "gereken paket kurulu degil"
                atlanan += 1
            else:
                durum, notu = "KALDI  ", (m.group(0) if m
                                          else f"rc={sonuc.returncode}")
                basarisiz += 1
            satirlar.append((durum, dosya, notu, gecen_s))
    finally:
        shutil.rmtree(gecici, ignore_errors=True)

    print("\n" + "=" * 70)
    print("OZET")
    print("=" * 70)
    for durum, dosya, notu, sure in satirlar:
        print(f"  [{durum}] {dosya:<24s} {notu:<34s} {sure:5.1f} s")
    print("-" * 70)
    print(f"  tekil kontrol: {toplam_gecen} gecti, {toplam_kalan} kaldi")
    print(f"  suite: {len(satirlar) - basarisiz - atlanan} gecti, "
          f"{basarisiz} basarisiz, {atlanan} atlandi")
    if atlanan:
        print("  ! ATLANDI olan suite'ler o kodu SINAMADI — eksik paketi kurup"
              " tekrar kostur.")
    print(f"  tam cikti: {kayit_dizini}")
    if basarisiz:
        print("  ! Bir suite kaldiysa once o dosyanin .log'una bak: bekleme"
              " zaman asimi, tek basina ondan sonraki denetimleri de dusurur.")
    print("SONUC: " + ("GECTI" if basarisiz == 0 else "BASARISIZ"))
    print("=" * 70)
    if KAPSAM:
        _kapsam_ozeti()
    return 0 if basarisiz == 0 else 1


def _kapsam_ozeti() -> None:
    """Alt sureclerin kapsam verisini birlestir ve rapor uret.

    HATA DURUMUNDA SUITI DUSURMUYOR: kapsam bir OLCUM, bir gecme kosulu
    degil. coverage kurulu degilse ya da birlestirme basarisiz olursa
    sebebi yazilir ve testlerin sonucu oldugu gibi kalir. Esik de yok:
    uydurma bir esik ya hic tutmaz ya da anlamsiz bir yesil verir.
    """
    print()
    print("=" * 70)
    print("  KAPSAM")
    print("=" * 70)
    rc = f"--rcfile={KOK / '.coveragerc'}"
    for ad, argv in (("combine", ["combine", "--quiet"]),
                     ("xml", ["xml"]),
                     ("report", ["report"])):
        c = subprocess.run([sys.executable, "-m", "coverage", *argv, rc],
                           cwd=str(KOK), capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        cikti = ((c.stdout or "") + (c.stderr or "")).rstrip()
        if c.returncode != 0:
            print(f"  [ATLANDI] coverage {ad} basarisiz (rc={c.returncode}).")
            for satir in cikti.splitlines():
                print(f"    {satir}")
            print("  Kapsam OLCULEMEDI; test sonucu bundan etkilenmiyor.")
            return
        if ad == "report" and cikti:
            print(cikti)
    print(f"\n  XML: {KOK / 'coverage.xml'}")


if __name__ == "__main__":
    sys.exit(main())
