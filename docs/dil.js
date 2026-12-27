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

  // `uygula()` bir kez koştu mu? İLK koşumda Türkçe için sayfayı
  // gezmek gereksiz: sayfanın HTML'i zaten Türkçe (bkz. `uygula`).
  var _uygulandi = false;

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
  /* A72/4: üçüncü parça `dil-en-sayfa.js`: ÜRETİLEN sayfaların (kapak,
   * sonuç sayfası) İngilizcesi, `src/sayfa_dili.py` üretiyor. Anahtarı
   * "s." ile başlıyor ve metinden türüyor; öteki iki parçayla çakışmaz.
   */
  var _birlesik = null;
  function sozluk() {
    var parcalar = [window.OnkoDilEN, window.OnkoDilENKatalog,
                    window.OnkoDilENSayfa];
    var var_olan = [];
    for (var i = 0; i < parcalar.length; i += 1) {
      if (parcalar[i] && typeof parcalar[i] === "object") {
        var_olan.push(parcalar[i]);
      }
    }
    if (!var_olan.length) return null;
    if (var_olan.length === 1) return var_olan[0];
    if (!_birlesik) {
      _birlesik = {};
      for (var j = 0; j < var_olan.length; j += 1) {
        for (var k in var_olan[j]) _birlesik[k] = var_olan[j][k];
      }
    }
    return _birlesik;
  }

  /* SAYILAR (A72/4). Üretilen sayfada sayılar anahtara girmiyor: çeviri
   * "{0} ligand" diye duruyor ve sayının kendisi bloğun `data-dil-s`
   * özniteliğinde ("200|20"). Böylece sayıları farklı bir koşumun sayfası
   * da aynı çeviriyi buluyor. Sayı bulunamazsa yer tutucu OLDUĞU GİBİ
   * kalır — sessizce boş bırakılmaz.
   */
  function doldur(metin, sayilar) {
    if (!sayilar || typeof metin !== "string") return metin;
    return metin.replace(/\{(\d+)\}/g, function (tam, n) {
      var i = parseInt(n, 10);
      return i < sayilar.length ? sayilar[i] : tam;
    });
  }

  function doldur_hepsi(deger, sayilar) {
    if (!sayilar) return deger;
    if (typeof deger === "string") return doldur(deger, sayilar);
    if (Object.prototype.toString.call(deger) !== "[object Array]") {
      return deger;
    }
    var cikti = [];
    for (var i = 0; i < deger.length; i += 1) {
      var p = deger[i];
      if (typeof p === "string") {
        cikti.push(doldur(p, sayilar));
      } else if (p && typeof p === "object") {
        var y = {};
        for (var k in p) y[k] = doldur(p[k], sayilar);
        cikti.push(y);
      } else {
        cikti.push(p);
      }
    }
    return cikti;
  }

  /* BETİĞİN YAZDIĞI DEĞER (A72/4): tablo hücresi, 3B görüntüleyicinin
   * notu. Bunların `data-dil` özniteliği yok; metin sayfa açıldıktan
   * sonra yazılıyor. Anahtar metnin KENDİSİNDEN hesaplanıyor:
   * `src/sayfa_dili.py` aynı hesabı yapıyor (sayılar {0}, {1}…'e, boşluk
   * teke iniyor; FNV-1a, düz ve ters, UTF-16 birimleri üzerinde).
   * İkisi ayrışırsa çeviri bulunamaz ve metin Türkçe kalır — yanlış
   * metin gösterilmez. `tests/test_dil.py` iki tarafın aynı anahtarı
   * ürettiğini ölçüyor.
   */
  var SAYI = new RegExp("(?<![A-Za-z0-9_])(?:\\d+(?:[.,]\\d+)*"
    + "|[A-Z][A-Za-z]*_control|CHEMBL\\d+)(?![A-Za-z_0-9])", "g");

  function fnv(s, ters) {
    var h = 0x811c9dc5;
    for (var i = 0; i < s.length; i += 1) {
      h ^= s.charCodeAt(ters ? s.length - 1 - i : i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return ("0000000" + h.toString(16)).slice(-8);
  }

  function anahtar(yazi) { return "s." + fnv(yazi, false) + fnv(yazi, true); }

  function sablonla(metin) {
    var sayilar = [];
    var sablon = String(metin).replace(/\s+/g, " ").trim()
      .replace(SAYI, function (m) {
        sayilar.push(m);
        return "{" + (sayilar.length - 1) + "}";
      });
    return { sablon: sablon, sayilar: sayilar };
  }

  /** Betiklerin yazdığı bir DEĞERİ çevir; karşılığı yoksa aynen döndür.
   *
   * İşaret (" (Türkçe)") EKLENMİYOR: bu bir cümle değil veri; tablonun
   * yüzlerce hücresine işaret basmak tabloyu okunmaz yapardı. Değerlerin
   * çevrilip çevrilmediği `--eksik` denetiminde görünüyor.
   */
  function deger(metin) {
    if (secili() === "tr" || metin === null || metin === undefined) {
      return metin;
    }
    var s = sozluk();
    if (!s) return metin;
    var t = sablonla(metin);
    var d = s[anahtar(t.sablon)];
    if (d === undefined) return metin;
    d = doldur_hepsi(d, t.sayilar);
    if (typeof d === "string") return d;
    var duz = "";
    for (var i = 0; i < d.length; i += 1) {
      if (typeof d[i] === "string") { duz += d[i]; continue; }
      for (var k in d[i]) {
        if (typeof d[i][k] === "string") duz += d[i][k];
      }
    }
    return duz;
  }

  /**
   * İŞÇİNİN gönderdiği cümleyi çevir (A72/4): Colab'daki işçinin ilerleme
   * mesajı ve uyarıları. İşçi Türkçe yazıyor; kalıplar işçinin kaynak
   * kodundan çıkarıldı (`src/isci_dili.py`), `dil-en-sayfa.js` içinde
   * `window.OnkoDilENIsci = [[düzenli ifade, İngilizce], …]`. Değişken
   * parçalar (`{0}`, `{1}`…) yakalanıp İngilizceye aynen konuyor.
   * Eşleşmeyen cümle (yeni ya da kırpılmış) Türkçe kalır.
   */
  var _isci_derli = null;
  function isci(metin) {
    if (secili() === "tr" || typeof metin !== "string" || !metin) {
      return metin;
    }
    var liste = window.OnkoDilENIsci;
    if (!liste || !liste.length) return metin;
    if (!_isci_derli) {
      _isci_derli = [];
      for (var i = 0; i < liste.length; i += 1) {
        try {
          _isci_derli.push([new RegExp(liste[i][0]), liste[i][1]]);
        } catch (e) { /* bozuk kalıp: atla */ }
      }
    }
    for (var j = 0; j < _isci_derli.length; j += 1) {
      var m = _isci_derli[j][0].exec(metin);
      if (!m) continue;
      return _isci_derli[j][1].replace(/\{(\d+)\}/g, function (_, n) {
        var v = m[Number(n) + 1];
        return v === undefined ? "" : v;
      });
    }
    return metin;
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
      // `data-dil-koru`: üretilen sayfada bağlantı ve rozet de KORUNUYOR
      // (A72/4); yeniden kurulsaydı bağlantının adresi kaybolurdu.
      if (e === "input" || e === "select" || e === "textarea"
          || (d.dataset && d.dataset.dilKoru)) {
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
      //
      // HANGİSİ OLDUĞUNA BİR KEZ KARAR VERİLİYOR (27 Aralık 2026'da
      // düzeltilen kusur). Eskiden her çağrıda `oge.children.length`e
      // bakılıyordu ve şu sıra sayfayı İNGİLİZCEDE BIRAKIYORDU:
      //   1. "en": blokta etiket var (kaynak bağı) -> parçalı sayıldı,
      //      Türkçesi `_onkoTR_cocuk` olarak saklandı;
      //   2. sözlükteki karşılık DÜZ METİN olduğu için `textContent`
      //      yazıldı ve blok içindeki etiket sayfadan ÇIKTI;
      //   3. "tr": artık çocuk kalmadığı için blok "parçasız" sanıldı,
      //      `_onkoTR_text` İLK KEZ burada saklandı -- yani İNGİLİZCE
      //      metin "Türkçe aslı" diye kaydedildi ve geri yazıldı.
      // Yayındaki `sonuclar.html`de üç hedef tanıtımı (EGFR, VEGFR2,
      // c-MET) bu yüzden Türkçeye dönmüyordu.
      var parcali = ("_onkoTR_cocuk" in oge)
        || (!("_onkoTR_text" in oge) && oge.children.length > 0);
      var tr = parcali ? asil(oge, "cocuk") : asil(oge, "text");
      var korunan = parcali ? kontroller(tr) : null;
      var deger = s ? s[anahtar] : undefined;
      if (deger !== undefined && oge.dataset.dilS) {
        deger = doldur_hepsi(deger, oge.dataset.dilS.split("|"));
      }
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
    // İLK koşumda Türkçe ise SAYFA GEZİLMİYOR (27 Aralık 2026). Sayfanın
    // kendi metni zaten Türkçe; her ögeye aynı yazıyı geri koymak hiçbir
    // şeyi değiştirmiyor, yalnızca zaman harcıyordu: `sonuclar.html`de
    // 2229 öge, masaüstünde ölçülen 42 ms (telefonda birkaç katı) ve bu
    // süre sayfanın AÇILIŞINA biniyordu.
    //
    // İngilizceden Türkçeye DÖNÜŞTE gezinti şart (metni geri koyacak),
    // o yüzden atlama yalnızca ilk koşuma özel. `asil()` Türkçe metni
    // ilk ihtiyaç anında sakladığı için atlanan ögeler sonradan
    // sorunsuz çevriliyor: atlamak hiçbir bilgiyi kaybetmiyor.
    var atla = dil === "tr" && !_uygulandi;
    _uygulandi = true;
    var SECICI = "[data-dil], [data-dil-baslik], [data-dil-yer], "
      + "[data-dil-etiket]";
    var ogeler = atla ? [] : document.querySelectorAll(SECICI);
    for (var i = 0; i < ogeler.length; i += 1) {
      // İÇ İÇE ANAHTAR ATLANIYOR: anahtarlı bir paragrafın içindeki
      // vurgu ögesi, paragrafın parçalarıyla zaten yeniden kuruluyor.
      // Ayrıca çevrilseydi, paragraf yeniden kurulurken o öge sayfadan
      // çıktığı için çeviri kaybolur ve "eksik" sayılırdı.
      // İSTİSNA: KORUNAN öge (`data-dil-koru`, A72/4). Paragraf yeniden
      // kurulurken o öge sayfadaki HALİYLE geri konuyor, yani kendi
      // çevirisi kaybolmuyor; ayrıca çevrilmesi gerekiyor.
      var ust = ogeler[i];
      var icerde = false;
      while (ust && ust !== document.documentElement) {
        if (ust.dataset && ust.dataset.dilKoru) break;
        if (ust !== ogeler[i] && ust.dataset && ust.dataset.dil) {
          icerde = true;
          break;
        }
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
  // A72/4: hedef kataloğu (üçüncü tur) ve işçinin ilerleme/uyarı
  // cümleleri (`isci()`) artık çevriliyor; kalanlar bunlar.
  var KAPSAM_DISI = [
    "everything a result package itself carries (its own provenance values, "
    + "raw table headings)",
    "a worker sentence this page does not know yet (a newer worker, or a "
    + "message cut short to fit the server's size limit)",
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
    deger: deger,
    isci: isci,
    anahtar: anahtar,
    tarayici_dili: tarayici_dili,
  };
})();
