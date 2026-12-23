// Worker'i YEREL BIR HTTP SUNUCUSU olarak ayaga kaldirir (A43).
//
// NE ISE YARIYOR. `tests/test_is_kuyrugu.py` Python iscisini (src/is_isci.py)
// GERCEK AG uzerinden, GERCEK `sunucu/src/is.js` koduna karsi kosturabilsin
// diye. `is_kuyrugu.test.mjs` Worker'i dogrudan cagiriyor (fetch fonksiyonunu
// elle); orada `content-length` gibi basliklari testin kendisi koyuyor.
// BURADA gercek bir HTTP sunucusu var: basliklari Node'un HTTP yigini ve
// Python'un `urllib`'i koyuyor, yani teldeki davranis olculuyor.
//
// NE OLCULMUYOR (acikca): gercek Cloudflare. D1 yerine bellekte SQLite, R2
// yerine bir Map var; ucretsiz plan islemci butcesi, R2'nin akis uzunlugu
// denetimi ve gercek ag gecikmesi BURADA DA yok. `wrangler dev` bunun yerini
// tutmaz; dagitimdan sonraki ilk kosum hala ilk gercek kosumdur.
//
// Kullanim:
//   node sunucu/test/yerel_sunucu.mjs --port 0 --hazirla <json dosyasi>
// `--hazirla` verilirse: sayfanin yapacagi seyi yapar (is acar, girdiyi
// tarayici modulleriyle sifreleyip yukler) ve {adres, kod, anahtar_b32,
// eslestirme} bilgisini o dosyaya yazar. Sunucu hazir olunca stdout'a
// "HAZIR <adres>" basar; cagiran bu satiri bekler.
import { createServer } from "node:http";
import { writeFileSync, readFileSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";
import { ortam, istek } from "./sahte_ortam.mjs";

const burasi = path.dirname(fileURLToPath(import.meta.url));
const KOK = path.resolve(burasi, "..", "..");
// pathToFileURL ZORUNLU: Windows'ta import("C:\\...") calismaz.
const ice = (goreli) => import(pathToFileURL(path.join(KOK, goreli)).href);
const worker = (await ice("sunucu/src/index.js")).default;
const S = await ice("docs/hesapla-sifre.js");
const I = await ice("docs/hesapla-istemci.js");

const arg = process.argv.slice(2);
const deger = (ad, vars) => {
  const i = arg.indexOf(ad);
  return i >= 0 && arg[i + 1] !== undefined ? arg[i + 1] : vars;
};
const port = Number(deger("--port", "0"));
const hazirla_yolu = deger("--hazirla", null);
const girdi_yolu = deger("--girdi", null);

const env = ortam(KOK);

const sunucu = createServer(async (istem, yanit) => {
  try {
    const adres = `http://127.0.0.1:${sunucu.address().port}${istem.url}`;
    const basliklar = new Headers();
    for (const [k, v] of Object.entries(istem.headers)) {
      if (typeof v === "string") basliklar.set(k, v);
    }
    let govde = null;
    if (!["GET", "HEAD", "OPTIONS"].includes(istem.method)) {
      const parcalar = [];
      for await (const p of istem) parcalar.push(p);
      govde = Buffer.concat(parcalar);
      // Gercek content-length'i Node'un HTTP yigini getirdi; teldeki degeri
      // AYNEN geciriyoruz (uydurmuyoruz) -- Worker onunla calisiyor.
      basliklar.set("content-length", String(govde.length));
    }
    const w = await worker.fetch(
      new Request(adres, {
        method: istem.method, headers: basliklar,
        body: govde && govde.length ? govde : undefined,
      }), env);
    yanit.writeHead(w.status, Object.fromEntries(w.headers));
    const ham = Buffer.from(await w.arrayBuffer());
    yanit.end(ham);
  } catch (e) {
    yanit.writeHead(500, { "content-type": "application/json" });
    yanit.end(JSON.stringify({ hata: String(e && e.stack || e) }));
  }
});

sunucu.listen(port, "127.0.0.1", async () => {
  const adres = `http://127.0.0.1:${sunucu.address().port}`;
  if (hazirla_yolu) {
    // Sayfanin yaptigini YAP: is ac, girdiyi tarayici moduluyle sifrele,
    // yukle. Boylece Python isci, gercekten sayfanin biraktigi bir isi alir.
    const is = new I.Is(adres, (u, i) => worker.fetch(istek(u, i), env));
    const j = await is.ac();
    const girdi = girdi_yolu
      ? JSON.parse(readFileSync(girdi_yolu, "utf-8"))
      : { surum: 1, hedef: "egfr",
          ligandlar: [{ ad: "aspirin", smiles: "CC(=O)Oc1ccccc1C(=O)O" }],
          yan_hedefler: null };
    await is.girdi_yaz(j.kod, j.anahtar, girdi);
    writeFileSync(hazirla_yolu, JSON.stringify({
      adres, kod: j.kod, anahtar_b32: S.base32_kodla(j.anahtar),
      eslestirme: j.dize,
    }));
  }
  console.log(`HAZIR ${adres}`);
});

// Cagiran surec stdin'i kapatinca kapan: testin sunucuyu unutup birakmasi
// mumkun olmasin.
process.stdin.on("close", () => process.exit(0));
process.stdin.resume();
