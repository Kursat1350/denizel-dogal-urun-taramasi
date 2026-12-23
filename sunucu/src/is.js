/**
 * OnkoSilico — is kuyrugu (DUZELTILECEKLER A43).
 *
 * NE ISE YARIYOR. Ana sitedeki sayfa, kullanicinin KENDI Colab hesabinda
 * kosan bir isci icin is birakir; isci isi alir, ilerlemeyi bildirir ve
 * sonucu birakir; sayfa ilerlemeyi ve sonucu geri okur. Arat'in hesabi
 * hesaplama icin KULLANILMAZ; sunucu yalnizca baytlari tasir.
 *
 * ---------------------------------------------------------------------
 * GIZLILIK: SUNUCU ICERIGI OKUYAMAZ (oturum uclarindan FARKLI)
 * ---------------------------------------------------------------------
 * Eski `/v1/oturum` paketleri sifresizdi. Burada her sey TARAYICIDA
 * sifrelenir (AES-256-GCM). Sifre anahtari bu sunucuya HICBIR ZAMAN
 * gelmez: yalnizca ondan turetilmis iki yetki belirtecinin SHA-256 ozeti
 * gelir ve ozetten anahtar geri cikmaz. Saklanan baytlar sifreli oldugu
 * icin sunucuyu isleten kisi (Arat dahil) molekulleri ve sonuclari OKUYAMAZ.
 *
 * Bu, "kimse okuyamaz" demek DEGIL: anahtar eslestirme dizesinin icinde ve
 * o dizeyi gorebilen herkes icerigi acar. Sunucu tarafi icin gecerli olan
 * budur; kullanicinin kendi ekraninda ve Colab'inda icerik acik durur.
 *
 * ---------------------------------------------------------------------
 * SUNUCU OZET/DOGRULAMA YAPMAZ — AES-GCM zaten yapiyor
 * ---------------------------------------------------------------------
 * GCM kimlik dogrulamali sifrelemedir: bozulmus ya da degistirilmis bir
 * bayt dizisi cozulurken HATA verir. Bu yuzden eski uclardaki gibi ayri bir
 * SHA-256 saklamiyoruz. Ek olarak her blob'un "ek veri"sine (AAD) adi
 * yazilir; yani girdi, sonuc diye sunulamaz.
 *
 * ---------------------------------------------------------------------
 * ISE KOD GELMEZ, YALNIZCA VERI
 * ---------------------------------------------------------------------
 * Girdi bir molekul listesi ve ayarlardir. Isci bu girdiyi calistirmaz;
 * degerlerini kendi izin listesine gore dogrular (isci tarafinin
 * sorumlulugu, `sunucu/IS_BICIMI.md`). Aksi halde bu sunucu, kullanicinin
 * Colab'inda komut kosturan bir kapi olurdu.
 *
 * FATURA: index.js'teki frenler BURADA da gecerli: toplam tavan ve saklama
 * suresi ayni sayac ve ayni R2 kovasini paylasir.
 */

// Tavanlar. ONDALIK MB (1000x1000) — gizlilik metnindeki sayilarla ayni.
export const GIRDI_TAVANI = 8 * 1000 * 1000;       // 8 MB
export const OZET_TAVANI = 1 * 1000 * 1000;        // 1 MB
export const SONUC_TAVANI = 90 * 1024 * 1024;      // 90 MB (Worker istek siniri 100 MB)
// NOT (dürüstlük): tek tek tavanlarin toplami (8 + 1 + 94,4 = ~103 MB) bu
// tavanin ALTINDA; yani su an bu fren HIC TETIKLENEMEZ, yalnizca yedek
// emniyettir (ileride tek tavanlardan biri artirilirsa devreye girer).
// Testte "tetiklenir" diye sinanmadi cunku sinanamaz.
export const IS_TOPLAM_TAVANI = 150 * 1000 * 1000; // 150 MB, girdi+ozet+sonuc birlikte
// Devam paketi (A57/5): isci her asamadan sonra birakir, yeni bir oturumda
// ayni isi alan isci indirip KALDIGI YERDEN surer. OLCULDU (24 Aralik,
// gercek kosum agaclari): yalin paket 3,4-3,8 MB zip. 20 MB bol bir pay;
// 200 molekullu bir kosumda pozlar buyuyecegi icin ~8 MB bekleniyor.
export const ARA_TAVANI = 20 * 1000 * 1000;        // 20 MB
export const ILERLEME_TAVANI = 4096;               // karakter (base64)
export const AKTIF_IS_TAVANI = 1000;               // ayni anda en fazla bu kadar is

// ---------------------------------------------------------------------------
// YOKLAMA SIKLIGI — istek butcesini koruyan tek fren
// ---------------------------------------------------------------------------
// Ucretsiz Worker plani GUNDE 100 BIN istek verir. Yoklama bir dongudur:
// 2 saniyede bir yoklayan TEK bir isci gunde 43 200 istek eder, ikisi 86 400.
// Yani hatali yazilmis ya da kotu niyetli tek bir isci, gunun butun butcesini
// yiyip OTEKI kullanicilarin islerini durdurabilir.
//
// Bu bir FATURA deligi DEGIL (index.js'in basindaki olcume bak: Worker ve
// D1'de sinir asilinca istek hata verir, fatura olusmaz) -- ERISILEBILIRLIK
// meselesidir. Fren olabildigince ucuz: sayac ya da IP kaydi TUTULMUYOR
// (hesap yok, IP saklanmiyor), yalnizca kaydin kendi `son_yoklama` damgasina
// bakiliyor.
//
// SINIR (bilerek): damga `ilerleme` yazimiyla da taziliyor, yani ilerleme
// yazdiktan hemen sonraki yoklama da 429 alabilir. Zarari yok -- isci 429'u
// hata saymiyor, soylenen kadar bekleyip yeniden deniyor (src/is_isci.py).
export const YOKLAMA_EN_AZ_SN = 5;    // iki yoklama arasi en az bu kadar saniye
export const YOKLAMA_ONERILEN_SN = 15; // sunucunun istedigi aralik (isciye soylenir)

const TOK = /^[0-9a-f]{64}$/;
const DURUMLAR_ISCI = ["calisiyor", "bitti", "hata"];
const BLOB = {
  // ad: [yazan, okuyan, tavan, D1 boyut sutunu]
  girdi: ["yaz_ozeti", "isci_ozeti", GIRDI_TAVANI, "girdi_boyut"],
  ozet: ["isci_ozeti", "yaz_ozeti", OZET_TAVANI, "ozet_boyut"],
  sonuc: ["isci_ozeti", "yaz_ozeti", SONUC_TAVANI, "sonuc_boyut"],
  // `ara`: devam paketi. YAZAN DA OKUYAN DA ISCI -- sayfanin bunu okumasi
  // gerekmiyor (sayfa sonucu okur), ve okutmamak en az yetki ilkesidir.
  ara: ["isci_ozeti", "isci_ozeti", ARA_TAVANI, "ara_boyut"],
};

/**
 * Bir isin kapladigi toplam bayt. BLOB tablosundan TURETILIYOR, elle
 * toplanmiyor: `ara` eklenirken uc ayri yerde elle yazilmis toplam
 * bulundu ve biri unutulsaydi tavan sessizce yanlis sayardi (A48'in dersi:
 * ayni deger iki yerde durmasin).
 */
function toplam_boyut(kayit, haric = null) {
  let t = 0;
  for (const [, , , sutun] of Object.values(BLOB)) {
    if (sutun === haric) continue;
    t += Number(kayit[sutun] || 0);
  }
  return t;
}

function anahtar_r2(kod, ad) {
  return `is/${kod}/${ad}`;
}

async function yetkili_mi(request, kayit, sutun, Y) {
  const tok = (request.headers.get("x-onko-anahtar") || "").toLowerCase();
  // Bicim denetimi hash'ten ONCE: rastgele uzun metinleri ozetlemek bosuna
  // islemci harcatir.
  if (!TOK.test(tok)) return false;
  return Y.esit_mi(await Y.ozetle(tok), kayit[sutun]);
}

async function kayit_getir(env, kod) {
  return env.DB.prepare("SELECT * FROM is_kaydi WHERE kod = ?").bind(kod).first();
}

function canli_mi(kayit, Y) {
  return kayit.biter >= Y.simdi();
}

// ---------------------------------------------------------------------------
// Suresi dolanlari silme (index.js'teki tura EK olarak calisir)
// ---------------------------------------------------------------------------

/**
 * SIRA ONEMLI (index.js'teki oturum_sil ile ayni sebep): once R2, sonra D1.
 * Tersi olsaydi, yarim kalan bir silme R2'de SAHIPSIZ ve FATURALI dosya
 * birakirdi.
 */
async function is_sil(env, kayit) {
  for (const ad of Object.keys(BLOB)) {
    await env.PAKET.delete(anahtar_r2(kayit.kod, ad));
  }
  const toplam = toplam_boyut(kayit);
  await env.DB.batch([
    env.DB.prepare("DELETE FROM is_kaydi WHERE kod = ?").bind(kayit.kod),
    env.DB.prepare("UPDATE sayac SET deger = MAX(0, deger - ?) WHERE ad = 'toplam_bayt'").bind(toplam),
  ]);
}

export async function is_temizle(env, en_cok, Y) {
  const liste = await env.DB.prepare(
    "SELECT * FROM is_kaydi WHERE biter < ? LIMIT ?"
  ).bind(Y.simdi(), en_cok).all();
  let silinen = 0;
  for (const k of liste.results || []) {
    await is_sil(env, k);
    silinen++;
  }
  return silinen;
}

// ---------------------------------------------------------------------------
// Uclar
// ---------------------------------------------------------------------------

/** POST /v1/is — is ac. Istemci iki yetki belirtecinin OZETINI gonderir. */
async function is_ac(request, env, Y) {
  let g;
  try {
    g = await request.json();
  } catch {
    return Y.hata("Istek govdesi JSON degil.");
  }
  const yaz = String(g.yaz_tok || "").toLowerCase();
  const isci = String(g.isci_tok || "").toLowerCase();
  if (!TOK.test(yaz) || !TOK.test(isci)) {
    return Y.hata("Yetki belirtecleri 64 haneli onaltilik (hex) olmali.");
  }
  if (yaz === isci) {
    // Ayni belirtec iki rolu birlestirir: isci sayfanin yetkisini kazanirdi.
    return Y.hata("Iki yetki belirteci birbirinden farkli olmali.");
  }

  await Y.suresi_dolanlari_sil(env);

  const aktif = await env.DB.prepare("SELECT COUNT(*) AS n FROM is_kaydi").first();
  if (Number(aktif.n) >= AKTIF_IS_TAVANI) {
    return Y.hata(
      "Sunucuda su anda cok sayida is var. Biraz sonra yeniden dene; " +
      "isler 7 gun sonra kendiliginden silinir.", 507);
  }
  const toplam = await Y.toplam_oku(env);
  if (toplam >= Y.TOPLAM_TAVAN) {
    return Y.hata(
      "Sunucudaki gecici saklama alani su anda dolu. Daha sonra yeniden dene.", 507,
      { toplam_bayt: toplam, tavan_bayt: Y.TOPLAM_TAVAN });
  }

  const kod = Y.rastgele(Y.KOD_HANE);
  const t = Y.simdi();
  const biter = t + Y.SAKLAMA_GUN * 86400;
  try {
    await env.DB.prepare(
      `INSERT INTO is_kaydi (kod, yaz_ozeti, isci_ozeti, durum, olusturma, biter)
       VALUES (?, ?, ?, 'bekliyor', ?, ?)`
    ).bind(kod, await Y.ozetle(yaz), await Y.ozetle(isci), t, biter).run();
  } catch (e) {
    // Uzerine yazmak BASKASININ isini yok ederdi; hata vermek dogru.
    return Y.hata("Is acilamadi, lutfen yeniden dene.", 500);
  }
  return Y.cevap({
    kod,
    gosterilen_kod: `${kod.slice(0, 4)}-${kod.slice(4, 8)}-${kod.slice(8)}`,
    biter,
    saklama_gun: Y.SAKLAMA_GUN,
    sifreli: true,
    tavanlar: {
      girdi: GIRDI_TAVANI, ozet: OZET_TAVANI, sonuc: SONUC_TAVANI,
      ara: ARA_TAVANI, toplam: IS_TOPLAM_TAVANI,
    },
  }, 201);
}

/** GET /v1/is/<kod> — kunye. Yetki istemez: icerik SIFRELI, kod gizli. */
async function is_kunye(env, kod, Y) {
  const k = await kayit_getir(env, kod);
  if (!k) return Y.hata("Bu is kodu bulunamadi.", 404);
  if (!canli_mi(k, Y)) return Y.hata("Bu isin suresi dolmus.", 410);
  return Y.cevap({
    durum: k.durum,
    ilerleme: k.ilerleme,            // sifreli, base64; null olabilir
    son_yoklama: k.son_yoklama,
    simdi: Y.simdi(),                // istemci kendi saatine guvenmesin
    girdi_boyut: Number(k.girdi_boyut),
    ozet_boyut: Number(k.ozet_boyut),
    sonuc_boyut: Number(k.sonuc_boyut),
    ara_boyut: Number(k.ara_boyut || 0),   // devam paketi (A57/5)
    biter: k.biter,
    sifreli: true,
  });
}

/**
 * PUT /v1/is/<kod>/<girdi|ozet|sonuc>
 *
 * GOVDE BELLEGE OKUNMAZ -- ONEMLI.
 * Worker'in bellek siniri 128 MB. Eskiden govde once `request.arrayBuffer()`
 * ile bellege aliniyor, sonra R2'ye veriliyordu; 90 MB'lik bir sonuc bu
 * yolda iki kez bellekte durur ve Worker "exceeded memory limit" ile
 * duserdi. Yani 90 MB'lik tavan kagit uzerinde vardi, pratikte
 * KULLANILAMAZDI. Simdi:
 *   1. Boyut ONCE `content-length` basligindan denetleniyor: tavani asan
 *      istek, tek bayt bile okunmadan, R2'ye hic dokunulmadan reddedilir.
 *   2. Govde R2'ye AKITILIYOR (`request.body`); bellekte birikmiyor.
 *
 * NEDEN content-length ZORUNLU: R2'ye akitmak icin uzunlugun BILINMESI
 * gerekir, ve tavani govdeyi okumadan denetlemenin baska yolu yoktur.
 * Gercek bir HTTP istemcisi (tarayicinin fetch'i, Python requests) bu
 * basligi her zaman gonderir. Istemci eksik bildirip fazla gonderemez:
 * calisma ortami govdeyi bildirilen uzunlukta keser, yani SAYILAN bayt ile
 * SAKLANAN bayt ayni olur -- tavan atlatilamaz.
 *
 * KALAN ACIK (bilerek, kucuk): istemci FAZLA bildirip AZ gonderirse D1'deki
 * boyut gercekten saklanandan buyuk kalir; yani sayac biraz fazla sayar ve
 * kullanici kendi kotasindan fazla yemis gorunur. Tavan yine asilamaz
 * (fazla sayilan taraf guvenli taraftir) ve bozuk parca sessizce
 * gecmez: sayfa indirdiginde AES-GCM etiketi tutmaz ve cozme ACIK bir
 * hatayla duser. Bunun icin fazladan bir dogrulama yazilmadi; gercek R2'ye
 * karsi olculmeden yazilacak kod tahmin olurdu.
 */
async function blob_yaz(request, env, kod, ad, Y) {
  const [yazan, , tavan, sutun] = BLOB[ad];
  const k = await kayit_getir(env, kod);
  if (!k) return Y.hata("Bu is kodu bulunamadi.", 404);
  if (!canli_mi(k, Y)) return Y.hata("Bu isin suresi dolmus.", 410);
  if (!(await yetkili_mi(request, k, yazan, Y))) return Y.hata("Yetki belirteci gecersiz.", 403);
  if (k.durum === "iptal") return Y.hata("Bu is iptal edilmis.", 409);
  if (ad === "girdi" && k.durum !== "bekliyor") {
    return Y.hata("Is baslamis; girdi artik degistirilemez.", 409);
  }

  const basligi = request.headers.get("content-length");
  const boyut = basligi === null ? NaN : Number(basligi);
  if (!Number.isInteger(boyut) || boyut < 0) {
    return Y.hata(
      "Govde uzunlugu (content-length) bildirilmemis; akitarak yazmak icin "
      + "uzunluk gerekiyor.", 411);
  }
  if (boyut > tavan) {
    return Y.hata(`En fazla ${(tavan / 1e6).toFixed(0)} MB kabul ediliyor.`, 413);
  }
  // 1 (surum) + 12 (IV) + 16 (GCM etiketi) = en az 29 bayt. Daha kisasi
  // sifreli bir sey olamaz.
  if (boyut < 29) return Y.hata("Govde sifreli bicimde degil (cok kisa).");
  if (!request.body) return Y.hata("Istek govdesi bos.");

  const diger = toplam_boyut(k, sutun);
  if (diger + boyut > IS_TOPLAM_TAVANI) {
    return Y.hata(
      `Bir is icin toplam ust sinir ${(IS_TOPLAM_TAVANI / 1e6).toFixed(0)} MB.`, 413);
  }
  const delta = boyut - Number(k[sutun]);
  if (delta > 0) {
    const toplam = await Y.toplam_oku(env);
    if (toplam + delta > Y.TOPLAM_TAVAN) {
      return Y.hata("Sunucudaki gecici saklama alani su anda dolu.", 507);
    }
  }

  // R2 once, D1 sonra: R2 yazimi basarisiz olursa kayit yalan soylemez.
  await env.PAKET.put(anahtar_r2(kod, ad), request.body);
  await env.DB.batch([
    env.DB.prepare(`UPDATE is_kaydi SET ${sutun} = ? WHERE kod = ?`).bind(boyut, kod),
    env.DB.prepare("UPDATE sayac SET deger = MAX(0, deger + ?) WHERE ad = 'toplam_bayt'").bind(delta),
  ]);
  return Y.cevap({ kod, ad, boyut });
}

/** GET /v1/is/<kod>/<girdi|ozet|sonuc> */
async function blob_oku(request, env, kod, ad, Y) {
  const [, okuyan, , sutun] = BLOB[ad];
  const k = await kayit_getir(env, kod);
  if (!k) return Y.hata("Bu is kodu bulunamadi.", 404);
  if (!canli_mi(k, Y)) return Y.hata("Bu isin suresi dolmus.", 410);
  if (!(await yetkili_mi(request, k, okuyan, Y))) return Y.hata("Yetki belirteci gecersiz.", 403);
  if (!Number(k[sutun])) return Y.hata(`'${ad}' henuz yuklenmemis.`, 404);
  const nesne = await env.PAKET.get(anahtar_r2(kod, ad));
  if (!nesne) return Y.hata(`'${ad}' sunucuda bulunamadi.`, 404);
  return new Response(nesne.body, {
    status: 200,
    headers: {
      "content-type": "application/octet-stream",
      "cache-control": "no-store",
      "content-length": String(Number(k[sutun])),
    },
  });
}

/** POST /v1/is/<kod>/yoklama — isci "buradayim" der, isin durumunu ogrenir. */
async function yoklama(request, env, kod, Y) {
  const k = await kayit_getir(env, kod);
  if (!k) return Y.hata("Bu is kodu bulunamadi.", 404);
  if (!canli_mi(k, Y)) return Y.hata("Bu isin suresi dolmus.", 410);
  if (!(await yetkili_mi(request, k, "isci_ozeti", Y))) return Y.hata("Yetki belirteci gecersiz.", 403);
  const t = Y.simdi();
  const gecen = k.son_yoklama == null ? null : t - Number(k.son_yoklama);
  if (gecen !== null && gecen >= 0 && gecen < YOKLAMA_EN_AZ_SN) {
    return Y.hata(
      `Cok sik yokluyorsun. En az ${YOKLAMA_EN_AZ_SN} saniye arayla yokla.`, 429,
      { yeniden_dene_sn: YOKLAMA_EN_AZ_SN - gecen, en_az_bekle_sn: YOKLAMA_EN_AZ_SN });
  }
  await env.DB.prepare("UPDATE is_kaydi SET son_yoklama = ? WHERE kod = ?")
    .bind(t, kod).run();
  return Y.cevap({
    durum: k.durum,
    girdi_var: Number(k.girdi_boyut) > 0,
    biter: k.biter,
    // Araligi SUNUCU soyluyor: isciye sabit yazilsaydi, sunucu sikisinca
    // isciyi yavaslatmanin yolu olmazdi (isci kullanicinin Colab'inda, biz
    // guncelleyemeyiz).
    en_az_bekle_sn: YOKLAMA_EN_AZ_SN,
    onerilen_bekle_sn: YOKLAMA_ONERILEN_SN,
  });
}

/** PUT /v1/is/<kod>/ilerleme — body: {durum?, ilerleme?} */
async function ilerleme_yaz(request, env, kod, Y) {
  const k = await kayit_getir(env, kod);
  if (!k) return Y.hata("Bu is kodu bulunamadi.", 404);
  if (!canli_mi(k, Y)) return Y.hata("Bu isin suresi dolmus.", 410);
  if (!(await yetkili_mi(request, k, "isci_ozeti", Y))) return Y.hata("Yetki belirteci gecersiz.", 403);
  let g;
  try {
    g = await request.json();
  } catch {
    return Y.hata("Istek govdesi JSON degil.");
  }
  let durum = k.durum;
  if (g.durum !== undefined) {
    if (!DURUMLAR_ISCI.includes(g.durum)) {
      return Y.hata("Durum 'calisiyor', 'bitti' ya da 'hata' olmali.");
    }
    // Iptal edilmis bir isi isci yeniden canlandiramaz.
    if (k.durum !== "iptal") durum = g.durum;
  }
  let ilerleme = k.ilerleme;
  if (g.ilerleme !== undefined) {
    const s = String(g.ilerleme);
    if (s.length > ILERLEME_TAVANI || !/^[A-Za-z0-9+/=_-]*$/.test(s)) {
      return Y.hata(`Ilerleme en fazla ${ILERLEME_TAVANI} karakterlik sifreli (base64) metin olmali.`);
    }
    ilerleme = s;
  }
  await env.DB.prepare(
    "UPDATE is_kaydi SET durum = ?, ilerleme = ?, son_yoklama = ? WHERE kod = ?"
  ).bind(durum, ilerleme, Y.simdi(), kod).run();
  return Y.cevap({ durum });
}

/** POST /v1/is/<kod>/iptal — sayfa isi iptal eder; isci bir sonraki yoklamada gorur. */
async function iptal(request, env, kod, Y) {
  const k = await kayit_getir(env, kod);
  if (!k) return Y.hata("Bu is kodu bulunamadi.", 404);
  if (!canli_mi(k, Y)) return Y.hata("Bu isin suresi dolmus.", 410);
  if (!(await yetkili_mi(request, k, "yaz_ozeti", Y))) return Y.hata("Yetki belirteci gecersiz.", 403);
  await env.DB.prepare("UPDATE is_kaydi SET durum = 'iptal' WHERE kod = ?").bind(kod).run();
  return Y.cevap({ durum: "iptal" });
}

/** DELETE /v1/is/<kod> — kullanici kendi isini hemen silebilsin. */
async function is_kaldir(request, env, kod, Y) {
  const k = await kayit_getir(env, kod);
  if (!k) return Y.hata("Bu is kodu bulunamadi.", 404);
  if (!(await yetkili_mi(request, k, "yaz_ozeti", Y))) return Y.hata("Yetki belirteci gecersiz.", 403);
  await is_sil(env, k);
  return Y.cevap({ kod, silindi: true });
}

// ---------------------------------------------------------------------------
// Yonlendirme: bu modulun yolu degilse null doner (index.js devam eder).
// ---------------------------------------------------------------------------

export async function is_istek(request, env, yol, metot, Y) {
  if (yol === "/v1/is") {
    if (metot === "POST") return await is_ac(request, env, Y);
    return Y.hata("Bu uc bu yontemi kabul etmiyor.", 405);
  }
  const m = yol.match(/^\/v1\/is\/([^/]+)(?:\/([a-z]+))?$/);
  if (!m) return null;
  const kod = Y.kodu_duzelt(m[1]);
  if (!Y.kod_gecerli_mi(kod)) return Y.hata("Is kodu bicimi gecersiz.", 400);
  const alt = m[2];
  if (!alt) {
    if (metot === "GET") return await is_kunye(env, kod, Y);
    if (metot === "DELETE") return await is_kaldir(request, env, kod, Y);
    return Y.hata("Bu uc bu yontemi kabul etmiyor.", 405);
  }
  if (alt in BLOB) {
    if (metot === "PUT") return await blob_yaz(request, env, kod, alt, Y);
    if (metot === "GET") return await blob_oku(request, env, kod, alt, Y);
    return Y.hata("Bu uc bu yontemi kabul etmiyor.", 405);
  }
  if (alt === "yoklama" && metot === "POST") return await yoklama(request, env, kod, Y);
  if (alt === "ilerleme" && metot === "PUT") return await ilerleme_yaz(request, env, kod, Y);
  if (alt === "iptal" && metot === "POST") return await iptal(request, env, kod, Y);
  return Y.hata("Boyle bir uc yok.", 404);
}
