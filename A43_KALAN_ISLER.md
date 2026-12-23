# A43 — kod oturumunda yapılacak kalan işler (23 Aralık 2026)

Bu dosya Arat içindir. **23 Aralık akşamı Opus bir kod oturumunda 1. maddeyi
yaptı ve Sonnet'in yazdığını gözden geçirdi;** aşağıda ne yapıldığı ve
**geriye ne kaldığı** yazıyor. Kalanların hepsi **senin** yapacağın işler
(Colab hesabı, `wrangler login`, gerçek tarayıcı) — kod oturumunun
yapabileceği bir şey kalmadı.

## YAPILDI — 23 Aralık (Opus, kod oturumu)

### 1. Colab işçi döngüsü — BİTTİ
* `src/is_isci.py` — işçi. Eşleştirme dizesiyle işi bulur, girdiyi çözer,
  **izin listesine karşı doğrular**, aşamaları koşturur, ilerlemeyi ve
  sonucu şifreli geri bırakır.
* `notebooks/BASLA.ipynb` — tek hücrelik Colab defteri (A56'dan beri
  siteden açılan defter budur; eskiden Gradio açıyordu). Kodu GitHub'dan
  klonlar; eşleştirme dizesini **forma değil gizli bir kutuya** sorar
  (`getpass`), çünkü form alanı defteri kaydedince anahtarı da kaydederdi.
* Doğrulama: `hedef` **yalnızca katalog anahtarı** (dosya yolu ve
  `CHEMBL279/4ASD` kısa biçimi reddedilir), `smiles` RDKit'le gerçekten
  okunur, `ad` temizlenir (`../../etc/passwd` → `etc_passwd`),
  `yan_hedefler` katalog anahtarı olmak zorunda. Geçmeyen **sessizce
  düşmez**, nedeniyle `ozet.uyarilar`'a yazılır.
* `yan_hedefler`: `null` = varsayılan, `[]` = **kapalı** (aşama 6'ya
  `--yan-hedef-yok` gider) ve özet "bu 'yan etkisi yok' demek değildir"
  yazar, liste = seçilenler (`ONKO_YAN_HEDEF`).
* İptal: her aşamanın başında **ve aşama koşarken 15 saniyede bir** sorulur;
  iptal edilince alt süreç gerçekten durdurulur (testle ölçüldü). İptal
  edilmiş iş diriltilmez.
* Redocking: `--continue-on-redock-fail` **hiçbir zaman** verilmiyor (testle
  denetleniyor), yani `ca9`/`ca2` gibi doğrulanmamış hedeflerde aşama 4 durur.
* Özet değişmezi: **her girdi ligandı için tam olarak bir satır**
  (`ligand_defteri.py` ile aynı ilke).

### Sonnet'in yazdığında bulunan ve düzeltilen kusurlar
1. **Worker 90 MB'lık sonucu belleğe okuyordu** (`request.arrayBuffer()`),
   oysa Worker'ın bellek sınırı 128 MB: 90 MB'lık tavan kâğıt üzerinde
   vardı, pratikte **kullanılamazdı**. Artık gövde R2'ye **akıtılıyor** ve
   boyut `content-length`'ten, gövdeye dokunmadan denetleniyor
   (`content-length` artık zorunlu; yoksa 411).
2. **Node testi Windows'ta ilk satırda çöküyordu** —
   `import("C:\...")` dosya URL'si değil. Yani A43'ün 93 denetimlik Node
   süiti senin bilgisayarında **hiç koşmamıştı**. `pathToFileURL` ile düzeldi.
3. **`tests/test_is_kuyrugu.py` tam test paketini çökertiyordu**
   (`UnicodeDecodeError`): alt süreç `-I` ile koştuğu için `PYTHONUTF8`
   yok sayılıyor, Windows kod sayfasıyla yazıyordu. `-I -X utf8` ile düzeldi.
   (Bunu başka bir oturum yakaladı ve haber verdi.)
4. **Yoklamaya oran sınırı yoktu:** 2 saniyede bir yoklayan tek bir işçi
   günde 43 200 istek eder ve 100 binlik günlük bütçe **bütün
   kullanıcılarla paylaşılıyor**. Artık en az 5 saniye (429 +
   `yeniden_dene_sn`); işçi 429'u hata saymıyor, bekleyip deniyor.
5. **Sayfa, hedef listesi boş/eşleşmez gelirse çöküyordu**
   (`h.gbm_gerekceli`, `h` tanımsız) — seçici görünür, hiçbir düğme çalışmazdı.
6. **`/v1/durum` "1000 aktif iş" sayısını elle yazıyordu**; artık `is.js`'ten
   okuyor (iki yerde ayrı yazılan sayı eninde sonunda ayrışır).
7. **Elle yazım:** anahtarda `1` yerine `l`, `0` yerine `O` yazılırsa artık
   Crockford eşlemesiyle düzeltiliyor (tarayıcı, Python ve sunucu, üçü de).
   Python'un hata mesajı da düzeldi (`substring not found` yerine açık metin).
8. Sayfa yoklaması artık **yavaşlıyor**: hiçbir şey değişmezse aralık 15
   saniyeden 2 dakikaya çıkıyor (7 gün açık kalan bir sekme bütçe yiyordu).

**Şifreleme kararı:** SHA-256 ile etiketli türetme **bilerek korundu**,
HKDF'e geçilmedi. Gerekçe `sunucu/IS_BICIMI.md` içinde yazılı: `K` zaten
düzgün rastgele 256 bit (HKDF'in *extract* adımının düzeltecek bir şeyi
yok) ve üç etiketten hiçbiri ötekinin uzantısı değil, yani uzunluk-uzatma
bir etiketten ötekini vermiyor. Asıl sebep sadelik: aynı türetmenin
tarayıcıda ve Python'da birebir aynı olduğu her koşumda iki yönlü
denetleniyor.

**Testler:** Node 93 denetim, `tests/test_is_kuyrugu.py` 99 denetim.
Yeni: `sunucu/test/yerel_sunucu.mjs` Worker'ı **gerçek bir HTTP sunucusu**
olarak ayağa kaldırıyor ve Python işçisi ona karşı koşuyor — yani sayfa →
sunucu → işçi → sunucu → sayfa turunun tamamı (iş bulma, çözme, doğrulama,
ilerleme, özet, iptal, bitmiş işi yeniden koşturmama) gerçek ağ üzerinden
ölçülüyor. **Gerçek Cloudflare değil:** D1 yerine bellekte SQLite, R2
yerine bir Map.

## KALANLAR — hepsi ARAT'ın işi

### 2. Dağıtım (`wrangler login` gerekir)
1. `cd sunucu`, ardından `npx wrangler d1 execute <veritabani> --remote --file=semalar/002_is_kuyrugu.sql`
2. `npx wrangler deploy`
3. Sonra `https://onkosilico-devam.onkosilico.workers.dev/v1/durum` cevabında
   `is_kuyrugu` alanı görünmeli (içinde `aktif_is_tavani: 1000`).

**Dağıtımdan sonra ilk ölçülecek şey:** 90 MB'lık bir sonucun gerçekten
yüklenip yüklenmediği. Akıtma kodu yazıldı ama gerçek R2'ye karşı
denenmedi; ücretsiz plandaki işlemci süresi de (10 ms) ölçülmedi.

### 3. Gerçek ortamda hâlâ denenmemiş olanlar
* `hesapla.html`'i **gerçek tarayıcıda** aç: hedef listesi yükleniyor mu, CSP
  bir şeyi engelliyor mu, şifreleme/eşleştirme/ilerleme/indirme çalışıyor mu.
  (`?sunucu=http://127.0.0.1:8787` yalnızca yerel adres için kabul edilir.)
* Gerçek bir Colab'da `notebooks/BASLA.ipynb` ile **uçtan uca** bir iş.
* Ücretsiz planda CPU süresi ve 90 MB'lık `sonuc` yazımı.

### 4. Colab deneyleri (hesabın gerekiyor)
* `notebooks/A43_YOKLAMA_DENEYI.ipynb` ve `A43_GRADIO_DENEYI.ipynb`.
  Soru: Colab yoklayan bir işçiyi ne kadar ayakta bırakıyor? **Bu sayı işçinin
  tasarımını hâlâ etkileyebilir** — şu an iş yarıda kalırsa baştan koşuyor,
  kaldığı yerden değil. Colab 30 dakikada kapatıyorsa o tasarım yetmez.
* A50 GNINA ölçümü: `A50_EVDE_YAPILACAK.md`.

### 5. Küçük kalanlar
* **Tam test paketi** bilgisayarda bir kez koşsun: `python tests/hepsini_kostur.py`.
  (Bu oturumda A43 ve sunucu süitleri koştu; tam paket de koştu, aşağıdaki
  KAYIT satırına bak.)
* ~~İşçi uçtan uca denendikten sonra karar: `hesapla.html` ana sayfadan
  bağlansın mı?~~ **KARAR VERİLDİ (A56, 23 Aralık):** Arat "deneme
  yapılmadan konsun" dedi; bağlantı kondu ve testi tersine çevrildi. Hem
  ana sayfa hem `hesapla.html` "ÖNİZLEME / denenmedi" diyor.
* **Karar bekleyen:** sayfa 1000 moleküle izin veriyor ama bir koşumda en
  fazla `config.MAX_LIGAND_PER_KOSUM` (200) ligand işleniyor, kalanı
  kuyruğa yazılıyor. İşçi bunu artık **açıkça söylüyor** ("bu iş ilk partiyi
  kapsar"), ama sayfanın sınırı 200'e indirilsin mi, yoksa işçi kalan
  partileri kendisi mi koştursun? Bu bir karar; kod oturumu vermedi.
* **Yeni madde A55:** eski `/v1/oturum` ucundaki `parca_yaz` da 90 MB'ı
  belleğe okuyor — `is.js`'te düzelttiğim kusurun aynısı, ama o uç **canlı**.
  Dokunulmadı; karar senin. (A54 numarasını başka bir oturum aynı gün
  kullandı: Windows'ta yarım koşan süit. Yukarıdaki 2. ve 3. kusuru o oturum
  bağımsız olarak buldu ve kapattı; aynı düzeltme iki ayrı dalda yazıldı.)

### Arat'ın bekleyen kararları (A43 dışı, hatırlatma)
A34 (lisans), A35 (CMNPD izni/lisanslar), A9, A11, A44 BBB önerisi,
A50 seçenek 2/4, A53 (BBB çelişkili etiketleri).
