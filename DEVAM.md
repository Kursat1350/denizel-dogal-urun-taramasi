# DEVAM — yeni oturuma devir belgesi

**Tarih:** 9 Aralık 2026
**Proje:** hedefi seçilebilir denizel doğal ürün sanal tarama boru hattı
**Durum:** kod tamam ve testli; gerçek veriyle AŞAMA 1 koştu; tam koşum ve
yayın henüz yapılmadı.

---

## 0. YENİ OTURUMA NE GÖTÜRMELİSİN

Bu üç şeyi yeni oturuma ekle (dosya olarak at):

1. **`GBM_Marine_Screening_FIXED.zip`** — projenin tamamı, **45 dosya**
   (bu belge de içinde). Kodun tek güncel kopyası budur.
2. **`CMNPD-export.sdf`** ve **`CMNPD-export (1).sdf`** — senin indirdiğin
   bileşik kütüphanesi (ikisi birlikte 4269 bileşik). Bunlar zip'in içinde
   **yok**: hem 11.6 MB hem de CMNPD'nin yeniden dağıtım koşulları belirsiz.
3. **Bu dosya (`DEVAM.md`).**

> **ÇÖZÜLDÜ (9 Aralık 2026):** proje artık geçici klasörde değil. Kalıcı yeri:
> `C:\Users\Arat\Documents\denizel-tarama`. Zip buraya açıldı (45 dosya
> doğrulandı), `CMNPD-export.sdf` ve `CMNPD-export (1).sdf` dosyaları
> `input/` içine kopyalandı (11.1 MB). Oturum silinse bile dosyalar kalır.

### Yeni oturumda ilk mesaj olarak şunu yaz

> Bu projeye kaldığım yerden devam ediyoruz. Ekteki `GBM_Marine_Screening_FIXED.zip`
> dosyasını `<klasör yolu>` içine aç, `CMNPD-export.sdf` ve
> `CMNPD-export (1).sdf` dosyalarını da `input/` klasörüne koy. `DEVAM.md`
> dosyasındaki durumu oku ve "SIRADAKİ İŞLER" bölümünün 1. maddesinden
> devam et. Türkçe yaz, bir sınırı veya çalıştırmadığın bir şeyi asla
> gizlemeden söyle.

---

## 1. PROJE NE YAPIYOR

Bir hedef protein için denizel doğal ürün kütüphanesini tarayıp aday molekül
sıralaması üretiyor ve sonucu statik bir web sitesi olarak yayına hazırlıyor.

| Aşama | Dosya | İş |
|---|---|---|
| 0 | `src/00_setup.py` | paket/binary kurulumu ve doğrulama |
| 1 | `src/01_data_prep.py` | ChEMBL biyoaktivite + bileşik kütüphanesi standartlaştırma |
| 2 | `src/02_bbb_admet.py` | ön eleme kapısı (CNS hedefinde BBB, değilse Lipinski+Veber) |
| 3 | `src/03_dl_screening.py` | ML ön tarama (hedefin ChEMBL verisiyle eğitim) |
| 4 | `src/04_docking.py` | AutoDock Vina ile yerleştirme + redocking kontrolü |
| 5 | `src/05_rescoring.py` | GNINA (GPU) ile yeniden skorlama + PLIP etkileşimleri |
| 6 | `src/06_consensus_ranking.py` | konsensüs sıralama, ilk 10 aday |
| 7 | `src/07_yayinla.py` | statik site (`<hedef>/site/index.html`) |

Hepsini sırayla koşturan: `src/run_all.py`. Gradio arayüzü: `app/arayuz.py`.

**Hedef seçilebilir:** `--hedef <anahtar | CHEMBL../PDB | *.json>` ya da
`GBM_HEDEF` ortam değişkeni. Katalog: `egfr, vegfr2, braf, abl1, ache, maob,
cdk2, parp1, ca2` (9 Aralık 2026'da canlı ChEMBL + RCSB ile tek tek
doğrulandı). Ayrıntı: `HEDEFLER.md`.

Çıktılar hedef başına ayrı klasörde: `<proje kökü>/<hedef>/{interim,results,
models,docking,figures,logs,site}`. `input/` ve `bin/` paylaşılır.

---

## 2. GERÇEKTEN KOŞTURULAN / KOŞTURULMAYAN

### Koştu (gerçek veri)
* **AŞAMA 1'in kütüphane yarısı**, 9 Aralık 2026, Windows:
  `python src/01_data_prep.py --hedef egfr --skip-chembl`
  → 4268 kayıt okundu, **4206 molekül** standart kütüphaneye girdi,
  **1277 benzersiz Murcko iskeleti**.
  Çıktı: `egfr/interim/cmnpd_standardized.csv`
  Elenenler: `egfr/interim/cmnpd_standartlastirilamayan.csv` (62 kayıt;
  arsenik içeren bileşikler, `S1CSSC1` gibi değerlik sorunlu yapılar —
  kod hatası değil).
* **ChEMBL kimlik doğrulaması** (düz REST): EGFR/CHEMBL203 →
  "Epidermal growth factor receptor, Homo sapiens, SINGLE PROTEIN" doğrulandı.
* **Regresyon süiti:** 10 süit, **497 denetim, 0 başarısız**
  (`python tests/hepsini_kostur.py`).
  Kalıcı klasörde 9 Aralık 2026'da yeniden koştu: aynı sonuç (497/0).
  **Dikkat:** `test_baslatici.py` yalnızca proje kökünde bir `*.zip` varsa
  koşar; yoksa sessizce ATLANIR ve toplam 474 denetime düşer. Zip'i kökte
  tutmak (ya da koşumdan önce kopyalamak) gerekiyor — `.gitignore` zaten
  `*.zip` dışlıyor, yani depoya girmiyor.
* Ko-kristal ligand + zincir + kontrol türetmesi dört hedefte uçtan uca:
  VEGFR2/4ASD (sorafenib), MAO-B/2V5Z (safinamid), CDK2/1H1S, AChE/4EY7
  (donepezil).

### Koşmadı — sebebiyle
* **AŞAMA 1'in ChEMBL yarısı:** `chembl_webresource_client` bu Windows
  yorumlayıcısında kurulu değil. Kod hatası **değil**; gerçek kurulumda
  AŞAMA 0 bu paketi kuruyor.
* **AŞAMA 4 (docking) ve AŞAMA 5 (GNINA):** Vina ve GNINA yalnızca Linux
  x86-64 statik binary. Windows'ta hiç koşmaz → Codespaces / WSL2 / Colab.
* **AŞAMA 2, 3, 6, 7 gerçek veriyle koşmadı.** (7'nin künye/HTML mantığı
  141 denetimle sınanıyor ama gerçek sonuç tablosuyla üretilmedi.)
* **`yerel_kur.sh`: sözdizimi artık DENETLENDİ, davranışı değil.**
  9 Aralık 2026, Git kurulumuyla gelen Git Bash ile: `bash -n yerel_kur.sh`
  → **sözdizimi temiz**. Ama `-n` yalnızca ayrıştırma yapar: betiğin
  gerçekten doğru işi yaptığı **sınanmadı**, çünkü içindeki adımlar Linux
  araçlarına (apt, Vina/GNINA binary'leri) bağlı. Tam davranış sınaması
  Codespaces/WSL2'de olacak.
* **Hiçbir şey yayınlanmadı:** GitHub Pages, özel domain, Hugging Face
  Space — hiçbiri kurulmadı.

---

## 3. AÇIK ENGELLER

### 3.1 GitHub — ÇÖZÜLDÜ (9 Aralık 2026)
* Hesap: **Kursat1350** (Arat Ersin Çil).
* Depo: `https://github.com/Kursat1350/denizel-dogal-urun-taramasi` — artık **public**.
* **Push yapıldı.** Commit `560dc58`, **46 dosya** (45 proje dosyası +
  `.gitignore`), `1224a71..560dc58  main -> main`.
  Doğrulama: `git diff --name-status origin/main main` **boş** (uzak ağaç
  yerelle bayt-birebir aynı) ve GitHub API kök listesi 12 dosya + 4 klasör
  döndürüyor.
* **Nasıl çözüldü:** bağlantı "All repositories" olmasına rağmen private
  depoyu göremedi (bağlantının kendisinde sorun var). Kullanıcı depoyu
  **public** yaptı → okuma açıldı. Push ise API ile **değil**, yerel git ile
  yapıldı: `winget install Git.Git` (2.56.1.2) + Git Credential Manager ile
  tarayıcıdan tek seferlik GitHub girişi (kullanıcı yaptı).
  Neden API değil: 862 KB'lık 45 dosyanın içeriğini modelin yeniden yazması
  sessiz bozulma riski taşıyordu; git bayt-birebir gönderir.
* **Commit kimliği:** `Kursat1350 <359319406+Kursat1350@users.noreply.github.com>`
  — depo public olduğu için gerçek e-posta adresi bilerek kullanılmadı.
* `core.autocrlf=false` (depo yereli) — satır sonları olduğu gibi gitti.
* **Kalan kusur:** `plugin:github:github` bağlantısı hâlâ bağlanamıyor
  ("Authorization header is badly formatted"). Artık push'u engellemiyor,
  ama Claude'un GitHub araçlarının bir kısmı bu yüzden kullanılamıyor.
* **Tarihsel kayıt (artık geçerli değil):** depo private'ken bağlantı
  `404 Not Found`, `create_repository` ise `403 Resource not accessible by
  integration` veriyordu. "All repositories" ayarı yapılmış olmasına rağmen
  düzelmedi; bu yüzden depo public'e çevrildi.

### 3.1b Yerel git/bash durumu (9 Aralık 2026)
* `git`: **kurulu** → `C:\Program Files\Git\cmd\git.exe` (2.56.1.2).
* `bash`: **kurulu** (Git Bash ile geldi) →
  `C:\Program Files\Git\bin\bash.exe` (GNU bash 5.3.20, Cygwin).
  Bu, "bu makinede bash yok" engelini kaldırdı.
* `gh` (GitHub CLI): hâlâ kurulu **değil**; gerekmedi.
* Depo `C:\Users\Arat\Documents\denizel-tarama` içinde başlatıldı; `origin`
  GitHub deposuna bakıyor, `main` izleniyor. Kimlik Windows Credential
  Manager'da saklandı → sonraki push'larda tarayıcı açılmaz.

### 3.2 Push edilen dosyalar — TAMAM
Tek commit (`560dc58`) ile 46 dosya gitti: `.gitignore` + 8 kök belge +
`src/` (12) + `app/` (5) + `tests/` (14) + `notebooks/` (2) + başlatıcılar.

**Depoya GİRMEYENLER** (`.gitignore` yazıldı ve çalıştığı doğrulandı —
`git status --ignored` bunları dışarıda gösteriyor):
```
input/            # CMNPD verisi — 11.6 MB, yeniden dağıtım koşulları belirsiz
egfr/ vegfr2/ ... # hedef çıktı klasörleri
__pycache__/ .venv/ tests/_son_kosu/ *.zip
```

---

## 4. SIRADAKİ İŞLER (sırayla)

1. ~~**GitHub deposuna erişimi ver ve 45 dosyayı push et.**~~ **BİTTİ**
   (9 Aralık 2026, commit `560dc58`, 46 dosya, doğrulandı — bkz. 3.1)
2. **Codespaces'te tam koşum.** Öğrenci paketi onaylandığında Codespaces
   saatleri geliyor; bu, senin bilgisayarına WSL2 kurma ihtiyacını tamamen
   ortadan kaldırıyor — Codespaces zaten Ubuntu.
   ```bash
   bash yerel_kur.sh --smoke     # once duman testi (az molekul, hizli)
   bash yerel_kur.sh             # tam kosum
   ```
   `input/` içine iki CMNPD dosyasını koymak gerekiyor (depoya girmedikleri
   için Codespaces'e elle yükleyeceksin).
   GPU olmadığı için AŞAMA 5 (GNINA) atlanır; Vina ile tam sonuç çıkar.
3. **Sonuç sitesini yayına al.** `<hedef>/site/` → GitHub Pages. Ziyaretçi
   linke girer, hiçbir şey indirmez, hesap açmaz. Depoyu public'e çevirmek
   ya da öğrenci paketinin Pro'su ile private Pages kullanmak gerekiyor.
   Komut: `python src/07_yayinla.py --colab-depo Kursat1350/denizel-dogal-urun-taramasi`
4. **Ücretsiz domain** (öğrenci paketi, Namecheap `.me`/`.tech`) → Pages'e
   özel alan adı bağla. Paylaştığın link `kullanici.github.io/...` değil
   kendi adresin olur.
5. **İsteğe bağlı: Hugging Face Spaces.** Ziyaretçinin *kendi molekülünü*
   deneyebilmesi için sunucuda hesaplama şart; tarayıcıda docking koşamaz.
   `app/Dockerfile` bunun için hazır (port 7860, `--acik`). Ücretsiz katman:
   GPU yok (GNINA çalışmaz), tek molekül 1–3 dk, 48 saatte uyur, kalıcı disk
   ücretli, ziyaretçinin girdiği SMILES sunucu günlüğüne düşer (sayfada
   yazmak gerekir). Tüm kütüphane taraması orada koşamaz.
6. **İsteğe bağlı: GNINA için GPU.** Öğrenci paketindeki Azure kredisiyle
   kısa süreli GPU makinesi. Zorunlu değil.

---

## 5. ORTAM BİLGİLERİ

* **Python:** `C:\Users\Arat\AppData\Local\Python\pythoncore-3.14-64\python.exe`
  (3.14.3). 9 Aralık 2026'da `importlib.util.find_spec` ile tek tek ölçüldü:
  * Kurulu: **rdkit, pandas, scikit-learn, scipy, tqdm, joblib**.
  * Kurulu **değil**: `chembl_webresource_client`, `meeko`, `gemmi`,
    `pdb2pqr`, `requests`, `chemprop`, `openbabel`, `plip`, `vina`, `gnina`.
  * **Düzeltme:** bu belgenin önceki sürümü meeko/gemmi/pdb2pqr'yi "kurulu"
    diye yazıyordu; **değiller**. Makinedeki ikinci yorumlayıcıda
    (`...\Programs\Python\Python314\python.exe`) da yok — orada rdkit bile
    yok, yani proje için o yorumlayıcı kullanılamaz.
  * Bunlar bugün hiçbir şeyi engellemiyor: meeko/gemmi/pdb2pqr yalnızca
    AŞAMA 4'ün yapı hazırlığında gerekiyor, AŞAMA 4 Windows'ta zaten
    koşmuyor (Vina binary'si yok). Kod `requests` kullanmıyor; ChEMBL kimlik
    doğrulaması stdlib `urllib` ile yapılıyor.
* **Kabuk:** Windows PowerShell 5.1. `&&` ve `||` yok (`;` + `if ($?)`
  kullan). `bash` yok.
* **Testler:** `python tests/hepsini_kostur.py` (tam) veya `--hizli`.
  Her süitin tam çıktısı `tests/_son_kosu/<süit>.log` dosyasına yazılır.
* **Hedef kökü:** `GBM_ROOT` ortam değişkeni proje kökünü belirler;
  `GBM_HEDEF` hedefi belirler.
* **PowerShell tuzağı:** `python -c` içine here-string ile kod geçirmek
  tırnakları bozuyor. Önemsiz olmayan yamalar için geçici bir `.py` dosyası
  yazıp `python -I <dosya>` ile koştur.

---

## 6. BU OTURUMDA YAPILAN İŞ (özet)

### Yapısal değişiklik: hedef artık parametre
EGFR'ye çakılı olan boru hattı genelleştirildi. `src/hedefler.py` (katalog +
çözümleyici), her aşamada `--hedef`, hedef başına klasör, CNS olmayan
hedefte BBB kapısının Lipinski+Veber+QED ile değişmesi. Yanlış hedefe
**sessizce** koşmaya karşı dört önlem: çalışma anında ChEMBL kimlik
doğrulaması (gen sembolü uyuşmazsa aşama durur), hedef başına klasör,
çözümleme önbelleğinde hedef imzası, her çıkarımın ekrana + özet JSON'a +
rapora yazılması.

### Düzeltilen gerçek kusurlar: 13
`DUZELTMELER.md` içinde tek tek, "ne bozuktu → ne yapıldı → nasıl
doğrulandı" biçiminde. Gerçek CMNPD verisiyle çıkan son üçü:
* **G1:** CMNPD'nin kimlik alanı `COMPOUND_ID` tanınmıyordu → 4269 molekülün
  hepsi `SDF_0`, `SDF_1`… oluyordu, hiçbir aşama hata vermiyordu.
* **G2:** SDF'nin 80 karakter sarması uzun SMILES'leri bölüyordu (159 kayıt)
  → 121 molekül boşuna eleniyordu. Düzeltmeden sonra 4085 → 4206.
* **G3:** okunamayan kayıt sessizce atlanıyordu; elenen moleküllerin
  kimlikleri hiçbir yere yazılmıyordu.

### Yeni test süitleri
* `tests/test_hedefler.py` — 80 denetim (katalog, çözümleyici, ko-kristal
  ligand/zincir seçimi, kapı değişimi, CLI).
* `tests/test_girdi_okuma.py` — 27 denetim (SDF kimlik alanları, satıra
  sarılmış SMILES, okunamayan kayıt sayımı, CSV/TSV/SMI/GZ/ZIP, dosya seçimi).

### Belgeler
`HEDEFLER.md` (yeni), `README.md`, `DUZELTMELER.md`, `YAYINLA.md`,
`ARAYUZ.md`, `WSL_KURULUM.md`, `DUMAN_TESTI.md`, `tests/README.md` güncel.

---

## 7. ÇALIŞMA TARZI TERCİHLERİ (yeni oturumda da geçerli)

* **Türkçe** yaz: kod yorumları, uyarılar, kullanıcıya dönük her metin.
* **Hiçbir sınırı gizleme.** Çalıştırılmayan bir şey için "çalışıyor" demek,
  bir sayıyı tahminle doldurmak, bir hatayı atlamak kabul edilmez. Neyin
  gerçekten koştuğunu, neyin koşmadığını ve nedenini her zaman söyle.
* Bir hatayı düzeltirken **neden bozuk olduğunu** koda yorum olarak yaz;
  aynı hatanın geri gelmesini engelleyen bir test ekle.
* Teslim: her önemli değişiklikten sonra zip'i yeniden paketle, temiz bir
  çıkarmayla doğrula, kullanıcıya gönder.
