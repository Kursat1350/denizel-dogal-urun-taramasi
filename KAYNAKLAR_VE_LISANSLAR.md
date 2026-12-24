# Kaynaklar ve lisanslar

Bu belge, OnkoSilico'nun kullandığı dış araç ve verilerin lisansını ve
nasıl anılacağını kaydeder. **Hukuki danışmanlık değildir**; tablodaki her
satırın "doğrulama" sütunu, bilginin nereden geldiğini açıkça yazar.

Son güncelleme: **23 Aralık 2026** (A35). O gün tabloda "hafızadan,
doğrulanmadı" yazan **yedi satırın hepsi** kaynağından doğrulandı ve
**ikisi yanlış çıktı** (aşağıda "Düzeltilenler").

## Temel ilke: bu proje başkasının programını dağıtmıyor

Vina ve GNINA ikilileri depoda **yoktur** (`bin/` git'e girmez). Kurulum
sırasında kendi resmi adreslerinden indirilir. Bu, yeniden dağıtım
sorunlarının büyük kısmını baştan ortadan kaldırır. Bu ilke bozulmamalıdır:
ikilileri depoya ya da dağıtım zip'ine koymak lisans koşullarını yeniden
gündeme getirir.

## Araçlar

Doğrulama yöntemi: her aracın **kendi deposundaki LICENSE dosyası**
GitHub'ın lisans ucundan okundu (23 Aralık 2026). "Hafızadan" yazan
satır kalmadı.

| Araç | Ne için | Lisans | Doğrulama | Nasıl anılır |
|---|---|---|---|---|
| AutoDock Vina | yerleştirme (aşama 4) | Apache 2.0 | **doğrulandı** (projenin GitHub sayfası, 18 Aralık 2026) | Eberhardt ve ark., J. Chem. Inf. Model., 2021; Trott ve Olson, J. Comput. Chem., 2010 |
| GNINA | yeniden skorlama (aşama 5) | Apache 2.0 ve GPL-2.0 (çift lisans) | **doğrulandı** (projenin GitHub sayfası). GPL tarafı, GNINA'nın GPL lisanslı OpenBabel'i kullanmasından geliyor | "GNINA 1.3: the next increment in molecular docking with deep learning", J. Cheminformatics, 2025 |
| RDKit | molekül işleme | **BSD-3-Clause** | **doğrulandı** 23 Aralık 2026 — `rdkit/rdkit` → `license.txt` | RDKit belgesindeki atıf |
| Chemprop | ML modeli | **MIT** | **doğrulandı** 23 Aralık 2026 — `chemprop/chemprop` → `LICENSE.txt` metni okundu | Chemprop makaleleri (Heid ve ark.) |
| Gradio | arayüz | **Apache 2.0** | **doğrulandı** 23 Aralık 2026 — `gradio-app/gradio` → `LICENSE` | — |
| Open Babel | format dönüşümü | **GPL-2.0** | **doğrulandı** 23 Aralık 2026 — `openbabel/openbabel` → `COPYING` | O'Boyle ve ark., J. Cheminformatics, 2011 |
| PLIP | etkileşim analizi | **GPL-2.0** | **doğrulandı** 23 Aralık 2026 — `pharmai/plip` → `LICENSE.txt` | Adasme ve ark., Nucleic Acids Res., 2021 |
| Meeko | reseptör/ligand hazırlama | **LGPL-2.1** | **doğrulandı** 23 Aralık 2026 — `forlilab/Meeko` → `LICENSE` | Forli laboratuvarı |
| 3Dmol.js | sitedeki 3B poz görüntüleyici (A61/3a) | **BSD-3-Clause** | **doğrulandı** 24 Aralık 2026 — `3dmol/3Dmol.js` → `LICENSE` metni okundu ("is licensed under a BSD-3-Clause license") ve npm'deki 3.0.0 sürümünün `license` alanı da `BSD-3-Clause` diyor | Rego ve Koes, Bioinformatics, 2015 ("3Dmol.js: molecular visualization with WebGL"). Dosya **sitenin kendi klasöründe** duruyor (`docs/vendor/3Dmol.es6-min.js`), CDN'den çekilmiyor; BSD-3'ün şartı gereği telif başlığı dosyanın içinde korundu ve lisans metni `docs/vendor/3Dmol-LICENSE.txt` olarak yanında yayımlanıyor |

Not (GPL/LGPL araçlar): bunlar ayrı program olarak çağrılıyor ve kodlarına
kopyalanıp OnkoSilico'nun içine gömülmüyor. Bu düzen korunmalıdır. Bir
GPL aracın kodunu OnkoSilico dosyalarına kopyalamak, kendi kodunun
lisansını etkileyebilir.

## Veriler

| Veri | Ne için | Lisans / şart | Doğrulama | Dikkat |
|---|---|---|---|---|
| **CMNPD** | denizel doğal ürün molekül kütüphanesi | **CC BY-NC-SA 4.0** | **doğrulandı** 23 Aralık 2026 — https://docs.cmnpd.org/terms-and-conditions | **TİCARİ KULLANIM YASAK.** Aşağıya bak |
| ChEMBL | hedefin biyoaktivite verisi, model eğitimi | CC BY-SA 3.0 Unported | **doğrulandı** 23 Aralık 2026 — ChEMBL "About" sayfası ve EBI ChEMBL ana sayfası, ikisi de "Creative Commons Attribution-Share Alike 3.0 Unported" diyor | Atıf ve aynı lisans koşulu. 4.0'a geçmemiş |
| B3DB | kan-beyin bariyeri modeli eğitimi | **CC0-1.0** | **doğrulandı** (B3DB GitHub sayfası, 18 Aralık 2026) | Lisans atıf şart koşmaz ama sayfa, yayında Meng ve ark., Sci. Data 8:289 (2021), DOI 10.1038/s41597-021-01069-5 alıntılanmasını ister |
| RCSB PDB | protein yapıları | **CC0 1.0 Universal** | **doğrulandı** 23 Aralık 2026 — https://www.rcsb.org/pages/usage-policy: "data files contained in the PDB archive are available under the CC0 1.0 Universal Public Domain Dedication" | Atıf **zorunlu değil, isteniyor**. Programatik uçlardan gelen veri de CC0, ama dış bir kaynaktan geliyorsa o kaynağın şartı geçerli |
| TDC derlemeleri (DILI, Ames) | toksisite etiketleri | derleme; her uç nokta kendi kaynağından | DILI'nin kaynak kurumu ABD FDA Ulusal Toksikolojik Araştırma Merkezi. Harvard Dataverse ucu bu ağdan 403 döndü (ölçüldü); scikit-fingerprints ekibinin Hugging Face aynası kullanıldı ve sayıları TDC'nin söylediğiyle birebir çıktı | Lisans metni ayrıca doğrulanmadı |

### Düzeltilenler (bu belge yanlış yazıyordu)

1. **RCSB PDB "herkese açık veri, atıf yeterli" değil, resmen CC0 1.0.**
   Bu iyi yönde bir düzeltme: CC0 kamuya bırakmadır, atıf bile hukuken
   zorunlu değildir (RCSB yine de istiyor ve biz veriyoruz). Eskiden
   "hafızadan" yazıyordu.
2. **CMNPD'nin lisansı "BULUNAMADI" değilmiş — vardı ve bulundu.**
   18 Aralık'ta `cmnpd.org` taranmış, hiçbir şey çıkmamıştı. Sebebi
   ölçüldü: site JavaScript ile çiziliyor, düz indirmeyle sayfa
   **boş** geliyor (metin olarak yalnızca "CMNPD" kelimesi dönüyor).
   23 Aralık'ta sayfa gerçek bir tarayıcıda açıldı ve çerez şeridinin
   içindeki bağlantı şartlar belgesine götürdü:
   `https://docs.cmnpd.org/terms-and-conditions`. Yani "bulunamadı"
   demek "yok" demek değilmiş; arama yöntemi yetersizmiş.

### CMNPD: lisans bulundu ve ağır

**Şartların kendi cümlesi** (docs.cmnpd.org/terms-and-conditions,
"Data Licensing"): veri "Creative Commons
Attribution-NonCommercial-ShareAlike 4.0 International license" ile
veriliyor; devamında kullanıcının içeriği "kendi kişisel, ticari
olmayan, bilgilendirici ya da akademik kullanımı için" basabileceği ya
da indirebileceği yazıyor.

Bu üç koşul demek:

- **BY (atıf):** kaynağı ve atfı göstermek zorunlu. Yapılıyor
  (`NOTICE`, `KAYNAK.json`, yayınlanan sayfaların altbilgisi).
- **NC (ticari değil):** CMNPD verisi ticari olarak kullanılamaz.
  **Kodun Apache 2.0 olması bunu değiştirmez** — kod serbest, veri
  değil. Ticari kullanım düşünen kişi `ornek_kutuphaneler/` klasörünü
  çıkarıp kendi kütüphanesini koymak zorundadır.
- **SA (aynı lisans):** CMNPD verisinden türetilen veri de aynı
  lisansla verilmelidir.

**Projede nerede duruyor:**

- Ham veri dosyası (`input/`) depoya **girmiyor**.
- `ornek_kutuphaneler/` içinde 10, 50, 250 ve 1000 moleküllük deneme
  dosyaları **var** (20 Aralık'ta bilerek kondu): içlerinde CMNPD
  kimliği ve SMILES bulunuyor. En büyüğü veritabanının ~%4'ü; CMNPD'nin
  hesapladığı ADMET/özellik kolonları taşınmıyor.
- Yayınlanan sonuç sayfalarında CMNPD kimlikleri ve SMILES görünüyor.

**Arat'ın kararı (23 Aralık 2026):** dosyalar **kalacak**, ama lisans
açıkça yazılacak. Yapıldı: `KAYNAK.json` artık lisansı ve "ticari
kullanım yasak" cümlesini taşıyor; yayınlanan her sayfanın altbilgisi
CC BY-NC-SA 4.0'ı ve ticari yasağı adıyla yazıyor (eskiden yalnızca
"kendi kullanım koşullarına bakınız" diyordu, yani okuyucuya hiçbir şey
söylemiyordu). CMNPD ekibine yine de yazılacak (A35/CMNPD-mektup).

**İletişim (doğrulandı, docs.cmnpd.org/contact):** Dr. Zhenming Liu
(zmliu@bjmu.edu.cn) ve Mr. Chuanyu Lyu (cy.lyu@pku.edu.cn), Peking
University Health Science Center, School of Pharmaceutical Sciences.

**Sürüm notu:** CMNPD'nin kendi ana sayfası "Current Release: CMNPD 1.0 |
Last update: 2020-09-01" diyor; şartlar sayfası "5 yıl önce güncellendi"
yazıyor. Yani bu şartlar 20 Aralık'ta dosyalar konurken de yürürlükteydi.

- Atıf: Lyu ve ark., "CMNPD: a comprehensive marine natural products
  database towards facilitating drug discovery from the ocean",
  Nucleic Acids Res. 49(D1):D509-D515 (2021), DOI 10.1093/nar/gkaa763.
  (Cilt/sayı/sayfa 23 Aralık'ta Crossref'ten doğrulandı.)

### AÇIK SORU: iki "aynı lisans" koşulu aynı sayfada

Bu, A35'in kapanmayan tek parçası ve **kod yazarak çözülemez.**

Yayınlanan `veri.json` dosyalarının her satırı iki kaynağı yan yana
koyuyor: `ligand_id` ve `smiles` **CMNPD'den** (CC BY-NC-SA 4.0,
ticari değil), `chemprop_pred` ise **ChEMBL'le eğitilmiş** bir modelin
çıktısı (CC BY-SA 3.0, ticari serbest). İkisinin de "aynı lisans"
(ShareAlike) koşulu var ve bu iki koşul **birbirini istemiyor**:
CC BY-SA 3.0, türetilmiş işin daha kısıtlayıcı bir lisansa (NC)
konmasına izin vermez.

Ölçülen gerçek, abartmamak için: **ham ChEMBL aktivite değerleri
yayınlanmıyor.** 23 Aralık'ta beş hedefin hepsi sayıldı — yayınlanan
toplam **190 kolonda** (5 hedef × 38 kolon) ChEMBL'den gelen tek bir
ham IC50/Ki/pChEMBL değeri yok; molekül satırlarında hiçbir ChEMBL
alanı yok. ChEMBL'den yayına çıkan iki şey var, ikisi de ham veri
değil: künyedeki `egitim_verisi` (kaç molekülle eğitildiği — tek bir
**sayı**: 4 215 ile 9 676 arası) ve referans ilacın ChEMBL **kimliği**
(ör. `CHEMBL553` = erlotinib), yani bir ad, bir ölçüm değil. Geri
kalan her sayı modelin kendi tahminidir. Yani A35'in "ham değerler
yeniden yayınlanıyor mu" sorusunun cevabı **hayır**.

Ama bir modelin çıktısının, eğitim verisinin "türetilmiş işi" sayılıp
sayılmayacağı **lisans metinlerinden okunamaz**; bu, makine öğrenmesi
ile telif hakkının kesiştiği ve henüz oturmamış bir konu. Bu belge
böyle bir soruya kendi başına cevap **uydurmayacak.** Yapılacak:
üniversitenin hukuk/teknoloji transfer birimine sorulması (A34/d ile
aynı görüşme).

## Kendi kodun için

**Seçildi (Arat, 23 Aralık 2026): Apache License 2.0.** Tam metin
depodaki `LICENSE` dosyasında; apache.org'dan birebir indirildi ve
değiştirilmedi (sha256
`cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`).
Telif ve atıf notları `NOTICE` dosyasında.

Neden bu: Vina ve GNINA da Apache 2.0; alanın standardı. Atıf şartı
veriyor, patent hakkı veriyor, kimsenin kullanmasını engellemiyor.
Ticari kullanımı engellemez — engellemesi istenseydi PolyForm
Noncommercial seçilirdi; Arat bunu seçmedi.

Kod lisansı ile veri lisansları ayrı şeylerdir: ChEMBL'den türeyen
veriler CC BY-SA 3.0, CMNPD'den türeyenler CC BY-NC-SA 4.0 koşuluna
bağlı kalır, kodun lisansı ne olursa olsun.

**Telif satırı: `Copyright 2026 Arat Ersin Çil (GitHub: Kursat1350)`.**

Önce buraya kullanıcı adı yazılmış ve gerekçesi "depo herkese açık,
gerçek adı yazmak Arat adına kalıcı bir kişisel veri kararı olurdu"
diye konmuştu. **O gerekçe yanlıştı ve aynı gün düzeltildi:** gerçek ad
`DEVAM.md` satır 3240'ta ("Kursat1350 — Arat Ersin Çil") zaten yazılı
ve o dosya 9 Aralık'tan beri herkese açık. Yani kullanıcı adı kullanmak
hiçbir şeyi gizlemiyordu; yalnızca telif notunu zayıflatıyordu. Arat
sorulduğunda gerçek adı seçti. Takma adla telif hukuken geçerlidir, ama
bir ihlalde "bu Kursat1350 kim" sorusunu ayrıca ispatlamak gerekir;
gerçek ad bu adımı ortadan kaldırır.
