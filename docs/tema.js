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
 *
 * SAHNE (A74): dört temanın (Deniz, Yılbaşı, Moleküller, Gece gökyüzü)
 * figürlü bir katmanı var; onu `docs/sahneler.js` çiziyor. BU DOSYA
 * SAHNEYİ BİLMİYOR: sahne betiği <html> üstündeki `data-tema`yı kendi
 * izliyor. Böylece sahne dosyası olmayan eski bir sayfa kopyasında
 * tema seçici yine de eksiksiz çalışır.
 */
(function () {
  "use strict";
  var ANAHTAR = "onko-tema";
  var TEMALAR = [
    { ad: "", etiket: "Cihazımın ayarı", en: "My device's setting" },
    { ad: "acik", etiket: "Açık", en: "Light" },
    { ad: "koyu", etiket: "Koyu", en: "Dark" },
    { ad: "deniz", etiket: "Deniz", en: "Sea" },
    { ad: "yilbasi", etiket: "Yılbaşı", en: "New Year" },
    { ad: "molekul", etiket: "Moleküller", en: "Molecules" },
    { ad: "gece", etiket: "Gece gökyüzü", en: "Night sky" },
    { ad: "karsitlik", etiket: "Yüksek karşıtlık", en: "High contrast" },
  ];
  // A72: tema adları da seçilen dilde. Sözlükte (`dil-en.js`) DEĞİL,
  // burada: adların kendisi zaten bu dosyada ve `tests/test_tema.py`
  // listeyi `temalar.css` ile eşleştiriyor; ikinci bir yere taşımak
  // o eşleşmeyi bozardı (A48: tek kaynak).
  var YAZI = {
    tr: { etiket: "Tema:",
          ipucu: "Seçimin yalnızca bu tarayıcıda saklanır; "
                 + "sunucuya gitmez." },
    en: { etiket: "Theme:",
          ipucu: "Your choice is stored only in this browser; "
                 + "it is not sent to the server." },
  };

  function dil() {
    // `dil.js` yoksa (eski bir sayfa kopyası) Türkçe kalıyor: tema
    // seçici dil yüzünden kaybolmamalı.
    try {
      return (window.OnkoDil && window.OnkoDil.secili() === "en")
        ? "en" : "tr";
    } catch (e) { return "tr"; }
  }

  function temanin_adi(t) {
    return dil() === "en" && t.en ? t.en : t.etiket;
  }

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
    etiket.id = "tema-etiketi";
    var sec = document.createElement("select");
    sec.id = "tema-sec";
    for (var i = 0; i < TEMALAR.length; i += 1) {
      var o = document.createElement("option");
      o.value = TEMALAR[i].ad;
      o.textContent = temanin_adi(TEMALAR[i]);
      sec.appendChild(o);
    }
    sec.value = oku();
    sec.addEventListener("change", function () {
      uygula(sec.value);
      sakla(sec.value);
    });
    yer.appendChild(etiket);
    yer.appendChild(sec);
    // SAYFAYA EKLENDIKTEN SONRA: `yazilari_yenile` ogeleri `id` ile
    // buluyor, yani once eklenmeleri gerekiyor. Once cagriliyordu ve
    // etiket BOS kaliyordu.
    yazilari_yenile();
  }

  /** Seçicinin yazılarını seçili dile göre yaz (dil değişince de). */
  function yazilari_yenile() {
    var e = document.getElementById("tema-etiketi");
    var s = document.getElementById("tema-sec");
    var y = YAZI[dil()] || YAZI.tr;
    if (e) e.textContent = y.etiket;
    if (s) {
      s.title = y.ipucu;
      for (var i = 0; i < s.options.length && i < TEMALAR.length; i += 1) {
        s.options[i].textContent = temanin_adi(TEMALAR[i]);
      }
    }
  }

  // Dil değişince tema adları da değişsin. `dil.js` bu olayı yayıyor.
  document.addEventListener("onko-dil", yazilari_yenile);

  // Temayı HEMEN uygula (seçici sonra kurulsun): sayfa önce açık kipte
  // boyanıp sonra koyuya atlamasın.
  uygula(oku());
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", seciciyi_kur);
  } else {
    seciciyi_kur();
  }
  window.OnkoTema = { TEMALAR: TEMALAR, uygula: uygula, oku: oku,
                     yazilari_yenile: yazilari_yenile };
})();
