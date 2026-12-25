#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""testler.py — KULLANICININ SEÇTİĞİ TESTLER (A69).

Bu modül tek bir soruyu yanıtlıyor: *bu koşumda hangi testler yapılacak?*
Seçim üç başlıkta toplanıyor ve hepsinin varsayılanı BUGÜNKÜ DAVRANIŞTIR,
yani hiçbir şey seçmeyen kullanıcı için hiçbir şey değişmez.

  1. **Ön eleme kapısı** (`kapi`) — molekül kaybettiren TEK yer. Varsayılanı
     "katalog": hedefin kendi kapısı (beyinle ilgili hedefte kan-beyin
     bariyeri kapısı, değilse Lipinski + Veber). Kullanıcı başka bir kapı
     seçebilir ya da kapıyı tamamen KAPATABİLİR (Arat'ın kararı,
     25 Aralık 2026).
  2. **ADMET uç noktaları** (`admet`) — dokuz etiket modeli; hiçbiri eleme
     yapmaz. Varsayılan: hepsi. Tek tek kapatılabilir.
  3. **İlaç benzerliği etiketleri** (`ilac_benzerligi`) — Ghose, Muegge,
     PAINS, Brenk, NIH, SA, NP. Ucuzlar ve hiçbiri eleme yapmaz;
     kapatmanın tek kazancı daha sade bir tablodur.

NEDEN BU MODÜL VAR — ELLE YAZILMIŞ LİSTE OLMASIN DİYE
=====================================================
Seçenek listeleri burada ÜRETİLİYOR, yazılmıyor: ADMET uç noktaları
`admet_modelleri.HEDEFLER`'den, ilaç benzerliği etiketleri
`filtreler.kaynak_tablosu()`'ndan geliyor. Kayda yeni bir test eklendiğinde
sayfada kendiliğinden seçenek olur (A69 tasarım maddesi 2). Sayfaya elle
yazılmış bir kopya bırakılsaydı, yarın eklenen bir uç nokta sayfada hiç
görünmezdi — A48'in dersi tam olarak buydu.

ÜÇ DEĞİŞMEZ (bozulursa kullanıcı yanlış okur)
=============================================
  * **Kapalı test "temiz" DEĞİLDİR.** Kapatılan her şey künyeye ve sonuç
    sayfasına "KAPATILDI" diye yazılır; modelin temiz kademesinin sözcüğü
    (`admet_modelleri.KADEME_UYARI_YOK`) kapalı bir uç nokta için hiçbir
    yerde kullanılmaz. Üstelik "kullanıcı kapattı" ile "model bu molekülü
    tahmin edemedi" AYRI yazılır: ikisi bambaşka şeyler.
  * **Farklı kapıyla yapılmış iki koşumun sıraları kıyaslanamaz.**
    Konsensüs skoru bir Z-skorudur, yani aynı koşumdaki moleküllere göre
    hesaplanır; kapı değişince yerleştirmeye giren küme ve dolayısıyla
    sıralama da değişir.
  * **Beyinle ilgili bir hedefte BBB kapısı kapalı koşan sonuç "beyne
    geçebilir" iddiası TAŞIMAZ** (A4: projenin amacı önce glioblastoma).
    Sonuç sayfasının en üstünde bunu söyleyen şerit zorunludur.

Buradaki her fonksiyon SAFTIR: dosya okumaz, ekrana basmaz, ağa çıkmaz.
Böylece hem işçi (`src/is_isci.py`) hem aşama 2 hem de testler aynı
doğrulamayı çağırabiliyor — iki ayrı doğrulama yazılsaydı biri ötekinin
kabul ettiğini reddederdi.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# ---------------------------------------------------------------------------
# 1. ÖN ELEME KAPISI
# ---------------------------------------------------------------------------
KAPI_KATALOG = "katalog"
KAPI_BBB = "bbb"
KAPI_ILAC = "ilac_benzeri"
KAPI_YOK = "yok"

# Her seçeneğin yanında NE YAPTIĞI ve kullanıcının bilmesi gereken sınırı
# duruyor. Metinler tek yerde: sayfa, işçi, rapor ve site buradan okuyor.
KAPI_SECENEKLERI: Dict[str, Dict[str, str]] = {
    KAPI_KATALOG: {
        "ad": "Hedefin kendi kapısı (önerilen)",
        "ne_yapar": ("Katalogta o hedef için yazılı olan kapı uygulanır: "
                     "beyinle ilgili hedeflerde kan-beyin bariyeri kapısı, "
                     "ötekilerde ilaç-benzerliği kapısı (Lipinski + Veber). "
                     "Hangi kapının neden seçildiği hedefin kendi "
                     "gerekçesinde yazılı."),
        "sinir": "",
    },
    KAPI_BBB: {
        "ad": "Kan-beyin bariyeri kapısı (elle seçildi)",
        "ne_yapar": ("Hedef beyinle ilgili olmasa bile kan-beyin bariyeri "
                     "kural kapısı uygulanır."),
        "sinir": ("Beyinle ilgili OLMAYAN bir hedefte bu kapı bilimsel "
                  "olarak yanlıştır: beyne geçmeyen bir molekül o hedef "
                  "için kusurlu değildir. Ayrıca öğrenilmiş BBB olasılığı "
                  "yalnızca beyinle ilgili hedeflerde eğitilir, yani bu "
                  "seçimde kapı KURAL kapısından ibarettir."),
    },
    KAPI_ILAC: {
        "ad": "İlaç-benzerliği kapısı: Lipinski + Veber (elle seçildi)",
        "ne_yapar": ("Hedef beyinle ilgili olsa bile kan-beyin bariyeri "
                     "kapısı yerine Lipinski + Veber uygulanır."),
        "sinir": ("Beyinle ilgili bir hedefte bu seçim kan-beyin bariyerine "
                  "HİÇ bakılmaması demektir: sonuç 'beyne geçebilir' "
                  "iddiası taşımaz."),
    },
    KAPI_YOK: {
        "ad": "Kapı YOK — hiçbir molekül elenmesin",
        "ne_yapar": ("Ön elemede hiçbir molekül düşmez; getirdiğin "
                     "moleküllerin tamamı yerleştirmeye girer."),
        # "Kiyaslanamaz" BURADA YAZMIYOR: kiyaslanabilirlik her secim icin
        # gecerli, o yuzden kirmizi uyarinin 3. maddesinde ve sayfanin
        # "ELLE DEGISTIRDIN" cumlesinde bir kez soyleniyor. Burada da
        # yazarken tarayicida olculdu: ayni soz kutuda iki kez cikiyordu.
        "sinir": ("Yerleştirme en uzun adımdır, yani koşum belirgin biçimde "
                  "uzar. Elenmemiş olmak 'uygun' demek değildir: kapının "
                  "sorduğu soru hiç sorulmamış olur."),
    },
}

# ---------------------------------------------------------------------------
# 2. KULLANICIYA GÖSTERİLECEK KIRMIZI UYARI (Arat'ın kararı, 25 Aralık 2026)
# ---------------------------------------------------------------------------
# "Seçimin ÜSTÜNDE kırmızı bir uyarı olsun. Uyarının metnini kod oturumu
# yazar." — içermesi istenen dört şey aşağıdaki dört maddedir.
UYARI_BASLIK = "Bu bölümdeki ayarlar bilimsel sonucu DEĞİŞTİRİR"


def uyari_maddeleri() -> Tuple[str, ...]:
    """Kırmızı uyarının dört maddesi (Arat'ın istediği dört şey).

    SABİT BİR DEMET DEĞİL, fonksiyon: ikinci madde modelin temiz kademesinin
    sözcüğünü kullanıyor ve o sözcüğün tek kaynağı
    `admet_modelleri.KADEME_UYARI_YOK`. Sabit yazılsaydı, sözcük değişince
    uyarı bir şey, etiketin kendisi başka bir şey derdi.
    """
    import admet_modelleri as _AM  # noqa: PLC0415
    return (
        "Buradaki her seçim koşumun sonucunu değiştirir; varsayılanları "
        "bırakırsan araç bugünkü haliyle, önerilen ayarlarla koşar.",
        "Kapalı bir test \"temiz\" demek DEĞİLDİR: o soru hiç sorulmamış "
        "olur. Sonuç sayfası kapalı her testi \"KAPATILDI\" diye yazar, "
        f"\"{_AM.KADEME_UYARI_YOK}\" diye değil.",
        "Farklı ayarlarla yapılmış iki koşumun sıraları birbiriyle "
        "KIYASLANAMAZ: konsensüs skoru aynı koşumdaki moleküllere göre "
        "hesaplanan göreli bir skordur.",
        "Beyinle ilgili bir hedefte kan-beyin bariyeri kapısını kapatırsan "
        "sonuç \"beyne geçebilir\" iddiası TAŞIMAZ; sonuç sayfası bunu en "
        "üstte yazar.",
    )

# Kapalı bir uç nokta için etiket kolonuna yazılan söz. "bakilmadi"dan
# AYRI bir söz, bilerek: "kullanıcı kapattı" ile "model bu molekülü tahmin
# edemedi" aynı şey değil (A69 tasarım maddesi 3).
KAPATILDI = "KAPATILDI (kullanıcı bu testi istemedi)"


# ---------------------------------------------------------------------------
# Kayıtlardan üretilen seçenek listeleri
# ---------------------------------------------------------------------------
def admet_uclari() -> List[Dict[str, str]]:
    """Seçilebilir ADMET uç noktaları — `admet_modelleri.HEDEFLER`'den.

    Liste ELLE YAZILMIYOR: kayda bir uç nokta eklendiğinde burada da,
    sayfada da kendiliğinden görünür.
    """
    import admet_modelleri as AM  # noqa: PLC0415
    cikti = []
    for anahtar in sorted(AM.HEDEFLER):
        h = AM.HEDEFLER[anahtar]
        cikti.append({
            "anahtar": anahtar,
            "kisa": str(h.get("kisa") or anahtar),
            "soru": str(h.get("soru") or ""),
            "madde": str(h.get("madde") or ""),
        })
    return cikti


def admet_anahtarlari() -> List[str]:
    """İzin listesi: kabul edilen ADMET uç noktası adları."""
    import admet_modelleri as AM  # noqa: PLC0415
    return sorted(AM.HEDEFLER)


def ilac_benzerligi_etiketleri() -> List[Dict[str, str]]:
    """Kapatılabilen ucuz etiketler — `filtreler`den okunuyor.

    NEDEN TEK ANAHTAR ALTINDA: bunlar tek tek seçilmiyor, bir GRUP olarak
    açılıp kapanıyor. Sebep ölçülmüş bir şey değil, tasarım: hepsi RDKit
    ile molekül başına milisaniyelerde hesaplanıyor, yani tek tek
    kapatmanın bir kazancı yok; kapatmanın tek kazancı daha sade bir
    tablodur (A69'un kendi sözü). Liste yine de kayıttan üretiliyor ki
    kullanıcı neyin kapandığını adıyla görsün.
    """
    import filtreler as FL  # noqa: PLC0415
    tablo = FL.kaynak_tablosu()
    # Lipinski, Veber ve QED DIŞARIDA: ilk ikisi CNS dışı hedeflerde
    # ELEYEN kapının parçası (kapı başlığından yönetiliyor), QED ise CNS
    # dışı hedeflerde birleşik SKORUN kendisi -- kapatılırsa sıralama
    # bileşeni kaybolurdu. Kapatılabilir olanlar yalnızca gerçekten
    # ETİKET olanlar.
    disarida = {"lipinski", "veber", "qed"}
    cikti = []
    for anahtar in tablo:
        if anahtar in disarida:
            continue
        bilgi = tablo[anahtar]
        cikti.append({"anahtar": anahtar,
                      "ad": str(bilgi.get("ad") or anahtar),
                      "ne_ise_yarar": str(bilgi.get("ne_ise_yarar") or "")})
    return cikti


def varsayilan() -> Dict[str, Any]:
    """Bugünkü davranış. Seçim yapılmazsa bu geçerli."""
    return {"kapi": KAPI_KATALOG, "admet": None, "ilac_benzerligi": True}


def varsayilan_mi(secim: Optional[Dict[str, Any]]) -> bool:
    """Seçim bugünkü davranıştan farklı mı? (sayfadaki gösterge için)"""
    return not degisen_ayarlar(secim)


def degisen_ayarlar(secim: Optional[Dict[str, Any]]) -> List[str]:
    """Varsayılandan AYRILAN ayarların insan okuyacağı listesi.

    Kapalı bir bölümde unutulan bir ayar sessiz bir sonuç değişikliği
    olurdu; sayfa bu listenin UZUNLUĞUNU bölüm başlığında gösteriyor
    (A69'dan çıkan iş (b)).
    """
    if not secim:
        return []
    cikti: List[str] = []
    kapi = secim.get("kapi") or KAPI_KATALOG
    if kapi != KAPI_KATALOG:
        cikti.append("Ön eleme kapısı: "
                     + str(KAPI_SECENEKLERI[kapi]["ad"]))
    admet = secim.get("admet")
    if admet is not None:
        hepsi = admet_anahtarlari()
        kapali = [a for a in hepsi if a not in set(admet)]
        if kapali:
            cikti.append(f"Kapatılan ADMET uç noktası: {len(kapali)}")
    if secim.get("ilac_benzerligi") is False:
        cikti.append("İlaç benzerliği etiketleri: kapalı")
    return cikti


# ---------------------------------------------------------------------------
# Doğrulama — işçi ve aşama 2 AYNI fonksiyonu çağırır
# ---------------------------------------------------------------------------
def dogrula(ham: Any, uyarilar: Optional[List[str]] = None) -> Dict[str, Any]:
    """Dışarıdan gelen `testler` nesnesini izin listesine karşı denetler.

    Geri döner: `{kapi, admet, ilac_benzerligi}`.

    KURAL (IS_BICIMI.md): tanınmayan bir ad **sessizce atılmaz**, sebebiyle
    uyarıya yazılır. Biçimi bozuk bir alan sessizce varsayılana düşmez:
    düştüğü de yazılır. İşe KOD değil VERİ gelir — burada hiçbir şey
    çalıştırılmaz, yalnızca ad eşleştirilir.
    """
    uyarilar = uyarilar if uyarilar is not None else []
    secim = varsayilan()
    if ham is None:
        return secim
    if not isinstance(ham, dict):
        raise ValueError(
            "'testler' bir JSON nesnesi olmalı (ör. "
            "{\"kapi\": \"katalog\"}); "
            f"{type(ham).__name__} geldi.")

    taninmayan = [k for k in ham
                  if k not in ("kapi", "admet", "ilac_benzerligi")]
    for k in taninmayan:
        uyarilar.append(
            f"'testler.{k}' alanı tanınmadı ve yok sayıldı; bu sürüm "
            "yalnızca 'kapi', 'admet' ve 'ilac_benzerligi' alanlarını "
            "biliyor.")

    # --- kapı --------------------------------------------------------------
    ham_kapi = ham.get("kapi", None)
    if ham_kapi is None:
        pass
    elif isinstance(ham_kapi, str) and ham_kapi in KAPI_SECENEKLERI:
        secim["kapi"] = ham_kapi
    else:
        uyarilar.append(
            f"'testler.kapi' değeri {ham_kapi!r} tanınmadı; hedefin kendi "
            "kapısıyla koşuldu. Kabul edilenler: "
            + ", ".join(sorted(KAPI_SECENEKLERI)) + ".")

    # --- ADMET uç noktaları ------------------------------------------------
    ham_admet = ham.get("admet", None)
    if ham_admet is None:
        pass
    elif isinstance(ham_admet, list):
        izin = set(admet_anahtarlari())
        secili: List[str] = []
        for a in ham_admet:
            if isinstance(a, str) and a in izin:
                if a not in secili:
                    secili.append(a)
            else:
                uyarilar.append(
                    f"ADMET uç noktası {a!r} alınmadı: böyle bir uç nokta "
                    "yok. Tanınanlar: " + ", ".join(sorted(izin)) + ".")
        secim["admet"] = secili
        if not secili:
            import admet_modelleri as _AM2  # noqa: PLC0415
            uyarilar.append(
                "ADMET ETİKET MODELLERİNİN HEPSİ KAPALI (kullanıcı "
                f"istemedi). Bu '{_AM2.KADEME_UYARI_YOK}' demek DEĞİLDİR: "
                "kalp (hERG), karaciğer (DILI), mutasyon (Ames), ilaç "
                "etkileşimi (CYP) ve beyinden geri atılma (P-gp) "
                "sorularına hiç bakılmadı.")
    else:
        uyarilar.append(
            f"'testler.admet' alanı {type(ham_admet).__name__} geldi; ya "
            "yok (hepsi), ya boş liste (hiçbiri), ya da uç nokta "
            "adlarından oluşan bir liste olmalı. Yok sayıldı: dokuz uç "
            "noktanın hepsi hesaplandı.")

    # --- ilaç benzerliği etiketleri ---------------------------------------
    ham_ib = ham.get("ilac_benzerligi", None)
    if ham_ib is None:
        pass
    elif isinstance(ham_ib, bool):
        secim["ilac_benzerligi"] = ham_ib
    else:
        uyarilar.append(
            f"'testler.ilac_benzerligi' alanı {type(ham_ib).__name__} "
            "geldi; yalnızca true/false kabul ediliyor. Yok sayıldı: "
            "etiketler hesaplandı.")

    return secim


def admet_secimi_ayristir(metin: Optional[str],
                          eski_kapatma_bayragi: bool = False
                          ) -> Optional[List[str]]:
    """`--admet-uc "herg,dili"` değerini listeye çevirir.

    Döner: `None` (hepsi), `[]` (hiçbiri) ya da seçilen uç noktalar.

    `eski_kapatma_bayragi` = aşama 2'nin eski `--no-admet-etiket`
    bayrağı. İKİ BAYRAK ÇELİŞİRSE KAPATAN KAZANIR: eski bayrağı veren
    kişi bu modelleri açıkça istemiyor, ve bir testi istemeyen kişiye
    testi koşturmak sessiz bir sürpriz olurdu.

    Tanınmayan bir ad burada SESSİZCE ATILMAZ: `ValueError` ile reddedilir,
    çünkü bu yol komut satırıdır — yazan kişi yazdığı adın karşılığı
    olmadığını görmeli. (Sunucudan gelen iş için yol farklı: orada
    `dogrula()` uyarıya yazıp koşuma devam eder, bkz. IS_BICIMI.md.)
    """
    if eski_kapatma_bayragi:
        return []
    if metin is None:
        return None
    temiz = str(metin).strip()
    if temiz.lower() in ("yok", "hicbiri", "hiçbiri", ""):
        return []
    if temiz.lower() == "hepsi":
        return None
    izin = set(admet_anahtarlari())
    secili: List[str] = []
    for parca in temiz.split(","):
        ad = parca.strip()
        if not ad:
            continue
        if ad not in izin:
            raise ValueError(
                f"ADMET uc noktasi {ad!r} taninmadi. Taninanlar: "
                + ", ".join(sorted(izin)))
        if ad not in secili:
            secili.append(ad)
    return secili


def uygulanan_kapi(secim: Optional[Dict[str, Any]], cns: bool) -> str:
    """Seçim + hedefin türünden GERÇEKTEN uygulanan kapı.

    "katalog" bir kapı adı değil, bir yönlendirmedir: beyinle ilgili
    hedefte BBB, değilse ilaç benzerliği. Künye bu çözülmüş adı yazar,
    çünkü "katalog" yazan bir künye okuyana hiçbir şey söylemez.
    """
    kapi = (secim or {}).get("kapi") or KAPI_KATALOG
    if kapi != KAPI_KATALOG:
        return kapi
    return KAPI_BBB if cns else KAPI_ILAC


def uygulanan_kapi_adi(secim: Optional[Dict[str, Any]], cns: bool) -> str:
    """Künyeye yazılan kapı adı. Metin `config.kapi_adi_modla`'dan gelir.

    Burada ikinci bir kopya YOK: iki standart kapı adının metni
    `src/config.py` içinde duruyor ve bu fonksiyon onu çağırıyor.
    """
    import config  # noqa: PLC0415
    return config.kapi_adi_modla(uygulanan_kapi(secim, cns))


def beyin_kapisi_kapali_mi(secim: Optional[Dict[str, Any]],
                           cns: bool) -> bool:
    """Beyinle ilgili bir hedefte BBB kapısı uygulanmadı mı?

    Sonuç sayfasının en üstündeki ZORUNLU şerit bu soruya bakıyor (A4,
    A69 tasarım maddesi 5).
    """
    if not cns:
        return False
    return uygulanan_kapi(secim, cns) != KAPI_BBB


def bayraklar(secim: Optional[Dict[str, Any]]) -> List[str]:
    """Seçimi AŞAMA 2'nin bayraklarına çevirir.

    İşçi bu listeyi aşama 2'ye ekliyor. Saf fonksiyon: komut
    çalıştırmıyor, yalnızca dize üretiyor (bkz. tests/test_testler.py).
    """
    if not secim:
        return []
    out: List[str] = []
    kapi = secim.get("kapi") or KAPI_KATALOG
    if kapi != KAPI_KATALOG:
        out += ["--kapi", kapi]
    admet = secim.get("admet")
    if admet is not None:
        out += ["--admet-uc", ",".join(admet) if admet else "yok"]
    if secim.get("ilac_benzerligi") is False:
        out += ["--ilac-benzerligi-yok"]
    return out


def kapali_ozeti(secim: Optional[Dict[str, Any]], cns: bool) -> List[str]:
    """Künyeye ve sonuç sayfasına giden "bu koşumda kapalı olanlar" satırı.

    Boş liste = hiçbir şey kapatılmadı. Künye bu durumda da bir şey
    yazıyor ("hepsi açıktı"): sessiz bir alan, okuyanın "demek ki
    sorulmamış" diye yorumlamasına açık olurdu.
    """
    if not secim:
        return []
    cikti: List[str] = []
    kapi = secim.get("kapi") or KAPI_KATALOG
    uyg = uygulanan_kapi(secim, cns)
    if kapi == KAPI_YOK:
        cikti.append("Ön eleme kapısı KAPATILDI: bu koşumda hiçbir molekül "
                     "elenmedi, kapının sorduğu soru hiç sorulmadı.")
    elif kapi != KAPI_KATALOG:
        cikti.append("Ön eleme kapısı ELLE DEĞİŞTİRİLDİ: "
                     + str(KAPI_SECENEKLERI[kapi]["ad"])
                     + " (katalogtaki kapı uygulanmadı).")
    if beyin_kapisi_kapali_mi(secim, cns):
        cikti.append("Hedef beyinle ilgili ama kan-beyin bariyeri kapısı "
                     "uygulanmadı: bu sonuç \"beyne geçebilir\" iddiası "
                     "TAŞIMAZ.")
    admet = secim.get("admet")
    if admet is not None:
        secili = set(admet)
        kapali = [u for u in admet_uclari() if u["anahtar"] not in secili]
        if kapali:
            # Kademe sozcugu BURADA YAZILMIYOR: tek kaynagi
            # `admet_modelleri.KADEME_UYARI_YOK`. Elle yazsaydik, sozcuk
            # degisince bu cumle baska, etiketin kendisi baska derdi.
            import admet_modelleri as _AM  # noqa: PLC0415
            cikti.append("Kapatılan ADMET uç noktaları: "
                         + ", ".join(u["kisa"] for u in kapali)
                         + f". Bu uç noktalarda \"{_AM.KADEME_UYARI_YOK}\" "
                           "DEĞİL, \"bakılmadı\" geçerlidir.")
    if secim.get("ilac_benzerligi") is False:
        cikti.append("İlaç benzerliği etiketleri kapatıldı (Ghose, Muegge, "
                     "PAINS, Brenk, NIH, SA, NP): hiçbiri eleme yapmıyordu, "
                     "yalnızca tablodaki etiketler eksilir.")
    # `uyg` yalnızca okunurluk için hesaplandı; künyede kapının ÇÖZÜLMÜŞ
    # adını aşama 2 ayrıca yazıyor.
    del uyg
    return cikti


def kayit() -> Dict[str, Any]:
    """Sayfanın okuyacağı seçenek kaydının tamamı (JSON'a giriyor).

    Sayfa Python çalıştırmıyor; `src/hesapla_hedef_listesi.py` bu kaydı
    `docs/hesapla-hedefler.json` içine yazıyor ve sayfa seçenekleri
    ORADAN kuruyor. Sayfaya elle yazılmış ikinci bir liste YOK.
    """
    return {
        "uyari": {"baslik": UYARI_BASLIK,
                  "maddeler": list(uyari_maddeleri())},
        "kapi_secenekleri": [
            dict(KAPI_SECENEKLERI[a], anahtar=a)
            for a in (KAPI_KATALOG, KAPI_BBB, KAPI_ILAC, KAPI_YOK)],
        "admet_uclari": admet_uclari(),
        "ilac_benzerligi_etiketleri": ilac_benzerligi_etiketleri(),
        "varsayilan": varsayilan(),
        "kapatildi_sozu": KAPATILDI,
    }
