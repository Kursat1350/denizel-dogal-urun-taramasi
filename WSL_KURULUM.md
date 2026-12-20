# Kendi bilgisayarında koşturma (WSL2) — GPU gerekmez

Bu dosya, projeyi **Colab olmadan** kendi Windows makinende koşturmak için.
Hedef: AŞAMA 1–4 + etkileşim analizi + yayına hazır statik site. GNINA (CNN
yeniden skorlama) bu yolda **yok**; sebebi ve sonucu aşağıda yazıyor.

## Neden WSL2, neden doğrudan Windows değil

İki somut sebep, ikisi de kodun içinde:

- `src/config.py` — AutoDock Vina bu sürüm için Windows varlığı
  yayınlamıyor. Sadece Linux ve macOS binary'si var.
- `src/common.py` — ligand başına **sert zaman aşımı** `fork` gerektiriyor.
  Windows'ta `fork` olmadığı için takılan bir ligandı kesemiyoruz; kod bunu
  zaten "bu platformda fork yok" diye uyarıyor. AŞAMA 4'ün saatlerce tek bir
  ligandda asılı kalmasının önüne geçen şey tam olarak o zaman aşımı.

WSL2 bu ikisini de çözüyor ve **tek satır kod değişmiyor** — mevcut Linux
binary'si olduğu gibi çalışıyor.

Windows'ta `00_setup.py` koşarsan açık bir hata verip buraya yönlendirir;
sessizce yanlış binary indirmez.

## Bu makinede ne kadar sürer

Senin makinen: **Intel i7-5500U, 2 çekirdek / 4 iş parçacığı, 16 GB RAM.**

| Aşama | Süre (tahmin) |
|---|---|
| 0 — kurulum (paketler + Vina ~4 MB) | 10–20 dk |
| 1–3 — veri, ADMET, D-MPNN | 20–50 dk |
| **4 — docking (143 ligand, 2 worker)** | **3–6 saat** |
| 5 — PLIP etkileşim analizi (CNN yok) | 10–25 dk |
| 6–7 — konsensüs + statik site | 1–2 dk |

Bunlar **ölçüm değil tahmin**: bu pipeline gerçek donanımda henüz
koşmadı. 5500U 15 W'lık bir ultrabook yongası ve dizüstünde termal kısılma
var, o yüzden aralık geniş tutuldu.

Akşam başlat, sabah bitmiş olur. **Yarıda kesilirse kayıp yok:** poz
önbelleği tamamlanan her ligandı `.stamp` dosyasıyla işaretliyor, kaldığı
yerden devam ediyor.

## Kurulum

### 1. WSL2 + Ubuntu

PowerShell'i **yönetici olarak** aç:

```powershell
wsl --install -d Ubuntu
```

Bilgisayarı yeniden başlat. Ubuntu ilk açılışta kullanıcı adı ve şifre
ister — bu şifre `sudo` için, Windows şifrenden bağımsız.

Zaten WSL kuruluysa sürümü doğrula (WSL **2** olmalı):

```powershell
wsl -l -v
```

### 2. Projeyi Linux tarafına koy

Önemli: projeyi `/mnt/c/...` altında **tutma**. Windows dosya sistemine WSL
üzerinden erişim yavaştır ve AŞAMA 4 binlerce küçük dosya yazıyor; bu
farkı saatlerce hissedersin. Linux ev dizinine koy.

Ubuntu terminalinde:

```bash
# Depo herkese acik; zip indirip tasimaya gerek yok.
git clone --depth 1 https://github.com/Kursat1350/denizel-dogal-urun-taramasi.git ~/GBM
cd ~/GBM
```

### 3. Tek komutla kur ve koştur

```bash
cd ~/GBM
bash yerel_kur.sh --smoke
```

`--smoke` az molekül ve az epoch ile tüm akışı birkaç dakikada deneyen
duman testi. **Önce bunu koş.** Akış temizse tam koşuma geç:

```bash
bash yerel_kur.sh
```

Yalnızca kurulum istiyorsan: `bash yerel_kur.sh --sadece-kur`

### 4. CMNPD girdi dosyası

AŞAMA 1 ligand kütüphanesini istiyor. `~/GBM/input/` klasörüne koy
(dosyayı https://www.cmnpd.org → Downloads adresinden al). AŞAMA 0 dosyayı
bulamazsa nereye koyacağını yazar.

## GNINA'sız mod ne demek

`ONKO_GNINA=0` (ya da `--gnina-yok`) verildiğinde:

- 1.9 GB'lık GNINA binary'si **indirilmez**
- CNN yeniden skorlama **yapılmaz**
- **AŞAMA 5 atlanmaz** — PLIP etkileşim analizi salt CPU'dur ve koşar.
  GPU'suz bir makinede o aşamanın en değerli çıktısı zaten bu: anahtar cep
  kalıntılarıyla temas haritası.
- AŞAMA 6 konsensüsü yalnızca mevcut bileşenlerle kurar (bu davranış
  zaten vardı: eksik bileşen otomatik dışarıda bırakılır, eksik bileşeni
  olan satırlar cezalandırılmaz)
- AŞAMA 7 yayınlanan sayfaya **"CNN yeniden skorlama YAPILMADI"** satırını
  sebebiyle birlikte yazar

Bilimsel olarak bu bir eksiltmedir, gizlenmiyor. Vina + redocking
doğrulaması (RMSD 1.480 Å) ile biten bir sanal tarama başlı başına
geçerlidir; GNINA bir **iyileştirmedir**, ön koşul değil.

### Sonradan CNN skoru eklemek istersen

GNINA'yı dışarıda, GPU'lu bir yerde tek seferlik koşturup sonucu geri
getirebilirsin. `docking/docking_poses_best.sdf` dosyasını götürüp orada
AŞAMA 5'i koşturman, dönen `<hedef>/results/rescoring_results.csv` dosyasını geri
koyup AŞAMA 6–7'yi tekrar koşturman yeterli:

```bash
python src/run_all.py --only 6 7
```

GPU seçenekleri: Kaggle Notebooks (haftalık ücretsiz GPU kotası), Colab
(defterin başında, etkileşimli olarak), ya da saatlik kiralama (bir
kerelik koşum 1 dolardan az). Bunların hiçbiri şart değil.

## Niçin GTX 850M kullanılamıyor

Makinendeki kart CUDA'lı ama GNINA için zincirin her halkası kırık:
Maxwell nesli CUDA 12'de kullanımdan kaldırılmış durumda, gnina'nın hazır
yapıları yeni mimarileri hedefliyor, 4 GB VRAM sınırda ve gnina
Linux-only olduğu için WSL2'de CUDA geçişi gerekiyor — o kartın sürücü dalı
bunu desteklemiyor. Denemeye değmez; `--gnina-yok` ile devam et.

## Yayınlama

Koşum bitince hedefin `site/` klasörü hazır olur (varsayılan hedefte
`egfr/site/`, eski kurulumlarda düz `site/`):

- `<hedef>/site/index.html` — tek dosya, sunucu gerekmez, çift tıklayıp açılır.
  Arama ve kolon sıralaması tarayıcıda çalışır.
- `<hedef>/site/veri.json` — aynı veri, makine okunur
- `<hedef>/site/figures/` — aşama grafikleri

GitHub Pages'e koymak için: klasörün içeriğini bir depoya al (örnek:
`docs/`), **Settings → Pages → Deploy from branch → /docs**. Birkaç dakikada
yayında olur. **Trafik sınırı yoktur, çünkü sunucuda hesaplama yapılmıyor** —
ziyaretçi sayısı ne olursa olsun maliyet sıfır.

Atıf alabilen bir sürüm için aynı klasörü [zenodo.org](https://zenodo.org)
üzerine yükleyip DOI alabilirsin.

## Sorun giderme

**`sudo: command not found` / apt yok** → WSL2 Ubuntu yerine başka bir
dağıtımdasın. `wsl --install -d Ubuntu` ile Ubuntu kur.

**AŞAMA 0 "KURULUM EKSIK" diyor** → `[DIKKAT]` satırlarını oku; hangi
aşamanın neden kırılacağını adıyla yazar. En sık sebep `input/` içindeki
CMNPD dosyasının olmaması.

**pip kurdu ama paket "YOK" görünüyor** → aynı süreçte yeni kurulan paket
görünmeyebiliyor. Komutu bir daha koştur; binary'ler yeniden indirilmez.

**AŞAMA 4 çok yavaş** → beklenen. İlerleme satırı her ligandda basılır,
60 saniyelik sessizlikten sonra "sürüyor" satırı gelir. Ctrl+C ile kesip
sonra `--from 4` ile devam edebilirsin.

**Disk** → Vina ~4 MB. GNINA'sız modda 1.9 GB'lık indirme hiç olmaz.
Pozlar ve ara dosyalar için ~2–3 GB boş alan yeterli.
