# Yayınlama — tek link, sıfır sunucu

Model şu: **sonuç statik, koşum ziyaretçinin.**

```
    ANA LİNK  (senin yayınladığın)              ZİYARETÇİNİN SEÇİMİ
    ┌─────────────────────────────────┐
    │ [ Kendi molekülünü dene ▸ ]     │ ◄── ince şerit, en üstte
    ├─────────────────────────────────┤
    │ <hedef> ... taraması            │
    │ künye: redocking 1.48 Å GEÇTİ   │     %95 → sonuca bakar, anında alır
    │ ┌─ sıralama tablosu ─────────┐  │          (hesaplama yok, bekleme yok)
    │ │ 1  CMNPD12345  -9.14 ...   │  │
    │ └────────────────────────────┘  │     %5  → şeride basar, Colab açılır,
    └─────────────────────────────────┘          KENDİ kotasıyla koşar
```

Senin tarafında **hiçbir koşulda** sunucu, kuyruk, kota ya da fatura olmaz:
yayınlanan şey tek bir HTML dosyası. Gerçekten koşan ziyaretçi, kendi Google
hesabının ücretsiz Colab kotasını harcar; senin bundan haberin bile olmaz.

---

## 1. Gereken tek şey: bir GitHub deposu

Depo **herkese açık (public)** olmalı — hem GitHub Pages'in ücretsiz
katmanı hem de Colab bağlantısı bunu gerektirir (Colab, özel depodaki
notebook'u ziyaretçiye açamaz).

```powershell
git init
git add .
git commit -m "OnkoSilico"
git branch -M main
git remote add origin https://github.com/KULLANICI/DEPO.git
git push -u origin main
```

## 2. Sonucu üret, şeridi bağla

Aşama 7 hem sayfayı yazar hem şeridin bağlantısını kurar:

```powershell
python src/07_yayinla.py --colab-depo KULLANICI/DEPO
```

Depo adını her seferinde yazmak istemezsen üç yol var; Aşama 7 bu sırayla
bakar:

1. `--colab-depo KULLANICI/DEPO`
2. `ONKO_COLAB_DEPO` ortam değişkeni (arayüzden ve `run_all.py`'den geçen yol
   budur — bir kez ayarla, her koşumda şerit çıkar)
3. proje kökündeki git deposunun `origin` adresi (yani depoyu `git remote
   add` ile bağladıysan **hiçbir şey vermek gerekmez**)

Hiçbiri çözülemezse şerit **sayfaya eklenmez** ve konsol bunu yazar. Bu
bilinçli: ölü bir buton yayınlamak, butonsuz bir sayfadan kötüdür.

Aşama 7 aynı komutta `notebooks/KENDI_MOLEKULUNU_DENE.ipynb` içindeki
`DEPO = "..."` satırını da günceller — buton ile notebook'un klonladığı depo
ayrı kalıp biri unutulmasın diye. Değişiklik olduysa konsolda yazar;
**bu bir dosya değişikliğidir, `git status`'ta görürsün.**

Şerit olmadan yayınlamak istersen: `--colab-yok`.

## 3. Pages'i aç

İki seçenek var; `docs/` olanı daha az uğraştırır.

**A) `docs/` klasörü (önerilen)**

```powershell
python src/07_yayinla.py --cikti docs --colab-depo KULLANICI/DEPO
git add docs
git commit -m "sonuc sayfasi"
git push
```

Sonra: **Settings → Pages → Source: "Deploy from a branch" → Branch: `main`,
klasör: `/docs` → Save.**

**B) `gh-pages` dalı** — `<hedef>/site/` içeriğini ayrı bir dala koy. Sonucun kaynak
koddan ayrı dursun istiyorsan mantıklı; tek fark koşum başına bir dal
değiştirme.

Birkaç dakika sonra link hazır:

```
https://KULLANICI.github.io/DEPO/
```

Paylaşacağın **ana link budur.**

## 3b. Özel alan adı (isteğe bağlı, ama atıf için değerli)

`KULLANICI.github.io/DEPO/` çalışır ama bir makalede vermek için kötü bir
adres: GitHub kullanıcı adını değiştirirsen ya da depoyu taşırsan link ölür.
Kendi alan adın böyle bir bağımlılık taşımaz.

**Alan adı nereden:** GitHub Student Developer Pack iki ücretsiz alan adı
veriyor — Namecheap (bir `.me`, 1 yıl, 1 yıllık ücretsiz SSL ile) ve
Name.com (`.live`, `.software`, `.app`, `.dev` arasından biri). İkisi de
alınabilir.

**1) Siteyi alan adıyla üret:**

```bash
python src/07_yayinla.py --alan-adi tarama.ornek.com
```

Bu, çıktı klasörüne `CNAME` dosyasını yazar. GitHub Pages özel alan adını
**yalnızca** bu dosyadan okur; dosya yoksa ayarı Pages arayüzünde yapsan
bile her yeni yayında sıfırlanır.

Alan adını ortam değişkeniyle de verebilirsin: `ONKO_ALAN_ADI=tarama.ornek.com`.

Adres `https://` ile, bir yol ya da port ile verilirse **dosya yazılmaz** ve
sebebi çıktıda görünür. Bu bilerek böyle: bozuk bir `CNAME` dosyası sayfayı
yayından düşürür ve hiçbir yerde hata vermez.

**2) DNS kaydını ekle.** En kolayı bir **alt alan adı** kullanmak
(`tarama.ornek.com` gibi) — tek bir kayıt yetiyor:

| Tür | Ad | Değer |
|---|---|---|
| CNAME | `tarama` | `KULLANICI.github.io` |

Çıplak alan adını (`ornek.com`, alt alan adı olmadan) kullanmak istiyorsan
CNAME yetmez, GitHub'ın `A`/`AAAA` adreslerini girmen gerekir. O adresleri
buraya yazmıyorum çünkü değişebilirler ve yanlış bir IP sayfayı sessizce
düşürür — güncel listeyi GitHub'ın kendi belgesinden al:
*"Managing a custom domain for your GitHub Pages site"*.

**3) Pages ayarını yap:** Settings → Pages → **Custom domain** alanına aynı
adı yaz, kaydet, sonra **Enforce HTTPS**'i işaretle. Sertifika birkaç
dakikada çıkar; çıkmadan işaretlenemez, bu normal.

**Kontrol:** `https://tarama.ornek.com` açılıyor ve adres çubuğunda kilit
görünüyorsa tamam.

### 3c. Bu projenin alan adı: `onkosilico.me`

16 Aralık 2026'da Namecheap'ten (Student Pack'in `.me` hakkıyla) alındı.
Aşağıdaki değerler **GitHub'ın kendi belgesinden** okundu, hafızadan
yazılmadı: *"Managing a custom domain for your GitHub Pages site"*,
16 Aralık 2026. Yine de girmeden önce o sayfayı bir kez aç — yanlış bir
IP sayfayı **sessizce** düşürür.

**SIRA ÖNEMLİ.** Önce GitHub tarafında alan adını tanımla, sonra DNS'i
ayarla. Tersi sırada, DNS bir süre GitHub'ı gösterirken depoda tanımlı
olmaz; GitHub bu aralıkta **başka birinin** o adı kendi deposuna
bağlayabileceğini söylüyor (alt alan adı devralma). Bu yüzden:

1. `python src/07_yayinla.py --alan-adi onkosilico.me` ile `CNAME` yaz,
   yayınla.
2. Settings → Pages → Custom domain → `onkosilico.me`, kaydet.
3. **Sonra** Namecheap'te DNS kayıtlarını gir.
4. 24 saat içinde Enforce HTTPS işaretlenebilir hale gelir.

**Çıplak alan adı için** (`onkosilico.me`), Namecheap → Advanced DNS:

| Tür | Host | Değer |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| AAAA | `@` | `2606:50c0:8000::153` |
| AAAA | `@` | `2606:50c0:8001::153` |
| AAAA | `@` | `2606:50c0:8002::153` |
| AAAA | `@` | `2606:50c0:8003::153` |
| CNAME | `www` | `KULLANICI.github.io` |

`KULLANICI.github.io` **depo adı olmadan** yazılır. Pages ayarlarında
görünen `*.pages.github.io` adresi buraya **yazılmaz**.

AAAA kayıtları IPv6 için; GitHub bunları eklersen A kayıtlarını da
**bırakmanı** öneriyor, yerine koymanı değil.

**Namecheap'in kendi eklediği varsayılan kayıtları sil.** Yeni alan
adlarında genelde bir park sayfasına giden `@` ve `www` kaydı bulunur;
kalırsa GitHub'ınkiyle çakışır. Joker kayıt (`*`) da olmamalı.

**Beklemeyi hesaba kat:** DNS yayılması 24 saati bulabilir, Enforce HTTPS
seçeneğinin çıkması da öyle. İlk birkaç saatte sertifika hatası görmek
normal; tekrar tekrar ayar değiştirmek süreci uzatır.

**Doğrulama (Windows, PowerShell):**

```powershell
Resolve-DnsName onkosilico.me -Type A
```

`dig` Windows'ta kurulu gelmez; Git Bash'te varsa `dig onkosilico.me +noall +answer`
da olur.

**Not — Pages henüz açık değil.** 16 Aralık 2026 itibarıyla depo **özel**
(`private`) ve Pages hiç etkinleştirilmemiş (API `404` dönüyor). Yani bu
adım hazır ama **başlamadı**. Pages'i açmak siteyi **herkese açık** hale
getirir; bu senin kararın, kod tarafında yapılacak bir şey kalmadı.

## 3c. Siteyle hesaplama arayüzünün birleşmesi (A33 + A32)

Site (`onkosilico.me`) GitHub Pages'te **duran** bir sayfadır: kendisi
hiçbir hesap yapamaz. Hesaplama için arkada çalışan bir sunucu gerekir.
Bu yüzden sayfanın **iki hâli** vardır ve hangisinin görüneceğine sayfa
kendi karar verir.

### Kapalı (varsayılan)

`docs/sunucu.json` içindeki `adres` **boşsa**, sayfa hiç yoklama bile
yapmaz ve şunu yazar:

> Sistem şu an kapalı. Başka bir zaman yükleme yapabilir ya da sistem
> açıldığında molekülünüzü yükleyebilirsiniz.

Yanında **tek seçenek** vardır: Colab. "Kendi bilgisayarında çalıştır"
diye bir seçenek **sunulmaz**. Sıra, bekleme yeri ve takip kodu **yoktur**;
bu yüzden kapalıyken sayfada **yükleme kutusu da yoktur** — hiçbir
kullanıcı molekülü saklanmaz, çünkü hiç alınmaz. Örnek koşumlar her
zaman açıktır, sayfa kırılmaz.

**Varsayılanın boş olmasının sebebi:** hiçbir makine, sahibi açıkça
yazmadan dışarıya açılmış görünmesin.

### Açmak

1. Arayüzü kendi bilgisayarında başlat:

   ```
   python app/arayuz.py --acik
   ```

2. O adresi dışarıdan erişilebilir hâle getir (örnek: bir tünel
   hizmeti). Bu adımın **güvenlik sonuçları vardır**; `DUZELTILECEKLER.md`
   A32 maddesini okumadan herkese açma.

3. `docs/sunucu.json` içindeki `adres` alanına o adresi yaz, dosyayı
   depoya gönder:

   ```json
   { "adres": "https://onko.senin-tunelin.app" }
   ```

Birkaç dakika içinde sayfa "Sistem açık" der ve arayüzü **aynı sayfanın
içinde**, çerçevede açar. Kapatmak için `adres` alanını yeniden boşalt.

### Neden ayrı bir dosya

`sunucu.json` sayfadan **ayrı** durur. Böylece sistemi açıp kapatmak için
siteyi yeniden üretmek gerekmez: tek bir alanı değiştirip göndermek
yeterlidir. `python src/kapak.py` bu dosyayı **varsa hiç ellemez** — aksi
hâlde sistemi açtıktan sonra ilk üretim onu sessizce kapatırdı.

### Adres kuralları

* Adres ya `https://` ile başlamalı, ya da `http://localhost` /
  `http://127.0.0.1` olmalı. Sebep: `https` bir sayfadan düz `http` bir
  adrese istek tarayıcı tarafından engellenir ve sayfa sebebini hiç
  söylemeden "kapalı" görünür. Yerel adresler bu kuralın dışındadır —
  bu istisna bilerek vardır, sistemi kendi bilgisayarında gerçek siteyle
  deneyebilesin diye.
* Yoklama `yoklama_ms` kadar bekler (varsayılan 6 saniye); yanıt gelmezse
  kapalı sayılır.

### Bu yoklamanın söylemediği şey

Sayfa yalnızca **"o adreste bir sunucu yanıt verdi mi?"** diye bakabilir.
Hesaplamanın sağlıklı olduğunu buradan anlayamaz. Bu sınır sayfada da
yazılıdır, gizlenmiyor. Yoklama için hesaplama sunucusunda **hiçbir
değişiklik gerekmez** — çalışan bir kurulumu bozma riski sıfır olsun diye
böyle seçildi.

## 4. Yayınlamadan önce 60 saniyelik kontrol

1. `docs/index.html`'i (ya da `<hedef>/site/index.html`) **çift tıkla,
   tarayıcıda aç.**
   Sunucu gerekmez; açılmıyorsa yayında da açılmaz.
2. Künyeyi oku. Redocking satırı ne diyor? `GEÇTİ` mi, `ATLANDI` mı?
   Yayınladığın şey bu cümledir — tabloya değil ona bakılır.
3. "CNN yeniden skorlama" satırı: `YAPILMADI` yazıyorsa sayfanın
   sebebini de yazdığını gör. Bu eksiltmeyi gizlemek değil, yazmak doğru.
4. Şerit en üstte duruyor mu, tıklayınca Colab açılıyor mu?
5. Colab'da **ilk hücreyi koştur**: depo klonlanıyor mu? (`DEPO` satırı
   yanlışsa burada anlaşılır, ziyaretçi anlamadan önce.)
6. Arama kutusuna bir molekül adı yaz — tablo süzülüyor mu?

## 5. Ziyaretçi şeride bastığında ne oluyor

Colab açılır, `notebooks/KENDI_MOLEKULUNU_DENE.ipynb` yüklenir. Notebook:

* senin deponu klonlar (kodun aynısı), **Drive'a bağlanmaz**, ziyaretçinin
  hiçbir dosyasına dokunmaz;
* ziyaretçiden SMILES listesi ister (en az 5 molekül — konsensüs skoru bir
  Z-skorudur, üç molekülle anlamsız olur);
* pozitif kontrolü otomatik ekler (EGFR'de Erlotinib, diğer hedeflerde o
  kristal yapının ko-kristal ligandı), böylece ziyaretçi kendi molekülünü
  bilinen bir bağlayıcıyla aynı ölçekte görür;
* aşama 1→7'yi koşar ve ziyaretçiye **kendi** `<hedef>/site/` klasörünü zip olarak
  indirir;
* hızlı modun modeli zayıflattığını ve skorların bağlanma serbest enerjisi
  olmadığını açıkça yazar.

Süre tahmini (ölçüm değil): hızlı modda ~15–30 dk, tam modda ~45–90 dk.

## 6. Sık karşılaşılanlar

| Belirti | Sebep |
|---|---|
| Pages linki 404 | Pages ayarındaki klasör (`/docs` vs `/root`) yayınladığın yerle uyuşmuyor; ya da henüz yayılmadı (ilk kez ~1–3 dk). |
| Sayfa açılıyor, tablo boş | `veri.json` değil `index.html` taşınmış. Tablo HTML'in içine gömülüdür; klasörü **olduğu gibi** kopyala. |
| Şerit yok | Depo adı çözülememiş. `python src/07_yayinla.py --colab-depo ...` ile tekrar üret. |
| Şeride basınca Colab 404 | Depo özel, ya da notebook o dalda yok. Depo public mi, `--colab-dal` doğru mu? |
| Colab'da "Depo klonlanamadi" | `DEPO` satırı yanlış ya da depo özel. |
| Grafikler görünmüyor | `figures/` alt klasörü kopyalanmamış. |

## 7. Atıf alabilen sürüm

Sayfanın bir sürümüne atıf yapılacaksa aynı klasörü [zenodo.org]'a yükleyip
DOI al. Pages linki değişebilir, DOI değişmez.

Biyoaktivite verisi ChEMBL'dendir (CC BY-SA 3.0): türetilmiş veriyi yeniden
yayınlarken **atıf ve aynı lisans** koşulu geçerlidir. Ligand kütüphanesi
CMNPD'dendir; kendi kullanım koşullarına bak. Sayfanın altındaki not bunu
zaten yazıyor — silme.
