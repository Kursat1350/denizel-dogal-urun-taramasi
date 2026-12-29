# DÜZELTİLECEKLER — kalıcı not defteri

**Bu dosya ne işe yarar:** Projede bulunan ama henüz kapatılmamış her eksik,
hata ve karar burada durur. Arat istediği bir oturumda "şu maddeyi düzelt"
diyebilir; her yeni oturum bu dosyayı okuyup nereden devam edeceğini bilir.

## Kurallar (her oturum uyar)

1. **Oturum başında** `DEVAM.md` ile birlikte bu dosya da okunur.
2. **Yeni bir eksik, hata ya da kendi aldığım karar** fark edilince, düzeltme
   istenmese bile buraya yazılır. Hiçbir şey sadece konuşmada kalmaz.
3. **Kapanan madde silinmez**: "KAPANDI (tarih)" ve ne yapıldığı yazılır,
   "Kapananlar" bölümüne taşınır.
4. Her madde sade dille yazılır: ne sorun, neden önemli, ne yapılacak.
6. **Arat = dış kullanıcı.** Bu proje hiçbir zaman Arat'ın kendi kullanımı için
   olmadı ve olmayacak. Arat ile dış kullanıcılar **birebir aynı deneyimi**
   yaşar. "Arat için ayrı yol / operatör için ayrı yol / benim koşumlarım için
   ayrı davranış" tasarlanmaz (bkz. A18). Bir özellik yalnızca dış kullanıcıya
   yetmiyorsa Arat'a da yetmiyordur.
7. **Her eşik ve filtrenin kaynağı gösterilir** (hangi makale/kural, hangi sayı).
   Kaynağı gösterilemeyen bir eşik eşik sayılmaz. Hiçbir filtre bir molekülü
   sessizce kaybettirmez: ne olduysa molekül başına görünür.
5. Kodu değiştiren her karar Arat'a **atlanmadan, ayrıntılı** anlatılır.
   (Arat 18 Aralık 2026'da bunu açıkça istedi: özellikle ADMET/Lipinski gibi
   projenin çekirdeğini ilgilendiren kısımlar tek cümleye sıkıştırılmaz.)

Öncelik: **YÜKSEK** = amaca doğrudan dokunuyor, **ORTA** = sonucu etkileyebilir,
**DÜŞÜK** = kolaylık / isteğe bağlı.

---

## A. AÇIK MADDELER

### A1. AChE ve MAO-B sitede ana hedef gibi görünüyor — KAPANDI (18 Aralık 2026) — YÜKSEK
- **Sorun:** Bu iki hedef (Alzheimer ve Parkinson ilaç hedefleri) şu an
  yalnızca glioblastoma adaylarının **yan etki kontrolü** için var. Ama 17
  Aralık'ta site yayınlanırken beş hedefin hepsi kapak sayfasına eşit
  listelendi; site amaçtan sapmış görünüyor. (Arat bunu sormadı, ben
  açıklarken bulundu; ilk günden bu listede.)
- **Arat'ın açıklaması (18 Aralık 2026):** İlk amaç **glioblastoma için çalışan
  bir araç**. İleride filtreler ekleyip çıkararak başka kanserler ve
  Parkinson/Alzheimer için de kullanılabilsin. Yani AChE ve MAO-B
  **silinmeyecek**; bugün "yan hedef", ileride başka bir hastalık
  profilinin "ana hedefi" olabilir (bkz. A19).
- **Arat'ın seçimi (18 Aralık 2026):** (1) kapakta **"Ana hedefler"** ve
  **"Güvenlik taraması (yan hedefler)"** diye ayırmak. (Öteki iki seçenek —
  kapaktan kaldırmak, katalogdan çıkarmak — seçilmedi.)
- **Yapıldı:** `src/kapak.py` iki başlık basıyor; ayrım `config.YAN_HEDEFLER`
  listesinden geliyor (yan hedef işaretlemesiyle **aynı** liste, tek
  doğruluk kaynağı). Hiçbir koşum gizlenmedi, hiçbir sayfa kaldırılmadı,
  hiçbir sayı değişmedi. Yan hedef tablosunun üstünde "bu hedeflerde ilaç
  aranmadı" yazıyor. A19'da bu ikisi başka bir profilin ana hedefi olursa
  yalnızca `YAN_HEDEFLER` değişecek, `kapak.py` değişmeyecek.
- **Testler:** yeni süit `tests/test_kapak.py` (36 denetim) — `kapak.py`'nin
  o güne kadar hiç testi yoktu. `docs/index.html` yeniden üretildi; canlı
  sayfaya tarayıcıda bakıldı. Ayrıntı: `DEVAM.md` §2.18.

### A89. DEVAM.md tek seferde okunamayacak kadar büyüdü ve giriş kısmı eskidi — AÇIK (29 Aralık 2026) — DÜŞÜK

- **Sorun:** `DEVAM.md` 7919 satır (yaklaşık 457 KB); bir oturum tamamını tek seferde okuyamıyor. Baştaki tarih 26 Aralık ve süit sayısı 42 diyor (`A84_YAPILAN.md` kaydında 44 süit); "4. SIRADAKİ İŞLER" 17 Aralık'tan kalma.
- **Ne yapılacak:** kısa bir güncel durum bölümü başa, eski oturum anlatıları ayrı bir arşiv dosyasına. Belgeyi bölmek Arat'ın onayını ister.

### A81. Stereo: kenetlemeye giren her molekülün stereo durumu görünür olsun — KOD YAZILDI, TEK KARAR ARAT'TA — ORTA

- **Durum:** AÇIK ama **1., 2. ve 3. adım BİTTİ** (26 Aralık 2026, kod oturumu). Geriye yalnızca 4. adımdaki **Arat'ın kararı** kaldı: belirsiz stereolu moleküle birden çok izomer koşulsun mu?
- **26 ARALIK 2026'DA YAPILAN (kod oturumu).**
  - **1. adım — ÖLÇÜLDÜ** (`olcumler/a81_stereo_sayimi.py`, yeni betik, projenin kendi işlevleriyle). 4206 standartlaştırılmış molekülde **1319'unda (%31,36)** en az bir belirtilmemiş stereo ögesi var: 21657 atom merkezinin **3693'ü**, 4154 çift bağın **51'i** belirtilmemiş; 261 molekülde hiç stereo ögesi yok. ML havuzlarında (hedef başına 20 aday): ache 4, egfr 6, maob 2, met 7, vegfr2 7 molekül. **Sayı küçük olmadığı için madde etiket düzeyinde kapanmadı, iş yapıldı.**
  - RDKit çağrısı doğrulandı: `Chem.FindPotentialStereo` kullanıldı, çünkü atomu da bağı da (E/Z) tek çağrıda veriyor. Atom tarafında `CalcNumUnspecifiedAtomStereoCenters` ile 4206 molekülün 4206'sında birebir aynı çıktı. TOPLAM sayıda `CalcNumAtomStereoCenters` üç molekülde (CMNPD19627, CMNPD19628, CMNPD14674 — simetrik disülfür makrosiklikleri) sıfır diyor, bu yüzden "ikisi aynı" diye yazılmadı.
  - **2. adım — ETİKET KONDU.** `common.stereo_durumu()` / `_stereo_say()` molekül başına dört sayı veriyor; `descriptors()` onları yazıyor (etiket aşama 1-3 tablolarına oradan giriyor). Ligand defterinde `stereo_notu` sütunu ("stereo BELİRSİZ: 2/5 merkez"). Okunamayan SMILES'ta değer **-1 = "bakılamadı"**, **0 = "bakıldı, temiz"**; ikisi ayrı (E3). Defterin kendi hesabı da var: boru hattının sütunu yoksa (eski koşum) SMILES'tan hesaplıyor. **HİÇBİR MOLEKÜL ELENMİYOR.**
  - **3. adım — POZ DENETİMİ KONDU.** `common.poz_stereo_denetimi()` pozun stereosunu, girdide **belirtilmiş** merkezler bakımından karşılaştırıyor (belirtilmemiş merkez kasıtlı olarak dışarıda: orada poz zaten kendiliğinden bir yön seçmiştir, "değişti" demek yanlış alarm olurdu). Aşama 4 en iyi pozu, `poz_ciktilari.py` sitedeki her pozu denetliyor; sonuç `docking_results.csv`de `poz_stereo` sütunu, SDF alanı ve aşama 4 özetinde dağılım olarak duruyor. Stereosu değişen poz **atılmıyor, işaretleniyor** ve konsola uyarı basılıyor.
  - **Poz denetimi ÖLÇÜLDÜ:** beş yayın koşumunda `docking_poses_best.sdf` 104 poz (83 korundu, 21 girdide belirtilmemiş), `docking_poses_top3.sdf` 312 poz (249 korundu, 63 girdide belirtilmemiş); **0 değişti, 0 bakılamadı**. Yani dönüşüm yolu bugün stereoyu koruyor; denetim bir onarım değil, **nöbetçi**.
  - **Sayfada:** "Her ligandın akıbeti" bölümünde kaç ligandda belirsiz stereo olduğunu ve bunun **eleme sebebi olmadığını** yazan bir paragraf; poz denetimi koşmuşsa korunan/değişen sayısı, koşmamışsa bunu açıkça söyleyen bir cümle. Üçünün de İngilizcesi `src/sayfa_ingilizce.py`de, sözlük yeniden üretildi.
  - **Kendi yazdığım iki kusur, kendi testim yakaladı:** (1) poz stereosu yalnızca "yerleştirildi, raporda yok" dalında yazılıyordu, yani **ilk-10'a giren** ligandlarınki görünmüyordu; (2) boş hücre pandas'ta NaN geliyor ve `NaN or "bakilmadi"` NaN döndürüyor (NaN Python'da DOĞRU sayılır), yani korumak istediğim "bakılmadı / temiz" ayrımı tam orada kayboluyordu. İkisi de düzeltildi, ikisi için de denetim yazıldı.
  - **Testler:** `tests/test_asama45.py` 68 → 91 denetim, `tests/test_defter.py` 69 → 84 denetim.
- **Sorun:** Denizel ürünler stereo merkez bakımından zengin. Kodda baktığım yerler:
  - `src/common.py` standartlaştırırken stereoyu koruyor (`isomericSmiles=True`) ve 3B konformer üretirken kiralliği zorluyor (`enforceChirality = True`). Bu iki şey yolunda.
  - `StereoCenters` yalnızca bir tanımlayıcı sütun olarak hesaplanıyor; `src/` altında başka hiçbir yerde kullanılmıyor.
  - "Belirtilmemiş stereo merkezi" sayan bir yer ya da yerleştirme pozunun girdideki stereoyu koruyup korumadığını denetleyen bir yer **bulamadım** (`src/` altında stereo/chiral aramasında bunlardan başkası çıkmadı; `04_docking.py`'de hiç yok).
  - Olası tehlike: SMILES'ta bir stereo merkezi belirtilmemişse konformer üretimi o merkez için kendiliğinden bir yön seçer; molekül, hiçbir etiket taşımadan, keyfi bir stereoizomer olarak yerleştirilir. **Bunun kaç molekülde olduğu ÖLÇÜLMEDİ.** Kayıp, projenin "hiçbir şey sessizce kaybolmaz" ilkesine (kural 7) aykırı bir türden olabilir.
  - Aynı kusurun BBB tarafındaki ikizi A44'te zaten bulundu (Morgan parmak izi stereoizomerleri ayırt edemiyor; %97,09 tavanı bundan çıktı). Kenetleme tarafında benzeri denetlenmedi.
- **Ne yapılacaktı (kod işi), sırayla — 1-3 YAPILDI, 4 ARAT'TA:**
  1. **Önce ölç, karar bu sayıdan çıksın.** 4206 standartlaştırılmış molekülde ve her hedefin ML havuzunda kaç molekülün belirtilmemiş stereo merkezi var? (RDKit'te belirtilmemiş merkezleri sayan çağrı sürümde doğrulanacak; bildiğim adaylar `CalcNumUnspecifiedAtomStereoCenters` ve `FindMolChiralCenters(includeUnassigned=True)`.) Sayı çok küçükse madde etiket düzeyinde kapanır.
  2. **Etiket:** ligand defterine "stereo belirsiz: N merkez" alanı; sayfa yalnızca bilgi verir. **Elemez, etiketler.** "Bakılmadı" ile "bakıldı, temiz" ayrı yazılır (E3 ilkesi).
  3. **Poz denetimi:** yerleştirme çıktısı RDKit'e çevrilirken (`pdbqt_to_rdkit`, `template_smiles` ile) girdinin stereosu korunuyor mu, poz başına karşılaştır. Korunmuyorsa poz "stereo değişti" diye işaretlenir, sıralamaya sessizce girmez.
  4. **Karar gerektiren kısım (Arat):** belirsiz stereolu moleküle birden çok izomer koşulsun mu? Süre katlanır, o yüzden A20 mantığıyla isteğe bağlı olmalı. Önce 1. adımın sayısı görülsün.
- **Kaynak:** `YENILIK_DENETIMI.md` F8 (Dock2MD'nin stereo/E-Z denetimi; **Dock2MD'nin özellik listesi makaleden değil, GitHub sayfasının özetinden alındı**, tam metin okunmadı) ve A44.
- **Testler:** yalnızca değişen yere ait süitler (CLAUDE.md kuralı); tam paket en fazla bir kez, commit'ten hemen önce.
- **Bağlantılı:** A44, A22/A23, A20, `YENILIK_DENETIMI.md` E3.

### A82. Konsensüse üçüncü bir skor (Vinardo) — ÖNCE ÖLÇÜLECEK, KARAR ARAT'TA (Y3 SONRASI) — ORTA

- **Durum:** AÇIK, karar bekliyor. Kod yazılmayacak; önce Y3 (GNINA'nın iki ölçüsü ayrışıyor) karara bağlanmalı. (26 Aralık 2026, yenilik denetimi F2'den çıktı.)
- **Bugünkü durum (`src/config.py`, `CONSENSUS_COMPONENTS`):** konsensüs beş bileşenin ağırlıklı Z-skoru ortalaması: `aktivite_tahmini` 1,0 · `vina_affinity` 1,0 · `gnina_CNNscore` 1,0 · `gnina_CNNaffinity` 1,0 · `bbb_composite` 0,5. Yani yerleştirmeden gelen üç bileşenden **ikisi aynı yapay zekâ ağından (GNINA CNN) çıkıyor**, yalnız biri Vina. Denetimde "iki ayak üstünde (Vina + GNINA)" demiştim; daha doğrusu: bir Vina ayağı, bir CNN ayağı (iki çıktısıyla). `ca9`/`ca2`'de CNNaffinity'nin yanlış pozu üste koyduğu ölçülmüştü (A50, Y3).
- **Fikir:** GNINA zaten `--score_only` ile çağrılıyor (`src/05_rescoring.py`). GNINA'nın belgelerinde Vinardo'yu seçen bir `--scoring` seçeneği var diye biliyorum; **kurduğumuz sürümde doğrulanmadı.** CNN'siz çağrı (`--cnn_scoring none`) ucuz olmalı, ama **süre ÖLÇÜLMEDİ.** (Denetim notunda "LinF9'u da taşıyor" demiştim; LinF9'un GNINA'da olduğunu doğrulamadım, o iddiayı geri alıyorum.)
- **Dürüst çekince:** Vinardo aynı Vina pozunu başka bir formülle puanlar. Vina ile çok yüksek korele çıkarsa "üçüncü ayak" olmaz, Vina'nın gölgesi olur ve konsensüse bağımsız kanıt katmaz. Bu yüzden ilk iş ölçmek: elimizdeki beş yayın koşumunun pozlarını Vinardo ile yeniden puanla; Vina ile ilişkisine ve sıralamayı ne kadar oynattığına bak. "Çok yüksek korelasyon"un sınırı ölçümden ÖNCE yazılsın (kural 7: kaynağı olmayan eşik eşik değildir).
- **Karar gerekiyor (Arat):**
  1. Y3: CNNaffinity konsensüste kalacak mı? (Cevap, üçüncü skora ne kadar ihtiyaç olduğunu değiştirir.)
  2. Yeni skor **ana koşuma** mı girsin (yayındaki bütün sıralar değişir, eski sonuçlarla kıyaslanamaz) yoksa A71'in **ek analizi** mi olsun?
  3. Ağırlığı kaç olsun?
- **Değişmeyecek:** hedefler arası kıyas yalnızca `ref_delta` ile (Vina'nın kcal/mol referansı). Vinardo'nun ham değeri hedefler arasında karşılaştırılmaz.
- **Kaynak:** `YENILIK_DENETIMI.md` F2 (DockM8: çok sayıda skorlama fonksiyonu ve birkaç konsensüs yöntemi; tam metin okundu).
- **Bağlantılı:** A50, A70/A71 (CNN eklemenin konsensüste CNN payını ≈%44'e çıkardığı ölçümü), Y3.

### A83. Künye: makine okunur künye ZATEN var (`site/veri.json`); eksik alanları bul ve tamamla — KOD YAZILDI, TEK KARAR ARAT'TA — DÜŞÜK

- **Durum:** AÇIK ama **tarama ve ekleme BİTTİ** (26 Aralık 2026, kod oturumu). Geriye iki şey kaldı ve ikisi de karar: (a) atıf metni — Y8'e bağlı, kasıtlı yapılmadı; (b) commit kimliği / sha256 / dosya adının **sayfada** da görünmesi — bunun için çeviri anahtarı mekanizmasının değişmesi gerekiyor, aşağıda.
- **26 ARALIK 2026'DA YAPILAN (kod oturumu).**
  - **Künye alan alan tarandı.** VARDI: Vina sürümü. YOKTU: GNINA sürümü, OpenBabel sürümü, tohumlar, girdi kütüphanesinin özeti, deponun git sürümü, atıf metni.
  - **Maddedeki iki "bakılmadı" kalemi aslında kayıtlıymış, yalnızca künye okumuyormuş:** tohum her aşama özetinde `_seed` olarak, Vina'nınki aşama 4 özetinde `seed` olarak duruyordu; girdi dosyasının adı, boyutu ve **sha256'nın ilk 16 hanesi** aşama 1 özetinde duruyordu. Yani iş "kaydet" değil "künyeye bağla"ymış; bağlandı.
  - **Gerçekten eksik olan ikisi yazıldı.** `common.arac_surumu()` yeni: dış aracın sürüm satırını `--version` → `-V` → `--help` zinciriyle ve **rc == 0 şartıyla** okuyor (o şart `00_setup.py`de gerçek bir hatayı yakalamıştı: GNINA'nın bağlayıcı hatası "sürüm" diye kaydediliyordu). Sürüm sorusu `package_versions()` içinde SORULMUYOR — o her özet yazımında koşuyor ve üç alt süreç açmak aşamaları yavaşlatırdı; bunun yerine aracı **gerçekten kullanan** aşama yazıyor: obabel → aşama 4, gnina → aşama 5. Böylece künye, sayfayı üreten makinenin değil **koşumun** araçlarını anlatıyor (aynı tuzağa "Koşum platformu" alanında düşülmüştü).
  - `common.depo_surumu()` yeni: kodun git commit'i + çalışma ağacı temiz miydi. `write_summary` her özete `_depo` olarak basıyor (süreç başına tek git çağrısı, önbellekli). **İzlenmeyen dosyalar kirli sayılmıyor:** koşum çıktıları ve girdi kütüphanesi depoda değil, her koşumda "kirli" yazmak bilgi taşımazdı.
  - **Künyeye eklenen alanlar:** `tohumlar`, `girdi_kunyesi` (dosya, bayt, sha256_16, molekül), `depo_surumu`, `obabel_surum`, `gnina_surum`, `atif_metni` (kasıtlı `None`). Hepsi koşumun kendi özetinden; eski koşumda alan yoksa `None` — bugünkü makinenin değeri YAZILMIYOR.
  - **DÜRÜSTÇE DOĞRULANMAYAN:** `arac_surumu()`nun mekanizması `git --version` ile doğrulandı, ama **vina/gnina/obabel ile doğrulanmadı** — bu makinede üçü de kurulu değil (`bin/` altındaki iki dosya Linux ikilisi, Windows'ta çalışmıyor). Kurulu olmayanda "YOK", çalıştırılamayanda "bilinmiyor" döndüğü ölçüldü; gerçek sürüm satırı ancak araçların kurulu olduğu bir koşumda görülecek.
  - **Sayfadaki insan okunur künyeye yalnızca İKİ satır eklendi** ("Rastgelelik tohumu", "Kodun çalışma ağacı"). **KARAR GEREKİYOR (Arat):** commit kimliği, sha256 ve girdi dosyasının adı sayfada da görünsün mü? Sebep: künye satırının **değeri de** çeviri anahtarı alıyor ve anahtar metnin kendisinden hesaplanıyor; değerinde koşuma göre değişen bir **metin** olan satır her koşumda başka bir anahtar üretir, sözlükte karşılığı olamaz ve İngilizce sayfada Türkçe kalır (`tests/test_sayfa_dili.py` bunu yakalar). Çözümü `sayfa_dili.SAYI` "tanıtıcı" kuralının onaltılık kimlikleri de kapsaması, ama o desenin **ikizi `docs/dil.js` içinde** (ikisi aynı anahtarı hesaplamak zorunda, test bunu sınıyor) ve ölçüldü: desen değişirse yayındaki bir çeviri satırının anahtarı da değişir (`doi:.../acs.molpharmaceut.8b00742` geçen kaynakça cümlesi), yani eski anahtarın da sözlükte tutulması gerekir. İki dosyayı birden ve yayındaki bir anahtarı ilgilendirdiği için karar Arat'ta.
  - **Testler:** `tests/test_asama7.py` 382 → 399 denetim, `tests/test_asama45.py` içinde A83 bölümü (6 denetim).
- **Düzeltme:** Denetim defteri F6'da "koşumun yanında tek dosya yok" diyordu. Bu aşırıydı. `src/07_yayinla.py` içindeki `koken_bilgisi()` her aşamanın özet dosyasından künyeyi toplayıp `site/veri.json` içine `kunye` olarak yazıyor, ve dosyanın kendi başlığı onu "atıf/yeniden kullanım için, makine okunur" diye tanımlıyor. Yani iş "dosya yok" değil, **"içindeki alanlar yeterli mi"**.
- **Doğrulanmış bir boşluk:** `common.package_versions()` Python paketlerinin sürümünü yazıyor, ama `vina`, `gnina` ve `obabel` için yalnızca **dosya yolunu** yazıyor, sürümü değil. (`koken_bilgisi()` açıklaması Vina sürümünün aşama 4 özetinden okunduğunu söylüyor; GNINA ve OpenBabel için bir sürüm kaydı bulup bulmadığımı **doğrulamadım**, kod oturumu bakacak.)
- **Bakılmadı (kod oturumu tarayacak):** künyede tohumlar (seed), girdi kütüphanesinin sürümü/özeti (CMNPD sürümü), deponun git sürümü ve atıf metni var mı yok mu.
- **Ne yapılacaktı (kod işi):** (1) `veri.json` künyesini alan alan tara ve yukarıdakilere "var / yok" yaz — **YAPILDI**; (2) eksik olanları künyeye ekle (araç sürümleri için `vina --version` benzeri çağrı; her araçta çalıştığı doğrulanacak) — **EKLENDİ, ama araçların kendisiyle doğrulanamadı: bu makinede üçü de kurulu değil**; (3) atıf metni makale çıkınca anlamlı olur, **Y8 kararına bağlı**, şimdilik yapılmaz — **YAPILMADI, kasıtlı** (`atif_metni: None`).
- **Kaynak:** `YENILIK_DENETIMI.md` F6 (Dock2MD'nin `run_manifest.json` ve `PROVENANCE.md` dosyaları; **özellik listesi GitHub sayfasından, makaleden değil**).
- **Bağlantılı:** A44, A22 (künyenin sitedeki hâli), A71 (künye satırı), Y8.

### A90. Öğren yazılarından kısa, sessiz, ekran yazılı videolar — GÖREV DOSYASI HAZIR, KOD OTURUMUNDA YAPILACAK (29 Aralık 2026) — ORTA

- **Durum:** AÇIK. Arat bunu bir Opus 5.6 oturumuna yaptıracak. **Kod yazılmadı.** Görev dosyası `A90_VIDEO_GOREVI.md` (kendi kendine yeten, A86 ile aynı yöntem). İlk parti üç video: `denizden-gelen-ilaclar`, `hedef-protein-nedir`, `kan-beyin-bariyeri`.
- **Arat'ın kararları (29 Aralık):** sesli anlatım yok, anlatım ekran yazısıyla; müziği düz oturum halledecek (bu görevde ses izi yok, müzik aranmaz, indirilmez); yedi örnek reelden çıkarılan biçim (`YENILIK_DENETIMI.md` D10): dikey, 15-20 sn, soruyla açılış, sahne başına tek fikir, sonda özet + paylaşım çağrısı + seri kimliği. Videolar Türkçe ve İngilizce çıkar (İngilizce yazılar onaylanana kadar `_ONAYSIZ`).
- **Doğrulanan ortam (29 Aralık):** matplotlib, Pillow, numpy, rdkit var; moviepy, imageio, cv2 yok; **ffmpeg yok.** Kurulum (`imageio-ffmpeg`) için oturum Arat'a soracak.
- **Açık / sonra:** müzik seçimi ve lisansı (bende; platformların müzik kuralları okunmadı); diğer iki yazının videosu; uzun (40-60 sn) biçim; platform güvenli alan ölçüleri (görev dosyasında tahmin olarak yazıldı).
- **Bağlantılı:** A86, A88, Y12, D10.

### A88. Site tamamen iki dilli: yazı gövdeleri de İngilizce olacak; yeni yazı kuralları — KOD OTURUMUNDA YAPILACAK, ARAT İSTEDİ (28 Aralık 2026) — ORTA

- **Durum:** AÇIK. Arat 28 Aralık 06:06: "sitenin tamamının İngilizcesi de olacak, yazı gövdelerini de çevir." `A84_SORULAR.md` soru 3 böylece B seçeneğiyle (ayrı dosya) KAPANDI. Sıra: **A86'dan sonra** (görseller önce; İngilizce sayfalar da görsel satırlarını taşıyacak). A87 bağımsız, önce yapılır.
- **Yapıldı (düz oturum, 28 Aralık, kod yazılmadı):** beş yazının İngilizce çevirisi `yazilar/en/<aynı-ad>.md` altına yazıldı, hepsi `taslak: evet`: Arat gözden geçirip onaylamadan yayına çıkmaz (kural: Arat okuyup onaylamadan `taslak: hayir` olmaz). Kaynak künyeleri ve numaraları aynı; yazar kısmı "et al." / "and". Üretici `yazilar/` klasörünü alt klasörsüz tarıyor (`ogren.py`, `hepsini_oku`), bu yüzden `yazilar/en/` bugünkü üretimi bozmuyor: `test_ogren` 80/80 geçti, beş dosya `yazi_oku` ile hatasız okundu. Çeviriyi tam site üretimiyle (`kapak.py`) denemedim.
- **Çeviri notları (Arat karar versin):** (1) Türkçe metin brentuksimab vedotin satırında ve özette "deniz salyangozu, deniz tavşanı" diyor. Deniz tavşanı (sea hare) bilimsel olarak bir deniz sümüklüsü sayılıyor; İngilizcesi birebir "a sea snail, the sea hare" yapıldı. İstersen iki dilde de "deniz tavşanı (bir deniz sümüklüsü)" yapılır. (2) Sayılar İngilizce biçime çevrildi (57,4 → 57.4%, 1.578 → 1,578). (3) Yazı içi bağlar aynı kaldı (`kan-beyin-bariyeri.html`, `../sonuclar.html`); İngilizce sayfada nereye gidecekleri aşağıdaki yönteme bağlı. (4) Çeviriyi yazan ben; İngilizceyi Arat gözden geçirecek (A72'deki anlaşma: "İngilizceyi ben yazıyorum, o gözden geçirecek").
- **Ne yapılacak (kod işi):**
  1. Üretici, `yazilar/en/<ad>.md` varsa ve `taslak: hayir` ise İngilizce gövdeyi de sayfaya koysun; yoksa ya da taslaksa bugünkü "şimdilik yalnızca Türkçe" notu kalsın.
  2. **Varsayılan yöntem (Arat değiştirebilir):** aynı adres, sayfada iki gövde (Türkçe ve İngilizce), dil düğmesi hangisinin görüneceğini seçsin. Sitede `.tr`/`.en` kalıbı (`ana-bag`) zaten böyle çalışıyor; betik kapalıyken Türkçe görünür, `file://` açılışı bozulmaz. Eksisi: İngilizce metin arama motorunda ayrı adres olarak çıkmaz. İngilizce aramadan trafik istenirse sonra ayrı adres (`/ogren/en/...` ve `hreflang`) düşünülür.
  3. Yazı listesi, girişteki "Son yazılar", sayfa başlığı ve arama özeti (`description`) İngilizce kipte İngilizce başlık ve özeti kullansın.
  4. Görseller: İngilizce yazıda görsel satırları, A86'nın `src/ogren_gorselleri.py --dil en` çıktısını ve İngilizce alt yazıyı göstersin.
  5. `tests/test_ogren.py`: İngilizcesi olan yazıda kaynak numaraları, bağlar ve görsel sayısı Türkçedekiyle aynı; İngilizce taslak yayına çıkmıyor.
- **Yeni yazı kuralları (Arat, 28 Aralık, ilki kesin; ikincisi benim önerim):** (a) bundan sonra yazılan HER yazıda görsel olacak: üretici, `taslak: hayir` olan yazıda hiç görsel yoksa HATA versin (taslakta serbest), `yazilar/_SABLON.md` bunu söylesin. (b) Öneri: her yazının İngilizcesi yazının kendisiyle birlikte hazırlansın (`yazilar/en/`); İngilizcesi yoksa üretici UYARI yazsın (hata değil).
- **Bağlantılı:** A84, A86, A72, Y12.

### A86. "Öğren" yazılarının görselleri eksik — KOD OTURUMUNDA YAPILACAK, GÖREV DOSYASI HAZIR (28 Aralık 2026) — ORTA

- **Durum:** AÇIK. Beş yayındaki yazıda hiç görsel yok (`docs/ogren/*.html` içinde `<img>` sayısı sıfır). Arat 28 Aralık'ta "yazıları yazdırdım ama görselleri eksik oldu" dedi ve bunu bir Opus 5.6 oturumuna yaptıracak. **Kod yazılmadı.** Görev dosyası `A86_GORSEL_GOREVI.md` (kendi kendine yeten; projenin geri kalanını okutmadan çalışsın diye yazıldı).
- **Plan:** dokuz görsel. Altı zorunlu: kan-beyin bariyeri kapısı hunisi, Lipinski dört özelliğinin dağılımı, Vina skor dağılımı (erlotinib çizgisiyle), yeniden yerleştirme sınavı (1,48 Å ve 2 Å sınırı), dört deniz kökenli ilacın yapısı (sitarabin, trabektedin, eribulin, halikondrin B), EGFR cebinin üç boyutlu görüntüsü (PDB 1M17, erlotinib). Üç isteğe bağlı şema (EGFR sinyali, bariyer duvarı, ADMET durum şeridi): Arat onaylamadığı için ayrı commit'te.
- **Kurallar (Arat'ın):** görseller gerçek veriden; yapay zekâyla molekül resmi yok; dışarıdan resim yok. SMILES bellekten yazılmaz, ChEMBL/PubChem'den alınır ve molekül ağırlığıyla doğrulanır. Sayılar elle yazılmaz, koşum dosyalarından okunur. Yazının kelimeleri ve tarihleri değişmez.
- **Önemli bulgu (ölçüldü, 28 Aralık):** sitedeki EGFR örneği **CMNPD'den 200 moleküllük örnek kütüphane** koşumu (23 Aralık 2026; 200 → bariyer kuralı 139 → yapay öğrenme eşiği 110; 21 aday), tam 4206 değil (tam boy yedek `egfr/_yedek_tam_4206/`). Yazılardaki "bizim taradığımız liste" cümlesi CMNPD'ye gönderiyor. Görsellerin alt yazısı hangi koşumdan geldiğini açıkça yazacak. Eski `docs/egfr/figures/*.png` dosyaları kullanılmayacak (başka koşumdan olabilir, sabit renkli).
- **Bilinen risk:** `<img>` içindeki resim sekiz temanın renk değişkenlerini göremez; görsel tuval kartına konacak, tema okunurluğu açık, koyu ve yüksek karşıtlıkta ölçülecek. Bir görsel yazıdaki onaylı bir cümleyle çelişirse (örneğin Lipinski'ye uyan moleküller "çoğu" değilse) görsel yazıya eklenmez, soru `A86_SORULAR.md`'ye yazılır.
- **Yeni kural (Arat, 28 Aralık):** bundan sonraki HER yazıda görsel olacak. Görsel betiği yeni görsel eklemeyi kolaylaştıracak biçimde kurulacak; üreticinin "yayındaki yazıda görsel yoksa HATA" denetimi **A88**'de.
- **İki dil:** site İngilizce de olacağı için (A88) görsel betiği Türkçe ve İngilizce metin sözlüğü tutacak (`--dil tr|en`); bu görevde yalnız Türkçe çıktı depoya girer, İngilizce çıktıyı A88 üretir. Görev dosyası buna göre güncellendi (28 Aralık, 06:xx; Opus oturumu daha eski bir kopyayı aldıysa güncel dosyayı yeniden vermek gerekir).
- **Bağlantılı:** A84, A88, A61 (3B görüntüleyici), A72 (iki dil).

### A87. Yayındaki VEGFR2 sayfası eski Veber metniyle duruyor, kendi kendiyle çelişiyor — KOD OTURUMUNDA YAPILACAK, ARAT İSTEDİ (28 Aralık 2026) — ORTA

- **Durum:** AÇIK. Arat 28 Aralık'ta "VEGFR2 problemini kod oturumunda çözelim, durmasın" dedi: **bir sonraki kod oturumunun ilk işi.** Kaynak: `A84_YAPILAN.md` ("Veber satırı düzeltildi"). Kod oturumu 27 Aralık'ta `src/07_yayinla.py` ve `src/filtreler.py` metinlerini düzeltti: beyin dışı hedefte eleyen kapı Lipinski ile Veber'in İKİSİDİR. Ama yayında duran VEGFR2 sayfası yeniden üretilmediği için hâlâ hem "eleyen kapı Lipinski+Veber" hem de "Lipinski ve Veber hiçbir molekülü elemedi" yazıyor.
- **Neden açık:** düzelmesi için o hedefin yeniden koşulup yayınlanması gerekiyor (kod oturumu yapmadı). Kapının kendisi, eşikler ve hangi molekülün elendiği DEĞİŞMEDİ; yalnızca sayfadaki cümle yanlış.
- **Bakılmadı:** aynı çelişki, kapısı beyin dışı olan başka yayın sayfasında da var mı (c-MET, AChE, MAO-B kapı modları bu oturumda okunmadı).
- **Yol (kod oturumu seçer):** önce yalnızca sayfa metninin yeniden üretilmesi yeterli mi bakılsın (üretici `veri.json`'dan çalışıyorsa koşum gerekmeyebilir; bu **bakılmadı**). Yeni bir docking koşumu gerekirse Arat'a söylenir (zaman ve maliyet). Aynı çelişkinin başka yayın sayfasında olup olmadığı da bakılsın.
- **Bağlantılı:** A64, A24, A84.

### A84. Ana sayfa içerik merkezine dönüşsün: "Öğren" bölümü + her sayfada "Molekülünü tara" düğmesi; sonuçlar ayrı sayfaya — KOD İŞİ BİTTİ (27 Aralık 2026); KALANLAR A86, A87 VE ARAT'IN KARARLARI — ORTA

- **Durum (28 Aralık 2026, düz oturum, kod yazılmadı): KOD İŞİ BİTTİ ve yayında.** 27 Aralık'ta bir kod oturumu beş aşamayı yaptı: yeni giriş sayfası (kısa tanıtım, iki kapı, molekülün yolu, hedef listesi), eski ana sayfanın `sonuclar.html` adresine taşınması (eski `/egfr/` ve `/#egfr` adresleri yeni yere yönleniyor), "Öğren" yazı üreticisi (`src/ogren.py`, yazılar `yazilar/*.md`) ve beş yazılık "Bir adayın yolu" serisi, `sitemap.xml` ve `robots.txt`, yazının altında canlı örnek bağlantısı, sonuç ve araç sayfalarında "Ana sayfa" bağı. Ayrıntı: `A84_YAPILAN.md`, `A84_SORULAR.md`. Bu oturumda doğrulananlar: `test_ogren` (80 kontrol) ve `test_ana_sayfa` (119) geçti; beş yazı sayfasında kaynak, yapay zekâ satırı ve "tedavi değildir" uyarısı var; sitemap'te 9 adres; `hesapla.html`ın aracı değişmedi. **Doğrulanmadı:** tam test paketi (kod oturumu 44 süitin 44'ünün geçtiğini yazdı; bu oturumda koşulmadı) ve canlı sitenin ekranda görünüşü.
- **A84'ten geriye kalanlar:** (1) yazılarda HİÇ görsel yok: **A86**. (2) Yayındaki VEGFR2 sayfası eski Veber metniyle duruyor: **A87**. (3) `A84_SORULAR.md` soru 3 (yazı gövdeleri İngilizce olsun mu): KAPANDI (Arat, 28 Aralık): site tamamen iki dilli olacak, yazı gövdeleri DE çevrilecek (B seçeneği, ayrı dosya); iş **A88**. (4) Soru 2 (araç sayfası aramada çıksın mı) 27 Aralık'ta Arat'ın kararıyla B'ye çevrildi (araç aramaya açıldı); `A84_SORULAR.md` ve `A84_YAPILAN.md` bunu hâlâ "gizli" / "hiç değişmedi" diye yazıyor, eskidir. (5) Dört varsayılan karar (Öğren adı, önce Türkçe, her yazıda kaynak/tarih/yapay zekâ satırı, ayrı Sonuçlar sayfası) uygulandı ve Arat 28 Aralık'ta hepsini onayladı (ikincisi, "önce Türkçe", aynı gün yerini "İngilizce de olacak" kararına bıraktı). (6) Serinin sonrası: hangi konular, hangi sırayla (`YENILIK_DENETIMI.md` Y12 ve D8'deki konu listesi taslağı) Arat'ın cevabını bekliyor. Sosyal medya planı 28 Aralık'ta kararlaştı: `YENILIK_DENETIMI.md` Y12. (7) Yazılar `taslak: hayir`; Arat beşini okuyup 27 Aralık'ta onayladı.
- **Arat'ın kararları (28 Aralık 2026, 06:06, düz oturum):** (1) Sitenin TAMAMI İngilizce de olacak, **yazı gövdeleri dahil**: iş **A88**; beş yazının İngilizce çevirisi taslak olarak yazıldı (`yazilar/en/`). (2) Bundan sonra yazılacak **her yazıda görsel olacak**: **A86** ve **A88**'e yazıldı. (3) **A87 (VEGFR2) kod oturumunda çözülsün, beklemesin.** (4) Sosyal medya planı (dört platform, yazı başına bir kısa video, YouTube'da uzun videolar): `YENILIK_DENETIMI.md` Y12. (5) Dört varsayılan karar onaylandı.
- **Önceki durum (27 Aralık, ilk yazı):** düz oturumda konuşuldu ve deftere alındı. Kaynak: `YENILIK_DENETIMI.md` Y12 (karar ve gerekçe) ve D7 (benzer siteler).
- **İstek (Arat):** onkosilico.me ana sayfası "boşa duruyor", çünkü araç sayfası zaten her şeyi açıklıyor. Site, Evrim Ağacı gibi ama dar: moleküler düzeyde biyoinformatik (docking, ADMET, Lipinski, kan-beyin bariyeri...) konu konu anlatılsın; araç aynı sitede "kendi molekülünü tara" düğmesiyle açılsın. Yazıları yapay zekâ hazırlar, Arat gözden geçirir; site yavaş yavaş büyür.
- **Kapsam ve örnekler (Arat, 27 Aralık 05:10):** beğendiği örnekler biodockify.com/blog ve TeachOpenCADD (özellikle TeachOpenCADD; ayrıntı `YENILIK_DENETIMI.md` D8). Anlatılacak şey yalnızca ilk üç yazı değil: **OnkoSilico ile yakından uzaktan ilgili her biyolojik/hesaplamalı konu** (docking, Lipinski, ADMET gibi), sosyal medya hesaplarıyla birlikte, "ufak, yeni başlayan bir Evrim Ağacı". **Yakında başlanacak.** Alanın genel adı: Bilgisayar Destekli İlaç Tasarımı (BDİT / CADD); sitede sade söz önerisi D8'de, karar Arat'ın. TeachOpenCADD gibi **küçük, numaralı, birbirine bağlı konu serisi** olarak kurulması öneriliyor (konu listesi D8'de); kod işi yine yukarıdaki beş adım, içerik sırası ayrı konuşulacak.
- **Bugünkü durum (27 Aralık'ta okundu):** `docs/index.html` yaklaşık 700 KB. Başlıkları: OnkoSilico, "Kendi molekülünle dene", "İkinci seçenek: kendi bilgisayarında çalıştır", "Ana hedefler", "Güvenlik taraması (yan hedefler)", sonra her hedef için sonuç bölümü (sıralama, her ligandın akıbeti, ilk adaylar, 3B poz, grafikler, "Yöntem ve sınırlar"). Dışarıya giden yalnızca `hesapla.html` (araç), `temalar.css`, bir Colab defteri ve bir DOI. Sayfa boş değil ama anlatıcı da değil: sonuç ağırlıklı.
- **A33 ve A26 ile ilişki:** A33 "tek ana sayfa, en üstte Kendi molekülünle dene" demişti. Bu madde onu bozmaz: ana sayfanın **gövdesini** sonuçtan içeriğe çevirir, araç girişi yine en üstte kalır ve her sayfada görünür. A26 (kapak başka hastalıkları da kapsıyormuş gibi görünmesin) geçerli kalır: konu listesi aracın yaptığı işlerle sınırlı başlar.
- **Varsayılan kararlar (Arat dört soruya ayrıca cevap vermedi; öneri olarak yazıldı, değiştirmek isterse bu madde güncellenir):**
  1. Bölüm adı **"Öğren"**.
  2. **Önce Türkçe.** Site iki dilli (A72); İngilizce yalnızca en iyi birkaç yazı için, sonra.
  3. Her yazıda **kaynak listesi, son gözden geçirme tarihi ve "yapay zekâ yardımıyla hazırlandı, Arat kontrol etti" satırı** olur.
  4. Sonuç bölümleri ana sayfadan çıkıp ayrı bir **"Sonuçlar"** sayfasına taşınır.
- **Ne yapılacak (kod işi, aşamalı; her aşamada yalnız ilgili süitler koşulur):**
  1. **Yalnız taşıma:** sonuç bölümlerini ayrı sayfaya al; ana sayfada kısa giriş, iki kapı ("Öğren", "Molekülünü tara") ve hedef listesi kalsın. Mevcut dahili bağlantılar/çapalar kırılmasın (kaç tane olduğu **bakılmadı**, önce say).
  2. **Yazı şablonu:** başlık, özet, gövde, "bizim ölçtüğümüz sayılar" kutusu, kaynaklar, son gözden geçirme tarihi, yapay zekâ satırı, "bilgisayar tahmini, tedavi değil" uyarısı. Yazılar sitenin diğer sayfaları gibi betikle üretilir; iki dil (A72) ve dört temayla (A78) uyumlu olur.
  3. **Yazı listesi sayfası**, her yazıya sayfa başlığı ve kısa açıklama, site haritası. (Sayfalarda arama motoru için meta alanlar şimdi var mı: **bakılmadı**.)
  4. **Her sayfada görünen "Molekülünü tara" düğmesi.**
  5. Yazıdan ilgili hedefin sonuç bölümüne **canlı örnek bağlantısı**.
- **Yazı işi (kod değil; düz ya da içerik oturumunda yapılır):** ilk üç yazı önerisi: (1) docking skoru nedir ve neden iki hedefin skoru kıyaslanmaz (`ref_delta`); (2) Lipinski kuralı ve denizel moleküller (eşiklerin kaynağı, "etiketler, elemez" ilkesi; projenin çekirdeği olduğu için ayrıntılı); (3) kan-beyin bariyeri kapısı. Her yazıda kaynaklar bulunur ve doğrulanır; bizim sayılarımız ayrı kutuda ve koşumdan alınır, bellekten yazılmaz.
- **Kurallar:** molekül görselleri gerçek veriden çizilir (RDKit/PyMOL/sitenin 3B görüntüleyicisi); yapay zekâyla "molekül resmi" üretilmez. Hiçbir yazı tedavi izlenimi vermez. Kaynaksız ya da ölçülmemiş sayı yazılmaz (kural 7). Sosyal medya (kısa video) bu maddenin dışında, Y12'de.
- **Bağlantılı:** A33, A26, A72, A78, Y11, Y12, D7.

### A72. SİTEYE İKİNCİ DİL: İNGİLİZCE, SİTENİN KENDİ DİL DÜĞMESİNDEN — ARAT İSTEDİ, KOD OTURUMUNDA YAPILACAK — ORTA

- **Kod oturumunda kullanılacak araçlar (Arat istedi, 25 Aralık):** `frontend-design` ve `design:ux-copy` (dil düğmesinin yeri ve İngilizce metinlerin doğal olması), bitince `design:accessibility-review` (dil düğmesi klavyeyle ve ekran okuyucuyla çalışıyor mu). Oturum başında bu araçların listede olup olmadığına bak; yoksa Arat'a söyle.

- **Durum:** AÇIK ama BİRİNCİ TUR BİTTİ (25 Aralık 2026, kod oturumu).
- **Durum (26 Aralık 2026, dördüncü tur):** ÇEVİRİ İŞİ BİTTİ; madde Arat'ın İngilizceyi gözden geçirmesi için AÇIK duruyor (birinci turdaki kararı: "İngilizceyi ben yazıyorum, o gözden geçirecek"). Sitenin dört metin kaynağının dördü de İngilizce: elle yazılan sayfa, iki Python üreticisi (kapak `src/kapak.py`, sonuç sayfası `src/07_yayinla.py`), işçi mesajları. **Hâlâ Türkçe kalan, sayfanın kapsam notunda yazılı:** (1) bir sonuç paketinin kendi taşıdığı değerler (künye değerleri, ham tablo başlıkları); (2) sayfanın henüz tanımadığı bir işçi cümlesi (daha yeni bir işçi ya da sunucu sınırı için kırpılmış mesaj). Ayrıca sözlükte karşılığı olmayan bir hedefin koşumunda betiğin yazdığı tablo değerleri Türkçe kalır ve bunlarda "(Türkçe)" işareti YOK (veri değeri; işaret tablonun hücresini bozardı).
- **Yeni bir metin eklenince yapılacak:** `py -3 -X utf8 src/sayfa_dili.py --eksik docs/index.html docs/*/sonuc.html` çevirisi olmayanı listeler; İngilizcesi `src/sayfa_ingilizce.py`ye yazılır, sonra `--yaz` ve `--sayfaya docs/*/sonuc.html`, kapak yeniden üretilir. İşçi cümlesi için `py -3 -X utf8 src/isci_dili.py --eksik`, İngilizcesi `src/isci_ingilizce.py`ye. `tests/test_sayfa_dili.py` ikisini de denetler.
  Arat bu üç işi (A72 dil, A73 logo, A74 temalar) site tasarımı başlığı
  altında, bu sırayla söyledi; öncelik sırası belirtmedi.
- **ARAT'IN KARARLARI (25 Aralık 2026, kod oturumu):**
  1. **Kapsam:** önce site + işçi mesajları; `README.md` ve `BASLA.ipynb`
     sonra.
  2. **İlk açılış dili:** tarayıcının diline göre (İngilizceyse
     İngilizce), seçim sonra hatırlanır.
  3. **İngilizce metni ben yazıyorum, Arat gözden geçirecek.**
- **ARAÇ UYARISI:** Arat'ın istediği `frontend-design`, `design:ux-copy` ve
  `design:accessibility-review` bu oturumda **yüklü değildi**. Üçü de
  katalogda var (`Design` ve `frontend-design` eklentileri); kurulum kartı
  Arat'a gösterildi. Erişilebilirlik bu turda **elle** denetlendi: dil
  seçici `<label for>` ile bağlı, klavyeyle odaklanabiliyor, `<html lang>`
  dil değişince güncelleniyor. Eklentiler kurulunca `accessibility-review`
  ile ayrıca bakılmalı.
- **BİRİNCİ TURDA YAPILANLAR (25 Aralık 2026):**
  1. **Mekanizma kuruldu:** `docs/dil.js` (klasik betik, `file://` ile de
     çalışır) + `docs/dil-en.js` (yalnızca veri, 163 anahtar). Türkçe
     sözlük YOK ve gerekmiyor: sayfanın kendi metni zaten Türkçe. Bunun iki
     faydası ölçüldü — sayfa boyutu iki katına çıkmıyor ve betik hiç
     çalışmasa bile Türkçe okunur kalıyor.
  2. **Dil düğmesi** tema seçicinin ÖNÜNE kondu (`tema-yeri`): sayfayı
     okuyamayan kişi önce dili bulsun. İki seçicinin kendi yazıları da
     çevriliyor ("Tema:" → "Theme:", tema adları dahil).
  3. **Elle yazılan sayfanın TAMAMI çevrildi:** `docs/hesapla.html` içindeki
     163 Türkçe blok. Anahtarları `src/dil_anahtarlari.py` üretti — elle
     değil, çünkü sayfa değişince liste bayatlardı; betik ikinci koşumda
     hiçbir şeyi değiştirmiyor (ölçüldü).
  4. **PARÇALI METİN:** sayfadaki 72 blok cümle ortasında vurgu taşıyor
     (`<strong>`, `<em>`, `<code>`). Her parçayı ayrı anahtar yapmak
     İngilizceyi kopuk parçalara böler, tek düz metin yapmak vurguları
     siler. Bu yüzden blok `["düz", {"b":"kalın"}, ...]` olarak duruyor ve
     `dil.js` parçaları tek tek kuruyor — sayfaya ham HTML yazmadan.
  5. **FORM KUTULARI KORUNUYOR:** 13 `<label>` bir onay kutusu ya da radyo
     düğmesi sarıyor. Çeviri o kutuyu YENİDEN KURMUYOR, sayfadaki ögenin
     KENDİSİNİ yerine koyuyor. Kopya konsaydı iki şey bozulurdu: kutunun
     işaretli durumu ve `hesapla.js`in `id` ile tuttuğu bağ. Ölçüldü:
     çeviriden sonra kutu aynı öge (`ayni_oge_mi: true`) ve işareti
     korundu.
  6. **SEKME ADLARI çevriliyor ama KİMLİK Türkçe kalıyor.** `data-sekme`
     hem görünen ad hem sekmenin kimliği: `ac()` onunla buluyor, rozetler
     onunla saklanıyor. Çevirseydik dil değişince açık sekme kaybolur,
     rozet başka bir ada yazılırdı. Görünen ad ayrı bir öznitelikte
     (`data-sekme-en`). Ölçüldü: dil değişince açık sekme açık kaldı ve
     rozet korundu.
  7. **Dil ADRESE yazılmıyor** (yalnızca `localStorage`): adresin "#" kısmı
     şifre anahtarını taşıyor. Ölçüldü: dil değişince adres değişmedi.
  8. **ÇEVRİMDIŞI:** `dil.js` ve `dil-en.js` `ORTAK_DOSYALAR` listesine
     eklendi; yoksa indirilen sonuç zip'i diskten açılınca dil düğmesi hiç
     çalışmazdı.
  9. **İKİ KUSUR BULUNDU VE KAPANDI** (ikisi de bu turda yazılmıştı):
     `uygula()` sayfayı çevirirken seçili dili güncellemiyordu — yani
     betiklerin ürettiği metin öteki dilde kalırdı; ve tema seçicinin
     etiketi sayfaya eklenmeden yazılmaya çalışılıyordu, etiket BOŞ
     kalıyordu.
  10. `tests/test_dil.py` **yeni: 81 denetim.**
  11. **TAM PAKET BIR KUSUR YAKALADI VE KAPANDI:**
      `test_yan_hedef_olcumu.py`in iki denetimi, panelin özniteliklerinin
      **yan yana** yazılmasını şart koşuyordu (`data-sekme="..." `
      hemen ardından `data-rozet="1"`). A72'de araya `data-sekme-en`
      girince bu iki denetim kaldı — oysa sayfada bozulan bir şey yoktu,
      rozet özniteliği yerindeydi. Denetimin niyeti "bu panelde rozet
      özniteliği VAR"; sırası değil. Yazılışı niyete uyacak şekilde
      düzeltildi (`panel_etiketi()` yardımcısı), denetimler ve niyetleri
      duruyor.
- **DÜRÜSTLÜK — ÇEVİRİ KISMİ VE SAYFA BUNU YAZIYOR:** İngilizce seçilince
  sayfanın en üstünde bir kutu çıkıyor ve hangi parçaların hâlâ Türkçe
  olduğunu TEK TEK sayıyor (adım listesi, hedef kataloğu, "Ne olacak?"
  kutusu, işçinin gönderdiği cümleler). Ölçüldü: İngilizce kipte ekranda
  287 Türkçe metin parçası kalıyor ve **hepsi** betiklerin ürettiği ya da
  katalogdan gelen metin — elle yazılan sayfanın tamamı çevrildi. Bunu
  yazmasaydık "sayfa İngilizce" demiş olurduk; bu, kusur 31'in ailesi
  olurdu.
- **ARAT'IN İSTEĞİ:** Siteye 2. dil olarak **İngilizce** eklensin; dil,
  "şu dil sembolünün altından" seçilsin.
- **Simge hakkında (yorumum, Arat yanlışsa düzeltsin):** Arat'ın gösterdiği
  simge (iki harfli "文A") tarayıcının, görünüşe göre Chrome'un, adres
  çubuğundaki KENDİ çeviri simgesi. Site o simgeye seçenek ekleyemez.
  Yapılacak olan: sitenin **kendi dil düğmesi**, aynı türde bir simgeyle,
  tema seçicinin durduğu yerde (`tema-yeri`, `docs/index.html:249`,
  `docs/hesapla.html:198`); tıklayınca "Türkçe / English" listesi açılır.
- **Bugünkü durum (kodda okundu):** hiçbir dil altyapısı yok. Dört sayfa
  kaynağında `<html lang="tr">` sabit (`docs/index.html:2`,
  `docs/hesapla.html:2`, `src/07_yayinla.py:1155`, `src/kapak.py:836,909`);
  `english`, `i18n`, `hreflang`, `data-dil` aramaları boş.
- **Çevrilecek Türkçe metin dört yerde** (dosya boyutları KOD DA İÇERİR;
  Türkçe metnin satır ya da kelime sayısı SAYILMADI, yalnızca ölçeği
  göstersin diye yazıyorum):
  1. **Elle yazılan sayfa:** `docs/hesapla.html` ve `docs/hesapla*.js`
     (yaklaşık 120 KB), `docs/hesapla-hedefler.json` (hedef açıklamaları).
  2. **Python'un ürettiği sayfalar:** `src/07_yayinla.py` (137 KB; her
     hedefin sonuç sayfasını ve kullanıcının indirdiği sonuç zip'indeki
     sayfayı üretir), `src/kapak.py` (52 KB; ana sayfayı üretir).
  3. **İşçinin sayfaya gösterttiği cümleler:** `src/is_isci.py` (64 KB):
     ilerleme `mesaj`ı ve `ozet.uyarilar`. Bunlar şu an Türkçe CÜMLE olarak
     Colab'da üretilip şifreli gönderiliyor, sayfa olduğu gibi gösteriyor.
  4. **Küçük parçalar:** `docs/tema.js` içindeki tema adları ("Cihazımın
     ayarı", "Açık", …), `docs/sekme.js` rozetleri. Ayrıca `README.md`
     (36 KB, GitHub'a bakan kişi için) ve `notebooks/BASLA.ipynb` (Colab'daki
     form ve hücre metinleri; 15 KB).
- **Tasarım önerisi (kod oturumu Arat'la teyit etsin):**
  1. **Tek ortak dil mekanizması.** Yeni `docs/dil.js` + sözlük dosyaları
     (TR ve EN); sayfalardaki her görünür metin bir anahtara bağlanır.
     `docs/temalar.css`, `tema.js`, `sekme.js` zaten üç sayfa için ortak
     (`src/07_yayinla.py:2103`, `ORTAK_DOSYALAR`); `dil.js` ve sözlükler
     **bu listeye eklenmeli**, yoksa kullanıcının indirdiği sonuç zip'ini
     çevrimdışı açınca dil düğmesi çalışmaz.
  2. **Seçim tarayıcı belleğinde** (`localStorage`, tema gibi; sunucuya
     gitmez) ve **adrese YAZILMAZ**: adresin "#" kısmı eşleştirme dizesini
     (şifre anahtarını) taşıyor, oraya dil yazılırsa dize bozulur (A71 madde 6
     iii ile aynı kural). `<html lang>` dil değişince güncellenir
     (ekran okuyucular ve tarayıcının "çevir" önerisi bunu okur).
  3. **İşçinin cümleleri kod + parametre olsun.** İngilizce için işçi
     "kod ve değerler" göndersin (ör. "yan hedef ölçülmedi", hedef adı),
     sayfa seçilen dilde yazsın. Kod tanınmıyorsa (eski işçi) sayfa metni
     olduğu gibi gösterir ve yanında "(Türkçe)" yazar; **yanlış dilde
     sessizce göstermez.** Bu, `sunucu/IS_BICIMI.md`'deki ozet/ilerleme
     şemasını değiştirir; alanlar isteğe bağlı eklenirse eski işçi/yeni
     sayfa uyumu bozulmaz (hizli_mod'daki yol, A57).
  4. **Çeviri DÜRÜST kalmalı.** Uyarıların anlamı değişmez: "ölçülmedi" ile
     "ölçüldü, temiz" ayrımı, A21'in dört durumu, kırmızı uyarılar. Sayılar,
     eşikler, kaynak adları aynen kalır; bilimsel terimler (ADMET, Lipinski,
     hERG, BBB…) çevrilmez. Çeviriyi Arat gözden geçirecek.
- **Test önerisi:** (a) TR ve EN sözlüklerinin anahtar kümeleri eşit
  (`tests/test_tema.py`'nin iki listeyi eşitlemesi gibi); eksik çeviri sayfada
  boşluk ya da anahtar adı olarak görünmesin. (b) İngilizce seçiliyken
  sayfada çevrilmemiş Türkçe parça kalıp kalmadığını tarayan bir kontrol.
  (c) Dil değişince eşleştirme dizesi ("#" kısmı) değişmiyor. (d) Sonuç zip'i
  çevrimdışı açılınca dil düğmesi çalışıyor.
- **Arat'a açık sorular:** (1) **Kapsam:** önce site (ana sayfa, "Kendi
  Colab'ında tara", sonuç sayfaları) + işçi mesajları; `README.md` ve
  `BASLA.ipynb` sonra mı? (önerim: evet, sonra). (2) **İlk açılış dili:**
  tarayıcı İngilizce ise İngilizce mi açılsın (seçim sonra hatırlanır),
  yoksa herkese Türkçe mi? (önerim: tarayıcı diline göre; kullanıcı
  istediğinde değiştirir). (3) İngilizce metni ben mi yazayım (Arat
  gözden geçirir)? (önerim: evet.)
- **İKİNCİ TUR BAŞLADI (26 Aralık 2026) — ilk dilim bitti:**
  * **Mekanizma kuruldu.** `hesapla.js`e `T("anahtar", "Türkçesi")`
    yardımcısı eklendi. Türkçesi KODDA duruyor: karşılığı olmayan bir
    anahtarda metin sessizce kaybolmasın, Türkçesi görünsün ve yanında
    "(Türkçe)" yazsın.
  * **Değerler `{ad}` ile giriyor, `${}` ile değil.** `${}` cümleyi
    derleme sırasında parçalara böler; o zaman çevirmene tek parça cümle
    kalmaz ve İngilizcede kelime sırası değiştirilemezdi.
  * **"Ne olacak?" kutusunun TAMAMI çevrildi** (31 anahtar). Sayfanın en
    çok okunan üretilmiş metni bu: basmadan önce ne olacağını anlatıyor.
  * **Dil değişince yeniden çiziliyor.** `dil.js` yalnızca HTML'deki
    metinleri çeviriyor; betiğin yazdıkları dil değişince ESKİ DİLDE
    kalırdı. `onko-dil` olayında kutu yeniden çiziliyor. Ölçüldü:
    İngilizceye geçip Türkçeye dönünce kutu birebir aynı oluyor.
  * **ÇEVRİLMEYENLER BİLEREK ÇEVRİLMEDİ:** `"Sonuçlar"` ve `"Gelişmiş"`
    sekmenin KİMLİĞİ, `String(x.kisa) === "Yerleştirme"` ise bir
    KARŞILAŞTIRMA. Çevrilselerdi dil değişince açık sekme kaybolur,
    rozetler başka ada yazılır ve süre tahmini çalışmazdı. `test_dil.py`
    bunu ayrıca denetliyor.
  * **Kutuda hâlâ Türkçe kalan iki yer var ve sebebi ölçüldü:** kapının
    gerekçe cümlesi ve ilaç-benzerliği etiket adları KATALOGDAN
    (`hesapla-hedefler.json`) geliyor, henüz çevrilmedi. Kapsam notu bunu
    yazıyor.
  * `tests/test_dil.py` 81 → **91 denetim.**
- **İKİNCİ DİLİM BİTTİ (26 Aralık 2026) — kurulum ve koşum ekranı:**
  * `hesapla.js`te 107 metin artık anahtara bağlı (ilk dilimde 31'di).
    Çevrilenler: ayar özeti ve rozetler, adım aralığı uyarıları, hedef
    bilgisi, kendi hedefini ekleme, molekül sayacı ve hatalı satırlar,
    dosyadan yükleme, hazır kütüphane, işçi durumu, aşama şeması ve
    adım listesi.
  * **SABİT NESNE KALDIRILDI.** `DURUM_METNI` dosya yüklenirken bir kez
    kurulan bir sabitti; çeviriyi oraya koysaydım dil o anda donar ve
    sonradan değişmezdi. İşleve çevrildi: her çağrıda o anki dile bakıyor.
    `test_dil.py` sabitin geri gelmesini engelliyor.
  * **KULLANICININ SEÇİMİ KORUNUYOR.** "Ek analizler" kutusu dil değişince
    yeniden kurulmak zorunda (içindeki notlar yoksa eski dilde kalıyor),
    ama kutuyu kurmak radyo düğmelerini baştan yaratıyor ve seçimi
    sıfırlardı. Seçim önce kopyalanıp sonra geri konuyor; tarayıcıda
    ölçüldü: varsayılandan farklı bir seçim dil değişince KORUNDU.
  * Kapı ve ADMET kutusu BAŞTAN KURULMUYOR: onları kuran işlev de seçim
    yaratıyor. Çevrilmesi gereken tek satır (`ib-liste`) ayrı bir işleve
    alındı. Ölçüldü: kapı seçimi ve ADMET kutusu dil değişince korundu.
  * **İNGİLİZCEDE "1 lines" DÜZELTİLDİ.** Türkçede çoğul eki yok
    ("1 satır", "5 satır"); doğrudan çevirince İngilizcesi bozuk okunuyordu.
    Sayıyı sona alan bir diziliş seçildi ("Lines skipped: 1"), hem 1'de
    hem 50'de doğru okunuyor.
  * Türkçeye geri dönüş tarayıcıda ölçüldü: metinler **birebir aynı**,
    konsol hatası yok.
  * `tests/test_dil.py` 91 → **94 denetim.**
- **ÜÇÜNCÜ DİLİM BİTTİ (26 Aralık 2026) — sonuç ekranı:**
  * `hesapla.js`te anahtara bağlı metin 107 → **247**. Bu dilimde: ek koşum
    kartı ve zincir metinleri, **künye tablosunun bütün etiketleri**, aday
    kartları ve ADMET özet cümleleri, örnek paket şeridi, ham tablo,
    indirme/iptal/silme mesajları, pano mesajları ve "Nasıl çalışıyor"
    tablolarının başlıkları (kapı, BBB modeli, filtreler, uç noktalar).
  * **DEĞERLER ÇEVRİLMİYOR, ETİKETLER ÇEVRİLİYOR.** Künye tablosunda sol
    sütun (etiket) çevriliyor, sağ sütun paketten geliyor ve olduğu gibi
    duruyor. Tarayıcıda ölçüldü: dil değişince etiketler İngilizce oldu,
    sayılar ve kaynak adları kılını kıpırdatmadı.
  * **AÇILMIŞ PAKET EKRANLARI DA YENİLENİYOR.** Künye tablosu, aday
    kartları, örnek şeridi ve "Nasıl çalışıyor" tabloları bir kez
    çiziliyordu; dil değişince eski dilde kalırlardı. Dördü de yeniden
    çiziliyor. Hiçbiri bir SEÇİM taşımıyor (hepsi önce boşaltıp baştan
    yazıyor), o yüzden ikinci kez çağrılmaları güvenli.
  * **Örnek şeridi için paketin boyutu saklanıyor.** Şerit "kaç kB indi"
    diye yazıyor; boyutu saklamasaydık şerit tek dilde donup kalırdı.
  * **Kapsam notu güncellendi.** "Adım listesi" ve "Ne olacak? kutusu"
    artık çevrildiği için nottan ÇIKTI — çevrilmiş bir bölümü "eksik" diye
    saymak, sayfanın kendi durumu hakkında yanlış söz söylemesi olurdu.
    Notta kalanlar: katalog, işçinin cümleleri, paketin kendi taşıdıkları.
  * `tests/test_dil.py` 94 → **98 denetim.**
- **DÖRDÜNCÜ DİLİM BİTTİ (26 Aralık 2026) — yardımcı dosyaların HEPSİ:**
  * Sayfanın betikle yazdığı metin artık **323 anahtar**. Bu dilimde altı
    dosya: `poz-bolum.js` (35), `hesapla-hedef.js` (11),
    `hesapla-dosya.js` (14), `hesapla-sifre.js` (6), `hesapla-sonuc.js` (3),
    `hesapla-poz.js` (1).
  * **`T()` KENDİ DOSYASINA TAŞINDI** (`docs/dil-metin.js`). Yardımcı
    `hesapla.js`in içindeydi; o dosya bu altısını çağırdığı için onların
    `hesapla.js`ten alması **dairesel bağımlılık** olurdu. Artık herkes
    `dil-metin.js`ten alıyor.
  * **TARAYICI DIŞINDA DA ÇALIŞIYOR.** Yardımcı `window.OnkoDil`e bakıyordu;
    testler bu modülleri **Node'da** koşturuyor ve orada `window` tanımsız.
    İki test "window is not defined" ile düştü. Artık `window`ün kendisi de
    yoklanıyor; `test_dil.py` bunu denetliyor.
  * **3B BÖLÜMÜ GÖRÜNTÜLEYİCİYİ SIFIRLAMADAN YENİLENİYOR.** `hazirla`yı
    yeniden çağırmak görüntüyü sıfırlar ve kullanıcının açtığı molekülü
    kaybettirirdi. Yalnızca notları yeniden yazan `yazilari_yenile`
    eklendi; dosya listesi bunun için saklanıyor.
  * **BİR ANAHTARDA TÜRKÇE HARF BİLEREK KALDI.** `paket.satirlar-yok`,
    sonuç paketindeki alanın ADINI yazıyor (`"satırlar"`). O bir cümle
    değil, veri dosyasındaki gerçek alan adı; çevirmek okuyucuyu olmayan
    bir alana yönlendirirdi. Test bunu ayrıcalık olarak biliyor ve
    gerçekten alan adı taşıdığını doğruluyor.
  * `tests/test_dil.py` 98 → **108 denetim.**
- **İKİNCİ TURDA KALANLAR (ölçüldü, tahmin değil):**
  1. **Betiklerin ürettiği metin:** `docs/hesapla.js`te "Ne olacak?"
     kutusu BİTTİ; dosyada ~80 çağrı yeri daha var. Ayrıca
     `docs/poz-bolum.js` (50), `hesapla-dosya.js` (22),
     `hesapla-hedef.js` (26), `hesapla-sifre.js` (13),
     `hesapla-sonuc.js` (5). Eski satır: `docs/hesapla.js` (133) ve
     `docs/poz-bolum.js` (38). `dil.js` bunun için hazır: `OnkoDil.metin()`
     anahtar + Türkçesini alıyor, karşılığı yoksa "(Türkçe)" işaretliyor.
  2. **Hedef kataloğu:** `docs/hesapla-hedefler.json` (243 Türkçe dize) —
     hedef adları, kapılar, gerekçeler, filtre tabloları, ADMET uç
     noktaları. Tek kaynağı `src/hesapla_hedef_listesi.py`, yani çeviri
     oraya girmeli (A48).
  3. **Python'un ürettiği sayfalar:** `src/07_yayinla.py` (575 Türkçe dize)
     ve `src/kapak.py` (77). `docs/index.html` ELLE YAZILMIŞ DEĞİL,
     `kapak.py` üretiyor (satır 1123) — yani çeviri üreticiye girer,
     HTML'e değil.
  4. **İşçinin cümleleri:** `src/is_isci.py` ilerleme mesajı ve uyarılar.
     Tasarım notu 3 geçerli: işçi kod + değer göndersin, sayfa seçilen
     dilde yazsın; kod tanınmıyorsa metin olduğu gibi görünsün ve yanında
     "(Türkçe)" yazsın. `sunucu/IS_BICIMI.md` şeması değişir; alanlar
     isteğe bağlı eklenirse eski işçi/yeni sayfa uyumu bozulmaz (A57).
- **İş büyüklüğü (artık ölçüldü):** birinci tur 163 blok. Kalan dört
  parçada yaklaşık 1066 Türkçe dize var (133 + 38 + 243 + 575 + 77).
  Üç iş içinde en büyüğü bu.
- **Bağlantılı:** A33 (tek ana sayfa), A62 (ortak dosyalar, tema),
  A71 madde 6 (sekme adı/dil adrese yazılmaz).

### A73. SİTEYE LOGO VE SEKME SİMGESİ (FAVICON) — ARAT İSTEDİ, KOD OTURUMUNDA YAPILACAK — ORTA

- **26 ARALIK: LOGO DEĞİŞTİ, A80'e bak.** Aşağıdaki çizim (iki çizgilik spiral) artık kullanılmıyor; nereye ve neden konduğunu anlatan kısımlar geçerli.
- **Kod oturumunda kullanılacak araçlar (Arat istedi, 25 Aralık):** `frontend-design` (logo yönü), bitince `ui-design-review:review` ve `design:accessibility-review` (tema renkleriyle uyum, karşıtlık). Araç listede yoksa Arat'a söyle.
- **Logo için ek araç (Arat 19:54):** `SVG Logo & Icon Maker` eklendi (beceri adı `pagespool-svg-export:svg-export`). Yalnız SVG'yi PNG/PDF/EPS'ye çevirirken ve çizim SVG'sinin Inkscape'te siyah/yazısız çıkmasını önlerken kullanılır; logonun kendisi hâlâ `frontend-design` ile ve ORİJİNAL çizilir. Siteye asıl konan dosya SVG kaynağıdır. Dışarıdaki bir servis (uzak MCP) çalıştığı için siteye girmeyecek hiçbir gizli veri gönderilmez; yalnız logo çizimi gider. Günlük ücretsiz koşum sınırı küçüktür (beceri "günde iki" diyor), bu yüzden dışa aktarma sona bırakılır.
- **KAPANDI — LOGO "B" OLDU (Arat, 25 Aralık, kod oturumu).** Arat önce üç geometrik taslağı (A altıgen+dalga, B kabuk+altıgen, C tarama halkası) beğenmedi ve maskotu bal porsuğu yaptı. Kod oturumunda üç bal porsuğu denemesi çizildi, Arat onları da beğenmedi. Sonra bu oturumun B taslağı ile düz oturumun `A73_LOGO_TASLAK.svg` porsuğu **yan yana gösterildi** ve Arat **"B işareti"** dedi. **Logo = deniz kabuğu spirali + ortasında altıgen çekirdek.** Maskot yine bal porsuğu ama logo değil; porsuk taslağı kökte duruyor, başka yerde kullanılabilir.
- **AŞAĞIDAKİ SATIR 20:56'da yazıldı ve ARTIK GEÇERLİ DEĞİL** (logo porsuk olmadı); kuralları kayıt olsun diye duruyor. Logo bal porsuğu olarak çizilecekti. İlk taslak düz oturumda çizildi ve `A73_LOGO_TASLAK.svg` olarak proje köküne konuldu (altıgen rozet = petek ve benzen halkası; kaşları çatık, tepesi gümüş, yüzü siyah, sağ kaşta altın bir yara izi). Bu yalnız BAŞLANGIÇ taslağıdır; kod oturumu `frontend-design` ile geliştirebilir. Kurallar: (1) Arat'ın gönderdiği görseller Dragon Ball karakterleriydi (korumalı karakterler); onlardan HİÇBİR özellik alınmaz, bal porsuğu özgün çizilir. Arat'ın istediği hava: sert bakışlı, çatık kaşlı, düz renkli çizgi film üslubu. (2) Rozet rengi sabit bal sarısıdır ve her temada aynı kalır; temaya uyması gereken yalnız çevresindeki yazı/çerçevedir (`tests/test_tema.py` buna göre ayarlanır). (3) Sekme simgesi olarak 16 ve 32 px'te okunur olmalı; küçükte kaş ve gözler sadeleşir. (4) Tarayıcıların SVG sekme simgesini desteklemesi ÖLÇÜLMEDİ; PNG yedeği de üretilir (dışa aktarma için `SVG Logo & Icon Maker`).
- **YAPILDI (25 Aralık, kod oturumu):**
  1. `docs/simge.svg` — sekme simgesi. Tarayıcı bu dosyayı **tek başına**
     yüklüyor, sayfanın tema değişkenlerini göremiyor; bu yüzden rengi
     işletim sisteminin açık/koyu ayarına göre seçiyor
     (`prefers-color-scheme`). Sayfadaki işaret ise temayı izliyor —
     ikisi ayrı ayrı doğru olsun diye böyle.
  2. `docs/simge.js` — başlık işareti. **Dört** sayfa kaynağının dördüne
     de tek dosyadan giriyor (`hesapla.html`, `index.html`, `kapak.py`,
     `07_yayinla.py`): elle kopyalansaydı işaret değişince dördünü birden
     düzeltmek gerekirdi, biri unutulurdu (A48).
  3. **İşaret başlığın İÇİNE değil ÖNÜNE konuyor.** `dil.js` çeviri
     yaparken başlığın metnini baştan yazıyor; içine konsaydı dil
     değişince işaret **silinirdi**.
  4. **Renk `--mur`**, sabit değil. Ölçüldü: yedi temanın (Açık, Koyu,
     Deniz, Yılbaşı, Moleküller, Gece gökyüzü, Yüksek karşıtlık)
     hepsinde işaret ayrı renk alıyor ve zeminle çakışmıyor.
  5. **ÖLÇÜLEN BİR ENGEL KAPANDI:** sayfanın güvenlik kuralı
     `img-src blob:` diyordu, yani sayfa **kendi** dosyasından bile resim
     yükleyemiyordu. Konsolda `violates ... img-src blob:` hatası vardı.
     `'self'` eklendi — yalnızca bu sitenin kendi adresi açıldı,
     dışarıdan resim hâlâ yüklenemez.
  6. `simge.js` ve `simge.svg` `ORTAK_DOSYALAR`a eklendi: eklenmeseydi
     indirilen sonuç zip'i diskten açılınca simge kayıp olurdu.
  7. `tests/test_simge.py` **yeni: 37 denetim.**
  8. `test_is_kuyrugu.py`in iki CSP denetimi, kuralın harfi harfine
     `img-src blob:` olmasını şart koşuyordu — yani niyeti değil
     BİÇİMİ ölçüyordu. Niyet "dışarıdan resim gelmesin"; `'self'`
     dışarısı değil. Yazılış niyete uyduruldu ve bir denetim eklendi
     (540 → 541).
- **KALAN (A73 tamamen kapanmadı):**
  * **SVG sekme simgesinin tarayıcı desteği hâlâ ÖLÇÜLMEDİ.** Simge
    dosyasının sayfadan erişilebildiği ölçüldü (HTTP 200, güvenlik
    kuralı engellemiyor) ama sekme şeridinde **gerçekten çizildiği**
    ölçülmedi — önizleme penceresi sekme simgesini göstermiyor. Safari
    eski sürümlerde SVG simgeyi desteklemiyor; PNG yedeği üretilmedi.
  * Arat'ın istediği `frontend-design`, `ui-design-review:review` ve
    `design:accessibility-review` araçları bu oturumda **yüklü değildi**;
    erişilebilirlik elle denetlendi (işaret `aria-hidden`, ad başlıktan
    okunuyor, simge dosyasının kendi `<title>`ı var).
- **DİKKAT — İKİ OTURUM AYNI ANDA:** bu iş yapılırken başka bir oturum
  aynı klasörde A74'ü yapıyordu. `62f2f29` commit'i bu A73 işinin bir
  kısmını (`kapak.py`, `07_yayinla.py`, `index.html`) **kendi içine
  aldı**; `simge.js`, `simge.svg` ve `hesapla.html` dışarıda kaldı, yani
  o commit'te depo bir an için **kırıktı** (kaynaklar olmayan dosyaları
  çağırıyordu). Bu commit onu kapatıyor.

- **Durum:** AÇIK (25 Aralık 2026, 15:09, düz oturum). **Bu kayıt kod içermez.**
- **ARAT'IN İSTEĞİ:** "Siteye ayrı bir logo yapılmalı, nasıl boş duruyor."
  Gönderdiği ekran görüntüsünde tarayıcı sekmesi "OnkoSilico — denizel doğ…"
  başlığını genel bir dünya simgesiyle gösteriyor.
- **Neden boş (kodda okundu):** hiçbir sayfada `rel="icon"` yok;
  `docs/` içinde logo ya da simge dosyası yok; `src/07_yayinla.py` ve
  `src/kapak.py` içinde ikon/logo/`<svg` araması boş. Başlık yalnızca metin:
  `<h1>OnkoSilico</h1>` (`docs/index.html:250`), `<h1>Kendi Colab'ında
  tara</h1>` (`docs/hesapla.html:199`). Yani sekmedeki genel simge, simge
  hiç tanımlanmadığı içindir.
- **Üç ayrı parça gerekecek:** (1) **sekme simgesi** (favicon); (2) **sayfa
  başlığında logo işareti**, "OnkoSilico" yazısının yanında; (3) isteğe bağlı
  paylaşım önizleme görseli (Arat istemedi, ayrı soru).
- **Kısıtlar (kodda okunan sebeplerle):**
  1. **Üç sayfa kaynağı var:** elle yazılan `hesapla.html`, `07_yayinla.py`
     ve `kapak.py` üretimi. Logo **ortak** olmalı: ya `ORTAK_DOSYALAR`'a
     eklenen tek dosya (`src/07_yayinla.py:2103`), ya sayfaya gömülü SVG.
     Kullanıcının indirdiği sonuç zip'i diskten çevrimdışı açılıyor; dış
     adresten logo çekmek orada kırık görüntü verir.
  2. **Başlıktaki logo temaya uysun.** Rengi sabit yazılmaz; `temalar.css`
     değişkenlerinden (`--mur`, `--yazi` gibi) alınır ki altı temada da
     okunsun (`tests/test_tema.py` metin/zemin karşıtlığını denetliyor).
  3. **Favicon açık ve koyu tarayıcı sekmesinde okunmalı.** SVG simgenin içine
     açık/koyu kuralı yazılabilir; **hangi tarayıcıların SVG favicon'u
     desteklediği bu kayıtta doğrulanmadı**, yedek olarak PNG boyutları
     (ve iPhone için ana ekran simgesi) gerekebilir. Kod oturumu hangi
     boyutların gerektiğini ölçsün/doğrulasın.
  4. **Özgün olmalı:** başka bir kuruluşun ya da ürünün logosuna benzemesin;
     hazır telifli simge kullanılmaz.
- **Yön önerisi (Arat seçsin; hiçbiri çizilmedi):** projenin üç öğesinden
  biri ya da birleşimi: **deniz** (dalga çizgisi, spiral deniz kabuğu),
  **molekül** (altıgen halka), **hedef** (merkez nokta, tarama). Örnek:
  (A) içinden dalga çizgisi geçen altıgen halka; (B) spiral kabuğun
  içinde altıgen; (C) yalnızca sade bir "O" harfi işareti. Hastalık çağrışımı
  yapan görsel (tümör, beyin kesiti) önermiyorum; bu Arat'ın kararı.
  Arat isterse düz oturumda üç taslağı SVG çizim olarak gösterebilirim;
  siteye eklemek ise kod oturumu işi.
- **Test önerisi:** üç sayfanın üçünde de sekme simgesi görünüyor; altı temada
  başlık logosu okunuyor; sonuç zip'i diskten açılınca logo görünüyor.
- **Bağlantılı:** A62 (tema ve ortak dosyalar), A72, A74.

### A71. "EK ANALİZLER": yan hedefler + GNINA (ve ileride başkaları), her biri AYNI koşumda ya da AYRI koşumda — ARAT İSTEDİ, KOD OTURUMUNDA YAPILACAK — YÜKSEK

- **Durum:** AÇIK. Tasarım ve kararlar 25 Aralık 2026'da (düz oturum)
  yazıldı; **ilk iş ölçüldü ve bir kusur kapandı** (aşağıda, "ÖLÇÜLDÜ" ve
  "YAPILDI"). Asıl iş (A21/a: adayları yan hedeflere doğrudan yerleştirmek,
  ek analiz kaydı, "Ek analizler" sekmesi, zincirleme ek koşum) **açık.**
- **ÖLÇÜLDÜ (25 Aralık 2026, kod oturumu) — maddenin "önce bunu ölç" işi:**
  Tek hedefli bir çalışma ağacında (Colab işçisinin kurduğu ağacın aynısı)
  EGFR'nin bitmiş sonuçlarıyla aşama 6, yan hedefler açıkken koşturuldu.
  Sonuç: `ache` ve `maob` **"koşum yok (FileNotFoundError)" diye ATLANDI**,
  21 adayın **21'i** "yan hedefte hiç ölçülmedi" çıktı, işaretlenen aday 0.
  Yani maddenin başındaki bulgu **doğrulandı**: kullanıcı yan hedef seçse
  bile Colab yolunda bugün hiçbir şey ölçülmüyor. Boru hattının kendisi
  bunu dürüstçe yazıyor (ekranda ve özette); **yanlış olan SAYFAYDI.**
- **YAPILDI (25 Aralık 2026, kod oturumu) — sayfa artık yalan söylemiyor:**
  1. `docs/hesapla.html`'deki *"Her ek hedef taramayı yaklaşık yarım saat
     uzatır"* cümlesi **kaldırıldı**. O sayı doğrudan yerleştirme için
     yerelde ölçülmüştü (A20); bu yolda o yerleştirme **hiç yapılmıyor**,
     yani ne sonuç çıkıyor ne süre ekleniyor. Kusur 31/35 ailesi:
     yapılmayan iş yapılmış gibi görünüyordu.
  2. Yerine, "3. Yan hedef taraması" kartında **kırmızı bir kutu** var:
     taramanın yerleştirme yapmadığı, Colab'da hiçbir şey ölçmediği (ölçüm
     tarihi ve 21/21 sayısıyla), süre de eklemediği ve gerçek ölçümün ne
     gerektirdiği (A21/a) yazılı. Metin **tek kaynakta**:
     `capraz_hedef.yan_hedef_durust_notlar()` → `docs/hesapla-hedefler.json`
     → sayfa. Kayıt yoksa kutu **hiç görünmüyor** (eski betikle açılan
     sayfada yanlış cümle de yok).
  3. **"Ne olacak?" kutusu** artık yan hedef seçildiğinde o tek cümleyi
     ("bu yolda hiçbir şey ölçülmez") gösteriyor, eski süre sözünü değil.
  4. **İşçi**, yan hedefi AÇIKÇA seçen kullanıcıya da aynı uyarıyı
     yazıyor. Eskiden bu dalda **hiçbir uyarı yoktu**: uyarı yalnızca
     "seçim yapılmadı" dalında vardı, yani tam da seçimini yapan kullanıcı
     hiçbir şey duymuyordu.
  5. `tests/test_capraz_hedef.py` **107 → 124 denetim**: sayfanın kendi
     metninde "yarım saat" sözünün bir daha belirmemesi, notların tek
     kaynaktan gelmesi ve işçinin uyarıyı yazması sabitlendi.
  **Bu, A71'i KAPATMAZ:** ölçümün kendisi hâlâ yok, yalnızca sayfa artık
  olmayan ölçümü vadetmiyor.
- **YAPILDI — İKİNCİ İŞ (25 Aralık 2026, kod oturumu): A21(a) ÖLÇÜM ARTIK
  GERÇEK, ek analiz kaydı ve "Ek analizler" sekmesi kuruldu.**
  1. **`src/yan_hedef_kosumu.py` (yeni):** adayları yan hedeflere
     **doğrudan yerleştiriyor** (AutoDock Vina, **işlemci** — GPU
     gerekmez). **Aşama 4 yeniden YAZILMADI:** yerleştirmeyi yine
     `04_docking.py` yapıyor (alt süreç, `--hedef <yan>`), yani reseptör
     hazırlığı, **redocking doğrulaması** (A50), önbellek ve poz dışa
     aktarımı tek kaynakta kaldı.
  2. **Ölçü çubuğu AYNI koşumdan:** `ref_delta` = adayın afinitesi − o yan
     hedefin **kendi** kontrol ilacının afinitesi; kontrolü aşama 4 zaten
     yerleştiriyor. Kontrol yerleşmezse `ref_delta` kolonu **hiç
     yazılmıyor**, işaretleme o hedefi atlıyor ve sebebini yazıyor.
  3. **`capraz_hedef`:** önce doğrudan tabloyu arıyor, yoksa eski yola
     düşüyor. Özette `dogrudan` listesi var; aşama 6 ve sonuç sayfası
     "DOĞRUDAN ölçüldü" ile "başka bir koşumla BİRLEŞTİRİLDİ"yi **ayrı
     ayrı** yazıyor — ikisi aynı güvende değil.
  4. **Dürüst notlar İKİ KÜMEYE ayrıldı** (`yan_hedef_durust_notlar(
     dogrudan=...)`): "yerleştirme YAPMAZ" cümlesi artık yanlış olurdu.
     Sayfadaki "süre EKLEMEZ" sözü de kalktı — yerleştirme gerçekten süre
     ekliyor; yerine ölçülen tek sayı (~87,5 s/ligand) **koşullarıyla**
     yazılı ve "Colab'da ölçülmedi" deniyor.
  5. **İşçi:** ana koşumda aşama 4'ten sonra / aşama 6'dan önce
     koşturuyor; ek koşumda da aşama 6'dan önce (o durumda aralık 6-7).
     Düşerse koşum durmuyor ama **sessiz de kalmıyor**.
  6. **Ek analiz kaydı (madde 1):** her ek analiz ortamını (işlemci/GPU),
     **sıralamayı değiştirip değiştirmediğini** ve desteklediği çalışma
     biçimlerini kayıtta taşıyor. Sayfa listeyi bu kayıttan üretiyor.
  7. **"Ek analizler" sekmesi (madde 6, Arat'ın kararı):** "Tara" ile
     "Sonuçlar" arasında. **Kural (i)** uygulandı: yan hedef SEÇİMİ
     "Tara"da kaldı, sekmede YİNELENMİYOR; sekmede olan şey "Tara"da
     olmayan şey (çalışma biçimi, ortam, bedel, ölçülmeyen). İki yönde
     yönlendirme var. **Kural (ii):** sekmedeki değişiklik hem sekme
     başlığında ("N ayar değişti") hem "5. Ne olacak?" kutusunda tek tek
     görünüyor. **Kural (iii):** sekme adı adrese yazılmıyor.
     `docs/sekme.js` artık birden çok rozet taşıyabiliyor (eskiden ikinci
     rozet birincisini sessizce devre dışı bırakırdı).
  8. **`ek_analizler` alanı (madde 2):** "aynı koşumda / ayrı koşumda"
     seçimi işe gidiyor. Alan gönderilmeyen eski bir sayfa **bugünkü
     davranışı** alıyor; "ayrı" seçilince işçi, bu koşumda ölçüm
     yapılmadığını yazıyor.
  9. **`sunucu/IS_BICIMI.md`:** iki yeni bölüm (`ek_analizler` ve doğrudan
     yerleştirme), sürümün neden artmadığı dahil.
  10. **`tests/test_yan_hedef_olcumu.py` (yeni, 98 kontrol)** ve
      `tests/hepsini_kostur.py` kaydı.
- **ÖLÇÜLENLER (bu iş sırasında):**
  * **Aşama 6'nın girdileri (maddenin "kod oturumu önce bunu denetlesin"
    dediği iş):** aşama 6 yalnızca `results/docking_results.csv` ile
    **koşuyor** (çıkış 0) ama konsensüsü **üç bileşen yerine iki**
    bileşenle kuruyor — `results/cmnpd_admet_full.csv` yoksa BBB bileşeni
    düşüyor. (`chemprop_pred` düşmüyor: o kolon zaten
    `docking_results.csv`'nin içinde.) **Maddenin korktuğu şey çıkmadı:**
    indirilen sonuç zip'i `results/` klasörünü **bütün** olarak taşıyor
    (`SONUC_KLASORLERI`), yani yükleme yolu o zip'ten çalışır.
  * **Yan hedef işaretlemesi, gerçek EGFR verisiyle:** eski yolda 20
    adayın 20'si "hiç ölçülmedi", bakılan hedef 0, işaretli aday 0.
    Doğrudan tablo konunca 0/20 ölçülmemiş, 20/20 tam ölçülmüş, dört
    durum ayrımı korunuyor.
  * **İşçi yolu (sahte işçiyle):** yan hedef seçiliyken
    `yan_hedef_kosumu.py` aşama 4 ile 5 arasında koşuyor; seçili değilken
    koşmuyor. Yan hedef ek koşumu: `00_setup → yan_hedef_kosumu.py → 06 →
    07`. "Ayrı koşumda" seçilince ana koşumda koşmuyor ve sebebi yazılıyor.
  * **Sayfa (tarayıcıda):** sekme kuruldu, iki ek analiz kayıttan geldi,
    yan hedef seçimi sekmede yinelenmedi, rozet "1 ayar değişti" dedi ve
    "Sonuçlar" rozeti bozulmadı, "Ne olacak?" kutusuna satır düştü.
- **YAPILDI — ÜÇÜNCÜ İŞ (25 Aralık 2026, kod oturumu): künye satırı,
  "Gelişmiş" sekmesi, "yerine yenisi geçti" işareti ve tek dosya ölçümü.**
  1. **Künyedeki "iki koşumda üretildi" satırı** (madde 8-iii, Arat
     onayladı) yazıldı. İşçi, ek koşumun **başında** `logs/
     ek_kosum_kaydi.json`'a bir giriş **ekliyor** (ezmiyor: zincir için);
     aşama 7 onu okuyup künyeye tek bir satır koyuyor. Ek koşum yoksa
     satır **hiç çıkmıyor** — her sonuca "1 koşum" yazmak gürültü olurdu.
  2. **Satır bir KUSURU da kapattı (ölçüldü).** Ek koşumda aşama 0
     yeniden koşuyor ve kendi özetini yazıyor; aşama 7'nin platform/tarih
     çözümü **önce** aşama 0'a baktığı için künyedeki "Koşum tarihi"
     **sessizce ek koşumun tarihi** oluyordu. Ölçüm: ana koşum 2026-12-23
     iken künye 2026-12-25 gösteriyordu. Artık ek koşumda aşama 0'ın
     özeti kullanılmıyor; tarih, ek koşumda **koşmayan** aşama 4/5/3/1'in
     özetlerinden, yani ana koşumdan geliyor.
  3. **"Tek, eksiksiz son dosya" ÖLÇÜLDÜ** (madde 8, maddenin istediği
     denetim): ana koşumun sonuç zip'indeki **19 dosyanın 19'u** ek
     koşumun zip'inde de var; üstüne 3 dosya ekleniyor (eski sıralama,
     koşum kaydı, yeni aşama 7 özeti). PLIP ve `complexes/` zaten sonuç
     zip'inde değildi, yani kayıp sayılmıyor. Denetim teste bağlandı.
  4. **"Gelişmiş" sekmesi** (Arat'ın kararı) kuruldu: A68 adım aralığı ve
     A69 test seçimi "Tara"dan **taşındı**, yerlerine yönlendirme kaldı.
     Kural (i): seçenekler yinelenmiyor. Kural (ii): değişiklik hem sekme
     rozetinde hem **"Ne olacak?" kutusunda tek tek** yazıyor — eskiden
     yalnızca bir SAYI vardı ("3 ayar değiştirildi") ve o da kutunun
     kendi başlığındaydı; kutu ayrı bir sekmeye taşınınca "Şifreli
     gönder"e basan kişi onu hiç görmeyebilirdi. Ayar adları kayıttan
     geliyor. Kural (iii) ve (iv) de tutuyor.
  5. **"Yerine yenisi geçti" işareti** yapıldı: ek koşum bırakılınca
     "Sonuçlar" sekmesinde bir kutu açılıyor ve indirilecek **doğru
     dosyanın** hangisi olduğunu yazıyor. Eski sonuç ekrandan
     **kaldırılmıyor**: ek koşum bitmeyebilir, elde olanı silmek olmayan
     bir şeyi vadetmek olurdu.
  6. `tests/test_yan_hedef_olcumu.py` **98 → 144 denetim.**
- **YAPILDI — DÖRDÜNCÜ İŞ (25 Aralık 2026, kod oturumu): elle yükleme
  yolu ve ek koşum zinciri.**
  1. **Elle yükleme yolu** kuruldu. Ek koşum normalde ana koşumun
     paketini **sunucudan** okuyor; o paket işin 7 günü dolunca siliniyor.
     Artık defterde bir kutu var: indirilen sonuç zip'inin yolunu yazınca
     işçi sunucuya **hiç gitmiyor**. Dosya **sunucuya yüklenmiyor** —
     sunucudaki girdi tavanı 8 MB, sonuç paketi bundan büyük olabilir ve
     dosyanın sunucudan geçmesine gerek de yok.
     **Ölçüldü (gerçek örnek paketle):** 74 üyenin 73'ü açıldı (atlanan
     tek üye `.nojekyll`, izinli uzantı listesinde yok), 3,7 MB, ve o
     dosyadan **sürülebilen aşamalar 5-6-7** çıktı — yani ek koşumun
     istediği her şey var. `interim/` yok; bu **dürüst sınır** olarak
     yazılıyor (aşama 1-4 bu dosyadan koşturulamaz).
     **Güvenlik ölçüldü:** yüklenen zip güvenilmez girdi sayılıyor; yol
     kaçışı (`../../`), sürücü harfi ve izinsiz uzantı denemelerinin
     **dördü de** engellendi, kök dışına hiçbir dosya çıkmadı.
     Sunucudaki paket okunamazsa hata artık elle yolu **öneriyor**.
  2. **Ek koşum zinciri** açıldı ve bir kusur kapandı. A70'te kart, iş bir
     ek koşumsa **baştan gizleniyordu**: yani zincir (iş 1 → iş 2 işlemci
     → iş 3 GPU) sayfadan **hiç kurulamıyordu**. Artık gizlenmiyor;
     **koşmuş** ek analizler listeden düşüyor, kalanlar teklif ediliyor.
     Koşmuş olanlar **iki kaynaktan** biliniyor: işin kendi özeti (her
     zaman var, son halkayı bilir) ve paketteki kayıt (zincirin tüm
     geçmişi, yalnızca rapor açıksa). Hepsi koştuysa kart **sessizce
     kaybolmuyor**, zincirin bittiğini yazıyor.
     **Ölçüldü:** iş 2'nin devam paketi iş 1'inkinin **her dosyasını**
     taşıyor ve iş 3 (CNN) kendi başlangıç aşamasından (5) sürülebiliyor;
     GNINA'nın ihtiyacı olan üç dosya zincirin sonunda duruyor.
  3. `tests/test_yan_hedef_olcumu.py` **144 → 193 denetim.** İçinde
     uçtan uca bir kanıt var: sunucu kasıtlı olarak ulaşılmaz
     yapılıyor ve paket yine de açılıyor — yani "dosya sunucuya
     gitmiyor" koda bakarak değil, **koşturarak** doğrulanıyor.
- **AÇIK KALAN (A71 bu yüzden hâlâ kapanmıyor):**
  1. **Yan hedefleri çoğaltmak** (madde 5): yeni hedef eklemek Arat'ın
     **bilimsel kararı**; bu madde aday listesi yazmıyor. Her yeni hedef
     için doğrulanmış reseptör, redocking (RMSD < 2 Å), yan etki
     gerekçesi ve kaynak gerekiyor.
  2. **Gerçek Colab'da uçtan uca deneme:** yapılmadı (A40/8-c de açık).
     Maddenin kalan tek kod işi yok; bu madde artık **yalnızca** bu
     denemeyi ve Arat'ın hedef kararını bekliyor.
- **ARAT'IN İSTEĞİ / KARARLARI:**
  1. GNINA skorlaması ("CNN") **yan hedeflerle birlikte dursun**; oraya bir
     **"Ek skorlamalar"** bölümü açılsın. GNINA gibi başka şeyler de ileride
     eklenebilsin. (Bu, A70'teki "CNN ekle düğmesi nerede?" sorusunun
     cevabı: yan hedeflerin durduğu yerde.)
  2. **Yan hedefler çoğaltılsın** (katalogdan daha fazla yan hedef).
  3. Yan hedefler için **"aynı koşumda"** ve **"ayrı bir koşumda"**
     seçenekleri olsun.
  4. *(14:49)* Gelişmiş yan hedefler ve ek skorlamalar için **ayrı bir sekme**
     eklenebilir; **ama asıl koşum sayfasında da küçük bir bölme** olsun ve
     **en çok kullanılacak seçenekleri** o bölme taşısın.
  5. *(14:59)* Yanıtlar ve yeni soru: (a) GNINA için "aynı koşumda"
     seçeneği, (b) sekmeler, (c) küçük bölmenin içeriği için aşağıdaki
     "Arat'ın yanıtları" bloğuna bak. Yeni soru: **ek koşum, ana koşumun
     sonucunu kullanıcı dosya yüklemeden otomatik almalı; bitince son sonuç
     dosyası tek başına yetmeli** → madde 8.
- **KODDAN ÇIKAN ÖNEMLİ BULGU — yan hedef taraması bugün işçi yolunda
  gerçek bir ölçüm DEĞİL (okundu, ölçülmedi):**
  * `src/capraz_hedef.py` (`yan_hedef_isaretle`) yan hedeflere hiçbir
    molekül **yerleştirmiyor**. Başka hedeflerin **tamamlanmış**
    `<hedef>/results/consensus_ranking.csv` tablolarını ligand kimliğiyle
    birleştiriyor. İşçinin kendi uyarısı da aynısını söylüyor (`src/is_isci.py`
    `girdiyi_dogrula`): işaret ancak o hedeflerin tamamlanmış bir koşumu
    varsa çıkar, "bu Colab'da yoksa yan hedef kolonu HİÇ oluşmaz". İşçi yalnızca
    ana hedefi koşturuyor. Yani kullanıcının kendi molekülleriyle Colab'da, yan
    hedef seçili olsa bile bugün büyük olasılıkla **hiçbir şey ölçülmüyor.**
    Colab'da yan hedef seçili bir koşum yapıp kolonun oluşup oluşmadığına
    **bakılmadı**; kod oturumunun ilk işi bunu ölçmek.
  * `docs/hesapla.html`, "3. Yan hedef taraması" kutusu: "Her ek hedef
    taramayı yaklaşık yarım saat uzatır." Bu süre doğrudan yerleştirme için
    ölçülmüştü (A20); işçide o yol yok. Cümle işçi yolunda büyük olasılıkla
    **yanlış**: kullanıcı yan hedef seçip süre ödeyeceğini ve sonuç alacağını
    sanıyor. Kusur 31/35 ailesi (yapılmayan iş yapılmış gibi görünüyor).
    Sayfa metni ve "Ne olacak?" kutusu gerçeğe göre düzeltilecek.
  * Gerçek yan hedef ölçümü A21'in "açık kalan kısım (a)"sı: adayları yan
    hedeflere **doğrudan yerleştirmek**. **Bu madde ona dayanıyor:** doğrudan
    yerleştirme yokken "aynı koşumda / ayrı koşumda" seçeneğinin koşturacağı
    bir şey yok. Yani A71'in ilk işi A21(a): aday × yan hedef kadar Vina
    yerleştirmesi (işlemci, GPU gerekmez).
- **Tasarım önerisi (Arat'ın onayını bekliyor):**
  1. **Kayıt yolu.** Her ek analiz tek yerde tanımlı olsun: sade adı, ne
     yaptığı, ortamı (işlemci / GPU), indirme boyutu, ölçülen süre (yoksa
     "ölçülmedi"), **sıralamayı değiştirir mi** (GNINA evet; yan hedef hayır,
     yalnızca etiket ve ⚠), "aynı koşumda / ayrı koşumda" desteği. Sayfa listeyi
     bu kayıttan üretsin: yeni ek analiz kayda girince kendiliğinden seçenek
     olur (A69'daki kayıt yolunun aynısı; elle liste yazılmaz).
  2. **İki çalışma biçimi.** (i) *Aynı koşumda:* ana koşumun içinde seçilen
     ek analizler koşar. (ii) *Ayrı koşumda:* ana koşum bitince, istenirse,
     yalnızca o ek analiz için ikinci bir koşum (A70'teki ek koşum
     mekanizması). Aynı mekanizma hem GNINA'yı hem yan hedefleri taşır.
  3. **Ortam farkı önemli.** Yan hedef = **işlemci** (Vina); GNINA = **GPU**.
     Ayrı koşumda aynı ortamı isteyen ek analizler tek koşumda birleştirilsin;
     yan hedef yerleştirmesi GPU'lu oturumda koşmasın (kısıtlı ücretsiz GPU
     kotasını boşa harcamamak için). Sayfa her ek koşum için hangi Colab
     oturumunun (işlemci / GPU) açılacağını söylesin.
  4. **Sıralamayı değiştirenle etiketleyen ayrı davransın.** GNINA ek koşumu
     iki sıralama üretir (A70'teki karar: CNN'li olan görünür, CNN'siz eski
     sıralama gelişmiş bölümde kapalı); yan hedef ek koşumu yalnızca etiket
     ekler, sıralama değişmez. Kayıttaki "sıralamayı değiştirir mi" işareti
     sayfaya hangisini yapacağını söyler.
  5. **Yan hedefleri çoğaltma.** Katalogdaki her hedef zaten yan hedef olarak
     seçilebiliyor (A49); "çoğaltmak" yeni hedef eklemek demek. Her yeni hedef
     için gerekenler: doğrulanmış reseptör yapısı, **redocking** (kristal
     ligandını RMSD < 2 Å ile yeniden üretmek; A50'de karbonik anhidraz
     hedefleri bu denetimi geçemedi), yan etki olarak neden önemli olduğu ve
     **kaynağı** (kural 7). Hangi hedeflerin ekleneceği Arat'ın bilimsel kararı;
     bu madde aday listesi yazmıyor, uydurmuyor.
  6. **Yerleşim (ARAT KARAR VERDİ, 25 Aralık 2026, 14:49; önceki "ana
     sayfada kapalı alt bölüm" önerimin yerine geçer).** İki yer olacak:
     * **Asıl koşum sayfasında ("Tara" sekmesi) küçük bir bölme:** yalnızca en
       çok kullanılacak seçenekler.
     * **Ayrı bir sekme:** gelişmiş yan hedefler ve ek skorlamalar (katalogdaki
       bütün yan hedefler, her ek analiz için "aynı koşumda / ayrı koşumda",
       işlemci/GPU notları, boyut ve süre bilgisi).
     **Sayfadan okunanlar (kod, ölçüm değil):** `docs/hesapla.html` zaten
     sekmeli: "Tara", "Sonuçlar", "Nasıl çalışıyor", "Gizlilik ve SSS" (A61/1,
     A62; sekme kodu üç sayfada ortak olan `docs/sekme.js`). "Tara" içinde
     numaralı kartlar var: 1 Hedef, 2 Moleküller, 3 Yan hedef taraması,
     4 Derinlik, 5 "Ne olacak?", 6 Şifreli gönder. Yeni sekme bu düzene
     eklenir; yeni bir sayfa ya da yeni bir düzen gerekmiyor. `sekme.js`te
     sekme başlığına küçük bir işaret (rozet, `data-rozet`) koyma düzeneği
     var (satırlar 69–73 ve 130–132 okundu; dosyanın tamamı okunmadı).
     **Kurallar (kod oturumu bunlara uysun):**
     (i) **Her seçenek yalnızca BİR yerde yaşar.** Aynı kontrol hem "Tara"da
     hem yeni sekmede olursa iki kopya birbirinden ayrışabilir (biri "yok",
     biri "seçili" der) ve kullanıcı hangisinin geçerli olduğunu bilemez.
     Küçük bölmede olanlar sekmede yinelenmez; sekmede "en sık kullanılanlar
     Tara sekmesinde" diye bir yönlendirme satırı durur, "Tara"daki bölmede de
     "daha fazlası Gelişmiş sekmesinde" düğmesi durur. Paneller aynı sayfada
     olduğundan tek bir form durumu paylaşılır; ayrıca bir gönderme adımı
     gerekmez.
     (ii) **Sekmede yapılan değişiklik "Tara"da GÖRÜNÜR kalsın** (A33 ve
     kural 6-7: gizli kalan ayar sonucu sessizce değiştiremez). İki yer:
     sekme başlığındaki işaret ("N ayar değişti") ve "5. Ne olacak?" kutusunun
     içindeki satır: "Gelişmiş sekmede varsayılandan farklı N ayar var: …"
     (hangi ayarlar olduğu tek tek yazılı). "Şifreli gönder" düğmesine basılan
     yerde bu satır görünür olmalı.
     (iii) **Sekme adı adrese yazılmaz.** Sayfanın adresinin "#" kısmı
     eşleştirme dizesini, yani şifre anahtarını taşıyor (`hesapla.html`
     yorumu); sekme adı oraya yazılırsa dize bozulur. Yeni sekme de aynı
     kurala uyar.
     (iv) **Sekme ilk açılışta kapalı sekmedir, içindeki paneller de açılıp
     kapanır, varsayılan kapalı** (A69'daki karar). Kırmızı uyarılar (kapı
     kapatma vb.) A69'daki gibi seçimin üstünde durur.
     (v) **Küçük bölmede, ölçmeyen bir şeyi ölçüyormuş gibi gösterme.** Yan
     hedef, bu maddenin başındaki bulguya göre bugün işçi yolunda ölçüm
     yapmıyor; A21(a) yapılmadan "Tara"daki küçük bölme yan hedef seçimini
     yine sunuyorsa, o bölme dürüst bir uyarı taşımalı ya da seçenek kapalı
     (devre dışı) gösterilmeli. Hangisi olacağı A21(a)'nın durumuna bağlı.
  **"En çok kullanılacak" listesi ÖLÇÜLMEDİ.** Site yeni ("bu sayfa uçtan uca
  bir kez çalıştı"); gerçek kullanım verisi yok. Aşağıdaki liste bir TAHMİN,
  Arat'ın kararı:
     * Küçük bölme (öneri): yan hedef seçimi "varsayılan / yok / seçtiklerim"
       (bugünkü "3. Yan hedef taraması" kartı bunun çekirdeği olur) ve tek bir
       evet/hayır: "Sonradan GNINA (CNN) ile ek skorlama istiyorum", varsayılan
       **hayır**, yanında kısa not: GPU'lu ayrı bir Colab oturumu ister.
     * Ayrı sekme (öneri): katalogdaki bütün yan hedefler, her ek analiz için
       "aynı koşumda / ayrı koşumda", her ek analizin ortamı/boyutu/süresi
       (kayıt yolundan), ileride eklenecek ek skorlamalar.
  7. **Süre tahmini seçime göre** ("Ne olacak?" kutusu). Yan hedef için ölçülen
     tek sayı ~87,5 s/ligand (başka bir makinede, 4 paralel iş); Colab'da
     ölçülmedi, yani sayfa ya `hiz_kaydi` yoluyla ölçülmüş sayı verir ya da
     "ölçülmedi" der.
  8. **Ek koşumun girdisi ve sonucu (Arat'ın sorusu, 25 Aralık 2026, 14:59).**
     Arat'ın istediği: (1) ek koşum, ana koşumun sonucunu **kullanıcı dosya
     yüklemeden, otomatik** almalı; kullanıcı yalnızca **isterse** dosya
     yüklemeli. (2) Skorlama ve yan hedef işleri bitince **son sonuç dosyası
     tek başına yetmeli**: sanki her şey tek bir ana koşumda koşmuş gibi;
     en doğru ve tek gerekli dosya o olmalı.
     **Bugünkü akış (koddan okundu):** kullanıcı bize dosya GÖNDERMİYOR.
     İşçi (kullanıcının Colab'ında) sonucu **şifreli** olarak sunucuya
     bırakıyor; anahtar yalnızca sayfa adresindeki eşleştirme dizesinde
     duruyor (sunucuya gitmez); sayfa sonucu kullanıcının tarayıcısında
     çözüyor. Sunucuyu işleten kişi molekülleri ve sonuçları okuyamaz
     (`sunucu/src/is.js` başlığı, `sunucu/IS_BICIMI.md`). **Ek koşum bu
     özelliği BOZMAMALI:** sunucuya hiçbir şey düz metin gitmeyecek.
     **Otomatik girdi (öneri):** işçi her aşamadan sonra sunucuya şifreli
     bir **devam paketi** (`ara`) bırakıyor; tavan 20 MB, gerçek koşum
     ağaçlarında ölçülen 3,4–3,8 MB (`sunucu/src/is.js`, 24 Aralık ölçümü).
     Bunu yalnızca işçi okuyabilir (sayfa okuyamaz). Sunucu okurken yalnızca
     iki şeye bakıyor: işin süresi dolmamış mı (7 gün) ve işçi belirteci
     doğru mu. İşin "bitti" durumunda olmasına **bakmıyor**; işçinin bitişte
     devam paketini sildiğine dair kod da **bulunmadı** (arama yapıldı, dosya
     tam okunmadı). Önerilen akış: sayfa yeni bir iş açar; yeni işin şifreli
     girdisine "kaynak iş: <kod>" ve eski işin anahtarını koyar (sayfa o
     anahtarı zaten biliyor); yeni işi alan işçi eski işin devam paketini
     kendisi indirip çözer ve kaldığı yerden devam eder (aşama 5'in GNINA
     kısmı / yan hedef yerleştirmesi, aşama 6, aşama 7). **Kullanıcı hiçbir
     dosya yüklemez.** Sunucuda değişiklik gerekmeyebilir (belirteç ve süre
     dışında denetim yok); **ölçülmedi, kod yazılmadı.** Kalan tek kullanıcı
     adımı ana koşumdakiyle aynı: yeni Colab oturumuna yeni eşleştirme
     dizesini yapıştırmak. Eski işin anahtarını yeni işin (şifreli) girdisine
     koymak, ikisinin de aynı kullanıcıya ait olması koşuluyla sorun
     değil; kod oturumu bunun güvenlik etkisini yazıp Arat'a göstersin.
     **Sınırlar:** (a) devam paketi işin 7 günlük süresi dolunca silinir;
     eski bir iş için otomatik yol çalışmaz ve sayfa bunu açıkça söyler
     ("devam paketi sunucuda yok"). (b) Sayfa eski işin eşleştirme dizesini
     bilmiyorsa (kullanıcı dizeyi kaybettiyse) otomatik yol yine çalışmaz.
     **Elle yükleme yolu (yalnızca kullanıcı isterse):** 7 günü geçmiş iş
     ya da başka bir bilgisayardan indirilmiş sonuç için. Dosya sunucuya
     DEĞİL, doğrudan Colab defterindeki dosya seçiciye yüklenir: sunucudaki
     girdi tavanı 8 MB, sonuç paketi 90 MiB'a çıkabiliyor ve dosyanın
     sunucudan geçmesine gerek yok. Kullanıcının indirdiği sonuç zip'inde
     `results/`, `figures/`, `site/`, `logs/` ve beş küçük `docking/` dosyası
     var (`SONUC_DOCKING_DOSYALARI`: en iyi pozlar, ilk üç poz, etkileşimler,
     kutu, temiz reseptör); `interim/` ve `docking/`un büyük kısmı yok. GNINA'nın
     ihtiyacı (poz SDF'i, reseptör, kutu) o zip'te var. **Doğrulanmadı:**
     aşama 6'nın yalnız `results/docking_results.csv` ile yetinip yetinmediği
     (`ASAMA_GIRDILERI` yalnızca onu yazıyor, ama kodun başka ara tablo
     okuyup okumadığına bakılmadı). Kod oturumu önce bunu denetlesin; yetmiyorsa
     yükleme yolu o zip'ten çalışmaz ve sayfa bunu açıkça söylemeli.
     **Tek, eksiksiz son dosya:** ek koşum eski işin TÜM çalışma ağacını geri
     kurar (`results`, `figures`, `site`, `logs`, `interim`, `docking`; PLIP
     çıktıları hariç, aşağıda) ve aşama 7 sonuç paketini bu ağacın tamamından
     kurar. Yani yeni işin sonucu bir yama değil, **tam** pakettir;
     kullanıcı yalnızca onu indirir, eski işin dosyası gereksizleşir.
     "Sonuçlar" sekmesi eski işi "yerine yenisi geçti" diye işaretleyip
     yeni işe yönlendirsin. Dört dikkat noktası:
     (i) **Eski (CNN'siz) sıralama kaybolmasın.** Aşama 6
     `results/consensus_ranking.csv`'yi eziyor. Arat'ın kararı (14:34)
     iki sıralamanın da dosyada olması; bu yüzden ek koşum, aşama 6'yı
     koşturmadan ÖNCE eski sıralamayı ayrı bir adla saklamalı.
     (ii) **Eski dosyadaki hiçbir şey yeni dosyada eksik kalmasın.** PLIP'in
     19 MB'lık çıktısı ve `complexes/` ne devam paketinde ne sonuç
     paketinde var (`KOSUM_ATLANAN`), yani bunlar kayıp sayılmaz.
     `interactions.json` küçük ve ikisinde de var; ek koşumda aşama 5'in
     GNINA-yalnız kipi ona dokunmamalı ya da yeniden üretmeli (A70: PLIP'in
     yeniden koşma maliyeti ölçülmedi).
     (iii) **Künye (ARAT ONAYLADI, 25 Aralık 2026, 15:09: "kalsın").** Dosya her bakımdan tek
     koşumun ürünü gibi dursun: tek dosya, tek sıralama sayfası, tek tablo
     takımı. AMA künyede bir satır kalsın: "Bu sonuç iki koşumda üretildi:
     ana koşum <tarih>; ek koşum <tarih>: GNINA, yan hedefler (GPU / işlemci)."
     Sebep: sıralamanın bileşenleri değişti (CNN'li / CNN'siz); referans ilacın
     aynı bileşenlerle skorlanıp skorlanmadığı sonucu okuyan için önemli;
     ve projenin "ölçülmeyeni sessizce temiz gösterme" ilkesi (kural 6-7)
     sonucun nasıl üretildiğinin dosyada okunabilmesini istiyor. Satır
     kapalı bir ayrıntı olabilir; sonucu kalabalıklaştırmaz.
     (iv) **İki ek analiz birlikte seçilirse.** Yan hedef yerleştirmesi
     işlemci (Vina), GNINA GPU ister. GPU kotasını boşa harcamamak için
     (madde 3) ikisi ayrı oturumlarda koşar: iş 1 → iş 2 (yan hedefler,
     işlemci) → iş 3 (GNINA, GPU). Her biri bir öncekinin devam paketini
     okur; SON işin sonucu tek dosya olur. (Yan hedefler "aynı koşumda"
     seçilirse ana işin içinde koşar ve zincir kısalır.)
     **Test önerisi:** (1) ana koşumdan sonra ek koşum, dosya yüklenmeden
     başlıyor mu; (2) eski işin zip dosya listesi, yeni işin zip'inde
     eksiksiz bulunuyor mu (yenide fazlalar olabilir); (3) iki sıralama da
     yeni dosyada var mı, CNN'li olan açık mı; (4) 7 günü geçmiş iş için
     otomatik yol açık bir hata veriyor mu ve yükleme yolunu öneriyor mu;
     (5) künye satırı var mı. **Devam yolu gerçek Colab'da hâlâ denenmedi
     (A40/8-c);** bu özelliğin ilk gerçek denemesi onu da kapatır.
- **Arat'ın yanıtları (25 Aralık 2026, 14:59):** (a) GNINA için "aynı
  koşumda" seçeneği: önerime **evet**. (b) Sekmeler: "Skorlamalar ve yan hedef
  için ayrı bir sekme olsun, kalanını önerdiğin gibi yap." **Benim
  yorumum (Arat yanlışsa düzeltsin):** iki sekme olacak: **"Ek analizler"**
  (ek skorlamalar + yan hedefler) ve **"Gelişmiş"** (A68 adım aralığı ve elle
  başlangıç + A69 test seçimi ve kapı; içinde açılıp kapanan, varsayılan
  kapalı paneller). (c) "Tara"daki küçük bölmenin içeriği: önerime **evet**.
  Sekmelerin sırası ve ayrıntılı adları kod oturumunda belirlenir.
- **Karar (Arat, 25 Aralık 2026, 15:09):** künyede "iki koşumda üretildi"
  satırı **KALSIN** (madde 8, iii). Bu maddede açık karar kalmadı.
- **Test önerisi:** Colab'da yan hedef seçili ve seçilmemiş iki koşum
  (kolon oluşuyor mu?); doğrudan yerleştirme yapılınca "ölçülmedi" ve
  "ölçüldü, temiz" ayrımı korunuyor mu (A21 dört durum); ayrı koşum yalnızca
  istenen ek analizi koşturuyor mu ve ana sonucu bozmuyor mu.
- **Bağlantılı:** A70 (ek koşum mekanizması ve GNINA), A21 (a), A20, A49, A50,
  A33 (gelişmiş seçenekler kuralı), A69 (kayıt yolu).

### A67. Uygulanabilirlik eşiğinin ÖLÇÜLMÜŞ karşılığı sitede yazmıyor — KAPANDI (27 Aralık 2026) — ORTA

- **Durum:** KAPANDI. (25 Aralık 2026'da yayın denetimi Y7'den çıktı; 27 Aralık 2026'da kod oturumunda yapıldı.)
- **27 ARALIK 2026'DA YAPILAN.**
  - **Ölçüm artık HER KOŞUMDA yapılıyor, bir kerelik değil.** `admet_modelleri.esik_basarisi()` yeni: sınav (test) kümesindeki her molekülün **eğitim katlamasına** en yakın komşusunun Tanimoto'su bulunuyor, moleküller eşiğin (0,30) altında ve üstünde diye ikiye ayrılıyor, ROC-AUC iki grupta **ayrı** hesaplanıyor. Fazladan model işi yok: sınav kümesi, etiketleri ve olasılıkları eğitimin kendi içinde zaten elde.
  - **Neden yalnızca eğitim katlaması.** Dosyadaki bütün moleküllere bakılsaydı her sınav molekülü **kendini** bulurdu ve yakınlık 1,0 çıkardı; böyle bir ölçüm hiçbir şey ölçmez. Teste bu durumu gösteren bir denetim kondu.
  - **Hesap TEK YERDE.** BBB kartı da aynı işlevi çağırıyor, kendi kopyasını yazmıyor; eşik de oradan geliyor (`_AM.UZAK_TANIMOTO`). İki yere yazılsaydı biri değişince ikisi farklı şey ölçerdi.
  - **Karta yazılıyor:** `uygulanabilirlik_basarisi` (eşik, eğitim/sınav sayıları, sınav yakınlık ortancası, iki yan için n / ROC-AUC / doğruluk / dengeli doğruluk). Hem ADMET uç noktalarının kartlarında hem BBB kartında. Kartlar zaten aşama 2'nin özetine, oradan da `site/veri.json` künyesine giriyor — yani yeni bir boru hattı gerekmedi.
  - **SAYI UYDURULMUYOR:** bir yanda 10'dan az molekül kalırsa ya da o yan tek sınıflıysa ROC-AUC **tanımsızdır**: `None` yazılıyor ve **sebebi** de yazılıyor. "Bakılmadı" ile "bakıldı, sonuç şu" ayrı şeyler (E3).
  - **Kart sürümleri artırıldı** (ADMET 3 → 4, BBB 3 → 4), yani eski kart sessizce kullanılmıyor: uyarı basılıp model yeniden eğitiliyor. Yeniden eğitim **veriyi tekrar indirmez** (veri seti diskte önbellekli) ve tohum sabit olduğu için **aynı modeli** yeniden üretir — yayındaki sayılar değişmez, yalnızca kart zenginleşir. Önbellek parmak izi `AM.KART_SURUMU`'nu okuduğu için orada elle değiştirilecek bir sayı yok.
  - **Sayfada (aşama 7):** "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI" diye yeni bir paragraf. Her uç noktanın eşik altı / üstü ROC-AUC'si, kaç uç noktada düştüğü, ve ROC-AUC 0,5'in ne demek olduğu ("yazı tura kadar"). Kayıtta yoksa paragraf **"bu koşumun kaydında YAZMIYOR"** diyor (kural 7). Eski paragraftaki "bu sınır uydurulmadı, ölçüldü" cümlesi duruyor; eksik olan **dayanağı** eklendi.
  - **`hesapla` sayfasında:** künye tablosuna "Yakınlık eşiğinin ölçülmüş karşılığı" satırı. Sayılar **kullanıcının kendi koşumunun** kartlarından (`k.bbb_kart`, `k.admet_etiket_kartlari`); `hesapla.js` içinde hiçbir sayı yazmıyor. Kayıt yoksa satır yine "bu koşumun kaydında yazmıyor" diyor.
  - **İngilizcesi yazıldı:** iki Python cümlesi (`sayfa_ingilizce.py`, sözlük 503 → 505 anahtar) ve üç JS anahtarı (`dil-en.js`). **Bilinen sınır, bu cümleye özgü değil:** çeviri anahtarının içinde uç nokta **adları** düz metin geçiyor (yer tutucu olan yalnızca sayılar), yani kullanıcı bir kısım uç noktayı kapatırsa (A69) anahtar başka olur ve cümle İngilizce sayfada Türkçe kalır. Hemen üstündeki "SINIR — BU KÜTÜPHANE..." cümlesi 25 Aralık'tan beri aynı biçimde çalışıyor; düzeltmesi uç nokta adlarını da yer tutucu yapmayı gerektirir ve `docs/dil.js`i de ilgilendirir (A83'teki açık soruyla aynı aile).
  - **DOĞRULANDI:** P-gp uç noktası baştan eğitilip işlev koşturuldu, ölçüm betiğinin sayılarıyla **birebir** aynı çıktı: eşik altı **0,5364** (32 molekül), eşik üstü **0,8968** (263 molekül), tam test ROC-AUC **0,8846**. Yani maddedeki "P-gp'de 0,897 → 0,536" sayısı kodun kendi hesabından da aynen çıkıyor. (Diskteki modeller bu makinenin scikit-learn sürümüyle açılamadığı için karşılaştırma yeniden eğitimle yapıldı; tohum sabit olduğu için model aynı çıkıyor.)
  - **Testler:** `tests/test_admet_etiket.py` 198 → 227 denetim, `tests/test_asama7.py` 399 → 407 denetim.
  - **Projenin kendi denetimi benim metnimi yakaladı.** `tests/test_is_kuyrugu.py`, `hesapla` sayfasında "ROC-AUC" sözcüğünün hemen ardından rakam gelmesini yasaklıyor: sayfaya sabit yazılmış bir başarı sayısı, başka bir kütüphaneyle eğitilmiş modelin başarısını bugünkü koşuma mal eder. Benim cümlemdeki "ROC-AUC 0,5" bir ölçüm değil, "yazı tura" seviyesinin **tanımıydı** — ama denetim bunu ayırt edemez. Denetimi gevşetmek yerine cümle "0,5'lik bir ROC-AUC" diye yeniden kuruldu: anlam aynı, kural duruyor. Aynı söz yayın sayfasında da aynı biçimde yazıldı (iki yerde iki türlü yazmamak için). Kendi testimin kurgusunda bir hata buldum ve düzelttim: eşiğin iki yanına 0,9/0,1 ve 0,55/0,45 vermiştim, ikisi de ROC-AUC 1,0 çıktı — çünkü **ROC-AUC sıralama ölçer, büyüklük değil**. Kod doğruydu, test yanlıştı.
- **Sorun:** Sayfa "en yakın komşu Tanimoto 0,30'un altında — bu tahmin
  modelin eğitim kimyasının DIŞINDA" diyor. 25 Aralık'ta bu eşiğin
  gerçekten hataya karşılık geldiği **ölçüldü** (on uç noktanın onunda da
  eşiğin altında ROC-AUC daha düşük; ortalama düşüş 0,161; P-gp'de 0,897 →
  0,536). Ama bu sayılar **hiçbir sayfada yazmıyor**: okuyan kişi uyarının
  bir ölçüme mi yoksa bir tahmine mi dayandığını göremiyor. Kusur 35
  ailesinin aynısı — ölçülmüş bir şeyin ölçüldüğü söylenmiyor.
- **Ne yapılacaktı (kod işi) — HEPSİ YAPILDI:** Model kartına uç nokta başına "eşik altı /
  üstü ROC-AUC" alanları eklensin (ölçüm betiği `olcumler/y7_cikti/`
  içinde hazır; yeniden eğitim gerekmiyor, modeller diskten yükleniyor),
  aşama 2 bunu özete yazsın, aşama 7 ve `hesapla` sayfası etiket
  açıklamasında göstersin. Sayı uydurulmayacak: kartta yoksa "bu koşumun
  kaydında yazmıyor" denecek (kural 7).
- **Ölçüm:** `olcumler/y7_cikti/sonuc.txt` ve `sonuc.json`.
- **Bağlantılı:** A2 (ADMET kapsamı), A22/A23 (P-gp ve hERG etiketleri),
  yayın denetimi Y7 ve E2.

### A2. ADMET VE FİLTRE KAPSAMI — KISMEN KAPANDI (18 Aralık 2026) — YÜKSEK
- **KAPANAN KISIM (ilaç benzerliği kuralları + yapısal uyarılar + doğal ürün
  skorları):** Arat'ın onayladığı karar tablosu uygulandı. Yeni modül
  `src/filtreler.py`; her eşiğin kaynağı yanında. Eklenen etiketler: Ghose,
  Muegge, NIH uyarıları, SA skoru, NP skoru. Zaten olanlar (Lipinski, Veber,
  QED, PAINS, Brenk) artık aday başına rapora ve siteye çıkıyor.
  **Eleyen kapı DEĞİŞMEDİ** ve ölçüldü: geçiş oranı %52.5 olarak aynı kaldı,
  yani yeni filtreler tek bir molekül bile kaybettirmedi. Testler:
  `tests/test_filtreler.py` (72 denetim). Beş hedefin aşama 2/6/7'si WSL'de
  yeniden koştu.
- **BİLEREK EKLENMEYENLER (sebebiyle, kodda ve sitede yazılı):** Egan
  (sayısal sınırı doğrulanamadı, özgün yöntem kutu değil elips),
  lead-likeness (LogD gerektiriyor), üçler kuralı (fragman kuralı).
- **METABOLİZMA ("M") KAPANDI (23 Aralık 2026):** beş CYP450 enzimi
  eklendi — CYP3A4 (CHEMBL340), CYP2D6 (CHEMBL289), CYP2C9 (CHEMBL3397),
  CYP2C19 (CHEMBL3622), CYP1A2 (CHEMBL3356). P-gp/hERG ile **aynı yoldan**:
  ChEMBL IC50 → 10 µM sözleşmesi → Morgan + 8 tanımlayıcı → iskelet bölmesi
  80/20 → RandomForest. **ELEME YOK**, yalnızca etiket; ölçüldü ve kapıdan
  geçen molekül sayısı EGFR'de 105 → 105, yani değişmedi.
  Ölçülen başarı (test ROC-AUC): CYP2D6 0,880 (6 593 molekül) · CYP1A2
  0,874 (4 298) · CYP3A4 0,837 (9 633) · CYP2C9 0,806 (5 743) · CYP2C19
  0,789 (3 638). Hepsi P-gp (0,885) ve hERG (0,830) ile aynı aralıkta.
  **KAPSAM SINIRI, ÖNEMLİ:** ölçülen şey **inhibisyon** (ilaç-ilaç
  etkileşimi), molekülün o enzimde **YIKILIP yıkılmadığı değil**. Substrat
  olma ayrı bir deney türüdür (metabolik kararlılık) ve ChEMBL'in bu
  sorgusunda yoktur. Kolon adlarında bu yüzden "inhibisyonu" yazıyor.
  Yani A2'nin metabolizma başlığındaki iki sorudan **biri** cevaplandı.
- **TOKSİSİTE ("T") EKLENDİ (23 Aralık 2026):** iki uç nokta.
  **DILI** (karaciğer hasarı) — TDC derlemesi, kaynağı ABD FDA Ulusal
  Toksikolojik Araştırma Merkezi; 469 molekül, test ROC-AUC 0,914.
  **Ames** (mutasyon riski) — TDC derlemesi; 6 994 molekül, test ROC-AUC
  0,857.
  **YENİ BİR VERİ YOLU AÇILDI.** Bu ikisi ChEMBL'de bir protein hedefine
  karşılık gelmiyor, çünkü ölçülen şey bir proteine bağlanma değil,
  molekülün bütün organizmada yaptığı şey. Deney zaten "evet/hayır" diye
  bitiyor, yani etiket HAZIR geliyor ve **hiçbir eşik uygulanmıyor**.
  Model kartına bu yüzden `esik_um: null` yazılıyor; olmayan bir
  sözleşmeyi 10 µM yazarak varmış gibi göstermek, bu projenin reddettiği
  tek şey. Veri Harvard Dataverse'te duruyor ama indirme ucu bu ağdan
  403 dönüyor (ölçüldü); scikit-fingerprints ekibinin Hugging Face aynası
  kullanılıyor ve ayna doğrulandı (DILI 475, Ames 7 255 — TDC'nin
  söylediği sayılarla birebir).
  **GÜVEN ARALIĞI EKLENDİ, çünkü gerekti.** DILI'nin sınav kümesi 94
  molekül ve ROC-AUC'nin %95 aralığı **0,849–0,965** çıktı (genişlik
  0,12): yani "0,9137" rakamının son iki hanesi anlamsız. Ames'te sınav
  kümesi 1 399 ve aralık 0,838–0,876 (genişlik 0,04), orada sayı
  gerçekten dar. Aralığı yazmadan ikisini yan yana koymak, okuyana aynı
  güvenilirlikteymiş gibi gösterirdi. Artık **dokuz uç noktanın hepsinde**
  model kartında `test_roc_auc_95_aralik` var.
  **KAPSAM SINIRLARI (ikisi de sayfada yazılı):** DILI etiketi insandaki
  bildirimlerden geliyor, yani yalnızca piyasaya çıkmış ilaçlar için
  bilinebilir — hiç denenmemiş bir molekülde "hasar bildirilmemiş" demek
  **"güvenli" demek değildir**. Ames bakteride mutasyon ölçer, insanda
  kanser yapıp yapmadığını **söylemez**; bir ilk elemedir, son söz değil.
- **AÇIK KALAN KISIM:** ADMET'in A/D/E harfleri ve T'nin kalanı — emilim
  (HIA, Caco-2, logS), dağılım (plazma proteinine bağlanma, dağılım hacmi),
  atılım (klerens, yarı ömür), toksisite (DILI, Ames). Bunlar CYP'ler gibi
  **kolay değil**: protein hedefi değiller, yani ChEMBL'in hedef-IC50
  sorgusuyla GELMİYORLAR. Her biri ayrı bir veri kümesi (B3DB gibi) ve
  çoğu **regresyon** istiyor (sayı tahmini), evet/hayır sınıflandırma
  değil. Mevcut makine (`admet_modelleri.py`) yalnızca ChEMBL hedef +
  ikili sınıflandırma yapıyor; bu harfler için yeni bir yükleyici ve
  regresyon kolu gerekir. Ayrıca BBB Score ve tam CNS-MPO hâlâ yok (ikisi
  de pKa / LogD gerektiriyor).

### A2-eski. Maddenin ilk hâli (kayıt için duruyor) — YÜKSEK
- **Arat'ın talebi (18 Aralık 2026):** "Projedeki en önemli kısımlardan biri."
  Lipinski, Veber, QED gibi bilinen filtrelerin **ve Arat'ın bilmediği, bu
  projeye uygun TÜM filtrelerin** gözden geçirilmesi; hiçbirinin eksik
  kalmaması ve hepsinin projede gerçekten çalışması.
- **Bugün olan (DEVAM.md'ye dayanıyor; kod satır satır doğrulanmadı):**
  `02_bbb_admet.py` kan-beyin bariyeri (BBB) kural kapısı + ML BBB modeli
  (B3DB, 7742 molekül, ROC-AUC 0.9125) + CNS-MPO puanı uyguluyor; beyin dışı
  kapıda Lipinski + Veber + QED. Dosya adındaki "ADMET" bundan geniş görünüyor:
  **emilim, metabolizma, atılım ve toksisite tahmini yok.**
- **Gözden geçirilecek filtre aileleri (hiçbiri atlanmasın):**
  1. *İlaç benzerliği kuralları:* Lipinski (beşler kuralı), Veber, QED (var);
     Ghose, Egan, Muegge (aynı soruya farklı ölçütlerle bakan ek kural setleri).
     Başlangıç molekülü kuralları: lead-likeness, "üçler kuralı" (Rule of 3).
  2. *Yanlış alarm yapıları:* PAINS (deneylerde sahte "etkili" görünen
     yapılar), Brenk ve NIH uyarıları (reaktif, kararsız, istenmeyen
     gruplar). Doğal ürünlerde sık görülür; adayların "gerçek" olup olmadığını
     bunlar söyler. RDKit'in içinde hazır katalogları var.
  3. *Kan-beyin bariyeri (beyin tümörü için en kritik aile):* BBB kuralları,
     CNS-MPO (şu an "MPO4" sürümü kullanılıyor, tam sürüm mü olmalı kontrol
     edilecek), BBB Score, **P-gp (dışarı atma pompası)**: molekül bariyeri
     geçse bile beyin hücresi onu geri atabilir. Bu şu an hiç bakılmıyor.
  4. *Emilim:* TPSA, bağırsak emilimi (HIA), Caco-2 geçirgenliği, suda
     çözünürlük (logS).
  5. *Dağılım:* plazma proteinine bağlanma, dağılım hacmi.
  6. *Metabolizma:* CYP450 enzimlerinde (CYP3A4, 2D6, 2C9, 2C19, 1A2) yıkılma
     ve ilaç etkileşimi.
  7. *Atılım:* klerens, yarı ömür.
  8. *Toksisite:* hERG (kalp ritmi), karaciğer toksisitesi (DILI), Ames
     (genetik hasar), kardiyotoksisite, akut toksisite.
  9. *Doğal ürüne özel:* sentetik ulaşılabilirlik (SA skoru), doğal ürün
     benzerliği (NP-likeness). Doğal ürünler çoğu zaman Lipinski'yi aşar;
     kural doğal ürünler için körlemesine uygulanırsa iyi adaylar haksız yere
     kaybolur. Bu kuralın doğal ürünlerde ne kadar güvenilir olduğu
     araştırılıp yazılmalı.
- **Nasıl yapılacak (sırayla):**
  1. Kodu aç; **şu an tam olarak hangi filtrelerin hangi sınır değerlerle
     çalıştığını** Arat'a sade dille anlat (A3 ile birlikte).
  2. Yukarıdaki her aile için bir karar tablosu hazırla: ne işe yarar, eşiğin
     kaynağı, doğal ürünlerde güvenilir mi, **eler mi yoksa etiketler mi**,
     hesaplaması RDKit ile mi yoksa ek bir model gerektiriyor mu. Arat
     onaylar.
  3. Onaylananları **tek bir ortak kapıda** uygula (her hedef ve her kullanıcı
     için aynı kapı; bkz. A18).
  4. Her molekül için hangi filtreden geçti, hangisine takıldı ve neden
     raporda ve sitede görünsün. Hiçbir filtre bir molekülü sessizce
     kaybettirmesin.
  5. Test ekle; filtre eklenince kaç molekülün etkilendiğini gerçek veriyle
     **ölç** ve yaz (eskiden %52 geçiş vardı, yeni filtrelerle ne olur).
  6. Sonuçları bütün hedefler için yeniden üret.
- **Bilinen risk:** Çok filtre eklemek adayı sıfıra indirebilir. Bu yüzden her
  filtrenin eler/etiketler kararı ve eşik kaynağı açıkça yazılacak.

### A18. TEK DENEYİM İLKESİ — YENİDEN AÇILDI (18 Aralık 2026, akşam)
- **YENİDEN AÇILMA NEDENİ (Arat):** Arayüz hâlâ operatör paneli gibi
  (aşama numaraları, "Duman testi", "Çalışma alanı (çok kullanımlı)", sunucu
  yolu `/home/.../alanlar/...`, komut satırı yönlendirmesi). Arat'ın istediği
  **tek bir ana sayfa** idi; yapılan şey ise farkların çoğunu sayfaya
  açıklama yazarak kapatmaktı. Kapı hâlâ yok. Asıl iş **A33**'te; aşağıdaki
  eski "KAPANAN KISIM" yalnızca tarihçedir.
- (Eski başlık: KAPANDI, 18 Aralık 2026.)
- **KAPANAN KISIM:** denetim yapıldı (A18-D) ve farklardan **ikisi**
  giderildi. **Fark 9:** yeni "Sonuç sayfam" sekmesi — kullanıcı kendi AŞAMA
  7 sayfasını arayüzde görüyor ve indirebiliyor. **Fark 8:** yeni "Bilimsel
  ayarlar" bölümü — bariyer eşiği, aday sayısı, yerleştirme zaman sınırı ve
  üç kutu artık arayüzden verilebiliyor; bayraklar `run_all --asama-ek` ile
  yalnızca tanıyan aşamaya gidiyor. Varsayılan davranış değişmedi (sınanıyor).
  Ayrıntı: `DEVAM.md` §2.17.
- **AÇIK KALAN:** A18-D tablosundaki 1–7 numaralı farklar ve uçtan uca deneme.
- **Arat'ın talebi (18 Aralık 2026):** Proje hiçbir zaman Arat'ın kendi
  kullanımı için olmadı. Arat ve dış kullanıcılar **tamamen aynı deneyimi**
  paylaşsın. Arat'ı dış kullanıcı say. İlke daha önce de söylenmişti
  (DEVAM.md §2.3, 10 Aralık): **aynı düzeltme ikinci kez geliyor**, yani
  davranış hâlâ iki ayrı bakış açısına göre kurulu.
- **DEVAM.md'den çıkarılan, iki bakış açısını gösteren yerler (bu liste bir
  başlangıçtır, tam denetim yapılmadı):**
  1. **İki ayrı ürün yüzü:** Yayındaki site beş hedefin **benim CMNPD tarama
     sonuçlarımı** gösteriyor; dış kullanıcı ise arayüz/notebook ile kendi
     molekülünü deniyor. Kapakta "sonuçlarımız" sunumu var, kullanıcı kendi
     sonucunu orada hiç görmüyor.
  2. **İki kip:** Girdi 50'den az ise "kontrol" (hepsi yerleştirilir), fazla
     ise "tarama" (yalnızca üst dilim). Kullanıcı hangi kipte olduğunu girdi
     sayısıyla dolaylı belirliyor; aynı araç iki ayrı mantıkla çalışıyor.
  3. **Kapı iki ayrı davranıyor:** Büyük girdide kapı eler, küçük girdide
     molekülü etiketler ("tamamlama"). Aynı molekül, kaç molekülle birlikte
     geldiğine göre farklı muamele görüyor.
  4. **"Operatör" kavramı:** Ortam değişkenleri, bütçeyi kapatma
     (`--butce 0`), paylaşımlı önbellek bayrağı (`ONKO_ONBELLEK_LIGAND`),
     temizlik betiği yalnızca sunucuyu kuran kişiye açık. Arat için ayrı bir
     "yönetici" yolu tasarlanmış durumda.
  5. **Üç giriş yolu:** WSL komut satırı (benim ilk koşumlarımın yolu),
     Gradio arayüzü, Colab notebook. Deneyim her birinde aynı mı kontrol
     edilmedi.
  6. **Hedefler arası fark:** VEGFR2'de kapı farklı (A3). Aynı kullanıcı için
     hedef değişince kural değişiyor.
  7. **Sonuç tarafı:** Beş hedefin gerçek koşumları yalnızca benim yaptığım
     koşumlar. Kullanıcının koşumu aynı rapor biçimini, aynı eşiği (referans
     ilaç), aynı yan hedef uyarısını üretiyor mu doğrulanmadı.
- **Nasıl yapılacak:**
  1. **Denetim:** Yukarıdaki yedi yeri ve başka farklılıkları kodda tek tek
     bul; her biri için "kullanıcı bunu görüyor mu, anlıyor mu, neden
     farklı?" sorusunu yaz ve Arat'a sade dille anlat.
  2. **Karar listesi:** Her farklılık için ya birleştirilir ya da gerekçesi
     ve kullanıcıya görünen açıklamasıyla bırakılır. Arat onaylar.
  3. **Uçtan uca deneme:** Arat'ın (dış kullanıcının) yapacağı yolun aynısıyla
     — siteyi aç, kendi molekülünü ver, sonucu oku — baştan sona gerçek bir
     koşum yap; her adımda neyin farklı göründüğünü yaz.
  4. Site kapağında "bizim sonuçlarımız" çerçevesi yerine "bu araçla şu
     örnek koşum yapıldı" çerçevesi (A1 ile birlikte).
  5. Yeni özellik eklenirken önce "dış kullanıcı bunu nasıl görecek?" sorusu
     yazılı yanıtlanır (kural 6).

### A18-D. A18'in KOD DENETİMİ (18 Aralık 2026) — farklar ölçüldü

A18'deki yedi madde "başlangıç listesi" diye yazılmıştı. Kod tek tek
okundu; **altısı doğrulandı, biri (7) kısmen**, ve listede olmayan
**iki fark daha** çıktı. Hiçbiri henüz düzeltilmedi; karar Arat'ta.

| # | Fark | Kodda nerede | Doğrulama |
|---|---|---|---|
| 1 | Kapak sayfası yalnızca tamamlanmış koşumları listeliyor; kimin koştuğunu söylemiyor, kullanıcının kendi koşusu oraya hiç giremiyor | `src/kapak.py:138` | **KAPANDI (18 Aralık 2026)** — sayfa artık "bu araçla yapılmış örnek koşumlar" diyor ve kendi koşumunu yapma bağlantısına işaret ediyor; A1 ile birlikte. Kullanıcının koşumunun **kapağa girmesi** ayrı bir şey ve istenmiyor (her alan kendine ait). |
| 2 | İki kip: havuz <= 50 → `kontrol` (hepsi), > 50 → `tarama` (üst dilim) | `03_dl_screening.py:aday_sayisi_belirle` | **KAPANDI (18 Aralık 2026)** — mantık değişmedi, kip sayfada ve arayüzde yazıyor (`DEVAM.md` §2.19) |
| 3 | Kapı küçük girdide `tamamlama` ile molekül geri alıyor, büyükte almıyor | `02_bbb_admet.py:tamamlama_plani` | **KAPANDI (18 Aralık 2026)** — mantık değişmedi; eşik yazılıyor ve ağ çalışmadığında da söyleniyor (`DEVAM.md` §2.19) |
| 4 | Operatör yolu: `ONKO_*` ortam değişkenleri, `--butce`, `--es-zamanli`, `ONKO_ONBELLEK_LIGAND`, `app/temizlik.py`, `--colab-depo` — hiçbiri arayüzde yok | `app/arayuz.py:1276-1281`, `src/onbellek.py:96` | **KAPANDI (18 Aralık 2026)** — Sonuçlar sekmesine "Bu kurulumun ayarları" kartı eklendi (bütçe, ölçülen yan hedefler, CNN, önbellek paylaşımı, çıktı kökü, **çalışma alanının ömrü**, Colab deposu). Ayrıca bütçe koşumu kestiyse kaç molekülün yerleştirilmediği ve **elenmediği** koşum kartında yazıyor. Ayarlar hâlâ değiştirilemiyor (A20/A27), ama artık görünüyor. |
| 5 | Üç giriş yolu: `COLAB_BASLAT.py`, `KUR_VE_CALISTIR.py`, `ARAYUZ_BASLAT.py` (A9 ile aynı kök) | kök dizin | **KISMEN KAPANDI (18 Aralık 2026)** — üçünün başına **birebir aynı** karar bloğu kondu: hangisini seçeceğin, üçünün de aynı sonucu ürettiği, ve emin değilsen `ARAYUZ_BASLAT.py`. Test blokların aynı kalmasını zorluyor. **Tek dosyada birleşme yapılmadı:** Colab'da denenemeyeceği için (A9, Arat'ın onayı bekliyor). |
| 6 | Hedefe göre kapı değişiyor (CNS / CNS dışı) | `config.kapi_adi()` | **KAPANDI (18 Aralık 2026)** — kapağa "Ön eleme kapısı" sütunu eklendi ve kapılar farklıysa açık bir uyarı çıkıyor: VEGFR2 adaylarının beyne geçip geçemeyeceği **hiç ölçülmedi**, sayılar doğrudan kıyaslanamaz. Yeniden koşum YAPILMADI — A3 açık kalıyor. |
| 7 | Kullanıcının koşumu aynı raporu üretiyor mu? | `app/sonuclar.py:340` | **KAPANDI (18 Aralık 2026)** — WSL'de sunucu başlatılıp tarayıcıdan dış kullanıcı gibi girildi; **sekiz aşamanın sekizi de koştu** (14.2 dk) ve sayfa üretildi. Rapor biçimi gerçekten AYNI. Yol boyunca **dört kusur** bulundu; ikisi düzeltildi (alt süreç kök adı, kip açıklamasının sayfaya girmemesi), ikisi açık iş oldu (**A29**, **A30**, ayrıca **A31**). Ayrıntı: `DEVAM.md` §2.23. |
| **8 (yeni)** | **Komut satırının bayrakları arayüzde yok.** Arayüzde hedef seçimi, yerleştirme kipi, dosya yükleme ve aşama seçimi var; `--retrain-bbb`, `--no-ml-bbb`, `--prob-threshold`, `--top-n`, `--vina-timeout`, `--konformersiz-de-sec` yalnızca komut satırında. | `app/arayuz.py:983-1050` | YENİ BULGU |
| **9 (yeni)** | **Yayın tek yönlü.** Kullanıcının `<alan>/site/index.html` dosyası var ama arayüz onu açıp göstermiyor; yalnızca "bu klasörü bir GitHub deposuna koyup Pages'i açmak yeterli" diyor. | `app/sonuclar.py:340-345` | YENİ BULGU |

**Doğrulanmayan şey kalmadı:** 7. maddenin uçtan uca denemesi 18 Aralık 2026'da yapıldı (`DEVAM.md` §2.23).

**Kapanan farklar:** 9 ve 8 (`DEVAM.md` §2.17), 1 (§2.18), 2 ve 3
(§2.19), 4 ve 6 (§2.22), 5 **kısmen** (§2.22), 7 (§2.23 — uçtan uca
koşum 18 Aralık 2026'da gerçekten yapıldı). **Açık kalan:** yalnızca
5'in tek-dosya birleşmesi (A9).


### A29. "Duman testi (10-20 dk)" ilk kurulumda gigabaytlarca indiriyor — KAPANDI (23 Aralık 2026) — YÜKSEK
- **Yapıldı (üç maddenin üçü de):** (1) Aşama 0'a "0) Ne inecek?" adımı
  eklendi: indirmeden ÖNCE kaç paketin kurulu/eksik olduğunu sayıyor,
  ölçülmüş büyük kalemleri **kaynağıyla** basıyor (torch+CUDA ~547 MB,
  18 Aralık ölçümü; GNINA 1.9 GB, config). Ölçülmemiş kısım uydurulmuyor:
  "ÖLÇÜLMEDİ" deyip gerçek gözlemi veriyor (4,5 GB'ta hâlâ bitmemişti).
  (2) Ekran kartı yoksa GNINA **ve** chemprop varsayılan olarak atlanıyor;
  kullanıcının açık seçimi (`--gnina`, `--chemprop`, `--gnina-yok`,
  `ONKO_GNINA`) ezilmiyor; atlama sebebiyle birlikte ekranda ve özet
  JSON'da yazıyor. (3) Süre tahmini "ilk kurulum" / "kurulu" diye ayrıldı;
  tuşun etiketinden "(10-20 dk)" kalktı, üstündeki metin sunucunun gerçek
  durumuna bakıp yazıyor.
- **Yol boyu bulunan ayrı kusur:** GPU tespiti `import torch` ile
  yapılıyordu, ama torch kurulum sırasında **inen** paketlerden biri; yani
  kurulumdan önce çağrılsa GPU'lu bir Colab oturumunda bile "GPU yok"
  derdi. `gpu_var_mi_hizli()` artık `nvidia-smi` ile bakıyor ve
  "karar verilemedi"yi "yok"tan ayırıyor.
- **Testler:** `tests/test_asama7.py` +14 denetim. Ayrıntı: `DEVAM.md` §2.35.
- **Maddenin ilk hâli (kayıt için):**
- **Nerede görüldü:** 18 Aralık 2026, uçtan uca koşum (A18 fark 7).
  Tuşa basıldı; aşama 0 `chemprop` için torch (547 MB) + CUDA paketleri,
  ardından GNINA (2 GB) + **ikinci bir CUDA takımı** indirmeye başladı.
  4.5 GB'ta durduruldu, hâlâ bitmemişti. Makinede ekran kartı yoktu;
  indirilenlerin hiçbiri kullanılmayacaktı.
- **Sorun:** Tuşun üstünde "10-20 dk" yazıyor. İlk kurulumda bu **yanlış**
  ve kullanıcı ne kadar veri ineceğini, ne kadar disk gideceğini
  **önceden göremiyor.** A18'in "kullanıcı ne olacağını bilir" ilkesine
  ters.
- **Ne yapılacak:**
  1. Tuşa basmadan **önce** söyle: ilk koşumda ne inecek, kaç GB, ne
     kadar sürer; zaten kurulu ise bunu da söyle.
  2. GPU yoksa GNINA ve CUDA paketlerini **varsayılan olarak atla**
     (bugün `GBM_GNINA=0` ile elle yapılıyor; yayındaki beş koşumun
     hepsi zaten GNINA'sız). Atlandığını sayfaya yaz.
  3. Süre tahminini "ilk kurulum" / "kurulu" diye ayır.
- **Dokunulacak yerler:** `src/00_setup.py`, `app/arayuz.py`.

### A30. Eksik molekül kütüphanesi 9 dakika sonra çökertiyor — KAPANDI (23 Aralık 2026) — ORTA
- **Yapıldı:** Kusur tarifte değil **sıradaydı** — kontrol aşama 0'ın 6.
  adımındaydı, yani paketler ve binary'ler indikten sonra. Artık kontrol
  **en başta**, hiçbir indirme yapılmadan (`--girdi-gerekli`) ve koşum
  orada duruyor; dosya ayrıca `ready` hesabına girdiği için aşama 0
  rc=1 dönüyor. Bayrağı `run_all.py` yalnızca ardından aşama 1+ gelecekse
  geçiyor: "sadece kurulum yap" diye çağrılan aşama 0 (Colab'ın ilk
  hücresi, dosya henüz yüklenmemiş) engellenmiyor.
- **Mesaj da düzeltildi:** eski hâli sunucudaki `input/` klasörünü
  gösteriyordu; web kullanıcısı oraya dosya koyamaz. Artık "Dosya yükle"
  sekmesini ve hazır deneme kümelerini (10, 50, 250, 1000 molekül)
  söylüyor.
- **Ölçüldü (WSL, gerçek koşum):** boş kök üzerinde hiçbir şey indirmeden
  rc=1; bayraksız çağrı engellenmedi. Ayrıntı: `DEVAM.md` §2.35.
- **Maddenin ilk hâli (kayıt için):**
- **Nerede görüldü:** 18 Aralık 2026, uçtan uca koşum. Aşama 0
  `> CMNPD dosyasi : YOK [DIKKAT]` diye **gördü ve yazdı**; koşum yine de
  devam etti, ChEMBL'i 6.5 dakika indirdi ve aşama 1'de
  `FileNotFoundError` ile çöktü.
- **Sorun:** Eksiklik en başta biliniyorken koşumun başlaması saf kayıp.
  Hata mesajı da "şu klasöre koy" diyor — web kullanıcısının
  erişemeyeceği bir sunucu klasörü; doğru yönlendirme "Dosya yükle"
  sekmesi olmalı.
- **Ne yapılacak:** Aşama 0 eksikliği görünce koşumu **başlatmadan**
  durdursun ve arayüzde "önce molekül kütüphaneni yükle" desin, yükleme
  sekmesini göstersin.
- **Dokunulacak yerler:** `src/00_setup.py`, `src/common.py:find_input_file`,
  `app/arayuz.py`.

### A31. Ligand defteri normal koşumda üretilmiyor — KAPANDI (23 Aralık 2026) — ORTA
- **Yapıldı:** Defter artık **AŞAMA 7'de**, yoksa, kendiliğinden
  üretiliyor. Neden `run_all.py` değil: boru hattının tek girişi o değil —
  arayüz, `BASLAT.py`, Colab defteri ve elle aşama 7 koşturan kullanıcı
  ayrı yollardan geliyor; aşama 7 ise siteyi kim üretirse üretsin koşuyor,
  yani beş girişin hepsi kapanıyor. Defter bir hesap değil, önceki
  aşamaların eserleri arasındaki küme farkı; sonradan üretmek hiçbir sayıyı
  değiştirmiyor.
- **Var olan deftere dokunulmuyor** (kullanıcı başka ayarlarla üretmiş
  olabilir). Üretilemezse aşama 7 **çökmüyor**: site yayınlanıyor ve sayfa
  "üretilmemiş" demek yerine **sebebini** yazıyor.
- **ASIL KUSUR bu düzeltme gerçek veriyle denenirken çıktı (kusur 42):**
  defter ilk kez gerçek EGFR eserleri üzerinde üretilince "DEĞİŞMEZ BOZUK"
  dedi. 16 ligand son `else` dalına düşüyor ve yazılan `islenmedi` durumu
  **sözlükte yoktu**; sonuçta açıklama "Durum eşlenemedi" oluyor, aşama `?`
  kalıyor ve değişmez bozuk ilan ediliyordu — oysa sağlamdı (200 girdi,
  200 satır). Kullanıcı, gerçek bir tutarsızlık yokken "bu defter
  güvenilmez" uyarısı görüyordu. Tek ad iki durumu karıştırıyordu; ayrıldı:
  `aday_secildi_yerlestirilmedi` (ML seçti, aşama 4 o molekül için hiç
  koşmadı) ve `islenmedi` (koşum sırası gelmeden bitti). İkisi de artık
  açıklamalı; değişmez ihlali sayılmıyor ama özet uyarı olarak bildiriyor.
- **Testler:** `tests/test_defter.py` +9, `tests/test_asama7.py` +7 denetim.
  Ayrıntı: `DUZELTMELER.md` kusur 42, `DEVAM.md` §2.35.
- **Maddenin ilk hâli (kayıt için):**
- **Nerede görüldü:** 18 Aralık 2026, uçtan uca koşum. Üretilen sayfa
  "Ligand defteri bu koşumda üretilmemiş" diyor — **dürüst**, ama her
  sıradan koşumda böyle: `run_all.py` `results/tum_ligandlar_durum.csv`
  dosyasını üretmiyor, ayrıca `python src/ligand_defteri.py` koşmak
  gerekiyor.
- **Sonucu:** "Hiçbir ligand sessizce düşmedi" güvencesini veren bölüm
  (projenin temel sözü) yayınlanan sayfaların çoğunda **boş**.
- **Ne yapılacak:** `run_all.py` aşama 6'dan sonra defteri üretsin; ya da
  aşama 7 defter yoksa kendisi üretsin.
- **Not:** Aynı kusur dün eklenen "Adaylar nasıl seçildi?" bloğunu da
  görünmez yapmıştı; o düzeltildi (blok artık defterden bağımsız), ama
  defterin kendisi hâlâ eksik.
- **Dokunulacak yerler:** `src/run_all.py`, `src/07_yayinla.py`.

### A19. Hedeflerin ROLÜ: ana / eşlik eden (telafi) / yan etki — YÜKSEK
- **Arat'ın açıklaması (18 Aralık 2026, sabah):** Katalogdaki **bütün
  reseptörler beyin kanseri çalışmak isteyen araştırmacının seçeceği
  reseptörler** olarak eklendi; başka hastalıklar için değil. Sonradan,
  beyin kanserinde **bir reseptör inhibe edilince başka bir reseptörün
  devreye girmesi** (telafi) mekanizması yüzünden "bir ligand birden fazla
  reseptörü nasıl etkiliyor" sorusu eklendi. AChE ve MAO-B gibi nörolojik
  reseptörler de yalnızca **yan hedef / yan etki** kontrolü için eklendi.
  Alzheimer ve Parkinson için ilaç aramak **şu an niyet değil.**
- **Önceki yanlışım:** Aynı gün erken saatte bu maddeyi "hastalık profili"
  diye yazıp Parkinson/Alzheimer'ı sanki yakın bir hedefmiş gibi öne
  çıkardım. Arat "ileride olabilir" demişti ama "şimdilik hiç niyetimiz
  yoktu" demek istiyordu. Hastalık profili fikri **ertelendi** (en altta).
- **Sorun — mantık sitede görünmüyor:** Çok hedefli ölçümün **iki ayrı amacı**
  var ve yorumları **ters**:
  1. *Telafi / eşlik eden hedef:* Ligand EGFR'ye de c-MET'e de iyi
     bağlanıyorsa iki yolu birden kapatabilir. Burada çok hedefe bağlanmak
     **istenen** sinyal.
  2. *Yan etki hedefi:* Aynı ligand AChE'ye ya da MAO-B'ye iyi bağlanıyorsa
     nörolojik yan etki riski var. Burada bağlanmak **istenmeyen** sinyal.
  Kod bu ikisini aynı hesapla yapıyor (`capraz_hedef.py`; DEVAM.md: "fark
  niyettedir, hesapta değil") ve bu doğru, ama kullanıcıya **iki ayrı rol**
  olarak sunulmuyor: yan hedef listesi `config.YAN_HEDEFLER = ("ache",
  "maob")` diye sabit; "eşlik eden / telafi" diye bir rol hiç yok; kapak
  yalnızca "Ana hedefler" ve "Güvenlik taraması" diyor.
- **Ne yapılacak:**
  1. Üç rol: **ana hedef**, **eşlik eden (telafi) hedef**, **yan etki hedefi**.
     Rolü katalog sabitlemesin; **kullanıcı koşudan önce seçsin** (kendi
     eklediği reseptör dahil).
  2. Raporda ve sitede her hedefin rolü ve **neden o rolde olduğu** yazsın.
     Telafi hedefinde yüksek bağlanma "olumlu", yan etki hedefinde "uyarı".
  3. Yan etki hedeflerinin açıklaması "Alzheimer / Parkinson" yerine
     "nörolojik yan etki kontrolü" olsun (bkz. A26).
  4. A20 ile birlikte: ölçümün hangi rol için, hangi hedeflerde yapılacağı
     da kullanıcı seçimi olsun.
- **Ertelenen (şimdilik YAPILMAYACAK):** Başka hastalıklar (Parkinson,
  Alzheimer, başka kanserler) için "hastalık profili". Arat ileride isteyebilir
  ama "henüz hiç niyet yok"; bu yüzden bunun için tasarım yapılmaz, yalnızca
  yeni kod rolleri kataloğa sabitlemesin diye dikkat edilir.

### A20. Çok hedefli ölçüm İSTEĞE BAĞLI olmalı (süre ve işlem gücü) — YÜKSEK
- **Arat'ın talebi (18 Aralık 2026):** Bir ligandın birden fazla reseptörle
  bağlanmasını ölçen özellik (yan hedef uyarısı, çapraz hedef kesişimi) çok
  işlem gücü harcar ve süreyi uzatır; kullanıcı bu ölçümü isteyip
  istemediğini **seçebilmeli**.
- **Tahmin doğru görünüyor (DEVAM.md'den):** Her ek hedef, o hedef için
  ayrı bir yerleştirme koşusu demek. Ölçülen: ligand başına ~87,5 s
  (4 paralel iş, i7-5500U). 20 aday ≈ 29 dk, yani **her ek hedef yaklaşık
  yarım saat** ekler; AChE ve MAO-B birlikte bir saate yakın.
- **Ne yapılacak:**
  1. Arayüzde ve komut satırında açık/kapalı seçim; **varsayılan: kapalı**
     (Arat onaylasın).
  2. Hangi hedeflerin taranacağı seçilebilsin.
  3. Başlamadan önce **süre tahmini** gösterilsin (yerleştirme kipinde
     olduğu gibi), kullanıcı bilerek karar versin.
  4. Kapalıysa rapor ve site "yan hedef taraması yapılmadı" desin;
     "temiz" demesin (bkz. A21).
  5. Yerleştirme bütçesiyle (kalabalıkta kısma) birlikte nasıl
     davranacağı yazılsın. Herkes için aynı (A18).

### A21. Yan hedef taraması yalnızca kesişen moleküllerde ölçüyor — KISMEN KAPANDI (18 Aralık 2026) — YÜKSEK
- **KAPANAN KISIM (dürüst anlatım):** Ölçümün kapsamı artık molekül başına
  görünüyor ve site yanlış cümleyi kurmuyor. Ayrıntı: `DUZELTMELER.md` kusur 31.
  Beş hedefin aşama 6'sı ve sitesi yeniden üretildi; EGFR sayfası artık
  "BAKILMADI", c-MET sayfası "Ölçülebilen 7 / 21 ... Kalan 14 aday ölçülmedi"
  diyor. Testler: `tests/test_capraz_hedef.py` (107 denetim).
- **AÇIK KALAN KISIM (gerçekten ölçmek):** Adayları yan hedeflere **doğrudan
  yerleştirmek** yapılmadı. Bugünkü durum hâlâ şu: EGFR'de 8/8, VEGFR2'de
  16/20, c-MET'te 14/21 aday yan hedefte ölçülmemiş durumda. Bu iş A20 ile
  birlikte yapılacak (isteğe bağlı, süre tahminli).
- **Sorun (DEVAM.md §2.10'a göre; kod doğrulanmadı):** Yan hedef uyarısı,
  farklı hedeflerin **kendi koşularından çıkan** sonuç tablolarını ligand
  kimliğinden birleştirerek çalışıyor. Bir aday AChE koşusunun havuzunda
  yoksa AChE'ye hiç yerleştirilmemiştir ve ölçüm de yoktur. Gerçek koşumda
  c-MET ile AChE'nin yalnızca **6 ortak molekülü** vardı. Yani "0 uyarı"
  sonucu, adayların büyük çoğunluğu için "ölçüldü ve temiz" değil
  **"hiç ölçülmedi"** anlamına gelebilir.
- **Neden önemli:** Kusur 24'te sitenin sıfır uyarı durumunu "bu, bakılmadığı
  anlamına GELMEZ: tarama koştu ve sonucu temiz çıktı" diye yazdığını
  belirtmiştik. Ölçüm yalnızca kesişen moleküllere yapıldıysa bu cümle
  yanıltıcıdır.
- **DOĞRULANDI — ÖLÇÜLDÜ (18 Aralık 2026).** Şüphe doğru çıktı; dahası
  tahmin edilenden kötü. `src/capraz_hedef.py:302` satırı: bir ligand yan
  hedefin sonuç tablosunda yoksa `continue` ile **sessizce atlanıyor** ve o
  ligand 0 uyarıyla, yani "temiz" görünerek tabloya giriyor. Kodda bu ligand
  için "ölçülmedi" diye bir değer yok. `yan_hedef_bakilan` kolonu yalnızca
  kaç yan hedefin **tablosunun** bulunduğunu sayıyor, o ligandın o tabloda
  **olup olmadığını** değil.

  Gerçek koşum verisiyle ölçüm (`<hedef>/results/consensus_ranking.csv`):

  | ana hedef | aday | AChE'de ölçülen | MAO-B'de ölçülen | tabloda yazan uyarı |
  |---|---:|---:|---:|---:|
  | EGFR | 7 | **0 / 7** | **0 / 7** | 0 |
  | VEGFR2 | 19 | 3 / 19 | 4 / 19 | 0 |
  | c-MET | 20 | 6 / 20 | 5 / 20 | 0 |

  **EGFR'de hiçbir aday yan hedefte ölçülmemiş**, buna rağmen yayındaki
  `docs/egfr/index.html` sayfasında şu cümle duruyor (doğrulandı, canlı
  dosyadan okundu): *"Bu, bakılmadığı anlamına GELMEZ: tarama koştu ve
  sonucu temiz çıktı."* Bu cümle EGFR için **yanlış**; VEGFR2 ve c-MET için
  adayların %70-80'i hakkında yanlış. Kusur 24'te sıfır durumunu dürüst
  anlatmak için yazılan cümle, ölçümün kapsamı denetlenmediği için
  dürüstlüğün tersine dönmüş durumda.
- **Ne yapılacak:**
  1. ~~Kodu aç ve gerçekte hangi adayların hangi yan hedefe yerleştirildiğini
     doğrula~~ **YAPILDI (18 Aralık 2026)** — yukarıdaki ölçüm.
  2. *(25 Aralık: (a) şimdi A71'in ön koşulu; A71 işçi yolunda yan hedef ölçümünün bugün büyük olasılıkla hiç koşmadığını da kaydediyor.)* İki yol vardı: (a) her nihai adayı seçilen yan hedeflere **doğrudan**
     yerleştirmek (aday sayısı × yan hedef sayısı kadar ek süre; A20'deki
     isteğe bağlı seçenekle birlikte) — **HÂLÂ AÇIK**, (b) mevcut yöntemi
     korumak ama her aday için "ölçüldü / ölçülmedi" ayrımını açıkça
     göstermek ve site metnini düzeltmek — **YAPILDI (18 Aralık 2026)**.
     Arat (b)'yi önce yapmayı onayladı; yayında yanlış bir cümle duruyordu.
  3. ~~Her adayda yan hedef durumu üç değerden biri olsun~~ **YAPILDI** —
     dört değer oldu, çünkü "bir kısmında ölçüldü" hâli de ayrı bir
     durumdur: `olculmedi`, `kismen_olculdu`, `olculdu_temiz`,
     `olculdu_uyari`.

### A22. P-gp (dışarı atma pompası) bakılmıyor — KAPANDI (22 Aralık 2026) — YÜKSEK
- **Sorun:** Bir molekül kan-beyin bariyerini geçse bile, beyin damar
  hücresindeki P-glikoprotein pompası onu kanın içine geri atabilir. Beyin
  tümörü hedefli bir araçta bu, BBB geçişinden sonraki en kritik soru ve
  şu an hiç sorulmuyor: adayın beyinde kalıp kalmadığını bilmiyoruz.
- **Neden kolay değil:** Salt sayı karşılaştırması değil; eğitilmiş bir model
  gerekiyor (BBB modelinde yaptığımız işin aynısı: açık veri bul, iskelet
  bölmeli eğit, model kartı yaz, ROC-AUC raporla).
- **Ne yapılacak:** Açık P-gp substrat/inhibitör veri seti bul (ChEMBL ya da
  yayınlanmış derlemeler), BBB modeliyle aynı yoldan eğit, sonucu ETİKET
  olarak ekle (eleme değil, bkz. A2-T). Kaynağı ve kapsamı sitede yazsın.
- **Kaynak:** `src/filtreler.py` → `ETIKET_MODELLERI["pgp"]`.

**KAPANDI — 22 Aralık 2026.** `src/admet_modelleri.py` yazıldı; model
eğitildi ve ölçüldü. Veri ChEMBL REST arayüzünden koşum anında iniyor;
hedef **ChEMBL'in kendisinden doğrulandı**: CHEMBL4302 = "ATP-dependent
translocase ABCB1", UniProt P08183.

**Ölçülen:** 2 654 IC50 kaydı → 1 473 molekül (990 aktif / 483 inaktif),
iskelet (Bemis-Murcko) bölmesi 80/20, RandomForest. **Test ROC-AUC 0,8846**,
dengeli doğruluk 0,7642, MCC 0,5212. (Karşılaştırma: BBB modeli 0,9125.)

**ETİKET, eleme değil:** çıktı `passed` maskesine, `bbb_composite` skoruna
ve kapılara dokunmuyor; yalnızca `pgp_prob`, `pgp_yakinlik`, `pgp_etiket`
kolonları ekleniyor. Bunu koruyan denetimler `tests/test_admet_etiket.py`
A bölümünde.

### A23. hERG (kalp ritmi) toksisitesi bakılmıyor — KAPANDI (22 Aralık 2026); AÇIK KALAN: eğitim kimyası uzak — YÜKSEK
- **Sorun:** hERG kanalını bloke eden moleküller ölümcül kalp ritim
  bozukluğuna yol açabilir; ilaç geliştirmede en sık eleme sebeplerinden
  biridir. Projede hiçbir toksisite tahmini yok.
- **Neden kolay değil:** A22 ile aynı — eğitilmiş model gerekiyor.
- **Ne yapılacak:** Açık hERG veri setiyle model eğit, ETİKET olarak ekle.
  Bir adayın hERG uyarısı taşıması onu listeden atmaz; araştırmacı görür.
- **Kaynak:** `src/filtreler.py` → `ETIKET_MODELLERI["herg"]`.

**KAPANDI — 22 Aralık 2026.** Hedef ChEMBL'den doğrulandı: CHEMBL240 =
"Voltage-gated inwardly rectifying potassium channel KCNH2", UniProt Q12809.

**Ölçülen:** 19 130 IC50 kaydı → 13 798 molekül (6 556 aktif / 7 242
inaktif), iskelet bölmesi 80/20, RandomForest. **Test ROC-AUC 0,8301**,
dengeli doğruluk 0,7446, MCC 0,4927.

**ETİKET, eleme değil** — A22 ile aynı; bir adayın hERG uyarısı taşıması onu
listeden atmıyor.

**ORTAK VE EN ÖNEMLİ BULGU — bu kütüphane modellerin kimyası değil.**
Modeller eğitildikten sonra gerçek deniz doğal ürün kütüphanesinde ölçüldü
ve şu çıktı:

| | P-gp | hERG |
|---|---|---|
| Eğitim setinin kendi içinde en yakın komşu Tanimoto (ortanca) | 0,836 | 0,756 |
| Kütüphaneden eğitim setine en yakın komşu (ortanca) | 0,197 | 0,197 |
| Kütüphanenin en yakın molekülü | 0,46 | 0,42 |
| Tanimoto < 0,30 olan kütüphane molekülü | 181/200 (%90) | 186/200 (%93) |
| Eğitim setinde UYARI eşiğini geçen | %46,3 | %31,3 |
| **Kütüphanede UYARI eşiğini geçen** | **0 (%0)** | **0 (%0)** |
| Kütüphanedeki en yüksek olasılık | 0,664 | 0,589 |

Yani modeller **kendi kimyasında** çalışıyor (ROC-AUC 0,88 / 0,83) ama deniz
doğal ürünleri ChEMBL'deki sentetik ilaç kimyasından yapısal olarak uzak;
neredeyse her molekülde **ekstrapolasyon** yapılıyor ve hiçbir molekül UYARI
kademesine ulaşamıyor.

**Bu yüzden "uyarı yok" çıktısını olduğu gibi basmak YANILTICI olurdu:**
araştırmacı bunu "bu molekülde hERG riski yok" diye okur, oysa doğrusu
"model bu molekül hakkında güvenle konuşamıyor". Eşiği düşürüp yapay uyarı
üretmek de yanlış olurdu — o, sayıları istenen cevaba göre eğmek olur.
Yapılan: **uzaklık ölçülüp her molekülün yanında söyleniyor.** Tanimoto
< 0,30 olan molekülün etiketi şunu taşıyor:

> `hERG: uyari yok (olasilik 0.12) -- MODELIN EGITIM KIMYASININ DISINDA (en
> yakin komsu 0.18); bu tahmin ekstrapolasyondur, guvence degildir`

0,30 eşiği uydurulmadı, **ölçüldü**: eğitim içi ortanca 0,75–0,84 iken bu
kütüphanenin %90'ından fazlası 0,30'un altında. Model kartlarında
`egitim_ici_en_yakin_komsu_ortanca` karşılaştırma noktası olarak duruyor.

**EŞİK BİR SÖZLEŞME, ÖLÇÜM DEĞİL.** Aktif/inaktif ayrımı 10 µM'de yapılıyor
ve bu sayının durumu araştırıldı: **tek bir yetkili eşik yok.** hERG için
10 µM en yaygın varsayılan ama bazı gruplar 1 µM'yi savunuyor ve hiçbir
düzenleyici kılavuz eşiği sabitlemiyor. P-gp için özgün Broccatelli (2011)
derlemesi ikili eşik değil **boşluk** kullanıyor (inhibitör ≤ 15 µM,
inhibitör olmayan ≥ 100 µM); 10 µM'lik ikili eşik 2021 tarihli çok hedefli
ABCB1/ABCC1/ABCG2 derlemesinden geliyor. Hepsi model kartlarında yazılı.

**MALİYETİ AÇIKÇA:** ilk koşumda ChEMBL'den veri iniyor ve iki model
eğitiliyor — ölçülen: P-gp ~1 dakika, hERG ~4 dakika. Sonrası önbellekten ve
**hedefler arasında paylaşılıyor** (modeller molekülün kendi özelliğini
öğreniyor, taranan proteini değil). `--no-admet-etiket` ile kapatılabiliyor.

**"Bakılmadı" ile "uyarı yok" ayrı tutuluyor:** model koşmazsa etiket
`bakilmadi` yazıyor ve ekrana "bu koşumda P-gp ve hERG SORULMADI" basılıyor.
İkisini aynı göstermek, sorulmayan soruyu cevaplanmış gibi göstermek olurdu.

**SİTEYE TAŞINDI — 23 Aralık 2026.** A22'nin "kaynağı ve kapsamı sitede
yazsın" isteği karşılandı. Aşama 2 ölçtüklerini özetine yazıyor, aşama 6
raporuna ve aşama 7 sitesine oradan geçiyor:

- **Tabloda** her aday için `P-gp etiketi`, `hERG etiketi` ve iki
  `yakınlık` kolonu. Raporun tablosunda `*` = molekül modelin eğitim
  kimyasının dışında, `?` = model bu koşumda hiç çalışmadı. İkisi de
  tablonun altında tanımlı (tanımsız işaret işaret değildir).
- **Yöntem metninde üç paragraf:** (1) iki etiketin hiçbir molekülü
  elemediği + P-gp ve hERG'in ne olduğu + kaynak (ChEMBL hedef kimlikleri,
  UniProt, eğitim seti büyüklüğü, ölçülen ROC-AUC); (2) eşiğin bir
  **sözleşme** olduğu, tek bir yetkili eşik bulunmadığı, Broccatelli
  boşluğu; (3) **ekstrapolasyon bulgusu** — kaç adayın eğitim kimyasının
  dışında kaldığı, yakınlık ortancası, en yüksek olasılık, uyarı eşiğini
  geçen aday sayısı.
- **Hiçbir sayı sabit yazılmadı**; hepsi koşumun kendi ölçümünden geliyor.
  Test bunu doğruluyor: başka sayılar verildiğinde metin değişiyor.
- **Model kapalıyken** site "HESAPLANMADI … bu 'uyarı çıkmadı' DEĞİL,
  'bakılmadı' demektir" yazıyor ve eşik/başarı paragrafları hiç yazılmıyor.

**AÇIK KALAN:** uygulanabilirlik bulgusu göz önündeyken bu iki etiketin bu
kütüphane için pratik değeri sınırlı. Asıl çözüm, deniz doğal ürünlerini
içeren bir eğitim seti bulmak. Site artık uzaklığı dürüstçe söylüyor ama
modelin kendisi hâlâ yabancı bir kimyaya bakıyor.

**YOL BOYU BULUNAN YENİ EKSİK — BBB model kartı sitede yok.** P-gp/hERG
künyesini eklerken fark edildi: BBB modelinin kaynağı (B3DB) ve ölçülen
başarısı (ROC-AUC 0,9125) aşama 2'nin özetinde `bbb_model_card` olarak
duruyor ama **sitede hiçbir yerde yazmıyor**. Tabloda yalnızca `BBB
olasılık` sayısı var; okuyucu bu sayının nereden geldiğini ve ne kadar
güvenilir olduğunu göremiyor. P-gp ve hERG artık söylüyor, BBB söylemiyor —
bu tutarsız. **Kural 7'ye göre eksik:** kaynağı gösterilemeyen eşik eşik
sayılmaz. Ayrı madde olarak açıldı: **A44**.

### A26. Katalog ve kapak "başka hastalık" gibi okunuyor — KAPANDI (18 Aralık 2026)
- **Sorun (kodda doğrulandı):** `hedefler.py` her hedefe bir `hastalik` metni
  koymuş ve kapak tablosunda **"Hastalık" sütunu** olarak basılıyor. Canlı
  kapakta şunlar yazıyor: AChE "Alzheimer hastalığı", MAO-B "Parkinson
  hastalığı", VEGFR2 "anjiyogeneze bağımlı solid tümörler", c-MET "MET-amplifiye
  glioblastoma; MET-değişimli NSCLC". Katalogda ayrıca BRAF (melanom), ABL1
  (kronik miyeloid lösemi), CDK2, PARP1 (meme/over) ve CA II (glokom/ödem)
  var. Bunlar Arat'ın niyetini ("hepsi beyin kanseri için seçilecek
  reseptörler") **göstermiyor**; site başka hastalıklara bakıyor gibi
  görünüyor.
- **Ne yapılacak:**
  1. "Hastalık" sütununu **"Glioblastomadaki rolü"** diye değiştir: o
     reseptörün beyin tümöründe neden önemli olduğunu tek cümleyle ve kaynakla
     yaz (ör. EGFR: sık değişen büyüme sinyali; c-MET: EGFR kapanınca devreye
     giren telafi yolu).
  2. Katalogdaki her hedef için glioblastomadaki gerekçeyi **kaynaklı** yaz.
     Yazılamayanlar (BRAF, ABL1, CDK2, PARP1, CA II) için Arat karar versin:
     "diğer / örnek hedef" diye ayrı işaretlensin ya da katalogdan çıksın.
     (Bazıları glioma araştırmasında geçebilir, ama gerekçe belgelerde yok;
     kaynak bulunmadan "ilgili" ya da "ilgisiz" denmez.)
  3. Yan etki hedeflerinde sütun "Nörolojik yan etki kontrolü" desin.
- **Ne yapıldı.** `hastalik` alanı **silinmedi** — o bilgi doğru ve
  kaynaklı, yalnızca sorulan soru değil. Yanına üç yeni alan kondu:
  `gbm_rolu` (tek cümle, glioblastomadaki rol), `gbm_kaynak` (o cümlenin
  kaynağı) ve `gbm_notu` (gerekçe yoksa **neden** yok). Kapak sütunu
  "Hastalık" yerine **"Glioblastomadaki rolü"**, yan hedef tablosunda
  **"Nörolojik yan etki kontrolü"**. Rapor ve site başlıkları artık
  `config.hedef_baglami()` ile kuruluyor (Glioblastoma / Yan etki
  kontrolü / Yöntem örneği) — AChE koşumunun sayfası "Alzheimer
  hastalığı / AChE" diye başlamıyor artık.
- **Kaynaklar (PubMed).** Gerekçesi olan beş hedef:
  * **EGFR** ve **VEGFR2** ve **c-MET** — Le Rhun ve ark. 2019,
    Cancer Treat Rev 80:101896,
    [doi:10.1016/j.ctrv.2019.101896](https://doi.org/10.1016/j.ctrv.2019.101896).
    EGFR ve VEGFR2'nin yanına **SINIR** cümlesi de yazıldı: EGFR'yi
    hedefleyen ilaçlar GBM'de sağkalımı uzatmadı, bevasizumab genel
    sağkalımı uzatmıyor.
  * **BRAF** — Wen ve ark. 2022, Lancet Oncol 23(1):53-64 (ROAR faz 2),
    [doi:10.1016/S1470-2045(21)00578-7](https://doi.org/10.1016/S1470-2045(21)00578-7).
    45 hastanın 31'i glioblastoma; %33 yanıt. **Nadir** bir alt grup.
  * **PARP1** — Miramova ve ark. 2024, Front Cell Dev Biol 12:1436563,
    [doi:10.3389/fcell.2024.1436563](https://doi.org/10.3389/fcell.2024.1436563).
- **Arat'ın kararı (18 Aralık 2026): "dürüstçe etiketle".** Araştırma
  beklenenden net bir sonuç verdi: **ABL1, CDK2 ve CA II'nin üçü de,
  glioblastomada gerçekten önemli olan bir protein ailesinin YANLIŞ
  üyesi.**
  * **ABL1** — imatinib malign gliomda denendi ama gerekçe **PDGFR**'ydi;
    imatinib ikisini birden tutuyor. Reardon ve ark. 2008, Neuro Oncol
    10(3):330-40,
    [doi:10.1215/15228517-2008-003](https://doi.org/10.1215/15228517-2008-003).
  * **CDK2** — GBM'de bozulan kinazlar **CDK4/CDK6**. Beyne geçen CDK4/6
    inhibitörü tasarımında CDK2 bilerek **ANTİ-HEDEF** tutuluyor. Bronner
    ve ark. 2019, Bioorg Med Chem Lett 29(16):2294-2301,
    [doi:10.1016/j.bmcl.2019.06.021](https://doi.org/10.1016/j.bmcl.2019.06.021).
  * **CA II** — GBM'de öne çıkan izoform **CA IX** (hipoksi belirteci,
    kısa sağkalımla ilişkili). CA II glokom/ödem izoformu. Cetin ve ark.
    2018, Neuropathology 38(5):457-462,
    [doi:10.1111/neup.12485](https://doi.org/10.1111/neup.12485).

  Üçü de katalogta **kaldı** ama "yöntem örneği" diye işaretlendi ve
  gerekçesizliğin sebebi, doğru akrabasıyla birlikte, kayda geçti.
  Doğru akrabaları eklemek ayrı bir iş olarak açıldı: **A28**.
- **Dokunulan yerler:** `src/hedefler.py`, `src/config.py`
  (`hedef_baglami`), `src/kapak.py`, `src/07_yayinla.py`,
  `src/06_consensus_ranking.py`, `app/arayuz.py`, `tests/test_hedefler.py`
  (80 → 154 denetim), `tests/test_kapak.py` (64 → 83), `docs/index.html`.

### A28. Üç hedefin doğru akrabası katalogta yok — KAPANDI (23 Aralık 2026) — ORTA
- Dört hedef katalağa girdi: `pdgfra`, `cdk4`, `cdk6`, `ca9`. Ayrıntı ve
  ölçümler B bölümünde.
- **Bu iş yeni bir madde açtı: A50** (karbonik anhidraz ailesi redocking
  doğrulamasından geçmiyor; `ca2` bunu 9 Aralık'tan beri taşıyormuş ama hiç
  ölçülmemiş).

### A50. Karbonik anhidraz hedefleri redocking doğrulamasından GEÇMİYOR — ÖLÇÜLDÜ; `ca9` KURTULDU, `ca2` KURTULMADI (23 Aralık 2026) — YÜKSEK
- **25 ARALIK 2026 — KULLANICIYA SÖYLENİYOR (yayın denetimi Y4).** Metal
  koordinasyonunun modellenmediği artık iki yerde yazıyor: hedef
  kataloğunda (kullanıcı hedefi SEÇERKEN, `hesapla-hedefler.json` uyarı
  alanı) ve o hedefle üretilen sonuç sayfasının "Yöntem ve sınırlar"
  bölümünde. Metin tek kaynakta: `hedefler.metal_uyarisi`; hangi hedefte
  geçerli olduğunu `hedefler.korunan_metaller` söylüyor. **Tuzak:**
  `koru_hetero` yalnızca metal taşımıyor — MAO-B'de FAD (kofaktör) var;
  ilk yazım uyarıyı ona da çıkarıyordu, düzeltildi (`METAL_IYONLARI`
  listesi). Bu, A50'nin karar maddelerini KAPATMAZ (GNINA yolu, CNNaffinity
  konsensüsü hâlâ Arat'ın kararını bekliyor); yalnızca sınırın okuyana
  görünür olmasını sağlar.
- **ARAT'IN KARARI (23 Aralık 2026): seçenek 1 VE 3.** Şimdi: `ca2` ve `ca9`
  katalogta olduğu gibi kalır, aşama 4 bu iki hedefte durmaya devam eder
  (`--continue-on-redock-fail` olmadan koşmaz); hiçbir kod değişmedi.
  Sonra: çinkoyu bilen puanlama için GNINA yolu (Vina yalnızca poz üretir,
  karar GNINA'da). **DÜZELTME (23 Aralık, öğlen):** önceki yazım "GNINA hiç
  koşmadı, GPU yok" diyordu; bu A6'nın bayat metnine dayanıyordu. Gerçek:
  20 Aralık'ta Arat'ın Colab koşusunda GNINA T4 GPU'da uçtan uca çalıştı
  (7 poz, 0,79 s/poz; bkz. C. KAYIT, 20 Aralık gece). Yani GPU engeli Colab'da
  YOK. **AÇIK KALAN:** `ca2` ve `ca9`'u Colab'da GNINA ile redocking'e sokup
  sapmayı ölçmek. Bu ölçüm YAPILMADI; GNINA'nın çinkoyu iyi puanlayacağı
  tahmin, ölçüm değil. GNINA'nın bu iki hedefte bir kez de geçmemesi mümkün.
  **Ölçüm hazırlandı (23 Aralık):** `A50_EVDE_YAPILACAK.md` + `olcumler/a50_gnina_redock.py`
  (betik KOŞMADI, yalnızca söz dizimi denetlendi). Arat evde koşturacak.
  Seçenek 2 (Vina ayarı) ve 4 (katalogtan çıkarma) seçilmedi.
- **BETİK DENETLENDİ, KUSUR ÇIKMADI (23 Aralık 2026, öğleden sonra).** Betiğin
  GNINA'sız denetlenebilecek her parçası gerçek dosyalara karşı sınandı, çünkü
  "ilk koşuda hata verirse sebep betik olabilir" uyarısı duruyordu:
  * Beklediği dört dosyanın dördü de yerinde (`receptor_h.pdb`,
    `redock/kristal_redocked.sdf`, `ligand_SUA_crystal.sdf`,
    `ligand_AZM_crystal.sdf`).
  * Okuduğu SDF özellikleri gerçekten var: iki hedefte de 9 poz, her pozda
    `vina_affinity` ve `rmsd_to_crystal`.
  * Kullandığı altı GNINA seçeneğinin altısı da `bin/gnina` ikilisinin
    içinde geçiyor (`strings` ile bakıldı): `score_only`, `no_gpu`,
    `autobox_ligand`, `autobox_add`, `num_modes`, `cnn_scoring`.
  Yani betik hazır; ilk koşumdaki olası hata betiğin kendisinden değil
  ortamdan gelir.
- **YEREL YOL ÖLÇÜLDÜ VE KAPALI ÇIKTI (23 Aralık 2026, öğleden sonra).**
  `A50_EVDE_YAPILACAK.md`'nin "önce `bin/gnina --version` dene" adımı
  yapıldı: **`cannot execute binary file: Exec format error`.** Sebebi
  ölçüldü (`ldd`): ikili dosya **yedi CUDA kütüphanesini** arıyor ve
  bulamıyor — `libcudnn.so.9`, `libcudart.so.12`, `libcublas.so.12`,
  `libcublasLt.so.12`, `libcusparse.so.12`, `libcufft.so.11`,
  `libcusolver.so.11`. WSL'deki `~/venv` içinde **CUDA 13** sürümleri var
  (`libcublas.so.13`, `libcudart.so.13`); sürüm numarası dosya adının
  parçası olduğu için biri ötekinin yerine GEÇMİYOR. `libcudnn.so.9` ise
  zaten kurulu.
  **İKİNCİ VE DAHA SERT ENGEL:** bu makine **WSL1** (çekirdek
  4.4.0-19041-Microsoft). WSL1'de ekran kartı erişimi HİÇ YOK (WSL2'de
  var). `--no_gpu` işlemcide koşmak için var ama eksik kütüphaneler
  konsa bile programın CUDA'yı başlatmayı deneyip denemeyeceği
  BİLİNMİYOR — yani eksikleri tamamlamak işi garanti etmez.
  **Eksikleri tamamlamanın maliyeti ölçüldü:** PyPI'dan beş paket,
  toplam ~1,4 GB (`nvidia-cublas-cu12` 554 MB, `nvidia-cusparse-cu12`
  349 MB, `nvidia-cusolver-cu12` 322 MB, `nvidia-cufft-cu12` 192 MB,
  `nvidia-cuda-runtime-cu12` 3 MB). Diskte 179 GB boş.
  **Arat'a soruldu, cevap beklendi; indirme YAPILMADI.** Karar vermeden
  1,4 GB indirmek doğru olmazdı, hele sonuç garanti değilken.
  **Geriye kalan sağlam yol Colab:** GNINA'nın T4 GPU'da çalıştığı
  20 Aralık'ta ÖLÇÜLDÜ (7 poz, 0,79 s/poz). `ca2/docking` ve `ca9/docking`
  klasörlerinin oraya elle yüklenmesi gerekiyor.
- **`ca2` İÇİN A KISMI ZATEN KURTARAMAZ (ölçmeden bilinen).** Vina'nın dokuz
  pozunun en iyisi 6,169 Å; puanlayıcı var OLMAYAN bir pozu üste çıkaramaz.
  `ca2`'de yalnızca B kısmı (GNINA'nın kendi araması) bir şey söyleyebilir.
  Asıl soru `ca9`'da: orada dokuz poz içinde 1,813 Å'lık doğru poz VAR.
- **ÖLÇÜM YAPILDI (23 Aralık 2026, 14:08-14:16, bu bilgisayarda, işlemcide).**
  Arat "yap" dedi, 1,4 GB CUDA 12 kütüphanesi kuruldu ve GNINA koştu
  (`gnina v1.3.3`, `--no_gpu`). **Yerel yolun kapalı olduğu teşhisim
  YARIM YANLIŞTI ve düzeltildi:** asıl engel eksik kütüphaneler DEĞİLMİŞ.
  Kütüphaneler tamamlandıktan sonra bile `./bin/gnina` yine
  "Exec format error" verdi; sebep WSL1'in **Windows dosya sistemindeki
  (`/mnt/c`) bir ELF dosyasını doğrudan çalıştırmaması.** Dinamik
  yükleyiciyle çağırınca (`/lib64/ld-linux-x86-64.so.2 ./bin/gnina`)
  sorunsuz çalışıyor. Yani GPU'suz WSL1'de GNINA **KOŞUYOR**; "WSL1'de
  ekran kartı yok, o yüzden olmaz" korkusu da boş çıktı — `--no_gpu`
  işlemcide gerçekten çalışıyor ve iki hedefin ölçümü toplam ~8 dakika
  sürdü. Sarmal betik: `~/gnina_sarmal.sh` (WSL ev dizininde, depoda
  değil — `/mnt/c`'den çalıştırılamadığı için orada duramaz).

  **A) PUANLAMA — Vina'nın 9 pozunu GNINA puanlarsa doğru poz üste çıkıyor mu?**

  | hedef | CNNscore'un üste koyduğu poz | CNNaffinity'nin üste koyduğu poz | havuzdaki en iyi poz |
  |---|---|---|---|
  | `ca9` | #4 — **1,813 Å → GEÇTİ** | #7 — 3,967 Å → geçmedi | 1,813 Å |
  | `ca2` | #1 — 7,919 Å → geçmedi | #7 — 6,433 Å → geçmedi | 6,169 Å |

  `ca9`'da CNNscore doğru pozu buldu: Vina o pozu 4. sıraya koymuştu
  (−5,89 kcal/mol), CNNscore ise 0,880 ile en üste aldı — yanlış pozların
  CNNscore'u 0,10-0,18 aralığında kaldı. Yani **ayrım nettir, kıl payı
  değil.** `ca2`'de kurtarma zaten imkânsızdı (havuzda doğru poz yok) ve
  ölçüm bunu doğruladı.

  **ÖNEMLİ VE BEKLENMEDİK: iki GNINA ölçüsü AYNI ŞEYİ SÖYLEMİYOR.**
  CNNscore (poz kalitesi) `ca9`'u kurtardı; **CNNaffinity (bağlanma gücü
  tahmini) İKİ HEDEFTE DE yanlış pozu üste koydu.** Bu, aşama 6'yı
  doğrudan ilgilendiriyor: konsensüs sıralama şu an **ikisini de**
  bileşen olarak kullanıyor (`src/06_consensus_ranking.py` satır 11-12).
  Bu iki hedefte CNNaffinity'ye güvenmek yanlış pozu ödüllendirir.

  **B) ARAMA — GNINA kendi pozunu arasa doğru yeri bulur mu?**

  | hedef | ilk pozun sapması | sonuç | ayrıntı |
  |---|---|---|---|
  | `ca9` | **0,989 Å** | **GEÇTİ** | 9 pozun 8'i 2,4 Å altında; Vina'nın en iyisi 1,813 Å'dı |
  | `ca2` | 5,104 Å | geçmedi | ama poz #4 **1,175 Å** — doğru pozu buluyor, 4. sıraya koyuyor |

  `ca9`'da GNINA'nın kendi araması Vina'dan **açık ara iyi**: ilk poz
  0,989 Å, yani kristal yapının neredeyse üstüne oturuyor.
  `ca2`'de arama doğru pozu üretiyor (1,175 Å) ama sıralayamıyor; ayrıca
  dokuz pozun CNNscore'u 0,90-0,96 arasında sıkışık, yani ağ orada
  pozları birbirinden **ayırt edemiyor**.
- **`ca2`'DE BAŞKA BİR ŞEY DAHA VAR, AYRI BAKILMALI.** Vina o hedefte dokuz
  pozun dokuzuna da **0,00 kcal/mol** verdi. Bu bir skor değil, skorun
  hesaplanamadığının işareti. Yani `ca2`'nin sorunu yalnızca "metal
  koordinasyonu puanlanamıyor" olmayabilir; ligand (`SUA`) ya da reseptör
  hazırlığında ayrıca bir kusur olabilir. **Bu ölçülmedi.**
- **ÖLÇÜMÜN SÖYLEDİĞİ (yorum, karar değil):** Arat'ın seçtiği 3. seçenek
  `ca9` için **işe yarıyor** — hem "Vina poz üretir, GNINA (CNNscore)
  karar verir" yolu, hem de GNINA'nın kendi araması geçiyor; ikincisi
  daha iyi. `ca2` için **yaramıyor**; orada ya arama sıralamasının
  düzeltilmesi ya da yukarıdaki 0,00 kcal/mol kusurunun araştırılması
  gerekiyor.
- **HENÜZ KOD DEĞİŞMEDİ.** Bu ölçüm bir karar değil, kararın dayanağı.
  Aşama 4 hâlâ iki hedefte de duruyor. Değişmesi gereken yerler ve
  Arat'ın vermesi gereken kararlar:
  1. `ca9`'da aşama 4'ün redocking kapısı GNINA ile mi koşsun (geçer), yoksa
     Vina ile kalıp "doğrulanmadı" mı desin?
  2. Bu iki hedefte CNNaffinity konsensüsten çıkarılsın mı? (Ölçüm
     "çıkarılsın" diyor ama bu ölçüm TEK hedefte, TEK tohumla yapıldı.)
  3. `ca2`'nin 0,00 kcal/mol kusuru araştırılsın mı?
- **ÖLÇÜMÜN SINIRLARI, dürüstçe:** tek tohum (42), tek ko-kristal ligand,
  her hedefte bir kez. Kutu kristal ligandın kendisinden alındığı için
  B kısmı hafif iyimser bir testtir. "GNINA karbonik anhidrazı çözdü"
  demek için bu yetmez; söylenebilecek olan "bu iki yapıda, bu ligandlarla,
  bir kez ölçüldü ve `ca9` geçti".
- **Ham çıktı:** `ca9/results/gnina_redock_olcum.json` ve
  `ca2/results/gnina_redock_olcum.json` (sonuç klasörleri git'e girmiyor).
- **Nereden çıktı:** A28'in redocking doğrulaması (23 Aralık 2026). Yeni
  eklenen `ca9` geçmeyince karşılaştırma için `ca2` de koşuldu.
- **Ölçülen durum (WSL, AutoDock Vina 1.2.5, exhaustiveness 32):**

  | hedef | ko-kristal ligand | en iyi SKORLU pozun sapması | en yakın poz | en iyi afinite | sonuç |
  |---|---|---|---|---|---|
  | `ca9` (CA IX, 3IAI) | asetazolamid | **5,944 Å** | 1,813 Å (9 pozdan 4.) | −6,55 kcal/mol | GEÇMEDİ |
  | `ca2` (CA II, 3K34) | `SUA` | **7,919 Å** | 6,169 Å (9.) | **0,00 kcal/mol** | GEÇMEDİ |

  Eşik 2,0 Å. Karşılaştırma için aynı gün ölçülen üç kinaz: `pdgfra` 0,505 Å,
  `cdk6` 1,510 Å, `cdk4` 1,711 Å — üçü de geçti.
- **Sebep (ölçümün gösterdiği):** sorun ARAMA değil, SKORLAMA. CA IX'ta Vina
  doğru pozu buluyor (1,813 Å) ama çinko koordinasyonunu puanlayamadığı için
  onu dördüncü sıraya koyuyor. CA II'de büsbütün başarısız: en iyi afinite
  0,00 kcal/mol, yani hiçbir anlamlı bağlanma bulamamış.
- **Neden önemli:** `ca2` katalogta **9 Aralık 2026'dan beri** duruyor ve bu
  kusuru o günden beri taşıyor. Kimse görmedi çünkü **`ca2` hiç koşmadı** —
  uyarı notta yazılıydı ("Vina metal koordinasyonunu iyi skorlamaz") ama
  ÖLÇÜLMEMİŞTİ. Ölçüm, uyarının sandığından kötü çıktı.
- **Şu an ne oluyor (kusur DEĞİL, doğru davranış):** aşama 4 bu iki hedefte
  kendiliğinden DURUYOR. Koşmak isteyen `--continue-on-redock-fail` demek
  zorunda. Yani kimse farkında olmadan doğrulanmamış bir sıralama almıyor.
- **Arat'ın kararı gerekiyor — seçenekler:**
  1. **Olduğu gibi bırak.** İkisi de katalogta kalır, ölçüm notlarda yazılı,
     aşama 4 durur. Maliyeti sıfır; karbonik anhidraz çalışmak isteyen
     bilerek `--continue-on-redock-fail` der.
  2. **Protokolü bu aile için düzelt.** Vina'nın önerdiği yollar: kutuyu
     küçült, exhaustiveness 64, protonasyonu `pdb2pqr` ile yeniden yap.
     Sonuç garanti DEĞİL — Vina'nın skor fonksiyonunda metal koordinasyonu
     yok, bu bir ayar sorunu olmayabilir.
  3. **Çinko-uyumlu bir skorlayıcıya geç** (aşama 5'teki GNINA bu işi daha
     iyi yapar: öğrenilmiş skor fonksiyonu metalleri görür). Bu hedeflerde
     Vina sıralamasını eleme için değil yalnızca poz üretmek için kullanıp
     kararı GNINA'ya bırakmak. En doğrusu bu olabilir ama A6 açık: GNINA
     hiç koşmadı.
  4. **İkisini de katalogtan çıkar.** Dürüst ama kayıp: CA IX'un GBM
     gerekçesi kaynaklı ve gerçek (hipoksi belirteci, kısa sağkalım).
- **Dokunulacak yerler:** `src/04_docking.py` (ayarlar), `src/hedefler.py`
  (notlar), `src/05_rescoring.py` (GNINA yolu seçilirse).

### A3. VEGFR2'de kapı BBB değil, "ilaç benzerliği" — KAPANDI (23 Aralık 2026) — YÜKSEK
- Sebep koddan bulundu (katalogtaki tek bir `cns` işareti), VEGFR2'de kapının
  **bilerek** böyle olduğu kaynaklarıyla yazıldı ve canlı siteye kondu.
  Yeniden koşum yapılmadı; gerekçesi B bölümünde.
- **Bu iş yeni bir madde açtı: A52** (`braf` ve `parp1` da bariyer kapısı
  kapalıydı, oysa hedefleri hücrenin içinde). **A52 aynı gün KAPANDI:**
  Arat "önerdiğini yap" dedi, ikisinin kapısı bariyere çevrildi — aşağıya
  bak.

### A4. Proje amacı ("önce glioblastoma") belgelerde açık yazılı değil — KAPANDI (23 Aralık 2026) — ORTA
- README.md'nin en başına "AMAÇ: önce glioblastoma" bölümü, HEDEFLER.md'ye
  "bu katalog ne için var" bölümü kondu; DEVAM.md'nin AMAÇ paragrafı üç rolü
  anacak biçimde güncellendi. Ayrıntı B bölümünde.
- Kataloğa "rol" alanı **bilerek eklenmedi** (A19: rolü kullanıcı seçsin).

### A5. ML modeli planlanan türden değil — KUSUR BULUNDU VE DÜZELTİLDİ, D-MPNN ÖLÇÜLDÜ (25 Aralık 2026); KARAR VERİLDİ: D-MPNN OLMAYACAK (Arat, 25 Aralık); METİN DÜZELTMESİ AÇIK (A70) — ORTA
- **İlk sorun (yazıldığı hâliyle):** aşama-3 koşumlarının hepsinde
  `chemprop` kurulu olmadığı için yedek Random Forest çalıştı; D-MPNN hiç
  koşmadı.
- **GERÇEK SEBEP BU DEĞİLMİŞ.** chemprop bu makinede KURULU (2.3.1, torch
  2.16.0). D-MPNN'in koşmamasının üç ayrı kod kusuru varmış:
  1. **Konsol betiği bulunamıyordu.** Kod `shutil.which("chemprop")` ile
     arıyordu; boru hattı sanal ortamı etkinleştirmeden çağrıldığı için
     (`~/venv/bin/python3 src/03_dl_screening.py`) `~/venv/bin` PATH'te
     olmuyor ve betik ORADA DURDUĞU HÂLDE bulunamıyordu.
  2. **Yedek çağrı hiçbir şey yapmıyordu.** `python -m chemprop.cli.main
     train` deneniyordu; chemprop 2.x'te o modülde
     `if __name__ == "__main__"` satırı YOK — komut çıktı vermeden, hata
     vermeden, 0 ile çıkıyor. Eğitim koşmuş görünüp checkpoint üretmiyor,
     kod da "checkpoint bulunamadı" deyip sessizce yedek modele düşüyordu.
     **Beş yayın koşumunun beşi de bu yüzden D-MPNN'siz kaldı.**
  3. **Bölme chemprop'a hiç ulaşmıyordu.** `--separate-val-path` /
     `--separate-test-path` chemprop 2.x'te yok; "sürüm farkına
     dayanıklılık" kodu bu bayrakları eleyip komutu yeniden koşuyordu.
     Yani chemprop bizim iskelet tabanlı bölmemizi hiç görmeden kendi
     rastgele bölmesini yapardı.
- **DÜZELTİLDİ:** (1) konsol betiği önce yorumlayıcının yanında aranıyor;
  (2) modül yolu gerekirse işlevi doğrudan çağıran bir `-c` kullanılıyor;
  (3) bölme chemprop 2.x'e `--splits-column` ile tek dosyada veriliyor;
  (4) **kritik bayraklar artık sessizce atılamıyor** — biri tanınmazsa
  aşama duruyor (modelin neyle eğitildiğini değiştiren bayrak sessizce
  düşürülemez); (5) yedek modele düşülürse **sebebi** koşumun özetine
  yazılıyor ve sayfada o sebep gösteriliyor — eskiden sayfa sebebi
  **uyduruyordu** ("Chemprop kurulamadı" yazıyordu, oysa kurulu olup
  çağrılamamış da olabilirdi).
- **ÖLÇÜM (VEGFR2, 9676 molekül, aynı iskelet bölmesi 7740/967/969, 50
  tur, CPU):**
  | model | R² | RMSE | MAE |
  |---|---|---|---|
  | chemprop-2.3.1 (D-MPNN) | **0,5996** | 0,7567 | 0,5680 |
  | rf_morgan_fallback (yedek) | **0,6386** | 0,7189 | 0,5356 |
  - **D-MPNN bu hedefte yedek modelden daha iyi DEĞİL** (R² 0,60 vs 0,64).
  - Eğitim süresi ~25 dk (50 tur, 4 çekirdek, GPU yok) — A29'daki
    "CPU'da saatler sürerdi" tahmini bu veri boyutunda doğru değil.
  - **Seçilen 20 adayın yalnızca 2'si ortak.** Yani iki model benzer
    doğrulukta ama neredeyse tamamen FARKLI moleküller seçiyor.
  - Kontrol (Axitinib) tahmini: D-MPNN 9,545 / yedek 9,009.
  - Ölçüm çıktısı: `olcumler/a5_cikti/sonuc.txt`. Ölçüm, yayındaki
    koşumlara dokunulmadan ayrı bir dizinde yapıldı.
- **ARAT'IN KARARI (25 Aralık 2026, 14:35): D-MPNN olmasın.** Aşama 3 Random Forest kalır; aşağıdaki iki soru bu kararla kapandı. Yanlış kalan metinler ve yedek-model dili A70'te. Sorular kayıt için duruyor:
  1. **Yayın koşumları D-MPNN ile yeniden koşulsun mu?** Ölçüm doğruluk
     bakımından bir kazanç göstermiyor (R² 0,60 < 0,64) ama aday listesi
     neredeyse tamamen değişiyor; yeniden koşmak aşama 3-7'yi beş hedef
     için baştan yapmak demek (hedef başına ~25 dk eğitim + yerleştirme).
  2. **chemprop GPU'suz makinelerde varsayılan olarak kurulsun mu?**
     Şu an kurulmuyor (A29: torch 547 MB). Ölçülen eğitim süresi 25 dk.
- **AÇIK KALAN (ölçülmedi):** "eğitim atlandı" (paylaşılan önbellekten
  model) yolu gerçek bir D-MPNN checkpoint'iyle denenmedi.

### A6. GNINA (aşama 5) yerelde koşmadı; Colab T4'te 20 Aralık'ta koştu — KISMEN GÜNCEL DEĞİL (23 Aralık) — ORTA
- **23 Aralık notu:** aşağıdaki "hiç koşmadı" yalnızca yerel makine içindi. Colab T4'te GNINA
  7 pozla uçtan uca çalıştı (C. KAYIT, 20 Aralık gece). Beş yayın koşumu GNINA'sız kaldı; bu hâlâ doğru.
- **Sorun:** GPU yok, bu yüzden ikinci puanlama yapılamadı; birleşik sıralama
  GNINA bileşensiz kuruldu. Öğrenci paketinde GPU veren teklif doğrulanamadı.
- **Ne yapılacak:** İsteğe bağlı: kısa süreli GPU makinesi (ör. Azure kredisi).
  Yapılmazsa sitede "ikinci puanlama yok" sınırı açıkça yazılı kalmalı.

### A9. Üç Colab başlatıcısı + iki site klasörü — BAŞLATICI KISMI KAPANDI (19 Aralık 2026) — DÜŞÜK
- **KAPANAN KISIM (19 Aralık 2026):** Üç başlatıcı `BASLAT.py` içinde
  birleşti; üçü de işi ona devreden kısa dosyalara dönüştü (eski not
  defterleri ve Drive kopyaları çalışmaya devam etsin diye silinmedi).
  "Hangi hücreyi seçmeliyim?" bloğu ve onu üç dosyada aynı tutmayı zorlayan
  test birlikte kalktı. **Sınır:** birleşme Colab'da DENENMEDİ (bu ortamdan
  Colab'a erişilemiyor); sözdizimi ve 59 denetimle doğrulandı, gerçek
  doğrulama Arat'ın kendi Colab'ında olacak.
- **AÇIK KALAN:** iki site klasörü (`<hedef>/site/` ve `docs/<hedef>/`).
- **Sorun (ilk hâli):** `COLAB_BASLAT.py`, `KUR_VE_CALISTIR.py`, `ARAYUZ_BASLAT.py` ve hem
  `<hedef>/site/` hem `docs/<hedef>/` var; tek araç ve tek site olduğu halde
  üç ayrı şey gibi görünüyor.
- **Ne yapılacak:** Başlatıcıları tek dosyada birleştir; aşama 7 doğrudan
  `docs/<hedef>/` içine yazsın. (Arat'ın onayı bekleniyor.)

### A11. Depo adı eski — DÜŞÜK
- Depo `denizel-dogal-urun-taramasi`; proje OnkoSilico oldu. Arat'a soruldu,
  yanıt gelmedi. **Kendiliğinden değiştirilmeyecek.** Değişirse `README.md`
  rozet adresi ve DEVAM.md'deki iki adres güncellenir; Colab `github/`
  yükleyicisi yönlendirmeyi izlemeyebilir.

### A12. Bütçe payı sonradan yeniden hesaplanmıyor — DÜŞÜK
- Koşan istek payını geri vermiyor, yeni gelen önündekinin payından
  faydalanamıyor. Tahmin edilebilirlik için bilinçli. (§2.5-6)

### A13. Tam kipte açlık (starvation) mümkün — DÜŞÜK
- Sunucu hiç boşalmazsa Tam kipli istek hiç başlamayabilir. Ekranda yazıyor,
  DURDUR çalışıyor. İstenirse bekleme üst sınırı eklenebilir. (§2.5-7)

### A14. Eski alanları silen zamanlayıcı yok — DÜŞÜK
- `app/temizlik.py` yalnızca rapor verir; düzenli çağıran bir cron/zamanlayıcı
  operatörün işi. Bilinçli: kendiliğinden silmek yedeksiz veriyi siler.

### A15. `yerel_kur.sh` yalnızca sözdizimi denetlendi — KISMEN ÖLÇÜLDÜ (25 Aralık 2026) — DÜŞÜK
- Davranışı (apt, Vina/GNINA kurulumu) Codespaces/WSL2'de sınanmadı.
- **25 Aralık 2026'da bu makinenin WSL'inde bakıldı (sistemi DEĞİŞTİRMEDEN).**
  Betiğin kurmak istediği 10 paket adının 7'si bu makinenin apt
  dizininde var: `python3-venv`, `python3-dev`, `build-essential`,
  `libgomp1`, `libxrender1` (kurulu), `libxext6` (kurulu), `wget` (kurulu).
  Üçü **doğrulanamadı**: `python3-pip`, `libboost-all-dev`,
  `libopenblas-dev`. Sebep paketlerin yokluğu değil, bu makinenin apt
  dizininin eksik indirilmiş olması (yalnızca 6 `Packages` dosyası var;
  dağıtım "resolute"). Tamamlamak `sudo apt-get update` gerektirir, yani
  Arat'ın sistemini değiştirir — **sorulmadan yapılmadı**.
- **Hâlâ sınanmayan:** `apt-get install`'ın kendisi, Vina/GNINA ikili
  dosyalarının indirilmesi, `.venv` kurulumu ve `00_setup.py --install-deps`
  akışı. Bunlar ancak temiz bir makinede/konteynerde sınanabilir.

### A25. Kapak, yayından yeniden üretilemiyor — KAPANDI (18 Aralık 2026)
- **Sorun:** `src/kapak.py` her hedefin **koşum kökündeki**
  `logs/06_consensus_ranking_summary.json` dosyasını okuyor. Yayınlanmış
  `docs/<hedef>/` klasöründe o dosya yok (yalnızca sayfa ve `veri.json`
  var). Koşum kökü silinince ya da başka bir bilgisayara geçilince kapak
  **yeniden üretilemiyor**.
- **Nerede görüldü:** 18 Aralık 2026, A1 düzeltilirken. Koşumlar WSL'de
  yapılmıştı; Windows kopyasında yoktular. `docs/index.html` o yüzden
  yayındaki kendi satırları okunup aynı `kapak_html()` fonksiyonuna
  verilerek üretildi. Sayılar birebir korundu, hiçbiri yeniden
  hesaplanmadı — ama bu tek seferlik bir yoldu, tekrarlanabilir değil.
- **Ne yapıldı (planlanandan daha azı yetti):** Madde "aşama 7 özeti
  `docs/<hedef>/` içine de yazsın" diyordu. Bakınca gerek olmadığı
  görüldü: yayınlanan `veri.json` kapağın ihtiyaç duyduğu **her sayıyı
  zaten içeriyor** (aday sayısı `n`, referans ilaç / Vina skoru / eşiği
  geçen sayısı `kunye.referans` içinde). Eksik olan, kapağın oraya
  **bakmamasıydı**. Aynı sayıyı ikinci bir dosyaya kopyalamak tek kaynak
  kuralını bozardı; onun yerine `kapak.py` iki yerleşimi de tanıyor
  (`yerlesim_bul`): önce koşum kökü, yoksa yayınlanmış klasör. İkisi
  birden varsa koşum kökü kazanır. `aşama 7` hiç değişmedi.
  Alan adı da `docs/CNAME`'den okunuyor — yeniden üretimde `--alan-adi`
  unutulunca adres satırı sessizce düşüyordu.
- **Kanıt:** yayındaki `docs/index.html` bir yana kopyalandı,
  `python src/kapak.py --kok docs --cikti docs` koşuldu, `diff` hiçbir
  fark göstermedi.
- **Dokunulan yerler:** `src/kapak.py`, `tests/test_kapak.py` (36 → 64
  denetim).

### A16. GitHub bağlantısı (`plugin:github:github`) bozuk — DÜŞÜK
- "Authorization header is badly formatted". Push'u engellemiyor ama
  Claude'un bazı GitHub araçları kullanılamıyor.

### A17. Hugging Face Spaces (isteğe bağlı) — DÜŞÜK
- Ziyaretçinin kendi molekülünü sunucuda denemesi için. Şu an
  `KENDI_MOLEKULUNU_DENE.ipynb` bu işi ziyaretçinin kendi Colab'ında
  yapıyor; daha iyi bir çözüm olabilir. Ücretsiz katmanda GPU yok.

### A32. Hesaplamayı Arat'ın bilgisayarında sunma (Colab isteğe bağlı) — ORTA (karar: Arat, 18 Aralık)
- **Fikir (Arat):** Normal kullanıcılar molekülünü siteye gönderir, hesaplama
  Arat'ın bilgisayarında koşar. Colab yalnızca kendi koşturmak isteyenler
  için ikinci yol olur. Kullanıcıya kurulum ve Colab hesabı gerekmez.
- **Şu an:** onkosilico.me sabit sayfa (GitHub Pages); hesaplama yapmaz.
  Kendi molekülünü deneme yolu `KENDI_MOLEKULUNU_DENE.ipynb` (ziyaretçinin
  kendi Colab'ı). A17 ile ilgili.
- **Gerekenler:** (1) siteyle bilgisayar arasında güvenli köprü (port açmadan
  "tünel", ör. Cloudflare Tunnel; bu projede denenmedi); (2) gönderme formu
  ve kuyruk (kuyruk/bütçe/önbellek mimarisi var, dış kullanıcıya ne kadar
  hazır olduğu KONTROL EDİLMEDİ); (3) bilgisayar kapalıyken siteyi
  "şu an hesaplama yapılamıyor" diye açıkça göstermek.
- **Riskler:** Güvenlik en önemlisi: yabancı girdisi kişisel bilgisayarda
  işlenir, bu yüzden izole ortam (ayrı kullanıcı/kapalı kutu), girdi denetimi
  ve bilgisayarın geri kalanına erişimin olmaması şart. Süre: ~87,5 sn/molekül,
  100 molekül ≈ 2,4 saat/hedef, çok hedefte çarpılır; kullanıcı başına sınır
  gerekir. Veri: gönderilen moleküller yayımlanmamış araştırma olabilir;
  saklama ve silme süresi önceden belirlenmeli. Süreklilik: elektrik/internet
  kesintisi, ev interneti ve üniversite ağı kuralları kontrol edilmeli.
- **Tek deneyim (A18) ile uyum:** Çelişmez, yeter ki arayüz aynı olsun ve
  hesaplamanın nerede koştuğu arka planda bir seçim kalsın; iki ayrı ürün
  gibi görünmesin.
- **Öneri:** Önce küçük deneme: birkaç güvenilen kişiye açık, kullanıcı
  başına sınırlı, izole çalışan sürüm. Sorunsuzsa herkese açılır. Herkese
  açık sunucuyu doğrudan kişisel bilgisayara bağlamak en riskli seçenek;
  ileride küçük kiralık sunucu daha güvenli olabilir (ağır docking nedeniyle
  ucuz değil).
- **Bekleyen karar:** Arat deneme sürümünün ne zaman ve kimlerle başlayacağını
  söylemedi; şimdilik yalnızca kayıt, kod yazılmadı.

### A33. TEK ANA SAYFA: sade, anlaşılır, ayrıntılı arayüz — YÜKSEK (Arat'ın isteği, 18 Aralık akşam)
- **İLKE — GELİŞMİŞ SEÇENEKLER KURALI (Arat, 25 Aralık 2026, 14:34):**
  gelişmiş kullanıcının ihtiyacı olabilecek **her seçenek sunulur**, ama
  **normal kullanıcının kafası karışmaz**; amaç basit, güzel bir arayüz ve
  kullanım. Uygulaması: (a) normal ekranda yalnızca temel akış durur
  (hedef, moleküller, "ne olacak?", başlat); (b) ileri seçenekler (testleri
  kapatma ve kapıyı değiştirme, adım aralığı, eski sıralama vb.) ayrı bir
  yerde, **açılıp kapanan "Gelişmiş" bölümlerinde ve varsayılan olarak
  KAPALI** durur; (c) yeni bir seçenek eklenirken önce "normal kullanıcı bunu
  görmek zorunda mı?" diye sorulur. **Dürüstlük koşulu (öneri):** bölüm kapalı
  olduğu için seçenek GİZLİ kalabilir ama **sonucu gizli kalamaz** (kural 7):
  varsayılandan farklı ayar seçilmişse kapalı bölümün başlığında "N ayar
  değiştirildi" gibi bir gösterge durur ve sonuç sayfası bunu üstte söyler.
  Bu ilke A68, A69 ve A70'e uygulandı.
- **1. PARÇA BİTTİ (18 Aralık 2026, gece):** Ana ekran adım adım akışa
  çevrildi: **1.** hedef seç, **2.** moleküllerini ver, **3.** başlamadan
  önce "ne olacak?" kutusu, **4.** tek başlat düğmesi, **5.** sade adlarla
  izleme, **6.** sonuca git. Aşama numaraları ana akıştan kalktı (sade
  adlar geldi: "Beyne geçebilir mi?", "Hedefe yerleştirme"...), sunucu
  klasör yolu ve komut satırı yönlendirmesi ekrandan silindi, operatöre
  ait ne varsa (yerleştirme kipi, bilimsel ayarlar, kısa prova, kaldığı
  yerden devam, tek tek adım, çalışma alanı, ham günlük) kapalı gelen
  **Gelişmiş** bölümüne taşındı. **Hiçbir hesap mantığı değişmedi.**
  Gerçek ekran görüntüsüyle doğrulandı. Ayrıntı: `DEVAM.md` §2.24.
- **2. PARÇA BİTTİ (18 Aralık 2026, gece):** Hedef başına ayrı sayfa
  KALKTI. Artık tek bir `docs/index.html` var; beş hedefin sonucu o
  sayfanın içinde, hedef seçiciyle değişiyor. Eski adresler
  (`onkosilico.me/egfr/` vb.) silinmedi, tek sayfadaki doğru hedefe
  yönlendiriliyor. Hiçbir sayı yeniden hesaplanmadı: her hedefin sonuç
  gövdesi, o hedefin yayınlanmış sayfasından olduğu gibi alındı (A25'teki
  ilkenin aynısı). Yeni modül `src/sonuc_gorunumu.py`, yeni süit
  `tests/test_tek_sayfa.py` (84 denetim). Ayrıntı: `DEVAM.md` §2.25.
- **3. PARÇA BİTTİ (18 Aralık 2026, gece):** Site ve hesaplama arayüzü
  artık tek kapı. Ana sayfanın en üstünde "Kendi molekülünle dene"
  kutusu var ve iki hâli kendi anlıyor. **Kapalıyken** (varsayılan):
  Arat'ın yazdırdığı cümle + tek seçenek Colab; sıra yok, bekleme yeri
  yok, takip kodu yok, yükleme kutusu yok — yani hiçbir kullanıcı
  molekülü saklanmaz. **Açıkken**: hesaplama arayüzü aynı sayfanın
  içinde, çerçevede açılıyor. Açma/kapama `docs/sunucu.json` dosyasının
  tek alanıyla yapılıyor; siteyi yeniden üretmek gerekmiyor ve üretim
  o dosyaya dokunmuyor. Varsayılan adres BOŞ: hiçbir makine istemeden
  dışarıya açılmış görünmüyor. Ayrıntı: `DEVAM.md` §2.26,
  kurulum: `YAYINLA.md` §3c.
- **AÇIK KALAN parçalar:** (c) kendi hedefini arayüzden ekleme **A27 ile
  23 Aralık 2026'da kapandı** (kalan parçası: yan etki hedefi seçimi, A49).
  A32'nin asıl riski (Arat'ın bilgisayarını dışarıya açmak)
  DURUYOR: sayfa tarafı hazır ama tüneli kurmak ve güvenliğine karar
  vermek Arat'ın açık eylemi. Ayrıca çok hedefi
  AYNI ANDA seçip tek tabloda birlikte görmek (A33'ün 2. maddesindeki
  "hedef sütunları, ortak sıralama") henüz YOK: bugün hedefler tek tek
  seçiliyor. Karşılaştırma şimdilik arayüzün "Çapraz hedef" sekmesinde.
- **İstek (Arat):** (1) Herkesin ilk açtığı **tek bir ana sayfa**; adım adım
  ilerleyen bir akış. (2) Site (onkosilico.me) ve hesaplama arayüzü **ayrı
  iki dünya olmasın**, tek kapı olsun (A32 ile bağlantılı). (3) Arayüz
  **net, anlaşılır, sade ama ayrıntılı** olsun. Arat'ı dış kullanıcı say.
- **Şu anki sorun:** Arayüz yazılımcı için yazılmış: aşama numaraları
  (0+7), "Duman testi", "Kaldığı yerden devam et", "Çalışma alanı", yerleştirme
  kipi, bütçe, kuyruk, sunucu yolları ve `python src/...` komutları ana
  ekranda duruyor. Dış kullanıcıya bir şey ifade etmiyor. A27 (komut satırı
  yönlendirmesi) aynı kökten **ve 23 Aralık 2026'da kapandı**.
- **Hedef akış (ana ekran, yukarıdan aşağı):**
  1. **Hedef seç:** kısa Türkçe açıklama + "Glioblastomadaki rolü" (kaynaklı).
     Yanında "Kendi hedefimi ekle" (A27, komut satırı YOK) — **yapıldı,
     23 Aralık 2026**.
  2. **Moleküllerini ver:** dosya yükle / yapıştır / hazır denizel kütüphane.
     Kaç molekül geldiği ve hangi kipe düştüğü burada, sade cümleyle yazılır.
  3. **Ne olacak?** (başlamadan önce okunan kutu): tahmini süre; ilk
     kurulumda ne kadar veri ineceği (A29), hangi kapı çalışacak ve neden,
     kaç molekül elenebilir/etiketlenir. Hiçbir sürpriz kalmasın.
  4. **Başlat:** tek büyük düğme.
  5. **İlerleme:** aşama numarası yerine sade adımlar ("Moleküller
     hazırlanıyor", "Beyne geçebilir mi?", "İlaç benzerliği", "Hedefe
     yerleştirme", "Sıralama") ve her adımın altında 1-2 cümle: ne yapıyor,
     neden. Durdur her zaman görünür.
  6. **Sonuç:** tek sayfa, her kullanıcıda aynı rapor biçimi; bu sayfa ana
     sayfadan tek tıkla.
- **"Gelişmiş" (kapalı gelir, açılır):** aşama seçme, duman testi, kaldığı
  yerden devam, bilimsel ayarlar (eşikler, aday sayısı, zaman sınırı),
  çok hedefli ölçüm (A20, varsayılan KAPALI, süre tahminiyle), yerleştirme
  kipi, çalışma alanı, kuruluma ait ayarlar.
- **Ekrandan kalkacaklar:** sunucu klasör yolları, ortam değişkenleri, her
  ekranda `python ...` komutu, aşama numaraları (ana akışta).
- **"Sade ama ayrıntılı" nasıl olacak:** Ana ekran kısa; her kutunun altında
  "Daha fazla bilgi" açılır bölümü tam açıklamayı taşır (hiçbir ayrıntı
  silinmez, yalnızca katlanır). Terimler (docking, BBB, Lipinski, Veber,
  QED, kapı, referans ilaç) ilk geçtiği yerde tek cümleyle açıklanır.
- **Siteyle birleşme — A33'ÜN PARÇASI, ERTELENMEDİ (Arat, 18 Aralık akşam:
  "site ve arayüz birleşsin kısmını da istiyorum"):** İki istek birlikte
  yapılacak: (a) hedef başına ayrı sayfa yok, (b) site ve arayüz tek yer.
  Gerçek durum: onkosilico.me GitHub Pages'te sabit sayfa, hesaplama
  yapamaz; hesaplama için arkada çalışan bir sunucu gerekir (A32). Bu yüzden
  tek sayfanın iki hâli olacak: **bilgisayar açıkken** hesaplar; **kapalıyken**
  (Arat'ın kararı, 18 Aralık akşam, SON HÂL) **bekleme sırası YOK.** Sayfa
  yalnızca şunu yazar: "Sistem şu an kapalı. Başka bir zaman yükleme
  yapabilir ya da sistem açıldığında molekülünüzü yükleyebilirsiniz." Yanında
  tek seçenek **Colab** (kendi Colab'ında koştur). "Kendi bilgisayarında
  çalıştır" seçeneği SUNULMAZ. Örnek koşumlar görünür; kırık sayfa yok.
  **Neden böyle (Arat'ın gerekçesi):** Sıra, hep açık bir bekleme yeri, veri
  saklama ve gizlilik kuralı gibi ek dertler getirirdi; sade tutuluyor. **Bu
  yüzden hiçbir kullanıcı molekülü sistem kapalıyken saklanmaz** (A32 veri
  riski büyük ölçüde ortadan kalkar). Sayfa, sistemin açık olup olmadığını
  yalnızca "ulaşılabiliyor mu?" diye bakarak anlar; bunun için saklama gerekmez.
- (Önceki ayrıntı:) Ana sayfa onkosilico.me'nin kendisi olur;
  "Hesapla" bölümü hesaplayan arayüze bağlanır. Hesaplamanın nerede
  koştuğu (Arat'ın bilgisayarı / Colab / kullanıcının kendisi) arka planda bir
  seçim kalır, ekranda iki ayrı ürün gibi görünmez.
- **DÜZELTME (Arat, 18 Aralık akşam): ARTIK HEDEF BAŞINA AYRI SAYFA
  YOK.** Bugünkü site bir kapak + beş ayrı sayfadan oluşuyor
  (`docs/egfr/`, `vegfr2/`, `met/`, `ache/`, `maob/`; her biri kendi
  `index.html`'i). Arat bunu **istemiyor**. Hedef bir **seçim**dir, ayrı
  bir yer değil:
  1. Tek ana sayfa, tek adres. Hedefler sayfanın içinde seçilir (kutu/sekme).
  2. Kullanıcı birden fazla hedef seçerse sonuç **tek bir sonuç sayfasında**
     birlikte gösterilir: her molekül için hedef sütunları, ortak sıralama,
     yan hedef uyarıları (A19/A21). "Hedef sayfaları arasında gezme" kalkar.
  3. Mevcut beş örnek koşum da ayrı sayfa olmaz; ana sayfada "Örnek
     koşumlar" bölümünde, hedef seçici ile aynı sayfa içinde görünür.
  4. Kullanıcının kendi koşumu ve örnek koşumlar **aynı sonuç görünümünü**
     kullanır (A18 ilkesi).
  5. Kodda etkilenecek yer: `src/07_yayinla.py` ve `src/kapak.py` (hedef
     başına sayfa üretiyor), `docs/` dizin yapısı, kapaktaki bağlantılar.
     Eski adresler (`/egfr/` vb.) kırılacağı için yönlendirme gerekir.
- **Sıralama önerisi (hepsi A33 kapsamında, hiçbiri silinmedi):**
  1. Tek ana sayfa + hedefler seçim + tek sonuç sayfası + sade/ayrıntılı
     arayüz (hesaplamanın yerinden bağımsız).
  2. Siteyle birleşme: aynı sayfa onkosilico.me'de; arka sunucuya bağlanma
     (A32 küçük deneme, güvenlik önlemleriyle).
  3. Bilgisayar kapalıyken: "sistem kapalı, sonra yükleyin" mesajı +
     Colab seçeneği + örnek koşumlar. Sıra, bekleme yeri, takip kodu YOK.
- **Kabul ölçütü:** Terim bilmeyen biri (Arat dahil) kimseye sormadan
  hedefi seçip molekülünü verir, süreyi ve ne olacağını önceden okur, koşumu
  izler ve sonucu açar. Gerçek ekran görüntüsüyle (Arat'ın gösterdiği gibi)
  doğrulanır; "kod var" yetmez.
- **Dikkat (kodlayan oturum için):** `app/arayuz.py` büyük ve yoğun; başka
  bir oturum yarım iş bırakmış olabilir. Önce `git status`. Yeni parça
  eklerken kural 6: "dış kullanıcı bunu nasıl görecek?" yazılı yanıtlansın.
- **Bağlantılı maddeler:** A18 (yeniden açıldı), A20 (çok hedefli ölçüm
  isteğe bağlı), A27 (kendi reseptörünü ekle), A29 (indirme boyutu), A30
  (eksik kütüphane), A32 (hesaplamayı Arat'ın bilgisayarında sunma).

### A34. KODUN KORUNMASI (çalınma riski) — KISMEN KAPANDI (23 Aralık 2026) — YÜKSEK (Arat'ın sorusu, 18 Aralık akşam)

- **KAPANAN KISIM (a + b): lisans seçildi ve yazıldı.**
  **Arat'ın seçimi (23 Aralık 2026): Apache License 2.0.** (Öteki iki
  seçenek — GPL-3.0 ve PolyForm Noncommercial — seçilmedi; yani Arat
  ticari kullanımı engellememeyi tercih etti.)
  - `LICENSE` dosyası eklendi. Metin **ezberden yazılmadı**:
    apache.org/licenses/LICENSE-2.0.txt indirildi, satır sonları LF'ye
    çevrildi ve başka hiçbir şeye dokunulmadı. Doğrulanabilir olsun diye
    özeti üç yere yazıldı (dosya, README, test): sha256
    `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`.
    Lisans metnine tek harf dokunmak onu başka bir lisans yapar; test
    bunu yakalar.
  - `NOTICE` dosyası eklendi (Apache 2.0'ın 4(d) maddesi: yeniden dağıtan
    kişi bunu da taşımak zorunda). İçinde beş veri kaynağının lisansı ve
    dört atıf DOI'si var; **dört DOI'nin de cilt/sayı/sayfa bilgisi
    Crossref'ten doğrulandı**, hafızadan yazılmadı.
  - `README.md` §8 "Lisans ve atıf" eklendi: kod Apache 2.0, ama bir
    tablo hangi verinin hangi lisansta olduğunu ve **ticari kullanıma
    açık olup olmadığını** tek bakışta gösteriyor. Özeti: *kodu
    satabilirsin, CMNPD verisiyle birlikte satamazsın.*
  - **Telif satırı: `Copyright 2026 Arat Ersin Çil (GitHub: Kursat1350)`.**
    Önce kullanıcı adı yazdım ve gerekçesini "depo herkese açık, gerçek
    adı yazmak Arat adına kalıcı bir gizlilik kararı olur" diye kaydettim.
    **O gerekçe yanlıştı ve aynı gün düzeltildi:** gerçek ad `DEVAM.md`
    satır 3240'ta zaten yazılı ve o dosya 9 Aralık'tan beri herkese açık.
    Yani kullanıcı adı hiçbir şeyi gizlemiyor, yalnızca telif notunu
    zayıflatıyordu (ihlalde "bu Kursat1350 kim" sorusu ayrıca
    ispatlanmalı olurdu). Arat sorulunca gerçek adı seçti.
  - Testler: yeni süit `tests/test_lisans.py` (**88 denetim**; yazıldığı
    gün 80'di). Süit yalnızca "metin doğru mu" demiyor, **"yayınlanan
    sayfada gerçekten duruyor mu"** diye de bakıyor; A48'de metin
    kaynakta düzelip sayfada eski kaldığı için. Yakaladığı DOĞRULANDI:
    bir sayfa bilerek eskitildi, süit dördünü birden adıyla bildirdi.
    **23 Aralık incelemesi:** suitin kendisinde üç sahte denetim
    bulundu ve düzeltildi (lisansı yanlış kaynağa yazmak, elle
    düzeltilmiş KAYNAK.json ve altbilgiye paragraf eklemek fark
    edilmiyordu). Ayrıntı: C. KAYIT ve DEVAM.md 2.46.
- **AÇIK (c): Zenodo DOI.** Yapılamadı, çünkü Arat'ın kendi Zenodo
  hesabıyla GitHub'ı bağlaması gerekiyor; bu benim yapabileceğim bir şey
  değil. Yolu: zenodo.org'a GitHub ile giriş → Settings → GitHub → depoyu
  "On" yap → GitHub'da bir **release** oluştur (ör. `v1.0`) → Zenodo
  kendiliğinden DOI verir. O zamana kadar README §8 geçici atıf cümlesi
  taşıyor ve DOI'nin alınmadığını açıkça yazıyor.
- **AÇIK (d): üniversite danışması.** Tez/akademik çalışma olduğu için
  Üsküdar Üniversitesi'nin fikri mülkiyet kuralları da geçerli olabilir;
  teknoloji transfer ofisine/hukuk birimine sorulması gerekiyor. Bu
  görüşmede **A51'deki soru da sorulmalı** (iki ShareAlike koşulunun
  çakışması). Lisans seçildiği için bu artık bir engel değil, bir teyit.

- **Soru (Arat):** Colab'da çalıştıran biri ya da GitHub'dan biri bütün
  projeyi çalabilir mi? Nasıl korunur?
- **Gerçek durum (18 Aralık 2026, ölçüldü):** Depo **public**; herkes kodu
  görebilir, kopyalayabilir, Colab'da çalıştırabilir. Depoda **LICENSE
  dosyası yok**, README'de de lisans geçmiyor. Lisanssız kod hukuken
  "tüm hakları saklıdır" sayılır, ama kimse neyin serbest olduğunu bilmez
  ve ihlali ispatlamak zorlaşır. Git geçmişi (37 commit) kodu 9 Aralık'tan
  beri senin yazdığının değiştirilemez kanıtı.
  **(23 Aralık 2026 — bu paragrafın ilk yarısı ARTIK DOĞRU DEĞİL:**
  `LICENSE` ve `NOTICE` dosyaları var, README §8 lisansı yazıyor. Depo
  hâlâ public ve kod hâlâ kopyalanabilir; değişen şey, artık neyin
  serbest neyin olmadığının **yazılı** olması. Paragraf silinmedi çünkü
  o günkü durumun kaydı.)
- **Zaten korunan:** molekül kütüphanesi (`input/`), tüm sonuç/model
  klasörleri ve Vina/GNINA ikilileri git'e GİRMİYOR. Sentry anahtarı koda
  gömülü değil.
- **Seçenekler ve bedelleri:**
  1. **Lisans + atıf (önerilen):** kullanım koşulunu yazılı yapar (ör.
     ticari olmayan kullanım serbest, ticari için izin; atıf şartı).
     Kopyalamayı teknik olarak durdurmaz, hukuki zemin verir. Lisans
     türünü Arat seçecek: kimse ticari kullanamasın mı, yoksa serbest ama
     atıflı mı?
  2. **Zenodo ile DOI:** kod "şu tarihte, şu kişi tarafından yayımlandı"
     diye kalıcı kayıt altına girer; atıf cümlesi README'ye konur.
  3. **Depoyu private yapmak:** Colab'ın `github/` yükleyicisini ve
     "Kendi molekülünü dene" notebook'unu bozar; Pages'in private depoda
     çalışıp çalışmadığı DOĞRULANMADI. Şimdilik önerilmez (A33/A32 ile
     çelişir).
  4. **Kodu ikiye bölmek:** çekirdeği (puanlama, kapı mantığı) private
     tutup yalnızca arayüz/kabuğu public bırakmak. Büyük yeniden
     düzenleme.
  5. **Hesaplamayı kendi sunucunda tutmak (A32):** kullanıcı kodu hiç
     indirmez; gerçek koruma bu. Ama Colab seçeneği (A36) sunulduğu sürece
     o yoldan kod yine görülür.
- **Not:** Kod lisansı ile veri lisansı ayrıdır. ChEMBL'den türeyen
  veriler, kodun lisansı ne olursa olsun CC BY-SA kalır (bkz. A35).
- **Önemli:** Bu bir hukuki danışmanlık değil. Tez/akademik çalışma
  olduğu için **üniversitenin fikri mülkiyet kuralları** da geçerli
  olabilir; lisans seçmeden önce üniversitenin teknoloji transfer
  ofisine/hukuk birimine sorulması önerilir.
- **Yapılacak:** ~~(a) Arat lisans türünü seçer; (b) LICENSE dosyası +
  README atıf bölümü;~~ **(a) ve (b) 23 Aralık 2026'da yapıldı (yukarı
  bak).** Kalan: (c) Zenodo DOI; (d) üniversite danışması — ikisi de
  Arat'ın kendi hesabını/görüşmesini gerektiriyor.

### A35. DIŞ ARAÇ VE VERİ LİSANSLARI — KISMEN KAPANDI (23 Aralık 2026) — YÜKSEK (Arat'ın sorusu, 18 Aralık akşam)

- **KAPANAN KISIM: "doğrulanmayan" satırların hepsi doğrulandı, ikisi
  yanlış çıktı.** 18 Aralık'ta tabloda yedi satır "hafızadan,
  doğrulanmadı" diyordu. 23 Aralık'ta hepsi **aracın kendi deposundaki
  LICENSE dosyasından** okundu:
  RDKit **BSD-3-Clause** · Chemprop **MIT** · Gradio **Apache 2.0** ·
  Open Babel **GPL-2.0** · PLIP **GPL-2.0** · Meeko **LGPL-2.1**.
  Altısı da hafızadaki değerle uyuştu (RDKit'in "BSD"si BSD-3-Clause
  diye, Meeko'nun "LGPL"si LGPL-2.1 diye kesinleşti).
- **DÜZELTİLEN 1 — RCSB PDB:** tabloda "herkese açık veri, atıf yeterli"
  yazıyordu. Doğrusu: resmen **CC0 1.0 Universal** (wwPDB politikası,
  rcsb.org/pages/usage-policy'nin kendi cümlesi). Yani atıf hukuken
  **zorunlu bile değil** — RCSB istiyor, biz de veriyoruz. İyi yönde bir
  düzeltme.
- **DÜZELTİLEN 2, ÖNEMLİ — CMNPD'nin lisansı "BULUNAMADI" değilmiş.**
  18 Aralık'ta `cmnpd.org` taranmış, hiçbir şart bulunamamıştı. Sebebi
  **ölçüldü**: site JavaScript ile çiziliyor, düz indirmeyle sayfanın
  metni olarak yalnızca "CMNPD" kelimesi dönüyor. 23 Aralık'ta sayfa
  **gerçek bir tarayıcıda** açıldı ve çerez şeridinin içindeki bağlantı
  doğruca şartlara götürdü: `https://docs.cmnpd.org/terms-and-conditions`.
  **Ders:** "bulunamadı" ile "yok" aynı şey değil; arama yöntemi
  yetersizdi ve bu, beş gün boyunca "lisansı yok" diye kayıtlı kaldı.
- **CMNPD'nin şartı: CC BY-NC-SA 4.0.** Üç koşul: atıf zorunlu (BY),
  türetilen veri aynı lisansla verilmeli (SA) ve **TİCARİ KULLANIM
  YASAK** (NC). Kodun Apache 2.0 olması bunu değiştirmez.
  **Arat'ın kararı (23 Aralık 2026):** üç seçenekten **"dosyalar kalsın +
  açık not"** seçildi (öteki ikisi — `ornek_kutuphaneler/`'i silmek,
  CMNPD'den yanıt gelene kadar beklemek — seçilmedi). Yapıldı:
  - `ornek_kutuphaneler/KAYNAK.json` artık `lisans`, `lisans_kaynagi`,
    `lisans_dogrulandi`, `ticari_kullanim` ve `ayni_lisans` alanlarını
    taşıyor. Bu alanlar **üreteçten** (`src/ornek_kutuphane.py`) geliyor;
    diskteki dosyayı elle düzeltmek işe yaramaz, bir sonraki üretimde
    geri silinir — A48'de model kartlarında yaşanan tuzağın aynısı, bu
    yüzden bilerek üretece kondu ve test ikisinin aynı olduğunu
    karşılaştırıyor.
  - **Yayınlanan altı sayfanın hepsinin** altbilgisi değişti. Eskiden
    "Ligand kütüphanesi CMNPD'dendir; kendi kullanım koşullarına
    bakınız" diyordu — yani okuyucuya hiçbir şey söylemiyordu. Artık
    lisansı adıyla, bağlantısıyla, ticari yasağıyla ve atıf DOI'siyle
    yazıyor. Kapak sayfası `python src/kapak.py` ile yeniden üretildi
    (diff **tam olarak 13 satır**, yalnızca altbilgi). Beş hedefin
    `sonuc.html`'i aşama 7 yeniden koşturularak üretilemedi, çünkü
    `results/` ve `interim/` git dışı ve bu kopyada yok; bu yüzden yeni
    metin **üretecin şablonundan birebir çekilip** uygulandı ve her beş
    dosyanın da tam **565 bayt** büyüdüğü doğrulandı (yani hepsine aynı
    blok girdi). Test, sayfadaki metnin üreteçtekiyle birebir aynı
    olduğunu her koşumda denetliyor.
- **KAPANAN — "ham ChEMBL değerleri yeniden yayınlanıyor mu?"** Cevap:
  **hayır**, ölçüldü. Beş hedefin yayınlanan **190 kolonunda** (5 × 38)
  tek bir ham IC50/Ki/pChEMBL yok; molekül satırlarında hiçbir ChEMBL
  alanı yok. ChEMBL'den yayına çıkan iki şey var, ikisi de ham veri
  değil: künyedeki `egitim_verisi` (kaç molekülle eğitildiği — tek bir
  sayı, 4 215 ile 9 676 arası) ve referans ilacın ChEMBL **kimliği**
  (ör. `CHEMBL553` = erlotinib), yani bir ad, bir ölçüm değil.
- **KAPANAN — "SeaMDock":** bu ad projede **yok** ve kodda hiçbir izi
  **yok** (23 Aralık'ta bütün `.py`/`.md`/`.json`/`.html` dosyalarında
  arandı; yalnızca bu not defterinin kendi iki satırında geçiyor).
  Projede yalnızca Vina ve GNINA var, ikisinin de lisansı doğrulanmış
  durumda. Kullanılmayan bir aracın lisans yükümlülüğü olmaz, bu yüzden
  madde **yükümlülük açısından kapandı**. Arat başka bir aracı
  kastettiyse adını söylemesi yeter, o zaman incelenir.
- **AÇIK — CMNPD mektubu.** Lisans artık biliniyor ve koşulları yerine
  getiriliyor, ama CMNPD ekibine yine de yazılması iyi olur (özellikle
  `ornek_kutuphaneler/`'deki yeniden dağıtım için teyit). İletişim
  **doğrulandı** (docs.cmnpd.org/contact): Dr. Zhenming Liu
  (zmliu@bjmu.edu.cn), Mr. Chuanyu Lyu (cy.lyu@pku.edu.cn), Peking
  University Health Science Center. Mektubu Arat'ın kendi adresinden
  göndermesi gerekir.
- **AÇIK — iki ShareAlike koşulunun çakışması:** yeni madde **A51**'e
  taşındı, çünkü kod yazarak çözülecek bir şey değil.

- **Soru (Arat):** Pipeline Vina, GNINA, ChEMBL gibi dış araç ve verileri
  kullanıyor; telif sorunu yaşar mıyım?
- **Yapıldı (18 Aralık 2026):** `KAYNAKLAR_VE_LISANSLAR.md` yazıldı. Resmi
  sayfalardan DOĞRULANAN: Vina Apache 2.0; GNINA Apache 2.0 + GPL-2.0
  çift lisans; B3DB CC0-1.0. Projenin kendi notundan: ChEMBL CC BY-SA
  3.0. **Doğrulanmayan** (hafızadan): RDKit, Chemprop, Gradio, Open
  Babel, PLIP, Meeko, PDB.
- **Temel güvence:** araç ikilileri depoda değil, kurulumda indiriliyor;
  GPL araçlar ayrı program olarak çağrılıyor, koda gömülmüyor. Bu düzen
  bozulmamalı (zip'e/depoya ikili koymak yasak).
- ~~**AÇIK — CMNPD:** resmi sayfada lisans/kullanım şartı BULUNAMADI.~~
  **ÇÖZÜLDÜ 23 Aralık 2026:** şart vardı ve bulundu — CC BY-NC-SA 4.0
  (yukarı bak). "Bulunamadı" demek "yok" demek değilmiş.
- ~~**AÇIK — ChEMBL (CC BY-SA 3.0):** ham aktivite değerleri yeniden
  yayınlanıyor mu kontrol edilmeli;~~ **ÖLÇÜLDÜ 23 Aralık 2026:**
  yayınlanmıyor (190 kolon sayıldı, yukarı bak). Ama modelin
  **tahminlerinin** türetilmiş iş sayılıp sayılmayacağı ayrı bir soru →
  **A51**.
- ~~**AÇIK — doğrulanmayan lisanslar**~~ **KAPANDI 23 Aralık 2026:**
  yedisinin de lisansı kendi deposundan okundu; PDB yanlış çıktı ve
  düzeltildi (yukarı bak).
- ~~**AÇIK — "SeaMDock"**~~ **KAPANDI 23 Aralık 2026:** projede yok,
  kodda izi yok, dolayısıyla lisans yükümlülüğü de yok (yukarı bak).

### A36. Colab seçeneği: web sitesindeki gibi arayüz, ayrı bir sitede — YÜKSEK (Arat'ın isteği, 18 Aralık akşam)
- **İstek (Arat):** Google Colab seçeneği kullanılınca kullanıcı, web
  sitesindeki gibi bir **arayüze**, **ayrı bir sitede** yönlendirilsin ve
  Colab üzerinden **o arayüzde** çalışsın — "eskiden olduğu gibi".
- **Şu anki durum (kodda görüldü):** `ARAYUZ_BASLAT.py` zaten bir Colab
  hücresi; kurulumu yapıp Gradio arayüzünü `share=True` ile açıyor ve
  `https://....gradio.live` bağlantısı basıyor (şifre korumalı, ~72 saat).
  Kullanıcı o bağlantıdan arayüzü kullanıyor. Hücre çalışır durumda
  kalmalı, yoksa bağlantı kapanır.
- **Eksik olan:** (1) siteden Colab'a tek tıkla geçiş (onkosilico.me'de
  "Colab'da aç" düğmesi, hazır bir notebook'u doğrudan açar); (2) kullanıcı
  Colab'da kodu/komutu görmeden doğrudan arayüze ulaşır; (3) arayüz
  A33'teki sade tek ana sayfa olur, siteyle aynı görünür (A18).
- **Anlayış (Arat teyit etsin):** "ayrı bir site" = Colab'ın verdiği
  gradio.live bağlantısı (onkosilico.me'den ayrı adres). İstenen şey
  başka bir şeyse (ör. kendi alan adında ayrı bir sayfa) belirtilmeli.
- **Riskler:** gradio.live bağlantısını bulan herkes arayüzü kullanabilir
  (şifre var, ama paylaşılırsa açılır); Colab oturumu kendiliğinden
  kapanır; ücretsiz Colab'da GPU garantisi yok (GNINA zaten atlanıyor,
  A29); kod bu yolda kullanıcıya görünür olur (A34).
- **Bağlantılı:** A33 (tek ana sayfa), A32 (sunucu; Colab ikinci yol),
  A29 (ilk kurulum indirme boyutu), A30 (eksik kütüphane).

---

### A38. COLAB DENEYİMİ: TEK TIK, KOD YAPIŞTIRMA YOK — YÜKSEK (Arat'ın isteği, 20 Aralık 2026)

**Neden:** Kullanıcıların çoğu Colab seçeneğini kullanacak; kendi
bilgisayarında çalıştırmanın sınırları belli. Bugün Colab kullanımı
karışık: kullanıcı arayüze ulaşmadan önce anlamadığı şeyler yapıyor.

**Bugünkü sorunlar (19-20 Aralık'ta dosyalara bakılarak çıkarıldı):**
- Üç ayrı başlangıç dosyası (`ARAYUZ_BASLAT.py`, `KUR_VE_CALISTIR.py`,
  `COLAB_BASLAT.py`) ve "hangisini seçeyim" tablosu. Normal kullanıcı için
  cevap hep aynı, yani soru gereksiz (A9 ile aynı kök).
- 262 satırlık kodu bir hücreye yapıştırmak gerekiyor.
- Google Drive izin penceresi (`drive.mount`, ARAYUZ_BASLAT.py ~107) ve dosya
  yükleme penceresi (`files.upload`, ~132); neden istendiği ekranda yazmıyor.
- "Önce çalışma zamanını T4 GPU yap, sonra çalıştır" sırası yalnızca metin;
  yanlış sırada paketler siliniyor.
- İki defter var (`OnkoSilico_Colab.ipynb` 26 hücre, `KENDI_MOLEKULUNU_DENE.ipynb`
  16 hücre); yeni kullanıcı hangisinden başlayacağını bilemiyor.

**Arat'ın kararı (20 Aralık):** aşağıdaki öneriler olduğu gibi kabul edildi.

**DURUM (19 Aralık 2026 oturumu):** 1-9 maddeleri YAPILDI; 10 ve 11
(Colab'da GNINA ve Vina süresinin ÖLÇÜLMESİ) Arat'ın kendi Colab'ında bir
koşum gerektiriyor, bu ortamdan yapılamaz. Ayrıntı: `DEVAM.md` §2.27.
Yapılanlar kısaca: tek `BASLAT.py`; tek hücrelik `notebooks/BASLA.ipynb`;
zip yükleme tamamen kalktı (kod GitHub'dan iniyor); Drive varsayılan olarak
hiç sorulmuyor; GPU kendisi bulunuyor ve yoksa iki seçenek açıkça yazılıyor
(ölçülmemiş süre tahmin EDİLMİYOR); uzun iki defter "ileri düzey" diye
ayrıldı; hata mesajları "ne oldu / ne yapmalısın" biçiminde; sonuçları
indirme ve kaldığı yerden devam etme `src/devam_paketi.py` ile eklendi.

**Yapılacaklar:**
1. Siteden tek bir "Colab'da Aç" düğmesi; düğme hazır bir defteri açar.
   Yapıştırılacak kod kalmaz.
2. Defterde TEK bir "▶ Başlat" hücresi. Kodu Colab'ın form özelliğiyle
   gizli kalır; kod GitHub'dan kendisi iner.
3. Hücre bitince tek bir "Arayüzü açmak için tıkla" bağlantısı çıkar.
   Hedef seçimi bugünkü ARAYÜZDE kalır (A33 ile uyumlu), defterde değil.
4. GPU kontrolü (Arat'ın eklemesi, 20 Aralık): hücre GPU'yu kendisi bulur ve
   hangisinin verildiğini yazar (T4 ya da başka). Seçili değilse "önce şunu
   yap" der, sessizce yavaş çalışmaz. GPU YOKSA ya da verilmediyse kullanıcıya
   açıkça söyler: "GPU yok; aşama 5 (GNINA) şu kadar yavaş olacak, ya da
   atlayabilirsin" (iki seçenek, karar kullanıcının). Süre SAYISI ancak
   GPU'suz GNINA ölçüldükten sonra yazılır; ölçülmeden tahmin yazılmaz.
   Metinde "T4" yerine "GPU" denir; T4 adı kullanıcıya bir şey ifade etmiyor.
5. Drive İSTEĞE BAĞLI: varsayılan sorulmaz; kalıcılık isteyen "sonuçlarımı
   kaydet" kutusunu işaretler. Bedeli açıkça yazılmalı: oturum düşerse
   uzun bir tarama baştan başlar.
6. Üç başlangıç dosyası tek dosyada birleşir (A9 kapanır); "hangisini
   seçeyim" bloğu ve onu zorunlu kılan test (üç dosyada aynı olması)
   birlikte kalkar.
7. Uzun aşama-aşama defter (`OnkoSilico_Colab.ipynb`) "ileri düzey" diye
   ayrılır; ana yola yalnızca yeni basit defter konur.
8. Hata mesajları: Python hata dökümü yerine "şunu yap" cümlesi.
9. **Drive'sız kullanımda veri kaybı çaresi: İNDİR ve KALDIĞI YERDEN DEVAM ET**
   (Arat'ın isteği, 20 Aralık). İki parça:
   a. **İş bitince indirme:** sonuçlar tek bir zip olarak "İndir" düğmesiyle
      verilir (arayüzde ve defterde). Oturum kapanınca silineceği düğmenin
      yanında açıkça yazar.
   b. **Yarım kalan işi sürdürme:** kullanıcı herhangi bir aşamada o ana kadarki
      ara verileri (aşama çıktıları) zip olarak indirebilir; sonra yeni bir
      oturumda o zip'i yükleyip ARAYÜZDEN "kaldığım aşamadan devam et" der.
      Bugün `run_all.py --from <aşama>` zaten var (Drive kalıcılığına dayanıyor);
      burada aynı mantık Drive yerine yüklenen zip ile çalışır.
   **Dikkat edilecekler (kod yazılırken):**
   - Zip yalnızca devam için GEREKEN ara dosyaları taşımalı; GNINA gibi
     gigabaytlık ikili dosyalar (`bin/`) ve molekül kütüphanesi konmamalı,
     yoksa zip indirilemeyecek kadar şişer. Boyut ölçülüp kullanıcıya yazılmalı.
   - Yüklenen zip'e GÜVENİLMEZ: yol geçişi (`../`), aşırı büyük içerik ve
     beklenmeyen dosya türü reddedilmeli; yalnızca bilinen aşama dosyaları
     açılmalı (A27'deki yükleme güvenliğiyle aynı özen).
   - Devam ederken kaldığı aşamanın girdileri eksikse sessizce başlamamalı;
     "şu dosyalar zip'te yok, şu aşamadan başlayabilirsin" demeli.
   - Zip'in hangi sürümle üretildiği ve hangi hedefe ait olduğu içinde
     yazılı olmalı (hedef/ayar uyuşmazlığı sessizce yanlış sonuç vermesin).
   - Kısmi sonuçlar da indirilebilmeli, "tamamlandı" demeden.
10. **Colab'da GNINA (aşama 5) gerçek denemesi** (Arat onayladı, 20 Aralık).
    Bugüne kadar GNINA hiç koşmadı (A6; o kayıt GPU'suz yerel makine içindi),
    Colab'da denendiğine dair kayıt yok. A38 yapılırken küçük bir molekül
    listesiyle aşama 5 Colab'da koşturulup şunlar ÖLÇÜLÜR: 1,9 GB indirme
    süresi, aşama süresi, hata var mı, sonuçlar makul mü. İyi çıkarsa A6
    kapanır; çıkmazsa sitedeki "ikinci puanlama yok" notu aynen kalır.
11. **Colab'da aşama 4 (Vina) süresi de ölçülür** (Arat onayladı, 20 Aralık).
    Vina işlemcide koşar, GPU hızlandırmaz. Colab'ın CPU ve T4 çalışma
    zamanlarında 2 çekirdek ve ~12 GB bellek verildiği bildirilmiş (ücretli
    katmandaki ölçüme dayanan harici bir kaynaktan; ücretsiz katman için ayrıca
    DOĞRULANMADI). Yerelde ligand başına ~88 s ölçülmüştü. Colab'da ligand
    başına süre ölçülmeden "tahmini süre" kutusuna Colab için sayı yazılmaz;
    ölçülen çekirdek sayısı ve süre kutuya gerçek değer olarak girer.
    Not: ücretsiz katmanda GPU türü ve çekirdek sayısı zamanla değişir ve
    Google bunları yayımlamıyor; kutudaki süre her zaman "bu oturumda ölçülen
    çekirdek sayısına göre" diye yazılmalı.
12. **Colab oturumu iş bitmeden kapanıyor (Arat'ın gözlemi, 20 Aralık).**
    Arat Colab'ın, GPU kullanılmadığını düşünüp oturumu kapattığını gözlemledi.
    Colab SSS'si (research.google.com/colaboratory/faq.html) şunları söylüyor:
    boşta kalan çalışma zamanları zaman aşımına uğrar, süreler yayımlanmaz,
    ücretsiz not defteri en fazla 12 saat çalışır, GPU çalışma zamanında kod
    koşması GPU'nun kullanıldığı anlamına gelmez ve GPU kullanılmıyorsa standart
    çalışma zamanına geçilmesi önerilir. SSS ayrıca, not defteri arayüzünü
    atlayıp ağırlıklı olarak web arayüzünden kullanmayı, ücretsiz çalışma
    zamanlarında "uyarı yapılmadan sonlandırılabilecek" etkinlikler arasında
    sayar. Bu, projenin Gradio/gradio.live tasarımını doğrudan ilgilendirir.
    KESİN SEBEP BİLİNMİYOR (Google ölçütleri yayımlamıyor); GPU'nun boşta
    olması varsayım, doğrulanmadı. Aşama 4 (Vina) zaten yalnızca işlemci
    kullanıyor, yani GPU o sırada gerçekten boşta.
    **Yapılacaklar:**
    a. İşi sonlandırmaya DAYANIKLI yap: her aşamanın yanında her ligand bitince
       (en az her N ligandta) ara sonuç yazılsın; kapanma olursa kayıp bir
       aşama değil birkaç ligand olsun. (Bugün devam noktası aşama düzeyinde.)
    b. Kullanıcıya düzenli "İNDİR" hatırlatması ve kısmi sonuç indirme
       (9. maddeyle aynı mekanizma); oturum kapanınca ne kaybolacağı açık yazılır.
    c. Sadece GPU gereken aşamayı (5) GPU'lu çalışma zamanında, geri kalanı
       standart çalışma zamanında koşturma seçeneği düşünülsün: kullanıcıya
       "şu aşamadan sonra çalışma zamanını GPU'ya çevir" diyen bir adım
       (aşama 5 ayrı bir başlatma olur; 9. maddedeki zip ile devam burada işe yarar).
    d. Web arayüzü yerine ya da yanında, not defteri içinden çalıştırma yolu
       (SSS'in sayfa-arayüzü riskine karşı yedek).
    e. YAPILMAYACAK: oturumu "canlı tutmak" için sahte etkinlik/otomatik
       tıklama hileleri. Google bunun için bir yöntem vermiyor ve ücretsiz
       katmanın kısıtlarını aşmaya çalışmak oturumun sonlandırılmasına yol açabilir.

    **YAPILDI (20 Aralık 2026)** — ayrıntı DEVAM.md 2.30.
    a. `src/kismi_kayit.py` eklendi: damgalı ara kayıt günlüğü + atomik
       kısmi tablo. Aşama 4 her 10 ligandta (`config.KISMI_YAZ_HER`) ara
       tablo yazıyor; aşama 5 GNINA'yı parça parça
       (`config.GNINA_PARCA`=25) kaydediyor ve yeniden başlatıldığında
       damgası tutan parçaları HİÇ koşturmuyor; PLIP profilleri de ligand
       ligand kaydediliyor. Damgaya reseptör/poz özeti, parça boyutu, CNN
       kipi/modeli, tohum ve GPU kullanımı giriyor: ayar değişirse kayıt yok
       sayılıyor (eski kayıtla yeni ayarı karıştırmak sessiz yanlış sonuç
       verirdi). Yazma atomik; günlük anahtarı beyaz listeden geçiyor.
    b. Arayüzde koşu sürerken "şimdi indir" kutusu (20 dakikadan sonra
       kırmızı) ve hemen altında devam paketi düğmesi; defterden
       koşturanlar için 15 dakikada bir aynı hatırlatma hücre çıktısına.
       Drive kipinde hatırlatma yok, "dosyaların yerinde kalır" yazıyor.
    c. `BASLAT.py: calisma_zamani_metni()` — standart çalışma zamanında
       1-4, devam paketini indir, GPU'ya geç, 5-7. Koşum bitince ekranda.
    d. `notebooks/DEFTERDEN_KOSTUR.ipynb` — web arayüzü açmadan, hücre
       içinde koşturma yolu (SSS'teki "ağırlıklı olarak web arayüzü"
       riskine karşı yedek).
    e. Hile EKLENMEDİ; eklenmediğini ölçen bir denetim var
       (`tests/test_kismi_kayit.py`, 12. bölüm).
    AÇIK KALAN: bu değişiklik Colab'da DENENMEDİ (bu ortamdan erişilemiyor);
    doğrulama Arat'ta.

**Sınır (yazılı kalsın):** Colab'a bu ortamdan erişilemiyor. Değişiklik
yalnızca sözdizimi ve testlerle doğrulanabilir; gerçek doğrulama Arat'ın
kendi Colab'ında olur. A9'da yazıldığı gibi birleşme Colab'da denenmeden
kapatılmamalı. Not: `--smoke`/hızlı mod ile gerçek GPU koşumu ayrı ölçülür.

### A40. COLAB'DA KALARAK KESİNTİYE DAYANIKLILIK — YÜKSEK (Arat'ın kararı, 20 Aralık 2026)

**Karar:** Platform değişmeyecek, Colab'da kalınacak. Kaggle önerildi
(arka planda "Save & Run All" modu var, haftalık ~30 GPU saati) ama
Arat kullanıcı dostu bulmadığı için ELENDİ. GitHub Actions (yalnız CPU,
çıktılar herkese açık depoda herkese açık olur, kullanım şartları
BAKILMADI) ve Lightning AI (ücretsiz katman bilgileri kaynaklar arasında
çelişiyor) şimdilik kullanılmıyor. Sorun: Colab oturumu iş bitmeden
kapanıyor (A38 madde 12'nin devamı).

**Colab'ın kendi SSS'sinden bilinenler** (research.google.com/colaboratory/faq.html,
20 Aralık'ta okundu): boşta kalan oturum kapanır, süreler yayımlanmaz;
ücretsiz not defteri en fazla 12 saat; GPU çalışma zamanında kod koşması GPU'nun
kullanıldığı anlamına gelmez, GPU kullanılmıyorsa standart çalışma zamanı önerilir;
arka planda yürütme yalnızca üst planlarda; web arayüzünden yoğun kullanım
ücretsiz çalışma zamanlarında uyarısız sonlandırılabilecekler arasında sayılır.

**Yapılacaklar (Colab içinde kalan çözümler):**
1. **Oturumu kısalt: ağır işi kullanıcının oturumundan çıkar.** Kütüphanenin
   hedef başına Vina sonuçları herkes için AYNI (paylaşılan önbellek,
   `src/onbellek.py`). Bunlar proje tarafında bir kez hesaplanıp hazır
   dağıtılırsa kullanıcının Colab'ı yalnızca kendi molekülleri ve gerekirse
   aşama 5 için çalışır; dakikalar sürer, kapanma riski küçülür.
   Önce ölçülmeli: kütüphane kaç molekül, hedef başına toplam Vina süresi ne.
2. **CPU aşamalarını standart çalışma zamanında koştur, GPU'yu yalnız aşama 5'te
   aç.** SSS'nin önerisiyle uyumlu: GPU boşta tutulmaz. Çalışma zamanı
   değiştirmek oturumu sıfırlar, bu yüzden iki kısa oturum olur ve aralarında
   `src/devam_paketi.py` ile devir yapılır. Kullanıcıya "şimdi çalışma zamanını
   GPU'ya çevir" adımı açıkça yazılır. Aşama 5 hiç gerekmiyorsa (A20/A6 ile
   uyumlu: isteğe bağlı) GPU hiç açılmaz.
3. **İşi küçük parçalara böl, her parçadan sonra kaydet** (A38/12-a ile aynı).
   Her parça birkaç dakika sürer; kapanırsa yalnızca o parça tekrarlanır.
4. **Kapanmadan önce sonucun elde kalması:** sonuçlar her parçadan sonra
   arayüzde İNDİRİLEBİLİR durumda olsun; kullanıcıya düzenli, görünür "şu ana
   kadarki sonucu indir" düğmesi. Yeni oturumda devam paketi yüklenince iş
   kaldığı yerden sürer (9. madde).
5. **İş boyutuna üst sınır ve süre uyarısı:** başlatmadan önce "bu iş bu
   oturumda ~X dakika sürer" (ÖLÇÜLMÜŞ değerle, A38/11) ve bir üst sınır;
   oturumun yetişemeyeceği iş baştan reddedilir ya da bölünmüş olarak sunulur.
6. **Kullanıcıya dürüst kullanım notu (hile değil):** ücretsiz Colab garanti
   vermez; sekmeyi açık tut, bilgisayarın uyumasın. Ücretli plan (Colab Pro)
   seçenek olarak yazılır, zorunlu değildir.
7. **Yapılmayacak:** sahte etkinlik/oturumu canlı tutma hileleri (SSS yöntem
   vermiyor, kısıtları aşma girişimi oturumun sonlanmasına yol açabilir).
8. **KULLANICI EN AZ İŞ YAPSIN: üç katmanlı otomatik kaydetme** (Arat onayladı,
   20 Aralık: "3 ünü de yapalım"). Kod kendisi kaydeder; kullanıcının elle
   yapacağı tek şey Google'ın izin penceresi ve (aşama 5'e gelirse) çalışma
   zamanını GPU'ya çevirmek.
   a. **Drive'a kendiliğinden kaydet (ana yol):** başta TEK düğme ("Sonuçlarımı
      Drive'ıma kendiliğinden kaydet"), Google izni bir kez. Her parçadan sonra
      yazılır; yeni oturumda defter klasörü kendisi bulup "kaldığın yerden devam
      edilsin mi?" diye sorar. (Yeni oturumda iznin yeniden istenip istenmediği
      DOĞRULANMADI.)
   b. **Tarayıcıdan kendiliğinden indirme (yedek):** kod her parçadan sonra
      indirmeyi tetikler. Sekme açık olmalı; tarayıcı "birden fazla indirme"
      izni isteyebilir; DENENMEDİ, güvenilir sayılmaz.
   c. **Proje sunucusunda saklama + kısa "devam kodu" (kullanıcıdan hiç izin
      istemez):** defter her parçayı küçük bir alıcıya gönderir; oturum kapanırsa
      yeni defterde kod ya da bağlantıyla iş sürer.
   **Sunucu araştırması (20 Aralık, resmi fiyat/limit sayfaları; hiçbiri
   denenmedi):** İhtiyaç küçük: yalnızca parça dosyalarını alıp saklayan,
   hesaplama yapmayan bir alıcı.
   - **Önerilen: Cloudflare Worker + R2.** R2 ücretsiz: ayda 10 GB-ay depolama,
     1 milyon yazma, 10 milyon okuma işlemi, internete çıkış ücretsiz. Worker
     ücretsiz: günde 100.000 istek, istek başına 10 ms işlemci süresi (yalnızca
     aktarma için yeter). Workers KV ücretsizde günde yalnız 1000 yazma → KV
     YAZMA için kullanılmaz, R2 kullanılır. Not: yükleme sıklığı günlük
     100.000 isteği aşmayacak biçimde PARÇA başına (ligand başına değil) olmalı.
     DOĞRULANMAMIŞ: R2 için kart istenip istenmediği ve ücretsiz sınır aşılırsa
     faturalama/engelleme davranışı; ücretsiz planda istek gövdesi boyutu;
     R2'de otomatik silme (yaşam döngüsü) kuralı. Hesap Arat'ın olur.
   - Supabase ücretsiz: 1 GB dosya depolama, dosya başına 50 MB, bir hafta
     etkinlik olmazsa proje DURAKLATILIR (devam kodu bir hafta sonra
     çalışmazsa kullanıcı hata görür) → önerilmez.
   - Oracle Always Free sanal makine: haziran 2026'da Ampere A1 limiti 4 çekirdek
     24 GB'dan 2 çekirdek 12 GB'a indirildi (haberi, resmî duyuru yok),
     boştaki makineler geri alınabilir (7 günde %20'nin altı işlemci kullanımı),
     ayrıca bir sunucuyu kendimiz işletmek gerekir → önerilmez.
   - Neon (Postgres) ücretsiz: 1 GB; dosya saklamak için uygun değil.
   **Sunucu tasarım kuralları (yazılmadan önce kararlaştırılacak):**
   - Hesap açma yok; kullanıcı yalnızca uzun, tahmin edilemez rastgele bir
     "devam kodu" alır (anahtar odur).
   - Saklama süresi kısa ve kullanıcıya YAZILI (öneri: 7 gün, sonra otomatik
     silinir); kullanıcı isterse kendi kodunu silebilir.
   - Kullanıcıya açıkça söylenir: "moleküllerin ve ara sonuçların bu süre boyunca
     projenin sunucusunda durur". Gizlilik metni olmadan açılmaz.
   - Kötüye kullanıma karşı: parça başına ve koşum başına boyut sınırı,
     kod/IP başına istek sınırı, yalnızca bilinen dosya biçimi kabul edilir
     (yüklenen içeriğe GÜVENİLMEZ, A27'deki özen).
   - Sunucu çökerse ya da sınır dolarsa Colab sessizce takılmaz: Drive ve
     indirme yedeğine düşer ve kullanıcıya söyler.
   - ÖNCE ölçülecek: devam paketinin gerçek boyutu (ne kadar sunucu alanı
     gerekir) ve bir koşumda kaç parça yüklenir.

**Sınır:** hiçbiri ücretsiz Colab'ın kapanmayacağını GARANTİ etmez; amaç kapanmanın
kaybını dakikalara indirmek. Gerçek doğrulama Arat'ın Colab'ında: oturumu bilerek
kapatıp devam etmenin çalıştığı denenmeden madde kapanmaz.

**DURUM (20 Aralık 2026, bu oturumda yapılanlar):**

- **1. madde — ÖLÇÜLDÜ, AMA A35'E TAKILI.** Hazır dağıtılacak Vina
  sonuçlarının boyutu ölçüldü: ligand başına ~9.5 KB poz (EGFR'de 24 poz
  = 229 KB), hedef başına ~2700-3400 ligand → **~26-32 MB/hedef, altı
  hedef ~200 MB**. Hesap maliyeti ölçülen 87.5 s/ligand ve 4 paralel işle
  **hedef başına ~16-21 saat**, altı hedef **4-5 gün** (tek seferlik).
  Yer sorunu yok, hesap da katlanılabilir. **ENGEL:** bu dosyalar
  CMNPD'den türüyor; CMNPD'nin lisansı bulunamadı (A35). Kendi
  sunucumuzdan yayımlamak yeniden dağıtım olur. **A35 çözülmeden
  BAŞLANMAZ.** (Artık "önce ölçülmeli" değil, "engeli belli".)
- **2, 3, 4. maddeler — YAPILDI** (A38/12 ile birlikte, commit `defea6f`):
  GPU'yu yalnız aşama 5'te açma yolu, parça parça kaydetme, her parçadan
  sonra indirilebilir ara sonuç ve görünür "şimdi indir" düğmesi.
- **5. madde — YAPILDI (bu oturum).** Süre tahmini artık `config`'teki
  sabitten değil, **bu makinede ölçülen** değerden geliyor
  (`src/hiz_kaydi.py`). Ekran üç hali ayırıyor: bu makinede ölçüldü /
  başka makinede ölçüldü (uyarıyla) / hiç ölçülmedi (sayı verilmiyor).
  Üst sınır zaten vardı (`MAX_LIGAND_PER_KOSUM`: fazlası reddedilmiyor,
  sıraya alınıp bölünüyor) ve aşama 4 üç saati aşan tahminde uyarıyor.
  Ayrıntı: `DEVAM.md` §2.31.
- **6. madde — YAPILDI (bu oturum).** Dürüst kullanım notu arayüzdeki
  "başlamadan önce" kutusunda ve `notebooks/BASLA.ipynb`'de; yalnızca
  geçici Colab oturumunda görünür.
- **7. madde — KORUNUYOR.** Hile yok; `tests/test_hiz_kaydi.py` ve
  `tests/test_kismi_kayit.py` kaynakları tarayıp bunu ölçüyor.
- **8-a (Drive) — ZATEN VARDI**, ama bu oturumda bir kusur düzeltildi:
  Arat'ın 20 Aralık'ta Colab'dan kaydettiği defterde (commit `091053e`)
  `sonuclarimi_kaydet` varsayılanı **True** olmuştu ve o koşunun bütün
  çıktıları deftere gömülmüştü. Defterin kendi metni "varsayılan olarak
  Drive'a hiç bağlanılmaz" diyor; sonraki her kullanıcı metinle çelişen
  bir varsayılanla ve hemen bir izin penceresiyle karşılaşacaktı. İkisi
  de geri alındı. **Colab'ın "kaydet" düğmesi bunu her seferinde yapar;
  Colab'dan kaydedildikten sonra bu iki şey denetlenmeli.**
- **8-b (tarayıcıdan kendiliğinden indirme) — YAPILDI (20 Aralık, ikinci
  oturum).** 8-c ertelenince bu katman Drive'a bağlanmayan kullanıcının
  tek otomatik yedeği kaldı, o yüzden yapıldı. **Önce ölçüldü ve ölçüm
  tasarımı değiştirdi:** 12 ligandlık bir koşumda devam paketi **4,7 MB**
  zip (159 dosya, 21,2 MB açılmış), aynı veriden yalnız tabloları alan
  yeni `ara` paketi **89 KB**. Devam paketi ligand başına ~0,4 MB, yani
  200 ligandta ~80 MB; onu on dakikada bir `gradio.live` tünelinden
  indirtmek yavaş ve anlamsız olurdu. Tablolar ise ligand başına ~245
  bayt (200 ligandta ~50 KB). Bu yüzden **kendiliğinden inen şey küçük
  `ara` paketi**; devam paketi elle kalıyor. Varsayılan KAPALI. Aynı
  içerik iki kez inmiyor (içerik özeti), en sık 10 dakikada bir, ayrı ve
  yavaş (60 s) bir zamanlayıcı. Sınırlar kutunun altında yazılı: sekme
  açık kalmalı, tarayıcı "birden fazla indirme" izni sorabilir ve izin
  verilmezse sessizce hiçbir şey inmez. Tarayıcıda doğrulandı.
  **ÖLÇÜLMEYEN:** o izin penceresinin gerçek Colab/Chrome kurulumunda
  nasıl davrandığı. Ayrıntı: `DEVAM.md` §2.32.
- **8-c (proje sunucusu) — YAPILDI (24 Aralık 2026, A57 madde 5).**
  Cloudflare hesabı A43'le açıldı ve sunucu 24 Aralık'ta dağıtıldı (A58);
  engel kalkınca bu katman yazıldı. İşçi her aşamadan sonra **şifreli** bir
  devam paketi bırakıyor (`PUT /v1/is/KOD/ara`), aynı eşleştirme dizesiyle
  açılan yeni bir Colab onu indirip kaldığı aşamadan sürüyor. **Ayrı bir
  "devam kodu" üretilmedi:** bu yolda o kod zaten elde, eşleştirme
  dizesinin kendisi. Boyut ölçülerek küçültüldü (9–11 MB → 3,4–3,8 MB;
  aşama 5'in yeniden üretebildiği `plip/` ve `complexes/` dışarıda).
  Gizlilik metni hem sayfaya hem deftere yazıldı. Ayrıntı: A57 maddesinin
  "(5) NE YAPILDI" bölümü ve `DEVAM.md` §2.52.
  **DAĞITILDI (24 Aralık 2026).** Şema 003 canlı D1'e uygulandı, Worker
  dağıtıldı (sürüm `655db08e`). Canlı sunucuda uçtan uca ölçüldü: iş
  açıldı, 64 baytlık `ara` paketi yazıldı, künye `ara_boyut: 64` döndü,
  paket birebir geri indi, sayfanın belirteci 403 aldı, iş silindi, sonra
  404 geldi. İki tuzak: komutlar `sunucu/` klasöründe koşmalı (depo
  kökünde `wrangler` alakasız yeni bir Worker kurmayı öneriyor) ve `npx`
  bu bilgisayarın PowerShell'inde engelli, Git Bash'ten koşuldu.
  Ayrıntı: `DEVAM.md` §2.52 sonu.

**AÇIK KALAN:** 1 (A35'e bağlı) ve **Arat'ın Colab'da yarıda kesip devam
etme denemesi** — maddenin kendi kuralı bunu şart koşuyor, bu yüzden A40
kapanmadı. 2-7 ve 8-a/8-b/8-c yapıldı.

### A41. CLOUDFLARE'İN BAŞKA SORUNLARA DA ÇÖZÜM OLUP OLMAYACAĞI — ORTA (Arat'ın isteği, 20 Aralık 2026)

**Bağlam:** A40/8'deki devam kodu alıcısı için seçilen Cloudflare (Worker + R2)
başka açık işlere de yarayabilir mi? 20 Aralık'ta resmî limit sayfalarından
araştırıldı; HİÇBİRİ denenmedi. Ücretsiz katman değerleri (ölçülmeden değişebilir):
Worker günde 100.000 istek, istek başına 10 ms işlemci, istek gövdesi en fazla
100 MB; R2 ayda 10 GB depolama, 1 milyon yazma, 10 milyon okuma, internete
çıkış ücretsiz, nesne boyutu pratikte sınırsız (tek yüklemede ~5 GiB);
D1 (SQL) 5 GB, günde 5 milyon satır okuma, 100.000 satır yazma; Queues günde
10.000 işlem, en fazla 24 saat saklama; Durable Objects ücretsizde günde
1000 yazma. Ücretsiz sınır dolunca işlemler hata verir.

**İŞE YARAR (önem sırasıyla):**
1. **Devam kodu alıcısı** (A40/8). Karar verildi.
2. **İsteğe bağlı, anonim ÖLÇÜM toplama (aynı Worker).** Colab'da bilmediğimiz
   sayılar var (A38/10-11: aşama 4 ligand başına süre, çekirdek sayısı, hangi
   aşamada kapandığı, GPU verildi mi). Kullanıcı onaylarsa defter yalnızca
   süre/aşama/donanım gibi sayıları gönderir. MOLEKÜL VE SONUÇ GÖNDERİLMEZ.
   Kapalı varsayılan; ne gönderildiği ekranda yazılı. (Mevcut "hata bildirimi,
   varsayılan kapalı" mekanizmasıyla birleşebilir; hedefi nereye gittiği
   kontrol edilmedi.)
3. **Kalıcı oturum adresi (A36).** Colab her seferinde yeni gradio.live
   bağlantısı veriyor. Oturum kendi bağlantısını Worker'a bildirir;
   `onkosilico.me/oturum/<kod>` her zaman güncel bağlantıya yönlendirir.
   Dikkat: bağlantı şifresiz (A37) ve bağlantıyı bilen oturumu kullanabilir;
   Worker'da saklanan bağlantı da gizli sayılmalı (kısa ömür, tahmin edilemez kod).
4. **Büyük dosyaların dağıtımı (R2).** GNINA ~1,9 GB (A29), önceden hesaplanmış
   Vina sonuçları (A40/1), molekül kütüphanesi (A30). R2'de çıkış ücretsiz.
   ÖN KOŞULLAR: (a) üretimde `r2.dev` adresi önerilmez (hız sınırı); kendi alan
   adı gerekir ve alan adı Cloudflare'da yönetilmeli. onkosilico.me şu an GitHub
   Pages'e bağlı; DNS taşınırsa mevcut site kayıtları KORUNMALI, yoksa site
   düşer. (b) Ücretsiz planda 512 MB üstü dosyalar önbelleğe alınmaz.
   (c) **LİSANS ENGELİ (A35):** GNINA'yı kendi sunucumuzdan dağıtmak, bugüne
   kadar yapmadığımız "yeniden dağıtım" olur (GNINA Apache-2.0 + GPL-2.0;
   GPL kaynak kodu sunma yükümlülüğü getirebilir). CMNPD'den türeyen herhangi
   bir veri CMNPD şartları bulunana kadar KESİNLİKLE herkese açık konmaz.
   ChEMBL türevi veri CC BY-SA (atıf + aynı lisans) gerektirir. Bu yüzden 4.
   madde A35 çözülmeden BAŞLANMAZ.
5. **A32 için iş kuyruğu (Arat'ın bilgisayarına iş taşıma).** Site formu → Worker
   → D1'de iş tablosu; Arat'ın bilgisayarı Worker'ı KENDİSİ yoklar (dışarıya
   bağlanır, port açılmaz, Tunnel gerekmez); sonuçlar R2'ye yazılır. Basit ve
   ücretsiz sınırlar içinde (10 sn'de bir yoklama ≈ günde 8.640 istek).
   Bu, A32'nin ASIL riskini (yabancı girdinin kişisel bilgisayarda işlenmesi,
   izolasyon) ÇÖZMEZ; o ayrı tasarlanmadan başlanmaz.

**İŞE YARAMAZ (yanlış beklenti olmasın):**
- **Hesaplama.** Worker 10 ms işlemci, GPU yok. Cloudflare Containers ücretsiz
  katmanı 375 vCPU-dakika/ay: ligand başına ~88 s ile ayda yaklaşık 250
  ligand eder; işe yaramaz. GNINA/GPU sorunu (A6) çözülmez.
- **Kod koruması (A34).** Kod kullanıcının Colab'ında koşar; Cloudflare onu
  gizleyemez. Yalnızca veri/model dosyalarının erişimini kontrol edebilir.
- **Colab'ın kapanması.** Colab'ı canlı tutmaz; yalnızca kaybı azaltır (A40).

**Önerilen sıra:** 1 → 2 → 3 (aynı Worker, küçük iş) ; sonra A35 (lisans) çözülünce 4 ;
5 en son, güvenlik tasarımıyla birlikte.

**DURUM (20 Aralık 2026):** Beş maddenin hiçbiri koda dökülemedi ve bu bir
tercih değil, engel: **1, 2 ve 3 Cloudflare hesabı olmadan denenemez**
(yazılabilir ama bir kez bile koşturulamayan, dolayısıyla doğrulanmamış kod
bu projede kural gereği teslim edilmiyor), **4 A35'e bağlı** (CMNPD lisansı
bulunamadı; A40/1'in ölçümü de aynı duvara çarptı), **5 ise A32'nin güvenlik
tasarımına bağlı**. Sırada bekleyen şey kod değil, aşağıdaki "ARAT'IN
ADIMLARI" listesi. 2. madde (anonim ölçüm toplama) için iyi haber: aşama 4
ve 5'in süresi artık **yerel olarak** ölçülüyor (`src/hiz_kaydi.py`,
`DEVAM.md` §2.31), yani Worker yazılınca gönderilecek sayılar hazır olacak —
ve gönderilmezse bile Arat kendi koşusunda görebiliyor.
**Arat'ın yapması gerekenler (ben yapamam):** Cloudflare hesabı açmak, kart
istenip istenmediğine ve ücretsiz sınır dolunca davranışa bakmak, alan adı
taşıma kararı, gizlilik metni sorumluluğu.

**ARAT'IN ADIMLARI (20 Aralık; başka oturum bunları bilerek başlasın):**
Bulgu (20 Aralık'ta bakıldı): R2'yi açarken büyük olasılıkla ÖDEME BİLGİSİ
isteniyor (Cloudflare'ın kendi sayfası: "yalnızca aylık sınırı aşarsan
ücretlendirilirsin"); belge R2 için "aylık kullanıma göre faturalanırsın" diyor.
YANİ R2'de sınır aşımı ENGELLENMEZ, FATURALANIR. Worker ücretsiz planında ise
sınır aşılınca işlemler hata verir (faturalanmaz); D1 için de aynı. Doğrulanmadı:
R2'de harcama üst sınırı/uyarı ayarı olup olmadığı.
1. Cloudflare hesabı aç (ücretsiz), e-postayı doğrula, iki adımlı doğrulamayı aç.
2. Workers'ın ücretsiz planda olduğunu gör (varsayılan).
3. R2'yi açmayı DENE (Panel → R2 → Overview). Ödeme istenirse ekranı oku;
   karar Arat'ın. Kart verilmeyecekse YEDEK: parçalar D1/Durable Objects'te
   tutulur (ücretsiz, aşımda hata verir, fatura yok); parça boyutları ölçülmeli.
4. R2 açılırsa: kovayı ÖZEL bırak (herkese açık erişimi ve r2.dev'i AÇMA);
   faturalama sayfasında kullanım/harcama uyarısı ara; varsa aç, yoksa bu
   oturumda not et. Devam kodu alıcısı R2'ye Worker üzerinden yazar; saklama
   süresi kısa tutulur (7 gün) ki depolama küçük kalsın.
5. ALAN ADINI TAŞIMA YOK (şimdilik). Devam kodu alıcısı Cloudflare'ın verdiği
   ücretsiz adreste çalışabilir (workers.dev; doğrulanmadı). Alan adı yalnızca
   kalıcı oturum adresi (A41/3) ve büyük dosya dağıtımı (A41/4) için gerekir.
   Taşınacaksa ÖNCE mevcut DNS kayıtlarının tamamının ekran görüntüsü alınır.
6. Gizlilik kararları: saklama süresi (öneri 7 gün), iletişim e-postası, "hesap
   yok, yalnızca devam kodu", ne saklandığı (moleküller + ara sonuçlar).
   Metni başka oturum taslak yazar; ONAYLAYAN Arat.
7. DAĞITIM: Kod/anahtar/şifre ASLA sohbete yapıştırılmaz. Dağıtım, Arat'ın
   bilgisayarında `wrangler login` ile yapılır: tarayıcı açılır, Arat "Allow"
   der; jeton sohbete hiç girmez.
8. **BAŞLATILDI (21 Aralık, Arat onayladı): R2 de D1 de kurulacak; Arat'ın Cloudflare hesabı VAR.**
   Uygulama sırası: (a) ÖNCE D1 + Worker (kart gerekmez; yalnızca küçük `ara` paketi ve
   tablolar: 200 ligandta ~50 KB, bu koşuda ligand başına ~245 bayt ölçüldü). (b) SONRA R2
   (devam paketi ~0,4 MB/ligand, 200 ligandta ~80 MB): önce Arat R2 açılışında Cloudflare'ın
   NE istediğini görür ve karar verir; kart verilmezse R2 yolu kapalı kalır, (a) tek başına
   çalışır (tablolar kurtulur, aşama 5'ten devam için pozlar gelmez). (c) Gizlilik metnini
   Arat onaylamadan yayına ALINMAZ. Dağıtım Arat'ın bilgisayarında `wrangler login` ile;
   anahtar/jeton/şifre sohbete ASLA yazılmaz. Aşağıdaki fatura emniyet kuralları geçerli.
   **KARAR: R2 + D1 birlikte.**
   **DURUM (21 Aralık, Arat'ın sözüyle, doğrulanmadı):** Cloudflare hesabı açık; R2 açılışında
   KART İSTENDİ ve Arat kartı VERDİ; yani R2 kullanılabilir ama aşım FATURALANIR (Worker'daki
   kendi sınırlarımız ve varsa Cloudflare'ın harcama/kullanım uyarısı ZORUNLU, kurulumda bak).
   Node.js Arat'ın bilgisayarına kuruldu; terminal adımları (`node -v`, wrangler kurulumu,
   yerelde deneme, `wrangler login`) Code oturumunda. Gizlilik metni henüz yazılmadı (taslak
   Code oturumunda, onay Arat'ta). Ölçüm (src/devam_paketi.py'nin
   kendi notu): `docking/` 12 ligandta 12,8 MB (~1 MB/ligand), 200 ligandda yüz
   megabaytlar; `models/` 70 MB paketten dışarıda. Yani paketler MEGABAYT-
   YÜZ MEGABAYT boyutunda; D1 satır/blob için uygun DEĞİL. Dosyalar R2'de,
   küçük dizin (devam kodu, hangi parçalar var, boyut, bitiş zamanı) D1'de.
   Worker istek gövdesi ücretsiz planda 100 MB: paket PARÇA PARÇA yüklenir.
   **Faturayı sıfırda tutma (kendi emniyet sigortamız, Worker'da zorunlu):**
   - Toplam depolama sayacı D1'de; ~8 GB'ı geçince YENİ oturum kabul edilmez
     (ücretsiz 10 GB'ın altında kalınır; kullanıcı Drive/indirme yedeğine düşer).
   - Oturum başına üst sınır (öneri 150 MB), 7 gün sonra silme (R2 yaşam
     döngüsü kuralı ya da Worker zamanlayıcısı; HANGİSİ ücretsizde çalışıyor
     DOĞRULANMADI).
   - Yalnızca devam için GEREKEN dosyalar gider (örn. yalnızca aşama 5'in
     gireceği aday pozları + skor tablosu; tüm pozlar değil). Küçültmenin ne
     kadar kazandıracağı ÖLÇÜLMEDİ.
   Kart verilmezse: büyük paketli yol kapanır; yalnızca küçük veriler (skor
   tabloları) D1'de saklanır, pozlar için Drive/indirme yedeği kalır.

9. **YAZILDI VE YERELDE ÖLÇÜLDÜ (21 Aralık 2026).** Arat "D1 ve R2 açık"
   dedi; **R2 için harcama uyarısı ayarını bulamadı.** Bu, tasarımı
   değiştirmiyor — zaten "faturayı kendi kodumuzla sıfırda tutacağız"
   kararı vardı (8. madde) — ama artık **tek frenin bu kod olduğu kesin.**

   Yazılanlar: `sunucu/src/index.js` (Worker), `sunucu/semalar/001_kurulum.sql`
   (D1), `src/sunucu_istemci.py` (Python istemcisi), `sunucu/README.md`
   (Arat'ın dağıtım adımları), `tests/test_sunucu.py`.

   **GERÇEKTEN KOŞTU — yerel `wrangler dev --local` taklidinde:** gerçek bir
   EGFR devam paketi (4,8 MB, 159 dosya) yüklendi, devam koduyla indirildi,
   **baytlar birebir aynı** çıktı (SHA-256 `054ee042…`), zip sağlam, paket
   yeni bir çalışma alanında açıldı ve **2-7 aşamalarından devam
   edilebildiği** doğrulandı. Süit: **85 denetim**, hepsi geçti. Sunucu
   kapalıyken 54 denetim koşuyor ve canlı bölümün **ölçülmediğini açıkça
   yazıyor** ("geçti" diye göstermiyor).

   Uygulanan frenler (hepsi sunucu tarafında, istemciye güvenmeden):
   `TOPLAM_TAVAN` 8 GiB, `OTURUM_TAVANI` 150 MB, `PARCA_TAVANI` 90 MB,
   `SAKLAMA_GUN` 7, ve bildirilen boyutun **bağlayıcı** olması. Beşi de
   ayrı ayrı sınanıyor.

   İki ayrı sır: kullanıcının yazdığı **devam kodu** (12 hane, okuma) ve
   **yazma anahtarı** (32 hane, ekranda hiç görünmez). Kodunu paylaşan
   kullanıcı silme yetkisini vermiş olmuyor.

   **AÇIK KALAN — gizlenmiyor:** (a) Cloudflare'da **hiç koşmadı**; dağıtım
   `wrangler login` gerektiriyor, o da Arat'ın bilgisayarında yapılır
   (adımlar `sunucu/README.md`). (b) Gizlilik metni yazılmadı; Arat
   onaylamadan yayına alınmaz (8-c). (c) Arayüze bağlanmadı, şu an yalnızca
   komut satırından kullanılıyor. (d) Devam kodu tahminine karşı oran
   sınırı yok (kod 60 bit, pratikte tahmin edilemez, ama eksik).
   (e) Sayaç kayması için düzeltme ucu yazılmadı. (f) Cron'un ücretsiz
   planda koştuğu doğrulanmadı — bu yüzden silme yalnızca cron'a
   bırakılmadı, her istekte de küçük bir temizlik turu atılıyor.

10. **ARAYÜZE BAĞLANDI (21 Aralık 2026).** 9. maddenin (c) şıkkı kapandı.
    "Sonuçlar" sekmesinde **Devam kodu** bölümü: paketi sunucuya bırakıp kod
    alma, kodla geri yükleme (indirme ve açma tek düğmede), paketini silme ve
    sunucu durumu. Üç hal ayrı yazılıyor: kapalı / ulaşılamıyor / açık +
    doluluk.

    **Rıza:** buradan giden şey kullanıcının **molekülleri**, bu yüzden ne
    gönderildiği düğmeden ÖNCE ekranda yazıyor, yükleme kendiliğinden ASLA
    olmuyor ve indirme seçeneği alternatif olarak hatırlatılıyor. Yazma
    anahtarı (silme yetkisi taşıyor) ekranda hiç gösterilmiyor, alanın kendi
    dizininde duruyor ve pakete girmiyor.

    **Arayüz gerçekten açılıp bakıldı** (21 numaralı kusurun dersi): yerel
    Worker'a karşı tarayıcıda kod alındı (`6H0E-Z4SG-3AJB`), küçük harfli ve
    tireli yazılan kodla paket indi ve 159 dosya açıldı, silme çalıştı,
    sunucu kapalı/ulaşılamaz hallerinin ikisi de doğru göründü ve düğmeye
    basmak çökertmedi. Kutu `demo.load` ve alan değiştirme zincirlerine
    girdi. Süit 94 denetime çıktı; tüm süit **2326 denetim**.

11. **GİZLİLİK METNİ YAZILDI VE ONAYLANDI (21 Aralık 2026).** 8-c kapandı.
    `GIZLILIK.md`: saklama 7 gün, hesap yok, iletişim GitHub issue.
    **Kişisel e-posta bilerek yayınlanmadı** (depo herkese açık; bu, kişi
    adına kalıcı bir gizlilik kararı olurdu) ve sebebi metinde yazılı.
    Kötü haberler gizlenmedi: şifrelenmemiş olması, işletenin erişebilmesi,
    Cloudflare'da durması, ülkenin garanti edilememesi, kodu bilenin
    indirebilmesi, hasta verisi/patent uyarısı, kod kaybolursa kurtarma
    olmaması — her biri ayrı sınanıyor.
    **Metin koda bağlandı:** `tests/test_sunucu.py` metindeki sayıların
    `SAKLAMA_GUN` / `OTURUM_TAVANI` ile aynı olduğunu her koşumda
    denetliyor ve **yazıldığı gün bir tutarsızlık yakaladı** (metin 150 MB,
    sabit 150 MiB = 157 MB); sabit ondalık MB'ye çevrildi. Arayüz ve
    `/v1/durum` ucu da koşulları bildiriyor. Süit **2353 denetim**.

12. **DAĞITILDI — CANLI (21 Aralık 2026).** Arat onay verdi. D1 ve R2'yi
    Arat önceden oluşturmuştu; tablolar kuruldu ve Worker dağıtıldı.
    **Canlı ölçüm: 158 denetim, hepsi geçti** — gerçek 4,8 MB'lık EGFR
    paketi gerçek R2'ye yüklenip indirildi, baytlar birebir aynı, yeni
    alanda açılıp 2-7 aşamalarından devam edilebildi.

    **Kusur 41 — canlıda her istek 403 dönüyordu.** Cloudflare, Python'un
    varsayılan kimliğini bot sayıp engelliyor. `curl` geçtiği için sunucu
    sağlıklı görünüyordu. **Düzeltilmeseydi Colab'daki hiçbir kullanıcı bu
    özelliği kullanamazdı** ve yerel taklitte bu davranış hiç yok — yani
    kusuru yalnızca gerçek dağıtım gösterebilirdi. İstemci artık her isteğe
    `OnkoSilico/1` kimliğini ekliyor (kişisel bilgi yok). Ayrıca süit bunu
    "atlandı" diye geçiştirmişti: adres verilmişken ulaşılamamak artık
    **başarısızlık** sayılıyor.

    **Süit kendi çöpünü bırakıyordu:** ilk canlı koşum sunucuda 80 KB
    bıraktı ve her koşumda bir tane daha bırakacaktı (canlıda bu
    faturalanan depolama). Süit artık ürettiği her paketi siliyor ve
    sunucunun başlangıç haline döndüğünü ölçüyor; kalan artık temizlendi.

13. **ADRES GÖMÜLDÜ — ÖZELLİK ARTIK HERKESTE AÇIK (21 Aralık 2026).**
    Arat Cloudflare panelinden alt alan adını `onkosilico` yaptı (seçenek a).
    Adres `https://onkosilico-devam.onkosilico.workers.dev` artık
    `VARSAYILAN_SUNUCU` sabitinde gömülü; yeni ad DNS'e ~45 saniyede
    yayıldı, süit yeni adrese karşı koştu (158 denetim geçti).

    Adres gömülebildi çünkü artık **kişisel bilgi taşımıyor**; süit adresin
    beklenen adresin aynısı olduğunu her koşumda denetliyor, yani adres bir
    daha kişisel bir ada dönerse test kalır. Denetim bilerek **olumlu**
    kuruldu (eski adı yasaklı dizgi olarak yazmak, tam da gizlemek istenen
    şeyi depoya kaydetmek olurdu).

    **Kapatma yolu değişti:** eskiden "ONKO_SUNUCU yok" = kapalı idi; artık
    kapatmak için `ONKO_SUNUCU="kapali"` (ya da yok/off). Bu bilerek
    yapılan bir davranış değişikliğidir; kapalı hâli sınayan 5 denetim
    silinmedi, yeni kapatma yoluna göre güncellendi.

    **Gizlilik metninde bir cümle yanlış hale geldi ve düzeltildi:** "bu
    özellik varsayılan olarak kapalıdır" artık doğru değil. Yerine
    "kendiliğinden hiçbir şey gönderilmez; ancak düğmeye basarsan çalışır"
    yazıldı — doğru olan şey buydu. Metnin eski cümleye geri dönmesini
    engelleyen bir denetim eklendi.

    **AÇIK KALAN — MALİYET GÖZETİMİ.** Özellik herkese açık olduğu için
    kullanıcı paketleri Arat'ın R2 kovasına gidiyor. Frenler kodda var
    (8 GB toplam tavan, paket başına 150 MB, 7 gün sonra silme) ve canlıda
    sınandı, ama **R2 aşımı engellemiyor, faturalandırıyor** ve Arat
    harcama uyarısı ayarı bulamamıştı. Yani tek koruma bu frenler. Zaman
    zaman `/v1/durum` ile dolulua bakılmalı.

### A43. ANA SİTEDE ARAYÜZ, KULLANICININ KENDİ COLAB'I ARKADA — ORTA (Arat'ın fikri, 22 Aralık 2026)

**Fikir (Arat):** Kullanıcı arayüzü Gradio'da değil ana sitede (onkosilico.me)
kullanır; hesaplama kullanıcının KENDİ Colab hesabında koşar. Arat'ın hesabı
kullanılmaz (bu, A32 ve Colab'ın "tek hesapla herkese hizmet" riskini ortadan kaldırır).

**Tasarım — KURULDU ve 24 Aralık 2026'da uçtan uca KOŞTU** (aşağıdaki üç
adım artık taslak değil, çalışan yol; ölçüm: `DEVAM.md` §2.55):
1. Site, kullanıcıya kısa bir EŞLEŞTİRME KODU verir ve "Colab'da aç" bağlantısını gösterir.
2. Colab not defteri kodu girilince Gradio AÇMAZ, tünel AÇMAZ: yalnızca dışarıya doğru
   (A41'deki Worker'ı) yoklar, iş gelince aşamaları koşar, ara paketleri ve sonucu
   Worker/R2'ye yükler. Oturum kapanırsa A40'taki devam kodu zaten aynı yolu kullanır.
3. Site, ilerlemeyi ve sonucu Worker'dan okuyup gösterir.
Güvenlik ilkesi: işle KOD gelmez, yalnızca VERİ (molekül listesi, ayarlar); kod her zaman
GitHub'daki not defterinden gelir. Aksi hâlde site, kullanıcının Colab'ında komut koşturabilir.

**Bilinen sınırlar / ölçülecekler:**
- Colab SSS: ücretsizde "notebook arayüzünü atlayıp web arayüzüyle etkileşmek" ve "dağıtık
  hesaplama işçisi" kısıtlı, uyarısız kapatılabilir. Yoklayan not defteri bu kategoriye
  girebilir; risk KULLANICININ hesabında. Yoklayan bir not defterinin Gradio'dan daha mı
  az, daha mı çok kapatıldığı ÖLÇÜLMEDİ (önce küçük bir deney: ücretsiz hesapta saatlerce
  yoklayan boş bir not defteri).
- GİZLİLİK DEĞİŞİR: Gradio'da moleküller tarayıcıdan doğrudan kullanıcının Colab'ına gider;
  burada Arat'ın Worker/R2'sinden geçer (şifreli DEĞİL, 7 gün). GIZLILIK.md ve arayüz bunu
  açıkça söylemeli; gizli/patent öncesi yapılar için Gradio yolu kalmalı.
- Worker ücretsiz katmanı günde 100 bin istek: 10 sn'de bir yoklayan bir not defteri günde
  8 640 istek eder, yani ~11 eşzamanlı not defteri günlük sınırı bitirir. Uzun yoklama ve
  geri çekilme (backoff) gerekir. Aşım hata verir, fatura çıkarmaz (Worker için).
- Kod yazılacak: Worker'a iş kuyruğu uçları, not defteri işçi döngüsü, sitede yeni arayüz
  (A33 ile birlikte düşünülmeli). Küçük iş değil.
**Karar:** Arat, önce deney (Colab'da yoklayan not defteri) sonra tasarım.

**DENEY KURULDU, HENÜZ KOŞULMADI (22 Aralık 2026).** Arat "A43 deneyini
yap" dedi. Yapılan:

- `deneyler/a43_yoklama.py` — yoklama döngüsü. Gradio açmaz, tünel açmaz,
  Drive'a dokunmaz, molekül göndermez; yalnızca A41 Worker'ının herkese açık
  `/v1/durum` ucunu okur. Her yoklamada tek satır basar ve aynı satırı bir
  kütüğe yazar.
- `notebooks/A43_YOKLAMA_DENEYI.ipynb` — Colab defteri. Kodu depodan indirir
  (A43'ün güvenlik ilkesi: kod her zaman GitHub'dan gelir), deneyi başlatır,
  sonunda doldurulacak sonuç tablosunu gösterir.

**Ölçüm nasıl kurgulandı:** oturum uyarısız kapatılırsa sonuç bloğu hiç
basılmaz; o zaman cevap son `#sıra` satırının saatidir. Döngü ayrıca iki
yoklama arasındaki GERÇEK süreyi yazar — beklenenden sapma, oturumun
öldürülmeden önce yavaşlatıldığını gösterir ve bu ayrı bir sonuçtur.

**Yerelde doğrulandı (gerçek canlı sunucuya karşı):** döngü koştu (7 yoklama,
HTTP 200, sapma 0); ulaşılamayan adresle hata yolu ve geri çekilme de koştu
(5→10→20→40 sn). Kurulurken bir ÖLÇÜM HATASI bulundu ve düzeltildi: sapma
`aralik` ile karşılaştırılıyordu, oysa geri çekilme sırasında beklenen süre
zaten büyük oluyor; bu hâliyle her ağ kesintisi sahte bir "Colab bizi
yavaşlattı" sinyali üretiyordu ve sonucu yanlış okutabilirdi. Sapma artık
bir önceki turda kararlaştırılan beklemeyle karşılaştırılıyor.

**A43'teki istek bütçesi iddiası doğrulandı:** 10 sn aralık → günde 8640
istek → ~11 eşzamanlı defter (100 bin tavan). Ölçülen: 30 sn → 2880 → ~34
defter; 60 sn → 1440 → ~69 defter. Defterin varsayılanı **30 sn** yapıldı.

**HÂLÂ ÖLÇÜLMEDİ — deneyin kendisi.** Koşmak Arat'ın Google hesabını ve
saatlerce süre istiyor; ben koşamam (Google'a giriş yapmam, oturumu
saatlerce tutamam). Asıl sayı budur ve yoktur.

**KARŞILAŞTIRMA KOLU DA KURULDU (22 Aralık 2026).** Arat "evet, ekle"
dedi. A43'ün sorusu tek sayı değil, karşılaştırmadır; o yüzden ikinci kol
yazıldı:

- `deneyler/a43_omur.py` — **ortak ölçüm aleti.** İki kol da bunu kullanıyor:
  aynı aralık, aynı satır biçimi, aynı sapma hesabı, aynı sonuç bloğu. Ayrı
  ayrı ölçülseydi çıkan iki sayı aynı şeyi ölçmüş olmazdı ve karşılaştırma
  geçersiz olurdu. Sapma tuzağının çözümü de burada tek yerde duruyor.
- `deneyler/a43_gradio.py` — Gradio kolu. `BASLAT.py`'yi `--arayuz` kipiyle
  **ayrı bir süreçte** başlatıyor (yani `BASLA.ipynb` ne yapıyorsa onu) ve ön
  planda ömrü ölçüyor. **`BASLAT.py`'ye hiç dokunulmadı:** ölçülen şey
  kullanıcının gerçekten koştuğu kodun aynısı olsun diye ölçüm dışarıda.
- `notebooks/A43_GRADIO_DENEYI.ipynb` — karşılaştırma defteri ve iki kolu yan
  yana koyan tablo.

**Kurulum süresi sonuca karışmasın diye:** `BASLAT.py` önce bağımlılıkları
kuruyor (dakikalar) ve o sırada ortada Gradio yok. Kol, paylaşım bağlantısı
ilk göründüğü anı ayrı bir satır olarak basıyor; böylece "defter ne kadar
yaşadı" ile "Gradio ne kadar ayakta kaldı" ayrı okunabiliyor.

**Doğrulandı:** yoklama kolu ortak cetvelle canlı sunucuya karşı koştu
(6 ölçüm, HTTP 200, sapma 0). Gradio kolu, `BASLAT.py` yerine taklit süreçle
iki yoldan da sınandı: (1) uzun yaşayan süreç — bağlantı yakalandı, "ARAYUZ
ACILDI" satırı basıldı, süreç sonunda temiz kapatıldı; (2) çöken süreç —
çıkış kodu 3 ve son çıktı satırı sonuca geçti. Bu ayrım önemli: "Colab
kapattı" ile "BASLAT.py çöktü" ayrı sonuçlardır ve karıştırılmamalı.

**Kurarken bir kusur yakalandı:** ortak cetvel ayrı dosyaya çıkınca yoklama
defteri eksik indirmeye başladı (yalnızca `a43_yoklama.py` iniyordu, o da
`a43_omur.py`'yi içe aktarıyor) — Colab'da patlardı. İki defter de artık her
iki dosyayı indiriyor.

**SINIR — gerçek `BASLAT.py` ile denenmedi.** Gradio kolu taklit süreçle
sınandı; gerçek `BASLAT.py --arayuz` yerelde koşturulmadı, çünkü bu
bağımlılıkları kurup Arat'ın bilgisayarından **herkese açık bir paylaşım
tüneli** açardı. Colab'daki ilk koşumda bu yol ilk kez gerçekten denenmiş
olacak.

**HÂLÂ ÖLÇÜLMEDİ — iki deneyin de kendisi.** Araçlar hazır; sayılar yok.


**KALAN İŞLER TEK DOSYADA: `A43_KALAN_ISLER.md` (kod oturumu için).**
**UÇ VE ARAYÜZ YAZILDI, DAĞITILMADI, İŞÇİ YOK (23 Aralık 2026).** Arat Colab
koşma deneyini şimdilik yapamadığı için bekletti, "işin arayüzü yapılsın"
dedi; kapsam: site arayüzü + Worker uçları, tarayıcıda şifreleme, ayrı yeni
sayfa. Yapılanlar: `sunucu/src/is.js` (/v1/is uçları), `sunucu/semalar/
002_is_kuyrugu.sql`, CORS izin listesi (`index.js`), `docs/hesapla-sifre.js`
ve `hesapla-istemci.js` (tarayıcı), `docs/hesapla.html` + `hesapla.js`
(sayfa; ana sayfaya BAĞLI DEĞİL), `docs/hesapla-hedefler.json` (katalogdan
`src/hesapla_hedef_listesi.py` ile üretilir), `src/is_sifre.py` (Python
tarafı), `sunucu/IS_BICIMI.md`, GIZLILIK.md bölümü. Testler: Node 81 denetim,
`tests/test_is_kuyrugu.py` 29 denetim (Python↔tarayıcı iki yönlü uyum
dahil), `test_sunucu.py` 133 geçti.
**İŞÇİ YAZILDI + SONNET'İN YAZDIĞI GÖZDEN GEÇİRİLDİ (23 Aralık, Opus kod
oturumu).** Eklenen: `src/is_isci.py` (işçi döngüsü) ve
`notebooks/A43_ISCI.ipynb` (tek hücrelik Colab defteri; eşleştirme dizesini
forma değil `getpass` ile sorar, yoksa defteri kaydeden kullanıcı anahtarı
da kaydederdi). İşçi girdiyi izin listesine karşı doğruluyor — `hedef`
**yalnızca katalog anahtarı** (dosya yolu ve `CHEMBL279/4ASD` kısa biçimi
reddediliyor: ikisi de işçinin dışarıdan gelen bir adresi okuması demek
olurdu), SMILES RDKit'le gerçekten okunuyor, ad temizleniyor
(`../../etc/passwd` → `etc_passwd`) — ve geçmeyen **sessizce düşmüyor**,
nedeniyle özete yazılıyor. Özette **her girdi ligandı için tam olarak bir
satır** var (`ligand_defteri.py` değişmezinin aynısı). `yan_hedefler`:
`null` varsayılan, `[]` **kapalı** (aşama 6'ya `--yan-hedef-yok`) ve özet
"bu 'yan etkisi yok' demek değildir" yazıyor, liste = seçilenler. İptal her
aşamanın başında **ve aşama koşarken 15 saniyede bir** soruluyor; iptal
edilince alt süreç gerçekten durduruluyor (ölçüldü). Redocking kapısı
**kendiliğinden atlatılmıyor** (`--continue-on-redock-fail` hiçbir yerde
yok; test bunu denetliyor).

**SONNET'İN YAZDIĞINDA BULUNAN SEKİZ KUSUR — hepsi düzeltildi:**
1. **90 MB'lık sonuç belleğe okunuyordu** (`request.arrayBuffer()`), oysa
   Worker'ın bellek sınırı 128 MB: 90 MB'lık tavan kâğıt üzerinde vardı,
   pratikte **kullanılamazdı**. Gövde artık R2'ye **akıtılıyor**, boyut
   `content-length`'ten gövdeye dokunmadan denetleniyor (başlık zorunlu
   oldu; yoksa 411). Bildirilen uzunluk bağlayıcı: çalışma ortamı gövdeyi o
   uzunlukta kestiği için tavan atlatılamıyor.
2. **Node süiti Windows'ta ilk satırda çöküyordu** (`import("C:\...")` dosya
   URL'si değil) — yani A43'ün 93 denetimi Arat'ın bilgisayarında **hiç
   koşmamıştı**. `pathToFileURL` ile düzeldi.
3. **`tests/test_is_kuyrugu.py` tam test paketini çökertiyordu**
   (`UnicodeDecodeError`): alt süreç `-I` ile koştuğu için `PYTHONUTF8` yok
   sayılıyor, Windows kod sayfasıyla yazıyordu. `-I -X utf8` + baytları
   kendimiz çözme ile düzeldi. **Bu kusuru başka bir oturum yakaladı ve
   haber verdi;** ölçümünü doğruladım (çıktıdaki ASCII dışı baytlar:
   0x97 uzun tire + Türkçe harfler).
4. **Yoklamaya oran sınırı yoktu.** 2 saniyede bir yoklayan tek bir işçi
   günde 43 200 istek eder ve ücretsiz plandaki 100 binlik günlük bütçe
   **bütün kullanıcılarla paylaşılıyor**. Artık en az 5 saniye (429 +
   `yeniden_dene_sn`), önerilen aralığı sunucu söylüyor; işçi 429'u hata
   saymıyor. Bu bir **fatura** deliği değildi (Worker/D1'de sınır aşımı
   fatura değil hata üretir), **erişilebilirlik** deliğiydi.
5. **Sayfa, hedef listesi boş ya da eşleşmez gelirse çöküyordu**
   (`h.gbm_gerekceli`, `h` tanımsız): seçici görünür, hiçbir düğme çalışmazdı.
6. **`/v1/durum` "1000 aktif iş" sayısını elle yazıyordu;** artık `is.js`'ten
   okuyor. (İki yerde ayrı yazılan bir sayı eninde sonunda ayrışır — A48'in dersi.)
7. **Elle yazım hataları:** anahtarda `1` yerine `l`, `0` yerine `O`
   yazılırsa artık Crockford eşlemesiyle düzeltiliyor (tarayıcı, Python ve
   sunucu, üçünde birden). Python'un hata mesajı da düzeldi
   (`ValueError: substring not found` yerine "Anahtarda gecersiz karakter: U").
8. **Sayfa yoklaması yavaşlamıyordu:** 7 gün açık kalan bir sekme 15
   saniyede bir yokluyordu. Hiçbir şey değişmezse aralık 2 dakikaya çıkıyor.

**ŞİFRELEME KARARI — HKDF'e geçilmedi, bilerek.** A43_KALAN_ISLER.md
"HKDF daha standarttır, değiştirilmeli mi?" diye sormuştu. Cevap: hayır, ve
gerekçesi `sunucu/IS_BICIMI.md` içinde yazılı oldu. `K` zaten düzgün
rastgele 256 bit (HKDF'in *extract* adımının düzeltecek bir düzensizliği
yok) ve üç etiketten hiçbiri ötekinin uzantısı değil, yani SHA-256'nın
uzunluk-uzatma özelliği bir etiketten ötekini vermiyor. Asıl sebep
**sadelik**: aynı türetmenin tarayıcıda (Web Crypto) ve Python'da birebir
aynı olması gerekiyor ve bu her koşumda iki yönlü denetleniyor.

**YENİ ÖLÇÜM ALETİ:** `sunucu/test/yerel_sunucu.mjs` Worker'ı **gerçek bir
HTTP sunucusu** olarak ayağa kaldırıyor; Python işçisi ona karşı koşuyor ve
işi **sayfanın kendi modülleri** bırakıyor. Yani sayfa → sunucu → işçi →
sunucu → sayfa turunun tamamı gerçek bir TCP bağlantısı üzerinden ölçülüyor
(iş bulma, çözme, doğrulama, ilerleme, özet, iptal, bitmiş işi yeniden
koşturmama, olmayan kod). Başlıkları — `content-length` dahil — Node'un HTTP
yığını ve Python'un `urllib`'i koyuyor, test değil. **Gerçek Cloudflare
DEĞİL:** D1 yerine bellekte SQLite, R2 yerine bir Map.

**Testler:** Node 93 denetim, `tests/test_is_kuyrugu.py` 99 denetim,
`test_sunucu.py` 133 — hepsi geçiyor.

**KOŞMADI / YAPILMADI (Arat'ın işi):** gerçek Cloudflare (D1/R2, CPU süresi,
90 MB'lık sonucun gerçekten yüklenmesi); gerçek tarayıcıda sayfa; Worker +
şema 002 dağıtımı (`wrangler login`); gerçek Colab'da uçtan uca bir iş;
A43 yoklama/Gradio deneyleri. Sayfa hâlâ **ÖNİZLEME** diyor ve neyin
denenmediğini tek tek yazıyor. Kalanların tam listesi:
`A43_KALAN_ISLER.md`.

**KARAR BEKLİYOR (kod oturumu vermedi):** sayfa 1000 moleküle izin veriyor
ama bir koşumda en fazla `config.MAX_LIGAND_PER_KOSUM` (200) ligand
işleniyor, kalanı kuyruğa yazılıyor. İşçi bunu artık **açıkça söylüyor**
("bu iş ilk partiyi kapsar, kalan N molekül bu işte koşmaz"), ama sayfanın
sınırı 200'e mi inmeli, yoksa işçi kalan partileri kendisi mi koşturmalı?
### A51. İki "aynı lisans" koşulu aynı sayfada — ORTA (A35'ten çıktı, 23 Aralık 2026)

- **Sorun:** Yayınlanan `veri.json` dosyalarının her satırı iki kaynağı
  yan yana koyuyor. `ligand_id` ve `smiles` **CMNPD'den** geliyor
  (CC BY-NC-SA 4.0: ticari kullanım yasak, türetilen veri aynı lisansla).
  `chemprop_pred` ise **ChEMBL'le eğitilmiş** bir modelin çıktısı
  (CC BY-SA 3.0: ticari kullanım serbest, türetilen veri aynı lisansla).
  İkisinin de "aynı lisans" (ShareAlike) koşulu var ve bu iki koşul
  **birbirini istemiyor**: CC BY-SA 3.0, türetilmiş işin daha
  kısıtlayıcı bir lisansa (NC) konmasına izin vermez. Yani sayfanın
  tamamını tek bir lisansla etiketlemek ikisinden birini çiğnemek
  anlamına gelebilir.
- **Neden ORTA, YÜKSEK değil:** bu bir kod kusuru değil ve kimseye
  yanlış bir bilimsel sonuç göstermiyor. Sayfalar şu an **iki lisansı da
  ayrı ayrı, doğru biçimde** yazıyor; gizlenen bir şey yok.
- **Neden kod yazarak çözülemez:** bir makine öğrenmesi modelinin
  çıktısının, eğitim verisinin "türetilmiş işi" sayılıp sayılmayacağı
  **lisans metinlerinden okunamaz**. Bu, telif hakkı ile makine
  öğrenmesinin kesiştiği ve henüz oturmamış bir konu. Bu projenin
  ilkesi gereği buraya **uydurma bir cevap yazılmayacak**.
- **Yapılacak:** A34/d'deki üniversite görüşmesinde bu soru da sorulsun.
  Olası çıkışlar (hiçbiri seçilmedi, hepsi hukukçuya sorulacak):
  1. Sayfadaki iki veriyi **ayrı dosyalara** bölmek (CMNPD kimlikleri
     bir dosyada, model tahminleri başka bir dosyada) — ama satır satır
     eşleşme zaten sayfanın kendisinde kuruluyor, bu yüzden ayırmak
     sorunu çözmeyebilir.
  2. Molekül kimliği ve SMILES'ın **telife konu olup olmadığını**
     sormak: kimyasal yapı bir olgudur ve çoğu yerde olgular telifli
     değildir; ama veritabanlarının ayrı bir "veritabanı hakkı" olabilir
     (özellikle AB'de). Cevap "telife konu değil" çıkarsa çakışma
     kendiliğinden ortadan kalkar.
  3. CMNPD'den **yazılı muafiyet** istemek (A35'teki mektupla birlikte).
- **Bağlantılı:** A34 (kod lisansı — Apache 2.0, bu sorudan bağımsız),
  A35 (lisansların doğrulanması).

### A53. BBB eğitim verisinde aynı girdiye ZIT etiket var — KAPANDI (23 Aralık 2026, A44'ten çıktı) — ORTA

- **Durum: AÇIK, Arat'ın kararını bekliyor.** A44 kapatılırken bilerek
  yapılmadı: A44'ün içindeki "ÖNERİ (karar verilmedi)" satırı buydu ve
  veriyi değiştirmek bir karardır, bir temizlik işi değil.

**Ne bulundu (ölçüldü, iki ayrı yoldan).** BBB modelinin eğitim verisinde
(B3DB, 7 742 molekül) **aynı girdi satırına düşüp zıt etiket taşıyan**
moleküller var:

| | Sayı | Oran |
|---|---|---|
| Benzersiz girdi satırı | 3 975 | — |
| Bir başkasıyla aynı satıra düşen molekül | 5 250 | %67,81 |
| **Çelişkili grup** | **131** | — |
| **Çelişkili moleküller** | **429** | **%5,54** |
| Test setindeki çelişkili molekül | 123 / 1 549 | %7,94 |
| **Test setinde kaçınılmaz yanlış** | **45** | — |
| **Ulaşılabilir en iyi doğruluk (TAVAN)** | **%97,09** | — |

Bu sayılar 23 Aralık'ta önce tek seferlik bir betikle, sonra A44'te boru
hattının içine konan `_celiski_olc()` ile **ayrı ayrı** ölçüldü ve dokuzu
da birebir aynı çıktı. Artık her koşumda yeniden hesaplanıyor ve **sitede
yazıyor** — yani sorun görünür, ama çözülmüş değil.

**Sebebi (bir ölçüm hatası DEĞİL).** B3DB stereoizomerleri ve E/Z
izomerlerini ayrı satır sayıp farklı BBB etiketi veriyor; modelin girdisi
(Morgan sayım parmak izi) ise **kiraliteyi görmüyor**
(`C.morgan_features` → `GetMorganGenerator(radius, fpSize)`;
`includeChirality` verilmiyor, yani kapalı). Örnek:

```
O=C1CN(/N=C/c2ccc([N+](=O)[O-])o2)C(=O)N1   etiket 0
O=C1CN(N=Cc2ccc([N+](=O)[O-])o2)C(=O)N1     etiket 0
O=C1CN(/N=C\c2ccc([N+](=O)[O-])o2)C(=O)N1   etiket 1
```

Yani bu bir **temsil eksikliği**: modelin girdisi, veri kaynağının anlamlı
saydığı bir bilgiyi görmüyor. Etkisi de ters yönde — çelişkili satırlar
başarıyı şişirmez, **düşürür**: aynı girdiye zıt iki doğru cevap varsa
model ikisini birden bilemez.

**Neden yalnızca BBB'de bu kadar yüksek.** `admet_modelleri.py` bir
molekülün birden çok ölçümünde **ortanca** alıp tek satıra indiriyor;
`load_bbb_dataset()` böyle bir adım yapmıyor:

| | Çakışan molekül | Çelişkili etiket |
|---|---|---|
| P-gp | %10 | %0,7 |
| hERG | %8 | %1,3 |
| **BBB** | **%67,8** | **%5,54** |

**KARAR GEREKEN ŞEY — dört yol var, dördü de başka bir şeye mal oluyor:**

1. **Çelişkili grupları AT.** 429 molekül (%5,54) eğitim verisinden düşer.
   En basit yol. Atılan sayı model kartına **yazılmak zorunda** (kural 7:
   hiçbir filtre bir molekülü sessizce kaybettirmez). Tavan yükselir,
   gürültü azalır. ROC-AUC'nin yükselmesi **beklenmiyor** — tavan bir
   sınırdır, bir puan değil.
2. **Grupları BİRLEŞTİR** (çoğunluk etiketiyle tek satıra indir).
   Molekül sayısı korunur ama azınlık bilgisi silinir. `admet_modelleri`'nin
   ortanca adımının BBB'deki karşılığı; tutarlılık açısından en uyumlu yol.
3. **Girdiye kiraliteyi GÖSTER** (`includeChirality=True`). Sebebi
   düzeltir, belirtiyi değil — çelişki kendiliğinden kalkar. **Ama bedeli
   büyük:** bu parmak izini **üç ayrı yer** kullanıyor
   (`02_bbb_admet.py`, `admet_modelleri.py`, `03_dl_screening.py`), yani
   BBB + dokuz ADMET etiket modeli + yedek tarama modeli **hep birden**
   yeniden eğitilir, bütün ROC-AUC sayıları değişir ve eski koşumlarla
   karşılaştırma kırılır. Paylaşılan önbellek de tamamen geçersizleşir
   (ölçülen bedel: dokuz etiket modeli ~15 dakika + BBB).
4. **Hiçbir şey yapma.** A44'ten sonra durum zaten **sitede yazıyor**:
   okuyan %91'lik skoru %97,09'luk tavanın altında okuyabiliyor. Dürüstlük
   kuralı bu haliyle karşılanmış sayılabilir; eksik olan şey başarı değil,
   verinin kendisi.

**Benim görüşüm (karar Arat'ın):** 2. yol, sonra 3. yolu ayrı bir iş olarak
ölçmek. 2. yol `admet_modelleri`'nin zaten yaptığı şeyin aynısı, tek bir
fonksiyona sığıyor ve hiçbir sayıyı kırmıyor. 3. yol doğru olan ama tek
başına bir proje: on bir modelin hepsini yeniden eğitip bütün sayıları
yeniden yayınlamak gerekir.

**Arat 23 Aralık'ta "önerdiğini yap" dedi. UYGULAMADAN ÖNCE SAYILDI ve bu
görüşün iki yeri YANLIŞ çıktı:**

1. **"Çoğunluk etiketiyle birleştir" tek başına uygulanamıyor.** 131
   çelişkili grubun **66'sında çoğunluk YOK** (berabere; 60'ı tam 1-1, yani
   bir molekül 0, bir molekül 1). Berabere bir grupta "çoğunluk etiketi"
   diye bir şey yoktur; etiket seçmek **etiket uydurmak** olur.
2. **"Hiçbir sayıyı kırmıyor" yanlıştı.** Berabere gruplar düşmek zorunda
   olduğu için satır sayısı değişiyor, satır sayısı değişince iskelet
   bölmesi değişiyor, bölme değişince ROC-AUC de değişiyor.

Grup biçimleri (çoğunluk-azınlık: kaç grup): 1-1: 60, 2-1: 32, 3-1: 13,
3-2: 5, 2-2: 3, 3-3: 3, 7-1: 3, 6-1: 3, 5-2: 2, 5-1: 2.

**UYGULANAN (melez politika, `_celiski_coz()`):**

- çoğunluğu **olan** 65 grup → azınlıktaki **76 molekül** çoğunluk
  etiketine çekildi (satır düşmedi, etiket değişti)
- çoğunluğu **olmayan** 66 grup → **150 molekül** eğitimden çıkarıldı
  (doğru etiketleri bilinmiyor)
- çelişkisiz ama çakışan gruplara **dokunulmadı**: veride 5 250 molekül
  bir başkasıyla aynı girdi satırını paylaşıyor, çoğu çelişkili değil.
  Onları tek satıra indirmek, parmak izinin ayırt edemediği **ayrı**
  molekülleri silmek olurdu (veri 7 742 → 3 975'e düşerdi); bu başka bir
  karar, burada yapılmadı.
- eğitim verisi 7 742 → **7 592**; kalan çelişkili grup **0**.

**ÖLÇÜLEN SONUÇ (önce → sonra, aynı iskelet bölmesi mantığı):**

| Sayı | A53 öncesi | A53 sonrası |
|---|---|---|
| eğitim molekülü | 7 742 | 7 592 |
| eğitim / test | 6 193 / 1 549 | 6 073 / 1 519 |
| test ROC-AUC | 0,9125 | **0,9191** |
| test doğruluk | 0,8199 | 0,8387 |
| dengeli doğruluk | 0,8221 | 0,8331 |
| MCC | 0,6428 | 0,6594 |
| kalan çelişkili grup | 131 | **0** |
| ulaşılabilir tavan | %97,09 | %100 |

**Bu yükseliş modelin iyileşmesi DEĞİL;** etiketler uyumlulaştırıldığı ve
kararsız satırlar çıkarıldığı için oldu. Sayfa bunu bu cümleyle yazıyor
("modelin iyileşmesi DEĞİLDİR" + "düzeltmeden önceki koşumların sayılarıyla
doğrudan kıyaslanamaz"), yoksa veriyi düzelterek kazanılmış bir şey modelin
başarısı gibi okunurdu.

**YAN ETKİ (ölçüldü, saklanmıyor):** BBB modeli değişince her molekülün
`bbb_prob` değeri de değişti (en büyük fark 0,096; ortalama 0,02). O da
konsensüs z-skorunu ve **sıralamayı** oynattı: yeri değişen molekül EGFR 6,
MET 5, MAO-B 11, AChE 13 (21 molekülde). Dört hedefte de **1. sıra aynı**
kaldı; ilk beşin kümesi yalnızca **AChE**'de değişti (CMNPD6631 çıktı,
CMNPD804 girdi). VEGFR2'de BBB kapısı uygulanmadığı için hiçbir sayı
değişmedi.

**3. yol (kiralite) hâlâ açık değil, kapanmış da değil:** sebebi düzelten
yol odur, ama on bir modeli birden yeniden eğitmek gerekir. Arat isterse
ayrı bir madde olarak açılır.

**Nerede:** `src/02_bbb_admet.py` → `load_bbb_dataset()` (veri yükleme),
`_celiski_olc()` (ölçüm zaten hazır, hangi yolu seçersek seçelim
öncesi/sonrası karşılaştırılabilir). Kiralite yolu için
`src/common.py` → `morgan_features()`.

### A54. A43'ün test süiti Windows'ta YARIM KOŞUYORDU — KAPANDI (23 Aralık 2026, lisans incelemesinden çıktı) — YÜKSEK

A34/A35 incelemesi sırasında tam paket koşturulunca `test_is_kuyrugu.py`
(A43 ile bir saat önce `main`'e inen yeni süit) **çöktü**. Kusur benim
işimde değildi; `552c421` ile gelmişti ve tek başına da çıkıyordu
(doğrulandı: benim commit'im o dosyaların hiçbirine dokunmuyor). İki ayrı
kusur vardı, ikisi de **yalnızca Windows'ta**.

**1) Node tarafı HİÇ KOŞMUYORDU.** `is_kuyrugu.test.mjs` modülleri
`await import(path.join(KOK, "..."))` ile çağırıyordu. Node'un kendi hata
mesajı sebebi söylüyor: *"On Windows, absolute paths must be valid file://
URLs. Received protocol 'c:'"* — yani `C:\...` bir adres şeması sanılıyor.
Süit bunu "geçti" diye yazmıyordu (dürüst davranıp `[ATLANDI] ... uyum
KOŞMADI` diyordu), ama sonuç şuydu: **81 Node denetimi ve D bölümünün
tamamı bu makinede bir kez bile koşmamıştı.** D bölümü bir şifreleme
özelliğinin en önemli denetimi: *Python'un şifrelediğini tarayıcı modülü
gerçekten çözebiliyor mu.* Düzeltme: `pathToFileURL(...).href` (dosya
zaten `node:url`'den içe aktarım yapıyordu, eksik olan tek kelimeydi).
Açılınca **81 denetimin 81'i geçti** — A43'ün şifrelemesi sağlammış,
yalnızca görünmezmiş.

**2) Süit bir `AttributeError` ile tamamen düşüyordu.** Son denetim
`src/hesapla_hedef_listesi.py`'yi `-I` (yalıtık kip) ile çağırıp çıktısını
utf-8 diye okuyordu. Ama `-I`, `PYTHONIOENCODING` gibi **ortam
değişkenlerini yoksayar**, bu yüzden çocuk süreç Windows'ta cp1254 ile
yazıyor; betik de bir uzun tire basıyor (`—`, cp1254'te 0x97). Okuma iş
parçacığı `UnicodeDecodeError` ile ölüyor, `r.stdout` `None` kalıyor ve bir
alt satırdaki `r.stdout.strip()` bütün süiti düşürüyordu. Ölçüldü: çocuk
süreç 4 831 bayt yazıyor ve utf-8 olarak çözülemiyor; `-X utf8` ile
çözülüyor. Düzeltme `-X utf8` — bir **bayrak**, ortam değişkeni değil, bu
yüzden `-I` onu bastırmıyor.

**Ders:** "ATLANDI" yazan bir denetim, geçen bir denetim değildir. Süit
dürüstçe atladığını yazıyordu ama kimse okumuyordu; atlanan şey de
özelliğin can damarıydı. Atlama, hata kadar görünür olmalı.

### A57. GRADIO'DAN YENİ SİTE YOLUNA TAŞINMAYAN ÖZELLİKLER (KAYIP LİSTESİ) — YAPILDI: (1)(2)(3)(4)(5)(6) BİTTİ (23 Aralık 2026, Arat'ın şikâyeti) — YÜKSEK

**ARAT'IN KARARLARI (23 Aralık, soruldu ve cevaplandı):**
* **Kapsam:** önce *"1-2-3 (sayfa işleri)"* — dosya yükleme + hazır
  kütüphane, "Ne olacak?" kutusu, adım adım sade izleme. Bunlar iş biçimini
  değiştirmeyen, tamamı tarayıcı tarafındaki işlerdi; **yapıldı** (aşağıda).
* **İki açık satır:** *"Hızlı/Tam kip kalsın, çalışma alanı gerekmesin."*
  Çalışma alanı (çok kullanıcı) bu yoldan **çıkarıldı** — her iş zaten
  kullanıcının kendi Colab'ında koşuyor, paylaşılan bir sunucu yok.

**(1)(2)(3) NE YAPILDI — 23 Aralık 2026**
* **Dosyadan yükleme** (`docs/hesapla-dosya.js`, yeni): `.smi`, `.txt`,
  `.csv`, `.tsv`, `.sdf` ve bunların `.gz` / `.zip` sıkıştırılmışı. ZIP
  okuyucu elle yazıldı (merkezi dizin + `DecompressionStream`), dış
  kütüphane eklenmedi. Modül bilerek **ayrı**: ağ isteği yapmaz, anahtara
  dokunmaz, ekrana yazmaz — testler bunu denetliyor.
  **SDF SINIRI, SAKLANMIYOR:** tarayıcıda RDKit yok, bu yüzden SDF'in
  *atom bloğu* okunamıyor; yalnızca *veri alanlarındaki* hazır SMILES
  okunuyor. Alan yoksa sayfa sebebini açıkça söylüyor.
* **Hazır deneme kütüphanesi:** `ornek_kutuphaneler/` içindekiler
  `docs/ornek_kutuphaneler/` altına kopyalandı (GitHub Pages yalnızca
  `docs/`i yayınlıyor, CSP de `connect-src 'self'` diyor). Kopya **elle
  tutulmuyor**: `src/hesapla_hedef_listesi.py --yaz` kopyalıyor, test bayt
  bayt karşılaştırıyor. **LİSANS:** CMNPD verisi CC BY-NC-SA 4.0, ticari
  kullanım yasak; sayfa bunu ve `KAYNAK.json` künyesini gösteriyor.
* **Atlanan satırların NEDENİ:** eskiden yalnızca ilki görünüyordu, şimdi
  hepsi açılır bir listede satır numarasıyla duruyor.
* **"Ne olacak?" kutusu:** hangi kapı ve **neden** (katalogdan, gerekçesiyle
  ve kaynağıyla), ölçülen geçme oranına göre kaç molekülün eleneceği,
  tahmini süre ve bu sürenin **nerede ölçüldüğü**, hiçbir molekülü
  kaybetmeyen etiketler, ilk koşumdaki indirme (A29), Colab'ın neyi garanti
  etmediği (A40 madde 6), yan hedef taraması kapalıysa bunun "yan etkisi
  yok" demek olmadığı. Sayılar **elle yazılmadı**: `config.py`'den
  (`KAPI_GECME_ORANI`, `YERLESTIRME_SANIYE_PER_LIGAND`) katalog JSON'una,
  oradan sayfaya geliyor.
* **Adım adım sade izleme:** sade adım tablosu `app/arayuz.py` içinden
  `src/sade_adimlar.py`'ye taşındı (orada olduğu için yalnızca Gradio
  görüyordu) ve düzgün Türkçeye çevrildi; katalog JSON'una yazılıyor; sayfa
  sekiz adımı baştan gösteriyor, biteni ✓, çalışanı ▶ ile işaretliyor.
  Numaralar ve teknik adlar **silinmedi**, "Teknik ayrıntı" satırında.
  Test, listenin işçinin gerçek `ASAMALAR` tablosuyla aynı olduğunu
  denetliyor.
* **Derinlik (hızlı/tam) sayfaya geldi ve ANLAMI DEĞİŞTİ.** Gradio'da
  "Hızlı/Tam" *sunucu kuyruğuyla* ilgiliydi; paylaşılan sunucu kalmadığı
  için burada **kısa prova / tam koşum** demek. Bir KUSUR da buradan çıktı:
  derinlik yalnızca defterdeki kutudaydı ve **varsayılanı `True`** idi —
  yani sayfadan iş bırakan herkes, haberi olmadan bir **prova**
  koşturuyordu (exhaustiveness 4, model 5 tur, kütüphane 300 moleküle
  kırpık). Artık sayfa söylüyor, sayfa kazanıyor, çelişirse uyarı yazılıyor
  ve prova koşumunda özete "bu bilimsel bir sıralama değildir" uyarısı
  giriyor. İş biçimine `hizli_mod` eklendi; **sürüm artmadı**, çünkü alan
  isteğe bağlı (gerekçesi `sunucu/IS_BICIMI.md`'de).
* **ÖLÇÜLEN:** sayfa gerçek bir tarayıcıda açıldı ve denendi — hazır
  kütüphane (50 molekül), `.zip` ve `.gz` içinden CSV, SMILES alanı olmayan
  SDF'in açık hata mesajı, bozuk satırların listesi, "Ne olacak?" kutusunun
  iki kipteki metni ve adım listesinin ✓/▶ işaretleri. **ÖLÇÜLMEYEN:** bu
  yol hâlâ gerçek Cloudflare'a ve gerçek Colab'a karşı denenmedi; sunucu
  dağıtılmadığı için iş bırakma adımı çalışmıyor.
  **Tam paket:** 31 süit, **3163 denetim**, hepsi geçti, atlanan yok.

**KALAN (4)(5)(6) — hâlâ açık.** Aşağıdaki tablolarda "YOK" yazan ve
yukarıda sayılmayan her satır duruyor. Bunların çoğu iş biçiminin ve
`src/is_isci.py`'nin genişlemesini ister.

**Şikâyet (Arat):** A56 ile Gradio kullanıcı yolundan kalktı, ama aylardır
arayüze ve gradio.live deneyimine yapılan geliştirmeler yeni sayfaya
taşınmadı. Yeni sayfada dosyayla molekül bile yüklenemiyor. **Kullanıcının
gördüğü deneyim geriye gitti.** A18/A33'ün "herkes aynı, sade ama ayrıntılı
deneyimi yaşar" ilkesi yeni yolda sağlanmıyor.

**Nasıl çıkarıldı:** `app/arayuz.py` içindeki bileşenler (sekme, kutu, düğme)
tek tek sayıldı ve `docs/hesapla.html` ile karşılaştırıldı. Bu bir
ENVANTERDİR: her satırın yeni yolda ne kadar karşılığı olacağını kod
oturumu belirleyecek. **Önemli kısıt:** işçiye giden girdinin biçimi bugün
yalnızca `{hedef, ligandlar:[{ad,smiles}], yan_hedefler}` (bkz.
`sunucu/IS_BICIMI.md`); aşağıdaki "ayar" türü özelliklerin çoğu önce bu
biçimin ve `src/is_isci.py`'nin genişletilmesini ister, yani yalnızca sayfa
işi değil. Genişletirken A43'ün güvenlik ilkesi korunacak: işçiye KOD değil
VERİ gider ve işçi her alanı izin listesine karşı doğrular.

Sütunlar: **YENİDE VAR MI?** = `hesapla.html`'de bugün var mı.

**1. Molekül girişi (A33 madde 2: "dosya yükle / yapıştır / hazır kütüphane")**
| Özellik (Gradio'da vardı) | Yeni sayfada |
|---|---|
| Molekül DOSYASI yükleme: SDF, CSV, TSV, SMI, TXT, sıkıştırılmış (.gz, .zip) | **GELDİ** (23 Ara; SDF'te yalnızca SMILES *alanı* okunur, atom bloğu okunamaz — sayfa söylüyor) |
| Hazır denizel örnek kütüphane ("Hazır deneme kütüphanesi", örnek seç, "Bunu kullan") | **GELDİ** (23 Ara; 10/50/250/1000, CMNPD lisansı sayfada) |
| Kaç molekül geldiği ve hangi kipe düştüğünün sade cümleyle yazılması; dosya sınırı metni | **GELDİ** (23 Ara; sayaç + dosya durumu + "Ne olacak?" kutusunda kaç tanesinin eleneceği) |
| Geçersiz satırların nedeninin gösterilmesi | **GELDİ** (23 Ara; her satır numarasıyla açılır listede. Asıl RDKit doğrulaması hâlâ işçide ve iş bitince görünür) |

**2. Hedef (A33 madde 1, A27, A49)**
| Özellik | Yeni sayfada |
|---|---|
| Hedef seç + "Glioblastomadaki rolü" (kaynaklı) | VAR |
| "Daha fazla bilgi — hedef ne demek" açıklaması | YOK |
| "Listede olmayan bir protein ekle" (ad, gen, ChEMBL, PDB, rol, tam ad) ve "Doğrula ve ekle" (A27) | **GELDİ** (24 Ara; aynı doğrulama: `hedefler.formdan()`) |
| Referans ilaç (ad, SMILES, ChEMBL) girişi | **GELDİ** (24 Ara; "Daha fazla" bölümünde, SMILES RDKit'le okunur) |
| Glioblastomadaki rol metni + kaynak girişi (kendi hedefin için) | **GELDİ** (24 Ara; kaynaksız rol REDDEDİLİR) |
| Hedef tanımını .json dosyasından yükleme | **GELMEYECEK** (24 Ara; bilerek: işçinin dışarıdan gelen bir dosya/yol açması "işe kod değil veri gelir" kuralını delerdi. Aynı alanlar formda var) |
| Yan etki hedefi seçimi (kaydet / varsayılana dön / tazele, A49) | VAR (seçim); kaydetme ve varsayılana dönüş farklı çalışıyor |
| Aynı anda birden çok hedefi seçip tek tabloda görmek (A33 madde 2) | YOK (Gradio'da da yoktu, açık madde) |

**3. Başlamadan önce ve ayarlar**
| Özellik | Yeni sayfada |
|---|---|
| **"Ne olacak?" kutusu** (A33 madde 3): tahmini süre, ilk kurulumda inecek veri (A29), hangi kapı çalışacak ve neden, kaç molekül elenebilir/etiketlenir | **GELDİ** (23 Ara; sayılar config'den tek kaynakla) |
| Bilimsel ayarlar: eşik, en iyi N, süre sınırı, kural/eğitim/konformer onay kutuları | **YOK** (işçiye gidecek alan da yok). 25 Aralık: hangi testlerin koşacağı seçimi **A69'da yapıldı** (kapı, dokuz ADMET uç noktası, ilaç benzerliği etiketleri; gelişmiş bölüm, varsayılan kapalı); eşik/en iyi N/süre sınırı hâlâ açık |
| "Koşu hangi adımlardan geçecek?" ve "Tek tek adım seç" (ileri düzey) | **YOK** (25 Aralık: A68'de açıldı, Arat istedi) |
| Hızlı / Tam kip | **GELDİ** (23 Ara, Arat "kalsın" dedi). Anlamı değişti: paylaşılan sunucu olmadığı için artık **kısa prova / tam koşum** |
| Kısa prova ("duman testi") | **GELDİ** (23 Ara; yukarıdaki "Hızlı" tam olarak budur) |
| "Kaldığı yerden devam et" | **YOK** (A40'ın özü) |
| Çalışma alanı (çok kullanıcı) | **GEREKMİYOR** (23 Ara, Arat'ın kararı): her iş zaten kendi Colab'ında, paylaşılan sunucu yok |

**4. İzleme**
| Özellik | Yeni sayfada |
|---|---|
| Sade adlı adım listesi ("Beyne geçebilir mi?", "Hedefe yerleştirme"…) ve her adımın altında 1-2 cümle açıklama (A33 madde 5) | **GELDİ** (23 Ara; sekiz adım, biten ✓ çalışan ▶, teknik ad da duruyor) |
| Hatırlatma kartı (`hatirlatma_karti`) | **YOK** |
| Teknik günlük ve doğrulama satırları (kapalı bölümde) | **YOK** |
| Durdur | VAR (İptal) |
| GPU yok uyarısı arayüzün en üstünde | Hâlâ yalnızca defterde. (Sayfa GPU'yu göremez: ekran kartını işçi, Colab'da bulur — bu satır ancak işçinin ilk ilerleme notuyla gelebilir.) |

**5. Sonuçlar**
| Özellik | Yeni sayfada |
|---|---|
| Aşama durum tablosu | **YOK** (ilerleme çubuğu ve adım listesi var; aşama aşama "şu bitti/şu kaldı" tablosu yok) |
| Tablo seçici (ilk 10 öncü aday, öteki tablolar) | ~~YOK~~ **VAR** (24 Aralık): paketteki `results/*.csv`'lerin hepsi açılır listede |
| Tablo sütunları: `bbb_prob`, `bbb_yakinlik` (A44), `key_residue_hits`, `smiles`… | ~~Belirsiz~~ **ÖLÇÜLDÜ, VAR** (24 Aralık): 39 sütunun hepsi, `site/veri.json`'un kendi Türkçe başlıklarıyla |
| Sonuç paketi (tablolar, pozlar, rapor) indirme | ~~Kısmen~~ **İçeriği ÖLÇÜLDÜ** (24 Aralık): `site/`, `results/`, `logs/`, `figures/` — pozlar (`docking/`) pakette YOK |
| **Devam paketi** (sonuç + ara dosyalar) indirme/yükleme; **devam kodu** ile sunucuya bırakıp getirme/silme (A40) | ~~YOK~~ **VAR** (24 Aralık): işçi her aşamadan sonra şifreli bir devam paketi bırakıyor, aynı eşleştirme dizesiyle açılan yeni Colab kaldığı aşamadan sürüyor. Ayrı bir devam kodu yok — dizenin kendisi o. **Sunucu 24 Aralık'ta dağıtıldı; canlıda ölçüldü** |
| Kısmi sonuç indirme; kendiliğinden indirme | **YOK** |
| İlk 10 adayın rapor metni | ~~YOK~~ **KISMEN VAR** (24 Aralık): tablo ilk 10'u sıralı gösteriyor ve ★ ile referanstan iyi olanları işaretliyor; düzyazı rapor metni yok |
| "Sonuç sayfam" (kendi `index.html`'ini görme/indirme) | ~~YOK~~ **VAR, ama BAŞKA BİÇİMDE** (24 Aralık): paketteki HTML gösterilmiyor, sayfa raporu `site/veri.json`'dan KENDİ koduyla çiziyor — gerekçe aşağıda |
| **3B poz görüntüleyici** (en iyi poz + kilit cep rezidüleri) | **YOK** — ve yalnızca sayfa işi değil: pozlar sonuç paketine hiç girmiyor (`PAKET_KLASORLERI`'nde `docking/` yok), önce işçinin değişmesi gerekir |
| **Çapraz hedef:** polifarmakoloji kesişimi, yan hedef (off-target) işaretli adaylar | ~~YOK~~ **VAR** (24 Aralık): ⚠ işareti, "yan etki uyarısı olanları gizle" süzgeci, künyede hangi yan hedeflere bakıldığı |
| **Grafikler** sekmesi | ~~YOK~~ **VAR** (24 Aralık): paketteki `site/figures/*.png`'lerin hepsi |
| "Nasıl çalışıyor" sekmesi ve model durumu (BBB künyesi: kaynak, eğitim seti, başarı, A44) | ~~YOK~~ **VAR** (24 Aralık): "Bu koşum nasıl yapıldı" künye tablosunda — BBB modelinin kaynağı, eğitim seti, bölme biçimi, ROC-AUC ve eşiği; ayrıca redocking, referans ilaç, konsensüs bileşenleri, GNINA atlandıysa sebebi |

**(4) NE YAPILDI — 24 Aralık 2026 (sonuç ekranı)**

**En önemli karar: sonuçtan da KOD değil VERİ alıyoruz.**
Sonuç paketinde aşama 7'nin ürettiği `site/index.html` hazır duruyor:
yöntem metni, model künyeleri, ligand defteri, grafikler — hepsi içinde.
Onu bir çerçeveye (iframe) koymak en kolay yoldu ve **seçilmedi**. İki
sebep:

1. O HTML **sunucudan geliyor**. Şifreli geliyor ve anahtarı yalnızca
   kullanıcı biliyor, ama eşleştirme dizesini ele geçiren biri sonuç
   blobunu *değiştirebilir*. O zaman `onkosilico.me` adresinin altında,
   sayfanın ortasında, başkasının yazdığı bir HTML çalışırdı.
2. Betiksiz (sandbox) göstermek de işe yaramıyor: o sayfanın tablosunu
   JavaScript çiziyor, yani betiksiz çerçevede tablo **boş** çıkardı. Boş
   tablo bu projede daha önce üç kez "sonuç yok" diye okundu (kusur 35).

Bunun yerine sayfa raporu **kendi koduyla**, paketteki `site/veri.json`'dan
yeniden çiziyor. Bu, A43'ün *"işe KOD değil VERİ gider"* ilkesinin ters
yönü. Kaybedilen bilgi yok: `veri.json` 39 sütunu ve tam künyeyi (BBB model
kartı, ADMET kartları, referans ilaç, yan hedef, seçim kipi, redocking,
konsensüs bileşenleri) zaten taşıyor.

**Ekranda ne var:**
* **"Bu koşum nasıl yapıldı"** künye tablosu: hedef, ön eleme kapısı ve
  *neden o kapı*, kütüphane sayıları, redocking (atlandıysa "protokol
  doğrulanmadı" diye), referans ilaç, ML modeli, GNINA atlandıysa sebebi,
  sıralama ölçütü, konsensüs bileşenleri, yan hedef taraması, BBB model
  künyesi (kaynak, molekül sayısı, bölme biçimi, ROC-AUC, eşik).
* **Aday tablosu:** 39 sütunun hepsi, `veri.json`'un kendi Türkçe
  başlıklarıyla. ★ = referans ilaçtan iyi bağlanan, ⚠ = yan hedef uyarısı.
  Üç süzgeç: yalnızca referanstan iyiler, yan etki uyarılılarını gizle,
  arama (kimlik/iskelet/SMILES).
* **Grafikler:** paketteki `site/figures/*.png`'lerin hepsi.
* **Ham tablolar:** `results/*.csv`'lerin hepsi, açılır listeden seçilir.

**Yeni dosya:** `docs/hesapla-sonuc.js` — paketi açıp veriye çeviren saf
modül (ağ isteği yapmaz, anahtara dokunmaz, DOM'a yazmaz; çizim
`hesapla.js`'de ve her metin `textContent` ile yazılıyor).
`docs/hesapla-dosya.js`'deki ZIP okuyucu ikiye bölündü (`zip_dizini` +
`zip_ver`) ve yeni modül **onu kullanıyor**: ikinci bir ZIP okuyucu
yazsaydık biri sessizce eskirdi (A48'in dersi).

**CSP değişti:** `img-src blob:` eklendi — grafikler blob adresinden
görünüyor, `default-src 'none'` onları da engelliyordu. `data:` bilerek
verilmedi, `frame-src` hiç verilmedi (çerçeveye bir şey konmuyor).

**ÖLÇÜLENLER (24 Aralık).** Bu sefer gerçek bir tarayıcıda gerçek bir
sonuç paketiyle ölçüldü — yerel Worker + işçi taklidi + **gerçek EGFR
çıktıları** (766 KB'lık paket: `site/veri.json`, 10 grafik, 2 tablo):

| Ne | Sonuç |
|---|---|
| Künye tablosu | 14 satır çizildi |
| Aday tablosu | 21 satır × 40 sütun, Türkçe başlıklarla |
| "Yalnızca referanstan iyiler" süzgeci | 21 → 5 satır; ★ işaretleriyle tutarlı |
| Arama | "CMNPD" → 20, "erlotinib" → 1, SMILES parçası → 11 |
| Grafikler | 10 PNG, hepsi gerçekten yüklendi (1330×554 vb.) |
| Ham tablo seçici | 2 tablo; tırnaklı SMILES (`C(=O),N`) bozulmadan okundu |
| CSP | `blob:` resim YÜKLENDİ; dış adres ve `data:` ENGELLENDİ |
| Tarayıcı konsolu | yeni hata yok |

**Bakarak bulunan iki kusur, düzeltildi:**
1. **40 sütunlu tablo okunmuyordu.** Tarayıcı tabloyu sayfa genişliğine
   sıkıştırıyor, başlıklar harf harf alt alta diziliyordu. Hiçbir şey
   çökmediği için yalnızca *bakarak* görülür. `white-space:nowrap` +
   yatay kaydırma ile düzeldi (tablo 1161 px'den 8779 px'e çıktı, sarmalayıcı
   kaydırıyor).
2. Süzgeç ayraçları (`·`) sarınca kendi satırlarına düşüp boş nokta gibi
   görünüyordu; ayraçlar kaldırıldı, süzgeçler `flex` ile dizildi.

**NE ÖLÇÜLMEDİ:** gerçek Colab'da koşan gerçek bir işçinin bıraktığı paket.
Buradaki paket gerçek EGFR çıktılarından elle kuruldu; tarama koşmadı.
Uçtan uca deneme hâlâ yapılmadı, ÖNİZLEME uyarıları duruyor.

**(4)'ten GERİYE KALAN:** 3B poz görüntüleyici. Bu yalnızca sayfa işi
değil: en iyi pozlar (`docking/`) sonuç paketine hiç girmiyor
(`src/is_isci.py`, `PAKET_KLASORLERI = ("site", "results", "logs",
"figures")`). Önce işçinin o üç küçük dosyayı (en iyi pozlar SDF,
yerleştirme kutusu, temizlenmiş reseptör) pakete koyması, sonra sayfaya
bir görüntüleyici gerekir. Paket büyür. **Arat'a sorulacak** (düz
oturumda): poz görüntüleyici gelsin mi, paketin büyümesi pahasına?

**(5) NE YAPILDI — 24 Aralık 2026 (devam paketi / devam kodu, A40 madde 8-c)**

**Sorun:** ücretsiz Colab oturumu uyarısız kapanabiliyor. Bugüne kadar
kapanırsa **bütün iş baştan koşuyordu**; en uzun adım olan yerleştirme tek
başına saatler sürüyor.

**Çözüm:** işçi her aşamadan sonra sunucuya küçük, **şifreli** bir devam
paketi bırakıyor. Aynı eşleştirme dizesiyle açılan yeni bir Colab onu
indirip açıyor ve kaldığı aşamadan sürüyor.

**Devam kodu ayrı bir şey DEĞİL.** A40/8-c kısa bir "devam kodu"
öngörüyordu; bu yolda o kod zaten elde: eşleştirme dizesinin kendisi. İş
zaten sunucuda 7 gün duruyor. İkinci bir kod üretmek, kullanıcıya
ezberlenecek ikinci bir sır vermek olurdu.

**Neden sunucu (Drive ya da indirme değil).** A40 madde 8 üç katman
sayıyor ve 8-c'yi *"kullanıcıdan hiç izin istemez"* diye tarif ediyor.
Drive her oturumda izin penceresi açar; tarayıcıdan indirme sekmenin açık
kalmasını ister. Sunucu yolu kullanıcıdan hiçbir şey istemiyor. A41 bunu
zaten "Karar verildi" diye yazmıştı; engel Cloudflare hesabının
olmamasıydı, o da 24 Aralık'ta aşıldı.

**ÖLÇÜLEN BOYUT — tasarımı bu değiştirdi.** Gerçek koşum ağaçlarında
devam paketi 9–11 MB zip çıkıyordu. İçine bakınca `docking/` klasörünün
%94'ünün iki alt klasör olduğu görüldü: `plip/` (19 MB) ve `complexes/`
(10 MB). İkisi de **aşama 5'in ürettiği** şeyler — `05_rescoring.py`
`docking_poses_best.sdf`'i okuyup onları yazıyor, yani devam etmek için
gerekmiyorlar. Pahalı olan yerleştirmenin kendi çıktısı (`poses/` + en iyi
pozlar SDF'i) yalnızca ~1 MB. İkisi çıkarılınca:

| hedef | tam paket | yalın paket |
|---|---|---|
| egfr | 9,2 MB | **3,8 MB** |
| ache | 11,1 MB | **3,5 MB** |
| maob | 10,9 MB | **3,4 MB** |

`interim/` **bilerek tam tutuldu.** İçinin çoğu (ChEMBL etkinlik verisi,
ADMET eğitim kümeleri) herkes için aynı ve yeniden indirilebilir, yani
atmak cazipti; atılmadı, çünkü hangi aşamanın hangi ara dosyayı istediği
`ASAMA_GIRDILERI`'nin kapsamadığı yerlerde de olabilir ve eksik bir dosya
devamı **sessizce kıran** bir hata olurdu. Sıkışınca ~2 MB; kazanç riske
değmiyor. `docking/yarim/` (kısmi kayıtlar) da **pakette** — yarım kalan
aşamanın yarısı da korunuyor.

**Ne yazıldı:**
* `sunucu/semalar/003_devam.sql` — `ara_boyut` sütunu.
* `sunucu/src/is.js` — yeni `ara` blob'u (tavan 20 MB). **Yazan da okuyan
  da işçi:** sayfanın devam paketine ihtiyacı yok, en az yetki ilkesi.
  Yolda bir **tek kaynak kusuru** düzeltildi: bir işin toplam boyutu üç
  ayrı yerde elle toplanıyordu (`girdi + ozet + sonuc`); dördüncüsü
  eklenirken biri unutulsaydı tavan sessizce yanlış sayardı. Artık
  `toplam_boyut()` BLOB tablosundan türetiyor (A48'in dersi).
* `src/devam_paketi.py` — yeni `"kosum"` kapsamı. Zip'i yine `paket_yap`
  kuruyor; işçi ikinci bir kopya yazmıyor.
* `src/is_isci.py` — `devam_paketi_yaz` / `devam_paketi_al`; aşama
  döngüsü bitmiş aşamaları atlıyor. **Hangi aşamadan sürüleceği DİSKE
  bakılarak** bulunuyor, paketin kendi iddiasına göre değil: paket "aşama
  4 bitti" dese bile dosyalar yoksa oradan devam etmek sessizce çökerdi.
* `sunucu/test/sahte_ortam.mjs` — şemalar artık **klasörden** okunuyor.
  Elle yazılmış bir listeydi ve 003 eklenince güncellenmesi unutulabilirdi;
  o zaman testler eksik bir şemaya karşı koşup "geçti" derdi.
* Sayfanın gizlilik bölümü ve `notebooks/BASLA.ipynb` — kullanıcıya ne
  olduğu yazıldı (A40'ın kuralı: gizlilik metni olmadan açılmaz).

**Hata işi düşürmez.** Devam paketi bir kolaylık: yazılamazsa tarama aynen
sürer, yalnızca kapanma hâlinde baştan başlanır. Saatlerce koşan bir işi
bir yedekleme hatası yüzünden öldürmek yanlış olurdu. Sessiz de kalmıyor:
sebep hem ekrana hem `ozet.uyarilar`'a yazılıyor. Başka bir hedefin paketi
**sessizce kullanılmıyor**.

**ÖLÇÜLDÜ (gerçek Worker koduna karşı, gerçek HTTP üzerinden):** çalışma
ağacı kuruldu → paket bırakıldı → sunucudaki baytların **düz zip olmadığı**
(şifreli) görüldü → ağaç **silindi** → yeni bir işçi paketi indirip açtı →
dosyalar geri geldi → devam edilecek aşama diskten doğru bulundu. Ayrıca:
ağır `plip/` ve `complexes/` pakete girmedi, kısmi kayıtlar ve pozlar
girdi, başka hedefin paketi reddedildi ve sebebi yazıldı, paket yokken
çökmedi. `test_is_kuyrugu.py` 183 → 210, Worker süiti 93 → 103.

**NE ÖLÇÜLMEDİ:** gerçek Colab'da oturumu bilerek kapatıp devam etme.
A40'ın kendi kuralı bunu istiyor ("Gerçek doğrulama Arat'ın Colab'ında:
oturumu bilerek kapatıp devam etmenin çalıştığı denenmeden madde
kapanmaz"), bu yüzden **A40 kapanmadı**.

**DAĞITILDI — aynı gün, canlı sunucuda ölçüldü.** Şema 003 canlı D1'e
uygulandı ve Worker dağıtıldı (sürüm `655db08e`). Uçtan uca ölçüm: iş
açıldı (yanıtta `tavanlar.ara: 20000000`), 64 baytlık `ara` paketi yazıldı
(HTTP 200), künye `ara_boyut: 64` döndü — **yeni D1 sütunu gerçekten
yazılıyor** —, paket birebir aynı baytlarla geri indi, sayfanın yazma
belirteciyle okunmak istenince **403** geldi (paketi yalnızca işçi
okuyabiliyor), iş silindi, ardından 404. Canlı sunucuda kalıntı
bırakılmadı. Dağıtımın iki tuzağı C. KAYIT'ta yazılı: komutlar `sunucu/`
klasöründe koşar (depo kökünde `wrangler` alakasız yeni bir Worker kurmayı
öneriyor) ve `npx` bu bilgisayarın PowerShell'inde engelli.

**(6) NE YAPILDI — 24 Aralık 2026 (A27'nin sayfa karşılığı).**
Sayfaya "Listede olmayan bir reseptör ekle" formu geldi: kısa ad, ChEMBL
kimliği, PDB kimliği, gen, tam ad, "bu hedef beyinle ilgili" kutusu,
glioblastomadaki rol + kaynağı; "Daha fazla" içinde ko-kristal ligandın HET
kodu, zincir ve referans ilaç (ad, SMILES, ChEMBL). "Doğrula ve ekle"
deyince hedef seçicinin sonuna **"kendi eklediğin hedef (doğrulanmamış)"**
etiketiyle ekleniyor ve seçiliyor; "Ne olacak?" kutusu da onu anlatıyor
(hangi kapı çalışacak ve **neden**: "bu hedefi beyinle ilgili olarak sen
işaretledin").

**Sınır delinmedi, ve bu ölçüldü.** İşe hâlâ **kod değil veri** geliyor:
giden şey bir yol, dosya ya da adres değil, yalnızca kimlik ve metin.
Doğrulamayı işçi kendi yazmıyor — `hedefler.formdan()` çağırıyor, yani
komut satırındaki `--hedef hedefim.json` yolunun kullandığı **aynı**
doğrulama (`Hedef.dogrula`). Ayrı bir doğrulama yazılsaydı iki yol farklı
şeyleri kabul ederdi; biri ötekinde reddedilen bir tanımı "eklendi" diye
gösterirdi. Doğrulanan tanımı **işçi kendi** çalışma klasörüne yazıyor
(`<kök>/ozel_hedefler/<anahtar>.json`) ve aşamalara onun yolunu veriyor.
İndirme adresini de kullanıcı değil projenin kendi kodu kuruyor
(`https://files.rcsb.org/download/<PDB>.pdb` kalıbı sabit). ÖLÇÜLDÜ:
`hedef` alanına `/etc/passwd`, `../../hedefim.json`, `C:\x\h.json`,
`hedefim.json` ve `CHEMBL279/4ASD` konunca hepsi reddedildi; `ozel_hedef`
**ile birlikte** gönderilen `../../kotu` da reddedildi (anahtar bir klasör
adı olduğu için `^[a-z0-9][a-z0-9_-]{0,31}$` kalıbına uymak zorunda).
`chembl_id` alanına `CHEMBL; rm -rf /`, `http://kotu/x`, `pdb_id` alanına
`../x` konunca da reddedildi. Tanınmayan alan (`pdb_url`, `komut`) sessizce
atılmıyor, "tanınmadı" diye uyarıya yazılıyor.

**Kendi kodumda bir kusur bulundu ve düzeltildi.** Kısa addan üretilen
klasör adı, `"Çöğüşİı"` için `cogusi-i` çıkıyordu. Sebebi: JavaScript'te
`"İ".toLowerCase()` tek harf değil, `i` + U+0307 (birleşen nokta) veriyor;
o nokta harf/rakam olmadığı için tireye dönüyordu. Artık noktalı/noktasız
i'ler **küçültmeden önce** çevriliyor, kalan işaretler NFD ile ayrılıp
atılıyor. Üretilen her anahtarın işçinin kalıbına uyduğu 10 ayrı adla
ölçüldü.

**Dürüstlük.** Katalogdaki 14 hedefin yerleştirme protokolü redocking ile
doğrulanmıştır; kullanıcının eklediğininki **doğrulanmadı**. Bu formun
başında, seçicinin etiketinde, hedef uyarı kartında ve `ozet.uyarilar`
içinde yazılı; aşama 4 redocking denetimini geçemezse koşum **durur**.
Kaynaksız rol **reddediliyor** (kaynağı gösterilmeyen cümle raporda
literatür gibi görünür); kimlik verilip SMILES verilmeyen referans ilaç da
reddediliyor (yapısı olmayan kimlik tek başına kıyas eşiği üretmez).
Katalogdaki bir anahtarla çakışan ad **üstüne yazmıyor**, reddediliyor.
Gizlilik bölümüne yeni bir madde girdi: kimlikler de şifreleniyor ama
*senin işçin* ChEMBL ve RCSB'ye bu kimliklerle gidiyor, yani hangi hedefe
baktığın **o iki siteye** görünüyor (katalog hedeflerinde de böyle).

**Yeni dosya: `docs/hesapla-hedef.js`.** Doğrulama `hesapla.js` içinde
bırakılmadı, çünkü o dosya tepe seviyesinde `location`a dokunuyor ve
Node'da import edilemiyor — orada kalsaydı yalnızca "şu dize kaynakta var
mı" diye bakılabilirdi, kusur 16'nın dersi tam olarak bu. Ayrı, saf bir
modül olarak **gerçekten koşturuluyor**: `sunucu/test/ozel_hedef.test.mjs`,
58 denetim. `tests/test_is_kuyrugu.py` 210 → 240 (formdaki her kutunun JS'te
gerçekten okunduğu, sayfanın bir adres kutusu sunmadığı, kalıpların
`hedefler.py` ile birebir aynı olduğu, sayfanın ürettiği alanların işçinin
izin listesinin içinde kaldığı dahil). **UÇTAN UCA ÖLÇÜLDÜ:** gerçek
tarayıcıda form dolduruldu → iş bırakıldı → yerel Worker'a gitti →
Python'da çözüldü → işçi doğrulaması geçti → işçi tanım dosyasını kendi
kökünde yazdı → `hedefler.coz` o dosyadan hedefi okudu → PDB adresi
`https://files.rcsb.org/download/2O3P.pdb` olarak **projenin kendi
kalıbından** kuruldu. Tam paket: 31 süit, **3261 denetim**, 0 kaldı.

**NE ÖLÇÜLMEDİ:** kendi eklenen bir hedefte gerçek bir tarama (ChEMBL/PDB
indirme, redocking denetimi). Bunun için gerçek bir Colab koşumu gerekiyor;
uçtan uca deneme (A40'ın açık kalan maddesi) hâlâ yapılmadı.

**Kapsam notu:** bu liste Gradio'daki HER bileşeni kapsıyor; hepsinin geri
gelmesi gerekmeyebilir (örn. çalışma alanı, hızlı/tam kip sunucu bütçesine
bağlı). Kod oturumu işe başlamadan **her satır için Arat'a sorsun**
("geri gelsin / gerekmiyor"), bu tabloyu kararlarla güncellesin. Öncelik
önerisi (Arat onaylasın): önce (1) dosya yükleme + hazır kütüphane,
(2) "Ne olacak?" kutusu, (3) adım adım sade izleme, (4) sonuçlarda tablo
seçici + 3B poz + çapraz hedef + grafikler, (5) devam paketi/kodu (A40),
(6) kendi hedefini ekleme.

### A58. SİTE NEDEN ÇALIŞMIYOR: SUNUCU DAĞITILMADI + İŞÇİ KİMLİKSİZ İSTEK ATIYOR — KAPANDI (24 Aralık 2026) — YÜKSEK

**İKİ ENGEL DE KALKTI.**

**Engel 1 — Arat dağıttı (24 Aralık).** Şema 002 gerçek D1'e kuruldu
(2 sorgu, 4 satır), Worker dağıtıldı (sürüm `54abe2e6`). Doğrulandı:
`/v1/durum` artık `is_kuyrugu` alanını döndürüyor — `sifreli: true`,
`aktif_is_tavani: 1000`, `aktif_is_sayisi: 0`. Sunucu boş: 0 oturum,
0 bayt, 8 GiB tavanın %0'ı.

**Engel 2 — kimlik kondu, ve VARSAYIM DEĞİLMİŞ: ölçüldü.** Aynı uca iki
istek atıldı: kimliksiz (`Python-urllib/3.x`) → **HTTP 403 Forbidden**,
`OnkoSilico/1` ile → **HTTP 200**. Sonra işçinin **kendi kodu**
(`is_isci.Sunucu.yoklama()`) gerçek sunucuya karşı koştu — olmayan bir iş
koduyla, yani sunucuda hiçbir şey oluşturmadan ve R2'ye tek bayt
yazmadan: **HTTP 404 "Bu iş kodu bulunamadı."** İstek Cloudflare'ı geçti.
Aynı uca kimliksiz atılan istek yine 403 verdi. Düzeltme olmasaydı işçi
Colab'da ilk istekte 403 alıp işi hiç bulamayacaktı.

**Engel 3 (küçük eksikler) — yapıldı:** `sema002` / `sema002-canli`
betikleri eklendi.

**HÂLÂ AÇIK OLAN, BU MADDENİN KONUSU DEĞİL:** uçtan uca deneme (gerçek
tarayıcıdan iş bırak → gerçek Colab'da koş → sonuç sayfaya dönsün). Bu
madde yalnızca **işin alınma tarafının** çalıştığını gösteriyor,
taramanın koştuğunu değil. Sayfalardaki ÖNİZLEME uyarıları KALIYOR.
Sıra: `A43_KALAN_ISLER.md` ve aşağıdaki 4. madde.

---

**24 Aralık, kod oturumu: 2. ve 3. maddeler YAPILDI.**
* **İşçiye kimlik başlığı kondu.** `src/is_isci.py` → `Sunucu._cagir()`
  artık her isteğe `user-agent` koyuyor. Değer **ikinci bir yere
  yazılmadı**: `sunucu_istemci.ISTEMCI_KIMLIGI`'den okunuyor (`OnkoSilico/1`),
  çünkü aynı değer iki dosyada ayrı dursaydı biri değişip öteki
  unutulurdu — A48'in dersi. Kimlikte proje adından başka hiçbir şey yok.
* **Test eklendi, metin araması değil ölçüm.** `tests/test_is_kuyrugu.py`
  E bölümüne 5 denetim: `urlopen` değiştirilip isteğin **kendisi**
  yakalanıyor ve başlığına bakılıyor (kusur 16'nın dersi: kaynakta metin
  aramak kendi satırına çarpar). Denetlenen dört şey: başlık var mı,
  Python'un varsayılanı değil mi, eski istemciyle **aynı tek kaynaktan**
  mı geliyor, içinde kişisel bilgi var mı. Süit **142 → 147 denetim**,
  hepsi geçti; gerçek yerel Worker'a karşı koşan F bölümü de yeni başlıkla
  sorunsuz geçti.
* **`sunucu/package.json`'a iki betik eklendi:** `sema002` (yerel) ve
  `sema002-canli` (gerçek D1). Eskiden yalnızca 001 kuruluyordu ve 002
  elle yazılmak zorundaydı.

O sırada ölçülemeyen şey — 403'ün gerçekten gidip gitmediği — **aynı gün
dağıtımdan sonra ölçüldü**, sonucu yukarıda. (Yerel `wrangler dev`
taklidinde Cloudflare'ın bot denetimi yok; kusur 41'i de yalnızca gerçek
dağıtım göstermişti.)

---

**Maddenin açılış hâli (kayıt için duruyor; o an sunucu dağıtılmamıştı):**

**Canlıda ölçüldü (24 Aralık, 00:30):**
* `https://onkosilico.me/hesapla.html` AÇILIYOR (sayfa yayında, üstünde
  "ÖNİZLEME" uyarısı var).
* `https://onkosilico-devam.onkosilico.workers.dev/v1/durum` cevabında
  **`is_kuyrugu` alanı YOK** ve `sifreli: false` (eski devam-kodu yolu). Yani
  yayındaki Worker, 21 Aralık'taki ESKİ sürüm: `/v1/is` uçları yüklenmedi.
  Sayfa "İşi oluştur"a basılınca sunucudan "böyle bir uç yok" alır.
* **Bu tek başına yolu kapatıyor.** Önce bu giderilmeden ne sayfa ne Colab
  defteri bir şey yapabilir.

**1. Engel — Arat'ın yapacağı (kod oturumu yapamaz; `wrangler` Arat'ın
bilgisayarında ve hesabında):** PowerShell'de, proje klasöründe:
```
cd C:\Users\Arat\Documents\denizel-tarama\sunucu
npm install
npx wrangler whoami
npx wrangler d1 execute onkosilico-devam --remote --file=semalar/002_is_kuyrugu.sql
npx wrangler deploy
```
`whoami` giriş yapılmadığını söylerse önce `npx wrangler login`. 21 Aralık'ta
yapılan giriş hâlâ geçerli olabilir. Doğrulama: tarayıcıda
`https://onkosilico-devam.onkosilico.workers.dev/v1/durum` açılınca cevapta
`"is_kuyrugu"` görünmeli. Sıra önemli: ÖNCE şema (002), SONRA `deploy`.
Maliyet notu: iş paketleri Arat'ın R2 kovasına gider; frenler (toplam 8 GB
tavan, iş başına tavanlar, 7 gün sonra silme) kodda var ama R2 aşımı
engellemez, faturalar.

Artık `npx wrangler d1 execute ...` yerine `npm run sema002-canli` de
diyebilirsin (betik 24 Aralık'ta eklendi); komut birebir aynı işi yapıyor.

**2. Büyük olasılıkla ikinci engel — YAPILDI (24 Aralık, kod oturumu):**
`src/is_isci.py` (işçi) sunucuya `urllib` ile istek atıyor ve
**User-Agent başlığını kendisi koymuyor.** DEVAM.md'deki **Kusur 41**: aynı
Worker'a Python'un varsayılan kimliği (`Python-urllib/3.x`) ile gelen HER
istek Cloudflare'dan **403 Forbidden** döndü, `curl` geçti; eski istemci
(`src/sunucu_istemci.py`) bu yüzden `ISTEMCI_KIMLIGI` koyuyor. İşçide bu
HENÜZ ÖLÇÜLMEDİ (sunucu yayında olmadığı için ölçülemedi), ama aynı Worker
ve aynı kütüphane: dağıtımdan sonra işçi ilk istekte 403 alıp işi hiç
bulamayabilir.
**→ Kimlik 24 Aralık'ta kondu** (yukarıdaki özete bak). Kalan tek şey:
dağıtımdan sonra gerçek sunucuya karşı bir istek atıp 403 gelmediğini
ölçmek.

**3. Küçük eksikler (kod oturumu):**
* ~~`sunucu/package.json`'a `sema002` / `sema002-canli` betikleri
  eklenmedi.~~ **YAPILDI (24 Aralık).**
* `GIZLILIK.md`/`DEVAM.md` dağıtım gerçekleşince "dağıtılmadı" ifadeleri
  güncellenecek; ana sayfa ve `hesapla.html`'deki ÖNİZLEME uyarıları
  uçtan uca deneme yapılana kadar KALSIN.

**4. Dağıtımdan sonra Arat'ın deneyeceği ilk uçtan uca sıra:** (a) `/v1/durum`
doğrula; (b) `hesapla.html`'de bir molekülle (hazır kütüphane) iş oluştur;
eşleştirme dizesini al; (c) `notebooks/BASLA.ipynb`'yi Colab'da aç, tek hücreyi
çalıştır, dizeyi gizli kutuya yapıştır; (d) sayfada ilerleme ve sonuç. Hangi
adımda takılırsa tam hata mesajını kod oturumuna ver.

### A59. COLAB YOLUNDA KULLANICI ZAHMETİNİ EN AZA İNDİR — KAPANDI: (1)(3)(4)(5) yapıldı, (2) ÖLÇÜLDÜ ve OLUMSUZ (24 Aralık 2026, Arat'ın kararı) — YÜKSEK

**Arat'ın kararı (24 Aralık, düz oturumda):** Colab yolunda KALINACAK
(hesaplamayı siteye/sunucuya taşımak şimdilik yok). **Amaç: kullanıcının işini
kolaylaştırmak, zorlaştırmak değil.** Bu yüzden şunlar **YAPILMAYACAK**:
* Kullanıcıdan Google hesabını siteye BAĞLAMASI (OAuth, "Google ile giriş").
* Drive izni, Drive'da klasör/defter açtırmak veya oluşturmak.
* Başka hiçbir hesap bağlama / klasör açma zorunluluğu.

**Değişmeyen gerçek (Colab'ın kendi kuralı):** bir defter dışarıdan
otomatik başlatılamaz; kullanıcı Colab'ı açıp ▶'ya BİR KEZ basmak zorunda.
Hedef bu iki adımın ötesindeki her sürtünmeyi silmek.

**Bugünkü akış (sürtünme noktaları):** siteden iş bırak → eşleştirme dizesini
al → Colab defterini elle bul/aç → ▶ → gizli kutuya dizeyi YAPIŞTIR.

**Yapılacaklar (kod oturumu, sırayla; her biri küçük ve ayrı ölçülsün):**
1. **"Colab'ı aç" düğmesi dizeyi panoya KOPYALASIN.** Sayfadaki tek düğme
   hem dizeyi kopyalar hem defteri yeni sekmede açar; kullanıcı Colab'da
   yalnızca ▶'ya basıp **Ctrl+V** yapar. (Hesap yok, izin yok. Pano erişimi
   kullanıcının tıklamasıyla izinli; tarayıcı reddederse mevcut "Kopyala"
   düğmesi yedek kalsın.)
2. **Dizeyi Colab'a bağlantıyla geçirmek MÜMKÜN MÜ — ÖNCE DENE, VARSAYMA.**
   Defterin adres çubuğundaki `#...` kısmını okuyabilip okuyamadığı
   BİLİNMİYOR (Colab çıktı alanı ayrı bir çerçevede çalışıyor, tarayıcı üst
   sayfanın adresini vermeyebilir). Arat'ın Colab hesabında küçük bir deney
   defteriyle denensin: `colab.research.google.com/github/.../BASLA.ipynb#KOD.ANAHTAR`
   açılınca hücre bu parçayı okuyabiliyor mu? Okuyorsa yapıştırma KALKAR.
   Okuyamıyorsa 1. maddeyle yetinilir; **Drive/OAuth yoluna GİDİLMEZ.**
   **Güvenlik:** `#` parçası sunucuya gitmez ama tarayıcı geçmişine yazılır;
   anahtarı adrese koymak gizlilik metnine açıkça yazılmalı.
3. **Sayfadaki yönlendirmeyi sadeleştir:** "Sırada ne var" metni tek satır ve
   numaralı olsun: ① Colab'ı aç (dize kopyalandı) ② ▶'ya bas ③ yapıştır
   (gerekiyorsa). Defter adı/yolu aranmasın.
4. **Defter tarafı:** gizli kutuya dize yapıştırılınca boşluk/satır sonu/
   tırnak gibi bozulmaları tolere et (bozuk yapıştırma ilk sürtünme olur);
   geçersizse neyin yanlış olduğunu sade Türkçeyle söyle. GPU yoksa,
   kurulum sürerken ne olacağını söyleme gibi mevcut iyileştirmeler korunur.
5. Sonuçta kullanıcı için adım sayısını Arat'a göster: "şu kadar tıklama +
   şu kadar yapıştırma" (önce/sonra).

**Bu maddede yapılmayacak:** sunucuda hesaplama, Kaggle/Actions, Drive
izni, hesap bağlama. Gerçek bir Colab'da uçtan uca deneme (A58 sonrası hâlâ
bekliyor) Arat'ın işi; 2. madde de onun Colab hesabında bir deney ister.

#### NE YAPILDI (24 Aralık 2026, kod oturumu) — (1)(3)(4)(5) BİTTİ

* **(1) BİTTİ.** `Colab'ı aç — dizeyi kopyalar` düğmesi hem panoya yazıyor hem
  defteri yeni sekmede açıyor; eski düğme `Yalnızca kopyala` adıyla yedek
  kaldı. Pano çağrısı ile sekme açma **aynı tıklamanın içinde, beklemeden**
  yapılıyor (`await`ten sonra tarayıcı sekmeyi engeller); bunu koruyan denetim
  var. Gerçek tarayıcıda basıldı: pano taklidiyle dizenin kendisi kopyalandı,
  pano reddedildiğinde yedek metin göründü ve defter yine açıldı.
  **Ölçülmeyen:** gerçek bir tarayıcıda panonun ÇALIŞTIĞI (Claude'un tarayıcı
  bölmesi `clipboard-write` iznini reddediyor).
* **(2) ARAT'TA — DENEY DEFTERİ HAZIR.** Dizeyi `#` ile adres satırından
  geçirmek hâlâ denenmedi (kod oturumu ölçemez), ama ölçümü yapan defter
  yazıldı: `notebooks/A59_ADRES_DENEYI.ipynb`. Hiçbir şey kurmaz, hiçbir
  yere bağlanmaz, Drive'a dokunmaz, gerçek anahtar kullanmaz; tarayıcıya
  sekiz soru sorup (`#` parçası üst sayfadan okunabiliyor mu?) cevabı yazar
  ve kendi hükmünü de kurar. Arat defteri girişindeki adresle (sonunda
  `#A59DENEME`) açıp ▶'ya basacak ve çıktıyı geri verecek. **`?` (sorgu)
  yolu ölçülse bile KULLANILMAYACAK:** o parça sunucuya gider, anahtarı
  oraya koymak A43'ün sözünü bozar. Ölçüm olumlu çıkarsa gizlilik metnine
  "anahtar tarayıcı geçmişine yazılır" satırı eklenmeden uygulanmaz.
* **(3) BİTTİ.** Yönlendirme paragraf olmaktan çıktı: ① Colab'ı aç ② ▶'ya bas
  ③ Ctrl+V. Defter adı/yolu aratılmıyor. Paragraftaki uyarılar silinmedi,
  altta küçük puntoyla duruyor.
* **(4) BİTTİ ve ÖLÇÜLDÜ.** Eski kod on kurtarılabilir yapıştırmadan
  **dördünü** reddediyordu (adresin tamamı, sondaki/baştaki/ikilenmiş nokta);
  kalan altısı (tırnak, satır sonu, boşluk, küçük harf, parantez) zaten
  çalışıyordu — bunu düzeltme diye yazmak yanlış olurdu. Yeni
  `eslestirme_duzelt()` dördünü de düzeltiyor; kurtarılamayan üç hâlde
  (nokta yok / fazla nokta / boş) sebebini sade Türkçeyle yazıyor. Kural
  **tek yerde** (`src/is_sifre.py`); defter onu içe aktarıyor, tarayıcı
  tarafı aynısını uyguluyor ve ikisinin aynı dizeleri kabul ettiği ölçülüyor.
  Anahtar hiçbir hata metnine girmiyor (ayrı denetim).
* **(5) BİTTİ.** Sayfadaki tıklama 2'den **1'e** indi; Colab'daki ▶, yapıştırma
  ve Enter aynı kaldı. Yani bir tıklama ve "paragrafın içinde doğru bağlantıyı
  bulma" işi eksildi. Yapıştırmayı tamamen kaldıracak olan (2) Arat'ta.

**Yolda düzeltilen iki yanlış cümle (defterde):** "bu yol henüz uçtan uca
denenmedi" (24 Aralık'ta koştu) ve "oturum kapanırsa iş baştan koşar"
(A57/5'ten sonra yanlış). **Sitedeki ÖNİZLEME cümlesine dokunulmadı:** o metni
`src/kapak.py` üretiyor ve kalkıp kalkmaması zaten Arat'ın kararı.

**Testler:** `tests/test_is_kuyrugu.py` D7, 35 denetim (268 → 303); tam paket
31 süit, 3324 denetim, 0 kaldı. **Ölçülmeyen:** yeni defterin gerçek bir
Colab'da koşması.

## B. KAPANANLAR

### A85. Giriş sayfasındaki büyük kabuk telefonda kesik görünüyordu — KAPANDI (28 Aralık 2026) — ORTA

- **Arat'ın bildirimi (28 Aralık, iki ekran görüntüsü):** telefonda "dev logo"nun
  alt yarısı düz bir çizgiyle bitiyor, sağ ucu ekranın dışında kalıyordu. İkinci
  görüntü telefonun "masaüstü sitesi" görünümüydü; orada da aynısı vardı ve
  kabuğun solunda büyük bir boşluk duruyordu.
- **Sebep:** `docs/site.css`, dar ekran kuralı. Çizim ekranın %92'si kadar
  genişti ama ekranın %56'sı kadar yüksek bir kutuya konmuştu; taşan kısım
  gizleniyordu ve çizim ayrıca sağa, ekranın dışına itiliyordu.
- **Yapılan:** (1) Telefonda kabuk bütün, ortada, başlığın üstünde; kapladığı
  yükseklik eskisiyle hemen hemen aynı, başlık ilk ekranda kalıyor. (2) Tablette
  ve "masaüstü sitesi" görünümünde (753-992 piksel) kabuk bilgisayardaki gibi
  yazının sağında duruyor, okunan adımın odaları orada da yanıyor. (3) 992
  pikselden geniş ekranda hiçbir şey değişmedi.
- **Ölçüm (yerel tarayıcı, 320-1600 piksel arası 18 genişlik, iki dil):** 36
  ölçümün hiçbirinde kabuk kesilmiyor, ekrandan taşmıyor, başlığın üstüne binmiyor.
- **Testler:** `tests/test_ana_sayfa.py` 117 → 119. İki yeni denetim eski biçim
  dosyasında HATA veriyor, yenisinde geçiyor.
- **Görülen, dokunulmayan (eski kusur, kabukla ilgisiz):** İngilizcede üst
  şeritteki "Screen your molecule" düğmesi, içerik alanı 356 pikselden darsa
  sayfayı en çok 18 piksel yana taşırıyor. Kabuk sayfadan silinince de aynı.
  360 piksellik telefon bu sınırın 4 piksel üstünde.
- **Ölçülmeyen:** gerçek telefon ve Safari.
- **Bağlantılı:** A80, A84.

### A64. Veber'in "ya da" dalı uygulanmıyordu — KAPANDI (26 Aralık 2026) — ORTA

- **Arat'ın kararı (26 Aralık):** "Veber makaledeki hâline gelir." Yani
  *dönebilen bağ ≤ 10 **ve** (TPSA ≤ 140 Å² **ya da** HBD+HBA ≤ 12)*.
- **Yapıldı:** `src/common.py` → `rule_flags()` artık iki dalı da uyguluyor;
  eşikler yine tek kaynaktan (`src/filtreler.py` → `VEBER`) okunuyor,
  `hbd_hba_toplam_max` artık gerçekten kullanılıyor.
- **ÖLÇÜLDÜ (26 Aralık, `input/CMNPD-birlesik-4269.sdf`, 4 268 okunabilir
  molekül, RDKit):** Veber tek başına **3 153 → 3 262** molekül geçiriyor
  (%73,88 → %76,43), yani beklenen **109 molekül geri geldi** (tam sayı
  tuttu). CNS dışı hedeflerin eleyen kapısı (Lipinski + Veber) **2 894 →
  2 967** (%67,81 → %69,52), yani kapıdan 73 molekül daha geçiyor.
- **GEVŞEME GİZLENMİYOR (kural 7):** yalnızca alternatif daldan geçen
  molekül `veber_alternatif_dal` sütununda işaretleniyor ve molekül başına
  filtre etiketine *"Veber:alternatif daldan gecti (TPSA>140, HBD+HBA<=12)"*
  diye çıkıyor. Böylece kapının neden açtığı satır satır görülüyor.
- **Güncellenen sayılar:** `src/config.py` → `KAPI_GECME_ORANI["veber"]`
  73.9 → 76.4; `src/filtreler.py` başındaki ölçüm tablosu; buradan türeyen
  `docs/hesapla-hedefler.json`.
- **Denetim:** `tests/test_filtreler.py`ye altı denetim eklendi — gerçek
  bir molekülle (CMNPD24316: TPSA 147,8; HBD 1 + HBA 11; dönebilen bağ 6)
  geçtiği, iki daldan da düşenin düşmeye devam ettiği, dönebilen bağın
  hâlâ "ve" ile bağlı olduğu ve işaretin yalnızca alternatif dalda
  konduğu ölçülüyor.
- **AÇIK KALAN, ARAT'TA:** yayındaki beş hedefin sonuçları bu değişiklikten
  ÖNCEKİ kapıyla koştu. Yeniden koşturup yayınlamak Arat'a kalıyor.
- **YAYINA NOT KONDU (26 Aralık, Arat istedi):** o beş sayfa ve ana sayfa
  artık üstte, sayılardan önce, dikkat kutusunda şunu yazıyor: sonuçlar
  26 Aralık'tan önceki kapıyla koştu, o gün Veber makaledeki hâline
  getirildi, ölçülen etki 109 molekül, aşağıdaki sayılar o 109 molekül
  elenmişken üretildi. **Not ŞABLONDA YOK ve olmamalı:** yeni koşumlar
  zaten yeni kapıyla koşuyor, notun orada anlamı kalmaz — sayfa yeniden
  yayınlanınca kendiliğinden kaybolur. Sebebi HTML yorumunda yazılı.
  İngilizcesi `src/sayfa_ingilizce.py`de; anahtar `s.a720e0036398adc3`,
  sözlükler `src/sayfa_dili.py --yaz` ile yeniden üretildi. ÖLÇÜLDÜ
  (yerel sunucu, gerçek tarayıcı): not altı sayfada da görünüyor, ana
  sayfada bir kez (beş hedefin hepsi için), dil düğmesi İngilizceye
  çevirince metin İngilizce geliyor, yana taşma 0.

### A76. Yayındaki sonuç sayfalarında İngilizce düğmesi yoktu — KAPANDI (26 Aralık 2026) — ORTA

- **Durum:** Bu iş A72 çeviri turlarında zaten yapılmış; madde yanlışlıkla
  açık kalmıştı. 26 Aralık'ta doğrulandı: `src/07_yayinla.py` sonuç
  sayfasını üretirken `dil-en.js` ve `dil.js`yi yüklüyor ve beş
  klasördeki `docs/<hedef>/sonuc.html` dosyalarının hepsinde iki betik
  de duruyor (ölçüldü). `tests/test_dil.py` ve `tests/test_sayfa_dili.py`
  bunu süit olarak zaten denetliyor.

### A77. Gövde yazı tipi 16 px'e çiviliydi — KAPANDI (26 Aralık 2026) — ORTA

- **Sorun:** Sayfalar yazı boyutunu `px` ile veriyordu. `px` kullanıcının
  tarayıcısındaki kök yazı boyutuna bakmaz; az gören biri tarayıcısında
  yazıyı büyüttüğünde sayfa büyümüyordu (WCAG 1.4.4).
- **Yapıldı:** Üretilen ve yayındaki bütün sayfalarda yazı boyutları `rem`e
  çevrildi (16 px tabanla birebir aynı görünüm: 15px→0.9375rem,
  26px→1.625rem, 13.5px→0.84375rem, …). Dokunulan yerler: `src/kapak.py`,
  `src/07_yayinla.py`, `app/sonuclar.py`, `docs/hesapla.html`,
  `docs/index.html` ve beş `docs/<hedef>/sonuc.html`. Toplam 173 bildirim.
- **ÖLÇÜLDÜ (26 Aralık, başsız tarayıcı):** kök yazı boyutu 24 px yapılınca
  gövde yazısı `docs/index.html`te 15 → **22,5 px**, başlık 26 → **39 px**,
  `docs/hesapla.html`te 16 → **24 px**. Önceden hiç değişmiyordu.
- **Yolda bulunan ve düzeltilen:** 320 px ekranda kök yazı 24 px yapılınca
  sayfa 29 px yana taşıyordu; sebebi süzgeç etiketinin
  (`label.suz`) `white-space: nowrap` olmasıydı — büyük yazıda satır
  kıramıyordu. `max-width: 100%` ile değiştirildi; ölçüm tekrarlandı,
  **taşma 0**.
- **Denetim:** `tests/test_tema.py`ye 19 denetim eklendi; artık bu on
  dosyada tek bir `px` yazı boyutu bile kalırsa süit düşüyor.

### A75. Sütun ve dosya adları "chemprop" diyordu — KAPANDI (26 Aralık 2026) — DÜŞÜK

- **Arat'ın kararı (26 Aralık):** (ii) seçeneği — tarafsız ada çevrilsin,
  eski adlı dosyaları okuyan geçiş desteği de eklensin, gerçek chemprop
  kütüphanesini çağıran kod yerinde kalsın.
- **Yapıldı:**
  - Sütun `chemprop_pred` → **`aktivite_tahmini`** (src, app ve testlerde
    53 yerde). Grafik `03_chemprop_parity.png` →
    **`03_aktivite_tahmini_parity.png`**.
  - **GEÇİŞ DESTEĞİ:** `src/common.py` içinde `ESKI_SUTUN_ADLARI` ve
    `eski_sutun_adlarini_cevir()`. CSV okuyan her yer (aşama 3, 4, 6, 7 ve
    `ligand_defteri.py`) bunu çağırıyor: eski adlı sütun varsa yeni ada
    çevriliyor, **dosya değişmiyor**, ve çevirme olunca konsola bir satır
    basılıyor (sessiz ad değişimi "aynı veri" sanılabilir).
    `src/is_isci.py` ve `app/sonuclar.py` aynı kuralı elle taşıyor — ikisi
    de `common`i bilerek import etmiyor (Colab işçisi rdkit yüklemesin).
    İndirme paketi grafiğin **iki adını da** tanıyor.
  - Gerçek chemprop'u çağıran kod, dizin ve dosya adları (`chemprop_data`,
    `chemprop_metrics.json`, `chemprop_predict`, …) **DEĞİŞMEDİ**.
- **İKİ KUSUR YOLDA ÇIKTI VE DÜZELTİLDİ (ikisi de testle yakalandı):**
  1. Toplu adlandırma, geçiş desteğinin **kendi sözlüğünü de** değiştirip
     `{"aktivite_tahmini": "aktivite_tahmini"}` yapmış, yani desteği
     sessizce etkisiz bırakmıştı. Sözlükteki eski ad artık parçalı yazılıyor
     ve sebebi yorumda duruyor.
  2. Yayındaki beş sayfanın İngilizcesi kırıldı: o sayfalardaki cümle eski
     sütun adını yazıyor, sözlükteki karşılığı yeni ada çevrilmişti; İngilizce
     düğmesine basan kullanıcı çevirisiz Türkçe metin görürdü.
     `src/sayfa_ingilizce.py` artık **iki cümleyi de** taşıyor.
- **Denetim:** `tests/test_konsensus.py`ye 11 denetim eklendi (çevirme,
  değerin korunması, yeni ada dokunmama, iki ad varken ezmeme, paketin eski
  grafik adını tanıması ve dört aşamanın desteği gerçekten çağırması).
  `tests/test_sayfa_dili.py` ve `tests/satir_sonu_denetimi.py` yeniden geçti.
- **Yayındaki dosyalar DEĞİŞMEDİ:** `docs/<hedef>/veri.json` ve `sonuc.html`
  hâlâ eski adı taşıyor; statik oldukları için çalışmaya devam ediyorlar.

### A79. Telefonda sayfa yana taşıyordu — KAPANDI (26 Aralık 2026) — DÜŞÜK

- **Ölçülen sebep:** `hesapla.html`de örnek seçme listesi (`#ornek`), içindeki
  en uzun seçenek kadar yer istiyordu: 375 ve 320 px ekranda sayfa 425 px.
  Liste artık ekrana göre daralıyor (`min-width:0; max-width:100%`).
- **Yolda bulunan:** 320 px'te sonuç sayfalarının "Grafikler" sekmesi de
  350 px'e taşıyordu (ızgara en az 330 px istiyordu). Şablon, ana sayfa ve
  beş sonuç sayfası düzeltildi.
- **Denetim:** 375 ve 320 px'te üç sayfanın bütün sekmeleri başsız Chrome'da
  ölçüldü; `tests/test_tema.py`ye sekiz denetim eklendi. Gerçek telefonda
  denenmedi.

### A80. YENİ LOGO: SEDEFLİ KABUK — KAPANDI (26 Aralık 2026) — ORTA

- **Arat'ın isteği (26 Aralık):** A73'ün logosunda da "aynı durumu yaşadım"
  (yeterince detaylı ve güzel değil) dedi. "Deniz kabuğu + altıgen" fikri
  korunup dört yeni çizim gösterildi (A sedefli kabuk, B kristal kabuk,
  C atom sarmalı, D canlı notilus). **Arat: "Sedefli kabuk olsun."**
- **Yapılan:** logo artık ortadan kesilmiş bir notilus; odaları içten dışa
  renk değiştiriyor, ağzı sedefli, ortasında altıgen. A73'ün iki çizgilik
  işareti kalktı.
  1. **Tek kaynak `src/simge_ciz.py`.** Başlıktaki logo (`docs/simge.js`)
     ile sekmedeki küçük logo (`docs/simge.svg`) aynı betikten çıkıyor.
     Şekil değişecekse orası değişir, `--resim` ile çalıştırılır.
  2. **Yedi temanın her birinin kendi logo renkleri var**
     (`temalar.css`, `--simge-1..5` ve `--simge-kenar`).
  3. Logo başlığın üstünde değil **yanında**, 44 yerine 76 piksel
     (telefonda 60). Üstüne gelince odalar içten dışa bir kez parlıyor;
     hareketi azalt diyen kullanıcıda parlamıyor.
  4. **Bulunan eski kusur kapandı:** yayındaki beş sonuç sayfasında logo da
     sekme simgesi de YOKTU. Şablon yüklüyordu ama sayfalar şablondan önce
     üretilmişti. İki satır eklendi, kopyalar kondu.
  5. A73'ten kalan PNG yedeği yapıldı: `docs/favicon.ico` (16, 32, 48) ve
     `docs/apple-touch-icon.png` (iPhone ana ekranı).
- **Testler:** `tests/test_simge.py` 37 → 70 denetim. İki dosya her koşumda
  yeniden üretilip bayt bayt karşılaştırılıyor.
- **Ölçülmeyen:** Safari, Firefox ve gerçek bir iPhone. Sekme simgesinin
  sekme şeridinde göründüğü gözle doğrulanmadı.
- **Bağlantılı:** A73, A78.

### A78. FİGÜRLÜ TEMALAR BAŞTAN ÇİZİLDİ — KAPANDI (26 Aralık 2026) — ORTA

- **Arat'ın isteği (26 Aralık):** temaları "yeterince detaylı güzel ve
  interaktif" ve "dikkat çekici" bulmadı; "daha iyi yapabilir misin" dedi.
- **Yapılan:** Deniz, Yılbaşı, Moleküller ve Gece gökyüzü sahneleri
  sıfırdan yazıldı. A74'ün çizimleri, koyuluk ayarları ve maskesi artık
  kullanılmıyor. Açık, Koyu, Cihazımın ayarı ve Yüksek karşıtlık aynen duruyor.
  - **Deniz:** sayfa kaydıkça dalınıyor (yüzey, resif, dip); mercan duvarları,
    palyaço balığı, cerrah balığı, balon balığı, denizanası, balina, fener
    balığı. A74'te istenenlerin hepsi duruyor: iki tür kaplumbağa sürekli
    sahnede, köpekbalığı, eski denizaltı, batık gemi ve tıklanınca açılan
    hazine sandığı, yengeç, kabuk, deniz yıldızı, kum.
  - **Yılbaşı:** karlı köy, süslü ağaç, gerçek saati gösteren kule, fareyi
    gözüyle izleyen kardan adam, tıklanınca açılan hediyeler, el sallayan
    kurabiye, ren geyikli kızak; gökyüzüne tıklanınca havai fişek ve
    kıvılcımla yazılan gelecek yılın sayısı.
  - **Moleküller:** altı gerçek molekülün 3B yapısı (temozolomid, marizomib,
    sitarabin, fascaplysin, aeroplysinin-1, benzen); tutulup döndürülüyor ve
    fırlatılıyor. İmlecin yanında fermuar gibi açılan, sağa dönen DNA.
    **Bunlar süstür, docking sonucu değildir;** kodda da öyle yazıyor.
  - **Gece:** gerçek yıldız konumlarından dokuz takımyıldız, ayın bugünkü
    evresi, kutup ışığı, kamp ateşi, fareyi izleyen teleskop; tıklanan yere
    dalıp plazma atan özgün ejderha.
- **Dosya düzeni:** `docs/sahneler.js` ortak motor; her sahne
  `docs/sahne-<ad>.js`. Dördü de `ORTAK_DOSYALAR`da, beş hedef klasöründe
  kopyası var.
- **GİZLİLİK KARARI (bozma):** dört sahne dosyası, tema ne olursa olsun
  HERKESE aynı sırayla iniyor. Yalnız seçilen temanınkini indirmek daha
  hafif olurdu ama isteğin adı temayı sunucuya söylerdi; site ise "tema
  seçimin sunucuya gönderilmez" diyor. Bedeli: beş dosya sıkıştırılmış 69 kB.
- **Metin sütunu artık ÖLÇÜLÜYOR:** eski maske tek sabit genişliğe göreydi,
  sayfaların sütunu ise üç ayrı genişlikte. Kenarda en az 120 px boşluk yoksa
  (telefon, geniş tablo sayfası) sahne metnin arkasına hiç girmiyor, sayfanın
  üstünde bir pencere oluyor.
- **Okunabilirlik:** hesap artık figürün rengine değil en kötü duruma
  dayanıyor: metnin arkasında bembeyaz bir figür dursa bile karşıtlık en az
  4,80 (sınır 4,5). Sekme şeridi buzlu cam oldu; altından bembeyaz bir
  çizim geçerken en az 5,28.
- **Hız (ÖLÇÜLDÜ, Arat'ın bilgisayarı, Intel HD 5500, 1920×1080, başsız
  Chrome):** boşta dört sahnede de saniyede 60 kare; fareyle oynarken deniz
  60, öbür üçü yaklaşık 30. Moleküller ilk hâlinde 15 kareye düşüyordu:
  karede yaklaşık 1800 ayrı çizgi çiziliyordu. Atomlar ve çubuklar tek resimden
  basılınca düzeldi.
- **Testler:** `tests/test_sahne.py` yeni düzene göre yazıldı (241 denetim);
  `tests/sahne_deneme.mjs` 90 denetim. Yeni denetimler: gizlilik (7 tema
  durumunda istek listesi aynı mı), molekül formülleri ve bağ sayıları,
  ay evresi (bilinen üç tarih), saniyede üçten sık yanıp sönme yok.
- **Ölçülmeyen:** gerçek bir telefon, Safari ve Firefox. Telefon düzenine
  yalnız masaüstü tarayıcıda 375 px genişlikte bakıldı.
- **Eskiyen:** `A74_SAHNE_OYUN_ALANI.html`deki koyuluk ve maske kaydırakları
  yeni sahneleri anlatmıyor; dosyanın içine not kondu.
- **Bağlantılı:** A74, A76, A79.

### A74. FİGÜRLÜ, ETKİLEŞİMLİ TEMALAR — KAPANDI (25 Aralık 2026) — ORTA

- **Kod oturumunda kullanılacak araçlar (Arat istedi, 25 Aralık):** `playground` (sahneyi ayar ayar denetip beğenileni metin olarak almak için; önce Arat'a göster, onaydan sonra koda geç), `frontend-design` (figür ve etkileşim tasarımı), bitince `design:accessibility-review` (azaltılmış hareket, karşıtlık) ve `ui-design-review:polish`. Playwright EKLİ DEĞİL; sayfayı tarayıcıda denemek için ayrıca sorulmalı. Araç listede yoksa Arat'a söyle.

- **KARARLAR VE SERBESTLİK (Arat, 25 Aralık 19:28: "kod oturumuna özgürlük tanıyalım"; 19:25 bloğunun yerine geçer):**
  - **Serbestlik:** Figürleri, temaları, etkileşimi ve görünümü KOD OTURUMU eklentileri ve becerileri (`frontend-design`, `playground`, `design:*`, `ui-design-review:*`) kullanarak KENDİ düşünüp seçer. CLAUDE.md'deki "karar çıkarsa Arat'a bırak" kuralı TASARIM AYRINTILARI için Arat tarafından kaldırıldı; bu ayrıntılar için Arat'a soru sorulmaz. Arat'a yalnızca sonuç gösterilir.
  - **SABİT (kod oturumu değiştirmez):**
    1. **Açık ve Koyu temalara, "Cihazımın ayarı"na DOKUNULMAZ.**
    2. **Yüksek karşıtlık teması KALIR** (az gören gözler için; Arat "sebep yoksa kaldır" demişti, sebep erişilebilirlik; kaldırılacaksa Arat tek cümleyle ister) ve sahnesiz kalır.
    3. Deniz ve Yılbaşı bugün yalnız renk: ikisine figür katmanı eklenir, renkleri korunur. Ek olarak yeni temalar eklenir (kaç tane ve hangileri kod oturumunun işi).
    4. **Üstteki "kurallar" aynen geçerli:** azaltılmış harekette durağan/yok, figürler metnin arkasında, sekme gizliyken dur, dış kütüphane/resim yok, iş sayfasını yavaşlatmaz, zip çevrimdışı çalışır, seçim adrese yazılmaz.
    5. Sahne varsayılan KAPALI; yalnız kullanıcı o temayı seçince çıkar. Sahnesiz hâli de okunur olmalı.
  - **Yalnızca ÖNERİ (bağlayıcı değil, daha iyisi bulunursa değişir):** Deniz için balık, Caretta kaplumbağası, kabarcık, dalga. Yılbaşı için kar, çam siluetleri, ışık dizisi. Yeni tema fikirleri: "Moleküller" (atom-bağ ağı, fare yaklaşınca bağ kurulur; projenin konusu) ve "Gece Gökyüzü" (yıldız, ay, kayan yıldız). Etkileşim hafif olsun: kendi kendine yavaş hareket, fareye küçük tepki, tıklayınca küçük sürpriz; ağır fizik, ses, tam ekran yok.
  - **Sonuç Arat'a gösterilir:** Önce `playground` ile taslaklar, sonra bitmiş hâl ekran görüntüsüyle/canlı olarak; beğenmezse oturumda düzeltilir.

- **Durum:** AÇIK (25 Aralık 2026, 15:09, düz oturum). **Bu kayıt kod içermez.**
- **ARAT'IN İSTEĞİ:** "İnteraktif temalar eklenmeli, figürlü falan olacak,
  şimdiki gibi sadece dümdüz renkli temalar değil."
- **Bugünkü durum (kodda okundu):** altı seçenek var (`docs/tema.js`): Cihazımın
  ayarı, Açık, Koyu, Deniz, Yılbaşı, Yüksek karşıtlık. Renklerin tek kaynağı
  `docs/temalar.css` (A62); bir tema yalnızca renk değişkenlerini değiştirir.
  Tek istisna Yılbaşı'ndaki 4 piksellik renkli süs şeridi (`--susleme`).
  **Figür ya da hareket mekanizması yok.** Seçim tarayıcı belleğinde,
  sunucuya gitmez. Üç sayfa aynı iki dosyayı okuyor.
- **Tasarım önerisi:** bir tema = bugünkü renkler + isteğe bağlı **"sahne"**
  (figür katmanı). Sahne kodu ortak bir dosyada (ör. `docs/sahneler.js`)
  durur, temanın adına göre kurulur, renklerini tema değişkenlerinden alır
  (yani koyu/açık ayrımı bozulmaz) ve `ORTAK_DOSYALAR`'a girer. Aday örnekler,
  **seçmek Arat'ın**: "Deniz" (proje denizel doğal ürünler olduğundan doğal
  ilk aday): yavaş süzülen balık ve denizanası siluetleri, yükselen
  kabarcıklar, imleç yaklaşınca kaçışan ya da ona dönen figürler;
  "Yılbaşı": kar taneleri. Figürlerin hepsi bizim çizdiğimiz özgün SVG olur;
  telifli karakter yok.
- **Kurallar (projenin mevcut ilkeleriyle uyumlu):**
  1. **Hareket azaltma ayarı** (`prefers-reduced-motion`) açıksa sahne
     DURAĞAN olur ya da hiç çıkmaz.
  2. **Sahne okunurluğu asla bozmaz.** Figürler metnin ve bilimsel
     içeriğin (tablolar, uyarılar) ARKASINDA kalır, mümkünse kartların
     dışındaki boşluklarda durur. Not: `tests/test_tema.py` metin ile zemin
     çiftini ölçüyor; figürün üstüne binen metni ölçmez, kod oturumu bunu
     ayrıca ele almalı.
  3. **Pil ve performans:** sekme gizliyken sahne durur; telefonda ve zayıf
     cihazda sade kip. Hiçbiri ölçülmedi, kod oturumu ölçsün.
  4. **Dışarıdan kütüphane ya da görsel yüklenmez.** Gizlilik bölümü temanın
     yalnızca tarayıcıda durduğunu söylüyor; bu sözü bozmamak için tüm
     figürler kendi dosyalarımızda.
  5. **"Yüksek karşıtlık" temasında sahne yok** (az gören gözler için temanın
     amacı bu).
  6. **İş izleme sırasında yavaşlatmasın:** "Kendi Colab'ında tara" sayfası
     uzun süre açık kalıp ilerleme yokluyor; sahne bu döngüyü ve sekmeyi
     yavaşlatmamalı.
  7. **Sonuç zip'inde çevrimdışı çalışsın** ve paket boyutunu anlamlı şişirmesin
     (sonuç tavanı 90 MiB, bugünkü boyut küçük; sahne dosyasının boyutu
     ölçülecek).
- **Arat'a açık sorular:** (1) **Hangi temalar, hangi figürler?** (önerim:
  önce "Deniz".) (2) **"İnteraktif" ne kadar?** yalnızca imleçle hafif tepki
  mi, tıklanınca bir şey mi oluyor, yoksa tema değişince sahnenin
  değişmesi mi yeter? (3) **Sahne varsayılan mı olsun, yoksa yalnızca
  kullanıcı o temayı seçerse mi?** Önerim: yalnızca seçerse. Varsayılan
  ekran sade kalsın; bilimsel bir aracı ilk açan herkes aynı sakin ekranı
  görsün (A33 ve "herkes aynı deneyimi yaşar" ilkesi).
- **Test önerisi:** her sahne için hareket azaltma ayarında durağan; altı
  temada metin okunuyor (karşıtlık testi); sonuç zip'i çevrimdışı açılınca
  sahne çalışıyor; sekme gizliyken sahne duruyor.
- **Bağlantılı:** A62 (tema altyapısı), A72, A73, A33.

---

**NE YAPILDI (25 Aralık 2026, kod oturumu) — KAPANDI**

**Birinci tur.** `docs/sahneler.js` (yeni, tek dosya, klasik betik) dört
sahneyi çiziyor: Deniz, Yılbaşı ve yeni iki tema olan Moleküller ile Gece
gökyüzü. Yüksek karşıtlık, Açık, Koyu ve "Cihazımın ayarı" sahnesiz kaldı.
Katman `position:fixed; z-index:-1; pointer-events:none`, ekran okuyucudan
gizli, yazdırmada yok, sekme gizlenince duruyor, hareket azaltmada tek
durağan kare çiziyor. Dışarıdan hiçbir şey inmiyor (kütüphane, resim, yazı
tipi yok); seçim yalnız `localStorage`da, adrese yazılmıyor.

**İkinci tur (Arat dördünü de denedi ve "hepsini sade buldum, daha belirgin
istiyorum" dedi).**

- **Belirginlik metinden çalınmadan artırıldı.** Ölçüldü: sayfadaki bütün
  metin `.kutu` içinde, yani ortadaki 48rem'lik sütunda; kenar boşluğunda
  hiç yazı yok. Bu yüzden maskenin solgun platosu sütunun tamamını örtecek
  biçimde genişletildi (±23rem → ±25rem), katmanın opaklığı 0.55'ten 0.9'a,
  saydamlık tavanı (`EN_KOYU`) 0.36'dan 0.60'a çıktı. Sonuç: kenarda figür
  gücü 0.20'den 0.54'e (yaklaşık üç katı), metnin arkasındaki güç 0.22'den
  0.18'e (yani metin biraz DAHA temiz). Ölçülen en kötü metin karşıtlığı
  6.50, telefonda 5.0 (sınır 4.5).
- **Yılbaşı** (Arat'ın listesi): kar kümeleri, çam siluetleri, ren geyikli
  kızak (iki geyik, koşum, sıçrayan bacaklar, kırmızı burun, kızakta
  hediyeler), kurdeleli hediye kutuları, imleç yaklaşınca el sallayan
  zencefilli kurabiye, kar. Kırmızı eklendi (`--uyari-kenar`). Tıklayınca
  hediyelerden biri zıplıyor.
- **Deniz** (Arat'ın listesi): dipte kum şeridi, deniz yıldızları, kabuklar,
  yürüyen ve imleçten kaçan yengeçler, kuma saplanmış batık tahta gemi ve
  güvertesinde parıldayan açık hazine sandığı, sürekli sahnede olan iki tür
  kaplumbağa (Caretta caretta iri başlı/amber, Chelonia mydas yeşil; kabuk
  levha sayıları da farklı), balıklar, arada geçen köpekbalığı, nadiren
  geçen eski denizaltı (kule, periskop, dönen pervane, lombozlar).
  Kaplumbağanın "nadir geçsin" kararı geri alındı.
- **Moleküller:** atom çapı iki katına çıktı, bağ çizgisi kalınlaştı, her
  yedinci atom ikinci element rengiyle daha iri; imlecin yakınında benzen
  halkası kendini çiziyor (çift bağlarıyla).
- **Gece gökyüzü:** imlecin çevresindeki yıldızlar takımyıldız gibi
  birbirine bağlanıyor, büyük hilal, kayan yıldızlar ve TIKLANAN YERE
  gelip plazma atışı yapan bir gece ejderhası (dalış izi, iki halkalı
  patlama, kıvılcımlar).

**TELİF KARARI (25 Aralık, kod oturumu).** Arat gece sahnesine "How to
Train Your Dragon" filmindeki Dişsiz'i (Night Fury), kuyruğundaki eksik
parça ve kırmızı protez kanatçıkla birlikte istedi; "yayınlamayız, sonra
çıkarırız" dedi. Kod oturumu çizmedi: depo herkese açık ve karakter
telifli; yayına girmese de kod GitHub'a gidiyor. Yerine o filmin hiçbir
ayırt edici özelliğini taşımayan, bu sahne için çizilmiş özgün bir gece
ejderhası yapıldı; Arat'ın istediği hareket (hızla gelip tıklanan yere
plazma atışı) ve kırmızı ayrıntı (kuyruk ucunda bütün ve simetrik kırmızı
zar) korundu. `tests/test_sahne.py` kodda telifli karakter adı geçmediğini
ayrıca denetliyor. Bu karar kod oturumunun kararıdır; Arat başka türlü
isterse düz oturumda konuşulmalı.

**Ölçümler (tahmin değil).** `tests/test_sahne.py` **129 denetim** (sahne
adları üç dosyada aynı; katmanın yeri; pil ve gizlilik; üç sayfanın ve beş
yayın klasörünün betiği yüklemesi; maskenin platosunun metin sütununu
örtmesi; dört temanın her renginde figür üstündeki metnin WCAG karşıtlığı;
yanıp sönme 3 Hz'in altında; Arat'ın istediği her figürün hem tanımlı hem
ÇAĞRILIYOR olması). `tests/sahne_deneme.mjs` betiği sahte DOM'da gerçekten
koşturuyor: **42 denetim**. `tests/test_tema.py` 46 denetim.
Gerçek tarayıcıda ölçülenler: katman opaklığı 0.9 / telefonda 0.32, maske
uygulanıyor, `pointer-events:none`, `z-index:-1`; tıklayınca hedefteki
piksel sayısı 88'den 852'ye çıkıp sönüyor (ejderha ateş ediyor); yılbaşında
üst bant 3738'den 11240 piksele çıkıyor (kızak geçiyor); kare aralığı
ortanca 16.7 ms (dört sahnede de, sahnesiz temayla aynı), en kötü 28-33 ms;
telefonda yatay taşma yok.

**Oyun alanı:** `A74_SAHNE_OYUN_ALANI.html` (depo kökü, çift tıklayıp
açılır) — Arat sahneleri deneyip koyuluk ve maske ayarlarını görebiliyor.


### A70. GNINA ve CUDA artık "ek koşum": ana koşum GPU'suz, CNN isteğe bağlı ikinci koşumda — KAPANDI

- **Durum:** KAPANDI (25 Aralık 2026, kod oturumu). Arat'ın kararı uygulandı:
  ana koşum GPU istemiyor, CNN yeniden skorlaması ayrı bir **ek koşum** oldu.
  Aynı maddede kapanan ikinci karar: **D-MPNN (Chemprop) KULLANILMIYOR** ve
  bu artık her yerde böyle yazıyor.

- **YAPILANLAR (25 Aralık 2026):**
  1. **`src/model_motoru.py` (yeni):** aktivite modelinin adı TEK KAYNAKTAN.
     `rf_morgan_fallback` kaydı "Random Forest (Morgan parmak izi üzerinde)"
     diye okunuyor; kayıt yoksa "bu koşumun kaydında yazmıyor" diyor,
     uydurmuyor.
  2. **"Yedek model" sözcüğü kalktı.** "Yedek", D-MPNN'in denenip
     başarısız olduğunu ima ediyordu; oysa artık hiç denenmiyor.
     `config.CHEMPROP_DENENSIN = False`: aşama 3 chemprop'u denemiyor,
     `00_setup.py` onu kurmuyor ve "bu bir arıza değil SEÇİM" diyor.
  3. **Yayınlanan beş sayfadaki iki yanlış cümle düzeltildi** (20 yer):
     "Akış: … D-MPNN (Chemprop) ön taraması" ve "Sıralama … D-MPNN tahmini
     … ile kuruldu". Hiçbir koşumda D-MPNN koşmamıştı. "Bu bir D-MPNN
     DEĞİL, açıkça etiketlenmiş Random Forest yedek modelidir" cümlesi
     DURUYOR: o beş koşum gerçekten yedeğe düştü, tarih silinmiyor.
  4. **`src/ek_kosum.py` (yeni):** ek koşumun TEK KAYNAĞI. Aralık 5-7
     (yerleştirme tekrarlanmıyor), aşama 5'e `--yalniz-gnina`, GPU kapısı,
     metinler. **Eksik alanlı ek koşum REDDEDİLİYOR** — sessizce normal
     koşuma düşseydi, CNN için bırakılan iş saatlerce baştan sona tarama
     koşturur ve istenen şeyi yapmazdı.
  5. **`--yalniz-gnina` (aşama 5):** GNINA koşuyor, PLIP koşmuyor;
     etkileşim sütunları önceki koşumdan taşınıyor ve özet
     `interaction_engine: "KOSMADI (--yalniz-gnina)"` yazıyor. İki bayrak
     çakışırsa (hem `--skip-gnina` hem `--yalniz-gnina`) koşum duruyor.
  6. **Ana koşumun sıralaması silinmiyor.** Aşama 6 dosyayı üzerine
     yazdığı için işçi önce `consensus_ranking_onceki.csv` olarak
     kopyalıyor; sonuç sayfası iki sıralamayı da gösteriyor, eskisi
     "Gelişmiş" altında ve **KAPALI** (Arat'ın kararı).
  7. **Defterler:** `BASLA.ipynb` artık GPU İSTEMİYOR (meta veriden
     `accelerator`/`gpuType` kalktı). `BASLA_GPU.ipynb` (yeni) ek koşum
     içindir ve `src/defter_uret.py` ile **türetiliyor** — iki kopya elle
     tutulsaydı biri değişince öteki eskirdi.
  8. **Sayfa:** "Ek skorlamalar" bölmesi yan hedeflerin yanında (Arat'ın
     isteği), **işaretlenebilir kutu YOK** (kutu, "bu koşumda olacak"
     sanısı üretirdi). İş bitince sonuç kartının altında "Ek koşum bırak"
     düğmesi çıkıyor; yeni iş `ek_kosum: {skorlama, ana_is, ana_anahtar}`
     taşıyor ve sayfa "ana koşumun dizesini SİLME" diyor.
  9. **`sunucu/IS_BICIMI.md`:** `ek_kosum` alanı belgelendi (sürümün neden
     artmadığı dahil).
  10. **`tests/test_ek_kosum.py` (yeni, 105 kontrol)** ve
      `tests/hepsini_kostur.py` kaydı.
  11. **Yapılırken iki kendi kusurum ölçüldü ve düzeltildi:** (a) karar
      notu "yedeğe düşme değil" derken, aynı sayfada "bu koşum yedeğe
      DÜŞMÜŞTÜ" cümlesiyle çelişiyordu — not artık yalnızca projenin
      kararını söylüyor, sıra da düzeltildi; (b) model satırını yeniden
      yazarken A5'in "yedeğe düşme sebebini yaz" kuralını düşürmüştüm,
      `tests/test_model_motoru.py` yakaladı, cümle geri geldi.

- **TASARIM KARARI (kod oturumu, Arat'a bırakılan üç yoldan hiçbiri):**
  maddedeki (i) "paketi yeni işin girdisine yükle" yolu reddedildi (girdi
  tavanı 8 MB, paket tavanı 20 MB; bugün 3,4-3,8 MB sığardı ama kütüphane
  büyüdükçe **sessizce** kırılırdı) ve (ii) "sunucuyu değiştir" yolu da
  gerekmedi. Üçüncü yol: ek işin **şifreli** girdisi ana işin kodunu ve
  anahtarını taşıyor, işçi ana işin `/ara` blobunu kendisi okuyup çözüyor.
  **Sunucu değişmedi, yeniden dağıtım gerekmedi.**

- **ÖLÇÜLENLER:**
  - Ek koşum yolu (sahte işçiyle): koşan betikler
    `00_setup.py → 05_rescoring.py (--yalniz-gnina) → 06 → 07 →
    ligand_defteri.py`; aşama 1-4 koşmadı; iş ayrıca aralık gönderince
    yok sayıldı ve sebebi uyarıya yazıldı.
  - `--yalniz-gnina` iki kez gerçek koşumda denendi: `interaction_profiles.csv`,
    `interaction_comparison.csv` ve `docking/interactions.json` **bayt bayt
    aynı** kaldı — ana koşumun etkileşim sonucu bozulmuyor.
  - Referans ilaç riski **gerçekleşmiyor:** `docking_poses_best.sdf` içinde
    kontrol ilacı da var (21 poz), kristal ligand yok; yani GNINA kontrolü
    adaylarla birlikte yeniden puanlıyor, bileşen kümeleri eşit kalıyor.
    ★ "referanstan iyi" işareti Vina yakınlığına dayanıyor ve ek koşum onu
    yeniden hesaplamıyor.
  - Yayınlanan beş koşumun hepsinde `gnina_used: False` — CNN hiç koşmamış.
  - Sunucunun `blob_oku`'su işin **durumuna** bakmıyor; "bitti" işin paketi
    okunabiliyor. **Bu sunucunun kodundan okundu, canlı sunucuya karşı
    ölçülmedi.**

- **ÖLÇÜLMEYENLER (dürüstlük):**
  - **PLIP'in maliyeti ölçülemedi:** PLIP bu Windows makinesinde çalışmıyor
    (her çağrı rc=1). `--yalniz-gnina` kararı, paket ölçümüne (etkileşim
    sonucu sağ kalıyor) ve profil sayısının kütüphane büyüklüğünden bağımsız
    olmasına dayanıyor.
  - **Colab'ın defter meta verisindeki GPU isteğini gerçekten uygulayıp
     uygulamadığı ölçülmedi.** Bu yüzden GPU defteri ayrıca "Çalışma
     Zamanı → T4 GPU seçili olmalı" diyor ve işçi GPU'yu kendisi
     denetliyor.
  - **Ek koşum uçtan uca Colab'da denenmedi** (GPU'lu bir koşum hiç
     yapılmadı). Yol birim ölçümlerle doğrulandı, canlı koşumla değil.
  - **chemprop kodu silinmedi,** yerinde duruyor ve hiçbir yoldan açılmıyor
     (Arat'a sorulmadı).

- **Bağlantılı:** A5, A29, A40/8-c, A57, A59, A68, A71.

### A68. Adım aralığı ve elle başlangıç noktası ("yalnız docking" dahil) — KAPANDI (25 Aralık 2026) — ORTA

- **Durum:** KAPANDI (25 Aralık 2026, kod oturumu). Gradio'da "Tek tek adım
  seç" ve "Seçili adımları koş" vardı; yeni sayfada yoktu (A57 tablo 3'te
  "YOK" duruyordu) — artık var.

- **YAPILANLAR (25 Aralık 2026):**
  1. **Yeni tek kaynak `src/adim_araligi.py`** (A69'un `src/testler.py`
     kardeşi): seçenekler, izin listesi doğrulaması, "hangi aşamalar
     koşmadı" cümleleri ve sayfanın okuduğu kayıt burada. Aşama numaraları
     ve adları `sade_adimlar`dan geliyor; modülde elle yazılı tek bir aşama
     adı yok (süit bunu denetliyor).
  2. **İşte yeni, isteğe bağlı alan: `adim_araligi: {basla, bitir}`.**
     `basla: null` = kendiliğinden (bugünkü davranış: devam paketindeki en
     ileri aşamadan sür), sayı = elle seçim. **Sürüm artmadı** (`hizli_mod`
     ve `testler` ile aynı gerekçe: alanı bilmeyen eski bir işçi BÜTÜN
     aşamaları koşturur, yani kullanıcının istediğinden daha AZ değil daha
     ÇOK iş yapar). Sunucu değişmedi, Cloudflare'a yeniden dağıtım
     gerekmedi.
  3. **İmkânsız seçim koşum başlamadan reddediliyor.** İşçi, elle seçilen
     başlangıcın zorunlu girdisini (`devam_paketi.ASAMA_GIRDILERI`) diskte
     arıyor; yoksa hangi dosyanın eksik olduğunu ve onu hangi aşamanın
     ürettiğini yazarak reddediyor. **ÖLÇÜLDÜ:** sıfırdan "yalnız aşama 4"
     işi `Asama 4'ten baslatilamaz: ... interim/dl_selected_candidates.csv
     (asama 3 uretir) ...` diyerek durdu; koşan tek betik `00_setup.py`
     oldu (kurulum, devam paketini açabilmek için şart) — eskiden aşama
     4'te `FileNotFoundError` ile çökerdi.
  4. **Geçiş kipi YAPILMADI**, maddenin kendi yedek yolu uygulandı: sıfırdan
     başlayan bir koşumda ileri bir başlangıç seçilemiyor ve sebebi
     yazılıyor. (Geçiş kipi hâlâ açık bir iş; A21/a ile birlikte
     düşünülmeli.)
  5. **Koşmayan aşama sessiz kalmıyor.** Ekrana, kullanıcının uyarı
     listesine, koşum özetine (`adim_araligi`, `adim_araligi_ozeti`,
     `kosan_asamalar`) ve sonuç sayfasının künyesine ("Bu koşumda koşmayan
     adımlar") giriyor. Künye satırı, kayıt YOKSA hiç çıkmıyor: olmayan bir
     kaydı "hepsi koştu" diye okumak güvence uydurmak olurdu.
  6. **Sayfa:** "5. Gelişmiş: hangi testler, hangi adımlar koşsun?"
     bölümünün (varsayılan KAPALI, A33) içine iki seçici kondu. Liste
     kayıttan kuruluyor; HTML'de elle yazılı aşama adı yok. Rozet ("N ayar
     değiştirildi") adım aralığını da sayıyor.
  7. **"Ne olacak?" kutusu aralığa uyuyor:** elle başlangıç, erken bitiş ve
     "sonuç sayfası üretilmeyecek" cümleleri orada. Süre tahmini de:
     aralık yerleştirme adımını kapsamıyorsa **sayı verilmiyor** (elimizdeki
     tek ölçüm o adıma ait; öteki adımların süresi hiç ölçülmedi, uydurmuyoruz).
  8. **ÖLÇÜLEN KUSUR ve düzeltmesi:** başlangıç "kendiliğinden" bırakılıp
     bitiş erken bir aşamaya çekilince (devam paketi o aşamaya kadar
     bitmişse) hiçbir aşama koşmuyordu ama ekran "aşama 4-3" yazıp "aşama 3
     sonunda DURDURULDU" diyordu — oysa aşama 3 o koşumda hiç koşmamıştı.
     Artık `bos_aralik_notu()` devreye giriyor: "Bu aralıkta koşacak aşama
     YOK ... HİÇBİR AŞAMA KOŞMADI; elindeki sonuçlar önceki koşumun
     sonuçlarıdır." Sayfa da bu olasılığı söylüyor ama güvence vermiyor
     (devam paketi sunucuda ve şifreli; sayfa onu göremez).
  9. **Test:** `tests/test_adim_araligi.py` — **117 denetim**, 12 bölüm,
     `tests/hepsini_kostur.py`'ye kaydedildi. Maddenin dört test önerisinin
     hepsi karşılandı (üçüncüsü geçiş kipi yerine yedek yolla).
  10. **Yerleştirme sınırı** (bu maddedeki "kalan karar") DEĞİŞMEDİ: işçi
     zaten `--top-n` ile kullanıcının bütün moleküllerini yerleştiriyor;
     200 ligand sınırı ayrı bir konu (A50) ve Arat'ın kararını bekliyor.
- **ARAT'IN KARARLARI (25 Aralık):**
  1. Adım seçimi **aralık** olsun (nereden – nereye).
  2. Başlangıç noktası **kendiliğinden** seçilebilsin (bugünkü davranış:
     devam paketine bakıp en ileri aşamadan sürmek), **ama ayrıca elle de
     seçilebilsin.** Örnek: yalnızca docking (yerleştirme) yaptırmak isteyen
     biri yalnızca docking'i yaptırabilmeli.
  3. **Gelişmiş bölümde, varsayılan kapalı** (A33'teki ilke; Gradio'da da
     "Tek tek adım seç" "ileri düzey" altındaydı). Normal ekranda yalnızca
     tek büyük "Taramayı başlat" durur. *Not: Arat bu ilkeyi açıkça test
     kapatma ve eski sıralama için söyledi; adım aralığına ben uyguladım,
     itiraz ederse değişir.*
- **Kodda okunanlar (ölçülmedi, yalnızca okundu):**
  * İşçi her koşumda aşama 0'dan 7'ye sırayla gidiyor ve sayfadan işçiye
    giden girdide aşama seçimine dair alan yok (`sunucu/IS_BICIMI.md`).
    Girdi sunucuda şifreli durduğu için isteğe bağlı yeni bir alan sunucu
    değişikliği ve Cloudflare yeniden dağıtımı gerektirmemeli (`hizli_mod`
    aynı yoldan, sürüm artmadan eklenmişti) — bu çıkarım koddan, ölçülmedi.
  * **Her aşamanın zorunlu girdisi var** (`src/devam_paketi.py`,
    `ASAMA_GIRDILERI`): aşama 2 → `interim/cmnpd_standardized.csv` (aşama 1
    üretir); aşama 3 → `interim/bbb_filtered_cmnpd.csv` (aşama 2 üretir);
    aşama 4 → `interim/dl_selected_candidates.csv` (aşama 3 üretir); aşama
    5 ve 6 → `results/docking_results.csv`; aşama 7 → `results/
    consensus_ranking.csv`. Yani "yalnız docking" için asıl soru şu:
    **atlanan aşamanın çıktısını kim üretecek?**
  * İki durum var. (a) Aynı iş daha önce koşmuş: paketten sürülür, bugünkü
    yol, sorun yok. (b) Sıfırdan, yalnız docking: aşama 1-3'ün çıktıları
    yok. Arat'ın örneği (b)'yi de kapsıyor, bu yüzden **"geçiş kipi"**
    gerekiyor: atlanan aşama kendi çıktı dosyasını kimseyi elemeden ve
    sıralamadan, moleküller geliş sırasıyla yazar. Bu dosyalara dürüst bir
    işaret girmeli ("kapı uygulanmadı", "ML sıralaması yapılmadı") ve sayfa
    bunu en üstte söylemeli (kural 7: sessiz kayıp yok). Geçiş kipi
    yapılmazsa yedek yol: sıfırdan başlayana başlangıç aşaması 4 hiç
    seçtirilmez ve sebebi yazılır.
  * **Yerleştirme sınırı:** sayfa 1000 moleküle izin veriyor, bir koşumda
    en fazla 200 ligand işleniyor (bekleyen karar, aşağıdaki "kalan karar").
    ML sıralaması olmadan "hangi 200?" sessiz bir kesim olmamalı: ya hepsi
    yerleştirilir ya da sayfa hangilerinin kesildiğini ve neden kesildiğini
    açıkça söyler.
- **Kurallar (uygulanırken):** işçi başlangıç ve bitişi izin listesine karşı
  doğrular (0-7 arası tam sayı, bitiş ≥ başlangıç). Atlanan aşamanın çıktısı
  yoksa ve geçiş kipi de yoksa koşum **başlamadan**, sebebiyle reddedilir;
  eskisi gibi aşama 4'te `FileNotFoundError` ile çökmemeli. İşe KOD değil
  VERİ gider. "Ne olacak?" kutusundaki süre tahmini seçilen aralığa göre
  hesaplanır.
- **Test önerisi:** (1) tam aralık = bugünkü davranış, hiçbir şey değişmez;
  (2) önceki bir işten "yalnız 4"; (3) sıfırdan "yalnız 4" (geçiş kipiyle);
  (4) imkânsız seçim (ör. 5'ten başla, devam paketi yok) sebebiyle reddedilir.
- **Bağlantılı:** A57 (tablo 3), A69 (hangi testler koşsun), A40/8-c (devam
  paketi: gerçek Colab'da hâlâ denenmedi).

### A69. Hangi testlerin koşacağını kullanıcı seçsin: kapı, ADMET, ilaç benzerliği, kalp, beyin, toksisite — KAPANDI (25 Aralık 2026) — YÜKSEK

- **Durum:** KAPANDI (25 Aralık 2026, kod oturumu). Aşağıdaki tasarım ve kararlar Arat'ındır (25 Aralık, düz oturum); en altta **YAPILANLAR** bölümü kod oturumunun ölçümlerini ve bilerek yapılmayanları yazıyor.
  Arat'ın isteği: ADMET, Lipinski, kalp, beyin, toksisite gibi testleri
  **çıkarma ve ekleme** seçeneği olsun; kullanıcı hangilerinin yapılacağını
  seçebilsin. Madde A2'nin ve A18'in ("herkes aynı deneyimi yaşar")
  devamıdır ve projenin çekirdeğine (kapılar, ADMET) dokunduğu için YÜKSEK.
- **Bugün ne var (kodda okundu; iki katman var, ayrım bilinmeden tasarım
  yapılmaz):**
  1. **ELEYEN KAPI** — molekül kaybettiren tek yer, aşama 2. Hangisinin
     eleyeceği hedefin katalogdaki `kapi_modu`ndan geliyor: beyinle ilgili
     hedeflerde **BBB kural kapısı** (+ ML BBB modeli; `--no-ml-bbb` ile
     yalnızca kural), diğerlerinde **Lipinski + Veber**. Ölçülen geçme
     oranları (4268 moleküllük CMNPD kütüphanesi): BBB %63,3, Lipinski
     %79,9, Veber %73,9. Kapıyı kapatmak yerleştirmeye giren molekül sayısını
     artırır; yerleştirme en uzun adım (ligand başına ~87,5 s, bu sayı başka
     bir makinede ölçüldü).
  2. **ETİKETLER** — hiçbiri molekül elemez (`src/filtreler.py` başındaki
     kural). İki aile: (i) ilaç benzerliği/yapı uyarıları: Ghose, Muegge,
     QED, PAINS, Brenk, NIH, SA, NP (ucuz, RDKit ile hesaplanıyor); CNS
     hedeflerde Lipinski ve Veber de burada etiket. (ii) **dokuz ADMET etiket
     modeli** (`admet_modelleri.HEDEFLER`): P-gp, **hERG (kalp)**, beş CYP450
     (CYP3A4, 2D6, 2C9, 2C19, 1A2), **DILI (karaciğer toksisitesi)**,
     **Ames (mutasyon riski)**. Bugün bu dokuzu ya hep birlikte açık ya hep
     birlikte kapalı (`--no-admet-etiket`); tek tek seçilemiyor ve
     sayfa/işçi o bayrağı hiç göndermiyor.
- **Seçimin sonuca etkisi (kodda okundu):** konsensüs sıralamaya yalnızca
  beş bileşen giriyor: Chemprop, Vina, GNINA CNNscore, GNINA CNNaffinity,
  BBB bileşik skoru (`config.CONSENSUS_COMPONENTS`). ADMET ve ilaç benzerliği
  etiketleri **sıralamaya girmiyor**. Sonuç: etiket testini kapatmak
  sıralamayı değiştirmez, yalnızca süre kazandırır (ilk koşumda hERG verisi
  ~4 dk, P-gp ~1 dk indi, ölçülmüştü) ve karttan/tablodan o bilgiyi eksiltir.
  **Kapıyı** kapatmak ise yerleştirmeye giren molekül kümesini değiştirir;
  konsensüs Z göreli bir skor (aynı koşumdaki moleküllere göre
  hesaplanıyor) olduğu için sıralama da değişir. Yani **farklı kapı
  seçimiyle yapılmış iki koşumun sıraları birbiriyle kıyaslanamaz** ve sayfa
  bunu söylemeli.
- **Tasarım önerisi (Arat'ın onayını bekliyor):**
  1. Üç grup, hepsinde varsayılan = bugünkü davranış: (a) **Kapı:** "hedefin
     kapısı (katalogdan, gerekçesiyle)" varsayılan; öteki seçenekler hedefe
     göre kodda belirlenir. (b) **ADMET etiketleri:** dokuz uç nokta tek tek.
     (c) **İlaç benzerliği etiketleri:** kutular (ucuz; kapatmanın tek
     kazancı sade bir tablo).
  2. **"Ekleme" kayıt yoluyla olsun:** seçenek listesi sayfaya elle
     yazılmasın, `filtreler` ve `admet_modelleri.HEDEFLER` kayıtlarından
     üretilsin. O kayıtlar zaten "tek bir girdi yazmak" için tasarlanmıştı;
     böylece kayda eklenen yeni test sayfada kendiliğinden seçenek olur.
     **Henüz hiç olmayan testlerin** (emilim: HIA/Caco-2/logS, dağılım,
     atılım, toksisitenin kalanı) yazılması ayrı iştir (A2'nin "açık kalan
     kısmı"); bu madde onları yazmıyor, yalnızca yazılınca seçilebilir olmasını
     sağlıyor.
  3. **Kapalı = "yapılmadı", asla "temiz" değil** (kural 7; A20/A21'deki
     yan hedef kuralıyla aynı). Sonuç künyesinde "bu koşumda kapalı olanlar"
     satırı; aday kartında kapalı test "KAPALIYDI" diye görünsün, "uyarı yok"
     diye değil. A61/4'ün "ölçülmeyen uç nokta temiz sayılmıyor" davranışı
     var; ama **"kullanıcı kapattı" ile "model bu molekülü tahmin edemedi"
     ayrı yazılmalı** — bu ayrım bugün YOK/ölçülmedi.
  4. **"Ne olacak?" kutusu seçime göre değişsin:** kaç molekül elenecek
     (ölçülen geçme oranlarından), tahmini süre, ilk koşumda inecek ADMET
     verisi. Sayılar `config.py`'den gelsin, elle yazılmasın.
  5. **Beyin kapısı kapatılırsa sayfa ne diyecek (A4):** proje amacı "önce
     glioblastoma". Beyinle ilgili bir hedefte BBB kapısı kapalı koşan sonuç
     "beyne geçebilir" iddiası taşımaz; sayfanın en üstünde bunu söyleyen
     şerit zorunlu olsun. Önerim: kapatma serbest, şerit zorunlu (kural 6:
     Arat dahil herkes aynı deneyimi yaşar).
  6. Güvenlik: işe KOD değil veri gider; işçi seçimi kayıtlı uç nokta
     adlarına karşı doğrular, tanınmayan ad **sessizce atılmaz**, sebebiyle
     reddedilir (`IS_BICIMI.md`'deki kural).
- **Test önerisi:** her testin tek tek kapalı olduğu koşumlar ve hepsinin
  kapalı olduğu koşum; sayfa/kart/künye hiçbirinde çökmemeli ve hiçbirinde
  "temiz" dememeli; kapı kapalıyken yerleştirmeye giren sayı ölçülen geçme
  oranıyla tutarlı mı.
- **ARAT'IN KARARI (25 Aralık 2026, 14:34):**
  1. **Kapı da kapatılabilsin**, ve seçimin **ÜSTÜNDE kırmızı bir uyarı**
     olsun. Uyarının metnini kod oturumu yazar; içermesi gerekenler: bu
     ayarlar bilimsel sonucu değiştirir; kapalı bir test "temiz" demek
     değildir; farklı ayarla yapılmış koşumlar birbiriyle kıyaslanamaz;
     beyin kapısı kapalıysa sonuç "beyne geçer" iddiası taşımaz.
  2. **Testleri kapatma ve kapıyı değiştirme gelişmiş, ileri seviye
     özelliktir:** normal akıştan **ayrı bir yerde** seçilir; seçim
     ekranları **açılıp kapanabilir** ve varsayılan olarak kapalıdır.
  3. Amaç: gelişmiş kullanıcıya gereken tüm seçenekleri sunarken normal
     kullanıcıyı karıştırmamak, basit ve güzel bir arayüz (genel ilke A33'e
     yazıldı).
- **Bu karardan çıkan işler (kod oturumuna öneri):** (a) yukarıdaki
  tasarım önerisinin 5. maddesindeki sonuç sayfası şeridi (beyin kapısı
  kapalı koşumda sayfanın en üstünde) durur; Arat'ın cümlesi seçim ekranı
  içindi, şeridi ben eski önerimden taşıdım ve Arat itiraz etmedi. (b)
  Bölüm kapalıyken başlığında "N ayar değiştirildi" göstergesi: kapalı
  bölümde unutulan bir ayar sessiz bir sonuç değişikliği olurdu. (c) Normal
  ekrandaki "Ne olacak?" kutusu değişen ayarı yansıtsın.
- **YAPILANLAR (25 Aralık 2026, kod oturumu) — ölçüldü, iddia edilmedi:**
  1. **Tek kaynak: `src/testler.py`.** Seçimin bütün metinleri, izin listesi,
     doğrulaması ve bayrakları burada. Uç nokta listesi
     `admet_modelleri.HEDEFLER`'den, etiket listesi
     `filtreler.kaynak_tablosu()`'ndan, kapı adları `config.kapi_adi_modla()`'dan
     geliyor — sayfaya, işçiye ya da aşamalara tek bir ad elle yazılmadı.
     Kayda yarın eklenen bir test kendiliğinden seçenek olur.
  2. **Dört kapı seçeneği:** hedefin kendi kapısı (varsayılan), BBB kural
     kapısı, ilaç-benzerliği kapısı, kapı YOK. **Dokuz ADMET uç noktası**
     tek tek açılıp kapanıyor. **İlaç benzerliği etiketleri** (Ghose,
     Muegge, PAINS, Brenk, NIH, SA, NP) tek anahtarla kapanıyor.
     Lipinski/Veber kapanamaz (kapının kendisi), QED kapanamaz (birleşik
     skorun bileşeni).
  3. **Varsayılan bugünkü davranış:** hiçbir şey seçmeyen kullanıcı için tek
     bir bayrak bile üretilmiyor (`tests/test_testler.py`'nin ilk bölümü
     bunu sabitliyor). Eski sayfa/eski işçi alanı hiç göndermez ya da yok
     sayar; o durumda da bütün testler koşar — yani eksik değil, FAZLA ölçüm.
  4. **Arat'ın üç kuralı uygulandı:** kapı da kapanabiliyor; kırmızı uyarı
     seçimin ÜSTÜNDE ve dört maddesi (sonucu değiştirir / kapalı test
     "temiz" değildir / farklı ayarlı koşumlar kıyaslanamaz / beyin kapısı
     kapalıysa "beyne geçebilir" iddiası yok) kayıttan geliyor; bölüm
     `<details>` ile **varsayılan kapalı** ve başlığında "N ayar
     değiştirildi" rozeti var.
  5. **Dürüstlük:** kapatılan uç nokta tabloda `KAPATILDI (kullanıcı bu
     testi istemedi)` yazıyor, modelin temiz kademesi sözcüğü ("uyarı yok")
     DEĞİL; "kullanıcı kapattı" ile "model tahmin edemedi" (`bakilmadi`)
     ayrı sözler. Kart özeti ikisini ayrı sayıyor. Sonuç sayfasının en
     üstünde (sekmelerin dışında) zorunlu şerit, künyede "Bu koşumda kapalı
     olanlar" satırı; **kayıt yoksa satır hiç çıkmıyor** — eski bir koşum
     için "hiçbiri" yazmak bilmediğimiz şeye güvence vermek olurdu.
  6. **ÖLÇÜLDÜ (EGFR, 40 moleküllük kütüphane, aşama 2 dört kez koştu):**
     varsayılan kapı 26 molekül bırakıyor (%65); `--kapi yok` ile 40'ı da
     geçiyor (%100) ve hiçbir molekül elenmiyor; `--kapi ilac_benzeri` ile
     30 (%75) ve "beyne geçebilir iddiası taşımaz" uyarısı basılıyor;
     `--admet-uc dili` ile yalnızca DILI koştu (ROC-AUC 0,914), öteki sekiz
     uç nokta `KAPATILDI` yazdı; `--ilac-benzerligi-yok` ile ucuz etiketler
     boş kaldı ama **eleyen kolonlar yine hesaplandı** ve kapı yine 26
     bırakıyor. Sayfa gerçek tarayıcıda (yerel sunucu) denendi: bölüm
     kapalı açılıyor, rozet 1/2/3 sayıyor, dört kapı seçeneğinin metni de
     kutuya bir kez yazılıyor.
  7. **YOL ÜSTÜNDE ÜÇ KUSUR BULUNDU (hepsi ölçümle, iddiayla değil):**
     (a) kapı kapalıyken huninin "kapı açık olsaydı N molekül kalırdı"
     satırı **yanlış kapıdan** hesaplanıyordu (EGFR'de gerçek kapı 26,
     yazdığı sayı 30); karşılaştırma artık katalogtaki kapıdan yapılıyor ve
     kapalı koşumda `kapi_kolonu` alanı `null` yazılıyor. (b) "Ne olacak?"
     kutusunda aynı cümle İKİ KEZ çıkıyordu ("Elenmemiş olmak 'uygun' demek
     değildir"), çünkü metin hem kayıtta hem sayfada elle yazılıydı.
     (c) Etiketler kapalıyken kutu hâlâ "PAINS, Brenk, QED... her molekül
     için hesaplanır" diyordu, yani bir üstteki paragrafı yalanlıyordu.
  8. **Testler:** yeni süit `tests/test_testler.py` (**124 denetim**),
     koşucuya eklendi. İlgili süitler yeniden koştu: `test_is_kuyrugu.py`
     532, `test_asama7.py` 378, `test_tek_sayfa.py` 172, `test_tema.py` 42,
     `test_admet_etiket.py` 198, `test_filtreler.py` 78.
  9. **BİLEREK YAPILMADI:** ucuz etiketler **tek tek** kapanmıyor, grup
     olarak kapanıyor. Hepsi RDKit'le saniyeler içinde hesaplanıyor ve
     hiçbiri eleme yapmıyor; tek tek kapatmanın kazancı yalnızca daha sade
     bir tablo olurdu, bedeli yedi ayrı kutu ve yedi ayrı yanlış anlama
     ihtimali. A69'un kendi metni de bunu söylüyor. Arat isterse açılır.
  10. **İŞÇİ:** `testler` alanı iş biçimine eklendi (`sunucu/IS_BICIMI.md`),
     **sürüm artmadı** — bu alanı bilmeyen eski bir işçi onu yok sayar ve
     BÜTÜN testleri koşar. Bozuk bir alan **işi düşürmüyor**, alanı
     düşürüyor: koşum varsayılan ayarlarla yapılıyor ve sebebi özete
     yazılıyor.

- **Bağlantılı:** A2, A3, A4, A20, A22/A23, A44, A64, A68 ("yalnız docking"
  için kapının ve etiketlerin kapalı çalışabilmesi gerekir).

### A66. Sayfa, damgasız (elle yazılmış) aşama özetinden sayı gösteriyordu — KAPANDI (25 Aralık 2026) — ORTA

- **Nasıl bulundu:** A5 ölçümü sırasında. EGFR'nin `logs/03_dl_screening_summary.json`
  dosyası üç satırlık, elle yazılmış bir dosyaymış:
  `{"n_candidates_scored": 1204, "n_selected_for_docking": 120,
  "test_metrics": {...}}`. Boru hattının her özete bastığı `_stage` ve
  `_timestamp` damgası yok. Aynı durum `01_data_prep_summary.json` için de
  geçerli (`{"chembl": 4217, "cmnpd": 31561}`).
- **Sonucu:** Yayındaki EGFR sayfası künyesinde **"Taranan molekül 1204"**,
  **"Aday seçimi 120"** ve **"Kütüphane 31561"** yazıyordu — oysa o koşum
  **200 molekülle** koşmuş ve **21 ligand** yerleştirilmişti. Sayfa, aynı
  künyede bir koşumun gerçek sayılarıyla başka bir yerden gelen sayıları
  yan yana gösteriyordu.
- **Düzeltme:** Aşama 7 artık okuduğu her aşama özetinde damga arıyor.
  Damgasız özet varsa künyeye **"Damgasız aşama özeti"** satırı giriyor:
  hangi aşamaların özeti damgasız ve "bu dosyalar boru hattının damgasını
  taşımıyor; oradan gelen sayılar bu koşumu anlatmayabilir". Sayılar
  silinmiyor (okuyan hiçbir şey görmemekten kötü durumda kalmasın), ama
  nereden geldikleri yazıyor.
- **Not:** Damgasız dosyalar depoda değil, yalnızca bu makinede duruyor.
  Kaynağı bilinmiyor; elle yazıldıkları `_versions`/`_seed` alanlarının
  da olmamasından belli.
- **Testler:** `test_asama7.py` içinde 4 yeni denetim.

### A7. Yerleştirme zaman aşımı — KAPANDI (25 Aralık 2026; ölçüldü, sınır 600 s'de kaldı) — ORTA
- **İlk sorun (yazıldığı hâliyle):** "ML'in sevdiği büyük/esnek moleküller
  Vina'da 600 s sınırını aşıyor (20 adayın 4'ü)."
- **ÖLÇÜM 1 — kayıp ne kadar?** Yayındaki beş koşumun yerleştirme
  sonuçlarında (`<hedef>/results/docking_results.csv`, 105 ligand) sınırı
  **1 ligand** aştı: VEGFR2'de CMNPD15870. Yani kayıp **1/105 (%0,95)**,
  "20 adayın 4'ü" değil. **"20 adayın 4'ü" nereden geliyormuş:** EGFR'nin
  ligand defteri 4 zaman aşımı yazıyor ama o defter yerleştirme
  sonuçlarından ESKİ (23 Aralık 04:10 vs 04:12) ve bir ÖNCEKİ denemeyi
  anlatıyordu. Bu ayrı bir kusurdu, kapatıldı: **A65**.
- **ÖLÇÜM 2 — süre dağılımı (tamamlanan 104 ligand):** ortanca **56 s**,
  %90'lık dilim **322 s**, en uzun **513 s** (EGFR/CMNPD18947). 300 s'yi
  aşan 17, 450 s'yi aşan 4 ligand var. Yani sınır 900 s olsaydı bu 105
  ligandın **hiçbiri** düşmezdi.
- **ÖLÇÜM 3 — düşen ligandı uzun sınırla yeniden yerleştirdik.** Aynı
  ayarlarla (exhaustiveness 16, num_modes 9, seed 42), süre sınırı yok:
  | koşum | çekirdek | süre | en iyi skor |
  |---|---|---|---|
  | aşama 4'ün birebir ayarı | 1 | **465 s** | **-5,675 kcal/mol** |
  | aynı ligand, dört çekirdek | 4 | 173 s | -5,675 kcal/mol |
  | arama derinliği yarıya (exh 8) | 1 | 271 s | -5,459 kcal/mol |
- **ÖLÇÜMÜN SÖYLEDİĞİ:** (a) Molekül aslında **465 saniyede bitiyor**, yani
  600 s sınırının ALTINDA. Gerçek koşumda düşmesinin sebebi molekülün
  kendisi değil, **dört ligandın dört çekirdekte aynı anda koşması**: sınır
  duvar saatiyle ölçülüyor, yük altında aynı iş 600 s'yi geçiyor.
  (b) Kaybedilen ligand **en iyi adaylardan değildi**: -5,675 kcal/mol ile
  VEGFR2'de **14/21** sıraya girerdi (en iyi aday -7,80; kontrol Axitinib
  -9,74). ML sırasında da 18/21'di. Yani "en iyi adayları kaybettiriyor"
  bu koşumlar için **doğrulanmadı**.
  (c) Süre en çok molekülün **büyüklüğüyle** artıyor (ağır atom sayısıyla
  ilişki 0,53), esneklikle daha az (dönebilen bağ 0,38). Defterdeki
  açıklama yalnızca esneklikten söz ediyordu; düzeltildi.
  (d) `--embed-timeout` (3B konformer, 120 s) tarafında bu beş koşumda
  **hiç** zaman aşımı yok (defterlerde `3b_konformer_zaman_asimi` 0 satır;
  9 molekül konformer üretilemediği için düştü, süre yüzünden değil).
- **BU OTURUMDA YAPILAN (ayar DEĞİŞTİRİLMEDİ):**
  1. Aşama 4 artık **kullandığı sınırı** özetine yazıyor
     (`docking_cost.vina_timeout_s`) — eskiden yalnızca kaç ligandın
     aştığı yazıyordu, sınırın kendisi yalnızca config'te duruyordu.
  2. Sonuç sayfasının künyesinde **"Yerleştirme zaman sınırı"** satırı var:
     sınır + bu koşumda kaç ligandın aştığı + kimlikleri. Aşan yoksa
     "aşan ligand yok" yazıyor (boş bırakılmıyor).
  3. Defterdeki açıklama ölçümle uyumlu hâle getirildi.
- **ARAT'IN KARARI (25 Aralık 2026): sınır 600 saniyede KALSIN.** Soru
  900 s'ye çıkarmaktı; ölçüm çıkarmayı destekliyordu ama Arat 600'de
  kalmasına karar verdi. Ayar değiştirilmedi; karar `config.py` içinde
  `VINA_TIMEOUT_S` satırının üstüne ölçüm sayılarıyla birlikte yazıldı ki
  sonraki bir oturum aynı tartışmayı baştan açmasın.
  **İkinci soru (kaybı telafi için daha fazla aday seçmek) için işlem
  yapılmadı:** ölçüm gerektirmiyor — kaybedilen tek ligand sıralamanın alt
  yarısına girecekti. İstenirse yeni madde olarak açılır.
- **Ölçüm betiği:** `olcumler/a7_zaman_asimi.sh` (WSL'de koşar), çıktısı
  `olcumler/a7_cikti/sonuc.txt`.

### A65. Bayat ligand defteri: sayfa iki ayrı koşumu tek koşum gibi anlatıyordu — KAPANDI (25 Aralık 2026) — ORTA

- **Nasıl bulundu:** A7 ölçümü sırasında. A7 maddesi "20 adayın 4'ü zaman
  aşımına uğruyor" diyordu; yerleştirme sonuçlarına bakınca 4 değil 1
  çıktı. Aradaki fark EGFR'nin **ligand defterinden** geliyormuş.
- **Sorun:** Defter (`results/tum_ligandlar_durum.csv`) 23 Aralık **04:10**'da,
  yerleştirme sonuçları (`results/docking_results.csv`) **04:12**'de
  yazılmış. Yani defter, o sonuçları değil bir ÖNCEKİ denemeyi
  anlatıyordu. Yayındaki EGFR sayfası aynı anda iki şey söylüyordu:
  tablo "21 ligand yerleştirildi", defter "4 ligand zaman aşımından
  düştü, 16 aday seçildi ama yerleştirilmedi". İkisi aynı koşum değildi;
  defterin 'aday_secildi_yerlestirilmedi' dediği 16 molekül sonuçlarda
  **yerleştirilmiş** olarak duruyordu.
- **Sebebi:** Aşama 7'deki `defteri_gerekirse_uret()` defteri yalnızca
  **yoksa** üretiyordu ("var olan deftere dokunulmaz"). Bu kural
  kullanıcının elle ürettiği defteri korumak için konmuştu, ama bayat
  defteri de koruyordu.
- **Düzeltme:** Aşama 7 artık defterin yaşını yerleştirme sonuçlarıyla
  karşılaştırıyor. Defter sonuçlardan eskiyse **yeniden üretiliyor**
  (defter bir hesap değil, önceki aşamaların eserleri arasındaki küme
  farkı; yeniden üretmek sonucu değiştirmez). Yeniden üretilemezse eski
  dosya silinmiyor ama sayfa "bu defter yerleştirme sonuçlarından ESKİ,
  sayılar çelişirse doğru olan tablodur" diye **yazıyor**.
- **Sonuç:** EGFR defteri yeniden üretildi; sayfadaki çelişki kalktı.
  Diğer dört hedefin defteri tutarlıydı (tamam + raporda_yok = yerleştirilen).
- **Testler:** `test_asama7.py` içinde 4 yeni denetim (yaş karşılaştırması
  var mı, bayat defter yeniden üretiliyor mu, üretilemezse sayfa söylüyor
  mu, sebep kayda geçiyor mu).

- **AYNI YERDE İKİNCİ KUSUR (aynı gün bulundu ve kapatıldı):** defter
  "yerleştirildi ama **nihai sıralama tablosuna girmedi**" diyordu, oysa o
  moleküller sayfanın sıralama tablosunda **duruyor** — defter yalnızca
  `top10_lead_candidates.csv` (ilk-10 kısa liste) ile karşılaştırıyor.
  Yani "rapor" iki ayrı şey demek oluyordu ve okuyan kişi tabloda GÖRDÜĞÜ
  molekül için "rapora girmedi" yazısını okuyordu. Özet cümlesi de aynı
  hatayı yapıyordu: "190 tanesi rapora girmedi" diyordu ama bunların 10'u
  tablodaydı. Yeni cümle: "Girdide 200 ligand vardı (pozitif kontrol
  kütüphaneye dahil değildir). 20 tanesi yerleştirildi ve bu sayfanın
  sonuç tablosunda yer alıyor; bunlardan 10 tanesi ilk-10 kısa listesine
  girdi. 180 ligand hiç yerleştirilmedi." (4 denetim daha.)

### A24. Veber kuralının sınırında sürüm farkı var — KAPANDI (25 Aralık 2026; sınır özgün makaleden doğrulandı) — DÜŞÜK

- **Soruydu:** ChemAxon'un belgesi Veber'i "dönebilen bağ < 12" diye yazıyor,
  bu projedeki kod "≤ 10" kullanıyor. Hangisi özgün makaledeki sınır?
- **Cevap (PubMed, 25 Aralık 2026):** Veber D.F. ve ark., *Molecular properties
  that influence the oral bioavailability of drug candidates*, J. Med. Chem.
  2002, 45(12), 2615-2623, doi:10.1021/jm020017n (PubMed 12036371). Özet aynen
  şöyle diyor: moleküller yalnızca şu iki ölçütü karşılıyorsa — **(1) 10 ya da
  daha az dönebilen bağ** ve **(2) kutupsal yüzey alanı 140 Å² ya da altı (ya da
  12 ya da daha az hidrojen bağı verici + alıcı)** — sıçanda iyi ağızdan alım
  olasılığı yüksektir.
- **Sonuç:** koddaki **10 ve 140 DOĞRU.** Karışıklığın sebebi de ortaya çıktı:
  başka kaynaklarda geçen **"12", dönebilen bağ değil**, kutupsal yüzeye
  ALTERNATİF olan hidrojen bağı sayısıdır.
- **Yolda çıkan ikinci şey (A64 olarak açıldı):** makaledeki ölçüt (2) bir
  **"ya da"**dır; bu projedeki kod yalnızca TPSA dalını uyguluyor, yani kural
  makaledekinden **biraz daha sıkı**. Ölçüldü: 4 268 moleküllük CMNPD
  kütüphanesinde Veber'in düşürdüğü 1 115 molekülün **109'unu (%2,55)**
  alternatif dal kurtarırdı. Davranış **değiştirilmedi** (eleyen kapıyı
  gevşetmek Arat'ın kararı).
- **Yapılan:** `src/filtreler.py` → `VEBER["kaynak"]`a DOI eklendi,
  `VEBER["not"]` doğrulanmış metinle değiştirildi, uygulanmayan alternatif
  `hbd_hba_toplam_max: 12` olarak kayda geçti. `src/common.py` artık eşikleri
  **kendi içine yazmıyor**, `filtreler.VEBER`den okuyor (A48: tek kaynak; iki
  yerde yazılıyken biri değişse öteki sessizce eski sınırla ölçerdi).
  `tests/test_filtreler.py` 74 → **78** denetim.
- **Not:** DOI yayındaki beş sayfaya **henüz çıkmadı**: oradaki filtre
  kaynakları aşama 2'nin özetinden geliyor ve o özetler günler önce yazıldı.
  Aşama 2 bir sonraki koşumda yeniden koştuğunda kendiliğinden girecek. Kendi
  koşum sayfasının listesi (`docs/hesapla-hedefler.json`) bugün güncellendi.

### A44. BBB modelinin kaynağı ve başarısı SİTEDE YAZMIYOR — KAPANDI (25 Aralık 2026; doğrulandı, iş zaten yapılmıştı) — ORTA

**25 Aralık 2026 — KAPANIŞ.** Madde "AÇIK" duruyordu ama istediği üç şeyin
**üçü de** yapılmıştı; liste bayatmış. Kodda ve üretilmiş sayfada tek tek
ölçüldü:
1. **Künyede model kartı var:** `src/07_yayinla.py` künyeye `bbb_kart` koyuyor
   ve yöntem metnine *"BBB MODELİ (bu koşumda ELEME YAPAN ölçüt)"* paragrafını
   yazıyor: kaynak B3DB, 7 592 molekül (6 073 eğitim / 1 519 test), bölme
   Bemis-Murcko iskelet 80/20, test ROC-AUC 0,9191, dengeli doğruluk, MCC,
   eşik p ≥ 0,50 — eşiğin bir **sözleşme** olduğu da yazılı.
2. **Uygulanabilirlik ölçülüyor ve yazılıyor:** *"BBB MODELİNİN KAPSAMI"*
   paragrafı ("166 / 201 molekül (%83) eğitim setindeki en benzer moleküle
   0,3'ten uzak") ve devamı: *"BBB olasılığı bir tahmin değil bir
   EKSTRAPOLASYONDUR."*
3. **Tabloda molekül başına kolon var:** `bbb_yakinlik` — başlığı "BBB modeline
   yakınlık", P-gp/hERG/CYP/DILI/Ames kolonlarıyla aynı biçimde.

Kapanış A53/A54 çalışmalarında (23-24 Aralık) olmuş; o oturumlar maddeyi
işaretlemeyi atlamış. Maddenin tamamı aşağıda duruyor.

**Maddenin ilk hâli (kayıt için duruyor):**

- **Durum:** AÇIK. 23 Aralık 2026'da A22/A23'ü siteye taşırken bulundu.
- **Sorun:** Aşama 2 BBB modelinin künyesini (`bbb_model_card`: kaynak
  B3DB, eğitim seti 7 742 molekül, iskelet bölmesinde test ROC-AUC 0,9125)
  özetine yazıyor ama **aşama 7 bunu hiç okumuyor.** Sitede tabloda
  yalnızca `BBB olasılık` sayısı görünüyor; okuyucu bu sayının hangi
  veriyle eğitilmiş bir modelden geldiğini, ne kadar isabetli olduğunu ve
  hangi eşikle kullanıldığını göremiyor.
- **Neden önemli:** kural 7 — "her eşik ve filtre kaynaklı olmalı".
  Dahası artık tutarsızlık var: P-gp ve hERG kendi kaynağını, eşiğini ve
  ölçülen başarısını sitede yazıyor (23 Aralık), BBB yazmıyor. BBB bu
  projede ELEME yapan bir ölçüt — yani P-gp/hERG'den daha ağır bir
  sorumluluk taşıyor ve daha az şeffaf.
- **Uygulanabilirlik de eksik:** P-gp/hERG için her molekülün modele
  yakınlığı ölçülüp yazılıyor. BBB modeli de aynı sorunu taşıyor olabilir
  (B3DB de ağırlıklı olarak sentetik ilaç kimyası); ölçülmedi. Ölçülmeli.
- **Ne yapılacak:** aşama 7'nin künyesine `bbb_model_card` eklensin, yöntem
  metnine P-gp/hERG'inkine benzer bir paragraf yazılsın (kaynak + eşik +
  ölçülen başarı), ve BBB modeli için de uygulanabilirlik (eğitim setine
  yakınlık) ölçülüp tabloya bir kolon olarak eklensin.
- **Kaynak:** `src/07_yayinla.py` → `koken_bilgisi()`;
  `src/02_bbb_admet.py` → özetteki `bbb_model_card`.

**ÖLÇÜLDÜ — 23 Aralık 2026 (Arat'ın isteğiyle).** A44 açılırken iki şüphe
vardı. İkisi de ölçüldü; biri doğrulandı, biri ÇÜRÜTÜLDÜ.

**(1) Uygulanabilirlik — DOĞRULANDI.** Kütüphaneden BBB eğitim setine
(B3DB, 7 742 molekül) en yakın komşu Tanimoto benzerliği:

| | P-gp | hERG | **BBB** |
|---|---|---|---|
| Kütüphaneden eğitim setine (ortanca) | 0,197 | 0,197 | **0,224** |
| 0,30'un altında kalan | %90 | %93 | **%83 (166/200)** |
| Kütüphanenin en benzer molekülü | 0,46 | 0,42 | **0,80** |

BBB de aynı sorunu taşıyor, birazcık daha hafif. Önemli fark: BBB'de tavan
0,80'e çıkıyor (ötekilerde 0,46'ydı), yani kütüphanenin KÜÇÜK bir kısmı
gerçekten BBB eğitim verisine yakın. Demek ki BBB modeli bu kütüphanenin bir
bölümünde meşru konuşuyor, çoğunda konuşmuyor — ve bu ayrım şu an sitede hiç
görünmüyor, her adaya aynı güvenle bir sayı veriliyor. **Sonuç: eklenecek
şey tek bir cümle değil, molekül başına bir yakınlık kolonu olmalı** (P-gp ve
hERG'de yapıldığı gibi; hazır kod `src/admet_modelleri.py` →
`uygulanabilirlik()`).

**(2) "0,9125 şişmiş olabilir" şüphesi — ÇÜRÜTÜLDÜ, sızıntı YOK.**
Eğitim verisinde bulunan çelişki (aşağıda) ROC-AUC'yi şişirmiş olabilir diye
düşünüldü. Bölme birebir yeniden üretildi
(`C.scaffold_split(sizes=(0.8, 0.0, 0.2))`, `tr = tr + va`) ve model yeniden
eğitildi:

| Ölçüm | Sonuç |
|---|---|
| Eğitim / test | 6 193 / 1 549 |
| **Girdi satırı eğitimde de bulunan test molekülü** | **0 (%0,00)** |
| ROC-AUC, tam test seti | 0,9125 |
| ROC-AUC, sızıntısız test seti | **0,9125 (aynı)** |
| Çelişkili grupların bölmeyi aşanı | **0** (92'si tamamen eğitimde, 39'u tamamen testte) |

İki sayının birebir aynı olmasının sebebi: çıkarılacak bir şey yok. Kart
değerinin (0,9125) birebir yeniden üretilebilmesi, bölmenin doğru
kopyalandığının kanıtı. **Sebep de anlaşıldı:** iskelet bölmesi koruyor —
stereoizomerler aynı Bemis-Murcko iskeletini paylaştığı için hep aynı kovaya
düşüyorlar. **A44'ten bu şüphe düşürülmüştür.**

**(3) Eğitim verisinde çelişki — GERÇEK, ama suçu sızıntı değil.** Modelin
KENDİ girdisi üzerinden ölçüldü (sayım parmak izi + 8 tanımlayıcı; ilk
ölçümdeki bit parmak izi değil, çünkü model neyi görüyorsa çakışma da onun
üzerinden tanımlanmalı):

- 7 742 molekül → yalnızca **3 975 benzersiz girdi satırı**
- **5 250 molekül (%67,8)** bir başkasıyla aynı satıra düşüyor
- **131 çelişkili grup, 429 molekül (%5,54):** aynı girdi, zıt etiket
- Geçersiz SMILES: **0** — yani çakışmalar gerçek, sıfır satırından doğan
  sahte çakışma değil (bu yanlış alarm özellikle elendi)
- Tekrar eden SMILES: **0** — veri o anlamda temiz

Sebebi örneklerde apaçık, stereoizomerler ve E/Z izomerleri:

```
O=C1CN(/N=C/c2ccc([N+](=O)[O-])o2)C(=O)N1   etiket 0
O=C1CN(N=Cc2ccc([N+](=O)[O-])o2)C(=O)N1     etiket 0
O=C1CN(/N=C\c2ccc([N+](=O)[O-])o2)C(=O)N1   etiket 1
```

B3DB bunları ayrı satır sayıp farklı BBB etiketi veriyor; Morgan parmak izi
(kiralite kapalı) ayırt edemiyor. **Bu bir ölçüm hatası değil, bir TEMSİL
eksikliği:** modelin girdisi, veri kaynağının anlamlı saydığı bir bilgiyi
görmüyor.

**Etkisi TERS YÖNDE, ve ölçüldü.** Çelişkili satırlar skoru şişirmez,
DÜŞÜRÜR: test setinde aynı girdiye zıt iki cevap varsa model ikisini birden
doğru bilemez.

- Test setindeki çelişkili molekül: **123 / 1 549 (%7,94)**
- Eğitim setindeki: 306 / 6 193 (%4,94)
- Test setinde **kaçınılmaz yanlış: 45 molekül**
- **Ulaşılabilir en iyi doğruluk: %97,09** — model ne kadar iyi olursa olsun
  bu tavanı aşamaz

**Karşılaştırma, kendi modellerim de denetlendi** (ROC-AUC sayılarını bu
oturum yayınladı, sorumluluğu burada):

| | Çakışan molekül | Çelişkili etiket |
|---|---|---|
| P-gp | %10 | **%0,7** |
| hERG | %8 | **%1,3** |
| **BBB** | **%67,8** | **%5,54** |

P-gp/hERG normal gürültü seviyesinde. Sebebi de belli: `admet_modelleri.py`
bir molekülün birden çok ölçümünde **ortanca** alıp tek satıra indiriyor, o
yüzden aynı molekül iki kez girmiyor. `load_bbb_dataset()` böyle bir adım
yapmıyor.

**ÖNERİ (karar verilmedi):** `load_bbb_dataset()`'e, aynı girdi satırına
düşüp çelişkili etiket taşıyan grupları birleştiren ya da atan bir adım; ve
atılan sayının model kartına **yazılması** (sessizce atmak yasak, kural 7).
Bunun ROC-AUC'yi yükseltmesi beklenmez — tavanı kaldırır, gürültüyü azaltır.

**Ölçüm betikleri:** bu ölçüm tek seferlik koşuldu ve depoya alınmadı; sayılar
yukarıda duruyor. Yeniden ölçmek isteyen `C.scaffold_split` + `C.morgan_features`
ile birebir tekrarlayabilir (0,9125 çıkıyorsa bölme doğru kopyalanmıştır).

**Durum: KAPANDI (23 Aralık 2026).** Üç iş de yapıldı, bir de ölçerken yeni
bir şey bulundu.

**(a) Künye artık sitede.** Aşama 7 `bbb_model_card`'ı okumuyordu; şimdi
okuyor. Sayfada BBB modelinin kaynağı (B3DB), eğitim/test bölmesi
(6 193 / 1 549), bölme türü (iskelet, 80/20), girdisi ve **ölçülen başarısı**
(ROC-AUC 0,9125, dengeli doğruluk 0,8221, MCC 0,6428) yazıyor; eşiğin
(p ≥ 0,50) bir ölçüm değil **sözleşme** olduğu da. Hiçbir sayı sabit
yazılmadı: hepsi o koşumun kendi kartından geliyor. Kart yoksa sayfa bunu
söylüyor ("BBB model künyesi YOK ... doğru söz 'bilinmiyor'dur") — boş bir
künye yazmaktansa künyenin olmadığını söylemek.

**(b) %97,09 tavanı artık her koşumda ölçülüyor.** Yukarıdaki çelişki
ölçümü tek seferlikti ve depoda değildi; şimdi `_celiski_olc()` olarak boru
hattının içinde ve her eğitimde yeniden hesaplanıyor (satırlar haslenerek
gruplanıyor; `np.unique(axis=0)` 7 742 × 2 056'lık matriste gereksiz
pahalı). **Dokuz sayının dokuzu da yukarıdaki ölçümle birebir tuttu:**
benzersiz girdi 3 975, çakışan 5 250 (%67,81), çelişkili 131 grup / 429
molekül (%5,54), testte çelişkili 123, kaçınılmaz yanlış 45, tavan 0,9709.
Sayfa bunu yazıyor ve çelişkinin skoru **şişirmediğini, düşürdüğünü**
söylüyor.

**(c) Molekül başına yakınlık kolonu eklendi.** `bbb_yakinlik`, P-gp/hERG'in
kullandığı aynı makineden (`admet_modelleri.uygulanabilirlik`) geliyor; BBB
eğitim seti zaten `bbb_training_set.csv` adıyla duruyordu, paylaşılan
önbellekte de o dosya var. Kolon aşama 2 → 6 → 7 boyunca taşınıyor
(iki listeye de eklenmesi gerekti, yoksa sayfaya hiç ulaşmıyordu) ve
arayüzün iki görünümünde de yazıyor (A18: Arat dışarıdan bakandan az şey
görmemeli). Ölçülen: **166 / 201 molekül (%83) eğitim setine 0,3'ten uzak,
yakınlık ortancası 0,224.**

**(d) ÖLÇERKEN BULUNAN YENİ ŞEY: pozitif kontrol BBB eğitim verisinin
İÇİNDE.** İlk koşumda kütüphanenin en yakın molekülü **1,0** çıktı; oysa bu
maddenin kendi ölçümü 0,80 diyordu. Bakıldı: 1,0 olan tek molekül
**Erlotinib, yani pozitif kontrol** — onaylı bir ilaç olduğu için B3DB'nin
içinde. Kütüphanenin gerçek tavanı 0,80 (CMNPD4192), yani maddedeki sayı
doğruymuş; benim özetim kontrolü kütüphaneye karıştırıyordu. İki sonucu
oldu:
1. Özet artık en yükseği **yalnızca kütüphaneden** hesaplıyor, kontrolü ayrı
   alanda tutuyor.
2. Sayfaya yeni bir paragraf eklendi: **kontrolün BBB olasılığı bir tahmin
   değildir**, modelin ezberinden gelebilir; adaylarınki gelemez. Bu yüzden
   tablodaki BBB sayıları kontrol ile adaylar arasında doğrudan
   kıyaslanmamalı. Docking/konsensüs tarafındaki referans karşılaştırması
   bundan etkilenmiyor — orada ölçülen şey bağlanma, BBB değil.

**(e) A48'in tuzağı burada da vardı ve kapatıldı.** `train_bbb_model` de
diskte model+kart görünce kartın güncelliğini sormadan erken dönüyordu;
yani karta eklediğim alanlar hiç görünmeyecekti. `config.BBB_KART_SURUMU`
tek kaynak oldu (hem kartın içinde, hem paylaşılan önbelleğin parmak
izinde), kart eskiyse model sessizce kullanılmak yerine yeniden eğitiliyor.

**Ölçülen sonuç: hiçbir eski sayı değişmedi.** BBB modeli yeniden eğitildi
ve kartın bütün sayıları birebir aynı çıktı (ROC-AUC 0,9125, doğruluk
0,8199, dengeli 0,8221, MCC 0,6428, 7 742 / 6 193 / 1 549). Beş hedefin
`veri.json` dosyalarında ortak kolon tanımlarının **hiçbiri** değişmedi,
silinen kolon yok, 21 molekül satırının **hiçbir alanı** değişmedi;
eklenen tek şey `bbb_yakinlik`.

**ÖNERİ hâlâ AÇIK ve bilerek yapılmadı:** `load_bbb_dataset()`'te çelişkili
grupları birleştirme/atma adımı. Karar verilmemişti; bu iş yalnızca durumu
**görünür** kıldı, veriyi değiştirmedi. Tavanı kaldırmak isteyen için ölçüm
artık hazır. **Bu öneri artık kendi maddesi: A53** (dört yol ve her birinin
bedeli orada yazılı; karar Arat'ın).

**Testler:** `test_asama7.py` 273 kontrol (23'ü yeni: künyenin dört
paragrafı, fikstürden gelen sayılar, kart yoksa dürüstlük cümlesi, kontrol
paragrafı, sürüm denetimi), `test_onbellek.py` 144 (4 yeni: parmak izinde
kart sürümü, sürüm artınca parmak izinin değişmesi). Tam paket: 29 süit,
**2 846 kontrol, 0 başarısız.**

### A63. KÜNYEDEKİ "KOŞUM PLATFORMU" SAYFAYI ÜRETEN MAKİNEYİ YAZIYORDU — KAPANDI (25 Aralık 2026) — ORTA

- **Kusur:** `src/07_yayinla.py` künyeyi kurarken
  `"platform": s0.get("platform") or config.platform_adi()` diyordu. Aşama 0'ın
  özeti yoksa alan, **sayfayı üreten** makinenin adına düşüyordu. Yayındaki beş
  örnek sayfanın hepsinde "Koşum platformu: WSL2" yazıyordu; oysa o makine
  yalnızca sayfayı üretmişti. Koşum Colab'da yapılıp sayfa Windows'ta üretilseydi
  künye **"Windows"** diyecekti — düpedüz yanlış. (Kural 7: kaynağı olmayan bilgi
  bilgi değildir; yanlış cevap "bilinmiyor"dan kötüdür.) A61/2 kaydında
  "ayrı madde hak ediyor" diye işaretlenmişti.
- **Doğrulandı (düzeltmeden önce):** beş `docs/<hedef>/veri.json` dosyasının
  künyesinde `platform: "WSL2"` yazıyordu ve hiçbir hedefin
  `00_setup_summary.json` dosyası yoktu — yani değer **tamamen** yayın
  makinesinden geliyordu.
- **Düzeltme:** değer artık yalnızca **koşumun kendi kayıtlarından** geliyor.
  Önce aşama 0'ın okunaklı adı ("Colab", "WSL2"); yoksa aşama 4 → 5 → 3 → 1 → 6
  özetlerinin `_versions.platform` alanı (bunu `common.write_summary` her aşamada
  kendiliğinden yazıyor, yani o aşamayı **koşan** makinenin kaydı). Hiçbiri
  yoksa künye *"bilinmiyor — bu koşumun aşama özetlerinde yazmıyor"* diyor;
  yayın makinesine **asla** düşmüyor. Değerin yanında **nereden okunduğu**
  yazıyor.
- **İki satır daha:** *"Sayfayı üreten makine"* ayrı bir satır oldu (bilgi
  kaybolmadı, yalnızca doğru adı aldı) ve *"Koşum tarihi"* geldi — aynı
  kayıttan, "koşum makinesinin yerel saati" notuyla. Sayfanın üst satırındaki
  tarih artık açıkça **"sayfa üretimi"** diyor; kendi koşum sayfasında da
  "Tarih" yerine "Sonuç sayfasının üretim tarihi" yazıyor.
- **Yeni değerler (beş örnek koşum, ölçüldü):** Koşum platformu
  `Linux-4.4.0-19041-Microsoft-x86_64-with-glibc2.43 — kaynak: aşama 4 özeti`,
  koşum tarihi EGFR için `2026-12-23 04:12:04`, sayfa üretimi
  `2026-12-24 22:45 UTC` — yani koşum ile yayın arasında **iki gün** varmış;
  eski künye bunu tek bir satırda birbirine karıştırıyordu.
- **Denetimler:** `tests/test_asama7.py`'ye 11 denetim (kaynak kodda eski
  `or platform_adi()` kalıbı yok; aşama sırası; hiçbir kayıt yoksa uydurma yok;
  künyede sebep yazılı; üreten makine ayrı satırda), `tests/test_is_kuyrugu.py`'ye
  4 denetim (kendi koşum sayfasının künyesi). `test_asama7` 346 → **357**,
  `test_is_kuyrugu` 526 → **530**.

### A62. SAYFALAR ÇOK UZUN, TEMA YOK — KAPANDI (25 Aralık 2026; üç sayfada da yayında)

**İstek (Arat, 25 Aralık):** *"site arayüzünde tüm sayfalar çok uzun kaydır
kaydır bitmiyor. mesela 2d ve 3 de pozlama için ayrı bi sekme açabiliriz
grafikler için de, farklı temalar ekleyebiliriz güzel bi arayüz haline
getir."* Üç soru soruldu, kararlar:

1. **Sekme düzeni:** "Yapılar" sekmesinin İÇİNDE `2B | 3B` alt sekmesi
   (Arat: *"2d ve 3d aynı sekmelere koymak ta mantıklı belki sekme içinde
   sekme ile ayırabiliriz"*). Ayrıca: *"3b görüntünün küçük bi ekrana
   sıkışmasını istemiyorum, Vina gibi Schrödinger gibi büyük bi ekranda
   güzel bi 3d verisi vermek istiyorum."*
2. **Tema:** *"cihazın kendi ayarına göre açılsın ama farklı renklerde
   olsun, hatta sadece renk değil tema olarak değişsin genel, mesela
   yılbaşı gibi seçenekler olsun."*
3. **Kapsam:** hepsi — yayındaki sayfalar + kendi koşum sayfası.

**Yapılan.**

- **Sekmeler tek koddan (`docs/sekme.js`).** Üç yüzeyin üçü de (kendi koşum
  sayfası, `docs/<hedef>/sonuc.html`, tek sayfa `docs/index.html`) aynı
  dosyayı kullanıyor. Yayın sayfası beş dış sekmeye bölündü: **Özet ·
  Adaylar · Yapılar · Grafikler · Yöntem ve sınırlar**; "Yapılar"ın içinde
  **2B çizimler | 3B poz** alt sekmesi. Kendi koşum sayfasındaki rapor da
  aynı beşe bölündü (sonuncusu "Ham tablolar"). Üst sekmeler (Tara /
  Sonuçlar / Nasıl çalışıyor / Gizlilik ve SSS) da artık bu ortak koddan;
  `hesapla.js`teki ikinci sekme kodu (`SEKMELER`, `sekmeleri_kur`) silindi.
  ARIA tablist/tab/tabpanel, ok tuşları, Home/End, roving tabindex.
- **Boş sekme olmaz.** Çizim, grafik ya da poz yoksa sekme SEBEBİYLE
  duruyor ("çizim yok: RDKit kurulu değildi" gibi) — boş bölüm "sonuç yok"
  diye okunurdu (kusur 35 ailesi).
- **Temalar (`docs/temalar.css` + `docs/tema.js`).** Varsayılan **cihazın
  kendi ayarı**; seçenekler: Açık, Koyu, **Deniz**, **Yılbaşı**, **Yüksek
  karşıtlık**. Seçim yalnızca tarayıcıda saklanıyor (`localStorage`),
  sunucuya gitmiyor; bu artık gizlilik listesinde de **yazıyor**. Yılbaşı
  temasında sayfanın üstünde kırmızı/yeşil/altın bir şerit var.
- **Renkler TEK KAYNAK.** Üç sayfanın CSS'i ham renk yazmıyor; hepsi
  `temalar.css`teki değişkenlerden geliyor (tek istisna: 2B çizim kartının
  bilinçli beyaz zemini — SVG bağları siyah çiziliyor). Eskiden
  `hesapla.html`de 59 renk ve 20'den fazla `prefers-color-scheme` kopyası
  vardı. **A58'de tek sayfa karanlık kipe kapatılmıştı** (iki CSS
  birleşince gövde okunmuyordu); sebep ortadan kalktığı için o kısıt
  kaldırıldı.
- **Okunabilirlik ÖLÇÜLÜYOR, iddia edilmiyor:** `tests/test_tema.py` her
  temada 14 renk çiftinin WCAG karşıtlık oranını hesaplıyor (gövde yazısı
  ≥ 4,5; ikincil ≥ 3,0). Altı kip × 14 çift ölçüldü, hepsi geçti.
- **3B penceresi büyüdü.** Ölçü tek yerde (`temalar.css`):
  `clamp(360px, 72vh, 900px)`; 768 px'lik pencerede 553 px ölçüldü (eskiden
  440 px sabitti). **"Tam ekran" düğmesi** eklendi: tıklayınca pencere
  bütün ekranı kaplıyor (1024×768'de ölçüldü, tuval 2048×1536), Esc ya da
  aynı düğme kapatıyor. Tarayıcının kendi tam ekranı KULLANILMADI: sayfa
  bir çerçeve içinde açıldığında `requestFullscreen()` ne açılıyor ne hata
  veriyor, düğme sessizce hiçbir şey yapmış oluyordu (ölçüldü).
- **CSP'ye `style-src 'self'` eklendi** (`hesapla.html`): ortak renk dosyası
  engelleniyordu, sayfa renksiz açılıyordu. Gevşeme değil — `'unsafe-inline'`
  zaten daha geniş bir izindi; dışarıdan (CDN) hâlâ hiçbir şey inmiyor.
- **`file://` sözü duruyor:** `tema.js` ve `sekme.js` klasik betik (modül
  değil), çift tıklamayla açılan sayfada da çalışıyorlar.

**Ölçülen:** `tests/test_tema.py` 42 denetim; `test_is_kuyrugu` 526,
`test_tek_sayfa` 172, `test_asama7` 346, `test_kapak` 110. Tarayıcıda:
kendi koşum sayfası (iki kat sekme + 3B 731×553), `ache/sonuc.html`
(yılbaşı teması, beş sekme), tek sayfa (`#met`, 3B tam ekran). Konsol temiz.
**Ölçülmeyen:** gerçek bir telefonda görünüm; ekran okuyucuyla kullanım.

### A61. SİTE ARAYÜZÜNÜ GENEL OLARAK GELİŞTİR: SEKMELER, "NASIL ÇALIŞIYOR", MOLEKÜL ÇİZİMLERİ, 3B — KAPANDI (24 Aralık 2026; dört maddesi de yayında)

**İstek (Arat, 24 Aralık, düz oturumda):** `hesapla.html` hâlâ eksik hissettiriyor.
Sayfa tek uzun akış: 6 form adımı, durum, sonuç, tam rapor, gizlilik alt alta.
Arat sekmeler, sonuçların daha iyi gösterilmesi, 3B moleküler yapılar ve
"nasıl çalışıyor" anlatımı istiyor; **"genel bir geliştirme lazım."** Arat
önerilen sıra ve kapsam için "tamam, böyle olsun" dedi (aşağıdaki öneriler
düz oturumda çıkarıldı; ayrıntı kararlarını kod oturumu Arat'a SORSUN).

**Önerilen sıra (düz oturum, Arat onayladı):**
1. **Sekmeli yapı** (sayfa işi, düşük risk): ① Tara (bugünkü form) ② Sonuçlar
   (durum, aday tablosu, grafikler, tam rapor; iş bırakılınca kendiliğinden bu
   sekmeye geç) ③ Nasıl çalışıyor (sekiz adımın şeması: her aşama ne yapıyor,
   neden o kapı, BBB modelinin kaynağı ve başarısı (A44); metinler
   `src/sade_adimlar.py` ve katalogda var, sayfaya taşınır) ④ Gizlilik ve SSS.
2. **Moleküllerin 2B çizimi — KARAR VERİLDİ (Arat, 24 Aralık): YOL 1.**
   İşçi (`src/is_isci.py`, Colab'da zaten RDKit var) ilk N adayın çizimini
   SVG olarak hazırlayıp sonuç paketine koyar; sayfa yalnızca bu resimleri
   gösterir. Tarayıcıya RDKit İNDİRİLMEYECEK (5-10 MB ve CSP'ye WebAssembly
   izni gerektirirdi). Karar nedeni: sayfa hafif kalır, güvenlik kuralı
   gevşemez. Bilinen sınır: yalnızca işçinin çizdiği moleküller görünür;
   paket biraz büyür (aday başına birkaç KB tahmini, ÖLÇÜLMEDİ — ölç ve
   yaz). "Göndermeden önce SMILES çizimini gör" özelliği bu kararın
   KAPSAMINDA DEĞİL; istenirse sonradan ayrı madde (Yol 2).
3. **3B poz görüntüleyici** (en büyük iş; ayrıca Arat'ın kararı gerek):
   * **Pozlar sonuç paketine hiç girmiyor** (`src/is_isci.py` içinde
     `PAKET_KLASORLERI = ("site","results","logs","figures")`). İşçi en iyi
     pozları (SDF), yerleştirme kutusunu ve temizlenmiş reseptörü de pakete
     koymalı; **paket büyür** (bugün ~0,6–3,4 MB).
   * **Kütüphane:** eski Gradio 3Dmol.js'i dış CDN'den yüklüyordu; yeni
     sayfanın CSP'si dış betiğe izin vermiyor (anahtar sayfada duruyor), bu
     yüzden kütüphane sitenin KENDİ dosyası olarak konmalı (~yarım MB);
     **lisansı A35 kapsamında doğrulanmalı.**
   * Sayfa, yerleştirme pozunun bir TAHMİN olduğunu açıkça yazmalı.
   * **KARAR (Arat, 24 Aralık, düz oturumda): HEPSİ İLK SÜRÜME GİRSİN.**
     Tek kod oturumunda hepsi düzgünce yapılamıyorsa **oturum ikiye
     bölünür** (acele edip yarım bırakmak yerine). Önerilen bölme:
     **3a** = veri tarafı (işçi pozları/cebi/referansı/etkileşimleri pakete
     koyar, paket testi, boyut ölçümü, 3Dmol.js'in site dosyası olarak
     konması + lisans, CSP denetimi); **3b** = görüntüleyici (sayfa tarafı,
     kontroller, tablodan seçme, dışa aktarma, dürüstlük kutusu).
     **İlk sürümün kapsamı (hepsi):**
     1. **Her aday için 3 poz**, **en iyisi açıkça belirtilmiş** (Vina
        skoruyla yan yana); kullanıcı pozlar arasında geçebilir.
     2. **Referans bindirmesi:** kristaldeki gerçek ilaç (EGFR'de AQ4 gibi)
        pakete girer, aday onun üstüne bindirilip gösterilebilir.
     3. **Etkileşim çizgileri:** aşama 5'in PLIP çıktısı küçük bir dosya
        olarak pakete girer; hidrojen bağı vb. kesik çizgi + mesafe etiketiyle.
     4. **Kilit rezidüler** adlarıyla etiketli; **cep yüzeyi** (yağı seven/
        suyu seven bölge renkli).
     5. **Tablo/karttan seçince** 3B (ve 2B) güncellenir.
     6. **Dışa aktarma:** PNG ekran görüntüsü + PDB/SDF indirme.
     7. **Dürüstlük kutusu:** "Bu bir yerleştirme TAHMİNİDİR, kesin yapı
        değil"; Vina skoru yanında; redocking'i geçmeyen hedefte (örn. ca2)
        ek uyarı. Hidrojenler pakette durur, görüntüleyicide varsayılan gizli.
     **Kayıpsızlık ilkesi:** pozun koordinatları işçiden siteye değişmeden
     taşınır (yeniden küçültme/düzeltme YOK); Colab'daki poz ile sitedeki
     pozun aynılığı **testle** doğrulanır. **Paket büyümesi ÖLÇÜLSÜN ve
     buraya yazılsın:** düz oturumda yalnızca ham boyutlar görüldü (EGFR en iyi
     poz dosyası 43 KB, AChE 36 KB, reseptör 250-660 KB düz metin); sıkıştırılmış
     toplam ÖLÇÜLMEDİ, "birkaç yüz KB" tahmindir. **3Dmol.js lisansı** A35'te
     doğrulanmadan kütüphane siteye konmaz. Reseptör tek ortak cep dosyası
     olarak girer (adayların hepsi aynı cebe oturuyor); tam protein gerekirse
     boyutuyla birlikte Arat'a sorulur.
4. **Diğer fikirler (isteğe bağlı, hepsi için önce Arat'a sor):** ilerleme
   sırasında canlı adım şeması; ilk 10 aday için kart görünümü (çizim, skorlar,
   BBB geçişi, kapı etiketleri); "örnek sonucu aç" düğmesi (iş bırakmadan
   hazır bir örnek sonucu göstermek).

**(1) YAPILDI — 24 Aralık 2026 (ayrıntı: `DEVAM.md` §2.61).**
* **Dört sekme:** ① Tara ② Sonuçlar ③ Nasıl çalışıyor ④ Gizlilik ve SSS.
  Hiçbir metin silinmedi, sayfa bölündü. ARIA kalıbı (`tablist`/`tab`/
  `tabpanel`), ok tuşlarıyla gezinme, sekme değişince başa dönme.
  **Sekme adı adrese yazılmıyor:** adresin `#` kısmı eşleştirme dizesini
  (şifre anahtarını) taşıyor; oraya yazmak dizeyi bozardı — denetimle
  korunuyor. **Hata kutusu sekmelerin dışında**, yoksa başka sekmedeyken
  gelen hata sessizce gizlenirdi.
* **İş bırakılınca** sayfa kendiliğinden "Sonuçlar"a geçiyor ve sekme
  başlığında durum rozeti (`• çalışıyor`) duruyor. **Davranış değişti:**
  form artık kaybolmuyor (eskiden gizleniyordu), ama ikinci iş aynı
  sayfadan açılamıyor — açılsaydı birincinin dizesi adresten silinir ve
  geri getirilemezdi. Düğme kilitleniyor ve **sebebi ekranda yazıyor**.
* **"Nasıl çalışıyor" sekmesi:** sekiz adım (ilerleme ekranıyla aynı
  kurucudan), 14 hedefin kapısı ve gerekçesi kaynağıyla, BBB modelinin
  kaynağı/bölmesi/eşiği, filtre tablosu (`filtreler.kaynak_tablosu()`),
  bilerek eklenmeyenler, dokuz ADMET ucu. **Sayfaya tek bir eşik ya da
  sayı elle yazılmadı**; hepsi `src/hesapla_hedef_listesi.py`'nin ürettiği
  `docs/hesapla-hedefler.json` içinden, projenin kendi tek kaynaklarından
  geliyor. **ROC-AUC bilerek yazılmadı:** o sayı koşumun kendi künyesine
  ait; sayfa sayının nerede durduğunu söylüyor. (A44'ün sayfa tarafı budur;
  **A44 kapanmadı** — aşama 7'nin künyesi ve uygulanabilirlik kolonu duruyor.)
* **SSS:** dokuz soru. Süre sorusu ölçüleni (32 dakika) ve ölçülmeyeni ayrı
  yazıyor; **sayfanın 1000 molekül kabul edip bir koşumda 200 ligand
  işlediği** artık kullanıcının önünde.
* **Yolda bir yanlış cümle düzeltildi:** gizlilik bölümü sunucunun canlı
  davranışını ve sayfanın gerçek tarayıcıda denenmesini hâlâ "ölçülmedi"
  diye sayıyordu; ikisi de 24 Aralık'ta ölçülmüştü. Ölçülen ve ölçülmeyen
  ayrıldı, geri dönüşü engelleyen denetim kondu.
* **ÖLÇÜLDÜ:** gerçek tarayıcıda dört sekme, iş bırakma (yerel Worker),
  düğme kilidi, rozet; telefon genişliğinde yatay taşma yok.
  `tests/test_is_kuyrugu.py` **325 → 385 denetim** (+61; bu süitin 24 Aralık kaydındaki "303" sayısı o gün eksik yazılmış, ölçülen değer 325'ti).
* **ÖLÇÜLMEDİ:** gerçek Colab'da koşan bir işçiyle bu sekmelerin yan yana
  denenmesi (sonuç ekranı daha önce gerçek paketle ölçülmüştü).

**(2) YAPILDI — 24 Aralık 2026 (ayrıntı: `DEVAM.md` §2.62).** Arat'ın
kararı "işçi üretsin" uygulandı.
* **Aşama 7 çiziyor** (`cizimleri_uret`): ilk `config.SITE_CIZIM_SAYISI`
  (10) adayın yapısı SVG olarak `site/cizimler/NN-<kimlik>.svg` dosyalarına
  yazılıyor, `veri.json` satırı kendi çizimini `cizim` alanında gösteriyor.
  Sayı tek kaynakta; sayfaya elle yazılmadı. Tarayıcıya **hiçbir kimya
  kütüphanesi inmiyor**.
* **Gösteren yerler:** paketteki aşama 7 raporu (`site/index.html`) ve
  sonuç ekranı (`docs/hesapla.html` → Sonuçlar → tam rapor).
* **Güvenlik:** SVG sayfaya GÖMÜLMÜYOR, `<img src="blob:">` ile
  gösteriliyor (gömülü SVG'nin içindeki betik çalışır, `<img>` içindeki
  çalışmaz). Denemede pakete bilerek betikli bir SVG konuyor.
* **Sessiz düşme yok:** çizilemeyen molekülün sebebi satırda ve sayfada
  yazıyor; RDKit yoksa ya da pakette hiç çizim yoksa sebebi söyleniyor.
* **Doğruluk:** sayfa çizimin **düz şema** olduğunu, yerleştirme pozu
  OLMADIĞINI yazıyor; pozitif kontrolün çizimi "referans ilaç (aday
  değil)" diye işaretleniyor.
* **Testte yakalanan kusur:** ikinci koşumda önceki koşumun çizimleri
  klasörde kalıyor ve pakete giriyordu (bu koşumda olmayan bir molekülün
  resmi). Klasör artık her koşumda temizleniyor.
* **ÖLÇÜLDÜ (uçtan uca):** gerçek EGFR çıktısı paketlenip yerel Worker'a
  yüklendi; sayfa 10 çizimi gösterdi, altyazılar ve kontrol etiketi doğru,
  konsolda hata yok, 375 px'te taşma yok. **Boyut:** 10 SVG ham 155 kB,
  ZIP içinde ~22 kB (paketin yüzde biri kadar). `test_asama7.py`
  285 → **306**, `test_is_kuyrugu.py` 386 → **405**,
  `sonuc_paketi.test.mjs` 19 → **25**.
* **SİTEDEKİ BEŞ ÖRNEK KOŞUMA DA EKLENDİ** (Arat: "evet, ekle"). Beş
  hedefin aşama 7'si yeniden koştu, çizimler `docs/<hedef>/cizimler/`
  altına kondu, tek sayfa yeniden üretildi: **50 çizim, 0,7 MB**.
  `src/sonuc_gorunumu.py`'ye `cizimler/` yol satırı eklendi — olmasaydı
  elli resmin hepsi **kırık** çıkardı (sayfa çökmez, yalnızca bakarak
  görülür). Üretim **WSL2'de** yapıldı: künyedeki "Koşum platformu"
  satırı üreten makineyi yazıyor, Windows'ta üretmek yayındaki doğru
  kaydı (`WSL2`) sessizce bozacaktı. **Yolda yanlış bir cümle yakalandı:**
  aşama 7'nin şeridinde "ÖNİZLEME: bu yol henüz uçtan uca denenmedi"
  yazıyordu; 24 Aralık'ta yol baştan sona koştuğu için cümle yanlıştı ve
  bu yeniden üretimle sessizce yayına çıkacaktı. Şerit artık denenme
  durumu hakkında iddia taşımıyor (ölçüm tek yerde: `hesapla.html`);
  geri dönüşü engelleyen denetim kondu. Yayınlanan sayfalarda ayrıca
  üretim tarihi ve A56'nın şerit düğmesi güncellendi; **hiçbir sayı
  değişmedi**. ÖLÇÜLDÜ: tarayıcıda 50 çizimin hepsi yüklendi, kırık yok;
  hedef değişince yalnızca o hedefin çizimleri görünüyor.
  `test_tek_sayfa.py` 122 → **128**, tam paket **3492 denetim, 0 kaldı**.

**(4) KART GÖRÜNÜMÜ YAPILDI — 24 Aralık 2026 (ayrıntı: `DEVAM.md` §2.63).**
İlk 10 adayın her biri için kart: yapı çizimi + beş sayı (konsensüs,
tahmini pAktivite, Vina, referanstan fark, BBB) + filtre etiketleri +
ADMET uyarıları + yan hedef durumu. Hem sonuç ekranında hem yayındaki beş
örnek koşumda. A61/2'nin çizim galerisi kartın içine girdi.
* **Kart tablonun YERİNE geçmiyor:** 40 sütunlu tablo altında duruyor,
  kartta yazan her sayı orada da var ve kart bunu kendisi söylüyor
  ("özetidir").
* **Dürüstlük:** olmayan sayı "yok" diye yazılıyor (boş hücre "sonuç yok"
  diye okunur); ADMET'te uyarı taşıyanlar tek tek, temiz olanların sayısı;
  **ölçülmeyen uç nokta "temiz" sayılmıyor**; ekstrapolasyon söyleniyor;
  "yan hedef: ölçülmedi"nin ne demek OLMADIĞI bölüm başında bir kez
  yazıyor; pozitif kontrol "referans ilaç (aday değil)" diye işaretli.
* **Tek kaynak:** kartta hangi sayılar var → `KART_SAYILARI`, pakete
  (`veri.json` → `kart_sayilari`) yazılıp sayfaya gidiyor (sayfa kendi
  listesini tutmuyor; eski pakette liste yoksa sebebini söylüyor).
  Başlık/ondalık → `kolonlar`. **ADMET kademe sözcükleri** →
  `admet_modelleri.KADEME_*` sabitleri; tarayıcı için aynı sözcükler
  katalogda. Sayfa kademe sözcüğünü elle içermiyor; katalog gelmezse
  sınıflandırmıyor, etiketlerin tamamını yazıyor. Denetimler bunu koruyor.
* **ÖLÇÜLDÜ:** gerçek EGFR paketiyle sonuç ekranında 10 kart, konsolda hata
  yok, 375 px'te taşma yok; yayındaki tek sayfada AChE'ye geçince 10 kart,
  kırık resim yok. `test_asama7.py` 307 → **320**, `test_is_kuyrugu.py`
  405 → **416**, `test_tek_sayfa.py` 128 → **131**; tam paket **3519
  denetim, 0 kaldı**.
* **(4)'ÜN KALANI DA YAPILDI — 24 Aralık 2026 (ayrıntı: `DEVAM.md` §2.64):**
  * **Canlı adım şeması:** ilerleme çubuğunun üstünde sekiz aşama tek
    sırada; biten yeşil, süren mavi, sıradaki soluk; altında "8 aşamanın
    5. sırasındaki aşama sürüyor: Hedefe yerleştirme". Uzun adım listesi
    **yerinde duruyor**, şema onun yerine geçmiyor. Yeşil işaretin ne
    demek OLMADIĞI yazılı ("işçi o aşamayı GEÇTİ; sonuç doğru demek
    değil"); aşama bildirilmediyse şema boş bırakılmıyor. **Tek kaynak:**
    iki kelimelik adlar `sade_adimlar.KISA_ADLAR`, aşama sayısı listenin
    uzunluğu — sayfaya "8" yazılmadı.
  * **"Örnek sonucu aç" düğmesi:** iş bırakmadan, bitmiş **gerçek** bir
    koşumun paketi **kullanıcının kendi paketiyle aynı kodla** açılıyor
    (ayrı bir tanıtım ekranı değil). Paketi `src/ornek_paket.py`
    **işçinin kendi paketleme koduyla** hazırlıyor. Şerit hedefi ve
    tarihi **paketin künyesinden** okuyor, "bu senin koşumun değil"
    diyor, paketin şifresiz ve herkese açık olduğunu, kendi paketinin
    şifrelendiğini ve indirilen boyutu (1697 kB) yazıyor. İş bırakılınca
    örnek kapanıyor ve kartın **içi boşaltılıyor**.
  * **Yolda GERÇEK bir gizlilik kusuru yakalandı:** gerçek paketin
    CSV'leri ve günlükleri koşumu yapan makinenin tam yollarını
    (kullanıcı adı dahil) taşıyor — 10 dosyada 191 yer. Yayına çıkacaktı.
    Üretici artık **yalnızca mutlak yolları** `<yol-gizlendi>` ile
    değiştiriyor; göreli yollar ve **bütün sayılar** duruyor, sayfa bu
    tek değişikliği yazıyor. Kullanıcının kendi paketinde temizlik yok ve
    gerekmiyor (o paket hiçbir yere gitmiyor). `docs/` sayfalarında
    makine yolu olmadığı ayrıca ölçüldü.
  * **ÖLÇÜLDÜ:** örnek düğmesi 62 dosya / 10 grafik / 10 çizim / 11 ham
    tablo açtı, 10 kart çizdi; yerel Worker'da 4. aşama bildirilince şema
    0–3 yeşil, 4 mavi, çubuk %55; örnek açıkken iş bırakılınca örnek
    kapandı; 375 px'te taşma yok, konsolda hata yok.
    `test_is_kuyrugu.py` 416 → **450**.

**(3a) YAPILDI — 24 Aralık 2026 (ayrıntı: `DEVAM.md` §2.65).** Veri tarafı
bitti: görüntüleyicinin ihtiyaç duyduğu HER ŞEY artık sonuç paketine giriyor,
kütüphane sitenin kendi dosyası oldu ve lisansı doğrulandı. **(3b) hâlâ
açık:** görüntüleyicinin kendisi (sayfa tarafı).

* **Pakete giren altı dosya** (liste TEK yerde:
  `src/devam_paketi.py` → `SONUC_DOCKING_DOSYALARI` + `SONUC_DOCKING_DESENLERI`;
  işçi de, indirme paketi de oradan okuyor):
  `docking_poses_best.sdf` (en iyi poz; aşama 5/6 zaten onu okuyor),
  **`docking_poses_top3.sdf`** (aday başına 3 poz, her pozun kendi Vina skoru,
  en iyisi `en_iyi=1` ile işaretli), **`interactions.json`** (PLIP'in
  bulgularının küçük hali), `grid_box.json` (cep kutusu),
  `receptor_clean.pdb` (ortak cep dosyası) ve **`ligand_AQ4_crystal.sdf`**
  (kristaldeki gerçek ilaç; adı hedefe göre değiştiği için DESENLE aranıyor).
* **Poz sayısı tek kaynakta:** `config.SITE_POZ_SAYISI = 3` (Arat'ın kararı).
  Aşama 4 bu sayıyı oradan okuyor; testte de oradan okunuyor.
* **Etkileşim dosyası neden küçük:** PLIP'in kendi çıktısı gerçek EGFR
  koşumunda **19 MB** (her ligand için tam XML + protonlanmış kompleks) ve
  pakete giremez. Yeni dosya yalnızca çizgiyi çizmeye yeteni taşıyor: tür,
  rezidü+zincir, **mesafe** ve çizginin **iki uç noktasının koordinatı** —
  ölçüldü: 24 ligand, 166 etkileşim, **27,2 kB ham / 3,8 kB sıkışık**.
  Dosya **hangi poz için** çıkarıldığını kendi içinde yazıyor (`hangi_poz: 1`),
  çünkü aşama 5 etkileşimleri yalnızca en iyi poz için üretiyor; bu
  yazmasaydı görüntüleyici 2. pozu gösterirken 1. pozun çizgilerini çizerdi.
* **Anahtar = ligand kimliği, klasör adı değil.** PLIP klasörleri
  `guvenli_ad()` ile adlandırılıyor (`CMNPD31530` → `CMNPD31530_68b7eaa6`);
  eşleme üretirken yapılıyor, sayfanın klasör adından kimlik TAHMİN ETMESİ
  gerekmiyor. Raporu olmayan BİLİNEN ligand `raporsuz` listesine yazılıyor;
  tanımadığımız boş bir klasör (eski bir denemeden kalma) yanlış alarm
  üretmiyor.
* **PAKET BÜYÜMESİ ÖLÇÜLDÜ** (gerçek EGFR koşumu, 24 Aralık 2026) — düz
  oturumdaki "birkaç yüz KB" tahmini yerine gerçek sayılar:

  | dosya | ham | zip içinde |
  |---|---|---|
  | `docking_poses_best.sdf` | 42,0 kB | 7,4 kB |
  | `docking_poses_top3.sdf` (21 ligand × 3 poz) | 127,7 kB | 18,9 kB |
  | `interactions.json` | 27,2 kB | 3,8 kB |
  | `grid_box.json` | 0,2 kB | 0,1 kB |
  | `receptor_clean.pdb` | 197,5 kB | 50,5 kB |
  | `ligand_AQ4_crystal.sdf` | 2,5 kB | 0,5 kB |
  | **toplam** | **397,0 kB** | **81,2 kB** |

  İşçinin sonuç paketi: **1699,5 → 1782,9 kB** (+83,4 kB). Yayındaki örnek
  paket `docs/ornek/sonuc-paketi.zip`: **1696,6 → 1739,6 kB**. (Fark 81,2
  yerine 43,0 kB görünüyor; sebebi ölçüldü: paket bu kez başka bir makinenin
  zlib'iyle sıkıştı ve içindeki PNG'ler ~38 kB daha iyi sıkıştı. Dosya
  içerikleri birebir aynı.) **90 MiB'lık sonuç tavanının** yanında bu artış
  görünmez; en büyük hedefte bile reseptör birkaç yüz kB.
* **KAYIPSIZLIK TESTLE DOĞRULANDI.** Gerçek EGFR koşumunda SDF'e yazılan
  **63 pozun 63'ünün de** ağır atom koordinatları, Vina'nın yazdığı PDBQT
  MODEL'leriyle **birebir aynı** (3 ondalık). İlk ölçümde 12'si "farklı"
  göründü; sebebi arıza değil, Meeko'nun makrohalkaları esnetmek için
  PDBQT'ye koyduğu **sahte atomlardı** (`G0`/`G1`: gerçek atom değil,
  kopartılan bağın yer tutucusu) — onlar elenince fark kalmadı. Süitteki
  kalıcı denetim, yazma işinin koordinata dokunmadığını sınıyor ve
  `src/poz_ciktilari.py` içinde koordinat oynatan hiçbir çağrı
  (`EmbedMolecule`, `Optimize`, `MMFF`, `AlignMol`…) olmadığını denetliyor.
* **3Dmol.js LİSANSI DOĞRULANDI (A35'e satır eklendi): BSD-3-Clause.**
  Kaynak: `3dmol/3Dmol.js` deposunun kendi `LICENSE` dosyası ("is licensed
  under a BSD-3-Clause license") ve npm'deki 3.0.0 sürümünün `license`
  alanı. Dosya siteye **kendi klasöründe** kondu
  (`docs/vendor/3Dmol.es6-min.js`, 578,9 kB; ES modül sürümü),
  CDN kullanılmıyor; BSD-3'ün şartı gereği telif başlığı dosyanın içinde
  korundu ve lisans metni `docs/vendor/3Dmol-LICENSE.txt` olarak yanında
  yayımlanıyor.
* **CSP DENETİMİ YAPILDI — sayfanın güvenlik kuralını GEVŞETMEK GEREKMEDİ.**
  Kütüphane, `default-src 'none'; script-src 'self'` altında gerçek
  tarayıcıda yüklendi: 81 dışa verilen ad, `GLViewer`/`createViewer` yerinde,
  **konsolda tek hata yok**; küçük bir SDF açılıp çizildi (WebGL tuvali
  640×480, 3 atom okundu). Ölçülen üç ayrıntı:
  1. Dosyada bir `eval(` var ama yalnızca **metin olarak verilen geri
     çağırmalar** için (`makeFunction`); biz öyle bir şey vermiyoruz, o yol
     hiç çalışmıyor. `new Function` ve dinamik `import()` hiç yok.
  2. `new Worker` var (yüzey hesabı için), **ama** kütüphane
     `$3Dmol.SurfaceWorker` tanımlı değilse kendiliğinden **eşzamanlı**
     yüzey hesabına düşüyor. ES modül sürümü genel `$3Dmol` tanımlamıyor
     (ölçüldü: `typeof window.$3Dmol === "undefined"`), yani işçi yolu hiç
     denenmiyor ve CSP'ye `worker-src` eklemek gerekmiyor.
  3. `createObjectURL` hiç yok; `data:` resmi hiç yok.
* **Sayfa tarafı (bu maddede):** `docs/hesapla-sonuc.js` altı dosyayı
  okuyor (kristal ligandı dar bir desenle), **8 MiB'lık poz tavanı** var ve
  tavanı aşan dosya **sessizce atlanmıyor**, sebebi yazılıyor. Rapor ve örnek
  özetleri "N yerleştirme dosyası" diyor ve **3B'nin henüz olmadığını açıkça
  söylüyor** — "boş hücre = sonuç yok" tuzağına düşmemek için (kusur 35).
  `docs/hesapla-dosya.js` artık ZIP girdisinin **açılmış** boyutunu da
  okuyor; eskiden yalnızca sıkışık boyut okunduğu için **tavan hiç
  çalışmıyordu** (bu oturumda bulunup düzeltildi).
* **Ölçüldü (tarayıcı, yerel):** yayına giren örnek paket sayfada açıldı:
  "68 dosya, 10 grafik, 10 yapı çizimi, 11 ham tablo, **6 yerleştirme
  dosyası**", eksik yok, konsolda hata yok. Örnek pakette kişisel yol/ad
  **kalmadı** (yeniden ölçüldü: 0 yer).
* Testler: `test_is_kuyrugu.py` 450 → **486**;
  `sunucu/test/sonuc_paketi.test.mjs` 25 → **39**.

**(3b) YAPILDI — 24 Aralık 2026 (ayrıntı: `DEVAM.md` §2.66).**
Görüntüleyicinin kendisi geldi ve Arat'ın yedi maddesinin **yedisi de** var:
üç poz arasında geçiş (her pozun kendi Vina skoru düğmede, en iyisi ★),
kristal bindirmesi, kesik çizgi + mesafe etiketli etkileşimler, adıyla
yazılan kilit rezidüler, cep yüzeyi, tablodan/karttan seçince güncelleme,
PNG + SDF + PDB dışa aktarma, dürüstlük kutusu.

* **Ekran mantığı TEK dosyada:** `docs/poz-bolum.js`. Bölüm üç yerde
  duruyor (kendi koşumun `hesapla.html`'i, `docs/<hedef>/sonuc.html`, tek
  sayfa `docs/index.html`) ama kod bir tane. Tek sayfada beş hedefin
  bölümü yan yana olduğu için kimliklere `--<hedef>` soneki ekleniyor;
  **olmasaydı** tarayıcı ilk hedefin düğmelerini bulur, öteki dördü ölü
  kalırdı ve sayfa çökmediği için bu ancak deneyerek görülürdü.
* **Dürüstlük kutusu:** "Bu bir TAHMİNDİR… deneyle ölçülmüş bir yapı
  değildir." Hedefin kendi uyarısı **katalogdan** okunuyor (MAO-B'de FAD
  kofaktörü; ca2 gibi redocking'i geçmeyen bir hedefinki de aynı yoldan
  gelir), etkileşimlerin hangi poz için olduğu ve hidrojenlerin ekranda
  gizli olduğu yazılı. Başka poza geçilince çizgiler **kayboluyor** ve
  sebebi yazıyor.
* **YAYINDAKİ BEŞ ÖRNEK KOŞUMA DA KONDU.** Aşama 7 poz dosyalarını
  `docs/<hedef>/docking/` altına kopyalıyor (liste yine tek kaynaktan:
  `devam_paketi.sonuc_docking_dosyalari`).
* **BOYUT ÖLÇÜLDÜ:** yayına eklenen poz dosyaları **2114,0 kB (2,06 MB)**
  (EGFR 397,0 · VEGFR2 365,9 · AChE 501,1 · MAO-B 486,5 · c-MET 363,4);
  beş `sonuc.html` 744,3 → **764,0 kB**, tek sayfa 554,9 → **568,5 kB**,
  `docs/` toplamı **10,96 MB**. Kütüphane (579 kB) ve poz dosyaları
  **ancak "aç" denince** iniyor — beş hedefi her ziyarette indirmek 2 MB
  olurdu; inmeden önce ne olduğu ("6 poz dosyası yayında, 397 kB")
  yazıyor.
* **İki gerçek kusur yolda bulundu:** (1) `colorscheme: null` gerçek
  molekülde çöküyordu (sahte molekülle görünmüyordu); (2) görüntüleyici
  `display:none` kutuda kurulunca WebGL tuvali 0×0 oluyor ve **sessizce**
  hiçbir şey görünmüyordu — alan artık ÖNCE görünür oluyor, testle de
  zorlanıyor. Ayrıca "cep yüzeyi (yavaş)" etiketi ölçümle yanlış çıktı
  (gerçek süre 0,1 sn); ekrana artık ölçülen süre yazılıyor.
* **Testler:** `test_is_kuyrugu.py` 486 → **532**, `test_asama7.py` 320 →
  **345**, `test_tek_sayfa.py` 148 → **168**, `sonuc_paketi.test.mjs`
  39 → **58**.

**Not:** A57/4'ten kalan "3B poz" maddesi bu maddeyle birleşmişti; o da
kapandı.

### A55. Eski `/v1/oturum` ucu da 90 MB'ı belleğe okuyor — KAPANDI (24 Aralık 2026)

**Ne:** `sunucu/src/index.js` → `parca_yaz()`, gövdeyi
`await request.arrayBuffer()` ile **belleğe okuyor**, sonra R2'ye veriyor.
`PARCA_TAVANI` 90 MiB; Worker'ın bellek sınırı 128 MB. Yani tavana yakın bir
parça hem gövde hem R2 kopyası olarak bellekte durur ve Worker
"exceeded memory limit" ile düşer.

**Nasıl bulundu:** A43'te `is.js`'in blob uçlarında **aynı** kusur vardı ve
orada düzeltildi (gövde artık R2'ye akıtılıyor, boyut `content-length`'ten
denetleniyor). Düzeltirken eski ucun da aynı kalıbı kullandığı görüldü.

**Neden DOKUNULMADI:** `/v1/oturum` **canlı** ve her kullanıcıda açık
(A41). `is.js` henüz dağıtılmadı, yani orada yanlış bir şey yaparsam kimse
etkilenmez; `index.js`'te yaparsam çalışan devam-kodu yolu kırılır. Ayrıca
`content-length`'i zorunlu kılmak, bugün çalışan bir istemciyi (gönderdiği
başlığa bakmadan) reddedebilir.

**ÖLÇÜLMEDİ:** bu uçtan gerçekten 90 MB'lık bir parça yüklenip
yüklenemediği denenmedi. `devam_paketi.py` paketi parçalara bölüyor;
parçaların gerçek boyutu ölçülürse kusurun pratikte tetiklenip
tetiklenmediği anlaşılır. **Önce bu ölçülmeli, sonra düzeltilmeli.**

**ÖLÇÜLDÜ (24 Aralık 2026) — kusur pratikte TETİKLENMİYORDU.** Maddenin
istediği ölçüm yapıldı: istemcinin parça boyutu `src/sunucu_istemci.py`
içinde **8 MiB** (`PARCA_BOYUTU = 8 * 1024 * 1024`), sunucu tavanı ise
90 MiB. Yani kendi yazılımımız gövde + R2 kopyası olarak en çok ~16 MiB
tutuyor; Worker'ın 128 MB sınırının çok altında. Uç yine de 90 MiB'a kadar
kabul ediyordu, dolayısıyla kusur gerçekti ama bizim yolumuzdan
erişilemiyordu.

**KOD DÜZELTİLDİ, HENÜZ DAĞITILMADI (24 Aralık 2026).** `parca_yaz()` artık
`content-length` başlığı varsa gövdeyi **R2'ye akıtıyor** (`request.body`),
bellekte biriktirmiyor. Başlık **zorunlu kılınmadı** — `is.js`'ten bilerek
ayrıldık: bu uç **canlı** ve her kullanıcıda açık; başlığı göndermeyen bir
istemciyi bugün reddetmek, ölçümle "tetiklenmiyor" dediğimiz bir sorunu
çözmek uğruna çalışan bir yolu kırardı. Başlık yoksa eski yol aynen duruyor.
Akıtmanın güvenli olduğu ayrıca doğrulandı: gövde başka hiçbir şey için
kullanılmıyor, parça özeti (`x-onko-ozet`) istemciden geliyor, sunucu
gövdeyi özetlemiyor. Regresyon: `tests/test_sunucu.py` +5 denetim.

**DAĞITILDI VE CANLI SUNUCUDA ÖLÇÜLDÜ (24 Aralık 2026).** Sürüm
`e178f4ed-db92-4022-8826-04501d91a8e0`. Uçtan uca denendi: oturum açıldı
(HTTP 201), 322 baytlık bir parça **akıtma yoluyla** yüklendi (HTTP 200,
`content-length` gönderildi), künye `yuklenen: 322` dedi — yani boyut
`content-length`'ten doğru alındı — parça geri okundu ve **içerik birebir
aynı** çıktı, sonra silindi; ardından künye 404 verdi. **Canlı sunucuda
kalıntı bırakılmadı.**

**İki yol:**
1. `is.js`'teki ile aynı: `content-length` zorunlu + `request.body`'yi R2'ye
   akıt. Doğru çözüm; `sunucu_istemci.py` başlığı zaten gönderiyor mu diye
   bakmak gerekir.
2. `PARCA_TAVANI`'yı bellekte güvenle durabilecek bir değere indir
   (ör. 25 MB) ve `devam_paketi.py`'nin parça boyutunu da oraya çek.
   Basit ama yüklenebilir paket boyutunu düşürür ve `GIZLILIK.md`'deki
   sayılar da değişir.

**Nerede:** `sunucu/src/index.js` → `parca_yaz()`; karşılaştırma için
`sunucu/src/is.js` → `blob_yaz()` (düzeltilmiş hâli).

### A8. Hata mesajı yanlış yeri suçluyor (`find_binary`) — KAPANDI (24 Aralık 2026) — DÜŞÜK
- **Sorun:** "Kurulum hücresini çalıştır" diyor; asıl sebep çoğu zaman venv'in
  etkin olmaması. (§2.9, §2.5)
- **Ne yapılacak:** Mesaj aranan yolları ve "sanal ortam etkin mi?" sorusunu
  söylesin. Regresyon testi ekle.

**KAPANDI (24 Aralık 2026).** Mesaj artık **nereye bakıldığını** sayıyor
(PATH dahil), etkin sanal ortamı yazıyor ve **tek sebep dayatmıyor**: iki
olağan sebebi (kurulum hiç koşmadı / koştu ama sanal ortam etkin değil)
ayrı ayrı gösteriyor. Hangisi olduğunu söylemiyor, çünkü bilinmiyor —
uydurmak yerine ikisi de gösteriliyor. `required=False` yolu değişmedi:
sessizce `None` dönüyor, karar çağıranın. Regresyon:
`tests/test_girdi_okuma.py` +7 denetim.

### A42. SÜİTTE BİR KEZ GÖRÜLEN, YENİDEN ÜRETİLEMEYEN BAŞARISIZLIK — KAPANDI (24 Aralık 2026)

- **23 Aralık 2026 — AYNI TÜRDEN BİR BAŞARISIZLIK YAKALANDI, bu kez adıyla.**
  A3/A4 işinin tam süit koşumunda `test_docking_sinir.py` 28/1 verdi;
  düşen denetim `ikinci kosu ilkinden hizli -> 2.0 < 1.5` idi. Yani
  önbellekli ikinci koşumun birinciden hızlı olmasını bekleyen bir **süre
  karşılaştırması**; makine yüklüyken (28 süit arka arkaya) ikinci koşum
  daha yavaş ölçüldü. Süit tek başına yeniden koşuldu: **29/0, temiz**.
  Değiştirilen dosyalar arasında docking ile ilgili hiçbir şey yoktu
  (ölçüldü: `git diff --name-only` içinde `04_`/`dock` yok).
  **Çıkarım:** A42'deki kaybolan başarısızlık da büyük olasılıkla bu
  türdendi — gerçek bir kusur değil, **süreye bakan bir denetimin yük
  altında kayması**. Kalıcı çözüm: bu denetim mutlak süre yerine
  "önbellekten okundu mu" gibi bir OLGUYA bakmalı. Yapılmadı; bu madde
  açık kaldığı için buraya yazıldı.

**Ne oldu.** A41 işinden sonraki ilk tam süit koşumu
`tekil kontrol: 2285 gecti, 1 kaldi / suite: 26 gecti, 1 basarisiz` dedi.
Hemen ardından koşturulan **beş tam süit koşumunun hepsi temiz** geçti
(2286 / 0, 27 süit). Yeni süit (`test_sunucu.py`) tek başına **altı kez**
koşturuldu, altısında da 85/0.

**Hangi süit olduğu BİLİNMİYOR.** O koşumda yalnızca özet satırını
yakalamıştım; süit adını veren tablo satırını kaydetmedim ve
`tests/_son_kosu/*.log` dosyaları sonraki koşumlarda üzerine yazıldı.
Yani kanıt kayboldu — bu, benim yaptığım bir hata.

**Neden kapatılmıyor.** "Bir daha olmadı" bir çözüm değil. Kararsız
(flaky) bir denetim, gerçek bir kusuru rastgele gizleyebilir; üstelik
CI'da (`.github/workflows/testler.yml`) rastgele kırmızı koşumlar üretir
ve zamanla "zaten bazen kalıyor" diye bakılmaz hale gelir.

**En olası adaylar** (ölçülmedi, yalnızca sıralama): zamana bağlı süitler
`test_zaman_asimi.py` ve `test_arayuz.py`, ve çok sayıda geçici dizin
açan süitlerde Windows dosya kilidi.

**Yapılması gereken:** `hepsini_kostur.py` koşum günlüklerini **üzerine
yazmak yerine** koşum başına ayrı bir klasöre (zaman damgalı) yazsın; o
zaman böyle bir olay sonradan incelenebilir. Ayrıca süit N kez arka arkaya
koşturulup kararsız denetim aranabilir.

**İKİNCİ KEZ GÖRÜLDÜ — 23 Aralık 2026 (A34/A35 işinin sonunda).** Rebase
sonrası ilk tam süit koşumu `tekil kontrol: 2891 gecti, 1 kaldi /
suite: 29 gecti, 1 basarisiz` dedi. Hemen sonraki koşum **temiz** geçti
(2892 / 0, 30 süit) ve **günlükler yine üzerine yazıldı** — yani kanıt
yine kayboldu, 21 Aralık'takiyle birebir aynı biçimde. Ardından günlükler
saklanarak **iki tam koşum daha** yapıldı, ikisi de 2892 / 0.
**Bu, maddenin "yapılması gereken" kısmının neden gerçekten gerekli
olduğunun kanıtı:** günlükler üzerine yazıldığı sürece bu kusur hiçbir
zaman teşhis edilemeyecek. İki olayda da aynı şey oldu, ikisinde de
suçlu bilinmiyor.
Yeni bilgi (küçük ama eleyici): başarısız koşumda **toplam denetim sayısı
aynıydı** (2891 + 1 = 2892). Yani bir süit çökmedi ya da yarıda kalmadı
— o olsaydı toplam düşerdi. **Tek bir denetim geçerken kalmaya döndü.**
Bu, "zaman aşımı bir süiti düşürdü" açıklamasını zayıflatıyor ve asıl
adayın zamana/sıraya duyarlı tek bir `ok(...)` satırı olduğunu söylüyor.

**KAPANDI (24 Aralık 2026).** Maddenin kendi önerdiği yol uygulandı:
`tests/test_docking_sinir.py`'deki `ikinci kosu ilkinden hizli`
(`sure2 < sure1`) denetimi kaldırıldı ve yerine bir **olgu** kondu:
`ikinci kosu daha AZ is yapti (vina cagrisi dustu)`. Önbelleğin işi süre
kısaltmak değil **iş atlamak**; ölçülmesi gereken de buydu. Yeni denetim
makine yükünden etkilenmiyor. Süre hâlâ ekrana yazılıyor — bilgi olarak
değerli, hüküm olarak güvenilmez. Süit tek başına koştu: 29/0.

### A60. `test_asama7.py` `-X utf8` ile çağrılınca çöküyordu — KAPANDI (24 Aralık 2026) — DÜŞÜK

**Neydi:** süit `py -3 -X utf8 tests/test_asama7.py ...` diye çağrılınca
`UnicodeDecodeError: byte 0x97`, ardından `TypeError: 'NoneType' object is
not subscriptable` veriyordu. Bu, `DEVAM.md` §2.54'te bir gün "sebebi
bulunamadı" diye duran açık sorunun ta kendisiydi.

**Sebebi (ölçüldü, üç koşum yan yana):** suçlu `-I` değil **`-X utf8`**.
Dosya dört yerde alt süreç çalıştırıp çıktısını `text=True` ile okuyordu ve
kodlamayı Python'a bırakıyordu. Normal çağrıda yerel kodlama (sorun yok),
UTF-8 kipinde **katı UTF-8** oluyor; `07_yayinla.py`'nin çıktısındaki
`0x97` (uzun tire) reddediliyor, okuma patlıyor, `r.stdout` `None` kalıyor
ve beş satır aşağıdaki dilimleme `TypeError` veriyor — yani hata sebebinden
uzakta görünüyordu.

**Yapıldı:** dört okumaya da `errors="replace"` kondu
(`hepsini_kostur.py`'nin zaten kullandığı kalıp). **`encoding` bilerek
verilmedi:** vermek, UTF-8 kipi olmayan normal çağrıda bugün doğru çözülen
Türkçe harfleri bozardı; düzeltmenin işi çökmeyi kaldırmak, var olan
davranışı değiştirmek değil.

**Ölçüldü:** `py -3 -I ...` önce 283 geçiyordu, şimdi **285**;
`py -3 -I -X utf8 ...` önce **çöküyordu**, şimdi **285** geçiyor.
Geri dönüşü engelleyen denetim AST ile yazıldı (metin araması değil —
kusur 16'nın dersi): `text=True` veren her `subprocess.run` `errors=` de
vermeli, ve boş tarama sahte başarı olmasın diye çağrı sayısının en az 4
olduğu ayrıca doğrulanıyor. Denetimin kusuru gerçekten yakaladığı ölçüldü:
git'teki düzeltilmemiş dosyada dört çağrının dördünü de eksik buluyor.


30 gerçek kusurun tamamı (1–30) kapalı; ayrıntı `DUZELTMELER.md` ve
`DEVAM.md` §2.x bölümlerinde. Bu dosyadan sonra kapanan maddeler buraya
tarihle eklenir.

- **A56 (23 Aralık 2026, KAPANDI): ANA YOL artık site + kullanıcının kendi
  Colab'ı; Gradio arayüzü kullanıcı yolundan KALKTI.** Arat'ın iki açık
  kararı da bu oturumda geldi: *"Gradio arayüzü tamamen kalksın"* ve *"ana
  sayfadan `hesapla.html`'e bağlantı, Colab'da uçtan uca deneme yapılmadan
  konsun."* İkincisi maddenin kendi önerisinin (**önce deneme**) tersiydi;
  Arat tekrar edince yapıldı ve riski yazıldı.
  **Yapılanlar:** (1) `notebooks/BASLA.ipynb` artık **işçi defteri** —
  eskiden `BASLAT.py`'yi indirip Gradio'yu `gradio.live` tüneliyle
  açıyordu, şimdi sitede bırakılan şifreli işi alıp kullanıcının kendi
  Colab'ında koşturuyor; eşleştirme dizesini forma değil `getpass` ile
  soruyor. `A43_ISCI.ipynb` **silindi** (aynı işi yapan iki defter
  ayrışırdı); bütün atıflar `BASLA.ipynb`'ye çevrildi. (2) Kapak üreticisi
  (`src/kapak.py`) baştan yazıldı: ana sayfadaki düğme **aynı sitedeki**
  `hesapla.html`'e gidiyor, "kendi bilgisayarında çalıştır" (A32) **ikinci
  seçenek** olarak görünüyor ama açıkça *"şimdilik kapalı"* diyor.
  Yoklama (`sunucu.json` → Gradio'yu çerçeveye gömme) ve **cansız örnek
  görünüm** silindi: gömülecek arayüz kalmadığı için ikisi de artık yanlış
  şeyi gösteriyordu. `docs/index.html` **üreticiden yeniden üretildi**, elle
  düzenlenmedi. (3) `BASLAT.py`'de `share=True` **varsayılan olmaktan
  çıktı**: dışarı açan tünel artık `--paylas` istiyor, yoksa arayüz
  yalnızca o bilgisayarda açılıyor. (4) `hesapla.html`, README, ARAYUZ.md,
  GIZLILIK.md, DEVAM.md ve üç ileri düzey defter yeni ana yola göre
  güncellendi.
  **DOKUNULMAYAN, bilerek:** `app/arayuz.py` ve ona bağlı dosyalar
  **silinmedi.** Arat "tamamen kalksın" dedi; bunu *kullanıcı yolundan*
  kalkması diye uyguladım, çünkü A56'nın kendi 3. maddesi kendi
  bilgisayarında çalıştırmayı (A32) tasarımda **ikinci sıraya** koyuyor ve o
  yol tam olarak bu arayüzü kullanıyor — dosyaları silmek, aynı maddenin
  ikinci seçeneğini de silmek olurdu. Arayüz artık hiçbir kullanıcı yolunda
  açılmıyor. Dosyaların da gitmesi isteniyorsa bu ayrı bir karardır.
  **Değiştirilen denetimler (hepsi bilerek, gerekçesi testin içinde yazılı):**
  `test_is_kuyrugu.py`'deki *"ana sayfadan bağlanmıyor"* denetimi tersine
  döndü; `test_tek_sayfa.py`'nin 9/9b/9d bölümleri (üç hal, çerçeve, yoklama,
  örnek görünüm) yeni söze göre yeniden yazıldı; `test_asama7.py`'nin defter
  denetimleri (`--arayuz`, Drive kutusu, 404 metni) işçi defterinin gerçek
  sözüyle değişti; `test_hiz_kaydi.py` artık "Drive varsayılanı kapalı"
  yerine **"Drive'a bağlanma yolu bile yok"** diyor; `test_kapak.py` ana
  düğmenin `hesapla.html`'e gittiğini denetliyor.
  **ÖLÇÜLMEDİ:** bu yol gerçek Cloudflare'a, gerçek tarayıcıya ve gerçek
  Colab'a karşı **hâlâ denenmedi**; sunucu tarafı dağıtılmadığı için bugün
  **çalışmıyor**. Ana sayfa ve `hesapla.html` bunu açıkça yazıyor
  ("ÖNİZLEME — bu yol henüz uçtan uca denenmedi"). Dağıtım ve uçtan uca
  deneme Arat'ta: `A43_KALAN_ISLER.md`.

- **A52 (23 Aralık 2026, KAPANDI): `braf` ve `parp1` bariyer kapısı
  kapalıydı ama hedefleri hücrenin İÇİNDE.** A3 çalışılırken 14 hedefin
  kapısına tek tek bakılınca çıktı; karar Arat'ındı ve "önerdiğini yap"
  dedi. İkisinde de `cns=True` yapıldı, yani ön eleme artık kan-beyin
  bariyeri kuralıyla oluyor. **Gerekçeler kaynaklı yazıldı:** BRAF hücre
  içinde bir kinazdır ve bunun aşılabildiği biliniyor — BRAF V600E taşıyan
  yüksek dereceli gliomda dabrafenib+trametinib hastaların %33'ünde yanıt
  verdi (Wen ve ark. 2022, doi:10.1016/S1470-2045(21)00578-7). PARP1 ise
  çekirdekte çalışır ve burada engel ölçülmüş: fare glioma modellerinde
  yeterli beyin geçişi etkinliğin ÖN KOŞULU, ama bugüne dek geliştirilen
  PARP inhibitörlerinin çoğu bariyerdeki P-gp/BCRP pompaları yüzünden
  beyne az geçiyor (de Gooijer ve ark. 2018,
  doi:10.1021/acs.molpharmaceut.8b00742); bu yüzden beyin tümörü için
  özellikle bariyeri geçsin diye tasarlanmış PARP1 inhibitörleri var
  (AZD9574; Staniszewska ve ark. 2024,
  doi:10.1158/1078-0432.CCR-23-2094). **Bedeli yazıldı:** bariyer kapısı
  daha sert eliyor (ölçülen kütüphanede ~%63 geçiyor, ilaç-benzerliği
  kapısından ~%80), yani iki hedefte aday havuzu küçülür. **Yayınlanmış
  hiçbir sayı değişmedi**, çünkü iki hedef de hiç koşmadı. Kapı dağılımı
  artık 10 bariyer / 4 ilaç-benzerliği (`abl1`, `ca2`, `cdk2`, `vegfr2`).
  Bir açık uç daha kapandı: **artık hiçbir hedefin gerekçesinde "işaret
  gözden geçirilmeli" diye bekleyen uyarı yok** ve bunu bir test
  denetliyor. `tests/test_hedefler.py` 366 denetim (+17): işaret, kapı
  modu, gerekçenin hedefin yerini söylemesi, kararın ve maddenin anılması,
  havuzun küçüldüğünün yazılması, kaynakta DOI, bekleyen uyarı kalmaması
  ve 10/4 dağılımı. Dağılım sayısı değişirse test düşer, yani belgelerin
  bayatlaması yakalanır (A48'in dersi). Şunu yapmadım: `parp1`'in pozitif
  kontrolü olaparibin bu kapıdan geçip geçmediğini ÖLÇMEDİM — hedef hiç
  koşmadı. Gerekçeye bu açıkça yazıldı: geçmezse yazılım hatası değil, bu
  ilaç sınıfının bilinen sorunudur.

- **A3 (23 Aralık 2026, KAPANDI): VEGFR2'de kapı BBB değil, "ilaç
  benzerliği".** Kapıyı seçen tek şey katalogtaki `cns` işareti: `kapi_modu`
  doğruysa `bbb`, değilse `ilac_benzeri` diyor; AŞAMA 2 de ona göre
  `bbb_rule_ok` ya da `ilac_benzeri_ok` kolonundan eliyor. VEGFR2'de
  `cns=False` yazıyordu, başka gizli bir mantık yok. **Yeniden koşulmadı,
  gerekçe yazıldı:** (1) VEGFR2 tümör damarını döşeyen endotel hücresinin
  **kan tarafındaki** yüzeyinde çalışır, molekülün hedefine varmak için
  beyin dokusuna geçmesi şart değil — bevasizumab bir antikordur (sağlam
  bariyerden etkili biçimde geçemez, van Tellingen ve ark. 2015) ama
  glioblastomada progresyonsuz sağkalımı uzatır (Le Rhun ve ark. 2019);
  bariyer kapısı koymak geçerli adayları haksız yere elerdi. (2) Beş yayın
  koşumunun klasörleri bu makinede artık yok (bakıldı), yani yeniden koşmak
  baştan bir tarama demek. Katalogtaki her hedefe `kapi_gerekce` +
  `kapi_kaynak` alanları yazıldı (14/14 dolu; yayına atıf yapan gerekçe
  kaynaksız olamıyor, `dogrula()` reddediyor; gerekçe boşsa "yazılmadı"
  deniyor). Metin tek yerde duruyor, beş yer onu oradan okuyor (AŞAMA 2
  ekranı ve özeti, AŞAMA 6 raporu, AŞAMA 7 künyesi ve sınırları, kapak
  uyarısı, arayüz). **Canlı:** `docs/vegfr2/sonuc.html` sınır cümlesi
  (AŞAMA 7'nin kendi fonksiyonundan üretildi) ve yeniden üretilen
  `docs/index.html` — 682 satırın yalnızca 2'si değişti, hiçbir sayıya
  dokunulmadı. Künyedeki "Bu kapı neden" satırı bir sonraki yayında çıkacak.
  Testler: `test_hedefler.py` 340 denetim (+40), `test_kapak.py` 109
  (bayat "açık iş A3" denetimi gerekçe denetimiyle değişti).
  Ayrıntı: `DEVAM.md` §2.42.

- **A4 (23 Aralık 2026, KAPANDI): Proje amacı belgelerde açık yazılı
  değil.** README.md'nin en başına "AMAÇ: önce glioblastoma" bölümü kondu:
  araç glioblastoma için; katalogtaki bütün reseptörler beyin tümörü
  çalışacak araştırmacı için eklendi; başka hastalığa ilaç aramak niyet
  değil; `ache` ve `maob` yalnızca nörolojik yan etki kontrolü için.
  Üç rol (ana hedef / eşlik eden-telafi hedef / yan etki hedefi) ve rolü
  **kullanıcının** seçtiği yazıldı. HEDEFLER.md'ye aynı çerçeve ve "kapı
  sütunu ne demek" bölümü eklendi; DEVAM.md'nin AMAÇ paragrafı güncellendi.
  Kataloğa "rol" alanı **eklenmedi**: A19 rolün katalogta sabitlenmemesini
  istiyor, alan eklemek rolü yine koda gömerdi. Yol boyunca iki bayat satır
  düzeltildi: README "10 hedef (9'unda referans ilaç)" diyordu — doğrusu 14
  hedef, 13'ünde referans ilaç; katalog listesi de beş anahtar eksikti.
  Ayrıntı: `DEVAM.md` §2.42.

- **A28 (23 Aralık 2026, KAPANDI): Üç hedefin doğru akrabası katalogta
  yok.** A26 ölçmüştü ki ABL1, CDK2 ve CA II'nin üçü de, glioblastomada
  gerçekten önemli olan ailenin YANLIŞ üyesi. Doğru üyeler artık katalogta ve
  her biri **23 Aralık 2026'da canlı ChEMBL + RCSB'ye karşı** doğrulandı:

  | yeni | yerine geçtiği | ChEMBL | PDB | ko-kristal ligand | referans ilaç |
  |---|---|---|---|---|---|
  | `pdgfra` | `abl1` | CHEMBL2007 | 6JOL (1,90 Å) | `STI` = imatinib | imatinib |
  | `cdk4` | `cdk2` | CHEMBL331 | 7SJ3 (2,51 Å) | `6ZV` = abemasiklib | abemasiklib |
  | `cdk6` | `cdk2` | CHEMBL2508 | 5L2S (2,27 Å) | `6ZV` = abemasiklib | abemasiklib |
  | `ca9` | `ca2` | CHEMBL3594 | 3IAI (2,20 Å) | `AZM` = asetazolamid | asetazolamid |

  Dördünde de **ko-kristal ligand referans ilacın KENDİSİ** — yani kıyas
  eşiği en güvenilir hâlinde (VEGFR2'de böyle değil, orada ko-kristal
  sorafenib ama referans aksitinib).
  - **Kilit rezidüler EZBERDEN yazılmadı, ÖLÇÜLDÜ.** Her yapı indirildi ve
    ligandın 4,5 Å'ı içindeki rezidüler sayıldı; listeye cebin tanımlayıcı
    noktaları alındı. Aşama 4'ün kendi bağımsız denetimi de doğruladı:
    PDGFRA'da "literatür listesi temas kabuğuyla örtüşüyor: 9/9".
    H-bağı adayları da ölçüldü (ağır atom mesafesi, ≤3,5 Å): PDGFRA'da
    Cys677 menteşe 2,88 Å / Asp836 DFG 2,94 Å / Glu644 3,00 Å / kapıcı
    Thr674 3,00 Å; CDK6'da Val101 2,95 Å ve Lys43 2,91 Å; CA IX'ta Thr199
    2,75 Å, Thr200 2,84 Å ve çinko üçgeni 3,16–3,47 Å.
  - **REDOCKING ÖLÇÜLDÜ (WSL, Vina 1.2.5, exhaustiveness 32), üçü geçti:**
    `pdgfra` **0,505 Å** (−12,25 kcal/mol; katalogtaki en temiz sonuç),
    `cdk6` **1,510 Å** (−10,85), `cdk4` **1,711 Å** (−11,46; eşiğe en
    yakın olan bu, sebebi muhtemelen siklin kenarının modellenmemesi).
    **`ca9` GEÇMEDİ: 5,944 Å.** Bu yeni hedefin kusuru değil, ailenin
    sınırı — karşılaştırma için koşulan `ca2` daha kötü çıktı (7,919 Å).
    Ayrı madde olarak açıldı: **A50**.
  - **CDK4 ile CDK6 ikisi birden eklendi**, çünkü CDK4/6 inhibitörleri
    ikisini birden tutar; ayrı hedef olunca bir adayın hangisine daha iyi
    bağlandığı görülebiliyor. Cep aynı ama **numaralandırma beş kayık**
    (CDK6 Val101 = CDK4 Val96); listeler bu yüzden ayrı tutuluyor ve bir
    test ikisinin aynı olmadığını denetliyor.
  - **Dürüstlük notları (hepsi kodda ve testte):** 6JOL RCSB'de "To be
    published" — makalesi yok; makalesi olan PDGFRA+ilaç yapılarının hepsi
    T674I DİRENÇ MUTANTI olduğu için yabanıl tip seçildi. 7SJ3 iki
    zincirli (siklin D3), siklin reseptöre dahil değil. Üç yeni kinazın
    ChEMBL kaydı katalogtaki eskilerin hepsinden az (PDGFRA 1743, CDK4
    2294, CDK6 1384; karşılaştırma: EGFR 30661) — aşama 3'ün modeli bu
    hedeflerde daha az veriyle eğitiliyor ve bu notlarda yazıyor.
  - **Eski üç hedef katalogtan ÇIKARILMADI** (Arat'ın 18 Aralık kararı
    duruyor): "yöntem örneği" etiketleri yerinde, ama notları artık doğru
    akrabanın katalog anahtarını veriyor. `ca2` ayrıca işe yarıyor: bir
    CA IX adayının CA II'ye karşı seçiciliği onunla ölçülür.
  - **Testler:** `tests/test_hedefler.py` 200 → 288 denetim (88 yeni).
  - **Dokunulan yerler:** `src/hedefler.py`, `tests/test_hedefler.py`,
    `HEDEFLER.md`, `DEVAM.md`.

- **A27 (23 Aralık 2026, KAPANDI): Kullanıcı kendi reseptörünü web
  arayüzünden ekleyemiyordu.** Özellik komut satırında vardı
  (`--hedef hedefim.json`), arayüzdeki kutu ise kullanıcıyı komut satırına
  gönderiyor ve "bu iş henüz arayüzden yapılamıyor" diyordu — yani yazılımcı
  olmayan biri için özellik HİÇ yoktu (A18). Yapılan, madde madde:
  - **(1) Form.** `app/arayuz.py` içinde "➕ Listede olmayan bir protein
    ekle" kutusu: kısa ad, ChEMBL hedef kimliği, PDB kimliği, gen simgesi,
    tam ad, isteğe bağlı referans ilaç (ad + SMILES + kimlik) ve isteğe
    bağlı kaynaklı rol cümlesi. Ayrıca hazır bir `.json` tanımı yükleme.
    Kutunun başında iki kimliğin NE OLDUĞU ve hangi sitede nasıl bulunacağı
    yazıyor. Doğrulama AYRI DEĞİL: yeni `hedefler.formdan()` doğrudan
    `Hedef.dogrula()`'yı çağırıyor, yani komut satırında kabul edilen her
    tanım arayüzde de kabul ediliyor. Yanlış kimlikte koşu BAŞLAMADAN
    duruyor ve nedenini Türkçe söylüyor (ölçüldü: bozuk ChEMBL, bozuk PDB,
    boş ad, yapısı verilmeyen referans ilaç, kaynaksız rol, seçilmemiş rol,
    bozuk .json — yedisi de kendi gerekçesiyle reddedildi).
  - **(2) Rol seçimi (A19).** İki seçenekli zorunlu seçim: "beyinle
    ilgili → kan-beyin bariyeri kapısı" / "beyin dışı → ilaç benzerliği
    kapısı". Varsayılan YOK: seçilmezse hata veriyor, çünkü varsayılan bir
    değer yanlış kapıyı sessizce çalıştırabilirdi. Seçim etiket metninden
    TAHMİN EDİLMİYOR, `ROL_SECENEKLERI` sözlüğünden okunuyor (metin
    değişince kapının yer değiştirmemesi için).
  - **(3) İlk koşu notu.** Hedef eklenince ekranda ne yapılacağı yazıyor:
    ChEMBL'den ölçülmüş moleküllerin inmesi, modelin BU hedefin verisiyle
    eğitilmesi, PDB yapısının inip ko-kristal ligand/zincir/kilit
    rezidülerin otomatik belirlenmesi; bunların bir kez olacağı ve
    paylaşılan önbelleğe yazılacağı. **Süre uydurulmuyor:**
    `hiz_kaydi.ozet_cumlesi()` bu makinede ölçülmüş değeri veriyor, ölçüm
    yoksa "süre tahmini yok, ilk koşu bittiğinde ölçülecek" diyor.
  - **(4) Yan hedef — ÖLÇÜLDÜ, yarısı eksik çıktı.** Kendi eklediği hedef
    **çapraz karşılaştırma sekmesinde görünüyor**: `capraz_hedef`
    katalogda olmayan klasörü de sayıyor, `katalogda=False` işaretleyip
    adını klasör adından alıyor (geçici ağaçla ölçüldü). Ama **yan etki
    (off-target) işaretlemesinde seçilemiyor**: `config.YAN_HEDEFLER` sabit
    liste ve yalnızca `GBM_YAN_HEDEF` ortam değişkeniyle değişiyor, yani
    arayüzden değil. Bu kalan parça **A49** olarak açıldı **ve aynı gün
    kapandı** (aşağıya bak).
  - **(5) Colab defteri — ÖLÇÜLDÜ, zaten sunuyormuş.**
    `KENDI_MOLEKULUNU_DENE.ipynb` ayarlar hücresi hem katalog anahtarlarını
    hem `CHEMBL279/4ASD` kısa biçimini hem de "kendi .json tanımın"ı
    belgeliyor. Değişiklik gerekmedi.
  - **Hedef ALANA yazılıyor, sunucuya değil:** tanım kullanıcının kendi
    çalışma alanının içine `hedefim.json` olarak kaydediliyor ve alanın
    künyesine o dosyanın YOLU yazılıyor. Modül düzeyinde ayarlansaydı bir
    araştırmacının eklediği hedef siteye giren herkesin hedefi olurdu.
  - **Yol boyunca bulunan iki tuzak düzeltildi:** (a) formdan kurulan hedef
    diske yazılmadan çalıştırılırsa `kaynak_istek()` katalogda olmayan bir
    anahtar döndürüyordu ve alt süreç dakikalar sonra "hedef tanınmadı"
    diyordu — artık yüksek sesle, ne yapılacağını söyleyerek duruyor;
    (b) kullanıcının yazdığı addan üretilen KLASÖR adı katalogdaki bir
    anahtarla çakışabiliyordu (kullanıcı "EGFR" yazarsa koşu gerçek EGFR
    klasörüne yazardı) — `anahtar_uret()` çakışmada ChEMBL kimliğini ekliyor
    ve bunu kullanıcıya söylüyor.
  - **Ölçüm:** arayüz gerçekten kuruluyor (219 bileşen); hedef eklendiğinde
    tanım dosyası yazılıyor, künye o dosyayı gösteriyor, açılır listede
    "benim-hedefim — Benim Hedefim (ozel tanim)" çıkıyor, kart kimlikleri
    gösteriyor. Testler: `test_hedefler.py` 180 kontrol, `test_arayuz.py`
    184 kontrol (23'ü yeni), ikisi de 0 başarısız.

- **A49 (23 Aralık 2026, KAPANDI): Kendi eklediği hedef yan etki hedefi
  olarak seçilemiyordu.** A27 kapatılırken ölçülüp açılmıştı. Yan etki
  (off-target) işaretlemesinde bakılan hedefler sabitti
  (`config.YAN_HEDEFLER` = ache + maob) ve yalnızca `GBM_YAN_HEDEF` ortam
  değişkeniyle değişiyordu — yani arayüzden değil. Yapılan:
  - **Seçim arayüzde:** Çalıştır sekmesinde "⚠️ Yan etki hedefleri" kutusu.
    Seçenekler, bu alanda **koşmuş** hedefler + projenin varsayılanları +
    o an seçili olanlar. Kendi eklediği hedef (A27) de burada çıkıyor.
  - **Seçim ALAN BAŞINA.** Alanın künyesine yazılıyor, modül düzeyine değil;
    bir araştırmacının seçimi başkasınınkini değiştirmiyor (hedefin kendisi
    için A27'de konan kuralın aynısı).
  - **"Seçmedim" ile "istemiyorum" ayrıldı.** `None` = seçim yok, projenin
    varsayılanı işler (davranış DEĞİŞMEDİ). `[]` = kullanıcı taramayı
    kapattı; aşama 6'ya `--yan-hedef-yok` geçirilir. Bu ayrım
    `config.yan_hedefler()` seviyesinde yapılamıyordu (boş ortam değişkeni
    varsayılana düşüyor), o yüzden künyede tutuluyor.
  - **Koşuya gerçekten geçiyor:** seçim alt sürece `GBM_YAN_HEDEF` olarak
    gidiyor (ölçüldü: `ache` → `GBM_YAN_HEDEF=ache`;
    `ache + benim-hedefim` → ikisi birden; boş seçim →
    `--yan-hedef-yok` bayrağı). Seçim yoksa ortam değişkenine
    DOKUNULMUYOR, yoksa operatörün kendi ayarı sessizce iptal olurdu.
  - **Tek kaynak:** seçim `config.yan_hedef_sec()` ile bağlam başına
    kuruluyor (hedefin kendisi gibi) ve `alanlar.alan_baglami()` bunu
    alanın künyesinden kurup çıkarken geri alıyor. Bu yüzden ayarı okuyan
    her yer — kurulum kartı, Sonuçlar sekmesindeki yan hedef paneli,
    aşama raporları — `sonuclar.py`'ye hiç dokunmadan aynı seçimi gördü
    (ölçüldü: kart üç durumda da doğru yazıyor).
  - **Dürüstlük kuralı korundu (kusur 31'in tekrarı önlendi):** bir hedefin
    yan etki taramasına girebilmesi için **kendi koşusunun** bitmiş olması
    gerekiyor. Koşmamış bir hedef seçilebiliyor ama uyarı ÜRETMEZ; bu yüzden
    seçenek etiketi "koşmuş" / "koşmamış: uyarı üretmez" diye yazıyor ve
    kart bunu ayrıca uyarıyor. Tarama kapatılırsa kart "bu, yan etkisi yok
    demek DEĞİLDİR" diyor. Varsayılandan farklı seçim koşu mesajında da
    yazıyor (kullanıcı seçimi unutup sonucu varsayılanın sonucu sanmasın).
  - **Testler:** `test_alanlar.py` 214 kontrol (14'ü yeni: None/boş ayrımı,
    alanlar arası sızma, bozuk künye, bağlamın kurup geri alması),
    `test_arayuz.py` 214 kontrol (21'i yeni: seçimin koşuya geçmesi,
    bayrağın sonraki koşuya sızmaması, önceliğin ortam değişkeninden önce
    olması, etiket→anahtar çevrimi).

- **A10 (18 Aralık 2026, KAPANDI):** Enforce HTTPS'i Arat GitHub'da kendisi
  açtı. Açılmadan önce ölçüldü: `https://onkosilico.me` geçerli sertifikayla
  açılıyor, karışık içerik yok; `http://` adresi yönlendirilmiyordu.
- **A37 (19 Aralık 2026, KAPANDI): Kaynakta düz metin kullanıcı adı ve
  şifre vardı.** Copilot'un yüksek önemli bulgusu; kodda doğrulandı:
  `app/arayuz.py` ve `ARAYUZ.md` içinde yazılıydı, depo herkese açık,
  9 Aralık'taki ilk commit'ten beri git geçmişinde. Arat "Colab seçeneğini
  isteyen herkes kullansın" dediği için giriş kaldırıldı. Yapılan:
  varsayılan artık ŞİFRESİZ; giriş yalnızca `ONKO_KULLANICI` ve `ONKO_SIFRE`
  İKİSİ BİRDEN verilirse sorulur; yalnız biri verilirse sunucu BAŞLAMAZ
  (sessizce şifresiz kalmasın); şifresiz ve dışarıya açıkken konsola uyarı
  yazılır; konsol şifreyi artık YAZMAZ. `ARAYUZ.md`, `ARAYUZ_BASLAT.py`,
  `app/Dockerfile` ve `tests/test_giris.py` buna göre güncellendi; test artık
  65 dosyayı tarayıp eski bilginin hiçbirinde kalmadığını doğruluyor.
  **Sınır:** eski şifre git geçmişinde DURUYOR (geçmişi silmek yayını
  bozar); artık hiçbir yerde kullanılmıyor ama başka yerde kullanıldıysa
  değiştirilmeli. Şifresizken `gradio.live` bağlantısını bilen o oturumda
  koşu başlatabilir. Bu, Arat'ın bilinçli kararı. A34'ün "kod koruması"
  kapsamında not edildi. Copilot'un 2. bulgusu (Dockerfile `--acik`) artık
  tutarlı: varsayılan zaten şifresiz, yorum bunu açıkça söylüyor.

---

- **A9 (19 Aralık 2026, BAŞLATICI KISMI KAPANDI):** Üç başlatıcı
  `BASLAT.py`'de birleşti. Ayrıntı A9 maddesinde; iki site klasörü açık
  kalıyor.

### A45. TEST DEPODAKİ GERÇEK DEFTERİ TAŞIYORDU (KAPANDI, 23 Aralık 2026)

**Belirti:** 23 Aralık gecesi `notebooks/BASLA.ipynb` çalışma ağacından
kayboldu. İki Claude oturumu aynı klasörde çalışıyordu ve ikisi de silmeyi
ötekine atfetti; ortada iz de kalmamıştı. Depo kırmızıya döndü: iki süit
düşüyordu (`test_asama7`'de "config'teki defter teslimde var" denetimi,
`test_hiz_kaydi` ise dosyayı okumaya çalışıp FileNotFoundError ile tamamen
çöküyordu).

**Gerçek sebep (ölçüldü):** `tests/test_asama7.py` içinde "defter yoksa ne
oluyor" denetimi, DEPODAKİ GERÇEK dosyayı `shutil.move` ile kenara taşıyıp
(`.ipynb.testyedek`) `finally` ile geri koyuyordu. Yani her koşuda gerçek
çalışma ağacı birkaç saniye eksik kalıyordu. Aynı dosyadaki koruma
`_defterleri_geri_al()` bu durumu BİLEREK atlıyordu: `if y.exists() and ...`
— dosya yoksa geri koymuyordu. O pencere açıkken ikinci bir test paketi aynı
ağaçta koşarsa dosya geri gelmiyor. O gece tam bu oldu.

**Neden önemli:** bir test, ölçtüğü şeyi bozmamalı. Burada test yalnızca
kendi geçici dizinini değil, kullanıcının deposunu değiştiriyordu — ve
kaybolan şey veri değil (içerik git'te duruyordu) GÜVENdi: iki oturum
birbirini suçladı, kimse sebebi bulamadı.

**Yapılanlar:**
- `notebooks/BASLA.ipynb` geri yüklendi (5825 bayt, saf LF, 2 hücre).
- `src/config.py`: `COLAB_NOTEBOOK` artık `ONKO_COLAB_NOTEBOOK` ile
  ezilebiliyor. YALNIZCA testler için; değer verilmezse davranış aynı.
- `tests/test_asama7.py`: o denetim artık gerçek dosyaya DOKUNMUYOR. Aşama
  7'ye depoda var olmayan GÖRELİ bir yol veriyor
  (`notebooks/BU_DEFTER_YOK_TEST.ipynb`). Mutlak yol denendi,
  `colab_baglantisi()` haklı olarak reddetti (adres GitHub URL'sine giriyor).
- `_defterleri_geri_al()` sıkılaştırıldı: dosya yoksa artık geri koyuyor.
- İki yeni denetim: (a) bölüm bittiğinde depodaki gerçek defter yerinde mi;
  (b) testlerde gerçek ağacı taşıyan çağrı kalmamış mı — **AST ile**, düz
  metin aramasıyla değil. İlk yazdığımda denetim kendi satırındaki kelimeye
  çarpıp kaldı; bu kusur 16'nın (11 Aralık) üçüncü tekrarıydı.

**Ölçüm:** `test_asama7` 248/0 (önceki 1 kalan gitti), `test_hiz_kaydi` 64/0
(çöküyordu), `satir_sonu_denetimi` 10/0.

**Açık kalan küçük artık:** `nb_satir_sonu/` klasörü depo kökünde duruyor.
`test_asama7` onu `KOK / "nb_satir_sonu"` olarak yaratıyor, yani argv[2]
geçici dizin olmalı; kökte oluştuysa paket bir kez argv[2]=depo kökü ile
koşmuş demektir. Artığın kendisi zararsız, ama paketin kökü kirletebilmesi
ayrı bir kusur; **A46** olarak açıldı.

### A48 — ADMET etiket metinlerinde Türkçe harfler yok

**Ne görülüyor.** Sitedeki molekül başına etiketler şöyle çıkıyor:
`Karaciger hasari (DILI): uyari yok (olasilik 0.20) -- MODELIN EGITIM
KIMYASININ DISINDA ...`. Türkçe harfler (ğ, ı, ü, ö, ş, ç) hiç yok.
Sayfanın geri kalanı ("Konsensüs Z", "kilit rezidü", bütün yöntem metni)
düzgün Türkçe yazılıyor, yani fark göze batıyor.

**Nereden geliyor.** `admet_modelleri.py` içindeki `etiket_metni()` ve
`HEDEFLER` sözlüğündeki `kisa` adlar. Bu dosyanın o bölümü baştan beri
ASCII yazılmış.

**Neden bugün düzeltilmedi.** 23 Aralık'ta DILI eklenirken `kisa` adı
"Karaciğer hasarı (DILI)" diye Türkçe yazıldı ve koşuldu. Sonuç yarı
Türkçe bir cümle oldu: *"Karaciğer hasarı (DILI): uyari yok (olasilik
0.20)"*. Tek bir alanı düzeltmek işe yaramıyor; cümlenin tamamı
("uyari yok", "sinirda", "olasilik", "MODELIN EGITIM KIMYASININ DISINDA",
"guvence degildir") birlikte düzeltilmeli. Bu da dokuz uç noktayı, birkaç
test süitini (bu metinleri arayan denetimler var) ve sayfa metnini birden
ilgilendiriyor. Tutarlılık bozulmasın diye ad ASCII'ye geri alındı.

**Yapılacak iş.** `etiket_metni()` ve dokuz `kisa` adı birlikte Türkçe
harflerle yazmak, bu metinleri arayan testleri güncellemek, beş hedefin
aşama 2 + 6 + 7'sini yeniden koşturmak (modeller önbellekte, yaklaşık 10
dakika).

**Durum: KAPANDI (23 Aralık 2026).** Ölçülerek görüldü ki iş maddenin
yazdığından genişmiş ve bir de gizli kusuru varmış:

1. **Kapsam `etiket_metni()` + dokuz `kisa` addan ibaret değildi.** Sayfada
   görünen `soru`, `esik_notu`, `veri_kaynagi`, `etiket_anlami` alanları da
   ASCII'ydi (`docs/egfr/sonuc.html` içinde ölçüldü: `KAPSAM: olculen sey`
   5 kez, `ESIK YOK` 2 kez, `ETIKET (eleme DEGIL)` 9 kez). Yalnızca etiketi
   düzeltmek sayfayı yine yarı Türkçe bırakırdı — maddenin bir kez geri
   alınmasına yol açan durumun aynısı. **31 alan** birlikte Türkçeleştirildi,
   model kartının kendi cümleleri (`kullanim`, `esik_uyarisi`,
   `uygulanabilirlik_notu`, `warning`, `features`) dahil. `10 uM` da `10 µM`
   oldu.
2. **ASIL KUSUR: metni düzeltmek sayfayı DEĞİŞTİRMİYORDU.** Model kartı
   `soru` / `esik_notu` / `kullanim` metinlerini **eğitim anında** yazıyor
   ve kart diskte kalıyor. `egit()` model+kart görünce erken dönüyordu, yani
   kaynaktaki düzeltme hiçbir şeye dokunmuyordu. Önbellekteki parmak izini
   artırmak da yetmedi (o yalnızca paylaşılan önbelleği ilgilendiriyor;
   yerel dosyalar hep kazanıyor). Daha kötüsü: o koşum **eski kartları yeni
   parmak izi altında** paylaşılan önbelleğe yayınladı, yani yanlış kart
   kalıcı oldu. Bu tuzak aynı gün **iki kez** ısırdı (A2'nin toksisite
   işinde de olmuştu).
   **Düzeltme:** sürüm artık **kartın içinde** (`KART_SURUMU`, tek kaynak) ve
   `egit()` önce `kart_guncel()` sorusunu soruyor; tutmuyorsa kartı sessizce
   kullanmak yerine uyarı verip modeli yeniden eğitiyor. `onbellek.py` de
   sayıyı elle yazmak yerine aynı sabiti okuyor. Bundan sonra kart metnini
   değiştiren kimse elle dosya silmek zorunda kalmayacak.
3. **Ölçüm.** Dokuz model baştan eğitildi (12:11–12:26 arası; eğitim verileri
   de silindiği için indirmeler tekrarlandı). **Hiçbir sayı değişmedi:**
   45 model kartının tamamında ROC-AUC, güven aralığı, MCC ve satır sayıları
   birebir aynı (DILI yine 0,9137 [0,849–0,965]). Beş hedefin `veri.json`
   dosyalarında **3 672 sayısal alanın tamamı** aynı — değişiklik tamamen
   metinsel. Yayınlanan altı dosyada (tek sayfa + beş hedef gövdesi) eski
   ASCII biçimden **hiçbir iz kalmadı** (14 ayrı kalıp arandı, toplam 0).
4. **Yol boyunca iki hata yaptım ve ikisi de ölçümle yakalandı.** (a) Kapağı
   `--kok docs` ile koşturdum; o argüman *koşumların* kökünü istiyor
   (`<kok>/<hedef>/site/index.html`), `docs` verilince yayınlanmış düzende
   yalnızca yönlendirme bulundu ve beş hedefin de gövdesi düştü. `git
   checkout -- docs/` ile geri alındı (hiçbir şey yüklenmemişti, canlı site
   etkilenmedi), doğru kökle tekrar koşuldu. (b) `docs/<hedef>/sonuc.html`
   dosyalarını kapaktan önce silmek gerekiyordu ama onları geri üretmek için
   gerçek sayfanın önce `docs/<hedef>/index.html`e konması gerekiyor; bu
   adım atlanınca yedek gövde kaynağı kaybolmuştu. Yayınlanmış düzen
   birebir geri kuruldu (yönlendirme 370 bayt + `sonuc.html` ~134 kB).

**Testler:** `tests/test_admet_etiket.py` 198 kontrol (19'u yeni: görünen
alanların hepsinde Türkçe harf, etiket cümlesinde eski biçimin kalmaması,
`kart_guncel()`'in altı kararı, erken dönüşün sürüm denetimine bağlı olması,
önbelleğin aynı sabiti okuması). Tam paket: 28 süit, 2 782 kontrol, 0
başarısız.

### A47 — ADMET etiket modelleri alan başına kopyalanıyor, aşama 2 yavaşladı

**TEŞHİS DÜZELTİLDİ (23 Aralık 2026, aynı gün).** Burada önce "modeller
her alana kopyalanıyor" yazmıştım. **Yanlıştı.** Gerçek sebep bulundu:
`onbellek.py` içindeki `_yollar_admet_etiket()` fonksiyonu, paylaşılan
önbelleğe konulacak dosyaları **elle sayıyordu ve yalnızca P-gp ile
hERG'i içeriyordu.** Beş CYP modeli bu listeye hiç girmedi, dolayısıyla
paylaşılan önbelleğe **hiç konulmadı** ve her hedef alanında **baştan
eğitildi**. Ölçülen bedel: aşama 2 hedef başına ~16 dakika, beş hedef
için ~80 dakika — hepsi aynı beş modeli tekrar tekrar eğitmek için.
Hiçbir hata mesajı çıkmadı, çünkü eksik önbellek bir hata değil, yalnızca
yavaşlık olarak görünüyor.

**KANIT (sonradan ölçüldü).** Paylaşılan önbelleğin kendi girdilerine
bakıldı: eski girdi **8 dosya** taşıyordu, yani yalnızca P-gp ve hERG'in
dörder dosyası. Düzeltmeden sonra üretilen girdiler **36 dosya** taşıyor
(dokuz uç nokta × 4). Yani beş CYP modelinin önbelleğe hiç girmediği
tahmin değil, dosya sayısıyla görülen bir şey.

Bu, bir gün önce aşama 2, 6 ve 7'de düzelttiğim **aynı kusur sınıfının
altıncı örneğiydi**: elle yazılmış uç nokta listesi. O gün beşini
bulmuştum, bunu atlamıştım. Liste artık `HEDEFLER`'den üretiliyor ve
test paketi her uç nokta için dört dosyanın listede olmasını denetliyor.

**TEMİZ SINAV YAPILDI.** Bütün model dosyaları silindi ve önbellek
girdileri boşaltıldı. EGFR dokuz modeli baştan eğitti: **8 dakika**
(09:15–09:23). Sonra VEGFR2'nin de yerel modelleri silinmiş haldeyken
aşama 2'si koşuldu ve dokuzunun hepsi paylaşılan önbellekten geldi:
**72 saniye**. Düzeltmeden önce bu dokuzdan yalnızca ikisi (P-gp ve hERG)
önbellekten gelebiliyordu; kalan yedisi her hedefte baştan eğitilirdi.

**Durum:** KAPANDI. Modellerin ~390 MB tutması ayrı bir konu olarak
duruyor ama artık bir kez eğitilip paylaşıldıkları için acil değil.

**Neden önemli.** Dışarıdan gelen biri boru hattını baştan koşturmak
isterse yalnızca bu aşama için bir buçuk saatini veriyor ve diskte ~2 GB
yer açması gerekiyor. Model dosyaları `.gitignore`'da, depoya girmiyor —
yani kimse hazır indiremiyor, herkes kendi bilgisayarında üretiyor.

### A46. TEST PAKETİ DEPO KÖKÜNÜ KİRLETEBİLİYOR

`tests/test_asama7.py` geçici dizinini `KOK / "nb_satir_sonu"` olarak
yaratıyor. `KOK` argv[2], yani normalde geçici bir dizin — ama paket yanlış
argümanla çağrılırsa depo kökünde klasör açıyor ve orada bırakıyor. Gereken:
test kendi geçici dizinini `tempfile` ile açsın ve bitince silsin; ya da
argv[2] depo kökü ise paket koşmayı reddetsin. İkincisi daha iyi: sessizce
doğru yere yazmak yerine, yanlış çağrıyı yüzüne söylemek.

**Durum: KAPANDI (23 Aralık 2026).** İkinci yol seçildi. Ama önce ölçüldü ve
**zarar maddede yazandan ağırmış.**

**Ölçüm.** Depo köküne benzeyen sahte bir dizin kuruldu (`.git`, `DEVAM.md`,
`notebooks/BASLA.ipynb` kopyası) ve `py -3 tests/test_asama7.py src
<sahte_kok>` çağrıldı. Sonuç: test **GEÇTİ (çıkış 0)** ve

- `notebooks/BASLA.ipynb` **SİLİNDİ** (`tests/test_asama7.py:454` →
  `nb.unlink()`; "defter yoksa ne oluyor" durumunu sınamak için). O dosya
  depoda **izlenen** gerçek bir defter.
- `egfr/` ağacı sahte bir koşumla doldu: `egfr/logs/*_summary.json`,
  `egfr/site/index.html`, `egfr/site/veri.json`. Gerçek depoda bunlar
  **yayınlanan sitenin kaynağı**; 21 moleküllük sahte fikstür onların
  üzerine yazardı ve `kapak.py` o sahte veriyi `docs/`e taşırdı.
- `bin/`, `input/`, `nb_satir_sonu/` klasörleri açıldı ve kaldı
  (13 dosya).

Yani madde "klasör açıp bırakıyor" diyordu; gerçekte **izlenen bir dosyayı
siliyor ve yayın kaynağının üzerine yazıyor.** Hiçbiri hata vermiyordu,
çünkü testin kendi açısından her şey beklendiği gibiydi — yalnızca yanlış
yerde.

**Düzeltme.** Yeni `tests/gecici_dizin.py`: verilen yol bir proje çalışma
kopyasının içindeyse (`.git` ya da `DEVAM.md` / `DUZELTILECEKLER.md` /
`CLAUDE.md` işaretleri, altı basamak yukarı bakılarak) paket **hiçbir şey
yazmadan** çıkıyor (çıkış kodu 2) ve ne olacağını, doğru çağrının ne
olduğunu yazıyor. Geçici dizin alan **11 süitin hepsi** artık bu kapıdan
geçiyor. Sessizce kendi geçici dizinini açmak da olurdu; seçilmedi, çünkü o
zaman yanlış çağrı çalışmaya devam eder ve kimse yanlış yazdığını öğrenmez.

**Ölçülen sonuç.** Sahte kökle tekrar denendi: çıkış kodu 2,
`BASLA.ipynb` yerinde, kökte yalnızca kendi koyduğum `notebooks/` duruyor.
Kökün **altındaki** bir yol da (`<sahte_kok>/alt/defter`) reddedildi ve o
klasör **açılmadı bile**. Doğru çağrı bozulmadı: `test_asama7` 248,
`test_hedefler` 288, `test_defter` 69 kontrol, hepsi geçti.

**Testler.** Yeni süit `tests/test_gecici_dizin.py`, 26 kontrol: korumanın
beş kararı (kök, kökün altı, gerçek geçici, `.git`siz kopya, reddedilen
yolun diskte açılmaması), geçici dizin alan **her** süitin korumayı
gerçekten çağırması (süit listesi kaynaktan AST ile bulunuyor — elle liste
eskir ve yarın eklenen süit atlanırdı), ve koşturucunun `plan()`'ının
verdiği geçici yolların hiçbirinin proje içinde olmaması. Tam paket:
**29 süit, 2 808 kontrol, 0 başarısız.**

## C. KAYIT

- **26 Aralık 2026 (kod oturumu, yayına A64 notu):** Arat "not ekle" dedi.
  Yayındaki beş sonuç sayfasına ve ana sayfaya, sayıların üstüne, bu
  sonuçların eski (daha sıkı) Veber kapısıyla koştuğunu söyleyen dikkat
  kutusu kondu; İngilizcesi de eklendi ve gerçek tarayıcıda iki dilde
  ölçüldü. Not bilerek şablona konmadı (yeni koşumlarda doğru olmaz).
  Tam paket: 42 süit, 4 935 denetim, hepsi geçti.

- **26 Aralık 2026 (kod oturumu, A77 + A64 + A75):** Arat çeviriyi (A72)
  gözden geçirip onayladı. **A77 kapandı:** yazı boyutları `px`ten `rem`e
  çevrildi, kök yazı 24 px'te gövde 15→22,5 px ölçüldü; yolda 320 px'te
  29 px'lik yana taşma bulunup düzeltildi (taşma 0). **A64 kapandı
  (Arat'ın kararı):** Veber makaledeki hâline geldi, "ya da" dalı
  uygulandı; ölçüldü, 109 molekül geri geldi (3 153 → 3 262), eleyen kapı
  2 894 → 2 967. Gevşeme `veber_alternatif_dal` ile molekül başına
  görünüyor. **A75 kapandı (Arat'ın kararı):** `chemprop_pred` →
  `aktivite_tahmini`, grafik adı da değişti, eski adlı dosyalar için geçiş
  desteği eklendi; iki kusur yolda çıkıp düzeltildi (geçiş sözlüğünün
  kendisi bozulmuştu; yayındaki sayfaların İngilizcesi kırılmıştı).
  **A76 kapandı:** iş A72'de zaten yapılmıştı, doğrulandı. DEVAM.md'deki
  eskimiş üç bilgi (tarih, test sayısı, "Colab'da denenmedi") gerçeğe
  uyduruldu. Tam paket: 42 süit, 4 935 denetim, hepsi geçti.
  **ARAT'TA:** yayındaki beş hedef eski Veber kapısıyla koştu; yeniden
  koşturup yayınlamak onda.

- **25 Aralık 2026 (kod oturumu, A74 ikinci tur):** Dört temaya figür
  katmanı eklendi ve Arat "hepsini sade buldum" dedikten sonra belirginlik
  üç katına çıkarıldı (metin karşıtlığı düşmeden: ölçülen en kötü 6.50).
  Yılbaşına ren geyikli kızak, hediye, kar kümesi, zencefilli kurabiye ve
  kırmızı; denize kum, deniz yıldızı, kabuk, yengeç, batık gemi, hazine,
  iki tür kaplumbağa, köpekbalığı, denizaltı; moleküle benzen halkası;
  geceye tıklanan yere plazma atışı yapan ÖZGÜN bir ejderha (telifli
  karakter istendi, çizilmedi; gerekçe A74 maddesinde). Yeni süit
  `tests/test_sahne.py` (129 denetim) ve `tests/sahne_deneme.mjs`
  (42 denetim). A76 ve A77 açıldı.

- **25 Aralık 2026 20:56 (düz oturum):** Arat maskotu bal porsuğu yaptı; A73'e yazıldı, ilk logo taslağı `A73_LOGO_TASLAK.svg` (proje kökü, commit edilmedi).
- **25 Aralık 2026 19:54 (düz oturum):** A73 için `SVG Logo & Icon Maker` eklendi ve maddeye yazıldı. i18n (A72) için ayrı eklenti alınmadı: bulunanlar React/next-intl odaklı, site düz HTML/JS.
- **25 Aralık 2026 19:28 (düz oturum):** Arat, A74 (tema tasarımı) için kod oturumuna serbestlik tanıdı: figür/tema/etkileşim kararlarını eklentilerle kod oturumu verir; benim 19:25 figür listem yalnız ÖNERİ oldu. Sabit kalanlar: Açık/Koyu dokunulmaz, Yüksek karşıtlık kalır, erişilebilirlik ve çevrimdışı kurallar geçerli.
- **25 Aralık 2026 19:25 (düz oturum):** Arat A74'ün figür ve etkileşim kararlarını bana bıraktı; Açık/Koyu dokunulmaz dedi. Kararlar A74 "KARARLAR" bloğunda: Deniz ve Yılbaşı'ya sahne, iki yeni tema (Moleküller, Gece Gökyüzü), Yüksek karşıtlık teması erişilebilirlik sebebiyle KALDI (Arat isterse kaldırtır).
- **25 Aralık 2026 19:22 (düz oturum):** Arat A72/A73/A74'te `playground`, `frontend-design`, `design:*` ve `ui-design-review:*` araçlarının kullanılmasını istedi; maddelere "kullanılacak araçlar" satırı yazıldı. Ayrıca A74 kapsamı genişledi: mevcut temalar da figürlü olarak yeniden yapılacak.
- **25 Aralık 2026 (kod oturumu, A68):** adım aralığı yapıldı. Yeni tek
  kaynak `src/adim_araligi.py`; işe isteğe bağlı `adim_araligi` alanı eklendi
  (sürüm artmadı, sunucu değişmedi); imkânsız seçim koşum başlamadan
  reddediliyor (ÖLÇÜLDÜ: sıfırdan "yalnız aşama 4" durdu, yalnızca kurulum
  koştu); koşmayan aşama ekrana, uyarılara, koşum özetine ve sonuç
  sayfasının künyesine yazılıyor; sayfaya "Gelişmiş" bölümünde iki seçici
  kondu (varsayılan kapalı) ve "Ne olacak?" kutusu ile süre tahmini aralığa
  uydu. ÖLÇÜLEN KUSUR düzeltildi: kendiliğinden başlangıç seçilen bitişi
  aşınca hiçbir aşama koşmadığı halde "aşama 3 sonunda durduruldu" yazıyordu.
  Yeni süit `tests/test_adim_araligi.py` (117 denetim). Geçiş kipi
  YAPILMADI; maddenin kendi yedek yolu uygulandı.
- 25 Aralık 2026 (15:09) — **Künye kararı: Arat "kalsın" dedi** (A71 madde 8, iii; ek koşum sonucunda "iki koşumda üretildi" satırı kalacak). **Yeni konu: site tasarımı; A72 (İngilizce ikinci dil, sitenin kendi dil düğmesinden), A73 (logo ve sekme simgesi), A74 (figürlü, etkileşimli temalar) AÇILDI (düz oturum, kod yazılmadı).** Koddan: sitede hiç dil altyapısı yok (`<html lang="tr">` sabit); hiçbir sayfada favicon/logo yok (sekmedeki genel simgenin sebebi bu); altı temanın hepsi yalnızca renk (tek istisna Yılbaşı'nın 4 pikselik şeridi). Metin dört yere dağılmış (elle yazılan sayfa, iki Python üreticisi, işçi mesajları); ortak dosya listesine (`ORTAK_DOSYALAR`) yeni dosyalar eklenmeli ki indirilen sonuç zip'i çevrimdışı çalışsın. Arat'ın gösterdiği "文A" simgesi tarayıcının kendi çeviri simgesi; site oraya seçenek ekleyemez, kendi dil düğmesi yapılır (yorumum, teyit bekliyor).
- 25 Aralık 2026 (14:59) — **A71: sekme kararı kesinleşti ve ek koşumun girdisi/sonucu için tasarım yazıldı (düz oturum, kod yazılmadı).** Arat: skorlamalar ve yan hedef için ayrı sekme; kalanı önerildiği gibi (yorumum: iki sekme, "Ek analizler" ve "Gelişmiş"); GNINA "aynı koşumda" ve küçük bölme önerileri kabul. Arat'ın sorusu: ek koşum, ana koşumun sonucunu kullanıcı yüklemeden otomatik almalı, bitince son dosya tek başına yetmeli. Koddan: kullanıcı bize dosya göndermiyor, işçi şifreli bırakıyor; devam paketi (3,4–3,8 MB ölçüldü) sunucuda iş süresi (7 gün) boyunca işçi tarafından okunabiliyor ve "bitti" durumu okumayı engellemiyor → otomatik yol mümkün görünüyor, ölçülmedi. Yükleme yalnızca isteyene ve Colab'a. Sonuç paketi tam kurulur; eski sıralama saklanmalı; künyede "iki koşum" satırı önerisi Arat'ın kararında.
- 25 Aralık 2026 (14:49) — **A71'e yerleşim kararı işlendi (düz oturum, kod yazılmadı).** Arat: gelişmiş yan hedefler ve ek skorlamalar için ayrı bir sekme eklenebilir, ama asıl koşum sayfasında da en çok kullanılacak seçenekleri içeren küçük bir bölme olmalı. Koddan: `docs/hesapla.html` zaten sekmeli (Tara, Sonuçlar, Nasıl çalışıyor, Gizlilik ve SSS; ortak `sekme.js`), yeni sekme buna eklenir. Kural: her seçenek tek yerde yaşar; sekmedeki değişiklik "Tara"daki "Ne olacak?" kutusunda ve sekme başlığında görünür kalır; sekme adı adrese yazılmaz (adresin "#" kısmı şifre anahtarını taşıyor). "En çok kullanılacak" listesi ölçülmedi, tahmin; Arat'a üç soru açık (A71): GNINA "aynı koşumda", tek "Gelişmiş" sekmesi (A68+A69+A71) mi, küçük bölmenin içeriği.
- 25 Aralık 2026 (14:43) — **A71 AÇILDI (düz oturum, kod yazılmadı): "Ek analizler" bölümü.** Arat: GNINA (CNN) yan hedeflerle aynı yerde, "Ek skorlamalar" bölümünde dursun; ileride başka ek skorlamalar da gelebilsin; yan hedefler çoğaltılsın; yan hedefler için "aynı koşumda" ve "ayrı koşumda" seçenekleri olsun. A70'teki "CNN ekle düğmesi nerede" sorusu böylece cevaplandı. **Koddan çıkan bulgu (okundu, ÖLÇÜLMEDİ): işçi yolunda yan hedef taraması gerçek bir ölçüm değil.** Yan hedefe hiçbir molekül yerleştirilmiyor; yalnızca başka hedeflerin tamamlanmış koşum tablolarıyla birleştiriliyor ve işçi yalnızca ana hedefi koşturuyor, yani kullanıcının kendi molekülleriyle büyük olasılıkla hiçbir şey ölçülmüyor. Sayfa ise "her ek hedef taramayı ~yarım saat uzatır" diyor; bu cümle işçi yolunda büyük olasılıkla yanlış. "Aynı/ayrı koşumda" seçeneği için önce gerçek (doğrudan yerleştirme) yan hedef ölçümü gerekiyor = A21(a). Colab'da doğrulanmadı.
- 25 Aralık 2026 (14:34-14:35) — **A68-A70'e Arat'ın kararları işlendi (düz oturum, kod yazılmadı).** (1) **Genel ilke (A33'e yazıldı):** gelişmiş kullanıcıya her seçenek sunulur ama normal kullanıcı karışmaz; ileri seçenekler açılıp kapanan, varsayılan KAPALI "Gelişmiş" bölümlerinde durur; ben buna dürüstlük koşulu ekledim (kapalı bölümde değişen ayarın sonucu gizli kalamaz). (2) **A69:** kapı da kapatılabilsin, seçimin üstünde kırmızı uyarı olsun; testleri kapama ayrı, açılıp kapanan gelişmiş bölümlerde. (3) **A70:** ek koşumdan sonra iki sıralama da görünür, ama eski (CNN'siz) sıralama gelişmiş ve kapalı başlar; "CNN ekle" düğmesinin yeri Arat'a soruldu (öneri: gelişmiş). (4) **D-MPNN olmayacak** (isteğe bağlı kutu da yok); aşama 3 Random Forest. Bu A5'in iki sorusunu kapatıyor ama "D-MPNN" diyen kullanıcı metinleri (is_isci.py, hesapla-hedefler.json, README, index.html'de 5 yer) ve "yedek model" dili yanlış kalıyor; A70'e yazıldı. ÖLÇÜLMEDİ: hiçbir şey koşturulmadı.
- 25 Aralık 2026 — **A68, A69, A70 AÇILDI (düz oturum, kod yazılmadı).** Arat üç şey istedi, hepsi kod oturumunda yapılacak. **A68:** adım seçimi aralık olsun + elle başlangıç noktası (yalnız docking dahil); koddan çıkan asıl soru, atlanan aşamanın zorunlu çıktısını kimin üreteceği (geçiş kipi). **A69:** hangi testlerin koşacağı seçilebilsin (kapı, dokuz ADMET etiketi, ilaç benzerliği etiketleri); koddan çıkanlar: etiketler konsensüs sıralamaya girmiyor (kapatmak yalnızca süre kazandırır), kapı ise girdiği için kapıyı değiştiren iki koşumun sıraları kıyaslanamaz; beyin kapısı kapalıyken sayfa "beyne geçer" dememeli. **A70:** önceki "iki parçalı koşum" taslağı vazgeçildi; GNINA ve CUDA isteğe bağlı ek koşum olacak, ana koşum GPU'suz. Koddan çıkan asıl şey: CNN eklemek konsensüste CNN payını %0'dan ≈%44'e çıkarır, yani ek koşum yeniden sıralamadır, yalnızca sütun eklemek değildir. GPU'yu kullanan tek aşama 5'in GNINA kısmı (chemprop istisnası ölçülmedi). ÖLÇÜLMEDİ: hiçbir şey koşturulmadı; PLIP'in ek koşumdaki maliyeti, ek koşumun sunucuda nasıl temsil edileceği ve Colab'ın defter meta verisindeki GPU ayarını uygulaması açık.
- 25 Aralık 2026 — **Yayın denetimi: Y2 ölçüldü (iddia doğrulanmadı), Y4
  ve Y10 yapıldı.**
  (a) **Y2 — "boru hattı en umut verici molekülleri kaybediyor" iddiası
  BEŞ KOŞUMDA DOĞRULANMADI.** 10 Aralık'taki tek koşumun 8,2 kat
  zenginleşmesi bugünkü beş koşumda yok: konformeri üretilemeyen 9 molekül
  (VEGFR2) ML sıralamasının ortasında duruyor — sıraları 155 içinde 49-102,
  ortanca 72 (havuz ortancası 78), ilk 20'de hiçbiri yok, ML skorları
  6,188'e karşı 6,150. Dört hedefte bu ölçüm yapılamıyor, çünkü o
  koşumlarda konformer denemesi skorlamadan ÖNCE yapılmış ve başarısız
  molekül ML havuzuna hiç girmemiş. **Doğrulanan kısım:** kayıp kimyasal
  olarak sistematik — konformersiz moleküller belirgin biçimde daha büyük
  ve çok halkalı (ağır atom 37,8 / 19,7; halka 6,2 / 2,0; dönebilen bağ
  4,3 / 2,9) ve kayıp sessiz. Ölçüm: `olcumler/y2_cikti/sonuc.txt`.
  `DEVAM.md`'deki "en iyi adaylarda yoğunlaşıyor" cümlesi düzeltildi.
  (b) **Y4 — metal koordinasyonu uyarısı kullanıcıya söyleniyor** (A50'ye
  not düşüldü): hedef kataloğunda ve sonuç sayfasının yöntem bölümünde.
  MAO-B'deki FAD'ı metal sanan ilk yazım düzeltildi.
  (c) **Y10 — `YAYIN_BOLUM_KAPI_GEREKCESI.md` yazıldı:** kapı gerekçesi
  şeması, `dogrula()`'nın üç kuralı ve onları koruyan testler, makale
  bölümü biçiminde.
  (d) **Yan bulgu, düzeltildi:** hedef seçiciye eşleşmeyen bir değer
  gelince (`if (!h)` dalı) uyarı kutusu gizleniyor ama **metni içeride
  kalıyordu** — yani sayfada hâlâ bir önceki hedefin uyarısı duruyordu.
  Bugün görünmüyor (kutu gizli), ama kutuyu açan herhangi bir yol onu
  yanlış hedefin uyarısı olarak gösterirdi. `docs/hesapla.js` artık metni
  de siliyor; `test_is_kuyrugu`'na iki denetim eklendi.
  (e) Testler: `test_hedefler` 377, `test_asama7` 378, `test_is_kuyrugu`
  532, `test_arayuz` GEÇTİ.
  (f) **Y7 ölçüldü (aynı gün, ikinci iş):** uygulanabilirlik eşiği
  (Tanimoto 0,30) **hataya kalibre edildi**. On uç noktanın (BBB + dokuz
  ADMET) hepsinde, kendi sınav kümesinde, eşiğin ALTINDA ROC-AUC daha
  düşük: ortalama düşüş 0,161; en uç örnek P-gp 0,897 → **0,536**
  (rastgele atış); kapının kendisi olan BBB 0,937 → 0,761. Yeniden eğitim
  yapılmadı; doğrulama olarak on modelin tam ROC-AUC'si model kartındaki
  sayıyla birebir aynı çıktı. Ölçüm: `olcumler/y7_cikti/`. Bundan yeni
  madde **A67** açıldı (sayılar sitede yazmıyor).

- 25 Aralık 2026 — **A5'in gerçek sebebi bulundu ve düzeltildi; D-MPNN
  ilk kez koştu. A66 açılıp kapandı.**
  (a) D-MPNN'in hiç koşmamasının sebebi "chemprop kurulu değil" değilmiş:
  (1) konsol betiği PATH'te olmadığı için bulunamıyordu, (2) yedek çağrı
  `python -m chemprop.cli.main` chemprop 2.x'te hiçbir şey yapmadan 0 ile
  çıkıyordu, (3) bölme bayrakları tanınmadığı için sessizce eleniyordu.
  Üçü de düzeltildi; kritik bayraklar artık sessizce atılamıyor.
  (b) D-MPNN ilk kez uçtan uca koştu (VEGFR2, 50 tur, ~25 dk, CPU):
  **R² 0,5996** — yedek Random Forest **0,6386**. D-MPNN daha iyi DEĞİL,
  ama seçtiği 20 adayın yalnızca 2'si yedek modelinkiyle ortak.
  (c) Yedek modele düşülürse SEBEBİ artık koşumun özetine yazılıyor ve
  sayfada o sebep gösteriliyor; sayfa eskiden sebebi uyduruyordu
  ("Chemprop kurulamadı").
  (d) **A66:** EGFR'nin aşama 1 ve 3 özetleri elle yazılmış, damgasız
  dosyalarmış; sayfa onlardan "Taranan molekül 1204 / Aday seçimi 120 /
  Kütüphane 31561" yazıyordu (o koşum 200 molekülle koşmuştu). Aşama 7
  artık damgasız özeti künyede bildiriyor.
  (e) **Arat'ın kararı bekleniyor:** yayın koşumları D-MPNN ile yeniden
  koşulsun mu, ve chemprop GPU'suz makinelerde varsayılan kurulsun mu?
- 25 Aralık 2026 — **A7 KAPANDI: Arat'ın kararı "600'de kalsın".**
  Yerleştirme zaman sınırı 600 saniyede bırakıldı (ölçüm 900 s'yi
  destekliyordu, karar Arat'ın). Ayar değiştirilmedi; karar ve ölçüm
  sayıları `config.py` içinde `VINA_TIMEOUT_S` satırının üstüne yazıldı ki
  sonraki oturum aynı tartışmayı baştan açmasın. "Daha fazla aday seç"
  seçeneği için işlem yapılmadı (ölçüm gerektirmiyor).
- 25 Aralık 2026 — **A7 ÖLÇÜLDÜ (karar bekliyor), A65 açılıp KAPANDI.**
  (a) Yerleştirme zaman aşımı ölçüldü: beş koşumun 105 ligandının **1'i**
  düştü (A7'nin yazdığı "4" değil). Düşen ligand tek başına **465 s**'de
  bitiyor — 600 s'nin altında; gerçek koşumda düşmesinin sebebi dört
  ligandın dört çekirdeği paylaşması. Skoru -5,675 kcal/mol olurdu, yani
  21 ligandlık sıralamada 14. — "en iyi adayları kaybettiriyor" bu
  koşumlar için doğrulanmadı. Tamamlananların süresi: ortanca 56 s, en
  uzun 513 s; 900 s sınır olsaydı hiçbiri düşmezdi.
  (b) Ölçüm sırasında **A65** bulundu ve kapatıldı: EGFR'nin ligand
  defteri yerleştirme sonuçlarından eskiydi, sayfa aynı anda "21
  yerleştirildi" (tablo) ve "4'ü zaman aşımından düştü, 16 aday
  yerleştirilmedi" (defter) diyordu. Aşama 7 artık bayat defteri yeniden
  üretiyor; üretemezse sayfa durumu yazıyor. EGFR sayfası düzeldi.
  (c) Sonuç sayfalarının künyesine **"Yerleştirme zaman sınırı"** satırı
  eklendi (sınır + kaç ligandın aştığı + kimlikler; aşan yoksa "aşan
  ligand yok"). Aşama 4 artık kullandığı sınırı özetine yazıyor.
  (d) Defterdeki zaman aşımı açıklaması ölçümle uyumlu hâle getirildi
  (süre esneklikten çok büyüklükle artıyor: 0,53 vs 0,38).
  (d2) A65'in içinde ikinci bir kusur daha kapandı: defter tabloda duran
  molekül için "rapora girmedi" diyordu; "ilk-10 kısa listesine girmedi"
  oldu.
  (e) **Arat'ın kararı bekleniyor:** sınır 600 s'den 900 s'ye çıkarılsın
  mı, ve kaybı telafi için daha fazla aday seçilsin mi (ölçüm
  gerektirmiyor gibi görünüyor). Ayrıntı: A7 maddesi.
- 25 Aralık 2026 — **A24 KAPANDI, A44 doğrulanıp kapatıldı, A64 açıldı.**
  (a) Veber'in sınırı **özgün makaleden** doğrulandı (PubMed 12036371,
  doi:10.1021/jm020017n): "10 ya da daha az dönebilen bağ" ve "TPSA ≤ 140 Å²
  (ya da 12 ya da daha az hidrojen bağı verici + alıcı)". Koddaki 10 ve 140
  **doğruymuş**; karışıklığın sebebi de belli oldu — başka kaynaklardaki "12"
  dönebilen bağ değil, **hidrojen bağı sayısı**. DOI kaynağa eklendi, not
  doğrulanmış metinle değişti, `common.py` eşikleri artık `filtreler.py`den
  okuyor (iki yerde yazılıydı, biri değişse öteki sessizce eski sınırla
  ölçerdi). `test_filtreler` 74 → 78.
  (b) **A44 bayatmış:** istediği üç şeyin (künyede model kartı, yöntem
  paragrafı, molekül başına uygulanabilirlik kolonu) üçü de yapılmıştı; kodda
  ve üretilmiş sayfada tek tek doğrulanıp kapatıldı.
  (c) **A64 açıldı:** Veber'in "ya da" dalı uygulanmıyor; ölçüldü, 4 268
  moleküllük kütüphanede **109 molekülü (%2,55)** bu yüzden düşürüyoruz.
  Eleyen kapıyı gevşetmek karar olduğu için **değiştirilmedi**, Arat'a soruldu.
  Tam paket: **33 süit, 3757 denetim, 0 kaldı**.
- 25 Aralık 2026 — **A63 KAPANDI: künyedeki "Koşum platformu" yanlış makineyi
  yazıyordu.** Aşama 0'ın özeti yoksa alan sayfayı ÜRETEN makineye düşüyordu;
  yayındaki beş örnek sayfanın hepsinde "WSL2" yazıyordu ve bu, koşumun değil
  yayının makinesiydi (hiçbir hedefin `00_setup_summary.json`'ı yoktu —
  düzeltmeden önce doğrulandı). Artık değer yalnızca koşumun kendi aşama
  kayıtlarından okunuyor (aşama 0 → 4 → 5 → 3 → 1 → 6), yanında **nereden
  okunduğu** yazıyor, bulunamazsa "bilinmiyor" diyor ve yayın makinesine asla
  düşmüyor. "Sayfayı üreten makine" ayrı satır oldu, **"Koşum tarihi"** satırı
  geldi (aynı kayıttan, yerel saat notuyla) ve sayfanın üst satırındaki tarih
  artık açıkça "sayfa üretimi" diyor. Ölçüldü: beş örnek koşumun gerçek
  platformu `Linux-4.4.0-19041-Microsoft-...` (aşama 4 kaydı) ve EGFR'nin koşum
  tarihi 23 Aralık — sayfa ise 24 Aralık'ta üretilmiş, yani künye iki ayrı şeyi
  tek satırda karıştırıyormuş. Denetimler: `test_asama7` 346 → 357,
  `test_is_kuyrugu` 526 → 530. Tam paket: **33 süit, 3753 denetim, 0 kaldı**.
- 25 Aralık 2026 — **A62 KAPANDI: sekmeler, temalar ve büyük 3B penceresi.**
  Arat "sayfalar çok uzun, 2B/3B ve grafikler için ayrı sekme, farklı
  temalar" dedi. Üç sayfa da artık **tek** sekme kodunu (`docs/sekme.js`) ve
  **tek** renk kaynağını (`docs/temalar.css`) kullanıyor; yayın sayfası
  Özet · Adaylar · Yapılar (2B | 3B) · Grafikler · Yöntem, kendi koşum
  sayfasının raporu da aynı beşli. Temalar: cihaz ayarı (varsayılan), açık,
  koyu, deniz, **yılbaşı**, yüksek karşıtlık; seçim yalnızca tarayıcıda
  saklanıyor ve bu gizlilik listesine yazıldı. 3B penceresi 440 px'ten
  `clamp(360px, 72vh, 900px)`e çıktı ve **tam ekran** düğmesi geldi
  (tarayıcının kendi tam ekranı çerçeve içinde sessizce çalışmıyordu;
  kendi büyütmemiz yazıldı). `hesapla.html`deki 59 ham renk ve 20+
  `prefers-color-scheme` kopyası silindi; **A58'in "tek kip" kısıtı**
  sebebi kalmadığı için kaldırıldı. CSP'ye `style-src 'self'` eklendi (ortak
  dosya engelleniyordu). Yeni süit `tests/test_tema.py`: her temada 14 renk
  çiftinin **WCAG karşıtlık oranı ölçülüyor** (42 denetim). Tam paket:
  **33 süit, 3738 denetim, 0 kaldı** (+ Node 58).
- 24 Aralık 2026 — **A61 KAPANDI: 3B poz görüntüleyici geldi (3b) ve yayındaki beş örnek koşuma da kondu.** Sonuç sayfasında "3B yerleştirme pozu" bölümü: reseptör gri kurdele, aday **mavi**, kristaldeki gerçek ilaç (istenirse) **turuncu**, PLIP etkileşimleri **kırmızı kesik çizgi + mesafe etiketi**, kilit rezidüler adıyla, cep yüzeyi, molekül başına üç poz düğmesi (her birinin kendi Vina skoru, en iyisi ★), tablodan/karttan seçince 3B oraya gidiyor, PNG + SDF + PDB indirme. **Dürüstlük kutusu bölümün başında:** "Bu bir TAHMİNDİR… deneyle ölçülmüş bir yapı değildir"; hedefin kendi uyarısı **katalogdan** (MAO-B'de FAD kofaktörü), etkileşimlerin hangi poz için olduğu, hidrojenlerin ekranda gizli olduğu yazılı. Başka poza geçilince çizgiler **kayboluyor** ve sebebi yazıyor. **Ekran mantığı tek dosyada** (`docs/poz-bolum.js`): bölüm üç yerde duruyor (kendi koşumun sayfası, `docs/<hedef>/sonuc.html`, tek sayfa) ama kod bir tane; tek sayfada kimliklere `--<hedef>` soneki ekleniyor, **olmasaydı** ilk hedef dışındaki dört bölüm ölü kalırdı. **İki gerçek kusur yolda bulundu:** `colorscheme: null` gerçek molekülde çöküyordu ve `display:none` kutuda kurulan WebGL tuvali 0×0 olup **sessizce** boş kalıyordu (ikisi de düzeltildi, denetimleri kondu); "cep yüzeyi (yavaş)" etiketi de ölçümle yanlış çıktı (0,1 sn), ekrana artık ölçülen süre yazılıyor. **BOYUT ÖLÇÜLDÜ:** yayına eklenen poz dosyaları **2,06 MB** (EGFR 397,0 · VEGFR2 365,9 · AChE 501,1 · MAO-B 486,5 · c-MET 363,4 kB), beş `sonuc.html` 744,3 → 764,0 kB, tek sayfa 554,9 → 568,5 kB, `docs/` toplamı 10,96 MB; kütüphane (579 kB) ve poz dosyaları **ancak "aç" denince** iniyor (ölçüldü: sayfa açılırken `docking/` altından hiçbir istek gitmiyor). ÖLÇÜLDÜ uçtan uca: kendi koşum ekranında ve yayındaki sayfalarda, iki hedef aynı anda açıkken, 375 px'te taşma yok, konsol temiz. `test_is_kuyrugu.py` 486 → **532**, `test_asama7.py` 320 → **345**, `test_tek_sayfa.py` 148 → **168**, `sonuc_paketi.test.mjs` 39 → **58**. Ayrıntı: `DEVAM.md` §2.66.
- 24 Aralık 2026 — **Yayından sonra ikinci kusur: tek sayfada 3B penceresi 0 piksel yüksekliğindeydi.** Düğme çalışıyor, tuval kuruluyor, bilgi satırı doğru yazıyor ama **görünen hiçbir şey yok**. Sebep: yükseklik `#poz-goruntu` kuralıyla veriliyordu, tek sayfada ise kimliklerin sonuna `--<hedef>` ekleniyor ve o kural hiçbir şeye uymuyordu. Ölçü artık `.poz-goruntu` **sınıfından** geliyor (ölçüldü: kutu 896×440, tuval 1792×880); iki denetim kimliğe geri dönülmesini engelliyor. Bu oturumun **ikinci** "0 piksel" kusuru (ilki gizli kutuda kurulan tuvaldi); ikisi de çökmeden, sessizce boş ekran veriyor.
- 24 Aralık 2026 — **Yayından hemen sonra bir kusur yakalandı ve kapatıldı: poz dosyalarının yarısı depoya hiç girmemişti.** `.gitignore` içindeki `*.sdf` kuralı (koşum çıktıları depoya girmesin diye) yayındaki `docs/<hedef>/docking/*.sdf` dosyalarını da eledi. Testler **geçti** (dosyalar diskte vardı), commit atıldı, site yayınlandı ve canlı sitede `docking_poses_top3.sdf` **404** verdi — yani "3B'yi aç" düğmesi yayında çalışmazdı. İstisna satırı eklendi (`!docs/*/docking/*.sdf`, örnek ZIP'teki gibi) ve `test_tek_sayfa.py` artık yayının göstereceği her poz dosyası için **git'e soruyor** (`git check-ignore`); denetimin gerçekten yakaladığı, kural geçici kaldırılarak ölçüldü. Diskte olmak yetmez, depoya da girmeli.
- **24 Aralık (A61/3a YAPILDI — 3B'nin VERİ tarafı):** Görüntüleyicinin
  ihtiyaç duyduğu her şey artık sonuç paketinde. Pakete giren altı dosya tek
  bir listeden okunuyor (`devam_paketi.SONUC_DOCKING_DOSYALARI` + kristal
  ligand deseni); yeni `src/poz_ciktilari.py` hem aday başına 3 pozu
  (her pozun kendi Vina skoruyla, en iyisi işaretli) hem de PLIP'in küçük
  etkileşim dosyasını üretiyor ve **bitmiş bir koşumdan da** üretebiliyor
  (yoksa örnek koşum için saatlerce yerleştirme yeniden koşturulurdu).
  **Ölçüldü:** poz dosyaları ham 397,0 kB → zip içinde **81,2 kB**; işçi
  paketi 1699,5 → 1782,9 kB; yayındaki örnek paket 1696,6 → 1739,6 kB.
  **Kayıpsızlık doğrulandı:** 63 pozun 63'ü de PDBQT'dekiyle birebir aynı
  koordinatta; ilk ölçümdeki 12 "fark" Meeko'nun sahte `G0` atomlarıydı.
  **3Dmol.js lisansı doğrulandı (BSD-3-Clause)** ve kütüphane siteye kendi
  dosyası olarak kondu; **CSP'yi gevşetmek gerekmedi** (ölçüldü: `eval`
  yalnızca metin geri çağırma yolunda, işçi yolu `$3Dmol` tanımsız olduğu
  için hiç denenmiyor). Bu oturumda ayrıca gerçek bir kusur bulundu:
  ZIP okuyucusu yalnızca **sıkışık** boyutu verdiği için poz tavanı hiç
  çalışmıyordu; açılmış boyut da okunacak şekilde düzeltildi. Kalan:
  **(3b)** görüntüleyicinin kendisi.
- **23 Aralık (A53 KAPANDI):** BBB eğitim verisindeki çelişkili etiketler
  çözüldü. Arat "önerdiğini yap" dedi; önerilen 2. yol (çoğunluk etiketi)
  uygulamadan önce sayıldığında tek başına yetmedi — 131 çelişkili grubun
  66'sı berabere çıktı, orada çoğunluk yok. Melez politika uygulandı:
  çoğunluğu olan 65 grupta azınlıktaki 76 molekül yeniden etiketlendi,
  berabere kalan 66 grup (150 molekül) eğitimden çıkarıldı; veri 7 742 →
  7 592, kalan çelişki 0. ROC-AUC 0,9125 → 0,9191, tavan %97,09 → %100 ve
  sayfa bu yükselişin modelin iyileşmesi OLMADIĞINI yazıyor. Kart sürümü
  3 (`BBB_KART_SURUMU`), yani eski model ve eski kart kendiliğinden
  yenilendi. Beş hedef yeniden koşuldu; sıralama oynadı ama dört hedefte
  de 1. sıra aynı kaldı (ayrıntı A53 maddesinde).
- **23 Aralık (A53 AÇILDI):** A44'ün içindeki karara bağlanmamış öneri
  kendi maddesi oldu. BBB eğitim verisinde aynı girdiye zıt etiket taşıyan
  429 molekül (%5,54) var ve bu, test setinde %97,09'luk bir tavan
  getiriyor; sebebi B3DB'nin stereoizomerleri ayrı sayması ama Morgan
  parmak izinin kiraliteyi görmemesi. A44 bunu görünür kıldı (her koşumda
  ölçülüyor, sitede yazıyor) ama veriye dokunmadı, çünkü dokunmak bir
  karardır. Maddede dört yol ve her birinin bedeli yazılı; 3. yol
  (kiraliteyi göstermek) sebebi düzeltir ama aynı parmak izini kullanan on
  bir modelin hepsini yeniden eğitmeyi ve bütün ROC-AUC sayılarını
  yenilemeyi gerektirir. Karar Arat'ın.

- **23 Aralık (A52 KAPANDI, aynı gün):** Arat "önerdiğini yap" dedi;
  `braf` ve `parp1` bariyer kapısına alındı (`cns=True`). Gerekçeler
  kaynaklı: BRAF'ta dabrafenib+trametinib'in kafa içi yanıtı, PARP1'de
  inhibitörlerin bilinen beyin geçişi sorunu ve özellikle bariyeri geçsin
  diye tasarlanan AZD9574. Kapı dağılımı 10/4 oldu; iki hedef de hiç
  koşmadığı için yayınlanmış hiçbir sayı değişmedi. Artık hiçbir hedefin
  gerekçesinde "gözden geçirilmeli" uyarısı yok (test denetliyor).

- **23 Aralık (A44 KAPANDI):** BBB modelinin kaynağı, bölmesi ve ölçülen
  başarısı artık SİTEDE yazıyor; çelişkili satırların getirdiği %97,09
  tavanı her koşumda yeniden ölçülüyor (dokuz sayının dokuzu da daha önceki
  tek seferlik ölçümle birebir tuttu); molekül başına `bbb_yakinlik` kolonu
  aşama 2'den sayfaya kadar taşınıyor (166/201 molekül eğitim setine 0,3'ten
  uzak). Ölçerken yeni bir şey bulundu: **pozitif kontrol (Erlotinib) BBB
  eğitim verisinin içinde** — yakınlığı 1,0. Kütüphanenin gerçek tavanı 0,80.
  Artık en yüksek yakınlık yalnızca kütüphaneden hesaplanıyor ve sayfa
  kontrolün BBB sayısının bir tahmin değil ezber olabileceğini söylüyor.
  A48'in kart eskimesi tuzağı BBB kartında da vardı, aynı şekilde kapatıldı.
  Hiçbir eski sayı değişmedi. `load_bbb_dataset()` çelişki ayıklama önerisi
  bilerek YAPILMADI: karar verilmemişti.

- **23 Aralık (A50 ÖLÇÜLDÜ: `ca9` kurtuldu, `ca2` kurtulmadı):** Arat "yap"
  dedi, 1,4 GB CUDA 12 kütüphanesi kuruldu ve GNINA bu bilgisayarda,
  **işlemcide** koştu (iki hedef ~8 dakika). **Teşhisim yarım yanlıştı,
  düzelttim:** asıl engel eksik kütüphaneler değil, WSL1'in `/mnt/c`
  üzerindeki bir programı doğrudan çalıştırmamasıymış; dinamik yükleyiciyle
  çağırınca çalışıyor. "WSL1'de GPU yok, olmaz" korkusu da boş çıktı.
  **Sonuç:** `ca9`'da CNNscore, Vina'nın 4. sıraya attığı doğru pozu
  (1,813 Å) en üste aldı (0,880'e karşı yanlış pozlarda 0,10-0,18) ve
  GNINA'nın kendi araması 0,989 Å verdi — Arat'ın seçtiği 3. seçenek bu
  hedefte **işe yarıyor**. `ca2`'de yaramadı: arama doğru pozu buluyor
  (1,175 Å) ama 4. sıraya koyuyor. **Beklenmedik bulgu:** GNINA'nın iki
  ölçüsü ayrışıyor — CNNscore doğru pozu buldu, **CNNaffinity iki hedefte
  de yanlış pozu üste koydu**, oysa aşama 6 ikisini de konsensüs bileşeni
  kullanıyor. Ayrıca `ca2`'de Vina dokuz poza da 0,00 kcal/mol verdi; bu
  bir skor değil, hesaplanamadığının işareti — ayrı bir kusur olabilir,
  ölçülmedi. **Kod DEĞİŞMEDİ**, aşama 4 iki hedefte de hâlâ duruyor; üç
  karar Arat'ı bekliyor. Ölçüm tek tohum (42), tek ligand, bir kez:
  "GNINA bu aileyi çözdü" demeye yetmez.

- **23 Aralık (A3 ve A4 KAPANDI, A52 açıldı):** VEGFR2'nin kapısının neden
  bariyer kapısı olmadığı bulundu (katalogtaki tek `cns` işareti), **bilerek
  böyle olduğu** kaynaklarıyla yazıldı ve canlı siteye kondu; hedef damarın
  kan tarafında olduğu için bariyer kapısı geçerli adayları elerdi. Yeniden
  koşum yapılmadı (koşum klasörleri bu makinede yok) ve bu açıkça yazıldı.
  Gerekçe artık **veri**: 14 hedefin hepsinde `kapi_gerekce`, yayına atıf
  yapanda zorunlu `kapi_kaynak`. Proje amacı README ve HEDEFLER'in başına
  yazıldı, üç rolün kullanıcı seçimi olduğu vurgulandı; kataloğa "rol" alanı
  bilerek eklenmedi. Yan bulgu A52 oldu: `braf` ve `parp1` da bariyer kapısı
  kapalı ama hedefleri hücrenin içinde — işaretler Arat karar verene kadar
  değiştirilmedi.
- **23 Aralık (A50'nin 3. kısmı denendi, yerel yol kapalı çıktı):** Arat
  "A50'yi yap" dedi. Kararı (seçenek 1 ve 3) başka oturumda verilmiş ve 1.
  kısım zaten bitmişti; açık olan GNINA ölçümü koşturulmaya çalışıldı.
  Önce betik denetlendi (hiç koşmamıştı): beklediği dosyalar, okuduğu SDF
  özellikleri ve kullandığı altı GNINA seçeneğinin hepsi doğrulandı —
  **betikte kusur yok.** Sonra `bin/gnina` denendi ve çalışmadı:
  `Exec format error`, sebebi yedi CUDA kütüphanesinin eksik olması
  (WSL'de CUDA 13 kurulu, GNINA CUDA 12 istiyor) ve bu makinenin
  **WSL1** olması — WSL1'de ekran kartı erişimi hiç yok. Eksikleri
  tamamlamak PyPI'dan ~1,4 GB indirmek demek ve **sonucu garanti
  etmiyor**; bu yüzden indirme YAPILMADI, Arat'a soruldu.
  `A50_EVDE_YAPILACAK.md` ölçüme göre yeniden yazıldı: 1. yol artık
  "bilinmeyen" değil, "denendi, kapalı" diyor ve denemek isteyene doğru
  `pip` + `LD_LIBRARY_PATH` komutlarını veriyor; sağlam yol olarak Colab
  kalıyor. **Hiçbir sayı uydurulmadı: GNINA ölçümü HÂLÂ YAPILMADI.**
- **23 Aralık (A46 KAPANDI):** test paketi artık depo kökünü kirletemiyor.
  Ölçünce zarar maddede yazandan ağır çıktı: sahte bir kökle denendiğinde
  `test_asama7.py` **GEÇTİ** ama `notebooks/BASLA.ipynb` dosyasını sildi,
  `egfr/logs` ve `egfr/site/veri.json` üzerine sahte fikstür yazdı ve dört
  klasör bıraktı. Yeni `tests/gecici_dizin.py` verilen yol bir proje
  kopyasının içindeyse hiçbir şey yazmadan çıkıyor (çıkış 2) ve doğrusunu
  söylüyor; geçici dizin alan 11 süitin hepsi oradan geçiyor. Yeni süit
  `test_gecici_dizin.py` (26 kontrol) süit listesini kaynaktan AST ile
  buluyor, böylece yarın eklenen bir süit korumayı unutursa yakalanıyor.

- **23 Aralık (A34 ve A35 — lisans):** Arat **Apache 2.0**'ı seçti;
  `LICENSE` apache.org'dan birebir indirildi (sha256 üç yere yazıldı,
  test bozulmasını yakalıyor), `NOTICE` ve README §8 eklendi. A35'in
  "hafızadan, doğrulanmadı" diyen yedi satırının hepsi aracın **kendi
  deposundaki LICENSE dosyasından** okundu; **ikisi yanlış çıktı.**
  PDB "atıf yeterli" değil, resmen **CC0 1.0**'mış (iyi yönde).
  Asıl bulgu CMNPD'de: 18 Aralık'ta "lisans BULUNAMADI" diye kaydedilmiş,
  oysa **varmış** — site JavaScript ile çizildiği için düz indirmeyle
  sayfa boş geliyormuş (ölçüldü: metin olarak yalnızca "CMNPD" dönüyor).
  Gerçek bir tarayıcıda açılınca şartlar çıktı: **CC BY-NC-SA 4.0**,
  yani **ticari kullanım yasak**. Beş gün boyunca yanlış bir şey kayıtlı
  kalmış; ders şu: "bulunamadı" ile "yok" aynı şey değil. Arat "dosyalar
  kalsın + açık not" dedi; `KAYNAK.json` ve **yayınlanan altı sayfanın**
  altbilgisi artık lisansı adıyla, bağlantısıyla ve ticari yasağıyla
  yazıyor (eskiden "kendi kullanım koşullarına bakınız" diyordu, yani
  hiçbir şey söylemiyordu). A35'in iki alt sorusu da ölçüldü: **ham
  ChEMBL değerleri yayınlanmıyor** (190 kolon sayıldı) ve **"SeaMDock"
  projede gerçekten yok**, dolayısıyla yükümlülüğü de yok. Yeni süit
  `tests/test_lisans.py` (yazıldığında 80, incelemeden sonra **88**
  denetim) yalnızca metni değil, metnin
  **yayınlanan sayfada gerçekten durduğunu** da denetliyor — A48'de kaynak
  düzelip sayfa eski kaldığı için; yakaladığı da doğrulandı (bir sayfa
  bilerek eskitildi, dördünü birden bildirdi). Yol boyunca kendi yazdığım
  iki şey yanlıştı ve düzeltildi: ChEMBL atfının cilt/sayfa numarasını
  hafızadan yazmıştım (Crossref'ten doğrulandı, dört DOI'nin hepsi) ve
  yeni testin bir denetimi `kl` değişkeni henüz tanımlanmadan koştuğu
  için **sahte geçiyordu**. Kapanmayan parçalar: Zenodo DOI ve üniversite
  görüşmesi (Arat'ın kendi hesabı/randevusu), CMNPD'ye mektup, ve yeni
  açılan **A51** — CMNPD ile ChEMBL'in iki "aynı lisans" koşulu aynı
  sayfada çakışıyor, bu kod yazarak çözülmez.
  **A42 ikinci kez görüldü** (ayrıntı maddesinde): tam süit bir kez
  "1 kaldi" dedi, sonraki koşum temiz geçti ve günlükler yine üzerine
  yazıldı. Üstü örtülmedi; yeni ve eleyici tek bilgi, başarısız koşumda
  toplam denetim sayısının aynı kalmış olması (yani bir süit çökmedi,
  tek bir denetim kaldı). Tam paket: 30 süit, 2 892 denetim.

- **23 Aralık (A48 KAPANDI):** ADMET etiketleri artık Türkçe harflerle
  yazılıyor. İş maddenin yazdığından genişti: sayfada görünen 31 alan
  (soru, eşik notu, veri kaynağı, etiket anlamı ve kartın kendi cümleleri)
  da ASCII'ydi. Asıl kusur başkaydı: kart metinleri **eğitim anında**
  yazıldığı ve `egit()` diskteki kartı sorgusuz kullandığı için kaynaktaki
  düzeltme sayfaya hiç yansımıyordu; üstelik o koşum eski kartları yeni
  parmak izi altında önbelleğe yayınlıyordu. Sürüm artık kartın içinde ve
  `egit()` eskiyi fark edip yeniden eğitiyor. Dokuz model baştan eğitildi:
  **hiçbir sayı değişmedi** (45 kartta ROC-AUC/aralık/MCC birebir aynı,
  beş hedefin veri.json'unda 3 672 sayısal alanın tamamı aynı). Yayınlanan
  altı dosyada eski ASCII biçimden iz kalmadı. Yol boyunca iki hatam oldu
  (kapağa yanlış kök verdim, gövde yedeğini atladım); ikisi de ölçümle
  yakalandı ve geri alındı, canlı siteye hiçbir şey yüklenmemişti.

- **23 Aralık (A50 karar):** Arat A50 için 1 ve 3'ü seçti. `ca2` ve `ca9`
  şimdilik olduğu gibi kalıyor (aşama 4 duruyor); çözüm GNINA ile puanlama,
  A6'ya (GPU) bağlı. Kod değişmedi, yalnızca belge.

- **23 Aralık (A28 KAPANDI, A50 açıldı):** ABL1, CDK2 ve CA II'nin doğru
  akrabaları katalağa girdi — `pdgfra`, `cdk4`, `cdk6`, `ca9`. Dördünün de
  kimliği canlı ChEMBL ve RCSB'ye karşı doğrulandı, kilit rezidüleri
  yapının kendisinden ÖLÇÜLDÜ (ezberden yazılmadı; aşama 4'ün bağımsız
  denetimi PDGFRA'da 9/9 örtüşme verdi). Redocking de ölçüldü: üçü geçti
  (0,505 / 1,510 / 1,711 Å), **`ca9` geçmedi (5,944 Å)**. Geçmeyeni
  "eklendi" deyip susmak yerine ölçüm koda, belgeye ve teste yazıldı.
  Karşılaştırma için `ca2` de koşuldu ve **daha kötü** çıktı (7,919 Å, en
  iyi afinite 0,00 kcal/mol) — yani bu, yeni hedefin değil karbonik
  anhidraz ailesinin sınırı ve `ca2` bunu 9 Aralık'tan beri taşıyormuş,
  hiç koşmadığı için görülmemiş. O bulgu **A50** olarak açıldı ve Arat'ın
  kararını bekliyor (dört seçenek yazılı). Bu iş sırasında kendi yazdığım
  bir cümle yanlış çıktı ve düzeltildi: "CDK4'ün ilaç bağlı ko-kristali
  yok" demiştim, oysa 7SJ3 var (abemasiklib, 2,51 Å, makalesi de var) —
  CDK4 bu yüzden katalağa EKLENDİ, mazeretle geçiştirilmedi.
  **NOT:** bu iş başlarken A49 başka bir oturumda yazılıyordu; o oturumun
  commit edilmemiş dosyalarına (CLAUDE.md gereği) DOKUNULMADI, iş bitince
  `7aa9d4b` olarak indi.
- **23 Aralık (A49 KAPANDI):** Yan etki hedeflerini artık kullanıcı
  seçiyor. Seçim kendi çalışma alanına yazılıyor ve alt sürece gerçekten
  geçiyor (ölçüldü). "Seçmedim" ile "istemiyorum" ayrıldı: ilkinde davranış
  değişmiyor, ikincisinde tarama kapanıyor ve bunun "yan etkisi yok"
  anlamına GELMEDİĞİ ekranda yazıyor. Koşmamış bir hedefin uyarı
  üretmeyeceği seçeneğin kendi etiketinde yazıyor — kusur 31'in
  ("ölçülmedi" ile "temiz" aynı şey değil) tekrarını önlemek için.
  A27'den kalan son parça da böylece kapandı.

- **23 Aralık (A27 KAPANDI, A49 açıldı):** Kendi reseptörünü eklemek artık
  arayüzden yapılabiliyor: iki kimlik + zorunlu rol seçimi, ya da hazır
  `.json` yükleme. Doğrulama komut satırıyla AYNI doğrulama; yedi ayrı
  yanlış girdi koşu başlamadan, kendi gerekçesiyle reddedildi. Tanım
  kullanıcının kendi çalışma alanına yazılıyor, başkasının hedefini
  değiştirmiyor. Süre notu ölçümden geliyor, ölçüm yoksa "tahmin yok"
  diyor. Maddenin 5. alt sorusu ölçüldü: Colab defteri bu özelliği zaten
  sunuyormuş. 4. alt soru da ölçüldü ve yarısı eksik çıktı — kendi hedefi
  çapraz karşılaştırmada görünüyor ama yan etki hedefi olarak
  seçilemiyor; o parça **A49**'a taşındı.

- **23 Aralık (A44 ölçüldü):** Arat "BBB'nin 0,9125'i şişmiş mi" diye
  sordu, ölçüldü. **Sızıntı YOK** (0 test molekülü), sızıntısız ROC-AUC de
  0,9125; çelişkili grupların hiçbiri bölmeyi aşmıyor, çünkü iskelet bölmesi
  stereoizomerleri aynı kovada tutuyor. Bu şüphe A44'ten düşürüldü.
  Buna karşılık iki şey doğrulandı: kütüphanenin %83'ü BBB eğitim kimyasının
  dışında (ortanca yakınlık 0,224), ve eğitim verisinin %5,54'ü çelişkili
  etiketli — etkisi skoru şişirmek değil, **%97,09'luk bir tavan koymak**.
  Ayrıntı A44'te. Kendi P-gp/hERG modellerim de denetlendi: %0,7 ve %1,3,
  yani normal. Kayıt bu oturumda yazılamamıştı çünkü dosya ikinci oturumun
  commit edilmemiş değişikliklerini taşıyordu; `e7ee181` inince yazıldı.
- 23 Aralık (gece, ikinci oturum): **A45 ve A46 açıldı, A45 KAPANDI.**
  `notebooks/BASLA.ipynb`'nin kaybolmasının sebebi bulundu: silen bir insan
  ya da oturum değil, `tests/test_asama7.py`'nin kendisiydi — depodaki gerçek
  dosyayı `shutil.move` ile kenara taşıyıp geri koyuyordu, ve dosya yokken
  geri koymayan bir "koruma" vardı. İki oturum aynı anda tam paketi
  koşturunca dosya geri gelmedi. Dosya geri yüklendi, test artık gerçek ağaca
  dokunmuyor, koruma sıkılaştırıldı, iki yeni denetim (biri AST ile) eklendi.
  Kökü kirleten geçici dizin A46 olarak ayrı açıldı.
- 23 Aralık (gece): **EGFR'nin aşama 4'ü yeniden koştu.** 16 aday molekül
  ilk kez yerleştirildi (18,8 dakika, zaman aşımı 0). Sıralama 8 satırdan 21
  satıra çıktı; erlotinibden iyi bağlanan aday 2'den 5'e. Yeni en iyi Vina
  skoru CMNPD31530 (-9,13 kcal/mol), eski en iyiyi (-8,56) geçiyor. Beş
  hedefin sayfası da 96c0b09 sonrası oturmuş kodla yeniden üretilip
  yayınlandı. P-gp/hERG etiket kolonları sayfada var ama "HESAPLANMADI"
  diyor: aşama 2 bu koşumlarda eski kodla koşmuştu, etiketlerin dolması için
  aşama 2'nin yeniden koşması gerekiyor (Arat'a soruldu).
- **18 Aralık 2026:** Dosya kuruldu. A1 (Arat'ın sorusu: site neden Alzheimer
  ve Parkinson'a da bakıyor), A2 ve A3 (Arat'ın ADMET/Lipinski sorusu),
  A4 ve kural 5 aynı oturumda eklendi. A5–A17 DEVAM.md §2.5, §2.9, §3.1,
  §4'ten buraya toplandı.
- **18 Aralık 2026 (A2 adım 1-2):** Kod okundu; şu an gerçekten hangi
  filtrelerin hangi eşiklerle çalıştığı çıkarıldı ve Arat'a anlatıldı.
  Ardından **A2-T karar tablosu** eklendi: her aday kural gerçek kütüphanede
  (4268 molekül) tek tek ölçüldü. Kod DEĞİŞMEDİ; tablo Arat'ın onayını
  bekliyor.
- **18 Aralık 2026 (A2 uygulaması):** Karar tablosu Arat tarafından
  onaylandı ve uygulandı; `src/filtreler.py` eklendi. Eşik kaynakları
  doğrulanmaya çalışıldı: Ghose ve Muegge'nin sayıları ChemAxon belgesinden
  alındı (ikincil kaynak olduğu yazılı), SwissADME makalesi okundu ama
  sayısal sınır VERMİYOR, Egan'ın sınırı doğrulanamadığı için eklenmedi.
  Yeni açılan maddeler: A22 (P-gp), A23 (hERG), A24 (Veber sürüm farkı).
- **18 Aralık 2026 (A21):** Şüphe ölçülerek doğrulandı ve dürüst anlatım
  kısmı KAPATILDI (kusur 31). Arat önce bu kısmı istedi, çünkü yayındaki
  EGFR sayfası hiç ölçülmemiş adaylar için "tarama koştu ve sonucu temiz
  çıktı" diyordu. Gerçekten ölçme kısmı A20 ile birlikte açık kaldı.
- **18 Aralık 2026 (gece):** A2 genişletildi (tüm filtre aileleri, eler/etiketler
  karar tablosu, ölçüm şartı) ve A18 (tek deneyim ilkesi) eklendi; Arat ikisini
  "en önemli iki iş" olarak işaretledi. Kural 6 ve 7 eklendi. Henüz kod
  değişmedi, yalnızca kayıt.
- **18 Aralık 2026 (öğleden sonra):** Arat tarayıcıdaki "site güvenli değil"
  uyarısını sordu. Neden: Enforce HTTPS kapalıydı (A10). Arat ayarı açtı,
  A10 B bölümüne taşındı. Kod değişmedi.
- **18 Aralık 2026 (öğleden sonra, 2):** Arat hesaplamanın kendi bilgisayarında
  koşup normal kullanıcıların molekül göndermesini, Colab'ın isteğe bağlı
  kalmasını önerdi. Riskleriyle birlikte A32 olarak yazıldı (önce A29 yazılmıştı, başka oturum aynı numarayı almıştı; düzeltildi). Kod değişmedi.
- **22 Aralık 2026 (A43 deneyi kuruldu):** Arat "A43 deneyini yap" dedi.
  Yoklama betiği ve Colab defteri yazıldı, yerelde canlı sunucuya karşı
  doğrulandı (başarı yolu, hata yolu ve geri çekilme). Kurulurken bir ölçüm
  hatası bulunup düzeltildi (geri çekilme sahte sapma sinyali üretiyordu).
  A43'teki istek bütçesi hesabı doğrulandı; defterin varsayılan aralığı 30 sn.
  **Deneyin kendisi koşulmadı:** Arat'ın Google hesabını ve saatlerce süre
  istiyor.
- **22 Aralık 2026 (A43 karşılaştırma kolu):** Arat "evet, ekle" dedi. Ölçüm
  aleti ortak bir dosyaya (`a43_omur.py`) ayrıldı ki iki kol da aynı cetvelle
  ölçsün; Gradio kolu (`a43_gradio.py`) ve defteri yazıldı. Gradio kolu taklit
  süreçle iki yoldan sınandı (uzun yaşayan + çöken); gerçek `BASLAT.py` ile
  denenmedi, çünkü yerelde herkese açık tünel açardı. Ayırma sırasında
  defterin eksik indirdiği yakalandı ve düzeltildi. Sayılar hâlâ yok.
- **23 Aralık 2026 (A22/A23 siteye taşındı):** Arat "evet" dedi ve iki
  etiket rapora + siteye çıkarıldı. Aşama 2 ölçtüklerini özetine yazıyor,
  aşama 6 ve 7 oradan okuyor; hiçbir sayı sabit yazılmadı. Sitede artık
  kaynak (ChEMBL kimlikleri, UniProt, eğitim seti, ROC-AUC), eşiğin bir
  sözleşme olduğu ve **ekstrapolasyon bulgusu** yazıyor; model kapalıyken
  "bakılmadı" ile "uyarı yok" ayrı tutuluyor. 143 denetim.
  **Yeni eksik bulundu ve A44 olarak açıldı:** BBB modelinin kaynağı ve
  ölçülen başarısı sitede hiç yazmıyor, oysa BBB ELEME yapıyor.
  **NOT:** bu iş sırasında başka bir oturumun aynı klasörde çalıştığı ve
  `notebooks/BASLA.ipynb`'yi çalışma ağacından silmiş olduğu görüldü
  (04:10, `nb_satir_sonu/` deneyiyle birlikte). CLAUDE.md gereği o dosyaya
  DOKUNULMADI; yalnızca bu işin kendi dosyaları commit edildi.
- **22 Aralık 2026 (A22 ve A23 KAPANDI):** Arat "A22 ve A23'ü yap" dedi.
  `src/admet_modelleri.py` yazıldı; iki model ChEMBL verisiyle eğitildi ve
  ölçüldü (P-gp ROC-AUC 0,885 / 1 473 molekül; hERG 0,830 / 13 798 molekül).
  Çıktılar ETİKET; hiçbir molekül elenmiyor ve bunu koruyan 99 denetim
  yazıldı. Eğitimden sonra gerçek kütüphanede ölçüldü ve **modellerin bu
  kütüphane için neredeyse her molekülde ekstrapolasyon yaptığı** bulundu
  (eğitim içi en yakın komşu 0,75–0,84, kütüphanede 0,20; UYARI eşiğini
  geçen molekül YOK). Bu yüzden etikete ölçülmüş bir uygulanabilirlik notu
  eklendi: "uyarı yok" artık güvence olarak okunamıyor. 10 µM eşiğinin tek
  bir yetkili kaynağı olmadığı araştırıldı ve kartlara yazıldı. Sitede
  gösterim açık kaldı.
- **18 Aralık 2026 (akşam):** Arat arayüzün hâlâ operatör paneli gibi
  olduğunu gösterdi (ekran görüntüsü). A18 yeniden açıldı; yeni madde **A33**
  (tek ana sayfa, sade ama ayrıntılı arayüz, siteyle birleşme). Kod
  değişmedi, yalnızca kayıt.
- **18 Aralık 2026 (akşam, 2):** Arat A33'ün 2. maddesini netleştirdi:
  beş hedef için beş ayrı sayfa istemiyor; tek sayfa, hedefler seçimdir,
  çok hedefli sonuç tek sayfada. A33'e "DÜZELTME" maddesi eklendi.
- **18 Aralık 2026 (akşam, 3):** Arat siteyle arayüzün birleşmesini de
  istediğini söyledi (ben "sonra döneriz" demiştim, bu yanlıştı). Birleşme
  A33'ün parçası olarak yazıldı; kapalıyken davranış da eklendi.
- **18 Aralık 2026 (akşam, 4):** Arat kapalıyken davranışı belirledi:
  Colab kalsın, "kendi bilgisayarında çalıştır" olmasın, kullanıcı molekülünü
  yüklesin ve bilgisayar açılana kadar sırada beklesin. A33'e yazıldı;
  hep açık bir bekleme yeri gerektiği ve veri/gizlilik kuralı notu eklendi.
- **18 Aralık 2026 (akşam, 5):** Arat sırayı İPTAL etti (ek dert çıkarır):
  kapalıyken yalnızca Colab seçeneği + "sistem kapalı, başka zaman ya da
  açıldığında yükleyin" mesajı. Önceki sıra/bekleme yeri/takip kodu satırları
  geçersiz; A33 güncellendi.

- **18 Aralık 2026 (akşam, A34-A36):** Arat üç şey sordu/istedi: kodun
  çalınma riski (A34), dış araç/veri telif riski (A35), Colab seçeneğinin
  siteye benzer ayrı bir arayüze yönlendirmesi (A36). Üçü de yazıldı, kod
  DEĞİŞMEDİ. `KAYNAKLAR_VE_LISANSLAR.md` eklendi. Resmi sayfalardan
  doğrulananlar: Vina Apache 2.0, GNINA Apache 2.0 + GPL-2.0, B3DB CC0.
  **CMNPD'nin resmi sayfasında lisans/şart bulunamadı** (A35'te açık).
  "SeaMDock" projede yok, netleşmesi bekleniyor.
- **19 Aralık 2026 (A37):** Arat giriş bilgisinin kaldırılmasını istedi
  (Colab seçeneği herkes için). Kod değişti (`app/arayuz.py`,
  `ARAYUZ_BASLAT.py`, `app/Dockerfile`, `ARAYUZ.md`, `tests/test_giris.py`).
  Ölçülen: `test_giris.py` 86/86; tüm süitlerde 0 başarısızlık (ayrıntı
  tabloda değil; son süit ayrıca 83/83). **NOT:** Copilot'un kendi dosyasındaki
  "A34" numarası bu dosyadaki A34 (Kodun korunması) ile ÇAKIŞIYOR; Codespace'ten
  push edilince Copilot'unki A39 olarak yeniden numaralanacak (A38 artık Colab deneyimi).
- **20 Aralık 2026 (A38):** Arat Colab deneyimini sadeleştirmek istedi
  (kullanıcıların çoğu Colab kullanacak). Dosyalara bakılarak sorunlar
  çıkarıldı, öneriler Arat'ça kabul edildi, A38 olarak yazıldı. Kod
  DEĞİŞMEDİ; iş ayrı bir oturumda yapılacak.
  Aynı gün Arat 9. maddeyi ekletti: iş bitince indirme + yarım işi zip ile
  kaldığı aşamadan sürdürme (Drive'sız veri kaybına çare).
- **20 Aralık 2026 (A40):** Arat Kaggle'ı kullanıcı dostu bulmadı, Colab'da
  kalınacak. Colab içinde kesintiye dayanıklılık çözümleri A40 olarak yazıldı.
- **20 Aralık 2026 (A40 maddeleri 5-6 YAPILDI, 1 ölçüldü, A41 engelleri
  yazıldı):** Arat "A40 ve A41'i çöz" dedi. Kodla çözülebilen kısım
  yapıldı: süre tahmini artık `config`'teki sabitten değil **bu makinede
  ölçülen** değerden geliyor (yeni `src/hiz_kaydi.py`; aşama 4 ve 5 her
  koşuda kendi hızını yazıyor), arayüz "bu makinede ölçüldü / başka
  makinede ölçüldü / hiç ölçülmedi" hallerini ayırıyor ve ölçüm yoksa
  sayı UYDURMUYOR; dürüst Colab kullanım notu arayüze ve deftere eklendi.
  Bu, A38/10-11'i de kendiliğinden kapatıyor: Arat'ın tek bir Colab
  koşusu Colab'ın gerçek süresini yazacak. A40/1 ölçüldü (~26-32 MB ve
  ~16-21 saat hedef başına) ama **A35'e takılı**: CMNPD'den türeyen veri
  dağıtılamaz. **A40/8-c ve A41'in tamamı Arat'a bağlı** (Cloudflare
  hesabı) ya da A35'e bağlı; denenemeyen kod yazılmadı. Yol boyu bulunan
  kusur: Colab'ın "kaydet" düğmesi `BASLA.ipynb`'nin Drive varsayılanını
  True yapmış ve koşu çıktılarını deftere gömmüştü (commit `091053e`);
  ikisi de geri alındı. Yeni süit `tests/test_hiz_kaydi.py` (64 denetim).
- **21 Aralık 2026 (A41 BAŞLATILDI ve yerelde ölçüldü):** Arat "A41'i başlat,
  D1 ve R2 açık" dedi ve **R2 harcama uyarısı ayarını bulamadığını** söyledi.
  Devam kodu alıcısı yazıldı ve **yerel `wrangler dev --local` taklidinde
  gerçekten koşturuldu**: gerçek EGFR devam paketi (4,8 MB) yüklendi,
  indirildi, baytlar birebir aynı çıktı, yeni alanda açılıp 2-7
  aşamalarından devam edilebildiği doğrulandı. Yeni süit `tests/test_sunucu.py`
  (85 denetim canlı, 54 sunucusuz). **Cloudflare'a dağıtılmadı** — o adım
  Arat'ın `wrangler login`'ini istiyor (`sunucu/README.md`).
  Yol boyu bulunan iki kusur, ikisi de kendi kodumda: **kusur 39** —
  `tests/test_hiz_kaydi.py` sayacı "64 gecti, 0 kaldi" diye yazıyordu,
  koşucunun `RE_SAYAC` deseni bunu tanımıyor, yani 64 denetim **toplama hiç
  girmiyordu** (DEVAM.md §2.4'te 10 Aralık'ta yaşanmış ve yazılmış tuzağın
  aynısı). **Kusur 40** — `sunucu_istemci.parcala`'nın varsayılan parça
  boyutu fonksiyon tanımlanırken donuyordu, yani `PARCA_BOYUTU`'nu
  değiştirmek hiçbir şeyi değiştirmiyordu; kendi testim yakaladı.
  Ortam notu: **Node.js 26.15.1 ve npm 11.21.3 bu makinede zaten kurulu**,
  yalnızca PATH'te değil (`C:\Program Files\nodejs`).
  Aynı gün devam kodu **arayüze de bağlandı** (A41/10): Sonuçlar sekmesinde
  kod alma, kodla geri yükleme ve silme düğmeleri. Arayüz tarayıcıda
  gerçekten açılıp denendi. Süit 2326 denetime çıktı.
  Kusur sayılmayan bir gözlem: paket açarken bir kez `MemoryError` alındı,
  yalıtılmış denemede aynı zip sorunsuz okundu (arayüz + Worker + workerd
  aynı anda koşuyordu); okuma zaten parçalı yapıldığı için kodda
  düzeltilecek bir şey bulunamadı.
- **21 Aralık 2026 (A41/11, gizlilik metni):** Arat "yaz, ne yazarsan şimdiden
  onay veriyorum" dedi ve `wrangler login`'i hallettiğini söyledi. `GIZLILIK.md`
  yazıldı, arayüze ve `/v1/durum` ucuna bağlandı, metindeki sayıları kodla
  karşılaştıran denetim eklendi (yazıldığı gün 150 MB / 150 MiB tutarsızlığını
  yakaladı). **Kişisel e-posta yayınlanmadı** — depo herkese açık ve bu, Arat
  adına kalıcı bir gizlilik kararı olurdu; iletişim GitHub issue. Giriş
  `whoami` ile doğrulandı. **Dağıtım yapılmadı:** herkese açık adres +
  faturalanabilir R2 kovası oluşturduğu için ayrıca soruldu. Süit 2353 denetim.
- **21 Aralık 2026 (A41/12, DAĞITIM):** Arat "dağıt" dedi. Worker Cloudflare'a
  dağıtıldı, tablolar canlı D1'e kuruldu, süit **canlı sunucuya karşı** koştu:
  158 denetim, hepsi geçti; gerçek 4,8 MB'lık paket gerçek R2'ye gidip birebir
  aynı geri geldi. **Kusur 41** canlıda ortaya çıktı: Cloudflare Python'un
  varsayılan kimliğini bot sayıp 403 veriyordu — yerel taklitte görünmeyen,
  yalnızca gerçek dağıtımın gösterebileceği bir kusur; düzeltilmeseydi hiçbir
  Colab kullanıcısı bu özelliği kullanamazdı. Süitin canlı sunucuda çöp
  bırakması da düzeltildi. **Adres depoya yazılmadı** (workers.dev alt alan adı
  kişisel bilgi taşıyor); nereye yazılacağı Arat'ın kararı olarak açık.
- **21 Aralık 2026 (A41/13, adres gömüldü):** Arat alt alan adını panelden
  `onkosilico` yaptı. Adres `VARSAYILAN_SUNUCU` olarak gömüldü; özellik artık
  **her kullanıcıda açık geliyor** (ama hâlâ yalnızca düğmeye basınca gönderiyor).
  Kapatma yolu `ONKO_SUNUCU="kapali"` oldu; buna bağlı 5 denetim güncellendi.
  Gizlilik metnindeki "varsayılan olarak kapalıdır" cümlesi yanlış hale geldiği
  için düzeltildi ve geri dönmesini engelleyen denetim eklendi. Adreste kişisel
  bilgi olmadığı her koşumda denetleniyor. Süit 2371 denetim.
  Ayrıca **A42 açıldı:** o gün tam süit bir kez `1 kaldi` dedi, ardından beş
  koşum temiz geçti ve hangi süit olduğu belirlenemedi (günlükler üzerine
  yazılmıştı). Kararsız denetim kapatılmadı, açık iş olarak duruyor.
---
- 23 Aralık 2026 — **A56 AÇILDI (Arat'ın kararı):** ana yol = site + kullanıcının kendi Colab'ı (A43); gradio.live varsayılan olmayacak; Arat'ın bilgisayarında çalıştırma ikinci seçenek ve şimdilik kapalı. Uygulama kod oturumunda.
- 23 Aralık 2026 — **A57 AÇILDI (Arat'ın şikâyeti):** Gradio yolu kalkınca yeni `hesapla.html`'e taşınmayan özelliklerin envanteri çıkarıldı (dosya yükleme, hazır kütüphane, "Ne olacak?", sade izleme, 3B poz, çapraz hedef, grafikler, devam paketi/kodu, kendi hedefini ekleme ve fazlası). Uygulama kod oturumunda; her satır için önce Arat'a sorulacak.
- 24 Aralık 2026 — **A60 KAPANDI: `-X utf8` ile çağrılan test süiti artık çökmüyor.** Arat "yap" dedi. Dört alt süreç okumasına `errors="replace"` kondu (`hepsini_kostur.py`'nin zaten kullandığı kalıp). **`encoding` BİLEREK verilmedi:** vermek daha temiz görünürdü ama UTF-8 kipi olmayan normal çağrıda bugün doğru çözülen Türkçe harfleri bozardı — düzeltmenin işi çökmeyi kaldırmak, var olan davranışı değiştirmek değil. **ÖLÇÜLDÜ, iki çağrı biçimiyle:** `py -3 -I ...` 283 → **285 geçti**; `py -3 -I -X utf8 ...` **çöküyordu** → **285 geçti**. Geri dönüşü engelleyen denetim AST ile yazıldı (metin araması değil, kusur 16'nın dersi): `text=True` veren her `subprocess.run` `errors=` de vermeli; boş tarama sahte başarı olmasın diye çağrı sayısının en az 4 olduğu da doğrulanıyor. **Denetimin kusuru gerçekten yakaladığı ölçüldü:** aynı mantık git'teki düzeltilmemiş dosyaya uygulandığında dört çağrının dördünü de eksik buluyor (satır 80, 137, 365, 792). Tam paket: 31 süit, **3326 denetim**, 0 kaldı. Ayrıntı: `DEVAM.md` §2.57.
- 24 Aralık 2026 — **A59/2 İÇİN DENEY DEFTERİ YAZILDI (`notebooks/A59_ADRES_DENEYI.ipynb`), ve §2.54'ÜN AÇIK SORUSU CEVAPLANDI.** Defter A59'un "önce dene, varsayma" maddesini ölçüyor: Colab'daki bir hücre adres çubuğundaki `#` parçasını okuyabiliyor mu? Hiçbir şey kurmaz, hiçbir yere bağlanmaz, Drive'a dokunmaz, **gerçek anahtar kullanmaz** (`A59DENEME` uydurma işaret); tarayıcıya sekiz soru sorar (çerçevenin adresi, çerçevenin `#`'i, **üst sayfanın** `#`'i, en üst sayfanın `#`'i, üst sayfanın `?`'si, referrer, pencere adı, üst kökenler), her yolu ayrı dener ve hatayı **yutmaz** — `ERISILEMEDI` de bir ölçümdür. İşaret hangi satırda görünürse defter kendi hükmünü yazar. **Bir yol ölçümden ÖNCE reddedildi:** `?` (sorgu) parçası okunsa bile kullanılmayacak, çünkü o parça sunucuya **gider** ve A43'ün "anahtar sunucuya hiç gitmez" sözünü bozar. Olumlu çıksa bile gizlilik metnine "anahtar tarayıcı geçmişine yazılır" satırı eklenmeden uygulanmaz. **ÖLÇÜLMEDİ: deneyin kendisi** — defter Colab'da koşmadı, koşacak olan Arat. Depo genelindeki defter denetimleri geçiyor (test_asama7 283, test_hiz_kaydi 64, test_kismi_kayit 122, test_giris 86, satır sonu 10; hepsi 0 kaldı). **Yolda §2.54'ün açık sorusu çözüldü ve A60 açıldı:** `test_asama7.py`'nin doğrudan çağrılınca çökmesinin sebebi `-I` değil **`-X utf8`** imiş; üç koşum yan yana ölçüldü (`py -3` geçti 283, `py -3 -I` geçti 283, `-X utf8` olan iki biçim çöktü). UTF-8 kipinde `subprocess`'in `text=True` okuması katı davranıyor, `plip` alt süreci cp1254'te `0x97` yazıyor, çözme patlıyor ve `r.stdout` None kalınca `TypeError` geliyor. Önceki oturum Türkçe harfler bozulmasın diye `-X utf8` kullandığı için "fark bulunamadı" demişti. **Düzeltme YAPILMADI** (bir satır: `errors="replace"`, `hepsini_kostur.py`'nin kendi kalıbı) — bir testin çıktı okumasını gevşetmek gerçek bir bozulmayı gizleyebilir, karar Arat'ın. Ayrıntı: `DEVAM.md` §2.54 ve §2.56.
- 24 Aralık 2026 — **A59'un KOD TARAFI YAPILDI: (1)(3)(4)(5) bitti, (2) Arat'ta.** (1) Sayfadaki tek düğme (`Colab'ı aç — dizeyi kopyalar`) hem dizeyi panoya kopyalıyor hem işçi defterini açıyor; eski düğme `Yalnızca kopyala` adıyla yedek kaldı. Pano çağrısı ile sekme açma **aynı tıklamanın içinde, beklemeden** yapılıyor — `await`ten sonra tarayıcı o anı kullanıcı jesti saymaz ve sekmeyi engeller; sıra bozulursa düğme sessizce yarım çalışacağı için bunu koruyan denetim kondu. Sekme `window.open` ile değil sayfadaki `rel="noopener"` bağlantısı tıklanarak açılıyor (`window.open(..., "noopener")` başarıda da null dönebiliyor). (3) Yönlendirme paragraftan üç numaralı adıma indi (① aç ② ▶ ③ Ctrl+V); paragraftaki uyarılar silinmedi, altta duruyor. (4) **ÖLÇÜLDÜ:** eski kod on kurtarılabilir yapıştırmadan **dördünü** reddediyordu (adresin tamamı `...#KOD.ANAHTAR`, sondaki nokta, baştaki nokta, ikilenmiş nokta); kalan altısı (tırnak, satır sonu, boşluk, küçük harf, parantez) `base32_duzelt` sayesinde **zaten çalışıyordu** ve bunu düzeltme diye yazmak yanlış olurdu. Yeni `eslestirme_duzelt()` kural **TEK YERDE** (`src/is_sifre.py`): defter onu içe aktarıyor (kendi kopyasını yazmıyor), `docs/hesapla-sifre.js` aynısını uyguluyor ve **iki tarafın aynı 15 girdiye aynı kararı verdiği** ölçülüyor — sayfanın kabul ettiğini işçi reddederse kullanıcı çıkmaza girerdi. Anahtar hiçbir hata metnine girmiyor (ayrı denetim, iki tarafta). (5) Sayfadaki tıklama 2 → **1**; ▶, yapıştırma ve Enter aynı. **GERÇEK TARAYICIDA ÖLÇÜLDÜ:** düğmeye basıldı, bağlantı tıklandı, pano taklidiyle panoya yazılan değer dizenin kendisi çıktı; Claude'un tarayıcı bölmesi `clipboard-write` iznini **reddettiği** için yedek yol da gerçekten ölçüldü (ekranda "panoya yazmayı reddetti" göründü, defter yine açıldı). Telefon genişliğinde düzen bozulmuyor, konsolda yeni hata yok. **ÖLÇÜLMEDİ:** gerçek bir tarayıcıda panonun çalıştığı, ve yeni defterin gerçek bir Colab'da koşması. **Yolda iki yanlış cümle düzeltildi** (defterde): "bu yol henüz uçtan uca denenmedi" (24 Aralık'ta koştu) ve "oturum kapanırsa iş baştan koşar" (A57/5'ten sonra yanlış); **sitedeki ÖNİZLEME cümlesine dokunulmadı**, onu `src/kapak.py` üretiyor ve kalkması zaten Arat'ın kararı. **Kendi denetimimde kusur buldum:** `.ipynb` bir JSON dosyası olduğu için kod satırları kaçışlı duruyor, tırnaklı aradığım denetim haksız yere "KALDI" dedi; koşturunca bulundu. `test_is_kuyrugu.py` 268 → 303 (D7, 35 denetim); tam paket **31 süit, 3324 denetim, 0 kaldı**. DEVAM.md'deki "3261" sayısı eksikmiş (D5+D6'nın 28 denetimi yazılmamış), düzeltildi. Ayrıntı: `DEVAM.md` §2.56.
- 24 Aralık 2026 — **A55 KAPANDI: DAĞITILDI VE CANLI SUNUCUDA ÖLÇÜLDÜ.** Sürüm `e178f4ed`. Uçtan uca denendi: oturum açıldı, 322 baytlık parça **akıtma yoluyla** yüklendi, künye doğru boyutu gösterdi, geri okunan içerik **birebir aynı** çıktı, sonra silindi ve 404 döndü — canlı sunucuda kalıntı yok. Madde B bölümüne taşındı.
- 24 Aralık 2026 — **A55 ÖLÇÜLDÜ VE KOD DÜZELTİLDİ.** Maddenin istediği ölçüm yapıldı: istemci **8 MiB**'lık parçalar gönderiyor, sunucu tavanı 90 MiB — yani bellek kusuru gerçekti ama **kendi yolumuzdan tetiklenmiyordu**. `parca_yaz()` artık `content-length` varsa gövdeyi R2'ye **akıtıyor**; başlık **zorunlu kılınmadı**, çünkü bu uç canlı ve başlıksız bir istemciyi reddetmek olmayan bir sorun için çalışan bir yolu kırardı. Akıtma güvenli: sunucu gövdeyi özetlemiyor, özet istemciden geliyor. +5 denetim. **KALAN: `npx wrangler deploy`.**
- 24 Aralık 2026 — **A42 KAPANDI: kararsız denetim bir OLGUYA bağlandı.** `test_docking_sinir.py`'deki `sure2 < sure1` duvar saatine bakıyordu ve tam paket koşarken makine yüklü olduğu için iki kez sebepsiz düşmüştü. Yerine `ikinci kosu daha AZ is yapti (vina cagrisi dustu)` kondu — önbelleğin işi süre kısaltmak değil iş atlamak. Süit: 29/0. Madde B bölümüne taşındı.
- 24 Aralık 2026 — **A8 KAPANDI: 'ikili bulunamadi' hatası artık doğru yeri gösteriyor.** Mesaj **bakılan yerleri** sayıyor (PATH dahil), etkin sanal ortamı yazıyor ve tek sebep dayatmıyor: kurulum hiç koşmadı / koştu ama sanal ortam etkin değil — ikisini de gösteriyor, hangisi olduğunu **uydurmuyor**. +7 denetim. Madde B bölümüne taşındı.
- 24 Aralık 2026 — **A46 ZATEN KAPALIYMIŞ.** Düz oturumun "açık küçük işler" listesinde geçiyordu; denetledim, gövdesi 23 Aralık'ta kapanmış ve madde **zaten B bölümünde**. Yapılacak bir şey yoktu.
- 24 Aralık 2026 — **KUSUR 46: SONUÇ EKRANININ ÜÇ EKSİĞİ KAPATILDI.** (a) **Gerçek kusur:** `.smi` okuyucusu `source_name`'i hep boş bırakıyordu (`src/common.py`), iş kuyruğu tam bu yolu kullandığı için kullanıcı molekülüne verdiği adı sonuçta **hiç göremiyordu**; artık `.smi`'nin ikinci alanı ada da yazılıyor, alan yoksa ad **uydurulmuyor**. (b) Kapıda elenen dört molekül bomboş satır gibi duruyordu çünkü sebebi taşıyan `durum` sütunu `ligand_id`'den yedi sütun uzaktaydı (kusur 35'in ailesi, üçüncü kez); sebep kimliğin yanına alındı, satır soluk işaretlendi, **silinmedi**. (c) Sıralamadaki atlama pozitif kontrole ait; tablonun altına okuma notu eklendi, **sorun yoksa not çıkmıyor**. Regresyon: `test_girdi_okuma.py` +3, `test_is_kuyrugu.py` D7 +17. Ayrıntı: `DUZELTMELER.md` KUSUR 46, `DEVAM.md` §2.57.
- 24 Aralık 2026 — **ÖNİZLEME UYARILARI KALDIRILMADI, DOĞRULANDI.** Araç uçtan uca bir kez koştuğu için "hiç denenmedi" yanlıştı; "hazır" demek de yanlış olurdu. Üç yerde (`src/kapak.py`, `docs/index.html`, `docs/hesapla.html`) metin artık hem ölçüleni (24 Aralık, 32 dakika) hem sınırı (**10 molekül, hızlı kip, GNINA kapalı**) hem de hâlâ denenmeyeni (yüzlerce molekül, GNINA açık, yarıda kesilip devam etme) söylüyor. Eski metni arayan üç denetim silinmedi, gerçeğe göre yeniden yazıldı. Ayrıntı: `DEVAM.md` §2.58.
- 24 Aralık 2026 — **BAŞLIĞI ESKİ KALAN MADDELER DENETLENDİ: HİÇBİRİ KAPATILMADI, çünkü gövdeleri hâlâ açık.** Düz oturumun listesi (A18, A19, A20, A22, A23, A24, A32, A33, A36, A38, A40, A41, A43) tek tek gövdesiyle karşılaştırıldı. **Bulgu: başlıklar eski değil, işler gerçekten bitmemiş.** A24 Veber 2002 makalesinin okunmasını bekliyor; A36'nın dayandığı Gradio yolu hâlâ duruyor (`ARAYUZ_BASLAT.py` yerinde, `src/` içinde üç dosyada geçiyor), yani geçersiz sayılamaz; A41'in on iki, A33'ün dokuz, A38'in altı açık alt maddesi var; A40 zaten açık (kesip-devam denenmedi). **A43 en yakın olanıydı ama o da kapanmadı:** gövdesinde "KARAR BEKLİYOR (kod oturumu vermedi): sayfa 1000 moleküle izin veriyor…" satırı duruyor, karar Arat'ın. **Tek düzeltme A43'te yapıldı:** "Taslak tasarım (HİÇBİRİ denenmedi)" satırı artık yanlıştı (bugün uçtan uca koştu), gerçeğe uyduruldu. Toptan kapatma YAPILMADI; bir maddeyi gövdesi bitmeden kapatmak, bitmemiş işi görünmez kılar.
- 24 Aralık 2026 — **KUSUR 45: SUNUCU WEB SAYFASI DÖNDÜRÜNCE EKRANA HTML DÖKÜLÜYORDU.** A40'ın kesip-devam denemesinin ilk koşumunda aşama 1 düştü; Arat'ın ekranındaki son satırlar Google Analytics betikleri ve `</html>` idi. Sebep: ChEMBL'in sunucusu (EBI) veri yerine kendi web sayfasını döndürdü, `chembl_webresource_client` de sunucunun gövdesini **olduğu gibi** istisnaya koyuyor (kütüphane kaynağından ölçüldü: `http_errors.py:113`, `new_client.py:27`). Ölçülen gövde **122 843 karakter**. Sayfanın EBI'den geldiği **ölçüldü**: `G-DGQJ9J085B` Analytics kimliği EBI'nin ana sayfasında birebir var, bizim sitemizde/CMNPD'de/ChEMBL veri ucunda yok. ChEMBL'in sonradan düzeldiği de ölçüldü (üç sorgu, HTTP 200, 1,49 MB JSON) — geçici aksaklıktı. **Düzeltme:** sayfa atılmıyor, **kısaltılıyor ve adı konuyor** → 379 karakter, tek satır, sade Türkçe, suçu kullanıcıya atmıyor; `from None` ile fırlatılıyor ki zincir aynı HTML'i tekrar basmasın. Yeni süit `tests/test_chembl_hatasi.py` (**20 denetim**, çağrı yeri **AST ile** denetleniyor); düzeltmeden önceki dosyada dördü birden kalıyor. **İKİNCİ KUSUR, BENİM:** sunucuyu dinleyen izleme betiğimde arama kalıbı boşluksuzdu, künyeyi hiç okuyamıyordu; devam paketi düşseydi fark etmeyecektim ve denemeyi sessizce kaçıracaktık. **A40 HÂLÂ AÇIK:** kesip-devam denemesi yapılamadı, yeni iş gerekiyor (bu iş `hata`, `ara=0`). Ayrıntı: `DUZELTMELER.md` KUSUR 45, `DEVAM.md` §2.56.
- 24 Aralık 2026 — **SONUÇ EKRANINDAKİ ÜÇ ŞÜPHE ÖLÇÜLDÜ; İKİSİ DOĞRU DAVRANIŞ ÇIKTI.** (a) Sıralamada 2'nin olmaması: 2 numara **pozitif kontrol**; ligand defteri 10 molekül sayıyor, altısı `tamam` ve sıraları 1,3,4,5,6,7 — eksik olan tek numara adaylarda değil. Kod doğruluyor (`06_consensus_ranking.py:159` kontrolü sıralamaya koyuyor ama aday hesabından çıkarıyor; künye referansı yazıyor). Anlamı: altı adaydan yalnızca biri referanstan iyi. (b) Dört molekülün boş olması: ligand defterinde `durum: elemeden_gecmedi`, `durdugu_asama: AŞAMA 2`, *"ADMET/BBB kuralını g…"* — EGFR'nin BBB kapısından geçemediler, hiç yerleştirilmediler. **Proje sözü tutuluyor**, hiçbir ligand sessizce düşmemiş. Üstelik bilgi aday tablosunda DA var: en sağdaki `durum` sütununda. Yani sorun veri değil **yerleşim** — `durum`, `ligand_id`'den yedi sütun uzakta, yatay kaydırmadan görünmüyor ve satırlar bomboş okunuyor (ben de ilk bakışta öyle okudum). (c) `source_name` her satırda boş: **hâlâ açık, ölçülmedi.** **ARAT'A KARAR:** elenme sebebi solda gösterilsin mi, sıra atlamasına "2 = referans" notu düşülsün mü, boş `source_name` sütunu gizlensin mi, ÖNİZLEME uyarıları kalksın mı. Ayrıntı: `DEVAM.md` §2.55.
- 24 Aralık 2026 — **UÇTAN UCA KOŞTU: ARAÇ İLK KEZ BAŞTAN SONA ÇALIŞTI.** Kusur 44 düzeltildikten sonra ikinci deneme (Colab çalışma zamanı silinerek): EGFR, 10 molekül, hızlı kip, GNINA kapalı → **32 dakikada `durum: bitti`**. Sunucudan ölçüldü: devam paketi 0 → 646 KB (14:21, yani **aşama 0 geçti ve aşama 1 bitti** — Kusur 44'nin düzeltmesi gerçek koşumda çalışıyor, daha önce yalnızca AST ile denetlenmişti) → 1,52 → 1,93 → 2,31 → **3,22 MB**; sonuç paketi **1,38 MB** geri geldi. **A57/5'in devam paketi ilk kez GERÇEK koşumda bırakıldı** (önce yalnızca yapay işle, 64 baytlık sahte paketle ölçülmüştü) ve boyut kestirilen 3,4–3,8 MB aralığıyla tutuyor. **Sonuç ekranı gerçek bir işçinin paketini çizdi** — A57/4 bugüne kadar yalnızca elle kurulmuş paketle denenmişti; işçinin dürüstlük uyarıları ve yatay kaydırma da yerinde. **A40'ın uçtan uca denemesi YAPILDI ama A40 KAPANMADI:** yarıda kesip devam etme denenmedi, devam paketi bırakıldı ama hiç KULLANILMADI. **ÜÇ AÇIK GÖZLEM (ölçülmedi, paket şifreli):** sıralamada 2 yok (muhtemelen pozitif kontrol, `06_consensus_ranking.py:159`), dört molekülün hiçbir değeri yok ve sebebi yazmıyor (muhtemelen BBB kapısı; bilgi tam rapordaki ligand defterinde var ama önizlemede yok — kusur 35'in ailesi), `source_name` her satırda boş. **ARAT'A KARAR:** ÖNİZLEME uyarıları kalksın mı. Ayrıntı: `DEVAM.md` §2.55.
- 24 Aralık 2026 — **KUSUR 44'NİN KARDEŞLERİ ARANDI, bulunmadı; denetim kalıcı oldu.** Kalıp şu: işçi bir aşama betiğini çağırıyor, betik komut satırından çağrıldığını varsayıyor ve sıfırdan farklı kodla çıkıyor. İki kardeşi de yalnızca gerçek koşumda görünür (yerel testler aşama betiklerini taklit ediyor): betik adının değişmesi ve tanınmayan bayrak (argparse çıkış kodu 2). **ÖLÇÜLDÜ:** bütün aşama betikleri diskte var, `run_all.py` her aşamaya aynı betiği veriyor, işçinin verdiği on bayrağın hepsini hedef betikler tanıyor, aşama 1-7'de hiç açık `sys.exit` yok. `test_is_kuyrugu.py` 259 → 268 (D6, 9 denetim). Yolda kendi denetimimde kusur buldum: dal başına bayrak toplarken `ast.walk` `elif` zincirinin tamamına giriyordu, aşama 3'ün bayrakları aşama 1'in dalında görünüyordu; koşturunca bulundu. Ayrıntı: `DEVAM.md` §2.54.
- 24 Aralık 2026 — **İLK GERÇEK UÇTAN UCA DENEME YAPILDI; AŞAMA 0'DA DURDU (Kusur 44 bulundu ve düzeltildi).** Arat siteden gerçek bir iş bıraktı (EGFR, 10 moleküllük hazır deneme kümesi, hızlı kip, GNINA kapalı) ve işçi defterini kendi Colab'ında koşturdu. **Taşıma zinciri baştan sona İLK KEZ çalıştı**, sunucudan ölçüldü: sayfa molekülleri şifreleyip yükledi (`girdi_boyut: 1241`), sunucu kabul etti, Colab'daki işçi işi buldu, kimliğini doğrulattı, içeriği kendi Colab'ında çözdü, koştu ve hatasını şifreleyip geri bildirdi (`ozet_boyut: 960`). **Kusur 44:** iş aşama 0'da düştü — `00_setup.py cikis kodu 1`, `Bilesik kutuphanesi dosyasi bulunamadi`. Sebep: işçi molekülleri aşama 0'DAN SONRA yazıyor (RDKit'i o aşama kuruyor, SMILES'lar ancak ondan sonra gerçekten okunabiliyor) ve `00_setup.py`'de bu ayrımı yapan `--girdi-gerekli` bayrağı zaten vardı; erken denetim ona bakıyordu ama `ready` ile eksiklik raporu **bakmıyordu**, dosya da `sys.exit(0 if ready else 1)` ile bitiyordu. Yani bayrağın kendi yardım metninin "engellenmez" dediği çağıran düşüyordu. **İkinci kurban komut satırıydı:** kodun ekrana yazdığı `python src/00_setup.py --install-deps` komutu da kütüphanesiz koşulunca 1 dönüyordu. **Düzeltme: İKİ AYRI SORU.** Kusur, olguyla kararın tek değişkende birleştirilmesiydi. `ready` = "aşama 1 ŞU AN koşabilir mi" (OLGU; kütüphane bu hesaba girmeye **devam ediyor**, A30 değişmedi). Çıkış kodu = "BU ÇAĞRI düşmeli mi" (KARAR): `kutuphane_bloklar = (not girdi_var) and args.girdi_gerekli`, `ortam_tamam = not zorunlu and vina`, `bu_cagri_gecti = ortam_tamam and not kutuphane_bloklar`, `sys.exit(0 if bu_cagri_gecti else 1)`. Ortak koşul tek yerde (A48). Dürüstlük korundu: özet `girdi_kutuphanesi_var` ham olgusunu hâlâ yazıyor; ekran artık yanlış yere "KURULUM EKSİK" demiyor. **İLK DÜZELTMEM FAZLASINI YAPMIŞTI ve onu VAR OLAN bir denetim yakaladı:** `ready`'yi de değiştirmiştim, tam paket `test_asama7.py`'deki A30 denetimiyle ("girdi dosyasi artik 'ready' hesabina giriyor") düşürdü. O denetim bir metin araması — kusur 16'nın yasakladığı biçim — ama haklıydı; denetimi gevşetmek yerine düzeltmeyi daralttım. **ÖLÇÜLDÜ:** `test_is_kuyrugu.py` 240 → 259 (D5 bölümü, 19 denetim); denetimlerin kusuru gerçekten yakaladığı ayrıca ölçüldü (eski dosyada altıdan beşi kalıyor; geçen tek denetim A30'un olgusu, çünkü A30 kusurlu değildi). Denetimler AST ile yazıldı, metin aramasıyla değil (kusur 16'nın dersi), çünkü aşama 0 bu bilgisayarda hiç koşmuyor (Windows'ta Vina yok, çıkış kodu 2 — ölçüldü) ve WSL'de de koşmuyor (`common.py` numpy'ı en başta içe aktarıyor, orada yok — ölçüldü). Denetimlerin kusuru gerçekten yakaladığı ayrıca ölçüldü: düzeltmeden önceki dosyada dördü kalıyor. **ÖLÇÜLMEDİ:** düzeltmenin gerçek koşumda işe yaradığı — ikinci bir Colab koşumu gerekiyor; aşama 1-7 hâlâ uçtan uca hiç koşmadı, bu deneme aşama 0'ı geçemediği için onlar hakkında hiçbir şey öğrenilmedi. Ayrıntı: `DEVAM.md` §2.54.
- 24 Aralık 2026 — **SUNUCU DAĞITILDI: devam paketi artık canlıda çalışıyor (A57/5, A40/8-c'nin son adımı).** Şema 003 canlı D1'e uygulandı ve Worker dağıtıldı (sürüm `655db08e-6718-4f21-b365-24cccef96421`, öncesi `54abe2e6`). **İki tuzak çıktı:** (a) komutlar `sunucu/` klasöründe koşar — depo kökünde `npm run sema003-canli` "package.json yok" diye düşüyor ve ardından `npx wrangler deploy` kökte yapılandırma bulamadığı için **alakasız yeni bir Worker kurmayı** öneriyor (`denizel-tarama`, Static, `docs`); onaylansaydı canlı adrese boş bir sayfa geçerdi; (b) `npx` bu bilgisayarın PowerShell'inde engelli ("running scripts is disabled"), dağıtım Git Bash'ten yapıldı. Şema komutunun onay sorusu `-y` ile atlandı ama bayrak `package.json`'a **eklenmedi**: canlı veritabanına yazan bir komutun onay sorması bilerek duruyor, kaldırmak Arat'ın kararı. **CANLI SUNUCUDA ÖLÇÜLDÜ, okumakla yetinilmedi** (şema yarıda kesilen bir onay sırasında koştuğu için `PRAGMA` yeterli sayılmadı): var olmayan bir iş kodunda `GET /v1/is/KOD/ara` "Bu iş kodu bulunamadı" diyor (uç **var**), olmayan bir uç ise "Böyle bir uç yok" diyor (ayrım gerçekten ölçülebiliyor; eski kod ikincisini verirdi). Uçtan uca: iş açıldı (`tavanlar.ara: 20000000`), 64 baytlık paket yazıldı (200), künye `ara_boyut: 64` döndü — **yeni D1 sütunu gerçekten yazılıyor** —, paket birebir aynı baytlarla geri indi, sayfanın yazma belirteciyle okunmak istenince **403** geldi (paketi yalnızca işçi okur), iş silindi, ardından 404. Canlı sunucuda kalıntı bırakılmadı. **HÂLÂ ÖLÇÜLMEDİ:** gerçek Colab'da oturumu bilerek kapatıp devam etme — A40 bu yüzden açık.
- 24 Aralık 2026 — **A57'nin (6)'sı yapıldı: sayfadan kendi hedefini ekleme (A27'nin sayfa karşılığı); A57 KAPANDI.** Sayfaya "Listede olmayan bir reseptör ekle" formu geldi: ad, ChEMBL, PDB, gen, tam ad, "beyinle ilgili" kutusu (kapıyı o seçiyor), rol + kaynağı, ve "Daha fazla" içinde ko-kristal ligand kodu, zincir, referans ilaç. **Sınır delinmedi:** işe hâlâ kod değil veri geliyor — giden şey yalnızca kimlik ve metin, doğrulamayı işçi `hedefler.formdan()` ile yapıyor (komut satırının kullandığı AYNI doğrulama), tanım dosyasını **işçi kendi** klasörüne yazıyor, indirme adresini projenin kendi sabit kalıbı kuruyor. **ÖLÇÜLDÜ:** `hedef` alanına konan `/etc/passwd`, `../../hedefim.json`, `CHEMBL279/4ASD` ve `ozel_hedef` ile birlikte gönderilen `../../kotu` dahil hepsi reddedildi; `CHEMBL; rm -rf /` ve `http://kotu/x` da öyle; tanınmayan alan sessizce atılmıyor, yazılıyor. **Kendi kodumda kusur bulup düzelttim:** kısa addan üretilen klasör adı `"Çöğüşİı"` için `cogusi-i` çıkıyordu — JavaScript'te `"İ".toLowerCase()` iki kod noktası (i + birleşen nokta) veriyor, nokta tireye dönüyordu; artık i'ler küçültmeden önce çevriliyor. **Dürüstlük:** katalogdaki protokoller redocking ile doğrulanmıştır, kullanıcının eklediğininki DEĞİL — bu formda, seçici etiketinde, uyarı kartında ve `ozet.uyarilar`'da yazılı, aşama 4 denetimi geçemezse koşum durur; kaynaksız rol ve SMILES'siz referans kimliği reddediliyor; katalog anahtarıyla çakışan ad üstüne yazmıyor. Gizlilik bölümüne yeni madde: kimlikler şifreli ama **senin işçin** ChEMBL ve RCSB'ye onlarla gidiyor. Hedef tanımını **.json dosyasından yükleme GELMEYECEK** (bilerek: işçinin dışarıdan dosya açması kuralı delerdi; aynı alanlar formda var). Yeni dosya `docs/hesapla-hedef.js` — `hesapla.js` Node'da import edilemediği için doğrulama ayrı, saf bir modüle alındı ve **gerçekten koşturuluyor** (`sunucu/test/ozel_hedef.test.mjs`, 58 denetim); `test_is_kuyrugu.py` 210 → 240; tam paket **31 süit, 3261 denetim, 0 kaldı**. **UÇTAN UCA ÖLÇÜLDÜ:** gerçek tarayıcıda form dolduruldu → iş bırakıldı → yerel Worker'a gitti → Python'da çözüldü → işçi doğrulamasını geçti → işçi tanımı kendi kökünde yazdı → `hedefler.coz` o dosyadan okudu → PDB adresi projenin kalıbından kuruldu. **ÖLÇÜLMEDİ:** kendi eklenen bir hedefte gerçek tarama (ChEMBL/PDB indirme, redocking denetimi); gerçek Colab koşumu gerekiyor, A40'ın uçtan uca denemesi hâlâ açık.
- 24 Aralık 2026 — **A57'nin (5)'i yapıldı: devam paketi / devam kodu (A40 madde 8-c de kapandı).** Ücretsiz Colab oturumu kapanırsa iş artık baştan koşmuyor: işçi her aşamadan sonra sunucuya **şifreli** bir devam paketi bırakıyor, aynı eşleştirme dizesiyle açılan yeni bir Colab onu indirip **kaldığı aşamadan** sürüyor. **Ayrı bir devam kodu üretilmedi**, bilerek: bu yolda o kod zaten elde — eşleştirme dizesinin kendisi; ikincisi kullanıcıya ezberlenecek ikinci bir sır olurdu. **Ölçüm tasarımı değiştirdi:** paket 9–11 MB çıkıyordu; `docking/`'in %94'ünün `plip/` (19 MB) ve `complexes/` (10 MB) olduğu, ikisini de aşama 5'in `docking_poses_best.sdf`'ten yeniden ürettiği görüldü. Çıkarılınca **3,4–3,8 MB**. Pahalı olan yerleştirmenin çıktısı (~1 MB) ve yarım kalan aşamanın kısmi kayıtları pakette; `interim/` bilerek tam tutuldu (eksik bir ara dosya devamı SESSİZCE kırardı, kazanç riske değmez). Yeni: `sunucu/semalar/003_devam.sql`, `ara` blob'u (20 MB tavan, **sayfa okuyamaz** — en az yetki), `devam_paketi.py`'de `"kosum"` kapsamı, işçide `devam_paketi_yaz`/`_al`. Hangi aşamadan sürüleceği **diske bakılarak** bulunuyor, paketin iddiasına göre değil. **Yolda iki kusur düzeltildi:** (a) bir işin toplam boyutu üç ayrı yerde elle toplanıyordu, dördüncü blob eklenirken biri unutulsa tavan sessizce yanlış sayardı — artık BLOB tablosundan türüyor (A48); (b) test ortamı şema listesini elle tutuyordu, 003 eklenince güncellenmesi unutulsa testler eksik şemaya karşı koşup "geçti" derdi — artık klasörden okunuyor. **ÖLÇÜLDÜ, gerçek Worker koduna karşı gerçek HTTP üzerinden:** ağaç kuruldu → paket bırakıldı → sunucudaki baytların düz zip OLMADIĞI görüldü → ağaç silindi → yeni işçi indirip açtı → dosyalar geri geldi → doğru aşama bulundu; ağır klasörler girmedi, başka hedefin paketi reddedildi ve sebebi yazıldı. `test_is_kuyrugu.py` 183 → 210, Worker süiti 93 → 103, tam paket **31 süit, 3231 denetim, 0 kaldı**. **ÖLÇÜLMEDİ:** gerçek Colab'da oturumu bilerek kapatıp devam etme — A40'ın kendi kuralı bunu şart koştuğu için **A40 kapanmadı**. **ARAT'TA:** `npm run sema003-canli` + `npx wrangler deploy`; dağıtım yapılmadan işçi `ara` ucunu bulamaz ve devam özelliği sessizce çalışmaz (tarama yine koşar, yalnızca kapanınca baştan başlar).
- 24 Aralık 2026 — **A57'nin (4)'ü yapıldı: sonuç ekranı.** Sayfa artık sonuç paketini açıp tam raporu gösteriyor: künye tablosu (ön eleme kapısı ve *neden o kapı*, redocking, referans ilaç, konsensüs bileşenleri, GNINA atlandıysa sebebi, BBB model künyesi — kaynak, eğitim seti, bölme, ROC-AUC, eşik), 39 sütunlu aday tablosu (★ referanstan iyi, ⚠ yan hedef uyarısı; üç süzgeç), paketteki bütün grafikler, `results/*.csv` için tablo seçici. **En önemli karar:** pakette hazır duran `site/index.html` BİR ÇERÇEVEYE KONMADI — o HTML sunucudan geliyor ve eşleştirme dizesini ele geçiren biri onu değiştirebilirdi; betiksiz göstermek de işe yaramıyordu, çünkü o sayfanın tablosunu JavaScript çiziyor ve tablo boş çıkardı (kusur 35'in tekrarı olurdu). Bunun yerine sayfa raporu `site/veri.json`'dan **kendi koduyla** çiziyor: A43'ün "işe kod değil veri gider" ilkesinin ters yönü. Yeni dosya `docs/hesapla-sonuc.js` (saf: ağ yok, anahtar yok, DOM yok); `hesapla-dosya.js`'deki ZIP okuyucu ikiye bölünüp paylaşıldı, ikinci bir kopya yazılmadı (A48). CSP'ye `img-src blob:` eklendi. **ÖLÇÜLDÜ, gerçek tarayıcıda, gerçek EGFR çıktılarından kurulmuş 766 KB'lık bir paketle:** 14 satır künye, 21×40 tablo, süzgeç 21→5, arama 20/1/11, 10 grafiğin hepsi yüklendi, tırnaklı SMILES bozulmadan okundu, blob resim geçti — dış adres ve `data:` engellendi, konsolda yeni hata yok. **Bakarak iki kusur bulundu ve düzeltildi:** 40 sütunlu tablo sayfaya sıkışıp başlıkları harf harf alt alta diziyordu (hiçbir şey çökmüyordu, yalnızca bakınca görülüyordu) ve süzgeç ayraçları kendi satırlarına düşüyordu. **ÖLÇÜLMEDİ:** gerçek Colab'da koşan gerçek bir işçinin paketi — uçtan uca deneme hâlâ yapılmadı, ÖNİZLEME uyarıları duruyor. **(4)'ten kalan:** 3B poz görüntüleyici; pozlar sonuç paketine hiç girmiyor (`PAKET_KLASORLERI`'nde `docking/` yok), yani önce işçi değişmeli — **Arat'a soru**. `test_is_kuyrugu.py` 147 → 183 denetim; yeni Node denemesi `sunucu/test/sonuc_paketi.test.mjs` (19 denetim).
- 24 Aralık 2026 — **A58 KAPANDI:** Arat dağıtımı yaptı (şema 002 + `wrangler deploy`, sürüm `54abe2e6`); `/v1/durum` artık `is_kuyrugu` döndürüyor (`sifreli: true`). Kusur 41 **varsayım değilmiş, ölçüldü:** aynı uca kimliksiz istek **403**, `OnkoSilico/1` ile **200**. İşçinin kendi kodu gerçek sunucuya karşı koştu (olmayan iş kodu; sunucuda hiçbir şey oluşmadı, R2'ye tek bayt yazılmadı) ve **404 "Bu iş kodu bulunamadı"** aldı — yani istek Cloudflare'ı geçti. Düzeltme olmasaydı işçi Colab'da ilk istekte 403 alıp işi hiç bulamayacaktı. **Uçtan uca deneme hâlâ YAPILMADI** (tarayıcıdan iş bırak → Colab'da koş → sonuç dönsün); ÖNİZLEME uyarıları kalıyor.
- 24 Aralık 2026 — **A58'in KOD TARAFI YAPILDI:** işçinin (`src/is_isci.py`) her isteğine kimlik başlığı kondu; değer eski istemciden (`sunucu_istemci.ISTEMCI_KIMLIGI`) okunuyor, ikinci bir kopya yazılmadı. `tests/test_is_kuyrugu.py`'ye 5 denetim: `urlopen` değiştirilip isteğin kendisi yakalanıyor (metin araması değil), süit 142 → 147. `sunucu/package.json`'a `sema002` / `sema002-canli` betikleri eklendi. **403'ün gerçekten gittiği ÖLÇÜLMEDİ:** yerel taklitte Cloudflare'ın bot denetimi yok, bunu yalnızca gerçek dağıtım gösterir. **1. madde (şema 002 + deploy) hâlâ Arat'ta.**
- 24 Aralık 2026 — **A58 AÇILDI:** site neden çalışmıyor? Canlıda ölçüldü: sayfa yayında ama Worker eski sürüm (`/v1/durum`'da `is_kuyrugu` yok). Engel 1: Arat'ın `wrangler` ile şema 002 + `deploy` yapması. Engel 2 (büyük olasılık, ölçülmedi): işçi `is_isci.py` User-Agent koymuyor (Kusur 41: Cloudflare 403).
- 24 Aralık 2026 — **A59 AÇILDI (Arat'ın kararı):** Colab'da kalınacak; hesap bağlama, Drive izni, klasör açma YOK. Sürtünme azaltılacak: "Colab'ı aç" düğmesi dizeyi kopyalasın; dizeyi bağlantıyla geçirmek önce denensin.
- 24 Aralık 2026 — **A59/2 ÖLÇÜLDÜ, SONUÇ: OKUNAMIYOR (Arat'ın gerçek Colab'ında).** Üst sayfanın `#` ve `?` parçaları ve en üst sayfanın `#`'i `SecurityError` verdi; çerçeve ayrı kökende (`googleusercontent.com`) koşuyor; referrer yalnızca `https://colab.research.google.com/` (adres yok); pencere adı boş. Ayrıca Colab adres çubuğundaki `#...` parçasını kendisi `#scrollTo=...` ile değiştiriyor. Yani dizeyi adresle geçirmek MÜMKÜN DEĞİL; yapıştırma, hesap/Drive kullanmadan kaldırılamıyor (Arat bu yolları yasakladı). A59 en iyi hâlinde kapandı: tek tıkla kopyala+aç, ▶, Ctrl+V.
- 24 Aralık 2026 — **A61 AÇILDI (Arat'ın isteği):** site arayüzünü genel geliştirme — sekmeler, "Nasıl çalışıyor", molekül 2B çizimleri, 3B poz görüntüleyici. Sıra: sekmeler → çizimler → 3B. Uygulama kod oturumunda.
- 24 Aralık 2026 — **A61/2 KARARI (Arat):** 2B molekül çizimi işçide hazırlanıp pakete SVG olarak konacak; tarayıcıya kimya kütüphanesi inmeyecek.

## A2-T. FİLTRE KARAR TABLOSU (18 Aralık 2026, A2 adım 2)

**Bu tablo ne:** A2'nin istediği karar tablosu. Her filtre için: ne işe yarar,
eşiği nereden geliyor, denizel doğal ürünlerde güvenilir mi, **elemeli mi yoksa
yalnızca etiketlemeli mi**, hesabı RDKit ile mi yapılır yoksa ayrı bir model mi
gerekir. **Arat onaylamadan hiçbiri koda girmez.**

### Önce ölçüm — tahmin değil

Gerçek kütüphane (`input/CMNPD-birlesik-4269.sdf`, 4268 okunabilir molekül)
üzerinde her aday kural **tek tek koşturuldu** (18 Aralık 2026, RDKit 2026.09.3).
Her satır, o kuralı TEK BAŞINA uygulasak kaç molekülün geçeceğini gösterir:

| kural | geçen | oran |
|---|---:|---:|
| Lipinski (≤1 ihlal) | 3409 | %79.9 |
| Veber | 3153 | %73.9 |
| **MEVCUT BBB kural kapısı** | **2701** | **%63.3** |
| Egan | 2882 | %67.5 |
| Muegge | 2227 | %52.2 |
| QED ≥ 0.50 | 1654 | %38.8 |
| **Ghose** | **1284** | **%30.1** |
| lead-likeness | 367 | %8.6 |
| üçler kuralı (Rule of 3) | 134 | %3.1 |
| SA skoru ≤ 6 (sentezlenebilir) | 3621 | %84.8 |
| NP skoru ≥ 1 (doğal ürün benzeri) | 3779 | %88.5 |
| PAINS bayraklı | 229 | %5.4 |
| **Brenk bayraklı** | **3815** | **%89.4** |
| NIH bayraklı | 1878 | %44.0 |

**Bu ölçümün tek başına söylediği en önemli şey:** Brenk molekullerin
**%89.4'ünü** işaretliyor, NIH **%44'ünü**. Bu iki katalog ELEME olarak
kullanılırsa kütüphanenin neredeyse tamamı gider. Kodun bugün bunları yalnızca
bayrak olarak tutması doğru bir karardı ve ölçüm bunu doğruluyor. Aynı şekilde
lead-likeness (%8.6) ve üçler kuralı (%3.1) doğal ürün kütüphanesinde eleme
olarak kullanılamaz — zaten amaçları o değil, **fragman/başlangıç molekülü**
kütüphaneleri içindir.

Ölçüm notu (gizlenmiyor): bu sayılar SDF'ten okunan **ham** moleküllerle
hesaplandı, boru hattının standartlaştırmasından geçirilmeden. Standartlaştırma
tuz/yük temizliği yaptığı için gerçek koşumda sayılar birkaç molekül oynayabilir.
Mevcut BBB kapısının burada %63.3 çıkması, 9 Aralık koşumundaki %64 (4206→2691)
ile uyumlu.

### Karar tablosu

**E = elemeli (kapı), T = yalnızca etiketlemeli, ? = Arat karar verecek**

#### 1. İlaç benzerliği kuralları

| filtre | ne işe yarar | eşik | kaynak | doğal üründe güvenilir mi | öneri | hesap |
|---|---|---|---|---|---|---|
| Lipinski | ağızdan alınan ilaçlarda emilim tahmini | MW≤500, logP≤5, HBD≤5, HBA≤10; ≤1 ihlal | Lipinski 1997 | **Kısmen.** Doğal ürünler kuralı sık aşar; bilerek "1 ihlale izin" veriliyor | **T** (şu an CNS dışı hedeflerde E) | RDKit |
| Veber | bağırsaktan geçiş; esnekliği cezalandırır | RotB≤10, TPSA≤140 | Veber 2002 | Kısmen (makrosiklikler haksız düşer) | T | RDKit |
| Ghose | Lipinski'nin daha dar hâli | MW 160–480, logP −0.4–5.6, MR 40–130, ağır atom 20–70 | Ghose 1999 | **Hayır.** Yalnız başına %70 eler | **T** | RDKit |
| Egan | emilim (TPSA + logP ikilisi) | TPSA≤131.6, logP≤5.88 | Egan 2000 | Kısmen | T | RDKit |
| Muegge | ilaç/ilaç-olmayan ayrımı | MW 200–600, logP −2–5, TPSA≤150, halka≤7, RotB≤15, HBD≤5, HBA≤10 | Muegge 2001 | Kısmen | T | RDKit |
| QED | tek sayıya sıkıştırılmış ilaç benzerliği (0–1) | eşik yok; skor | Bickerton 2012 | Skor olarak evet, eşik olarak hayır | **T** (şu an CNS dışı hedefte sıralama skoru) | RDKit (var) |
| lead-likeness | optimizasyona başlangıç molekülü | MW 250–350, logP≤3.5, RotB≤7 | Teague 1999 | **Hayır** (%8.6) | **T**, hatta hiç eklenmeyebilir | RDKit |
| üçler kuralı | fragman taraması içindir | MW≤300, logP≤3, HBD≤3, HBA≤3, RotB≤3 | Congreve 2003 | **Hayır** (%3.1) — bu proje fragman taraması değil | **eklenmesin** | RDKit |

#### 2. Yanlış alarm yapıları

| filtre | ne işe yarar | kaynak | doğal üründe | öneri | hesap |
|---|---|---|---|---|---|
| PAINS | deneyde sahte "etkili" görünen yapılar | Baell 2010 | %5.4 — makul | **T** (bugün zaten T) | RDKit (var) |
| Brenk | reaktif / kararsız / istenmeyen gruplar | Brenk 2008 | **%89.4** — eleme olarak kullanılamaz | **T** (bugün zaten T) | RDKit (var) |
| NIH | NIH'in istenmeyen yapı listesi | NIH/Doveston | %44 | **T** | RDKit (katalog var, kodda kullanılmıyor) |

#### 3. Kan-beyin bariyeri (beyin tümörü için en kritik aile)

| filtre | durum | öneri | hesap |
|---|---|---|---|
| BBB kural kapısı | **VAR, eliyor** (MW≤600, TPSA≤120, HBD≤5, HBA≤12, logP −1–6, RotB≤12, yük ≤1) | **E** kalsın; eşiklerin kaynağı belgelenmeli — şu an `config.py`'de kaynaksız | RDKit (var) |
| ML BBB modeli | **VAR, eliyor** (B3DB 7742 molekül, ROC-AUC 0.9125, p≥0.50) | **E** kalsın | kendi modelimiz (var) |
| CNS-MPO | **VAR** ama 4 parametreli kısaltılmış sürüm (MW, logP, TPSA, HBD); tam sürüm ClogD(7.4) + en bazik pKa ister | T (skor); tam sürüm açık kaynakla hesaplanamıyor, bu sınır sitede yazılı kalmalı | RDKit (var) |
| BBB Score | ikinci bir bariyer skoru (aromatik halka, HBA, MWHBN, pKa, TPSA) | **?** — pKa gerektirdiği için 4 parametreli MPO ile aynı sınıra takılır; araştırılmalı | kısmen RDKit |
| **P-gp (dışarı atma pompası)** | molekül bariyeri geçse de hücre onu geri atar — **beyin tümöründe en önemli eksik** | **T** (sonra E tartışılır) | **ek model gerekir** (ChEMBL/açık veri ile eğitmek, BBB modeli gibi) |

#### 4-8. Emilim, dağılım, metabolizma, atılım, toksisite

Bu ailelerin **hiçbiri** şu an projede yok. Hiçbiri salt sayı karşılaştırması
değil; her biri eğitilmiş bir model ister (BBB modelinde yaptığımız iş, her
özellik için bir kez daha).

| özellik | neyi söyler | öneri | maliyet |
|---|---|---|---|
| TPSA | emilimin kaba göstergesi | zaten var, T | yok |
| HIA / Caco-2 | bağırsaktan emilim | T | ek model |
| logS (çözünürlük) | deneyde çözünebilir mi | T | RDKit ESOL yaklaşık; ya da ek model |
| plazma proteinine bağlanma, dağılım hacmi | kanda ne kadar serbest kalır | T | ek model |
| CYP3A4/2D6/2C9/2C19/1A2 | karaciğerde yıkılma, ilaç etkileşimi | T | ek model (5 ayrı model) |
| klerens, yarı ömür | vücuttan atılma hızı | T | ek model |
| **hERG** | kalp ritim bozukluğu riski — en kritik toksisite | **T, öncelikli** | ek model |
| DILI (karaciğer), Ames (genetik hasar), akut toksisite | güvenlik | T | ek model |

**Dürüst sınır:** bu kadar modeli eğitmek, BBB modelini eğitmekten 10 kat fazla
iş demek ve her birinin kendi veri seti, kendi doğrulaması, kendi model kartı
olur. Gerçekçi yol ikiye ayrılıyor:
* (a) **Kendi modellerimizi eğitmek** — yalnızca hERG ve P-gp ile başlamak
  (ikisi de beyin tümörü için doğrudan anlamlı), diğerlerini açıkça "yok" diye
  yazmak.
* (b) **Dışarıdan almak** — `--external-admet` zaten var; SwissADME/ADMETlab
  CSV'si bütün bu sütunları getiriyor. Ama kullanıcının başka bir siteye gidip
  dosya indirmesini gerektiriyor, yani A18'in "tek deneyim" ilkesine ters.

#### 9. Doğal ürüne özel

| filtre | ne işe yarar | ölçüldü | öneri | hesap |
|---|---|---|---|---|
| SA skoru (sentetik ulaşılabilirlik) | molekülü laboratuvarda yapmak ne kadar zor (1 kolay – 10 çok zor) | %84.8'i ≤6 | **T** — doğal ürün zaten doğadan elde edilebilir, sentez zorluğu eleme sebebi değil | RDKit Contrib (**ölçüldü, çalışıyor**) |
| NP-likeness | molekül ne kadar "doğal ürün" görünümlü | %88.5'i ≥1 | **T** — kütüphanemizin doğal ürün olduğunu doğrulayan sağlık kontrolü | RDKit Contrib (**ölçüldü, çalışıyor**) |

### Bu tablodan çıkan öneri (Arat onaylayacak)

1. **Eleyen kapı değişmesin:** yalnızca BBB kural kapısı + ML BBB modeli elesin
   (CNS hedeflerinde), CNS dışı hedeflerde Lipinski+Veber elesin. Ölçüm, başka
   her kuralın eleme olarak kütüphaneyi mahvettiğini gösteriyor.
2. **Geri kalan her şey ETİKET olsun:** Ghose, Egan, Muegge, QED, lead-likeness,
   PAINS, Brenk, NIH, SA, NP — hepsi her molekül için hesaplansın, tabloya ve
   siteye molekül başına yazılsın, **hiçbiri molekülü kaybettirmesin**.
   Araştırmacı "bu aday Brenk uyarısı taşıyor" bilgisini görsün ama kararı
   kendisi versin.
3. **İki gerçek eksik ayrı iş olarak açılsın:** P-gp ve hERG. İkisi de beyin
   tümörü için doğrudan anlamlı ve ikisi de ek model gerektiriyor.
4. **Her eşiğin kaynağı koda yazılsın.** Bugün `config.BBB_RULES` içindeki yedi
   sayının hiçbirinin yanında kaynak yok (kural 7'ye aykırı).

**UYARI — bu tablodaki makale künyeleri (yıl/yazar) hafızadan yazıldı.** Koda
girmeden önce her birinin makalesi doğrulanacak; doğrulanamayan eşik koda
girmez (kural 7).
- **18 Aralık 2026 (gece, 2):** Arat amacı netleştirdi: ilk amaç glioblastoma
  için çalışan araç; sonra filtre/hedef değişimiyle başka kanserler ve
  Parkinson/Alzheimer. A1 yeniden yazıldı; A19 (hastalık profili), A20
  (çok hedefli ölçüm isteğe bağlı) ve A21 (yan hedef ölçümü yalnızca kesişen
  moleküllerde olabilir) eklendi. Kod değişmedi.
- **18 Aralık 2026 (A1 + A18 fark 1):** Kapak sayfası ikiye ayrıldı (Ana
  hedefler / Güvenlik taraması) ve "bu araçla yapılmış örnek koşumlar"
  çerçevesi eklendi. `kapak.py`'nin ilk test süiti yazıldı (36 denetim).
  Yeni açık iş: **A25** (kapak yayından yeniden üretilemiyor).
- **18 Aralık 2026 (sabah, 2):** Arat niyeti düzeltti: katalogdaki tüm
  reseptörler beyin kanseri çalışacak araştırmacılar için; Parkinson/Alzheimer
  ve diğer hastalıklar **şimdilik niyet değil**. A19 buna göre baştan yazıldı
  ("hastalık profili" ertelendi, yerine ana / eşlik eden / yan etki rolü
  geldi); A26 (kapakta "başka hastalık" görüntüsü) ve A27 (kullanıcı kendi
  reseptörünü web'den ekleyemiyor) eklendi. Kod değişmedi. Başka bir oturumun
  uncommitted değişiklikleri varken yazıldı; çakışma yok, yalnızca bu belge
  düzenlendi.
- **18 Aralık 2026 (A18 fark 2 ve 3):** İki kip (kontrol / tarama) ve ADMET
  kapısının güvenlik ağı artık hem yayınlanan sayfada hem arayüzde yazıyor.
  **Hiçbir mantık değişmedi**, yalnızca görünür oldu. Yeni süit
  `tests/test_secim_gorunurlugu.py` (43 denetim). Yayındaki beş sayfa bunu
  bir sonraki gerçek koşuma kadar göstermeyecek (bkz. A25).
- **18 Aralık 2026 (A25):** Kapak artık yayınlanmış `docs/` klasöründen de
  okuyor; koşum kökü olmadan birebir yeniden üretilebiliyor (`diff` farksız).
  Yeni dosya üretilmedi — gereken sayılar zaten `veri.json` içindeydi.
  Alan adı `docs/CNAME`'den okunuyor. `tests/test_kapak.py` 36 → 64 denetim.
- **18 Aralık 2026 (A26):** Katalogdaki "Hastalık" sütunu "Glioblastomadaki
  rolü" oldu; on hedefin hepsine ya kaynaklı bir gerekçe ya da gerekçesizliğin
  sebebi yazıldı (PubMed). ABL1, CDK2 ve CA II'nin üçü de glioblastomada
  önemli bir ailenin YANLIŞ üyesi çıktı; Arat'ın kararıyla katalogta kaldılar
  ama "yöntem örneği" diye işaretlendiler. Doğru akrabaları için **A28**
  açıldı. `hastalik` alanı silinmedi. 21 süit, 1596 denetim.
- **18 Aralık 2026 (A18 fark 4, 5, 6):** Operatör ayarları ("Bu kurulumun
  ayarları" kartı + bütçenin koşumu kesmesi), kapak kapı sütunu ve uyarısı,
  üç başlatıcıya ortak karar bloğu. Mantık değişmedi. 21 süit, 1639 denetim.
- **18 Aralık 2026 (A18 fark 7 — A18 KAPANDI):** Uçtan uca koşum WSL'de
  gerçekten yapıldı; sekiz aşamanın sekizi de koştu. **Dört kusur** bulundu:
  ikisi düzeltildi (alt sürece eski kök adı verilmesi — kullanıcının koşumu
  kendi alanına yazmıyordu; kip açıklamasının sayfaya hiç girmemesi), ikisi
  açık iş oldu (A29 gigabaytlarca indirme, A30 geç çöken eksik dosya), biri
  de A31. 21 süit, 1654 denetim.
- **18 Aralık 2026 (gece, A33 1. parça):** Ana ekran yeniden yazıldı: altı
  numaralı adım, sade adım adları, "başlamadan önce ne olacak?" kutusu,
  kapalı gelen Gelişmiş bölümü. Ekrandan kalkanlar: aşama numaraları (ana
  akışta), sunucu klasör yolu, `python src/...` yönlendirmesi, ham günlüğün
  ilk bakışta görünmesi. Hiçbiri silinmedi, katlandı. Hesap mantığı
  değişmedi; 21 süit, 1660 denetim geçti; arayüz gerçekten açılıp ekran
  görüntüsüyle doğrulandı. İki denetim eskimişti (eski buton metnini ve
  satır girintisini ölçüyorlardı), yeni doğruyu ölçecek biçimde
  değiştirildi.
- **18 Aralık 2026 (gece, A33 2. parça):** Hedef başına ayrı sayfa kalktı;
  `docs/` artık tek sayfa. Beş hedefin sonuç gövdesi yayınlanmış
  sayfalardan birebir alınıp tek sayfaya gömüldü (yeniden hesap yok), hedef
  seçici eklendi, eski adresler doğru hedefe yönlendirildi. Üretim
  tekrarlanabilir: aynı komut iki kez koşunca aynı dosya çıkıyor.
  Üç kusur üretim sırasında yakalandı: (1) yönlendirme gerçek sayfanın
  üzerine yazılınca ikinci üretim sonuçları kaybediyordu — gerçek sayfa
  artık `sonuc.html` olarak saklanıyor; (2) iki ayrı CSS birleşince
  karanlık kipte sayfa okunamıyordu — sayfa tek renk kipine sabitlendi;
  (3) tablolar yalnızca seçilince çizildiği için yazdırmada boş çıkıyordu.
  Ayrıca `tests/test_baslatici.py` yeni modülün dağıtım listesinde
  olmadığını yakaladı (kusur 27'nin dördüncü tekrarı). 22 süit, 1744
  denetim geçti; sayfa tarayıcıda gerçekten açılıp denendi.
- **18 Aralık 2026 (gece, A33 3. parça):** Site ve hesaplama arayüzü
  birleşti. Ana sayfaya "Kendi molekülünle dene" kutusu eklendi; kutu
  `docs/sunucu.json` dosyasını okuyup sistemin açık olup olmadığına
  bakıyor. Kapalıyken Arat'ın belirlediği mesaj + yalnızca Colab;
  açıkken arayüz aynı sayfada çerçevede. Yoklama hesaplama sunucusunda
  hiçbir değişiklik gerektirmiyor (`no-cors`), karşılığında yalnızca
  "bir sunucu yanıt verdi mi?" diyebiliyor — bu sınır sayfada yazılı.
  İki kusur denerken bulundu: çerçeve içindeki arayüz koyu açılıp
  "iki ayrı dünya" görüntüsü veriyordu (aynı renk kipine zorlandı);
  yoklama yalnızca https kabul ettiği için Arat kendi makinesinde
  deneyemiyordu (yerel adresler açıldı). 22 süit, 1773 denetim geçti;
  hem açık hem kapalı hâl tarayıcıda gerçekten denendi.
- **18 Aralık 2026 (gece, ikinci tur):** Arat iki şey söyledi: *"sitenin
  ekseni kaymış"* ve *"sistem açıkken kapalı diyor... benim bilgisayarımı
  dışarıya aç demiyorum ama en azından arayüz açık olsun, form falan
  kısımları görünsün; bağlı olmadığına dair kırmızı bir uyarı koyabilirsin
  köşeye."* İkisi de yapıldı. **Kusur 38 (eksen):** hedef sayfalarının
  biçimi ana sayfaya da giriyor ve içinde `th,td { white-space:nowrap }`
  var; bu biçim ana sayfanın CSS'inden sonra yazıldığı için kapağın
  tablolarını da eziyordu. Açıklama metni hiç sarmıyor, tablo 1554 piksele
  uzuyor, bütün sayfa yana kayıyordu. Kapağın kendi tabloları geri alındı
  (sarma + sabit sütun genişlikleri + kaydırma kutusu); hedef bölümlerinin
  kendi tabloları olduğu gibi bırakıldı. **Örnek görünüm:** kapalı hâlde
  artık arayüzün altı adımı da görünüyor, köşede kırmızı "BAĞLI DEĞİL —
  ÖRNEK GÖRÜNÜM" rozeti var. Bölüm bilerek cansız: içinde tek bir
  `<input>`, `<form>`, `<button>`, `<select>` ya da `<textarea>` yok, yani
  kazara bir şey yollanması mümkün değil. Bir test bunu ölçüyor, bir
  başkası da örnek görünümün altı adımının `app/arayuz.py`'dekilerle aynı
  kalmasını. `src/kapak.py` başına Arat için "bağlamak istediğinde ne
  yapacaksın" notu yazıldı. 22 süit, 1796 denetim geçti; masaüstü ve
  telefon genişliğinde tarayıcıda denendi. Hiçbir makine dışarıya
  açılmadı: `docs/sunucu.json` içindeki adres hâlâ boş.

- **19 Aralık 2026 (A38, 1-9. maddeler):** Colab deneyimi baştan yazıldı.
  Üç başlatıcı `BASLAT.py`'de birleşti (A9'un başlatıcı kısmı kapandı);
  eski üç dosya silinmedi, işi ona devreden kısa dosyalara dönüştü, çünkü
  eski not defterlerinde ve Drive kopyalarında hâlâ duruyor olabilirler.
  **Zip yükleme tamamen kalktı:** kod artık GitHub'dan iniyor. Bu yalnızca
  kolaylık değil: izin listesine göre dağıtım DÖRT kez sessizce kırılmıştı
  (listeye eklenmeyen yeni bir modül Colab'a hiç kopyalanmıyor, ilk
  import'ta çöküyordu); inen kopyada depodaki her dosya olduğu için o tuzak
  artık yapısal olarak yok. Yeni `notebooks/BASLA.ipynb` TEK hücre;
  yapıştırılacak kod yok. Drive varsayılan olarak hiç sorulmuyor ve geçici
  kipin bedeli ekranda yazıyor. GPU `nvidia-smi` ile bulunuyor (torch
  import edilmiyordu diye eskiden GPU sorusu hiç sorulmayabiliyordu);
  yoksa iki seçenek açıkça yazılıyor ve **ölçülmemiş süre tahmin
  edilmiyor**. Uzun iki defter "ileri düzey" diye işaretlendi. Sonuçları
  indirme ve kaldığı yerden devam etme `src/devam_paketi.py` ile eklendi;
  yüklenen zip güvenilmez kabul ediliyor (yol geçişi, zip bombası,
  tanınmayan dosya türü, hedef uyuşmazlığı reddediliyor). Ölçülen boyutlar:
  sonuç paketi 1,5 MB, devam paketi 4,8 MB. Siteden açılan defter değişti,
  bu yüzden `docs/sunucu.json` içindeki Colab bağlantısı güncellendi ve
  "Colab'da aç" düğmesinin adresi artık HTML'e de yazılıyor (JavaScript
  kapalıyken düğme hiçbir yere gitmiyordu). 23 süit, 1923 denetim geçiyor.
  **Doğrulanmayan:** Colab'a bu ortamdan erişilemiyor; gerçek deneme ve
  A38'in 10-11. maddelerindeki süre ölçümleri Arat'ta.

- **19 Aralık 2026 (A38, ilk gerçek Colab denemesinde çıkan kusur):** Arat
  defteri Colab'da açtı ve ilk hücre **HTTP 404** ile düştü. Sebep: depodaki
  defterlerde depo adı `"baska/depo"` yazıyordu. Bu, `test_asama7.py`'nin
  aşama 7'yi sahte bir depo adıyla koşturup **kaynak ağacındaki gerçek
  defteri** değiştirmesinden geliyordu; test kendi çöpünü temizlemiyor, ben
  de bozulmuş dosyayı commit'liyordum. Defteri GitHub'dan açan ziyaretçi
  için aşama 7 **hiç koşmaz**, yani dosyada ne yazıyorsa o kullanılır —
  "aşama 7 nasılsa düzeltir" varsayımı yanlıştı. Aynı hata
  `KENDI_MOLEKULUNU_DENE.ipynb` içinde **ilk commit'ten beri** duruyordu.
  Düzeltme: (1) iki deftere de gerçek depo adı yazıldı ve
  `config.COLAB_DEPO_VARSAYILAN` tek kaynak oldu; (2) test dokunduğu
  defterlerin ilk hâlini saklayıp her yayın denemesinden sonra geri yazıyor;
  (3) yeni denetimler teslim edilen defterlerde yer tutucu bir depo adının
  bulunmamasını ölçüyor (yer tutucu geri konup gerçekten yakalandığı
  görüldü); (4) hücre artık 404'ü internet sorunundan ayırıyor, denenen
  adresi yazıyor ve "birkaç dakika sonra tekrar dene" demek yerine DEPO
  satırını göster"iyor — eski mesaj, hiçbir zaman işe yaramayacak bir
  tekrarı öneriyordu. 23 süit, **1931 denetim** geçiyor.

- **20 Aralık 2026 (A39 — GPU uyarısı görünür, hazır deneme kümeleri):**
  Arat ilk Colab denemesinde GPU uyarısını kaçırdı: "T4 seçilmediği çok
  küçük bir uyarı olarak görünüyor, ben bile kaçırdım." Uyarı artık üç
  yerde ve büyük: başlatıcıda ASCII çerçeve içinde, Colab'da büyük kırmızı
  bir HTML kutusu olarak, ve **arayüz bağlantısının hemen üstünde bir kez
  daha** (ilk kutunun üstüne onlarca satır kurulum çıktısı biniyor,
  kullanıcının gözü ekranın alt ucunda oluyor). Aynı uyarı arayüz
  sayfasının da en üstünde duruyor; arayüz GPU'yu `nvidia-smi` ile kendisi
  arıyor. Metin ölçülmemiş süre tahmin etmiyor (A38/4 kuralı korundu).
  İkinci iş: `ornek_kutuphaneler/` — CMNPD'den alınmış 10, 50, 250 ve 1000
  moleküllük hazır deneme dosyaları ve onları üreten `src/ornek_kutuphane.py`.
  Seçim rastgele değil, kimliğin sha256 özetine göre belirlenmiş: aynı
  kaynaktan her zaman aynı dosya çıkıyor ve kümeler iç içe (10 ⊂ 50 ⊂ 250
  ⊂ 1000). Arayüzde tek seçimle kullanılıyor; artık bir şeyin çalıştığını
  görmek için cmnpd.org'dan 11 MB indirmek gerekmiyor. **Depoya CMNPD
  verisi konması** `KAYNAKLAR_VE_LISANSLAR.md`'deki "veri dosyası depoya
  girmiyor" kararından bir sapmadır; gerekçesi, sınırları ve geri alma
  yolu oraya yazıldı. Gözle görülerek doğrulandı (tarayıcıda açıldı) ve bu
  sırada gerçek bir kusur yakalandı: yeni düğme eklenirken `tus_yukle`'nin
  `@alanli` sarmalayıcısı kazara sökülmüştü — kullanıcının yüklediği dosya
  başka bir çalışma alanına yazabilirdi. 24 süit, **1982 denetim** geçiyor.

- **20 Aralık 2026 (farklı cihazlardan aynı oturuma girilemiyordu):** Arat
  bildirdi: *"aynı drive hesabını kullanan farklı cihazlardan giriş
  yaparken aynı oturuma bağlanmıyor."* Sebep tasarımın kendisiydi: çalışma
  alanı anahtarı tarayıcının hafızasında duruyor, ikinci cihazda o anahtar
  olmadığı için kullanıcıya **boş bir yeni alan** açılıyordu. Sonuçlar
  Drive'da, yani aynı diskte duruyordu; ekranda hiçbir şey bozuk
  görünmüyordu, sadece bütün iş yok olmuş gibi duruyordu. İki düzeltme:
  (1) **Tek kişilik kip** — sonuçlar bir Drive klasörüne yazılıyorsa
  kurulum tek kişiye aittir, bu yüzden anahtarı olmayan ziyaretçiye yeni
  alan açmak yerine var olan (en son kullanılan) alan veriliyor; kip
  ekranda açıkça yazıyor ve `ONKO_TEK_ALAN` ile açılıp kapanıyor.
  (2) **Anahtar adres çubuğunda** — `?alan=<anahtar>`; açılışta adresten
  okunuyor, alan çözülünce adrese geri yazılıyor (`replaceState`, geri
  tuşu bozulmuyor). Böylece geçici kipte de "adresi öteki cihazda aç"
  yetiyor. Güvenlik değişmedi: anahtar her iki yolda da aynı beyaz
  listeden geçiyor, tek kişilik kip doğrulamayı atlamıyor. Gözle
  doğrulandı (tarayıcıda hafıza silinip ikinci cihaz taklit edildi) ve bu
  sırada ayrı bir kusur görüldü: **kutuların içindeki kalın yazılar
  görünmüyordu** — koyu tema `<b>` için açık bir renk veriyor, bizim
  kutularımızın zemini açık; "Tek kişilik kip açık." ve "Ekran kartı
  bulundu:" bomboş görünüyordu. 24 süit, **2003 denetim** geçiyor.

- **20 Aralık 2026 (A38 madde 12 — oturum kapanınca iş çöpe gidiyordu):**
  Arat bildirdi: *"çalışırken Colab GPU'nun kullanılmadığını düşünüp
  kapatıyor, bütün iş tamamlanmadan çöp oluyor."* Kapanma
  **engellenemiyor** (Google ölçüt yayımlamıyor) ve "canlı tutma" hilesi
  bilerek eklenmedi; bedeli küçültüldü. Yeni `src/kismi_kayit.py`:
  damgalı ara kayıt günlüğü + atomik kısmi tablo. Aşama 4 her 10 ligandta
  ara tablo yazıyor (poz önbelleği zaten vardı); **aşama 5 hiç ara kayıt
  tutmuyordu** — artık GNINA her 25 pozluk parçayı kaydediyor ve yeniden
  başlatılan koşu damgası tutan parçaları hiç koşturmuyor, PLIP profilleri
  de ligand ligand saklanıyor. Damga sonucu değiştiren her şeyi
  (reseptör/poz özeti, parça boyutu, CNN kipi/modeli, tohum, GPU) içeriyor:
  ayar değişirse kayıt yok sayılıyor, çünkü eski kaydı yeni ayarla
  karıştırmak sessiz yanlış sonuç verirdi. Arayüze koşu sürerken "şimdi
  indir" kutusu (20 dakikadan sonra kırmızı) ve hemen altına devam paketi
  düğmesi; defterde 15 dakikada bir aynı hatırlatma. GPU'yu yalnız aşama
  5'te kullanma yolu (`calisma_zamani_metni`) ve web arayüzü açmayan
  `notebooks/DEFTERDEN_KOSTUR.ipynb` eklendi. Yol boyu iki kusur: `BASLAT.py`
  içinde `colab_mi()` **iki kez** tanımlıydı (ikincisi birincisini sessizce
  eziyordu, ölçütleri de farklıydı) ve `test_asama45.py`'deki "stdout'tan
  okunuyor" denetimi ara kayıt yüzünden **yanlış şeyi ölçer** hale gelmişti
  (önceki senaryonun kaydını okuyup geçiyordu); ikisi de düzeltildi.
  Colab'da DENENMEDİ, doğrulama Arat'ta. 25 süit, **2109 denetim** geçiyor.
- 20 Aralık: A41 sunucu (R2/D1) işi Arat'ın isteğiyle ertelendi; kart/fatura
  kararı verilmedi. Açılırsa ilk iş: `docking_poses_best.sdf` ve
  `docking/yarim/gnina/` boyutlarının gerçek koşuda ÖLÇÜLMESİ.
- **20 Aralık (A40/8-b YAPILDI; ertelenen sunucu işi için ilk ölçüm de
  alındı):** Üçüncü katman ertelendiği için ikinci katman (tarayıcıdan
  kendiliğinden indirme) yazıldı. Bu iş sırasında A41'in beklediği
  boyut ölçümünün bir kısmı alındı: **12 ligandlık bir koşumda devam
  paketi 4,7 MB zip / 21,2 MB açılmış / 159 dosya**, yani ligand başına
  ~0,4 MB (200 ligandta ~80 MB). Yalnız tablolar 89 KB. Bu sayı A41'in
  "oturum başına üst sınır (öneri 150 MB)" tahminini destekliyor ama 200
  ligandlık GERÇEK bir koşumda hâlâ doğrulanmadı. Yeni `ara` paket
  kapsamı, `src/devam_paketi.py` içinde ve aynı tek paketleyiciden
  geçiyor.
- 20 Aralık (gece): Arat'ın Colab koşusu incelendi (EGFR, `deneme_10_molekul.csv`, T4,
  ÖNBELLEKLİ yani soğuk değil). 8 aşama 24,0 dk'da bitti. GNINA T4'te uçtan uca
  çalıştı (7 poz, 0,79 s/poz); devam paketi indi (zip 4,5 MB, 156 dosya, açılmış 19,5 MB).
  Vina: başarılı 7 ligandta 34-199 s (medyan 89 s), 2 iş paralel; dönebilen bağı 18 ve 20
  olan 2 ligand 600 s sınırında elendi. A38/10 ve 11 için TEK koşu ölçümü; soğuk
  (önbelleksiz) koşu ve 200 ligand ÖLÇÜLMEDİ. Gözlemler: koşu `Bitti` dedikten sonra
  arayüz hâlâ 'Yarım kalmış iş duruyor' kutusunu gösterdi; site sayfası ligand defterini
  üretmedi (hangi ligand neden elendi yalnızca günlükte, sitede yok).
- 21 Aralık: A41 sunucu işi Arat'ın kararıyla BAŞLATILDI (R2 + D1; hesap var). Sıra: D1+Worker,
  sonra R2 (Arat Cloudflare'ın istediğini görüp karar verir), gizlilik metni Arat onayıyla.
- 21 Aralık: Arat R2 için kart verdi, Node.js kurdu; terminal adımları ve Worker kodu Code oturumuna kaldı.
- 22 Aralık: Colab SSS'si (research.google.com/colaboratory/faq.html, 22 Aralık'ta okundu)
  yeniden okundu. ÜCRETSİZ çalışma zamanlarında 'notebook arayüzünü atlayıp esas olarak web
  arayüzüyle etkileşmek' kısıtlı ve bu çalışma zamanları uyarısız kapatılabilir; SSS web
  arayüzüyle içerik üretiminde sık kapatma olduğunu da yazıyor. Bizim Gradio arayüzü bu
  kategoriye girebilir: A40'taki 'oturum kapanıyor' şikâyetinin bir sebebi OLABİLİR
  (KANITLANMADI, yalnızca ipucu). Ayrıca herkese hizmet veren tek bir Colab hesabı 'web hizmeti
  sunma' yasağına yaklaşır; bunu SSS doğrudan yazmıyor, yorumdur. Karar öncesi ölçülecek.
- 23 Aralık: **A31, A30, A29 KAPANDI** (18 Aralık'taki uçtan uca koşumun üç
  kusuru). A31: ligand defteri artık aşama 7'de kendiliğinden üretiliyor;
  bunu gerçek EGFR eserleriyle denerken **kusur 42**
  çıktı — defterin son `else` dalının yazdığı `islenmedi` durumu sözlükte
  yoktu, bu yüzden değişmez sağlam olduğu hâlde "DEĞİŞMEZ BOZUK" deniyordu;
  durum ikiye ayrıldı ve ikisi de açıklamalı. A30: eksik molekül
  kütüphanesi artık hiçbir indirme yapılmadan en başta durduruluyor
  (`--girdi-gerekli`), mesaj "Dosya yükle" sekmesini ve hazır deneme
  kümelerini gösteriyor; WSL'de gerçek koşumla ölçüldü. A29: indirme
  boyutu indirmeden önce söyleniyor (ölçülen kalemler kaynağıyla, ölçülmeyen
  kısım "ÖLÇÜLMEDİ" diye), ekran kartı yoksa GNINA ve chemprop varsayılan
  olarak atlanıyor (kullanıcının açık seçimi ezilmiyor), süre tahmini
  "ilk kurulum"/"kurulu" diye ayrıldı. Yol boyu: GPU tespiti `import torch`
  ile yapılıyordu, oysa torch kurulum sırasında **inen** paketlerden biri —
  `nvidia-smi`'ye çevrildi. **Kendi düştüğüm tuzak:** A30'u denerken boş bir
  kök üzerinde aşama 0'ı çağırdım ve kod 1,9 GB'lik GNINA'yı indirmeye
  başladı; durdurdum. A29'un tarif ettiği davranışı onu düzeltirken bizzat
  yaşadım.
- 23 Aralık (A31'in devamı): **yayındaki site yenilendi.** Beş hedefin
  aşama 7'si WSL'de yeniden koşturuldu (aşama 6 koşmadı; hiçbir bilimsel
  sayı değişmedi) ve tek sayfa `kapak.py` ile yeniden üretildi. Beşinde de
  defter 200 girdi / 200 satır, değişmez sağlam; sayfada "üretilmemiş"
  cümlesi sıfır kez geçiyor. EGFR'de 16 ligand
  `aday_secildi_yerlestirilmedi` görünüyor — kusur değil, diskteki
  dosyaların gerçeği (aşama 3 sonradan daha geniş aday kümesiyle koşmuş,
  aşama 4 tablosu 10 Aralık'tan kalma). Gerçekten yerleştirilmeleri için
  EGFR aşama 4'ünün yeniden koşması gerekir; **yapılmadı**, saatler sürer.
- 23 Aralık 2026 — **A2'nin metabolizma (M) harfi KAPANDI.** Beş CYP450 enzimi (3A4, 2D6, 2C9, 2C19, 1A2) için ChEMBL tabanlı inhibisyon etiket modeli eklendi; test ROC-AUC 0,789–0,880. Eleme yok: beş hedefte de kapıdan geçen molekül sayısı ve yayınlanan bütün sayısal alanlar değişmedi (ölçüldü). Aşama 2, 6 ve 7 beş hedefte yeniden koştu, site yenilendi. Elle yazılan uç nokta adları tek kaynağa (`admet_modelleri.HEDEFLER`) bağlandı — eskisi yeni uç noktaları sessizce dışarıda bırakıyordu. Yeni madde: **A47** (modellerin ~390 MB tutup her alana kopyalanması, aşama 2'nin hedef başına ~16 dakikaya çıkması).
- 23 Aralık 2026 — **A2'nin toksisite (T) harfi EKLENDİ.** DILI (karaciğer hasarı, 469 molekül, ROC-AUC 0,914) ve Ames (mutasyon riski, 6 994 molekül, ROC-AUC 0,857). Makineye ikinci bir veri yolu açıldı: bu uç noktalarda ChEMBL protein hedefi yok ve etiket deneyden ikili geldiği için HİÇBİR EŞİK uygulanmıyor (kartta `esik_um: null`). Eleme yok: beş hedefte de kapıdan geçen molekül sayısı değişmedi. Dokuz uç noktanın hepsine **ROC-AUC %95 güven aralığı** eklendi — DILI'nin aralığı 0,849–0,965 (genişlik 0,12) çıktı, yani tek başına '0,9137' yazmak sahte kesinlikmiş. Yol üstünde **A47 kapandı** (önbellek dosya listesi elle yazılıyordu, beş CYP modeli paylaşılan önbelleğe hiç girmiyordu; ölçüldü: eski girdi 8 dosya, yenisi 36) ve **A48 açıldı** (etiket metinlerinde Türkçe harf yok).
- 23 Aralık 2026 — **A43: şifreli iş kuyruğu uçları + `hesapla.html` önizleme sayfası yazıldı** (tarayıcıda AES-GCM, anahtar sunucuya gitmez). Dağıtılmadı, Colab işçisi yazılmadı, gerçek tarayıcıda/Cloudflare'da denenmedi. Ayrıntı A43.
- 23 Aralık 2026 — **lisans suitinin kendi incelemesi: üç sahte denetim bulundu ve düzeltildi.** `/code-review ultra` çalışmadı (5 saatlik kullanım sınırı), inceleme elle yapıldı. Dün yazılan `tests/test_lisans.py` 80/80 geçiyordu ama: (a) NOTICE'te CMNPD ile B3DB'nin lisansları **takas edilince de geçiyordu**, yani "CMNPD: CC0 1.0 (yasak yok)" yazsa bile yeşil yanıyordu — adı ve lisansı aynı satırda aramıyordu; (b) "KAYNAK.json üreteçten geliyor" denetimi **dairesel**di, diske elle "999999 molekül, uydurma-dosya.sdf" yazılınca geçiyordu; (c) asıl A48 denetimi **kendi kendini kapatabiliyordu** — altbilgiye masum bir 4. paragraf eklenince 10 denetim sessizce yok oluyordu (80 → 71) ve tek hata satırı "4 paragraf" diyerek kişiyi korumayı kalıcı kapatmaya davet ediyordu. Üçü de iddia edilerek değil, bilerek bozulup **ölçülerek** bulundu (6 deney, deponun sıyırma klasöründeki kopyası üzerinde). Yol üstünde: hiç çalışmayan bir `hasattr(OK, "KLASOR")` dalı kaldırıldı (modülde o sabit yok; biri adı değiştirse test görel yola düşüp başka dosyayı denetleyecekti) ve kapak sayfası da artık birebir denetleniyor. Yanlış alarm elendi: `docs/<hedef>/index.html`'lerde lisans yok ama onlar 13 satırlık yönlendirme sayfaları, veri taşımıyorlar. Suit 80 → **88** denetim. Ayrıca başkasının "A44: sayfalar yeniden üretildi" commit'inden sonra dünkü lisans altbilgisinin sağ çıktığı doğrulandı.
- 23 Aralık 2026 — **A54 AÇILDI VE KAPANDI: A43'ün test süiti Windows'ta yarım koşuyordu.** Lisans incelemesi için tam paket koşturulunca, bir saat önce `main`'e inen `test_is_kuyrugu.py` çöktü (kusur bende değil, `552c421`'de; doğrulandı). İki kusur: (1) `await import(path.join(...))` Windows'ta `C:\...`'yı adres şeması sanıyor, bu yüzden **81 Node denetimi ve D bölümünün tamamı bu makinede hiç koşmamıştı** — D, şifrelemenin can damarı: Python'un şifrelediğini tarayıcı çözebiliyor mu. `pathToFileURL(...).href` ile açıldı, 81/81 geçti (A43'ün şifrelemesi sağlammış, görünmezmiş). (2) `-I` ortam değişkenlerini yoksaydığı için çocuk süreç cp1254 yazıyor, test utf-8 okuyor; betiğin bastığı uzun tire (`—`, 0x97) okuma iş parçacığını öldürüyor, `r.stdout` `None` kalıyor ve `AttributeError` bütün süiti düşürüyordu — `-X utf8` (bayrak, ortam değişkeni değil) ile düzeldi. Ders: "ATLANDI" yazan bir denetim geçen bir denetim değildir; atlama hata kadar görünür olmalı.
- 23 Aralık 2026 — **A43 BİTTİ (dağıtım hariç): Colab işçisi yazıldı ve Sonnet'in yazdığı gözden geçirildi.** Yeni: `src/is_isci.py` (işçi döngüsü) ve `notebooks/A43_ISCI.ipynb` (eşleştirme dizesini forma değil `getpass` ile sorar; form alanı defteri kaydeden kullanıcının anahtarını da kaydederdi). Doğrulama izin listesiyle: hedef **yalnızca katalog anahtarı** (dosya yolu ve `CHEMBL279/4ASD` kısa biçimi reddediliyor), SMILES RDKit'le gerçekten okunuyor, ad temizleniyor, geçmeyen **sessizce düşmüyor** — nedeniyle özete yazılıyor; özette her girdi ligandı için tam olarak bir satır var. **Sekiz kusur bulundu ve düzeltildi.** En ağırı: 90 MB'lık sonuç `request.arrayBuffer()` ile belleğe okunuyordu, oysa Worker'ın sınırı 128 MB — 90 MB'lık tavan kâğıt üzerinde vardı, **pratikte kullanılamazdı**; gövde artık R2'ye akıtılıyor ve boyut `content-length`'ten, gövdeye dokunmadan denetleniyor. İkincisi: A43'ün 93 denetimlik Node süiti Windows'ta ilk satırda çöküyordu (`import("C:\\...")` dosya URL'si değil), yani **hiç koşmamıştı**. Üçüncüsü: `tests/test_is_kuyrugu.py` tam paketi `UnicodeDecodeError` ile çökertiyordu (alt süreç `-I` ile koştuğu için `PYTHONUTF8` yok sayılıyordu) — **bunu başka bir oturum yakaladı ve haber verdi**, ölçümü doğrulandı. Ayrıca: yoklamaya 5 saniyelik oran sınırı (2 saniyede bir yoklayan tek işçi günde 43 200 istek eder, bütçe bütün kullanıcılarla paylaşılıyor), sayfanın hedef listesi boş gelince çökmesi, `/v1/durum`'un tavanı elle yazması, elle yazımda `l`/`O` karışması (Crockford eşlemesi), sayfa yoklamasının hiç yavaşlamaması. **HKDF'e geçilmedi, bilerek** — gerekçe `sunucu/IS_BICIMI.md`'de yazılı. Yeni ölçüm aleti: `sunucu/test/yerel_sunucu.mjs` Worker'ı **gerçek bir HTTP sunucusu** olarak kaldırıyor ve Python işçisi ona karşı koşuyor; sayfa → sunucu → işçi → sunucu → sayfa turunun tamamı gerçek bir TCP bağlantısı üzerinden ölçülüyor (gerçek Cloudflare değil: D1 yerine bellekte SQLite, R2 yerine Map). Node 93 + `test_is_kuyrugu.py` 99 denetim. **Dağıtılmadı; gerçek tarayıcıda, gerçek Cloudflare'da ve gerçek Colab'da denenmedi** — sayfa hâlâ ÖNİZLEME diyor ve neyin denenmediğini tek tek yazıyor. Kalanlar Arat'ta: `A43_KALAN_ISLER.md`. Yeni madde **A55** (eski `/v1/oturum` ucundaki `parca_yaz` da 90 MB'ı belleğe okuyor; o uç **canlı** olduğu için dokunulmadı). Karar bekliyor: sayfa 1000 moleküle izin veriyor ama bir koşumda en fazla 200 ligand işleniyor — sayfa mı insin, işçi mi kalan partileri koştursun? **Numara notu:** bu oturum dal uzerinde calisirken baska bir oturum A54 numarasini kullandi (Windows'ta yarim kosan suit), bu yuzden benim yeni maddem **A55** oldu. Yukaridaki 2. ve 3. kusuru o oturum **bagimsiz olarak** ayni gun buldu ve A54 diye kapatti; ayni duzeltme iki ayri dalda yazildi. Birlestirmede benim surumum kaldi (ustkume: ayni duzeltme + is.js sabitleri + 99 denetimlik yeni bolumler), yani A54'un duzeltmesi KAYBOLMADI, ayni islev duruyor. Birlesme sonrasi tam paket: **31 suit, 3032 denetim, hepsi gecti, atlanan yok.**
- 23 Aralık 2026 — **A56 KAPANDI: ana yol artık site + kullanıcının kendi Colab'ı; Gradio arayüzü kullanıcı yolundan kalktı.** Arat iki kararı da açıkça verdi: *"Gradio arayüzü tamamen kalksın"* ve *"ana sayfadan `hesapla.html`'e bağlantı, Colab'da uçtan uca deneme yapılmadan konsun"* — ikincisi maddenin kendi önerisinin tersiydi, yapıldı. `BASLA.ipynb` artık işçi defteri (`A43_ISCI.ipynb` silindi, atıflar çevrildi); ana sayfadaki düğme `hesapla.html`'e gidiyor; kapaktaki yoklama, çerçeve ve cansız örnek görünüm silindi (gömülecek arayüz kalmadı, ikisi de yanlış şeyi gösteriyordu); `docs/index.html` üreticiden yeniden üretildi; `BASLAT.py`'de `share=True` artık `--paylas` istiyor. `app/arayuz.py` **silinmedi**: A56'nın kendi 3. maddesi kendi bilgisayarında çalıştırmayı (A32) ikinci sıraya koyuyor ve o yol bu arayüzü kullanıyor — arayüz hiçbir kullanıcı yolunda açılmıyor, dosyaların silinmesi ayrı bir karar. Beş süitte denetimler **bilerek** değiştirildi, gerekçeleri testlerin içinde yazılı. **ÖLÇÜLMEDİ:** gerçek Cloudflare, gerçek tarayıcı, gerçek Colab — hiçbiri; sunucu dağıtılmadığı için bu yol bugün çalışmıyor ve iki sayfa da bunu açıkça yazıyor. Tam paket A56 sonrası bir kez koştu: **31 süit, 3021 denetim, hepsi geçti, atlanan yok.**
- 23 Aralık 2026 — **A57'nin ilk üçü yapıldı (dosya yükleme + hazır kütüphane, "Ne olacak?" kutusu, adım adım sade izleme); (4)(5)(6) açık kaldı.** Arat kapsamı kendisi seçti ("1-2-3 sayfa işleri") ve iki açık satırı da cevapladı ("Hızlı/Tam kip kalsın, çalışma alanı gerekmesin"). Yeni dosya: `docs/hesapla-dosya.js` (CSV/TSV/SDF/SMI + .gz/.zip; ZIP okuyucu elle yazıldı, dış kütüphane yok; ağ isteği yapmıyor, anahtara dokunmuyor). Sade adım tablosu `app/arayuz.py`'den `src/sade_adimlar.py`'ye taşındı ve düzgün Türkçeye çevrildi. Ölçülen sayılar tek kaynaktan geliyor: `config.KAPI_GECME_ORANI` ve `YERLESTIRME_SANIYE_PER_LIGAND` → katalog JSON'u → sayfa. **Yolda bir KUSUR bulundu ve kapandı:** derinlik yalnızca defterdeki kutudaydı ve varsayılanı "hızlı"ydı, yani sayfadan iş bırakan herkes haberi olmadan bir prova koşturuyordu; artık sayfa söylüyor ve prova koşumunda "bu bilimsel bir sıralama değildir" uyarısı özete giriyor. Testte de bir kusur kapandı: işçinin çıktısı utf-8 diye çözülüyordu ama Windows'ta çocuk süreç konsol kod sayfasıyla yazıyor — ASCII dışı tek bir karakter testi "NoneType" hatasıyla düşürüyordu. **ÖLÇÜLEN:** sayfa gerçek tarayıcıda denendi (zip, gz, alansız SDF, hazır kütüphane, kutu, adım listesi). **ÖLÇÜLMEYEN:** gerçek Cloudflare ve gerçek Colab — hâlâ hiçbiri. Tam paket bir kez koştu: **31 süit, 3163 denetim, hepsi geçti.** Sayının 3021'den sıçramasının bir kısmı da bir ölçüm kusurunun kapanması: `test_is_kuyrugu.py` özetini koşucunun beklediği biçimde yazmadığı için o süitin denetimleri toplama hiç girmiyordu.
- 24 Aralık 2026 — **A61'in (1)'i YAPILDI: `hesapla.html` dört sekmeye ayrıldı ve "Nasıl çalışıyor" sekmesi geldi.** Sekmeler: Tara / Sonuçlar / Nasıl çalışıyor / Gizlilik ve SSS; **hiçbir metin silinmedi**, sayfa bölündü (ARIA kalıbı, ok tuşları, sekme değişince başa dönme). **Sekme adı adrese YAZILMIYOR** — adresin `#` kısmı şifre anahtarını taşıyor, oraya yazmak dizeyi bozardı; denetimle korunuyor. Hata kutusu sekmelerin **dışında** bırakıldı. **Davranış değişti:** iş bırakılınca form artık kaybolmuyor ("Tara" sekmesinde duruyor) ama ikinci iş aynı sayfadan açılamıyor — açılsaydı birincinin dizesi adresten silinir ve **kimse geri getiremezdi**; düğme kilitleniyor ve sebebi ekranda yazıyor. Sayfa iş bırakılınca kendiliğinden "Sonuçlar"a geçiyor, sekme başlığında durum rozeti duruyor, iş yokken o sekme boş değil. **"Nasıl çalışıyor" tamamen tek kaynaktan:** sekiz adım ilerleme ekranıyla AYNI kurucudan (ikinci kopya yazılmadı), 14 hedefin kapısı ve gerekçesi katalogdan, BBB modelinin kural sınırları/veri adresi/eşiği `config.py`'den, filtre tablosu `filtreler.kaynak_tablosu()`'ndan, eklenmeyenler `filtreler.EKLENMEYENLER`'den, dokuz uç nokta `admet_modelleri.HEDEFLER`'den — sayfaya **tek bir eşik elle yazılmadı**. **ROC-AUC bilerek yazılmadı** (o sayı koşumun kendi künyesine ait; sabit yazmak başka bir kütüphaneyle eğitilmiş modelin başarısını bugünkü koşuma mal etmek olurdu) ve bunu koruyan denetim var. **A44 KAPANMADI:** bu yalnızca sayfa tarafıydı. Yeni SSS (dokuz soru) ölçüleni ve ölçülmeyeni ayırıyor; sayfanın 1000 molekül kabul edip bir koşumda **200 ligand** işlediği artık kullanıcının önünde. **Yolda bir yanlış cümle düzeltildi:** gizlilik bölümü sunucunun canlı davranışını ve sayfanın gerçek tarayıcıda denenmesini hâlâ "ölçülmedi" diye sayıyordu (ikisi de 24 Aralık'ta ölçülmüştü); geri dönüşü engelleyen denetim kondu. **ÖLÇÜLDÜ:** gerçek tarayıcıda dört sekme, yerel Worker'a iş bırakma, düğme kilidi, rozet, telefon genişliğinde taşma yok. `test_is_kuyrugu.py` **325 → 386** (+61; 24 Aralık kaydındaki "303" eksikti, ölçülen 325). Tam paket: **32 süit, 3442 denetim, 0 kaldı.** **Yayından sonra canlı sitede bir tuzak görüldü ve kapatıldı:** tarayıcıda eski betik önbellekte kalınca sekmeler görünüyor ama çalışmıyordu; paneller artık HTML'de gizli başlamıyor, gizlemeyi betik yapıyor — betik eskiyse sayfa eski hâline (tek uzun akış) döner, hiçbir bölüm kaybolmaz. **(2)(3)(4) Arat'ın kararını bekliyor.** Ayrıntı: `DEVAM.md` §2.61.
- 24 Aralık 2026 — **A61'in (2)'si YAPILDI: moleküllerin 2B çizimini İŞÇİ üretiyor, sayfa yalnızca gösteriyor.** Aşama 7 (`cizimleri_uret`) ilk 10 adayın yapısını SVG olarak `site/cizimler/` altına yazıyor ve `veri.json` satırı kendi çizimini gösteriyor; sayı `config.SITE_CIZIM_SAYISI` tek kaynağında. Tarayıcıya **kimya kütüphanesi inmiyor** (RDKit tarayıcı sürümü ~5-10 MB olurdu ve CSP gevşerdi). SVG sayfaya **gömülmüyor**, `<img src="blob:">` ile gösteriliyor — gömülü SVG'nin içindeki betik çalışır, `<img>` içindeki çalışmaz; denemede pakete bilerek betikli SVG konuyor. Çizilemeyen molekülün sebebi satırda ve sayfada yazıyor; çizim hiç yoksa sebebi söyleniyor. Sayfa çizimin **düz şema** olduğunu (yerleştirme pozu DEĞİL) ve referans ilacın **aday olmadığını** yazıyor. **Testte gerçek kusur yakalandı:** ikinci koşumda önceki koşumun çizimleri klasörde kalıp pakete giriyordu; klasör artık her koşumda temizleniyor. **ÖLÇÜLDÜ uçtan uca:** gerçek EGFR çıktısı yerel Worker'a yüklendi, sayfa 10 çizimi gösterdi (altyazılar, kontrol etiketi, 375 px'te taşma yok, konsolda hata yok); **boyut: ham 155 kB, ZIP içinde ~22 kB**. `test_asama7.py` 285 → **306**, `test_is_kuyrugu.py` 386 → **405**, `sonuc_paketi.test.mjs` 19 → **25**. **Sitedeki beş örnek koşumda çizim YOK** — eklemek beş hedefin aşama 7'sini yeniden koşturmayı, ~0,9 MB dosyayı `docs/` altına koymayı ve `kapak.py`'ye bir satır eklemeyi gerektirir; **Arat'ın kararını bekliyor.** Ayrıntı: `DEVAM.md` §2.62.
- 24 Aralık 2026 — **A61/2 TAMAMLANDI: yayındaki beş örnek koşumda da yapı çizimleri var.** Beş hedefin (EGFR, VEGFR2, AChE, MAO-B, c-MET) aşama 7'si yeniden koştu, çizimler `docs/<hedef>/cizimler/` altına kondu ve tek sayfa yeniden üretildi: **50 çizim, 0,7 MB**. `src/sonuc_gorunumu.py`'ye `cizimler/` yol satırı eklendi; **olmasaydı elli resmin hepsi kırık çıkardı** ve sayfa çökmediği için ancak bakarak görülürdü. Üretim **WSL2'de** yapıldı: künyedeki "Koşum platformu" alanı sayfayı ÜRETEN makineyi yazıyor ve Windows'ta üretmek yayındaki doğru kaydı (`WSL2`) sessizce `Windows` yapacaktı — asıl kusur, aşama 0 özeti yoksa bu alanın üretim makinesine düşmesi (ayrı madde hak ediyor). **Yolda yanlış bir cümle yakalandı ve kaldırıldı:** aşama 7'nin şeridi "ÖNİZLEME: bu yol henüz uçtan uca denenmedi" diyordu; 24 Aralık'ta yol baştan sona koştuğu için cümle yanlıştı ve sayfalar yeniden üretilmediği için yanlış hâli yayına çıkmamıştı — bu üretimle sessizce çıkacaktı. Şerit artık denenme durumu hakkında iddia taşımıyor (ölçüm tek yerde: `hesapla.html`), geri dönüşü engelleyen denetim kondu. Yayınlanan sayfalarda ayrıca üretim tarihi ve A56'nın şerit düğmesi (artık doğrudan Colab'a değil siteye gidiyor) güncellendi; **hiçbir sayı değişmedi.** ÖLÇÜLDÜ: tarayıcıda 50 çizimin hepsi yüklendi, kırık resim yok; `#met` seçilince yalnızca o hedefin 10 çizimi görünüyor ve ilk kart kendi kontrolünü "referans ilaç (aday değil)" diye işaretliyor; 375 px'te taşma yok. `test_tek_sayfa.py` 122 → **128**, `test_asama7.py` 306 → **307**, tam paket **32 süit, 3492 denetim, 0 kaldı**. Ayrıntı: `DEVAM.md` §2.62.
- 24 Aralık 2026 — **A61'in (4)'ünden KART GÖRÜNÜMÜ YAPILDI: ilk 10 aday için çizim + sayılar + etiketler.** Aday tablosunda 40 sütun var ve ilk adayları okumak için sağa kaydırmak gerekiyordu; artık her adayın kartında yapı çizimi, beş sayı (konsensüs, tahmini pAktivite, Vina, referanstan fark, BBB), filtre etiketleri, ADMET uyarıları ve yan hedef durumu var. Hem sonuç ekranında hem yayındaki beş örnek koşumda; A61/2'nin çizim galerisi kartın içine girdi. **Kart tablonun YERİNE geçmiyor** ve bunu kendisi söylüyor ("özetidir"). **Dürüstlük:** olmayan sayı "yok" diye yazılıyor; ADMET'te uyarı taşıyanlar tek tek, temizlerin sayısı; **ölçülmeyen uç nokta temiz sayılmıyor**; ekstrapolasyon söyleniyor; "yan hedef: ölçülmedi"nin ne demek OLMADIĞI bir kez yazıyor. **Tek kaynak:** sayı listesi `KART_SAYILARI` → pakete (`kart_sayilari`) yazılıp sayfaya gidiyor, başlık/ondalık `kolonlar`dan, **ADMET kademe sözcükleri** `admet_modelleri.KADEME_*` sabitlerinden (tarayıcı için katalogda); sayfa kademe sözcüğünü elle içermiyor ve katalog gelmezse sınıflandırmıyor. ÖLÇÜLDÜ: gerçek EGFR paketiyle 10 kart, konsolda hata yok, 375 px'te taşma yok; yayındaki tek sayfada AChE 10 kart, kırık resim yok. `test_asama7.py` 307 → **320**, `test_is_kuyrugu.py` 405 → **416**, `test_tek_sayfa.py` 128 → **131**, tam paket **32 süit, 3519 denetim, 0 kaldı**. 4. maddeden açık kalan: canlı adım şeması ve "örnek sonucu aç" düğmesi. Ayrıntı: `DEVAM.md` §2.63.
- 24 Aralık 2026 — **A61'in (4)'ü TAMAMLANDI: canlı adım şeması ve "örnek sonucu aç" düğmesi.** **Şema:** ilerleme çubuğunun üstünde sekiz aşama tek sırada (biten yeşil, süren mavi, sıradaki soluk) ve tek cümlelik özet; uzun adım listesi yerinde duruyor. Yeşil işaretin ne demek OLMADIĞI yazılı: işçi o aşamayı GEÇTİ, sonucun doğru olduğu değil. Aşama bildirilmediyse şema boş bırakılmıyor. Tek kaynak: kısa adlar `sade_adimlar.KISA_ADLAR`, aşama sayısı listenin uzunluğundan — sayfaya "8" yazılmadı. **Örnek düğmesi:** iş bırakmadan, bitmiş gerçek bir koşumun paketi kullanıcının kendi paketiyle AYNI kodla açılıyor; paketi `src/ornek_paket.py` işçinin kendi paketleme koduyla hazırlıyor; şerit hedefi ve tarihi paketin künyesinden okuyor, "bu senin koşumun değil" diyor, paketin şifresiz/herkese açık olduğunu ve kendi paketinin şifrelendiğini yazıyor; iş bırakılınca örnek kapanıyor ve kartın içi boşaltılıyor. **GERÇEK BİR GİZLİLİK KUSURU YAKALANDI:** gerçek paketin CSV'leri ve günlükleri koşumu yapan makinenin tam yollarını (kullanıcı adı dahil) taşıyor — 10 dosyada 191 yer, yayına çıkacaktı; üretici artık yalnızca mutlak yolları `<yol-gizlendi>` ile değiştiriyor, sayılara dokunmuyor ve sayfa bunu yazıyor. Kullanıcının kendi paketinde temizlik yok, gerekmiyor da. ÖLÇÜLDÜ: örnek 62 dosya/10 grafik/10 çizim/11 ham tablo açtı ve 10 kart çizdi; yerel Worker'da 4. aşama bildirilince şema 0–3 yeşil, 4 mavi, çubuk %55; 375 px'te taşma yok, konsolda hata yok. `test_is_kuyrugu.py` 416 → **450**. **A61'de yalnızca (3) 3B poz görüntüleyici açık kaldı ve Arat'ın kararını bekliyor.** Ayrıntı: `DEVAM.md` §2.64.
- 24 Aralık 2026 — **A61/3 KARARI (Arat):** 3B görüntüleyicinin ÖZELLİKLERİNİN HEPSİ ilk sürüme girer (3 poz + en iyisi belirtilmiş, referans bindirmesi, etkileşim çizgileri, kilit rezidü etiketi + cep yüzeyi, tablodan seçme, PNG/PDB/SDF dışa aktarma, dürüstlük kutusu). Tek kod oturumuna sığmazsa oturum ikiye bölünür (3a veri/paket, 3b görüntüleyici). Poz koordinatları değişmeden taşınır; paket büyümesi ölçülüp yazılacak, 3Dmol.js lisansı A35'te doğrulanacak. Bu kayıt kod içermez; uygulama kod oturumunda.
- 25 Aralık 2026 — **A69 KAPANDI: hangi testlerin koşacağını artık kullanıcı seçiyor (kapı, dokuz ADMET uç noktası, ilaç benzerliği etiketleri).** Yeni tek kaynak `src/testler.py`: bütün seçenekler, metinler, izin listesi ve bayraklar orada; uç noktalar `admet_modelleri.HEDEFLER`'den, etiketler `filtreler.kaynak_tablosu()`'ndan, kapı adları `config.kapi_adi_modla()`'dan geliyor — sayfaya tek bir ad elle yazılmadı. **Arat'ın üç kuralı uygulandı:** kapı da kapanabiliyor; kırmızı uyarı seçimin ÜSTÜNDE (dört maddesi kayıttan); bölüm `<details>` ile **varsayılan kapalı** ve başlığında "N ayar değiştirildi" rozeti var. **Varsayılan bugünkü davranış:** seçim yapmayan kullanıcı için tek bir bayrak bile üretilmiyor; alanı bilmeyen eski bir işçi onu yok sayar ve BÜTÜN testleri koşar (eksik değil, fazla ölçüm), bu yüzden iş biçiminin sürümü artmadı. **Dürüstlük:** kapatılan uç nokta `KAPATILDI (kullanıcı bu testi istemedi)` yazıyor, "uyarı yok" DEĞİL; "kullanıcı kapattı" ile "model tahmin edemedi" (`bakilmadi`) ayrı; sonuç sayfasının en üstünde (sekmelerin dışında) zorunlu şerit ve künyede "Bu koşumda kapalı olanlar" satırı var — **kayıt yoksa satır hiç çıkmıyor**, çünkü eski bir koşum için "hiçbiri" yazmak bilmediğimiz şeye güvence vermek olurdu. **ÖLÇÜLDÜ (EGFR, 40 molekül, aşama 2 dört kez koştu):** varsayılan kapı 26 molekül bırakıyor (%65), `--kapi yok` ile 40'ı da geçiyor (%100), `--kapi ilac_benzeri` ile 30 (%75) ve "beyne geçebilir iddiası taşımaz" uyarısı basılıyor, `--admet-uc dili` ile yalnızca DILI koştu (ROC-AUC 0,914) ve öteki sekiz uç nokta `KAPATILDI` yazdı, `--ilac-benzerligi-yok` ile ucuz etiketler boş kaldı ama **eleyen kolonlar yine hesaplandı** ve kapı yine 26 bıraktı. Sayfa gerçek tarayıcıda denendi (yerel sunucu): bölüm kapalı açılıyor, rozet 1/2/3 sayıyor, dört kapı seçeneği de kutuya bir kez yazılıyor. **YOL ÜSTÜNDE ÜÇ KUSUR, hepsi ölçümle bulundu:** (a) kapı kapalıyken huninin "kapı açık olsaydı N kalırdı" satırı **yanlış kapıdan** hesaplanıyordu (gerçek kapı 26, yazdığı 30); (b) "Ne olacak?" kutusunda aynı cümle iki kez çıkıyordu (metin hem kayıtta hem sayfada elle yazılıydı); (c) etiketler kapalıyken kutu hâlâ "hesaplanır" diyerek bir üstteki paragrafı yalanlıyordu. **BİLEREK YAPILMADI:** ucuz etiketler tek tek değil **grup** olarak kapanıyor (hiçbiri eleme yapmıyor, hepsi saniyeler içinde hesaplanıyor; tek tek kapatmanın kazancı yalnızca daha sade bir tablo olurdu) — Arat isterse açılır. Yeni süit `tests/test_testler.py` **124 denetim**; ilgili süitler yeniden koştu. Ayrıntı: A69 ve `DEVAM.md` §2.70.
- 25 Aralık 2026 — **A71'in ilk işi yapıldı: sayfa, YAPILMAYAN yan hedef ölçümünü yapılmış gibi göstermeyi bıraktı (madde AÇIK kaldı).** Önce ölçüldü: tek hedefli bir ağaçta (Colab işçisinin kurduğu ağacın aynısı) yan hedefler açıkken aşama 6 koşturuldu — `ache` ve `maob` "koşum yok" diye **atlandı**, 21 adayın **21'i** "yan hedefte hiç ölçülmedi" çıktı, işaretlenen aday 0. Sebep kusur değil tasarım: `capraz_hedef.py` yerleştirme yapmaz, iki ayrı koşumun bitmiş tablolarını birleştirir; işçi ise yalnızca ana hedefi koşturur. **Yanlış olan sayfaydı:** "Her ek hedef taramayı yaklaşık yarım saat uzatır" diyordu, yani kullanıcı süre ödeyeceğini ve sonuç alacağını sanıyordu (kusur 31/35 ailesi). O cümle kaldırıldı; yerine kırmızı bir kutu geldi: taramanın yerleştirme yapmadığı, bu yolda hiçbir şey ölçmediği (ölçüm tarihi ve 21/21 sayısıyla), süre de eklemediği ve gerçek ölçümün ne gerektirdiği (A21/a) yazılı. Metin tek kaynakta: `capraz_hedef.yan_hedef_durust_notlar()` → `docs/hesapla-hedefler.json` → sayfa; kayıt yoksa kutu hiç görünmüyor. "Ne olacak?" kutusu da artık o tek cümleyi gösteriyor. **İşçi**, yan hedefi AÇIKÇA seçen kullanıcıya da uyarıyı yazıyor — eskiden bu dalda hiçbir uyarı yoktu, yani tam da seçimini yapan kullanıcı hiçbir şey duymuyordu. Gerçek tarayıcıda doğrulandı: kutu dört maddesiyle çıkıyor, sayfanın kendi metninde o sayı kalmadı. `tests/test_capraz_hedef.py` 107 → **124**; `test_is_kuyrugu.py` 532, `test_asama7.py` 378, `test_tek_sayfa.py` 172, `test_konsensus.py` ve `test_testler.py` geçti. **A71 AÇIK:** asıl iş (A21/a doğrudan yerleştirme, ek analiz kaydı, "Ek analizler" sekmesi, zincirleme ek koşum) yapılmadı.
- 25 Aralık 2026 — **A68 KAPANDI: koşum hangi adımdan başlayıp hangisinde biteceğini kullanıcı seçiyor ("yalnız yerleştirme" dahil); imkânsız seçim koşum BAŞLAMADAN, hangi dosyanın eksik olduğu yazılarak reddediliyor.** (`src/adim_araligi.py` yeni, 117 kontrol.)
- 25 Aralık 2026 — **A70 KAPANDI: CNN yeniden skorlaması (GNINA) artık EK KOŞUM; ana koşum GPU istemiyor.** Aynı maddede: **D-MPNN (Chemprop) KULLANILMIYOR** — "yedek model" sözcüğü kalktı (denenip başarısız olunduğunu ima ediyordu), yayınlanan beş sayfadaki iki yanlış cümle 20 yerde düzeltildi, `BASLA.ipynb` GPU isteğini bıraktı ve ek koşum için `BASLA_GPU.ipynb` türetildi. Ana koşumun CNN'siz sıralaması silinmiyor, "Gelişmiş" altında KAPALI duruyor. Sunucu DEĞİŞMEDİ. (`src/ek_kosum.py` ve `src/model_motoru.py` yeni, 105 kontrol.) **PLIP maliyeti ve uçtan uca GPU koşumu ölçülmedi.**
- 25 Aralık 2026 — **A75 AÇILDI (A70 yapılırken ölçüldü):** sıralama sütunu `chemprop_pred` ve grafik `03_chemprop_parity.png` hâlâ o adı taşıyor. Yalan değil (gerçek dosya adları) ve sayfa aynı listede "bu bir D-MPNN DEĞİL" diyor, ama okuyan yanılabilir. **Yeniden adlandırma kararı Arat'ın.**
- 25 Aralık 2026 — **A71'in ASIL İŞİ YAPILDI (madde AÇIK kalıyor): A21(a) tamam, yan hedef taraması artık GERÇEK bir ölçüm.** Adaylar yan hedeflere doğrudan yerleştiriliyor (`src/yan_hedef_kosumu.py`, işlemci — GPU gerekmez); aşama 4 yeniden yazılmadı, alt süreç olarak çağrılıyor. Ölçüldü: eski yolda 20/20 aday "hiç ölçülmedi" çıkıyordu, şimdi 20/20 tam ölçülüyor ve dört durum ayrımı korunuyor. Ek analiz kaydı (ortam, sıralama etkisi, çalışma biçimi) ve **"Ek analizler" sekmesi** kuruldu; her seçenek yalnızca bir yerde yaşıyor ve sekmedeki değişiklik hem rozette hem "Ne olacak?" kutusunda görünüyor. **Açık kalanlar:** künye satırı, tek eksiksiz son dosya denetimi, elle yükleme yolu, ek koşum zinciri, "Gelişmiş" sekmesi, Colab'da uçtan uca deneme. (`tests/test_yan_hedef_olcumu.py` yeni, 98 kontrol.)
- 25 Aralık 2026 — **A71 ölçümü: aşama 6'nın girdileri denetlendi (maddenin istediği iş).** Aşama 6 yalnızca `docking_results.csv` ile KOŞUYOR ama konsensüsü üç bileşen yerine İKİ bileşenle kuruyor (`cmnpd_admet_full.csv` yoksa BBB bileşeni düşüyor). Maddenin korktuğu şey çıkmadı: indirilen zip `results/` klasörünü bütün taşıyor, yükleme yolu çalışır. Buna karşılık A68'in kapısı bu farkı söylemiyordu; `ASAMA_SONUCU_DEGISTIREN_GIRDILER` tablosu eklendi ve işçi artık "koşacak ama SONUÇ FARKLI olacak" diye uyarıyor (koşumu durdurmuyor).
- 25 Aralık 2026 — **KAPANDI (Arat gördü ve sordu): örnek sonuç paketindeki 2B çizimlerin HEPSİ bozuktu.** Sebep ölçüldü: `src/ornek_paket.py`'deki yol gizleme deseni (`[A-Za-z]:[\\/]`) yalnız Windows sürücü harfini değil, **her adresin `://` ayracını** da yakalıyordu — `http://www.w3.org/2000/svg` içinde `p://…` eşleşip geriye `htt<yol-gizlendi>` kalıyordu. SVG'nin ad alanı yok olunca tarayıcı resmi çizemiyor; sayfada kırık resim kutusu görünüyordu. Aynı kusur `site/index.html` ve `site/veri.json` içindeki bağlantıları da kırmıştı (191 gizlemenin 75'i yanlış eşleşmeydi). **Düzeltme:** desene iki koşul eklendi (sürücü harfi bir harf/rakamın ardından gelemez; `://` her zaman adrestir) ve `.svg` dokunulmayanlar listesine alındı — çizimleri RDKit üretiyor, içinde makine yolu yok. Paket yeniden üretildi: 10/10 çizim tarayıcıda yüklendi (320×240), kırık adres 0, **sızan mutlak yol 0** (gizlemenin asıl amacı duruyor). `tests/test_is_kuyrugu.py`'ye 8 yeni denetim eklendi.
- 25 Aralık 2026 — **A71 üçüncü iş: künye satırı, "Gelişmiş" sekmesi, "yerine yenisi geçti" işareti.** Künyeye Arat'ın onayladığı "Bu sonuç iki koşumda üretildi…" satırı geldi; satır ayrıca **ölçülen bir kusuru** kapattı — ek koşumda aşama 0 yeniden koştuğu için künyedeki "Koşum tarihi" sessizce ek koşumun tarihi oluyordu (ana koşum 2026-12-23 iken künye 2026-12-25 gösteriyordu). **"Tek, eksiksiz son dosya" ölçüldü:** ana koşumun zip'indeki 19 dosyanın 19'u ek koşumun zip'inde de var. A68 ve A69 seçenekleri "Gelişmiş" sekmesine taşındı; değişen ayarlar artık sayı olarak değil **adlarıyla**, "Şifreli gönder"e basılan yerdeki "Ne olacak?" kutusunda yazıyor. Ek koşum bırakılınca "Sonuçlar" sekmesi eski sonucu "yerine yenisi geçti" diye işaretliyor ama **silmiyor** (ek koşum bitmeyebilir). `tests/test_yan_hedef_olcumu.py` 98 → 144. **A71 hâlâ AÇIK:** elle yükleme yolu, ek koşum zinciri, yan hedefleri çoğaltmak (Arat'ın bilimsel kararı) ve Colab'da uçtan uca deneme.
- 25 Aralık 2026 — **A71 dördüncü iş: elle yükleme yolu ve ek koşum zinciri.** Defterde "ana koşumun sonuç zip'i" kutusu açıldı: 7 günü geçmiş bir iş ya da başka bilgisayarda indirilmiş bir sonuç için ek koşum artık sunucuya hiç gitmeden koşuyor; **dosya sunucuya yüklenmiyor.** Ölçüldü: gerçek örnek paketin 74 üyesinden 73'ü açıldı ve o dosyadan sürülebilen aşamalar 5-6-7 çıktı; yol kaçışı denemelerinin dördü de engellendi. **Zincirde bir kusur kapandı:** A70'te kart, iş bir ek koşumsa baştan gizleniyordu, yani zincir sayfadan hiç kurulamıyordu. Artık koşmuş analizler düşüyor, kalanlar teklif ediliyor; hepsi koştuysa kart sessizce kaybolmuyor. Ölçüldü: iş 2'nin devam paketi iş 1'inkinin her dosyasını taşıyor ve iş 3 (CNN) aşama 5'ten sürülebiliyor. `test_yan_hedef_olcumu.py` 144 → 193 (içinde uçtan uca kanıt: sunucu ulaşılmaz yapıldı, paket yine de açıldı). **A71'in kod işi bitti;** madde yalnızca Colab denemesi ve Arat'ın yan hedef kararı için açık.
- 25 Aralık 2026 — **A72 BİRİNCİ TUR: sitenin ikinci dili (İngilizce) kuruldu.** Arat üç kararı verdi: önce site + işçi mesajları; ilk açılış tarayıcının diline göre; İngilizceyi ben yazıyorum, o gözden geçirecek. Yeni `docs/dil.js` + `docs/dil-en.js` (163 anahtar) ve dil düğmesi tema seçicinin önünde. **Elle yazılan sayfanın tamamı çevrildi;** anahtarları `src/dil_anahtarlari.py` üretti (ikinci koşumda hiçbir şey değişmiyor). Cümle ortasındaki vurgular için parçalı metin yazıldı (72 blok) ve 13 `<label>`in sardığı form kutusu çeviride **yeniden kurulmuyor, ögenin kendisi** yerine konuyor — ölçüldü: kutu aynı öge kaldı, işareti korundu. Sekme adları çevriliyor ama **kimlik Türkçe kalıyor**, yoksa dil değişince açık sekme ve rozetler kaybolurdu. Dil adrese yazılmıyor (adresin '#' kısmı şifre anahtarını taşıyor) ve dosyalar `ORTAK_DOSYALAR`a eklendi, yoksa indirilen zip çevrimdışı açılınca düğme çalışmazdı. **Bu turda yazdığım iki kusur bulunup kapandı:** `uygula()` seçili dili güncellemiyordu ve tema etiketi sayfaya eklenmeden yazılıyordu (boş kalıyordu). **Çeviri kısmi ve sayfa bunu yazıyor:** İngilizce kipte ekranda 287 Türkçe parça kalıyor, hepsi betiklerin ürettiği metin; bir kutu bunları tek tek sayıyor. `test_dil.py` yeni: 81 denetim. **Arat'ın istediği üç tasarım aracı bu oturumda yüklü değildi;** kurulum kartı gösterildi, erişilebilirlik elle denetlendi.
- 25 Aralık 2026 — **A73 KAPANDI: siteye logo ve sekme simgesi kondu.** Arat üç geometrik taslağı da, benim üç bal porsuğu denememi de beğenmedi; sonunda B taslağı ile düz oturumun porsuk taslağını yan yana görüp **"B işareti"** dedi. Logo = deniz kabuğu spirali + altıgen çekirdek. Maskot yine bal porsuğu ama logo değil. Yeni `docs/simge.svg` (sekme) ve `docs/simge.js` (başlık işareti, dört sayfa kaynağına tek dosyadan). İşaret başlığın **önüne** konuyor, içine değil: `dil.js` çeviri yaparken başlığın metnini baştan yazıyor, içine konsaydı dil değişince silinirdi. Rengi `--mur`; yedi temada da ölçüldü. **Ölçülen engel:** güvenlik kuralı sayfanın kendi simgesini engelliyordu (`img-src blob:`), `'self'` eklendi. İkisi de `ORTAK_DOSYALAR`da. `test_simge.py` yeni: 37 denetim. **Kalan:** SVG sekme simgesinin tarayıcıda gerçekten çizildiği ölçülmedi, PNG yedeği yok. **Not:** bu iş sırasında başka bir oturum aynı klasörde A74'ü yapıyordu ve `62f2f29` bu işin bir kısmını kendi içine aldı; o commit'te depo kırıktı, bu commit kapatıyor.
- 26 Aralık 2026 — **A72 ikinci tur başladı: "Ne olacak?" kutusu İngilizce.** `hesapla.js`e `T("anahtar", "Türkçesi")` yardımcısı kondu; Türkçesi kodda duruyor ki eksik çeviri metni yok etmesin. Değerler `{ad}` ile giriyor, `${}` ile değil: yoksa cümle parçalara bölünür ve İngilizcede kelime sırası değiştirilemezdi. 31 anahtar çevrildi. Dil değişince kutu `onko-dil` olayında yeniden çiziliyor; ölçüldü, Türkçeye dönünce birebir aynı oluyor. **Sekme kimlikleri (`"Sonuçlar"`, `"Gelişmiş"`) ve adım adı karşılaştırması BİLEREK çevrilmedi** — çevrilselerdi açık sekme kaybolur, rozetler şaşar, süre tahmini çalışmazdı; `test_dil.py` bunu denetliyor. Kutuda kalan iki Türkçe parça katalogdan geliyor (henüz çevrilmedi) ve kapsam notu bunu yazıyor. `test_dil.py` 81 → 91 denetim.
- 26 Aralık 2026 — **A72 ikinci tur, ikinci dilim: kurulum ve koşum ekranı İngilizce.** `hesapla.js`te anahtara bağlı metin 31 → 107. İki tuzak çıktı ve ikisi de ölçümle bulundu: (1) `DURUM_METNI` dosya yüklenirken bir kez kurulan bir SABİTTİ, çeviriyi oraya koymak dili dondururdu — işleve çevrildi; (2) dil değişince yenilenmesi gereken kutular radyo düğmesi de yaratıyor, yani yeniden kurmak KULLANICININ SEÇİMİNİ sessizce sıfırlardı — "Ek analizler"de seçim kopyalanıp geri konuyor, kapı/ADMET kutusu ise hiç baştan kurulmuyor (çevrilecek tek satır ayrı işleve alındı). Tarayıcıda ölçüldü: kapı seçimi, ADMET kutusu ve ek analiz seçimi dil değişince korundu, Türkçeye dönüş birebir aynı. İngilizcede "1 lines" bozukluğu, sayıyı sona alan bir dizilişle giderildi. İki test daha düzeltildi (yine metnin satıra nasıl bölündüğünü sabitliyorlardı). `test_dil.py` 91 → 94 denetim.
- 26 Aralık 2026 — **A72 ikinci tur, üçüncü dilim: sonuç ekranı İngilizce.** `hesapla.js`te anahtara bağlı metin 107 → 247; künye tablosunun bütün etiketleri, ek koşum kartı, aday kartları, ADMET özet cümleleri, örnek paket şeridi, ham tablo ve "Nasıl çalışıyor" tablolarının başlıkları çevrildi. **Etiket çevriliyor, DEĞER çevrilmiyor:** künyenin sağ sütunu paketten geliyor ve olduğu gibi duruyor (tarayıcıda ölçüldü). Açılmış paketin dört ekranı da dil değişince yeniden çiziliyor; örnek şeridi için paketin boyutu saklandı, yoksa şerit tek dilde donardı. Kapsam notundan "adım listesi" ve "Ne olacak? kutusu" çıkarıldı: çevrilmiş bir bölümü eksik diye saymak sayfanın kendi durumu hakkında yanlış söz söylemesi olurdu. ALTI test daha düzeltildi; biri gerçek bir test kusuruydu: `test_is_kuyrugu.py` künye penceresini SABİT 4000 karakterle kesiyordu ve işlev uzayınca son satırlar pencerenin dışında kaldı — sayfada hiçbir şey eksik olmadığı hâlde dört denetim düştü. Pencere artık bir sonraki işlev tanımına kadar gidiyor. `test_dil.py` 94 → 98 denetim.
- 26 Aralık 2026 — **A72 ikinci tur, dördüncü dilim: yardımcı dosyaların hepsi.** `poz-bolum.js`, `hesapla-hedef.js`, `hesapla-dosya.js`, `hesapla-sifre.js`, `hesapla-sonuc.js` ve `hesapla-poz.js` çevrildi; sayfanın betikle yazdığı metin 247 → 323 anahtar. `T()` yardımcısı `docs/dil-metin.js`e taşındı: bu altı dosyayı `hesapla.js` çağırdığı için yardımcıyı ondan almaları dairesel bağımlılık olurdu. Yardımcı artık `window`ün kendisini de yokluyor — testler bu modülleri Node'da koşturuyor ve orada `window` tanımsız; iki test bu yüzden düştü (ölçüldü). 3B bölümü görüntüleyiciyi SIFIRLAMADAN yenileniyor: `hazirla`yı yeniden çağırmak kullanıcının açtığı molekülü kaybettirirdi, onun yerine yalnızca notları yazan `yazilari_yenile` eklendi. Bir anahtarda Türkçe harf bilerek kaldı: `paket.satirlar-yok` veri dosyasındaki alanın adını yazıyor, cümle değil. `test_dil.py` 98 → 108 denetim.
- 26 Aralık 2026 — **A72 dördüncü tur: kapak, sonuç sayfaları ve işçi mesajları İngilizce; çeviri işi bitti, Arat'ın gözden geçirmesi bekleniyor.** Önceki oturum kataloğu bitirip durdu, bu oturum kalanını yaptı. **Üretilen sayfalar:** yeni `src/sayfa_dili.py` kapağın ve beş sonuç sayfasının metnini kendiliğinden anahtarlıyor; anahtar metinden hesaplanıyor (yerinden değil), sayılar `{0}`, `{1}` olup `data-dil-s`te saklanıyor, yani 21 bileşik de 30 bileşik de tek çeviriyle gidiyor. Aynı özet işlevi `dil.js`te de var: betiğin yazdığı tablo hücreleri (ADMET uyarıları, "ölçülmedi", sayaç) tarayıcıda metinden çevriliyor. İngilizceler `src/sayfa_ingilizce.py`de (yaklaşık 230 metin + kalıptan üretilen 54 ADMET hücresi); sözlük `docs/dil-en-sayfa.js` (491 anahtar). **Tarayıcıda ölçüldü:** İngilizce kipte kapakta ve EGFR sonuç sayfasında ekranda Türkçe metin kalmadı, bağlantılar yerinde, sekme adları değişiyor, onay kutusu aynı öge kalıyor, Türkçeye dönüş çalışıyor, konsolda hata yok. **Ölçümle bulunup düzeltilen dört kusur:** künyenin İLK satırı anahtarsız kalıyordu (iç içe `div` aramasında dış eşleşme içtekini yutuyordu); renkli bir `span`ın içindeki bağlantı İngilizcede kaybolacaktı; yayındaki sonuç sayfalarındaki `sekme.js` A72'den eskiydi ve İngilizce sekme adını tanımıyordu (artık kopyalanıyor); harfsiz Türkçe ("YAPILMADI", "Aday") Türkçe harf aramasından kaçıyordu. Lisans paragrafı yeniden dizildi: CC bağlantısı kalın yazının dışına alındı, yoksa İngilizcede bağlantı düşerdi (metin aynı). **İşçi mesajları:** işçiye DOKUNULMADI. Yeni `src/isci_dili.py` işçinin kaynak kodundan 77 cümle kalıbını çıkarıyor, İngilizceleri `src/isci_ingilizce.py`de; sayfa gelen Türkçe cümleyi kalıpla eşleştirip değişken parçaları İngilizceye aynen koyuyor. Böylece eski işçi defteri ve eski sonuç paketleri de çevriliyor; işçide bir cümle değişirse yanlış çeviri yapışmaz, cümle Türkçe kalır ve test düşer. Kapsam notundan "katalog" ve "işçi cümleleri" çıkarıldı. **Testler:** yeni `tests/test_sayfa_dili.py` (38 denetim; Python ile tarayıcının aynı anahtarı hesapladığını Node ile sınıyor). `test_lisans.py` yayındaki sayfayı üreteçle birebir karşılaştırırken artık çeviri özniteliklerini çıkarıyor (metin aynı); `test_dil.py` kapsam denetimi güncellendi (143 denetim). `test_asama7.py`deki üç birebir arama da aynı şekilde öznitelikleri çıkararak arıyor. Tam paket: 42 paket, 4746 denetim, hepsi geçti.
- 26 Aralık 2026 — **A78 KAPANDI: dört figürlü tema baştan çizildi.** Arat eski hâlini yeterince detaylı, güzel ve etkileşimli bulmadı. Her sahne kendi dosyasına ayrıldı (`docs/sahne-<ad>.js`), motor `docs/sahneler.js`te kaldı. **Gizlilik kararı:** dört dosya da herkese iniyor, çünkü yalnız seçileni indirmek temayı sunucuya söylerdi. Metin sütunu artık ölçülüyor; yer yoksa sahne metnin arkasında değil sayfanın üstünde duruyor. Moleküller ilk hâlinde bu bilgisayarda 15 kareye düşüyordu, ölçülüp düzeltildi. `test_sahne.py` 241, `sahne_deneme.mjs` 90 denetim. **A79 açıldı** (telefonda sayfa yana taşıyor; eski kusur).
- 26 Aralık 2026 — **A80 KAPANDI: yeni logo sedefli kabuk.** Arat dört çizim arasından seçti. Başlık ve sekme logosu tek betikten üretiliyor (`src/simge_ciz.py`), renkleri temayla değişiyor, başlığın yanında duruyor. Yolda bulunan kusur da kapandı: yayındaki beş sonuç sayfasında hiç logo yoktu. `favicon.ico` ve iPhone simgesi eklendi. `test_simge.py` 37 → 70 denetim.
- 26 Aralık 2026 — **A79 KAPANDI: telefonda sayfa artık yana kaymıyor.** Örnek listesi ve 320 px'te grafikler taşıyordu; ikisi de düzeltildi.
- 26 Aralık 2026 — **A81, A82, A83 AÇILDI (düz oturum, kod yazılmadı; kaynak: `YENILIK_DENETIMI.md`).** Rakip araçlara bakarak çıkan eklemelerden üçü deftere alındı. **A81 (stereo):** kodda belirtilmemiş stereo merkezini sayan ya da pozun girdi stereosunu koruyup korumadığını denetleyen bir yer bulunamadı; önce kaç molekülü etkilediği ölçülecek, sonra etiket. **A82 (üçüncü skor, Vinardo):** karar Arat'ta ve Y3'ten sonra; koddan çıkan bulgu: konsensüsteki üç yerleştirme bileşeninden ikisi aynı GNINA ağından, ve Vinardo Vina ile çok korele çıkıp bağımsız kanıt katmayabilir, o yüzden önce ölçülecek. **A83 (künye):** denetim defterindeki "tek dosya yok" satırı YANLIŞTI, `site/veri.json` zaten makine okunur künye taşıyor; doğrulanmış tek boşluk `vina/gnina/obabel` için yalnızca dosya yolu yazılması, sürüm yazılmaması. ÖLÇÜLMEDİ: stereo sayımı, Vinardo'nun GNINA'daki varlığı ve süresi, künyedeki eksik alanların tamamı. Testler koşmadı (yalnız .md değişti).
- 26 Aralık 2026 — **AMAÇ NETLEŞTİ (düz oturum, kod yazılmadı; Arat'ın kendi sözü).** Arat aracı denizel kaynaklı moleküllerin TÜM kanserlerde ilaç olarak kullanımı için in silico hesaplama aracı olarak kurduğunu söyledi; denizel olmayan molekülleri ya da kanser dışı hastalıkları hesaplatmak isteyen kullanıcıları da mağdur etmek istemiyor. İlk hedef beyin kanseri (kan-beyin bariyeri kapısı sebebiyle) ve niyeti önce onu düzgün yapıp sonra diğerlerine geçmek. Bu A1 ve A19'daki "ileride başka kanserler ve hastalıklar" yönünü açıkça doğruluyor ve sıra koyuyor. **`CLAUDE.md`'deki "Başka hastalık niyeti yok" satırı bununla çelişiyordu, düzeltildi.** DEĞİŞMEYEN: A26 (kapak şimdilik başka hastalık gibi görünmesin) ve `DEVAM.md` AMAÇ paragrafı ("şimdilik niyet değil" ifadesi sıra anlamında hâlâ doğru). Yeni iş çıkmadı; yalnızca kayıt.
- 26 Aralık 2026 — **A81 (stereo) ve A83 (künye) KOD İŞİ BİTTİ; ikisinde de geriye yalnızca Arat'ın kararı kaldı.** **A81:** önce ölçüldü — 4206 molekülün **1319'unda (%31,36)** en az bir belirtilmemiş stereo ögesi var (3693 atom merkezi, 51 çift bağ), yani kütüphanenin üçte biri; madde etiket düzeyinde kapanmadı. Üç şey kondu: molekül başına stereo sayısı (`common.stereo_durumu`, `descriptors()` üzerinden aşama 1-3 tablolarına), ligand defterinde `stereo_notu` sütunu, ve pozun girdi stereosunu koruyup korumadığını denetleyen `poz_stereo_denetimi` (aşama 4 + sitedeki her poz). **Hepsi ETİKET, hiçbiri KAPI: tek molekül elenmiyor.** "Bakılamadı" (-1) ile "bakıldı, temiz" (0) ayrı yazılıyor. Poz denetimi de ölçüldü: beş yayın koşumunun 104 + 312 pozunda **0 poz değişti**, yani yol stereoyu koruyor — denetim bir nöbetçi. Kendi yazdığım iki kusuru kendi testim yakaladı (ilk-10'a giren ligandın poz stereosu yazılmıyordu; boş hücre NaN geldiği için "bakılmadı" yerine boş kalıyordu). **A83:** künye alan alan tarandı; maddedeki iki "bakılmadı" kalemi (tohumlar, girdi dosyasının sha256'sı) aslında aşama özetlerinde kayıtlıymış, künye okumuyormuş — bağlandı. Gerçekten eksik olan ikisi yazıldı: `common.arac_surumu()` (gnina → aşama 5, obabel → aşama 4; sürümü aracı **kullanan** aşama yazıyor ki künye sayfayı üreten makineyi değil koşumu anlatsın) ve `common.depo_surumu()` (commit + çalışma ağacı temiz miydi, her özete `_depo` damgası). **Doğrulanmadı:** sürüm sondası vina/gnina/obabel ile denenemedi, bu makinede üçü de kurulu değil; mekanizma `git --version` ile doğrulandı. **Karar Arat'ta:** A81'de çoklu izomer koşumu, A83'te commit/sha256/dosya adının sayfada da görünmesi (çeviri anahtarı mekanizmasını ve `docs/dil.js`i ilgilendiriyor). Yeni betik: `olcumler/a81_stereo_sayimi.py`. Testler: `test_asama45.py` 68 → 91, `test_defter.py` 69 → 84, `test_asama7.py` 382 → 399; sözlük 493 → 503 anahtar.
- 27 Aralık 2026 — **A67 KAPANDI: "0,30 sınırını biz uydurmadık, ölçtük" cümlesinin dayanağı artık sayfada yazıyor.** Sorun şuydu: sayfa sınırın ölçüldüğünü söylüyor ama dayanak olarak yalnızca eğitim setinin **kendi içindeki** yakınlığını gösteriyordu — o sayı eşiğin NEREDE durduğunu anlatır, eşiğin **HATAYA** karşılık geldiğini anlatmaz. Artık her koşum kendi ölçümünü yapıyor: `admet_modelleri.esik_basarisi()` sınav kümesini eğitim katlamasına yakınlığına göre ikiye ayırıyor ve ROC-AUC'yi iki yanda **ayrı** hesaplıyor; sonuç hem ADMET hem BBB model kartına, oradan künyeye, oradan da sayfaya giriyor. Fazladan model işi yok. **Sayı uydurulmuyor:** bir yanda 10'dan az molekül kalırsa ya da o yan tek sınıflıysa ROC-AUC `None` ve **sebebi** yazılı. **Hesap tek yerde:** BBB kartı aynı işlevi çağırıyor, kopyasını yazmıyor. Kart sürümleri 3 → 4 (eski kart sessizce kullanılmasın diye); yeniden eğitim veriyi tekrar indirmiyor ve tohum sabit olduğu için **aynı modeli** üretiyor, yani yayındaki sayılar değişmiyor. Sayfaya "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI" paragrafı, `hesapla` künyesine bir satır eklendi; ikisi de kayıtta yoksa **"bu koşumun kaydında yazmıyor"** diyor. **Doğrulandı:** P-gp baştan eğitildi, ölçüm betiğinin sayılarıyla birebir aynı çıktı (eşik altı 0,5364 / üstü 0,8968, tam 0,8846). Bilinen sınır (yeni değil, 25 Aralık'tan beri aynı): çeviri anahtarının içinde uç nokta adları düz metin geçiyor, yani kullanıcı bir kısmını kapatırsa cümle İngilizce sayfada Türkçe kalır — `docs/dil.js`i de ilgilendirdiği için A83'teki açık soruyla aynı aileye bırakıldı. Testler: `test_admet_etiket.py` 198 → 227, `test_asama7.py` 399 → 407; sözlük 503 → 505 anahtar.
- 27 Aralık 2026 — **A84 AÇILDI (düz oturum, kod yazılmadı; kaynak: `YENILIK_DENETIMI.md` Y12 ve D7).** Arat ana sayfanın içerik merkezine dönüşmesini istedi (Evrim Ağacı gibi ama moleküler biyoinformatikle sınırlı); araç "Molekülünü tara" düğmesiyle aynı sitede kalır. Madde ana sayfayı iki kapıya (Öğren, Molekülünü tara) böler, sonuç bölümlerini ayrı sayfaya taşır, yazı şablonu ve liste ister. Dört ayrıntı (bölüm adı, dil, kaynak/yapay zekâ satırı, sonuçların yeri) için varsayılan yazıldı; Arat ayrıca cevaplamadı. A33 ile çelişmiyor, gövdeyi sonuçtan içeriğe çeviriyor.
- 27 Aralık 2026, 05:10 — **A84 KAPSAMI NETLEŞTİ (düz oturum, kod yazılmadı).** Arat iki örnek site gösterdi (BioDockify blogu, TeachOpenCADD) ve içerik merkezinin kapsamını söyledi: OnkoSilico ile yakından uzaktan ilgili tüm biyolojik konular, sosyal medya hesaplarıyla, ufak bir Evrim Ağacı gibi; yakında başlanacak. A84'ün "İstek" bölümüne "Kapsam ve örnekler" satırı eklendi; örnekler ve alanın adı `YENILIK_DENETIMI.md` D8'de. Kod işinin sırası değişmedi.
- 27 Aralık 2026 — **SİTE HIZI: sayfanın ilk boyanmasını bekleten üç sözlük dosyası ertelendi; dil değişiminde üç paragrafı İngilizcede bırakan kusur bulundu ve düzeltildi.** Arat sitenin yavaş açıldığını söyledi; önce ÖLÇÜLDÜ. **Bulgu 1 (ana sebep):** her sayfa `<head>`inde ENGELLEYEN betikler vardı — `hesapla.html`de yedi tane, zincir 671 ms'de bitiyordu, yani sayfa o ana kadar hiç boyanamıyordu. Engelleyenlerin en büyüğü üç İngilizce SÖZLÜK dosyasıydı (`dil-en.js` + `dil-en-katalog.js` + `dil-en-sayfa.js` = 218 kB ham, 71,6 kB sıkıştırılmış) ve Türkçe okuyan kişi üçünü de hiç kullanmıyordu. Üçü de ERTELENDİ (`defer`): engelleyen dosya 7 → 4, engelleyen yük 96 → 24 kB. Davranış DEĞİŞMEDİ, çünkü sözlük yalnızca VERİ: `sozluk()` onu çeviri anında okuyor, çeviri de sayfa kurulunca (`DOMContentLoaded`) yapılıyor ve ertelenen betikler ondan ÖNCE çalışıyor. **`dil.js`, `tema.js` ve `simge.js` ERTELENMEDİ** — ilk ikisi `<html lang>`i ve tema sınıfını çizimden önce yazmak zorunda (`test_dil.py` bunu zaten tutuyordu; testin iddiası yeni duruma göre yeniden yazıldı ve sözlüklerin ertelendiğini denetleyen beş yeni kontrol eklendi). **Bulgu 2:** `uygula("tr")` İLK açılışta da bütün sayfayı geziyor ve her ögeye aynı Türkçe yazıyı geri koyuyordu; `sonuclar.html`de 2229 öge, masaüstünde ölçülen 42 ms ve bu süre sayfanın AÇILIŞINA biniyordu. Sayfanın HTML'i zaten Türkçe olduğu için ilk koşumda gezinti atlanıyor; İngilizceden Türkçeye DÖNÜŞTE gezinti sürüyor (`asil()` metni tembel sakladığı için hiçbir bilgi kaybolmuyor). **Bulgu 3 (gerçek kusur, hız işi değil):** dili İngilizce yapıp Türkçeye dönünce `sonuclar.html`de ÜÇ hedef tanıtımı (EGFR, VEGFR2, c-MET) İngilizce kalıyordu. Sebebi ölçülerek bulundu: `cevir()` her çağrıda `oge.children.length`e bakıp bloğun "parçalı" olup olmadığına karar veriyordu. İngilizce karşılık DÜZ METİN olunca `textContent` yazılıyor ve bloğun içindeki kaynak bağı sayfadan çıkıyordu; ikinci çağrıda çocuk kalmadığı için blok "parçasız" sanılıyor ve İNGİLİZCE metin "Türkçe aslı" diye kaydedilip geri yazılıyordu. Karar artık bir kez veriliyor (neyin saklandığına bakılarak). Tarayıcıda iki tam tur ölçüldü: 2229 ögenin hepsi geri dönüyor, 31 onay kutusunun işareti ve kimliği korunuyor. **Bulgu 4 (küçük):** beş hedef klasöründeki `dil-en.js` kopyaları kök dosyadan ESKİYDİ (27 Aralık'ta eklenen üç anahtar yok). Tazelendi; bugün görünür bir etkisi YOKTU, çünkü o anahtarlar yayındaki sayfalarda geçmiyor. **Ölçülüp DOKUNULMAYANLAR:** dört tema sahnesinin de herkese inmesi (gizlilik kararı, kodda yazılı), resimler zaten tembel yükleniyor, `JSON.parse` 1,2 ms, GitHub Pages her şeyi gzip'liyor ve önbellek süresini (10 dk) değiştiremiyoruz. **Arat'ın kararına bırakıldı:** `sonuclar.html` beş hedefi tek sayfada taşıdığı için 674 kB ham / 120 kB sıkıştırılmış ve 13.003 ögeli; ayırmak ya da hedefi istendiğinde yüklemek bir TASARIM kararı. Testler: tam paket koştu, 44 paket / 5243 denetim, hepsi geçti (`test_dil.py` 143 → 153).
- 27 Aralık 2026 — **Araç sayfasının en üstünde AÇIKTA kalan açıklama metni kaldırıldı; Google doğrulama etiketi giriş sayfasına kondu.** **Kusur:** aynı gün `docs/hesapla.html`e konan açıklama yorumu `<!--` ile AÇILMAMIŞ, yalnızca `-->` ile kapatılmıştı; sonuçta açıklamanın bütün metni sayfanın en üstünde, başlığın üzerinde, ziyaretçiye görünür hâlde yayına gitti. Arat ekran görüntüsüyle bildirdi. Yorum düzgün açıldı ve eski yanlış cümle ("ikisi de ertelenmeden") düzeltildi. **Hiçbir test bunu yakalamamıştı**, çünkü etiketler ve metin doğruydu; yanlış olan tek şey yorumun açılmamasıydı. `test_tek_sayfa.py`ye on dokuz yayın sayfasını tarayan iki yeni denetim eklendi: yorum işaretleri dengeli mi, ve `<head>` içinde etiket dışında yazı kalıyor mu (173 → 212 denetim). **Google:** Arat Search Console'da mülkü açtı ve doğrulama etiketini verdi; etiket `src/site_seridi.py`de tek yerde duruyor ve YALNIZ giriş sayfasına yazılıyor (mülk `https://onkosilico.me/` olarak doğrulanıyor). Belirteç gizli değil, parola değil; ama DÜŞERSE Google mülkü "doğrulanmamış" sayar, site haritası düşer ve dizine ekleme istekleri sessizce çalışmaz, o yüzden `test_ana_sayfa.py` üç denetimle tutuyor (111 → 114). **Arat'ın kararı:** sonuçlar sayfası BÖLÜNMEYECEK, beş hedef tek sayfada kalıyor. Tam paket: 44 paket, 5285 denetim, hepsi geçti.
- 27 Aralık 2026 — **Araç sayfası artık aramaya AÇIK; depo sayfasında site adresi görünüyor.** Arat Google Search Console'da mülkü doğruladı, site haritasını gönderdi ve dizine ekleme istedi. Ardından iki iş: **(1)** `docs/hesapla.html`de duran "beni listeleme" satırı kaldırıldı (Arat'ın kararı: araç sitenin asıl işi, aramada çıkmalı). Site haritası kodu zaten kararı sayfanın kendisine bırakıyordu, o yüzden sayfa haritaya KENDİLİĞİNDEN girdi: 8 → 9 adres. Sayfanın arama özeti (`description`), `canonical` ve paylaşım etiketleri yoktu, eklendi; bunlar öteki sayfalarda `site_seridi.seo()`den geliyor ama bu sayfa elle yazıldığı için orada unutulabilirdi, `test_ana_sayfa.py` üç denetimle tutuyor (114 → 117). **Yolda bir tuzak çıktı ve ölçümle görüldü:** satırı kaldırırken yerine konan açıklama yorumu etiketin kendisini ÖRNEK olarak içeriyordu; `aranabilir()` sayfanın ham metnine baktığı için yorumun içindekini de saydı ve sayfa yine haritaya girmedi. Yorum, etiketi yazmadan anlatacak şekilde değiştirildi ve bu uyarı yorumun içine kondu. **(2)** GitHub deposunun "Website" alanı BOŞTU; `https://onkosilico.me` yazıldı, depo sayfasında göründüğü doğrulandı. Site zaten GitHub'daydı (Pages, `main` dalı `/docs` klasörü, özel alan adı, HTTPS zorunlu); eksik olan tek şey depo sayfasındaki görünür bağdı. **Yapılmadı:** araç sayfasının başlığında "(önizleme)" yazıyor ve Google'da görünecek yazı budur; değiştirmek içerik kararı, Arat'a bırakıldı. Tam paket: 44 paket, 5288 denetim, hepsi geçti.
- 28 Aralık 2026 — **Giriş sayfasındaki büyük kabuk telefonda artık bütün görünüyor (A85).** Arat ekran görüntüsüyle bildirdi: alt yarısı ve sağ ucu kesikti. Sebep `docs/site.css` içindeki dar ekran kuralıydı (çizim kutusundan büyüktü, taşan kısım gizleniyordu). Telefonda kabuk başlığın üstünde bütün; tablet ve "masaüstü sitesi" görünümünde bilgisayardaki gibi yazının sağında; geniş ekran değişmedi. Koşan testler: `test_ana_sayfa` (117 → 119), `test_ogren`, `test_tema`, `test_simge`, dördü de geçti. TAM PAKET KOŞULMADI (yalnız biçim dosyası değişti).
- 28 Aralık 2026 — **A84'ün kod işi kontrol edildi; A86 ve A87 AÇILDI (düz oturum, kod yazılmadı).** Arat "yapılan değişiklikleri ve güncellemeleri bi kontrol et, bana yapılacak ne kaldı söyle" dedi. Bakılan: `A84_YAPILAN.md`, `A84_SORULAR.md`, `git diff --stat` (A84 commit'leri), beş yazı ve üretilmiş sayfaları, `sitemap.xml`, `robots.txt`, eski adres yönlendirmesi (`docs/egfr/index.html`), `hesapla.html`/`sunucu.json` değişikliği. GitHub'daki son commit (A85) yerel kopyaya çekildi. **Sonuç:** aşamalar 1-5 yapılmış, yayında; `test_ogren` (80) ve `test_ana_sayfa` (119) bu oturumda koşuldu ve geçti; tam paket KOŞULMADI. **Kusurlar:** (1) beş yazıda hiç görsel yok, **A86** açıldı, görev dosyası `A86_GORSEL_GOREVI.md`; (2) VEGFR2 sayfası eski Veber metniyle, **A87** açıldı; (3) `A84_YAPILAN.md` ile `A84_SORULAR.md` araç sayfasının aramaya açıldığını yazmıyor (Arat'ın 27 Aralık kararı), eskidir; (4) soru 3 açık. Yeni gerçek: yayındaki EGFR örneği 200 moleküllük koşum (A86'da ayrıntı). Kök dizinde commit edilmemiş, bu oturumun olmayan dosyalar duruyor (`A73_LOGO_TASLAK.svg`, `Claude outputs/`, üç `*.pdbqt`, `a7_cikti_konsol.txt`).
- 28 Aralık 2026, 06:06 — **Arat kararlarını verdi (düz oturum, kod yazılmadı): site tamamen İngilizce de olacak (A88), bundan sonra her yazıda görsel olacak, A84'ün dört varsayılan kararı onaylandı, VEGFR2 problemi (A87) kod oturumunda hemen çözülecek, sosyal medya planı belli (Y12).** Yapılanlar: (1) beş yazının İngilizce çevirisi `yazilar/en/` altına taslak olarak yazıldı; `test_ogren` 80/80 geçti, beş dosya `yazi_oku` ile okundu; tam site üretimi (`kapak.py`) çevirilerle denenmedi. (2) `A86_GORSEL_GOREVI.md` güncellendi: görsel betiği iki dilli metin sözlüğü tutacak, yeni görsel eklemek kolay olacak. (3) A88 açıldı; A87 'kod oturumunda yapılacak' olarak işaretlendi. Not: Opus oturumu A86 dosyasının eski kopyasını almışsa güncel dosya yeniden verilmeli. Tam test paketi koşulmadı (yalnız `.md` ve taslak çeviri dosyaları eklendi).
