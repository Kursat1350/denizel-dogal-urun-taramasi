/* OnkoSilico — dil seçici (A72).
 *
 * KLASİK BETİK, modül DEĞİL — `tema.js` ile aynı sebep: yayındaki
 * sayfalar çift tıklanarak da açılıyor ve `file://` ile açılan sayfada
 * modül ithali engellenir; dil düğmesi sessizce yok olurdu. Kullanıcının
 * indirdiği sonuç zip'i de diskten açılıyor (A72 tasarım notu 1).
 *
 * TÜRKÇE SÖZLÜK YOK, ÇÜNKÜ GEREKMİYOR. Sayfanın kendi metni zaten
 * Türkçe; İngilizce `dil-en.js` içindeki sözlükten geliyor. Bunun iki
 * faydası var: sayfa boyutu iki katına çıkmıyor (ana sayfa 595 kB) ve
 * betik hiç çalışmasa bile Türkçe okunur kalıyor.
 *
 * SAKLAMA: yalnızca seçilen dilin kodu, tarayıcının kendi belleğinde
 * (`localStorage`), tema gibi. Sunucuya GİTMEZ ve ADRESE YAZILMAZ:
 * adresin "#" kısmı eşleştirme dizesini (şifre anahtarını) taşıyor,
 * oraya dil yazılsa dize bozulurdu (A72 tasarım notu 2, A71 madde 6-iii).
 *
 * DÜRÜSTLÜK: İngilizce seçiliyken karşılığı olmayan metin Türkçe kalır
 * ve yanına "(Türkçe)" eklenir. Sessizce Türkçe göstermek, kullanıcıya
 * "bu metin çevrildi" demek olurdu.
 */
(function () {
  "use strict";
  var ANAHTAR = "onko-dil";
  var DILLER = [
    { ad: "tr", etiket: "Türkçe" },
    { ad: "en", etiket: "English" },
  ];
  // Karşılığı olmayan metnin yanına eklenen işaret. Metnin KENDİSİ
  // değişmiyor; yalnızca hangi dilde olduğu söyleniyor.
  var ISARET = " (Türkçe)";

  // Çevrilen yerler: metnin kendisi ve üç öznitelik. Öznitelikler de
  // kullanıcıya GÖRÜNÜYOR (ipucu, yer tutucu, ekran okuyucu adı), yani
  // çevrilmezlerse İngilizce sayfada Türkçe kalırlar.
  var OZNITELIKLER = [
    { veri: "dilBaslik", ad: "title" },
    { veri: "dilYer", ad: "placeholder" },
    { veri: "dilEtiket", ad: "aria-label" },
  ];

  // Seçili dil. `uygula()` bunu yazdığı için bildirimi yukarıda:
  // JavaScript'te `var` zaten yukarı taşınır, ama okuyan kişi için
  // burada durması açık.
  var _secili = "tr";

  function gecerli(ad) {
    for (var i = 0; i < DILLER.length; i += 1) {
      if (DILLER[i].ad === ad) return true;
    }
    return false;
  }

  /** Tarayıcının tercih ettiği dil: İNGİLİZCE ise "en", değilse "tr".
   *
   * Arat'ın kararı (25 Aralık): tarayıcısı İngilizce olan kişi siteyi
   * anladığı dilde görsün, düğmeyi aramak zorunda kalmasın. Türkçe
   * VARSAYILAN kalıyor: tarayıcı ne derse desin, İngilizce tercih
   * edilmedikçe Türkçe açılıyor.
   */
  function tarayici_dili() {
    var liste = [];
    try {
      if (window.navigator.languages && window.navigator.languages.length) {
        liste = [].slice.call(window.navigator.languages);
      } else if (window.navigator.language) {
        liste = [window.navigator.language];
      }
    } catch (e) { return "tr"; }
    for (var i = 0; i < liste.length; i += 1) {
      var d = String(liste[i] || "").toLowerCase();
      // SIRA ÖNEMLİ: tarayıcı dilleri tercih sırasında geliyor. Türkçe
      // İngilizceden önce yazılıysa Türkçe kazanır.
      if (d === "tr" || d.indexOf("tr-") === 0) return "tr";
      if (d === "en" || d.indexOf("en-") === 0) return "en";
    }
    return "tr";
  }

  function oku() {
    try {
      var a = window.localStorage.getItem(ANAHTAR);
      if (gecerli(a)) return a;
    } catch (e) {
      // Tarayıcı saklamayı kapatmış olabilir (gizli pencere, katı ayar).
      // Hata değil: dil o zaman tarayıcının kendi dilinden gelir.
    }
    return tarayici_dili();
  }

  function sakla(ad) {
    try {
      window.localStorage.setItem(ANAHTAR, ad);
    } catch (e) { /* saklanamıyorsa seçim yalnızca bu sayfada geçerli */ }
  }

  /* A72/3: sözlük İKİ parçadan geliyor.
   *
   * `dil-en.js` sayfanın kendi cümlelerini taşıyor, elle yazıldı.
   * `dil-en-katalog.js` ise hedef katalogunun (`hesapla-hedefler.json`)
   * İngilizcesini taşıyor ve `src/hesapla_hedef_listesi.py` tarafından
   * ÜRETİLİYOR -- katalogdaki Türkçe metnin karşılığı oradan geliyor,
   * elle kopyalanmıyor. İkisi burada birleşiyor; sayfa farkı bilmiyor.
   *
   * KATALOG PARÇASI YOKSA sayfa yine çalışıyor: o anahtarlar bulunmaz,
   * Türkçesi " (Türkçe)" işaretiyle görünür. Eski bir dosyayla açılsa
   * diye sessizce çökmüyoruz (A57'nin dersi).
   */
  var _birlesik = null;
  function sozluk() {
    var ana = (window.OnkoDilEN && typeof window.OnkoDilEN === "object")
      ? window.OnkoDilEN : null;
    var kat = (window.OnkoDilENKatalog
      && typeof window.OnkoDilENKatalog === "object")
      ? window.OnkoDilENKatalog : null;
    if (!ana && !kat) return null;
    if (!kat) return ana;
    if (!_birlesik) {
      _birlesik = {};
      if (ana) for (var k in ana) _birlesik[k] = ana[k];
      for (var k2 in kat) _birlesik[k2] = kat[k2];
    }
    return _birlesik;
  }

  /** Bir ögenin Türkçe aslını sakla (ilk çeviriden ÖNCE). */
  function asil(oge, alan) {
    var saklama = "_onkoTR_" + alan;
    if (!(saklama in oge)) {
      if (alan === "text") {
        oge[saklama] = oge.textContent;
      } else if (alan === "cocuk") {
        // Paragrafın İÇİNDEKİ ögeler de saklanıyor: Türkçeye dönünce
        // paragraf aynen geri gelsin.
        //
        // KOPYA DEĞİL, ÖGENİN KENDİSİ saklanıyor. Sebebi form kutuları:
        // sayfada 13 `<label>` bir onay kutusu ya da radyo düğmesi
        // sarıyor. Kopya konsaydı iki şey bozulurdu -- kutunun
        // işaretli/işaretsiz durumu ve `hesapla.js`in o ögeye tuttuğu
        // bağ: `id` ile bulduğu öge artık sayfadaki öge olmazdı, yani
        // kullanıcının tıkladığı kutu okunmazdı. Öge sayfadan
        // çıkarıldığında silinmiyor, bu dizide canlı duruyor.
        var canli = [];
        for (var c = 0; c < oge.childNodes.length; c += 1) {
          canli.push(oge.childNodes[c]);
        }
        oge[saklama] = canli;
      } else {
        oge[saklama] = oge.getAttribute(alan);
      }
    }
    return oge[saklama];
  }

  function bosalt(oge) {
    while (oge.firstChild) oge.removeChild(oge.firstChild);
  }

  /** PARÇALI metin: cümle ortasında vurgu olan paragraflar için.
   *
   * NEDEN PARÇALI: sayfadaki paragrafların çoğu cümle ortasında
   * `<strong>` taşıyor. Her parçayı ayrı anahtar yapsaydık İngilizce
   * kopuk parçalar hâlinde çıkardı; tek anahtar yapıp düz metin
   * yazsaydık vurgular kaybolurdu. Bu yüzden sözlükte bir blok
   * ["düz metin", {b: "kalın"}, ...] biçiminde durabiliyor.
   *
   * Sayfaya HAM HTML YAZILMIYOR (bu projede o yol yasak): ögeler tek
   * tek `createElement` ile kuruluyor, metin `textContent` ile giriyor.
   */
  var PARCA_ETIKETI = { b: "strong", i: "em", k: "code" };

  function parcalari_kur(oge, parcalar, korunan) {
    bosalt(oge);
    for (var i = 0; i < parcalar.length; i += 1) {
      var pz = parcalar[i];
      if (typeof pz === "string") {
        oge.appendChild(document.createTextNode(pz));
        continue;
      }
      if (!pz || typeof pz !== "object") continue;
      // {x: sıra} = "burada ASLI dursun": sayfadaki form kutusunun
      // kendisi o yere geri konuyor.
      if (typeof pz.x === "number") {
        if (korunan && korunan[pz.x]) oge.appendChild(korunan[pz.x]);
        continue;
      }
      var kuruldu = false;
      for (var harf in PARCA_ETIKETI) {
        if (!Object.prototype.hasOwnProperty.call(pz, harf)) continue;
        var ic = document.createElement(PARCA_ETIKETI[harf]);
        ic.textContent = String(pz[harf]);
        oge.appendChild(ic);
        kuruldu = true;
        break;
      }
      // Tanınmayan parça SESSİZCE atılmıyor: metni düz olarak giriyor,
      // yoksa İngilizce sayfada cümlenin ortası kaybolurdu.
      if (!kuruldu && typeof pz.t === "string") {
        oge.appendChild(document.createTextNode(pz.t));
      }
    }
  }

  function cocuklari_geri_koy(oge, canli) {
    bosalt(oge);
    for (var i = 0; i < canli.length; i += 1) {
      oge.appendChild(canli[i]);
    }
  }

  /** Blokta KORUNAN form kutuları, kaynaktaki sıralarıyla. */
  function kontroller(canli) {
    var liste = [];
    for (var i = 0; i < canli.length; i += 1) {
      var d = canli[i];
      if (d.nodeType !== 1) continue;
      var e = d.tagName.toLowerCase();
      if (e === "input" || e === "select" || e === "textarea") {
        liste.push(d);
      }
    }
    return liste;
  }

  function cevir(oge, dil, s, eksikler) {
    var i;
    var anahtar = oge.dataset ? oge.dataset.dil : null;
    if (anahtar) {
      // İçinde etiket olan blok, çocuklarıyla birlikte saklanıyor;
      // düz metin olan blok textContent ile.
      var parcali = oge.children.length > 0;
      var tr = parcali ? asil(oge, "cocuk") : asil(oge, "text");
      var korunan = parcali ? kontroller(tr) : null;
      var deger = s ? s[anahtar] : undefined;
      if (dil === "tr") {
        if (parcali) cocuklari_geri_koy(oge, tr);
        else oge.textContent = tr;
      } else if (typeof deger === "string") {
        // DÜZ METİN, ama blokta korunacak kutu varsa onu SİLMEZ:
        // çeviriyi yazıp kutuyu başa geri koyuyor. Yoksa İngilizce
        // kipte onay kutusu kaybolurdu.
        if (korunan && korunan.length) {
          parcalari_kur(oge, [{ x: 0 }, deger], korunan);
        } else {
          oge.textContent = deger;
        }
      } else if (Object.prototype.toString.call(deger) === "[object Array]") {
        parcalari_kur(oge, deger, korunan);
      } else {
        // KARŞILIĞI YOK: Türkçesi duruyor ama hangi dilde olduğu
        // söyleniyor. Sessizce bırakmak yanlış olurdu.
        if (parcali) {
          cocuklari_geri_koy(oge, tr);
          oge.appendChild(document.createTextNode(ISARET));
        } else {
          oge.textContent = tr + ISARET;
        }
        eksikler.push(anahtar);
      }
    }
    for (i = 0; i < OZNITELIKLER.length; i += 1) {
      var o = OZNITELIKLER[i];
      var ak = oge.dataset ? oge.dataset[o.veri] : null;
      if (!ak) continue;
      var trd = asil(oge, o.ad);
      if (dil === "tr") {
        if (trd !== null) oge.setAttribute(o.ad, trd);
      } else if (s && typeof s[ak] === "string") {
        oge.setAttribute(o.ad, s[ak]);
      } else {
        if (trd !== null) oge.setAttribute(o.ad, trd);
        eksikler.push(ak);
      }
    }
  }

  /** Sayfayı seçilen dile çevir. Döner: eksik anahtarların listesi.
   *
   * SEÇİLİ DİLİ DE GÜNCELLER. Önce güncellemiyordu ve bu bir kusurdu:
   * `uygula("en")` sayfayı çevirirken `metin()` hâlâ Türkçe dönüyordu,
   * yani betiklerin ürettiği metin öteki dilde kalıyordu. Ölçüldü
   * (25 Aralık 2026): `uygula("en")` sonrası `secili()` "tr" diyordu.
   */
  function uygula(dil) {
    if (!gecerli(dil)) dil = "tr";
    _secili = dil;
    var k = document.documentElement;
    // `<html lang>` ekran okuyucular ve tarayıcının "çevir" önerisi
    // için şart (A72 tasarım notu 2).
    k.setAttribute("lang", dil);
    var s = dil === "en" ? sozluk() : null;
    var eksikler = [];
    var SECICI = "[data-dil], [data-dil-baslik], [data-dil-yer], "
      + "[data-dil-etiket]";
    var ogeler = document.querySelectorAll(SECICI);
    for (var i = 0; i < ogeler.length; i += 1) {
      // İÇ İÇE ANAHTAR ATLANIYOR: anahtarlı bir paragrafın içindeki
      // vurgu ögesi, paragrafın parçalarıyla zaten yeniden kuruluyor.
      // Ayrıca çevrilseydi, paragraf yeniden kurulurken o öge sayfadan
      // çıktığı için çeviri kaybolur ve "eksik" sayılırdı.
      var ust = ogeler[i].parentElement;
      var icerde = false;
      while (ust && ust !== document.documentElement) {
        if (ust.dataset && ust.dataset.dil) { icerde = true; break; }
        ust = ust.parentElement;
      }
      if (icerde) continue;
      cevir(ogeler[i], dil, s, eksikler);
    }
    kapsam_notunu_yenile(dil);
    etiketleri_yenile(document.getElementById("dil-etiketi"),
                      document.getElementById("dil-sec"));
    // Sayfanın kendi betikleri (ör. sonuç kartları) buna bakıp kendi
    // ürettikleri metni de çevirebilsin diye haber veriliyor.
    try {
      document.dispatchEvent(new CustomEvent("onko-dil", {
        detail: { dil: dil, eksik: eksikler.length },
      }));
    } catch (e) { /* eski tarayıcı: olay yok, çeviri yine yapıldı */ }
    return eksikler;
  }

  // ÇEVİRİNİN KAPSAMI. Bugün çevrilen: elle yazılan sayfa metni.
  // Çevrilmeyen: sayfanın betiklerinin ürettiği metin (adım listesi,
  // tablolar, hedef kataloğu, "Ne olacak?" kutusu) ve işçinin Colab'dan
  // gönderdiği ilerleme/uyarı cümleleri. Bu liste sayfada YAZILIYOR;
  // yazmasaydık kullanıcı "İngilizce" seçip yarı Türkçe bir sayfa görür
  // ve bunun bir eksiklik mi yoksa hata mı olduğunu bilemezdi.
  var KAPSAM_DISI = [
    "the target catalogue and the stage descriptions it carries (target "
    + "names, gate justifications, filter and endpoint descriptions, step "
    + "names)",
    "the progress and warning sentences the worker sends from Colab",
    "everything a result package itself carries (its own provenance values, "
    + "the worker\u2019s notes, raw table headings)",
  ];

  function kapsam_notunu_yenile(dil) {
    var kutu = document.getElementById("dil-eksik");
    if (!kutu) return;
    if (dil !== "en") {
      kutu.classList.add("gizli");
      kutu.textContent = "";
      return;
    }
    kutu.textContent = "";
    var b = document.createElement("b");
    b.textContent = "Translation is partial.";
    kutu.appendChild(b);
    kutu.appendChild(document.createTextNode(
      " The hand-written text of this page is in English, but the parts "
      + "produced by the page's own scripts are still in Turkish: "));
    for (var i = 0; i < KAPSAM_DISI.length; i += 1) {
      kutu.appendChild(document.createTextNode(
        (i ? (i === KAPSAM_DISI.length - 1 ? " and " : ", ") : "")
        + KAPSAM_DISI[i]));
    }
    kutu.appendChild(document.createTextNode(
      ". Nothing is hidden or lost \u2014 those parts are shown as they "
      + "are, in Turkish."));
    kutu.classList.remove("gizli");
  }

  /** Betiklerin tek tek metin çevirmesi için: anahtar -> metin. */
  function metin(anahtar, turkcesi) {
    if (secili() === "tr") return turkcesi;
    var s = sozluk();
    if (s && typeof s[anahtar] === "string") return s[anahtar];
    return turkcesi + ISARET;
  }

  function secili() { return _secili; }

  function sec(dil) {
    if (!gecerli(dil)) return;
    sakla(dil);
    uygula(dil);   // seçili dili de bu ayarlıyor
  }

  // Seçicinin kendi yazıları. `dil-en.js` sözlüğünde DEĞİL, burada:
  // mekanizmanın kendi arayüzü sözlük yüklenmese de okunur kalmalı.
  var SECICI_YAZISI = {
    tr: { etiket: "\u6587A Dil:",
          ipucu: "Seçimin yalnızca bu tarayıcıda saklanır; "
                 + "sunucuya gitmez." },
    en: { etiket: "\u6587A Language:",
          ipucu: "Your choice is stored only in this browser; "
                 + "it is not sent to the server." },
  };

  function etiketleri_yenile(etiket, sec_oge) {
    var y = SECICI_YAZISI[secili()] || SECICI_YAZISI.tr;
    if (etiket) etiket.textContent = y.etiket;
    if (sec_oge) sec_oge.title = y.ipucu;
  }

  function seciciyi_kur() {
    var yer = document.getElementById("tema-yeri");
    if (!yer || document.getElementById("dil-sec")) return;
    var etiket = document.createElement("label");
    etiket.setAttribute("for", "dil-sec");
    // Simge + yazı: Arat'ın gösterdiği "文A" türünde bir işaret. Yalnız
    // simge bırakılmıyor; simgenin ne demek olduğu herkese açık değil.
    etiket.id = "dil-etiketi";
    var sec_oge = document.createElement("select");
    sec_oge.id = "dil-sec";
    sec_oge.title = "Seçimin yalnızca bu tarayıcıda saklanır; "
      + "sunucuya gitmez.";
    for (var i = 0; i < DILLER.length; i += 1) {
      var o = document.createElement("option");
      o.value = DILLER[i].ad;
      o.textContent = DILLER[i].etiket;
      sec_oge.appendChild(o);
    }
    sec_oge.value = secili();
    sec_oge.addEventListener("change", function () {
      sec(sec_oge.value);
    });
    // Seçicinin KENDİ etiketi de seçilen dilde. Sabit Türkçe kalsaydı
    // İngilizce sayfanın en üstünde Türkçe bir kelime dururdu.
    etiketleri_yenile(etiket, sec_oge);
    // Dil seçici tema seçicinin ÖNÜNE: sayfayı okuyamayan kişi önce
    // dili bulsun, rengi sonra.
    if (yer.firstChild) yer.insertBefore(etiket, yer.firstChild);
    else yer.appendChild(etiket);
    if (etiket.nextSibling) yer.insertBefore(sec_oge, etiket.nextSibling);
    else yer.appendChild(sec_oge);
  }

  // `<html lang>` HEMEN ayarlanıyor; metin çevirisi sayfa kurulunca.
  _secili = oku();
  document.documentElement.setAttribute("lang", _secili);
  function basla() {
    seciciyi_kur();
    uygula(_secili);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", basla);
  } else {
    basla();
  }
  window.OnkoDil = {
    DILLER: DILLER,
    ISARET: ISARET,
    secili: secili,
    sec: sec,
    uygula: uygula,
    metin: metin,
    tarayici_dili: tarayici_dili,
  };
})();
