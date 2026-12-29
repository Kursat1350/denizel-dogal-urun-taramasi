# A90 — VİDEO GÖREVİ: "Öğren" yazılarından kısa, sessiz, ekran yazılı dikey videolar (KOD OTURUMU İÇİN, kendi kendine yeten)

Hazırlayan: düz (sohbet) oturumu, 29 Aralık 2026. Karar sahibi: Arat.
Bu dosyayı baştan sona oku; aşağıda "okuyabileceğin" diye sayılan dosyalar dışında projeyi gezme.
Önceki iş (A84 site ve beş yazı) BİTTİ; bu görev yeni bir iş. `A86_GORSEL_GOREVI.md` aynı yöntemle yazılmış kardeş görevdir, istersen yöntemine bak.

---

## 0. ÖNCE BUNU OKU: bu oturumun çalışma kuralları

1. **İş ne:** onkosilico.me'deki "Öğren" yazılarının her birinden, sosyal medyada (Instagram Reels,
   YouTube Shorts, TikTok, X) paylaşılacak **15-20 saniyelik, dikey, SESSİZ, ekran yazılı** videolar
   üretmek. Videoları bir **betik** üretir (kare kare çizim + mp4); elle kurgu yok. Bu görevde
   yalnızca ilk üç yazının videosu yapılır (bölüm 3).
2. **Bağlam (açık yazıyorum):** OnkoSilico, bilgisayarda ilaç adayı moleküllerin hesaplamayla
   değerlendirildiği bir araç ve onun eğitim sitesidir. Videoların konusu: ilaç keşfinde
   hesaplama (hedef protein, kan-beyin bariyeri, denizden gelen ve onaylanmış ilaçlar). Hepsi
   yayımlanmış literatür ve herkese açık veri; yazılar sitede yayında. **Tehlikeli bir madde,
   sentez, üretim ya da protokol yok ve yazılmayacak.** Bu bir eğitim içeriği işi.
3. `CLAUDE.md` oturum başında kendiliğinden yüklenir ve `DUZELTILECEKLER.md`, `DEVAM.md`,
   `YENILIK_DENETIMI.md` ile GitHub issue/PR listesini okumanı söyler. **Arat bunları bu oturumda
   bilerek atlatıyor:** o dosyaları ve GitHub listelerini OKUMA, AÇMA, DÜZENLEME.
   (`git status` ve `git log -5` serbest; başkasının commit edilmemiş değişikliğine dokunma.
   Kökteki `A73_LOGO_TASLAK.svg`, `Claude outputs/`, `olcumler/a7_cikti/*.pdbqt` senin değil;
   commit etme.)
4. **Okuyabileceğin dosyalar:**
   - `yazilar/*.md` ve `yazilar/en/*.md` (yazı metinleri; `_SABLON.md` ve `deneme.md` hariç)
   - `src/ogren.py` (yazıları okuyan işlevler), `docs/site.css`, `docs/temalar.css` (renk paleti),
     `docs/ogren/` (üretilmiş sayfalar), `tests/test_ogren.py`, `tests/README.md`,
     `tests/hepsini_kostur.py` (yalnızca süit kaydı için), `A86_GORSEL_GOREVI.md`
   - `src/ogren_gorselleri.py` **varsa** (A86 yapılmışsa): çizimlerini yeniden kullan. Yoksa
     bekleme, kendi çizimini yap.
   - Sayı/koordinat okumak için VERİ (yalnızca betikle ilgili sayıyı oku, tabloyu ekrana dökme):
     `docs/egfr/veri.json`, `egfr/results/` (`redock_validation.json`, `docking_results.csv`,
     `cmnpd_admet_full.csv`), `egfr/logs/` (02 ve 04 özet dosyaları), `egfr/docking/`
     (`1M17.pdb`, `ligand_AQ4_crystal.sdf`), `egfr/interim/cmnpd_standardized.csv`,
     `egfr/_yedek_tam_4206/results/`
   - `src/filtreler.py` ve `src/common.py`: yalnızca eşik sabitleri ve özellik hesaplayan işlev.
5. **Açma ve düzenleme:** `src/01_*` … `src/07_yayinla.py`, `docs/hesapla*.js`, `docs/hesapla.html`,
   `docs/sahne-*.js`, kökteki `.md` defterleri (bu görevin dosyaları hariç), `olcumler/`,
   `notebooks/`, `deneyler/`. Yeni koşum YAPMA (docking, model eğitimi, GNINA): her şey MEVCUT
   dosyalardan çizilir.
6. Bir adımda yukarıdaki "açma" listesinden bir dosyayı açman ya da bilimsel bir karar vermen
   gerekirse **DUR**: o adımı bırak, soruyu `A90_SORULAR.md` dosyasına yaz (ne gerekiyor, neden,
   seçenekler, önerin), sonraki adıma geç. Karar gerektiren şeyi kendin seçme.
7. **Aşamalar birbirinden bağımsızdır** (altyapı hariç). Bir aşama engele takılırsa (kütüphane
   kurulamıyor, araç yok, bir istek reddediliyor) o aşamayı bırak, nedenini `A90_SORULAR.md`'ye
   yaz, sıradakine geç. Yarım kalan hiçbir video teslim edilmez.
8. Arat yazılımcı değil. Bitirince ne yaptığını **sade Türkçeyle, hiçbir kısmı atlamadan** anlat
   (hangi video, hangi yazıdan, hangi sahne, sayı nereden geldi, dosya nerede, nasıl izlenir).
9. **Sonucu `DUZELTILECEKLER.md`'ye YAZMA** (atlatıyoruz): bitirince `A90_YAPILAN.md` dosyasına
   yaz; düz oturum oradan deftere işleyecek.

---

## 1. Arat'ın kararları (uygula, değiştirme)

1. **Sesli anlatım YOK.** Anlatım yalnızca ekran yazısıyla. **Müzik de bu görevde YOK:** videolar
   **ses izi olmadan** (`-an`) çıkar. Müziği ayrı bir adımda düz oturum seçecek; sen hiçbir müzik
   arama, indirme, ekleme.
2. Görseller **gerçek veriden çizilir.** Yapay zekâyla molekül/protein resmi ÜRETİLMEZ; dışarıdan
   resim ya da fotoğraf alınmaz. Dış gereksinim doğarsa `A90_SORULAR.md`'ye yaz.
3. **Yeni bilimsel iddia yok.** Sahne yazıları, yayındaki yazının onaylı cümlelerinin
   **kısaltılmış** hâlidir. Her sahne yazısı, yazının hangi cümlesine dayandığını storyboard
   dosyasında taşır (bölüm 2). Sayılar bellekten yazılmaz: **veriden okunur**.
4. Her videoda zorunlu üç şey: **kaynak satırı** (yazının ilk kaynağının kısa adı ve yılı),
   **"Bilgisayar tahmini, tedavi değildir."** uyarısı, **onkosilico.me** adresi.
5. **İki dil:** her video Türkçe ve İngilizce çıkar; ses olmadığı için görsel aynı, yalnızca yazı
   değişir. İngilizce yazılar (`yazilar/en/`) hâlâ `taslak: evet` ise İngilizce video dosyasının
   adına `_ONAYSIZ` ekle (Arat yazıyı onaylayana kadar paylaşılmaz).
6. Biçim (Arat'ın gösterdiği yedi örnek reelden çıkarım; ayrıntı düz oturumda): **1080x1920, 30 kare/sn,
   H.264, yuv420p, mp4, 15-20 sn.** Uzun (40-60 sn) biçim bu görevde YOK.
7. **Sahne düzeni:**
   - 0-2 sn: konuyu **soru ya da şaşırtıcı iddia** olarak söyleyen büyük yazı.
   - 3 ila 5 sahne: sahne başına **tek fikir**, tek şema, gerekirse **tek büyük sayı** (sayaç
     animasyonu: sayı sayılarak artar/azalır).
   - Son sahne: tek satır özet + paylaşım çağrısı ("Bunu merak eden birine gönder" gibi) +
     onkosilico.me + seri kimliği ("Öğren · 01", "Öğren · 02", …).
   - **Okuma süresi:** sahne yazısında saniyede en çok 3 kelime; hiçbir sahne 2,5 sn'den kısa değil.
     Yazı ekrandayken sessiz izleyen biri okuyabilmeli.
   - **Kareye sınır notu:** küçük yazıyla hangi koşumdan geldiği (örnek kütüphane büyüklüğü, koşum
     tarihi) ve "Boyutlar ölçekli değildir" gibi gerekli sınır.
8. **Platform arayüzü kenarlara biner.** Yazıyı güvenli alanda tut: üstten 250, alttan 450, soldan
   ve sağdan 90 piksel boş. **Bu değerler tahmindir, platformların ölçüsü değildir**; tek bir sabit
   olarak koda yaz ki değiştirmek kolay olsun ve bunu Arat'a söyle.
9. **Proje ilkesi:** kapı bir molekülü **elemez, etiketler**. Videoda kapı için "elendi/eledi"
   DEME; "kuralı geçti / geçmedi", "etiketlendi" de.
10. Türkçe harfler (ş ğ ı İ ö ü ç) bozulmadan görünsün; ondalık ayraç Türkçede virgül
    (`1,48 Å`), İngilizcede nokta. Yazı tipi olarak matplotlib'in beraberinde gelen **DejaVu Sans**'ı
    kullan (Türkçe harfleri taşır; sistem yazı tipine bağımlı olma).

---

## 2. Teknik tasarım

**Ölçülen ortam (29 Aralık):** Python (`py -3`): matplotlib, Pillow, numpy, rdkit VAR. moviepy,
imageio, cv2 YOK. **ffmpeg makinede YOK.**

1. **ffmpeg:** iki yol. (a) `imageio-ffmpeg` paketini `py -3 -m pip install imageio-ffmpeg`
   ile kur (paket kendi ffmpeg ikilisini getirir; **kurmadan önce Arat'a sohbette SOR** ve ne
   kuracağını söyle). Paketin/ikilinin lisansını oku, depoya KOYMA, yalnız komut satırından çağır.
   (b) Arat "hayır" derse ya da kurulamazsa: kareleri PNG dizisi olarak yaz ve mp4'e çevirmek
   için tek komutu Arat'a ver; bunu `A90_SORULAR.md`'ye de yaz.
2. **Dosya düzeni:**
   - `src/video_uret.py`: çizim + kodlama. Görsel yardımcılar (sayaç, kaydırma, kutu) ayrı işlevler.
   - `videolar/sahneler/<yazi-adi>.json`: **storyboard**. Her sahne: `sure_sn`, `metin_tr`, `metin_en`,
     `gorsel` (hangi çizim türü), `sayi` (gerekiyorsa: `dosya` + `anahtar`; değer elle yazılmaz),
     `yazi_cumlesi` (yazıdan, tırnaklı, birebir).
   - Çıktı: `videolar/cikti/tr/<ad>.mp4`, `videolar/cikti/en/<ad>.mp4` (ya da `_ONAYSIZ`).
     **`videolar/cikti/` `.gitignore`'a girer, mp4 commit edilmez** (boyut; Arat dosyayı yerelden yükler).
     Storyboard'lar ve kod commit edilir.
   - Tek komut: `py -3 src/video_uret.py --yazi kan-beyin-bariyeri --dil tr` ve `--hepsi`.
3. **Çizim:** Pillow ya da matplotlib; hangisini seçtiğini gerekçeyle `A90_YAPILAN.md`'ye yaz. Renkler
   `docs/temalar.css`'teki bir temadan alınsın; açık/koyu zeminde okunurluk **ölçülsün** (kontrast
   oranı hesapla, göz kararı yazma).
4. **Test süiti `tests/test_video.py`** (yeni):
   - her sahnenin `yazi_cumlesi` yazıda gerçekten geçiyor;
   - sahne yazılarındaki her sayı ya `sayi` alanıyla veriden okunmuş ya da yazı cümlesinde var
     (elle yazılmış sayı kalırsa süit kalır);
   - Türkçe ve İngilizce sahne sayısı ve süreleri aynı;
   - okuma hızı (≤3 kelime/sn) ve sahne süresi (≥2,5 sn) sınırları;
   - toplam süre 15-20 sn;
   - güvenli alan: yazı kutuları sabitlenen payların dışına taşmıyor;
   - her videoda kaynak satırı, "Bilgisayar tahmini, tedavi değildir." ve onkosilico.me var;
   - kapı videosunda "elendi/eledi/eliminated" geçmiyor;
   - yazı tipinde Türkçe harflerin hepsi var;
   - çıktı mp4'ün boyutları 1080x1920 ve ses izi yok (ffmpeg kuruluysa; kurulu değilse bu denetim
     "atlandı" diye YAZILIR, sessizce geçmez).
   Süitin özet satırı tam şu biçimde olsun (koşucu böyle bekliyor): `GECEN: N   KALAN: 0`.
   Süiti `tests/hepsini_kostur.py` içindeki `plan()` listesine kaydet. **Testleri şöyle koş:**
   yalnız `test_video.py` ve `test_ogren.py`; tam paketi en fazla bir kez, commit'ten hemen önce.
   Koşmadığın şeyi "geçti" diye yazma.
5. Dosya yazarken satır sonunu **ölç ve aynısıyla yaz** (depoda karışık: çoğu LF). Yeni dosyalar LF.

---

## 3. İlk parti: üç video

Her biri için önce **yazıyı oku**, sahneleri ondan çıkar. Aşağıdakiler yalnızca iskelet; cümleleri
sen kurma, yazıdan kısalt.

| Seri | Yazı (dosya adı) | Başlık | Tek fikir |
|---|---|---|---|
| Öğren · 01 | `denizden-gelen-ilaclar` | Denizden ilaç çıkar mı? | Denizde bulunan moleküllerden onaylanmış ilaçlar var |
| Öğren · 02 | `hedef-protein-nedir` | Hedef protein nedir? | İlaç, vücutta belli bir proteine tutunarak etki eder |
| Öğren · 03 | `kan-beyin-bariyeri` | Kan-beyin bariyeri: beyne varmak neden bu kadar zor? | Beyin damarları çoğu molekülü geçirmez |

**Video 1 (denizden-gelen-ilaclar).** Açılış sorusu başlığın kısası. Sahneler: yazıda adı geçen
**onaylı ilaçlar** (yalnızca yazıdakiler). Yapı çizimi için SMILES **bellekten yazılmaz**: ChEMBL ya da
PubChem'den alınır ve molekül ağırlığıyla doğrulanır; ağ erişimi gerekiyorsa Arat'a sor, olmazsa
`A90_SORULAR.md`'ye yaz ve bu videoda yapı yerine yazıyla ilerle. Sayı: kütüphane büyüklüğü
(`egfr/interim/cmnpd_standardized.csv` satır sayısından). Kapanış: özet + "Öğren · 01".

**Video 2 (hedef-protein-nedir).** Gerçek veri: `egfr/docking/1M17.pdb` (EGFR, erlotinibli yapı) ve
`ligand_AQ4_crystal.sdf`. Cebin çevresindeki atomların gerçek koordinatlarını yavaşça **döndür**
(izdüşüm); protein soluk, ligand renkli. Alt yazı: PDB kimliği (1M17) ve "kristal yapıdaki ligand".
Başka protein ya da ligand UYDURMA.

**Video 3 (kan-beyin-bariyeri).** Gerçek veri: EGFR **örnek kütüphane** koşumunun kapı sayıları
(yaklaşık 200 → 139 → 110 diye ölçülmüştü; **yine de veriden oku**, `egfr/logs/` 02 özeti; değerler
farklıysa dosyadakini kullan). Sayaç animasyonu: kütüphane sayısı kapıdan geçenlere iner. Kareye sınır
notu: "200 moleküllük örnek kütüphane, <koşum tarihi>; tam kütüphane değil." Kapıyı anlatırken
**"elendi" yok**, "kuralı geçti/geçmedi, etiketlendi" var (bölüm 1, madde 9).

---

## 4. Yapılmayacaklar

- Ses, müzik, seslendirme; ses izi.
- Hesap açma, giriş, **yükleme/paylaşma**: videoları Arat kendisi yükleyecek.
- Yazı metnini, `ilk_yayin` ve `son_gozden_gecirme` tarihlerini değiştirmek.
- Üç videonun dışına çıkmak (diğer iki yazı ve uzun biçim sonraki iş).
- `DUZELTILECEKLER.md`, `DEVAM.md`, `YENILIK_DENETIMI.md` düzenlemek.

## 5. Bitince

1. `A90_YAPILAN.md`: ne yapıldı, hangi video hangi yazıdan, her sayı hangi dosyadan, ölçüm sonuçları
   (kontrast, süre, okuma hızı), neyin **denenmediği** (ör. videoların gerçek telefonda ve
   platformlarda nasıl göründüğü), sorular.
2. `A90_SORULAR.md` varsa Arat'a söyle.
3. Kendi dosyalarını commit et ve `git push` yap (Arat'ın kalıcı izni var). Commit mesajı sade Türkçe,
   "A90:" ile başlasın. mp4 ve senin olmayan dosyalar commit edilmez. Bulut oturumunda push engelliyse
   ("Cowork blocked") yapma, Arat'a söyle.
