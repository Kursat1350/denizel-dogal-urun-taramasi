/* OnkoSilico — GECE GÖKYÜZÜ SAHNESİ (A78).
 * `sahneler.js` bu dosyayı indirir ve tema seçilince kurar; ortak aletler
 * ondan gelir. Klasik betik; dışarıdan hiçbir şey inmez. */
window.OnkoSahne.ekle("gece", function (A) {
  "use strict";
  const { sin, cos, abs, sqrt, enk, enb, PI2, fare, sikistir, kar, yum, rast,
          tohum, hx, rgb, karis, ac, koyult, tema_rengi, dikey, yatay,
          yuvarlak, damga, bas, isik, gurultu, doku, dokula, yol, egri, daire,
          elips, hat, dilimle, yakinlik, ingilizce } = A;
  const BEYAZ = [255, 255, 255];

  /* ---- GECE GÖKYÜZÜ --------------------------------------------------
     Takımyıldızlar gerçek: yıldızların yeri sağ açıklık / dik açıklık
     (J2000). Ay BUGÜNÜN evresinde. Ejderha özgün: yıldız tozundan, kızıl
     kanatlı; tıklanan yere dalıp plazma atıyor ve orada bir yıldız
     bırakıyor. Bırakılan yıldızlar birleşip ziyaretçinin kendi
     takımyıldızı oluyor. Kuzey ışığı ve teleskop imleci izliyor. ------ */

  /* ad, İngilizce ad, yıldızlar "sağ açıklık(saat) dik açıklık(derece) parlaklık", çizgiler */
  const TAKIM = {
    buyukayi: ["Büyük Ayı", "Ursa Major", "11.062 61.75 3;11.031 56.38 2;11.897 53.69 2;12.257 57.03 1;12.9 55.96 3;13.399 54.93 2;13.792 49.31 3", "0 1 2 3 0;3 4 5 6"],
    kralice: ["Kraliçe", "Cassiopeia", "0.153 59.15 2;0.675 56.54 3;0.945 60.72 3;1.43 60.24 2;1.907 63.67 1", "0 1 2 3 4"],
    avci: ["Avcı", "Orion", "5.919 7.41 4;5.242 -8.2 4;5.419 6.35 3;5.533 -0.3 2;5.604 -1.2 3;5.679 -1.94 3;5.796 -9.67 2;5.585 9.93 1", "0 7 2 3 1 6 5 0;3 4 5"],
    kugu: ["Kuğu", "Cygnus", "20.69 45.28 4;20.371 40.26 3;20.77 33.97 2;19.75 45.13 2;19.512 27.96 2;19.938 35.08 1", "0 1 5 4;2 1 3"],
    calgi: ["Çalgı", "Lyra", "18.616 38.78 4;18.835 33.36 2;18.982 32.69 2;18.908 36.9 1;18.746 37.61 1", "0 4 1 2 3 4"],
    aslan: ["Aslan", "Leo", "10.139 11.97 4;10.122 16.76 1;10.333 19.84 3;10.278 23.42 1;9.879 26.01 1;9.764 23.77 2;11.235 20.52 2;11.237 15.43 1;11.818 14.57 3", "0 1 2 3 4 5;2 6 8 7 0;6 7"],
    akrep: ["Akrep", "Scorpius", "16.49 -26.43 4;16.091 -19.81 2;16.006 -22.62 2;15.981 -26.11 2;16.353 -25.59 1;16.598 -28.22 2;16.836 -34.29 2;16.864 -38.05 1;16.91 -42.36 1;17.203 -43.24 1;17.622 -43 2;17.793 -40.13 1;17.708 -39.03 2;17.56 -37.1 3", "1 2 3;2 4 0 5 6 7 8 9 10 11 12 13"],
    yengec: ["Yengeç", "Cancer", "8.975 11.86 1;8.275 9.19 2;8.745 18.15 2;8.721 21.47 1;8.778 28.76 1", "4 3 2 0;2 1"],
    ejderha: ["Ejderha", "Draco", "17.943 51.49 3;17.507 52.3 3;17.538 55.18 1;17.892 56.87 1;19.209 67.66 2;19.803 70.27 1;18.351 72.73 1;17.146 65.71 2;16.4 61.51 3;16.031 58.57 1;15.416 58.97 2;14.073 64.38 1;12.558 69.79 1;11.523 69.33 1", "0 1 2 3 0;3 4 5 6 7 8 9 10 11 12 13"],
  };
  /** Gök küresinden düzleme (stereografik); doğu solda, kuzey yukarıda. */
  function _duzle(ad) {
    const T = TAKIM[ad], rd = Math.PI / 180;
    const y = T[2].split(";").map(function (s) { const p = s.split(" ").map(Number); return { a: p[0] * 15 * rd, d: p[1] * rd, m: p[2] }; });
    let X = 0, Y = 0, Z = 0; y.forEach(function (p) { X += cos(p.d) * cos(p.a); Y += cos(p.d) * sin(p.a); Z += sin(p.d); });
    const a0 = Math.atan2(Y, X), d0 = Math.atan2(Z, Math.hypot(X, Y));
    let r = 0; y.forEach(function (p) {
      const k = 2 / (1 + sin(d0) * sin(p.d) + cos(d0) * cos(p.d) * cos(p.a - a0));
      p.x = -k * cos(p.d) * sin(p.a - a0); p.y = -k * (cos(d0) * sin(p.d) - sin(d0) * cos(p.d) * cos(p.a - a0)); r = enb(r, Math.hypot(p.x, p.y));
    });
    y.forEach(function (p) { p.x /= r; p.y /= r; });
    const c = []; T[3].split(";").forEach(function (s) { const n = s.split(" ").map(Number); for (let i = 1; i < n.length; i += 1) c.push([n[i - 1], n[i]]); });
    return { y: y, c: c };
  }
  const TAYF = ["#ffffff", "#bcd3ff", "#fff0c9", "#ffc9a0", "#a9c6ff"].map(hx);

  /** Ayın bugünkü evresi: 0 yeni ay, 0,5 dolunay. */
  function _evre() { const g = (Date.now() / 864e5 - 10962.7597) / 29.530588853; return g - Math.floor(g); }
  function _ay_resmi(evre) {
    return damga(160, 160, 1.5, function (c) {
      const r = 72, m = 80, t = tohum(9);
      c.save(); daire(c, m, m, r); c.clip();
      c.fillStyle = yuvarlak(c, m, m, 0, r, [[0, "#fffef6"], [0.75, "#ece6d2"], [1, "#b9b6b0"]], -16, -16); c.fillRect(0, 0, 160, 160);
      [[58, 52, 24], [86, 46, 16], [100, 70, 19], [50, 84, 22], [66, 108, 15], [112, 100, 12], [84, 78, 10]].forEach(function (k) { c.fillStyle = yuvarlak(c, k[0], k[1], 0, k[2], [[0, "rgba(120,124,146,.62)"], [0.7, "rgba(130,132,150,.4)"], [1, "rgba(130,132,150,0)"]]); c.fillRect(0, 0, 160, 160); });
      for (let i = 0; i < 46; i += 1) { const x = t(14, 146), y = t(14, 146), b = t(1.4, 6); c.strokeStyle = "rgba(90,92,110,.4)"; c.lineWidth = 1; daire(c, x, y, b); c.stroke(); c.strokeStyle = "rgba(255,255,255,.7)"; c.beginPath(); c.arc(x, y, b, 0.4, 2.6); c.stroke(); }
      c.strokeStyle = "rgba(255,255,255,.4)"; c.lineWidth = 1.2; for (let i = 0; i < 14; i += 1) { const a = i / 14 * PI2; hat(c, 76 + cos(a) * 4, 124 + sin(a) * 4, 76 + cos(a) * t(12, 30), 124 + sin(a) * t(12, 30)); }
      /* gölge: karanlık yarım daire + gölge çizgisinin elipsi */
      const k = cos(evre * PI2), sag = evre < 0.5;             /* büyüyen ay sağdan aydınlanır */
      c.fillStyle = "rgba(9,14,36,.93)"; c.beginPath(); c.arc(m, m, r + 2, -Math.PI / 2, Math.PI / 2, sag);
      c.ellipse(m, m, abs(k) * (r + 2), r + 2, 0, Math.PI / 2, -Math.PI / 2, sag ? k > 0 : k < 0); c.fill(); c.restore();
    });
  }

  /* ---- EJDERHA -------------------------------------------------------
     Omurgası bir zincir: baş nereye giderse gövde ve kuyruk izliyor. */
  const EN = [6, 6.5, 7.5, 9, 11.5, 14, 15.5, 16, 15.5, 14, 12.5, 11, 9.8, 8.8, 7.9, 7.1, 6.3, 5.6, 4.9, 4.2, 3.6, 3, 2.5, 2, 1.6, 1.2];
  function _kanat(c, e, uz, faz) {
    const S = e.p[6], T = e.p[8], b = e.b;
    let fx = S.x - T.x, fy = S.y - T.y; const u = Math.hypot(fx, fy) || 1; fx /= u; fy /= u;
    let ux = fy, uy = -fx; if (uy > 0) { ux = -ux; uy = -uy; }              /* yukarı */
    if (abs(uy) < 0.3) { uy = -0.3; }
    const v = sin(faz), k = kar(-0.55, 1.15, (v + 1) / 2) * (uz ? 0.92 : 1), ac_ = 0.75 + 0.25 * cos(faz), B = b * (uz ? 0.86 : 1);
    function N(i, g) { return [S.x + (fx * i * ac_ + ux * g * k) * B, S.y + (fy * i * ac_ + uy * g * k) * B]; }
    const dirsek = N(10, 44), bilek = N(34, 92), uc = [N(4, 158), N(-48, 138), N(-86, 100), N(-104, 54)], kok = e.p[12], mor = uz ? 0.5 : 0;
    c.beginPath(); c.moveTo(S.x, S.y); c.quadraticCurveTo(dirsek[0], dirsek[1], bilek[0], bilek[1]); c.quadraticCurveTo(kar(bilek[0], uc[0][0], 0.5) + fx * 12 * B, kar(bilek[1], uc[0][1], 0.5) + fy * 12 * B, uc[0][0], uc[0][1]);
    for (let i = 1; i < 4; i += 1) { const o = uc[i - 1], q = uc[i]; c.quadraticCurveTo(kar((o[0] + q[0]) / 2, bilek[0], 0.3), kar((o[1] + q[1]) / 2, bilek[1], 0.3), q[0], q[1]); }
    c.quadraticCurveTo(kar((uc[3][0] + kok.x) / 2, S.x, 0.3), kar((uc[3][1] + kok.y) / 2, S.y, 0.3), kok.x, kok.y); c.closePath();
    const g = c.createRadialGradient(S.x, S.y, 8 * B, S.x, S.y, 165 * B);
    [[0, [46, 20, 74]], [0.45, [128, 24, 66]], [0.8, [214, 44, 62]], [1, [255, 128, 96]]].forEach(function (q) { g.addColorStop(q[0], rgb(koyult(q[1], mor), uz ? 0.82 : 0.9)); });
    c.fillStyle = g; c.fill(); c.strokeStyle = rgb(koyult([255, 150, 120], mor), 0.85); c.lineWidth = 1.3 * B; c.stroke();
    c.strokeStyle = rgb(koyult([176, 150, 255], mor * 0.8)); uc.forEach(function (q, i) { c.lineWidth = (2.6 - i * 0.35) * B; c.beginPath(); c.moveTo(bilek[0], bilek[1]); c.quadraticCurveTo(kar(bilek[0], q[0], 0.5) + ux * 6 * B, kar(bilek[1], q[1], 0.5) + uy * 6 * B, q[0], q[1]); c.stroke(); });
    c.lineWidth = 5.4 * B; c.beginPath(); c.moveTo(S.x, S.y); c.quadraticCurveTo(dirsek[0], dirsek[1], bilek[0], bilek[1]); c.stroke();
    c.fillStyle = "#ffd98a"; const pn = [bilek[0] + fx * 13 * B + ux * 5 * B, bilek[1] + fy * 13 * B + uy * 5 * B]; yol(c, [bilek[0] - 3 * B, bilek[1], pn[0], pn[1], bilek[0] + 3 * B, bilek[1] + 4 * B]); c.fill();
    if (!uz) { c.globalCompositeOperation = "lighter"; [dirsek, bilek].concat(uc).forEach(function (q, i) { isik(c, q[0], q[1], (i < 2 ? 13 : 10) * B, [255, 220, 170], 0.9); }); c.globalCompositeOperation = "source-over"; }
  }
  function _ejder_ciz(c, e, zaman) {
    const p = e.p, b = e.b, n = p.length;
    c.save(); c.lineCap = "round"; c.lineJoin = "round";
    c.globalCompositeOperation = "lighter"; isik(c, p[7].x, p[7].y, 150 * b, [140, 90, 255], 0.38); c.globalCompositeOperation = "source-over";
    _kanat(c, e, true, e.faz - 0.35);
    /* kenarlar */
    const L = [], R = [], ust = [];
    for (let i = 0; i < n; i += 1) {
      const a = p[enb(0, i - 1)], q = p[enk(n - 1, i + 1)], x = a.x - q.x, y = a.y - q.y, u = Math.hypot(x, y) || 1, w = EN[i] * b;
      L.push([p[i].x - y / u * w, p[i].y + x / u * w]); R.push([p[i].x + y / u * w, p[i].y - x / u * w]); ust.push(x > 0 ? 1 : -1);
    }
    /* sırt dikenleri: kızıl kristal */
    for (let i = 1; i < n - 2; i += 1) {
      if (i > 5 && i < 9) continue;
      const S = ust[i] > 0 ? R : L, q = S[i], o = S[i + 1], w = (EN[i] * 0.95 + 2.5) * b, dx = q[0] - p[i].x, dy = q[1] - p[i].y, u = Math.hypot(dx, dy) || 1;
      yol(c, [q[0], q[1], (q[0] + o[0]) / 2 + dx / u * w + (o[0] - q[0]) * 0.7, (q[1] + o[1]) / 2 + dy / u * w + (o[1] - q[1]) * 0.7, o[0], o[1]]); c.fillStyle = i % 2 ? "#ff4a56" : "#c8283f"; c.fill();
    }
    /* bacaklar */
    [[8, 1], [13, 0.9]].forEach(function (k) {
      const q = p[k[0]], S = ust[k[0]] > 0 ? L : R, s = S[k[0]], g = p[k[0] + 2], dx = s[0] - q.x, dy = s[1] - q.y;
      const ax = s[0] + dx * 0.5 + (g.x - q.x) * 0.6, ay = s[1] + dy * 0.5 + (g.y - q.y) * 0.6, bx = ax + dx * 0.35 - (g.x - q.x) * 0.45, by = ay + dy * 0.35 - (g.y - q.y) * 0.45;
      c.strokeStyle = "#33246e"; c.lineWidth = 7.5 * b * k[1]; c.beginPath(); c.moveTo(q.x + dx * 0.5, q.y + dy * 0.5); c.quadraticCurveTo(ax, ay, bx, by); c.stroke();
      c.strokeStyle = "#ffd98a"; c.lineWidth = 1.8 * b; [-0.5, 0, 0.5].forEach(function (a) { hat(c, bx, by, bx + dx * 0.3 - (g.x - q.x) * (0.3 + a * 0.4), by + dy * (0.3 + a * 0.4) - (g.y - q.y) * 0.3); });
    });
    /* gövde */
    function govde() { c.beginPath(); c.moveTo(L[0][0], L[0][1]); for (let i = 1; i < n; i += 1) c.quadraticCurveTo(L[i - 1][0], L[i - 1][1], (L[i - 1][0] + L[i][0]) / 2, (L[i - 1][1] + L[i][1]) / 2); c.lineTo(p[n - 1].x, p[n - 1].y); for (let i = n - 1; i > 0; i -= 1) c.quadraticCurveTo(R[i][0], R[i][1], (R[i - 1][0] + R[i][0]) / 2, (R[i - 1][1] + R[i][1]) / 2); c.lineTo(R[0][0], R[0][1]); c.closePath(); }
    const g = c.createLinearGradient(p[0].x, p[0].y, p[n - 1].x, p[n - 1].y); [[0, "#4b36a8"], [0.3, "#2c2070"], [0.7, "#3b2a8c"], [1, "#a03a78"]].forEach(function (q) { g.addColorStop(q[0], q[1]); });
    govde(); c.fillStyle = g; c.fill();
    c.save(); c.clip();
    for (let i = 0; i < n - 1; i += 1) {                    /* karın plakaları ve pullar */
      const S = ust[i] > 0 ? L : R, U = ust[i] > 0 ? R : L, q = S[i], w = EN[i] * b;
      c.fillStyle = "rgba(255,196,150," + (0.62 - i * 0.012) + ")"; elips(c, q[0], q[1], 5.6 * b, w * 0.55, Math.atan2(p[i + 1].y - p[i].y, p[i + 1].x - p[i].x)); c.fill();
      c.strokeStyle = "rgba(190,170,255,.42)"; c.lineWidth = 1.1 * b; for (let k = 0; k < 2; k += 1) { const t = 0.25 + k * 0.38, x = kar(p[i].x, U[i][0], t), y = kar(p[i].y, U[i][1], t); c.beginPath(); c.arc(x, y, 3.4 * b, i, i + 3); c.stroke(); }
    }
    c.restore(); govde(); c.strokeStyle = "rgba(174,156,255,.95)"; c.lineWidth = 1.7 * b; c.stroke();
    /* kuyruk ucu: kızıl yaprak */
    const k1 = p[n - 1], k2 = p[n - 4]; c.save(); c.translate(k1.x, k1.y); c.rotate(Math.atan2(k1.y - k2.y, k1.x - k2.x)); c.scale(b, b);
    egri(c, [-4, 0, 4, -14, 16, -15, 30, 0, 16, 15, 4, 14, -4, 0]); c.fillStyle = yatay(c, -4, 30, [[0, "#8f1f45"], [1, "#ff6a5a"]]); c.fill(); c.strokeStyle = "#ffb09a"; c.lineWidth = 1.2; c.stroke(); hat(c, 0, 0, 26, 0); c.restore();
    _kanat(c, e, false, e.faz);
    /* takımyıldız: eklem yıldızları */
    c.globalCompositeOperation = "lighter"; for (let i = 1; i < n; i += 3) isik(c, p[i].x, p[i].y, (9 + 3 * sin(zaman * 4 + i)) * b, [190, 205, 255], 0.9); c.globalCompositeOperation = "source-over";
    /* baş */
    const a = Math.atan2(p[0].y - p[2].y, p[0].x - p[2].x), agiz = e.agiz;
    c.translate(p[0].x, p[0].y); c.rotate(a); c.scale(b, cos(a) < 0 ? -b : b);
    c.strokeStyle = "#ffd98a"; [[-2, -7, 4.6], [-6, -4, 3.6]].forEach(function (h) { c.lineWidth = h[2]; c.beginPath(); c.moveTo(h[0], h[1]); c.quadraticCurveTo(h[0] - 14, h[1] - 7, h[0] - 27, h[1] - 19); c.stroke(); c.lineWidth = h[2] * 0.5; c.beginPath(); c.moveTo(h[0] - 24, h[1] - 16); c.lineTo(h[0] - 32, h[1] - 27); c.stroke(); });
    c.fillStyle = "#e0364a"; [[-5, 2, 0.5], [-7, 6, 0.2], [-6, -2, 0.75]].forEach(function (y, i) { c.save(); c.translate(y[0], y[1]); c.rotate(y[2] + sin(zaman * 7 + i) * 0.1); egri(c, [0, -3, -10, -7, -20, -6, -27, 0, -18, 2, -8, 4, 0, 3, 0, 1, 0, -1, 0, -3]); c.fill(); c.restore(); });
    c.save(); c.translate(2, 4); c.rotate(agiz * 0.55); egri(c, [-6, 0, 4, 8, 18, 8, 27, 3, 24, 0, 10, 0, -6, 0]); c.fillStyle = "#2e2272"; c.fill(); c.strokeStyle = "#ae9cff"; c.lineWidth = 1.2; c.stroke();
    c.fillStyle = "#fff"; for (let i = 0; i < 4; i += 1) { yol(c, [9 + i * 4.4, 1, 10.4 + i * 4.4, -4, 12 + i * 4.4, 1]); c.fill(); } c.restore();
    egri(c, [-11, 3, -11, -9, -2, -12, 6, -11, 12, -10, 16, -6, 22, -6, 27, -7, 33, -5, 33, -1, 33, 3, 26, 4, 18, 4, 8, 5, -4, 7, -11, 3]); c.fillStyle = dikey(c, -12, 6, [[0, "#6a52d8"], [1, "#33267c"]]); c.fill(); c.strokeStyle = "#bdb0ff"; c.lineWidth = 1.4; c.stroke();
    c.fillStyle = "#fff"; [14, 20, 26].forEach(function (x) { yol(c, [x, 3, x + 1.5, 8, x + 3, 3]); c.fill(); }); c.fillStyle = "#160f3c"; elips(c, 29, -3.6, 1.6, 1, 0.3); c.fill();
    c.strokeStyle = "#ff8a7a"; c.lineWidth = 1.5; [0, 1].forEach(function (i) { c.beginPath(); c.moveTo(28, 1 + i * 2); c.quadraticCurveTo(26, 14 + i * 5, 8 + sin(zaman * 5 + i) * 5, 17 + i * 6); c.stroke(); });
    c.fillStyle = "#ffe38a"; egri(c, [3, -5, 6, -9, 11, -8, 13, -4, 10, -2, 6, -2, 3, -5]); c.fill(); c.fillStyle = "#c21e2e"; elips(c, 8.6, -5.2, 1.2, 2.8, 0.1); c.fill();
    c.globalCompositeOperation = "lighter"; isik(c, 8, -5, 16, [255, 190, 90], 0.75); if (agiz > 0.05) { isik(c, 30, 5, 46 * agiz, [120, 190, 255], agiz); isik(c, 30, 5, 18 * agiz, [255, 255, 255], agiz); }
    c.restore();
  }

  /** Tek zirve: aydınlık ve gölge yüzü, kırık sırtlar, kar başlığı. */
  function _zirve(c, t, x, taban, u, g, q, tas) {
    const tepe = taban - u, sol = [], sag = [], sirt = [], n = 11;
    for (let i = 0; i <= n; i += 1) {
      const k = i / n, e = i === 0 ? 0 : 1; sol.push([x - g * Math.pow(k, 1.12) + t(-0.03, 0.03) * g * e, tepe + u * k + t(-0.018, 0.018) * u * e]);
      sag.push([x + g * Math.pow(k, 1.12) + t(-0.03, 0.03) * g * e, tepe + u * k + t(-0.018, 0.018) * u * e]); sirt.push([x + (i % 2 ? 0.075 : -0.05) * g * k * e + g * 0.1 * k + t(-0.025, 0.025) * g * e, tepe + u * k]);
    }
    const duz = function (a) { return a.reduce(function (o, p) { o.push(p[0], p[1]); return o; }, []); };
    yol(c, duz(sol.concat(sirt.slice().reverse()))); c.fillStyle = dikey(c, tepe, taban, [[0, q[0]], [0.55, q[1]], [1, q[2]]]); c.fill(); dokula(c, tas, q[6]);
    yol(c, duz(sag.concat(sirt.slice().reverse()))); c.fillStyle = dikey(c, tepe, taban, [[0, q[1]], [1, q[2]]]); c.fill(); dokula(c, tas, q[6]);
    c.lineWidth = 1.1;                                       /* yan sırtlar */
    for (let i = 2; i < n - 1; i += 2) { [[sol, 1, "rgba(200,214,255,.28)"], [sag, -1, "rgba(8,12,40,.4)"]].forEach(function (y) { const p = sirt[i], o = y[0][enk(n, i + 3)]; c.strokeStyle = y[2]; c.beginPath(); c.moveTo(p[0], p[1]); c.lineTo(kar(p[0], o[0], 0.35) + t(-4, 4), kar(p[1], o[1], 0.45)); c.lineTo(kar(p[0], o[0], 0.75), kar(p[1], o[1], 0.8) + t(-4, 4)); c.stroke(); }); }
    const m = 4;                                             /* kar başlığı, alt kenarı kırık */
    [[sol, "rgba(236,242,255,.94)"], [sag, "rgba(150,170,232,.85)"]].forEach(function (y) {
      const K = y[0].slice(0, m + 1), A = K[m], B = sirt[m], alt = []; for (let i = 1; i < 7; i += 1) alt.push([kar(A[0], B[0], i / 7), kar(A[1], B[1], i / 7) + (i % 2 ? 0.1 : -0.075) * u * t(0.6, 1.2)]);
      yol(c, duz(K.concat(alt, sirt.slice(0, m + 1).reverse()))); c.fillStyle = y[1]; c.fill();
    });
  }

  function _cam(c, r, x, y, b, renk, kenar) {
    c.fillStyle = renk; c.fillRect(x - b * 0.025, y - b * 0.2, b * 0.05, b * 0.2);
    for (let k = 0; k < 8; k += 1) {
      const t = k / 7, g = b * (0.05 + t * 0.2), y0 = y - b + t * b * 0.76, n = [x, y0 - b * 0.09];
      for (let i = 0; i <= 5; i += 1) n.push(x + g * (i / 5), y0 + b * (0.06 + 0.05 * i / 5) + (i % 2 ? -b * 0.02 : b * 0.012) + r(-1, 1));
      for (let i = 5; i >= 0; i -= 1) n.push(x - g * (i / 5), y0 + b * (0.06 + 0.05 * i / 5) + (i % 2 ? -b * 0.02 : b * 0.012) + r(-1, 1));
      yol(c, n); c.fillStyle = renk; c.fill(); if (kenar) { c.strokeStyle = kenar; c.lineWidth = 1; hat(c, x, y0 - b * 0.07, x + g * 0.85, y0 + b * 0.09); }
    }
  }

  return {
    kur: function (d) {
      const w = d.w, h = d.h, o = d.o, B = d.bant, k = d.kenar, r = tohum(31);
      const uf = d.uf = h * (B ? 0.82 : 0.8), gb = d.gb = B ? h : h * 1.75; d.panboy = B ? 0 : h * 0.72;
      d.mur = tema_rengi("--mur", "#ffd98a");
      /* SAMANYOLU: gürültüden, bir kez hesaplanır */
      const ol = B ? 0.5 : enk(0.34, 560 / w);
      d.gok = damga(w + 60, gb, ol, function (c, W) {
        c.fillStyle = dikey(c, 0, gb, [[0, "#060a1f"], [0.4, "#0d1740"], [0.75, "#1b2a63"], [1, "#2f3f86"]]); c.fillRect(0, 0, W, gb);
        const X = Math.ceil(W * ol), Y = Math.ceil(gb * ol), g = gurultu(17), g2 = gurultu(5), v = c.createImageData(X, Y);
        for (let y = 0; y < Y; y += 1) for (let x = 0; x < X; x += 1) {
          const px = x / X, py = y / Y, u = B ? (py - 0.75 + px * 0.55) : (py - 1.12 + px * 0.86) * 0.9, q = g(x / 46, y / 46, 5), e = Math.exp(-u * u * 26 * (0.6 + q));
          const toz = yum(0.46, 0.66, g2(x / 30 + 9, y / 22, 4)) * Math.exp(-u * u * 120), pr = e * yum(0.22, 0.85, q) * (1 - toz * 0.85), pem = yum(0.5, 0.75, g2(x / 60, y / 60 + 40, 3)) * e;
          const i = (y * X + x) * 4; v.data[i] = 120 + pr * 135 + pem * 60; v.data[i + 1] = 120 + pr * 110 - pem * 20; v.data[i + 2] = 215 + pr * 40; v.data[i + 3] = enk(205, pr * 215 + pem * 70);
        }
        const t = document.createElement("canvas"); t.width = X; t.height = Y; t.getContext("2d").putImageData(v, 0, 0); c.drawImage(t, 0, 0, X / ol, Y / ol);
      });
      d.toz = damga(w + 60, gb, 1, function (c, W) {
        for (let i = 0; i < W * gb / 1500; i += 1) {
          let x = r(0, W), y = r(0, gb); if (i % 2) { const u = r(0, 1), s = (r() + r() + r() - 1.5) * 0.3; x = u * W; y = (1.12 - u * 0.86 + s) * gb; if (B) y = (0.75 - u * 0.55 + s) * gb; }
          const b = Math.pow(r(), 5) * 1.5 + 0.45; c.fillStyle = rgb(TAYF[Math.floor(r(0, 5))], r(0.25, 0.95)); daire(c, x, y, b); c.fill();
        }
      });
      d.parlak = []; for (let i = 0; i < (d.sade ? 30 : 95); i += 1) d.parlak.push({ x: r(0, w), y: r(0, gb), b: r(0.9, 2.1), f: r(0, 6), h: r(1, 3.4), R: TAYF[Math.floor(r(0, 5))] });

      /* TAKIMYILDIZLAR: kaydırdıkça ufuktan yenileri doğuyor */
      const S = function (u) { return k * u / w; }, G = function (u) { return (d.sag + k * u) / w; }, kb = enk(k * 0.3, 128 * enb(0.85, o));
      const yer = B ? [["buyukayi", 0.2, 0.34, h * 0.24], ["avci", 0.52, 0.4, h * 0.24], ["kralice", 0.36, 0.2, h * 0.13]]
        : [["kugu", S(0.36), 0.2, kb], ["calgi", S(0.74), 0.13, kb * 0.42], ["buyukayi", S(0.46), 0.53, kb * 1.15], ["yengec", S(0.4), 0.93, kb * 0.85], ["aslan", S(0.46), 1.27, kb * 1.15],
           ["kralice", G(0.36), 0.36, kb * 0.8], ["ejderha", G(0.52), 0.62, kb * 1.1], ["avci", G(0.42), 1.02, kb * 1.15], ["akrep", G(0.52), 1.36, kb * 1.2]];
      d.takim = yer.map(function (q) { const t = _duzle(q[0]); return { ad: q[0], x: q[1] * w, y: q[2] * h, b: q[3], y_: t.y, c: t.c, g: 0, kendi: 0 }; });
      d.sira_bekle = 3; d.evre = _evre();
      d.ay = { x: B ? w * 0.84 : d.sag + k * 0.72, y: h * (B ? 0.27 : 0.16), r: (B ? 24 : 50) * enb(0.8, o), g: 0, resim: _ay_resmi(d.evre) };

      /* DAĞLAR */
      const tas = doku(256, 26, 5, 23);
      d.dag = [["#8ea2ea", "#3b4c9c", "#22306f", 0.42, 61, 7, 0.55], ["#5c70c0", "#222f6c", "#121a42", 0.27, 77, 9, 0.4]].map(function (q) {
        const boy = h * q[3];
        return damga(w + 80, boy, 1, function (c, W) {
          const t = tohum(q[4]), n = enb(4, Math.round(W / (boy * (q[5] === 7 ? 0.62 : 0.8)))), sira = [];
          for (let i = 0; i <= n; i += 1) sira.push({ x: W * (i + t(-0.3, 0.3)) / n, u: boy * (i % 2 ? t(0.5, 0.72) : t(0.78, 0.99)) });
          sira.sort(function (a, b) { return a.u - b.u; }).reverse().forEach(function (z) { _zirve(c, t, z.x, boy, z.u, z.u * t(0.78, 1.05), q, tas); });
        });
      });
      /* ÖN TEPELER, çamlar */
      const tp = gurultu(88);
      const tepe = d.tepe = function (x) { const kn = B ? 1 : yum(0.02, 1, abs(x / w - 0.5) * 2); return h - (B ? 16 : (32 + 92 * kn) * o) - (tp(x / (150 * enb(0.6, o)), 1, 3) - 0.5) * (B ? 10 : 46 * o); };
      const oy = d.oy = h - (B ? 90 : 330 * o);
      d.on = damga(w + 80, h - oy, 1, function (c, W, yuk) {
        for (let i = 0; i < W / (B ? 13 : 19); i += 1) { const x = r(0, W), gx = x - 40; if (!B && abs(gx - (d.sag + k * 0.6)) < 96 * o) continue; if (!B && abs(gx - k * 0.52) < 62 * o) continue; const b = r(46, 150) * enb(0.5, o) * (B ? 0.55 : 1); _cam(c, r, x, tepe(gx) - oy + 6, b, r() < 0.5 ? "#0b1334" : "#101b45", "rgba(110,230,200,.24)"); }
        c.beginPath(); c.moveTo(0, yuk); for (let x = 0; x <= W; x += 6) c.lineTo(x, tepe(x - 40) - oy); c.lineTo(W, yuk); c.closePath(); c.fillStyle = dikey(c, yuk * 0.5, yuk, [[0, "#141f4c"], [1, "#070b20"]]); c.fill();
        c.strokeStyle = "rgba(126,232,206,.4)"; c.lineWidth = 1.4; c.beginPath(); for (let x = 0; x <= W; x += 6) c.lineTo(x, tepe(x - 40) - oy); c.stroke();
        for (let i = 0; i < W / 4; i += 1) { const x = r(0, W), y = tepe(x - 40) - oy + r(0, 30); c.strokeStyle = r() < 0.5 ? "#1d2c60" : "#0c1435"; c.lineWidth = 1; hat(c, x, y, x + r(-3, 3), y - r(3, 9)); }
      });
      const gx = B ? w * 0.86 : d.sag + k * 0.6, cx = k * 0.52;
      d.gozlem = { x: gx, y: tepe(gx) + 6, b: B ? 0.42 : o, a: -1 }; d.cadir = B ? null : { x: cx, y: tepe(cx) + 8, b: o };
      d.perde = damga(8, 128, 1, function (c) { c.fillStyle = dikey(c, 0, 128, [[0, "rgba(190,90,255,0)"], [0.25, "rgba(150,110,255,.35)"], [0.62, "rgba(70,240,190,.75)"], [0.9, "rgba(150,255,200,.95)"], [1, "rgba(150,255,200,0)"]]); c.fillRect(0, 0, 8, 128); });
      d.bocek = []; for (let i = 0; i < (B ? 6 : 26); i += 1) { const x = i % 2 && !B ? rast(d.sag, w) : rast(0, B ? w : d.sol); d.bocek.push({ x: x, y: tepe(x) - rast(4, 90) * o, x0: x, f: rast(0, 6), h: rast(0.6, 1.4) }); }
      d.kayan = []; d.kayan_bekle = 1.5; d.kiv = []; d.halka = []; d.plazma = []; d.nisan = []; d.flas = 0;
      d.benim = d.benim || [];
      const b = B ? 0.4 : enb(0.62, o) * 1.02; d.ejder = { b: b, faz: 0, agiz: 0, a: 0.4, hiz: 120, hedef: null, kuyruk: [], doldur: 0, p: EN.map(function (_, i) { return { x: (B ? w * 0.3 : k * 0.55) - i * 9 * b, y: (B ? h * 0.5 : h * 0.4) + sin(i * 0.4) * 9 * b }; }) };
    },

    ejderi_yurut: function (d, s) {
      const e = d.ejder, p = e.p, H = p[0], w = d.w, h = d.h, B = d.bant; if (!s) return;
      let tx, ty, hiz = B ? 55 : 125, don = B ? 1.7 : 1.15;
      if (d.nisan.length) {
        const n = d.nisan[0], u = Math.hypot(n.x - H.x, n.y - H.y), menzil = (B ? 80 : 215) * enb(0.7, d.o); tx = n.x; ty = n.y; hiz = B ? 300 : 860; don = 8;
        const ba = Math.atan2(ty - H.y, tx - H.x); let f = ba - e.a; f = Math.atan2(sin(f), cos(f));
        if (u < menzil * 1.25) { hiz = u < menzil * 0.55 ? 30 : 150; if (abs(f) < 0.5) e.doldur += s; }
        n.t += s; if (e.doldur > 0.24 || n.t > 3) { e.doldur = 0; e.ates = 0.4; d.nisan.shift(); d.plazma.push({ x: H.x + cos(e.a) * 34 * e.b, y: H.y + sin(e.a) * 34 * e.b, hx: n.x, hy: n.y, t: 0 }); e.dolas = null; }
      } else {
        if (!e.dolas || Math.hypot(e.dolas.x - H.x, e.dolas.y - H.y) < 60 || (e.dolas.t -= s) < 0) {
          const sol = e.sol = e.sol === undefined ? true : Math.random() < 0.62 ? e.sol : !e.sol;
          e.dolas = B ? { x: rast(w * 0.08, w * 0.92), y: rast(h * 0.2, h * 0.6), t: 7 } : { x: sol ? rast(40, d.sol - 70) : rast(d.sag + 70, w - 40), y: rast(h * 0.12, h * 0.66), t: 7 };
        }
        tx = e.dolas.x; ty = e.dolas.y; if (!B && H.x > d.sol && H.x < d.sag) hiz = 330;
      }
      e.ates = enb(0, (e.ates || 0) - s); e.agiz = kar(e.agiz, e.doldur > 0 || e.ates > 0 ? 1 : 0, enk(1, s * 12));
      let f = Math.atan2(ty - H.y, tx - H.x) - e.a; f = Math.atan2(sin(f), cos(f)); e.a += sikistir(-don * s, don * s, f) + sin(d.zaman * 2.1) * 0.35 * s;
      e.hiz = kar(e.hiz, hiz, enk(1, s * 4.5)); H.x += cos(e.a) * e.hiz * s; H.y += sin(e.a) * e.hiz * s;
      e.faz += s * (e.hiz > 400 ? 11 : 4.6);
      for (let i = 1; i < p.length; i += 1) {
        const q = p[i], o = p[i - 1], x = q.x - o.x, y = q.y - o.y, u = Math.hypot(x, y) || 1, L = 9 * e.b; q.x = o.x + x / u * L; q.y = o.y + y / u * L;
        if (i > 1) { const z = p[i - 2], ex = o.x + (o.x - z.x) * 0.98, ey = o.y + (o.y - z.y) * 0.98; q.x = kar(q.x, ex, 0.05); q.y = kar(q.y, ey, 0.05); }
        const dl = sin(d.zaman * 5 - i * 0.5) * i * 0.012 * e.b; q.x += -y / u * dl; q.y += x / u * dl;
      }
      if (d.kiv.length < 260 && Math.random() < s * (e.hiz > 400 ? 90 : 26)) { const q = p[Math.floor(rast(8, 26))]; d.kiv.push({ x: q.x, y: q.y, vx: rast(-14, 14), vy: rast(0, 26), t: 0, u: rast(0.7, 1.8), r: rast(3, 7), R: Math.random() < 0.3 ? [255, 90, 90] : [190, 200, 255] }); }
    },

    ciz: function (c, d, s) {
      const w = d.w, h = d.h, o = d.o, z = d.zaman, px = fare.sx * 14, pan = d.kay * d.panboy, B = d.bant;
      bas(c, d.gok, -30 - px * 0.4, -pan); bas(c, d.toz, -30 - px * 0.6, -pan);
      d.parlak.forEach(function (q) {
        const y = q.y - pan; if (y < -10 || y > d.uf + 20) return; const g = 0.55 + 0.45 * sin(z * q.h + q.f), y_ = yakinlik(q.x, y, 130), b = q.b * (1 + y_), x = q.x - px * 0.6;
        c.fillStyle = rgb(ac(q.R, 0.4), g); daire(c, x, y, b); c.fill();
        if (q.b > 1.6 || y_ > 0) { const u = b * (4 + 4 * g); c.strokeStyle = rgb(q.R, 0.45 * g + y_ * 0.4); c.lineWidth = 0.8; hat(c, x - u, y, x + u, y); hat(c, x, y - u, x, y + u); }
      });

      /* AY */
      const a = d.ay, ax = a.x - px, ay = a.y - pan * 0.3, ap = 0.5 - 0.5 * cos(d.evre * PI2);
      c.globalCompositeOperation = "lighter"; isik(c, ax, ay, a.r * 5.4, [170, 190, 255], 0.2 + 0.4 * ap); isik(c, ax, ay, a.r * 2.3, [255, 244, 214], 0.15 + 0.5 * ap); c.globalCompositeOperation = "source-over";
      c.drawImage(a.resim.t, ax - a.r * 1.11, ay - a.r * 1.11, a.r * 2.22, a.r * 2.22);
      a.g = kar(a.g, yakinlik(ax, ay, a.r * 1.5) > 0 ? 1 : 0, enk(1, s * 6));

      this.takimlari_ciz(c, d, s, pan, px);
      this.isigi_ciz(c, d);

      /* KAYAN YILDIZ */
      d.kayan_bekle -= s; if (d.kayan_bekle < 0) { d.kayan_bekle = rast(2.5, 7); const sag = Math.random() < 0.5 && !B; d.kayan.push({ x: B ? rast(0, w) : sag ? rast(d.sag + 60, w) : rast(60, d.sol), y: rast(-20, h * 0.3), v: rast(520, 900), a: rast(1.9, 2.6), t: 0, u: rast(0.6, 1.1) }); }
      c.globalCompositeOperation = "lighter"; c.lineCap = "round";
      for (let i = d.kayan.length - 1; i >= 0; i -= 1) {
        const q = d.kayan[i]; q.t += s; if (q.t > q.u) { d.kayan.splice(i, 1); continue; } q.x += cos(q.a) * q.v * s; q.y += sin(q.a) * q.v * s; const g = sin(q.t / q.u * Math.PI), u = 170 * o;
        [[5, 0.16], [2.4, 0.4], [1.2, 1]].forEach(function (k, j) { const L = u * (1 - j * 0.25); c.strokeStyle = rgb([200, 220, 255], k[1] * g); c.lineWidth = k[0]; hat(c, q.x, q.y, q.x - cos(q.a) * L, q.y - sin(q.a) * L); }); isik(c, q.x, q.y, 18, [230, 240, 255], g);
      }
      c.globalCompositeOperation = "source-over";

      bas(c, d.dag[0], -40 - px * 1.2, d.uf - d.dag[0].h * 0.98);
      /* ufuk sisi */
      c.fillStyle = dikey(c, d.uf - h * 0.16, d.uf + h * 0.06, [[0, "rgba(120,150,240,0)"], [1, "rgba(140,170,255,.34)"]]); c.fillRect(0, d.uf - h * 0.16, w, h * 0.22);
      bas(c, d.dag[1], -40 - px * 2, d.uf - d.dag[1].h * 0.9);
      /* GÖL: göğün ve kuzey ışığının yansıması */
      const g0 = d.uf - 2, gh = h - g0; c.fillStyle = dikey(c, g0, h, [[0, "#3a55a8"], [0.35, "#1d2d6b"], [1, "#0a1130"]]); c.fillRect(0, g0, w, gh);
      c.globalCompositeOperation = "lighter";
      for (let i = 0; i < (B ? 26 : 90); i += 1) { const x = ((i * 137.5) % w), t = ((i * 0.618) % 1), y = g0 + t * gh * 0.8, u = (8 + t * 46) * enb(0.5, o), gz = 0.5 + 0.5 * sin(z * 1.6 + i * 1.7); c.strokeStyle = i % 3 ? rgb([110, 240, 205], 0.2 * gz) : rgb([200, 214, 255], 0.3 * gz); c.lineWidth = 1 + t * 1.6; hat(c, x - u, y, x + u, y); }
      for (let i = 0; i < 9; i += 1) { const y = g0 + 4 + i * gh * 0.07, u = (6 + i * 3) * enb(0.6, o) * (0.7 + 0.4 * sin(z * 3 + i * 2)); c.strokeStyle = rgb([255, 244, 210], (0.55 - i * 0.05) * ap); c.lineWidth = 2; hat(c, ax - u, y, ax + u, y); }
      c.globalCompositeOperation = "source-over";

      this.ejderi_yurut(d, s); _ejder_ciz(c, d.ejder, z);
      this.plazmayi_ciz(c, d, s, pan);

      bas(c, d.on, -40, d.oy);
      d.flas = enb(0, d.flas - s * 1.6); if (d.flas > 0.01) { c.globalCompositeOperation = "lighter"; c.fillStyle = dikey(c, h * 0.5, h, [[0, "rgba(120,170,255,0)"], [1, "rgba(120,170,255," + 0.42 * d.flas + ")"]]); c.fillRect(0, h * 0.5, w, h * 0.5); c.globalCompositeOperation = "source-over"; }
      this.gozlemevi(c, d, s); if (d.cadir) this.cadiri_ciz(c, d);
      /* ateş böcekleri imlece geliyor */
      c.globalCompositeOperation = "lighter";
      d.bocek.forEach(function (q) { const g = yakinlik(q.x, q.y, 260); q.x += (sin(z * q.h + q.f) * 16 + (g > 0.12 ? (fare.x - q.x) * g * 1.7 : (q.x0 - q.x) * 0.2)) * s; q.y += (cos(z * q.h * 1.3 + q.f) * 13 + (g > 0.12 ? (fare.y - q.y) * g * 1.7 : (d.tepe(q.x) - 34 * o - q.y) * 0.3)) * s; const t = enb(0, sin(z * 1.8 * q.h + q.f * 3)); isik(c, q.x, q.y, (13 + g * 8) * enb(0.6, o), [214, 255, 120], 0.12 + t * 0.88); });
      c.globalCompositeOperation = "source-over";
      if (a.g > 0.02) { const en = ingilizce(), y = Math.round(ap * 100); this.yazi(c, d, ax, ay + a.r + 24, en ? "Tonight's moon" : "Bu geceki ay", en ? y + "% lit" : "%" + y + " aydınlık", a.g); }
    },

    yazi: function (c, d, x, y, ust, alt, g) {
      c.save(); c.globalAlpha = g; c.textAlign = "center"; c.textBaseline = "alphabetic"; c.lineJoin = "round"; c.strokeStyle = "rgba(6,10,31,.85)";
      c.font = "700 " + (d.bant ? 13 : 16) + "px system-ui, 'Segoe UI', sans-serif"; c.lineWidth = 5; c.strokeText(ust, x, y); c.fillStyle = "#ffe9b8"; c.fillText(ust, x, y);
      if (alt) { c.font = "400 " + (d.bant ? 12 : 14) + "px system-ui, 'Segoe UI', sans-serif"; c.strokeText(alt, x, y + 18); c.fillStyle = "#d3dcff"; c.fillText(alt, x, y + 18); } c.restore();
    },

    takimlari_ciz: function (c, d, s, pan, px) {
      const me = this, z = d.zaman, en = ingilizce(), B = d.bant, gor = [];
      d.takim.forEach(function (t) {
        const x = t.x - px * 0.6, y = t.y - pan; t.kendi = enb(0, t.kendi - s); if (y < -t.b * 1.3 || y > d.uf + t.b) { t.g = 0; return; } if (y < d.uf - t.b * 0.9 && y > t.b * 0.5) gor.push(t);
        const yk = yakinlik(x, y, t.b * 1.45) > 0; t.g = kar(t.g, yk || t.kendi > 0 ? 1 : 0, enk(1, s * (yk ? 3.2 : 1.6)));
        const P = t.y_.map(function (q) { return [x + q.x * t.b, y + q.y * t.b]; }), n = t.c.length;
        c.lineCap = "round"; c.strokeStyle = "rgba(168,192,255,.26)"; c.lineWidth = 1; c.beginPath(); t.c.forEach(function (k) { c.moveTo(P[k[0]][0], P[k[0]][1]); c.lineTo(P[k[1]][0], P[k[1]][1]); }); c.stroke();
        if (t.g > 0.02) { c.globalCompositeOperation = "lighter"; [[6, 0.2], [1.8, 0.95]].forEach(function (k) { c.strokeStyle = rgb(d.mur, k[1] * enk(1, t.g * 1.6)); c.lineWidth = k[0]; c.beginPath(); t.c.forEach(function (m, i) { const f = sikistir(0, 1, t.g * (n + 1) - i); if (f <= 0) return; const A0 = P[m[0]], A1 = P[m[1]]; c.moveTo(A0[0], A0[1]); c.lineTo(kar(A0[0], A1[0], f), kar(A0[1], A1[1], f)); }); c.stroke(); }); c.globalCompositeOperation = "source-over"; }
        c.globalCompositeOperation = "lighter"; t.y_.forEach(function (q, i) { const R = t.ad === "avci" && i === 0 || t.ad === "akrep" && i === 0 ? [255, 170, 120] : [200, 216, 255], b = (B ? 0.6 : 1) * (6 + q.m * 3.6) * (0.9 + 0.12 * sin(z * 2.2 + i * 2) + t.g * 0.4); isik(c, P[i][0], P[i][1], b, R, 1); isik(c, P[i][0], P[i][1], b * 0.45, BEYAZ, 0.9); }); c.globalCompositeOperation = "source-over";
        if (t.g > 0.45) me.yazi(c, d, sikistir(50, d.w - 50, x), y + t.b * 0.62 + (B ? 16 : 34), TAKIM[t.ad][en ? 1 : 0], "", (t.g - 0.45) / 0.55);
      });
      d.sira_bekle -= s; if (d.sira_bekle < 0 && gor.length) { d.sira_bekle = rast(5, 9); gor[Math.floor(rast(0, gor.length))].kendi = 3.6; }   /* arada biri kendiliğinden belirir */
      /* ziyaretçinin yıldızları */
      const Y = d.benim; if (!Y.length) return; c.globalCompositeOperation = "lighter"; c.strokeStyle = "rgba(255,140,130,.75)"; c.lineWidth = 1.6;
      for (let i = 1; i < Y.length; i += 1) { const A0 = Y[i - 1], A1 = Y[i]; if (!A1.bag) continue; A1.g = enk(1, (A1.g || 0) + s * 1.6); hat(c, A0.x, A0.y - pan, kar(A0.x, A1.x, A1.g), kar(A0.y, A1.y, A1.g) - pan); }
      Y.forEach(function (q, i) { const b = 15 + 3 * sin(z * 3 + i); isik(c, q.x, q.y - pan, b, [255, 150, 130], 1); isik(c, q.x, q.y - pan, b * 0.45, BEYAZ, 1); }); c.globalCompositeOperation = "source-over";
      if (Y.length > 2) { const q = Y[Y.length - 1], u = yakinlik(q.x, q.y - pan, 120); d.ad_g = kar(d.ad_g || 0, u > 0 || (d.ad_t || 0) > 0 ? 1 : 0, enk(1, s * 3)); d.ad_t = enb(0, (d.ad_t || 0) - s); if (d.ad_g > 0.03) me.yazi(c, d, sikistir(90, d.w - 90, q.x), q.y - pan + 32, en ? "Your constellation" : "Senin takımyıldızın", "", d.ad_g); }
    },

    /** Kuzey ışığı: ince perdeler; imlecin olduğu yerde kabarıyor. */
    isigi_ciz: function (c, d) {
      const w = d.w, h = d.h, z = d.zaman, B = d.bant, ad = B ? 5 : 8; c.globalCompositeOperation = "lighter";
      [[0.6, 0.3, 0, 0.42], [0.68, 0.2, 40, 0.5]].forEach(function (k, j) {
        for (let x = -ad; x < w; x += ad) {
          if (!B && x > d.sol + 40 && x < d.sag - 40) continue;                /* metnin arkasında zaten görünmez */
          const y_ = fare.var_mi ? Math.exp(-Math.pow((x - fare.x) / 130, 2)) : 0, kv = sin(x * 0.0062 + z * 0.24 + k[2]) * 0.5 + sin(x * 0.0147 - z * 0.33 + k[2]) * 0.3, isn = 0.5 + 0.5 * sin(x * 0.05 + z * 0.9 + sin(x * 0.013) * 4 + j);
          const y = d.uf - h * (1 - k[0]) * 0.5 + kv * h * 0.07 - y_ * h * 0.05, u = h * k[1] * (0.62 + isn * 0.55 + y_ * 0.55); c.globalAlpha = enk(1, k[3] * (0.28 + isn * 0.6) * (0.72 + 0.28 * sin(z * 0.4 + x * 0.004)) + y_ * 0.25); c.drawImage(d.perde.t, x, y - u, ad + 1, u);
        }
      }); c.globalAlpha = 1; c.globalCompositeOperation = "source-over";
    },

    plazmayi_ciz: function (c, d, s, pan) {
      const o = d.bant ? 0.45 : enb(0.7, d.o); c.globalCompositeOperation = "lighter";
      d.nisan.forEach(function (n) { const t = d.zaman - n.z0, r = (34 - 16 * enk(1, t * 2)) * o; c.save(); c.translate(n.x, n.y); c.rotate(t * 2.4); c.strokeStyle = "rgba(255,130,120,.95)"; c.lineWidth = 2; for (let i = 0; i < 4; i += 1) { c.beginPath(); c.arc(0, 0, r, i * PI2 / 4 + 0.2, i * PI2 / 4 + 1.2); c.stroke(); } c.restore(); isik(c, n.x, n.y, 20 * o, [255, 120, 110], 0.8); });
      for (let i = d.plazma.length - 1; i >= 0; i -= 1) {
        const q = d.plazma[i], x = q.hx - q.x, y = q.hy - q.y, u = Math.hypot(x, y), g = 980 * o * s; q.t += s;
        if (u <= g + 6) {
          d.plazma.splice(i, 1); d.flas = 1; d.halka.push({ x: q.hx, y: q.hy, t: 0 });
          for (let k = 0; k < 64; k += 1) { const a = rast(0, PI2), v = rast(60, 420) * o; d.kiv.push({ x: q.hx, y: q.hy, vx: cos(a) * v, vy: sin(a) * v, g: 90, t: 0, u: rast(0.5, 1.5), r: rast(4, 13) * o, R: k % 4 ? (k % 2 ? [130, 190, 255] : [190, 130, 255]) : [255, 90, 80] }); }
          const S = d.benim, son = S[S.length - 1], ny = q.hy + pan; if (q.hy < d.uf - 20) { S.push({ x: q.hx, y: ny, g: 0, bag: !!son && Math.hypot(son.x - q.hx, son.y - ny) < enb(260, d.kenar * 1.2) }); if (S.length > 12) S.shift(); d.ad_t = 3; }
          continue;
        }
        if (s) { q.x += x / u * g; q.y += y / u * g; d.kiv.push({ x: q.x, y: q.y, vx: rast(-30, 30), vy: rast(-30, 30), t: 0, u: 0.4, r: 9 * o, R: [140, 170, 255] }); }
        isik(c, q.x, q.y, 52 * o, [110, 160, 255], 0.95); isik(c, q.x, q.y, 28 * o, [200, 140, 255], 1); isik(c, q.x, q.y, 14 * o, BEYAZ, 1);
      }
      for (let i = d.halka.length - 1; i >= 0; i -= 1) {
        const q = d.halka[i]; q.t += s; const t = q.t / 0.95; if (t > 1) { d.halka.splice(i, 1); continue; } const e = 1 - Math.pow(1 - t, 3); isik(c, q.x, q.y, (90 + 170 * e) * o, [120, 170, 255], (1 - t) * 0.75); isik(c, q.x, q.y, 80 * o * (1 - t), BEYAZ, 1 - t);
        [[1, [150, 200, 255], 5], [0.72, [255, 110, 100], 3], [0.45, [200, 150, 255], 3]].forEach(function (k) { c.strokeStyle = rgb(k[1], (1 - t) * 0.9); c.lineWidth = k[2] * (1 - t) + 0.6; c.beginPath(); c.ellipse(q.x, q.y, 170 * o * e * k[0], 170 * o * e * k[0] * (k[0] === 1 ? 0.42 : 1), 0.3, 0, PI2); c.stroke(); });
      }
      for (let i = d.kiv.length - 1; i >= 0; i -= 1) { const k = d.kiv[i]; k.t += s; if (k.t > k.u) { d.kiv.splice(i, 1); continue; } k.x += k.vx * s; k.y += k.vy * s; k.vy += (k.g || 0) * s; k.vx *= 1 - s; isik(c, k.x, k.y, k.r, k.R, 1 - k.t / k.u); }
      c.globalCompositeOperation = "source-over";
    },

    gozlemevi: function (c, d, s) {
      const g = d.gozlem, kx = g.x, ky = g.y - 66 * g.b; let a = -2.1 + sin(d.zaman * 0.2) * 0.35; if (fare.var_mi) a = Math.atan2(fare.y - ky, fare.x - kx); if (a > 0) a = a > Math.PI / 2 ? -Math.PI : 0; a = sikistir(-2.85, -0.3, a); g.a = kar(g.a, a, enk(1, s * 2.4));
      c.save(); c.translate(kx, g.y); c.scale(g.b, g.b); c.save(); c.translate(0, -62); c.rotate(g.a);
      c.globalCompositeOperation = "lighter"; const gr = c.createLinearGradient(70, 0, 430, 0); gr.addColorStop(0, "rgba(255,226,160,.32)"); gr.addColorStop(1, "rgba(255,226,160,0)"); c.fillStyle = gr; yol(c, [70, -7, 430, -52, 430, 52, 70, 7]); c.fill(); c.globalCompositeOperation = "source-over"; c.restore();
      c.fillStyle = yatay(c, -46, 46, [[0, "#5f6ea8"], [0.35, "#a8b4de"], [1, "#2d3768"]]); c.fillRect(-46, -56, 92, 56); c.fillStyle = "#212b58"; c.fillRect(-50, -60, 100, 6); c.fillRect(-49, -5, 98, 6);
      c.strokeStyle = "rgba(30,38,80,.5)"; c.lineWidth = 1; for (let x = -34; x < 46; x += 16) hat(c, x, -54, x, -5);
      [[-32, -40], [18, -40]].forEach(function (p) { c.fillStyle = "#ffdf93"; c.fillRect(p[0], p[1], 14, 17); c.strokeStyle = "#212b58"; c.lineWidth = 1.6; c.strokeRect(p[0], p[1], 14, 17); hat(c, p[0] + 7, p[1], p[0] + 7, p[1] + 17); }); c.fillStyle = "#1b2347"; egri(c, [-8, -1, -8, -20, -8, -30, 0, -30, 8, -30, 8, -20, 8, -1]); c.fill();
      c.save(); c.beginPath(); c.rect(-90, -160, 180, 101); c.clip();
      daire(c, 0, -60, 47); c.fillStyle = yuvarlak(c, 0, -60, 0, 48, [[0, "#f2f5ff"], [0.6, "#b4c0ea"], [1, "#4a5796"]], -16, -20); c.fill(); c.strokeStyle = "rgba(60,72,130,.55)"; c.lineWidth = 1; for (let i = 1; i < 4; i += 1) { c.beginPath(); c.ellipse(0, -60, 47 * i / 4, 47, 0, Math.PI, PI2); c.stroke(); }
      c.translate(0, -60); c.rotate(g.a); c.fillStyle = "#2a0d18"; c.fillRect(0, -11, 48, 22); c.fillStyle = "rgba(255,70,60,.55)"; c.fillRect(4, -9, 42, 18);   /* gökbilimcinin kırmızı ışığı */
      c.fillStyle = dikey(c, -7, 7, [[0, "#f4f6ff"], [0.5, "#9aa6d4"], [1, "#444f86"]]); c.fillRect(8, -6, 54, 12); c.fillStyle = "#e04a4a"; c.fillRect(50, -7.4, 5, 14.8); c.fillStyle = "#d8b45e"; c.fillRect(60, -8, 7, 16); c.restore();
      c.globalCompositeOperation = "lighter"; isik(c, -25, -31, 34, [255, 200, 110], 0.6); isik(c, 25, -31, 34, [255, 200, 110], 0.6); c.restore();
    },

    cadiri_ciz: function (c, d) {
      const g = d.cadir, z = d.zaman, t = 0.85 + 0.15 * sin(z * 6) * sin(z * 2.3); c.save(); c.translate(g.x, g.y); c.scale(g.b, g.b);
      c.globalCompositeOperation = "lighter"; isik(c, -8, -22, 96, [255, 160, 70], 0.55 * t); isik(c, 56, -8, 90, [255, 120, 50], 0.65 * t); c.globalCompositeOperation = "source-over";
      yol(c, [-46, 0, -6, -52, 32, 0]); c.fillStyle = yuvarlak(c, -6, -14, 0, 52, [[0, "#ffd27a"], [0.5, "#f0813a"], [1, "#a83a2a"]]); c.fill(); yol(c, [-6, -52, 32, 0, 46, -7, 12, -50]); c.fillStyle = "#7c2632"; c.fill();
      yol(c, [-6, -46, -17, 0, 5, 0]); c.fillStyle = "#3a1420"; c.fill(); yol(c, [-6, -40, -13, 0, 1, 0]); c.fillStyle = "#ffe6a8"; c.fill(); c.strokeStyle = "#ffe0b0"; c.lineWidth = 1.2; hat(c, -6, -52, -58, 2); hat(c, 12, -50, 60, -2);
      c.strokeStyle = "#5a3620"; c.lineWidth = 5; hat(c, 46, 0, 66, -5); hat(c, 46, -5, 66, 0);      /* kamp ateşi */
      c.globalCompositeOperation = "lighter"; [[15, "#ff5a2a", 0], [10, "#ffa63a", 1], [5.5, "#fff0a8", 2]].forEach(function (k) { const y = 28 * (1 - k[2] * 0.25) * (0.85 + 0.2 * sin(z * 11 + k[2] * 2)), x = 56 + sin(z * 8 + k[2]) * 2.4; egri(c, [56 - k[0] / 2, -4, 56 - k[0] * 0.8, -4 - y * 0.4, x, -4 - y * 0.6, x, -4 - y, x + 2, -4 - y * 0.5, 56 + k[0] * 0.9, -4 - y * 0.4, 56 + k[0] / 2, -4]); c.fillStyle = k[1]; c.fill(); });
      for (let i = 0; i < 6; i += 1) { const q = (z * 0.5 + i / 6) % 1; isik(c, 56 + sin(i * 5 + q * 7) * 9 * q, -14 - q * 74, 4.5, [255, 160, 70], 1 - q); } c.restore();
    },

    tiklandi: function (d, x, y) {
      if (!d.bant && x > d.sol - 60 && x < d.sag + 60) x = x < d.w / 2 ? d.sol * 0.55 : d.sag + d.kenar * 0.45;
      if (d.nisan.length > 2) return;
      d.nisan.push({ x: sikistir(20, d.w - 20, x), y: sikistir(24, d.h - 20, y), t: 0, z0: d.zaman });
    },
  };
});
