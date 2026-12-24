/* OnkoSilico — tema seçici (A62).
 *
 * KLASİK BETİK, modül DEĞİL. Sebep: yayındaki sayfalar çift tıklanarak
 * da açılabiliyor ("sunucu gerekmez") ve `file://` ile açılan bir
 * sayfada modül ithali tarayıcı tarafından engellenir — tema seçici
 * sessizce yok olurdu. Klasik betik oradan da çalışır.
 *
 * Renklerin kendisi burada DEĞİL, `temalar.css` içinde. Burada yalnızca
 * listenin okunur adları var; `tests/test_tema.py` iki dosyanın
 * ayrılmasını engelliyor.
 *
 * SAKLAMA: yalnızca seçilen temanın adı, tarayıcının kendi belleğinde
 * (`localStorage`). Sunucuya gitmez; gizlilik bölümünde yazıyor.
 */
(function () {
  "use strict";
  var ANAHTAR = "onko-tema";
  var TEMALAR = [
    { ad: "", etiket: "Cihazımın ayarı" },
    { ad: "acik", etiket: "Açık" },
    { ad: "koyu", etiket: "Koyu" },
    { ad: "deniz", etiket: "Deniz" },
    { ad: "yilbasi", etiket: "Yılbaşı" },
    { ad: "karsitlik", etiket: "Yüksek karşıtlık" },
  ];

  function gecerli(ad) {
    for (var i = 0; i < TEMALAR.length; i += 1) {
      if (TEMALAR[i].ad === ad) return true;
    }
    return false;
  }

  function oku() {
    try {
      var a = window.localStorage.getItem(ANAHTAR);
      return gecerli(a) ? a : "";
    } catch (e) {
      // Tarayıcı saklamayı kapatmış olabilir (gizli pencere, katı ayar).
      // Bu bir hata değil: tema o zaman cihazın ayarından gelir.
      return "";
    }
  }

  function uygula(ad) {
    var k = document.documentElement;
    if (ad) k.setAttribute("data-tema", ad);
    else k.removeAttribute("data-tema");
  }

  function sakla(ad) {
    try {
      if (ad) window.localStorage.setItem(ANAHTAR, ad);
      else window.localStorage.removeItem(ANAHTAR);
    } catch (e) { /* saklanamıyorsa seçim yalnızca bu sayfada geçerli */ }
  }

  function seciciyi_kur() {
    var yer = document.getElementById("tema-yeri");
    if (!yer || yer.querySelector("select")) return;
    var etiket = document.createElement("label");
    etiket.setAttribute("for", "tema-sec");
    etiket.textContent = "Tema:";
    var sec = document.createElement("select");
    sec.id = "tema-sec";
    sec.title = "Seçimin yalnızca bu tarayıcıda saklanır; sunucuya gitmez.";
    for (var i = 0; i < TEMALAR.length; i += 1) {
      var o = document.createElement("option");
      o.value = TEMALAR[i].ad;
      o.textContent = TEMALAR[i].etiket;
      sec.appendChild(o);
    }
    sec.value = oku();
    sec.addEventListener("change", function () {
      uygula(sec.value);
      sakla(sec.value);
    });
    yer.appendChild(etiket);
    yer.appendChild(sec);
  }

  // Temayı HEMEN uygula (seçici sonra kurulsun): sayfa önce açık kipte
  // boyanıp sonra koyuya atlamasın.
  uygula(oku());
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", seciciyi_kur);
  } else {
    seciciyi_kur();
  }
  window.OnkoTema = { TEMALAR: TEMALAR, uygula: uygula, oku: oku };
})();
