# Duman testi — gerçekten çalıştırılanlar

Düzeltmeleri doğrulamak için boru hattını **gerçek veriyle** çalıştırdım. Bu
belge neyin çalıştığını, neyin çalıştırılamadığını ve nedenini kayıt altına alır.

> **Bu kayıt, hedef seçimi eklenmeden ÖNCE yapılan koşuma aittir** ve olduğu
> gibi bırakıldı (sonradan güzelleştirmek, yapılmamış bir koşumu yapılmış
> gibi göstermek olurdu). İki şey değişti: dosya yolları artık hedefin
> klasörü altında (`results/...` → `<hedef>/results/...`) ve pozitif kontrol
> hedeften geliyor (EGFR'de yine Erlotinib). Koşum EGFR hedefiyle
> yapıldığından sayılar geçerli. Bkz. [HEDEFLER.md](HEDEFLER.md).

## Ortam

Windows'ta Python 3.14.3 + temiz bir venv. Kurulabildi:

| paket | sürüm |
|---|---|
| rdkit | 2026.09.3 |
| pandas | 3.1.2 |
| scikit-learn | 1.9.1 |
| meeko (+ gemmi) | kuruldu |
| pdb2pqr (PROPKA) | kuruldu |
| chembl_webresource_client | kuruldu |

Kurulamayanlar: **AutoDock Vina ve GNINA** (yalnızca Linux x86-64 statik
binary), **OpenBabel**, **PLIP**, **Chemprop**. Bu yüzden AŞAMA 4'ün docking
kısmı ve AŞAMA 5 bu makinede çalıştırılamadı — onlar Colab'da koşmalı.

> **Girdi verisi hakkında dürüst not:** CMNPD kütüphanesi cmnpd.org'dan elle
> indirilmesi gerektiği için elimde yoktu. Onun yerine, yalnızca kod yollarını
> çalıştırmak üzere **açıkça sentetik** bir kütüphane ürettim
> (`SYNTH######` kimlikleri, 15 farklı Murcko iskeleti üzerine kurulu 276
> molekül + 7 kasıtlı uç durum). **Bu CMNPD verisi değildir ve buradan çıkan
> hiçbir sıralamanın bilimsel anlamı yoktur** — amaç yalnızca boru hattının
> hatasız akıp akmadığını görmek. ChEMBL, B3DB, PDB 1M17 ve AQ4 verileri ise
> gerçek ve canlı kaynaklardan indirildi.

## Çalıştırılanlar

| aşama | durum | not |
|---|---|---|
| 1 — veri hazırlama | **GEÇTİ** | gerçek ChEMBL (28 371 kayıt) + sentetik kütüphane |
| 2 — BBB/ADMET | **GEÇTİ** | gerçek B3DB, RF modeli eğitildi |
| 3 — D-MPNN | **GEÇTİ** | chemprop yok → etiketli yedek RF modeli |
| 4 — reseptör hazırlığı | **GEÇTİ** | gerçek 1M17, pdb2pqr + meeko |
| 4 — docking | çalıştırılamadı | vina binary'si Linux'a özel |
| 5 — GNINA/PLIP | çalıştırılamadı | gnina + plip + obabel yok |
| 6 — konsensüs | **GEÇTİ** | 3 senaryoyla ayrı ayrı test edildi |

## AŞAMA 1 — gerçek ChEMBL verisi

```
ChEMBL sorgu boyutu        : 28 371 kayit
benzersiz molekul          : 9 877        (IC50 9597 / Ki 187 / Kd 93)
benzersiz Murcko iskeleti  : 3 615
pActivity ort / std        : 6.94 / 1.32
pActivity min / maks       : 4.00 / 11.00
aktif (pActivity >= 6.0)   : 7 371 / 9 877
```

Sentetik kütüphane hunisi — **7 kasıtlı uç durumun hepsi doğru ele alındı**:

```
okunan kayit                     : 282
SMILES dolu                      : 282
standartlastirma gecti           : 279   (3 atildi: gecersiz SMILES, bos, cok kucuk, Pt)
kanonik SMILES tekrarlari atildi : 278   (1 atildi: tuz varyanti ana molekule cokti)
tekil cmnpd_id                   : 278   (2 duzeltildi: ayni ID, farkli SMILES -> _dup1/_dup2)
sha256 (ilk 16)                  : c0fc7b97f81cc6f4   <- ozet JSON'a yazildi
```

`--input-file` bayrağı çalıştı; dosya seçim gerekçesi ekrana basıldı.

## AŞAMA 2 — gerçek B3DB + pozitif kontrol

```
BBB egitim seti   : B3DB (B3DB_classification.tsv)
                    7 742 molekul  (4 904 BBB+ / 2 838 BBB-)
iskelet bolme     : train 6 193 / val 0 / test 1 549   (test orani tam 0.200)
train/test iskelet ortusmesi : 0          <-- sizinti yok
test ROC-AUC      : 0.9125
test dengeli dogruluk : 0.8221
test MCC          : 0.6428
```

**Kritik düzeltme #4'ün AŞAMA 2 yarısı** — kontrol artık aynı kod yolundan geçiyor:

```
girdi molekul           : 278
pozitif kontrol eklendi : Erlotinib_control
tanimlayici hesaplanan  : 279        <-- kontrol dahil
filtreden gecen         : 258        <-- kontrol DAHIL DEGIL (aday havuzu)
3B konformer            : 258 / 258  (0 basarisiz)
```

Kontrolün bütün bileşenleri gerçekten dolu (eskiden NaN'dı):

```
Erlotinib_control: pass_mode='kontrol'  is_control=1
  MW=393.4   cLogP=3.41   TPSA=74.7
  bbb_prob=0.606   cns_mpo4_norm=0.848   bbb_composite=0.727
```

(Erlotinib'in gerçek molekül ağırlığı 393.4 g/mol — tanımlayıcılar doğru hesaplanıyor.)

## AŞAMA 3 — gerçek ChEMBL üzerinde iskelet bölmesi

**8 ve 9 numaralı düzeltmeler gerçek veride** (9 877 molekül / 3 615 iskelet):

```
bolme tipi                : scaffold_balanced (RASTGELE DEGIL)
train molekul / iskelet   : 7 901 / 2 795      (oran 0.800)
val   molekul / iskelet   :   987 /   368      (oran 0.100)
test  molekul / iskelet   :   989 /   452      (oran 0.100)
iskelet ortusmesi train_vs_val   : 0
iskelet ortusmesi train_vs_test  : 0
iskelet ortusmesi val_vs_test    : 0
```

Hedeflenen (0.8, 0.1, 0.1) oranları tam tutuldu ve **üç çiftin hiçbirinde
iskelet sızıntısı yok**.

Chemprop kurulu olmadığı için yedek modele düşüldü — ve bu **açıkça
etiketlendi**, sessizce D-MPNN gibi davranmadı:

```
[UYARI] chemprop import edilemedi (kurulu degil)
--- 2b) YEDEK MODEL: Random Forest + Morgan parmak izi ---
!! Bu bir D-MPNN DEGILDIR. Tum ciktilarda model_backend='rf_morgan_fallback'
   olarak etiketlenir.

Test seti (gorulmemis iskeletler, n=989):
  RMSE 0.8924 | MAE 0.6609 | R2 0.614 | Pearson 0.7884 | Spearman 0.7974
```

**Kritik düzeltme #4'ün AŞAMA 3 yarısı** — kontrol adaylarla aynı modelle skorlandı:

```
Erlotinib kontrol tahmini : 7.322 pActivity
kontrol skoru kaydedildi  : interim/control_dl_score.csv
  ligand_id=Erlotinib_control  chemprop_pred=7.3217  model_backend=rf_morgan_fallback
docking'e aktarilan       : 6  (smoke)   secim esigi 6.832
```

## AŞAMA 4 — gerçek 1M17 reseptör hazırlığı

Doğrulanmış sayıların **hepsi** yeniden üretildi:

```
PDB                        : 1M17   (indirildi + boyut dogrulandi)
silinen su atomu           : 20
reseptor atomu / rezidu    : 2497 / 312
AQ4 ligand atomu           : 29
atilan altLoc != A satiri  : 14
korunan hetero rezidu      : yok
atilan hetero rezidu       : {'AQ4': 29}        <-- artik RAPORLANIYOR
grid merkezi               : 22.014, 0.253, 52.794
grid boyutu                : 26.34 x 20.0 x 20.0
kutu ligandi tam kapsiyor  : True
kutu sinira takildi        : False
hidrojen ekleme            : pdb2pqr+propka (pH 7.4) -> 2532 H
reseptor PDBQT             : meeko mk_prepare_receptor -> 3033 atom
```

Kristal ligandın bağ dereceleri `AQ4_ideal.sdf` şablonuyla atandığında çıkan
SMILES, `config.ERLOTINIB_SMILES` ile **birebir aynı** — bağımsız doğrulama:

```
C#Cc1cccc(Nc2ncnc3cc(OCCOC)c(OCCOC)cc23)c1
```

### Kritik düzeltme #1 gerçek dosyada doğrulandı

`mol_to_hetatm_pdb` ile yazılan PDB, RDKit'e geri okutuldu:

```
HETATM satiri                : 52
80 karakter olmayan satir    : 0
resName (kolon 18-20)        : ['LIG']     <-- eskiden 'IG '
chainID (kolon 22)           : ['Z']       <-- eskiden bos
altLoc bos (kolon 17)        : True
element alani (kolon 77-78)  : ['C','H','N','O']
RDKit geri okudu             : True  (52 atom, resName='LIG', chainID='Z')
koordinat sapmasi            : 0.0005 A   (8.3f formatinin siniri)
```

TER kaydı (2b numaralı düzeltmeden sonra):

```
son protein atomu serial : 2497
TER kaydi                : 'TER    2498      PRO A 995'
ilk ligand atomu serial  : 2499     ligand resName: LIG
'END' ile cagrilinca     : ValueError
```

### Ligand hazırlığı ve vina'nın yokluğunda davranış

7 ligandın (6 aday + kontrol) hepsi için Meeko ile PDBQT üretildi — **0 hata**.
Dosya adlarında 11 numaralı düzeltmenin SHA-1 soneki görünüyor:

```
docking/ligands/SYNTH000065_c997a679_3d.sdf
docking/ligands/Erlotinib_control_705fb810_3d.sdf
```

Vina binary'si olmadığı için docking 7/7 başarısız oldu. **15 numaralı
düzeltme burada kendini gösterdi**: tüm satırlar hatalı olmasına rağmen
`docking_results.csv` tam şemayla yazıldı ve `error` kolonu ne yapılacağını
söylüyor:

```
ligand_id,smiles,vina_affinity,vina_affinity_worst,n_modes,pose_pdbqt,status,error,chemprop_pred,vina_rank
SYNTH000067,C#Cc1ccnc2ncncc12,,,0,,hata,FileNotFoundError: 'vina' bulunamadi.
  Colab kurulum hucresini (00_setup) calistir.,6.9350777301587305,1
```

Ardından aşama anlaşılır bir `RuntimeError` ile durdu (boş/bozuk çıktıyla
devam etmek yerine). `--skip-redock` de 26 numaralı düzeltmeye uygun olarak
`results/redock_validation.json` dosyasını yazdı:

```json
{ "skipped": true, "passed": null, "rmsd_top_pose": null,
  "rmsd_method": "--skip-redock verildi, protokol dogrulanmadi" }
```

## AŞAMA 6 — üç senaryo

Vina/GNINA olmadığı için AŞAMA 4/5 çıktılarını sentetik olarak üretip
AŞAMA 6'yı üç farklı durumda çalıştırdım:

| senaryo | sonuç |
|---|---|
| kontrolün 5 bileşeni de dolu | `KIYASLANABILIR: True`, sıra 1/25, "0 denizel bileşik daha iyi" |
| kontrolün `chemprop_pred`'i NaN (**eski hata**) | `KIYASLANABILIR: False`, eksik bileşen adıyla uyarı, markdown'da `**KIYASLANAMAZ**`, düzeltme talimatı |
| yan tabloda tekrarlayan `ligand_id` | uyarı verildi, ilki tutuldu, **satır sayısı korundu** (25 → 25) |

İkinci senaryoda kontrolün sırası 1'den 2'ye kaydı — eski kodun sessizce
gizlediği tam olarak bu bozulmaydı.

## Uzak kaynakların hepsi canlı

```
200   PDB 1M17
200   AQ4_ideal.sdf
200      4.09 MB   Vina 1.2.5 binary
200   1277.86 MB   GNINA 1.3 binary      <-- BINARY_MIN_BYTES ile uyumlu
200      2.64 MB   B3DB_classification.tsv
200      0.06 MB   B3DB_classification_external.tsv
200      0.15 MB   MoleculeNet BBBP (yedek)
404                B3DB_classification_extended.tsv   <-- eski (hatali) ad, teyit edildi
```

## Colab'da kalan adımlar

Bu makinede çalıştırılamayan AŞAMA 4 (docking) ve AŞAMA 5 (GNINA/PLIP) için:

```python
!python src/00_setup.py
!python src/01_data_prep.py --smoke --input-file input/<cmnpd dosyasi>
!python src/02_bbb_admet.py --smoke
!python src/03_dl_screening.py --smoke
!python src/04_docking.py --smoke
!python src/05_rescoring.py --smoke
!python src/06_consensus_ranking.py
```

veya tek satırda:

```python
!python src/run_all.py --from 0 --smoke
```

Duman testinde özellikle şunlara bakılmalı:

- `redocking RMSD < 2.0 Å` → protokol doğrulaması geçti mi
- `kutu ligandi tam kapsiyor : True`
- AŞAMA 5'te `PLIP hetid 'LIG'` uyarısı **çıkmamalı** (1 numaralı düzeltme)
- AŞAMA 5'te `en iyi poz` sayısı docking'i başarılı ligand sayısına eşit olmalı
- AŞAMA 6'da `KONTROL SIRALAMASI KIYASLANABILIR : True`
