# A84: ne yapıldı (27 Aralık 2026)

Görev dosyası: `A84_KOD_GOREVI.md`. Arat görevi verirken bir şeyi değiştirdi:
o günkü ana sayfaya ve `hesapla.html` sayfasına **dokunulmayacak**, onların
önüne **yeni bir giriş sayfası** açılacak; dokunulmayan sayfalar başka adrese
taşınabilir. Görev dosyasıyla çelişen yerlerde bu söz geçerli sayıldı.

## Adresler

| Adres | Ne var |
|---|---|
| `onkosilico.me/` | **Yeni** giriş sayfası |
| `onkosilico.me/sonuclar.html` | Eski ana sayfa, olduğu gibi |
| `onkosilico.me/hesapla.html` | Araç; dosya hiç değişmedi |
| `onkosilico.me/ogren/` | **Yeni** "Öğren" bölümü (şimdilik yazı yok) |
| `onkosilico.me/egfr/` ve öteki dördü | `sonuclar.html` içindeki hedefe yönlendiriyor |
| `onkosilico.me/#egfr` ve öteki dördü | Aynı yere taşıyor (betik açıksa) |
| `onkosilico.me/egfr/sonuc.html` ve öteki dördü | Değişmedi |

## Aşama aşama

**Aşama 1, sonuçların taşınması: bitti.** Eski `docs/index.html` ile yeni
`docs/sonuclar.html` satır satır karşılaştırıldı. Fark: `<head>` içinde yedi
görünmez etiket ve altbilgideki üretim tarihi. Tablolar ve metinler aynı.
İngilizcede "Ana hedefler" başlığı eskiden Türkçe kalıyordu; artık çevriliyor.

**Aşama 2, giriş sayfası: bitti.** Kısa tanıtım, iki kapı ("Molekülünü tara",
"Öğren"), molekülün izlediği yol (beş adım) ve kısa hedef listesi. Yan hedefler
ayrı ve daha küçük; üstlerinde "ilaç aranmadı" yazıyor. Büyük çizim sitenin
logosu olan kabuk; aşağı inildikçe okunan adımın odaları yanıyor.

**Aşama 3, "Öğren": bitti.** Yazılar `yazilar/*.md` dosyalarından üretiliyor.
Açıklamalı örnek: `yazilar/_SABLON.md`. `yazilar/deneme.md` taslaktır, yayında
değildir. Kaynaksız, tarihsiz ya da kırık bağlı yazı bütün üretimi durdurur.

**Aşama 4, arama motorları: bitti, bir istisnayla.** Yeni sayfalarda ve
Sonuçlar'da başlık, özet, asıl adres ve paylaşım etiketleri var;
`sitemap.xml` ve `robots.txt` eklendi. İstisna `hesapla.html`: bkz.
`A84_SORULAR.md` soru 2.

**Aşama 5, "Bu hedefin gerçek sonuçları" bağı: bitti.** Yazının
`canli_ornek_hedef` alanından geliyor; olmayan hedef yazılırsa üretim durur.

## Dosyalar

Yeni: `src/ana_sayfa.py` (giriş), `src/ogren.py` (yazılar),
`src/site_seridi.py` (üst şerit, altbilgi, kabuk), `src/site_haritasi.py`,
`docs/site.css`, `yazilar/`, `tests/test_ana_sayfa.py`, `tests/test_ogren.py`.
Üretilen: `docs/index.html`, `docs/sonuclar.html`, `docs/ogren/index.html`,
`docs/sitemap.xml`, `docs/robots.txt`.

Değişen: `src/kapak.py` (sonuçları yeni adrese yazıyor, bütün siteyi tek komutla
üretiyor), `src/sonuc_gorunumu.py` (yayın uyarısını hedef sayfasından okuyor),
`src/sayfa_dili.py` (çevrilmeyecek bölümleri tanıyor), `src/sayfa_ingilizce.py`
(yeni metinlerin İngilizcesi), `docs/dil-en-sayfa.js` ve hedef klasörlerindeki
kopyaları, beş yönlendirme sayfası, `.gitignore` (`/onizleme/`).

Değişmedi: `docs/hesapla.html`, `docs/sunucu.json`, `docs/temalar.css`,
`docs/<hedef>/sonuc.html`, `docs/<hedef>/veri.json`.

## Komutlar

    py -3 -X utf8 src/kapak.py --cikti docs --kok docs    bütün siteyi üretir
    py -3 -X utf8 src/ogren.py --onizle                   taslakları onizleme/ içinde gösterir

## Yolda bulunan kusurlar

* Eski ana sayfadaki "26 Aralık 2026'dan önceki eleme kapısı" uyarısı sayfaya
  elle konmuştu; üretici onu bilmiyordu ve sayfa yeniden üretilince uyarı
  sessizce düşüyordu. Artık hedef sayfalarından okunuyor ve testi var.
* `sayfa_dili.py --eksik`, içinde Türkçeye özgü harf olmayan cümleleri ("Ana
  hedefler", "Kaynaklar") eksik saymıyor. Aracın kendisi değiştirilmedi; yeni
  sayfalar için ayrı bir denetim `tests/test_ogren.py` içinde.

## Ölçümler

| | Önce | Sonra |
|---|---|---|
| Ana sayfa | 700.274 bayt | 58.086 bayt |
| Sonuçlar sayfası | (ana sayfaydı) | 700.816 bayt |
| "Öğren" listesi | yoktu | 14.106 bayt |

* Yana taşma: giriş ve "Öğren" sayfaları, 320 ile 1920 piksel arası
  genişliklerde, iki dilde denendi; son hâlde taşma yok. İlk ölçüm iki kusur
  bulmuştu, ikisi de düzeltildi.
* Sekiz temanın yedisine gözle bakıldı (açık, koyu, deniz, yılbaşı, moleküller,
  gece, yüksek karşıtlık); sekizincisi "cihazımın ayarı", bunlardan birine döner.
* Betikler kapalıyken üç sayfanın da bütün yazısı görünüyor. Dosyadan çift
  tıklayarak açılış denendi, çalışıyor. Yeni sayfalar dışarı istek atmıyor.

## Testler

Yeni adrese uyarlananlar: `test_tek_sayfa.py`, `test_sayfa_dili.py`,
`test_simge.py`, `test_tema.py`, `test_lisans.py`, `test_is_kuyrugu.py`.
Değişen yalnızca bakılan dosyanın adresi; hiçbir koşul gevşetilmedi. Birkaçına
yeni sayfalar da eklendi. `test_is_kuyrugu.py` içindeki "yol yeni, sınırları
var" denetimi artık hem Sonuçlar'da hem girişte aranıyor.

Yeni iki test beş ayrı bilerek bozulmuş kopyada denendi. Biri (sabit renk
denetimi) ilk denemede kusuru yakalamadı, düzeltildi; şimdi beşi de yakalanıyor.

**Tam paket bir kez, iş bittikten sonra koşuldu:** 44 süitin 44'ü geçti, 5183
tekil kontrol, kalan yok, 198 saniye. Süreyi kısaltmak için süitler
`tests/hepsini_kostur.py` listesinden okunup üçer üçer yan yana koşturuldu;
zamanlamaya duyarlı dördü sonda tek başına koştu. `test_sunucu.py` içindeki
"canlı sunucu" bölümü yerel sunucu kapalı olduğu için koşmadı (her zamanki hâli).

## Sonradan eklenenler (27 Aralık 2026, Arat: "ekle, yazıları da yazmaya başla")

* **"Ana sayfa" bağı.** `docs/sonuclar.html` (üreticisi `src/kapak.py`) ve
  `docs/hesapla.html` sayfalarının en üstünde, dil seçicisinin solunda duruyor.
  Bu iki sayfanın başka hiçbir yeri değişmedi.
* **"Bir adayın yolu" serisi, beş yazı, yayında:**
  `denizden-gelen-ilaclar`, `hedef-protein-nedir`, `kan-beyin-bariyeri`,
  `lipinski-veber-admet`, `docking-nedir`. Sıra, aracın molekülü geçirdiği sıra.
  Yazılar yalnızca kendinden öncekilere bağ veriyor; birinciden başlayarak tek
  tek yayınlanabilirler.
* Arat beşini de okudu ve 27 Aralık 2026'da yayınlanmasını onayladı. Yayın
  sırasında tek kelime değişti: `hedef-protein-nedir` içinde "sonucu
  iyileştirmediğini" yerine "yarar sağlamadığını" (tedavi vaadi denetimi
  "iyileştir" sözünü hiçbir biçimde kabul etmiyor).
* Yeni yazılarda da kural aynı: Arat okuyup onaylamadan `taslak: hayir` olmaz.
* Girişteki "Son yazılar": aynı gün çıkan yazılar artık serideki sırasıyla
  diziliyor (`src/ana_sayfa.py`); testi `tests/test_ogren.py` içinde.
* Kaynakların künyeleri PubMed'den alındı. Altı makalenin tam metni
  indirildi ve yazıda kullanılan bölümleri oradan okundu: Jimenez 2018, Padfield 2015, Brennan 2013, Lyu 2021,
  Bender 2021, Trott ve Olson 2010 (Santos 2017'den yalnızca hedef sayıları).
  Ötekilerde yalnızca özet okundu ve yazılar özetin söylediğini aşmıyor.

## Veber satırı düzeltildi (27 Aralık 2026)

Araç sayfasının "Nasıl çalışıyor" sekmesi Veber kuralını iki farklı
anlatıyordu. Koda bakıldı: beyin dışı hedeflerde eleyen kapı
(`common.rule_flags`, `ilac_benzeri_ok`) Lipinski ile Veber'in İKİSİNİ
birden istiyor, yani üstteki metin doğru, tablo yanlıştı. Düzeltme
`src/filtreler.py` içinde tek yerde yapıldı: Veber satırı artık Lipinski
gibi "hedefe göre" ve eşikleri (dönebilen bağ <= 10 ve (TPSA <= 140 Å² ya
da HBD+HBA <= 12)) sayfada görünüyor; sayılar kodun kullandığı sabitlerden
okunuyor, elle yazılmadı. İngilizcesi de eklendi.

Aynı çelişki koşum raporlarında da vardı: beyin dışı bir koşumda
(VEGFR2) sayfa hem "eleyen kapı Lipinski+Veber" hem de "Lipinski ve Veber
hiçbir molekülü elemedi" diyordu. `src/07_yayinla.py` düzeltildi. Yayında
duran VEGFR2 sayfası eski metinle duruyor; düzelmesi için o hedefin
yeniden koşulup yayınlanması gerekiyor, bu oturumda yapılmadı.

Kapının kendisi, eşikler ve hangi molekülün elendiği DEĞİŞMEDİ.


## Site hızı (A84 dışı, 27 Aralık 2026)

Bu oturumun son işi A84 kapsamında değil: Arat sitenin yavaş açıldığını
söyledi. Ölçüm, düzeltmeler ve bulunan kusurlar `DUZELTILECEKLER.md`
içindeki C. KAYIT bölümünde, 27 Aralık tarihli satırda yazılı.

Kısaca: sayfanın ilk boyanmasını bekleten üç İngilizce sözlük dosyası
ertelendi (engelleyen dosya 7 → 4), ilk açılıştaki gereksiz Türkçe
gezintisi kaldırıldı (`sonuclar.html`de 42 ms), ve dil değişiminde üç
paragrafı İngilizcede bırakan gerçek bir kusur bulunup düzeltildi.
