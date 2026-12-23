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
| POST .../iptal, DELETE /v1/is/KOD | yaz |

Tavanlar: girdi 8 MB, özet 1 MB, sonuç 90 MiB, ilerleme 4096 karakter,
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
  hizli_mod: true|false|yok}`
  (`yan_hedefler`: `null` = varsayılan, `[]` = yan tarama KAPALI)
  (`hizli_mod`: `true` = kısa prova, `false` = tam koşum, **alan yoksa**
  işçi defterdeki kutuya düşer — A57, 23 Aralık 2026)
* ilerleme: `{asama, asama_adi, yuzde, mesaj}`
* ozet: `{adaylar:[...], uyarilar:[...]}`; sonuc: zip.

## İşçinin görevi
İşle KOD değil yalnızca VERİ gelir. İşçi girdiyi izin listesine karşı
doğrular: `hedef` **yalnızca katalog anahtarı** olabilir (dosya yolu ya da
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

İşçi: `src/is_isci.py`, Colab defteri `notebooks/BASLA.ipynb`,
şifreleme `src/is_sifre.py`.

Özette **her girdi ligandı için tam olarak bir satır** vardır
(`ligand_defteri.py` değişmezinin aynısı): sıralamaya giren skorlarıyla,
yolda düşen nedeniyle görünür.

Sunucu bir işi hiçbir işçiye **atamaz**: işi, eşleştirme dizesini bilen
işçi alır. İki işçi aynı dizeyle koşarsa ikisi de aynı işe yazar; işçi bu
durumu (`durum` zaten `calisiyor` ise) özette uyarı olarak yazar.
