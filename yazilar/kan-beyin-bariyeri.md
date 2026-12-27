---
baslik: Kan-beyin bariyeri: beyne varmak neden bu kadar zor?
ozet: Beyin damarlarının duvarı çoğu ilacı geçirmez. Glioblastomada bir molekülün proteine tutunması bu yüzden yetmez, önce tümöre ulaşması gerekir.
ilk_yayin: 2026-12-27
son_gozden_gecirme: 2026-12-27
taslak: hayir
kaynaklar:
  - Abbott ve ark., Structure and function of the blood-brain barrier, Neurobiology of Disease (2010) | https://doi.org/10.1016/j.nbd.2009.07.030
  - Pardridge, The blood-brain barrier: bottleneck in brain drug development, NeuroRx (2005) | https://doi.org/10.1602/neurorx.2.1.3
  - Sarkaria ve ark., Is the blood-brain barrier really disrupted in all glioblastomas?, Neuro-Oncology (2018) | https://doi.org/10.1093/neuonc/nox175
  - van Tellingen ve ark., Overcoming the blood-brain tumor barrier for effective glioblastoma treatment, Drug Resistance Updates (2015) | https://doi.org/10.1016/j.drup.2015.02.002
  - Wager ve ark., Moving beyond rules: the development of a central nervous system multiparameter optimization (CNS MPO) approach, ACS Chemical Neuroscience (2010) | https://doi.org/10.1021/cn100008c
  - de Gooijer ve ark., ABCB1 attenuates the brain penetration of the PARP inhibitor AZD2461, Molecular Pharmaceutics (2018) | https://doi.org/10.1021/acs.molpharmaceut.8b00742
  - Meng ve ark., A curated diverse molecular database of blood-brain barrier permeability with chemical descriptors, Scientific Data (2021) | https://doi.org/10.1038/s41597-021-01069-5
ogreneceksin:
  - Bariyerin neden var olduğunu ve nasıl çalıştığını
  - Tümördeki sızıntının neden yanıltıcı olduğunu
  - Bir molekülün hangi özelliklerinin geçişi zorlaştırdığını
  - Aracımızdaki bariyer kapısının neyi bilip neyi bilmediğini
seri: Bir adayın yolu
sira: 3
canli_ornek_hedef: egfr
---

Beyindeki sinir hücreleri çevrelerindeki sıvının bileşimine çok duyarlıdır. Kanda ise yemekten sonra, hastalıkta ya da ilaç alınca her şey değişir. Beyin kendini bu değişimlerden damar duvarıyla korur [1].

## Duvar nasıl kuruluyor?

Beyindeki kılcal damarların iç yüzünü döşeyen hücreler birbirine çok sıkı bağlanır, aralarından madde sızması zordur. Hücrelerin zarında ayrıca taşıyıcı proteinler bulunur. Bunların bir kısmı beynin ihtiyaç duyduğu maddeleri içeri alır, bir kısmı istenmeyenleri kana geri atar [1]. Bu yapının tamamına **kan-beyin bariyeri** deniyor.

Bariyer ilaçları da yabancı sayıyor. 2005 tarihli bir derlemeye göre küçük moleküllü ilaçların yüzde 98'inden fazlası beyne geçemiyor. Antikor gibi büyük moleküllerde bu oran yüzde yüze yakın [2].

## Ama tümör bariyeri bozmuyor mu?

Bir kısmını bozuyor, yanılgı da buradan doğuyor.

Glioblastoma hastasına görüntüleme sırasında kontrast madde verilir. Bu madde normalde beyne giremez, tümörün içinde ise birikir. Buna bakıp bariyerin tümörde tamamen yıkıldığını ve ilaçların rahatça gireceğini düşünmek kolay. Klinik verileri bir araya getiren 2018 tarihli bir derleme bunun doğru olmadığını savunuyor: her hastada tümörün, bariyeri sağlam kalmış bölgeleri de var ve bariyeri zor geçen ilaçlar oradaki hücrelere yeterince ulaşmıyor [3].

Sızıntı daha çok tümörün merkezinde. Glioblastoma hücreleri merkezden uzağa, sağlam görünen beyin dokusunun içine de yayılıyor ve oradaki damarlar normal bariyere daha çok benziyor [4].

## Bir molekülün geçişini ne zorlaştırır?

Kesin bir formül yok, ama bazı özellikler tekrar tekrar karşımıza çıkıyor. Pfizer araştırmacılarının 2010'da önerdiği puanlama altı özelliğe bakıyor [5]:

- molekülün ağırlığı
- yağda ne kadar çözündüğü
- aynı ölçünün kanın asitlik derecesindeki değeri
- yüzeyinin ne kadarının elektrikçe kutuplu olduğu
- hidrojen bağı kurmak için verebileceği hidrojen sayısı
- bazlık derecesi, yani kanda artı yük taşımaya ne kadar yatkın olduğu

Araştırmacılar bu puanı piyasadaki 119 beyin ilacına uyguladı. İlaçların yüzde 74'ü yüksek puan aldı [5]. Demek ki kabaca dörtte biri, kâğıt üstünde pek uygun görünmediği hâlde ilaç olmuş. Bu tür kurallar olasılıkları anlatır, son sözü söylemez.

## Geçmek de yetmeyebilir

Bariyerdeki bazı pompalar, içeri giren molekülü geri atar. En bilineni P-gp adlı proteindir.

AZD2461 adlı deneysel molekül buna iyi bir örnek. Laboratuvarda hücre zarından rahatça geçiyordu. Hayvan deneyinde ise P-gp onu dışarı attığı için beyne az ulaştı ve araştırmacılar glioblastoma için geliştirilmesini desteklemedi [6].

## Bizim aracımız ne yapıyor?

EGFR gibi tümör hücresinin kendisinde bulunan bir hedef seçildiğinde, moleküller önce kan-beyin bariyeri kapısından geçiyor. Kapının iki parçası var. Birincisi yukarıdakilere benzer özelliklere konmuş sınırlar. İkincisi bir yapay öğrenme modeli. Model, beyne geçip geçmediği daha önce bildirilmiş 7.807 molekülü toplayan açık bir veri kümesiyle eğitiliyor [7].

Tümör damarlarıyla ilgili olan VEGFR2'de bu kapıyı kullanmıyoruz, çünkü o hedef damar duvarındaki hücrenin kana bakan yüzünde çalışıyor. Molekülün oraya varmak için beyin dokusuna geçmesi şart değil. Bu bizim yorumumuz ve bariyerin o hedefte önemsiz olduğu anlamına gelmiyor: VEGFR2 adaylarının beyne geçişini hiç tahmin etmiyoruz.

Kapının sınırlarını bilmek önemli:

- "Kapıdan geçti" demek "beyne geçer" demek değildir. Bu bir tahmindir, deney değildir.
- Molekülün P-gp ile etkileşme ihtimalini ayrıca tahmin edip yanına yazıyoruz, ama bu uyarı hiçbir molekülü elemiyor.
- Kapıda kalan molekül rapordan silinmiyor. Neden elendiği tabloda yazıyor.

Yan etki için baktığımız AChE ve MAO-B'de ise işler tersine döner. Orada bariyeri geçebilmek iyi haber değildir, çünkü istenmeyen etki ancak molekül beyne girerse ortaya çıkar.

Bütün sınırları ve gerekçelerini [araç sayfasındaki](../hesapla.html) "Nasıl çalışıyor" sekmesinde bulabilirsin.
