# A86 — GÖRSEL GÖREVİ: "Öğren" yazılarının eksik görselleri (KOD OTURUMU İÇİN, kendi kendine yeten)

Hazırlayan: düz (sohbet) oturumu, 28 Aralık 2026. Karar sahibi: Arat.
Bu dosyayı oku; aşağıda "okuyabileceğin" diye sayılan dosyalar dışında projeyi gezme.
Önceki iş (A84, site iskeleti ve beş yazı) BİTTİ; bu görev onun devamı değil, yeni bir iş.

---

## 0. ÖNCE BUNU OKU: bu oturumun çalışma kuralları

1. İş: beş yayındaki yazıya **görsel yapmak ve yazılara görsel satırı eklemek.** Yazıların
   **kelimeleri değişmez.** Yeni bilimsel iddia eklenmez. Arat yazıları okuyup onayladı;
   görsellerin alt yazısı yalnızca "bu görsel ne, nereden, hangi koşum" bilgisini taşır.
2. `CLAUDE.md` oturum başında kendiliğinden yüklenir ve `DUZELTILECEKLER.md`, `DEVAM.md`,
   `YENILIK_DENETIMI.md` ile GitHub issue/PR listesini okumanı söyler. **Arat bunları bu
   oturumda bilerek atlatıyor:** o dosyaları ve GitHub listelerini OKUMA, AÇMA, DÜZENLEME.
   (`git status` ve `git log -5` serbest; başkasının commit edilmemiş değişikliğine dokunma.
   Kökteki `A73_LOGO_TASLAK.svg`, `Claude outputs/`, `olcumler/a7_cikti/*.pdbqt` senin değil;
   commit etme.)
3. **Okuyabileceğin dosyalar:**
   - `yazilar/*.md` (beş yayında yazı + `_SABLON.md` + `deneme.md`)
   - `src/ogren.py`, `src/site_seridi.py`, `docs/site.css`, `docs/temalar.css`, `docs/ogren/`
     (üretilmiş sayfalar), `tests/test_ogren.py`, `tests/README.md`, `A84_YAPILAN.md`
   - Görsel için gereken VERİ (yalnızca bir betikle sayı/koordinat okumak için; tabloyu,
     koşum çıktısını ekrana dökme, yalnızca görselin ihtiyacı olan sayıyı göster):
     `docs/egfr/veri.json`, `egfr/results/` (özellikle `redock_validation.json`,
     `docking_results.csv`, `cmnpd_admet_full.csv`), `egfr/logs/` (02 ve 04 özet dosyaları),
     `egfr/docking/` (`1M17.pdb`, `ligand_AQ4_crystal.sdf`, `grid_box.json`), `egfr/interim/`
     (yalnızca `cmnpd_standardized.csv`), `egfr/_yedek_tam_4206/results/`
   - Eşik sabitleri ve tanım için: `src/filtreler.py` ve `src/common.py` (yalnızca Lipinski
     sabitleri, özellik hesaplayan fonksiyon ve `rule_flags`; başka yerine girme)
   - Molekül çizim stilini görmek için: `src/` altında `cizimler` klasörünü yazan fonksiyonu
     `grep -rn "MolDraw2DSVG\|cizimler" src/` ile bul, yalnızca onu oku.
4. **Açma ve düzenleme:** `src/01_*` … `src/07_yayinla.py`, `docs/hesapla*.js`, `docs/hesapla.html`,
   `docs/poz-bolum.js`, `docs/sahne-*.js`, `docs/sunucu.json`, `docs/<hedef>/sonuc.html` (okumak
   serbest değil; dosya ADINA bakmak serbest), kökteki `.md` defterleri, `olcumler/`, `notebooks/`,
   `deneyler/`. Yeni bir koşum YAPMA (docking, model eğitimi, GNINA): görseller MEVCUT
   dosyalardan çizilir.
5. Bir adımda yukarıdaki "açma" listesinden bir dosyayı açman ya da bilimsel bir karar vermen
   gerekirse **DUR**: o adımı bırak, soruyu `A86_SORULAR.md` dosyasına yaz (ne gerekiyor, neden,
   seçenekler, önerin), sonraki adıma geç. Karar gerektiren şeyi kendin seçme.
6. **Aşamalar birbirinden bağımsızdır** (F hariç). Bir aşama bir engele takılırsa (kütüphane
   kurulamıyor, araç yok, bir istek reddediliyor) o aşamayı bırak, nedenini `A86_SORULAR.md`'ye yaz,
   sıradakine geç. Yarım kalan hiçbir görsel yazıya eklenmez.
7. Bu görev doğası gereği kimya ve protein verisine dokunuyor: onaylı ilaçların yapıları ve
   yayımlanmış bir proteinin (PDB 1M17) üç boyutlu yapısı. Hepsi herkese açık ve bir eğitim
   sitesi için çiziliyor; tehlikeli bir madde, sentez ya da protokol yok ve yazılmayacak.
8. Arat yazılımcı değil. Bitirince ne yaptığını **sade Türkçeyle, hiçbir kısmı atlamadan** anlat
   (hangi görsel, hangi yazıda, veriyi nereden aldı, kullanıcı ne görecek). Eksik cümle kurma.

---

## 1. Amaç ve durum (ölçüldü, 28 Aralık)

`yazilar/` altındaki beş yayında yazının hiçbirinde görsel yok (`docs/ogren/*.html` içinde `<img>`
sıfır). Sebep: yazıları yazan oturum görsel üretmedi. Üretici (`src/ogren.py`) resmi zaten
destekliyor: yazıya `![açıklama](gorsel/dosya.svg "altyazı")` yazılır, `figure`/`figcaption`
çıkar. Resim yalnızca sitenin kendi dosyası olabilir (dış adres HATA), açıklama zorunlu,
dosya `docs/ogren/` altında yoksa üretim HATA verir.

Beş yazı: `denizden-gelen-ilaclar`, `hedef-protein-nedir`, `kan-beyin-bariyeri`,
`lipinski-veber-admet`, `docking-nedir`.

## 2. Arat'ın kararları (uygula)

1. Görseller **gerçek veriden** çizilir. Yapay zekâyla "molekül/protein resmi" ÜRETİLMEZ.
2. Dışarıdan resim/fotoğraf alınmaz (telif, dış istek). Fotoğraf gerekirse `A86_SORULAR.md`'ye yaz.
3. Her görselin alt yazısında üç şey bulunur: **ne olduğu, verinin kaynağı (veri tabanı/PDB/koşum),
   koşum tarihi ve örnek kütüphanenin büyüklüğü** (bkz. bölüm 3).
4. Yazı dili Türkçe; görsellerin içindeki yazı da Türkçe. Ondalık ayraç virgül (yazıdaki gibi:
   `1,48 Å`). Türkçe harfler (ş ğ ı İ ö ü ç) bozulmadan görünsün.
5. "Zorunlu" (Z) görseller önce. "İsteğe bağlı" (İ) şemaları Arat onaylamadı: Z bitince yap,
   **ayrı commit'te** yap ki Arat tek tek geri alabilsin.
6. Yazının metni, `son_gozden_gecirme` ve `ilk_yayin` tarihleri DEĞİŞMEZ.
7. **Site iki dilli olacak; yazı gövdeleri de İngilizceye çevrilecek (Arat, 28 Aralık; iş A88).**
   Bu yüzden görsellerin içindeki yazılar (eksen adları, etiketler, ilaç adları) kodun içine
   gömülü olmasın: `src/ogren_gorselleri.py` bir Türkçe ve bir İngilizce metin sözlüğü tutsun ve
   `--dil tr|en` alsın. Bu görevde depoya YALNIZ Türkçe çıktı girer (`docs/ogren/gorsel/`);
   İngilizce çıktıyı A88 üretecek. İngilizce metinleri şimdi sözlüğe yaz (ilaç adları: Cytarabine,
   Trabectedin, Eribulin, Halichondrin B; eksen adı örneği: "Vina binding score (kcal/mol)") ve
   `--dil en` ile bir kez hatasız koştuğunu göster; çıktıyı geçici klasöre yaz, depoya koyma.
   `yazilar/en/` altındaki İngilizce taslak dosyalara DOKUNMA, onları okuma da gerekmez.
8. **Bundan sonra yazılacak her yazıda görsel olacak (Arat'ın kuralı).** Betiği yeni görsel
   eklemek kolay olsun diye kur: her görsel kendi işlevi, hepsi tek bir kayıt listesinde.

## 3. Yayındaki EGFR örneğinin gerçek durumu (ölçüldü; alt yazıları buna göre yaz)

- Siteye konan EGFR sonucu **CMNPD'den 200 moleküllük bir örnek kütüphane** koşumudur
  (`egfr/interim/cmnpd_standardized.csv`: 200 molekül), koşum tarihi **2026-12-23**.
  Kan-beyin bariyeri kural kapısından 139, sonra yapay öğrenme eşiğinden 110 molekül geçti;
  sıralı tabloda 21 aday var. Hedef: EGFR kinaz alanı, PDB **1M17**, ortak kristaldeki
  ligand **AQ4**; redocking RMSD **1,480 Å**. Bu sayıları **betik koşum dosyalarından okur**,
  sen elle yazma; burada yalnızca kontrol için verildi.
- Tam boy (4206 molekül) koşumun yedeği `egfr/_yedek_tam_4206/` altında. Yazılardaki "bizim
  taradığımız liste" cümleleri CMNPD'ye gönderme yapıyor; yayındaki örnek ise 200 moleküllük. Bu
  yüzden **her alt yazı hangi koşumdan geldiğini açıkça söylesin** (ör. "CMNPD'den 200
  moleküllük örnek kütüphane, 23 Aralık 2026 koşumu"). Hangi dosyayı kullandığını ve moleküllerin
  sayısını `A86_YAPILAN.md`'ye yaz.
- Eski `docs/egfr/figures/*.png` dosyalarını olduğu gibi KULLANMA: başka bir koşumdan olabilir,
  sabit renkli, kısmen Türkçe harfsiz ("kutuphane"), başlıkları farklı. Yeniden çiz.

## 4. Teknik zemin

- **Klasör ve betik.** Görseller `docs/ogren/gorsel/` altına (klasörü sen aç). Üreten betik yeni
  `src/ogren_gorselleri.py` (depoya girer; tek komutla bütün görselleri yeniden üretsin; sayıları
  koşum dosyalarından okusun). `src/ogren.py` `docs/ogren/` içinde yalnızca `*.html`'leri siliyor
  (`uret` işlevi, ~satır 632); `gorsel/` klasörüne dokunmadığını DOĞRULA.
- **Biçim.** Grafik ve molekül yapıları **SVG** (küçük, keskin; metin Türkçe karakterli). 3B
  görüntü PNG (en çok 250 KB, genişlik ~1200 px). Her SVG'de `https://`/`http://` adresi
  bulunmaz (dış istek yok); `file://` ile açılınca görünür.
- **Tema sorunu (önemli).** `<img>` içindeki resim sayfanın CSS değişkenlerini göremez. Sitede
  sekiz tema var (açık, koyu, deniz, yılbaşı, molekül, gece, yüksek karşıtlık, cihaz ayarı).
  Görsel koyu temada beyaz bir kutu gibi parlamamalı, açıkta kaybolmamalı. Çözüm önerisi:
  görseli açık renkli bir **tuval kartı** içine koy, kart rengi temadan gelsin. `docs/temalar.css`
  içinde `--tuval`, `--kart`, `--kenar` değişkenleri var (adlarına bak, ne işe yaradıklarını oku);
  `docs/site.css` içinde `.govde figure img` kuralı var, `figcaption` de. **`site.css` içine
  sabit renk yazılamaz** (`tests/test_ana_sayfa.py` bunu denetliyor); renk gerekiyorsa değişkenden.
  Mevcut değişkenler yetmezse `temalar.css`'e TEK yeni değişken eklemek serbest (sekiz temanın
  hepsine; `tests/test_tema.py` geçmeli); bunu `A86_YAPILAN.md`'ye yaz.
- **Erişilebilirlik.** Her görselin `alt` metni resmin içeriğini anlatır (üretici zaten boş `alt`'ı
  reddediyor). Renkle anlatılan hiçbir şey yalnız renge dayanmasın (çizgi biçimi ya da yazı da olsun).
- **Satır sonu.** Yeni `.py` ve `.md` dosyaları LF. `yazilar/*.md` düzenlerken satır sonunu bozma
  (`python tests/satir_sonu_denetimi.py .`).

## 5. Görsel listesi ve aşamalar

(Z = zorunlu, İ = isteğe bağlı. Yazıda nereye gireceği bölüm başlığıyla verildi.)

**Aşama A — Altyapı.**
`docs/ogren/gorsel/` klasörü, `src/ogren_gorselleri.py` iskeleti, tema çözümü (bölüm 4),
`tests/test_ogren.py`'ye yeni denetimler: yazıda geçen her görsel dosyası var; `alt` dolu; dosya ≤ 300 KB;
SVG içinde dış adres yok; `gorsel/` klasöründe hiçbir yazının kullanmadığı dosya yok;
`src/ogren_gorselleri.py --dil en` geçici bir klasöre hatasız çıktı veriyor.

**Aşama B — Dört grafik (en az riskli; önce bunlar).**
- **Ş3.1 (Z) `kan-beyin-bariyeri.md`, "Bizim aracımız ne yapıyor?" bölümünün ilk paragrafından
  ("…eğitiliyor [7].") SONRA, "Tümör damarlarıyla ilgili olan VEGFR2'de…" paragrafından ÖNCE.** EGFR koşumunda bariyer kapısı hunisi: girdi → kural kapısı →
  yapay öğrenme eşiği (200 → 139 → 110). Sayılar ve eşik (`p ≥ 0,5` gibi) `egfr/logs/` altındaki 02.
  aşama özetinden okunur; elle yazma.
- **Ş4.1 (Z) `lipinski-veber-admet.md`, "Deniz molekülleri bu kurallara uyar mı?" bölümünde, ilk
  paragraftan SONRA.** Kütüphanedeki moleküllerin Lipinski dört özelliği (molekül ağırlığı, logP,
  hidrojen bağı veren, hidrojen bağı alan): dört küçük histogram, Lipinski sınırı çizgi olarak;
  yanında kaç molekülün kaç maddeyi aştığı (0, 1, 2 ve üstü). Sınırlar ve "kaç maddenin aşılmasına
  izin var" sayısı `src/filtreler.py`/`src/common.py` sabitlerinden okunur (kuralı yeniden yazma;
  okunan sınırlar yazıdaki 500 / 5 / 5 / 10 ile uyuşmalı, uyuşmazsa DUR ve yaz). **Çıkan sonuç
  yazıdaki "Çoğu uyar, bir bölümü uymaz" cümlesiyle çelişirse** (örneğin moleküllerin çoğu uymuyorsa)
  görseli YAZIYA EKLEME, sayıları `A86_SORULAR.md`'ye yaz: yazı Arat'ın onayladığı metin, onu
  görsel için değiştirmek bu oturumun işi değil. Özellikleri, boru hattının
  kendi hesabıyla aynı işlevle üret (aynı sonuç çıksın). Mümkünse `egfr/_yedek_tam_4206/results/`
  içindeki tam boy kütüphaneyi kullan (alt yazıda "4206 molekül" yazsın), yoksa 200'lük olanı;
  hangisini kullandığını `A86_YAPILAN.md`'ye yaz.
- **Ş5.1 (Z) `docking-nedir.md`, "Bilinen ilaçla karşılaştırmak" bölümünün ilk paragrafından
  ("Her taramaya…") SONRA.** EGFR
  adaylarının Vina skor dağılımı ve erlotinib (kontrol) skoru dikey çizgi olarak. Veri:
  `egfr/results/docking_results.csv`. **Yazıdaki "bizim ölçtüğümüz sayılar" kutusuyla aynı sayıları
  göstermeli** (erlotinib skoru, ondan iyi aday sayısı): kutu `src/ogren.py` içinde hangi alandan
  okuyorsa aynı alandan çiz, ya da iki yolu karşılaştıran bir denetim ekle. Eksi değerler "daha
  iyi" demek: eksene bu yönü yaz ("daha güçlü tutunma ←").
- **Ş5.2 (Z) `docking-nedir.md`, "Yöntemi nasıl denetliyoruz?" bölümünün SONUNDA.** Yeniden
  yerleştirme sınavı: ölçülen sapma (RMSD, `egfr/results/redock_validation.json`; yaklaşık 1,48 Å)
  ve yazıdaki 2 Å sınırı, yatay tek çubuk ya da çizgi. Sınırın değeri yazıdaki 2 Å ile aynı olmalı.

**Aşama C — Molekül yapıları (RDKit).**
- **Ş1.1 (Z) `denizden-gelen-ilaclar.md`, "Denizden gelen ilaçlardan beşi" tablosunun SONUNDAN
  sonra.** Dört molekülün iki boyutlu yapısı, 2×2: **sitarabin, trabektedin, eribulin, halikondrin B.**
  (Zikonotid bir peptit, brentuksimab vedotin bir antikor-ilaç bileşiği: çizilmez; alt yazıda
  neden yalnız dördü olduğu bir cümleyle yazılır.)
  - **SMILES ASLA bellekten yazılmaz.** ChEMBL (`https://www.ebi.ac.uk/chembl/api/data/molecule/search?q=`)
    ya da PubChem'den alınır, ChEMBL/PubChem numarası alt yazıya girer. İsim ve yapı eşleşmesini
    şöyle doğrula: RDKit'le hesaplanan molekül ağırlığı yazıdaki sayılarla uyuşsun (halikondrin B
    ≈ 1110, eribulin ≈ 730 g/mol; yazıda "yaklaşık" deniyor, %1 içinde olmalı). Uyuşmuyorsa ya da
    kaynağa ulaşılamıyorsa görseli yapma, `A86_SORULAR.md`'ye yaz.
  - Çizim stili projenin mevcut `cizimler/*.svg` stiliyle aynı olsun (bölüm 0, madde 3'teki
    `grep` ile işlevi bul). RDKit varsayılan Python ortamında YOK (`py -3` içinde `import rdkit`
    hata veriyor). Arat'ın makinesinde WSL2 ve conda var: önce orada ara (`wsl python3 -c "import
    rdkit"`, `conda env list`); bulunamazsa `pip install rdkit` ile kurmak serbest, ama yazdır
    (`A86_YAPILAN.md`).
  - Alt yazı: "Yapılar ChEMBL'den (numaralar), çizim RDKit ile. Sitarabin, süngerden çıkan molekülün
    kendisi değil, ona bakılarak yapılmış bir benzeridir." (Bu cümle yazıdaki anlatımla aynı;
    yeni bilgi değil. Başka bir iddia ekleme.)

**Aşama D — EGFR cebi (üç boyut).**
- **Ş2.1 (Z) `hedef-protein-nedir.md`, "Cep ne demek?" bölümünün ikinci paragrafından
  ("…kinaz bölgesi denir. Araştırmacılar 2002'de…") SONRA, "Cebinde bilinen bir ilaç duran bir
  yapı…" paragrafından ÖNCE.** EGFR kinaz alanı, cebinde erlotinib (kristal ligand AQ4)
  oturmuş hâlde. Veri: `egfr/docking/1M17.pdb` (yalnızca A zinciri) ve `ligand_AQ4_crystal.sdf`.
  Önce dosyanın kendi başlığında AQ4'ün adının ne olduğuna bak (`HETNAM`) ve yazıdaki
  "erlotinib" ile uyuştuğunu göster; uyuşmazsa DUR.
  - Gösterim: protein açık gri şerit (cartoon), cebi çevreleyen kalıntılar (ligandın ~4–5 Å
    çevresi) ince çubuk, ligand belirgin renkte çubuk. Görüntüdeki yazı en az olsun; açıklama
    alt yazıya. Arka plan düz açık renk (tuval kartı).
  - Çizim aracı: (1) PyMOL (Arat'ın ev klasöründe `.pymol` var, kurulu olabilir; `pymol -c`
    dene), (2) olmazsa sitenin kendi `docs/vendor/3Dmol.es6-min.js` dosyasıyla yerel bir sayfa
    açıp başsız tarayıcıyla ekran görüntüsü al (Playwright; Arat'ın makinesinde eklentisi var).
    İkisi de olmazsa görseli yapma, soruyu yaz.
  - Alt yazı: PDB kodu 1M17, kaynak makale (yazıdaki Stamos ve ark. 2002 kaynağı [4] — kaynak
    numarası alt yazıda `[4]` olarak yazılabilir), "cebin ve ligandın konumu deneyle çözülmüş
    yapıdan; bizim hesabımız değil".
  - Etkileşimli sürüm istenirse sitede zaten var: `sonuclar.html#egfr` içindeki 3B bölüm; alt
    yazıya bir cümle ve bağlantı koyabilirsin, yeni etkileşim yazma.

**Aşama E — İsteğe bağlı şemalar (İ; ayrı commit; Z bittikten sonra).**
Düz kutu-ok şemaları, SVG, Türkçe. **Molekül yapısı çizmezler** ve veri taşımazlar; alt yazıları
"Şema" kelimesiyle başlar, yani "gerçek veri değildir" açık olur.
- **Ş2.2 `hedef-protein-nedir.md`, "Örnek: EGFR" bölümünün ilk paragrafından sonra.** Dışarıdaki
  haberci protein → hücre zarındaki alıcı (EGFR) → içeride "çoğal" haberi; iki durum yan yana:
  sağlıklı doku (haber gerektiğinde) ve bazı tümörler (haber gereğinden fazla). Yazıdaki cümlelerle
  birebir aynı anlam; yeni iddia yok.
- **Ş3.2 `kan-beyin-bariyeri.md`, "Duvar nasıl kuruluyor?" bölümünün sonunda.** Kılcal damar duvarı:
  sıkı bağlı hücreler, içeri alan taşıyıcı, dışarı atan pompa (P-gp). Yalnızca yazıda anlatılanlar.
- **Ş4.2 `lipinski-veber-admet.md`, "ADMET: beş harf, beş soru" tablosunun sonunda.** Beş harfin
  "aracımızda bugün ne var" durumu: yazıdaki tabloyla satır satır AYNI (A: ayrı tahmin yok;
  D: beyne geçiş ve P-gp için tahmin var; M: beş CYP uyarısı; E: yok; T: kalp ritmi, karaciğer,
  mutasyon uyarısı). Durumlar renkle değil işaret + yazıyla gösterilsin. Tabloyu yeniden yazma;
  bu görsel tablonun görsel eşi.

**Aşama F — Yazılara ekleme ve üretim (A–E'den bitenler için).**
- Her yazıya görsel satırını ekle (başlık kuralları yukarıda). Metne başka dokunuş YOK.
- Siteyi üret: `py -3 -X utf8 src/kapak.py --cikti docs --kok docs`. Beş yazı sayfasının
  yeniden üretildiğini, dış istek olmadığını, hiçbir bağın kırılmadığını göster.
- Bakılacaklar (kendin ölç, yalnızca "bakmalıyım" diye bırakma): 320, 768 ve 1280 piksel
  genişlikte, **açık, koyu ve yüksek karşıtlık** temalarında her görselin taşmadığını ve okunduğunu;
  betik kapalıyken (görsel `<img>` olduğu için) görünmesini; `file://` ile açılışı.

## 6. Kabul ölçütleri (bitti demeden önce bunları göster)

- Yazılardaki görsel sayısı ve yerleri bu dosyadakiyle aynı; her görselin alt metni ve alt yazısı var.
- Hiçbir sayı elle yazılmamış: betik koşum dosyalarından okuyor; Ş5.1'deki sayılar sayfadaki
  "bizim ölçtüğümüz sayılar" kutusuyla aynı.
- Yapılar ve 1M17 görseli için kimlik doğrulamaları (molekül ağırlığı, `HETNAM`) yapıldı ve sonuçları
  `A86_YAPILAN.md`'de.
- Yeni dış istek yok; SVG'lerde `http` yok; her dosya ≤ 300 KB.
- `docs/hesapla.html`, `docs/sunucu.json`, `docs/<hedef>/sonuc.html`, `src/01_*`…`07_yayinla.py`
  değişmedi (`git diff --stat` ile göster).
- Yazıların kelimeleri ve tarihleri değişmedi (yazı dosyalarının `git diff`i yalnızca eklenen
  görsel satırlarını göstermeli).

## 7. Testler (Arat'ın kuralı)

- Her küçük değişiklikten sonra BÜTÜN paketi koşma; yalnızca dokunduğun yerin süitlerini koş.
  Bu iş için ilgili süitler: `tests/test_ogren.py` (şu an 80 kontrol, geçiyor), `tests/test_ana_sayfa.py`
  (119, geçiyor; `site.css` değişirse), `tests/test_tema.py` (`temalar.css` değişirse),
  `tests/satir_sonu_denetimi.py`.
- Yalnızca `.md` değişirse test koşma (ama `yazilar/*.md` değişince sayfa üretiminin hatasız
  çalıştığı için `test_ogren.py` ve üretim komutu koşar).
- Tam paketi **en fazla bir kez**, iş bitmiş, son commit'ten hemen önce:
  `python tests/hepsini_kostur.py` (~3 dakika).
- Komutlar proje kökünden: `py -3 -X utf8 tests\<test>.py .`.
- Koşmadığın şeyi "geçiyor" diye yazma; hangi süitin koştuğunu ve neyin koşmadığını söyle.

## 8. Bitirirken

- Aşama aşama commit et (ASCII, kısa mesaj). **Her yazıya görsel ekleme ayrı bir commit olsun**
  (beş yazı → beş commit) ve Aşama E'nin şemaları ayrı commit'ler olsun: Arat birini beğenmezse
  yalnızca onu geri alsın. Arat'ın kalıcı izni var: commit ve push için sormaya gerek yok.
  Bulut oturumunda push engelliyse ("Cowork blocked") yapma, Arat'a söyle.
- **Defterlere (`DUZELTILECEKLER.md`, `DEVAM.md`, `YENILIK_DENETIMI.md`) dokunma.** Onun yerine
  `A86_YAPILAN.md` yaz: hangi görsel yapıldı, hangi yazıya girdi, veriyi hangi dosyadan aldı, kaç
  molekül/aday, hangi doğrulamalar yapıldı, hangi süitler koştu ve geçti, hangileri koşmadı,
  yapılamayanlar ve nedenleri, `A86_SORULAR.md`'deki açık sorular. Düz oturum bunu defterlere işleyecek.
- Son mesajında Arat'a, her görseli gözle kontrol edebilmesi için hangi sayfayı açacağını söyle
  (`docs/ogren/<yazi>.html` ya da canlı adres).
