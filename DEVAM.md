# DEVAM — yeni oturuma devir belgesi

**Tarih:** 26 Aralık 2026 (bu başlık her oturumda güncellenir)
**Açık işlerin tek listesi:** `DUZELTILECEKLER.md` — her oturum bu belgeyle
birlikte onu da okur; yeni eksik/karar oraya yazılır (18 Aralık 2026).
**EN ÖNEMLİ İKİ İŞ (Arat, 18 Aralık 2026):** (1) ADMET ve **tüm** uygun
filtrelerin (Lipinski, Veber, QED ve Arat'ın bilmediği diğerleri) gözden
geçirilip projeye eksiksiz konması — `DUZELTILECEKLER.md` A2. (2) **Tek
deneyim:** Arat da dış kullanıcıdır; proje hiçbir zaman onun kendi
kullanımı için olmadı, iki ayrı bakış açısına göre tasarlanmayacak — A18.
**AMAÇ (Arat, 18 Aralık):** **glioblastoma için çalışan bir araç.** Katalogdaki
bütün reseptörler beyin kanseri çalışmak isteyen araştırmacının seçeceği
reseptörlerdir; Parkinson/Alzheimer gibi hastalıklar için ilaç aramak
**şimdilik niyet DEĞİL** (AChE ve MAO-B yalnızca nörolojik yan etki
kontrolü için var). Çok hedefli ölçümün iki amacı: telafi mekanizması
(bir reseptör kapanınca öbürünün devreye girmesi: çok hedefe bağlanmak
istenen sinyal) ve yan etki (istenmeyen sinyal) — A19. Üç rol (**ana hedef**,
**eşlik eden/telafi hedef**, **yan etki hedefi**) katalogta sabit DEĞİL,
kullanıcı seçiyor; hesap üçünde de aynı, fark niyette. Her hedefin **ön
eleme kapısı** (kan-beyin bariyeri mi, ilaç-benzerliği mi) ve o kapının
**neden** öyle seçildiği 23 Aralık'ta katalogta yazılı hâle geldi (A3).
Ölçüm yavaş olduğu
için kullanıcı **isteğe bağlı** seçebilmeli (A20). Kullanıcı **kendi
reseptörünü ekleyebilmeli**, web arayüzünden (A27). Kapak "başka hastalık"
gibi görünmemeli (A26).
**Proje:** OnkoSilico — hedefi seçilebilir denizel doğal ürün sanal tarama
boru hattı
**Adres:** <https://onkosilico.me> — canlı
**Depo:** `Kursat1350/denizel-dogal-urun-taramasi` — public
**Durum:** Beş hedef (EGFR, VEGFR2, c-MET, AChE, MAO-B) baştan sona
**koştu**, sonuçlar yayında. 42 test süiti, **4935 denetim**; 26 Aralık
(A77/A64/A75 oturumu) tam koşumda **hepsi geçti, kalan yok**. Atlanan
süit yok. (25 Aralık akşamı kalan iki denetim — `img-src`/`'self'` ve
A73 oturumunun açık işi — o oturum kapanınca düzeldi.)
**YAYINDAKİ SONUÇLAR ESKİ KURALLA KOŞTU:** A64 (26 Aralık) Veber'in
makaledeki "ya da" dalını uyguladı; yayındaki beş hedefin sayıları bu
değişiklikten ÖNCEKİ (daha sıkı) kapıyla üretildi. Yeniden koşturup
yayınlamak Arat'ta.
Buradaki eski sayı (3261) **eksikti**: aynı gün eklenen D5 (19 denetim) ve
D6 (9 denetim) bu satıra yazılmamıştı. 3261 + 28 = 3289, A59'un 35
denetimiyle 3324.
Sayının 3021'den 3163'e çıkmasının iki sebebi var: A57 yeni denetimler
ekledi, **ve** `test_is_kuyrugu.py`'nin 142 denetimi artık toplama giriyor
— özet satırını koşucunun beklediği biçimde yazmadığı için o süite ait
denetimler eskiden hiç sayılmıyordu (süit "geçti" görünüyordu ama sayısı
toplamda yoktu). Yani eski 3021 sayısı eksikti.
**Katalog 23 Aralık'ta 10'dan 14 hedefe çıktı (A28):** `pdgfra`, `cdk4`,
`cdk6`, `ca9` — ABL1/CDK2/CA II'nin glioblastomadaki doğru akrabaları.
Üçünün redocking'i geçti (0,505 / 1,510 / 1,711 Å); `ca9` **geçmedi**
(5,944 Å) ve karşılaştırma için koşulan `ca2` daha kötü çıktı (7,919 Å) —
karbonik anhidraz ailesinin Vina ile doğrulanamaması **A50**.
**A50 ölçüldü (23 Aralık, işlemcide GNINA):** `ca9` KURTULDU — GNINA'nın
CNNscore'u Vina'nın 4. sıraya attığı doğru pozu (1,813 Å) en üste aldı, ve
GNINA'nın kendi araması 0,989 Å verdi. `ca2` kurtulmadı. Uyarı: GNINA'nın
CNNaffinity ölçüsü iki hedefte de YANLIŞ pozu üste koydu, oysa aşama 6 onu
konsensüs bileşeni kullanıyor. Kod değişmedi, aşama 4 hâlâ duruyor; üç karar
Arat'ı bekliyor (A50 sonu).
Colab yolu 19 Aralık'ta baştan yazıldı (A38): tek başlatıcı, tek tuşluk
defter, isteğe bağlı Drive, sonuçları indirme ve kaldığı yerden devam.
Sentry canlı hesaba karşı doğrulandı, Codecov çalışıyor.
Devam kodu sunucusu (A41) 21 Aralık'ta yazıldı, arayüze bağlandı ve
**Cloudflare'a dağıtıldı; canlı ve her kullanıcıda açık** (bkz. §2.33 ve
`sunucu/README.md`).
**ANA YOL DEĞİŞTİ (A56, 23 Aralık akşamı, Arat'ın kararı):** dış
kullanıcının geldiği yol artık **onkosilico.me sayfası + kullanıcının kendi
Colab'ı**. Eski yol (Colab'da **Gradio** arayüzü açıp `gradio.live`
bağlantısı vermek) **kullanıcı yolundan tamamen kalktı**: `BASLA.ipynb`
artık işçi defteri, ana sayfadaki düğme `hesapla.html`'e gidiyor, kapaktaki
yoklama/çerçeve/cansız örnek görünüm silindi ve `BASLAT.py`'de paylaşım
tüneli artık `--paylas` ister. `app/arayuz.py` **silinmedi**: kendi
bilgisayarında çalıştırma (A32) tasarımda ikinci sıradadır ve o yol bu
arayüzü kullanıyor; sitede "şimdilik kapalı" diye görünüyor. Arat ayrıca
"ana sayfadan `hesapla.html`'e bağlantı, Colab'da uçtan uca deneme
yapılmadan konsun" dedi; kondu, ve bağlantının olmadığını denetleyen test
bilerek tersine çevrildi.

**Sayfaya Gradio'dan taşınmayan özelliklerin ilk üçü geldi (A57, 23
Aralık):** moleküllerini artık **dosyadan** yükleyebiliyorsun (CSV, TSV,
SMI, TXT, SDF ve bunların .gz/.zip hâli; dosya tarayıcından çıkmıyor),
**hazır deneme kütüphanesi** (CMNPD'den 10/50/250/1000 molekül) tek tuşla
geliyor, atlanan satırlar **tek tek nedeniyle** yazılıyor, basmadan önce
okunacak bir **"Ne olacak?"** kutusu var (hangi kapı ve neden, kaç molekül
elenebilir, tahmini süre ve bu sürenin NEREDE ölçüldüğü, ilk koşumdaki
indirme, Colab'ın neyi garanti etmediği) ve ilerleme artık tek çubuk değil,
**sade adlı sekiz adımlık bir liste**. Derinlik seçimi (kısa prova / tam
koşum) de sayfaya geldi ve artık **sayfa** söylüyor: eskiden yalnızca
defterdeki kutuydu ve varsayılanı "hızlı"ydı, yani herkes haberi olmadan
bir prova koşturuyordu. A57'nin kalan maddeleri (sonuç ekranı, 3B poz,
çapraz hedef, grafikler, devam paketi, kendi hedefini ekleme) **açık**.

**Şifreli iş kuyruğu (A43) 23 Aralık'ta tamamlandı, 24 Aralık'ta
DAĞITILDI** (Arat; şema 002 + `wrangler deploy`). `/v1/durum` artık
`is_kuyrugu` alanını ve `sifreli: true` döndürüyor. **Uçtan uca deneme
yine de YAPILMADI** — gerçek tarayıcıdan iş bırakıp gerçek Colab'da
koşturmak kaldı, sayfalardaki ÖNİZLEME uyarıları bu yüzden duruyor.
Sayfa (`docs/hesapla.html`) molekülleri tarayıcıda şifreliyor, Worker
yalnızca şifreli baytı taşıyor, **Colab işçisi** (`src/is_isci.py` +
`notebooks/BASLA.ipynb`) işi alıp kullanıcının kendi Colab hesabında
koşturuyor; anahtar sunucuya hiç gitmiyor. İşle **kod değil yalnızca veri**
geliyor: hedef katalog anahtarı olmak zorunda, SMILES RDKit'le okunuyor,
geçmeyen **sessizce düşmüyor**, nedeniyle özete yazılıyor. Gözden geçirmede
Sonnet'in yazdığında **sekiz kusur** bulundu ve düzeltildi; en ağırı,
90 MB'lık sonucun belleğe okunmasıydı (Worker'ın sınırı 128 MB: tavan kâğıt
üzerinde vardı, kullanılamazdı) — gövde artık R2'ye akıtılıyor. İkincisi,
A43'ün Node süitinin Windows'ta **hiç koşmamış** olmasıydı. Sunucu 24
Aralık'ta gerçek Cloudflare'a dağıtıldı ve işçinin isteği gerçek sunucuyu
geçti (§2.50). Sayfanın **sonuç ekranı** 24 Aralık'ta gerçek bir tarayıcıda,
gerçek EGFR çıktılarından kurulmuş bir paketle ölçüldü (§2.51).
**Gerçek Colab'da bir kez uçtan uca koştu (24 Aralık, 32 dakika — §2.58):**
ölçülen o tek koşum **10 molekül, hızlı kip, GNINA kapalı**. Yüzlerce
moleküllük koşum, GNINA açık koşum ve yarıda kesilip devam etme **hâlâ
denenmedi**; sayfa bu yüzden "ÖNİZLEME" diyor ve neyin ölçüldüğünü de
neyin ölçülmediğini de tek tek yazıyor. Kalan denemeler Arat'ta:
`A43_KALAN_ISLER.md`.
**Düzeltilen gerçek kusur:** 44 (tek tek: `DUZELTMELER.md` ve aşağıdaki
2.x bölümleri). Bu satır 42 diyordu; kusur 43 ve 44 eklendikten sonra
güncellenmemişti (`DUZELTMELER.md` içinde "KUSUR 44" başlığı duruyor).

**A59'un kod tarafı yapıldı (24 Aralık akşamı, §2.56):** sayfadaki tek düğme
artık eşleştirme dizesini panoya kopyalayıp işçi defterini açıyor,
yönlendirme üç numaralı adıma indi, ve bozuk yapıştırma (adresin tamamı,
fazladan nokta, tırnak, satır sonu) artık reddedilmek yerine düzeltiliyor —
düzeltilemiyorsa sebebi sade Türkçeyle yazılıyor. **A59'un 2. maddesi
(dizeyi Colab'a adres satırıyla geçirmek) Arat'ta:** onun Colab hesabında
küçük bir deney istiyor.

---

## 0. YENİ OTURUMA NE GÖTÜRMELİSİN

## HİÇBİR ŞEY GÖTÜRMENE GEREK YOK

**Dosya atmana, zip hazırlamana, bir şey kopyalamana gerek yok.** Bu bölüm
eskiden öyle söylüyordu çünkü proje geçici bir klasörde duruyordu. Artık
durmuyor.

Projenin tamamı şurada ve kalıcı:

```
C:\Users\Arat\Documents\denizel-tarama
```

Aynı klasörde açılan **her yeni oturum bütün dosyaları zaten görüyor.**
Kodun da, sonuçların da, bu belgenin de tek ve güncel kopyası orada. Üstelik
her şey git'e kaydedilmiş durumda; yani bir oturum kapansa bile hiçbir şey
kaybolmaz. (Git, dosyaların her sürümünü saklayan kayıt sistemi.)

Konuşmanın *içinde* duran ve kaybolabilecek tek şey yoktur: anlattığım her
şey ya bu belgede, ya `DUZELTMELER.md` içinde, ya da kodun kendi
yorumlarında yazılı.

### Yeni oturumda ilk mesaj olarak şu yeter

> `DEVAM.md` dosyasını oku, kaldığımız yerden devam ediyoruz.

Belirli bir iş için konuşacaksan, o işi de ekle. Örnek:

> `DEVAM.md` dosyasını oku. Arayüzdeki şu tuş çalışmıyor, bakar mısın?

**Neden bu kadar kısa olması önemli:** bir oturumda her soruya cevap
verirken o oturumun bütün geçmişi baştan okunuyor. Uzun bir oturumda kısa
soru sormak bile pahalıdır. Yeni oturum + tek dosya okumak, günlerce
sürmüş bir konuşmayı taşımaktan kat kat ucuzdur. Kısa sorular için yeni
oturum aç; uzun süren işler için tek oturumda kal.

**`input/` klasörü hakkında:** içinde tek bir dosya var —
`CMNPD-birlesik-4269.sdf` (4269 bileşik, 11.6 MB). Bu, senin indirdiğin iki
ayrı dışa aktarma dosyasının birleştirilmiş hâli. Bilerek git'e
kaydedilmiyor — hem büyükler hem de CMNPD'nin yeniden dağıtım koşulları
belirsiz. Klasörde duruyorlar ve silinmedikçe bir yere gitmezler. Yani
bunları da yeniden atmana gerek yok; yalnızca klasörü **silme**.

---

## 1. PROJE NE YAPIYOR

Bir hedef protein için denizel doğal ürün kütüphanesini tarayıp aday molekül
sıralaması üretiyor ve sonucu statik bir web sitesi olarak yayına hazırlıyor.

| Aşama | Dosya | İş |
|---|---|---|
| 0 | `src/00_setup.py` | paket/binary kurulumu ve doğrulama |
| 1 | `src/01_data_prep.py` | ChEMBL biyoaktivite + bileşik kütüphanesi standartlaştırma |
| 2 | `src/02_bbb_admet.py` | ön eleme kapısı (CNS hedefinde BBB, değilse Lipinski+Veber) |
| 3 | `src/03_dl_screening.py` | ML ön tarama (hedefin ChEMBL verisiyle eğitim) |
| 4 | `src/04_docking.py` | AutoDock Vina ile yerleştirme + redocking kontrolü |
| 5 | `src/05_rescoring.py` | GNINA (GPU) ile yeniden skorlama + PLIP etkileşimleri |
| 6 | `src/06_consensus_ranking.py` | konsensüs sıralama, ilk 10 aday |
| 7 | `src/07_yayinla.py` | statik site (`<hedef>/site/index.html`) |

Hepsini sırayla koşturan: `src/run_all.py`. Gradio arayüzü: `app/arayuz.py`.

**Hedef seçilebilir:** `--hedef <anahtar | CHEMBL../PDB | *.json>` ya da
`GBM_HEDEF` ortam değişkeni. Katalog: `egfr, vegfr2, braf, abl1, ache, maob,
cdk2, parp1, met, ca2` (9 Aralık 2026'da canlı ChEMBL + RCSB ile tek tek
doğrulandı) + **A28 ile eklenen dördü**: `pdgfra, cdk4, cdk6, ca9`
(23 Aralık 2026'da aynı şekilde doğrulandı). Ayrıntı: `HEDEFLER.md`.

Çıktılar hedef başına ayrı klasörde: `<proje kökü>/<hedef>/{interim,results,
models,docking,figures,logs,site}`. `input/` ve `bin/` paylaşılır.

---

## 2. GERÇEKTEN KOŞTURULAN / KOŞTURULMAYAN

### Koştu (gerçek veri)

> **9 Aralık 2026 akşamı — WSL1/Ubuntu 26.04 üzerinde büyük ilerleme:**
> * **AŞAMA 2 tam koştu.** Huni: 4206 → 2691 (BBB kural kapısı) → **1983**
>   (+ ML BBB p≥0.5), geçiş %47.15. BBB modeli B3DB/7742 molekül,
>   iskelet bölmeli test ROC-AUC **0.9125**, dengeli doğruluk 0.8221,
>   MCC 0.6428. 3B konformer: **1966 üretildi**, 17 başarısız, **0 zaman
>   aşımı** (25 dk). Grafikler + eksiksiz özet JSON yazıldı.
> * **AŞAMA 4 protokol doğrulaması GEÇTİ** (`--redock-only`):
>   pdb2pqr+propka pH 7.4 ile 2532 hidrojen, meeko ile 3033 atomlu reseptör
>   PDBQT, AQ4 (erlotinib) redocking → Vina 403 s, 9 poz, en iyi skorlu poz
>   **−7.31 kcal/mol**, **RMSD 1.480 Å** (eşik 2.0 Å). En iyi skorlu poz
>   aynı zamanda en düşük RMSD'li poz. Yerleştirme protokolü geçerli.
> * **Vina Linux binary'si WSL1'de sorunsuz koşuyor** (`AutoDock Vina v1.2.5`).
>   WSL2'ye ve BIOS sanallaştırmasına **gerek kalmadı** (ayrıntı: 5.1).
* **AŞAMA 1'in kütüphane yarısı**, 9 Aralık 2026, Windows:
  `python src/01_data_prep.py --hedef egfr --skip-chembl`
  → 4268 kayıt okundu, **4206 molekül** standart kütüphaneye girdi,
  **1277 benzersiz Murcko iskeleti**.
  Çıktı: `egfr/interim/cmnpd_standardized.csv`
  Elenenler: `egfr/interim/cmnpd_standartlastirilamayan.csv` (62 kayıt;
  arsenik içeren bileşikler, `S1CSSC1` gibi değerlik sorunlu yapılar —
  kod hatası değil).
* **ChEMBL kimlik doğrulaması** (düz REST): EGFR/CHEMBL203 →
  "Epidermal growth factor receptor, Homo sapiens, SINGLE PROTEIN" doğrulandı.
* **Regresyon süiti:** 10 süit, **497 denetim, 0 başarısız**
  (`python tests/hepsini_kostur.py`).
  Kalıcı klasörde 9 Aralık 2026'da yeniden koştu: aynı sonuç (497/0).
  **Dikkat:** `test_baslatici.py` yalnızca proje kökünde bir `*.zip` varsa
  koşar; yoksa sessizce ATLANIR ve toplam 474 denetime düşer. Zip'i kökte
  tutmak (ya da koşumdan önce kopyalamak) gerekiyor — `.gitignore` zaten
  `*.zip` dışlıyor, yani depoya girmiyor.
* Ko-kristal ligand + zincir + kontrol türetmesi dört hedefte uçtan uca:
  VEGFR2/4ASD (sorafenib), MAO-B/2V5Z (safinamid), CDK2/1H1S, AChE/4EY7
  (donepezil).

### Koşmadı — sebebiyle
* **AŞAMA 1'in ChEMBL yarısı:** `chembl_webresource_client` bu Windows
  yorumlayıcısında kurulu değil. Kod hatası **değil**; gerçek kurulumda
  AŞAMA 0 bu paketi kuruyor.
* **AŞAMA 4'ün ASIL yerleştirmesi (200 aday) koşmadı** — yalnızca protokol
  doğrulaması koştu ve geçti. Sebep: AŞAMA 4, AŞAMA 3'ün ürettiği
  `interim/dl_selected_candidates.csv` dosyasını ZORUNLU tutuyor
  (yoksa `FileNotFoundError`), o da ChEMBL'e bağlı.
  **Süre — GERÇEK KOŞUMDA ÖLÇÜLDÜ (10 Aralık 2026, i7-5500U / 4 çekirdek, WSL1).**
  AŞAMA 4, 20 aday seçilmiş bir koşumda: **12 ligand 17.5 dakika**, yani
  **duvar saatiyle ligand başına ~87.5 s** (ligand başına Vina süresi ort.
  333 s, 4'ü paralel). 200 aday için bu **~4.9 saat** eder.

  **İKİ KEZ YANLIŞ TAHMİN ETTİM — ikisini de buraya yazıyorum:**
  1. İlk tahmin "3 saat civarı (ölçülmedi)" — varsayımdı.
  2. Sonra sentetik bir ölçüm yaptım (4 ligand, exh 16, --cpu 1) ve
     "ligand başına 14.3 s, 200 ligand 48 dk" dedim. **Bu da yanlıştı:**
     ölçüm için dosyanın ilk 4 molekülünü aldım, onlar da BBB skoruna göre
     sıralı olduğu için küçük moleküllerdi (MW 166-288). Gerçek adaylar ise
     ML'in seçtiği BÜYÜK ve ESNEK moleküller; aralarındaki fark **6 kat**.
  **Ders: yerleştirme süresini ölçeceksen ligandları gerçek aday kümesinden
  al, kütüphanenin başından alma.** Küçük moleküllerle yapılan ölçüm
  yerleştirme maliyetini sistematik olarak olduğundan az gösterir.

  **Ayrıca:** AŞAMA 4 her koşumda redocking doğrulamasını BAŞTAN yapıyor
  (exhaustiveness 32, tek ligand, ~403 s ≈ 7 dk). Yalnızca aday
  yerleştirmesi isteniyorsa `--skip-redock` var ama o zaman protokol
  "doğrulanmamış" sayılır ve JSON'a öyle yazılır.
* **AŞAMA 5 (GNINA):** GPU yok, koşmayacak. PLIP etkileşim analizi CPU'da
  koşabilir ama `plip` paketi henüz kurulmadı.
* **AŞAMA 3, 6, 7 gerçek veriyle koşmadı.** 3 → ChEMBL kesintisi;
  6 ve 7 → 4'ün sonuç tablosunu bekliyor. (7'nin künye/HTML mantığı
  141 denetimle sınanıyor ama gerçek sonuç tablosuyla üretilmedi.)

### 2.1 GİRDİ KÜTÜPHANESİ — BUNU BİLMEDEN KOŞMA
CMNPD verisi iki ayrı dışa aktarımla geldi:
`CMNPD-export.sdf` (2583 kayıt) + `CMNPD-export (1).sdf` (1686 kayıt) = **4269**.
**Kod `input/` içinden yalnızca TEK dosya okur** (`common.py`, `return pool[0]`:
en büyük, dışlanmamış, adında 'cmnpd' geçen dosya). İkisi birlikte
bırakılırsa **1686 bileşik sessizce taramaya girmez** (seçilen dosya ekrana
basılır ama gözden kaçar).

**Yapılan çözüm (9 Aralık 2026):** iki SDF birleştirildi →
`input/CMNPD-birlesik-4269.sdf` (4269 kayıt; birleşik dosyanın baytı iki
dosyanın toplamına **birebir eşit**, kayıp yok). Orijinaller
`input/ham/` altına taşındı — `glob` özyinelemeli olmadığı için oradakiler
aday sayılmaz, yani `input/` kökünde tek aday kalır.
Sonuç DEVAM.md'nin eski sayılarıyla birebir örtüştü: 4268 okundu
(1 kayıt RDKit ile okunamadı) → **4206 molekül** → 1277 Murcko iskeleti.

> Yeni bir ortamda (Codespaces/Colab) `input/`'a **birleşik dosyayı** koy,
> iki parçayı değil. Yoksa tarama kütüphanenin %60'ıyla koşar.
* **`yerel_kur.sh`: sözdizimi artık DENETLENDİ, davranışı değil.**
  9 Aralık 2026, Git kurulumuyla gelen Git Bash ile: `bash -n yerel_kur.sh`
  → **sözdizimi temiz**. Ama `-n` yalnızca ayrıştırma yapar: betiğin
  gerçekten doğru işi yaptığı **sınanmadı**, çünkü içindeki adımlar Linux
  araçlarına (apt, Vina/GNINA binary'leri) bağlı. Tam davranış sınaması
  Codespaces/WSL2'de olacak.
* **Hiçbir şey yayınlanmadı:** GitHub Pages, özel domain, Hugging Face
  Space — hiçbiri kurulmadı.

---

### 2.2 İLK TAM UÇTAN UCA KOŞUM (10 Aralık 2026) — 1→7 hepsi RC=0

Projede ilk kez AŞAMA 1'den 7'ye kadar zincirin tamamı koştu. Ölçek:
`--max-cmnpd 200`. Hepsi WSL1/Ubuntu içinde, `GBM_ROOT` ayarlı.

**Huni (gerçek sayılar):**

| adım | sayı |
|---|---|
| CMNPD standart | 200 (0 başarısız, 137 iskelet) |
| ChEMBL eğitim seti | 28371 ham → **9877 molekül**, 3615 iskelet |
| BBB/ADMET geçen | 200 (**kapı fiilen elemedi — aşağıya bak**) |
| 3B konformer üretilen | 189 (11 üretilemedi; bunların 3'ü zaman aşımı) |
| ML ile seçilen aday | 20 (eşik 7.341, 15 iskelet) |
| yerleştirmeye giren | 12 (= 11 aday + kontrol) |
| yerleştirme tamamlanan | 8 |
| **nihai öncü aday** | **7** |

**Model ve doğrulama:** `rf_morgan_fallback` (D-MPNN DEĞİL, çıktıda öyle
etiketli). İskelet bölmeli test n=989: **R² 0.614**, RMSE 0.892,
Pearson 0.788, Spearman 0.797. Erlotinib kontrol tahmini pActivity 7.322
(gerçeği ~8.5-9, yani model muhafazakâr). Redocking RMSD **1.48 Å**.

**Yerleştirme sonucu:** en iyi afinite **-8.559 kcal/mol** (CMNPD8065),
medyan -7.06, Erlotinib kontrol -7.42, **kontrolden iyi skorlayan 2/7**.
PLIP: AQ4 kristal referansına en benzer profil **CMNPD1906** (Jaccard
0.667, kilit rezidü 8/11); MET769 H-bağı kuran 3 ligand, THR830 kuran 0.
Çıktılar: `egfr/results/top10_lead_candidates.csv`, `egfr/site/index.html`.

#### KUSUR A — ML BBB modeli ortamlar arası yüklenemiyor (ÇÖZÜLMEDİ)

```
[UYARI] ML BBB modeli kullanilamadi: __cinit__() takes exactly 4 positional arguments (3 given)
```

`egfr/models/bbb_rf.joblib` (44 MB) **Windows'ta sklearn 1.9.1** ile
eğitildi; WSL'de **sklearn 1.10.0** onu açamıyor. Sonuç: `ml_bbb_used=False`,
`bbb_prob` sütunu baştan sona NaN, birleşik skor yalnızca CNS-MPO4 oldu.
Boru hattı bunu gizlemedi (uyardı, JSON'a yazdı) ama kapı zayıfladı.
**Yapısal ders: Windows koşumlarının önbelleğe aldığı model dosyaları WSL
koşumlarında kullanılamaz.** Vina zaten Linux gerektirdiği için
**her şey tek ortamda (WSL) koşmalı**. Düzeltme: WSL içinde
`--retrain-bbb` ile modeli yeniden eğit (B3DB verisi önbellekte,
indirme gerekmez; model kartı: ROC-AUC 0.9125, n=7742, iskelet bölmeli).

#### KUSUR B — küçük ölçekte ADMET kapısı kendini iptal ediyor

`config.BBB_MIN_KEEP = 300`. 200 bileşiklik koşumda huni şöyle oldu:
`girdi 200 → BBB kural kapısı 139 → + tamamlama (min 300) → 200`.
Yani kural 61 molekülü eledi, "en az 300'e tamamla" kuralı hepsini geri
aldı ve **geçiş oranı %100 oldu**. Nihai 7 öncü adaydan **2'si
`pass_mode = "tamamlama"`**, yani kuralın elediği moleküller.
Kapının gerçekten elemesi için partinin ≥300 molekül geçirmesi, yani
(ölçülen ~%47 geçiş oranıyla) **parti başına ~640-700 bileşik** gerekir.
Küçük parti istiyorsan `BBB_MIN_KEEP`'i de birlikte küçültmek şart,
yoksa eleme basamağı bedava ve etkisiz bir süsten ibaret kalır.

#### KUSUR C — kayıp sistematik, en iyi adaylarda yoğunlaşıyor
#### ⚠ 25 ARALIK 2026: "EN İYİ ADAYLARDA YOĞUNLAŞIYOR" KISMI DOĞRULANMADI
Aşağıdaki 8,2 kat zenginleşme **tek koşumdan** (10 Aralık, EGFR) geliyordu.
Beş yayın koşumunda yeniden ölçüldü (YENILIK_DENETIMI.md Y2,
`olcumler/y2_cikti/sonuc.txt`): konformersiz moleküller ML sıralamasının
**ortasında** duruyor (VEGFR2'de 9 molekülün ortanca sırası 72/155, ilk
20'de hiçbiri yok; ML skorları 6,188 / 6,150 — fark yok). Dört hedefte bu
ölçüm yapılamıyor, çünkü o koşumlarda konformer denemesi skorlamadan ÖNCE
yapılmış. **Doğrulanan kısım:** kayıp kimyasal olarak sistematik (ağır atom
37,8 / 19,7; halka 6,2 / 2,0; dönebilen bağ 4,3 / 2,9) ve sessiz. Yayında
"en umut verici molekülleri kaybediyor" denemez; "hazırlık başarısızlığı
molekül büyüklüğüyle sistematik olarak ilişkili ve sessiz" denebilir.


20 ML adayından **9'unun 3B konformeri yoktu**, 4'ü de Vina'nın 600 s
sınırını aştı. Kritik nokta oran: tüm kütüphanede 3B konformeri olmayan
molekül **%5.5 (11/200)**, ama ML'in seçtiği ilk 20'de **%45 (9/20)** —
**8.2 kat zenginleşme**. (Ara hesapta 14/200 demiştim; yanlıştı — 3 zaman
aşımı, 11 başarısızlığın İÇİNDE: 189 üretilen + 11 üretilemeyen = 200.
Ligand defteri bu aritmetiği her koşumda zorunlu kılıyor.)

Seçilen 20 adayın tam dökümü (ligand defterinden):
7 tamam + 6 konformer üretilemedi + 3 konformer zaman aşımı +
4 yerleştirme zaman aşımı = 20. Sebep: ML büyük/esnek denizel molekülleri
yüksek skorluyor; ETKDGv3 tam o moleküllerde konformer üretemiyor,
Vina tam onlarda zaman aşımına düşüyor. Yani boru hattı en umut verici
molekülleri sistematik olarak kaybediyor.
Hafifletme: `--embed-timeout` ve `--vina-timeout 1200` yükselt,
ve/veya kaybı telafi etmek için daha fazla aday seç.

**ÖLÇÜLDÜ — 25 ARALIK 2026 (yukarıdaki sayılar 10 Aralık koşumunundur ve
artık geçerli değil).** Yayındaki beş koşumun (23 Aralık) kendi
yerleştirme sonuçlarında 105 ligandın **1'i** zaman aşımına uğradı
(VEGFR2/CMNPD15870), 4'ü değil. "4" sayısı EGFR'nin **bayat** ligand
defterinden geliyordu: defter 04:10'da, sonuçlar 04:12'de yazılmış;
defter bir önceki denemeyi anlatıyordu (kusur kapandı, DUZELTILECEKLER
A65). Ölçülenler:

- Tamamlanan 104 ligandın süresi: ortanca **56 s**, %90'lık dilim 322 s,
  en uzun **513 s**. Sınır 900 s olsaydı hiçbiri düşmezdi.
- Düşen ligand **tek başına 465 saniyede bitiyor** (aynı ayarlar, sınırsız
  süre) — yani 600 s'nin altında. Gerçek koşumda düşmesinin sebebi
  molekülün kendisi değil, **dört ligandın dört çekirdeği paylaşması**:
  sınır duvar saatiyle ölçülüyor.
- O ligandın skoru **-5,675 kcal/mol**: VEGFR2 sıralamasında 14/21 olurdu
  (en iyi aday -7,80; kontrol -9,74). ML sırası da 18/21'di. Yani bu
  koşumlarda kayıp **en iyi adaylarda yoğunlaşmıyor**.
- Süre, esneklikten çok **büyüklükle** artıyor (ağır atom 0,53; dönebilen
  bağ 0,38; 105 ligand).
- `--embed-timeout` tarafında bu beş koşumda **hiç** zaman aşımı yok.

Ölçüm betiği: `olcumler/a7_zaman_asimi.sh`. **Arat'ın kararı (25 Aralık
2026): sınır 600 saniyede KALSIN.** Ölçüm 900 s'ye çıkarmayı destekliyordu
ama karar Arat'ın; ayar değiştirilmedi ve karar `config.py` içinde
`VINA_TIMEOUT_S` satırının üstünde yazılı. A7 kapandı.

### 2.3 ARACIN AMACI — BUNU BİLMEDEN TASARIM KARARI VERME (10 Aralık 2026)

Kullanıcının düzelttiği çerçeve, önceki oturumların kaçırdığı en önemli şey:

> Bu bir TARAMA KAMPANYASI değil, **başkalarının kullanacağı bir araç**.
> Beyin tümörüne yol açan reseptörlerin inhibisyonunu çalışan araştırmacı,
> kendi ligandlarını tek bir siteden, her aracı ayrı ayrı öğrenmek zorunda
> kalmadan, bir boru hattı halinde kontrol edebilsin diye var.
> Kullanıcının elinde **1, 2, 5, 200 ya da 700** ligand olabilir;
> derdimiz hepsinde DÜZGÜN çalışması.
> Üst sınır **bilimsel bir ölçek tercihi değil**, bizim işlem gücümüzün
> sınırı. Kullanıcıların çoğu küçük sayılarla çalışacak.

Bundan çıkan ve kodu bağlayan sonuçlar:

1. **"Elenmek" diye bir sonuç yoktur.** Kullanıcının kendi molekülü BBB
   kuralına uymuyorsa bu bir SONUÇTUR; moleküülün rapordan kaybolma
   sebebi değildir. Kapı süzmez, **etiketler**.
2. **Göreli skor küçük girdide anlamsızdır.** `consensus_z` N=1'de bütün
   z-skorlarını 0.0 yapar (`common.zscore` 2'den az değerde 0 döndürür,
   çökmez) ve kullanıcı "konsensüs 0.000" görür — bu "ortalama" gibi
   okunur, oysa anlamı "hesaplanamaz". Birincil çıktı MUTLAK olmalı:
   kcal/mol ve pozitif kontrolle kıyas.
3. **Mutlak çapa her N'de vardır.** `02_bbb_admet.py` pozitif kontrolü
   (EGFR'de Erlotinib, yoksa PDB'nin ko-kristal ligandı) adaylarla AYNI
   kod yolundan geçirir, aday havuzuna katmaz ve kontrolü UYDURMAZ.
   Bu, N=1'de bile geçerli tek kıyas noktası.
4. **Küçük girdi sınandı:** AŞAMA 1, N=1 ve N=5'te temiz koşuyor
   (0 başarısız). Girdi seçicisi kullanıcının kendi dosya adını buluyor
   (`benim_ligandlarim.sdf` ile ölçüldü); adında "CMNPD" geçmesi şart değil.

### 2.4 BU OTURUMDA KAPATILAN KUSURLAR (10 Aralık 2026)

**1) ML BBB modeli ortamlar arası yüklenemiyordu — KAPANDI.**
Windows'ta sklearn 1.9.1 ile eğitilen model WSL'de sklearn 1.10.0 ile
açılamıyordu (`__cinit__() takes exactly 4 positional arguments`).
WSL içinde `--retrain-bbb` ile yeniden eğitildi. Doğrulama:
`ml_bbb_used: True`, BBB olasılığı hesaplanan molekül 201 (önce 0),
model kartı ROC-AUC 0.9125, n=7742, iskelet bölmeli.
**Kural: her şey tek ortamda (WSL) koşmalı; Windows'un önbelleğe aldığı
model dosyaları WSL'de kullanılamaz.**

**2) BAYAT ESER kusuru — KAPANDI.**
`cmnpd_standartlastirilamayan.csv` yalnızca `if n_fail:` iken yazılıyordu.
Başarısız kaydı olmayan koşum dosyayı yazmıyor, öncekinin dosyasını diskte
bırakıyordu: 200'lük koşumdan sonra dosyada 4206'lık koşumun 62 kaydı
duruyordu (örtüşme sıfır, zaman damgası 3 saat eski). Artık her koşumda
yazılıyor; boşsa başlık satırı kalır. Ayrıca ligand defteri, dosyayı
AŞAMA 1 özetinin hunisiyle çapraz denetler ve tutarsızsa YOK SAYIP uyarır.
**Kural: diskte duran bir eser DAİMA onu yazan koşumu anlatır.**

**3) SESSİZ KAYIP — KAPANDI (asıl kusur).**
Ölçülen hali: 20 aday seçildi, 13'ü yolda düştü ve bu 13 kimliğin
**hiçbiri üretilen sitede geçmiyordu (sıfır kez)**. Kullanıcı 20 ligand
verip 7 sonuç görüyor, diğerlerine ne olduğunu hiçbir yerden
öğrenemiyordu. Konsol günlüğü ve JSON'lar dürüsttü; ürün olan YÜZ sessizdi.

Çözüm: **`src/ligand_defteri.py`** — aşamaları değiştirmeden, onların
ürettiği eserler arasındaki KÜME FARKINDAN her ligandın akıbetini çıkarır.

    DEĞİŞMEZ:  girdideki her ligand == defterde tam olarak bir satır

Çıktı `results/tum_ligandlar_durum.csv`; AŞAMA 7 bunu "Her ligandın
akıbeti" bölümünde gösterir (sebep özeti + açılır tam liste + mutlak kıyas).
Doğrulama: düşen ligandlar sitede 0 kez → **1 kez**; site 19.3 → 42.1 kB.

Durum sözlüğü: `tamam`, `standartlastirilamadi`, `elemeden_gecmedi`,
`3b_konformer_uretilemedi`, `3b_konformer_zaman_asimi`,
`ml_siralamasinda_secilmedi`, `yerlestirme_zaman_asimi`,
`yerlestirme_hatasi`, `yerlestirildi_raporda_yok`. Her birinin Türkçe
açıklaması ve durduğu aşama defterde yazılı.

**Öncelik sırası neden böyle:** AŞAMA 2 yalnızca kapıdan geçenler için 3B
üretir; ayrıca AŞAMA 3 adayları SDF'den DEĞİL `bbb_filtered_cmnpd.csv`'den
seçer, bu yüzden **3B konformeri olmayan bir molekülü aday seçebilir** ve
AŞAMA 4 onu yerleştiremez. Bu koşumdaki 9 kaybın mekanizması tam olarak
budur. (Açık iş: AŞAMA 3 aday seçerken 3B varlığını gözetmeli.)

**4) ÜST SINIR VE KUYRUK — EKLENDİ.**
`config.MAX_LIGAND_PER_KOSUM = 200`. Sınırı aşan dosya REDDEDİLMEZ:
ilk parti işlenir, kalanı kuyruğa yazılır, kullanıcıya düz dille söylenir
ve kuyruğa kendiliğinden DOKUNULMAZ. `--parti K` ile sıradaki parti elle
koşar. Ölçülen davranış (450 kayıtlı dosya, sınır 200):
`--parti 1` → 200 işler + "250 ligand kuyrukta bekliyor" + sıradaki komut;
`--parti 3` → son 50; `--parti 9` → "Geçerli parti aralığı: 1..3".

**5) Kendi kodumda çıkan kusur (kayda geçsin).** Defterin ilk sürümü SDF
etiket satırını düz eşitlikle arıyordu; RDKit'in gerçek biçimi
`">  <cmnpd_id>  (1) "` olduğu için 189 molekülün 188'i görünmez oldu ve
defter 185 molekülü yanlışlıkla "3B yok" saydı. Düzenli ifadeyle
düzeltildi. **Ders: eser biçimini varsayma, dosyadan OKU.**

**Yeni test süiti:** `tests/test_defter.py` — 20 denetim, hepsi geçiyor.
Üç kusuru da sabitler (bayat eser, SDF etiket biçimi, değişmez) ve N=1
koşumunu sınar. `tests/hepsini_kostur.py` içindeki `plan()`'a kaydedildi.

**Tüm süit (10 Aralık 2026, bu değişikliklerden sonra):**
`1107 gecti, 0 kaldi · 17 suite, 0 basarisiz, 0 atlandi · SONUC: GECTI`
(önce 497'ydi; +20 yeni denetim.)

İlk koşumda özet 497 diyordu çünkü testim `GECEN=20` yazıyordu, oysa
`hepsini_kostur.py`'nin `RE_SAYAC` deseni iki nokta bekliyor
(`GECEN: 20   KALAN: 0`). Süit GEÇTİ görünüyor ama 20 denetim TOPLAMA
GİRMİYORDU. **Yeni süit eklerken bu biçime uy**, yoksa denetimlerin
sessizce sayılmaz.

**7. Colab başlatıcısı yeni modülleri SESSİZCE düşürüyordu — KRİTİK.**
`ARAYUZ_BASLAT.py` zip üyelerini `STAGE_FILES` **izin listesine** göre
yönlendiriyordu; listede olmayan dosya `else: continue` dalına düşüp
hiçbir yere yazılmıyordu. Üstelik eksiklik raporu yalnızca o listeyi
denetlediği için başlatıcı `src/ : 11 / 11 dosya` diye **başarılı** rapor
veriyordu.

Ölçülen sonuç — `src/` içinde 13 modül var, listede 11 vardı:

| düşen modül | kim import ediyor | sonucu |
|---|---|---|
| `src/hedefler.py` | **`src/config.py`** (yani her aşama) | Colab'da ilk import'ta `ModuleNotFoundError` |
| `src/ligand_defteri.py` | AŞAMA 3, AŞAMA 7 | aday seçimi ve ligand defteri çöker |

`hedefler.py` ile `ARAYUZ_BASLAT.py` **aynı commit'te** (`560dc58`)
son kez değişmiş: hedef seçilebilirlik eklenirken modül `src/`'ye
konmuş ama başlatıcının listesi güncellenmemiş. Yani **Colab yolu
`560dc58`'den beri hiç çalışmıyordu** ve bunu kimse göremiyordu, çünkü
başlatıcı "11/11 tamam" diyordu. `ligand_defteri.py` ise bu oturumda
aynı tuzağa düştü.

Düzeltme iki parçalı:
* Yönlendirme artık **yapısal**: `src/` içindeki **her** `.py` `src/`'ye
  gider. İzin listesi yalnızca eksiklik raporu için kullanılır (ve
  `hedefler.py` + `ligand_defteri.py` ona da eklendi).
* `tests/test_baslatici.py`: depodaki **her** `src/*.py` modülünün
  `src/`'ye gittiğini ve eksiklik raporunun hepsini kapsadığını
  denetleyen 5 yeni kontrol. Yani bundan sonra `src/`'ye yeni bir modül
  eklenip başlatıcı güncellenmezse test kalır.

Ayrıca `tests/test_baslatici.py` klasör girdilerini **dosya sayıyordu**:
`git archive` ile üretilen zip `tests/` diye bir dizin üyesi de taşır
(elle yapılmış eski zip taşımıyordu), bu yüzden sağlam bir zip'te test
yanlış yere kalıyordu. Başlatıcının kendisi bu üyeleri doğru atlıyor.

**Ders:** izin listesiyle yönlendirme, sessiz kayıp üretir. Ligand
defterinde kurduğumuz ilkenin aynısı burada da geçerli — düşen şey
görünür olmalı. Başlatıcının "başarılı" raporu, kusuru gizleyen şeyin
ta kendisiydi.

**8) ARAYÜZ TEK KULLANICILIKTI — KAPANDI (10 Aralık 2026).**

Araç "araştırmacılar ligandlarını tek bir site üzerinden kontrol etsin"
diye yapılıyor (bkz. 2.3), ama arayüz tek kişilik bir kumanda paneliydi.
Üç ayrı sessiz sızıntı vardı ve **hiçbiri ekranda bozuk görünmüyordu**:

| sızıntı | kaynak | kullanıcıya görünen |
|---|---|---|
| B'nin koşusu A'nın sonuçlarının üzerine yazıyordu | tek `GBM_ROOT` | hiçbir şey; tablolar dolu, ama başkasının verisiyle |
| herkes herkesin sonucunu görüyordu | tek `config.RESULTS_DIR` | hiçbir şey |
| biri hedefi VEGFR2 yapınca **herkesin** hedefi değişiyordu | `config.HEDEF` modül değişkeni | hiçbir şey |
| ikinci istek reddediliyordu | `YONETICI = IsYoneticisi()` + kilit | "Zaten bir koşu sürüyor" |

**Çözüm: çalışma alanları.** `app/alanlar.py` — her tarayıcıya 16 haneli
bir alan anahtarı, her anahtara kendi `GBM_ROOT`'u
(`alanlar/<anahtar>/`). Anahtar tarayıcıda (`gr.BrowserState`) durur.

* `config.kok_sec()` — çalışma anında kökü ve ona bağlı **tüm** yolları
  yeniden bağlar. `app/sonuclar.py` config'in modül değişkenlerini 45'ten
  fazla yerde okuduğu için her okuma yolunu parametreye çevirmek yerine
  okuma anında kök değiştiriliyor.
* `alanlar.alan_baglami()` — bunu **tek bir kilit altında** yapar ve
  çıkışta geri alır. Global durum değiştiği için şart: iki isteğin araya
  girmesi A'ya B'nin sonucunu gösterirdi.
* `@alanli` sarmalayıcısı — her Gradio olayının ilk girdisi alan
  anahtarıdır; handler o alanın bağlamında koşar.
* Hedef artık alanın künyesinde (`alan.json`) durur, modül değişkeninde
  değil. Çözülemeyen hedef alanı kilitlemez: varsayılana döner ve künyeyi
  düzeltir.
* `bin/` **paylaşılır** (`GBM_BIN`): vina/gnina kullanıcıya göre
  değişmez ve GNINA 1.9 GB'tır.

**Kuyruk.** `IsYoneticisi.baslat()` artık süreç başlatmaz; komutu, ortamı
ve günlük yolunu **dondurup** (`Istek`) kuyruğa koyar. Donduruyoruz çünkü
istek kuyruktan çıktığında config pekâlâ **başka** bir kullanıcının
alanına bakıyor olabilir. Eş zamanlı sınır donanım kaynaklı (varsayılan 1,
`GBM_ES_ZAMANLI` / `--es-zamanli`), ama **istek reddedilmiyor**: sıraya
giriyor, sırası söyleniyor, yer boşalınca kendiliğinden başlıyor. Kuyrukta
bekleyen istek DURDUR ile iptal edilebilir — hiçbir hesap başlamadığı için
kaybedilen iş olmaz.

**Kuyrukta iki tuzak vardı, ikisi de koda yazıldı:**
* *Kilit sırası.* Her yerde önce `Kuyruk._kilit`, sonra
  `IsYoneticisi._kilit`. `durum()` bu yüzden sırayı kendi kilidini almadan
  **önce** okur.
* *"Koşu bitti" olayı tek haberci olarak YETMİYOR.* Bitişi haber veren
  çağrı (`_oku`'nun `finally`'si) okuyucu iplik henüz yaşarken geliyor; o
  anda `calisiyor()` drenaj payı yüzünden hâlâ `True`, yani yer boş
  görünmüyor. Tek haberci bu olsa kuyruktaki istek **sonsuza** beklerdi ve
  hiçbir hata çıkmazdı. Bu yüzden bekleyen varken çalışan bir bekçi ipliği
  var.

**Bu işi yaparken BENİM yaptığım iki hata — ikisi de regresyon testine
dönüştürüldü:**

1. **`alan_degistir` parametre sayısı.** Sarmalayıcı ilk girdiyi anahtar
   olarak **tüketiyor**; iç fonksiyon hâlâ bir parametre bekliyordu.
   Sonuç: butona basınca `TypeError`, ekranda kırmızı "Hata" rozeti.
   Testler bunu yakalamadı çünkü yalnızca **bağlantıyı** denetliyorlardı,
   **aritmetiği** değil. Artık `tests/test_alanlar.py` her olayın girdi
   sayısıyla handler'ın parametre sayısını karşılaştırıyor; denetimin
   gerçekten çalıştığı, hata bilerek geri konularak doğrulandı.
2. **`gr.BrowserState` sırrı.** Gradio `secret` verilmezse her sunucu
   başlangıcında **rastgele** bir anahtar üretiyor. Eski değer çözülemiyor,
   boş sayılıyor ve kullanıcıya **yeni (boş) bir alan** açılıyor — yani
   sunucunun her yeniden başlaması, kişinin saatler süren koşusunun
   sonuçlarını görünmez yapardı. Veri silinmez, ama kullanıcı onu bir daha
   bulamaz. Bu ancak sunucu yeniden başlatılıp sayfa açılarak görüldü.
   Çözüm: `alanlar.tarayici_siri()` — `alanlar/.tarayici_siri` dosyasında
   kalıcı sır. Test **ayrı süreçler** koşturarak sınıyor; aynı süreçte
   sabit olması hiçbir şey kanıtlamaz.

**Doğrulandı (gerçek sunucu, WSL, 10 Aralık 2026):**
* İki alan ard arda koşturuldu; her birinin günlüğü **kendi** klasöründe
  oluştu, sunucu köküne hiçbir koşu günlüğü yazılmadı, iki alt süreç de
  **aynı paylaşılan** `bin/`'i aldı.
* İkinci istek reddedilmedi: "Kuyruğa alındı — sırada 1. istek sensin";
  birinci bitince **kendiliğinden** başladı.
* Tarayıcıda: `b6ee193b01d74ab2` alanı VEGFR2'de (CHEMBL279 / 4ASD, kapı
  "ilaç-benzerliği"), `9925e8b0c3d7e80e` alanı EGFR'de — aynı sunucuda,
  aynı anda, birbirini etkilemeden.
* Sunucu **iki kez** yeniden başlatıldı; anahtar `d4c898e2d1d24094` ve
  açılış tarihi 14:47 aynen geri geldi.

**Ders:** tek kullanıcılık bir araçta "global modül değişkeni" rahattır;
çok kullanıcılıda **sessiz veri karışması** demektir. Sızıntının hiçbiri
ekranda görünmediği için bunları ancak **yapısal** bir denetim yakalar:
`tests/test_alanlar.py` arayüzü AST olarak okuyup her olayın ilk
girdisinin alan anahtarı olduğunu ve her handler'ın `@alanli` sarıldığını
doğruluyor. İki istisna (`alan_degistir`, `alan_sifirla`) **adıyla**
listeli ve liste kapalı: üçüncü bir olay bu kuralı atlayamaz.

**9) YERLEŞTİRME BÜTÇESİ — kalabalıkta kuyruk yerine kısaltma (10 Aralık 2026).**

Kuyruk (kusur 8) çalışıyor ama tek seçenek olmamalı: kalabalıkta herkesi
bekletmek yerine herkesin koşusunu **kısaltma** seçeneği de olsun.

**ÖNCE ÖLÇTÜM, ÇÜNKÜ SEZGİ YANLIŞTI.** "Bir kullanıcının 200 bileşikle
çalışmasıyla dört kullanıcının 50 bileşikle çalışması arasında fark yok"
varsayımı **tersine** çıktı:

| girdi | havuz | kip | **yerleştirilen** | süre |
|---|---|---|---|---|
| 200 | ~105 | TARAMA | **20** | ~29 dk |
| 50 | ~26 | KONTROL | **26** | ~38 dk |
| 5 | 5 | KONTROL | **5** | ~7 dk |

4 × 50 bileşik = **104** yerleştirme; 1 × 200 bileşik = **20**. Yani dört
küçük kullanıcı, bir büyük kullanıcıdan **5 kat** pahalı. Sebep kusur 3'te
eklediğimiz kontrol kipi: küçük girdide HEPSİ yerleştiriliyor, büyük
girdide yalnızca üst dilim. **Bu yüzden kısılacak şey "bileşik sayısı"
değil, YERLEŞTİRME sayısıdır.** Girdi sayısını kısmak yükü yanlış ölçer.

**Kurulan düzen.** `config.YERLESTIRME_BUTCESI = 50` — sunucunun bir
**kuyruk turunda** üstlendiği toplam yerleştirme. "Aynı anda" demek yanlış
olurdu: eş zamanlı sınır 1 iken koşular ardışıktır, bütçenin gerçek işlevi
kuyruğun kaç kişi beklerse beklesin ~aynı sürede bir tur atması, yani
kimsenin beklemesinin kullanıcı sayısıyla büyümemesi. Etkin çalışma alanı sayısına bölünür:
1→50, 2→25, 4→12, 8→6, 10+→5. İki kenar koşul bilinçli:

* **Tavan = `HEPSINI_YERLESTIR_SINIRI` (50).** Tek kullanıcı varken
  davranış HİÇ değişmiyor; bütçe ancak kalabalıkta devreye giriyor.
* **Taban = 5.** Kendi 5 ligandını kontrol eden araştırmacıya 2 sonuç
  vermek, hiç vermemekle aynı kapıya çıkar. Taban yüzünden bütçe
  yetmezse fazlası **kuyruğa** kalır: iki mekanizma birbirinin yerine
  değil, arka arkaya çalışıyor.

**Ayrı kod yolu açılmadı.** Bütçe, AŞAMA 3'ün zaten kullandığı üç sınırı
(`hepsi_siniri`, `n_min`, `n_max`) kısıyor; seçim, kip kararı ve
"yerleştirilemedi" raporu sınanmış tek yoldan geçmeye devam ediyor.
`config.butce_sinirlari()` bunu yapıyor ve `n_min`'i de kısıyor — çünkü
`TOP_N_MIN=20` iken bütçe 12 olsa `np.clip(.., 20, 12)` ters sınırlarla
çağrılır ve numpy **alt** sınırı uygular, yani bütçe sessizce aşılırdı.
Bu, 63 (bütçe, havuz) bileşimiyle sınanıyor.

**Kısıntı sessiz değil.** AŞAMA 3, bütçe OLMASAYDI ne seçileceğini aynı saf
fonksiyonu ikinci kez çağırarak **ölçüyor** (uydurmuyor) ve farkı sayıyla
söylüyor. Gerçek veride doğrulandı (havuz 105, `GBM_BUTCE=12`):

```
> KIP   : TARAMA -- 105 molekulun en iyi 12 tanesi, ~18 dk
> BUTCE : sunucu paylasimli -- bu kosuma 12 yerlestirme hakki dustu
[UYARI] SUNUCU YOGUN: butce olmasa 20 molekul yerlestirilecekti; bu
        kosumda 12 tanesi yerlestiriliyor, 8 tanesi yerlestirilmiyor.
        Molekuller SILINMEDI -- sunucu bosaldiginda ayni ligandlarla
        yeniden kosarsan hepsi yerlestirilir.
```

Özet JSON'a `sunucu_butcesi`, `butcesiz_secilecekti`,
`butce_yuzunden_yerlestirilmeyen` yazılıyor.

**Kilit sırası.** Bütçe `etkin_yoneticiler()` üzerinden hesaplanıyor, o da
diğer yöneticilerin `durum()`unu çağırıyor, o da Kuyruk kilidini alıyor.
Bu yüzden hesap **kendi kilidimizi almadan önce** yapılıyor (kusur 8'de
konan kural: her yerde Kuyruk → IsYoneticisi). Testte kaynak sırası da
denetleniyor.

**Kapatılabilir:** `--butce 0` ya da `config.YERLESTIRME_BUTCESI = 0`.
O zaman kimse kısılmaz, kalabalık kuyrukta bekler.

**Bilinen sınır — bütçe adaletli değil, sadece sınırlı.** Pay istek kuyruğa
girerken hesaplanıp donuyor; koşan isteklerin payı sonradan yeniden
hesaplanmıyor. Yalnızken başlayan 50 alır, arkasından gelen üç kişi 12'şer.
Tahmin edilebilirliği adaletin önüne koyduk: kullanıcıya başlarken
söylenen sayı değişmiyor.

**10) KULLANICI ARTIK BÜTÇE YERİNE BEKLEMEYİ SEÇEBİLİYOR (10 Aralık 2026).**

Kusur 9'un açık bıraktığı şey: `--butce 0` **tüm sunucuyu** kuyruk kipine
alıyordu, yani operatörün kararıydı. Tek tek araştırmacı "benim ligandlarım
az, hepsinin yerleştirilmesini isterim, beklerim" diyemiyordu. Çalıştır
sekmesine iki seçenekli **Yerleştirme kipi** eklendi.

**Asıl tasarım sorusu şuydu: Tam kip neyin karşılığında veriliyor?** Bütçeyi
sadece kaldırmak, seçeneği anlamsız kılardı — herkes Tam'ı seçer, bütçe
hiç devreye girmez ve kuyruk yine kullanıcı sayısıyla uzar. Bedel
araştırmacının KENDİ beklemesi olmalı, başkasının değil. Kural
(`Kuyruk._secilebilir_kilitli`):

* Tam kipli istek yalnızca **hiçbir koşu sürmüyorken** ve **kuyrukta normal
  kipli bekleyen yokken** başlar.
* Yani arkadan gelen her normal istek onun önüne geçer. Tam kip kimseden
  yerleştirme çalmaz; sırasını verir.

**Burada bir kilitlenme tuzağı var ve ona düşmemek için kural böyle
yazıldı.** "Kuyrukta başka bekleyen yok" koşulunu `len(self._bekleyen) == 1`
diye yazmak doğal görünüyor — ama iki Tam kipli istek aynı anda beklerse
ikisi de "kuyrukta başka biri var" deyip **sonsuza kadar** beklerdi. Hiçbir
hata çıkmaz, iki kullanıcı sadece sıralarının hiç gelmediğini görürdü.
Koşul bu yüzden "normal kipli bekleyen yok" diye yazıldı; Tam kipliler kendi
aralarında FIFO koşar. Testte iki Tam isteğin birbirini kilitlemediği ayrıca
sınanıyor.

**Eş zamanlı sınır 1'den büyük olsa bile** Tam kipli istek koşan bir işin
yanına sokulmuyor: bütçeden feragat ettiği için sunucunun tamamını istiyor.

**Dürüstlük gereği iki şeyi ekranda yazıyoruz:**
* Tam kip beklerken **sıra numarası gösterilmiyor** — yanıltıcı olurdu, 1.
  sırada olsa bile arkadan gelen her istek önüne geçiyor. Yerine beklemenin
  gerçek kuralı ve kaç isteğin onu geçebileceği yazıyor.
* **Starvation gerçek ve açıkça söyleniyor:** sunucu hiç boşalmazsa koşu hiç
  başlamayabilir. DURDUR'a basıp Hızlı kipe dönmek her an mümkün ve hiçbir
  hesap başlamadığı için kayıp olmuyor.

**Yakalanan hata (kusur 8'dekinin aynısı).** `@alanli` sarmalayıcısı ilk
girdiyi çalışma alanı anahtarı olarak yutuyor, bu yüzden kip İKİNCİ
argüman. Testi ilk yazdığımda `tus_tam("tam")` çağırdım; "tam" anahtar
sayıldı, kip varsayılanda kaldı ve üç denetim birden düştü. Hata testte
olduğu için kodu bozmadı, ama aynı tuzağın kodda da olabileceğini
gösterdiği için `test_giris.py`'ye dört tuşun DÖRDÜNÜN de kipi gerçekten
ilettiğini doğrulayan denetim eklendi: biri atlanırsa kullanıcının seçimi
sessizce yok sayılır, ekranda hiçbir hata görünmez.

**Bilinmeyen değer HIZLI sayılıyor** (`arayuz.tam_mi`): kazayla gelen bir
girdi yüzünden kimse farkında olmadan tüm sunucuyu bekletmeye başlamasın.

**11) HEDEFE BAĞLI İŞ DÖRT KEZ YAPILIYORDU — PAYLAŞILAN ÖNBELLEK
(10 Aralık 2026).** §2.5'in 5 numaralı açık işi.

Çalışma alanları (kusur 8) kullanıcıları doğru biçimde ayırdı, ama bir
bedeli vardı: aynı hedefle çalışan dört kişi, **kullanıcının
bileşiklerinden tamamen bağımsız** olan işi dört kez yapıyordu — ChEMBL
indirmesi, B3DB indirme + BBB eğitimi, chemprop eğitimi, PDB indirme +
redocking doğrulaması.

`src/onbellek.py` bunu bir kez yapıp paylaşıyor. Dört grup: `chembl`
(aşama 1), `bbb` (aşama 2, **hedeften tamamen bağımsız** — BBB modeli
bariyeri öğreniyor, proteini değil, bu yüzden hedefler arasında da
paylaşılıyor), `model` (aşama 3), `yapi` (aşama 4).

**EN TEHLİKELİ KAZA, YAZARKEN YAKALANDI.** İlk tasarımda `model` grubu
`chemprop_data` dizinini **bütün olarak** alıyordu. O dizinin içinde
`cmnpd_smiles_only.csv` var: **kullanıcının bileşik kütüphanesi**. Yani
önbellek bir kullanıcının kütüphanesini paylaşıma sokup diğer herkesin
alanına kopyalayacaktı — ve bu tamamen sessiz olacaktı, önbellek
çalışmaya devam ederdi. Bölme dosyaları artık tek tek sayılıyor, ve
**ikinci bir savunma hattı** olarak yayınlama yasak desene (`cmnpd`,
`bbb_filtered`, `dl_selected`, `docking_*`, `ligands`, `poses`...) uyan
bir dosya görürse grubu **tümden reddediyor** — atlamıyor, çünkü eksik
bir girdi sonradan "geçerli" diye geri alınırdı. Testte hem gerçek
grubun kullanıcı dosyasını almadığı hem de süzgecin devreye girdiği
sınanıyor.

**ÖNBELLEK HİÇ DEĞİŞTİRİLMEZ, BAĞ KULLANILMAZ.** Girdi bir dizin olarak
bir kez, `os.replace` ile atomik biçimde konur ve bir daha asla yazılmaz;
geri alma **kopyalama** ile yapılır. §2.5'te bu iş için "symlink/hardlink
tehlikeli" diye not düşmüştük ve doğruydu: aşama 3 her koşuda
`shutil.rmtree(MODEL_DIR)` yapıyor, aşama 4 `receptor.pdbqt`'yi yeniden
üretiyor. Bağlanmış bir dosyayı ezmek önbelleği ve onu kullanan her alanı
bozardı. Disk ödüyoruz, CPU kazanıyoruz.

**YANLIŞ ÖNBELLEK = SESSİZCE YANLIŞ BİLİM.** Bu yüzden parmak izinde
yalnızca sonucu değiştiren şeyler var; `model` için en önemlisi **eğitim
verisinin içerik özeti**: ChEMBL dökümü değiştiyse eski model o veriye ait
değildir. Eğitim verisi yoksa özet boş olur, o zaman parmak izi hiçbir
şeyi ayırt etmez — bu durumda önbellek **hiç kullanılmıyor**
(`parmak_gecerli`, "zorunlu" alanlar). Üretim kodu değişince
`ONBELLEK_SURUMU` elle artırılıyor.

**MODEL VE BÖLME TEK PARÇA.** Önbellekten gelen model **tam olarak** o
bölmeyle eğitildi. Bölmeyi yeniden hesaplayıp eski modelle ölçmek,
modelin eğitimde gördüğü molekülleri test setine sokabilirdi — metrikler
sahte biçimde iyi çıkardı. Bu yüzden model önbellekten geldiğinde bölme de
aynı girdiden okunuyor; bölme okunamazsa **model de kullanılmıyor**. Buna
karşılık test tahmini **her koşuda yeniden yapılıyor**: ekrandaki metrik
kopyalanmış değil, o an ölçülmüş.

**REDOCKING GÜVENLE DEĞİL ÖLÇÜMLE YENİDEN KULLANILIYOR.** Bir redocking
sonucu belli bir `receptor.pdbqt`'ye aittir. Hazırlık adımları her koşuda
yeniden koşuyor (saniyeler sürer, araç sürümleri değişmiş olabilir), bu
yüzden o an üretilen PDBQT'nin özeti önbellekteki künyeye yazılmış özetle
**birebir** aynı değilse sonuç kullanılmıyor ve redocking yeniden
yapılıyor. Geçmeyen bir redocking hiç yayınlanmıyor.

**YEDEK RF MODELİ ASLA YAYINLANMIYOR.** O bir D-MPNN değil; aynı parmak
izi altında saklanırsa başka alanlar onu D-MPNN sanıp kullanırdı.

**CANLI DOĞRULAMA.** İki alan kuruldu, aralarında paylaşılan bir önbellek
verildi. Alan A aşama 1'i koştu ve girdiyi yayınladı. Alan B'de ChEMBL
dosyası **hiç yoktu**; aşama 1'i koştu, günlüğe
`ONBELLEK chembl: 2 dosya paylasilan girdiden alindi` yazdı, ChEMBL'e
**hiç bağlanmadı** ve aynı 28 371 ham kayıt / 9 877 molekülü üretti. İki
alandaki dosyaların SHA-256'ları birebir aynı.

**CANLI DOĞRULANAMAYAN:** bu makinedeki WSL venv'inde **chemprop kurulu
değil** (aşama 3 yedek RF'ye düşüyor), bu yüzden "eğitim atlandı" yolu
gerçek bir D-MPNN ile denenemedi. Yayınlama guard'ı ise canlı doğrulandı:
yedek modelle koşan aşama 3 önbelleğe **hiçbir şey yazmadı**. `model`
grubunun yayınlama/geri alma mantığı birim testlerinde kapsanıyor.

**CANLI DENEMEDE ÇIKAN İKİ KUSUR (ikisi de yalnızca sunucuyu açınca
görülür, birim testi göstermezdi).**

*(a) Arayüz, alt süreçlerin kullandığından BAŞKA bir önbelleğe bakıyordu.*
`GBM_ONBELLEK` yalnızca alt sürece geçiyordu. Sunucu sürecinde değişken
olmadığı için `onbellek.kok()` `config.PROJECT_ROOT`'a düşüyordu — o da
`alan_baglami` içinde **alanın** kökü. Yani kart her zaman "0 girdi"
yazıyordu, önbellekte girdi olsa bile. Sunucu artık açılışta kendi
ortamına da yazıyor (operatör `GBM_ONBELLEK` vermişse ezmiyor; alt
süreçler mirasla alıyor, `alt_surec_ortami` ayrıca açıkça geçirmeye
devam ediyor).

*(b) Hedef değişince alan kartı yenilenmiyordu.* Kartta hedef adı **ve o
hedef için hazır önbellek grupları** yazıyor, ama `hedef_uygula`
çıktılarında `alan_kart` yoktu: kullanıcı hedefi değiştirdikten sonra
eski hedefin bilgisine bakıp duruyordu. Dört dönüş noktasının hepsine
eklendi. Canlı doğrulama: VEGFR2 → EGFR geçişinde kart `hedef: egfr`'ye
döndü ve `Bu hedef icin HAZIR: chembl (asama 1)` yazdı.

*(c) "Paylaşıma yazıldı" satırı yanıltıcıydı.* Önbellekten geri alan bir
koşu da `yayinla()` çağırıyor (var olan girdiye dokunmadan dönüyor), ama
günlüğe yeni bir iş yazılmış gibi satır düşüyordu. Artık yalnızca
gerçekten yeni girdi yazıldığında yazıyor.

**YOL BOYU BULUNAN AYRI BİR KUSUR — DAĞITIM ZIP'İ BOZUKTU.**
`test_baslatici.py`, `src/*.py` modüllerinin Colab paketine girdiğini
denetliyordu ama **`app/*.py` için aynı denetim yoktu**. Bu yüzden bir
önceki commit'te eklenen `app/alanlar.py` zip'e hiç girmemişti:
`arayuz.py` onu import ediyor, yani zip'ten kuran biri arayüzü
açamazdı ve hiçbir test bunu göstermiyordu. Denetim app/ için de
eklendi, iki modül listelere girdi ve zip `git archive` ile yeniden
üretildi (artık 14 src + 4 app modülü).

**12) KÜÇÜK GİRDİDE KONSENSÜS — ÇÖKMEK YERİNE "HESAPLANAMAZ"
(11 Aralık 2026).**

Açık iş 4'ün tarifi eskimişti ve **ölçmeden düzeltmeye başlasam yanlış
şeyi düzeltecektim.** Tarif "`consensus_z` N=1'de 0.000 gösteriyor"
diyordu. Sentetik tabloyla ölçtüm:

| girdi | eski davranış |
|---|---|
| N=1, N=2 | `RuntimeError: Konsensus icin en az 2 bilesen gerekli, 0 bulundu. Onceki asamalarin ciktilarini kontrol et.` |
| N=5, bütün skorlar aynı | aynı hata |
| N≥3, değişken | doğru çalışıyor |

Yani 0.000 yazmıyordu, **çöküyordu** — aşamaya sonradan eklenen
`n_ok < 3` koruması semptomu değiştirmiş. Dahası mesaj **yanlış yeri
suçluyordu**: "önceki aşamaların çıktılarını kontrol et" diyor, oysa
önceki aşamalar kusursuz; sorun molekül sayısının azlığı. Tek ligandla
koşan bir araştırmacı aracın bozuk olduğunu sanıyordu.

İKİ SEBEP AYRILDI. `build_consensus` artık her atlanan bileşen için
sebebi kaydediyor:
  * **kolon hiç yok** → gerçek kusur, hâlâ `RuntimeError`, ve mesaj artık
    hangi kolonların eksik olduğunu sayıyor.
  * **veri şekli** (molekül az / değişim yok) → **göreli skor
    hesaplanamaz**. Bu bir kusur değil, doğru cevap.

NEDEN 0.0 YAZMAK YANLIŞTI: z-skoru 0.0 "ortalama" demektir. Tek molekülde
"ortalama" diye bir şey yoktur; doğru cevap "hesaplanamaz". `consensus_z`
artık NaN kalıyor, rapor ve site **"0.000 değil, yok"** diye yazıyor.

SIRALAMA MUTLAK ÇAPAYA DÜŞÜYOR. Göreli skor yoksa sıralama Vina
afinitesine (kcal/mol) göre yapılıyor ve bu günlükte, raporda, özet
JSON'da (`siralama_olcutu`) ve sitede açıkça yazıyor. Vina da yoksa tablo
**sırasız** bırakılıyor — uydurma bir sıra vermektense.

KONTROLÜN SIRASI UYDURULMUYOR: konsensüs yoksa "Erlotinib'in konsensüs
sırası" diye bir şey de yok. Yerine her N'de geçerli olan mutlak kıyas
veriliyor: kontrolün kendi kcal/mol değeri ve ondan daha iyi bağlanan
aday sayısı.

Eşik 3 keyfi değil: 2 molekülde z-skorları hangi iki sayı olursa olsun
zorunlu olarak +1/-1 çıkar, yani bilgi taşımaz.

CANLI DOĞRULAMA: gerçek EGFR tablosundan **tek satırlık** bir alan
kurup aşama 6 ve 7 koşturuldu. Aşama 6 çökmedi; `KONSENSUS Z-SKORU:
HESAPLANAMAZ`, `siralama olcutu: vina_affinity (mutlak, kcal/mol)`
yazdı, grafiği yer tutucuyla değiştirdi, `consensus_z` kolonunu NaN
bıraktı. `veri.json`'da değer `null` (0.0 değil), yayınlanan sitede
"SINIR — Konsensüs (göreli Z) skoru bu koşuda HESAPLANAMADI..." notu
göründü. Aşama 7 hatasız bitti.

Konsol metni ASCII (bazı terminaller Türkçe harfi bozuyor), rapor ve site
metni düzgün Türkçe; ikisi aynı yerde üretiliyor ki birbirinden kopmasın.

**13) AYNI DOSYAYI YÜKLEYEN İKİ KİŞİ 3B ÜRETİMİNİ İKİ KEZ ÖDÜYORDU
(11 Aralık 2026).**

Önbellek (kusur 11) hedefe bağlı işleri paylaştı, ama kullanıcının kendi
kütüphanesinden türeyen pahalı iş dışarıda kalmıştı: 3B konformer üretimi.
Ölçüm: 20 molekül / 67 s, yani 200 molekülde ~11 dakika — her koşuda
yeniden.

GİZLİLİK ÇATIŞMASI, VE KARARI. Bu grubun girdisi kullanıcının
molekülleri. Paylaşılan önbellek sunucu kökünde duruyor ve o diski
okuyabilen herkes içindekini görür; çalışma alanlarının bütün varlık
sebebi "ligandların yalnızca senin alanında" sözüydü. Bu yüzden
`konformer` grubu **varsayılan olarak alanın kendi dizinine**
(`<alan>/onbellek-ozel/`) yazıyor: aynı kullanıcı aynı dosyayla yeniden
koştuğunda bedava, kimse kimsenin molekülünü görmüyor. Paylaşım
operatörün açık tercihine bağlı: `GBM_ONBELLEK_LIGAND=1`. Bunu açmanın ne
anlama geldiği ARAYUZ.md'de yazıyor.

Süzgeç (KULLANICIYA_AIT) bu grup için uygulanmıyor — orada kullanıcı
dosyası kaza değil, grubun tanımı — ama bayrak **grup tanımından**
okunuyor, çağırandan değil, ve diğer dört grup için hiç gevşemiyor.

ANAHTAR SEÇİMİ CANLI DENEMEDE DEĞİŞTİ. İlk tasarım, DEVAM.md'nin
önerdiği gibi süzülmüş CSV'nin **dosya özetini** anahtar yapıyordu. İki
koşu arka arkaya denendi: önbellek **hiç tutmadı**, her koşuda yeni girdi
açıldı. Sebep ölçüldü — CSV'ler son hanede farklıydı:

```
0.6566290143938754   (1. koşu)
0.6566290143938756   (2. koşu)
```

RandomForest tahmininin ağaç toplamında kayan nokta sırası değişiyor.
Yani dosya özeti anahtarı her koşuda bozuyor; önbellek hiç tutmuyor ama
**diski doldurup duruyordu**. Anahtar artık (kimlik, SMILES) kümesinin
sıralanmış özeti: konformer geometrisini belirleyen şey o gürültü değil,
molekül kümesi. Eşik, kapı modu, BBB modeli — hepsinin etkisi hangi
molekülün kümede olduğuna yansıyor, o da özete giriyor. Zaman aşımı da
parmak izinde: hangi molekülün atlandığını belirliyor.

GÜVENE DEĞİL ÖLÇÜME DAYANIYOR: geri gelen SDF'in içindeki kimlikler bu
koşunun süzgecinden geçen kümeyle karşılaştırılıyor; tutmazsa önbellek
bırakılıp 3B yeniden üretiliyor.

GİZLENMEYEN SINIR: geri alınan SDF'e yazılmış özellik etiketleri (MW,
cLogP, TPSA, bbb_prob) önbelleğe yazan koşunun değerleri ve bu koşunun
CSV'sindekilerden 16. anlamlı hanede farklı olabilir. Sonraki aşamalar bu
SDF'ten yalnızca **kimlik ve 3B koordinat** okuyor (özellikler CSV'den
geliyor), bu yüzden fark hiçbir sayıya girmiyor. Kodda yorumla yazılı.

CANLI DOĞRULAMA: iki alan, ortak bir paylaşım dizini, 25 molekül girdi.
  * Aynı alan, ikinci koşu: `1 dosya alanina ait onbellekteki girdiden
    alindi`, `3B uretim: ATLANDI`, `SDF kimlikleri bu kosunun kumesinde:
    19 / 20`. **1 dk 21 s → 10,4 s.**
  * Başka alan, paylaşım kapalı: girdiyi **görmedi**, kendi 3B'sini üretti.
  * `GBM_ONBELLEK_LIGAND=1` ile: B alanı A'nın konformerlerini aldı,
    **10,3 s**.

MESAJ DÜZELTİLDİ: ilk hâli özel grup için de "paylasima yazildi — diğer
alanlar da kullanacak" diyordu. Yanlış, ve kötüsü kullanıcı molekülünün
paylaşıldığını sanırdı. Artık "SENİN ALANININ önbelleğine yazıldı ...
(başka alanlar görmüyor)".

**14) DİSK SONSUZA KADAR BÜYÜYORDU (11 Aralık 2026).**

İki şey hiç silinmiyordu: çalışma alanları (`alanlar/<anahtar>/`) ve
parmak izi değişince yerinde kalan önbellek girdileri. Bir dönem dersinde
siteyi açan 40 kişi 40 alan bırakıyor, her biri içinde kendi kütüphanesi,
SDF'leri, docking klasörü ve logu. İlk haber, bir koşu "disk full" ile
çöktüğünde geliyordu.

`app/temizlik.py` eklendi. **VARSAYILAN OLARAK HİÇBİR ŞEY SİLMEZ** —
yalnızca rapor verir; silmek için `--uygula` gerekir. Bu bir üslup
tercihi değil: alanın içindeki şey bir araştırmacının saatler süren
koşusunun sonucu, hesabı yok, e-postası yok, yedeği yok. Yanlış silinen
geri gelmiyor ve kimseye haber verilemiyor. Açık iş 8'in sorduğu
"kullanıcıya nasıl haber verilir" sorusunun cevabı bu: **verilemez**, o
yüzden karar operatörde.

KORUMALAR (hepsi test edildi):
  * Yalnızca alan anahtarı desenine (`[0-9a-f]{8,64}`) uyan dizinler
    silinebilir. `.tarayici_siri` asla — o dosya silinirse **herkes**
    tarayıcısındaki anahtarı kaybeder.
  * Künyesi okunamayan, yani **yaşı bilinmeyen** alan silinmez. Aksi
    halde bir künye yazma hatası alan silinmesine dönüşürdü.
  * Koşusu süren / kuyrukta bekleyen alanlar `koru` ile dışarıda; kontrol
    aday listesinde, silme anında değil. (Ayrıca yaş eşiği kendiliğinden
    koruyor: koşan bir alanın künyesi dakikalar önce güncellenmiş olur.)
  * Önbellek girdisinin yaşı **son kullanım izinden** ölçülüyor
    (`onbellek/<grup>/<parmak>/son_kullanim`). Dosya tarihine bakılamazdı:
    önbellekten **okumak** dosyalara dokunmuyor, yani her koşuda
    kullanılan bir girdi de "çok eski" görünüp silinirdi. İz ayrı bir
    dosyada, çünkü girdinin verisi ve künyesi bir daha asla yazılmıyor.
  * Yarım kalmış yayınlama artıkları (`.gecici-*`) tanınıyor.

YOL BOYU BULUNAN İKİ KUSUR:
  * **Betik yanlış yere bakıp "temiz" diyordu.** `AL.ALANLAR_DIZIN`
    modül import anında yakalanıyor; betik `--kok` bayrağını
    importlardan *sonra* işliyordu. Dahası `GBM_ROOT` verilmemişse
    config'in gömülü varsayılan kökü bu depo değil. Sonuç: olmayan bir
    dizine bakıp "0 silinmeye aday" yazıyordu — ve bu çıktı "temiz" gibi
    okunuyordu. Dizin artık her çağrıda yeniden türetiliyor, kök
    verilmezse betiğin bulunduğu depo kullanılıyor, ve rapor **hangi
    dizine baktığını** yazıyor (`[DIZIN YOK]` dahil).
  * **Alan kartı model ve yapı gruplarını hiç "hazır" göstermiyordu.**
    `onbellek_cumlesi` her grup için `OB.girdi_yolu(grup)` çağırıyordu ama
    `ek=` vermeden; `model` ve `yapi` parmak izlerine aşamalar `ek`
    ekliyor (dönem sayısı, redock exhaustiveness), yani hesaplanan yol
    aşamanın kullandığı yol değildi. Kart artık diskteki künyeleri okuyor
    ve kesinlik sınırını dürüstçe yazıyor: "hazır" değil **"önbellekte
    var ... büyük olasılıkla yeniden yapılmayacak"**.

### 2.6 GELİŞTİRME ALTYAPISI (11 Aralık 2026) — Student Pack değerlendirmesi sonrası

GitHub Student Developer Pack'in 82 teklifi okundu ve projenin gerçek
darboğazlarıyla eşleştirildi. **Sonuç, önce olumsuz tarafı:**

**Pack'te GPU veren tek bir teklif yok.** AŞAMA 5 (GNINA) hâlâ koşamıyor.
Doğrulananlar (sayfalardan, 11 Aralık 2026):

| Teklif | Doğrulanan | GPU |
|---|---|---|
| Camber Student | 40 CPU saati/ay, 50 GB, yalnızca 2 ve 4 çekirdekli düğüm | **0 GPU saati**; doküman: "Student does not support GPU nodes" |
| Azure for Students | $100 / 12 ay, kart gerekmiyor, yılda bir yenilenebilir; 750 saat/ay ücretsiz 2-vCPU **burstable** (B-serisi) VM | Sayfalarda **hiç geçmiyor** — kota durumu doğrulanamadı |
| Codespaces Pro | 180 çekirdek-saat/ay + 20 GB; makineler 2→32 çekirdek, 8→128 GB | Listede **GPU makine tipi yok** |

Camber'ın kendi CLI ikililerini (Vina, GNINA) koşturup koşturmadığı
**doğrulanamadı**: dokümanlar yalnızca "notebook workspace" ve "coding
agent" diyor, konteyner ya da kurulu komut satırı aracından söz etmiyor.

Ölçülen temele göre (`config.py`: 12 ligand / 17,5 dk / 4 paralel iş =
ligand başına **0,097 çekirdek-saat**) Codespaces Pro'nun 180 çekirdek-saati
kabaca **1850 ligand yerleştirmesi/ay** demek. Azure'un ücretsiz VM'i
B-serisi olduğu için sürekli %100 CPU'da taban kredi oranına kısılır —
docking tam olarak sürekli %100 CPU işi, yani 1500 çekirdek-saatin tamamı
alınamaz. Taban yüzdesi **doğrulanmadı.**

**Bu oturumda kurulan, Pack GEREKTİRMEYEN şey (en büyük kazanç):**

`.github/workflows/testler.yml` — her push'ta 17 süit / 1093 denetim,
Python 3.12 ve 3.13. Depo public olduğu için Actions ücretsiz. Süit bugüne
kadar yalnızca **elle** koşuyordu; bu oturumda bulunan kusurların en az
ikisi (dağıtım zip'inin `app/alanlar.py`'yi hiç içermemesi, satır
sonlarının elle doğrulanması) CI olsa aynı gün yakalanacaktı.

Ölçülen bağımlılık: süitin tamamı **numpy + pandas + rdkit + matplotlib +
gradio** ile geçiyor (temiz venv, 11 Aralık 2026). `torch` ve `chemprop`
gerekmiyor, yani CI ~2,5 dakika; torch kursa her koşu ~2 GB indirip 10
dakika sürerdi.

Ayrıca eklenenler:
* `tests/satir_sonu_denetimi.py` (6 denetim) — CRLF/LF artık elle değil.
* `--kapsam` + `.coveragerc` — ölçülen kapsam **%42** (6922 satır).
  Eşik **yok**: kapsam bir ölçüm, geçme koşulu değil. Codecov yalnızca
  `CODECOV_TOKEN` tanımlıysa koşuyor.
* `app/hata_bildirimi.py` (53 denetim) — Sentry, **varsayılan kapalı**.
  Gerekçe önbellek kararıyla aynı: sunucu araştırmacının kendi molekül
  kütüphanesini taşıyor. Açıkken bile yerel değişkenler, PII, çalışma
  alanı anahtarı ve ev dizini yolları gönderilmiyor; temizlik başarısız
  olursa olay hiç gönderilmiyor. **Canlı bir Sentry hesabına karşı
  denenmedi.**
* `07_yayinla.py --alan-adi` (+30 denetim) — GitHub Pages özel alan adı
  için `CNAME` ve `.nojekyll`. Geçersiz adres (şema/yol/port) **yazılmıyor**
  ve sebebi görünüyor: bozuk bir CNAME sayfayı sessizce yayından düşürür.
  Pack'teki Namecheap (.me) ve Name.com ücretsiz alan adları bu iş için.

**Alınmaya değmeyenler, sebebiyle:** Heroku ($13/ay × 24 ay) — dosya
sistemi geçici, her yeniden başlatmada çalışma alanları silinir, ayrıca
RDKit+chemprop belleği temel dyno'ya sığmaz. MongoDB Atlas ($50) — proje
bilinçli olarak veritabansız. Datadog/New Relic — tek sunucu için fazla.
Doppler/1Password — arayüz şifresi zaten sır değil (ARAYUZ.md'de yazıyor).

### 2.7 CI'NİN İLK KOŞUSU İKİ KUSUR BULDU (11 Aralık 2026)

İş akışı push edildi ve **ilk koşuda kaldı.** İkisi de yalnızca Linux'ta
görünen, Windows'ta aylarca saklı kalmış kusurlardı. Asıl koşum ortamı
(WSL/Ubuntu) da Linux olduğu için bunlar CI'ya özgü tuhaflık değil.

**15. `07_yayinla.py` notebook'u yazarken satır sonunu bozuyordu.**
`read_text` + `write_text` kullanılıyordu: `read_text` evrensel satır sonu
çevirisi yapar (CRLF → `\n`), `write_text` platformun varsayılanını yazar.
Windows'ta gidip geliyordu, hiç belli olmuyordu; **Linux'ta depoda CRLF
duran notebook'u bütünüyle LF'ye çeviriyordu** — 460 satırlık sahte diff,
ve içindeki gerçek tek satırlık değişiklik okunamaz hale geliyordu. Bu
tuzak §3.1c'de yazılıydı ama kodda kalmıştı; onu bulan şey yeni
`tests/satir_sonu_denetimi.py` oldu. Düzeltme: dosyanın kendi satır sonu
ham bayttan ölçülüp `newline=` ile açıkça veriliyor. İki platformda aynı
sonucu veren 14 denetim eklendi.

**16. `tests/durdurucu.py` fork ile sonsuz özyinelemeye giriyordu.**
Test `common._embed_worker`'ı `durdurucu.takil` ile değiştiriyor; `takil`
da gerçek işçiyi `C._embed_worker` üzerinden çağırıyordu. *spawn* ile alt
süreç `common`'ı sıfırdan import ettiği için bu doğru çalışıyor. *fork*
ile alt süreç ana sürecin belleğini miras alıyor, yani `_embed_worker`
**zaten `takil`** → `takil` kendini çağırıyor. Dört molekülün hiçbiri
gömülmüyor (`embedded=0`), SDF boş kalıyor.

Windows'ta `os.fork` olmadığı için test hep spawn koşuyordu: **fork yolu
hiç sınanmamıştı.** Kusur testin kendisinde, boru hattında değil —
`embed_dataframe`'in fork yolu doğru çalışıyor; WSL'de doğrulandı
(`embedded=3, timeout=1, timeout_ids=['TAKILAN']`). Düzeltme: gerçek işçi
**import anında** yakalanıyor, yani fork ile miras alınan değer gerçek
işçi. Geri gelmemesi için `takil()`'in gövdesi `ast` ile denetleniyor
(düz metin araması kusur açıklamasının kendisine çarpıyordu).

**Alınan ders:** iki kusur da "elle koşan süit geçiyor" denilerek aylarca
taşınmıştı. CI'nın değeri bir rozet değil, **ikinci bir platform.**

### 2.8 ÜÇ YENİ ÖZELLİK (15 Aralık 2026) — referans eşiği, çapraz hedef, off-target

**1) Referans ilaç (pozitif kontrol) kıyaslaması.**
Altyapının büyük kısmı ZATEN VARDI ve bunu ölçerek öğrendim: aşama 2 kontrolü
`is_control=1` ile ekliyor, aşama 3 onu **aday havuzunun DIŞINDA** ayrı bir
parça olarak ekliyor (`parcalar.append`), aşama 4 seçimden **sonra**
birleştiriyor (`pd.concat([sel, ctrl])`). Yani referans ilaç %10'luk kesmeye
zaten takılmıyordu. **Eksik olan**, bunu KORUYAN bir denetimdi: birinin
kontrolü `sel`'in içine alması yeterdi ve rapor sessizce "referans yok" derdi.
`tests/test_capraz_hedef.py` artık bunu yapısal olarak sınıyor.

Gerçekten eksik olanlar eklendi:
* `hedefler.py` → `kontrol_chembl` alanı. SMILES'in NEREDEN geldiği raporda
  yazsın diye var: **kaynağı gösterilemeyen bir eşik, eşik değildir.**
  SMILES'siz ChEMBL kimliği `dogrula()` tarafından reddediliyor.
* 9 hedefe klinik referans ilaç (hepsi ChEMBL REST'ten çekildi, hepsi
  `max_phase=4`, hepsi RDKit'te InChIKey ile doğrulandı). CDK2'ye **bilerek**
  konmadı: onaylı CDK inhibitörleri CDK4/6'yı hedefliyor, CDK2'yi değil.
* **c-MET** kataloğa girdi (PDB **2WGJ** = krizotinibin c-MET kinaz alanına
  bağlı yapısı, 2.0 Å; ligand `VGH`). Referansı krizotinib.
* Aşama 6 → `referans_esigi_uygula()`: `ref_vina`, `ref_delta`, `ref_ustunde`.
  **Yön kritik:** Vina'da daha negatif = daha iyi, `ref_delta = aday − referans`
  olduğu için **negatif olan iyidir.** Bir kez ters yazılsa bütün rapor
  tersine döner ve hiçbir şey çökmediği için kimse fark etmez — bu yüzden
  yön ayrıca sınanıyor. Kontrol satırının kendisi "eşiğin üstünde"
  sayılmıyor (kendisiyle kıyaslanan molekül her zaman berabere).
* Aşama 7 → sitede `Referanstan fark` kolonu, ★ işareti ve
  **"Yalnızca referanstan iyi bağlananlar"** onay kutusu.

**2) Çoklu hedef (polifarmakoloji) kesişimi** ve **3) off-target işaretlemesi**
tek modülde: `src/capraz_hedef.py`. İkisi de aynı işlem — farklı hedeflerin
sonuç tablolarını ligand kimliğinden birleştirmek. **Fark niyettedir, hesapta
değil**; iki ayrı kod yolu tutmak, ikisinden birinin sessizce bozulması
demekti. Arayüzde yeni **Çapraz hedef** sekmesi, aşama 6'da otomatik
işaretleme, sitede ⚠ ve **"Yan hedef uyarısı olanları gizle"** süzgeci.

**EN ÖNEMLİ BİLİMSEL KARAR — hedefler arası kıyas ölçütü.**
Vina afiniteleri **farklı reseptörler arasında doğrudan kıyaslanamaz**: skor
cebin hacmine ve atom sayısına göre sistematik kayar. "CMNPD123 AChE'de -9.1,
EGFR'de -8.4, demek ki AChE'yi daha çok seviyor" cümlesi **yanlıştır**. Modül
bu yüzden önce `ref_delta` (her hedefin KENDİ referans ilacına göre fark),
o yoksa `consensus_rank` kullanıyor ve **hangisini kullandığını her koşuda
yazıyor**. Mutlak kcal/mol farkı hedefler arası ölçüt olarak hiçbir yerde
kullanılmıyor.

Yan hedefte referans ilacı yoksa **uyarı üretilmiyor** ve sebebi özete
yazılıyor. Uydurma bir eşikle "temiz" raporu vermek, hiç bakmamaktan kötüdür:
araştırmacı bakıldığını sanır.

**HİÇBİR SATIR SİLİNMİYOR.** İsteğin kendi cümlesi buydu ve doğru olan da bu:
bir adayı yan hedef uyarısı yüzünden ham veriden atmak, araştırmacının
göremediği bir karar vermek olurdu.

#### Bu oturumda kendi yazdığımda bulunan kusurlar

| # | Kusur | Nasıl bulundu |
|---|---|---|
| 17 | Aşama 6 `consensus_ranking.csv`'yi referans ve yan hedef kolonları **eklenmeden ÖNCE** yazıyordu. Aşama doğru çalışıyor, konsolda doğru sayılar basıyordu; CSV eksikti. | uçtan uca koşumdan sonra CSV'yi okudum |
| 18 | Site süzgeci `yan_hedef_uyari` (sayı) anahtarına bakıyordu, ama tabloya giren kolon `yan_hedef_liste`. Onay kutusu hiç çizilmedi; çizilse de hiçbir şey süzmezdi. | üretilen HTML'de kutuyu sayınca |
| 19 | Yöntem satırlarına `<b>` ve `&#8220;` yazmıştım; `yontem_metni()`'nin her satırı `_kacir()`'dan geçiyor, sayfada `&lt;b&gt;` göründü. | üretilen HTML'i okuyunca |
| 20 | `src/capraz_hedef.py` `ARAYUZ_BASLAT.py`'nin `STAGE_FILES` listesine girmemişti → Colab yolunda ilk import'ta çökerdi. | `tests/test_baslatici.py` yakaladı (tam bu kusur için yazılmıştı) |
| 21 | **Çapraz sekmesi `demo.load` zincirinde değildi**: bileşenlerin ilk değeri modül import'unda, yani hiçbir kullanıcı yokken üretiliyor ve SUNUCUNUN kökünü gösteriyordu. Kullanıcı kendi alanında hiç koşmamış hedefleri "tamamlanmış" görüyordu. | arayüzü açıp gerçekten baktım |

21 numaralı kusur, `app/alanlar.py`'nin önlemek için yazıldığı sızıntının ta
kendisiydi ve **yalnızca arayüzü açıp bakarak** görüldü — testler geçiyordu.
Ders: yeni bir sekme eklerken `demo.load` ve alan değişimi zincirlerine
girmek zorunludur; `tests/test_arayuz.py` artık bunu da sınıyor.

**Süit:** 17 → **18 süit, 1200 denetim**, hepsi geçiyor.

### 2.9 ÜÇ HEDEFLİ GERÇEK KOŞUM (16 Aralık 2026) — EGFR + VEGFR2 + c-MET

İlk kez üç hedef gerçek veriyle koşturuldu ve çapraz hedef analizi gerçek
sonuçlar üzerinde çalıştırıldı. **Koşum sentetik değil.**

| hedef | yerleştirilen | referans eşiği | eşiği geçen aday |
|---|---:|---|---:|
| EGFR | 8 | Erlotinib −7.42 | **2 / 7** |
| VEGFR2 | 20 | Axitinib −9.74 | **0 / 19** |
| c-MET | 21 | Crizotinib −10.04 | **0 / 20** |

Ortam: WSL1/Ubuntu, venv `/home/Ersinzade/venv`, GNINA **yok** (GPU yok),
chemprop **yok** → üç hedefte de `rf_morgan_fallback`. Üçü aynı koşullarda
koştuğu için birbirleriyle kıyaslanabilir.

> **25 ARALIK 2026 DÜZELTMESİ — "chemprop yok" DOĞRU DEĞİLDİ.** chemprop
> 2.3.1 bu makinede kurulu. D-MPNN'in koşmamasının sebebi üç kod kusuruydu:
> konsol betiği PATH'te aranıyordu (venv etkin olmadan bulunamıyor),
> yedek çağrı `python -m chemprop.cli.main` chemprop 2.x'te hiçbir şey
> yapmadan 0 ile çıkıyordu, ve bölme bayrakları tanınmadığı için sessizce
> eleniyordu. Üçü de düzeltildi (DUZELTILECEKLER A5). İlk gerçek D-MPNN
> koşumu: VEGFR2, 50 tur, ~25 dk, **test R² 0,5996** — yedek Random
> Forest **0,6386**, yani D-MPNN daha iyi değil; ama seçtiği 20 adayın
> yalnızca **2'si** yedek modelinkiyle ortak. Yayın koşumları bu ölçümle
> DEĞİŞTİRİLMEDİ; yeniden koşulup koşulmayacağı Arat'ın kararı. EGFR aşama 1-5'i 10 Aralık'taki
koşumdan geldi; yalnızca 6-7 yeni kodla yeniden koşturuldu.

**Çapraz hedef kesişimi (gerçek veri):** en az iki hedefte ortak **4 aday**
(CMNPD14887, CMNPD26, CMNPD3734, CMNPD4199), **üç hedefte birden ortak 0**,
bulunduğu her hedefte referansı geçen **0**.

Bu boş sonuç bir kusur değil, kapıların farklı olmasının doğal sonucu: EGFR
ve c-MET **BBB** kapısı, VEGFR2 **ilaç-benzerliği** kapısı kullanıyor, ayrıca
her hedefin RF modeli kendi ChEMBL verisiyle eğitiliyor. Aday havuzları bu
yüzden ayrışıyor. Arayüz ve CLI bunu düz bir dille söylüyor.

**VEGFR2 sonucu referans eşiğinin ne işe yaradığını tek başına gösteriyor.**
Eşik olmasaydı "CMNPD283, 1. sıra, −7.8 kcal/mol" satırına bakan biri bir şey
bulduğunu sanabilirdi. Eşikle birlikte rapor açıkça diyor ki: **onaylı ilaca
ulaşan aday yok** (en iyisi aksitinibden 1.93 kcal/mol geride).

#### Kusur 22 — OpenBabel yedek yolu Vina'nın okuyamadığı reseptör üretiyor

c-MET'te meeko `mk_prepare_receptor` RuntimeError verdi, kod yedek yola
(OpenBabel `-xr`) düştü. OpenBabel çıktıya `COMPND` ve `AUTHOR` başlığı
yazıyor; Vina 1.2.5 bunu görür görmez çıkıyor:

```
PDBQT parsing error: Unknown or inappropriate tag found in rigid receptor.
 > COMPND    .../met/docking/receptor_clean.pdb
```

**Kusurun önemi yerinde değil, yerleştiğinde:** yedek yol tam da ihtiyaç
duyulduğu makinede — meeko'nun çalışmadığı makinede — yerleştirmeyi HER ZAMAN
düşürüyordu. VEGFR2'de hiç görünmedi çünkü orada meeko çalıştı. En az koşulan
yol, en az sınanan yoldu.

Düzeltme: `pdbqt_etiket_temizle()` Vina'nın tanımadığı satırları atıyor ve
**hangi etiketten kaç satır attığını hem konsola hem özet JSON'a yazıyor** —
dosyadan satır silip bunu söylememek, sonraki kişiye görünmeyen bir değişiklik
bırakmaktır. 2797 ATOM satırının hepsi korunuyor. 14 denetimlik regresyon
testi `tests/test_asama45.py`'de.

#### Kusur sayılmayan ama kaydı gereken: venv PATH'i

İlk denememde aşama 4 `'obabel' bulunamadi. Colab kurulum hucresini (00_setup)
calistir.` diye düştü. **Araçlar kuruluydu** (`obabel`, `pdb2pqr`,
`mk_prepare_receptor.py`, 9 Aralık'tan beri venv'de); ben venv'i
etkinleştirmeden `venv/bin/python` çağırdığım için venv'in `bin`'i PATH'e
girmedi ve `shutil.which` bulamadı. **Hata mesajı yanıltıcı:** kurulum eksik
değildi, PATH eksikti. Mesajın "venv etkin mi?" ihtimalini de söylemesi
gerekiyor — açık iş olarak §2.5'e yazıldı.

**Süit:** 18 süit, **1222 denetim**, hepsi geçiyor.

### 2.10 BEŞ HEDEF: OFF-TARGET İLK KEZ GERÇEK VERİYLE KOŞTU (16 Aralık 2026)

AChE ve MAO-B de koşturuldu; böylece yan hedef işaretlemesi ilk kez
uydurma eşikle değil, **gerçek koşumla** çalıştı.

| hedef | yerleştirilen | referans eşiği | eşiği geçen |
|---|---:|---|---:|
| EGFR | 8 | Erlotinib −7.42 | **2 / 7** |
| VEGFR2 | 20 | Axitinib −9.74 | 0 / 19 |
| c-MET | 21 | Crizotinib −10.04 | 0 / 20 |
| AChE | 21 | Donepezil −11.64 | 0 / 20 |
| MAO-B | 21 | Safinamide −10.03 | 0 / 20 |

**Off-target sonucu: hiçbir adayda uyarı yok** — ve bu, bakılmadığı için
değil. Tarama beş hedefte de koştu (`bakilan: ache, maob`), aday havuzları
gerçekten kesişiyor (c-MET ∩ AChE = 6 ortak molekül, VEGFR2 ∩ MAO-B = 4),
ama ortak moleküllerin yan hedefteki farkı **+2.2 ile +4.8 kcal/mol**
arasında. Eşik +2.0'a gevşetilse bile hiçbiri işaretlenmiyor.

MAO-B'ye en yakın iki molekül (CMNPD5348 +0.35, CMNPD17818 +0.45) ise
EGFR/VEGFR2/c-MET aday listelerinde **yok**. Yani: ana hedef adaylarının
kolinerjik ya da monoaminerjik yan etki sinyali bu koşumda görünmüyor.

**ChEMBL kesintisi.** İlk deneme 13:19-13:26 arasında aşama 1'de düştü;
hata bizde değildi, EBI'nin `/activity` ucu HTTP 500 dönüyordu ve kendi
Django geri izlemesinde `could not translate host name
"pgsql-dlvmpub2-001.ebi.ac.uk"` yazıyordu (API sunucusu kendi
veritabanına ulaşamıyor). `/target` ucu çalışıyordu. 13:30'da düzeldi.
Bugünkü EGFR/VEGFR2/c-MET koşumu 04:07-04:33'te veri indirmişti — birkaç
saat farkla o da düşerdi. **Dış servis bağımlılığının gerçek sınırı bu**,
ve `onbellek/chembl/` dizininin neden değerli olduğunun somut kanıtı.

#### Kusur 24 — "bakıldı ama temiz" ile "bakılmadı" aynı cümleyle anlatılıyordu

Sıfır işaretli adayda site şöyle diyordu: *"Adayların 0 / 21 tanesi ...
tabloda ⚠ ile işaretlendi."* Sayfada hiçbir ⚠ yok; okuyan "işaret kayıp
mı?" diye düşünüyor. Daha önemlisi **bakıldı-ve-temiz** ile **bakılmadı**
ikisi de boş tablo gösteriyor ama bilimsel değerleri bambaşka. Artık sıfır
durumu ayrı bir cümle: *"21 adayın HİÇBİRİ ... uyarı işareti alan aday
yok. Bu, bakılmadığı anlamına GELMEZ: tarama koştu ve sonucu temiz
çıktı."* 5 denetim eklendi.

#### Beş hedefli kesişim

En az iki hedefte ortak **18 aday**, üç hedefte **7**. Ama dikkat: üç
hedefli isabetlerin **hepsi** `ache` ve `maob` ikilisini içeriyor. Bu
polifarmakoloji değil, **paylaşılan BBB kapısının** sonucu — ikisi de aynı
kapıyı kullandığı için aday havuzları doğal olarak örtüşüyor. Gerçek
polifarmakoloji sinyali, farklı kapı kullanan hedefler arasında ortak
çıkan moleküldür (ör. `met|vegfr2`: CMNPD14887, CMNPD3734, CMNPD4199).

#### Kusur 23 — `.gitignore` hedefleri tek tek sayıyordu

Kataloğa c-MET eklendi, `.gitignore`'a eklenmedi. İlk gerçek koşumdan sonra
`git add -A` **yüzlerce megabayt** PDBQT/PLIP çıktısını sessizce indeksledi.
Fark edilmeseydi depoya girerdi.

Düzeltme iki katmanlı: (a) `.gitignore` artık hedefin **adına** değil, boru
hattının **ürettiği klasör adlarına** bakıyor (`*/results/`, `*/docking/`,
…), yani yeni hedef eklerken güncellemek gerekmiyor; (b)
`tests/satir_sonu_denetimi.py` katalogdaki **her** hedefin çıktısının yok
sayıldığını sınıyor — isim listesine güvenmek yerine ölçüyor.

Ayrıca doğrulandı: aşama 7 bu oturumda Linux'ta **üç kez** koştu ve
`KENDI_MOLEKULUNU_DENE.ipynb` hâlâ 460 CRLF / 0 tek LF. 11 Aralık'ta
kapatılan 15 numaralı kusur gerçekten kapalı.

### 2.11 DIŞ SERVİSLER: CODECOV AÇILDI, ALAN ADI ALINDI (16 Aralık 2026)

**Codecov — ÖLÇÜLDÜ, çalışıyor.** `CODECOV_TOKEN` depo gizlisi olarak
eklendi. `d9e28c9` koşusunda adım gerçekten koştu ve yükleme kabul edildi:
*"Your upload is now queued for processing"*. Yükleyicinin GPG imzası da
doğrulandı (`Good signature from "Codecov Uploader ..."`). İş akışındaki
`if: env.CODECOV_TOKEN != ''` koşulu hâlâ doğru yerde (iş düzeyinde), yani
belirteci olmayan bir çatalda adım sessizce atlanıyor.

**Alan adı `onkosilico.me`** Namecheap'ten alındı. Kod tarafında yapılacak
bir şey yoktu: `--alan-adi` / `GBM_ALAN_ADI` zaten vardı ve doğrulayıcı bu
adı kabul ediyor. `YAYINLA.md`'ye §3c eklendi — A/AAAA kayıtları artık
GitHub'ın kendi belgesinden **okunarak** yazıldı (16 Aralık 2026), hafızadan
değil, ve **sıra uyarısı** kondu: önce Pages ayarı, sonra DNS. Tersi sırada
GitHub'ın kendisi alt alan adı devralma riskine işaret ediyor.

Durum: depo hâlâ **private**, Pages **hiç açılmadı** (API 404). Pages'i
açmak siteyi herkese açık yapar — kullanıcının kararı, kodda eksik yok.

**Sentry — handoff yolu kullanılMADI, gerekçesiyle.** Sentry'nin
`sentry.io/agent-handoff.md` akışı tek kullanımlık bir kod alıp
`curl -fsSL https://cli.sentry.dev/install | SENTRY_HANDOFF=... bash`
çalıştırmayı, sonra da "CLI ne yazarsa onu yap" demeyi istiyor. Belge
okundu; içinde "verbatim uygula" ya da "kullanıcıya sorma" gibi bir ifade
**yok** (kullanıcıya ulaşan metinde vardı, Sentry'nin sayfasında yoktu).
Yine de bu yol **koşulmadı**: (a) uzaktaki betik incelenmeden kabuğa
boşaltılıyor, (b) handoff kodu hesap yetkisi taşıyan bir kimlik bilgisi,
(c) **gereksiz** — `app/hata_bildirimi.py` yalnızca `GBM_SENTRY_DSN`
okuyor, CLI'ye ya da hesaba hiç bağlanmıyor. DSN istemci tarafında
bulunmak üzere tasarlanmış bir değer; sızarsa sahte olay gönderilebilir
ama hesap okunamaz. Gerekçe `ARAYUZ.md`'ye de yazıldı.

### 2.12 ONKOSILICO: AD DEĞİŞİKLİĞİ, CANLI SENTRY, YAYIN (17 Aralık 2026)

Kullanıcı alan adını bağladı, depoyu **public** yaptı, Sentry DSN'ini ve
Codecov belirtecini verdi. Proje adı **OnkoSilico** oldu.

**Ad değişikliği — nerede değişti, nerede DEĞİŞMEDİ.** Ayrım bilinçli:
*proje adı* OnkoSilico, ama *denizel doğal ürün* bilimsel bir terim ve
ligand kaynağını anlatıyor. Kör bir arama-değiştirme ikincisini de
silerdi. Değişenler: başlıklar, afişler, arayüz başlığı, site başlığı,
`GBM_Marine_Screening` → `OnkoSilico` (varsayılan kök + zip adı), defter
adı, `README` başlığı. Değişmeyenler: `src/01_data_prep.py`'deki "CMNPD
denizel dogal urun kutuphanesi", `02_bbb_admet.py` grafik başlığı,
`07_yayinla.py`'deki `ligand_kaynagi` — bunlar terim, ad değil.
`DEVAM.md` ve `DUZELTMELER.md`'nin **geçmiş** kayıtlarına da
dokunulmadı: o gün adlar gerçekten öyleydi.

**Ortam değişkenleri `ONKO_*` oldu, `GBM_*` ÇALIŞMAYA DEVAM EDİYOR.**
`config.ortam_oku()` önce `ONKO_<ad>`, sonra `GBM_<ad>` bakıyor ve eski ad
kullanılırsa **bir kez** uyarı basıyor. Silmedik çünkü sessizce çalışmayı
bırakan bir ortam değişkeni hatasız ama yanlış bir koşum üretir:
`GBM_ROOT` yok sayılsa pipeline ev dizinine yazmaya başlar ve eski
sonuçlar "kayboldu" görünür. Aynı sebeple varsayılan kök adı değişince,
eski adlı klasör duruyorsa pipeline bunu **söylüyor** ve klasörü
**kendiliğinden taşımıyor** (700 ligandlık bir koşumu izinsiz taşımak,
bulamamaktan kötü olabilir).

#### Kusur 25 — tavsiye metinleri stdout'a basılıyordu

İlk hâlde hem `[eski ad]` hem `[ad değişti]` uyarısı `print()` ile
stdout'a gidiyordu. Süit **altı ayrı yerde** düştü: testler ve betikler
aşamaların çıktısını **ayrıştırıyor**, ve `python -c "print(GNINA_ETKIN)"`
gibi tek satırlık bir çıktının başına uyari girince değer okunamaz oldu.
İkisi de `stderr`'e alındı: **stdout veridir, stderr tavsiyedir.**

#### Kusur 26 — `.gitignore` deseni yayın klasörünü de yutuyordu

`egfr/` deseni Git'te **her derinlikte** eşleşir, yani yeni açılan
`docs/egfr/` de yok sayılıyordu. Kapak sayfası EGFR'ye link verirken o
sayfa depoya hiç girmeyecekti: canlıda **404**, `git status` ise
tertemiz. 16 Aralık'taki 23 numaralı kusurun aynı ailesi — o zaman isim
listesinden desene geçmiştik, bu sefer deseni **köke sabitlemek**
gerekti (`/egfr/`). `tests/satir_sonu_denetimi.py`'ye 3 denetim eklendi:
kökteki `<hedef>/site/` yok sayılmalı, `docs/<hedef>/` **asla**.

#### Kusur 27 — `kapak.py` dağıtım listesinde yoktu

`tests/test_baslatici.py` yine yakaladı (20 numaralı kusur için
yazılmıştı): `ARAYUZ_BASLAT.py`'nin `STAGE_FILES` listesine girmeyen yeni
bir `src/` modülü Colab'a hiç kopyalanmıyor ve ilk import'ta çöküyor.

**Dağıtım zip'i:** `docs/` depoya girince zip 119 KB'den 4.0 MB'ye
çıkmıştı. `.gitattributes` ile `docs/ export-ignore` → 521 KB. O dosya
yalnızca `git archive` içindir; satır sonu özniteliği **bilerek yok**.

### 2.13 SENTRY İLK KEZ CANLI KOŞTU — ÜÇ SESSİZ KUSUR

Belgede "bu entegrasyon canlı bir Sentry hesabına karşı denenmedi"
yazıyordu. Denendi, ve 53 denetim geçerken **üç ayrı kusur** çıktı; üçü de
sessizdi.

**Kusur 28 — temizleyici olayın KENDİ kimliğini yiyordu.** Her olay
Sentry'den `HTTP 400` ile geri dönüyordu, yani **hiçbir olay hiç
ulaşmamıştı**. Sebep: `RE_ANAHTAR` (`\b[0-9a-f]{8,64}\b`) çalışma alanı
anahtarını maskelemek için yazılmıştı, ama `event_id`, `trace_id`,
`span_id` de tam olarak o biçimde — 32 haneli onaltılık. Olayın kimliği
`<alan-anahtari>` olunca Sentry zarfı haklı olarak reddediyordu. 53
denetim bunu yakalamadı çünkü hepsi **içerik** alanlarını sınıyordu.
Düzeltme: `DOKUNULMAZ` anahtar kümesi.

**Kusur 29 — sentry-sdk 3.x gizlilik varsayılanlarını TERSİNE çevirmiş.**
`send_default_pii`, `include_local_variables`, `profiles_sample_rate`
seçenekleri **kaldırılmış**; verilince init `TypeError` atıyor. Yerine
`data_collection` sözlüğü gelmiş ve varsayılanları ölçtük:
`user_info=True`, `stack_frame_variables=True`, `http_bodies=hepsi`,
`frame_context_lines=5`. Yani "bilinmeyen seçeneği silelim" diye
düzeltmek, modülün engellemek için var olduğu sızıntıyı **tam olarak**
açar ve başarılı bir düzeltme gibi görünürdü. `_gizlilik_secenekleri()`
sürümü okuyup açıkça kapatıyor; kapatamazsa **hiç başlatmıyor**
(fail-closed).

**Kusur 30 — `push_scope` 3.x'te kaldırılmış, `bildir()` sessizce
çöküyordu.** Bağlam verilince `bildir()` `False` dönüyor, sunucu
çökmüyor, ama hata **hiç bildirilmiyordu**. `new_scope`/`push_scope`
hangisi varsa o kullanılıyor; başarısızlık artık durum metnine yazılıyor.

**İki kat temizlik.** Yerel değişkenlerin gönderilmemesi yalnızca SDK
seçeneklerine dayanıyordu. Bir sürüm yükseltmesi tam o varsayılanı
sessizce çevirebiliyorsa tek katman yetmez: `_cikar_toplananlar()` artık
SDK ne ayarlanmış olursa olsun çerçeve `vars`, kaynak satırları, çerez,
`env`, istek gövdesi, `Authorization` başlığı ve `user` alanını
**söküyor**.

**Sonuç — ölçüldü:** `POST /api/.../envelope/ HTTP/1.1` **200**.
Olay Sentry'ye ulaştı; ev dizini, çalışma alanı anahtarı ve yerel
değişkenler gönderilen gövdede **yok**.

### 2.14 YAYIN: onkosilico.me CANLI

DNS doğrulandı (dört GitHub A kaydı da yerinde), depo public, Pages
`main`/`docs` kaynağıyla **built**. Ama `docs/` **yoktu** — site boş
yayınlanıyordu. Beş hedefin sitesi `docs/<hedef>/` altına üretildi ve
`src/kapak.py` ile bir içindekiler sayfası eklendi.

`kapak.py` ayrı bir modül, aşama değil: `07_yayinla.py` **tek** bir
hedefin sitesini üretir ve öyle kalmalı — bir hedefi yayınlamak için
ötekilerin koşmuş olması gerekmiyor. Kapak hiçbir skor hesaplamıyor,
yalnızca listeliyor; sitesi üretilmemiş hedefe **link vermiyor**
(olmayan bir sayfaya link, linki hiç vermemekten kötüdür).

`CNAME` yayın **kökünde** (`docs/CNAME`); aşama 7 her hedef klasörüne de
yazmıştı, onlar silindi — GitHub Pages özel alan adını yalnızca kökten
okur.

**Süit:** 18 süit, **1253 denetim**, hepsi geçiyor.

### 2.15 YAN HEDEF TARAMASININ KAPSAMI (18 Aralık 2026) — kusur 31

`DUZELTILECEKLER.md` A21'de yazılan şüphe **ölçülerek doğrulandı**: yan hedef
(off-target) uyarısı, iki BAĞIMSIZ koşumun sonuç tablosunu ligand kimliğinden
birleştiriyor; bir aday yan hedefin kendi elemesinden ve ML sıralamasından
geçmediyse o hedefe hiç yerleştirilmemiştir. Eski kod bu adayı sessizce
atlayıp **0 uyarıyla, yani temiz görünerek** tabloya sokuyordu.

| ana hedef | aday | AChE'de ölçülen | MAO-B'de ölçülen |
|---|---:|---:|---:|
| EGFR | 7 | **0 / 7** | **0 / 7** |
| VEGFR2 | 19 | 3 / 19 | 4 / 19 |
| c-MET | 20 | 6 / 20 | 5 / 20 |

Buna rağmen yayındaki EGFR sayfası *"Bu, bakılmadığı anlamına GELMEZ: tarama
koştu ve sonucu temiz çıktı"* diyordu. Cümle 16 Aralık'ta tam da dürüst olmak
için yazılmıştı; kapsam denetlenmediği için dürüstlüğün tersine dönmüştü.

Düzeltme molekül başına durum ekliyor (`yan_hedef_durum`: `olculmedi`,
`kismen_olculdu`, `olculdu_temiz`, `olculdu_uyari`), kapsamı yan hedef başına
yazıyor ve sitede sıfır uyarı durumunu ikiye ayırıyor. Beş hedefin aşama 6'sı
ve sitesi yeniden üretildi. **Kalan sınır:** ölçüm genişletilmedi, yalnızca
dürüst anlatıldı — adayları yan hedeflere doğrudan yerleştirmek A20/A21'de
açık iş olarak duruyor. Ayrıntı: `DUZELTMELER.md` kusur 31.

**Süit:** 18 süit, **1272 denetim**, hepsi geçiyor.

### 2.16 FİLTRELER: HESAPLANIYOR AMA ELEMİYOR (18 Aralık 2026) — A2

`DUZELTILECEKLER.md` A2'nin istediği gözden geçirme yapıldı ve karar tablosu
(A2-T) Arat tarafından onaylandıktan sonra uygulandı.

**ÖNCE ÖLÇTÜM.** Gerçek kütüphanenin tamamında (4268 okunabilir molekül) her
aday kural TEK BAŞINA koşturuldu. Kuralı tek başına uygulasak geçecek molekül:

| kural | geçen | oran |
|---|---:|---:|
| Lipinski (≤1 ihlal) | 3409 | %79.9 |
| Veber | 3153 | %73.9 |
| **BBB kural kapısı (ELEYEN)** | **2701** | **%63.3** |
| Muegge | 2227 | %52.2 |
| QED ≥ 0.50 | 1654 | %38.8 |
| Ghose | 1284 | %30.1 |
| lead-likeness | 367 | %8.6 |
| üçler kuralı | 134 | %3.1 |
| SA ≤ 6 | 3621 | %84.8 |
| NP ≥ 1 | 3779 | %88.5 |
| PAINS bayraklı | 229 | %5.4 |
| **Brenk bayraklı** | **3815** | **%89.4** |
| NIH bayraklı | 1878 | %44.0 |

Brenk molekullerin %89.4'ünü işaretliyor. Eleme olarak bağlansaydı denizel
kütüphane biterdi ve bu **hiçbir hata vermeden** olurdu. Karar bu yüzden:
hesapla, göster, **eleme**.

**Yeni modül `src/filtreler.py`.** Her eşiğin `kaynak` alanı var ve o metin
rapora/siteye çıkıyor (kural 7). Eklenen etiketler: Ghose, Muegge, NIH
uyarıları, SA skoru (sentez zorluğu), NP skoru (doğal ürün benzerliği).
Zaten olanlar (Lipinski, Veber, QED, PAINS, Brenk) artık aday başına
görünüyor.

**BİLEREK EKLENMEYENLER — uydurulmadı, sebebiyle yazıldı.** Egan'ın sayısal
sınırı (PSA 131.6 / logP 5.88) erişilebilir hiçbir kaynakta doğrulanamadı;
özgün yöntemi bir kutu değil, iki değişkenli elips. SwissADME makalesi
okundu: sayısal sınır **vermiyor**, yalnızca özgün makaleye işaret ediyor.
Lead-likeness pH 7.4'te LogD istiyor (açık kaynakla hesaplanamıyor, tam
CNS-MPO ile aynı sınır). Üçler kuralı fragman kuralı. Üçü de `EKLENMEYENLER`
sözlüğünde ve sitede yazılı.

**ÖLÇÜLEN SONUÇ: geçiş oranı DEĞİŞMEDİ.** Beş hedefte de %52.5 — yani yeni
filtreler tek bir molekül bile kaybettirmedi, yalnızca kolon ekledi. A2'nin
5. adımı tam olarak bunu ölçmeyi istiyordu.

#### Kusur 32 — eleyen kapıyı yanlış yerden okuyordum

Site, eleyen kapıyı filtre listesindeki `kapi` bayrağından türetiyordu.
Veber'de o bayrak True olduğu için **EGFR sayfası "eleyen: Veber" diyordu** —
yanlış: EGFR'de eleyen BBB kapısıdır, Veber orada yalnızca etikettir. Hangi
kuralın elediği KOŞUMA bağlı (CNS'te BBB, CNS dışında Lipinski+Veber). Artık
kapı adı koşumdan okunuyor ve testte sabitlendi.

#### Kayda geçsin: ilk denemeyi YANLIŞ ORTAMDA koşturdum

Aşama 2'yi önce Windows'ta koşturdum. ML BBB modeli yüklenemedi (Windows'un
sklearn'i WSL'de eğitilen modeli açamıyor — DEVAM.md'nin en eski kusuru) ve
kapı sessizce zayıfladı: 105 yerine **139** molekül geçti. Boru hattı bunu
gizlemedi, uyardı. Beş hedefin aşama 2'si WSL'de yeniden koşturuldu ve
sayılar özgün koşumla birebir örtüştü (105). **Kural yine doğrulandı: her şey
tek ortamda (WSL) koşmalı.**

**Süit:** 19 süit, **1344 denetim**, hepsi geçiyor.

### 2.17 TEK DENEYİM: KULLANICI KENDİ SONUCUNU GÖRÜYOR, KENDİ AYARINI YAPIYOR (18 Aralık 2026) — A18 fark 8 ve 9

A18 ("Arat'ı dış kullanıcı say") maddesinin yedi farkı **kodda tek tek
denetlendi**; altısı doğrulandı, biri kısmen, ve listede olmayan **iki fark
daha** çıktı. Tam tablo `DUZELTILECEKLER.md` A18-D'de. Arat ikisinden
başlamayı seçti; bu bölüm onları anlatıyor.

#### Fark 9 — kullanıcının sonucu arayüzde görünmüyordu

AŞAMA 7 kullanıcının çalışma alanında **zaten koşuyor** ve
`<alan>/site/index.html` üretiyordu; yani rapor biçimi, referans ilaç eşiği
ve yan hedef uyarısı ta baştan aynı koddan geliyordu. Eksik olan şey
raporun kendisi değil, **gösterilmesiydi**: arayüz yalnızca *"bu klasörü
bir GitHub deposuna koyup Pages'i açmak yeterli"* diyordu. Sonuç: projeyi
kuran kişinin beş koşumu onkosilico.me'de okunabilir hâldeyken,
araştırmacınınki bir dosya yolu olarak kalıyordu.

Yeni **"Sonuç sayfam"** sekmesi sayfayı arayüzün içinde açıyor ve tek dosya
olarak indirtiyor. Sayfa `iframe`/`srcdoc` içine konuyor, arayüzün içine
dökülmüyor: site kendi `<style>` bloğunu taşıyor ve doğrudan gömülseydi o
CSS Gradio bileşenlerini de boyardı. `srcdoc` bir HTML **özniteliği**
olduğu için içerik kaçırılıyor; kaçırılmasaydı sayfa öznitelikten taşar ve
iframe **boş** görünürdü — hata vermeyen, yalnızca bakarak görülecek bir
kusur olurdu, bu yüzden ayrıca sınanıyor.

Sekme `demo.load` ve alan değişimi zincirlerine **eklendi**. Kusur 21 tam
olarak bunun atlanmasıydı: zincire girmeyen bir sekme, modül import'unda
hesaplanan ilk değerini gösterir, yani kullanıcı **başka bir alanın**
sayfasını kendi sonucu sanar.

#### Fark 8 — bilimsel ayarlar yalnızca komut satırındaydı

`--prob-threshold`, `--no-ml-bbb`, `--retrain-bbb`, `--top-n`,
`--konformersiz-de-sec`, `--vina-timeout`: hepsi **bilimsel** karar, hiçbiri
sunucu işletme ayarı değil. Yine de yalnızca komut satırından
verilebiliyordu; araştırmacı bariyer eşiğini değiştiremiyordu.

Çalıştır sekmesine **"Bilimsel ayarlar"** bölümü eklendi (kapalı başlar).
Ayrım bilinçli ve kodda yazılı: *sunucu işletme* ayarları (bütçe, eş
zamanlılık, disk temizliği, paylaşımlı önbellek) operatörde kalıyor, çünkü
hepsi **herkesi birden** etkiler; *bilimsel* ayarlar kullanıcıya geçti.

**Yeni bir bayrak geçirme yolu gerekti ve sebebi ölçülebilir.** Var olan
`run_all.py --extra` bayrakları **her aşamaya** ekliyor.
`--prob-threshold` yalnızca AŞAMA 2'nin tanıdığı bir bayrak; `--extra` ile
geçirilseydi pipeline **AŞAMA 1'de** `unrecognized arguments` ile çökerdi
ve kullanıcı bir kaydırıcı oynattığı için alakasız bir hata görürdü.
Bunun yerine `--asama-ek "2:--prob-threshold 0.7"` eklendi: bayrak yalnızca
o aşamaya gider, geçersiz aşama numarası **reddedilir**, ve kullanılan
bayraklar günlüğe yazılır.

**Varsayılan davranış DEĞİŞMEDİ, ve bu sınanıyor.** Hiçbir ayara
dokunmayan kullanıcının komutu eskisiyle birebir aynı: yalnızca
varsayılandan **farklı** değerler bayrağa çevriliyor. Aynı değeri
"varsayılan" diye tekrar göndermek zararsız görünür ama günlüğe yanlış bir
"kullanıcı bunu değiştirdi" satırı düşürürdü.

**Değiştirilen ayar sessiz kalmıyor:** koşu mesajında "Varsayılandan farklı
bilimsel ayarlar: ..." diye tek tek yazılıyor ve günlükte de görünüyor.
Geçersiz bir değer (0-1 dışında eşik, negatif süre) koşuyu **hiç
başlatmıyor**; sebebi ekranda yazıyor.

#### Bu işi yaparken yakalananlar

* **Dört başlatma tuşunun DÖRDÜ de** ayarları iletmeli. Kusur 10'da tam bu
  tuzağa düşülmüştü (`@alanli` ilk girdiyi yutar). `tests/test_giris.py`
  dördünü de ayrı ayrı doğruluyor, `tests/test_alanlar.py` ise olay
  bağlantılarını **AST olarak** okuyup bileşenlerin dördüne de bağlı
  olduğunu denetliyor.
* **`test_alanlar.py`'nin arite denetimi metin sayıyordu.** Girdi listesi
  `[alan_durum, kip_sec]` iken `"kip_sec]"` satır sonu araması çalışıyordu;
  liste `[alan_durum, kip_sec, *bilimsel_bilesenler]` olunca denetim
  kırıldı. Artık olaylar AST'den okunuyor. Aynı denetim `*args` alan
  handler'ları da tanıyor — ama gevşetmeden: fazla girdi `*args`'a akabilir,
  **eksik** girdi hâlâ hata.
* **Arayüz açılıp gerçekten bakıldı** (yerel sunucu, 18 Aralık 2026): boş
  alanda sekme "henüz sonuç sayfası yok" diyor; gerçek bir sayfa
  konduğunda 57 kB'lik EGFR sayfası arayüzün içinde açılıyor; indirme
  düğmesi dosyayı veriyor. Kusur 21 yalnızca bakarak görülmüştü.

**KAPANMAYAN KISIM:** A18'in kalan yedi farkı (kapak sayfası metni, iki
kip, kapının iki davranışı, operatör yolu, üç başlatıcı, hedefe göre kapı,
uçtan uca deneme) açık duruyor.

**Süit:** 19 süit, **1396 denetim**, hepsi geçiyor (+52).

### 2.18 KAPAK SAYFASI: NE OLDUĞUNU SÖYLÜYOR (18 Aralık 2026) — A1 + A18 fark 1

Kapak (`src/kapak.py`, canlıda <https://onkosilico.me>) iki ayrı yanlış
izlenim veriyordu ve **ikisi de yayındaydı**.

**1. "Tamamlanmış koşumlar".** Sayfa kendini bitmiş bir çalışmanın
sonuç sayfası gibi sunuyordu. Oysa bunlar aracın ne ürettiğini göstermek
için yapılmış **örnek koşumlar**. Başlık artık "Hedefi seçilebilir denizel
doğal ürün sanal tarama **aracı**. İlk hedefi glioblastoma." diyor ve
tablonun üstünde, gözden kaçmayacak bir kutuda şu yazıyor: bunlar bu
araçla yapılmış örnek koşumlardır, bir keşif iddiası ya da bitmiş bir
çalışma değildir, aynı koşumu kendi molekülünüzle siz de yapabilirsiniz.

**2. AChE ve MAO-B ana hedef gibi görünüyordu (A1).** Bu ikisi bugün
yalnızca glioblastoma adaylarının **yan etki kontrolü** için koşuyor, ama
kapakta öteki üç hedefle tek ve eşit bir tabloda listeleniyorlardı. Site
"Alzheimer ve Parkinson ilacı da arıyoruz" diye okunuyordu — kimse böyle
bir şey iddia etmemişti. Arat'ın seçimi (18 Aralık): **ikiye ayır**.
Artık iki başlık var:
- **Ana hedefler** — EGFR, VEGFR2, c-MET. "Tarama bu hedefler için yapıldı."
- **Güvenlik taraması (yan hedefler)** — AChE, MAO-B. "Bu hedeflerde ilaç
  aranmadı; yukarıdaki adayların buralara da bağlanıp bağlanmadığını
  ölçmek için koşuldu."

Hiçbir koşum gizlenmedi, hiçbir sayfa kaldırılmadı, hiçbir sayı değişmedi.
Ayrım `config.YAN_HEDEFLER`'den geliyor (tek doğruluk kaynağı, yan hedef
işaretlemesiyle aynı liste). A19'da bu ikisi başka bir hastalık profilinin
**ana** hedefi olursa yalnızca o liste değişecek; `kapak.py` değişmeyecek.

**Yol boyu çıkanlar.**
- `kapak.py`'nin **hiç testi yoktu** — 17 Aralık'ta yayına testsiz çıkmış.
  Yeni süit `tests/test_kapak.py` (36 denetim): ayrımın hiçbir koşumu
  kaybetmediği ve hiçbirini iki kere saymadığı, boş tablo üretilmediği,
  HTML kaçışının çalıştığı, olmayan bir sayfaya link verilmediği.
- Katalogda olmayan bir anahtar (kullanıcının kendi CHEMBL/PDB hedefi)
  **ana** hedef sayılıyor. Bilmediğimiz bir hedefi "güvenlik taraması"
  diye etiketlemek, kullanıcının asıl işini kontrol kutusuna düşürürdü.
- Yalnızca ana ya da yalnızca yan hedef varsa **boş başlık basılmıyor**.

**DOĞRUDAN SÖYLENMESİ GEREKEN SINIR.** `docs/index.html` bu bilgisayarda
`src/kapak.py --cikti docs` ile **yeniden üretilemedi**: kapak, sayıları
her hedefin koşum kökündeki `logs/06_consensus_ranking_summary.json`
dosyasından okuyor, o koşumlar WSL'de yapılmıştı ve bu çalışma kopyasında
yoklar (`docs/<hedef>/` altında yalnızca yayınlanmış sayfa ve `veri.json`
var, 06 özeti yok). Sayfa şöyle üretildi: yayındaki `docs/index.html`'in
kendi satırlarındaki sayılar okundu ve **aynı `kapak_html()` fonksiyonuna**
verildi. Yani düzen ve metin koddan geliyor, sayılar yayındakinin
birebir aynısı; hiçbir sayı yeniden hesaplanmadı veya tahmin edilmedi.
**Açık iş (DUZELTILECEKLER A25):** aşama 7, kapağın ihtiyaç duyduğu özeti
`docs/<hedef>/` içine de yazsın ki kapak her zaman yayından yeniden
üretilebilsin.

**Canlı bakıldı:** sayfa tarayıcıda açıldı, iki başlık, iki tablo ve
uyarı kutusu yerinde göründü.

**Süit:** 20 süit, **1432 denetim**, hepsi geçiyor (+36).

### 2.19 İKİ KİP VE KAPININ GÜVENLİK AĞI ARTIK GÖRÜNÜYOR (18 Aralık 2026) — A18 fark 2 ve 3

Boru hattı girdinin **büyüklüğüne göre** iki ayrı şekilde davranıyor. İkisi
de doğru davranış ve **ikisi de değiştirilmedi**; sorun, kullanıcının
bunları hiçbir yerden görememesiydi. Aynı aracı iki kere farklı sayıda
molekülle koşan biri farklı davranış görüyor ve sebebini bilemiyordu.

**Fark 2 — iki kip.** Yerleştirilebilir havuz `HEPSINI_YERLESTIR_SINIRI`nin
(50) altındaysa kip `kontrol`dur ve havuzun **hepsi** yerleştirilir;
üstündeyse kip `tarama`dır ve yalnızca üst dilim yerleştirilir. Kip zaten
aşama 3'ün özet JSON'unda (`secim_kipi`) duruyordu ve konsola basılıyordu —
ama **üründe** yazmıyordu.

**Fark 3 — kapının güvenlik ağı.** ADMET/BBB kapısından `tamamlama_esigi`
kadar molekül geçmezse, kalanlar birleşik skora göre geri alınır
(`pass_mode = tamamlama`) ve yine işlenir. Yeterince geçerse ağ hiç
çalışmaz. Yayınlanan sayfa bunu **çalıştığında** zaten anlatıyordu
(beklediğimden iyi); eksik olan iki şey vardı: eşiğin kaç olduğu, ve ağın
**çalışmadığı** koşumda bunun söylenmesi.

**Ne eklendi.**
- `src/07_yayinla.py` → `secim_aciklamasi()`: kipi sade Türkçe anlatan saf
  fonksiyon. Çıktısı iki yere gidiyor — künyede "Aday seçimi" satırı, ve
  "Her ligandın akıbeti" bölümünde "Adaylar nasıl seçildi?" paragrafı.
  Kip bilinmiyorsa (eski koşum) **hiçbir şey basılmıyor**; uydurulmuyor.
- Kapı paragrafına eşik cümlesi eklendi, ve ağ çalışmadığında da bir cümle
  yazılıyor ("güvenlik ağı hiç çalışmadı").
- `app/sonuclar.py` → `secim_karti()`: aynı iki şey **arayüzde** de, Sonuçlar
  sekmesinde, protokol doğrulamasının hemen altında.
- Yeni süit `tests/test_secim_gorunurlugu.py` (43 denetim).

**En önemli cümle.** Tarama kipinde yerleştirilmeyen moleküller
**atılmadı** ve skorları tabloda duruyor; yalnızca üç boyutlu yerleştirme
yapılmadı. Bu cümlenin düşmemesi ayrıca sınanıyor — düşerse kullanıcı
4228 molekülünü kaybettiğini sanır.

**Yol boyu çıkanlar.**
- Yayınlanan sayfada bir yazım hatası vardı: "moleküülün". Düzeltildi.
- İki kip metninin birbirine karışmadığı sınanıyor: "kontrol" metninde
  "tarama kipinde" geçmemeli ve tersi. Kip adları karışırsa kullanıcı tam
  ters bir şey okur ve hiçbir şey çökmez.
- Özetinde kip alanı olmayan **eski** bir koşum sessizce "kontrol"
  sayılmamalı; bu da sınanıyor.

**Canlı bakıldı:** arayüz açıldı, Sonuçlar sekmesinde boş alanda "AŞAMA 2 ve
3 henüz koşmadı" göründü; örnek özetler konunca TARAMA kipi, sınır, ve
"güvenlik ağı hiç çalışmadı" cümlesi doğru çıktı.

**DOĞRUDAN SÖYLENMESİ GEREKEN SINIR.** Yayındaki beş sayfa bu eklentileri
**henüz göstermiyor.** Sayfalar aşama 7 ile üretiliyor, aşama 7 koşum
sonuçlarını okuyor, o koşumlar bu bilgisayarda yok (bkz. A25). Yeni
bloklar bir sonraki gerçek koşumda sayfalara girecek. Arayüzdeki kart ise
**şimdi** çalışıyor.

**Süit:** 21 süit, **1475 denetim**, hepsi geçiyor (+43).

### 2.20 KAPAK ARTIK YAYINDAN YENİDEN ÜRETİLEBİLİYOR (18 Aralık 2026) — A25

**Sorun.** `src/kapak.py` yalnızca **koşum köküne** bakıyordu:
`<hedef>/site/index.html` ve `<hedef>/logs/06_consensus_ranking_summary.json`.
Yayınlanmış `docs/<hedef>/` klasöründe o dosyalar yok. Koşum kökü silinince
ya da başka bir bilgisayara geçilince kapak **yeniden üretilemiyordu**. Bu
kuramsal bir risk değildi: 18 Aralık sabahı A1 düzeltilirken tam olarak bu
oldu ve `docs/index.html` tek seferlik bir betikle üretilmek zorunda kalındı.

**Düzeltme — yeni dosya üretilmedi.** Maddede "aşama 7 kapağın özetini
`docs/<hedef>/` içine de yazsın" yazıyordu. Bakınca gerek olmadığı görüldü:
yayınlanan `veri.json` kapağın ihtiyaç duyduğu **her sayıyı zaten içeriyor**
— aday sayısı `n` alanında, referans ilaç / Vina skoru / eşiği geçen sayısı
`kunye.referans` içinde. Eksik olan, kapağın **oraya bakmamasıydı**. Aynı
sayıyı ikinci bir dosyaya kopyalamak tek kaynak kuralını bozardı; o yüzden
`kapak.py` iki yerleşimi de tanıyacak hale getirildi:

* `yerlesim_bul(hedef, kok)` — önce koşum kökü (`site/index.html` + 06
  özeti), yoksa yayınlanmış klasör (`index.html` + `veri.json`). İkisi
  birden varsa **koşum kökü kazanır**: daha ayrıntılı kaynak odur
  (`n_leads` gibi alanlar yalnızca orada).
* `_ozetten_doldur(...)` — biçime göre alanları doldurur. Yayında `n_leads`
  yok; **uydurulmuyor**, `None` bırakılıyor (kapak zaten kullanmıyor).
* Konsolda artık her satırın yanında sayının **nereden** okunduğu yazıyor
  (`[kosum]` / `[yayin]`). Kaynak görünmezse eksik bir sayının sebebi
  aranamaz.
* Hata mesajı artık aranan iki yolu ve yayından üretme komutunu yazıyor.

**İkinci yarısı: alan adı.** Yeniden üretimde `--alan-adi` unutulunca adres
satırı **sessizce düşüyordu**. Alan adı zaten `docs/CNAME` dosyasında
yazıyor (GitHub Pages onu okuyor); kapak da artık oraya bakıyor. Yeniden
üretim hiçbir bayrak gerektirmiyor.

**Kanıt — birebir karşılaştırıldı.** Yayındaki `docs/index.html` bir yana
kopyalandı, sonra:

```
python src/kapak.py --kok docs --cikti docs
```

`diff` **hiçbir fark** göstermedi. Kapak artık koşum klasörü olmadan,
yalnızca yayınlanmış siteden, birebir yeniden üretilebiliyor.

**Süit:** `tests/test_kapak.py` 36 → **64 denetim** (+28): iki yerleşimin
tanınması, koşum kökünün önceliği, yayından okunan beş alan, eksik ve
**bozuk** `veri.json` karşısında sayı uydurmama, gerçek `docs/` ağacından
EGFR satırının yayındakiyle aynı çıkması (8 aday, 2/7), ve CNAME.
Toplam: 21 süit, **1503 denetim**, hepsi geçiyor.

### 2.21 KATALOG ARTIK "BAŞKA HASTALIK" GİBİ OKUNMUYOR (18 Aralık 2026) — A26

**Sorun.** Katalogdaki her hedefin bir `hastalik` metni vardı ve kapakta
**"Hastalık" sütunu** diye basılıyordu. Canlı sitede AChE "Alzheimer
hastalığı", MAO-B "Parkinson hastalığı", BRAF "melanom", CA II "glokom"
yazıyordu. Bilgilerin hepsi doğruydu — ama **sorulan soru o değildi.**
Niyet tek: katalogdaki reseptörler **beyin tümörü** çalışacak
araştırmacılar için. Site başka hastalıklara bakıyormuş gibi görünüyordu.

**Yaklaşım: bilgi silinmedi, soru değişti.** `hastalik` alanı duruyor
(artık "Bilinen ilaç alanı" diye gösteriliyor). Yanına üç alan kondu:

* `gbm_rolu` — tek cümle, glioblastomadaki rol. **Boş = kaynaklı gerekçe
  BULUNAMADI.** Kaynak bulunmadan ne "ilgili" ne "ilgisiz" denir.
* `gbm_kaynak` — o cümlenin kaynağı (yazar, dergi, DOI).
* `gbm_notu` — gerekçe yoksa **neden** yok, doğru akrabasıyla birlikte.

Kapak sütunu **"Glioblastomadaki rolü"**, yan hedef tablosunda
**"Nörolojik yan etki kontrolü"**. Rapor ve site başlıkları artık
`config.hedef_baglami()` ile kuruluyor; AChE koşumunun sayfası
"Alzheimer hastalığı / AChE" diye başlamıyor artık.

**Araştırma beklenmedik bir şey buldu.** A26 "BRAF, ABL1, CDK2, PARP1,
CA II için gerekçe yazılamazsa Arat karar versin" diyordu. PubMed'e
bakınca liste ikiye ayrıldı:

* **BRAF ve PARP1'in gerekçesi VAR.** BRAF V600E taşıyan yüksek dereceli
  gliomda dabrafenib+trametinib %33 yanıt verdi (ROAR faz 2; 45 hastanın
  31'i glioblastoma). PARP1 inhibitörleri, GBM'nin standart kemoterapisi
  temozolomidin etkisini artırmak için klinik denemelere alındı.
* **ABL1, CDK2 ve CA II'nin üçü de, glioblastomada gerçekten önemli olan
  bir ailenin YANLIŞ üyesi çıktı.** ABL1 yerine PDGFR (imatinibin
  gliomdaki asıl gerekçesi PDGFR'ydi), CDK2 yerine CDK4/6 (beyne geçen
  CDK4/6 inhibitörü tasarımında CDK2 bilerek **anti-hedef** tutuluyor),
  CA II yerine CA IX (hipoksi belirteci, kısa sağkalımla ilişkili).

Kaynakların tamamı DOI'leriyle `DUZELTILECEKLER.md` A26 maddesinde.

**Arat'ın kararı: "dürüstçe etiketle".** Üçü de katalogta kaldı ama
"yöntem örneği" diye işaretlendi; gerekçesizliğin sebebi ve doğru
akrabası kayda geçti. Doğru akrabaları eklemek ayrı iş olarak açıldı
(**A28**) — o, etiket düzeltmesi değil, üç yeni hedefin tam kurulumu.

**Canlı bakıldı.** Kapak tarayıcıda açıldı: iki tablo, iki farklı sütun
başlığı, kaynaklar satırların altında. Arayüz açıldı, EGFR kartı
tarayıcıda doğrulandı; CDK2, AChE ve ABL1 kartları metin olarak üretilip
okundu (Gradio'nun açılır listesi tarayıcıdan programla
değiştirilemediği için bu üçü tarayıcıda değil, aynı fonksiyon
çağrılarak denetlendi).

**Süit:** `tests/test_hedefler.py` 80 → **154 denetim**,
`tests/test_kapak.py` 64 → **83**. Sınanan kurallar: hiçbir hedef boş
kalamaz (ya gerekçe ya gerekçesizlik notu), gerekçe varsa kaynaksız
olamaz, kaynakta DOI geçmeli, üç "yöntem örneği" hedefi sessizce
"gerekçeli" yapılamaz ve notları doğru akrabayı adlandırmalı, yan
hedefte "gerekçe bulunamadı" denmez (orada gerekçe **aranmadı**), iki
tablonun sütun başlığı karışmaz. Toplam: 21 süit, **1596 denetim**.

### 2.22 OPERATÖR AYARLARI, KAPI FARKI VE ÜÇ BAŞLATICI (18 Aralık 2026) — A18 fark 4, 5, 6

**Fark 4 — operatör yolu görünmüyordu.** Projenin bir "operatör yolu"
vardı: ortam değişkenleri, yerleştirme bütçesi, önbellek paylaşımı,
temizlik, Colab deposu. Hiçbiri arayüzde yoktu. A18'in ilkesi şu: Arat
ile dış kullanıcı **aynı deneyimi** yaşar. Bir ayar kullanıcının
koşumunu etkiliyorsa, onu değiştiremese bile **görmeli.**

İki yerde düzeltildi:

1. **Koşum kartında bütçe.** En ciddi olanı buydu: sunucu bütçesi
   kullanıcının moleküllerinin bir kısmını **sessizce** yerleştirmeden
   bırakabiliyordu. Artık yazıyor — bütçe olmasa kaç molekül
   yerleştirilecekti, kaçı kesildi, ve kesilenlerin **elenmediği.**
   Sayılar zaten aşama 3'ün özetindeydi (`sunucu_butcesi`,
   `butcesiz_secilecekti`, `butce_yuzunden_yerlestirilmeyen`); eksik
   olan, üründe yazmalarıydı. Bütçe kapalıysa o da yazıyor.
2. **"Bu kurulumun ayarları" kartı** (Sonuçlar sekmesi): yerleştirme
   bütçesi, ölçülen yan hedefler, CNN yeniden skorlama, ligand önbelleği
   paylaşımı (gizlilik), çıktı kökü, **çalışma alanının ömrü**, Colab
   deposu. Her satırda ayarın **koşuma etkisi** yazıyor; başlıkta da
   bunları sunucuyu kuran kişinin belirlediği ve buradan
   değiştirilemeyeceği.

   Çalışma alanının ömrü listeye benim kararımla girdi: alan 60 gün
   dokunulmazsa temizlikte silinebiliyor. Bunu **önceden** söylemek
   gerekir, silindikten sonra değil.

**Mantık değişmedi.** Bütçe de temizlik de eskisi gibi çalışıyor.

**Fark 6 — hedefe göre kapı değişiyor.** Beş hedef kapakta yan yana
duruyordu ve okuyan hepsinin aynı elemeden geçtiğini varsayıyordu. Oysa
beyin hedefi işaretli olmayan hedefte (**VEGFR2**) ön eleme kan-beyin
bariyeri kuralıyla değil ilaç-benzerliği kuralıyla yapılmış; VEGFR2
adaylarının beyne geçip geçemeyeceği **hiç ölçülmemiş.** Kapağa
"Ön eleme kapısı" sütunu ve kapılar farklıysa açık bir uyarı eklendi:
hangi hedefin ölçülmediği adıyla yazılıyor ve sayıların doğrudan
kıyaslanmaması söyleniyor. Uyarı yalnızca kapılar **gerçekten**
farklıysa çıkıyor — her koşumda çıksa okuyan onu arka plan gürültüsü
sayardı.

**VEGFR2 yeniden koşturulmadı.** A3 açık kalıyor; bu düzeltme farkı
görünür yaptı, ortadan kaldırmadı.

**Fark 5 — üç başlatıcı.** `COLAB_BASLAT.py`, `KUR_VE_CALISTIR.py` ve
`ARAYUZ_BASLAT.py` kendilerini anlatıyordu ama hiçbiri "hangisini
seçeyim" demiyordu. Üçünün başına **birebir aynı** karar bloğu kondu:
normalde `ARAYUZ_BASLAT.py`, arayüz istemiyorsan `KUR_VE_CALISTIR.py`,
yalnızca kurulum için `COLAB_BASLAT.py`; üçü de aynı aracı kurar ve aynı
sonuçları üretir. Test blokların **aynı kalmasını** zorluyor.

**Tek dosyada birleşme YAPILMADI.** O A9 ve Colab'da denenmeden
yazılamaz; denenmemiş Colab kodu göndermektense fark bu kadarıyla
kapandı. A18-D tablosunda 5 "kısmen kapandı" diye işaretlendi.

**Süit:** `tests/test_kapak.py` 83 → **95**, `tests/test_secim_gorunurlugu.py`
43 → **74**. Toplam: 21 süit, **1639 denetim**, hepsi geçiyor.

### 2.23 UÇTAN UCA KOŞUM — İLK KEZ GERÇEKTEN YAPILDI (18 Aralık 2026) — A18 fark 7

A18 denetiminin **doğrulanmayan tek maddesi** buydu: "kullanıcının koşumu
aynı raporu üretiyor mu?" Bugüne kadar hiç denenmemişti. Bu bilgisayarda
Windows var, `bin/vina` ise Linux ikilisi; ama **WSL Ubuntu** kurulu ve
içinde obabel + rdkit + sklearn var. Sunucu WSL'de başlatıldı, tarayıcıdan
**dış kullanıcı gibi** girildi ve "Duman testi" tuşuna basıldı.

**Sonuç: sekiz aşamanın sekizi de koştu** (0→7), 14.2 dakikada, ve
`site/index.html` üretildi. Ama oraya varmak **üç deneme** aldı ve her
deneme bir kusur buldu.

#### Bulgu 1 — ilk koşum 4.5 GB indirdi ve bitmedi

"Duman testi (10-20 dk)" tuşuna basınca aşama 0 `chemprop` kurmaya
girişti: torch 547 MB, ardından CUDA paketleri. Sonra GNINA 2 GB, o da
**ikinci bir CUDA takımı** çekmeye başladı. 4.5 GB'ta durduruldu; makinede
ekran kartı yok ve bu paketlerin hiçbiri kullanılmayacaktı. Tuşun
üstündeki "10-20 dk" vaadi, ilk kurulumda **tamamen yanıltıcı**.
Açık iş: **A29**.

İkinci deneme `GBM_GNINA=0` ile yapıldı — yayındaki beş koşumun hepsi
zaten GNINA'sız; bu bir sapma değil, normal yol.

#### Bulgu 2 — molekül kütüphanesi yokken 9 dakika sonra çöküyor

Aşama 0 `> CMNPD dosyasi : YOK [DIKKAT]` diye **gördü ve yazdı**, sonra
koşum devam etti ve aşama 1'de, ChEMBL'i 6.5 dakika indirdikten sonra
`FileNotFoundError` ile çöktü. Eksiklik en başta biliniyorken koşumun
başlaması saf kayıp. Açık iş: **A30**.

#### Bulgu 3 (CİDDİ) — kullanıcının koşumu kendi alanına yazmıyordu

Dosya alanın `input/` klasörüne kondu, koşum yine "dosya bulunamadı"
dedi — ve aradığı yer **ortak kök**tü. Sebep:

`app/alanlar.py:alt_surec_ortami()` alt sürece yalnızca **eski** adları
veriyordu (`GBM_ROOT`, `GBM_BIN`, `GBM_ONBELLEK`). Oysa
`config.ortam_oku()` **önce yeni ada** (`ONKO_*`) bakar. Sunucu
`ONKO_ROOT=...` ile başlatılmışsa — belgelerin önerdiği yol bu — alt
süreç o değişkeni **miras alıyor** ve çalışma alanının kökünü **eziyor.**

Sonuçları:
* Kullanıcının koşumu kendi alanına değil **ortak köke** yazıyor.
* Arayüzden yüklenen molekül dosyası (alanın `input/` klasörüne gider)
  boru hattı tarafından **hiç bulunamıyor** — yükleme yolu kırık.
* İki kullanıcının koşumu **aynı klasörü** paylaşıyor.

**Hiçbir şey çökmüyordu**, bu yüzden 173 denetimlik `test_alanlar.py`
bile yakalamamıştı: testler `alt_surec_ortami()`'nin döndürdüğü sözlüğe
bakıyordu, ortamdaki `ONKO_ROOT`'un onu ezmesine değil.

**Düzeltme:** artık yeni adlar da veriliyor ve öncelik onlarda olduğu
için alanın kökü her zaman kazanıyor; eski adlar geriye dönük uyum için
duruyor. Yeni denetim, ortamda `ONKO_ROOT` varken bile alanın kökünün
kazandığını sınıyor. Düzeltmeden sonraki koşumda çıktılar **alanın
içine** yazıldı.

#### Bulgu 4 — dünkü işimdeki hata: kip açıklaması sayfaya hiç girmiyordu

Üretilen sayfada künyedeki "Aday seçimi" satırı vardı ama dün eklediğim
**"Adaylar nasıl seçildi?"** bloğu **yoktu.** Sebep: o blok
`defter_blogu()` içinde, ligand defteri dosyası **okunduktan sonra**
hesaplanıyordu. Defteri (`results/tum_ligandlar_durum.csv`) `run_all.py`
üretmiyor — ayrıca `ligand_defteri.py` koşmak gerekiyor. Yani **sıradan
her koşumda** fonksiyon erken `return`'den dönüyor ve açıklama sayfaya
hiç girmiyordu. Yine hiçbir şey çökmüyordu.

Açıklama artık defterden **bağımsız**: başta hesaplanıyor ve dört
`return`'ün hepsinde sayfaya giriyor. Düzeltmeden sonra aşama 7 yeniden
koşturuldu; blok gerçek sayfada görüldü — defterin eksik olduğu uyarısı
da yerinde duruyor (ikisi birbirinin yerine geçmiyor).

Defterin `run_all.py` tarafından üretilmemesi ayrı açık iş: **A31**.

#### Doğrulanan şey

Sayfa biçimi **aynı**: başlık `Glioblastoma / EGFR denizel doğal ürün
taraması` (bugünkü A26 düzeltmesi burada da çalıştı), künye, yöntem,
tablolar, `veri.json`. Yani A18-D'nin 7. maddesindeki "rapor biçimi
AYNI" varsayımı doğruymuş — ama oraya giden yolda dört kusur vardı ve
**hiçbiri testle bulunamazdı**; dördü de yalnızca gerçek bir koşumda
görünüyor.

**Süit:** `tests/test_alanlar.py` 173 → **179**,
`tests/test_secim_gorunurlugu.py` 74 → **83**. Toplam: 21 süit,
**1654 denetim**, hepsi geçiyor.

### 2.24 ANA EKRAN ARTIK OPERATÖR PANOSU DEĞİL (18 Aralık 2026) — A33, 1. parça

**Neden:** Arat ekran görüntüsünü gösterdi. Arayüz yazılımcı için yazılmıştı:
aşama numaraları, "Duman testi", "Çalışma alanı (çok kullanımlı)", sunucu
klasör yolu, `python src/...` komutları ve 22 satırlık ham günlük hepsi aynı
düzlemde, ilk bakışta duruyordu. Dış kullanıcı nereden başlayacağını
bilemiyordu. A18 bu yüzden yeniden açıldı; iş A33 olarak yazıldı.

**Yapılan — ana ekran altı adım oldu** (`app/arayuz.py`, "Çalıştır" sekmesi):

1. **Hangi hedefe bakalım?** Hedef seçici, hedef kartı ve yeni bir
   "Daha fazla bilgi" açılır bölümü (hedef nedir, kapı neden hedefe göre
   değişir, kendi hedefini ekleme işinin henüz açık olduğu).
2. **Hangi moleküllere bakalım?** Yeni `kutuphane_karti()`: koşu
   başlamadan ÖNCE "molekül kütüphanesi var mı?" sorusunu yanıtlıyor.
   A30'un kökü buydu — kütüphane yokken koşu başlıyor ve dokuz dakika
   sonra çöküyordu. Dosya yükleme bu adımın altına taşındı.
3. **Başlamadan önce: ne olacak?** Yeni `ne_olacak_metni()`. Tek kutuda:
   tahmini süre, hangi kapı neden çalışacak ve kabaca kaçta kaçının
   eleneceği, eleme YAPMAYAN ölçümler (PAINS, Brenk, QED, SA, NP), ilk
   koşumdaki birkaç gigabaytlık indirme (A29), bu koşuma düşen bütçe,
   önbellekte zaten hazır olanlar, bir koşumdaki ligand sınırı. Hiçbiri
   yeni bilgi değil; dördü ayrı yerlere dağılmıştı, bir kısmı ancak koşu
   başladıktan sonra canlı günlükte görülüyordu.
4. **Başlat.** Tek büyük düğme ("TARAMAYI BAŞLAT") + DURDUR. Düğmedeki
   "(aşama 0→7)" kalktı.
5. **Koşuyu izle.** Durum, ilerleme ve uyarılar açıkta; ham günlük ile
   doğrulama tablosu kapalı gelen "Teknik günlük" bölümüne girdi.
6. **Sonucunu aç.** Sonuç sayfasının ne olduğu ve nereden açılacağı.

**Sade adım adları (`SADE_ADIMLAR`).** Aşama numaraları ana akıştan kalktı;
yerine sade ad ve 1-2 cümlelik gerekçe geldi: Hazırlık / Moleküller
hazırlanıyor / Beyne geçebilir mi? / Hedefe uyanlar tahmin ediliyor /
Hedefe yerleştirme / Yerleşimler yeniden puanlanıyor / Sıralama / Sonuç
sayfası yazılıyor. Numara SİLİNMEDİ: koşarken sade adın altında küçük
puntoda "(teknik karşılığı: AŞAMA 4 — Docking)" yazıyor, Gelişmiş bölümünde
ve "Nasıl çalışıyor" tablosunda da duruyor; günlükle karşılaştırmak için
gerekiyor.

**Gelişmiş (kapalı gelir).** Yerleştirme kipi, bilimsel ayarlar, kısa prova
(eski adıyla duman testi), kaldığı yerden devam, tek tek adım seçimi ve
çalışma alanı buraya taşındı. Çalışma alanı kutusu eskiden sayfanın en
üstündeydi; artık en altta ve kapalı. Tarayıcıdaki anahtarın yüklenmesi
bundan etkilenmedi (ekranda doğrulandı: anahtar yine kendiliğinden doluyor).

**Ekrandan kalkanlar:** hedef kartındaki sunucu çıktı klasörü yolu
(`C:\Users\...\alanlar\1f392...`), hedef seçicideki `python src/hedefler.py
--sablon` yönlendirmesi, "Nasıl çalışıyor" sekmesindeki iki komut satırı ve
proje klasörü yolu, "sıradaki parti için çalıştırman gereken komutu yazar"
cümlesi, önbellek cümlesindeki "(aşama 1)" gibi numaralar.

**Değişmeyen:** hiçbir hesap, eşik, kapı ya da sıralama mantığına
dokunulmadı. Değişen yalnızca neyin nerede ve hangi sözcüklerle göründüğü.

**Doğrulama:** 21 süit, 1660 denetim geçti. Arayüz gerçekten açıldı
(`--acik`, yerel) ve altı adımın altısı da ekran görüntüsüyle görüldü;
"ekranda şöyle görünüyor" iddiası koda bakarak değil, bakarak yazıldı.

**Eskiyen iki denetim.** `test_giris.py` büyük düğmenin "asama 0→7" metnini
kaynaktan türettiğini ölçüyordu; o metin artık yok. `test_onbellek.py` ise
bir olay listesini satır sonlarıyla birlikte, birebir metin olarak
arıyordu; kod aynı kaldığı hâlde girinti değişince kaldı. İkisi de yeni
doğruyu ölçecek biçimde değiştirildi: ana düğmede aşama numarası
OLMAMASI, her aşamanın bir sade adı ve gerekçesi bulunması, "ne olacak?"
kutusunun kapıyı/indirmeyi/eleme yapmayan ölçümleri yazması; önbellek
denetimi ise boşluklara duyarsız hâle getirildi.

**Açık kalan (A33'ün geri kalanı):** hedef başına ayrı sayfa yerine tek
sonuç sayfası, siteyle birleşme ve kapalıyken davranış (A32), kendi
hedefini arayüzden ekleme (A27).

### 2.25 HEDEF BAŞINA AYRI SAYFA KALKTI (18 Aralık 2026) — A33, 2. parça

**Neden:** Arat'ın sözü açıktı: *"hedef bir seçimdir, ayrı bir yer değil."*
Site bir kapak + beş ayrı sayfadan oluşuyordu (`docs/egfr/`, `vegfr2/`,
`met/`, `ache/`, `maob/`). Hedef değiştirmek "başka bir yere gitmek"
demekti ve kapağa geri dönmeden öteki hedefe geçilemiyordu.

**Yapılan:** Tek bir `docs/index.html`. Beş hedefin sonucu o sayfanın
içinde; yukarıdaki seçiciden hedefe basınca aşağısı yerinde değişiyor,
adres `#egfr` gibi oluyor (yani belirli bir hedefin bağlantısı yine
paylaşılabiliyor).

**Sayılar yeniden hesaplanmadı.** Burada iki yol vardı: her bloğu
sıfırdan yeniden üretmek, ya da yayınlanmış sayfanın kendisinden okumak.
Birincisi seçilseydi, yalnızca koşum kökünde bulunan dosyalara
(`results/tum_ligandlar_durum.csv` gibi) dayanan bölümler sessizce
düşerdi — o dosyalar `docs/` ağacında yok. İkincisi seçildi: yeni modül
`src/sonuc_gorunumu.py`, her hedefin yayınlanmış sayfasından künye
kartından footer'a kadar olan gövdeyi olduğu gibi alıyor. Bu, A25'te
verilen kararın aynısı: **tek kaynak**, aynı sayı iki yerde yeniden
hesaplanmaz.

**Eski adresler kırılmadı.** `onkosilico.me/egfr/` yayındaydı; silmek
paylaşılmış her bağlantıyı 404 yapardı. O adreslere yönlendirme konuldu
ve yönlendirme doğru hedefe gidiyor (`../#egfr`), yani eski bir bağ
bugün de açılıyor ve açılınca zaten o hedef seçili geliyor. `veri.json`
ve `figures/` yerlerinde kaldı — tek sayfa figürleri oradan gösteriyor
ve kendini oradan yeniden üretiyor.

**Üretim sırasında çıkan üç kusur** (üçü de ekranda ya da ikinci koşumda
görüldü, hiçbiri koda bakarak bulunmadı):

* **Kusur 33 — yönlendirme kendi kaynağını yiyordu.** Yönlendirmeyi
  doğrudan `docs/<hedef>/index.html` üzerine yazınca, bir SONRAKİ üretim
  o klasörde gerçek sayfa yerine yönlendirmeyi buluyor ve gövdeyi
  çıkaramıyordu. Yani komut ikinci kez koşunca tek sayfa bütün sonuçları
  kaybediyordu. Gerçek sayfa artık önce `sonuc.html` adıyla saklanıyor,
  yönlendirme ondan sonra yazılıyor; `yerlesim_bul` de önce ona bakıyor.
  Test bunu açıkça ölçüyor (aynı komut üç kez koşuyor).
* **Kusur 34 — iki CSS birleşince sayfa okunamadı.** Kapağın kendi CSS'i
  karanlık kipe uyum sağlıyordu, hedef sayfalarının CSS'i yalnızca açık
  kip için yazılmıştı. Birleşince karanlık kipteki tarayıcıda gövde beyaz,
  kapağın uyarı kutuları siyah çıktı: "Örnek koşumlardır" uyarısı
  okunamaz bir kara şeride döndü. Sayfa tek renk kipine (açık)
  sabitlendi — hedef sayfaları zaten hep öyleydi, yani kaybedilen bir şey
  yok. Karanlık kip ayrı bir iş olarak yapılabilir.
* **Kusur 35 — yazdırmada boş tablolar.** Tablolar yalnızca hedef
  seçilince çiziliyordu; yazdırma görünümünde bütün bölümler açıldığı
  hâlde seçilmemiş hedeflerin tablosu boş kalıyordu. Artık hepsi açılışta
  bir kez çiziliyor (toplam ~90 satır, maliyeti yok).

**Dağıtım listesi, dördüncü kez.** `tests/test_baslatici.py` yeni
`sonuc_gorunumu.py` modülünün Colab dağıtım listesinde olmadığını
yakaladı. Bu tuzak dördüncü kez kuruldu (önceki üçü: `capraz_hedef.py`,
`kapak.py`, `filtreler.py`) ve dördünde de aynı test yakaladı. Liste
`ARAYUZ_BASLAT.py` içinde.

**Yerel zip anlık görüntüsü.** `OnkoSilico_FIXED.zip` (git'in izlemediği,
yalnızca bu makinedeki bir anlık görüntü) eskimişti ve yeni modülü
içermediği için `test_baslatici.py` yanlış bir eksiklik bildiriyordu.
Zip, değişen dosyalarla tazelendi; öteki üyeleri birebir korundu.

**Doğrulama:** 22 süit, 1744 denetim. Yeni süit `tests/test_tek_sayfa.py`
(84 denetim) iskelet sözleşmesini (iki modül aynı işaretlere bakıyor mu),
id çakışmasını, figür yollarını, gömülü JSON'un geçerliliğini,
yönlendirmeleri ve yeniden üretilebilirliği ölçüyor. Sayfa ayrıca
tarayıcıda gerçekten açıldı: beş hedefin beşi de seçildi, tabloları
doldu (8/20/21/21/21 satır), 50 figürün hiçbiri kırık değil, eski adres
`/egfr/` doğru hedefe gitti.

**Açık kalan:** Çok hedefi AYNI ANDA seçip tek tabloda birlikte görmek
(A33'ün 2. maddesindeki "her molekül için hedef sütunları, ortak
sıralama") henüz yok; bugün hedefler tek tek seçiliyor. Karşılaştırma
şimdilik arayüzün "Çapraz hedef" sekmesinde yapılıyor.

### 2.26 SİTE VE HESAPLAMA ARAYÜZÜ TEK KAPI OLDU (18 Aralık 2026) — A33, 3. parça

**Neden:** Arat'ın isteği: *"site ve arayüz birleşsin kısmını da
istiyorum."* Bugüne kadar iki ayrı dünya vardı: `onkosilico.me` duran
bir sonuç sitesi, hesaplama arayüzü ise ayrı çalışan bir program. Siteye
gelen biri kendi molekülünü deneyemiyordu; yalnızca Colab bağlantısı
vardı ve o da sayfanın içinde bir şerit olarak duruyordu.

**Yapılan:** Ana sayfanın en üstüne, örnek koşumlardan ÖNCE, "Kendi
molekülünle dene" kutusu kondu. Kutunun üç hâli var; hangisinin
görüneceğine tarayıcı karar veriyor.

**KAPALI (varsayılan hâl).** Arat'ın 18 Aralık akşamı verdiği son karar
burada birebir uygulandı:

* Mesaj: *"Sistem şu an kapalı. Başka bir zaman yükleme yapabilir ya da
  sistem açıldığında molekülünüzü yükleyebilirsiniz."*
* Tek seçenek **Colab**. "Kendi bilgisayarında çalıştır" seçeneği
  **sunulmuyor**.
* **Sıra yok, bekleme yeri yok, takip kodu yok.** Bu yüzden kapalıyken
  sayfada **yükleme kutusu da yok** — hiçbir kullanıcı molekülü
  saklanmıyor, çünkü hiç alınmıyor. A32'nin veri/gizlilik riski bu
  kararla büyük ölçüde ortadan kalkıyor.
* Örnek koşumlar her zaman açık; sayfa kırılmıyor.

**AÇIK hâl.** Hesaplama arayüzü **aynı sayfanın içinde**, çerçevede
açılıyor. Yanında "yeni sekmede aç" da var. Ziyaretçi başka bir ürüne
geçmiş gibi hissetmiyor — A33'ün istediği tam buydu.

**Açma/kapama düğmesi: `docs/sunucu.json`.** Sayfadan AYRI duran küçük
bir dosya. İçindeki `adres` alanı doluysa sayfa o adresi yokluyor,
boşsa doğrudan "kapalı" diyor.

* **Neden ayrı dosya:** sistemi açıp kapatmak için siteyi yeniden
  üretmek gerekmesin. Tek alan değişir, gönderilir, biter.
* **`kapak.py` bu dosyaya VARSA hiç dokunmuyor.** Dokunsaydı, Arat
  sistemi açtıktan sonra ilk üretim onu sessizce kapatırdı.
* **Varsayılan adres BOŞ.** Hiçbir makine, sahibi açıkça yazmadan
  dışarıya açılmış görünmesin. Testte bu ayrıca ölçülüyor: yayına
  kazara bir makine adresi girerse süit düşer.

**Yoklama nasıl yapılıyor ve ne söylemiyor.** Tarayıcı `no-cors` bir
istek atıyor. Bunun değeri: hesaplama sunucusunda **hiçbir değişiklik
gerektirmiyor**, yani çalışan bir kurulumu bozma riski sıfır. Bedeli:
yanıtın içeriği okunamıyor. Yani bu yoklama *"o adreste bir sunucu yanıt
verdi"* der, *"hesaplama sağlıklı"* DEMEZ. Bu sınır sayfanın kendisinde
de yazılı — gizlenmiyor.

**JavaScript kapalıysa** görünen hâl KAPALI olur. Yani en kötü durumda
ziyaretçi doğru mesajı görür; boş ya da kırık bir kutu değil. Bu da
testte ölçülüyor.

**Denerken çıkan iki kusur:**

* **Kusur 36 — çerçevedeki arayüz "ikinci bir ürün" gibi görünüyordu.**
  Sayfa açık renkte, çerçeve içindeki arayüz tarayıcının karanlık
  tercihine uyup simsiyah açılıyordu. Açık bir sayfanın ortasındaki
  siyah kutu, tam da A33'ün istemediği "iki ayrı dünya" görüntüsüydü.
  Arayüz artık aynı renk kipine zorlanıyor (`__theme=light`); arayüz
  kodunda değişiklik yok.
* **Kusur 37 — Arat kendi makinesinde deneyemezdi.** Yoklama yalnızca
  `https://` adresleri kabul ediyordu. Doğru bir kuraldı (https bir
  sayfadan düz http'ye istek tarayıcı tarafından engellenir ve sayfa
  sebebini söylemeden "kapalı" görünür), ama `http://localhost` ve
  `http://127.0.0.1` adreslerini de eliyordu — oysa tarayıcılar onları
  güvenli sayıyor. Yerel adresler istisna edildi; böylece sunucu kendi
  bilgisayarında çalışırken gerçek siteyle denenebiliyor. (Bu istisna
  sayesinde bu oturumda açık hâl gerçekten denendi.)

**Doğrulama:** 22 süit, 1773 denetim. `tests/test_tek_sayfa.py` 84 →
113 denetim. Ölçülenler arasında: JavaScript kapalıyken kapalı hâlin
görünmesi, Arat'ın cümlesinin birebir durması, "kendi bilgisayarında
çalıştır"ın sunulmaması, sıra/takip kodu vaat edilmemesi, kapalı kutuda
hiç `<input>` olmaması, varsayılan adresin boş olması ve var olan ayarın
üzerine yazılmaması. Sayfa ayrıca tarayıcıda **iki hâlde de** açıldı:
önce kapalı (Colab bağlantısı doğru dolu, yükleme alanı yok), sonra
gerçek arayüz yerelde çalışırken açık (altı adımlı akış çerçevenin
içinde göründü).

**Açık kalan ve Arat'ın kararına bağlı olan:** A32'nin asıl riski
duruyor. Sayfa tarafı hazır, ama Arat'ın bilgisayarını dışarıya açacak
tüneli kurmak ve güvenliğine karar vermek onun açık eylemi. Bu oturumda
hiçbir makine dışarıya açılmadı; yayına giden `adres` alanı BOŞ.

**Sonradan eklenenler (18 Aralık 2026, gece, Arat'ın iki uyarısı üzerine):**

**Kusur 38 — sayfanın ekseni kaymıştı.** Arat ekran görüntüsünde gösterdi:
sayfanın altında yatay bir kaydırma çubuğu vardı, başlıklar ortadan
kaçmıştı. Sebep ilk bakışta göründüğünden derindi. Hedef sayfalarının
kendi biçimi (artık ana sayfanın içine giriyor) `th,td { white-space:
nowrap; text-align:right }` diyor. Bu biçim ana sayfanın kendi CSS'inden
**sonra** yazıldığı için kapağın tablolarını da eziyordu: "Glioblastomadaki
rolü" sütunundaki uzun açıklama hiç sarmıyor, tablo 1554 piksele uzuyor ve
896 pikselik kutuya sığmadığı için **bütün sayfayı** yana kaydırıyordu.
Üç katmanlı düzeltildi: kapağın kendi tablolarında sarma geri açıldı
(hedef bölümlerinin tablolarına dokunulmadan), sütun genişlikleri yüzdeyle
sabitlendi, ve tablolar bir kaydırma kutusuna alındı — böylece bundan
sonra sığmayan bir tablo olursa yana kayan şey yalnızca o tablo olur,
sayfa değil. Masaüstü (1009 piksel) ve telefon (375 piksel) genişliğinde
ölçüldü: sayfa her ikisinde de kaymıyor.

**Kapalı hâlde ÖRNEK GÖRÜNÜM.** Arat: *"sistem açık olsun demiyorum ama en
azından arayüz açık olsun, form falan kısımları görünsün; bağlı olmadığına
dair kırmızı bir uyarı koyabilirsin köşeye."* Kapalı hâl artık yalnızca
mesaj ve Colab düğmesinden ibaret değil: altında arayüzün **altı adımı da**
görünüyor — hedef seçimi, molekül yükleme kutusu, "ne olacak?", başlat ve
durdur düğmeleri, ilerleme çubuğu, sonuç. Köşede kırmızı bir rozet var:
**BAĞLI DEĞİL — ÖRNEK GÖRÜNÜM**. Üstünde de düz cümleyle yazıyor: hiçbir
düğme bir şey yapmaz, hiçbir kutu dosya kabul etmez.

Bu bölüm **bilerek cansız**. İçinde tek bir `<input>`, `<form>`,
`<button>`, `<select>` ya da `<textarea>` yok; hepsi görünüşte öyle duran
`<div>` ve `<span>`. Yani ziyaretçi ne kadar uğraşırsa uğraşsın kazara bir
molekül yollayamaz — "kapalıyken hiçbir kullanıcı molekülü saklanmaz"
sözü teknik olarak da tutuyor, yalnızca niyette değil. Bir test bu beş
etiketin yokluğunu ayrı ayrı ölçüyor.

**Sapma koruması.** Örnek görünüm, gerçek arayüzün altı adımını
gösteriyor. Arayüz değişip burası kalsaydı ziyaretçiye yanlış bir şey
gösterilirdi. Bir test `app/arayuz.py` dosyasını okuyup altı adım
başlığını çıkarıyor ve her birinin örnek görünümde de bulunduğunu
doğruluyor.

**Arat için kod notu.** `src/kapak.py` başına, sistemi kendi bilgisayarına
bağlamak istediği gün izleyeceği adımlar yazıldı: arayüzü başlat, tünelle
dışarı aç (A32'yi okumadan yapma), `docs/sunucu.json` içindeki `adres`
alanını doldur, kapatmak için yeniden boşalt. Notta ayrıca şu da yazılı:
bağlamak için **o dosyada değişiklik yapması gerekmiyor**.

### 2.27 COLAB DENEYİMİ: TEK TUŞ, YAPIŞTIRILACAK KOD YOK (19 Aralık 2026) — A38

**Neden.** Colab'ı kullanacak kişi, araca ulaşmadan önce anlamadığı şeyler
yapıyordu: üç başlatıcı dosyası arasından seçim, 262 satırlık kodu bir
hücreye yapıştırmak, bir zip dosyasını bulup yüklemek, sebebi yazmayan bir
Google Drive izin penceresi, ve "önce çalışma zamanını GPU yap" uyarısının
yalnızca metinde durması. Arat'ın 20 Aralık'taki onayıyla on bir maddelik
bir liste çıkarılmıştı; bu oturumda 1-9 yapıldı.

#### Tek başlatıcı: `BASLAT.py` (A9 kapandı)

Üç dosya (`ARAYUZ_BASLAT.py`, `KUR_VE_CALISTIR.py`, `COLAB_BASLAT.py`) tek
dosyada birleşti; kipler `--arayuz` (varsayılan), `--kosum`,
`--yalniz-kurulum`. "Hangi hücreyi seçmeliyim?" bloğu ve onu üç dosyada
**birebir aynı** tutmayı zorunlu kılan denetim birlikte kalktı: cevabı her
zaman aynı olan bir soruydu.

Eski üç dosya **silinmedi**. Eski not defterlerinde ve Drive kopyalarında
hâlâ duruyor olabilirler; artık kendi kurulumlarını yapmıyorlar, işi
`BASLAT.py`'ye devrediyorlar. İki ayrı kurulum mantığı tutmak, birinin
sessizce eskimesi demekti.

#### Zip yükleme kalktı — bu bir kolaylık değil, bir TUZAĞIN kaldırılması

Eski yol: kullanıcı `OnkoSilico_FIXED.zip` dosyasını seçiyor, başlatıcı
zip üyelerini bir **izin listesine** göre klasörlere dağıtıyordu. O düzen
**dört ayrı kez** sessizce kırıldı (`hedefler.py` + `ligand_defteri.py`,
`capraz_hedef.py`, `filtreler.py`/`kapak.py`, `sonuc_gorunumu.py`):
listeye eklenmeyen yeni bir modül Colab'a hiç kopyalanmıyor ve ilk
import'ta `ModuleNotFoundError` ile çöküyordu. Her seferinde aynı test
yakaladı — yani tuzak her seferinde yeniden kuruldu.

Depo 17 Aralık'ta herkese açık olduğu için kod artık `git clone` ile
iniyor. İnen kopyada depodaki **her** dosya var; "listeye eklemeyi unutma"
diye bir şey kalmadı. Testin işi de değişti: artık listenin güncelliğini
değil, **o düzenin geri gelmediğini** ölçüyor (`files.upload`, `zipfile`,
`STAGE_FILES`, `APP_FILES` betikte bulunmamalı).

**Kod ile sonuçlar artık ayrı yerde.** Kod `/content/onkosilico-kod`
(her oturumda yeniden iner, saniyeler sürer, hep güncel olur), sonuçlar
ayrı bir kökte. Eskiden ikisi de Drive'ın içindeki aynı klasördü; kodu
Drive'a yazmak hem yavaştı hem de eski bir kopya orada kalıp güncel sürümle
karışabiliyordu.

#### Tek hücrelik defter: `notebooks/BASLA.ipynb`

Siteden açılan defter artık bu. İçinde **tek** kod hücresi var ve o hücre
yalnızca başlatıcıyı indirip çalıştırıyor — yani hücrenin kendisi bir daha
değişmiyor, kullanıcı her zaman güncel sürümü alıyor. Uzun iki defter
(`OnkoSilico_Colab.ipynb` 26 hücre, `KENDI_MOLEKULUNU_DENE.ipynb` 16 hücre)
**silinmedi**, başlarına "İLERİ DÜZEY DEFTER" notu kondu: aşamaları tek tek
koşturmak isteyen onları kullanıyor.

#### Google Drive artık İSTEĞE BAĞLI

Varsayılan: Drive'a **hiç dokunulmaz**, izin penceresi açılmaz, sonuçlar
Colab oturumunun içinde durur. Kalıcılık isteyen defterdeki *"sonuçlarımı
kaydet"* kutusunu işaretler. İki hâlin de **bedeli ekranda yazılı**: geçici
kipte "oturum kapanınca silinir", kalıcı kipte "izin penceresi Drive'a
yazabilmek için".

#### GPU: kendisi buluyor, yoksa açıkça söylüyor, süre UYDURMUYOR

Eski kod `import torch` ile bakıyordu ve `except ImportError: pass`
diyordu: torch kurulu değilse GPU sorusu **hiç sorulmuyordu**. Artık
`nvidia-smi` okunuyor (torch'a gerek yok, kart yokken de kurulu olur).
GPU yoksa aşama 1-4'ün normal çalıştığı, yalnızca aşama 5'in (GNINA ile
yeniden puanlama) yavaşlayacağı yazılıyor ve iki seçenek veriliyor: GPU
iste, ya da aşama 5'i atla.

**Oraya bir SÜRE SAYISI yazılmadı ve bu bilinçli.** GPU'suz GNINA bu
projede hiç ölçülmedi; ölçülmemiş bir sayı yazmak kullanıcıya yanlış söz
vermektir. Metin bunu da söylüyor: "ne kadar yavaş olduğu henüz ölçülmedi".
A38'in 10 ve 11. maddeleri (Colab'da GNINA ve Vina süresinin ölçülmesi)
tam bu yüzden açık duruyor ve **Arat'ın kendi Colab'ında** yapılacak.

#### İndir ve kaldığın yerden devam et — `src/devam_paketi.py`

Drive isteğe bağlı olunca yeni bir risk doğdu: bağlanmayan kullanıcının
saatler süren koşusu oturumla birlikte silinir. İki çare eklendi.

* **Sonuç paketi** — tablolar, grafikler, sonuç sayfası ve en iyi pozlar.
  Gerçek EGFR koşumunda ölçüldü: **1,5 MB / 53 dosya**.
* **Devam paketi** — buna ek olarak ara dosyalar ve yerleştirme çıktısı.
  Ölçüldü: **4,8 MB / 159 dosya** (açıldığında 21,2 MB). Yeni bir oturumda
  arayüzden yüklenince dosyalar o alana açılıyor ve **hangi aşamadan devam
  edilebileceği** yazılıyor.

**Pakete girmeyenler ve sebepleri** (hepsi künyede yazılı): `models/` —
ölçüldü, **70 MB**, ve içindekiler birer önbellek (silinirse yeniden
eğitiliyor, sonucu değiştirmiyor); `input/` — kullanıcının kendi molekül
kütüphanesi; `bin/` — Vina/GNINA ikilileri, GNINA tek başına 1,9 GB.
`docking/` klasörünün tamamı yalnızca devam paketinde: 12 ligandlık bir
koşumda 12,8 MB, 200 ligandda yüz megabaytları bulur. Ama içindeki üç
küçük dosya (en iyi pozların SDF'i, yerleştirme kutusu, temizlenmiş
reseptör) sonuç paketine de giriyor — onlarsız indirilen sonuçla pozlara
bakılamazdı.

**Yüklenen zip'e GÜVENİLMİYOR.** Yol geçişi (`..`), mutlak yol, sürücü
harfi, izinsiz klasör ve uzantı reddediliyor; zip bombasına karşı üye
sayısı ve açılmış boyut sınırlı; atlanan dosyalar **sayıyla** bildiriliyor
(sessizce atmak, eksik bir dosyanın sebebini aranamaz yapar). Paketin
hangi hedefe ait olduğu künyesinde yazılı ve **başka hedefin paketi
açılmıyor**: EGFR sonuçlarını VEGFR2 klasörüne dökmek hatasız ama yanlış
bir koşum üretirdi.

Ters bölülü üye adları (Windows'ta yapılmış zip) reddedilmiyor,
**çevriliyor** — reddetmek meşru bir paketi açılamaz yapardı; eski
başlatıcıda tam bu yüzden hiçbir dosya yerine gitmiyordu. Önemli olan,
çevirdikten sonra denetimin yine yapılması: ters bölülü bir yol geçişi de,
izinsiz bir klasör de hâlâ reddediliyor.

#### Bu işi yaparken çıkanlar

* **Paketleme tek yola taşınırken eski bir kusur yeniden doğdu.**
  `app/sonuclar.py`'nin kendi zip üreticisi vardı; onu `devam_paketi`'ne
  bağlayınca, yalnızca `logs/*_summary.json` bulunan bir alanda **içi boş**
  bir zip üretilmeye başladı. Bu tam olarak daha önce ölçülüp düzeltilmiş
  bir kusurdu ve aynı test yakaladı. Artık "gerçek çıktı" (tablo, grafik,
  sayfa, ara dosya) yoksa paket **hiç üretilmiyor** ve sebebi yazıyor.
  İki ayrı paketleyici tutmanın bedeli buydu; artık indiren de geri
  yükleyen de aynı listeye bakıyor.
* **Siteden açılan defter değişince yayındaki düğme eski deftere
  gidiyordu.** Bağlantı yayınlanmış `veri.json` künyesinden geliyor (tek
  kaynak) ve orada koşum günündeki defterin adı yazıyor. Kırık bir bağ
  olmadığı için **kimse fark etmezdi**: ziyaretçi 16 hücrelik ileri düzey
  deftere düşerdi. Artık depo ve dal künyeden, **defter yolu koddan**
  geliyor. `docs/sunucu.json` da bu tek alanda güncelleniyor; `adres`
  alanına (Arat'ın açma/kapama düğmesi) dokunulmuyor.
* **"Colab'da aç" düğmesinin adresi yalnızca JavaScript ile konuyordu.**
  JavaScript kapalı bir tarayıcıda düğme hiçbir yere gitmiyordu — üstelik
  sayfanın o hâli "tek seçeneğin Colab" diyor, yani ölü düğme tam en kötü
  yerdeydi. Adres artık HTML'in içinde yazılı; `sunucu.json` varsa yine
  onu ezer.
* **Kendi hatam: CRLF dosyayı `sed -i` ile değiştirdim.** `src/config.py`
  depoda CRLF ve öyle kalmalı; `sed -i` dosyanın tamamını LF'ye çevirdi ve
  tek satırlık bir değişiklik 922 satırlık sahte bir diff'e dönüştü.
  Geri alınıp ikili kipte yeniden yapıldı (sonuç: 1 satır). **Kural: satır
  sonu CRLF olan dosyaya metin aracıyla dokunma.**

#### İlk gerçek Colab denemesinde çıkan kusur (aynı gün)

Arat defteri Colab'da açtı, ilk hücre **HTTP 404** ile düştü: depodaki
defterlerde depo adı `"baska/depo"` yazıyordu. O değeri oraya **testin
kendisi** yazmıştı — `test_asama7.py` aşama 7'yi sahte bir depo adıyla
koşturuyor, aşama 7 de depo adını **kaynak ağacındaki gerçek deftere**
yazıyor. Test temizlik yapmadığı için bozuk dosya commit'lendi.

Asıl yanlış varsayım şuydu: "depo adını aşama 7 nasılsa düzeltir." Düzeltmez.
Defteri GitHub üzerinden açan ziyaretçinin bilgisayarında aşama 7 **hiç
koşmaz**; dosyada ne yazıyorsa o kullanılır. Aynı hata
`KENDI_MOLEKULUNU_DENE.ipynb` içinde **ilk commit'ten beri** duruyordu, yani
o defter yayınlandığı günden beri yanlış depoya bakıyordu.

Dört düzeltme: gerçek depo adı iki deftere de yazıldı ve
`config.COLAB_DEPO_VARSAYILAN` tek kaynak oldu; test dokunduğu defterlerin
ilk hâlini saklayıp her denemeden sonra geri yazıyor; yeni denetimler teslim
edilen defterlerde yer tutucu bir ad bulunmamasını ölçüyor (yer tutucuyu
geri koyup testin gerçekten düştüğü görüldü); hücre artık 404'ü internet
sorunundan ayırıyor, **denenen adresi yazıyor** ve DEPO satırını gösteriyor.
Eski mesaj "birkaç dakika sonra tekrar dene" diyordu — depo adı yanlışken
tekrar denemek hiçbir zaman işe yaramazdı.

**Ders:** bir test, depo ağacındaki bir dosyayı değiştiriyorsa onu geri
yazmak zorundadır. Burada süit yeşil kalırken teslim edilen ürün bozuldu.

**Süit:** 22 → **23 süit, 1931 denetim**, hepsi geçiyor. Yeni süit
`tests/test_devam_paketi.py` (65 denetim); `test_baslatici.py` yeniden
yazıldı (59 denetim) ve artık proje kökünde bir zip bulunmasına **bağlı
değil** — eskiden zip yoksa atlanıyordu, yani çoğu makinede hiç koşmuyordu.

**DOĞRUDAN SÖYLENMESİ GEREKEN SINIR.** Colab'a bu ortamdan erişilemiyor.
Yapılan her şey sözdizimi, testler ve **yerel tarayıcıda gerçekten
bakılarak** doğrulandı (arayüz açıldı, iki indirme düğmesi ve yükleme
kutusu görüldü, boş alanda dürüst uyarı çıktı). Ama "Colab'da tek tuşa
basınca gerçekten açılıyor mu" sorusunu ancak Arat kendi Colab'ında
yanıtlayabilir. A9'un kapanışı da bu yüzden "başlatıcı kısmı kapandı" diye
yazıldı.

### 2.28 GPU UYARISI GÖRÜNÜR, HAZIR DENEME KÜMELERİ (20 Aralık 2026)

#### "Ben bile kaçırdım"

Arat'ın sözleri: *"T4 gpu seçilmediği çok küçük bir uyarı olarak
gözüküyor ben bile kaçırdım."* Uyarının **metni** doğruydu (A38/4'te
özenle yazılmıştı); görünürlüğü yanlıştı. Düz bir satır olarak basılıyor
ve kurulum çıktısının onlarca satırı arasında kayboluyordu.

Üç yerde düzeltildi:

* **Başlatıcıda:** ASCII çerçeve içinde, başlığı büyük harfle. Çerçeve
  metni kendisi sarmalıyor; eskiden metin elle 70 karaktere kırılmıştı ve
  çerçeve onu bir kez daha kırınca liste okunmaz hâle geliyordu.
* **Colab'da:** büyük, kırmızı, çerçeveli bir HTML kutusu. Colab tespiti
  `COLAB_RELEASE_TAG` ortam değişkeniyle yapılıyor.
* **Arayüz sayfasının en üstünde:** kullanıcının asıl baktığı yer burası.
  Arayüz GPU'yu `nvidia-smi` ile kendisi arıyor — `import torch` ile
  bakmak "GPU yok" değil "bilmiyorum" demektir, aynı tuzak başlatıcıda da
  vardı.

Ve en önemlisi: **uyarı tekrarlanıyor.** Arayüz bağlantısı ekranın alt
ucunda çıkıyor, ilk kutunun üstüne ise onlarca satır kurulum çıktısı
biniyor. GPU yoksa uyarı bağlantının hemen üstünde bir kez daha
gösteriliyor. Bir test bunu ölçüyor: `gpu_goster` çağrısı birden fazla
yerde geçmeli ve biri `arayuzu_baslat` çağrısından hemen önce olmalı.

Süre sayısı yine **yazılmadı**: GPU'suz GNINA hâlâ ölçülmedi (A38/10).

#### Hazır deneme kümeleri: `ornek_kutuphaneler/`

İkinci engel şuydu: aracı denemek isteyen kişinin ilk işi cmnpd.org'a
gidip 11 MB'lık bir dosya indirmekti. Bir şeyin çalışıp çalışmadığını
görmek için fazla uzun bir yol.

Artık depoyla birlikte dört küçük dosya geliyor: **10, 50, 250 ve 1000
molekül**. Arayüzde *2. Hangi moleküllere bakalım?* altında tek seçimle
kullanılıyor; dosya `input/` içine kopyalanıyor ve koşu başlayabiliyor.

Seçim **rastgele değil**, molekül kimliğinin sha256 özetine göre
belirlenmiş. Üç sonucu var: aynı kaynaktan her zaman aynı dosya çıkıyor
(yeniden üretince diff boş); kümeler **iç içe** (10 ⊂ 50 ⊂ 250 ⊂ 1000),
yani "10'da gördüğüm molekül 250'de niye yok?" sorusu doğmuyor; ve seçim
kütüphanenin dosya sırasından bağımsız — ilk N molekülü almak,
kütüphanenin bir ucundan örnek almak olurdu. Rastgele sayı üreteci
kullanılmadı: tohum verilse bile Python sürümleri arasında aynı kalacağı
garanti değildir, sha256'nınki garantidir.

Dosyalarda yalnızca kimlik ve SMILES var; CMNPD'nin hesapladığı
özellik kolonları taşınmıyor. Aşama 1 ile denendi: 10 molekülün onu da
standartlaştırmadan geçti, hiçbiri düşmedi.

**Lisans tarafı açıkça söylenmeli:** `KAYNAKLAR_VE_LISANSLAR.md`'de
"CMNPD veri dosyası depoya girmiyor" diye yazılı bir karar vardı ve bu
ondan bir sapmadır. CMNPD'nin yeniden dağıtım koşulu hâlâ doğrulanmış
değil. Sınırlar not edildi (en büyük dosya veritabanının ~%4'ü, yalnızca
kimlik ve SMILES, her dosyanın yanında `KAYNAK.json` künyesi) ve geri
alma yolu yazıldı: klasörü silmek yeter, arayüzdeki bölüm dosya yoksa
kendiliğinden görünmez.

#### Gözle bakmak yine bir kusur yakaladı

Arayüz tarayıcıda açılıp denendi ve ilk denemede hata verdi. Sebep
beklenmedikti: yeni düğmenin işleyicisini eklerken, hemen altındaki
`tus_yukle` fonksiyonunun `@alanli(olustur=True)` satırı kazara yeni
fonksiyona bağlanmıştı. Sonuç: yeni düğme iki kez sarmalanmış (çalışmıyor),
**`tus_yukle` ise hiç sarmalanmamış** — yani kullanıcının yüklediği dosya
yanlış çalışma alanına yazılabilirdi. Görünür hata yeni düğmedeydi;
tehlikeli olan, hata vermeyen diğeriydi.

**Süit:** 23 → **24 süit, 1982 denetim**. Yeni süit
`tests/test_ornek_kutuphane.py` (39 denetim), `test_baslatici.py` 59 → 71.

### 2.29 AYNI KİŞİ, BAŞKA CİHAZ (20 Aralık 2026)

Arat: *"aynı drive hesabını kullanan farklı cihazlardan giriş yaparken
aynı oturuma bağlanmıyor."*

**Sebep tasarımın kendisiydi.** Çalışma alanı anahtarı (16 haneli) hesap
yerine geçiyor ve **tarayıcının hafızasında** duruyor. İkinci cihazda o
anahtar yok; dolayısıyla alan açma mantığı "anahtarı olmayan yeni bir
ziyaretçi" görüp **boş bir alan** açıyordu. Sonuçlar silinmemişti — Drive
klasörünün içinde, aynı diskte duruyorlardı. Ama kullanıcı onlara
ulaşamıyordu ve ekranda hiçbir şey bozuk görünmüyordu: sadece bütün iş yok
olmuş gibi duruyordu. Bu, bu projede defalarca görülen kusur türünün bir
örneği daha — çöken bir şey yok, yalnızca sessizce yanlış olan bir şey var.

#### Düzeltme 1: tek kişilik kip

Ayrım şu: **ayrı alanlar her zaman doğru değil.** Alanlar (A18) aynı
sunucuya giren iki *farklı* araştırmacının birbirinin sonucunu ezmemesi
için var. Ama sonuçlar bir Google Drive klasörüne yazılıyorsa, o kurulum
tanımı gereği **tek kişiye** aittir: "sonuçlarımı kaydet" diyen kişi
Drive'ın sahibidir. Orada ikinci cihazı yabancı saymak yanlış.

Artık sonuç kökü Drive'ın içindeyse, anahtarı olmayan ziyaretçiye yeni
alan açılmıyor; **var olan (en son kullanılan) alan** veriliyor. Kip
koşula bağlı, zorla açık değil: geçici kipte sunucu paylaşımlı olabilir ve
alanların ayrı durması doğrudur. Elle de ayarlanıyor: `ONKO_TEK_ALAN=1`
açar, `=0` kapatır.

Bu bir davranış değişikliği olduğu için **ekranda yazıyor**: bağlantıyı
verdiğin herkesin aynı alanı göreceği de aynı kutuda söyleniyor. Sessizce
değiştirmek en kötüsü olurdu.

#### Düzeltme 2: anahtar adres çubuğunda

Geçici kipte (Drive yokken) tek kişilik kip kapalı, yani yukarıdaki çözüm
oraya uygulanmaz. Oranın çözümü: anahtar artık **adreste** duruyor
(`?alan=<anahtar>`). Açılışta adresten okunuyor ve tarayıcıdakinin önüne
geçiyor (kullanıcı bir bağlantıyı bilerek açmıştır); alan çözülünce adrese
geri yazılıyor. Yani "adresi öteki cihazda aç" yetiyor; 16 haneli bir
diziyi elle taşımak gerekmiyor.

Yazma `history.replaceState` ile yapılıyor — yeni bir geçmiş kaydı
bırakmaz, geri tuşunu bozmaz. Alan değiştirince adres de güncelleniyor:
güncellenmezse sayfa yenilendiğinde adresteki **eski** anahtar okunur ve
kullanıcı az önce çıktığı alana geri düşerdi.

**Güvenlik değişmedi.** Anahtar her iki yolda da aynı beyaz listeden
geçiyor (yalnızca `[0-9a-f]`, 8-64 hane); tek kişilik kip doğrulamayı
atlamıyor. Adresine `?alan=../../..` yazan biri geçersiz anahtar
muamelesi görür. Bir test bunu ayrıca ölçüyor.

#### Gözle bakmak yine bir kusur gösterdi

Doğrulama için tarayıcıda hafıza silinip ikinci cihaz taklit edildi; iki
kip de çalıştı. Ama ekran görüntüsünde başka bir şey görüldü: **kutuların
içindeki kalın yazılar görünmüyordu.** Gradio'nun koyu teması `<b>` için
açık bir renk veriyor, bizim uyarı kutularımızın zemini ise açık; yazı
zeminle aynı renge düşüyordu. "Tek kişilik kip açık." ve bir önceki
oturumda eklenen "Ekran kartı (GPU) bulundu:" etiketi bomboş görünüyordu.
Tek satırlık CSS ile düzeltildi. Bu kusur testlerle bulunamazdı; metin
sayfadaydı, sadece okunmuyordu.

**Süit:** **24 süit, 2003 denetim.**

### 2.30 OTURUM KAPANIRSA İŞ ÇÖPE GİTMESİN (20 Aralık 2026)

Arat: *"çalışırken Colab GPU'nun kullanılmadığını düşünüp kapatıyor, bütün
iş tamamlanmadan çöp oluyor."* (DUZELTILECEKLER A38 madde 12.)

**Kapanmayı engelleyemiyoruz ve engellemeye çalışmıyoruz.** Colab'ın SSS'si
boşta kalan çalışma zamanlarının zaman aşımına uğradığını söylüyor ama
ölçütleri yayımlamıyor; ayrıca GPU'lu bir çalışma zamanında kod koşmasının
GPU'nun kullanıldığı anlamına gelmediğini de yazıyor. Aşama 4 (Vina) salt
işlemcide koşar, yani GPU o sırada **gerçekten boştadır** — gözlem tutarlı.
Yine de kesin sebep bilinmiyor: Google söylemiyor.

Oturumu yapay olarak "canlı tutan" hileler (sahte tıklama, `ClickConnect`,
zamanlayıcı) **bilerek eklenmedi** (madde 12-e). Google böyle bir yol
vermiyor ve ücretsiz katmanın sınırlarını dolanmaya çalışmak oturumun
sonlandırılmasına yol açabilir. Bunun yerine kapanmanın **bedeli**
küçültüldü. Bir test, bu hilelerin kaynağa sonradan sızmadığını ölçüyor.

#### a) Ara kayıt: kayıp bir aşama değil, birkaç ligand

Aşama 4 zaten ligand başına dayanıklıydı (her tamamlanan poz diske yazılır,
sonraki koşu onu yeniden hesaplamaz). **Aşama 5 değildi:** GNINA 50'lik
parçalar halinde koşuyor, hiçbir ara sonuç yazılmıyordu. Oturum son parçada
kapandığında saatler süren bütün CNN puanlaması baştan yapılıyordu.

Yeni `src/kismi_kayit.py` iki şey yapıyor: parça parça üretilen satırları
diske yazıp geri okuyan bir **günlük**, ve o ana kadarki satırları gerçek
bir CSV olarak yazan **kısmi tablo**. Kullanımı:

* **Aşama 4:** her 10 ligandta bir (`config.KISMI_YAZ_HER`) ve koşu hata
  alsa/durdurulsa da `results/docking_results_kismi.csv`.
* **Aşama 5 / GNINA:** her parça (`config.GNINA_PARCA`, 25 poz) bitince
  `docking/yarim/gnina/parca_NNN.json` + `results/gnina_kismi.csv`.
  Yeniden başlatılan koşu, damgası tutan parçaları **hiç koşturmuyor**.
* **Aşama 5 / PLIP:** her ligandın etkileşim profili ayrı dosyada; daha
  önce çözülmüş ligandlar için PLIP yeniden koşmuyor.

**Damga, sessiz yanlış sonucun önü.** Bir kayıt yalnızca onu üreten ayarlar
birebir aynıysa geri kullanılıyor: reseptör dosyasının içerik özeti, poz
dosyasının özeti, parça boyutu, CNN kipi ve modeli, tohum, GPU kullanılıp
kullanılmadığı. Biri değişirse kayıt yok sayılıyor ve hesap yeniden
yapılıyor — ve "ayar değişti" satırı ekrana yazılıyor. Eski bir kaydı yeni
bir ayarla karıştırmak, kaybedilen zamandan çok daha kötü olurdu: kimsenin
fark etmeyeceği yanlış bir sayı.

Yazma **atomik** (önce `.gecici`, sonra `os.replace`): oturum tam yazarken
kapanırsa yarım bir JSON ya da yarım satırlı bir CSV kalmıyor. Günlük
anahtarı dosya adına dönüştüğü için dar bir beyaz listeden geçiyor; ligand
kimliği kullanıcının yüklediği dosyadan geliyor, yani dışarıdan gelen bir
metin. `../` denemesi günlük klasörünün dışına hiçbir şey yazmıyor.

Ara kayıtlar ve kısmi tablolar **devam paketine giriyor**, yani indirilen
zip yeni bir oturumda yarım kalmış işi de taşıyor.

#### b) "Şimdi indir" hatırlatması

Geçici kipte (Drive'a bağlanılmamışsa) koşu sürerken sayfada bir kutu
duruyor: ilk 20 dakika yeşil bir not, sonrasında kırmızı ve kaçırılması zor
"**N DAKİKADIR ÇALIŞIYOR — ARA SONUCU İNDİR**". Hatırlatmanın hemen altında
**düğmesi** de var ("Devam paketini şimdi indir, koşu durmaz"): başka bir
sekmede düğme arattıran bir hatırlatma işe yaramazdı. Kutu, o ana kadar
yazılmış kısmi tabloları adıyla ve boyutuyla sayıyor. Drive kipinde kutu
"dosyaların yerinde kalır" diyor ve indirmeye çağırmıyor — gereksiz gürültü
olurdu. Defterden koşturanlar için aynı hatırlatma 15 dakikada bir hücre
çıktısına, çalıştırılacak komutla birlikte basılıyor.

#### c) GPU'yu yalnızca gereken aşamada kullanmak

Colab'ın SSS'si GPU kullanılmıyorsa standart çalışma zamanına geçilmesini
öneriyor. Bu araçta GPU'ya gerçekten ihtiyaç duyan tek aşama 5'tir. Artık
iş ikiye bölünebiliyor: standart çalışma zamanında aşama 1-4, devam
paketini indir, GPU'ya geç, paketi yükle, aşama 5-7. Zorunlu değil; tek
parça halinde de çalışıyor. Yol `BASLAT.py` koşum bittiğinde ekrana
yazılıyor (`calisma_zamani_metni`).

#### d) Defterden koşturma (web arayüzüne yedek)

Colab SSS'si, not defteri arayüzünü atlayıp ağırlıklı olarak **web
arayüzünden** kullanmayı, ücretsiz çalışma zamanlarında uyarısız
sonlandırılabilecek kullanımlar arasında sayıyor. OnkoSilico'nun tasarımı
tam olarak böyle: hesap hücrede, kullanıcı gradio.live sayfasında. Bu riske
karşı `notebooks/DEFTERDEN_KOSTUR.ipynb` eklendi: hiçbir web arayüzü
açmıyor, aşama 1-4'ü hücrenin içinde koşturuyor, devam paketini indiriyor
ve GPU'ya geçtikten sonra aşama 5-7'yi koşturuyor. Normal kullanıcı için
`BASLA.ipynb` yine tek yol; bu defter yedek.

#### Yol boyu bulunan iki kusur

1. `BASLAT.py` içinde `colab_mi()` **iki kez** tanımlıydı ve ikincisi
   birincisini sessizce eziyordu; üstelik ölçütleri farklıydı (biri
   `COLAB_RELEASE_TAG`, öteki `/content` klasörü). Tek tanım kaldı, üç ölçüt
   birleştirildi.
2. `tests/test_asama45.py` ara kayıt yüzünden **yanlış şey ölçmeye**
   başlamıştı: "çıktı dosyası yoksa stdout'tan okunuyor" denetimi, bir
   önceki senaryonun ara kaydını okuyarak geçiyordu (GNINA hiç
   çağrılmıyordu). Her senaryodan önce kayıtlar siliniyor; ayrıca ara
   kaydın gerçekten işi atlattığını ölçen dört yeni denetim eklendi.

**Ölçülmeyen:** bu değişiklik Colab'da denenmedi (bu ortamdan Colab'a
erişilemiyor). Doğrulama Arat'ta. A38'in 10-11. maddelerindeki süre
ölçümleri de hâlâ açık.

**Süit:** **25 süit, 2109 denetim, 0 başarısız.**

### 2.31 SÜRE TAHMİNİ ARTIK BU MAKİNEDE ÖLÇÜLÜYOR (20 Aralık 2026)

**İş:** `DUZELTILECEKLER.md` A40 madde 5 ve 6 (ayrıca A38 madde 10-11'in
ölçüm kısmı).

**Bulunan kusur (bu oturumda ölçülerek doğrulandı).** Arayüz koşu
başlamadan önce "Yerleştirme **bu makinede** ligand başına ~87.5 s sürer
(ölçülen değer)" yazıyordu. Sayı gerçekten ölçülmüştü, ama **başka bir
bilgisayarda**: 10 Aralık 2026, i7-5500U, 4 mantıksal çekirdek, WSL1, 4
paralel iş (`config.YERLESTIRME_SANIYE_PER_LIGAND`). Kullanıcıların çoğu
Colab'da ve çoğu zaman 2 işlemci çekirdeğiyle koşuyor. Yani doğru bir
ölçüm, yanlış bir makine için "bu makinede" diye sunuluyordu. Bu, A38
madde 4'ün ("ölçülmemiş süre tahmin edilmez") ruhuna aykırıydı.

**Yapılan.** Yeni `src/hiz_kaydi.py`: her koşu kendi hızını diske yazıyor.

* Aşama 4 bitince gerçekten koşan ligandların ortalaması yazılıyor
  (önbellekten gelen ligandlar sayılmıyor; sayılsaydı hız olduğundan iyi
  görünürdü). Yanında paralel iş sayısı ve exhaustiveness duruyor.
* Aşama 5 her **gerçekten koşan** parçayı kronometreyle ölçüp poz başına
  saniyeyi ve GPU mu işlemci mi olduğunu yazıyor. Önceki oturumdan hazır
  gelen parçalar ölçüme girmiyor.
* Dosya paylaşılan önbellek dizininde (`hiz.json`), yani çalışma
  alanlarının **dışında**: hız makinenin özelliği, kullanıcının değil.
  İçinde molekül, SMILES, ligand adı, dosya adı, makine adı **yok** —
  yalnızca sayılar, işletim sistemi türü ve çekirdek sayısı. Hiçbir yere
  gönderilmiyor.

**Arayüz artık üç hali ayırıyor** (eskiden hepsi tek cümleydi):

1. *Bu makinede ölçüldü* → "~X s sürer — bu sayı **burada, senin
   koşunda ölçüldü**".
2. *Başka makinede ölçüldü* → "~X s sürebilir. **Dikkat:** bu sayı bu
   makinede değil, başka bir bilgisayarda ölçüldü... Colab'da daha az
   çekirdek verilirse daha uzun sürer."
3. *Hiç ölçüm yok* → sayı **verilmiyor**: "henüz ölçülmedi, bu yüzden
   süre yazmıyoruz."

Ölçüm tek işçinin gördüğü süreyi saklıyor; ekranda paralel iş sayısına
bölünüyor. Exhaustiveness farklıysa oranlanıyor (Vina'nın süresi
exhaustiveness ile doğru orantılı). Tek ligandlık ölçüm dosyaya girer ama
**tahmine girmez**: ilk ligand her zaman en yavaşıdır (soğuk önbellek).

**Yan fayda:** A38 madde 10-11 (Colab'da aşama 4 ve 5'in süresi) artık
kimsenin kronometre tutup bildirmesini gerektirmiyor; Arat'ın tek bir
Colab koşusu sayıyı kendiliğinden üretiyor.

**A40 madde 6 — dürüst kullanım notu.** Arayüzdeki "başlamadan önce"
kutusuna ve `notebooks/BASLA.ipynb`'ye, yalnızca geçici Colab oturumunda
görünen bir not eklendi: Google süre garantisi vermiyor, boştaki oturum
kapanır, ücretsiz katmanda en çok 12 saat; sekmeyi kapatma, bilgisayarın
uyumasın; araç kapanmaya dayanıklı ama dosyalar oturumla gider, bu yüzden
"ara sonucu indir" var; **oturumu canlı tutan hiçbir numara eklenmedi**
(A40 madde 7) çünkü Google böyle bir yol vermiyor ve kısıtları dolanmaya
çalışmak oturumun kapatılmasına yol açabilir; Colab Pro bir seçenek,
zorunlu değil.

**Yol boyu bulunan kusur.** Arat 20 Aralık'ta Colab'dan koştuğu defteri
GitHub'a kaydetti (commit `091053e`). Colab'ın "kaydet" düğmesi iki şeyi
deftere işlemiş: (a) `sonuclarimi_kaydet` varsayılanı **True** olmuş —
oysa defterin kendi metni "varsayılan olarak Drive'a hiç bağlanılmaz"
diyor, yani sonraki her kullanıcı metinle çelişen bir varsayılanla
karşılaşacaktı ve izin penceresiyle başlayacaktı; (b) o koşunun bütün
çıktıları deftere gömülmüş ("GPU VAR (Tesla T4)" satırı dahil), yani
defteri açan herkes kendi donanımı ne olursa olsun o çıktıyı görecekti.
İkisi de geri alındı; Arat'ın kendi değişikliği değil, kaydetme
düğmesinin yan etkisiydi.

**A40 madde 1 — ölçüldü, ama LİSANS ENGELİNE takılıyor.** "Kütüphanenin
hedef başına Vina sonuçlarını bir kez hesaplayıp hazır dağıtalım" fikri
için iki sayı gerekiyordu:

* **Yer:** ölçülen poz dosyası ligand başına ~9.5 KB (EGFR, 24 poz,
  229 KB). Tam kütüphanenin kapılardan geçen kısmı hedef başına kabaca
  2700-3400 ligand ediyor → hedef başına **~26-32 MB**, altı hedef için
  **~200 MB**. Cloudflare R2'nin ücretsiz 10 GB'ı için küçük bir yük.
* **Hesap:** ölçülen 87.5 s/ligand ve 4 paralel işle hedef başına
  **~16-21 saat**, altı hedef için **4-5 gün** tek seferlik hesap.

**Ama dağıtılamaz:** bu dosyalar CMNPD kütüphanesinden türüyor ve
CMNPD'nin resmî sayfasında lisans/şart bulunamadı (A35). Kendi
sunucumuzdan yayımlamak, bugüne kadar yapmadığımız bir yeniden dağıtım
olur. **A40/1, A35 çözülmeden başlamaz.** Bu, "ölçülmeli" değil artık
"engeli belli" bir madde.

**Süit:** 26 süit, test_hiz_kaydi.py 64 denetim.

### 2.32 KENDİLİĞİNDEN İNDİRME — ÜÇ KATMANIN İKİNCİSİ (20 Aralık 2026)

**İş:** `DUZELTILECEKLER.md` A40 madde 8-b. Üçüncü katman (proje sunucusu,
8-c) Arat'ın isteğiyle **ertelendi**, bu yüzden Drive'a bağlanmayan
kullanıcı için otomatik tek yedek bu katman kaldı.

**Önce ölçüldü — ve ölçüm tasarımı değiştirdi.** İlk akla gelen "her
parçadan sonra devam paketini indir" fikriydi. Gerçek dosyalarla
ölçüldüğünde tutmadığı görüldü:

| Paket | Dosya | Zip | Açılmış |
|---|---|---|---|
| `ara` (yalnız tablolar) | 13 | **89 KB** | — |
| `sonuc` | 53 | 1,5 MB | — |
| `devam` | 159 | **4,7 MB** | 21,2 MB |

Bu, **12 ligandlık** bir koşum. Yani devam paketi ligand başına ~0,4 MB;
200 ligandlık bir koşuda **~80 MB** eder. Onu her on dakikada bir
`gradio.live` tünelinden indirtmek hem yavaş hem anlamsız olurdu. Oysa
koşunun **cevabı** tablolarda ve tablolar küçük: 12 ligandda 2,9 KB, yani
ligand başına ~245 bayt → 200 ligandda ~50 KB.

**Karar:** sık ve küçük olan iner, büyük olan elde kalır.

* Yeni paket kapsamı **`ara`** (`src/devam_paketi.py`): yalnızca
  `results/`. Paketleyici hâlâ tek: indiren de geri yükleyen de aynı
  listeye bakıyor.
* Arayüzde ADIM 5'te yeni bir kutu: *"Sonuç tablolarını kendiliğinden
  indir (en sık 10 dakikada bir)"* — **varsayılan kapalı**.
* **Devam paketi elle kalıyor.** Kaldığın yerden devam etmek için pozlar
  gerekir ve onlar büyük; o düğme zaten ADIM 5'te duruyor.

**Nasıl indiriliyor.** Gradio'nun kendi indirme bağlantısına JavaScript
ile tıklanıyor. Adres **elle kurulmuyor**: tarayıcıda ölçüldü, Gradio 6
dosyaları `/gradio_api/file=<yol>` adresinden veriyor, ama bu biçim sürümle
değişebilir; bileşenin kendi `<a>` etiketine tıklamak hangi sürümde olursa
olsun çalışır.

**Gereksiz indirme engelleri.** (a) Tabloların içerik özeti saklanıyor;
değişmediyse hiçbir şey inmez — yoksa İndirilenler klasörü aynı dosyanın
onlarca kopyasıyla dolardı. (b) En sık 10 dakikada bir. (c) Ayrı ve yavaş
bir zamanlayıcı (60 s); canlı yenileme 2 saniyede bir dönüyor, denetimi
oraya koymak iki saniyede bir disk taraması demekti.

**Koşunun bitmiş olmasına BAKILMIYOR, bilerek.** Koşu bittikten sonraki
son tablo kullanıcının en çok istediği dosyadır; onu atlamak özelliği
anlamsız kılardı. Gereksiz indirmeyi engelleyen şey koşu değil içerik:
biten bir koşuda tam bir kez iner, sonra susar.

**Dürüstçe söylenen sınırlar** (kutunun hemen altında yazıyor): sekme açık
kalmalı, kapanırsa indirme de durur; tarayıcı "bu site birden fazla dosya
indirmek istiyor" diye izin sorabilir ve izin verilmezse **sessizce**
hiçbir şey inmez; bu paket devam etmek için değildir.

**Yol boyu bulunan kusur (test yakaladı).** İçerik özeti, `results/`
klasöründe **hiç dosya yokken de** geçerli bir özet döndürüyordu (boş
girdinin sha256'sı). Sonuç: hiç tablo üretmemiş bir alanda "indirilecek
yeni içerik var" sanılıp her seferinde boş bir paket üretilmeye
çalışılacaktı. Artık dosya sayacı var.

**Tarayıcıda doğrulandı:** kutu işaretlenince 60 saniye içinde 90,2 KB'lık
`onkosilico_egfr_ara_*.zip` üretildi, ekrana saatiyle yazıldı, indirme
bağlantısı oluştu; sonraki 75 saniyede içerik değişmediği için **ikinci bir
indirme olmadı**.

**Ölçülmeyen:** tarayıcının "birden fazla indirme" izin penceresinin
gerçek Colab/Chrome kurulumunda nasıl davrandığı denenmedi. Bu yüzden
8-b "güvenilir tek yedek" diye sunulmuyor; Drive hâlâ ana yol.

### 2.5 AÇIK İŞLER (bu tasarımdan artakalanlar)

* **`src/common.py:find_binary` hata mesajı yanıltıcı.** "Colab kurulum hucresini (00_setup) calistir" diyor; ama en sık sebep kurulumun eksikliği değil, **venv'in etkinleştirilmemiş olması** (16 Aralık 2026'da tam bu oldu, bkz. §2.9). Mesaj aranan yolları ve "sanal ortam etkin mi?" sorusunu da yazmalı.
* **AChE / MAO-B koşulmadı**, dolayısıyla off-target işaretlemesi gerçek veriyle hiç denenmedi. Üç hedefli koşumda `yan_hedef.bakilan` boş kaldı ve sitede süzgeç kutusu (doğru biçimde) hiç çizilmedi. Bu iki hedefin koşulması off-target özelliğini gerçek veriyle sınayacak tek yol.

1. ~~**AŞAMA 3, 3B varlığını gözetmeli.**~~ **KAPANDI (10 Aralık 2026).**
   Seçim yalnızca skora bakıyor ve `bbb_filtered_cmnpd.csv` üzerinden
   yapılıyordu — 3B konformerleri tutan SDF üzerinden değil. Bu yüzden
   konformeri olmayan bir molekül rahatça aday seçilebiliyor, AŞAMA 4 de
   onu yerleştiremiyordu. Ölçülen: 20 adayın 9'u yerleştirilemedi; kayıp
   ML'in en beğendiği adaylarda **8.2 kat** yoğunlaşıyordu.

   Düzeltme: `konformerli_aday_sec()` (saf fonksiyon, sınanabilir). Aday
   havuzu 3B'si olanlarla sınırlanıyor, böylece kota gerçekten doluyor.
   Yüksek skorlu ama yerleştirilemeyen moleküller **sessizce atlanmıyor**:
   adlarıyla ekrana basılıyor, özet JSON'a `atlanan_yuksek_skorlu` olarak
   yazılıyor ve ligand defterinde görünüyor. Gözetimi kapatmak için
   `--konformersiz-de-sec`.

   Ölçülen sonuç (aynı 200 bileşiklik koşum):

   | | önce | sonra |
   |---|---|---|
   | seçilen aday | 20 | 20 |
   | bunlardan **yerleştirilebilir** | **11** | **20** |
   | seçim eşiği | 7.341 | 6.125 |
   | benzersiz iskelet | 15 | **18** |

   Eşiğin düşmesi bu düzeltmenin dürüst bedeli: artık tahmini aktivitesi
   daha düşük ama **gerçekten yerleştirilebilen** moleküller seçiliyor.
   Önceden kota boş kalıyordu, yani alternatif "daha iyi aday" değil,
   "hiç sonuç" idi. Atlananların en yükseği `CMNPD31536` (tahmin 7.86)
   — yani kütüphanenin **en yüksek skorlu molekülü** yerleştirilemiyor;
   bu bilgi artık kullanıcıya ulaşıyor.

2. ~~**`BBB_MIN_KEEP = 300` girdi boyutuna göre ölçeklenmeli.**~~
   **KAPANDI (10 Aralık 2026).**
   Sabit, bir **hedef** gibi kullanılıyordu ve kapıyı tamamen iptal
   ediyordu. Ölçülen hali:

   `girdi 200 → kural 139 → ML BBB 105 → tamamlama 200`

   Yani geçiş **%100** oluyor, ROC-AUC 0.9125'lik modelin işi tamamen
   çöpe gidiyordu. Nihai 7 öncü adayın 2'si kuralın elediği moleküllerdi.

   **Çözümün mantığı.** Tamamlamanın gerçek amacı AŞAMA 3'ü boş CSV'den
   korumak. Aşağı akışta gerçekten gereken sayı `TOP_N_MIN`
   (yerleştirilecek en az aday) — AŞAMA 3 modelini **ChEMBL ile** eğitir,
   bu moleküllerle değil, yani hayatta kalan sayısı model kalitesini hiç
   etkilemez. Bu yüzden `BBB_MIN_KEEP` artık bir **tavan**, hedef değil:

   | durum | davranış |
   |---|---|
   | kapıdan ≥ `TOP_N_MIN` geçti | tamamlama **hiç çalışmaz**, kapının kararı korunur |
   | çok az geçti | yalnızca o eşiğe kadar tamamlanır, eklenenler `tamamlama` etiketi taşır |
   | yedek havuz yetmez | olanı ekler, hata vermez |

   Böylece büyük girdide kapı gerçekten eler (tarama), küçük girdide
   kullanıcının molekülü atılmaz ama "geçti" diye de etiketlenmez
   (kontrol). Sabit hiç ölçeklenmiyor — **gerek kalmadı**, davranış
   zaten girdi boyutuna göre kendini ayarlıyor.

   `tamamlama_plani()` saf fonksiyonunda, 13 denetimle sabitlendi.

   **ÖLÇÜLEN SONUÇ (200 bileşik, aynı girdi):**

   | | önce | sonra |
   |---|---|---|
   | ADMET kapısından geçen | 200 / 200 (**%100**) | **105 / 200 (%52.5)** |
   | `tamamlama` ile eklenen | 95 | **0** |
   | 3B konformeri üretilemeyen | 11 | **0** |

   Son satır beklenmedik bir yan fayda ve kaydedilmeye değer:
   tamamlamanın içeri çektiği moleküller tam da konformeri üretilemeyen
   büyük/esnek olanlardı. Kapının kararına saygı gösterilince 3B
   başarısızlığı kendiliğinden sıfırlandı. Yani bu kusur, madde 1'deki
   3B körlüğünü de besliyordu.

   Tamamlama çalışmadığında da kullanıcıya söyleniyor — sessiz kalmak
   yanlış olurdu:
   `tamamlama (esik 20) : CALISMADI -- kapidan 105 molekul gecti, kapinin karari korundu`
   Özet JSON'a `tamamlama_esigi`, `n_filtreden_gecen`, `n_tamamlama`
   yazılıyor.

3. ~~**Yerleştirmede "hepsini yerleştir" eşiği.**~~ **KAPANDI (10 Aralık 2026).**
   `TOP_N_MIN = 20` yüzünden 50 ligand getiren kullanıcı yalnızca 20 sonuç
   alıyordu: 30 ligandı "üst dilime girmedi" diye hiç yerleştirilmiyordu.
   Kendi ligandlarını kontrol eden araştırmacı için bu yanlış — orada
   eleme değil **kontrol** isteniyor.

   Düzeltme: `aday_sayisi_belirle()` (saf fonksiyon) ve iki kip.
   Karar **yerleştirilebilir havuza** göre verilir (3B'si olmayan molekül
   zaten yerleştirilemez), bu yüzden 3B gözetiminden sonra gelir.

   | kip | koşul | davranış |
   |---|---|---|
   | `kontrol` | havuz ≤ `HEPSINI_YERLESTIR_SINIRI` (50) | **hepsi** yerleştirilir |
   | `tarama` | havuz > sınır | `TOP_FRACTION`/`TOP_N_MIN`/`TOP_N_MAX` ile üst dilim |
   | `elle` | `--top-n` verildi | kullanıcının sayısı kazanır |
   | `smoke` | `--smoke` | duman testi sayısı |

   Sınır 50, ölçülen maliyete dayanıyor: `YERLESTIRME_SANIYE_PER_LIGAND
   = 87.5` (10 Aralık 2026, i7-5500U / 4 çekirdek, WSL1, exhaustiveness 16,
   4 paralel iş; 12 ligand 17.5 dakika). 50 ligand ≈ 73 dakika, yani
   sınırın altında hepsini yerleştirmek fazlasıyla mümkün. **Donanım
   değişirse bu iki sabiti birlikte güncelle.**

   **20 Aralık 2026 güncellemesi:** bu sabit artık yalnızca YEDEK. Süre
   tahmini önce `src/hiz_kaydi.py` içindeki, bu makinede ölçülmüş değere
   bakıyor (bkz. §2.31); sabit, hiç ölçüm yokken kullanılıyor ve ekranda
   başka bir makineye ait olduğu yazıyor.

   AŞAMA 3 artık kipi ve süre tahminini ekrana basıyor, örneğin:
   `KIP : TARAMA -- 200 molekulun en iyi 20 tanesi, ~29 dk (88 s/ligand, bu makinede olculdu)`
   Kip ve havuz özet JSON'a da yazılıyor (`secim_kipi`,
   `yerlestirilebilir_havuz`, `hepsini_yerlestir_siniri`).

4. ~~**`consensus_z` küçük N'de "hesaplanamaz" yazmalı.**~~
   **KAPANDI** (11 Aralık 2026) — bkz. kusur 12.
   **Buradaki tarif eskimişti:** "şu an 0.000 gösteriyor" yazıyordu, ama
   ölçünce öyle değildi. Aşama 6'ya sonradan eklenen `n_ok < 3` koruması
   davranışı değiştirmiş: 0.000 yazmak yerine **çöküyordu**, hem de
   "Onceki asamalarin ciktilarini kontrol et" diyen bir mesajla. Yani tek
   ligandla koşan biri, aşamanın çöktüğünü ve kendi kurulumunun bozuk
   olduğunu sanıyordu.

5. ~~**Hedefe bağlı önbellek alanlar arasında paylaşılmalı.**~~
   **KAPANDI** (10 Aralık 2026) — bkz. kusur 11, `src/onbellek.py`.
   Buradaki "symlink/hardlink tehlikeli" uyarısı doğruydu ve çözüm o yolu
   hiç kullanmadı: önbellek atomik olarak bir kez yazılıyor, geri alma
   kopyalama ile yapılıyor.

   ARTAKALANLAR:
   * ~~Eski önbellek girdileri kendiliğinden silinmiyor.~~ **KAPANDI**
     (11 Aralık 2026) — 8 numaralı işle birlikte, bkz. kusur 14.
   * ~~Kullanıcının KENDİ kütüphanesinden türeyen pahalı iş hâlâ
     paylaşılmıyor.~~ **KAPANDI** (11 Aralık 2026) — bkz. kusur 13.
     `konformer` grubu eklendi. "Girdi dosyasının içerik özeti" fikri
     **ölçülünce yanlış çıktı** ve (kimlik, SMILES) kümesinin özetiyle
     değiştirildi; sebebi kusur 13'te. Varsayılan paylaşımsız: girdisi
     kullanıcının kütüphanesi.
   * `chemprop` bu makinedeki venv'de kurulu olmadığı için "eğitim
     atlandı" yolu canlı denenemedi; birim testleriyle kapsanıyor.

6. **Bütçe payı yeniden hesaplanmıyor.** Koşan bir istek, sonradan gelen
   kullanıcılar yüzünden payını geri vermiyor; yeni gelen de önündekinin
   payından faydalanamıyor. Tahmin edilebilirlik için böyle bırakıldı.
   Daha adil bir düzen, AŞAMA 4 başlarken bütçeyi yeniden okumayı
   gerektirir (aşama sınırı içinde yapılabilir, aşama ortasında değil).

7. **Tam kipte açlık (starvation) mümkün.** Sunucu hiç boşalmazsa Tam
   kipli istek hiç başlamaz. Bilinçli tercih: alternatifi, Tam kipin
   başkalarının yerleştirmesinden çalması olurdu. Ekranda açıkça yazıyor
   ve DURDUR her an çalışıyor. Bir üst sınır (ör. "20 dakikadır bekleyen
   Tam istek öne alınır") eklenebilir, ama o zaman bekleyenlerin süresi
   tahmin edilemez hale gelir.

8. ~~**Eski alanlar hiç silinmiyor.**~~ **KAPANDI** (11 Aralık 2026) —
   bkz. kusur 14, `app/temizlik.py`.
   **"Kullanıcıya nasıl haber verilir" sorusunun cevabı: verilemez** —
   hesap yok, e-posta yok. Bu yüzden silme otomatik DEĞİL: betik
   varsayılan olarak yalnızca rapor verir, silmek için `--uygula` gerekir.
   Karar operatörde; araç ona neyin ne kadar yer kapladığını ve ne kadar
   eski olduğunu söylüyor.

   ARTAKALAN: temizliği düzenli çağıran bir zamanlayıcı yok (cron /
   systemd timer operatörün işi). Bilinçli: kendiliğinden silen bir
   varsayılan, bu araçta yedeği olmayan veriyi siler.

### 2.33 DEVAM KODU SUNUCUSU: YAZILDI VE YERELDE KOŞTU (21 Aralık 2026)

`DUZELTILECEKLER.md` A41'in 1. maddesi. Arat "A41'i başlat, D1 ve R2 açık"
dedi ve **R2 için harcama uyarısı ayarını bulamadığını** söyledi.

**Ne işe yarıyor.** Colab oturumu kapanınca saatler süren taramanın çıktıları
siliniyordu. Artık paket parça parça bir sunucuya bırakılıyor; kullanıcı
karşılığında bir **devam kodu** alıyor ve yeni bir oturumda kodu girince
paket geri inip tarama kaldığı aşamadan sürüyor. **Hesap yok:** kimlik
devam kodundan ibaret, e-posta/IP/tarayıcı bilgisi saklanmıyor.

Yazılanlar: `sunucu/src/index.js` (Cloudflare Worker),
`sunucu/semalar/001_kurulum.sql` (D1 şeması), `src/sunucu_istemci.py`
(Python istemcisi), `sunucu/README.md` (Arat'ın dağıtım adımları),
`tests/test_sunucu.py`.

**FATURAYI SIFIRDA TUTMAK BU KODUN İŞİ.** Ölçülen gerçek: Worker ve D1'de
ücretsiz sınır aşılınca istekler hata verir, fatura oluşmaz. **R2 böyle
değil — aylık kullanıma göre faturalanır, aşım engellenmez.** Arat panelde
harcama uyarısı bulamadığı için Cloudflare tarafında güveneceğimiz hiçbir
ayar yok. Beş fren, hepsi sunucu tarafında ve hiçbiri istemciye güvenmiyor:
`TOPLAM_TAVAN` 8 GiB (ücretsiz 10 GB'ın altı), `OTURUM_TAVANI` 150 MB,
`PARCA_TAVANI` 90 MB (Worker'ın 100 MB istek sınırının altı), `SAKLAMA_GUN`
7, ve bildirilen boyutun **bağlayıcı** olması (istemci "10 MB" deyip 100 MB
yükleyemez). Beşi de ayrı ayrı sınanıyor.

**Üç karar, sebebiyle.**
1. *Sunucu özet doğrulaması yapmıyor.* 90 MB'ı Worker'da özetlemek 10 ms
   işlemci bütçesini kat kat aşar. Özet saklanıyor, **indiren istemci**
   doğruluyor; tutmazsa dosya diske yazılmıyor.
2. *Silmede önce R2, sonra D1.* Ters sırada R2 silme yarıda kalsa dosyalar
   **sahipsiz** kalırdı: hiçbir kayıt göstermediği için bir daha silinemez,
   ama faturalanmaya devam ederlerdi.
3. *İki ayrı sır.* Devam kodu (12 hane, okuma) ve yazma anahtarı (32 hane,
   ekranda hiç görünmez, yazma + silme). Tek sır olsaydı kodunu paylaşan
   kullanıcı silme yetkisini de vermiş olurdu.

**YERELDE GERÇEKTEN KOŞTU.** `wrangler dev --local` D1'i ve R2'yi
bilgisayarda taklit ediyor (hesap gerekmez, fatura oluşmaz). Gerçek bir EGFR
devam paketi (4,8 MB, 159 dosya) yüklenip indirildi: **4814987 bayt gitti,
4814987 bayt geldi, SHA-256 birebir aynı** (`054ee042…`), zip sağlam.
Ardından paket yeni bir çalışma alanında açıldı ve **2-7 aşamalarından devam
edilebildiği** doğrulandı — zincirin asıl amacı kod almak değil, taramayı
sürdürebilmek. Süit 85 denetim; sunucu kapalıyken 54 denetim koşuyor ve
canlı bölümün **ölçülmediğini açıkça yazıyor**.

**KENDİ KODUMDA İKİ KUSUR.** *Kusur 39:* `tests/test_hiz_kaydi.py` sayacı
`"64 gecti, 0 kaldi"` yazıyordu, koşucunun deseni `"GECEN: n   KALAN: m"`
bekliyor — süit GEÇTİ görünüyordu ama **64 denetim toplama hiç girmiyordu**.
Bu tuzak §2.4'te 10 Aralık'ta yaşanmış ve yazılmıştı; yine düşüldü.
*Kusur 40:* `parcala`'nın varsayılan parça boyutu fonksiyon tanımında
donuyordu, yani `PARCA_BOYUTU`'nu değiştirmek hiçbir şeyi değiştirmiyordu
ve hata da vermiyordu; kendi testim yakaladı.

**AÇIK KALAN — gizlenmiyor:** Cloudflare'da **hiç koşmadı** (dağıtım Arat'ın
`wrangler login`'ini istiyor); gizlilik metni yazılmadı ve Arat onaylamadan
yayına alınmaz; arayüze bağlanmadı (şu an yalnızca komut satırı); devam kodu
tahminine karşı oran sınırı yok; sayaç kayması için düzeltme ucu yok;
cron'un ücretsiz planda koştuğu doğrulanmadı (bu yüzden silme yalnızca
cron'a bırakılmadı, her istekte de temizlik turu atılıyor).

**Ortam notu:** Node.js 26.15.1 ve npm 11.21.3 bu makinede **zaten kurulu**,
yalnızca PATH'te değil (`C:\Program Files\nodejs`). `npm install` iki
paketin (`esbuild`, `workerd`) kurulum betiğini engelliyor; onlar olmadan
yerel sunucu açılmıyor (`npm install-scripts approve <paket>`).

**Süit:** 27 süit, **2286 denetim**, hepsi geçiyor.

#### Arayüze bağlandı (aynı gün)

Devam kodu komut satırında kalsaydı normal kullanıcı bu özelliğe hiç
erişemezdi. "Sonuçlar" sekmesine **Devam kodu** bölümü eklendi: paketi
sunucuya bırakıp kod alma, kodla geri yükleme (indirme ve açma **tek
düğmede** — indirilen zip'i kullanıcıya verip "şimdi bunu yükle" demek
kaybolmaya açık iki adımlı bir yol olurdu) ve paketini silme.

**Rıza açıkça yazıyor.** Buradan giden şey kullanıcının **molekülleri**;
hata bildirimi ya da anonim ölçümle aynı kefeye konmaz. Bu yüzden ne
gönderildiği düğmeden **önce** ekranda yazıyor, yükleme **kendiliğinden
asla** olmuyor ve "istemiyorsan bu bölümü hiç kullanma, aynı zip'i kendi
bilgisayarına indirebilirsin" deniyor. Yazma anahtarı (silme yetkisi
taşıyor) ekranda hiç gösterilmiyor, alanın kendi dizininde duruyor ve
pakete girmiyor — üçü de sınanıyor.

**Üç hal ayrı ayrı yazılıyor:** uzak saklama kapalı (ONKO_SUNUCU yok) /
tanımlı ama ulaşılamıyor / açık ve doluluğu şu kadar. Üçünü tek cümleye
sıkıştırmak "dolu" ile "hiç kurulmamış" halini aynı gösterirdi.

**ARAYÜZ GERÇEKTEN AÇILIP BAKILDI** — 21 numaralı kusurun dersi tam olarak
buydu: testler geçerken arayüz bozuk olabilir. Yerel Worker'a karşı
tarayıcıda ölçülenler: bölüm doğru çizildi ve sunucu durumu gerçekten
okundu; boş bir alanda düğme dürüstçe "paketlenecek sonuç yok" dedi;
gerçek EGFR sonuçları olan alanda **DEVAM KODUN: 6H0E-Z4SG-3AJB** çıktı;
kod kutusuna **küçük harfle ve tireli** yazılınca paket indi ve
"159 dosya (21.2 MB), hedef: egfr, şu aşamalardan devam edebilirsin:
2, 3, 4, 5, 6, 7" yazdı; silme çalıştı ve eski kod satırı ekrandan
kayboldu; Worker durdurulunca "tanımlı ama şu an ulaşılamıyor", ONKO_SUNUCU
hiç verilmeyince "uzak saklama bu kurulumda kapalı" göründü ve düğmeye
basmak çökertmedi.

Kutu `demo.load` **ve** alan değiştirme zincirlerine girdi. Girmeseydi ilk
değeri modül import'unda, yani hiçbir kullanıcı yokken üretilir ve
sunucunun kökünü gösterirdi — kullanıcı **başkasının devam kodunu** kendi
kodu sanardı. Bu tam olarak 21 numaralı kusurdu.

**Yol boyu görülen, kusur sayılmayan bir şey:** paket açarken bir kez
`MemoryError` alındı. Yalıtılmış olarak yeniden denendiğinde aynı zip
sorunsuz okundu (160 üye, 21,2 MB); o anda arayüz + Worker + workerd
birlikte koşuyordu. Okuma zaten 1 MB'lık parçalar hâlinde yapılıyor, yani
kodda düzeltilecek bir şey bulunamadı. Kayda geçiyor.

#### Gizlilik metni (aynı gün) — A41/8-c kapandı

`GIZLILIK.md` yazıldı ve Arat onayladı. Kararlar: saklama **7 gün**, hesap
yok, saklanan şey kullanıcının molekülleri + sonuçları, iletişim **GitHub
issue**.

**Kişisel e-posta bilerek yayınlanmadı.** Depo herkese açık; bir kişinin
e-posta adresini gizlilik metnine koymak, o kişi adına kalıcı bir gizlilik
kararı vermektir ve bir gizlilik metninin içinde varsayılan olarak
alınacak karar değildir. Metin bunun sebebini de yazıyor.

**Kötü haberler gizlenmedi.** Metin şunları açıkça söylüyor: paketler
şifrelenmiş değil ve sunucuyu işleten kişi teknik olarak içeriğe
erişebilir; dosyalar üçüncü bir şirkette (Cloudflare) durur ve hangi
ülkede olduğu garanti edilemez; kodu bilen herkes paketi indirebilir;
hasta verisi ve patent öncesi yapılarla kullanılmamalı; kod kaybolursa
kurtarma yoktur. Her biri ayrı ayrı sınanıyor — bir gizlilik metni yalnızca
iyi haberleri sayıyorsa o bir reklamdır.

**Metin koda bağlandı.** Bir gizlilik metninin en kötü hâli YANLIŞ
olanıdır: "7 gün saklanır" deyip 30 gün saklamak, hiç metin yazmamaktan
kötüdür, çünkü okuyan bakıp güvenir. Bu yüzden `tests/test_sunucu.py` her
koşumda metindeki sayıların `SAKLAMA_GUN` ve `OTURUM_TAVANI` ile aynı
olduğunu denetliyor. Denetim **yazıldığı gün bir tutarsızlık yakaladı:**
metin "150 MB" diyordu, sabit ise 150 MiB (= 157,3 MB) idi. Sabit ondalık
MB'ye çevrildi — metni sayıya uydurmak yerine sayıyı metne uydurdum, çünkü
kullanıcıya söylenen şey tam olarak doğru olmalı.

Arayüz ve sunucu da kendi koşullarını bildiriyor: "Devam kodu" bölümünde
saklama süresi, şifrelenmediği ve hasta verisi uyarısı doğrudan yazıyor ve
metne bağlanıyor; `/v1/durum` ucu makine okunur bir `gizlilik` alanı
döndürüyor (`sifreli: false` dahil), yani yalnızca uca bakan biri de ne
olacağını görebiliyor.

**Yol boyu bulunan test kusuru (kendi kodumda):** metin ~75 sütunda
sarıldığı için aranan ifade satır sonundan bölünüyordu
("şifrelenmiş\ndeğil") ve denetim boşuna kaldı — metin doğruydu, arama
yanlıştı. Arama artık boşlukları tekilleştirerek yapılıyor.

`wrangler login` Arat tarafından yapıldı (21 Aralık); `whoami` ile
doğrulandı, `d1` ve `workers_scripts` yazma yetkisi var. **Dağıtım yine de
YAPILMADI:** dağıtım Arat'ın hesabında herkese açık bir adres ve
faturalanabilir bir R2 kovası oluşturur, o yüzden ayrıca soruldu.

#### DAĞITILDI — Cloudflare'da canlı (aynı gün)

Arat `wrangler login`'i yaptı ve dağıtıma onay verdi. D1 veritabanı ve R2
kovası Arat tarafından önceden oluşturulmuştu; tablolar kuruldu (Amsterdam
bölgesi) ve Worker dağıtıldı.

**Adres:** `https://onkosilico-devam.onkosilico.workers.dev` — gömülü
(`VARSAYILAN_SUNUCU`), yani özellik **her kullanıcıda açık geliyor.**

Önce gömülmemişti: `workers.dev` alt alan adı hesabın kullanıcı adından
türüyordu, yani kişisel bilgi taşıyordu ve herkese açık bir depoya
konamazdı. Arat 21 Aralık'ta alt alan adını Cloudflare panelinden
`onkosilico` yaptı (bu, hesabın tamamına ait bir ayardır, tek bir Worker'a
değil; Cloudflare'ın belgeleri kaç kez değiştirilebildiğini ve geri alınıp
alınamayacağını **söylemiyor**). Yeni adres DNS'e ~45 saniyede yayıldı.
Adres artık yalnızca projenin adını taşıdığı için gömülebildi; süit adreste
kişisel bilgi olmadığını her koşumda denetliyor.

**Gömülü olması veri gönderildiği anlamına gelmez:** kullanıcı düğmeye
basmadan tek bayt çıkmaz. `ONKO_SUNUCU="kapali"` uzak saklamayı tamamen
kapatır; `ONKO_SUNUCU=<adres>` kendi sunucusunu kullandırır.

**Bunun Arat'a maliyeti:** özellik artık herkese açık olduğu için
kullanıcıların paketleri Arat'ın R2 kovasına gidiyor. Frenler: toplam 8 GB
tavan (dolunca yeni paket alınmıyor), paket başına 150 MB, 7 gün sonra
kendiliğinden silme. R2 aşımı engellemiyor, faturalandırıyor — yani bu
frenler tek koruma.

**CANLI ÖLÇÜM:** süit gerçek sunucuya karşı koştu, **158 denetim, hepsi
geçti.** Gerçek 4,8 MB'lık EGFR devam paketi gerçek R2'ye yüklendi, devam
koduyla indirildi, **baytlar birebir aynı** çıktı, yeni bir çalışma alanında
açıldı ve 2-7 aşamalarından devam edilebildi. Frenlerin hepsi canlıda da
çalışıyor.

#### Kusur 41 — canlıda HER istek 403 dönüyordu, yerelde hiç görünmemişti

İlk canlı koşumda süit canlı bölümü **atladı**. Sebep: Cloudflare, Python'un
varsayılan kimliğini (`Python-urllib/3.x`) bot sayıp **403 Forbidden**
döndürüyor. `curl` geçiyordu, yani sunucu sağlıklı görünüyordu; kusur
istemcinin kimliğindeydi.

**Bu düzeltilmeseydi Colab'daki hiçbir kullanıcı bu özelliği
kullanamazdı** — ve yerel `wrangler dev` taklidinde bu davranış **hiç
yok**. Yani kusuru yalnızca gerçek dağıtım gösterebilirdi. Düzeltme:
istemci her isteğe `OnkoSilico/1` kimliğini ekliyor. Kimlikte kullanıcının
adı, e-postası ya da başka kişisel bilgisi **yok** ve olmayacak.

**Daha kötüsü, süit bunu "atlandı" diye geçiştirmişti.** Adres verilmişken
sunucuya ulaşılamaması artık **başarısızlık** sayılıyor, atlama değil; ve
canlılık denetimi istemcinin kendi yolundan yapılıyor, düz `urlopen` ile
değil. Yoksa aynı kusur bir daha sessizce gizlenebilirdi.

#### Süit kendi çöpünü bırakıyordu

İlk canlı koşumdan sonra sunucuda 80 KB'lık bir deneme paketi kaldı ve her
koşumda bir tane daha bırakacaktı. Yerelde zararsız, **canlıda faturalanan
depolama**. Süit artık ürettiği her paketi siliyor ve sonunda sunucunun
başlangıç haline döndüğünü **ölçüyor**. Kalan artık operatör olarak
temizlendi; sunucu şu an 0 oturum / 0 bayt.

**Süit:** 27 süit, **2371 denetim**, hepsi geçiyor (canlı sunucuya karşı).

### 2.34 P-gp VE hERG ETİKETLERİ: A22 VE A23 KAPANDI (22 Aralık 2026)

İki soru artık soruluyor. **P-gp (ABCB1):** bir molekül kan-beyin bariyerini
geçse bile beyin damarı hücresindeki pompa onu kana geri atabilir; BBB geçişi
tek başına "beyinde kalıyor" demek değildir. **hERG (KCNH2):** kalp ritmi
toksisitesi, ilaç geliştirmede en sık eleme sebeplerinden biri ve projede
hiçbir toksisite tahmini yoktu.

Veri ChEMBL REST arayüzünden koşum anında iniyor; hedefler **ChEMBL'in
kendisinden doğrulandı** (ezberden yazılmadı): CHEMBL4302 = ABCB1
(UniProt P08183), CHEMBL240 = KCNH2 (UniProt Q12809). Kullanılan sorgu model
kartına olduğu gibi yazılıyor, yani ölçüm yeniden üretilebilir.

Modeller BBB modeliyle **aynı yoldan** eğitildi (A22'nin kendi isteği):
Morgan parmak izi + 8 tanımlayıcı, iskelet bölmesi 80/20, RandomForest.

| | P-gp | hERG | (BBB) |
|---|---|---|---|
| Molekül | 1 473 | 13 798 | 7 742 |
| Aktif / inaktif | 990 / 483 | 6 556 / 7 242 | — |
| Test ROC-AUC | 0,8846 | 0,8301 | 0,9125 |
| Dengeli doğruluk | 0,7642 | 0,7446 | 0,8221 |
| MCC | 0,5212 | 0,4927 | 0,6428 |

**ELEME DEĞİL, ETİKET.** Çıktı `passed` maskesine, `bbb_composite` skoruna ve
kapılara dokunmuyor. Bir tahmin ölçüm değildir; araştırmacı uyarıyı görür,
kararı kendi verir. Bunu koruyan denetimler var: biri bu olasılığı bir kapıya
bağlarsa süit kalır.

**EN ÖNEMLİ BULGU: bu kütüphane modellerin kimyası değil.** Eğitimden sonra
gerçek kütüphanede ölçüldü. Eğitim setinin kendi içinde en yakın komşu
Tanimoto benzerliği 0,836 (P-gp) ve 0,756 (hERG) iken, deniz doğal ürün
kütüphanesinden eğitim setine en yakın komşu **0,197**; molekullerin %90'ı
(P-gp) ve %93'ü (hERG) 0,30'un altında. Sonuç: eğitim setinde moleküllerin
%46'sı / %31'i UYARI eşiğini geçerken **kütüphanede hiçbiri geçmiyor** (en
yüksek olasılık 0,664 ve 0,589).

Yani modeller kendi kimyasında çalışıyor ama burada neredeyse her molekülde
**ekstrapolasyon** yapıyorlar. "Uyarı yok" çıktısını olduğu gibi basmak
yanıltıcı olurdu — araştırmacı bunu "risk yok" diye okur. Eşiği düşürüp yapay
uyarı üretmek de yanlış olurdu: o, sayıları istenen cevaba göre eğmek olur.
Yapılan şey **uzaklığı ölçüp her molekülün yanında söylemek.** 0,30 eşiği
uydurulmadı, ölçüldü.

**Eşik bir sözleşme, ölçüm değil.** 10 µM'nin durumu araştırıldı: tek bir
yetkili eşik yok. hERG için 10 µM en yaygın varsayılan ama 1 µM savunuluyor
ve hiçbir düzenleyici kılavuz eşiği sabitlemiyor; P-gp'de özgün Broccatelli
(2011) derlemesi ikili eşik değil **boşluk** kullanıyor (≤ 15 / ≥ 100 µM).
Hepsi model kartlarında yazılı.

**Maliyeti:** ilk koşumda P-gp ~1 dakika, hERG ~4 dakika (ChEMBL indirme +
eğitim). Sonrası önbellekten ve hedefler arasında paylaşılıyor.
`--no-admet-etiket` ile kapatılabiliyor. Model koşmazsa etiket `bakilmadi`
yazıyor — "uyarı yok" ile aynı gösterilmiyor.

**SİTEYE TAŞINDI (23 Aralık 2026).** A22'nin "kaynağı ve kapsamı sitede
yazsın" isteği karşılandı. Yol şu: aşama 2 ölçtüğü her şeyi özetine yazıyor
(`admet_etiket_kartlari`, `admet_etiket_sayilari`, `admet_etiket_acik`),
aşama 6 raporuna ve aşama 7 sitesine oradan geçiyor. **Hiçbir sayı sabit
yazılmadı** — hepsi koşumun kendi ölçümünden geliyor, çünkü kütüphane
değişirse sayılar da değişir ve sabit bir sayı sessizce yalan olur.

Tabloda her aday için `P-gp etiketi`, `hERG etiketi` ve iki `yakınlık`
kolonu var. Raporun tablosunda `*` = molekül modelin eğitim kimyasının
dışında, `?` = model bu koşumda hiç çalışmadı; ikisi de tablonun altında
tanımlı, çünkü tanımsız bir işaret işaret değildir.

Sitenin yöntem metninde üç paragraf: (1) iki etiketin **hiçbir molekülü
elemediği**, P-gp ve hERG'in ne olduğu ve kaynak (ChEMBL hedef kimlikleri,
UniProt, eğitim seti büyüklüğü, ölçülen ROC-AUC); (2) eşiğin bir
**sözleşme** olduğu ve tek bir yetkili eşik bulunmadığı; (3) **ekstrapolasyon
bulgusu** — kaç adayın eğitim kimyasının dışında kaldığı, yakınlık ortancası,
en yüksek olasılık, uyarı eşiğini geçen aday sayısı ve açık cümlesiyle:
"uyarı yok" etiketi riskin olmadığı anlamına gelmez. Model kapalıyken site
"HESAPLANMADI … bu 'uyarı çıkmadı' DEĞİL, 'bakılmadı' demektir" yazıyor ve
eşik/başarı paragrafları hiç yazılmıyor.

**Açık kalan:** bu iki etiketin bu kütüphane için pratik değeri sınırlı.
Site uzaklığı dürüstçe söylüyor ama model hâlâ yabancı bir kimyaya bakıyor;
asıl çözüm deniz doğal ürünlerini içeren bir eğitim seti.

**Süit:** 28 süit; bu işin kendi süiti `test_admet_etiket.py` **143 denetim**.

## 3. AÇIK ENGELLER

### 3.1 GitHub — ÇÖZÜLDÜ (9 Aralık 2026)
* Hesap: **Kursat1350** (Arat Ersin Çil).
* Depo: `https://github.com/Kursat1350/denizel-dogal-urun-taramasi` — artık **public**.
* **Push yapıldı.** Commit `560dc58`, **46 dosya** (45 proje dosyası +
  `.gitignore`), `1224a71..560dc58  main -> main`.
  Doğrulama: `git diff --name-status origin/main main` **boş** (uzak ağaç
  yerelle bayt-birebir aynı) ve GitHub API kök listesi 12 dosya + 4 klasör
  döndürüyor.
* **Nasıl çözüldü:** bağlantı "All repositories" olmasına rağmen private
  depoyu göremedi (bağlantının kendisinde sorun var). Kullanıcı depoyu
  **public** yaptı → okuma açıldı. Push ise API ile **değil**, yerel git ile
  yapıldı: `winget install Git.Git` (2.56.1.2) + Git Credential Manager ile
  tarayıcıdan tek seferlik GitHub girişi (kullanıcı yaptı).
  Neden API değil: 862 KB'lık 45 dosyanın içeriğini modelin yeniden yazması
  sessiz bozulma riski taşıyordu; git bayt-birebir gönderir.
* **Commit kimliği:** `Kursat1350 <359319406+Kursat1350@users.noreply.github.com>`
  — depo public olduğu için gerçek e-posta adresi bilerek kullanılmadı.
* `core.autocrlf=false` (depo yereli) — satır sonları olduğu gibi gitti.
* **Kalan kusur:** `plugin:github:github` bağlantısı hâlâ bağlanamıyor
  ("Authorization header is badly formatted"). Artık push'u engellemiyor,
  ama Claude'un GitHub araçlarının bir kısmı bu yüzden kullanılamıyor.
* **Tarihsel kayıt (artık geçerli değil):** depo private'ken bağlantı
  `404 Not Found`, `create_repository` ise `403 Resource not accessible by
  integration` veriyordu. "All repositories" ayarı yapılmış olmasına rağmen
  düzelmedi; bu yüzden depo public'e çevrildi.

### 3.1b Yerel git/bash durumu (9 Aralık 2026)
* `git`: **kurulu** → `C:\Program Files\Git\cmd\git.exe` (2.56.1.2).
* `bash`: **kurulu** (Git Bash ile geldi) →
  `C:\Program Files\Git\bin\bash.exe` (GNU bash 5.3.20, Cygwin).
  Bu, "bu makinede bash yok" engelini kaldırdı.
* `gh` (GitHub CLI): hâlâ kurulu **değil**; gerekmedi.
* Depo `C:\Users\Arat\Documents\denizel-tarama` içinde başlatıldı; `origin`
  GitHub deposuna bakıyor, `main` izleniyor. Kimlik Windows Credential
  Manager'da saklandı → sonraki push'larda tarayıcı açılmaz.

### 3.1c SATIR SONU TUZAĞI — DOSYA YAZARKEN BUNA DİKKAT

Depo **karışık satır sonu** kullanıyor ve `core.autocrlf=false` olduğu için
git ne yazılmışsa onu saklıyor. Ölçülen hali (10 Aralık 2026):

| dosya | satır sonu |
|---|---|
| `src/config.py`, `src/00_setup.py`, `DUZELTMELER.md`, `notebooks/KENDI_MOLEKULUNU_DENE.ipynb` | **CRLF** |
| geri kalan 51 metin dosyası (`src/07_yayinla.py`, `DEVAM.md`, `tests/*` ...) | **LF** |

**Bu tablo 11 Aralık 2026'da DÜZELTİLDİ.** Önceki hali yalnızca
`src/config.py`'yi CRLF sayıyordu; `tests/satir_sonu_denetimi.py`'yi yazıp
`git ls-files`'ın tamamını ölçtüğümde üç dosya daha çıktı. Yani buradaki
"config.py dışında her şey LF" varsayımı **yanlıştı** ve her commit'te
elle doğrulanırken fark edilmemişti. Artık denetim süitin içinde koşuyor
(`CRLF_BEKLENEN` listesi) — bir dosyanın biçimi değişirse test kalır.

Python'un `pathlib.Path.write_text()` çağrısı Windows'ta satır sonlarını
sessizce CRLF'e çevirir. Bu yüzden LF olan bir dosyayı `write_text` ile
kaydedince **dosyanın her satırı değişmiş** görünür. Bu oturumda tam olarak
bu oldu: ilk commit 2840 ekleme / 1697 silme gösteriyordu; düzeltildikten
sonra gerçek boyut **1163 ekleme / 20 silme** çıktı. Diff okunamaz hale
geliyor ve gerçekte ne değiştiği gizleniyor. Ters yönü de aynı derecede
kötü: toptan LF'e çevirmek `config.py`'yi bozdu (17 satırlık değişiklik
1289 satır gibi göründü).

**Kural: dosyayı yazmadan önce mevcut satır sonunu ÖLÇ, sonra aynısıyla yaz.**

    CR, LF = 13, 10
    b = p.read_bytes()
    crlf_mi = b.count(bytes([CR, LF])) > 0        # dosya hangi bicimde?
    # ... degisiklikleri yap ...
    yeni = metin.encode("utf-8")
    if crlf_mi:
        yeni = yeni.replace(bytes([CR, LF]), bytes([LF])) \
                   .replace(bytes([LF]), bytes([CR, LF]))
    p.write_bytes(yeni)                            # IKILI kip: ceviri yok

Sayımı **Python ile** yap (`b.count(bytes([13, 10]))`); Git Bash'te
`grep` ile CR aramak bu oturumda güvenilmez sonuç verdi (dosya saf LF
olduğu halde eski sayıyı bildirdi).

Aynı tuzağın ikinci yüzü: bir belgeye ters bölülü kaçış dizilerini
(`CR`/`LF` gösterimlerini) kabuk üzerinden yazmaya çalışmak, kaçış
katmanları çöktüğü için metnin içine GERÇEK satır sonu koyabilir. Böyle
bir metni yazacaksan önce birebir (`<<'EOF'`) bir dosyaya yaz, sonra
oradan oku.

### 3.2 Push edilen dosyalar — TAMAM
Tek commit (`560dc58`) ile 46 dosya gitti: `.gitignore` + 8 kök belge +
`src/` (12) + `app/` (5) + `tests/` (14) + `notebooks/` (2) + başlatıcılar.

**Depoya GİRMEYENLER** (`.gitignore` yazıldı ve çalıştığı doğrulandı —
`git status --ignored` bunları dışarıda gösteriyor):
```
input/            # CMNPD verisi — 11.6 MB, yeniden dağıtım koşulları belirsiz
egfr/ vegfr2/ ... # hedef çıktı klasörleri
__pycache__/ .venv/ tests/_son_kosu/ *.zip
```

---

## 4. SIRADAKİ İŞLER (17 Aralık 2026 itibarıyla)

9 Aralık'ta yazılan altı maddenin **dördü bitti.** Bitenleri silmiyorum ama
kısaltıyorum; ayrıntıları 2.9–2.14 bölümlerinde.

1. ~~GitHub deposuna push.~~ **BİTTİ** (9 Aralık, bkz. 3.1)
2. ~~Tam koşum.~~ **BİTTİ** — beş hedef baştan sona koştu (2.9, 2.10)
3. ~~Sonuç sitesini yayına al.~~ **BİTTİ** — depo public, Pages açık (2.14)
4. ~~Ücretsiz alan adı bağla.~~ **BİTTİ** — <https://onkosilico.me> canlı

### Gerçekten açık kalanlar

1. **Enforce HTTPS** henüz açılamadı. GitHub `"The certificate has not
   finished being issued"` diyor; kendi belgesine göre 24 saati bulabilir.
   `https://onkosilico.me` zaten çalışıyor (200), yalnızca `http://`
   adresinden zorla yönlendirme kapalı. Settings → Pages → Enforce HTTPS.
2. **Depo adı hâlâ `denizel-dogal-urun-taramasi`** — proje OnkoSilico
   oldu, depo adı olmadı. Kullanıcıya soruldu, yanıt gelmedi; **kendiliğinden
   değiştirilmeyecek.** Değişirse güncellenecek yerler: `README.md`'deki
   rozet adresi ve bu belgedeki iki adres. GitHub eski adresi yönlendirir
   ama Colab'ın `github/` yükleyicisi yönlendirmeyi izlemeyebilir.
3. **Sadeleştirme önerisi (kullanıcı sordu, yanıt bekliyor).** Üç Colab
   başlatıcısı (`COLAB_BASLAT.py`, `KUR_VE_CALISTIR.py`,
   `ARAYUZ_BASLAT.py`) tek dosyada birleştirilip "kurulum mu / tarama mı /
   arayüz mü?" diye sorabilir. Ayrıca aşama 7 doğrudan `docs/<hedef>/`
   içine yazarsa `<hedef>/site/` taslak klasörü tamamen kalkar. Kullanıcı
   bu üç başlatıcıyı ve iki site klasörünü haklı olarak kafa karıştırıcı
   buldu — **tek arayüz ve tek site olduğu hâlde üç ayrı şey gibi
   görünüyor.**
4. **İsteğe bağlı: Hugging Face Spaces.** Ziyaretçinin kendi molekülünü
   sunucuda denemesi için. `app/Dockerfile` hazır (port 7860, `--acik`).
   Ücretsiz katmanda GPU yok (GNINA çalışmaz), tek molekül 1–3 dk, 48
   saatte uyur, ziyaretçinin girdiği SMILES sunucu günlüğüne düşer —
   sayfada yazmak gerekir. Tüm kütüphane taraması orada koşamaz. Şu anda
   bu işi `KENDI_MOLEKULUNU_DENE.ipynb` ziyaretçinin kendi Colab kotasında
   yapıyor ve bizim sunucumuz yok; bu daha iyi bir çözüm.
5. **İsteğe bağlı: GNINA için GPU.** Öğrenci paketindeki Azure kredisiyle
   kısa süreli GPU makinesi. Zorunlu değil; beş hedefin hepsi GNINA'sız
   koştu ve konsensüs skoru GNINA bileşenleri olmadan kuruldu.

---

## 5. ORTAM BİLGİLERİ

* **Python:** `C:\Users\Arat\AppData\Local\Python\pythoncore-3.14-64\python.exe`
  (3.14.3). 9 Aralık 2026'da `importlib.util.find_spec` ile tek tek ölçüldü:
  * Kurulu: **rdkit, pandas, scikit-learn, scipy, tqdm, joblib**.
  * Kurulu **değil**: `chembl_webresource_client`, `meeko`, `gemmi`,
    `pdb2pqr`, `requests`, `chemprop`, `openbabel`, `plip`, `vina`, `gnina`.
  * **Düzeltme:** bu belgenin önceki sürümü meeko/gemmi/pdb2pqr'yi "kurulu"
    diye yazıyordu; **değiller**. Makinedeki ikinci yorumlayıcıda
    (`...\Programs\Python\Python314\python.exe`) da yok — orada rdkit bile
    yok, yani proje için o yorumlayıcı kullanılamaz.
  * Bunlar bugün hiçbir şeyi engellemiyor: meeko/gemmi/pdb2pqr yalnızca
    AŞAMA 4'ün yapı hazırlığında gerekiyor, AŞAMA 4 Windows'ta zaten
    koşmuyor (Vina binary'si yok). Kod `requests` kullanmıyor; ChEMBL kimlik
    doğrulaması stdlib `urllib` ile yapılıyor.
* **Kabuk:** Windows PowerShell 5.1. `&&` ve `||` yok (`;` + `if ($?)`
  kullan). `bash` artık VAR (Git Bash, bkz. 3.1b).

### 5.1 WSL / Ubuntu — ASIL KOŞUM ORTAMI (9 Aralık 2026)
* **Ubuntu 26.04.1 LTS**, ama **WSL sürüm 1** olarak koşuyor
  (çekirdek `4.4.0-19041-Microsoft`). Sebep: `wsl --status` → *"The WSL 2
  kernel file is not found"* ve `VirtualizationFirmwareEnabled: False`
  (BIOS'ta VT-x açılmamış).
* **WSL2'ye GEREK YOK.** WSL1'de `fork` var (Windows'ta olmayan ve kodun
  takıldığı şey) ve Vina'nın Linux binary'si sorunsuz koşuyor. WSL1 ayrıca
  `/mnt/c` erişiminde WSL2'den hızlı — proje zaten C:'de. BIOS'la uğraşmaya
  gerek kalmadı.
* **Python ortamı:** `~/venv` (Python 3.14.4). `sudo` şifre istediği ve
  `ensurepip` bulunmadığı için şifresiz kuruldu:
  `python3 -m venv --without-pip ~/venv` + `get-pip.py`.
  Kurulu: rdkit 2026.9.3, pandas, numpy, scipy, scikit-learn, matplotlib,
  tqdm, joblib, chembl_webresource_client, meeko 0.8.0, gemmi 0.7.5,
  pdb2pqr 3.8.0, propka 3.5.1, openbabel-wheel 3.1.1.23.
  Kurulu DEĞİL: chemprop/torch (gerekmiyor — AŞAMA 3'ün
  `rf_morgan_fallback` yedeği var), plip, prolif, MDAnalysis.
* **Vina:** `<proje kökü>/bin/vina` (1.2.5 linux_x86_64, 4.09 MB).
  `.gitignore` `bin/` dışlıyor, depoya girmiyor.
* **KOŞUM KOMUTU — iki şey zorunlu:**
  ```bash
  export PATH="$HOME/venv/bin:$PATH"     # yoksa pdb2pqr/meeko/obabel BULUNAMAZ
  export GBM_ROOT=/mnt/c/Users/Arat/Documents/denizel-tarama
  ```
  `PATH` verilmezse kod pdb2pqr'yi ve meeko betiklerini sessizce atlayıp
  `obabel` yedeğine düşer ve `FileNotFoundError: 'obabel' bulunamadi` verir.
* **TUZAK — WSL'i kabuktan çağırırken:** `wsl.exe -d Ubuntu -- bash -lc '...'`
  biçiminde çağrılarda dış kabuk, **tek tırnak içinde bile** `$HOME`, `$PATH`,
  `$p` gibi değişkenleri Windows tarafındaki değerleriyle değiştiriyor
  (Windows PATH'indeki `(x86)` yüzünden sözdizimi hatası alınır) ve döngü
  değişkenleri boş gelir. **Çözüm:** komutları bir `.sh` dosyasına yaz
  (`<<'EOF'` ile, tırnaklı sınırlayıcı) ve `wsl.exe -d Ubuntu -- bash <yol>`
  ile koştur. Ayrıca Git Bash `/mnt/c/...` yollarını bozar
  (`C:/Program Files/Git/mnt/c/...`) — WSL çağrılarını **PowerShell**'den yap.
* **Testler:** `python tests/hepsini_kostur.py` (tam) veya `--hizli`.
  Her süitin tam çıktısı `tests/_son_kosu/<süit>.log` dosyasına yazılır.
* **Hedef kökü:** `GBM_ROOT` ortam değişkeni proje kökünü belirler;
  `GBM_HEDEF` hedefi belirler.
* **PowerShell tuzağı:** `python -c` içine here-string ile kod geçirmek
  tırnakları bozuyor. Önemsiz olmayan yamalar için geçici bir `.py` dosyası
  yazıp `python -I <dosya>` ile koştur.

---

## 6. BU OTURUMDA YAPILAN İŞ (özet)

### Yapısal değişiklik: hedef artık parametre
EGFR'ye çakılı olan boru hattı genelleştirildi. `src/hedefler.py` (katalog +
çözümleyici), her aşamada `--hedef`, hedef başına klasör, CNS olmayan
hedefte BBB kapısının Lipinski+Veber+QED ile değişmesi. Yanlış hedefe
**sessizce** koşmaya karşı dört önlem: çalışma anında ChEMBL kimlik
doğrulaması (gen sembolü uyuşmazsa aşama durur), hedef başına klasör,
çözümleme önbelleğinde hedef imzası, her çıkarımın ekrana + özet JSON'a +
rapora yazılması.

### Düzeltilen gerçek kusurlar: 13 (o oturumda; toplam 30)

> **NOT (17 Aralık 2026):** Aşağısı 9 Aralık oturumunun özetidir ve
> öyle kalsın — o günün kaydı. Sonraki kusurlar (14–30) 2.x bölümlerinde
> ve `DUZELTMELER.md` içinde.
`DUZELTMELER.md` içinde tek tek, "ne bozuktu → ne yapıldı → nasıl
doğrulandı" biçiminde. Gerçek CMNPD verisiyle çıkan son üçü:
* **G1:** CMNPD'nin kimlik alanı `COMPOUND_ID` tanınmıyordu → 4269 molekülün
  hepsi `SDF_0`, `SDF_1`… oluyordu, hiçbir aşama hata vermiyordu.
* **G2:** SDF'nin 80 karakter sarması uzun SMILES'leri bölüyordu (159 kayıt)
  → 121 molekül boşuna eleniyordu. Düzeltmeden sonra 4085 → 4206.
* **G3:** okunamayan kayıt sessizce atlanıyordu; elenen moleküllerin
  kimlikleri hiçbir yere yazılmıyordu.

### Yeni test süitleri
* `tests/test_hedefler.py` — 80 denetim (katalog, çözümleyici, ko-kristal
  ligand/zincir seçimi, kapı değişimi, CLI).
* `tests/test_girdi_okuma.py` — 27 denetim (SDF kimlik alanları, satıra
  sarılmış SMILES, okunamayan kayıt sayımı, CSV/TSV/SMI/GZ/ZIP, dosya seçimi).

### Belgeler
`HEDEFLER.md` (yeni), `README.md`, `DUZELTMELER.md`, `YAYINLA.md`,
`ARAYUZ.md`, `WSL_KURULUM.md`, `DUMAN_TESTI.md`, `tests/README.md` güncel.

---

## 7. ÇALIŞMA TARZI TERCİHLERİ (yeni oturumda da geçerli)

* **Türkçe** yaz: kod yorumları, uyarılar, kullanıcıya dönük her metin.
* **Hiçbir sınırı gizleme.** Çalıştırılmayan bir şey için "çalışıyor" demek,
  bir sayıyı tahminle doldurmak, bir hatayı atlamak kabul edilmez. Neyin
  gerçekten koştuğunu, neyin koşmadığını ve nedenini her zaman söyle.
* Bir hatayı düzeltirken **neden bozuk olduğunu** koda yorum olarak yaz;
  aynı hatanın geri gelmesini engelleyen bir test ekle.
* Teslim: her önemli değişiklikten sonra zip'i yeniden paketle, temiz bir
  çıkarmayla doğrula, kullanıcıya gönder.
* **Kararları ve kodun ne yaptığını ATLAMADAN, ayrıntılı anlat.** Arat
  yazılımcı değil ve değişiklikleri, kendi gözünden kaçanları ve benim
  verdiğim kararları anlamak için soruyor. Projenin çekirdeği olan kısımlar
  (ADMET/Lipinski/BBB kapısı, puanlama, hedef seçimi) tek cümleye
  sıkıştırılmaz; terimler sade dille açıklanır. (18 Aralık 2026, Arat'ın
  açık talebi.)
* **Bulunan her eksik `DUZELTILECEKLER.md`'ye yazılır**, düzeltme istenmese de.
* **Arat'ı dış kullanıcı say.** Proje hiçbir zaman Arat'ın kendi kullanımı
  için olmadı; Arat ve dış kullanıcılar birebir aynı deneyimi yaşar. "Benim
  koşumlarım / operatör / kullanıcı" diye ikili tasarım yapma. (Aynı düzeltme
  §2.3'te 10 Aralık'ta da yapılmıştı; 18 Aralık'ta tekrar geldi.)
* **Her eşik ve filtre kaynaklı olsun, hiçbiri molekülü sessizce
  kaybettirmesin.**

### 2.35 İLK KOŞUMUN ÜÇ KUSURU: A31, A30, A29 KAPANDI (23 Aralık 2026)

Üçü de 18 Aralık'taki uçtan uca koşumda görülmüş, kapatılmamıştı. Ortak
yanları: **hiçbiri çökmüyordu.** Kullanıcı ya boş bir bölüm görüyor ya da
boşuna bekliyordu.

#### A31 — ligand defteri sıradan koşumda üretilmiyordu

`results/tum_ligandlar_durum.csv` yalnızca elle `python src/ligand_defteri.py`
koşturulunca oluşuyordu; `run_all.py` ve arayüzdeki "Çalıştır" tuşu onu
üretmiyordu. Yani "Her ligandın akıbeti" bölümü — projenin **temel sözünü**
("hiçbir ligand sessizce düşmez") yerine getiren tek yer — yayınlanan
sayfaların çoğunda boştu. Arat da 20 Aralık'taki Colab koşumunda görmüştü.

Defter artık AŞAMA 7'de, yoksa, kendiliğinden üretiliyor. **Neden AŞAMA 7,
neden `run_all.py` değil:** boru hattının tek girişi `run_all.py` değil —
arayüz, `BASLAT.py`, Colab defteri ve elle AŞAMA 7 koşturan kullanıcı aynı
yoldan geçmiyor. AŞAMA 7 ise siteyi kim üretirse üretsin koşuyor; defteri
oraya bağlamak beş girişten **hepsini** kapatıyor. Defter bir hesap değil,
önceki aşamaların bıraktığı eserler arasındaki küme farkı; sonradan üretmek
hiçbir sayıyı değiştirmiyor.

Var olan deftere **dokunulmuyor** (kullanıcı onu başka ayarlarla üretmiş
olabilir). Üretilemezse AŞAMA 7 **çökmüyor**: site yayınlanıyor ve sayfa
artık "üretilmemiş" demek yerine **sebebini** yazıyor.

**Bu düzeltmeyi gerçek veriyle denerken ASIL kusur çıktı — kusur 42.**
Defter gerçek EGFR eserleri üzerinde ilk kez üretilince
`DEGISMEZ BOZUK: sozlukte olmayan durum: ['islenmedi']` dedi. 16 ligand
kodun son `else` dalına düşüyordu ve o dalın yazdığı durum **sözlükte
yoktu**: açıklama sütununa "Durum eşlenemedi" yazılıyor, aşama `?` kalıyor
ve `dogrula()` değişmezi bozuk ilan ediyordu — oysa değişmez sağlamdı
(200 girdi, 200 satır). Kullanıcı, gerçek bir tutarsızlık olmadığı hâlde
"bu defter güvenilmez" uyarısı görüyordu; **sahte uyarı, gerçek uyarının da
ciddiye alınmamasına yol açar.** Tek ad iki ayrı durumu da karıştırıyordu;
ayrıldı: `aday_secildi_yerlestirilmedi` (ML seçti ama AŞAMA 4 o molekül için
hiç koşmadı) ve `islenmedi` (koşum sırası gelmeden bitti). İkisi de artık
açıklamalı ve aşaması belli; değişmez ihlali sayılmıyor ama özet bunları
uyarı olarak **bildiriyor**. Ayrıntı: `DUZELTMELER.md` kusur 42.

#### A30 — eksik molekül kütüphanesi 9 dakika sonra çökertiyordu

Kusur tarifte değil **sırada**ydı. Eksiklik AŞAMA 0'ın 6. adımında görülüp
yazılıyordu, ama o noktaya gelmeden önce paketler ve binary'ler iniyor,
sonra ChEMBL 6,5 dakika indiriliyor ve AŞAMA 1 `FileNotFoundError` ile
çöküyordu. Üstelik `ready` hesabına girmediği için AŞAMA 0 **rc=0** ile
çıkıyor, `run_all.py` bunu başarı sayıyordu.

Artık kontrol **en başta**, hiçbir indirme yapılmadan yapılıyor
(`--girdi-gerekli`) ve koşum orada duruyor. Bayrağı `run_all.py` yalnızca
ardından AŞAMA 1+ gelecekse geçiyor: "sadece kurulum yap" diye çağrılan
AŞAMA 0 (Colab'ın ilk hücresi, dosya henüz yüklenmemiş) engellenmiyor.
Mesaj da değişti — eski hâli sunucudaki `input/` klasörünü gösteriyordu, web
kullanıcısı oraya dosya koyamaz: artık "Dosya yükle" sekmesini ve depoyla
gelen hazır deneme kümelerini (10, 50, 250, 1000 molekül) söylüyor.

**Ölçüldü (WSL, gerçek koşum):** boş bir kök üzerinde AŞAMA 0 hiçbir şey
indirmeden rc=1 ile durdu; bayraksız çağrı (yalnızca kurulum niyeti)
engellenmedi.

#### A29 — "10-20 dk" diyen tuş ilk kurulumda gigabaytlarca indiriyordu

Üç parça:

1. **Ne ineceği indirmeden ÖNCE yazılıyor.** AŞAMA 0'ın yeni "0) Ne inecek?"
   adımı kaç paketin kurulu, kaçının ineceğini sayıyor; ölçülmüş büyük
   kalemleri **kaynağıyla** basıyor (torch + CUDA ~547 MB, 18 Aralık'ta
   ölçüldü; GNINA 1.9 GB). Ölçülmemiş olanı **uydurmuyor**: "geri kalan
   paketlerin toplam boyutu ÖLÇÜLMEDİ" diyor ve gerçek gözlemi veriyor
   (4,5 GB'a ulaştı, hâlâ bitmemişti).
2. **Ekran kartı yoksa GNINA ve chemprop VARSAYILAN OLARAK atlanıyor.**
   Daha önce bu elle `GBM_GNINA=0` ile yapılıyordu. Kullanıcının **açık
   seçimi ezilmiyor**: `--gnina`, `--chemprop`, `--gnina-yok` ya da
   `ONKO_GNINA/GBM_GNINA` verilmişse karar onun. Atlama **sessiz değil**:
   sebebi, ne kadar verinin inmediği ve nasıl geri alınacağı ekranda,
   özet JSON'da; yayınlanan sayfa zaten "CNN yeniden skorlama YAPILMADI"
   satırını basıyor. chemprop atlanınca model `rf_morgan_fallback` oluyor —
   **bilimsel bir eksiltme** ve model adı her koşumda çıktıda, özette ve
   sayfada yazıyor. (Yayındaki beş koşumun hepsi zaten bu modelle yapıldı.)
3. **Süre tahmini ikiye ayrıldı.** Arayüzdeki "Kisa prova calistir (10-20 dk)"
   tuşunun etiketinden sayı kalktı; üstündeki metin artık sunucunun kendi
   yorumlayıcısına bakıp "her şey kurulu, indirme yok — 10-20 dakika" ya da
   "İLK KURULUM: önce paketler inecek, bu 10-20 dakika DEĞİL" diyor.

**Yol boyu bulunan ayrı bir kusur: GPU tespiti torch'a dayanıyordu.**
`check_gpu()` kararını `import torch` ile veriyor — ama torch, kurulum
sırasında **inen** paketlerden biri. Yani kurulumdan önce çağrılsa GPU'lu bir
Colab T4 oturumunda bile "GPU yok" derdi. İndirme kararı verecek kod buna
dayanamaz; `gpu_var_mi_hizli()` `nvidia-smi` ile bakıyor ve üç değer
dönüyor: var / yok / **karar verilemedi** ("bilmiyorum" ile "yok" ayrı
şeyler).

**Kendi düştüğüm tuzak, kayda geçsin.** A30'u denemek için boş bir kök
üzerinde AŞAMA 0'ı çağırdım ve kod **1,9 GB'lik GNINA'yı indirmeye başladı**;
fark edip durdurdum. Yani A29'un tarif ettiği davranışı, onu düzeltmeye
çalışırken bizzat yaşadım. Kusur tarifte değil, sıradaydı.

**Testler:** `tests/test_defter.py` +9, `tests/test_asama7.py` +14,
`tests/test_secim_gorunurlugu.py` +1 denetim. Bir testin kendisinde de kusur
çıktı: "hızlı GPU tespiti torch'a dayanmıyor" denetimi düz metin araması
yapıyordu ve fonksiyonun **kendi açıklamasına** ("torch gerektirmez")
çarpıyordu — 11 Aralık'taki kusur 16'nın aynısı. AST'ye çevrildi.

#### Yayındaki site yenilendi (23 Aralık 2026)

A31 yalnızca yeni koşumlar için çalışıyordu; yayındaki sayfa hâlâ beş
hedefin dördü için "Ligand defteri bu koşumda üretilmemiş" diyordu. Beş
hedefin **aşama 7'si** WSL'de yeniden koşturuldu (aşama 6 koşturulmadı:
defter bir hesap değil, var olan dosyalardan çıkarılıyor — yani hiçbir
bilimsel sayı değişmedi, yalnızca sayfa yenilendi). Sonra
`src/kapak.py --cikti docs --kok docs` ile tek sayfa yeniden üretildi.

**Ölçülen sonuç:** beş hedefin beşinde de defter üretildi, **her birinde
200 girdi / 200 satır**, değişmez sağlam, hiçbirinde tutarlılık uyarısı
yok. Sayfada artık 5 "Her ligandın akıbeti" bölümü ve 5 "Hiçbir ligand
sessizce düşmedi" güvencesi var; "üretilmemiş" cümlesi **sıfır** kez
geçiyor. Tarayıcıda açılıp gözle de doğrulandı (sebep tablosu, açılır tam
liste, mutlak kıyas bloğu).

**EGFR'de dikkat çeken sayı, ve dürüstçe ne anlama geldiği:** EGFR
defterinde 16 ligand `aday_secildi_yerlestirilmedi` durumunda. Bu bir kusur
değil, **diskteki dosyaların gerçeği**: EGFR'nin aşama 3'ü sonradan
(daha geniş bir aday kümesiyle) yeniden koşmuş, aşama 4'ün yerleştirme
tablosu ise 10 Aralık'taki koşumdan kalma. Yani o 16 molekül aday
seçilmiş ama hiç yerleştirilmemiş. Sayfa bunu artık **gizlemiyor**;
eskiden aynı 16 molekül "Durum eşlenemedi" diye görünüyordu. Gerçekten
yerleştirilmeleri için EGFR'nin aşama 4'ünün yeniden koşması gerekir
(saatler sürer, bu oturumda yapılmadı).

**Not:** `docs/<hedef>/sonuc.html` dosyaları kapak koşmadan önce silindi.
`yonlendirme_yaz` var olan `sonuc.html`in üzerine yazmıyor (bilerek,
tekrarlanabilirlik için); silinmeseydi tek sayfaya **eski** gövdeler
gömülürdü ve hiçbir hata görünmezdi.

### 2.36 İKİ OTURUM, BİR KLASÖR: A45 VE EGFR'NİN YERLEŞTİRİLMESİ (23 Aralık 2026)

Arat yanlışlıkla aynı görevi iki Claude oturumuna birden verdi ve ikisi de
aynı klasörde çalıştı. Çıkan iki ders burada.

**1) Test, depodaki gerçek dosyayı taşıyordu (A45).**
`notebooks/BASLA.ipynb` çalışma ağacından kayboldu ve iki oturum da silmeyi
ötekine atfetti. Sebep ikisi de değildi: `tests/test_asama7.py`, "defter
yoksa ne oluyor" dalını sınamak için DEPODAKİ GERÇEK dosyayı `shutil.move`
ile kenara taşıyıp `finally` ile geri koyuyordu. Üstelik aynı dosyadaki
koruma `_defterleri_geri_al()` "dosya yoksa geri koyma" istisnası taşıyordu.
İki paket aynı ağaçta koşunca dosya geri gelmedi.

Düzeltme: test artık gerçek ağaca dokunmuyor (`ONKO_COLAB_NOTEBOOK` ile
depoda var olmayan göreli bir yol veriliyor), koruma sıkılaştırıldı, iki
yeni denetim eklendi. İkincisi AST ile ölçüyor: düz metin araması kendi
satırına çarpıyordu — kusur 16'nın üçüncü tekrarı. **Bu kalıbı artık
refleks sayalım: kaynakta "şu çağrı kalmamalı" diyen her denetim AST ile
yazılır.**

**Kural olarak yazılacak:** bir test, ölçtüğü şeyi bozmaz. Geçici dizin
dışına yazan, hele depodaki bir dosyayı taşıyan test yanlıştır — kaybolan
veri değil güvendir.

**2) EGFR'nin 16 adayı ilk kez yerleştirildi.**
Aşama 4 yeniden koştu: 18,8 dakika, zaman aşımına uğrayan ligand 0 (büyük
esnek moleküllerde 600 saniyelik sınıra takılma beklentisi bu koşumda
gerçekleşmedi). Ayarlara dokunulmadı; süre sınırını yükseltmek düşünüldü ama
aynı tablonun içinde iki farklı protokol olmasın diye vazgeçildi.

Sonuç: sıralama 8 satırdan **21 satıra**, erlotinibden iyi bağlanan aday
**2'den 5'e** çıktı. Yeni en iyi Vina skoru **CMNPD31530, -9,13 kcal/mol**;
eski en iyiyi (-8,56) geçiyor. Yani A31 olmasaydı en iyi aday sessizce
kaybolmuş olacaktı.

**Dikkat (konsensüs sıralaması ile Vina sıralaması ayrı şeylerdir):**
CMNPD31530 Vina'da en iyi ama konsensüs sıralamasında 5. sırada, çünkü
tahmini paktivitesi düşük (5,91'e karşı CMNPD8065'in 7,46'sı). Tablo bunu
gizlemiyor, iki kolon da görünüyor.

**3) P-gp/hERG etiketleri sayfada "HESAPLANMADI" diyor.** Öteki oturum
A22/A23'ü siteye taşıdı (96c0b09) ve kolonlar yerinde, ama bu koşumların
aşama 2'si eski kodla koşmuştu. Etiketlerin dolması için aşama 2'nin
yeniden koşması gerekiyor. Sayfanın "hesaplanmadı" demesi doğru davranış:
boş bir hücre "temiz çıktı" ile "hiç bakılmadı"yı karıştırırdı.

**4) İki oturum nasıl anlaştı.** İş bölümü: `src/02`, `src/06` ve ADMET
etiket tarafı öteki oturumda; `src/07`, `docs/` ve koşum tarafı burada.
Paylaşılan dosyaya (`src/config.py`, `src/07_yayinla.py`) dokunmadan önce
haber verme kuralı kondu. Aynı klasörde iki oturum çalıştırmak çalışıyor
ama ucuz değil: bu gece iki kez yanlış atıf yapıldı ve bir dosya kayboldu.

### 2.37 A2'NİN "M" HARFİ: BEŞ CYP450 ENZİMİ EKLENDİ (23 Aralık 2026)

A2'nin açık kalan kısmı ADMET'in A/M/E/T harfleriydi. Bu oturumda **M
(metabolizma)** kapandı: CYP3A4, CYP2D6, CYP2C9, CYP2C19 ve CYP1A2.

**Neden bu harf seçildi (ve ötekiler neden seçilmedi).** Mevcut makine
(`src/admet_modelleri.py`) şunu yapabiliyor: bir ChEMBL protein hedefi ver,
IC50 kayıtlarını indirsin, 10 µM sözleşmesiyle etiketlesin, RandomForest
eğitsin, model kartı yazsın, her molekül için uygulanabilirlik ölçsün. Beş
CYP **tam olarak bu kalıba uyuyor**: hepsi ChEMBL'de tek protein hedefi ve
hepsinin bol IC50 verisi var (ölçüldü: 3A4 13 887, 2D6 8 684, 2C9 7 520,
2C19 5 102, 1A2 5 924 kayıt). Emilim, dağılım ve atılım **uymuyor**: onlar
protein hedefi değil, molekül özelliği; ChEMBL'in hedef sorgusuyla gelmez,
ayrı veri kümesi ister ve çoğu sayı tahmini (regresyon) ister, evet/hayır
değil. O yüzden bu oturumda yalnızca M yapıldı.

**Ölçülen başarı (test ROC-AUC, iskelet bölmesi):** CYP2D6 0,880 · CYP1A2
0,874 · CYP3A4 0,837 · CYP2C9 0,806 · CYP2C19 0,789. Hepsi P-gp (0,885) ve
hERG (0,830) ile aynı aralıkta.

**EN ÖNEMLİ KAPSAM SINIRI — ve kodda nasıl korunduğu.** ChEMBL'den gelen
IC50 kaydı, molekülün enzimi **baskılayıp** baskılamadığını söyler. Bu bir
**ilaç-ilaç etkileşimi** sorusudur. A2 maddesi metabolizma başlığında iki
ayrı şey istiyordu: (1) molekülün o enzimde **yıkılması** (substrat olması)
ve (2) **etkileşim** (inhibisyon). Burada yalnızca ikincisi ölçüldü.
Birincisi başka bir deney türüdür ve bu veride yoktur.

Bu ayrımı korumanın yolu şu oldu: her uç noktanın kısa adına "inhibisyonu"
kelimesi konuldu. Sayfada "CYP3A4 inhibisyonu: UYARI" yazıyor, "CYP3A4
yıkımı" değil. Ad doğru olunca, metnin yanlış okunma ihtimali kalmıyor.
Ayrıca rapora ve siteye "molekülün o enzimde yıkılıp yıkılmadığı
ÖLÇÜLMEDİ" cümlesi açıkça eklendi.

**HİÇBİR ŞEY ELENMEDİ — ölçüldü.** Beş hedefin aşama 2'si yeniden koştu ve
kapıdan geçen molekül sayısı hiçbirinde değişmedi (EGFR 105, VEGFR2 155,
c-MET 105, AChE 105, MAO-B 105). Yayınlanan `veri.json` dosyalarının
sayısal alanları öncesiyle karşılaştırıldı: **tek bir sayı bile
değişmedi.** Yeni modeller yalnızca kolon ekledi.

**Çıkan etiketler (201 molekül, beş hedefte benzer):** UYARI eşiğini geçen
çok az — CYP1A2'de 6, CYP2C19'da 1, ötekilerde 0. Ama CYP2C19'da 159
molekül "sınırda" çıktı, yani model bu kütüphanede büyük ölçüde kararsız.
Uygulanabilirlik her uç noktada aynı tabloyu veriyor: 201 molekülün
182-190'ı (%91 civarı) modelin eğitim kimyasının dışında, yakınlık
ortancası 0,19-0,22. Yani bu etiketler çoğunlukla ekstrapolasyon ve sayfa
bunu molekül başına söylüyor.

**BİR KALIP DÜZELTİLDİ: elle yazılan uç nokta adları.** P-gp ve hERG
eklenirken kolon adları ("pgp_prob", "herg_etiket", ...) aşama 2, 6 ve
7'de ELLE yazılmıştı — toplam altı yerde. Beş CYP eklenince her biri yeni
uç noktaları SESSİZCE dışarıda bıraktı: ölçülmüş bir şey sayfada hiç
görünmedi. Hepsi tek kaynağa (`admet_modelleri.HEDEFLER`) bağlandı. Artık
yeni bir uç nokta eklemek için yapılacak iş yalnızca o sözlüğe bir girdi
yazmak. Testler de aynı şekilde sertleştirildi: artık "iki uç nokta var
mı" diye değil, "HEPSİ var mı" diye soruyorlar ve kaynakta metin aramak
yerine üreteni çalıştırıp sonucuna bakıyorlar.

**ÖLÇÜLEN MALİYET (küçümsenmemeli).** Beş RF modeli ~390 MB tutuyor ve
paylaşılan önbellek bunları her hedef alanına kopyalıyor. Aşama 2 hedef
başına ~16 dakikaya çıktı (beş hedef ≈ 80 dakika); önceden çok daha
kısaydı. Model dosyaları `.gitignore`'da, depoya girmiyor. Bu maliyet
A47 olarak ayrı açıldı: ağaç sayısı/derinliği kısılabilir ya da modeller
alan başına kopyalanmak yerine tek yerden okunabilir.

### 2.38 A2'NİN "T" HARFİ: TOKSİSİTE, VE BİR ÖNBELLEK KUSURU (23 Aralık 2026)

Arat "toksisiteyi ekle" dedi. İki uç nokta eklendi: **DILI** (karaciğer
hasarı) ve **Ames** (mutasyon riski).

**Bunlar öncekilerden yapısal olarak farklı, ve fark önemli.** P-gp, hERG
ve beş CYP, ChEMBL'de bir PROTEİNE bağlanmayı ölçüyordu; orada "IC50 10
µM'nin altında mı" diye bir eşik koymak gerekiyordu. DILI ve Ames öyle
değil:

  - **DILI**, bir ilacın İNSANDA karaciğer hasarı yapıp yapmadığı. Kaynak
    ABD FDA'nın Ulusal Toksikolojik Araştırma Merkezi verisi.
  - **Ames**, molekülün bakteride MUTASYON yapıp yapmadığı. Standart bir
    laboratuvar testi (Salmonella geri mutasyon deneyi).

İkisinde de deney zaten "evet/hayır" diye bitiyor. Etiket hazır geliyor ve
**biz hiçbir eşik uydurmuyoruz**. Model kartında bu yüzden `esik_um: null`
yazıyor. Oraya alışkanlıkla 10 µM yazmak, olmayan bir sözleşmeyi varmış
gibi göstermek olurdu — bu projenin reddettiği tek şey.

Makineye bu yüzden **ikinci bir veri yolu** açıldı. `HEDEFLER` sözlüğündeki
her girdi artık `kaynak_turu` taşıyabiliyor: `chembl` (eski yol, alan
yazılmayan girdilerde varsayılan) ya da `veri_kumesi` (yeni yol). Yeni yol
bir CSV adresi, SMILES kolonu ve etiket kolonu alıyor; gerisi — eğitim,
uygulanabilirlik, etiket metni — zaten geneldi ve hiç değişmedi.

**VERİ NEREDEN GELDİ.** Therapeutics Data Commons (TDC) derlemeleri. TDC'nin
kendi dosyaları Harvard Dataverse'te duruyor ama indirme ucu bu ağdan **403
dönüyor** (ölçüldü). O yüzden scikit-fingerprints ekibinin Hugging Face
aynası kullanıldı. Ayna körü körüne kabul edilmedi, **doğrulandı**: DILI'de
475 molekül (TDC'nin söylediği sayı birebir), Ames'te 7 278 satır eksi 23
tekrar = 7 255 (yine birebir). Ames'teki 23 tekrarın **hiçbiri çelişkili
etiketli değil** — yani tekrarları atmak bilgi kaybettirmiyor; BBB veri
setinin aksine (orada 131 grup çelişkiliydi, bkz. A44).

**HİÇBİR MOLEKÜL SESSİZCE KAYBOLMADI — muhasebesi tutuldu.** DILI: 475 =
469 eğitim + 1 tekrar + 5 okunamayan SMILES. Ames: 7 278 = 6 994 + 23
tekrar + 261 okunamayan. Her sayı model kartında yazıyor. Ayrıca yeni kodda
bir güvenlik var: aynı moleküle iki farklı etiket verilmişse o grubun
TAMAMI atılıyor ve sayısı bildiriliyor — tahmin yürütüp birini seçmektense
bilinmeyeni bilinmeyen bırakmak doğru olan. (Şu an hiçbir şey atmıyor, ama
veri değişirse sessiz kalmayacak.)

**GÜVEN ARALIĞI EKLENDİ, çünkü gerekti.** DILI'nin ROC-AUC'si 0,9137 çıktı
ve bu ilk bakışta çok iyi görünüyor. Ama sınav kümesi yalnızca **94
molekül**. Ölçtüm: %95 aralığı **0,849–0,965**, yani genişlik 0,12 — o
rakamın son iki hanesi anlamsız. Ames'te sınav kümesi 1 399 ve aralık
0,838–0,876, genişlik 0,04; orada sayı gerçekten dar. İkisini aralıksız
yan yana koymak, okuyana aynı güvenilirlikteymiş gibi gösterirdi. Artık
**dokuz uç noktanın hepsinde** kartta `test_roc_auc_95_aralik` var ve
ekranda ROC-AUC'nin yanında görünüyor. Hesap tohumlu, yani tekrarlanabilir.

**KAPSAM SINIRLARI, ikisi de sayfada yazılı.** DILI etiketi insandaki
bildirimlerden geliyor; bu da demek ki yalnızca piyasaya çıkmış ilaçlar
için bilinebilir. Hiç denenmemiş bir deniz molekülünde "hasar
bildirilmemiş" çıkması **"güvenli" demek değildir** — kimse bakmamış
demektir. Ames ise bakteride mutasyon ölçer; insanda kanser yapıp
yapmadığını **söylemez**. Mutajen çıkmayan bir molekül kanserojen olabilir,
tersi de. Test bir ilk elemedir, son söz değil.

**YOL ÜSTÜNDE BİR KUSUR BULUNDU: beş CYP modeli önbelleğe hiç girmemiş.**
Bir gün önce aşama 2, 6 ve 7'de "elle yazılmış uç nokta listesi" kusurunu
beş yerde düzeltmiştim. **Altıncısını atlamışım.** `onbellek.py` içindeki
`_yollar_admet_etiket()`, paylaşılan önbelleğe konulacak dosyaları elle
sayıyordu ve **yalnızca P-gp ile hERG'i içeriyordu**. Beş CYP modeli bu
listeye hiç girmedi, dolayısıyla paylaşılan önbelleğe **hiç konulmadı** ve
her hedef alanında **baştan eğitildi**. Ölçülen bedel: aşama 2 hedef başına
~16 dakika, beş hedef için ~80 dakika — hepsi aynı beş modeli tekrar tekrar
eğitmek için. **Hiçbir hata mesajı çıkmadı**, çünkü eksik önbellek bir hata
değil, yalnızca yavaşlık olarak görünüyor. Bir önceki oturumda bu yavaşlığı
"modeller her alana kopyalanıyor" diye teşhis edip A47'ye öyle yazmıştım;
o teşhis yanlıştı ve madde düzeltildi.

Liste artık `HEDEFLER`'den üretiliyor. Test paketi de artık her uç nokta
için dört dosyanın önbellek listesinde olmasını tek tek denetliyor, yani
onuncu uç nokta eklendiğinde aynı şey sessizce tekrarlanamaz.

**Kanıt, ve neyin ölçülmediği.** Paylaşılan önbelleğin girdilerine
bakıldı: eski girdi 8 dosya taşıyordu (yalnızca P-gp ve hERG), düzeltmeden
sonrakiler 36 taşıyor (dokuz uç nokta × 4). Yani kusur tahmin değil,
dosya sayısıyla görülen bir şey. **Ama** bu düzeltmenin aşama 2'yi ne
kadar hızlandırdığını ayrı bir deneyle ölçmedim: bugünkü koşumlar hedef
başına ~70 saniye sürdü, ancak bu hız büyük ölçüde modellerin dünkü
koşumdan zaten her alanda duruyor olmasından geliyor. "80 dakika 7
dakikaya indi" diye bir ölçüm YOK ve öyle yazmak yanlış olurdu.

**BİR ŞEY DENENDİ VE GERİ ALINDI (not düşülüyor ki tekrar denenmesin).**
DILI'nin sayfada görünen adını Türkçe harflerle yazdım: "Karaciğer hasarı
(DILI)". Koşturunca sonuç yarı Türkçe bir cümle oldu — *"Karaciğer hasarı
(DILI): uyari yok (olasilik 0.20)"* — çünkü molekül başına üretilen etiket
cümlesinin tamamı ("uyari yok", "olasilik", "MODELIN EGITIM KIMYASININ
DISINDA") baştan beri Türkçe harfsiz yazılmış. Tek bir alanı düzeltmek
işe yaramıyor; cümlenin tamamı birlikte düzeltilmeli ve bu dokuz uç
noktayı, bu metinleri arayan test süitlerini ve sayfa metnini birden
ilgilendiriyor. Ad ASCII'ye geri alındı ve iş **A48** olarak açıldı.

**ÖNBELLEK DÜZELTMESİ SONUNDA ÖLÇÜLDÜ.** Yukarıda "ölçmedim" diye not
düşmüştüm; sonradan temiz bir sınav çıktı. Bütün modeller silindikten ve
önbellek girdileri boşaltıldıktan sonra EGFR dokuz modeli baştan eğitti:
**8 dakika** (09:15–09:23). Ardından VEGFR2'nin de yerel modelleri
silinmiş haldeyken aşama 2'si koşuldu ve dokuzunun hepsi paylaşılan
önbellekten geldi: **72 saniye**. Düzeltmeden önce bu dokuzdan yalnızca
ikisi (P-gp ve hERG) önbellekten gelebiliyordu, kalan yedisi her hedefte
baştan eğitilirdi.

### 2.39 A27 KAPANDI: KENDİ RESEPTÖRÜNÜ ARAYÜZDEN EKLEME (23 Aralık 2026)

**Sorun neydi.** Kendi hedefini (reseptörünü) eklemek aslında vardı, ama
yalnızca komut satırında: `python src/hedefler.py --sablon hedefim.json`,
dosyayı elle doldur, sonra `--hedef hedefim.json`. Arayüzdeki kutu ise
kullanıcıya "bu iş henüz arayüzden yapılamıyor" diyordu. Yazılımcı olmayan
bir araştırmacı için bu, özelliğin hiç olmaması demekti (A18: Arat dahil
herkes aynı deneyimi yaşar).

**Ne yapıldı.** Hedef kutusunun altına "➕ Listede olmayan bir protein ekle"
açılır kutusu kondu. İçinde iki zorunlu kimlik (ChEMBL hedef kimliği, PDB
kimliği), zorunlu bir rol seçimi, kısa ad, ve isteğe bağlı alanlar var:
gen simgesi, tam ad, referans ilaç (ad + SMILES + kimlik), kaynaklı rol
cümlesi. Hazır bir `.json` tanımını yüklemek de mümkün. Kutunun başında iki
kimliğin ne olduğu ve hangi sitede nasıl bulunacağı yazıyor — bir kimliği
"ChEMBL hedef kimliği" diye istemek, nereden bakılacağı söylenmezse işe
yaramıyor.

**Doğrulama ayrı yazılmadı.** Yeni `hedefler.formdan()` doğrudan
`Hedef.dogrula()`'yı çağırıyor. Arayüze ikinci, gevşek bir kontrol
yazılsaydı biri ötekinin reddettiğini kabul ederdi ve hangisinin doğru
olduğu belirsiz kalırdı. Ölçüldü: bozuk ChEMBL kimliği, bozuk PDB kimliği,
boş kısa ad, yapısı verilmeyen referans ilaç, kaynaksız rol cümlesi,
seçilmemiş rol ve bozuk `.json` — yedisi de koşu BAŞLAMADAN, kendi Türkçe
gerekçesiyle reddedildi.

**Rol seçimi süs değil (A19).** Seçim ön eleme kapısını belirliyor: beyinle
ilgili hedefte molekülün kan-beyin bariyerini geçebilmesi aranıyor, beyin
dışı hedefte aranmıyor. Varsayılan KONMADI; seçilmezse hata veriyor, çünkü
bir varsayılan yanlış kapıyı sessizce çalıştırabilirdi ve kullanıcı bunu
hiçbir yerde görmezdi. Seçim etiketin METNİNDEN tahmin edilmiyor,
`ROL_SECENEKLERI` sözlüğünden okunuyor: metin değiştiğinde (ya da
çevrildiğinde) kapının yer değiştirmemesi için.

**İlk koşu notu, uydurulmuş süre olmadan.** Hedef eklenince ekranda ilk
koşuda ne yapılacağı yazıyor: ChEMBL'den ölçülmüş moleküllerin inmesi,
modelin BU hedefin kendi verisiyle eğitilmesi, PDB yapısının inip ko-kristal
ligand/zincir/kilit rezidülerin otomatik belirlenmesi, ve bunların bir kez
olup paylaşılan önbelleğe yazılacağı. Önceden söylenmezse kullanıcı
"program dondu" sanıp durdurur. Süre `hiz_kaydi.ozet_cumlesi()`'nden
geliyor; bu makinede ölçüm yoksa ekran "süre tahmini yok, ilk koşu bittiğinde
ölçülecek" diyor.

**Hedef ALANA yazılıyor, sunucuya değil.** Tanım kullanıcının kendi çalışma
alanının içine `hedefim.json` olarak kaydediliyor ve alanın künyesine o
dosyanın YOLU yazılıyor. Modül düzeyinde ayarlansaydı bir araştırmacının
eklediği hedef siteye giren herkesin hedefi olurdu (aynı kök sorun A33'te de
vardı).

**Yol boyunca iki tuzak bulundu ve kapatıldı.**
1. Formdan kurulan hedef diske yazılmadan çalıştırılırsa `kaynak_istek()`
   katalogda olmayan bir anahtar döndürüyordu; alt süreç onu katalogda arar,
   bulamaz ve DAKİKALAR SONRA "hedef tanınmadı" derdi — kullanıcı formu
   doğru doldurmuşken. Artık o durumda yüksek sesle ve ne yapılması
   gerektiğini söyleyerek duruyor (önce `json_yaz`, sonra `json_oku`).
2. Kullanıcının yazdığı kısa addan üretilen KLASÖR adı katalogdaki bir
   anahtarla çakışabiliyordu: biri "EGFR" yazsa koşu gerçek EGFR'nin
   klasörüne yazar, iki hedefin sonuçları birbirine karışırdı.
   `anahtar_uret()` çakışmada ChEMBL kimliğini ekliyor (`egfr-chembl999`)
   ve bunu kullanıcıya söylüyor. Türkçe harfler, boşluklar, noktalama ve
   80 karakterlik adlar da sınandı: hepsi geçerli bir klasör adı veriyor.

**Maddenin iki sorusu ölçüldü.**
- *Kendi eklediği hedef yan etki hedefi olarak seçilebiliyor mu?* **Yarısı.**
  Çapraz karşılaştırma sekmesinde GÖRÜNÜYOR: `capraz_hedef` katalogda
  olmayan klasörü de sayıyor, `katalogda=False` işaretleyip adını klasör
  adından alıyor (geçici bir ağaçla ölçüldü). Ama yan etki (off-target)
  işaretlemesinde SEÇİLEMİYOR: `config.YAN_HEDEFLER` sabit liste, yalnızca
  `GBM_YAN_HEDEF` ortam değişkeniyle değişiyor. Bu kalan parça **A49**
  olarak açıldı.
- *Colab defteri bu özelliği sunuyor mu?* **Evet, zaten sunuyormuş.**
  `KENDI_MOLEKULUNU_DENE.ipynb` ayarlar hücresi hem katalog anahtarlarını,
  hem `CHEMBL279/4ASD` kısa biçimini, hem de "kendi .json tanımın"ı
  belgeliyor. Değişiklik gerekmedi.

**Ölçüm.** Arayüz gerçekten kuruluyor (Gradio 6.33, 219 bileşen) — AST
testinin yakalayamayacağı tek şey buydu. Hedef eklendiğinde tanım dosyası
yazılıyor, künye o dosyayı gösteriyor, açılır listede
`benim-hedefim — Benim Hedefim (ozel tanim)` çıkıyor, kart kimlikleri
gösteriyor, beyin dışı seçildiğinde "bariyer elemesi UYGULANMAYACAK" uyarısı
çıkıyor. `tests/test_hedefler.py` 180 kontrol, `tests/test_arayuz.py` 184
kontrol (23'ü yeni), ikisi de 0 başarısız.

**Yeni testlerin yakaladığı kusur sınıfı.** Olay bağlamasındaki ÇIKTI sayısı
ile işleyicinin döndürdüğü değer sayısı eşit olmalı; eşit değilse Gradio
değerleri YANLIŞ bileşenlere yazar (hedef kartına mesaj, açılır listeye kart
metni). Bu kusur bu özellik yazılırken gerçekten oluştu: açılır liste iki kez
çıktı olarak verilmişti. `tests/test_arayuz.py` artık her işleyici için üç
şeyi AST ile denetliyor: bütün `return`'lerin aynı sayıda değer döndürmesi,
bu sayının olaydaki çıktı sayısına eşit olması, ve aynı bileşenin iki kez
çıktı olarak verilmemesi. Denetim yeni işleyicilerle birlikte eski
`hedef_uygula`'yı da kapsıyor.

### 2.40 A49 KAPANDI: YAN ETKİ HEDEFLERİNİ KULLANICI SEÇİYOR (23 Aralık 2026)

**Sorun neydi.** Yan etki (off-target) işaretlemesi, bir adayın istenen
proteine bağlanırken **istenmeyen** bir proteine de bağlanıp bağlanmadığını
söylüyor. Bugüne kadar bakılan hedefler sabitti — `config.YAN_HEDEFLER`,
yani AChE ve MAO-B — ve yalnızca bir ortam değişkeniyle değişiyordu, yani
arayüzden değil. A27 ile kendi reseptörünü ekleyebilen biri, adaylarının
**kendi ilgilendiği** başka bir proteine bağlanıp bağlanmadığını göremiyordu.
Bu eksik, A27 kapatılırken ölçülüp A49 olarak açılmıştı.

**Ne yapıldı.** Çalıştır sekmesinde, hedef kutusunun hemen altında
"⚠️ Yan etki hedefleri" kutusu var. Seçenekler üç kümenin birleşimi: bu
çalışma alanında **koşmuş** hedefler (kendi eklediği hedef dahil), projenin
varsayılanları, ve o an seçili olanlar. Son ikisi koşmamış olsalar bile
listede duruyor — yoksa kullanıcının kendi seçimi listeden düşüp sessizce
iptal olurdu.

**"Seçmedim" ile "istemiyorum" artık ayrı şeyler.** `None` seçim yok
demek: projenin varsayılanı işliyor, yani eski davranış hiç değişmiyor.
Boş liste ise kullanıcının taramayı kapattığı anlamına geliyor ve aşama 6'ya
`--yan-hedef-yok` geçiriliyor. Bu ayrım `config.yan_hedefler()` seviyesinde
yapılamıyordu, çünkü orada boş bir ortam değişkeni varsayılana düşüyor; o
yüzden ayrım alanın künyesinde tutuluyor.

**Seçim alan başına.** Hedefin kendisi için A27'de konan kuralın aynısı:
seçim kullanıcının kendi çalışma alanının künyesine yazılıyor. Modül
düzeyinde tutulsaydı bir araştırmacının seçimi sunucudaki herkesin seçimi
olurdu. Ölçüldü: bir alanda seçim yapmak ötekini etkilemiyor.

**Tek kaynak, tek yerden.** Seçim `config.yan_hedef_sec()` ile **bağlam
başına** kuruluyor — tıpkı hedefin kendisi gibi — ve `alan_baglami()` bunu
alanın künyesinden kurup çıkarken geri alıyor. Bunun karşılığı şu: ayarı
okuyan HER YER aynı seçimi görüyor, hiçbirine ayrıca dokunmak gerekmedi.
Ölçüldü — "Bu kurulumun ayarları" kartındaki "Ölçülen yan hedefler" satırı
üç durumda da doğru yazıyor (`ACHE, MAOB` / `MAOB` / `yok`), ve
`sonuclar.py`'ye hiç dokunulmadı. Her çağrı yerine ayrı bir parametre
eklenseydi, bir yerin unutulup eski listeyi yazması mümkün olurdu.

**Koşuya gerçekten geçiyor — ölçüldü.** Alt sürecin komutu ve ortamı
yakalanarak dört durum sınandı:

| Seçim | Alt sürece giden |
|---|---|
| seçim yok | `GBM_YAN_HEDEF` ayarlanmıyor (varsayılan işliyor) |
| `ache` | `GBM_YAN_HEDEF=ache` |
| `ache` + kendi hedefi | `GBM_YAN_HEDEF=ache,benim-hedefim` |
| hiçbiri | aşama 6'ya `--yan-hedef-yok` |

Seçim yokken ortam değişkenine **dokunulmuyor**: operatör yolundan gelen
bir `GBM_YAN_HEDEF` varsa onu silmek, operatörün ayarını sessizce iptal
etmek olurdu.

**Dürüstlük kuralı: kusur 31'in tekrarı önlendi.** Bir hedefin yan etki
taramasına girebilmesi için **kendi koşusunun** bitmiş olması gerekiyor —
kendi sonuç tablosu ve kendi referans ilacı lazım. Koşmamış bir hedef
seçilebiliyor ama **uyarı üretmiyor**; aşama 6 bunu "atlandı" diye yazıyor.
Kullanıcı "seçtim, demek ki bakıldı" sanmasın diye:
- seçeneğin kendi etiketi durumu yazıyor: `ache — AChE (koşmuş)` ya da
  `maob — MAO-B (koşmamış: uyarı üretmez)`;
- kart, seçilenlerden hangilerinin bu alanda henüz koşmadığını ayrıca
  uyarıyor ve önce o hedefi koşturmayı söylüyor;
- tarama kapatılırsa kart açıkça "bu, **yan etkisi yok** demek DEĞİLDİR"
  diyor;
- varsayılandan farklı seçim koşu başlarken mesajda da yazıyor, çünkü
  kullanıcı seçimi unutup sonucu varsayılanın sonucu sanabilirdi.

Bu, kusur 31'de öğrenilen dersin aynısı: "ölçülmedi" ile "temiz" aynı şey
değil. Orada bir molekülün yan hedefte hiç ölçülmemiş olması onu temiz
göstermişti; burada da koşmamış bir yan hedefin seçilmiş olması "bakıldı"
izlenimi verebilirdi.

**Ana hedef yan hedef olarak sunulmuyor.** `config.yan_hedefler()` zaten ana
hedefi listeden çıkarıyordu; seçenek listesi de onu hiç göstermiyor, yoksa
kullanıcı molekülün kendi hedefine bağlanmasını yan etki sanırdı.

**Bir tuzak önlendi.** `--yan-hedef-yok` bayrağı eklenirken `asama_ek`
sözlüğü **kopyalanıyor**. Çağıranın sözlüğüne yazılsaydı, aynı sözlüğü
tekrar kullanan bir sonraki koşuya bayrak sızar ve kullanıcı seçimi geri
aldığı halde tarama kapalı kalırdı.

**Dokunulmayan yer.** `config.hedef_baglami()` hâlâ sabit `YAN_HEDEFLER`
listesine bakıyor (AChE koşumunun raporu "Yan etki kontrolü" diye
başlasın diye). Bilerek: rapor başlığının bir kullanıcının kendi seçimine
göre değişmesi, aynı koşumun iki kişide iki farklı başlıkla çıkması demek
olurdu.

**Ölçüm.** Arayüz kuruluyor (229 bileşen). `test_alanlar.py` 214 kontrol
(14'ü yeni), `test_arayuz.py` 214 kontrol (21'i yeni).

### 2.41 A48 KAPANDI: ADMET METİNLERİ TÜRKÇE, VE KARTIN ESKİMESİ (23 Aralık 2026)

**Sorun neydi.** Sitedeki molekül başına etiketler şöyle çıkıyordu:
`Karaciger hasari (DILI): uyari yok (olasilik 0.20) -- MODELIN EGITIM
KIMYASININ DISINDA ...`. Türkçe harf yoktu. Sayfanın geri kalanı ("Konsensüs
Z", "kilit rezidü", bütün yöntem metni) düzgün Türkçe yazıldığı için fark
göze batıyordu. Bu madde 23 Aralık'ta bir kez denenip **geri alınmıştı**:
yalnızca DILI'nin adı Türkçe yazılınca ortaya yarı Türkçe bir cümle çıkmıştı.

**Kapsam maddenin yazdığından genişti.** Madde `etiket_metni()` ve dokuz
`kisa` adı sayıyordu. Ölçünce görüldü ki sayfada görünen `soru`,
`esik_notu`, `veri_kaynagi` ve `etiket_anlami` alanları da ASCII'ydi —
`docs/egfr/sonuc.html` içinde `KAPSAM: olculen sey` 5 kez, `ESIK YOK` 2 kez,
`ETIKET (eleme DEGIL)` 9 kez geçiyordu. Yalnızca etiketi düzeltmek sayfayı
yine yarı Türkçe bırakırdı, yani maddenin bir kez geri alınmasına yol açan
durumun aynısı. Toplam **31 alan** birlikte Türkçeleştirildi; model kartının
kendi cümleleri de (`kullanim`, `esik_uyarisi`, `uygulanabilirlik_notu`,
`warning`, `features`) dahil. `10 uM` yazımı da `10 µM` oldu.

**ASIL KUSUR: metni düzeltmek sayfayı değiştirmiyordu.** Model kartı
`soru` / `esik_notu` / `kullanim` metinlerini **eğitim anında** yazıyor ve
kart diskte kalıyor. `egit()` ise diskte model ve kart görünce erken
dönüyordu — kartın güncel olup olmadığını hiç sormadan. Yani kaynaktaki
düzeltme hiçbir şeye dokunmuyordu. Önbellekteki parmak izini artırmak da
yetmedi: o yalnızca PAYLAŞILAN önbelleği ilgilendiriyor, yerel dosyalar hep
kazanıyor. Daha kötüsü, o koşum **eski kartları yeni parmak izi altında**
paylaşılan önbelleğe yayınladı; yanlış kart kalıcı oldu.

Bu tuzak aynı gün **ikinci kez** ısırdı — A2'nin toksisite işinde de
"09:07'deki bozuk koşum yeni parmak izi altında eski kartlarla önbellek
girdisi yayınlamıştı" diye kayda geçmişti. İki kez elle dosya silerek
çözmek, üçüncüsünün de geleceği anlamına gelirdi.

**Düzeltme: sürüm artık kartın İÇİNDE.** `admet_modelleri.KART_SURUMU` tek
kaynak; her kart bu sayıyı taşıyor; `egit()` erken dönmeden önce
`kart_guncel()` soruyor. Tutmuyorsa kartı sessizce kullanmak yerine uyarı
veriyor ("model kartı ESKİ, model YENİDEN eğitiliyor") ve eğitiyor.
`onbellek.py` de sayıyı elle yazmak yerine aynı sabiti okuyor — iki yerde
ayrı dursaydı biri artırılıp öteki unutulurdu. Sürüm alanı **olmayan** kart
1 sayılıyor: "yok" ile "güncel" aynı sayılsaydı eski kartlar sonsuza kadar
güncel görünürdü, yani düzeltmenin önlemek için konduğu şeyin ta kendisi.

**Ölçüm: tek sayı değişmedi.** Dokuz model baştan eğitildi (12:11–12:26).
- 45 model kartının (5 hedef × 9 uç nokta) **tamamında** ROC-AUC, %95 güven
  aralığı, MCC ve satır sayıları birebir aynı. DILI yine 0,9137
  [0,849–0,965].
- Beş hedefin `veri.json` dosyalarında **3 672 sayısal alanın tamamı** aynı;
  kaybolan alan yok. Değişiklik tamamen metinsel.
- Yayınlanan altı dosyada (tek sayfa + beş hedef gövdesi) eski ASCII
  biçimden **hiçbir iz kalmadı**: 14 ayrı kalıp arandı, toplam 0. Yeni
  metin yerinde — `docs/egfr/sonuc.html` içinde `uyarı yok` 153,
  `MODELİN EĞİTİM KİMYASININ DIŞINDA` 174, `EŞİK YOK` 2, `BAKTERİDE` 1.
- Tek sayfa 483 533 karakter; eskisinden 854 karakter kısa, çünkü ayırıcı
  ` -- ` yerine ` — ` oldu ve o da tam 854 yerde geçiyor. Yani kısalmanın
  tamamı açıklanıyor, düşen içerik yok.

**Yol boyunca iki hata yaptım; ikisi de ölçümle yakalandı.**
1. Kapağı `--kok docs` ile koşturdum. O argüman **koşumların** kökünü
   istiyor (`<kok>/<hedef>/site/index.html`); `docs` verilince yayınlanmış
   düzende yalnızca yönlendirme bulundu ve beş hedefin de gövdesi düştü
   (`docs/index.html` 505 kB'den 8 kB'ye indi). `git checkout -- docs/` ile
   geri alındı. Hiçbir şey yüklenmemişti, **canlı site etkilenmedi**.
2. `docs/<hedef>/sonuc.html` dosyalarını kapaktan önce silmek gerekiyor
   (yoksa `yonlendirme_yaz` var olanın üzerine yazmıyor), ama onları geri
   ürettirmek için gerçek sayfanın önce `docs/<hedef>/index.html`e konması
   lazım. İlk seferde bu adımı atlayınca yedek gövde kaynağı kayboldu.
   Yayınlanmış düzen birebir geri kuruldu: hedef başına 370 baytlık
   yönlendirme + ~134 kB `sonuc.html`.

`sonuc.html`in ne işe yaradığı da böylece anlaşıldı: `kapak.py` gövdeyi önce
`<kok>/<hedef>/site/index.html`den okuyor ("koşum" biçimi); `sonuc.html` ise
**yalnızca depodan** yeniden üretim için duran yedek kaynak ("yayın" biçimi).
Birinci hatam tam olarak o yedeğe düşmüştü ve orada yönlendirmeden gövde
çıkarılamıyordu.

**Dokunulmayanlar.** Kaynak dosyalardaki **yorumlar** ASCII kaldı (projenin
baştan beri süren düzeni). BBB modeli ve kartı elle silinmedi, yeniden
eğitilmedi — o ayrı bir model ve A44'ün konusu. `DEVAM.md` ile
`DUZELTILECEKLER.md` içindeki eski ASCII alıntılar da yerinde: onlar kusurun
kaydı.

**Testler.** `tests/test_admet_etiket.py` 198 kontrol (19'u yeni): görünen
alanların hepsinde Türkçe harf, etiket cümlesinde eski biçimin kalmaması,
`kart_guncel()`'in altı kararı (bugünkü sürüm, eski sürüm, alan yok, metin
olarak sayı, None, bozuk metin), `egit()`in erken dönüşünün gerçekten sürüm
denetimine bağlı olması (AST ile), ve önbelleğin aynı sabiti okuması.
Tam paket: 28 süit, **2 782 kontrol, 0 başarısız**.

### 2.42 A46 KAPANDI: TEST PAKETİ DEPO KÖKÜNÜ KİRLETEMİYOR (23 Aralık 2026)

**Sorun neydi.** Test süitlerinin çoğu yazacağı geçici kökü dışarıdan alıyor
(`sys.argv[2]`) ve oraya bol bol yazıyor: sahte koşum ağaçları, sahte
defterler, sahte sonuç tabloları. `tests/hepsini_kostur.py` oraya her zaman
`tempfile.mkdtemp()` veriyor, yani normal koşumda sorun yok. Ama tek bir
süiti elle çağırırken argümanı yanlış sırada yazmak çok kolay:

    py -3 tests/test_asama7.py src .        # <-- argv[2] DEPO KÖKÜ

**Zarar maddede yazandan ağırmış.** Madde "klasör açıp orada bırakıyor"
diyordu. Depo köküne benzeyen sahte bir dizin kurup (`.git`, `DEVAM.md`,
`notebooks/BASLA.ipynb` kopyası) gerçekten çağırdım. Test **GEÇTİ (çıkış
0)** ve:

- `notebooks/BASLA.ipynb` **silindi.** Kaynağı `tests/test_asama7.py:454`
  → `nb.unlink()`; "defter yoksa ne oluyor" durumunu sınamak için orada.
  O dosya depoda izlenen gerçek bir defter.
- `egfr/` ağacı sahte bir koşumla doldu: `egfr/logs/*_summary.json`,
  `egfr/site/index.html`, `egfr/site/veri.json`. Gerçek depoda bunlar
  **yayınlanan sitenin kaynağı** — `kapak.py` gövdeyi oradan okuyor
  (§2.41'de öğrenildi). 21 moleküllük sahte fikstür onların üzerine
  yazsaydı, bir sonraki kapak koşumu o sahte veriyi `docs/`e taşırdı.
- `bin/`, `input/`, `nb_satir_sonu/` klasörleri açıldı ve kaldı (13 dosya).

Hiçbiri hata vermiyordu. Testin kendi açısından her şey beklendiği gibi
olmuştu; yalnızca **yanlış yerde**.

**Düzeltme: sessizce düzeltmek değil, reddetmek.** Yeni
`tests/gecici_dizin.py` modülü. Verilen yol bir proje çalışma kopyasının
içindeyse paket **hiçbir şey yazmadan** çıkıyor: dizini açmıyor, dosya
yaratmıyor, hiçbir şeyi silmiyor. Çıkış kodu 2 ve ekrana ne olacağı +
doğru çağrının ne olduğu yazılıyor.

"Proje kopyası" nasıl anlaşılıyor: dizinde `.git` varsa, ya da `DEVAM.md` /
`DUZELTILECEKLER.md` / `CLAUDE.md` işaret dosyalarından biri varsa. İkinci
ölçüt depo `.git`siz kopyalandığında (zip indirme, Colab) da yakalasın
diye. Altı basamak yukarı bakılıyor; geçici dizin genelde kökün ta kendisi
ya da bir iki alt klasörü.

Alternatif "verilen yol depo kökü ise kendi geçici dizinimi açarım" da
olurdu. Seçilmedi: o zaman yanlış çağrı çalışmaya devam eder, kimse yanlış
yazdığını öğrenmez ve bir dahaki sefere koruma konmamış başka bir yerde
aynı şey olur. Maddenin kendi sözü de buydu: "sessizce doğru yere yazmak
yerine, yanlış çağrıyı yüzüne söylemek."

**Geçici dizin alan 11 süitin hepsi bu kapıdan geçiyor:** `test_asama7`,
`test_defter`, `test_devam_paketi`, `test_entegre`, `test_girdi_okuma`,
`test_hedefler`, `test_hiz_kaydi`, `test_kismi_kayit`,
`test_ornek_kutuphane`, `test_sunucu`, `test_zaman_asimi`.
`test_giris.py` listede YOK ve olmamalı: o `sys.argv[2]`yi kendi yazdığı
kod parçasının içinde metin olarak geçiriyor, yazma hedefi değil. Süit
listesi elle yazılmıyor, kaynaktan AST ile bulunuyor.

**Ölçülen sonuç.**
- Sahte kökle tekrar denendi: çıkış kodu **2**, `BASLA.ipynb` yerinde,
  kökte yalnızca kendi koyduğum `notebooks/` duruyor.
- Kökün **altındaki** bir yol (`<sahte_kok>/alt/defter`) da reddedildi ve
  o klasör **açılmadı bile**.
- Doğru çağrı bozulmadı: `test_asama7` 248, `test_hedefler` 288,
  `test_defter` 69 kontrol, hepsi geçti.
- CI etkilenmiyor: `.github/workflows` paketi argümansız çağırıyor
  (`python tests/hepsini_kostur.py`), koşturucu da kendi `mkdtemp`'ini
  açıyor — o da depo dışında.

**Testler.** Yeni süit `tests/test_gecici_dizin.py`, **26 kontrol**:
korumanın kararları (kök, kökün altı, gerçek geçici dizin, `.git`siz
kopya, reddedilen yolun diskte açılmaması), geçici dizin alan **her**
süitin korumayı gerçekten çağırması, ve koşturucunun `plan()`'ının
verdiği geçici yolların hiçbirinin proje içinde olmaması. Bu süit
testlerin kendisini denetliyor; sebebi, yarın eklenecek bir süitin
korumayı unutması halinde deliğin sessizce geri gelmesi.
Tam paket: **29 süit, 2 808 kontrol, 0 başarısız.**

### 2.43 A34 VE A35: LİSANS SEÇİLDİ, CMNPD'NİN ŞARTI BULUNDU (23 Aralık 2026)

**İki soru da Arat'ındı, 18 Aralık akşamı sorulmuştu:** "biri kodumu
çalabilir mi?" (A34) ve "dış araç/verilerde telif sorunu yaşar mıyım?"
(A35). İkisi de beş gündür açıktı.

#### Kodun lisansı: Apache 2.0 (Arat'ın seçimi)

Üç seçenek sunuldu, Arat **Apache 2.0**'ı seçti. Öteki ikisi — GPL-3.0
(değiştireni kendi değişikliklerini yayımlamaya zorlar) ve PolyForm
Noncommercial (ticari kullanımı izne bağlar) — seçilmedi; yani Arat
ticari kullanımı engellememeyi tercih etti. Apache 2.0 alanın standardı:
Vina da GNINA da aynı lisansta.

**`LICENSE` metni ezberden yazılmadı.** apache.org'dan indirildi, yalnızca
satır sonları LF'ye çevrildi, başka hiçbir şeye dokunulmadı. Lisans
metnine tek harf dokunmak onu *başka bir lisans* yapar, bu yüzden
özeti üç yere kondu (dosyanın kendisi, README §8, test):
`cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`.

`NOTICE` eklendi (Apache 2.0'ın 4(d) maddesi: yeniden dağıtan bunu da
taşımak zorunda). İçinde beş veri kaynağının lisansı ve dört atıf DOI'si
var. **Dört DOI'nin de cilt/sayı/sayfası Crossref'ten doğrulandı** — ilk
yazışta ChEMBL atfının cilt ve sayfa numarasını hafızadan yazmıştım, bu
projede tam olarak yasak olan şey; yakalandı ve ölçümle değiştirildi.

`README.md` §8 eklendi. İçindeki tablo tek bakışta şunu söylüyor: *kodu
satabilirsin, CMNPD verisiyle birlikte satamazsın.*

**Telif satırı** önce `Kursat1350` yazıldı, gerekçesi de "gerçek adı
yazmak Arat adına kalıcı bir gizlilik kararı olur" diye kaydedildi.
**O gerekçe yanlıştı.** `DEVAM.md` satır 3240 gerçek adı zaten yazıyor ve
o dosya 9 Aralık'tan beri herkese açık; yani kullanıcı adı hiçbir şeyi
gizlemiyor, yalnızca telif notunu zayıflatıyordu. Arat'a soruldu, gerçek
adı seçti: `Copyright 2026 Arat Ersin Çil (GitHub: Kursat1350)`.

#### CMNPD: "lisansı yok" diye kaydedilmiş, oysa vardı

18 Aralık'ta `cmnpd.org` tarandığında hiçbir şart bulunamamış ve
`KAYNAKLAR_VE_LISANSLAR.md`'ye "**BULUNAMADI**" diye yazılmıştı. 23
Aralık'ta sebebi **ölçüldü**: site JavaScript ile çiziliyor, düz
indirmeyle sayfanın metni olarak yalnızca "CMNPD" kelimesi dönüyor.
Sayfa **gerçek bir tarayıcıda** açılınca çerez şeridinin içindeki
bağlantı doğruca şartlara götürdü:
`https://docs.cmnpd.org/terms-and-conditions`.

**Ders:** "bulunamadı" ile "yok" aynı şey değil. Beş gün boyunca
belgede yanlış bir şey yazılı kaldı ve o süre boyunca `ornek_kutuphaneler/`
içine CMNPD molekülleri eklendi (20 Aralık, bilerek). Şartlar o gün de
yürürlükteymiş: CMNPD'nin kendi sayfası "son güncelleme 5 yıl önce"
diyor.

**Şart: CC BY-NC-SA 4.0.** Üç koşul: atıf zorunlu, türetilen veri aynı
lisansla verilmeli ve **ticari kullanım yasak**. Kodun Apache 2.0 olması
bunu değiştirmez — kod serbest, veri değil.

Arat'a üç seçenek sunuldu; **"dosyalar kalsın + açık not"** seçildi
(`ornek_kutuphaneler/`'i silmek ve CMNPD'den yanıt gelene kadar beklemek
seçilmedi). Yapılan:

* `ornek_kutuphaneler/KAYNAK.json` beş yeni alan taşıyor: `lisans`,
  `lisans_kaynagi`, `lisans_dogrulandi`, `ticari_kullanim`, `ayni_lisans`.
  Bu alanlar **üreteçten** (`src/ornek_kutuphane.py`) geliyor. Diskteki
  dosyayı elle düzeltmek işe yaramaz: bir sonraki üretimde geri silinir.
  **A48'de model kartlarında yaşanan tuzağın aynısı**, bu yüzden bilerek
  üretece kondu ve test diskteki ile üretecin ürettiğini alan alan
  karşılaştırıyor.
* **Yayınlanan altı sayfanın hepsinin** altbilgisi değişti. Eskiden
  "Ligand kütüphanesi CMNPD'dendir; kendi kullanım koşullarına bakınız"
  diyordu — okuyucuya hiçbir şey söylemeyen bir cümle. Artık lisansı
  adıyla, bağlantısıyla, ticari yasağıyla ve atıf DOI'siyle yazıyor.
  Kapak `python src/kapak.py --cikti docs --kok docs` ile yeniden
  üretildi; diff **tam olarak 13 satır**, yalnızca altbilgi.
* Beş hedefin `sonuc.html`'i aşama 7 yeniden koşturularak **üretilemedi**:
  `results/` ve `interim/` git dışı ve bu kopyada yok. Bu yüzden yeni
  metin **elle yazılmadı**, üretecin şablonundan birebir çekilip
  uygulandı; beş dosyanın da tam **565 bayt** büyüdüğü doğrulandı, yani
  hepsine aynı blok girdi. Test her koşumda sayfadaki metnin
  üreteçtekiyle **birebir aynı** olduğunu denetliyor.

#### A35'in öteki alt soruları: ikisi ölçüldü, biri açık kaldı

**"Doğrulanmayan" yedi lisans** aracın kendi deposundaki LICENSE
dosyasından okundu: RDKit **BSD-3-Clause**, Chemprop **MIT**, Gradio
**Apache 2.0**, Open Babel **GPL-2.0**, PLIP **GPL-2.0**, Meeko
**LGPL-2.1**. Altısı hafızadaki değerle uyuştu. **PDB yanlış çıktı:**
"herkese açık veri, atıf yeterli" yazıyordu, oysa resmen **CC0 1.0
Universal** — yani atıf hukuken zorunlu bile değil. İyi yönde bir
düzeltme.

**"Ham ChEMBL değerleri yayınlanıyor mu?"** Ölçüldü: **hayır.** Beş
hedefin yayınlanan **190 kolonunda** (5 × 38) tek bir ham IC50/Ki/pChEMBL
yok; molekül satırlarında hiçbir ChEMBL alanı yok. ChEMBL'den yayına
çıkan iki şey var, ikisi de ham veri değil: künyedeki `egitim_verisi`
(kaç molekülle eğitildiği, tek bir sayı: 4 215–9 676) ve referans ilacın
ChEMBL **kimliği** (`CHEMBL553` = erlotinib), yani bir ad.

**"SeaMDock"** projede gerçekten yok: bütün `.py`/`.md`/`.json`/`.html`
dosyalarında arandı, yalnızca not defterinin kendi iki satırında geçiyor.
Kullanılmayan aracın lisans yükümlülüğü olmaz; madde kapandı.

**Açık kalan ve kod yazarak çözülemeyen parça → A51.** Yayınlanan her
satır iki ShareAlike koşulunu yan yana koyuyor: `smiles` CMNPD'den
(NC + SA), `chemprop_pred` ChEMBL'le eğitilmiş modelden (SA, ticari
serbest). CC BY-SA 3.0 türetilmiş işin daha kısıtlayıcı bir lisansa
konmasına izin vermez. Bir modelin çıktısının eğitim verisinin
"türetilmiş işi" sayılıp sayılmayacağı **lisans metinlerinden okunamaz**;
bu, telif ile makine öğrenmesinin kesiştiği, henüz oturmamış bir konu.
Buraya uydurma bir cevap yazılmadı — A34/d'deki üniversite görüşmesine
eklendi.

#### Testler

Yeni süit **`tests/test_lisans.py` — 80 denetim.** Yalnızca "metin doğru
mu" demiyor; asıl işi **"metin yayınlanan sayfada gerçekten duruyor mu"**
sorusu, çünkü A48'de metin kaynakta düzelmiş, sayfada eski kalmış ve
kimse fark etmemişti. Yakaladığı **doğrulandı**: `docs/met/sonuc.html`
bilerek eskitildi, süit dört denetimi birden, dosyanın adını vererek
bildirdi.

Süit yazarken kendi kusurum çıktı: bir denetim `kl` değişkeni henüz
tanımlanmadan koşuyordu, yani **hep geçiyordu** — sahte bir denetim.
Doğru bölüme taşındı. (Kusur 39'un akrabası: koşmayan bir denetim,
geçen bir denetim gibi görünür.)

`tests/test_ornek_kutuphane.py` de 4 denetim büyüdü (künyedeki lisans
alanları) ve eskimiş docstring'i düzeltildi: "CMNPD'nin yeniden dağıtım
koşulu doğrulanmadı" diyordu, artık doğrulanmış durumda.

Tam paket: **30 süit, 2 892 kontrol, 0 başarısız.** (Bu iş sırasında
`main`'e başka bir oturum A46 ve A50'yi işlemişti; rebase edildi, iki
oturumun da kaydı korundu — çakışma yalnızca ikimizin de aynı yere not
yazmasındandı ve ikisi de tutuldu. A46 yeni bir süit getirdiği için
toplam 29 → 30 oldu.)

**A42 İKİNCİ KEZ GÖRÜLDÜ, burada.** Rebase sonrası ilk tam koşum
`2891 gecti, 1 kaldi` dedi; hemen sonraki temiz geçti ve **günlükler yine
üzerine yazıldı**, yani kanıt 21 Aralık'taki gibi yine kayboldu.
Ardından günlükler saklanarak iki koşum daha yapıldı, ikisi de temiz.
Tek yeni bilgi eleyici: başarısız koşumda **toplam denetim sayısı aynıydı**
(2891 + 1 = 2892), yani bir süit çökmedi ya da yarıda kalmadı — o olsaydı
toplam düşerdi. Kalan şey **tek bir denetim**. Bu, "zaman aşımı bir süiti
düşürdü" açıklamasını zayıflatıyor. A42 kapatılmadı; üstü de örtülmedi.
### 2.44 A44 KAPANDI: BBB MODELİNİN KÜNYESİ ARTIK SİTEDE (23 Aralık 2026)

**Sorun neydi.** Sitedeki tabloda "BBB olasılık" diye bir sayı vardı ve o
sayının nereden geldiği **hiçbir yerde yazmıyordu**: hangi veriyle eğitilmiş
bir modelden geliyor, ne kadar isabetli, hangi eşikle kullanılıyor. Aşama 2
bu künyeyi (`bbb_model_card`) kendi özetine yazıyordu ama **aşama 7 onu hiç
okumuyordu.** Üstelik P-gp ve hERG kendi kaynağını, eşiğini ve ölçülen
başarısını sitede yazıyordu — ve BBB bu projede **eleme yapan tek ADMET
ölçütü**. Yani en ağır sorumluluğu taşıyan sayı, en az şeffaf olandı.

**(a) Künye.** Sayfa artık şunu yazıyor: kaynak B3DB, 7 742 molekülle
eğitildi (6 193 eğitim / 1 549 test), bölme iskelet (Bemis-Murcko) 80/20,
girdi Morgan sayım parmak izi + 8 tanımlayıcı, ölçülen başarı ROC-AUC
0,9125 / dengeli doğruluk 0,8221 / MCC 0,6428, eleme eşiği p ≥ 0,50 ve bu
eşik bir **sözleşme**, bir ölçüm değil (0,50 yazı-tura noktasıdır). Hiçbir
sayı sabit yazılmadı; hepsi o koşumun kendi kartından geliyor. Kart yoksa
sayfa bunu söylüyor: "BBB model künyesi YOK... doğru söz 'bilinmiyor'dur."

**(b) %97,09 tavanı artık boru hattının içinde.** A44 açılırken ölçülen
çelişki (B3DB stereoizomerleri ayrı satır sayıyor, Morgan parmak izi onları
ayırt edemiyor) tek seferlik bir betikle hesaplanmış ve depoya alınmamıştı.
Şimdi `_celiski_olc()` olarak eğitimin içinde ve **her koşumda yeniden**
hesaplanıyor. Satırlar haslenerek gruplanıyor; `np.unique(axis=0)` 7 742 ×
2 056'lık matriste gereksiz pahalı olurdu.

Dokuz sayının dokuzu da eski ölçümle **birebir tuttu**: benzersiz girdi
3 975, çakışan 5 250 (%67,81), çelişkili 131 grup / 429 molekül (%5,54),
testte çelişkili 123, kaçınılmaz yanlış 45, tavan 0,9709. İki ayrı yoldan
aynı sayıya varmak, ikisinin de doğru olduğunun kanıtı.

Sayfa bunu yazarken yönü de söylüyor: çelişkili satırlar başarıyı
**şişirmez, DÜŞÜRÜR** — aynı girdiye zıt iki doğru cevap varsa model ikisini
birden bilemez. Yani "tavan" bir mazeret değil, ölçünün kendi sınırı:
%91'lik bir skoru %100'e giden yolun ortası sanmamak için gerekiyor.

**(c) Molekül başına yakınlık kolonu.** `bbb_yakinlik`, P-gp/hERG'in
kullandığı **aynı** makineden geliyor (`admet_modelleri.uygulanabilirlik`):
BBB eğitim seti zaten `bbb_training_set.csv` adıyla duruyordu ve paylaşılan
önbellekte de o dosya var, yani yeni bir makine yazmak gerekmedi. Kolonun
sayfaya ulaşması için aşama 6'da **iki ayrı listeye** eklenmesi gerekti
(rapor kolonları + aşama 2'den taşınan kolonlar); biri eksik kalsaydı kolon
sessizce boş çıkardı. Arayüzün iki görünümünde de yazıyor — A18: Arat
dışarıdan bakan bir kullanıcıdan az şey görmemeli.

Ölçülen: **166 / 201 molekül (%83) eğitim setindeki en benzer moleküle
0,3'ten uzak; yakınlık ortancası 0,224.**

**(d) ÖLÇERKEN BULUNAN YENİ ŞEY: pozitif kontrol BBB eğitim verisinin
İÇİNDE.** İlk koşumda "kütüphanenin en yakın molekülü" **1,0** çıktı. Oysa
A44'ün kendi ölçümü 0,80 diyordu, ve küçük bir kümede daha yüksek bir tavan
çıkması tuhaftı; bakmadan geçmedim. Sebep: 1,0 olan tek molekül
**Erlotinib, yani pozitif kontrol.** Onaylı bir ilaç olduğu için B3DB'nin
içinde duruyor. Kütüphanenin gerçek tavanı 0,80 (CMNPD4192) — maddedeki
sayı doğruymuş, benim özetim kontrolü kütüphaneye karıştırıyordu.

İki sonucu oldu:
1. Özet en yükseği artık **yalnızca kütüphane molekülleri** üzerinden
   hesaplıyor; kontrolün kendi yakınlığı ayrı bir alanda duruyor.
2. Sayfaya yeni bir paragraf eklendi: **kontrolün BBB olasılığı bir tahmin
   değildir** — modelin ezberinden gelebilir, adaylarınki gelemez. Bu yüzden
   tablodaki BBB sayıları kontrol ile adaylar arasında doğrudan
   kıyaslanmamalı. Docking ve konsensüs tarafındaki referans
   karşılaştırması bundan etkilenmiyor: orada ölçülen şey bağlanma, BBB
   değil. Bu cümle önemli, çünkü referans eşiği kontrolden hesaplanıyor.

**(e) A48'in tuzağı BBB kartında da vardı.** `train_bbb_model` de diskte
model+kart görünce kartın güncel olup olmadığını sormadan erken dönüyordu.
Yani karta eklediğim alanlar (çelişki ölçümü, sürüm) hiç görünmeyecekti —
A48'de aynı şey iki kez başıma geldi. `config.BBB_KART_SURUMU` tek kaynak
oldu: hem kartın içinde duruyor, hem paylaşılan önbelleğin parmak izinde.
Kart eskiyse model sessizce kullanılmıyor, uyarı verilip yeniden eğitiliyor.

**Ölçülen sonuç: hiçbir eski sayı değişmedi.**
- BBB modeli baştan eğitildi, kartın bütün sayıları birebir aynı: ROC-AUC
  0,9125, doğruluk 0,8199, dengeli doğruluk 0,8221, MCC 0,6428,
  7 742 / 6 193 / 1 549.
- Beş hedefin `veri.json` dosyalarında ortak kolon tanımlarının hiçbiri
  değişmedi, silinen kolon yok. 21 molekül satırının **hiçbir alanı**
  değişmedi; eklenen tek alan `bbb_yakinlik` (21 satırın 21'inde dolu).

**Bilerek YAPILMAYAN şey.** Maddedeki "ÖNERİ (karar verilmedi)" —
`load_bbb_dataset()`'te çelişkili grupları birleştiren/atan bir adım — bu
işte yapılmadı. Karar verilmemişti ve veriyi değiştirmek ölçüm sonuçlarını
da değiştirirdi. Bu iş yalnızca durumu **görünür** kıldı. Tavanı kaldırmak
isteyen için ölçüm artık hazır ve her koşumda yeniden hesaplanıyor.

**Testler.** `test_asama7.py` 273 kontrol (23'ü yeni): dört paragrafın
varlığı, sayıların **fikstürden** gelmesi (sabit site sayısı aranmıyor —
model değişince test yanlış yerde kırmızı yanmasın diye), kart yokken
dürüstlük cümlesi, kontrol paragrafı, kart sürümünün denetlenmesi.
`test_onbellek.py` 144 kontrol (4 yeni): parmak izinde kart sürümü, sürüm
artınca parmak izinin değişmesi, geri alınınca eski haline dönmesi.
Tam paket: 29 süit, **2 846 kontrol, 0 başarısız.**

### 2.45 A3 VE A4 KAPANDI: KAPININ GEREKÇESİ VE PROJE AMACI (23 Aralık 2026)

**A3'ÜN SORUSU.** Amaç beyin tümörü olduğu hâlde VEGFR2 koşumunda kan-beyin
bariyeri kapısı değil "ilaç benzerliği" kapısı kullanılmıştı. EGFR ve
c-MET'te bariyer kapısı vardı. Yani üç ana hedef aynı ölçütle elenmemişti ve
bunun **sebebi hiçbir yerde yazmıyordu**.

**KODDAN BULUNAN SEBEP (ölçüldü, tahmin değil).** Kapıyı seçen tek bir
işaret var: katalogtaki `cns`. `src/hedefler.py` içinde `kapi_modu` üç
satırlık bir kural — `cns` doğruysa `bbb`, değilse `ilac_benzeri`.
`src/config.py` bunu `BBB_GEREKLI` diye okuyor, AŞAMA 2 de ona bakıp ya
`bbb_rule_ok` ya `ilac_benzeri_ok` kolonundan eliyor. VEGFR2 satırında
`cns=False` yazıyordu; başka hiçbir yerde ayar yok, gizli bir mantık da
yok. **Kapıların bugünkü hâli:** bariyer kapısı — `egfr`, `ache`, `maob`,
`met`, `pdgfra`, `cdk4`, `cdk6`, `ca9`; ilaç-benzerliği kapısı — `vegfr2`,
`braf`, `abl1`, `cdk2`, `parp1`, `ca2`.

**KARAR: VEGFR2 YENİDEN KOŞULMADI, GEREKÇE YAZILDI.** Madde iki seçenek
sunuyordu (bariyer kapısıyla yeniden koş **ya da** farkı sitede açıkça
yaz). İkincisi seçildi, iki sebeple:

1. **Bilimsel sebep.** VEGFR2, tümör damarını döşeyen **endotel
   hücresinin kan tarafındaki** yüzeyinde çalışır. Molekülün hedefine
   ulaşması için beyin dokusuna geçmesi **şart değildir**. Glioblastomada
   damar sinyalini kesen bevasizumab bir **antikordur** — antikorlar sağlam
   bariyerden etkili biçimde geçemez (van Tellingen ve ark. 2015) — buna
   rağmen progresyonsuz sağkalımı uzatır (Le Rhun ve ark. 2019). Yani bu
   hedef kan tarafından erişilebiliyor. Bariyer kapısı koymak, geçerli
   adayları **haksız yere** elerdi. (İki olgudan bu sonucu çıkaran cümlenin
   **projenin kendi yorumu** olduğu, kaynakların olguları ayrı ayrı verdiği
   gerekçenin içinde yazıyor.)
2. **Pratik sebep.** Beş yayın koşumunun kendi klasörleri bu makinede artık
   YOK: WSL'de `~/OnkoSilico` altında yalnızca `pdgfra` ve `input` duruyor
   (bakıldı, 23 Aralık). Yani VEGFR2'yi yeniden koşmak baştan bir tarama
   demek, sayfayı yeniden üretmek bile değil.

**NE DEĞİŞTİ — GEREKÇE ARTIK VERİ.** `Hedef` tanımına iki alan eklendi:
`kapi_gerekce` (tek cümle: bu kapı neden) ve `kapi_kaynak`. On dört hedefin
**hepsi** dolduruldu. Üç kural kondu:

* Gerekçe **boş bırakılamaz gibi davranılıyor**: boşsa gösterilen metin
  "işaretin GEREKÇESİ yazılmadı" der. Boş hücre, okuyana "sebebi yok" ile
  "sebebini kimse yazmamış" farkını göstermez (aynı kural `gbm_rolu` için
  de işliyordu).
* Gerekçe bir **yayına atıf yapıyorsa** (içinde yıl geçiyorsa) `kapi_kaynak`
  **zorunlu**: `dogrula()` kaynaksızını reddediyor. Kaynağı gösterilmeyen
  bir cümle raporda literatür gibi görünür.
* CNS olmayan hedeflerin gerekçesi, beyne geçişin **ÖLÇÜLMEDİĞİNİ** söylemek
  zorunda (test bunu arıyor).

**NEREDE GÖRÜNÜYOR.** Metin **tek yerde** (katalogta) duruyor; şu beş yer onu
oradan okuyor, kendi kopyasını taşımıyor (A48'in dersi): AŞAMA 2'nin ekran
çıktısı ve koşum özeti, AŞAMA 6'nın raporu, AŞAMA 7'nin künyesi ("Bu kapı
neden" satırı) ve sınırlar bölümü, kapaktaki "Hedefler aynı kapıdan geçmedi"
uyarısı, arayüzün hedef kartı ile başlamadan önceki kutusu. Testler bu tek
kaynaklılığı ayrıca sınıyor (metnin ikinci bir kopyası kodda aranıyor).

**CANLI SİTEDE NE DEĞİŞTİ (yayınlandı).** Yayınlanmış sayfalar koşum
verisinden üretilir, veri de artık yok; bu yüzden iki yer **metin olarak**
güncellendi ve sonuç doğrulandı:
* `docs/vegfr2/sonuc.html` — sınırlar listesindeki cümle. Eskisi yalnızca
  "bu hedef CNS hedefi olmadığı için bariyer elemesi YAPILMADI" diyordu;
  yenisi gerekçeyi, kaynağı ve "bu sayfadaki sayılar bariyer kapısından
  geçmiş hedeflerin sayılarıyla aynı elemeden geçmiş sayılar değildir"
  uyarısını da söylüyor. Cümle elle yazılmadı: AŞAMA 7'nin kendi
  `yontem_metni()` fonksiyonundan üretilip sayfaya konuldu, yani bir sonraki
  yayın birebir aynısını yazacak.
* `docs/index.html` — yayınlanmış sayfalardan **yeniden üretildi** (katalog
  sırasıyla; sıra bozulursa bölümler yer değiştiriyor, ilk denemede bu
  oldu ve geri alındı). Kapaktaki uyarı artık "Açık iş: A3" demiyor,
  **kapının neden öyle seçildiğini** yazıyor.
* **Kanıt:** 682 satırın 682'si yerinde, yalnızca **2 satır** değişti ve
  ikisi de bu metin; hiçbir sayıya dokunulmadı (karakter karakter
  karşılaştırıldı).
* **HENÜZ CANLI OLMAYAN tek şey:** künyedeki "Bu kapı neden" satırı. O,
  sayfanın künye tablosunda duruyor ve ancak bir sonraki yayında çıkacak.

**A3'ÜN YAN BULGUSU → A52 AÇILDI** (aynı gün kapandı, §2.46). Kapılara tek tek bakınca iki hedef daha
göze battı: `braf` ve `parp1` kaynaklı bir glioblastoma gerekçesi taşıyor
ama bariyer kapısı KAPALI. İkisi de hücrenin **içinde** çalışıyor (BRAF bir
kinaz, PARP1 çekirdekte bir DNA onarım enzimi), yani oraya ulaşmak için
bariyerin arkasına geçmek gerekir — VEGFR2'nin gerekçesi bunlara uymaz.
İşaretler **değiştirilmedi**: bu bir kapsam kararı ve Arat'ın. Gerekçe
alanlarına durum açıkça yazıldı ("işaret gözden geçirilmeli — A52").

**A4: AMAÇ ARTIK BELGELERİN BAŞINDA.** README.md'nin en başına "AMAÇ: önce
glioblastoma" bölümü kondu: araç glioblastoma için; katalogtaki bütün
reseptörler beyin tümörü çalışacak araştırmacı için; başka hastalığa ilaç
aramak niyet değil; AChE ve MAO-B yalnızca nörolojik yan etki kontrolü için.
Üç rol (ana / eşlik eden / yan etki) ve **rolü kullanıcının seçtiği**
yazıldı. HEDEFLER.md'ye de aynı çerçeve ve "kapı sütunu ne demek" bölümü
eklendi. DEVAM.md'nin AMAÇ paragrafı üç rolü ve kapı gerekçesini anacak
biçimde güncellendi.
**Kataloğa "rol" alanı EKLENMEDİ, bilerek:** A19 rolün katalogta sabit
olmamasını, koşumdan önce kullanıcının seçmesini istiyor. Alan eklenseydi
rol yine koda gömülürdü. (A4 bunu "düşünülebilir" diye yazıyordu; sebebiyle
birlikte yapılmadı.)
**Yol boyunca düzeltilen bayat iki satır:** README "katalogda 10 hedef var
(9'unda referans ilaç)" diyordu; doğrusu 14 hedef, 13'ünde referans ilaç
(`cdk2` bilerek eşiksiz). Katalog listesi de dokuz anahtar sayıyordu, beşi
eksikti.

**TESTLER.** `tests/test_hedefler.py` +40 denetim (349 toplam): her hedefin
gerekçesi var mı, yayına atıf yapan gerekçenin kaynağı var mı ve DOI
geçiyor mu, CNS olmayan gerekçe "ölçülmüyor" diyor mu, gerekçesiz hedefte
metin "yazılmadı" diyor mu, kaynaksız atıf reddediliyor mu, JSON gidiş
dönüşü alanları koruyor mu, şablonda ve şablon açıklamasında alanlar var
mı, metnin ikinci bir kopyası kodda var mı. `tests/test_kapak.py` 109
denetim: "açık iş A3" denetimi, **gerekçe yazıyor mu** denetimiyle
değiştirildi (madde kapandığı için eskisi bayat bir iddia olurdu).
**Tam paket (commit'ten hemen önce):** 30 süit, **2987 denetim**,
0 başarısız.

**BU DAL İKİ KEZ MAIN'İN ÜZERİNE ALINDI** (rebase), çünkü iş sürerken
başka bir oturum main'e art arda commit gönderdi: önce A46 ile A50'nin
ilk kısmı, sonra A34/A35 (lisans), A42 (ikinci gözlem), A44 (BBB
künyesi) ve A50'nin ölçümü. Süit sayısı 28'den 30'a o yüzden çıktı; iki
yeni süit (`test_gecici_dizin.py`, `test_lisans.py`) onlarınki, 2987
denetimin bir bölümü de öyle. **Hiçbir satırları silinmedi.** Elle
birleştirilen dört yer: (1) DEVAM'da onların §2.42, §2.43 ve §2.44'ü
durdu, bu bölüm §2.45 oldu; (2) DUZELTILECEKLER'in C. KAYIT bölümünde
her iki oturumun kaydı da duruyor; (3) `src/07_yayinla.py`'nin künye
sözlüğüne ikisinin alanları da girdi — benim `kapi_gerekce`/`kapi_kaynak`
satırlarım ve onların `bbb_kart`/`bbb_uygulanabilirlik` satırları aynı
sözlükte yan yana; (4) **madde numarası çakıştı:** onlar da bir A51
açmıştı (iki "aynı lisans" koşulu), o main'de olduğu için benim yeni
maddem **A52** oldu — `src/hedefler.py`'deki iki gerekçe cümlesi,
DUZELTILECEKLER ve bu bölüm birlikte düzeltildi. Yayınlanmış iki sayfa
(`docs/vegfr2/sonuc.html`, `docs/index.html`) kendiliğinden birleşti ve
sonra elle denetlendi: onların BBB künyesi de benim kapı gerekçem de
sayfada duruyor.

İlk dal almadan önceki tam koşumda üç süit düşmüştü ve üçü de giderildi:
`src/config.py`'ye LF satır sonu karışmıştı (dosya CRLF; geri çevrildi),
`test_arayuz.py`'nin sahte config'i yeni `kapi_gerekcesi()` çağrısını
tanımıyordu (sahte güncellendi + iki yeni denetim), `test_docking_sinir.py`
ise süreye bakan bir denetimde yük altında kaymıştı — tek başına yeniden
koşuldu, 29/0 temiz; bu gözlem A42'ye yazıldı (o madde ikinci kez
görüldüğünü zaten yazmış, bu üçüncü gözlem).


### 2.46 A52 KAPANDI: `braf` VE `parp1` BARİYER KAPISINA ALINDI (23 Aralık 2026)

**Soru Arat'a soruldu, cevabı "önerdiğini yap" oldu.** A3 çalışılırken 14
hedefin kapısına tek tek bakılmıştı ve iki hedef göze batmıştı: `braf` ile
`parp1` ilaç-benzerliği kapısındaydı, yani adayların **beyne geçip
geçemeyeceği hiç ölçülmüyordu** — oysa ikisinin de hedefi hücrenin
içindedir. O gün bilerek değiştirilmedi, çünkü bu bir **kapsam kararıydı**
(aday havuzunu küçültür) ve karar Arat'ın. Cevap gelince yapıldı.

**NE DEĞİŞTİ.** `src/hedefler.py` içinde iki satır: `cns=False` →
`cns=True`. Başka hiçbir yerde ayar yok; A3'te ölçülmüştü, kapıyı seçen
tek şey bu işaret (`kapi_modu` → `bbb`). Yani AŞAMA 2 artık bu iki hedefte
`ilac_benzeri_ok` yerine `bbb_rule_ok` kolonundan eliyor, BBB
sınıflandırıcısı ve CNS MPO da devreye giriyor.

**GEREKÇELER KAYNAKLI YAZILDI** (kaynaksız yazılamazdı zaten: gerekçede
yıl geçiyorsa `kapi_kaynak` ZORUNLU, kod reddediyor).

* **BRAF.** Hedef hücre içinde bir kinaz; bu hedefin glioblastoma
  gerekçesi de kafatasının içindeki bir tümörü gösteriyor. Bariyerin
  aşılabildiği biliniyor: BRAF V600E taşıyan yüksek dereceli gliomda
  dabrafenib+trametinib hastaların **%33'ünde** yanıt verdi (Wen ve ark.
  2022, ROAR faz 2, doi:10.1016/S1470-2045(21)00578-7). Yani küçük
  moleküller bu hedefe kafa içinde ulaşabiliyor; kapı bir duvar değil,
  doğru ölçüt.
* **PARP1.** Hedef çekirdekte bir DNA onarım enzimi ve glioblastomada
  temozolomidin bıraktığı hasarı orada onarıyor. Burada engel **ölçülmüş**:
  fare glioma modellerinde yeterli beyin geçişi etkinliğin **ön koşulu**,
  ama bugüne dek geliştirilen PARP inhibitörlerinin **çoğu** bariyerdeki
  P-gp ve BCRP pompaları yüzünden beyne az geçiyor (de Gooijer ve ark.
  2018, doi:10.1021/acs.molpharmaceut.8b00742 — son yazar van Tellingen,
  VEGFR2'nin gerekçesinde de kaynak olan isim). Bu yüzden beyin tümörü
  için **özellikle** bariyeri geçsin diye tasarlanmış PARP1 inhibitörleri
  yapılıyor (AZD9574; Staniszewska ve ark. 2024,
  doi:10.1158/1078-0432.CCR-23-2094). İki kaynak da PubMed'den doğrulandı.

**ÖLÇMEDİĞİM ŞEY, GEREKÇEYE YAZILDI.** Kaynak "çoğu PARP inhibitörü" diyor,
bu projenin pozitif kontrolü **olaparibi tek tek ölçmüyor** — ve ben de
ölçmedim, çünkü bu hedef hiç koşmadı. Gerekçede aynen şu yazıyor:
olaparibin bu kapıdan geçip geçmediği hedef koşunca **görülecek**, geçmezse
bu bir yazılım hatası değil, bu ilaç sınıfının bilinen sorunudur. Bu cümle
bilerek konuldu: koşumda pozitif kontrol elenirse okuyan kişi bunun
beklenen bir sonuç olduğunu bilsin.

**BEDELİ DE YAZILDI.** Bariyer kapısı daha sert eliyor: ölçülen
kütüphanede bariyer kapısından ~%63, ilaç-benzerliği kapısından ~%80
molekül geçiyor. Yani bu iki hedefte aday havuzu küçülür. **Yayınlanmış
hiçbir sayı değişmedi**, çünkü iki hedef de hiç koşmadı — site yeniden
üretilmedi, üretilmesine gerek de yok.

**BELGELER.** `HEDEFLER.md` tablosunda iki satırın "kapı" sütunu
`ilaç-benzerliği` → `BBB` oldu, `parp1` satırının notuna değişiklik
yazıldı, ve kapı bölümüne değişikliğin öyküsü (sebep + bedel + yeni
dağılım) eklendi. **Kapı dağılımı artık 10 bariyer / 4 ilaç-benzerliği**
(`abl1`, `ca2`, `cdk2`, `vegfr2`).

**AÇIK UÇ KAPANDI.** A3 kapandığında iki hedefin gerekçesinde "işaret
gözden geçirilmeli — açık iş A52" yazıyordu; dürüsttü ama bekleyen bir
uyarıydı. Artık **hiçbir hedefin gerekçesinde böyle bir uyarı yok** ve
bunu bir denetim koruyor.

**TESTLER.** `tests/test_hedefler.py` yeni "10d) A52" bölümü, +17 denetim
(366 toplam): iki hedefin işareti, kapı modu, gerekçenin hedefin YERİNİ
söylemesi ("İÇİNDE" / "ÇEKİRDEĞİNDE"), kararın ve madde numarasının
anılması, havuzun küçüldüğünün yazılması, kaynakta DOI, hiçbir kapıda
bekleyen uyarı kalmaması, ve **10/4 dağılımı**. Son denetim bilerek sayıya
bakıyor: biri işareti sessizce geri alırsa ya da yeni hedef eklerse test
düşer ve belgelerin bayatladığı anlaşılır (A48'in dersi).

### 2.47 A53 KAPANDI: BBB EĞİTİM VERİSİNDEKİ ÇELİŞKİ ÇÖZÜLDÜ (23 Aralık 2026)

A44, BBB eğitim verisinde **aynı girdi satırına düşüp zıt etiket taşıyan**
429 molekül olduğunu ölçmüş ve bunu A53 olarak karara bırakmıştı. Arat
"önerdiğini yap" dedi (önerilen yol: çoğunluk etiketiyle birleştirmek).

**Uygulamadan önce sayıldı ve öneri olduğu gibi uygulanamadı:** 131
çelişkili grubun **66'sında çoğunluk yok** (berabere; 60'ı tam 1-1). Berabere
grupta "çoğunluk etiketi" diye bir şey olmadığı için orada etiket seçmek
etiket uydurmak olurdu. Bu yüzden melez politika uygulandı
(`src/02_bbb_admet.py` → `_celiski_coz()`): çoğunluğu olan 65 grupta
azınlıktaki **76 molekül** çoğunluk etiketine çekildi, çoğunluğu olmayan 66
grup (**150 molekül**) eğitimden çıkarıldı. Çelişkisiz ama çakışan gruplara
dokunulmadı — onları tek satıra indirmek, parmak izinin ayırt edemediği ayrı
molekülleri silmek olurdu (veri 3 975'e düşerdi) ve bu başka bir karar.

Eğitim verisi 7 742 → 7 592 molekül, kalan çelişkili grup 131 → **0**. Test
ROC-AUC 0,9125 → 0,9191; doğruluk 0,8199 → 0,8387; MCC 0,6428 → 0,6594;
ulaşılabilir tavan %97,09 → %100. **Bu yükseliş modelin iyileşmesi değil:**
etiketler uyumlulaştırıldı ve kararsız satırlar çıkarıldı. Sayfa bunu açıkça
yazıyor ("modelin iyileşmesi DEĞİLDİR", "düzeltmeden önceki koşumların
sayılarıyla doğrudan kıyaslanamaz") ve ne yapıldığını sayıyla söylüyor —
hiçbir molekül sessizce kaybolmadı.

Akışta **sıra değişti**: öznitelikler artık iskelet bölmesinden ÖNCE
hesaplanıyor, çünkü çelişki ancak girdi satırları üzerinden görülüyor ve
çözüm satır düşürebiliyor; bölme temizlenmiş veri üzerinde yapılmalı.
`config.BBB_KART_SURUMU` 2 → **3**, yani A48'in tuzağı (eski model + eski
kartın kendiliğinden kullanılması) burada da kapalı: eski kart görülünce
model yeniden eğitiliyor.

**Yan etki saklanmadı:** BBB olasılıkları değişince konsensüs sıralaması da
oynadı (yeri değişen molekül: EGFR 6, MET 5, MAO-B 11, AChE 13). Dört
hedefte de 1. sıra aynı kaldı; ilk beşin kümesi yalnızca AChE'de değişti.
VEGFR2'de BBB kapısı uygulanmadığı için hiçbir sayısı değişmedi.

Testler: `test_secim_gorunurlugu.py`'ye politikanın iki parçasını da
kilitleyen 12 yeni denetim (98/0), `test_asama7.py`'ye sayfa metnini
kilitleyen denetimler (278/0). Tam pakette **30 süit geçti, 1 kaldı**:
kalan süit `tests/test_is_kuyrugu.py` (öteki oturumun A43 işi) ve sebebi
BBB ile ilgisiz — alt süreç Windows kod sayfasıyla yazarken test UTF-8
bekliyor. O oturuma ölçümle birlikte bildirildi; dosyalarına dokunulmadı.
### 2.48 LİSANS SUİTİNİN KENDİ İNCELEMESİ: ÜÇ SAHTE DENETİM (23 Aralık 2026)

Arat derin incelemeyi istedi. `/code-review ultra` **çalışmadı**: 5 saatlik
kullanım sınırına takıldı (18:40'ta sıfırlanıyor), çok ajanlı inceleme hiç
başlamadı. Beklemek yerine inceleme elle yapıldı ve hedef olarak bir gün
önceki A34/A35 işi alındı — özellikle o iş için yazılan `tests/test_lisans.py`.

**Suit 80/80 geçiyordu ve üç denetimi sahteydi.** Üçü de iddia edilerek
değil, YAKALAMASI GEREKEN ŞEY BİLEREK BOZULARAK ölçüldü. Depoya
dokunmamak için deponun bir kopyası sıyırma klasöründe kuruldu ve bütün
deneyler orada yapıldı.

| Deney | Bozulan şey | Eski suit | Düzeltilmiş suit |
|---|---|---|---|
| 1 | NOTICE'te CMNPD ↔ B3DB lisansları takas | **80/0 geçti** | 2 hata |
| 2 | KAYNAK.json'a elle "999999 molekül, uydurma-dosya.sdf" | **80/0 geçti** | 2 hata |
| 3 | Altbilgiye masum bir 4. paragraf | **10 denetim sessizce kayboldu** | 88/0, hepsi koştu |
| 4 | Paragraf lisans bloğundan ÖNCE | geçti (doğru) | geçti (doğru) |
| 5 | Paragraf iki lisans paragrafının ARASINA | — | 5 hata |
| 6 | Yayınlanan sayfa eskitildi (A48 kazası) | 4 hata | 2 hata |

**a) NOTICE denetimi lisansı yanlış kaynağa yazılmış olsa da geçiyordu.**
`ad in n and lisans in n` diye bakıyordu: adın dosyanın bir yerinde,
lisansın da başka bir yerinde geçmesi yetiyordu, ikisinin AYNI SATIRDA
olması aranmıyordu. CMNPD ile B3DB'nin lisansları takas edilince, yani
NOTICE **"CMNPD: CC0 1.0"** — hiçbir yasak yok, kamu malı — dediğinde bile
suit 80/0 yeşil yanıyor ve "CMNPD lisansi (CC BY-NC-SA 4.0) yazili"
satırını basıyordu. Bu suitin var olma sebebi tam olarak bu hatayı
engellemekti. Düzeltme: NOTICE numaralı bloklara ayrılıyor, her kaynağın
lisansı KENDİ bloğunda aranıyor. Dördüncü satır da düzeldi: eskiden "PDB"
aranıyordu ve "CC0 1.0" ile eşleşmesi B3DB'nin satırından geliyor
olabilirdi; şimdi "RCSB" bloğunda "CC0 1.0 Universal" aranıyor.

**b) "KAYNAK.json üreteçten geliyor" denetimi dairesel.** Test, diskteki
değerleri (kaynak dosya adı, molekül sayısı, dosya listesi) üretece GİRDİ
olarak verip çıktısını yine diskle karşılaştırıyordu; girdiden türetilen
her alan tanımı gereği tutuyordu. Yanındaki açıklama ise "elle düzeltilmiş
bir KAYNAK.json burada yakalanır" diyordu — yanlış. Düzeltme: üreteç
BİLEREK başka girdiyle (`SAHTE-girdi.sdf`, 1 molekül) çağrılıyor; lisans
alanları girdiden bağımsız olduğu için yine birebir aynı çıkmalı, girdiye
bağlı alanlar ise sahte değeri göstermeli. Girdiye bağlı alanlar bu yolla
doğrulanamadığı için yerinde denetleniyor: dosya adı ve 4 269 sayısı
sabit olarak, dosya listesi ise klasördeki gerçek CSV'lerle karşılaştırılarak.
Ayrıca diske ELLE EKLENMİŞ fazladan alan da artık yakalanıyor.

**c) Asıl A48 denetimi kendi kendini kapatabiliyordu.** Altbilgi "tam 3
paragraf olacak" diye bakılıyordu ve `sablon_lisans` yalnızca o koşul
tutarsa doluyordu. Altbilgiye masum bir 4. paragraf eklenince on denetim
birden SESSİZCE yok oldu (80 → 71): beş sayfanın "birebir taşıyor"
denetimi ve şablonun dört içerik denetimi. Geriye kalan tek hata satırı
"4 paragraf" diyordu — onu okuyan kişi `== 3`'ü `== 4` yapar, suit yeşile
döner, koruma kalıcı olarak kapanmış olurdu. Düzeltme: paragraf sayısına
bakılmıyor; lisans işareti ("CC BY") taşıyan paragrafların ilkinden
sonuncusuna kadarki BİTİŞİK dilim alınıyor. Sonuna paragraf eklemek
denetimi kapatmıyor (Deney 3), araya eklenen ise dilime giriyor ve sayfa
eskimiş sayılıyor (Deney 5). Şablon çekilemezse denetim artık atlanmıyor,
PATLIYOR.

**Yol üstünde kapanan iki küçük iş.** Testte `hasattr(OK, "KLASOR")` diye
bir dal vardı; modülde o adda sabit YOK (adı `KLASOR_ADI`), yani dal hiç
çalışmıyordu — ölçüldü. Biri sabiti `KLASOR`'a çevirseydi yol GÖREL
olacak, depo köküne değil o anki çalışma klasörüne göre çözülecek, yani
test BAŞKA bir dosyayı denetleyebilecekti. Dal kaldırıldı, yol modülün
kendi sabitlerinden kuruluyor. Bir de denetim adında `disktekí` yazıyordu
(Türkçe olmayan harf); Windows konsolunda `disktek?` diye bozuk basılıyordu.

**Kapak sayfası da artık birebir denetleniyor.** Eskiden kapak için
yalnızca "metin geçiyor mu" diye bakılıyordu, yani kapak eskiseydi
anlaşılmazdı; şimdi `kapak.py`'nin lisans paragrafları da aynı yoldan
çekilip `docs/index.html` ile birebir karşılaştırılıyor.

**Yanlış alarm, rapora girmeden elendi.** `docs/<hedef>/index.html`
dosyalarının beşinde de lisans notu yok. Bakıldı: 13 satırlık "Taşındı"
yönlendirme sayfaları, içlerinde molekül verisi, SMILES veya CMNPD
kimliği yok — atıf yükümlülüğü doğurmuyorlar. Kusur değil.

**Başkasının işi doğrulandı.** Bu oturum çalışırken başka bir oturum
`main`'e üç commit işlemişti; biri ("A44: sayfalar yeniden üretildi")
bütün sonuç sayfalarını yeniden üretiyordu. Dünkü lisans altbilgisinin o
üretimden sağ çıkıp çıkmadığı ölçüldü: çıkmış, 88/88.

Suit 80 denetimden **88**'e çıktı. Ders tek cümleyle: *"80/80 geçti" hiçbir
şey ispatlamaz; bir denetimin işe yaradığı, ancak yakalaması gereken şey
bilerek bozulup ölçülerek anlaşılır.*


### 2.49 A54: A43'ÜN SÜİTİ WINDOWS'TA YARIM KOŞUYORDU (23 Aralık 2026)

Lisans incelemesi bitip tam paket koşturulunca, bir saat önce `main`'e inen
`test_is_kuyrugu.py` çöktü. Önce kanıtlandı ki kusur bu oturumun işinde
değil: commit'im o dosyaların hiçbirine dokunmuyor ve süit tek başına da
kalıyor; dosya `552c421` ile gelmiş. A43'ün kendi commit mesajı zaten
"Sonnet yazdı, Opus gözden geçirsin" diyordu.

**Node tarafı bu makinede bir kez bile koşmamış.** Modüller
`await import(path.join(KOK, "..."))` ile çağrılıyordu; Node'un hata
mesajı sebebi birebir söylüyor: Windows'ta mutlak yol geçerli bir
`file://` adresi olmalı, `C:\...` ise `c:` adlı bir şema sanılıyor.
Süit bunu "geçti" diye yazmıyordu — dürüstçe `[ATLANDI] ... uyum KOŞMADI`
diyordu — ama **81 Node denetimi ve D bölümünün tamamı hiç koşmamıştı**.
D bölümü bir şifreleme özelliğinin can damarı: Python'un şifrelediğini
tarayıcı modülü gerçekten çözebiliyor mu. `pathToFileURL(...).href`
eklenince (dosya zaten `node:url`'den içe aktarım yapıyordu, eksik olan
tek kelimeydi) **81 denetimin 81'i geçti** ve D bölümü ilk kez koştu:
*"PYTHON'un şifrelediğini TARAYICI modülü çözdü."* Yani A43'ün şifrelemesi
sağlammış; görünmezmiş.

**Süit bir `AttributeError` ile tamamen düşüyordu.** Son denetim
`src/hesapla_hedef_listesi.py`'yi `-I` ile çağırıp çıktısını utf-8 diye
okuyordu. `-I` (yalıtık kip) `PYTHONIOENCODING` gibi ortam değişkenlerini
**yoksayar**, bu yüzden çocuk süreç Windows'ta cp1254 ile yazıyor; betik de
`"_uretici"` satırında bir uzun tire basıyor (`—`, cp1254'te 0x97).
Okuma iş parçacığı `UnicodeDecodeError` ile ölüyor, `r.stdout` `None`
kalıyor, bir alt satırdaki `r.stdout.strip()` de süiti düşürüyordu.
Ölçüldü: çocuk süreç 4 831 bayt yazıyor, utf-8 olarak çözülemiyor,
`-X utf8` ile çözülüyor. Düzeltme `-X utf8`: bir **bayrak**, ortam
değişkeni değil, bu yüzden `-I` onu bastırmıyor.

Ders: **"ATLANDI" yazan bir denetim, geçen bir denetim değildir.** Süit
dürüstçe atladığını yazıyordu ama kimse okumuyordu, üstelik atlanan şey
özelliğin en önemli denetimiydi. Atlama, hata kadar görünür olmalı.

### 2.50 A58'İN KOD TARAFI: İŞÇİ ARTIK KİMLİĞİNİ SÖYLÜYOR (24 Aralık 2026)

A58 iki engel sayıyordu. **Birincisi Arat'ta** (Cloudflare'a şema 002 +
`wrangler deploy`; `wrangler` onun bilgisayarında ve hesabında, kod oturumu
yapamaz). İkincisi ve üçüncüsü kod işiydi; bu oturumda yapıldı.

**İşçinin istekleri kimliksizdi.** `src/is_isci.py` (A43'ün Colab işçisi)
sunucuya `urllib` ile gidiyor ve `user-agent` başlığını koymuyordu.
**Kusur 41** (21 Aralık, §2.33) tam olarak bunu ölçmüştü: Cloudflare,
Python'un varsayılan kimliğini (`Python-urllib/3.x`) bot sayıp **403
Forbidden** döndürüyor; `curl` geçtiği için sunucu sağlıklı görünüyor.
O gün `src/sunucu_istemci.py` düzeltilmişti, ama işçi **sonradan yazıldı**
ve aynı tuzağa girdi. Yani dağıtımdan sonra işçi ilk istekte 403 alıp işi
hiç bulamayabilirdi — ve hata mesajı "sunucuya ulaşılamadı" diyeceği için
sebep görünmeyecekti.

**Kimlik ikinci bir yere YAZILMADI.** `is_isci.py` değeri
`sunucu_istemci.ISTEMCI_KIMLIGI`'den (`OnkoSilico/1`) içe aktarıyor. Elle
ikinci bir sabit yazmak A48'in tam olarak ısırdığı kalıptı: aynı değer iki
dosyada ayrı durursa biri değişir, öteki unutulur. Başlıkta projenin
adından başka hiçbir şey yok ve olmayacak.

**Test metin araması YAPMIYOR.** Kaynakta `"user-agent"` aramak kusur
16'nın (ve 23 Aralık'ta üçüncü kez tekrarlanan kalıbın) ta kendisiydi:
arama, denetimin kendi açıklamasına çarpar. Bunun yerine `urlopen`
değiştirilip **isteğin kendisi** yakalanıyor ve başlığına bakılıyor. Dört
şey ölçülüyor: başlık var mı, Python'un varsayılanı değil mi, eski
istemciyle **aynı tek kaynaktan** mı geliyor, içinde kişisel bilgi var mı.

**`sunucu/package.json`** artık `sema002` ve `sema002-canli` betiklerini de
taşıyor; eskiden `sema-canli` yalnızca 001'i kuruyordu ve 002 elle
yazılmak zorundaydı.

**ÖLÇÜLDÜ:** `tests/test_is_kuyrugu.py` **142 → 147 denetim**, 0 başarısız.
Gerçek yerel Worker'a karşı koşan F bölümü (gerçek TCP, gerçek `is.js`) de
yeni başlıkla sorunsuz geçti, yani başlık eklemek var olan yolu bozmadı.

#### Dağıtım yapıldı ve 403 GERÇEK ÇIKTI (aynı gün, Arat dağıttı)

Yukarıda "403'ün gerçekten gidip gitmediği ölçülemedi" yazmıştım. Arat
şema 002'yi kurup `wrangler deploy` yaptı (2 sorgu, 4 satır yazıldı;
sürüm `54abe2e6`), ve ölçüm yapıldı.

**Dağıtım doğrulandı.** `/v1/durum` artık `is_kuyrugu` alanını döndürüyor:
`sifreli: true`, `aktif_is_tavani: 1000`, `aktif_is_sayisi: 0`. Sunucu boş
(0 oturum, 0 bayt, 8 GiB tavanın %0'ı).

**KUSUR 41 VARSAYIM DEĞİLDİ — aynı uca iki istek atıldı:**

| istek | kimlik | sonuç |
|---|---|---|
| eski işçi (kimliksiz) | `Python-urllib/3.x` | **HTTP 403 Forbidden** |
| yeni işçi | `OnkoSilico/1` | **HTTP 200** |

Sonra işçinin **kendi kodu** (`is_isci.Sunucu.yoklama()`) gerçek sunucuya
karşı koşturuldu — olmayan bir iş koduyla, yani sunucuda hiçbir şey
oluşturmadan ve R2'ye tek bayt yazmadan. Sonuç **HTTP 404 "Bu iş kodu
bulunamadı"**: istek Cloudflare'ı geçti, sunucu işi arayıp bulamadı. Aynı
uca kimliksiz atılan istek ise yine **403** verdi. Yani düzeltme
olmasaydı işçi Colab'da ilk istekte 403 alacak ve işi **hiç
bulamayacaktı**; kullanıcı yalnızca "sunucuya ulaşılamadı" görecekti.

**A58'in iki engeli de kalktı.** Madde kapandı.

**HÂLÂ DENENMEYEN.** Uçtan uca yol: gerçek tarayıcıdan molekül yükleyip iş
bırakmak, eşleştirme dizesini gerçek Colab'a yapıştırmak, taramanın koşup
sonucun sayfaya dönmesi. Bu ölçüm yalnızca **işin alınma tarafının**
Cloudflare'ı geçtiğini gösteriyor, taramanın koştuğunu değil. Sayfalardaki
ÖNİZLEME uyarıları bu yüzden **kaldırılmadı**.

### 2.51 SONUÇ EKRANI: SAYFA ARTIK TAM RAPORU GÖSTERİYOR (A57/4, 24 Aralık 2026)

Bugüne kadar iş bitince sayfada tek bir tablo ve bir "indir" düğmesi
vardı. Oysa işçinin bıraktığı zip zaten her şeyi taşıyordu — rapor sayfası,
grafikler, bütün tablolar — kimse göstermiyordu.

**En önemli karar: sonuçtan da KOD değil VERİ alıyoruz.**
Pakette aşama 7'nin ürettiği `site/index.html` hazır duruyor. Onu bir
çerçeveye (iframe) koymak en kolay yoldu ve **seçilmedi**:

1. O HTML sunucudan geliyor. Şifreli geliyor ve anahtarı yalnızca kullanıcı
   biliyor, ama eşleştirme dizesini ele geçiren biri sonuç blobunu
   *değiştirebilir*. O zaman `onkosilico.me` adresinin altında, sayfanın
   ortasında, başkasının yazdığı bir HTML çalışırdı.
2. Betiksiz (sandbox) göstermek de çözüm değil: o sayfanın tablosunu
   JavaScript çiziyor, yani betiksiz çerçevede tablo **boş** çıkardı. Boş
   tablo bu projede daha önce üç kez "sonuç yok" diye okundu (kusur 35).

Bunun yerine sayfa raporu **kendi koduyla**, paketteki `site/veri.json`'dan
çiziyor. Bu, A43'ün *"işe KOD değil VERİ gider"* ilkesinin ters yönü:
sonuçtan da kod değil veri alıyoruz. Kaybedilen bilgi yok — `veri.json`
39 sütunu ve tam künyeyi zaten taşıyor.

**Ekranda ne var:** "Bu koşum nasıl yapıldı" künye tablosu (hedef, ön eleme
kapısı ve *neden o kapı*, kütüphane sayıları, redocking — atlandıysa
"protokol doğrulanmadı" diye —, referans ilaç, ML modeli, GNINA atlandıysa
sebebi, sıralama ölçütü, konsensüs bileşenleri, yan hedef taraması ve BBB
model künyesi: kaynak, molekül sayısı, bölme biçimi, ROC-AUC, eşik);
39 sütunlu aday tablosu (★ referanstan iyi bağlanan, ⚠ yan hedef uyarısı;
üç süzgeç: yalnızca referanstan iyiler / yan etki uyarılılarını gizle /
arama); paketteki bütün grafikler; `results/*.csv` için tablo seçici.

**Yeni dosya:** `docs/hesapla-sonuc.js` — paketi açıp veriye çeviren saf
modül: ağ isteği yapmaz, anahtara dokunmaz, DOM'a yazmaz. Çizim
`hesapla.js`'de ve her metin `textContent` ile yazılıyor.
`docs/hesapla-dosya.js`'deki ZIP okuyucu ikiye bölündü (`zip_dizini` +
`zip_ver`) ve yeni modül onu kullanıyor: ikinci bir ZIP okuyucu yazsaydık
biri sessizce eskirdi (A48'in dersi).

**CSP değişti:** `img-src blob:` eklendi — grafikler blob adresinden
görünüyor, `default-src 'none'` onları da engelliyordu. `data:` bilerek
verilmedi; `frame-src` hiç verilmedi, çünkü çerçeveye bir şey konmuyor.

**ÖLÇÜLDÜ — gerçek tarayıcıda, gerçek bir paketle.** Yerel Worker + işçi
taklidi + **gerçek EGFR çıktıları** (766 KB: `site/veri.json`, 10 grafik,
2 tablo). Künye 14 satır; aday tablosu 21 satır × 40 sütun; "yalnızca
referanstan iyiler" süzgeci 21 → 5 (★ işaretleriyle tutarlı); arama
"CMNPD" → 20, "erlotinib" → 1, SMILES parçası → 11; 10 grafiğin hepsi
gerçekten yüklendi; tırnaklı SMILES (`C(=O),N`) bozulmadan okundu; CSP
denemesinde blob resim geçti, dış adres ve `data:` engellendi; konsolda
yeni hata yok.

**Bakarak bulunan iki kusur, düzeltildi.** Birincisi: 40 sütunlu tablo
sayfa genişliğine sıkışıyor, başlıklar harf harf alt alta diziliyor ve
tablo okunmuyordu. Hiçbir şey çökmediği için **yalnızca bakarak** görülür;
`white-space:nowrap` + yatay kaydırma ile düzeldi (tablo 1161 px'den
8779 px'e çıktı). İkincisi: süzgeç ayraçları (`·`) sarınca kendi satırlarına
düşüp boş nokta gibi görünüyordu.

**NE ÖLÇÜLMEDİ:** gerçek Colab'da koşan gerçek bir işçinin bıraktığı paket.
Buradaki paket gerçek EGFR çıktılarından elle kuruldu; tarama koşmadı.
Uçtan uca deneme hâlâ yapılmadı, ÖNİZLEME uyarıları duruyor.

**A57/4'ten geriye kalan: 3B poz görüntüleyici.** Bu yalnızca sayfa işi
değil — en iyi pozlar sonuç paketine hiç girmiyor (`src/is_isci.py`,
`PAKET_KLASORLERI = ("site", "results", "logs", "figures")`; `docking/`
yok). Önce işçinin o üç küçük dosyayı (en iyi pozlar SDF, yerleştirme
kutusu, temizlenmiş reseptör) pakete koyması, sonra sayfaya bir
görüntüleyici gerekir; paket büyür. Karar Arat'ta.

**Yeni ölçüm aleti:** `sunucu/test/sonuc_paketi.test.mjs` — elle bir ZIP
kurup `paketi_ac`'ı gerçekten koşturuyor (19 denetim). Metin araması
yapmıyor: "paketten gelen HTML geri dönmüyor" denetimi çıktının
*kendisine* bakıyor, kodun yorumuna değil (kusur 16'nın dersi).
`tests/test_is_kuyrugu.py` 147 → 183 denetim.

### 2.52 DEVAM PAKETİ: COLAB KAPANIRSA İŞ BAŞTAN KOŞMUYOR (A57/5, A40/8-c, 24 Aralık 2026)

Ücretsiz Colab oturumu uyarısız kapanabiliyor (en fazla 12 saat, boşta
kalınca daha erken; süreleri Google yayımlamıyor). Bugüne kadar kapanırsa
**bütün iş baştan koşuyordu** — en uzun adım olan yerleştirme tek başına
saatler sürüyor.

Artık işçi **her aşamadan sonra** sunucuya küçük, şifreli bir devam paketi
bırakıyor (`PUT /v1/is/KOD/ara`). Aynı eşleştirme dizesiyle açılan yeni bir
Colab onu indirip açıyor ve kaldığı aşamadan sürüyor.

**Devam kodu ayrı bir şey DEĞİL.** A40 madde 8-c kısa bir "devam kodu"
öngörüyordu. Bu yolda o kod zaten elde: eşleştirme dizesinin kendisi, ve iş
zaten sunucuda 7 gün duruyor. İkinci bir kod üretmek kullanıcıya
ezberlenecek ikinci bir sır vermek olurdu.

**Neden sunucu, Drive ya da indirme değil.** A40 üç katman sayıyor ve
8-c'yi *"kullanıcıdan hiç izin istemez"* diye tarif ediyor. Drive her
oturumda izin penceresi açar; tarayıcıdan indirme sekmenin açık kalmasını
ister. Sunucu yolu kullanıcıdan hiçbir şey istemiyor. Karar A41'de zaten
verilmişti; engel Cloudflare hesabının olmamasıydı, o da aşıldı.

**ÖLÇÜM TASARIMI DEĞİŞTİRDİ.** Gerçek koşum ağaçlarında devam paketi 9–11
MB zip çıkıyordu. İçine bakınca `docking/` klasörünün %94'ünün iki alt
klasör olduğu görüldü: `plip/` 19 MB, `complexes/` 10 MB. İkisi de **aşama
5'in ürettiği** şeyler — `05_rescoring.py` `docking_poses_best.sdf`'i
okuyup onları yazıyor, yani devam etmek için gerekmiyorlar. Pahalı olan
yerleştirmenin kendi çıktısı yalnızca ~1 MB:

| hedef | tam paket | yalın paket |
|---|---|---|
| egfr | 9,2 MB | **3,8 MB** |
| ache | 11,1 MB | **3,5 MB** |
| maob | 10,9 MB | **3,4 MB** |

`interim/` **bilerek tam tutuldu.** İçinin çoğu (ChEMBL etkinlik verisi,
ADMET eğitim kümeleri) herkes için aynı ve yeniden indirilebilir, yani
atmak cazipti. Atılmadı: hangi aşamanın hangi ara dosyayı istediği
`ASAMA_GIRDILERI`'nin kapsamadığı yerlerde de olabilir ve eksik bir dosya
devamı **sessizce kıran** bir hata olurdu. Sıkışınca ~2 MB. `docking/yarim/`
(kısmi kayıtlar) da pakette: yarım kalan aşamanın yarısı da korunuyor.

**Hangi aşamadan sürüleceği DİSKE bakılarak bulunuyor**
(`devam_paketi.devam_edilebilir_asamalar`), paketin kendi iddiasına göre
değil. Paket "aşama 4 bitti" dese bile dosyalar yoksa oradan devam etmek
sessizce çökerdi.

**Hata işi düşürmez.** Devam paketi bir kolaylıktır: yazılamazsa tarama
aynen sürer, yalnızca kapanma hâlinde baştan başlanır. Saatlerce koşan bir
işi bir yedekleme hatası yüzünden öldürmek yanlış olurdu. Sessiz de
kalmıyor: sebep ekrana ve `ozet.uyarilar`'a yazılıyor. Başka bir hedefin
paketi **sessizce kullanılmıyor**.

**Yolda iki kusur bulundu ve düzeltildi.** Birincisi: bir işin toplam
boyutu `is.js`'te **üç ayrı yerde** elle toplanıyordu
(`girdi + ozet + sonuc`); dördüncü blob eklenirken biri unutulsaydı tavan
sessizce yanlış sayardı. Artık `toplam_boyut()` BLOB tablosundan türetiyor
(A48'in dersi). İkincisi: test ortamı şema listesini elle tutuyordu; 003
eklenince güncellenmesi unutulsaydı testler **eksik bir şemaya karşı**
koşup "geçti" derdi. Artık `sunucu/semalar/` klasöründen okunuyor.

**ÖLÇÜLDÜ — gerçek Worker koduna karşı, gerçek HTTP üzerinden.** Çalışma
ağacı kuruldu → paket bırakıldı → sunucudaki baytların **düz zip olmadığı**
(şifreli) görüldü → ağaç **silindi** → yeni bir işçi indirip açtı →
dosyalar geri geldi → devam edilecek aşama diskten doğru bulundu. Ayrıca
ağır `plip/`/`complexes/` pakete girmedi, kısmi kayıtlar ve pozlar girdi,
başka hedefin paketi reddedildi ve sebebi yazıldı, paket yokken çökmedi.
`test_is_kuyrugu.py` 183 → 210, Worker süiti 93 → 103.

**NE ÖLÇÜLMEDİ:** gerçek Colab'da oturumu bilerek kapatıp devam etme.
A40'ın kendi kuralı bunu şart koşuyor, bu yüzden **A40 kapanmadı**.

#### DAĞITILDI VE CANLI SUNUCUDA ÖLÇÜLDÜ (aynı gün)

Şema 003 canlı D1'e uygulandı ve Worker dağıtıldı (sürüm
`655db08e-6718-4f21-b365-24cccef96421`; öncesi `54abe2e6`). Dağıtım iki
tuzak gösterdi, ikisi de buraya yazılıyor:

1. **Komutlar `sunucu/` klasöründe koşar.** Depo kökünde `npm run
   sema003-canli` "package.json yok" diye düşüyor; ardından gelen `npx
   wrangler deploy` de kökte yapılandırma bulamadığı için **yeni ve
   alakasız bir Worker kurmayı** öneriyor (`denizel-tarama`, Static,
   `docs`). Onaylansaydı canlı sunucunun adresine boş bir sayfa geçerdi.
2. **`npx` bu bilgisayarın PowerShell'inde engelli:** "running scripts is
   disabled on this system" (yürütme kuralı). Dağıtım Git Bash'ten yapıldı.

Şema komutu "veritabanı kısa süre sorgu alamayacak" diye onay soruyor; `-y`
bayrağı bunu atlıyor. Bayrak `package.json`'a EKLENMEDİ: canlı veritabanına
yazan bir komutun onay sorması bilerek duruyor, kaldırmak Arat'ın kararı.

**CANLI SUNUCUDA ÖLÇÜLDÜ, okumakla yetinilmedi.** Şema, yarıda kesilen bir
onay sırasında koştu; sütunun `PRAGMA table_info` ile görünmesi bu yüzden
yeterli sayılmadı. Önce ucun varlığı: var olmayan bir iş kodunda `GET
/v1/is/KOD/ara` **"Bu iş kodu bulunamadı"** diyor — yani istek yeni koda
ulaşıyor; olmayan bir uç ise **"Böyle bir uç yok"** diyor, yani iki durum
gerçekten ayırt edilebiliyor (eski kodda `ara` ikincisini verirdi). Sonra
uçtan uca: iş açıldı (yanıtta `tavanlar.ara: 20000000` geldi), 64 baytlık
paket yazıldı (HTTP 200), künye `ara_boyut: 64` döndü — **yeni D1 sütunu
gerçekten yazılıyor** —, paket birebir aynı baytlarla geri indi, sayfanın
yazma belirteciyle `ara` okunmak istendiğinde **403** alındı (paketi
yalnızca işçi okuyabiliyor), iş silindi ve ardından 404 geldi. Canlı
sunucuda hiçbir kalıntı bırakılmadı.

### 2.53 KENDİ HEDEFİNİ EKLEME: SAYFA ARTIK KATALOG DIŞINA ÇIKABİLİYOR (A57/6, A27, 24 Aralık 2026)

Gradio arayüzünde A27 ile gelen "kendi hedefini ekle" formu yeni sayfada
yoktu; artık var. Form: kısa ad, ChEMBL kimliği, PDB kimliği, gen, tam ad,
"bu hedef beyinle ilgili" kutusu, glioblastomadaki rol + kaynağı; "Daha
fazla" içinde ko-kristal ligandın HET kodu, zincir ve referans ilaç (ad,
SMILES, ChEMBL). "Doğrula ve ekle" deyince hedef seçicinin sonuna
**"kendi eklediğin hedef (doğrulanmamış)"** etiketiyle giriyor.

**SINIR DELİNMEDİ — ve bu, bu maddenin asıl işi.** A43'ün kuralı: işe
**kod değil veri** gelir. Kendi hedefini eklemek ilk bakışta bunu zorluyor,
çünkü "hedef" demek bir ChEMBL ve bir PDB kimliğinden veri indirmek demek.
Çözüm: giden şey bir yol, dosya ya da **adres değil** — yalnızca kimlik ve
metin. Adresi kullanıcı değil projenin kendi kodu kuruyor
(`https://files.rcsb.org/download/<PDB>.pdb` kalıbı `src/hedefler.py`'de
sabit), doğrulanmış 4 karakterlik kimlikle.

`hedef` alanı **hâlâ** bir yol olamaz: anahtar `^[a-z0-9][a-z0-9_-]{0,31}$`
kalıbına uymak zorunda, çünkü bu ad bir **klasör adı** olarak kullanılıyor.
`ozel_hedef` göndermek bunu gevşetmiyor.

**Doğrulama İKİ KERE YAZILMADI.** İşçi kendi denetimini yazmıyor;
`hedefler.formdan()` çağırıyor, yani komut satırındaki
`--hedef hedefim.json` yolunun kullandığı **aynı** doğrulama
(`Hedef.dogrula`). Sayfadaki kalıplar da `hedefler.py`'den birebir kopya ve
bunu söyleyen bir yorum taşıyor. Ayrışırlarsa sayfa, işçide reddedilecek bir
tanımı "eklendi" diye gösterir — bu yüzden ikisi birlikte değişmeli (A48).

**Doğrulanan tanımı işçi KENDİ yazıyor:** `<kök>/ozel_hedefler/<anahtar>.json`.
Aşamalara verilen `--hedef` değeri o dosyanın yolu; dışarıdan gelen bir yol
hiçbir zaman açılmıyor. Ortam değişkeni de aynı değeri taşıyor: bayrak
ortamı zaten eziyor, ama ikisi **farklı** şey söylerse bayraksız çalışan bir
yardımcı betik sessizce başka bir hedefe bakardı.

**Katalog + özel birlikte gelirse iş REDDEDİLİYOR.** Hangisinin geçerli
olduğu belli değil; sessizce birini seçmek yanlış bir koşum üretirdi.

**Sürüm neden artmadı:** alan isteğe bağlı. Bunu bilmeyen eski bir işçi
`ozel_hedef`'i görmezden gelir, ama `hedef` katalogda olmadığı için işi
**açıkça reddeder** — sessizce yanlış bir hedefte koşmaz. Gürültülü bir
hata, sessiz bir yanlıştan iyidir.

**YENİ DOSYA: `docs/hesapla-hedef.js`.** Doğrulama `hesapla.js` içinde
bırakılmadı: o dosya tepe seviyesinde `location`a dokunduğu için Node'da
import edilemiyor, yani orada kalsaydı yalnızca "şu dize kaynakta var mı"
diye bakılabilirdi. Kusur 16'nın dersi tam olarak bu. Ayrı, **saf** bir
modül (DOM yok, ağ yok, şifre anahtarı yok) olduğu için gerçekten
koşturuluyor: `sunucu/test/ozel_hedef.test.mjs`, 58 denetim.

**KENDİ KODUMDA BİR KUSUR BULUNDU.** Kısa addan üretilen klasör adı
`"Çöğüşİı"` için `cogusi-i` çıkıyordu. Sebebi: JavaScript'te
`"İ".toLowerCase()` tek harf değil, `i` + U+0307 (birleşen nokta) veriyor;
o nokta harf/rakam olmadığı için tireye dönüyordu. Artık noktalı/noktasız
i'ler **küçültmeden önce** çevriliyor, kalan işaretler NFD ile ayrılıp
atılıyor. Bu, metin aramasıyla değil **koşturarak** bulundu.

**DÜRÜSTLÜK.** Katalogdaki 14 hedefin yerleştirme protokolü redocking ile
doğrulanmıştır; kullanıcının eklediğininki **doğrulanmadı**. Bu dört yerde
yazılı: formun başında, seçicinin etiketinde, hedef uyarı kartında ve
`ozet.uyarilar` içinde. Aşama 4 redocking denetimini geçemezse koşum
**durur**. Kaynaksız rol reddediliyor; kimlik verilip SMILES verilmeyen
referans ilaç da. Katalogdaki bir anahtarla çakışan ad **üstüne yazmıyor**.
Gizlilik bölümüne yeni madde: kimlikler de şifreleniyor, ama *kullanıcının
kendi işçisi* ChEMBL ve RCSB'ye bu kimliklerle gidiyor — hangi hedefe
bakıldığı **o iki siteye** görünüyor (katalog hedeflerinde de böyle).

**Hedef tanımını .json dosyasından yükleme GELMEYECEK** (bilerek): işçinin
dışarıdan gelen bir dosyayı/yolu açması kuralı delerdi. Aynı alanların
hepsi formda var.

**UÇTAN UCA ÖLÇÜLDÜ:** gerçek tarayıcıda form dolduruldu → iş bırakıldı →
yerel Worker'a gitti → Python'da çözüldü → işçi doğrulamasını geçti → işçi
tanım dosyasını kendi kökünde yazdı → `hedefler.coz` o dosyadan hedefi
okudu → PDB adresi projenin kendi kalıbından kuruldu. Enjeksiyon
denemeleri (`/etc/passwd`, `../../hedefim.json`, `CHEMBL; rm -rf /`,
`http://kotu/x`, `../x`) reddedildi.

**NE ÖLÇÜLMEDİ:** kendi eklenen bir hedefte **gerçek** bir tarama
(ChEMBL/PDB indirme, redocking denetiminin gerçekten çalışması). Gerçek bir
Colab koşumu gerekiyor; A40'ın uçtan uca denemesi hâlâ açık.

### 2.54 İLK GERÇEK UÇTAN UCA DENEME: AŞAMA 0'DA DURDU (Kusur 44, 24 Aralık 2026)

Arat siteden (<https://onkosilico.me>) gerçek bir iş bıraktı: hedef EGFR, 10
moleküllük hazır deneme kümesi, hızlı kip, GNINA kapalı; işçi defteri kendi
Colab'ında koştu. **Taşıma zinciri baştan sona İLK KEZ çalıştı** ve bu
sunucudan ölçüldü: sayfa molekülleri şifreleyip yükledi (`girdi_boyut: 1241`),
sunucu kabul etti, Colab'daki işçi işi buldu, kimliğini doğrulattı, içeriği
**kullanıcının kendi Colab'ında** çözdü, koştu ve hatasını şifreleyip geri
bildirdi (`ozet_boyut: 960`). A43'ün bütün şifreleme düzeni ve 24 Aralık'ta
dağıtılan sunucu ayakta çıktı.

**Ama iş aşama 0'da durdu.** Sayfanın "Durum" kutusundaki (yani işçinin
bildirdiği) metin: `Asama 0: 00_setup.py cikis kodu 1`, son satırlarında
`Bilesik kutuphanesi dosyasi bulunamadi` ve `ASAMA 1 CALISMAZ — molekul
kutuphanesi YOK`.

#### Kusur 44 — aşama 0'ın girdi kapısı kendi bayrağını unutmuştu

Sıra bilerek şöyle (`src/is_isci.py`): **önce aşama 0, sonra moleküller.**
Sebebi sağlam — RDKit'i aşama 0 kuruyor, yani SMILES'ların gerçekten
okunabildiği ancak ondan sonra bilinir; işçi bu yüzden molekülleri aşama
0'dan **sonra** `<kök>/input/is_kuyrugu_molekulleri.smi` dosyasına yazıyor.

`00_setup.py`'de bu ayrımı yapmak için zaten bir bayrak vardı:
`--girdi-gerekli`. Yardım metni ve A30 yorumu açıkça şöyle diyor: bayrak
yalnızca ardından aşama 1+ gelecekse verilir, "sadece kurulum yap" diye
çağıran **engellenmez, çünkü orada dosya daha sonra yükleniyor**. Erken
denetim (`:546`) bayrağa gerçekten bakıyordu. Ama:

* `ready = not zorunlu and bool(bin_ok.get("vina", True)) and girdi_var`
  — bayrağa **hiç bakmıyordu**,
* eksiklik raporundaki `if not girdi_var:` da bakmıyordu,
* ve dosya `sys.exit(0 if ready else 1)` ile bitiyordu.

Yani bayrağın "engellenmez" dediği çağıran da çıkış kodu 1 alıyordu. İşçi
sıfırdan farklı her çıkış kodunu `AsamaHatasi` sayıyor, dolayısıyla iş tek
molekül taranmadan düştü.

**İkinci kurban: komut satırı.** Aynı dosya ekrana
`Paketleri kurmak icin: python src/00_setup.py --install-deps` yazıyor; o
komutu kütüphanesiz koşturan herkes de 1 alıyordu. Yani kusur yalnızca iş
kuyruğunu değil, kodun kendi önerdiği kurulum adımını da vuruyordu.

**Düzeltme: İKİ AYRI SORU, iki ayrı cevap.** Kusur, bu iki sorunun tek bir
değişkende birleştirilmiş olmasıydı:

* **`ready` — OLGU:** "aşama 1 **şu an** koşabilir mi?" Kütüphane bu hesaba
  **girmeye devam ediyor**; A30'un 18 Aralık'ta ölçtüğü kusur bunu
  gerektiriyor. **Değişmedi.**
* **Çıkış kodu — KARAR:** "**bu çağrı** düşmeli mi?" Kütüphanesi olmayan ama
  `--girdi-gerekli` **demeyen** çağıran düşmemeli; dosyayı bu aşamadan sonra
  koyacağını zaten söylemiş oluyor.

Kod:

    kutuphane_bloklar = (not girdi_var) and args.girdi_gerekli
    ortam_tamam = not zorunlu and bool(bin_ok.get("vina", True))
    ready = ortam_tamam and girdi_var            # OLGU (A30, degismedi)
    bu_cagri_gecti = ortam_tamam and not kutuphane_bloklar   # KARAR
    ...
    sys.exit(0 if bu_cagri_gecti else 1)

Ortak koşul (`ortam_tamam`) tek yerde duruyor (A48); eksiklik raporundaki
"ASAMA 1 CALISMAZ" satırı ve ekranın son satırları da `kutuphane_bloklar`'ı
okuyor. Kusur tarifte değil, **olguyla kararın aynı değişkende
birleştirilmesindeydi**.

**İLK DÜZELTMEM FAZLASINI YAPMIŞTI, VE ONU VAR OLAN BİR DENETİM YAKALADI.**
Önce `ready`'yi de değiştirmiştim (`ready = ... and not kutuphane_bloklar`).
Tam paket bunu `test_asama7.py`'deki A30 denetimiyle düşürdü: *"girdi dosyasi
artik 'ready' hesabina giriyor"*. O denetim bir **metin araması**
(`"and girdi_var" in _s0`) — yani kusur 16'nın yasakladığı biçimde yazılmış —
ama **haklıydı**: A30'un olgusunu korumak gerekiyordu. Denetimi gevşetmek
yerine düzeltmeyi daralttım; o denetim şimdi dokunulmadan geçiyor.

**Dürüstlük korundu:** özete `girdi_kutuphanesi_var` hâlâ ham olguyu
yazıyor. Kapıyı gevşetmek, olguyu gizlemek değil. Kütüphane yokken ve bayrak
verilmemişken ekran artık "KURULUM EKSİK" demiyor; "kütüphane HENÜZ yok,
çağıran onu bu aşamadan SONRA koyacak" diyor — kullanıcıyı olmayan bir
hatayı aramaya göndermesin.

**NASIL ÖLÇÜLDÜ.** `tests/test_is_kuyrugu.py`'ye D5 bölümü: 19 denetim,
süit 240 → 259. Denetimler **AST ile** yazıldı, metin aramasıyla değil
(kusur 16'nın dersi). Sebebi: aşama 0 bu bilgisayarda hiç koşmuyor —
Windows'ta AutoDock Vina yok, betik en başta çıkış kodu 2 ile reddediyor
(ölçüldü) — ve WSL'de de koşamıyor, çünkü `common.py` en başta numpy'ı içe
aktarıyor, o da orada kurulu değil (ölçüldü). Denetimlerin kusuru
**gerçekten yakaladığı** ayrıca ölçüldü: aynı denetimler düzeltmeden önceki
dosyaya uygulandığında **altıdan beşi kalıyor** (`kutuphane_bloklar` ataması
yok, `bu_cagri_gecti` ataması yok, çıkış kodu ona bağlı değil, çıkış kodu
hâlâ `ready`ye bağlı, `if kutuphane_bloklar:` bloğu yok). Geçen tek denetim
"`ready` hâlâ `girdi_var`a bakıyor" — doğru, çünkü **A30 zaten kusurlu
değildi.**

**NE ÖLÇÜLMEDİ:** düzeltmenin gerçek bir koşumda işe yaradığı. İkinci bir
Colab koşumu gerekiyor. Aşama 1-7 de hâlâ uçtan uca hiç koşmadı; bu deneme
aşama 0'ı geçemediği için onlar hakkında **hiçbir şey** öğrenilmedi.

**Yan gözlem:** `ara_boyut: 0` — hiç devam paketi bırakılmamış. Beklenen:
paket her aşamadan **sonra** bırakılıyor, hiçbir aşama bitmedi. Yani bu
ikinci bir kusur değil.

**Ayrı bir açık soru (bu kusurla ilgisiz):** `tests/test_asama7.py`
doğrudan çağrıldığında `TypeError: 'NoneType' object is not subscriptable`
ile çöküyor (`r.stdout` boş). Benim değişikliğimden DEĞİL: dokunulmamış eski
`00_setup.py` kopyasıyla da birebir aynı çöküyor (ölçüldü). Toplu
koşturucuyla dün tam paket 0 hatayla geçmişti; doğrudan çağırmayla toplu
çağırma arasındaki fark bulunmadı.

**CEVABI BULUNDU (24 Aralık akşamı, A59 deney defterini yazarken): fark
`-X utf8`.** Üç koşum yan yana ölçüldü, aynı dosya ve aynı argümanlarla:

| nasıl çağrıldı | sonuç |
|---|---|
| `py -3 tests/test_asama7.py ...` | **GEÇTİ** (283) |
| `py -3 -I tests/test_asama7.py ...` (koşturucunun yaptığı) | **GEÇTİ** (283) |
| `py -3 -X utf8 ...` (ister `-I` ile, ister `-I`siz) | **ÇÖKTÜ** |

Yani suçlu `-I` değil, **`-X utf8`**. Sebep: UTF-8 kipinde `subprocess`'in
`text=True` okuması UTF-8'i **katı** uyguluyor; alt süreçlerden biri
(`python -m plip.plipcmd`) Windows'un cp1254 kodlamasında bir bayt yazıyor
(`0x97`, uzun tire) ve çözme `UnicodeDecodeError` veriyor. UTF-8 kipi yokken
aynı bayt yerel kodlamayla sorunsuz çözülüyor. `TypeError` bunun sonucu:
çözme patlayınca `r.stdout` `None` kalıyor, test de onu dilimliyor.

Önceki oturum çıktıdaki Türkçe harfler bozulmasın diye `-X utf8`
kullanmıştı; "fark bulunamadı" denmesinin sebebi bu — fark kodda değil,
çağrıda. Bu **A60** olarak açıldı, Arat "yap" dedi ve aynı gün **kapandı**
(§2.57).

#### KUSUR 44'NİN KARDEŞLERİ ARANDI (aynı gün) — bulunmadı, ama artık denetleniyor

Kusur 44'nin kalıbı şuydu: işçi bir aşama betiğini çağırıyor, betik komut
satırından çağrıldığını varsayıyor ve sıfırdan farklı bir kodla çıkıyor.
Aynı kalıbın iki kardeşi daha var ve **ikisi de yalnızca gerçek koşumda**
görünür, çünkü yerel testler aşama betiklerini taklit ediyor:

1. **Betiğin adı değişirse** işçi onu bulamaz. (Gerçek bir risk: dosya adı
   `02_bbb_admet.py`, `02_admet.py` değil.)
2. **İşçi bir bayrak veriyor ama betik onu tanımıyorsa** argparse çıkış kodu
   2 verir ve koşum o aşamada ölür.

İkisi de ölçüldü: aşama betiklerinin **hepsi diskte var**, `run_all.py` her
aşamaya **aynı** betiği veriyor, ve işçinin verdiği bayrakların (`--hedef`,
`--install-deps`, `--gnina-yok`, `--input-file`, `--top-n`, `--skip-gnina`,
`--yan-hedef-yok`, `--baslik`, `--colab-yok`, `--smoke`) **hepsini** hedef
betikler tanıyor. Yani bir sonraki koşumda bu türden ikinci bir duvar yok.

Denetimler kalıcı: `tests/test_is_kuyrugu.py` D6 bölümü, 9 denetim (süit
259 → 268). Ayrıca aşama 1-7'de hiç açık `sys.exit` yok — o kapı yalnızca
aşama 0'daydı (ölçüldü).

**Yolda kendi denetimimde bir kusur buldum:** dal başına bayrak toplarken
`ast.walk(dugum)` kullanmıştım; o, `elif` zincirinin tamamına giriyor
(`elif`, `If` düğümünün `orelse`'unda durur), bu yüzden aşama 3'ün
bayrakları aşama 1'in dalında görünüyor ve denetim yanlış yere "tanımıyor"
diyordu. Artık yalnızca dalın kendi gövdesine bakıyor. **Koşturunca**
bulundu, okuyarak değil.

#### AÇIK SORU (Kusur 44'yi düzeltirken görüldü): defter kaynağı yeniden indirmiyor

`notebooks/BASLA.ipynb` kaynağı şöyle alıyor:

    if not KAYNAK.exists():  ->  git clone --depth 1
    else:                    ->  "kaynak zaten var, tekrar klonlanmadi"

Yani `/content/onkosilico_kaynak` duruyorsa kod **yeniden indirilmiyor**. Aynı
Colab oturumunda hücreyi tekrar çalıştıran kişi, depoda bu arada bir düzeltme
yapılmış olsa bile **eski kodu** koşturur ve bunu söyleyen hiçbir satır yoktur.

Bu, A57/5'in devam akışıyla doğrudan ilgili: defter kullanıcıya "oturum
kapanırsa defteri yeniden aç ve aynı dizeyi yapıştır" diyor. Oturum gerçekten
kapandıysa `/content` de silinir, sorun yok. Ama **oturum ayakta kalıp koşum
düştüyse** (Kusur 44'de tam olarak bu oldu) yeniden koşum eski kodu kullanır.

Kusur 44'nin düzeltmesini denemek için Arat'a "Çalışma zamanı → Bağlantıyı kes
ve çalışma zamanını sil" dendi; `Restart session` yetmez, o `/content`'i
silmiyor.

**KARAR ARAT'A BIRAKILDI** (kod oturumu kendi karar vermiyor). Seçenekler:
her koşumda `git pull` ya da yeniden klon (ağ ister, devam akışını
yavaşlatır); klonlanan sürümün commit'ini ekrana yazmak (ucuz, ama kendi
başına düzeltmez); ya da yalnızca sürümü yazıp kararı kullanıcıya bırakmak.
Düz bir oturumda konuşulmalı.

### 2.55 UÇTAN UCA KOŞTU: ARAÇ İLK KEZ BAŞTAN SONA ÇALIŞTI (24 Aralık 2026)

Kusur 44 düzeltildikten sonra Arat ikinci denemeyi yaptı (Colab çalışma
zamanı **silinerek**, yoksa defter eski kodu kullanırdı — yukarıdaki açık
soruya bak). Aynı ayarlar: EGFR, 10 moleküllük hazır deneme kümesi, hızlı
kip, GNINA kapalı. **Koşum baştan sona tamamlandı.**

Sunucudan ölçülen zaman çizelgesi (iş kodu `RDF1-M6CN-V8BG`):

| Saat | `ara_boyut` | Ne oldu |
|---|---|---|
| 14:13 | 0 | işçi işi aldı, `calisiyor` |
| 14:13–14:20 | 0 | aşama 0 (paket kurulumu, Vina) |
| **14:21** | **646 KB** | **ilk devam paketi** |
| 14:21–14:38 | 646 KB | tek aşamada 17 dakika (ADMET/ChEMBL verisi) |
| 14:39 / 14:41 / 14:43 | 1,52 / 1,93 / 2,31 MB | aşamalar sırayla bitti |
| 14:44 | 3,22 MB | özet 3 779 bayt, **sonuç paketi 1,38 MB yüklendi** |
| **14:45** | 3,22 MB | **`durum: bitti`** |

Toplam **32 dakika**.

**NE KANITLANDI (hepsi ölçüm, çıkarım değil):**

1. **Kusur 44'nin düzeltmesi gerçek koşumda çalışıyor.** 14:21'de devam
   paketinin 0'dan 646 KB'a çıkması tek başına yeter: paket her aşamadan
   SONRA bırakılıyor, yani aşama 0 geçti ve aşama 1 bitti. Düzeltme daha
   önce yalnızca AST ile denetlenmişti (aşama 0 geliştirme makinesinde
   koşmuyor).
2. **A57/5'in devam paketi ilk kez GERÇEK bir koşumda bırakıldı:** 646 KB →
   1,52 → 1,93 → 2,31 → 3,22 MB. Daha önce yalnızca yapay bir işle, 64
   baytlık sahte paketle ölçülmüştü. Boyut, 24 Aralık'ta kestirilen
   3,4–3,8 MB aralığıyla tutuyor (10 molekülde biraz küçük).
3. **Sonuç geri geldi:** 1,38 MB şifreli paket + 3 779 baytlık özet.
4. **Sonuç ekranı GERÇEK bir işçinin paketini çizdi.** A57/4'ün ekranı
   bugüne kadar yalnızca elle kurulmuş bir paketle denenmişti. Sayfa
   tabloyu, işçinin dürüstlük uyarılarını ("KISA PROVA (hizli kip):
   yerlestirme kaba yapildi... Cikan siralama BILIMSEL BIR SIRALAMA
   DEGILDIR") ve iki düğmeyi gösterdi. Yatay kaydırma da çalışıyor (A57/4'te
   düzeltilen sıkışma geri gelmemiş).

**A40'ın uçtan uca denemesi böylece YAPILDI.** Ama **A40 KAPANMADI:**
maddenin kendi kuralı yarıda kesip devam etmeyi şart koşuyor ve bu koşum hiç
kesilmedi — devam paketi bırakıldı ama hiç **kullanılmadı**.

#### Sonuç ekranında görülen üç şey — ÜÇÜ DE ÖLÇÜLDÜ (aynı gün)

Ekran görüntüsünden üç şey şüpheli görünmüştü. Arat tam raporu açtı ve
`results/tum_ligandlar_durum.csv` (ligand defteri) ile aday tablosunun sağ
tarafı okundu. **Üçünün de yanıtı alındı; ikisi doğru davranış çıktı.**

**1. Sıralamada 2 yok — SEBEBİ: 2 numara POZİTİF KONTROL.** Ligand defteri
10 molekülü sayıyor, altısı `tamam`. Aday tablosunda bu altısının sıraları
1, 3, 4, 5, 6, 7. Yani 1-7 arasında tek eksik olan 2, adaylar arasında
değil: referans ilaç. Kod bunu doğruluyor —
`src/06_consensus_ranking.py:159` kontrolü sıralamaya koyuyor ama aday
hesabından çıkarıyor (`aday = df["ligand_id"] != kontrol_ad`), künye de
referansı yazıyor (`src/07_yayinla.py:583`). **Doğru davranış**, ve anlamı
şu: altı adaydan **yalnızca biri (CMNPD20632) referanstan iyi**, beşi değil.
**Kalan sorun kozmetik ama gerçek:** sayfada sıra 1'den 3'e atlıyor ve
sebebi o tablonun yanında yazmıyor.

**2. Dört molekülün değerleri boş — SEBEBİ: AŞAMA 2'de elendiler.** Ligand
defteri açıkça yazıyor: CMNPD29896, CMNPD4717, CMNPD11748, CMNPD4214 →
`durum: elemeden_gecmedi`, `durdugu_asama: AŞAMA 2`, `yerlestirildi: False`,
açıklama *"ADMET/BBB kuralını g…"*. EGFR'nin BBB kapısından geçemedikleri
için hiç yerleştirilmediler. **Doğru davranış ve proje sözü tutuluyor:**
"hiçbir ligand sessizce düşmez" — defter her birinin akıbetini taşıyor.

**Üstelik bilgi aday tablosunda DA var:** en sağdaki `durum` sütununda o dört
satırda `elemeden_gecmedi` yazıyor. Yani kusur 35'in ailesinden saydığım şey
veri eksikliği değil, **yerleşim**: `durum` sütunu `ligand_id`'den yedi sütun
uzakta, kullanıcı yatay kaydırmadan göremiyor ve satırlar bomboş görünüyor.
İlk bakışta ben de "sebebi yazmıyor" diye okudum — tam olarak kullanıcının
okuyacağı gibi.

**3. `source_name` her satırda boş — HÂLÂ AÇIK.** Sebebi bilinmiyor. Deneme
kütüphanesi CSV'sinde o alan dolu gelmiyor olabilir; ölçülmedi.

**ARAT'A KARAR (düz oturum):** (a) elenen satırların sebebi tablonun solunda
ya da satır üstünde gösterilsin mi; (b) sıra atlamasının yanına "2 =
referans ilaç" notu düşülsün mü; (c) `source_name` boşsa sütun hiç
gösterilmesin mi; (d) ÖNİZLEME uyarıları sayfalardan kalksın mı — uçtan uca
deneme artık yapıldı. Kod oturumu kendi karar vermiyor.

### 2.56 A59'UN KOD TARAFI: COLAB YOLUNDA ÜÇ SÜRTÜNME SİLİNDİ (24 Aralık 2026)

Arat'ın A59 kararının **kodla yapılabilen** maddeleri yapıldı: (1) tek düğme,
(3) üç numaralı adım, (4) bozuk yapıştırmayı hoşgörme, (5) adım sayısı.
**(2) Arat'ta kaldı** — dizeyi Colab'a adres satırıyla geçirmek mümkün mü,
bu onun Colab hesabında küçük bir deney istiyor; kod oturumu bunu ölçemez.

#### A59/1 — artık tek düğme: hem kopyalar hem defteri açar

Eskiden iki ayrı iş vardı: "Kopyala" düğmesi, ve bir paragrafın **içine
gömülmüş** "işçi defterini Colab'da aç" bağlantısı. Şimdi `Colab'ı aç —
dizeyi kopyalar` düğmesi ikisini birden yapıyor; eski "Kopyala" düğmesi
`Yalnızca kopyala` adıyla **yedek olarak duruyor** (pano reddedilirse
kullanıcı çıkmazda kalmasın).

**Koddaki tek incelik ve neden orada:** iki iş de aynı tıklamanın içinde,
**beklemeden** başlatılıyor —

    const soz = panoya_yaz();          // soz BEKLENMEDEN
    $("colab-bag").click();            // sekme ayni jestin icinde aciliyor

Sebebi: `await`ten sonra tarayıcı o anı artık "kullanıcının tıklaması"
saymaz ve yeni sekmeyi engeller. Önce panoya yazma çağrısı başlatılıyor,
hemen ardından bağlantı tıklanıyor, sonuç **en sonda** bekleniyor. Bunu
koruyan bir denetim kondu, çünkü sıra bozulursa düğme sessizce yarım
çalışır (kopyalar ama açmaz).

Sekme `window.open` ile değil, sayfadaki `<a target="_blank"
rel="noopener noreferrer">` bağlantısı tıklanarak açılıyor. İki sebebi var:
`window.open(..., "noopener")` **başarılı olduğunda da** `null`
döndürebildiği için açılıp açılmadığı oradan anlaşılmaz; ve `rel="noopener"`
açılan Google sayfasına bu sayfayı yönlendirme yetkisi vermez.

#### A59/3 — "Sırada ne var" artık paragraf değil, üç adım

Paragrafın yerine numaralı üç madde geldi: ① Colab'ı aç (dize kopyalandı)
② ▶'ya bas ③ Ctrl+V ile yapıştır. Defter adı/yolu aratılmıyor. Paragraftaki
**bilgi atılmadı**: dizenin deftere yazılmadığı, hesabın Arat'ın değil
kullanıcının kotasından gittiği ve adres çubuğunun da aynı anahtarı taşıdığı
uyarıları altta, küçük puntoyla duruyor.

#### A59/4 — bozuk yapıştırma artık affediliyor (ve sebebi yazılıyor)

Kullanıcı dizeyi Colab'ın **gizli** kutusuna yapıştırıyor: orada yazdığı şey
görünmez, yani bir harfin eksik gittiğini göremez. Eski davranış bozuk her
yapıştırmaya tek bir cümle diyordu: *"Eslestirme dizesi 'KOD.ANAHTAR'
biciminde olmali."* Doğruydu ama ne yapacağını söylemiyordu — ve
**kurtarılabilir** hataları da reddediyordu.

**ÖLÇÜLDÜ, tahmin değil.** Eski kod (git'ten çıkarılıp koşturuldu) on
kurtarılabilir yapıştırmadan **dördünü reddediyordu**: adresin tamamı
(`...#KOD.ANAHTAR`), sondaki nokta, baştaki nokta, ikilenmiş nokta. Kalan
altısı (tırnak, satır sonu, boşluk, küçük harf, parantez) **zaten
çalışıyordu** — `base32_duzelt` alfabe dışı her karakteri zaten atıyordu;
bunu düzeltme diye yazmak yanlış olurdu. Tarayıcı tarafı da birebir aynı
dördünü reddediyordu.

Yeni `eslestirme_duzelt()` şunu yapıyor: adres yapıştırıldıysa `#`
işaretinden **sonrasını** alıyor, boşlukları siliyor, baştaki/sondaki
tırnak–parantez–noktalama kırpıyor, boş nokta parçalarını atıyor. Kurtarılamayan
üç hâlde (hiç nokta yok, birden çok nokta, boş yapıştırma) **ne olduğunu**
söylüyor. Uzunluk hataları da artık "eksik mi fazla mı" diyor.

**Anahtar hiçbir hata metnine girmiyor** — Colab çıktısı kaydedilir ve
paylaşılabilir. Bunu denetleyen ayrı bir test var (her reddedilen girdi için,
iki tarafta da).

**Kural TEK YERDE:** `src/is_sifre.py`. Defter kaynağı zaten indirdiği için
onu **içe aktarıyor**, kendi kopyasını yazmıyor; tarayıcı tarafı
(`docs/hesapla-sifre.js`) aynı kuralları uyguluyor ve **iki tarafın aynı
dizeleri kabul ettiği** testle ölçülüyor (15 girdi, ikisi de aynı kararı
verdi). Bu önemli: sayfanın kabul ettiği bir dizeyi işçi reddederse
kullanıcı çıkmaza girer.

Defter ayrıca hatayı **erken** söylüyor: artık işçiyi başlatmadan önce dizeyi
denetliyor, yoksa kullanıcı koşumu başlatıp en alttaki "eslestirme dizesi
okunamadi" satırını aramak zorunda kalıyordu.

#### A59/5 — adım sayısı (önce / sonra)

| | önce | sonra |
|---|---|---|
| sayfadaki tıklama | 2 (Kopyala + paragraftaki bağlantı) | **1** (tek düğme) |
| Colab'da tıklama | 1 (▶) | 1 (▶) |
| yapıştırma | 1 | 1 |
| Enter | 1 | 1 |
| okunacak yönlendirme | 4 satırlık paragraf | 3 numaralı adım |

Yani **bir tıklama** eksildi, bir de "doğru bağlantıyı paragrafın içinde
bulma" işi. Yapıştırmanın kendisi **kalktı sayılmaz** — onu kaldıracak olan
A59'un 2. maddesi ve o Arat'ta. Abartmamak gerekir: kazanç küçük, ama
**bozuk yapıştırmada çıkmaza girme** ihtimali bunun yanında asıl kazanç.

#### GERÇEK TARAYICIDA ÖLÇÜLDÜ

Sayfa yerel bir sunucuda açıldı ve düğmeye **gerçekten basıldı**:

* Bağlantı tıklanıyor (defter açılıyor) — ölçüldü, iki denemede de.
* Pano taklidi konulduğunda panoya yazılan değer **dizenin kendisi** çıktı ve
  ekranda "Dize panoya kopyalandı…" göründü.
* Claude'un kendi tarayıcı bölmesi `clipboard-write` iznini **reddediyor**
  (`NotAllowedError`, izin durumu `denied`). Bu, yedek yolun gerçekten
  ölçülmesini sağladı: ekranda "Colab açıldı ama tarayıcı panoya yazmayı
  reddetti: dizeyi yukarıdan elle seçip kopyala" göründü ve defter yine
  açıldı. **Gerçek bir tarayıcıda panonun ÇALIŞTIĞI ölçülmedi** — aynı çağrı
  eski "Kopyala" düğmesinin kullandığı çağrının aynısı, ama bu kadarı
  söylenebilir.
* Konsolda yeni hata yok. Telefon genişliğinde (375 piksel) düğmeler alt alta
  diziliyor, liste okunur kalıyor — bakılarak doğrulandı.
* **Yan gözlem:** bu bölmede `target="_blank"` bağlantıları yeni sekme
  açmıyor, **aynı sekmede** açılıyor. Bölmenin kendi davranışı: düğmeye değil,
  düz bağlantıya basınca da aynısı oldu (ölçüldü), yani benim kodumdan değil.
  Böyle bir tarayıcıda kullanıcı iş ekranını kaybetmez: eşleştirme dizesi
  adres çubuğunda `#` ile duruyor, geri tuşu ekranı geri getirir.

#### Yolda düzeltilen iki yanlış cümle (defterde)

İkisi de A59'un işi değil ama aynı akışta duruyordu ve **artık doğru
değillerdi**:

1. `BASLA.ipynb` "**Bu yol henüz uçtan uca denenmedi**" diyordu. 24 Aralık'ta
   koştu (§2.55). Cümle, koşumun ne olduğunu ve **neyin hâlâ denenmediğini**
   (yarıda kesip devam, 10'dan çok molekül) yazacak biçimde değiştirildi.
2. Aynı defter bir yerde "oturum kapanırsa iş **baştan** koşar", başka bir
   yerde "kaldığı aşamadan sürer" diyordu — A57/5'ten sonra birincisi
   yanlıştı. Düzeltildi; devam paketinin bırakıldığı ölçüldü ama
   **kullanıldığı ölçülmedi**, o da yazıldı.

**Sitedeki "ÖNİZLEME — bu yol henüz uçtan uca denenmedi" cümlesine
DOKUNULMADI.** İki sebebi var: o metin `src/kapak.py` tarafından üretiliyor
(elle değiştirilse ilk yayında geri gelir), ve ÖNİZLEME uyarılarının kalkıp
kalkmayacağı zaten **Arat'ın kararı** (§2.55, karar d). Defterin yeni metni
bu farkı açıkça söylüyor.

#### NE ÖLÇÜLMEDİ

* Gerçek bir Colab'da yeni defterin koşması. Değişen kısım dizeyi okuyan
  birkaç satır; **gerçek koşumda denenmedi.**
* Gerçek bir tarayıcıda panoya yazmanın başarılı olması (yukarıda).
* A59/2 (dizeyi adresle geçirmek) hiç denenmedi — Arat'ta.

#### Testler

`tests/test_is_kuyrugu.py` D7 bölümü: **35 yeni denetim** (268 → 303).
İçinde: 15 yapıştırma biçiminin Python tarafındaki sonucu, aynı 15'inin
tarayıcı tarafındaki sonucu ve **ikisinin aynı olduğu**, hata metinlerinde
anahtar bulunmadığı, düğmenin iki işi de yaptığı, pano çağrısının
beklenmeden yapıldığı, listenin üç adım olduğu, defterin kuralı
kopyalamadığı. Tam paket: **31 süit, 3324 denetim, 0 kaldı** (koştu).

**Kendi denetimimde bir kusur buldum:** defterin anahtarı ekrana basmadığını
`.ipynb` içinde tırnaklı metin arayarak denetlemiştim; `.ipynb` bir JSON
dosyası olduğu için kod satırları kaçışlı duruyor ve denetim haksız yere
"KALDI" dedi. Koşturunca bulundu, okuyarak değil.

#### A59/2 için deney defteri yazıldı — ARAT KOŞACAK

A59'un 2. maddesi "**önce dene, varsayma**" diyor: Colab'daki bir hücre,
adres çubuğundaki `#` parçasını okuyabiliyor mu? Okuyabiliyorsa yapıştırma
adımı tamamen kalkar. Bunu kod oturumu ölçemez — gerçek bir Colab hesabı
gerekiyor — bu yüzden ölçümü yapan defter yazıldı:
`notebooks/A59_ADRES_DENEYI.ipynb`.

**Defter ne yapıyor:** hiçbir şey kurmuyor, hiçbir yere bağlanmıyor,
Drive'a dokunmuyor, gerçek anahtar kullanmıyor. Tek yaptığı tarayıcıya
sekiz soru sorup cevabı yazmak: çerçevenin kendi adresi, çerçevenin `#`
parçası, **üst sayfanın** `#` parçası, en üst sayfanın `#` parçası, üst
sayfanın `?` parçası, `referrer`, pencere adı ve üst kökenler. Her yol ayrı
ayrı deneniyor ve hata **yutulmuyor**: `ERISILEMEDI` de bir ölçümdür.

**Nasıl kullanılacak:** defter, sonunda `#A59DENEME` işareti olan bir
adresle açılıyor (adres defterin kendi girişinde yazılı), Arat adres
çubuğuna bakıp işaretin durup durmadığını not ediyor, ▶'ya basıyor ve çıkan
özeti olduğu gibi geri veriyor. İşaret hangi satırda görünürse defter kendi
hükmünü de yazıyor: okunabiliyorsa "A59/2 yapılabilir", okunamıyorsa
"A59/2 kapanır, düğme son hâl".

**Bir yol baştan reddedildi, ölçülse bile:** `?` parçası (sorgu). Deney onu
da okuyor ama defter açıkça "**bu yol kullanılmaz**" diyor, çünkü `?`
parçası sunucuya **gider** — anahtarı oraya koymak A43'ün "anahtar sunucuya
hiç gitmez" sözünü bozardı. Bunu deneyin sonucuna bırakmak yanlış olurdu;
karar ölçümden önce verilebilir.

**Gizlilik, ölçüm olumlu çıksa bile:** `#` parçası sunucuya gitmez ama
**tarayıcı geçmişine yazılır.** Defter bunu hem girişte hem sonuçta
söylüyor ve "bu bir karardır" diyor — Arat'ın.

**NE ÖLÇÜLMEDİ:** deneyin kendisi. Defterin kod hücresinin sözdizimi
denetlendi ve depo genelindeki defter denetimleri geçiyor
(`test_asama7.py` 283, `test_hiz_kaydi.py` 64, `test_kismi_kayit.py` 122,
`test_giris.py` 86, satır sonu 10 — hepsi 0 kaldı), ama defter **Colab'da
koşmadı**; `google.colab` burada yok ve defter bunu söyleyip duruyor.

### 2.57 A60 KAPANDI: `-X utf8` ile çağrılan süit artık çökmüyor (24 Aralık 2026)

§2.54'ün açık sorusunun cevabı bulunduktan sonra Arat düzeltmeyi istedi.

**Ne bozuktu.** `tests/test_asama7.py` dört yerde alt süreç çalıştırıp
çıktısını okuyor. Okuma `text=True` ile yapılıyordu ve **hangi kodlamayla
çözüleceğini Python'a bırakıyordu**. Normal çağrıda bu Windows'un yerel
kodlaması oluyor ve her şey yürüyor; `-X utf8` ile çağrıldığında ise **katı
UTF-8** oluyor. `07_yayinla.py`'nin çıktısında yerel kodlamaya ait bir bayt
var (`0x97`, uzun tire); katı çözme onu reddediyor, okuma iş parçacığında
patlıyor, `r.stdout` `None` kalıyor ve **beş satır aşağıdaki** `r.stdout[-700:]`
`TypeError: 'NoneType' object is not subscriptable` veriyor. Yani hata
sebebinden uzakta görünüyordu; bir gün "sebebi bulunamadı" diye kayda geçmesi
bundan.

**Ne yapıldı.** Dört okumaya da `errors="replace"` kondu —
`hepsini_kostur.py`'nin zaten kullandığı kalıbın aynısı.

**`encoding` BİLEREK verilmedi.** Vermek daha "temiz" görünürdü ama normal
çağrıda (UTF-8 kipi yokken) bugün doğru çözülen Türkçe harfleri bozardı.
Düzeltmenin işi çökmeyi kaldırmak, var olan davranışı değiştirmek değil.

**ÖLÇÜLDÜ, iki çağrı biçimiyle yan yana:**

| nasıl çağrıldı | önce | sonra |
|---|---|---|
| `py -3 -I ...` (koşturucunun yaptığı) | geçti, 283 | **geçti, 285** |
| `py -3 -I -X utf8 ...` | **çöktü** | **geçti, 285** |

**Geri gelmesini engelleyen denetim:** aynı dosya kendini AST ile okuyup
"`text=True` veren her `subprocess.run` çağrısı `errors=` de veriyor mu?"
diye bakıyor (2 yeni denetim, 283 → 285). Metin araması değil AST, çünkü
kusur 16 tam olarak bunu yasaklıyor: yorumun içindeki örnek kod denetime
çarpar. Denetim boş tarama yüzünden sahte başarı vermesin diye çağrı
sayısının da en az 4 olduğunu doğruluyor.

**Denetimin kusuru gerçekten yakaladığı ölçüldü:** aynı mantık git'teki
düzeltilmemiş dosyaya uygulandığında **dört çağrının dördünü de** eksik
buluyor (satır 80, 137, 365, 792); düzeltilmiş dosyada hiçbiri kalmıyor.

### 2.56 KESİP-DEVAM DENEMESİ: İLK KOŞUM AŞAMA 1'DE DÜŞTÜ (Kusur 45, 24 Aralık 2026)

A40'ı kapatacak "yarıda kes ve devam et" denemesi başlatıldı (iş
`WMRA-SHFJ-M9QY`). **Deneme yapılamadı:** aşama 1, ChEMBL'in sunucusu
(EBI) veri yerine bir web sayfası döndürdüğü için düştü. İş `hata`
durumuna geçti, `ara_boyut: 0` — devam paketi hiç yazılmadı, dolayısıyla
geri yüklenecek bir şey de yok. İşçi `hata` durumundaki bir işi yeniden
koşturmayı reddediyor (`src/is_isci.py:1152`), yani bu işle devam
denemesi mümkün değil; **yeni bir iş gerekiyor.**

Çıkan kusur ayrıntısıyla `DUZELTMELER.md` **KUSUR 45**'te. Özeti: hata
mesajı 122 843 karakterlik ham HTML'di, artık 379 karakterlik tek satır.

#### Bu arada İKİNCİ bir kusur çıktı — benim kendi izleme betiğimde

Kesme anını söyleyebilmek için sunucuyu dinleyen betik yazmıştım. Arama
kalıbını boşluksuz yazmıştım (`"durum":"..."`), oysa sunucu iki nokta
üstünden sonra boşluk koyuyor (`"durum": "..."`). Betik `durum= ara=?`
yazıp duruyordu. **Devam paketi düşseydi fark etmeyecektim** ve Arat'a
"şimdi kes" diyemeyecektim — yani denemeyi sessizce kaçıracaktık.

Yeni betik JSON'u gerçekten ayrıştırıyor
(`scratchpad/izle3.py`, depoya girmiyor: tek seferlik araç). Ders aynı
kalıp: **metin araması bir ayrıştırıcı değildir.** Kusur 16 bunu kod
denetimleri için söylüyordu; burada aynı hata sunucu yanıtı okunurken
yapıldı.

#### HÂLÂ YAPILMADI

A40'ın kesip-devam denemesi. Devam yolunun kodda **kurulu ve sağlam**
olduğu bu oturumda okundu (`src/is_isci.py:955-975`: hangi aşamadan
sürüleceği paketin iddiasına değil **diske** bakılarak bulunuyor) ve
kesmenin iki yolunun da işi `hata` yapmadığı doğrulandı (`KeyboardInterrupt`
bir `BaseException`, `except Exception` onu yakalamıyor; süreç öldürülürse
zaten kimse bir şey yazmıyor). Ama **hiçbiri gerçek koşumda denenmedi.**

### 2.57 SONUÇ EKRANININ ÜÇ EKSİĞİ KAPATILDI (Kusur 46, 24 Aralık 2026)

§2.55'te açık bırakılan üç gözlemin üçü de çözüldü. Ayrıntı:
`DUZELTMELER.md` **KUSUR 46**. Kısaca:

* **`source_name` boştu — gerçek kusurdu.** `.smi` okuyucusu adı hiç
  yazmıyordu; iş kuyruğu tam bu yolu kullandığı için kullanıcı molekülüne
  verdiği adı sonuçta göremiyordu. Düzeltildi; ad alanı yoksa ad
  UYDURULMUYOR.
* **Elenen dört molekül** bomboş satır gibi görünüyordu; sebep sütunu yedi
  sütun uzaktaydı. Sebep kimliğin yanına alındı, satır işaretlendi, satır
  SİLİNMEDİ.
* **Atlanan sıra numarası** pozitif kontrole ait; sayfa artık bunu
  söylüyor. Sorun yoksa not çıkmıyor.

### 2.58 ÖNİZLEME UYARILARI GERÇEĞE UYDURULDU (24 Aralık 2026)

Araç uçtan uca bir kez koştuğu için "hiç denenmedi" artık yanlıştı; ama
"hazır" demek de yanlış olurdu. **Uyarı kaldırılmadı, DOĞRULANDI.** Üç yerde
(`src/kapak.py`, `docs/index.html`, `docs/hesapla.html`) metin şunu söylüyor:
24 Aralık'ta uçtan uca koştu, 32 dakika; **ölçülen tek koşum 10 molekül,
hızlı kip, GNINA kapalı**; yüzlerce moleküllük koşum, GNINA açık koşum ve
yarıda kesilip devam etme **hâlâ denenmedi**.

Eski metni arayan üç denetim de gerçeğe göre yeniden yazıldı (silinmedi):
`tests/test_is_kuyrugu.py` ve `tests/test_tek_sayfa.py`. Artık hem ölçüleni
hem ölçülmeyeni sorguluyorlar — yalnızca birini sormak yeni bir yalana
kapı açardı.

### 2.59 BAŞLIĞI ESKİ SANILAN MADDELER DENETLENDİ — HİÇBİRİ KAPANMADI

On üç madde (A18, A19, A20, A22, A23, A24, A32, A33, A36, A38, A40, A41,
A43) gövdesiyle karşılaştırıldı. **Bulgu: başlıklar eski değil, işler
gerçekten bitmemiş.** Ayrıntı `DUZELTILECEKLER.md` C. KAYIT'ta. Tek
düzeltme A43'te: "Taslak tasarım (HİÇBİRİ denenmedi)" satırı bugünden sonra
yanlıştı, gerçeğe uyduruldu — ama madde kapanmadı, çünkü içinde Arat'ın
vermediği bir karar duruyor (sayfa 1000 moleküle izin veriyor).

### 2.60 KALAN KÜÇÜK İŞLER: A55 ÖLÇÜLDÜ, A42 VE A8 KAPANDI (24 Aralık 2026)

* **A55 — ölçüm önce, düzeltme sonra.** Madde "önce ölçülmeli" diyordu;
  ölçüldü: istemci 8 MiB parça gönderiyor, sunucu tavanı 90 MiB. Bellek
  kusuru gerçekti ama **kendi yolumuzdan tetiklenmiyordu.** Kod düzeltildi
  (gövde R2'ye akıtılıyor), `content-length` **zorunlu kılınmadı** çünkü uç
  canlı. **Dağıtılmadı:** `cd sunucu && npx wrangler deploy` gerekiyor.
* **A42 — kararsız denetim.** `sure2 < sure1` duvar saatine bakıyordu;
  yerine "vina çağrısı düştü mü" olgusu kondu. Kaybolan başarısızlık
  avlamak, olmayan bir kusurun peşinde koşmaktır.
* **A8 — hata mesajı.** Artık bakılan yerleri sayıyor ve iki olağan sebebi
  ayrı ayrı gösteriyor; hangisi olduğunu uydurmuyor.
* **A46 — zaten kapalıymış**, B bölümünde duruyordu.
* **A5 ve A7 yapılmadı:** ikisi de ölçüm ve karar isteyen büyük maddeler
  (ML modelinin türü; yerleştirme zaman aşımının aday kaybettirmesi), kod
  oturumunun tek başına kapatacağı işler değil.

#### A55 DAĞITILDI VE CANLI SUNUCUDA ÖLÇÜLDÜ (24 Aralık 2026)

Sürüm `e178f4ed-db92-4022-8826-04501d91a8e0`. Dağıtım tek başına bir kanıt
değil, o yüzden canlı uç denendi: oturum açıldı (201), 322 baytlık parça
`content-length` ile yüklendi (200) — yani **yeni akıtma yolundan geçti** —
künye `yuklenen: 322` dedi, parça geri okundu ve **birebir aynı** çıktı,
sonra silindi; ardından künye 404 verdi. **Canlı sunucuda kalıntı
bırakılmadı.** A55 kapandı.


### 2.61 A61/1: SAYFA DÖRT SEKMEYE AYRILDI, "NASIL ÇALIŞIYOR" GELDİ (24 Aralık 2026)

**Neden.** `docs/hesapla.html` tek uzun akıştı: altı form adımı, durum,
sonuç, tam rapor ve gizlilik alt alta. Yeni gelen biri neyin nerede
bittiğini göremiyordu; aracın *ne yaptığını* anlatan bir yer de yoktu.
Arat 24 Aralık'ta "genel bir geliştirme lazım" dedi (A61).

**Ne yapıldı — dört sekme.** ① **Tara** (bugünkü form, önizleme uyarısıyla
birlikte) ② **Sonuçlar** (eşleştirme dizesi, durum, adım listesi, sonuç
tablosu, tam rapor) ③ **Nasıl çalışıyor** ④ **Gizlilik ve SSS**.
**Hiçbir metin silinmedi**, sayfa yalnızca bölündü. Sekmeler ARIA kalıbını
kullanıyor (`tablist`/`tab`/`tabpanel`), ok tuşlarıyla gezilebiliyor ve
sekme değişince sayfa başa dönüyor.

**İki tuzak bilerek yenildi:**

* **Sekme adı adrese YAZILMIYOR.** Adresin `#` kısmı eşleştirme dizesini,
  yani şifre anahtarını taşıyor; oraya sekme adı yazan bir kod dizeyi
  bozardı ve kullanıcı işini bir daha açamazdı. Bunu koruyan denetim var
  (`sekmeyi_ac` gövdesinde `hash`/`history` geçmiyor).
* **Hata kutusu sekmelerin DIŞINDA.** Panelin içinde olsaydı, başka bir
  sekmedeyken gelen hata sessizce gizlenirdi.
* **Paneller HTML'de gizli BAŞLAMIYOR; gizlemeyi betik yapıyor.** Bu
  yayından sonra ölçüldü: tarayıcıda sayfanın eski bir kopyası
  önbellekte kalabiliyor (GitHub Pages `max-age=600` diyor) ve yeni HTML
  ile eski betik birleşince **sekmeleri olan ama hiçbiri çalışmayan** bir
  sayfa çıkıyordu — canlı sitede bizzat görüldü. Artık betik koşmazsa
  sayfa eski hâline, tek uzun akışa döner ve **hiçbir bölüm kaybolmaz**. Aynı
  durumda "Nasıl çalışıyor" sekmesinin tabloları boş kalıyordu; boş tablo
  "veri yok" diye okunur (kusur 35'in ailesi), bu yüzden sekmenin başında
  **sebebini söyleyen bir uyarı** duruyor ve tablolar çizilince kalkıyor.

**Davranış değişikliği (açıkça).** Eskiden iş bırakılınca **form
kayboluyordu**. Artık kaybolmuyor, "Tara" sekmesinde duruyor; ama
**ikinci bir iş aynı sayfadan açılamıyor**: adres çubuğundaki dize
ikincisiyle değişir ve birincinin anahtarı geri getirilemezdi. "İşi
oluştur" düğmesi kilitleniyor ve **sebebi ekranda yazıyor** — sessizce
çalışmayan bir düğme bırakmak en kötüsü olurdu. İş bırakılınca sayfa
kendiliğinden "Sonuçlar" sekmesine geçiyor; sekme başlığında küçük bir
durum rozeti (`• çalışıyor`, `• bitti`) duruyor, yani başka sekmedeyken de
durum görünüyor. İş yokken "Sonuçlar" boş değil: ne yapılacağını ve işlerin
7 gün sonra silindiğini yazıyor.

**"Nasıl çalışıyor" sekmesi — hepsi TEK KAYNAKTAN.** Sayfaya tek bir eşik,
kaynak ya da sayı elle yazılmadı. `src/hesapla_hedef_listesi.py` yeni bir
`nasil_calisiyor` bölümü üretiyor ve onu projenin kendi tek
kaynaklarından okuyor:

* **Sekiz adım** — `src/sade_adimlar.py` + işçinin kendi `ASAMALAR`
  tablosu (ilerleme ekranıyla **aynı kurucu**; ikinci bir kopya yazılmadı).
* **Hangi hedefte hangi kapı ve NEDEN** — katalogdan, her birinin
  kaynağıyla; 14 hedefin tamamı (uzun olduğu için açılır kutuda).
* **Kan-beyin bariyeri modeli** — kural sınırları `config.BBB_RULES`,
  eğitim verisi ve adresleri `config.B3DB_URLS`, eşik
  `config.BBB_PROB_THRESHOLD`, bölme ve kodun yeri. **ROC-AUC sayısı
  sayfaya YAZILMADI, bilerek:** o sayı modelin eğitildiği ana aittir ve
  koşumun kendi künyesinde durur; sabit yazmak başka bir kütüphaneyle
  eğitilmiş bir modelin başarısını bugünkü koşuma mal etmek olurdu. Sayfa
  bunun yerine sayının **nerede** durduğunu söylüyor. (A44'ün sayfa
  tarafına denk gelen kısım budur; A44'ün kendisi — aşama 7'nin künyeye
  `bbb_model_card` yazması ve uygulanabilirlik kolonu — **açık kaldı**.)
* **Filtreler, eşikleri ve kaynakları** — `filtreler.kaynak_tablosu()`,
  yani aşama 2/6/7'nin okuduğu tablonun aynısı. Her satırda "eler mi,
  yoksa yalnızca etiket mi" yazıyor; Lipinski'nin üç değerli durumu
  ("hedefe göre") ayrıca anlatılıyor.
* **Bilerek eklenmeyenler** — `filtreler.EKLENMEYENLER` (Egan,
  lead-likeness, üçler kuralı, ADMET'in kalanı), sebebiyle.
* **Dokuz ADMET ucu** — `admet_modelleri.HEDEFLER`; DILI ve Ames'te eşik
  alanı **boş değil**, "eşik YOK, etiket deneyden ikili geliyor" yazıyor.

**SSS (dokuz soru).** Moleküller kimin eline geçer, Google hesabı/ücret,
ne kadar sürer (ölçülen 32 dakika + ölçülmeyen yüzlerce molekül), en fazla
kaç molekül (**sayfa 1000 kabul ediyor ama bir koşumda 200 ligand
işleniyor** — bu artık kullanıcının önünde), sekme kapanırsa, Colab
kapanırsa (devam paketi var ama **bir kez bile kullanılmadı**), dize
kaybolursa, sıralama bir buluş mu, kendi bilgisayarımda.

**Yolda bir YANLIŞ CÜMLE bulundu ve düzeltildi.** Gizlilik bölümü "henüz
ölçülmeyenler" arasında sunucunun canlı davranışını ve bu sayfanın bir
tarayıcıda denenmesini sayıyordu; ikisi de 24 Aralık'ta ölçülmüştü, satır
güncellenmemişti. Artık ölçülen ayrı, ölçülmeyen (yüzlerce molekül, GNINA
açık koşum, yarıda kesip devam etme, Colab'ın işçiyi ne kadar ayakta
bıraktığı) ayrı yazıyor. Geri dönüşü engelleyen denetim kondu.

**ÖLÇÜLDÜ, gerçek tarayıcıda:** dört sekme açıldı, iş bırakıldı (yerel
Worker'a karşı) ve sayfa kendiliğinden "Sonuçlar"a geçti, düğme kilidi ve
sebebi göründü, rozet `• bekliyor` oldu, konsolda yeni hata yok. Telefon
genişliğinde (375 px) **yatay taşma yok**; geniş filtre tablosu kendi
kutusunda kayıyor. **Tam paket commit'ten önce bir kez koştu:
32 süit, 3442 denetim, 0 kaldı, atlanan süit yok.** `tests/test_is_kuyrugu.py` **325 → 386 denetim** (+61; bu süitin 24 Aralık kaydındaki "303" sayısı o gün eksik yazılmış, ölçülen değer 325'ti).

**YAPILMADI (Arat'ın kararını bekliyor):** A61'in 2. maddesi (moleküllerin
2B çizimi — işçi SVG üretsin mi, yoksa tarayıcıya ~5-10 MB'lık RDKit mi
insin), 3. maddesi (3B poz görüntüleyici — pozlar pakete girmeli, paket
büyür; kütüphane siteye konmalı ve lisansı A35 kapsamında doğrulanmalı) ve
4. maddesindeki isteğe bağlı fikirler.
### 2.62 A61/2: MOLEKÜLLERİN 2B ÇİZİMİ — İŞÇİ ÇİZİYOR, SAYFA GÖSTERİYOR (24 Aralık 2026)

**Arat'ın kararı:** "İşçi üretsin." Yani çizimi kullanıcının kendi
Colab'ındaki RDKit yapıyor ve hazır resim olarak sonuç paketine giriyor.
Alternatif, her ziyaretçinin tarayıcısına ~5-10 MB'lık RDKit tarayıcı
sürümünü indirmekti; o yol **seçilmedi**, sayfa hafif kaldı ve CSP
(güvenlik kuralı) gevşetilmedi.

**Ne yapıldı**

* **Aşama 7 artık çiziyor** (`src/07_yayinla.py` → `cizimleri_uret`):
  sıralamanın ilk `config.SITE_CIZIM_SAYISI` (bugün **10**) adayının
  yapısı SVG olarak `<hedef>/site/cizimler/NN-<kimlik>.svg` dosyalarına
  yazılıyor. Sayı tek kaynakta (`config.py`) duruyor; ne sayfaya ne teste
  elle yazıldı.
* **`veri.json` satırı kendi çizimini gösteriyor** (`cizim` alanı). Sayfa
  dosya adını TAHMİN ETMİYOR, satırdan okuyor; altyazıdaki sıra numarası
  ve molekül adı bu eşleşmeden geliyor.
* **Aşama 7'nin kendi rapor sayfasında** (indirilen paketteki
  `site/index.html`) "İlk adayların yapısı" bölümü var.
* **Sonuç ekranında** (`docs/hesapla.html` → Sonuçlar → tam rapor) aynı
  bölüm var; `docs/hesapla-sonuc.js` paketten `site/cizimler/*.svg`
  dosyalarını okuyor, `docs/hesapla.js` onları gösteriyor.
* **Sekiz adım anlatımı güncellendi:** "Sonuç sayfası yazılıyor" adımı
  artık çizimden de söz ediyor (`src/sade_adimlar.py` — tek kaynak, hem
  ilerleme ekranı hem "Nasıl çalışıyor" sekmesi oradan besleniyor).

**Güvenlik kararı: SVG sayfaya GÖMÜLMÜYOR.** Gömülü bir SVG'nin içindeki
betik çalışır; `<img src="blob:">` içindeki çalışmaz. Paket sunucudan
geliyor ve içeriği güvenilmez sayılıyor — bu, "paketteki `index.html`'i
çerçeveye koyma" kararının aynısı. Denemede pakete bilerek betik içeren
bir SVG konuyor ve okuyucunun onu metin değil **bayt** olarak verdiği
kilitlendi.

**Hiçbir molekül sessizce kaybolmuyor (kusur 35 ailesi).** Çizilemeyen
molekülün sebebi satırın kendi `cizim_notu` alanına yazılıyor ve sayfada
görünüyor: "RDKit bu SMILES'ı okuyamadı", "bu satırda SMILES yok". RDKit
hiç yoksa çizim bölümü sessizce kaybolmuyor, sebebini söylüyor. Pakette
hiç çizim yoksa sayfa bunu da ayrıca yazıyor (paket bu özellikten önce
üretilmiş olabilir).

**İki doğruluk notu sayfada duruyor:** (1) bu çizim molekülün **düz
şemasıdır**, yerleştirme pozu DEĞİLDİR; (2) pozitif kontrolün (referans
ilacın) çizimi "referans ilaç (aday değil)" diye işaretleniyor — bilinen
bir ilaç aday gibi okunmasın.

**Testte yakalanan gerçek kusur:** aynı klasöre ikinci kez aşama 7
koşulunca önceki koşumun çizimleri yerinde kalıyor ve pakete giriyordu;
o zaman sayfa, bu koşumda hiç olmayan bir molekülün resmini gösterebilirdi.
Artık çizim klasörü her koşumda kendi `*.svg` dosyalarından temizleniyor.

**ÖLÇÜLDÜ (uçtan uca, gerçek tarayıcıda):** EGFR koşumunun gerçek çıktısı
paketlenip yerel Worker'a yüklendi, sayfa paketi açtı ve **10 çizimi
gösterdi** ("62 dosya, 10 grafik, 10 yapı çizimi, 11 ham tablo").
Altyazılar doğru (`#1 · CMNPD8065`, `#2 · Erlotinib_control … referans
ilaç (aday değil)`), konsolda hata yok, telefon genişliğinde (375 px)
yatay taşma yok. Aşama 7'nin kendi rapor sayfası da ayrıca açıldı: 10
çizimin hepsi 320×240 olarak yüklendi.

**Boyut (A61 "ÖLÇÜLMEDİ — ölç ve yaz" diyordu, ölçüldü):** 10 SVG ham
hâlde **155 kB**, sonuç ZIP'inin içinde (sıkıştırılmış) **~22 kB**.
Bugünkü paket 0,6–3,4 MB olduğuna göre artış **yüzde bir civarı**.

**Testler:** `tests/test_asama7.py` 285 → **306**, `tests/test_is_kuyrugu.py`
386 → **405**, `sunucu/test/sonuc_paketi.test.mjs` 19 → **25**.

**SİTEDEKİ BEŞ ÖRNEK KOŞUMA DA EKLENDİ (Arat: "evet, ekle").** Beş
hedefin (EGFR, VEGFR2, AChE, MAO-B, c-MET) aşama 7'si yeniden koştu,
çizimler `docs/<hedef>/cizimler/` altına kondu ve tek sayfa (`docs/index.html`)
yeniden üretildi: **5 × 10 = 50 çizim**, toplam **0,7 MB**.

* **`src/sonuc_gorunumu.py`'ye bir satır:** tek sayfada her hedefin
  gövdesi bir klasör yukarı taşınıyor; `figures/` için bu vardı,
  `cizimler/` için yoktu. Olmasaydı **elli resmin hepsi kırık** çıkardı ve
  sayfa çökmediği için bu yalnızca bakarak görülürdü.
* **Yeniden üretim WSL2'de yapıldı, bilerek.** Künyedeki "Koşum platformu"
  satırı sayfayı ÜRETEN makineyi yazıyor; Windows'ta üretseydim yayındaki
  doğru kayıt (`WSL2`) sessizce `Windows` olacaktı. Beş koşum gerçekten
  WSL2'de yapılmıştı. (Asıl kusur şurada: aşama 0 özetini tutmayan bir
  koşumda bu alan üretim makinesine düşüyor. Ayrı bir madde hak ediyor.)
* **Yolda bir YANLIŞ CÜMLE yakalandı ve kaldırıldı.** Aşama 7'nin ürettiği
  şeritte "**ÖNİZLEME:** bu yol henüz uçtan uca denenmedi" yazıyordu. O
  cümle 23 Aralık'ta eklenmiş, 24 Aralık'ta yol baştan sona koşunca
  **yanlış** olmuştu; sayfalar yeniden üretilmediği için yanlış hâli
  yayına çıkmamıştı — yani bu yeniden üretimle sessizce yayınlanacaktı.
  Artık şerit denenme durumu hakkında hiçbir şey iddia etmiyor; ölçülmüş
  ve tam hâli düğmenin götürdüğü `hesapla.html`'in en üstünde duruyor
  (tek kaynak). Cümlenin geri gelmesini engelleyen denetim kondu.
* **Yayınlanan sayfalarda başka ne değişti:** üretim tarihi (23 → 24
  Aralık) ve A56'nın şerit değişikliği — düğme artık doğrudan Colab'a
  değil, sitenin kendi `hesapla.html` sayfasına gidiyor. Bu değişiklik 23
  Aralık'ta koda girmişti ama sayfalar yeniden üretilmediği için
  yayınlanmamıştı. **Hiçbir sayı değişmedi** (aday sayıları, künye, BBB
  kartı, ligand defteri aynı).
* **ÖLÇÜLDÜ:** tek sayfa tarayıcıda açıldı, **50 çizimin hepsi yüklendi,
  kırık resim yok**; hedef değiştirilince (`#met`) yalnızca o hedefin 10
  çizimi görünüyor ve ilk kart onun kendi kontrolünü (Crizotinib)
  "referans ilaç (aday değil)" diye işaretliyor. 375 px'te yatay taşma yok.
  `tests/test_tek_sayfa.py` 122 → **128** (çizim yolları hedef klasörüyle
  başlıyor mu, dosyalar gerçekten yerinde mi, cümle duruyor mu).
  Tam paket: **32 süit, 3492 denetim, 0 kaldı.**

**YAPILMADI:** A61'in 3. (3B poz görüntüleyici) ve 4. (isteğe bağlı
fikirler) maddeleri — ikisi de Arat'ın kararını bekliyor.

**Yan not (temizlendi):** ölçüm sırasında sayfa yanlışlıkla CANLI Worker'a
bir deneme işi açtı (sayfa yerel sunucuyu ancak `?sunucu=http://127.0.0.1:8787`
ile kullanıyor). İş aynı dakika silindi; içinde yalnızca iki deneme
molekülü (etanol, benzen) vardı ve şifreliydi.
### 2.63 A61/4: İLK 10 ADAY İÇİN KART GÖRÜNÜMÜ (24 Aralık 2026)

**İstek (Arat):** A61'in 4. maddesindeki isteğe bağlı fikirlerden kart
görünümü.

**Sorun neydi:** aday tablosunda **40 sütun** var. İlk adayları okumak için
sağa sağa kaydırmak gerekiyordu; en önemli beş sayı (konsensüs, tahmini
aktivite, Vina, referanstan fark, BBB) birbirinden uzak sütunlarda duruyordu.

**Ne yapıldı:** ilk 10 adayın her biri için bir **kart**: yapı çizimi + beş
sayı + filtre etiketleri + ADMET uyarıları + yan hedef durumu. Kart hem
sitedeki sonuç ekranında (kendi koşumun) hem de yayındaki beş örnek koşumun
sayfasında var. A61/2'nin çizim galerisi **kartın içine girdi**; iki ayrı
yerde aynı çizimleri göstermek gereksizdi.

**Kart tablonun YERİNE geçmiyor.** Tablo hemen altında, 40 sütunuyla
duruyor; kartta yazan her sayı orada da var ve tablo hiçbir satırı
atlamıyor. Kart bunu kendi başlığının altında **kendisi söylüyor** —
"özetidir". Bir özetin özet olduğunu söylememesi, okuyana "liste bu kadar"
dedirtirdi.

**Dürüstlük kuralları kartın içinde**

* **Boş hücre yok:** olmayan sayı "yok" diye yazılıyor. Boş hücre bu
  projede defalarca "sonuç yok" diye okundu (kusur 35).
* **ADMET etiketleri kademeye göre ayrılıyor:** uyarı taşıyanlar **tek tek**
  yazılıyor (hangi uç nokta, hangi kademe, olasılığıyla), temiz olanların
  **sayısı** veriliyor ("8 uç noktada uyarı yok"). Dokuz uzun etiketi karta
  basmak kartı okunmaz yapardı; gizlemek ise uyarıyı saklamak olurdu.
* **Ölçülmeyen uç nokta "temiz" sayılmıyor**, adıyla "ölçülmedi" diye
  geçiyor.
* **Ekstrapolasyon söyleniyor:** "9 uç noktada molekül modelin eğitim
  kimyasının DIŞINDA (tahmin ekstrapolasyondur)". Bu cümle olmadan düşük bir
  olasılık, taşıyamayacağı bir güvence verirdi.
* **"Yan hedef taraması: ölçülmedi" bir temizlik belgesi değildir:** bunun
  ne demek olmadığı bölüm başında bir kez yazıyor (her kartta tekrarlamak
  kartları okunmaz yapardı).
* **Pozitif kontrol** kartında "referans ilaç (aday değil)" yazıyor.

**Tek kaynak (A48'in dersi) üç yerde korundu**

1. **Kartta hangi sayılar var:** liste `src/07_yayinla.py` içinde
   `KART_SAYILARI`, ve aynı liste `veri.json`'a (`kart_sayilari`) yazılıp
   sayfaya gidiyor. Sayfa kendi listesini TUTMUYOR; eski bir pakette liste
   yoksa kart sayısız çiziliyor ve sayfa sebebini söylüyor.
2. **Sayıların başlığı ve ondalık basamağı:** `veri.json`'daki `kolonlar`
   tanımından; karta elle yazılmadı.
3. **ADMET kademelerinin sözcükleri** ("UYARI", "sınırda", "uyarı yok",
   "MODELİN EĞİTİM KİMYASININ DIŞINDA") artık `src/admet_modelleri.py`
   içinde adlandırılmış sabitler. Aşama 7 oradan alıyor; tarayıcı Python
   okuyamadığı için aynı sözcükler katalog dosyasına da yazılıyor
   (`hesapla-hedefler.json` → `nasil_calisiyor.kademeler`) — kaynak yine
   tek. Sayfa kademe sözcüğünü **elle içermiyor**; katalog gelmezse
   sınıflandırma yapmıyor, etiketlerin tamamını yazıyor (yanlış
   sınıflandırmaktansa uzun yazmak iyidir). Denetimler bunu koruyor.

**ÖLÇÜLDÜ:** gerçek EGFR paketi yerel Worker'a yüklendi ve sonuç ekranında
**10 kart** çizildi (sayılar, filtreler, "⚠ CYP2C19 inhibisyonu: sınırda
(olasılık 0.55)", "Yan hedef taraması: ölçülmedi", ekstrapolasyon notu);
konsolda hata yok, 375 px'te yatay taşma yok. Yayındaki tek sayfa da
yeniden üretildi: AChE'ye geçince 10 kart, kırık resim yok, ilk kart
Donepezil kontrolünü "referans ilaç (aday değil)" diye işaretliyor.

**Testler:** `tests/test_asama7.py` 307 → **320**,
`tests/test_is_kuyrugu.py` 405 → **416**, `tests/test_tek_sayfa.py`
128 → **131**. Tam paket: **32 süit, 3519 denetim, 0 kaldı.**

**Yolda bir küçük tuzak:** test dosyasının başına `admet_modelleri`
eklemek bütün süiti bozdu — o modül `config`i içe aktarıyor ve `config`
proje kökünü **içe aktarma anında** donduruyor; süit kökü sonradan
ayarladığı için bütün sınamalar yanlış klasöre bakmaya başladı. İçe aktarma
geç yapıldı, sebebi dosyada yazılı.
### 2.64 A61/4: CANLI ADIM ŞEMASI ve "ÖRNEK SONUCU AÇ" (24 Aralık 2026)

A61'in 4. maddesinden kalan iki fikir yapıldı; **A61'in (4)'ü bitti.**

#### Canlı adım şeması

**Sorun:** adım listesi her aşamanın gerekçesini ve teknik adını da
yazıyor, yani uzun. Dört saat süren bir koşumda ekrana bakanın tek sorusu
"hangi adımdayız" ve bunun cevabı kaydırmadan görünmüyordu.

**Ne yapıldı:** ilerleme ekranında, çubuğun üstünde sekiz aşama tek sırada
duruyor. Biten aşamalar yeşil, süren aşama mavi, sıradakiler soluk. Altında
tek cümlelik özet: "8 aşamanın 5. sırasındaki aşama sürüyor: Hedefe
yerleştirme."

* **Şema listenin yerine geçmiyor:** uzun liste olduğu gibi altında duruyor.
* **Yeşil işaretin ne demek olmadığı yazılı:** "işçinin o aşamayı GEÇTİĞİNİ
  gösterir; sonucun doğru olduğunu değil."
* **İşçi henüz aşama bildirmediyse** şema boş bırakılmıyor: "İşçi henüz
  hangi aşamada olduğunu bildirmedi; koşum 8 aşamadan oluşuyor."
* **Tek kaynak:** rozetlerdeki iki kelimelik adlar `src/sade_adimlar.py`
  içindeki yeni `KISA_ADLAR` tablosundan, aşama **sayısı** da listenin
  uzunluğundan geliyor. Sayfaya "8" yazsaydık bir aşama eklenince şema
  sessizce yanlış sayardı; denetim bunu koruyor.
* Şema ekran okuyucuya `aria-hidden` ile gizli: aynı bilgi hemen altındaki
  listede zaten var, iki kez okutmak gürültü olurdu.

#### "Örnek sonucu aç" düğmesi

**Sorun:** siteye ilk gelen, bir iş bırakıp Colab'da yarım saat beklemeden
sonuç ekranının neye benzediğini göremiyordu.

**Ne yapıldı:** "Sonuçlar" sekmesindeki "henüz bir iş yok" kartına bir
düğme kondu. Düğme, bitmiş **gerçek** bir koşumun paketini indirip
**kullanıcının kendi paketiyle aynı kodla** açıyor: `paketi_ac` çözüyor,
künye/kart/tablo/grafikleri aynı fonksiyonlar çiziyor. Yani örnek, ayrı
bir "tanıtım ekranı" değil; ekranın gerçekten ne gösterdiğidir.

* Paket `src/ornek_paket.py` ile üretiliyor ve **işçinin kendi paketleme
  kodunu** (`is_isci.sonuc_paketi`) çağırıyor. Elle toplanmış bir klasör
  olsaydı işçinin paketi değişince örnek sessizce ayrışırdı (A48).
* **Şerit paketin kendi künyesinden konuşuyor:** "EGFR için 2026-12-24
  18:24 UTC tarihinde gerçekten koşmuş bir tarama". Hedef ve tarih sayfaya
  elle yazılmadı; yazılsaydı paket yenilenince yazı sessizce yanlış kalırdı.
* Şerit ayrıca: "bu senin koşumun değil", paketin **şifresiz ve herkese
  açık** olduğu, kendi paketinin şifrelendiği, ve indirilen boyut (1697 kB).
* **Örnek ile kendi işin aynı ekranda duramaz:** iş bırakılınca ya da kendi
  raporun açılınca örnek kapanıyor ve kartın **içi de boşaltılıyor** —
  başkasının koşumuna ait sayılar gizli bir kutuda beklemesin.
* Düğme çalışmazsa sebebi yazılıyor (sessiz düğme yok).

#### Yolda yakalanan GERÇEK bir gizlilik kusuru

Örnek paketi ilk ürettiğimde içinde **Arat'ın kullanıcı adı ve makine
yolları** vardı: gerçek bir pakette `results/*.csv` ve `logs/*.json`
dosyaları koşumun yapıldığı makinenin tam yollarını taşıyor
(`/mnt/c/Users/<ad>/...`, `/home/<ad>/...`) — 10 dosyada 191 yerde. Bu
dosya herkese açık bir sitede duracaktı.

`src/ornek_paket.py` artık **yalnızca mutlak yolları** `<yol-gizlendi>` ile
değiştiriyor; göreli yollar (paketin kendi iç düzeni) ve **bütün sayılar**
olduğu gibi kalıyor. Sayfadaki şerit bu tek değişikliği de yazıyor.
Denetimler hem fonksiyonu hem yayına giren dosyanın kendisini sınıyor.
**Kullanıcının kendi paketinde böyle bir temizlik yok ve gerekmiyor:** o
paket hiçbir yere gitmiyor. Yayındaki `docs/` sayfalarında makine yolu
bulunmadığı da ölçüldü.

**ÖLÇÜLDÜ (gerçek tarayıcı):** örnek düğmesi 62 dosya, 10 grafik, 10 yapı
çizimi, 11 ham tablo açtı ve 10 kart çizdi; şerit hedefi ve tarihi paketin
künyesinden yazdı. Yerel Worker'da açılan bir işe 4. aşama bildirilince
şema 0–3'ü yeşil, 4'ü mavi gösterdi, çubuk %55 oldu, özet cümle doğru
yazdı. Örnek açıkken iş bırakılınca örnek kapandı. 375 px'te yatay taşma
yok; şema dar ekranda kendi içinde kayıyor. Konsolda hata yok.

**Testler:** `tests/test_is_kuyrugu.py` 416 → **450** (D10 bölümü).
### 2.65 A61/3a: 3B GÖRÜNTÜLEYİCİNİN VERİ TARAFI (24 Aralık 2026)

**Arat'ın kararı:** "A61/3, önce 3a." Düz oturumda ayrıca şu karar verildi:
3B görüntüleyicinin **hepsi ilk sürüme girsin**, tek oturumda düzgünce
bitmezse oturum ikiye bölünsün. Bölme şöyle: **3a = veri tarafı** (işçi
pozları, cebi, referansı ve etkileşimleri pakete koyar; paket testi; boyut
ölçümü; 3Dmol.js'in siteye kendi dosyası olarak konması ve lisansı; CSP
denetimi), **3b = görüntüleyicinin kendisi** (sayfa tarafı). Bu bölüm 3a'yı
anlatıyor; 3b henüz yapılmadı.

**Sorun neydi.** İşçinin sonuç paketi dört klasörden oluşuyordu (`site`,
`results`, `logs`, `figures`). Yerleştirmenin asıl çıktısı — her molekülün
proteinin cebine **nasıl oturduğu** — pakete hiç girmiyordu. Yani koşumun en
pahalı adımının sonucu Colab oturumu kapanınca kayboluyordu. Üstelik 3B
görüntüleyici için poz tek başına yetmez: pozun hangi cepte arandığı, içine
oturduğu protein, karşılaştırılacak gerçek ilaç ve hangi rezidüyle ne tür
bağ kurduğu da gerekir.

**Pakete giren altı dosya**

| dosya | ne işe yarıyor |
|---|---|
| `docking_poses_best.sdf` | her ligandın **en iyi pozu**. Aşama 5 ve 6 zaten bu dosyayı okuyor; indiren kişinin elindeki "en iyi poz" dosyası da budur |
| `docking_poses_top3.sdf` | **aday başına 3 poz**. Her pozun kendi Vina skoru yazılı, en iyisi `en_iyi=1` ile **işaretli** |
| `interactions.json` | PLIP'in bulgularının **küçük hali**: tür, rezidü, mesafe ve çizginin iki ucu |
| `grid_box.json` | yerleştirme kutusu — proteinin **neresine** bakıldı |
| `receptor_clean.pdb` | temizlenmiş reseptör (pozun oturduğu yapı) |
| `ligand_AQ4_crystal.sdf` | **kristaldeki gerçek ilaç.** Aday onun üstüne bindirilip "aynı yere mi oturmuş" diye bakılabilsin diye |

Üç poz neden? Vina her ligand için 9 poz üretiyor. Hepsini taşımak paketi
gereksiz büyütür; tek poz ise "molekül başka nereye oturabilirdi" sorusunu
görünmez yapar. Üç poz Arat'ın kararı. Sayı **tek kaynakta**:
`config.SITE_POZ_SAYISI = 3`; aşama 4 oradan okuyor, test de oradan.

En iyi pozun **işaretli** olması önemli: Vina modelleri skora göre sıralı
yazar, yani 1. model en iyisidir — ama bunu sayfanın "bilmesi" bir
varsayım olurdu. Dosyanın kendisi söylüyor, sayfa tahmin etmiyor. Her pozun
kendi skoru da yanında; skor okunamazsa alan **boş** kalıyor, uydurulmuyor.

**Etkileşim dosyası neden yeniden üretildi.** Aşama 5 zaten PLIP koşturuyor
ve hangi rezidüyle ne tür bağ kurulduğunu biliyor. Ama iki şey eksikti:

1. PLIP'in kendi çıktısı (`docking/plip/`) gerçek EGFR koşumunda **19 MB** —
   her ligand için tam XML raporu ve protonlanmış kompleks. Pakete giremez.
2. Aşama 5'in tuttuğu özet yalnızca **tür + rezidü + zincir** taşıyordu.
   Çizgiyi çizmek için **mesafe** ve çizginin **iki uç noktasının
   koordinatı** da gerekiyor; ikisi de PLIP'in XML'inde var ama atılıyordu.

Yeni dosya 24 ligand ve 166 etkileşim için **27,2 kB ham / 3,8 kB sıkışık**.
İçinde her kayıt şöyle: tür (H-bağı, hidrofobik, tuz köprüsü…), rezidü
(`MET769`), zincir, mesafe (2,90 Å) ve iki uç noktanın x/y/z'si.

Dosya **hangi poz için** çıkarıldığını kendi içinde yazıyor
(`hangi_poz: 1`). Sebebi: aşama 5 etkileşimleri yalnızca **en iyi poz** için
üretiyor. Bu bilgi dosyada olmasaydı, görüntüleyici 2. pozu gösterirken 1.
pozun çizgilerini çizer ve kimse farkı anlamazdı.

**Anahtar olarak ligand kimliği, klasör adı değil.** PLIP klasörleri
`guvenli_ad()` ile adlandırılıyor: `CMNPD31530` → `CMNPD31530_68b7eaa6`
(aynı ada sahip iki ligandın raporlarının birbirinin üstüne yazılmaması için
böyle). Sayfa ise tablodaki **kimlikle** arayacak. Eşleme dosya üretilirken
yapılıyor; sayfanın klasör adından kimlik çıkarması gerekmiyor. Raporu
olmayan **bilinen** bir ligand `raporsuz` listesine yazılıyor (bu gerçek bir
eksiktir); tanımadığımız boş bir klasör (eski bir denemeden kalma) ise yanlış
alarm üretmiyor.

**Tek kaynak.** Altı dosyanın listesi `src/devam_paketi.py` içinde tek yerde:
`SONUC_DOCKING_DOSYALARI` artı kristal ligand için `SONUC_DOCKING_DESENLERI`
(kristal ligandın adı hedefe göre değişiyor — EGFR'de `ligand_AQ4_crystal.sdf`
— bu yüzden adla değil **desenle** aranıyor). Hem indirme paketi hem işçinin
sonuç paketi aynı listeden okuyor; ikinci bir liste yazsaydık biri değişince
öteki sessizce eskirdi (A48). Sembolik bağ reddediliyor: zip'e klasör dışından
dosya çekebilirdi.

**Yeni dosya: `src/poz_ciktilari.py`.** İki çıktıyı da bu modül üretiyor ve
bilerek ayrı duruyor, çünkü:

* Pozlar aşama 4'te, etkileşimler aşama 5'te üretiliyor; mantık tek yerde.
* **Bitmiş bir koşumdan da üretilebiliyor:** `python src/poz_ciktilari.py
  --kok . --hedef egfr`. Bu olmasaydı, sitedeki örnek koşum için
  yerleştirmeyi (saatler) yeniden koşturmak gerekirdi.

Aşama 5'in kendi etkileşim ayrıştırıcısı da artık bu modülü çağırıyor; iki
ayrı ayrıştırıcı olsaydı biri değişince öteki eskirdi.

**KAYIPSIZLIK — ölçüldü ve testle bağlandı.** Arat'ın ilkesi: "pozun
koordinatları işçiden siteye değişmeden taşınır." Burada hiçbir enerji
düşürme, yeniden hizalama veya yuvarlama yok: Vina'nın PDBQT'ye yazdığı
sayılar SDF'e aynen geçiyor.

Gerçek EGFR koşumunda ölçüldü: SDF'e yazılan **63 pozun 63'ünün de** ağır
atom koordinatları PDBQT'dekiyle **birebir aynı** (3 ondalık). İlk ölçümde
12'si "farklı" göründü. Sebebi arıza değilmiş: Meeko, makrohalkaları
esnetebilmek için PDBQT'ye **sahte atom** koyuyor (`G0`/`G1` — gerçek atom
değil, kopartılan bağın yer tutucusu). Karşılaştırma onları gerçek atom
sayınca sayılar tutmadı; elenince fark kalmadı. Süitteki kalıcı denetim iki
şeyi birden sınıyor: yazma işinin koordinata dokunmadığını ve
`src/poz_ciktilari.py` içinde koordinat oynatan hiçbir çağrı
(`EmbedMolecule`, `Optimize`, `MMFF`, `AlignMol`, `Compute2DCoords`)
bulunmadığını.

**PAKET BÜYÜMESİ — ölçüldü** (gerçek EGFR koşumu, 21 ligand). Düz oturumda
yalnızca "birkaç yüz KB" tahmini vardı:

| dosya | ham | zip içinde |
|---|---|---|
| `docking_poses_best.sdf` | 42,0 kB | 7,4 kB |
| `docking_poses_top3.sdf` | 127,7 kB | 18,9 kB |
| `interactions.json` | 27,2 kB | 3,8 kB |
| `grid_box.json` | 0,2 kB | 0,1 kB |
| `receptor_clean.pdb` | 197,5 kB | 50,5 kB |
| `ligand_AQ4_crystal.sdf` | 2,5 kB | 0,5 kB |
| **toplam** | **397,0 kB** | **81,2 kB** |

İşçinin sonuç paketi **1699,5 → 1782,9 kB**. Yayındaki örnek paket
(`docs/ornek/sonuc-paketi.zip`) **1696,6 → 1739,6 kB**. Bu ikinci sayıdaki
fark 81,2 değil 43,0 kB; sebebi de ölçüldü: paket bu kez başka bir makinenin
zlib'iyle sıkıştırıldı ve içindeki PNG'ler ~38 kB daha iyi sıkıştı. Dosya
içerikleri birebir aynı, hiçbir şey düşmedi (karşılaştırıldı: 62 → 68 dosya,
kaybolan yok). Sunucunun sonuç tavanı **90 MiB**; bu artış onun yanında
görünmez. 200 ligandlık bir koşumda poz dosyaları ~10 kat büyür (kayıt başına
~2 kB ölçüldü), yani birkaç yüz kB — hâlâ sorun değil.

**3Dmol.js: lisans doğrulandı, kütüphane siteye kondu.** A35'in kuralı
gereği önce lisans: `3dmol/3Dmol.js` deposunun kendi `LICENSE` dosyası
okundu ("is licensed under a BSD-3-Clause license") ve npm'deki 3.0.0
sürümünün `license` alanı da `BSD-3-Clause` diyor. BSD-3 yeniden dağıtıma
izin veriyor, şartı telif başlığının korunması; bu yüzden dosya
`docs/vendor/3Dmol.es6-min.js` olarak (578,9 kB, ES modül sürümü) başlığıyla
birlikte kondu ve lisans metni `docs/vendor/3Dmol-LICENSE.txt` olarak yanında
yayımlanıyor. `KAYNAKLAR_VE_LISANSLAR.md`'ye satırı eklendi (atıf: Rego ve
Koes, Bioinformatics, 2015). CDN kullanılmıyor — sayfanın CSP'si dış betiğe
zaten izin vermiyor, çünkü şifre anahtarı sayfanın adresinde duruyor.

**CSP denetimi: güvenlik kuralını gevşetmek GEREKMEDİ.** Kütüphane gerçek
tarayıcıda, sayfanın kendi CSP'si altında (`default-src 'none'; script-src
'self'`) yüklendi: 81 dışa verilen ad geldi, `GLViewer` ve `createViewer`
yerinde, **konsolda tek hata yok**. Küçük bir SDF açılıp çizildirildi: WebGL
tuvali oluştu (640×480) ve 3 atom okundu. Yani çizim yolu çalışıyor. Üç
ayrıntı ölçüldü:

1. Dosyada bir tane `eval(` var, ama yalnızca **metin olarak verilen geri
   çağırmalar** için (`makeFunction`). Biz öyle bir şey vermiyoruz, o yol hiç
   çalışmıyor. `new Function` ve dinamik `import()` hiç yok.
2. Bir `new Worker` var (yüzey hesabını arka planda yapmak için). CSP'de
   `worker-src` olmadığı için bu engellenirdi — **ama** kütüphane
   `$3Dmol.SurfaceWorker` tanımlı değilse kendiliğinden **eşzamanlı** yüzey
   hesabına düşüyor ve bunu söylüyor. ES modül sürümü genel `$3Dmol`
   değişkenini tanımlamıyor (ölçüldü: `typeof window.$3Dmol === "undefined"`),
   yani işçi yolu hiç denenmiyor. CSP'ye dokunmaya gerek yok.
3. `createObjectURL` hiç yok, `data:` resmi hiç yok.

**Sayfa tarafı (bu bölümde yapılan kadarı).** `docs/hesapla-sonuc.js` altı
dosyayı pakette arıyor (kristal ligandı dar bir desenle: yalnızca `docking/`
altında, yalnızca `ligand_*_crystal.sdf`). Poz dosyaları için **8 MiB
tavanı** var; tavanı aşan dosya açılmıyor ama **sessizce atlanmıyor**, sebebi
yazılıyor ("dosya indirilen paketin içinde duruyor"). Hiç poz yoksa iki ayrı
sebep birden yazılıyor: paket bu özellikten önce üretilmiş olabilir, ya da
yerleştirme yapılamamış olabilir (kusur 35 ailesi). Bir kısmı eksikse
hangisinin eksik olduğu **adıyla** yazılıyor. Rapor ve örnek özetleri "6
yerleştirme dosyası" diyor ve **3B görüntüleyicinin henüz olmadığını** açıkça
söylüyor; dosyaların PyMOL/ChimeraX gibi programlarla açılabileceğini de
yazıyor.

**Yolda bulunan gerçek kusur.** Poz dosyasına boyut tavanı koyarken ZIP
okuyucusunun verdiği alana baktım; oysa okuyucu yalnızca **sıkışık** boyutu
veriyordu — yani tavan hiç çalışmayacaktı. Sessizce çalışmayan bir koruma,
hiç olmayandan kötüdür. `docs/hesapla-dosya.js` artık **açılmış** boyutu da
okuyor (ZIP64'te bilinmiyorsa `null` döndürüyor, uydurmuyor) ve tavan ona
bakıyor.

**ÖLÇÜLDÜ (gerçek tarayıcı, uçtan uca).** Yayına giren örnek paket yeniden
üretildi ve sayfada açıldı: "**68 dosya**, 10 grafik, 10 yapı çizimi, 11 ham
tablo, **6 yerleştirme dosyası**", eksik yok, konsolda hata yok. Örnek
pakette makine yolu / kullanıcı adı kalmadığı yine ölçüldü (0 yer).

**Testler:** `tests/test_is_kuyrugu.py` 450 → **486** (D11 ve yeni D12
bölümü: kayıpsızlık, etkileşim dosyası, poz sayısının tek kaynağı, kütüphane
ve lisans denetimleri), `sunucu/test/sonuc_paketi.test.mjs` 25 → **39**.

**3b aynı gün bitti; aşağıda 2.66.**


### 2.66 A61/3b: 3B GÖRÜNTÜLEYİCİNİN KENDİSİ (24 Aralık 2026)

A61'in üçüncü maddesinin ikinci yarısı. 3a verileri paketin içine koymuştu;
3b o verileri **ekrana** koyuyor. Arat'ın kararı (commit `1df17dd`) yedi
maddeydi ve **yedisi de** bu sürümde var.

**Ne görünüyor.** Sonuç sayfasında "3B yerleştirme pozu" bölümü var.
Açılınca cebin içinde duran molekül dönebilen bir pencerede çıkıyor:
reseptör gri kurdele, aday **mavi** çubuk, kristaldeki gerçek ilaç (istenirse
bindirilince) **turuncu**, PLIP'in bulduğu etkileşimler **kırmızı kesik
çizgi** ve üstünde mesafe etiketi ("hidrofobik 3,49 Å"), kilit rezidüler
adıyla (TRP286, TYR124…), istenirse cebin yüzeyi. Molekül başına üç poz
düğmesi var, her birinin kendi Vina skoru yazıyor ve en iyisi ★ ile
işaretli. Üç indirme düğmesi: görüntünün PNG'si, o pozun SDF'si, reseptörün
PDB'si.

**Yedi maddenin karşılığı.** (1) Üç poz, aralarında geçiş, skorlar düğmenin
üstünde. (2) Kristal bindirmesi bir onay kutusu (EGFR'de AQ4, AChE'de E20,
MAO-B'de SAG, c-MET'te VGH, VEGFR2'de BAX). (3) Etkileşim çizgileri kesik
çizgi + mesafe etiketi. (4) Rezidü adları ve cep yüzeyi ayrı onay kutuları.
(5) Tablodan ya da karttan bir molekül seçilince 3B oraya gidiyor. (6) PNG +
SDF + PDB dışa aktarma. (7) Dürüstlük kutusu bölümün **başında**, kırmızı
çizgili.

**Dürüstlük kutusu ne diyor.** "Bu bir TAHMİNDİR… deneyle ölçülmüş bir yapı
değildir. Doğru molekülün yanlış duruşla iyi puan alması olağandır."
Altında koşuma özel cümleler: hedefin kendi uyarısı (MAO-B'de "FAD
kofaktörü… Vina kofaktörü RİJİT kabul eder"), etkileşimlerin **hangi poz**
için çıkarıldığı, hidrojenlerin dosyalarda durduğu ama ekranda varsayılan
gizli olduğu. Hedefin uyarısı **katalogdan** okunuyor — sayfaya elle
yazsaydık bir hedefin durumu değişince burası sessizce yanlış kalırdı; ca2
gibi redocking'i geçmeyen bir hedefin uyarısı da aynı yoldan gelir.

**Sessiz kalmıyor.** Bir pozu başka poza geçirince etkileşim çizgileri
**kayboluyor** ve sebebi yazılıyor: "Etkileşimler 1. poz için çıkarıldı,
ekranda 3. poz var: çizgiler GÖSTERİLMİYOR, çünkü bu poza ait değiller."
Yerleştirilmeyen moleküller için "tablodaki 11 molekül YERLEŞTİRİLMEDİ…
bu bir hata değil" yazıyor. Kristal yoksa, etkileşim dosyası yoksa, reseptör
yoksa — hepsi **adıyla** söyleniyor (kusur 35 ailesi). 3B açılamazsa hata
metni ekrana yazılıyor ve "poz dosyaları yerinde duruyor, başka bir
programla açılabilir" deniyor.

**Kod nerede.** Üç dosya: `docs/hesapla-poz.js` (okuma ve çizim),
`docs/poz-bolum.js` (**ekran mantığı, iki sayfada ortak**),
`docs/vendor/3Dmol.es6-min.js` (kütüphane, 3a'da kondu). Bölüm hem
`hesapla.html`'de hem yayındaki sayfalarda duruyor; mantık **tek yerde**
(A48). İkisine ayrı ayrı yazsaydık biri düzeltilince öteki sessizce eski
kalırdı.

**YAYINDAKİ BEŞ ÖRNEK KOŞUMA DA KONDU.** Aşama 7 artık poz dosyalarını
`docs/<hedef>/docking/` altına kopyalıyor (liste yine tek kaynaktan:
`devam_paketi.sonuc_docking_dosyalari`) ve sayfaya 3B bölümünü ekliyor.
Tek sayfa (`docs/index.html`) beş hedefin bölümünü yan yana taşıyor:
kimlikler çakışmasın diye her birinin sonuna `--<hedef>` ekleniyor ve modül
o soneki alıp her hedefin durumunu ayrı tutuyor. Bu sonek **olmasaydı**
tarayıcı ilk hedefin düğmelerini bulur, öteki dördü ölü kalırdı — sayfa
çökmediği için bu yalnızca deneyerek görülürdü.

**İKİ KATLI TEMBELLİK (ölçüldü).** Kütüphane (579 kB) ve poz dosyaları
(koşum başına 363–501 kB) **ancak "aç" denince** iniyor. Beş hedefi her
ziyarette indirmek 2 MB olurdu; bakmayan herkese bedavadan. İnmeden önce ne
olduğu yazıyor: "Bu koşumun 6 poz dosyası yayında (397 kB)…". Ölçüm: tek
sayfa açılırken `docking/` altından **hiçbir istek** gitmiyor; EGFR açılınca
6 istek, MAO-B açılınca 6 istek daha, hepsi kendi klasöründen.

**BOYUT (A61 "ölç ve yaz" diyordu, ölçüldü).** Yayına eklenen poz dosyaları:
EGFR 397,0 + VEGFR2 365,9 + AChE 501,1 + MAO-B 486,5 + c-MET 363,4 =
**2114,0 kB (2,06 MB)**. Sayfaların kendisi: beş `sonuc.html` 744,3 →
**764,0 kB** (hedef başına +3,9 kB), tek sayfa 554,9 → **568,5 kB** (+13,6).
`docs/` toplamı **10,96 MB**. Tek sayfaya künyenin **tamamını** gömmek
+173 kB yapıyordu (büyüğü ADMET etiket kartları, 3B'nin işine yaramayan 20
kB × 5); yalnızca 3B'nin okuduğu iki alan gömülüyor ve hangileri olduğu
`sonuc_gorunumu.POZ_KUNYE_ALANLARI` içinde adıyla yazıyor.

**YOLDA BULUNAN İKİ GERÇEK KUSUR.**

1. **`colorscheme: null` çökmesi.** Ligandı tek renge boyarken 3Dmol'e
   `colorscheme: null` veriyordum; sahte (atomsuz) molekülle sorun
   çıkmıyordu ama gerçek molekülde "Cannot read properties of null" ile
   çöküyordu. Alan kaldırıldı, sebebi koda yazıldı.
2. **0×0 WebGL tuvali.** Görüntüleyiciyi `display:none` olan bir kutuda
   kuruyordum; tuval 0×0 piksel oluyor ve **çökmeden, sessizce** hiçbir şey
   görünmüyordu. Artık alan ÖNCE görünür oluyor, tuval SONRA kuruluyor;
   testle de zorlanıyor.

Ayrıca "cep yüzeyi (yavaş)" etiketi ölçümle **yanlış** çıktı: gerçek süre
0,1 saniye. Etiket düzeltildi ve ekrana tahmin değil **ölçülen** süre
yazılıyor.

**ÖLÇÜLDÜ (gerçek tarayıcı, uçtan uca).** Kendi koşum ekranında: 21 molekül
× 3 poz, ilk çizim "Vina skoru: −8,56 … 8 etkileşim çizildi, 7 rezidü adıyla
etiketlendi", poz geçişi, kristal bindirme, cep yüzeyi 0,1 sn, hidrojen
aç/kapa, tablodan satır seçme, üç indirme de çalışıyor, 375 px'te taşma yok,
konsol temiz. Yayındaki sayfalarda: tek sayfada beş ayrı bölüm, EGFR ve
MAO-B aynı anda açık, her biri kendi dosyalarını kendi klasöründen indiriyor,
MAO-B'nin FAD uyarısı kutuda, AChE'nin `sonuc.html` sayfası da aynı şekilde
çalışıyor; konsol her ölçümde temiz.

**YAYINDAN HEMEN SONRA DÖRDÜNCÜ KUSUR: tek sayfada pencere 0 piksel.**
Canlı siteye bakınca 3B penceresi **yoktu** — düğme çalışıyor, tuval
kuruluyor, bilgi satırı doğru yazıyor ama görünen hiçbir şey yok. Sebep:
pencerenin yüksekliği `#poz-goruntu` kuralıyla veriliyordu; tek sayfada
kimliklerin sonuna `--<hedef>` eklendiği için o kural **hiçbir şeye
uymuyordu**. Ölçü artık `.poz-goruntu` **sınıfından** geliyor (kutu
896×440, tuval 1792×880 ölçüldü) ve iki denetim kimliğe geri dönülmesini
engelliyor. Bu, bu oturumun ikinci "0 piksel" kusuru: ilki gizli kutuda
kurulan tuvaldi. İkisi de **çökmeden, sessizce** boş ekran veriyor.

**YAYINDAN HEMEN SONRA ÜÇÜNCÜ KUSUR: dosyalar depoya hiç girmemişti.**
Push'tan sonra canlı siteyi yokladım: `poz-bolum.js` 200, kütüphane 200,
`receptor_clean.pdb` 200 — ama `docking_poses_top3.sdf` **404**. Sebep
`.gitignore`'daki `*.sdf` kuralıydı (koşum çıktıları depoya girmesin diye
konmuş); yayındaki poz dosyalarını da eliyordu. Testler geçmişti çünkü
hepsi **diskteki** dosyalara bakıyordu. Yani 3B düğmesi yayında
çalışmayacaktı ve bunu ancak siteyi deneyen biri görürdü. İstisna satırı
eklendi (`!docs/*/docking/*.sdf`, örnek ZIP'te aynısı var) ve
`tests/test_tek_sayfa.py` artık sayfanın indireceği her poz dosyası için
**git'e soruyor** (`git check-ignore`); denetimin gerçekten yakaladığı,
kural geçici kaldırılıp ölçülerek doğrulandı (168 geçti / 1 kaldı → kural
geri konunca 169 / 0).

**Testler:** `tests/test_is_kuyrugu.py` 486 → **532** (yeni D13 bölümü),
`tests/test_asama7.py` 320 → **345**, `tests/test_tek_sayfa.py` 148 →
**169**, `sunucu/test/sonuc_paketi.test.mjs` 39 → **58**.
### 2.67 A62: SEKMELER, TEMALAR, BÜYÜK 3B PENCERESİ (25 Aralık 2026)

Arat: *"site arayüzünde tüm sayfalar çok uzun kaydır kaydır bitmiyor. mesela
2d ve 3 de pozlama için ayrı bi sekme açabiliriz grafikler için de, farklı
temalar ekleyebiliriz güzel bi arayüz haline getir."* Üç karar sorulup
alındı: (1) **sekme içinde sekme** — "Yapılar"ın altında 2B | 3B, çünkü
*"3b görüntünün küçük bi ekrana sıkışmasını istemiyorum, Vina gibi
Schrödinger gibi büyük bi ekranda güzel bi 3d verisi vermek istiyorum"*;
(2) tema **cihazın ayarıyla açılsın** ama değiştirilebilsin, *"sadece renk
değil tema olarak"*, yılbaşı gibi; (3) hepsi: yayındaki sayfa + kendi koşum
sayfası.

**Üç yüzey, tek kod.** Sekmeleri `docs/sekme.js`, renkleri
`docs/temalar.css`, tema seçiciyi `docs/tema.js` yapıyor. Aynı üç dosyayı
`docs/hesapla.html` (kendi koşumun), `docs/<hedef>/sonuc.html` (aşama 7
üretiyor, dosyaları hedef klasörüne kopyalıyor) ve tek sayfa
`docs/index.html` (kapak.py) kullanıyor. Önceden sekme kodu yalnızca
`hesapla.js`te vardı ve yayındaki sayfalarda sekme yoktu; şimdi tek
kopyadan okunuyor (A48).

**Bölümler.** Yayın sayfası: **Özet** (künye + "bu sayfada ne var"
kılavuzu) · **Adaylar** (arama, süzgeçler, 40 sütunlu tablo, defter) ·
**Yapılar** → *2B çizimler* | *3B poz* · **Grafikler** · **Yöntem ve
sınırlar**. Kendi koşum sayfasının raporu da aynı beşli (sonuncusu "Ham
tablolar"); sayfanın üst sekmeleri (Tara / Sonuçlar / Nasıl çalışıyor /
Gizlilik ve SSS) aynı koda geçti, `hesapla.js`teki ikinci sekme kodu
silindi. **Boş sekme bırakılmıyor:** çizim/grafik/poz yoksa yerinde SEBEBİ
yazıyor — boş bölüm "sonuç yok" diye okunur.

**Temalar.** Cihazın kendi ayarı (varsayılan), Açık, Koyu, Deniz, Yılbaşı,
Yüksek karşıtlık. Seçim `localStorage`'da, yalnızca o tarayıcıda; gizlilik
listesine bu **yazıldı**. Renk değişkenleri tek dosyada; üç sayfanın CSS'i
ham renk yazmıyor (tek istisna 2B çizim kartının beyaz zemini: SVG bağları
siyah). `hesapla.html`deki 59 ham renk ve 20'den fazla
`prefers-color-scheme` kopyası gitti. **A58'de tek sayfa karanlık kipe
kapatılmıştı** — sebebi (iki CSS birleşince okunmayan gövde) kalmadığı için
o kısıt kaldırıldı.

**Okunabilirlik ölçülüyor.** `tests/test_tema.py` her temada 14 renk
çiftinin WCAG 2.1 karşıtlık oranını hesaplıyor: gövde yazısı en az 4,5,
ikincil ve kenar en az 3,0. Altı kip × 14 çift geçti. Ayrıca: her temada
bütün değişkenler var mı, `tema.js` listesi CSS ile aynı mı, kopyalanan
ortak dosyalar aslıyla birebir mi, sekme adları kılavuzla aynı mı.

**3B penceresi.** Ölçü tek yerde: `clamp(360px, 72vh, 900px)` (dar ekranda
`60vh`, en az 300px). 768 px'lik pencerede **553 px** ölçüldü; eskiden 440
px sabitti. **Tam ekran düğmesi** geldi: pencere bütün ekranı kaplıyor
(1024×768'de ölçüldü, tuval 2048×1536), Esc ya da aynı düğme kapatıyor.
Tarayıcının kendi `requestFullscreen()`i KULLANILMADI: sayfa bir çerçeve
içinde açıldığında ne açılıyor ne hata veriyor — düğme sessizce hiçbir şey
yapmış oluyordu. Bu ölçülüp kendi büyütmemiz yazıldı.

**İki kusur yolda bulundu.** (1) CSP `style-src 'unsafe-inline'` yalnızca
satır içi biçime izin veriyordu: ortak renk dosyası engellendi, sayfa
renksiz açıldı → `'self'` eklendi (gevşeme değil; `'unsafe-inline'` zaten
daha geniş). (2) Tek sayfada `poz-tam` kimliği beş hedefte aynıydı, tam
ekran düğmesi bağlanmıyordu → `CAKISAN_IDLER` listesine eklendi.

**Testler:** yeni `tests/test_tema.py` **42**; `test_is_kuyrugu` 533 →
**526** (sekme denetimleri ortak koda taşındı), `test_asama7` **346**,
`test_tek_sayfa` 169 → **172**, `test_kapak` **110**.

### 2.68 KÜNYE: "KOŞUM PLATFORMU" ARTIK KOŞUMUN KENDİSİNDEN (25 Aralık 2026)

Küçük ama cinsi kötü bir kusur. Sonuç sayfasının künyesinde "Koşum platformu"
diye bir satır var; bu satır **sayfayı üreten** makinenin adını yazıyordu.
Kodda tek bir "ya da" vardı: `s0.get("platform") or config.platform_adi()` —
yani aşama 0'ın özeti yoksa, yayın yapan makinenin adı koşumun platformu diye
geçiyordu. Yayındaki beş örnek sayfanın hepsinde "WSL2" yazıyordu; o makine
sayfayı üretmişti, taramayı yapmamıştı. Koşum Colab'da yapılıp sayfa Windows'ta
üretilseydi künye "Windows" diyecekti.

**Düzeltmeden önce doğrulandı:** beş `veri.json`un künyesinde `platform:
"WSL2"` yazıyordu ve hiçbir hedefin `00_setup_summary.json` dosyası yoktu —
yani değer tamamen yayın makinesinden geliyordu.

**Nereden okunuyor artık.** `common.write_summary` her aşama özetine
`_versions` ekliyor ve içinde o aşamayı **koşan** makinenin platformu yazıyor.
Sıra: aşama 0'ın okunaklı adı ("Colab", "WSL2"), sonra aşama 4 (yerleştirme),
5, 3, 1, 6. Hiçbirinde yoksa künye *"bilinmiyor — bu koşumun aşama özetlerinde
yazmıyor"* diyor. Yayın makinesine **düşmüyor**; o bilgi silinmedi, kendi adıyla
ayrı bir satırda duruyor: *"Sayfayı üreten makine"*.

**Tarih de ayrıldı.** Künyenin üstündeki tarih sayfanın üretildiği andı ama
"Tarih" diye yazıyordu. Şimdi üst satır "sayfa üretimi" diyor, kendi koşum
sayfasında satırın adı "Sonuç sayfasının üretim tarihi" oldu ve künyeye
**"Koşum tarihi"** geldi (aynı aşama kaydından; saat dilimi kayıtta yok, o
yüzden "koşum makinesinin yerel saati" diye yazıyor). Beş örnek koşumda ikisi
arasında iki gün fark çıktı: EGFR 23 Aralık'ta koşmuş, sayfa 24 Aralık'ta
üretilmiş.

**Denetimler:** `tests/test_asama7.py`'ye 11 denetim — kaynak kodda eski
`or platform_adi()` kalıbının bulunmaması, aşama sırası, hiçbir kayıt yokken
hiçbir şey uydurulmaması, künyede sebebin yazılması, üreten makinenin ayrı
satırda olması. `tests/test_is_kuyrugu.py`'ye 4 denetim (kendi koşum sayfasının
künyesi). `test_asama7` 346 → **357**, `test_is_kuyrugu` 526 → **530**.

### 2.69 VEBER SINIRI KAYNAĞINDAN DOĞRULANDI; İKİ MADDE KAPANDI (25 Aralık 2026)

**A24 neydi.** Veber kuralı ağızdan alım için iki sayı veriyor; bu projedeki
kod "dönebilen bağ ≤ 10, kutupsal yüzey ≤ 140 Å²" kullanıyordu, ama bazı
kaynaklarda "< 12" yazıyordu ve hangisinin özgün makaledeki sınır olduğu
doğrulanmamıştı. Makale ücretli olduğu için not "doğrulanacak" diye duruyordu.

**Doğrulandı.** PubMed'den özgün makalenin özeti okundu (Veber D.F. ve ark.,
J. Med. Chem. 2002, 45(12), 2615-2623, doi:10.1021/jm020017n, PubMed 12036371).
Özet, ölçütü şöyle veriyor: **(1) 10 ya da daha az dönebilen bağ** ve
**(2) kutupsal yüzey alanı ≤ 140 Å² (ya da 12 ya da daha az hidrojen bağı
verici + alıcı)**. Yani koddaki iki sayı doğruymuş ve karışıklığın sebebi de
belli oldu: **"12" dönebilen bağ değil, hidrojen bağı sayısıdır** — kutupsal
yüzeye alternatif olan daldır.

**Yolda bir şey daha çıktı (A64 olarak açıldı).** Makaledeki ölçüt (2) bir
"ya da"; kod yalnızca TPSA dalını uyguluyor, yani makaleden biraz daha sıkı.
Ölçüldü: 4 268 moleküllük CMNPD kütüphanesinde Veber 1 115 molekülü (%26,1)
düşürüyor ve alternatif dal bunların **109'unu (%2,55)** kurtarırdı. Veber,
CNS dışı hedeflerde **eleyen kapının** parçası olduğu için bu bir davranış
değişikliğidir — kod oturumu kendi karar vermedi, Arat'a bırakıldı.

**Tek kaynak düzeltmesi.** Eşikler iki yerde yazılıydı: `filtreler.VEBER` ve
`common.rule_flags()` içinde elle (`RotB <= 10 and TPSA <= 140`). Biri değişse
öteki sessizce eski sınırla ölçmeye devam ederdi. `common.py` artık
`filtreler.VEBER`den okuyor; sayılar değişmedi, davranış birebir aynı (üç
örnekle sınandı). `tests/test_filtreler.py` 74 → **78**.

**A44 doğrulanıp kapatıldı.** "BBB modelinin kaynağı ve başarısı sitede
yazmıyor" maddesi açık duruyordu ama istediği üç şeyin üçü de yapılmıştı:
künyede model kartı, yöntem metninde kaynak + bölme + ROC-AUC + eşik
paragrafı, ve tabloda molekül başına `bbb_yakinlik` kolonu. Kodda ve üretilmiş
sayfada tek tek ölçülüp kapatıldı — liste bayatmıştı (A53/A54 oturumları
işaretlemeyi atlamış).

**Yayındaki sayfalar.** DOI oraya **henüz çıkmadı**: yayın sayfalarındaki
filtre kaynakları aşama 2'nin özetinden geliyor ve o özetler günler önce
yazılmış. Aşama 2 bir sonraki koşumda yeniden koştuğunda kendiliğinden
girecek. Kendi koşum sayfasının listesi (`docs/hesapla-hedefler.json`) bugün
güncellendi.
### 2.70 A69: HANGİ TESTLERİN KOŞACAĞINI KULLANICI SEÇİYOR (25 Aralık 2026)

**İstek neydi.** Arat: ADMET, Lipinski, kalp, beyin, toksisite gibi testler
**çıkarılıp eklenebilsin**; kullanıcı hangilerinin yapılacağını seçsin. Düz
oturumda üç kural da Arat'tan geldi: (1) kapı da kapanabilsin ve seçimin
**üstünde kırmızı uyarı** dursun, (2) bu bir **gelişmiş** özelliktir, normal
akıştan ayrı bir yerde ve **varsayılan kapalı** olsun, (3) amaç gelişmiş
kullanıcıya her seçeneği verirken normal kullanıcıyı karıştırmamak.

**Yapılan.** Yeni tek kaynak `src/testler.py`. Seçimin üç alanı var:

| Alan | Ne seçiliyor | Varsayılan |
|---|---|---|
| `kapi` | `katalog` (hedefin kendi kapısı), `bbb`, `ilac_benzeri`, `yok` | `katalog` |
| `admet` | dokuz uç noktadan hangileri koşsun (`null` = hepsi) | `null` |
| `ilac_benzerligi` | ucuz etiketler hesaplansın mı | `true` |

Seçenek listeleri **kayıttan** geliyor: uç noktalar
`admet_modelleri.HEDEFLER`'den, etiketler `filtreler.kaynak_tablosu()`'ndan,
kapı adlarının metni `config.kapi_adi_modla()`'dan. Sayfaya tek bir uç nokta
adı ya da eşik elle yazılmadı; kayda yarın eklenen bir test kendiliğinden
seçenek olur. Metinler `docs/hesapla-hedefler.json` ile sayfaya gidiyor.

**Neden sürüm artmadı (iş biçimi).** `testler` alanı isteğe bağlı. Bu alanı
bilmeyen **eski bir işçi** onu yok sayar ve BÜTÜN testleri koşar — yani
kullanıcının istediğinden daha az değil, daha **çok** ölçüm yapar. Tersi
olsaydı (eski işçi testleri sessizce atlasaydı) sürüm artmak zorundaydı.
Bozuk bir alan **işi düşürmüyor, alanı düşürüyor**: koşum varsayılan
ayarlarla yapılıyor ve sebebi özete yazılıyor (`hizli_mod` ile aynı kalıp).

**Dürüstlük (bu maddenin asıl işi).**

- Kapatılan uç nokta tabloda `KAPATILDI (kullanıcı bu testi istemedi)` yazıyor.
  Modelin temiz kademesinin sözcüğü ("uyarı yok") kapalı bir uç nokta için
  **hiçbir yerde** kullanılmıyor; o sözcük tek kaynaktan
  (`admet_modelleri.KADEME_UYARI_YOK`) okunuyor, metinlere elle yazılmıyor.
- **"Kullanıcı kapattı" ile "model tahmin edemedi" ayrı sözler**: ikincisi
  `bakilmadi`. Kart özeti ikisini ayrı sayıyor.
- Beyinle ilgili bir hedefte kan-beyin bariyeri kapısı uygulanmadıysa sonuç
  sayfasının **en üstünde**, sekmelerin dışında zorunlu bir şerit çıkıyor:
  bu sonuç "beyne geçebilir" iddiası taşımaz (A4).
- Künyede "Bu koşumda kapalı olanlar" satırı var. **Kayıt yoksa satır hiç
  çıkmıyor**: eski bir koşum için "hiçbiri" yazmak bilmediğimiz bir şeye
  güvence vermek olurdu.
- Kırmızı uyarının dört maddesi (sonucu değiştirir / kapalı test "temiz"
  değildir / farklı ayarlı koşumlar kıyaslanamaz / beyin kapısı kapalıysa
  o iddia yok) kayıtta duruyor, sayfaya yazılmadı.

**ÖLÇÜLDÜ — EGFR, 40 moleküllük kütüphane, aşama 2 dört kez koştu:**

| Ayar | Kapıdan geçen | Ne görüldü |
|---|---|---|
| varsayılan (katalog = BBB) | 26 / 40 (%65) | — |
| `--kapi yok` | 40 / 40 (%100) | huni "kapı KAPALI (BBB kural kapısı açık olsaydı 26 molekül kalırdı)" yazdı |
| `--kapi ilac_benzeri` | 30 / 40 (%75) | "beyne geçebilir iddiası TAŞIMAZ" uyarısı basıldı |
| `--admet-uc dili` | 26 (değişmedi) | yalnızca DILI koştu (ROC-AUC 0,914), öteki sekiz uç nokta `KAPATILDI` |
| `--ilac-benzerligi-yok` | 26 (değişmedi) | ucuz etiketler boş, **eleyen kolonlar yine hesaplandı** |

Sayfa gerçek tarayıcıda denendi (yerel sunucu, `docs/`): gelişmiş bölüm
kapalı açılıyor, kırmızı uyarı dört maddesiyle seçimin üstünde, dokuz uç
nokta kutusu ve yedi etiket adı kayıttan geliyor, rozet 1/2/3 sayıyor ve
varsayılana dönünce kayboluyor.

**YOL ÜSTÜNDE ÜÇ KUSUR BULUNDU — üçü de ölçümle, iddiayla değil.**

1. **Kapı kapalıyken huni yanlış kapıyı sayıyordu.** "Kapı açık olsaydı N
   molekül kalırdı" satırı ilaç-benzerliği kolonundan hesaplanıyordu, çünkü
   kolon seçimi "BBB değilse ilaç benzerliği" diye yazılmıştı. EGFR'de
   ölçüldü: gerçek kapı (BBB) 26 bırakıyor, yazdığı sayı 30'du. Karşılaştırma
   artık **katalogtaki** kapıdan yapılıyor; kapalı koşumda `kapi_kolonu`
   alanı `null` yazılıyor (eleyen bir kolon yok).
2. **"Ne olacak?" kutusu kendini tekrarlıyordu.** "Elenmemiş olmak 'uygun'
   demek değildir" cümlesi kutuda iki kez, "kıyaslanamaz" sözü iki kez
   çıkıyordu: metin hem kayıtta hem sayfada elle yazılıydı. Tek kaynağa
   indirildi.
3. **Etiketler kapalıyken kutu kendini yalanlıyordu.** "PAINS, Brenk, QED...
   her molekül için hesaplanır" cümlesi etiketler kapatılmışken de
   basılıyordu, yani bir üstteki "kapalı" paragrafının tersini söylüyordu.
   Artık seçimi yansıtıyor ve adlar kayıttan geliyor.

**BİLEREK YAPILMADI.** Ucuz etiketler **tek tek** kapanmıyor, grup olarak
kapanıyor. Yedisi de RDKit'le saniyeler içinde hesaplanıyor ve hiçbiri eleme
yapmıyor; tek tek kapatmanın tek kazancı daha sade bir tablo olurdu, bedeli
yedi ayrı kutu ve yedi ayrı yanlış anlama ihtimali. Lipinski ve Veber
kapatılamaz (kapının kendisi), QED kapatılamaz (birleşik skorun bileşeni).

**Testler.** Yeni süit `tests/test_testler.py` — **124 denetim**, koşucuya
eklendi. İlk bölümü varsayılanın bugünkü davranış olduğunu sabitliyor:
seçim yapmayan kullanıcı için **tek bir bayrak bile** üretilmiyor. İlgili
süitler yeniden koştu: `test_is_kuyrugu.py` 532, `test_asama7.py` 378,
`test_tek_sayfa.py` 172, `test_tema.py` 42, `test_admet_etiket.py` 198,
`test_filtreler.py` 78, `test_entegre.py` geçti.
### 2.71 A71'İN İLK İŞİ: SAYFA, YAPILMAYAN ÖLÇÜMÜ VADETMEYİ BIRAKTI (25 Aralık 2026)

**Madde ne istiyordu.** A71 "ek analizler" (yan hedefler + GNINA) için bir
kayıt yolu, iki çalışma biçimi ("aynı koşumda / ayrı koşumda") ve yeni bir
sekme istiyor. Ama kendi metni şunu da söylüyor: **ilk iş, yan hedef
taramasının bugün işçi yolunda gerçekten bir şey ölçüp ölçmediğini
ÖLÇMEK.**

**Ölçüldü.** Tek hedefli bir çalışma ağacı kuruldu (Colab işçisinin
kurduğu ağacın aynısı: yalnızca ana hedefin sonuçları var), EGFR'nin bitmiş
tablolarıyla aşama 6 yan hedefler açıkken koşturuldu:

```
> bakilan yan hedef        : HICBIRI
>   ache                   : atlandi -- kosum yok (FileNotFoundError)
>   maob                   : atlandi -- kosum yok (FileNotFoundError)
> yan hedefte HIC olculmeyen aday : 21 / 21 (bunlar icin 'temiz' DENMEZ)
> yan hedefte de siki baglanan aday : 0 / 21
```

Yani kullanıcı yan hedef seçse bile **bu yolda hiçbir şey ölçülmüyor.**

**Sebep kusur değil, tasarım.** `src/capraz_hedef.py` yerleştirme YAPMAZ:
iki ayrı koşumun **bitmiş** `consensus_ranking.csv` tablolarını molekül
kimliğinden birleştirir. İşçi yalnızca ana hedefi koşturduğu için yan
hedeflerin tablosu o ağaçta yoktur. Boru hattı bunu zaten dürüstçe yazıyor
(ekranda, özette, sonuç sayfasında "ölçülmedi" ≠ "temiz").

**Yanlış olan SAYFAYDI.** `docs/hesapla.html`, "3. Yan hedef taraması"
kartında şöyle diyordu: *"Her ek hedef taramayı yaklaşık yarım saat
uzatır."* O sayı doğrudan yerleştirme için **yerelde** ölçülmüştü (A20); bu
yolda o yerleştirme hiç yapılmıyor. Kullanıcı süre ödeyeceğini ve sonuç
alacağını sanıyordu — kusur 31/35 ailesi: **yapılmayan iş yapılmış gibi
görünüyor.**

**Yapılan.**

1. Yanlış cümle kaldırıldı. Yerine kartta **kırmızı bir kutu** var, dört
   maddeli: (a) tarama yerleştirme yapmaz, iki koşumu birleştirir;
   (b) Colab'da yalnızca ana hedef koştuğu için hiçbir şey ölçülmez —
   ölçüm tarihi ve 21/21 sayısıyla; (c) bu yüzden süre de eklemez (eskiden
   burada ne yazdığı ve neden yanlış olduğu dahil); (d) gerçek ölçüm
   adayların yan hedeflere doğrudan yerleştirilmesini ister (A21/a) ve bu
   iş açık.
2. **Tek kaynak:** cümleler `capraz_hedef.yan_hedef_durust_notlar()`
   içinde; oradan `docs/hesapla-hedefler.json`'a, oradan sayfaya gidiyor.
   Sayfaya elle yazılsaydı, bugün düzelttiğimiz cümlenin bir kopyası yine
   orada kalırdı (A48'in dersi). Kayıt yoksa kutu **hiç görünmüyor**:
   eski betikle açılan sayfada yanlış cümle de yok.
3. **"Ne olacak?" kutusu** (gönder düğmesinin hemen üstü) yan hedef
   seçildiğinde tek cümleyi gösteriyor: bu yolda hiçbir şey ölçülmez,
   ayrıntısı yukarıdaki kutuda. Dört cümlenin tamamı oraya konmadı;
   "eskiden şöyle yazıyordu" cümlesi kutunun değil kartın işi.
4. **İşçi** de aynı uyarıyı, yan hedefi AÇIKÇA seçen kullanıcıya yazıyor.
   Eskiden bu dalda **hiçbir uyarı yoktu**: uyarı yalnızca "seçim
   yapılmadı" dalında vardı, yani tam da seçimini yapan kullanıcı hiçbir
   şey duymuyordu.

**Gerçek tarayıcıda doğrulandı** (yerel sunucu): kutu dört maddesiyle
çıkıyor, "Ne olacak?" kutusunda tek cümle görünüyor, sayfanın kendi
metninde "yarım saat" sözü kalmadı (kalan iki yer, kayıttan gelen ve o
sayının neden yanlış olduğunu anlatan cümlelerin içinde).

**Testler.** `tests/test_capraz_hedef.py` 107 → **124 denetim**. Yeni
bölüm, sayfanın kendi metninde o sayının bir daha belirmesini,
cümlelerin ikinci bir kopyasının yazılmasını ve işçinin sessiz kalmasını
engelliyor. Ayrıca koştu: `test_is_kuyrugu.py` 532, `test_asama7.py` 378,
`test_tek_sayfa.py` 172, `test_konsensus.py`, `test_testler.py` 124.

**A71 KAPANMADI.** Ölçümün kendisi hâlâ yok; yalnızca sayfa artık olmayan
ölçümü vadetmiyor. Açık kalan: **A21/a** (adayları yan hedeflere doğrudan
yerleştirmek — asıl iş), ek analiz kaydı, "Ek analizler" sekmesi ve
zincirleme ek koşum (A70).

### 2.72 A68: KOŞUM HANGİ ADIMDAN BAŞLASIN, HANGİSİNDE BİTSİN (25 Aralık 2026)

Gradio'nun "Tek tek adım seç / Seçili adımları koş" düğmeleri yeni sayfada
yoktu. Arat bunu geri istedi ama **aralık** olarak: nereden – nereye.
Başlangıç kendiliğinden seçilsin (bugünkü davranış) ama elle de
seçilebilsin — "yalnızca yerleştirme yaptırmak isteyen biri yalnızca onu
yaptırabilmeli".

**Tek kaynak `src/adim_araligi.py`.** A69'un `src/testler.py`'si ile aynı
kalıp: seçenekler, izin listesi doğrulaması, "hangi adım koşmadı"
cümleleri ve sayfanın okuduğu kayıt burada. Aşama numaraları ve adları
`sade_adimlar`dan geliyor; modülde elle yazılı tek bir aşama adı yok
(süit bunu denetliyor: listeye bir aşama eklenirse aralık kendiliğinden
büyür).

**İşe giden alan: `adim_araligi: {basla, bitir}`, isteğe bağlı.**
`basla: null` kendiliğinden demek (devam paketindeki en ileri aşamadan
sür), sayı elle seçim. **Sürüm artmadı:** alanı bilmeyen eski bir işçi onu
görmezden gelir ve BÜTÜN aşamaları koşturur — kullanıcının istediğinden
daha az değil, daha çok iş yapar. Tersi olsaydı sürüm artmak zorundaydı.
Sunucuya dokunulmadı.

**Dört değişmez:**

1. **Varsayılan = bugünkü davranış.** Seçim yapılmazsa tek bir şey bile
   değişmiyor.
2. **Aşama 0 her koşumda koşar.** Kurulum aşaması programları ve klasörleri
   kuruyor; aralık onun dışında.
3. **İmkânsız seçim koşum başlamadan reddedilir.** Her aşamanın zorunlu
   girdisi `devam_paketi.ASAMA_GIRDILERI`'nde; işçi onu diskte arıyor.
   ÖLÇÜLDÜ: sıfırdan "yalnız aşama 4" işi `Asama 4'ten baslatilamaz: ...
   interim/dl_selected_candidates.csv (asama 3 uretir) ...` diyerek durdu
   ve koşan tek betik `00_setup.py` oldu. Eskiden aşama 4'te
   `FileNotFoundError` ile çökerdi. **Geçiş kipi yapılmadı**; maddenin
   kendi yedek yolu uygulandı.
4. **Koşmayan aşama sessiz kalmaz.** Ekrana, kullanıcının uyarılarına,
   koşum özetine (`adim_araligi`, `adim_araligi_ozeti` ve iddia değil
   ölçüm olan `kosan_asamalar`) ve sonuç sayfasının künyesine ("Bu koşumda
   koşmayan adımlar") giriyor. Künyede kayıt YOKSA satır hiç çıkmıyor:
   olmayan bir kaydı "hepsi koştu" diye okumak güvence uydurmak olurdu.

**Sayfada:** "5. Gelişmiş: hangi testler, hangi adımlar koşsun?" bölümünün
içinde, varsayılan kapalı (A33). "Ne olacak?" kutusu aralığı anlatıyor ve
süre tahmini de aralığa uyuyor: aralık yerleştirme adımını kapsamıyorsa
**sayı verilmiyor**, çünkü elimizdeki tek ölçüm o adıma ait.

**ÖLÇÜLEN KUSUR ve düzeltmesi:** başlangıç "kendiliğinden" bırakılıp bitiş
erken bir aşamaya çekilince (devam paketi o aşamaya kadar bitmişse) hiçbir
aşama koşmuyor ama ekran "aşama 4-3" yazıp "aşama 3 sonunda DURDURULDU"
diyordu — oysa aşama 3 o koşumda hiç koşmamıştı. `bos_aralik_notu()`
eklendi: "Bu aralıkta koşacak aşama YOK ... HİÇBİR AŞAMA KOŞMADI; elindeki
sonuçlar önceki koşumun sonuçlarıdır." Sayfa aynı olasılığı söylüyor ama
güvence vermiyor: devam paketi sunucuda ve şifreli, sayfa onu göremez.

**Test:** `tests/test_adim_araligi.py`, 117 denetim, 12 bölüm. Maddenin
dört test önerisinin dördü de karşılandı (üçüncüsü geçiş kipi yerine yedek
yolla). **Ölçülmeyen:** bu yolun gerçek bir Colab koşumunda denenmesi.

### 2.73 A70: CNN ARTIK "EK KOŞUM", D-MPNN KULLANILMIYOR (25 Aralık 2026)

**Madde iki ayrı kararı birden taşıyordu; ikisi de yapıldı.**

**(a) "Yedek model" sözcüğü yalandı.** Kod chemprop'u (D-MPNN) kurmaya
çalışıyor, başaramıyor ve sonuca `rf_morgan_fallback` — yani "yedeğe
düştü" — diye yazıyordu. Yayınlanan beş sayfa da "Akış: … D-MPNN
(Chemprop) ön taraması" diyordu. İkisi birden yanlıştı: **hiçbir koşumda
D-MPNN koşmadı.** Artık `config.CHEMPROP_DENENSIN = False`; aşama 3
chemprop'u denemiyor, `00_setup.py` onu kurmuyor ve "bu bir arıza değil
SEÇİM" diyor. Model adı tek kaynaktan geliyor (`src/model_motoru.py`):
"Random Forest (Morgan parmak izi üzerinde)". Yayındaki beş sayfada iki
cümle 20 yerde düzeltildi. **"Bu bir D-MPNN DEĞİL, açıkça etiketlenmiş
Random Forest yedek modelidir" cümlesi DURUYOR:** o beş koşum gerçekten
yedeğe düştü (A5 üç kusur ölçmüştü); tarih silinmiyor.

**(b) CNN yeniden skorlaması ek koşum oldu.** Ana koşum GPU istemiyor;
CNN isteyen, ana koşum bittikten sonra GPU'lu bir Colab'da **ikinci bir
iş** bırakıyor. Aralık 5-7: yerleştirme tekrarlanmıyor, pozlar ana
koşumun devam paketinden geliyor. Aşama 5 `--yalniz-gnina` alıyor: GNINA
koşuyor, PLIP koşmuyor, etkileşim sütunları önceki koşumdan taşınıyor ve
özet bunu `interaction_engine: "KOSMADI (--yalniz-gnina)"` diye yazıyor.

**Paket nasıl geçiyor (maddedeki üç yoldan hiçbiri):** maddenin önerdiği
(i) "paketi yeni işin girdisine yükle" yolu reddedildi — girdi tavanı
8 MB, devam paketi tavanı 20 MB; ölçülen paket 3,4-3,8 MB, yani bugün
sığardı ama kütüphane büyüdükçe **sessizce** kırılırdı. (ii) "Sunucuyu
değiştir" yolu da gerekmedi. Üçüncü yol: ek işin **şifreli** girdisi ana
işin kodunu ve anahtarını taşıyor; işçi bunlardan `isci` ve `aes`
belirteçlerini türetip ana işin `/ara` blobunu kendisi okuyup çözüyor.
**Sunucu değişmedi.** (Sunucunun `blob_oku`'su işin durumuna bakmıyor —
bu, sunucunun kodundan okundu, canlı sunucuya karşı ölçülmedi.)

**Eksik alanlı ek koşum REDDEDİLİYOR.** Bu, iş biçiminin genel kuralının
(tanınmayan değer sessizce atılmaz, uyarıya yazılır, varsayılana dönülür)
bilinçli istisnası: eksik alanla "normal koşuma" düşseydik, kullanıcının
CNN için bıraktığı iş saatlerce baştan sona bir tarama koşturur ve
istediği şeyi yapmazdı.

**Ana koşumun sıralaması silinmiyor.** Aşama 6 `consensus_ranking.csv`'yi
üzerine yazdığı için işçi önce `consensus_ranking_onceki.csv` olarak
kopyalıyor. Sonuç sayfası iki sıralamayı da gösteriyor; eskisi
**"Gelişmiş" altında ve KAPALI** (Arat'ın kararı) ve hangi bileşenlerle
kurulduğu yazıyor (CNN'siz toplam ağırlık 2,5; CNN'li 4,5, CNN payı ≈%44).
Hangisinin "doğru" olduğu **ölçülmedi**; sayfa da öyle diyor.

**Defterler:** `BASLA.ipynb` artık GPU istemiyor (meta veriden
`accelerator` ve `gpuType` kalktı). `BASLA_GPU.ipynb` ek koşum içindir ve
`src/defter_uret.py` ile **türetiliyor** — iki kopya elle tutulsaydı biri
değişince öteki eskirdi (A48'in dersi). Süit, iki defterin gövdesinin tek
fark (CNN kutusu) dışında birebir aynı kaldığını denetliyor.

**Sayfa:** "Ek skorlamalar" bölmesi yan hedeflerin yanında, **ama
işaretlenebilir kutu yok** — kutu, "basınca bu koşumda olacak" sanısı
üretirdi; oysa olmayacak. İş bitince sonuç kartının altında "Ek koşum
bırak" düğmesi çıkıyor, yeni iş `ek_kosum: {skorlama, ana_is,
ana_anahtar}` taşıyor ve sayfa "ana koşumun dizesini SİLME" diyor. GPU
defterinin adresi, HTML'deki ana defter bağlantısından türetiliyor.

**Ölçülenler:** ek koşum yolu sahte işçiyle koşturuldu —
`00_setup.py → 05_rescoring.py (--yalniz-gnina) → 06 → 07 →
ligand_defteri.py`, aşama 1-4 koşmadı, gönderilen aralık yok sayıldı ve
sebebi yazıldı. `--yalniz-gnina` iki gerçek koşumda denendi:
`interaction_profiles.csv`, `interaction_comparison.csv` ve
`docking/interactions.json` **bayt bayt aynı** kaldı. Referans ilaç riski
gerçekleşmiyor: `docking_poses_best.sdf` içinde kontrol ilacı da var,
kristal ligand yok; bileşen kümeleri eşit kalıyor ve ★ işareti Vina
yakınlığına dayandığı için ek koşumdan etkilenmiyor.

**Ölçülmeyenler:** PLIP'in maliyeti ölçülemedi (PLIP bu Windows
makinesinde çalışmıyor, her çağrı rc=1); Colab'ın defter meta verisindeki
GPU isteğini gerçekten uygulayıp uygulamadığı ölçülmedi (bu yüzden defter
ayrıca "T4 GPU seçili olmalı" diyor ve işçi GPU'yu kendisi denetliyor);
**ek koşum uçtan uca Colab'da hiç denenmedi** — yol birim ölçümlerle
doğrulandı, canlı GPU koşumuyla değil.

**Yapılırken ÖLÇÜLEN ve DÜZELTİLEN iki kendi kusurum:**
1. İlk hâlde karar notu "bu bir arıza ya da yedeğe düşme değil" diyordu ve
   yayındaki beş koşumun sayfasında, "bu koşum yedeğe DÜŞMÜŞTÜ" cümlesinin
   **hemen yanında** çıkıyordu: iki cümle birbiriyle çelişiyordu. Not artık
   yalnızca **projenin bugünkü kararını** söylüyor; koşumun kendi geçmişini
   koşuma ait cümle anlatıyor ve sıra da öyle: önce bu koşumda ne olduğu,
   sonra bundan sonra ne olacağı.
2. A5'in kuralını bir süre düşürmüştüm: kaydı "fallback" diyen koşumun
   **yedeğe düşme sebebini** yazan cümleyi, model satırını yeniden yazarken
   silmiştim. `tests/test_model_motoru.py` bunu yakaladı; cümle geri geldi
   (sebep kayıtta yoksa bunu da açıkça yazıyor).

**Test:** `tests/test_ek_kosum.py`, 105 denetim, 11 bölüm.
`tests/test_asama7.py`'deki "Random Forest yedek" beklentisi güncellendi:
o sözcük artık yanlış; denetim şimdi modelin adının, ham kayıt adının ve
"D-MPNN KULLANILMIYOR" cümlesinin sayfada olduğunu arıyor.

### 2.74 A71'İN ASIL İŞİ: YAN HEDEF TARAMASI ARTIK GERÇEK ÖLÇÜM (25 Aralık 2026)

**Kusur neydi.** "Yan hedef taraması" ölçüm değildi.
`capraz_hedef.yan_hedef_isaretle` başka hedeflerin **tamamlanmış**
koşumlarının sonuç tablolarını ligand kimliğinden birleştiriyordu. Bir
adayın o tabloda bulunması için, o yan hedefin kendi elemesinden geçmiş,
kendi makine öğrenmesi sıralamasında üst dilime girmiş ve o hedefe
yerleştirilmiş olması gerekiyordu — yani tesadüfe kalıyordu. **Ölçüldü
(gerçek EGFR verisiyle, tek hedefli bir ağaçta):** 20 adayın 20'si "hiç
ölçülmedi" çıkıyor, bakılan yan hedef sayısı 0, işaretlenen aday 0.

**Ne yapıldı.** `src/yan_hedef_kosumu.py` adayları yan hedeflere
**doğrudan yerleştiriyor** (AutoDock Vina, **işlemci** — GPU gerekmez).
Aynı veriyle yeniden ölçüldü: **0/20 ölçülmemiş, 20/20 tam ölçülmüş** ve
dört durum ayrımı (`olculmedi` / `kismen_olculdu` / `olculdu_temiz` /
`olculdu_uyari`) korunuyor — kusur 31'in ayrımı bozulmadı.

**Aşama 4 yeniden YAZILMADI.** Yerleştirmeyi yine `04_docking.py` yapıyor:
alt süreç olarak, `--hedef <yan>` ile çağrılıyor. Reseptör indirme,
temizleme, kutu hesabı, **redocking doğrulaması** (A50: kristal ligandını
RMSD < 2 Å ile geri üretemeyen hedef kullanılmaz), önbellek, maliyet
raporu ve poz dışa aktarımı orada duruyor. İkinci bir kopya yazsaydık biri
düzeltilip öteki unutulurdu — bu projede tam bu kusur birkaç kez ölçüldü.
Alt süreç olmasının sebebi: aşama 4 modül düzeyinde `config`'in dizinlerine
bağlanıyor, aynı Python sürecinde iki hedefi sırayla koşturmak ikinci
hedefin pozlarını birincinin klasörüne yazma riski taşırdı.

**Ölçü çubuğu aynı koşumdan.** `ref_delta` = adayın afinitesi − **o yan
hedefin kendi kontrol ilacının** afinitesi. Kontrolü aşama 4 zaten
yerleştiriyor (tabloda `<Ad>_control` satırı), yani ölçü çubuğu adaylarla
aynı kutuda, aynı exhaustiveness ile çıkıyor. Başka bir koşumdan alınmış
referansla kıyaslamak, reseptörler arası cep kaymasını adayın hanesine
yazardı. **Kontrol yerleşmezse `ref_delta` kolonu hiç yazılmıyor**;
işaretleme o hedefi atlayıp sebebini yazıyor — uydurma bir eşikle "temiz"
demek, hiç bakmamaktan kötüdür.

**İki yol birbirine karışmıyor.** Hem aşama 6'nın ekran çıktısı hem sonuç
sayfası, hangi yan hedefin DOĞRUDAN ölçüldüğünü ve hangisinin başka bir
koşumla BİRLEŞTİRİLDİĞİNİ ayrı ayrı yazıyor. İkisi aynı güvende değil ve
tek bir "bakıldı" sözcüğünde kaybolmamalı.

**Dürüst notlar iki kümeye ayrıldı.** "Yerleştirme YAPMAZ" ve "süre
EKLEMEZ" cümleleri artık yanlış olurdu: yerleştirme yapılıyor ve süre
ekliyor. Sayfa artık bir süre **vadetmiyor** — ölçülen tek sayı
(~87,5 s/ligand, başka bir makinede, 4 paralel iş) koşullarıyla birlikte
yazılı ve "Colab'da ölçülmedi" deniyor. Ölçüm yapılmayan eski yol da
anlatılmaya devam ediyor; hangisinin gösterileceğini
`yan_hedef_durust_notlar(dogrudan=...)` seçiyor, sayfa ve işçi aynı
kaynaktan okuyor.

**"Ek analizler" sekmesi (Arat'ın kararı, 14:49).** "Tara" ile "Sonuçlar"
arasında. Maddedeki dört kural da uygulandı:
* **(i) Her seçenek yalnızca BİR yerde.** Yan hedef SEÇİMİ ("varsayılan /
  yok / seçtiklerim") "Tara"da kaldı; sekmede yinelenmiyor. Sekmede olan
  şey, "Tara"da olmayan şey: her ek analizin **çalışma biçimi** (aynı
  koşumda / ayrı koşumda), **ortamı** (işlemci / GPU ve hangi defter),
  sıralamayı değiştirip değiştirmediği, bedeli ve ölçülmeyeni. İki yönde
  yönlendirme satırı/düğmesi var.
* **(ii) Gizli ayar sessiz kalmıyor** (A33): sekme başlığında "N ayar
  değişti" rozeti ve "5. Ne olacak?" kutusunda hangi ayarların değiştiği
  **tek tek** yazılı — "Şifreli gönder"e basılan yerde görünüyor.
  `docs/sekme.js` bunun için düzeltildi: eskiden grup başına **tek** rozet
  tutuluyordu, ikinci bir rozet birincisini **sessizce** devre dışı
  bırakırdı. Artık rozetler sekme başlığına göre tutuluyor ve eski
  çağrılar bozulmadı.
* **(iii)** Sekme adı adrese yazılmıyor (adresin "#" kısmı şifre
  anahtarını taşıyor).
* **(v)** Küçük bölmede ölçmeyen bir şey ölçüyormuş gibi gösterilmiyor:
  A21(a) artık yapıldı, yani bölmedeki yan hedef seçimi gerçek bir ölçüme
  karşılık geliyor.

**Liste elle yazılmıyor.** Ek analizler `src/ek_kosum.py`'deki kayıttan
geliyor (A69'un yolu): yeni bir ek analiz kayda girince sayfada
kendiliğinden seçenek oluyor. Kayıt yoksa sekme uydurma liste
göstermektense boş duruyor ve sebebini yazıyor. Tek biçimi olan bir ek
analize radyo düğmesi KONMUYOR — tek seçenekli bir radyo, kullanıcıya
seçim yaptığını sandırırdı.

**"Aynı / ayrı" seçimi işe gidiyor** (`ek_analizler` alanı). Alan
gönderilmeyen eski bir sayfa **bugünkü davranışı** alıyor (yan hedefler
ana koşumun içinde). "Ayrı" seçilince işçi, yan hedef yerleştirmesinin bu
koşumda yapılmadığını ve sonuçta "hiç ölçülmedi" çıkacağını yazıyor.
`ek_kosum`un tersine burada tanınmayan değer **reddedilmiyor**, uyarıya
yazılıp atılıyor: eksik bir `ek_kosum` sessizce saatlerce yanlış iş
koştururdu, burada en kötü olasılık bugünkü davranış.

**Yan yolda bulunan ve düzeltilen bir kusur.** Madde "aşama 6 yalnız
`results/docking_results.csv` ile yetiniyor mu, kod oturumu önce bunu
denetlesin" diyordu. Ölçüldü: aşama 6 **koşuyor** (çıkış 0) ama
konsensüsü **üç bileşen yerine iki** bileşenle kuruyor —
`results/cmnpd_admet_full.csv` yoksa BBB bileşeni düşüyor. (`chemprop_pred`
düşmüyor: o kolon zaten `docking_results.csv`'nin içinde.) Maddenin
korktuğu şey çıkmadı — indirilen sonuç zip'i `results/` klasörünü
**bütün** taşıyor, yani yükleme yolu o zip'ten çalışır. Ama A68'in kapısı
bu farkı söylemiyordu: kullanıcı "aşama 6'dan başlat" diyebiliyor ve
elindekinden **farklı, daha zayıf** bir sıralama alıyordu.
`devam_paketi.ASAMA_SONUCU_DEGISTIREN_GIRDILER` tablosu eklendi; işçi
artık "koşacak ama SONUÇ FARKLI olacak" diye uyarıyor. **Koşumu
durdurmuyor:** bilerek küçük bir paketle devam etmek isteyen kişiyi
engellemek doğru olmazdı.

**A71 KAPANMADI.** Açık kalanlar: künyedeki "iki koşumda üretildi" satırı
(madde 8-iii, Arat onayladı), "tek eksiksiz son dosya" denetimi (eski
zip'teki her şey yeni zip'te var mı), "Sonuçlar" sekmesinin eski işi
"yerine yenisi geçti" diye işaretlemesi, elle yükleme yolu, iki ek
analizin kendiliğinden zincirlenmesi, yan hedefleri çoğaltmak (Arat'ın
bilimsel kararı), "Gelişmiş" sekmesi (A68/A69 seçenekleri hâlâ "Tara"da)
ve **gerçek Colab'da uçtan uca deneme**.

**Test:** `tests/test_yan_hedef_olcumu.py`, 98 denetim, 12 bölüm.
Ayrıca `tests/test_capraz_hedef.py`'de dört beklenti güncellendi: "notlar
'yerleştirme YAPMAZ' diyor" gibi denetimler artık YANLIŞ olanı
sabitliyordu. Niyetleri korundu — "sayfada 'yarım saat' sözü yok" kuralı
duruyor ve "uydurma eşik yok" denetimi eklendi.

### 2.75 A71 ÜÇÜNCÜ İŞ: KÜNYE SATIRI, "GELİŞMİŞ" SEKMESİ, "YERİNE YENİSİ GEÇTİ" (25 Aralık 2026)

**Künyedeki "kaç koşumda üretildi" satırı (Arat onayladı, 15:09).** Ek
koşum bitince dosya her bakımdan tek koşumun ürünü gibi duruyor — tek
sıralama, tek tablo takımı — ama künyede bir satır kalıyor: *"Bu sonuç
iki koşumda üretildi: ana koşum &lt;tarih&gt;; ek koşum &lt;tarih&gt;:
&lt;ne&gt; (&lt;ortam&gt;)."* Sebebi, sıralamanın **bileşenlerinin**
değişmiş olabilmesi: CNN'li konsensüs CNN'siz olanla aynı şey değil ve
referans ilacın aynı bileşenlerle skorlanıp skorlanmadığı sonucu okuyan
için önemli.

İşçi kaydı ek koşumun **başında**, ana koşumun ağacı açıldıktan hemen
sonra yazıyor (`logs/ek_kosum_kaydi.json`). **Ekliyor, ezmiyor:** iki ek
analiz zincirlenirse (iş 1 → iş 2 işlemci → iş 3 GPU) künye ikisini de
yazmalı; üzerine yazsaydık ortadaki koşum sessizce kaybolurdu. Ölçüldü:
iki ek koşumda satır "üç koşumda üretildi" diyor ve ikisini de adıyla,
ortamıyla sayıyor. Ek koşum yoksa satır **hiç çıkmıyor** — her sonuca
"1 koşum" yazmak okuyana hiçbir şey katmayan bir gürültü olurdu.

**Satır bir kusuru da kapattı (ölçüldü).** Ek koşumda aşama 0 yeniden
koşuyor ve kendi özetini yazıyor. Aşama 7'nin platform/tarih çözümü
**önce** aşama 0'ın özetine bakıyordu, yani künyedeki "Koşum tarihi"
sessizce **ek koşumun** tarihi oluyor ve ana koşumun tarihi kayboluyordu.
Ölçüm: ana koşum 2026-12-23 16:18 iken ek koşumdan sonra künye
2026-12-25 22:40 gösteriyordu. Artık ek koşumda aşama 0'ın özeti
kullanılmıyor; tarih, ek koşumda **yeniden koşmayan** aşama 4/5/3/1'in
özetlerinden geliyor. Ana koşumun tarihi kayıtta **ikinci kez
tutulmuyor**: iki liste zamanla ayrışırdı (A48'in dersi).

**"Tek, eksiksiz son dosya" ölçüldü** (maddenin istediği denetim). Ana
koşumun sonuç zip'indeki **19 dosyanın 19'u** ek koşumun zip'inde de var;
üstüne üç dosya ekleniyor (ana koşumun sıralaması, koşum kaydı, yeni
aşama 7 özeti). Sebebi yapısal: sunucudaki devam paketi (`kosum` kapsamı)
sonuç paketinin (`sonuc` kapsamı) **üst kümesi** — `results`, `figures`,
`site`, `logs` bütün, üstüne `interim` ve `docking`. PLIP çıktısı ve
`complexes/` zaten sonuç zip'inde değildi, yani kayıp sayılmıyor. Denetim
teste bağlandı; bu yapı bozulursa test düşer.

**"Gelişmiş" sekmesi.** A68'in adım aralığı ve A69'un test seçimi "Tara"
sekmesinden **taşındı**. Dört kural da tutuyor:
* **(i) Her seçenek bir yerde.** Kutular "Tara"da yinelenmiyor; orada
  yalnızca "Gelişmiş sekmesine geç" düğmesi, sekmede de "Tara'ya dön".
* **(ii) Değişiklik "Tara"da görünür.** Eskiden yalnızca bir SAYI vardı
  ("3 ayar değiştirildi") ve o da kutunun kendi başlığındaydı. Kutu ayrı
  bir sekmeye taşınınca "Şifreli gönder" düğmesine basan kişi onu hiç
  görmeyebilirdi; bu yüzden artık **adlarıyla** bir liste üretiliyor ve
  "Ne olacak?" kutusunda tek tek yazıyor: *"Gelişmiş sekmesinde
  varsayılandan farklı 2 ayar var: başlangıç adımı: 2. Beyne geçebilir
  mi? / İlaç benzerliği; bitiş adımı: 3. Hedefe uyanlar tahmin
  ediliyor."* Adlar kayıttan geliyor, sayfada elle yazılı değil.
* **(iii)** Sekme adı adrese yazılmıyor. **(iv)** Panel varsayılan kapalı.

**"Yerine yenisi geçti" işareti.** Ek koşum bırakılınca "Sonuçlar"
sekmesinde bir kutu açılıyor: indirilecek **doğru dosyanın** ek koşumun
paketi olduğunu, ana koşumun her şeyinin onun içinde de bulunduğunu ve
ana koşumun dizesinin silinmemesi gerektiğini yazıyor. **Eski sonuç
ekrandan kaldırılmıyor:** ek koşum henüz bitmedi ve bitmeyebilir de;
elde olanı silmek, olmayan bir şeyi vadetmek olurdu.

**A71 hâlâ AÇIK.** Kalanlar: elle yükleme yolu (7 günü geçmiş iş için;
ön koşulu ölçüldü ve tuttu), iki ek analizin kendiliğinden zincirlenmesi
(künye satırı zinciri zaten taşıyabiliyor), yan hedefleri çoğaltmak
(Arat'ın bilimsel kararı) ve **gerçek Colab'da uçtan uca deneme** —
kalan her parça ona bakıyor.

**Test:** `tests/test_yan_hedef_olcumu.py` 98 → **144 denetim**
(16 bölüm).

### 2.76 A71 dördüncü iş: elle yükleme yolu ve ek koşum zinciri (25 Aralık 2026)

**Elle yükleme yolu.** Ek koşum normalde ana koşumun "devam paketini"
sunucudan okuyor. O paket işin **7 günü** dolunca siliniyor; ayrıca sonucu
başka bir bilgisayarda indirdiysen sunucuda sana ait bir şey kalmıyor.
Artık defterde bir kutu var: **"ana koşumun sonuç zip'i"**. İndirdiğin
dosyanın yolunu oraya yazınca işçi sunucuya **hiç gitmiyor**.

Dosya **sunucuya yüklenmiyor**, doğrudan Colab oturumunda açılıyor. İki
sebebi var: sunucudaki girdi tavanı 8 MB (sonuç paketi bundan büyük
olabiliyor) ve dosyanın sunucudan geçmesine gerek yok — sunucu zaten
içeriği göremiyor (A43).

İki ayrı düzen de kabul ediliyor: sayfadan indirilen **sonuç** paketi
(üyeler `results/…`, hedef öneki yok) ve sunucudan inen **devam** paketi
(üyeler `<hedef>/results/…`, `paket.json` var). Hangisi olduğu bulunup
ekrana yazılıyor; yanlış dosyayı yükleyen kişi "hiçbir şey olmadı" ile
bırakılmıyor.

**Dürüst sınır:** sonuç paketinde `interim/` ve `docking/`un büyük kısmı
**yok**. Yani bu dosyadan aşama 1-4 tekrar koşturulamaz. Hangi aşamaların
sürülebildiği **diske bakılarak** bulunuyor, paketin iddiasına göre değil;
hiçbiri sürülemiyorsa koşum başlamıyor ve sebebi yazılıyor.

**Ölçüldü (gerçek örnek paketle):** 74 üyenin 73'ü açıldı (atlanan tek üye
`.nojekyll`), 3,7 MB; o dosyadan sürülebilen aşamalar **5-6-7** çıktı.
GNINA'nın ihtiyacı olan üç dosya (poz SDF'i, reseptör, kutu) pakette var.
**Güvenlik ölçüldü:** yüklenen zip güvenilmez girdi sayılıyor; yol kaçışı
(`../../`), sürücü harfi ve izinsiz uzantı denemelerinin **dördü de**
engellendi, kök dışına hiçbir dosya çıkmadı.

**Ek koşum zinciri ve kapanan kusur.** A70'te kart, iş bir ek koşumsa
**baştan gizleniyordu**. Yani tasarımda yazan zincir — iş 1 → iş 2 (yan
hedefler, işlemci) → iş 3 (CNN, GPU) — sayfadan **hiç kurulamıyordu**.
Artık gizlenmiyor: **koşmuş** ek analizler listeden düşüyor, kalanlar
teklif ediliyor.

Koşmuş olanlar **iki kaynaktan** biliniyor, çünkü ikisi de tek başına
yetmiyor: işin kendi özeti her zaman elde ama yalnızca **son halkayı**
bilir; paketteki kayıt (`logs/ek_kosum_kaydi.json`) zincirin **tüm
geçmişini** bilir ama yalnızca "Tam raporu aç" denmişse elde olur. Kayıt
bozuksa sessizce "hiç koşmadı" diye okunmuyor — öyle okunsaydı sayfa
koşmuş bir analizi yeniden teklif eder, kullanıcı aynı işi ikinci kez
koştururdu. Hepsi koştuysa kart **sessizce kaybolmuyor**, zincirin
bittiğini yazıyor.

**Ölçüldü:** iş 2'nin devam paketi iş 1'inkinin **her dosyasını** taşıyor
(13 → 15 dosya, eksik yok) ve iş 3 (CNN) kendi başlangıç aşamasından (5)
sürülebiliyor. Yani son işin sonucu, ana koşumun her şeyini taşıyan **tek
dosya** oluyor.

`tests/test_yan_hedef_olcumu.py` **144 → 193 denetim.** İçlerinden biri
uçtan uca kanıt: sunucu kasıtlı olarak ulaşılmaz yapılıyor ve paket
yine de açılıyor. Yani "dosya sunucuya gitmiyor" iddiası koda
bakarak değil, **koşturarak** doğrulanıyor.

### 2.77 A72 birinci tur: sitenin ikinci dili — İngilizce (25 Aralık 2026)

**Arat'ın kararları.** Kapsam: önce site ve işçi mesajları; `README.md` ile
Colab defteri sonraya. İlk açılış dili: tarayıcının diline göre (İngilizceyse
İngilizce), seçim sonra hatırlanıyor. İngilizce metni ben yazıyorum, Arat
gözden geçirecek.

**Mekanizma.** `docs/dil.js` klasik betik — modül değil, çünkü yayındaki
sayfalar çift tıklanarak da açılıyor ve kullanıcının indirdiği sonuç zip'i
diskten açılıyor; `file://` ile açılan sayfada modül ithali engellenir ve dil
düğmesi sessizce yok olurdu. Sözlük ayrı bir dosyada (`docs/dil-en.js`,
yalnızca veri, 163 anahtar).

**Türkçe sözlük YOK, çünkü gerekmiyor.** Sayfanın kendi metni zaten Türkçe;
İngilizce sözlükten geliyor. İki faydası var: ana sayfa 595 kB, iki dili de
gömsek iki katına çıkardı; ve betik hiç çalışmasa bile sayfa Türkçe okunur
kalıyor.

**Anahtarlar elle değil, betikle.** `src/dil_anahtarlari.py` metin taşıyan her
bloğa `data-dil="anahtar"` ekliyor ve Türkçesini `docs/dil-kaynak.json`a
çıkarıyor. Elle yazılsaydı 163 blokta biri unutulurdu ve sayfa değişince liste
bayatlardı. Betik ikinci koşumda hiçbir şeyi değiştirmiyor (ölçüldü); anahtar
metinden türetilmiyor, çünkü metin düzeltilince anahtar değişir ve çeviri
sessizce düşerdi.

**Parçalı metin.** Sayfadaki 72 blok cümle ortasında vurgu taşıyor. Her
parçayı ayrı anahtar yapsaydık İngilizce kopuk parçalar hâlinde çıkardı; tek
düz metin yapsaydık vurgular kaybolurdu. Bu yüzden blok
`["düz", {"b": "kalın"}, " devamı"]` olarak duruyor ve `dil.js` parçaları tek
tek `createElement` ile kuruyor — sayfaya ham HTML yazmadan (bu projede o yol
yasak).

**Form kutuları korunuyor.** 13 `<label>` bir onay kutusu ya da radyo düğmesi
sarıyor. Çeviri o kutuyu yeniden kurmuyor; sayfadaki **ögenin kendisini**
yerine koyuyor. Kopya konsaydı iki şey bozulurdu: kutunun işaretli durumu ve
`hesapla.js`in `id` ile tuttuğu bağ — kullanıcının tıkladığı kutu artık
okunmayan bir kopya olurdu. Ölçüldü: çeviriden sonra kutu aynı öge, işareti
korunmuş.

**Sekme adları: görünen ad çevriliyor, kimlik Türkçe kalıyor.** `data-sekme`
hem ekranda görünen ad hem sekmenin kimliğiydi; `ac()` onunla buluyor,
rozetler onunla saklanıyor. Çevirseydik dil değişince açık sekme kaybolur ve
rozet başka bir ada yazılırdı. Görünen ad ayrı bir özniteliğe alındı
(`data-sekme-en`); İngilizcesi olmayan sekme Türkçe kalıyor, ki üretilen sonuç
sayfaları bozulmasın. Ölçüldü: dil değişince açık sekme açık kaldı, rozet
korundu, `ac()` Türkçe kimlikle çalışmaya devam etti.

**Dil adrese YAZILMIYOR**, yalnızca tarayıcı belleğinde. Adresin "#" kısmı
eşleştirme dizesini — yani şifre anahtarını — taşıyor; oraya dil yazılsa dize
bozulurdu. Ölçüldü: dil değişince adres değişmedi.

**Çevrimdışı.** `dil.js` ve `dil-en.js` `ORTAK_DOSYALAR` listesine eklendi.
Eklenmeseydi kullanıcının indirdiği sonuç zip'i diskten açılınca dil düğmesi
hiç çalışmaz, sayfa sessizce yalnız Türkçe kalırdı.

**Bu turda yazdığım iki kusur bulunup kapandı.** `uygula()` sayfayı çevirirken
seçili dili güncellemiyordu: `uygula("en")` sonrası `secili()` hâlâ "tr"
diyordu, yani betiklerin ürettiği metin öteki dilde kalırdı. Ve tema
seçicinin etiketi, öge sayfaya eklenmeden `id` ile aranıyordu — etiket boş
kalıyordu.

**ÇEVİRİ KISMİ VE SAYFA BUNU YAZIYOR.** İngilizce seçilince en üstte bir kutu
çıkıyor ve hangi parçaların hâlâ Türkçe olduğunu tek tek sayıyor. Ölçüldü:
İngilizce kipte ekranda 287 Türkçe metin parçası kalıyor ve **hepsi**
betiklerin ürettiği ya da hedef kataloğundan gelen metin — elle yazılan
sayfanın 163 bloğunun tamamı çevrildi. Bunu yazmamak "sayfa İngilizce" demek
olurdu; bu araç ölçülmemişi ölçülmüş gibi göstermiyor.

**Kalan (ikinci tur):** `hesapla.js` (133 dize), `poz-bolum.js` (38),
`hesapla-hedefler.json` (243), `07_yayinla.py` (575), `kapak.py` (77) ve
işçinin cümleleri. `docs/index.html` elle yazılmış değil — `kapak.py`
üretiyor, yani çeviri üreticiye girer.

**Tam paket bir kusur yakaladı.** `test_yan_hedef_olcumu.py`in iki denetimi,
panelin özniteliklerinin yan yana yazılmasını şart koşuyordu; araya
`data-sekme-en` girince kaldılar. Sayfada bozulan bir şey yoktu — rozet
özniteliği yerindeydi. Denetimin niyeti "bu panelde rozet özniteliği var",
sırası değil; yazılışı niyete uyduruldu, denetim silinmedi.

`tests/test_dil.py` **yeni: 81 denetim.**

### 2.78 A74: TEMALARA FİGÜR KATMANI, SONRA "HEPSİ SADE" DENİNCE İKİNCİ TUR (25 Aralık 2026)

Temalar bugüne kadar yalnız renkti. Arat figürlü, etkileşimli temalar
istedi. `docs/sahneler.js` (yeni dosya) dört sahneyi çiziyor: **Deniz**,
**Yılbaşı** ve yeni iki tema **Moleküller** ile **Gece gökyüzü**. Açık,
Koyu, "Cihazımın ayarı" ve Yüksek karşıtlık sahnesiz kaldı.

**Katmanın kuralları (hiçbiri değişmedi).** Tuval `position:fixed;
z-index:-1; pointer-events:none`, `aria-hidden="true"`, yazdırmada yok,
sekme gizlenince döngü duruyor, hareketi azalt açıkken tek durağan kare
çiziliyor, dışarıdan hiçbir dosya inmiyor (kütüphane, resim, yazı tipi
yok), seçim adrese yazılmıyor. Sahne yalnız o tema seçilince çıkıyor.

**Arat dördünü de denedi ve "hepsini sade buldum, daha belirgin istiyorum"
dedi. İkinci tur bunun üzerine yapıldı.**

**Belirginlik nereden geldi.** Önce sayfanın geometrisi ölçüldü: sayfadaki
bütün metin `.kutu` içinde, yani ortadaki 48rem'lik sütunda duruyor; kenar
boşluğunda hiç yazı yok. İlk turda bu bilinmiyordu ve figürün her yerde
metnin altına girebileceği varsayılmıştı, bu yüzden saydamlık tavanı her
yerde 0.36'da tutulmuştu. İkinci turda iki bölge ayrıldı:

| | eski | yeni |
|---|---|---|
| katmanın opaklığı | 0.55 | **0.9** |
| maskenin solgun platosu | 0.40, ±23rem'e kadar | **0.20, ±25rem'e kadar** |
| saydamlık tavanı (`EN_KOYU`) | 0.36 | **0.60** |
| kenarda figür gücü | 0.20 | **0.54** (≈3 katı) |
| metnin arkasında figür gücü | 0.22 | **0.18** (daha temiz) |
| ölçülen en kötü metin karşıtlığı | 4.86 | **6.50** (sınır 4.5) |

Yani figürler belirginleşirken metin daha da rahat okunur oldu. Telefonda
maske yok (sütun bütün genişliği kaplıyor), orada opaklık 0.32 ve en kötü
karşıtlık 5.0.

**Sahnelerde ne var.**

- **Yılbaşı** (Arat'ın saydığı figürler): kar kümeleri, çam siluetleri,
  **ren geyikli kızak** (iki geyik, koşum ipi, sıçrayan bacaklar, kırmızı
  burun, kızakta hediyeler), kurdeleli **hediye** kutuları, imleç
  yaklaşınca el sallayan **zencefilli kurabiye**, kar. **Kırmızı** eklendi.
  Tıklayınca hediyelerden biri zıplıyor.
- **Deniz** (Arat'ın saydığı figürler): dipte **kum** şeridi, **deniz
  yıldızları**, **kabuklar**, yürüyen ve imleçten kaçan **yengeçler**,
  kuma saplanmış **batık tahta gemi** ve güvertesinde parıldayan açık
  **hazine sandığı**, sürekli sahnede olan **iki tür kaplumbağa**
  (Caretta caretta iri başlı ve amber, Chelonia mydas yeşil; kabuk levha
  sayıları da farklı), balıklar, arada geçen **köpekbalığı**, nadiren
  geçen **eski denizaltı**. Tıklayınca yakındaki kaplumbağalar dönüyor.
- **Moleküller:** atomlar iki kat iri, bağlar kalın, her yedinci atom
  ikinci element rengiyle daha büyük; imlecin yakınında **benzen halkası**
  çift bağlarıyla kendini çiziyor.
- **Gece gökyüzü:** imlecin çevresindeki yıldızlar takımyıldız gibi
  bağlanıyor, büyük hilal, kayan yıldızlar ve **tıklanan yere gelip plazma
  atışı yapan bir gece ejderhası** (dalış izi, iki halkalı patlama).

**Telif kararı.** Arat ejderhanın bir filmdeki belirli karakter olmasını,
o karakterin eksik kuyruğu ve kırmızı protez kanatçığıyla birlikte istedi
("yayınlamayız, sonra çıkarırız"). Çizilmedi: depo herkese açık ve
karakter telifli; yayına girmese de kod GitHub'a gidiyor. Yerine o filmin
hiçbir ayırt edici özelliğini taşımayan, bu sahne için çizilmiş özgün bir
ejderha yapıldı; istenen hareket (hızla gelip tıklanan yere ateş etme) ve
kırmızı ayrıntı (kuyruk ucunda bütün, simetrik kırmızı zar) korundu.
Test, kodda telifli karakter adı geçmediğini ayrıca denetliyor.

**Nasıl ölçüldü (yazıp "çalışıyor" denmedi).**

- `tests/test_sahne.py` **129 denetim** — sahne adlarının üç dosyada aynı
  olması; katmanın yeri; pil ve gizlilik (fetch/XHR/Image/http/import
  yok); üç sayfanın ve beş yayın klasörünün betiği yüklemesi ve
  kopyaların kaynakla birebir aynı olması; **maskenin platosunun metin
  sütununu tamamen örtmesi** (iki sayı da dosyalardan okunuyor);
  dört temanın HER renginde figür üstündeki metnin WCAG karşıtlığı;
  yanıp sönmenin 3 Hz'in altında kalması; **Arat'ın istediği her figürün
  hem tanımlı hem çağrılıyor olması** (tanımlanıp çağrılmayan figür
  ekranda görünmez).
- `tests/sahne_deneme.mjs` **42 denetim** — betik sahte bir DOM içinde
  gerçekten koşuyor. Bu harness iki gerçek hatayı yakaladı: yılbaşı
  sahnesinde yerel bir `sayi` değişkeni dıştaki `sayi()` işlevini
  gölgeliyordu (sahne çöküyordu) ve sahte gözlemci süzgeçsiz olduğu için
  sonsuz özyineleme çıkıyordu (betik artık `data-sahne`yi yalnız
  değiştiyse yazıyor).
- **Gerçek tarayıcı:** katman opaklığı 0.9 (telefonda 0.32), maske
  uygulanıyor, `pointer-events:none`, `z-index:-1`; tıklayınca hedefteki
  dolu piksel 88'den **852**'ye çıkıp sönüyor (ejderha ateş ediyor);
  yılbaşında üst bant 3738'den **11240** piksele çıkıyor (kızak geçiyor);
  kare aralığı dört sahnede de ortanca **16.7 ms** — sahnesiz temayla
  aynı, en kötü 28-33 ms; telefonda yatay taşma yok.
- Erişilebilirlik denetimi birinci turda iki **gerçek** kusur bulmuştu:
  gece yıldızları tam saydamsızlıkla çiziliyordu (gövde yazısı 2.98'e
  düşüyordu) ve yılbaşı karı 3.76 veriyordu. Tavan (`EN_KOYU`) bunun
  üzerine eklendi.

**Oyun alanı.** `A74_SAHNE_OYUN_ALANI.html` (depo kökü, çift tıklayınca
açılır): dört sahne, hazır ayarlar, koyuluk ve maske kaydırakları, WCAG
uyarısı ve kopyalanabilir özet. Arat sahneleri burada deneyip karar verdi.

**A74 KAPANDI.** Bu oturumda ayrıca iki eksik bulundu ve
`DUZELTILECEKLER.md`ye yazıldı: **A76** (yayındaki beş örnek sayfa
`dil.js` yüklemiyor, İngilizce düğmesi çıkmıyor) ve **A77** (gövde yazı
tipi 16 px'e çivili; tarayıcının yazı boyutu ayarı yok sayılıyor).

### 2.78 A73: siteye logo ve sekme simgesi (25 Aralık 2026)

**Arat'ın kararı: "B işareti."** Önce üç geometrik taslak gösterdim (altıgen
+ dalga, kabuk + altıgen, tarama halkası); Arat üçünü de beğenmedi ("çok
basitler, düz çizgilerden oluşuyorlar") ve maskotu bal porsuğu yaptı. Üç bal
porsuğu denemesi çizdim, onları da beğenmedi. Sonunda B taslağı ile düz
oturumda çizilmiş porsuk taslağını (`A73_LOGO_TASLAK.svg`) yan yana görüp
B'yi seçti. **Logo = deniz kabuğu spirali + ortasında altıgen çekirdek.**
Maskot yine bal porsuğu ama logo değil.

**İki dosya, çünkü iki ayrı yer.** `docs/simge.svg` sekme simgesi:
tarayıcı onu **tek başına** yüklüyor, sayfanın tema değişkenlerini göremiyor,
bu yüzden rengini işletim sisteminin açık/koyu ayarından alıyor.
`docs/simge.js` ise sayfadaki başlık işareti: orada sayfanın değişkenleri
var, o yüzden `--mur`'u kullanıyor. Tek dosya yapılsaydı biri yanlış renkte
kalırdı.

**Betik, çünkü dört yer.** İşaret dört sayfa kaynağında görünüyor
(`docs/hesapla.html`, `docs/index.html`, `src/kapak.py`,
`src/07_yayinla.py`). Dördüne elle kopyalansaydı işaret değişince dördünü
birden düzeltmek gerekirdi ve biri unutulurdu (A48).

**İşaret başlığın İÇİNE değil ÖNÜNE konuyor.** `dil.js` çeviri yaparken
başlığın metnini baştan yazıyor. İşaret başlığın içinde olsaydı dil
değiştiğinde **silinirdi**. Önüne konunca çeviri ona hiç dokunmuyor.

**Renk ölçüldü.** Yedi temanın hepsinde (Açık, Koyu, Deniz, Yılbaşı,
Moleküller, Gece gökyüzü, Yüksek karşıtlık) işaret ayrı renk alıyor ve
zeminle çakışmıyor. `simge.js` içinde hiç ham renk yok; olsaydı altı temada
yanlış dururdu.

**Ölçülen bir engel kapandı.** Sayfanın güvenlik kuralı `img-src blob:`
diyordu: sayfa kendi dosyasından bile resim yükleyemiyordu ve tarayıcı
simgeyi **engelliyordu** (konsolda `violates ... img-src blob:`). `'self'`
eklendi — yalnızca bu sitenin kendi adresi açıldı, dışarıdan resim hâlâ
yüklenemez.

**Çevrimdışı.** `simge.js` ve `simge.svg` `ORTAK_DOSYALAR`a eklendi;
eklenmeseydi indirilen sonuç zip'i diskten açılınca simge kayıp olurdu.

**KALAN, DÜRÜSTÇE:** SVG sekme simgesinin tarayıcıda **gerçekten çizildiği
ölçülmedi.** Dosyanın sayfadan erişilebildiği ölçüldü (HTTP 200, güvenlik
kuralı engellemiyor), ama önizleme penceresi sekme şeridini göstermiyor.
Safari eski sürümlerde SVG simgeyi desteklemiyor ve PNG yedeği üretilmedi.
Bu yüzden A73 "simge görünüyor" diye yazılmıyor.

**İki oturum aynı anda.** Bu iş yapılırken başka bir oturum aynı klasörde
A74'ü yapıyordu. `62f2f29` commit'i bu işin bir kısmını kendi içine aldı
(`kapak.py`, `07_yayinla.py`, `index.html`) ama `simge.js` ile `simge.svg`
dışarıda kaldı; o commit'te depo bir an için kırıktı — kaynaklar var olmayan
dosyaları çağırıyordu. Bu commit onu kapatıyor.

`tests/test_simge.py` **yeni: 37 denetim.**

### 2.79 A72 ikinci tur, ilk dilim: "Ne olacak?" kutusu (26 Aralık 2026)

**Sorun.** `dil.js` sayfanın HTML'indeki metinleri çeviriyor. Ama sayfanın en
çok okunan metinlerinin bir kısmı HTML'de durmuyor: `hesapla.js` onları
çalışırken üretiyor. `dil.js` onlara ulaşamaz.

**Çözüm.** `hesapla.js`e `T("anahtar", "Türkçesi")` yardımcısı kondu.
Türkçesi KODDA duruyor — karşılığı olmayan bir anahtarda metin sessizce
kaybolmasın; Türkçesi görünsün ve yanında "(Türkçe)" yazsın. Yani eksik
çeviri boş bir kutu değil, görünür bir eksiklik olur.

**Değerler `{ad}` ile giriyor, `${}` ile değil.** `${}` cümleyi derleme
sırasında parçalara böler; o zaman çevirmene tek parça cümle kalmaz ve
İngilizcede kelime sırası değiştirilemezdi. `T()` yer tutucuları sonradan
dolduruyor.

**Dil değişince yeniden çiziliyor.** Betiğin yazdığı metinler dil
değiştiğinde eski dilde kalırdı. `onko-dil` olayında `ne_olacak_yenile()`
çağrılıyor; o işlev kutuyu önce boşaltıp baştan yazdığı için ikinci kez
çağrılması güvenli. Ölçüldü: İngilizceye geçip Türkçeye dönünce kutu birebir
aynı.

**BİLEREK ÇEVRİLMEYENLER.** `"Sonuçlar"` ve `"Gelişmiş"` sekmenin görünen adı
değil KİMLİĞİ; `String(x.kisa) === "Yerleştirme"` ise bir karşılaştırma.
Çevrilselerdi dil değişince açık sekme kaybolur, rozetler başka bir ada
yazılır ve süre tahmini hiç çalışmazdı. `test_dil.py` üçünü de ayrıca
denetliyor.

**Kutuda hâlâ Türkçe kalan iki yer var ve sebebi ölçüldü:** kapının gerekçe
cümlesi ve ilaç-benzerliği etiket adları KATALOGDAN (`hesapla-hedefler.json`)
geliyor; katalog henüz çevrilmedi. Kapsam notu bunu yazıyor, yani sayfa
"İngilizce" diye bir iddiada bulunmuyor.

**Test düzeltmesi.** Sözlükte artık iki kaynaktan anahtar var: sayfanın
HTML'inden gelenler ve betiğin ürettiği metinler. `test_dil.py`in "fazla
anahtar yok" denetimi ikisini ayırmadığı için betik anahtarlarını fazlalık
sayıyordu; denetim ikisinin birleşimine bakacak şekilde düzeltildi, niyeti
(sahipsiz çeviri kalmasın) korundu. 81 → **91 denetim.**

### 2.80 A72 ikinci tur, ikinci dilim: kurulum ve koşum ekranı (26 Aralık 2026)

`hesapla.js`te anahtara bağlı metin **31 → 107**. Ayar özeti, rozetler, adım
aralığı uyarıları, hedef bilgisi, kendi hedefini ekleme, molekül sayacı,
dosyadan yükleme, hazır kütüphane, işçi durumu ve aşama şeması çevrildi.

**İki tuzak çıktı; ikisini de ölçüm buldu, tahmin değil.**

**1. Yüklenirken kurulan sabit, dili dondurur.** `DURUM_METNI` dosya
yüklenirken bir kez kurulan bir sabit nesneydi. Çeviriyi oraya koysaydım
`T()` o anda çalışır ve dil sonradan değişince metin ESKİ DİLDE kalırdı.
İşleve çevrildi: her çağrıda o anki dile bakıyor. `test_dil.py` sabitin geri
gelmesini engelliyor.

**2. Yeniden kurmak, kullanıcının seçimini siler.** Dil değişince "Ek
analizler" kutusunun yeniden kurulması gerekiyor (yoksa içindeki notlar eski
dilde kalıyor). Ama o kutuyu kuran işlev radyo düğmelerini de baştan
yaratıyor ve ilkini işaretliyor: kullanıcının seçimi SESSİZCE sıfırlanırdı.
Bu, projenin en sevmediği kusur türü (A33: gizli kalan ayar sonucu sessizce
değiştiremez). Çözüm: seçim önce kopyalanıyor, kutu kurulduktan sonra geri
konuyor.

Kapı ve ADMET kutusunu kuran işlev de aynı şeyi yapıyor, ama orada
çevrilmesi gereken **tek satır** vardı (`ib-liste`). Onu ayrı bir işleve
aldım ve kutuyu hiç baştan kurmuyorum — daha az riskli yol.

Tarayıcıda ölçüldü: varsayılandan farklı bir ek analiz seçimi, kapı seçimi
ve ADMET kutusu dil değişince **korundu**; Türkçeye dönünce metinler
**birebir aynı**; konsol hatası yok.

**İngilizcede "1 lines".** Türkçede çoğul eki yok ("1 satır", "5 satır"), bu
yüzden doğrudan çeviri İngilizcede bozuk okunuyordu. Çoğul kuralı
kurmak yerine sayıyı sona alan bir diziliş seçildi ("Lines skipped: 1"),
hem 1'de hem 50'de doğru okunuyor.

**İki test daha düzeltildi**, yine aynı sebepten: metnin satıra nasıl
bölündüğünü sabitliyorlardı. `test_adim_araligi.py` ve `test_is_kuyrugu.py`
artık cümlenin anahtarına ve ayakta kalan sözlerine bakıyor.
`test_dil.py` 91 → **94 denetim.**

### 2.81 A72 ikinci tur, üçüncü dilim: sonuç ekranı (26 Aralık 2026)

`hesapla.js`te anahtara bağlı metin **107 → 247**. Ek koşum kartı ve zincir
metinleri, künye tablosunun bütün etiketleri, aday kartları ve ADMET özet
cümleleri, örnek paket şeridi, ham tablo, indirme/iptal/silme ve pano
mesajları, "Nasıl çalışıyor" tablolarının başlıkları.

**ETİKET ÇEVRİLİYOR, DEĞER ÇEVRİLMİYOR.** Künye tablosunun sol sütunu
("Ön eleme kapısı", "Redocking (protokol doğrulaması)", "BBB modeli")
çevriliyor. Sağ sütun PAKETTEN geliyor: hedefin tam adı, ROC-AUC, eşik,
platform adı. Onlar o koşumun kaydıdır, sayfanın cümlesi değil; çevirmek
kaydı değiştirmek olurdu. Tarayıcıda ölçüldü: dil değişince etiketler
İngilizce oldu, değerler kılını kıpırdatmadı.

**AÇILMIŞ PAKET EKRANLARI DA YENİLENİYOR.** Künye tablosu, aday kartları,
örnek şeridi ve "Nasıl çalışıyor" tabloları bir kez çiziliyordu. Dördü de
`onko-dil` olayında yeniden çiziliyor. Hiçbiri bir SEÇİM taşımıyor — hepsi
önce boşaltıp baştan yazıyor — o yüzden ikinci kez çağrılmaları güvenli;
ikinci dilimdeki "Ek analizler" kutusunda durum farklıydı ve orada seçim
kopyalanıp geri konuyor.

**Örnek şeridi için paketin boyutu saklanıyor** (`ornek_bayt`). Şerit "kaç
kB indi" diye yazdığı için yeniden yazılması bu sayıyı gerektiriyor;
saklamasaydık şerit tek dilde donup kalırdı: sayfanın geri kalanı
İngilizce, şerit Türkçe.

**Kapsam notu güncellendi.** "Adım listesi" ve "Ne olacak? kutusu" artık
çevrildiği için nottan çıktı. Çevrilmiş bir bölümü "eksik" diye saymak,
sayfanın kendi durumu hakkında YANLIŞ söz söylemesi olurdu — notun değeri
doğru olmasından geliyor. Notta kalanlar: katalog (hedef adları, kapı
gerekçeleri, filtre ve uç nokta açıklamaları, adım adları), işçinin
Colab'dan gönderdiği cümleler, ve sonuç paketinin kendi taşıdıkları.

**ALTI test düzeltildi ve biri GERÇEK bir test kusuruydu.** Beşi yine
metnin satıra nasıl bölündüğünü sabitliyordu. Altıncısı farklı:
`test_is_kuyrugu.py` künye işlevinin penceresini **sabit 4000 karakterle**
kesiyordu (aradığı `function tabloyu_ciz` sınırı dosyada hiç yok, yedek yol
çalışıyordu). İşlev `T()` ile uzayınca son satırlar pencerenin DIŞINDA
kaldı ve sayfada hiçbir şey eksik olmadığı hâlde dört denetim düştü.
Pencere artık bir sonraki işlev tanımına kadar gidiyor.
`test_dil.py` 94 → **98 denetim.**

### 2.82 A72 ikinci tur, dördüncü dilim: yardımcı dosyalar (26 Aralık 2026)

Altı dosya çevrildi: `poz-bolum.js` (35 metin), `hesapla-hedef.js` (11),
`hesapla-dosya.js` (14), `hesapla-sifre.js` (6), `hesapla-sonuc.js` (3),
`hesapla-poz.js` (1). Sayfanın betikle yazdığı metin **323 anahtar**.

**`T()` KENDİ DOSYASINA TAŞINDI** — `docs/dil-metin.js`. Yardımcı
`hesapla.js`in içindeydi. Ama `hesapla.js` bu altı dosyayı çağırıyor; onlar
yardımcıyı `hesapla.js`ten alsaydı **dairesel bağımlılık** olurdu (A alır
B'yi, B alır A'yı). Kendi dosyasında duruyor: herkes oradan alıyor, kimse
kimseyi beklemiyor.

**TARAYICI DIŞINDA DA ÇALIŞIYOR.** Yardımcı doğrudan `window.OnkoDil`e
bakıyordu. Testler bu modülleri **Node'da** çalıştırıyor ve orada `window`
TANIMSIZDIR: `test_is_kuyrugu.py`in iki denemesi "window is not defined" ile
düştü. Artık `typeof window !== "undefined"` ile `window`ün kendisi de
yoklanıyor. `test_dil.py` bunu denetliyor, yani aynı tuzağa ikinci kez
düşülmez.

**3B BÖLÜMÜ GÖRÜNTÜLEYİCİYİ SIFIRLAMADAN YENİLENİYOR.** Notları `hazirla`
yazıyor, ama onu yeniden çağırmak 3B görüntüyü sıfırlar ve kullanıcının
açtığı molekülü kaybettirirdi. Yalnızca notları yeniden yazan
`yazilari_yenile` eklendi; bunun için işlenen dosya listesi saklanıyor.
Aynı ilke ikinci dilimdeki "Ek analizler" kutusunda da geçerliydi: orada
seçim kopyalanıp geri konuyor.

**BİR ANAHTARDA TÜRKÇE HARF BİLEREK KALDI.** `paket.satirlar-yok`, sonuç
paketindeki alanın ADINI yazıyor: `"satırlar"`. O bir cümle değil, veri
dosyasındaki gerçek alan adı. Çevirseydik okuyucu pakette olmayan bir alanı
arardı. `test_dil.py` bu anahtarı ayrıcalık olarak biliyor ve gerçekten o
alan adını taşıdığını ayrıca doğruluyor — ayrıcalık sessiz bir boşluk
olmasın diye.

**YAMA YÖNTEMİ DEĞİŞTİ.** Metin bloklarını elle hizalamaya çalışmak sürekli
kırıldı (dosyada 4 boşluk, yamada 6). Satır temelli bir yama yardımcısı
yazıldı: benzersiz bir çapa satırını bulup ifadenin parantezleri kapanana
kadarki satırları değiştiriyor, yeni metni dosyanın KENDİ girintisine göre
hizalıyor. `test_dil.py` 98 → **108 denetim.**

### 2.83 A72 dördüncü tur: kapak, sonuç sayfaları, işçi mesajları (26 Aralık 2026)

**Çeviri işi bitti.** Sitenin dört metin kaynağının dördü de İngilizce.
Madde Arat İngilizceyi gözden geçirene kadar açık.

**ÜRETİLEN SAYFALAR (`src/sayfa_dili.py`).** Kapak (`docs/index.html`) ve
beş sonuç sayfası (`docs/<hedef>/sonuc.html`) Python'un ürettiği sayfalar;
elle `data-dil` yazmak her üretimde kaybolurdu. Bu yüzden üretici yazarken
sayfayı kendiliğinden anahtarlıyor (`anahtarla_guvenli`; hata olursa sayfa
anahtarsız ama sağlam çıkar).
- Anahtar METİNDEN hesaplanıyor (FNV-1a, ileri ve geri, "s." + 16 harf),
  yerinden değil: sayfanın düzeni değişse de çeviri yerinde kalır.
- Sayılar `{0}`, `{1}` olup `data-dil-s="21|0.31"` içinde saklanıyor; 21
  bileşik de 30 bileşik de tek çeviriyle gider. CYP3A4 gibi adların içindeki
  sayılara dokunulmuyor; CHEMBL203 ve `Erlotinib_control` tümüyle tutucuya
  gidiyor.
- Künye satırı (`<b>etiket</b>değer`) iki anahtara, " · " ile birleşmiş
  ADMET uyarıları tek tek parçalara bölünüyor (yoksa her birleşim ayrı
  çeviri isterdi).
- Bağlantılar ve sınıflı `span`lar KORUNUYOR (`data-dil-koru`): `dil.js`
  metni yazarken onları yerinde bırakıyor.
- İki kez koşmak aynı sonucu veriyor; kapak her üretimde yayındaki
  anahtarlı sayfaları yeniden okuduğu için bu şart.

Aynı anahtar işlevi `dil.js`te de var (`OnkoDil.deger`): betiğin tarayıcıda
yazdığı tablo hücreleri (ADMET uyarıları, "ölçülmedi", "21 / 21 bileşik")
metinden çevriliyor; tablo `onko-dil` olayında yeniden çiziliyor. Python ile
tarayıcının AYNI anahtarı hesapladığını `test_sayfa_dili.py` Node ile
sınıyor: ayrışsalar sayfadaki her metin "(Türkçe)" görünürdü ve hiçbir
Python testi bunu fark etmezdi.

İngilizceler `src/sayfa_ingilizce.py`de (`CEVIRI` + `DEGERLER`; 54 ADMET
hücresi dokuz uç nokta × üç düzey × iki biçim kalıbından üretiliyor). Katalog
cümleleri `katalog_ingilizce`den kendiliğinden geliyor. Sözlük:
`docs/dil-en-sayfa.js`, 491 anahtar, ORTAK dosyalarda ve her hedef
klasöründe kopyası var.

**İŞÇİ MESAJLARI (`src/isci_dili.py`, `src/isci_ingilizce.py`).** İşçiye
DOKUNULMADI. Kalıplar işçinin kaynak kodundan Python'un sözdizimi ağacıyla
(`ast`) çıkarılıyor: `bildir(...)`, `uyarilar.append(...)`, `raise
ValueError(...)` — 77 kalıp. Sayfa gelen Türkçe cümleyi kalıpla eşleştirip
değişken parçaları İngilizceye aynen koyuyor (`OnkoDil.isci`). Üç faydası:
sunucuya giden veri biçimi değişmedi; eski işçi defteri ve eski paketler de
çevriliyor; işçide bir cümle değişirse YANLIŞ çeviri yapışmaz, cümle Türkçe
kalır ve test düşer.

**YENİ METİN EKLENİNCE:**
`py -3 -X utf8 src/sayfa_dili.py --eksik docs/index.html docs/*/sonuc.html`
çevirisi olmayanı listeler → İngilizcesi `src/sayfa_ingilizce.py`ye →
`--yaz`, `--sayfaya docs/*/sonuc.html`, kapak yeniden üretilir. İşçi için
`py -3 -X utf8 src/isci_dili.py --eksik` → `src/isci_ingilizce.py`.

**HÂLÂ TÜRKÇE (sayfanın kapsam notunda yazılı):** bir sonuç paketinin
kendi taşıdığı değerler; sayfanın tanımadığı bir işçi cümlesi (yeni ya da
kırpılmış). Sözlükte olmayan bir hedefin koşumunda tablo değerleri de Türkçe
kalır, "(Türkçe)" işareti olmadan (veri değeri).

**TARAYICIDA ÖLÇÜLDÜ:** kapakta ve EGFR sonuç sayfasında İngilizce kipte
ekranda Türkçe metin kalmadı (harfsiz Türkçe kelimeler de arandı), bağlantı
ve onay kutusu yerinde, Türkçeye dönüş çalışıyor, konsolda hata yok.

### 2.84 A78: FİGÜRLÜ TEMALAR BAŞTAN ÇİZİLDİ (26 Aralık 2026)

2.78'deki A74 çizimlerinin, koyuluk ayarlarının ve maskesinin YERİNE geçer.
Neler çizildiği ve ölçümler `DUZELTILECEKLER.md` A78 maddesinde; burada
yalnız kodu değiştirecek kişinin bilmesi gerekenler var.

**Dosyalar.** `docs/sahneler.js` motor: döngü, ölçü, fare, maske, ipucu
cümlesi, yavaş cihaz kuralı. `docs/sahne-<ad>.js` tek sahnenin çizimi;
kendini `OnkoSahne.ekle("<ad>", ...)` ile tanıtır, kendi döngüsünü
KURAMAZ (test engelliyor). Değişiklikten sonra beş hedef klasöründeki
kopyalar da yenilenmeli; `tests/test_sahne.py` bayt bayt karşılaştırıyor.

**Bozulmaması gereken üç karar:**

1. Dört sahne dosyası her temada, aynı sırayla isteniyor. "Yalnız gerekeni
   indir" diye hafifletmek, seçilen temayı sunucuya söyler ve sayfadaki
   gizlilik sözünü bozar.
2. Metnin arkasındaki maske gücü 0,14. Hesap bembeyaz figüre göre; bu
   yüzden sahneye istenen renk konabilir, ama maske artırılırsa Moleküller
   ilk sınırı aşan tema olur (4,80; sınır 4,5).
3. Moleküller atomları ve çubukları TEK resimden basıyor. Çizgiyle (stroke)
   çizmeye dönülürse eski ekran kartlarında 15 kareye düşüyor.

**İki ayrı yavaşlık, iki ayrı çare.** Hesap 13 ms'yi aşıyorsa kare sayısı
30'da tutulur; ekran kartı geride kalıyorsa (kareler arası 60 ms üstü)
çözünürlük en çok iki kez düşer. İkisi karıştırılınca çözünürlük boşuna
düşüyordu.

**Molekül verisi.** Altı yapının atom sayısı ve her atomun bağ sayısı testte
formülle karşılaştırılıyor. Marizomib etiketi glioblastomda sağkalımı
uzatmadığını da yazıyor (DOI 10.1093/neuonc/noae053).

### 2.85 A80: YENİ LOGO, SEDEFLİ KABUK (26 Aralık 2026)

2.78'deki A73 çiziminin YERİNE geçer; oradaki "neden betik, neden başlığın
önünde" açıklamaları geçerli. Seçim ve ayrıntı `DUZELTILECEKLER.md` A80'de.

**Şekli değiştirmek için:** `src/simge_ciz.py` düzenlenir, sonra
`py -3 src/simge_ciz.py --resim`. Bu komut `docs/simge.js`in yalnız çizim
bölümünü, `docs/simge.svg`yi, beş hedef klasöründeki kopyaları,
`favicon.ico`yu ve `apple-touch-icon.png`yi yeniler. Üretilen dosyalar elle
düzeltilirse `tests/test_simge.py` düşer.

**Rengi değiştirmek için:** `docs/temalar.css`teki `--simge-*` satırları.
Açık ve koyu temanınki değişirse `simge_ciz.py`deki `ACIK` / `KOYU` da
değişmeli: sekme simgesi sayfanın renklerini göremiyor (test karşılaştırıyor).

**Yeni tema eklerken** altı `--simge-*` değişkeni de verilmeli; kabuğun dış
çizgisi zeminden en az 3 kat ayrılmalı.
### 2.86 A81: STEREO ARTIK GÖRÜNÜYOR (26 Aralık 2026)

**Sorun neydi.** Denizel doğal ürünler stereo merkez bakımından zengin. Bir
SMILES'ta merkez **belirtilmemişse** 3B konformer üretimi (`embed_molecule`,
`enforceChirality = True`) o merkez için kendiliğinden bir yön seçer; molekül,
hiçbir etiket taşımadan, **keyfî bir stereoizomer** olarak yerleştirilir.
Kodda bunu sayan ya da pozun girdi stereosunu koruyup korumadığını denetleyen
bir yer yoktu.

**Önce ölçüldü** (`olcumler/a81_stereo_sayimi.py`, 4206 standartlaştırılmış
molekül): **1319 molekülde (%31,36)** en az bir belirtilmemiş stereo ögesi
var — 21657 atom merkezinin 3693'ü, 4154 çift bağın 51'i. 261 molekülde hiç
stereo ögesi yok. Yani bu bir köşe durumu değil, kütüphanenin üçte biri;
madde etiket düzeyinde kapanmadı, iş yapıldı.

**Ne yapıldı (üçü de ETİKET, hiçbiri KAPI DEĞİL).**
1. `common.stereo_durumu()` / `_stereo_say()`: molekül başına dört sayı
   (atom merkezi toplam/belirsiz, çift bağ toplam/belirsiz). `descriptors()`
   bunları yazıyor, yani etiket aşama 1-3 tablolarına oradan giriyor.
   Okunamayan SMILES'ta değerler **-1**, yani "bakılamadı"; **0** ise
   "bakıldı, temiz". İkisi ayrı yazılıyor (`YENILIK_DENETIMI.md` E3).
2. Ligand defteri: `stereo_notu` sütunu ("stereo BELİRSİZ: 2/5 merkez" gibi)
   ve sayılar. Boru hattının kendi sütunları varsa onlar kullanılıyor, yoksa
   defter SMILES'tan kendisi hesaplıyor — eski koşumların defteri de
   cevap verebilsin diye.
3. `common.poz_stereo_denetimi()`: yerleştirme pozunun stereosu, girdide
   **belirtilmiş** merkezler bakımından karşılaştırılıyor. PDBQT stereo
   bayrağı taşımaz, stereo 3B koordinatlardan yeniden çıkarılır; bu yüzden
   SDF → PDBQT → RDKit yolunda kiralite dönebilir. Aşama 4 en iyi pozu,
   `poz_ciktilari.py` sitedeki her pozu denetliyor; sonuç
   `docking_results.csv`de `poz_stereo` sütunu ve SDF alanı olarak duruyor.
   Stereosu değişen poz **atılmaz**, işaretlenir ve konsola uyarı basılır.

**Poz denetimi de ölçüldü:** beş yayın koşumunun pozlarında
`docking_poses_best.sdf` 104 poz (83 korundu, 21 girdide belirtilmemiş) ve
`docking_poses_top3.sdf` 312 poz (249 korundu, 63 girdide belirtilmemiş);
**0 poz değişti, 0 poz bakılamadı**. Yani bugünkü kurulumda yol stereoyu
koruyor — denetim bir onarım değil, sessizce bozulursa haber verecek bir
nöbetçi.

**Temkinli yön:** simetrik moleküllerde alt yapı eşleşmesi birden çok
olabilir; herhangi biri stereoyu koruyorsa "korundu" denir. "Değişti" ancak
hiçbir eşleşme korumadığında yazılır, yani denetim yanlış alarm vermemeye
çalışır.

**Sayfada:** "Her ligandın akıbeti" bölümünde bir paragraf kaç ligandda
belirtilmemiş stereo olduğunu ve bunun **eleme sebebi olmadığını** yazıyor;
poz denetimi koşmuşsa korunan/değişen poz sayısını da. Koşmamışsa bunu açıkça
söylüyor ("bakılmadı" ile "bakıldı, temiz" ayrı). Üç cümlenin de İngilizcesi
`src/sayfa_ingilizce.py`de.

**Arat'a kalan tek karar:** belirsiz stereolu moleküle birden çok izomer
koşulsun mu (süre katlanır; A20 mantığıyla isteğe bağlı olmalı).
`DUZELTILECEKLER.md` A81.

### 2.87 A83: KÜNYEDE TOHUM, GİRDİ ÖZETİ VE KODUN SÜRÜMÜ (26 Aralık 2026)

**Künye alan alan tarandı** (`site/veri.json`, `koken_bilgisi()`):

| İstenen | Durum (tarama öncesi) |
|---|---|
| Vina sürümü | VARDI (aşama 4 özetinden) |
| GNINA sürümü | YOKTU |
| OpenBabel sürümü | YOKTU |
| Tohumlar (seed) | Künyede YOKTU — ama her aşama özetinde `_seed` olarak duruyordu |
| Girdi kütüphanesinin özeti (sha256) | Künyede YOKTU — ama aşama 1 özetinde dosya adı, boyut ve sha256'nın ilk 16 hanesi duruyordu |
| Deponun git sürümü | HİÇBİR YERDE YOKTU |
| Atıf metni | YOK — kasıtlı, Y8 kararına bağlı |

**Yapılan.**
* `common.arac_surumu()`: dış aracın sürüm satırı. Bayrak zinciri
  `00_setup.py`dekinin aynısı (`--version`, `-V`, `--help`) ve **rc == 0
  şartı** var — o şart orada gerçek bir hatayı yakalamıştı (GNINA'nın
  bağlayıcı hatası "sürüm" diye kaydediliyordu). Sürüm sorusu
  `package_versions()` içinde sorulmuyor: o her özet yazımında koşuyor ve
  her seferinde üç alt süreç açmak aşamaları yavaşlatırdı. Bunun yerine
  aracı **gerçekten kullanan** aşama kendi özetine yazıyor: obabel → aşama 4,
  gnina → aşama 5. Böylece künye, sayfayı üreten makinenin değil **koşumun**
  araçlarını anlatıyor (aynı tuzağa "Koşum platformu" alanında düşülmüştü,
  bkz. 2.68).
* `common.depo_surumu()`: kodun git commit'i ve çalışma ağacının temiz olup
  olmadığı. `write_summary` her özete `_depo` olarak basıyor (süreç başına
  tek git çağrısı, önbellekli). İzlenmeyen dosyalar kirli sayılmıyor: koşum
  çıktıları ve girdi kütüphanesi depoda değil, her koşumda "kirli" yazmak
  bilgi taşımazdı.
* Künyeye eklenen alanlar: `tohumlar`, `girdi_kunyesi`, `depo_surumu`,
  `obabel_surum`, `gnina_surum`, `atif_metni` (kasıtlı `None`). Hepsi
  **koşumun kendi özetlerinden** okunuyor; eski bir koşumda alan yoksa
  `None` kalıyor.

**DÜRÜSTÇE: doğrulanmayan kısım.** `arac_surumu()`nun mekanizması `git
--version` ile doğrulandı (çalışıyor), ama **vina/gnina/obabel ile
doğrulanmadı**, çünkü bu makinede üçü de kurulu değil (`bin/` altındaki iki
dosya Linux ikilisi). Kurulu olmayan araçta "YOK", çalıştırılamayan araçta
"bilinmiyor" döndüğü ölçüldü; gerçek sürüm satırı ancak araçların kurulu
olduğu bir koşumda görülecek.

**Sayfadaki insan okunur künyeye yalnızca iki satır eklendi**
("Rastgelelik tohumu", "Kodun çalışma ağacı"). Sebebi A72: künye satırının
**değeri de** çeviri anahtarı alıyor ve anahtar metnin kendisinden
hesaplanıyor. Değerinde koşuma göre değişen bir **metin** olan bir satır
(dosya adı, commit kimliği, sha256, araçların sürüm cümlesi) her koşumda
başka bir anahtar üretir; sözlükte karşılığı olamaz ve İngilizce sayfada
Türkçe kalırdı. Bu alanlar makine okunur künyede duruyor — A83'ün istediği
de zaten oydu. Sayfada göstermek için `sayfa_dili.SAYI` "tanıtıcı"
kuralının onaltılık kimlikleri de kapsaması gerekir; o değişiklik
`docs/dil.js`i de ilgilendirdiği (ikisi aynı anahtarı hesaplamak zorunda) ve
var olan bir çeviri satırının anahtarını değiştireceği ölçüldüğü için karar
Arat'a bırakıldı.
### 2.88 A67: "SINIRI BİZ UYDURMADIK, ÖLÇTÜK"İN DAYANAĞI SAYFADA (27 Aralık 2026)

**Sorun neydi.** Her ADMET ve BBB etiketinin yanında bir **yakınlık** sayısı
var: molekülün, modelin eğitim setindeki en benzer moleküle Tanimoto
benzerliği. 0,30'un altı "modelin eğitim kimyasının dışında" sayılıyor ve
sayfa bunun için "bu sınır uydurulmadı, **ölçüldü**" diyordu. Ama dayanak
olarak yalnızca **eğitim setinin kendi içindeki** yakınlık ortancasını
(0,75–0,84) gösteriyordu. O sayı eşiğin **nerede durduğunu** anlatır; eşiğin
**hataya karşılık geldiğini** anlatmaz. 25 Aralık'ta gerçek ölçüm yapılmıştı
(`olcumler/y7_cikti/`: on uç noktanın onunda da eşiğin altında ROC-AUC daha
düşük, ortalama düşüş 0,161, en keskini P-gp 0,897 → 0,536) ama o sayılar
hiçbir sayfada yazmıyordu — ölçülmüş bir şeyin ölçüldüğü söylenmiyordu.

**ROC-AUC nedir, kısaca.** Modelin iki molekülü — biri gerçekten riskli, öteki
değil — doğru sırada dizme olasılığı. 1,0 kusursuz, **0,5 yazı tura kadar**.
Bir uç noktada 0,5'e yaklaşan sayı, o moleküller için etiketin **hiçbir bilgi
taşımadığı** anlamına gelir.

**Ne yapıldı.** `admet_modelleri.esik_basarisi()` yeni. Sınav (test)
kümesindeki her molekülün **eğitim katlamasına** en yakın komşusu bulunuyor,
moleküller eşiğin altında ve üstünde diye ikiye ayrılıyor, ROC-AUC iki yanda
**ayrı** hesaplanıyor. Eşik gerçekten hatanın sınırındaysa alttaki sayı
üstekinden düşük çıkıyor.

- **Fazladan iş yok.** Hesap eğitimin kendi içinde yapılıyor: sınav kümesi,
  etiketleri ve olasılıkları zaten elde. Modeli diskten yükleyip yeniden
  çalıştırmak gerekmiyor.
- **Neden yalnızca eğitim katlaması.** Dosyadaki bütün moleküllere
  bakılsaydı her sınav molekülü **kendini** bulurdu, yakınlık 1,0 çıkardı ve
  ölçüm hiçbir şey ölçmezdi. Teste bu durumu gösteren bir denetim kondu.
- **Hesap tek yerde.** BBB kartı da aynı işlevi çağırıyor, kendi kopyasını
  yazmıyor; eşik de oradan geliyor. İki yere yazılsaydı biri değişince ikisi
  farklı şey ölçerdi.
- **Sayı uydurulmuyor.** Bir yanda 10'dan az molekül kalırsa ya da o yan tek
  sınıflıysa ROC-AUC **tanımsızdır**: `None` yazılıyor ve **sebebi** de
  yazılıyor ("eşiğin bu yanında 10'dan az molekül var" / "tek sınıflı").

**Kart sürümleri 3 → 4 (ADMET ve BBB).** Eski kart sessizce kullanılmaz:
uyarı basılıp model yeniden eğitilir. **Yeniden eğitim veriyi tekrar
indirmez** (veri seti diskte önbellekli) ve tohum sabit olduğu için **aynı
modeli** yeniden üretir — yani yayındaki sayılar değişmez, yalnızca kart
zenginleşir. Önbellek parmak izi `AM.KART_SURUMU`'nu okuduğu için orada elle
değiştirilecek bir sayı yok.

**Nerede görünüyor.**
- **Yayın sayfalarında** (aşama 7): "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI" paragrafı —
  her uç noktanın eşik altı / üstü ROC-AUC'si, kaç uç noktada düştüğü ve
  0,5'in ne demek olduğu.
- **`hesapla` sayfasında:** künye tablosunda "Yakınlık eşiğinin ölçülmüş
  karşılığı" satırı. Sayılar **kullanıcının kendi koşumunun** kartlarından;
  `hesapla.js` içinde hiçbir sayı yazmıyor.
- **İkisi de kayıtta yoksa** "bu koşumun kaydında yazmıyor" diyor (kural 7).

**Doğrulandı.** P-gp uç noktası baştan eğitilip işlev koşturuldu; ölçüm
betiğinin sayılarıyla **birebir** aynı çıktı: eşik altı 0,5364 (32 molekül),
eşik üstü 0,8968 (263 molekül), tam test ROC-AUC 0,8846.

**Projenin kendi denetimi metnimi yakaladı.** `tests/test_is_kuyrugu.py`,
`hesapla` sayfasında "ROC-AUC" sözcüğünden hemen sonra rakam gelmesini
yasaklıyor; sebebi, sayfaya sabit yazılmış bir başarı sayısının başka bir
kütüphaneyle eğitilmiş modelin başarısını bugünkü koşuma mal etmesi.
Benim cümlemdeki "ROC-AUC 0,5" bir ölçüm değil, "yazı tura" seviyesinin
tanımıydı — ama denetim bunu ayırt edemez. Denetimi gevşetmek yerine cümle
"0,5'lik bir ROC-AUC" diye yeniden kuruldu: anlam aynı, kural duruyor.

**Bilinen sınır (yeni değil).** Çeviri anahtarının içinde uç nokta **adları**
düz metin geçiyor; yer tutucu olan yalnızca sayılar. Kullanıcı bir kısım uç
noktayı kapatırsa (A69) anahtar başka olur ve cümle İngilizce sayfada Türkçe
kalır. Hemen üstündeki "SINIR — BU KÜTÜPHANE..." cümlesi 25 Aralık'tan beri
aynı biçimde çalışıyor; düzeltmesi `docs/dil.js`i de ilgilendirdiği için
A83'teki açık soruyla aynı aileye bırakıldı.
