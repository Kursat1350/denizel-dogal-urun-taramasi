# YENİLİK DENETİMİ — özgünlük ve rakip araç defteri

**Bu dosya ne işe yarar:** OnkoSilico'nun hangi parçası literatürde zaten var,
hangisi yok; benzer araçlar ne yapıyor; biz nasıl öne çıkabiliriz; onlara
bakarak kendimize ne katabiliriz. Bu soruların **tek listesi** burası. Arat
istediği bir oturumda "şu maddeye bak" diyebilir; her oturum bu dosyayı okuyup
nereden devam edeceğini bilir.

**Bu dosya ne DEĞİL:** hata ve eksik listesi değil — o `DUZELTILECEKLER.md`.
Sınır şu: "kod yanlış çalışıyor" oraya, "kod doğru çalışıyor ama bu özellik
rakipte var / bizde yok / yayında iddia edilemez" buraya yazılır. Bir madde
ikisini birden ilgilendiriyorsa (ör. metal içeren reseptörler) iki dosyada da
durur ve birbirine referans verir.

## Kurallar (her oturum uyar)

1. Madde numaraları **Y** ile başlar (`Y1`, `Y2`…), `DUZELTILECEKLER.md`'nin
   `A` kodlarıyla karışmasın diye.
2. **Yeni bir rakip araç, yeni bir makale ya da "bunu biz de yapmalı mıyız"
   sorusu** fark edilince, sorulmasa bile buraya yazılır. Hiçbir şey sadece
   konuşmada kalmaz.
3. **Kapanan madde silinmez**: "KAPANDI (tarih)" ve ne karar verildiği yazılır,
   B bölümüne taşınır.
4. **Her iddianın kaynağı gösterilir.** "Bunu kimse yapmamış" diye yazılmaz;
   "aradığım yerlerde bulamadım" diye yazılır ve nerede arandığı söylenir.
   Kaynağı gösterilemeyen bir özgünlük iddiası iddia sayılmaz.
5. **Okunan makale ile okunmayan makale ayrılır.** Tam metni okunmamış her
   kaynağın yanına "(tam metin okunmadı)" yazılır; o kaynaktan alınan sayı
   yeniden kullanılmadan önce makalenin kendisinden doğrulanır.
6. Her madde sade dille yazılır: soru ne, bulgu ne, neden önemli, ne yapılacak.
7. Kodu değiştirecek bir karar çıkarsa burada **karar** olarak durur, işin
   kendisi `DUZELTILECEKLER.md`'ye madde olarak geçer.

Öncelik: **YÜKSEK** = yayın iddiasını doğrudan etkiliyor, **ORTA** = sonucu ya
da kabul şansını etkileyebilir, **DÜŞÜK** = iyi olur.

---

## A. AÇIK MADDELER

### Y1. Geriye dönük zenginleştirme ölçümü YOK — YÜKSEK
- **Soru:** Aracın tarama başarısını neyle kanıtlayacağız?
- **Bulgu:** 3324 denetim **yazılımın doğru çalıştığını** gösteriyor, tarama
  başarısını değil. Rakiplerin hepsi bunu ölçmüş: DockM8 DUD-E ve DEKOIS
  alt kümeleri üzerinde, Anyone Can Dock CASF-2016'nın 147 kompleksi üzerinde
  (ikisinin de tam metni okundu).
- **Neden önemli:** Hakemin soracağı ilk şey bu. Bu ölçüm olmadan "araç
  çalışıyor" cümlesinin arkasında hiçbir sayı yok.
- **Ne yapılacak:** En az bir hedefte (EGFR önerilir, çünkü beş koşumun
  içinde referansı geçen tek hedef o) aktif + çeldirici kümesiyle **EF1** ve
  **adjusted logAUC** ölçülsün. Kod oturumu işi.
- **Durum:** açık, başlanmadı.

### Y2. Sistematik kayıp — BEŞ KOŞUMDA ÖLÇÜLDÜ, İDDİA DOĞRULANMADI (25 Aralık 2026) — YÜKSEK
- **Soru:** "Boru hattı en umut verici molekülleri sistematik olarak
  kaybediyor" bulgusu yayınlanabilir mi?
- **ESKİ BULGU (10 Aralık, tek koşum, EGFR):** tüm kütüphanede 3B konformeri
  üretilemeyen molekül %5,5 (11/200); ML'in seçtiği ilk 20 adayda %45 (9/20)
  — **8,2 kat zenginleşme**. Bu, defterdeki en umut verici *yeni* gözlemdi.
- **YENİ ÖLÇÜM (25 Aralık, beş yayın koşumu, 23 Aralık koşumları):**
  **8,2 kat zenginleşme DOĞRULANMADI.**
  | hedef | ML havuzu | konformersiz | ilk 20'de |
  |---|---|---|---|
  | egfr | 105 | 0 (havuzda) | 0 |
  | vegfr2 | 155 | 9 (%5,8) | **0** |
  | ache | 105 | 0 | 0 |
  | maob | 105 | 0 | 0 |
  | met | 105 | 0 | 0 |
  - **Sıfırların anlamı:** dört hedefte konformer denemesi skorlamadan
    ÖNCE yapılmış, başarısız molekül ML havuzuna hiç girmemiş — yani o
    dört hedefte bu ölçüm **yapılamıyor** ("%0" değil, "ölçülemedi").
    EGFR'de 1 molekül böyle düştü; AChE/MAO-B/c-MET'te hiç konformer
    hatası yok.
  - **Zenginleşme yalnızca VEGFR2'de ölçülebiliyor** ve orada **yok**:
    9 konformersiz molekülün ML sırası 155 içinde 49-102 (ortanca **72**,
    havuz ortancası 78); ML skorları 6,188 / diğerleri 6,150 — fark yok;
    **ilk 20'de hiçbiri yok**.
  - **Yerleştirme zaman aşımı tarafı da aynı** (A7 ölçümü): tek zaman
    aşımına uğrayan ligand ML sıralamasında 18/21'di, yani alt dilimde.
- **DOĞRULANAN KISIM — kayıp KİMYASAL olarak sistematik:** konformeri
  üretilemeyen moleküller belirgin biçimde daha büyük ve çok halkalı:
  ağır atom 37,8 / 19,7 · halka 6,2 / 2,0 · dönebilen bağ 4,3 / 2,9.
  Kayıp **hiçbir hata vermeden** oluyor (bunu ligand defteri görünür
  kılıyor).
- **YAYINDA NE SÖYLENEBİLİR:** "en umut verici molekülleri kaybediyor"
  **söylenemez** — ölçüm bunu desteklemiyor. Söylenebilecek olan:
  *hazırlık adımının başarısızlığı moleküler büyüklük ve halka sayısıyla
  sistematik olarak ilişkili, sessiz gerçekleşiyor, ve araç bunu ligand
  defteriyle sayılabilir kılıyor.* Bu daha zayıf ama **ölçülmüş** bir
  iddia.
- **Ölçüm:** `olcumler/y2_cikti/sonuc.txt` (beş koşumun kendi dosyaları,
  yeniden koşum yapılmadı).
- **Durum:** ÖLÇÜLDÜ. Açık kalan: aynı ölçüm, konformer denemesi
  skorlamadan SONRA yapılan bir koşumda beş hedefte de tekrarlanmalı
  (şu an yalnızca VEGFR2 bu sırayla koşmuş).


### Y3. GNINA'nın iki ölçüsü ayrışıyor — ORTA
- **Soru:** CNNaffinity konsensüs bileşeni olarak kalacak mı?
- **Bulgu (ölçüldü, A50):** `ca9` redocking'i Vina ile geçemedi (5,944 Å),
  GNINA'nın **CNNscore**'u doğru pozu üste aldı (1,813 Å; GNINA'nın kendi
  araması 0,989 Å). Ama **CNNaffinity iki hedefte de YANLIŞ pozu** üste koydu
  — ve aşama 6 onu konsensüs bileşeni kullanıyor.
- **Neden önemli:** Literatürde GNINA genelde Vina'dan üstün diye geçiyor
  ([McNutt 2021](https://doi.org/10.1186/s13321-021-00522-2)) (tam metin
  okunmadı); iki ölçüsünün ayrıştığına dair somut bir uyarı yayınlanabilir.
- **Ne yapılacak:** Karar Arat'ta (A50'nin sonundaki üç karar). Seçenekler:
  CNNaffinity'yi konsensüsten çıkarmak, ağırlığını düşürmek, ya da bırakıp
  sitede ayrışmayı yazmak.
- **Durum:** karar bekliyor.

### Y4. Metal içeren reseptörlerin hazırlanması — SİTE TARAFI YAPILDI (25 Aralık 2026) — ORTA
- **Soru:** `ca9`/`ca2` sorununu rakipler nasıl çözüyor?
- **Bulgu:** Çözmüyorlar. Anyone Can Dock "metal-güvenli reseptör hazırlama"
  diye bir özellik sunuyor ama makalede **kendi sınırını yazıyor** (tam metin
  okundu): karbonik anhidraz II'de (PDB 4M2U) dorzolamidi 1,44 Å ile
  yerleştirmiş, yani iskelet doğru yerde; ama çinkoya bağlanan azotu **yanlış
  atamış** — sülfonamid azotu yerine etilamino azotu — ve Thr199 hidrojen bağı
  şemada hiç görünmemiş. Kendi cümleleriyle: düşük RMSD, metal koordinasyonunun
  doğru temsil edildiğini **göstermez**.
- **Neden önemli:** Bizim `ca9` sonucumuzla birebir aynı sınır. "GNINA kurtardı"
  demek yeterli değil; metal kimyası hâlâ temsil edilmiyor ve bu sitede yazmalı.
  Ayrıca "metal-güvenli hazırlama" diye bir özelliğin ne anlama geldiğini
  (çinko iyonunu korumak ve Gasteiger yük atamasının çökmesini önlemek, kenetleme
  doğruluğunu artırmak değil) biliyoruz artık.
- **YAPILDI (25 Aralık 2026):** "metal koordinasyonu modellenmiyor"
  uyarısı artık iki yerde birden görünüyor: (1) hedef kataloğunda
  (`hesapla-hedefler.json` → `ca2` ve `ca9` için uyarı alanında, yani
  kullanıcı hedefi SEÇERKEN), (2) o hedefle üretilen sonuç sayfasının
  "Yöntem ve sınırlar" bölümünde. Metin tek kaynakta
  (`hedefler.metal_uyarisi`); hangi hedefte geçerli olduğunu
  `hedefler.korunan_metaller` belirliyor.
  **Tuzak (düzeltildi):** `koru_hetero` alanı yalnızca metal taşımıyor —
  MAO-B'de **FAD** (bir kofaktör) var. İlk yazımda uyarı ona da
  çıkıyordu; FAD metal değildir ve yayındaki beş sayfadan birine yanlış
  bir cümle koyacaktı. Artık yalnızca gerçek metal iyonları
  (`METAL_IYONLARI`: ZN, MG, MN, FE, CU, CA, NI, CO, CD, HG, NA, K)
  uyarıyı tetikliyor.
- **Yan bulgu (düzeltildi):** uyarıyı tarayıcıda denerken çıktı — hedef
  seçiciye eşleşmeyen bir değer gelince uyarı kutusu gizleniyor ama metni
  içeride kalıyordu (önceki hedefin uyarısı). `docs/hesapla.js` artık
  metni de siliyor.
- **Durum:** site tarafı KAPANDI. Açık kalan: özellik olarak
  metal-güvenli hazırlama (F1) ve A50'nin karar maddeleri.

### Y5. Deneysel doğrulama yok — YÜKSEK (karar Arat'ta)
- **Soru:** Yayında hiç deney olmayacak mı?
- **Bulgu:** CDK4/6 için denizel tarama yapan çalışma (tam metni okundu)
  taramayı 500 ns moleküler dinamikle ve **MCF-7 hücrelerinde MTT deneyiyle**
  bitirmiş ([Debnath 2025](https://doi.org/10.1371/journal.pone.0313830)).
  Bizde hiç deney yok.
- **Neden önemli:** Yayının iddiası **araç** ise deney şart değil (DockM8,
  Anyone Can Dock, PlasmoDocking, DOCKweb — hiçbirinde deney yok). Yayının
  iddiası **aday molekül** ise deney şart. İkisi karışırsa hakem reddeder.
- **Ne yapılacak:** Önce Y9 (hangi iddia) kararı. Araç yolu seçilirse bu madde
  kapanır; aday yolu seçilirse bir laboratuvar işbirliği gerekir.
- **Durum:** karar bekliyor.

### Y6. Moleküler dinamik yok — ORTA
- **Soru:** Boru hattına MD eklenecek mi?
- **Bulgu:** Taranan denizel çalışmaların neredeyse hepsi MD ile bitiyor
  (Debnath 500 ns; Kirubakaran 2011 MD; Ahmad 2022 üç tekrarlı 100 ns) (son
  ikisinin tam metni okunmadı). Dock2MD boru hattına GROMACS'ı dahil etmiş
  (ön baskı, tam metin okunmadı).
- **Neden önemli:** Bizim konumumuzda MD'nin yeri tartışmalı: araç iddiası için
  gerekmez, aday iddiası için beklenir. Ayrıca MD, Colab'da ücretsiz kaynakla
  zor.
- **Ne yapılacak:** Y9 kararına bağlı. Eklenmeyecekse **neden** eklenmediği
  sitede ve yayında yazılsın (bizim kuralımız: eksik olan şeyin sebebi yazılır).
- **Durum:** karar bekliyor.

### Y7. Uygulanabilirlik ölçüsü hataya kalibre değil — ÖLÇÜLDÜ, EŞİK DOĞRULANDI (25 Aralık 2026) — ORTA
- **Soru:** "0,30'un altı = eğitim kimyasının dışında" eşiği neye göre?
- **Bulgu (eski):** Eşik ölçülmüştü ama **hatayla ilişkilendirilmemişti**:
  modelin 0,30'un altında gerçekten daha çok yanıldığını göstermemiştik.
  Alanın kendi eleştirisi de tam buydu: bir bağımsız değerlendirme,
  ADMET-AI'ın uygulanabilirlik alanının "gözlenen hataya göre kalibre
  edilmediğini", yeni molekülü işaretlemenin işin yarısı olduğunu, asıl
  gerekenin eşiğin ötesinde hatanın **gerçekten** arttığını uç nokta başına
  göstermek olduğunu söylüyor (bağımsız depo, makale değil). admetSAR 3.0
  ise eğitim verisinin 5-95 yüzdelik aralığına göre üçe ayırıyor (araç
  sayfasından okundu, makalesi okunmadı).
- **ÖLÇÜM (25 Aralık 2026, `olcumler/y7_cikti/`):** On uç noktanın
  hepsinde, her modelin **kendi sınav kümesinde**, her sınav molekülünün
  eğitim setindeki en yakın komşusunun Tanimoto'su hesaplandı ve sınav
  kümesi buna göre dilimlendi. **Yeniden eğitim yapılmadı**; 23 Aralık'ta
  eğitilmiş modeller diskten yüklendi. Doğrulama: ölçülen tam ROC-AUC'lerin
  **onu da** model kartındaki sayıyla birebir aynı çıktı, yani bölme ve
  öznitelikler birebir yeniden üretildi.

  | uç nokta | n_test | <0,30 (n) | AUC | ≥0,30 (n) | AUC | fark |
  |---|---|---|---|---|---|---|
  | **BBB (kapı)** | 1519 | 206 | **0,761** | 1313 | **0,937** | +0,176 |
  | P-gp | 295 | 32 | **0,536** | 263 | 0,897 | **+0,360** |
  | hERG | 2760 | 113 | 0,788 | 2647 | 0,831 | +0,043 |
  | CYP3A4 | 1927 | 133 | 0,738 | 1794 | 0,841 | +0,103 |
  | CYP2D6 | 1319 | 99 | 0,793 | 1220 | 0,883 | +0,090 |
  | CYP2C9 | 1149 | 147 | 0,624 | 1002 | 0,824 | +0,201 |
  | CYP2C19 | 728 | 111 | 0,627 | 617 | 0,808 | +0,181 |
  | CYP1A2 | 860 | 111 | 0,832 | 749 | 0,877 | +0,045 |
  | DILI | 94 | 38 | 0,789 | 56 | 0,957 | +0,168 |
  | Ames | 1399 | 112 | 0,618 | 1287 | 0,861 | +0,243 |

- **SONUÇ: 10 uç noktanın 10'unda da eşiğin altında ROC-AUC daha düşük.**
  Ortalama düşüş 0,161. En uç örnek P-gp: 0,897 → **0,536**, yani eşiğin
  altında model neredeyse **rastgele atış**. Kapının kendisi olan BBB
  modeli de uzak kimyada belirgin olarak kötüleşiyor (0,937 → 0,761).
  Yönün onda onunda aynı çıkması tesadüf değil (işaret sınaması: 2⁻¹⁰).
- **Ölçümün kendi sınırları (yayında da yazılmalı):**
  1. 0,2'nin **altındaki** dilim çoğu uç noktada 2-16 molekül; eşik daha
     ince bölünemiyor. Ölçülmüş olan "0,30" sayısının kendisi değil,
     **eşiğin altında hatanın arttığı yönü**.
  2. DILI'nin tüm sınav kümesi 94 molekül; dilimleri 25-31 molekül ve
     0,3-0,4 dilimi (0,986) sıranın dışına çıkıyor.
  3. BBB'de 0,0-0,2 dilimi 16 molekül (0,949) ve sıranın dışında.
  4. Ölçüm her modelin **kendi** sınav kümesinde yapıldı; o moleküller
     eğitimle aynı kaynaktan (ChEMBL / B3DB) geliyor. Deniz doğal
     ürünleri daha da uzakta, yani gerçek ekstrapolasyon bundan **daha
     kötü** olmalı — bu, uyarının lehine bir sınırdır.
- **E2 için ne değişti:** Hakemin "uzaklığı ölçtünüz, peki hata gerçekten
  arttı mı?" sorusunun artık **ölçülmüş** cevabı var; E2 iddiası
  savunulabilir hâle geldi. Kalan iş kod tarafında: bu sayılar **sitede
  yazmıyor** (`DUZELTILECEKLER.md` A67).
- **Durum:** ÖLÇÜLDÜ, SAYILAR ARTIK SAYFADA (27 Aralık 2026). A67 kapandı:
  ölçüm artık bir kerelik değil, **her koşumda** yapılıyor
  (`admet_modelleri.esik_basarisi()`), sonucu model kartına ve oradan
  künyeye giriyor; yayın sayfasında "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI" paragrafı,
  `hesapla` künyesinde bir satır olarak görünüyor. Kayıtta yoksa ikisi de
  "bu koşumun kaydında yazmıyor" diyor. Yani E2 iddiası artık **sayfadan
  doğrulanabilir**: hakem sayıyı belgede değil, sonucun kendi künyesinde
  buluyor.

### Y8. Hangi dergi, hangi iddia — YÜKSEK (karar Arat'ta)
- **Soru:** Yayının tek cümlelik iddiası ne?
- **Yazılmayacak iki iddia (gerekçesiyle):** (1) "Denizel ürünlerden GBM için
  yeni adaylar bulduk" — defalarca yapılmış (bkz. D bölümü) ve **bizim
  sonucumuz negatif**: beş hedefin dördünde referans eşiğini geçen aday yok
  (VEGFR2 0/19, c-MET 0/20, AChE 0/20, MAO-B 0/20; yalnızca EGFR'de 2/7).
  (2) "Yeni bir BBB modeli geliştirdik" — alanın standardı, bkz. D4.
- **Yazılabilecek iddia:** *Tarama boru hatlarının sessizce yanlış cevap
  verdiği yerleri görünür kılan bir araç.* Dört mekanizma: her hedefin ön eleme
  ölçütü ve gerekçesi veri olarak taşınır; her tahminin yanında o molekülün
  eğitim kimyasına uzaklığı yazar; "bakılmadı" ile "temiz" raporda asla aynı
  görünmez; hiçbir molekül sessizce düşmez. Kanıt: beş hedefli gerçek koşum,
  Y2'nin sistematik kayıp ölçümü, Y1'in zenginleştirme ölçümü.
- **Dergi seçenekleri (hepsi ölçüldü — rakipler oraya çıktı):**
  *Journal of Cheminformatics* (DockM8, Anyone Can Dock, doğal ürün ADMET
  karşılaştırması), *Journal of Computational Chemistry* (PlasmoDocking),
  *Journal of Computer-Aided Molecular Design* (DOCKweb), *Nucleic Acids
  Research* web sunucu sayısı (MolModa, CMNPD). İlk hedef J. Cheminformatics
  olmalı — oranın hakemleri "açık kaynak + yeniden üretilebilirlik" iddiasına
  alışkın — ama **Y1 olmadan oraya girmek zor**.
- **Durum:** karar bekliyor.

### Y9. Kampanya tarafı ayrı yayınlanacak mı — ORTA (karar Arat'ta)
- **Soru:** Beş hedefli koşumun kendisi ayrı bir makale olsun mu?
- **Bulgu:** Olursa *Marine Drugs* uygun (Plisson 2019 orada çıktı), ama o
  zaman **gerçek bir pozitif sonuç** gerekir; elimizdeki sonuç negatif.
- **Ne yapılacak:** Negatif sonucu "referans eşiğinin ne işe yaradığını tek
  başına gösteren örnek" olarak araç makalesinin içinde bırakmak en dürüst yol
  görünüyor; ayrı makale için önce pozitif bir koşum lazım.
- **Durum:** karar bekliyor.

### Y10. Kapı gerekçesi alanının yayın dilinde belgelenmesi — YAZILDI (25 Aralık 2026) — ORTA
- **Soru:** E1'deki iddia (kapı bir ayar değil, gerekçesi olan bir veri)
  makalede nasıl anlatılacak?
- **YAPILDI:** `YAYIN_BOLUM_KAPI_GEREKCESI.md` — makalenin "Yöntem"
  kısmına girecek biçimde kurgulanmış taslak bölüm. İçinde: sorunun
  tarifi (A3'ün kendisi), şema (`cns`, `kapi_gerekce`, `kapi_kaynak`
  alanları ve ne işe yaradıkları), `dogrula()`'nın **üç kuralı**
  (gerekçe boş bırakılamaz ve boşsa "yazılmadı" denir; yıl geçen gerekçe
  kaynaksızsa hedef REDDEDİLİR; `cns=false` hedefte gerekçe
  "ÖLÇÜLMÜYOR" demek zorundadır), tek kaynak ilkesi ve bu kuralları
  koruyan testlerin dökümü (`test_hedefler.py` 10c + `test_arayuz.py`).
  Ayrıca **ne iddia edilmediği** ayrı bir başlık: alan gerekçeyi görünür
  kılar, doğruluğunu okuyan değerlendirir.
- **Türkçe yazıldı**, çünkü makale dili ve dergi Y8 kararına bağlı;
  İngilizce gerekirse buradan çevrilecek.
- **Durum:** taslak hazır. Açık kalan: makale dili/dergi (Y8).

### Y11. Konumlandırma: Schrödinger gibi büyük araçların yanında hangi dar alanda öne çıkacağız — YÜKSEK (karar Arat'ta)
- **Soru (Arat, 26 Aralık):** Schrödinger gibi yaptığımız şeylerin çoğunu zaten yapan dev araçların yanında kendimize nasıl yer buluruz? Kullanıcıya bizi tercih etmesi için hangi sebepleri veririz?
- **Cevabın özü:** Schrödinger'le doğruluk ya da kapsam yarışına girilmez; o yarış kaybedilir (Glide, FEP+, Desmond onların evi). Kazanılacak yer, onların oynamadığı dar bir oyun: **"Denizden izole ettiğim bir molekül var; glioblastomaya karşı denemeye değer mi, ve bu cevaba ne kadar güvenebilirim?"** Dört ayak: (1) tek bir kullanıcı ve onun tek işi (yayımlanmamış izolatı olan doğal ürün kimyacısı; E5'in şifreli kuyruğu burada gerçek bir sebep, çünkü yayımlanmamış yapı sunucuda okunmuyor); (2) glioblastoma biyolojisinin kurulum olarak değil VERİ olarak içeride olması (A19 rolleri: ana / eşlik eden telafi / yan etki; kapı gerekçesi E1); (3) dürüstlük bir özellik olarak: uygulanabilirlik hataya kalibre (E2, Y7), "bakılmadı / bakıldı temiz" (E3), kayıp muhasebesi (E7), referans ilaçla kıyas (E4); (4) açık, ücretsiz, tekrarlanabilir sonuç sayfaları. Önerilen vaat cümlesi: **"güvenini ölçen ve söyleyen tarama aracı."**
- **Bulgular (aramada baktıklarım; tam metin OKUNMADI, yalnız arama özetleri):**
  - Schrödinger akademiye lab, bölüm ve kurum lisansı sunuyor; Maestro Viewer akademiye ücretsiz; akademik araştırmacılara web üzerinden FEP+ ve GPU erişimi var. Birçok üniversitenin kurum lisansı var (örnekler: Emory, Stanford). Yani **maliyet tek başına ana argüman olamaz**: gerçek engel uzmanlık, kurulum ve "hangi filtre, hangi hedef" kararı. Bir üçüncü taraf özeti akademik fiyatın yılda 7.500 dolardan başladığını yazıyor; Schrödinger fiyatı kendisi yayımlamıyor, o sayıya yaslanılmaz.
  - Denizel ürün × Schrödinger işi bugün **her makalede elle kuruluyor**: örnek, CMNPD'den 47.450 bileşiğin CDK5'e karşı Glide ve Desmond ile taranması (PMC10608970). Yerine geçeceğimiz şey Schrödinger değil, "her lab boru hattını yeniden kuruyor" adımı.
  - **Çok hedefli, BBB-farkındalıklı glioblastoma taraması fikri yeni değil:** EGFR/PI3Kp110β için QSAR + yapısal tarama + ADMET yapan bir çalışma var (Cancers 2022, PMC9317902), ve AD, GBM, ALS, PD'ye karşı denizel bileşik taraması yapan bir çalışma var (Mol Biotechnol 2022, doi 10.1007/s12033-022-00629-3). Ama ikisi de **araç değil, tek seferlik çalışma**; rol farkındalığı ve açık sonuç sayfası yok. ("aradığım yerlerde bulamadım", "kimse yapmamış" değil.)
  - **Telafi (bypass) mantığı literatürde sağlam:** GBM'de EGFR inhibisyonuna MET kazanımıyla direnç (Jun 2012, Oncogene, doi 10.1038/onc.2011.474); MET inhibitörüne dirençli GBM'de mTOR, FGFR1, EGFR, STAT3, COX-2'nin değişmesi (PMC6335175); EGFR ve MET'e direncin FGFR-SPRY2 yoluyla aşılması (Cell Rep 2020, doi 10.1016/j.celrep.2020.02.014). Bu, A19'daki rol tasarımını destekliyor. **Katalog boşluğu:** FGFR1 (ve IGF1R) bu çalışmalarda öne çıkıyor ama 14 hedeflik katalogda yok (doğrulanacak).
  - DOI'ler kaynak sayfalarından alındı, Crossref ile doğrulanmadı.
- **Açık kararlar (Arat):**
  1. Hedef kullanıcı "izolatı olan doğal ürün kimyacısı" mı?
  2. Vaat cümlesi bu mu?
  3. İnandırıcılık için önce hangisi: **Y1** (geriye dönük zenginleştirme, kod işi, ucuz) mu, **Y5** (bir laboratuvarla birkaç molekülü deneysel sınatma) mı? İkisi birden de olabilir; Y5 olmadan araç "dürüst ama sınanmamış" kalır.
  4. FGFR1 ve IGF1R kataloğa girsin mi? (kod oturumu, ayrı madde)
  5. Büyük araçların evi olan işler (MD, FEP, MM/GBSA: F10, F11) ertelensin mi?
- **Durum:** karar bekliyor.

### Y12. İçerik merkezi + araç: Evrim Ağacı tarzı, dar ve derin bir "Öğren" bölümü ve sosyal medya — ORTA (yön onaylandı; dört ayrıntı varsayılanla)
- **Soru (Arat, 27 Aralık):** Aracın popüler olması için docking, ADMET, Lipinski gibi konuları anlatan bir site ve yapay zekâ görselli kısa sosyal medya videoları. Sonra daraltıldı: "asıl site Evrim Ağacı gibi olsun, konu konu bilgilendirici içerik, ama moleküler düzeyde biyoinformatikle sınırlı"; araç aynı sitede "kendi molekülünü tara" düğmesinden açılsın; ana sayfa şu an boşa duruyor. Anlatımları yapay zekâ yazacak, Arat'a az iş çıkacak, site yavaş yavaş büyüyecek. Son olarak: "internette böyle siteler var mı, sosyal medya hesaplarına da bak."
- **Cevabın özü:**
  1. **Yön mantıklı:** içerik ön kapı, araç o kapıdan geçenin yapacağı iş. "Docking nedir" diye arayan yazıyı okur, "kendi molekülümü deneyeyim" der. Ama Evrim Ağacı gibi **geniş** değil, **dar ve ölçümlü** olmalı (D7'de neden).
  2. **Ana sayfa iki kapıya bölünür:** "Öğren" ve "Molekülünü tara"; tara düğmesi her sayfada görünür. Sonuç bölümleri ayrı bir "Sonuçlar" sayfasına gider. Bu iş `DUZELTILECEKLER.md` **A84**'e yazıldı (kod oturumu).
  3. **Yazıyı yapay zekâ hazırlayabilir, ama yazının altındaki isim Arat'ın:** her yazıda kaynaklar bulunup doğrulanır, Arat yayından önce bir kez okur, yazının altında kaynak listesi, son gözden geçirme tarihi ve "yapay zekâ yardımıyla hazırlandı, Arat kontrol etti" satırı durur.
  4. **Farkı yazı tarzı değil, kendi ölçtüğümüz sayılar yaratır:** 4206 denizel molekülde bir filtreden kaçının geçtiği, kapı gerekçeleri, eşiklerin kaynak tablosu, uygulanabilirlik ölçümü (Y7). Bunlar koşumdan gelir, uydurulamaz; genel "docking nedir" anlatımlarında yoktur.
- **Bulgular:** ayrıntı ve kaynaklar **D7**'de.
  - Türkçe, konu konu, popüler dille MOLEKÜLER BİYOİNFORMATİK anlatan ve aynı yerde araç da sunan bir site **aradığım yerlerde bulamadım** (23 web araması, YouTube'da iki ve TikTok'ta iki arama, AI Blog'un ana sayfası). "Kimse yapmamış" denemez: arama sınırlı, Instagram giriş istediği için bakılamadı.
  - **Biçim olarak en yakını AI Blog** (Arat'ın D6'da gösterdiği site): Türkçe, yapay zekâ yazısı, kaynak doğrulama, yapay zekâ beyanı ve araçlar aynı yerde. Ama konusu geniş (genomik, CRISPR, istatistik) ve gördüğüm kadarıyla denizel molekül ya da ligand tarama yok. Yani "Türkçe + yapay zekâ yazısı + araç" fikri tek başına boş alan değil (D7).
  - **İngilizcede "araç + dürüst anlatım" var:** Rowan (platform + docking ve ADMET'in sınırlarını anlatan blog), SeamDock (eğitim amaçlı docking sunucusu), TeachOpenCADD (ücretsiz kodlu öğretici defterler, ADME süzgeci dahil). Y11'in "güvenini söyleyen araç" hattı İngilizcede boş değil (D7).
  - **Denizel tarafta** çok sayıda tek hedefli sanal tarama makalesi var, ama denizel ürün + araç + öğretici bir arada görmedim (D7).
  - **TikTok'ta** ("moleküler docking", ilk sayfa): ilk sekiz videonun hepsi İngilizce ya da Endonezce/Malayca başlıklı; Türkçe docking anlatımı ve Türkçe biyoinformatik hesabı görmedim. Tek arama, kişiselleştirilmiş sonuç.
  - Türkçe içerik **var ama başka biçimde:** ders, derleme makalesi, atölye, öğrenci topluluğu blogu ve birkaç küçük YouTube kanalı. Docking videoları "Vina'yı nasıl çalıştırırım" ağırlıklı ve izlenmeleri binler düzeyinde.
  - "Lipinski kuralı ADMET nedir" aramasında YouTube'da Türkçe bir anlatım **göremedim**; çıkanlar İngilizce ya da ilgisiz Türkçe videolardı. Tek arama, ilk sayfa.
  - Evrim Ağacı'nın kendi raporuna göre siteye gelenlerin yalnızca %3,64'ü sosyal medyadan (2024); 2021'de %9,61.
- **Çıkarımlar (benim; kanıt değil):**
  1. Docking'in "nasıl çalıştırılır" anlatımı hem Türkçede hem İngilizcede kalabalık. Daha boş görünen yer **"sonucu nasıl okurum, ne kadar güvenirim, neden iki hedefin skoru kıyaslanmaz"**; bu, Y11'deki "güvenini ölçen ve söyleyen araç" vaadiyle aynı hat.
  2. Evrim Ağacı'nın yolu bizim için model değil uyarı: 2010'da kuruldu, kendi sayfasına göre 18 editör, 3 yönetici ve 7 çalışanla yürüyor. Bizim yol: az konu, derin, her biri araca bağlı.
  3. Sosyal medyada başarı ölçütü takipçi değil, **aracın gerçek koşum sayısı** olmalı. Takipçi site okuru demek değil (yukarıdaki %3,64 buna işaret ediyor).
  4. İlk deneme için **YouTube** mantıklı görünüyor: Türkçe docking videoları orada var (küçük kanallar) ve Evrim Ağacı da merkezini oraya taşımış. TikTok'ta Türkçe docking anlatımı görmedim; bu boş alan da olabilir, talep yok da (bu bakıştan ayıramam). Instagram'a bakılamadı: Arat'ın kendi hesabından hashtag ve arama kutusuna bakması gerekir (10 dakika).
- **Riskler:**
  - **Doğruluk:** yapay zekâ yazısı akıcı ama yanlış olabilir; bu bir bilim sitesi. Kaynaksız ya da ölçülmemiş sayı yazılmaz (kural 7). Sayılar koşumdan alınır, bellekten yazılmaz.
  - **Arama motoru:** Google'ın rehberi yapay zekâ kullanımını tek başına yasaklamıyor; değer katmadan çok sayıda sayfa üretmeyi "ölçekli içerik istismarı" sayıyor ve açıklama/yazar bilgisini bekliyor (D7). Yavaş ve az yazı bizim lehimize.
  - **Platform etiketi:** gerçekçi görünen yapay zekâ görüntü/ses için YouTube, Instagram ve TikTok etiket istiyor; veriden çizilen molekül animasyonu bu kapsamın dışında görünüyor ama platform sayfalarını tek tek okumadım (D7).
  - **Tedavi izlenimi:** hiçbir yazı ve videoda "bilgisayar tahmini, tedavi değil" uyarısı eksik olmaz.
  - **Aracın kendisi hâlâ sınanmamış (Y1, Y5):** içerik öğretsin, vaat etmesin.
- **Açık kararlar (Arat; varsayılan yazıldı, değiştirmek isterse A84 güncellenir):**
  1. Bölüm adı: **Öğren**.
  2. Dil: ~~önce Türkçe~~ **DEĞİŞTİ (Arat, 28 Aralık):** site ve yazı gövdeleri de İngilizce olacak (A88).
  3. Her yazıda kaynak + son gözden geçirme tarihi + yapay zekâ satırı: **evet**.
  4. Sonuç bölümleri ana sayfadan çıkıp ayrı **Sonuçlar** sayfasına: **evet**.
  5. İlk üç yazı (öneri): docking skoru ve neden hedefler arası kıyaslanmaz; Lipinski kuralı ve denizel moleküller; kan-beyin bariyeri kapısı.
- **Kapsam ve örnekler (Arat, 27 Aralık, 05:10):** iki siteyi beğendi, "benim kafamdakine yakın, özellikle TeachOpenCADD": biodockify.com/blog ve TeachOpenCADD (ayrıntı **D8**). İstediği: OnkoSilico ile **yakından uzaktan ilgili her biyolojik/hesaplamalı konu** (docking, Lipinski, ADMET gibi) anlatılsın; sosyal medya hesapları da olsun; "ufak, yeni başlayan bir Evrim Ağacı" gibi düşünülsün; **yakında başlanacak.** Bu, daha önceki "dar kal" önerimle çelişmez: kapsam OnkoSilico'nun çevresindeki konular, yani bilgisayar destekli ilaç tasarımı; hepsini aynı anda değil, sırayla. Alanın genel adı D8'de.
- **Sosyal medya kararı (Arat, 28 Aralık 2026, 06:06):** hesaplar **Instagram, YouTube, TikTok ve Twitter (X)**; hepsinde **aynı kısa anlatım videoları** paylaşılacak; **sitede yazdığımız her yazının bir kısa videosu** olacak. Ayrıca **YouTube için daha uzun videolar** hazırlanacak, yine öğretici ve yazdığımız yazılarla ilgili. Hesapları Arat açacak. Aynı gün: dört varsayılan karar (Öğren adı, her yazıda kaynak + tarih + yapay zekâ satırı, ayrı Sonuçlar sayfası) onaylandı; dil kararı "İngilizce de olacak" diye değişti; bundan sonra her yazıda görsel olacak.
  - **Hâlâ açık (Arat'a sorulacak):** (1) videoların dili Türkçe mi, İngilizce mi, ikisi mi (site artık iki dilli); (2) **KARARLAŞTI (Arat, 29 Aralık): SESLİ ANLATIM YOK; anlatım ekran yazısıyla, sessiz.** Müziği de ben seçip hazırlayacağım (Arat, 29 Aralık: "müziği de sen hallet"): telifsiz ya da lisansı ticari kullanıma ve dört platforma açık parçalardan; her parçanın kaynağı ve lisansı yazılacak. Platformların müzik/telif kuralları okunmadı, seçmeden önce okunacak. Ses üretme aracım yok: parça seçip indirmek gerekir, indirme için Arat'tan ayrıca izin alınır. Ses olmadığı için ses aracı, ses lisansı, yapay ses etiketi ve her dile ayrı kayıt soruları DÜŞTÜ; ekran yazısı iki dilde hazırlanabilir (karar Arat'ın, bakılmadı). Önceki "sesli" ve "yapay ses" kayıtları bu karara yerini bıraktı; (3) videolardaki molekül ve protein görselleri de sitedeki gibi gerçek veriden mi çizilecek (site kuralı: yapay zekâyla molekül resmi yok); (4) videolar yazı sayfasından bağlansın mı, yazı videodan.
  - **Benim çıkarımım (kanıt değil):** yazı başına bir video demek, yazı sayısı arttıkça video sayısının da aynı hızda artması demek; dört platforma tek kişi çekiyorsa yayın hızını videolar belirleyebilir. Kısa video aynı dosyayla dört yere gidiyorsa ek iş küçük, ama platformların yapay zekâ etiketi ve süre/oran kuralları ayrı ayrı denetlenmeli (D7'de platform sayfaları tek tek okunmadı). Y12'deki başarı ölçütü önerisi (takipçi değil, aracın gerçek koşum sayısı) geçerli.
- **Durum:** yön onaylandı (Arat, 27 Aralık: "yavaş yavaş geliştiririz"); 05:10'da kapsam ve örnek siteler netleşti, "yakında başlıyoruz" dedi. Kod işi A84'te (bitti; kalanlar A86, A87, A88). Sosyal medya planı 28 Aralık'ta kararlaştı (yukarıdaki "Sosyal medya kararı" maddesi); dört alt soru açık: video dili, anlatıcı sesi, videolardaki görsellerin kaynağı, yazı-video bağlantısı.

---

## B. KAPANANLAR

*(Henüz yok. Kapanan madde silinmeyecek, buraya taşınacak.)*

---

## C. KAYIT

- **29 Aralık 2026 (düz oturum, beşinci kayıt).** Arat iki reel daha attı (`thegeolithic`, `visually.beautiful.chem`) ve "böyle arada yeni videolar atarım, çıkarımlar aklında kalsın" dedi. İkisi de **D10**'a madde 6 ve 7 olarak işlendi, "yedi reelden çıkarım" satırı eklendi. Yeni reel atıldıkça D10'a eklenecek. Aynı oturumda fork'un yarım kalan geri almasını Arat'ın onayıyla attım (`git checkout`). Kod yazılmadı, test koşulmadı (yalnız .md).
- **29 Aralık 2026 (düz oturum, dördüncü kayıt).** Arat Y12'nin 2. sorusunu kesinleştirdi: videolarda **sesli anlatım olmayacak, anlatım ekran yazısıyla**; müziği de **Claude halledecek** (Arat, "müziği de sen hallet"). Aynı gün başka bir oturumda yazılan "sesli anlatım" ve "yapay ses" kayıtları (ikinci ve üçüncü kayıt) bu yüzden geçersiz işaretlendi, silinmedi. Açık: müziğin kaynağı ve lisansı (henüz seçilmedi; parça başına yazılacak), platformların müzik kuralı (okunmadı), ekran yazısının dili. Kod yazılmadı, test koşulmadı (yalnız .md).
- **29 Aralık 2026 (düz oturum, üçüncü kayıt).** Arat: seslendirme **yapay ses** olacak. Y12'ye işlendi. Açık kalanlar: hangi ses aracı ve sesin ticari kullanım lisansı, üç platformun (YouTube, Instagram, TikTok) ve X'in yapay ses etiketi kuralı (platform sayfaları henüz okunmadı), Türkçe sesin kalitesi (denenmedi). Kod yazılmadı, test koşulmadı (yalnız .md). **→ GEÇERSİZ: Arat aynı gün "sessiz, ekran yazılı" dedi (dördüncü kayıt).**
- **29 Aralık 2026 (düz oturum, ikinci kayıt).** Arat Y12'nin 2. sorusuna karar verdi: videolar **sesli anlatımlı** olacak. Y12'ye işlendi. Ses kimin, hangi araçla çekilecek ve altyazı: açık. Kod yazılmadı, test koşulmadı (yalnız .md). **→ GEÇERSİZ: Arat aynı gün "sessiz, ekran yazılı" dedi (dördüncü kayıt).**
- **29 Aralık 2026 (düz oturum).** Arat beş Instagram reeli gösterdi ve "Öğren yazılarımızdan böyle reels, short ve TikTok yapacağız" dedi. Beşine bakıldı, **D10**'a yazıldı. Y12'nin "Instagram'a bakılamadı" notu bu kadarıyla kalktı (yalnız bu beş reel; hesap/hashtag taraması değil). Ses dinlenmedi. Kod yazılmadı, test koşulmadı (yalnız .md).

- **28 Aralık 2026, 06:06 (düz oturum).** Arat sosyal medya planını söyledi: Instagram, YouTube, TikTok ve Twitter (X) hesapları; hepsinde aynı kısa anlatım videoları, sitedeki her yazı için bir video; ayrıca YouTube'da daha uzun öğretici videolar. **Y12**'ye işlendi (dört alt soru açık: video dili, ses, görsellerin kaynağı, yazı-video bağlantısı). Aynı mesajda dil kararı değişti (site ve yazı gövdeleri İngilizce de olacak, `DUZELTILECEKLER.md` A88), dört varsayılan karar onaylandı, her yeni yazıda görsel olacak (A86, A88).
- **27 Aralık 2026, 05:16 (düz oturum).** Arat "evrimağacı sitesini de incele" dedi; **D9** açıldı (Evrim Ağacı Akademi'nin yapısı, arşiv sayıları, bir örnek makalenin biçimi). Ana bulgular: arşivde alt kategori sayıları toplamı 1619 makale; ilaç tasarımı, docking ya da ADMET diye bir kategori yok; Moleküler Biyoloji 4 makale; gördüğüm tek makalede ayrı kaynakça ve gözden geçirme tarihi yok. Kod yazılmadı, test koşulmadı (yalnız .md).
- **27 Aralık 2026, 05:10 (düz oturum).** Arat iki örnek site gösterdi (BioDockify blogu, TeachOpenCADD) ve vizyonu netleştirdi: OnkoSilico ile yakından uzaktan ilgili her biyolojik konuyu anlatan, sosyal medya hesapları olan, ufak ve yeni başlayan bir Evrim Ağacı; yakında başlanacak. **D8** açıldı (iki örnek, alanın genel adı "Bilgisayar Destekli İlaç Tasarımı / CADD", örtüşen konu listesi). **Önemli yeni bulgu:** BioDockify'ın Aralık yazıları, uygulanabilirlik alanı bayrağı gösteren bir ADMET aracını anlatıyor; Y7 ve Y11 için rakip olabilir, **yazıyı ve aracı henüz açmadım.** Kod yazılmadı, test koşulmadı (yalnız .md).
- **27 Aralık 2026 (düz oturum).** Arat, onkosilico.me'yi Evrim Ağacı tarzı bir içerik merkezine çevirme ve sosyal medya fikrini getirdi, "internette böyle site var mı" diye sordu; "web kısmı daha önemli, ikisine de bak" dedi. Cevap **Y12**'ye, bulgular **D7**'ye yazıldı; kod işi `DUZELTILECEKLER.md` **A84**. Aradığım yerlerde (23 web araması, YouTube'da iki ve TikTok'ta iki arama, AI Blog ana sayfası) Türkçe, konu konu, popüler dille moleküler biyoinformatik anlatan ve aynı yerde araç da sunan bir site **bulamadım**. Biçim olarak en yakını AI Blog (geniş konulu, yapay zekâ yazısı + araç); İngilizcede araç + dürüst anlatım var (Rowan, SeamDock, TeachOpenCADD). Türkçe içerik ders, derleme ve küçük YouTube kanalları biçiminde var; TikTok'ta Türkçe docking anlatımı görmedim. **Instagram giriş istediği için bakılamadı:** sosyal medya tarafı eksik, yokluk kanıtı değil. Kod yazılmadı, test koşulmadı (yalnız .md).
- **27 Aralık 2026 (düz oturum).** Arat bir reseptör hazırlama web aracını gösterdi (D6, Docking Hazırlık). Sayfa yalnızca "Loading..." gösterdiği için araç çalıştırılmadı, kayıt sayfanın kendi anlatımına dayanıyor; yazar, lisans ve makale yok. Bizde eksik olan şey rakip değil bir gösteri: reseptör hazırlığı yapılıyor ama kullanıcıya raporlanmıyor (F13). Kod yazılmadı, madde açılmadı.
- **26 Aralık 2026 (düz oturum).** Arat konumlandırma sorusunu sordu: büyük araçların yanında nasıl öne çıkarız? Cevap Y11'e yazıldı (dar alan, güven ölçümü, izolatı olan kimyacı; Schrödinger'le doğruluk yarışı yok). Aramada akademik Schrödinger erişiminin sanıldığından kolay olduğu görüldü, yani maliyet ana argüman değil. Kod yazılmadı; beş karar Arat'ta.
- **26 Aralık 2026 (düz oturum).** F2, F6 ve F8 koda karşı okundu ve deftere taşındı (`DUZELTILECEKLER.md` A82, A83, A81). **İki düzeltme:** (1) F6'daki "koşumun yanında tek dosya yok" YANLIŞTI; `site/veri.json` zaten makine okunur künye, madde ORTA'dan DÜŞÜK'e indi. (2) F2'de "Vina + GNINA iki ayak" demiştim; konsensüsteki üç yerleştirme bileşeninden ikisi aynı GNINA ağından, ve "LinF9'u da taşıyor" iddiası doğrulanmadı. Kod yazılmadı.
- **25 Aralık 2026 (kod oturumu).** Y2 beş koşumda ölçüldü ve **iddia
  doğrulanmadı**: "8,2 kat zenginleşme" yalnızca 10 Aralık koşumundaydı;
  bugünkü beş koşumda konformersiz moleküller ML sıralamasının ortasında
  (VEGFR2: ortanca sıra 72/155, ilk 20'de hiçbiri). Doğrulanan kısım:
  kayıp kimyasal olarak sistematik (ağır atom 37,8/19,7; halka 6,2/2,0).
  Y4'ün site tarafı yapıldı: metal koordinasyonu uyarısı hem hedef
  kataloğunda hem sonuç sayfasında; FAD'ı metal sanan ilk yazım düzeltildi.
  Y10 için `YAYIN_BOLUM_KAPI_GEREKCESI.md` yazıldı. **Y7 ölçüldü ve eşik
  DOĞRULANDI:** on uç noktanın onunda da Tanimoto 0,30'un altında ROC-AUC
  daha düşük (ortalama düşüş 0,161; P-gp 0,897 → 0,536; BBB 0,937 →
  0,761). E2 iddiası artık savunulabilir; sayıların sitede yazması için
  `DUZELTILECEKLER.md` A67 açıldı.
- **24 Aralık 2026 — defter kuruldu.** İlk yenilik denetimi yapıldı: 25
  kaynağın DOI'si doğrulandı, beşinin tam metni okundu (DockM8, Anyone Can
  Dock, PlasmoDocking, Plisson 2019, Debnath 2025). Sonuç: aracın bilimsel
  fikri de boru hattı mimarisi de yeni değil; ayırt edici olabilecek şey
  raporlama disiplini ve hesaplama mimarisi (E bölümü). En yakın mimari ikiz
  **PlasmoDocking** çıktı (sıtma, 38 hazır hedef, redocking, kontrolle kıyas,
  pano — 2025'te yayınlanmış). En kritik eksik **Y1** (zenginleştirme ölçümü).
- **24 Aralık 2026 — ilk denetimde üç sayı hatası bulundu ve düzeltildi.**
  (1) Huni yanlış birleştirilmişti: 9 Aralık'ın tam kütüphane aşama 2 koşumu
  (4206 → 2691 → 1983, geçiş %47,15) ile 10 Aralık'ın `--max-cmnpd 200`
  koşumu tek huni gibi yazılmıştı; gerçek huni **200 → 189 konformer → 20 ML
  adayı → 12 yerleştirilen → 8 tamamlanan → 7 öncü aday**. (2) Ekstrapolasyon
  ölçümü A34/A37/A38'e atfedilmişti; doğrusu **A22/A23 ve A2'nin M/T harfleri**
  (`DEVAM.md` §2.34, §2.37, §2.38 — bölüm numaraları madde kodu sanılmış).
  (3) Dört hedef "0/20" yazılmıştı; VEGFR2'nin paydası **19**.

---

## D. RAKİP ARAÇ VE LİTERATÜR KÜNYESİ

Yeni bir araç ya da makale görülünce buraya eklenir.

### D1. Mimari ikiz: PlasmoDocking (2025)
Tam metni okundu. Sıtma paraziti için **38 önceden hazırlanmış ve doğrulanmış
hedef** (205 proteinden tekrarlar ve düşük çözünürlük elenerek); her hedef için
**redocking yapılmış**, RMSD ve ΔG makalede tablo halinde; kullanıcı en fazla
10 molekülü .sdf olarak yüklüyor, araç 38 hedefe kenetliyor ve **her hedef için
ayrı ayrı kontrolle karşılaştıran bir panoda** gösteriyor; pozitif kontrol
ko-kristal ligandı; kullanıcı sunucudan kopup geri dönebiliyor; kod açık, poz ve
kayıtlar indirilebiliyor ([Guariero 2025](https://doi.org/10.1002/jcc.70225)).

**Bizde olmayan:** yok denecek kadar az — mimari aynı.
**Onlarda olmayan:** ADMET kapısı, bariyer kapısı, ML ön eleme, uygulanabilirlik.
Hesap sunucunun GPU'sunda, giriş zorunlu, sınır 10 molekül.
**Sonuç:** "Bir hastalığa odaklı, hedefleri hazır gelen, redocking'i yapılmış,
kontrolle kıyaslayan, uzman olmayana web arayüzlü açık kaynak tarama aracı"
cümlesi **2025'te yayınlandı.** Bu cümle bizim özgünlük iddiamız olamaz.

### D2. Boru hattı araçları
- **DockM8** (2026, tam metin okundu): cep bulma, ligand hazırlama, kenetleme,
  yeniden skorlama, konsensüs sıralama tek iş akışında; **5 kenetleme motoru,
  17 poz seçme yöntemi, 17 skorlama fonksiyonu, 5 konsensüs yöntemi**, 55
  milyondan fazla yapılandırma; GUI, komut satırı ve Jupyter. GNINA'nın
  CNN-Score ve CNN-Affinity'si de seçenekler arasında. Makalenin 1. tablosu
  2011'den beri çıkmış 12 konsensüs aracını sayıyor (DockBox, dockECR,
  DockStream, pyscreener, DockingPie, easydock, Dockey, VoteDock, CompScore,
  MetaDOCK, ESSENCE-Dock, ChemFlow)
  ([Lacour 2026](https://doi.org/10.1186/s13321-026-01287-2)).
- **Anyone Can Dock** (2026, tam metin okundu): Streamlit web uygulaması
  **artı Google Colab defteri**. Colab'da Vina 1.2.7, VinaXB, GNINA ve
  **Vina-GPU**; toplu tarama; **yerleşik RMSD doğrulaması**; 2B etkileşim
  şeması; metal-güvenli reseptör hazırlama; pH-duyarlı protonasyon; bağ
  derecesi düzeltme; mobil tarayıcı desteği. Makalenin 2. tablosu dokuz
  erişilebilir platformu (Vina CLI, PyRx, SwissDock, CB-Dock2, MolModa,
  Docking App, Webina, GNINA web, WeMol) on dokuz özellik üzerinden
  karşılaştırıyor
  ([Hengphasatporn 2026](https://doi.org/10.1186/s13321-026-01306-2)).
- **Dock2MD** (2026 ön baskısı, depo sayfasından okundu, makale okunmadı):
  ChEMBL'den aktif çekiyor, kütüphaneyi tanımlayıcı + yapısal uyarı + ADMET ile
  triyaj ediyor, Vina/Smina/GNINA/AutoDock4/rDock ile kenetliyor,
  `validate-docking` ile protokolü redocking'le sınıyor, stereo ve E/Z kapısı
  var, PLIP ile etkileşim profili çıkarıyor, ağırlıklı skorla sıralıyor,
  `run_manifest.json` + `PROVENANCE.md` + `CITATION.txt` yazıyor, GROMACS MD
  içeriyor, Colab defteri ve tarayıcı tezgâhları sunuyor
  ([Shakib 2026](https://doi.org/10.21203/rs.3.rs-11917977/v1)).
  **Aşama 1-6'mıza en yakın tek parça bu.**
- **MolModa** (2024; 2026 ön baskısı): gizlilik ekseninin sahibi. Hesabı
  tamamen tarayıcıda, kullanıcının kendi makinesinde; yapılar hiçbir yere
  yüklenmiyor, **giriş veya kayıt yok**
  ([Kochnev 2024](https://doi.org/10.1093/nar/gkae406);
  [Duaka 2026](https://doi.org/10.64898/2026.12.03.771145)) (ikisinin de tam
  metni okunmadı). **"Moleküller sunucuya gitmesin" tek başına bizim
  gerekçemiz değil.**
- Ayrıca: DOCK6 için web arayüzü
  ([Pak 2026](https://doi.org/10.1007/s10822-026-00855-w)), ultra-büyük
  taramanın açık altyapısı VirtualFlow
  ([Gorgulla 2020](https://doi.org/10.1038/s41586-020-2117-z)) ve 2026 tarihli
  bir alan derlemesi ([Azam 2026](https://doi.org/10.3390/ijms27073302))
  (üçünün de tam metni okunmadı).

### D3. Kampanya literatürü (denizel ürün × hedef)
"Denizel doğal ürünleri beyin kanseri hedeflerine taramak" cümlesi tek başına
yayın değeri taşımıyor:
- 2011: deniz aktinomisetlerinden 35 bileşik EphA2, EGFR ve EGFRvIII'e
  kenetlenmiş, MD ile sınanmış, iki bileşik GBM için aday gösterilmiş
  ([Kirubakaran 2011](https://doi.org/10.6026/97320630006100)) (tam metin
  okunmadı).
- 2022: 50 denizel bileşik ADMET süzgecinden geçip 30'u kalmış,
  Alzheimer/GBM/ALS/Parkinson proteinlerine kenetlenmiş; hedef listesinde
  Ephrin A2 ve JAK3 var
  ([Ahmad 2022](https://doi.org/10.1007/s12033-022-00629-3)) (tam metin
  okunmadı).
- **2025, katalogumuzdaki hedef:** CDK4/6 için CMNPD ve MNP taranmış (tam metin
  okundu) — 9 497 isabetten 2 344'ü ilaç-benzerliği ve PAINS'i geçmiş, ADME ile
  50'ye, toksisiteyle 25'e inilmiş, **yedi** algoritmayla konsensüs kenetleme,
  altı bileşik 500 ns MD, ikisi MCF-7'de MTT ile doğrulanmış
  ([Debnath 2025](https://doi.org/10.1371/journal.pone.0313830)). Hedef orada
  meme kanseri bağlamında (PDB 5L2S), glioblastoma değil; ama bileşik-hedef
  çifti tarandığı için A28 ile eklenen `cdk4`/`cdk6` için **"ilk defa" denemez.**
- Hunimizin şekli de yeni değil: androjen reseptörü için CMNPD'nin 31 561
  molekülü, ML + yapı temelli kenetleme ile 97 kenetlenen moleküle, oradan 2
  öncü adaya indirilmiş
  ([Arulsamy 2026](https://doi.org/10.1038/s41598-026-81932-w)) (tam metin
  okunmadı). Aynı kalıp RSV F proteini için de koşulmuş, ADMET ve MM/GBSA ile
  ([Liu 2026](https://doi.org/10.3390/ijms27052484)) (tam metin okunmadı).
- Derlemeler: ([Liu 2024](https://doi.org/10.1080/13880209.2024.2359659);
  [Devi 2024](https://doi.org/10.1007/s12033-024-01287-3)) (ikisinin de tam
  metni okunmadı). Kütüphane de ortak mal: CMNPD 31 000'den fazla bileşikle
  zaten "okyanustan ilaç keşfini kolaylaştırmak" için yayınlanmış
  ([Lyu 2020](https://doi.org/10.1093/nar/gkaa763)) (tam metin okunmadı).

**Bir ayrıntı bizim lehimize:** Debnath'ın süzgeç paneli Lipinski, Veber,
**Egan**, Muegge, Ghose, Varma, GSK, Pfizer ve PAINS'ten oluşuyor — yani
`filtreler.py` ile neredeyse birebir, **Egan dahil**. Biz Egan'ı bilerek
koymadık: sayısal sınırı (PSA 131,6 / logP 5,88) erişilebilir hiçbir kaynakta
doğrulanamadı ve özgün yöntem bir kutu değil iki değişkenli elips. Bu fark,
"kaynağı gösterilemeyen bir eşik, eşik değildir" ilkesinin literatürde fiilen
uygulanmadığının somut kanıtı.

### D4. Bariyer (BBB) tahmini — kalabalık alan
- Denizel + bariyer + ML üçlüsü **zaten yayınlanmış** (tam metin okundu):
  Plisson ve Piggott 35 yıllık denizel biyokeşiften çıkan **471 denizel kinaz
  inhibitörünü** toplamış, 332 bilinen CNS-geçirgen molekülle rastgele orman,
  gradyan artırma ve lojistik regresyon eğitmiş, çapraz doğrulamada %80-82, dış
  sınavda %78-80 doğruluk almış, 13 bileşiği bariyeri geçebilir diye
  işaretlemiş ([Plisson 2019](https://doi.org/10.3390/md17020081)).
  **Aynı makalede bizim A22/A44'te ölçtüğümüzün benzeri de var:** ana bileşen
  analizi, denizel moleküllerin hem CNS ilaçlarından hem kinaz ilaçlarından
  daha geniş bir özellik uzayına yayıldığını, kaynaşmış halkalı ve daha katı
  yapılar olduklarını gösteriyor. Yani "denizel moleküller eğitim kimyasının
  dışında" gözlemi **2019'dan beri kayıtlı**.
- B3DB standart kaynak
  ([Meng 2021](https://doi.org/10.1038/s41597-021-01069-5)) ve üzerine sürekli
  yeni model çıkıyor: DeepBBB 1,5 milyonluk ChemDiv ve 1,7 milyarlık Enamine
  uzayından CNS odaklı kütüphane kurup PAMPA-BBB ile deneysel sınıyor
  ([Xu 2026](https://doi.org/10.3390/ph19081319)); BrainRoute tahmini topluluk
  doğrulamasıyla birleştiriyor
  ([Shirolkar 2026](https://doi.org/10.64898/2026.11.19.767839)) (üçünün de tam
  metni okunmadı).
- **Sonuç: ROC-AUC 0,9191 iyi bir sayı ama alanın standardı.** BBB modeli
  projenin yenilik iddiası olamaz; değeri aracın içinde olmasında, kendinde
  değil.

### D5. ADMET ve ekstrapolasyon
A22/A23 ve A2'nin M/T harfleriyle ölçülen ekstrapolasyon bulgusu (`DEVAM.md`
§2.34, §2.37, §2.38) — denizel moleküllerin modellerin eğitim kimyasının dışında
kalması — **zaten belgelenmiş bir olgu**, keşif değil: doğal ürünlerin ADMET
araçlarını karşılaştıran 2026 çalışması, doğal ürünlerin eğitim kimyasına en
yakın komşu benzerliğinin ilaç-benzeri bileşiklerinkinden düşük olduğunu
ölçüyor ([Yang 2026](https://doi.org/10.1186/s13321-026-01331-1)) (tam metin
okunmadı). Uygulanabilirlik bildirimi de bazı araçlarda hazır (admetSAR 3.0,
üçlü sınıflama), yaygın kullanılan ADMET-AI'da ise yok
([Swanson 2024](https://doi.org/10.1093/bioinformatics/btae416)) (tam metin
okunmadı). Bizim "0,197 medyan yakınlık, %90'ı 0,30 altında" ölçümümüz bilinen
bir olgunun bu kütüphanede **doğrulanması** — gerçek ve yeniden üretilebilir,
ama "yeni bulgu" diye yazılamaz.

### D6. Docking Hazırlık (aiblog.pythonanywhere.com/bio-tools/docking-hazirlik) — Arat gösterdi, 27 Aralık 2026
- **Ne:** reseptör hazırlama web aracı. Docking yapmıyor, Vina'ya girdi hazırlıyor. PDB kimliği giriliyor ya da yapı dosyası yükleniyor.
- **Sayfanın anlattığı dört şey:**
  1. **Yapı raporu:** çözünürlük, kayıtta eksik kalan rezidüler (PDB'de REMARK 465, mmCIF'te `pdbx_unobs_or_zero_occ_residues`), zincir kopuklukları, alternatif konumlar (altloc), su ve hetero gruplar.
  2. **Grid kutusu:** ko-kristal ligandın ya da seçilen rezidülerin etrafına, kullanıcının seçtiği pay ile; merkez ve kenar uzunlukları; Vina yapılandırma dosyası olarak indirilebiliyor.
  3. **Cep:** ligandı çevreleyen rezidüler ve SASA tabanlı gömülme yüzdesi (%100'e yakın = ligand tamamen kuşatılmış).
  4. **Temiz dosyalar:** seçilen zincirlerden protein ve seçilen ligand, PDBQT olarak. Open Babel, pH 7,4 hidrojen, Gasteiger yükleri, AutoDock atom tipleri; katı reseptör, ligandın dönebilen bağları korunuyor; hesaplar Biopython. Sayfanın kendi uyarısı: bağ dereceleri PDB koordinatlarından tahmin ediliyor, kovalent bağlı ligandlar kullanmadan önce kontrol edilmeli.
- **GÖRMEDİĞİM / DOĞRULAMADIĞIM:** sayfa yalnızca "Loading..." gösterdi; gerçek form, düğmeler ve seçenekler görülmedi, **aracı çalıştırmadım**. Yukarısı sayfanın kendi anlatımı ("ne hesaplanır?" listesi ve SSS). Yazar, kurum, lisans, makale ya da kaynak kod yok; altbilgi "AI-assisted bio-tools platform", © 2026 AI Blog. Yükleme ücretsiz, hesap her yapı için ücretli deniyor, ödemenin nasıl işlediği yazmıyor. Sunucuda mı tarayıcıda mı koştuğu yazmıyor. Hakemli bir kaynak değil.
- **Bizim için anlamı:** rakip değil, tek adımlık yardımcı araç. Ama gösterdiği şey bizde eksik olan bir **gösteri**: reseptör hazırlığını biz de yapıyoruz, kullanıcıya raporlamıyoruz (bkz. F13).
- **Kaynak:** sayfanın kendisi (WebFetch özeti; tam sayfa okunmadı).

### D7. Benzer içerik siteleri, kanallar ve hesaplar — Arat "internette böyle site var mı" diye sordu, 27 Aralık 2026
- **Aranan şey:** (1) Türkçe, konu konu, popüler dille moleküler biyoinformatik/ilaç keşfi anlatan site; (2) aynı yerde araç da sunanlar; (3) denizel doğal ürün + araç + öğretici; (4) sosyal medyada kısa anlatımlar.
- **Nerede arandı:** toplam 23 web araması (Türkçe ve İngilizce; ilk turda 12, ikinci turda 11). Tarayıcıda (Claude'un kendi tarayıcısı, giriş yapılmamış, 27 Aralık): YouTube'da iki Türkçe arama ("moleküler docking nedir", "lipinski kuralı ADMET nedir"; sonuç sayfaları okundu, videolar izlenmedi); TikTok'ta "moleküler docking" araması (en iyi sonuçlar ve hesaplar sekmesi) ve "biyoinformatik" hesap araması (çerez penceresinde isteğe bağlı çerezleri reddettim); AI Blog'un ana sayfası (D6'daki site). **Bakılmadı:** Instagram: tarayıcı giriş sayfasına yönlendirdi, giriş yapmadım, hiçbir hesap ya da etiket görmedim. TikTok araması kişiselleştirilir ve bölgeye göre değişir; ilk sayfa, tam sayım değil. Web aramasında Türkçe sosyal hesap çıkmadı ama arama motoru sosyal hesapları iyi dizinlemiyor: **bu bir yokluk kanıtı değil.** Aşağıdaki web bulguları, ayrıca belirtilenler dışında, arama özetlerinden; sayfaların kendisi okunmadı.
- **Model olarak Evrim Ağacı (rakip değil, ölçek örneği):**
  - 5 Kasım 2010'da kuruldu, kurucusu Çağrı Mert Bakırcı (Vikipedi özeti). YouTube'a 21 Temmuz 2011'de başladı; Ocak 2017'de ana platformunu Facebook'tan YouTube'a taşıdı (kendi "Hakkımızda" ve tarihçe sayfaları).
  - 2024 raporuna göre YouTube'da 4,1 milyondan fazla takipçi, o yıl 214 yeni video; 18 editör, 3 yönetici, 7 çalışan. Siteye gelenlerin %3,64'ü sosyal medyadan (2021'de %9,61).
  - Aramamda (Evrim Ağacı + biyoinformatik/docking/ilaç tasarımı) docking konulu bir Evrim Ağacı yazısı çıkmadı; YouTube'da "Lipinski/ADMET" aramasında yalnızca ilgisiz Evrim Ağacı videoları (Breaking Bad kimyası, ölümsüzlük) çıktı. Tek arama.
- **AI Blog (aiblog.pythonanywhere.com), Arat'ın D6'da gösterdiği site: biçim olarak bulduğum en yakın Türkçe örnek.** Ana sayfası 27 Aralık'ta tarayıcıda okundu. Aynı yerde: (1) araçlar: dizi ve DNA 11 (CRISPR sgRNA, BLAST, primer tasarımı vb.), protein ve yapı 6 (Docking Hazırlık, 3B görüntüleyici, RMSD, Ramachandran, mutasyon kayıtları, protein parametreleri), hassas tıp 1, laboratuvar ve araştırma 4; (2) herkese açık makaleler (okumak ve PDF indirmek girişsiz); (3) ücretli "makale üretici": kullanıcı konu yazıyor, yapay zekâ PubMed, Europe PMC, OpenAlex ve CORE'daki hakemli ve tam metni açık yayınları okuyup kaynaklı taslak yazıyor; her kaynak CrossRef'te doğrulanıyor, metin kaynağın tam metniyle cümle cümle karşılaştırılıyor, her makalede yapay zekâ kullanımı yazıyor, yayım kararı makale sahibinde (1 kredi = 1 TL; 3 sayfalık derleme 316 kredi ve üzeri). Ana sayfada iki yayımlanmış makale görünüyordu (BLAST E-değeri derlemesi, SpCas9 PAM özgüllüğü). **Bakmadığım:** makale listesinin tamamı, toplam makale sayısı, docking ya da ADMET konulu yazı olup olmadığı, ziyaretçi sayısı; araçları çalıştırmadım. **Gördüğüm farklar:** konu geniş (genomik, CRISPR, istatistik); denizel molekül ya da glioblastoma yok; araç listesinde ligand tarama ya da ADMET aracı görmedim; makaleler kullanıcıların ürettiği taslaklar gibi görünüyor (yayım kararı makale sahibinde), site sahibinin düzenlediği bir öğretici seri gibi değil. **Anlamı:** "Türkçe + yapay zekâ yazısı + kaynak doğrulama + yapay zekâ beyanı + aynı yerde araç" biçimi tek başına boş alan değil; biri başlamış. Bu bizi engellemez ama fark yalnızca biçim olamaz: dar konu ve kendi ölçtüğümüz sayılar.
- **Türkçe, ders/derleme/topluluk biçiminde (popüler bilim sitesi değil):**
  - DergiPark derlemeleri: Kırboğa ve Küçüksille, "Bilgisayar Destekli İlaç Keşfi Üzerine Bakışlar" (Dicle Üniv. Fen Bilimleri Enst. Dergisi, 2022, doi 10.55007/dufed.1103457); "Moleküler Modelleme ve Bilgisayar Destekli İlaç Tasarımı: ... Beceri Seti"; bir moleküler mekanik/dinamik derlemesi.
  - Üniversite dersleri: Anadolu Üniv. FKM534 (docking ve dinamik simülasyon, Türkçe), Çukurova Üniv. bir docking dersi, KHAS MBG 432 (Bilgisayar Destekli İlaç Tasarımı, dil İngilizce), İTÜ HBM 621E (Kemoenformatik), Ankara Üniv. açık ders (biyoinformatiğin temelleri, farmakokinetik).
  - Atölye: "Hands-on Workshop on Molecular Docking in Drug Design" (drd2026.fbu.edu.tr; Türkçe hazırlık belgesi; AutoDock Vina + Discovery Studio).
  - Topluluk/kurs: RSG-Türkiye (ISCB Öğrenci Konseyi) blogu ("Bioinformatics: Where to Start?", atölye duyuruları, Lisansüstü Rehberi); Biyoinformatik Akademi (ERES Biyoteknoloji, R tabanlı kurs); "enformatik" GitHub hesabında 2015-2019 "Biyoenformatik" kitap serisi.
  - Araç yardım sayfası: MetricGate'in Türkçe Lipinski sayfası (hesaplayıcı belgesi).
- **YouTube (Türkçe docking, 27 Aralık 2026'da arama sayfasından okundu; "B" = bin):** Molekülce kanalı, "AutoDock Vina ile Moleküler Docking Kursu" (1. hafta ~10 B izlenme, 2. hafta ~3 B, yaklaşık 3 yıl önce); Edanur Akarsu, Autodock Vina anlatımı (7,2 B, 5 yıl önce); Rizvan İmamoğlu, "Moleküler Doking" videoları (1,7 B ve 1,8 B); kimyalan_kimya, "Moleküler Doking Nedir?" (199 izlenme, 1 yıl önce); "Bilimde Yapay Zekâ 5 · Moleküler docking" Shorts (79 izlenme, 2 ay önce). **Hepsi küçük kanallar; çoğu "Vina'yı nasıl çalıştırırım".** İngilizcede aynı aramada çok sayıda 1 dakikalık Shorts ve uzun dersler var (örnekler: 16 B, 29 B; uzun derslerde 57 B-79 B).
- **TikTok (27 Aralık 2026, Claude'un tarayıcısı, giriş yok; ilk sayfa):** "moleküler docking" aramasında en iyi sonuçların ilk sekizi İngilizce ya da Endonezce/Malayca başlıklıydı; beğeniler çoğunlukla 11 ile 582 arası; ikisi binlerde (8,2 B ve 15,7 B beğeni), ikisi de Endonezce başlıklı, başlıkları kesikti, açmadım. Hesap sekmesinde "molecular docking" adlı hesaplar küçük: 0, 49 ve 1.761 takipçi (en büyüğünün 17,5 B beğenisi var). "biyoinformatik" hesap aramasında Türkçe bir hesap görmedim; bu adı taşıyan hesapların takipçisi 0 ile 82 arası. Listedeki büyük hesaplardan polilinker.py'yi (484,5 B takipçi) açtım: İspanyolca biyoteknoloji ve gündelik içerik üreticisi, docking anlatımı yok; the_dekel (227,2 B) ve bir siber güvenlik hesabını açmadım. **Anlamı:** TikTok'ta docking anlatımı var ama küçük; Türkçesini ilk sayfada görmedim. Bunun boş alan mı yoksa talep yok mu olduğunu bu bakıştan ayıramam.
- **Yabancı kaynaklı başlangıç içerikleri (arama özeti):** "Decoding Drug Discovery: A-to-Z In silico Methods for Beginners" (arXiv 2412.11137); Sci. Pharm. 94(1):9, 13 Ocak 2026, ücretsiz araçlarla hesaplama iş akışı derlemesi; Djelti, "Principles of molecular docking: ... for biologists" (2026, Tlemcen Üniv. deposu); Udemy docking kursları; Insilico Lab blogu (22 Ağustos 2025, Google Sites; docking, YZ, ADMET öğreticileri; **bir aracı var mı bilmiyorum**); Durrant Lab "learn more" sayfası. Yani "docking nedir / nasıl yapılır" anlatımı İngilizcede kalabalık.
- **Araç ve anlatımı bir arada sunanlar, İngilizce (arama özetleri; sayfaların çoğu okunmadı):**
  - **TeachOpenCADD:** Andrea Volkamer'in grubundan, ücretsiz (CC BY 4.0) Jupyter "talktorial" defterleri; ilk yayın 2019 (J Cheminform 11:29, doi 10.1186/s13321-019-0351-x), 2021 sürümünde 22 konu, Colab'da çalışıyor; T002, "ADME ve lead-likeness ölçütleriyle moleküler filtreleme". Anlatım kod ağırlıklı ve İngilizce; denizel ürün ya da glioblastoma yok.
  - **Rowan:** hesaplama platformu; blogunda (Substack) docking'in artı ve eksilerini ve genel ADMET modellerinin işe yarayıp yaramadığını eleştirel anlatan yazılar var; ADMET iş akışı ADMET-AI modeliyle çalışıyor ve her ADMET iş akışına, sıfırdan ADMET tahmininin kaba olduğunu söyleyen bir uyarı eklendiğini yazıyorlar. **Y11'in "güvenini söyleyen araç" hattı İngilizcede boş değil.**
  - **SeamDock** (Front Mol Biosci 2021): uzman olmayanlar ve öğrenciler için çevrimiçi docking sunucusu; yazarları onu ücretsiz, basit, öğretici ve eğitim-öğretime uygun diye tanımlıyor.
  - **Ücretsiz ADMET araçları bol:** SwissADME (2017, girişsiz), ADMET-AI web sunucusu (2024), vNN (2017); 18 ücretsiz ADMET sunucusunu karşılaştıran bir makale (Molecules 2023, doi 10.3390/molecules28020776). Benim çıkarımım: eksik olan araç değil, sonucun nasıl okunacağı.
  - **PocketDock** (belge sayfası): docking işiyle birlikte RDKit'ten ADMET ve ilaç benzerliği paneli (Lipinski, Veber) veren açık kaynak bir uygulama; yalnızca belge sayfasını gördüm.
  - **Bloglar (kodlu, İngilizce):** Pat Walters'ın Practical Cheminformatics blogu, Greg Landrum'un RDKit blogu, Blopig, yboulaamane.github.io (Mart 2026 tarihli bir DataWarrior yazısı dahil).
- **Denizel doğal ürün tarafı:** MariClus (deniz doğal ürünleri, gen kümeleri ve üretici organizmalar platformu; bir veri platformu, öğretici değil), CMNPD (veritabanı; NAR 2021, doi 10.1093/nar/gkaa763) ve Marine Drugs'ın "Virtual Screening of Marine Natural Products" özel sayısı (başvuru 31 Aralık 2020'de kapandı). **Denizel ürün + sanal tarama aracı + öğretici bir arada sunan bir site aradığım yerlerde bulamadım.**
- **Denizel ürün sanal tarama literatürü (arama özetleri):** tek hedefli çalışmalar çok: PD-L1 (52.765 denizel ürün; Mar Drugs 2022, doi 10.3390/md20010029), TMPRSS2 (Front Chem 2021), Fascin (12.015 molekül). Docking'in denizel ilaç araştırmasındaki kullanımını anlatan bir derleme (Mar Drugs 2020, doi 10.3390/md18110545). Bunlar makale; kullanıcıya açık araç ya da öğretici seri değil. **Denizel antikanser sanal tarama derlemesi (Molecules 2017, doi 10.3390/molecules22071037; yalnızca özet okundu):** klasik ADMET süzgecinin potansiyel antikanser öncü bileşikleri kaçırabileceğini yazıyor; bizim "kapı etiketler, elemez" ilkemize destek olabilir, ama tam metin okunmadan yazıya kaynak yapılmamalı. Genel doğal ürün tarafında COCONUT (açık veritabanı; COCONUT 2.0, NAR 2024, doi 10.1093/nar/gkae1063) ve NP Navigator (kimyasal uzay gezinti aracı) var; ikisi de denizel odaklı değil.
- **Arama motoru kuralları:** Google Search Central'ın yapay zekâ rehberi (özet okundu): yapay zekâ araştırma ve yapı kurmada işe yarayabilir; değer katmadan çok sayfa üretmek "ölçekli içerik istismarı" spam kuralını ihlal edebilir. 2023 tarihli Google blog yazısı: otomasyon/YZ ile üretilen her içerik spam değil; amaç sıralamayı manipüle etmekse ihlal. Kalite değerlendirici yönergeleri: ölçekli içerik = az emek, özgünlük ve düzenleme olmadan çok içerik. Bir haber özeti: yönergeler YZ araçlarına izin veriyor ama içerik özgün değer sunmalı. Bir Google blog çevirisi özeti: makul olan yerde açık belirtme ve yazar bilgisi.
- **Platform YZ etiketi (ikincil kaynaklar; platform sayfaları tam okunmadı):** YouTube gerçekçi ya da anlamlı biçimde yapay zekâyla üretilmiş içerik için etiket istiyor ve 2026'da otomatik etiketlemeye geçti (YouTube blogu özeti, haber özetleri); Instagram gerçekçi YZ görüntü/video/ses için etiket istiyor, etiketsizse öneriden düşüyor (Digital Trends özeti); TikTok bildirim istiyor. Senaryo cilası ve küçük resim gibi üretim yardımı genellikle kapsam dışı (Kapwing özeti). Veriden çizilen molekül animasyonu "gerçekçi YZ" sayılmıyor gibi görünüyor, ama bu **doğrulanmadı**.
- **Kaynaklar (adresler):** developers.google.com/search/docs/fundamentals/using-gen-ai-content; developers.google.com/search/blog/2023/02/google-search-and-ai-content; blog.youtube/news-and-events/improving-ai-labels-for-viewers-and-creators; evrimagaci.org/evrim-agaci-2024-yili-istatistikleri-ve-etkinlik-raporu-19493; evrimagaci.org/hakkimizda-7204; evrimagaci.org/blog/evrim-agaci-21859; dergipark.org.tr/tr/download/article-file/2374246; drd2026.fbu.edu.tr/file/CADD_workshop_content_tr.docx; sites.google.com/view/insilicolab/blognews; doaj.org (MariClus); mdpi.com/2218-0532/94/1/9; aiblog.pythonanywhere.com (ana sayfa); pmc.ncbi.nlm.nih.gov/articles/PMC9252772 ve github.com/volkamerlab/teachopencadd (TeachOpenCADD); rowansci.substack.com/p/predicting-admet-on-rowan ve /p/proteinligand-docking (Rowan); pmc.ncbi.nlm.nih.gov/articles/PMC8484321 (SeamDock); pmc.ncbi.nlm.nih.gov/articles/PMC6152364 (denizel antikanser derleme); coconut.naturalproducts.net/about. Doi numaraları arama özetlerinden alındı, Crossref ile ayrıca doğrulanmadı.
- **Bizim için anlamı:** rakip yok demek için erken. Dört şey: (1) Türkçe + dar moleküler biyoinformatik + aynı yerde araç birleşimini bulamadım, ama biçim olarak AI Blog var (geniş konulu); (2) "araç + dürüst anlatım" İngilizcede var (Rowan, SeamDock, TeachOpenCADD), yani bu hat tek başına özgünlük değil; (3) denizel ürün + glioblastoma + öğretici + araç birleşimini bulamadım; (4) sosyal medyada TikTok'un ilk sayfasında Türkçe docking anlatımı görmedim, YouTube'da Türkçe videolar küçük kanallarda, Instagram'a bakılamadı. Yani boşluk olabilecek yer "Türkçe + denizel + glioblastoma + kendi ölçümümüzle" kesişimi. Bağlantılı: Y11, Y12, A84.

### D8. Arat'ın beğendiği iki örnek: BioDockify blogu ve TeachOpenCADD — 27 Aralık 2026
- **Arat'ın isteği (05:10):** "benim kafamdakine yakın şeyler veriyorlar, özellikle TeachOpenCADD". İçerik merkezi, OnkoSilico ile yakından uzaktan ilgili her biyolojik konuyu (docking, Lipinski, ADMET gibi) anlatsın; sosyal medya hesapları da olsun; ufak, yeni başlayan bir Evrim Ağacı gibi düşünülsün; yakında başlanacak. Bu madde o vizyonun ve örneklerinin kaydı.
- **Alanın genel adı (Arat "sen bulup koyabilirsin" dedi):** Türkçede akademik adı **Bilgisayar Destekli İlaç Tasarımı (BDİT)**, İngilizcesi **Computer-Aided Drug Design (CADD)**. Yakın adlar: bilgisayar destekli ilaç keşfi, hesaplamalı ilaç keşfi, in siliko ilaç keşfi, moleküler modelleme; molekül verisi tarafı **kemoenformatik**, protein yapısı tarafı **yapısal biyoenformatik** (TeachOpenCADD kendini bu ikisini öğreten platform diye tanımlıyor); BioDockify'ın yazılarında "farmakoenformatik" de geçiyor. Türkçe adlar DergiPark ve Ankara Üniv. açık ders sonuçlarından (arama özeti). **Benim önerim, karar Arat'ın:** akademik ad halka ağır geliyor; sitede ve hesaplarda "bilgisayarda ilaç arama / in siliko ilaç tasarımı" gibi sade bir söz kullanılır, "BDİT / CADD" parantezde durur.
- **TeachOpenCADD (projects.volkamerlab.org/teachopencadd):** sitenin kendi anlatımı: öğrencilerin öğrenciler için yaptığı bir öğretim platformu, ücretsiz, giriş yok; hem biyoloji/kimya hem hesaplama geçmişi olanlara hitap ediyor; her konu bir Jupyter defteri (rdkit, mdanalysis gibi açık kaynak paketler). 34 ayrı "talktorial", sürümlere ve koleksiyonlara bölünmüş: 2019 sürümü 10 (ChEMBL'den veri alma, ADME ve lead-likeness süzme, istenmeyen alt yapılar, benzerlik, kümeleme, makine öğrenmesi, PDB, farmakofor, bağlanma bölgesi benzerliği); 2021 sürümü 12 (web servisleri, KLIFS, PubChem, bağlanma bölgesi bulma, protein-ligand docking, etkileşimler, ileri 3B görüntüleme, kurşun molekül iyileştirme hattı, moleküler dinamik ve analizi, tek-sıcak kodlama, sinir ağlarıyla ligand taraması); kinaz benzerliği 6; derin öğrenme 6. Başlıklar 27 Aralık'ta sayfadan tek tek doğrulandı; sayfa T001–T028 ve T033–T038'i listeliyor, T029–T032 listelenmemiş (34 sayısı buradan). Ön sayfada sosyal medya bağlantısı yok. **Çıkarım (benim):** küçük, numaralı, birbirine bağlı konu serisi, bizim "Öğren" bölümü için iyi bir iskelet. Farkımız kod olmaz: sade anlatım + kendi ölçtüğümüz sayılar + tek tıkla araç.
- **BioDockify (biodockify.com/blog):** kendini bulut tabanlı, yapay zekâ destekli ilaç keşfi platformu olarak tanıtıyor (Vina ve GNINA docking, ADMET, QSAR, moleküler dinamik; sitede bir "Community Edition" ve fiyatlandırma bölümü geçiyor, ücret ayrıntısına bakmadım); işleten kişi ya da kurumu sayfa yazmıyor; bağlı tek sosyal hesap X'te @BioDockify. Blog JavaScript ile yükleniyor: ilk WebFetch denemesi "sıfır yazı" gösterdi, tarayıcıda açınca yüzlerce yazı çıktı. **Yapı:** kategori sekmeleri (Docking, GROMACS & MD, Virtual Screening, ADMET & QSAR, Comparisons, AI & ML, Students & Careers, Applications, Prep & Tutorials), her kartta okuma süresi, iki satırlık özet ve tarih. Okuyucusu ağırlıkla Hindistan'daki eczacılık öğrencileri (rupi, B.Pharm, GPAT geçiyor). Tarihler Ağustos-Aralık 2026; 28 ve 29 Kasım'da birer günde onlarca yazı. "Prep & Tutorials" torba bir kategori: HPLC, GMP, tablet kaplama, ICH gibi docking dışı konular da orada. **Okumadığım:** yazıların içi, doğrulukları, platformun kalitesi (yalnızca başlık ve özetleri gördüm). **Benim gözlemim (kanıt değil):** toplu yayım ve konunun eczacılık kalite güvencesine kadar yayılması Google'ın "ölçekli içerik" uyarısını (D7) hatırlatıyor; bizim yol bunun tersi, dar ve derin.
- **BioDockify başlıklarından, bizimle örtüşen konular (yazı fikri; metin kopyalanmaz):** Lipinski beşli kuralı; tüm ADMET özellikleri (BBB, Caco-2, P-gp, CYP450 vb.); ADMET tahmini nedir; docking skoru nasıl yorumlanır; pozitif docking skoru; docking skorundan Ki/IC50'ye dönüşüm ve hata payı; redocking doğrulaması ve RMSD; yapay zekâ afinite tahmini ile klasik docking; GNINA CNN skoru; sanal tarama zenginleşmesi; TPSA (oral emilim için 140 Å2 ve kan-beyin bariyeri için 90 Å2 çizgisi); logP/logS/logD; ligand verimliliği; PAINS süzgeci; hERG; sentetik erişilebilirlik; döndürülebilir bağlar; pKa ve protonlanma. Başlıklardan anladığım kadarıyla genel anlatımlar; kendi koşumlarının sayısını kullanıp kullanmadıklarına yazıların içine bakmadım.
- **YENİ rakip bulgusu (Y7 ve Y11 ile ilgili):** BioDockify blogunda 10 Aralık 2026 tarihli, **araç anlatan** yazılar var. Biri "çözünürlük ve ADMET tahminleri, uygulanabilirlik alanıyla": en çok 100 bileşik için, her değer "tahmin" diye etiketli, yanında uygulanabilirlik alanı bayrağı ve benchmark durumu (yazının kendi özeti). Aynı gün pKa tahmini (sınırlarıyla), referans kütüphanede benzerlik arama ve kurallı analog üretimi yazıları da var; hepsi "tahmin, sınırı gösterilir" üslubunda. Bu, bizim "uygulanabilirlik uzaklığı her molekülde gösterilir" ilkemize (Y7) ve "güvenini söyleyen araç" konumlandırmamıza (Y11) benziyor. **Yazıyı ve aracı açmadım; ne kadar derin olduğunu, aracın gerçekten çalışıp çalışmadığını bilmiyorum.** Yapılacak: ilgili yazıları ve aracı açıp okumak, Y7 ve Y11'e not düşmek.
- **Sosyal medya:** iki örnekte de yok denecek kadar az (TeachOpenCADD ön sayfasında hiç, BioDockify'da yalnızca X). Arat'ın istediği hesaplar bu örneklerden gelmiyor, ayrı bir ekleme; ikisinin de başarısı sosyal medyaya dayanıyor gibi görünmüyor (benim çıkarımım).
- **Kaynaklar:** biodockify.com/blog (tarayıcıda okundu, kart başlıkları ve özetleri); projects.volkamerlab.org/teachopencadd/ ve /talktorials.html (WebFetch özeti).
- **Bizim için anlamı:** iki örnek de bizim istediğimiz biçimin kanıtı: konu konu, numaralı ya da kategorili, araca bağlı anlatım çalışıyor. Ama ikisi de kendi ölçümüyle konuşmuyor (gördüğüm kadarıyla); bizim yerimiz orası. Bağlantılı: Y7, Y11, Y12, A84.

### D9. Evrim Ağacı Akademi'nin kendisi (evrimagaci.org/akademi) — 27 Aralık 2026
- **Neden bakıldı:** Arat "evrimağacı sitesini de incele" dedi. D7'de Evrim Ağacı'nı yalnızca ölçek uyarısı olarak yazmıştım; burada Akademi bölümünün yapısı var. Okunan: Akademi ana sayfası, makale arşivi sayfası, "Moleküler Biyoloji" dizisinden bir makale (Translasyon, 19 Şubat 2023). Yani **tek bir makale** gördüm; hepsi için genelleme yapmıyorum.
- **Ne olduğu (sitenin kendi sözüyle):** "2010 yılından beri ürettiğimiz makalelerden oluşan bir çevrimiçi eğitim girişimi"; hedef, klasik eğitime alternatif ve tamamlayıcı, herkesin ücretsiz kendini eğitebileceği bir araç. Site 5 Kasım 2010'da ODTÜ'de bir biyoloji kulübünden doğmuş (Wikipedia ve sitenin kendi yazıları, arama özeti). Dijital içeriklerinin ücretsiz olduğunu söylüyorlar; gelir Patreon/Kreosus desteği, reklam ve Premium üyelik (makale sayfasında "Tüm Reklamları Kapat" ve bağış kutusu var).
- **Arşivin boyutu:** 15 ana başlık, 91 alt kategori; alt kategori sayılarını toplayınca **1619 makale** çıkıyor (benim topladığım toplam; bir makale birden çok kategoride olabilir, o yüzden gerçek sayı daha düşük olabilir). En kalabalıklar: Evrimsel Biyoloji 382, Fizik 187, Sahtebilim 156, Kimya ve Biyokimya 141 (bunun 118'i Periyodik Cetvel), Felsefe 129, Bilime Dair Her Şey 123, Astronomi 119.
- **Bizim alana en yakın kategoriler çok ince:** Genetik altında Moleküler Biyoloji **4**, Biyoteknoloji **4**, Mendel Genetiği 5 makale. Moleküler Biyoloji dizisi: DNA'nın yapısı, replikasyon, transkripsiyon, translasyon. Kategori listesinde ilaç tasarımı, docking, ADMET, kemoenformatik ya da farmakoloji diye bir başlık **yok**; Tıp başlığının altında yalnızca COVID-19 ve Aşılar ile Hücre/Organ Nakli ve COVID-19 yazıyor. Biyoteknoloji'nin 4 makalesinin içine bakmadım. **Aradığım yerlerde (kategori listesi ve bir arama) bu konuda Evrim Ağacı yazısı bulamadım; "yok" demiyorum.**
- **Makale biçimi (gördüğüm tek örnekten):** başlık, tarih, okuma süresi (4 dk), okunma sayısı (7.925); yazar, editör ve çevirmen alanları ayrı; kaynak etiketi "Libre Texts" (yani bu yazı bir çeviri/uyarlama görünüyor; çevirmen alanında "Özgün" yazıyor, ne anlama geldiğinden emin değilim); en üstte "Bu Makalede Neler Öğreneceksin?" diye 3 maddelik özet; şemaların altında kaynak etiketi (Pinterest, Khan Academy); "serinin 4. yazısı, 1. yazıdan başlamanı öneririz" notu ve önceki yazıya bağlantı. Sayfada ayrı bir **kaynakça bölümü bulamadım** (sayfada "Kaynakça" araması boş döndü; yalnızca resim altlarında kaynak var) ve **son gözden geçirme tarihi görmedim.** Bu tek makale için doğru; başka makalelerde farklı olabilir.
- **Etkileşimli parçalar:** Akademi ana sayfasında "Günün sorusu", "Shannon" adlı sohbet asistanı ve "Kurslar" bölümü var; kurs olarak yalnızca "Üçgenler ve Alan" (8 adım) gördüm: tabanı ve yüksekliği değiştirerek üçgenin alanını keşfediyorsun. Yani yazıların yanında küçük, elle oynanan dersler de var.
- **Sosyal medya:** Akademi sayfasında görünür sosyal medya bağlantısı yok; yalnızca sayfa başlığındaki meta etiketlerinde Twitter hesabı (@evrimagaci) geçiyor. Makale sayfasında instagram ya da youtube bağlantısı bulamadım. Sitenin YouTube kanalı ve Patreon'u olduğunu başka sayfalardan (arama özetleri) görüyorum; hesapların kendisine bakmadım.
- **Bizim için çıkarımlar (benim yorumum):**
  1. **Seri düzeni işe yarıyor gibi:** numaralı dizi, "1. yazıdan başla", önceki/sonraki bağlantısı. TeachOpenCADD'in numaralı konu düzeniyle aynı fikir (D8). Biz de her yazıyı bir dizinin parçası yapabiliriz.
  2. **"Bu yazıda neler öğreneceksin" kutusu** kısa ve okunaklı; A84'teki yazı şablonuna eklenebilir.
  3. **Evrim Ağacı'nın görünen boşluğu bizim A84 şablonunun güçlü yanı:** ben tek makalede kaynakça ve gözden geçirme tarihi görmedim; bizim şablonda kaynak listesi, son gözden geçirme tarihi, yapay zekâ satırı ve "bizim ölçtüğümüz sayılar" kutusu zaten var. Bu fark gerçekse "Evrim Ağacı'ndan daha şeffaf" demek mümkün; ama yalnızca bir makaleye baktım, o yüzden bunu iddia olarak yazmadan önce birkaç makale daha açıp bakmak gerek.
  4. **Küçük etkileşimli ders fikri (F-fikri, karar Arat'ın):** "Üçgenler ve Alan" gibi, okuyucunun bir değeri oynayıp sonucu gördüğü kısa ders. OnkoSilico için doğal karşılığı: "Lipinski kutusu" (molekül ağırlığı, logP gibi değerleri oynat, kaç kural ihlali çıktığını gör) ya da "kan-beyin bariyeri kapısı: değeri değiştir, etiket nasıl değişiyor". Bu kod işi, A84'ün sonraki aşamasında düşünülür; şimdi yapılacak bir şey değil.
  5. **Ölçek uyarısı geçerli:** 15 yılda 1619 makale (Akademi dilimi); biz tek kişiyiz ve yapay zekâyla yazdırıyoruz. Hız hedefi koymak yerine ilk 10-15 yazılık bir çekirdek dizi (docking skoru, Lipinski, ADMET, kan-beyin bariyeri, denizel moleküller, glioblastoma) bence daha gerçekçi.
- **Kaynaklar (arama özeti ve sayfa okuması):** evrimagaci.org/akademi ve /akademi/arsiv (tarayıcıda okundu); evrimagaci.org/translasyon-nedir-mrnadan-protein-nasil-uretilir-13942 (tarayıcıda okundu); patreon.com/evrimagaci/about, evrimagaci.org/page/tr/patreon, Wikipedia "Evrim Ağacı" (arama özetleri).
- Bağlantılı: D7, D8, Y12, A84.

---

### D10. Arat'ın gösterdiği beş reel (Instagram) — 29 Aralık 2026
- **Nasıl bakıldı (sınır):** giriş yapmadan, tarayıcı panesinde. Her reelden **üç ila altı sabit kare** alındı (videoyu belirli saniyelere sarıp); baştan sona sürekli izlenmedi. **Ses duyulmadı** (video sessiz açılıyor, ses erişimim yok): anlatıcı sesi, müzik ve söylenen metin hakkında bir şey bilmiyorum. Yalnız beğeni sayısı görünüyor, izlenme sayısı görünmüyor; bu yüzden "hangisi iyi gitti" sonucu çıkarılamaz.
- **Beş reel (ekranda görünenler):**
  1. `nasilcalisiyorya` (Türkçe), "Morluk neden mor, yeşil, sarı olur?", 58 sn, 25,5 B beğeni. Üç boyutlu vücut animasyonu, üstte tek cümlelik ekran yazısı, anahtar sözcük vurgulu ("kendi kanını", "sarıya"), sonda "Nasıl Ya? Her şeyin bir 'nasıl'ı var" + Takip et kartı.
  2. `explorebiology` (İngilizce), hücre zarı bileşimi, 10 sn, 48 B beğeni. Etiketli üç boyutlu şema, son karede tek satır özet ("Hücre zarı = fosfolipit + protein + kolesterol + karbonhidrat").
  3. `lookcloserscience` (İngilizce), "Why would one of your cells build a wheel?", 47 sn, 1,4 B beğeni. Çizim tarzı illüstrasyon, altta kısa söz öbekleri halinde altyazı, soruyla açılan hikâye.
  4. `sci_animation` (İngilizce), "The Universe Inside a Cell", 10 sn, 142 beğeni. Sinematik hücre görüntüsü, ekranda yazı yok. Görüntüler bana yapay zekâ üretimi gibi göründü (**kanıt değil, izlenim**).
  5. `learnara.biology` (İngilizce), ozmoz, 64 sn, 4,6 B beğeni. Çizgi film tarzı, mascot karakter, ekranda kelime kelime ortalanmış altyazı, sonda uygulama tanıtımı.
  6. `thegeolithic` (İngilizce, Arat'ın sonradan attığı), "This is not a snail" (ammonit), 18 sn, 46 beğeni (küçük hesap). Siyah zeminde gerçek fosil fotoğrafları; açılışta iddia + alt satır; her sahnede büyük sayaç ("251 MILLION YEARS AGO"), cins adı, dönem, ilerleme noktaları; son sahne tüm hikâyeyi bir zaman çizelgesinde özetliyor ve "Send this to someone who would call it a snail" paylaşım çağrısıyla kapanıyor; seri kimliği var ("Specimen Flow · SF-05"). Açıklamada sınır notu: "Ages are approximate. Sizes are not to scale." Instagram bu reelin sesini "CrazyJaZzPiano D'JaZz" diye gösteriyor; parçanın lisansını bilmiyorum.
  7. `visually.beautiful.chem` (İngilizce, Arat'ın sonradan attığı), "Fastest way to mix a tube?", 21 sn, 16 B beğeni. Açıklamasına göre **bilgisayar simülasyonu** (gerçek akışkan akışı ve yüzey gerilimi, Python). Dört yöntem yan yana, canlı sayaç ("0.05 s", "0.95 s"), sonda sıralama (1., 2., 3.). Açıklamada hangi varsayımın yazarın seçimi olduğu söyleniyor ("how hard and how fast the hands move is our pick"; "gentler inverting ... would change the times") ve bir soruyla bitiyor ("Which do you reach for?").
- **Yedi reelden çıkarım (benim; kanıt değil):** 6 ve 7 bize en yakın örnekler. 7, görüntünün **gerçek bir hesaptan** çıktığı ve açıklamada hesabın sınırının yazıldığı tek örnek: bizim hattımıza (kapı hunisi, Vina skoru, yeniden yerleştirme) birebir uyan model bu. 6, sessiz izlemeye en uygun düzen: açılışta iddia, sahne başına tek büyük sayı, son karede özet ve paylaşım çağrısı, seri kimliği. İkisinde de ekranda **sayaç** var; bizde sayaç gerçek koşum sayısı olabilir (ör. 4206 → 2691 → 1983). Yalnız kareler ve açıklama okundu; ses dinlenmedi.
- **Ortak biçim (beşinde de görülen):** dikey 9:16 (720x1280 ya da 1080x1920); ilk saniyede konuyu soru ya da şaşırtıcı iddia olarak söyleyen ekran yazısı; tek fikir; hareketli şema ya da animasyon; çok kısa altyazı öbekleri. Süre ikiye ayrılıyor: **10 sn** (tek bilgi, etiketli şema) ve **47-64 sn** (soru, hikâye, sonuç).
- **Bizim için fark (benim çıkarımım):** beşinde de kaynak, tarih ya da "tedavi değil" uyarısı görünmedi (gördüğüm karelerde). Bizim videolarda üçü de zorunlu olacak (Y12 riskleri, kural 7). Ayrıca site kuralı "yapay zekâyla molekül resmi yok" olduğu için 4 numaralı tarz (sinematik, yapay zekâ gibi) bize uymaz; bize uyan 1, 2 ve 5'in tarzı: şema, ekran yazısı, tek fikir.
- **Öneri (Arat onaylamadı, değiştirir):** iki biçim. (a) **Kısa (15-20 sn):** soru + tek şema + özet satırı + onkosilico.me. (b) **Uzun (40-60 sn):** soru, üç dört sahne, bizim ölçtüğümüz bir sayı, kaynak satırı, uyarı. Dört platforma aynı dosya. Görseller sitenin kendi veri çizimlerinden (A86 betiği, RDKit, 3B görüntüleyici); maskot porsuk anlatıcı olabilir (karar Arat'ın).
- **Karar (Arat, 29 Aralık):** sesli anlatım olmayacak, anlatım ekran yazısıyla; müziği de Claude halledecek (henüz seçilmedi). Yukarıdaki öneri buna göre okunur: sahne başına kısa yazı, okunabilmesi için her sahne birkaç saniye.
- **Bağlantılı:** Y12 (dört açık soru), A86, A88, D7, D8.

## E. BİZDE OLAN, ONLARDA OLMAYAN (özgünlük iddiaları)

Her maddenin yanında iddianın gücü var. **Zayıf** = kolayca çürütülebilir,
**orta** = savunulabilir, **güçlü** = elimizde ölçüm var.

### E1. Kapı seçiminin gerekçesinin VERİ olması — güçlü
PlasmoDocking 38 hedefe aynı işlemi uyguluyor. Biz hedef başına kapı
değiştiriyoruz (CNS'te bariyer, değilse Lipinski+Veber) ve A3 ile bu seçimin
gerekçesini ve kaynağını katalogun **kendi alanı** yaptık: `kapi_gerekce` +
`kapi_kaynak`, boş bırakılamaz, yıl geçiyorsa kaynak zorunlu, CNS olmayan
hedefte "beyne geçiş ÖLÇÜLMEDİ" demek zorunda, metin tek yerde durup beş yere
oradan akıyor. Hedef kataloğu olan araçlarda gördüğüm şey hedefin kimliği (PDB,
grid, RMSD); hedefin **hangi süzgeçten geçeceğinin ve nedeninin** makine
tarafından okunabilir tutulduğu bir araç bulamadım. **Yayının ana iddiası bu
olabilir: kapı bir ayar değil, gerekçesi olan bir veri.**

### E2. Dokuz uç noktada molekül başına uygulanabilirlik — GÜÇLENDİ (Y7 ölçüldü, 25 Aralık 2026)
admetSAR uygulanabilirlik veriyor ama o bir ADMET sunucusu. Bizde dokuz uç
noktanın uzaklığı **tarama hunisinin içinde** hesaplanıp aday tablosunda her
molekülün yanına yazılıyor, `*` ve `?` tablonun altında tanımlı, ve A38'le
dokuzunun hepsinde ROC-AUC'nin yanında %95 güven aralığı görünüyor (DILI'nin
0,849-0,965'i gibi — sınav kümesi 94 molekül olduğu için o rakamın son iki
hanesi anlamsız). Tarama hattıyla uygulanabilirlik bildiriminin bu kadar iç içe
geçtiği bir araç bulamadım.

**ZAYIF KARIN KAPANDI (25 Aralık 2026).** Y7 ölçüldü: uzaklık artık hataya
kalibre. On uç noktanın (BBB + dokuz ADMET) **onunda da** Tanimoto 0,30'un
altında ROC-AUC daha düşük; ortalama düşüş 0,161; en uç örnek P-gp
0,897 → 0,536 (rastgele atış); kapının kendisi olan BBB 0,937 → 0,761.
Yani "bu molekül eğitim kimyasının dışında" uyarısı, ölçülmüş bir hata
artışına karşılık geliyor — alanın ADMET-AI'a yönelttiği eleştirinin
(uygulanabilirlik alanı gözlenen hataya kalibre değil) bizde cevabı var.
Ölçüm: `olcumler/y7_cikti/`. **KALAN İŞ BİTTİ (27 Aralık 2026, A67):** bu
sayılar artık sitede yazıyor ve bir kerelik ölçüm olmaktan çıktı — her koşum
kendi modellerinin eşik altı / üstü ROC-AUC'sini ölçüp model kartına yazıyor,
sayfa da onu okuyor. İddia tam: "uygulanabilirlik alanımız gözlenen hataya
kalibre" cümlesinin dayanağı her sonucun kendi künyesinde duruyor.

### E3. "Bakılmadı" ile "bakıldı ve temiz" ayrımı — güçlü
Kusur 24 ve 31'le gelen `yan_hedef_durum` (`olculmedi`, `kismen_olculdu`,
`olculdu_temiz`, `olculdu_uyari`) ve kapsamın yan hedef başına yazılması. Yan
hedef taramasının kapsamını molekül başına bildiren bir araç bulamadım; genelde
boş tablo "temiz" diye okunuyor. Küçük ama doğrudan bilimsel bir katkı.

### E4. Referans ilaç eşiği ve hedefler arası kıyasın yasaklanması — orta
Pozitif kontrolle kıyas yaygın; PlasmoDocking da ko-kristal ligandını kontrol
kullanıyor. Bizde farklı olan iki şey: kontrol **onaylı ilaç** (`max_phase=4`,
ChEMBL'den doğrulanmış, SMILES'i gösterilemeyen kimlik reddediliyor); ve
hedefler arası kıyas ham kcal/mol ile hiçbir yerde yapılmıyor, `ref_delta`
üzerinden geçmek zorunda. İkincisi gerçekten dikkatli: Vina skorlarının cep
hacmine göre kayması bilinen bir sorun ama onu **kodda yapısal olarak**
yasaklayan bir araç bulamadım.

### E5. Hesabın kullanıcının kendi hesabında koşması — orta
Dört mimari var: sunucuda koşan (PlasmoDocking, DOCKweb), tarayıcıda koşan
(MolModa, Webina), kendi makinesinde koşan (DockM8, Dock2MD), ve
**kullanıcının kendi Colab hesabında koşan, sunucunun yalnızca şifreli baytı
taşıdığı** (biz, A43). Anyone Can Dock'un Colab defteri var ama orada
sunucu-işçi ayrımı ve istemci tarafı şifreleme yok. Yayında asıl değeri maliyet
değil şu cümle: **araç hiçbir hesaplama kapasitesi barındırmadan ölçekleniyor.**
Zayıf noktası: MolModa gizlilik gerekçesini zaten kapmış ve giriş bile
istemiyor; bizde Google hesabı gerekiyor (bkz. F12).

### E6. Türkçe arayüz ve açıklamalar — zayıf (tek başına)
Alan neredeyse tamamen İngilizce. Tek başına yayın yapmaz, erişilebilirlik
iddiasını güçlendirir.

### E7. Hiçbir molekülün sessizce düşmemesi — orta
Ligand defteri aritmetiği her koşumda zorunlu kılıyor (189 üretilen + 11
üretilemeyen = 200), elenen her kayıt nedeniyle yazılıyor, bayat eser kusuru
kapatıldı ("diskte duran bir eser DAİMA onu yazan koşumu anlatır"), ve A38'de
aynı moleküle iki farklı etiket verilmişse o grubun tamamı atılıp sayısı
bildiriliyor. Dock2MD'nin provenance dosyaları en yakın şey ama oradaki soru
yeniden üretilebilirlik, **kayıp muhasebesi** değil.

---

## F. ONLARDA OLAN, BİZDE OLMAYAN (alınabilecekler)

Öncelik sırasıyla. Her madde kod işi olduğu için, karar verilirse
`DUZELTILECEKLER.md`'ye madde olarak geçecek.

### F1. Metal-güvenli reseptör hazırlama — YÜKSEK
**Kimde:** Anyone Can Dock. **Ne:** çinko gibi metal iyonlarını koruyup
Gasteiger yük atamasının çökmesini önleyen ön işleme. **Neden biz:** `ca9` ve
`ca2` tam bu sınıfta (karbonik anhidraz, Zn merkezli) ve ikisi de redocking'i
Vina ile geçemedi. **Dikkat:** bu özellik kenetleme doğruluğunu artırmıyor —
makale bunu kendi yazıyor (bkz. Y4). Yani alınırsa bile `ca9` sayfasına
"metal koordinasyonu modellenmiyor" uyarısı gerekiyor.

### F2. Üçüncü bir skorlama fonksiyonu — YÜKSEK
**Kimde:** DockM8 (17 skorlama, 5 konsensüs yöntemi). **Ne:** Vinardo veya
LinF9 gibi ucuz, ek kurulum istemeyen bir skor. **Neden biz:** konsensüsümüz
şu an iki ayak üstünde (Vina + GNINA) ve Y3'te GNINA'nın bir ayağının
güvenilmez olduğunu ölçtük. Üçüncü skor, konsensüsü iki ayaktan üçe çıkarır.
**Maliyet:** düşük — Smina/GNINA ikisini de zaten taşıyor.
**26 Aralık durumu → `DUZELTILECEKLER.md` A82 açıldı (karar Arat'ta, Y3'ten sonra).** Koda bakınca yukarıdaki satırlar düzeltildi: konsensüsteki üç yerleştirme bileşeninden ikisi aynı GNINA ağından çıkıyor (bir Vina ayağı, bir CNN ayağı); "LinF9'u da taşıyor" iddiası doğrulanmadı ve geri alındı; Vinardo Vina ile çok korele çıkıp bağımsız kanıt katmayabilir, o yüzden önce ölçülecek.

### F3. Cep bulma (pocket detection) — YÜKSEK
**Kimde:** DockM8, CB-Dock2. **Ne:** ko-kristal ligandı olmayan bir reseptörde
bağlanma cebini bulmak. **Neden biz:** A27 ile kullanıcı **kendi reseptörünü**
ekleyebiliyor; grid'imiz ko-kristal ligandından türüyor. Kullanıcı ligandsız bir
PDB getirirse bugün ne oluyor? Bu, A27'nin açık ucu ve rakipte hazır çözümü var.

### F4. 2B etkileşim şeması — ORTA
**Kimde:** Anyone Can Dock (RDKit ile üretiyor). **Ne:** pozun yanında düz bir
2B şema; hangi rezidüyle hangi bağ, mesafesiyle. **Neden biz:** A61 ile 3B
görüntüleyici ve PLIP etkileşimleri geldi, ama 2B şema **uzman olmayan için en
okunaklı** gösterim ve bizde yok. Maliyeti düşük, görünürlüğü yüksek.

### F5. Vina-GPU — ORTA
**Kimde:** Anyone Can Dock (Colab'da Vina-GPU 2.1). **Ne:** aşama 4'ün GPU'da
koşması. **Neden biz:** GNINA zaten GPU istiyor ama **aşama 4 CPU'da**: 200 aday
için ölçülen süre ~4,9 saat (ligand başına ~87,5 s, 4 paralel). Colab'ın T4'ü
zaten elimizde. Bu, kullanıcı deneyiminde en büyük tek kazanç olabilir.

### F6. Makine tarafından okunabilir künye dosyası — DÜŞÜK (26 Aralık'ta ORTA'dan indi, aşağıya bak)
**Kimde:** Dock2MD (`run_manifest.json`, `PROVENANCE.md`, `CITATION.txt`).
**Ne:** her koşumun yanında, insanın da makinenin de okuyabileceği tek bir
künye. **Neden biz:** bizde künye **sitede** duruyor (A44 ile BBB künyesi,
A22 ile ADMET kartları), ama koşumun yanında tek dosya yok. Yeniden
üretilebilirlik iddiamız varsa bu dosya iddianın kendisi olur.
**26 Aralık DÜZELTMESİ → `DUZELTILECEKLER.md` A83 açıldı. Öncelik ORTA'dan DÜŞÜK'e indi.** Yukarıdaki "koşumun yanında tek dosya yok" satırı aşırıydı: `site/veri.json` zaten makine okunur bir künye taşıyor (`koken_bilgisi()`). Doğrulanmış tek boşluk: `vina`, `gnina`, `obabel` için yalnızca dosya yolu kaydediliyor, sürüm değil. Kalan alanlar kod oturumunda taranacak.
**26 Aralık, KOD YAZILDI (kod oturumu).** Künye alan alan tarandı. Tohumlar ve girdi dosyasının sha256'sı aslında aşama özetlerinde kayıtlıymış, künye onları OKUMUYORMUŞ — bağlandı. Gerçekten eksik olan ikisi eklendi: araç sürümleri (`common.arac_surumu`; gnina → aşama 5, obabel → aşama 4) ve kodun git sürümü (`common.depo_surumu`, her özete `_depo` damgası). Atıf metni Y8'e bağlı, kasıtlı yapılmadı. **Doğrulanmadı:** sürüm sondası vina/gnina/obabel ile denenemedi (bu makinede kurulu değiller). Ayrıntı `DUZELTILECEKLER.md` A83.

### F7. Protein esnekliği (ensemble docking) — ORTA
**Kimde:** DockM8 (tek ve küme kipi). **Ne:** tek statik yapı yerine birden çok
reseptör konformasyonu. **Neden biz:** bizde tek yapı; `ca2`/`ca9` gibi zor
hedeflerde esneklik fark yaratabilir. **Maliyet:** yüksek — her konformasyon
koşum süresini katlıyor. İsteğe bağlı olmalı (A20 mantığı).

### F8. Stereo ve E/Z kapısı — ORTA
**Kimde:** Dock2MD. **Ne:** poz koordinatlarıyla referans kimyayı
birleştirirken stereo merkezlerin ve çift bağ geometrisinin korunduğunu
denetlemek. **Neden biz:** denizel doğal ürünler **stereo merkez bakımından
zengin** (Plisson'un ölçtüğü şey de buydu: doğal ürünler ilaçlardan daha fazla
stereo merkez taşıyor). Morgan parmak izi stereoizomerleri ayırt edemiyor —
A44'teki %97,09 tavanı bulgusu tam bu yüzden çıkmıştı. Kenetleme tarafında aynı
riski denetlemiyoruz.
**26 Aralık durumu → `DUZELTILECEKLER.md` A81 açıldı (kod oturumunda yapılacak).** Kodda baktığım yerlerde belirtilmemiş stereo merkezini sayan ya da pozun girdi stereosunu koruyup korumadığını denetleyen bir yer bulamadım. Kaç molekülü etkilediği ÖLÇÜLMEDİ; ilk adım o sayım.
**26 Aralık, ÖLÇÜLDÜ VE KOD YAZILDI (kod oturumu).** 4206 standartlaştırılmış molekülün **1319'unda (%31,36)** en az bir belirtilmemiş stereo ögesi var (3693 atom merkezi, 51 çift bağ). Molekül başına stereo sayısı, ligand defterinde `stereo_notu` sütunu ve pozun girdi stereosunu denetleyen `poz_stereo_denetimi` kondu; hepsi ETİKET, hiçbiri kapı. Poz denetimi de ölçüldü: beş yayın koşumunun 104 + 312 pozunda **0 poz değişti** — yani dönüşüm yolu stereoyu koruyor, denetim bir nöbetçi. **Bu madde artık "bizde yok" değil "bizde var";** kalan tek şey Arat'ın çoklu izomer kararı. Ölçüm betiği: `olcumler/a81_stereo_sayimi.py`.

### F9. Kalibre edilmiş uygulanabilirlik — ORTA
**Kimde:** kimsede tam değil; alanın kendi eleştirisi (bkz. Y7). **Ne:**
konformal tahmin ya da yakınlığa göre dilimlenmiş hata ölçümü. **Neden biz:**
E2'yi zayıf iddiadan güçlü iddiaya çevirecek tek şey bu, ve **bunu yapan bir
araç bulamadım** — yani alınacak değil, **önce yapılacak** bir şey olabilir.

### F10. Moleküler dinamik — DÜŞÜK (karar Y6'da)
**Kimde:** Dock2MD (GROMACS), kampanya literatürünün tamamı. **Neden biz:**
araç iddiası için gerekmez, aday iddiası için beklenir.

### F11. MM/GBSA yeniden skorlama — DÜŞÜK
**Kimde:** RSV çalışması ve benzerleri. **Ne:** kenetleme skorundan daha
pahalı, daha güvenilir bir yeniden skorlama. **Neden biz:** aşama 5'in doğal
devamı; GNINA'dan sonraki basamak.

### F12. Kayıt/giriş gerektirmemek — DÜŞÜK ama düşünülmeli
**Kimde:** MolModa (giriş yok, kayıt yok). **Neden biz:** bizim yolumuz Google
hesabı gerektiriyor (Colab). PlasmoDocking da giriş istiyor, yani yalnız
değiliz; ama MolModa'nın "hiçbir şey istemiyoruz" konumu erişilebilirlik
tartışmasında bizi geride bırakıyor. A32 (kendi bilgisayarında çalıştırma) bu
boşluğun kısmi cevabı.

### F13. Reseptör hazırlık raporu (kullanıcıya görünür) — ORTA
**Kimde:** Docking Hazırlık (D6). **Ne:** her hedef için ve A27 ile kullanıcının getirdiği reseptör için tek bir kısa rapor: çözünürlük; kayıtta eksik kalan rezidüler ve bunların **cebe yakın olup olmadığı**; zincir kopuklukları; atılan alternatif konumlar; atılan ve tutulan hetero gruplar (metaller dahil); ligandın gömülme yüzdesi.
**Neden biz:** kodda baktığım dosyalarda (`04_docking.py`, `common.py`, `00_setup.py`, `hedefler.py`, `config.py`, `05_rescoring.py`) şunu buldum: hetero ayıklama ve altloc sayımı **var** (`extract_receptor_lines`, `n_altloc_dropped`, `hetero_dropped`, `hetero_kept`), ama bunlar aşama 4 özetinde kalıyor; hedef kataloğunda (`hesapla-hedefler.json`: ad, rol, kapı alanları, uyarı) ve künyede görünmüyor (baktığım yerlerde). Çözünürlük, eksik rezidü, zincir kopukluğu ve gömülme için aramada sonuç çıkmadı. Üç somut faydası:
1. **Y4/F1:** `ca9`/`ca2` için metal uyarısı zaten yazılı; rapor "çinko tutuldu mu" sorusuna ölçülmüş cevap verir.
2. **A50:** redocking'in neden geçemediği sorusunda bakılacak ilk yer (cebe yakın eksik rezidü, düşük çözünürlük gibi). Bu bir hipotez, ölçülmedi.
3. **E3/E7 ilkesi reseptöre de uzanır:** "bakılmadı" ile "bakıldı, temiz" ayrımı. Kendi reseptörünü getiren kullanıcıya (A27) "yapınız şu yüzden şüpheli" diyebilmek.
**Maliyet:** düşük-orta. Çoğu başlık satırı okumaktan çıkar (REMARK 465 / mmCIF); gömülme için SASA hesabı gerekir (Biopython gibi bir paket, kurulu olup olmadığı doğrulanacak). Etiketler, elemez.
**Yan not 1:** grid kutusunu başka programda kullanılabilir biçimde (Vina yapılandırma dosyası) vermek: bizde `grid_box.json` üretiliyor; yapılandırma dosyası olarak sunulup sunulmadığına bakılmadı.
**Yan not 2:** D6'nın grid kutusu ko-kristal ligandından türüyor, yani F3'ün (ligandsız reseptörde cep bulma) boşluğunu **kapatmıyor**.
**Durum:** not alındı; `DUZELTILECEKLER.md` maddesi AÇILMADI (karar Arat'ta).


---

## G. KAYNAKÇA

DOI'lerin hepsi 24 Aralık 2026'da Crossref'e karşı doğrulandı; hiçbiri geri
çekilmemiş. Tam metni okunanlar **kalın**.

| Kaynak | Konu |
|---|---|
| **[Guariero 2025](https://doi.org/10.1002/jcc.70225)** | PlasmoDocking — mimari ikiz |
| **[Lacour 2026](https://doi.org/10.1186/s13321-026-01287-2)** | DockM8 — konsensüs platformu |
| **[Hengphasatporn 2026](https://doi.org/10.1186/s13321-026-01306-2)** | Anyone Can Dock — Streamlit + Colab |
| **[Plisson 2019](https://doi.org/10.3390/md17020081)** | Denizel kinaz inhibitörleri + BBB + ML |
| **[Debnath 2025](https://doi.org/10.1371/journal.pone.0313830)** | CDK4/6 denizel tarama + MTT |
| [Shakib 2026](https://doi.org/10.21203/rs.3.rs-11917977/v1) | Dock2MD (ön baskı) |
| [Kochnev 2024](https://doi.org/10.1093/nar/gkae406) | MolModa |
| [Duaka 2026](https://doi.org/10.64898/2026.12.03.771145) | MolModa 2026 (ön baskı) |
| [Pak 2026](https://doi.org/10.1007/s10822-026-00855-w) | DOCKweb |
| [Gorgulla 2020](https://doi.org/10.1038/s41586-020-2117-z) | VirtualFlow |
| [Azam 2026](https://doi.org/10.3390/ijms27073302) | Açık kaynak kenetleme derlemesi |
| [Kirubakaran 2011](https://doi.org/10.6026/97320630006100) | Deniz aktinomisetleri × GBM |
| [Ahmad 2022](https://doi.org/10.1007/s12033-022-00629-3) | Denizel bileşikler × beyin hastalıkları |
| [Arulsamy 2026](https://doi.org/10.1038/s41598-026-81932-w) | CMNPD × androjen reseptörü (ML hunisi) |
| [Liu 2026](https://doi.org/10.3390/ijms27052484) | CMNPD × RSV F proteini |
| [Liu 2024](https://doi.org/10.1080/13880209.2024.2359659) | Denizel bileşikler × glioma (derleme) |
| [Devi 2024](https://doi.org/10.1007/s12033-024-01287-3) | Denizel nanoformülasyon × GBM (derleme) |
| [Lyu 2020](https://doi.org/10.1093/nar/gkaa763) | CMNPD veritabanı |
| [Meng 2021](https://doi.org/10.1038/s41597-021-01069-5) | B3DB veri seti |
| [Xu 2026](https://doi.org/10.3390/ph19081319) | DeepBBB |
| [Shirolkar 2026](https://doi.org/10.64898/2026.11.19.767839) | BrainRoute (ön baskı) |
| [Yang 2026](https://doi.org/10.1186/s13321-026-01331-1) | Doğal ürünlerde ADMET araç karşılaştırması |
| [Swanson 2024](https://doi.org/10.1093/bioinformatics/btae416) | ADMET-AI |
| [McNutt 2021](https://doi.org/10.1186/s13321-021-00522-2) | GNINA 1.0 |
| [Eberhardt 2021](https://doi.org/10.1021/acs.jcim.1c00203) | AutoDock Vina 1.2.0 |
| [Adasme 2021](https://doi.org/10.1093/nar/gkab294) | PLIP 2021 |
| [Yang 2019](https://doi.org/10.1021/acs.jcim.9b00237) | Chemprop / D-MPNN |
| [Xu 2022](https://doi.org/10.1021/acsomega.2c05826) | Kenetleme başarısızlıklarının incelenmesi |

**Aramanın sınırı (24 Aralık 2026):** atıf grafiğinin ileri adımı (bir makaleye
atıf verenler) OpenAlex üzerinden ağ tarafından engellendi, Europe PMC'nin atıf
ucu iki denemede de hız sınırına takıldı. Yani "bunu yapan araç bulamadım"
cümleleri anahtar kelime taramasına, DockM8 ve Anyone Can Dock'un kendi
karşılaştırma tablolarına (toplam 21 araç) ve elle yapılan aramalara dayanıyor.
Mutlak bir yokluk kanıtı değil. Yeni bir oturumda atıf grafiği adımı
tekrarlanabilirse E bölümündeki iddialar yeniden sınanmalı.
