# Devam kodu sunucusu (Cloudflare Worker + D1 + R2)

Bu klasör, OnkoSilico'nun **devam kodu alıcısıdır** (`DUZELTILECEKLER.md`
A40/8, A41/1). Colab oturumu kapanınca saatler süren bir taramanın çıktıları
siliniyor. Kullanıcı paketini buraya bırakır, karşılığında bir **devam kodu**
alır; yeni bir oturumda o kodu girip taramayı kaldığı aşamadan sürdürür.

**Hesap yok.** Kullanıcının kimliği devam kodundan ibarettir. E-posta, IP ve
tarayıcı bilgisi saklanmaz.

---

## Şu an ne durumda (21 Aralık 2026)

| Ne | Durum |
|---|---|
| Worker kodu | yazıldı |
| D1 şeması | yazıldı |
| Python istemcisi (`src/sunucu_istemci.py`) | yazıldı |
| **Yerelde uçtan uca koşum** | **ÖLÇÜLDÜ — geçti** |
| `wrangler login` | **YAPILDI** (21 Aralık, Arat) — `whoami` d1/workers yazma yetkisi gösteriyor |
| Gizlilik metni | **YAZILDI** — [GIZLILIK.md](../GIZLILIK.md), Arat onayladı |
| Cloudflare'a dağıtım | **YAPILDI** (21 Aralık 2026) |
| Canlı sunucuya karşı süit | **158 denetim, hepsi geçti** |
| Gerçek R2/D1'e karşı koşum | **YAPILDI** — 4,8 MB gerçek paket, baytlar birebir aynı |
| Arayüze bağlanması | **YAPILDI** — Sonuçlar sekmesi → "Devam kodu" |

Kod hem yerelde hem **Cloudflare'ın kendi sunucusunda** çalışıyor. Canlı
ölçüm: gerçek bir 4,8 MB'lik EGFR devam paketi gerçek R2'ye yüklendi, devam
koduyla indirildi, baytlar **birebir aynı** çıktı ve paket yeni bir çalışma
alanında açılıp 2-7 aşamalarından devam edilebildi.

**Adres:** <https://onkosilico-devam.onkosilico.workers.dev>

Bu adres `src/sunucu_istemci.py` içindeki `VARSAYILAN_SUNUCU` sabitinde
gömülüdür, yani özellik **her kullanıcıda açık gelir**. Önce gömülmemişti:
`workers.dev` alt alan adı hesabın kullanıcı adından türüyordu ve kişisel
bilgi taşıyordu. Alt alan adı 21 Aralık 2026'da `onkosilico` olarak
değiştirildi; adres artık yalnızca projenin adını taşıyor, bu yüzden depoya
yazılabildi. `tests/test_sunucu.py` adreste kişisel bilgi olmadığını her
koşumda denetliyor.

**Gömülü olması veri gönderildiği anlamına gelmez:** kullanıcı "Devam kodu
al" düğmesine basmadan tek bayt bile çıkmaz.

Kendi sunucunu kullanmak istersen:

```powershell
$env:ONKO_SUNUCU = "https://<kendi-worker-adresin>"
```

Uzak saklamayı tamamen kapatmak istersen:

```powershell
$env:ONKO_SUNUCU = "kapali"
```

Kapatıldığında arayüzdeki bölüm "uzak saklama kapalı" der ve **hiçbir yere
bağlanmaz**; paketini yine kendi bilgisayarına indirebilirsin.

---

## FATURAYI SIFIRDA TUTMA — önce bunu oku

Ölçülen gerçek (Cloudflare'ın kendi sayfaları, 20 Aralık 2026):

* **Worker ve D1** ücretsiz planda sınır aşılınca **hata verir, fatura
  oluşmaz.**
* **R2 BÖYLE DEĞİL.** R2 aylık kullanıma göre **faturalanır**; sınır aşımı
  engellenmez. Arat 21 Aralık'ta R2'yi açtı ve panelde bir **harcama uyarısı
  / üst sınırı bulamadı.**

**Yani faturayı durduracak tek fren bu kodun kendisidir.** Cloudflare
tarafında güveneceğimiz bir ayar yok. Frenler `src/index.js`'in başında,
hepsi sunucu tarafında:

| Fren | Değer | Ne yapar |
|---|---|---|
| `TOPLAM_TAVAN` | 8 GiB | Ücretsiz 10 GB'ın altı. Dolunca **yeni oturum açılmaz** |
| `OTURUM_TAVANI` | 150 MB | Tek kullanıcı depoyu tek başına dolduramaz |
| `PARCA_TAVANI` | 90 MB | Worker'ın 100 MB istek sınırının altı |
| `SAKLAMA_GUN` | 7 | Her kayıt 7 gün sonra silinir |
| bildirilen boyut | — | İstemci "10 MB" deyip 100 MB yükleyemez |

Bu beş fren **birlikte** çalışır ve hiçbiri istemcinin gönderdiği değere
güvenmez. Test süiti (`tests/test_sunucu.py`) beşini de ayrı ayrı sınıyor.

---

## Arat'ın yapacakları (sırayla)

Aşağıdaki adımlar **Arat'ın kendi bilgisayarında** yapılır. **Anahtar, jeton
ya da şifre hiçbir zaman sohbete yazılmaz** (A41/7).

### 1. Giriş — YAPILDI (21 Aralık 2026)

```powershell
cd C:\Users\Arat\Documents\denizel-tarama\sunucu
npx wrangler login
```

`npx wrangler whoami` ile doğrulandı: oturum açık, `d1` ve `workers_scripts`
yazma yetkisi var. Jeton bilgisayarda; bu depoya girmedi.

### 2. Veritabanını oluştur

```powershell
npx wrangler d1 create onkosilico-devam
```

Komut bir `database_id` basar. O kimliği `wrangler.toml` içindeki
`BURAYA-WRANGLER-D1-CREATE-CIKTISI-YAZILACAK` yazan yere yapıştır.
**Bu kimlik gizli değildir** (tek başına erişim vermez), depoya girebilir.

### 3. Kovayı oluştur

```powershell
npx wrangler r2 bucket create onkosilico-devam
```

**Kovayı ÖZEL bırak.** Herkese açık erişimi ve `r2.dev` adresini **açma**
(A41/4): kullanıcıların molekülleri orada duruyor.

### 4. Tabloları kur

```powershell
npx wrangler d1 execute onkosilico-devam --remote --file semalar/001_kurulum.sql
```

### 5. Dağıt

```powershell
npx wrangler deploy
```

Komut `https://onkosilico-devam.<hesabın>.workers.dev` gibi bir adres basar.
**Alan adı taşımaya gerek yok** (A41/5): bu ücretsiz adres yeter.

### 6. Çalıştığını ölç

```powershell
$env:ONKO_SUNUCU_TEST = "https://onkosilico-devam.<hesabin>.workers.dev"
py -3 ..\tests\test_sunucu.py .. $env:TEMP\onko_sunucu_canli
```

Süit canlı sunucuya karşı koşar. **85 denetimin hepsi geçmeden yayına
alınmaz.**

### 7. Gizlilik metni — YAZILDI VE ONAYLANDI (21 Aralık 2026)

[GIZLILIK.md](../GIZLILIK.md). Kararlar: saklama **7 gün**, hesap yok,
iletişim **GitHub issue** (kişisel e-posta bilerek yayınlanmadı), saklanan
şey moleküller + sonuçlar, şifrelenmediği ve işletenin görebildiği açıkça
yazılı.

**Metindeki sayılar koda bağlıdır:** `tests/test_sunucu.py` her koşumda
`SAKLAMA_GUN` ve `OTURUM_TAVANI` değerlerinin metindekiyle aynı olduğunu
denetler. Bu denetim yazıldığı gün bir tutarsızlık yakaladı: metin
"150 MB" diyordu, sabit 150 MiB (= 157 MB) idi; sabit ondalık MB'ye
çevrildi ki metin **tam olarak** doğru olsun.

---

## Yerelde sınamak (hesap gerektirmez, fatura oluşturmaz)

```powershell
cd sunucu
npm install
npm run sema
npm run yerel
```

Başka bir pencerede:

```powershell
$env:ONKO_SUNUCU_TEST = "http://127.0.0.1:8787"
py -3 ..\tests\test_sunucu.py .. $env:TEMP\onko_sunucu_yerel
```

`wrangler dev --local` D1'i ve R2'yi **kendi bilgisayarında taklit eder**:
Cloudflare hesabı gerekmez, internet gerekmez, fatura oluşmaz.

> **Not:** `npm install` sırasında npm iki paketin (`esbuild`, `workerd`)
> kurulum betiğini engeller. Onlar olmadan yerel sunucu açılmaz:
> `npm install-scripts approve esbuild` ve `... approve workerd`.

---

## Uçlar

| Yöntem | Yol | Ne yapar |
|---|---|---|
| `GET` | `/v1/durum` | Doluluk. Kod gerektirmez, sır içermez |
| `POST` | `/v1/oturum` | Oturum açar, devam kodu + yazma anahtarı verir |
| `PUT` | `/v1/oturum/<kod>/parca/<n>` | Parça yükler (yazma anahtarı ister) |
| `POST` | `/v1/oturum/<kod>/tamam` | Paketi tamamlar (eksik parça varsa REDDEDER) |
| `GET` | `/v1/oturum/<kod>` | Künye: hedef, kaç parça, ne zaman silinecek |
| `GET` | `/v1/oturum/<kod>/parca/<n>` | Parça indirir |
| `DELETE` | `/v1/oturum/<kod>` | Kullanıcı kendi paketini siler |

**İki ayrı sır var ve ayrı olmaları bilinçli:**

* **Devam kodu** — kullanıcının elle yazdığı 12 hane (okuma + sürdürme).
* **Yazma anahtarı** — 32 hane, ekranda hiç gösterilmez (yazma + silme).

Kod paylaşılırsa karşı taraf paketi **indirebilir ama bozamaz ve silemez**.
Tek sır olsaydı, kodu bir arkadaşına gönderen kullanıcı aynı zamanda silme
yetkisini de vermiş olurdu.

## Sunucu özet doğrulaması YAPMAZ — bilinçli

Her parçanın SHA-256'sı saklanır ama sunucu hesaplamaz: 90 MB'ı Worker'da
özetlemek ücretsiz plandaki **10 ms işlemci** bütçesini kat kat aşar. Özeti
**indiren istemci** doğrular (`src/sunucu_istemci.py`, `indir()`); tutmazsa
dosya **diske yazılmaz**. Bozulma yine yakalanır, yalnızca öteki uçta
yakalanır. Bu, sınanmış bir davranıştır (test B14).

## Bilinen sınırlar — gizlenmiyor

* **Cloudflare'da hiç koşmadı.** Yukarıdaki her şey yerel taklitte ölçüldü.
  `workerd` gerçek Worker motorudur, ama gerçek D1/R2'nin gecikmesi, satır
  sınırları ve R2'nin faturalaması yerelde taklit edilmez.
* **Cron'un ücretsiz planda gerçekten koştuğu doğrulanmadı.** Bu yüzden
  silme yalnızca cron'a bırakılmadı: her istekte de küçük bir temizlik turu
  atılıyor (`suresi_dolanlari_sil`).
* **Devam kodu tahminine karşı hız sınırı yok.** Kod 60 bit (32^12), yani
  günlük 100.000 istekle tahmin edilmesi pratikte imkânsız; yine de bir
  oran sınırı eklenmedi ve bu bir eksiktir.
* **Sayaç kayabilir.** R2 yazması başarılı olup D1 güncellemesi düşerse
  toplam sayaç gerçeğin altında kalır. Düzeltme ucu henüz yazılmadı
  (şemada notu var).
* **Sunucu dağıtılmadığı için arayüzdeki bölüm şu an herkeste "uzak
  saklama kapalı" diyor.** `ONKO_SUNUCU` tanımlanana kadar hiçbir yere
  bağlanmıyor — bu bilinçli: sessizce bir yere veri gitmesin.

## Şifreli iş kuyruğu (`/v1/is`, A43) — dağıtılmadı

Kod `src/is.js` içinde; şema `semalar/002_is_kuyrugu.sql`. Biçim: `IS_BICIMI.md`.
Dağıtım (Arat'ın `wrangler login` yapması gerekir):

1. `npx wrangler d1 execute <veritabani> --remote --file=semalar/002_is_kuyrugu.sql`
2. `npx wrangler deploy`

Yerel denetim (gerçek Cloudflare değil, sahte D1/R2 ile):
`node --no-warnings test/is_kuyrugu.test.mjs` (Node 22).
**Ölçülmedi:** gerçek D1/R2 davranışı, ücretsiz plandaki CPU süresi.
