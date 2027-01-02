# OnkoSilico: her oturum başında oku

Bu dosya, bu klasörde açılan her kodlama oturumuna kendiliğinden yüklenir.

## Önce bunları oku (kullanıcı istemese de)

1. `DUZELTILECEKLER.md`: açık işlerin TEK listesi. Başka bir sohbette
   (proje hakkında konuşma/açıklama oturumunda) Arat'ın verdiği kararlar,
   kapanan ve yeni açılan maddeler buraya yazılır. Yeni bir iş almadan önce
   baştan sona oku, en altta "C. KAYIT" bölümünü özellikle gör.
2. `DEVAM.md`: projenin tam durumu ve tasarım ilkeleri (AMAÇ paragrafı dahil).
3. `git status` ve `git log -10`: başka oturum yarım iş bırakmış olabilir.
   Başkasının commit edilmemiş değişikliğine dokunma, üstüne yazma.
4. **Copilot bulguları:** `curl -s https://api.github.com/repos/Kursat1350/denizel-dogal-urun-taramasi/issues?state=open&per_page=30`
   ile açık issue'lara ve `.../pulls?state=open` ile açık PR'lara bak
   (herkese açık depo, giriş gerekmez). Etiketi `copilot-bulgu` olanlar
   Copilot'un raporudur. Her bulguyu DÜZELTMEDEN ÖNCE kodda/ölçümle doğrula;
   Copilot yanılabilir. Doğrulanan bulguyu DUZELTILECEKLER.md'ye yeni numarayla
   al, issue'ya sonucu yaz.
5. **Bekleyen commit'ler:** `git status -sb` ve `git log origin/main..HEAD --oneline`
   ile gönderilmemiş commit var mı bak. Varsa ve bu oturum kullanıcının
   bilgisayarında GitHub'a yükleme yapabiliyorsa `git push` yap (Arat'ın
   kalıcı izni var: commit ve push için sormaya gerek yok). Bulut oturumunda
   push engellidir ("Cowork blocked"); orada yapma, kullanıcıya söyle.
6. **Yenilik / rakip araç / özgünlük (konu açılırsa):** `YENILIK_DENETIMI.md`. Makalede ne iddia
   edilebilir, rakipte ne var bizde yok, neyi ekleyelim gibi bir konuşma başlarsa baştan sona oku;
   yalnızca kod işi yapıyorsan okuman gerekmez. Sınır: "kod yanlış çalışıyor" maddeleri
   `DUZELTILECEKLER.md`'ye, "kod doğru çalışıyor ama rakipte var / yayında iddia edilemez"
   maddeleri `YENILIK_DENETIMI.md`'ye yazılır.
7. **İçerik işi (site görseli, tema, logo, kısa ya da uzun video, "Öğren" yazısı):** başlamadan önce
   `ICERIK_KURALLARI.md` dosyasını baştan sona oku; Arat'ın beğendikleri, istemedikleri ve açık
   sorular orada. İçerikle ilgili yeni bir karar verirse aynı gün oraya işle.
   Bir içerik değişir, taşınır, paylaşılır ya da kaldırılırsa dosyanın 0. bölümündeki bağlantılı listeyi
   aynı işin içinde güncelle.

## Oturum türleri (Arat'ın kuralı, 23 Aralık)

- **Kodlama KOD oturumlarında yapılır.** Karar ve konuşma, düz (sohbet)
  oturumlarında yapılır.
- Düz oturumda kod yazma işi çıkarsa: başlama. Arat'a "bunu kod oturumunda
  yaptıralım mı?" de ve yapılacakları bir `.md` dosyasına yaz (örnek:
  `A43_KALAN_ISLER.md`); kod oturumu onu okuyup yapar.
- Bu bir kod oturumuysa: karar gerektiren bir şey çıkarsa kararı Arat'a
  bırak, düz oturumda konuşulmasını söyle; kendin karar verme.

## Arat'ın kararları (kısa)

- Amaç (Arat, 26 Aralık): denizel kaynaklı moleküllerin TÜM kanserlerde ilaç olarak
  kullanımı için in silico hesaplama aracı; denizel olmayan moleküller ve kanser dışı
  hastalıklar için hesaplama isteyen kullanıcılar da mağdur edilmek istenmiyor. **İlk hedef
  beyin kanseri (glioblastoma; kan-beyin bariyeri kapısı yüzünden) ve ÖNCE o düzgün
  yapılacak, sonra diğerlerine geçilecek.** Yani "başka hastalık niyeti yok" DEĞİL, sıra
  var. Bugünkü işler glioblastomayı sağlamlaştırmak; diğer hastalıklara ne zaman geçileceği
  Arat'ın kararıdır.
- Arat dahil herkes aynı deneyimi yaşar (dış kullanıcı gibi düşün).
- Çok hedefli ölçüm isteğe bağlıdır (pahalı), varsayılan kapalı.
- Arat yazılımcı değil: değişiklikleri sade Türkçeyle, hiçbir kısmı
  atlamadan açıkla. ADMET, Lipinski ve kapılar özellikle ayrıntılı anlatılsın.

## İş bitince

- Yaptığını `DUZELTILECEKLER.md` içinde ilgili maddeye işle (kapandıysa B
  bölümüne taşı) ve C. KAYIT'a tarihli bir satır ekle.
- `DEVAM.md` ve `DUZELTILECEKLER.md` saf LF satır sonludur; ikili kipte yaz.

## Testleri nasıl koş (Arat'ın isteği, 21 Aralık)

- Her küçük değişiklikten sonra BÜTÜN test paketini koşma; Arat bunun zaman
  kaybettirdiğini söyledi.
- Çalışırken yalnızca değiştirdiğin yerle ilgili süiti/süitleri koş.
- Yalnızca belge (.md) değişikliğinde test koşma.
- Tam paketi en fazla BİR kez koş: iş bitmiş, commit'ten hemen önce. Arat "hepsini
  koş" derse tam paketi koş.
- Koşmadığın şeyi "geçiyor" diye yazma; hangi süitin koştuğunu ve neyin koşmadığını
  söyle.
