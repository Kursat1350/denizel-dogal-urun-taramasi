/* OnkoSilico — YILBAŞI SAHNESİ (A78).
 * `sahneler.js` bu dosyayı indirir ve tema seçilince kurar; ortak aletler
 * ondan gelir. Klasik betik; dışarıdan hiçbir şey inmez. */
window.OnkoSahne.ekle("yilbasi", function (A) {
  "use strict";
  const { sin, cos, abs, sqrt, enk, enb, PI2, fare, sikistir, kar, yum, rast,
          tohum, hx, rgb, karis, ac, koyult, tema_rengi, dikey, yatay,
          yuvarlak, damga, bas, isik, gurultu, doku, dokula, yol, egri, daire,
          elips, hat, dilimle, yakinlik, ingilizce } = A;
  const BEYAZ = [255, 255, 255];

  /* ---- KARLI KÖY GECESİ ---------------------------------------------
     Solda süslü çam, hediyeler ve zencefilli kurabiye; sağda kardan adam,
     fener ve GERÇEK SAATİ gösteren kule; arkada pencereleri yanan evler,
     gökte ay, geyikli kızak ve tıklayınca havai fişek. ---------------- */

  const RENK = ["#ff4d4d", "#ffd257", "#59e08a", "#5ab8ff", "#ff8fd0", "#ffffff"].map(hx);
  const FISEK = ["#ff5a5a", "#ffd257", "#6dffa8", "#6cc7ff", "#ff8fe0", "#c79bff", "#fff2c4"].map(hx);

  /** Çam dalı: gövdeye yüzlerce kez basılan ayrıntılı bir damga. */
  function _dal(koyu, orta, acik, kar_payi, n) {
    return damga(96, 52, 2, function (c) {
      const r = tohum(n);
      c.translate(4, 20);
      c.strokeStyle = "#3a2a1a"; c.lineWidth = 2;
      c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(50, 0, 86, 12); c.stroke();
      for (let i = 0; i < 130; i += 1) {
        const t = r(0.04, 1), x = 86 * t, y = 12 * t * t, yon = r() < 0.5 ? -1 : 1;
        const u = r(9, 19) * (1 - t * 0.45), a = yon * r(0.45, 1.05);
        c.strokeStyle = rgb(r() < 0.5 ? karis(koyu, orta, r()) : karis(orta, acik, r()));
        c.lineWidth = r(1, 1.9); hat(c, x, y, x + cos(a) * u, y + sin(a) * u);
      }
      for (let i = 0; i < kar_payi; i += 1) {
        const t = r(0.35, 1);
        c.fillStyle = rgb([240, 250, 255], r(0.55, 0.95));
        elips(c, 86 * t, 12 * t * t - r(2, 5), r(2, 6), r(1, 2.1), 0.2); c.fill();
      }
    });
  }

  function _agac_resmi(yuk) {
    const en = yuk * 0.72;
    return damga(yuk * 0.92, yuk, 1.5, function (c) {
      const r = tohum(5), k = [
        _dal(hx("#04241a"), hx("#0a3a28"), hx("#12523a"), 0, 1),
        _dal(hx("#0a3a28"), hx("#176a45"), hx("#2f9160"), 3, 2),
        _dal(hx("#0f4a32"), hx("#23855a"), hx("#5cc08a"), 9, 3)];
      c.translate(yuk * 0.46, 0);
      c.fillStyle = yatay(c, -yuk * 0.035, yuk * 0.035, [[0, "#2a1a0e"], [0.4, "#6b4526"], [1, "#22150b"]]);
      c.fillRect(-yuk * 0.035, yuk * 0.78, yuk * 0.07, yuk * 0.22);
      for (let kat = 11; kat >= 0; kat -= 1) {
        const t = kat / 11, y = yuk * (0.05 + t * 0.78), g = en * (0.05 + 0.43 * t);
        for (let i = 0; i < 16 + kat * 3; i += 1) {
          const u = r(-1, 1), ic = i < 7 + kat ? 0 : i < 12 + kat * 2 ? 1 : 2;
          c.save(); c.translate(u * g * 0.42, y + r(-8, 8) + (ic - 1) * yuk * 0.012);
          c.scale(u < 0 ? -1 : 1, 1);
          c.rotate(kar(1.25, 0.34, abs(u)) + r(-0.12, 0.12));
          const b = (g * 0.66 + yuk * 0.03) / 86 * (0.75 + abs(u) * 0.35);
          c.scale(b, b * kar(0.8, 1.05, abs(u))); bas(c, k[ic], -4, -20); c.restore();
        }
      }
    });
  }

  /** Ev: karlı çatı, ahşap iskelet, kapıda çelenk. Pencereler ayrı çizilir. */
  function _ev_resmi(duvar, n) {
    return damga(170, 160, 2, function (c) {
      c.translate(62, 146);
      const D = hx(duvar), r = tohum(n);
      c.fillStyle = "#4a3226"; c.fillRect(40, -110, 14, 34);
      c.fillStyle = "#6b4a38"; for (let i = 0; i < 9; i += 1) c.fillRect(40 + (i % 2) * 7, -108 + (i >> 1) * 7, 6, 5);
      c.fillStyle = "#f4faff"; elips(c, 47, -111, 10, 5); c.fill();
      c.fillStyle = dikey(c, -52, 0, [[0, rgb(koyult(D, 0.42))], [1, rgb(koyult(D, 0.62))]]); c.fillRect(36, -52, 54, 52);
      yol(c, [-38, 0, -38, -52, 0, -96, 38, -52, 38, 0]);
      c.fillStyle = dikey(c, -96, 0, [[0, rgb(ac(D, 0.12))], [1, rgb(koyult(D, 0.25))]]); c.fill();
      c.strokeStyle = "#3b2416"; c.lineWidth = 3.4;
      [[-37, -52, 37, -52], [-37, 0, -37, -52], [37, 0, 37, -52], [-37, -52, -12, 0], [37, -52, 12, 0], [0, -92, 0, -72], [-20, -52, -20, -70], [20, -52, 20, -70], [62, 0, 62, -50]].forEach(function (h) { hat(c, h[0], h[1], h[2], h[3]); });
      yol(c, [0, -100, 42, -100, 98, -50, 42, -50]); c.fillStyle = "#4a2f22"; c.fill();
      /* kalın kar: kenarı dalgalı */
      egri(c, [-4, -108, 14, -114, 34, -112, 46, -108, 64, -92, 84, -72, 101, -52, 100, -44, 94, -43, 90, -48, 84, -42, 78, -42, 72, -47,
               66, -41, 60, -41, 54, -46, 48, -42, 44, -44, 42, -48, 30, -66, 14, -86, 0, -100, -4, -102, -6, -106, -4, -108]);
      c.fillStyle = dikey(c, -112, -42, [[0, "#ffffff"], [0.5, "#dcebf6"], [1, "#9fbcd2"]]); c.fill();
      c.strokeStyle = "#eef7ff"; c.lineWidth = 8; c.beginPath(); c.moveTo(-46, -46); c.lineTo(0, -101); c.lineTo(42, -50); c.stroke();
      c.strokeStyle = "rgba(130,160,190,.6)"; c.lineWidth = 2; c.beginPath(); c.moveTo(-45, -42); c.lineTo(0, -95); c.lineTo(41, -46); c.stroke();
      c.fillStyle = "#e9f6ff";                             /* buz sarkıtları */
      for (let i = 0; i < 9; i += 1) { const x = 46 + i * 5.6, u = r(4, 11); yol(c, [x - 1.6, -44, x + 1.6, -44, x, -44 + u]); c.fill(); }
      c.fillStyle = "#5a2a1c"; egri(c, [-9, 0, -9, -18, -10, -28, 0, -28, 10, -28, 9, -18, 9, 0]); c.fill();
      c.strokeStyle = "#2c140c"; c.lineWidth = 1.4; c.stroke(); hat(c, 0, 0, 0, -27);
      c.strokeStyle = "#2f8f55"; c.lineWidth = 3.4; daire(c, 0, -17, 5); c.stroke();
      c.fillStyle = "#e23b3b"; daire(c, 0, -11.4, 2.2); c.fill();
      c.fillStyle = "#e9f3fb"; elips(c, 24, 2, 78, 7); c.fill();
    });
  }
  const PENCERE = [[-27, -40, 12, 15], [15, -40, 12, 15], [44, -36, 11, 15], [70, -36, 11, 15], [-5, -72, 10, 12]];
  function _pencereler(c, e, zaman, s) {
    c.save(); c.translate(e.x, e.y); c.scale(e.b, e.b);
    e.isik = kar(e.isik, e.acik ? 1 : 0.05, enk(1, s * 7));
    PENCERE.forEach(function (p, i) {
      const g = e.isik * (0.86 + 0.14 * sin(zaman * (1.3 + i * 0.4) + e.x + i * 9));
      c.fillStyle = "#1c2430"; c.fillRect(p[0], p[1], p[2], p[3]);
      c.globalAlpha = g; c.fillStyle = dikey(c, p[1], p[1] + p[3], [[0, "#fff3b8"], [1, "#ffab3d"]]); c.fillRect(p[0], p[1], p[2], p[3]); c.globalAlpha = 1;
      c.strokeStyle = "#3b2416"; c.lineWidth = 1.5; c.strokeRect(p[0], p[1], p[2], p[3]);
      hat(c, p[0] + p[2] / 2, p[1], p[0] + p[2] / 2, p[1] + p[3]); hat(c, p[0], p[1] + p[3] / 2, p[0] + p[2], p[1] + p[3] / 2);
      c.fillStyle = "#f4faff"; c.fillRect(p[0] - 1.5, p[1] + p[3], p[2] + 3, 2.2);
    });
    c.globalCompositeOperation = "lighter";
    PENCERE.forEach(function (p) { isik(c, p[0] + p[2] / 2, p[1] + p[3] / 2, 26, [255, 176, 74], e.isik * 0.5); });
    c.save(); c.translate(0, 6); c.scale(1, 0.25); isik(c, 10, 0, 86, [255, 170, 80], e.isik * 0.45); c.restore();
    /* saçakta minik ışıklar */
    for (let i = 0; i < 12; i += 1) {
      const t = i / 11, x = t < 0.5 ? kar(-42, 0, t * 2) : kar(0, 42, t * 2 - 1), y = t < 0.5 ? kar(-44, -93, t * 2) : kar(-93, -44, t * 2 - 1);
      isik(c, x, y, 6, RENK[i % 5], e.isik * (0.5 + 0.5 * sin(zaman * 2.4 + i * 1.9)));
    }
    c.restore();
  }

  /** Saat kulesi: kadran bilgisayarın saatini gösteriyor. */
  function _kule_ciz(c, k, zaman) {
    c.save(); c.translate(k.x, k.y); c.scale(k.b, k.b);
    if (!k.resim) {
      k.resim = damga(90, 250, 2, function (g) {
        g.translate(45, 244);
        g.fillStyle = yatay(g, -26, 26, [[0, "#8a7762"], [0.35, "#b9a486"], [1, "#54483c"]]); g.fillRect(-24, -160, 48, 160);
        const r = tohum(3);
        for (let y = -156; y < 0; y += 9) for (let x = -24; x < 24; x += 12) {
          g.fillStyle = rgb([60, 48, 38], r(0.05, 0.3)); g.fillRect(x + ((y / 9) & 1) * 6, y, 11, 8);
        }
        g.fillStyle = "#4a3a30"; g.fillRect(-29, -164, 58, 7); g.fillRect(-29, -104, 58, 6);
        yol(g, [-31, -164, 0, -232, 31, -164]); g.fillStyle = "#3a5348"; g.fill();
        egri(g, [-33, -162, -22, -186, -8, -218, 0, -236, 8, -218, 22, -186, 33, -162, 24, -170, 18, -158, 10, -168, 4, -158, -6, -160, -10, -170, -18, -156, -26, -160, -33, -162]);
        g.fillStyle = dikey(g, -236, -160, [[0, "#ffffff"], [1, "#a9c4d8"]]); g.fill();
        g.strokeStyle = "#f0c45a"; g.lineWidth = 2.4; hat(g, 0, -234, 0, -243);
        g.fillStyle = "#f4faff"; g.fillRect(-30, -168, 60, 5); g.fillRect(-30, -107, 60, 4);
        g.fillStyle = "#2a2018"; egri(g, [-8, -40, -8, -56, -6, -64, 0, -64, 6, -64, 8, -56, 8, -40]); g.fill();
      });
    }
    bas(c, k.resim, -45, -244);
    c.globalCompositeOperation = "lighter"; isik(c, 0, -134, 62, [255, 214, 130], 0.55); isik(c, 0, -52, 22, [255, 180, 80], 0.5); c.globalCompositeOperation = "source-over";
    c.fillStyle = "#fff6da"; daire(c, 0, -134, 20); c.fill(); c.strokeStyle = "#6b4a1e"; c.lineWidth = 3; c.stroke();
    const t = new Date(), dk = t.getMinutes() + t.getSeconds() / 60, sa = (t.getHours() % 12) + dk / 60;
    c.strokeStyle = "#3a2a18"; c.lineWidth = 1.4;
    for (let i = 0; i < 12; i += 1) { const a = i / 12 * PI2; hat(c, cos(a) * 15.5, -134 + sin(a) * 15.5, cos(a) * 17.6, -134 + sin(a) * 17.6); }
    const as = sa / 12 * PI2 - Math.PI / 2, ad = dk / 60 * PI2 - Math.PI / 2;
    c.lineWidth = 3; hat(c, 0, -134, cos(as) * 9, -134 + sin(as) * 9); c.lineWidth = 2; hat(c, 0, -134, cos(ad) * 14.5, -134 + sin(ad) * 14.5);
    c.restore();
  }

  function _hediye_ciz(c, g, s) {
    g.ac = enb(0, g.ac - s * 0.45); g.zipla = enb(0, g.zipla - s * 2.2);
    const b = g.boy, y = g.y - sin(g.zipla * Math.PI) * 26, R = hx(g.renk[0]), K = hx(g.renk[1]);
    c.save(); c.translate(g.x, y); c.rotate(sin(g.zipla * 9) * 0.1 * g.zipla); c.scale(b / 50, b / 50);
    c.fillStyle = yatay(c, -25, 25, [[0, rgb(ac(R, 0.18))], [0.7, rgb(R)], [1, rgb(koyult(R, 0.35))]]); c.fillRect(-25, -38, 50, 38);
    c.fillStyle = rgb(ac(R, 0.35), 0.5);
    for (let i = 0; i < 12; i += 1) { daire(c, -20 + (i * 17) % 42, -34 + (i * 11) % 32, 1.8); c.fill(); }
    c.fillStyle = yatay(c, -5, 5, [[0, rgb(ac(K, 0.4))], [1, rgb(koyult(K, 0.15))]]); c.fillRect(-5, -38, 10, 38);
    c.globalCompositeOperation = "lighter"; isik(c, 0, -40, 70, K, yum(0, 0.5, g.ac)); c.globalCompositeOperation = "source-over";
    c.save(); c.translate(-27, -38); c.rotate(-yum(0, 0.4, g.ac) * 1.15);
    c.fillStyle = rgb(ac(R, 0.12)); c.fillRect(0, -10, 54, 11); c.fillStyle = rgb(K); c.fillRect(22, -10, 10, 11);
    [-1, 1].forEach(function (j) {
      egri(c, [27, -10, 27 + j * 6, -26, 27 + j * 22, -28, 27 + j * 21, -17, 27 + j * 20, -9, 27 + j * 8, -9, 27, -10]);
      c.fillStyle = rgb(j < 0 ? ac(K, 0.25) : K); c.fill(); c.strokeStyle = rgb(koyult(K, 0.35)); c.lineWidth = 1; c.stroke();
    });
    c.fillStyle = "rgba(244,250,255,.9)"; elips(c, 10, -11, 9, 3); c.fill();
    c.restore(); c.restore();
  }

  /** Zencefilli kurabiye: yaklaşınca el sallar ve göz kırpar. */
  function _kurabiye_ciz(c, k, s, zaman) {
    const g = yakinlik(k.x, k.y - 40 * k.b, 190);
    k.sel = kar(k.sel, g > 0 || k.sevinc > 0 ? 1 : 0, enk(1, s * 5)); k.sevinc = enb(0, k.sevinc - s);
    k.faz += s * (2 + k.sel * 9);
    const zip = k.sevinc > 0 ? abs(sin(zaman * 9)) * 16 : 0, a = k.sel * (1.5 + sin(k.faz) * 0.45);
    c.save(); c.translate(k.x, k.y - zip); c.scale(k.b, k.b); c.rotate(sin(k.faz * 0.5) * 0.04);
    const H = [[0, "#d98a45"], [0.6, "#b5652a"], [1, "#7e3f15"]];
    function uzuv(x, y, aci, u, kl) {
      c.save(); c.translate(x, y); c.rotate(aci);
      c.fillStyle = yuvarlak(c, 0, u * 0.5, 0, u, H); egri(c, [-kl, 0, -kl * 1.1, u * 0.5, -kl * 1.25, u, 0, u, kl * 1.25, u, kl * 1.1, u * 0.5, kl, 0]); c.fill();
      c.strokeStyle = "#fff7ea"; c.lineWidth = 2; c.beginPath();
      for (let i = 0; i <= 8; i += 1) c.lineTo(-kl + i * kl / 4, u * 0.78 + (i % 2 ? -2.4 : 2.4)); c.stroke(); c.restore();
    }
    uzuv(-9, -26, 0.22, 27, 8); uzuv(9, -26, -0.22, 27, 8);
    uzuv(-15, -50, 1.15, 25, 7); uzuv(15, -50, -1.15 - a, 25, 7);
    egri(c, [-17, -52, -20, -40, -19, -26, -15, -20, -6, -17, 6, -17, 15, -20, 19, -26, 20, -40, 17, -52, 8, -60, -8, -60, -17, -52]);
    c.fillStyle = yuvarlak(c, 0, -40, 0, 27, H, -5, -8); c.fill();
    daire(c, 0, -73, 21); c.fillStyle = yuvarlak(c, 0, -73, 0, 23, H, -6, -8); c.fill();
    c.strokeStyle = "#fff7ea"; c.lineWidth = 2; c.beginPath(); c.arc(0, -73, 17.5, 3.5, 5.9); c.stroke();
    c.fillStyle = "#fff"; daire(c, -7, -76, 3.6); c.fill();
    c.fillStyle = "#24130a"; const bx = sikistir(-1.4, 1.4, (fare.x - k.x) * 0.02); daire(c, -7 + bx * k.sel, -76, 2.2); c.fill();
    if (k.sel > 0.5 && sin(zaman * 1.7) > 0.72) { c.strokeStyle = "#24130a"; c.lineWidth = 2; c.beginPath(); c.arc(7, -75, 3.4, 3.4, 6); c.stroke(); }
    else { c.fillStyle = "#fff"; daire(c, 7, -76, 3.6); c.fill(); c.fillStyle = "#24130a"; daire(c, 7 + bx * k.sel, -76, 2.2); c.fill(); }
    c.fillStyle = "rgba(255,120,120,.6)"; daire(c, -12, -69, 3.4); c.fill(); daire(c, 12, -69, 3.4); c.fill();
    c.strokeStyle = "#fff7ea"; c.lineWidth = 2.2; c.beginPath(); c.arc(0, -72, 8, 0.4, 2.74); c.stroke();
    c.fillStyle = "#e23b3b"; yol(c, [0, -55, -9, -60, -9, -50]); c.fill(); yol(c, [0, -55, 9, -60, 9, -50]); c.fill(); daire(c, 0, -55, 2.6); c.fill();
    ["#59e08a", "#ffd257", "#ff4d4d"].forEach(function (r, i) { c.fillStyle = r; daire(c, 0, -46 + i * 9, 2.8); c.fill(); c.fillStyle = "rgba(255,255,255,.8)"; daire(c, -0.9, -47 + i * 9, 0.9); c.fill(); });
    c.restore();
  }

  /** Kardan adam: gözleriyle izler; tıklayınca şapkasını atıp selam verir. */
  function _kardan_adam(c, k, s, zaman) {
    k.selam = enb(0, k.selam - s * 0.7);
    const q = sin(yum(0, 1, k.selam) * Math.PI);
    c.save(); c.translate(k.x, k.y); c.scale(k.b, k.b);
    c.fillStyle = "rgba(20,50,80,.28)"; elips(c, 10, 2, 62, 11); c.fill();
    function top(x, y, r0) {
      daire(c, x, y, r0); c.fillStyle = yuvarlak(c, x, y, 0, r0, [[0, "#ffffff"], [0.55, "#e6f1fa"], [0.88, "#a9c4dc"], [1, "#c9b9a4"]], -r0 * 0.3, -r0 * 0.4); c.fill();
    }
    c.strokeStyle = "#5a3a20"; c.lineWidth = 4.4;
    [-1, 1].forEach(function (j) {
      c.save(); c.translate(j * 30, -84); c.scale(j, 1); c.rotate(-0.35 - (j > 0 ? q * 0.9 : 0) + sin(zaman * 1.4 + j) * 0.05);
      hat(c, 0, 0, 40, -8); c.lineWidth = 3; hat(c, 28, -6, 38, -20); hat(c, 32, -7, 44, 2);
      c.fillStyle = "#d63a3a"; daire(c, 42, -9, 7); c.fill(); elips(c, 38, -14, 3, 5, 0.5); c.fill(); c.restore(); c.lineWidth = 4.4;
    });
    top(0, -34, 40); top(0, -88, 30);
    c.fillStyle = "#23282e"; [-98, -84, -70].forEach(function (y) { daire(c, 2, y, 3.2); c.fill(); });
    const bx = fare.var_mi ? sikistir(-1, 1, (fare.x - k.x) / 260) : sin(zaman * 0.4) * 0.5, by = fare.var_mi ? sikistir(-1, 1, (fare.y - k.y + 120 * k.b) / 260) : 0;
    c.save(); c.translate(0, -108); c.rotate(bx * 0.09); c.translate(0, 108);
    top(0, -130, 23);
    [-8, 8].forEach(function (x) { c.fillStyle = "#1c2126"; daire(c, x + bx * 3, -135 + by * 2, 3.4); c.fill(); c.fillStyle = "#fff"; daire(c, x + bx * 3 + 1, -136 + by * 2, 1.1); c.fill(); });
    c.fillStyle = yatay(c, 0, 26, [[0, "#ffb05a"], [1, "#e8641c"]]); yol(c, [bx * 5, -131, bx * 5 + 24 * (bx < -0.2 ? -1 : 1), -125 + by * 3, bx * 5, -124]); c.fill();
    c.fillStyle = "#23282e"; for (let i = 0; i < 6; i += 1) { const a = 0.5 + i * 0.42; daire(c, bx * 3 + cos(a) * 12, -128 + sin(a) * (10 + q * 3), 1.5); c.fill(); }
    c.save(); c.translate(-2 + q * 14, -148 - q * 34); c.rotate(-0.12 + q * 0.9);
    c.fillStyle = yatay(c, -18, 18, [[0, "#3b4149"], [0.4, "#20242a"], [1, "#0c0e11"]]);
    c.fillRect(-16, -32, 32, 32); elips(c, 0, 0, 27, 5.5); c.fill(); elips(c, 0, -32, 16, 4); c.fill();
    c.fillStyle = "#c22f2f"; c.fillRect(-16.5, -11, 33, 8); c.fillStyle = "#2f9a57"; elips(c, 9, -10, 7, 3, 0.6); c.fill(); elips(c, 15, -12, 7, 3, -0.5); c.fill(); c.fillStyle = "#ff5a5a"; daire(c, 12, -8, 2.4); c.fill();
    c.fillStyle = "#f4faff"; elips(c, -3, -34, 12, 3.2); c.fill(); c.restore(); c.restore();
    /* atkı: ucu rüzgârda */
    c.strokeStyle = "#c22f2f"; c.lineWidth = 11; c.beginPath(); c.moveTo(-19, -112); c.quadraticCurveTo(0, -102, 19, -112); c.stroke();
    c.beginPath(); c.moveTo(14, -108);
    for (let i = 1; i < 9; i += 1) c.lineTo(14 + i * 6, -106 + i * 3.4 + sin(zaman * 3.4 - i * 0.8) * i * 1.2);
    c.stroke(); c.strokeStyle = "#ffe9c9"; c.lineWidth = 2.6; c.setLineDash && c.setLineDash([3, 9]); c.stroke(); c.setLineDash && c.setLineDash([]);
    c.restore();
  }

  function _fener_ciz(c, f, zaman) {
    c.save(); c.translate(f.x, f.y); c.scale(f.b, f.b);
    c.fillStyle = yatay(c, -4, 4, [[0, "#3e4a50"], [0.4, "#7a8a90"], [1, "#1c2428"]]); c.fillRect(-3, -150, 6, 150); c.fillRect(-9, -12, 18, 12); c.fillRect(-6, -126, 12, 4);
    c.fillStyle = "#20282c"; yol(c, [-13, -178, 13, -178, 9, -150, -9, -150]); c.fill();
    const p = 0.9 + 0.1 * sin(zaman * 7) * sin(zaman * 3.1);
    c.fillStyle = "#ffe9a8"; yol(c, [-10, -176, 10, -176, 7, -152, -7, -152]); c.fill();
    c.fillStyle = "#20282c"; yol(c, [-15, -178, 0, -194, 15, -178]); c.fill(); c.fillStyle = "#f4faff"; egri(c, [-15, -178, -10, -192, 10, -192, 15, -178, 6, -183, -6, -183, -15, -178]); c.fill();
    c.globalCompositeOperation = "lighter"; isik(c, 0, -164, 150, [255, 190, 96], 0.62 * p); isik(c, 0, -164, 34, [255, 236, 180], p);
    c.translate(0, 4); c.scale(1, 0.22); isik(c, 0, 0, 130, [255, 180, 90], 0.6 * p); c.restore();
  }

  /* -- geyikli kızak -- */
  function _geyik(c, faz, kizil) {
    const G = hx("#9a6236");
    c.strokeStyle = rgb(koyult(G, 0.35)); c.lineWidth = 4;
    [[-20, 0], [-14, 2.6], [16, 1.3], [22, 3.9]].forEach(function (b) {
      const a = sin(faz + b[1]) * 0.75, dx = sin(a) * 13, bk = enb(0, cos(faz + b[1])) * 9;
      c.beginPath(); c.moveTo(b[0], 6); c.lineTo(b[0] + dx, 18); c.lineTo(b[0] + dx * 1.5 - bk, 31 - bk * 0.6); c.stroke();
    });
    egri(c, [-28, -4, -26, -15, -8, -13, 6, -13, 18, -14, 24, -20, 28, -30, 33, -31, 36, -26, 34, -14, 30, 0, 26, 10, 10, 13, -12, 12, -26, 12, -29, 4, -28, -4]);
    c.fillStyle = dikey(c, -28, 13, [[0, rgb(ac(G, 0.25))], [0.6, rgb(G)], [1, "#e6cfae"]]); c.fill();
    egri(c, [26, -30, 28, -40, 38, -42, 44, -36, 52, -32, 54, -27, 50, -24, 42, -22, 32, -22, 26, -30]); c.fillStyle = rgb(ac(G, 0.12)); c.fill();
    c.fillStyle = rgb(koyult(G, 0.2)); elips(c, 27, -39, 6, 2.6, -0.6); c.fill();
    c.fillStyle = "#fff"; elips(c, -29, -8, 5, 3.4, 0.6); c.fill();
    c.fillStyle = "#140c06"; daire(c, 39, -34, 1.8); c.fill();
    c.strokeStyle = "#e8d3a8"; c.lineWidth = 2.6;
    [[0, 0], [4, 2]].forEach(function (k) {
      c.beginPath(); c.moveTo(33 + k[0], -40 + k[1]); c.quadraticCurveTo(24 + k[0], -54, 32 + k[0], -66); c.stroke();
      hat(c, 28 + k[0], -52, 20 + k[0], -58); hat(c, 28 + k[0], -57, 38 + k[0], -63); hat(c, 29 + k[0], -46, 38 + k[0], -52);
    });
    c.strokeStyle = "#d63a3a"; c.lineWidth = 3.4; hat(c, 22, -18, 32, -8); c.beginPath(); c.moveTo(4, -13); c.quadraticCurveTo(8, 0, 4, 13); c.stroke();
    c.fillStyle = "#ffd257"; daire(c, 28, -10, 2.4); c.fill(); daire(c, 6, 1, 2.2); c.fill();
    c.fillStyle = kizil ? "#ff3b3b" : "#24140c"; daire(c, 53, -29, kizil ? 3.8 : 2.4); c.fill();
    if (kizil) { c.globalCompositeOperation = "lighter"; isik(c, 53, -29, 34, [255, 60, 50], 0.95); c.globalCompositeOperation = "source-over"; }
  }
  function _kizak_ciz(c, z, zaman) {
    c.save(); c.translate(z.x, z.y); c.rotate(z.egim); c.scale(z.b, z.b);
    c.strokeStyle = "#e9c46a"; c.lineWidth = 1.5; c.beginPath(); c.moveTo(56, -4); c.quadraticCurveTo(150, 14, 304, -14); c.stroke();
    for (let i = 0; i < 3; i += 1) { c.save(); c.translate(120 + i * 78, sin(zaman * 5 + i * 1.3) * 5 - i * 3); _geyik(c, zaman * 9 + i * 1.4, i === 2); c.restore(); }
    c.strokeStyle = "#ffd257"; c.lineWidth = 4;              /* altın kızak ayağı */
    c.beginPath(); c.moveTo(-58, 28); c.lineTo(46, 28); c.bezierCurveTo(74, 28, 76, 2, 60, 0); c.stroke(); hat(c, -36, 28, -32, 14); hat(c, 24, 28, 22, 14);
    c.fillStyle = "#7a4a22"; egri(c, [-46, -16, -58, -52, -30, -64, -18, -50, -6, -40, -10, -20, -14, -12]); c.fill();   /* çuval */
    [["#59b8ff", -44, -58], ["#59e08a", -30, -66], ["#ffd257", -20, -54]].forEach(function (h) { c.fillStyle = h[0]; c.fillRect(h[1], h[2], 13, 13); c.fillStyle = "#fff"; c.fillRect(h[1] + 5, h[2], 3, 13); });
    c.fillStyle = "#c9242b"; egri(c, [-4, -12, -8, -40, 6, -48, 18, -46, 32, -44, 34, -26, 34, -10]); c.fill();          /* Noel Baba */
    c.fillStyle = "#1b1410"; c.fillRect(0, -20, 34, 5); c.fillStyle = "#ffd257"; c.fillRect(20, -21, 7, 7);
    c.fillStyle = "#f3c6a0"; daire(c, 20, -54, 9); c.fill();
    c.fillStyle = "#fff"; egri(c, [11, -54, 12, -40, 22, -34, 28, -40, 33, -46, 31, -52, 28, -52, 22, -50, 16, -50, 11, -54]); c.fill();
    c.fillStyle = "#c9242b"; egri(c, [10, -59, 12, -72, 24, -74, 30, -60, 20, -64, 0, -68, -4, -56, -6, -64, 2, -74, 10, -59]); c.fill();
    c.strokeStyle = "#fff"; c.lineWidth = 4.4; hat(c, 11, -60, 29, -60); c.fillStyle = "#fff"; daire(c, -4, -56, 3.6); c.fill();
    c.fillStyle = "#1b1410"; daire(c, 24, -55, 1.3); c.fill();
    c.save(); c.translate(28, -40); c.rotate(-0.9 + sin(zaman * 6) * 0.3); c.strokeStyle = "#c9242b"; c.lineWidth = 8; hat(c, 0, 0, 18, -2); c.fillStyle = "#fff"; daire(c, 21, -2, 5); c.fill(); c.restore();
    egri(c, [-62, -26, -60, 4, -52, 16, -34, 16, 0, 17, 40, 18, 54, 12, 64, 4, 62, -16, 50, -20, 44, -8, 30, -6, 8, -6, -30, -6, -40, -10, -44, -30, -52, -38, -62, -36, -62, -26]);
    c.fillStyle = dikey(c, -36, 18, [[0, "#ff6a5a"], [0.4, "#c9242b"], [1, "#6d0f16"]]); c.fill(); c.strokeStyle = "#ffd257"; c.lineWidth = 2.4; c.stroke();
    c.beginPath(); c.moveTo(-46, 4); c.bezierCurveTo(-20, -6, 0, 14, 30, 2); c.stroke();
    c.restore();
  }

  /* -- havai fişek -- */
  function _patlat(d, x, y, tur, renk) {
    const p = [], n = d.sade ? 60 : 120, o = d.bant ? 0.5 : enb(0.75, d.o);
    const R = renk || FISEK[Math.floor(rast(0, FISEK.length))];
    if (tur === "yil") {
      const t = new Date(), yil = String(t.getMonth() > 5 ? t.getFullYear() + 1 : t.getFullYear());
      const gn = enk(d.bant ? d.w * 0.4 : d.kenar * 0.84, 300);
      try {                               /* rakamlar noktalara ayrılıyor */
        const s = damga(gn, gn * 0.42, 1, function (c) { c.font = "800 " + gn * 0.42 + "px system-ui, sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = "#fff"; c.fillText(yil, gn / 2, gn * 0.22, gn); });
        const v = s.t.getContext("2d").getImageData(0, 0, s.t.width, s.t.height), a = enb(4, gn / 48);
        for (let j = 0; j < s.t.height; j += a) for (let i = 0; i < s.t.width; i += a) {
          if (v.data[((j | 0) * s.t.width + (i | 0)) * 4 + 3] > 120) p.push({ x: 0, y: 0, hx: i - gn / 2, hy: j - gn * 0.21, f: rast(0, 6) });
        }
      } catch (e) { /* okunamazsa sıradan bir fişek patlar */ }
      if (p.length) { d.fisek.push({ x: x, y: y, t: 0, u: 3.6, tur: "yil", renk: FISEK[1], p: p }); d.flas = { r: FISEK[1], a: 1 }; return; }
    }
    for (let i = 0; i < n; i += 1) {
      let a = rast(0, PI2), h = 210 * o * sqrt(rast(0.02, 1));
      if (tur === "halka") { a = i / n * PI2; h = 200 * o * (i % 2 ? 1 : 0.58); }
      if (tur === "yildiz") { a = i / n * PI2; h = 220 * o * (0.45 + 0.55 * Math.pow(abs(cos(a * 2.5)), 1.4)); }
      p.push({ x: 0, y: 0, vx: cos(a) * h, vy: sin(a) * h, f: rast(0, 6) });
    }
    d.fisek.push({ x: x, y: y, t: 0, u: tur === "salkim" ? 3 : 1.9, tur: tur, renk: tur === "salkim" ? [255, 200, 96] : R, iki: tur === "top" ? FISEK[Math.floor(rast(0, 7))] : null, p: p });
    d.flas = { r: R, a: 0.85 };
  }
  function _fisekleri_ciz(c, d, s) {
    c.globalCompositeOperation = "lighter";
    for (let i = d.roket.length - 1; i >= 0; i -= 1) {
      const r = d.roket[i]; r.t += s / r.u;
      const t = enk(1, r.t), e = 1 - (1 - t) * (1 - t), x = kar(r.x0, r.x1, e) + sin(t * 9) * 3, y = kar(r.y0, r.y1, e);
      isik(c, x, y, 16, [255, 214, 140], 0.95);
      if (s) d.kivilcim.push({ x: x, y: y, vx: rast(-12, 12), vy: rast(20, 70), t: 0, u: rast(0.3, 0.8), r: 5, renk: [255, 180, 90] });
      if (t >= 1) { d.roket.splice(i, 1); _patlat(d, r.x1, r.y1, r.tur); }
    }
    for (let i = d.fisek.length - 1; i >= 0; i -= 1) {
      const f = d.fisek[i]; f.t += s; const q = f.t / f.u;
      if (q >= 1) { d.fisek.splice(i, 1); continue; }
      if (f.t < 0.25) isik(c, f.x, f.y, 170 * d.o, f.renk, 1 - f.t * 4);
      const son = f.tur === "yil" ? 1 - yum(0.7, 1, q) : 1 - yum(0.45, 1, q), sal = f.tur === "salkim";
      [0, 1].forEach(function (tek) {
        c.beginPath();
        for (let j = tek; j < f.p.length; j += 2) {
          const p = f.p[j];
          if (f.tur === "yil") {
            const e = 1 - Math.pow(1 - enk(1, f.t / 0.7), 3), dus = enb(0, f.t - 2.4);
            p.x = p.hx * e; p.y = p.hy * e + dus * dus * 60 * (1 + sin(p.f));
            const tt = 1 + 0.6 * sin(f.t * 9 + p.f); c.moveTo(f.x + p.x, f.y + p.y); c.lineTo(f.x + p.x + tt, f.y + p.y + tt); continue;
          }
          const sur = Math.pow(sal ? 0.3 : 0.16, s);
          p.vx *= sur; p.vy = p.vy * sur + (sal ? 46 : 58) * s; p.x += p.vx * s; p.y += p.vy * s;
          if (q > 0.5 && sin(f.t * 17 + p.f * 9) < -0.2) continue;      /* sonda çıtırdama */
          const iz = sal ? 0.34 : 0.13; c.moveTo(f.x + p.x, f.y + p.y); c.lineTo(f.x + p.x - p.vx * iz, f.y + p.y - p.vy * iz);
        }
        const R = tek && f.iki ? f.iki : f.renk;
        c.strokeStyle = rgb(R, 0.42 * son); c.lineWidth = f.tur === "yil" ? 8 : 5.5; c.stroke();
        c.strokeStyle = rgb(ac(R, 0.6), son); c.lineWidth = f.tur === "yil" ? 3 : 1.9; c.stroke();
      });
    }
    for (let i = d.kivilcim.length - 1; i >= 0; i -= 1) {
      const k = d.kivilcim[i]; k.t += s; if (k.t > k.u) { d.kivilcim.splice(i, 1); continue; }
      k.x += k.vx * s; k.y += k.vy * s; k.vy += (k.g || 0) * s; isik(c, k.x, k.y, k.r, k.renk, 1 - k.t / k.u);
    }
    c.globalCompositeOperation = "source-over";
  }

  /** Altı kollu kar tanesi; her biri başka. */
  function _tane(n) {
    return damga(48, 48, 1.5, function (c) {
      const r = tohum(n), kol = [r(0.3, 0.5), r(0.55, 0.75), r(0.8, 0.95)], u = [r(4, 9), r(4, 9), r(2, 5)];
      c.translate(24, 24); c.strokeStyle = "rgba(240,250,255,.95)"; c.lineWidth = 1.6;
      for (let i = 0; i < 6; i += 1) {
        c.rotate(PI2 / 6); hat(c, 0, 0, 0, -21);
        kol.forEach(function (k, j) { hat(c, 0, -21 * k, u[j], -21 * k - u[j] * 0.7); hat(c, 0, -21 * k, -u[j], -21 * k - u[j] * 0.7); });
      }
      c.beginPath(); for (let i = 0; i <= 6; i += 1) c.lineTo(cos(i / 6 * PI2) * 5, sin(i / 6 * PI2) * 5); c.stroke();
    });
  }

  return {
    kur: function (d) {
      const o = d.o, h = d.h, w = d.w, B = d.bant, r = tohum(12);
      const yer = d.yer = h - (B ? 26 : 74 * o);
      d.tepe = gurultu(6);
      const kum = d.kum = function (x) { return (d.tepe(x / (B ? 130 : 240), 2, 3) - 0.5) * 60 * o; };

      /* GÖK ve DAĞLAR: tek resim */
      d.gok = damga(w + 40, h, 1, function (c, W) {
        c.fillStyle = dikey(c, 0, yer, [[0, "#050f1c"], [0.32, "#0b2636"], [0.6, "#1c4a55"], [0.82, "#5f7a68"], [1, "#dba05c"]]); c.fillRect(0, 0, W, h);
        for (let i = 0; i < (B ? 90 : 260); i += 1) { c.fillStyle = rgb([255, 250, 230], r(0.2, 0.9)); const b = r(0.5, 1.7); c.fillRect(r(0, W), r(0, h * 0.62), b, b); }
      });
      const tas = doku(256, 46, 9, 14);
      d.dag = [0, 1].map(function (q) {
        const boy = h * (q ? 0.34 : 0.46), g = gurultu(40 + q);
        return damga(w + 60, boy, 1, function (c, W) {
          c.beginPath(); c.moveTo(0, boy);
          for (let x = 0; x <= W; x += 6) c.lineTo(x, boy * (1 - Math.pow(g(x / (q ? 150 : 230) / enb(0.5, o), 7, 5), 1.25) * 1.25));
          c.lineTo(W, boy); c.closePath();
          c.fillStyle = dikey(c, 0, boy, q ? [[0, "#dceaf2"], [0.5, "#6f97a6"], [1, "#2b5a5e"]] : [[0, "#a9c6d2"], [0.6, "#4f7f8c"], [1, "#8f9a78"]]); c.fill();
          dokula(c, tas, q ? 0.95 : 0.6);
        });
      });
      d.ay = { x: B ? w * 0.7 : d.sag + d.kenar * 0.6, y: h * (B ? 0.26 : 0.17), r: (B ? 24 : 44) * enb(0.8, o) };
      d.ay_resmi = damga(120, 120, 1.5, function (c) {
        daire(c, 60, 60, 56); c.fillStyle = yuvarlak(c, 60, 60, 0, 58, [[0, "#fffdf0"], [0.7, "#ffeec2"], [1, "#e0c58e"]], -14, -14); c.fill();
        dokula(c, doku(128, 30, 3.4, 8), 0.4);
        c.save(); c.clip(); [[44, 40, 15], [70, 52, 19], [52, 74, 12], [80, 78, 9], [34, 62, 8]].forEach(function (k) { c.fillStyle = yuvarlak(c, k[0], k[1], 0, k[2], [[0, "rgba(176,150,104,.5)"], [1, "rgba(176,150,104,0)"]]); c.fillRect(0, 0, 120, 120); }); c.restore();
      });

      /* ORMAN ŞERİDİ: uzak çamlar, sisin içinde */
      d.orman = damga(w + 60, h * 0.26, 1, function (c, W, yuk) {
        for (let q = 0; q < 2; q += 1) for (let x = r(0, 12); x < W; x += r(9, 22) * enb(0.6, o)) {
          const b = r(28, 74) * enb(0.45, o) * (q ? 1 : 0.8), y = yuk - (q ? 0 : 20 * o);
          c.fillStyle = q ? "#17423c" : "#3f6f66";
          for (let k = 0; k < 4; k += 1) { const g = b * (0.12 + k * 0.075); yol(c, [x, y - b + k * b * 0.2, x - g, y - b * 0.62 + k * b * 0.2, x + g, y - b * 0.62 + k * b * 0.2]); c.fill(); }
          c.fillStyle = "rgba(226,240,248,.6)"; yol(c, [x, y - b, x - b * 0.07, y - b * 0.8, x + b * 0.04, y - b * 0.82]); c.fill();
        }
        c.globalCompositeOperation = "source-atop"; c.fillStyle = dikey(c, 0, yuk, [[0.3, "rgba(200,170,120,0)"], [1, "rgba(216,176,120,.55)"]]); c.fillRect(0, 0, W, yuk);
      });

      /* EVLER, KULE */
      const EV = d.ev_resmi || (d.ev_resmi = [["#c9774a", 1], ["#b8a07a", 2], ["#8f4a42", 3]].map(function (k) { return _ev_resmi(k[0], k[1]); }));
      const bb = (B ? 0.62 : 0.98) * o * (B ? 1.5 : 1), kk = d.kenar;
      d.ev = (B ? [[0.4, -17, 0.8], [0.55, -13, 0.95], [0.7, -16, 0.8]]
        : [[kk * 0.8 / w, -52 * o, 0.78], [kk * 0.12 / w, -66 * o, 0.7], [(d.sag + kk * 0.2) / w, -48 * o, 0.92], [(d.sag + kk * 0.83) / w, -60 * o, 0.8]]).map(function (k, i) {
        return { x: k[0] * w, y: yer + kum(k[0] * w) + k[1], b: bb * k[2] * 1.12, resim: EV[(i + 1) % 3], acik: true, isik: 1, duman: r(0, 5) };
      });
      const kx = B ? w * 0.63 : d.sag + kk * 0.54;
      d.kule = { x: kx, y: yer + kum(kx) - (B ? 20 : 58 * o), b: (B ? 0.42 : 0.86 * o), resim: d.kule && d.kule.resim };

      /* ÖN KAR: tepecikler */
      d.on = damga(w + 40, h - yer + 90 * o, 1, function (c, W, yuk) {
        [[-44, "#b9d3e4", "#7f9fb8", 3], [0, "#f7fcff", "#a9c6da", 0]].forEach(function (k) {
          c.beginPath(); c.moveTo(0, yuk);
          for (let x = 0; x <= W + 6; x += 6) c.lineTo(x, 90 * o + k[0] * o + kum(x - 20 + k[3] * 90));
          c.lineTo(W, yuk); c.closePath(); c.fillStyle = dikey(c, 30 * o, yuk, [[0, k[1]], [1, k[2]]]); c.fill();
        });
        for (let i = 0; i < W / 9; i += 1) { c.fillStyle = "rgba(255,255,255,.9)"; const x = r(0, W); c.fillRect(x, 96 * o + kum(x - 20) + r(0, yuk - 100 * o), 1.4, 1.4); }
      });

      /* ÇAM, süsleri ve ışıkları */
      const ay_ = B ? h * 0.86 : enk(h * 0.66, d.kenar * 1.42), ax = B ? w * 0.13 : d.kenar * 0.44;
      d.agac = { x: ax, y: yer + kum(ax) + 12 * o, yuk: ay_, resim: _agac_resmi(ay_), isik: [], sus: [] };
      for (let k = 1; k < 7; k += 1) {
        const t = k / 7, gy = ay_ * (0.06 + t * 0.8), g = ay_ * 0.72 * (0.04 + 0.4 * t);
        const adet = Math.round((4 + k * 3) * (d.sade ? 0.7 : 1));
        for (let i = 0; i <= adet; i += 1) { const u = i / adet * 2 - 1; d.agac.isik.push({ x: u * g, y: gy + (1 - u * u) * ay_ * 0.055 - ay_ * 0.02, r: (k + i) % 5 }); }
        for (let i = 0; i < 1 + (k >> 1); i += 1) { const u = (i + 0.5) / (1 + (k >> 1)) * 2 - 1 + r(-0.12, 0.12); d.agac.sus.push({ x: u * g * 0.8, y: gy + ay_ * 0.045, r: (k * 2 + i) % 5, a: 0, v: 0, b: ay_ * r(0.02, 0.028) }); }
      }
      const HR = [["#d63a3a", "#ffd257"], ["#2f8a5a", "#ff8f8f"], ["#3a6fd6", "#fff2c4"]];
      d.hediye = [-0.25, -0.04, 0.17].map(function (u, i) { const x = ax + u * ay_ * 0.8; return { x: x, y: yer + kum(x) + (20 + (i % 2) * 10) * o, boy: [44, 34, 40][i] * (B ? 0.55 : o), renk: HR[i], ac: 0, zipla: 0 }; });
      const cx = B ? w * 0.27 : d.kenar * 0.8, sx = B ? w * 0.88 : d.sag + d.kenar * 0.64, fx = B ? w * 0.78 : d.sag + d.kenar * 0.3;
      d.kurabiye = { x: cx, y: yer + kum(cx) + 34 * o, b: (B ? 0.52 : 0.92 * o), sel: 0, faz: 0, sevinc: 0 };
      d.adam = { x: sx, y: yer + kum(sx) + 30 * o, b: (B ? 0.62 : 1.02 * o), selam: 0 };
      d.fener = { x: fx, y: yer + kum(fx) + 14 * o, b: (B ? 0.55 : 1 * o) };

      d.tane = d.tane || [1, 2, 3, 4].map(_tane);
      d.kar_ = [];
      for (let i = 0; i < (d.sade ? 90 : 210); i += 1) { const z = Math.pow(r(), 2); d.kar_.push({ x: r(0, w), y: r(0, h), z: z, f: r(0, 6), a: r(0, 6), t: Math.floor(r(0, 4)) }); }
      d.fisek = []; d.roket = []; d.kivilcim = []; d.flas = { r: BEYAZ, a: 0 }; d.sayac = 0;
      d.kizak = null; d.kizak_bekle = 2.5; d.kendi = 6; d.ruzgar = 0; d.duman = [];
    },

    roket: function (d, x, y, tur) {
      d.roket.push({ x0: x + rast(-40, 40), y0: d.yer, x1: x, y1: y, t: 0, u: rast(0.55, 0.8), tur: tur });
    },

    ciz: function (c, d, s) {
      const z = d.zaman, w = d.w, h = d.h, o = d.o, p = fare.sx, ky = d.kay * 34;
      bas(c, d.gok, -20 - p * 4, 0);
      /* AY ve halesi */
      const a = d.ay, ax = a.x - p * 8, ay = a.y + ky * 0.5;
      c.globalCompositeOperation = "lighter"; isik(c, ax, ay, a.r * 5.2, [255, 226, 160], 0.55); isik(c, ax, ay, a.r * 2.2, [255, 240, 200], 0.5); c.globalCompositeOperation = "source-over";
      c.drawImage(d.ay_resmi.t, ax - a.r * 1.07, ay - a.r * 1.07, a.r * 2.14, a.r * 2.14);
      bas(c, d.dag[0], -30 - p * 10, d.yer - d.dag[0].h * 0.96 - ky * 0.2);
      _fisekleri_ciz(c, d, s);
      this.kizagi_isle(c, d, s);
      bas(c, d.dag[1], -30 - p * 18, d.yer - d.dag[1].h * 0.86 - ky * 0.35);
      bas(c, d.orman, -30 - p * 24, d.yer - d.orman.h - 18 * o - ky * 0.5);
      c.save(); c.translate(-p * 30, -ky * 0.7);
      bas(c, d.on, -20, d.yer - 90 * o - 38 * o);              /* evlerin durduğu yamaç */
      _kule_ciz(c, d.kule, z);
      d.ev.forEach(function (e) {
        c.save(); c.translate(e.x, e.y); c.scale(e.b, e.b); bas(c, e.resim, -62, -146); c.restore();
        _pencereler(c, e, z, s);
        e.duman -= s; if (e.duman < 0 && e.isik > 0.4) { e.duman = 0.55; d.duman.push({ x: e.x + 47 * e.b, y: e.y - 116 * e.b, t: 0, b: e.b }); }
      });
      for (let i = d.duman.length - 1; i >= 0; i -= 1) {
        const q = d.duman[i]; q.t += s; if (q.t > 4.5) { d.duman.splice(i, 1); continue; }
        q.x += (8 + d.ruzgar * 0.12) * s * q.b; q.y -= 17 * s * q.b; isik(c, q.x + sin(q.t * 2) * 4, q.y, (10 + q.t * 11) * q.b, [206, 218, 226], 0.32 * (1 - q.t / 4.5));
      }
      c.restore();

      c.save(); c.translate(-p * 48, -ky);
      bas(c, d.on, -20, d.yer - 90 * o);
      if (ky > 0) { c.fillStyle = "#a9c6da"; c.fillRect(-40, h - 1, w + 80, ky + 2); }
      /* patlayan fişek karı kendi rengine boyuyor */
      d.flas.a = enb(0, d.flas.a - s * 1.1);
      if (d.flas.a > 0.01) {
        c.globalCompositeOperation = "lighter"; c.globalAlpha = d.flas.a;
        c.fillStyle = dikey(c, d.yer - 90 * o, h, [[0, rgb(d.flas.r, 0)], [0.5, rgb(d.flas.r, 0.3)], [1, rgb(d.flas.r, 0.2)]]); c.fillRect(-40, d.yer - 90 * o, w + 80, h - d.yer + 90 * o + ky);
        c.globalAlpha = 1; c.globalCompositeOperation = "source-over";
      }
      this.agaci_ciz(c, d, s);
      _fener_ciz(c, d.fener, z);
      _kardan_adam(c, d.adam, s, z);
      _kurabiye_ciz(c, d.kurabiye, s, z);
      d.hediye.forEach(function (g) { _hediye_ciz(c, g, s); });
      c.restore();

      /* üstte ampul dizisi; imlecin geçtiği yerde parlar */
      const pay = d.bant ? 90 : 128;
      for (let x0 = -20; x0 < w; x0 += pay) {
        const orta = !d.bant && x0 > d.sol && x0 + pay < d.sag;
        c.strokeStyle = "#17241c"; c.lineWidth = 2; c.beginPath(); c.moveTo(x0, 5); c.quadraticCurveTo(x0 + pay / 2, 44, x0 + pay, 5); c.stroke();
        for (let k = 1; k < 6; k += 1) {
          const t = k / 6, x = x0 + pay * t, y = 5 + 78 * t * (1 - t), R = RENK[(k + Math.round(x0 / pay) * 2 + 40) % 5];
          const g = enb(yakinlik(x, y, 120), 0.45 + 0.4 * sin(z * 2.2 + x * 0.05));
          c.save(); c.translate(x, y); c.rotate(sin(z * 1.4 + x) * 0.14 + d.ruzgar * 0.002);
          c.fillStyle = "#2c3a30"; c.fillRect(-2, 0, 4, 5); c.fillStyle = rgb(karis(R, BEYAZ, g * 0.45)); egri(c, [-3.4, 5, -6, 11, -4, 17, 0, 19, 4, 17, 6, 11, 3.4, 5]); c.fill();
          c.globalCompositeOperation = "lighter"; if (!orta) isik(c, 0, 11, 26, R, g * 0.85); c.restore();
        }
      }

      /* KAR: üç uzaklık; imleç rüzgâr oluyor */
      d.ruzgar = kar(d.ruzgar, sikistir(-420, 420, fare.vx * 0.5) + sin(z * 0.23) * 22, enk(1, s * 2));
      c.fillStyle = "#f4faff";
      for (let i = 0; i < d.kar_.length; i += 1) {
        const q = d.kar_[i], hz = 24 + q.z * 78;
        q.y += hz * s; q.x += (sin(z * 0.8 + q.f) * 14 + d.ruzgar * (0.3 + q.z)) * s; q.a += s * (0.4 + q.z);
        const g = yakinlik(q.x, q.y, 100); if (g > 0) { const u = Math.hypot(q.x - fare.x, q.y - fare.y) || 1; q.x += (q.x - fare.x) / u * g * 160 * s; q.y += (q.y - fare.y) / u * g * 160 * s; }
        if (q.y > h + 14) { q.y = -14; q.x = rast(0, w); } if (q.x > w + 14) q.x -= w + 28; else if (q.x < -14) q.x += w + 28;
        if (!d.bant && q.x > d.sol + 20 && q.x < d.sag - 20 && i % 3) continue;      /* metnin arkasında seyrek */
        if (q.z > 0.34) { const b = 7 + q.z * 19; c.globalAlpha = 0.5 + q.z * 0.5; c.save(); c.translate(q.x, q.y); c.rotate(q.a); c.drawImage(d.tane[q.t].t, -b / 2, -b / 2, b, b); c.restore(); }
        else { c.globalAlpha = 0.45 + q.z; const b = 1.2 + q.z * 6; daire(c, q.x, q.y, b * 0.7); c.fill(); }
      }
      c.globalAlpha = 1;

      /* kimse dokunmasa da uzakta arada bir fişek */
      d.kendi -= s; if (d.kendi < 0) { d.kendi = rast(7, 15); const sag = Math.random() < 0.5; this.roket(d, sag ? rast(d.sag + d.kenar * 0.25, w * 0.96) : rast(w * 0.04, d.sol * 0.75), h * rast(0.14, 0.4), ["top", "salkim", "halka"][Math.floor(rast(0, 3))]); }
    },

    agaci_ciz: function (c, d, s) {
      const g = d.agac, z = d.zaman, yuk = g.yuk;
      c.save(); c.translate(g.x, g.y - yuk);
      c.fillStyle = "rgba(20,50,80,.3)"; elips(c, 8, yuk - 4, yuk * 0.3, yuk * 0.035); c.fill();
      c.globalCompositeOperation = "lighter"; isik(c, 0, yuk * 0.55, yuk * 0.62, [255, 190, 100], 0.26); c.globalCompositeOperation = "source-over";
      bas(c, g.resim, -g.resim.w / 2, 0);
      const mx = fare.x - g.x + fare.sx * 48, my = fare.y - g.y + yuk;
      g.sus.forEach(function (q) {                        /* süsler: imleç değince sallanır */
        const u = Math.hypot(q.x - mx, q.y + q.b * 2 - my);
        if (fare.var_mi && u < 60) q.v += sikistir(-9, 9, fare.vx * 0.02) * s * 6;
        q.v += -q.a * 40 * s; q.v *= 1 - s * 1.4; q.a = sikistir(-1.2, 1.2, q.a + q.v * s);
        const R = RENK[q.r]; c.save(); c.translate(q.x, q.y); c.rotate(q.a); c.strokeStyle = "#e9c46a"; c.lineWidth = 1; hat(c, 0, 0, 0, q.b);
        c.fillStyle = "#e9c46a"; c.fillRect(-q.b * 0.25, q.b * 0.8, q.b * 0.5, q.b * 0.4);
        daire(c, 0, q.b * 2, q.b); c.fillStyle = yuvarlak(c, 0, q.b * 2, 0, q.b, [[0, rgb(ac(R, 0.75))], [0.35, rgb(R)], [1, rgb(koyult(R, 0.6))]], -q.b * 0.35, -q.b * 0.4); c.fill();
        c.strokeStyle = rgb(ac(R, 0.6), 0.7); c.lineWidth = q.b * 0.14; c.beginPath(); c.ellipse(0, q.b * 2, q.b * 0.96, q.b * 0.3, 0, 0.1, 3); c.stroke(); c.restore();
      });
      c.globalCompositeOperation = "lighter";
      g.isik.forEach(function (q, i) {
        const y = fare.var_mi ? enb(0, 1 - Math.hypot(q.x - mx, q.y - my) / 90) : 0, a = enb(y, 0.4 + 0.6 * enb(0, sin(z * 1.7 + i * 2.4)));
        isik(c, q.x, q.y, yuk * (0.034 + y * 0.03), RENK[q.r], a);
      });
      /* tepedeki yıldız */
      const b = yuk * 0.05, d2 = 0.85 + 0.15 * sin(z * 2.4); isik(c, 0, yuk * 0.035, b * 5, [255, 214, 110], 0.85 * d2);
      c.globalCompositeOperation = "source-over"; c.save(); c.translate(0, yuk * 0.035); c.rotate(sin(z * 0.8) * 0.08); c.beginPath();
      for (let i = 0; i < 10; i += 1) { const q = i % 2 ? b * 0.42 : b, t = i / 10 * PI2 - Math.PI / 2; c.lineTo(cos(t) * q, sin(t) * q); }
      c.closePath(); c.fillStyle = yuvarlak(c, 0, 0, 0, b, [[0, "#fffbe0"], [0.6, "#ffd257"], [1, "#e09a1e"]]); c.fill(); c.restore(); c.restore();
    },

    kizagi_isle: function (c, d, s) {
      let k = d.kizak;
      if (!k) {
        d.kizak_bekle -= s; if (d.kizak_bekle > 0) return;
        const b = d.bant ? 0.42 : 0.7 * enb(0.7, d.o); k = d.kizak = { x: -330 * b, y0: d.h * rast(0.2, 0.36), b: b, y: 0, egim: 0, armagan: 1.5 };
      }
      const v = d.bant ? 80 : k.x > d.sol && k.x < d.sag - 200 ? 420 : 130, t = k.x / d.w;
      k.x += v * s; k.y = k.y0 - sin(t * Math.PI) * d.h * 0.09 + sin(d.zaman * 1.4) * 5; k.egim = -cos(t * Math.PI) * 0.12;
      if (k.x > d.w + 90) { d.kizak = null; d.kizak_bekle = rast(9, 20); return; }
      if (s && d.kivilcim.length < 220) for (let i = 0; i < 2; i += 1) d.kivilcim.push({ x: k.x - 50 * k.b, y: k.y + 24 * k.b + rast(-6, 6), vx: rast(-40, 0), vy: rast(-10, 34), g: 20, t: 0, u: rast(0.8, 2.2), r: rast(4, 11) * enb(0.6, k.b), renk: Math.random() < 0.5 ? [255, 214, 120] : [255, 240, 210] });
      _kizak_ciz(c, k, d.zaman);
    },

    tiklandi: function (d, x, y) {
      const o = enb(0.6, d.o), me = this, k = d.kurabiye, a = d.adam, g = d.agac, px = x + fare.sx * 48;
      const kutu = d.hediye.find(function (q) { return abs(q.x - px) < q.boy * 0.7 && y < q.y + 8 && y > q.y - q.boy * 1.2; });
      if (kutu) {
        kutu.ac = 1; kutu.zipla = 1;
        for (let i = 0; i < 46; i += 1) d.kivilcim.push({ x: x, y: kutu.y - kutu.boy, vx: rast(-130, 130), vy: rast(-330, -90), g: 360, t: 0, u: rast(0.9, 1.8), r: rast(5, 11), renk: RENK[i % 5] });
        return;
      }
      if (abs(k.x - px) < 34 * k.b && y > k.y - 100 * k.b && y < k.y + 8) { k.sevinc = 2.2; return; }
      if (abs(a.x - px) < 48 * a.b && y > a.y - 185 * a.b && y < a.y + 8) { a.selam = 1; return; }
      const ev = d.ev.find(function (e) { return px > e.x - 44 * e.b && px < e.x + 96 * e.b && y > e.y - 112 * e.b && y < e.y + 4; });
      if (ev) { ev.acik = !ev.acik; return; }
      if (abs(g.x - px) < g.yuk * 0.3 && y > g.y - g.yuk && y < g.y) {
        g.sus.forEach(function (q) { q.v += rast(-7, 7); });
        for (let i = 0; i < 40; i += 1) d.kivilcim.push({ x: g.x + rast(-0.25, 0.25) * g.yuk, y: g.y - rast(0.1, 0.8) * g.yuk, vx: rast(-20, 20), vy: rast(10, 60), g: 50, t: 0, u: rast(0.8, 1.8), r: rast(4, 9), renk: [235, 246, 255] });
        return;
      }
      /* gökyüzü: fişek. Metnin üstüne tıklanırsa en yakın boşlukta patlar. */
      if (!d.bant && x > d.sol - 60 && x < d.sag + 60) x = x < d.w / 2 ? d.sol * 0.55 : d.sag + d.kenar * 0.45;
      d.sayac += 1; y = enk(y, d.yer - 150 * o);
      const TUR = ["top", "yil", "salkim", "halka", "yildiz", "top"];
      if (TUR[(d.sayac - 1) % 6] === "yil" && !d.bant) { x = x < d.w / 2 ? d.sol * 0.46 : d.sag + d.kenar * 0.54; y = d.h * 0.36; }
      me.roket(d, x, enb(50 * o, y), TUR[(d.sayac - 1) % 6]);
      if (d.sayac % 3 === 0) me.roket(d, x + rast(-70, 70) * o, enb(40, y + rast(-60, 60) * o), "top");
    },
  };
});
