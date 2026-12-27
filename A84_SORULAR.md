# A84: açık sorular

Arat kararları bu oturuma bıraktı; aşağıdaki "şimdiki hâl" satırları seçilmiş
olanlardır. Üçü de sonradan kolayca değişir.

## 1. Sonuçlar ve araç sayfasından girişe dönüş bağı

**KAPANDI (27 Aralık 2026).** Arat "ekle" dedi: iki sayfanın en üstüne, dil ve
tema seçicisinin soluna küçük bir "Ana sayfa" bağı kondu. Sayfaların başka hiçbir
yeri değişmedi.

## 2. Araç sayfası aramalarda çıksın mı

`hesapla.html` kendi içinde arama motorlarına "beni listeleme" diyor. Bu yüzden
site haritasına konmadı ve paylaşım etiketleri eklenmedi.

* A) Gizli kalsın. **(şimdiki hâl)**
* B) O satır kalksın; sayfa haritaya kendiliğinden girer.

Öneri: yol önizleme olmaktan çıkınca B.

## 3. İngilizce yazılar

Yazı gövdeleri yalnızca Türkçe. İngilizce okuyan kişi menüleri İngilizce, yazıyı
Türkçe görüyor ve sayfanın üstünde bunun notu var.

* A) Böyle kalsın. **(şimdiki hâl)**
* B) Her yazının İngilizcesi ayrı bir dosya olarak eklensin.

Öneri: ilk birkaç yazı çıktıktan sonra karar verilsin.

## 4. Araç sayfasında Veber kuralı iki farklı anlatılıyor — KAPANDI (27 Aralık 2026)

`hesapla.html`, "Nasıl çalışıyor" sekmesi: üstteki metin beyin dışı hedeflerde
kapının "Lipinski + Veber" olduğunu ve yalnızca kapının elediğini söylüyor. Aynı
sekmedeki "Filtreler" tablosunda Veber satırı "hayır, yalnızca etiket" diyor.
Hangisinin doğru olduğunu görmek için `src/` altındaki aşama dosyasını açmak
gerekiyor; bu görevde o dosyalar kapalı. `lipinski-veber-admet` yazısı bu yüzden
Veber'in eleyip elemediğini söylemiyor.

**Sonuç:** doğrusu üstteki metin. `src/common.py` içindeki `rule_flags`,
beyin dışı hedeflerde `ilac_benzeri_ok` kapısını Lipinski VE Veber'in
birlikte geçmesine bağlıyor, yani Veber orada gerçekten eliyor. Tablodaki
"hayır, yalnızca etiket" yanlıştı ve düzeltildi: satır artık Lipinski ile
aynı şeyi, "hedefe göre: beyin dışı hedeflerde kapının parçası" diyor ve
eşikleri de gösteriyor. Kapının çalışması değişmedi.

