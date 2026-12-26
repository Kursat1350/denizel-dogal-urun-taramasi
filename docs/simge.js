/* OnkoSilico -- BASLIK ISARETI (A73).
 *
 * NEDEN BETIK, neden sayfaya elle yazilmis bir <svg> degil:
 * isaret DORT ayri sayfa kaynaginda gorunuyor (docs/hesapla.html,
 * src/kapak.py, src/07_yayinla.py ve onun urettigi sonuc sayfalari).
 * Dordune de elle kopyalansaydi, isaret degisince dordunu birden
 * duzeltmek gerekirdi ve biri unutulurdu (A48: tek kaynak).
 *
 * NEDEN BASLIGIN ICINE DEGIL, ONUNE konuyor: `dil.js` ceviri yaparken
 * basligin metnini bastan yaziyor. Isaret basligin ICINDE olsaydi, dil
 * degistiginde SILINIRDI. Onune konunca ceviri ona hic dokunmuyor.
 *
 * RENK: `--mur` -- yani sayfanin baslik rengi. Sabit renk yazilsaydi
 * isaret alti temanin besinde yanlis renkte durur, Yuksek Karsitlik
 * temasinda okunmazdi. Sekme simgesi (`simge.svg`) ayri bir dosya:
 * tarayici onu tek basina yukluyor, sayfanin degiskenlerini goremiyor.
 *
 * Sayfaya HAM HTML YAZILMIYOR (bu projede o yol yasak): ogeler tek tek
 * `createElementNS` ile kuruluyor.
 */
(function () {
  "use strict";

  var SVG = "http://www.w3.org/2000/svg";

  /* Isaretin cizimi: deniz kabugu spirali + ortasinda altigen cekirdek.
     Arat'in sectigi taslak (25 Aralik 2026). */
  var CIZGILER = [
    "M29 16 A13 13 0 0 1 16 29 A12 12 0 0 1 4 17 A10 10 0 0 1 14 7 " +
      "A8 8 0 0 1 22 15",
    "M16 11.5 L19.9 13.75 L19.9 18.25 L16 20.5 L12.1 18.25 L12.1 13.75 Z"
  ];

  function isaret(boy) {
    var s = document.createElementNS(SVG, "svg");
    s.setAttribute("viewBox", "0 0 32 32");
    s.setAttribute("width", String(boy));
    s.setAttribute("height", String(boy));
    // SUS: basligin kendisi zaten "OnkoSilico" diyor. Isaret ekran
    // okuyucuya AYRICA okunsaydi ad iki kez soylenirdi.
    s.setAttribute("aria-hidden", "true");
    s.setAttribute("focusable", "false");
    s.style.color = "var(--mur)";
    s.style.display = "block";
    s.style.marginBottom = "6px";

    var g = document.createElementNS(SVG, "g");
    g.setAttribute("fill", "none");
    g.setAttribute("stroke", "currentColor");
    g.setAttribute("stroke-width", "3.2");
    g.setAttribute("stroke-linejoin", "round");
    g.setAttribute("stroke-linecap", "round");
    for (var i = 0; i < CIZGILER.length; i += 1) {
      var y = document.createElementNS(SVG, "path");
      y.setAttribute("d", CIZGILER[i]);
      g.appendChild(y);
    }
    s.appendChild(g);
    return s;
  }

  function kur() {
    var h = document.querySelector("h1");
    if (!h || !h.parentNode) return;
    // Iki kez calismasin: sayfa betigi iki kez yuklenirse iki isaret
    // cikardi.
    if (document.getElementById("onko-isaret")) return;
    var yer = document.createElement("div");
    yer.id = "onko-isaret";
    yer.appendChild(isaret(44));
    h.parentNode.insertBefore(yer, h);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", kur);
  } else {
    kur();
  }

  window.OnkoSimge = { kur: kur, isaret: isaret };
})();
