// OnkoSilico — tarayici tarafi sifreleme (DUZELTILECEKLER A43).
//
// BU DOSYA TEK KAYNAKTIR: sayfa (hesapla.html) ve Node testi AYNI dosyayi
// kullanir; test edilen kod ile sayfada calisan kod ayni koddur. Python
// tarafi (src/is_sifre.py) ayni bicimi okur; ikisinin uyumu testle denetlenir.
//
// NE YAPIYOR: tek bir 256 bitlik rastgele ANAHTARdan uc sey turetir:
//   - yaz_tok  : sayfanin sunucudaki yetkisi
//   - isci_tok : Colab iscisinin sunucudaki yetkisi
//   - AES anahtari : icerigi sifreler
// Sunucuya yalnizca yaz_tok ve isci_tok'un OZETI gider. ANAHTAR sunucuya
// hicbir zaman gitmez.
//
// SIFRELI BAYT BICIMI (surum 1):  [0x01] [IV: 12 bayt] [sifreli metin + 16 bayt GCM etiketi]
// Ek veri (AAD) = "onkosilico/v1/<ad>": bir blob'u baska blob yerine
// sunmak (ornegin girdiyi sonuc diye) cozme sirasinda HATA verir.

export const ALFABE = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";   // Crockford base32
const SURUM = 1;
const IV_BAYT = 12;
const ANAHTAR_BAYT = 32;
const ANAHTAR_HANE = 52;     // 32 bayt = 256 bit -> 52 x 5 bit = 260 bit (son 4 bit sifir)
const enc = new TextEncoder();
const dec = new TextDecoder("utf-8", { fatal: true });

export const metin_bayt = (s) => enc.encode(s);
export const bayt_metin = (b) => dec.decode(b);

export function yeni_anahtar() {
  const k = new Uint8Array(ANAHTAR_BAYT);
  crypto.getRandomValues(k);
  return k;
}

export function base32_kodla(bayt) {
  let bit = 0, deger = 0, s = "";
  for (const b of bayt) {
    deger = (deger << 8) | b;
    bit += 8;
    while (bit >= 5) {
      s += ALFABE[(deger >>> (bit - 5)) & 31];
      bit -= 5;
    }
    deger &= (1 << bit) - 1;
  }
  if (bit > 0) s += ALFABE[(deger << (5 - bit)) & 31];
  return s;
}

/** Crockford base32 normalizasyonu: kullanici anahtari ELLE yaziyor.
 *  Alfabede I, L, O, U YOK; ama goz "1"i "l", "0"i "O" okur. Crockford'un
 *  kendi kurali bu dordunu cozerken esleme sayar: I/L -> 1, O -> 0.
 *  (U hicbir seye eslenmez: kasitli, cunku rastgele kodda istenmeyen
 *  kelime olusmasin diye alfabeden cikarilmisti.) Tireler ve bosluklar
 *  atilir, kucuk harf buyutulur. */

// A72/2: ceviri yardimcisi. Gerekcesi `dil-metin.js`in basinda
// yazili (ozetle: dairesel bagimlilik olmasin diye ayri dosyada).
import { T } from "./dil-metin.js";
export function base32_duzelt(metin) {
  return String(metin).toUpperCase().replace(/[^0-9A-Z]/g, "")
    .replace(/[IL]/g, "1").replace(/O/g, "0");
}

export function base32_coz(metin) {
  const temiz = base32_duzelt(metin);
  if (temiz.length !== ANAHTAR_HANE) {
    // A59/4: eksik mi fazla mi oldugunu soyle. Anahtarin KENDISI yazilmaz.
    const ipucu = temiz.length < ANAHTAR_HANE
      ? T("anahtar.yarim", "yapıştırma yarım kalmış olabilir")
      : T("anahtar.fazla", "yanına fazladan karakter karışmış olabilir");
    throw new Error(T("anahtar.uzunluk",
      "Anahtar {olmali} karakter olmalı, {gelen} geldi ({ipucu}).", {
        olmali: ANAHTAR_HANE, gelen: temiz.length, ipucu: ipucu,
      }));
  }
  let bit = 0, deger = 0;
  const cikti = [];
  for (const h of temiz) {
    const i = ALFABE.indexOf(h);
    if (i < 0) throw new Error(`Anahtarda gecersiz karakter: ${h}`);
    deger = (deger << 5) | i;
    bit += 5;
    if (bit >= 8) {
      cikti.push((deger >>> (bit - 8)) & 255);
      bit -= 8;
    }
    deger &= (1 << bit) - 1;
  }
  // Artan 4 bit sifir olmali: aksi halde anahtar yanlis yazilmis demektir.
  if (deger !== 0) throw new Error("Anahtar bozuk (son karakter tutmuyor).");
  return new Uint8Array(cikti);
}

export function onaltilik(bayt) {
  return [...bayt].map((x) => x.toString(16).padStart(2, "0")).join("");
}

async function sha256(bayt) {
  return new Uint8Array(await crypto.subtle.digest("SHA-256", bayt));
}

/** Alan ayrimli turetme: ayni anahtardan farkli amaclar icin farkli, birbirinden
 *  cikarilamayan degerler. SHA-256(anahtar || "onkosilico/v1/" + etiket). */
async function turet(anahtar, etiket) {
  const e = enc.encode("onkosilico/v1/" + etiket);
  const birlesik = new Uint8Array(anahtar.length + e.length);
  birlesik.set(anahtar, 0);
  birlesik.set(e, anahtar.length);
  return sha256(birlesik);
}

export async function belirtecler(anahtar) {
  return {
    yaz_tok: onaltilik(await turet(anahtar, "yaz")),
    isci_tok: onaltilik(await turet(anahtar, "isci")),
  };
}

async function aes_anahtari(anahtar) {
  return crypto.subtle.importKey("raw", await turet(anahtar, "aes"),
    { name: "AES-GCM" }, false, ["encrypt", "decrypt"]);
}

export async function sifrele(anahtar, ad, duz) {
  const iv = new Uint8Array(IV_BAYT);
  crypto.getRandomValues(iv);
  const ct = new Uint8Array(await crypto.subtle.encrypt(
    { name: "AES-GCM", iv, additionalData: enc.encode("onkosilico/v1/" + ad) },
    await aes_anahtari(anahtar), duz));
  const cikti = new Uint8Array(1 + IV_BAYT + ct.length);
  cikti[0] = SURUM;
  cikti.set(iv, 1);
  cikti.set(ct, 1 + IV_BAYT);
  return cikti;
}

export async function coz(anahtar, ad, bayt) {
  if (bayt.length < 1 + IV_BAYT + 16) throw new Error("Sifreli veri cok kisa.");
  if (bayt[0] !== SURUM) throw new Error(`Bilinmeyen sifre surumu: ${bayt[0]}`);
  const iv = bayt.slice(1, 1 + IV_BAYT);
  const ct = bayt.slice(1 + IV_BAYT);
  try {
    return new Uint8Array(await crypto.subtle.decrypt(
      { name: "AES-GCM", iv, additionalData: enc.encode("onkosilico/v1/" + ad) },
      await aes_anahtari(anahtar), ct));
  } catch {
    // Mesaj bilerek tek: yanlis anahtar, bozulmus veri ve yanlis blob ayni
    // gorunur; hangisi oldugunu ayirt etmek bir bilgi sizdirir.
    throw new Error("Cozulemedi: anahtar yanlis ya da veri bozulmus.");
  }
}

export const json_sifrele = (anahtar, ad, nesne) =>
  sifrele(anahtar, ad, enc.encode(JSON.stringify(nesne)));
export const json_coz = async (anahtar, ad, bayt) =>
  JSON.parse(bayt_metin(await coz(anahtar, ad, bayt)));

export function base64_kodla(bayt) {
  let s = "";
  for (let i = 0; i < bayt.length; i += 0x8000) {
    s += String.fromCharCode(...bayt.subarray(i, i + 0x8000));
  }
  return btoa(s);
}
export function base64_coz(metin) {
  const s = atob(metin);
  const b = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
  return b;
}

/** Kullaniciya gosterilen tek dize: KOD.ANAHTAR (dortlu gruplar, tireli). */
export function eslestirme_dizesi(kod, anahtar) {
  const grupla = (s) => s.match(/.{1,4}/g).join("-");
  return grupla(kod) + "." + grupla(base32_kodla(anahtar));
}

/** YAPISTIRMA BOZULMALARINI HOSGORUR (A59 madde 4, 24 Aralik 2026).
 *  Kullanici dizeyi Colab'daki gizli kutuya ve bazen adres cubuguna
 *  yapistiriyor; bu yolda dizeye dort sey karisiyor: adresin tamami
 *  (sayfa dizeyi adrese de yazar: ...#KOD.ANAHTAR), tirnak/parantez,
 *  satir sonu ve bosluk, fazladan nokta. Ilk ucu sessizce duzeltilir
 *  (ucu de geriye anlamli tek bir dize birakir); dorduncusu duzeltilmez,
 *  cunku hangi parcanin dize oldugu tahmin edilemez -- ama ne oldugu sade
 *  Turkceyle soylenir. `src/is_sifre.py:eslestirme_duzelt` AYNI kurallari
 *  uygular; ikisinin ayni girdileri kabul ettigi testle denetlenir. */
const KIRP = " \t\r\n\"'`<>()[]{},;:";

export function eslestirme_duzelt(dize) {
  let s = String(dize).trim();
  if (s.includes("#")) s = s.slice(s.lastIndexOf("#") + 1);
  s = s.replace(/\s+/g, "");
  let bas = 0, son = s.length;
  while (bas < son && KIRP.includes(s[bas])) bas++;
  while (son > bas && KIRP.includes(s[son - 1])) son--;
  s = s.slice(bas, son);
  const parca = s.split(".").filter((p) => p.length > 0);
  if (parca.length === 0) {
    throw new Error(T("dize.bos",
      "Dize boş geldi: yapıştırma tutmamış olabilir. Sayfadaki \"Colab'ı "
      + "aç\" düğmesi dizeyi panoya kopyalar."));
  }
  if (parca.length === 1) {
    throw new Error(T("dize.nokta-yok",
      "Dizede NOKTA yok. Dize şöyle görünür: KOD.ANAHTAR — 12 karakterlik "
      + "iş kodu, bir nokta, sonra uzun anahtar."));
  }
  if (parca.length > 2) {
    throw new Error(T("dize.cok-nokta",
      "Dizede {n} nokta var, bir tane olmalı. Ya dize iki kez yapıştırıldı "
      + "ya da yanına başka bir metin karıştı.", { n: parca.length - 1 }));
  }
  return parca[0] + "." + parca[1];
}

export function eslestirme_coz(dize) {
  const parca = eslestirme_duzelt(dize).split(".");
  const kod = base32_duzelt(parca[0]);
  if (kod.length !== 12) {
    throw new Error(T("dize.kod-uzunluk",
      "İş kodu 12 karakter olmalı, {gelen} karakter geldi. Noktadan ÖNCEKİ "
      + "kısım iş kodudur; {ipucu}", {
        gelen: kod.length,
        ipucu: kod.length < 12
          ? T("dize.kod-yarim", "yapıştırma yarım kalmış olabilir.")
          : T("dize.kod-fazla", "yanına fazladan metin karışmış olabilir."),
      }));
  }
  return { kod, anahtar: base32_coz(parca[1]) };
}
