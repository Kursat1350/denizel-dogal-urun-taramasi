# Şifreli iş kuyruğu — biçim (A43)

## Eşleştirme dizesi
`KOD.ANAHTAR`: 12 karakterlik Crockford base32 kod + 52 karakterlik base32
anahtar (256 bit), 4'lü gruplar tireyle. Sayfada `#KOD.ANAHTAR` olarak
adres parçasında durur (sunucuya gitmez).

Kod ve anahtar okunurken **Crockford eşlemesi** uygulanır: elle yazarken
`1` yerine `l`/`I`, `0` yerine `O` yazılırsa düzeltilir (bu dört harf
alfabede yok, yani üretilen hiçbir kodda geçmezler). `U` bilerek eşlenmez.

## Anahtar türetme
`K` rastgele 256 bit. Her biri `SHA-256(K || "onkosilico/v1/" + etiket)`:
`yaz` (sayfanın yetkisi), `isci` (işçinin yetkisi), `aes` (şifre anahtarı).
Sunucuya yalnızca `yaz` ve `isci` belirteçlerinin SHA-256 özeti gider.

**Neden HKDF değil (bilerek).** HKDF daha standarttır; burada gerekmiyor,
çünkü `K` zaten 256 bitlik düzgün rastgele bir anahtardır (HKDF'in
*extract* adımının işi, düzensiz bir girdiyi düzgün hale getirmektir — bizde
düzeltilecek bir düzensizlik yok) ve üç etiketin hiçbiri ötekinin
uzantısı değildir, yani SHA-256'nın uzunluk-uzatma özelliği bir etiketten
ötekini çıkarmaya yaramaz. Asıl neden sadelik: aynı türetmenin tarayıcıda
(Web Crypto) ve Python'da **birebir aynı** olması gerekiyor; iki satırlık
bir türetmenin iki dilde aynı olduğunu doğrulamak, HKDF'i iki kez doğru
yazmaktan kolaydır ve `tests/test_is_kuyrugu.py` bu eşitliği her koşumda
iki yönlü denetliyor.

## Şifreli parça
`[0x01][12 bayt IV][şifreli veri + 16 bayt etiket]`, AES-256-GCM,
AAD = `"onkosilico/v1/" + ad` (girdi, ozet, sonuc, ilerleme).

## Uçlar ve yetki
| Uç | Kim |
|---|---|
| POST /v1/is | sayfa (iki belirtecin özeti) |
| GET /v1/is/KOD | herkes (künye; içerik şifreli) |
| PUT /v1/is/KOD/girdi | yaz; okuyan: isci |
| PUT /v1/is/KOD/ozet, /sonuc | isci; okuyan: yaz |
| POST .../yoklama, PUT .../ilerleme | isci |
| PUT/GET /v1/is/KOD/ara | isci (**sayfa okuyamaz**) |
| POST .../iptal, DELETE /v1/is/KOD | yaz |

Tavanlar: girdi 8 MB, özet 1 MB, sonuç 90 MiB, **devam paketi 20 MB**,
ilerleme 4096 karakter,
1000 aktif iş, iş başı toplam 150 MB (yedek fren; tek tek tavanlar
toplamı ~103 MB olduğundan bugün tetiklenemez). Süre: 7 gün.

**Blob yazarken `content-length` ZORUNLUDUR** (yoksa 411). Gövde belleğe
okunmaz, doğrudan R2'ye akıtılır: 90 MB'ı `arrayBuffer()` ile okumak
Worker'ın 128 MB bellek sınırını aşıyordu, yani 90 MB'lık tavan kâğıt
üzerinde vardı ama kullanılamazdı. Bildirilen uzunluk bağlayıcıdır:
çalışma ortamı gövdeyi o uzunlukta keser, yani sayılan bayt ile saklanan
bayt aynıdır.

**Yoklama sıklığı:** iki yoklama arasında en az **5 saniye** olmalı, yoksa
429 döner (`yeniden_dene_sn` ne kadar bekleneceğini söyler). Sunucu
yanıtında `onerilen_bekle_sn` (15) da gelir; işçi aralığı sunucudan okur,
kendi içine yazmaz. Sebep: ücretsiz planda günde 100 bin istek var ve bu
bütün kullanıcılarla paylaşılıyor; 2 saniyede bir yoklayan tek bir işçi
günde 43 200 istek eder. Bu bir fatura deliği değil (Worker/D1'de sınır
aşımı fatura değil **hata** üretir), erişilebilirlik meselesidir.

## Düz metin şemaları (şifrelenmeden önce)
* girdi: `{surum:1, hedef, ligandlar:[{ad,smiles}], yan_hedefler: null|[...],
  hizli_mod: true|false|yok, ozel_hedef: {...}|yok, testler: {...}|yok,
  adim_araligi: {...}|yok, ek_kosum: {...}|yok,
  ek_analizler: {...}|yok}`
  (`yan_hedefler`: `null` = varsayılan, `[]` = yan tarama KAPALI)
  (`hizli_mod`: `true` = kısa prova, `false` = tam koşum, **alan yoksa**
  işçi defterdeki kutuya düşer — A57, 23 Aralık 2026)
  (`ozel_hedef`: kullanıcının kendi eklediği hedefin tanımı — A57/6,
  24 Aralık 2026; aşağıda)
* ilerleme: `{asama, asama_adi, yuzde, mesaj}`
* ozet: `{adaylar:[...], uyarilar:[...]}`; sonuc: zip.
* ara (devam paketi): zip; içinde `paket.json` künyesi (hedef, sürüm,
  tamamlanan aşamalar) ve çalışma ağacının gerekli dosyaları.

## İşçinin görevi
İşle KOD değil yalnızca VERİ gelir. İşçi girdiyi izin listesine karşı
doğrular: `hedef` **yalnızca katalog anahtarı ya da doğrulanmış bir
`ozel_hedef` tanımının anahtarı** olabilir (dosya yolu ya da
`CHEMBL279/4ASD` kısa biçimi reddedilir — ikisi de işçinin dışarıdan gelen
bir adresi okuması demek olurdu), `smiles` RDKit'le gerçekten okunur, `ad`
dosya adına girdiği için temizlenir, `yan_hedefler` yine katalog
anahtarlarıdır. Geçersizler **nedeniyle** raporlanır (`ozet.uyarilar`),
sessizce düşmez.

`hizli_mod` **neden sürümü artırmadı** (A57): alan *isteğe bağlı* eklendi.
Bu alanı bilmeyen eski bir işçi onu görmezden gelir ve kendi varsayılanıyla
koşar; bu alanı bilen yeni bir işçi, alanı taşımayan eski bir işte
defterdeki kutuya düşer. İki yönde de kırılma yok, bu yüzden `surum`
1 kaldı. Doğrulama **katı**: yalnızca `true`/`false` kabul edilir; bir dize
ya da sayı gelirse sessizce "hızlı" sayılmaz, **reddedilir** ve kullanıcıya
uyarı olarak yazılır. Sayfa ile defter çelişirse **sayfanın** dediği
uygulanır (koşumu kuran kişi sayfada kuruyor) ve bu da uyarıya geçer.

## Hangi aşamalar koşacak (`adim_araligi`, A68, 25 Aralık 2026)

`adim_araligi` **isteğe bağlı** bir nesnedir; yoksa bugünkü davranış
geçerlidir (aşama 1'den — devam paketi varsa kaldığı yerden — 7'ye). İki
alan var, başkası *sessizce atılmaz*, "tanınmadı" diye uyarıya yazılır:

| alan | ne | denetim |
|---|---|---|
| `basla` | koşum hangi aşamadan başlasın | `null` = kendiliğinden (devam paketindeki en ileri aşama, yoksa baştan), ya da 1-7 arası tam sayı = ELLE seçim |
| `bitir` | hangi aşamadan sonra dursun | 1-7 arası tam sayı; varsayılanı son aşama |

**Aşama 0 her koşumda koşar.** Kurulum aşaması paketleri, Vina'yı ve
çalışma klasörlerini kuruyor; onsuz hiçbir aşama koşamaz. Bu yüzden aralık
0'ı kapsamaz.

**İmkânsız seçim koşum BAŞLAMADAN reddedilir.** Her aşamanın zorunlu
girdisi var (`devam_paketi.ASAMA_GIRDILERI`): örneğin aşama 4 için
`interim/dl_selected_candidates.csv` gerekiyor ve onu aşama 3 üretiyor.
Elle seçilen başlangıcın girdisi diskte yoksa işçi işi reddediyor ve
hangi dosyanın eksik olduğunu, onu hangi aşamanın ürettiğini yazıyor.
Sıfırdan koşan bir işte yalnızca ilk aşamadan başlanabilir: önceki
aşamaların çıktısını kimse üretmemiştir. Eskiden böyle bir iş aşama 4'e
kadar gelip orada `FileNotFoundError` ile çökerdi.

**Koşmayan aşama sessiz kalmaz.** Aralık son aşamadan önce bitiyorsa
**sonuç sayfası üretilmez** (onu son aşama yazıyor) ve sıralama
yapılmamışsa paket "ölçüldü ama sıralanmadı" demektir. Bu cümleler
işçinin uyarı listesine, koşum özetine (`adim_araligi_ozeti`) ve sonuç
sayfasına giriyor. Özette ayrıca `kosan_asamalar` var: iddia değil,
gerçekten koşan aşamaların listesi (süre kaydından çıkarılıyor).

Doğrulama işçinin kendi yazdığı bir şey değil: `adim_araligi.dogrula()`
çağrılıyor; aynı kaydı `docs/hesapla-hedefler.json` üreteci de
kullanıyor, yani sayfanın gösterdiği seçeneklerle işçinin kabul ettiği
şey birebir aynı. Aşama numaraları ve adları `sade_adimlar`dan geliyor:
listeye bir aşama eklenirse aralık da kendiliğinden büyür.

**Sürüm neden artmadı:** alan isteğe bağlı (`hizli_mod` ve `testler` ile
aynı gerekçe). Bunu bilmeyen eski bir işçi alanı görmezden gelir ve
**bütün** aşamaları koşturur: yani kullanıcının istediğinden daha az
değil, daha çok iş yapar. Tersi olsaydı (eski işçi aşamaları sessizce
atlasaydı) sürüm artmak zorundaydı.

## Ek analizlerin çalışma biçimi (`ek_analizler`, A71, 25 Aralık 2026)

`ek_analizler` **isteğe bağlı** bir nesnedir; her ek analizin **aynı
koşumda mı, ayrı bir koşumda mı** koşacağını söyler.

```
ek_analizler: { yan_hedef: "ayni" | "ayri" }
```

Tanınan anahtarlar `src/ek_kosum.py`'deki `EKLER` kaydından geliyor; her
ek analiz hangi biçimleri desteklediğini kendi kaydında yazıyor (bugün:
`yan_hedef` → aynı/ayrı, `cnn` → yalnızca ayrı).

**`ek_kosum`un tersine, tanınmayan değer REDDEDİLMİYOR:** uyarıya yazılıp
atılıyor ve o ek analiz kendi varsayılan biçiminde koşuyor. Sebep farkı
şu: eksik bir `ek_kosum` sessizce saatlerce yanlış iş koştururdu; burada
en kötü olasılık **bugünkü davranış**.

**Alan yoksa:** her ek analiz varsayılan biçiminde koşar (kayıttaki
`bicimler` listesinin ilki). Yan hedef için bu `ayni`, yani alanı hiç
göndermeyen eski bir sayfa bugünkü davranışı alır.

**"Ayrı" seçilirse koşum SESSİZ kalmaz:** işçi, yan hedef yerleştirmesinin
bu koşumda yapılmadığını ve sonuçta "hiç ölçülmedi" çıkacağını yazar.

**Sürüm neden artmadı:** alan isteğe bağlı. Bunu bilmeyen eski bir işçi
alanı görmezden gelir ve her ek analizi varsayılan biçiminde koşturur —
yani kullanıcının istediğinden daha AZ iş yapmaz.

## Yan hedefe doğrudan yerleştirme (A21/a, A71, 25 Aralık 2026)

Yan hedef taraması artık **gerçek bir ölçüm.** Eskiden
`capraz_hedef.yan_hedef_isaretle` başka hedeflerin **tamamlanmış**
koşumlarının tablolarını ligand kimliğinden birleştiriyordu; bir adayın
orada bulunması, o hedefin kendi elemesinden ve kendi sıralamasından
geçmiş olmasına, yani tesadüfe bağlıydı. **Ölçüldü (25 Aralık 2026):**
tek hedefli bir ağaçta 20 adayın 20'si "hiç ölçülmedi" çıkıyordu.

Şimdi `src/yan_hedef_kosumu.py` adayları yan hedeflere **doğrudan
yerleştiriyor** (AutoDock Vina, **işlemci** — GPU gerekmez). Ölçüldü:
20/20 aday tam ölçüldü, dört durum ayrımı (`olculmedi` /
`kismen_olculdu` / `olculdu_temiz` / `olculdu_uyari`) korunuyor.

**Aşama 4 yeniden yazılmadı.** Yerleştirmeyi yine `04_docking.py`
yapıyor: reseptör indirme, temizleme, kutu hesabı, **redocking
doğrulaması** (A50), önbellek ve poz dışa aktarımı orada. İkinci bir kopya
biri düzeltilip öteki unutulacak demekti (A48'in dersi).

**Ölçü çubuğu aynı koşumdan.** `ref_delta` = adayın afinitesi − **o yan
hedefin kendi kontrol ilacının** afinitesi; kontrolü aşama 4 zaten
yerleştiriyor. Kontrol yerleşmezse `ref_delta` kolonu **hiç yazılmıyor**
ve işaretleme o hedefi atlayıp sebebini yazıyor — uydurma bir eşikle
"temiz" demek, hiç bakmamaktan kötüdür.

**İki yol birbirine karışmıyor:** hem aşama 6'nın ekran çıktısı hem sonuç
sayfası, hangi yan hedefin DOĞRUDAN ölçüldüğünü ve hangisinin başka bir
koşumla BİRLEŞTİRİLDİĞİNİ ayrı ayrı yazıyor.

**Ne zaman koşuyor:** ana koşumda aşama 4'ten hemen sonra, aşama 6'dan
önce (işaretlemeyi aşama 6 yapıyor). Ek koşumda da aşama 6'dan önce; o
durumda aralık **6-7**'dir, yani yerleştirme ve yeniden skorlama
tekrarlanmaz.

**Düşerse koşum durmaz ama sessiz kalmaz:** işaretleme eski yola düşer ve
işçi bunu uyarıya yazar.

**ÖLÇÜLMEYEN:** Colab'da uçtan uca denenmedi. Süre için sayfa bir sayı
VADETMİYOR: yerelde ölçülen tek sayı ~87,5 s/ligand (başka bir makinede,
4 paralel iş) ve sayfa bunu koşullarıyla birlikte yazıyor.

## Ek koşum (`ek_kosum`, A70, 25 Aralık 2026)

`ek_kosum` **isteğe bağlı** bir nesnedir; yoksa iş normal bir koşumdur.
Varsa iş **ek koşumdur**: ana koşum bittikten sonra bırakılan, yalnızca
ek bir skorlama yapan ikinci bir iş.

```
ek_kosum: { skorlama: "cnn", ana_is: "<ana işin kodu>",
            ana_anahtar: "<ana işin anahtarı, base32>" }
```

**Üç alan da ZORUNLU ve eksikse iş REDDEDİLİR.** Bu, iş biçiminin genel
kuralının (tanınmayan değer sessizce atılmaz, uyarıya yazılır ve
varsayılana dönülür) bilinçli istisnasıdır: eksik alanla "normal koşuma"
düşseydik, kullanıcının CNN için bıraktığı iş **sessizce baştan sona bir
tarama** koşturur, saatler harcar ve istenen şeyi yapmazdı. Reddetmek
burada daha dürüst.

**Ne yapıyor:** ek koşum yerleştirmeyi TEKRARLAMAZ. Aşama aralığı işin
kendisinden değil, `src/ek_kosum.py`'den geliyor ve **ek analize göre
değişir**: CNN için **5-7** (yeniden skorlamayı aşama 5 yapıyor), yan
hedef için **6-7** (yerleştirme numaralı bir aşama değil, kendi betiği
var ve aşama 6'dan önce koşuyor). İş
ayrıca bir `adim_araligi` gönderse bile yok sayılır ve sebebi uyarıya
yazılır. Aşama 5 `--yalniz-gnina` bayrağıyla koşuyor: GNINA yeniden
skorlaması yapılıyor, PLIP etkileşim analizi **koşmuyor** (sonucu ana
koşumun devam paketinden geliyor; ölçüldü: `--yalniz-gnina` koşumu
`interaction_profiles.csv`, `interaction_comparison.csv` ve
`docking/interactions.json` dosyalarını bayt bayt aynı bırakıyor).

**Pozlar nereden geliyor:** ana işin devam paketinden. Paket yeni işin
girdisinden GEÇMİYOR — girdi tavanı 8 MB, devam paketi tavanı 20 MB,
ölçülen paket 3,4-3,8 MB; bugün sığardı ama kütüphane büyüdükçe sessizce
kırılırdı. Onun yerine yeni işin **şifreli** girdisi ana işin kodunu ve
anahtarını taşıyor; işçi bunlardan `isci` ve `aes` belirteçlerini türetip
ana işin `/ara` blobunu kendisi okuyup çözüyor. Sunucu DEĞİŞMEDİ:
`blob_oku` işin **durumuna** bakmıyor (yalnızca iş var mı, süresi dolmuş
mu, belirteç doğru mu, blob yüklenmiş mi), yani "bitti" durumundaki bir
işin paketi okunabiliyor. Bu, sunucunun kodundan okundu; canlı sunucuya
karşı ölçülmedi.

**Anahtar nerede duruyor:** ana işin anahtarı ek işin şifreli girdisinin
İÇİNDE. Sunucu onu göremez (girdiyi çözemez). Ama şu doğru: ek işin
anahtarını bilen, ana işin de anahtarını öğrenir. Bu bir sızıntı değil —
zaten aynı kişinin iki işi — ama ek işin dizesi de ana işinki kadar
gizlidir.

**Ana iş silinmemeli:** ek koşum onun paketinden sürüyor. Sayfa bunu
yazıyor; ana iş 7 günlük süresi dolup silindiyse ek koşum paketi
bulamaz ve **sebebini söyleyerek** durur.

**GPU kapısı:** ek koşum GPU istiyor. İşçi aşama 0'dan ÖNCE `nvidia-smi`
ile bakıyor; GPU yoksa 1,9 GB'lık GNINA indirmesine başlamadan duruyor ve
sebebini yazıyor. GPU var mı anlaşılamıyorsa (komut yoksa) koşum
DURMUYOR: anlaşılamayan şeyi "yok" saymak, çalışacak bir koşumu boşuna
engellerdi.

**Sürüm neden artmadı:** alan isteğe bağlı. Bunu bilmeyen eski bir işçi
alanı görmezden gelir ve **normal bir koşum** yapar: istenen CNN'i
yapmaz, ama yanlış bir şey de üretmez — çıkan sonuç CNN'siz bir koşumdur
ve künye bunu zaten yazar. Yani eski işçi *eksik* iş yapar, *yanlış*
etiketli iş değil.

## Hangi testler koşacak (`testler`, A69, 25 Aralık 2026)

`testler` **isteğe bağlı** bir nesnedir; yoksa bugünkü davranış geçerlidir
(kapı katalogtan, dokuz ADMET uç noktası ve ilaç benzerliği etiketleri
açık). Üç alan var, başkası *sessizce atılmaz*, "tanınmadı" diye uyarıya
yazılır:

| alan | ne | denetim |
|---|---|---|
| `kapi` | ön eleme kapısı | yalnızca `katalog`, `bbb`, `ilac_benzeri`, `yok` |
| `admet` | hangi ADMET uç noktaları | `null` = hepsi, `[]` = hiçbiri, liste = yalnızca o adlar (izin listesi: `admet_modelleri.HEDEFLER` anahtarları) |
| `ilac_benzerligi` | Ghose/Muegge/PAINS/Brenk/NIH/SA/NP etiketleri | yalnızca `true`/`false` |

**ELEYEN TEK ŞEY KAPIDIR.** `admet` ve `ilac_benzerligi` hiçbir molekülü
elemez; kapatmanın tek etkisi o bilginin tabloda ve kartta olmamasıdır
(ve ilk koşumda inmeyen ADMET verisi). `kapi: "yok"` ise hiçbir molekül
elenmez ve getirilen moleküllerin tamamı yerleştirmeye girer — en uzun
adım yerleştirme olduğu için koşum belirgin biçimde uzar.

**Kapalı = "yapılmadı", asla "temiz" değil.** Kapatılan uç noktanın etiket
kolonuna `KAPATILDI (kullanıcı bu testi istemedi)` yazılıyor; modelin
koşamadığı durumun sözü ise `bakilmadi`. İkisi AYRI, çünkü biri
kullanıcının kararı, öteki modelin başarısızlığı. Künyede "Bu koşumda
kapalı olanlar" satırı var ve hiçbir şey kapatılmadıysa o da yazıyor.
Beyinle ilgili bir hedefte BBB kapısı uygulanmadıysa sonuç sayfasının en
üstünde **zorunlu bir şerit** çıkıyor: o sonuç "beyne geçebilir" iddiası
taşımaz (A4).

Doğrulama işçinin kendi yazdığı bir şey değil: `testler.dogrula()`
çağrılıyor — aynı fonksiyonu aşama 2 de (komut satırı bayrakları için) ve
`docs/hesapla-hedefler.json` üreteci de kullanıyor, yani üç yolun kabul
ettiği şey birebir aynı.

**Sürüm neden artmadı:** alan isteğe bağlı (`hizli_mod` ile aynı gerekçe).
Bunu bilmeyen eski bir işçi alanı görmezden gelir ve **bütün** testleri
koşturur: yani kullanıcının istediğinden daha AZ değil, daha ÇOK ölçüm
yapar ve sonucu kendi özetine doğru yazar. Eksik ölçümü "yapıldı" diye
gösterecek bir yön yok, bu yüzden `surum` 1 kaldı. Biçimi bozuk bir
`testler` alanı işi DÜŞÜRMEZ: alan reddedilir, varsayılana düşülür ve
düşüldüğü `ozet.uyarilar` içine yazılır.

## Kendi hedefini ekleme (A57/6, A27, 24 Aralık 2026)

`ozel_hedef` **isteğe bağlı** bir nesnedir; yalnızca `hedef` katalogda
olmadığında okunur. İkisi birden gelirse (katalog anahtarı **ve**
`ozel_hedef`) iş **reddedilir**: hangisinin geçerli olduğu belli değildir,
sessizce birini seçmek yanlış bir koşum üretirdi.

Alanlar (izin listesi, 13 tane; başkası *sessizce* atılmaz, "tanınmadı"
diye uyarıya yazılır):

| alan | ne | denetim |
|---|---|---|
| `ad` | ekranda ve raporda görünen kısa ad | zorunlu, boş olamaz |
| `chembl_id` | etkinlik verisi buradan iner | `^CHEMBL\d+$` |
| `pdb_id` | reseptörün 3B yapısı | 4 karakter, rakamla başlar |
| `gen` | gen simgesi | metin |
| `tam_ad` | uzun ad | metin |
| `cns` | beyinle ilgili mi (**kapıyı seçer**) | yalnızca `true`/`false` |
| `gbm_rolu` | glioblastomadaki rolü | kaynaksız yazılamaz |
| `gbm_kaynak` | o rolün kaynağı | rol varsa **zorunlu** |
| `ligand_resname` | ko-kristal ligandın HET kodu | 1-3 karakter ya da boş |
| `zincir` | zincir | tek karakter ya da boş |
| `kontrol_adi` | referans ilacın adı | metin |
| `kontrol_smiles` | referans ilacın yapısı | **RDKit'le okunur** |
| `kontrol_chembl` | referans ilacın kimliği | SMILES'siz verilemez |

Her metin alanı en çok **400 karakter** (bu metinler rapora ve özete
giriyor; sınırsız bırakmak özeti sunucunun 1 MB tavanına dayandırabilirdi).

**SINIR DELİNMEDİ.** Gelen şey bir yol, dosya ya da adres *değil*; yalnızca
kimlik ve metin. Doğrulamayı işçi kendi yazmıyor: `hedefler.formdan()`
çağırıyor, yani komut satırındaki `--hedef hedefim.json` yolunun kullandığı
**aynı** doğrulama (`Hedef.dogrula`). Ayrı bir doğrulama yazılsaydı iki yol
farklı şeyleri kabul ederdi. Doğrulanan tanımı **işçi kendi** çalışma
klasörüne (`<kök>/ozel_hedefler/<anahtar>.json`) yazıyor ve aşamalara
**onun** yolunu veriyor; dışarıdan gelen bir yol hiçbir zaman açılmıyor.
İndirme adresini de kullanıcı değil projenin kendi kodu kuruyor
(`https://files.rcsb.org/download/<PDB>.pdb` kalıbı `src/hedefler.py`'de
sabit), doğrulanmış 4 karakterlik kimlikle.

`hedef` alanı **hâlâ** bir yol olamaz: anahtar `^[a-z0-9][a-z0-9_-]{0,31}$`
kalıbına uymak zorunda, çünkü bu ad bir **klasör adı** olarak kullanılıyor.
`ozel_hedef` göndermek bunu gevşetmiyor — ölçüldü: `hedef: "../../kotu"`
`ozel_hedef` ile birlikte de reddediliyor.

**Sürüm neden artmadı:** alan isteğe bağlı. Bunu bilmeyen eski bir işçi
`ozel_hedef`'i görmezden gelir, ama `hedef` katalogda olmadığı için işi
**açıkça reddeder** ("katalogda yok") — sessizce yanlış bir hedefte koşmaz.
Gürültülü bir hata, sessiz bir yanlıştan iyidir; bu yüzden `surum` 1 kaldı.

**Dürüstlük.** Katalogdaki hedeflerin yerleştirme protokolü redocking ile
doğrulanmıştır; kullanıcının eklediğininki **doğrulanmadı**. Bu hem sayfada
(seçicide "doğrulanmamış" etiketi, formun başında uyarı) hem de
`ozet.uyarilar` içinde yazılı. Aşama 4 redocking denetimini geçemezse koşum
**durur** — doğrulanmamış bir yöntemden sıralama üretilmez. Kaynaklı rol
girilmediyse rapor bunu da yazar.

## Devam paketi — kaldığı yerden sürmek (A57/5, 24 Aralık 2026)

Ücretsiz Colab oturumu uyarısız kapanabiliyor. İşçi **her aşamadan sonra**
`PUT /v1/is/KOD/ara` ile küçük bir devam paketi bırakır; aynı eşleştirme
dizesiyle açılan yeni bir işçi onu `GET` ile indirip açar ve kaldığı
aşamadan sürer.

**Devam kodu AYRI BİR ŞEY DEĞİL:** A40 madde 8-c kısa bir "devam kodu"
öngörüyordu; bu yolda o kod zaten elde — eşleştirme dizesinin kendisi.
İkinci bir kod üretmek, kullanıcıya ezberlenecek ikinci bir sır vermek
olurdu.

**Sayfa bu uca erişemez** (yazan da okuyan da `isci`): sayfanın devam
paketine ihtiyacı yok, en az yetki ilkesi.

**Hangi aşamadan sürüleceği DİSKE bakılarak bulunur**, paketin kendi
iddiasına göre değil (`devam_paketi.devam_edilebilir_asamalar`): paket
"aşama 4 bitti" dese bile dosyalar yoksa oradan devam etmek sessizce
çökerdi.

**Pakette ne yok:** `docking/plip/` ve `docking/complexes/`. İkisini de
aşama 5 `docking_poses_best.sdf`'ten yeniden üretiyor. Ölçüldü (24 Aralık,
gerçek koşum ağaçları): paket 9–11 MB yerine **3,4–3,8 MB**. Pahalı olan
yerleştirmenin çıktısı (`poses/`, en iyi pozlar SDF'i) ve yarım kalan
aşamanın kısmi kayıtları (`docking/yarim/`) **pakette var** — asıl
korunması gereken onlar.

**Hata işi düşürmez:** devam paketi bir kolaylıktır. Yazılamazsa tarama
aynen sürer, yalnızca kapanma hâlinde baştan başlanır; sebep hem ekrana
hem `ozet.uyarilar`'a yazılır. Başka bir hedefin paketi **sessizce
kullanılmaz**.

İşçi: `src/is_isci.py`, Colab defteri `notebooks/BASLA.ipynb`,
şifreleme `src/is_sifre.py`, paketleme `src/devam_paketi.py`.

Özette **her girdi ligandı için tam olarak bir satır** vardır
(`ligand_defteri.py` değişmezinin aynısı): sıralamaya giren skorlarıyla,
yolda düşen nedeniyle görünür.

Sunucu bir işi hiçbir işçiye **atamaz**: işi, eşleştirme dizesini bilen
işçi alır. İki işçi aynı dizeyle koşarsa ikisi de aynı işe yazar; işçi bu
durumu (`durum` zaten `calisiyor` ise) özette uyarı olarak yazar.
