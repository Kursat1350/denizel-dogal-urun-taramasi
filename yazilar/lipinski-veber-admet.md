---
baslik: Bir molekül ilaca ne kadar benziyor? Lipinski, Veber ve ADMET
ozet: Proteine iyi tutunan bir molekül bağırsaktan emilmiyorsa ya da kalbe zarar veriyorsa ilaç olamaz. Bunu önceden kestirmek için kullanılan kuralları ve bu kuralların nerede yanıldığını anlatıyoruz.
ilk_yayin: 2026-12-27
son_gozden_gecirme: 2026-12-27
taslak: hayir
kaynaklar:
  - Lipinski ve ark., Experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings, Advanced Drug Delivery Reviews (2001) | https://doi.org/10.1016/s0169-409x(00)00129-0
  - Veber ve ark., Molecular properties that influence the oral bioavailability of drug candidates, Journal of Medicinal Chemistry (2002) | https://doi.org/10.1021/jm020017n
  - Ganesan, The impact of natural products upon modern drug discovery, Current Opinion in Chemical Biology (2008) | https://doi.org/10.1016/j.cbpa.2008.03.016
  - Doak ve ark., Oral druggable space beyond the rule of 5, Chemistry & Biology (2014) | https://doi.org/10.1016/j.chembiol.2014.08.013
  - Sanguinetti ve Tristani-Firouzi, hERG potassium channels and cardiac arrhythmia, Nature (2006) | https://doi.org/10.1038/nature04710
  - Zanger ve Schwab, Cytochrome P450 enzymes in drug metabolism, Pharmacology & Therapeutics (2013) | https://doi.org/10.1016/j.pharmthera.2012.12.007
  - Mortelmans ve Zeiger, The Ames Salmonella/microsome mutagenicity assay, Mutation Research (2000) | https://doi.org/10.1016/s0027-5107(00)00064-6
ogreneceksin:
  - Lipinski'nin beşler kuralının dört maddesini ve neyi sorduğunu
  - Kurala uymayan doğal ürünlerin de ilaca dönüşebildiğini
  - ADMET'in beş harfinin ne anlama geldiğini
  - Elemek ile uyarı yazmak arasındaki farkı
seri: Bir adayın yolu
sira: 4
---

Bir molekülün hedef proteine çok iyi tutunduğunu düşün. Hapı yuttun, ama molekül bağırsaktan kana geçmedi. Ya da geçti ve karaciğer onu birkaç dakikada parçaladı. İki durumda da o iyi tutunmanın bir faydası olmaz.

Bu yüzden ilaç arayanlar proteine tutunmanın yanında ikinci bir soru daha sorar: bu molekül vücutta ilaç gibi davranabilir mi?

## Lipinski'nin beşler kuralı

Christopher Lipinski ve arkadaşları, ağızdan alınan bir molekülün kötü emilme ihtimalini artıran dört özellik belirledi. Sınırların hepsi beş ya da beşin katıdır, kuralın adı da buradan gelir [1].

| Özellik | Sınır | Sade anlatımı |
| --- | --- | --- |
| Molekül ağırlığı | en fazla 500 [1] | Büyük molekül zardan zor geçer |
| Yağda çözünme ölçüsü (logP) | en fazla 5 [1] | Fazla yağsever molekül suda zor çözünür |
| Hidrojen bağı veren grup | en fazla 5 [1] | Suya sıkı tutunan molekül zara zor girer |
| Hidrojen bağı alan grup | en fazla 10 [1] | Aynı nedenle |

Kuralın ne sorduğuna dikkat et. Konusu yalnızca emilim. Molekülün hastalığa iyi gelip gelmediği ya da güvenli olup olmadığı hakkında hiçbir şey söylemiyor.

## Veber'in eklediği

2002'de Daniel Veber ve arkadaşları, sıçanlarda denenmiş 1.100'den fazla aday moleküle baktı. Molekülün esnekliğinin ve kutuplu yüzeyinin önemli olduğunu gördüler. Dönebilen bağ sayısı 10'u, kutuplu yüzeyi 140 Å² değerini aşmayan moleküller ağızdan alındığında kana daha iyi geçiyordu [2].

Aynı çalışma, 500'lük ağırlık sınırının tek başına iyi ve kötü molekülleri ayırmadığını da gösterdi [2].

## Deniz molekülleri bu kurallara uyar mı?

Çoğu uyar, bir bölümü uymaz. Doğadaki moleküllerin bazıları ilaç şirketlerinin alışık olduğundan büyük ve karmaşık.

Uymayanlar da baştan kaybetmiş sayılmaz. 1970 ile 2006 arasında onaylı bir ilaca yol açan 24 doğal ürünü inceleyen bir çalışma, yarısının Lipinski kuralına uyduğunu, yarısının uymadığını buldu. Ağızdan alınan bir ilaca dönüşme oranı iki grupta da aynıydı [3]. Daha geniş bir inceleme de kuralın sınırlarının epey dışında ağızdan alınan ilaçlar bulunduğunu ve bunların önemli bir kaynağının doğal ürünler olduğunu gösterdi [4].

Bu yüzden aracımız Lipinski'de bir maddenin aşılmasına izin veriyor. Kuralı kapı olarak da yalnızca beyin dışındaki hedeflerde kullanıyoruz. EGFR gibi beyindeki hedeflerde kapı, [kan-beyin bariyeri](kan-beyin-bariyeri.html) kapısı.

## ADMET: beş harf, beş soru

ADMET, İngilizce beş kelimenin baş harflerinden oluşur. Her harf molekülün vücuttaki yolculuğundan bir soru sorar.

| Harf | Soru | Aracımızda bugün ne var? |
| --- | --- | --- |
| A (emilim) | Kana geçiyor mu? | Ayrı bir tahmin yok; Lipinski ve Veber kabaca fikir veriyor |
| D (dağılım) | Vücutta nereye gidiyor? | Beyne geçiş ve P-gp ile etkileşim için tahmin var, gerisi yok |
| M (metabolizma) | Hangi enzimlerle etkileşiyor? | Beş CYP enzimini baskılama uyarısı var |
| E (atılım) | Vücuttan ne kadar sürede çıkıyor? | Yok |
| T (toksisite) | Zarar veriyor mu? | Kalp ritmi, karaciğer ve mutasyon için uyarı var, gerisi yok |

"Yok" yazan satırlar da bilgi. Bir şeye bakmadıysak, orada sorun olmadığını söyleyemeyiz.

## Uyarıların anlamı

**Kalp ritmi (hERG).** hERG, kalbin elektrik düzeninde görev yapan bir kanaldır. Birbirine hiç benzemeyen pek çok ilaç bu kanalı tıkayabiliyor ve tehlikeli ritim bozukluğuna yol açabiliyor. İlaç adaylarının güvenlik denemelerinde elenmesinin sık nedenlerinden biri bu [5].

**CYP enzimleri.** Kullandığımız ilaçların yüzde 70 ile 80'inin vücutta dönüştürülmesinden bu ailedeki bir düzine kadar enzim sorumlu [6]. Bir molekül bu enzimleri baskılarsa, birlikte alınan başka bir ilaç kanda birikebilir.

**Mutasyon (Ames testi).** Molekülün bakterilerde DNA değişikliği yapıp yapmadığına bakan bir ilk elemedir [7]. Bakteride sorun çıkmaması insanda kansere yol açmayacağını kanıtlamaz.

**Karaciğer.** Elimizdeki veri burada en zayıf. Model, piyasadaki ilaçlar için yapılmış bildirimlerden öğreniyor. Hiç denenmemiş bir molekülde "bildirim yok" demek "güvenli" demek değildir.

## Elemek ve uyarı yazmak

Aracımızda molekülü eleyen tek yer ön eleme kapısıdır. ADMET uyarılarının hiçbiri eleme yapmaz, molekülün yanına not düşer.

Bunun nedeni basit: bu uyarılar da birer tahmin. Yanlış bir uyarı yüzünden iyi bir molekülü sessizce kaybetmektense, notu yazıp kararı okuyana bırakıyoruz. Uyarısı olmayan bir molekül için de "güvenli" demiyoruz.
