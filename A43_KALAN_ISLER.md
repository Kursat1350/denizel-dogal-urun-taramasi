# A43 — kod oturumunda yapılacak kalan işler (23 Aralık 2026)

Bu dosya Arat içindir: yeni bir KOD oturumu açıp "A43_KALAN_ISLER.md dosyasını
oku ve kalanları yap" demen yeter. Kod oturumuna not: önce CLAUDE.md'deki
başlangıç adımlarını yap, sonra bu dosyayı oku.

## Önemli: A43'ün mevcut kısmını SONNET yazdı, Opus ile çalışılacak
Zaten yazılanlar (aşağıdaki liste) Sonnet modeliyle yazıldı ve hiçbir kısmı
gerçek ortamda denenmedi. Arat bu işin devamını Opus ile yapacak. Opus'tan
beklenen: önce var olanı BAĞIMSIZ gözle gözden geçirmek, eksik veya zayıf
bulduğunu geliştirmek, sonra aşağıdaki yapılacaklara geçmek. Gözden geçirirken
özellikle şuralara bak (Sonnet'in zayıf kalmış olabileceği yerler):
* **Şifreleme:** `docs/hesapla-sifre.js` ve `src/is_sifre.py`. Belirteç/anahtar
  türetme (SHA-256 ile etiketli türetme yerine HKDF daha standarttır; bilerek
  mi seçildi, değiştirilmeli mi?), AAD kullanımı, IV üretimi, sabit zamanlı
  karşılaştırma (`esit_mi`), base32 kodlama uç durumları. Kriptografik tasarımı
  tarayıcıda ve Python'da ayrı ayrı yeniden doğrula.
* **Worker (`sunucu/src/is.js`, `index.js`):** yetki matrisi, iptal edilmiş işin
  dirilmemesi, sayaç tutarlılığı (R2 başarılı / D1 düştü durumu), istek
  boyutu kontrolünün gövdeyi belleğe okumadan yapılıp yapılmadığı, CORS ve
  OPTIONS davranışı, yoklama sıklığına karşı oran sınırı yok.
* **Sayfa (`docs/hesapla.html`, `hesapla.js`):** hiç gerçek tarayıcıda
  açılmadı. Erişilebilirlik, mobil görünüm, hata mesajları, tablo çok genişse
  taşma, uzun işlerde yoklama davranışı, adres parçasındaki anahtarın tarayıcı
  geçmişine yazılması (belirtilmiş ama azaltılabilir mi?).
* **Testler:** sahte D1/R2 gerçek Cloudflare'ı taklit eder ama aynı değildir.
  Testlerin yanlış güven vermediğinden emin ol; mümkünse gerçek `wrangler dev`.
* **Sadelik:** Arat yazılımcı değil; kodda ve belgede gereksiz karmaşıklık
  varsa sadeleştir, ama yaptığın her değişikliği sade Türkçeyle, hiçbir kısmı
  atlamadan anlat.

## Zaten yapılan (commit 29fa365) — YENİDEN YAZMA
* Worker uçları: `sunucu/src/is.js`, şema `sunucu/semalar/002_is_kuyrugu.sql`,
  CORS izin listesi `sunucu/src/index.js` içinde.
* Tarayıcı tarafı: `docs/hesapla-sifre.js` (şifreleme), `docs/hesapla-istemci.js`
  (sunucu istemcisi), `docs/hesapla.html` + `docs/hesapla.js` (sayfa),
  `docs/hesapla-hedefler.json` (`src/hesapla_hedef_listesi.py --yaz` ile üretilir).
* Python şifreleme: `src/is_sifre.py` (tarayıcıyla iki yönlü uyumu test edildi).
* Biçim belgesi: `sunucu/IS_BICIMI.md`. Gizlilik: `GIZLILIK.md` yeni bölüm.
* Testler: `sunucu/test/is_kuyrugu.test.mjs` (Node, 81 denetim),
  `tests/test_is_kuyrugu.py` (29 denetim), `hepsini_kostur.py`'ye kayıtlı.
* Sayfa ana sayfadan BAĞLI DEĞİL ve üstünde "önizleme" uyarısı var. Bilerek.

## YAPILACAKLAR

### 1. Colab işçi döngüsü — ana eksik (kod oturumu yazar)
Şu an sayfadan iş bırakılırsa kimse almıyor. Yazılacak: Python işçi
(`src/is_isci.py` gibi) ve onu başlatan Colab defteri.
* Eşleştirme dizesini kullanıcı deftere yapıştırır (`KOD.ANAHTAR`);
  `src/is_sifre.py` içindeki `eslestirme_coz` ve `belirtecler` kullanılır.
* Döngü: `POST /v1/is/<kod>/yoklama` (işçi belirteciyle) → girdiyi indir →
  AES-GCM çöz → doğrula → koştur → `PUT .../ilerleme` → `PUT .../ozet` ve
  `.../sonuc` (şifreli) → durumu `bitti`/`hata` yap. Her aşamada önce
  iptal edilmiş mi diye bak; iptal edilmiş işi diriltme.
* **Güvenlik kuralı (A43 ilkesi): işle KOD gelmez, yalnızca VERİ.** Girdideki
  hedef anahtarı katalogda var mı, SMILES'ı RDKit okuyor mu, molekül sayısı
  ≤ 1000 mi denetlenecek. Geçersiz olanlar NEDENİYLE raporlanacak
  (`ozet.uyarilar`), sessizce düşmeyecek. Kod her zaman GitHub'dan indirilir.
* Redocking'i geçmeyen hedef (şu an `ca2`, `ca9`, A50): işçi bunu özette
  açıkça yazmalı; `--continue-on-redock-fail` davranışı kullanıcıya sorulmadan
  açılmamalı.
* `girdi.yan_hedefler`: `null` = varsayılan, `[]` = yan tarama KAPALI ve sonuç
  bunu yazmalı ("yan etki yok" demek değildir), liste = seçilenler.
* Ayrıntılı biçim: `sunucu/IS_BICIMI.md`.

### 2. Dağıtım (ARAT yapar, `wrangler login` gerekir)
1. `cd sunucu`, ardından `npx wrangler d1 execute <veritabani> --remote --file=semalar/002_is_kuyrugu.sql`
2. `npx wrangler deploy`
3. Dağıtımdan sonra `https://onkosilico-devam.onkosilico.workers.dev/v1/durum`
   cevabında `is_kuyrugu` alanı görünmeli.

### 3. Gerçek ortamda denenmemiş şeyler (bu bulut sanal makinesinde yapılamadı)
* `wrangler dev` ile yerel Worker'a karşı uçtan uca deneme (Linux sanal
  makinesinde çalışmadı). Node testi sahte D1/R2 kullanıyor, gerçek Cloudflare değil.
* Ücretsiz planda CPU süresi (10 ms sınırı?) — özellikle büyük `sonuc` yazımı.
* `hesapla.html`'i gerçek tarayıcıda aç: hedef listesi yükleniyor mu, CSP
  bir şeyi engelliyor mu, şifreleme/eşleştirme/ilerleme/indirme çalışıyor mu.
  `?sunucu=http://127.0.0.1:8787` yalnızca yerel adres için kabul edilir.

### 4. Colab deneyleri (ARAT koşar, hesabı gerekir)
* `notebooks/A43_YOKLAMA_DENEYI.ipynb` ve `A43_GRADIO_DENEYI.ipynb`
  (betikleri `deneyler/` içinde). Soru: Colab yoklama işçisini ne kadar süre
  ayakta bırakıyor? Bu sonuç işçinin tasarımını etkiler, bu yüzden 1. maddeden
  önce ya da yanında yapılması iyi olur.
* A50 GNINA ölçümü: `A50_EVDE_YAPILACAK.md`.

### 5. Küçük kalanlar
* Tam test paketi hiç koşulmadı (bulut makinesinde RDKit yok). Bilgisayarda
  bir kez `python tests/hepsini_kostur.py` koş.
* `GIZLILIK.md` ve `durum()` çıktısında eski `/v1/oturum` yolu hâlâ şifresiz
  diye geçiyor; bu doğru. İşçi bitince "önizleme" ifadelerini gözden geçir.
* İşçi çalışıp uçtan uca denendikten SONRA karar: `hesapla.html` ana sayfadan
  bağlansın mı? (Şu an bağlı değil; `test_is_kuyrugu.py` bunu denetliyor,
  bağlayınca o denetimi bilerek değiştir.)
* Sayfa SMILES için yalnızca karakter biçimine bakıyor; asıl doğrulama işçide.
* Bekleyen commit'ler GitHub'a gitmedi: bilgisayarında `git pull` sonra `git push`.

### Arat'ın bekleyen kararları (A43 dışı, hatırlatma)
A34 (lisans), A35 (CMNPD izni/lisanslar), A9, A11, A44 BBB önerisi, A50 seçenek 2/4.
