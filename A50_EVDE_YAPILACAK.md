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

## Hangi makinede?

### 1) Kendi bilgisayarın (WSL) — DENENDİ, ŞU AN KAPALI (23 Aralık, öğleden sonra)
Bu adım artık "bilinmeyen" değil: **yapıldı ve çalışmadı.** Tekrar denemene
gerek yok.

`bin/gnina --version` şunu veriyor:
```
cannot execute binary file: Exec format error
```
Sebep ölçüldü (`ldd bin/gnina`): GNINA **yedi CUDA kütüphanesi** arıyor ve
bulamıyor. Senin WSL'inde kurulu olanlar **CUDA 13** sürümü, GNINA ise
**CUDA 12** istiyor; sürüm numarası dosya adının parçası olduğu için biri
ötekinin yerine geçmiyor. (En büyüğü olan `libcudnn.so.9` zaten kurulu.)

Eksikleri tamamlamak PyPI'dan **~1,4 GB** indirmek demek:
`nvidia-cublas-cu12` 554 MB, `nvidia-cusparse-cu12` 349 MB,
`nvidia-cusolver-cu12` 322 MB, `nvidia-cufft-cu12` 192 MB,
`nvidia-cuda-runtime-cu12` 3 MB.

**Ama bu bile garanti değil.** Bu makine **WSL1** (çekirdek 4.4.0-19041) ve
WSL1'de ekran kartı erişimi *hiç yok* — WSL2'de var. `--no-gpu` işlemcide
koşmak için var, fakat kütüphaneler yerine konduğunda programın yine de
CUDA'yı başlatmaya kalkıp kalkmayacağı bilinmiyor. Yani 1,4 GB indirip
sonucun yine "koşmuyor" çıkması gerçek bir ihtimal.

Denemek istersen (indirme senin kararın):
```bash
source ~/venv/bin/activate
pip install nvidia-cuda-runtime-cu12 nvidia-cublas-cu12 \
            nvidia-cusparse-cu12 nvidia-cufft-cu12 nvidia-cusolver-cu12
# Kurulan kütüphaneler nvidia/<ad>/lib altına dağılıyor; hepsini birden ekle:
NV=$(python -c 'import nvidia,os;print(os.path.dirname(nvidia.__file__))')
export LD_LIBRARY_PATH="$(find "$NV" -maxdepth 2 -name lib -type d | tr '\n' ':')$LD_LIBRARY_PATH"
cd /mnt/c/Users/Arat/Documents/denizel-tarama
./bin/gnina --version
```
Sürüm satırı gelirse yola devam:
```bash
python3 olcumler/a50_gnina_redock.py ca9 --no-gpu
python3 olcumler/a50_gnina_redock.py ca2 --no-gpu
```

### 2) Colab (GPU) — SAĞLAM YOL
GNINA'nın T4 ekran kartında çalıştığı **20 Aralık'ta ölçüldü** (7 poz,
0,79 s/poz). Orada çalışacağı tahmin değil, ölçüm. Tek gereken: `ca2/docking`
ve `ca9/docking` klasörlerini Colab'a elle yüklemek (depoya girmiyorlar,
küçükler). Betiği ve GNINA'yı `BASLAT.py` kurar; sonra `--no-gpu` OLMADAN
aynı komutu çalıştır.

## Çıktı ve bana ne vereceksin
Betik ekrana tablo basar ve `<hedef>/results/gnina_redock_olcum.json` yazar.
Bana iki şeyi ver: ekran çıktısının tamamı ve hata olduysa hata metni.

## Dürüst uyarılar
* Betik hâlâ **GNINA ile koşmadı**, ama GNINA'sız denetlenebilecek her
  parçası 23 Aralık öğleden sonra gerçek dosyalara karşı sınandı ve
  **kusur çıkmadı**: beklediği dört dosya yerinde, okuduğu SDF özellikleri
  (`vina_affinity`, `rmsd_to_crystal`) iki hedefte de 9 pozun hepsinde var,
  ve kullandığı altı GNINA seçeneğinin altısı da ikili dosyanın içinde
  geçiyor. Yani ilk koşumdaki olası hata büyük ihtimalle ortamdan gelir,
  betikten değil.
* GNINA bir değer vermezse betik "YOK" yazar ve tahmin yürütmez.
* Betik var olan hiçbir dosyayı değiştirmez; yalnızca iki yeni SDF
  (`gnina_*_OLCUM.sdf`) ve bir JSON yazar.
* Tek hedefte, tek tohumla (42) bir ölçüm. İyi çıkarsa bile "ailenin hepsi
  için çözüm" demek için yetmez.
