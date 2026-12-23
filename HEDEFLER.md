# Hedef seçimi — pipeline artık EGFR'ye çakılı değil

Bu araç başlangıçta yalnızca **EGFR**'ye karşı koşuyordu: ChEMBL kimliği, PDB
yapısı, ko-kristal ligand, cep rezidüleri, pozitif kontrol ve kan-beyin
bariyeri elemesi `config.py` içinde sabitti. Artık hedef bir **parametre**.

```bash
python src/hedefler.py                      # gömülü katalog
python src/run_all.py --hedef vegfr2        # başka bir reseptör
python src/run_all.py --hedef CHEMBL279/4ASD   # katalogda olmayan hedef
python src/run_all.py --hedef hedefim.json  # kendi tanımın
export ONKO_HEDEF=vegfr2                     # bayrak geçilmeyen her yerde
```

Her aşama (`00`–`07`), `run_all.py` ve web arayüzü aynı bayrağı tanır.
Arayüzde hedef, **Çalıştır** sekmesinin en üstündeki seçiciden değişir.

> ### Bu katalog ne için var (A4)
> OnkoSilico **glioblastoma için çalışan bir araçtır** (README'nin AMAÇ
> bölümü). Buradaki **bütün** hedefler, beyin tümörü çalışmak isteyen bir
> araştırmacı için eklendi. `braf`, `abl1`, `cdk2`, `parp1`, `ca2` gibi
> satırların "bilinen ilaç alanı" sütununda başka hastalıklar yazması, o
> hastalıklara ilaç arandığı anlamına **gelmez**; `ache` ve `maob` ise
> yalnızca **nörolojik yan etki kontrolü** için var.
>
> Hedefin rolü (**ana hedef** / **eşlik eden (telafi) hedef** / **yan etki
> hedefi**) katalogta YAZILI DEĞİLDİR: koşumdan önce **kullanıcı seçer**.
> Hesap üç rolde de aynıdır, fark niyettedir — bu yüzden rolü kod değil
> kullanıcı söyler.
>
> Her hedefin glioblastomadaki rolü **kaynağıyla** katalogta duruyor;
> kaynaklı bir gerekçe bulunamadıysa bu da açıkça yazıyor ("yöntem örneği
> olarak duruyor"), boş hücre bırakılmaz:
> `python src/hedefler.py --ayrintili`.

---

## 1. Gömülü katalog

On dört hedef. Bu satırlardaki her alan **9 Aralık 2026'da** (c-MET ve referans ilaçlar **15 Aralık 2026'da**; son dört satır **23 Aralık 2026'da**) ChEMBL REST API
(`/target/<id>.json`) ve RCSB (`files.rcsb.org/download/<PDB>.pdb`)
üzerinden tek tek doğrulandı — hafızadan yazılmadı.

| anahtar | protein | ChEMBL | PDB | ko-kristal ligand | referans ilaç | kapı | not |
|---|---|---|---|---|---|---|---|
| `egfr` **(varsayılan)** | EGFR kinaz alanı | CHEMBL203 | 1M17 | `AQ4` (Erlotinib) | **Erlotinib** (CHEMBL553) | BBB | literatür cep rezidüleri + GBM deney notu |
| `vegfr2` | VEGFR2 (KDR) | CHEMBL279 | 4ASD | `BAX` (sorafenib) | **Axitinib** (CHEMBL1289926) | ilaç-benzerliği | tip-II, DFG-out konformasyon |
| `braf` | BRAF | CHEMBL5145 | 3OG7 | `032` (vemurafenib) | **Vemurafenib** (CHEMBL1229517) | BBB | V600E mutant yapı |
| `abl1` | ABL1 | CHEMBL1862 | 2HYY | `STI` (imatinib) | **Imatinib** (CHEMBL941) | ilaç-benzerliği | yapıda 4 ligand kopyası var |
| `ache` | Asetilkolinesteraz | CHEMBL220 | 4EY7 | `E20` (donepezil) | **Donepezil** (CHEMBL502) | BBB | NAG/FUC glikanları hetero olarak gelir |
| `maob` | MAO-B | CHEMBL2039 | 2V5Z | `SAG` (safinamid) | **Safinamide** (CHEMBL396778) | BBB | **FAD kofaktörü** reseptörde kalır |
| `cdk2` | CDK2 | CHEMBL301 | 1H1S | `4SP` | — (bilerek yok, aşağıya bak) | ilaç-benzerliği | fosfo-Thr160 (`TPO`) polimerin parçası |
| `parp1` | PARP1 | CHEMBL3105 | 7KK4 | `09L` | **Olaparib** (CHEMBL521686) | BBB | **A52.** Kapı 23 Aralık'ta bariyere çevrildi |
| `met` | c-MET (HGF reseptörü) | CHEMBL3717 | 2WGJ | `VGH` (krizotinib) | **Crizotinib** (CHEMBL601719) | BBB | MET-amplifiye GBM; krizotinibin kendi BBB geçişi SINIRLI |
| `ca2` | Karbonik anhidraz II | CHEMBL205 | 3K34 | `SUA` | **Acetazolamide** (CHEMBL20) | ilaç-benzerliği | **Zn²⁺** reseptörde kalır; Vina metal koordinasyonunu iyi skorlamaz |
| `pdgfra` | PDGFRA kinaz alanı | CHEMBL2007 | 6JOL | `STI` (imatinib) | **Imatinib** (CHEMBL941) | BBB | **A28.** ABL1'in yerine doğru akraba. Yapı yabanıl tip, 1.90 Å, ama RCSB'de makalesi YOK |
| `cdk4` | CDK4 (siklin D3 ile) | CHEMBL331 | 7SJ3 | `6ZV` (abemasiklib) | **Abemaciclib** (CHEMBL3301610) | BBB | **A28.** CDK2'nin yerine doğru akraba. Yapı iki zincirli; siklin reseptöre dahil değil |
| `cdk6` | CDK6 | CHEMBL2508 | 5L2S | `6ZV` (abemasiklib) | **Abemaciclib** (CHEMBL3301610) | BBB | **A28.** CDK2'nin yerine doğru akraba. Katalogtaki en az eğitim verisi (1384 kayıt) |
| `ca9` | Karbonik anhidraz IX | CHEMBL3594 | 3IAI | `AZM` (asetazolamid) | **Acetazolamide** (CHEMBL20) | BBB | **A28.** CA II'nin yerine doğru akraba. **Zn²⁺** kalır; aynı metal uyarısı geçerli |

`python src/hedefler.py --ayrintili` tam ad, hastalık, notları, her hedefin
glioblastomadaki rolünü **ve kapı gerekçesini** de yazar.

### "Kapı" sütunu ne demek, ve neden hepsi aynı değil (A3)

AŞAMA 2 molekülleri **tek bir kapıdan** eler. Hedef beyin hedefi diye
işaretliyse (`cns=true`) bu kapı **kan-beyin bariyeri** kuralıdır; değilse
**ilaç-benzerliği** (Lipinski + Veber) kuralıdır. İkisi aynı şey değildir:
ilaç-benzerliği kapısından geçen bir adayın beyne geçip geçemeyeceği
**hiç ölçülmemiştir**. Bu yüzden farklı kapılardan geçmiş hedeflerin aday
sayıları yan yana konup **doğrudan kıyaslanamaz** — kapak da, her hedefin
kendi sayfası da bunu yazar.

Önemli olan: bu bir ayar unutulması değil, hedefe göre verilmiş bir
karardır. **O kararın gerekçesi artık her hedefin yanında yazılı**
(`kapi_gerekce` alanı; gerekçe bir yayına atıf yapıyorsa `kapi_kaynak`
ZORUNLUDUR — kaynağı gösterilmeyen bir gerekçe raporda literatür gibi
görünür). Gerekçe metni **tek yerde**, katalogta durur; rapor, site, kapak
ve arayüz onu oradan okur, kendi kopyasını taşımaz.

Gerekçeyi okumak için: `python src/hedefler.py --ayrintili`. Örneğin
VEGFR2'nin bariyer kapısından geçmemesinin sebebi oradadır (hedef, damarın
**kan tarafındaki** endotel yüzeyindedir) ve kaynağıyla birlikte yazılıdır.
Gerekçesi yazılmamış bir hedefte boş hücre bırakılmaz: "gerekçesi
yazılmadı" denir.

**İki hedefin kapısı 23 Aralık 2026'da DEĞİŞTİ (A52).** `braf` ve `parp1`
daha önce ilaç-benzerliği kapısındaydı; ikisinin de hedefi hücrenin
içindedir (BRAF bir kinaz, PARP1 çekirdekte bir DNA onarım enzimi), yani
molekülün oraya varması için bariyerin arkasına geçmesi şarttır. Kapı,
Arat'ın kararıyla **bariyer kapısına** çevrildi; gerekçeleri ve
kaynakları katalogta yazılı. Bedeli de orada yazıyor: bariyer kapısı
ölçülen kütüphanede molekülleri daha sert eliyor (~%63 geçiyor; ilaç
benzerliği kapısından ~%80), yani iki hedefte aday havuzu küçülür. İkisi
de henüz hiç koşmadığı için yayınlanmış hiçbir sayı bundan etkilenmedi.
**Şu an 14 hedefin 10'u bariyer kapısında, 4'ü ilaç-benzerliği kapısında**
(`abl1`, `ca2`, `cdk2`, `vegfr2`).

### Referans ilaç (pozitif kontrol) nedir, ne değildir

Referans ilaç **klinikte onaylanmış** (`max_phase = 4`) bir moleküldür ve
adayların kıyaslandığı **eşiği** verir. Tanımlıysa, **%10'luk ön eleme
kesmesine takılmadan** aynı skorlama ve docking sürecinden geçer: aşama 3 onu
aday havuzunun *dışında* ayrı bir satır olarak ekler, aşama 4 seçimden
*sonra* birleştirir. Bütün SMILES'ler ChEMBL REST API'sinden çekildi ve
RDKit'te InChIKey ile doğrulandı; her birinin ChEMBL kimliği
`kontrol_chembl` alanında durur — **kaynağı gösterilemeyen bir eşik, eşik
değildir.**

* **CDK2'nin referansı bilerek yok.** Onaylı CDK inhibitörleri (palbosiklib,
  ribosiklib, abemasiklib) CDK4/6'yı hedefliyor, CDK2'yi değil. Yanlış bir
  eşik koymaktansa eşiksiz bırakmak doğrudur; rapor bunu açıkça yazar.
  **23 Aralık 2026'dan beri** o CDK4/6 ikilisi katalogta (`cdk4`, `cdk6`) ve
  referansları **abemasiklib** — yani eşiksiz kalan tek CDK hedefi CDK2.
* **`cdk4` ile `cdk6` aynı ilacı referans alıyor, bilerek.** İkisinin
  ko-kristal ligandı da abemasiklib (`6ZV`). Aynı eşiği paylaştıkları için
  bir adayın hangisine daha iyi bağlandığı **karşılaştırılabilir**; ayrı
  ilaçlar seçilseydi iki skor aynı cetvelde olmazdı. Dikkat: cep aynı, ama
  **numaralandırma beş kayık** (CDK6 Val101 menteşesi = CDK4 Val96). Kilit
  rezidü listeleri bu yüzden ayrı tutuluyor.
* **`pdgfra` yapısının makalesi yok.** 6JOL (yabanıl tip PDGFRA + imatinib,
  1.90 Å) RCSB'de "To be published" durumunda. Makalesi olan PDGFRA+ilaç
  yapılarının hepsi **T674I direnç mutantı**; genel bir taramada direnç
  mutantını varsayılan yapmak yanlış olurdu, bu yüzden yabanıl tip seçildi
  ve eksiklik burada yazıyor.
* **`ca9`, `ca2`'nin metal uyarısının aynısını taşır** ve bir fazlasını:
  CA IX hücre **yüzeyinde**, katalitik alanı **hücre dışında** duran bir
  enzimdir — adayın hücre zarını geçmesi gerekmez, ama beyin tümörüne
  ulaşmak için kan-beyin bariyerini geçmesi gerekir. `ca2` artık işe
  yarıyor: bir CA IX adayının **CA II'ye karşı seçiciliği** onunla ölçülür.
* **CA II'nin referansı aynı zayıflığı paylaşır.** Asetazolamid bir
  sülfonamid, yani adaylarla aynı Zn²⁺ koordinasyonu sorununa tabi. Eşik
  yine de bilgilendirici ama "iyi bağlanıyor" yorumu burada daha temkinli
  olmalı.
* **c-MET referansı krizotinib.** 2WGJ zaten krizotinibin c-MET kinaz alanına
  bağlı yapısı (2.0 Å), yani ko-kristal ligand ile referans ilaç aynı
  molekül. Krizotinibin kendi BBB geçişi **sınırlıdır**; `met` hedefi CNS
  kapısıyla koşuyor ama bu, referansın kendisinin beyne iyi geçtiği anlamına
  **gelmez**.

> **Sınır.** "Referanstan iyi **bağlanıyor**" ile "referanstan iyi **ilaç**"
> aynı şey değildir. Vina skoru seçicilik, kan-beyin bariyeri geçişi,
> farmakokinetik ve toksisite ölçmez.

---

## 2. Kendi hedefini tanımlama

```bash
python src/hedefler.py --sablon > hedefim.json
# dosyayı doldur
python src/run_all.py --hedef hedefim.json
```

Zorunlu alanlar yalnızca dört tane:

```json
{
  "anahtar": "hedefim",
  "ad": "HEDEFIM",
  "chembl_id": "CHEMBL1234",
  "pdb_id": "1ABC"
}
```

`anahtar` bir **klasör adı** olarak kullanılır (küçük harf, rakam, `-`, `_`).
Geri kalan alanlar isteğe bağlıdır ve verilmezse yapıdan türetilir:

| alan | verilmezse ne olur |
|---|---|
| `ligand_resname` | yapıdaki en büyük, kristalizasyon katkısı/kofaktör/modifiye aminoasit olmayan HET grubu **otomatik** seçilir; aday listesi ve seçim gerekçesi ekrana basılır |
| `zincir` | ligandla en çok teması olan zincir seçilir (ligandın kendi zincir harfi değil) |
| `kontrol_smiles` | ko-kristal ligandın kendi SMILES'i `<HET>_ideal.sdf`'ten türetilir; o da yoksa **pozitif kontrol konmaz** ve bu açıkça yazılır |
| `kilit_rezidu` | ligandın 4.5 Å temas kabuğundan **otomatik** türetilir ve raporda "otomatik" diye etiketlenir |
| `cns` | `false` sayılır → BBB elemesi yerine ilaç-benzerliği kapısı |
| `koru_hetero` | boş; kofaktör varsa uyarı basılır |

`kilit_rezidu` verirsen `kilit_rezidu_kaynagi` da zorunludur. Kaynağı
yazılmayan bir liste, raporda literatür listesi gibi görünmemeli.

Bilinmeyen bir anahtar (örn. `CNS` yerine `cns`) **sessizce yok sayılmaz**,
hata verir: yanlış yazılmış bir `cns` alanı BBB kapısını fark edilmeden
devre dışı bırakırdı.

---

## 3. Hedefin değiştirdiği şeyler

| Ne | Nasıl |
|---|---|
| **Eğitim verisi** | ChEMBL kimliği; tablo `<hedef>/interim/chembl_<anahtar>_pActivity.csv` |
| **Ön eleme kapısı** | `cns: true` → BBB kural kapısı + ML BBB olasılığı + CNS-MPO bileşik skoru. `cns: false` → Lipinski+Veber kapısı + QED bileşik skoru, **ML BBB modeli hiç eğitilmez** |
| **Reseptör** | PDB kaydı indirilir, su silinir, kofaktör/metal/modifiye aminoasit korunur |
| **Grid kutusu** | ko-kristal ligandın ağır atom merkezinden |
| **Redocking referansı** | ko-kristal ligandın kendisi |
| **Pozitif kontrol** | hedefin `kontrol_smiles`'i, yoksa ko-kristal ligandın SMILES'i |
| **İmza H-bağları** | `imza_hbond` listesi → `hbond_<REZIDU>` kolonları (EGFR'de `hbond_MET769`, `hbond_THR830`) |
| **Rapor metinleri** | başlık, hastalık, deney önerileri (`deney_notu`) |
| **Çıktı klasörü** | `<proje kökü>/<anahtar>/{interim,results,models,docking,figures,logs,site}` |

Bileşik skorun kolon adı her iki modda da `bbb_composite` kalır (aşağı akış
kodu değişmesin diye) ama **ne olduğu** ekrana, özet JSON'a ve rapora
yazılır. CNS olmayan bir hedefte raporda şu satır çıkar:

> Ön eleme kapısı: ilaç-benzerliği kapısı (hedef CNS DEĞİL — BBB filtresi UYGULANMADI)

---

## 4. Yanlış hedefe koşmayı engelleyen dört önlem

Bu değişikliğin en tehlikeli hata biçimi **sessizce yanlış proteine
koşmak**: başka bir proteinin biyoaktivite verisiyle model eğitmek, başka
bir cebe yerleştirmek ya da önceki hedefin önbelleğini yeniden kullanmak.
Hiçbir aşama kendiliğinden fark etmez ve sonuç doğru hedefin adıyla
yayınlanır. Dört önlem:

1. **Çalışma anında ChEMBL kimlik doğrulaması.** `01_data_prep.py`
   indirmeden önce `/target/<id>.json` okur; gen sembolü uyuşmuyorsa
   **aşama durur**. PDB kaydı o hedefin çapraz referansları arasında
   değilse uyarı basılır. Sonuç `logs/01_..._summary.json` içindeki
   `chembl_dogrulama` alanına yazılır.
2. **Hedef başına klasör.** Hiçbir çıktı başka bir hedefin önbelleği
   sanılamaz.
3. **Çözümleme önbelleğinde hedef imzası.** `<hedef>/docking/hedef_cozum.json`
   imza uyuşmazsa yeniden çözülür.
4. **Her çıkarım ekrana ve özete yazılır:** seçilen ligand ve eleme
   sebepleriyle birlikte aday listesi, seçilen zincir ve temas sayısı,
   kilit rezidü sayısı ve **kaynağı**, pozitif kontrolün nereden geldiği.

Ağ erişimi yoksa doğrulama yapılamaz; bu da gizlenmez — yayınlanan sayfaya
"Hedefin ChEMBL kimliği çevrimiçi DOĞRULANAMADI" satırı girer.

---

## 5. Elle müdahale gereken durumlar

**Ligandı birden fazla HET koduna bölünmüş yapılar.** Örnek: SARS-CoV-2
Mpro / 6LU7'de N3 inhibitörü `02J` + `010` + `PJE` olarak üç parçaya
bölünmüştür; otomatik seçim 13 atomlu bir parçayı seçer ve grid kutusu
yanlış kurulur. Bu yüzden Mpro katalogda **yok**. Böyle bir yapıda ligandı
elle ver:

```bash
python src/04_docking.py --hedef hedefim.json --kristal-ligand 02J
```

**Metal iyonu bağlayan hedefler.** Karbonik anhidraz II (`ca2`) katalogda
var ama Vina'nın skor fonksiyonu Zn²⁺ koordinasyonunu doğru
değerlendirmez; sülfonamid sınıfı dışındaki sıralama bu hedefte
yorumlanırken bu akılda tutulmalı. Katalogdaki `notlar` alanı bunu söyler
ve rapora da girer.

**Apo (ligandsız) yapılar.** Uygun bir HET grubu yoksa çözümleme açık bir
hatayla durur: grid kutusunu tanımlayacak bir ligand yoktur. Ya ko-kristal
yapılı bir PDB kaydı seç, ya cebi elle tanımla.

**Birden fazla ligand kopyası.** `2HYY`de imatinib 4 kopya hâlindedir;
kopyalar birleştirilirse kutu proteinin tamamını kaplar. Seçim
rezidü numarasına göre tek kopyayla yapılır (`ligand_resnum`).

---

## 6. Komut özeti

```bash
python src/hedefler.py                  # katalog
python src/hedefler.py --ayrintili      # ad, hastalık, notlar
python src/hedefler.py --goster vegfr2  # tek hedefin tüm alanları (JSON)
python src/hedefler.py --sablon         # kendi tanımın için şablon

python src/run_all.py --hedef maob
python src/04_docking.py --hedef hedefim.json --kristal-ligand LIG --zincir B
python app/arayuz.py --hedef cdk2
```

Hedefe özgü dosyalar:

```
<proje kökü>/
├── input/                      <- PAYLAŞILIR (CMNPD dosyası)
├── bin/                        <- PAYLAŞILIR (vina, gnina)
├── egfr/
│   ├── interim/ results/ models/ docking/ figures/ logs/ site/
│   └── docking/hedef_cozum.json    <- ligand/zincir/kontrol çözümlemesi
└── vegfr2/
    └── ...
```
