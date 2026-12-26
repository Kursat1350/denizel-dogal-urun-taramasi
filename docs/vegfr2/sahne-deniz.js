/* OnkoSilico — DENİZ SAHNESİ (A78).
 * `sahneler.js` bu dosyayı indirir ve tema seçilince kurar; ortak aletler
 * ondan gelir. Klasik betik; dışarıdan hiçbir şey inmez. */
window.OnkoSahne.ekle("deniz", function (A) {
  "use strict";
  const { sin, cos, abs, sqrt, enk, enb, PI2, fare, sikistir, kar, yum, rast,
          tohum, hx, rgb, karis, ac, koyult, tema_rengi, dikey, yatay,
          yuvarlak, damga, bas, isik, gurultu, doku, dokula, yol, egri, daire,
          elips, hat, dilimle, yakinlik, ingilizce } = A;
  const BEYAZ = [255, 255, 255];

  /* ---- DENİZ: DALIŞ -------------------------------------------------
     Sayfanın başı su yüzeyi (güneş huzmeleri, sardalya sürüsü,
     kaplumbağa), ortası resif duvarı (mercan, sünger, denizanası,
     balon balığı), sonu dip (batık gemi, hazine, yengeç, fener balığı).
     İmleç suda ışıldayan planktonları uyandırıyor; bu gerçek bir olay
     (biyolüminesans), süs değil. ------------------------------------ */

  /* su rengi: dünyanın derinliğine göre (0 yüzey, 1 dip) */
  var SU = [[0, hx("#27a4b4")], [0.16, hx("#12788f")], [0.42, hx("#0a4b68")],
            [0.72, hx("#062c47")], [1, hx("#03182a")]];
  function su(t) {
    for (var i = 1; i < SU.length; i += 1) {
      if (t <= SU[i][0]) {
        return karis(SU[i - 1][1], SU[i][1],
                     (t - SU[i - 1][0]) / (SU[i][0] - SU[i - 1][0]));
      }
    }
    return SU[SU.length - 1][1];
  }
  var MERCAN = ["#ff6f7d", "#ff9a4d", "#e45fc0", "#8f6bf2", "#ffd05c",
                "#4fd8b4", "#f0506a"].map(hx);

  /* -- resifin parçaları: hepsi (x, y) noktasından YUKARI büyür -- */

  function _dal_mercan(c, x, y, boy, aci, renk, r) {
    (function dal(x0, y0, a, u, k, n) {
      var x1 = x0 + cos(a) * u, y1 = y0 + sin(a) * u;
      c.strokeStyle = rgb(karis(koyult(renk, 0.45), ac(renk, 0.25), 1 - n / 6));
      c.lineWidth = k; hat(c, x0, y0, x1, y1);
      c.strokeStyle = rgb(ac(renk, 0.5), 0.4);
      c.lineWidth = k * 0.28; hat(c, x0 - k * 0.2, y0, x1 - k * 0.2, y1);
      if (n <= 0) {
        c.fillStyle = rgb(ac(renk, 0.6)); daire(c, x1, y1, k * 0.62); c.fill();
        return;
      }
      var kac = r() < 0.35 ? 3 : 2;
      for (var i = 0; i < kac; i += 1) {
        dal(x1, y1, a + (i - (kac - 1) / 2) * r(0.55, 0.85) + r(-0.15, 0.15),
            u * r(0.68, 0.86), k * 0.72, n - 1);
      }
    })(x, y, aci, boy * 0.26, boy * 0.085, 5);
  }

  function _yelpaze(c, x, y, boy, aci, renk, r) {
    (function dal(x0, y0, a, u, k, n) {
      var x1 = x0 + cos(a) * u, y1 = y0 + sin(a) * u;
      c.strokeStyle = rgb(karis(renk, ac(renk, 0.45), 1 - n / 8), 0.95);
      c.lineWidth = k; hat(c, x0, y0, x1, y1);
      if (n <= 0) return;
      dal(x1, y1, a + r(0.12, 0.42), u * r(0.76, 0.92), k * 0.74, n - 1);
      dal(x1, y1, a - r(0.12, 0.42), u * r(0.76, 0.92), k * 0.74, n - 1);
    })(x, y, aci, boy * 0.19, boy * 0.05, 7);
  }

  function _sunger(c, x, y, boy, aci, renk, r) {
    var n = 3 + Math.floor(r(0, 4)), b = [];
    for (var i = 0; i < n; i += 1) b.push(r(0.55, 1));
    b.forEach(function (u, i) {
      var g = boy * r(0.1, 0.15), h = boy * u;
      c.save();
      c.translate(x + (i - (n - 1) / 2) * boy * 0.17, y + 3);
      c.rotate(aci + Math.PI / 2 + (i - (n - 1) / 2) * 0.13);
      c.fillStyle = yatay(c, -g, g, [[0, rgb(koyult(renk, 0.55))],
        [0.3, rgb(ac(renk, 0.15))], [0.6, rgb(renk)], [1, rgb(koyult(renk, 0.6))]]);
      egri(c, [-g * 0.7, 0, -g * 0.8, -h * 0.4, -g * 1.15, -h * 0.7, -g, -h,
               -g * 0.4, -h * 1.02, g * 0.4, -h * 1.02, g, -h,
               g * 1.15, -h * 0.7, g * 0.8, -h * 0.4, g * 0.7, 0]);
      c.fill();
      c.strokeStyle = rgb(koyult(renk, 0.5), 0.35); c.lineWidth = 1;
      for (var k = 1; k < 7; k += 1) {
        c.beginPath();
        c.ellipse(0, -h * k / 7.5, g * 0.92, g * 0.22, 0, 0.1, Math.PI - 0.1);
        c.stroke();
      }
      c.fillStyle = rgb(ac(renk, 0.35)); elips(c, 0, -h, g, g * 0.36); c.fill();
      c.fillStyle = rgb(koyult(renk, 0.8)); elips(c, 0, -h, g * 0.68, g * 0.22); c.fill();
      c.restore();
    });
  }

  function _beyin(c, x, y, boy, aci, renk, r) {
    var a = boy * 0.42, b = boy * 0.32;
    c.save(); c.translate(x, y + 4);
    c.beginPath(); c.ellipse(0, 0, a, b, 0, Math.PI, 0); c.closePath();
    c.fillStyle = yuvarlak(c, 0, 0, 0, a * 1.1, [[0, rgb(ac(renk, 0.3))],
      [0.6, rgb(renk)], [1, rgb(koyult(renk, 0.65))]], -a * 0.3, -b * 0.7);
    c.fill(); c.clip();
    c.lineWidth = boy * 0.022;
    for (var i = 0; i < 9; i += 1) {
      var q = 1 - i / 9.5, f = r(0, 6), k;
      c.beginPath();
      for (k = 0; k <= 40; k += 1) {
        var t = Math.PI + (k / 40) * Math.PI;
        var u = q + sin(k * 1.1 + f) * 0.035;
        c.lineTo(cos(t) * a * u, sin(t) * b * u);
      }
      c.strokeStyle = rgb(i % 2 ? koyult(renk, 0.55) : ac(renk, 0.4), 0.6);
      c.stroke();
    }
    c.restore();
  }

  function _anemon(c, x, y, boy, aci, renk, r) {
    for (var i = 0; i < 34; i += 1) {
      var a = aci + r(-1.25, 1.25), u = boy * r(0.28, 0.44);
      var ex = x + cos(a) * u, ey = y + sin(a) * u;
      c.strokeStyle = rgb(karis(koyult(renk, 0.35), ac(renk, 0.2), i / 34));
      c.lineWidth = boy * 0.045;
      c.beginPath(); c.moveTo(x + r(-6, 6), y);
      c.quadraticCurveTo(x + cos(a) * u * 0.5 + r(-8, 8), y + sin(a) * u * 0.6, ex, ey);
      c.stroke();
      c.fillStyle = rgb(ac(renk, 0.6)); daire(c, ex, ey, boy * 0.032); c.fill();
    }
  }
  var RESIF = [_dal_mercan, _yelpaze, _sunger, _beyin, _anemon, _dal_mercan, _sunger];

  /** Bir yandaki resif duvarı (sol yan için; sağ yan aynalanır). */
  function _duvar(gen, boy, taban, raflar, o, n, tas) {
    return damga(gen, boy, 1.25, function (c) {
      var r = tohum(n), g = gurultu(n + 5), y, i, k;
      function kenar(y0) {
        var x = taban * (0.55 + g(y0 / (95 * o), 3, 4) * 0.9);
        for (var q = 0; q < raflar.length; q += 1) {
          var f = raflar[q], u = y0 - f[0];
          if (u > -10 * o && u < f[2]) {
            x += f[1] * yum(-10 * o, 8 * o, u) * Math.pow(1 - enb(0, u) / f[2], 1.7);
          }
        }
        return x;
      }
      c.beginPath(); c.moveTo(-5, 0);
      for (y = 0; y <= boy + 6; y += 5) c.lineTo(kenar(y), y);
      c.lineTo(-5, boy + 6); c.closePath();
      c.fillStyle = yatay(c, 0, gen * 0.8, [[0, "#1c3a40"], [0.45, "#3d5f5c"],
                                            [1, "#7c9583"]]);
      c.fill();
      dokula(c, tas, 0.85);
      /* kayanın kendi gölgeleri: oyuklar */
      c.save(); c.clip();
      for (i = 0; i < boy / 26; i += 1) {
        y = r(0, boy);
        var x = r(0, kenar(y)), b = r(20, 70) * o;
        c.fillStyle = yuvarlak(c, x, y, 0, b, [[0, "rgba(2,18,26,.5)"], [1, "rgba(2,18,26,0)"]]);
        c.fillRect(x - b, y - b, b * 2, b * 2);
      }
      /* üstten gelen ışık rafların sırtında */
      for (i = 0; i < raflar.length; i += 1) {
        var f0 = raflar[i][0], fx = kenar(f0 + 8 * o) - raflar[i][1] * 0.5;
        c.save(); c.translate(fx, f0 - 2); c.scale(1, 0.26);
        c.fillStyle = yuvarlak(c, 0, 0, 0, raflar[i][1] * 0.9, [[0, "rgba(226,248,214,.75)"],
          [0.5, "rgba(214,244,214,.3)"], [1, "rgba(214,244,214,0)"]]);
        c.fillRect(-gen, 0, gen * 2, 400 * o); c.restore();
      }
      /* kayanın sırt çizgisi ışık alır, çatlaklar gölgede kalır */
      c.lineWidth = 5 * o; c.strokeStyle = "rgba(200,232,206,.3)";
      c.beginPath(); for (y = 0; y <= boy; y += 5) c.lineTo(kenar(y), y); c.stroke();
      for (i = 0; i < boy / 38; i += 1) {
        y = r(0, boy); x = r(0, kenar(y) * 0.95);
        c.beginPath(); c.moveTo(x, y);
        for (k = 0; k < 5; k += 1) c.lineTo(x += r(4, 20) * o, y += r(-7, 15) * o);
        c.strokeStyle = "rgba(2,14,20,.5)"; c.lineWidth = r(1, 2.6); c.stroke();
        c.translate(0, 1.6); c.strokeStyle = "rgba(206,232,206,.16)"; c.stroke(); c.translate(0, -1.6);
      }
      c.restore();
      /* duvar boyunca küçük mercan ÖBEKLERİ: arada çıplak kaya da var,
         yoksa kenar düzgün bir tarak gibi görünüyor */
      for (y = 30; y < boy; y += r(60, 170) * o) {
        var kac = Math.floor(r(1, 4.4)), ana = Math.floor(r(0, MERCAN.length));
        for (i = 0; i < kac; i += 1) {
          var yy = y + r(-26, 30) * o, cins = Math.floor(r(0, RESIF.length));
          RESIF[cins](c, kenar(yy) - r(4, 30) * o, yy, r(24, 70) * o,
                      (cins === 2 || cins === 6 ? -1.15 : -0.75) + r(-0.35, 0.35),
                      MERCAN[(ana + (r() < 0.3 ? i + 1 : 0)) % 7], r);
        }
      }
      /* rafların üstü: büyük, birbirinden farklı mercanlar */
      raflar.forEach(function (f, q) {
        var son = kenar(f[0] + 6 * o), a = son - f[1] * 0.98, m = 3 + Math.round(f[1] / (52 * o));
        for (var z = 0; z < m; z += 1) {
          RESIF[(q * 3 + z) % 5](c, kar(a, son - 14 * o, (z + 0.4) / m), f[0] + 5 * o,
            r(62, 118) * o, -Math.PI / 2 + r(-0.16, 0.16),
            MERCAN[(q * 2 + z * 3) % MERCAN.length], r);
        }
      });
    });
  }

  /** Duvarı suyun rengine boya: derine indikçe renkler kaybolur. */
  function _suya_batir(s, dunya, a0, a1) {
    var c = s.t.getContext("2d");
    c.globalCompositeOperation = "source-atop";
    var g = c.createLinearGradient(0, 0, 0, s.h);
    for (var i = 0; i <= 6; i += 1) {
      g.addColorStop(i / 6, rgb(su(enk(1, (i / 6) * (s.h / dunya) + 0.06)), kar(a0, a1, i / 6)));
    }
    c.fillStyle = g; c.fillRect(0, 0, s.w, s.h);
    c.globalCompositeOperation = "source-over";
  }

  /* -- balıklar: her tür bir kez ayrıntılı çizilir, 8 yüzme karesi -- */

  var BALIK = {
    sardalya: { ust: 13, alt: 12, kuyruk: 17, renk: ["#2f6f8f", "#9fd4de", "#f2fbfb"],
      desen: function (c) {
        c.fillStyle = "rgba(20,60,86,.75)";
        for (var i = 0; i < 7; i += 1) { daire(c, 26 - i * 9, -3.4, 1.5); c.fill(); }
        c.strokeStyle = "rgba(255,255,255,.75)"; c.lineWidth = 1.6; hat(c, 32, 1, -36, 1);
      } },
    palyaco: { ust: 21, alt: 20, kuyruk: 17, renk: ["#e8571c", "#ff8a2b", "#ffb45c"],
      desen: function (c) {
        [[24, 7], [-4, 9], [-33, 5]].forEach(function (b) {
          c.beginPath(); c.ellipse(b[0], 0, b[1], 30, 0.05, 0, PI2);
          c.fillStyle = "#fffaf0"; c.fill();
          c.strokeStyle = "#1c1410"; c.lineWidth = 2.6; c.stroke();
        });
      } },
    cerrah: { ust: 25, alt: 24, kuyruk: 20, renk: ["#1238b8", "#2a63ec", "#4d8dff"], kuyruk_rengi: "#ffd23d",
      desen: function (c) {
        c.fillStyle = "#0a1238";
        egri(c, [34, -8, 10, -34, -30, -24, -46, -4, -30, -8, -14, -4, -6, 6,
                 4, 12, 14, 4, 8, -4, 16, -10, 26, -8, 34, -8]);
        c.fill();
      } },
    kelebek: { ust: 34, alt: 33, kuyruk: 15, renk: ["#f6c21f", "#ffe15a", "#fff3b0"],
      desen: function (c) {
        c.strokeStyle = "rgba(40,30,20,.55)"; c.lineWidth = 2;
        for (var i = 0; i < 6; i += 1) hat(c, 14 - i * 9, -32, 2 - i * 9, 32);
        c.fillStyle = "#17130f"; c.fillRect(26, -40, 9, 80);
      } },
  };
  function _balik_kareleri(ad) {
    var b = BALIK[ad], ust = b.ust, alt = b.alt;
    var ana = damga(124, 96, 1.5, function (c) {
      c.translate(62, 48);
      var kr = hx(b.kuyruk_rengi || b.renk[1]);
      c.fillStyle = yatay(c, -60, -36, [[0, rgb(ac(kr, 0.35))], [1, rgb(koyult(kr, 0.25))]]);
      egri(c, [-36, 0, -46, -4, -52, -b.kuyruk, -60, -b.kuyruk * 1.15,
               -55, -5, -55, 5, -60, b.kuyruk * 1.15, -52, b.kuyruk, -46, 4, -36, 0]);
      c.fill();
      /* sırt ve karın yüzgeçleri */
      c.fillStyle = rgb(koyult(hx(b.renk[0]), 0.12), 0.95);
      egri(c, [18, -ust * 0.8, 8, -ust * 1.75, -20, -ust * 1.6, -32, -ust * 0.35, -10, -ust, 8, -ust, 18, -ust * 0.8]);
      c.fill();
      egri(c, [2, alt * 0.85, -6, alt * 1.7, -22, alt * 1.5, -31, alt * 0.35, -14, alt, -6, alt, 2, alt * 0.85]);
      c.fill();
      c.strokeStyle = "rgba(255,255,255,.22)"; c.lineWidth = 0.8;
      for (var i = 0; i < 8; i += 1) hat(c, 10 - i * 5, -ust * 0.9, 4 - i * 5, -ust * 1.4);
      /* gövde */
      egri(c, [46, 1, 38, -ust * 0.75, 18, -ust * 1.12, -4, -ust * 0.98,
               -22, -ust * 0.8, -32, -5, -40, -4, -41, 0, -41, 0, -40, 4,
               -32, 5, -22, alt * 0.8, -4, alt * 0.98, 18, alt * 1.12, 38, alt * 0.75, 46, 1]);
      c.fillStyle = dikey(c, -ust, alt, [[0, b.renk[0]], [0.45, b.renk[1]], [1, b.renk[2]]]);
      c.fill();
      c.save(); c.clip(); b.desen(c);
      /* pullar: ince yaylar */
      c.strokeStyle = "rgba(255,255,255,.16)"; c.lineWidth = 0.7;
      for (var y = -30; y < 32; y += 5) {
        for (var x = -36; x < 24; x += 6) {
          c.beginPath(); c.arc(x + (y % 2 ? 3 : 0), y, 3.4, -1.2, 1.2); c.stroke();
        }
      }
      c.fillStyle = dikey(c, -ust, alt, [[0, "rgba(255,255,255,.42)"], [0.3, "rgba(255,255,255,0)"],
                                         [0.7, "rgba(0,20,40,0)"], [1, "rgba(0,20,40,.38)"]]);
      c.fillRect(-50, -40, 100, 80);
      c.restore();
      c.strokeStyle = "rgba(0,20,30,.4)"; c.lineWidth = 1.2;      /* solungaç */
      c.beginPath(); c.arc(20, 1, enk(ust, 15) * 0.8, 1.9, 4.3); c.stroke();
      c.fillStyle = rgb(ac(hx(b.renk[1]), 0.25), 0.85);           /* göğüs yüzgeci */
      egri(c, [15, 3, 8, 4, 0, 9, -3, 15, 6, 15, 13, 11, 15, 3]); c.fill();
      c.fillStyle = "#fdfdf6"; daire(c, 33, -3.2, 4.4); c.fill();
      c.fillStyle = "#0b1118"; daire(c, 33.8, -3.2, 2.7); c.fill();
      c.fillStyle = "#fff"; daire(c, 34.8, -4.3, 0.95); c.fill();
    });
    var kareler = [];
    for (var k = 0; k < 8; k += 1) {
      kareler.push((function (f) {
        return damga(124, 96, 1.5, function (c) {
          c.translate(62, 48);
          dilimle(c, ana, 31,
            function (o) { return sin(f + o * 3) * 2.6 * (1 - o); },
            function (o) { return 1 - 0.42 * Math.pow(1 - o, 2) * (0.5 + 0.5 * sin(f)); });
        });
      })(k / 8 * PI2));
    }
    return kareler;
  }

  /* -- kaplumbağa: iki tür. Caretta caretta: kızıl kabuk, iri baş, beş
        çift yan levha. Chelonia mydas: zeytin yeşili, ışınlı desen,
        küçük baş, dört çift. (Tür ayırt eden özellikler bunlar.) -- */
  function _kaplumbaga_parcalari(tur) {
    var K = tur ? [hx("#3f5a2a"), hx("#8a9a4a"), hx("#d8cf86")]
      : [hx("#6a2f16"), hx("#b9652c"), hx("#f0b468")];
    var D = tur ? [hx("#4a5a3a"), hx("#d9d8b0")] : [hx("#8a5a2c"), hx("#f3d9a0")];
    function pullu(c, sik) {        /* derideki koyu pul, açık derz */
      c.save(); c.clip();
      c.fillStyle = rgb(D[1]); c.fillRect(-120, -80, 240, 160);
      var r = tohum(tur + 3);
      for (var y = -60; y < 60; y += sik) {
        for (var x = -110; x < 110; x += sik * 1.25) {
          c.fillStyle = rgb(karis(D[0], K[0], r(0, 0.8)));
          elips(c, x + r(-1, 1) + ((y / sik) & 1) * sik * 0.6, y + r(-1, 1), sik * 0.55, sik * 0.42, r(0, 3));
          c.fill();
        }
      }
      c.restore();
    }
    var kabuk = damga(132, 100, 2, function (c) {
      c.translate(66, 50);
      var kn = [56, 0, 54, -26, 30, -42, -2, -42, -34, -40, -54, -20, -60, 0,
                -54, 20, -34, 40, -2, 42, 30, 42, 54, 26, 56, 0];
      egri(c, kn);
      c.fillStyle = yuvarlak(c, 0, 0, 4, 66, [[0, rgb(ac(K[1], 0.2))], [0.55, rgb(K[1])], [1, rgb(K[0])]], 10, -16);
      c.fill();
      c.save(); c.clip();
      var orta = [[44, 20], [22, 24], [-2, 24], [-26, 22], [-46, 16]], i, j;
      function levha(p) {
        yol(c, p);
        var mx = 0, my = 0, n = p.length / 2;
        for (var q = 0; q < p.length; q += 2) { mx += p[q] / n; my += p[q + 1] / n; }
        c.fillStyle = yuvarlak(c, mx, my, 0, 17, [[0, rgb(ac(K[1], 0.3), 0.95)], [0.6, rgb(K[1], 0.9)], [1, rgb(K[0], 0.95)]]);
        c.fill();
        c.strokeStyle = rgb(K[2], 0.34); c.lineWidth = 0.7;      /* ışınlar */
        for (q = 0; q < 9; q += 1) {
          var a = q * 0.7; hat(c, mx + cos(a) * 3, my + sin(a) * 3, mx + cos(a) * 12, my + sin(a) * 11);
        }
        yol(c, p); c.strokeStyle = rgb(K[2], 0.9); c.lineWidth = 1.5; c.stroke();
      }
      var yan = tur ? 4 : 5;
      for (j = -1; j <= 1; j += 2) {
        for (i = 0; i < yan; i += 1) {
          var a0 = kar(50, -56, i / yan), a1 = kar(50, -56, (i + 1) / yan);
          levha([a0, j * 11, a1, j * 11, a1 * 1.02 - 2, j * 36, a0 * 1.02, j * 36]);
        }
      }
      for (i = 0; i < 5; i += 1) {
        var ox = orta[i][0], g = orta[i][1] / 2;
        levha([ox + g, -6, ox, -13, ox - g, -6, ox - g, 6, ox, 13, ox + g, 6]);
      }
      c.fillStyle = yuvarlak(c, 0, 0, 2, 60, [[0, "rgba(255,255,240,.5)"], [0.5, "rgba(255,255,240,0)"],
                                              [0.8, "rgba(0,10,10,0)"], [1, "rgba(0,10,10,.6)"]], 8, -20);
      c.fillRect(-66, -50, 132, 100);
      c.restore();
      egri(c, kn); c.strokeStyle = rgb(K[0]); c.lineWidth = 6; c.stroke();
      c.setLineDash && c.setLineDash([7, 2.4]);
      c.strokeStyle = rgb(ac(K[1], 0.15)); c.lineWidth = 3.4; c.stroke();
      c.setLineDash && c.setLineDash([]);
    });
    var bb = tur ? 0.8 : 1.12;
    var bas_ = damga(60, 50, 2, function (c) {
      c.translate(22, 25); c.scale(bb, bb);
      egri(c, [-20, -8, -6, -13, 8, -15, 18, -10, 27, -6, 28, 4, 20, 9, 8, 14, -6, 12, -20, 8, -20, 3, -20, -3, -20, -8]);
      pullu(c, 6);
      egri(c, [-20, -8, -6, -13, 8, -15, 18, -10, 27, -6, 28, 4, 20, 9, 8, 14, -6, 12, -20, 8, -20, 3, -20, -3, -20, -8]);
      c.fillStyle = dikey(c, -15, 14, [[0, "rgba(255,255,230,.4)"], [0.5, "rgba(255,255,230,0)"], [1, "rgba(0,0,0,.45)"]]);
      c.fill();
      c.fillStyle = "#f7efd2"; elips(c, 14, -5, 4.2, 3.6, 0.2); c.fill();
      c.fillStyle = "#12100c"; daire(c, 14.8, -5, 2.6); c.fill();
      c.fillStyle = "#fff"; daire(c, 15.8, -6, 0.9); c.fill();
      c.strokeStyle = "rgba(30,20,10,.6)"; c.lineWidth = 1.3;
      c.beginPath(); c.moveTo(25, 3); c.quadraticCurveTo(16, 6, 9, 4); c.stroke();
    });
    function yuzgec(w, h, n) {
      return damga(w + 8, h + 8, 2, function (c) {
        c.translate(4, 4);
        var y = [0, h * 0.3, w * 0.25, -h * 0.05, w * 0.7, 0, w, h * 0.72,
                 w * 1.02, h * 0.9, w * 0.92, h, w * 0.8, h * 0.92, w * 0.5, h * 0.72, w * 0.2, h * 0.75, 0, h * 0.72,
                 0, h * 0.6, 0, h * 0.4, 0, h * 0.3];
        egri(c, y); pullu(c, n);
        egri(c, y);
        c.fillStyle = dikey(c, 0, h, [[0, "rgba(255,255,230,.35)"], [0.4, "rgba(0,0,0,0)"], [1, "rgba(0,10,10,.4)"]]);
        c.fill();
        c.strokeStyle = rgb(D[1], 0.8); c.lineWidth = 1.2; c.stroke();
      });
    }
    return { kabuk: kabuk, bas: bas_, on: yuzgec(82, 34, 8), arka: yuzgec(36, 22, 6), bb: bb };
  }
  function _kaplumbaga_ciz(c, t, p) {
    var v = sin(t.faz), v2 = sin(t.faz - 0.9);
    c.save();
    c.translate(t.x, t.y); c.scale(t.yon * t.boy, t.boy);
    c.rotate(t.egim + v * 0.03);
    function kol(x, y, s, aci, ezik) {
      c.save(); c.translate(x, y); c.rotate(aci); c.scale(1, ezik);
      c.drawImage(s.t, -4, -s.h / 2, s.w, s.h); c.restore();
    }
    /* uzak yandaki yüzgeçler önce, gölgeli */
    c.globalAlpha = 0.75;
    kol(30, -16, p.on, -2.25 - v * 0.6, 0.65 - v * 0.25);
    kol(-46, -10, p.arka, 3.5 + v2 * 0.25, 0.8);
    c.globalAlpha = 1;
    kol(-46, 12, p.arka, 2.7 - v2 * 0.3, 1);
    c.save(); c.translate(48, 0); c.rotate(sin(t.faz * 0.5) * 0.08 + (t.bakis || 0));
    c.drawImage(p.bas.t, -12, -25, 60, 50); c.restore();
    c.scale(1, 0.8); bas(c, p.kabuk, -66, -50); c.scale(1, 1.25);
    kol(28, 14, p.on, 2.1 + v * 0.75, 1 - abs(v) * 0.22);
    c.restore();
  }

  /** Denizanası: nabız gibi atan çan; dokunaçları gerçekten sürükleniyor. */
  function _denizanasi_kur(x, y, boy, renk) {
    var m = { x: x, y: y, ev: x, ey: y, boy: boy, renk: renk, faz: rast(0, 6), vx: 0, vy: 0, parla: 0, kol: [] };
    for (var i = 0; i < 9; i += 1) {
      var z = []; for (var k = 0; k < 13; k += 1) z.push([x, y + k * boy * 0.2]);
      m.kol.push(z);
    }
    return m;
  }
  function _denizanasi_ciz(c, m, s, dy, zaman) {
    m.faz += s * (1.5 + m.parla * 3);
    m.parla = enb(0, m.parla - s * 0.45);
    var a = sin(m.faz), itis = enb(0, cos(m.faz));
    var g = yakinlik(m.x, m.y + dy, 150);
    if (g > 0) { m.vx += (m.x - fare.x) * g * s * 1.6; m.parla = enb(m.parla, g * 0.7); }
    m.vy += (-itis * 16 + 6 + (m.ey - m.y) * 0.25) * s;
    m.vx += ((m.ev - m.x) * 0.25 + sin(zaman * 0.3 + m.ey) * 5) * s;
    m.vx *= 1 - s * 0.9; m.vy *= 1 - s * 0.9;
    m.x += m.vx * s; m.y += m.vy * s;
    var b = m.boy, R = m.renk, en = b * (0.98 - a * 0.13), yu = b * (0.8 + a * 0.13);
    c.save(); c.translate(0, dy);
    c.globalCompositeOperation = "lighter";
    isik(c, m.x, m.y, b * 2.6, R, 0.32 + m.parla * 0.5);
    for (var i = 0; i < m.kol.length; i += 1) {
      var z = m.kol[i], o = (i / (m.kol.length - 1)) * 2 - 1;
      z[0][0] = m.x + o * en * 0.8; z[0][1] = m.y + 2;
      var ub = b * (0.17 + (i % 3) * 0.05);
      for (var k = 1; k < z.length; k += 1) {
        var hx_ = z[k - 1][0] + sin(zaman * 1.3 + k * 0.5 + i) * 1.6 + o * 0.7;
        var dx = z[k][0] + (hx_ - z[k][0]) * enk(1, s * 2) - z[k - 1][0];
        var ddy = z[k][1] + s * 14 - z[k - 1][1], u = Math.hypot(dx, ddy) || 1;
        z[k][0] = z[k - 1][0] + dx / u * ub; z[k][1] = z[k - 1][1] + ddy / u * ub;
      }
      var ic = i % 3 === 1;             /* ortadakiler kalın, fırfırlı kollar */
      c.lineWidth = ic ? b * 0.13 : 1.2;
      c.strokeStyle = rgb(ac(R, 0.35), (ic ? 0.2 : 0.5) + m.parla * 0.3);
      c.beginPath(); c.moveTo(z[0][0], z[0][1]);
      for (k = 1; k < (ic ? 8 : z.length) - 1; k += 1) {
        c.quadraticCurveTo(z[k][0], z[k][1], (z[k][0] + z[k + 1][0]) / 2, (z[k][1] + z[k + 1][1]) / 2);
      }
      c.stroke();
    }
    c.translate(m.x, m.y); c.rotate(sikistir(-0.5, 0.5, m.vx * 0.012));
    egri(c, [-en, 4, -en * 1.05, -yu * 0.8, -en * 0.5, -yu * 1.12, 0, -yu * 1.12,
             en * 0.5, -yu * 1.12, en * 1.05, -yu * 0.8, en, 4,
             en * 0.6, yu * 0.2, -en * 0.6, yu * 0.2, -en, 4]);
    c.fillStyle = yuvarlak(c, 0, -yu * 0.25, 0, b * 1.15, [[0, rgb(ac(R, 0.5), 0.5)],
      [0.45, rgb(R, 0.26)], [0.85, rgb(R, 0.4)], [1, rgb(ac(R, 0.6), 0.85)]]);
    c.fill();
    c.strokeStyle = rgb(ac(R, 0.7), 0.5); c.lineWidth = 1; c.stroke();
    c.lineWidth = 1.2;                    /* çanın içindeki dört halka */
    for (i = -1; i <= 1; i += 1) {
      c.strokeStyle = rgb(ac(R, 0.5), 0.55);
      elips(c, i * en * 0.36, -yu * 0.42, en * 0.17, yu * 0.2, i * 0.4); c.stroke();
    }
    for (i = -5; i <= 5; i += 1) {        /* etek boncukları */
      c.fillStyle = rgb(ac(R, 0.7), 0.75);
      daire(c, i / 5 * en * 0.95, 5 + (1 - i * i / 25) * yu * 0.13, 1.7); c.fill();
    }
    c.restore();
  }

  /** Uzaktan geçen kambur balina. */
  function _balina_resmi() {
    return damga(460, 190, 1.2, function (c) {
      c.translate(230, 95);
      var g = [214, 6, 196, -34, 120, -52, 40, -48, -40, -44, -120, -20, -176, -10,
               -190, -24, -206, -40, -224, -44, -216, -20, -206, -6, -196, 0,
               -208, 8, -216, 18, -222, 34, -204, 26, -188, 14, -176, 4,
               -110, 12, -40, 46, 60, 52, 140, 54, 200, 36, 214, 6];
      egri(c, g);
      c.fillStyle = dikey(c, -52, 54, [[0, "#6fa9bd"], [0.4, "#2b5a74"], [0.62, "#1d4059"], [1, "#a9cdd4"]]);
      c.fill(); c.save(); c.clip();
      c.strokeStyle = "rgba(12,40,58,.55)"; c.lineWidth = 1.6;       /* karın olukları */
      for (var i = 0; i < 11; i += 1) {
        c.beginPath(); c.moveTo(206, 14 + i * 3.4);
        c.bezierCurveTo(140, 24 + i * 4, 60, 26 + i * 3.6, 0, 20 + i * 2.8); c.stroke();
      }
      var r = tohum(9);
      for (i = 0; i < 90; i += 1) {
        c.fillStyle = rgb(BEYAZ, r(0.05, 0.22)); daire(c, r(-160, 205), r(-46, 46), r(0.6, 2.6)); c.fill();
      }
      c.restore();
      c.fillStyle = "#23495f"; egri(c, [-52, -42, -62, -58, -76, -60, -88, -34, -74, -36, -62, -38, -52, -42]); c.fill();
      c.strokeStyle = "rgba(10,30,44,.8)"; c.lineWidth = 2;
      c.beginPath(); c.moveTo(212, 8); c.quadraticCurveTo(170, 14, 142, 2); c.stroke();
      c.fillStyle = "#0a1a24"; daire(c, 138, -4, 3); c.fill();
      c.fillStyle = "#fff"; daire(c, 139, -5, 0.9); c.fill();
      c.fillStyle = dikey(c, 20, 90, [[0, "#2b5a74"], [1, "#8fbac6"]]);   /* uzun yan yüzgeç */
      egri(c, [104, 24, 92, 48, 62, 80, 22, 88, 34, 70, 56, 44, 74, 22, 84, 18, 96, 18, 104, 24]); c.fill();
    });
  }

  function _kopek_resmi() {
    return damga(260, 130, 1.4, function (c) {
      c.translate(130, 65);
      c.fillStyle = "#4b6b7c";
      egri(c, [30, -20, 18, -44, 2, -56, -10, -58, -8, -40, -8, -28, -14, -18, 0, -20, 16, -22, 30, -20]); c.fill();
      egri(c, [-98, -4, -108, -26, -118, -44, -128, -50, -122, -28, -116, -10, -112, 0,
               -116, 10, -120, 20, -122, 30, -110, 24, -102, 14, -96, 4, -97, 1, -98, -2, -98, -4]); c.fill();
      egri(c, [124, -2, 108, -18, 60, -26, 20, -24, -30, -20, -70, -8, -100, -5, -101, 0, -101, 2, -100, 5,
               -70, 9, -30, 20, 20, 22, 60, 24, 104, 14, 124, -2]);
      c.fillStyle = dikey(c, -26, 24, [[0, "#6d8fa0"], [0.48, "#43616f"], [0.56, "#c9dade"], [1, "#eef6f5"]]);
      c.fill();
      c.strokeStyle = "rgba(10,26,34,.65)"; c.lineWidth = 1.8;
      for (var i = 0; i < 5; i += 1) { c.beginPath(); c.arc(60 - i * 6, -2, 9, 2.4, 3.9); c.stroke(); }
      c.fillStyle = "#4b6b7c";
      egri(c, [48, 10, 36, 28, 14, 48, 2, 52, 8, 34, 16, 20, 24, 12, 32, 9, 40, 9, 48, 10]); c.fill();
      c.fillStyle = "#081014"; daire(c, 96, -8, 3); c.fill();
      c.fillStyle = "#fff"; daire(c, 97, -9, 0.9); c.fill();
      c.strokeStyle = "rgba(10,26,34,.75)"; c.lineWidth = 1.6;
      c.beginPath(); c.moveTo(112, 6); c.quadraticCurveTo(98, 10, 88, 5); c.stroke();
    });
  }
  function _kopek_ciz(c, k, s, dy) {
    c.save(); c.translate(k.x, k.y + dy); c.scale(k.yon * k.boy, k.boy);
    c.globalAlpha = 0.92;
    dilimle(c, k.resim, 26, function (o) { return sin(k.faz + o * 2.4) * 3.4 * (1 - o); },
            function (o) { return 1 - 0.3 * Math.pow(1 - o, 2) * (0.5 + 0.5 * sin(k.faz)); });
    c.restore();
  }

  /** Eski denizaltı; ışıldağı imleci arıyor. */
  function _denizalti_resmi() {
    return damga(280, 150, 1.4, function (c) {
      c.translate(140, 88);
      var P = [["#f4d58a", "#c78a32", "#5e3a12"]][0];
      c.fillStyle = dikey(c, -64, -30, [[0, P[1]], [1, P[2]]]);           /* kule */
      egri(c, [-26, -34, -24, -52, -22, -60, -16, -62, 0, -64, 14, -64, 22, -60, 28, -52, 30, -42, 32, -34, 14, -32, -10, -32, -26, -34]); c.fill();
      c.strokeStyle = "#8a5a1e"; c.lineWidth = 5; c.beginPath(); c.moveTo(6, -62); c.lineTo(6, -82); c.lineTo(18, -82); c.stroke();
      c.fillStyle = P[2]; egri(c, [-96, -8, -112, -30, -126, -34, -132, -32, -128, -14, -126, 10, -132, 28, -120, 32, -108, 22, -96, 8, -96, 3, -96, -3, -96, -8]); c.fill();
      egri(c, [118, 0, 116, -24, 86, -38, 40, -38, 0, -39, -50, -36, -100, -10, -106, -4, -106, 4, -100, 10,
               -50, 36, 0, 39, 40, 38, 86, 38, 116, 24, 118, 0]);
      c.fillStyle = dikey(c, -40, 40, [[0, "#ffeab0"], [0.22, P[0]], [0.55, P[1]], [1, P[2]]]); c.fill();
      c.save(); c.clip();
      c.strokeStyle = "rgba(70,40,10,.55)"; c.lineWidth = 1.4;
      [-70, -28, 16, 60].forEach(function (x) {
        c.beginPath(); c.ellipse(x, 0, 7, 40, 0, -1.6, 1.6); c.stroke();
        for (var i = -5; i <= 5; i += 1) {
          c.fillStyle = "rgba(255,240,190,.75)"; daire(c, x + 7 * cos(i * 0.28) - 4, 40 * sin(i * 0.28), 1.2); c.fill();
        }
      });
      c.restore();
      [-48, -6, 38].forEach(function (x) {
        c.fillStyle = "#6b4315"; daire(c, x, -4, 12.5); c.fill();
        c.fillStyle = yuvarlak(c, x, -4, 0, 9.5, [[0, "#fffbe0"], [0.5, "#ffd36b"], [1, "#d98b22"]], -2, -2);
        daire(c, x, -4, 9.2); c.fill();
        c.strokeStyle = "rgba(90,50,10,.7)"; c.lineWidth = 1.2; hat(c, x - 9, -4, x + 9, -4); hat(c, x, -13, x, 5);
      });
      c.fillStyle = "#6b4315"; daire(c, 92, 2, 20); c.fill();
      c.fillStyle = yuvarlak(c, 92, 2, 0, 17, [[0, "#f2ffff"], [0.5, "#9fe6ee"], [1, "#2a7f94"]], -5, -6);
      daire(c, 92, 2, 16.5); c.fill();
    });
  }
  function _denizalti_ciz(c, z, dy, zaman) {
    var y = z.y + dy + sin(zaman * 0.7) * 5, ux = z.x + 100 * z.boy, uy = y + 4;
    /* ışıldak: imlece döner, imleç yoksa ileriye bakar */
    var h = fare.var_mi ? Math.atan2(fare.y - uy, enb(30, fare.x - ux)) : 0.12;
    z.aci = kar(z.aci || 0.1, sikistir(-0.8, 0.8, h), 0.06);
    c.save(); c.translate(ux, uy); c.rotate(z.aci); c.globalCompositeOperation = "lighter";
    c.fillStyle = yatay(c, 0, 420 * z.boy, [[0, "rgba(255,240,180,.55)"], [0.4, "rgba(255,240,180,.16)"], [1, "rgba(255,240,180,0)"]]);
    yol(c, [0, -9 * z.boy, 420 * z.boy, -84 * z.boy, 420 * z.boy, 84 * z.boy, 0, 9 * z.boy]); c.fill();
    c.restore();
    c.save(); c.translate(z.x, y); c.scale(z.boy, z.boy); c.rotate(sin(zaman * 0.5) * 0.03);
    c.fillStyle = "rgba(240,200,120,.75)";
    var p = abs(sin(zaman * 9)) * 26 + 4; elips(c, -134, 0, 4, p); c.fill();
    bas(c, z.resim, -140, -88); c.restore();
  }

  /** Balon balığı: dokununca ya da üstüne hızla gidince şişer. */
  function _balon_ciz(c, b, s, dy) {
    var g = yakinlik(b.x, b.y + dy, 90 * b.boy);
    if (g > 0.15) b.sis = enk(1, b.sis + s * 5 * (0.4 + g)); else b.sis = enb(0, b.sis - s * 0.4);
    b.faz += s * 5;
    b.x += (b.ev + sin(b.faz * 0.08) * 22 - b.x) * s; b.y = b.ey + sin(b.faz * 0.16) * 8;
    var q = yum(0, 1, b.sis), r = kar(20, 40, q), e = kar(1.35, 1.04, q), i;
    c.save(); c.translate(b.x, b.y + dy); c.scale(b.yon * b.boy, b.boy);
    if (q > 0.1) {
      c.strokeStyle = "#fff0c0"; c.lineWidth = 1.7;
      for (i = 0; i < 34; i += 1) {
        var a = i / 34 * PI2; hat(c, cos(a) * r * e * 0.95, sin(a) * r * 0.95, cos(a) * r * e * (1 + q * 0.26), sin(a) * r * (1 + q * 0.26));
      }
    }
    c.fillStyle = "#e0a52c";
    c.save(); c.translate(-r * e * 0.94, 0); c.scale(1 - 0.3 * abs(sin(b.faz)), 1);
    egri(c, [2, -4, -8, -12, -14, -13, -18, -11, -15, -4, -15, 4, -18, 11, -14, 13, -8, 12, 2, 4]); c.fill(); c.restore();
    elips(c, 0, 0, r * e, r);
    c.fillStyle = dikey(c, -r, r, [[0, "#a86d12"], [0.42, "#f3c044"], [0.62, "#fff1c4"], [1, "#fffaf0"]]); c.fill();
    c.save(); c.clip(); c.fillStyle = "rgba(92,54,8,.65)";
    for (i = 0; i < 15; i += 1) { daire(c, ((i * 37) % 80 - 44) * r / 40, -r * (0.2 + ((i * 53) % 70) / 90), r * (0.06 + (i % 3) * 0.02)); c.fill(); }
    c.fillStyle = "rgba(255,255,255,.35)"; elips(c, r * 0.1, -r * 0.62, r * 0.5, r * 0.14, -0.1); c.fill(); c.restore();
    c.fillStyle = "rgba(240,190,70,.9)"; c.save(); c.translate(-r * 0.15, r * 0.15); c.rotate(sin(b.faz * 2) * 0.4);
    egri(c, [4, -4, -4, -8, -12, -8, -15, -3, -14, 4, -8, 8, 4, 5]); c.fill(); c.restore();
    var gx = r * e * 0.56, gy = -r * 0.24, gr = kar(6.4, 8.4, q);
    c.fillStyle = "#fffdf4"; daire(c, gx, gy, gr); c.fill();
    var ba = fare.var_mi ? Math.atan2(fare.y - b.y - dy, (fare.x - b.x) * b.yon) : 0;
    c.fillStyle = "#14202a"; daire(c, gx + cos(ba) * gr * 0.3, gy + sin(ba) * gr * 0.3, gr * 0.58); c.fill();
    c.fillStyle = "#fff"; daire(c, gx + gr * 0.4, gy - gr * 0.35, gr * 0.2); c.fill();
    c.strokeStyle = "#8a4a1a"; c.lineWidth = 2.2; elips(c, r * e * 0.94, r * 0.1, 2.6, kar(2.2, 4, q)); c.stroke();
    c.restore();
  }

  /** Fener balığı: derinde; feneri imleci izler, yaklaşırsan kapar. */
  function _fener_ciz(c, f, s, dy, zaman) {
    var g = yakinlik(f.x + 60 * f.yon * f.boy, f.y + dy - 40, 130);
    f.agiz = kar(f.agiz, g > 0.55 ? 1 : 0.35 + sin(zaman) * 0.08, enk(1, s * (g > 0.55 ? 16 : 3)));
    f.x += (f.ev + sin(zaman * 0.23) * 26 - f.x) * s;
    var y = f.y + dy + sin(zaman * 0.6) * 7;
    c.save(); c.translate(f.x, y); c.scale(f.yon * f.boy, f.boy);
    var ux = 74 + sin(zaman * 1.1) * 6, uy = -52 + cos(zaman * 0.9) * 5;
    c.globalCompositeOperation = "lighter"; isik(c, ux, uy, 120, [110, 255, 220], 0.75 + sin(zaman * 3) * 0.12);
    c.globalCompositeOperation = "source-over";
    c.fillStyle = "#173440"; c.save(); c.translate(-54, 0); c.scale(1 - 0.25 * sin(zaman * 4), 1);
    egri(c, [4, -8, -16, -26, -30, -28, -34, -22, -26, -8, -26, 8, -34, 24, -28, 28, -16, 24, 4, 8]); c.fill(); c.restore();
    var a = f.agiz * 0.5;
    c.fillStyle = "#04090d"; elips(c, 40, 6, 20, 22 * f.agiz + 3); c.fill();
    function cene(alt) {
      c.save(); c.translate(6, 4); c.rotate(alt ? a : -a * 0.55);
      c.fillStyle = yuvarlak(c, 0, 0, 0, 72, [[0, "#4b8390"], [0.4, "#24505e"], [1, "#0c222c"]], 34, -26);
      if (alt) egri(c, [54, 0, 50, 24, 20, 38, -14, 32, -44, 26, -58, 10, -60, 0, -40, -2, 20, -2, 54, 0]);
      else egri(c, [56, 0, 58, -20, 34, -44, 0, -46, -34, -46, -58, -22, -62, 0, -40, 4, 20, 2, 56, 0]);
      c.fill();
      c.fillStyle = "#eafff4";
      for (var i = 0; i < 7; i += 1) { var x = 52 - i * 7, u = 8 + (i * 5 % 4) * 2; yol(c, [x - 2.4, 0, x + 2.4, 0, x, alt ? -u : u]); c.fill(); }
      c.restore();
    }
    cene(true); cene(false);
    c.fillStyle = "#d9fff0"; daire(c, 24, -20, 7); c.fill();
    c.fillStyle = "#05120f"; daire(c, 26, -20, 3.6); c.fill();
    c.fillStyle = "#1c3f4b"; egri(c, [-10, 10, -22, 14, -34, 24, -34, 32, -22, 32, -8, 24, 2, 14]); c.fill();
    c.strokeStyle = "#3b6a76"; c.lineWidth = 3; c.beginPath(); c.moveTo(14, -38); c.bezierCurveTo(20, -84, 58, -86, ux, uy); c.stroke();
    c.fillStyle = "#d8fff4"; daire(c, ux, uy, 6.5); c.fill();
    c.restore();
  }

  /* -- dip: kumun üstündekiler -- */
  function _deniz_yildizi(c, x, y, r0, renk, aci) {
    c.save(); c.translate(x, y); c.scale(1, 0.62); c.rotate(aci);
    c.beginPath();
    for (var i = 0; i <= 50; i += 1) {
      var a = i / 50 * PI2, q = r0 * (0.44 + 0.56 * Math.pow(abs(cos(a * 2.5)), 1.5));
      c.lineTo(cos(a) * q, sin(a) * q);
    }
    c.closePath();
    c.fillStyle = yuvarlak(c, 0, 0, 0, r0, [[0, rgb(ac(renk, 0.35))], [0.6, rgb(renk)], [1, rgb(koyult(renk, 0.4))]]); c.fill();
    c.fillStyle = rgb(ac(renk, 0.65), 0.9);
    for (i = 0; i < 5; i += 1) for (var k = 1; k < 5; k += 1) { a = i / 5 * PI2; daire(c, cos(a) * r0 * k / 5, sin(a) * r0 * k / 5, r0 * 0.05); c.fill(); }
    c.restore();
  }
  function _kabuk_ciz(c, x, y, r0, renk, aci) {
    c.save(); c.translate(x, y); c.rotate(aci);
    c.beginPath(); c.moveTo(0, r0 * 0.35);
    for (var i = 0; i <= 8; i += 1) { var a = Math.PI + i / 8 * Math.PI; c.quadraticCurveTo(cos(a - 0.2) * r0 * 1.12, sin(a - 0.2) * r0 * 1.12, cos(a) * r0, sin(a) * r0); }
    c.closePath();
    c.fillStyle = yuvarlak(c, 0, r0 * 0.3, 0, r0 * 1.4, [[0, rgb(koyult(renk, 0.25))], [0.6, rgb(renk)], [1, rgb(ac(renk, 0.6))]]); c.fill();
    c.strokeStyle = rgb(koyult(renk, 0.4), 0.6); c.lineWidth = r0 * 0.06;
    for (i = 1; i < 8; i += 1) { a = Math.PI + i / 8 * Math.PI; hat(c, 0, r0 * 0.3, cos(a) * r0 * 0.95, sin(a) * r0 * 0.95); }
    c.restore();
  }
  function _yengec_ciz(c, y, dy, zaman) {
    var b = y.boy, k = y.kiz;
    c.save(); c.translate(y.x, y.y + dy - abs(sin(y.faz)) * 1.4); c.scale(b, b);
    var R = hx("#e2472f"), i, j;
    c.strokeStyle = rgb(koyult(R, 0.25)); c.lineWidth = 3;
    for (j = -1; j <= 1; j += 2) {
      for (i = 0; i < 4; i += 1) {
        var ad = sin(y.faz + i * 1.7 + j) * 4;
        c.beginPath(); c.moveTo(j * 12, 2 + i); c.lineTo(j * (23 + i * 2), -5 + i * 3 + ad); c.lineTo(j * (27 + i * 3), 13 + i); c.stroke();
      }
      c.save(); c.translate(j * 15, -5); c.scale(j, 1); c.rotate(-0.5 - k * 0.8 + sin(zaman * 3 + j) * 0.1 * (1 + k * 3));
      c.lineWidth = 4.4; hat(c, 0, 0, 12, -5);
      c.fillStyle = rgb(R); var ag = 0.2 + k * 0.4;
      c.save(); c.translate(13, -6); c.rotate(-ag); egri(c, [-2, 0, 0, -10, 10, -12, 17, -6, 10, -5, 6, -1, -2, 0]); c.fill(); c.restore();
      c.save(); c.translate(13, -6); c.rotate(ag); egri(c, [-2, 0, 2, 6, 10, 7, 15, 1, 10, 0, 5, -1, -2, 0]); c.fill(); c.restore();
      c.restore();
    }
    egri(c, [-18, -2, -16, -13, 16, -13, 18, -2, 16, 10, -16, 10, -18, -2]);
    c.fillStyle = yuvarlak(c, 0, 0, 0, 22, [[0, rgb(ac(R, 0.4))], [0.5, rgb(R)], [1, rgb(koyult(R, 0.45))]], -4, -8); c.fill();
    c.fillStyle = rgb(ac(R, 0.6), 0.5); [-9, -3, 4, 10].forEach(function (x, q) { daire(c, x, -4 + (q % 2) * 4, 1.4); c.fill(); });
    for (j = -1; j <= 1; j += 2) {
      c.strokeStyle = rgb(koyult(R, 0.2)); c.lineWidth = 2; hat(c, j * 5, -10, j * 6, -17);
      c.fillStyle = "#fff"; daire(c, j * 6, -19, 3.4); c.fill();
      c.fillStyle = "#111"; daire(c, j * 6 + sikistir(-1.4, 1.4, (fare.x - y.x) * 0.02), -19, 1.7); c.fill();
    }
    c.restore();
  }

  /** Batık gemi: gövde, kırık direkler, yırtık yelken. Durağan resim. */
  function _gemi_ciz(b) {
    return damga(b * 1.3, b * 1.05, 1.4, function (c) {
      c.translate(b * 0.64, b * 0.8); c.rotate(-0.1); c.scale(b, b);
      var r = tohum(21), i;
      c.strokeStyle = "#5c4630";
      c.lineWidth = 0.026; hat(c, 0.1, -0.1, 0.02, -0.66);
      c.lineWidth = 0.02; hat(c, -0.2, -0.12, -0.27, -0.42);
      c.lineWidth = 0.014; hat(c, -0.15, -0.5, 0.2, -0.56);
      c.strokeStyle = "rgba(196,178,138,.55)"; c.lineWidth = 0.004;      /* halatlar */
      [[0.02, -0.64, -0.5, -0.2], [0.02, -0.64, 0.44, -0.32], [0.03, -0.6, 0.3, -0.18], [-0.26, -0.4, -0.5, -0.2]].forEach(function (h) {
        c.beginPath(); c.moveTo(h[0], h[1]); c.quadraticCurveTo((h[0] + h[2]) / 2, (h[1] + h[3]) / 2 + 0.05, h[2], h[3]); c.stroke();
      });
      c.fillStyle = dikey(c, -0.56, -0.2, [[0, "rgba(226,214,180,.9)"], [1, "rgba(150,150,130,.55)"]]);   /* yelken */
      yol(c, [-0.14, -0.5, 0.19, -0.555, 0.2, -0.4, 0.15, -0.36, 0.17, -0.27, 0.09, -0.32, 0.04, -0.22, 0, -0.33, -0.06, -0.24, -0.1, -0.35, -0.16, -0.31]); c.fill();
      c.globalCompositeOperation = "destination-out"; elips(c, 0.1, -0.44, 0.03, 0.04, 0.4); c.fill(); elips(c, -0.07, -0.4, 0.018, 0.03); c.fill();
      c.globalCompositeOperation = "source-over";
      var G = [-0.56, -0.24, -0.48, 0.0, -0.38, 0.15, -0.2, 0.18, 0, 0.2, 0.2, 0.2, 0.36, 0.17,
               0.45, 0.12, 0.47, -0.1, 0.5, -0.36, 0.44, -0.36, 0.36, -0.34, 0.3, -0.33,
               0.3, -0.25, 0.29, -0.2, 0.27, -0.15, 0.05, -0.08, -0.3, -0.1, -0.56, -0.24];
      egri(c, G);
      c.fillStyle = dikey(c, -0.36, 0.2, [[0, "#a57c4a"], [0.35, "#76542f"], [1, "#2c1f14"]]); c.fill();
      c.save(); c.clip();
      for (i = 0; i < 13; i += 1) {                          /* kaplama tahtaları */
        c.strokeStyle = i % 2 ? "rgba(28,16,8,.65)" : "rgba(228,190,130,.22)"; c.lineWidth = 0.006;
        c.beginPath(); c.moveTo(-0.6, -0.26 + i * 0.036); c.bezierCurveTo(-0.3, -0.1 + i * 0.028, 0.1, -0.08 + i * 0.026, 0.52, -0.2 + i * 0.034); c.stroke();
      }
      for (i = 0; i < 46; i += 1) { c.fillStyle = r() < 0.5 ? "rgba(90,150,100,.4)" : "rgba(20,12,6,.4)"; elips(c, r(-0.5, 0.48), r(-0.3, 0.18), r(0.006, 0.03), r(0.004, 0.012)); c.fill(); }
      c.fillStyle = "#0a0a0c"; yol(c, [-0.24, -0.02, -0.17, -0.07, -0.08, -0.04, 0.01, -0.07, 0.07, 0.0, 0.05, 0.09, -0.02, 0.14, -0.12, 0.12, -0.2, 0.14, -0.27, 0.06]); c.fill();
      c.strokeStyle = "#5d4226"; c.lineWidth = 0.014;
      [-0.2, -0.12, -0.03, 0.04].forEach(function (x) { c.beginPath(); c.moveTo(x, -0.09); c.quadraticCurveTo(x - 0.02, 0.04, x + 0.02, 0.18); c.stroke(); });
      c.restore();
      c.strokeStyle = "#c79a5c"; c.lineWidth = 0.013;       /* küpeşte */
      c.beginPath(); c.moveTo(-0.56, -0.24); c.bezierCurveTo(-0.3, -0.1, 0.05, -0.08, 0.27, -0.15); c.lineTo(0.3, -0.335); c.lineTo(0.5, -0.365); c.stroke();
      c.lineWidth = 0.018; hat(c, -0.55, -0.24, -0.66, -0.33);
      [0.33, 0.385, 0.44].forEach(function (x) { c.fillStyle = "#2a1c0e"; c.fillRect(x - 0.005, -0.295, 0.042, 0.062); c.fillStyle = "rgba(150,255,214,.55)"; c.fillRect(x, -0.29, 0.032, 0.052); });
      [0.17, 0.25, 0.33].forEach(function (x) { c.fillStyle = "#b98d4e"; daire(c, x, 0.0, 0.021); c.fill(); c.fillStyle = "#0c1a1c"; daire(c, x, 0.0, 0.014); c.fill(); });
    });
  }
  /** Hazine sandığı: geminin yarığında; tıklayınca kapağı açılır. */
  function _sandik_ciz(c, h, s, dy, zaman) {
    var yk = yakinlik(h.x, h.y + dy, 110);
    h.ac = kar(h.ac, h.acik || yk > 0.3 ? 1 : 0.24, enk(1, s * 5));
    var b = h.boy, i;
    c.save(); c.translate(h.x, h.y + dy); c.scale(b, b); c.rotate(-0.06);
    c.globalCompositeOperation = "lighter";
    isik(c, 0, -26, 90, [255, 196, 70], h.ac * (0.7 + 0.2 * sin(zaman * 2.2)));
    c.globalCompositeOperation = "source-over";
    c.save(); c.translate(-24, -20); c.rotate(-h.ac * 1.25);
    c.fillStyle = dikey(c, -20, 0, [[0, "#a86a30"], [1, "#5a3414"]]);
    egri(c, [0, 0, -1, -22, 49, -22, 48, 0, 32, 0, 16, 0, 0, 0]); c.fill();
    c.strokeStyle = "#e9c15a"; c.lineWidth = 3; c.stroke(); hat(c, 24, -17, 24, 0); c.restore();
    c.fillStyle = "#ffcf4a";
    for (i = 0; i < 13; i += 1) { elips(c, -18 + (i * 29 % 38), -20 - (i * 7 % 6) * h.ac, 5, 3, i); c.fillStyle = i % 3 ? "#ffcf4a" : "#fff0a8"; c.fill(); }
    c.fillStyle = "#ff4f6d"; yol(c, [6, -30 * h.ac - 6, 11, -24 * h.ac - 8, 6, -19, 1, -24 * h.ac - 8]); c.fill();
    c.fillStyle = dikey(c, -20, 10, [[0, "#8f5826"], [1, "#4a2a10"]]); c.fillRect(-24, -19, 48, 29);
    c.strokeStyle = "#e9c15a"; c.lineWidth = 3; c.strokeRect(-24, -19, 48, 29); hat(c, -12, -19, -12, 10); hat(c, 12, -19, 12, 10);
    c.fillStyle = "#ffe08a"; c.fillRect(-4, -16, 8, 10);
    for (i = 0; i < 6; i += 1) { c.fillStyle = i % 2 ? "#ffd75e" : "#e0a52c"; elips(c, 30 + i * 7 - (i % 2) * 10, 9 + (i % 3) * 2, 5, 2.4); c.fill(); }
    c.restore();
  }

  return {
    kur: function (d) {
      var r = tohum(77), o = d.o, i, h = d.h, B = d.bant;
      d.dunya = B ? h : h * 2.35;
      d.dip = d.dunya - (B ? 34 : 92 * o);          /* kumun üst çizgisi */
      if (!d.tas) d.tas = doku(256, 34, 5.5, 4);

      /* RESİF: iki yan, iki uzaklık. Raflar [y, uzunluk, eteğin boyu]. */
      var g = Math.ceil(d.kenar + (B ? 0 : 70)), m = d.kenar;
      d.duvar = [];
      if (!B) {
        var fark = d.dunya - h;
        [[0.5, 0.5, 0.62, 0.8, 0.34, 0.3], [1, 0.34, 0.12, 0.62, 0, 0]].forEach(function (k, q) {
          [0, 1].forEach(function (yan) {
            var boy = Math.ceil(h + fark * k[0]) + 4, kay = yan ? -0.13 : 0;
            var raf = q ? [[h * (0.8 + kay), m * 0.46, h * 0.3], [h * (1.3 + kay), m * 0.34, h * 0.24], [h * (1.78 + kay), m * 0.4, h * 0.3]]
              : [[h * (0.5 + kay), m * 0.36, h * 0.3], [h * (1.02 + kay), m * 0.4, h * 0.3], [h * (1.45 + kay), m * 0.3, h * 0.3]];
            var s = _duvar(g, boy, m * k[1], raf, o * (q ? 1 : 0.7), 31 + q * 10 + yan * 3, d.tas);
            _suya_batir(s, d.dunya, q ? 0.1 : 0.55, q ? 0.62 : 0.86);
            d.duvar.push({ s: s, yan: yan, p: k[0] });
          });
        });
      }

      /* DİP: kum, üstünde yıldız, kabuk, mercan öbekleri ve gemi */
      var kum_tepe = gurultu(8), gb = B ? h * 1.15 : enk(430, d.kenar * 1.25);
      function kum(x) { return (kum_tepe(x / 190, 1, 3) - 0.5) * 44 * o; }
      d.kum = kum;
      var ust = gb * 1.0;                            /* resmin kum üstü payı */
      d.taban = damga(d.w, ust + d.dunya - d.dip + 4, 1.25, function (c, w, yuk) {
        var x, k;
        c.translate(0, ust);
        c.beginPath(); c.moveTo(0, yuk);
        for (x = 0; x <= w + 8; x += 8) c.lineTo(x, kum(x));
        c.lineTo(w, yuk); c.closePath();
        c.fillStyle = dikey(c, -20 * o, yuk - ust, [[0, "#e2cf98"], [0.35, "#b79d68"], [1, "#54513f"]]); c.fill();
        dokula(c, d.tas, 0.35);
        c.save(); c.clip();
        for (k = 0; k < 9; k += 1) {                 /* kum dalgacıkları */
          c.strokeStyle = k % 2 ? "rgba(255,246,206,.38)" : "rgba(84,64,34,.3)"; c.lineWidth = 2.2 * o;
          c.beginPath();
          for (x = 0; x <= w; x += 10) c.lineTo(x, kum(x) + (10 + k * 11) * o + sin(x / (24 + k * 3) + k) * 3 * o);
          c.stroke();
        }
        c.restore();
        var gemi = _gemi_ciz(gb), gx = B ? w * 0.84 : d.sag + d.kenar * 0.5;
        bas(c, gemi, gx - gb * 0.64, kum(gx) - gb * 0.88 + 26 * o);
        for (k = 0; k < (B ? 9 : 15); k += 1) {
          x = k % 2 ? r(0, d.sol * 0.94) : r(d.sag, w);
          if (abs(x - gx) < gb * 0.5) x = r(0, d.sol * 0.8);
          RESIF[k % 5](c, x, kum(x) + 8 * o, r(56, 130) * o, -Math.PI / 2 + r(-0.15, 0.15), MERCAN[(k * 3) % 7], r);
        }
        for (k = 0; k < 12; k += 1) {
          x = r(0, w); _deniz_yildizi(c, x, kum(x) + r(18, 60) * o, r(9, 16) * o, MERCAN[[0, 1, 4][k % 3]], r(0, 6));
          x = r(0, w); _kabuk_ciz(c, x, kum(x) + r(14, 62) * o, r(7, 13) * o, [hx("#ffd9c2"), hx("#f7b4c4"), hx("#fff0d8")][k % 3], r(-0.6, 0.6));
        }
      });
      d.taban_ust = ust;
      _suya_batir(d.taban, 1e9, 0, 0);
      var c2 = d.taban.t.getContext("2d");
      c2.globalCompositeOperation = "source-atop";
      c2.fillStyle = rgb(su(B ? 0.4 : 0.86), B ? 0.25 : 0.42); c2.fillRect(0, 0, d.w, d.taban.h);
      c2.globalCompositeOperation = "source-over";
      var gx = B ? d.w * 0.84 : d.sag + d.kenar * 0.5;
      d.sandik = { x: gx - gb * 0.12, y: d.dip + kum(gx) + 22 * o, boy: gb / 330, ac: 0.24, acik: false };

      /* IŞIK: yüzeyden inen huzmenin yumuşak kenarlı resmi */
      if (!d.huzme) {
        d.huzme = damga(64, 256, 1, function (c) {
          for (var x = 0; x < 64; x += 1) {
            var a = Math.pow(sin(x / 64 * Math.PI), 2.2);
            c.fillStyle = dikey(c, 0, 256, [[0, rgb([190, 255, 246], a * 0.5)], [0.5, rgb([150, 240, 240], a * 0.2)], [1, rgb([120, 220, 230], 0)]]);
            c.fillRect(x, 0, 1.2, 256);
          }
        });
        d.ag = damga(256, 128, 1, function (c) {     /* yüzeyde oynaşan ışık ağı */
          var n = gurultu(12), v = c.createImageData(256, 128);
          for (var y = 0; y < 128; y += 1) for (var x = 0; x < 256; x += 1) {
            var u = sin(x / 256 * PI2) * 2 + 5, w = cos(x / 256 * PI2) * 2 + 5;
            var e = 1 - abs(n(u + y / 26, w - y / 30, 3) - 0.5) * 9, k = (y * 256 + x) * 4;
            v.data[k] = 205; v.data[k + 1] = 255; v.data[k + 2] = 246;
            v.data[k + 3] = enb(0, e) * enb(0, e) * 190 * (1 - y / 128);
          }
          c.putImageData(v, 0, 0);
        });
        d.kareler = {}; Object.keys(BALIK).forEach(function (a) { d.kareler[a] = _balik_kareleri(a); });
        d.kp = [_kaplumbaga_parcalari(0), _kaplumbaga_parcalari(1)];
        d.yaprak = damga(46, 16, 2, function (c) {
          egri(c, [0, 8, 10, -2, 30, 0, 46, 9, 30, 16, 12, 17, 0, 8]);
          c.fillStyle = dikey(c, 0, 16, [[0, "#a9c94a"], [0.5, "#5f8f30"], [1, "#1f4a26"]]); c.fill();
          c.strokeStyle = "rgba(226,240,150,.55)"; c.lineWidth = 0.9; hat(c, 2, 8, 42, 9);
        });
      }

      /* YOSUN ORMANI: iki yandan yükselen, imlecin akıntısıyla eğilen */
      d.yosun = [];
      var ys = B ? 5 : d.sade ? 4 : 9;
      for (i = 0; i < ys; i += 1) {
        var yer = [[0, 0.8], [1, 0.67], [0, 1.3], [1, 1.17], [0, 1.78], [1, 1.65]][i % 6];
        var sag = yer[0], yy = B || i > 6 ? d.dip : h * yer[1];
        if (i > 6) sag = 0;                          /* dipte sağda gemi var */
        var ux = B ? r(0.02, 0.5) * d.w : r(0.04, 0.42) * d.kenar;
        d.yosun.push({ x: sag && !B ? d.w - ux : ux, y: yy + 6, n: Math.round(r(8, 15) * (B ? 0.7 : 1)), faz: r(0, 6), boy: r(0.8, 1.25) * o, egim: 0 });
      }

      /* SÜRÜLER: her sürünün gezdiği görünmez bir hedefi var */
      d.suru = []; d.balik = [];
      var ks = d.sade ? 0.5 : 1;
      [["sardalya", 46, 0.3, 0.24, 0], ["cerrah", 9, 0.78, 0.36, 1], ["kelebek", 6, 1.22, 0.42, 0],
       ["palyaco", 7, 0.72, 0.4, 0], ["sardalya", 26, 1.55, 0.24, 1], ["cerrah", 7, 1.36, 0.34, 1]].forEach(function (k, q) {
        if (B && q > 3) return;
        var S = { tur: k[0], y: B ? h * (0.3 + q * 0.1) : h * k[2], faz: q * 1.9, x: 0, hy: 0, yan: k[4] };
        d.suru.push(S);
        var bx = k[4] ? d.sag + d.kenar * 0.5 : d.kenar * 0.5;
        for (var j = 0; j < k[1] * ks; j += 1) {
          d.balik.push({ s: q, x: bx + r(-120, 120) * o, y: S.y + r(-60, 60) * o, vx: r(20, 40), vy: 0,
                         boy: k[3] * r(0.8, 1.2) * enb(0.7, o) * (B ? 1.15 : 1.35), faz: r(0, 6), z: r(0.7, 1) });
        }
      });

      /* KAPLUMBAĞALAR (iki tür) */
      d.kaplumbaga = [];
      (B ? [[0.3, 0.42, 0]] : [[0.2, 0.42, 0], [0.84, 0.24, 1], [0.8, 1.1, 0], [0.16, 1.62, 1]]).forEach(function (k, q) {
        d.kaplumbaga.push({ x: k[0] * d.w, y: k[1] * h, ey: k[1] * h, boy: (B ? 0.62 : r(0.82, 1.1) * enb(0.75, o)), yon: q % 2 ? -1 : 1,
                            faz: r(0, 6), tur: k[2], egim: 0, hiz: r(14, 22), ilgi: 0 });
      });

      /* DENİZANALARI */
      d.ana = [];
      var AR = [[255, 120, 190], [120, 190, 255], [190, 130, 255], [110, 255, 214], [255, 170, 120]];
      (B ? [[0.62, 0.34]] : [[0.88, 0.62], [0.1, 1.02], [0.93, 1.32], [0.17, 1.42], [0.86, 1.72], [0.08, 1.9]]).forEach(function (k, q) {
        if (d.sade && q > 3) return;
        d.ana.push(_denizanasi_kur(k[0] * d.w, k[1] * h, r(26, 44) * enb(0.6, o), AR[q % 5]));
      });

      d.balon = { x: d.kenar * 0.62, y: 0, ev: B ? d.w * 0.5 : d.kenar * 0.62, ey: B ? h * 0.5 : h * 0.66, boy: enb(0.62, o), yon: 1, sis: 0, faz: 0 };
      d.fener = B ? null : { x: d.kenar * 0.5, ev: d.kenar * 0.5, y: h * 2.02, boy: enb(0.75, o), yon: 1, agiz: 0.35 };
      d.yengec = [];
      for (i = 0; i < (B ? 2 : 4); i += 1) {
        var yx = i % 2 ? r(d.sag, d.w - 20) : r(20, enb(40, d.sol - 20));
        d.yengec.push({ x: yx, y: d.dip + r(16, 44) * o, boy: r(0.7, 1) * enb(0.6, o), faz: r(0, 6), yon: 1, kiz: 0, bekle: r(0, 4) });
      }
      /* Ara sıra geçenler: biri biter, biraz sonra başkası gelir. */
      d.gecen = null; d.gecen_bekle = 5; d.gecen_sira = 0;
      d.kar_ = [];                                   /* deniz karı */
      for (i = 0; i < (d.sade ? 40 : 110); i += 1) {
        d.kar_.push({ x: r(0, d.w), y: r(0, h), r: r(0.5, 1.9), z: r(0.3, 1.2), f: r(0, 6) });
      }
      d.kabarcik = []; d.pirilti = []; d.kaynak = 0;
    },

    kabarcik_at: function (d, x, y, n, guc) {
      for (var i = 0; i < n && d.kabarcik.length < 160; i += 1) {
        d.kabarcik.push({ x: x + rast(-8, 8), y: y + rast(-8, 8), vx: rast(-guc, guc), vy: rast(-guc, guc * 0.3), r: rast(1.5, 7), f: rast(0, 6), t: 0 });
      }
    },

    ciz: function (c, d, s) {
      var i, k, h = d.h, w = d.w, z = d.zaman, kam = d.kay * (d.dunya - h), B = d.bant;
      var ust = B ? 0.1 : kam / d.dunya, alt = B ? 0.55 : (kam + h) / d.dunya, o = d.o;
      d.kam = kam;
      c.fillStyle = dikey(c, 0, h, [[0, rgb(su(ust))], [0.5, rgb(su((ust + alt) / 2))], [1, rgb(su(alt))]]);
      c.fillRect(0, 0, w, h);

      /* GÜNEŞ HUZMELERİ: derine indikçe söner, imlece doğru eğilir */
      var gunes = enb(0, 1 - ust * 2.1);
      if (gunes > 0.01) {
        c.globalCompositeOperation = "lighter";
        for (i = 0; i < 9; i += 1) {
          var hxx = ((i * 0.137 + 0.02 + sin(z * 0.05 + i) * 0.03) % 1.1) * w;
          c.save(); c.translate(hxx, -30 - kam * 0.5);
          c.rotate(0.2 + sin(z * 0.11 + i * 2) * 0.06 + (i / 9 - 0.5) * 0.3 - fare.sx * 0.16);
          c.globalAlpha = gunes * (0.55 + 0.4 * sin(z * 0.45 + i * 1.7));
          c.drawImage(d.huzme.t, -60, 0, 60 + (i % 4) * 46, h * (0.95 + (i % 3) * 0.25));
          c.restore();
        }
        c.globalAlpha = gunes * 0.75;                /* yüzeydeki ışık ağı */
        var ay = -kam * 0.9, ah = enk(120, h * 0.2);
        for (i = -1; i < w / 512 + 1; i += 1) {
          c.drawImage(d.ag.t, i * 512 + (z * 12) % 512, ay, 512, ah);
          c.drawImage(d.ag.t, i * 512 - (z * 17) % 512 + 200, ay, 512, ah * 0.7);
        }
        c.globalAlpha = 1; c.globalCompositeOperation = "source-over";
      }

      /* uzaktan geçen: balina, köpekbalığı ya da denizaltı */
      this.gecenler(c, d, s, kam);

      for (i = 0; i < d.duvar.length; i += 1) {
        var v = d.duvar[i], px = (v.p < 1 ? 6 : 14) * fare.sx;
        if (i === 2) this.arka_canlilar(c, d, s, kam);
        c.save();
        if (v.yan) { c.translate(w - px + 14, 0); c.scale(-1, 1); } else c.translate(-px - 14, 0);
        bas(c, v.s, 0, -kam * v.p); c.restore();
      }
      if (!d.duvar.length) this.arka_canlilar(c, d, s, kam);

      /* DİP */
      if (d.dip - d.taban_ust - kam < h) {
        bas(c, d.taban, 0, d.dip - d.taban_ust - kam);
        _sandik_ciz(c, d.sandik, s, -kam, z);
        for (i = 0; i < d.yengec.length; i += 1) {
          var y = d.yengec[i], yk = yakinlik(y.x, y.y - kam, 120);
          y.kiz = kar(y.kiz, yk > 0 ? 1 : 0, enk(1, s * 6));
          y.bekle -= s;
          if (yk > 0) { y.yon = y.x < fare.x ? -1 : 1; y.bekle = 1.2; }
          else if (y.bekle < -3) { y.bekle = rast(1, 5); y.yon = Math.random() < 0.5 ? -1 : 1; }
          var yh = yk > 0 ? 95 : y.bekle < 0 ? 20 : 0;
          y.x += y.yon * yh * s; y.faz += s * yh * 0.22;
          if (y.x < 14 || y.x > w - 14) { y.yon = -y.yon; y.x = sikistir(14, w - 14, y.x); }
          _yengec_ciz(c, y, d.kum(y.x) * 0.6 - kam, z);
        }
      }
      if (d.fener && d.fener.y - kam < h + 120) _fener_ciz(c, d.fener, s, -kam, z);

      /* YOSUN */
      for (i = 0; i < d.yosun.length; i += 1) {
        var ys = d.yosun[i], x = ys.x, yy = ys.y - kam;
        if (yy < -20 || yy - ys.n * 26 * o > h + 20) continue;
        ys.egim = kar(ys.egim, yakinlik(x, yy - 120 * o, 210) * sikistir(-1, 1, fare.vx / 500), enk(1, s * 2.4));
        for (k = 0; k < ys.n; k += 1) {
          var a = -Math.PI / 2 + (sin(z * 0.7 + ys.faz + k * 0.42) * 0.17 + ys.egim * 0.9) * (0.25 + k / ys.n);
          var nx = x + cos(a) * 22 * ys.boy, ny = yy + sin(a) * 22 * ys.boy;
          c.strokeStyle = "#3c6a2c"; c.lineWidth = kar(5, 1.6, k / ys.n) * ys.boy; hat(c, x, yy, nx, ny);
          c.save(); c.translate(x, yy); c.rotate(a + (k % 2 ? 0.75 : -0.75) + sin(z + k) * 0.1);
          var bb = ys.boy * kar(1.15, 0.6, k / ys.n); c.scale(bb, bb); bas(c, d.yaprak, 0, -8); c.restore();
          x = nx; yy = ny;
        }
      }

      _balon_ciz(c, d.balon, s, -kam);
      this.on_canlilar(c, d, s, kam);

      /* DENİZ KARI ve KABARCIK */
      c.fillStyle = "rgba(214,244,246,.55)";
      for (i = 0; i < d.kar_.length; i += 1) {
        var p = d.kar_[i];
        p.y += s * (5 + p.z * 7); p.x += sin(z * 0.4 + p.f) * s * 5 + fare.vx * s * 0.02 * p.z;
        var ky = ((p.y - kam * p.z) % h + h) % h; if (p.x < 0) p.x += w; else if (p.x > w) p.x -= w;
        c.globalAlpha = 0.25 + 0.35 * abs(sin(z * 0.6 + p.f)); c.fillRect(p.x, ky, p.r, p.r);
      }
      c.globalAlpha = 1;
      d.kaynak -= s;
      if (d.kaynak < 0) { d.kaynak = rast(0.5, 1.6); this.kabarcik_at(d, Math.random() < 0.5 ? rast(0, d.sol * 0.8) : rast(d.sag + d.kenar * 0.2, w), kam + h + 8, 3, 6); }
      for (i = d.kabarcik.length - 1; i >= 0; i -= 1) {
        var b = d.kabarcik[i]; b.t += s;
        b.vy += (-(50 + b.r * 9) - b.vy) * s * 1.8; b.vx *= 1 - s * 2;
        b.x += (b.vx + sin(b.t * 5 + b.f) * 14) * s; b.y += b.vy * s;
        var by = b.y - kam;
        if (by < -12 || b.t > 14) { d.kabarcik.splice(i, 1); continue; }
        c.strokeStyle = "rgba(220,255,255,.75)"; c.lineWidth = 1.1; daire(c, b.x, by, b.r); c.stroke();
        c.fillStyle = "rgba(190,246,250,.13)"; c.fill();
        c.fillStyle = "rgba(255,255,255,.85)"; daire(c, b.x - b.r * 0.35, by - b.r * 0.4, b.r * 0.2); c.fill();
      }

      /* IŞILDAYAN PLANKTON: imlecin geçtiği yerde uyanır */
      if (s && fare.var_mi && fare.hiz > 60 && d.pirilti.length < 170) {
        for (i = 0; i < enk(4, fare.hiz / 260); i += 1) {
          d.pirilti.push({ x: fare.x + rast(-14, 14), y: fare.y + rast(-14, 14), vx: fare.vx * 0.05 + rast(-14, 14), vy: fare.vy * 0.05 + rast(-14, 14), t: 0, u: rast(0.7, 1.9), r: rast(5, 15) });
        }
      }
      c.globalCompositeOperation = "lighter";
      for (i = d.pirilti.length - 1; i >= 0; i -= 1) {
        var q = d.pirilti[i]; q.t += s;
        if (q.t > q.u) { d.pirilti.splice(i, 1); continue; }
        q.vx *= 1 - s * 1.5; q.vy *= 1 - s * 1.5; q.x += q.vx * s; q.y += q.vy * s;
        isik(c, q.x, q.y, q.r, [70, 240, 225], sin(q.t / q.u * Math.PI) * 0.95);
      }
      c.globalCompositeOperation = "source-over";
    },

    gecenler: function (c, d, s, kam) {
      if (!d.gecen) {
        d.gecen_bekle -= s;
        if (d.gecen_bekle > 0) return;
        var tur = d.gecen_sira % 3, yon = Math.random() < 0.5 ? 1 : -1; d.gecen_sira += 1;
        var o = enb(0.55, d.o);
        if (tur === 0) d.gecen = { tur: 0, resim: d.r0 || (d.r0 = _balina_resmi()), boy: (d.bant ? 0.5 : 1.15) * o, hiz: 34, yari: 270 };
        if (tur === 1) { d.gecen = { tur: 1, resim: d.r1 || (d.r1 = _denizalti_resmi()), boy: (d.bant ? 0.7 : 0.82) * o, hiz: 38, yari: 220 }; yon = 1; }
        if (tur === 2) d.gecen = { tur: 2, resim: d.r2 || (d.r2 = _kopek_resmi()), boy: (d.bant ? 0.8 : 1.0) * o, hiz: 64, yari: 160 };
        var g0 = d.gecen; g0.yon = yon; g0.faz = 0; g0.x = yon > 0 ? -g0.yari * g0.boy : d.w + g0.yari * g0.boy;
        g0.y = kam + d.h * rast(0.24, 0.6);
      }
      var g = d.gecen; g.faz += s * (g.tur === 2 ? 5 : 1.5); g.x += g.hiz * g.yon * s;
      /* sütunun arkasında zaten görünmüyor: orayı hızlı geçsin */
      if (!d.bant && g.x > d.sol + 40 && g.x < d.sag - 40) g.x += g.hiz * g.yon * s * 2.5;
      if (g.x < -g.yari * g.boy - 10 || g.x > d.w + g.yari * g.boy + 10) { d.gecen = null; d.gecen_bekle = rast(5, 13); return; }
      if (g.tur === 1) { _denizalti_ciz(c, g, -kam, d.zaman); if (s && Math.random() < s * 5) this.kabarcik_at(d, g.x - 130 * g.boy, g.y, 1, 5); return; }
      if (g.tur === 2) { _kopek_ciz(c, g, s, -kam); return; }
      c.save(); c.translate(g.x, g.y - kam + sin(g.faz * 0.5) * 10); c.scale(g.yon * g.boy, g.boy); c.globalAlpha = 0.8;
      dilimle(c, g.resim, 40, function (o) { return sin(g.faz - o * 2.4) * 26 * Math.pow(1 - o, 2); });
      c.restore();
    },

    arka_canlilar: function (c, d, s, kam) {
      for (var i = 0; i < d.ana.length; i += 1) {
        var m = d.ana[i];
        if (s === 0 || (m.y - kam > -200 && m.y - kam < d.h + 160)) _denizanasi_ciz(c, m, s, -kam, d.zaman);
      }
    },

    on_canlilar: function (c, d, s, kam) {
      var i, k, z = d.zaman, B = d.bant;
      /* hedefler: her sürü kendi yanında süzülür, sardalyalar sayfayı aşar */
      for (i = 0; i < d.suru.length; i += 1) {
        var S = d.suru[i], t = z * 0.11 + S.faz;
        var mx = B ? d.w * (0.5 + 0.46 * sin(t)) : S.tur === "sardalya" ? d.w * (0.5 + 0.55 * sin(t * 1.2 + (S.yan ? 0 : 3)))
          : (S.yan ? d.sag + d.kenar * 0.5 : d.kenar * 0.5) + sin(t * 2) * d.kenar * 0.36;
        S.x = mx; S.hy = S.y + sin(t * 2.7) * (B ? 24 : 70) * d.o;
      }
      for (i = 0; i < d.balik.length; i += 1) {
        var b = d.balik[i], H = d.suru[b.s], ax = (H.x - b.x) * 0.9, ay = (H.hy - b.y) * 1.1;
        for (k = i - 8; k < i; k += 1) {              /* yakın komşudan ayrıl */
          if (k < 0 || d.balik[k].s !== b.s) continue;
          var n = d.balik[k], dx = b.x - n.x, dy = b.y - n.y, u2 = dx * dx + dy * dy + 1, m2 = 26000 * b.boy * b.boy * (H.tur === "sardalya" ? 0.42 : 0.8);
          if (u2 < m2) { var it = (m2 - u2) / m2 * 90; dx /= sqrt(u2); dy /= sqrt(u2); ax += dx * it; ay += dy * it; n.vx -= dx * it * s; n.vy -= dy * it * s; }
        }
        ax += sin(z * 1.3 + b.faz * 7) * 40; ay += cos(z * 1.1 + b.faz * 5) * 30;
        var g = yakinlik(b.x, b.y - kam, 150);         /* imleçten kaç */
        if (g > 0) { var fx = b.x - fare.x, fy = b.y - kam - fare.y, fu = Math.hypot(fx, fy) || 1; ax += fx / fu * g * 1500; ay += fy / fu * g * 1500; }
        b.vx += ax * s; b.vy += ay * s;
        var v = Math.hypot(b.vx, b.vy) || 1, tv = g > 0 || b.korku > 0 ? 330 : 78;
        b.korku = enb(0, (b.korku || 0) - s);
        if (v > tv) { var fr = 1 - enk(1, s * 3) * (1 - tv / v); b.vx *= fr; b.vy *= fr; }
        b.vy *= 1 - s * 0.8; b.x += b.vx * s; b.y += b.vy * s; b.faz += s * (5 + v * 0.05);
        var ey = b.y - kam; if (ey < -40 || ey > d.h + 40) continue;
        var kare_ = d.kareler[H.tur][Math.floor(b.faz * 1.6) & 7];
        c.save(); c.translate(b.x, ey); c.scale((b.vx < 0 ? -1 : 1) * b.boy, b.boy);
        c.rotate(sikistir(-0.8, 0.8, Math.atan2(b.vy, abs(b.vx) + 20))); c.globalAlpha = b.z;
        c.drawImage(kare_.t, -62, -48, 124, 96); c.restore();
      }
      c.globalAlpha = 1;

      for (i = 0; i < d.kaplumbaga.length; i += 1) {
        var q = d.kaplumbaga[i], yk = yakinlik(q.x, q.y - kam, 330);
        q.ilgi = enb(0, q.ilgi - s);
        /* meraklı: imleç yakındaysa ya da çağrıldıysa oraya yüzer */
        var hv = q.hiz * (q.ilgi > 0 ? 4 : 1), hy = q.ey;
        if (q.ilgi > 0) { q.yon = abs(q.hx - q.x) < 12 ? q.yon : q.hx > q.x ? 1 : -1; hy = q.hy; if (abs(q.hx - q.x) < 30) q.ilgi = enk(q.ilgi, 0.3); }
        q.bakis = kar(q.bakis || 0, yk > 0 ? sikistir(-0.5, 0.5, (fare.y - q.y + kam) * 0.004) : 0, enk(1, s * 3));
        q.x += q.yon * hv * s; var oy = q.y; q.y += (hy + sin(z * 0.3 + i * 2) * 26 * d.o - q.y) * enk(1, s * (q.ilgi > 0 ? 1.6 : 0.5));
        q.egim = kar(q.egim, s ? sikistir(-0.5, 0.5, (q.y - oy) / s / (hv + 20)) : 0, enk(1, s * 2));
        q.faz += s * (1.5 + (q.ilgi > 0 ? 3.5 : 0));
        var pay = 110 * q.boy;
        if (q.x > d.w + pay) q.x = -pay; if (q.x < -pay) q.x = d.w + pay;
        if (!B && q.x > d.sol + 90 && q.x < d.sag - 90) q.x += q.yon * hv * s * 5;
        if (q.y - kam > -140 && q.y - kam < d.h + 140) { c.save(); c.translate(0, -kam); _kaplumbaga_ciz(c, q, d.kp[q.tur]); c.restore(); }
      }
    },

    tiklandi: function (d, x, y) {
      var w = y + d.kam, i, sn = d.sandik;
      this.kabarcik_at(d, x, w, 22, 90);
      for (i = 0; i < 26; i += 1) {
        var a = rast(0, PI2), g = rast(40, 230);
        d.pirilti.push({ x: x, y: y, vx: cos(a) * g, vy: sin(a) * g, t: 0, u: rast(0.8, 1.8), r: rast(6, 18) });
      }
      if (Math.hypot(sn.x - x, sn.y - 15 - w) < 70 * sn.boy) { sn.acik = !sn.acik; this.kabarcik_at(d, sn.x, sn.y - 20, 30, 60); return; }
      if (Math.hypot(d.balon.x - x, d.balon.y - w) < 70) { d.balon.sis = 1; return; }
      for (i = 0; i < d.ana.length; i += 1) if (Math.hypot(d.ana[i].x - x, d.ana[i].y - w) < 90) { d.ana[i].parla = 1.6; return; }
      for (i = 0; i < d.balik.length; i += 1) {           /* balıklar dağılır */
        var b = d.balik[i], dx = b.x - x, dy = b.y - w, u = Math.hypot(dx, dy) || 1;
        if (u < 260) { b.vx += dx / u * 420 * (1 - u / 260); b.vy += dy / u * 420 * (1 - u / 260); b.korku = 0.9; }
      }
      var en = null;                                     /* en yakın kaplumbağa gelir */
      d.kaplumbaga.forEach(function (k) { var u = Math.hypot(k.x - x, k.y - w); if (u < 700 && (!en || u < en.u)) en = { u: u, k: k }; });
      if (en) { en.k.ilgi = 6; en.k.hx = x; en.k.hy = w; }
    },
  };
});
