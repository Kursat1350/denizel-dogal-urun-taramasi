# Düzeltme kaydı — OnkoSilico

Bulunan hataların tamamı düzeltildi. Her madde: **ne bozuktu → ne yapıldı → nasıl doğrulandı.**

---

## 🔵 Gerçek CMNPD verisiyle ilk koşum — 3 kusur (9 Aralık 2026)

cmnpd.org'dan indirilmiş iki gerçek SDF ihracatı (2583 + 1686 = **4269
bileşik**) `input/` içine konup AŞAMA 1 koşturuldu. Üçü de yalnızca gerçek
veriyle ortaya çıkan, sentetik testlerin yakalayamadığı kusurlar:

### G1. CMNPD'nin kimlik alanı tanınmıyordu → bütün kimlikler kayboluyordu
`common.read_compound_file`, SDF içinde kimlik olarak `CMNPD_ID`, `ID`,
`DATABASE_ID` arıyordu. cmnpd.org'un ihracatı bu alanı **`COMPOUND_ID`**
diye yazıyor ve SDF başlık satırını **boş** bırakıyor. Sonuç: 4269 bileşiğin
hiçbiri gerçek kimliğini almıyor, hepsi `SDF_0`, `SDF_1` … oluyordu. Hiçbir
aşama hata vermiyordu — kimlik yine tekil, yine doluydu — ama nihai listedeki
aday artık CMNPD kaydına geri bağlanamıyordu.

**Düzeltme:** `COMPOUND_ID`/`compound_id` kimlik listesine eklendi; yalnızca
boşluktan oluşan kimlik kabul edilmiyor; `_Name` boşsa sıra numarasına
düşülüyor.

### G2. SDF'nin 80 karakter sarması 121 molekülü eliyordu
SDF veri alanları 80 karakterde satıra sarılıyor, uzun SMILES'ler de
bölünüyor: 4269 kaydın **159'unda** SMILES birden çok satıra yayılmıştı
(biri 7 satır). Satır sonu içeren SMILES, RDKit'te `extra open parentheses`
ile reddediliyordu.

**Düzeltme:** SDF alanından okunan SMILES'teki tüm boşluklar atılıyor
(SMILES'te boşluk karakteri olamaz, bu yüzden güvenli) ve kaç tanesinin
onarıldığı ekrana yazılıyor.

**Ölçülen etki:** standartlaştırmayı geçen molekül **4085 → 4206**,
başarısız **183 → 62**. 121 molekül boşuna eleniyordu.

### G3. Okunamayan kayıt ve elenen moleküller iz bırakmıyordu
`mol is None` olan kayıt sessizce atlanıyordu: huni "4268 okundu" diyordu
ama girdi 4269 kayıt içeriyordu ve eksik 1 kaydın nereye gittiği hiçbir
yerde yazmıyordu. Standartlaştırmayı geçemeyen moleküllerin de yalnızca
**sayısı** biliniyordu, kimlikleri değil.

**Düzeltme:** okunamayan kayıtlar sayılıp uyarı olarak bildiriliyor; elenen
moleküllerin kimliği + ham SMILES'i
`<hedef>/interim/cmnpd_standartlastirilamayan.csv` dosyasına yazılıyor ve
dosya adı provenance'a giriyor. (Kalan 62 kayıt gerçek kimya sınır
durumları: arsenik içeren bileşikler, `S1CSSC1` gibi değerlik sorunlu
yapılar.)

### Yeni süit: `tests/test_girdi_okuma.py`
`read_compound_file` ve `find_input_file`'ın **hiç testi yoktu** — bu yüzden
üç kusur da fark edilmemişti. 27 denetim: kimlik alanı adları, boş başlık,
satıra sarılmış SMILES, okunamayan kayıt sayımı, SDF/CSV/TSV/SMI/GZ/ZIP
yolları, `max_records`, ve `find_input_file`'ın dosya seçimi. Ayrıca kütüphane
dosyasının yanına konan köken notu (`*.kaynak.txt`) kütüphane sanılmasın diye
`config.INPUT_EXCLUDE_PATTERNS`'e `kaynak`/`readme`/`provenance` eklendi.

Süit toplamı: **10 süit, 497 denetim, 0 başarısız.**

---

## 🟣 Yapısal değişiklik — hedef artık seçilebilir (9 Aralık 2026)

Pipeline EGFR'ye çakılıydı: ChEMBL kimliği, PDB kaydı, ko-kristal ligand,
cep rezidüleri, pozitif kontrol ve kan-beyin bariyeri elemesi `config.py`
içinde sabitti. Artık hedef bir parametre: `--hedef <anahtar|CHEMBL../PDB|
*.json>` ya da `GBM_HEDEF`. Kullanım ve kendi hedefini yazma:
**[HEDEFLER.md](HEDEFLER.md)**.

Bu bir hata düzeltmesi değil, istenen bir yetenek; ama yanlış yapılırsa
**sessiz** bir hata sınıfı doğuruyor: başka bir proteinin biyoaktivite
verisiyle model eğitmek, başka bir cebe yerleştirmek ya da önceki hedefin
önbelleğini yeniden kullanmak. Hiçbir aşama bunu kendiliğinden fark etmez
ve sonuç doğru hedefin adıyla yayınlanır. Onun için dört önlem konuldu:

1. **Çalışma anında ChEMBL kimlik doğrulaması.** AŞAMA 1 indirmeden önce
   `/target/<id>.json` okur; gen sembolü uyuşmazsa **durur**, PDB kaydı o
   hedefin çapraz referansları arasında değilse uyarır. Sonuç özet JSON'a
   (`chembl_dogrulama`) ve yayınlanan sayfaya girer. Ağ yoksa doğrulama
   yapılamadığı **açıkça yazılır**, sessizce geçilmez.
2. **Hedef başına klasör:** `<proje kökü>/<hedef>/{interim,results,models,
   docking,figures,logs,site}`. `input/` ve `bin/` paylaşılır. Eski
   kurulumlarda EGFR'nin düz düzeni korunur (`config.duz_duzen()`).
3. **Çözümleme önbelleğinde hedef imzası** (`docking/hedef_cozum.json`):
   imza uyuşmazsa yeniden çözülür.
4. **Her çıkarım ekrana ve özete yazılır:** seçilen ko-kristal ligand +
   elenen adayların sebepleri, seçilen zincir + temas sayısı, kilit rezidü
   sayısı **ve kaynağı**, pozitif kontrolün nereden geldiği.

Bu iş sırasında ortaya çıkan ve düzeltilen gerçek kusurlar:

### H1. Ko-kristal ligand "en büyük HET grubu" diye seçilemez
Naif seçim MAO-B/2V5Z'de **FAD kofaktörünü** (53 ağır atom), CA II/3K34'te
çinkoyu, CDK2/1H1S'te **fosfo-treonini (TPO)** ligand sanıyor; grid kutusu
yanlış yere kuruluyor. Dahası TPO/SEP/PTR/MSE gibi modifiye aminoasitler
polimerin parçasıdır — reseptörden atılırsa zincirde **boşluk** kalır.

**Düzeltme:** `common.kristal_ligand_adaylari()` suyu, ~100 kristalizasyon
katkısını (`COZUCU_HETERO`), ~45 kofaktörü (`KOFAKTOR_HETERO`), 28 modifiye
aminoasidi (`config.MODIFIYE_REZIDULER`) ve 6 ağır atomdan küçük grupları
eler; **elenme sebebi her aday için saklanır ve basılır.** Modifiye
aminoasitler ve metaller `KEEP_HETERO_RESNAMES`'e girer, yani reseptörde
kalır. Hedef `koru_hetero` ile kofaktörünü bildirir; bildirilmiş bir
kofaktör korunmazsa uyarı çıkar.

**Doğrulama:** `tests/test_hedefler.py`, elde yazılmış bir PDB metniyle
(su + SO4 + 53 atomlu FAD + TPO + ligand) FAD'ın en büyük grup olmasına
rağmen elenip 8 atomlu `LIG`in seçildiğini sınıyor.

### H2. Reseptör zinciri, ligandın zincir harfinden alınamaz
6LU7 benzeri yapılarda ligand kendi zincirine (ör. C) yazılır ve o zincirde
neredeyse hiç protein atomu yoktur → reseptör **boş** çıkar.

**Düzeltme:** `common.ligand_zinciri_sec()` zinciri **temasa** göre seçer
(ligandın 6 Å'ında en çok atomu olan zincir) ve seçim gerekçesini basar;
ligand iki zincirin arayüzündeyse uyarır.

**Doğrulama:** aynı sentetik PDB'de ligand zincir C'de, 9 atomlu temas eden
zincir A ve 30 atomlu ama 50 Å uzaktaki zincir B var; seçim **A**.

### H3. Aynı ligandın kopyaları birleşiyordu
2HYY'de imatinib (`STI`) **dört kopya**; `extract_hetero_lines` hepsini
döndürüyor, grid kutusu proteinin tamamını kaplıyordu.

**Düzeltme:** `extract_hetero_lines(..., resnum=...)` ve rezidü numarasına
göre kopya seçimi; kopya sayısı raporlanıyor.

### H4. CNS olmayan hedefte BBB elemesi bilimsel olarak yanlıştı
BBB filtresi, hedefi beyin dışında olan bir protein için molekülleri
**alakasız** bir sebeple eler.

**Düzeltme:** hedefin `cns` alanı kapıyı seçiyor — CNS'te BBB kuralı + ML
BBB olasılığı + CNS-MPO bileşik skoru; değilse Lipinski+Veber kapısı
(`common.rule_flags` → yeni `ilac_benzeri_ok`) + QED bileşik skoru, ve
**ML BBB modeli hiç eğitilmiyor.** Kolon adı aşağı akış için
`bbb_composite` kaldı, ama ne olduğu ekrana, özete ve rapora yazılıyor
("hedef CNS DEĞİL — BBB filtresi UYGULANMADI").

### H5. Literatür cep listesi, otomatik listeyle karışıyordu
`hedef_cozumle()` tek bir `kilit_rezidu` alanı yazıyor, kaynağını ise
hedefin literatür etiketiyle basıyordu: EGFR'de **otomatik** türetilen 17
rezidü "literatür" diye raporlanıyordu.

**Düzeltme:** iki alan ayrıldı — `temas_rezidu` (her hedefte otomatik temas
kabuğu) ve `kilit_rezidu` (literatür varsa o). Literatür listesi varsa
otomatik listeyle **örtüşmesi** de hesaplanıp basılıyor; örtüşmeyen rezidü
varsa uyarı çıkıyor (numaralandırma o PDB'ye uymuyor olabilir).

**Doğrulama:** gerçek 1M17 ile koşuldu — literatürdeki 11 rezidünün
**11'i** ligandın 4.5 Å temas kabuğunda (`11/11 [OK]`).

### H6. `json.dumps` "Circular reference detected" ile patlıyordu
Hedef tanımında ligand verilmiş olduğunda `kristal_ligand_sec()` aday
listesinin bir öğesini döndürüp içine aynı listeyi koyuyordu; çözümleme
önbelleği **hiç yazılamıyordu** (dört hedefte de üretildi).

**Düzeltme:** seçim `dict(...)` ile kopyalanıyor. Test, seçimin
`json.dumps` ile yazılabildiğini sınıyor.

### H7. Aşama 02/03/04/05'te yol sabitleri bayat kalıyordu
`config` import anında, `--hedef` ise argparse'tan sonra okunuyor. Modül
düzeyindeki `BBB_MODEL_PATH`, `MODEL_DIR`, `LIG_DIR`, `POSE_DIR`,
`GNINA_DIR` gibi sabitler **eski hedefin** klasörünü gösteriyordu: bir
hedefin modeli/pozları başka hedefin klasörüne yazılabilirdi.

**Düzeltme:** her aşamanın `main()`'inde bu sabitler `global` ile yeniden
bağlanıyor, her birinin yanında neden gerektiği yazılı.

### H8. `is_yoneticisi.calisiyor()` süreç çıkınca "bitti" diyordu
Çıktı okuyucu iplik borudaki son satırları yazmadan "bitti" denince
günlük **yarım**, çıkış kodu `None` görünüyordu; daha kötüsü `baslat()` bu
fonksiyona güvendiği için eski koşunun ipliği hâlâ yazarken yeni koşu
başlatılabiliyor, iki koşunun çıktısı iç içe giriyordu.

**Düzeltme:** koşu, çıktısı tamamen okunana kadar "sürüyor" sayılıyor
(10 s drenaj sınırıyla: çıktı borusunu tutan bir torun süreç arayüzü
sonsuza kadar "sürüyor" göstermesin).

**Doğrulama:** `tests/test_arayuz.py` tam süit içinde ara sıra bu yüzden
düşüyordu; düzeltmeden sonra 105/105.

### H9. `hedefler.py --sablon` belgelerdeki biçimde çalışmıyordu
README, HEDEFLER.md, arayüz ve Colab defteri `python src/hedefler.py --sablon
> hedefim.json` yazıyordu; bayrak **değeri zorunlu** olduğu için bu komut
argparse hatası veriyordu — yani belgelenen yol hiç denenmemişti.

**Düzeltme:** `--sablon` artık `nargs="?"`: dosya adı verilirse dosyaya,
verilmezse **ekrana** basıyor (açıklama metni `stderr`'e gidiyor ki
yönlendirilen JSON kirlenmesin). Ayrıca **doldurulmamış şablon** reddediliyor:
`CHEMBL0000`/`0XXX`/`KISA_AD`/`GEN_SIMGESI` değerleri kaldıysa hata, dakikalar
sonra anlaşılmaz bir ChEMBL 404'ü olarak değil, hemen ve adıyla geliyor.

**Doğrulama:** `tests/test_hedefler.py`'de 5 yeni denetim (iki `--sablon`
biçimi, açıklama dosyası, katalog listesi, doldurulmamış şablonun reddi) →
süit 75'ten **80 denetime** çıktı.

### H10. Teslim zip'i temiz açıldığında bir süit sessizce kayboluyordu
`tests/hepsini_kostur.py`, `test_baslatici.py`'yi yalnızca proje kökünde bir
`.zip` varsa listeye alıyordu. Zip'i temiz bir klasöre açıp testleri
koşturduğumda özet "6 geçti, 2 atlandı" dedi — ama süit sayısı 9. Yani bir
süit ne koştu ne atlandı, **hiç görünmedi**.

**Düzeltme:** zip yokken de listeye giriyor, `[ATLANDI]` ve sebebiyle
("proje kokunde .zip yok"). Temiz açılan kopyada artık 6 + 3 = 9.

### Hedef kataloğu nasıl doğrulandı
Katalogdaki 9 hedefin (`egfr`, `vegfr2`, `braf`, `abl1`, `ache`, `maob`,
`cdk2`, `parp1`, `ca2`) her alanı **9 Aralık 2026'da** canlı ChEMBL REST
API'si (`/target/<id>.json` → tercih edilen ad, organizma, hedef tipi,
HGNC gen sembolü, PDBe çapraz referansları) ve RCSB (`files.rcsb.org`) ile
tek tek karşılaştırıldı; hiçbiri hafızadan yazılmadı. Ko-kristal ligand
seçimi, zincir seçimi ve kontrol SMILES türetmesi dört hedefte
(VEGFR2/4ASD, MAO-B/2V5Z, CDK2/1H1S, AChE/4EY7) uçtan uca koşuldu:
sorafenib, safinamid, donepezil ve 4SP'nin SMILES'leri `<HET>_ideal.sdf`
üzerinden doğru türetildi.

**Katalogda bilerek olmayan hedef:** SARS-CoV-2 Mpro / 6LU7 — N3 inhibitörü
`02J`+`010`+`PJE` olarak üç HET koduna bölünmüştür, otomatik seçim 13
atomlu bir parçayı seçer. Bu, `--kristal-ligand` gerektiren durumun tam
örneğidir ve HEDEFLER.md'de böyle anlatılıyor.

---

## 🔴 Kritik

### 1. `common.mol_to_hetatm_pdb` — PDB kolonları 1 karakter kaymış
Format dizesinde `altLoc` (kolon 17) alanı atlanmıştı; 17. kolondan sonraki her alan sola kaymıştı. PLIP ligandı `LIG` yerine **`IG`** okuyor, `parse_plip_xml`'deki `het != "LIG"` filtresi **tüm bağlanma bölgelerini atlıyor** ve AŞAMA 5'in bütün etkileşim çıktıları (Jaccard, Met769 H-bağı, kilit rezidü kapsamı, ısı haritası) boş kalıyordu.

**Düzeltme:** format PDB v3.3'e göre yeniden yazıldı, satırlar 80 karaktere tamamlanıyor, atom adı hizası element uzunluğuna göre ayarlanıyor (`CL1 ` vs ` C1 `), koordinat alana sığmazsa hata veriliyor, `assert len(line) == 80` ile korunuyor.

**Doğrulama** (cetvelle karşılaştırmalı test):
```
önce : altLoc='L'  resName='IG '  chainID=' '  x(31-38)=' 22.013 '  len=77
sonra: altLoc=' '  resName='LIG'  chainID='Z'  x(31-38)='  22.013'  len=80
```

### 2. `common.pdbqt_to_rdkit` — poz ↔ skor hizası kayıyordu
`[m for m in created if m is not None]` çevrilemeyen pozları listeden sessizce düşürüyordu, ama çağıranlar `poses[i]` ile `scores[i]`'in aynı Vina moduna ait olduğunu varsayıyordu. Sonuç: redockingde yanlış afinite/RMSD etiketi; `export_best_poses`'ta MODEL 1 çevrilemediğinde **2. poz, 1. pozun skoruyla "en iyi poz"** olarak kaydediliyor ve AŞAMA 5/6 buna dayanıyordu. Ayrıca Meeko'nun `from_pdbqt_mol()` fonksiyonu ligand başına tek molekül + çok conformer döndürdüğü için Meeko yolunda 9 poz yerine 1 poz görülüyordu.

**Düzeltme:** her `MODEL` bloğu tek tek çevriliyor (ölü duran `split_pdbqt_models` artık kullanılıyor), dönen liste bloklarla **birebir hizalı**, çevrilemeyen poz `None`. `export_best_poses` yalnızca `max_poses=1` ile MODEL 1'i çeviriyor; çevrilemezse ligand atlanıp sayılıyor (`n_best_poses_unconvertible`).

### 3. `05_rescoring` — sanitize edilmemiş molekül SDWriter'a yazılıyordu
`SDMolSupplier(sanitize=False)` ile okunan molekülde RingInfo kurulmaz; `SDWriter.write()` kekülizasyonda `RingInfo not initialized` ile patlıyordu → GNINA aşaması ilk parçada çöküyordu.

**Düzeltme:** yeni `common.sanitize_for_write()` (SanitizeMol → UpdatePropertyCache + FastFindRings kurtarma yolu) her yazmadan önce çağrılıyor; yeni `read_poses()` önce `sanitize=True` deniyor ve kaç kaydın hangi yolla okunduğunu raporluyor. Parçadan poz kaybolursa aşama **durur** (skor yanlış ligandlara gitmesin diye). Bonus: bayat `chunk_*_scored.sdf` dosyası artık siliniyor (eski skorların okunması engellendi).

### 4. Pozitif kontrol kalibrasyonu geçersizdi
Konsensüs, bileşen Z-skorlarının ağırlıklı ortalaması. Erlotinib kontrolünün `chemprop_pred`'i AŞAMA 4'te NaN yazılıyor, ADMET tablosunda satırı olmadığı için `bbb_composite`/`bbb_prob`/`cns_mpo4_norm` de NaN kalıyordu: **kontrol 2, adaylar 5 bileşenle** skorlanıyordu. README'nin "pozitif kontrol kalibrasyonu" dediği sıralama yorumlanamazdı.

**Düzeltme:**
* AŞAMA 2 kontrolü de aynı kod yolundan geçiriyor (`pass_mode='kontrol'`, filtre çıktısına/aday havuzuna **girmiyor**).
* AŞAMA 3 kontrolü aynı modelle skorlayıp `interim/control_dl_score.csv`'ye yazıyor.
* AŞAMA 4 bu değeri okuyor.
* AŞAMA 6 bileşen kümelerini satır bazında karşılaştırıp (`components_used`) uyumsuzluk varsa sıralamayı **`KIYASLANAMAZ`** olarak işaretliyor ve eksik bileşenleri adıyla söylüyor.

### 5. İndirme bütünlüğü doğrulanmıyordu (GNINA 1.28 GB)
`dest.exists() and size > 0` yeterli sayılıyordu → yarıda kesilen indirme kalıcı olarak "önbellek" kabul ediliyor, bozuk binary sessizce kullanılıyordu. GNINA'nın gerçek boyutunu ölçtüm: **1 277 859 864 bayt.**

**Düzeltme:** indirme geçici `.part` dosyasına yapılıp doğrulanınca taşınıyor; `Content-Length` ↔ inen bayt, asgari boyut (`config.BINARY_MIN_BYTES`) ve istenirse SHA-256 kontrol ediliyor; önbellekteki dosyanın boyutu da HEAD ile karşılaştırılıyor. `00_setup` artık boyut + SHA-256 basıyor, yerel kopyayı doğruluyor, sürüm kontrolü zaman aşımı 600 s.

### 6. `find_input_file` yanlış dosyayı okuyabiliyordu
Koşulsuz en büyük dosya seçiliyordu; oysa dokümanlar harici ADMET tablosunun da `input/` içine konmasını söylüyor.

**Düzeltme:** `--input-file` ile elle seçim; adında `cmnpd` geçenler tercih; `config.INPUT_EXCLUDE_PATTERNS` (admet, swissadme, bbb_, chembl…) dışlanıyor; seçim gerekçesi ve tüm adaylar etiketlerle yazdırılıyor.

---

## 🔴 Duman testinde ortaya çıkan 3 yeni hata

### 6b. `find_input_file`: 'cmnpd' tercihi dışlama listesini eziyordu
6 numaralı düzeltmede eklediğim "adında `cmnpd` geçen dosyayı tercih et" kuralı, **dışlama listesinin önüne geçiyordu**. Sonuç: boru hattının kendi çıktısı olan `bbb_filtered_cmnpd.csv` hem `bbb_` ile dışlanıyor hem `cmnpd` içeriyordu ve **seçilen dosya o oluyordu** — AŞAMA 1 zaten filtrelenmiş, küçültülmüş bir kütüphaneyi "tüm CMNPD" sanıp sessizce devam ediyordu.

**Düzeltme:** tercih artık yalnızca dışlanmayan dosyalar arasından yapılıyor (`preferred ⊆ allowed`).

**Doğrulama:**
```
input/ = { bbb_filtered_cmnpd.csv (90 KB), marine_library.sdf (100 B) }
  önce : bbb_filtered_cmnpd.csv   <-- boru hattinin KENDI ciktisi
  sonra: marine_library.sdf       [OK]
```


### 1b. ChEMBL indirmesi 5 kat yavaştı
`chembl_webresource_client`'ın sayfa boyutu `Settings.MAX_LIMIT`'tir ve **varsayılanı 20**. CHEMBL203'ün 28 371 kaydı için bu 1419 ayrı HTTP isteği demek. Ölçtüm:

| sayfa boyutu | hız | 28 371 kayıt |
|---|---|---|
| 20 (varsayılan) | ~14 kayıt/s | **~35 dakika** |
| 1000 (`config.CHEMBL_PAGE_SIZE`) | ~73 kayıt/s | **~6.5 dakika** |

`Settings` artık `new_client` içe aktarılmadan **önce** ayarlanıyor (sonra ayarlamak etkisiz). Metot yoksa uyarı basılıp devam ediliyor.

### 2b. TER kaydının seri numarası hep 0 kalıyordu *(kendi düzeltmemin yan etkisi)*
PLIP komplekslerine eklediğim `ter_record()` serial alanını `0` yazıyordu ve `renumber_pdb_serials()` yalnızca ATOM/HETATM'ı yeniden numaralandırdığı için dosyada **0 olarak kalıyordu**. PDB v3.3'e göre TER bir seri numarası *tüketir* ve değeri kendinden önceki atomun numarası + 1'dir.

**Düzeltme:** `renumber_pdb_serials` artık TER'e de sıradaki numarayı yazıyor; `ter_record` iCode'u koruyor, sayısal olmayan resSeq'e dayanıklı ve ATOM/HETATM dışı bir satırla çağrılırsa **hata veriyor** (sessizce boş alanlı TER üretmek yerine).

**Doğrulama** (gerçek 1M17 + erlotinib kompleksi):
```
son protein atomu serial : 2497
TER kaydi                : 'TER    2498      PRO A 995'
ilk ligand atomu serial  : 2499        ligand resName: LIG
'END' ile cagrilinca      : ValueError  [OK]
```

---

## 🟠 Önemli

| # | Hata | Düzeltme |
|---|---|---|
| 7 | `compute_box`: merkez centroid, boyut min/max uzanımı → kutu ligandı kapsamayabilir | Yarı-kenar = *merkezden* en uzak atoma mesafe + buffer. `contains_ligand` / `size_clamped` raporlanıyor, kapsamazsa uyarı. Kanıt aşağıda |
| 8 | `scaffold_split`: tek büyük iskelet grubu train'i boşaltıyordu (test=%100) | Train bütçesini tek başına aşan gruplar zorunlu train'e; boş küme uyarısı. AŞAMA 3 `MIN_SPLIT_SIZE` altında **açık hata** veriyor |
| 9 | Eşik `n*sizes[1]/2` → `sizes=(0.8,0.0,0.2)` ile 0 olup "balanced" tamamen devre dışıydı | Chemprop'un gerçek kuralı: `max(val,test)*n/2` |
| 10 | `pick_column`: 2 harfli "id" alt dizesi `Lipid_Class`'ı kimlik kolonu seçiyordu | 4 kademeli eşleşme: tam → alt çizgiyle ayrılmış tam parça → önek/sonek (≥4) → alt dize (≥5) |
| 11 | PDBQT önbelleği içeriği doğrulamıyordu; `safe` ad çakışması | Yanına `.smi` damgası yazılıyor, SMILES uyuşmazsa yeniden üretiliyor; dosya adına kimliğin kısa SHA-1'i ekleniyor. `onbellekten / yeniden uretilen` sayıları raporlanıyor |
| 12 | `cmnpd_id` tekilleştirilmiyordu → merge satır çoğaltması | AŞAMA 1'de tekillik zorlanıyor (`_dupN`), AŞAMA 4'te tekrarlar düşüyor, AŞAMA 6'da merge satır sayısını değiştirirse **hata** |
| 13 | Tüm HETATM'lar sessizce atılıyordu (`keep_hetero` hiç doldurulmuyordu) | `config.KEEP_HETERO_RESNAMES` (Zn/Mg/Mn…) korunuyor; atılan/korunan hetero rezidüler ekrana ve özete yazılıyor |
| 14 | GNINA yalnızca en iyi Vina pozunu skorluyor ama bu belgelenmemişti | README "Bilinen sınırlar" §6'ya eklendi |
| 15 | Boş veri uç durumları: `dock_all` KeyError, `merge_external_admet` IndexError, tek sınıflı ROC-AUC, `--smoke`'ta 0 molekül | `DOCK_COLUMNS` ile sabit şema; `keep` boşsa katman atlanıyor; tek sınıflı test ve küçük bölme için açık hata; smoke'ta da tamamlama çalışıyor; 0 molekül → açıklayıcı hata |

### 7 numaralı düzeltmenin kanıtı (gizli/latent hata)

`compute_box` genel olarak geometrik olarak yanlıştı ama **1M17 için zararsızdı**; ikisini de ölçtüm:

```
ASIMETRIK SENTETIK LIGAND (40 atomluk küme + 1 uzak atom)
  ESKI : boyut=[26.04 20. 20.]  kapsiyor=False   en kucuk pay = -1.00 A   <-- atom KUTU DISINDA
  YENI : boyut=[30.   20. 20.]  kapsiyor=True    en kucuk pay = +0.98 A   (size_clamped=True)

GERCEK 1M17 AQ4 LIGANDI (29 agir atom)
  ESKI : boyut=[25.71 20. 20.]  kapsiyor=True    pay = +4.68 A
  YENI : boyut=[26.34 20. 20.]  kapsiyor=True    pay = +5.00 A
  merkez kaymasi = [0. 0. 0.] A
```

Yani: **1M17 sonuçların hiçbiri bu hatadan etkilenmemişti**; düzeltme başka bir hedefe/liganda geçildiğinde kutunun ligandı kesmesini engelliyor. 1M17 için tek değişiklik kutunun 0.63 Å büyümesi ve payın tam 5.0 Å'a oturması.

---

## 🟡 Doküman ↔ kod tutarsızlıkları

| # | Düzeltme |
|---|---|
| 16 | Konsensüs üç yerde farklı anlatılıyordu ("ağırlıklı toplam" / "ortalama") → `config.py`, `06`, README, notebook ve `top10_summary.md`'de **ağırlıklı ortalama** olarak tek tanım; özet JSON'a `consensus_definition` eklendi |
| 17 | README "SHA-256 … özete girer" diyordu ama girmiyordu → `cmnpd.input_file` / `input_bytes` / `input_sha256_16` + huni gerçekten yazılıyor |
| 18 | Notebook "+5 Å", README "+2×5 Å" → ikisi de yeni formüle göre düzeltildi |
| 19 | `B3DB_classification_extended.tsv` **404** (doğruladım) → depodaki gerçek ad `…_extended.tsv.gz` 68 MB olduğu için yedek `B3DB_classification_external.tsv` yapıldı; `fetch_text` artık boyut sınırlı, küçük eğitim seti uyarı veriyor (`BBB_MIN_TRAIN_ROWS`) |
| 20 | `run_all` docstring "00 → 06" ama varsayılan 1→6 → docstring + README düzeltildi, `--from 0` belgelendi, geçersiz `--only` artık KeyError yerine anlaşılır hata |
| 21 | `CHEMPROP_ENSEMBLE` ve `EMBED_MAX_ATTEMPTS` hiç kullanılmıyordu → ikisi de gerçekten kullanılıyor (`--ensemble-size`; ETKDG başarısızsa `useRandomCoords` ile tekrar deneme). `split_pdbqt_models` ölü koddu, artık çekirdek işlevde |
| 22 | AŞAMA 4 redocking başarısızken özete `redock` yazıyor, AŞAMA 6 `redock_validation` okuyordu → anahtar adı eşitlendi |

---

## 🟡 Notebook

| # | Düzeltme |
|---|---|
| 23 | Hücre 11/14/17/20/23 dosyaları koşulsuz açıyordu; çizim fonksiyonları veri yoksa **dosya üretmeden** `return` ediyordu → GNINA/PLIP yoksa `FileNotFoundError`. Artık `show_img` / `show_json` / `read_csv_opt` yardımcıları eksik dosyayı `[yok] …` diye bildiriyor, çizim fonksiyonları ise `C.save_placeholder_fig()` ile **sebebi yazan** figür üretiyor |
| 24 | `img.save()` → `MolsToGridImage` IPython nesnesi döndürebiliyordu (AttributeError) → `useSVG=False, returnPNG=True` ile PNG açıkça isteniyor, bytes/base64/PIL üç yol da ele alınıyor |
| 25 | `--task classification`'da parity figürü üretilmez ama hücre bekliyordu → artık opsiyonel |
| 26 | `--skip-redock` ile `redock_validation.json` hiç yazılmıyordu → atlandığını belirten JSON yazılıyor |

---

## ⚪ Küçük

* Kullanılmayan import'lar temizlendi: `00_setup` (`json`, `os`), `01` (`math`), `03` (`Optional`, `Tuple`), `04` (`traceback`, `Tuple`), `05` (`Sequence`), `common` (`io`).
* `get_logger` tek global logger önbelleğe alıyordu (ikinci çağrıda `stage` yok sayılıyordu) → aşama başına logger.
* `vina_version()` her çağrıda alt süreç açıyordu → önbelleğe alındı.
* Yer tutucusuz f-string (`04`) düzeltildi.
* `jaccard(∅, ∅)` → `0.0` yerine `NaN` ("profil yok" ≠ "örtüşme yok").
* `symmetry_rmsd` artık ters sırayı da deniyor ve başarısızsa atom sayılarıyla anlaşılır hata veriyor (sessiz NaN yok).
* PLIP komplekslerine protein/ligand arasına **TER** kaydı eklendi.
* `parse_plip_xml` hetid eşleşmesi boş kalırsa tüm bölgelere düşüp uyarı basıyor (sessiz boş profil imkânsız).
* Chemprop tahmin sayısı girdiyle eşleşmezse (`expect_n`) aşama duruyor.
* Yeni `C.warn()` ile tüm uyarılar tek biçimde.

---

## Değişmediği doğrulanan değerler

1M17 PDB'si indirilip kodun kendi fonksiyonlarıyla yeniden ölçüldü:

```
su atomu        20 -> 20      ✓      AQ4 ağır atom    29 -> 29         ✓
reseptör atomu  2497 -> 2497  ✓      rezidü           312 -> 312       ✓
grid merkezi    (22.014, 0.253, 52.794)  ✓ (değişmedi)
kutu            25.71 -> 26.34 x 20.0 x 20.0   (7 numaralı düzeltme)
8 Å içinde atom 68 -> 68      ✓      atılan hetero    yok              ✓
```
11 kilit cep rezidüsünün hepsi 1M17 zincir A'da mevcut; CNS MPO4 istenirlik fonksiyonları Wager 2010 ile uyumlu.

`ERLOTINIB_SMILES` **bağımsız olarak doğrulandı**: RCSB'den inen `AQ4_ideal.sdf` şablonuyla kristal ligandın bağ dereceleri atandığında çıkan kanonik SMILES, `config.ERLOTINIB_SMILES` ile birebir aynı:
```
C#Cc1cccc(Nc2ncnc3cc(OCCOC)c(OCCOC)cc23)c1
```

B3DB ayrıştırması doğru çalışıyor; ham dosyadaki 4954/2851 sayıları yerine **standartlaştırma + tekrar temizliği sonrası** gerçek eğitim seti: **7742 molekül (4904 BBB+ / 2838 BBB−)**. (Önceki raporda ham dosya sayılarını vermiştim; eğitimde kullanılan sayılar bunlar.)

## Doğrulama komutları

```powershell
python -m py_compile src/*.py
python src/run_all.py --smoke
```

---

## Ek: Colab'daki ikinci çöküşün iki sebebi (KUR_VE_CALISTIR.py)

Bu iki hata da **benim yazdığım kurulum hücresindeydi**, pipeline kodunda değil. İkisi
birlikte şu belirtiyi veriyordu: `src/ guncellendi: 0 / 10 dosya`, ardından hiçbir
çıktı olmadan `HATA (rc=1)`.

### A) Zip üye adlarındaki ters bölü (0 / 10 dosya)

Dosya adı eşleştirmesi `Path(uye).name` ile yapılıyordu. Windows'ta üretilmiş bir
zip'in üye adları ters bölü ile ayrılabiliyor (`src\00_setup.py`). Linux'ta — yani
Colab'da — `pathlib` ters bölüyü **ayırıcı saymaz**, dolayısıyla `.name` bütün
dizgiyi döndürür ve hiçbir dosya aşama listesiyle eşleşmez:

| üye adı | Windows `.name` | Linux `.name` |
|---|---|---|
| `src/00_setup.py` | `00_setup.py` ✓ | `00_setup.py` ✓ |
| `src\00_setup.py` | `00_setup.py` ✓ | `src\00_setup.py` ✗ |

Yerel testim Windows'ta koştuğu için 10/10 diyordu; aynı kod Colab'da 0/10 veriyordu.
Testin platformu kodun platformundan farklı olduğu için hata gözden kaçtı.

Düzeltme: eşleştirme artık `pathlib`e değil, açık dizgi işlemine dayanıyor
(`uye.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]`), ve zip ayırıcıları
daima eğik çizgi olacak şekilde yeniden paketlendi.

Ayrıca dosya adı yerine `files.upload()`un döndürdüğü **baytlar** kullanılıyor:
Colab aynı adlı dosya varsa diske `... (1).zip` yazdığı için ad üzerinden açmak
yanlış/eski zip'i açabiliyordu.

### B) Alt süreç çıktısının kaybolması (sebepsiz görünen rc=1)

Pipeline `subprocess.run([...])` ile başlatılıyordu. Jupyter ve Colab yalnızca Python
düzeyindeki `sys.stdout`u hücre çıktısına yönlendirir; alt sürecin 1 numaralı dosya
tanımlayıcısı çekirdek günlüğüne gider. Sonuç: pipeline'ın bütün çıktısı ve **hata
mesajları** kullanıcıya hiç görünmedi, yalnızca `rc=1` göründü. İlk denemede
çıktının görünmesinin sebebi, o hücrenin `!python ...` kabuk sihri kullanmasıydı —
onu IPython boruyla yakalar.

Düzeltme: `Popen(..., stdout=PIPE, stderr=STDOUT, bufsize=1)` ile çıktı satır satır
okunup basılıyor (`-u` ve `PYTHONUNBUFFERED=1` ile tamponlama kapalı). `run_all.py`
aşamaları `subprocess.run(cmd)` ile çağırdığı ve alt süreçler aynı tanımlayıcıyı
miras aldığı için aşama çıktıları da artık hücrede görünüyor.

### C) Eskimiş kodla sessizce devam etme

A yüzünden `src/` güncellenmediğinde hücre yine de devam ediyor, Drive'daki **eski**
`run_all.py` koşuyor ve ilk çöküşün aynısı tekrarlanıyordu. Artık iki kapı var:

1. 10 aşama dosyasının hepsi zip'ten yazılmadıysa durulur ve zip'in içindekiler listelenir.
2. İçerik doğrulanır: `src/run_all.py` içinde `["--install-deps"]` yoksa durulur.

İkinci kapı için ilk seçtiğim işaret düz `--install-deps` dizgisiydi; o dizgi dosyanın
açıklama satırında da geçtiği için eski sürüm testi geçiyordu. Regresyon testi bunu
yakaladı, işaret asıl kod parçasına çevrildi.

### Test

`test_kur2.py`, Colab'ı taklit ederek 20 denetim yapıyor ve hepsi geçiyor: ters bölülü
zip artık 10/10 veriyor, alt sürecin stdout **ve** stderr satırları hücrede görünüyor,
rc=1 doğru yansıtılıyor, eski sürüm zip ve boş `input/` anlaşılır hatayla duruyor.

---

## Ek 2: "Takılmış gibi görünüyor" — AŞAMA 0'daki sessizlik

Belirti: hücre `PIPELINE BASLIYOR` yazıyor, sonra dakikalarca hiçbir şey basmıyor.

Bu bir **takılma değil, görünürlük eksikliğiydi**. AŞAMA 0'da birbiri ardına gelen
uzun adımların hepsi çıktısı bastırılmış haldeydi:

| adım | süre | eski durum |
|---|---|---|
| `apt-get install libboost-all-dev ...` | 1–3 dk | `stdout=DEVNULL`, hata bile görünmüyordu |
| `pip install` (16 paket, torch/chemprop dahil) | 3–10 dk | `capture_output=True`, kurulum boyunca tek satır yok |
| GNINA 1.3 indirme (1.28 GB, Drive'a) | 2–15 dk | `shutil.copyfileobj`, ilerleme yok |
| 1.28 GB dosyanın SHA-256'sı (ilk 512 MB, Drive'dan) | 1–3 dk | çıktı yok |

Toplamı 10–30 dakika sessizlik. Kullanıcının elinde "çalışıyor mu, dondu mu"
sorusunu ayırt edecek hiçbir veri yoktu.

### Düzeltmeler

**`00_setup.py / pip_install`** — `capture_output` yerine `Popen` ile satır satır
akıtılıyor. `Collecting`, `Downloading`, `Building wheel`, `Installing collected`,
`Successfully installed`, `ERROR` ile başlayan satırlar basılıyor; geri kalanı
bastırılıyor ki çıktı boğulmasın. Son 40 satır hata raporu için saklanıyor.
Bitişte süre yazılıyor.

**`00_setup.py / apt_install`** — başı, sonu ve süresi basılıyor; `apt-get install`
artık `capture_output` ile koşup **hata durumunda son 8 satırı gösteriyor**
(eskiden `DEVNULL` yüzünden apt hatası tamamen kayıptı).

**`common.py / download`** — `shutil.copyfileobj` yerine 1 MB'lık parçalarla okuyan
bir döngü. 20 MB'tan büyük dosyalarda 15 saniyede bir inen miktar, yüzde, hız ve
tahmini kalan süre basılıyor; bitişte toplam süre. Küçük dosyalar sessiz kalıyor.

**`00_setup.py / install_binary`** — 100 MB'tan büyük binary'de SHA-256 hesabı
öncesinde uyarı satırı.

**`KUR_VE_CALISTIR.py`** — **nabız ipliği**. 20 saniyede bir kontrol eder; çıktı
60 saniyedir akmıyorsa kaç saniye sessiz kalındığını ve toplam süreyi basar. Çıktı
aktığı sürece susar. Hücre sonunda toplam süre yazılır. Böylece "sessiz ama
çalışıyor" ile "gerçekten dondu" ayırt edilebiliyor.

### Test

`test_ilerleme.py` — yavaş bir yerel HTTP sunucusundan 25 MB indirip periyodik
ilerleme satırının gerçekten basıldığını, inen baytların ve içeriğin bozulmadığını,
küçük dosyada ilerleme basılmadığını doğruluyor. `pip_install` hem başarı (rc=0,
süre basılıyor) hem başarısızlık (rc≠0, son satırlar gösteriliyor) yolunda
sınanıyor. 11 denetim, hepsi geçiyor.

`test_nabiz.py` — eşikler test için küçültülerek (20 s→1 s, 60 s→3 s) nabzın
tetiklendiği, çıktı akarken sustuğu ve ipliğin `finally` ile durdurulduğu
doğrulanıyor; eşiklerin üretimdeki değerleri ayrıca dizgi olarak kontrol ediliyor.
9 denetim, hepsi geçiyor.

---

## Ek 3: Gerçek takılma — AŞAMA 2'de tek molekül pipeline'ı kilitliyordu

Nabız eklendikten sonra takılmanın yeri görünür oldu: AŞAMA 2, adım 5,
`3B konformer (ETKDGv3+MMFF94)` çubuğu **167/172**'de durdu ve 13 dakikadan uzun
süre ilerlemedi. Bu bir görünürlük sorunu değil, gerçek bir kilitlenmeydi.

### Sebep

`EMBED_MAX_ATTEMPTS = 10` ile ETKDG'nin varsayılan `maxIterations`'ı
(10 × atom sayısı) çarpılıyor. 150 atomlu zor bir makrosiklik için en kötü durum:

```
10 deneme × (10 × 150) iterasyon = 15.000 mesafe-geometri denemesi
```

Tek molekül için 15–25 dakika. Bu çarpım, **önceki turlarda "zor makrosiklikler
tek denemede başarısız oluyor" diye yaptığım düzeltmenin** faturasıydı:
başarı oranını artırdım, en kötü durum çalışma süresini 10 katına çıkardım.

### Düzeltme: iki katmanlı sınır

**Yumuşak (ucuz, `embed_molecule`):** denemeler *arasında* süre bütçesi kontrol
edilir. `EMBED_ATTEMPT_BUDGET_S = 45`; bütçe dolmuşsa kalan denemeler yapılmaz.
Bu Python düzeyinde olduğu için bedava, ama tek bir denemenin kendisi uzun
sürerse yetmez.

**Sert (`embed_dataframe`):** her molekül **ayrı bir süreçte** gömülür ve
`EMBED_TIMEOUT_S = 120` saniyede bitmezse süreç **öldürülür**, havuz yenilenir,
sıradaki moleküle geçilir. Duman testinde sınır 45 s.

Neden süreç? RDKit'in gömme döngüsü C++ tarafında koşuyor ve Python sinyal
işleyicileri yalnızca bytecode'lar arasında çalışıyor. Bu yüzden `signal.alarm`
da, thread ile kesmek de işe yaramaz — süreç öldürmek tek güvenilir yol.

`fork` varsa (Linux/Colab) o kullanılır; Windows'ta `spawn`. Havuz kurulamazsa
yumuşak bütçeye düşülür ve bu durum uyarı olarak basılır.

**Atlanan moleküller sessizce kaybolmaz.** Kimlikleri uyarı olarak basılır,
`embed_dataframe`'in dönüşünde `timeout_ids` olarak verilir ve AŞAMA 2 özet
JSON'una (`embed.timeout_ids`) yazılır. AŞAMA 2 çıktısına yeni bir satır eklendi:
`zaman asimindan atlanan`. Bu moleküller docking'e girmez — sonucu etkileyen bir
eksiltmedir, o yüzden kayda geçiyor.

Ek olarak havuz, ilk görevden önce **ısıtılıyor**: `spawn` kullanan platformlarda
işçi rdkit'i ilk görevde içe aktarıyor ve bu süre ilk molekülün zaman aşımına
yazılıp molekülü haksız yere atlıyordu (testte görüldü ve düzeltildi).

### İlerleme çubuğu çıktıyı boğuyordu

tqdm ilerlemeyi `\r` ile yeniliyor. Çıktı boruya gidince her yenileme ayrı satır
oluyor: tek bir çubuk Colab günlüğüne 100+ satır bastı. `C.tqdm_kwargs()` eklendi
— tty yoksa `mininterval=15`, `ascii=True`, sabit genişlik. Beş çağrı yerinde
(AŞAMA 1'de iki, 2, 4 ve `common`) kullanılıyor. tty varsa davranış değişmiyor.

### Nabız artık nerede beklendiğini söylüyor

Eski nabız her durumda "apt / pip / indirme uzun sürer" yazıyordu — takılma
AŞAMA 2'deyken bu **yanlış yönlendirmeydi**. Artık en son gelen çıktı satırı
gösteriliyor:

```
... 300 s sessiz, surec CALISIYOR (toplam 8.0 dk).
    Son satir: 3B konformer (ETKDGv3+MMFF94):  97%|#####| 167/172
```

### GNINA: yanlış teşhis düzeltildi

Kullanıcının **T4 GPU'su açıkken** gnina yine `libcudart.so.12: cannot open
shared object file` verdi, ve benim ipucum "GPU'suz çalıştırılamaz, T4 GPU aç"
diyordu. Bu yanlış teşhisti.

Gerçek sebep sürüm uyuşmazlığı: Colab görüntüsü artık **CUDA 13** ile geliyor
(aynı çıktıda `torch 2.14.1+cu130`), GNINA 1.3 ise CUDA 12'ye bağlı derlenmiş.
Eksik olan şey GPU değil, `libcudart.so.12`.

Yapılanlar:

* `common.missing_shared_libs()` — `ldd` ile eksik `.so`'ların **tamamını**
  listeler (salt okunur teşhis). Artık tahmin yok, liste var.
* `common.cuda12_lib_dirs()` / `cuda_env()` — pip'le kurulan `nvidia-*-cu12`
  tekerleklerinin lib klasörlerini bulur ve **yalnızca gnina alt sürecine**
  `LD_LIBRARY_PATH` olarak verir. Sürecin kendi ortamı değiştirilmez, böylece
  aynı süreçteki torch (cu130) etkilenmez.
* `00_setup.py` — eksik `.so`'lar CUDA 12'ye aitse `--install-deps` ile ilgili
  tekerlekleri kurar (`nvidia-cuda-runtime-cu12`, `nvidia-cublas-cu12`, …
  yalnızca `ldd`'nin eksik dediklerini) ve sondayı tekrarlar. Başarısız olursa
  AŞAMA 0 düşmez, AŞAMA 5 "çalışmaz" olarak raporlanır.
* `05_rescoring.py` — gnina çağrıları `env=C.cuda_env()` ile koşuyor.
* `run_cmd()` artık isteğe bağlı `env` alıyor.

**Dürüstlük notu:** bu CUDA düzeltmesi burada GERÇEK bir GPU makinesinde
sınanamadı (yerelde ne `ldd` ne CUDA var). Yardımcıların çökmediği ve ortamı
kirletmediği doğrulandı; tekerleklerin gnina'yı gerçekten çalıştırıp
çalıştırmadığını bir sonraki Colab koşusu gösterecek. `ldd` çıktısı eksik
kütüphanelerin tam listesini verecek.

### Test

`test_zaman_asimi.py` — 16 denetim, hepsi geçiyor. En önemlisi: **sonsuza kadar
takılan** bir gömme işçisi (ayrı modülde, alt sürecin adıyla çözebileceği
şekilde) 4 moleküllük bir sette ikinci sıraya konuyor. Sonuç: 15.2 saniyede
bitiyor, yalnızca takılan molekül `timeout_ids: ['TAKILAN']` olarak atlanıyor,
diğer 3 molekül 3B koordinatlarıyla ve hidrojenleriyle SDF'e yazılıyor. Havuzun
öldürme sonrası yenilendiği de böylece kanıtlanıyor.

`test_entegre.py` — 15 denetim. AŞAMA 2'nin kullandığı imzayla
(`prop_cols`, `timeout_s`) çağrılıp SDF özelliklerinin (MW, cLogP, TPSA,
cns_mpo4_norm, bbb_prob, mmff_energy, `_Name`) gerçekten yazıldığı doğrulanıyor —
`embed_dataframe` baştan yazıldığı için bu yol bozulmuş olabilirdi.


---

## AŞAMA 4 "docking 7/143" takılması (Colab, 2026-12-08)

### Belirti
Duman testi geçti, tam koşu AŞAMA 0–3'ü gerçek veriyle bitirdi, redocking
doğrulaması **RMSD 1.480 Å ile GEÇTİ** (protokol geçerli), 143 aday + kontrol
için PDBQT üretildi — sonra `docking 7/143` satırında kaldı ve ilerlemedi.

### Teşhis: tek bir hata değil, üst üste binen üç kusur

**1) İlerleme satırı 7 ligandda bir basılıyordu.**
`if done % max(1, len(jobs) // 20) == 0` → 143 // 20 = 7. Colab'ın **2 vCPU**'su
ile iki ligand paralel koşuyor; ligand başına ~1–4 dakikada bu, satırlar arası
**~10 dakika tam sessizlik** demek. Koşu çalışıyordu, görünmüyordu.

**2) Vina'nın ligand başına sınırı 7200 s (2 saat) idi.**
`C.run_cmd(cmd, timeout=7200)`. İki işçiden biri tek bir patolojik ligandı
2 saat boyunca tutabiliyordu; ilerleme fiilen duruyordu.

**3) Tamamlanan pozlar önbelleğe ALINMIYORDU — en pahalı kusur.**
`dock_all` çıktı dosyasının var olup olmadığına bakmıyordu. Colab oturumu
düştüğünde (12 saat sınırı, sekme kapanması, Ctrl+C) saatlerce hesap çöpe
gidiyordu ve koşu sıfırdan başlıyordu. Ligand hazırlığında önbellek vardı,
docking'de yoktu.

### Düzeltme

**Poz önbelleği / devam etme** — `pose_stamp()`: kutu + exhaustiveness +
num_modes + seed + SMILES'ın SHA-1'i `poses/<ligand>_out.stamp` dosyasına
yazılır. Aynı ayarlarla zaten dock edilmiş ligand **yeniden dock edilmez**;
kesilen koşu aynı komutla kaldığı yerden devam eder. Vina tohumu sabit
(`VINA_SEED = 42`) olduğu için bu tekrarlanabilirliği bozmaz. Ayarların
herhangi biri değişirse damga uyuşmaz ve ligand yeniden dock edilir —
eski bir koşunun pozu yeni ayarların sonucu sanılmaz.

**Sert zaman aşımı** — `config.VINA_TIMEOUT_S = 600` (duman testinde 180,
`--vina-timeout` ile değiştirilebilir). Aşan ligand öldürülür, **atlanır**,
kimliği basılır ve `logs/04_docking_summary.json` içine
`docking_cost.timeout_ids` olarak yazılır. Yarım kalan çıktı dosyası silinir,
damga yazılmaz — bir sonraki koşuda "tamamlanmış poz" sanılmaz.

**Gerçek ilerleme** — her ligand bittiğinde tek satır: sıra, kimlik, afinite
(ya da ZAMAN_ASIMI / onbellek), süre, koşan ortalama ve kalan süre tahmini.
Ayrıca `VINA_HEARTBEAT_S` (60 s) kadar sessizlik olursa hangi ligandın ne
kadardır sürdüğünü söyleyen nabız satırı.

**Baştan maliyet raporu** — `docking_cost_report()`: dönebilen bağ dağılımı,
`ROTB_SLOW_WARN` (10) üstü ligandların listesi (filtre değil, uyarı: Vina
bunlarda hem yavaş hem poz doğruluğu düşük) ve **redocking'de ÖLÇÜLEN gerçek
Vina süresinden** exhaustiveness oranıyla türetilen kaba toplam süre tahmini.
Uydurma sabit yok; redocking atlanmışsa tahmin de üretilmez. 3 saati geçerse
`--exhaustiveness 8` / `--limit N` seçenekleri uyarıyla birlikte yazdırılır.

**`--redock-only`** — sadece protokol doğrulamasını koşup durur. Docking'in
ne kadar süreceğini ölçmek için saatlerce beklemek gerekmez.

### Doğrulama (29 denetim, hepsi geçti)
`test_docking_sinir.py` — vina binary'si taklit edilir, geri kalan her şey
gerçek koddur:
* sonsuza takılan ligand sınırda öldürülüp atlanıyor, diğer 3 ligand dock
  ediliyor, damgası yazılmıyor, yarım çıktısı siliniyor
* ikinci koşuda 3 ligand önbellekten geliyor, vina yalnızca atlanan ligand
  için çağrılıyor
* exhaustiveness, grid kutusu ya da SMILES değişince önbellek geçersiz
* maliyet tahmini ölçülen redocking süresinden türüyor (128 s @ exh 32 →
  64 s/ligand @ exh 16), redocking atlanmışsa tahmin None
* nabız satırı hangi ligandın kaç saniyedir sürdüğünü basıyor

Testte **gerçek bir kusur da yakalandı**: nabız ipliğinin yoklama aralığı sabit
15 s'ydi, bu yüzden eşik ne olursa olsun ilk denetim 15 saniyeden önce
yapılmıyordu. Aralık artık eşiğin çeyreği (en az 2, en çok 15 s).

### Dürüstlük notu
Buradaki testlerde **gerçek Vina çalışmadı** — bu makinede Linux binary'si yok.
Önbellek mantığı, zaman aşımı, ilerleme ve maliyet raporu tam olarak sınandı;
Vina'nın gerçek süreleri ve `parse_vina_scores`'un gerçek Vina çıktısıyla
davranışı ilk gerçek koşuda görülecek. AŞAMA 5 (GNINA + PLIP) hâlâ hiç
koşmadı; GNINA'nın CUDA 12 düzeltmesi de sınanmadı.


---

## 2026-12-08 — Web arayüzü (`app/`)

Colab hücresine kod yapıştırmak yerine bir sayfa açıp tuşa basmak için
Gradio tabanlı bir arayüz eklendi. **Pipeline'da hiçbir değişiklik yok:**
arayüz `src/run_all.py`'yi alt süreç olarak koşar ve `results/` altındaki
dosyaları okur. Aynı komutlar, aynı dosyalar, aynı tohumlar.

**Yeni dosyalar**

| Dosya | Görevi |
|---|---|
| `app/is_yoneticisi.py` | alt süreci başlatır/durdurur, çıktısını ayrıştırır |
| `app/sonuclar.py` | `results/`, `logs/`, `figures/`, `docking/` okuma katmanı |
| `app/arayuz.py` | Gradio arayüzü (5 sekme) |
| `app/requirements.txt`, `app/Dockerfile` | kalıcı sunucuya alma |
| `ARAYUZ_BASLAT.py` | Colab tek hücre: zip'i al, gradio'yu kur, sunucuyu başlat |
| `ARAYUZ.md` | kullanım ve yayına alma kılavuzu |

**Tasarım kararları**

* **Durum sunucu tarafında tutulur**, tarayıcı oturumunda değil. Sayfa
  kapansa, yenilense ya da başka bir cihazdan bağlanılsa da koşu devam eder
  ve aynı durum görülür. 4 saatlik bir docking koşusunda bu şart.
* **Aynı anda tek koşu.** Docking zaten 2 çekirdeği doldurur; ikinci bir koşu
  ikisini de yavaşlatır ve aynı dosyalara yazar.
* **İlerleme uydurulmaz.** Yüzde yalnızca pipeline'ın kendi bastığı
  `n/toplam` satırlarından okunur; o satır yoksa "bu adım için sayısal
  ilerleme bildirilmiyor" yazar.
* **DURDUR süreç ağacını öldürür** (POSIX'te süreç grubu, Windows'ta
  `taskkill /T`). Yalnızca `run_all.py`'yi öldürmek Vina'yı hayatta bırakıp
  çekirdekleri meşgul etmeye devam ederdi.
* **Protokol doğrulaması Sonuçlar sekmesinin en üstünde.** Redocking RMSD'si
  geçmeden hiçbir skor yorumlanmamalı; en görünür yerde durması gerekiyor.
  Atlanmışsa (`--skip-redock`) bu da açıkça yazılır.
* **Hiçbir eksiklik gizlenmez.** GNINA koşmadıysa aşama durumunda
  "GNINA YOK" yazar; tablo kırpıldıysa kaç kolonun gizlendiği söylenir;
  üretilmemiş dosya için "henüz üretilmedi" denir, boş tablo gösterilmez.

**Testte yakalanan üç kusur (hepsi düzeltildi)**

1. **Türkçe karakterler bozuluyordu.** Alt sürecin çıktısı yerel kod
   sayfasıyla (Windows'ta cp1252) çözülüyordu; pipeline UTF-8 yazdığı için
   `—` karakteri `â€` olarak görünüyordu. Borunun iki ucu da UTF-8'e
   sabitlendi (`encoding="utf-8"` + `PYTHONIOENCODING`).

---

## Colab'a bağımlılık kaldırıldı: yerel koşum + GNINA'sız mod + statik yayın (2026-12-08)

**Neden.** Projeyi halka açık bir Colab servisi yapma planı iki duvara
çarpıyordu. Birincisi kural: Colab SSS'i "etkileşimli hesaplamayla ilgisi
olmayan web servisi sunmayı" ve "defter arayüzünü atlayıp esas olarak bir web
arayüzü üzerinden etkileşime girmeyi" açıkça yasaklıyor — kurguladığımız
paylaşımlı `gradio.live` bağlantısı tam olarak buydu. İkincisi fizik: tek bir
Colab VM'i aynı anda bir iş koşar, tam koşum 2–4 saat sürer, oturum 12 saatte
ve 90 dakika boştalıkta kapanır. Gerçekçi tavan günde ~3 koşu, aynı anda 1
kişi.

Çözüm bu taramanın **sonlu** olması: bir kez düzgün koştur, sonucu statik
yayınla. Bu sürümde proje o biçime getirildi.

**1) Platform tespiti ve yerel kök (`config.py`)**

`PROJECT_ROOT` sabit olarak `/content/drive/MyDrive/...` idi; yerel bir koşum
var olmayan bir Drive yoluna yazmaya çalışıp çöküyordu. Artık `GBM_ROOT`
verilmemişse Colab'da Drive, başka her yerde ev dizini kullanılıyor.

Vina varlık adı da `linux_x86_64` olarak sabit yazılıydı — macOS'ta yanlış
binary iniyordu. Artık platforma göre seçiliyor. **Windows'ta açık hata
veriliyor**, çünkü iki gerçek engel var: AutoDock Vina bu sürüm için Windows
varlığı yayınlamıyor, ve ligand başına sert zaman aşımı `fork` gerektirdiği
için Windows'ta çalışmıyor (`common.py` bunu zaten "bu platformda fork yok"
diye uyarıyordu). Sessizce yanlış binary indirmek yerine WSL2'ye
yönlendiriliyor.

**2) GNINA'sız mod (`--gnina-yok` / `GBM_GNINA=0`)**

GPU gereken tek aşama CNN yeniden skorlamasıdır. Bu mod açıkken:

* 1.9 GB'lık binary **indirilmez**,
* AŞAMA 5 **atlanmaz** — PLIP etkileşim analizi salt CPU'dur ve koşar.
  GPU'suz bir makinede o aşamanın en değerli çıktısı zaten budur,
* AŞAMA 6 konsensüsü mevcut bileşenlerle kurar (bu davranış zaten vardı),
* AŞAMA 7 yayınlanan sayfaya eksikliği **sebebiyle birlikte** yazar.

Eksiklik raporundaki bir yanlış da düzeltildi: GPU yokken "docking çok yavaş
olur" yazıyordu. Vina **salt CPU'dur**; GPU'nun docking hızıyla ilgisi yok. Bu
cümle "GPU yok, demek ki AŞAMA 4 koşmaz" diye yanlış bir beklenti yaratıyordu.

**3) AŞAMA 7 — statik yayın (`src/07_yayinla.py`, yeni)**

`site/index.html` (tek dosya, sunucu gerekmez, arama ve kolon sıralaması
tarayıcıda), `site/veri.json` ve grafikler. GitHub Pages'e konulduğunda trafik
sınırı yoktur çünkü sunucuda hesaplama yapılmaz. Rapor koşumun **gerçekten**
ne yaptığını yazar: CNN skorlaması koşmadıysa sebebiyle birlikte söyler,
redocking RMSD'sini künyeye koyar, "hesaplamalı tahmindir, deneysel doğrulama
yoktur" ve ChEMBL CC BY-SA 3.0 atfını basar.

**4) Arayüz dosya sızıntısı kapatıldı (`app/arayuz.py`)**

`allowed_paths=[config.PROJECT_ROOT]` idi: Gradio'nun dosya ucu bu yolun
altındaki **her** dosyayı sunduğu için, bağlantıya giren biri proje
klasörünün tamamını — `app/arayuz.py` dahil, yani o dosyadaki açık metin
şifreyi — indirebiliyordu. Artık yalnızca `results/`, `figures/` ve `site/`
açık.

**5) `yerel_kur.sh` + `WSL_KURULUM.md` (yeni)**

Tek komutla sistem paketleri, `.venv`, kurulum doğrulaması ve GNINA'sız tam
koşum. Rehberde bu makineye özel süre tahminleri var (i7-5500U, 2 çekirdek:
AŞAMA 4 için 3–6 saat) ve projenin `/mnt/c/...` altında **tutulmaması**
gerektiği — WSL üzerinden Windows dosya sistemine erişim yavaştır ve AŞAMA 4
binlerce küçük dosya yazar.

**Testte yakalanan hata**

Colab tespiti `Path("/content").is_dir()` idi. Windows'ta `/content`
**geçerli** bir yoldur ve geçerli sürücünün köküne çözülür; test makinesinde
`C:\content` vardı ve proje kendini Colab sandı — yayınlanan raporun
künyesine yanlış platform yazıldı. Tarayıcıda sayfayı açıp "Koşum platformu:
Colab" satırını görünce fark edildi. Artık önce Colab'ın kendi imzaları
(`google.colab` modülü, `COLAB_RELEASE_TAG`) aranıyor; `/content` yalnızca
Windows dışında delil sayılıyor. Regresyon testi eklendi.

**Doğrulama**

* `test_asama7.py` — 39/39 (platform tespiti, `GBM_GNINA` çözümlemesi, AŞAMA 7
  sentetik veriyle gerçek koşum: NaN→null, `</script>` kaçırma, eksiklik
  bildirimi, hata yolları, `run_all` bayrak dağıtımı)
* Mevcut süitlerin tamamı yeniden koşuldu: `test_arayuz`, `test_giris`,
  `test_asama45`, `test_docking_sinir`, `test_zaman_asimi`, `test_entegre` —
  hepsi GEÇTİ
* `py_compile`: `src/*.py`, `app/*.py` ve üç başlatıcı — temiz
* Üretilen sayfa **gerçek tarayıcıda açıldı**: tablo çizildi, arama süzdü
  (1/4), Vina kolonuna tıklayınca sıralama çalıştı, `</script>` tuzaklı ad
  düz metin olarak göründü (sayfayı bozmadı)

**Hâlâ koşulmamış olan.** Gerçek pipeline bu makinede hiç koşmadı: Linux
binary'leri ve GPU yok. WSL2 akışı, `yerel_kur.sh` ve AŞAMA 4'ün gerçek
süresi denenmedi. AŞAMA 7 sentetik tabloyla doğrulandı, gerçek
`consensus_ranking.csv` ile değil. Süre tahminleri tahmindir, ölçüm değil.
2. **Geçerli ama boş bir özet "bozuk" sayılıyordu.** Aşama durumu kararı
   `if ozet:` ile veriliyordu; okunabilirlik ile doluluk ayrıldı.
3. **İçi boş zip indirilebiliyordu.** Aşama özetleri de "sonuç" sayıldığı
   için hiçbir tablo üretilmemiş projede paket hazırlanıyordu. Artık gerçek
   çıktı (tablo/grafik/poz) aranır.

Ayrıca 3B görüntüleyicinin SDF ayrıştırıcısı kolon kaymasına dayanıklı hale
getirildi (sabit kolon tutmazsa boşluğa göre ayırmaya düşer).

**Sınama:** 93 denetim, hepsi geçiyor — zipten çıkan kaynakla, `-I` ile.
Gerçek alt süreç başlatılır, gerçek çıktı ayrıştırılır, gerçek dosyalar
okunur; yalnızca `run_all.py` taklitle değiştirilir. Durdurmanın torun
süreci gerçekten öldürdüğü, torunun yazdığı nabız dosyasının güncellenmeyi
bırakmasıyla doğrulanır.

Arayüz ayrıca **tarayıcıda açılıp elle denendi** (gradio 6.33): tuşa basınca
koşu başlıyor, canlı günlük ve doğrulama tablosu doluyor, protokol kartı
RMSD'yi gösteriyor, 3B görüntüleyici pozu ve cebi çiziyor, ligand değiştirme
ve yüzey görünümü çalışıyor, zip indiriliyor.

### Dürüstlük notu
Arayüzün iş katmanı tam sınandı ama **arkasındaki gerçek pipeline bu makinede
koşmadı**: Vina/GNINA Linux binary'leri yok. Yani arayüzün *gerçek* bir koşuyu
nasıl gösterdiği (özellikle saatler süren AŞAMA 4'ün ilerleme satırları) ilk
tam Colab koşusunda görülecek. AŞAMA 5 (GNINA) hâlâ hiç koşmadı.

---

## Giriş bilgileri sabitlendi (2026-12-08)

Kullanıcı adı ve şifre artık rastgele üretilmiyor; kullanıcının verdiği iki
cümle `app/arayuz.py` içinde `KULLANICI` ve `SIFRE` sabitlerinde duruyor.
`ARAYUZ_BASLAT.py` kopyasını tutmuyor, oradan okuyor — iki dosya birbirinden
ayrılmasın diye.

### Metinlerdeki görünmez tuzaklar
Kullanıcı adında "neurolinkimde" ile "yapılacak" arasında **çift boşluk**,
şifrenin **sonunda bir boşluk** var. İkisi de ekranda görünmüyor; harfi
harfine yazılmasını beklemek, bağlantıyı paylaşılan herkes için sessiz bir
giriş hatası demekti. Çözüm: metinler kullanıcının yazdığı gibi saklanıyor
ama karşılaştırma `_sadelestir()` ile yapılıyor — ardışık boşluklar tek
boşluğa iner, baş/son boşluk atılır, `casefold()` ile büyük/küçük harf farkı
önemsenmez. Bunun için gradio'ya düz bir `(kullanici, sifre)` demeti değil,
`kimlik_fonksiyonu()` üreten bir doğrulama fonksiyonu veriliyor
(`auth=Callable[[str, str], bool]`, gradio'nun desteklediği bir biçim).

### Yakalanan kusur: compare_digest ASCII istiyor
İlk yazımda `secrets.compare_digest()` doğrudan `str` ile çağrılıyordu.
Belgelerde yazdığı gibi bu fonksiyon `str` verildiğinde **yalnızca ASCII**
kabul eder; "ı", "ü", "ş" içeren bu iki metinle her giriş denemesi
`TypeError` ile çökecekti. İki taraf da `encode("utf-8")` ile bayta
çevrilerek düzeltildi; test bunu ayrıca denetliyor.

### Giriş sayfası
`launch(auth_message=...)` ile giriş sayfasına "bunlar birer cümledir,
kopyalayıp yapıştır, fazla boşluk ve harf büyüklüğü önemsiz" notu eklendi.
Not **bilgilerin kendisini içermiyor**; test bunu da denetliyor (yoksa şifre
giriş sayfasında yazıyor olurdu).

### Sınama
41 yeni denetim (`test_giris.py`), hepsi geçiyor: sabitlerin harfi harfine
doğruluğu (çift boşluk ve son boşluk dahil), toleranslı girişlerin kabulü,
yanlış/eksik/parçalı/yer değiştirmiş girişlerin reddi, ASCII dışı girdinin
çökertmemesi, notun sızdırmaması, başlatıcının kopya tutmaması.

Ayrıca **tarayıcıda elle denendi**: yanlış şifre "Yanlış kimlik bilgileri"
ile reddedildi; kullanıcı adı tek boşlukla ve tümü küçük harfle, şifre
sondaki boşluk olmadan yazıldığında giriş başarılı oldu ve arayüz açıldı.

### Not
Bilgiler kaynak kodda yazılı olduğu için zip'i alan herkes şifreyi görebilir.
Tanımadığı kişilere açılacak bir bağlantı için `--sifre <yeni_sifre>`
bayrağı var.

---

## AŞAMA 5 hiç koşamıyordu: kök neden bulundu (2026-12-08)

### Teşhis
GNINA 1.3'ün yayınlanmış `gnina` varlığı CUDA kütüphanelerine **dinamik**
bağlı. Bağımlılıklarından biri `libnvToolsExt.so.1` ve bu kütüphane
**CUDA 12.9'da kaldırıldı** (upstream: gnina/gnina#326; aynı sınıftan
#303). Colab görüntüsü bundan yeni bir CUDA ile geliyor, dolayısıyla binary
dinamik bağlayıcı aşamasında ölüyordu — çalıştırılamıyordu bile.

Projedeki onarım yolu bunu kapatamazdı, çünkü iki ayrı eksiği vardı:

1. **`libnvToolsExt` tekerlek haritasında hiç yoktu.** `CUDA12_TEKERLEK`
   sözlüğünde karşılığı olmadığı için `cuda12_tamamla()` "kurulacak bir şey
   yok" deyip geçiyordu. Eksik kütüphanenin adı ekrana basılıyor ama hiçbir
   şey yapılmıyordu.
2. **Kurulum doğrulanmıyordu.** Kod yalnızca `pip install` başarılı mı diye
   bakıyordu. Oysa tekerlek kurulup istenen soname'i sağlamayabilir —
   `nvidia-cudnn-cu12`'nin güncel sürümü `libcudnn.so.9` taşır,
   `libcudnn.so.8` değil. Ayrıca soname'deki sürüm numarası
   (`so.split(".so")[0]`) tamamen atılıyordu, yani `libcudart.so.11.0`
   isteyen bir binary'ye hep cu12 tekerleği öneriliyordu.

Yani: `libnvToolsExt.so.1`'i **hiçbir pip tekerleği sağlamıyor**. O binary
ile Colab'da AŞAMA 5'in çalışması mümkün değildi.

### Düzeltme 1 (asıl): statik yapıya geçiş
GNINA **v1.3.3** tek bir binary yayınlıyor: `gnina.cuda12.8.static`. Statik
olduğu için CUDA kütüphaneleri binary'nin içinde — dinamik bağlayıcı sorunu
tümden ortadan kalkıyor.

```python
GNINA_VERSION = "1.3.3"
GNINA_ASSET   = "gnina.cuda12.8.static"
```

Varlık adı sürümden ayrı tutuldu, çünkü ikisi birlikte değişmiyor
(1.3 → `gnina`, 1.3.2 → `gnina.1.3.2`, 1.3.3 → statik). `--gnina-version` /
`--gnina-asset` bayraklarıyla yedeklere geçilebiliyor; **otomatik geçiş
yok**, çünkü her deneme 1.3–1.9 GB indirme demek ve bunu kullanıcı seçmeli.
`BINARY_MIN_BYTES["gnina"]` 1.5 GB'a çıkarıldı (gerçek boyut ~1.91 GB).

### Düzeltme 2: onarım yolu artık doğruyu söylüyor
* Haritaya `libnvToolsExt`, `libcupti`, `libnccl` eklendi.
* Tekerlek adı artık soname'deki sürümden türüyor: `libcudart.so.11.0` →
  `nvidia-cuda-runtime-cu11`. Soname major'unun CUDA major'u **olmadığı**
  kütüphaneler ayrı tutuldu (`libcudnn.so.8` cudnn 8'dir, CUDA 8 değil;
  `libnvToolsExt.so.1`'deki 1 hiçbir şeyin sürümü değil).
* cudnn'de tekerlek adı değil **sürüm** seçiliyor: `libcudnn.so.8` →
  `nvidia-cudnn-cu12==8.9.7.29`.
* Kurulumdan sonra sonameler **diskte gerçekten aranıyor**
  (`common.saglanan_sonames()`); hangisinin hâlâ sağlanmadığı ad ad
  yazılıyor. "Kuruldu ama yine çalışmıyor" sessizliği bitti.
* `cuda12_lib_dirs()` artık `importlib.util.find_spec("nvidia")` ve
  `sysconfig` yollarına da bakıyor — Colab pip'i `dist-packages`'a kuruyor
  ve `site.getsitepackages()` bunu her zaman listelemiyordu; o durumda
  `LD_LIBRARY_PATH` boş kalıyordu.

### Düzeltme 3 (sessiz veri bozulması): skorlar yanlış liganda yazılabiliyordu
`gnina_rescore()` skorları çıktı SDF'inden **sırayla** ligandlara atıyordu.
gnina girdideki 50 pozdan 49'unu döndürdüğünde, atlanan pozdan sonraki her
skor bir sonraki liganda yazılıyordu. Yanlış moleküle yazılmış bir CNN
skoru AŞAMA 6 konsensusuna girer ve hiçbir yerde fark edilmezdi. Girdi
tarafında bu koruma zaten vardı (`n_written` denetimi), **çıktı tarafında
yoktu.** Artık uzunluk tutmuyorsa önce stdout'a dönülüyor, o da tutmuyorsa
duruluyor — eksik skor, yanlış skordan iyidir.

### Düzeltme 4: başlatılamayan binary iki kez denenmiyor
İlk gnina denemesi dinamik bağlayıcı hatasıyla düştüğünde kod aynı bozuk
binary'yi ikinci bir komut varyantıyla tekrar koşuyordu — aynı hata, iki kat
bekleme. Artık `while loading shared libraries` görülürse hemen durulup
teşhis basılıyor.

### AŞAMA 4 hakkında
Bu turda AŞAMA 4 yeniden denetlendi; **yeni bir tıkayıcı kusur bulunmadı.**
"docking 7/143" takılmasının üç nedeni (seyrek ilerleme satırı, 2 saatlik
ligand sınırı, poz önbelleğinin olmayışı) bir önceki turda düzeltilmişti ve
29 denetimle sınanmış durumda. Kalan risk kusur değil, **duvar saati**:
143 ligand × 2 işçi, Colab oturum sınırına yaklaşabilir. Poz önbelleği
sayesinde kesilen koşu aynı komutla kaldığı yerden devam ediyor.

### Sınama
41 yeni denetim (`test_asama45.py`), hepsi geçiyor: soname→tekerlek
eşlemesi (sürüm farkları dahil), "pip geçti ama soname gelmedi" durumunun
raporlanması, `saglanan_sonames()`'in diskten gerçekten okuması, eksik
skorun sessizce kaydırılmaması, bağlayıcı hatasında tek denemeyle durulması.

Mevcut takımlar da geçiyor: docking sınırı 29, arayüz 93, giriş 41,
başlatıcı 16, zaman aşımı ve entegrasyon testleri.

### Dürüstlük notu
Statik binary **bu makinede koşturulamadı** — Linux x86-64 ve GPU gerekiyor.
Teşhis upstream'in kendi kayıtlarına ve koddaki eksiklere dayanıyor; statik
yapının Colab'da gerçekten çalıştığı ilk koşuda görülecek. İndirme ~1.9 GB,
yani öncekinden ~600 MB daha büyük.

---

## Tam gözden geçirme turu (2026-12-09) — 22 kusur

Bu tur yeni bir özellik eklemedi; **tüm kod baştan sona okundu** (~7000 satır:
`src/*.py`, `app/*.py`, üç başlatıcı) ve bulunan kusurlar düzeltildi. En ağır
grup AŞAMA 7'deydi: yayınlanan raporun künyesi **koşumu yanlış anlatıyordu.**

### 🔴 AŞAMA 7: künye hiç var olmayan JSON anahtarlarını okuyordu

`07_yayinla.py` içindeki `koken_bilgisi()`, aşama özetlerinden dört bilgiyi
**hiçbir aşamanın yazmadığı** anahtar adlarıyla istiyordu:

| Okunan (yanlış) | Gerçekte yazılan |
|---|---|
| `s4["redock_rmsd"]`, `s4["redock_passed"]` | `s4["redock_validation"]["rmsd_top_pose"]`, `…["passed"]` |
| `s1["n_chembl"]`, `s1["n_cmnpd"]` | `s1["chembl"]["n_molecules"]`, `s1["cmnpd"]["n_molecules"]` |
| `s3["n_scored"]`, `s3["n_selected"]` | `s3["n_candidates_scored"]`, `s3["n_selected_for_docking"]` |
| tablo kolonu `name` | `source_name` |

Sonuç: protokol doğrulamasını **1.48 Å ile geçmiş** bir koşum, yayınlanan
sayfada *"Protokol doğrulaması bu koşumda kayıtlı değil"* diye çıkıyordu —
yani dosyanın kendi açıklamasında yasakladığı şey: bilimsel bir koşumu
olduğundan zayıf (ya da tersi durumda olduğundan güçlü) göstermek. Eğitim
verisi, taranan molekül sayısı ve molekül adları da boş kalıyordu.

**Testin kusuru gizlemesi.** Bu hata *sınanmış* görünüyordu. `test_asama7.py`
fikstürü özet JSON'larını **kodun okuduğu uydurma anahtarlarla** yazıyordu;
yani test, hatayı hatayla doğruluyordu. Fikstür artık aşamaların gerçekten
yazdığı şemayı kullanıyor (`C.write_summary` çıktısıyla birebir), ve
`main()` künyedeki kritik alanlar boş kalırsa konsola `[DENETIM]` satırı
basıyor — bir daha sessizce boş yayınlanmasın.

Aynı dosyada düzeltilen diğerleri: `_temiz()` `numpy` tiplerini (`np.int64`
bir `int` **değil**) ve sonsuz/NaN değerleri doğru çeviriyor; başlık,
alt başlık, tarih ve yöntem maddeleri artık HTML'e kaçırılarak gömülüyor
(daha önce yalnızca tablo kaçırılıyordu); arama kutusu `source_name` ile
çalışıyor; yöntem metni RF yedeğine düşülmüşse *"Bu bir D-MPNN DEĞİL"*
diyor, redocking atlandıysa `--skip-redock` ile atlandığını yazıyor,
konsensusun hangi bileşenlerden kurulduğunu listeliyor.

### 🟠 Arayüz AŞAMA 7'yi hiç başlatmıyordu

Aşama 7 `run_all.py`'ye, `ASAMA_ADLARI`'na ve sonuç sekmesine eklenmişti ama
**butonlara eklenmemişti.** `tus_tam`, `tus_duman` ve `tus_devam` listeleri
`[0…6]` diye sabit yazılıydı: arayüzden "TÜM TARAMAYI BAŞLAT" diyen biri
projenin asıl teslimi olan `site/` klasörünü **hiç üretmiyordu**.
`devam_asamasi()` de `range(1, 7)` kullanıyordu, yani her şey bittiğinde 7'ye
hiç ulaşmayıp 6'yı (konsensusu) sonsuza kadar tekrarlıyordu. Beş yer de artık
tek kaynaktan (`IY.ASAMA_ADLARI` / `SON.ASAMA_OZET`) türetiliyor:

* `app/arayuz.py` — `TUM_ASAMALAR`, buton etiketi, NASIL tablosu, sınırlar
* `app/is_yoneticisi.py` — `devam_asamasi()`
* `app/sonuclar.py` — "Tamamlanan aşama: n / 7" böleni, AŞAMA 7 bulgu satırı
* `app/sonuclar.py` — `paket_yap()` indirme zip'ine `site/` **girmiyordu**

### 🟠 Bayat çıktı yeniden kullanılıyordu (PLIP)

`run_plip()` çıktı klasörünü temizlemeden koşuyordu: PLIP çökerse klasörde
kalan **önceki ligandın XML'i** okunup o liganda ait sanılıyordu. Aynı kusur
gnina parçalarında bir önceki turda düzeltilmişti, PLIP'te kalmış. Artık
koşumdan önce eski `*.xml` siliniyor; silinemezse uyarı basılıyor.

### 🟠 Kısaltılmış dosya adları çakışabiliyordu

AŞAMA 5 kompleks/PLIP dosyalarını ligand kimliğinin ilk 60 karakterinden
üretiyordu — uzun ve ortak önekli iki kimlik **aynı dosyaya** yazar. AŞAMA 4
bunu zaten sha1 özetiyle çözmüştü; mantık `common.guvenli_ad()` içine alınıp
iki aşama da aynı işlevi kullanıyor.

### 🔴 PDB atom adı üretimi (benim ilk düzeltmem yanlıştı)

Dört karaktere sığmayan atom sayaçları için taban-36 kodlamaya geçmiştim;
`_b36(108, 2)` → `"30"` olduğundan `"CL30"` adı, ondalık 30. atomun adıyla
**çakışıyordu** — aynı rezidüde iki özdeş atom adı, PDB okuyucuları için
sessiz bozulma. Yeni testin "hepsi tekil mi" döngüsü bunu yakaladı
(150 sayaç, 17 çakışma). Taşma eki artık **harfle başlamak zorunda**, yani
ondalık yolla üretilen adlarla kesişmesi imkânsız; kapasite aşılırsa
(1 harfli element 33 695, 2 harfli 935 atom) sessizce yanlış ad üretmek
yerine `ValueError` atılıyor.

### 🟠 `tests/README.md` koktaki README'yi eziyordu

Regresyon testleri artık teslimin içinde (`tests/`, aşağıda). Zip'e eklenince
ortaya çıktı: `ARAYUZ_BASLAT.py` zip üyelerini **yalnızca dosya adına** bakarak
yönlendiriyordu, dolayısıyla `tests/README.md` → `README.md`, yani projenin
ana dokümanının üzerine yazılıyordu. Yönlendirme artık klasöre de bakıyor
(`ALT_KLASORLER`), `tests/` kendi klasörüne açılıyor ve `tests/` içindeki bir
dosya `src/` ya da kökteki bir dosyayı ezemiyor. Altı yeni denetimle sınandı.

### Geri kalanlar (kısa)

* `_kacir()` ile HTML kaçırma tek yerden yapılıyor (dört ayrı yerde elle
  yazılmış kaçırma vardı, ikisi eksikti)
* `test_arayuz.py` taklit `run_all.py`'yi **testin yanına** kopyalıyordu;
  proje ağacına dosya yazan bir test, kendi kaynağını kirletir. Artık geçici
  kökün içine yazıyor.
* Sabit sayı yazılmış test beklentileri (`"7 satır"`, `"/10 dosya"`) kaynağa
  bağlandı — bir aşama eklemek testi kırmasın.

### Sınama

```bash
python tests/hepsini_kostur.py
```

**320 tekil denetim, 8 süit, hepsi geçti** (önceki tur 251'di). Dağılım:
`test_arayuz` 102, `test_asama7` 74, `test_giris` 51, `test_asama45` 41,
`test_docking_sinir` 29, `test_baslatici` 23, `test_zaman_asimi` ve
`test_entegre` (sayaçsız, ikisi de GEÇTİ). Doğrulama **zip'ten çıkan temiz
kopya üzerinde** yapıldı: `Expand-Archive` → `py_compile` 28 dosya temiz →
`hepsini_kostur.py` 320/320.

Bu turda eklenen testler yalnızca düzeltmeleri değil, **kusurun kendisini**
hedefliyor: künye alanlarının gerçek şemadan okunduğu, atom adlarının her
sayaç için tekil kaldığı, PLIP başarısızken bayat XML dönmediği, `site/`
klasörünün indirme paketine girdiği, `devam_asamasi()`'nin 7'ye ulaştığı,
`tests/README.md`'nin kökü ezmediği.

### Sınamada görülen kararsızlık (gizlemiyorum)

Doğrulama koşularından **birinde** `test_arayuz.py` 93/102 verdi; peşinden
gelen 12 koşuda (6'sı taze zip açılımında) tekrarlanmadı, hepsi 102/102.
Düşen dokuz denetim tek bir beklemenin arkasındaydı: süit gerçek bir alt
süreç başlatıp bitmesini bekliyor, makine o anda çok yüklüyse bekleme zaman
aşımına uğruyor ve ondan sonraki her denetim anlamsız hale geliyor. Aynı
koşuda `test_giris.py` 9.5 s yerine 25.7 s sürmüştü — makine gerçekten
tıkanmış.

Kök nedeni **kanıtlayamadım**, çünkü o koşunun tam çıktısını saklamamıştım.
Yapılan: beklemeler 60–120 s'ye çıkarıldı; zaman aşımı artık alt sürecin
çıkış kodunu ve son 15 günlük satırını basıyor ve "bu bölümdeki denetimler
anlamsız" diye uyarıyor; `hepsini_kostur.py` her süitin tam çıktısını
`tests/_son_kosu/<süit>.log`'a yazıyor. Yani bir daha olursa belirtiyi değil
sebebi okuyacağız. Bu kararsızlığın ürün kodunu etkilediğine dair bir
bulgu yok — ama "yok" demek için de kanıtım yok.

### `tests/` artık teslimde

12 dosya (`tests/README.md` hangi testin ne sınadığını ve argümanlarını
yazıyor) ve hepsini tek komutla koşturan `hepsini_kostur.py`. Testler boru
hattını **koşturmaz** — Vina/GNINA/ChEMBL gerektirmez, her biri kendi geçici
klasörünü kurar ve projeye yazmaz.

### Dürüstlük notu

Bu tur **statik analiz ve birim/entegrasyon sınamasıdır.** Düzeltmelerin
tamamı bu makinede koşan testlerle doğrulandı, ama:

* Gerçek boru hattı bu makinede **hâlâ hiç koşmadı** — Linux Vina/GNINA
  ikilileri yok, GPU (GTX 850M, Maxwell) gnina tarafından desteklenmiyor.
* AŞAMA 7 künyesi **sentetik özet JSON'larıyla** doğrulandı; gerçek bir
  `consensus_ranking.csv` ve gerçek bir koşumun özetleriyle değil.
* WSL2 akışı ve `yerel_kur.sh` gerçek WSL2'de denenmedi.
* Süre tahminleri tahmindir.

Yani: "künye artık doğru anahtarları okuyor" sınanmış bir gerçek; "yayınlanan
rapor gerçek koşumu doğru anlatıyor" ilk gerçek koşumda görülecek.

---

## İki katmanlı yayın: statik sonuç + "kendi molekülünü dene" (2026-12-09)

Hedef şu modeldi: **tek link, sıfır sunucu.** Ziyaretçinin çoğu sonuca bakmaya
gelir ve hesaplama beklemeden alır; gerçekten koşturmak isteyen azınlık kendi
Google Colab kotasıyla koşar. Yayınlayan tarafta hiçbir koşulda sunucu, kuyruk
ya da fatura olmaz.

### 1. Şerit (`src/07_yayinla.py`)

Sayfanın en üstüne, `<h1>`'in **üstüne** ince bir şerit eklendi: tek satır
metin + "Colab'da aç" butonu. Ölçülen yükseklik 65 px — künye ve tablo
eskisiyle aynı yerde kalıyor, yani sonuca gelen ziyaretçi bir şey kaybetmiyor.

Bağlantı biçimi `colab.research.google.com/github/<depo>/blob/<dal>/<notebook>`
olduğu için bir GitHub deposu gerekiyor. Depo adı sırayla çözülüyor:
`--colab-depo` → `GBM_COLAB_DEPO` → proje kökündeki `git remote origin`.
Ortam değişkeni yolu önemli: `run_all.py` ve arayüz AŞAMA 7'ye bayrak
geçirmiyor, o yüzden bir kez ayarlanınca her koşumda şerit çıkıyor.

**Çözülemezse şerit sayfaya EKLENMİYOR.** Ölü bir buton, butonsuz bir
sayfadan kötüdür. Konsol `[DENETIM] Colab seridi : EKLENMEDI` basıyor ve
komutu yazıyor; arayüzün "Genel durum" bölümü de aynı şeyi söylüyor, çünkü
bu kusur ancak sayfa yayınlandıktan sonra fark edilecek türden.

İki küçük ama bilinçli karar:

* **Colab'ın kendi rozet görseli (`colab-badge.svg`) kullanılmadı.** O görsel
  her ziyaretçide Google'a bir istek demek: hem dış bağımlılık hem de
  ziyaretçinin IP'sinin üçüncü tarafa gitmesi. Buton CSS ile çizildi; sayfa
  hâlâ tek dosya ve tamamen çevrimdışı açılıyor.
* **Depo adı bir URL'nin yol kısmına giriyor**, bu yüzden düzen denetimi aynı
  zamanda güvenlik denetimi: `kullanici/depo?x=1`, `kullanici/../gizli`,
  tırnak içeren ya da boşluklu girdiler reddediliyor. Dal ve notebook yolu
  için de aynısı (`..` ve `.ipynb` olmayan yol kabul edilmiyor).

### 2. Ziyaretçi defteri (`notebooks/KENDI_MOLEKULUNU_DENE.ipynb`)

16 hücre. Aynı depoyu klonlar, aynı aşamaları koşar; tek fark ligand
kütüphanesinin ziyaretçinin SMILES listesi olması.

* **Drive'a bağlanmaz.** Ziyaretçinin hiçbir dosyasına erişmez; çıktı sonunda
  zip olarak iner, oturum kapanınca silinir. İzin penceresi çıkmaz.
* **En az 5 molekül ister.** Konsensüs skoru bir Z-skorudur, yani göreli bir
  ölçü; üç molekülle hesaplanan bir Z-skoru anlamsızdır. Bu bir kullanım
  kolaylığı sınırı değil, bilimsel bir sınır ve defter sebebini yazıyor.
* **Erlotinib pozitif kontrol olarak otomatik giriyor** (zaten AŞAMA 2'nin
  davranışı): ziyaretçi kendi molekülünü bilinen bir EGFR inhibitörüyle aynı
  ölçekte görüyor. Bu, "skor iyi mi" sorusunun tek dürüst cevabı.
* SMILES'ler kurulumdan **sonra RDKit ile denetleniyor**: okunamayan bir
  SMILES sessizce düşüp tabloda eksik görünmesin.
* Hızlı mod (`--smoke`) varsayılan açık ama **modeli zayıflattığı yazıyor**;
  üretilen sayfanın künyesi de exhaustiveness 4'ü zaten gösteriyor.
* Süre tahminleri **tahmin olarak** etiketli (~15–30 dk hızlı, ~45–90 dk tam);
  bu makinede ölçülmedi.

Defterin klonladığı depo ile butonun gösterdiği depo **ayrı kalmamalı**: biri
güncellenip diğeri unutulursa buton açılır ama defter yanlış depoyu klonlar.
Bu yüzden AŞAMA 7, depo adını çözdüğünde defterdeki `DEPO = "..."` satırını da
yazıyor (satır sonundaki açıklamayı koruyarak, değişiklik yoksa dosyaya
dokunmadan) ve ne yaptığını konsola basıyor.

### 3. `YAYINLA.md`

Depo açmaktan Pages ayarına, yayın öncesi 60 saniyelik kontrol listesine ve
sık karşılaşılan altı arızaya kadar adım adım. Kontrol listesinin ikinci
maddesi künyedeki redocking satırını okumak: yayınlanan şey tablodan çok o
cümledir.

### Sınama

`test_asama7.py` 74 → **141 denetim**; toplam **390** (8 süit, hepsi geçti,
zip'ten çıkan temiz kopyada doğrulandı). Yeni denetimler kusurun kendisini
hedefliyor: geçersiz depo/dal/notebook adlarının reddi, şeridin `<h1>`'den
önce gelmesi, dış rozet görseli olmaması, depo yokken şeridin hiç
eklenmemesi, `--colab-yok`, ortam değişkeni yolu, defterin `DEPO` satırının
yazılması ve ikinci koşumda tekrar yazılmaması, defter yokken uyarı,
teslimdeki defterin bütün kod hücrelerinin ayrıştırılabilmesi.

**Tarayıcıda gerçekten açıldı** (yerel sunucu, 800×609): şerit tek satır,
buton doğru URL'ye gidiyor (`target=_blank`, `rel=noopener noreferrer`),
tablo 12 satır çiziliyor, Erlotinib kontrolü 5. sırada görünüyor.

### Yol üstünde çıkan iki kusur

**1. Kararsız testin sebebi bulundu (bu sefer log vardı).** Bir önceki turda
eklenen "her süitin tam çıktısını `tests/_son_kosu/`'ya yaz" işini bu turda
ilk kez kullandım: `test_zaman_asimi.py` bir koşumda kaldı, log sebebi
yazıyordu. Denetim şuydu: *"bütçeli koşum, bütçesiz koşumdan uzun sürmemeli."*
Ama ETKDG **rastgele**: bütçesiz koşum ilk denemede tutarsa 0.02 s sürüyor,
bütçeli koşum ise bütçesi dolana kadar deniyor (ölçülen: 0.72 s / 0.02 s).
Yani denetim, kod doğruyken başarısız olabiliyordu. Bütçenin verdiği söz
"bütçesizden hızlı olurum" değil, **"bütçeyi aşmam"** — sınanan artık bu.
Düzeltmeden sonra arka arkaya 5 koşu, hepsi geçti.

**2. Üç dokümanın kodlaması bozuldu, geri alındı.** `Get-Content -Raw` +
`Set-Content -Encoding utf8` ile sayı güncellemeye çalıştım; Windows
PowerShell 5.1 `Get-Content`'i **cp1254** ile okuduğu için `README.md`,
`DUZELTMELER.md` ve `tests/README.md` çift kodlanmış (ÅŸ, Ã¼, Ä±) hale geldi.
Ters dönüşümle (UTF-8 çöz → cp1254 kodla) üçü de onarıldı, sonra bütün
`.md/.py/.sh/.ipynb` dosyaları tarandı: başka bozulma yok, BOM yok
(`test_baslatici.py`'deki eski BOM da bu arada temizlendi). Bu turda
dokümanlara yapılan tüm değişiklikler yerinde.

### Dürüstlük notu

Yayın akışının **GitHub tarafı bu makinede denenmedi**: depo açılmadı, Pages
açılmadı, şeride gerçek Colab'dan tıklanmadı. Doğrulanan şey üretilen HTML ve
bağlantının biçimi. Defter de Colab'da **koşturulmadı** — hücrelerinin
ayrıştığı ve çağırdığı bayrakların (`--input-file`, `--top-n`, `--skip-gnina`,
`--colab-yok`) aşamalarda gerçekten var olduğu doğrulandı, ama uçtan uca bir
Colab koşumu yapılmadı. İlk gerçek koşum `YAYINLA.md`'deki 60 saniyelik
kontrol listesiyle yapılmalı.


---

## KUSUR 31 — "ÖLÇÜLMEDİ" ile "ÖLÇÜLDÜ VE TEMİZ" aynı görünüyordu (18 Aralık 2026)

**Ne bozuktu, kullanıcı ne görürdü.** Yayındaki EGFR sayfası yan hedef
(off-target) taraması için şunu yazıyordu: *"Bu, bakılmadığı anlamına GELMEZ:
tarama koştu ve sonucu temiz çıktı."* Ölçtüm: o koşumda adayların **0 / 7'si**
AChE ya da MAO-B'de ölçülmüştü. Yani cümle tam tersini söylüyordu. Araştırmacı,
hiç bakılmamış bir yan etki profiline bakıp "temiz" sanıyordu.

**Teknik sebep.** `src/capraz_hedef.py`'deki `yan_hedef_isaretle`, iki
BAĞIMSIZ koşumun sonuç tablosunu ligand kimliğinden birleştiriyor. Bir adayın
yan hedefin tablosunda bulunması için o yan hedefin kendi elemesinden geçmiş,
kendi ML sıralamasında üst dilime girmiş ve o hedefe yerleştirilmiş olması
gerekiyor — bu tesadüfe kalıyor. Tabloda bulunmayan ligand `continue` ile
atlanıyor ve **0 uyarıyla, yani temiz görünerek** tabloya giriyordu. Koddaki
`yan_hedef_bakilan` kolonu yalnızca kaç yan hedefin TABLOSUNUN bulunduğunu
sayıyordu; bu molekülün o tablolarda OLUP OLMADIĞINI değil. Kusur tam olarak
bu ikisinin karıştırılmasıydı.

**Ölçülen hali (gerçek koşum verisi):**

| ana hedef | aday | AChE'de ölçülen | MAO-B'de ölçülen | tabloda yazan uyarı |
|---|---:|---:|---:|---:|
| EGFR | 7 | 0 / 7 | 0 / 7 | 0 |
| VEGFR2 | 19 | 3 / 19 | 4 / 19 | 0 |
| c-MET | 20 | 6 / 20 | 5 / 20 | 0 |

**Ne yapıldı.** Ölçüm artık molekül başına kaydediliyor. Yeni kolonlar:
`yan_hedef_olculen` (bu ligand kaç yan hedefte gerçekten ölçüldü),
`yan_hedef_olculmeyen` (ölçülmediği hedeflerin adı) ve `yan_hedef_durum` —
dört değerden biri: `olculmedi`, `kismen_olculdu`, `olculdu_temiz`,
`olculdu_uyari`. Aşama 6 bu kolonları CSV'ye ve özet JSON'a yazıyor, kapsamı
yan hedef başına ekrana basıyor ve ölçülmeyen aday varsa uyarıyor. Aşama 7
sitede her koşumda bir **KAPSAM** cümlesi yazıyor, tabloya "Yan hedef taraması"
kolonu koyuyor ve sıfır uyarı durumunu ikiye ayırıyor: hiç ölçülmemişse
*"'temiz çıktı' DEĞİL, 'BAKILMADI' demektir"*, kısmen ölçülmüşse ölçülen sayıyı
verip kalanı için *"'temiz' değil 'bilinmiyor'"* diyor.

**Nasıl doğrulandı.** `tests/test_capraz_hedef.py`'ye davranış testleri eklendi:
yan hedefin tablosunda bulunmayan ligandın `olculmedi` olduğu, ölçülüp temiz
çıkanın `olculdu_temiz` olduğu ve ikisinin karışmadığı sınanıyor; ayrıca eski
yanlış cümlenin "hiç ölçülmedi" dalında BULUNMADIĞI denetleniyor. Beş hedefin
aşama 6'sı ve sitesi yeniden üretildi: EGFR sayfası artık "BAKILMADI", c-MET
sayfası "Ölçülebilen 7 / 21 adayın hiçbiri ... Kalan 14 aday ölçülmedi" diyor.
Süit: 18 süit, 1272 denetim, hepsi geçiyor.

**Kalan sınır (gizlenmiyor).** Bu düzeltme ölçümü DÜRÜST anlatıyor, ölçümü
genişletmiyor. Adayları yan hedeflere gerçekten yerleştirmek ayrı bir iş ve
süre maliyeti var: `DUZELTILECEKLER.md` A20 (isteğe bağlı çok hedefli ölçüm)
ve A21.


---

## A2 — FİLTRELER: HESAPLANIYOR AMA ELEMİYOR (18 Aralık 2026)

Bu bir kusur düzeltmesi değil, istenen bir gözden geçirmeydi; ama içinden bir
kusur çıktı (32) ve bir de kendi hatam (yanlış ortamda koşum). İkisi de
aşağıda.

**Ne eklendi.** `src/filtreler.py`: Ghose, Muegge, NIH uyarıları, SA skoru
(sentez zorluğu), NP skoru (doğal ürün benzerliği). Zaten olanlar (Lipinski,
Veber, QED, PAINS, Brenk) aday başına rapora ve siteye çıkarıldı. Her eşiğin
kaynağı yanında.

**Hiçbiri elemiyor, ve bu ölçüme dayanıyor.** 4268 molekülde tek tek
ölçüldü: Brenk %89.4'ü, NIH %44'ü işaretliyor. Eleme olarak bağlanması
kütüphaneyi yok ederdi ve hiçbir hata vermezdi. Geçiş oranı ölçüldü: %52.5,
yani değişmedi.

**Kusur 32 — site eleyen kapıyı yanlış yerden okuyordu.** Filtre
listesindeki `kapi` bayrağından türetiyordum; Veber'de True olduğu için EGFR
sayfası "eleyen: Veber" diyordu. EGFR'de eleyen BBB kapısıdır. Hangi kuralın
elediği koşuma bağlı olduğu için artık `kapi_adi` koşumdan okunuyor.
`tests/test_filtreler.py` bunu sabitliyor.

**Kendi hatam — yanlış ortamda koşum.** Aşama 2'yi önce Windows'ta
koşturdum; ML BBB modeli yüklenemedi ve kapı 105 yerine 139 molekül geçirdi.
WSL'de yeniden koşturuldu, sayılar özgün koşumla birebir örtüştü.

**Doğrulama.** `tests/test_filtreler.py` (72 denetim). Süitin asıl işi:
etiket kolonlarının eleme maskesine BAĞLANMADIĞINI sabitlemek. Ayrıca
Ghose'un "atom sayısı" ölçütünün hidrojen dahil sayıldığı (ağır atomla
karıştırmak kuralı gevşetir) ve hesaplanamayan değerin (-1 / None) 0 ile
karıştırılmadığı sınanıyor. Süit: 19 süit, 1344 denetim.

**Açık kalan.** ADMET'in A/M/E/T harfleri hâlâ yok; en öncelikli ikisi ayrı
madde oldu: P-gp (A22) ve hERG (A23). Veber'in sınırındaki sürüm farkı A24.


---

## A41 — DEVAM KODU SUNUCUSU (21 Aralık 2026)

**Ne yapıldı.** Colab oturumu kapanınca saatler süren taramanın çıktıları
siliniyordu. `devam_paketi.py` zip'i zaten üretiyordu ama o zip de oturumla
birlikte gidiyordu. Artık paket parça parça bir sunucuya bırakılıyor ve
kullanıcı karşılığında bir **devam kodu** alıyor; yeni bir oturumda kodu
girince paket geri inip tarama kaldığı aşamadan sürüyor.

Yazılanlar: `sunucu/src/index.js` (Cloudflare Worker),
`sunucu/semalar/001_kurulum.sql` (D1), `src/sunucu_istemci.py`,
`sunucu/README.md`, `tests/test_sunucu.py`.

**Hesap yok.** Kimlik devam kodundan ibaret: e-posta, IP, tarayıcı bilgisi
saklanmıyor. D1 şemasında molekül, SMILES ya da skor alanı yok — yalnızca
dizin bilgisi; bu test ediliyor.

### Faturayı sıfırda tutma — bu işin en önemli kısmı

Ölçülen gerçek: Worker ve D1'de ücretsiz sınır aşılınca istekler **hata
verir, fatura oluşmaz.** R2 böyle değil: **aylık kullanıma göre faturalanır**,
aşım engellenmez. Arat R2'yi açtı ve panelde **harcama uyarısı ayarını
bulamadı.** Yani faturayı durduracak tek fren bu koddur; Cloudflare tarafında
güveneceğimiz bir ayar yok.

| Fren | Değer | Ne yapar |
|---|---|---|
| `TOPLAM_TAVAN` | 8 GiB | Ücretsiz 10 GB'ın altı; dolunca yeni oturum açılmaz |
| `OTURUM_TAVANI` | 150 MB | Tek kullanıcı depoyu dolduramaz |
| `PARCA_TAVANI` | 90 MB | Worker'ın 100 MB istek sınırının altı |
| `SAKLAMA_GUN` | 7 | Her kayıt 7 gün sonra silinir |
| bildirilen boyut | — | İstemci "10 MB" deyip 100 MB yükleyemez |

Beşi de sunucu tarafında ve hiçbiri istemcinin gönderdiği değere güvenmiyor;
beşi de ayrı ayrı sınanıyor.

### Üç tasarım kararı ve sebepleri

**1. Sunucu özet (SHA-256) DOĞRULAMASI YAPMIYOR.** 90 MB'ı Worker'da
özetlemek ücretsiz plandaki 10 ms işlemci bütçesini kat kat aşar. Özet
saklanıyor ama **indiren istemci** doğruluyor; tutmazsa dosya diske
yazılmıyor. Bozulma yine yakalanıyor, yalnızca öteki uçta. Kasten yanlış
özet bildirilerek sınandı (test B14).

**2. Silmede önce R2, sonra D1.** Ters sırada R2 silme yarıda kalsaydı
dosyalar **sahipsiz** kalırdı: hiçbir kayıt onları göstermediği için bir
daha silinemez, ama **faturalanmaya devam** ederlerdi. Kaynak sırası testte
denetleniyor.

**3. İki ayrı sır.** Devam kodu (12 hane, kullanıcı elle yazıyor, okuma) ve
yazma anahtarı (32 hane, ekranda hiç görünmez, yazma + silme). Tek sır
olsaydı kodunu bir arkadaşına gönderen kullanıcı **silme yetkisini de**
vermiş olurdu. Kod alfabesi Crockford base32: `I`, `L`, `O`, `U` yok, çünkü
kullanıcı kodu elle yazıyor ve 1/I ile 0/O en sık yapılan hata.

### Nasıl doğrulandı — yerelde GERÇEKTEN koştu

`wrangler dev --local` D1'i ve R2'yi bilgisayarda taklit ediyor: hesap
gerekmiyor, fatura oluşmuyor. Gerçek bir EGFR devam paketi (4,8 MB,
159 dosya) yüklendi ve devam koduyla indirildi:

```
gonderilen: 4814987 bayt  SHA-256 054ee04234c5f11d...
geri gelen: 4814987 bayt  SHA-256 054ee04234c5f11d...
BIREBIR AYNI   |   zip saglam, uye: 160, bozuk uye: yok
```

Ardından paket yeni bir çalışma alanında açıldı ve **2-7 aşamalarından devam
edilebildiği** doğrulandı — zincirin asıl amacı kod almak değil, taramayı
sürdürebilmek. Süit: **85 denetim**, hepsi geçti.

### Kendi kodumda bulduğum iki kusur

**Kusur 39 — bir süitin 64 denetimi toplama hiç girmiyordu.**
`tests/test_hiz_kaydi.py` sonunda `"64 gecti, 0 kaldi"` yazıyordu;
`hepsini_kostur.py`'nin `RE_SAYAC` deseni tam olarak `"GECEN: n   KALAN: m"`
bekliyor. Süit GEÇTİ görünüyordu (karar dönüş koduyla veriliyor, o yüzden
hiçbir sonuç yanlış değildi) ama 64 denetim **sayılmıyordu**. Bu tuzak
DEVAM.md §2.4'te 10 Aralık'ta **yaşanmış ve yazılmıştı**; yeni süit
yazılırken yine düşülmüş. Düzeltildi ve dosyaya "bu biçimi değiştirme"
yorumu kondu. **Ders: yazılı bir tuzak, tuzak olmaktan çıkmıyor.**

**Kusur 40 — varsayılan parça boyutu fonksiyon tanımında donuyordu.**
`parcala(zip_yolu, parca_boyutu: int = PARCA_BOYUTU)` yazmıştım. Python
varsayılan değeri fonksiyon **tanımlanırken** bir kez hesaplar: `PARCA_BOYUTU`
sonradan değiştirilse bile fonksiyon eski değeri kullanmaya devam ediyordu.
Yani "yavaş bağlantıda parçayı küçülteyim" diye modül değişkenini değiştiren
biri **hiçbir şey değiştirmemiş** olurdu ve hata da almazdı. Kendi testim
yakaladı: parçayı 64 KB'a çekip 4,8 MB'lik paketin hâlâ **tek parça**
gittiğini gördüm. Değer artık çağrı anında okunuyor.

### Açık kalanlar — gizlenmiyor

* **Cloudflare'da hiç koşmadı.** `workerd` gerçek Worker motoru, ama gerçek
  D1/R2'nin gecikmesi, satır sınırları ve R2'nin faturalaması yerelde taklit
  edilmiyor. Dağıtım `wrangler login` istiyor, o da Arat'ın bilgisayarında
  yapılır (adımlar `sunucu/README.md`).
* **Gizlilik metni yazılmadı**; Arat onaylamadan yayına alınmaz (A41/8-c).
* **Arayüze bağlanmadı**; şu an yalnızca komut satırından kullanılıyor.
* **Devam kodu tahminine karşı oran sınırı yok.** Kod 60 bit, günlük
  100.000 istekle tahmin edilmesi pratikte imkânsız, ama yine de eksik.
* **Sayaç kayabilir** (R2 yazması tutup D1 güncellemesi düşerse); düzeltme
  ucu yazılmadı.
* **Cron'un ücretsiz planda koştuğu doğrulanmadı** — bu yüzden silme yalnızca
  cron'a bırakılmadı, her istekte de küçük bir temizlik turu atılıyor.

**Süit:** 27 süit, **2286 denetim**, hepsi geçiyor.

---

## KUSUR 42 — ligand defteri SIRADAN koşumda hiç üretilmiyordu (23 Aralık 2026)

**Ne bozuktu.** `results/tum_ligandlar_durum.csv` yalnızca
`python src/ligand_defteri.py` elle koşturulunca oluşuyordu. `run_all.py`
onu üretmiyor, arayüzdeki "Çalıştır" tuşu da üretmiyordu. Sonuç: sıradan
her koşumda yayınlanan sayfadaki "Her ligandın akıbeti" bölümü boş çıkıyor
ve *"Ligand defteri bu koşumda üretilmemiş"* diyordu. Cümle dürüsttü, ama
projenin **temel sözü** — "hiçbir ligand sessizce düşmez" — yayınlanan
sayfaların çoğunda yerine getirilmiyordu. Arat da 20 Aralık'taki kendi
Colab koşumunda bunu görmüştü: *"site sayfası ligand defterini üretmedi;
hangi ligand neden elendi yalnızca günlükte, sitede yok."*

**Ne yapıldı.** Defter artık AŞAMA 7'de, yoksa, kendiliğinden üretiliyor
(`defteri_gerekirse_uret`). AŞAMA 7 seçildi çünkü boru hattının tek girişi
`run_all.py` değil: arayüz, `BASLAT.py`, Colab defteri ve elle
`python src/07_yayinla.py` diyen kullanıcı aynı yoldan geçmiyor. AŞAMA 7
ise siteyi kim üretirse üretsin koşuyor; defteri oraya bağlamak beş girişten
birini değil hepsini kapatıyor. Defter bir hesap değil, önceki aşamaların
bıraktığı eserler arasındaki **küme farkı**; bu yüzden sonradan üretmek
hiçbir sayıyı değiştirmiyor.

Üç kenar koşul bilinçli:
* **Var olan deftere dokunulmuyor.** Kullanıcı onu elle, başka ayarlarla
  üretmiş olabilir; burası yalnızca boşluğu dolduruyor.
* **Üretilemezse AŞAMA 7 ÇÖKMÜYOR.** Önceki aşamaların eserleri eksikse
  (örnek: yalnızca 6 ve 7 yeniden koşturulduysa) defter üretilemez. Site
  yine yayınlanıyor, ama sayfa artık "üretilmemiş" demiyor: **sebebini**
  yazıyor.
* **Değişmez bozuksa defter yine yazılıyor, ama söyleniyor.** Silmek "defter
  yok" demekle aynı kapıya çıkardı; sessizce yayınlamak eksik bir defteri
  tam gibi gösterirdi. Üçüncü yol: yaz, ve bozuk olduğunu sayfada da yaz.

**Yol boyu bulunan ASIL kusur — bu düzeltmeyi gerçek veriyle denerken
çıktı.** Defter gerçek EGFR eserleri üzerinde ilk kez üretilince
`DEGISMEZ BOZUK: sozlukte olmayan durum: ['islenmedi']` dedi. Ölçüldü:
16 ligand kodun son `else` dalına düşüyordu ve o dalın yazdığı `islenmedi`
durumu **sözlükte yoktu**. Üç şey birden oluyordu: (a) açıklama sütununa
"Durum eşlenemedi; boru hattı beklenmedik bir yolda sonlandı." yazılıyor
— okuyana hiçbir şey anlatmıyor, (b) durduğu aşama `?` kalıyor, (c)
`dogrula()` değişmezi BOZUK ilan ediyordu. Oysa değişmez sağlamdı:
200 girdi, 200 satır. Yani kullanıcı, gerçek bir tutarsızlık olmadığı hâlde
"bu defter güvenilmez" uyarısı görüyordu. Sahte uyarı, bir süre sonra
gerçek uyarının da ciddiye alınmamasına yol açar.

Dahası, tek ad **iki ayrı durumu** birbirine karıştırıyordu. Ayrıldı:
* `aday_secildi_yerlestirilmedi` (AŞAMA 4) — ML'in **seçtiği** bir aday ama
  yerleştirme kaydı yok; AŞAMA 4 o molekül için hiç koşmamış. Kullanıcının
  en çok merak ettiği ligandlardan biri; hiç seçilmemiş bir molekülle aynı
  kefeye konamaz. Açıklaması molekülün **atılmadığını** ve aynı ligandlarla
  yeniden koşulursa yerleştirileceğini söylüyor.
* `islenmedi` (AŞAMA 3) — kütüphaneye girdi ama hakkında başka hiçbir kayıt
  yok; koşum onun sırası gelmeden sonlandı (örnek: yalnızca aşama 1-2).

İkisi de artık sözlükte, yani değişmez ihlali sayılmıyor; ama **görünmez de
olmuyor**: özet, bu durumdaki ligand sayısını uyarı olarak bildiriyor ve
"bu bir tutarsızlık değil, koşumun kapsamıdır" diye yazıyor.

**Nasıl doğrulandı.** Gerçek EGFR eserleri üzerinde AŞAMA 7 koşturuldu:
defter 200 satır üretildi, değişmez sağlam, sayfada "Her ligandın akıbeti"
bölümü doldu ve yeni durum gerçek Türkçe açıklamasıyla göründü.
Regresyon: `tests/test_defter.py` +9 denetim, `tests/test_asama7.py`
+7 denetim.

**Süit:** 28 süit, **2481 denetim**, hepsi geçiyor.

## KUSUR 44 — aşama 0'ın girdi kapısı kendi bayrağını unutmuştu (24 Aralık 2026)

**Nasıl bulundu.** Aracın **ilk gerçek uçtan uca denemesinde**. Arat siteden
bir iş bıraktı (EGFR, 10 moleküllük hazır deneme kümesi, hızlı kip) ve işçi
defterini kendi Colab'ında koşturdu. Taşıma zinciri baştan sona çalıştı —
sayfa şifreleyip yükledi, sunucu taşıdı, işçi çözüp koştu — ama iş **aşama
0'da** durdu: `00_setup.py cikis kodu 1`, *"Bilesik kutuphanesi dosyasi
bulunamadi"*.

**Ne bozuktu.** İş kuyruğundan koşan işçi molekülleri aşama 0'DAN SONRA
yazıyor (`src/is_isci.py`), ve bu bilerek böyle: RDKit'i aşama 0 kuruyor,
yani SMILES'ların gerçekten okunabildiği ancak ondan sonra bilinir.
`00_setup.py` bu ayrımı yapmak için `--girdi-gerekli` bayrağını zaten
taşıyordu; yardım metni ve A30 yorumu açıkça *"sadece kurulum yap" diye
çağıran engellenmez, çünkü orada dosya daha sonra yükleniyor* diyor. Erken
denetim bayrağa bakıyordu. Ama:

    ready = not zorunlu and bool(bin_ok.get("vina", True)) and girdi_var
    ...
    sys.exit(0 if ready else 1)

`ready` bayrağı **hiç görmüyordu** ve çıkış kodunu o belirliyordu. Yani kod
kendi yazdığı sözleşmeyi tutmuyordu. **İkinci kurban komut satırıydı:** aynı
dosyanın ekrana yazdığı `python src/00_setup.py --install-deps` komutu da
kütüphanesiz koşulduğunda 1 dönüyordu.

**Ne yapıldı.** Kusur tarifte değil, **olguyla kararın tek değişkende
birleştirilmesindeydi.** İkiye ayrıldı:

    kutuphane_bloklar = (not girdi_var) and args.girdi_gerekli
    ortam_tamam = not zorunlu and bool(bin_ok.get("vina", True))
    ready = ortam_tamam and girdi_var                       # OLGU
    bu_cagri_gecti = ortam_tamam and not kutuphane_bloklar  # KARAR
    sys.exit(0 if bu_cagri_gecti else 1)

`ready` — "aşama 1 ŞU AN koşabilir mi" — A30'un istediği gibi kütüphaneyi
saymaya devam ediyor; **değişmedi.** Çıkış kodu artık ayrı bir soruyu
yanıtlıyor. Ortak koşul tek yerde (A48). Eksiklik raporu ve ekranın son
satırları da `kutuphane_bloklar`'ı okuyor; kütüphane yokken ve bayrak
verilmemişken ekran artık "KURULUM EKSİK" demiyor, "kütüphane HENÜZ yok,
çağıran onu bu aşamadan SONRA koyacak" diyor. Özete `girdi_kutuphanesi_var`
ham olgusu yazılmaya devam ediyor: kapıyı gevşetmek, olguyu gizlemek değil.

**İlk düzeltme fazlasını yapmıştı ve onu VAR OLAN bir denetim yakaladı.**
Önce `ready` de değiştirilmişti; tam paket bunu `tests/test_asama7.py`'deki
A30 denetimiyle (*"girdi dosyasi artik 'ready' hesabina giriyor"*) düşürdü.
O denetim bir metin araması — kusur 16'nın yasakladığı biçim — ama
**haklıydı**. Denetim gevşetilmedi; düzeltme daraltıldı.

**Regresyon.** `tests/test_is_kuyrugu.py` D5 bölümü (+19) ve D6 bölümü (+9):
240 → 268. Denetimler **AST ile**, metin aramasıyla değil (kusur 16). Sebebi
ölçüldü: aşama 0 geliştirme makinesinde hiç koşmuyor (Windows'ta AutoDock
Vina yok, çıkış kodu 2) ve WSL'de de koşmuyor (`common.py` numpy'ı en başta
içe aktarıyor, orada kurulu değil). Denetimlerin kusuru gerçekten yakaladığı
ayrıca ölçüldü: düzeltmeden önceki dosyada altıdan beşi kalıyor; geçen tek
denetim "`ready` hâlâ `girdi_var`a bakıyor", çünkü **A30 zaten kusurlu
değildi.** D6, aynı kalıbın iki kardeşini de kapatıyor: bütün aşama
betiklerinin diskte olduğu, `run_all.py` ile aynı betiği verdiği ve işçinin
geçtiği on bayrağın hepsinin tanındığı denetleniyor.

**GERÇEK KOŞUMDA DOĞRULANDI.** Düzeltmeden sonraki ikinci deneme baştan sona
tamamlandı (32 dakika): devam paketi 14:21'de 0 → 646 KB çıktı — paket her
aşamadan SONRA bırakıldığı için bu tek başına "aşama 0 geçti, aşama 1 bitti"
demek — ve 1,38 MB'lık sonuç paketi geri geldi. Ayrıntı: `DEVAM.md` §2.54 ve
§2.55.

**Süit:** 31 süit, **3280 denetim**, hepsi geçiyor.

## KUSUR 45 — sunucu web sayfasi dondurunce ekrana HTML doküluyordu (24 Aralık 2026)

**Nasıl bulundu.** A40'ı kapatacak "yarıda kes ve devam et" denemesinin ilk
koşumunda. Aşama 1 düştü ve Arat'ın ekranındaki son satırlar şunlardı:
Google Analytics betikleri, `gtag('config', 'G-DGQJ9J085B')` ve `</html>`.
Kullanıcı açısından bu "program bozuldu" demektir.

**Ne bozuktu.** Aşama 1 eğitim verisini ChEMBL'den indiriyor; ChEMBL,
EBI'nin sunucusunda duruyor. EBI o sırada veri yerine **kendi web sayfasını**
döndürdü. `chembl_webresource_client` ise hata durumunda sunucunun gövdesini
**olduğu gibi** istisnanın içine koyuyor — kütüphanenin kaynağından ölçüldü:

    http_errors.py:113  raise exception_class(request.url, request.text)
    new_client.py:27    '...status {1} and msg {2}'.format(url, ..., res.text)

Yani yüz kilobaytlık bir web sayfası hata mesajı oluyor ve günlüğe dökülüyor.
Ölçülen gövde **122 843 karakter**. Kullanıcıya hiçbir şey anlatmıyor,
üstelik suçu yanlış yere atıyor: bozuk olan karşı taraftı.

**Sayfanın EBI'den geldiği ölçüldü, tahmin edilmedi.** Yazıdaki
`G-DGQJ9J085B` Analytics kimliği aranıp bulundu: **EBI'nin kendi ana
sayfasında birebir aynısı var.** Kendi sitemizde yok, CMNPD'de yok, ChEMBL'in
veri ucunda yok (o, biçim verilmezse XML döndürüyor).

**ChEMBL'in o sırada gerçekten arızalı olduğu da ölçüldü** — dolaylı olarak:
olaydan sonra üç ayrı sorgu (tek kayıt, 1000'lik sayfa, 5 kayıt) HTTP 200 ve
düzgün JSON döndürdü (1,49 MB). Yani geçici bir aksaklıktı ve geçti.

**Ne yapıldı.** `src/01_data_prep.py` içine `_chembl_hatasini_okunakli_yap`
eklendi; `fetch_chembl` çağrısı sarmalandı. Sayfa **atılmıyor, kısaltılıyor
ve adı konuyor**: 122 843 karakter → **379 karakter, tek satır**, sade
Türkçe, "molekullerinizde ya da ayarlarinizda bir yanlislik YOK" ve "birkac
dakika sonra yeniden deneyin" cümleleriyle. Teşhis için gövdenin ilk 120
karakteri mesajda kalıyor.

İki kenar koşul bilinçli:
* **`raise ... from None`.** Zincir bırakılsaydı Python aynı HTML'i bir kez
  daha basardı ("The above exception was the direct cause…") ve bütün kırpma
  boşa giderdi. Tür adı ve gövdenin başı mesajda durduğu için bilgi kaybı yok.
* **HTML olmayan hatalar etiketlenmiyor.** Her hataya "sunucu arızalı" demek
  yeni bir yalan olurdu; sade hatalar bozulmadan geçiyor, yalnızca 600
  karakteri aşarsa kırpılıyor.

**Regresyon.** Yeni süit `tests/test_chembl_hatasi.py` (**20 denetim**),
koşturucuya kaydedildi. Çağrı yerinin gerçekten sarmalandığı **AST ile**
denetleniyor, metin aramasıyla değil (kusur 16'nın dersi): `fetch_chembl`
çağrısı bir `try` gövdesinde mi, yakalayıcı yardımcıyı kullanıyor mu,
`from None` var mı. Denetimlerin kusuru yakaladığı ölçüldü: düzeltmeden
önceki dosyada **dördü birden kalıyor**.

**Süitin kendi iki kusuru koşturunca bulundu ve düzeltildi:** deneme sayfası
100 binin altında kalıyordu, ve dolgu metni sayfanın başında olduğu için
teşhis alıntısına giriyordu — sayfanın başına uzun bir başlık konarak
"gövde hiç dökülmedi mi" sorusu net sorulabilir hale getirildi.

## KUSUR 46 — sonuç ekranı üç şeyi söylemiyordu (24 Aralık 2026)

**Nasıl bulundu.** Aracın ilk gerçek uçtan uca koşumunun sonuç ekranında.
Üç şey gözle görüldü, üçü de ölçüldü; **ikisi doğru davranış çıktı**, biri
gerçek kusurdu. Ortak nokta: veri doğruydu, **söylenmiyordu.**

### a) "Ad" sütunu her satırda boştu — GERÇEK KUSUR

`src/common.py`'deki `.smi` okuyucusu `source_name`'i **her zaman boş**
bırakıyordu; sayfadan gelen ad yalnızca `source_id`'ye yazılıyordu:

    "source_id": parts[1] if len(parts) > 1 else f"SMI_{i}",
    "source_name": ""

İş kuyruğundan koşan tarama tam da bu yolu kullanıyor (işçi molekülleri
`is_kuyrugu_molekulleri.smi` olarak yazıyor), yani **sayfada molekülüne ad
veren kullanıcı o adı sonuçta hiç göremiyordu.** `.smi` biçiminde ikinci
alan, tanımı gereği molekülün adı; başka ad alanı yok. Artık aynı etiket
ikisine de yazılıyor. **Alan yoksa ad uydurulmuyor:** kimlik üretilmiş bir
sıra numarası alıyor (`SMI_0`), ad boş kalıyor — boş hücre, uydurma bir
addan dürüsttür.

Regresyon: `tests/test_girdi_okuma.py` +3 denetim. Düzeltmeden önceki
dosyada **biri kalıyor** (ötekiler eski kodda da geçiyor, çünkü "alan yoksa
ad uydurma" davranışı zaten doğruydu).

### b) Elenen moleküller bomboş satır gibi görünüyordu — YERLEŞİM

Dört molekül kapıda (ADMET/BBB) elenmişti, bu yüzden hiç yerleştirilmediler
ve değerleri yoktu. **Doğru davranış**, ve ligand defteri hepsinin akıbetini
taşıyor. Ama sonuç kartındaki önizleme sütunları `Object.keys` sırasıyla
çiziyordu ve sebebi taşıyan `durum` sütunu `ligand_id`'den **yedi sütun
uzakta** kalıyordu. Kullanıcı yatay kaydırmadan yalnızca boş satır görüyor.
Boş hücre tek başına "sonuç yok" diye okunur — **kusur 35'in ailesi, bu
projede üçüncü kez.** (Bunu ilk yanlış okuyan ben oldum.)

Sebep sütunu kimliğin yanına alındı, elenen satır `elenmis` sınıfıyla
işaretleniyor (soluk ve eğik). **Satır silinmiyor:** "hiçbir ligand sessizce
düşmez".

### c) Sıralama 1'den 3'e atlıyordu — AÇIKLANMIYORDU

Atlanan numara **pozitif kontrole** (hedefin bilinen ilacına) ait: referans
sıralamaya katılıyor ki adaylar onunla karşılaştırılabilsin, ama bir aday
olmadığı için tabloda gösterilmiyor (`src/06_consensus_ranking.py:159`,
künyeye yazılması `src/07_yayinla.py:583`). **Doğru davranış**, ama sayfa
bunu hiçbir yerde söylemiyordu; okuyan "bir molekül kayboldu" sanıyor.

Tablonun altına bir okuma notu eklendi: elenen molekülleri ve atlanan sırayı
açıklıyor, ligand defterine yönlendiriyor. **Sorun yoksa not hiç
yazılmıyor** — her koşumda çıkan bir uyarı, okunmayan bir uyarıdır.

**Regresyon (b ve c).** `tests/test_is_kuyrugu.py` D7 bölümü, +17 denetim.
Denetimi yazarken kendi kusurum çıktı: "satır silinmiyor" sorusunu bütün
dosyaya soruyordum ve başka bir fonksiyondaki arama süzgecini görüp yanlış
yere "siliniyor" diyordu — **koşturunca bulundu**, artık yalnızca
`sonucu_goster`in gövdesine bakıyor.
