# Şifreli iş kuyruğu — biçim (A43)

## Eşleştirme dizesi
`KOD.ANAHTAR`: 12 karakterlik Crockford base32 kod + 52 karakterlik base32
anahtar (256 bit), 4'lü gruplar tireyle. Sayfada `#KOD.ANAHTAR` olarak
adres parçasında durur (sunucuya gitmez).

## Anahtar türetme
`K` rastgele 256 bit. Her biri `SHA-256(K || "onkosilico/v1/" + etiket)`:
`yaz` (sayfanın yetkisi), `isci` (işçinin yetkisi), `aes` (şifre anahtarı).
Sunucuya yalnızca `yaz` ve `isci` belirteçlerinin SHA-256 özeti gider.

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

## Düz metin şemaları (şifrelenmeden önce)
* girdi: `{surum:1, hedef, ligandlar:[{ad,smiles}], yan_hedefler: null|[...]}`
  (`null` = varsayılan, `[]` = yan tarama KAPALI)
* ilerleme: `{asama, asama_adi, yuzde, mesaj}`
* ozet: `{adaylar:[...], uyarilar:[...]}`; sonuc: zip.

## İşçinin görevi
İşle KOD değil yalnızca VERİ gelir. İşçi girdiyi izin listesine karşı
doğrulamalıdır (hedef anahtarı katalogda mı, SMILES RDKit'le geçerli mi);
geçersizler nedeniyle raporlanır, sessizce düşmez. İşçi döngüsü
**yazılmadı**; Python tarafı `src/is_sifre.py`.
