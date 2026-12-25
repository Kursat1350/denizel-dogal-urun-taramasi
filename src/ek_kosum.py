#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EK KOŞUM — ana koşum bittikten sonra koşan, isteğe bağlı ikinci koşum (A70).

Arat'ın kararı (25 Aralık 2026): varsayılan GNINA'sız olsun (zaten öyle);
GNINA ve CUDA kısmı yan hedefler gibi **isteğe bağlı bir ek** olsun ve
**asıl koşum bittikten sonra** ikinci bir koşumda, GPU'lu Colab'da
çalışsın. "İki parçalı koşum" (aşama 4'ten sonra duraklat, GPU'ya geç)
seçeneğinden vazgeçildi.

NE YAPIYOR (ve neden bu kadar küçük):

Ek koşum YERLEŞTİRMEYİ TEKRARLAMAZ. GNINA'nın girdisi aşama 4'ün Vina
pozları (`docking/docking_poses_best.sdf`) ve o dosya devam paketinde
geliyor. Dolayısıyla ek koşum = **aşama 5'in yalnız GNINA kısmı + aşama 6
+ aşama 7**, yani A68'in adım aralığıyla `{basla: 5, bitir: 7}`. A68
olmasaydı bu özellik için ayrı bir "aşama seç" düzeneği kurmak
gerekirdi; aralık zaten var, ek koşum onu kullanıyor.

**ÖLÇÜLDÜ (25 Aralık 2026) — PLIP neden yeniden koşmuyor:** devam paketi
`results`, `figures`, `site`, `logs`, `interim` ve `docking` klasörlerini
taşıyor; dışarıda kalan yalnızca PLIP'in 19 MB'lık ham çıktısı ile 10
MB'lık birleşikler. Etkileşim analizinin SONUCU (
`results/interaction_profiles.csv`, `docking/interactions.json`) pakette
geliyor. Bu yüzden aşama 5'e `--yalniz-gnina` kipi eklendi: ek koşum
PLIP'i yeniden koşturmuyor, ana koşumun çıktısına DOKUNMUYOR (ölçüldü:
üç dosya da bit bite aynı kaldı) ve özetine "bu koşumda koşmadı" yazıyor.

**EN ÖNEMLİ ŞEY — EK KOŞUM SIRALAMAYI DEĞİŞTİRİR, sütun eklemez.**
Konsensüste CNN'siz toplam ağırlık 2,5; CNN'li 4,5 ve CNN payı
2/4,5 ≈ %44. Yani ek koşumdan sonraki sıralama ana koşumunkinden ciddi
biçimde farklı olabilir. Arat'ın kararı: **iki sıralama da görünür, ama
eski (CNN'siz) olan "Gelişmiş" altında ve KAPALI durur.** Eski sıralama
silinmez.

**ÖLÇÜLDÜ — referans ilaç kıyaslanabilir kalıyor.** Endişe şuydu:
referans (pozitif kontrol) CNN'e sokulmuyorsa sıralaması adaylarla
kıyaslanamaz hale gelir. `docking/docking_poses_best.sdf` içinde 21 poz
var ve biri `Erlotinib_control`: GNINA kontrolü de adaylarla BİRLİKTE
yeniden skorluyor, yani bileşen kümesi aynı kalıyor (aşama 6 bunu
`CONTROL_REQUIRE_SAME_COMPONENTS` ile zaten denetliyor). Kristal ligand o
dosyada yok ama sıralanmıyor da: o yalnızca PLIP'in etkileşim
referansıdır. "Referanstan iyi (★)" işareti ise Vina afinitesine
dayanıyor ve ek koşum aşama 4'ü koşturmadığı için o sayı DEĞİŞMİYOR.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

# Ek koşumun koştuğu aşama aralığı. Sayılar burada ELLE yazılı değil:
# aşama 5'in GNINA kısmından son aşamaya kadar.
ILK_ASAMA = 5


def _son_asama() -> int:
    import adim_araligi as AA  # noqa: PLC0415
    return AA.son_asama()


def araligi(skorlama: Optional[str] = None) -> Dict[str, int]:
    """Ek koşumun adım aralığı (A68'in alanı ile aynı biçimde).

    EK ANALİZE GÖRE DEĞİŞİYOR (A71): CNN aşama 5'ten başlıyor, çünkü
    yeniden skorlamayı aşama 5 yapıyor. Yan hedefe doğrudan yerleştirme
    ise numaralı bir aşama DEĞİL — kendi betiği var — ve ondan sonra
    yalnızca sıralama ile sonuç sayfası koşuyor, yani aralık 6'dan
    başlıyor. Sayı burada tek yerde; işçi de sayfa da buradan okuyor.
    """
    ek = EKLER.get(str(skorlama)) if skorlama else None
    bas = int(ek.get("ilk_asama", ILK_ASAMA)) if ek else ILK_ASAMA
    return {"basla": bas, "bitir": _son_asama()}


# Bugün tek bir ek skorlama var. Sözlük olmasının sebebi A70'in kendi
# cümlesi: "ileride GNINA gibi başka ek skorlamalar da gelebilir."
EKLER: Dict[str, Dict[str, Any]] = {
    "cnn": {
        "ad": "CNN yeniden skorlama (GNINA)",
        "ne_yapar": ("Ana koşumun yerleştirme pozlarını GNINA'nın evrişimli "
                     "sinir ağıyla yeniden puanlar. Yerleştirmeyi "
                     "TEKRARLAMAZ: pozlar ana koşumdan geliyor."),
        "neyi_degistirir": ("Sıralamayı DEĞİŞTİRİR, sütun eklemekle "
                            "kalmaz: CNN'siz konsensüste toplam ağırlık "
                            "2,5 iken CNN'li koşumda 4,5 oluyor ve CNN'in "
                            "payı yaklaşık %44. Ana koşumun sıralaması "
                            "silinmiyor, \"Gelişmiş\" altında kapalı "
                            "duruyor."),
        "gerekli": "GPU (NVIDIA ekran kartı olan bir Colab oturumu)",
        "bedel": ("GNINA ikilisi 1,9 GB iniyor. Bu yüzden ek koşum GPU'suz "
                  "bir oturumda İNDİRMEYE BAŞLAMADAN durur ve sebebini "
                  "yazar."),
        "olculmedi": ("Ek koşumun gerçek bir GPU'lu Colab'da ne kadar "
                      "sürdüğü HENÜZ ÖLÇÜLMEDİ; bu yüzden süre sayısı "
                      "vermiyoruz."),
        # A71 madde 1: her ek analiz kendi ORTAMINI, SIRALAMAYA ETKISINI ve
        # hangi calisma bicimlerini destekledigini kayitta tasiyor. Sayfa
        # listeyi bu kayittan uretiyor: yeni bir ek analiz buraya girince
        # kendiliginden secenek oluyor, elle liste yazilmiyor (A69'un yolu).
        "ortam": "gpu",
        "ortam_adi": "GPU'lu Colab oturumu",
        "siralamayi_degistirir": True,
        "bicimler": ("ayri",),
        "ayri_sebebi": ("Ana koşum GPU istemiyor; CNN için ayrı bir GPU'lu "
                        "oturum açılıyor. Aynı koşumda yapılsaydı GPU'suz "
                        "koşanlar da 1,9 GB indirmek zorunda kalırdı."),
        "betik": "05_rescoring.py --yalniz-gnina",
        "ilk_asama": 5,
    },
    # A71 / A21(a): yan hedefe DOGRUDAN yerlestirme. "cnn"den iki yerde
    # ayriliyor: ISLEMCI isi (GPU kotasi harcamiyor) ve siralamayi
    # DEGISTIRMIYOR -- yalnizca etiket ve uyari isareti ekliyor.
    "yan_hedef": {
        "ad": "Yan hedeflere doğrudan yerleştirme",
        "ne_yapar": ("Ana koşumun adaylarını seçtiğin yan hedeflere "
                     "AutoDock Vina ile tek tek yerleştirir ve her adayı o "
                     "hedefin KENDİ kontrol ilacıyla kıyaslar."),
        "neyi_degistirir": ("Sıralamayı DEĞİŞTİRMEZ: yalnızca etiket ve ⚠ "
                            "işareti ekler. Hiçbir aday silinmez."),
        "gerekli": "İşlemci (GPU GEREKMEZ — sıradan bir Colab oturumu yeter)",
        "bedel": ("Aday sayısı × yan hedef sayısı kadar Vina koşumu. "
                  "İndirilecek bir şey yok; reseptörler küçük."),
        "olculmedi": ("Colab'da ÖLÇÜLMEDİ. Yerelde ölçülen tek sayı "
                      "~87,5 s/ligand (başka bir makinede, 4 paralel iş), "
                      "yani sayfa buradan bir süre VADETMİYOR."),
        "ortam": "islemci",
        "ortam_adi": "Sıradan (işlemci) Colab oturumu",
        "siralamayi_degistirir": False,
        "bicimler": ("ayni", "ayri"),
        "ayni_sebebi": ("Ana koşumla aynı oturumda koşabilir: ikisi de "
                        "işlemci işi. Varsayılan budur — ikinci bir oturum "
                        "açmak gerekmez."),
        "ayri_sebebi": ("Ana koşum bitmişken sonradan yan hedef eklemek "
                        "istersen ayrı bir işlemci oturumunda koşar."),
        "betik": "yan_hedef_kosumu.py",
        # Numarali bir asama degil: kendi betigi var ve asama 6'dan ONCE
        # kosuyor. Bu yuzden aralik 6'dan basliyor.
        "ilk_asama": 6,
        "asama_oncesi": 6,
    },
}

# Calisma bicimleri (A71 madde 2). Kayittaki `bicimler` bu anahtarlari
# kullaniyor; sayfadaki sozler TEK YERDE, burada.
BICIMLER: Dict[str, Dict[str, str]] = {
    "ayni": {"ad": "Aynı koşumda",
             "aciklama": ("Ana koşumun içinde koşar; tek Colab oturumu, "
                          "tek sonuç dosyası.")},
    "ayri": {"ad": "Ayrı koşumda",
             "aciklama": ("Ana koşum bittikten sonra ikinci bir iş olarak "
                          "bırakılır; sonucu ana koşumun devam paketinden "
                          "sürer, dosya yüklemen gerekmez.")},
}

# Ortamlar: hangi Colab oturumunun acilacagi. Ayri kosumda ayni ortami
# isteyen ek analizler TEK kosumda birlesebilir (A71 madde 3); GPU kotasi
# bosa harcanmasin diye islemci isi GPU'lu oturumda kosmuyor.
ORTAMLAR: Dict[str, Dict[str, str]] = {
    "islemci": {"ad": "İşlemci (GPU gerekmez)", "defter": "BASLA.ipynb"},
    "gpu": {"ad": "GPU'lu oturum", "defter": "BASLA_GPU.ipynb"},
}

GPU_YOK_SEBEBI = (
    "Bu ek koşum GPU istiyor ama bu Colab oturumunda ekran kartı YOK. "
    "GNINA ikilisi 1,9 GB; GPU'suz indirilmesi boş yere kotadan yerdi ve "
    "CNN yine koşamazdı. Colab'da Çalışma Zamanı → Çalışma zamanı türünü "
    "değiştir → T4 GPU seçip işi yeniden bırak.")

# İş biçimi: ek koşum ANA İŞİN devam paketini okuyor. Ana işin kimliği ve
# anahtarı olmadan o paket açılamaz; ikisi de işin ŞİFRELİ gövdesinde
# gidiyor, yani sunucu onları göremiyor.
ZORUNLU_ALANLAR = ("ana_is", "ana_anahtar")


def varsayilan() -> Optional[Dict[str, Any]]:
    """Varsayılan: ek koşum YOK. Bugünkü davranış bu."""
    return None


def dogrula(ham: Any, uyarilar: Optional[List[str]] = None
            ) -> Optional[Dict[str, Any]]:
    """İşten gelen `ek_kosum` alanını izin listesine karşı denetle.

    Alan ya YOK (normal koşum) ya da tam: hangi ek skorlama, hangi ana
    işin paketinden sürecek. Eksik bir ek koşum isteği SESSİZCE normal
    koşuma çevrilmiyor — reddediliyor, çünkü kullanıcı CNN istedi ve
    CNN'siz bir sonuç "istediği şey" değil.
    """
    uyarilar = uyarilar if uyarilar is not None else []
    if ham is None:
        return None
    if not isinstance(ham, dict):
        raise ValueError(
            "'ek_kosum' bir JSON nesnesi olmalı "
            '(ör. {"skorlama": "cnn", "ana_is": "...", "ana_anahtar": "..."}); '
            f"{type(ham).__name__} geldi.")

    skor = ham.get("skorlama")
    if skor not in EKLER:
        raise ValueError(
            f"'ek_kosum.skorlama' tanınmadı ({skor!r}); "
            f"tanınanlar: {', '.join(sorted(EKLER))}.")

    eksik = [a for a in ZORUNLU_ALANLAR
             if not isinstance(ham.get(a), str) or not ham.get(a)]
    if eksik:
        raise ValueError(
            f"'ek_kosum' eksik: {', '.join(eksik)}. Ek koşum ANA KOŞUMUN "
            "devam paketinden sürüyor; o paketin hangi işe ait olduğu ve "
            "hangi anahtarla açılacağı olmadan hiçbir şey okunamaz. "
            "(Yerleştirme yeniden yapılmıyor; pozlar o paketten geliyor.)")

    for alan in ham:
        if alan not in ("skorlama",) + ZORUNLU_ALANLAR:
            uyarilar.append(
                f"'ek_kosum' icindeki '{alan}' alani TANINMADI ve yok "
                "sayildi.")
    return {"skorlama": str(skor),
            "ana_is": str(ham["ana_is"]),
            "ana_anahtar": str(ham["ana_anahtar"])}


def bicimleri_dogrula(ham: Any, uyarilar: List[str]) -> Dict[str, str]:
    """`ek_analizler` alanı: her ek analizin çalışma biçimi (A71 madde 2).

    Biçim: `{"yan_hedef": "ayni"|"ayri", ...}`. Alan YOKSA bugünkü
    davranış geçerli: her ek analiz kendi varsayılan biçiminde koşar
    (kayıttaki `bicimler` listesinin ilki).

    `ek_kosum`un tersine burada TANINMAYAN DEĞER REDDEDİLMİYOR, uyarıya
    yazılıp atılıyor. Sebep farkı: eksik bir `ek_kosum` sessizce saatlerce
    yanlış iş koştururdu; burada en kötü olasılık, bir ek analizin
    varsayılan biçiminde koşması — yani bugünkü davranış.
    """
    if ham is None:
        return {}
    if not isinstance(ham, dict):
        uyarilar.append(
            "'ek_analizler' bir nesne degil; yok sayildi (her ek analiz "
            "kendi varsayilan biciminde kosacak).")
        return {}
    cikti: Dict[str, str] = {}
    for anahtar, deger in ham.items():
        ek = EKLER.get(str(anahtar))
        if ek is None:
            uyarilar.append(
                f"'ek_analizler' icindeki {anahtar!r} taninmadi ve atildi; "
                f"taninanlar: {', '.join(sorted(EKLER))}.")
            continue
        if str(deger) not in (ek.get("bicimler") or ()):
            uyarilar.append(
                f"{anahtar!r} icin calisma bicimi {deger!r} taninmadi ya da "
                f"bu ek analiz onu desteklemiyor; varsayilan bicim kosacak "
                f"({', '.join(ek.get('bicimler') or ())}).")
            continue
        cikti[str(anahtar)] = str(deger)
    return cikti


def ayni_kosumda_mi(bicimler: Optional[Dict[str, str]], anahtar: str) -> bool:
    """Bu ek analiz ANA KOŞUMUN İÇİNDE mi koşacak?

    Varsayılan: kayıttaki `bicimler` listesinin ilki. Yan hedef için bu
    "ayni", yani bugünkü davranış — alan göndermeyen eski bir sayfa da
    eski davranışı alır.
    """
    ek = EKLER.get(str(anahtar)) or {}
    liste = ek.get("bicimler") or ()
    if not liste:
        return False
    secili = (bicimler or {}).get(str(anahtar)) or liste[0]
    return str(secili) == "ayni"


def bayraklar(secim: Optional[Dict[str, Any]], asama: int) -> List[str]:
    """Ek koşumda aşamalara eklenecek bayraklar."""
    if not secim:
        return []
    if secim.get("skorlama") == "cnn" and asama == 5:
        # PLIP ana koşumda koştu: yeniden koşturmak aynı sonucu üretir ve
        # GPU oturumunun dakikalarını harcar (yukarıdaki ölçüm).
        return ["--yalniz-gnina"]
    return []


def asama_oncesi_betik(secim: Optional[Dict[str, Any]],
                       asama: int) -> Optional[str]:
    """Bu aşamadan ÖNCE koşması gereken ek analiz betiği, varsa.

    Yan hedefe doğrudan yerleştirme numaralı bir aşama değil: kendi betiği
    var ve işaretlemeyi yapan aşama 6'dan önce koşmalı. Kayıttaki
    `asama_oncesi` bunu söylüyor; işçi elle bir numara taşımıyor.
    """
    if not secim:
        return None
    ek = EKLER.get(str(secim.get("skorlama"))) or {}
    if ek.get("asama_oncesi") == int(asama):
        return str(ek.get("betik") or "") or None
    return None


def ozet(secim: Optional[Dict[str, Any]]) -> List[str]:
    """Ek koşumun İNSAN DİLİNDE özeti; ekrana ve sonuç sayfasına gidiyor."""
    if not secim:
        return []
    ek = EKLER.get(str(secim.get("skorlama")), {})
    ar = araligi(secim.get('skorlama'))
    return [
        f"Bu bir EK KOŞUM: {ek.get('ad', secim.get('skorlama'))}.",
        str(ek.get("ne_yapar") or ""),
        str(ek.get("neyi_degistirir") or ""),
        (f"Yalnızca aşama {ar['basla']}-{ar['bitir']} koştu; aşama "
         f"1-{ar['basla'] - 1} ANA KOŞUMDAN geldi ve bu koşumda yeniden "
         "üretilmedi."),
        str(ek.get("olculmedi") or ""),
    ]


def gpu_var_mi() -> Optional[bool]:
    """CUDA'lı ekran kartı var mı? TORCH GEREKTİRMEZ.

    `00_setup.gpu_var_mi_hizli()` ile aynı mantık, ama işçinin aşama 0'dan
    ÖNCE sorması gerekiyor: GNINA ikilisi 1,9 GB ve onu indiren aşama 0.
    GPU'suz bir oturumda indirme BAŞLAMADAN durmalı (A29'un mantığı).

    Dönüş: True (var), False (yok), None (karar verilemedi — ör. nvidia-smi
    kurulu değil). None'ı False gibi davranmak YANLIŞ olurdu: "bilmiyorum"
    ile "yok" ayrı şeylerdir, ve "bilmiyorum" diye koşumu reddetmek
    GPU'su olan birini de durdururdu.
    """
    import shutil  # noqa: PLC0415
    import subprocess  # noqa: PLC0415
    yol = shutil.which("nvidia-smi")
    if not yol:
        return None
    try:
        r = subprocess.run([yol, "-L"], capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return False
    return b"GPU" in r.stdout


def gpu_kapisi(secim: Optional[Dict[str, Any]]) -> Optional[str]:
    """Ek koşum GPU istiyor ama yoksa: durdurma sebebi, yoksa None.

    KARAR VERİLEMEDİĞİNDE DURDURMUYORUZ (None dönüşü): nvidia-smi'si
    olmayan ama GPU'su olan bir ortamda koşumu reddetmek, çalışacak bir
    işi engellemek olurdu. Böyle bir durumda GNINA'nın kendisi zaten
    açıkça hata verir.
    """
    if not secim or secim.get("skorlama") != "cnn":
        return None
    return GPU_YOK_SEBEBI if gpu_var_mi() is False else None


# Ana koşumun sıralaması bu adla saklanıyor. Arat'ın kararı: ek koşumdan
# sonra İKİ sıralama da görünür, ama eski (CNN'siz) olan "Gelişmiş" altında
# ve KAPALI durur. Silinmiyor.
ONCEKI_SIRALAMA_ADI = "consensus_ranking_onceki.csv"

ONCEKI_SIRALAMA_NOTU = (
    "Bu, ANA KOŞUMUN sıralamasıdır: CNN yeniden skorlaması YAPILMADAN "
    "kurulmuştu. Ek koşum onu silmedi. İki sıralama farklıysa sebebi "
    "budur — CNN'li konsensüste toplam ağırlık 4,5 ve CNN'in payı "
    "yaklaşık %44, CNN'sizde toplam 2,5 ve CNN payı sıfır. Hangisinin "
    "\"doğru\" olduğu bu araçta ÖLÇÜLMEDİ; ikisi de aynı pozlardan, farklı "
    "puanlayıcılarla çıktı.")


def onceki_siralamayi_sakla(sonuc_dizini: Any) -> Optional[str]:
    """Ek koşumdan ÖNCE ana koşumun sıralamasını kopyala.

    Aşama 6 `consensus_ranking.csv`'yi ÜZERINE yazıyor. Kopyalamasaydık ek
    koşum, ana koşumun sıralamasını yok ederdi — oysa Arat'ın kararı onun
    görünür kalması. Dönüş: yazılan dosyanın adı, ya da kopyalanacak bir
    şey yoksa None.
    """
    import shutil  # noqa: PLC0415
    from pathlib import Path as _P  # noqa: PLC0415
    kaynak = _P(sonuc_dizini) / "consensus_ranking.csv"
    if not kaynak.is_file():
        return None
    hedef = _P(sonuc_dizini) / ONCEKI_SIRALAMA_ADI
    shutil.copy2(kaynak, hedef)
    return hedef.name


# --------------------------------------------------------------------------
# KOSUM KAYDI: bu sonuc KAC kosumda uretildi? (A71 madde 8-iii)
# --------------------------------------------------------------------------
# Arat'in karari (25 Aralik 2026, 15:09): dosya her bakimdan TEK kosumun
# urunu gibi dursun -- tek siralama, tek tablo takimi -- ama kunyede bir
# satir kalsin: "Bu sonuc iki kosumda uretildi: ana kosum <tarih>; ek
# kosum <tarih>: <ne>". Sebebi: siralamanin BILESENLERI degisti (CNN'li /
# CNN'siz) ve referans ilacin ayni bilesenlerle skorlanip skorlanmadigi
# sonucu okuyan icin onemli.
#
# AYRICA BIR KUSURU KAPATIYOR (olculdu 25 Aralik 2026): ek kosumda asama 0
# YENIDEN kosuyor ve kendi ozetini yaziyor. Asama 7'nin platform/tarih
# cozumu once asama 0'in ozetine bakiyor, yani kunyedeki "Kosum tarihi"
# SESSIZCE ek kosumun tarihi oluyordu; ana kosumun tarihi kayboluyordu.
# Olcum: ana kosum 2026-12-23 iken ek kosumdan sonra kunye 2026-12-25
# gosteriyordu. Bu kayit, ana kosumun tarihini ek kosum BASLAMADAN once
# saklayip asama 7'ye veriyor.
KOSUM_KAYDI_ADI = "ek_kosum_kaydi.json"


def kosum_kaydini_oku(logs_dizini: Any) -> List[Dict[str, Any]]:
    """Kayıt listesi; yoksa boş liste. Bozuksa da boş (koşum durmaz)."""
    import json  # noqa: PLC0415
    from pathlib import Path as _P  # noqa: PLC0415
    yol = _P(logs_dizini) / KOSUM_KAYDI_ADI
    if not yol.is_file():
        return []
    try:
        ham = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [x for x in ham if isinstance(x, dict)] if isinstance(ham, list) \
        else []


def kosumu_kaydet(logs_dizini: Any, skorlama: str) -> List[Dict[str, Any]]:
    """Bu ek koşumu kayda EKLE (üzerine yazma) ve listeyi döndür.

    EKLENIYOR, EZILMIYOR: iki ek analiz zincirlenirse (iş 1 → iş 2 işlemci
    → iş 3 GPU) künye ikisini de yazmalı. Üzerine yazsaydık ortadaki koşum
    sessizce kaybolurdu.

    ANA KOŞUMUN TARİHİ BURADA SAKLANMIYOR, bilerek: onu aşama 7 zaten
    aşama 4/5/3/1 özetlerinden çözüyor (`PLATFORM_ASAMALARI`) ve o
    aşamalar ek koşumda YENİDEN KOŞMUYOR, yani özetleri ana koşumun
    kalıyor. Burada ikinci bir kopya tutsaydık, iki liste zamanla
    ayrışırdı (A48'in dersi).
    """
    import json  # noqa: PLC0415
    from datetime import datetime  # noqa: PLC0415
    from pathlib import Path as _P  # noqa: PLC0415
    yol = _P(logs_dizini)
    yol.mkdir(parents=True, exist_ok=True)
    liste = kosum_kaydini_oku(yol)
    ek = EKLER.get(str(skorlama)) or {}
    liste.append({
        "skorlama": str(skorlama),
        "ad": ek.get("ad") or str(skorlama),
        "ortam": ek.get("ortam"),
        "ortam_adi": (ORTAMLAR.get(str(ek.get("ortam"))) or {}).get("ad"),
        "tarih": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    (yol / KOSUM_KAYDI_ADI).write_text(
        json.dumps(liste, ensure_ascii=False, indent=2), encoding="utf-8")
    return liste


def kunye_satiri(kayit: List[Dict[str, Any]],
                 ana_tarih: Optional[str] = None) -> Optional[str]:
    """Künyedeki "kaç koşumda üretildi" satırı; ek koşum yoksa None."""
    if not kayit:
        return None
    sayi = len(kayit) + 1
    yazi = {2: "iki", 3: "üç", 4: "dört"}.get(sayi, str(sayi))
    parca = ["ana koşum "
             + (ana_tarih or "tarihi bu koşumun kaydında yazmıyor")]
    for g in kayit:
        parca.append(
            f"ek koşum {g.get('tarih') or 'tarihi yazmıyor'}: "
            f"{g.get('ad') or g.get('skorlama')}"
            + (f" ({g['ortam_adi']})" if g.get("ortam_adi") else ""))
    return (f"Bu sonuç {yazi} koşumda üretildi: " + "; ".join(parca)
            + ". Tablolar ve sıralama tek koşummuş gibi birleşiktir; "
            "satır, sıralamanın bileşenlerinin değişmiş olabileceğini "
            "söylemek için duruyor.")


def kayit() -> Dict[str, Any]:
    """Sayfanın "Ek skorlamalar" bölmesinde kullandığı kayıt."""
    return {
        "ekler": {k: dict(v) for k, v in EKLER.items()},
        "aralik": araligi(),
        "gpu_yok_sebebi": GPU_YOK_SEBEBI,
        "nasil": ("Ek koşum ayrı bir iştir: ana koşum BİTTİKTEN sonra, "
                  "GPU'lu bir Colab oturumunda bırakılır. Ana koşumun "
                  "sonuçları yeniden hesaplanmaz; sunucudaki devam "
                  "paketinden okunur."),
    }
