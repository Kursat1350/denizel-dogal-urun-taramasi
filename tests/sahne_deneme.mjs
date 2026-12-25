/* OnkoSilico — sahne betigini GERCEKTEN kosturan deneme (A74).
 *
 * NEDEN BU DOSYA VAR: `docs/sahneler.js` bir tarayici betigi. Python
 * tarafindan yalnizca metin arayarak ("visibilitychange gecıyor mu")
 * denetlemek, kodun CALISTIGINI degil, o kelimenin YAZILDIGINI olcer.
 * Burada betik sahte bir DOM icinde gercekten kosturuluyor: tuval
 * olusuyor mu, kare cizilince gercekten cizim cagrisi gidiyor mu, tema
 * degisince sahne kapaniyor mu, sekme gizlenince dongu duruyor mu.
 *
 * Kullanim: node tests/sahne_deneme.mjs <depo koku>
 * Son satir: "<N> denetim, <M> basarisiz" (Python suiti bunu okuyor).
 */
import { readFileSync } from "node:fs";
import { createContext, runInContext } from "node:vm";
import path from "node:path";

const KOK = process.argv[2] || ".";
let gecti = 0, kaldi = 0;
function ko(ad, kosul, ek = "") {
  if (kosul) { gecti += 1; console.log("  [OK]   " + ad); }
  else { kaldi += 1; console.log("  [HATA] " + ad + "  " + ek); }
}

/* ---------------- sahte tarayici ---------------- */
function ortam({ azaltilmis = false, genislik = 1280 } = {}) {
  const o = {
    cizim: [],              // cagrilan cizim islemleri
    kareler: [],            // bekleyen requestAnimationFrame geri cagrilari
    iptal: 0,               // cancelAnimationFrame kac kez cagrildi
    eklenen: [],            // body'ye eklenen ogeler
    olaylar: {},            // olay adi -> islev
    gozlemci: null,         // MutationObserver geri cagrisi
  };
  const ctx2d = new Proxy({}, {
    get(_h, ad) {
      if (ad === "canvas") return undefined;
      if (ad === "setTransform" || ad === "clearRect" || ad === "save"
          || ad === "restore" || ad === "beginPath" || ad === "moveTo"
          || ad === "lineTo" || ad === "arc" || ad === "ellipse"
          || ad === "fill" || ad === "stroke" || ad === "closePath"
          || ad === "translate" || ad === "scale" || ad === "rotate"
          || ad === "fillRect" || ad === "strokeRect" || ad === "rect"
          || ad === "arcTo" || ad === "bezierCurveTo" || ad === "clip"
          || ad === "quadraticCurveTo") {
        return (...a) => { o.cizim.push(ad); return undefined; };
      }
      return undefined;                     // fillStyle vb. okunursa
    },
    set() { return true; },                 // fillStyle vb. yazilirsa
  });
  const kok = {
    _oz: {},
    getAttribute(a) { return a in this._oz ? this._oz[a] : null; },
    setAttribute(a, d) {
      this._oz[a] = String(d);
      /* GERCEK MutationObserver `attributeFilter: ["data-tema"]` ile
         kuruluyor; baska bir oznitelik yazilinca TETIKLENMEZ. Bu sahte
         DOM da oyle davranmali: ilk yazilista suzgec yoktu, betik
         `data-sahne` yazinca izleyici yeniden cagrildi ve yigin tasti.
         Yani bu satir bir kolaylik degil, gercegin taklidi. */
      if (a === "data-tema" && o.gozlemci) o.gozlemci();
    },
    removeAttribute(a) { delete this._oz[a]; },
  };
  const belge = {
    documentElement: kok,
    readyState: "complete",
    hidden: false,
    body: {
      appendChild(e) { o.eklenen.push(e); e.parentNode = belge.body; return e; },
      removeChild(e) {
        const i = o.eklenen.indexOf(e);
        if (i >= 0) o.eklenen.splice(i, 1);
        return e;
      },
    },
    createElement() {
      return { width: 0, height: 0, style: {}, _oz: {},
               className: "", parentNode: null,
               setAttribute(a, d) { this._oz[a] = String(d); },
               getContext() { return ctx2d; } };
    },
    addEventListener(ad, f) { o.olaylar[ad] = f; },
  };
  const pencere = {
    innerWidth: genislik, innerHeight: 800, devicePixelRatio: 1,
    addEventListener(ad, f) { o.olaylar[ad] = f; },
    matchMedia(sorgu) {
      return { matches: /reduced-motion/.test(sorgu) ? azaltilmis : false,
               addEventListener() {}, addListener() {} };
    },
    localStorage: { getItem() { return null; }, setItem() {}, removeItem() {} },
  };
  const kapsam = {
    window: pencere, document: belge, navigator: { hardwareConcurrency: 8 },
    getComputedStyle() { return { getPropertyValue() { return "#6fe0d2"; } }; },
    requestAnimationFrame(f) { o.kareler.push(f); return o.kareler.length; },
    cancelAnimationFrame() { o.iptal += 1; },
    performance: { now: () => 0 },
    setTimeout: (f) => 1, clearTimeout: () => {},
    MutationObserver: class {
      constructor(f) { o.gozlemci = f; }
      observe() {}
    },
    Math, Date, console, parseInt, String, Number, Array, Object, JSON,
  };
  kapsam.window.document = belge;
  Object.assign(kapsam, { globalThis: kapsam });
  createContext(kapsam);
  o.kapsam = kapsam;
  o.kok = kok;
  o.belge = belge;
  return o;
}

function kostur(o) {
  const kod = readFileSync(path.join(KOK, "docs", "sahneler.js"), "utf8");
  runInContext(kod, o.kapsam, { filename: "sahneler.js" });
}

/** Bekleyen kareyi `ms` zaman damgasiyla cizdir. */
function kare_ciz(o, ms) {
  const f = o.kareler.pop();
  o.kareler.length = 0;
  if (f) f(ms);
}

console.log("== A74: sahne betigi sahte DOM icinde kosuyor ==");

/* 1) Sahnesiz tema: hicbir sey olusmamali */
{
  const o = ortam();
  o.kok.setAttribute("data-tema", "karsitlik");
  kostur(o);
  ko("Yuksek karsitlik temasinda tuval YOK", o.eklenen.length === 0,
     `eklenen=${o.eklenen.length}`);
  ko("Yuksek karsitlik temasinda data-sahne yazilmamis",
     o.kok.getAttribute("data-sahne") === null);
}
{
  const o = ortam();            // hic tema secilmemis (cihazin ayari)
  kostur(o);
  ko("tema secilmemisken sahne YOK (varsayilan ekran sade)",
     o.eklenen.length === 0 && o.kok.getAttribute("data-sahne") === null);
}

/* 2) Dort sahnenin HEPSI gercekten ciziyor */
for (const ad of ["deniz", "yilbasi", "molekul", "gece"]) {
  const o = ortam();
  o.kok.setAttribute("data-tema", ad);
  kostur(o);
  ko(`'${ad}': tuval olustu`, o.eklenen.length === 1,
     `eklenen=${o.eklenen.length}`);
  ko(`'${ad}': tuval dogru sinifi tasiyor (bicimi temalar.css veriyor)`,
     o.eklenen[0] && o.eklenen[0].className === "onko-sahne");
  ko(`'${ad}': tuval ekran okuyucudan gizli (aria-hidden)`,
     o.eklenen[0] && o.eklenen[0]._oz["aria-hidden"] === "true");
  ko(`'${ad}': data-sahne yazildi`, o.kok.getAttribute("data-sahne") === ad);
  ko(`'${ad}': kare istendi (dongu basladi)`, o.kareler.length === 1);
  o.cizim.length = 0;
  kare_ciz(o, 100);    // ilk kare: 33 ms esigini gecmeli
  kare_ciz(o, 200);
  ko(`'${ad}': kare cizilince GERCEKTEN cizim yapiliyor`,
     o.cizim.length > 10, `cizim=${o.cizim.length}`);
  ko(`'${ad}': her karede ekran temizleniyor (iz birakmiyor)`,
     o.cizim.indexOf("clearRect") >= 0);
}

/* 3) Tema degisince sahne kapaniyor */
{
  const o = ortam();
  o.kok.setAttribute("data-tema", "deniz");
  kostur(o);
  const vardi = o.eklenen.length === 1;
  o.kok.setAttribute("data-tema", "koyu");       // gozlemci tetiklenir
  ko("Deniz'den Koyu'ya gecince tuval kaldiriliyor",
     vardi && o.eklenen.length === 0, `eklenen=${o.eklenen.length}`);
  ko("Koyu'ya gecince data-sahne siliniyor",
     o.kok.getAttribute("data-sahne") === null);
  ko("eski dongu iptal edildi (bos yere kare cizilmiyor)", o.iptal >= 1);
}

/* 4) Hareketi azalt: TEK kare, dongu YOK */
{
  const o = ortam({ azaltilmis: true });
  o.kok.setAttribute("data-tema", "deniz");
  kostur(o);
  ko("hareket azaltilmissa dongu BASLAMIYOR", o.kareler.length === 0,
     `bekleyen kare=${o.kareler.length}`);
  ko("hareket azaltilmissa da sahne bir kez CIZILIYOR (duragan)",
     o.cizim.length > 10, `cizim=${o.cizim.length}`);
}

/* 5) Sekme gizlenince dongu duruyor, geri gelince basliyor */
{
  const o = ortam();
  o.kok.setAttribute("data-tema", "molekul");
  kostur(o);
  o.kareler.length = 0;
  o.belge.hidden = true;
  o.olaylar.visibilitychange();
  ko("sekme gizlenince yeni kare istenmiyor", o.kareler.length === 0);
  ko("sekme gizlenince dongu iptal ediliyor", o.iptal >= 1);
  o.belge.hidden = false;
  o.olaylar.visibilitychange();
  ko("sekme geri gelince dongu yeniden basliyor", o.kareler.length === 1);
}

/* 6) Fare ve tiklama: cokme yok, tiklama sahneye isliyor */
{
  const o = ortam();
  o.kok.setAttribute("data-tema", "gece");
  kostur(o);
  o.olaylar.mousemove({ clientX: 300, clientY: 200 });
  o.olaylar.click({ clientX: 300, clientY: 200 });
  o.cizim.length = 0;
  kare_ciz(o, 100);
  kare_ciz(o, 200);
  ko("fare ve tiklamadan sonra kare hatasiz ciziliyor", o.cizim.length > 10,
     `cizim=${o.cizim.length}`);
  o.olaylar.mouseout();
  o.cizim.length = 0;
  kare_ciz(o, 300);
  kare_ciz(o, 400);
  ko("fare sayfadan cikinca da ciziliyor", o.cizim.length > 10);
}

/* 7) Sade kip: dar ekranda daha az figur ciziliyor */
{
  const genis = ortam({ genislik: 1400 });
  genis.kok.setAttribute("data-tema", "yilbasi");
  kostur(genis);
  genis.cizim.length = 0;
  kare_ciz(genis, 100); kare_ciz(genis, 200);
  const dar = ortam({ genislik: 420 });
  dar.kok.setAttribute("data-tema", "yilbasi");
  kostur(dar);
  dar.cizim.length = 0;
  kare_ciz(dar, 100); kare_ciz(dar, 200);
  ko("dar ekranda (sade kip) daha AZ cizim yapiliyor",
     dar.cizim.length < genis.cizim.length,
     `dar=${dar.cizim.length} genis=${genis.cizim.length}`);
}

console.log(`\n${gecti + kaldi} denetim, ${kaldi} basarisiz`);
process.exit(kaldi ? 1 : 0);
