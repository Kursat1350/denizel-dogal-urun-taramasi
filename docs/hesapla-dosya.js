// OnkoSilico — molekul DOSYASI okuma (A57 madde 1).
//
// NEDEN AYRI DOSYA: bu modul yalnizca METIN cozumler. Ag istegi yapmaz,
// sifreleme anahtarina dokunmaz, DOM'a yazmaz. Boylece "kullanicinin
// dosyasini okuyan kod" ile "anahtari tutan kod" ayri yerlerde duruyor ve
// her ikisi de ayri ayri denetlenebiliyor (tests/test_is_kuyrugu.py).
//
// SDF SINIRI, SAKLANMIYOR: SDF'in asil icerigi bir ATOM BLOGUDUR; ondan
// SMILES uretmek icin RDKit gerekir ve RDKit tarayicida yok. Bu yuzden
// burada yalnizca SDF'in VERI ALANLARI okunuyor -- tipki depodaki
// `src/ornek_kutuphane.py` gibi. Alan yoksa sessizce bos donmuyoruz,
// kullaniciya nedenini soyluyoruz.

export const EN_BUYUK_DOSYA = 64 * 1024 * 1024;   // 64 MB: daha buyugu tarayiciyi kilitler
const SMILES_ALAN = ["smiles", "canonical_smiles", "isomeric_smiles", "smi",
                     "structure", "can_smiles"];
const AD_ALAN = ["compound_id", "cmnpd_id", "id", "ad", "name", "title",
                 "molecule_name", "chembl_id", "mol_id"];

function normal(ad) {
  return String(ad || "").trim().toLowerCase().replace(/[\s_\-.]/g, "");
}
function alan_bul(basliklar, adaylar) {
  const n = basliklar.map(normal);
  for (const a of adaylar) {
    const i = n.indexOf(normal(a));
    if (i >= 0) return i;
  }
  return -1;
}

// --- CSV / TSV -------------------------------------------------------------
// Tirnakli alanlari da okur ("" ile kacirilmis tirnak dahil). SMILES'ta virgul
// gecmez, ama ADLARDA gecer ve tirnakla sarilir.
export function csv_satiri(satir, ayirac) {
  const parca = [];
  let simdiki = "";
  let tirnakta = false;
  for (let i = 0; i < satir.length; i++) {
    const c = satir[i];
    if (tirnakta) {
      if (c === '"') {
        if (satir[i + 1] === '"') { simdiki += '"'; i++; } else { tirnakta = false; }
      } else { simdiki += c; }
    } else if (c === '"') {
      tirnakta = true;
    } else if (c === ayirac) {
      parca.push(simdiki); simdiki = "";
    } else {
      simdiki += c;
    }
  }
  parca.push(simdiki);
  return parca.map((x) => x.trim());
}

function ayirac_sec(ilk_satir) {
  // Virgul mu sekme mi noktali virgul mu: hangisi daha cok alan uretiyorsa.
  let en_iyi = ",";
  let en_cok = 1;
  for (const a of [",", "\t", ";"]) {
    const n = csv_satiri(ilk_satir, a).length;
    if (n > en_cok) { en_cok = n; en_iyi = a; }
  }
  return en_iyi;
}

export function csv_oku(metin) {
  const satirlar = metin.split(/\r?\n/).filter((s) => s.trim() !== "");
  if (!satirlar.length) {
    return { kayitlar: [], not: T("csv.bos", "Dosya boş.") };
  }
  const ayirac = ayirac_sec(satirlar[0]);
  const basliklar = csv_satiri(satirlar[0], ayirac);
  const si = alan_bul(basliklar, SMILES_ALAN);
  if (si < 0) {
    return { kayitlar: [],
      not: T("csv.smiles-sutunu-yok",
        "Bu dosyada SMILES sütunu bulunamadı. Bulunan sütunlar: {bulunan}. "
        + "Sütun başlığı şunlardan biri olmalı: {olmali}.", {
          bulunan: basliklar.join(", "), olmali: SMILES_ALAN.join(", "),
        }) };
  }
  const ai = alan_bul(basliklar, AD_ALAN);
  const kayitlar = [];
  for (const s of satirlar.slice(1)) {
    const p = csv_satiri(s, ayirac);
    const smiles = (p[si] || "").trim();
    if (!smiles) continue;
    kayitlar.push({ smiles, ad: ai >= 0 ? (p[ai] || "").trim() : "" });
  }
  const not = T("csv.sutun-okundu", "{ad} sütunu okundu",
    { ad: basliklar[si] })
    + (ai >= 0
      ? T("csv.ad-sutunu", ", adlar {ad} sütunundan alındı.",
          { ad: basliklar[ai] })
      : T("csv.ad-sutunu-yok", ", ad sütunu yoktu."));
  return { kayitlar, not };
}

// --- SDF (yalnizca veri alanlari) -----------------------------------------
export function sdf_oku(metin) {
  const kayitlar = [];
  const bloklar = metin.split(/^\$\$\$\$\s*$/m);
  let alan_gorundu = false;
  for (const blok of bloklar) {
    if (!blok.trim()) continue;
    const alanlar = {};
    const satirlar = blok.split(/\r?\n/);
    for (let i = 0; i < satirlar.length; i++) {
      const m = /^>\s*(?:\d+\s+)?<([^>]+)>/.exec(satirlar[i]);
      if (!m) continue;
      alan_gorundu = true;
      const deger = [];
      for (let j = i + 1; j < satirlar.length && satirlar[j].trim() !== ""; j++) {
        deger.push(satirlar[j].trim());
      }
      alanlar[m[1].trim()] = deger.join(" ");
    }
    const adlar = Object.keys(alanlar);
    const si = alan_bul(adlar, SMILES_ALAN);
    if (si < 0) continue;
    const smiles = (alanlar[adlar[si]] || "").trim();
    if (!smiles) continue;
    const ai = alan_bul(adlar, AD_ALAN);
    const ad = ai >= 0 ? (alanlar[adlar[ai]] || "").trim()
                       : (satirlar[0] || "").trim();
    kayitlar.push({ smiles, ad });
  }
  if (!kayitlar.length) {
    return { kayitlar: [], not: alan_gorundu
      ? T("sdf.alan-var-smiles-yok",
          "Bu SDF'te veri alanları var ama hiçbirinde SMILES yok. Bu sayfa "
          + "SDF'in atom bloğunu okuyamaz (RDKit gerekir, tarayıcıda yok), "
          + "yalnızca hazır SMILES alanını okur. Dosyayı CSV'ye çevirip "
          + "SMILES sütunuyla yükle.")
        : T("sdf.alan-yok",
            "Bu SDF'te hiç veri alanı yok — yalnızca atom blokları var. Bu "
            + "sayfa atom bloğunu okuyamaz (RDKit gerekir, tarayıcıda yok). "
            + "Dosyayı CSV'ye çevir.") };
  }
  return { kayitlar, not: T("sdf.bulundu",
    "{n} kayıtta SMILES alanı bulundu.", { n: kayitlar.length }) };
}

// --- duz liste (.smi / .txt) ----------------------------------------------
export function smi_oku(metin) {
  const kayitlar = [];
  for (const ham of metin.split(/\r?\n/)) {
    const s = ham.trim();
    if (!s || s.startsWith("#")) continue;
    const p = s.split(/[\s\t]+/);
    kayitlar.push({ smiles: p[0], ad: p.slice(1).join(" ") });
  }
  return { kayitlar, not: T("smi.ilk-sutun",
    "Her satırın ilk sütunu SMILES sayıldı.") };
}

// --- sikistirma ------------------------------------------------------------
async function akisi_coz(bayt, bicim) {
  if (typeof DecompressionStream !== "function") {
    throw new Error(T("zip.tarayici-acamiyor",
      "Bu tarayıcı sıkıştırılmış dosya açamıyor (DecompressionStream yok). "
      + "Dosyayı kendin açıp yükle."));
  }
  const akis = new Blob([bayt]).stream().pipeThrough(new DecompressionStream(bicim));
  return new Uint8Array(await new Response(akis).arrayBuffer());
}

// ZIP: yalnizca okumak icin gereken kadari. Merkezi dizini SONDAN bulur
// (EOCD). Desteklenen yontem: 0 (saklanmis) ve 8 (deflate). Baskasi
// gelirse sessizce bos donmek yerine SOYLER.
//
// Iki parcali: once DIZIN okunur, sonra istenen girdi COZULUR. Boyle
// bolundu cunku iki ayri is ayni ZIP'i okuyor: molekul yukleme (ilk uygun
// dosyayi alir) ve sonuc paketi (adiyla bircok dosya ister, A57/4).
// Ikinci bir ZIP okuyucu yazmak, birinin sessizce eskimesi demekti.

/** ZIP'in merkezi dizinini oku. Doner: [{ad, yontem, sikisik, boyut, yerel}].
 *
 * `boyut` ACILMIS boyut (A61/3a'da eklendi): bir dosyayi ACMADAN once
 * "bu ne kadar yer tutacak" sorusunu yanitlamak icin gerekiyor. Sikisik
 * boyuta bakmak yeterli degildi -- sikistirilmis 1 MB, acilinca yuzlerce
 * MB olabilir (zip bombasi).
 */

// A72/2: ceviri yardimcisi. Gerekcesi `dil-metin.js`in basinda
// yazili (ozetle: dairesel bagimlilik olmasin diye ayri dosyada).
import { T } from "./dil-metin.js";
export function zip_dizini(bayt) {
  const g = new DataView(bayt.buffer, bayt.byteOffset, bayt.byteLength);
  let eocd = -1;
  for (let i = bayt.length - 22; i >= 0 && i >= bayt.length - 22 - 65535; i--) {
    if (g.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) {
    throw new Error(T("zip.sonu-yok",
      "ZIP dosyasının sonu bulunamadı; dosya bozuk olabilir."));
  }
  const adet = g.getUint16(eocd + 10, true);
  let yer = g.getUint32(eocd + 16, true);
  const girdiler = [];
  for (let i = 0; i < adet; i++) {
    if (g.getUint32(yer, true) !== 0x02014b50) break;
    const yontem = g.getUint16(yer + 10, true);
    const sikisik = g.getUint32(yer + 20, true);
    const boyut = g.getUint32(yer + 24, true);
    const ad_n = g.getUint16(yer + 28, true);
    const ek_n = g.getUint16(yer + 30, true);
    const yorum_n = g.getUint16(yer + 32, true);
    const yerel = g.getUint32(yer + 42, true);
    const ad = new TextDecoder().decode(bayt.subarray(yer + 46, yer + 46 + ad_n));
    // ZIP64'te bu alan 0xFFFFFFFF olur, yani "gercek boyut baska yerde".
    // O zaman BILMIYORUZ deyip null birakiyoruz; uyduramayiz.
    girdiler.push({ ad, yontem, sikisik,
                    boyut: boyut === 0xFFFFFFFF ? null : boyut, yerel });
    yer += 46 + ad_n + ek_n + yorum_n;
  }
  return girdiler;
}

/** Dizinden gelen bir girdiyi coz. `.gz` ise ikinci kez acilir. */
export async function zip_ver(bayt, e) {
  const g = new DataView(bayt.buffer, bayt.byteOffset, bayt.byteLength);
  if (g.getUint32(e.yerel, true) !== 0x04034b50) throw new Error("ZIP girdisi bozuk.");
  const ad_n = g.getUint16(e.yerel + 26, true);
  const ek_n = g.getUint16(e.yerel + 28, true);
  const bas = e.yerel + 30 + ad_n + ek_n;
  const ham = bayt.subarray(bas, bas + e.sikisik);
  let icerik;
  if (e.yontem === 0) icerik = ham;
  else if (e.yontem === 8) icerik = await akisi_coz(ham, "deflate-raw");
  else {
    throw new Error(T("zip.bilinmeyen-yontem",
      "ZIP'teki \"{ad}\" bilinmeyen bir yöntemle sıkıştırılmış "
      + "({yontem}).", { ad: e.ad, yontem: e.yontem }));
  }
  if (/\.gz$/i.test(e.ad)) icerik = await akisi_coz(icerik, "gzip");
  return icerik;
}

async function zip_ac(bayt) {
  const girdiler = zip_dizini(bayt);
  const uygun = girdiler.filter((e) =>
    !e.ad.endsWith("/") && !e.ad.startsWith("__MACOSX/") &&
    /\.(smi|txt|csv|tsv|sdf|gz)$/i.test(e.ad));
  if (!uygun.length) {
    throw new Error(T("zip.molekul-dosyasi-yok",
      "ZIP içinde okunabilir bir molekül dosyası yok. İçindekiler: {liste}",
      { liste: girdiler.map((x) => x.ad).join(", ") }));
  }
  const e = uygun[0];
  return { ad: e.ad.replace(/\.gz$/i, ""), bayt: await zip_ver(bayt, e),
           cokluk: uygun.length };
}

// --- disa acilan tek kapi --------------------------------------------------
/** Dosyayi oku, "SMILES ad" satirlarina cevir. Doner: {metin, not, sayi}. */
export async function dosyayi_oku(dosya) {
  if (dosya.size > EN_BUYUK_DOSYA) {
    throw new Error(T("dosya.cok-buyuk",
      "Dosya {mb} MB; üst sınır {ust} MB.", {
        mb: Math.round(dosya.size / 1048576),
        ust: EN_BUYUK_DOSYA / 1048576,
      }));
  }
  let bayt = new Uint8Array(await dosya.arrayBuffer());
  let ad = dosya.name;
  let onek = "";
  if (/\.zip$/i.test(ad)) {
    const z = await zip_ac(bayt);
    bayt = z.bayt; ad = z.ad;
    onek = T("zip.icinden-okundu", "ZIP içinden \"{ad}\" okundu", { ad: z.ad })
      + (z.cokluk > 1
        ? T("zip.ilki", " ({n} uygun dosyadan ilki). ", { n: z.cokluk })
        : ". ");
  } else if (/\.gz$/i.test(ad)) {
    bayt = await akisi_coz(bayt, "gzip");
    ad = ad.replace(/\.gz$/i, "");
    onek = T("gz.acildi", "Sıkıştırma açıldı. ");
  }
  const metin = new TextDecoder("utf-8", { fatal: false }).decode(bayt);
  let sonuc;
  if (/\.sdf$/i.test(ad)) sonuc = sdf_oku(metin);
  else if (/\.(csv|tsv)$/i.test(ad)) sonuc = csv_oku(metin);
  else if (/\.(smi|txt)$/i.test(ad)) sonuc = smi_oku(metin);
  else {
    // Uzanti tanidik degil: icerige bak. Once SDF isareti, sonra baslik satiri.
    if (/^\$\$\$\$\s*$/m.test(metin)) sonuc = sdf_oku(metin);
    else if (alan_bul(csv_satiri(metin.split(/\r?\n/)[0] || "", ayirac_sec(metin.split(/\r?\n/)[0] || "")), SMILES_ALAN) >= 0) sonuc = csv_oku(metin);
    else sonuc = smi_oku(metin);
    onek += T("dosya.uzanti-taninmadi", "Uzantı tanınmadı, içeriğe bakıldı. ");
  }
  const satir = sonuc.kayitlar.map((k) => (k.ad ? `${k.smiles} ${k.ad}` : k.smiles));
  return { metin: satir.join("\n"), sayi: satir.length, not: onek + sonuc.not };
}
