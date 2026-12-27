# A84 — SİTE GÖREVİ: içerik merkezi (KOD OTURUMU İÇİN, kendi kendine yeten)

Hazırlayan: düz (sohbet) oturumu, 27 Aralık 2026. Karar sahibi: Arat.
Bu dosyayı ve sitenin ÜRETİM KATMANINI oku; projenin geri kalanını okumana gerek yok.

---

## 0. ÖNCE BUNU OKU: bu oturumun çalışma kuralları

1. Bu iş yalnızca **web sitesinin yapısı**: HTML, CSS, JS ve onları üreten küçük
   Python betikleri. Bilimsel içerikle, ölçüm verisiyle, tarama aşamalarıyla ilgisi
   yok. Bilimsel yazıları BU oturum yazmaz (yazı işi başka oturumda yapılıyor).
2. Bütün kararlar bu dosyada. `CLAUDE.md` oturum başında kendiliğinden yüklenir ve
   `DUZELTILECEKLER.md`, `DEVAM.md`, `YENILIK_DENETIMI.md` ile GitHub issue/PR
   listesini okumanı söyler. **Arat bu oturumda bunları bilerek atlatıyor:** o
   dosyaları ve GitHub listelerini OKUMA, AÇMA, DÜZENLEME. (`git status` ve
   `git log -5` ile başkasının yarım işi var mı diye bakmak serbest; başkasının
   commit edilmemiş değişikliğine dokunma.)
3. **Okuyabileceğin dosyalar (site katmanı):**
   - `src/kapak.py` (ana sayfayı üretir), `src/sonuc_gorunumu.py` (hedef sayfasından gövdeyi çıkarır),
     `src/sayfa_dili.py`, `src/sayfa_ingilizce.py`
     (yalnızca başlık açıklaması; içine girdi eklemek için bkz. Aşama 2), `src/dil_anahtarlari.py`
   - `docs/index.html` (üretilmiş çıktı; tamamını okuma, 700 KB; yapı için `grep` kullan),
     `docs/hesapla.html`, `docs/temalar.css`, `docs/tema.js`, `docs/dil.js`,
     `docs/simge.js`, `docs/sekme.js`, `docs/CNAME`
   - `tests/test_kapak.py`, `tests/test_tek_sayfa.py`, `tests/test_sayfa_dili.py`,
     `tests/test_dil.py`, `tests/test_tema.py`, `tests/test_simge.py`,
     `tests/satir_sonu_denetimi.py`, `tests/README.md` (yalnızca "nasıl koşulur" tablosu)
4. **Açma ve düzenleme (bu işle ilgisi yok):** `src/01_*` ... `src/07_yayinla.py`
   (ve `src/` altındaki ölçüm/tarama/model dosyaları), `olcumler/`, `onbellek*/`,
   `notebooks/`, `input/`, `ornek_kutuphaneler/`, hedef klasörleri
   (`egfr/`, `vegfr2/`, `met/`, `ache/`, `maob/`, `abl1/`, `ca2/` ...), `deneyler/`,
   kökteki `.md` defterleri (`DEVAM.md`, `DUZELTILECEKLER.md`, `YENILIK_DENETIMI.md`,
   `HEDEFLER.md` ...), `docs/hesapla.js` (3000+ satır araç mantığı), `docs/hesapla-*.js`,
   `docs/poz-bolum.js`, `docs/sahne-*.js`.
   Ayrıca `docs/<hedef>/sonuc.html`, `docs/<hedef>/veri.json`, `docs/<hedef>/figures/`,
   `docs/<hedef>/cizimler/`, `docs/<hedef>/docking/`: bunlar sonuç içeriği. `kapak.py` koşarken
   bunları kendisi okur; **sen açma, koşum çıktısını ekrana basma.** Bu dosyaların ADLARINA ve
   KLASÖR YAPISINA bakmak serbest.
5. Bir adımı yapmak için yukarıdaki "açma" listesinden bir dosyayı açman gerekiyorsa
   **DUR**: o adımı bırak, soruyu `A84_SORULAR.md` dosyasına yaz (ne gerekiyor, neden,
   hangi dosya), bir sonraki adıma geç.
6. **Karar gerektiren bir şey çıkarsa kendin karar verme.** Aynı dosyaya (`A84_SORULAR.md`)
   yaz: soru, seçenekler, önerin. Bu dosyada "varsayılan" diye işaretli şeyleri uygula;
   işaretlenmemiş bir seçim görürsen sor.
7. Arat yazılımcı değil. Bitirince ne değiştirdiğini **sade Türkçeyle, hiçbir kısmı
   atlamadan, tek cümleye sıkıştırmadan** anlat (hangi dosya, ne değişti, neden, kullanıcı
   ne görecek). Eksik ya da yarım cümle kurma.
8. Arat dahil herkes siteyi aynı deneyimle görür (dış kullanıcı gibi düşün).

---

## 1. Amaç (kısa)

onkosilico.me'nin ana sayfası şu an sonuç ağırlıklı ve "boşta". Arat, siteyi **küçük bir
içerik merkezine** çevirmek istiyor: konu konu anlatılan yazılar ("Öğren") ve aynı sitede
araç ("Molekülünü tara"). Evrim Ağacı'na benzeyen ama dar bir yapı; yazılar yavaş yavaş
eklenecek. Bu görev **sitenin iskeletini** kurar; yazıların kendisi sonra gelir.

## 2. Arat'ın VERDİĞİ kararlar (uygula)

1. Bölümün adı **"Öğren"**.
2. Ana sayfa: kısa bir giriş, **iki kapı** ("Öğren" ve "Molekülünü tara"), kısa hedef listesi.
3. Sonuç bölümleri ana sayfadan çıkar, ayrı bir **"Sonuçlar"** sayfasına taşınır.
4. **"Molekülünü tara" düğmesi her sayfada görünür** (araç sayfasında kendisi zaten orada;
   orada "Öğren" ve "Sonuçlar" bağlantıları görünsün).
5. **Önce Türkçe.** Site iki dilli (A72, dil düğmesi var). Sayfa iskeleti (menü, düğmeler,
   altbilgi, ana sayfa metni) iki dilde olur; **yazıların gövdesi şimdilik yalnızca Türkçe**,
   İngilizcesi sonra, yalnızca en iyi birkaç yazı için.
6. Her yazıda şunlar bulunur: **kaynak listesi, son gözden geçirme tarihi, "Bu yazı yapay zekâ
   yardımıyla hazırlandı, Arat kontrol etti." satırı** ve **"Bu bir bilgisayar tahminidir,
   tedavi değildir." uyarısı.**
7. Yazıda **"bizim ölçtüğümüz sayılar" kutusu** olur; sayılar koşumdan gelir, **bellekten
   ya da uydurularak yazılmaz.** Veri yoksa kutu hiç görünmez (boş kutu bırakma).
8. Molekül görselleri gerçek veriden çizilir; yapay zekâyla "molekül resmi" üretilmez.
   (Bu görevde görsel üretmiyoruz; yalnızca şablon bunu engellemesin.)
9. Hiçbir sayfa tedavi izlenimi vermez. Kapak, aracın bakmadığı bir hastalığı arıyormuş
   gibi görünmez; **yan hedefler ("Güvenlik taraması") ana hedef gibi sunulmaz.** Mevcut
   kapaktaki bu ayrımı koru; `tests/test_kapak.py` bunu denetliyor.
10. Sosyal medya (kısa video) bu görevin DIŞINDA.

## 3. Önerilen ama Arat'ın ONAYLAMADIĞI şeyler (uygula, ama "öneri" diye işaretle)

Bunları şablonda **isteğe bağlı alan** olarak yap; kullanılmazsa görünmesin:
- "Bu yazıda neler öğreneceksin?" kutusu (2-4 madde).
- Seri bilgisi: "Bu yazı serinin N. yazısıdır", önceki/sonraki yazı bağlantısı, listede sıra numarası.
- Yazıdan ilgili hedefin sonuç bölümüne **canlı örnek bağlantısı** (`sonuclar.html#<hedef>`).

## 4. Sitenin bugünkü yapısı (27 Aralık'ta ölçüldü)

- **Yayın:** GitHub Pages, `docs/` klasörü, alan adı `onkosilico.me` (`docs/CNAME`). Statik;
  sunucu yok. Sayfalar çift tıklayıp `file://` ile de açılabilmeli → betikler **klasik betik**
  (modül ithali yok), betik çalışmasa da içerik görünür kalmalı (bkz. `docs/sekme.js` başlığı).
- **`docs/index.html` (~700 KB)** her koşumda `src/kapak.py` ile yeniden üretilir:
  `python src/kapak.py --cikti docs --kok docs`. İçinde beş hedefin sonucu gömülü; hedef
  düğmeyle seçilir, adresteki `#hedef` ile de seçilir (`kapak.py` içinde `hedefSec`,
  `hashchange` ve `location.hash` ~446-463. satırlar).
- **`docs/hesapla.html`** ("Kendi molekülünü tara" aracı) **elle yazılıyor**, `kapak.py` üretmiyor.
  Adı DEĞİŞMEZ (dışarıdan bağlantı olabilir). Araç mantığı `docs/hesapla*.js`'de; dokunma.
- **Hedef klasörleri:** `docs/egfr/`, `docs/ache/` gibi her klasörde GERÇEK sonuç sayfası
  `sonuc.html` adıyla durur; `index.html` ise 370 baytlık bir **yönlendirme** (`../#egfr`).
  `kapak.py` ana sayfanın gövdesini `sonuc.html`'den çıkarır (`sonuc_gorunumu.py`), ayrıca
  `veri.json` ve `figures/` aynı yerde kalır. `yonlendirme_yaz` (`kapak.py` ~948. satır) bunu
  yazar. **TUZAK (o fonksiyonun açıklamasında yazıyor, oku):** gerçek sayfayı `sonuc.html`'e
  saklamadan yönlendirmeyi yazarsan ikinci koşum sonuçları kaybeder. `sonuc.html`'e ve
  `veri.json`'a dokunma. Eski adresler silinirse paylaşılmış bağlar 404 olur;
  `tests/test_tek_sayfa.py` bunu denetliyor.
- **Ölçülen:** `kapak.py` içinde `#` taşıyan 3 `href` var (ikisi yönlendirme sayfasındaki
  `../#<hedef>`, biri düz `#`); ayrıca JS'de `location.hash` ile hedef seçimi var (yukarıda).
  `hesapla.html` içinde `#` taşıyan `href` yok (sayıldı: 0). Başka bir yer bulursan listeye ekle.
- **Ortak dosyalar:** `temalar.css`, `tema.js`, `dil.js`, `dil-en.js`, `dil-en-sayfa.js`,
  `dil-en-katalog.js`, `simge.js`/`simge.svg`, `sekme.js`, `sahneler.js`.
- **Renk kuralı (A62):** sayfaya renk YAZILMAZ; hepsi `temalar.css` değişkenlerinden gelir.
  Birden çok tema var (sayısı `temalar.css` ve `tests/test_tema.py`'de); yeni sayfa hepsinde okunur olmalı.
- **Dil düzeneği (A72):** üretilen sayfalarda her Türkçe blok anahtarı `src/sayfa_dili.py` METİNDEN
  türetir (sıradan değil). İngilizcesi `src/sayfa_ingilizce.py` içindeki `CEVIRI` sözlüğünde.
  `python src/sayfa_dili.py --eksik docs/index.html` eksik çevirileri listeler;
  `python src/sayfa_dili.py --yaz` `docs/dil-en-sayfa.js`'i üretir. Çevirisi olmayan metin
  Türkçesiyle ve " (Türkçe)" işaretiyle görünür. Elle yazılan `hesapla.html` için anahtarlar
  bir kez konur (`src/dil_anahtarlari.py`; başındaki açıklamayı oku).
  `sayfa_ingilizce.py`'nin tamamını okumana gerek yok: yeni girdileri dosyanın sözlüğüne
  küçük bir betikle ekle: sözlük `CEVIRI = {` satırıyla başlar ve ilk `}` satırında
  biter; yeni girdiler o kapanış satırından hemen ÖNCE eklenir (dosyada başka sözlükler de var,
  onlara dokunma). Eklemeden sonra `python src/sayfa_dili.py --yaz` çalıştır.
- **Arama motoru alanları:** `index.html`'de `<meta name="description">` var; `canonical`,
  `og:` etiketleri, `sitemap.xml`, `robots.txt` **yok**; `hesapla.html`'de description da yok.
- **`docs/sunucu.json`** Arat'ın sistemi açıp kapama düğmesi: `kapak.py` yoksa güvenli
  varsayılanla yaratır, varsa **dokunmaz**. Bu davranışı bozma.
- **Dış istek:** site bugün dışarıya neredeyse hiç istek göndermiyor. **Yeni dış istek ekleme**
  (yazı tipi, analitik, CDN, harici betik yok).
- **Satır sonu:** `src/config.py` CRLF, geri kalan her şey LF. Yeni dosyalar LF, UTF-8,
  `newline="\n"` ile yazılır. `tests/satir_sonu_denetimi.py` denetler.

## 5. Aşamalar (sırayla; her aşamada yalnızca ilgili süitleri koş)

**Aşama 1 — Yalnız taşıma (içerik değişmez).**
- `kapak.py` bugün tek sayfa üretiyor. Yeni düzen: `docs/index.html` (kısa ana sayfa) ve
  `docs/sonuclar.html` (şimdiki "Sonuçlar" bölümü: hedef seçici ve her hedefin sonuç gövdesi).
  **Sonuç metni ve tabloları AYNEN taşınır; yeniden yazma, kısaltma, yorum yok.**
- Ana sayfada kalanlar: kısa giriş, iki kapı, "Ana hedefler" ve "Güvenlik taraması (yan
  hedefler)" listeleri (her hedef `sonuclar.html#<hedef>` bağlantısına gider). Bugünkü ana sayfanın
  en üstündeki araç blokları ("Kendi molekülünle dene" ve "İkinci seçenek: kendi bilgisayarında
  çalıştır") **ana sayfada, en üstte KALIR** (A33: araç girişi en üstte). "Molekülünü tara"
  kapısı bu bloğa bağlansın ya da blok kapının yerine geçsin; **aynı şeyi iki kez gösterme.**
  En az değişen seçeneği uygula ve `A84_YAPILAN.md`'de hangisini seçtiğini yaz.
- Eski `docs/<hedef>/index.html` yönlendirmeleri artık `../sonuclar.html#<hedef>` adresine
  gitmeli (hem `meta refresh` hem `canonical` hem görünen bağlantı).
- Eskiden paylaşılmış `https://onkosilico.me/#<hedef>` bağlantıları da çalışmalı: yeni
  ana sayfaya küçük bir betik koy; adreste bilinen bir hedef anahtarı varsa
  `sonuclar.html` + aynı `#...`'ye yönlendirsin. Betik çalışmazsa ana sayfa yine okunur olsun.
- Her hedef bölümünün id'leri çakışmamalı (`test_tek_sayfa.py` madde 2), şekil yolları
  doğru olmalı (madde 3), ikinci koşum ilkini bozmamalı (madde 5). Bu testler yeni sayfa adına
  göre güncellenir; **testi gevşetme, yalnızca yeni adrese uyarla** ve neyi değiştirdiğini yaz.
- Önce/sonra `index.html` boyutunu ve `sonuclar.html` boyutunu ölç, raporuna yaz.
- Koşulacak süitler: `test_kapak.py`, `test_tek_sayfa.py`, `test_sayfa_dili.py`, `test_dil.py`.

**Aşama 2 — Ortak şerit ve "Molekülünü tara" düğmesi.**
- Menü: Öğren · Sonuçlar · Molekülünü tara (araç sayfasında: Öğren · Sonuçlar). Düğme **sade
  HTML bağlantısı** olsun (betikle enjekte etme; betik inmezse de görünsün).
- **Tek kaynak (A48):** üretilen sayfalar için tek bir Python fonksiyonu (yeni küçük modül,
  örneğin `src/site_seridi.py`); elle yazılan `hesapla.html`'e aynı şerit elle konur ve bir test
  üç yerdeki bağlantıların aynı olduğunu denetler.
- Yeni görünen her Türkçe metin için İngilizcesini ekle (`sayfa_ingilizce.py` + `--yaz`;
  `hesapla.html` için `dil_anahtarlari.py` yolu). `--eksik` çıktısı bu yeni metinler için boş olmalı.
- Koşulacak süitler: Aşama 1'dekiler + `test_tema.py`, `test_simge.py`.

**Aşama 3 — "Öğren": yazı şablonu, liste sayfası, bir DENEME yazısı.**
- Yazı kaynağı bir klasörde dursun (öneri: `yazilar/<kisa-ad>.md`; üst bölümde alanlar, altında
  gövde). Daha basit bir düzen bulursan onu kullan, `A84_YAPILAN.md`'de açıkla.
  Alanlar: `baslik`, `ozet`, `ilk_yayin`, `son_gozden_gecirme`, `kaynaklar` (başlık + adres
  listesi), `taslak` (evet/hayır); isteğe bağlı: `ogreneceksin`, `seri`, `sira`,
  `canli_ornek_hedef`, `olculen_sayilar`.
- Üretici: `yazilar/` içinden `docs/ogren/<kisa-ad>.html` ve `docs/ogren/index.html` (liste)
  üretir. **`taslak: evet` olan yazı yayınlanmaz, listede ve site haritasında görünmez.**
- Şablon sayfası bölümleri: başlık, özet, (isteğe bağlı) "neler öğreneceksin", gövde,
  (veri varsa) "bizim ölçtüğümüz sayılar" kutusu, kaynaklar, son gözden geçirme tarihi,
  yapay zekâ satırı, "bilgisayar tahmini, tedavi değil" uyarısı, görünen "Molekülünü tara" düğmesi.
- Gövde için **kaynaksız sayı alanı yok**; kaynaklar listesi boş olan yazı yayınlanmaz
  (üretici hata versin; sessiz geçmesin).
- **Tek bir DENEME yazısı** koy: içeriği bilimle ilgisiz ("Bu bir şablon denemesidir"), `taslak: evet`.
  Bu yazı yalnızca üreticinin ve testlerin çalıştığını göstermek için; yayına çıkmaz.
- Yazı sayfaları bütün temalarda ve iki dilde (şablon İngilizcesi, gövde Türkçe) çalışmalı. Dil
  düğmesi bozulmamalı; çevirisi olmayan gövde Türkçe kalır, İngilizce kipte sayfanın başında
  "Bu yazı şimdilik yalnızca Türkçe" notunun İngilizcesi görünsün (öneri; daha basit bir yol
  varsa `A84_SORULAR.md`'ye yaz).
- Yeni test dosyası: `tests/test_ogren.py` (taslak yayınlanmıyor, kaynaksız yazı hata veriyor,
  zorunlu bölümler var, bağlantılar kırık değil).

**Aşama 4 — Arama motoru alanları.**
- Her sayfaya `<title>`, `<meta name="description">`, `canonical`, `og:title`/`og:description`.
- `docs/sitemap.xml` (ana sayfa, Sonuçlar, Öğren listesi, yayında olan yazılar, araç) ve
  `docs/robots.txt` (sitemap adresini göstersin). Taslak yazılar sitemap'te olmaz.
- Adresler `https://onkosilico.me/...` biçiminde (alan adı `docs/CNAME`'den okunsun, elle yazma).

**Aşama 5 — Canlı örnek bağlantısı.**
- Şablondaki `canli_ornek_hedef` alanı doluysa yazının altında "Bu hedefin gerçek sonuçları"
  bağlantısı `../sonuclar.html#<hedef>` adresine gitsin; hedef anahtarı bilinmiyorsa hata ver.

## 6. Kabul ölçütleri (bitti demeden önce bunları göster)

- Eski adresler (`/egfr/`, `/ache/` ... ve `/#egfr` gibi) doğru hedefe düşüyor (test + elle bak).
- Betik kapalıyken ana sayfa, Sonuçlar ve yazı sayfası okunuyor; `file://` ile açılınca çalışıyor.
- Her temada okunur (sayfada sabit renk yok); dil düğmesi bozulmuyor; `--eksik` yeni metinler için boş.
- Yeni dış istek yok.
- `docs/sunucu.json` ve `docs/hesapla.html`'in aracı (düğmeler, tarama mantığı) değişmedi
  (`hesapla.html`'de yalnızca şerit eklendi).
- Sonuç tablolarının metni taşınmadan önceki ile aynı (karşılaştırarak göster; yalnızca yer değişti).

## 7. Testler (Arat'ın kuralı)

- Her küçük değişiklikten sonra BÜTÜN paketi koşma. Yalnızca değiştirdiğin yerin süitlerini koş.
- Yalnızca `.md` değişirse test koşma.
- Tam paketi **en fazla bir kez**, bitmiş işte, son commit'ten hemen önce:
  `python tests/hepsini_kostur.py` (~2,5 dakika).
- Komutlar proje kökünden: `python tests/<test>.py .` (Windows'ta `py -3 -X utf8 tests\<test>.py .`).
  Satır sonu: `python tests/satir_sonu_denetimi.py .`
- Koşmadığın şeyi "geçiyor" diye yazma; hangi süitin koştuğunu ve neyin koşmadığını söyle.

## 8. Bitirirken

- Aşama aşama commit et (ASCII, kısa mesaj). Arat'ın kalıcı izni var: commit ve push için sormaya
  gerek yok. Bulut oturumunda push engelliyse ("Cowork blocked") yapma, Arat'a söyle.
- **Defterlere (`DUZELTILECEKLER.md`, `DEVAM.md`, `YENILIK_DENETIMI.md`) dokunma.** Onun yerine
  `A84_YAPILAN.md` yaz: hangi aşama bitti, hangi dosya değişti/eklendi, hangi süitler koştu ve
  geçti, hangileri koşmadı, ölçülen boyutlar, `A84_SORULAR.md`'deki açık sorular. Düz oturum bunu
  defterlere işleyecek.
- Arat'a yazılı özetinde şunları da söyle: sitede ne değişti (kullanıcı ne görüyor), eski
  bağlantılar çalışıyor mu, neyi yapmadın ve neden.
