# A50 ÖLÇÜMÜ — evde yapılacak (Arat, 23 Aralık 2026)

**Soru:** Karbonik anhidraz hedefleri (`ca2`, `ca9`) redocking testini Vina ile
geçemedi (5,944 Å ve 7,919 Å; eşik 2,0 Å). Çinkoyu daha iyi bilen GNINA bunu
kurtarır mı? **Bugüne kadar ölçülmedi; "kurtarır" bir tahmin.**

## Neyi ölçüyoruz (iki ayrı soru, ikisi farklı şey)
* **A) Puanlama:** Vina'nın bulduğu 9 pozu GNINA puanlarsa doğru poz en üste
  çıkar mı? Projede GNINA'nın gerçek kullanımı bu (`--score_only`).
  * `ca9`: Vina'nın 9 pozu içinde 1,813 Å'lük doğru bir poz VAR → kurtarılabilir.
  * `ca2`: en yakın poz 6,169 Å → doğru poz hiç yok. Puanlama tek başına
    kurtaramaz; bunu önceden biliyoruz, ölçüm yalnızca doğrular.
* **B) Arama:** GNINA kendi başına poz arasa doğru yeri bulur mu? (Kutu
  kristal ligandın kendisinden alındığı için hafif iyimser bir test.)

**Sonuca göre ne olur:** A geçerse `ca9` için "Vina poz üretir, GNINA karar
verir" planı işe yarar. A geçmez ama B geçerse bu iki hedefte GNINA'nın kendi
aramasını kullanmak gerekir (proje şu an bunu yapmıyor, kod değişikliği ister).
İkisi de geçmezse seçenek 4 (katalogtan çıkarma) yeniden konuşulur.

## Hangi makinede? İki yol
**1) Kendi bilgisayarın (WSL), ekran kartsız.** Dosyalar zaten burada
(`ca2/` ve `ca9/` klasörlerinde). Yalnızca 9 poz puanlanacağı için A hızlı
olmalı; B ekran kartsız yavaş olabilir (süre ÖLÇÜLMEDİ). Bilinmeyen: `bin/gnina`
senin WSL1'inde çalışıyor mu? Bugüne kadar yerelde hiç koşmadı.

PowerShell'den (WSL çağrısı tuzağı yüzünden komutları dosyaya yazıp koştur):
```bash
export PATH="$HOME/venv/bin:$PATH"
cd /mnt/c/Users/Arat/Documents/denizel-tarama
python3 olcumler/a50_gnina_redock.py ca9 --no-gpu
python3 olcumler/a50_gnina_redock.py ca2 --no-gpu
```
Önce `bin/gnina --version` dene. "cannot execute" / kütüphane hatası verirse
2. yola geç.

**2) Colab (GPU, GNINA'nın çalıştığı yer — 20 Aralık'ta ölçüldü).** `ca2/docking`
ve `ca9/docking` klasörleri depoda YOK (sonuç klasörleri git'e girmiyor);
iki klasörü Colab'a elle yüklemen gerekir (küçük). Betiği ve GNINA'yı
`BASLAT.py` kurar; sonra `--no-gpu` olmadan aynı komutu çalıştır.

## Çıktı ve bana ne vereceksin
Betik ekrana tablo basar ve `<hedef>/results/gnina_redock_olcum.json` yazar.
Bana iki şeyi ver: ekran çıktısının tamamı ve hata olduysa hata metni.

## Dürüst uyarılar
* Betik **hiç koşmadı**: yazıldığı ortamda ne GNINA ne RDKit vardı; yalnızca
  söz dizimi denetlendi. İlk koşuda hata verirse sebep betik olabilir —
  bu bir bulgu değil, düzeltilecek bir kusurdur.
* GNINA bir değer vermezse betik "YOK" yazar ve tahmin yürütmez.
* Betik var olan hiçbir dosyayı değiştirmez; yalnızca iki yeni SDF
  (`gnina_*_OLCUM.sdf`) ve bir JSON yazar.
* Tek hedefte, tek tohumla (42) bir ölçüm. İyi çıkarsa bile "ailenin hepsi
  için çözüm" demek için yetmez.
