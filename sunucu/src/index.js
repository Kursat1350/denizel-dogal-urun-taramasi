/**
 * OnkoSilico — devam kodu alicisi (Cloudflare Worker).
 *
 * NE ISE YARIYOR (DUZELTILECEKLER A40/8, A41/1). Colab oturumu kapaninca
 * saatler suren bir taramanin ciktilari siliniyor. Kullanici Drive'a
 * baglanmadiysa elinde hicbir sey kalmiyor. Bu sunucu, `devam_paketi.py`nin
 * urettigi zip'i parca parca alip saklar ve kullaniciya bir DEVAM KODU verir;
 * yeni bir oturumda o kod girilince paket geri inip tarama kaldigi asamadan
 * surer.
 *
 * HESAP YOK. Kullanicinin kimligi devam kodundan ibaret (A41/6). E-posta,
 * IP ve tarayici bilgisi saklanmiyor.
 *
 * ---------------------------------------------------------------------
 * FATURAYI SIFIRDA TUTMA — BU DOSYANIN EN ONEMLI KISMI
 * ---------------------------------------------------------------------
 * Olculen gercek (Cloudflare'in kendi sayfalari, 20 Aralik 2026): Worker ve
 * D1'in ucretsiz planinda sinir asilinca istekler HATA verir, fatura
 * olusmaz. R2 BOYLE DEGIL: R2 aylik kullanima gore FATURALANIR, yani sinir
 * asimi engellenmez. Arat 21 Aralik'ta R2'yi acti ve panelde bir harcama
 * uyarisi/ust siniri BULAMADI.
 *
 * Yani: faturayi durduracak tek fren BU KODDUR. Cloudflare tarafinda
 * guvenecegimiz hicbir ayar yok. Frenler:
 *
 *   1. TOPLAM_TAVAN (8 GiB) — ucretsiz 10 GB'in altinda. Dolunca YENI
 *      oturum acilmaz; suren oturumlar bitebilir (yarim paket ise yaramaz).
 *   2. OTURUM_TAVANI (150 MB) — tek bir kullanici depoyu tek basina
 *      dolduramasin.
 *   3. PARCA_TAVANI (90 MB) — Worker ucretsiz planinda istek govdesi en
 *      fazla 100 MB; 90 MB pay birakiyor.
 *   4. SAKLAMA_GUN (7) — her kayit 7 gun sonra silinir.
 *   5. Bildirilen boyut BAGLAYICI: istemci 10 MB diyip 100 MB yukleyemez.
 *
 * Tavanlar BIRLIKTE calisir ve hepsi sunucu tarafindadir; istemcinin
 * gonderdigi hicbir degere guvenilmez.
 *
 * ---------------------------------------------------------------------
 * SUNUCU OZET DOGRULAMASI YAPMAZ — bilincli
 * ---------------------------------------------------------------------
 * Her parcanin SHA-256'si saklanir ama sunucu hesaplamaz: 90 MB'i Worker'da
 * ozetlemek ucretsiz plandaki 10 ms islemci butcesini kat kat asar. Ozeti
 * INDIREN istemci dogrular (`sunucu_istemci.py`). Bozulma yine yakalanir,
 * yalnizca oteki ucta yakalanir.
 */

import { is_istek, is_temizle, AKTIF_IS_TAVANI } from "./is.js";

const SURUM = 1;

// --- Frenler (yukaridaki aciklamaya bak; degistirirken ORAYI da guncelle) --
const TOPLAM_TAVAN = 8 * 1024 * 1024 * 1024;   // 8 GiB
// ONDALIK MB (1000x1000), ikilik MiB DEGIL. Sebep: GIZLILIK.md kullaniciya
// "tek paket icin ust sinir 150 MB" diyor. 150 MiB yazsaydik gercek sinir
// 157,3 MB olurdu ve metin -- kucuk de olsa -- YANLIS olurdu. Gizlilik
// metnindeki her sayi kodla birebir ayni olmali; tests/test_sunucu.py bunu
// denetliyor ve bu tutarsizligi zaten bir kez yakaladi.
const OTURUM_TAVANI = 150 * 1000 * 1000;       // 150 MB
const PARCA_TAVANI = 90 * 1024 * 1024;         // 90 MB
const SAKLAMA_GUN = 7;
const EN_COK_PARCA = 64;                       // 64 x 90 MB, oturum tavanindan cok uzak

// Devam kodu alfabesi: Crockford base32. I, L, O, U YOK — kullanici kodu
// elle yaziyor ve 1/I, 0/O karisikligi en sik yapilan hata. U yok cunku
// rastgele kod icinde istenmeyen kelimeler olusabiliyor.
const ALFABE = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
const KOD_HANE = 12;        // 32^12 ~= 60 bit; tahmin edilemez
const ANAHTAR_HANE = 32;

// Gizlilik metninin adresi. Sunucunun KENDISI de kosullarini bildiriyor:
// istemci arayuzune bakmadan, yalnizca uca bakan biri de ne olacagini
// gorebilsin. Metnin kendisi depoda (GIZLILIK.md) ve ORASI tek kaynak;
// buradaki sayilar onunla ayni olmak ZORUNDA ve tests/test_sunucu.py bunu
// her kosumda denetliyor.
const GIZLILIK_ADRESI = ("https://github.com/Kursat1350/"
  + "denizel-dogal-urun-taramasi/blob/main/GIZLILIK.md");

const JSON_BASLIK = { "content-type": "application/json; charset=utf-8" };

function cevap(govde, durum = 200) {
  return new Response(JSON.stringify(govde, null, 2), {
    status: durum,
    headers: JSON_BASLIK,
  });
}

function hata(mesaj, durum = 400, ek = {}) {
  // Mesajlar Turkce ve DUZ DILLE: bu metinler dogrudan kullaniciya gosteriliyor.
  return cevap({ hata: mesaj, ...ek }, durum);
}

function rastgele(hane) {
  const b = new Uint8Array(hane);
  crypto.getRandomValues(b);
  let s = "";
  // Modulo yanliligi: 256 % 32 == 0 oldugu icin burada yanlilik YOK.
  for (const x of b) s += ALFABE[x % ALFABE.length];
  return s;
}

async function ozetle(metin) {
  const veri = new TextEncoder().encode(metin);
  const ham = await crypto.subtle.digest("SHA-256", veri);
  return [...new Uint8Array(ham)].map((x) => x.toString(16).padStart(2, "0")).join("");
}

/** Sabit sureli karsilastirma: yazma anahtarini harf harf sizdirmamak icin. */
function esit_mi(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let fark = 0;
  for (let i = 0; i < a.length; i++) fark |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return fark === 0;
}

function simdi() {
  return Math.floor(Date.now() / 1000);
}

/** Kullanicinin yazdigi kodu normalle: tire ve bosluk at, buyut, ve
 *  Crockford'un esleme kuralini uygula (I/L -> 1, O -> 0).
 *
 *  NEDEN ESLEME: alfabede I, L, O yok -- yani uretilen hicbir kodda
 *  gecmezler. Kullanici "1" yerine "l", "0" yerine "O" yazdiginda eskiden
 *  "kod bicimi gecersiz" diyorduk; oysa ne demek istedigi belliydi. U
 *  BILEREK eslenmiyor: o, rastgele kodda istenmeyen kelime olusmasin diye
 *  alfabeden cikarilmisti, bir rakamin ikizi degil. */
function kodu_duzelt(ham) {
  return String(ham || "").toUpperCase().replace(/[^0-9A-Z]/g, "")
    .replace(/[IL]/g, "1").replace(/O/g, "0");
}

function kod_gecerli_mi(kod) {
  if (kod.length !== KOD_HANE) return false;
  for (const h of kod) if (!ALFABE.includes(h)) return false;
  return true;
}

// ---------------------------------------------------------------------------
// Sayac
// ---------------------------------------------------------------------------

async function toplam_oku(env) {
  const r = await env.DB.prepare("SELECT deger FROM sayac WHERE ad = 'toplam_bayt'").first();
  return r ? Number(r.deger) : 0;
}

// ---------------------------------------------------------------------------
// Suresi dolanlari silme
//
// Cron'a TEK BASINA guvenilmiyor: ucretsiz planda gercekten kostugu bu
// projede olculmedi. Bu yuzden her istekte de bir tur atiliyor. Tur KUCUK
// tutuluyor (en fazla 5 oturum) cunku Worker'in islemci butcesi 10 ms.
// ---------------------------------------------------------------------------

async function suresi_dolanlari_sil(env, en_cok = 5) {
  const t = simdi();
  const liste = await env.DB.prepare(
    "SELECT kod, yuklenen FROM oturum WHERE biter < ? LIMIT ?"
  ).bind(t, en_cok).all();
  let silinen = 0;
  for (const o of liste.results || []) {
    await oturum_sil(env, o.kod, Number(o.yuklenen));
    silinen++;
  }
  // Is kuyrugu kayitlari da ayni sayaci ve ayni kovayi paylasiyor; onlar da
  // ayni turda temizlenir (is.js, A43).
  silinen += await is_temizle(env, en_cok, YARDIMCI);
  return silinen;
}

/**
 * Bir oturumu tumden siler: once R2 nesneleri, sonra D1 kayitlari.
 *
 * SIRA ONEMLI. Once D1'i silseydik ve R2 silme yarida kalsaydi, dosyalar
 * R2'de SAHIPSIZ kalirdi: hicbir kayit onlari gostermedigi icin bir daha
 * silinemez, ama FATURALANMAYA devam ederlerdi. Once R2: yarida kalirsa
 * kayit durur ve sonraki tur ayni oturumu yeniden dener.
 */
async function oturum_sil(env, kod, yuklenen) {
  const parcalar = await env.DB.prepare(
    "SELECT sira FROM parca WHERE kod = ?"
  ).bind(kod).all();
  for (const p of parcalar.results || []) {
    await env.PAKET.delete(`${kod}/${p.sira}`);
  }
  await env.DB.batch([
    env.DB.prepare("DELETE FROM parca WHERE kod = ?").bind(kod),
    env.DB.prepare("DELETE FROM oturum WHERE kod = ?").bind(kod),
    // Sayac asla eksiye dusmesin: max(0, ...).
    env.DB.prepare(
      "UPDATE sayac SET deger = MAX(0, deger - ?) WHERE ad = 'toplam_bayt'"
    ).bind(Number(yuklenen) || 0),
  ]);
}

// ---------------------------------------------------------------------------
// Uclar
// ---------------------------------------------------------------------------

/** POST /v1/oturum — yeni oturum ac, devam kodu uret. */
async function oturum_ac(request, env) {
  let g;
  try {
    g = await request.json();
  } catch {
    return hata("Istek govdesi JSON degil.");
  }

  const hedef = String(g.hedef || "").toLowerCase();
  const kapsam = String(g.kapsam || "");
  const bildirilen = Number(g.bildirilen);
  const parca_sayisi = Number(g.parca_sayisi);

  if (!/^[a-z0-9_-]{1,32}$/.test(hedef)) {
    return hata("Hedef adi gecersiz.");
  }
  if (!["ara", "sonuc", "devam"].includes(kapsam)) {
    return hata("Kapsam 'ara', 'sonuc' ya da 'devam' olmali.");
  }
  if (!Number.isInteger(bildirilen) || bildirilen <= 0) {
    return hata("Paket boyutu bildirilmedi.");
  }
  if (!Number.isInteger(parca_sayisi) || parca_sayisi < 1 || parca_sayisi > EN_COK_PARCA) {
    return hata(`Parca sayisi 1 ile ${EN_COK_PARCA} arasinda olmali.`);
  }
  if (bildirilen > OTURUM_TAVANI) {
    return hata(
      `Paket ${(bildirilen / 1e6).toFixed(1)} MB; tek oturum icin ust sinir ` +
      `${(OTURUM_TAVANI / 1e6).toFixed(0)} MB. Daha kucuk bir kapsam sec ` +
      `("ara" ya da "sonuc") ya da paketi kendi bilgisayarina indir.`,
      413
    );
  }

  await suresi_dolanlari_sil(env);

  // Tavan denetimi: BILDIRILEN boyut da hesaba katiliyor, yani yer
  // ayrilmadan once bakiliyor. Yoksa 20 kullanici ayni anda baslayip
  // tavani birlikte asabilirdi.
  const toplam = await toplam_oku(env);
  if (toplam + bildirilen > TOPLAM_TAVAN) {
    return hata(
      "Sunucudaki gecici saklama alani su anda dolu. Sonuclarini kendi " +
      "bilgisayarina indirebilirsin (arayuzdeki 'Sonuclari indir' dugmesi); " +
      "kayitlar 7 gun sonra silindigi icin daha sonra yeniden deneyebilirsin.",
      507,
      { toplam_bayt: toplam, tavan_bayt: TOPLAM_TAVAN }
    );
  }

  const kod = rastgele(KOD_HANE);
  const yazma_anahtari = rastgele(ANAHTAR_HANE);
  const t = simdi();

  try {
    await env.DB.prepare(
      `INSERT INTO oturum (kod, yazma_ozeti, hedef, kapsam, parca_sayisi,
                           bildirilen, yuklenen, tamam, olusturma, biter)
       VALUES (?, ?, ?, ?, ?, ?, 0, 0, ?, ?)`
    ).bind(
      kod, await ozetle(yazma_anahtari), hedef, kapsam, parca_sayisi,
      bildirilen, t, t + SAKLAMA_GUN * 86400
    ).run();
  } catch (e) {
    // Kod cakismasi 60 bitte pratikte imkansiz, ama sessizce uzerine
    // yazmaktansa hata vermek dogru: uzerine yazmak BASKASININ paketini
    // yok ederdi.
    return hata("Oturum acilamadi, lutfen yeniden dene.", 500);
  }

  return cevap({
    surum: SURUM,
    kod,
    gosterilen_kod: `${kod.slice(0, 4)}-${kod.slice(4, 8)}-${kod.slice(8)}`,
    yazma_anahtari,
    parca_tavani: PARCA_TAVANI,
    biter: t + SAKLAMA_GUN * 86400,
    saklama_gun: SAKLAMA_GUN,
    not: "Devam kodunu sakla. Hesap yok; kodu kaybedersen paketi kimse geri getiremez.",
  }, 201);
}

async function oturum_getir(env, kod) {
  return env.DB.prepare("SELECT * FROM oturum WHERE kod = ?").bind(kod).first();
}

/** Yazma yetkisi denetimi — her degistiren ucun basinda. */
async function yazma_yetkisi(request, oturum) {
  const anahtar = request.headers.get("x-onko-anahtar") || "";
  return esit_mi(await ozetle(anahtar), oturum.yazma_ozeti);
}

/** PUT /v1/oturum/<kod>/parca/<n> */
async function parca_yaz(request, env, kod, sira) {
  const o = await oturum_getir(env, kod);
  if (!o) return hata("Bu devam kodu bulunamadi.", 404);
  if (o.biter < simdi()) return hata("Bu devam kodunun suresi dolmus.", 410);
  if (!(await yazma_yetkisi(request, o))) {
    return hata("Yazma anahtari gecersiz.", 403);
  }
  if (!Number.isInteger(sira) || sira < 0 || sira >= o.parca_sayisi) {
    return hata(`Parca sirasi 0 ile ${o.parca_sayisi - 1} arasinda olmali.`);
  }
  if (o.tamam) return hata("Bu oturum tamamlanmis; yeni parca kabul edilmiyor.", 409);

  const ozet = (request.headers.get("x-onko-ozet") || "").toLowerCase();
  if (!/^[0-9a-f]{64}$/.test(ozet)) {
    // Ozetsiz kabul etmiyoruz: indiren taraf bozulmayi ancak bununla
    // yakalayabiliyor (sunucu ozetlemiyor, yukaridaki aciklamaya bak).
    return hata("Parca ozeti (x-onko-ozet) eksik ya da SHA-256 biciminde degil.");
  }

  // A55 / bellek: govde eskiden HER ZAMAN `request.arrayBuffer()` ile
  // bellege okunuyordu. PARCA_TAVANI 90 MiB, Worker'in bellek siniri
  // 128 MB; tavana yakin bir parca hem govde hem R2 kopyasi olarak bellekte
  // durur ve Worker "exceeded memory limit" ile duser. Ayni kusur `is.js`in
  // blob uclarinda da vardi, orada duzeltilmisti.
  //
  // OLCULDU (24 Aralik 2026): kendi istemcimiz 8 MiB'lik parcalar gonderiyor
  // (`src/sunucu_istemci.py` -> PARCA_BOYUTU), yani bu uc PRATIKTE
  // tetiklenmiyor. Bu yuzden `is.js`ten farkli olarak content-length ZORUNLU
  // KILINMADI: bu uc CANLI ve her kullanicida acik; basligi gondermeyen bir
  // istemciyi bugun reddetmek, olmayan bir sorunu cozmek ugruna calisan bir
  // yolu kirardi. Baslik VARSA (urllib dahil her sagduyulu istemci gonderir)
  // govde R2'ye AKITILIYOR, bellekte birikmiyor; yoksa eski yol aynen kaliyor.
  //
  // Akitmak guvenli, cunku govde burada BASKA hicbir sey icin kullanilmiyor:
  // `x-onko-ozet` istemciden geliyor, sunucu govdeyi ozetlemiyor.
  const _cl = Number(request.headers.get("content-length"));
  const akitiliyor = Number.isInteger(_cl) && _cl > 0 && Boolean(request.body);
  const govde = akitiliyor ? null : await request.arrayBuffer();
  const boyut = akitiliyor ? _cl : govde.byteLength;
  if (boyut === 0) return hata("Parca bos.");
  if (boyut > PARCA_TAVANI) {
    return hata(`Parca ${(boyut / 1e6).toFixed(1)} MB; ust sinir ` +
                `${(PARCA_TAVANI / 1e6).toFixed(0)} MB.`, 413);
  }

  // Ayni parca yeniden gonderilirse (ag kesintisi) eskisinin boyutu
  // sayactan DUSULUR, yoksa sayac her denemede sisip tavani erken doldururdu.
  const eski = await env.DB.prepare(
    "SELECT boyut FROM parca WHERE kod = ? AND sira = ?"
  ).bind(kod, sira).first();
  const eski_boyut = eski ? Number(eski.boyut) : 0;

  const yeni_yuklenen = Number(o.yuklenen) - eski_boyut + boyut;
  if (yeni_yuklenen > Number(o.bildirilen)) {
    // Bildirilen boyut BAGLAYICI: 10 MB deyip 100 MB yukleyen bir istemci
    // tavan denetimini atlatirdi.
    return hata(
      `Bildirilen paket boyutu ${o.bildirilen} bayt, bu parcayla birlikte ` +
      `${yeni_yuklenen} bayta cikiyor. Yukleme reddedildi.`, 409);
  }

  const toplam = await toplam_oku(env);
  if (toplam - eski_boyut + boyut > TOPLAM_TAVAN) {
    return hata("Sunucudaki gecici saklama alani doldu; yukleme durduruldu.", 507);
  }

  await env.PAKET.put(`${kod}/${sira}`, akitiliyor ? request.body : govde);

  // R2 yazildiktan SONRA kayit: ters sirada, R2 yazmasi basarisiz olursa
  // D1 var olmayan bir parcayi var gosterirdi ve indirme sessizce bozuk
  // paket verirdi.
  await env.DB.batch([
    env.DB.prepare(
      "INSERT OR REPLACE INTO parca (kod, sira, boyut, ozet) VALUES (?, ?, ?, ?)"
    ).bind(kod, sira, boyut, ozet),
    env.DB.prepare("UPDATE oturum SET yuklenen = ? WHERE kod = ?")
      .bind(yeni_yuklenen, kod),
    env.DB.prepare(
      "UPDATE sayac SET deger = MAX(0, deger - ?) + ? WHERE ad = 'toplam_bayt'"
    ).bind(eski_boyut, boyut),
  ]);

  return cevap({ kod, sira, boyut, yuklenen: yeni_yuklenen });
}

/** POST /v1/oturum/<kod>/tamam */
async function oturum_tamamla(request, env, kod) {
  const o = await oturum_getir(env, kod);
  if (!o) return hata("Bu devam kodu bulunamadi.", 404);
  if (!(await yazma_yetkisi(request, o))) {
    return hata("Yazma anahtari gecersiz.", 403);
  }
  const sayi = await env.DB.prepare(
    "SELECT COUNT(*) AS n FROM parca WHERE kod = ?"
  ).bind(kod).first();
  if (Number(sayi.n) !== Number(o.parca_sayisi)) {
    // Eksik parcayla "tamam" demek, indiren tarafa BOZUK bir zip vermek
    // demek. Yarim paket hic paket olmamasindan kotudur: kullanici onu
    // acmaya calisip zaman kaybeder.
    return hata(
      `Paket tamamlanmadi: ${o.parca_sayisi} parca bekleniyor, ` +
      `${sayi.n} tanesi yuklenmis.`, 409);
  }
  await env.DB.prepare("UPDATE oturum SET tamam = 1 WHERE kod = ?").bind(kod).run();
  return cevap({ kod, tamam: true, biter: o.biter });
}

/** GET /v1/oturum/<kod> — kunye (paket icerigi degil). */
async function oturum_kunye(env, kod) {
  const o = await oturum_getir(env, kod);
  if (!o) return hata("Bu devam kodu bulunamadi.", 404);
  if (o.biter < simdi()) return hata("Bu devam kodunun suresi dolmus.", 410);
  const parcalar = await env.DB.prepare(
    "SELECT sira, boyut, ozet FROM parca WHERE kod = ? ORDER BY sira"
  ).bind(kod).all();
  return cevap({
    surum: SURUM,
    kod,
    hedef: o.hedef,
    kapsam: o.kapsam,
    tamam: !!o.tamam,
    parca_sayisi: o.parca_sayisi,
    bildirilen: o.bildirilen,
    yuklenen: o.yuklenen,
    olusturma: o.olusturma,
    biter: o.biter,
    parcalar: parcalar.results || [],
  });
}

/** GET /v1/oturum/<kod>/parca/<n> — parcayi indir. */
async function parca_oku(env, kod, sira) {
  const o = await oturum_getir(env, kod);
  if (!o) return hata("Bu devam kodu bulunamadi.", 404);
  if (o.biter < simdi()) return hata("Bu devam kodunun suresi dolmus.", 410);
  const nesne = await env.PAKET.get(`${kod}/${sira}`);
  if (!nesne) return hata("Parca bulunamadi.", 404);
  return new Response(nesne.body, {
    headers: { "content-type": "application/octet-stream" },
  });
}

/** DELETE /v1/oturum/<kod> — kullanici kendi paketini silebilsin. */
async function oturum_kaldir(request, env, kod) {
  const o = await oturum_getir(env, kod);
  if (!o) return hata("Bu devam kodu bulunamadi.", 404);
  if (!(await yazma_yetkisi(request, o))) {
    return hata("Yazma anahtari gecersiz.", 403);
  }
  await oturum_sil(env, kod, Number(o.yuklenen));
  return cevap({ kod, silindi: true });
}

/** GET /v1/durum — doluluk. Kod ya da anahtar gerektirmez, sir icermez. */
async function durum(env) {
  const toplam = await toplam_oku(env);
  const sayi = await env.DB.prepare("SELECT COUNT(*) AS n FROM oturum").first();
  const is_sayisi = await env.DB.prepare("SELECT COUNT(*) AS n FROM is_kaydi").first();
  return cevap({
    surum: SURUM,
    toplam_bayt: toplam,
    tavan_bayt: TOPLAM_TAVAN,
    doluluk_yuzde: Math.round((toplam / TOPLAM_TAVAN) * 100),
    oturum_sayisi: Number(sayi.n),
    oturum_tavani: OTURUM_TAVANI,
    parca_tavani: PARCA_TAVANI,
    saklama_gun: SAKLAMA_GUN,
    yeni_oturum_kabul: toplam < TOPLAM_TAVAN,
    is_kuyrugu: {
      sifreli: true,
      // Sayi is.js'ten GELIYOR, burada elle YAZILMIYOR: iki yerde ayri
      // yazilsaydi biri degisir, oteki eski sayiyi soylemeye devam ederdi.
      aktif_is_tavani: AKTIF_IS_TAVANI,
      aktif_is_sayisi: Number(is_sayisi.n),
      not: ("Is kuyrugundaki (/v1/is) icerik tarayicida AES-256-GCM ile "
            + "sifrelenir; sifre anahtari bu sunucuya gelmez ve sunucuyu "
            + "isleten kisi iceriklerini OKUYAMAZ. Eski /v1/oturum "
            + "paketleri bunun disindadir ve sifresizdir."),
    },
    gizlilik: {
      adres: GIZLILIK_ADRESI,
      hesap: "yok",
      saklanan: "yuklenen paket (molekuller + sonuclar) ve kucuk dizin kaydi",
      saklanmayan: "e-posta, isim, IP adresi, tarayici bilgisi, cerez",
      saklama_gun: SAKLAMA_GUN,
      sifreli: false,
      not: ("Paketler sifrelenmis degildir; sunucuyu isleten kisi teknik "
            + "olarak iceriklerine erisebilir. Hasta verisi ya da patent "
            + "oncesi gizli yapilarla kullanilmamalidir."),
    },
  });
}

// ---------------------------------------------------------------------------
// CORS (A43). Tarayicidaki site (onkosilico.me) bu sunucuyu CAGIRABILSIN diye.
// Eskiden gerekmiyordu: yalnizca Python istemcisi konusuyordu, o CORS
// kullanmaz. IZIN LISTESI KISA: yalnizca sitenin kendi adresi ve yerel
// gelistirme. Her yere ("*") acik olsaydi baska siteler de bu sunucuyu
// kullanicinin tarayicisindan cagirabilirdi.
// ---------------------------------------------------------------------------

const IZINLI_KOKENLER = ["https://onkosilico.me", "https://www.onkosilico.me"];

function kaynak_izinli_mi(k) {
  if (!k) return false;
  if (IZINLI_KOKENLER.includes(k)) return true;
  return /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(k);
}

function cors_ekle(request, yanit) {
  const k = request.headers.get("origin");
  if (!kaynak_izinli_mi(k)) return yanit;
  const b = new Headers(yanit.headers);
  b.set("access-control-allow-origin", k);
  b.set("vary", "Origin");
  b.set("access-control-allow-methods", "GET, PUT, POST, DELETE, OPTIONS");
  b.set("access-control-allow-headers", "content-type, x-onko-anahtar, x-onko-ozet");
  b.set("access-control-max-age", "86400");
  return new Response(yanit.body, { status: yanit.status, headers: b });
}

// is.js'in kullandigi ortak parcalar. Bilerek tek nesne: is.js index.js'i
// geri import etmesin (dongusel bagimlilik), ve is.js bu dosyadaki
// frenlere (toplam tavan, saklama suresi) AYNI degerlerle baglansin.
const YARDIMCI = {
  cevap, hata, rastgele, ozetle, esit_mi, simdi, kodu_duzelt, kod_gecerli_mi,
  toplam_oku, suresi_dolanlari_sil, TOPLAM_TAVAN, SAKLAMA_GUN, KOD_HANE,
};

// ---------------------------------------------------------------------------
// Yonlendirme
// ---------------------------------------------------------------------------

async function ana_istek(request, env) {
    const url = new URL(request.url);
    const y = url.pathname.replace(/\/+$/, "");
    const m = request.method;

    try {
      if (y === "/v1/durum" && m === "GET") return await durum(env);
      if (y === "/v1/oturum" && m === "POST") return await oturum_ac(request, env);

      const tekil = y.match(/^\/v1\/oturum\/([^/]+)$/);
      if (tekil) {
        const kod = kodu_duzelt(tekil[1]);
        if (!kod_gecerli_mi(kod)) return hata("Devam kodu bicimi gecersiz.", 400);
        if (m === "GET") return await oturum_kunye(env, kod);
        if (m === "DELETE") return await oturum_kaldir(request, env, kod);
        return hata("Bu uc bu yontemi kabul etmiyor.", 405);
      }

      const bitti = y.match(/^\/v1\/oturum\/([^/]+)\/tamam$/);
      if (bitti && m === "POST") {
        const kod = kodu_duzelt(bitti[1]);
        if (!kod_gecerli_mi(kod)) return hata("Devam kodu bicimi gecersiz.", 400);
        return await oturum_tamamla(request, env, kod);
      }

      const pr = y.match(/^\/v1\/oturum\/([^/]+)\/parca\/(\d+)$/);
      if (pr) {
        const kod = kodu_duzelt(pr[1]);
        if (!kod_gecerli_mi(kod)) return hata("Devam kodu bicimi gecersiz.", 400);
        const sira = Number(pr[2]);
        if (m === "PUT") return await parca_yaz(request, env, kod, sira);
        if (m === "GET") return await parca_oku(env, kod, sira);
        return hata("Bu uc bu yontemi kabul etmiyor.", 405);
      }

      const is_cevap = await is_istek(request, env, y, m, YARDIMCI);
      if (is_cevap) return is_cevap;

      return hata("Boyle bir uc yok.", 404);
    } catch (e) {
      // Ic hata mesaji KULLANICIYA gosterilmiyor (veritabani yapisini
      // sizdirabilir), ama gunluge yaziliyor.
      console.error("sunucu hatasi:", e && e.stack ? e.stack : e);
      return hata("Sunucuda beklenmeyen bir hata oldu.", 500);
    }
}

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") {
      return cors_ekle(request, new Response(null, { status: 204 }));
    }
    return cors_ekle(request, await ana_istek(request, env));
  },

  /** Gunluk temizlik. Her istekteki kucuk tura EK olarak calisir. */
  async scheduled(event, env, ctx) {
    ctx.waitUntil((async () => {
      let toplam = 0;
      // Tur tur siliyoruz; cron'da islemci butcesi daha genis ama yine de
      // sinirli, bu yuzden ust sinir var.
      for (let i = 0; i < 20; i++) {
        const n = await suresi_dolanlari_sil(env, 25);
        toplam += n;
        if (n === 0) break;
      }
      console.log(`temizlik: ${toplam} kayit silindi (oturum + is kuyrugu)`);
    })());
  },
};
