#!/usr/bin/env python3
"""devam_paketi.py — sonuclari indirme ve kaldigi yerden devam etme.

NEDEN VAR (DUZELTILECEKLER A38 madde 9). Colab'da Drive'a baglanmak artik
istege bagli; baglanmayan kullanicinin sonuclari oturum kapaninca silinir.
Saatler suren bir taramanin boyle kaybolmasinin iki caresi var ve ikisi de
burada:

  a. **Indir:** is bitince (ya da yarim kalmisken) sonuclar tek bir zip
     olarak kullanicinin bilgisayarina iner.
  b. **Kaldigi yerden devam:** o zip yeni bir oturumda geri yuklenir ve
     tarama kaldigi asamadan surer (`run_all.py --from <asama>`).

TASARIM KARARLARI (hepsi olculerek verildi; olcum gercek bir EGFR
kosumunda, 200 bilesiklik girdiyle yapildi):

  * **`models/` PAKETE GIRMIYOR — 70 MB.** Icindeki BBB modeli ve ML modeli
    birer ONBELLEK: silinirse yeniden egitiliyor, sonucu degistirmiyorlar.
    70 MB'lik bir dosyayi indirmek, kullaniciyi zipi hic indirmemeye iter.
  * **`input/` ve `bin/` ASLA GIRMIYOR.** Molekul kutuphanesi kullanicinin
    kendi dosyasi (ve 11 MB), `bin/` ise Vina/GNINA ikilileri (GNINA tek
    basina 1,9 GB). Ikisi de yeni oturumda yeniden saglaniyor.
  * **`docking/` YALNIZCA devam paketinde.** 12 ligandlik kosumda 12,8 MB;
    200 ligandda yuz megabaytlari bulur. Sonuc paketine girmesi gereksiz
    (tablolar `results/` icinde), ama asama 5-6'dan devam etmek icin sart.
  * **Boyut HER ZAMAN yaziliyor.** Kullanici 200 MB'lik bir indirmeye
    farkinda olmadan girmesin.

GUVENLIK (yuklenen zip'e GUVENILMEZ, A27'deki ozenin aynisi):
  * Yol gecisi (`..`), mutlak yol, surucu harfi ve ters bolu REDDEDILIR.
  * Yalnizca BILINEN klasorler ve uzantilar acilir; geri kalani atlanir ve
    atlananlar SAYILARAK yazilir (sessizce atmak, eksik bir dosyanin
    sebebini aranamaz yapar).
  * Acilmis toplam boyut ve uye sayisi sinirlidir (zip bombasi).
  * Paketin hangi hedefe ait oldugu ve hangi surumle uretildigi icinde
    yazilidir; hedef uyusmazsa SESSIZCE devam EDILMEZ.
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402

PAKET_SURUMU = 1
KUNYE_ADI = "paket.json"

# Hangi klasor hangi kapsamda tasiniyor. Siralama onemsiz; ad -> aciklama.
SONUC_KLASORLERI = ("results", "figures", "site", "logs")
# "ara" kapsami (A40 madde 8-b): KENDILIGINDEN indirme icin kucuk paket.
# Olculen sebep: 12 ligandlik bir devam paketi 4,8 MB zip (21 MB acilmis,
# 159 dosya), yani ligand basina ~0,4 MB; 200 ligandta ~80 MB eder. Boyle
# bir dosyayi her on dakikada bir gradio.live tunelinden indirtmek hem
# yavas hem gereksiz. Oysa KOSUNUN CEVABI (tablolar) 12 ligandta 2,9 KB,
# yani ligand basina ~245 bayt: 200 ligandta ~50 KB. Sik indirilecek sey
# bu olmali. Devam ETMEK icin hala buyuk paket gerekir; o elle indiriliyor.
ARA_KLASORLERI = ("results",)
DEVAM_EK_KLASORLERI = ("interim", "docking")
TUM_KLASORLER = SONUC_KLASORLERI + DEVAM_EK_KLASORLERI

# "kosum" kapsami (A57 madde 5, 24 Aralik 2026): SUNUCUYA konan devam
# paketi. Icerigi "devam" ile ayni, SU IKI ALT KLASOR DISINDA:
#
#   docking/plip/       19 MB   asama 5'in PLIP cikti dosyalari
#   docking/complexes/  10 MB   reseptor+ligand birlesikleri
#
# Ikisi de asama 5'in URETTIGI seyler: `05_rescoring.py`
# `docking/docking_poses_best.sdf`i okuyup bu iki klasoru yaziyor (kodda
# okunan tek poz kaynagi o dosya). Yani devam etmek icin GEREKMIYORLAR;
# pahali olan yerlestirmenin kendisi ve onun ciktisi `poses/` + o SDF,
# ikisi birlikte ~1 MB.
#
# OLCULDU (24 Aralik, gercek kosum agaclari): egfr 9,2 -> 3,8 MB zip,
# ache 11,1 -> 3,5 MB, maob 10,9 -> 3,4 MB. Yaklasik UCTE BIRE iniyor.
#
# `interim/` BILEREK tam tutuluyor. Icinin cogu (ChEMBL etkinlik verisi,
# ADMET egitim kumeleri) herkes icin ayni ve yeniden indirilebilir, yani
# atmak caziptir; atilmadi, cunku hangi asamanin hangi ara dosyayi
# istedigi `ASAMA_GIRDILERI`nin kapsamadigi yerlerde de olabilir ve eksik
# bir dosya devami SESSIZCE kiran bir hata olurdu. 10 MB'lik bu klasor
# sikisinca ~2 MB; kazanci riske degmez.
KOSUM_ATLANAN = ("docking/plip", "docking/complexes")

# `docking/` bir butun olarak YALNIZCA devam paketinde; 12 ligandlik bir
# kosumda 12,8 MB, 200 ligandda yuz megabaytlari buluyor. Ama icindeki uc
# dosya sonucun KENDISI sayilir ve kucuktur: en iyi pozlarin SDF'i (3B
# goruntuleyici onu okuyor), yerlestirme kutusu ve temizlenmis reseptor.
# Bunlar olmadan indirilen sonuc paketiyle pozlara bakilamaz.
SONUC_DOCKING_DOSYALARI = ("docking_poses_best.sdf",
                           "docking_poses_top3.sdf", "interactions.json",
                           "grid_box.json", "receptor_clean.pdb")

# A61/3a (24 Aralik 2026). Yukaridaki listeye uc dosya eklendi; hepsi 3B
# poz goruntuleyicinin ihtiyaci ve hepsi kucuk:
#
#   docking_poses_top3.sdf  ligand basina `config.SITE_POZ_SAYISI` poz,
#                           EN IYISI isaretli ve her pozun kendi Vina
#                           skoru yazili (asama 4 uretiyor).
#   interactions.json       PLIP'in bulgularinin KUCUK hali: tur, rezidu,
#                           mesafe ve cizginin iki ucu (asama 5 uretiyor).
#                           PLIP'in kendi ciktisi 19 MB; o pakete girmiyor.
#   ligand_*_crystal.sdf    kristaldeki GERCEK ligand (EGFR'de AQ4):
#                           adayin uzerine bindirilip karsilastirilabilsin.
#
# `docking_poses_best.sdf` DE duruyor: asama 5 ve 6 onu okuyor ve indiren
# kisinin elindeki "en iyi poz" dosyasi odur. Ucuncusunun ilk pozuyla ayni
# olmasi bir tekrar, ama 41 kB (zip'te ~10 kB) karsiliginda iki taraf da
# kendi dosyasini bulmus oluyor.
#
# Kristal ligandin adi HEDEFE GORE DEGISIYOR (`ligand_AQ4_crystal.sdf`),
# bu yuzden desenle araniyor.
SONUC_DOCKING_DESENLERI = ("ligand_*_crystal.sdf",)

# Pakete girebilecek uzantilar. Liste DAR tutuldu: bilinmeyen bir uzanti
# atlanir, cunku yuklenen zip'ten diske yazilan her dosya bir risktir.
IZINLI_UZANTI = {".csv", ".json", ".sdf", ".pdb", ".pdbqt", ".txt", ".md",
                 ".log", ".html", ".png", ".svg", ".xml", ".smi", ".tsv"}

# Zip bombasi sinirlari. Gercek bir kosumun devam paketi ~20 MB; 2 GB ve
# 50 000 uye, mesru her koşumun kat kat ustunde.
EN_COK_UYE = 50_000
EN_COK_ACILMIS = 2 * 1024 * 1024 * 1024

# Hangi asamadan devam edebilmek icin hangi dosyalarin bulunmasi gerekiyor.
# Bu tablo TAHMIN DEGIL: her asamanin kendi kodunda ZORUNLU tuttugu girdi.
# (Ornegin asama 4, asama 3'un urettigi dl_selected_candidates.csv yoksa
# FileNotFoundError ile cokuyor -- DEVAM.md 2. bolumde olculmustu.)
ASAMA_GIRDILERI: Dict[int, Tuple[str, ...]] = {
    2: ("interim/cmnpd_standardized.csv",),
    3: ("interim/bbb_filtered_cmnpd.csv",),
    4: ("interim/dl_selected_candidates.csv",),
    5: ("results/docking_results.csv",),
    6: ("results/docking_results.csv",),
    7: ("results/consensus_ranking.csv",),
}

# ZORUNLU OLMAYAN ama SONUCU DEGISTIREN girdiler (A71, 25 Aralik 2026).
#
# Yukaridaki tablo "bu asama KOSAR MI" sorusunu yanitliyor. Ama bir asama
# kosuyor diye ayni sonucu uretmiyor. OLCULDU: yalnizca
# `results/docking_results.csv` varken asama 6 KOSTU (cikis 0) ama
# konsensusu UC bilesen yerine IKI bilesenle kurdu -- BBB bileseni dustu,
# cunku `results/cmnpd_admet_full.csv` yoktu. (`aktivite_tahmini` dusmedi:
# o kolon zaten docking_results.csv'nin icinde.)
#
# Bu tablo olmasaydi A68'in kapisi "asama 6'dan baslatabilirsin" der,
# kullanici da baslatir ve ELINDEKINDEN FARKLI, daha zayif bir siralama
# alirdi. Asama 6 bunu ekrana yaziyor, ama kapi yazmiyordu: kullanici
# secimini kapida yapiyor.
#
# Bu girdilerin eksikligi kosumu DURDURMAZ -- yalnizca UYARI uretir.
# Durdursaydi, bilerek kucuk bir paketle devam etmek isteyen kisiyi de
# engellerdik.
ASAMA_SONUCU_DEGISTIREN_GIRDILER: Dict[int, Dict[str, str]] = {
    6: {"results/cmnpd_admet_full.csv":
        "BBB bileseni konsensusten DUSER (uc bilesen yerine iki); "
        "siralama elinizdekinden farkli cikar. Bu dosyayi asama 2 uretir"},
}


def _temiz_ad(ad: str) -> str:
    return ad.replace("\\", "/").strip()


def guvenli_uye_mi(ad: str) -> bool:
    """Zip uyesi diske yazilabilir mi.

    Tek bir 'hayir' sebebi bile yeterli; burada gevsetme yapilmiyor.
    """
    a = _temiz_ad(ad)
    if not a or a.endswith("/"):
        return False
    if a.startswith("/") or ":" in a:          # mutlak yol / surucu harfi
        return False
    parcalar = a.split("/")
    if any(p in ("", ".", "..") for p in parcalar):
        return False
    if a == KUNYE_ADI:
        return True
    # <hedef>/<klasor>/... bicimi
    if len(parcalar) < 3:
        return False
    if parcalar[1] not in TUM_KLASORLER:
        return False
    return Path(a).suffix.lower() in IZINLI_UZANTI


def sonuc_docking_dosyalari(hedef_kok: Path) -> List[Path]:
    """`docking/` icinden SONUCA giren dosyalar (varsa, sirali ve tekil).

    Hem indirme paketi hem iscinin sonuc paketi burayi kullaniyor
    (`is_isci.poz_dosyalari`), yani liste TEK yerde. Sembolik bag
    REDDEDILIR: zip'e klasor disindan dosya cekebilir.
    """
    docking = hedef_kok / "docking"
    bulunan: List[Path] = []
    for ad in SONUC_DOCKING_DOSYALARI:
        p = docking / ad
        if p.is_file() and not p.is_symlink():
            bulunan.append(p)
    for desen in SONUC_DOCKING_DESENLERI:
        for p in sorted(docking.glob(desen)):
            if p.is_file() and not p.is_symlink() and p not in bulunan:
                bulunan.append(p)
    return bulunan


def klasorler(kapsam: str) -> Tuple[str, ...]:
    if kapsam == "ara":
        return ARA_KLASORLERI
    if kapsam == "sonuc":
        return SONUC_KLASORLERI
    if kapsam in ("devam", "kosum"):
        return TUM_KLASORLER
    raise ValueError(
        f"kapsam 'ara', 'sonuc', 'devam' ya da 'kosum' olmali: {kapsam!r}")


def icindekiler(kok: Path, hedef: str,
                kapsam: str = "devam") -> List[Tuple[str, Path]]:
    """Pakete girecek (zip icindeki ad, diskteki yol) ciftleri."""
    secilen: List[Tuple[str, Path]] = []
    if kapsam == "sonuc":
        for p in sonuc_docking_dosyalari(kok / hedef):
            secilen.append((f"{hedef}/docking/{p.name}", p))
    for klasor in klasorler(kapsam):
        kaynak = kok / hedef / klasor
        if not kaynak.is_dir():
            continue
        for p in sorted(kaynak.rglob("*")):
            if not p.is_file() or p.is_symlink():
                continue
            if p.suffix.lower() not in IZINLI_UZANTI:
                continue
            bagil = f"{klasor}/{p.relative_to(kaynak).as_posix()}"
            # "kosum": asama 5'in yeniden uretebildigi iki agir alt klasor
            # disarida (gerekcesi ve olcumu KOSUM_ATLANAN'in yaninda).
            if kapsam == "kosum" and any(
                    bagil.startswith(a + "/") for a in KOSUM_ATLANAN):
                continue
            ad = f"{hedef}/{bagil}"
            if guvenli_uye_mi(ad):
                secilen.append((ad, p))
    return secilen


def tamamlanan_asamalar(kok: Path, hedef: str) -> List[int]:
    """Ciktilarina bakarak hangi asamalarin kostugunu soyler."""
    tamam = []
    for asama, girdiler in ASAMA_GIRDILERI.items():
        # Asama N'in GIRDISI varsa, onu ureten asama (N-1) tamamlanmistir.
        if all((kok / hedef / g).is_file() for g in girdiler):
            tamam.append(asama - 1)
    return sorted(set(tamam))


def devam_edilebilir_asamalar(kok: Path, hedef: str) -> List[int]:
    """Bu kokten hangi asamalarin BASLATILABILECEGI."""
    return sorted(a for a, girdiler in ASAMA_GIRDILERI.items()
                  if all((kok / hedef / g).is_file() for g in girdiler))


def kunye(hedef: str, kapsam: str, dosyalar: List[str],
          tamam: List[int], devam: List[int],
          boyut: int) -> Dict:
    """Paketin icine konan kunye.

    Hedef ve surum ZORUNLU: baska bir hedefin paketini sessizce acmak,
    hatasiz ama yanlis bir kosum uretir (ornegin EGFR sonuclarini VEGFR2
    klasorune dokmek).
    """
    return {
        "surum": PAKET_SURUMU,
        "hedef": hedef,
        "kapsam": kapsam,
        "tarih": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "dosya_sayisi": len(dosyalar),
        "acilmis_boyut": boyut,
        "tamamlanan_asamalar": tamam,
        "devam_edilebilir_asamalar": devam,
        "iceri_girmeyenler": {
            "models/": "onbellek; silinse yeniden egitiliyor (olculen: 70 MB)",
            "input/": "senin molekul kutuphanen; yeni oturumda yeniden verilir",
            "bin/": "Vina/GNINA ikilileri (GNINA tek basina 1,9 GB)",
            "onbellek/": "paylasilan onbellek; yeniden olusturulur",
        },
        "not": ("Bu paket OnkoSilico ile uretildi. Yeni bir oturumda "
                "arayuzden yukleyip kaldigin asamadan devam edebilirsin."),
    }


def gercek_cikti_var(secilen: List[Tuple[str, Path]]) -> bool:
    """Pakette GERCEK bir cikti var mi.

    Asama ozetleri (`logs/*_summary.json`) tek baslarina "sonuc" sayilmaz:
    bir kosu baslayip hemen dustuyse yalnizca onlar olusur ve ICI BOS bir
    zip indirilebilirdi. Bu daha once olculmus ve duzeltilmisti; paketleme
    tek yola tasinirken ayni tuzaga dusuldu ve ayni test yakaladi.
    """
    return any(a.split("/")[1] != "logs" for a, _ in secilen)


def paket_yap(kok: Path, hedef: str, cikti: Path,
              kapsam: str = "devam") -> Dict:
    """Zip'i uretir ve ne koydugunu anlatan ozeti dondurur."""
    secilen = icindekiler(kok, hedef, kapsam)
    if not secilen or not gercek_cikti_var(secilen):
        raise FileNotFoundError(
            f"{kok / hedef} icinde paketlenecek sonuc yok: tablo, grafik ya "
            f"da ara dosya uretilmemis (yalnizca asama gunlukleri var). Once "
            f"bir kosu tamamlanmali.")
    boyut = sum(p.stat().st_size for _, p in secilen)
    k = kunye(hedef, kapsam, [a for a, _ in secilen],
              tamamlanan_asamalar(kok, hedef),
              devam_edilebilir_asamalar(kok, hedef), boyut)
    cikti.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(cikti, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(KUNYE_ADI, json.dumps(k, ensure_ascii=False, indent=2))
        for ad, p in secilen:
            z.write(p, ad)
    k["zip_boyutu"] = cikti.stat().st_size
    k["zip_yolu"] = str(cikti)
    return k


def paketi_oku(zip_yolu: Path) -> Dict:
    """Kunyeyi zip'i ACMADAN okur (hedef/surum denetimi icin)."""
    with zipfile.ZipFile(zip_yolu) as z:
        if KUNYE_ADI not in z.namelist():
            raise ValueError(
                "Bu zip bir OnkoSilico devam paketi degil (paket.json yok). "
                "Arayuzun 'Sonuclari indir' dugmesiyle uretilen dosyayi yukle.")
        try:
            k = json.loads(z.read(KUNYE_ADI).decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            raise ValueError(f"Paketin kunyesi okunamadi: {e}") from None
    if not isinstance(k, dict) or not k.get("hedef"):
        raise ValueError("Paketin kunyesinde hedef yazmiyor; acilmiyor.")
    if int(k.get("surum", 0)) > PAKET_SURUMU:
        raise ValueError(
            f"Paket daha yeni bir surumle uretilmis (paket {k.get('surum')}, "
            f"bu kurulum {PAKET_SURUMU}). Araci guncelle.")
    return k


def paketi_ac(zip_yolu: Path, kok: Path,
              beklenen_hedef: Optional[str] = None) -> Dict:
    """Paketi calisma alanina acar. GUVENILMEZ girdi varsayimiyla."""
    k = paketi_oku(zip_yolu)
    hedef = str(k["hedef"])
    if beklenen_hedef and hedef != beklenen_hedef:
        raise ValueError(
            f"Paket '{hedef}' hedefine ait, sen '{beklenen_hedef}' "
            f"calisiyorsun. Ya hedefi '{hedef}' yap ya da dogru paketi yukle. "
            f"(Yanlis hedefe acmak hatasiz ama YANLIS bir kosum uretirdi.)")

    yazilan, atlanan, toplam = [], [], 0
    with zipfile.ZipFile(zip_yolu) as z:
        bilgiler = z.infolist()
        if len(bilgiler) > EN_COK_UYE:
            raise ValueError(f"Pakette {len(bilgiler)} dosya var; sinir "
                             f"{EN_COK_UYE}. Acilmiyor.")
        acilmis = sum(b.file_size for b in bilgiler)
        if acilmis > EN_COK_ACILMIS:
            raise ValueError(
                f"Paket acildiginda {acilmis/1e9:.1f} GB yer kaplıyor; sinir "
                f"{EN_COK_ACILMIS/1e9:.1f} GB. Acilmiyor.")
        for b in bilgiler:
            ad = _temiz_ad(b.filename)
            if ad == KUNYE_ADI:
                continue
            if not guvenli_uye_mi(ad) or ad.split("/")[0] != hedef:
                atlanan.append(ad)
                continue
            varis = (kok / ad).resolve()
            # Ikinci savunma hatti: cozulen yol gercekten kokun ICINDE mi.
            # guvenli_uye_mi zaten eliyor, ama sembolik bag ya da garip bir
            # kodlama ile kaciran bir ad olursa burada duruyor.
            if not str(varis).startswith(str(kok.resolve())):
                atlanan.append(ad)
                continue
            varis.parent.mkdir(parents=True, exist_ok=True)
            with z.open(b) as kaynak, open(varis, "wb") as hedef_dosya:
                while True:
                    parca = kaynak.read(1 << 20)
                    if not parca:
                        break
                    hedef_dosya.write(parca)
                    toplam += len(parca)
            yazilan.append(ad)
    return {"hedef": hedef, "kapsam": k.get("kapsam"),
            "yazilan": yazilan, "atlanan": atlanan, "boyut": toplam,
            "devam_edilebilir_asamalar": devam_edilebilir_asamalar(kok, hedef),
            "kunye": k}


# --------------------------------------------------------------------------
# ELLE YUKLEME YOLU (A71 madde 8): indirilen SONUC zip'inden ek kosum
# --------------------------------------------------------------------------
# NEDEN VAR: ek kosum normalde ana kosumun devam paketini SUNUCUDAN okuyor.
# O paket isin 7 gunluk suresi dolunca siliniyor. 7 gunu gecmis bir is ya
# da baska bir bilgisayarda indirilmis bir sonuc icin otomatik yol
# calismaz; o zaman kullanici elindeki zip'i DOGRUDAN Colab defterine
# yukluyor. Dosya SUNUCUYA GITMIYOR: sunucudaki girdi tavani 8 MB, sonuc
# paketi bundan buyuk olabiliyor ve dosyanin sunucudan gecmesine gerek de
# yok (sunucu zaten icerigi goremiyor).
#
# IKI AYRI DUZEN VAR, ikisi de kabul ediliyor:
#   * SONUC paketi (`is_isci.sonuc_paketi`): uyeler `results/...`,
#     `site/...`, `docking/<ad>` -- HEDEF ONEKI YOK, `paket.json` yok.
#     Kullanicinin sayfadan indirdigi dosya budur.
#   * DEVAM paketi (`paketi_yaz`): uyeler `<hedef>/results/...`,
#     `paket.json` var. Sunucudan inen, `interim/` de tasiyan paket.
# Hangisi oldugu BULUNUYOR ve kullaniciya YAZILIYOR: yanlis dosyayi
# yukleyen kisi "hicbir sey olmadi" ile birakilmamali.
#
# SONUC PAKETINDE OLMAYANLAR (durust sinir): `interim/` ve `docking/`un
# buyuk kismi. Yani elle yukleme yoluyla asama 1-4 TEKRAR KOSTURULAMAZ;
# ek kosumun kostugu asamalar (yan hedef yerlestirmesi, 5'in CNN kismi,
# 6, 7) icin gereken dosyalar vardir.
SONUC_PAKETI_KLASORLERI = ("results", "figures", "site", "logs", "docking")


def zip_duzeni(zip_yolu: Path) -> str:
    """'devam' (hedef önekli, künyeli) mi, 'sonuc' mu, 'bilinmiyor' mu."""
    with zipfile.ZipFile(zip_yolu) as z:
        adlar = [_temiz_ad(b.filename) for b in z.infolist()
                 if not b.filename.endswith("/")]
    if any(a == KUNYE_ADI for a in adlar):
        return "devam"
    ilkler = {a.split("/")[0] for a in adlar if "/" in a}
    if ilkler & set(SONUC_PAKETI_KLASORLERI):
        return "sonuc"
    return "bilinmiyor"


def sonuc_zipini_ac(zip_yolu: Path, kok: Path, hedef: str) -> Dict:
    """İNDİRİLEN sonuç zip'ini `<kok>/<hedef>/` altına aç (güvenilmez girdi).

    `paketi_ac`in yaptığı her denetim burada da var: üye sayısı, açılmış
    boyut, yol kaçışı, uzantı beyaz listesi. Tek farkı, üye adlarında
    hedef öneki ARAMIYOR — sonuç paketinde o önek yok.
    """
    yazilan, atlanan, toplam = [], [], 0
    varis_kok = (kok / hedef).resolve()
    with zipfile.ZipFile(zip_yolu) as z:
        bilgiler = z.infolist()
        if len(bilgiler) > EN_COK_UYE:
            raise ValueError(f"Zip'te {len(bilgiler)} dosya var; sinir "
                             f"{EN_COK_UYE}. Acilmiyor.")
        acilmis = sum(b.file_size for b in bilgiler)
        if acilmis > EN_COK_ACILMIS:
            raise ValueError(
                f"Zip acildiginda {acilmis/1e9:.1f} GB yer kapliyor; sinir "
                f"{EN_COK_ACILMIS/1e9:.1f} GB. Acilmiyor.")
        for b in bilgiler:
            ad = _temiz_ad(b.filename)
            parcalar = ad.split("/")
            if (not ad or ad.endswith("/") or ad.startswith("/")
                    or ":" in ad
                    or any(x in ("", ".", "..") for x in parcalar)
                    or len(parcalar) < 2
                    or parcalar[0] not in SONUC_PAKETI_KLASORLERI
                    or Path(ad).suffix.lower() not in IZINLI_UZANTI):
                atlanan.append(ad)
                continue
            varis = (varis_kok / ad).resolve()
            # Ikinci savunma hatti: cozulen yol gercekten hedefin ICINDE mi.
            if not str(varis).startswith(str(varis_kok)):
                atlanan.append(ad)
                continue
            varis.parent.mkdir(parents=True, exist_ok=True)
            with z.open(b) as kaynak, open(varis, "wb") as cikti:
                while True:
                    parca = kaynak.read(1 << 20)
                    if not parca:
                        break
                    cikti.write(parca)
                    toplam += len(parca)
            yazilan.append(ad)
    return {"hedef": hedef, "kapsam": "sonuc", "duzen": "sonuc",
            "yazilan": yazilan, "atlanan": atlanan, "boyut": toplam,
            "dosya_sayisi": len(yazilan),
            "devam_edilebilir_asamalar": devam_edilebilir_asamalar(kok, hedef)}


def ozet_metni(bilgi: Dict) -> str:
    """Kullaniciya gosterilecek sade ozet (indirme tarafı)."""
    mb = bilgi.get("zip_boyutu", 0) / 1e6
    kapsam = bilgi.get("kapsam")
    if kapsam == "ara":
        ne = "yalnizca sonuc tablolari (kucuk)"
    elif kapsam == "sonuc":
        ne = "sonuc tablolari, grafikler ve sonuc sayfasi"
    else:
        ne = "sonuclar + devam icin gereken ara dosyalar"
    satir = [f"Paket hazir: {ne}.",
             f"Dosya sayisi: {bilgi.get('dosya_sayisi')} — "
             f"indirilecek boyut: {mb:.1f} MB."]
    devam = bilgi.get("devam_edilebilir_asamalar") or []
    if kapsam == "devam" and devam:
        satir.append("Bu paketle su asamalardan devam edilebilir: "
                     + ", ".join(str(a) for a in devam) + ".")
    elif kapsam in ("sonuc", "ara"):
        satir.append("Bu paket DEVAM ETMEK ICIN DEGIL, yalnizca sonuclari "
                     "saklamak icin; devam etmek istersen 'devam paketi' indir.")
    satir.append("Icinde OLMAYANLAR: molekul kutuphanen, program ikilileri ve "
                 "yeniden uretilebilen model dosyalari (hepsi birlikte "
                 "yuzlerce megabayt tutardi).")
    return "\n".join(satir)


def acilis_metni(bilgi: Dict) -> str:
    """Kullaniciya gosterilecek sade ozet (yukleme tarafı)."""
    satir = [f"Paket acildi: {len(bilgi['yazilan'])} dosya "
             f"({bilgi['boyut']/1e6:.1f} MB), hedef: {bilgi['hedef']}."]
    if bilgi["atlanan"]:
        # Atlananlari SAYIYLA soylemek sart: sessizce atmak, eksik bir
        # dosyanin sebebini aranamaz yapar.
        satir.append(f"Taninmayan {len(bilgi['atlanan'])} dosya ATLANDI "
                     f"(ornek: {', '.join(bilgi['atlanan'][:3])}).")
    devam = bilgi.get("devam_edilebilir_asamalar") or []
    if devam:
        satir.append("Su asamalardan devam edebilirsin: "
                     + ", ".join(str(a) for a in devam)
                     + f". Onerilen: {max(devam)}.")
    else:
        # Eksik girdiyle sessizce baslamak en kotusu: asama ya cokluyor ya
        # da eski/eksik veriyle yanlis sonuc uretiyor.
        satir.append("DIKKAT: bu paketle hicbir asamadan devam edilemiyor — "
                     "icindeki ara dosyalar eksik. Tarama bastan baslamali.")
    return "\n".join(satir)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Sonuclari paketle / devam paketini ac")
    ap.add_argument("--hedef", default=None)
    ap.add_argument("--kok", default=None)
    ap.add_argument("--kapsam", choices=("ara", "sonuc", "devam"),
                    default="devam")
    ap.add_argument("--yaz", metavar="ZIP",
                    help="paketi bu dosyaya yaz")
    ap.add_argument("--ac", metavar="ZIP",
                    help="bu paketi calisma alanina ac")
    args = ap.parse_args()

    kok = Path(args.kok).expanduser() if args.kok else config.PROJECT_ROOT
    hedef = args.hedef or config.HEDEF.anahtar

    if args.ac:
        bilgi = paketi_ac(Path(args.ac), kok)
        print(acilis_metni(bilgi))
        return 0
    cikti = Path(args.yaz) if args.yaz else (
        kok / f"onkosilico_{hedef}_{args.kapsam}.zip")
    bilgi = paket_yap(kok, hedef, cikti, args.kapsam)
    print(ozet_metni(bilgi))
    print(f"Yazildi: {bilgi['zip_yolu']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
