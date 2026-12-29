# A90 — Yapılan: "Öğren" yazılarından üç kısa, sessiz video

Tarih: 29 Aralık 2026. Görev: `A90_VIDEO_GOREVI.md`. Sorular: `A90_SORULAR.md`.
Bu dosyayı düz oturum okuyup `DUZELTILECEKLER.md`'ye işleyecek.

## 1. Sonuç

Üç yazının videosu Türkçe ve İngilizce üretildi, toplam altı dosya. Hepsi 1080x1920, saniyede 30 kare,
H.264, 19,9 saniye ve ses izi yok.

| Seri | Türkçe | İngilizce | Boyut |
| --- | --- | --- | --- |
| Öğren · 01 | `videolar/cikti/tr/denizden-gelen-ilaclar.mp4` | `videolar/cikti/en/denizden-gelen-ilaclar_ONAYSIZ.mp4` | 1,4 MB |
| Öğren · 02 | `videolar/cikti/tr/hedef-protein-nedir.mp4` | `videolar/cikti/en/hedef-protein-nedir_ONAYSIZ.mp4` | 4,3 MB |
| Öğren · 03 | `videolar/cikti/tr/kan-beyin-bariyeri.mp4` | `videolar/cikti/en/kan-beyin-bariyeri_ONAYSIZ.mp4` | 1,5 MB |

- **Nasıl izlenir:** dosyaya çift tıklamak yeter, Windows'un kendi video oynatıcısı açar.
- **Depoda yoklar:** mp4'ler yalnızca bu bilgisayarda duruyor. GitHub'a sahne dosyaları ve betik gidiyor.
- **İngilizceler paylaşılmamalı:** İngilizce yazılar hâlâ taslak. Adlarındaki `_ONAYSIZ` bunu söylüyor.

## 2. Videolarda ne var

Her karede şunlar duruyor: seri adı, onkosilico.me, kaynak satırı ve "Bilgisayar tahmini, tedavi değildir."
İngilizcesi "A computer prediction, not a treatment." Son sahnede bunlara özet cümle ve "Merak eden birine
gönder" ekleniyor.

### Öğren · 01, `denizden-gelen-ilaclar`

| Saniye | Ekrandaki yazı | Dayandığı cümle (yazıdan) |
| --- | --- | --- |
| 0,0-2,5 | Denizden ilaç çıkar mı? | Yazının başlığı |
| 2,5-5,5 | Sitarabin. İzi: Karayip süngeri. Onay: bazı lösemi türleri | Tablodaki sitarabin satırı |
| 5,5-9,2 | Trabektedin. İzi: Karayip tulumlusu (deniz hayvanı). Onay: yumuşak doku sarkomu | Tablodaki trabektedin satırı; "Tulumlu, … bir deniz hayvanıdır." |
| 9,2-12,2 | Eribulin. İzi: Japonya'dan bir sünger. Onay: ilerlemiş meme kanseri | Tablodaki eribulin satırı |
| 12,2-15,2 | Deniz canlılarından 31.561 molekül. CMNPD veri tabanı, ilk sürüm | "…ilk sürümünde 31.561 molekül ve bunların bulunduğu 3.354 tür kayıtlı" |
| 15,2-19,9 | Denizdeki molekül bir başlangıç noktası. | "Denizde bulunan molekül bu örneklerde bir başlangıç noktası." |

- **Görsel:** üç ilacın gerçek yapısı. Yapılar ChEMBL'den alındı (Arat izin verdi), RDKit ile çizildi.
  31.561 sahnesinde her nokta bir molekül; nokta sayısı da tam 31.561.
- **ChEMBL numaraları:** sitarabin CHEMBL803, trabektedin CHEMBL450449, eribulin CHEMBL1683590. Sürüm ChEMBL_37.
- **Doğrulama:** hesapladığım molekül ağırlıkları ChEMBL'inkiyle aynı (243,22; 761,85; 729,91). Eribulin,
  yazıdaki "yaklaşık 730 g/mol" ile de uyuşuyor. Çizilen yapının kaynaktaki yapıyla aynı olduğunu test ölçüyor.
- **Tablodaki diğer iki ilaç yok:** brentuksimab vedotin ve zikonotid için süre yetmedi.

### Öğren · 02, `hedef-protein-nedir`

| Saniye | Ekrandaki yazı | Dayandığı cümle (yazıdan) |
| --- | --- | --- |
| 0,0-2,5 | Hedef protein nedir? | Yazının başlığı |
| 2,5-6,5 | İlacın tutunup işini değiştirdiği moleküle hedef denir. Çoğu zaman bir proteindir. | "Tutunup işini değiştirdiği moleküle hedef denir. Hedef çoğu zaman bir proteindir." |
| 6,5-11,9 | Cebine uygun bir molekül oturursa protein iş göremez. | "İçine uygun bir molekül oturursa protein iş göremez." |
| 11,9-14,9 | 2017 sayımı: 893 hedef, ABD'de onaylı 1.578 ilaç için | "…ABD'de onaylı 1.578 ilaç, toplam 893 hedef üzerinden çalışıyor." |
| 14,9-19,9 | Çoğu ilaç bir proteine tutunarak iş görür. | "İlaçların çoğu vücutta belli bir proteine tutunarak iş görür." |

- **Görsel:** EGFR proteininin gerçek atom koordinatları (`egfr/docking/1M17.pdb`) yavaşça iki yana dönüyor.
  Soluk çizgiler protein, turuncu olan kristal yapıdaki erlotinib (`ligand_AQ4_crystal.sdf`).
- **Kontrol:** PDB dosyasının kendi başlığı bu ligandın adını ERLOTINIB diye veriyor.
- **893 sahnesi:** ekranda tam 893 nokta var, her biri bir hedef.

### Öğren · 03, `kan-beyin-bariyeri`

| Saniye | Ekrandaki yazı | Dayandığı cümle (yazıdan) |
| --- | --- | --- |
| 0,0-2,5 | Beyne varmak neden bu kadar zor? | Yazının başlığı |
| 2,5-5,7 | Beyin damarlarının hücreleri birbirine çok sıkı bağlanır. | "Beyindeki kılcal damarların iç yüzünü döşeyen hücreler birbirine çok sıkı bağlanır…" |
| 5,7-8,9 | Küçük moleküllü ilaçların %98'inden fazlası beyne geçemiyor | "…küçük moleküllü ilaçların yüzde 98'inden fazlası beyne geçemiyor." |
| 8,9-15,9 | 200 molekül, 139 kuralı geçti, 110 modeli de geçti. Geçmeyenler silinmedi, etiketlendi. | "Kapının iki parçası var…"; "Kapıda kalan molekül rapordan silinmiyor." |
| 15,9-19,9 | Beyin damarları çoğu ilacı geçirmez. | "Beyin damarlarının duvarı çoğu ilacı geçirmez." |

- **Kapı sahnesi:** 200 noktanın her biri örnek kütüphanedeki gerçek bir molekül
  (`egfr/results/cmnpd_admet_full.csv`). Kuralı ya da modeli geçmeyen nokta kaybolmuyor, içi boşalıyor.
  Böylece "kapı elemez, etiketler" ilkesi gözle de görünüyor.
- **Sınır notu:** "200 moleküllük örnek kütüphane, 23.12.2026; tam kütüphane değil."
- **Damar çizimi şematik:** üç videodaki tek temsilî çizim bu ve altında "Damar çizimi şematik, ölçekli
  değil" yazıyor. 60 noktadan yalnızca biri karşıya geçiyor ki "%98'inden fazlası" ile çelişmesin.

## 3. Sayılar nereden okunuyor

| Sayı | Dosya |
| --- | --- |
| 200, 139, 110 ve 23.12.2026 | `egfr/logs/02_bbb_admet_summary.json` |
| 31.561 | `yazilar/denizden-gelen-ilaclar.md` |
| 893 | `yazilar/hedef-protein-nedir.md` |
| %98 | `yazilar/kan-beyin-bariyeri.md` |
| 1M17 | `egfr/docking/1M17.pdb` |
| ChEMBL_37 | `videolar/veri/ilac_yapilari.json` |

- **Elle duran iki sayı:** 1.578 ve 2017 sahne dosyasında yazılı. İkisi de dayandıkları cümlede birebir
  geçiyor, test bunu ölçüyor.
- **Görevden sapma, Arat'ın kararıyla:** görev, birinci videodaki kütüphane sayısının
  `cmnpd_standardized.csv` satır sayısından okunmasını istiyordu. O dosyada yalnızca 200 moleküllük örnek
  kütüphane var. Arat'a sordum, yazıdaki 31.561'i seçti.
- **Koruma:** kapı tablosu ile koşum özeti birbirini tutmazsa ya da veri dosyası yoksa üretim duruyor.

## 4. Nasıl yapıldı

- **Betik:** `src/video_uret.py`. Tek video için `py -3 src/video_uret.py --yazi kan-beyin-bariyeri --dil tr`,
  hepsi için `py -3 src/video_uret.py --hepsi`. Altı videonun üretimi bu bilgisayarda 5 dakika 21 saniye sürdü.
- **Sahne dosyaları:** `videolar/sahneler/*.json`. Ekrandaki bir cümleyi değiştirmek için yalnızca burası değişir.
- **Çizim aracı Pillow:** her yazının kapladığı kutuyu piksel olarak veriyor, güvenli alan bu yüzden
  ölçülebiliyor. Kare kare çizimde matplotlib'e göre daha hafif olmasını da bekledim; ikisinin hızını
  karşılaştırıp ölçmedim.
- **ffmpeg:** Arat'ın izniyle `imageio-ffmpeg` 0.8.2 kuruldu. Paketin lisansı BSD-2-Clause, içindeki ffmpeg
  programınınki GPL 3 ya da üstü. Program depoya konmadı, yalnızca komut olarak çağrılıyor.
- **Renkler:** sitenin "Deniz" teması, `docs/temalar.css` dosyasından okunuyor.
- **Yazı tipi:** DejaVu Sans.

## 5. Ölçümler

| Ölçü | Sonuç | Sınır |
| --- | --- | --- |
| Toplam süre | altı videoda da 19,9 sn | 15-20 sn |
| En kısa sahne | 2,5 sn | en az 2,5 sn |
| En hızlı sahne | saniyede 3,0 kelime | en çok 3 |
| En düşük karşıtlık (yazı ile arkasındaki pikseller) | 7,1 / 8,6 / 8,5 (video 1 / 2 / 3) | 4,5 (WCAG AA) |
| Yazıların yeri | hepsi güvenli alanda, birbirine ve çizime binmiyor | üst 250, alt 450, yanlar 90 piksel |

- **Okuma hızının sınırı:** hız yalnızca sahne yazılarıyla hesaplandı. Her karede duran küçük yazılar da
  eklenirse video boyunca saniyede 3,5-4,0 kelime düşüyor (`A90_SORULAR.md`, madde 5).
- **Kenar payları tahmin:** platformların ölçüsü değil. Betikteki tek satırdan (`GUVENLI`) değişiyor.

## 6. Testler

- **Tam paket:** commit'ten önce bir kez koşuldu. 45 süitin 45'i geçti, 5443 tekil kontrol, kalan yok.
  Yalnızca `test_sunucu.py`'nin canlı sunucu bölümü atlandı; o bölüm yerel sunucu açıkken koşuyor ve bu işle
  ilgisi yok.
- **Yeni süitin sonucu:** 153 kontrol, hepsi geçti. Altı mp4'ün boyutunu, süresini ve sessizliğini de ölçüyor.

- **Yeni süit:** `tests/test_video.py`, koşucuya ve `tests/README.md`'ye kaydedildi.
- **Yakalıyor mu:** geçici bir kopyada bilerek üç hata yaptım (yanlış sayı, yazıda olmayan cümle, 2,4 saniyelik
  sahne). Süit üçünde de kaldı.
- **Veri yoksa:** `egfr/` klasörü ya da ffmpeg olmayan bir makinede ilgili bölümler "ATLANDI" diye yazılıyor.

**Üretirken bulunup düzeltilenler:**

- Sayaç dönerken ekranda bir an "%51'inden fazlası beyne geçemiyor" yazıyordu. Ekran görüntüsü alınsa yanlış
  bir iddia olurdu. Yüzde artık baştan doğru duruyor, kapı etiketleri de sayaç durunca geliyor.
- Trabektedinin çiziminde halkalar üst üste biniyordu, çizim yerleşimi değişti.
- Birinci videonun kapanışında kabarcıklar yazının arkasından geçip karşıtlığı 2,9'a düşürüyordu, kaldırıldı.

## 7. Denenmeyenler

- **Telefonda bakılmadı.** Videolardan yalnızca durgun kareler çıkarıp baktım; oynatıp akışını izlemedim.
- **Platformlara yüklenmedi.** Instagram, YouTube, TikTok ve X'in videoyu yeniden sıkıştırınca nasıl
  göstereceği bilinmiyor. En riskli yer, çok ince noktalı 31.561 sahnesi.
- **Müzik yok.** Görev gereği ayrı adımda seçilecek.
- **Kimseye izletilmedi.** Cümlelerin konuyu bilmeyen birine anlaşılır gelip gelmediği denenmedi.

## 8. Not: listenin dışında açılan iki dosya

Görevin "okuyabileceğin" listesinde olmayan iki dosyaya da baktım: `docs/simge.svg` (logo) ve
`egfr/logs/01_data_prep_summary.json`. İkisini de değiştirmedim ve videolarda kullanmadım.
