// A43 is kuyrugu testi: Worker (src/index.js + src/is.js) + tarayici modulleri
// (docs/hesapla-*.js) BIRBIRINE KARSI, gercek SQL'e karsi.
//
// NE OLCULUYOR: D1 yerine Node'un dahili SQLite'i (node:sqlite) kullanilir;
// yani Worker'in yazdigi SQL sorgulari GERCEKTEN calisir. R2 bir Map ile
// taklit edilir. NE OLCULMUYOR: gercek Cloudflare (D1/R2 davranisi, ucretsiz
// plan islemci butcesi, gercek ag). Bunlar ancak dagitimdan sonra olculur.
//
// Kullanim:  node sunucu/test/is_kuyrugu.test.mjs [--uret yol | --oku yol]
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";
import { ortam as sahte_ortam, istek } from "./sahte_ortam.mjs";

const burasi = path.dirname(fileURLToPath(import.meta.url));
const KOK = path.resolve(burasi, "..", "..");
// pathToFileURL ZORUNLU: Windows'ta `import("C:\\...")` calismaz
// ("Only URLs with a scheme in: file, data, node" -- surucu harfi 'c:' bir
// protokol sanilir). Bu test Linux'ta kosuyordu ve Arat'in bilgisayarinda
// (Windows) daha ilk satirda COKUYORDU; yani tam test paketi orada bu
// suiti hic kosturamiyordu.
const ice = (goreli) => import(pathToFileURL(path.join(KOK, goreli)).href);
const worker = (await ice("sunucu/src/index.js")).default;
const { OZET_TAVANI: OZET, AKTIF_IS_TAVANI: AKTIF } = await ice("sunucu/src/is.js");
const S = await ice("docs/hesapla-sifre.js");
const I = await ice("docs/hesapla-istemci.js");

let toplam = 0, basarisiz = 0;
function ok(ad, kosul, ek = "") {
  toplam++;
  if (!kosul) basarisiz++;
  console.log(`  [${kosul ? "OK" : "HATA"}] ${ad}${!kosul && ek ? "  -> " + ek : ""}`);
}
async function hata_verir(ad, f, parca = "") {
  try { await f(); ok(ad, false, "hata beklendi, gelmedi"); }
  catch (e) { ok(ad, parca === "" || String(e.message).includes(parca), String(e.message)); }
}

// --- sahte Cloudflare (sahte_ortam.mjs) -------------------------------
const ortam = () => sahte_ortam(KOK);

const ADRES = "https://sunucu.test";

function istemci(env) {
  return new I.Is(ADRES, (url, init) => worker.fetch(istek(url, init), env));
}
const ham = (env, yol, init = {}) => worker.fetch(istek(ADRES + yol, init), env);
const sayac = (env) => env.db.prepare("SELECT deger FROM sayac WHERE ad='toplam_bayt'").get().deger;

// --- Python capraz denetimi -------------------------------------------------
const arg = process.argv.slice(2);
if (arg[0] === "--uret") {
  const anahtar = S.yeni_anahtar();
  const t = await S.belirtecler(anahtar);
  const duz = "Çapraz denetim: SMILES CCO ğüşiöç";
  writeFileSync(arg[1], JSON.stringify({
    anahtar_b32: S.base32_kodla(anahtar), ad: "girdi", duz,
    sifreli_hex: S.onaltilik(await S.sifrele(anahtar, "girdi", S.metin_bayt(duz))),
    yaz_tok: t.yaz_tok, isci_tok: t.isci_tok,
  }));
  console.log("Python icin ornek yazildi:", arg[1]);
  process.exit(0);
}
if (arg[0] === "--oku") {
  const o = JSON.parse(readFileSync(arg[1], "utf-8"));
  const anahtar = S.base32_coz(o.anahtar_b32);
  const hex = o.sifreli_hex.match(/../g).map((h) => parseInt(h, 16));
  const duz = S.bayt_metin(await S.coz(anahtar, o.ad, new Uint8Array(hex)));
  ok("Python'un sifreledigi metni tarayici modulu cozdu", duz === o.duz, duz);
  const t = await S.belirtecler(anahtar);
  ok("Python'un turettigi yetki belirtecleri tarayiciyla ayni",
     t.yaz_tok === o.yaz_tok && t.isci_tok === o.isci_tok);
  console.log(`\n${toplam} denetim, ${basarisiz} basarisiz`);
  process.exit(basarisiz ? 1 : 0);
}

// ---------------------------------------------------------------------------
console.log("A) Sifreleme modulu");
{
  const a = S.yeni_anahtar();
  ok("anahtar 32 bayt", a.length === 32);
  const b32 = S.base32_kodla(a);
  ok("base32 52 karakter", b32.length === 52);
  ok("base32 gidis-donus", S.onaltilik(S.base32_coz(b32)) === S.onaltilik(a));
  const d = S.eslestirme_dizesi("ABCDEFGHJKMN", a);
  const c = S.eslestirme_coz(d.toLowerCase());
  ok("eslestirme dizesi gidis-donus (kucuk harf, tireli)",
     c.kod === "ABCDEFGHJKMN" && S.onaltilik(c.anahtar) === S.onaltilik(a), d);
  await hata_verir("noktasiz dize reddedilir", async () => S.eslestirme_coz("ABCD"));
  await hata_verir("kisa anahtar reddedilir", async () => S.base32_coz("ABCD"));
  const kotu = b32.slice(0, 51) + (b32[51] === "Z" ? "Y" : "Z");
  await hata_verir("son karakteri bozuk anahtar reddedilir (elle yazim hatasi)",
                   async () => S.base32_coz(kotu), "bozuk");
  const t = await S.belirtecler(a);
  ok("iki belirtec farkli ve 64 hex", t.yaz_tok !== t.isci_tok
     && /^[0-9a-f]{64}$/.test(t.yaz_tok) && /^[0-9a-f]{64}$/.test(t.isci_tok));
  const x = await S.sifrele(a, "girdi", S.metin_bayt("merhaba"));
  const y = await S.sifrele(a, "girdi", S.metin_bayt("merhaba"));
  ok("ayni metin iki kez FARKLI sifrelenir (IV rastgele)", S.onaltilik(x) !== S.onaltilik(y));
  ok("sifreli bayt 1+12+16 ek yuk", x.length === 1 + 12 + 7 + 16);
  ok("dogru anahtarla cozulur", S.bayt_metin(await S.coz(a, "girdi", x)) === "merhaba");
  await hata_verir("yanlis anahtar reddedilir", () => S.coz(S.yeni_anahtar(), "girdi", x), "Cozulemedi");
  await hata_verir("yanlis blob adi (AAD) reddedilir", () => S.coz(a, "sonuc", x), "Cozulemedi");
  const bozuk = x.slice(); bozuk[20] ^= 1;
  await hata_verir("tek bit bozulma yakalanir", () => S.coz(a, "girdi", bozuk), "Cozulemedi");
  const surum = x.slice(); surum[0] = 9;
  await hata_verir("bilinmeyen surum reddedilir", () => S.coz(a, "girdi", surum), "surum");
  ok("sunucu adresi: yerel kabul", I.sunucu_adresi("?sunucu=http://127.0.0.1:8787") === "http://127.0.0.1:8787");
  ok("sunucu adresi: baska site REDDEDILIR (veri sizdirma)",
     I.sunucu_adresi("?sunucu=https://kotu.example") === I.VARSAYILAN_SUNUCU);
  ok("sunucu adresi: http://localhost.kotu.example REDDEDILIR",
     I.sunucu_adresi("?sunucu=http://localhost.kotu.example") === I.VARSAYILAN_SUNUCU);
}

console.log("B) Uctan uca akis (sayfa <-> Worker <-> isci)");
{
  const env = ortam();
  const is = istemci(env);
  const durum = await (await ham(env, "/v1/durum")).json();
  ok("/v1/durum is kuyrugunun SIFRELI oldugunu soyluyor", durum.is_kuyrugu && durum.is_kuyrugu.sifreli === true);

  const j = await is.ac();
  ok("is acildi, kod 12 karakter", /^[0-9A-Z]{12}$/.test(j.kod) && j.sifreli === true);
  const t = await S.belirtecler(j.anahtar);

  const GIZLI = "GIZLI_MOLEKUL_CCO_xyzzy";
  await is.girdi_yaz(j.kod, j.anahtar, { surum: 1, hedef: "egfr", ligandlar: [{ ad: "m1", smiles: GIZLI }] });
  const k0 = await is.kunye(j.kod, j.anahtar);
  ok("kunye: durum 'bekliyor', girdi yuklendi", k0.durum === "bekliyor" && k0.girdi_boyut > 29);

  // ISCI tarafi (Colab'in yapacagi, burada elle)
  const isci = (yol, init = {}) => ham(env, `/v1/is/${j.kod}/${yol}`,
    { ...init, headers: { "x-onko-anahtar": t.isci_tok, ...(init.headers || {}) } });
  const yoklama = await (await isci("yoklama", { method: "POST" })).json();
  ok("isci yoklayinca girdi_var=true", yoklama.girdi_var === true && yoklama.durum === "bekliyor");
  const girdi_ham = new Uint8Array(await (await isci("girdi")).arrayBuffer());
  const girdi = await S.json_coz(j.anahtar, "girdi", girdi_ham);
  ok("isci girdiyi cozdu: SMILES ayni", girdi.ligandlar[0].smiles === GIZLI && girdi.hedef === "egfr");

  const ilerleme = S.base64_kodla(await S.json_sifrele(j.anahtar, "ilerleme",
    { asama: 4, yuzde: 40, mesaj: "yerlestirme" }));
  const r = await isci("ilerleme", { method: "PUT", headers: { "content-type": "application/json" },
    body: JSON.stringify({ durum: "calisiyor", ilerleme }) });
  ok("ilerleme yazildi", r.status === 200);
  const k1 = await is.kunye(j.kod, j.anahtar);
  ok("sayfa ilerlemeyi COZEBILIYOR", k1.durum === "calisiyor" && k1.ilerleme_duz.yuzde === 40);
  ok("son_yoklama ve sunucu saati geliyor", k1.son_yoklama > 0 && k1.simdi >= k1.son_yoklama);
  const yanlis = await new I.Is(ADRES, (u, i) => worker.fetch(new Request(u, i), env))
    .kunye(j.kod, S.yeni_anahtar());
  ok("yanlis anahtarla kunye DUSMEZ, 'ilerleme_hatasi' verir", !!yanlis.ilerleme_hatasi && yanlis.ilerleme_duz === null);

  await hata_verir("is baslamisken girdi degistirilemez (409)",
                   () => is.girdi_yaz(j.kod, j.anahtar, { surum: 1 }), "baslamis");

  const ozet = await S.json_sifrele(j.anahtar, "ozet", { adaylar: [{ ad: "m1", skor: -9.1 }] });
  ok("ozet yazildi", (await isci("ozet", { method: "PUT", body: ozet })).status === 200);
  // getRandomValues tek cagrida en fazla 65 536 bayt verir: parca parca doldur.
  const sonuc_duz = new Uint8Array(1_000_000);
  for (let i = 0; i < sonuc_duz.length; i += 65536) crypto.getRandomValues(sonuc_duz.subarray(i, i + 65536));
  const sonuc = await S.sifrele(j.anahtar, "sonuc", sonuc_duz);
  ok("sonuc yazildi", (await isci("sonuc", { method: "PUT", body: sonuc })).status === 200);
  await isci("ilerleme", { method: "PUT", headers: { "content-type": "application/json" },
    body: JSON.stringify({ durum: "bitti" }) });
  const k2 = await is.kunye(j.kod, j.anahtar);
  ok("durum 'bitti', boyutlar dogru", k2.durum === "bitti" && k2.sonuc_boyut === sonuc.length);
  const o = await is.ozet_oku(j.kod, j.anahtar);
  ok("sayfa ozeti okudu", o.adaylar[0].skor === -9.1);
  const s = await is.sonuc_oku(j.kod, j.anahtar);
  ok("sonuc BIREBIR ayni baytlar", S.onaltilik(s.subarray(0, 64)) === S.onaltilik(sonuc_duz.subarray(0, 64))
     && s.length === sonuc_duz.length && s.every((v, i) => v === sonuc_duz[i]));

  console.log("C) Sunucu icerigi GOREMIYOR");
  const dokum = JSON.stringify(env.db.prepare("SELECT * FROM is_kaydi").all());
  const r2 = [...env.depo.values()].map((b) => Buffer.from(b).toString("latin1")).join("");
  ok("D1'de molekul metni YOK", !dokum.includes(GIZLI) && !dokum.includes("egfr"));
  ok("R2'de molekul metni YOK (sifreli)", !r2.includes(GIZLI) && !r2.includes("egfr"));
  ok("D1'de anahtar ya da belirtec YOK",
     !dokum.includes(S.base32_kodla(j.anahtar)) && !dokum.includes(t.yaz_tok) && !dokum.includes(t.isci_tok));
  const sutunlar = env.db.prepare("PRAGMA table_info(is_kaydi)").all().map((c) => c.name).join(",");
  ok("D1 semasinda hedef/smiles/skor sutunu YOK", !/hedef|smiles|skor|molekul/i.test(sutunlar), sutunlar);

  console.log("D) Yetki");
  const g = (yol, tok, init = {}) => ham(env, `/v1/is/${j.kod}/${yol}`,
    { ...init, headers: { ...(tok ? { "x-onko-anahtar": tok } : {}), ...(init.headers || {}) } });
  ok("belirtecsiz girdi okuma 403", (await g("girdi", null)).status === 403);
  ok("yaz belirteci girdiyi OKUYAMAZ (yalniz isci okur)", (await g("girdi", t.yaz_tok)).status === 403);
  ok("isci belirteci ozeti OKUYAMAZ (yalniz sayfa okur)", (await g("ozet", t.isci_tok)).status === 403);
  ok("yaz belirteci sonuc YAZAMAZ", (await g("sonuc", t.yaz_tok, { method: "PUT", body: sonuc })).status === 403);
  ok("isci belirteci girdi YAZAMAZ", (await g("girdi", t.isci_tok, { method: "PUT", body: sonuc })).status === 403);
  ok("isci belirteci iptal EDEMEZ", (await g("iptal", t.isci_tok, { method: "POST" })).status === 403);
  ok("isci belirteci SILEMEZ", (await g("", t.isci_tok, { method: "DELETE" })).status === 403);
  ok("bicimsiz belirtec 403", (await g("girdi", "abc")).status === 403);
  ok("bicimsiz kod 400", (await ham(env, "/v1/is/ABC")).status === 400);
  ok("olmayan kod 404", (await ham(env, "/v1/is/0000-0000-0000")).status === 404);

  console.log("E) Butunluk");
  const R = `is/${j.kod}/sonuc`;
  const bozuk = env.depo.get(R).slice(); bozuk[5000] ^= 1; env.depo.set(R, bozuk);
  await hata_verir("R2'de bozulan sonuc cozulurken YAKALANIYOR", () => is.sonuc_oku(j.kod, j.anahtar), "Cozulemedi");
  env.depo.set(`is/${j.kod}/ozet`, girdi_ham);
  await hata_verir("girdi, ozet diye sunulursa REDDEDILIYOR (AAD)", () => is.ozet_oku(j.kod, j.anahtar), "Cozulemedi");

  console.log("F) Silme ve sayac");
  ok("silmeden once sayac > 0", sayac(env) > 0);
  const sil = await is.sil(j.kod, j.anahtar);
  ok("silindi", sil.silindi === true);
  ok("sayac sifira dondu", sayac(env) === 0, String(sayac(env)));
  ok("R2 bosaldi", env.depo.size === 0);
  ok("D1 kaydi gitti", env.db.prepare("SELECT COUNT(*) n FROM is_kaydi").get().n === 0);
}

console.log("G) Iptal, tavanlar, sureler, CORS");
{
  const env = ortam();
  const is = istemci(env);
  const j = await is.ac();
  const t = await S.belirtecler(j.anahtar);
  const w = (yol, tok, init = {}) => ham(env, `/v1/is/${j.kod}/${yol}`,
    { ...init, headers: { "x-onko-anahtar": tok, ...(init.headers || {}) } });

  ok("govde cok kisa (<29 bayt) 400", (await w("girdi", t.yaz_tok, { method: "PUT", body: new Uint8Array(10) })).status === 400);
  ok("girdi 8 MB'i asarsa 413",
     (await w("girdi", t.yaz_tok, { method: "PUT", body: new Uint8Array(8_000_001) })).status === 413);
  ok("girdi tam 8 MB kabul", (await w("girdi", t.yaz_tok, { method: "PUT", body: new Uint8Array(8_000_000) })).status === 200);
  ok("ozet 1 MB'i asarsa 413", (await w("ozet", t.isci_tok, { method: "PUT", body: new Uint8Array(1_000_001) })).status === 413);
  ok("sonuc 90 MiB'i asarsa 413",
     (await w("sonuc", t.isci_tok, { method: "PUT", body: new Uint8Array(90 * 1024 * 1024 + 1) })).status === 413);
  ok("girdi 8 MB + sonuc 90 MiB birlikte kabul (toplam ~103 MB; 150 MB is tavaninin altinda)",
     (await w("sonuc", t.isci_tok, { method: "PUT", body: new Uint8Array(90 * 1024 * 1024) })).status === 200);
  ok("sayac = girdi + sonuc", sayac(env) === 8_000_000 + 90 * 1024 * 1024, String(sayac(env)));
  ok("kucuk girdiyle uzerine yazinca sayac DUSTU",
     (await w("girdi", t.yaz_tok, { method: "PUT", body: new Uint8Array(100) })).status === 200
     && sayac(env) === 100 + 90 * 1024 * 1024, String(sayac(env)));

  const ilk = await w("ilerleme", t.isci_tok, { method: "PUT", headers: { "content-type": "application/json" },
    body: JSON.stringify({ durum: "calisiyor", ilerleme: "A".repeat(4097) }) });
  ok("ilerleme 4096 karakteri asarsa reddedilir", ilk.status === 400);
  const kotu = await w("ilerleme", t.isci_tok, { method: "PUT", headers: { "content-type": "application/json" },
    body: JSON.stringify({ ilerleme: "<script>" }) });
  ok("ilerlemede base64 disi karakter reddedilir", kotu.status === 400);
  const kotud = await w("ilerleme", t.isci_tok, { method: "PUT", headers: { "content-type": "application/json" },
    body: JSON.stringify({ durum: "iptal" }) });
  ok("isci kendi kendine 'iptal' DEMEZ (yalniz sayfa iptal eder)", kotud.status === 400);

  await is.iptal(j.kod, j.anahtar);
  const dn = await (await w("ilerleme", t.isci_tok, { method: "PUT", headers: { "content-type": "application/json" },
    body: JSON.stringify({ durum: "calisiyor" }) })).json();
  ok("iptal edilmis isi isci CANLANDIRAMAZ", dn.durum === "iptal");
  ok("iptal edilmis isa blob yazilamaz (409)", (await w("ozet", t.isci_tok, { method: "PUT", body: new Uint8Array(40) })).status === 409);
  const cok_sik = await w("yoklama", t.isci_tok, { method: "POST" });
  ok("ust uste yoklama 429 (istek butcesi freni)", cok_sik.status === 429,
     String(cok_sik.status));
  const sik_govde = await cok_sik.json();
  ok("429 ne kadar beklenecegini SOYLUYOR",
     Number(sik_govde.yeniden_dene_sn) > 0 && sik_govde.en_az_bekle_sn === 5,
     JSON.stringify(sik_govde));
  // Damgayi geri al: 5 saniye beklemeden asil denetime gec.
  env.db.exec("UPDATE is_kaydi SET son_yoklama = son_yoklama - 60");
  const yk = await (await w("yoklama", t.isci_tok, { method: "POST" })).json();
  ok("yoklamada isci 'iptal' goruyor", yk.durum === "iptal");
  ok("yoklama sunucunun istedigi araligi bildiriyor",
     yk.en_az_bekle_sn === 5 && yk.onerilen_bekle_sn === 15, JSON.stringify(yk));

  // ayni belirtec iki rol
  const ayni = "a".repeat(64);
  ok("iki belirtec ayniysa is ACILMAZ", (await ham(env, "/v1/is", { method: "POST",
    headers: { "content-type": "application/json" }, body: JSON.stringify({ yaz_tok: ayni, isci_tok: ayni }) })).status === 400);
  ok("bozuk JSON 400", (await ham(env, "/v1/is", { method: "POST", body: "{" })).status === 400);
  ok("GET /v1/is 405", (await ham(env, "/v1/is")).status === 405);

  // sure dolumu
  env.db.exec(`UPDATE is_kaydi SET biter = ${Math.floor(Date.now() / 1000) - 10}`);
  ok("suresi dolan isin kunyesi 410", (await ham(env, `/v1/is/${j.kod}`)).status === 410);
  const yeni = await is.ac();   // yeni is acmak, dolanlari silme turunu tetikler
  ok("suresi dolan is bir sonraki istekte TEMIZLENDI (R2 + D1 + sayac)",
     env.depo.size === 0 && sayac(env) === 0
     && env.db.prepare("SELECT COUNT(*) n FROM is_kaydi WHERE kod=?").get(j.kod).n === 0,
     `R2=${env.depo.size} sayac=${sayac(env)}`);

  // aktif is tavani
  const ekle = env.db.prepare("INSERT INTO is_kaydi (kod,yaz_ozeti,isci_ozeti,olusturma,biter) VALUES (?,?,?,?,?)");
  const ileri = Math.floor(Date.now() / 1000) + 9999;
  for (let i = 0; i < 1000; i++) ekle.run("K" + String(i).padStart(11, "0"), "x", "y", 1, ileri);
  const dolu = await ham(env, "/v1/is", { method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ yaz_tok: "1".repeat(64), isci_tok: "2".repeat(64) }) });
  ok("aktif is tavani dolunca 507", dolu.status === 507);

  // toplam tavan (8 GiB): sayaci elle sisirip dene
  const env2 = ortam();
  env2.db.exec("UPDATE sayac SET deger = 8*1024*1024*1024 WHERE ad='toplam_bayt'");
  const dolu2 = await ham(env2, "/v1/is", { method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ yaz_tok: "1".repeat(64), isci_tok: "2".repeat(64) }) });
  ok("toplam depolama tavani dolunca yeni is ACILMAZ (507)", dolu2.status === 507);

  // CORS
  const pre = await ham(env, "/v1/is", { method: "OPTIONS", headers: { origin: "https://onkosilico.me",
    "access-control-request-method": "POST", "access-control-request-headers": "x-onko-anahtar" } });
  ok("preflight izinli kaynak: 204 + ACAO", pre.status === 204
     && pre.headers.get("access-control-allow-origin") === "https://onkosilico.me"
     && /x-onko-anahtar/.test(pre.headers.get("access-control-allow-headers")));
  const kotuk = await ham(env, "/v1/durum", { headers: { origin: "https://kotu.example" } });
  ok("izinsiz kaynaga ACAO VERILMEZ", kotuk.headers.get("access-control-allow-origin") === null);
  const benzer = await ham(env, "/v1/durum", { headers: { origin: "https://onkosilico.me.kotu.example" } });
  ok("benzer-gorunen kaynaga ACAO VERILMEZ", benzer.headers.get("access-control-allow-origin") === null);
  const yerel = await ham(env, "/v1/durum", { headers: { origin: "http://localhost:8000" } });
  ok("yerel gelistirme kaynagi izinli", yerel.headers.get("access-control-allow-origin") === "http://localhost:8000");
  const izinli = await ham(env, "/v1/durum", { headers: { origin: "https://onkosilico.me" } });
  ok("gercek yanit da ACAO tasiyor, govdesi bozulmadi", izinli.headers.get("access-control-allow-origin") === "https://onkosilico.me"
     && (await izinli.json()).surum === 1);
  ok("eski /v1/oturum ucu hala calisiyor (regresyon)", (await ham(env, "/v1/oturum", { method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ hedef: "egfr", kapsam: "ara", bildirilen: 100, parca_sayisi: 1 }) })).status === 201);
}

console.log("H) Govde uzunlugu ve elle yazim duzeltmesi");
{
  const env = ortam();
  const is = istemci(env);
  const j = await is.ac();
  const t = await S.belirtecler(j.anahtar);
  const govde = await S.sifrele(j.anahtar, "girdi", S.metin_bayt("merhaba"));

  // content-length olmadan: akitarak yazmak icin uzunluk SART.
  const basliksiz = await worker.fetch(new Request(`${ADRES}/v1/is/${j.kod}/girdi`, {
    method: "PUT", headers: { "x-onko-anahtar": t.yaz_tok }, body: govde }), env);
  ok("content-length bildirilmeyen govde 411", basliksiz.status === 411, String(basliksiz.status));
  ok("411'den sonra R2'ye HICBIR SEY yazilmadi", env.depo.size === 0, String(env.depo.size));

  // Bildirilen uzunluk tavani asiyorsa: govde OKUNMADAN reddedilir.
  const yalanci = await worker.fetch(new Request(`${ADRES}/v1/is/${j.kod}/ozet`, {
    method: "PUT",
    headers: { "x-onko-anahtar": t.isci_tok, "content-length": String(OZET + 1) },
    body: new Uint8Array(40) }), env);
  ok("bildirilen uzunluk ozet tavanini asarsa 413 (govde okunmadan)",
     yalanci.status === 413, String(yalanci.status));

  // Dogru baslikla: akitilarak yazilir, saklanan bayt sayilan bayt.
  await is.girdi_yaz(j.kod, j.anahtar, { surum: 1, hedef: "egfr", ligandlar: [] });
  const k = await is.kunye(j.kod, j.anahtar);
  const yazilan = env.depo.get(`is/${j.kod}/girdi`).length;
  ok("akitilarak yazilan bayt, kunyedeki boyutla AYNI",
     yazilan === k.girdi_boyut && yazilan > 29, `${yazilan} / ${k.girdi_boyut}`);

  // Crockford: kullanici anahtari ELLE yaziyor.
  const a = S.yeni_anahtar();
  const b32 = S.base32_kodla(a);
  const yanlis_yazim = b32.replace(/1/g, "l").replace(/0/g, "O");
  ok("anahtarda 1 yerine l, 0 yerine O yazilirsa yine COZULUR (Crockford)",
     S.onaltilik(S.base32_coz(yanlis_yazim)) === S.onaltilik(a), yanlis_yazim);
  const c = S.eslestirme_coz("abcd-efgh-jkmn.".replace("jkmn", "jkmn") + yanlis_yazim);
  ok("eslestirme dizesindeki kod da buyutulup duzeltiliyor", c.kod === "ABCDEFGHJKMN"
     && S.onaltilik(c.anahtar) === S.onaltilik(a));
  await hata_verir("alfabede OLMAYAN harf (U) acik bir hata verir",
                   async () => S.base32_coz("U".repeat(52)), "gecersiz karakter");
  // Kodda da ayni esleme: sunucu "l" yazilmis kodu "1" diye okur.
  const kod_l = j.kod.replace(/1/g, "l").replace(/0/g, "O");
  const kunye_l = await ham(env, `/v1/is/${kod_l}`);
  ok("sunucu elle yazim hatasi olan kodu da buluyor (I/L -> 1, O -> 0)",
     kunye_l.status === 200, `${kod_l} -> ${kunye_l.status}`);

  // --- A57/5: devam paketi ucu ("ara") ---------------------------------
  // NE OLCULUYOR: yeni blob gercekten yazilip okunabiliyor mu, yetkisi
  // dogru mu (SAYFA okuyamamali: en az yetki), tavani tutuyor mu, ve
  // silinince R2'de sahipsiz dosya kaliyor mu.
  {
    const is2 = istemci(env);
    const j2 = await is2.ac();
    const t2 = await S.belirtecler(j2.anahtar);
    const w2 = (yol, tok, init = {}) => ham(env, `/v1/is/${j2.kod}/${yol}`,
      { ...init, headers: { "x-onko-anahtar": tok, ...(init.headers || {}) } });

    const paket = await S.sifrele(j2.anahtar, "ara", new TextEncoder().encode("devam paketi"));
    ok("isci devam paketi YAZABILIR",
       (await w2("ara", t2.isci_tok, { method: "PUT", body: paket })).status === 200);
    const k = await (await ham(env, `/v1/is/${j2.kod}`)).json();
    ok("kunye devam paketinin boyutunu soyluyor", k.ara_boyut === paket.length,
       `${k.ara_boyut} != ${paket.length}`);
    const geri = await w2("ara", t2.isci_tok);
    ok("isci devam paketini GERI OKUYABILIR", geri.status === 200);
    const bayt = new Uint8Array(await geri.arrayBuffer());
    ok("okunan baytlar yazilanla AYNI",
       bayt.length === paket.length && bayt.every((x, i) => x === paket[i]));
    const coz = await S.coz(j2.anahtar, "ara", bayt);
    ok("devam paketi ayni anahtarla cozuluyor",
       new TextDecoder().decode(coz) === "devam paketi");

    // SAYFA okuyamamali: devam paketi iscinin isi, sayfanin degil.
    ok("sayfa (yaz belirteci) devam paketini OKUYAMAZ",
       (await w2("ara", t2.yaz_tok)).status === 403);
    ok("sayfa (yaz belirteci) devam paketi YAZAMAZ",
       (await w2("ara", t2.yaz_tok, { method: "PUT", body: paket })).status === 403);

    ok("devam paketi 20 MB'i asarsa 413",
       (await w2("ara", t2.isci_tok, { method: "PUT", body: new Uint8Array(20_000_001) })).status === 413);

    // Yazilmamis bir devam paketi 404 (bos degil, YOK).
    const is3 = istemci(env);
    const j3 = await is3.ac();
    const t3 = await S.belirtecler(j3.anahtar);
    ok("devam paketi yoksa 404 (sessizce bos donmuyor)",
       (await ham(env, `/v1/is/${j3.kod}/ara`,
                  { headers: { "x-onko-anahtar": t3.isci_tok } })).status === 404);

    // Silince R2'de SAHIPSIZ dosya kalmamali (faturali olurdu).
    await ham(env, `/v1/is/${j2.kod}`, { method: "DELETE",
      headers: { "x-onko-anahtar": t2.yaz_tok } });
    ok("is silinince devam paketi de R2'den silindi",
       (await env.PAKET.get(`is/${j2.kod}/ara`)) === null);
    // Bu blogun actigi ikinci is de siliniyor: asagidaki /v1/durum
    // denetimi AKTIF IS SAYISINI sayiyor, burasi onu kirletmemeli.
    await ham(env, `/v1/is/${j3.kod}`, { method: "DELETE",
      headers: { "x-onko-anahtar": t3.yaz_tok } });
  }

  // /v1/durum'daki sayi is.js'ten geliyor mu
  const d = await (await ham(env, "/v1/durum")).json();
  ok("/v1/durum aktif is tavanini is.js'ten aliyor",
     d.is_kuyrugu.aktif_is_tavani === AKTIF && d.is_kuyrugu.aktif_is_sayisi === 1,
     JSON.stringify(d.is_kuyrugu));
}

console.log(`\n${toplam} denetim, ${basarisiz} basarisiz`);
process.exit(basarisiz ? 1 : 0);
