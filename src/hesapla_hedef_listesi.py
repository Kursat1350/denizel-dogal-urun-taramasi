# -*- coding: utf-8 -*-
"""docs/hesapla-hedefler.json uretir: hesapla.html'in hedef secici listesi.

NEDEN AYRI BIR DOSYA: sayfa Python calistirmaz; katalog `src/hedefler.py`
icinde. Listeyi sayfaya elle yazmak katalogla AYRILMASINA yol acardi (yeni
hedef eklenir, sayfa bilmez). Bu betik tek kaynaktan uretir ve
`tests/test_is_kuyrugu.py` dosyanin GUNCEL olup olmadigini denetler.

Kullanim:  python src/hesapla_hedef_listesi.py [--yaz]
  (--yaz olmadan yalnizca ekrana basar.)
"""
import json
import shutil
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config      # noqa: E402
import hedefler as H  # noqa: E402
import is_isci  # noqa: E402
import filtreler as FL  # noqa: E402
import admet_modelleri as AM  # noqa: E402
import testler as TS
import capraz_hedef as CH
import adim_araligi as AA
import ek_kosum as EKK
import model_motoru as MM  # noqa: E402
from sade_adimlar import KISA_ADLAR, SADE_ADIMLAR  # noqa: E402

YOL = KOK / "docs" / "hesapla-hedefler.json"

# Hazir deneme kutuphaneleri (A57). Kaynak klasor depo kokunde; sayfa
# yalnizca `docs/` altini gorebildigi icin (GitHub Pages docs/'u yayinliyor,
# CSP de `connect-src 'self'` diyor) oraya bir KOPYA konuyor. Kopya ELLE
# tutulmuyor: bu betik `--yaz` ile kopyalar, test de iki klasorun bayt bayt
# ayni olup olmadigini denetler. LISANS: bu dosyalar CMNPD'nindir
# (CC BY-NC-SA 4.0, TICARI KULLANIM YASAK); KAYNAK.json de birlikte
# kopyalaniyor ve sayfa ona bag veriyor -- atif kosulu boyle sagleniyor.
ORNEK_KAYNAK = KOK / "ornek_kutuphaneler"
ORNEK_HEDEF = KOK / "docs" / "ornek_kutuphaneler"
ORNEK_DOSYALAR = ("KAYNAK.json", "deneme_10_molekul.csv",
                  "deneme_50_molekul.csv", "deneme_250_molekul.csv",
                  "deneme_1000_molekul.csv")



def ornekleri_kopyala() -> list:
    """Deneme kutuphanelerini docs/ altina kopyala; ne yapildigini don."""
    yapilan = []
    ORNEK_HEDEF.mkdir(parents=True, exist_ok=True)
    for ad in ORNEK_DOSYALAR:
        kaynak = ORNEK_KAYNAK / ad
        if not kaynak.exists():
            yapilan.append(f"YOK (atlandi): {ad}")
            continue
        hedef = ORNEK_HEDEF / ad
        if hedef.exists() and hedef.read_bytes() == kaynak.read_bytes():
            continue
        shutil.copyfile(kaynak, hedef)
        yapilan.append(f"kopyalandi: {ad}")
    return yapilan


def uret():
    # Reseptorde korunabilen seylerin METAL olanlari. Kofaktorler (FAD,
    # NAD...) buraya girmez.
    yan = set(config.YAN_HEDEFLER)
    liste = []
    for anahtar, h in H.KATALOG.items():
        # Redocking'i GECMEYEN hedef (A50): sayfa bunu kullaniciya soylemeli;
        # aksi halde kullanici dogrulanmamis bir sirlama bekler.
        uyari = ""
        if "REDOCKING GEÇMEDİ" in (h.notlar or "") or "REDOCKING GECMEDI" in (h.notlar or ""):
            uyari = ("Bu hedefte protokol doğrulaması (redocking) geçmedi; "
                     "aşama 4 normalde durur. Ayrıntı: DUZELTILECEKLER.md A50.")
        # METAL KOORDINASYONU (Y4, 25 Aralik 2026). Katalogta metal iyonu
        # KORUNAN hedefler var (karbonik anhidrazlarda Zn(II)). Reseptorde
        # iyonu korumak, Vina'nin o koordinasyonu DOGRU PUANLADIGI anlamina
        # gelmez: olculdu, puanlayamiyor (A50). Bunu yalnizca hedefin uzun
        # `notlar` metninde yazmak yetmiyor -- katalogdan hedef secen kisi
        # o metni gormuyor. Benzer araclarin sinirinin de aynisi:
        # "metal-guvenli hazirlama" diye sunulan ozellik iyonu korumaktir,
        # kenetleme dogrulugunu artirmak degil.
        # DIKKAT: `koru_hetero` yalnizca metal degil, kofaktor de olabilir
        # (MAO-B'de FAD). FAD bir metal iyonu DEGILDIR; ona "metal" demek
        # yayinlanan bes sayfadan birine yanlis bir cumle koyardi.
        _metal_metni = H.metal_uyarisi(H.korunan_metaller(h))
        if _metal_metni:
            uyari = ((uyari + " ") if uyari else "") + _metal_metni
        liste.append({
            "anahtar": anahtar,
            "ad": h.ad,
            "tam_ad": h.tam_ad,
            # "yan": AChE ve MAO-B yalnizca nörolojik yan etki kontrolu icin
            # katalogda (A1/A19). Ana hedef olarak sunulmaz.
            "rol": "yan" if anahtar in yan else "ana",
            "gbm_gerekceli": bool(h.gbm_gerekceli),
            "gbm_rolu": h.gbm_rolu or "",
            "uyari": uyari,
            # A57: "Ne olacak?" kutusu icin KAPI bilgisi. Sayfa Python
            # calistirmadigi icin bunlar katalogdan buraya cikariliyor;
            # gerekce metni hedefin kendi metnidir (config.kapi_gerekcesi
            # ayni metni okuyor), iki ayri cumle yazilmiyor.
            "kapi_modu": h.kapi_modu,
            "kapi_adi": ("BBB kural kapısı" if h.cns
                         else "ilaç-benzerliği kapısı (Lipinski+Veber)"),
            "kapi_gerekcesi": h.kapi_gerekce_metni(),
            "kapi_kaynagi": h.kapi_kaynak or "",
        })
    return {"_uretici": "src/hesapla_hedef_listesi.py — ELLE DUZENLEME",
            "varsayilan": H.VARSAYILAN_ANAHTAR,
            "hedefler": liste,
            "adimlar": adimlar(),
            "tahmin": tahmin(),
            "nasil_calisiyor": nasil_calisiyor(),
            # A69: "Gelismis" bolumundeki secenekler. Sayfaya ELLE
            # yazilmiyor: kapi secenekleri, dokuz ADMET uc noktasi ve
            # ilac benzerligi etiketleri `src/testler.py` kaydindan geliyor
            # ve o da `admet_modelleri.HEDEFLER` ile
            # `filtreler.kaynak_tablosu()`'ndan uretiyor. Kayda yeni bir
            # test eklendiginde sayfada kendiliginden secenek olur.
            "testler": TS.kayit(),
            # A71 (25 Aralik 2026): yan hedef taramasinin BUGUN bu yolda ne
            # YAPMADIGI. Olculdu; cumleler capraz_hedef.py'de tek yerde
            # duruyor ve sayfa onlari buradan okuyor. Sayfaya elle
            # yazilsaydi "yarim saat uzatir" gibi olculmemis bir soz yine
            # orada kalirdi (A48'in dersi).
            "yan_hedef_notlari": CH.yan_hedef_durust_notlar(),
            "yan_hedef_kisa": CH.yan_hedef_kisa_not(),
            # A68: adim araligi secenekleri. Asama adlari ve numaralari
            # `sade_adimlar`dan geliyor (ayni liste "Ne olacak?" kutusunun
            # adim listesini de besliyor): sayfaya elle yazilsaydi listeye
            # bir asama eklenince aralik eski kalirdi.
            "adim_araligi": AA.kayit(),
            # A70: ek kosum (CNN yeniden skorlama). Sayfa bolmeyi ve
            # dugmeyi bu kayittan kuruyor; kayit yoksa ikisi de HIC
            # gorunmez (yarim bir secenek, "bu kosumda olacak" sanisi
            # uretirdi).
            "ek_kosum": EKK.kayit(),
            # A71 madde 1: ek analiz kaydi. Sayfa "Ek analizler" sekmesini
            # BU kayittan uretiyor; yeni bir ek analiz kayda girince
            # kendiliginden secenek oluyor, elle liste yazilmiyor.
            "ek_analizler": {
                "ekler": {k: dict(v, bicimler=list(v.get("bicimler") or ()))
                          for k, v in EKK.EKLER.items()},
                "bicimler": EKK.BICIMLER,
                "ortamlar": EKK.ORTAMLAR,
            },
            "model_motoru": MM.kayit()}


def adimlar():
    """Sade adim listesi: numara + sade ad + nicin (A33 adim 5, A57).

    Numaralar ve yuzdeler ISCININ kendi tablosundan (`is_isci.ASAMALAR`)
    geliyor, sade adlar `src/sade_adimlar.py`'den. Ikisini burada
    birlestirmek, sayfanin gosterdigi adim listesinin boru hattinin GERCEK
    adimlariyla ayni kalmasini saglar: bir asama eklenir ya da cikarilirsa
    liste kendiliginden degisir, test de guncelligi denetler.
    """
    cikti = []
    for no, _betik, teknik_ad, yuzde in is_isci.ASAMALAR:
        sade = SADE_ADIMLAR.get(no)
        cikti.append({
            "no": no,
            "ad": sade[0] if sade else f"Aşama {no}",
            # Canli adim semasinin rozetinde duran iki kelimelik ad
            # (A61/4). Uzun adin YERINE GECMIYOR; sema altindaki liste
            # uzun adi da gerekceyi de gosteriyor.
            "kisa": KISA_ADLAR.get(no) or (sade[0] if sade else f"Aşama {no}"),
            "nicin": sade[1] if sade else "",
            # Teknik ad gizlenmiyor: "Gelismis" satirinda gorunuyor.
            "teknik": teknik_ad,
            "yuzde": yuzde,
        })
    return cikti


def tahmin():
    """Sure/eleme tahmini icin OLCULEN sabitler (A57).

    Sayfa bu sayilari KENDI yazmiyor: hepsi `src/config.py`'den geliyor ve
    her birinin olculdugu yer orada yazili. Sayfa yalnizca aritmetigi
    yapiyor ve sayinin NEREDE olculdugunu ayni kutuda soyluyor -- "bu
    makinede" demiyor, cunku olcum baska bir makinede yapildi.
    """
    return {
        "yerlestirme_sn_ligand": config.YERLESTIRME_SANIYE_PER_LIGAND,
        "yerlestirme_olcum_notu": (
            "10 Aralık 2026, i7-5500U / 4 mantıksal çekirdek, WSL1, "
            "exhaustiveness 16, 4 paralel iş. Colab'da ÖLÇÜLMEDİ."),
        "kapi_gecme_orani": config.KAPI_GECME_ORANI,
        "en_cok_molekul": is_isci.EN_COK_MOLEKUL,
        "en_az_molekul": is_isci.EN_AZ_MOLEKUL,
        "yerlestirmeye_giden": {
            "oran": float(getattr(config, "TOP_FRACTION", 0) or 0),
            "en_az": int(getattr(config, "TOP_N_MIN", 0) or 0),
            "en_cok": int(getattr(config, "TOP_N_MAX", 0) or 0),
            "hepsini_yerlestir_siniri":
                int(getattr(config, "HEPSINI_YERLESTIR_SINIRI", 0) or 0),
        },
    }


def nasil_calisiyor():
    """"Nasil calisiyor" sekmesinin verisi (A61 madde 1).

    SAYFA BU METINLERI KENDI YAZMIYOR. Hepsi projenin kendi tek
    kaynaklarindan geliyor: eleme kapisinin esikleri `config.py`'den,
    filtrelerin esigi ve KAYNAGI `filtreler.kaynak_tablosu()`'ndan (asama
    2, 6 ve 7 ayni tabloyu okuyor), bilerek EKLENMEYENLER
    `filtreler.EKLENMEYENLER`'den, etiket uc noktalari
    `admet_modelleri.HEDEFLER`'den. Sayfaya ikinci bir kopya yazmak,
    yarin bir esik degisince sitenin eski sayiyi gostermesi demekti
    (A48'in dersi).

    OLCULEN BASARI (ROC-AUC) BURADA YOK, bilerek: o sayi modelin EGITIM
    ANINDA olculuyor ve kosumun kendi kunyesine yaziliyor. Burada sabit
    bir sayi yazmak, baska bir kutuphaneyle egitilmis bir modelin
    basarisini bugunku kosuma mal etmek olurdu. Sayfa bunun yerine
    sayinin NEREDE durdugunu soyluyor.
    """
    uclar = []
    for anahtar, h in AM.HEDEFLER.items():
        chembl = h.get("chembl")
        uclar.append({
            "anahtar": anahtar,
            "kisa": h.get("kisa") or anahtar,
            "soru": h.get("soru") or "",
            # ChEMBL hedefi olanlarda veri ChEMBL'den IC50 olarak iniyor ve
            # 10 uM sozlesmesiyle ikilestiriliyor; DILI/Ames'te boyle bir
            # sozlesme YOK (etiket deneyden ikili geliyor) -- bu yuzden
            # esik alani orada None kaliyor ve sayfa "esik yok" yaziyor.
            "veri_kaynagi": (f"ChEMBL {chembl} — {h.get('hedef_adi', '')}"
                             if chembl else (h.get("veri_kaynagi") or "")),
            "esik_um": AM.ESIK_UM if chembl else None,
            "esik_notu": h.get("esik_notu") or "",
            "madde": h.get("madde") or "",
        })
    return {
        # Kapı: NE ELER, ne ETİKETLER. Bu ayrım sayfanın en önemli
        # cümlesi -- kullanıcı "uyarı var" ile "elendi"yi karıştırırsa
        # sonuç tablosunu yanlış okur.
        "eleme_ve_etiket": {
            "eleyen": ("Yalnızca ÖN ELEME KAPISI eler: hedef beyinle "
                       "ilgiliyse kan-beyin bariyeri kapısı, değilse "
                       "ilaç-benzerliği kapısı (Lipinski + Veber)."),
            "etiketleyen": ("Geri kalan her şey ETİKETTİR: PAINS, Brenk, "
                            "NIH, Ghose, Muegge, QED, SA/NP skorları ve "
                            "dokuz ADMET uç noktası hiçbir molekülü "
                            "elemez, yalnızca yanına yazılır."),
        },
        "bbb_modeli": {
            "ne": ("Kan-beyin bariyeri kapısı iki parçadır: önce KURAL "
                   "kapısı (aşağıdaki sınırlar), sonra öğrenilmiş bir "
                   "sınıflandırıcının verdiği olasılık."),
            "kural_sinirlari": dict(config.BBB_RULES),
            "veri_kaynagi": "B3DB (theochem/B3DB)",
            "veri_adresleri": list(config.B3DB_URLS),
            "yedek_veri": config.BBBP_FALLBACK_URL,
            "esik": config.BBB_PROB_THRESHOLD,
            "en_az_egitim_satiri": config.BBB_MIN_TRAIN_ROWS,
            "bolme": ("iskelet (Bemis-Murcko) bölmesi — aynı iskeleti "
                      "taşıyan moleküller eğitim ve sınav kümesine "
                      "BÖLÜNMEZ; yoksa modelin ezberini başarı sanardık"),
            "kaynak_dosya": "src/02_bbb_admet.py",
            "olculen_basari_nerede": (
                "Modelin ölçülen başarısı (ROC-AUC, eğitim/sınav sayıları, "
                "kullanılabilirlik) her koşumun KENDİ künyesinde yazıyor: "
                "\"Sonuçlar\" sekmesindeki tam raporda ve indirdiğin "
                "pakette. Burada sabit bir sayı yazmıyoruz, çünkü o sayı "
                "modelin eğitildiği ana aittir."),
        },
        "filtreler": FL.kaynak_tablosu(),
        "eklenmeyenler": dict(FL.EKLENMEYENLER),
        "etiket_uclari": uclar,
        # A61/4: kart gorunumu etiketleri KADEMEYE gore ayiriyor ("uyari
        # yok" olanlari sayiyor, otekileri tek tek yaziyor). Sozcukler
        # `admet_modelleri.py`'den geliyor; sayfaya ELLE yazilsaydi, biri
        # degisince kart "uyari yok" diyeni uyari sanardi.
        "kademeler": {
            "uyari": AM.KADEME_UYARI,
            "sinirda": AM.KADEME_SINIRDA,
            "uyari_yok": AM.KADEME_UYARI_YOK,
            "ekstrapolasyon": AM.EKSTRAPOLASYON_ISARETI,
        },
    }


if __name__ == "__main__":
    metin = json.dumps(uret(), ensure_ascii=False, indent=2) + "\n"
    if "--yaz" in sys.argv:
        YOL.write_bytes(metin.encode("utf-8"))
        print("yazildi:", YOL)
        for satir in ornekleri_kopyala():
            print(" ", satir)
    else:
        print(metin)
