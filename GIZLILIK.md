# Gizlilik — devam kodu ve sunucuda saklama

**Son güncelleme:** 21 Aralık 2026
**Geçerli olduğu yer:** yalnızca **Devam kodu** özelliği (Sonuçlar sekmesi →
"Devam kodu — paketi sunucuda sakla"). OnkoSilico'nun geri kalanı
bilgisayarında ya da kendi Colab oturumunda çalışır ve hiçbir yere veri
göndermez.

---

## En kısa hâli

* **Hesap yok.** E-posta, isim, parola istemiyoruz ve saklamıyoruz.
* **Kendiliğinden hiçbir şey gönderilmez.** Özellik ancak sen "Devam kodu al"
  düğmesine basarsan çalışır; basmazsan tek bayt bile dışarı çıkmaz.
* Gönderirsen, **kendi moleküllerin ve sonuçların** sunucuda **7 gün**
  saklanır, sonra kendiliğinden silinir.
* Tek kimliğin **devam kodudur**. Kodu bilen paketi indirebilir.
* Kullanmak istemiyorsan hiç kullanma: aynı paketi **"Devam paketi"**
  düğmesiyle kendi bilgisayarına indirebilirsin. İki yol da aynı dosyayı
  üretir, hiçbir şey eksilmez.

---

## 1. Ne saklanıyor

Düğmeye bastığında sunucuya giden şey, koşunun **devam paketidir**. İçinde
şunlar var:

* yüklediğin **moleküllerin** (kimlikleri ve yapıları),
* aşamaların ürettiği **sonuç tabloları** (skorlar, sıralamalar, filtre
  etiketleri),
* **ara dosyalar** ve **yerleştirme pozları** (taramanın kaldığı yerden
  devam edebilmesi için gerekli olanlar),
* paketin künyesi: hangi hedef, hangi sürüm, ne zaman üretildi.

Bunun yanında küçük bir **dizin kaydı** tutulur: devam kodu, hedefin adı,
paketin kaç parça ve kaç bayt olduğu, ne zaman yüklendiği ve ne zaman
silineceği. Bu kayıtta molekül, yapı (SMILES) ya da skor **yoktur**.

## 2. Ne saklanmıyor

* **E-posta, isim, parola** — istemiyoruz, alanı bile yok.
* **IP adresi** ve **tarayıcı bilgisi** — kaydedilmiyor.
* **Çerez yok, izleme yok, ziyaretçi istatistiği yok.**
* Çalışma alanı anahtarın (tarayıcında duran numara) sunucuya gitmez.

## 3. Ne kadar süreyle

**7 gün.** Süre dolunca kayıt kendiliğinden silinir; ayrıca her istekte
süresi dolmuş kayıtlar temizlenir. Süreyi uzatma seçeneği yoktur — uzun
süreli saklama istiyorsan paketi kendi bilgisayarına indir.

**Daha erken silmek istersen:** "Devam kodu" bölümündeki **Paketimi
sunucudan sil** düğmesi paketi hemen siler. Bu geri alınamaz ve silindikten
sonra devam kodu işe yaramaz.

## 4. Kim görebilir

* **Devam kodunu bilen herkes paketi indirebilir.** Kod 12 hanelidir ve
  rastgele üretilir; tahmin edilmesi pratikte mümkün değildir. Ama kodu
  birine verirsen o kişi de paketi indirebilir. **Kodu paylaşırken bunu
  bil.**
* Kodu bilen **silemez ve değiştiremez**: silme için ayrı bir anahtar
  gerekir, o da yalnızca senin tarayıcındaki çalışma alanında durur ve
  ekranda hiç gösterilmez.
* **Biz de görebiliriz.** Dürüst olalım: paketler sunucuda şifrelenmiş
  değil; sunucuyu işleten kişi teknik olarak içeriğe erişebilir. Buna
  katlanamayacak bir veri varsa **bu özelliği kullanma**, paketi kendi
  bilgisayarına indir.

## 5. Nerede saklanıyor ve kim işliyor

Dosyalar **Cloudflare**'ın depolama hizmetinde (R2), dizin kaydı
Cloudflare'ın veritabanında (D1) tutulur. Yani veriyi **üçüncü bir şirket
barındırır** ve onun kendi koşulları da geçerlidir. Cloudflare dünyanın
çeşitli yerlerindeki sunucuları kullanır; verinin hangi ülkede durduğunu
garanti edemeyiz.

## 6. Bu özelliği kullanma

Aşağıdaki durumlarda bu özelliği **kullanmamanı** öneririz:

* Veride **hasta bilgisi, kişisel veri** ya da kimliği belirlenebilir
  herhangi bir bilgi varsa. OnkoSilico molekül tarar; molekül dosyalarına
  hasta verisi koyma.
* **Yayımlanmamış, gizli tutulması gereken** moleküller üzerinde
  çalışıyorsan ve kurumunun kuralları dış barındırmaya izin vermiyorsa.
* Bir **patent başvurusu** öncesi, açıklanmaması gereken yapılarla
  çalışıyorsan.

Bu durumların hepsinde **Devam paketi** düğmesi aynı işi görür ve hiçbir şey
dışarı çıkmaz.

## 7. Sunucu doluysa

Depolama alanı sınırlıdır. Doluyken yeni paket kabul edilmez ve ekranda
bunu açıkça yazar; sonuçlarını yine kendi bilgisayarına indirebilirsin.
Tek bir paket için üst sınır 150 MB'tır.

## 8. Yasal dayanak ve haklar

Bu araç bir **araştırma aracıdır**, ticari bir hizmet değildir. Veri işleme
tamamen **senin açık isteğinle** (düğmeye basmanla) başlar ve 7 gün sonra
kendiliğinden sona erer.

Hesap olmadığı için seni tanıyamayız: **bir paketin sana ait olduğunu
yalnızca devam kodunu bilmen gösterir.** Bu yüzden "bana ait verileri
göster/sil" taleplerini kod olmadan yerine getiremeyiz — kodu olan kişi
zaten silme düğmesini kullanabilir, kodu olmayan kişiye ise başkasının
verisini veremeyiz. Kodunu kaybettiysen yapılacak tek şey 7 günü
beklemektir; kayıt kendiliğinden silinir.

## 9. İletişim

Soru ve bildirimler için depo üzerinden issue aç:
<https://github.com/Kursat1350/denizel-dogal-urun-taramasi/issues>

> **Neden buraya bir e-posta adresi yazılmadı:** depo herkese açık ve bir
> kişinin kişisel e-posta adresini yayınlamak, o kişi için kalıcı bir
> gizlilik kararıdır — bir gizlilik metninin içinde varsayılan olarak
> alınacak bir karar değil. Bir iletişim e-postası istenirse, projeyi
> işleten kişi bunu kendisi ekler.

## 10. Bu metin değişirse

Değişiklikler bu dosyanın git geçmişinde görünür:
<https://github.com/Kursat1350/denizel-dogal-urun-taramasi/commits/main/GIZLILIK.md>
Yukarıdaki "son güncelleme" tarihi her değişiklikte yenilenir.

---

## Şifreli iş kuyruğu (önizleme, `hesapla.html`)

Sitede ayrıca, kendi Colab'ında tarama yaptırmak için bir **önizleme sayfası**
var. Bu yolda **içerik tarayıcında şifrelenir** (AES-256-GCM) ve anahtar
sunucuya hiç gitmez. Yukarıdaki devam-kodu yolu ise şifresizdir; ikisini
karıştırma.

* **Sunucu görür:** işin kodu, durumu (bekliyor / çalışıyor / bitti / hata /
  iptal), işçinin son haber verme zamanı, şifreli parçaların boyutu.
* **Sunucu görmez:** hedef adı, moleküller, ayarlar, ilerleme metni,
  sonuçlar. Sunucuyu işleten kişi de bunları okuyamaz.
* **Saklama:** her iş **7 gün** sonra silinir; sen "Sil" dersen hemen.
* **Sınır:** eşleştirme dizesini (`KOD.ANAHTAR`) ele geçiren içeriği açar.
  Dize kaybolursa içerik kimse tarafından geri getirilemez.
* **Senin kendi bilgisayarında şifre yok.** Şifreleme **sunucuya karşıdır**.
  Moleküllerin kendi ekranında ve kendi Colab'ında açık durur; işçi
  (`src/is_isci.py`) her şeyi görür — çünkü o sensin.
* **İşçi artık var** (`src/is_isci.py` + `notebooks/BASLA.ipynb`): işi
  alıp **senin kendi Colab hesabında** koşturur. Hesaplama senin kotandan
  gider. **Ama bu yol henüz uçtan uca denenmedi** ve sunucu tarafı
  dağıtılmadan çalışmaz; sayfa bu yüzden hâlâ "önizleme" diyor.
* **Dosyadan yükleme tarayıcıda kalır** (A57, 23 Aralık 2026): sayfaya bir
  molekül dosyası (CSV, SDF, SMI, .gz, .zip) verdiğinde dosya **hiçbir yere
  yüklenmez** — tarayıcıda okunur ve metin kutusuna yazılır. Okuma kodu
  (`docs/hesapla-dosya.js`) bilerek ayrı bir dosyadadır: ağ isteği yapmaz,
  şifreleme anahtarına dokunmaz, ekrana yazmaz. "İşi oluştur" dediğinde ne
  gönderileceğini kutuda görüyorsun.
* **Bu yol artık ANA YOL** (A56, 23 Aralık 2026): ana sayfadan buraya
  bağlantı var. Eski yol (Colab'da Gradio arayüzü + `gradio.live`
  bağlantısı) **kullanıcı yolundan kalktı.** Gizlilik açısından fark
  büyük: `gradio.live` yolunda molekülün **şifresiz** gidiyordu ve
  bağlantıyı bilen herkes o oturumda koşu başlatabiliyordu; bu yolda
  içerik tarayıcında şifreleniyor ve anahtar sunucuya hiç gitmiyor.
* **İşçinin sunucuya yazdıkları da şifrelidir:** ilerleme metni, sonuç
  özeti ve sonuç paketi. Sunucu yalnızca *durum* ve *boyut* görür.

## Teknik doğruluk notu

Bu metindeki **7 gün**, **150 MB** gibi sayılar süslemeden ibaret değildir:
sunucunun kodundaki (`sunucu/src/index.js`) `SAKLAMA_GUN` ve
`OTURUM_TAVANI` değerleriyle **aynı olmak zorundadır** ve bu,
`tests/test_sunucu.py` içinde her koşumda denetlenir. Biri değişip öteki
kalırsa test kalır — gizlilik metninin sessizce yalan söylemeye başlaması
böyle engelleniyor.
