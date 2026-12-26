#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""admet_modelleri.py — ADMET ETİKET modelleri (hiçbiri ELEME yapmaz).

Dokuz uç nokta: P-gp (A22), hERG (A23), beş CYP450 enzimi, karaciğer
hasarı (DILI) ve mutasyon riski (Ames) — son yedisi A2.

İKİ VERİ YOLU VAR, ve farkları önemli:

  * ChEMBL yolu (P-gp, hERG, beş CYP): ChEMBL'de bir PROTEİN HEDEFİ var.
    IC50 kayıtları indiriliyor ve 10 µM eşiğiyle etiketleniyor. Buradaki
    eşik bir SÖZLEŞME, ölçüm değil — aşağıdaki "dürüst hikâye" bölümüne bak.

  * Derleme yolu (DILI, Ames): ortada bir protein yok, çünkü ölçülen şey
    molekülün bütün bir organizmada yaptığı şey — karaciğeri hırpalaması,
    bakteride mutasyon yapması. Bu deneyler zaten "evet/hayır" diye
    bitiyor, yani etiket HAZIR geliyor ve biz hiçbir eşik uygulamıyoruz.
    Model kartına bu yüzden eşik YAZILMIYOR: olmayan bir sözleşmeyi varmış
    gibi göstermek, bu projenin reddettiği tek şey.

Yeni bir uç nokta eklemek için yapılacak iş, aşağıdaki HEDEFLER sözlüğüne
tek bir girdi yazmaktır. Aşama 2, 6, 7, önbellek ve testler bu sözlükten
okuyor; hiçbirinde elle yazılmış uç nokta listesi kalmadı.

NE İŞE YARIYOR
==============
İki soru soruluyor, ikisi de beyin tümörü hedefli bir araçta gerçekten
önemli:

**P-gp (ABCB1, "dışarı atma pompası") — A22.** Bir molekül kan-beyin
bariyerini geçse bile, beyin damarı hücresindeki P-glikoprotein pompası onu
kanın içine geri atabilir. Yani BBB geçişi tek başına "beyinde kalıyor"
demek değildir. Bu araç bugüne kadar bu soruyu hiç sormuyordu: adayın
beyinde kalıp kalmadığını bilmiyorduk.

**hERG (KCNH2, kalp ritmi) — A23.** hERG kanalını bloke eden moleküller
ölümcül kalp ritmi bozukluğuna yol açabilir ve bu, ilaç geliştirmede en sık
eleme sebeplerinden biridir. Projede hiçbir toksisite tahmini yoktu.

ELEME DEĞİL, ETİKET
===================
Bu iki modelin çıktısı hiçbir molekülü listeden ATMAZ (A2-T kararı, A22 ve
A23 maddelerinin kendi sözü: "ETİKET olarak ekle, eleme değil"). Sebep: bir
tahmin, ölçüm değildir. Araştırmacı uyarıyı görür, kararı kendi verir.
Sessizce molekül kaybettirmek bu projenin açık yasaklarından biri.

VERİ NEREDEN GELİYOR
====================
ChEMBL'in herkese açık REST arayüzünden, koşum anında. Hedefler ChEMBL'in
kendisinden doğrulandı (ezberden yazılmadı):

  - P-gp : CHEMBL4302 = "ATP-dependent translocase ABCB1", Homo sapiens,
           UniProt P08183
  - hERG : CHEMBL240  = "Voltage-gated inwardly rectifying potassium
           channel KCNH2", Homo sapiens, UniProt Q12809

Mirror/kopya dosya yerine ChEMBL'in kendi arayüzü kullanılıyor: kaynak
belli, sürümü sorulabiliyor ve üçüncü bir kopyanın kaybolmasına bağlı
değil. Kullanılan sorgu model kartına olduğu gibi yazılıyor, yani ölçüm
yeniden üretilebilir.

EŞİK: 10 µM — VE BU EŞİĞİN DÜRÜST HİKÂYESİ
==========================================
Aktif/inaktif ayrımı IC50 = 10 µM'de yapılıyor. Bu sayının durumu
araştırıldı ve ŞU ÇIKTI — tek bir yetkili eşik YOK:

  - hERG: 10 µM, ikili sınıflandırmada en yaygın varsayılan ve son
    çalışmalarda (ChEMBL ve Tox21 temelli QSAR modelleri) kullanılıyor. Ama
    bazı gruplar bunu fazla gevşek buluyor: ilaç geliştirmede asıl kritik
    sayılan bileşikler IC50 < 1 µM olanlar. Birden çok eşikle (1, 5, 10, 20,
    30, 40 µM) çalışan yayınlar da var. Hiçbir düzenleyici kılavuz eşiği
    sabitlemiyor.
  - P-gp: özgün Broccatelli (2011) derlemesi ikili eşik DEĞİL, bir BOŞLUK
    kullanıyor: inhibitör ≤ 15 µM, inhibitör olmayan ≥ 100 µM (arası
    dışarıda bırakılıyor). 10 µM'lik ikili eşik başka bir yerden geliyor:
    2021 tarihli çok hedefli ABCB1/ABCC1/ABCG2 derlemesi (aktif < 10 µM,
    inaktif ≥ 10 µM).

Yani 10 µM bir ÖLÇÜM değil, bir SÖZLEŞME. Bu yüzden:
  (a) eşik model kartına ve arayüze açıkça yazılıyor,
  (b) sınıra yakın moleküller ayrıca işaretleniyor,
  (c) modelin ham olasılığı da veriliyor, böylece araştırmacı kendi
      eşiğiyle bakabiliyor.
Eşiği gizleyip tek bir "uyarı var/yok" basmak, sözleşmeyi ölçüm gibi
göstermek olurdu.

MODEL
=====
BBB modeliyle AYNI yoldan (A22'nin kendi sözü: "BBB modeliyle aynı yoldan
eğit"): Morgan sayım parmak izi + 8 fizikokimyasal tanımlayıcı, iskelet
(Bemis-Murcko) bölmesi 80/20, RandomForest, ROC-AUC raporlanır. Aynı yol
seçildi ki iki modelin sayıları BBB'ninkiyle karşılaştırılabilsin.
"""
from __future__ import annotations

import json
import statistics
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import config                                             # noqa: E402
import common as C                                        # noqa: E402

CHEMBL_KOK = "https://www.ebi.ac.uk/chembl/api/data/activity.json"

# Sayfa basina kayit. ChEMBL'in ust siniri 1000; olculdu: sayfa basina
# ~0,28 MB ve ~8 saniye.
SAYFA = 1000

# Aktif/inaktif esigi (mikromolar). Yukaridaki "dürüst hikaye" bolumune bak:
# bu bir sozlesme, olcum degil.
ESIK_UM = 10.0

# Sinira yakin sayilan bant: esigin yarisi ile iki kati arasi. Bu bantta
# kalan molekuller ayrica isaretleniyor, cunku 10 µM sozlesmesinin tam
# sinirindaki bir molekule "uyari var" ya da "yok" demek, olcumun
# tasiyamayacagi bir kesinlik iddiasi olur.
SINIR_ALT_UM = ESIK_UM / 2
SINIR_UST_UM = ESIK_UM * 2

# Egitim seti bundan kucukse model kartina ve ekrana UYARI yazilir
# (BBB ile ayni esik: config.BBB_MIN_TRAIN_ROWS).
EN_AZ_SATIR = 500

# ---------------------------------------------------------------------------
# KART SURUMU — "diskteki kart ESKIDI mi?" sorusunun tek cevabi.
#
# NEDEN VAR (A48, 23 Aralik 2026 — iki kez isirdi). Model karti "soru",
# "esik_notu", "kullanim" gibi METINLERI EGITIM ANINDA yaziyor ve kart
# diskte kaliyor. Metni burada duzeltmek tek basina hicbir seyi
# degistirmiyordu: `egit()` diskte model+kart gorunce erken donuyor, eski
# kart oldugu gibi kullaniliyor ve SAYFA eski metni yazmaya devam
# ediyordu. Daha kotusu, o kosum eski kartlari YENI parmak izi altinda
# paylasilan onbellege yayinliyordu; yani yanlis kart kaliciydi.
#
# Onbellekteki parmak izini artirmak da yetmiyordu, cunku o yalnizca
# PAYLASILAN onbellegi ilgilendiriyor; yerel dosyalar hep kazaniyordu.
# Artik surum KARTIN ICINE yaziliyor ve `egit()` once ona bakiyor: surum
# tutmuyorsa kart eskidir, model yeniden egitilir. Boylece kart metnini
# degistiren biri (ya da bir sonraki oturum) elle dosya silmek zorunda
# kalmaz; yanlis metin sessizce yayinda kalamaz.
#
# NE ZAMAN ARTIRILIR: kartin ICERIGI degistiginde (yeni alan, degisen
# metin, degisen anlam). Modelin kendisi degismiyorsa bile artirilir,
# cunku sorun kartin okunan yuzunde.
#   1 = ilk surum (ortulu; kartinda bu alan OLMAYAN her kart 1 sayilir)
#   2 = ROC-AUC %95 guven araligi eklendi (23 Aralik 2026)
#   3 = kart metinleri Turkcelestirildi (A48, 23 Aralik 2026)
# 4 (27 Aralik 2026, A67): karta "esik alti / ustu test ROC-AUC" eklendi.
# Surum artinca eski kart SESSIZCE kullanilmaz, uyari basilip model yeniden
# egitilir. Yeniden egitim VERIYI TEKRAR INDIRMEZ (veri seti diskte onbellekli)
# ve tohum sabit (config.RANDOM_SEED), yani ayni modeli yeniden uretir --
# yayindaki sayilar degismez, yalnizca kart zenginlesir.
KART_SURUMU = 4

# Uc noktanin verisi NEREDEN geliyor. Iki tur var:
#
#   "chembl"       -> ChEMBL'de bir PROTEIN HEDEFI var; IC50 kayitlari
#                     indirilip ESIK_UM (10 uM) sozlesmesiyle etiketleniyor.
#                     P-gp, hERG ve bes CYP450 boyle.
#
#   "veri_kumesi"  -> ChEMBL'de karsiligi olan bir protein hedefi YOK, cunku
#                     olculen sey bir proteine baglanma degil, molekulun
#                     butun bir organizmada ya da hastada yaptigi sey
#                     (karaciger hasari, mutasyon). Bu uc noktalarda etiket
#                     ZATEN IKILI olarak geliyor: deneyin kendisi "evet/hayir"
#                     diye bitmis. O yuzden burada 10 uM esigi YOKTUR ve
#                     model kartina esik yazilmaz -- olmayan bir sozlesmeyi
#                     varmis gibi gostermek, bu projenin reddettigi sey.
#
# Alani olmayan girdi "chembl" sayilir (geriye donuk uyum).
KAYNAK_CHEMBL = "chembl"
KAYNAK_VERI_KUMESI = "veri_kumesi"


def kaynak_turu(ad: str) -> str:
    return HEDEFLER[ad].get("kaynak_turu", KAYNAK_CHEMBL)


HEDEFLER: Dict[str, Dict[str, Any]] = {
    "pgp": {
        "chembl": "CHEMBL4302",
        "hedef_adi": "ATP-dependent translocase ABCB1 (P-gp)",
        "uniprot": "P08183",
        "gen": "ABCB1",
        "kisa": "P-gp",
        "soru": "Molekül beyinden geri atılıyor olabilir mi?",
        "madde": "A22",
        "esik_notu": (
            ("Özgün Broccatelli (2011) derlemesi ikili eşik değil BOŞLUK "
             "kullanır (inhibitör <= 15 µM, inhibitör olmayan >= 100 µM). "
             "Buradaki 10 µM ikili eşiği 2021 tarihli çok hedefli "
             "ABCB1/ABCC1/ABCG2 derlemesinin ölçütüdür.")),
    },
    "herg": {
        "chembl": "CHEMBL240",
        "hedef_adi": "Voltage-gated potassium channel KCNH2 (hERG)",
        "uniprot": "Q12809",
        "gen": "KCNH2",
        "kisa": "hERG",
        "soru": "Molekül kalp ritmi için risk taşıyor olabilir mi?",
        "madde": "A23",
        "esik_notu": (
            ("10 µM ikili sınıflandırmada en yaygın varsayılan, ama tek bir "
             "yetkili eşik YOK: bazı gruplar 1 µM'yi savunuyor, birden çok "
             "eşikle çalışan yayınlar var ve hiçbir düzenleyici kılavuz eşiği "
             "sabitlemiyor.")),
    },
    # ------------------------------------------------------------------
    # A2'nin "M" harfi: METABOLIZMA. Bes CYP450 enzimi (23 Aralik 2026).
    #
    # NE OLCULUYOR, NE OLCULMUYOR -- BU AYRIM ONEMLI:
    # ChEMBL'den cekilen IC50 kayitlari molekulun enzimi BASKILAYIP
    # baskilamadigini soyler (INHIBISYON). Bu bir ILAC-ILAC ETKILESIMI
    # sorusudur: "bu molekul, hastanin aldigi baska bir ilacin yikimini
    # yavaslatir mi?"
    #
    # A2 maddesi metabolizma basliginda iki ayri sey istiyordu: (1) bu
    # enzimlerde YIKILMA (molekul enzimin SUBSTRATI mi?) ve (2) ILAC
    # ETKILESIMI (molekul enzimi BASKILIYOR mu?). Burada yalnizca
    # IKINCISI olculuyor. Birincisi BASKA bir veri turudur -- IC50 degil,
    # metabolik kararlilik/substrat deneyleri -- ve bu sorguda YOKTUR.
    # O yuzden `kisa` adlarin hepsinde "inhibisyonu" kelimesi var:
    # etiket sayfada "CYP3A4 inhibisyonu: UYARI" diye cikar, "CYP3A4
    # yikimi" diye DEGIL. Olculmeyen seyi olculmus gibi adlandirmak,
    # bu projenin reddettigi tek sey.
    #
    # NEDEN BU BES ENZIM: insanda ilaclarin buyuk cogunlugunun birinci
    # faz metabolizmasini bu bes izoform yurutur; A2 maddesi de bu besini
    # adiyla sayiyor (CYP3A4, 2D6, 2C9, 2C19, 1A2).
    #
    # ELEME YOK: P-gp ve hERG'de oldugu gibi bu kolonlar da yalnizca
    # ETIKET. Hicbir molekul bu sayilara bakilarak listeden dusurulmuyor.
    #
    # VERI HACMI (23 Aralik 2026'da ChEMBL'e sorularak olculdu, IC50
    # kaydi): 3A4 13887, 2D6 8684, 2C9 7520, 2C19 5102, 1A2 5924.
    # Hepsi EN_AZ_SATIR (500) esiginin cok ustunde.
    # ------------------------------------------------------------------
    "cyp3a4": {
        "chembl": "CHEMBL340",
        "hedef_adi": "Cytochrome P450 3A4",
        "uniprot": "P08684",
        "gen": "CYP3A4",
        "kisa": "CYP3A4 inhibisyonu",
        "soru": (("Molekül CYP3A4'ü baskılayarak başka ilaçların yıkımını "
                  "yavaşlatabilir mi? Bu enzim insan ilaçlarının en büyük "
                  "bölümünü metabolize eder, yani etkileşim riski en geniş "
                  "olan izoform budur.")),
        "madde": "A2",
        "esik_notu": (
            ("KAPSAM: ölçülen şey İNHİBİSYON (ilaç-ilaç etkileşimi), molekülün "
             "bu enzimde YIKILIP yıkılmadığı DEĞİL; substrat olma başka bir "
             "deney türüdür ve bu sorguda yoktur. EŞİK: 10 µM, CYP inhibisyonu "
             "ikili sınıflandırmasında yerleşik varsayılan. Yetkili ya da "
             "düzenleyici bir eşik DEĞİL: bir sözleşme, ölçüm değil.")),
    },
    "cyp2d6": {
        "chembl": "CHEMBL289",
        "hedef_adi": "Cytochrome P450 2D6",
        "uniprot": "P10635",
        "gen": "CYP2D6",
        "kisa": "CYP2D6 inhibisyonu",
        "soru": (("Molekül CYP2D6'yı baskılayabilir mi? Bu enzimin etkinliği "
                  "kişiden kişiye genetik olarak çok değişir, yani aynı doz "
                  "farklı hastalarda farklı sonuç verebilir.")),
        "madde": "A2",
        "esik_notu": (
            ("KAPSAM: ölçülen şey İNHİBİSYON (ilaç-ilaç etkileşimi), yıkılma "
             "DEĞİL. EŞİK: 10 µM, CYP inhibisyonu ikili sınıflandırmasında "
             "yerleşik varsayılan; yetkili bir eşik değil, bir sözleşme.")),
    },
    "cyp2c9": {
        "chembl": "CHEMBL3397",
        "hedef_adi": "Cytochrome P450 2C9",
        "uniprot": "P11712",
        "gen": "CYP2C9",
        "kisa": "CYP2C9 inhibisyonu",
        "soru": (("Molekül CYP2C9'u baskılayabilir mi? Bu enzim dar güvenlik "
                  "aralığı olan ilaçları metabolize eder, yani küçük bir "
                  "etkileşim bile sonucu değiştirebilir.")),
        "madde": "A2",
        "esik_notu": (
            ("KAPSAM: ölçülen şey İNHİBİSYON (ilaç-ilaç etkileşimi), yıkılma "
             "DEĞİL. EŞİK: 10 µM, CYP inhibisyonu ikili sınıflandırmasında "
             "yerleşik varsayılan; yetkili bir eşik değil, bir sözleşme.")),
    },
    "cyp2c19": {
        "chembl": "CHEMBL3622",
        "hedef_adi": "Cytochrome P450 2C19",
        "uniprot": "P33261",
        "gen": "CYP2C19",
        "kisa": "CYP2C19 inhibisyonu",
        "soru": "Molekül CYP2C19'u baskılayabilir mi?",
        "madde": "A2",
        "esik_notu": (
            ("KAPSAM: ölçülen şey İNHİBİSYON (ilaç-ilaç etkileşimi), yıkılma "
             "DEĞİL. EŞİK: 10 µM, CYP inhibisyonu ikili sınıflandırmasında "
             "yerleşik varsayılan; yetkili bir eşik değil, bir sözleşme.")),
    },
    "cyp1a2": {
        "chembl": "CHEMBL3356",
        "hedef_adi": "Cytochrome P450 1A2",
        "uniprot": "P05177",
        "gen": "CYP1A2",
        "kisa": "CYP1A2 inhibisyonu",
        "soru": "Molekül CYP1A2'yi baskılayabilir mi?",
        "madde": "A2",
        "esik_notu": (
            ("KAPSAM: ölçülen şey İNHİBİSYON (ilaç-ilaç etkileşimi), yıkılma "
             "DEĞİL. EŞİK: 10 µM, CYP inhibisyonu ikili sınıflandırmasında "
             "yerleşik varsayılan; yetkili bir eşik değil, bir sözleşme.")),
    },
    # ------------------------------------------------------------------
    # A2'nin "T" harfi: TOKSISITE. Iki uc nokta (23 Aralik 2026).
    #
    # BUNLAR NEDEN ONCEKILERDEN FARKLI: P-gp, hERG ve bes CYP, ChEMBL'de
    # bir PROTEINE baglanmayi olcuyordu; o yuzden "IC50 10 uM'nin altinda
    # mi" diye bir esik koymak gerekiyordu. DILI ve Ames oyle degil:
    #   - DILI, bir ilacin INSANDA karaciger hasari yapip yapmadigi;
    #     kaynagi ABD FDA'nin Ulusal Toksikolojik Arastirma Merkezi.
    #   - Ames, molekulun bakteride MUTASYON yapip yapmadigi; standart bir
    #     laboratuvar testi (Salmonella geri mutasyon deneyi).
    # Ikisinde de deney zaten "evet/hayir" diye bitiyor. Etiket hazir
    # geliyor, biz bir esik UYDURMUYORUZ. Model kartinda bu yuzden
    # "esik_um" alani YOK: olmayan bir sozlesmeyi yazmak yaniltici olurdu.
    #
    # VERI KAYNAGI: Therapeutics Data Commons (TDC) derlemeleri. TDC'nin
    # kendi dosyalari Harvard Dataverse'te duruyor ama indirme ucu bu agdan
    # 403 donuyor (olculdu, 23 Aralik 2026); o yuzden scikit-fingerprints
    # ekibinin Hugging Face'teki AYNASI kullaniliyor. Ayna dogrulandi:
    # DILI'de 475 molekul (TDC'nin soyledigi sayi birebir), Ames'te 7278
    # satir eksi 23 tekrar = 7255 (yine birebir). Ames'teki 23 tekrarin
    # HICBIRI celiskili etiketli degil (olculdu), yani tekrarlari atmak
    # bilgi kaybettirmiyor -- BBB veri setinin aksine (bkz. A44).
    #
    # URL'ler neden config.py'de degil: bir uc noktayi eklemek icin tek bir
    # yere tek bir girdi yazmak yetsin diye. B3DB_URLS config.py'de duruyor
    # cunku o, HEDEFLER makinesinden onceki tek seferlik bir yukleyici.
    #
    # ELEME YOK: bu kolonlar da yalnizca ETIKET.
    # ------------------------------------------------------------------
    "dili": {
        "kaynak_turu": KAYNAK_VERI_KUMESI,
        "hedef_adi": "Drug-Induced Liver Injury (DILI)",
        "kisa": "Karaciğer hasarı (DILI)",
        # TURKCE HARF YOK, bilerek: bu ad molekul basina uretilen
        # etiket cumlesinin ICINDE geciyor ("... : uyari yok
        # (olasilik 0.20)") ve o cumlenin tamami Turkce harfsiz.
        # Yalnizca adi duzeltmek yari Turkce bir cumle birakirdi.
        # Butun etiket metninin Turkcelestirilmesi A48 maddesi.
        "soru": (("Molekül karaciğeri hırpalayabilir mi? İlaç geliştirmede "
                  "projelerin en sık durma sebeplerinden biri budur ve beyne "
                  "ulaşmak için verilen yüksek dozlarda önem kazanır.")),
        "madde": "A2",
        "veri_url": [
            "https://huggingface.co/datasets/scikit-fingerprints/TDC_dili/"
            "resolve/main/tdc_dili.csv",
        ],
        "smiles_kolonu": "SMILES",
        "etiket_kolonu": "Y",
        "veri_kaynagi": (("TDC 'DILI' derlemesi (Xu ve ark. 2015; ABD FDA "
                          "Ulusal Toksikolojik Araştırma Merkezi verisi), "
                          "scikit-fingerprints'in Hugging Face aynasından")),
        "etiket_anlami": "1 = karaciğer hasarı bildirilmiş, 0 = bildirilmemiş",
        "esik_notu": (
            ("EŞİK YOK: etiket deneyin kendisinden İKİLİ olarak geliyor, bir "
             "derişim eşiğiyle üretilmiyor. ASIL SINIR BAŞKA: bu derlemede "
             "yalnızca 475 molekül var — projenin kendi 'en az 500 satır' "
             "ölçütünün ALTINDA. Model kartında bu yüzden ZAYIF uyarısı "
             "duruyor. Ayrıca etiket İNSANDAKİ bildirimlerden geliyor, yani "
             "yalnızca piyasaya çıkmış ilaçlar için bilinebilir; hiç "
             "denenmemiş bir molekülde 'hasar bildirilmemiş' demek, 'güvenli' "
             "demek DEĞİLDİR.")),
    },
    "ames": {
        "kaynak_turu": KAYNAK_VERI_KUMESI,
        "hedef_adi": "Ames mutagenicity (Salmonella reverse mutation assay)",
        "kisa": "Mutasyon riski (Ames)",
        "soru": (("Molekül DNA'da mutasyon yapabilir mi? Ames testi bu sorunun "
                  "standart ilk elemesidir ve düzenleyici dosyalarda istenir.")),
        "madde": "A2",
        "veri_url": [
            "https://huggingface.co/datasets/scikit-fingerprints/TDC_ames/"
            "resolve/main/tdc_ames.csv",
        ],
        "smiles_kolonu": "SMILES",
        "etiket_kolonu": "Y",
        "veri_kaynagi": (("TDC 'AMES' derlemesi (Xu ve ark. 2012 Ames "
                          "mutajenisite derlemesi), scikit-fingerprints'in "
                          "Hugging Face aynasından")),
        "etiket_anlami": "1 = Ames testinde mutajen, 0 = mutajen değil",
        "esik_notu": (
            ("EŞİK YOK: etiket deneyin kendisinden İKİLİ olarak geliyor. "
             "KAPSAM: Ames testi BAKTERİDE mutasyon ölçer; insanda kanser "
             "yapıp yapmadığını SÖYLEMEZ. Mutajen çıkmayan bir molekül "
             "kanserojen olabilir, tersi de olabilir. Test bir ilk elemedir, "
             "son söz değil.")),
    },
}


def _yol(ad: str, uzanti: str) -> Path:
    return config.MODELS_DIR / f"{ad}_rf.{uzanti}"


def model_yolu(ad: str) -> Path:
    return _yol(ad, "joblib")


def kart_yolu(ad: str) -> Path:
    return config.MODELS_DIR / f"{ad}_model_card.json"


# ---------------------------------------------------------------------------
# 1) VERI: ChEMBL'den indir, etiketle
# ---------------------------------------------------------------------------
def chembl_sorgusu(hedef: str, offset: int = 0) -> str:
    """Kullanilan sorgu model kartina yazilacak: yeniden uretilebilir olsun."""
    p = {
        "target_chembl_id": hedef,
        "standard_type": "IC50",
        "limit": SAYFA,
        "offset": offset,
        "only": ("canonical_smiles,standard_value,standard_units,"
                 "standard_relation,molecule_chembl_id"),
    }
    return CHEMBL_KOK + "?" + urllib.parse.urlencode(p)


def aktiviteleri_indir(hedef: str) -> List[dict]:
    """Hedefin butun IC50 kayitlarini sayfa sayfa indir."""
    satirlar: List[dict] = []
    offset = 0
    toplam: Optional[int] = None
    while True:
        ham = C.fetch_text(chembl_sorgusu(hedef, offset))
        d = json.loads(ham)
        sayfa = d.get("activities", [])
        satirlar.extend(sayfa)
        if toplam is None:
            toplam = int(d.get("page_meta", {}).get("total_count", 0))
            C.check(f"ChEMBL {hedef} IC50 kaydi", toplam)
        offset += SAYFA
        if not sayfa or offset >= (toplam or 0):
            break
    return satirlar


def _nm(satir: dict) -> Optional[float]:
    """Yalnizca nM birimli, sayiya cevrilebilen degeri al."""
    if (satir.get("standard_units") or "").strip() != "nM":
        return None
    try:
        v = float(satir.get("standard_value"))
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


def etiketle(satirlar: List[dict]) -> Tuple[List[dict], Dict[str, int]]:
    """Molekul basina tek etiket uret.

    KURAL — ve neden boyle:
      - Yalnizca nM birimli kayitlar kullanilir.
      - relation '=' olanlar dogrudan kullanilir; bir molekulun birden cok
        olcumu varsa ORTANCA alinir (tek bir aykiri deney sonucu etiketi
        tek basina cevirmesin).
      - relation '>' olan bir kayit ("IC50 su degerden buyuk") esikten
        buyuk ya da esitse, molekulun INAKTIF oldugunu kesin soyler. Bu
        kayitlari atmak gercek bilgiyi cope atmak olurdu.
      - relation '<' olan bir kayit esikten kucuk ya da esitse AKTIF
        oldugunu soyler.
      - Hicbiri olmayan molekul DUSURULUR ve sayisi raporlanir (sessizce
        kaybolmaz).
    """
    esik_nm = ESIK_UM * 1000.0
    per: Dict[str, Dict[str, Any]] = {}
    sayac = {"kayit": len(satirlar), "birim_disi": 0, "smiles_yok": 0}

    for s in satirlar:
        smi = (s.get("canonical_smiles") or "").strip()
        mol = (s.get("molecule_chembl_id") or "").strip()
        if not smi or not mol:
            sayac["smiles_yok"] += 1
            continue
        v = _nm(s)
        if v is None:
            sayac["birim_disi"] += 1
            continue
        kayit = per.setdefault(mol, {"smiles": smi, "esit": [],
                                     "buyuk": [], "kucuk": []})
        rel = (s.get("standard_relation") or "=").strip()
        if rel == "=":
            kayit["esit"].append(v)
        elif rel in (">", ">="):
            kayit["buyuk"].append(v)
        elif rel in ("<", "<="):
            kayit["kucuk"].append(v)

    cikti: List[dict] = []
    sayac["etiketsiz"] = 0
    for mol, k in per.items():
        if k["esit"]:
            deger = statistics.median(k["esit"])
            etiket = 1 if deger <= esik_nm else 0
            kaynak = "="
        elif k["buyuk"] and max(k["buyuk"]) >= esik_nm:
            deger = max(k["buyuk"])
            etiket = 0
            kaynak = ">"
        elif k["kucuk"] and min(k["kucuk"]) <= esik_nm:
            deger = min(k["kucuk"])
            etiket = 1
            kaynak = "<"
        else:
            sayac["etiketsiz"] += 1
            continue
        cikti.append({"molecule_chembl_id": mol, "raw_smiles": k["smiles"],
                      "ic50_nm": deger, "label": etiket, "kaynak": kaynak})
    return cikti, sayac


def veri_kumesi_indir(ad: str) -> Tuple[List[dict], Dict[str, Any]]:
    """Hazir ikili etiketli bir derlemeyi indir (DILI, Ames).

    ChEMBL yolundan FARKI: burada bir esik UYGULANMIYOR, cunku etiket
    deneyin kendisinden ikili geliyor. Tek yaptigimiz SMILES ve etiket
    kolonunu okumak.

    Birden cok URL verilirse sirayla denenir (B3DB'deki gibi: bir ayna
    duserse is durmasin). Hicbiri olmazsa hata, cunku sessizce bos veri
    donmek "model egitildi ama hicbir sey ogrenmedi" demek olur.
    """
    import csv
    import io

    h = HEDEFLER[ad]
    smi_k, et_k = h["smiles_kolonu"], h["etiket_kolonu"]
    hatalar: List[str] = []
    for url in h["veri_url"]:
        try:
            ham = C.fetch_text(url)
        except Exception as exc:                       # noqa: BLE001
            hatalar.append(f"{url}: {type(exc).__name__}: {exc}")
            print(f"    [uyari] {h['kisa']} verisi indirilemedi: {url}")
            continue
        okuyucu = csv.DictReader(io.StringIO(ham))
        basliklar = okuyucu.fieldnames or []
        if smi_k not in basliklar or et_k not in basliklar:
            hatalar.append(f"{url}: beklenen kolonlar yok "
                           f"(bulunan: {basliklar})")
            continue
        satirlar: List[dict] = []
        sayac = {"kayit": 0, "etiketsiz": 0, "smiles_yok": 0}
        for s in okuyucu:
            sayac["kayit"] += 1
            smi = (s.get(smi_k) or "").strip()
            if not smi:
                sayac["smiles_yok"] += 1
                continue
            try:
                etiket = int(float(str(s.get(et_k)).strip()))
            except (TypeError, ValueError):
                sayac["etiketsiz"] += 1
                continue
            if etiket not in (0, 1):
                sayac["etiketsiz"] += 1
                continue
            satirlar.append({"raw_smiles": smi, "label": etiket})
        if satirlar:
            C.check(f"{h['kisa']} derleme kaydi", sayac["kayit"])
            sayac["url"] = url
            return satirlar, sayac
        hatalar.append(f"{url}: okunabilir satir cikmadi")

    raise RuntimeError(
        f"{h['kisa']} icin egitim verisi indirilemedi ({h['madde']}). "
        "Internet yoksa ya da ayna tasindiysa bu olur. Denenenler: "
        + " | ".join(hatalar))


def _veri_seti_derleme(ad: str, onbellek: Path, bilgi_yolu: Path):
    """Derleme yolunun veri seti kurucusu (DILI, Ames).

    TEKRAR EDEN MOLEKULLER: ayni SMILES birden cok kez geciyorsa teki
    tutulur. Bunu yapmadan once CELISKI var mi diye BAKILIR: ayni molekule
    iki farkli etiket verilmisse, hangisini sectigimiz modeli degistirir ve
    bunu sessizce yapmak olcumu bozar. Celiskili grup varsa HEPSI atilir ve
    sayisi model kartina yazilir -- tahmin yurutup birini secmektense,
    bilinmeyeni bilinmeyen olarak birakmak dogru olan.
    (Olculdu: Ames'te 23 tekrar var ve HICBIRI celiskili degil; DILI'de
    tekrar yok. Yani bu kod su an hicbir sey atmiyor, ama veri degisirse
    sessiz kalmayacak.)
    """
    import pandas as pd

    h = HEDEFLER[ad]
    satirlar, sayac = veri_kumesi_indir(ad)
    df = pd.DataFrame(satirlar)
    df["smiles"] = df["raw_smiles"].map(C.standardize_smiles)
    gecersiz = int(df["smiles"].isna().sum())
    df = df[df["smiles"].notna()]

    grup = df.groupby("smiles")["label"].nunique()
    celiskili_smiles = set(grup[grup > 1].index)
    celiskili_molekul = int(df["smiles"].isin(celiskili_smiles).sum())
    if celiskili_smiles:
        C.warn(f"{h['kisa']}: ayni molekule farkli etiket veren "
               f"{len(celiskili_smiles)} grup ({celiskili_molekul} satir) "
               f"ATILDI; hangisinin dogru oldugu bu veriden bilinemiyor.")
        df = df[~df["smiles"].isin(celiskili_smiles)]
    tekrar = int(df["smiles"].duplicated().sum())
    df = df.drop_duplicates("smiles")
    df = df[["smiles", "label"]].reset_index(drop=True)

    bilgi = {
        "source": h["veri_kaynagi"],
        "hedef_adi": h["hedef_adi"],
        # Protein hedefi YOK: bu uc noktalar bir proteine baglanmayi degil,
        # molekulun butun organizmada yaptigini olcuyor.
        "uniprot": None,
        "sorgu": sayac.get("url"),
        "etiket_anlami": h["etiket_anlami"],
        "esik_notu": h["esik_notu"],
        "ham_kayit": sayac["kayit"],
        "birim_disi_atilan": 0,     # derlemede birim yok: etiket hazir ikili
        "smilessiz_atilan": sayac["smiles_yok"],
        "etiketlenemeyen_molekul": sayac["etiketsiz"],
        "celiskili_etiketli_atilan_grup": len(celiskili_smiles),
        "celiskili_etiketli_atilan_molekul": celiskili_molekul,
        "tekrar_eden_atilan": tekrar,
        "gecersiz_smiles": gecersiz,
        "molekul": int(len(df)),
        "aktif": int(df["label"].sum()),
        "inaktif": int((1 - df["label"]).sum()),
    }
    config.INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(onbellek, index=False)
    bilgi_yolu.write_text(json.dumps(bilgi, indent=2, ensure_ascii=False),
                          encoding="utf-8")
    return df, bilgi


def veri_seti(ad: str, force: bool = False):
    """Etiketli egitim setini getir (onbellekli)."""
    import pandas as pd

    h = HEDEFLER[ad]
    onbellek = config.INTERIM_DIR / f"{ad}_training_set.csv"
    bilgi_yolu = config.INTERIM_DIR / f"{ad}_source.json"
    if onbellek.exists() and bilgi_yolu.exists() and not force:
        bilgi = json.loads(bilgi_yolu.read_text(encoding="utf-8"))
        return pd.read_csv(onbellek), bilgi

    if kaynak_turu(ad) == KAYNAK_VERI_KUMESI:
        return _veri_seti_derleme(ad, onbellek, bilgi_yolu)

    satirlar = aktiviteleri_indir(h["chembl"])
    etiketli, sayac = etiketle(satirlar)
    if not etiketli:
        raise RuntimeError(
            f"{h['kisa']} icin ChEMBL'den etiketlenebilir kayit cikmadi. "
            "Internet yoksa ya da ChEMBL arayuzu degistiyse bu olur; "
            f"model egitilemez ({h['madde']}).")

    df = pd.DataFrame(etiketli)
    df["smiles"] = df["raw_smiles"].map(C.standardize_smiles)
    gecersiz = int(df["smiles"].isna().sum())
    df = df[df["smiles"].notna()].drop_duplicates("smiles")
    df = df[["smiles", "label", "ic50_nm", "kaynak"]].reset_index(drop=True)

    bilgi = {
        "source": f"ChEMBL REST API, hedef {h['chembl']} ({h['gen']})",
        "hedef_adi": h["hedef_adi"],
        "uniprot": h["uniprot"],
        "sorgu": chembl_sorgusu(h["chembl"], 0),
        "esik_um": ESIK_UM,
        "esik_notu": h["esik_notu"],
        "ham_kayit": sayac["kayit"],
        "birim_disi_atilan": sayac["birim_disi"],
        "smilessiz_atilan": sayac["smiles_yok"],
        "etiketlenemeyen_molekul": sayac["etiketsiz"],
        "gecersiz_smiles": gecersiz,
        "molekul": int(len(df)),
        "aktif": int(df["label"].sum()),
        "inaktif": int((1 - df["label"]).sum()),
    }
    config.INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(onbellek, index=False)
    bilgi_yolu.write_text(json.dumps(bilgi, indent=2, ensure_ascii=False),
                          encoding="utf-8")
    return df, bilgi


# ---------------------------------------------------------------------------
# 2) EGITIM — BBB ile AYNI tarif
# ---------------------------------------------------------------------------
def _roc_auc_guven_araligi(y_test, olasilik, yineleme: int = 2000
                           ) -> Optional[List[float]]:
    """ROC-AUC'nin %95 onyukleme (bootstrap) araligi.

    Sinav kumesinden yerine koyarak ornek cekilir ve her seferinde ROC-AUC
    yeniden hesaplanir; sonucun %2,5 ve %97,5 yuzdelikleri aralik olur.
    Tek bir sayi "model ne kadar iyi" sorusuna cevap vermez; kucuk kumede
    o sayi savrulur ve aralik bunu gorunur kilar.

    Tek sinifli ornekler atlanir (ROC-AUC tanimsiz olurdu). Aralik
    hesaplanamazsa None doner -- uydurma bir aralik yazmaktansa bos
    birakmak dogru.
    """
    import numpy as np
    from sklearn.metrics import roc_auc_score

    y = np.asarray(y_test)
    p = np.asarray(olasilik)
    if len(y) < 10 or len(set(y.tolist())) < 2:
        return None
    rng = np.random.default_rng(config.RANDOM_SEED)
    degerler: List[float] = []
    for _ in range(yineleme):
        i = rng.integers(0, len(y), len(y))
        if len(set(y[i].tolist())) < 2:
            continue
        degerler.append(float(roc_auc_score(y[i], p[i])))
    if len(degerler) < yineleme // 2:
        return None
    alt, ust = np.percentile(degerler, [2.5, 97.5])
    return [round(float(alt), 3), round(float(ust), 3)]


def kart_guncel(kart: Dict[str, Any]) -> bool:
    """Diskteki kart BUGUNKU surumle yazilmis mi?

    Ayri bir fonksiyon, cunku karari egitim kosturmadan sinayabilmek
    gerekiyor: `egit()` cagirmak dokuz modeli yeniden egitmek demek.

    Alani OLMAYAN kart 1 sayiliyor: surum alani 23 Aralik 2026'da eklendi,
    ondan onceki kartlarda yok. "Yok" ile "guncel" ayni sayilsaydi eski
    kartlar sonsuza kadar guncel gorunurdu -- duzeltmenin onlemek icin
    kondugu seyin ta kendisi.
    """
    try:
        return int(kart.get("kart_surumu", 1)) == KART_SURUMU
    except (TypeError, ValueError):
        return False


def egit(ad: str, force: bool = False) -> Tuple[Any, Dict[str, Any]]:
    import joblib
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                                 matthews_corrcoef, roc_auc_score)

    h = HEDEFLER[ad]
    m_yol, k_yol = model_yolu(ad), kart_yolu(ad)
    if m_yol.exists() and k_yol.exists() and not force:
        kart = json.loads(k_yol.read_text(encoding="utf-8"))
        if kart_guncel(kart):
            print(f"    (onbellek) egitilmis {h['kisa']} modeli yuklendi")
            C.check(f"{h['kisa']} test ROC-AUC", kart.get("test_roc_auc"))
            return joblib.load(m_yol), kart
        # SESSIZCE kullanmak yasak: eski kart, sayfaya eski metni yazar.
        C.warn(f"{h['kisa']} model karti ESKI "
               f"(surum {kart.get('kart_surumu', 1)}, beklenen "
               f"{KART_SURUMU}); model YENIDEN egitiliyor.")

    df, bilgi = veri_seti(ad, force=force)
    C.check(f"{h['kisa']} egitim molekul sayisi", len(df))
    C.check(f"{h['kisa']} aktif / inaktif",
            f"{bilgi['aktif']} / {bilgi['inaktif']}")
    if len(df) < EN_AZ_SATIR:
        C.warn(f"{h['kisa']} egitim seti kucuk ({len(df)} molekul < "
               f"{EN_AZ_SATIR}); model zayif olacak, model kartina not "
               f"dusuluyor.")

    tr, va, te = C.scaffold_split(df["smiles"].tolist(), sizes=(0.8, 0.0, 0.2))
    tr = tr + va
    if len(tr) < 50 or len(te) < 20:
        raise RuntimeError(
            f"{h['kisa']} bolmesi kullanilamaz (train={len(tr)}, "
            f"test={len(te)}): egitim seti kucuk ya da iskelet cesitliligi "
            "yetersiz.")

    X, bozuk = C.morgan_features(df["smiles"].tolist())
    y = df["label"].to_numpy()
    if len(set(y[te].tolist())) < 2:
        raise RuntimeError(
            f"{h['kisa']} test seti tek sinifli; ROC-AUC tanimsiz. Iskelet "
            "bolmesi sinif dengesini bozdu.")

    clf = RandomForestClassifier(
        n_estimators=500, min_samples_leaf=2, class_weight="balanced",
        n_jobs=-1, random_state=config.RANDOM_SEED)
    clf.fit(X[tr], y[tr])
    p = clf.predict_proba(X[te])[:, 1]
    tahmin_sinif = (p >= 0.5).astype(int)
    _smi = df['smiles'].astype(str).tolist()

    kart = {
        "kart_surumu": KART_SURUMU,
        "madde": h["madde"],
        "soru": h["soru"],
        "kullanim": ("ETİKET (eleme DEĞİL): hiçbir molekülü listeden "
                     "atmaz"),
        "source": bilgi["source"],
        "hedef_adi": bilgi["hedef_adi"],
        "uniprot": bilgi["uniprot"],
        "sorgu": bilgi["sorgu"],
        # ESIK ALANLARI yalnizca ChEMBL yolunda yazilir. Derleme yolunda
        # (DILI, Ames) etiket deneyden IKILI geliyor, uygulanmis bir derisim
        # esigi YOK; "esik_um: 10" yazmak olmayan bir sozlesmeyi varmis gibi
        # gostermek olurdu. Onun yerine etiketin ne anlama geldigi yaziliyor.
        **({"esik_um": ESIK_UM,
            "esik_uyarisi": ("Bu eşik bir SÖZLEŞME, ölçüm değil; tek bir "
                             "yetkili eşik yoktur. Sınıra yakın moleküller "
                             "ayrıca işaretlenir."),
            "sinir_bandi_um": [SINIR_ALT_UM, SINIR_UST_UM]}
           if kaynak_turu(ad) == KAYNAK_CHEMBL else
           {"esik_um": None,
            "esik_uyarisi": ("Bu uç noktada derişim eşiği UYGULANMADI: "
                             "etiket deneyin kendisinden ikili geliyor."),
            "etiket_anlami": bilgi.get("etiket_anlami"),
            "celiskili_etiketli_atilan_grup": bilgi.get(
                "celiskili_etiketli_atilan_grup"),
            "celiskili_etiketli_atilan_molekul": bilgi.get(
                "celiskili_etiketli_atilan_molekul"),
            "tekrar_eden_atilan": bilgi.get("tekrar_eden_atilan")}),
        "esik_notu": bilgi["esik_notu"],
        "n_total": int(len(df)),
        "n_train": len(tr), "n_test": len(te),
        "n_aktif": bilgi["aktif"], "n_inaktif": bilgi["inaktif"],
        "split": "scaffold (Bemis-Murcko), 80/20",
        "features": ("Morgan count FP (r=2, 2048) + 8 fizikokimyasal "
                     "tanımlayıcı"),
        "model": ("RandomForestClassifier(n_estimators=500, "
                  "class_weight=balanced)"),
        "test_roc_auc": round(float(roc_auc_score(y[te], p)), 4),
        # GUVEN ARALIGI (23 Aralik 2026'da eklendi). Neden: ROC-AUC'yi dort
        # haneyle yazmak, kucuk bir sinav kumesinde olcumun TASIYAMAYACAGI
        # bir kesinlik iddiasidir. Olculdu: DILI'nin sinav kumesi 94 molekul
        # ve araligi 0,849-0,969 -- yani 0,9137 rakaminin son iki hanesi
        # anlamsiz. Ames'te sinav kumesi 1399 ve aralik 0,838-0,876, yani
        # orada sayi gercekten dar. Araligi yazmadan ikisini yan yana
        # koymak, okuyana ayni guvenilirlikteymis gibi gosterirdi.
        "test_roc_auc_95_aralik": _roc_auc_guven_araligi(y[te], p),
        "test_accuracy": round(float(accuracy_score(y[te], tahmin_sinif)), 4),
        "test_balanced_accuracy": round(
            float(balanced_accuracy_score(y[te], tahmin_sinif)), 4),
        "test_mcc": round(float(matthews_corrcoef(y[te], tahmin_sinif)), 4),
        "ham_kayit": bilgi["ham_kayit"],
        "birim_disi_atilan": bilgi["birim_disi_atilan"],
        "etiketlenemeyen_molekul": bilgi["etiketlenemeyen_molekul"],
        "n_invalid_smiles": len(bozuk) + bilgi["gecersiz_smiles"],
        "threshold": 0.5,
        "uygulanabilirlik_esigi_tanimoto": UZAK_TANIMOTO,
        "egitim_ici_en_yakin_komsu_ortanca": _egitim_ici_benzerlik(
            df["smiles"].astype(str).tolist()),
        # A67 (27 Aralik 2026): esigin OLCULMUS karsiligi. Asagidaki
        # "uygulanabilirlik_notu" esigin ne demek oldugunu anlatiyordu ama
        # esigin HATAYA karsilik geldigini gosteren sayi hicbir yerde
        # yazmiyordu. Fazladan model isi yok: sinav kumesi, etiketleri ve
        # olasiliklari zaten elde.
        "uygulanabilirlik_basarisi": esik_basarisi(
            [_smi[i] for i in tr], [_smi[i] for i in te], y[te], p),
        "uygulanabilirlik_notu": (
            "Tahmin edilen her molekül için eğitim setindeki en yakın "
            "komşunun Tanimoto benzerliği hesaplanır. Yukarıdaki "
            "'egitim_ici_en_yakin_komsu_ortanca' karşılaştırma noktasıdır: "
            "bir molekülün yakınlığı bundan çok düşükse model o moleküle "
            "benzer bir şey görmemiş demektir ve tahmin EKSTRAPOLASYONDUR. "
            "Ölçüldü: deniz doğal ürün kütüphanesinin %90'ından fazlası "
            f"{UZAK_TANIMOTO}'un altında kalıyor, yani bu modeller bu "
            "kütüphane için neredeyse her molekülde ekstrapolasyon yapıyor. "
            "'uyarı yok' çıktısı bu yüzden GÜVENCE DEĞİLDİR."),
        "warning": (None if len(df) >= EN_AZ_SATIR else
                    f"eğitim seti küçük ({len(df)} molekül) — model zayıf"),
    }

    config.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf, m_yol)
    k_yol.write_text(json.dumps(kart, indent=2, ensure_ascii=False),
                     encoding="utf-8")
    _ar = kart.get("test_roc_auc_95_aralik")
    _ar_metni = f" (%95: {_ar[0]:.3f}-{_ar[1]:.3f})" if _ar else ""
    C.check(f"{h['kisa']} test ROC-AUC (iskelet bolme)",
            f"{kart['test_roc_auc']}{_ar_metni}",
            ok=kart["test_roc_auc"] >= 0.70)
    C.check(f"{h['kisa']} test dengeli dogruluk",
            kart["test_balanced_accuracy"])
    C.check(f"{h['kisa']} test MCC", kart["test_mcc"])
    # A67: esigin iki yanindaki basari YAN YANA basiliyor. Tek bir ROC-AUC
    # sayisi, modelin tanimadigi kimyada da o kadar iyi oldugu izlenimini
    # verir; asil soru bu iki sayinin arasindaki fark.
    _ub = kart.get("uygulanabilirlik_basarisi") or {}
    _alt = (_ub.get("esik_alti") or {}).get("roc_auc")
    _ust = (_ub.get("esik_ustu") or {}).get("roc_auc")
    if _alt is not None and _ust is not None:
        C.check(f"{h['kisa']} ROC-AUC: egitim kimyasinin DISINDA / icinde",
                f"{_alt} / {_ust} (yakinlik esigi {UZAK_TANIMOTO})",
                ok=_alt <= _ust)
    else:
        C.check(f"{h['kisa']} esik alti/ustu ROC-AUC",
                "olculemedi: "
                + str((_ub.get("esik_alti") or {}).get("sebep")
                      or (_ub.get("esik_ustu") or {}).get("sebep")
                      or _ub.get("durum") or "sebep yazilmadi"))
    return clf, kart


# ---------------------------------------------------------------------------
# 3) UYGULANABILIRLIK ALANI — "model bu molekulu taniyor mu?"
#
# BU BOLUM, OLCUM SONUCU EKLENDI (22 Aralik 2026). Modeller egitildikten
# sonra gercek kutuphanede olculdu ve su cikti:
#
#   - Egitim setinin KENDI icinde en yakin komsu Tanimoto benzerligi:
#     ortanca 0.836 (P-gp) ve 0.756 (hERG).
#   - Deniz dogal urun kutuphanesinden egitim setine en yakin komsu:
#     ortanca 0.197 (ikisinde de), en yuksegi 0.46.
#   - Kutuphane molekullerinin %90'i (P-gp) ve %93'u (hERG) 0.30'un altinda.
#   - Sonuc: egitim setinde molekullerin %46'si (P-gp) / %31'i (hERG) UYARI
#     esigini gecerken, deniz kutuphanesinde HICBIRI gecmiyor; en yuksek
#     olasilik 0.664 ve 0.589'da kaliyor.
#
# Yani modeller kendi kimyasinda calisiyor (ROC-AUC 0.88 / 0.83) ama BU
# KUTUPHANE ONLARIN KIMYASI DEGIL. Deniz dogal urunleri ChEMBL'deki sentetik
# ilac kimyasindan yapisal olarak uzak.
#
# Bu yuzden "uyari yok" ciktisini oldugu gibi basmak YANILTICI olurdu:
# arastirmaci bunu "bu molekulde hERG riski yok" diye okur, oysa dogrusu
# "model bu molekul hakkinda guvenle konusamiyor". Esigi dusurup yapay uyari
# uretmek de yanlis olurdu -- o, sayilari istenen cevaba gore egmek olur.
# Dogru olan sey: uzakligi OLCUP her molekulun yaninda SOYLEMEK.
#
# 0.30 esigi: olculdu, uydurulmadi. Egitim ici ortanca 0.75-0.84 iken bu
# kutuphanenin %90'indan fazlasi 0.30'un altinda kaliyor.
# ---------------------------------------------------------------------------
UZAK_TANIMOTO = 0.30


def esik_basarisi(egitim_smiles, test_smiles, y_test, olasilik,
                  esik: float = UZAK_TANIMOTO) -> Dict[str, Any]:
    """A67: uygulanabilirlik esiginin OLCULMUS karsiligi.

    SORUN NEYDI. Sayfa "en yakin komsu Tanimoto 0,30'un altinda -- bu tahmin
    modelin egitim kimyasinin DISINDA" diyordu ve "bu sinir uydurulmadi,
    olculdu" diye ekliyordu, ama dayanak olarak YALNIZCA egitim setinin kendi
    ici yakinligini gosteriyordu. Okuyan kisi esigin gercekten HATAYA karsilik
    gelip gelmedigini goremiyordu. Bu islev o karsiligi her kosumda olcuyor.

    NE OLCULUYOR. Sinav (test) kumesindeki her molekulun EGITIM kumesine en
    yakin komsusunun Tanimoto'su bulunur; molekuller esigin altinda ve ustunde
    diye ikiye ayrilir ve ROC-AUC iki grupta AYRI hesaplanir. Esik gercekten
    hatanin sinirina denk geliyorsa alttaki sayi ustekinden dusuk cikar.

    NEDEN EGITIM YALNIZCA `egitim_smiles`. Dosyadaki butun molekullere
    bakilsaydi her sinav molekulu KENDINI bulurdu ve yakinlik 1,0 cikardi;
    boyle bir olcum hicbir sey olcmez (olcum betigi de bu notu tasiyor).

    SAYI UYDURULMAZ. Bir yanda 10'dan az molekul kalirsa ya da o yan tek
    sinifliysa ROC-AUC TANIMSIZDIR: None yazilir ve SEBEBI de yazilir --
    "bakilmadi" ile "bakildi, sonuc su" ayri seylerdir.

    25 Aralik 2026'da yayin denetimi Y7 icin bir kez olculmustu
    (`olcumler/y7_cikti/`): on uc noktanin ONUNDA da esigin altinda ROC-AUC
    daha dusuk cikti, ortalama dusus 0,161; en keskini P-gp'de 0,897 -> 0,536.
    O olcum diskteki modelleri yukleyerek yapilmisti; buradaki ayni hesap
    egitimin kendi icinde, fazladan model isi olmadan yapiliyor.

    DOGRULANDI (27 Aralik 2026): P-gp ucu nokta bastan egitilip bu islev
    kosturuldu ve olcum betiginin sayilariyla BIREBIR ayni cikti --
    esik alti 0,5364 (32 molekul), esik ustu 0,8968 (263 molekul), tam test
    ROC-AUC 0,8846. Yani iki yol ayni seyi olcuyor. (Diskteki modeller bu
    makinenin scikit-learn surumuyle acilamadigi icin karsilastirma yeniden
    egitimle yapildi; tohum sabit oldugu icin model ayni cikiyor.)
    """
    import numpy as np
    from rdkit import DataStructs
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score,
                                 roc_auc_score)

    e_liste = [str(s) for s in egitim_smiles]
    s_liste = [str(s) for s in test_smiles]
    y_t = np.asarray(y_test)
    olas = np.asarray(olasilik, dtype=float)
    sonuc: Dict[str, Any] = {
        "esik": float(esik),
        "n_egitim": len(e_liste),
        "n_test": len(s_liste),
    }
    e_izler, _ = _parmak_izleri(e_liste)
    s_izler, gecerli = _parmak_izleri(s_liste)
    if not e_izler or not s_izler:
        sonuc["durum"] = "parmak izi uretilemedi"
        return sonuc
    yak = np.full(len(s_liste), np.nan)
    for iz, i in zip(s_izler, gecerli):
        yak[i] = max(DataStructs.BulkTanimotoSimilarity(iz, e_izler))
    sonuc["test_yakinlik_ortanca"] = round(float(np.nanmedian(yak)), 3)
    for ad, maske in (("esik_alti", yak < esik), ("esik_ustu", yak >= esik)):
        n = int(maske.sum())
        kayit: Dict[str, Any] = {"n": n}
        if n and len(y_t) == len(maske):
            tahmin_sinif = (olas[maske] >= 0.5)
            kayit["dogruluk"] = round(
                float(accuracy_score(y_t[maske], tahmin_sinif)), 4)
            if n >= 10 and len(set(y_t[maske].tolist())) >= 2:
                kayit["roc_auc"] = round(
                    float(roc_auc_score(y_t[maske], olas[maske])), 4)
                kayit["dengeli_dogruluk"] = round(
                    float(balanced_accuracy_score(y_t[maske], tahmin_sinif)), 4)
            else:
                kayit["roc_auc"] = None
                kayit["sebep"] = (
                    "esigin bu yaninda 10'dan az molekul var"
                    if n < 10 else
                    "esigin bu yani tek sinifli (ROC-AUC tanimsiz)")
        else:
            kayit["roc_auc"] = None
            kayit["sebep"] = "esigin bu yaninda molekul yok"
        sonuc[ad] = kayit
    return sonuc


def _parmak_izleri(smiles_listesi):
    from rdkit import Chem
    from rdkit.Chem import rdFingerprintGenerator as rfg
    g = rfg.GetMorganGenerator(radius=2, fpSize=2048)
    izler, gecerli = [], []
    for i, s in enumerate(smiles_listesi):
        m = Chem.MolFromSmiles(str(s))
        if m is None:
            continue
        izler.append(g.GetFingerprint(m))
        gecerli.append(i)
    return izler, gecerli


def _egitim_ici_benzerlik(egitim_smiles, ornek: int = 400) -> Optional[float]:
    """Egitim setinin KENDI icinde en yakin komsu benzerliginin ortancasi.

    Karsilastirma noktasi olarak model kartina yaziliyor. Butun ciftlere
    bakmak 13 bin molekulde ~190 milyon karsilastirma eder; bu yuzden
    ORNEKLEM alinir (varsayilan 400 molekul) ve bu, kartta da yazili.
    """
    import numpy as np
    from rdkit import DataStructs

    izler, _ = _parmak_izleri(egitim_smiles)
    if len(izler) < 3:
        return None
    adim = max(1, len(izler) // ornek)
    secilen = izler[::adim][:ornek]
    en_yakin = []
    for iz in secilen:
        b = sorted(DataStructs.BulkTanimotoSimilarity(iz, izler))
        if len(b) >= 2:
            en_yakin.append(b[-2])          # kendisi haric en yakin
    return round(float(np.median(en_yakin)), 3) if en_yakin else None


def uygulanabilirlik(ad: str, smiles_listesi) -> "Any":
    """Her molekul icin egitim setindeki EN YAKIN komsunun Tanimoto'su.

    Dusuk deger: model bu molekule benzer bir sey gormemis, yani tahmini
    bir tahmin degil, bir EKSTRAPOLASYON. Hesaplanamayan molekul icin NaN.
    """
    import numpy as np
    import pandas as pd
    from rdkit import DataStructs

    onbellek = config.INTERIM_DIR / f"{ad}_training_set.csv"
    if not onbellek.exists():
        return np.full(len(list(smiles_listesi)), np.nan)
    egitim = pd.read_csv(onbellek)["smiles"].astype(str).tolist()
    e_izler, _ = _parmak_izleri(egitim)
    s_listesi = list(smiles_listesi)
    s_izler, gecerli = _parmak_izleri(s_listesi)
    sonuc = np.full(len(s_listesi), np.nan)
    if not e_izler:
        return sonuc
    for iz, i in zip(s_izler, gecerli):
        sonuc[i] = max(DataStructs.BulkTanimotoSimilarity(iz, e_izler))
    return sonuc


# ---------------------------------------------------------------------------
# 4) TAHMIN ve ETIKET
# ---------------------------------------------------------------------------
def tahmin(clf, smiles_listesi):
    X, _ = C.morgan_features(list(smiles_listesi))
    return clf.predict_proba(X)[:, 1]


# ---------------------------------------------------------------------------
# ETİKET KADEMELERİNİN SÖZCÜKLERİ (A61 madde 4, 24 Aralık 2026)
# ---------------------------------------------------------------------------
# Bu sözcükler `etiket_metni()` çıktısının İÇİNDE gidiyor ve iki yer onları
# ARIYOR: aşama 7'nin kart bloğu (Python) ve sitedeki sonuç ekranının kart
# görünümü (JavaScript). JS bu dosyayı okuyamadığı için sözcükler katalog
# dosyasına (`docs/hesapla-hedefler.json`) da yazılıyor — kaynak YİNE burası,
# `src/hesapla_hedef_listesi.py` buradan alıyor. Elle iki yere yazılsaydı biri
# değişince kartlar "uyarı yok" diyeni uyarı sanardı (A48'in dersi).
KADEME_UYARI = "UYARI"
KADEME_SINIRDA = "sınırda"
KADEME_UYARI_YOK = "uyarı yok"
EKSTRAPOLASYON_ISARETI = "MODELİN EĞİTİM KİMYASININ DIŞINDA"


def etiket_metni(ad: str, olasilik: float,
                yakinlik: Optional[float] = None) -> str:
    """Kullaniciya gosterilecek kisa etiket.

    UC KADEME, iki degil: ortadaki kademe modelin kararsiz oldugu yeri
    acikca soyluyor. Iki kademeye sikistirmak, 0,51 ile 0,95 olasiligi ayni
    gostermek olurdu.

    YAKINLIK verilirse ve dusukse, etikete "model bu molekule uzak" notu
    EKLENIYOR. Bu not sus degil: olculdu ki bu kutuphanenin %90'indan
    fazlasi modelin egitim kimyasinin disinda ve o molekuller icin "uyari
    yok" cumlesi, tasiyamayacagi bir guvence verir.
    """
    h = HEDEFLER[ad]
    if olasilik >= 0.70:
        govde = f"{h['kisa']}: {KADEME_UYARI} (olasılık {olasilik:.2f})"
    elif olasilik >= 0.40:
        govde = f"{h['kisa']}: {KADEME_SINIRDA} (olasılık {olasilik:.2f})"
    else:
        govde = f"{h['kisa']}: {KADEME_UYARI_YOK} (olasılık {olasilik:.2f})"
    if yakinlik is not None and yakinlik == yakinlik:   # NaN degilse
        if yakinlik < UZAK_TANIMOTO:
            govde += (f" — {EKSTRAPOLASYON_ISARETI} "
                      f"(en yakın komşu {yakinlik:.2f}); bu tahmin "
                      f"ekstrapolasyondur, güvence değildir")
    return govde


def main(argv=None) -> int:
    import argparse
    a = argparse.ArgumentParser(
        description="ADMET etiket modellerini egit (P-gp, hERG, bes CYP450, DILI, Ames). Hicbiri ELEME yapmaz.")
    a.add_argument("--hedef", choices=sorted(HEDEFLER) + ["hepsi"],
                   default="hepsi")
    a.add_argument("--force", action="store_true",
                   help="onbellegi yok say, yeniden indir ve egit")
    n = a.parse_args(argv)
    adlar = sorted(HEDEFLER) if n.hedef == "hepsi" else [n.hedef]
    for ad in adlar:
        print(f"\n=== {HEDEFLER[ad]['kisa']} ({HEDEFLER[ad]['madde']}) ===")
        egit(ad, force=n.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
