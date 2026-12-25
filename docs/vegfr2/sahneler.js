/* OnkoSilico — TEMA SAHNELERİ (A74).
 *
 * Bir tema bugüne kadar yalnızca renkti. Burası temanın "sahnesi":
 * metnin ARKASINDA duran, kendi çizdiğimiz figürlerden oluşan ince bir
 * katman. Dört temanın sahnesi var: Deniz, Yılbaşı, Moleküller, Gece
 * Gökyüzü. Açık, Koyu, Yüksek karşıtlık ve "Cihazımın ayarı" SAHNESİZ
 * kalır (yüksek karşıtlığın amacı az gören gözler; oraya figür konmaz).
 *
 * KLASİK BETİK, modül DEĞİL — `tema.js` ile aynı sebep: sayfa çift
 * tıklanarak (`file://`) da açılabiliyor, modül ithali orada engellenir.
 *
 * DIŞARIDAN HİÇBİR ŞEY İNMEZ: ne kütüphane ne resim. Bütün figürler
 * burada, tuvale (canvas) çizgiyle çiziliyor. Gizlilik bölümü "tema
 * seçimin tarayıcında kalır" diyor; dışarıdan bir dosya inseydi o söz
 * bozulurdu (bir resim isteği bile sunucuya "bu kişi buradaydı" der).
 *
 * RENKLERİ TEMADAN ALIR: `temalar.css` değişkenleri okunuyor
 * (`--mur`, `--bag`, ...). Yani sahne temanın renk dünyasının dışına
 * çıkmaz ve yeni bir tema renk değiştirdiğinde sahne de değişir.
 *
 * OKUNURLUK: tuval `pointer-events: none` taşır (tıklamayı asla
 * çalmaz), `z-index: -1` ile bütün metnin arkasındadır ve `temalar.css`
 * içindeki maske orta sütunu (metnin durduğu yer) ayrıca soldurur.
 *
 * PİL: sekme gizliyken döngü DURUR, saniyede en çok 30 kare çizilir,
 * dar ekranda/zayıf cihazda "sade kip" (yarı figür) açılır ve
 * "hareketi azalt" ayarı açıksa sahne TEK KARE çizilip donar.
 */
(function () {
  "use strict";

  /* Hangi temanın sahnesi var. Buradaki adlar `temalar.css` ve
     `tema.js` ile aynı olmalı; `tests/test_sahne.py` bunu ölçüyor. */
  var SAHNELI = ["deniz", "yilbasi", "molekul", "gece"];

  var tuval = null;     // <canvas>
  var cizgi = null;     // 2B bağlam
  var sahne = "";       // şu an kurulu sahnenin adı
  var durum = null;     // sahnenin kendi figürleri
  var istek = 0;        // requestAnimationFrame kimliği
  var son_kare = 0;
  var fare = { x: -9999, y: -9999, var_mi: false };
  var dokunuslar = [];  // tıklayınca çıkan küçük sürprizler

  /* ---------------- ortam soruları ---------------- */

  function azaltilmis() {
    try {
      return window.matchMedia
        && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    } catch (e) { return false; }
  }

  function sade_kip() {
    /* Telefon ve zayıf cihaz: figür sayısı yarıya iner. Ölçüt ekran
       genişliği ve çekirdek sayısı; ikisi de tarayıcıdan okunur. */
    try {
      return window.innerWidth < 760
        || (navigator.hardwareConcurrency || 8) <= 2
        || (navigator.deviceMemory || 8) <= 2;
    } catch (e) { return false; }
  }

  function tema() {
    return document.documentElement.getAttribute("data-tema") || "";
  }

  function sahnesi_var(ad) {
    for (var i = 0; i < SAHNELI.length; i += 1) {
      if (SAHNELI[i] === ad) return true;
    }
    return false;
  }

  /* ---------------- renk yardımcıları ---------------- */

  function rgba(deger, alfa) {
    var h = String(deger || "").trim();
    if (h.charAt(0) !== "#") return "rgba(150,170,200," + alfa + ")";
    h = h.slice(1);
    if (h.length === 3) {
      h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1)
        + h.charAt(2) + h.charAt(2);
    }
    if (h.length < 6) return "rgba(150,170,200," + alfa + ")";
    return "rgba(" + parseInt(h.slice(0, 2), 16) + ","
      + parseInt(h.slice(2, 4), 16) + ","
      + parseInt(h.slice(4, 6), 16) + "," + alfa + ")";
  }

  /* EN YÜKSEK FİGÜR SAYDAMLIĞI. Bu bir zevk ayarı değil, ÖLÇÜLMÜŞ bir
     tavan: figür metnin arkasındaki zemini açar ve karşıtlığı düşürür.
     Hesap (25 Aralık, erişilebilirlik denetimi): kenar boşluğunda
     katmanın kendi opaklığı 0.55, yani bir figürün zemine karışma oranı
     en çok 0.55 x EN_KOYU olur. Dört temanın hepsinde ikincil metnin
     (`--soluk`) karşıtlığı 4.5'in üstünde kalsın diye bu tavana ihtiyaç
     var. ÖLÇÜLDÜ, İKİ KEZ. İlk turda tavan 0.36'ydı; o hesap figürün
     her yerde, metnin de altında olabileceğini varsayıyordu. Sonra
     sayfanın geometrisi ölçüldü: bütün metin `.kutu` içinde, yani
     ortadaki 48rem'lik sütunda duruyor; maskenin tam güçlü bölgesi
     ancak ±28rem'den sonra başlıyor. Demek ki tavanı bağlayan yer
     kenar değil ORTA SÜTUN. Oradaki katman gücü 0.9 x 0.20 = 0.18 ve
     0.60'lık tavanla en kötü metin karşıtlığı 6.50 (sınır 4.5).
     Telefonda maske yok: 0.32 x 0.60 = 0.192, karşıtlık 5.0. Tavan bu
     yüzden 0.36'dan 0.60'a çıkabildi: Arat'ın istediği gibi figürler
     belirginleşti, metnin okunurluğu aynı kaldı.
     ÖLÇMEDEN DEĞİŞTİRME: `tests/test_sahne.py` bu sayıyı dosyadan okuyup
     dört temanın karşıtlığını yeniden hesaplıyor; büyütürsen test KALIR.
     (Denetimden önce gece sahnesinin yıldızları 1.0 saydamlıkla
     çiziliyordu ve kenar boşluğunda gövde yazısı 2.98'e düşüyordu.) */
  var EN_KOYU = 0.60;

  function renk(degisken, alfa) {
    var v = "";
    try {
      v = getComputedStyle(document.documentElement)
        .getPropertyValue(degisken);
    } catch (e) { v = ""; }
    return rgba(v, Math.min(alfa, EN_KOYU));
  }

  function rastgele(a, b) { return a + Math.random() * (b - a); }

  /* Figür sayısı EKRANIN ALANINA bağlı. Sabit sayı iki yerde birden
     yanlıştı: geniş bir ekranda sahne boş kalıyor, dar bir ekranda
     kalabalık görünüyordu. `sade` kipte sayı yarıya iner. */
  function sayi(d, bolen, en_az, en_cok) {
    var n = Math.round((d.w * d.h) / bolen);
    if (d.sade) n = Math.round(n / 2);
    return Math.max(en_az, Math.min(en_cok, n));
  }

  /* ================= SAHNELER =================
   * Her sahnede iki iş var:
   *   kur(d)      -> figürleri üretir (ekran ölçüsü değişince yeniden)
   *   ciz(d, s)   -> bir kare çizer; `s` saniye cinsinden geçen süre
   *                  (hareket azaltılmışsa 0 gelir: her şey durur)
   */

  var SAHNE = {};

  /* ---- DENİZ: kum, yıldız, kabuk, yengeç, batık gemi ve hazinesi,
          iki tür kaplumbağa, balık, köpekbalığı, denizaltı --------- */
  SAHNE.deniz = {
    kur: function (d) {
      /* BALIKLAR */
      var n = sayi(d, 95000, 5, 16);
      d.balik = [];
      for (var i = 0; i < n; i += 1) {
        d.balik.push({
          x: rastgele(0, d.w), y: rastgele(d.h * 0.08, d.h * 0.72),
          boy: rastgele(14, 32), hiz: rastgele(14, 34),
          yon: Math.random() < 0.5 ? -1 : 1, faz: rastgele(0, 6.3),
        });
      }
      /* KABARCIKLAR */
      d.kabarcik = [];
      var m = sayi(d, 30000, 12, 46);
      for (var j = 0; j < m; j += 1) {
        d.kabarcik.push({
          x: rastgele(0, d.w), y: rastgele(0, d.h),
          r: rastgele(1.5, 5), hiz: rastgele(10, 30), faz: rastgele(0, 6.3),
        });
      }
      /* KUM: sayfanın dibinde dalgalı bir şerit. Dipteki her şey
         (yıldız, kabuk, yengeç, gemi) bunun üstünde duruyor. */
      d.kum_yuk = Math.min(110, Math.max(60, d.h * 0.13));
      d.kum_tepe = [];
      for (var t = 0; t <= 14; t += 1) {
        d.kum_tepe.push(rastgele(-10, 14));
      }
      var dip = d.h - d.kum_yuk * 0.55;
      /* DENİZ YILDIZLARI ve KABUKLAR: kumun üstünde durağan. */
      d.yildiz = [];
      var y = sayi(d, 150000, 3, 10);
      for (var q = 0; q < y; q += 1) {
        d.yildiz.push({ x: rastgele(20, d.w - 20), y: dip + rastgele(4, 34),
                        r: rastgele(8, 15), aci: rastgele(0, 6.3) });
      }
      d.kabuk = [];
      var kb = sayi(d, 130000, 4, 12);
      for (var w = 0; w < kb; w += 1) {
        d.kabuk.push({ x: rastgele(15, d.w - 15), y: dip + rastgele(6, 38),
                       r: rastgele(6, 12), yon: Math.random() < 0.5 ? -1 : 1 });
      }
      /* YENGEÇLER: kumun üstünde yana yürüyorlar. */
      d.yengec = [];
      var yg = d.sade ? 1 : 3;
      for (var e = 0; e < yg; e += 1) {
        d.yengec.push({ x: rastgele(0, d.w), y: dip + rastgele(10, 30),
                        boy: rastgele(11, 17), hiz: rastgele(9, 20),
                        yon: Math.random() < 0.5 ? -1 : 1, faz: rastgele(0, 6.3) });
      }
      /* BATIK TAHTA GEMİ ve İÇİNDEKİ HAZİNE: sahnenin sabit noktası.
         Kumun içine gömülü ve yana yatmış; hazine sandığı güvertede
         açık duruyor, altınlar parıldıyor. */
      d.gemi = { x: d.w * (d.sade ? 0.5 : rastgele(0.55, 0.78)),
                 y: dip + 10, boy: Math.min(230, Math.max(130, d.w * 0.16)) };
      /* KAPLUMBAĞALAR: iki tür bir arada. `tur` 0 = Caretta caretta
         (iri başlı, kahve-amber kabuk), 1 = Chelonia mydas (yeşil
         kabuk, küçük baş). Arat çok sayıda istedi; artık sürekli
         sahnedeler, "arada bir geçen" değiller. */
      d.kaplumbaga = [];
      var kp = sayi(d, 230000, 3, 9);
      for (var r = 0; r < kp; r += 1) {
        d.kaplumbaga.push({
          x: rastgele(0, d.w), y: rastgele(d.h * 0.15, d.h * 0.78),
          boy: rastgele(30, 54), hiz: rastgele(7, 15),
          yon: Math.random() < 0.5 ? -1 : 1, faz: rastgele(0, 6.3),
          tur: r % 2,
        });
      }
      /* KÖPEKBALIKLARI: arada bir boydan boya geçiyorlar. */
      d.kopek = null;
      d.kopek_bekle = rastgele(5, 14);
      /* DENİZALTI: nadiren. Eski tip, kule ve lombozlarla. */
      d.denizalti = null;
      d.denizalti_bekle = rastgele(25, 60);
    },

    ciz: function (d, s) {
      var c = cizgi;
      var i;
      var govde = renk("--mur", 0.5);
      var kabarcik_rengi = renk("--bag", 0.45);
      var kum_rengi = renk("--dikkat-kenar", 0.42);
      var amber = renk("--dikkat-kenar", 0.6);
      var yesil = renk("--iyi-kenar", 0.55);
      var kirmizi = renk("--uyari-kenar", 0.6);
      var tahta = renk("--kenar-koyu", 0.6);
      var metal = renk("--soluk", 0.5);
      d.zaman = (d.zaman || 0) + s;

      /* kabarcıklar (en arkada) */
      for (var j = 0; j < d.kabarcik.length; j += 1) {
        var k = d.kabarcik[j];
        k.y -= k.hiz * s;
        k.faz += s;
        if (k.y < -10) { k.y = d.h + 10; k.x = rastgele(0, d.w); }
        c.beginPath();
        c.arc(k.x + Math.sin(k.faz) * 6, k.y, k.r, 0, 6.2832);
        c.strokeStyle = kabarcik_rengi;
        c.lineWidth = 1;
        c.stroke();
      }

      /* DENİZALTI (nadir, en arkada süzülür) */
      if (!d.denizalti) {
        d.denizalti_bekle -= s;
        if (d.denizalti_bekle <= 0) {
          d.denizalti = { x: -320, y: rastgele(d.h * 0.12, d.h * 0.4),
                          hiz: rastgele(26, 40),
                          boy: Math.min(260, Math.max(150, d.w * 0.17)) };
        }
      } else {
        d.denizalti.x += d.denizalti.hiz * s;
        if (d.denizalti.x > d.w + 340) {
          d.denizalti = null;
          d.denizalti_bekle = rastgele(40, 110);
        } else {
          _denizalti_ciz(c, d.denizalti, d.zaman, metal, amber);
        }
      }

      /* KUM ve üstündekiler */
      var dip = d.h - d.kum_yuk * 0.55;
      c.fillStyle = kum_rengi;
      c.beginPath();
      c.moveTo(0, d.h);
      c.lineTo(0, dip + d.kum_tepe[0]);
      for (i = 1; i < d.kum_tepe.length; i += 1) {
        c.lineTo((i / (d.kum_tepe.length - 1)) * d.w, dip + d.kum_tepe[i]);
      }
      c.lineTo(d.w, d.h);
      c.closePath();
      c.fill();

      for (i = 0; i < d.kabuk.length; i += 1) _kabuk_ciz(c, d.kabuk[i], amber);
      for (i = 0; i < d.yildiz.length; i += 1) _deniz_yildizi(c, d.yildiz[i], kirmizi);
      _gemi_ciz(c, d.gemi, d.zaman, tahta, amber, kirmizi);

      /* yengeçler */
      for (i = 0; i < d.yengec.length; i += 1) {
        var yg = d.yengec[i];
        yg.x += yg.hiz * yg.yon * s;
        yg.faz += s * 7;
        if (yg.x < -30) { yg.x = d.w + 30; }
        if (yg.x > d.w + 30) { yg.x = -30; }
        /* İmleç yaklaşınca yengeç ters yöne kaçar. */
        if (fare.var_mi && Math.abs(yg.x - fare.x) < 70
            && Math.abs(yg.y - fare.y) < 90) {
          yg.yon = (yg.x < fare.x) ? -1 : 1;
        }
        _yengec_ciz(c, yg, kirmizi);
      }

      /* KAPLUMBAĞALAR */
      for (i = 0; i < d.kaplumbaga.length; i += 1) {
        var kp = d.kaplumbaga[i];
        kp.x += kp.hiz * kp.yon * s;
        kp.faz += s * 1.6;
        if (kp.x < -90) kp.x = d.w + 90;
        if (kp.x > d.w + 90) kp.x = -90;
        _kaplumbaga_ciz(c, kp, kp.tur ? yesil : amber, metal);
      }

      /* BALIKLAR */
      for (i = 0; i < d.balik.length; i += 1) {
        var b = d.balik[i];
        b.x += b.hiz * b.yon * s;
        b.faz += s * 2;
        if (fare.var_mi) {
          var dx = b.x - fare.x, dy = b.y - fare.y;
          var uz = Math.sqrt(dx * dx + dy * dy);
          if (uz < 150 && uz > 0.5) b.y += (dy / uz) * (150 - uz) * s * 1.4;
        }
        if (b.y < 10) b.y = 10;
        if (b.y > dip - 10) b.y = dip - 10;
        if (b.x < -60) b.x = d.w + 60;
        if (b.x > d.w + 60) b.x = -60;
        _balik_ciz(c, b, govde);
      }

      /* KÖPEKBALIĞI */
      if (!d.kopek) {
        d.kopek_bekle -= s;
        if (d.kopek_bekle <= 0) {
          var sag = Math.random() < 0.5;
          d.kopek = { x: sag ? -200 : d.w + 200, yon: sag ? 1 : -1,
                      y: rastgele(d.h * 0.12, d.h * 0.6),
                      hiz: rastgele(45, 75),
                      boy: Math.min(150, Math.max(80, d.w * 0.09)) };
        }
      } else {
        d.kopek.x += d.kopek.hiz * d.kopek.yon * s;
        if (d.kopek.x > d.w + 220 || d.kopek.x < -220) {
          d.kopek = null;
          d.kopek_bekle = rastgele(12, 30);
        } else {
          _kopek_ciz(c, d.kopek, d.zaman, metal);
        }
      }

      /* tıklayınca o noktadan kabarcık yükselir */
      _dokunuslari_ciz(d, s, function (c2, nk, yas) {
        c2.beginPath();
        c2.arc(nk.x + Math.sin(yas * 3 + nk.faz) * 10,
               nk.y - yas * 70, 2 + yas * 4, 0, 6.2832);
        c2.strokeStyle = renk("--bag", Math.max(0, 0.6 - yas * 0.4));
        c2.lineWidth = 1.4;
        c2.stroke();
      });
    },

    /* Tıklayınca en yakın kaplumbağa imlece doğru dönsün: sahnenin
       "sana baktı" anı. */
    tiklandi: function (d, x) {
      if (!d.kaplumbaga) return;
      for (var i = 0; i < d.kaplumbaga.length; i += 1) {
        var kp = d.kaplumbaga[i];
        if (Math.abs(kp.x - x) < 220) kp.yon = (kp.x < x) ? 1 : -1;
      }
    },
  };

  function _balik_ciz(c, b, dolgu) {
    var y = b.y + Math.sin(b.faz) * 3;
    c.save();
    c.translate(b.x, y);
    c.scale(b.yon, 1);
    c.beginPath();
    c.moveTo(-b.boy, 0);
    c.quadraticCurveTo(-b.boy * 0.3, -b.boy * 0.42, b.boy * 0.55, 0);
    c.quadraticCurveTo(-b.boy * 0.3, b.boy * 0.42, -b.boy, 0);
    c.closePath();
    c.fillStyle = dolgu;
    c.fill();
    c.beginPath();
    c.moveTo(-b.boy, 0);
    c.lineTo(-b.boy * 1.45, -b.boy * 0.3);
    c.lineTo(-b.boy * 1.45, b.boy * 0.3);
    c.closePath();
    c.fill();
    c.restore();
  }

  /** İki tür: `tur` 0 Caretta caretta (iri baş), 1 Chelonia mydas. */
  function _kaplumbaga_ciz(c, t, kabuk, yuzgec) {
    var b = t.boy;
    var carpma = Math.sin(t.faz) * 0.35;     /* yüzgeç çırpışı */
    c.save();
    c.translate(t.x, t.y + Math.sin(t.faz * 0.6) * 3);
    c.scale(t.yon, 1);
    c.fillStyle = yuzgec;
    c.save();
    c.translate(-b * 0.08, -b * 0.3);
    c.rotate(-0.45 + carpma);
    c.beginPath(); c.ellipse(-b * 0.2, 0, b * 0.42, b * 0.13, 0, 0, 6.2832);
    c.fill(); c.restore();
    c.save();
    c.translate(-b * 0.08, b * 0.3);
    c.rotate(0.45 - carpma);
    c.beginPath(); c.ellipse(-b * 0.2, 0, b * 0.42, b * 0.13, 0, 0, 6.2832);
    c.fill(); c.restore();
    /* arka yüzgeçler */
    c.beginPath();
    c.ellipse(-b * 0.55, -b * 0.18, b * 0.16, b * 0.08, -0.5, 0, 6.2832);
    c.ellipse(-b * 0.55, b * 0.18, b * 0.16, b * 0.08, 0.5, 0, 6.2832);
    c.fill();
    /* kabuk */
    c.fillStyle = kabuk;
    c.beginPath();
    c.ellipse(0, 0, b * 0.56, b * 0.38, 0, 0, 6.2832);
    c.fill();
    /* kabuk levhaları (tür farkı: Caretta'da beş, mydas'ta dört) */
    c.strokeStyle = yuzgec;
    c.lineWidth = 1;
    var levha = t.tur ? 4 : 5;
    for (var i = 1; i < levha; i += 1) {
      var lx = -b * 0.45 + (i / levha) * b * 0.9;
      c.beginPath();
      c.moveTo(lx, -b * 0.3); c.lineTo(lx, b * 0.3);
      c.stroke();
    }
    /* baş: Caretta'nınki belirgin biçimde daha iri */
    c.fillStyle = kabuk;
    c.beginPath();
    var bas = t.tur ? 0.15 : 0.22;
    c.ellipse(b * 0.66, 0, b * bas, b * bas * 0.78, 0, 0, 6.2832);
    c.fill();
    c.restore();
  }

  function _deniz_yildizi(c, y, dolgu) {
    c.save();
    c.translate(y.x, y.y);
    c.rotate(y.aci);
    c.fillStyle = dolgu;
    c.beginPath();
    for (var i = 0; i < 10; i += 1) {
      var r = (i % 2 === 0) ? y.r : y.r * 0.42;
      var a = (i / 10) * 6.2832;
      var px = Math.cos(a) * r, py = Math.sin(a) * r * 0.75;
      if (i === 0) c.moveTo(px, py); else c.lineTo(px, py);
    }
    c.closePath();
    c.fill();
    c.restore();
  }

  function _kabuk_ciz(c, k, dolgu) {
    c.save();
    c.translate(k.x, k.y);
    c.scale(k.yon, 1);
    c.fillStyle = dolgu;
    c.beginPath();
    c.arc(0, 0, k.r, Math.PI, 0);        /* yelpaze */
    c.closePath();
    c.fill();
    c.strokeStyle = dolgu;
    c.lineWidth = 0.8;
    for (var i = 1; i < 4; i += 1) {
      c.beginPath();
      c.moveTo(0, 0);
      c.lineTo(Math.cos(Math.PI + i * (Math.PI / 4)) * k.r,
               Math.sin(Math.PI + i * (Math.PI / 4)) * k.r);
      c.stroke();
    }
    c.restore();
  }

  function _yengec_ciz(c, y, dolgu) {
    var b = y.boy;
    c.save();
    c.translate(y.x, y.y);
    c.fillStyle = dolgu;
    c.strokeStyle = dolgu;
    c.lineWidth = 1.6;
    /* bacaklar: yürürken oynuyorlar */
    for (var i = 0; i < 3; i += 1) {
      var ad = Math.sin(y.faz + i) * b * 0.22;
      for (var yon = -1; yon <= 1; yon += 2) {
        c.beginPath();
        c.moveTo(yon * b * 0.3, 0);
        c.lineTo(yon * (b * 0.8), b * 0.35 + ad * yon);
        c.stroke();
      }
    }
    /* kıskaçlar */
    for (var s2 = -1; s2 <= 1; s2 += 2) {
      c.beginPath();
      c.moveTo(s2 * b * 0.35, -b * 0.1);
      c.lineTo(s2 * b * 0.75, -b * 0.45);
      c.stroke();
      c.beginPath();
      c.arc(s2 * b * 0.8, -b * 0.5, b * 0.16, 0, 6.2832);
      c.fill();
    }
    /* gövde ve gözler */
    c.beginPath();
    c.ellipse(0, 0, b * 0.42, b * 0.3, 0, 0, 6.2832);
    c.fill();
    c.restore();
  }

  /** Yana yatmış batık ahşap gemi; güvertesinde açık hazine sandığı. */
  function _gemi_ciz(c, g, zaman, tahta, altin, kirmizi) {
    var b = g.boy;
    c.save();
    c.translate(g.x, g.y);
    c.rotate(-0.17);                       /* kuma saplanmış, yatık */
    c.fillStyle = tahta;
    /* gövde */
    c.beginPath();
    c.moveTo(-b * 0.5, -b * 0.1);
    c.quadraticCurveTo(-b * 0.42, b * 0.17, 0, b * 0.2);
    c.quadraticCurveTo(b * 0.42, b * 0.17, b * 0.5, -b * 0.12);
    c.lineTo(b * 0.42, -b * 0.12);
    c.quadraticCurveTo(b * 0.1, b * 0.06, -b * 0.42, -b * 0.1);
    c.closePath();
    c.fill();
    /* kaburgalar (kırık tahtalar) */
    c.strokeStyle = tahta;
    c.lineWidth = 2;
    for (var i = -3; i <= 3; i += 1) {
      c.beginPath();
      c.moveTo(i * b * 0.12, -b * 0.11);
      c.lineTo(i * b * 0.12, b * 0.14 - Math.abs(i) * b * 0.015);
      c.stroke();
    }
    /* kırık direk */
    c.lineWidth = 3.5;
    c.beginPath();
    c.moveTo(-b * 0.1, -b * 0.12);
    c.lineTo(-b * 0.26, -b * 0.56);
    c.stroke();
    /* HAZİNE SANDIĞI: geminin içinde, kapağı açık, altın parıldıyor */
    c.save();
    c.translate(b * 0.14, -b * 0.03);
    c.fillStyle = tahta;
    c.fillRect(-b * 0.1, -b * 0.08, b * 0.2, b * 0.11);
    c.save();
    c.translate(-b * 0.1, -b * 0.08);
    c.rotate(-0.9);                        /* açık kapak */
    c.fillRect(0, -b * 0.05, b * 0.2, b * 0.05);
    c.restore();
    c.fillStyle = altin;
    var parla = 0.55 + 0.45 * Math.sin(zaman * 1.6);
    c.globalAlpha = parla;
    c.beginPath();
    c.ellipse(0, -b * 0.085, b * 0.085, b * 0.03, 0, 0, 6.2832);
    c.fill();
    c.beginPath();
    c.arc(-b * 0.05, -b * 0.1, b * 0.016, 0, 6.2832);
    c.arc(b * 0.03, -b * 0.105, b * 0.014, 0, 6.2832);
    c.fill();
    c.globalAlpha = 1;
    c.restore();
    c.restore();
  }

  function _kopek_ciz(c, k, zaman, dolgu) {
    var b = k.boy;
    c.save();
    c.translate(k.x, k.y);
    c.scale(k.yon, 1);
    c.fillStyle = dolgu;
    /* gövde */
    c.beginPath();
    c.moveTo(-b * 0.55, 0);
    c.quadraticCurveTo(-b * 0.1, -b * 0.2, b * 0.55, 0);
    c.quadraticCurveTo(-b * 0.1, b * 0.17, -b * 0.55, 0);
    c.closePath();
    c.fill();
    /* sırt yüzgeci */
    c.beginPath();
    c.moveTo(-b * 0.02, -b * 0.13);
    c.lineTo(b * 0.08, -b * 0.4);
    c.lineTo(b * 0.2, -b * 0.11);
    c.closePath();
    c.fill();
    /* göğüs yüzgeci */
    c.beginPath();
    c.moveTo(b * 0.12, b * 0.1);
    c.lineTo(b * 0.02, b * 0.3);
    c.lineTo(b * 0.26, b * 0.11);
    c.closePath();
    c.fill();
    /* kuyruk: yüzerken sallanıyor */
    var sal = Math.sin(zaman * 4) * b * 0.1;
    c.beginPath();
    c.moveTo(-b * 0.5, 0);
    c.lineTo(-b * 0.78, -b * 0.22 + sal);
    c.lineTo(-b * 0.68, 0);
    c.lineTo(-b * 0.78, b * 0.2 + sal);
    c.closePath();
    c.fill();
    c.restore();
  }

  /** Eski tip denizaltı: kule, lombozlar, dönen pervane. */
  function _denizalti_ciz(c, z, zaman, metal, isik) {
    var b = z.boy;
    c.save();
    c.translate(z.x, z.y + Math.sin(zaman * 0.7) * 4);
    c.fillStyle = metal;
    c.beginPath();
    c.ellipse(0, 0, b * 0.5, b * 0.15, 0, 0, 6.2832);
    c.fill();
    /* kule */
    c.fillRect(-b * 0.1, -b * 0.3, b * 0.2, b * 0.18);
    c.fillRect(-b * 0.02, -b * 0.42, b * 0.03, b * 0.13);   /* periskop */
    /* kuyruk kanatları */
    c.beginPath();
    c.moveTo(-b * 0.46, 0);
    c.lineTo(-b * 0.58, -b * 0.16);
    c.lineTo(-b * 0.4, -b * 0.04);
    c.closePath();
    c.fill();
    /* pervane */
    c.strokeStyle = metal;
    c.lineWidth = 2;
    var a = zaman * 5;
    c.beginPath();
    c.moveTo(-b * 0.52, Math.sin(a) * b * 0.08);
    c.lineTo(-b * 0.52, -Math.sin(a) * b * 0.08);
    c.stroke();
    /* lombozlar */
    c.fillStyle = isik;
    for (var i = -2; i <= 2; i += 1) {
      c.beginPath();
      c.arc(i * b * 0.13, -b * 0.02, b * 0.022, 0, 6.2832);
      c.fill();
    }
    c.restore();
  }

  /* ---- YILBAŞI: kar kümesi, çam, ren geyikli kızak, hediye,
          zencefilli kurabiye (Arat'ın listesi, 25 Aralık) ------------ */
  SAHNE.yilbasi = {
    kur: function (d) {
      var n = sayi(d, 13000, 30, 150);
      d.kar = [];
      for (var i = 0; i < n; i += 1) {
        d.kar.push({
          x: rastgele(0, d.w), y: rastgele(0, d.h),
          r: rastgele(1.2, 3.6), hiz: rastgele(18, 46), faz: rastgele(0, 6.3),
        });
      }
      /* Çamlar en altta, bir şerit hâlinde. */
      d.cam = [];
      var cam_sayisi = Math.max(3, Math.round(d.w / (d.sade ? 220 : 150)));
      for (var j = 0; j < cam_sayisi; j += 1) {
        d.cam.push({ x: (j + 0.5) * (d.w / cam_sayisi) + rastgele(-25, 25),
                     h: rastgele(70, 150) });
      }
      /* KAR KÜMELERİ: sayfanın dibinde yumuşak tepecikler. Sahnenin
         zeminini bunlar kuruyor; hediyeler ve kurabiye bunların
         üstünde duruyor, havada asılı kalmıyorlar. */
      d.kume = [];
      var k = Math.max(3, Math.round(d.w / 260));
      for (var m = 0; m < k; m += 1) {
        d.kume.push({ x: (m + 0.5) * (d.w / k) + rastgele(-40, 40),
                      gen: rastgele(90, 190), yuk: rastgele(26, 54) });
      }
      /* HEDİYELER: kümelerin üstünde, kırmızı kurdeleli kutular. */
      d.hediye = [];
      var h = d.sade ? 2 : 4;
      for (var q = 0; q < h; q += 1) {
        var ku = d.kume[(q * 2 + 1) % d.kume.length];
        d.hediye.push({ x: ku.x + rastgele(-30, 30), boy: rastgele(18, 30),
                        yer: d.h - ku.yuk * 0.55, dusen: 0 });
      }
      /* ZENCEFİLLİ KURABİYE: kenarda duruyor ve imleç yaklaşınca el
         sallıyor. Sahnenin en "canlı" figürü bu. */
      d.kurabiye = { x: Math.min(110, d.w * 0.09), yer: d.h - 70,
                     boy: d.sade ? 34 : 46, sallama: 0 };
      /* REN GEYİKLİ KIZAK: bu sahnenin hatırlanacak anı. Sürekli
         değil; arada bir gökyüzünü geçiyor. */
      d.kizak = null;
      d.kizak_bekle = rastgele(4, 12);
    },
    ciz: function (d, s) {
      var c = cizgi;
      var i;
      var beyaz = renk("--yazi", 0.5);
      var kirmizi = renk("--uyari-kenar", 0.6);   /* Arat: kırmızı eksikti */
      var altin = renk("--mur", 0.6);
      var yesil = renk("--iyi-kenar", 0.55);
      d.zaman = (d.zaman || 0) + s;

      /* çam siluetleri (durağan) */
      c.fillStyle = yesil;
      for (var j = 0; j < d.cam.length; j += 1) {
        var p = d.cam[j];
        for (var kk = 0; kk < 3; kk += 1) {
          var yuk = p.h * (1 - kk * 0.26);
          var taban = d.h - p.h * 0.1 - kk * p.h * 0.26;
          c.beginPath();
          c.moveTo(p.x, taban - yuk);
          c.lineTo(p.x - yuk * 0.42, taban);
          c.lineTo(p.x + yuk * 0.42, taban);
          c.closePath();
          c.fill();
        }
      }

      /* kar kümeleri */
      c.fillStyle = beyaz;
      for (i = 0; i < d.kume.length; i += 1) {
        var ku = d.kume[i];
        c.beginPath();
        c.ellipse(ku.x, d.h + ku.yuk * 0.35, ku.gen / 2, ku.yuk, 0, 0, 6.2832);
        c.fill();
      }

      /* hediyeler */
      for (i = 0; i < d.hediye.length; i += 1) {
        var he = d.hediye[i];
        if (he.dusen > 0) {                 /* tıklayınca düşen hediye */
          he.dusen -= s * 1.6;
          if (he.dusen < 0) he.dusen = 0;
        }
        _hediye_ciz(c, he.x, he.yer - he.dusen * he.dusen * 420, he.boy,
                    kirmizi, altin);
      }

      /* zencefilli kurabiye: imleç yaklaşınca el sallar */
      var ks = d.kurabiye;
      var yakin = false;
      if (fare.var_mi) {
        var kdx = ks.x - fare.x, kdy = ks.yer - fare.y;
        yakin = (kdx * kdx + kdy * kdy) < 170 * 170;
      }
      ks.sallama += s * (yakin ? 9 : 1.2);
      _kurabiye_ciz(c, ks, yakin ? Math.sin(ks.sallama) * 0.8 : 0,
                    renk("--dikkat-kenar", 0.6), beyaz, kirmizi);

      /* ren geyikli kızak */
      if (!d.kizak) {
        d.kizak_bekle -= s;
        if (d.kizak_bekle <= 0) {
          d.kizak = { x: -260, y: rastgele(d.h * 0.1, d.h * 0.4),
                      hiz: rastgele(95, 150) };
        }
      } else {
        d.kizak.x += d.kizak.hiz * s;
        if (d.kizak.x > d.w + 280) {
          d.kizak = null;
          d.kizak_bekle = rastgele(10, 26);
        } else {
          _kizak_ciz(c, d.kizak, d.zaman, d.sade ? 0.75 : 1,
                     renk("--soluk", 0.55), kirmizi, altin);
        }
      }

      /* kar */
      for (var mm = 0; mm < d.kar.length; mm += 1) {
        var t = d.kar[mm];
        t.y += t.hiz * s;
        t.faz += s;
        if (t.y > d.h + 5) { t.y = -5; t.x = rastgele(0, d.w); }
        var tx = t.x + Math.sin(t.faz) * 12;
        if (fare.var_mi) {
          var dx = tx - fare.x, dy = t.y - fare.y;
          var uz = Math.sqrt(dx * dx + dy * dy);
          if (uz < 110 && uz > 0.5) t.x += (dx / uz) * (110 - uz) * s * 1.8;
        }
        c.beginPath();
        c.arc(tx, t.y, t.r, 0, 6.2832);
        c.fillStyle = beyaz;
        c.fill();
      }

      /* Tıklayınca: en yakın hediye yukarıdan yeniden düşer. */
      _dokunuslari_ciz(d, s, function (c2, nk, yas) {
        for (var q = 0; q < 5; q += 1) {
          var a = nk.faz + q * 1.3;
          c2.beginPath();
          c2.arc(nk.x + Math.cos(a) * yas * 80,
                 nk.y + Math.sin(a) * yas * 80 + yas * yas * 90, 2.6,
                 0, 6.2832);
          c2.fillStyle = renk("--yazi", Math.max(0, 0.6 - yas * 0.45));
          c2.fill();
        }
      });
    },
    /* Tıklama sahneye de haber veriliyor: hediyelerden biri zıplasın. */
    tiklandi: function (d) {
      if (!d.hediye || !d.hediye.length) return;
      d.hediye[Math.floor(Math.random() * d.hediye.length)].dusen = 1;
    },
  };

  /** Kurdeleli hediye kutusu. */
  function _hediye_ciz(c, x, y, boy, kurdele, kapak) {
    var g = boy, h = boy * 0.8;
    c.fillStyle = kurdele;
    c.fillRect(x - g / 2, y - h, g, h);              /* kutu */
    c.fillStyle = kapak;
    c.fillRect(x - g / 2, y - h - g * 0.12, g, g * 0.16);   /* kapak */
    c.fillRect(x - g * 0.08, y - h, g * 0.16, h);           /* dikey şerit */
    /* fiyonk */
    c.beginPath();
    c.ellipse(x - g * 0.17, y - h - g * 0.2, g * 0.16, g * 0.1, 0.5, 0, 6.2832);
    c.ellipse(x + g * 0.17, y - h - g * 0.2, g * 0.16, g * 0.1, -0.5, 0, 6.2832);
    c.fill();
  }

  /** Zencefilli kurabiye adam; `egim` el sallarken sıfırdan büyük. */
  function _kurabiye_ciz(c, k, egim, hamur, seker, dugme) {
    var b = k.boy;
    c.save();
    c.translate(k.x, k.yer);
    c.rotate(egim * 0.12);
    c.fillStyle = hamur;
    c.beginPath(); c.arc(0, -b * 0.78, b * 0.26, 0, 6.2832); c.fill();  /* baş */
    c.fillRect(-b * 0.22, -b * 0.55, b * 0.44, b * 0.55);               /* gövde */
    /* kollar: biri sallanıyor */
    c.save();
    c.translate(-b * 0.2, -b * 0.45);
    c.rotate(-0.5 - egim * 0.9);
    c.fillRect(-b * 0.32, -b * 0.08, b * 0.34, b * 0.16);
    c.restore();
    c.save();
    c.translate(b * 0.2, -b * 0.45);
    c.rotate(0.5);
    c.fillRect(0, -b * 0.08, b * 0.34, b * 0.16);
    c.restore();
    /* bacaklar */
    c.fillRect(-b * 0.2, 0, b * 0.16, b * 0.3);
    c.fillRect(b * 0.04, 0, b * 0.16, b * 0.3);
    /* şeker süsü ve düğmeler */
    c.fillStyle = seker;
    c.fillRect(-b * 0.22, -b * 0.4, b * 0.44, b * 0.05);
    c.fillStyle = dugme;
    c.beginPath(); c.arc(0, -b * 0.26, b * 0.05, 0, 6.2832); c.fill();
    c.beginPath(); c.arc(0, -b * 0.12, b * 0.05, 0, 6.2832); c.fill();
    c.restore();
  }

  /** İki ren geyiği + kızak + hediyeler. Kırmızı burun Arat'ın isteği. */
  function _kizak_ciz(c, z, zaman, olcek, govde, kirmizi, altin) {
    var b = 34 * olcek;
    c.save();
    c.translate(z.x, z.y);
    /* koşum ipi */
    c.strokeStyle = govde;
    c.lineWidth = 1.5;
    c.beginPath();
    c.moveTo(-b * 0.2, b * 0.1);
    c.lineTo(b * 2.6, b * 0.1);
    c.stroke();
    /* iki ren geyiği */
    for (var i = 0; i < 2; i += 1) {
      var gx = b * (1.5 + i * 1.5);
      var sicrama = Math.sin(zaman * 6 + i * 1.6) * b * 0.07;
      c.save();
      c.translate(gx, sicrama);
      c.fillStyle = govde;
      c.beginPath();                                   /* gövde */
      c.ellipse(0, 0, b * 0.52, b * 0.26, 0, 0, 6.2832);
      c.fill();
      c.beginPath();                                   /* boyun ve baş */
      c.ellipse(b * 0.52, -b * 0.26, b * 0.2, b * 0.14, -0.6, 0, 6.2832);
      c.fill();
      c.beginPath();
      c.ellipse(b * 0.72, -b * 0.42, b * 0.17, b * 0.1, -0.2, 0, 6.2832);
      c.fill();
      /* boynuzlar */
      c.strokeStyle = govde;
      c.lineWidth = 2 * olcek;
      c.beginPath();
      c.moveTo(b * 0.68, -b * 0.52); c.lineTo(b * 0.6, -b * 0.85);
      c.moveTo(b * 0.6, -b * 0.85); c.lineTo(b * 0.44, -b * 0.78);
      c.moveTo(b * 0.78, -b * 0.52); c.lineTo(b * 0.86, -b * 0.88);
      c.moveTo(b * 0.86, -b * 0.88); c.lineTo(b * 1.02, -b * 0.8);
      c.stroke();
      /* bacaklar */
      c.lineWidth = 2.2 * olcek;
      for (var j = 0; j < 4; j += 1) {
        var bx = b * (-0.32 + j * 0.24);
        var ad = Math.sin(zaman * 6 + j * 1.5 + i) * b * 0.16;
        c.beginPath();
        c.moveTo(bx, b * 0.2); c.lineTo(bx + ad, b * 0.6);
        c.stroke();
      }
      /* KIRMIZI BURUN (en öndeki geyikte parlıyor) */
      if (i === 1) {
        c.beginPath();
        c.arc(b * 0.88, -b * 0.42, b * 0.085, 0, 6.2832);
        c.fillStyle = kirmizi;
        c.fill();
      }
      c.restore();
    }
    /* kızak */
    c.fillStyle = kirmizi;
    c.beginPath();
    c.moveTo(-b * 0.9, b * 0.1);
    c.lineTo(-b * 0.9, -b * 0.45);
    c.lineTo(-b * 0.1, -b * 0.45);
    c.quadraticCurveTo(b * 0.25, -b * 0.45, b * 0.2, b * 0.1);
    c.closePath();
    c.fill();
    c.strokeStyle = kirmizi;                            /* kızak kayağı */
    c.lineWidth = 2.4 * olcek;
    c.beginPath();
    c.moveTo(-b * 1.0, b * 0.22);
    c.lineTo(b * 0.3, b * 0.22);
    c.quadraticCurveTo(b * 0.55, b * 0.22, b * 0.5, b * 0.02);
    c.stroke();
    /* kızaktaki hediyeler */
    c.fillStyle = altin;
    c.fillRect(-b * 0.78, -b * 0.72, b * 0.3, b * 0.28);
    c.fillRect(-b * 0.42, -b * 0.66, b * 0.24, b * 0.22);
    c.restore();
  }

  /* ---- MOLEKÜLLER: atom-bağ ağı; fare yaklaşınca bağ kurulur ---- */
  SAHNE.molekul = {
    kur: function (d) {
      var n = sayi(d, 26000, 12, 70);
      d.atom = [];
      for (var i = 0; i < n; i += 1) {
        d.atom.push({
          x: rastgele(0, d.w), y: rastgele(0, d.h),
          vx: rastgele(-12, 12), vy: rastgele(-12, 12),
          /* Atomlar artık GÖRÜNÜR boyutta. İlk turda 1.6-3.2 px'lik
             noktalardı ve Arat sahneyi "sade" buldu; çapı iki katına
             çıkardım. Sahnenin olayı yine imleç yaklaşınca kurulan
             bağ, ama atomun kendisi de bir figür artık. */
          r: rastgele(3, 6.5),
          /* Bazı atomlar İKİNCİ ELEMENT: farklı renk ve daha iri.
             Bir molekül şemasının "O" ve "N" atomları gibi. */
          tur: (i % 7 === 0) ? 1 : 0,
        });
      }
      /* BENZEN HALKASI: imlecin yakınında altıgen bir halka belirip
         kendini çiziyor. Kimya aracının arka planında kimyanın kendi
         şekli; sahnenin öne çıkan figürü bu. */
      d.halka = { x: d.w * 0.5, y: d.h * 0.5, dolgunluk: 0, aci: 0 };
    },
    ciz: function (d, s) {
      var c = cizgi;
      var i, a;
      for (i = 0; i < d.atom.length; i += 1) {
        a = d.atom[i];
        a.x += a.vx * s;
        a.y += a.vy * s;
        if (a.x < 0 || a.x > d.w) { a.vx = -a.vx; a.x = Math.min(Math.max(a.x, 0), d.w); }
        if (a.y < 0 || a.y > d.h) { a.vy = -a.vy; a.y = Math.min(Math.max(a.y, 0), d.h); }
      }
      /* BAĞLAR: iki atom yeterince yakınsa çizgi. Farenin yakınında
         eşik büyür, yani imleç gezdikçe o bölgede "bağ kurulur". */
      var temel = d.sade ? 90 : 120;
      c.lineWidth = 2;                    /* daha kalın bağ çizgisi */
      for (i = 0; i < d.atom.length; i += 1) {
        for (var j = i + 1; j < d.atom.length; j += 1) {
          var b = d.atom[j];
          a = d.atom[i];
          var dx = a.x - b.x, dy = a.y - b.y;
          var uz2 = dx * dx + dy * dy;
          var esik = temel;
          if (fare.var_mi) {
            var ox = (a.x + b.x) / 2 - fare.x, oy = (a.y + b.y) / 2 - fare.y;
            var fu = Math.sqrt(ox * ox + oy * oy);
            if (fu < 220) esik = temel + (220 - fu) * 0.45;
          }
          if (uz2 < esik * esik) {
            var uz = Math.sqrt(uz2);
            c.beginPath();
            c.moveTo(a.x, a.y);
            c.lineTo(b.x, b.y);
            c.strokeStyle = renk("--bag", 0.6 * (1 - uz / esik));
            c.stroke();
          }
        }
      }
      var atom_rengi = renk("--mur", 0.6);
      var ikinci_renk = renk("--bag", 0.6);
      for (i = 0; i < d.atom.length; i += 1) {
        a = d.atom[i];
        c.beginPath();
        c.arc(a.x, a.y, a.tur ? a.r * 1.5 : a.r, 0, 6.2832);
        c.fillStyle = a.tur ? ikinci_renk : atom_rengi;
        c.fill();
      }

      /* BENZEN HALKASI: fare bir yerde durunca halka oraya kayıyor ve
         dolgunluğu artıyor; fare gidince sönüyor. */
      var h = d.halka;
      if (fare.var_mi) {
        h.x += (fare.x - h.x) * Math.min(1, s * 1.6);
        h.y += (fare.y - h.y) * Math.min(1, s * 1.6);
        h.dolgunluk = Math.min(1, h.dolgunluk + s * 1.1);
      } else {
        h.dolgunluk = Math.max(0, h.dolgunluk - s * 1.4);
      }
      if (h.dolgunluk > 0.02) {
        h.aci += s * 0.3;
        var yari = 46 * (d.sade ? 0.7 : 1);
        var kose = [];
        for (i = 0; i < 6; i += 1) {
          var ac = h.aci + i * (6.2832 / 6);
          kose.push([h.x + Math.cos(ac) * yari, h.y + Math.sin(ac) * yari]);
        }
        var kac = Math.max(1, Math.round(h.dolgunluk * 6));
        c.strokeStyle = renk("--bag", 0.6 * h.dolgunluk);
        c.lineWidth = 2.5;
        for (i = 0; i < kac; i += 1) {
          var k1 = kose[i], k2 = kose[(i + 1) % 6];
          c.beginPath();
          c.moveTo(k1[0], k1[1]);
          c.lineTo(k2[0], k2[1]);
          c.stroke();
          /* çift bağ: altıgenin bir atlamalı kenarları içeriden
             ikinci bir çizgi alıyor (benzenin gösterimi) */
          if (i % 2 === 0) {
            c.beginPath();
            c.moveTo(k1[0] + (h.x - k1[0]) * 0.18, k1[1] + (h.y - k1[1]) * 0.18);
            c.lineTo(k2[0] + (h.x - k2[0]) * 0.18, k2[1] + (h.y - k2[1]) * 0.18);
            c.stroke();
          }
        }
        c.fillStyle = renk("--mur", 0.6 * h.dolgunluk);
        for (i = 0; i < kac; i += 1) {
          c.beginPath();
          c.arc(kose[i][0], kose[i][1], 4.5, 0, 6.2832);
          c.fill();
        }
      }
      /* tıklayınca genişleyen bir halka (bir "uyarılma") */
      _dokunuslari_ciz(d, s, function (c2, n, yas) {
        c2.beginPath();
        c2.arc(n.x, n.y, 10 + yas * 120, 0, 6.2832);
        c2.strokeStyle = renk("--mur", Math.max(0, 0.5 - yas * 0.4));
        c2.lineWidth = 2;
        c2.stroke();
      });
    },
  };

  /* ---- GECE GÖKYÜZÜ: yıldız, hilal, takımyıldız, kayan yıldız ve
          TIKLAYINCA GELEN GECE EJDERHASI ---------------------------- */
  SAHNE.gece = {
    kur: function (d) {
      var n = sayi(d, 9000, 50, 220);
      d.yildiz = [];
      for (var i = 0; i < n; i += 1) {
        d.yildiz.push({
          x: rastgele(0, d.w), y: rastgele(0, d.h),
          r: rastgele(0.7, 2.2), faz: rastgele(0, 6.3),
          hiz: rastgele(0.6, 2.2),
        });
      }
      d.ay = { x: d.w - Math.min(150, d.w * 0.17),
               y: Math.min(140, d.h * 0.19),
               r: d.sade ? 30 : 46 };
      d.kayan = null;
      d.sonraki = rastgele(10, 24);
      d.ejder = null;        /* yalnızca tıklayınca gelir */
    },

    ciz: function (d, s) {
      var c = cizgi;
      d.zaman = (d.zaman || 0) + s;
      var yildiz_rengi = renk("--yazi", 1);
      var i;

      /* YILDIZLAR; imleç yaklaşınca parlarlar */
      for (i = 0; i < d.yildiz.length; i += 1) {
        var y = d.yildiz[i];
        var parla = 0.4 + 0.3 * Math.sin(d.zaman * y.hiz + y.faz);
        var yakin = false;
        if (fare.var_mi) {
          var dx = y.x - fare.x, dy = y.y - fare.y;
          yakin = (dx * dx + dy * dy) < 120 * 120;
          if (yakin) parla += 0.4;
        }
        c.beginPath();
        c.arc(y.x, y.y, y.r * (yakin ? 1.6 : 1), 0, 6.2832);
        c.fillStyle = yildiz_rengi;
        c.globalAlpha = Math.min(1, Math.max(0, parla));
        c.fill();
        c.globalAlpha = 1;
      }

      /* TAKIMYILDIZ: imlecin çevresindeki yıldızlar birbirine bağlanır.
         "Gökyüzüne çizgi çiziyorsun" etkisi; fare durunca kayboluyor. */
      if (fare.var_mi) {
        var yakinlar = [];
        for (i = 0; i < d.yildiz.length && yakinlar.length < 7; i += 1) {
          var z = d.yildiz[i];
          var ddx = z.x - fare.x, ddy = z.y - fare.y;
          if (ddx * ddx + ddy * ddy < 160 * 160) yakinlar.push(z);
        }
        c.strokeStyle = renk("--bag", 0.5);
        c.lineWidth = 1;
        for (i = 1; i < yakinlar.length; i += 1) {
          c.beginPath();
          c.moveTo(yakinlar[i - 1].x, yakinlar[i - 1].y);
          c.lineTo(yakinlar[i].x, yakinlar[i].y);
          c.stroke();
        }
      }

      /* AY: dolu daire çizilip içinden kaydırılmış bir daire SİLİNİYOR
         (hilal). Tuvalin zemini saydam olduğu için silmek yetiyor. */
      var ay = d.ay;
      c.beginPath();
      c.arc(ay.x, ay.y, ay.r, 0, 6.2832);
      c.fillStyle = renk("--mur", 0.6);
      c.fill();
      c.save();
      c.globalCompositeOperation = "destination-out";
      c.beginPath();
      c.arc(ay.x - ay.r * 0.42, ay.y - ay.r * 0.18, ay.r * 0.92, 0, 6.2832);
      c.fillStyle = "rgba(0,0,0,1)";
      c.fill();
      c.restore();

      /* KAYAN YILDIZ */
      d.sonraki -= s;
      if (!d.kayan && d.sonraki <= 0) {
        _kayan_baslat(d, rastgele(0, d.w * 0.7), rastgele(0, d.h * 0.45));
      }
      if (d.kayan) {
        var k = d.kayan;
        k.t += s;
        var kx = k.x + k.vx * k.t, ky = k.y + k.vy * k.t;
        c.beginPath();
        c.moveTo(kx, ky);
        c.lineTo(kx - k.vx * 0.12, ky - k.vy * 0.12);
        c.strokeStyle = renk("--yazi", Math.max(0, 0.8 - k.t * 0.55));
        c.lineWidth = 2;
        c.stroke();
        if (k.t > 1.4) { d.kayan = null; d.sonraki = rastgele(12, 30); }
      }

      /* GECE EJDERHASI */
      if (d.ejder) _ejder_isle(d, s, c);
    },

    /* Tıklanan yere ejderha gelsin. */
    tiklandi: function (d, x, y) {
      /* Zaten uçuyorsa yeni hedefi o alsın: üst üste tıklayınca
         ejderha çoğalmıyor, sırayla ateş ediyor. */
      var soldan = x > d.w / 2;
      d.ejder = {
        asama: "gelis", t: 0,
        x: soldan ? -160 : d.w + 160, y: Math.max(40, y - 190),
        yon: soldan ? 1 : -1,
        hedef_x: x, hedef_y: y,
        durak_x: x - (soldan ? 190 : -190), durak_y: Math.max(40, y - 150),
        top: null, patlama: 0,
      };
    },
  };

  /** Ejderhanın bütün uçuşu: geliş, ateş, gidiş. */
  function _ejder_isle(d, s, c) {
    var e = d.ejder;
    e.t += s;
    var govde = renk("--yazi", 0.55);        /* gece siluetı */
    var plazma = renk("--bag", 0.6);

    if (e.asama === "gelis") {
      /* Hızlı süzülüş: duraklama noktasına 0.55 saniyede varıyor. */
      var o = Math.min(1, e.t / 0.42);
      e.x = e.x + (e.durak_x - e.x) * Math.min(1, s * 9.5);
      e.y = e.y + (e.durak_y - e.y) * Math.min(1, s * 9.5);
      /* dalış izi: arkasında sönen bir parıltı bırakıyor */
      c.strokeStyle = renk("--bag", 0.35);
      c.lineWidth = 2;
      c.beginPath();
      c.moveTo(e.x - e.yon * 70, e.y + 4);
      c.lineTo(e.x - e.yon * 18, e.y + 2);
      c.stroke();
      if (o >= 1 || Math.abs(e.x - e.durak_x) < 14) {
        e.asama = "ates";
        e.t = 0;
        e.top = { x: e.x + e.yon * 38, y: e.y + 6, t: 0 };
      }
    } else if (e.asama === "ates") {
      var t = e.top;
      t.t += s;
      var o2 = Math.min(1, t.t / 0.22);
      var px = e.x + e.yon * 38 + (e.hedef_x - (e.x + e.yon * 38)) * o2;
      var py = e.y + 6 + (e.hedef_y - (e.y + 6)) * o2;
      /* plazma topu: parlak çekirdek + iz */
      c.strokeStyle = plazma;
      c.lineWidth = 5;
      c.beginPath();
      c.moveTo(px - (e.hedef_x - e.x) * 0.16, py - (e.hedef_y - e.y) * 0.16);
      c.lineTo(px, py);
      c.stroke();
      c.beginPath();
      c.arc(px, py, 10, 0, 6.2832);
      c.fillStyle = plazma;
      c.fill();
      c.beginPath();                       /* çekirdeğin dış halkası */
      c.arc(px, py, 16, 0, 6.2832);
      c.strokeStyle = renk("--mur", 0.5);
      c.lineWidth = 2;
      c.stroke();
      if (o2 >= 1) { e.asama = "gidis"; e.t = 0; e.patlama = 0.001; }
    } else {
      /* gidiş: ekrandan çıkana kadar uçuyor */
      e.x += e.yon * 420 * s;
      e.y -= 60 * s;
      if (e.x < -220 || e.x > d.w + 220) { d.ejder = null; return; }
    }

    /* PATLAMA: hedefte genişleyen halka ve kıvılcımlar */
    if (e.patlama > 0) {
      e.patlama += s;
      var yas = e.patlama;
      if (yas > 0.7) {
        e.patlama = 0;
      } else {
        c.strokeStyle = renk("--bag", Math.max(0, 0.6 - yas * 0.85));
        c.lineWidth = 4;
        c.beginPath();
        c.arc(e.hedef_x, e.hedef_y, 10 + yas * 210, 0, 6.2832);
        c.stroke();
        c.strokeStyle = renk("--mur", Math.max(0, 0.5 - yas * 0.8));
        c.lineWidth = 2;
        c.beginPath();                     /* ikinci, geriden gelen halka */
        c.arc(e.hedef_x, e.hedef_y, Math.max(0, yas - 0.12) * 150, 0, 6.2832);
        c.stroke();
        c.fillStyle = renk("--mur", Math.max(0, 0.6 - yas * 0.9));
        for (var i = 0; i < 14; i += 1) {
          var a = i * 0.45 + yas;
          var uz = yas * (150 + (i % 3) * 70);
          c.beginPath();
          c.arc(e.hedef_x + Math.cos(a) * uz,
                e.hedef_y + Math.sin(a) * uz, 3.2, 0, 6.2832);
          c.fill();
        }
      }
    }

    _ejder_ciz(c, e, d.zaman, govde);
  }

  /** KENDİ gece ejderhamız: hiçbir filmdeki karakterin kopyası değil,
      bu sahne için çizilmiş bir siluet. Kanatlar çırpıyor, kuyruk
      arkada süzülüyor. */
  function _ejder_ciz(c, e, zaman, dolgu) {
    var b = 48;
    var cirp = Math.sin(zaman * 11);
    c.save();
    c.translate(e.x, e.y);
    c.scale(e.yon, 1);
    c.fillStyle = dolgu;
    /* kuyruk */
    c.beginPath();
    c.moveTo(-b * 0.3, 0);
    c.quadraticCurveTo(-b * 1.6, cirp * b * 0.12, -b * 2.2, cirp * b * 0.3);
    c.lineTo(-b * 2.0, cirp * b * 0.3 + b * 0.1);
    c.quadraticCurveTo(-b * 1.5, b * 0.16, -b * 0.3, b * 0.2);
    c.closePath();
    c.fill();
    /* KUYRUK UCU: iki yelpaze. İçteki koyu, dıştaki KIRMIZI bir zar
       (Arat kırmızı istedi). İkisi de bütün ve simetrik; bu bizim
       ejderhamızın kendi kuyruğu, bir filmdeki ejderhanın eksik
       kuyruğunun ya da takma parçasının taklidi değil. */
    c.beginPath();
    c.moveTo(-b * 2.1, cirp * b * 0.3);
    c.lineTo(-b * 2.7, cirp * b * 0.3 - b * 0.3);
    c.lineTo(-b * 2.5, cirp * b * 0.3 + b * 0.28);
    c.closePath();
    c.fill();
    c.save();
    c.fillStyle = renk("--uyari-kenar", 0.6);
    c.beginPath();
    c.moveTo(-b * 2.3, cirp * b * 0.3 - b * 0.02);
    c.quadraticCurveTo(-b * 3.0, cirp * b * 0.3 - b * 0.5,
                       -b * 3.15, cirp * b * 0.3 - b * 0.06);
    c.quadraticCurveTo(-b * 3.0, cirp * b * 0.3 + b * 0.42,
                       -b * 2.3, cirp * b * 0.3 + b * 0.06);
    c.closePath();
    c.fill();
    /* zarın kaburgaları */
    c.strokeStyle = renk("--uyari-kenar", 0.6);
    c.lineWidth = 1.4;
    for (var z = -1; z <= 1; z += 1) {
      c.beginPath();
      c.moveTo(-b * 2.32, cirp * b * 0.3);
      c.lineTo(-b * 3.0, cirp * b * 0.3 + z * b * 0.26);
      c.stroke();
    }
    c.restore();
    /* gövde */
    c.beginPath();
    c.ellipse(0, b * 0.05, b * 0.62, b * 0.3, 0, 0, 6.2832);
    c.fill();
    /* boyun ve baş */
    c.beginPath();
    c.moveTo(b * 0.4, -b * 0.1);
    c.quadraticCurveTo(b * 0.95, -b * 0.3, b * 1.15, -b * 0.12);
    c.quadraticCurveTo(b * 0.9, b * 0.12, b * 0.4, b * 0.2);
    c.closePath();
    c.fill();
    /* kulak/boynuzlar */
    c.beginPath();
    c.moveTo(b * 0.95, -b * 0.26);
    c.lineTo(b * 0.84, -b * 0.62);
    c.lineTo(b * 1.04, -b * 0.3);
    c.closePath();
    c.fill();
    /* KANATLAR: üstte ve altta, çırpıyorlar */
    for (var k = -1; k <= 1; k += 2) {
      c.save();
      c.rotate(k * (0.5 + cirp * 0.45));
      c.beginPath();
      c.moveTo(0, 0);
      c.quadraticCurveTo(-b * 0.5, -b * 1.5, -b * 1.5, -b * 1.75);
      c.quadraticCurveTo(-b * 0.9, -b * 0.95, -b * 0.75, -b * 0.3);
      c.closePath();
      c.fill();
      c.restore();
    }
    c.restore();
  }

  function _kayan_baslat(d, x, y) {
    d.kayan = { x: x, y: y, vx: rastgele(320, 520), vy: rastgele(120, 240),
                t: 0 };
  }

  /* ---------------- tıklama sürprizleri (ortak) ---------------- */

  function _dokunuslari_ciz(d, s, cizici) {
    for (var i = dokunuslar.length - 1; i >= 0; i -= 1) {
      var n = dokunuslar[i];
      n.yas += s;
      if (n.yas > 1.3) { dokunuslar.splice(i, 1); continue; }
      cizici(cizgi, n, n.yas);
    }
  }

  /* ---------------- tuval ve döngü ---------------- */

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
    tuval = null;
    cizgi = null;
    durum = null;
  }

  function boyutla() {
    if (!tuval) return;
    var o = Math.min(window.devicePixelRatio || 1, 2);
    var w = window.innerWidth, h = window.innerHeight;
    tuval.width = Math.round(w * o);
    tuval.height = Math.round(h * o);
    cizgi.setTransform(o, 0, 0, o, 0, 0);
    durum = { w: w, h: h, sade: sade_kip() };
    if (SAHNE[sahne]) SAHNE[sahne].kur(durum);
  }

  function kare(zaman) {
    istek = 0;
    if (!tuval || !SAHNE[sahne]) return;
    /* Saniyede en çok 30 kare: göz farkı görmez, pil görür. */
    if (zaman - son_kare < 33) { istek = requestAnimationFrame(kare); return; }
    var s = Math.min((zaman - son_kare) / 1000, 0.05);
    son_kare = zaman;
    cizgi.clearRect(0, 0, durum.w, durum.h);
    SAHNE[sahne].ciz(durum, s);
    istek = requestAnimationFrame(kare);
  }

  function tek_kare() {
    /* "Hareketi azalt" açıkken: sahne durağan. Bir kare çizilir, biter. */
    if (!tuval || !SAHNE[sahne]) return;
    cizgi.clearRect(0, 0, durum.w, durum.h);
    SAHNE[sahne].ciz(durum, 0);
  }

  function basla() {
    if (istek || !tuval) return;
    if (azaltilmis()) { tek_kare(); return; }
    son_kare = performance.now ? performance.now() : Date.now();
    istek = requestAnimationFrame(kare);
  }

  function dur() {
    if (istek) { cancelAnimationFrame(istek); istek = 0; }
  }

  /* ---------------- sahneyi temaya göre aç/kapat ---------------- */

  function yenile() {
    var ad = tema();
    if (!sahnesi_var(ad)) {
      dur();
      tuvali_kaldir();
      sahne = "";
      document.documentElement.removeAttribute("data-sahne");
      return;
    }
    if (!document.body) return;      /* betik erken geldiyse: DOM beklenir */
    sahne = ad;
    /* Yalnizca DEGISINCE yaz. Asagidaki izleyici `data-tema`ya bakiyor,
       yani bu satir onu normalde tetiklemez; ama her yazma bir DOM
       degisikligidir ve suzgeci olmayan bir izleyici (baska bir betik,
       bir tarayici eklentisi) bunu "tema degisti" sanip `yenile`yi
       yeniden cagirabilir -- sonu olmayan bir dongu. Kosul o dongunun
       kapisini kapatiyor. Bu, `tests/sahne_deneme.mjs` ilk kez
       kosturuldugunda ortaya cikti: sahte DOM'un izleyicisinde suzgec
       yoktu ve betik kendi kendini sonsuz cagirdi. */
    if (document.documentElement.getAttribute("data-sahne") !== ad) {
      document.documentElement.setAttribute("data-sahne", ad);
    }
    tuvali_kur();
    boyutla();
    dur();
    basla();
  }

  /* ---------------- olaylar ---------------- */

  var olcu_bekle = 0;
  window.addEventListener("resize", function () {
    if (olcu_bekle) clearTimeout(olcu_bekle);
    olcu_bekle = setTimeout(function () {
      olcu_bekle = 0;
      boyutla();
      if (azaltilmis()) tek_kare();
    }, 150);
  });

  document.addEventListener("visibilitychange", function () {
    /* Sekme gizliyken hiç kare çizilmez. "Kendi Colab'ında tara"
       sayfası saatlerce açık kalıyor; arkada dönen bir döngü orada
       pil ve işlemci yakardı. */
    if (document.hidden) dur();
    else if (sahne) basla();
  });

  window.addEventListener("mousemove", function (o) {
    fare.x = o.clientX; fare.y = o.clientY; fare.var_mi = true;
  }, { passive: true });

  window.addEventListener("mouseout", function () { fare.var_mi = false; });

  window.addEventListener("click", function (o) {
    if (!sahne || azaltilmis()) return;
    dokunuslar.push({ x: o.clientX, y: o.clientY, yas: 0,
                      faz: rastgele(0, 6.3) });
    if (dokunuslar.length > 6) dokunuslar.shift();
    /* Sahnenin kendi tıklama karşılığı varsa o da çalışsın: gecede
       ejderha gelir, denizde kaplumbağalar döner, yılbaşında hediye
       zıplar. Kancası olmayan sahnede hiçbir şey olmaz. */
    if (durum && SAHNE[sahne] && SAHNE[sahne].tiklandi) {
      SAHNE[sahne].tiklandi(durum, o.clientX, o.clientY);
    }
  }, { passive: true });

  /* Tema değişince sahne de değişsin. `tema.js`e dokunmadan: <html>
     üstündeki `data-tema` izleniyor. Böylece sahne, temanın eski bir
     kopyasıyla da (olay yaymayan `tema.js`) çalışır. */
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

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", yenile);
  } else {
    yenile();
  }

  window.OnkoSahne = { SAHNELI: SAHNELI, yenile: yenile, dur: dur,
                       basla: basla };
})();
