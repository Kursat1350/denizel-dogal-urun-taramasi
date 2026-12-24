# -*- coding: utf-8 -*-
"""Asamalarin SADE adlari ve birer paragraflik gerekceleri (A33 adim 5).

NEDEN AYRI BIR MODUL (A57, 23 Aralik 2026): bu tablo `app/arayuz.py`
icinde duruyordu, yani YALNIZCA Gradio arayuzu onu gorebiliyordu. A56 ile
arayuz kullanici yolundan kalkinca sade adimlar da kullanicidan kalkti:
`docs/hesapla.html` ilerlemeyi tek bir cubuk ve tek bir satirla
gosteriyordu, oysa isci her asamada adini da gonderiyordu. Tabloyu ikinci
kez JavaScript icine YAZMAK iki kopya demekti ve kopyalar ayrisirdi
(A48'in dersi). Bu yuzden tablo buraya tasindi; `src/hesapla_hedef_listesi.py`
onu `docs/hesapla-hedefler.json` icine yaziyor ve sayfa oradan okuyor.

Bu modul BILEREK bagimsizdir: gradio, config, RDKit -- hicbiri import
edilmez. Boylece site ureticisi onu Colab'siz, kurulumsuz okuyabiliyor.
"""

# ---------------------------------------------------------------------------
# A33: SADE ADIM ADLARI
#
# Boru hattinin asamalari kodda 0-7 diye numarali ve teknik adli. Bu
# numaralar BIR YERDE kalmali (gunluk, defter, hata ayiklama), ama ana
# ekranda duran kisi icin hicbir sey ifade etmiyorlar: "AŞAMA 3:
# D-MPNN" cumlesi kullaniciya ne yapildigini soylemiyor.
#
# Bu tablo numarayi SILMIYOR, yanina sade bir ad ve bir gerekce koyuyor.
# Numara yalnizca "Gelismis" bolumunde ve gunlukte gorunur.
# ---------------------------------------------------------------------------
# A57 (23 Aralik 2026): metinler DUZGUN TURKCEYE cevrildi. Diakritiksiz
# yazilmislardi, cunku yalnizca kod icinde duruyorlardi; artik dogrudan
# kullanicinin okudugu sayfada gorunuyorlar ve Arat yazilimci degil.
SADE_ADIMLAR: dict = {
    0: ("Hazırlık",
        "Gereken programlar ve veri dosyaları indiriliyor. İlk koşumda uzun "
        "sürer, sonrakilerde neredeyse hiç sürmez."),
    1: ("Moleküller hazırlanıyor",
        "Denizel molekül kütüphanesi tek bir düzene sokuluyor (tuz "
        "temizliği, yük düzeltmesi) ve hedefe karşı daha önce ölçülmüş "
        "moleküller toplanıyor — model bunlardan öğrenecek."),
    2: ("Beyne geçebilir mi? / İlaç benzerliği",
        "Her moleküle bir KAPI uygulanıyor. Hedef beyinle ilgiliyse "
        "molekülün kan-beyin bariyerini geçip geçemeyeceğine bakılır; "
        "değilse ağızdan alınan bir ilaca benzeyip benzemediğine. Kapıdan "
        "geçemeyen molekül bu koşumun ilerisine gitmez."),
    3: ("Hedefe uyanlar tahmin ediliyor",
        "Bir yapay öğrenme modeli, ölçülmüş moleküllerden öğrendiğiyle "
        "kalan moleküllerin hedefe bağlanma ihtimalini tahmin ediyor. En "
        "umut verici dilim bir sonraki adıma geçer; bu adım ucuz, sonraki "
        "pahalı."),
    4: ("Hedefe yerleştirme",
        "Her aday molekül, hedef proteinin cebine binlerce farklı duruşta "
        "deneniyor ve en düşük enerjili yerleşimi bulunuyor. Koşumun en "
        "uzun süren adımı budur."),
    5: ("Yerleşimler yeniden puanlanıyor",
        "Bulunan yerleşimler ikinci bir yöntemle yeniden puanlanıyor ve "
        "molekülün proteine hangi noktalardan tutunduğu çıkarılıyor. Bu "
        "adım ekran kartı gerektirir; yoksa atlanır ve bu açıkça yazılır."),
    6: ("Sıralama",
        "Bütün puanlar ortak bir ölçeğe çekilip tek bir sıralama "
        "üretiliyor. Tek bir yöntemin yanılmasına karşı birden fazla puan "
        "birlikte kullanılır."),
    7: ("Sonuç sayfası yazılıyor",
        "Koşumun sonucu tek bir sayfa olarak yazılıyor: hangi moleküller, "
        "hangi sırayla, neye göre — ve nelerin yapılamadığı. İlk "
        "adayların yapısı da burada çiziliyor (düz şema; proteine "
        "nasıl oturduğu değil)."),
}

# ---------------------------------------------------------------------------
# A61/4: CANLI ADIM SEMASI ICIN KISA ADLAR
#
# Ilerleme ekraninda sekiz asamanin HEPSI bir sirada, tek bakista gorunen
# bir sema olarak duruyor. Oradaki rozete yukaridaki uzun ad sigmiyor
# ("Yerlesimler yeniden puanlaniyor"), bu yuzden her asamanin bir de iki
# kelimelik adi var.
#
# KISA AD UZUN ADIN YERINE GECMIYOR: semanin altindaki liste uzun adi,
# gerekceyi ve teknik adi oldugu gibi gosteriyor. Kisa ad yalnizca "simdi
# neredeyiz" sorusunu uzaktan okutmak icin.
#
# Burada duruyor cunku kaynagin tek olmasi gerekiyor (A48): sayfaya elle
# yazilsaydi, bir asama eklenince ya da adi degisince sema sessizce
# eskirdi. `hesapla_hedef_listesi.adimlar()` bunu katalog dosyasina
# yaziyor, sayfa oradan okuyor.
KISA_ADLAR: dict = {
    0: "Hazırlık",
    1: "Moleküller",
    2: "Kapı",
    3: "Tahmin",
    4: "Yerleştirme",
    5: "Yeniden puan",
    6: "Sıralama",
    7: "Sonuç sayfası",
}
