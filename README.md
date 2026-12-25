# OnkoSilico

**Denizel doğal ürün sanal tarama pipeline'ı** — <https://onkosilico.me>

> ### AMAÇ: önce glioblastoma
> OnkoSilico, **glioblastoma (bir beyin tümörü) için çalışan bir araç** olsun
> diye yazıldı. Katalogdaki **bütün** reseptörler, beyin tümörü çalışmak
> isteyen bir araştırmacının seçeceği reseptörlerdir; başka bir hastalığa
> ilaç aramak **şimdilik niyet değildir.** Bu paragraf buraya, kataloğa
> bakan birinin "demek Alzheimer de hedefmiş" diye yanlış anlamaması için
> yazıldı (açık iş A4; aynı yanlış anlama bir kez gerçekten oldu — A1).
>
> **Hedefin üç rolü olabilir.** Rol kataloğa YAZILI DEĞİLDİR, koşumdan önce
> **kullanıcı seçer** (kendi eklediği reseptör dahil):
> * **ana hedef** — ilaç aranan reseptör. Katalogta kaynaklı bir
>   glioblastoma gerekçesi olanlar: `egfr`, `vegfr2`, `met`, `pdgfra`,
>   `cdk4`, `cdk6`, `ca9`, `braf`, `parp1`.
> * **eşlik eden (telafi) hedef** — bir reseptör kapanınca devreye giren
>   öbür yol. Burada bir molekülün iki hedefe birden bağlanması **istenen**
>   sinyaldir.
> * **yan etki hedefi** — burada bağlanma **istenmeyen** sinyaldir. `ache`
>   (asetilkolinesteraz) ve `maob` kataloğa **yalnızca bunun için** girdi:
>   nörolojik yan etki kontrolü. Satırlarında "Alzheimer" / "Parkinson"
>   yazması, o hastalıklara ilaç arandığı anlamına **gelmez.**
>
> Hesap üç rolde de aynıdır; **fark niyettedir**, bu yüzden rolü kod değil
> kullanıcı söyler. Çok hedefli ölçüm pahalıdır ve **varsayılan olarak
> kapalıdır.**
>
> Kaynaklı bir glioblastoma gerekçesi bulunamayan hedefte bu **açıkça
> yazar** ("yöntem örneği olarak duruyor"); boş hücre bırakılmaz, hiçbir
> hedef sessizce ilgiliymiş gibi gösterilmez. Her hedefin rolü, **ön eleme
> kapısı** ve o kapının **neden** öyle seçildiği:
> `python src/hedefler.py --ayrintili` ve **[HEDEFLER.md](HEDEFLER.md)**.

> ### Ad değişikliği — 17 Aralık 2026
> Proje **OnkoSilico** adını aldı. Ortam değişkenleri `GBM_*` yerine
> `ONKO_*` (`ONKO_ROOT`, `ONKO_HEDEF`, …). **Eski adlar çalışmaya devam
> ediyor**, yalnızca bir kez uyarı basılıyor — kabuk profilinde ya da
> Colab hücresinde yazılı kalmış olabilir diye. Varsayılan proje klasörü
> de `~/GBM_Marine_Screening` yerine `~/OnkoSilico`; eski adlı klasörün
> durduğunu fark ederse pipeline bunu söylüyor ve klasörü **kendiliğinden
> taşımıyor**.



[![testler](https://github.com/Kursat1350/denizel-dogal-urun-taramasi/actions/workflows/testler.yml/badge.svg)](https://github.com/Kursat1350/denizel-dogal-urun-taramasi/actions/workflows/testler.yml)

> ### Hedef protein seçilebilir
> Pipeline artık yalnızca EGFR'ye karşı koşmuyor. Gömülü katalogda 14
> doğrulanmış hedef var (13'ünde klinik referans
> ilaç eşiği de var; `cdk2` bilerek eşiksiz), kendi hedefini de
> tanımlayabilirsin:
> ```bash
> python src/hedefler.py                      # katalog
> python src/run_all.py --hedef vegfr2        # baska bir reseptor
> python src/run_all.py --hedef hedefim.json  # kendi tanimin
> ```
> Varsayılan hedef değişmedi (EGFR / glioblastoma). Ayrıntı —
> kendi hedefini yazma, otomatik ligand seçimi, kapı değişimi, yanlış
> hedefe koşmayı engelleyen önlemler: **[HEDEFLER.md](HEDEFLER.md)**.

> ### Ana yol: site + kendi Colab'ın (A56, 23 Aralık 2026)
> Taramayı <https://onkosilico.me> sayfasında kurarsın (hedef, moleküller,
> ayarlar); hesaplama **senin kendi Google Colab hesabında** koşar.
> Molekülün **tarayıcında şifrelenir** ve anahtar sunucuya hiç gitmez.
> Sayfa sana bir **eşleştirme dizesi** verir; `notebooks/BASLA.ipynb`
> defterinde **tek hücreyi** çalıştırıp o dizeyi gizli kutuya yapıştırırsın.
> Yapıştırılacak kod, seçilecek zip ve istenen Drive izni yoktur.
> **ÖNİZLEME:** sunucu tarafı henüz dağıtılmadı ve bu yol uçtan uca
> denenmedi. Eski Gradio arayüzü (gradio.live) **artık kullanıcı yolunda
> değil**; kodu duruyor ama yalnızca kendi bilgisayarında çalıştırma
> seçeneği içindir (A32, şimdilik kapalı) — bkz. **[ARAYUZ.md](ARAYUZ.md)**.



> **Hemen denemek istiyorsan dosya indirmen gerekmiyor:** arayüzde
> *2. Hangi moleküllere bakalım? → Hazır deneme kütüphanesi kullan*
> bölümünden 10, 50, 250 ya da 1000 moleküllük bir küme seç. Bunlar
> CMNPD'den alınmış küçük alt kümelerdir ve iç içedirler (10'luk küme
> 50'liğin içindedir). **Bir sonuç değildirler** — boru hattını denemek
> ve süre ölçmek içindir.

> **CMNPD dosyasını buraya koy:** `/content/drive/MyDrive/OnkoSilico/input/` — [cmnpd.org](https://www.cmnpd.org/) → Downloads'tan indirdiğin tek dosya (`.sdf`, `.sdf.gz`, `.csv`, `.csv.gz`, `.tsv`, `.smi` veya `.zip`); SMILES kolonu otomatik bulunur.
>
> `input/` içinde başka tablolar da varsa (ör. `--external-admet` ile verilen ADMETlab çıktısı) dosya adında `cmnpd` geçen tercih edilir; `admet`, `swissadme`, `bbb_` gibi adlar kütüphane sayılmaz (`config.INPUT_EXCLUDE_PATTERNS`). Kesin olmak için: `python src/01_data_prep.py --input-file input/<dosya>`.

| | |
|---|---|
| Hedef | **Seçilebilir** — `--hedef <anahtar\|CHEMBL../PDB\|*.json>` ya da `ONKO_HEDEF` (bkz. [HEDEFLER.md](HEDEFLER.md)) |
| Varsayılan hedef | Glioblastoma (GBM) / insan EGFR kinaz alanı — ChEMBL `CHEMBL203`, PDB `1M17` (2.6 Å, tek zincir) |
| Varsayılan referans ligand | `AQ4` = Erlotinib (ko-kristal; redocking ve etkileşim referansı) |
| Gömülü katalog | `egfr`, `vegfr2`, `braf`, `abl1`, `ache`, `maob`, `cdk2`, `parp1`, `met`, `ca2`, `pdgfra`, `cdk6`, `cdk4`, `ca9` (14 hedef) |
| Bileşik kaynağı | CMNPD — denizel doğal ürünler |
| Ortam | Google Colab (T4 GPU) + Drive **veya** kendi makinen (WSL2/Linux, GPU'suz) |

> Çıktılar hedefin kendi klasörüne yazılır (`<hedef>/results/`,
> `<hedef>/docking/`, `<hedef>/site/` …), iki hedefin sonuçları
> birbirine karışmaz. Eski kurulumlarda EGFR'nin düz `results/` düzeni
> olduğu gibi korunur.

> ### GPU'n yoksa / Colab istemiyorsan
> Pipeline **GNINA'sız modda** kendi bilgisayarında koşar: AŞAMA 1–4 + PLIP
> etkileşim analizi + yayına hazır statik site. GPU gereken tek şey CNN
> yeniden skorlamasıdır ve o atlanabilir — sonuç raporunda bu **açıkça
> yazar**, sessizce atlanmış görünmez.
>
> ```bash
> bash yerel_kur.sh --smoke     # once duman testi
> bash yerel_kur.sh             # tam kosum
> ```
> Ayrıntı: **[WSL_KURULUM.md](WSL_KURULUM.md)**. Windows'ta doğrudan
> koşmaz (Vina Windows varlığı yayınlamıyor + sert zaman aşımı `fork`
> gerektiriyor); `00_setup.py` bunu açık bir hatayla söyler.

> ### Sonucu yayınlama
> AŞAMA 7 `site/` klasörünü üretir: tek dosyalık `index.html` (arama +
> kolon sıralaması tarayıcıda çalışır), `veri.json` ve grafikler.
> GitHub Pages'e koy — **trafik sınırı yoktur, çünkü sunucuda hesaplama
> yapılmaz.** Bu taramanın cevabı sonludur; canlı servis olarak sunmak
> yerine bir kez koşturup statik yayınlamak doğru biçimdir.

---


## 1. Kurulum (Drive'a yerleştirme)

```
/content/drive/MyDrive/OnkoSilico/
├── src/              <- bu paketteki .py dosyalarının TAMAMI buraya
├── input/            <- CMNPD dosyası buraya (hedeften bağımsız, paylaşılır)
├── bin/              <- vina / gnina (paylaşılır)
└── <hedef>/          <- her hedefin kendi klasörü (otomatik oluşur)
    └── interim/  results/  models/  docking/  figures/  logs/  site/
```

Not defterini aç: `notebooks/OnkoSilico_Colab.ipynb` → Colab'da `Runtime → Change runtime type → T4 GPU` → hücreleri sırayla çalıştır. İlk hücre `src/` dosyaları eksikse zip yükleme imkânı sunar.

Terminal/alternatif kullanım:

```bash
export ONKO_ROOT=/content/drive/MyDrive/OnkoSilico
python src/00_setup.py --install-deps     # paketler + Vina/GNINA binary
python src/run_all.py                     # 1 -> 7 tüm pipeline (AŞAMA 0 DAHİL DEĞİL)
python src/run_all.py --from 0            # 0 -> 7 (kurulum da dahil)
python src/run_all.py --smoke             # hızlı duman testi (~10-15 dk)
python src/run_all.py --from 4            # 4. aşamadan devam
python src/run_all.py --from 0 --gnina-yok  # GPU'suz: 1.9 GB indirme yok

python src/hedefler.py                    # gömülü hedef katalogu
python src/run_all.py --hedef vegfr2      # başka bir reseptör
export ONKO_HEDEF=vegfr2                   # bayrak geçilmeyen her yerde
```

`--gnina-yok` (ya da `ONKO_GNINA=0`) ne yapar: GNINA binary'si indirilmez, CNN
yeniden skorlama yapılmaz. **AŞAMA 5 atlanmaz** — PLIP etkileşim analizi salt
CPU'dur ve koşar. AŞAMA 6 konsensüsü mevcut bileşenlerle kurar, AŞAMA 7
yayınlanan sayfaya eksikliği sebebiyle birlikte yazar.

Binary'ler Drive'daki `bin/` altına indirilir → **sonraki oturumlarda yeniden indirilmez**.
Boyutlar: Vina ~4 MB, **GNINA ~1.91 GB** (Drive'da + Colab diskinde birer kopya; GNINA'sız modda hiç inmez).
İndirmeler `Content-Length` ve asgari boyutla doğrulanır; yarıda kesilen dosya önbellek sayılmaz, otomatik yeniden indirilir (`--force` ile elle zorlanabilir).

---

## 2. Dosya haritası

| Dosya | İş |
|---|---|
| `src/hedefler.py` | **Hedef katalogu ve çözümleyici** — `--hedef` bunun üzerinden çalışır (bkz. [HEDEFLER.md](HEDEFLER.md)) |
| `src/config.py` | Tüm ayarlar, yollar, eşikler, tohumlar (tek doğruluk kaynağı); hedefe göre yeniden bağlanır |
| `src/common.py` | Paylaşılan altyapı: dosya okuma, RDKit standartlaştırma, 3B gömme, tanımlayıcılar, CNS MPO, scaffold split, PDB/PDBQT ayrıştırma, Meeko köprüleri |
| `src/00_setup.py` | Vina 1.2.5 + GNINA 1.3 indirme, paket/GPU doğrulaması |
| `src/01_data_prep.py` | Hedefin ChEMBL kaydı (kimlik doğrulamalı) + CMNPD okuma + standartlaştırma (+ `--embed-all` ile 3B) |
| `src/02_bbb_admet.py` | **Docking öncesi** eleme: CNS hedefinde BBB/ADMET + CNS MPO + BBB sınıflandırıcısı, CNS olmayan hedefte ilaç-benzerliği + QED |
| `src/03_dl_screening.py` | Random Forest (Morgan) eğitimi (`scaffold_balanced`) + CMNPD skorlaması |
| `src/04_docking.py` | Hedef PDB hazırlığı, ko-kristal ligandtan grid merkezi, **redocking RMSD < 2 Å**, Vina docking |
| `src/05_rescoring.py` | GNINA CNN yeniden skorlama + PLIP/ProLIF etkileşim analizi |
| `src/06_consensus_ranking.py` | Z-score konsensüs → `top10_lead_candidates.csv` |
| `src/07_yayinla.py` | Statik yayın: `site/index.html` + `veri.json` + "kendi molekülünü dene" Colab şeridi |
| `YAYINLA.md` | Tek linkle yayınlama: GitHub Pages + Colab şeridi, 60 saniyelik kontrol listesi |
| `ornek_kutuphaneler/` | **Hazır deneme kümeleri** (10/50/250/1000 molekül, CMNPD'den; indirme gerekmez) |
| `BASLAT.py` | **Tek başlatıcı**: kurar ve arayüzü açar (`--kosum`, `--yalniz-kurulum` kipleri de onda) |
| `notebooks/BASLA.ipynb` | Siteden açılan **tek hücrelik** defter; sitede bırakılan şifreli işi alıp kullanıcının kendi Colab'ında koşturur (işçi) |
| `notebooks/KENDI_MOLEKULUNU_DENE.ipynb` | **İleri düzey:** aşamaları tek tek koşturmak isteyen ziyaretçi için |
| `notebooks/DEFTERDEN_KOSTUR.ipynb` | **Yedek yol:** web arayüzü açmadan, hücre içinde koşturur; işi aşama 1-4 / 5-7 diye bölüp GPU'yu yalnız gerektiği yerde kullanmayı da anlatır |
| `src/capraz_hedef.py` | **Çapraz hedef:** polifarmakoloji kesişimi + yan hedef (off-target) işaretlemesi (bkz. `ARAYUZ.md`) |
| `src/run_all.py` | Hepsini sırayla çalıştırır, süreleri raporlar |
| `app/arayuz.py` · `is_yoneticisi.py` · `sonuclar.py` | Tarayıcı arayüzü (bkz. `ARAYUZ.md`) |
| `tests/` | Regresyon testleri — boru hattını koşturmaz, kodun mantığını sınar (bkz. `tests/README.md`) |
| `yerel_kur.sh` | WSL2/Linux'ta tek komutla kurulum + GNINA'sız tam koşum |
| `WSL_KURULUM.md` | Kendi bilgisayarında koşturma rehberi (GPU gerekmez) |

Her aşama `logs/<asama>_summary.json` yazar: sayılar, metrikler, paket sürümleri, tohum, çıktı yolları. Tekrarlanabilirlik kaydı budur.

---

## 3. Aşamalar ve ekrana basılan doğrulama çıktıları

### Aşama 1 — Veri toplama ve standartlaştırma
* Hedefin ChEMBL kaydı (varsayılan `CHEMBL203`) → `IC50`, `Ki`, `Kd`; yalnızca `standard_relation = '='`, `nM`, binding assay (`assay_type=B`), geçerlilik notu temiz, potansiyel kopyalar atılmış.
* **İndirmeden önce kimlik doğrulaması:** ChEMBL'den hedefin tercih edilen adı, organizması ve gen sembolü okunur; gen sembolü hedef tanımıyla uyuşmazsa aşama **durur** (yanlış proteinin verisiyle model eğitmek hiçbir aşamanın fark etmeyeceği bir hatadır). PDB kaydı o hedefin çapraz referansları arasında değilse uyarı basılır.
* `pX = 9 − log10(nM)` (ChEMBL `pchembl_value` varsa o kullanılır).
* Aynı molekülün tekrarları medyanla birleşir; **> 1.5 log birim** çelişkili kayıt atılır. Ölçüm tipi önceliği **IC50 > Ki > Kd**.
* RDKit: `Cleanup` → `LargestFragmentChooser` (tuz/çözücü) → `Uncharger` (yük nötralizasyonu) → kanonik izomerik SMILES → tekrar temizliği. Element beyaz listesi `H,B,C,N,O,F,Si,P,S,Cl,Se,Br,I` (denizel NP'ler için Br/I/Se dahil), ağır atom 6–120.
* 3B: ETKDGv3 + MMFF94s (enerji minimumu konformer seçilir).
* **İndirme süresi:** `chembl_webresource_client`'ın sayfa boyutu (`Settings.MAX_LIMIT`) varsayılan olarak 20'dir; CHEMBL203'ün ~28 400 kaydı için bu 1400'den fazla HTTP isteği ve **~35 dakika** demektir. `config.CHEMBL_PAGE_SIZE = 1000` ile ölçülen süre **~6.5 dakika**. Ham kayıtlar `interim/chembl_CHEMBL203_activities_raw.csv`'ye önbelleklenir, sonraki çalıştırmalarda yeniden indirilmez (`--force-download` ile zorlanır).

**Doğrulama:** huni tablosu (her filtrede kalan kayıt), kaç SMILES standartlaştırılamadı, molekül sayısı, pActivity ort/std/min/maks, aktif sayısı, benzersiz Murcko iskeleti, ölçüm tipi dağılımı.

**Ölçülen değerler** (2026-12-06, gerçek ChEMBL): 28 371 ham kayıt → **9 877 benzersiz molekül**, 3 615 Murcko iskeleti, pActivity 6.94 ± 1.32 (4.00–11.00), 7 371 aktif, IC50 9 597 / Ki 187 / Kd 93.

### Aşama 2 — BBB / ADMET ön elemesi (docking'den ÖNCE)
* RDKit tanımlayıcıları + Lipinski + Veber + **CNS MPO (4 parametreli)**.
* **Açık kaynaklı BBB modeli:** B3DB (yoksa MoleculeNet BBBP) indirilir → Morgan sayım FP (r=2, 2048) + 8 tanımlayıcı → RandomForest → **iskelet tabanlı** 80/20 test → ROC-AUC / dengeli doğruluk / MCC yazdırılır → `models/bbb_rf.joblib` olarak saklanır.
* PAINS/Brenk yalnızca **bayrak**, filtre değil.
* Harici katman: `--external-admet input/admetlab3.csv` (SwissADME / ADMETlab 3.0 çıktısı `ext_*` kolonları olarak birleşir; eşleşme kanonik SMILES üzerinden).
* Çıktı: `bbb_filtered_cmnpd.csv` + 3B konformerli `bbb_filtered_cmnpd.sdf`.

**Doğrulama:** eleme hunisi + grafiği, geçen molekül sayısı ve geçiş oranı, geçenlerde MW/TPSA/MPO medyanları, BBB test ROC-AUC, 3B üretilen/başarısız sayısı.

> Çok az molekül geçerse (`config.BBB_MIN_KEEP`, varsayılan 300) birleşik skora göre tamamlama yapılır ve bu satırlar `pass_mode='tamamlama'` olarak **etiketlenir** — sessiz bir gevşetme yoktur.

### Aşama 3 — Aktivite tahmini (Random Forest, Morgan parmak izi)
* **Bu projede grafik sinir ağı (D-MPNN / Chemprop) KULLANILMIYOR** (Arat'ın kararı, 25 Aralık 2026). Aşama 3 Random Forest'ı Morgan parmak izi üzerinde eğitir; yayındaki beş koşum da aynı modelle yapıldı. Bu bir arıza ya da "yedeğe düşme" değil, projenin seçimidir.
* Bölme bu script içinde yapılır: **Bemis-Murcko `scaffold_balanced`**, 80/10/10, tohum 42; test seti bizim kontrolümüzde kalır, metrikler bağımsız hesaplanır.
* Küme boyutları **denetlenir**: herhangi bir küme `config.MIN_SPLIT_SIZE`'ın altına düşerse ya da iskelet örtüşmesi sıfır değilse aşama açık bir hatayla durur. Tek bir iskelet grubu eğitim bütçesinden büyükse (CHEMBL203'te kinazolin grubu) o grup zorunlu olarak train'e konur ve ekrana uyarı basılır — eskiden böyle bir grup doğrudan test setine düşüp train'i boşaltabiliyordu.
* Metrikler: RMSE, MAE, R², Pearson r, Spearman rho + parity grafiği.
* En iyi %10 (en çok 200, en az 20) aday Aşama 4'e geçer.

**Doğrulama:** her kümenin molekül/iskelet sayısı, **kümeler arası iskelet örtüşmesi = 0**, test metrikleri, skor dağılımı, docking'e aktarılan bileşik sayısı ve seçim eşiği.

> Çıktılardaki `model_backend` değeri `rf_morgan_fallback` olarak kalıyor: o dize beş yayın koşumunun kaydıdır ve geriye dönük karşılaştırmayı bozmamak için **değiştirilmedi**. Adlandırmadaki "fallback" sözcüğü bugün yanıltıcıdır — düşülen bir yedek yok, seçilen bir model var. Kullanıcıya görünen her yerde ad `src/model_motoru.py`'den okunuyor ve "Random Forest (Morgan parmak izi üzerinde)" diye yazılıyor.

### Aşama 4 — Hedef hazırlığı, redocking, docking
* `1M17` indirilir; su silinir, zincir A alınır, altLoc ≠ A atılır. Reseptörde korunan/atılan hetero rezidüler (yapısal Zn/Mg gibi kofaktörler, `config.KEEP_HETERO_RESNAMES`) **ekrana ve özete yazılır** — hiçbir şey sessizce atılmaz.
* `AQ4` ayrıştırılır → **grid merkezi = ağır atom ağırlık merkezi**, kutu yarı-kenarı = *bu merkezden* en uzak ligand atomuna mesafe + 5 Å (20–30 Å'a kırpılır) → `docking/grid_box.json`. Kutunun ligandı tam kapsadığı (`contains_ligand`) ve sınıra takılıp takılmadığı (`size_clamped`) doğrulanıp yazdırılır.
  *(Eskiden merkez ağırlık merkezinden, boyut ise min/max uzanımından hesaplanıyordu; iki referans örtüşmediği için asimetrik ligandlarda kutu ligandı kapsamayabiliyordu.)*
* Hidrojen: pdb2pqr + PROPKA (pH 7.4) → yoksa OpenBabel `-h -p 7.4`. PDBQT: Meeko → yoksa OpenBabel `-xr` + Gasteiger. Hangi aracın kullanıldığı yazdırılır.
* **Redocking:** `AQ4_ideal.sdf` şablonuyla bağ dereceleri atanır, ligand PDBQT'ye çevrilir, aynı kutuda `--exhaustiveness 32` ile dock edilir, **`rdMolAlign.CalcRMS`** (simetri düzeltmeli, **hizalama yapmayan**) ile kristal poza RMSD hesaplanır. `RMSD < 2.0 Å` değilse pipeline **durur** (`--continue-on-redock-fail` ile zorlanabilir).
* **Poz ↔ skor hizası:** `common.pdbqt_to_rdkit()` her Vina `MODEL` bloğunu tek tek çevirir ve dosyadaki sırayla **birebir hizalı** bir liste döndürür (çevrilemeyen poz = `None`). Böylece bir poz çevrilemediğinde skorlar kaymaz. En iyi poz çıktısı yalnızca `MODEL 1`'i kullanır; çevrilemezse ligand atlanır ve sayılır (`n_best_poses_unconvertible`).
* Adaylar + **Erlotinib kontrolü** aynı kutuda, tohum 42, paralel dock edilir. Ligand PDBQT önbelleği yanındaki `.smi` damgasıyla doğrulanır (girdi değişince bayat PDBQT kullanılmaz) ve dosya adına kimliğin kısa SHA-1'i eklenir (ad çakışması yok).

**Doğrulama:** silinen su atomu, reseptör atom/rezidü sayısı, AQ4 atom sayısı, grid merkezi ve boyutu, eklenen hidrojen sayısı, PDBQT atom sayısı, **redocking RMSD (en iyi skorlu poz + tüm pozların en düşüğü) ve GEÇTİ/GEÇMEDİ satırı**, docking tamamlanan/hatalı ligand, en iyi ve medyan afinite, Erlotinib afinitesi, kontrolden daha iyi skorlayan bileşik sayısı.

**1M17 için beklenen değerler** (bu pipeline ile doğrulanmıştır): 2497 reseptör atomu / 312 rezidü (zincir A, 14 altLoc satırı atılır), 20 su atomu silinir, atılan hetero rezidü yok, AQ4 = 29 ağır atom, grid merkezi ≈ **(22.014, 0.253, 52.794)**, kutu ≈ **26.34 × 20.0 × 20.0 Å** (her yönde en az 5.0 Å pay, `contains_ligand=true`, `size_clamped=false`). Merkezden 8 Å içinde 68 reseptör atomu vardır (cep içi doğrulaması).

### Aşama 5 — GNINA yeniden skorlama + etkileşim analizi
* `gnina --score_only --cnn_scoring rescore --seed 42` → `CNNscore`, `CNNaffinity`, `CNNvariance`, `minimizedAffinity`. Skorlar önce çıktı SDF özelliklerinden, olmazsa stdout'tan ayrıştırılır. Pozlar 50'lik parçalar hâlinde işlenir.
* PLIP: her poz için reseptör+ligand kompleksi kurulur (protein ile ligand arasına **TER** kaydı konur), `-x` XML raporu ayrıştırılır (H-bağı, hidrofobik, π-yığılma, tuz köprüsü, halojen bağı, su köprüsü). Öncelikle `LIG` bağlanma bölgesi alınır; raporda o hetid hiç yoksa tüm bölgelere düşülür ve **uyarı basılır** (sessizce boş profil döndürülmez).
  *Ligand HETATM satırları PDB v3.3 kolon düzenine tam uyumludur (satırlar 80 karakter). Önceki sürümde `altLoc` alanı atlandığı için 17. kolondan sonrası bir karakter kaymış, PLIP ligandı `LIG` yerine `IG` okuyor ve bütün etkileşim profilleri boş çıkıyordu.*
* Kıyaslama iki referansa karşı: **(a) kristal yapıdaki ko-kristal ligandın pozu**, (b) docking ile üretilen pozitif kontrol. Ölçütler: rezidü kümesi Jaccard, kilit cep rezidüsü kapsamı, hedefe özgü imza H-bağı bayrakları (`hbond_<REZIDU>`; EGFR'de Met769 / Thr830).
* Kilit cep rezidüleri EGFR'de literatürden gelir (1M17 numaralandırması: Leu694, Val702, Ala719, Lys721, Leu764, Thr766, Gln767, **Met769** (menteşe NH), Leu820, Thr830, Asp831); bu liste koşum sırasında ligandın 4.5 Å temas kabuğuyla karşılaştırılıp örtüşmesi yazdırılır. Diğer hedeflerde liste temas kabuğundan **otomatik** türetilir ve raporda "otomatik" diye etiketlenir — literatür listesi gibi sunulmaz.
* `--engine prolif|both` ile ProLIF parmak izi de üretilir.

**Doğrulama:** CNNscore hesaplanan poz sayısı, CNNscore/CNNaffinity ort-maks, profil çıkarılan ligand sayısı, kristal AQ4'ün kendi H-bağı rezidüleri ve kilit rezidü kapsamı, Jaccard medyan/maks, en benzer profilli ligand, Met769 H-bağı kuran ligand sayısı.

### Aşama 6 — Konsensüs sıralama
Konsensüs skoru = bileşen Z-skorlarının **ağırlıklı ORTALAMASI** (ağırlıklı toplam *değil*: eksik bileşeni olan satırlar otomatik cezalandırılmasın diye mevcut bileşenlerin ağırlık toplamına bölünür). Z-score ile normalize edilen bileşenler (yön düzeltmeli, ağırlıklı):

| Bileşen | Yön | Ağırlık |
|---|---|---|
| `chemprop_pred` | + | 1.0 |
| `vina_affinity` | − | 1.0 |
| `gnina_CNNscore` | + | 1.0 |
| `gnina_CNNaffinity` | + | 1.0 |
| `bbb_composite` | + | 0.5 |

Eksik bileşen otomatik dışarıda bırakılır (hangi bileşenlerin kullanıldığı yazdırılır ve JSON'a girer; satır başına `n_components_used` / `components_used` kolonları). Erlotinib kontrolü sıralamada kalır, öncü listesine girmez.

**Pozitif kontrol kalibrasyonu:** kontrolün sırası ancak adaylarla **aynı bileşen kümesiyle** skorlandıysa yorumlanabilir. Bunun için Aşama 2 kontrolü de ADMET/BBB tablosuna katar (`pass_mode='kontrol'`, filtre çıktısına girmez) ve Aşama 3 kontrolü aynı modelle skorlayıp `interim/control_dl_score.csv`'ye yazar. Aşama 6 bileşen kümelerini karşılaştırır ve uyumsuzluk varsa sıralamayı **`KIYASLANAMAZ`** olarak işaretler (`control.comparable=false`).
*Önceki sürümde kontrolün `chemprop_pred`, `bbb_composite`, `bbb_prob` ve `cns_mpo4_norm` değerleri NaN olduğu için kontrol 2, adaylar 5 bileşenle skorlanıyordu; "Erlotinib'in konsensüs sırası" ölçüm olarak geçersizdi.*

**Çıktılar:** `results/consensus_ranking.csv`, **`results/top10_lead_candidates.csv`**, `results/top10_summary.md`, 3 grafik (konsensüs barları, bileşen Z-skoru ısı haritası, yöntemler arası Spearman uyumu) + ilk 10 adayın 2B yapı tablosu.

**Doğrulama:** kullanılan bileşen sayısı, sıralanan ligand sayısı, **Erlotinib kontrolünün konsensüs sırası** (pozitif kontrol kalibrasyonu), ilk 10'un afinite/pActivity aralığı, ve tüm pipeline huni özeti (CMNPD → BBB → aktivite tahmini → docking → GNINA → 10 öncü).

### Aşama 7 — Statik yayın + "kendi molekülünü dene"
İki katmanlı yayın. **Birinci katman:** `site/index.html` — tek dosya, veri içine gömülü, sunucu gerekmez, GitHub Pages'te ücretsiz ve trafik sınırsız (çünkü hesaplama yapılmıyor). Künyesi koşumun **gerçeğini** yazar: redocking geçti mi, exhaustiveness kaçtı, CNN yeniden skorlama yapıldı mı.

**İkinci katman:** sayfanın en üstündeki ince şerit → `notebooks/KENDI_MOLEKULUNU_DENE.ipynb`. Ziyaretçi kendi SMILES listesiyle **aynı boru hattını kendi ücretsiz Colab kotasında** koşturur; Erlotinib pozitif kontrol olarak otomatik eklenir, sonunda kendi `site/` klasörünü zip olarak indirir. Yayınlayan tarafta sunucu, kuyruk ya da fatura **yoktur**.

```bash
python src/07_yayinla.py --colab-depo KULLANICI/DEPO   # ya da ONKO_COLAB_DEPO
```

Depo adı çözülemezse şerit **eklenmez** (ölü bağlantı yayınlamaktansa). Adım adım: `YAYINLA.md`.

**Doğrulama:** bileşik ve kolon sayısı, künyenin hangi alanlarının aşama özetlerinden doldurulduğu, Colab şeridinin deposu ve hedef notebook'un gerçekten var olup olmadığı.

---

## 4. Tekrarlanabilirlik

* Tohumlar: `RANDOM_SEED = VINA_SEED = GNINA_SEED = 42` (`config.py`); `common.set_seeds()` python/numpy/torch tohumlarını birlikte kurar.
* Girdi dosyasının adı, boyutu ve SHA-256 ön eki Aşama 1'de yazdırılır **ve `logs/01_data_prep_summary.json` içine `cmnpd.input_sha256_16` / `input_file` / `input_bytes` olarak yazılır**.
* `cmnpd_id` tekilliği zorlanır (tekrarlayanlara `_dupN` eklenir); Aşama 4 ve 6'daki birleştirmeler satır sayısını değiştirirse aşama hata verir — aynı adayın ilk 10 listesinde birkaç kez görünmesi mümkün değildir.
* Her `*_summary.json` içinde kullanılan tüm paket sürümleri ve binary yolları saklanır.
* Araç seçimleri (pdb2pqr mı OpenBabel mı, Meeko mı OpenBabel mı, Chemprop mu yedek model mi) her çalıştırmada yazdırılır ve kaydedilir.
* Aynı Drive klasörüyle `run_all.py --from <n>` her zaman kaldığı yerden devam eder.

## 5. Bilinen sınırlar (raporda belirtilmeli)

1. Vina ve GNINA **rijit reseptör** yaklaşımıdır; indüklenmiş uyum modellenmez.
2. **CNS MPO 4 parametreli yüzey versiyonudur** — orijinal 6 parametreli skorun ClogD(7.4) ve en bazik pKa bileşenleri açık kaynakla güvenilir hesaplanamadığı için dahil edilmemiştir; kolon adı `cns_mpo4` bunu belirtir. Tam MPO için `--external-admet`.
3. Hesaplamalı BBB tahmini bir ön elemedir; PAMPA-BBB veya hCMEC/D3 ile doğrulanmalıdır.
4. ChEMBL'de IC50 ve Ki/Kd tek bir `pActivity` hedefinde birleştirilir (molekül başına IC50 önceliklidir); assay heterojenliği modelin hata payına dâhildir.
5. GNINA CNN modelleri PDBbind/CrossDocked üzerinde eğitilmiştir; denizel doğal ürünlerin kimyasal uzayı eğitim dağılımının dışında kalabilir (dağılım-dışı tahmin riski).
6. GNINA yeniden skorlaması, ligand başına **yalnızca Vina'nın en iyi pozuna** uygulanır (`docking_poses_best.sdf`). Yani CNN, pozları yeniden *sıralamaz*; yalnızca seçilmiş pozu yeniden *skorlar*. Tüm pozları CNN ile sıralamak isteyen `docking/poses/*.pdbqt` üzerinde ayrı bir geçiş yapmalıdır.
7. Redocking probu kristal konformerinden başlar (Vina başlangıç konumunu/torsiyonlarını kendisi rastgeleleştirdiği için geçerli bir testtir, ancak `--randomize_only` ile ön-rastgeleleştirme daha muhafazakâr bir doğrulama olurdu).
8. Bu pipeline **hipotez üretir, aktivite kanıtlamaz**. Sonraki adım: 100–200 ns MD + MM/PBSA, ardından hedefe uygun bir biyokimyasal/hücresel testte IC50. Varsayılan hedefte (EGFR/GBM): U87MG ve T98G hücre hatlarında IC50 ve p-EGFR (Tyr1068) Western blot, kontrol Erlotinib. Her hedefin deney notu `src/hedefler.py` içindedir ve AŞAMA 6 raporuna yazılır.
9. **CNS olmayan bir hedefte kan-beyin bariyeri elemesi UYGULANMAZ** (bilerek): BBB filtresi, hedefi beyin dışında olan bir protein için molekülleri alakasız bir sebeple elerdi. Hangi kapının uygulandığı her raporda yazar.

## 6. Sorun giderme

| Belirti | Çözüm |
|---|---|
| `CMNPD dosyasi bulunamadi` | Dosyayı `input/` içine koy (SDF/CSV/ZIP) |
| `vina/gnina bulunamadi` | `python src/00_setup.py --force` |
| `gnina: error while loading shared libraries` | `apt-get install -y libboost-all-dev libopenblas-dev libgomp1` |
| GNINA GPU hatası | `python src/05_rescoring.py --no-gpu` |
| `chemprop` yok / CLI hatası | `pip install "chemprop>=2.0,<3"`; son çare `--force-fallback` |
| Redocking RMSD ≥ 2 Å | `--redock-exhaustiveness 64`; `config.BOX_BUFFER = 4.0`; protonasyonu pdb2pqr ile tekrarla |
| PLIP profil üretmiyor | `pip install plip` + `which obabel`; `--engine prolif` dene |
| Docking çok yavaş | `--exhaustiveness 8`, `--limit 50`, `--n-jobs` artır |
| Colab oturumu düştü | Drive kalıcı → `run_all.py --from <asama>` |
| `gnina` indirmesi yarıda kesildi | artık boyut doğrulamasıyla otomatik algılanır; zorlamak için `python src/00_setup.py --force` |
| Yanlış girdi dosyası okunuyor | `python src/01_data_prep.py --input-file input/<cmnpd dosyasi>` |
| `Iskelet tabanli bolme kullanilamaz` | ChEMBL verisinde iskelet çeşitliliği yetersiz; `config.SPLIT_SIZES` / `config.MIN_SPLIT_SIZE` ayarla veya daha fazla veri topla |
| `PLIP raporunda 'LIG' hetid'i yok` | uyarıdır, tüm bölgelere düşülür; yine de `which obabel` ve `pip install plip` kontrol et |
| Kontrol sırası `KIYASLANAMAZ` | Aşama 2 ve 3'ü yeniden çalıştır (kontrolün ADMET + aktivite tahmini skorlarını onlar üretir) |
| `grid kutusu ligandi tam kapsamiyor` | `config.BOX_MAX_SIZE`'ı büyüt veya `config.BOX_BUFFER`'ı küçült |
| Figür/CSV yok diye not defteri hücresi patlıyor | artık patlamaz: eksik dosya `[yok] ...` olarak bildirilir, çizim fonksiyonları sebebi yazan yer tutucu figür üretir |
| Aşama 1 ChEMBL indirmesi çok uzun sürüyor | `config.CHEMBL_PAGE_SIZE` 1000 olmalı (20 ile ~35 dk, 1000 ile ~6.5 dk). Ekranda `sayfa boyutu ayarlanamadi` uyarısı varsa `pip install -U chembl_webresource_client` |
| `input/` içindeki boru hattı çıktısı kütüphane sanılıyor | `config.INPUT_EXCLUDE_PATTERNS` dışlar ve dışlama artık `cmnpd` tercihinin önünde gelir; kesin olmak için `--input-file` ver |
| `ModuleNotFoundError: chembl_webresource_client` (veya `rdkit`) | Paketler kurulmamış. `python src/00_setup.py --install-deps` — `run_all.py --from 0` bunu artık kendisi yapıyor. Kurulumdan sonra Colab "Restart session" isterse yeniden başlat ve aynı komutu tekrar çalıştır |
| `gnina: error while loading shared libraries: libcudart.so.12` | GNINA CUDA'ya bağlı derlenmiştir, **GPU'suz çalışmaz**: Runtime → Change runtime type → **T4 GPU** → Save, sonra AŞAMA 0'ı tekrar koş. AŞAMA 1-4 GPU'suz da çalışır; GNINA'sız devam etmek için `05_rescoring.py --skip-gnina` |
| AŞAMA 0 "KURULUM EKSIK" diyor ama pipeline devam ediyor | Düzeltildi: AŞAMA 0 artık sıfır olmayan çıkış kodu döndürür ve `run_all.py` orada durur |

## 6b. Duman testi (plumbing doğrulaması)

```bash
python src/run_all.py --from 0 --smoke
```

Hangi aşamanın gerçekten nelerle doğrulandığı `DUMAN_TESTI.md` dosyasında
kayıtlı (gerçek ChEMBL / B3DB / 1M17 verisiyle çalıştırılan aşamalar, hangi
sayılar ölçüldü, hangi adımlar Linux binary'leri gerektirdiği için Colab'a
bırakıldı).

## 6c. Regresyon testleri (binary gerektirmez)

```bash
python tests/hepsini_kostur.py
```

Vina, GNINA, GPU ya da ChEMBL indirmesi **gerekmez**; 18 süit, 1253 denetim
(~2,5 dakika). Sınanan şey kodun mantığı: özet JSON sözleşmesi, dosya adı
çakışmaları, PDB atom adlarının tekilliği, arayüz butonlarının hangi aşamaları
başlattığı, zip üye adları, zaman aşımı ve süreç ağacının öldürülmesi, çok
kullanıcılı çalışma alanları, paylaşılan önbellek, satır sonları, referans ilaç eşiğinin yönü ve ön elemeye takılmaması, çapraz hedef kesişimi, yan hedef işaretlemesinde hiçbir satırın silinmemesi. Hepsi geçmesi
**boru hattının bilimsel olarak doğru olduğunu göstermez** — yalnızca bilinen
kusurların geri gelmediğini gösterir. Ayrıntı: `tests/README.md`.

Gereken paketler ölçüldü: süitin tamamı **numpy + pandas + rdkit + matplotlib
+ gradio** ile geçiyor. `torch`, `chemprop`, `scikit-learn`, `plip` yalnızca
gerçek bir koşuda gerekiyor.

### Her push'ta otomatik (CI)

`.github/workflows/testler.yml` her push'ta ve her pull request'te süitin
tamamını Python 3.12 ve 3.13 üzerinde koşturuyor. Depo public olduğu için
GitHub Actions ücretsiz. İş akışı ayrıca:

* her modülü derliyor (`compileall`),
* satır sonlarını denetliyor — `src/config.py` gibi dosyalar bilerek CRLF,
  gerisi LF; bu bugüne kadar **elle** doğrulanıyordu (`tests/satir_sonu_denetimi.py`),
* dağıtım zip'ini ağaçtan üretiyor, böylece "zip'ten kuran biri eksik dosyayla
  karşılaşır mı" testi atlanmıyor — bu testin yakaladığı gerçek bir kusur vardı.

Kapsam ölçümü ayrı bir işte:

```bash
python tests/hepsini_kostur.py --kapsam     # yerelde de çalışır
```

Ölçülen kapsam **%42** (6922 satır). Kapsam bir **ölçüm**, geçme koşulu
değil: eşik koymuyoruz. Raporda `src/01_data_prep.py` ve
`src/06_consensus_ranking.py` **%0** görünüyor — bu bir **ölçüm artığı**,
"sınanmamış" demek değil: adları sayıyla başladığı için import edilemiyorlar,
testler fonksiyonu `ast` ile söküp koşturuyor. `06_consensus_ranking.py`'nin
`build_consensus`'u 60 denetimle sınanıyor. Codecov yalnızca
`CODECOV_TOKEN` tanımlıysa koşuyor; tanımlı olmasa da `coverage.xml` her
koşuda artifact olarak duruyor.

## 7. Atıf gerektiren araçlar

RDKit · ChEMBL web resource client · CMNPD · B3DB / MoleculeNet BBBP · AutoDock Vina 1.2 (Eberhardt et al.) · Meeko · OpenBabel · pdb2pqr + PROPKA · GNINA 1.3 (McNutt et al.) · PLIP (Adasme et al.) · ProLIF (Bouysset & Fiorucci) · CNS MPO (Wager et al. 2010) · PDB 1M17 (Stamos et al. 2002).

## 8. Lisans ve atıf

**Telif: Copyright 2026 Arat Ersin Çil** (GitHub: Kursat1350).

**Kodun lisansı: Apache License 2.0** — tam metin [`LICENSE`](LICENSE)
dosyasında (apache.org'dan birebir alındı, sha256
`cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`).
Yani: herkes bu kodu kullanabilir, değiştirebilir, ticari olarak da
kullanabilir; karşılığında telif notunu, `LICENSE` ve
[`NOTICE`](NOTICE) dosyalarını birlikte taşımak ve neyi değiştirdiğini
belirtmek zorundadır. Lisans ayrıca patent hakkı da verir.

**Kodun lisansı verinin lisansı değildir.** Bu ayrımı atlamak, bu
projede yapılabilecek en pahalı hatadır:

| Kaynak | Lisans | Ticari kullanım | Nerede görünüyor |
|---|---|---|---|
| Bu depodaki kod | Apache 2.0 | **serbest** | `src/`, `app/`, `tests/`, `sunucu/` |
| **CMNPD** molekülleri | **CC BY-NC-SA 4.0** | **YASAK** | `ornek_kutuphaneler/`, yayınlanan sayfalardaki CMNPD kimlikleri ve SMILES |
| **ChEMBL** biyoaktivite | CC BY-SA 3.0 | serbest (atıf + aynı lisans) | modellerin eğitim verisi, türetilmiş tahminler |
| B3DB | CC0 1.0 | serbest | BBB modelinin eğitim verisi |
| RCSB PDB | CC0 1.0 | serbest | reseptör yapıları |

Kısacası: **kodu satabilirsin, CMNPD verisiyle birlikte satamazsın.**
Ticari bir kullanım düşünen kişi `ornek_kutuphaneler/` klasörünü
çıkarmalı ve kendi molekül kütüphanesini kullanmalıdır.

Her satırın nereden doğrulandığı, atıf cümleleri ve dış araçların
lisansları: [`KAYNAKLAR_VE_LISANSLAR.md`](KAYNAKLAR_VE_LISANSLAR.md).

**Bu bölüm hukuki danışmanlık değildir.** Çalışma akademik olduğu için
üniversitenin fikri mülkiyet kuralları da geçerli olabilir
(`DUZELTILECEKLER.md` A34/d).

### Bu projeye atıf

Kalıcı bir DOI (Zenodo) henüz alınmadı — `DUZELTILECEKLER.md` A34/c.
O zamana kadar:

> Çil, A. E. OnkoSilico: denizel doğal ürünlerde glioblastoma
> hedeflerine yönelik hesaplamalı tarama. 2026.
> https://github.com/Kursat1350/denizel-dogal-urun-taramasi
