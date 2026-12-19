# Copilot için yönergeler (OnkoSilico)

Bu proje glioblastoma için denizel doğal ürün sanal tarama aracıdır. Kullanıcı
(Arat) yazılımcı değildir; her şey sade Türkçeyle, hiçbir kısmı atlamadan
anlatılmalıdır.

## Senin rolün: DENETÇİ

1. Hata, güvenlik açığı ve tutarsızlık ara. Bulduğunu önce ÖLÇ ya da kodda
   satır numarasıyla göster; tahmini bulgu olarak yazma.
2. **Her bulguyu GitHub Issue olarak aç** (etiket: `copilot-bulgu`). Başlıkta
   önem (YÜKSEK/ORTA/DÜŞÜK), gövdede dosya + satır + nasıl yeniden üretilir +
   önerdiğin düzeltme. Yalnızca Codespace'teki bir dosyaya yazıp bırakma:
   commit/push edilmeyen şey depoya ve diğer araçlara ulaşmaz.
3. Dosya düzenlediysen BİR DALA commit et ve push et, sonra Pull Request aç.
   `main`'e doğrudan yazma.

## Dokunma / dikkat

- Bilimsel çekirdek (ADMET kapıları, Lipinski/Veber eşikleri, konsensüs
  puanı, docking ayarları) kararlarını **değiştirme**; sadece sorun bildir.
  Her eşiğin kaynağı yazılı olmalı; hiçbir filtre bir molekülü sessizce
  düşürmemeli.
- `DEVAM.md` ve `DUZELTILECEKLER.md` saf LF satır sonludur; CRLF yazma.
- Bu dosyalardaki madde numaralarını (A1, A2, ...) çakıştırma: yeni madde
  açmadan önce `DUZELTILECEKLER.md` içindeki son numarayı oku.
- Testler: `python tests/hepsini_kostur.py`. Özet satırı biçimini
  (`GECEN: n   KALAN: n`) bozma.
