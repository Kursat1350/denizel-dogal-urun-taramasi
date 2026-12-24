// OnkoSilico — sonuc paketini acan modul (DUZELTILECEKLER A57 madde 4).
//
// NE YAPIYOR
// ----------
// Isci, taramayi kullanicinin kendi Colab'inda kosturur ve ciktiyi tek bir
// ZIP olarak (sifreli) birakir. Bu modul o ZIP'i okuyup sayfanin
// gosterebilecegi VERIYE cevirir: kunye, aday tablosu, grafikler, ham
// tablolar.
//
// EN ONEMLI KARAR — SONUCTAN DA KOD DEGIL VERI ALIYORUZ
// -----------------------------------------------------
// Pakette `site/index.html` hazir duruyor: asama 7'nin urettigi, her seyi
// (yontem metni, model kunyeleri, ligand defteri, grafikler) icinde tasiyan
// tam rapor sayfasi. Onu bir cerceveye koymak EN KOLAY yoldu ve
// SECILMEDI. Sebebi:
//
//   * O HTML sunucudan geliyor. Sifreli geliyor ve anahtari yalnizca
//     kullanici biliyor, ama esleştirme dizesini ele geciren biri sonuc
//     blobunu DEGISTIREBILIR. O zaman sayfanin ortasinda, onkosilico.me
//     adresinin altinda, baskasinin yazdigi bir HTML calisirdi.
//   * Betiksiz (sandbox) gostermek de ise yaramiyor: o sayfanin tablosunu
//     JavaScript ciziyor, yani betiksiz cercevede tablo BOS cikardi. Bos
//     tablo bu projede defalarca "sonuc yok" diye okundu (kusur 35).
//
// Bu yuzden sayfa raporu KENDI koduyla, `site/veri.json`'daki veriden
// yeniden ciziyor. Bu, A43'un "ise KOD degil VERI gider" ilkesinin ters
// yonu: sonuctan da kod degil veri aliyoruz. `veri.json` 39 kolonu ve tam
// kunyeyi (BBB model karti, ADMET kartlari, referans ilac, yan hedef,
// secim kipi, redocking) zaten tasiyor — kaybedilen bilgi yok.
//
// Bu modul SAF: ag istegi yapmaz, anahtara dokunmaz, DOM'a yazmaz.
// Cizim isi `hesapla.js`'de ve orada her metin textContent ile yaziliyor.

import { zip_dizini, zip_ver } from "./hesapla-dosya.js";

// Grafik olarak gosterilecek dosyalar. Uzanti BEYAZ LISTE: pakete bir gun
// baska bir sey girerse tarayiciya "bunu resim diye ac" dememis oluruz.
const FIGUR_DESEN = /^site\/figures\/[^/]+\.png$/i;
// 2B yapi cizimleri (A61 madde 2). Asama 7 bunlari RDKit ile URETIP pakete
// koyuyor; tarayici yalnizca gosteriyor. Uzanti yine BEYAZ LISTE.
const CIZIM_DESEN = /^site\/cizimler\/[^/]+\.svg$/i;
const VERI_YOLU = "site/veri.json";

// Bir paketten en cok bu kadar grafik gosterilir. Tavan var cunku her
// grafik bir blob: URL tutuyor ve blob'lar sayfa kapanana kadar bellekte
// kaliyor. Bugunku koşumlar 10 figur uretiyor; 50 bol bir pay.
export const EN_COK_FIGUR = 50;

// Cizim tavani. Asama 7 bugun `config.SITE_CIZIM_SAYISI` (10) cizim
// uretiyor; 30 bol bir pay. Tavan ASILIRSA sessiz kalinmiyor, kac tanesinin
// gosterilmedigi yaziliyor.
export const EN_COK_CIZIM = 30;

/** Baytlari metne cevir. Bozuk bayt varsa COKMEZ, gorunur hale gelir. */
function metin(bayt) {
  return new TextDecoder("utf-8", { fatal: false }).decode(bayt);
}

/**
 * Sonuc ZIP'ini oku.
 *
 * Doner: {veri, figurler:[{ad,bayt}], tablolar:[{ad,satirlar,basliklar}],
 *         dosyalar:[ad], eksikler:[metin]}
 *
 * `eksikler` BOS GECILMEZ: pakette olmayan her sey adiyla yazilir, cunku
 * "gosterilmedi" ile "pakette yok" ayri seylerdir ve kullanici hangisi
 * oldugunu bilmeli.
 */
export async function paketi_ac(bayt) {
  const girdiler = zip_dizini(bayt).filter((e) => !e.ad.endsWith("/"));
  const dosyalar = girdiler.map((e) => e.ad);
  const eksikler = [];
  const bul = (ad) => girdiler.find((e) => e.ad === ad);

  // --- kunye + aday tablosu (site/veri.json) ------------------------------
  let veri = null;
  const vg = bul(VERI_YOLU);
  if (!vg) {
    eksikler.push(`Pakette ${VERI_YOLU} yok: aday tablosu ve künye ` +
                  "gösterilemiyor. (Aşama 7 koşmamış olabilir; aşama " +
                  "günlükleri paketin logs/ klasöründe.)");
  } else {
    try {
      veri = JSON.parse(metin(await zip_ver(bayt, vg)));
    } catch (e) {
      // Bozuk JSON'u SESSIZCE yutmuyoruz: sayisi belli olmayan bir tablo
      // gostermektense sebebini yazmak dogru.
      eksikler.push(`${VERI_YOLU} okunamadı (${e.message}); aday tablosu yok.`);
    }
  }
  if (veri && !Array.isArray(veri.satirlar)) {
    eksikler.push(`${VERI_YOLU} içinde "satırlar" listesi yok; tablo çizilemiyor.`);
    veri = null;
  }

  // --- grafikler (site/figures/*.png) -------------------------------------
  const figurler = [];
  const fg = girdiler.filter((e) => FIGUR_DESEN.test(e.ad))
                     .sort((a, b) => a.ad.localeCompare(b.ad, "tr"));
  for (const e of fg.slice(0, EN_COK_FIGUR)) {
    figurler.push({ ad: e.ad.replace(/^site\/figures\//, ""),
                    bayt: await zip_ver(bayt, e) });
  }
  if (fg.length > EN_COK_FIGUR) {
    eksikler.push(`Pakette ${fg.length} grafik var, ilk ${EN_COK_FIGUR} ` +
                  "tanesi gösteriliyor; hepsi indirilen paketin içinde.");
  }
  if (!fg.length) eksikler.push("Pakette grafik (site/figures/*.png) yok.");

  // --- 2B yapi cizimleri (site/cizimler/*.svg) ----------------------------
  // SVG, `<img src="blob:">` olarak gosteriliyor (cizim kodu hesapla.js'de).
  // Sayfaya GOMULMUYOR: gomulu SVG'nin icindeki betik calisir, <img>
  // icindeki calismaz. Paket sunucudan geliyor, yani icerigi guvenilmez
  // kabul ediliyor -- `site/index.html`i cerceveye koymama karariyla ayni
  // sebep.
  const cizimler = [];
  const cg = girdiler.filter((e) => CIZIM_DESEN.test(e.ad))
                     .sort((a, b) => a.ad.localeCompare(b.ad, "tr"));
  for (const e of cg.slice(0, EN_COK_CIZIM)) {
    cizimler.push({ ad: e.ad.replace(/^site\/cizimler\//, ""),
                    bayt: await zip_ver(bayt, e) });
  }
  if (cg.length > EN_COK_CIZIM) {
    eksikler.push(`Pakette ${cg.length} yapı çizimi var, ilk ${EN_COK_CIZIM} ` +
                  "tanesi gösteriliyor; hepsi indirilen paketin içinde.");
  }
  // "Cizim yok" iki ayri sey olabilir ve ikisi ayri yaziliyor: paket bu
  // ozellikten ONCE uretilmisse cizim HIC yoktur; sonra uretilmisse ve yine
  // yoksa, cizim ADIMI yapilmamistir. Ikisini de "yok" diye gecmek, kusur
  // 35'in ailesi olurdu.
  if (!cg.length) {
    eksikler.push("Pakette yapı çizimi (site/cizimler/*.svg) yok: bu paket " +
                  "çizim özelliğinden önce üretilmiş ya da aşama 7 çizimi " +
                  "yapamamış olabilir (sebebi paketin logs/ klasöründe).");
  }

  // --- ham tablolar (results/*.csv) ---------------------------------------
  // Bunlar aday tablosunun YERINE degil, YANINA: `veri.json` sayfanin
  // gosterdigi tabloyu tasir, `results/` ise asamalarin biraktigi her
  // tabloyu (huni, ligand defteri, yerlestirme ciktisi...).
  const tablolar = [];
  const tg = girdiler.filter((e) => /^results\/[^/]+\.csv$/i.test(e.ad))
                     .sort((a, b) => a.ad.localeCompare(b.ad, "tr"));
  for (const e of tg) {
    tablolar.push({ ad: e.ad.replace(/^results\//, ""), girdi: e });
  }
  if (!tg.length) eksikler.push("Pakette ham tablo (results/*.csv) yok.");

  return { veri, figurler, cizimler, tablolar, dosyalar, eksikler, bayt };
}

/**
 * Secilen ham tabloyu coz. Tembel: tablolar ancak kullanici secince
 * okunuyor, cunku bir koşumda 20'den fazla CSV olabiliyor ve hepsini
 * bastan ayristirmak sayfayi bos yere bekletir.
 */
export async function tabloyu_coz(paket, ad) {
  const t = paket.tablolar.find((x) => x.ad === ad);
  if (!t) throw new Error(`Pakette "${ad}" tablosu yok.`);
  if (!t.cozulmus) {
    const ham = metin(await zip_ver(paket.bayt, t.girdi));
    t.cozulmus = csv_satirlari(ham);
  }
  return t.cozulmus;
}

// En cok bu kadar satir cizilir. Tavan gorunurdur: asilirsa sayfa kac
// satirin gosterilmedigini SOYLER (sessizce kesmek, eksik bir tabloyu tam
// gibi gosterirdi).
export const EN_COK_SATIR = 500;

/**
 * CSV metnini basliklar + satirlara cevir.
 *
 * `hesapla-dosya.js`'deki `csv_oku` KULLANILMIYOR, bilerek: o molekul
 * yuklemek icin yazildi ve yalnizca SMILES/ad kolonlarini ariyor,
 * otekileri atiyor. Burada tablonun TAMAMI gerekiyor.
 */
export function csv_satirlari(ham) {
  const satirlar = ham.split(/\r?\n/).filter((s) => s.length);
  if (!satirlar.length) return { basliklar: [], satirlar: [], toplam: 0 };
  const ayirac = (satirlar[0].match(/\t/g) || []).length >
                 (satirlar[0].match(/,/g) || []).length ? "\t" : ",";
  const boL = (s) => {
    // Tirnakli alanlari (icinde ayirac olabilir) dogru bolmek icin basit
    // bir durum makinesi. Bos birakilsa "C(=O),N" gibi bir SMILES tabloyu
    // kaydirirdi.
    const cikti = [];
    let suan = "", tirnak = false;
    for (let i = 0; i < s.length; i++) {
      const c = s[i];
      if (tirnak) {
        if (c === '"' && s[i + 1] === '"') { suan += '"'; i++; }
        else if (c === '"') tirnak = false;
        else suan += c;
      } else if (c === '"') tirnak = true;
      else if (c === ayirac) { cikti.push(suan); suan = ""; }
      else suan += c;
    }
    cikti.push(suan);
    return cikti;
  };
  const basliklar = boL(satirlar[0]);
  const govde = satirlar.slice(1, 1 + EN_COK_SATIR).map(boL);
  return { basliklar, satirlar: govde, toplam: satirlar.length - 1 };
}
