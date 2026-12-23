# Web arayüzü — Colab'a kod yapıştırmadan çalıştırma

Bu klasördeki `app/` bir web arayüzü içerir: bir sayfa açılır, **tuşa basılır**,
tarama başlar. Canlı günlük, ilerleme çubuğu, sonuç tabloları, 3B poz
görüntüleyici ve indirme paketi aynı sayfadadır.

Arayüz **hesap yapmaz.** Butonlar `src/run_all.py`'yi alt süreç olarak koşar,
sekmeler seçili hedefin `results/` klasöründeki dosyaları okur (hedef
"Çalıştır" sekmesinin en üstündeki seçiciden değişir; bkz.
[HEDEFLER.md](HEDEFLER.md)). Yani komut satırıyla ne
yapılıyorsa birebir aynı şey yapılır, aynı dosyalar üretilir, aynı tohumlarla
aynı sonuç çıkar.

---

## Dürüst sınır: hesap bir yerde koşmak zorunda

Tarayıcı docking yapamaz. AutoDock Vina, GNINA (1.28 GB, CUDA), RDKit ve
PyTorch bir Linux makinesinde kurulu olmalı; tam tarama 2 çekirdekte saatler
sürer. Dolayısıyla "siteye girip tuşa basmak" için arkada bir sunucu gerekir.
Üç seçenek var, üçü de bu paketle çalışır:

| Yol | Kalıcı mı | GPU | Maliyet | Kurulum |
|---|---|---|---|---|
| **A. Colab + paylaşım bağlantısı** | hayır (~72 saat, hücre açık kalmalı) | T4 (ücretsiz) | yok | tek hücre |
| **B. Kendi sunucun / kurum makinesi** | evet | varsa | sunucu | Docker tek komut |
| **C. Hugging Face Space** | evet (kalıcı adres) | ücretsiz katmanda yok | ücretsiz / GPU ücretli | depo yükle |

**Öneri:** önce A ile çalıştır (5 dakikada ayakta). Kalıcı bir adres
isteyince B ya da C'ye geç — kod aynı, değişen sadece nerede koştuğu.

---

## A. Ana yol — site + kendi Colab'ın (A56, 23 Aralık 2026)

> **DEĞİŞTİ.** Bu bölüm eskiden Colab'da bir **Gradio arayüzü** açıp
> `gradio.live` bağlantısı veriyordu. Arat'ın 23 Aralık kararıyla o yol
> bırakıldı: arayüz **kullanıcı yolundan tamamen kalktı**, ana yol sitenin
> kendi sayfası oldu. Aşağıdaki B ve C bölümleri (kendi sunucun / kendi
> bilgisayarın) aynı arayüzü hâlâ kullanıyor; kod silinmedi.

1. <https://onkosilico.me> sayfasında hedefini seç, moleküllerini gir,
   **İşi bırak** de. Moleküller **senin tarayıcında** AES-256-GCM ile
   şifrelenir; şifre anahtarı sunucuya **hiç gitmez**.
2. Sayfa sana bir **eşleştirme dizesi** verir (`KOD.ANAHTAR`).
   `notebooks/BASLA.ipynb` defterini aç, **tek hücreyi** çalıştır (▶) ve o
   dizeyi istenen **gizli kutuya** yapıştır. Hücre kodu GitHub'dan indirir,
   işi bulur, senin Colab'ında koşturur ve sonucu şifreli geri gönderir.
   Yapıştırılacak başka kod yoktur.
   * **ÖNİZLEME:** sunucu tarafı henüz dağıtılmadı; bu yol gerçek
     Cloudflare'a, gerçek tarayıcıya ve gerçek Colab'a karşı **hiç
     denenmedi**.
   * **Google Drive'a HİÇ bağlanılmaz.** İşçi defterinde Drive'a bağlanma
     yolu bile yok. Sonuçlar bu Colab oturumunda durur ve siteye şifreli
     gönderilir; oturum kapanınca buradaki kopya silinir. Sonucunu kalıcı
     istiyorsan sitedeki sayfadan indir.
   * **GPU yoksa** hücre bunu **büyük, çerçeveli ve kırmızı** bir uyarı
     olarak yazar (Colab'da renkli kutu), iki seçenek verir — GPU iste
     (Runtime → Change runtime type), ya da aşama 5'i atla — ve uyarıyı
     arayüz bağlantısının hemen üstünde **bir kez daha** gösterir. Aynı
     uyarı arayüz sayfasının da en üstünde durur. Aşama 1-4 normal
     çalışır; yalnızca aşama 5 (GNINA ile yeniden puanlama) yavaşlar.
3. İlerlemeyi **sitedeki sayfadan** izlersin: işçi her aşamada şifreli bir
   ilerleme notu bırakır, sayfa onu senin tarayıcında çözer. Colab hücresinin
   altında da aynı günlük akar.
4. **Hücre çalışır durumda kalmalı** — iş onun içinde koşar. Hücreyi
   durdurursan işçi de durur ve sayfa "işçiden haber yok" der. İşi iptal
   etmek istersen sayfadan **İptal** de; işçi kendiliğinden durur.

**Eşleştirme dizesi bir paroladır:** onu gören herkes içeriği açabilir,
kaybolursa içeriği kimse geri getiremez. Bu yüzden defter dizeyi forma
değil **gizli bir kutuya** sorar — form alanı olsaydı defteri kaydettiğinde
anahtar da kaydedilirdi.

---

## B. Kendi sunucunda (kalıcı)

```bash
docker build -t gbm-arayuz -f app/Dockerfile .
docker run -d --restart unless-stopped -p 7860:7860 \
    -v /veri/OnkoSilico:/veri -e ONKO_ROOT=/veri \
    --gpus all gbm-arayuz
```

* `-v` ile **kalıcı depolama bağla**, yoksa konteyner silinince sonuçlar gider.
* `--gpus all` yoksa AŞAMA 0-4 ve 6 çalışır, **AŞAMA 5 (GNINA) atlanır.**
* Dockerfile'daki `CMD` kimlik doğrulamayı kapalı bırakır (`--acik`), çünkü
  normalde önünde nginx/Cloudflare Access gibi bir katman olur. **Doğrudan
  internete açıyorsan** `--acik`'ı çıkar ve konteyneri
  `-e ONKO_KULLANICI=... -e ONKO_SIFRE=...` ile (ikisi birden) çalıştır.

Docker'sız, doğrudan:

```bash
pip install -r app/requirements.txt
ONKO_ROOT=/veri/OnkoSilico python app/arayuz.py --adres 0.0.0.0
```

### Bayraklar

| Bayrak | Ne yapar |
|---|---|
| `--kok <yol>` | proje klasörü (`ONKO_ROOT`) |
| `--port 7860` | dinlenecek port |
| `--adres 0.0.0.0` | aynı ağdaki herkes erişsin |
| `--paylas` | geçici herkese açık bağlantı (`*.gradio.live`) |
| `--kullanici` / `--sifre` | giriş iste (ikisi birden; ya da `ONKO_KULLANICI` + `ONKO_SIFRE`). Verilmezse giriş sorulmaz |
| `--acik` | giriş sorma. Artık varsayılan zaten şifresiz; bayrak eski komutlar bozulmasın diye duruyor |

---

## Giriş bilgileri (isteğe bağlı)

**Varsayılan: şifre yok.** Bu arayüz artık yalnızca **kendi sunucunda ya da
kendi bilgisayarında** açılıyor (B ve C bölümleri); A56'dan beri Colab'da
açılmıyor, yani varsayılan olarak dışarıya kapalıdır — `--paylas`
vermedikçe yalnızca o makineden erişilir.

Şifre istersen sunucuyu başlatmadan önce **iki** ortam değişkeni ver:

```
ONKO_KULLANICI=<kullanıcı adın>
ONKO_SIFRE=<şifren>
```

(ya da `--kullanici` / `--sifre`; ama komut satırına yazılan şifre kabuk
geçmişinde kalır, ortam değişkeni daha iyidir). **İkisini birden** vermezsen
sunucu başlamaz: yalnız biri verilirse sessizce şifresiz çalışmak,
şifre koyduğunu sanan kişiyi korumasız bırakırdı. Büyük/küçük harf ve
fazla boşluk farkı önemsenmez.

**Bilgiyi koda, belgeye ya da depoya yazma.** Depo herkese açık; oraya yazılan
her şeyi herkes okur (ve git geçmişinde sonsuza kadar kalır).

**Şifresiz kullanmanın bedeli (bilerek kabul edildi):** bağlantıyı bilen
herkes o oturumda koşu başlatabilir ve dosya yükleyebilir. Bağlantıyı yalnız
güvendiğin kişilerle paylaş. Arayüz, şifresiz ve dışarıya açıkken bunu
konsola yazar.

**Eski şifre hakkında:** 9-18 Aralık 2026 arasında bir kullanıcı adı ve şifre
bu depoda düz metin olarak yazılıydı ve git geçmişinde hâlâ duruyor. Artık
hiçbir yerde kullanılmıyor. Aynı şifreyi başka bir yerde kullandıysan onu
değiştir.

---

## C. Hugging Face Space (kalıcı adres)

1. Yeni Space → **Docker** → boş şablon.
2. Depoya `src/`, `app/` ve `app/Dockerfile`'ı (kök dizine `Dockerfile` adıyla)
   koy. Space 7860 portunu kendisi yayınlar.
3. Space ayarlarından kalıcı disk ekle ve `ONKO_ROOT`'u oraya işaret et.

**Ücretsiz katmanın gerçeği:** 2 vCPU, GPU yok, 48 saat hareketsizlikten sonra
uyku. Bu, sonuçları göstermek ve duman testi koşturmak için yeterlidir; tam
docking ve AŞAMA 5 için ücretli GPU donanımı gerekir. Ücretsiz katmanda
arayüzü bir **sonuç vitrini** gibi kullanmak (Colab'da koşup `<hedef>/results/`
klasörünü oraya kopyalamak) tamamen çalışır.

---

## Arayüzde ne var

### Çalıştır
* **TÜM TARAMAYI BAŞLAT (0→6)** — kurulum dahil tam koşu. Saatler sürer.
* **Duman testi** — 300 molekül, 5 epoch, exhaustiveness 4. Sonuç üretmek için
  değil, boruların bağlı olduğunu doğrulamak için; 10-20 dakika.
* **Kaldığı yerden devam et** — `logs/*_summary.json` dosyalarına bakar, ilk
  eksik aşamadan başlar.
* **DURDUR** — süreç **ağacını** öldürür (Vina dahil). Tamamlanmış pozlar
  önbellekte kalır; yeniden başlatınca kaldığı yerden devam eder.
* **Hazır deneme kütüphanesi** — `ornek_kutuphaneler/` içindeki 10, 50,
  250 ya da 1000 moleküllük kümelerden birini `input/` içine kopyalar.
  Hiçbir şey indirmeden koşu başlatmak için. Kümeler iç içedir (10'luk
  küme 50'liğin içindedir) ve seçimleri sabittir, rastgele değil. **Bir
  sonuç değildirler**; boru hattını denemek ve süre ölçmek içindir.
* **Bileşik kütüphanesi yükle** — CMNPD dosyasını `input/` içine koyar.
* **Tek tek aşama seç** — ileri düzey; aşamalar birbirinin çıktısına bağlıdır.

### Aynı kişi, başka cihaz

Çalışma alanı anahtarı tarayıcıda durur, yani ikinci cihaza kendiliğinden
geçmez. İki yol var:

* **Adresi taşı.** Adres çubuğunda `?alan=<anahtar>` yazar. O adresi öteki
  cihazda açmak aynı alana girmeye yeter.
* **Google Drive kipindeysen hiçbir şey yapma.** Sonuçlar Drive'a
  yazılıyorsa kurulum tek kişiye aittir; arayüz **tek kişilik kipte**
  çalışır ve bağlantıyı açan herkes aynı çalışma alanına düşer. Bunun
  diğer yüzü: bağlantıyı verdiğin kişi de aynı alanı görür. Ayrı alanlar
  istiyorsan `ONKO_TEK_ALAN=0` ile kapatırsın; Drive dışı bir kurulumda
  `ONKO_TEK_ALAN=1` ile açarsın.

Sayfayı kapatabilirsin: koşu **sunucuda** devam eder, geri döndüğünde aynı
durumu görürsün. Aynı anda kaç koşu yapılacağı sınırlıdır (varsayılan **1**;
docking zaten bütün çekirdekleri doldurur) — ama **istek reddedilmez**:
sıraya girer, kaçıncı sırada olduğun yazılır ve sıra gelince kendiliğinden
başlar. Vazgeçersen DURDUR kuyruktaki isteği iptal eder; hiçbir hesap
başlamadığı için kaybedilen iş olmaz.

### Colab oturumu kapanırsa

Colab oturumları haber vermeden kapanabilir: boşta kalma zaman aşımı,
12 saat sınırı, sekmenin kapanması. Google ölçütleri yayımlamıyor, yani
**kapanmayı engelleyemiyoruz** — ve oturumu yapay olarak canlı tutan
hilelere bilerek başvurmuyoruz (bu, ücretsiz katmanda oturumun
sonlandırılmasına yol açabilir). Bunun yerine araç kapanmaya **dayanıklı**:

* Tamamlanan her yerleştirme (aşama 4) anında diske yazılır ve bir daha
  hesaplanmaz.
* Yeniden puanlama (aşama 5) 25 pozluk parçalar hâlinde kaydedilir;
  yeniden başlattığında biten parçalar tekrar koşmaz. Etkileşim analizi de
  ligand ligand saklanır.
* Ayarları değiştirirsen (hedef, reseptör, puanlama kipi) eski kayıtlar
  **yok sayılır** ve hesap yeniden yapılır. Ekranda "ayarlar değiştiği
  için yok sayılan ara kayıt" diye yazar.
* Her birkaç ligandta bir `results/..._kismi.csv` dosyaları yazılır: iş
  bitmeden de elinde bir tablo olur.

**Sonuçları Drive'a yazmıyorsan**, koşu sürerken ekranda "şimdi indir"
kutusu çıkar ve hemen altındaki düğme devam paketini verir. O zip'i yeni
bir oturumda yükleyip kaldığın yerden devam edersin. Drive kipinde böyle
bir uyarı yoktur; dosyalar zaten yerinde kalır.

**Kendiliğinden indirme (varsayılan kapalı).** Aynı yerdeki *"Sonuç
tablolarını kendiliğinden indir"* kutusunu işaretlersen, tablolarda
değişiklik oldukça küçük bir zip kendiliğinden iner. İnen şey **devam
paketi değil**, yalnızca sonuç tabloları: ölçüldü, aynı veride devam
paketi 4,7 MB iken tablolar 89 KB; büyük paketi on dakikada bir indirtmek
yavaş ve gereksiz olurdu. Bilmen gerekenler: **sekme açık kalmalı**;
tarayıcın "bu site birden fazla dosya indirmek istiyor" diye izin
sorabilir ve izin vermezsen sessizce hiçbir şey inmez; aynı içerik iki kez
inmez. **Kaldığın yerden devam etmek için** hâlâ devam paketini elle
indirmen gerekir — pozlar orada ve onlar büyük.

**GPU'yu yalnızca gereken aşamada kullanmak** istersen: standart çalışma
zamanında aşama 1-4'ü koştur, devam paketini indir, *Runtime → Change
runtime type → GPU*, paketi yükle, aşama 5-7'yi koştur. Çalışma zamanını
değiştirmek oturumu sıfırlar, o yüzden paketi önce indir. Web arayüzü hiç
açmadan, doğrudan hücre içinde koşturmak için
`notebooks/DEFTERDEN_KOSTUR.ipynb` defteri bu sırayı adım adım yapar.

### "Bu iş ne kadar sürer?" — sayı nereden geliyor

Üçüncü adımdaki "Tahmini süre" satırı üç halden birini söyler ve
hangisinde olduğunu **açıkça yazar**:

1. **Bu makinede ölçüldü.** En güvenilir hâl. Daha önce burada koşan bir
   iş ligand başına kaç saniye sürdüğünü `hiz.json` dosyasına yazmıştır
   (`src/hiz_kaydi.py`); sayı oradan geliyor.
2. **Başka bir makinede ölçüldü.** Henüz burada koşan iş yok, bu yüzden
   `config.YERLESTIRME_SANIYE_PER_LIGAND` kullanılıyor: 10 Aralık
   2026'da başka bir bilgisayarda (4 paralel iş) ölçülmüş gerçek bir
   değer. Colab'da daha az çekirdek verilirse iş daha uzun sürer; ekran
   bunu uyarı olarak yazar.
3. **Hiç ölçüm yok.** O zaman **sayı verilmez**. Uydurulmuş bir süre
   yazmıyoruz.

Ölçüm her koşuda kendiliğinden güncellenir; senin bir şey yapman
gerekmez. Dosyada molekül, SMILES ya da dosya adı **yoktur** — yalnızca
saniye, ligand sayısı, paralel iş sayısı ve işletim sistemi türü — ve
hiçbir yere gönderilmez.

### Yerleştirme bütçesi
Kalabalıkta herkesi sıraya dizip bekletmek tek çözüm değil: sunucu, bir
**kuyruk turunda** üstlendiği toplam yerleştirme sayısını (varsayılan 50)
etkin çalışma alanlarına böler. Böylece kuyruk, kaç kişi beklerse beklesin
yaklaşık aynı sürede bir tur atar — bekleme süresi kullanıcı sayısıyla
büyümez.

| etkin alan | koşuma düşen yerleştirme | süre |
|---|---|---|
| 1 | 50 | ~73 dk |
| 2 | 25 | ~36 dk |
| 4 | 12 | ~18 dk |
| 8 | 6 | ~9 dk |
| 10+ | 5 (taban) | ~7 dk |

Taban 5'tir: kaç kişi olursa olsun kimseye bundan azı verilmez. Taban
yüzünden bütçe yetmezse fazlası **kuyruğa** kalır — iki mekanizma
birbirinin yerine değil, arka arkaya çalışır. **Tek kullanıcı varken
davranış hiç değişmez** (50, bugünkü tavanın aynısı).

Bütçe senin ligandlarından azsa en iyileri yerleştirilir ve **kaçının
dışarıda kaldığı günlükte sayıyla yazar**:

> `SUNUCU YOĞUN: bütçe olmasa 20 molekül yerleştirilecekti; bu koşumda 12
> tanesi yerleştiriliyor, 8 tanesi yerleştirilmiyor. Moleküller SİLİNMEDİ
> — sunucu boşaldığında aynı ligandlarla yeniden koşarsan hepsi
> yerleştirilir.`

Kapatmak için `--butce 0`: o zaman herkes tüm ligandlarını yerleştirir ve
kalabalık kuyrukta bekler.

#### Yerleştirme kipi — bütçe yerine beklemeyi seçmek
`--butce 0` **tüm sunucuyu** kuyruk kipine alır; bu operatörün kararıdır.
Tek tek araştırmacı ise Çalıştır sekmesindeki **Yerleştirme kipi**
seçeneğiyle kendi koşusu için karar verir:

* **Hızlı** (varsayılan) — hemen sıra alırsın; ligand sayın bütçeden
  çoksa en iyileri yerleştirilir.
* **Tam** — bütçe uygulanmaz, **hepsi** yerleştirilir. Karşılığı bekleme:
  kuyruğa giren her istek senden önce koşar, koşun ancak sunucu
  boşaldığında başlar.

Tam kip kimseden yerleştirme çalmaz; bedelini sadece kendi beklemesiyle
öder. Buna karşılık sunucu hiç boşalmazsa koşu hiç başlamayabilir — ekranda
bunu açıkça yazıyoruz ve DURDUR'a basıp Hızlı kipe dönmek her an mümkün
(hiçbir hesap başlamadığı için kaybedilen iş olmaz). İki Tam istek
birbirini kilitlemez, aralarında sırayla koşarlar.

**Dikkat — kısılan şey bileşik sayısı değil, yerleştirme sayısı.** Ölçülen
ilişki sezgisel değil: 50 bileşik "kontrol kipi"ne düşüp **hepsi**
yerleştirilirken, 200 bileşik "tarama kipi"nde yalnızca en iyi 20'si
yerleştirilir. Yani 4 kullanıcı × 50 bileşik (104 yerleştirme), 1 kullanıcı
× 200 bileşikten (20 yerleştirme) **beş kat** pahalıdır. Girdi sayısını
kısmak yükü doğru ölçmez.

**Canlı doğrulama satırları** sağdaki tablodadır: pipeline'ın bastığı her
`> etiket : değer [OK]` satırı oraya düşer. "Takıldı mı, çalışıyor mu"
sorusunun cevabı burada — 45 saniyeden uzun sessizlikte arayüz zaten
"çalışıyor, uzun bir adımda" yazar.

### Çalışma alanı (çok kullanıcılı)
Sayfanın en üstündeki **👤 Çalışma alanın** panelinde 16 haneli bir
**alan anahtarı** vardır. Her tarayıcı kendi alanını alır ve anahtar
tarayıcıda saklanır; sayfayı kapatıp açsan da, sunucu yeniden başlasa da
aynı alana dönersin.

Alan = kendi `ONKO_ROOT`'u olan klasör (`alanlar/<anahtar>/`). İçinde senin
yüklediğin ligandlar, ara dosyalar, modeller, sonuçlar ve günlükler durur.
Bunun pratik karşılığı:

* başka bir araştırmacının koşusu **senin sonuçlarının üzerine yazamaz**,
* onun sekmelerinde **senin verin görünmez**,
* **hedef protein bile alana özeldir**: sen VEGFR2'ye geçersen başkasının
  ekranı EGFR'de kalır.

Paylaşılan tek şey `bin/` (vina/gnina ikilileri) — kullanıcıya göre
değişmez ve GNINA 1.9 GB'tır.

**Anahtarını bir yere yaz.** Başka bir bilgisayardan kutuya yapıştırıp
"Alana geç" dersen aynı alana dönersin. **Yeni boş alan aç** yeni bir
anahtar üretir; eski alan diskte durur, anahtarıyla geri dönülür.

> ⚠️ Alan anahtarı bir **şifre değildir**: anahtarı bilen o alanın içeriğini
> görür. Alanlar birbirinden ayrıdır, ama anahtarını paylaşırsan alanını da
> paylaşırsın. Siteye girişi hâlâ aşağıdaki kullanıcı adı/şifre korur.

### Paylaşılan önbellek (hedefe bağlı hesaplar)
Aynı hedefle çalışan alanlar, **kullanıcının bileşiklerinden bağımsız**
olan işi bir kez yapar ve paylaşır:

| grup | aşama | paylaşılan |
|---|---|---|
| `chembl` | 1 | ChEMBL aktivite indirmesi (EGFR için ~6,5 dk) |
| `bbb` | 2 | B3DB eğitim seti + BBB RF modeli — **hedeften bağımsız**, hedefler arasında da paylaşılır |
| `model` | 3 | chemprop bölmesi + eğitilmiş D-MPNN (aşamanın en pahalı adımı) |
| `yapi` | 4 | PDB indirmesi, hazırlanmış reseptör, doğrulanmış redocking |
| `konformer` | 2 | 3B konformerler (ETKDGv3+MMFF94) — **senin molekülünden türer, bu yüzden varsayılan olarak paylaşılmaz** |

Önbellek **sunucu kökünde** durur (`onbellek/`), `bin/` gibi. Günlükte
`ONBELLEK <grup>` satırı, bir işin o an mı hesaplandığını yoksa paylaşılan
bir girdiden mi geldiğini söyler. Kapatmak için `ONKO_ONBELLEK=0`.

**Kullanıcıya ait hiçbir dosya önbelleğe girmez.** Bileşik kütüphanesinden
türeyen her şey (`cmnpd_*`, `bbb_filtered_*`, `dl_selected_candidates`,
docking sonuçları) çalışma alanında kalır. İki savunma var: grup tanımları
dosyaları tek tek sayar, ve yayınlama yasak desene uyan bir dosya görürse
grubu tümden reddeder.

**Yanlış önbellek kullanılmaz.** Her grubun parmak izinde sonucu değiştiren
şeyler var — hedef kimliği, **eğitim verisinin içerik özeti**, bölme tohumu,
dönem sayısı, kütüphane sürümleri. Biri değişirse girdi tutmaz ve hesap
normal yolla yapılır. Bozuk ya da eksik bir girdi **kısmen** kullanılmaz.

#### Konformer önbelleği: tek istisna, ve neden varsayılan kapalı
3B konformer üretimi molekül başına saniyeler sürer (ölçüm: 20 molekül /
67 s; 200 molekülde ~11 dakika). Aynı dosyayla ikinci koşu bunu boşa öder,
bu yüzden önbelleğe alınır — ama bu grubun girdisi **senin kendi
kütüphanen**. Paylaşılan dizin sunucu kökündedir ve o diski okuyabilen
herkes içindekini görür; çalışma alanlarının bütün varlık sebebi
"ligandların yalnızca senin alanında" sözüydü.

Bu yüzden konformerler **varsayılan olarak alanın kendi dizinine** yazılır
(`<alan>/onbellek-ozel/`): aynı kullanıcı aynı dosyayla yeniden koştuğunda
bedava, ama kimse kimsenin molekülünü görmez. Kartta `konformer*` yıldızla
işaretlenir.

Yalnızca **açık** kütüphanelerle çalışılan bir kurulumda operatör paylaşımı
açabilir:

```
ONKO_ONBELLEK_LIGAND=1
```

O zaman aynı dosyayı yükleyen iki araştırmacı 3B üretimini bir kez öder
(ölçüm: 1 dk 21 s → 10 s). **Bunu açmak, kullanıcıların molekül kümelerini
sunucu diskinde paylaşıma sokmak demektir** — kimin yüklediği bir
kütüphanenin açık veri olduğuna karar veren siz oluyorsunuz.

Anahtar, süzülmüş kümenin **(kimlik, SMILES) özetidir**; dosya özeti
*değil*. Sebep ölçüldü: aynı girdiyle iki kez koşan aşama 2, `bbb_prob`
kolonuna 16. anlamlı hanede farklı değer yazıyor (RandomForest tahmininin
ağaç toplamında kayan nokta sırası değişiyor). Dosya özeti bu yüzden her
koşuda değişiyor, yani önbellek hiç tutmuyor ama diski doldurup duruyordu.
Geri alınan SDF ayrıca **ölçülerek** doğrulanır: içindeki kimlikler bu
koşunun kümesinde değilse önbellek bırakılır ve 3B yeniden üretilir.

### Disk temizliği
İki şey diskte birikir: hiç silinmeyen **çalışma alanları** ve parmak izi
değişince yerinde kalan **önbellek girdileri**. Sunucu açılışta kaç tane
biriktiğini ve kaç MB tuttuğunu yazar — ama **hiçbir şeyi silmez**.

```
python app/temizlik.py                  # yalnızca rapor
python app/temizlik.py --gun 90         # 90 günden eski alanlar
python app/temizlik.py --uygula         # GERÇEKTEN sil (geri alınamaz)
python app/temizlik.py --yalniz-onbellek --uygula
```

Silme kararı bilerek operatöre bırakıldı: alanın içindeki şey bir
araştırmacının **saatler süren** koşusunun sonucu, hesabı yok, e-postası
yok, yedeği yok. Yanlış silinen geri gelmiyor ve kimseye haber
verilemiyor.

Korumalar kodda: yalnızca alan anahtarı desenine (`[0-9a-f]{8,64}`) uyan
dizinler silinebilir (`.tarayici_siri` asla), künyesi okunamayan — yani
**yaşı bilinmeyen** — alan silinmez, ve önbellek girdisinin yaşı dosya
tarihinden değil **son kullanım izinden** ölçülür (önbellekten okumak
dosyalara dokunmaz; dosya tarihine bakan bir temizlik her koşuda
kullanılan bir girdiyi de silerdi).

### Hata bildirimi (Sentry) — varsayılan KAPALI

Çok kullanıcılı sunucuda bir koşu çöktüğünde bugüne kadar olan şey şu:
kullanıcı "çalışmadı" diyor, sebep yalnızca sunucunun log dosyasında
duruyor, o log'a bakan kişi hatayı bilmiyorsa aramıyor.

Sunucu her açılışta durumunu basıyor:

```
  hata bildirimi : KAPALI (ONKO_SENTRY_DSN tanimli degil) -- cokme
                   ayrintilari yalnizca sunucu log'unda kalir
```

**Neden varsayılan kapalı:** bu sunucunun taşıdığı veri araştırmacının
kendi molekül kütüphanesi. Yayınlanmamış bir ligand listesi üçüncü bir
servise kazara giderse geri alınamaz. (Konformer önbelleğinde de paylaşımı
aynı sebeple kapalı tuttuk.)

Açmak — **sunucuyu işleten kişinin kararı, kullanıcının değil:**

```bash
pip install sentry-sdk
export ONKO_SENTRY_DSN="https://...@...ingest.sentry.io/..."
export ONKO_SENTRY_ORTAM="uretim"      # isteğe bağlı, varsayılan "yerel"
```

Student Pack'teki Sentry teklifi bu iş için fazlasıyla yeterli.

**Gereken tek şey DSN.** Sentry'nin "agent handoff" akışı (tek kullanımlık
`sntryh_...` kodu + `curl -fsSL https://cli.sentry.dev/install | SENTRY_HANDOFF=... bash`)
bu proje için **gerekmiyor**: `app/hata_bildirimi.py` yalnızca
`ONKO_SENTRY_DSN` okuyor, Sentry CLI'ye ya da hesaba bağlanmıyor. DSN'i
Sentry'de **Settings → Projects → <proje> → Client Keys (DSN)** altından
kopyalaman yeterli.

Bu yol ayrıca daha güvenli, iki sebeple:

1. O komut, uzaktaki bir betiği **incelemeden doğrudan kabuğa boşaltıyor**
   (`| bash`). Sentry'den geldiği için büyük ihtimalle temizdir, ama
   "büyük ihtimalle" bir betiğin ne yapacağını bilmekle aynı şey değil.
2. Handoff kodu **hesaba giriş yetkisi** taşır; DSN taşımaz. DSN zaten
   istemci tarafında bulunmak üzere tasarlanmıştır — sızarsa birileri
   projene **sahte hata gönderebilir**, ama hesabını okuyamaz. Yanlışlıkla
   bir log'a ya da commit'e düşerse aradaki fark budur.

DSN'i yine de depoya yazma: ortam değişkeni olarak ver.

**Açıkken bile gönderilMEYENLER** — `app/hata_bildirimi.py` bunu kodda
zorluyor, ayara bırakmıyor:

| Ne | Neden |
|---|---|
| Yerel değişkenler | Sızıntının asıl yolu: çökme anındaki `smiles`, `df`, `kept` değişkenleri |
| PII (kullanıcı adı, IP, çerez) | `send_default_pii=False` |
| Çalışma alanı anahtarı | Anahtar o alana erişim demek; raporda durması alanı dışarı açardı |
| Ev dizini yolları | `C:\Users\<ad>`, `/home/<ad>` maskeleniyor; yoksa her yığın izi adı taşırdı |
| Performans/profil verisi | `traces_sample_rate=0`, `profiles_sample_rate=0` |

Temizlik başarısız olursa olay **hiç gönderilmiyor** — "belki
temizlenmiştir" diye göndermek bu modülün varlık sebebine aykırı.

**Sınır, dürüstçe:** Sentry'ye giden şey *istisnalar* ve ERROR seviyesindeki
log kayıtları. Bir aşamanın sıfırdan farklı bir çıkış koduyla bitmesi bir
istisna değil, o yüzden Sentry'ye **gitmez** — o zaten koşu log'unda ve
arayüzde görünüyor. Bu entegrasyon canlı bir Sentry hesabına karşı
denenmedi; `ONKO_SENTRY_DSN` olmadan kapalı olduğu, açıldığında ne
göndermediği ve kurulu değilken çökmediği 53 denetimle sınanıyor
(`tests/test_hata_bildirimi.py`).

### Küçük girdide "konsensüs hesaplanamaz"
Konsensüs skoru **göreli** bir ölçüdür: bir molekülün diğer moleküllere
göre yerini söyler. 1-2 molekülle ya da bütün skorların aynı olduğu bir
kümeyle kıyaslanacak bir şey yoktur, yani skor **tanımsızdır**.

Aşama 6 bu durumda **çökmez**: `KONSENSUS Z-SKORU: HESAPLANAMAZ` yazar,
sebebini söyler, `consensus_z` kolonunu **boş** bırakır (`0.000` değil —
sıfır "ortalama" gibi okunur, oysa anlamı "yok") ve sıralamayı **mutlak**
çapaya, Vina afinitesine (kcal/mol) göre yapar. Rapor, özet JSON ve
yayınlanan site aynı uyarıyı taşır.

Mutlak değerlendirme her molekül sayısında geçerlidir: kcal/mol ve pozitif
kontrolle (EGFR'de Erlotinib) kıyas. Tek ligandla koşuyorsan okunacak şey
odur.

Bileşen kolonları **hiç yoksa** aşama hâlâ hata verir ve eksik kolonları
sayar — o durumda gerçekten önceki aşamaların çıktısı yoktur.

### Sonuçlar
En üstte **protokol doğrulaması** durur: redocking RMSD'si. Bu test geçmeden
hiçbir skor yorumlanmamalıdır, bu yüzden en görünür yerdedir. Altında aşama
durumu, tablolar ve zip indirme var. Çok kolonlu tablolar ekranda kırpılır —
kaç kolonun gizlendiği açıkça yazılır, tam dosya her zaman zip'tedir.

### 3B poz
Docking'in bulduğu en iyi poz, cebin ligandın 16 Å yakınındaki kısmıyla
birlikte. Hidrojenler varsayılan olarak gizlidir (ağır atom iskeleti okunsun
diye), "H göster" ile açılır. Kilit cep rezidülerine temas edenler isimle
listelenir.

### Çapraz hedef

Tamamlanmış **farklı hedef koşumlarını** bir arada okur. İki soruyu aynı
mekanizmayla yanıtlar; fark niyettedir, hesapta değil.

**1) Polifarmakoloji kesişimi.** Birden fazla hedefte üst sıraya giren ortak
denizel adaylar. Glioblastomada tek hedefi inhibe etmek çoğu zaman yetmiyor:
bypass yolakları devreye giriyor. En az iki hedefin 6. aşamaya kadar koşmuş
olması gerekir. Tablo her ortak aday için kaç hedefte göründüğünü, her
hedefteki sırasını, referans ilaçtan farkını ve **bulunduğu her hedefte o
hedefin referans ilacını geçip geçmediğini** gösterir.

**2) Yan hedef (off-target) işareti.** Beyin içi yan hedeflerde (AChE, MAO-B)
de sıkı bağlanan adaylar. **Hiçbiri silinmez**, yalnızca işaretlenir: bir
adayı yan hedef uyarısı yüzünden ham veriden atmak, araştırmacının
göremediği bir karar vermek olurdu. Eşik 0.0 kcal/mol = "yan hedefin kendi
referans ilacıyla aynı ya da daha iyi"; kaydırıcıyla gevşetilebilir.

Aynı işaretleme **6. aşamada otomatik** olarak da koşar: yan hedefin
tamamlanmış koşumu varsa `consensus_ranking.csv` dosyasına
`yan_hedef_uyari` ve `yan_hedef_liste` kolonları eklenir, yayınlanan
sitede satırlar ⚠ ile işaretlenir ve **"Yan hedef uyarısı olanları gizle"**
onay kutusuyla tek tıkla süzülür. Hangi yan hedeflere bakılacağı
`ONKO_YAN_HEDEF` ile değiştirilebilir (varsayılan `ache,maob`);
`python src/06_consensus_ranking.py --yan-hedef-yok` ile kapatılır.

> **Dürüst sınır.** Vina afiniteleri **farklı reseptörler arasında doğrudan
> kıyaslanamaz**: skor, cebin hacmine ve atom sayısına göre sistematik olarak
> kayar. Bu yüzden bu sekmedeki hiçbir kıyas mutlak kcal/mol farkına
> dayanmaz. Ölçüt, önce her hedefin **kendi referans ilacına göre fark**
> (`ref_delta`), o yoksa **kendi konsensüs sırası**dır; hangisinin
> kullanıldığı her koşuda ekrana yazılır. Yan hedefte referans ilacı yoksa
> o hedef için **uyarı üretilmez** ve sebebi yazılır — uydurma bir eşikle
> "temiz" raporu vermek, hiç bakmamaktan kötüdür.

Komut satırından da çalışır:

```bash
python src/capraz_hedef.py --liste
python src/capraz_hedef.py --kesisim egfr,vegfr2,met --top 50
python src/capraz_hedef.py --yan-hedef egfr --yan ache,maob
```

### Referans ilaç (pozitif kontrol) eşiği

Hedef tanımında klinik bir referans ilaç varsa (EGFR → Erlotinib, VEGFR2 →
Axitinib, c-MET → Crizotinib …), o molekül **%10'luk ön eleme kesmesine
takılmadan** aynı skorlama ve docking sürecinden geçer: aşama 3 onu aday
havuzunun dışında ayrı bir satır olarak ekler, aşama 4 seçimden *sonra*
birleştirir. Böylece ilk %10'a giremediği için sessizce düşen bir eşik
oluşmaz.

Aşama 6 bu eşiği tabloya yazar:

| kolon | anlamı |
|---|---|
| `ref_vina` | referans ilacın Vina afinitesi (eşik) |
| `ref_delta` | aday − referans. **Negatif = referanstan iyi bağlanıyor** |
| `ref_ustunde` | 1/0; kontrol satırının kendisinde boş |

Yayınlanan sitede eşiğin üstündeki satırlar ★ ile işaretlenir ve
**"Yalnızca referanstan iyi bağlananlar"** onay kutusuyla tek tıkla süzülür.

> **Dürüst sınır.** "Referanstan iyi **bağlanıyor**" ile "referanstan iyi
> **ilaç**" aynı şey değildir. Vina skoru seçicilik, kan-beyin bariyeri
> geçişi, farmakokinetik ve toksisite ölçmez; tek bir yapıya ve rijit
> reseptör varsayımına koşulludur.

### Grafikler / Nasıl çalışıyor
`figures/` klasöründeki PNG'ler ve projenin kendi açıklaması: terimler,
kullanılan yazılımlar, üç modelin nasıl eğitildiği.

---

## Bilinen sınırlar

* **GNINA (AŞAMA 5) hâlâ hiç koşmadı.** Son Colab koşusunda CUDA 12
  kütüphaneleri eksikti ve `nvidia-*-cu12` tekerlekleri bunu çözmedi. Arayüz
  bunu gizlemez: AŞAMA 5 atlanırsa "GNINA YOK" yazar ve konsensus o bileşen
  olmadan hesaplanır.
* **Gradio 6.33 ile test edildi**, en az 4.44 gerekir (canlı günlük için
  `gr.Timer`). Gradio 6, `theme`/`css` için bir uyarı basar — zararsızdır,
  eski sürümlerle uyumluluk için öyle bırakıldı.
* **Önbellek disk harcar, CPU kazandırır.** Dosyalar her alana
  *kopyalanır*; sembolik/sabit bağ kullanılamaz, çünkü aşamalar bu
  dosyaların üzerine yazıyor (aşama 3 model klasörünü her koşuda siliyor)
  ve bağlanmış bir dosyayı ezmek önbelleği ve onu kullanan her alanı
  bozardı.
* **Temizlik kendiliğinden çalışmaz.** Eski alanlar ve kullanılmayan
  önbellek girdileri `app/temizlik.py` ile silinir, ama bunu operatörün
  çağırması gerekir (yukarıda). Sunucu yalnızca rapor eder.
* **Bütçe adaletli değil, sadece sınırlı.** Pay istek kuyruğa girerken
  hesaplanır ve donar. Sen yalnızken başlarsan 50 yerleştirme alırsın;
  arkandan gelen 3 kişi 12'şer alır. Koşan isteklerin payı yeniden
  hesaplanmaz.
* **Çok kullanıcılı kullanımda bilinen sınırlar:**
  * Alan anahtarı şifre değildir (yukarıda).
  * Hedefe bağlı işler artık paylaşılıyor (yukarıdaki önbellek bölümü).
    Paylaşılmayan tek pahalı iş, kullanıcının kendi kütüphanesinden
    türeyen 3B konformer üretimi — paylaşımı operatör açabilir, ama bunun
    bir gizlilik sonucu var.
  * `alanlar/.tarayici_siri` dosyası silinirse herkesin tarayıcısındaki
    anahtar çözülemez olur. Alanlar diskte durur; anahtarını yazmış olan
    elle yapıştırıp geri döner, yazmamış olan dönemez. **Yedekle.**
  * Eski kurulumların kök klasördeki `egfr/` çıktısı artık hiçbir alandan
    okunmaz; komut satırından erişilir, silinmez.
* Arayüzün iş katmanı (süreç yönetimi, çıktı ayrıştırma, sonuç okuma, 3B
  görüntüleyici) 93 denetimle sınandı; sınamada gerçek alt süreç ve gerçek
  dosyalar kullanıldı. Vina/GNINA'nın kendisi bu makinede koşmadığı için
  **gerçek docking süreleri hâlâ ilk tam koşuda görülecek.**
