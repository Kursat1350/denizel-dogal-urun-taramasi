---
baslik: Docking nedir, skoru neyi söylemez?
ozet: Docking, bir molekülün proteinin cebine nasıl oturabileceğini bilgisayarda dener ve bir puan verir. Puanın ne işe yaradığını ve neden tek başına bir sonuç olmadığını anlatıyoruz.
ilk_yayin: 2026-12-27
son_gozden_gecirme: 2026-12-27
taslak: hayir
kaynaklar:
  - Trott ve Olson, AutoDock Vina: improving the speed and accuracy of docking, Journal of Computational Chemistry (2010) | https://doi.org/10.1002/jcc.21334
  - Bender ve ark., A practical guide to large-scale docking, Nature Protocols (2021) | https://doi.org/10.1038/s41596-021-00597-z
  - Warren ve ark., A critical assessment of docking programs and scoring functions, Journal of Medicinal Chemistry (2006) | https://doi.org/10.1021/jm050362n
  - Su ve ark., Comparative assessment of scoring functions: the CASF-2016 update, Journal of Chemical Information and Modeling (2019) | https://doi.org/10.1021/acs.jcim.8b00545
ogreneceksin:
  - Programın molekülü cebe nasıl yerleştirdiğini
  - Skorun birimini ve ne kadar yanılabildiğini
  - Yöntemi nasıl denetlediğimizi
  - İlaçtan iyi skor almanın neden ilaçtan iyi olmak demek olmadığını
seri: Bir adayın yolu
sira: 5
canli_ornek_hedef: egfr
olculen_sayilar:
  - egfr.ilac
  - egfr.ilac_skoru
  - egfr.ilaci_gecen
---

Elinde bir kilit ve binlerce anahtar var. Hepsini tek tek denemeye vaktin yok. Anahtarların ve kilidin üç boyutlu şeklini biliyorsan bilgisayara şunu sorabilirsin: hangileri deliğe sığar gibi duruyor?

Docking (Türkçesi yerleştirme) kabaca bunu yapar. Kilit hedef proteindir, anahtar da küçük molekül.

## Program ne yapıyor?

Bizim kullandığımız programın adı AutoDock Vina. Molekülü proteinin cebinde çok sayıda farklı duruşta dener. Molekülü döndürür, bükülebilen bağlarını çevirir ve her duruş için bir puan hesaplar. Sonunda en iyi puanlı duruşları verir. Bu hesapta protein büyük ölçüde hareketsiz kabul edilir [1]. Gerçekte proteinler kıpırdar, yani anahtar benzetmesindeki kilit aslında biraz yumuşaktır.

Puanın birimi kcal/mol'dür, bir enerji birimi. Sayı ne kadar eksiyse program o kadar iyi bir tutunma öngörüyor demektir. Yani eksi dokuz, eksi yediden iyi bir puandır.

## Puana ne kadar güvenebiliriz?

İki ayrı soru var ve cevapları farklı.

**Molekül cebe nasıl oturuyor?** Docking bunda fena değil. Vina'yı yazanlar programı, doğru duruşu deneyle bilinen örneklerde sınadı. Programın ayarlanmasında kullanılmamış 116 örneğin yüzde 80'inde Vina doğru duruşa yakın bir sonuç buldu [1].

**Molekül ne kadar güçlü tutunuyor?** Burada docking zayıf. Aynı makalede Vina'nın tutunma gücü tahminindeki hata 2,85 kcal/mol olarak veriliyor [1]. Oda sıcaklığı için hesaplarsan bu, tutunma gücünde yüz kattan fazla oynama demek.

Bağımsız sınamalar da aynı yönde. 10 docking programının ve 37 puanlama yönteminin denendiği bir çalışmada, hiçbiri tutunma gücünü işe yarar biçimde tahmin edemedi [3]. 2019'da yayımlanan daha yeni bir karşılaştırma da puanlama yöntemlerinin doğru duruşu seçmede, güç sıralamasına göre daha başarılı olduğunu buldu [4].

## O zaman neden kullanıyoruz?

Çünkü çok büyük bir yığını küçültmeye yarıyor. 2021'de yayımlanan bir uygulama rehberi bunu açıkça söylüyor: docking bir listeyi güvenilir biçimde baştan sona sıralayamaz, ama tutunması olası küçük bir grubu, tutunması pek beklenmeyen büyük kalabalıktan ayırabilir [2]. Rehbere göre yöntemin gerçek sınavı deneydir [2].

Bizim listelerimizi de böyle oku. Birinci sıradaki molekül üçüncü sıradakinden iyi olmayabilir. Listenin başındaki grup, listeye giremeyenlere göre daha önce bakmaya değer.

## Yöntemi nasıl denetliyoruz?

Taramaya başlamadan önce küçük bir sınav yapıyoruz. Proteinin deneyle çözülmüş yapısında, cebin içinde zaten bir molekül duruyor. Onu çıkarıp programa yeniden yerleştirtiyoruz ve bulduğu yeri gerçek yeriyle karşılaştırıyoruz. Aradaki fark 2 Å'den küçükse sınav geçilmiş sayılıyor; bu, alanda sık kullanılan bir ölçü [1]. Å (angström) metrenin on milyarda biridir. Sınavı geçemeyen hedefte tarama durur.

Bu sınav yalnızca bir şeyi gösterir: program bu cepte, bilinen bir molekülü doğru yere koyabiliyor. Yeni moleküllerin gerçekten tutunduğunu göstermez.

## Bilinen ilaçla karşılaştırmak

Her taramaya, o hedef için bilinen bir ilacı da koyuyoruz. EGFR'de bu ilaç erlotinib. Aşağıdaki kutuda ilacın aldığı puanı ve kaç adayın ondan iyi puan aldığını göreceksin.

O satırı okurken dikkatli ol. "İlaçtan iyi puan aldı" cümlesi "ilaçtan daha etkili" anlamına gelmez. İki nedeni var. Puandaki hata, moleküller arasındaki farktan büyük olabiliyor. Ayrıca erlotinib laboratuvarda ve hastalarda denenmiş bir ilaç; bizim adaylarımız için elde yalnızca bir bilgisayar puanı var.

Bir adayı ciddiye almak için sıradaki adım laboratuvarda gerçek bir tutunma deneyidir. Bu sitedeki hiçbir molekül için o adımı biz atmadık.
