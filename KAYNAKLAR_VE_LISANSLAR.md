# Kaynaklar ve lisanslar

Bu belge, OnkoSilico'nun kullandığı dış araç ve verilerin lisansını ve
nasıl anılacağını kaydeder. **Hukuki danışmanlık değildir**; tablodaki her
satırın "doğrulama" sütunu, bilginin nereden geldiğini açıkça yazar.
Doğrulanmamış satırlar kullanıma ya da yayına girmeden önce ilgili
projenin kendi lisans sayfasından kontrol edilmelidir.

Son güncelleme: 18 Aralık 2026.

## Temel ilke: bu proje başkasının programını dağıtmıyor

Vina ve GNINA ikilileri depoda **yoktur** (`bin/` git'e girmez). Kurulum
sırasında kendi resmi adreslerinden indirilir. Bu, yeniden dağıtım
sorunlarının büyük kısmını baştan ortadan kaldırır. Bu ilke bozulmamalıdır:
ikilileri depoya ya da dağıtım zip'ine koymak lisans koşullarını yeniden
gündeme getirir.

## Araçlar

| Araç | Ne için | Lisans | Doğrulama | Nasıl anılır |
|---|---|---|---|---|
| AutoDock Vina | yerleştirme (aşama 4) | Apache 2.0 | **doğrulandı** (projenin GitHub sayfası, 18 Aralık 2026) | Eberhardt ve ark., J. Chem. Inf. Model., 2021; Trott ve Olson, J. Comput. Chem., 2010 |
| GNINA | yeniden skorlama (aşama 5) | Apache 2.0 ve GPL-2.0 (çift lisans) | **doğrulandı** (projenin GitHub sayfası). GPL tarafı, GNINA'nın GPL lisanslı OpenBabel'i kullanmasından geliyor | "GNINA 1.3: the next increment in molecular docking with deep learning", J. Cheminformatics, 2025 |
| RDKit | molekül işleme | BSD | hafızadan, **doğrulanmadı** | RDKit belgesindeki atıf |
| Chemprop | ML modeli | MIT | hafızadan, **doğrulanmadı** | Chemprop makaleleri |
| Gradio | arayüz | Apache 2.0 | hafızadan, **doğrulanmadı** | |
| Open Babel, PLIP | dönüşüm, etkileşim analizi | GPL | hafızadan, **doğrulanmadı** | |
| Meeko | reseptör hazırlama | LGPL | hafızadan, **doğrulanmadı** | |

Not (GPL/LGPL araçlar): bunlar ayrı program olarak çağrılıyor ve kodlarına
kopyalanıp OnkoSilico'nun içine gömülmüyor. Bu düzen korunmalıdır. Bir
GPL aracın kodunu OnkoSilico dosyalarına kopyalamak, kendi kodunun
lisansını etkileyebilir.

## Veriler

| Veri | Ne için | Lisans / şart | Doğrulama | Dikkat |
|---|---|---|---|---|
| ChEMBL | hedefin biyoaktivite verisi, model eğitimi | CC BY-SA 3.0 | projenin kendi notundan (`src/07_yayinla.py`, `YAYINLA.md`); bu oturumda yeniden doğrulanmadı | Atıf ve aynı lisans koşulu. Ham aktivite değerlerini yeniden yayınlıyorsan türetilmiş veri de CC BY-SA kalır |
| B3DB | kan-beyin bariyeri modeli eğitimi | **CC0-1.0** | **doğrulandı** (B3DB GitHub sayfası, 18 Aralık 2026) | Lisans atıf şart koşmaz ama sayfa, yayında Meng ve ark., Sci. Data 8:289 (2021), DOI 10.1038/s41597-021-01069-5 alıntılanmasını ister |
| RCSB PDB | protein yapıları | herkese açık veri | hafızadan, **doğrulanmadı** | Atıf yeterli |
| **CMNPD** | denizel doğal ürün molekül kütüphanesi | **BULUNAMADI** | resmi sayfa (cmnpd.org) tarandı: lisans, kullanım şartı ya da yeniden dağıtım koşulu **yok**. Makale ve veri katalogları "açık erişim" diyor, bu bir lisans değildir | Aşağıya bak |

### CMNPD: en belirsiz nokta

- Veri dosyası depoya **girmiyor** (`input/` git dışında). Bu doğru karar.
- Ama yayınlanan sonuç sayfalarında CMNPD kimlikleri ve molekül
  bilgileri görünüyor. Bunun CMNPD'nin koşullarına uygun olup olmadığı
  **doğrulanmadı.**
- Yapılacak: CMNPD'nin sahiplerine yazılıp (iletişim: veri katalogunda
  Dr. Zhenming Liu görünüyor) yazılı izin ya da şart istenmesi.
  Yanıt gelene kadar yayınlanan sayfalara kaynak atfı ve "veri CMNPD'den
  alınmıştır, yeniden dağıtım için kaynağa bakınız" notu konması
  önerilir.
- **20 Aralık 2026 — depoya CMNPD molekülleri KONDU (bilinçli bir
  değişiklik):** `ornek_kutuphaneler/` içinde 10, 50, 250 ve 1000
  moleküllük hazır deneme dosyaları var; içlerinde CMNPD kimliği ve
  SMILES bulunuyor. Gerekçe: aracı denemek isteyen kişi, bir şeyin
  çalışıp çalışmadığını görmek için önce cmnpd.org'dan 11 MB'lık bir
  dosya indirmek zorundaydı. **Bu, yukarıdaki "veri dosyası depoya
  girmiyor" kararından bir sapmadır** ve CMNPD'nin yeniden dağıtım
  koşulu hâlâ doğrulanmış değildir. Sınırları: en büyük dosya 1000
  molekül, yani veritabanının yaklaşık %4'ü (CMNPD 30.000'den fazla
  bileşik içerir); taşınan tek şey kimlik ve SMILES'tir, CMNPD'nin
  hesapladığı ADMET/özellik kolonları taşınmaz; her dosyanın yanında
  kaynağı ve atfı söyleyen `KAYNAK.json` durur. CMNPD'den yazılı yanıt
  gelir ve bunu istemezse: `ornek_kutuphaneler/` klasörünü silmek
  yeterlidir, arayüzdeki bölüm dosya yoksa kendiliğinden görünmez.

- Atıf: Lyu ve ark., "CMNPD: a comprehensive marine natural products
  database towards facilitating drug discovery from the ocean",
  Nucleic Acids Res. 49(D1):D509-D515 (2021), DOI 10.1093/nar/gkaa763.

## Kendi kodun için

OnkoSilico'nun kendi kodunun lisansı **henüz seçilmedi** (`DUZELTILECEKLER.md`
A34). Kod lisansı ile veri lisansları ayrı şeylerdir: ChEMBL'den türeyen
veriler, kodun lisansı ne olursa olsun CC BY-SA koşuluna bağlı kalır.
