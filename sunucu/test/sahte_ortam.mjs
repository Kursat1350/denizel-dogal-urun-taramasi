// Sahte Cloudflare ortami: D1 yerine Node'un dahili SQLite'i, R2 yerine bir Map.
//
// NEDEN AYRI DOSYA: iki yerden kullaniliyor -- `is_kuyrugu.test.mjs` (denetimler)
// ve `yerel_sunucu.mjs` (gercek HTTP sunucusu olarak Worker'i ayaga kaldirir).
// Iki ayri kopya olsaydi biri duzeltilip oteki eskide kalirdi.
//
// NE OLCULUYOR: Worker'in yazdigi SQL GERCEKTEN calisiyor.
// NE OLCULMUYOR: gercek D1/R2 davranisi, ucretsiz plan islemci butcesi,
// gercek ag gecikmesi, R2'nin akis uzunlugu denetimi. Bunlar ancak
// dagitimdan sonra olculur.
import { DatabaseSync } from "node:sqlite";
import { readFileSync, readdirSync } from "node:fs";
import path from "node:path";

export function ortam(KOK) {
  const db = new DatabaseSync(":memory:");
  // Semalar KLASORDEN okunuyor, elle yazilmis bir listeden degil. Liste
  // elle duruyordu ve 003 eklenince guncellenmesi unutulabilirdi: o zaman
  // testler eksik bir semaya karsi kosar ve "gecti" derdi (A48'in dersi).
  const dizin = path.join(KOK, "sunucu/semalar");
  const semalar = readdirSync(dizin).filter((f) => f.endsWith(".sql")).sort();
  if (!semalar.length) throw new Error("sunucu/semalar bos: sema bulunamadi.");
  for (const s of semalar) {
    db.exec(readFileSync(path.join(dizin, s), "utf-8"));
  }
  const hazirla = (sql) => ({
    sql, args: [],
    bind(...a) { this.args = a; return this; },
    async first() { return db.prepare(sql).get(...this.args) ?? null; },
    async all() { return { results: db.prepare(sql).all(...this.args) }; },
    async run() { db.prepare(sql).run(...this.args); return { success: true }; },
  });
  const DB = {
    prepare: hazirla,
    async batch(liste) {
      db.exec("BEGIN");
      try { for (const s of liste) db.prepare(s.sql).run(...s.args); db.exec("COMMIT"); }
      catch (e) { db.exec("ROLLBACK"); throw e; }
      return [];
    },
  };
  const depo = new Map();
  const PAKET = {
    // is.js `request.body`yi (ReadableStream) DOGRUDAN veriyor: 90 MB'i
    // bellege okumak Worker'in 128 MB sinirini asiyordu. Gercek R2 de akis
    // kabul eder ve yazdigi nesnenin boyutunu dondurur.
    async put(k, v) {
      let bayt;
      if (v && typeof v.getReader === "function") {
        const parcalar = [];
        for await (const p of v) parcalar.push(p);
        bayt = Buffer.concat(parcalar.map((p) => Buffer.from(p)));
      } else {
        bayt = new Uint8Array(v);
      }
      depo.set(k, new Uint8Array(bayt));
      return { key: k, size: depo.get(k).length };
    },
    async get(k) { return depo.has(k) ? { body: depo.get(k) } : null; },
    async delete(k) { depo.delete(k); },
  };
  return { DB, PAKET, db, depo };
}

/** Gercek bir HTTP istemcisinin yaptigini yapar: govde uzunlugunu yazar.
 *
 *  Node'un `Request` nesnesi `content-length` basligini KENDILIGINDEN koymaz
 *  (tel uzerinde degiliz), oysa tarayicinin fetch'i de Python requests de her
 *  zaman gonderir. Worker'in blob uclari bu basligi ZORUNLU tutuyor, cunku
 *  govdeyi bellege okumadan tavani denetlemenin ve R2'ye akitmanin baska yolu
 *  yok. Yani burada teli taklit etmek gercek davranisa YAKLASMAKTIR. */
export function istek(url, init = {}) {
  const b = init.body;
  let uzunluk = null;
  if (ArrayBuffer.isView(b) || b instanceof ArrayBuffer) uzunluk = b.byteLength;
  else if (typeof b === "string") uzunluk = new TextEncoder().encode(b).length;
  const h = new Headers(init.headers || {});
  if (uzunluk !== null && !h.has("content-length")) h.set("content-length", String(uzunluk));
  return new Request(url, { ...init, headers: h });
}
