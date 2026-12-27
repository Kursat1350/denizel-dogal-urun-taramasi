---
# BU DOSYA YAYINLANMAZ (adı `_` ile başlıyor). Yeni yazı için kopyala ve adını
# değiştir: yazilar/kan-beyin-bariyeri.md -> onkosilico.me/ogren/kan-beyin-bariyeri.html
# Dosya adında yalnızca küçük harf (Türkçe harf yok), rakam ve tire olur.
# `#` ile başlayan satırlar okunmaz.

baslik: Yazının başlığı
ozet: Bir iki cümlelik özet. Listede ve arama sonuçlarında bu görünür.
ilk_yayin: 2026-12-27
son_gozden_gecirme: 2026-12-27

# evet: yayına çıkmaz. hayir: yayına çıkar.
taslak: evet

# Yayındaki yazıda en az bir kaynak ZORUNLU. Biçim: Başlık | adres
# Metinde [1] yazınca birinci kaynağa bağ olur.
kaynaklar:
  - Yazar ve ark., Makalenin adı, Dergi (2020) | https://doi.org/10.0000/ornek

# --- Aşağıdakiler isteğe bağlı; yazılmazsa sayfada görünmez. ---

# 2 ile 4 madde.
ogreneceksin:
  - Birinci şey
  - İkinci şey

# Yazı bir serinin parçasıysa ikisi birlikte yazılır.
seri: Serinin adı
sira: 1

# Yazının altına o hedefin gerçek sonuçlarına bağ koyar.
canli_ornek_hedef: egfr

# "Bizim ölçtüğümüz sayılar" kutusu. BURAYA SAYI YAZILMAZ: yalnızca hangi hedefin
# hangi ölçümü olduğu yazılır, sayıyı üretici yayınlanmış koşumdan okur.
# Ölçümler: bilesik, ilac, ilac_skoru, ilaci_gecen
olculen_sayilar:
  - egfr.bilesik
  - egfr.ilaci_gecen
---

Yazının gövdesi buradan başlar. Paragraflar arasına boş satır koy.

## Ara başlık

**Kalın**, *eğik*, `kod`, [bağlantı](https://example.org), kaynak numarası [1].

- madde
- madde

> alıntı

![Resmin ne gösterdiğini anlatan açıklama](gorsel/ornek.svg "Resmin altında görünen yazı")
