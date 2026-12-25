/* OnkoSilico — sekmeler (A62). ÜÇ SAYFADA DA AYNI KOD.
 *
 * NEDEN TEK DOSYA: sekmeler hem `hesapla.html`de (kendi koşumun ekranı),
 * hem `docs/<hedef>/sonuc.html`de, hem de tek sayfada (`docs/index.html`,
 * beş hedef yan yana) var. Üçüne ayrı yazsaydık biri düzeltilince
 * ötekiler sessizce eski kalırdı (A48).
 *
 * KLASİK BETİK, modül DEĞİL: yayındaki sayfalar çift tıklanarak da
 * açılıyor ve `file://` ile açılan sayfada modül ithali engellenir.
 *
 * BETİK ÇALIŞMAZSA HİÇBİR ŞEY KAYBOLMAZ. Bölümler HTML'de görünür
 * başlıyor; gizlemeyi bu betik yapıyor. Betik inmezse (eski önbellek,
 * kapalı betik) sayfa eski hâline, tek uzun akışa döner — bu kalıp
 * A61/1'de sekmeler ilk konduğunda yayında yaşanan bir kusurdan sonra
 * benimsendi.
 *
 * MARKUP:
 *   <div class="sekme-grubu" data-sekme-ad="sonuc">
 *     <section class="sekme-bolum" data-sekme="Özet">...</section>
 *     <section class="sekme-bolum" data-sekme="Adaylar" data-rozet="1">...</section>
 *   </div>
 * Grup içinde ikinci bir grup olabilir (Yapılar → 2B | 3B).
 */
(function () {
  "use strict";
  var gruplar = {};   // ad -> {serit, bolumler, tuslar}

  function tus_sec(g, i, kaydir) {
    for (var j = 0; j < g.bolumler.length; j += 1) {
      var secili = j === i;
      g.tuslar[j].setAttribute("aria-selected", secili ? "true" : "false");
      g.tuslar[j].tabIndex = secili ? 0 : -1;
      g.bolumler[j].hidden = !secili;
    }
    g.secili = i;
    // Şeridin kendisi ekranın ÜSTÜNDE kaldıysa oraya dön: sayfanın
    // ortasındayken sekme değiştirince yeni bölüm ortasından başlıyor ve
    // okuyan kişi neye baktığını kaybediyor.
    if (kaydir !== false) {
      var k = g.serit.getBoundingClientRect();
      if (k.top < 0) g.serit.scrollIntoView({ block: "start" });
    }
    if (window.OnkoSekme.degisti) window.OnkoSekme.degisti(g.ad, i);
  }

  function grubu_kur(kutu) {
    var ad = kutu.getAttribute("data-sekme-ad") || "";
    var bolumler = [];
    for (var i = 0; i < kutu.children.length; i += 1) {
      var c = kutu.children[i];
      if (c.classList && c.classList.contains("sekme-bolum")) bolumler.push(c);
    }
    if (bolumler.length < 2) return;      // tek bölüme sekme gerekmez
    var serit = document.createElement("div");
    serit.className = "sekme-serit";
    serit.setAttribute("role", "tablist");
    var g = { ad: ad, serit: serit, bolumler: bolumler, tuslar: [], secili: 0 };

    bolumler.forEach(function (b, i) {
      var baslik = b.getAttribute("data-sekme") || ("Bölüm " + (i + 1));
      // A72: GÖSTERİLEN ad dile göre, KİMLİK Türkçe kalıyor. `baslik`
      // aynı zamanda sekmenin kimliği: `ac()` onunla buluyor ve rozetler
      // onunla saklanıyor. Çevirseydik, dil değişince açık sekme
      // kaybolur ve rozetler başka bir ada yazılırdı.
      var t = document.createElement("button");
      t.type = "button";
      t.className = "sekme-tus";
      t.id = "sekme-" + ad + "-" + i;
      t.setAttribute("role", "tab");
      t.setAttribute("aria-selected", i === 0 ? "true" : "false");
      t.tabIndex = i === 0 ? 0 : -1;
      t.appendChild(document.createTextNode(gosterilen_ad(b, baslik)));
      if (b.getAttribute("data-rozet")) {
        var r = document.createElement("span");
        r.className = "sekme-rozet";
        t.appendChild(r);
        // A71: artik BIRDEN COK sekmenin rozeti olabiliyor. Eskiden
        // `g.rozet` tek bir yere isaret ediyordu, yani ikinci bir rozet
        // birincisini SESSIZCE devre disi birakirdi. `g.rozet` ILK rozeti
        // tutmaya devam ediyor (eski cagrilar bozulmasin diye); otekiler
        // sekme BASLIGINA gore `g.rozetler` icinde duruyor.
        if (!g.rozet) g.rozet = r;
        g.rozetler = g.rozetler || {};
        g.rozetler[baslik] = r;
      }
      if (!b.id) b.id = "sekme-panel-" + ad + "-" + i;
      t.setAttribute("aria-controls", b.id);
      b.setAttribute("role", "tabpanel");
      b.setAttribute("aria-labelledby", t.id);
      b.hidden = i !== 0;
      t.addEventListener("click", function () { tus_sec(g, i); });
      t.addEventListener("keydown", function (e) {
        var yon = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
        var hedef = -1;
        if (yon) hedef = (g.secili + yon + bolumler.length) % bolumler.length;
        else if (e.key === "Home") hedef = 0;
        else if (e.key === "End") hedef = bolumler.length - 1;
        if (hedef < 0) return;
        e.preventDefault();
        tus_sec(g, hedef);
        g.tuslar[hedef].focus();
      });
      serit.appendChild(t);
      g.tuslar.push(t);
    });
    kutu.insertBefore(serit, bolumler[0]);
    gruplar[ad] = g;
  }

  function kur(kok) {
    var kutular = (kok || document).querySelectorAll(".sekme-grubu");
    for (var i = 0; i < kutular.length; i += 1) grubu_kur(kutular[i]);
  }

  /** Bir sekmeyi başlığıyla aç (örnek: tablodan "3B'de göster"). */
  /** Sekmenin EKRANDA görünen adı: seçili dile göre.
   *
   * `data-sekme-en` yoksa Türkçe adı dönüyor. Üretilen sonuç
   * sayfalarında bu öznitelik henüz yok (A72 ilk tur yalnızca elle
   * yazılan sayfayı kapsıyor); orada sekme adı Türkçe kalıyor ve bu,
   * sayfadaki "çeviri kısmi" kutusunda yazılı.
   */
  function gosterilen_ad(bolum, baslik) {
    var en = bolum.getAttribute("data-sekme-en");
    try {
      if (en && window.OnkoDil && window.OnkoDil.secili() === "en") {
        return en;
      }
    } catch (e) { /* dil.js yoksa Türkçe */ }
    return baslik;
  }

  /** Dil değişince sekme YAZILARINI yenile (kimlikleri değişmiyor). */
  function adlari_yenile() {
    for (var g in gruplar) {
      if (!Object.prototype.hasOwnProperty.call(gruplar, g)) continue;
      var k = gruplar[g];
      for (var i = 0; i < k.bolumler.length; i += 1) {
        var b = k.bolumler[i];
        var t = k.tuslar[i];
        if (!t) continue;
        var baslik = b.getAttribute("data-sekme") || "";
        var yazi = t.firstChild;
        if (yazi && yazi.nodeType === 3) {
          yazi.nodeValue = gosterilen_ad(b, baslik);
        }
      }
    }
  }

  document.addEventListener("onko-dil", adlari_yenile);

  function ac(grup_adi, baslik) {
    var g = gruplar[grup_adi];
    if (!g) return false;
    for (var i = 0; i < g.bolumler.length; i += 1) {
      if (g.bolumler[i].getAttribute("data-sekme") === baslik) {
        tus_sec(g, i);
        return true;
      }
    }
    return false;
  }

  /** Bir bölümü içinde barındıran BÜTÜN sekmeleri aç (iç içe gruplar). */
  function gorunur_yap(el) {
    var d = el;
    while (d && d !== document.body) {
      if (d.classList && d.classList.contains("sekme-bolum") && d.hidden) {
        var ust = d.parentNode.getAttribute("data-sekme-ad");
        ac(ust, d.getAttribute("data-sekme"));
      }
      d = d.parentNode;
    }
  }

  /** Sekme başlığındaki küçük durum yazısı (örnek: "• çalışıyor").
   *
   * `sekme_adi` verilirse O sekmenin rozeti yazılır (A71: birden çok
   * rozet var). Verilmezse grubun İLK rozeti yazılır — eski çağrılar
   * böyle çalışıyordu ve bozulmasın diye bu davranış duruyor.
   */
  function rozet(grup_adi, metin, sekme_adi) {
    var g = gruplar[grup_adi];
    if (!g) return;
    var r = g.rozet;
    if (sekme_adi) r = (g.rozetler || {})[sekme_adi];
    if (r) r.textContent = metin ? " • " + metin : "";
  }

  window.OnkoSekme = { kur: kur, ac: ac, rozet: rozet,
                       gorunur_yap: gorunur_yap, gruplar: gruplar };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { kur(); });
  } else {
    kur();
  }
})();
