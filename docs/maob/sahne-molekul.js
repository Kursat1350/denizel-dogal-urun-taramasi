/* OnkoSilico — MOLEKÜLLER SAHNESİ (A78).
 * `sahneler.js` bu dosyayı indirir ve tema seçilince kurar; ortak aletler
 * ondan gelir. Klasik betik; dışarıdan hiçbir şey inmez. */
window.OnkoSahne.ekle("molekul", function (A) {
  "use strict";
  const { sin, cos, abs, sqrt, enk, enb, PI2, fare, sikistir, kar, yum, rast,
          tohum, hx, rgb, karis, ac, koyult, tema_rengi, dikey, yatay,
          yuvarlak, damga, bas, isik, gurultu, doku, dokula, yol, egri, daire,
          elips, hat, dilimle, yakinlik, ingilizce } = A;
  const BEYAZ = [255, 255, 255];

  /* ---- MOLEKÜLLER ---------------------------------------------------
     Buradaki moleküller UYDURMA DEĞİL: atomların yerleri RDKit ile
     (MMFF) hesaplandı, 0,01 angström cinsinden; bağ sayıları gerçek.
     Tutulur, döndürülür, fırlatılır, çarpışır. Kenarda imlecin yanında
     açılan DNA; altta tıklayınca dalgalanan karbon örgü (grafen).
     Bunlar SÜS: bir yerleştirme sonucu ya da tedavi önerisi değil. ---- */

  const HAM = {
    temozolomid: ["C -366 53 0;N -222 39 0;N -152 157 0;N -27 156 0;C 41 39 0;C 175 3 0;C 290 93 0;N 409 28 0;O 283 215 0;N 187 -136 0;C 64 -181 0;N -28 -79 0;C -165 -87 0;O -220 -197 0;H -416 -44 0;H -396 109 89;H -396 109 -89;H 495 81 0;H 411 -74 0;H 34 -285 0",
      "0 1 1;1 2 1;2 3 2;3 4 1;4 5 2;5 6 1;6 7 1;6 8 2;5 9 1;9 10 2;10 11 1;11 12 1;12 13 2;12 1 1;11 4 1;0 14 1;0 15 1;0 16 1;7 17 1;7 18 1;10 19 1"],
    marizomib: ["C -91 -42 197;C -139 46 84;O -201 167 138;C -113 250 75;O -107 371 81;C -44 134 -5;C 109 140 2;O 151 129 137;C 182 36 -89;C 145 -108 -63;C 232 -201 -19;C 375 -173 12;C 407 -24 21;C 335 56 -87;N -96 121 -144;C -209 43 -153;O -276 30 -253;C -230 -26 -19;C -377 -27 25;C -462 -125 -55;Cl -626 -134 13;H -176 -85 252;H -32 14 270;H -30 -125 161;H 139 239 -33;H 237 173 146;H 150 57 -193;H 44 -140 -87;H 198 -304 -7;H 402 -221 107;H 437 -219 -66;H 515 -9 13;H 379 13 120;H 375 25 -185;H 360 163 -78;H -78 186 -220;H -194 -129 -32;H -383 -53 131;H -420 74 15;H -471 -96 -160;H -419 -226 -51",
      "0 1 1;1 2 1;2 3 1;3 4 2;3 5 1;5 6 1;6 7 1;6 8 1;8 9 1;9 10 2;10 11 1;11 12 1;12 13 1;5 14 1;14 15 1;15 16 2;15 17 1;17 18 1;18 19 1;19 20 1;5 1 1;13 8 1;17 1 1;0 21 1;0 22 1;0 23 1;6 24 1;7 25 1;8 26 1;9 27 1;10 28 1;11 29 1;11 30 1;12 31 1;12 32 1;13 33 1;13 34 1;14 35 1;17 36 1;18 37 1;18 38 1;19 39 1;19 40 1"],
    sitarabin: ["N -452 12 -90;C -327 -7 -38;C -294 44 95;C -170 19 138;N -79 -50 60;C 55 -68 119;O 110 64 142;C 215 88 45;C 183 214 -36;O 64 197 -113;C 227 -37 -42;O 364 -66 -75;C 170 -143 50;O 144 -268 -11;C -115 -95 -67;O -37 -157 -139;N -243 -72 -112;H -469 -46 -171;H -529 11 -24;H -367 100 153;H -136 55 235;H 38 -115 217;H 307 106 101;H 265 238 -104;H 166 299 32;H 47 281 -159;H 173 -30 -137;H 364 -157 -110;H 246 -165 126;H 80 -252 -84",
      "0 1 1;1 2 1;2 3 2;3 4 1;4 5 1;5 6 1;6 7 1;7 8 1;8 9 1;7 10 1;10 11 1;10 12 1;12 13 1;4 14 1;14 15 2;14 16 1;16 1 2;12 5 1;0 17 1;0 18 1;2 19 1;3 20 1;5 21 1;7 22 1;8 23 1;8 24 1;9 25 1;10 26 1;11 27 1;12 28 1;13 29 1"],
    fascaplysin: ["O -131 276 0;C -160 159 0;C -293 99 0;C -418 157 0;C -528 71 0;C -510 -69 0;C -383 -127 0;C -276 -39 0;N -137 -69 0;C -79 -190 0;C 61 -198 0;C 137 -79 0;C 277 -49 0;C 394 -128 0;C 519 -65 0;C 528 74 0;C 414 154 0;C 290 90 0;N 163 143 0;C 69 43 0;C -68 45 0;H -431 265 0;H -629 112 0;H -599 -133 0;H -372 -235 0;H -141 -278 0;H 111 -295 0;H 389 -236 0;H 610 -125 0;H 627 121 0;H 423 263 0;H 143 243 0",
      "0 1 2;1 2 1;2 3 2;3 4 1;4 5 2;5 6 1;6 7 2;7 8 1;8 9 2;9 10 1;10 11 2;11 12 1;12 13 2;13 14 1;14 15 2;15 16 1;16 17 2;17 18 1;18 19 1;19 20 2;20 1 1;7 2 1;20 8 1;19 11 1;17 12 1;3 21 1;4 22 1;5 23 1;6 24 1;9 25 1;10 26 1;13 27 1;14 28 1;15 29 1;16 30 1;18 31 1"],
    aeroplysinin: ["C -371 -38 -30;O -281 -59 79;C -151 -28 45;C -101 97 57;C 42 130 22;C 140 6 31;C 69 -124 1;C -64 -139 7;Br -139 -309 -25;C 262 32 -60;C 366 -72 -45;N 445 -155 -33;O 184 -1 168;O 43 187 -110;Br -201 244 117;H -383 68 -52;H -339 -92 -120;H -469 -77 -1;H 81 207 90;H 131 -211 -22;H 308 128 -33;H 232 37 -165;H 217 -91 186;H -20 261 -108",
      "0 1 1;1 2 1;2 3 2;3 4 1;4 5 1;5 6 1;6 7 2;7 8 1;5 9 1;9 10 1;10 11 3;5 12 1;4 13 1;3 14 1;7 2 1;0 15 1;0 16 1;0 17 1;4 18 1;6 19 1;9 20 1;9 21 1;12 22 1;13 23 1"],
    benzen: ["C -129 54 0;C -18 138 0;C 111 84 0;C 129 -54 0;C 18 -138 0;C -111 -84 0;H -229 96 0;H -31 246 0;H 198 150 0;H 229 -96 0;H 31 -246 0;H -198 -150 0",
      "0 1 1;1 2 2;2 3 1;3 4 2;4 5 1;5 0 2;0 6 1;1 7 1;2 8 1;3 9 1;4 10 1;5 11 1"],
  };
  const YAZI = {
    temozolomid: ["Temozolomid", "Glioblastom tedavisinde kullanılan ilaç", "Temozolomide", "A drug used to treat glioblastoma"],
    marizomib: ["Marizomib", "Deniz bakterisinden. Glioblastomda denendi, yaşam süresini uzatmadı", "Marizomib", "From a marine bacterium. Tested in glioblastoma; did not extend survival"],
    sitarabin: ["Sitarabin", "Deniz süngerindeki moleküllerden esinlenen lösemi ilacı", "Cytarabine", "A leukaemia drug inspired by sea sponge molecules"],
    fascaplysin: ["Fascaplysin", "Deniz süngerinden. Laboratuvarda CDK4 enzimini durduruyor", "Fascaplysin", "From a sea sponge. Blocks the CDK4 enzyme in the lab"],
    aeroplysinin: ["Aeroplysinin-1", "Aplysina aerophoba adlı deniz süngerinden", "Aeroplysinin-1", "From the sea sponge Aplysina aerophoba"],
    benzen: ["Benzen halkası", "Altı karbonlu halka. Pek çok ilacın iskeletinde var", "Benzene ring", "A six-carbon ring found in the skeleton of many drugs"],
  };
  const ATOM = { C: ["#98a3c4", 0.46], H: ["#eef2fb", 0.29], N: ["#4d7dff", 0.45], O: ["#ff4f5e", 0.43], Br: ["#b8502f", 0.6], Cl: ["#3fd98a", 0.55] };
  const HALE = { temozolomid: hx("#a98cff"), marizomib: hx("#3fd9c0"), sitarabin: hx("#7fd4ff"), fascaplysin: hx("#ff8fd0"), aeroplysinin: hx("#ffb86b"), benzen: hx("#8fa4ff") };
  const BAZ_RENK = ["#ff6b7d", "#5fd0ff", "#ffc65c", "#6fe3a1"], BAZ_HX = BAZ_RENK.map(hx);
  const RENK = {}; Object.keys(ATOM).forEach(function (e) { RENK[e] = hx(ATOM[e][0]); });
  const DERIN = 5;                       /* uzaklık sisinin basamağı */

  const MOL = {};
  Object.keys(HAM).forEach(function (ad) {
    const a = HAM[ad][0].split(";").map(function (s) { const p = s.split(" "); return { e: p[0], x: p[1] / 100, y: p[2] / 100, z: p[3] / 100 }; });
    const b = HAM[ad][1].split(";").map(function (s) { return s.split(" ").map(Number); });
    let r = 0; a.forEach(function (p) { r = enb(r, Math.hypot(p.x, p.y, p.z)); });
    MOL[ad] = { a: a, b: b, r: r };
  });

  /* TEK RESİM (atlas). Atomlar, fosfatlar ve çubuklar bir kez, uzaklık
     basamaklarıyla birlikte aynı tuvale çiziliyor; karede yalnızca bu
     resimden parça basılıyor. Aynı görüntüyü çizgi (stroke) olarak
     çizmek karede ~1800 ayrı şekil ediyordu ve eski ekran kartlarında
     saniyede 15 kareye düşürüyordu; tek resimden basılan parçaları
     ekran kartı toplu işliyor. */
  const TON = 9, HUCRE = 64;
  function _top_ciz(c, R, p) {
    daire(c, 32, 32, 30); c.fillStyle = yuvarlak(c, 32, 32, 0, 31, [[0, rgb(ac(R, 0.62 * p))], [0.3, rgb(ac(R, 0.12))], [0.72, rgb(koyult(R, 0.42))], [1, rgb(koyult(R, 0.74))]], -9, -11); c.fill();
    c.save(); daire(c, 32, 32, 30); c.clip();
    c.fillStyle = yuvarlak(c, 44, 52, 0, 28, [[0, "rgba(140,120,255," + 0.6 * p + ")"], [1, "rgba(140,120,255,0)"]]); c.fillRect(0, 0, 64, 64);
    c.strokeStyle = "rgba(127,212,255," + 0.5 * p + ")"; c.lineWidth = 2; c.beginPath(); c.arc(32, 32, 28.6, 0.3, 1.9); c.stroke(); c.restore();
    c.fillStyle = "rgba(255,255,255," + 0.9 * p + ")"; elips(c, 22, 19, 7.5, 4.6, -0.7); c.fill();
    c.fillStyle = "rgba(255,255,255," + 0.5 * p + ")"; daire(c, 32, 12.5, 1.8); c.fill();
  }
  function _atlas(d) {
    const top = Object.keys(ATOM).map(function (e) { return [e, hx(ATOM[e][0])]; }).concat([["f0", d.renk], ["f1", d.renk2]]);
    const cubuk = top.concat(BAZ_RENK.map(function (r, i) { return ["b" + i, hx(r)]; }));
    d.top = {}; d.cubuk = {};
    const n = top.length * DERIN, satir = Math.ceil(n / 15);
    d.atlas = damga(15 * HUCRE, satir * HUCRE + 22, 1, function (c) {
      let k = 0;
      top.forEach(function (t) {
        d.top[t[0]] = [];
        for (let i = 0; i < DERIN; i += 1, k += 1) {
          const sis = (1 - i / (DERIN - 1)) * 0.62, x = k % 15 * HUCRE, y = Math.floor(k / 15) * HUCRE;
          c.save(); c.translate(x, y); _top_ciz(c, karis(t[1], d.zemin, sis), 1 - sis); c.restore(); d.top[t[0]].push([x, y]);
        }
      });
      /* çubuk: yuvarlak görünsün diye enine gölgeli ince şerit */
      const y = satir * HUCRE + 2; k = 0;
      cubuk.forEach(function (t) {
        d.cubuk[t[0]] = [];
        for (let i = 0; i < TON; i += 1, k += 1) {
          const C = karis(d.zemin, t[1], i / (TON - 1)), x = k * 6 + 1;
          c.fillStyle = dikey(c, y, y + 18, [[0, rgb(koyult(C, 0.62))], [0.16, rgb(koyult(C, 0.18))], [0.34, rgb(ac(C, 0.5))], [0.5, rgb(C)], [0.8, rgb(koyult(C, 0.35))], [1, rgb(koyult(C, 0.68))]]);
          c.fillRect(x, y, 6, 18); d.cubuk[t[0]].push([x + 2, y]);
        }
      });
    });
  }
  function _top(c, d, ad, basamak, x, y, r) { const h = d.top[ad][basamak]; c.drawImage(d.atlas.t, h[0], h[1], 64, 64, x - r, y - r, r * 2, r * 2); }
  /** Çubuk basar; dönüşümü doğrudan yazar, iş bitince `_duz` çağrılmalı. */
  function _cubuk(c, d, ad, sis, x0, y0, x1, y1, kal) {
    if (x1 < x0) { let t = x0; x0 = x1; x1 = t; t = y0; y0 = y1; y1 = t; }      /* parlak yüz hep üstte */
    const dx = x1 - x0, dy = y1 - y0, u = Math.hypot(dx, dy); if (u < 0.3) return;
    const h = d.cubuk[ad][sis <= 0 ? 0 : sis >= 1 ? TON - 1 : Math.round(sis * (TON - 1))], o = d.olcek, a = dx / u * o, b = dy / u * o;
    c.setTransform(a, b, -b, a, x0 * o, y0 * o); c.drawImage(d.atlas.t, h[0], h[1], 2, 18, 0, -kal / 2, u, kal);
  }
  function _duz(c, d) { c.setTransform(d.olcek, 0, 0, d.olcek, 0, 0); }

  /* 3 boyutlu dönüş: m = m * dönüş(wx, wy, wz) */
  function _dondur(m, wx, wy, wz) {
    const a = Math.hypot(wx, wy, wz); if (a < 1e-6) return;
    const x = wx / a, y = wy / a, z = wz / a, k = cos(a), g = sin(a), t = 1 - k;
    const r = [t * x * x + k, t * x * y - g * z, t * x * z + g * y, t * x * y + g * z, t * y * y + k, t * y * z - g * x, t * x * z - g * y, t * y * z + g * x, t * z * z + k];
    const n = [];
    for (let i = 0; i < 3; i += 1) for (let j = 0; j < 3; j += 1) n.push(r[i * 3] * m[j] + r[i * 3 + 1] * m[3 + j] + r[i * 3 + 2] * m[6 + j]);
    /* yuvarlama hatası birikmesin: satırları dik tut */
    let u = Math.hypot(n[0], n[1], n[2]); for (let j = 0; j < 3; j += 1) n[j] /= u;
    const dt = n[0] * n[3] + n[1] * n[4] + n[2] * n[5]; for (let j = 0; j < 3; j += 1) n[3 + j] -= dt * n[j];
    u = Math.hypot(n[3], n[4], n[5]); for (let j = 0; j < 3; j += 1) n[3 + j] /= u;
    n[6] = n[1] * n[5] - n[2] * n[4]; n[7] = n[2] * n[3] - n[0] * n[5]; n[8] = n[0] * n[4] - n[1] * n[3];
    for (let j = 0; j < 9; j += 1) m[j] = n[j];
  }

  function _yeni(d, ad, x, y, t) {
    const M = MOL[ad], q = [1, 0, 0, 0, 1, 0, 0, 0, 1], b = d.birim * (ad === "benzen" ? 1.15 : 1);
    _dondur(q, rast(-0.7, 0.7), rast(-0.7, 0.7), rast(-0.6, 0.6));
    return { ad: ad, M: M, x: x, y: y, vx: rast(-9, 9), vy: rast(-9, 9), q: q, wx: rast(-0.2, 0.2), wy: rast(0.25, 0.5), wz: rast(-0.1, 0.1),
             b: b, r: M.r * b, t: t, yon: 1, parla: 0, uc: M.a.map(function () { return [rast(-1, 1) * 13, rast(-1, 1) * 13, rast(-1, 1) * 9, rast(0, 0.45)]; }) };
  }

  /** Bir molekül: atom ve bağlar uzaktan yakına sıralanıp çizilir. */
  function _molekul_ciz(c, d, m) {
    const M = m.M, q = m.q, n = M.a.length, P = m.P || (m.P = M.a.map(function () { return {}; })), is = m.is || (m.is = []);
    const H = HALE[m.ad];
    c.globalCompositeOperation = "lighter"; isik(c, m.x, m.y, m.r * 1.9, H, 0.2 + m.parla * 0.5); c.globalCompositeOperation = "source-over";
    is.length = 0;
    for (let i = 0; i < n; i += 1) {
      const a = M.a[i], u = m.uc[i], k = 1 - Math.pow(1 - sikistir(0, 1, (m.t - u[3]) / 0.5), 3), ters = 1 - k;
      const ax = a.x + u[0] * ters, ay = a.y + u[1] * ters, az = a.z + u[2] * ters, p = P[i];
      const x = q[0] * ax + q[1] * ay + q[2] * az, y = q[3] * ax + q[4] * ay + q[5] * az, z = q[6] * ax + q[7] * ay + q[8] * az;
      const f = 1 / (1 - z * 0.022);
      p.x = m.x + x * m.b * f; p.y = m.y + y * m.b * f; p.z = z; p.f = f; p.k = k; p.i = i; p.e = a.e; p.bag = null; is.push(p);
    }
    const bg = m.bag || (m.bag = M.b.map(function (b) { return { bag: b }; }));
    bg.forEach(function (o) { o.z = (P[o.bag[0]].z + P[o.bag[1]].z) / 2 - 0.05; is.push(o); });
    is.sort(function (a, b) { return a.z - b.z; });
    const bir = sikistir(0, 1, (m.t - 0.8) / 0.2);
    for (let i = 0; i < is.length; i += 1) {
      const o = is[i], sis = sikistir(0, 1, 0.5 + o.z / (M.r * 1.5));
      if (o.bag) {
        if (bir <= 0) continue;
        const a = P[o.bag[0]], b = P[o.bag[1]], kat = o.bag[2], ux = b.x - a.x, uy = b.y - a.y, u = Math.hypot(ux, uy) || 1;
        const nx = -uy / u, ny = ux / u, f = (a.f + b.f) / 2, kal = m.b * f * (kat > 1 ? 0.15 : 0.23), ar = kat > 1 ? m.b * f * 0.15 : 0;
        const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
        for (let k = 0; k < (kat > 1 ? kat : 1); k += 1) {
          const s = kat === 1 ? 0 : (k - (kat - 1) / 2) * 2 * ar, dx = nx * s, dy = ny * s;
          const t = 0.38 + sis * 0.62;
          if (a.e === b.e && bir === 1) _cubuk(c, d, a.e, t, a.x + dx, a.y + dy, b.x + dx, b.y + dy, kal * 1.15);
          else {
            _cubuk(c, d, a.e, t, a.x + dx, a.y + dy, kar(a.x, mx, bir) + dx, kar(a.y, my, bir) + dy, kal * 1.15);
            _cubuk(c, d, b.e, t, b.x + dx, b.y + dy, kar(b.x, mx, bir) + dx, kar(b.y, my, bir) + dy, kal * 1.15);
          }
        }
      } else {
        if (i && is[i - 1].bag) _duz(c, d);
        const r = ATOM[o.e][1] * m.b * o.f * (1 + m.parla * 0.12);
        if (o.k < 1) { c.globalCompositeOperation = "lighter"; isik(c, o.x, o.y, r * 3, RENK[o.e], 0.6 * (1 - o.k)); c.globalCompositeOperation = "source-over"; c.globalAlpha = sikistir(0, 1, m.t * 4); }
        _top(c, d, o.e, Math.round(sis * (DERIN - 1)), o.x, o.y, r); c.globalAlpha = 1;
      }
    }
    _duz(c, d);
  }

  function _etiket(c, d, m) {
    const Y = YAZI[m.ad], k = ingilizce() ? 2 : 0, a = m.et;
    const gen = d.bant ? d.w - 24 : enk(290, d.kenar - 24);
    c.save(); c.globalAlpha = a; c.font = "400 14px system-ui, 'Segoe UI', sans-serif"; c.textAlign = "left"; c.textBaseline = "alphabetic";
    const sat = []; let s = "";
    Y[k + 1].split(" ").forEach(function (w) { const y = s ? s + " " + w : w; if (s && c.measureText(y).width > gen - 28) { sat.push(s); s = w; } else s = y; }); sat.push(s);
    let en = 0; sat.forEach(function (x) { en = enb(en, c.measureText(x).width); });
    c.font = "700 16px system-ui, 'Segoe UI', sans-serif"; en = enb(en, c.measureText(Y[k]).width) + 28;
    const yuk = 38 + sat.length * 19, sol = m.x < d.w / 2, x0 = d.bant ? 12 : sol ? 12 : d.sag + 12, x1 = d.bant ? d.w - 12 : sol ? d.sol - 12 : d.w - 12;
    const x = sikistir(x0, enb(x0, x1 - en), m.x - en / 2), alt = m.y + m.r * 0.8 + yuk + 14 < d.h, y = alt ? m.y + m.r * 0.72 + 10 : enb(8, m.y - m.r * 0.72 - yuk - 10);
    c.beginPath(); if (c.roundRect) c.roundRect(x, y, en, yuk, 9); else c.rect(x, y, en, yuk);
    c.fillStyle = "rgba(15,17,28,.93)"; c.fill(); c.strokeStyle = rgb(HALE[m.ad], 0.9); c.lineWidth = 1.5; c.stroke();
    c.fillStyle = "#ffffff"; c.fillText(Y[k], x + 14, y + 24);
    c.font = "400 14px system-ui, 'Segoe UI', sans-serif"; c.fillStyle = "#cfd5e6"; sat.forEach(function (t, i) { c.fillText(t, x + 14, y + 44 + i * 19); });
    c.restore();
  }

  /* -- DNA: sağ elli sarmal, 10,5 basamakta bir tur; baz çiftleri gerçek
     eşleşmesiyle (A-T, G-C) -- */
  const BAZ = [[0, 1], [1, 0], [2, 3], [3, 2]];          /* BAZ_RENK sırası: A, T, G, C */
  function _dna_ciz(c, d, D) {
    const n = Math.ceil(D.boy / D.adim) + 4, R = D.R, ip = [[], []], don = d.zaman * 0.35 + d.kay * 9 + D.faz;
    for (let i = 0; i < n; i += 1) {
      const t = (i - 2) * D.adim, a = i * PI2 / 10.5 + don, kv = sin(t * 0.005 + D.faz + d.zaman * 0.2) * D.kiv;
      const mx = D.yat ? t : D.x + kv + (t - D.boy / 2) * D.egim, my = D.yat ? D.x + kv : t;
      const g = yakinlik(mx, my, 170), y = D.ac[i] = kar(D.ac[i] || 0, g > 0 ? yum(0, 0.7, g) : 0, 0.1);   /* imlecin yanında fermuar gibi açılır */
      for (let j = 0; j < 2; j += 1) {
        const b = a + j * 2.5, w = kar(cos(b), j ? -1.35 : 1.35, y) * R, z = sin(b) * (1 - y);
        ip[j].push({ x: D.yat ? mx : mx + w, y: D.yat ? my - w : my, z: z, ay: y });
      }
    }
    const is = [];
    for (let i = 0; i < n; i += 1) {
      is.push({ z: (ip[0][i].z + ip[1][i].z) / 2, tur: 1, i: i });
      for (let j = 0; j < 2; j += 1) { is.push({ z: ip[j][i].z + 0.06, tur: 2, i: i, j: j }); if (i) is.push({ z: (ip[j][i].z + ip[j][i - 1].z) / 2, tur: 0, i: i, j: j }); }
    }
    is.sort(function (a, b) { return a.z - b.z; });
    is.forEach(function (o) {
      const sis = 0.3 + 0.7 * (o.z + 1) / 2;
      if (o.tur === 1) {
        const p = ip[0][o.i], q = ip[1][o.i], B = BAZ[(o.i * 7 + (o.i >> 2)) % 4], k = kar(0.485, 0.3, p.ay);
        for (let j = 0; j < 2; j += 1) {
          const g = j ? q : p, f = j ? p : q, x1 = kar(g.x, f.x, k), y1 = kar(g.y, f.y, k);
          _cubuk(c, d, "b" + B[j], sis, g.x, g.y, x1, y1, R * 0.17);
          if (p.ay > 0.25) { _duz(c, d); c.globalCompositeOperation = "lighter"; isik(c, x1, y1, R * 0.34, BAZ_HX[B[j]], p.ay * 0.8); c.globalCompositeOperation = "source-over"; }
        }
      } else if (o.tur === 0) {
        const p = ip[o.j][o.i - 1], q = ip[o.j][o.i]; _cubuk(c, d, "f" + o.j, sis, p.x, p.y, q.x, q.y, R * 0.27);
      } else {
        const p = ip[o.j][o.i]; _duz(c, d); _top(c, d, "f" + o.j, Math.round((sis - 0.3) / 0.7 * (DERIN - 1)), p.x, p.y, R * 0.19 * (0.8 + 0.3 * sis));
      }
    });
    _duz(c, d);
  }

  /* -- karbon örgü: eğik duran grafen yaprağı, dalgalanıyor -- */
  function _orgu_kur(d) {
    const a = [], b = [], k = {}, sut = d.sade ? 26 : 50, sat = 12;
    for (let j = 0; j < sat; j += 1) for (let i = 0; i < sut; i += 1) {
      const x = (i - sut / 2) * sqrt(3) / 2, z = j * 1.5 + ((i + j) % 2 ? 0.5 : 0); k[i + "," + j] = a.length; a.push({ x: x, z: z });
    }
    for (let j = 0; j < sat; j += 1) for (let i = 0; i < sut; i += 1) {
      if (i + 1 < sut) b.push([k[i + "," + j], k[(i + 1) + "," + j]]);
      if ((i + j) % 2 && j + 1 < sat) b.push([k[i + "," + j], k[i + "," + (j + 1)]]);
    }
    return { a: a, b: b };
  }
  function _orgu_ciz(c, d, s) {
    const O = d.orgu, w = d.w, h = d.h, bir = w / (d.sade ? 13 : 24), u0 = d.bant ? 0.7 : 0.8;
    for (let i = d.dalga.length - 1; i >= 0; i -= 1) { d.dalga[i].t += s; if (d.dalga[i].t > 4) d.dalga.splice(i, 1); }
    O.a.forEach(function (p) {
      const der = 1 / (1 + p.z * 0.078), x = w / 2 + p.x * bir * der * 1.55, yb = kar(h * u0, h * 1.03, (der - 0.4) / 0.6);
      let y = sin(p.x * 0.55 + d.zaman * 0.9) * 0.16 + cos(p.z * 0.7 - d.zaman * 0.7) * 0.14, g = 0;
      const im = yakinlik(x, yb, 190); y += im * 0.75; g += im;
      d.dalga.forEach(function (q) { const m = Math.hypot((x - q.x) / bir, p.z * 0.6), f = m - q.t * 5.5, e = Math.exp(-f * f * 0.9) * enb(0, 1 - q.t / 4); y += e * 1.2; g += e; });
      p.sx = x; p.sy = yb - y * bir * der * 0.8; p.g = enk(1, g); p.d = der;
    });
    /* metnin arkasında ve ekran dışında kalanlar basılmıyor */
    O.a.forEach(function (p) { p.gor = p.sy < h + 20 && p.sx > -30 && p.sx < w + 30 && (d.bant || p.sx < d.sol + 60 || p.sx > d.sag - 60); });
    O.b.forEach(function (b) { const p = O.a[b[0]], q = O.a[b[1]]; if (p.gor && q.gor) _cubuk(c, d, "f0", 0.28 + (p.d - 0.4) * 0.7, p.sx, p.sy, q.sx, q.sy, 0.8 + p.d * 3.4); });
    _duz(c, d);
    c.globalCompositeOperation = "lighter"; c.lineWidth = 2.4;
    O.b.forEach(function (b) { const p = O.a[b[0]], q = O.a[b[1]], g = (p.g + q.g) / 2; if (g < 0.06 || !p.gor || !q.gor) return; c.strokeStyle = rgb(d.renk2, g * 0.8); hat(c, p.sx, p.sy, q.sx, q.sy); });
    O.a.forEach(function (p) { if (p.g > 0.05 && p.gor) isik(c, p.sx, p.sy, bir * p.d * 0.7, d.renk2, p.g); });
    c.globalCompositeOperation = "source-over";
    for (let i = O.a.length - 1; i >= 0; i -= 1) { const p = O.a[i]; if (p.gor) _top(c, d, "C", enk(DERIN - 1, Math.floor((p.d - 0.4) / 0.6 * DERIN)), p.sx, p.sy, bir * p.d * 0.155); }
  }

  return {
    kur: function (d) {
      const w = d.w, h = d.h, o = d.o, B = d.bant, k = d.kenar;
      d.zemin = tema_rengi("--zemin", "#0f1117"); d.renk = tema_rengi("--mur", "#a98cff"); d.renk2 = tema_rengi("--bag", "#7fd4ff");
      _atlas(d);
      /* arka plan: mor ve turkuaz bulutlar, bulanık uzak halkalar */
      d.fon = damga(w, h, 0.5, function (c) {
        const g = gurultu(7), r = tohum(21);
        c.fillStyle = rgb(d.zemin); c.fillRect(0, 0, w, h);
        for (let i = 0; i < 90; i += 1) {
          const x = r(0, w), y = r(0, h), q = g(x / 300, y / 300, 3), R = karis(d.renk, r() < 0.45 ? d.renk2 : hx("#ff7ac8"), r(0, 0.8)), b = r(90, 260) * enb(0.6, o);
          c.fillStyle = yuvarlak(c, x, y, 0, b, [[0, rgb(R, 0.3 * yum(0.35, 0.7, q))], [1, rgb(R, 0)]]); c.fillRect(x - b, y - b, b * 2, b * 2);
        }
        for (let i = 0; i < 26; i += 1) {
          const x = r(0, w), y = r(0, h * 0.8), b = r(9, 30) * enb(0.7, o), a = r(0, 1);
          c.strokeStyle = rgb(r() < 0.5 ? d.renk : d.renk2, r(0.08, 0.2)); c.lineWidth = b * 0.2; c.beginPath();
          for (let j = 0; j < 6; j += 1) c.lineTo(x + cos(a + j * PI2 / 6) * b, y + sin(a + j * PI2 / 6) * b); c.closePath(); c.stroke();
        }
      });
      d.birim = B ? enk(12.5, h / 15) : enk(26 * o, k / 15.5);
      d.dna = B ? [{ yat: true, x: h * 0.24, boy: w, R: h * 0.13, adim: 13, kiv: 8, egim: 0, faz: 0, ac: [] }]
        : [{ x: k * 0.2, boy: h, R: k * 0.115, adim: 17 * enb(0.7, o), kiv: k * 0.03, egim: 0.05, faz: 0, ac: [] },
           { x: w - k * 0.2, boy: h, R: k * 0.115, adim: 17 * enb(0.7, o), kiv: k * 0.03, egim: -0.05, faz: 2, ac: [] }];
      d.orgu = _orgu_kur(d); d.dalga = [];
      const yer = B ? [["temozolomid", 0.24, 0.66], ["marizomib", 0.74, 0.66]]
        : [["temozolomid", k * 0.6 / w, 0.2], ["sitarabin", k * 0.52 / w, 0.52], ["marizomib", (d.sag + k * 0.42) / w, 0.24], ["fascaplysin", (d.sag + k * 0.5) / w, 0.6], ["benzen", k * 0.66 / w, 0.77]];
      d.mol = yer.map(function (q) { return _yeni(d, q[0], q[1] * w, q[2] * h, d.zaman > 20.5 ? 1 : 0); });      /* zaman 20'den başlar: ilk açılışta atomlar uçup birleşir */
      if (d.zaman <= 20.5) d.mol.forEach(function (m, i) { m.t = -0.25 * i; });
      d.sira = 4; d.su = [];
      for (let i = 0; i < (d.sade ? 8 : 20); i += 1) d.su.push({ x: rast(0, w), y: rast(0, h), a: rast(0, 6), w: rast(-0.5, 0.5), vx: rast(-7, 7), vy: rast(-9, -2), b: rast(3.2, 7) * enb(0.75, o) });
      d.kiv = []; d.tutulan = null;
    },

    ciz: function (c, d, s) {
      const w = d.w, h = d.h, z = d.zaman;
      c.drawImage(d.fon.t, -24 - fare.sx * 12, -16 - fare.sy * 8, w + 48, h + 32);
      d.dna.forEach(function (D) { _dna_ciz(c, d, D); });
      _orgu_ciz(c, d, s);

      /* su molekülleri: imleçten kaçıyor */
      d.su.forEach(function (q) {
        const g = yakinlik(q.x, q.y, 120); if (g > 0) { const u = Math.hypot(q.x - fare.x, q.y - fare.y) || 1; q.vx += (q.x - fare.x) / u * g * 260 * s; q.vy += (q.y - fare.y) / u * g * 260 * s; q.w += g * s * 5; }
        q.vx = kar(q.vx, sikistir(-9, 9, q.vx), enk(1, s)); q.vy = kar(q.vy, sikistir(-9, 9, q.vy), enk(1, s)); q.w *= 1 - 0.2 * s;
        q.x = (q.x + q.vx * s + w + 40) % (w + 40); q.y = (q.y + q.vy * s + h + 40) % (h + 40); q.a += q.w * s;
        const x = q.x - 20, y = q.y - 20, b = q.b; c.globalAlpha = 0.85;
        [-0.91, 0.91].forEach(function (e) { const r = b * 0.66; _top(c, d, "H", 2, x + cos(q.a + e) * b * 1.1, y + sin(q.a + e) * b * 1.1, r); });
        _top(c, d, "O", 3, x, y, b); c.globalAlpha = 1;
      });

      /* hareket */
      let yakin = null, en = 1;
      d.mol.forEach(function (m) {
        const u = Math.hypot(m.x - fare.x, m.y - fare.y) / (m.r * 0.95);
        if (fare.var_mi && u < en && m.t >= 1) { en = u; yakin = m; }
        m.parla = enb(0, m.parla - s * 1.4);
        if (!s && m.yon > 0) m.t = 1;                  /* hareket azaltılmışsa kurulu göster */
        if (m.yon < 0) { m.t -= s * 1.7; if (m.t <= 0) { if (m.sil) m.bitti = true; else { m.yon = 1; const y = _yeni(d, m.sonra, m.x, m.y, 0); m.ad = y.ad; m.M = y.M; m.b = y.b; m.r = y.r; m.uc = y.uc; m.P = m.bag = null; } } }
        else if (m.t < 1) { m.t += s * 0.72; if (m.t >= 1) { m.t = 1; m.parla = 1; } }
        if (m === d.tutulan) {
          const e = enk(1, s * 14); m.vx = (fare.x - d.tx - m.x) * e / (s || 1); m.vy = (fare.y - d.ty - m.y) * e / (s || 1); m.x += m.vx * s; m.y += m.vy * s;
          m.wy = kar(m.wy, sikistir(-14, 14, m.vx * 0.016), enk(1, s * 9)); m.wx = kar(m.wx, sikistir(-14, 14, -m.vy * 0.016), enk(1, s * 9));
        } else {
          /* imleç yanından geçerken döndürüyor */
          if (fare.var_mi && u < 1.25) { m.wy += sikistir(-900, 900, fare.vx) * 0.012 * s; m.wx -= sikistir(-900, 900, fare.vy) * 0.012 * s; }
          const hz = Math.hypot(m.vx, m.vy), sur = hz > 26 ? 0.55 : 1; m.vx *= Math.pow(sur, s); m.vy *= Math.pow(sur, s);
          if (hz < 6) { m.vx += rast(-16, 16) * s * 4; m.vy += rast(-16, 16) * s * 4; }
          const wz = Math.hypot(m.wx, m.wy, m.wz); if (wz > 0.6) { const f = Math.pow(0.55, s); m.wx *= f; m.wy *= f; m.wz *= f; }
          m.x += m.vx * s; m.y += m.vy * s;
          const pay = m.r * 0.72, ust = d.bant ? m.r * 0.55 : m.r * 0.72, alt = h - (d.bant ? m.r * 0.55 : m.r * 0.6);
          if (m.x < pay) { m.x = pay; m.vx = abs(m.vx) * 0.8; m.wz += m.vy * 0.004; } if (m.x > w - pay) { m.x = w - pay; m.vx = -abs(m.vx) * 0.8; m.wz -= m.vy * 0.004; }
          if (m.y < ust) { m.y = ust; m.vy = abs(m.vy) * 0.8; } if (m.y > alt) { m.y = alt; m.vy = -abs(m.vy) * 0.8; d.dalga.push({ x: m.x, t: 0 }); if (d.dalga.length > 5) d.dalga.shift(); }
          /* metin sütununda oyalanmasın: hızı yetmezse yakın kenara döner */
          if (!d.bant && m.x > d.sol - pay && m.x < d.sag + pay) {
            const yon = hz > 160 ? (m.vx > 0 ? 1 : -1) : m.x < w / 2 ? -1 : 1, ic = m.x > d.sol && m.x < d.sag; m.vx += yon * (ic ? 260 : 46) * s;
          }
        }
        _dondur(m.q, m.wx * s, m.wy * s, m.wz * s);
      });
      d.mol = d.mol.filter(function (m) { return !m.bitti; });
      /* çarpışma */
      for (let i = 0; i < d.mol.length; i += 1) for (let j = i + 1; j < d.mol.length; j += 1) {
        const a = d.mol[i], b = d.mol[j], x = b.x - a.x, y = b.y - a.y, u = Math.hypot(x, y) || 1, r = (a.r + b.r) * 0.7;
        if (u >= r) continue;
        const nx = x / u, ny = y / u, v = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny, it = (r - u) * enk(1, s * 5) / 2;
        if (a !== d.tutulan) { a.x -= nx * it; a.y -= ny * it; } if (b !== d.tutulan) { b.x += nx * it; b.y += ny * it; }
        if (v < 0) {
          const g = -v * 0.9; if (a !== d.tutulan) { a.vx -= g * nx; a.vy -= g * ny; } if (b !== d.tutulan) { b.vx += g * nx; b.vy += g * ny; }
          const t = ((b.vx - a.vx) * -ny + (b.vy - a.vy) * nx) * 0.006; a.wz += t; b.wz -= t; a.wy += g * 0.006; b.wx += g * 0.006;
          if (g > 60) { a.parla = b.parla = 1; const kx = a.x + nx * a.r * 0.7, ky = a.y + ny * a.r * 0.7; for (let k = 0; k < 18; k += 1) d.kiv.push({ x: kx, y: ky, vx: rast(-190, 190), vy: rast(-190, 190), t: 0, r: k % 2 ? HALE[a.ad] : HALE[b.ad] }); }
        }
      }

      if (d.tutulan) yakin = d.tutulan;
      d.mol.forEach(function (m) { m.et = kar(m.et || 0, m === yakin && !d.tutulan ? 1 : 0, enk(1, s * 9)); if (m !== yakin) _molekul_ciz(c, d, m); });
      if (yakin) { yakin.parla = enb(yakin.parla, 0.4); _molekul_ciz(c, d, yakin); }
      c.globalCompositeOperation = "lighter";
      for (let i = d.kiv.length - 1; i >= 0; i -= 1) { const k = d.kiv[i]; k.t += s; if (k.t > 0.7) { d.kiv.splice(i, 1); continue; } k.x += k.vx * s; k.y += k.vy * s; isik(c, k.x, k.y, 9, k.r, 1 - k.t / 0.7); }
      c.globalCompositeOperation = "source-over";
      d.mol.forEach(function (m) { if (m.et > 0.02) _etiket(c, d, m); });
    },

    bul: function (d, x, y) {
      let en = 1, k = null; d.mol.forEach(function (m) { const u = Math.hypot(m.x - x, m.y - y) / (m.r * 0.95); if (u < en && m.yon > 0) { en = u; k = m; } }); return k;
    },
    tut: function (d, x, y) {
      if (!d.bant && x > d.sol && x < d.sag) return false;      /* metin seçimi bozulmasın */
      const m = this.bul(d, x, y); if (!m) return false;
      d.tutulan = m; d.tx = x - m.x; d.ty = y - m.y; return true;
    },
    birak: function (d) {
      const m = d.tutulan; d.tutulan = null; if (!m) return;
      const v = Math.hypot(m.vx, m.vy); if (v > 1500) { m.vx *= 1500 / v; m.vy *= 1500 / v; }
    },
    tiklandi: function (d, x, y) {
      const sira = Object.keys(MOL), m = this.bul(d, x, y);
      d.dalga.push({ x: x, t: 0 }); if (d.dalga.length > 5) d.dalga.shift();
      if (m && (d.bant || x < d.sol || x > d.sag)) {            /* üstüne tıklanan dağılıp başka moleküle dönüşür */
        m.yon = -1; m.t = 1; m.sonra = sira[(sira.indexOf(m.ad) + 1) % sira.length]; return;
      }
      if (!d.bant && x > d.sol - 60 && x < d.sag + 60) x = x < d.w / 2 ? d.sol * 0.55 : d.sag + d.kenar * 0.45;
      const ad = sira[d.sira % sira.length]; d.sira += 1;
      d.mol.push(_yeni(d, ad, x, sikistir(40, d.h - 40, y), 0));
      const cok = d.bant ? 4 : d.sade ? 5 : 8, canli = d.mol.filter(function (q) { return !q.sil; });
      if (canli.length > cok) { canli[0].sil = true; canli[0].yon = -1; canli[0].t = enk(1, canli[0].t); }
    },
  };
});
