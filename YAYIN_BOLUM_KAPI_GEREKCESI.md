# Yayın bölümü taslağı — "Ön eleme kapısı bir ayar değil, gerekçesi olan bir veridir"

**Bu dosya ne:** `YENILIK_DENETIMI.md` Y10 maddesinin istediği bölüm. Yayında
(makalede) tarif edilecek biçimde, ama Türkçe ve sade dille yazıldı; makale
İngilizce yazılacaksa buradan çevrilir. **Burada yazan her şey koddadır ve
testle korunmaktadır** — iddia edilen hiçbir davranış ölçülmeden yazılmadı.

**İlgili maddeler:** Y10 (bu bölüm), E1 (özgünlük iddiası), A3 (kusurun
kendisi, kapandı 23 Aralık 2026).

---

## 1. Sorun: "beyne geçiş ölçülmedi" cümlesi unutulmuş bir ayar gibi görünüyor

Sanal tarama hatlarında ön eleme (ADMET/BBB süzgeci) bir **ayar** olarak
durur: açık ya da kapalı. Kullanıcı raporda "kan-beyin bariyeri kuralı
uygulanmadı" yazısını gördüğünde iki ihtimali ayırt edemez:

1. Bu hedef için bariyer kuralı **bilerek** uygulanmadı (hedefin kendisi
   beyin dışında çalışıyor olabilir), ya da
2. Birisi ayarı açmayı **unuttu**.

Bu projede kusur tam olarak böyle ortaya çıktı (A3): VEGFR2 koşumunda
"adayların beyne geçip geçemeyeceği ölçülmüyor" cümlesi, glioblastoma
hedefi olan bir koşumda unutulmuş bir ayar gibi okundu. Oysa seçim
bilinçliydi: VEGFR2 tümör damarını döşeyen **endotel** hücresinin kan
tarafındaki yüzeyinde çalışır, yani molekülün bariyeri geçmesi gerekmez.

## 2. Çözüm: gerekçe, hedefin yanında taşınan bir alan

Kapının kendisi (hangi süzgeç) ve **neden o süzgeç** olduğu, hedef
tanımının bir parçası hâline getirildi. Hedef kataloğundaki her kayıt şu
alanları taşır:

| alan | tür | ne işe yarar |
|---|---|---|
| `cns` | mantıksal | Hedef beyin hedefi mi: kapı bu alana göre seçilir (`cns=true` → kan-beyin bariyeri kural kapısı; `cns=false` → ilaç-benzerliği kapısı, Lipinski+Veber). |
| `kapi_gerekce` | metin | **Tek cümle:** bu kapı neden bu hedefte doğru. Rapor, site, kapak sayfası ve arayüz bu cümleyi buradan okur. |
| `kapi_kaynak` | metin | Gerekçe literatüre dayanıyorsa kaynağı (DOI dâhil). |

Gerekçe metni, hedefle birlikte JSON'a yazılır ve JSON'dan okunur; yani
kullanıcının kendi tanımladığı hedef de aynı alanları taşır, aynı
kurallara uyar.

## 3. Üç kural (kodda zorunlu, testle korunuyor)

Alanı eklemek tek başına yetmez: boş bırakılabilen bir alan, zamanla
boşalır. Bu yüzden hedef doğrulaması (`hedefler.Hedef.dogrula()`) üç kural
uygular.

**Kural 1 — gerekçe boş bırakılamaz; boşsa "yazılmadı" denir.**
Kataloğun her hedefinde gerekçe yazılıdır. Yazılmamış bir hedef için
gösterilen metin **boş değildir**: "Bu hedef beyin hedefi diye işaretli
(cns=true) … İşaretin GEREKÇESİ yazılmadı" denir. Okuyan kişi "sebebi yok"
ile "sebebini kimse yazmamış" arasındaki farkı görür. İki kapı için iki
ayrı metin vardır, çünkü hangi kapının uygulandığı da söylenmelidir.

**Kural 2 — yayına atıf yapan gerekçenin kaynağı zorunludur.**
Gerekçe metninde bir yıl geçiyorsa (`\b(19|20)\d{2}\b`, ör. "van Tellingen
2015"), `kapi_kaynak` boş olamaz; boşsa hedef **reddedilir** (`HedefHatasi`).
Gerekçe cümlesi raporda literatür gibi görünür; kaynağı gösterilmeyen bir
cümlenin literatür gibi görünmesi, bu projenin ilkesine (kaynağı olmayan
eşik eşik değildir) aykırıdır. Kataloğun kaynak yazan her hedefinde
kaynakta DOI geçtiği ayrıca sınanır.

**Kural 3 — beyin hedefi olmayan hedefte gerekçe, ölçülmediğini söylemek
zorundadır.** `cns=false` olan her hedefin gerekçesinde "ÖLÇÜLMÜYOR"
sözcüğü geçer. Yani okuyan kişi, bariyer kuralının uygulanmamasının
**sonucunu** da aynı cümlede görür: adayların beyne geçip geçemeyeceği bu
koşumda ölçülmemiştir. "Bakılmadı" ile "temiz" raporda asla aynı
görünmez.

## 4. Tek kaynak

Gerekçe metni yalnızca hedef kataloğunda durur. Sonuç sayfası
(`07_yayinla.py`), kapak (`kapak.py`), sıralama aşaması
(`06_consensus_ranking.py`) ve arayüz (`app/arayuz.py`) bu metni hedeften
okur; hiçbiri kendi kopyasını taşımaz. Testler bunu iki yönden korur:
dört dosyanın da gerekçeyi hedeften okuduğu, ve metnin ikinci bir
kopyasının hiçbirinde bulunmadığı sınanır (kopyanın işareti olarak metnin
içindeki ayırt edici bir sözcük aranır). Sebep: iki kopyadan biri
düzeltilip öteki unutulursa, sayfa ile rapor farklı şeyler söyler.

## 5. Bu kuralları koruyan testler

`tests/test_hedefler.py` (10c bölümü), kataloğun her hedefi için:

- gerekçenin yazılı olduğu,
- gösterilecek metnin boş olmadığı,
- yayına atıf yapan gerekçenin kaynağı ve kaynağında DOI olduğu,
- `cns=false` hedeflerde "ÖLÇÜLMÜYOR" dendiği,
- gerekçesiz hedefte metnin "GEREKÇESİ yazılmadı" dediği ve iki kapı için
  iki ayrı metin ürettiği,
- kaynaksız, yayına atıf yapan bir gerekçenin **reddedildiği**,
- JSON gidiş-dönüşünün gerekçeyi ve kaynağı kaybetmediği,
- hedef şablonunda ve şablon açıklamasında alanın bulunduğu,
- dört dosyanın da metni hedeften okuduğu ve ikinci kopyanın olmadığı

denetlenir. Ayrıca `tests/test_arayuz.py` gerekçenin arayüze ulaştığını
sahte bir gerekçeyle sınar.

## 6. Makalede ne iddia ediliyor, ne iddia edilmiyor

**İddia edilen:** Ön eleme ölçütünün *kendisi* ve *gerekçesi*, hedefin
yanında taşınan ve doğrulaması zorunlu olan bir veridir; bu yüzden rapor,
hangi süzgecin neden uygulandığını ve neyin ölçülmediğini her koşumda
söyler. Bu, kullanıcının ayarı unutmasını engellemez — ama unutulduğunda
**raporda sessiz kalmaz**.

**İddia edilmeyen:** Kapı seçiminin bilimsel olarak doğru olduğu. Gerekçe
alanı, gerekçeyi *görünür* kılar; doğruluğunu okuyan değerlendirir. Örnek:
AChE ve MAO-B bu projede yan etki hedefi olarak işaretlidir ve gerekçeleri
bunu yazar; bu işaretin yerinde olup olmadığı okuyanın kararıdır.

---

**Durum:** taslak yazıldı (25 Aralık 2026). Makale dili ve dergi seçimi
Y8'in kararına bağlı; bölüm, araç makalesinin "Yöntem" kısmına girecek
biçimde kurgulandı.
