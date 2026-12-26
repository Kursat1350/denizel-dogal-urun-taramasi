/* ÇEVİRİ YARDIMCISI (A72 ikinci tur).
 *
 * Sayfanın betikleri ekrana metin YAZIYOR; o metinler sayfanın HTML'inde
 * durmadığı için `dil.js` onlara ulaşamaz. Bu yüzden her metin bir
 * ANAHTARLA yazılıyor: `T("anahtar", "Türkçesi")`.
 *
 * NEDEN AYRI BİR DOSYA: bu yardımcı önce `hesapla.js`in içindeydi. Ama
 * `poz-bolum.js`, `hesapla-dosya.js`, `hesapla-hedef.js`,
 * `hesapla-sifre.js` ve `hesapla-sonuc.js` de metin yazıyor ve onları
 * `hesapla.js` çağırıyor. Yardımcıyı `hesapla.js`ten almaları DAİRESEL
 * bağımlılık olurdu (hesapla.js onları alıyor, onlar hesapla.js'i).
 * Kendi dosyasında duruyor: herkes buradan alıyor, kimse kimseyi
 * beklemiyor.
 *
 * NEDEN TÜRKÇESİ DE KODDA DURUYOR: karşılığı olmayan bir anahtarda metin
 * SESSİZCE KAYBOLMASIN. Sözlükte yoksa Türkçesi görünür ve yanında
 * "(Türkçe)" yazar -- yani eksik çeviri boş bir kutu değil, görünür bir
 * eksikliktir.
 *
 * DEĞERLER `{ad}` ile giriyor, `${}` ile değil: `${}` metni derleme
 * sırasında birleştirir, o zaman çevirmen için tek parça cümle kalmaz ve
 * İngilizcede kelime sırası değiştirilemezdi.
 *
 * SÖZLÜK YOKSA TÜRKÇESİ DÖNÜYOR: sayfa boş kalmıyor.
 *
 * `window`'UN KENDİSİ DE YOKLANIYOR. Bu dosyayı alan modülleri testler
 * Node'da çalıştırıyor ve orada `window` TANIMSIZDIR -- yalnızca
 * `window.OnkoDil` diye baksaydık, testler "window is not defined" ile
 * düşerdi (ölçüldü: `test_is_kuyrugu.py` iki denemesi böyle düştü).
 */
export function T(anahtar, tr, degerler) {
  const d = (typeof window !== "undefined") ? window.OnkoDil : null;
  let s = (d && d.metin) ? d.metin(anahtar, tr) : tr;
  if (degerler) {
    for (const k of Object.keys(degerler)) {
      s = s.split("{" + k + "}").join(String(degerler[k]));
    }
  }
  return s;
}

/** BETİĞİN YAZDIĞI DEĞERİ çevir (A72/4): katalogdan ya da koşum
 * kaydından gelen bir cümle. Anahtarı yok; `dil.js` metinden buluyor,
 * karşılığı yoksa metni AYNEN döndürüyor. Node'da (testler) ve dil
 * betiği yoksa da metni aynen döndürür.
 */
export function DEGER(metin) {
  const d = (typeof window !== "undefined") ? window.OnkoDil : null;
  return (d && d.deger) ? d.deger(metin) : metin;
}

/** İŞÇİNİN gönderdiği cümleyi çevir (A72/4; bkz. `dil.js: isci`). */
export function ISCI(metin) {
  const d = (typeof window !== "undefined") ? window.OnkoDil : null;
  return (d && d.isci) ? d.isci(metin) : metin;
}
