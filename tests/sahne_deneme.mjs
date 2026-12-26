/* OnkoSilico — sahne betigini GERCEKTEN kosturan deneme (A74, A78).
 *
 * NEDEN BU DOSYA VAR: `docs/sahneler.js` bir tarayici betigi. Python
 * tarafindan yalnizca metin arayarak ("visibilitychange gecıyor mu")
 * denetlemek, kodun CALISTIGINI degil, o kelimenin YAZILDIGINI olcer.
 * Burada betik sahte bir DOM icinde gercekten kosturuluyor: tuval
 * olusuyor mu, kare cizilince gercekten cizim cagrisi gidiyor mu, tema
 * degisince sahne kapaniyor mu, sekme gizlenince dongu duruyor mu.
 *
 * A78: motor (`sahneler.js`) sahneleri AYRI dosyalardan yukluyor. Sahte
 * DOM bu yuzden eklenen <script>i gercekten okuyup kosturuyor; dosya
 * adini burada bir daha YAZMIYORUZ, motorun istedigi adres kosuyor.
 *
 * Kullanim: node tests/sahne_deneme.mjs <depo koku>
 * Son satir: "<N> denetim, <M> basarisiz" (Python suiti bunu okuyor).
 */
import { readFileSync } from "node:fs";
import { compileFunction } from "node:vm";
import path from "node:path";

const KOK = process.argv[2] || ".";
let gecti = 0, kaldi = 0;
function ko(ad, kosul, ek = "") {
  if (kosul) { gecti += 1; console.log("  [OK]   " + ad); }
  else { kaldi += 1; console.log("  [HATA] " + ad + "  " + ek); }
}

/* ---------------- sahte tarayici ---------------- */
let sira = 0;                 // kare numarasi
function ortam({ azaltilmis = false, genislik = 1600, yukseklik = 800,
                 sutun = 768, dosya_yok = false } = {}) {
  const o = {
    cizim: [],              // cagrilan cizim islemleri
    hata: [],               // cizime giden bozuk sayilar (NaN, sonsuz)
    kareler: [],            // bekleyen requestAnimationFrame geri cagrilari
    iptal: 0,               // cancelAnimationFrame kac kez cagrildi
    eklenen: [],            // body'ye eklenen ogeler
    istenen: [],            // <script> ile istenen dosyalar
    olaylar: {},            // olay adi -> islev
    gozlemci: null,         // MutationObserver geri cagrisi
  };
  /* Tuval taklidi. Gercek tuval bozuk sayida (NaN) ya SESSIZCE cizmez ya
     da (degrade, elips) hata atar; ikisi de goze "figur kayip" diye
     gorunur. Burada her cizim cagrisinin sayilari denetleniyor. */
  const OZELLIK = new Set(["canvas", "fillStyle", "strokeStyle", "lineWidth", "font", "globalAlpha",
    "globalCompositeOperation", "lineCap", "lineJoin", "textAlign", "textBaseline", "filter"]);
  const bozuk = (x) => typeof x === "number" && x - x !== 0;
  const islev = {};           // ad -> islev; her cagrida yeniden kurulmasin
  function islev_kur(ad) {
    return islev[ad] = (...a) => {
      o.cizim.push(ad);
      for (let i = 0; i < a.length; i += 1) if (bozuk(a[i])) o.hata.push(ad + "(" + a.join(",") + ")");
      switch (ad) {
        case "arc": if (a[2] < 0) o.hata.push("arc eksi yaricap " + a[2]); return undefined;
        case "ellipse": if (a[2] < 0 || a[3] < 0) o.hata.push("ellipse eksi yaricap " + a.join(",")); return undefined;
        case "drawImage": if (!(a[0] && a[0].width >= 1 && a[0].height >= 1)) o.hata.push("drawImage bos resim"); return undefined;
        case "createLinearGradient": case "createRadialGradient":
          if (ad === "createRadialGradient" && (a[2] < 0 || a[5] < 0)) o.hata.push("degrade eksi yaricap");
          return { addColorStop(k, r) { if (!(k >= 0 && k <= 1) || String(r).includes("NaN") || String(r).includes("undefined")) o.hata.push("addColorStop " + k + " " + r); } };
        case "createPattern": return {};
        case "measureText": return { width: String(a[0]).length * 7 };
        case "createImageData": return { data: new Uint8ClampedArray(a[0] * a[1] * 4), width: a[0], height: a[1] };
        case "getImageData": return { data: new Uint8ClampedArray(a[2] * a[3] * 4).fill(255), width: a[2], height: a[3] };
        default: return undefined;
      }
    };
  }
  function baglam() {
    const oz = {};
    return new Proxy(oz, {
      get(_h, ad) {
        if (typeof ad !== "string" || OZELLIK.has(ad)) return oz[ad];
        return islev[ad] || islev_kur(ad);
      },
      set(h, ad, v) {
        if (bozuk(v) || (typeof v === "string" && (v.includes("NaN") || v.includes("undefined")))) o.hata.push(ad + "=" + v);
        h[ad] = v; return true;
      },
    });
  }
  const kok = {
    _oz: {}, clientWidth: genislik, scrollHeight: 4000,
    style: { _d: {}, setProperty(a, d) { this._d[a] = d; } },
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
    currentScript: { src: "file:///C:/indirilen/sahneler.js" },
    head: {
      appendChild(e) {               /* <script src>: dosyayi gercekten kostur */
        o.istenen.push(e.src);
        if (dosya_yok) { if (e.onerror) e.onerror(); return e; }
        dosya_kostur(o, e.src.split("/").pop());
        if (e.onload) e.onload();
        return e;
      },
    },
    body: {
      appendChild(e) { o.eklenen.push(e); e.parentNode = belge.body; return e; },
      removeChild(e) {
        const i = o.eklenen.indexOf(e);
        if (i >= 0) o.eklenen.splice(i, 1);
        return e;
      },
    },
    querySelector(s) {
      return /\.kutu/.test(s)
        ? { getBoundingClientRect: () => ({ width: Math.min(sutun, genislik) }) } : null;
    },
    createElement(ad) {
      const c = baglam();
      return { etiket: ad, width: 0, height: 0, style: {}, _oz: {},
               className: "", parentNode: null,
               setAttribute(a, d) { this._oz[a] = String(d); },
               getContext() { return c; } };
    },
    addEventListener(ad, f) { o.olaylar[ad] = f; },
  };
  const pencere = {
    innerWidth: genislik, innerHeight: yukseklik, devicePixelRatio: 1, scrollY: 0,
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
    requestAnimationFrame(f) { f.no = ++sira; o.kareler.push(f); return sira; },
    cancelAnimationFrame(no) {          // iptal edilen kare gercekten DUSMELI
      o.iptal += 1;
      const i = o.kareler.findIndex((f) => f.no === no);
      if (i >= 0) o.kareler.splice(i, 1);
    },
    performance: { now: () => 0 },
    setTimeout: (f) => 1, clearTimeout: () => {},
    MutationObserver: class {
      constructor(f) { o.gozlemci = f; }
      observe() {}
    },
  };
  kapsam.window.document = belge;
  kapsam.window.performance = kapsam.performance;
  o.kapsam = kapsam;
  o.kok = kok;
  o.belge = belge;
  o.pencere = pencere;
  o.tuval = () => o.eklenen.filter((e) => e.className === "onko-sahne");
  o.ipucu = () => o.eklenen.filter((e) => e.className === "sahne-ipucu");
  return o;
}

/* Betik, tarayici adlarini PARAMETRE olarak alan bir islev icinde kosuyor.
   Eskiden ayri bir `vm` baglamindaydi; orada `Math.sin` gibi her genel ad
   sahte kapsamdan aranir ve deneme dakikalari bulurdu. Davranis ayni. */
const ADLAR = ["window", "document", "navigator", "getComputedStyle", "requestAnimationFrame",
  "cancelAnimationFrame", "performance", "setTimeout", "clearTimeout", "MutationObserver"];
const BETIK = {};             // derlenmis dosyalar (her ortamda yeniden okunmasin)
function dosya_kostur(o, ad) {
  if (!BETIK[ad]) BETIK[ad] = compileFunction(readFileSync(path.join(KOK, "docs", ad), "utf8"), ADLAR, { filename: ad });
  BETIK[ad](...ADLAR.map((a) => o.kapsam[a]));
}
function kostur(o) { dosya_kostur(o, "sahneler.js"); }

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
  ko(`'${ad}': tuval olustu`, o.tuval().length === 1,
     `eklenen=${o.eklenen.length}`);
  ko(`'${ad}': tuval dogru sinifi tasiyor (bicimi temalar.css veriyor)`,
     o.tuval()[0] && o.tuval()[0].className === "onko-sahne");
  ko(`'${ad}': tuval ekran okuyucudan gizli (aria-hidden)`,
     o.tuval()[0] && o.tuval()[0]._oz["aria-hidden"] === "true");
  ko(`'${ad}': data-sahne yazildi`, o.kok.getAttribute("data-sahne") === ad);
  ko(`'${ad}': kare istendi (dongu basladi)`, o.kareler.length === 1);
  o.cizim.length = 0;
  kare_ciz(o, 100);    // ilk kare: 33 ms esigini gecmeli
  kare_ciz(o, 200);
  ko(`'${ad}': kare cizilince GERCEKTEN cizim yapiliyor`,
     o.cizim.length > 10, `cizim=${o.cizim.length}`);
  ko(`'${ad}': her karede ekran temizleniyor (iz birakmiyor)`,
     o.cizim.indexOf("clearRect") >= 0);
  ko(`'${ad}': genis ekranda KENAR yerlesimi`,
     o.kok.getAttribute("data-sahne-yer") === "kenar");
}

/* 2b) GIZLILIK: istenen dosyalar temaya BAGLI OLMAMALI. Yalniz secilenin
   dosyasi inseydi istek, secilen temayi sunucuya soylerdi; site "tema
   secimin sunucuya gonderilmez" diyor. */
{
  const dizi = ["", "koyu", "karsitlik", "deniz", "yilbasi", "molekul", "gece"].map((ad) => {
    const o = ortam();
    if (ad) o.kok.setAttribute("data-tema", ad);
    kostur(o);
    const ilk = o.istenen.length;
    o.kok.setAttribute("data-tema", "gece");       // sonradan secim
    ko(`'${ad || "secilmemis"}': tema sonradan degisince YENI istek yok`,
       o.istenen.length === ilk, o.istenen.slice(ilk).join());
    return o.istenen.join("|");
  });
  ko("yedi tema durumunda da AYNI dosyalar AYNI sirayla isteniyor",
     new Set(dizi).size === 1 && dizi[0].split("|").length === 4, dizi.join(" / "));
  ko("dosyalar betigin YANINDAN isteniyor (indirilen zip'te de bulunur)",
     dizi[0].split("|").every((x) => x.startsWith("file:///C:/indirilen/sahne-")), dizi[0]);
}
{
  const o = ortam({ dosya_yok: true });
  o.kok.setAttribute("data-tema", "deniz");
  kostur(o);
  ko("sahne dosyasi YOKSA sayfa sahnesiz aciliyor, hata yok",
     o.tuval().length === 0 && o.kok.getAttribute("data-sahne") === null);
}

/* 2c) UZUN KOSUM: her sahne, iki yerlesimde de, sayfa kaydirilip her yere
   tiklanirken 40 saniye ilerletiliyor. Aranan: hata firlatan ya da bozuk
   sayi cizen kare. Cizim islevlerinin cogu yalnizca bir olayla (balina
   gecisi, plazma, havai fisek) calisiyor; iki kare cizmek onlari gormez. */
for (const ad of ["deniz", "yilbasi", "molekul", "gece"]) {
  for (const [yer, sec] of [["kenar", {}], ["bant", { genislik: 390, yukseklik: 800 }]]) {
    const o = ortam(sec);
    o.kok.setAttribute("data-tema", ad);
    kostur(o);
    let dustu = "";
    try {
      const S = o.pencere.OnkoSahne, w = sec.genislik || 1600, h = yer === "bant" ? 240 : 800;
      for (let i = 0; i < 80; i += 1) {
        o.pencere.scrollY = yer === "bant" ? 0 : (i % 20) * 160;
        const x = (i * 0.137 % 1) * w, y = (i * 0.311 % 1) * h, olay = { clientX: x, clientY: y, button: 0, target: null };
        o.cizim.length = 0;
        o.olaylar.mousemove(olay);
        o.olaylar.mousedown(olay);
        S.ilerlet(0.1);
        if (i % 3 === 0) o.olaylar.mousemove({ clientX: x + 60, clientY: y + 20 });
        S.ilerlet(0.1);
        o.olaylar.mouseup(olay);
        o.olaylar.click(olay);
        S.ilerlet(0.3);
      }
    } catch (e) { dustu = String(e && e.stack || e).slice(0, 300); }
    ko(`'${ad}' (${yer}): 40 saniye, 80 tiklama, hic hata yok`, !dustu, dustu);
    ko(`'${ad}' (${yer}): hicbir cizime bozuk sayi gitmedi`, o.hata.length === 0,
       o.hata.length + " adet: " + [...new Set(o.hata)].slice(0, 3).join(" ; "));
    ko(`'${ad}' (${yer}): yerlesim dogru secildi`, o.kok.getAttribute("data-sahne-yer") === yer,
       o.kok.getAttribute("data-sahne-yer"));
  }
}

/* 2d) Yerlesim: metin sutununun GERCEK genisligi olculup CSS'e yaziliyor */
for (const [sutun, gen, yer] of [[768, 1366, "kenar"], [896, 1366, "kenar"], [1140, 1600, "kenar"], [1140, 1366, "bant"], [768, 1000, "bant"]]) {
  const o = ortam({ sutun, genislik: gen });
  o.kok.setAttribute("data-tema", "deniz");
  kostur(o);
  ko(`sutun ${sutun}px, ekran ${gen}px: '${yer}' yerlesimi, olcu CSS'te`,
     o.kok.getAttribute("data-sahne-yer") === yer && o.kok.style._d["--sahne-yari"] === sutun / 2 + "px",
     o.kok.getAttribute("data-sahne-yer") + " " + o.kok.style._d["--sahne-yari"]);
}

/* 2e) Serit ekrandan cikinca cizim duruyor, geri gelince basliyor */
{
  const o = ortam({ genislik: 390 });
  o.kok.setAttribute("data-tema", "deniz");
  kostur(o);
  o.pencere.scrollY = 2000;
  kare_ciz(o, 100);
  ko("serit ekrandan cikinca yeni kare istenmiyor (pil)", o.kareler.length === 0);
  o.pencere.scrollY = 0;
  o.olaylar.scroll();
  ko("serit geri gelince dongu yeniden basliyor", o.kareler.length === 1);
}

/* 2f) Ipucu yalnizca tema ELLE secilince cikiyor */
{
  const o = ortam();
  o.kok.setAttribute("data-tema", "deniz");
  kostur(o);
  ko("sayfa acilisinda ipucu CIKMIYOR", o.ipucu().length === 0);
  o.kok.setAttribute("data-tema", "gece");
  ko("tema elle secilince tek bir ipucu cikiyor", o.ipucu().length === 1);
  o.kok.setAttribute("data-tema", "koyu");
  ko("sahnesiz temaya gecince ipucu da gidiyor", o.ipucu().length === 0);
}

/* 3) Tema degisince sahne kapaniyor */
{
  const o = ortam();
  o.kok.setAttribute("data-tema", "deniz");
  kostur(o);
  const vardi = o.tuval().length === 1;
  o.kok.setAttribute("data-tema", "koyu");       // gozlemci tetiklenir
  ko("Deniz'den Koyu'ya gecince tuval kaldiriliyor",
     vardi && o.tuval().length === 0, `eklenen=${o.eklenen.length}`);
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
  const yer = { clientX: 300, clientY: 200 };
  o.olaylar.mousemove(yer);
  o.olaylar.click(yer);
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
