/* OnkoSilico — TEMA SAHNELERİ (A74; A78'de baştan yazıldı).
 *
 * Bir temanın "sahnesi": metnin ARKASINDA duran, kendi çizdiğimiz canlı
 * bir dünya. Dört sahne var:
 *   Deniz          sayfayı kaydırdıkça DALIYORSUN (yüzey -> resif -> dip)
 *   Yılbaşı        karlı bir köy; gökyüzüne tıklayınca havai fişek
 *   Moleküller     GERÇEK moleküllerin üç boyutlu hâli; tut, döndür, fırlat
 *   Gece gökyüzü   gerçek takımyıldızlar, Ay'ın bugünkü evresi, yıldızlardan
 *                  bir ejderha
 * Açık, Koyu, Yüksek karşıtlık ve "Cihazımın ayarı" SAHNESİZ kalır.
 *
 * KLASİK BETİK, modül DEĞİL (`tema.js` ile aynı sebep: sayfa çift
 * tıklanarak, `file://` ile de açılabiliyor).
 *
 * DIŞARIDAN HİÇBİR ŞEY İNMEZ: kütüphane, resim, yazı tipi yok. Kaya
 * dokusu da, yıldız tozu da, kar tanesi de burada hesaplanıp çiziliyor.
 *
 * SAHNE NEREDE DURUYOR. Sitenin üç sayfasında metin sütunu ÜÇ AYRI
 * genişlikte (48rem, 56rem, 1180px). Eskiden maske yalnız ilkine göre
 * sabitti; öbür iki sayfada parlak figürler metnin altına giriyordu.
 * Artık sütun ÖLÇÜLÜYOR (`yerlesim`) ve iki yerleşim var:
 *   "kenar"  sütunun iki yanında yeterli boşluk var: sahne boşluklarda
 *            tam güçte, metnin arkasında çok soluk (`temalar.css`).
 *   "bant"   boşluk yok (telefon, geniş tablo sayfası): sahne sayfanın
 *            EN ÜSTÜNDE bir şerit olur, sayfayla birlikte kayıp gider;
 *            metnin arkasına hiç girmez.
 *
 * OKUNURLUK artık renk tavanına değil YERE bağlı: metnin arkasındaki
 * güç `temalar.css`te %14 ve figür BEMBEYAZ olsa bile en kötü metin
 * karşıtlığı 4.5'in üstünde (`tests/test_sahne.py` hesaplıyor). Bu
 * yüzden sahnenin kendi boyaları burada serbestçe seçilebiliyor;
 * sayfanın renkleri yine yalnızca `temalar.css`te.
 *
 * PİL: sekme gizliyken döngü DURUR; şerit ekrandan çıkınca da durur.
 * Kimse dokunmuyorken saniyede en çok 30 kare, fare/kaydırma/tıklama
 * varken 60. Cihaz yetişemiyorsa çözünürlük kendiliğinden düşer.
 * "Hareketi azalt" açıksa TEK kare çizilir ve donar.
 */
(function () {
  "use strict";

  /* Hangi temanın sahnesi var. Buradaki adlar `temalar.css` ve
     `tema.js` ile aynı olmalı; `tests/test_sahne.py` bunu ölçüyor. */
  var SAHNELI = ["deniz", "yilbasi", "molekul", "gece"];

  var tuval = null, cizgi = null, sahne = "", durum = null;
  var istek = 0, son_kare = 0, son_cagri = 0;
  var fare = { x: -9999, y: -9999, sx: 0, sy: 0, vx: 0, vy: 0, hiz: 0,
               var_mi: false, basili: false };
  var etkin = -1e9;          // son fare/kaydırma/tıklama anı (ms)
  var kay_hedef = 0;         // sayfanın kaydırma oranı, 0..1
  var cozunurluk = 1;        // cihaz yetişemezse düşer
  var yavas = 0;             // ekran kartının geciktirdiği kareler
  var agir = 0;              // hesabı 13 ms'yi aşan kareler
  var PI2 = Math.PI * 2;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs, sqrt = Math.sqrt;
  var enk = Math.min, enb = Math.max;

  /* ================= ortam soruları ================= */

  function azaltilmis() {
    try {
      return window.matchMedia
        && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    } catch (e) { return false; }
  }

  function sade_kip() {
    /* Telefon ve zayıf cihaz: figür ve parçacık sayısı yarıya iner. */
    try {
      return window.innerWidth < 760
        || (navigator.hardwareConcurrency || 8) <= 2
        || (navigator.deviceMemory || 8) <= 2;
    } catch (e) { return false; }
  }

  function tema() {
    return document.documentElement.getAttribute("data-tema") || "";
  }

  function ingilizce() {
    try { return !!window.OnkoDil && window.OnkoDil.secili() === "en"; }
    catch (e) { return false; }
  }

  /* ================= küçük aletler ================= */

  function sikistir(a, b, x) { return x < a ? a : x > b ? b : x; }
  function kar(a, b, t) { return a + (b - a) * t; }
  function yum(a, b, x) {
    var t = sikistir(0, 1, (x - a) / (b - a));
    return t * t * (3 - 2 * t);
  }
  function rast(a, b) { return a + Math.random() * (b - a); }

  /* Tohumlu rastgele: manzara (kaya, mercan, dağ) her açılışta ve her
     yeniden boyutlamada AYNI çıksın, sayfa oynadıkça zıplamasın. */
  function tohum(n) {
    var a = n >>> 0;
    var f = function (x, y) {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      t = ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      return x === undefined ? t : x + t * (y - x);
    };
    return f;
  }

  /* renkler [k, y, m] dizisi olarak dolaşıyor */
  function hx(h) {
    return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16),
            parseInt(h.slice(5, 7), 16)];
  }
  function rgb(r, a) {
    return "rgba(" + (r[0] | 0) + "," + (r[1] | 0) + "," + (r[2] | 0) + ","
      + (a === undefined ? 1 : a) + ")";
  }
  function karis(a, b, t) {
    return [kar(a[0], b[0], t), kar(a[1], b[1], t), kar(a[2], b[2], t)];
  }
  var BEYAZ = [255, 255, 255], SIYAH = [0, 0, 0];
  function ac(r, t) { return karis(r, BEYAZ, t); }
  function koyult(r, t) { return karis(r, SIYAH, t); }

  /** Sayfanın kendi değişkeninden renk (sahne temadan kopmasın). */
  function tema_rengi(ad, yedek) {
    try {
      var v = getComputedStyle(document.documentElement)
        .getPropertyValue(ad).trim();
      if (/^#[0-9a-f]{6}$/i.test(v)) return hx(v);
    } catch (e) { /* yedek kullanılır */ }
    return hx(yedek);
  }

  function dikey(c, y0, y1, duraklar) {
    var g = c.createLinearGradient(0, y0, 0, y1);
    for (var i = 0; i < duraklar.length; i += 1) {
      g.addColorStop(duraklar[i][0], duraklar[i][1]);
    }
    return g;
  }
  function yatay(c, x0, x1, duraklar) {
    var g = c.createLinearGradient(x0, 0, x1, 0);
    for (var i = 0; i < duraklar.length; i += 1) {
      g.addColorStop(duraklar[i][0], duraklar[i][1]);
    }
    return g;
  }
  function yuvarlak(c, x, y, r0, r1, duraklar, dx, dy) {
    var g = c.createRadialGradient(x + (dx || 0), y + (dy || 0), r0, x, y, r1);
    for (var i = 0; i < duraklar.length; i += 1) {
      g.addColorStop(duraklar[i][0], duraklar[i][1]);
    }
    return g;
  }

  /** Bir kez çizilip her karede damga gibi basılan küçük tuval. */
  function damga(w, h, olcek, ciz) {
    var t = document.createElement("canvas");
    t.width = enb(1, Math.ceil(w * olcek));
    t.height = enb(1, Math.ceil(h * olcek));
    var c = t.getContext("2d");
    c.setTransform(olcek, 0, 0, olcek, 0, 0);
    c.lineCap = "round"; c.lineJoin = "round";
    ciz(c, w, h);
    return { t: t, w: w, h: h, o: olcek };
  }
  function bas(c, s, x, y, w, h) {
    c.drawImage(s.t, x, y, w === undefined ? s.w : w, h === undefined ? s.h : h);
  }

  /* IŞIK LEKESİ: parlayan her şeyin (pencere, yıldız, denizanası,
     kıvılcım) ortak parçası. Renk başına bir kez çizilir. */
  var ISIK = {};
  function isik(c, x, y, r, renk, alfa) {
    if (alfa <= 0.004 || r <= 0) return;
    var k = (renk[0] >> 3) + "," + (renk[1] >> 3) + "," + (renk[2] >> 3);
    var s = ISIK[k];
    if (!s) {
      s = ISIK[k] = damga(64, 64, 1, function (g) {
        g.fillStyle = yuvarlak(g, 32, 32, 0, 32, [
          [0, rgb(ac(renk, 0.55), 1)], [0.12, rgb(ac(renk, 0.2), 0.8)],
          [0.32, rgb(renk, 0.3)], [0.62, rgb(renk, 0.07)], [1, rgb(renk, 0)]]);
        g.fillRect(0, 0, 64, 64);
      });
    }
    c.globalAlpha = alfa > 1 ? 1 : alfa;
    c.drawImage(s.t, x - r, y - r, r * 2, r * 2);
    c.globalAlpha = 1;
  }

  /* GÜRÜLTÜ: kayanın pürüzü, bulutsu, sisin düzensizliği. */
  function gurultu(n) {
    var r = tohum(n), p = [], i;
    for (i = 0; i < 1024; i += 1) p.push(r());
    function deger(x, y) { return p[(x * 57 + y * 131 + ((x * y) & 7)) & 1023]; }
    function tek(x, y) {
      var xi = Math.floor(x), yi = Math.floor(y), a = x - xi, b = y - yi;
      a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b);
      return kar(kar(deger(xi, yi), deger(xi + 1, yi), a),
                 kar(deger(xi, yi + 1), deger(xi + 1, yi + 1), a), b);
    }
    return function (x, y, kat) {
      var t = 0, g = 0.5, s = 0;
      for (var k = 0; k < (kat || 4); k += 1) {
        t += tek(x, y) * g; s += g;
        x = x * 2.03 + 17; y = y * 2.03 + 9; g *= 0.5;
      }
      return t / s;
    };
  }

  /** TAŞ DOKUSU: kabartma ışığı (sol üstten) alfa olarak saklanır; hangi
      rengin üstüne basılsa onu pürüzlendirir. */
  function doku(boy, sik, guc, n) {
    return damga(boy, boy, 1, function (c) {
      var g = gurultu(n), v = c.createImageData(boy, boy), x, y;
      var h = new Float32Array((boy + 1) * (boy + 1));
      for (y = 0; y <= boy; y += 1) {
        for (x = 0; x <= boy; x += 1) {
          /* dikişsiz karo: karşı kenarla karıştır */
          var u = x / boy, w = y / boy;
          h[y * (boy + 1) + x] =
            (g(x / sik, y / sik) * (1 - u) + g((x - boy) / sik, y / sik) * u) * (1 - w)
            + (g(x / sik, (y - boy) / sik) * (1 - u)
               + g((x - boy) / sik, (y - boy) / sik) * u) * w;
        }
      }
      for (y = 0; y < boy; y += 1) {
        for (x = 0; x < boy; x += 1) {
          var k = y * (boy + 1) + x;
          var e = (h[k + boy + 2] - h[k]) * guc;
          var i = (y * boy + x) * 4, a = e > 0 ? 0 : 255;
          v.data[i] = v.data[i + 1] = v.data[i + 2] = a;
          v.data[i + 3] = enk(150, abs(e) * 255);
        }
      }
      c.putImageData(v, 0, 0);
    });
  }
  function dokula(c, s, alfa) {
    /* o an açık olan yolu (path) dokuyla doldurur */
    c.save(); c.globalAlpha = alfa;
    c.fillStyle = c.createPattern(s.t, "repeat");
    c.fill(); c.restore();
  }

  function yol(c, n) {                       /* köşeli kapalı yol */
    c.beginPath(); c.moveTo(n[0], n[1]);
    for (var i = 2; i < n.length; i += 2) c.lineTo(n[i], n[i + 1]);
    c.closePath();
  }
  function egri(c, n) {                      /* yumuşak kapalı yol (bezier) */
    c.beginPath(); c.moveTo(n[0], n[1]);
    for (var i = 2; i < n.length; i += 6) {
      c.bezierCurveTo(n[i], n[i + 1], n[i + 2], n[i + 3], n[i + 4], n[i + 5]);
    }
    c.closePath();
  }
  function daire(c, x, y, r) { c.beginPath(); c.arc(x, y, r, 0, PI2); }
  function elips(c, x, y, a, b, d) {
    c.beginPath(); c.ellipse(x, y, a, b, d || 0, 0, PI2);
  }
  function hat(c, x0, y0, x1, y1) {
    c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke();
  }
  /** Bir resmi dikey dilimlere bölüp dalgalandırarak basar: balinanın
      ve köpekbalığının omurgası böyle oynuyor. */
  function dilimle(c, s, dilim, kayma, daralt) {
    var gen = s.w / dilim, px = s.t.width / dilim, x = -s.w / 2;
    for (var i = 0; i < dilim; i += 1) {
      var o = i / (dilim - 1), g = daralt ? gen * daralt(o) : gen;
      c.drawImage(s.t, i * px, 0, px, s.t.height,
                  x, -s.h / 2 + kayma(o), g + 0.6, s.h);
      x += g;
    }
  }

  /** İmleç bir noktaya ne kadar yakın: 1 tam üstünde, 0 `r` ve ötesi. */
  function yakinlik(x, y, r) {
    if (!fare.var_mi) return 0;
    var u = Math.hypot(x - fare.x, y - fare.y);
    return u >= r ? 0 : 1 - u / r;
  }

  /* ================= SAHNELER =================
   * Her sahne KENDİ dosyasında (`sahne-deniz.js`, ...). İndirilmesi tema
   * seçimine BAĞLI DEĞİL (`sahneleri_getir`: gizlilik sözü); kurulması
   * bağlı: seçilmeyen sahne hiçbir şey hesaplamaz. Dosya kendini
   * `OnkoSahne.ekle(ad, kurucu)` ile tanıtır; kurucu ortak aletleri (`ALET`) alır, şunları döndürür:
   *   kur(d)            manzarayı ve canlıları hazırlar
   *   ciz(c, d, s)      bir kare; `s` geçen saniye (hareket azaltılmışsa 0)
   *   tiklandi(d, x, y) tıklama (bağlantı ve düğmeler HARİÇ)
   *   tut / birak       basılı tutma (yalnız Moleküller)
   * `d` ortak bilgiyi taşır: w, h ölçü; sol/sag metin sütununun kenarları;
   * o = figür ölçeği; kay = kaydırma oranı; zaman = saniye; bant, sade.
   */
  var SAHNE = {}, KURUCU = {};
  var ALET = {
    sin: sin, cos: cos, abs: abs, sqrt: sqrt, enk: enk, enb: enb, PI2: PI2,
    fare: fare, sikistir: sikistir, kar: kar, yum: yum, rast: rast,
    tohum: tohum, hx: hx, rgb: rgb, karis: karis, ac: ac, koyult: koyult,
    tema_rengi: tema_rengi, dikey: dikey, yatay: yatay, yuvarlak: yuvarlak,
    damga: damga, bas: bas, isik: isik, gurultu: gurultu, doku: doku,
    dokula: dokula, yol: yol, egri: egri, daire: daire, elips: elips,
    hat: hat, dilimle: dilimle, yakinlik: yakinlik, ingilizce: ingilizce,
  };
  /* ================= tuval ve döngü ================= */

  function simdi() {
    return window.performance && performance.now ? performance.now() : Date.now();
  }

  /** Metin sütununu ÖLÇ, sahnenin nereye sığdığına karar ver. */
  function yerlesim() {
    var g = document.documentElement.clientWidth || window.innerWidth;
    var yari = 384;
    try {
      var k = document.querySelector(".kutu, .sarmal");
      var r = k && k.getBoundingClientRect();
      if (r && r.width > 0) yari = r.width / 2;
    } catch (e) { /* ölçülemezse 48rem varsayılır */ }
    return { w: g, yari: yari, bant: g / 2 - yari < 120 };
  }

  function tuvali_kur() {
    if (tuval) return;
    tuval = document.createElement("canvas");
    tuval.className = "onko-sahne";
    tuval.setAttribute("aria-hidden", "true");   /* ekran okuyucu görmesin */
    document.body.appendChild(tuval);
    cizgi = tuval.getContext("2d");
  }

  function tuvali_kaldir() {
    if (!tuval) return;
    if (tuval.parentNode) tuval.parentNode.removeChild(tuval);
    tuval = null; cizgi = null; durum = null;
  }

  /** Tuvalin piksel sayısı: ekran keskinliği, ama 3,2 milyon pikselden
      fazla değil (4K ekranda figür için fazlası boşa pil). */
  function piksel_ayarla() {
    var o = enk(window.devicePixelRatio || 1, 2);
    o = enk(o, sqrt(3.2e6 / (durum.w * durum.h))) * cozunurluk;
    tuval.width = Math.round(durum.w * o);
    tuval.height = Math.round(durum.h * o);
    durum.olcek = o;                    /* sahne kendi dönüşümünü yazacaksa */
    cizgi.setTransform(o, 0, 0, o, 0, 0);
    cizgi.lineCap = "round"; cizgi.lineJoin = "round";
  }

  function boyutla() {
    if (!tuval) return;
    var kok = document.documentElement, y = yerlesim();
    var h = y.bant ? Math.round(sikistir(170, 260, window.innerHeight * 0.3))
      : window.innerHeight;
    if (kok.getAttribute("data-sahne-yer") !== (y.bant ? "bant" : "kenar")) {
      kok.setAttribute("data-sahne-yer", y.bant ? "bant" : "kenar");
    }
    if (kok.style && kok.style.setProperty) {
      kok.style.setProperty("--sahne-yari", Math.ceil(y.yari) + "px");
      kok.style.setProperty("--sahne-bant", h + "px");
    }
    var eski = durum;
    durum = {
      w: y.w, h: h, bant: y.bant, sade: sade_kip(),
      sol: y.bant ? y.w * 0.46 : y.w / 2 - y.yari,
      sag: y.bant ? y.w * 0.54 : y.w / 2 + y.yari,
      kay: eski ? eski.kay : kay_hedef, zaman: eski ? eski.zaman : 20,
    };
    durum.kenar = durum.sol;             /* bir yandaki boşluğun eni */
    durum.o = y.bant ? h / 430
      : sikistir(0.55, 1.25, enk(durum.kenar / 300, h / 760));
    piksel_ayarla();
    if (SAHNE[sahne]) SAHNE[sahne].kur(durum);
  }

  function kaydirma_oku() {
    var e = document.documentElement;
    var boy = (e.scrollHeight || 0) - (window.innerHeight || 0);
    kay_hedef = boy > 40 ? sikistir(0, 1, (window.scrollY || 0) / boy) : 0;
  }

  function ciz(s) {
    var d = durum, c = cizgi;
    d.zaman += s;
    d.kay = d.bant ? 0 : s ? d.kay + (kay_hedef - d.kay) * enk(1, s * 4) : kay_hedef;
    fare.sx += ((fare.var_mi ? (fare.x / d.w - 0.5) : 0) - fare.sx) * enk(1, s * 3);
    fare.sy += ((fare.var_mi ? (fare.y / d.h - 0.5) : 0) - fare.sy) * enk(1, s * 3);
    c.globalAlpha = 1;
    c.globalCompositeOperation = "source-over";
    c.clearRect(0, 0, d.w, d.h);
    SAHNE[sahne].ciz(c, d, s);
    var son = Math.pow(0.02, s);          /* imleç hızı saniyede söner */
    fare.vx *= son; fare.vy *= son; fare.hiz *= son;
  }

  function kare(zaman) {
    istek = 0;
    if (!tuval || !SAHNE[sahne]) return;
    /* Şerit ekrandan çıktıysa çizmenin anlamı yok; kaydırma olayı
       geri gelince döngüyü yeniden başlatıyor. */
    if (durum.bant && (window.scrollY || 0) > durum.h + 20) return;
    istek = requestAnimationFrame(kare);
    /* Kareler arası 60 ms'yi aşıyorsa (saniyede 16'dan az) ekran kartı
       geride kalıyor; 250 ms üstü: sekme uyumuş, sayılmaz. */
    var ara = zaman - son_cagri; son_cagri = zaman;
    if (ara > 60 && ara < 250) yavas += 1;
    /* Boşta saniyede en çok 30 kare (33 ms), etkileşimde 60. */
    if (zaman - son_kare < (zaman - etkin < 2500 && agir < 24 ? 14 : 33)) return;
    var s = enk((zaman - son_kare) / 1000, 0.05);
    son_kare = zaman;
    var t0 = simdi();
    ciz(s);
    /* İki ayrı yavaşlık, iki ayrı çare. HESAP uzun sürüyorsa çözünürlük
       bir şey değiştirmez: kare sayısı 30'da tutulur. EKRAN KARTI geride
       kalıyorsa (yukarıdaki `ara`) çözünürlük düşer, en çok iki kez. */
    if (agir < 24) agir = simdi() - t0 > 13 ? agir + 1 : enb(0, agir - 0.4);
    yavas = enb(0, yavas - 0.4);
    if (yavas > 24 && cozunurluk > 0.6) {
      cozunurluk *= 0.75; yavas = 0; piksel_ayarla(); ciz(0);
    }
  }

  function basla() {
    if (istek || !tuval) return;
    if (azaltilmis()) { ciz(0); return; }   /* durağan: tek kare, döngü yok */
    son_kare = simdi();
    istek = requestAnimationFrame(kare);
  }

  function dur() {
    if (istek) { cancelAnimationFrame(istek); istek = 0; }
  }

  /* ================= sahne dosyalarını getir ================= */

  /* GİZLİLİK: dördü de HERKESE, HER ZAMAN aynı sırayla iniyor; hangi
     temanın seçili olduğuna BAKILMIYOR. Yalnız seçileni indirmek daha
     az bayt olurdu, ama o isteğin kendisi seçilen temayı sunucuya
     söylerdi. Sitenin sözü: "Tema seçimin yalnızca bu tarayıcıda,
     sunucuya gönderilmez." Bu dosya zaten ertelenmiş yükleniyor, yani
     sayfanın açılışı beklemiyor.
     Dosyalar bu betiğin YANINDA duruyor (`docs/` ya da `docs/egfr/`). */
  var YANIM = "";
  try {
    YANIM = (document.currentScript.src || "").replace(/[^/]*$/, "");
  } catch (e) { /* göreli adres kullanılır */ }
  function sahneleri_getir() {
    SAHNELI.forEach(function (ad) {
      var b = document.createElement("script");
      b.src = YANIM + "sahne-" + ad + ".js";
      b.async = false;
      /* Dosya yoksa (eski bir sayfa kopyası) sayfa SAHNESİZ kalır, tema
         renkleriyle çalışmaya devam eder. */
      b.onload = function () { if (tema() === ad) yenile(); };
      (document.head || document.body).appendChild(b);
    });
  }

  /* ================= sahneyi temaya göre aç/kapat ================= */

  function kapat() {
    dur(); tuvali_kaldir(); ipucunu_kaldir();
    sahne = "";
    document.documentElement.removeAttribute("data-sahne");
    document.documentElement.removeAttribute("data-sahne-yer");
  }

  function yenile() {
    var ad = tema(), kok = document.documentElement;
    if (!sahnesi_var(ad)) { kapat(); return; }
    if (!document.body) return;      /* betik erken geldiyse: DOM beklenir */
    if (!SAHNE[ad] && KURUCU[ad]) SAHNE[ad] = KURUCU[ad](ALET);
    if (!SAHNE[ad]) {                /* dosyası inince buraya dönülecek */
      if (sahne) kapat();
      return;
    }
    var degisti = sahne !== ad;
    sahne = ad;
    /* Yalnızca DEĞİŞİNCE yaz: süzgeçsiz bir izleyici (tarayıcı eklentisi)
       her yazmayı "tema değişti" sanıp sonsuz döngü kurabilir. */
    if (kok.getAttribute("data-sahne") !== ad) kok.setAttribute("data-sahne", ad);
    dur();
    kaydirma_oku();
    if (degisti) { tuvali_kaldir(); cozunurluk = 1; yavas = 0; agir = 0; }
    tuvali_kur();
    boyutla();
    basla();
    if (degisti && (elle || ad !== ilk_tema)) { elle = true; ipucu_goster(); }
  }

  function sahnesi_var(ad) { return SAHNELI.indexOf(ad) >= 0; }

  /* İPUCU: sahnenin neye tepki verdiğini kullanıcı bilemez. Tema ELLE
     seçilince bir cümle belirip kendiliğinden gidiyor; sayfa açılışında
     çıkmıyor (her seferinde görmek bıktırır). */
  var IPUCU = {
    deniz: ["Sayfayı kaydırdıkça dalarsın. Suya ya da bir canlıya tıkla.",
            "Scroll to dive deeper. Click the water or a creature."],
    yilbasi: ["Gökyüzüne tıkla: havai fişek. Evlere, ağaca ve kardan adama da.",
              "Click the sky for fireworks. Try the houses, tree and snowman."],
    molekul: ["Bir molekülü tut, döndür, fırlat. Boşluğa tıklarsan yenisi kurulur.",
              "Grab a molecule, spin it, throw it. Click empty space to build one."],
    gece: ["Yıldızların üstünde gez, takımyıldızlar belirsin. Tıkla: ejderha gelir.",
           "Move over the stars to reveal constellations. Click to call the dragon."],
  };
  var ipucu = null, ipucu_saat = 0, elle = false;

  function ipucunu_kaldir() {
    if (ipucu_saat) { clearTimeout(ipucu_saat); ipucu_saat = 0; }
    if (ipucu && ipucu.parentNode) ipucu.parentNode.removeChild(ipucu);
    ipucu = null;
  }
  function ipucu_goster() {
    ipucunu_kaldir();
    if (azaltilmis() || !IPUCU[sahne]) return;
    ipucu = document.createElement("p");
    ipucu.className = "sahne-ipucu";
    ipucu.setAttribute("role", "status");
    ipucu.textContent = IPUCU[sahne][ingilizce() ? 1 : 0];
    document.body.appendChild(ipucu);
    ipucu_saat = setTimeout(ipucunu_kaldir, 9000);
  }

  /* ================= olaylar ================= */

  function canlandir() {
    etkin = simdi();
    if (!istek && sahne && tuval && !document.hidden && !azaltilmis()) basla();
  }

  var olcu_bekle = 0;
  window.addEventListener("resize", function () {
    if (olcu_bekle) clearTimeout(olcu_bekle);
    olcu_bekle = setTimeout(function () {
      olcu_bekle = 0;
      if (!tuval) return;
      /* Telefonda adres çubuğu gizlenince yalnız yükseklik oynar ve
         şeridin bundan haberi olması gerekmez. */
      var y = yerlesim();
      if (durum && y.bant && durum.bant && y.w === durum.w) return;
      boyutla();
      if (azaltilmis()) ciz(0);
    }, 150);
  });

  document.addEventListener("visibilitychange", function () {
    /* Sekme gizliyken hiç kare çizilmez: "Kendi Colab'ında tara" sayfası
       saatlerce açık kalıyor. */
    if (document.hidden) dur();
    else if (sahne) basla();
  });

  window.addEventListener("scroll", function () {
    if (!sahne) return;
    kaydirma_oku();
    if (durum && durum.bant && (window.scrollY || 0) > durum.h + 20) return;
    canlandir();
  }, { passive: true });

  /** Ekran konumunu tuval konumuna çevir (şerit sayfayla kayıyor). */
  function konum(o) {
    return { x: o.clientX,
             y: o.clientY + (durum && durum.bant ? (window.scrollY || 0) : 0) };
  }

  window.addEventListener("mousemove", function (o) {
    if (!sahne || !durum) return;
    var k = konum(o);
    if (fare.var_mi) {
      fare.vx = kar(fare.vx, (k.x - fare.x) * 30, 0.35);
      fare.vy = kar(fare.vy, (k.y - fare.y) * 30, 0.35);
      fare.hiz = Math.hypot(fare.vx, fare.vy);
    }
    fare.x = k.x; fare.y = k.y;
    fare.var_mi = !durum.bant || k.y < durum.h + 40;
    if (fare.var_mi) canlandir();
  }, { passive: true });

  window.addEventListener("mouseout", function (o) {
    if (!o || !o.relatedTarget) fare.var_mi = false;
  });

  /* Düğme, bağlantı, form: sayfanın kendi işi. Sahne oraya karışmaz. */
  function sayfanin_isi(o) {
    var t = o.target;
    return !!(t && t.closest && t.closest(
      "a,button,input,select,textarea,label,summary,table,canvas,[role=tab],.poz-goruntu"));
  }

  var tutuldu = false, tut_yer = null;
  window.addEventListener("mousedown", function (o) {
    tutuldu = false;
    if (!sahne || !durum || azaltilmis() || o.button || !SAHNE[sahne].tut) return;
    /* Yalnız metin sütununun DIŞINDA: içeride metin seçmek isteniyor. */
    var t = o.target, k = konum(o);
    if (t && t !== document.body && t !== document.documentElement) return;
    if (SAHNE[sahne].tut(durum, k.x, k.y)) {
      tutuldu = true; tut_yer = k;
      if (o.preventDefault) o.preventDefault();
    }
  });
  window.addEventListener("mouseup", function () {
    if (!tutuldu || !durum || !SAHNE[sahne]) return;
    SAHNE[sahne].birak(durum);
    /* Sürükleme bittiğinde gelen tıklama yeni molekül kurmasın. */
    if (Math.hypot(fare.x - tut_yer.x, fare.y - tut_yer.y) < 6) tutuldu = false;
  });

  window.addEventListener("click", function (o) {
    if (!sahne || !durum || azaltilmis() || sayfanin_isi(o)) return;
    if (tutuldu) { tutuldu = false; return; }
    var k = konum(o);
    if (durum.bant && k.y > durum.h) return;
    canlandir();
    SAHNE[sahne].tiklandi(durum, k.x, k.y);
  }, { passive: true });

  /* Tema değişince sahne de değişsin. `tema.js`e dokunmadan: <html>
     üstündeki `data-tema` izleniyor; sahne, temanın eski bir kopyasıyla
     da çalışır. */
  try {
    new MutationObserver(yenile).observe(document.documentElement,
      { attributes: true, attributeFilter: ["data-tema"] });
  } catch (e) { /* eski tarayıcı: sahne yalnızca sayfa açılışında kurulur */ }

  /* "Hareketi azalt" ayarı sayfa açıkken de değişebilir. */
  try {
    var mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    var mqd = function () { dur(); basla(); };
    if (mq.addEventListener) mq.addEventListener("change", mqd);
    else if (mq.addListener) mq.addListener(mqd);
  } catch (e) { /* önemsiz */ }

  window.OnkoSahne = {
    ekle: function (ad, kurucu) { KURUCU[ad] = kurucu; },
    SAHNELI: SAHNELI, yenile: yenile, dur: dur, basla: basla,
    /* yalnız deneme ve ölçüm için: süreyi ileri sar, tek kare çiz */
    ilerlet: function (sn) {
      if (!tuval) return;
      kaydirma_oku();
      for (var i = 0; i < sn * 30; i += 1) ciz(1 / 30);
    } };

  /* İlk açılışta ipucu çıkmaz: kullanıcı temayı şimdi SEÇMEDİ, geçen
     sefer seçmişti. İlk elle değişiklikten sonra çıkabilir. */
  var ilk_tema = tema();
  function ac_sahneyi() { sahneleri_getir(); yenile(); }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ac_sahneyi);
  } else {
    ac_sahneyi();
  }
})();
