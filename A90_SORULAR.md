# A90 — Video görevinden Arat'a sorular

Tarih: 29 Aralık 2026. Hiçbiri videoların üretilmesini durdurmadı. Kararları düz oturumda ver.

> **30 Aralık:** İlk videolar beğenilmedi, yerlerine 8-bit video yapıldı. Aşağıda 2, 3 ve 5 yalnızca o eski
> videolarla ilgili. 1 ve 4 hâlâ geçerli (4'te ölçüler artık `tests/test_video_piksel.py` içinde de var).

## 1. Yayındaki yazı, kapı için "elendi" diyor

- **Ne:** `yazilar/kan-beyin-bariyeri.md` içinde şu iki cümle var: "Kapıda kalan molekül rapordan
  silinmiyor. Neden **elendiği** tabloda yazıyor." İngilizcesinde de "why it was **eliminated**" geçiyor.
- **Neden soruyorum:** Projenin ilkesi "kapı bir molekülü elemez, etiketler". Videoda bu ilkeye uydum:
  "Geçmeyenler silinmedi, etiketlendi." Videoyu izleyip yazıya giden biri iki ayrı söz görecek.
- **Seçenekler:** (a) yazıda "Neden elendiği" yerine "Neden geçmediği" yazmak, (b) yazıyı olduğu gibi bırakmak.
- **Önerim:** (a). Görev yazı metnini değiştirmeyi yasakladığı için dokunmadım.

## 2. Kısaltılmış cümleleri paylaşmadan önce bir kez oku

- **Ne:** Ekrandaki cümleler yazının birebir kendisi değil, kısaltılmış hâli. Hangi cümlenin nereden
  kısaltıldığı `A90_YAPILAN.md` içindeki tablolarda yan yana duruyor.
- **Neden soruyorum:** Test, dayanılan cümlenin yazıda olduğunu ölçüyor. Kısaltmanın anlamı koruyup
  korumadığını ölçemez, ona insan bakmalı.
- **Özellikle bakılacak üç yer:**
  - Video 1: "İzi: Karayip süngeri". Yazıdaki tablo sütununun adı "Molekülün izi". Sitarabin süngerden çıkan
    molekülün kendisi olmadığı için "süngerden çıktı" demedim.
  - Video 2: İngilizcede "blocks the protein" diyor. Yazıdaki karşılığı "the protein cannot do its job".
  - Video 3: "139 kuralı geçti, 110 modeli de geçti". "Kural" özelliklere konmuş sınırlar, "model" yapay
    öğrenme modeli. İkisi de videoda açıklanmıyor, çünkü okuma süresi yetmiyor.

## 3. İngilizce yazılar hâlâ taslak

- **Ne:** Üç İngilizce video üretildi ve adlarının sonuna `_ONAYSIZ` eklendi.
- **Ne gerekiyor:** İngilizce yazıları onayladığında (`taslak: hayir`) üretim komutunu yeniden çalıştırmak
  yeter. Ad kendiliğinden düzelir, eski `_ONAYSIZ` kopya silinir.

## 4. Kenar payları tahmin

- **Ne:** Yazılar üstten 250, alttan 450, soldan ve sağdan 90 piksel içeride. Bu sayılar platformların
  ölçüsü değil, görev dosyasındaki tahmin.
- **Ne gerekiyor:** Bir videoyu telefonda taslak olarak açıp düğmelerin yazıya binip binmediğine bakmak.
  Binerse `src/video_uret.py` içindeki `GUVENLI` satırını değiştirmek yeter.

## 5. Küçük yazılar da sayılırsa okuma süresi aşılıyor

- **Ne:** Sahne yazıları saniyede 3 kelime sınırında kalıyor. Her karede duran küçük yazılar (kaynak, uyarı,
  adres, seri adı; 18-22 kelime) bu hesaba girmiyor. Onlar da eklenirse video boyunca saniyede 3,5 ile 4,0
  kelime düşüyor.
- **Neden böyle:** Kaynak, uyarı ve adres zorunlu, video da en çok 20 saniye.
- **Seçenekler:** (a) böyle kalsın; küçük yazı bütün video boyunca duruyor ve merak eden durdurup okuyabilir,
  (b) sahne sayısını azaltmak.
- **Önerim:** (a).
