# tests/ — regresyon testleri

Bu klasördeki testler **boru hattını çalıştırmaz.** Gerçek bir tarama için
Vina/GNINA ikilileri, ChEMBL indirmesi ve CMNPD dosyası gerekir; bunların
hiçbirine burada ihtiyaç yok. Testler bunun yerine kodun *mantığını* sınar:
dosya adları, özet JSON anahtarları, arayüz butonlarının hangi aşamaları
başlattığı, zip üye adları, zaman aşımı ve süreç ağacını öldürme gibi
daha önce **gerçekten kırılmış** yerleri.

Hepsini tek komutla koşturmak için:

```bash
python tests/hepsini_kostur.py          # proje kökünden
```

Şu an: **10 süit, 497 denetim** (son tam koşum: 10 geçti, 0 başarısız, 0 atlandı).

Her test ayrı ayrı da koşar — hepsi kendi geçici klasörünü kurar, projeye
hiçbir şey yazmaz:

| Test | Ne sınar | Komut (proje kökünden) |
|---|---|---|
| `test_girdi_okuma.py` | girdi kütüphanesi okuma: SDF kimlik alanları, satıra sarılmış SMILES, okunamayan kayıt, CSV/TSV/SMI/GZ/ZIP, dosya seçimi | `python tests/test_girdi_okuma.py . <geçici_klasör>` |
| `test_hedefler.py` | hedef katalogu, JSON tanımı, dizin düzeni, ko-kristal ligand/zincir seçimi, kapı değişimi | `python tests/test_hedefler.py . <geçici_klasör>` |
| `test_arayuz.py` | iş yöneticisi, ilerleme ayrıştırma, durdurma, sonuç sekmeleri, paket | `python tests/test_arayuz.py .` |
| `test_giris.py` | giriş bilgileri, şifre sızdırma, buton planları (aşama 7 dahil) | `python tests/test_giris.py .` |
| `test_asama7.py` | statik yayın: künye anahtarları, HTML kaçışı, yöntem metni | `python tests/test_asama7.py src <geçici_klasör>` |
| `test_asama45.py` | docking/rescoring yardımcıları, PDB atom adları, `guvenli_ad` | `python tests/test_asama45.py .` |
| `test_docking_sinir.py` | docking sınır durumları (boş ligand, bozuk SDF, ad çakışması) | `python tests/test_docking_sinir.py src` |
| `test_zaman_asimi.py` | alt süreç zaman aşımı ve süreç ağacının öldürülmesi | `python tests/test_zaman_asimi.py src <geçici_klasör>` |
| `test_entegre.py` | aşamalar arası veri akışı (özet JSON sözleşmesi) | `python tests/test_entegre.py src <geçici_klasör>` |
| `test_baslatici.py` | `ARAYUZ_BASLAT.py`'nin zip'i doğru yere açması | `python tests/test_baslatici.py ARAYUZ_BASLAT.py <zip>` |

## Bilinmesi gerekenler

* **Gereken paketler:** `test_asama45.py`, `test_asama7.py` ve
  `test_docking_sinir.py` için `rdkit` ve `pandas`; `test_giris.py` için
  `gradio`. Kurulu değilse test "paket yok" diyip durur — bu bir **başarısızlık
  değil**, atlama bildirimidir, ama o kodu da sınamamış olur.
* **`-I` bayrağı:** `test_zaman_asimi.py` ve `test_entegre.py` çoklu süreç
  kullandığı için `python -I` ile koşmaz; diğerlerini `-I` ile koşturabilirsin.
* **Çıkış kodu:** her test 0 (geçti) ya da 1 (başarısız) döner, son satırda
  `GECEN: n   KALAN: m` yazar.
* **Tam çıktı:** `hepsini_kostur.py` her süitin çıktısını
  `tests/_son_kosu/<süit>.log` dosyasına yazar. Bir süit kaldıysa ilk bakılacak
  yer orası.
* **`test_baslatici.py` bir `.zip` ister.** Proje kökünde zip yoksa (örneğin
  teslim zip'ini temiz bir klasöre açtığında) bu süit koşturulamaz. Eskiden
  böyle bir durumda **listeye hiç girmiyordu**: özetteki süit sayısı sessizce
  9'dan 8'e düşüyor, atlandığı hiçbir yerde yazmıyordu. Artık görünür bir
  `[ATLANDI]` satırı ve sebebi yazılıyor.
* **Hedef testi ağa çıkmaz.** `test_hedefler.py` ChEMBL/RCSB'ye gitmez;
  ko-kristal ligand ve zincir seçimini elde üretilen bir PDB metniyle sınar
  (su + SO4 + FAD kofaktörü + TPO modifiye aminoasidi + iki ligand kopyası
  + ligandın kendi zincirinde protein olmaması tuzağı).
* **Ara sıra kalabilen tek süit: `test_arayuz.py`.** Gerçek alt süreç
  başlatıp zamanla sınırlı beklediği için makine çok yüklendiğinde beklemesi
  zaman aşımına uğrayabiliyor; o zaman *tek* bir gecikme, peşinden gelen
  dokuz denetimi de düşürüyor. (Bir kaynağı kapatıldı: `calisiyor()` artık
  çıktı borusu tamamen okunana kadar "sürüyor" diyor; daha önce süreç çıkar
  çıkmaz "bitti" deniyor, günlük yarım ve çıkış kodu `None` görünüyordu.) Bu bir kod hatası değil, test ortamı etkisi:
  bende bir kez oldu, ardından 12 koşuda tekrarlanmadı. Artık zaman aşımı
  olursa test bunu açıkça yazıyor (alt sürecin çıkış kodu + son günlük
  satırları) ve beklemeler 60–120 s'ye çıkarıldı. `[YOK]` satırlarının
  üstünde `BEKLEME ZAMAN ASIMI` görürsen testi tek başına tekrar koştur.
* **`test_zaman_asimi.py`'de bir kıyas kaldırıldı.** "Bütçeli koşum bütçesizden
  uzun sürmemeli" diye bir denetim vardı; ETKDG rastgele olduğu için bütçesiz
  koşum ilk denemede tutunca 0.02 s sürüyor, bütçeli koşum ise bütçesi dolana
  kadar deniyordu — yani ara sıra kod doğruyken başarısız oluyordu. Artık
  bütçenin gerçekten verdiği söz sınanıyor: **bütçe aşılmıyor mu.**
* Bu testlerin **geçmesi, boru hattının bilimsel olarak doğru sonuç verdiğini
  göstermez.** Yalnızca bilinen kusurların geri gelmediğini gösterir. Gerçek
  koşunun doğrulaması `DUMAN_TESTI.md` ve aşama 4'ün redocking kontrolüdür.
