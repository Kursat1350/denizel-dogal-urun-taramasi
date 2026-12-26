// OnkoSilico — hesapla.html sayfa mantigi (DUZELTILECEKLER A43).
// Sifreleme: hesapla-sifre.js. Sunucu istemcisi: hesapla-istemci.js.
// Ekrana yazilan HER metin textContent ile yazilir (HTML olarak yorumlanmaz):
// sonuc ozeti isciden gelir ve ne icerdigine guvenilmez.
import * as S from "./hesapla-sifre.js";
import { Is, sunucu_adresi } from "./hesapla-istemci.js";
import { dosyayi_oku, csv_oku } from "./hesapla-dosya.js";
import { paketi_ac, tabloyu_coz, EN_COK_SATIR } from "./hesapla-sonuc.js";
import { ozel_hedefi_oku, secili_hedefi_kur, SMILES_KARAKTER }
  from "./hesapla-hedef.js";
import * as PB from "./poz-bolum.js";

const SUNUCU = sunucu_adresi(location.search);
// A70: ek kosum GPU'lu defterle kosar. Adres HTML'deki ana defter
// baglantisindan TURETILIYOR; iki yerde ayri yazilsaydi biri degisince
// oteki eskirdi (A48'in dersi). Islev, cunku modul yuklenirken DOM'a
// bakmak kirilgan olurdu.
function colab_gpu_bag() {
  const a = document.getElementById("colab-bag");
  return a ? a.href.replace("BASLA.ipynb", "BASLA_GPU.ipynb") : "";
}
const is = new Is(SUNUCU);
const $ = (id) => document.getElementById(id);

/* ÇEVİRİ (A72 ikinci tur).
 *
 * Bu dosyanın ekrana yazdığı metinler sayfanın HTML'inde durmuyor, burada
 * üretiliyor; `dil.js` onlara ulaşamaz. Bu yüzden her metin bir ANAHTARLA
 * yazılıyor: `T("anahtar", "Türkçesi")`.
 *
 * NEDEN TÜRKÇESİ DE BURADA DURUYOR: karşılığı olmayan bir anahtarda metin
 * SESSİZCE KAYBOLMASIN. Sözlükte yoksa Türkçesi görünür ve yanında
 * "(Türkçe)" yazar -- yani eksik çeviri boş bir kutu değil, görünür bir
 * eksiklik olur.
 *
 * DEĞERLER `{ad}` ile giriyor, `${}` ile değil: `${}` metni derleme
 * sırasında birleştirir, o zaman çevirmen için tek parça cümle kalmaz ve
 * İngilizcede kelime sırası değiştirilemezdi.
 */
function T(anahtar, tr, degerler) {
  let s = (window.OnkoDil && window.OnkoDil.metin)
    ? window.OnkoDil.metin(anahtar, tr) : tr;
  if (degerler) {
    for (const k of Object.keys(degerler)) {
      s = s.split("{" + k + "}").join(String(degerler[k]));
    }
  }
  return s;
}
const EN_COK_MOLEKUL = 1000;
const YOKLAMA_MS = 15000;     // 15 sn: Worker'in gunluk 100 bin istek butcesini yemesin
const YOKLAMA_EN_COK_MS = 120000;  // hicbir sey degismiyorsa 2 dakikaya kadar yavasla
const ISCI_CANLI_SN = 120;

let hedefler = [];
// Kullanicinin kendi ekledigi hedef (A57/6). Katalogdakilerle AYNI listeye
// girmiyor: `hedefler` sunucudan inen dogrulanmis katalog, bu ise yalnizca
// bu tarayici oturumunda yasayan bir tanim. Karistirilirsa "Ne olacak?"
// kutusu dogrulanmamis bir hedefi katalogdaymis gibi anlatirdi.
let ozel_hedef = null;
let adimlar = [];             // sade adim listesi (A33 adim 5 / A57)
let tahmin = null;            // olculen sure/eleme sabitleri (A57)
let testler_kaydi = null;     // "Gelismis" bolumunun secenek kaydi (A69)
let adim_kaydi = null;        // adim araligi secenekleri (A68)
let ek_kosum_kaydi = null;    // ek kosum (CNN yeniden skorlama, A70)
let ek_analiz_kaydi = null;   // ek analizler sekmesinin kaydi (A71)
// Kullanicinin "Ek analizler" sekmesinde yaptigi secimler. Anahtar =
// ek analizin adi, deger = calisma bicimi ("ayni" / "ayri").
const ek_analiz_secim = {};
let son_katalog = null;
let ornek_acik = false;          // A61/4: ekranda ORNEK bir kosum mu duruyor       // inen katalog dosyasinin tamami (A61: "Nasil calisiyor")
let son_sorunlar = [];        // atlanan satirlar, NEDENIYLE
let aktif = null;             // {kod, anahtar}
let zamanlayici = null;
let son_kunye = null;
let yoklama_ms = YOKLAMA_MS;
let son_imza = null;          // durum + ilerleme: degismediyse aralik buyur

function hata_goster(mesaj) {
  const k = $("hata");
  k.textContent = mesaj;
  k.classList.remove("gizli");
}
function hata_temizle() { $("hata").classList.add("gizli"); }

function anlasilir(e) {
  const m = String((e && e.message) || e);
  if (/uc yok|Failed to fetch|NetworkError|Load failed/i.test(m)) {
    return T("hata.sunucu-eski",
      "{m} — Sunucu bu özelliğe henüz geçmemiş (dağıtılmamış) ya da "
      + "ulaşılamıyor olabilir.", { m: m });
  }
  return m;
}

// --- hedefler --------------------------------------------------------------
async function hedefleri_yukle() {
  const y = await fetch("hesapla-hedefler.json");
  if (!y.ok) {
    throw new Error(T("hedef.liste-yuklenemedi",
      "Hedef listesi yüklenemedi."));
  }
  const d = await y.json();
  hedefler = d.hedefler;
  son_katalog = d;
  // A57: adim listesi ve olculen sabitler de ayni dosyadan geliyor. YOKSA
  // sayfa yine calisir, yalnizca "Ne olacak?" kutusu ve adim listesi
  // gorunmez -- eski bir dosyayla acilsa diye sessizce cokmuyoruz.
  adimlar = Array.isArray(d.adimlar) ? d.adimlar : [];
  tahmin = d.tahmin || null;
  // A69: "Gelismis" bolumunun secenekleri. Dosya eskiyse (alan yoksa)
  // bolum HIC cizilmez ve kapali kalir: yarim bir secim ekrani
  // gostermektense hic gostermemek dogru -- kullanici ayar yaptigini
  // sanip varsayilanla kosamaz.
  testler_kaydi = d.testler || null;
  testleri_kur(testler_kaydi);
  // A71: yan hedef taramasinin bu yolda ne YAPMADIGI. Kayit yoksa kutu
  // GORUNMUYOR: yarim bir uyari gostermektense hic gostermemek dogru,
  // ustelik eski betikle acilan sayfada yanlis cumle de yok artik.
  yan_gercegi_kur(Array.isArray(d.yan_hedef_notlari) ? d.yan_hedef_notlari : []);
  // A68: adim araligi. Kayit yoksa alan HIC gorunmuyor (A69'un kurali):
  // yarim bir secim ekrani, "ayarladim" sanip varsayilanla kosan bir
  // kullanici uretirdi.
  adim_kaydi = d.adim_araligi || null;
  adimlari_kur(adim_kaydi);
  // A70: ek skorlamalar. Kayit yoksa bolme de dugme de HIC gorunmez.
  ek_kosum_kaydi = d.ek_kosum || null;
  ek_skorlamalari_kur(ek_kosum_kaydi);
  // A71: "Ek analizler" sekmesi. Kayit yoksa sekme BOS bir aciklamayla
  // kaliyor -- uydurma secenek gostermektense bos durmasi dogru.
  ek_analiz_kaydi = d.ek_analizler || null;
  ek_analizleri_kur(ek_analiz_kaydi);
  const sec = $("hedef");
  for (const h of hedefler.filter((x) => x.rol === "ana")) {
    const o = document.createElement("option");
    o.value = h.anahtar;
    o.textContent = `${h.ad} — ${h.tam_ad}` + (h.uyari ? "  ⚠" : "")
      + (h.gbm_gerekceli ? ""
         : "  " + T("hedef.yontem-ornegi-kisa", "(yöntem örneği)"));
    sec.appendChild(o);
  }
  if (!sec.options.length) throw new Error("Hedef listesi bos geldi.");
  sec.value = d.varsayilan;
  // Varsayilan anahtar listede yoksa tarayici `value`yi bosa cevirir; o
  // zaman ilk secenege dus, yoksa hicbir hedef secili olmaz.
  if (!sec.value) sec.selectedIndex = 0;
  sec.addEventListener("change", () => { hedef_bilgisi(); ne_olacak_yenile(); });
  hedef_bilgisi();
  const yl = $("yan-liste");
  for (const h of hedefler.filter((x) => x.rol === "yan")) {
    const l = document.createElement("label");
    const c = document.createElement("input");
    c.type = "checkbox"; c.value = h.anahtar; c.className = "yan-kutu";
    l.append(c, " " + h.ad);
    yl.appendChild(l);
  }
}

// --- A69: GELISMIS AYARLAR (hangi testler kossun) --------------------------
//
// SECENEKLER SAYFAYA ELLE YAZILMIYOR. Kapi secenekleri, dokuz ADMET uc
// noktasi ve ilac benzerligi etiketleri `hesapla-hedefler.json` icindeki
// `testler` kaydindan geliyor; o kayit da `src/testler.py` uzerinden
// `admet_modelleri.HEDEFLER` ve `filtreler.kaynak_tablosu()`'ndan
// ureliyor. Kayda yeni bir test eklenince burada kendiliginden secenek
// olur -- sayfada ikinci bir liste olsaydi, yeni test sayfada hic
// gorunmezdi (A48'in dersi).
/* A72/2: bu TEK SATIR ayri bir islev, cunku dil degisince yenilenmesi
 * gerekiyor. `testleri_kur` yeniden cagrilamaz: o kapi radyolarini ve
 * ADMET kutularini da bastan yaratir, yani KULLANICININ SECIMINI
 * sessizce sifirlardi. */
function ib_kapsamini_yaz() {
  const o = $("ib-liste");
  if (!o || !testler_kaydi) return;
  const adlar = (testler_kaydi.ilac_benzerligi_etiketleri || [])
    .map((e) => String(e.ad || e.anahtar));
  o.textContent = adlar.length
    ? T("ayar.ilac-benzerligi-kapsam",
        "Kapsadıkları: {liste}. Hiçbiri eleme yapmaz; kapatmanın tek "
        + "kazancı daha sade bir tablodur.", { liste: adlar.join(", ") })
    : "";
}

function testleri_kur(kayit) {
  const bolum = $("gelismis-testler");
  if (!kayit) {
    // Eski bir JSON: bolumu HIC gosterme. Bos bir secim ekrani,
    // "ayarladim" sanip varsayilanla kosan bir kullanici uretirdi.
    bolum.classList.add("gizli");
    return;
  }
  bolum.classList.remove("gizli");

  // Kirmizi uyari: metni projenin kendi kaydindan.
  const u = kayit.uyari || {};
  const kutu = $("testler-uyari");
  kutu.textContent = "";
  // Metni HTML olarak basMIYORUZ (tests/test_is_kuyrugu.py bu dosyada o
  // ozelligin ADINI bile yasakliyor): metin projenin kendi kaydindan gelse
  // de HTML olarak basmak, yarin o metne bir `<` girdiginde sessiz bir
  // kirilma (ya da daha kotusu) demek olurdu. Dugum kurup textContent
  // yaziyoruz.
  const basl = document.createElement("p");
  const kalin = document.createElement("strong");
  kalin.textContent = "⚠ " + String(u.baslik || "");
  basl.appendChild(kalin);
  kutu.appendChild(basl);
  const ul = document.createElement("ul");
  for (const m of (u.maddeler || [])) {
    const li = document.createElement("li");
    li.textContent = String(m);
    ul.appendChild(li);
  }
  kutu.appendChild(ul);

  // Kapi secenekleri: radyo. Varsayilan = kayittaki varsayilan.
  const kl = $("kapi-liste");
  kl.textContent = "";
  const vars_kapi = (kayit.varsayilan && kayit.varsayilan.kapi) || "katalog";
  for (const k of (kayit.kapi_secenekleri || [])) {
    const sar = document.createElement("div");
    const l = document.createElement("label");
    const r = document.createElement("input");
    r.type = "radio"; r.name = "kapi"; r.value = k.anahtar;
    r.className = "kapi-radyo";
    if (k.anahtar === vars_kapi) r.checked = true;
    l.append(r, " " + String(k.ad || k.anahtar));
    sar.appendChild(l);
    const ne = document.createElement("p");
    ne.className = "ipucu";
    // Secenegin NE YAPTIGI ve SINIRI yan yana: sinir gizlenirse kullanici
    // "beyinle ilgili olmayan hedefte BBB kapisi" gibi bilimsel olarak
    // yanlis bir secimi farkinda olmadan yapar.
    ne.textContent = String(k.ne_yapar || "")
      + (k.sinir ? "  SINIR: " + String(k.sinir) : "");
    sar.appendChild(ne);
    kl.appendChild(sar);
  }

  // ADMET uc noktalari: kutu, hepsi SECILI (bugunku davranis).
  const al = $("admet-liste");
  al.textContent = "";
  for (const uc of (kayit.admet_uclari || [])) {
    const l = document.createElement("label");
    const c = document.createElement("input");
    c.type = "checkbox"; c.value = uc.anahtar; c.className = "admet-kutu";
    c.checked = true;
    if (uc.soru) l.title = String(uc.soru);
    l.append(c, " " + String(uc.kisa || uc.anahtar));
    al.appendChild(l);
  }

  // Ilac benzerligi: tek kutu, ama HANGI etiketler oldugu yaziyor.
  ib_kapsamini_yaz();
  $("ib-kutu").checked = (kayit.varsayilan
    && kayit.varsayilan.ilac_benzerligi) !== false;
  gelismis_rozeti_yenile();
}

// Sayfanin isle gonderecegi secim. Kayit yoksa `null` doner ve `testler`
// alani ise HIC konmaz -- eski bir sayfanin davranisi.
function testler_degeri() {
  if (!testler_kaydi) return null;
  const r = document.querySelector('input[name="kapi"]:checked');
  const hepsi = (testler_kaydi.admet_uclari || []).map((u) => u.anahtar);
  const secili = [...document.querySelectorAll(".admet-kutu:checked")]
    .map((c) => c.value);
  return {
    kapi: r ? r.value : "katalog",
    // HEPSI secili ise `null` gonderiliyor, liste degil: `null` "varsayilan"
    // demek ve yarin kayda yeni bir uc nokta eklenirse o is de yeni uc
    // noktayi kosturur. Liste gonderseydik, bugunku dokuzu sabitleyip
    // yarinki onuncuyu sessizce disarida birakirdi.
    admet: secili.length === hepsi.length ? null : secili,
    ilac_benzerligi: $("ib-kutu").checked,
  };
}

// Kapali bolumde unutulan ayar sessiz bir sonuc degisikligi olurdu:
// baslikta kac ayarin degistigi yaziyor (A69'dan cikan is (b)).
/** A68: "hangi adimdan baslasin, hangisinde bitsin" alani.
 *
 * Liste KAYITTAN kuruluyor (`adim_araligi.kayit()` -> sade_adimlar):
 * sayfaya tek bir asama adi ya da numarasi elle yazilmiyor.
 */
function adimlari_kur(kayit) {
  const alan = $("adim-alani");
  if (!alan) return;
  if (!kayit || !Array.isArray(kayit.adimlar) || !kayit.adimlar.length) {
    alan.classList.add("gizli");
    return;
  }
  alan.classList.remove("gizli");
  $("adim-not").textContent = [kayit.kurulum_notu, kayit.kendiliginden_notu]
    .filter(Boolean).join(" ");
  const basla = $("adim-basla");
  const bitir = $("adim-bitir");
  basla.textContent = "";
  bitir.textContent = "";
  // Baslangicta "kendiliginden" SECENEGI VAR ve VARSAYILAN odur: bugunku
  // davranis. Bir sayi secmek ELLE secim demek.
  const kend = document.createElement("option");
  kend.value = "";
  kend.textContent = T("ayar.kendiliginden", "Kendiliğinden (önerilen)");
  basla.appendChild(kend);
  for (const a of kayit.adimlar) {
    const o1 = document.createElement("option");
    o1.value = String(a.no);
    o1.textContent = `${a.no}. ${a.ad}`;
    basla.appendChild(o1);
    const o2 = document.createElement("option");
    o2.value = String(a.no);
    o2.textContent = `${a.no}. ${a.ad}`;
    bitir.appendChild(o2);
  }
  const vars_ = kayit.varsayilan || {};
  basla.value = (vars_.basla === null || vars_.basla === undefined)
    ? "" : String(vars_.basla);
  bitir.value = String(vars_.bitir != null ? vars_.bitir : kayit.son);
  adim_uyarisini_yenile();
}

/** Secilen aralik; kayit yoksa `null` (alan HIC gonderilmez). */
function adim_degeri() {
  if (!adim_kaydi) return null;
  const b = $("adim-basla").value;
  return {
    basla: b === "" ? null : Number(b),
    bitir: Number($("adim-bitir").value),
  };
}

/** İŞÇİNİN UYGULAYACAĞI aralık (ters aralık = varsayilan).
 *
 * `adim_degeri()` kullanicinin SECTIGINI doner ve ise o gider; isci bozuk
 * bir araligi reddedip varsayilana duser (`adim_araligi.dogrula`). Kutudaki
 * cumleler ve sure tahmini UYGULANACAK olani anlatmali, yoksa ters bir
 * aralik secen kullanici "5-7 kosmayacak" diye bir cumle okur -- oysa
 * kosum bastan sona yapilacaktir. Ters aralik KIRMIZI kutuda ayrica
 * soyleniyor; sessizce duzeltilmiyor.
 */
function adim_uygulanacak() {
  const a = adim_degeri();
  if (!a || !adim_kaydi) return a;
  if (a.basla !== null && a.bitir < a.basla) {
    const v = adim_kaydi.varsayilan || {};
    return {
      basla: v.basla === undefined ? null : v.basla,
      bitir: v.bitir != null ? v.bitir : adim_kaydi.son,
    };
  }
  return a;
}

/** Alanin kendi kirmizi uyarisi: SECERKEN gorunsun, basarken degil. */
function adim_uyarisini_yenile() {
  const kutu = $("adim-uyari");
  if (!kutu || !adim_kaydi) return;
  const a = adim_degeri();
  const satirlar = [];
  // Ters aralik: isci de reddediyor ama kullanici bunu SECERKEN gormeli.
  if (a.basla !== null && a.bitir < a.basla) {
    satirlar.push(T("adim.ters-aralik",
      "Bitiş, başlangıçtan küçük olamaz. Böyle bırakırsan aralık yok "
      + "sayılır ve koşum baştan sona yapılır."));
  }
  if (a.basla !== null && a.basla > adim_kaydi.ilk) {
    satirlar.push(String(adim_kaydi.elle_notu || ""));
  }
  // OLCULDU (25 Aralik 2026): baslangic "kendiliginden" birakilip bitis
  // erken bir adima cekilirse, sunucudaki devam paketi o adima kadar
  // bitmisse HICBIR adim kosmaz. Sayfa bunu BILEMEZ (devam paketi
  // sunucuda, sifreli); bu yuzden olasiligi SOYLUYOR, "kosacak" diye
  // guvence vermiyor.
  if (a.basla === null && a.bitir < adim_kaydi.son) {
    satirlar.push(T("adim.kendiliginden-erken-bitis",
      "Başlangıcı \u201Ckendiliğinden\u201D bıraktın: bu iş daha önce "
      + "yarım kaldıysa koşum kaldığı yerden sürer. O yer seçtiğin "
      + "bitişten ({bitir}. adım) ileriyse HİÇBİR adım koşmaz ve işçi "
      + "bunu sebebiyle söyler. Bu sayfa devam paketini göremez (o "
      + "sunucuda, şifreli), bu yüzden hangisi olacağını buradan "
      + "bilemiyoruz.", { bitir: a.bitir }));
  }
  if (a.bitir < adim_kaydi.son) {
    const kalan = adim_kaydi.adimlar.filter((x) => x.no > a.bitir)
      .map((x) => `${x.no}. ${x.ad}`);
    satirlar.push(T("adim.kosmayacaklar",
      "Bu koşumda şu adımlar HİÇ koşmayacak: {liste}. Son adım koşmazsa "
      + "sonuç sayfası da üretilmez: elindeki paket ham tabloları taşır.",
      { liste: kalan.join(", ") }));
  }
  kutu.textContent = "";
  if (!satirlar.length) { kutu.classList.add("gizli"); return; }
  kutu.classList.remove("gizli");
  for (const t of satirlar) {
    const pr = document.createElement("p");
    pr.textContent = "\u26A0 " + t;
    kutu.appendChild(pr);
  }
}

/** A70: "Ek skorlamalar" bolmesi — Tara sekmesinde, yan hedeflerin yaninda.
 *
 * ISARETLENEBILIR KUTU YOK, bilerek: CNN bu kosumda yapilmiyor, ana kosum
 * BITTIKTEN sonra GPU'lu bir ikinci kosumda yapiliyor. Kutu koysaydik
 * "basinca bu kosumda olacak" sanisi uretirdi; oysa olmayacak.
 */
function ek_skorlamalari_kur(kayit) {
  const bolme = $("ek-skorlama-bolme");
  if (!bolme) return;
  const ekler = kayit && kayit.ekler ? Object.entries(kayit.ekler) : [];
  if (!ekler.length) { bolme.classList.add("gizli"); return; }
  bolme.classList.remove("gizli");
  const liste = $("ek-skorlama-liste");
  liste.textContent = "";
  const nasil = document.createElement("p");
  nasil.className = "ipucu";
  nasil.textContent = String(kayit.nasil || "");
  liste.appendChild(nasil);
  for (const [, ek] of ekler) {
    const kutu = document.createElement("div");
    kutu.className = "kart uyari";
    const bas = document.createElement("p");
    const b = document.createElement("b");
    b.textContent = "\u26A0 " + String(ek.ad || "");
    bas.appendChild(b);
    kutu.appendChild(bas);
    for (const alan of ["ne_yapar", "neyi_degistirir", "gerekli", "bedel",
                        "olculmedi"]) {
      if (!ek[alan]) continue;
      const pr = document.createElement("p");
      pr.textContent = (alan === "gerekli" ? "Gerekiyor: " : "")
        + String(ek[alan]);
      kutu.appendChild(pr);
    }
    liste.appendChild(kutu);
  }
}

/** A71: "Ek analizler" sekmesini KAYITTAN kur.
 *
 * Elle liste yazilmiyor (A69'un yolu): yeni bir ek analiz
 * `src/ek_kosum.py`'deki kayda girince burada kendiliginden secenek olur.
 *
 * Yan hedef SECIMI burada YOK (kural i): o "Tara" sekmesinde yasiyor ve
 * iki kopya birbirinden ayrisirdi. Burada olan sey, her ek analizin
 * CALISMA BICIMI.
 */
function ek_analizleri_kur(kayit) {
  const kutu = $("ek-analiz-liste");
  if (!kutu) return;
  kutu.textContent = "";
  const ekler = kayit && kayit.ekler ? Object.entries(kayit.ekler) : [];
  if (!ekler.length) {
    const p = document.createElement("p");
    p.className = "ipucu";
    p.textContent = T("ek.kayit-yok",
      "Bu sayfanın kaydı yüklenmedi, ek analiz listesi gösterilemiyor. "
      + "(Uydurma bir liste göstermektense boş duruyor.)");
    kutu.appendChild(p);
    return;
  }
  for (const [anahtar, ek] of ekler) {
    const kart = document.createElement("div");
    kart.className = "kart";
    const bas = document.createElement("h3");
    bas.textContent = String(ek.ad || anahtar);
    kart.appendChild(bas);

    // Ortam ve siralama etkisi: iki satir, ikisi de karar icin gerekli.
    const ort = (kayit.ortamlar || {})[ek.ortam] || {};
    const bilgi = document.createElement("p");
    bilgi.textContent = T("ek.oturum", "Oturum: {ad}{defter} \u2014 {etki}", {
      ad: String(ek.ortam_adi || ort.ad || "?"),
      defter: ort.defter ? " (" + ort.defter + ")" : "",
      etki: ek.siralamayi_degistirir
        ? T("ek.siralamayi-degistirir", "SIRALAMAYI DEĞİŞTİRİR")
        : T("ek.siralamayi-degistirmez",
            "sıralamayı değiştirmez, yalnızca etiket ekler"),
    });
    kart.appendChild(bilgi);

    for (const alan of ["ne_yapar", "neyi_degistirir", "bedel", "olculmedi"]) {
      if (!ek[alan]) continue;
      const pr = document.createElement("p");
      pr.className = alan === "olculmedi" ? "sinir" : "";
      pr.textContent = String(ek[alan]);
      kart.appendChild(pr);
    }

    // CALISMA BICIMI. Tek bicim varsa secenek YOK: tek secenekli bir
    // radyo kullaniciya secim yaptigini sandirirdi.
    const bicimler = Array.isArray(ek.bicimler) ? ek.bicimler : [];
    if (bicimler.length > 1) {
      const fs = document.createElement("fieldset");
      const lg = document.createElement("legend");
      lg.textContent = T("ek.nasil-kossun", "Nasıl koşsun?");
      fs.appendChild(lg);
      bicimler.forEach((b, i) => {
        const bk = (kayit.bicimler || {})[b] || {};
        const lab = document.createElement("label");
        const inp = document.createElement("input");
        inp.type = "radio";
        inp.name = "ek-bicim-" + anahtar;
        inp.value = b;
        if (i === 0) { inp.checked = true; ek_analiz_secim[anahtar] = b; }
        inp.addEventListener("change", () => {
          ek_analiz_secim[anahtar] = b;
          ek_analiz_rozetini_yenile();
          ne_olacak_yenile();
        });
        lab.appendChild(inp);
        lab.appendChild(document.createTextNode(" " + String(bk.ad || b)));
        fs.appendChild(lab);
        const ac = document.createElement("p");
        ac.className = "ipucu";
        ac.textContent = String(bk.aciklama || "")
          + (ek[b === "ayni" ? "ayni_sebebi" : "ayri_sebebi"]
             ? " " + ek[b === "ayni" ? "ayni_sebebi" : "ayri_sebebi"] : "");
        fs.appendChild(ac);
      });
      kart.appendChild(fs);
    } else if (bicimler.length === 1) {
      const bk = (kayit.bicimler || {})[bicimler[0]] || {};
      const tek = document.createElement("p");
      tek.textContent = T("ek.tek-bicim",
        "Nasıl koşar: {ad} \u2014 başka seçenek yok. {sebep}", {
          ad: String(bk.ad || bicimler[0]),
          sebep: String(ek.ayri_sebebi || ek.ayni_sebebi || ""),
        });
      kart.appendChild(tek);
      ek_analiz_secim[anahtar] = bicimler[0];
    }
    kutu.appendChild(kart);
  }
  const not = $("ek-analiz-not");
  if (not) {
    not.textContent = T("ek.birlesme-notu",
      "Ayrı koşumda, aynı oturumu isteyen ek analizler tek koşumda "
      + "birleşir. İşlemci işi GPU'lu oturumda koşmaz: ücretsiz GPU "
      + "kotası boşa gitmesin diye.");
  }
  ek_analiz_rozetini_yenile();
}

/** Sekme başlığındaki "N ayar değişti" işareti (A71 kural ii).
 *
 * Gizli kalan bir ayar sonucu SESSIZCE degistiremez (A33). Bu yuzden
 * sekmede varsayilandan farkli bir sey varsa hem sekme BASLIGINDA hem de
 * "5. Ne olacak?" kutusunda goruniyor -- "Sifreli gonder"e basilan yerde.
 */
function ek_analiz_degisenler() {
  const ekler = ek_analiz_kaydi && ek_analiz_kaydi.ekler
    ? ek_analiz_kaydi.ekler : {};
  const liste = [];
  for (const [anahtar, ek] of Object.entries(ekler)) {
    const bicimler = Array.isArray(ek.bicimler) ? ek.bicimler : [];
    if (bicimler.length < 2) continue;          // secenek yoksa degisemez
    const secili = ek_analiz_secim[anahtar];
    if (secili && secili !== bicimler[0]) {
      const bk = (ek_analiz_kaydi.bicimler || {})[secili] || {};
      liste.push(String(ek.ad || anahtar) + ": " + String(bk.ad || secili));
    }
  }
  return liste;
}

function ek_analiz_rozetini_yenile() {
  const n = ek_analiz_degisenler().length;
  try {
    if (window.OnkoSekme && window.OnkoSekme.rozet) {
      window.OnkoSekme.rozet("ana",
        n ? T("rozet.ayar-degisti", "{n} ayar değişti", { n: n }) : "",
        "Ek analizler");
    }
  } catch { /* rozet gosterilemezse sayfa yine calisir */ }
}

/** "Gelismis" sekmesinde varsayilandan FARKLI olan ayarlar, ADLARIYLA.
 *
 *  A71 kural (ii): eskiden burada yalnizca bir SAYI uretiliyordu ("3 ayar
 *  degistirildi") ve o sayi yalnizca kutunun kendi basliginda duruyordu.
 *  Kutu artik ayri bir SEKMEDE, yani "Sifreli gonder" dugmesine basan
 *  kisi onu hic gormeyebilir. Bu yuzden liste adlarla donuyor: hem sekme
 *  rozeti hem "Ne olacak?" kutusu ayni kaynaktan okuyor. */
function gelismis_degisenler() {
  const liste = [];
  const t = testler_degeri();
  const a = adim_degeri();
  if (t) {
    const vars_ = testler_kaydi.varsayilan || {};
    if (t.kapi !== (vars_.kapi || "katalog")) {
      const k = (testler_kaydi.kapilar || []).find(x => x.anahtar === t.kapi);
      liste.push(T("ozet.kapi", "ön eleme kapısı: {ad}",
        { ad: (k && k.ad) || t.kapi }));
    }
    if (t.admet !== null) {
      liste.push(T("ozet.admet",
        "ADMET ölçümleri: {n} tanesi açık (varsayılan: hepsi)",
        { n: t.admet.length }));
    }
    if (t.ilac_benzerligi !== (vars_.ilac_benzerligi !== false)) {
      liste.push(T("ozet.ilac-benzerligi",
        "ilaç benzerliği etiketleri: {durum}", {
          durum: t.ilac_benzerligi ? T("ozet.acik", "açık")
                                   : T("ozet.kapali", "KAPALI"),
        }));
    }
  }
  // A68: adim araligi da bir AYAR. Listeye girmeseydi, baska bir sekmede
  // unutulan bir aralik sessizce yarim bir kosum uretirdi.
  if (a) {
    const av = adim_kaydi.varsayilan || {};
    const ad = (no) => {
      const x = (adim_kaydi.adimlar || []).find(y => y.no === no);
      return x ? (no + ". " + x.ad) : String(no);
    };
    if (a.basla !== (av.basla === undefined ? null : av.basla)) {
      liste.push(T("ozet.baslangic-adimi", "başlangıç adımı: {ad}", {
        ad: a.basla == null
          ? T("ozet.kaldigi-yerden", "kaldığı yerden") : ad(a.basla),
      }));
    }
    if (a.bitir !== (av.bitir != null ? av.bitir : adim_kaydi.son)) {
      liste.push(T("ozet.bitis-adimi", "bitiş adımı: {ad}",
        { ad: ad(a.bitir) }));
    }
  }
  return liste;
}

function gelismis_rozeti_yenile() {
  const rozet = $("gelismis-rozet");
  const n = gelismis_degisenler().length;
  // Kutunun KENDI basligindaki isaret duruyor (sekmeyi acan kisi icin),
  // ama asil gorunurluk sekme rozetinde ve "Ne olacak?" kutusunda.
  if (rozet) {
    if (!n) { rozet.classList.add("gizli"); rozet.textContent = ""; }
    else {
      rozet.classList.remove("gizli");
      rozet.textContent = n === 1
        ? T("rozet.bir-ayar-degistirildi", "1 ayar değiştirildi")
        : T("rozet.ayar-degistirildi", "{n} ayar değiştirildi", { n: n });
    }
  }
  try {
    if (window.OnkoSekme && window.OnkoSekme.rozet) {
      window.OnkoSekme.rozet("ana",
        n ? T("rozet.ayar-degisti", "{n} ayar değişti", { n: n }) : "",
        "Gelişmiş");
    }
  } catch { /* rozet gosterilemezse sayfa yine calisir */ }
}

function secili_hedef() {
  return secili_hedefi_kur($("hedef").value, hedefler, ozel_hedef);
}

function hedef_bilgisi() {
  const h = secili_hedef();
  // Eslesme YOKSA (liste bos geldi ya da varsayilan anahtar katalogda yok)
  // eskiden burada `h.gbm_gerekceli` ile COKUYORDU ve sayfa sessizce yarim
  // kaliyordu: hedef secici gorunur, ama hicbir dugme calismazdi.
  if (!h) {
    $("hedef-bilgi").textContent = "";
    // Metni de SIL: yalnizca gizlemek, onceki hedefin uyarisini sayfada
    // birakiyordu (25 Aralik 2026'da olculdu: ca9 secilip sonra eslesmeyen
    // bir deger gelince kutuda hala ca9'un metal uyarisi duruyordu).
    // Gizli metin bugun gorunmuyor, ama kutuyu acan herhangi bir yol onu
    // YANLIS hedefin uyarisi olarak gosterirdi.
    $("hedef-uyari").textContent = "";
    $("hedef-uyari").classList.add("gizli");
    return;
  }
  $("hedef-bilgi").textContent = h.gbm_gerekceli
    ? T("hedef.gbm-rolu", "Glioblastomadaki rolü: {rol}", { rol: h.gbm_rolu })
    : h.ozel
      ? T("hedef.ozel-gerekcesiz",
          "Bu hedefi sen ekledin; glioblastomadaki rolü için kaynaklı bir "
          + "gerekçe girilmedi. Rapor bunu böyle yazar.")
      : T("hedef.yontem-ornegi",
          "Bu hedefin glioblastomadaki rolü kaynaklı olarak gösterilemedi; "
          + "katalogda bir yöntem örneği olarak duruyor.");
  const u = $("hedef-uyari");
  u.textContent = h.uyari;
  u.classList.toggle("gizli", !h.uyari);
}

function ozel_formu_oku() {
  return ozel_hedefi_oku({
    ad: $("oh-ad").value, chembl_id: $("oh-chembl").value,
    pdb_id: $("oh-pdb").value, gen: $("oh-gen").value,
    tam_ad: $("oh-tam").value, cns: $("oh-cns").checked,
    gbm_rolu: $("oh-rol").value, gbm_kaynak: $("oh-kaynak").value,
    ligand_resname: $("oh-resname").value, zincir: $("oh-zincir").value,
    kontrol_adi: $("oh-ref-ad").value, kontrol_smiles: $("oh-ref-smiles").value,
    kontrol_chembl: $("oh-ref-chembl").value,
  });
}

function ozel_durum(metin, iyi) {
  const k = $("oh-durum");
  k.textContent = metin;
  k.classList.remove("gizli");
  k.classList.toggle("tamam", !!iyi);
  k.classList.toggle("uyari", !iyi);
}

function ozel_hedefi_ekle() {
  const { hatalar, anahtar, alanlar } = ozel_formu_oku();
  if (hatalar.length) {
    ozel_durum(T("ozelhedef.eklenmedi", "Eklenmedi. {hatalar}",
      { hatalar: hatalar.join(" ") }), false);
    return;
  }
  // Katalogda ayni anahtar varsa USTUNE YAZMA: kullanici katalogdaki
  // dogrulanmis bir hedefi farkinda olmadan kendi tanimiyla degistirirdi.
  if (hedefler.some((x) => x.anahtar === anahtar)) {
    ozel_durum(T("ozelhedef.cakisma",
      "Eklenmedi: “{ad}” adı katalogdaki bir hedefle çakışıyor. "
      + "Katalogdaki doğrulanmış tanımın üstüne yazılmaz; başka bir kısa "
      + "ad seç.", { ad: anahtar }), false);
    return;
  }
  ozel_hedef = { anahtar, alanlar };
  const sec = $("hedef");
  for (const o of [...sec.options]) if (o.dataset.ozel) o.remove();
  const o = document.createElement("option");
  o.value = anahtar;
  o.dataset.ozel = "1";
  o.textContent = T("ozelhedef.secenek",
    "{ad} — kendi eklediğin hedef (doğrulanmamış)", { ad: alanlar.ad });
  sec.appendChild(o);
  sec.value = anahtar;
  hedef_bilgisi();
  ne_olacak_yenile();
  $("oh-sil").classList.remove("gizli");
  ozel_durum(T("ozelhedef.eklendi",
    "“{ad}” eklendi ve seçildi ({chembl}, PDB {pdb}, {kapi}). Biçim "
    + "denetimini geçti; kimliklerin GERÇEKTEN var olup olmadığına ve "
    + "yerleştirme yönteminin doğrulanıp doğrulanmadığına işçi bakar — bu "
    + "adımlar koşum başlayınca yapılır, burada değil.", {
      ad: alanlar.ad, chembl: alanlar.chembl_id, pdb: alanlar.pdb_id,
      kapi: alanlar.cns
        ? T("ozelhedef.kapi-bbb", "kan-beyin bariyeri kapısı")
        : T("ozelhedef.kapi-ilac", "ilaç benzerliği kapısı"),
    }), true);
}

function ozel_hedefi_kaldir() {
  ozel_hedef = null;
  const sec = $("hedef");
  for (const o of [...sec.options]) if (o.dataset.ozel) o.remove();
  if (!sec.value) sec.selectedIndex = 0;
  hedef_bilgisi();
  ne_olacak_yenile();
  $("oh-sil").classList.add("gizli");
  ozel_durum(T("ozelhedef.kaldirildi",
    "Eklediğin hedef kaldırıldı; katalogdaki hedefe dönüldü."), true);
}

// --- molekul girdisi -------------------------------------------------------

export function molekulleri_ayikla(metin) {
  const ligandlar = [];
  const sorunlar = [];
  metin.split(/\r?\n/).forEach((satir, i) => {
    const s = satir.trim();
    if (!s || s.startsWith("#")) return;
    const parca = s.split(/\s+/);
    const smiles = parca[0];
    // Ad: kalan metin; kontrol karakterleri ve cok uzun adlar kirpilir.
    const ad = (parca.slice(1).join(" ").replace(/[\u0000-\u001f]/g, "").slice(0, 64)) || `mol_${ligandlar.length + 1}`;
    if (smiles.length > 500 || !SMILES_KARAKTER.test(smiles)) {
      sorunlar.push(T("molekul.gecersiz-satir",
        "Satır {no}: SMILES biçimi geçersiz görünüyor.", { no: i + 1 }));
      return;
    }
    ligandlar.push({ ad, smiles });
  });
  return { ligandlar, sorunlar };
}

function sayac_guncelle() {
  const { ligandlar, sorunlar } = molekulleri_ayikla($("molekuller").value);
  let m = T("molekul.sayac",
    "{n} molekül. En fazla {ust}. # ile başlayan satırlar atlanır.",
    { n: ligandlar.length, ust: EN_COK_MOLEKUL });
  if (ligandlar.length > EN_COK_MOLEKUL) {
    m += " " + T("molekul.sinir-asildi", "SINIR AŞILDI.");
  }
  if (sorunlar.length) {
    m += " " + T("molekul.hatali-satir",
      "{n} satır biçim hatalı — aşağıda tek tek yazılı.",
      { n: sorunlar.length });
  }
  $("molekul-sayac").textContent = m;
  sorunlari_goster(sorunlar);
  ne_olacak_yenile();
}

// A57 madde 1: "Gecersiz satirlarin NEDENI gosterilsin". Eskiden yalnizca
// ILKI goruluyordu ve sayfa "3 satir bicim hatali" deyip biraktigi icin
// kullanici hangi satirlari duzeltecegini bilmiyordu.
function sorunlari_goster(sorunlar) {
  son_sorunlar = sorunlar;
  const kutu = $("sorun-kutu");
  const liste = $("sorun-liste");
  liste.textContent = "";
  if (!sorunlar.length) { kutu.classList.add("gizli"); return; }
  $("sorun-basligi").textContent = T("molekul.atlanan-baslik",
    "{n} satır atlandı — neden? (aç)", { n: sorunlar.length });
  for (const t of sorunlar.slice(0, 200)) {
    const li = document.createElement("li");
    li.textContent = t;
    liste.appendChild(li);
  }
  if (sorunlar.length > 200) {
    const li = document.createElement("li");
    li.textContent = T("molekul.atlanan-devami",
      "… ve {n} satır daha (ilk 200'ü gösteriliyor).",
      { n: sorunlar.length - 200 });
    liste.appendChild(li);
  }
  kutu.classList.remove("gizli");
}

// --- dosyadan yukleme ------------------------------------------------------
async function dosya_secildi(olay) {
  const dosya = olay.target.files && olay.target.files[0];
  if (!dosya) return;
  const d = $("dosya-durum");
  d.textContent = T("dosya.okunuyor", "\"{ad}\" okunuyor…",
    { ad: dosya.name });
  try {
    const { metin, sayi, not } = await dosyayi_oku(dosya);
    if (!sayi) {
      d.textContent = T("dosya.molekul-yok",
        "\"{ad}\" okundu ama hiç molekül çıkmadı. {not}",
        { ad: dosya.name, not: not });
      return;
    }
    $("molekuller").value = metin;
    sayac_guncelle();
    d.textContent = T("dosya.okundu",
      "\"{ad}\": {sayi} molekül okundu ve aşağıdaki kutuya yazıldı. {not} "
      + "Dosyanın kendisi hiçbir yere gitmedi.",
      { ad: dosya.name, sayi: sayi, not: not })
      + (sayi > EN_COK_MOLEKUL
        ? " " + T("dosya.sinir-uyarisi",
            "DİKKAT: üst sınır {ust}; fazlasını kutudan silmen gerekiyor.",
            { ust: EN_COK_MOLEKUL })
        : "");
  } catch (e) {
    d.textContent = T("dosya.okunamadi", "\"{ad}\" okunamadı: {hata}",
      { ad: dosya.name, hata: (e && e.message) || e });
  }
}

// --- hazir deneme kutuphanesi ----------------------------------------------
async function ornegi_kullan() {
  const n = $("ornek").value;
  const d = $("dosya-durum");
  if (!n) {
    d.textContent = T("kutuphane.buyukluk-sec",
      "Önce listeden bir büyüklük seç.");
    return;
  }
  d.textContent = T("kutuphane.indiriliyor",
    "{n} moleküllük deneme kütüphanesi indiriliyor…", { n: n });
  try {
    // Ayni siteden duran sabit bir dosya; anahtar ya da molekul BU ADRESE
    // GITMIYOR, yalnizca geliyor.
    const y = await fetch(`ornek_kutuphaneler/deneme_${n}_molekul.csv`);
    if (!y.ok) {
      throw new Error(T("kutuphane.alinamadi",
        "Dosya alınamadı (HTTP {kod}).", { kod: y.status }));
    }
    const { kayitlar, not } = csv_oku(await y.text());
    if (!kayitlar.length) throw new Error(not);
    $("molekuller").value = kayitlar
      .map((k) => (k.ad ? `${k.smiles} ${k.ad}` : k.smiles)).join("\n");
    sayac_guncelle();
    d.textContent = T("kutuphane.yuklendi",
      "Hazır kütüphane yüklendi: {n} molekül (CMNPD, CC BY-NC-SA 4.0 — "
      + "ticari kullanım yasak). Bunlar bir sonuç değil, deneme verisidir.",
      { n: kayitlar.length });
  } catch (e) {
    d.textContent = T("kutuphane.yuklenemedi",
      "Hazır kütüphane yüklenemedi: {hata}", { hata: anlasilir(e) });
  }
}

// --- "Ne olacak?" kutusu (A33 adim 3 / A57) --------------------------------
function kip_hizli_mi() {
  const r = document.querySelector('input[name="kip"]:checked');
  return !r || r.value !== "tam";
}

function sure_cumlesi(gecen) {
  if (!tahmin || !tahmin.yerlestirme_sn_ligand) {
    return T("sure.olcum-yok",
    "**Tahmini süre:** ölçüm yok, bu yüzden süre yazmıyoruz.");
  }
  // A68: sure tahmini SECILEN ARALIGA gore. Elimizdeki tek olculmus sayi
  // yerlestirme adiminin ligand basina suresi; aralik o adimi KAPSAMIYORSA
  // o sayiyi yazmak duz yanlis olurdu (kullanici saatler bekleyecegini
  // sanirdi). Oteki adimlarin suresi hic olculmedi, o yuzden sayi
  // vermiyoruz -- "kisa surer" diye bir tahmin de uydurmuyoruz.
  const _a = adim_uygulanacak();
  if (_a && adim_kaydi) {
    const yer = (adim_kaydi.adimlar || []).find(
      (x) => String(x.kisa) === "Yerleştirme");
    if (yer) {
      const bas = _a.basla === null ? adim_kaydi.ilk : _a.basla;
      if (yer.no < bas || yer.no > _a.bitir) {
        return T("sure.aralik-disi",
          "**Tahmini süre:** seçtiğin aralık **{no}. {ad}** adımını "
          + "kapsamıyor. Elimizdeki tek ölçüm o adıma ait; öteki "
          + "adımların süresi hiç ölçülmedi, bu yüzden sayı vermiyoruz. "
          + "Koşum yerleştirmeli bir koşumdan kısa sürer, ama ne kadar "
          + "kısa olduğunu bilmiyoruz.", { no: yer.no, ad: yer.ad });
      }
    }
  }
  if (kip_hizli_mi()) {
    return T("sure.prova-olculmedi",
      "**Tahmini süre:** prova (hızlı) ayarında yerleştirmenin ne kadar "
      + "sürdüğü **hiç ölçülmedi**, bu yüzden sayı vermiyoruz. Elimizdeki "
      + "tek ölçüm tam ayara ait. Prova tam koşumdan kısadır, ama ne kadar "
      + "kısa olduğunu bilmiyoruz.");
  }
  const sn = gecen * tahmin.yerlestirme_sn_ligand;
  const dk = Math.round(sn / 60);
  const metin = dk >= 120 ? `~${(dk / 60).toFixed(1)} saat` : `~${dk} dakika`;
  return T("sure.tahmin",
    "**Tahmini süre:** yerleştirme adımı {metin} sürebilir ({gecen} "
    + "molekül × ligand başına {sn} s). Öteki adımlar bunun üstüne biner. "
    + "**Bu sayı başka bir makinede ölçüldü** — {olcum} Colab'ın sana "
    + "vereceği makine daha hızlı ya da daha yavaş olabilir.",
    { metin: metin, gecen: gecen, sn: tahmin.yerlestirme_sn_ligand,
      olcum: tahmin.yerlestirme_olcum_notu });
}

// Metinler **kalin** isaretiyle yaziliyor; bu fonksiyon onlari DOM
// dugumune ceviriyor. NEDEN boyle: bu sayfada sifreleme anahtari duruyor,
// bu yuzden ekrana yazilan her metin textContent ile yaziliyor; HTML
// dizesini dogrudan DOM'a yazan yollar bu dosyada bilerek HIC gecmiyor
// (tests/test_is_kuyrugu.py bunu denetliyor, bu satir dahil).
// HTML dizesi kurup kacirmak da ise yarardi, ama o zaman "kacirmayi
// unutmak" diye bir hata turu dogardi; boyle oyle bir hata YOK.
function kalinli_paragraf(metin) {
  // YALNIZCA ** taniniyor. Tek yildiz (italik) BILEREK yok: iki ayri isaret
  // olsaydi biri unutulup ekranda ham yildiz gorunurdu -- bir kez goruldu.
  const el = document.createElement("p");
  String(metin).split("**").forEach((parca, i) => {
    if (!parca) return;
    if (i % 2) {
      const b = document.createElement("b");
      b.textContent = parca;
      el.appendChild(b);
    } else {
      el.appendChild(document.createTextNode(parca));
    }
  });
  return el;
}

function ne_olacak_yenile() {
  const kutu = $("ne-olacak");
  if (!kutu) return;
  // Baslik disindaki her sey yeniden yaziliyor.
  while (kutu.children.length > 1) kutu.removeChild(kutu.lastChild);
  const h = secili_hedef();
  const { ligandlar } = molekulleri_ayikla($("molekuller").value);
  const n = ligandlar.length;
  const parca = [];

  if (!n) {
    parca.push(T("neolacak.molekul-yok",
      "**Henüz molekül girmedin.** Molekülleri girince burada bu koşumun "
      + "kaç molekülle, hangi kapıyla ve yaklaşık ne kadar süreceği "
      + "yazacak."));
  }

  // A69: kullanici kapiyi DEGISTIRMIS olabilir. Kutu, katalogtaki kapiyi
  // degil UYGULANACAK kapiyi anlatmali; yoksa kapiyi kapatmis bir
  // kullanici "BBB kapisi calisacak" yazan bir kutu okur.
  const t_secim = testler_degeri();
  const kapi_secimi = (t_secim && t_secim.kapi) || "katalog";
  const uygulanan_kapi = kapi_secimi !== "katalog" ? kapi_secimi
    : (h && h.kapi_modu === "bbb" ? "bbb" : "ilac_benzeri");

  // 0) Varsayilandan ayrilan ayarlar EN USTTE: basmadan once okunacak
  // kutunun ilk cumlesi, degistirilen ayar olmasi.
  // Kapi secenegin kaydi: metinleri (ne_yapar, sinir) TEK YERDEN, iki ayri
  // paragrafa ELLE yazmadan aliyoruz. Tarayicida olculdu (25 Aralik 2026):
  // once iki paragraf da ayni seyi soyluyordu ("Elenmemis olmak 'uygun'
  // demek degildir" cumlesi kutuda IKI KEZ cikiyordu).
  const kapi_sec_kaydi = (testler_kaydi && kapi_secimi !== "katalog")
    ? ((testler_kaydi.kapi_secenekleri || [])
        .find((k) => k.anahtar === kapi_secimi) || {})
    : null;
  if (kapi_sec_kaydi) {
    // Hedef SECILMISSE sonucu asagidaki "Hangi kapi calisacak" paragrafi
    // anlatiyor; burada yalnizca NEYIN degistigi yaziyor. Hedef yoksa o
    // paragraf hic basilmiyor, o yuzden ayrintiyi buraya koyuyoruz.
    parca.push(T("neolacak.kapi-elle",
      "**Ön eleme kapısını ELLE DEĞİŞTİRDİN:** {ad} (hedefin katalogtaki "
      + "kapısı uygulanmayacak).{ek} Farklı kapıyla yapılmış iki koşumun "
      + "sıraları **birbiriyle kıyaslanamaz**.",
      { ad: String(kapi_sec_kaydi.ad || kapi_secimi),
        ek: (h ? "" : " " + String(kapi_sec_kaydi.ne_yapar || "")
             + (kapi_sec_kaydi.sinir
                ? " " + T("neolacak.sinir", "**Sınır:** {s}",
                          { s: String(kapi_sec_kaydi.sinir) })
                : "")) }));
  }
  // A68: varsayilandan ayrilan ADIM ARALIGI. Kapi/ADMET satirlariyla ayni
  // yerde: basmadan once okunacak kutunun basinda, degistirilen ayarlar.
  const a_secim = adim_uygulanacak();
  if (a_secim && adim_kaydi) {
    const av = adim_kaydi.varsayilan || {};
    const ad_of = (no) => {
      const x = (adim_kaydi.adimlar || []).find((y) => y.no === no);
      return x ? `${x.no}. ${x.ad}` : String(no);
    };
    if (a_secim.basla !== (av.basla === undefined ? null : av.basla)
        && a_secim.basla !== null) {
      const atlanan = (adim_kaydi.adimlar || [])
        .filter((x) => x.no < a_secim.basla).map((x) => ad_of(x.no));
      parca.push(T("neolacak.basla-elle",
        "**Koşum ELLE {adim} adımından başlayacak:** {atlanan}O adımların "
        + "çıktısı bu çalışma ağacında yoksa koşum **hiç başlamadan** "
        + "reddedilir ve hangi dosyanın eksik olduğu yazılır.",
        { adim: ad_of(a_secim.basla),
          atlanan: (atlanan.length
            ? T("neolacak.atlanan", "{liste} bu koşumda KOŞMAYACAK. ",
                { liste: atlanan.join(", ") })
            : "") }));
    }
    if (a_secim.bitir < (av.bitir != null ? av.bitir : adim_kaydi.son)) {
      const kalan = (adim_kaydi.adimlar || [])
        .filter((x) => x.no > a_secim.bitir).map((x) => ad_of(x.no));
      parca.push(T("neolacak.bitir-elle",
        "**Koşum {adim} adımından sonra duracak:** {kalan} hiç "
        + "koşmayacak. **Sonuç sayfası üretilmeyecek** (onu son adım "
        + "yazıyor); elindeki paket ham tabloları taşır.",
        { adim: ad_of(a_secim.bitir), kalan: kalan.join(", ") }));
    }
  }
  if (t_secim && t_secim.admet !== null) {
    const hepsi = (testler_kaydi.admet_uclari || []);
    const kapali = hepsi.filter((u) => !t_secim.admet.includes(u.anahtar))
      .map((u) => String(u.kisa));
    if (kapali.length) {
      parca.push(T("neolacak.admet-kapali",
        "**Kapattığın ADMET ölçümleri:** {liste}. Bu uç noktalarda sonuç "
        + "**“uyarı yok” demez, “bakılmadı” der**; sıralama değişmez, "
        + "yalnızca bu bilgi tabloda olmaz.",
        { liste: kapali.join(", ") }));
    }
  }
  if (t_secim && !t_secim.ilac_benzerligi) {
    parca.push(T("neolacak.ilac-benzerligi-kapali",
      "**İlaç benzerliği etiketleri kapalı:** Ghose, Muegge, PAINS, Brenk, "
      + "NIH, SA ve NP hesaplanmayacak. Hiçbiri zaten eleme yapmıyordu; "
      + "tabloda bu etiketler **“KAPATILDI”** diye görünecek."));
  }

  // 1) Kapi: hangisi, NEDEN, ve olculen gecme orani.
  if (h && uygulanan_kapi === "yok") {
    // Metin KAYITTAN (testler.KAPI_SECENEKLERI): sayfaya elle yazilsaydi
    // ayni cumlenin ikinci bir kopyasi olurdu.
    const _k = kapi_sec_kaydi || {};
    // "Elenmemis olmak 'uygun' demek degildir" cumlesi KAYITTAKI ne_yapar
    // metninin icinde zaten var; buraya bir daha yazmiyoruz. (Tarayicida
    // olculdu: yaziliyken kutuda ayni cumle iki kez cikiyordu.)
    parca.push(T("neolacak.kapi-yok",
      "**Hangi kapı çalışacak:** HİÇBİRİ — kapıyı kapattın. {ne}{sinir}",
      { ne: String(_k.ne_yapar
             || T("neolacak.kapi-yok-varsayilan",
                  "Ön elemede hiçbir molekül elenmez; elenmemiş olmak "
                  + "“uygun” demek değildir.")),
        sinir: (_k.sinir
          ? " " + T("neolacak.sinir", "**Sınır:** {s}",
                    { s: String(_k.sinir) })
          : "") }));
  } else if (h) {
    const oran = (tahmin && tahmin.kapi_gecme_orani) || {};
    let kapi;
    if (uygulanan_kapi === "bbb") {
      kapi = T("neolacak.kapi-bbb",
        "**Hangi kapı çalışacak:** kan-beyin bariyeri kapısı. **{hedef}** "
        + "beyinle ilgili bir hedef olduğu için moleküllerin kan-beyin "
        + "bariyerini geçip geçemediğine bakılacak; geçemeyenler elenir. "
        + "Ölçülen kütüphanede bu kapıdan moleküllerin yaklaşık "
        + "**%{oran}**'ü geçiyor.",
        { hedef: h.ad, oran: oran.bbb ?? "?" });
    } else {
      kapi = T("neolacak.kapi-ilac",
        "**Hangi kapı çalışacak:** ilaç-benzerliği kapısı (Lipinski + "
        + "Veber). **{hedef}** için kan-beyin bariyeri elemesi UYGULANMAZ "
        + "— beyne geçmeyen bir molekül bu hedef için kusurlu değildir. "
        + "Onun yerine ağızdan alınan ilaçlara benzerlik aranıyor; ölçülen "
        + "kütüphanede Lipinski'den **%{lip}**, Veber'den **%{veb}** "
        + "geçiyor.",
        { hedef: h.ad, lip: oran.lipinski ?? "?", veb: oran.veber ?? "?" });
    }
    kapi += " " + T("neolacak.kapi-neden", "**Neden bu kapı:** {g}",
                    { g: h.kapi_gerekcesi });
    if (h.kapi_kaynagi) {
      kapi += " " + T("neolacak.kapi-kaynak", "**Kaynak:** {k}",
                      { k: h.kapi_kaynagi });
    }
    parca.push(kapi);
  }

  // 2) Kac molekul elenebilir, kac tanesi yerlestirmeye gider.
  if (n && h) {
    const oran = (tahmin && tahmin.kapi_gecme_orani) || {};
    const yuzde = uygulanan_kapi === "yok" ? 100
      : (uygulanan_kapi === "bbb" ? oran.bbb : oran.lipinski);
    const gecen = yuzde ? Math.max(1, Math.round((n * yuzde) / 100)) : n;
    if (uygulanan_kapi === "yok") {
      // Kapi kapaliyken "orana gore su kadari gecer" demek YANLIS olurdu:
      // bir oran uygulanmiyor, hepsi geciyor.
      parca.push(T("neolacak.sayim-kapisiz",
        "**Kaç molekülle başlıyorsun:** {n}. Kapı kapalı olduğu için "
        + "**{n} molekülün tamamı** yerleştirmeye girer; ön elemede "
        + "hiçbiri düşmez.", { n: n }));
    } else {
      parca.push(T("neolacak.sayim",
        "**Kaç molekülle başlıyorsun:** {n}. Ölçülen orana göre kapıdan "
        + "kabaca **{gecen}** tanesi geçer, **{elenen}** tanesi burada "
        + "elenir. Bu bir **tahmin**: senin moleküllerin ölçülen "
        + "kütüphaneden farklı davranabilir. Kapıdan geçenlerin **hepsi** "
        + "yerleştirilir — bu yolda üst dilim seçilmez, çünkü burada "
        + "istenen eleme değil kontroldür.",
        { n: n, gecen: gecen, elenen: n - gecen }));
    }
    parca.push(sure_cumlesi(gecen));
  } else if (h) {
    parca.push(sure_cumlesi(0));
  }

  // 3) Hicbir molekulu KAYBETMEYEN olcumler.
  // A69 / tarayicida olculdu: etiketler KAPATILMISKEN bu cumle yine
  // "hesaplanir" diyordu, yani bir ustteki paragrafi YALANLIYORDU. Artik
  // secimi yansitiyor ve adlar KAYITTAN geliyor (elle yazilan ikinci bir
  // kopya degil).
  if (t_secim && !t_secim.ilac_benzerligi) {
    parca.push(T("neolacak.kayipsiz-kapali",
      "**Hiçbir molekülü kaybetmeyen ölçümler:** bu koşumda **KAPATILDI** "
      + "— yukarıda saydığın etiketler hesaplanmayacak. Kapalı olmaları "
      + "hiçbir molekülü elemez, yalnızca sonuç tablosunda o sütunlar "
      + "**“KAPATILDI”** yazar."));
  } else {
    const _etik = (testler_kaydi && testler_kaydi.ilac_benzerligi_etiketleri)
      ? testler_kaydi.ilac_benzerligi_etiketleri.map((e) => String(e.ad))
      : [];
    parca.push(T("neolacak.kayipsiz",
      "**Hiçbir molekülü kaybetmeyen ölçümler:** {liste} her molekül için "
      + "hesaplanır ama **eleme yapmaz**: yalnızca sonuç tablosunda "
      + "etiket olarak görünür, kararı sen verirsin.",
      { liste: (_etik.length
          ? T("neolacak.kayipsiz-liste", "{e} ve QED",
              { e: _etik.join(", ") })
          : T("neolacak.kayipsiz-varsayilan",
              "PAINS, Brenk, QED, sentezlenebilirlik ve doğal ürün "
              + "benzerliği")) }));
  }

  // 4) Ilk kosumda inecek veri (A29).
  parca.push(T("neolacak.ilk-indirme",
    "**İlk koşumda indirme:** gereken programlar ve veri dosyaları "
    + "Colab'a ilk kez **birkaç gigabayt** olarak iner ve internet hızına "
    + "göre uzun sürebilir. Colab oturumu kapanırsa bu indirme **baştan** "
    + "yapılır: oturum kalıcı değildir."));

  // 5) Colab'in ne GARANTI ETMEDIGI (A40 madde 6).
  parca.push(T("neolacak.colab-garanti",
    "**Ücretsiz Colab ne garanti etmiyor:** oturum süresi, verilen makine "
    + "ve ekran kartı garanti değildir; Google oturumu istediği an "
    + "kapatabilir. Oturum kapanırsa iş **yarıda kalır** ve defteri "
    + "yeniden çalıştırmak işi **baştan** koşturur — kaldığı yerden devam "
    + "yoktur. Sekmeyi kapatma, bilgisayarını uyutma."));

  // 6) Yan hedef taramasi: BUGUN BU YOLDA NE OLUYOR.
  // A71 (25 Aralik 2026): burada "her ek hedef yaklasik yarim saat uzatir"
  // yaziyordu. Olculdu, yanlisti: bu yolda yerlestirme hic yapilmiyor, yani
  // ne sonuc cikiyor ne de sure ekleniyor. Cumleler kayittan geliyor.
  const yan = yan_hedefler_degeri();
  if (Array.isArray(yan) && yan.length) {
    // Kutuda TEK cumle duruyor: basmadan once okunmasi gereken sey.
    // Dort cumlenin tamami "3. Yan hedef taramasi" kartinda; buraya da
    // koymak kutuyu kalabaliklastiriyordu.
    // A71 / A21(a): artik yerlestirme GERCEKTEN yapiliyor, yani "ama"
    // ile baslayan eski cumle yanlis olurdu. Kisa not kayittan geliyor.
    const kisa = (son_katalog && son_katalog.yan_hedef_kisa) || "";
    parca.push(T("neolacak.yan-hedef",
      "**Yan hedef taraması:** {n} ek hedef seçtin. {kisa} Ayrıntısı "
      + "yukarıdaki “3. Yan hedef taraması” kutusunda.",
      { n: yan.length,
        kisa: (kisa || T("neolacak.yan-hedef-kisa",
          "Adaylar bu hedeflere doğrudan yerleştirilecek.")) }));
  } else if (Array.isArray(yan)) {
    parca.push(T("neolacak.yan-hedef-kapali",
      "**Yan hedef taraması KAPALI.** Bu **“yan etkisi yok” demek "
      + "değildir**: yan etkilere hiç bakılmayacak ve sonuç sayfası bunu "
      + "yazacak."));
  }

  // A71 kural (ii): GIZLI KALAN AYAR SONUCU SESSIZCE DEGISTIREMEZ (A33).
  // "Ek analizler" sekmesinde varsayilandan farkli bir sey varsa, burada
  // -- yani "Sifreli gonder"e basilan yerde -- TEK TEK yaziyor.
  const _degisen = ek_analiz_degisenler();
  if (_degisen.length) {
    parca.push(T("neolacak.ek-analiz-degisen",
      "**“Ek analizler” sekmesinde varsayılandan farklı {n} ayar var:** "
      + "{liste}.",
      { n: _degisen.length, liste: _degisen.join("; ") }));
  }
  const _gel = gelismis_degisenler();
  if (_gel.length) {
    parca.push(T("neolacak.gelismis-degisen",
      "**“Gelişmiş” sekmesinde varsayılandan farklı {n} ayar var:** "
      + "{liste}.",
      { n: _gel.length, liste: _gel.join("; ") }));
  }

  for (const t of parca) kutu.appendChild(kalinli_paragraf(t));
}

/** A71: "3. Yan hedef taramasi" kartindaki DURUST kutu.
 *
 * Metin SAYFADA DEGIL kayitta (capraz_hedef.yan_hedef_durust_notlar):
 * ayni soz hem buraya hem "Ne olacak?" kutusuna hem iscinin uyari
 * listesine elle yazilsaydi, biri eskiyince sayfa yine olculmemis bir
 * soz verirdi. Kayit yoksa kutu gizli kalir.
 */
function yan_gercegi_kur(notlar) {
  const kutu = $("yan-gercek");
  if (!kutu) return;
  kutu.textContent = "";
  if (!notlar.length) { kutu.classList.add("gizli"); return; }
  kutu.classList.remove("gizli");
  const basl = document.createElement("p");
  const kalin = document.createElement("strong");
  kalin.textContent = T("yan.olcum-yapmiyor",
    "\u26A0 Bu tarama bugün Colab yolunda ÖLÇÜM YAPMIYOR");
  basl.appendChild(kalin);
  kutu.appendChild(basl);
  const liste = document.createElement("ul");
  for (const n of notlar) {
    const li = document.createElement("li");
    li.textContent = String(n);
    liste.appendChild(li);
  }
  kutu.appendChild(liste);
}

function yan_hedefler_degeri() {
  const mod = document.querySelector('input[name="yan"]:checked').value;
  if (mod === "varsayilan") return null;   // "secmedim": mevcut varsayilan davranis
  if (mod === "yok") return [];            // "istemiyorum": tarama KAPALI
  return [...document.querySelectorAll(".yan-kutu:checked")].map((c) => c.value);
}

// --- is olusturma ----------------------------------------------------------
async function olustur() {
  hata_temizle();
  const { ligandlar, sorunlar } = molekulleri_ayikla($("molekuller").value);
  if (!ligandlar.length) return hata_goster("En az bir molekül gir.");
  if (ligandlar.length > EN_COK_MOLEKUL) return hata_goster(`En fazla ${EN_COK_MOLEKUL} molekül gönderilebilir.`);
  if (sorunlar.length) return hata_goster("Biçim hataları var, düzeltmeden gönderilmez: " + sorunlar.slice(0, 3).join(" "));
  const yan = yan_hedefler_degeri();
  if (Array.isArray(yan) && document.querySelector('input[name="yan"]:checked').value === "sec" && !yan.length) {
    return hata_goster("'Seçtiklerim' dedin ama hiçbir yan hedef işaretlemedin.");
  }
  const testler_secimi = testler_degeri();
  const adim_secimi = adim_degeri();
  // "Hicbir ADMET ucu secilmedi" bir HATA DEGIL: Arat kapatmayi serbest
  // birakti. Ama sessiz de gecilmiyor -- kullanici neyi kapattigini
  // ekranda gormeli ve sonuc ozetinde de yazili olacak.
  $("olustur").disabled = true;
  let j = null;
  try {
    j = await is.ac();
    await is.girdi_yaz(j.kod, j.anahtar, {
      surum: 1, hedef: $("hedef").value, ligandlar, yan_hedefler: yan,
      // Kendi hedefini ekleme (A57/6). Alan YOKSA gonderilmiyor: eski bir
      // isci onu gormezden gelir, yeni isci de `null` ile katalog hedefini
      // karistirmaz. Gonderilen sey yalnizca KIMLIK ve METIN; dosya, yol ya
      // da adres degil -- adresi iscinin kendi kodu kuruyor.
      ...(ozel_hedef && ozel_hedef.anahtar === $("hedef").value
          ? { ozel_hedef: ozel_hedef.alanlar } : {}),
      // A57: derinlik artik SAYFADAN geliyor. Eskiden yalnizca defterdeki
      // form kutusunda vardi ve VARSAYILANI "hizli" idi: yani sayfadan is
      // birakan herkes, haberi olmadan bir PROVA kosturuyordu. Alan yeni
      // oldugu icin surum artmadi -- eski bir isci bu alani gormezden gelir
      // (kendi varsayilanini kullanir), yeni isci eski bir iste alani
      // bulamazsa yine defterin kutusuna duser.
      hizli_mod: kip_hizli_mi(),
      // A69: hangi testlerin kosacagi. Alan ISTEGE BAGLI oldugu icin surum
      // artmadi (hizli_mod ile ayni gerekce): bu alani bilmeyen eski bir
      // isci onu gormezden gelir ve BUTUN testleri kosturur -- yani
      // kullanicinin istediginden daha AZ degil, daha COK olcum yapar.
      // Eski sayfa (kayit yuklenmemis) ise alani HIC gondermiyor.
      ...(testler_secimi ? { testler: testler_secimi } : {}),
      // A68: hangi asamalarin kosacagi. Alan ISTEGE BAGLI oldugu icin
      // surum artmadi (hizli_mod ve testler ile ayni gerekce): bu alani
      // bilmeyen eski bir isci onu gormezden gelir ve BUTUN asamalari
      // kosturur -- yani kullanicinin istediginden daha az degil, daha
      // cok is yapar. Eski sayfa (kayit yuklenmemis) alani HIC gondermez.
      ...(adim_secimi ? { adim_araligi: adim_secimi } : {}),
      // A71: her ek analizin CALISMA BICIMI ("ayni" / "ayri"). Alan
      // ISTEGE BAGLI oldugu icin surum artmadi: bu alani bilmeyen eski
      // bir isci onu gormezden gelir ve bugunku davranisi uygular (yan
      // hedefler ana kosumun icinde). Yani eski isci kullanicinin
      // istediginden daha AZ is yapmaz.
      ...(Object.keys(ek_analiz_secim).length
          ? { ek_analizler: { ...ek_analiz_secim } } : {}),
      olusturma: new Date().toISOString(),
    });
  } catch (e) {
    // Yarim kalan isi sunucuda BIRAKMA (girdisiz bir kayit gereksiz yer tutar).
    if (j) { try { await is.sil(j.kod, j.anahtar); } catch { /* sure dolunca silinir */ } }
    $("olustur").disabled = false;
    return hata_goster(T("is.olusturulamadi",
      "İş oluşturulamadı: {hata}", { hata: anlasilir(e) }));
  }
  aktif = { kod: j.kod, anahtar: j.anahtar };
  history.replaceState(null, "", "#" + j.dize);
  is_ekranini_ac(j.dize);
}

function is_ekranini_ac(dize) {
  // A61/1: FORM ARTIK KAYBOLMUYOR. Eskiden `form-bolumu` gizleniyordu ve
  // kullanici ne secmis oldugunu bir daha goremiyordu; simdi "Tara"
  // sekmesinde duruyor. Ama ikinci bir is BU SAYFADAN acilamaz: adres
  // cubugundaki dize ikincisiyle degisir ve birincinin anahtari geri
  // getirilemez. Bu yuzden dugme kilitleniyor ve SEBEBI yaziliyor --
  // sessizce calismayan bir dugme birakmak en kotusu olurdu.
  // Ornek acik kaldiysa KAPANIYOR: ekranda ayni anda hem baskasinin
  // kosumu hem seninki durursa, hangi sayinin kime ait oldugu karisir.
  ornegi_kapat();
  $("sonuc-bos").classList.add("gizli");
  $("is-bolumu").classList.remove("gizli");
  // Sema ilk yoklamayi BEKLEMEDEN kuruluyor: bos bir kutu "bir sey
  // olmuyor" diye okunur.
  adim_listesini_ciz(null);
  $("dize").textContent = dize;
  $("olustur").disabled = true;
  const kilit = $("olustur-kilit");
  kilit.textContent = T("kilit.ikinci-is",
    "Şu anda izlenen bir iş var (\u201cSonuçlar\u201d sekmesi). Aynı sayfada "
    + "ikinci bir iş açarsan birincinin eşleştirme dizesi adres çubuğundan "
    + "silinir ve onu kimse geri getiremez. Yeni bir tarama için önce "
    + "dizeyi kaydet, sonra işi \u201cSil ve kapat\u201d ile kapat — ya da bu "
    + "sayfayı yeni bir sekmede aç.");
  kilit.classList.remove("gizli");
  sekmeyi_ac(SEKME_SONUC);
  yokla();
}

// --- ilerleme --------------------------------------------------------------
/* A72/2: eskiden burada bir SABIT nesne duruyordu. `T()` ile cevrilen
 * metinler o nesneye konsaydi dosya YUKLENIRKEN bir kez okunur ve dil
 * sonradan degisince DONUP KALIRDI. Bu yuzden islev: her cagrida o anki
 * dile bakiyor. */
function durum_metni(durum) {
  const d = {
    bekliyor: T("durum.bekliyor",
      "İşçi bekleniyor — henüz kimse işi almadı."),
    calisiyor: T("durum.calisiyor", "Çalışıyor."),
    bitti: T("durum.bitti", "Bitti."),
    hata: T("durum.hata", "İşçi bir hata bildirdi."),
    iptal: T("durum.iptal", "İptal edildi."),
  };
  return d[durum] || durum;
}

async function yokla() {
  clearTimeout(zamanlayici);
  if (!aktif) return;
  try {
    const k = await is.kunye(aktif.kod, aktif.anahtar);
    son_kunye = k;
    $("durum").textContent = durum_metni(k.durum);
    // A61/1: baska bir sekmedeyken de durumu gorebilmek icin sekme
    // basliginda kisa bir rozet duruyor.
    rozeti_yaz({
      bekliyor: T("rozet.bekliyor", "bekliyor"),
      calisiyor: T("rozet.calisiyor", "çalışıyor"),
      bitti: T("rozet.bitti", "bitti"),
      hata: T("rozet.hata", "hata"),
      iptal: T("rozet.iptal", "iptal"),
    }[k.durum] || k.durum);
    if (k.son_yoklama == null) {
      $("isci-durum").textContent = T("isci.baglanmadi",
        "Henüz hiçbir işçi bağlanmadı.");
    } else {
      const yas = Math.max(0, k.simdi - k.son_yoklama);
      $("isci-durum").textContent = yas <= ISCI_CANLI_SN
        ? T("isci.bagli", "İşçi bağlı (son haber {sn} sn önce).",
            { sn: yas })
        : T("isci.haber-yok",
            "İşçiden {dk} dakikadır haber yok — Colab oturumu kapanmış "
            + "olabilir.", { dk: Math.round(yas / 60) });
    }
    const p = k.ilerleme_duz;
    $("cubuk").style.width = `${p && Number.isFinite(p.yuzde) ? Math.min(100, Math.max(0, p.yuzde)) : 0}%`;
    $("ilerleme-mesaj").textContent = p
      ? (p.asama != null
          ? T("ilerleme.asama-onek", "Aşama {no}: ", { no: p.asama }) : "")
        + (p.mesaj || "")
      : (k.ilerleme_hatasi
          ? T("ilerleme.cozulemedi", "İlerleme çözülemedi: {hata}",
              { hata: k.ilerleme_hatasi })
          : "");
    adim_listesini_ciz(p && Number.isFinite(p.asama) ? p.asama : null);
    if (k.durum === "bitti") await sonucu_goster();
    if (["bitti", "hata", "iptal"].includes(k.durum)) return;   // yoklamayi durdur
  } catch (e) {
    $("durum").textContent = T("durum.alinamadi",
      "Durum alınamadı: {hata}", { hata: anlasilir(e) });
  }
  // ARALIK DEGISIYOR. Bir is 7 gun durabilir; 15 saniyede bir yoklamak
  // gunde 5 760 istek eder ve bu butce butun kullanicilarla PAYLASILIYOR.
  // Bu yuzden: bir sey degistiginde 15 saniyeye don, hicbir sey
  // degismiyorsa her turda yavasla (en cok 2 dakika). Sekme gizliyken
  // ayrica dort kat.
  const imza = son_kunye
    ? `${son_kunye.durum}|${son_kunye.ilerleme || ""}|${son_kunye.sonuc_boyut}`
    : null;
  if (imza !== null && imza === son_imza) {
    yoklama_ms = Math.min(YOKLAMA_EN_COK_MS, Math.round(yoklama_ms * 1.5));
  } else {
    yoklama_ms = YOKLAMA_MS;
  }
  son_imza = imza;
  zamanlayici = setTimeout(yokla, document.hidden ? yoklama_ms * 4 : yoklama_ms);
}

// --- adim listesi (A33 adim 5 / A57) --------------------------------------
// Eskiden ilerleme TEK CUBUK ve TEK SATIRDI; isci her asamada adini da
// gonderiyordu ama sayfa onu kullanmiyordu. Simdi butun adimlar bastan
// gorunuyor: kullanici daha ilk ekranda neyin olacagini biliyor ve "simdi
// hangisindeyim" sorusunun cevabi ekranda duruyor.
/**
 * Adim listesini bir <ol>'ye KURAR (bir kez). Iki yer kullaniyor: ilerleme
 * ekrani ve "Nasil calisiyor" sekmesi (A61/1). Ikinci bir kopya yazilmadi:
 * ayni liste iki yerde ayri yazilsaydi biri degisince oteki eskirdi (A48).
 */
function adim_listesi_kur(ol) {
  if (!ol || !adimlar.length || ol.dataset.kuruldu === "1") return;
  ol.textContent = "";
  for (const a of adimlar) {
    const li = document.createElement("li");
    li.dataset.no = String(a.no);
    li.appendChild(document.createTextNode(a.ad));
    const n = document.createElement("span");
    n.className = "nicin";
    n.textContent = a.nicin;
    li.appendChild(n);
    const t = document.createElement("span");
    t.className = "nicin teknik";
    t.textContent = T("adim.teknik-ayrinti",
      "Teknik ayrıntı: aşama {no} — {teknik}",
      { no: a.no, teknik: a.teknik });
    li.appendChild(t);
    ol.appendChild(li);
  }
  ol.dataset.kuruldu = "1";
}

/**
 * CANLI ADIM SEMASI (A61/4): sekiz asama tek sirada, "simdi neredeyiz"
 * uzaktan okunuyor.
 *
 * NEDEN LISTENIN USTUNE BIR SEMA: adim listesi her asamanin gerekcesini ve
 * teknik adini da yaziyor, yani uzun. Dort saat suren bir kosumda ekrana
 * bakan kisinin tek sorusu "hangi adimdayiz" oluyor ve bunun cevabi
 * listede kaydirmadan gorunmuyordu. Sema LISTENIN YERINE GECMIYOR; liste
 * oldugu gibi altinda duruyor.
 *
 * ADLAR VE SAYI KATALOGDAN: rozetin uzerindeki kisa ad `sade_adimlar.py`
 * icindeki tek kaynaktan, asama sayisi da ayni listenin uzunlugundan
 * geliyor. Sayfaya "8" yazsaydik, bir asama eklenince sema sessizce
 * yanlis sayardi.
 *
 * "Bitti" isareti, ISCININ o asamayi GECTIGINI soyler; o asamanin dogru
 * sonuc verdigini soylemez. Bu, semanin altinda yazili.
 */
function sema_kur(yer) {
  if (!yer || !adimlar.length || yer.dataset.kuruldu === "1") return;
  yer.textContent = "";
  for (const a of adimlar) {
    const d = document.createElement("div");
    d.className = "adim";
    d.dataset.no = String(a.no);
    const no = document.createElement("b");
    no.textContent = T("sema.asama", "Aşama {no}", { no: a.no });
    d.appendChild(no);
    d.appendChild(document.createTextNode(a.kisa || a.ad));
    // Uzun ad ve gerekce kaybolmuyor: rozetin ustune gelince gorunuyor,
    // ayrica altindaki listede tam haliyle duruyor.
    d.title = `${a.ad} — ${a.nicin}`;
    yer.appendChild(d);
  }
  yer.dataset.kuruldu = "1";
}

function semayi_ciz(simdiki) {
  const yer = $("adim-sema");
  if (!yer || !adimlar.length) return;
  sema_kur(yer);
  for (const d of yer.children) {
    const no = Number(d.dataset.no);
    d.classList.toggle("simdi", simdiki != null && no === simdiki);
    d.classList.toggle("biten", simdiki != null && no < simdiki);
  }
  const ozet = $("sema-ozet");
  if (!ozet) return;
  if (simdiki == null) {
    // BOS BIRAKILMIYOR: bos bir sema "hicbir sey olmuyor" diye okunur.
    ozet.textContent = T("sema.bildirmedi",
      "İşçi henüz hangi aşamada olduğunu bildirmedi; koşum {n} aşamadan "
      + "oluşuyor.", { n: adimlar.length });
    return;
  }
  const su = adimlar.find((a) => a.no === simdiki);
  const sira = adimlar.findIndex((a) => a.no === simdiki) + 1;
  ozet.textContent = T("sema.suruyor",
    "{n} aşamanın {sira}. sırasındaki aşama sürüyor: {ad}. Yeşil işaret, "
    + "işçinin o aşamayı GEÇTİĞİNİ gösterir; sonucun doğru olduğunu "
    + "değil.", {
      n: adimlar.length, sira: sira,
      ad: su ? su.ad : T("sema.asama-no", "aşama {no}", { no: simdiki }),
    });
}

export function adim_listesini_ciz(simdiki) {
  semayi_ciz(simdiki);
  const ol = $("adim-listesi");
  if (!ol || !adimlar.length) return;
  adim_listesi_kur(ol);
  for (const li of ol.children) {
    const no = Number(li.dataset.no);
    li.classList.toggle("simdi", simdiki != null && no === simdiki);
    li.classList.toggle("biten", simdiki != null && no < simdiki);
  }
}

/**
 * Tablonun ALTINA yazilan okuma notu. Iki soruyu onden yanitliyor, cunku
 * ikisi de gercek kosumda okuyanin (once bana) kafasini karistirdi:
 *   1) Bos satirlar. Molekul kapida elendi, hic yerlestirilmedi. Satir
 *      duruyor ("hicbir ligand sessizce dusmez"), ama bos hucre tek basina
 *      "sonuc yok" diye okunur -- kusur 35'in ailesi. Sebep soyleniyor.
 *   2) Atlanan sira numarasi. Pozitif kontrol (referans ilac) siralamaya
 *      KATILIYOR ama aday tablosunda GOSTERILMIYOR, bu yuzden 1'den 3'e
 *      atlayan bir sira gorunuyor ve "bir molekul kayboldu" sanisi doguyor.
 */
function tablo_okuma_notu(satirlar, elenen) {
  const parcalar = [];
  if (elenen > 0) {
    parcalar.push(
      `${elenen} molekulun degerleri bos: bunlar bir kapida elendigi icin ` +
      "hic yerlestirilmedi, o hesaplar onlar icin yapilmadi. Sebep soldaki " +
      "'durum' sutununda; her molekulun tam akibeti icin tam rapordaki " +
      "ligand defterine (tum_ligandlar_durum.csv) bak.");
  }
  const siralar = satirlar.map((r) => Number(r.consensus_rank))
    .filter((n) => Number.isFinite(n) && n > 0).sort((a, b) => a - b);
  if (siralar.length) {
    const eksik = [];
    for (let n = 1; n <= siralar[siralar.length - 1]; n += 1) {
      if (!siralar.includes(n)) eksik.push(n);
    }
    if (eksik.length) {
      parcalar.push(
        `Siralamada ${eksik.join(", ")} numara(lar)i yok: bunlar pozitif ` +
        "kontrole (hedefin bilinen ilacina) ait. Referans siralamaya katiliyor " +
        "ki adaylar onunla karsilastirilabilsin, ama bir ADAY olmadigi icin bu " +
        "tabloda gosterilmiyor.");
    }
  }
  if (parcalar.length) {
    parcalar.push("Basliklar ham sutun adlaridir; Turkce baslikli tam tablo " +
                  "'Tam raporu burada ac' icinde.");
  }
  return parcalar.join(" ");
}


/** Biten isin altinda "ek kosum birak" kartini goster.
 *
 * A70'te kural suydu: is zaten bir EK KOSUMSA kart cikmaz. A71 madde
 * 8-iv zinciri getirince bu kural KALKTI -- ek analiz birden cok ve
 * ikisi ayri oturumlarda kosuyor (is 1 -> is 2 islemci -> is 3 GPU).
 * Artik kart cikiyor, KOSMUS olanlar listeden dusuyor.
 */
/** Kosmus ek analizlerin sade adlari; kayitta yoksa anahtarin kendisi. */
function _kosmus_adlari(kume, ekler) {
  const ad = new Map(ekler.map(([k, e]) => [k, String(e.ad || k)]));
  return [...kume].map((k) => ad.get(k) || k).join(" ve ");
}

function ek_kosum_kartini_yenile(ozet) {
  const kart = $("ek-kosum-karti");
  if (!kart) return;
  const ekler = ek_kosum_kaydi && ek_kosum_kaydi.ekler
    ? Object.entries(ek_kosum_kaydi.ekler) : [];
  if (!ekler.length || !aktif) { kart.classList.add("gizli"); return; }
  // A71: ek analiz artik BIRDEN COK. Kullanicinin "Ayri kosumda" dedigi
  // ya da bu kosumda hic kosmamis olanlar teklif ediliyor; "Ayni kosumda"
  // kosmus olani yeniden teklif etmek, yapilmis isi yapilmamis gibi
  // gostermek olurdu.
  // A71 madde 8-iv ZINCIR, IKI KAYNAKTAN. Kosmus bir analizi yeniden
  // teklif etmek, yapilmis isi yapilmamis gibi gostermek (kusur 31
  // ailesi) ve kullaniciya ayni isi ikinci kez kosturtmak olurdu. Eskiden bu kart, is bir EK KOSUMSA bastan
  // GIZLENIYORDU; yani zincir (is 1 -> is 2 islemci -> is 3 GPU)
  // sayfadan hic kurulamiyordu. Artik gizlenmiyor, KOSMUS olanlar
  // listeden dusuruluyor:
  //   (1) bu isin KENDI ozeti -- bu is bir ek kosumsa hangi analizi
  //       kosturdugunu soyluyor; paket acilmadan da elde.
  //   (2) paketin kaydi (logs/ek_kosum_kaydi.json) -- zincirin TUM
  //       gecmisi; yalnizca "Tam raporu ac" denmisse elde olur.
  // Ikisi birlikte duruyor cunku (1) her zaman var ama yalnizca son
  // halkayi bilir, (2) hepsini bilir ama her zaman acik degil.
  const _kosmus = new Set(((paket && paket.ek_kosumlar) || [])
    .map((x) => String(x.skorlama)));
  const _bu = ozet && ozet.kosum && ozet.kosum.ek_kosum
    && ozet.kosum.ek_kosum.skorlama;
  if (_bu) _kosmus.add(String(_bu));
  const ayrilabilir = ekler.filter(([k, ek]) => {
    const b = Array.isArray(ek.bicimler) ? ek.bicimler : ["ayri"];
    if (!b.includes("ayri")) return false;
    // Ana kosumda ayni oturumda kostuysa tekrar teklif etme.
    if (ek_analiz_secim[k] === "ayni") return false;
    // Bir onceki ek kosumda kostuysa da tekrar teklif etme.
    if (_kosmus.has(k)) return false;
    return true;
  });
  if (!ayrilabilir.length) {
    // Hepsi kostuysa kart SESSIZCE kaybolmuyor: zincirin bittigini
    // soylemek, hicbir sey dememekten iyidir.
    if (_kosmus.size) {
      kart.classList.remove("gizli");
      $("ek-kosum-baslik").textContent = "Ek analizlerin hepsi koştu";
      const m0 = $("ek-kosum-metin");
      m0.textContent = "";
      const p0 = document.createElement("p");
      p0.textContent = "Bu sonuç " + _kosmus_adlari(_kosmus, ekler)
        + " ek koşumunu da içeriyor; bırakılacak başka ek koşum yok.";
      m0.appendChild(p0);
      const dg0 = $("ek-kosum-baslat");
      if (dg0) dg0.classList.add("gizli");
      return;
    }
    kart.classList.add("gizli");
    return;
  }
  kart.classList.remove("gizli");
  // Dugme, "hepsi kostu" dalinda gizleniyor; ayni sayfada baska bir is
  // acilirsa gizli kalmasin diye BURADA geri aciliyor.
  const _dg = $("ek-kosum-baslat");
  if (_dg) _dg.classList.remove("gizli");
  $("ek-kosum-baslik").textContent = _kosmus.size
    ? "\u26A0 Zincirin sırası: bırakılabilecek ek koşum var"
    : "\u26A0 Ek koşum bırakabilirsin";
  const metin = $("ek-kosum-metin");
  metin.textContent = "";
  if (_kosmus.size) {
    // Zincirde neredeyiz: KOSAN da yaziliyor, yalnizca kalan degil.
    const p0 = document.createElement("p");
    p0.textContent = "Bu sonuç zaten " + _kosmus_adlari(_kosmus, ekler)
      + " ek koşumunu içeriyor. Sıradaki ek koşum BU işin paketinden "
      + "sürer (en yenisinden), sonucu yine TEK dosya olur ve ana "
      + "koşumun her şeyini taşır.";
    metin.appendChild(p0);
  }
  for (const [anahtar, ek] of ayrilabilir) {
    const alt = document.createElement("div");
    alt.className = "kart";
    const h = document.createElement("p");
    const b = document.createElement("b");
    b.textContent = String(ek.ad || anahtar);
    h.appendChild(b);
    alt.appendChild(h);
    const ort = document.createElement("p");
    ort.textContent = "Oturum: " + String(ek.ortam_adi || "?") + " \u2014 "
      + (ek.siralamayi_degistirir ? "sıralamayı DEĞİŞTİRİR"
                                  : "sıralamayı değiştirmez, etiket ekler");
    alt.appendChild(ort);
    for (const alan of ["ne_yapar", "neyi_degistirir", "gerekli", "bedel",
                        "olculmedi"]) {
      if (!ek[alan]) continue;
      const pr = document.createElement("p");
      pr.textContent = (alan === "gerekli" ? "Gerekiyor: " : "")
        + String(ek[alan]);
      alt.appendChild(pr);
    }
    const dg = document.createElement("button");
    dg.type = "button";
    dg.className = "ikincil";
    dg.textContent = "Bu ek koşumu bırak";
    dg.addEventListener("click", () => { ek_kosumu_birak(anahtar); });
    alt.appendChild(dg);
    metin.appendChild(alt);
  }
  // Tek dugme yerine her ek analizin kendi dugmesi var; eski tek dugme
  // gizleniyor (ikinci bir yol birakmak, hangisinin hangisi oldugunu
  // belirsiz yapardi).
  const eski_dg = $("ek-kosum-baslat");
  if (eski_dg) eski_dg.classList.add("gizli");
}

/** Ek kosumu YENI BIR IS olarak birak (A70).
 *
 * Sunucu DEGISMIYOR: bitmis bir is yeniden kosturulamadigi icin ek kosum
 * ayri bir is. Ana isin kodu ve anahtari, yeni isin SIFRELI girdisinde
 * gidiyor; isci onlarla ana isin devam paketini okuyup aciyor (olculdu:
 * sunucunun blob okumasi isin DURUMUNA bakmiyor, yani "bitti" isin paketi
 * okunabiliyor). Paketin kendisi hicbir zaman yeni isin girdisinden
 * gecmiyor -- girdi tavani 8 MB, paket tavani 20 MB.
 */
async function ek_kosumu_birak(skorlama) {
  const dg = $("ek-kosum-baslat");
  const durum = $("ek-kosum-durum");
  if (!aktif || !ek_kosum_kaydi || !skorlama) return;
  const ana = { kod: aktif.kod, anahtar: aktif.anahtar };
  dg.disabled = true;
  durum.textContent = "Ek koşum bırakılıyor...";
  let j = null;
  try {
    j = await is.ac();
    await is.girdi_yaz(j.kod, j.anahtar, {
      // Ek kosum molekul LISTESI kullanmiyor: molekuller ana kosumun
      // paketinden geliyor (asama 1-4 kosmuyor). Ama isin bicimi en az bir
      // molekul istiyor, o yuzden ana kosumun kutusundaki liste aynen
      // gidiyor; bos ise tek bir yer tutucu konmuyor -- bos liste
      // reddedilir ve sebebi ekranda yazar.
      surum: 1, hedef: $("hedef").value,
      ligandlar: molekulleri_ayikla($("molekuller").value).ligandlar,
      // A71: yan hedef ek kosumunda hedefler GITMEK ZORUNDA, yoksa isci
      // "istendi ama hicbir yan hedef gelmedi" der ve hicbir sey olcmez.
      yan_hedefler: skorlama === "yan_hedef"
        ? (yan_hedefler_degeri() || []) : [],
      hizli_mod: kip_hizli_mi(),
      // Ek kosum: hangi ek skorlama ve ANA KOSUMUN kimligi.
      ek_kosum: {
        skorlama: skorlama,
        ana_is: ana.kod,
        ana_anahtar: S.base32_kodla(ana.anahtar),
      },
      olusturma: new Date().toISOString(),
    });
  } catch (e) {
    if (j) { try { await is.sil(j.kod, j.anahtar); } catch { /* sure dolunca silinir */ } }
    dg.disabled = false;
    durum.textContent = "Ek koşum bırakılamadı: " + anlasilir(e);
    return;
  }
  // ANA ISIN DIZESI EKRANDAN KAYBOLMUYOR: ek kosum ana isin paketini
  // okuyor, yani ana is 7 gun dolana kadar durmali. Kullaniciya ikisi de
  // gosteriliyor ve hangisinin hangisi oldugu yaziliyor.
  durum.textContent = "";
  const p1 = document.createElement("p");
  p1.textContent = "Ek koşum bırakıldı. Bu İKİNCİ bir iştir ve "
    + ((ek_kosum_kaydi.ekler || {})[skorlama] || {}).ortam_adi
    + " ile koşturulur. Ana koşumun dizesini SİLME: ek koşum onun "
    + "paketinden sürüyor.";
  durum.appendChild(p1);
  const kod = document.createElement("code");
  kod.className = "dize";
  kod.textContent = j.dize;
  durum.appendChild(kod);
  const bag = document.createElement("p");
  // A71: hangi defter acilacagi ek analizin ORTAMINA bagli. Islemci isi
  // GPU'lu oturumda kosmaz: ucretsiz GPU kotasi bosa gitmesin.
  const _ek2 = (ek_kosum_kaydi.ekler || {})[skorlama] || {};
  const _gpu = _ek2.ortam === "gpu";
  const a = document.createElement("a");
  a.href = _gpu ? colab_gpu_bag()
                : ($("colab-bag") ? $("colab-bag").href : "");
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  a.textContent = _gpu ? "GPU'lu defteri aç (BASLA_GPU.ipynb)"
                       : "Sıradan defteri aç (BASLA.ipynb — GPU gerekmez)";
  bag.appendChild(a);
  durum.appendChild(bag);
  try { await navigator.clipboard.writeText(j.dize); } catch { /* elle kopyalanir */ }
  yerine_yenisini_isaretle(j.dize, skorlama);
}

/** A71 madde 8: "Sonuclar" sekmesindeki sonucu "yerine yenisi gecti" diye
 *  isaretle.
 *
 *  NEDEN: ek kosum ana kosumun TUM agacini geri kurup asama 7'yi yeniden
 *  kosturuyor, yani yeni paket eskisinin her seyini tasiyor (olculdu 25
 *  Aralik 2026: ana kosumun sonuc zip'indeki 19 dosyanin 19'u yeni
 *  zip'te var, ustune 3 dosya daha). Indirilecek dogru dosya artik o.
 *  Eski sonuc EKRANDAN KALDIRILMIYOR: ek kosum henuz bitmedi ve
 *  bitmeyebilir de; elde olani silmek, olmayan bir seyi vadetmek olurdu. */
function yerine_yenisini_isaretle(yeni_dize, skorlama) {
  const kutu = $("yerine-yenisi");
  if (!kutu) return;
  while (kutu.firstChild) kutu.removeChild(kutu.firstChild);
  const ek = ((ek_kosum_kaydi && ek_kosum_kaydi.ekler) || {})[skorlama] || {};
  const b = document.createElement("b");
  b.textContent = "Bu sonucun yerine yeni bir koşum bırakıldı: "
    + (ek.ad || skorlama) + ".";
  const p1 = document.createElement("p");
  p1.appendChild(b);
  kutu.appendChild(p1);
  const p2 = document.createElement("p");
  p2.textContent = "Ek koşum bitince İNDİRİLECEK DOĞRU DOSYA o koşumun "
    + "paketidir: ana koşumun bütün tabloları, grafikleri ve sayfası onun "
    + "içinde de var, üstüne ek analizin çıktısı ekleniyor. Aşağıda "
    + "gördüğün sonuç ANA koşumunki; ek koşum bitene kadar duruyor, "
    + "çünkü ek koşum bitmeyebilir de.";
  kutu.appendChild(p2);
  const p3 = document.createElement("p");
  p3.textContent = "Yeni işin eşleştirme dizesi: ";
  const kod = document.createElement("code");
  kod.className = "dize";
  kod.textContent = yeni_dize;
  p3.appendChild(kod);
  kutu.appendChild(p3);
  const p4 = document.createElement("p");
  p4.className = "ipucu";
  p4.textContent = "Ana koşumun dizesini SİLME: ek koşum onun paketinden "
    + "sürüyor ve o paket 7 gün sonra sunucudan silinir.";
  kutu.appendChild(p4);
  kutu.classList.remove("gizli");
  try {
    if (window.OnkoSekme && window.OnkoSekme.rozet) {
      window.OnkoSekme.rozet("ana", "yerine yenisi geçti", "Sonuçlar");
    }
  } catch { /* rozet gosterilemezse sayfa yine calisir */ }
}

async function sonucu_goster() {
  if (!son_kunye || $("sonuc-karti").dataset.yuklendi) return;
  $("sonuc-karti").classList.remove("gizli");
  const tablo = $("sonuc-tablo");
  let o_ozet = null;
  try {
    if (son_kunye.ozet_boyut > 0) {
      const o = await is.ozet_oku(aktif.kod, aktif.anahtar);
      o_ozet = o;
      const satirlar = Array.isArray(o.adaylar) ? o.adaylar : [];
      if (satirlar.length) {
        // SUTUN SIRASI (olculdu 24 Aralik 2026, ilk gercek kosum): `durum`
        // en sagda kaliyordu, `ligand_id`'den yedi sutun uzakta. Kapida
        // elenen molekuller bu yuzden ekranda BOMBOS satir gibi gorunuyor,
        // sebebi ancak yatay kaydirinca okunuyordu. Sebep kimligin yanina
        // alindi; geri kalan sira bozulmuyor.
        const once = ["ligand_id", "durum", "durdugu_asama"];
        const hepsi = Object.keys(satirlar[0]);
        const sutunlar = once.filter((s) => hepsi.includes(s))
          .concat(hepsi.filter((s) => !once.includes(s)));
        const bas = tablo.createTHead().insertRow();
        for (const s of sutunlar) { const th = document.createElement("th"); th.textContent = s; bas.appendChild(th); }
        const g = tablo.createTBody();
        let elenen = 0;
        for (const r of satirlar) {
          const tr = g.insertRow();
          // "tamam" disindaki her durum, molekulun bir kapida durdugu
          // anlamina geliyor (ligand defterindeki `durum` ile ayni alan).
          if (r.durum != null && String(r.durum) !== "tamam") {
            tr.classList.add("elenmis");
            elenen += 1;
          }
          for (const s of sutunlar) tr.insertCell().textContent = r[s] == null ? "" : String(r[s]);
        }
        $("sonuc-okuma").textContent = tablo_okuma_notu(satirlar, elenen);
      }
      $("sonuc-not").textContent = Array.isArray(o.uyarilar) && o.uyarilar.length
        ? "İşçinin uyarıları: " + o.uyarilar.join(" · ") : "";
    } else {
      $("sonuc-not").textContent = "İşçi özet bırakmadı.";
    }
    if (son_kunye.sonuc_boyut > 0) {
      $("indir").classList.remove("gizli");
      $("raporu-ac").classList.remove("gizli");
    }
    // A70: ek kosum ancak is BITINCE teklif ediliyor -- ana kosumun devam
    // paketinden suruyor, o da is bitmeden tam olmuyor.
    ek_kosum_kartini_yenile(o_ozet);
    $("sonuc-karti").dataset.yuklendi = "1";
  } catch (e) {
    $("sonuc-not").textContent = "Sonuç çözülemedi: " + anlasilir(e);
  }
}

// --- tam rapor (A57 madde 4) ----------------------------------------------
// Paketteki HTML CALISTIRILMIYOR; her sey site/veri.json'dan, bu sayfanin
// kendi koduyla ciziliyor. Gerekcesi hesapla-sonuc.js'in basinda yazili.

let paket = null;             // acilmis sonuc paketi
let figur_urlleri = [];       // temizlenecek blob: adresleri

/** Hucre ekle. HER zaman textContent: pakette ne gelirse gelsin HTML olmaz. */
function hucre(satir, deger, etiket = "td") {
  const h = document.createElement(etiket);
  h.textContent = deger === null || deger === undefined || deger === "" ? "—" : String(deger);
  satir.appendChild(h);
  return h;
}

function tabloyu_bosalt(t) {
  while (t.firstChild) t.removeChild(t.firstChild);
}

/** Kunye: "bu kosum nasil yapildi". Yalnizca DOLU alanlar yaziliyor. */
function kunyeyi_ciz(k) {
  const t = $("kunye-tablo");
  tabloyu_bosalt(t);
  const bk = k.bbb_kart || {};
  const satirlar = [
    ["Hedef", k.hedef],
    // "Tarih" demiyoruz: bu, SONUC SAYFASININ uretildigi an (asama 7
    // kosarken alindi), taramanin baslama/bitis saati degil.
    ["Sonuç sayfasının üretim tarihi", k.tarih],
    ["Ön eleme kapısı", k.kapi_adi],
    ["Bu kapı neden", k.kapi_gerekce],
    ["Kapının kaynağı", k.kapi_kaynak],
    // A69: hangi testler kapaliydi. Kayit YOKSA satir hic cikmiyor
    // (bilmiyoruz); kayit varsa hicbir sey kapatilmadigi da yaziyor --
    // sessiz bir alan, okuyanin "demek ki hepsi kostu" diye varsaymasina
    // birakilamaz.
    ["Bu koşumda kapalı olanlar",
      Array.isArray(k.test_kapali_ozeti)
        ? (k.test_kapali_ozeti.length ? k.test_kapali_ozeti.join(" | ")
           : "hiçbiri — kapı katalogtaki kapıdır, bütün ADMET uç noktaları "
             + "ve ilaç benzerliği etiketleri hesaplandı")
        : null],
    ["Aday seçimi", k.secim_kipi
      ? `${k.secim_kipi} kipi — yerleştirilebilir havuz ${k.yerlestirilebilir_havuz ?? "?"}, ` +
        `sınır ${k.hepsini_yerlestir_siniri ?? "?"}`
      : null],
    ["Kütüphane", k.kutuphane_molekulu ? `${k.kutuphane_molekulu} molekül okundu, ` +
      `${k.taranan_molekul ?? "?"} tarandı, ${k.docking_yapilan ?? "?"} yerleştirildi` : null],
    ["Redocking (protokol doğrulaması)", k.redock_atlandi ? "ATLANDI — protokol doğrulanmadı"
      : (k.redock_rmsd != null
        ? `${k.redock_rmsd} Å — ${k.redock_gecti ? "GEÇTİ" : "GEÇMEDİ"} (eşik ${k.redock_esik ?? "?"} Å)`
        : null)],
    ["Referans ilaç", k.referans && k.referans.ad
      ? `${k.referans.ad}${k.referans.vina != null ? ` — ${k.referans.vina} kcal/mol` : ""}` +
        `${k.referans.ustunde != null ? `; eşiği geçen aday: ${k.referans.ustunde}` : ""}`
      : "yok — bu koşumda mutlak kıyas noktası verilmedi"],
    ["ML modeli", k.model_motoru],
    ["CNN yeniden skorlama", k.gnina_kullanildi ? "yapıldı"
      : `YAPILMADI${k.gnina_atlanma_sebebi ? " — " + k.gnina_atlanma_sebebi : ""}`],
    ["Sıralama ölçütü", k.siralama_olcutu],
    ["Konsensüs", k.konsensus_durumu === "hesaplanamaz"
      ? "HESAPLANAMAZ — molekül sayısı göreli skor için yetmiyor"
      : k.konsensus_bilesen_metni],
    ["Yan etki taraması", k.yan_hedef && k.yan_hedef.bakilan && k.yan_hedef.bakilan.length
      ? k.yan_hedef.bakilan.join(", ")
      : "bakılmadı — bu, yan etkisi yok demek DEĞİLDİR"],
    ["BBB modeli", bk.test_roc_auc != null
      ? `${bk.source || "?"}, ${bk.n_total ?? "?"} molekül, bölme: ${bk.split || "?"}, ` +
        `ROC-AUC ${bk.test_roc_auc}, eşik p ≥ ${bk.threshold ?? "?"} (eşik bir SÖZLEŞME, ölçüm değil)`
      : "künye yok — doğru söz 'bilinmiyor'dur"],
    ["Ligand kaynağı", k.ligand_kaynagi],
    // Kosumun nerede yapildigi: YALNIZCA kosumun kendi asama ozetlerinden
    // geliyor. Bilinmiyorsa "bilinmiyor" yaziyor -- bos birakmak "sonuc
    // yok" diye okunur, sayfayi ureten makineyi yazmak ise duz yanlis
    // olurdu (25 Aralik 2026'da yayindaki bes sayfada bu kusur vardi).
    ["Koşum platformu", k.platform
      ? `${k.platform}${k.platform_kaynagi ? ` — kaynak: ${k.platform_kaynagi}` : ""}`
      : "bilinmiyor — bu koşumun aşama özetlerinde yazmıyor"],
    ["Koşum tarihi", k.kosum_tarihi
      ? `${k.kosum_tarihi} (koşum makinesinin yerel saati)` : null],
    ["Sayfayı üreten makine", k.yayin_platformu],
  ];
  for (const [ad, deger] of satirlar) {
    if (deger === null || deger === undefined || deger === "") continue;
    const s = t.insertRow();
    hucre(s, ad, "th");
    hucre(s, deger);
  }
}

/** Aday tablosu: veri.json'un kendi kolon tanimlariyla. */
function adaylari_ciz() {
  const v = paket && paket.veri;
  if (!v) return;
  const t = $("aday-tablo");
  tabloyu_bosalt(t);
  const kolonlar = Array.isArray(v.kolonlar) && v.kolonlar.length
    ? v.kolonlar : Object.keys(v.satirlar[0] || {}).map((a) => ({ anahtar: a, baslik: a }));

  const q = $("ara-aday").value.trim().toLowerCase();
  let satirlar = v.satirlar.slice();
  if (q) {
    satirlar = satirlar.filter((r) => ["ligand_id", "source_name", "scaffold", "smiles"]
      .some((a) => r[a] && String(r[a]).toLowerCase().includes(q)));
  }
  // Yon KRITIK: Vina'da daha negatif = daha iyi, ref_delta = aday - referans,
  // yani NEGATIF olan iyidir. Ters yazilsa butun tablo tersine doner ve
  // hicbir sey cokmedigi icin kimse fark etmez.
  if ($("suz-ref").checked) {
    satirlar = satirlar.filter((r) => typeof r.ref_delta === "number" && r.ref_delta < 0);
  }
  if ($("suz-yan").checked) satirlar = satirlar.filter((r) => !r.yan_hedef_liste);

  const bas = t.createTHead().insertRow();
  hucre(bas, "", "th");
  for (const k of kolonlar) hucre(bas, k.baslik || k.anahtar, "th");
  const g = t.createTBody();
  for (const r of satirlar.slice(0, EN_COK_SATIR)) {
    const s = g.insertRow();
    const isaret = (typeof r.ref_delta === "number" && r.ref_delta < 0 ? "★" : "") +
                   (r.yan_hedef_liste ? "⚠" : "");
    hucre(s, isaret || "");
    for (const k of kolonlar) hucre(s, r[k.anahtar]);
    // A61/3b: pozu olan satira tiklayinca 3B o molekule geciyor. Pozu
    // olmayan satir tiklanabilir GORUNMUYOR: tiklayip bir sey olmamasi
    // "bozuk" diye okunurdu.
    const kimlik = String(r.ligand_id);
    if (PB.pozu_var(kimlik)) {
      s.classList.add("poz-var");
      s.title = "3B pozu göster";
      s.addEventListener("click", () => PB.git(kimlik));
    }
  }
  const kesik = satirlar.length > EN_COK_SATIR
    ? ` (ilk ${EN_COK_SATIR} tanesi çizildi; tamamı indirilen pakette)` : "";
  $("aday-sayi").textContent =
    `${satirlar.length} / ${v.n ?? v.satirlar.length} molekül${kesik}`;
}

/**
 * Ilk adaylarin 2B yapi cizimleri (A61 madde 2).
 *
 * CIZIMI ISCI YAPTI, TARAYICI YAPMIYOR (Arat'in karari, 24 Aralik 2026):
 * tarayicida cizmek RDKit'in tarayici surumunu (~5-10 MB) her ziyaretciye
 * indirtirdi. Burada yapilan tek is, pakette hazir gelen SVG'yi gostermek.
 *
 * SVG SAYFAYA GOMULMUYOR, `<img src="blob:">` olarak gosteriliyor: gomulu
 * bir SVG'nin icindeki betik CALISIR, <img> icindeki calismaz. Paket
 * sunucudan geliyor ve icerigi guvenilmez kabul ediliyor.
 *
 * Cizimi veri.json'daki satirla ESLESTIRIYOR: satirin `cizim` alani dosya
 * adini soyluyor (adi asama 7 koydu, burada TAHMIN EDILMIYOR). Boylece
 * altyaziya sira numarasi ve molekulun adi yazilabiliyor.
 */
function kart_sayisi(deger, ondalik) {
  // BOS BIRAKMA: bos bir hucre "sonuc yok" diye okunur (kusur 35). Olmayan
  // sayi "yok" diye yaziliyor.
  if (deger === null || deger === undefined || deger === "") return "yok";
  if (typeof deger === "number" && ondalik != null) return deger.toFixed(ondalik);
  return String(deger);
}

/**
 * Bir satirin ADMET etiketlerini kademeye gore ayir (A61/4).
 *
 * KADEME SOZCUKLERI KATALOGDAN GELIYOR (`admet_modelleri.py` tek kaynak).
 * Burada elle yazilsaydi, "uyari yok" ifadesi bir gun degisince kart onu
 * UYARI sanardi ve kimse fark etmezdi. Katalog yoksa SINIFLANDIRMIYORUZ:
 * etiketlerin tamami oldugu gibi yaziliyor -- yanlis siniflandirmaktansa
 * uzun yazmak iyidir.
 */
function kart_etiketleri(r) {
  const k = son_katalog && son_katalog.nasil_calisiyor
    && son_katalog.nasil_calisiyor.kademeler;
  const uclar = (son_katalog && son_katalog.nasil_calisiyor
    && son_katalog.nasil_calisiyor.etiket_uclari) || [];
  const etiketler = [];
  for (const u of uclar) {
    const anahtar = (u && u.anahtar) ? u.anahtar + "_etiket" : null;
    if (anahtar && r[anahtar]) etiketler.push(String(r[anahtar]));
  }
  if (!etiketler.length || !k) return { uyarilar: etiketler, notlar: [] };
  const uyarilar = [];
  // A69: "kullanici kapatti" ayri sayiliyor. Kapatilan uc nokta UYARI
  // DEGIL (modelin bir bulgusu yok) ama TEMIZ de degil (soru sorulmadi);
  // ucuncu bir sayi olmasi gerekiyor. Sozu katalogdan geliyor
  // (`testler.kapatildi_sozu`), sayfaya elle yazilmiyor.
  const kapatildi_sozu = (testler_kaydi && testler_kaydi.kapatildi_sozu)
    ? String(testler_kaydi.kapatildi_sozu).split(" (")[0] : "KAPATILDI";
  let temiz = 0, uzak = 0, kapatilan = 0, bakilmadi = 0;
  for (const e of etiketler) {
    if (e.startsWith(kapatildi_sozu)) { kapatilan += 1; continue; }
    if (e.trim().toLowerCase() === "bakilmadi"
        || e.trim().toLowerCase() === "bakılmadı") { bakilmadi += 1; continue; }
    if (e.includes(k.ekstrapolasyon)) uzak += 1;
    if (e.includes(k.uyari_yok)) temiz += 1;
    else uyarilar.push(e.split(" — ")[0]);
  }
  const notlar = [];
  // Cumledeki kademe sozcugu de KATALOGDAN: elle yazsaydik, sozcuk
  // degisince kart etiketleri bir sey, ozeti baska sey derdi.
  if (temiz) notlar.push(`${temiz} uç noktada ${k.uyari_yok}`);
  if (kapatilan) {
    notlar.push(`${kapatilan} uç nokta KAPATILDI (kullanıcı istemedi) — `
      + `burada “${k.uyari_yok}” DEĞİL, “hiç bakılmadı” geçerlidir`);
  }
  const eksik = uclar.length - etiketler.length + bakilmadi;
  if (eksik > 0) notlar.push(`${eksik} uç nokta ölçülmedi`);
  if (uzak) {
    notlar.push(`${uzak} uç noktada molekül modelin eğitim kimyasının ` +
                "DIŞINDA (tahmin ekstrapolasyondur)");
  }
  return { uyarilar, notlar };
}

/**
 * Ilk adaylarin KART gorunumu: cizim + sayilar + etiketler (A61 madde 4).
 *
 * NEDEN KART: aday tablosunda 40 sutun var, ilk adaylari okumak icin saga
 * kaydirmak gerekiyordu. Kart tablonun YERINE GECMIYOR -- tablo hemen
 * altinda duruyor ve kartta yazan her sayi orada da var; kart bir OZETTIR
 * ve bunu kendisi soyluyor.
 *
 * CIZIMI ISCI YAPTI, TARAYICI YAPMIYOR (Arat'in karari, 24 Aralik 2026):
 * tarayicida cizmek RDKit'in tarayici surumunu (~5-10 MB) her ziyaretciye
 * indirtirdi. Burada yapilan tek is, pakette hazir gelen SVG'yi gostermek.
 *
 * SVG SAYFAYA GOMULMUYOR, `<img src="blob:">` olarak gosteriliyor: gomulu
 * bir SVG'nin icindeki betik CALISIR, <img> icindeki calismaz. Paket
 * sunucudan geliyor ve icerigi guvenilmez kabul ediliyor.
 *
 * Kartlar veri.json'daki satirla ESLESIYOR: satirin `cizim` alani dosya
 * adini soyluyor (adi asama 7 koydu, burada TAHMIN EDILMIYOR), sayilarin
 * anahtar listesi `kart_sayilari`, basliklari ve ondaligi `kolonlar`dan.
 */
function cizimleri_ciz() {
  const yer = $("cizimler");
  while (yer.firstChild) yer.removeChild(yer.firstChild);
  const cizimler = (paket && paket.cizimler) || [];
  const v = (paket && paket.veri) || {};
  const satirlar = v.satirlar || [];
  const kolonlar = {};
  for (const k of (v.kolonlar || [])) kolonlar[k.anahtar] = k;
  const sayi_anahtarlari = Array.isArray(v.kart_sayilari) ? v.kart_sayilari : null;
  const bilgi = new Map();
  for (const r of satirlar) {
    if (!r.cizim) continue;
    bilgi.set(String(r.cizim).replace(/^.*\//, ""), r);
  }
  const kontrol = v.kunye ? v.kunye.kontrol_adi : null;
  let yan_olculmedi = false;
  for (const c of cizimler) {
    const url = URL.createObjectURL(new Blob([c.bayt], { type: "image/svg+xml" }));
    figur_urlleri.push(url);
    const r = bilgi.get(c.ad) || {};
    const kimlik = r.ligand_id != null ? String(r.ligand_id)
      : c.ad.replace(/\.svg$/i, "");
    const kart = document.createElement("article");

    const bas = document.createElement("h4");
    let metin = kimlik;
    if (r.consensus_rank != null && r.consensus_rank !== "") {
      metin = "#" + r.consensus_rank + " · " + metin;
    }
    if (r.source_name) metin += " — " + r.source_name;
    bas.textContent = metin;
    // Pozitif kontrol siralamaya KATILIYOR ama bir ADAY DEGIL. Isaretsiz
    // birakmak, bilinen bir ilaci "aday" diye okutmak olurdu.
    if (kontrol && String(r.ligand_id) === String(kontrol)) {
      const im = document.createElement("span");
      im.className = "kart-kontrol";
      im.textContent = " · referans ilaç (aday değil)";
      bas.appendChild(im);
    }
    kart.appendChild(bas);

    const img = document.createElement("img");
    img.src = url;
    img.alt = kimlik + " molekülünün yapı çizimi";
    img.loading = "lazy";
    kart.appendChild(img);

    if (sayi_anahtarlari) {
      const dl = document.createElement("dl");
      for (const a of sayi_anahtarlari) {
        const k = kolonlar[a];
        if (!k) continue;
        const dt = document.createElement("dt");
        dt.textContent = k.baslik || a;
        const dd = document.createElement("dd");
        dd.textContent = kart_sayisi(r[a], k.ondalik);
        dl.appendChild(dt); dl.appendChild(dd);
      }
      kart.appendChild(dl);
    }

    const p = (metin2, sinif) => {
      const el = document.createElement("p");
      el.className = sinif;
      el.textContent = metin2;
      kart.appendChild(el);
    };
    if (r.filtre_etiketleri) p("Filtreler: " + r.filtre_etiketleri, "kart-etiket");
    const { uyarilar, notlar } = kart_etiketleri(r);
    if (uyarilar.length) p("⚠ " + uyarilar.join(" · "), "kart-uyari");
    if (r.yan_hedef_liste) p("⚠ Yan hedef: " + r.yan_hedef_liste, "kart-uyari");
    else if (r.yan_hedef_durum) {
      p("Yan hedef taraması: " + r.yan_hedef_durum, "kart-not");
      if (String(r.yan_hedef_durum).includes("ölçülmedi")) yan_olculmedi = true;
    }
    if (notlar.length) p(notlar.join(" · "), "kart-not");
    // A61/3b: bu molekulun POZU varsa karttan dogruca 3B'ye gecilebiliyor.
    // Yoksa dugme KONMUYOR: olmayan bir seye goturen dugme, "bozuk" diye
    // okunur. Sebebi zaten poz bolumunun notunda yaziyor.
    if (PB.pozu_var(kimlik)) {
      const b3 = document.createElement("button");
      b3.type = "button";
      b3.className = "kart-poz";
      b3.textContent = "3B pozu göster";
      b3.addEventListener("click", () => PB.git(kimlik));
      kart.appendChild(b3);
    }
    yer.appendChild(kart);
  }
  // Cizilemeyen molekulun SEBEBI yaziliyor: bos birakmak "molekul yok" diye
  // okunurdu (kusur 35).
  const cizilemeyen = satirlar.filter((r) => !r.cizim && r.cizim_notu);
  const notlar = [];
  if (cizimler.length) {
    notlar.push("Bu kartlar aşağıdaki tablonun ilk satırlarının ÖZETİDİR; " +
                "kartta yazan her sayı tabloda da var. Çizimler molekülün " +
                "DÜZ ŞEMASIDIR: proteine nasıl oturduğunu göstermez, " +
                "yerleştirme pozu ayrı bir şeydir ve bu sayfada yoktur. " +
                "Çizimi senin Colab'ın üretti; tarayıcıya hiçbir kimya " +
                "kütüphanesi inmedi.");
    if (!sayi_anahtarlari) {
      // Eski paket: hangi sayilarin karta girecegi veride yok. UYDURMUYORUZ.
      notlar.push("Bu paket kart görünümünden önce üretilmiş: kartlarda " +
                  "sayı yok, hepsi aşağıdaki tabloda.");
    }
    if (yan_olculmedi) {
      notlar.push("\"Yan hedef taraması: ölçülmedi\" o molekülün yan etkisi " +
                  "olmadığı anlamına GELMEZ; o ölçüm bu koşumda yapılmadı " +
                  "demektir.");
    }
  } else {
    notlar.push("Bu pakette yapı çizimi yok. Sebebi yukarıda 'Pakette " +
                "bulunmayanlar' satırında yazıyor.");
  }
  for (const r of cizilemeyen) {
    notlar.push(`${r.ligand_id ?? "?"}: ${r.cizim_notu}`);
  }
  $("cizim-not").textContent = notlar.join(" ");
}

/* === 3B YERLESTIRME POZU (A61/3b) ====================================
 *
 * EKRAN MANTIGI `docs/poz-bolum.js`'DE: ayni bolum yayindaki ornek
 * kosumlarin `sonuc.html` sayfalarinda da duruyor. Iki sayfaya ayri ayri
 * yazsaydik, biri duzeltilince oteki sessizce eski kalirdi (A48).
 *
 * BURADAKI TEK IS: paketten cikan baytlari metne cevirip o module
 * vermek. Yayindaki sayfa ayni seyi `fetch` ile yapiyor.
 */
function poz_bolumunu_hazirla() {
  if (!PB.bolum_var()) return;
  const dosyalar = ((paket && paket.pozlar) || []).map((d) => ({
    ad: d.ad, metin: new TextDecoder("utf-8").decode(d.bayt),
  }));
  PB.hazirla({
    ek: "",
    dosyalar,
    satirlar: (paket && paket.veri && paket.veri.satirlar) || [],
    kunye: (paket && paket.veri && paket.veri.kunye) || {},
    katalog: son_katalog,
  });
}

/* --- ORNEK SONUC (A61/4) -------------------------------------------------
 *
 * NEDEN: bu sayfaya ilk gelen kisi, bir is birakip Colab'da yarim saat
 * beklemeden sonucun neye benzedigini goremiyordu. Simdi bitmis GERCEK bir
 * kosumun paketi tek dugmeyle aciliyor.
 *
 * ORNEK UYDURULMUYOR: dosya, yayindaki ornek kosumlardan birinin ISCININ
 * KENDI paketleme koduyla (`is_isci.sonuc_paketi`) hazirlanmis halidir --
 * icindeki her sayi o kosuma aittir. Hangi hedef ve hangi tarih oldugunu
 * serit PAKETIN KENDI KUNYESINDEN okuyup yaziyor; sayfaya elle yazsaydik
 * paket yenilenince yazi sessizce yanlis kalirdi.
 *
 * AYNI KODLA ACILIYOR: paketi `paketi_ac` cozuyor, tablolari ve kartlari
 * ayni fonksiyonlar ciziyor. Boylece ornek, ekranin gercekten ne
 * gosterdigini gosterir; ayri bir "tanitim ekrani" degildir.
 *
 * SIFRELI DEGIL: bu paket herkese acik, sunucuya hic ugramadi ve bir
 * anahtari yok. Senin kendi paketin sifrelenir -- serit bunu da yaziyor.
 *
 * TEK DEGISIKLIK: gercek bir pakette CSV'ler ve gunlukler kosumu yapan
 * makinenin TAM YOLLARINI tasiyor (kullanici adi dahil). Bu paket herkese
 * acik bir sitede durdugu icin o yollar `src/ornek_paket.py` tarafindan
 * gizlendi; SAYILARA DOKUNULMADI ve serit bunu da yaziyor. Kullanicinin
 * kendi paketinde boyle bir temizlik yok, gerekmiyor da: o paket hicbir
 * yere gitmiyor.
 */
const ORNEK_YOL = "ornek/sonuc-paketi.zip";

function ornegi_kapat() {
  if (!ornek_acik) return;
  ornek_acik = false;
  figurleri_birak();
  PB.kapat();
  paket = null;
  $("ornek-serit").classList.add("gizli");
  $("ornek-serit").textContent = "";
  $("rapor-karti").classList.add("gizli");
  $("ornek-sonuc-durum").textContent = "";
  // Karti GIZLEMEK yetmez, ICINI de bosaltiyoruz: baskasinin kosumuna ait
  // sayilar gizli bir kutuda beklememeli. Kart bir daha acilirsa (kendi
  // isin bitince) icinde kendi sayilarin olacak.
  for (const id of ["kunye-tablo", "aday-tablo", "ham-tablo"]) {
    const t = $(id);
    while (t && t.firstChild) t.removeChild(t.firstChild);
  }
  for (const id of ["cizimler", "figurler", "tablo-sec"]) {
    const y = $(id);
    while (y && y.firstChild) y.removeChild(y.firstChild);
  }
  $("cizim-not").textContent = "";
  $("rapor-eksik").textContent = "";
}

function ornek_serit_yaz(kunye, bayt) {
  const yer = $("ornek-serit");
  yer.textContent = "";
  const b = document.createElement("p");
  const g = document.createElement("strong");
  g.textContent = "ÖRNEK SONUÇ — bu senin koşumun değil.";
  b.appendChild(g);
  // Alan adlari PAKETIN kendi kunyesinden (asama 7 yaziyor); sayfa kendi
  // adlarini uydurmuyor.
  const hedef = kunye && (kunye.hedef_adi || kunye.hedef);
  const tarih = kunye && kunye.tarih;
  // Hedef ve tarih PAKETTEN; yoksa uydurmuyoruz, "paket söylemiyor" diyoruz.
  b.appendChild(document.createTextNode(
    " Aşağıdaki her sayı, " + (hedef ? hedef : "bir hedef (paket adını yazmıyor)") +
    " için" + (tarih ? " " + tarih + " tarihinde" : " (tarihi paket yazmıyor)") +
    " gerçekten koşmuş bir taramaya aittir. Kendi molekülünle koştuğunda " +
    "bu ekranın aynısını kendi sayılarınla görürsün."));
  yer.appendChild(b);
  const n = document.createElement("p");
  n.className = "ipucu";
  n.textContent =
    `Bu örnek paket herkese açıktır (${Math.round(bayt / 1024)} kB indirildi), ` +
    "şifreli değildir ve sunucuya hiç uğramadı. Senin kendi paketin " +
    "şifrelenir; anahtarı yalnızca sende durur. Örnekte tek bir şey " +
    "değiştirildi: ham tablolardaki ve günlüklerdeki dosya yolları " +
    "(koşumu yapan makinenin klasör adları) \"<yol-gizlendi>\" ile " +
    "değiştirildi; hiçbir sayıya dokunulmadı. Örneği kapatmak için " +
    "sayfayı yenile.";
  yer.appendChild(n);
  yer.classList.remove("gizli");
}

async function ornegi_ac() {
  const d = $("ornek-sonuc-durum");
  $("ornek-sonuc-ac").disabled = true;
  d.textContent = "Örnek paket indiriliyor…";
  try {
    const y = await fetch(ORNEK_YOL, { cache: "no-store" });
    if (!y.ok) throw new Error("örnek paket getirilemedi (HTTP " + y.status + ")");
    const bayt = new Uint8Array(await y.arrayBuffer());
    ornegi_kapat();
    paket = await paketi_ac(bayt);
    ornek_acik = true;
    ornek_serit_yaz(paket.veri && paket.veri.kunye, bayt.length);
    $("rapor-karti").classList.remove("gizli");
    $("rapor-eksik").textContent = paket.eksikler.length
      ? "Pakette bulunmayanlar: " + paket.eksikler.join(" · ") : "";
    if (paket.veri && paket.veri.kunye) kunyeyi_ciz(paket.veri.kunye);
    // SIRA ONEMLI: poz bolumu ONCE hazirlaniyor, cunku kartlar ve tablo
    // satirlari "pozu var mi" diye ona bakip dugme/tiklama koyuyor.
    poz_bolumunu_hazirla();
    if (paket.veri) adaylari_ciz();
    cizimleri_ciz();
    figurleri_ciz();
    const sec = $("tablo-sec");
    while (sec.firstChild) sec.removeChild(sec.firstChild);
    const bos = document.createElement("option");
    bos.value = ""; bos.textContent = "— tablo seç —";
    sec.appendChild(bos);
    for (const t of paket.tablolar) {
      const o = document.createElement("option");
      o.value = t.ad; o.textContent = t.ad;
      sec.appendChild(o);
    }
    $("rapor-durum").textContent = "";
    d.textContent = `Örnek açıldı: ${paket.dosyalar.length} dosya, ` +
      `${paket.figurler.length} grafik, ${paket.cizimler.length} yapı çizimi, ` +
      `${paket.tablolar.length} ham tablo, ${paket.pozlar.length} yerleştirme ` +
      "dosyası. Paket senin tarayıcında açıldı.";
    $("rapor-karti").scrollIntoView({ block: "start" });
  } catch (e) {
    // Sessiz basarisizlik YOK: dugme calismadiysa sebebi yaziliyor.
    d.textContent = "Örnek açılamadı: " + anlasilir(e) +
      " — bu, kendi koşumunu etkilemez.";
  } finally {
    $("ornek-sonuc-ac").disabled = false;
  }
}

function figurleri_ciz() {
  const yer = $("figurler");
  while (yer.firstChild) yer.removeChild(yer.firstChild);
  for (const f of paket.figurler) {
    const url = URL.createObjectURL(new Blob([f.bayt], { type: "image/png" }));
    figur_urlleri.push(url);
    const sekil = document.createElement("figure");
    const img = document.createElement("img");
    img.src = url;
    img.alt = f.ad.replace(/\.png$/i, "").replace(/_/g, " ");
    img.loading = "lazy";
    img.style.maxWidth = "100%";
    const alt = document.createElement("figcaption");
    alt.textContent = img.alt;
    sekil.appendChild(img); sekil.appendChild(alt);
    yer.appendChild(sekil);
  }
}

async function ham_tabloyu_goster(ad) {
  const t = $("ham-tablo");
  tabloyu_bosalt(t);
  if (!ad) { $("ham-not").textContent = ""; return; }
  try {
    const d = await tabloyu_coz(paket, ad);
    const bas = t.createTHead().insertRow();
    for (const b of d.basliklar) hucre(bas, b, "th");
    const g = t.createTBody();
    for (const r of d.satirlar) {
      const s = g.insertRow();
      for (let i = 0; i < d.basliklar.length; i++) hucre(s, r[i]);
    }
    $("ham-not").textContent = d.toplam > d.satirlar.length
      ? `${d.toplam} satırın ilk ${d.satirlar.length} tanesi gösteriliyor; tamamı indirilen pakette.`
      : `${d.toplam} satır.`;
  } catch (e) {
    $("ham-not").textContent = "Tablo okunamadı: " + anlasilir(e);
  }
}

/** Grafiklerin blob: adreslerini birak. Cagrilmazsa her acilista bellekte
 *  bir kopya daha birikir (tarayici bunlari sayfa kapanana kadar tutar). */
function figurleri_birak() {
  for (const u of figur_urlleri) URL.revokeObjectURL(u);
  figur_urlleri = [];
}

async function raporu_ac() {
  $("rapor-durum").textContent = "Sonuç paketi indiriliyor ve açılıyor…";
  ornegi_kapat();
  figurleri_birak();
  try {
    const bayt = await is.sonuc_oku(aktif.kod, aktif.anahtar);
    paket = await paketi_ac(bayt);
    $("rapor-karti").classList.remove("gizli");
    // Eksikler GIZLENMIYOR: pakette olmayan sey adiyla yaziliyor, cunku
    // "gosterilmedi" ile "pakette yok" ayri seylerdir.
    $("rapor-eksik").textContent = paket.eksikler.length
      ? "Pakette bulunmayanlar: " + paket.eksikler.join(" · ") : "";
    if (paket.veri && paket.veri.kunye) kunyeyi_ciz(paket.veri.kunye);
    // SIRA ONEMLI: poz bolumu ONCE hazirlaniyor, cunku kartlar ve tablo
    // satirlari "pozu var mi" diye ona bakip dugme/tiklama koyuyor.
    poz_bolumunu_hazirla();
    if (paket.veri) adaylari_ciz();
    cizimleri_ciz();
    figurleri_ciz();
    const sec = $("tablo-sec");
    while (sec.firstChild) sec.removeChild(sec.firstChild);
    const bos = document.createElement("option");
    bos.value = ""; bos.textContent = "— tablo seç —";
    sec.appendChild(bos);
    for (const t of paket.tablolar) {
      const o = document.createElement("option");
      o.value = t.ad; o.textContent = t.ad;
      sec.appendChild(o);
    }
    // Poz dosyalari (A61/3a) SAYILIYOR ama henuz CIZILMIYOR: 3B
    // goruntuleyici ayri bir is. Yine de pakette oldugu soyleniyor --
    // indiren kisi onlari baska bir programla (PyMOL, ChimeraX) acabilir
    // ve "paketten ne cikti" sorusu eksik yanitlanmamali.
    $("rapor-durum").textContent =
      `Paket açıldı: ${paket.dosyalar.length} dosya, ${paket.figurler.length} grafik, ` +
      `${paket.cizimler.length} yapı çizimi, ${paket.tablolar.length} ham tablo, ` +
      `${paket.pozlar.length} yerleştirme dosyası (pozlar, cep kutusu, ` +
      "reseptör, kristal referans ligandı ve etkileşim listesi — bu " +
      "sayfada 3B görüntüleyici henüz yok, dosyalar indirilen pakette " +
      "duruyor ve PyMOL/ChimeraX gibi programlarla açılabilir). " +
      "Hiçbir şey sunucuya gitmedi; paket senin tarayıcında açıldı.";
  } catch (e) {
    $("rapor-durum").textContent = "Rapor açılamadı: " + anlasilir(e);
  }
}

async function indir() {
  try {
    const bayt = await is.sonuc_oku(aktif.kod, aktif.anahtar);
    const url = URL.createObjectURL(new Blob([bayt], { type: "application/zip" }));
    const a = document.createElement("a");
    a.href = url; a.download = `onkosilico-sonuc-${aktif.kod}.zip`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  } catch (e) {
    hata_goster("Sonuç indirilemedi: " + anlasilir(e));
  }
}

async function iptal_et() {
  try { await is.iptal(aktif.kod, aktif.anahtar); await yokla(); }
  catch (e) { hata_goster("İptal edilemedi: " + anlasilir(e)); }
}

async function sil_ve_kapat() {
  if (!confirm("İş ve sonuçları sunucudan silinecek. Eşleştirme dizesi geçersiz olur. Devam?")) return;
  try { await is.sil(aktif.kod, aktif.anahtar); }
  catch (e) { return hata_goster("Silinemedi: " + anlasilir(e)); }
  clearTimeout(zamanlayici);
  aktif = null;
  history.replaceState(null, "", location.pathname + location.search);
  location.reload();
}

// --- sekmeler (A61/1, A62'de ortak dosyaya tasindi) ------------------------
// Sekme kodu artik `docs/sekme.js`te ve UC SAYFA da ayni koddan okuyor
// (bu sayfa, docs/<hedef>/sonuc.html, docs/index.html). Burada yalnizca
// "hangi sekme acilsin" cagrilari kaldi. Sekme adi ADRESE yazilmiyor:
// adresin "#" kismi eslestirme dizesini (anahtari) tasiyor.
const ANA_GRUP = "ana";
const SEKME_SONUC = "Sonuçlar";

function sekmeyi_ac(baslik) {
  if (window.OnkoSekme) window.OnkoSekme.ac(ANA_GRUP, baslik);
}

/** Sekme basligindaki kucuk durum rozeti: is varken sekmeye bakmadan gorunur. */
function rozeti_yaz(metin) {
  if (window.OnkoSekme) window.OnkoSekme.rozet(ANA_GRUP, metin);
}

/**
 * "Nasil calisiyor" sekmesi (A61/1).
 *
 * BURADAKI HICBIR ESIK, KAYNAK YA DA SAYI BU DOSYADA YAZMIYOR: hepsi
 * `hesapla-hedefler.json` icinden geliyor ve o dosyayi projenin kendi tek
 * kaynaklari uretiyor (config.py, filtreler.kaynak_tablosu(),
 * admet_modelleri.HEDEFLER). Boylece bir esik degistiginde sayfa
 * kendiliginden degisiyor; elle yazilsaydi eskirdi (A48).
 */
function nasil_calisiyor_ciz(n) {
  adim_listesi_kur($("nasil-adimlar"));
  // Kapi tablosu KATALOGDAN: hangi hedefte hangi kapi ve NEDEN.
  const kt = $("nasil-kapi");
  tabloyu_bosalt(kt);
  const kbas = kt.insertRow();
  for (const b of ["Hedef", "Kapı", "Neden bu kapı", "Kaynak"]) hucre(kbas, b, "th");
  for (const h of hedefler) {
    const s = kt.insertRow();
    hucre(s, h.ad + (h.rol === "yan" ? " (yan hedef)" : ""));
    hucre(s, h.kapi_adi);
    hucre(s, h.kapi_gerekcesi);
    hucre(s, h.kapi_kaynagi);
  }
  if (!n) {
    // Eski bir katalog dosyasiyla acilmis olabilir: sessizce bos birakmak
    // yerine sebebini yaziyoruz.
    $("nasil-bbb").textContent =
      "Bu bölümün verisi katalog dosyasında yok (dosya eski olabilir).";
    return;
  }
  $("nasil-eleyen").textContent = n.eleme_ve_etiket.eleyen;
  $("nasil-etiketleyen").textContent = n.eleme_ve_etiket.etiketleyen;

  const b = n.bbb_modeli;
  $("nasil-bbb").textContent = b.ne;
  const bt = $("nasil-bbb-tablo");
  tabloyu_bosalt(bt);
  const kural = Object.entries(b.kural_sinirlari)
    .map(([k, v]) => `${k} = ${v}`).join(", ");
  for (const [ad, deger] of [
    ["Kural kapısının sınırları", kural],
    ["Eğitim verisi", b.veri_kaynagi],
    ["Verinin adresi", (b.veri_adresleri || []).join("  |  ")],
    ["Yedek veri", b.yedek_veri],
    ["Bölme", b.bolme],
    ["Eşik", `p ≥ ${b.esik} (bir SÖZLEŞME, ölçüm değil)`],
    ["En az eğitim satırı", `${b.en_az_egitim_satiri} (altında kalırsa künyeye UYARI yazılır)`],
    ["Kodu nerede", b.kaynak_dosya],
  ]) {
    const s = bt.insertRow();
    hucre(s, ad, "th");
    hucre(s, deger);
  }
  $("nasil-bbb-not").textContent = b.olculen_basari_nerede;

  const ft = $("nasil-filtre");
  tabloyu_bosalt(ft);
  const fbas = ft.insertRow();
  for (const x of ["Filtre", "Ne işe yarar", "Eşik", "Eler mi?",
                   "Doğal üründe", "Kaynak"]) hucre(fbas, x, "th");
  for (const [, f] of Object.entries(n.filtreler)) {
    const s = ft.insertRow();
    hucre(s, f.ad);
    hucre(s, f.ne_ise_yarar);
    hucre(s, f.esik);
    // `eler` uc degerli: true = kapinin parcasi, false = yalnizca etiket,
    // null = HEDEFE BAGLI (Lipinski beyin disi hedeflerde kapinin parcasi).
    hucre(s, f.eler === true ? "ELER — kapının parçası"
      : f.eler === false ? "hayır, yalnızca etiket"
        : "hedefe göre: beyin dışı hedeflerde kapının parçası");
    hucre(s, f.dogal_urunde);
    hucre(s, f.kaynak);
  }

  const et = $("nasil-eklenmeyen");
  tabloyu_bosalt(et);
  const ebas = et.insertRow();
  for (const x of ["Eklenmeyen", "Neden"]) hucre(ebas, x, "th");
  for (const [ad, sebep] of Object.entries(n.eklenmeyenler)) {
    const s = et.insertRow();
    hucre(s, ad, "th");
    hucre(s, sebep);
  }

  const ut = $("nasil-etiket");
  tabloyu_bosalt(ut);
  const ubas = ut.insertRow();
  for (const x of ["Uç nokta", "Neyi soruyor", "Veri kaynağı", "Eşik"]) {
    hucre(ubas, x, "th");
  }
  for (const u of n.etiket_uclari) {
    const s = ut.insertRow();
    hucre(s, u.kisa);
    hucre(s, u.soru);
    hucre(s, u.veri_kaynagi);
    // Esik YOKSA bosluk birakmiyoruz: "esik yok" ile "esigi bilmiyoruz"
    // ayni sey degil. DILI/Ames'te etiket deneyden IKILI geliyor ve bunu
    // zaten `esik_notu` anlatiyor -- ikinci kez yazmiyoruz.
    hucre(s, u.esik_um == null
      ? (u.esik_notu || "eşik YOK — etiket deneyden ikili geliyor")
      : `${u.esik_um} µM` + (u.esik_notu ? " — " + u.esik_notu : ""));
  }
  // Tablolar ciziLDI: "cizilmediler" uyarisi kalkiyor.
  $("nasil-bos").classList.add("gizli");
}

// --- baslangic -------------------------------------------------------------
async function basla() {
  $("molekuller").addEventListener("input", sayac_guncelle);
  $("dosya").addEventListener("change", dosya_secildi);
  $("ornek-kullan").addEventListener("click", ornegi_kullan);
  for (const r of document.querySelectorAll('input[name="kip"]')) {
    r.addEventListener("change", ne_olacak_yenile);
  }
  for (const r of document.querySelectorAll('input[name="yan"]')) {
    r.addEventListener("change", ne_olacak_yenile);
  }
  $("yan-liste").addEventListener("change", ne_olacak_yenile);
  // A69: gelismis bolum degisince hem rozet hem "Ne olacak?" kutusu
  // yenileniyor -- kapiyi degistiren kullanici kac molekulun elenecegini
  // ve surenin nasil degistigini ANINDA gormeli.
  for (const alan of ["kapi-liste", "admet-liste", "ib-alani"]) {
    $(alan).addEventListener("change", () => {
      gelismis_rozeti_yenile(); ne_olacak_yenile();
      ne_olacak_yenile();
    });
  }
  // A68: adim araligi. Kendi uyarisini da yeniliyor -- kullanici ters bir
  // aralik sectiginde bunu BASARKEN degil SECERKEN gormeli.
  $("adim-alani").addEventListener("change", () => {
    adim_uyarisini_yenile();
    gelismis_rozeti_yenile(); ne_olacak_yenile();
    ne_olacak_yenile();
  });
  $("admet-hepsi").addEventListener("click", () => {
    for (const c of document.querySelectorAll(".admet-kutu")) c.checked = true;
    gelismis_rozeti_yenile(); ne_olacak_yenile();
  });
  $("admet-hicbiri").addEventListener("click", () => {
    for (const c of document.querySelectorAll(".admet-kutu")) c.checked = false;
    gelismis_rozeti_yenile(); ne_olacak_yenile();
  });
  $("oh-ekle").addEventListener("click", ozel_hedefi_ekle);
  $("oh-sil").addEventListener("click", ozel_hedefi_kaldir);
  $("olustur").addEventListener("click", olustur);
  // A61/3b: 3B poz goruntuleyicinin dugmeleri (ekran mantigi poz-bolum.js).
  PB.olaylari_bagla();
  $("yenile").addEventListener("click", () => { yoklama_ms = YOKLAMA_MS; yokla(); });
  $("iptal").addEventListener("click", iptal_et);
  $("sil").addEventListener("click", sil_ve_kapat);
  $("indir").addEventListener("click", indir);
  $("raporu-ac").addEventListener("click", raporu_ac);
  $("ornek-sonuc-ac").addEventListener("click", ornegi_ac);
  // Suzgecler aday tablosunu yeniden cizer; paket zaten acik, yeniden
  // indirilmez.
  $("suz-ref").addEventListener("change", adaylari_ciz);
  $("suz-yan").addEventListener("change", adaylari_ciz);
  $("ara-aday").addEventListener("input", adaylari_ciz);
  $("tablo-sec").addEventListener("change", (e) => ham_tabloyu_goster(e.target.value));
  // A59/1: TEK dugme -- dizeyi panoya kopyalar VE isci defterini yeni sekmede
  // acar. Kullanici Colab'da yalnizca ▶'ya basip Ctrl+V yapar.
  //
  // SIRA BILEREK BOYLE: iki is de AYNI tiklamanin icinde, BEKLEMEDEN baslatilir.
  // `await`ten sonra tarayici "kullanici jesti" saymaz, yeni sekmeyi engeller;
  // bu yuzden once pano cagrisi baslatilir (sozu tutulur), hemen ardindan bag
  // tiklanir, sonuc EN SONDA beklenir.
  //
  // Sekme `window.open` ile DEGIL, sayfadaki `<a target="_blank"
  // rel="noopener noreferrer">` tiklanarak aciliyor: (a) `window.open(...,
  // "noopener")` basarili oldugunda da null donebildigi icin acilip acilmadigi
  // oradan anlasilmaz, (b) `rel="noopener"` acilan Google sayfasina bu sayfayi
  // yonlendirme yetkisi vermez.
  const panoya_yaz = () => (navigator.clipboard
    ? navigator.clipboard.writeText($("dize").textContent)
    : Promise.reject(new Error("pano yok")));

  $("colab-ac").addEventListener("click", () => {
    const soz = panoya_yaz();
    $("colab-bag").click();
    soz.then(() => {
      $("colab-sonuc").textContent =
        "Dize panoya kopyalandı. Colab yeni sekmede açıldı: ▶'ya bas, sonra Ctrl+V.";
    }).catch(() => {
      // Pano reddedilebilir (izin, eski tarayici, güvensiz baglanti). Yedek
      // YOK OLMUYOR: "Yalnızca kopyala" dugmesi ve dizenin kendisi duruyor.
      $("colab-sonuc").textContent =
        "Colab açıldı ama tarayıcı panoya yazmayı reddetti: dizeyi yukarıdan "
        + "elle seçip kopyala (Ctrl+C), sonra Colab'da Ctrl+V yap.";
    });
  });

  // A71: "Tara"daki kucuk bolmeden sekmeye gidis (kural i: secenek orada
  // YINELENMIYOR, oraya YONLENDIRILIYOR).
  const _sekmeye = (ad) => () => {
    try { window.OnkoSekme.ac("ana", ad); }
    catch { /* sekme kodu yoksa sayfa yine calisir */ }
  };
  const _gg = $("gelismise-git");
  if (_gg) _gg.addEventListener("click", _sekmeye("Gelişmiş"));
  const _td = $("taraya-don");
  if (_td) _td.addEventListener("click", _sekmeye("Tara"));

  const _eag = $("ek-analize-git");
  if (_eag) _eag.addEventListener("click", () => {
    try { window.OnkoSekme.ac("ana", "Ek analizler"); }
    catch { /* sekme kodu yoksa sayfa yine calisir */ }
  });

  // A70: ek kosum dugmesi.
  const _ekdg = $("ek-kosum-baslat");
  if (_ekdg) _ekdg.addEventListener("click", () => { ek_kosumu_birak(); });

  $("kopyala").addEventListener("click", async () => {
    try { await panoya_yaz(); $("kopyala").textContent = "Kopyalandı"; }
    catch { $("kopyala").textContent = "Kopyalanamadı — elle seç"; }
  });
  // sekmeleri `sekme.js` kuruyor (A62)
  try { await hedefleri_yukle(); } catch (e) { hata_goster(anlasilir(e)); }
  ne_olacak_yenile();
  adim_listesini_ciz(null);
  // "Nasil calisiyor" sekmesi katalog dosyasindan cizilir; hedef listesi
  // inmediyse hedefler bos olur ve kapi tablosu bos kalir -- sayfa yine
  // acilir, cunku bu sekme taramayi engellemez.
  try { nasil_calisiyor_ciz(son_katalog && son_katalog.nasil_calisiyor); }
  catch (e) { hata_goster("Nasıl çalışıyor bölümü çizilemedi: " + anlasilir(e)); }
  // Adreste eslestirme dizesi varsa dogrudan ilerleme ekranina don.
  if (location.hash.length > 1) {
    try {
      const { kod, anahtar } = S.eslestirme_coz(decodeURIComponent(location.hash.slice(1)));
      aktif = { kod, anahtar };
      // Ekrana HAM adres parcasi degil, duzeltilmis dize yazilir: kullanici
      // adresi elle yazdiysa (kucuk harf, eksik tire, 1 yerine l) ekranda
      // Colab'a yapistirilacak DOGRU bicim gorunsun.
      is_ekranini_ac(S.eslestirme_dizesi(kod, anahtar));
    } catch (e) {
      hata_goster("Adresteki eşleştirme dizesi geçersiz: " + e.message);
    }
  }
}
basla();

/* DIL DEGISINCE YENIDEN CIZ (A72 ikinci tur).
 *
 * `dil.js` sayfanin HTML'indeki metinleri kendi cevirir. Ama BU dosyanin
 * yazdigi metinler sayfada durmuyor, burada uretiliyor: dil degistiginde
 * onlar ESKI DILDE kalirdi. Kullanici Ingilizceye gecip kutuyu Turkce
 * gorurdu ve bunun sebebini anlamazdi.
 *
 * Yeniden cizim islevleri once kutuyu BOSALTIP bastan yaziyor, o yuzden
 * ikinci kez cagrilmalari guvenli (tarayicida olculdu).
 *
 * BURADA YALNIZCA CEVRILMIS BOLUMLER yenileniyor. Henuz cevrilmemis
 * bolumleri yenilemek bir sey degistirmezdi; cevrildikce bu listeye
 * ekleniyorlar.
 */
document.addEventListener("onko-dil", () => {
  // Adim listesi ve sema BIR KEZ kuruluyor (`dataset.kuruldu`). Bayragi
  // silmezsek dil degisince eski dilde kalirlardi.
  for (const kimlik of ["adim-listesi", "adim-sema", "nasil-adimlar"]) {
    const o = document.getElementById(kimlik);
    if (o) delete o.dataset.kuruldu;
  }
  // "Ek analizler" kutusu kayittan BIR KEZ kuruluyor; yeniden kurmazsak
  // icindeki notlar eski dilde kalir (olculdu). Ama yeniden kurmak radyo
  // dugmelerini bastan yaratiyor ve KULLANICININ SECIMINI sifirlardi --
  // sessizce degisen bir ayar en kotusu olurdu. Bu yuzden secim once
  // KOPYALANIYOR, kutu kurulduktan sonra geri konuyor.
  try {
    if (ek_analiz_kaydi) {
      const onceki = { ...ek_analiz_secim };
      ek_analizleri_kur(ek_analiz_kaydi);
      for (const [anahtar, deger] of Object.entries(onceki)) {
        ek_analiz_secim[anahtar] = deger;
        const d = document.querySelector(
          'input[name="ek-bicim-' + anahtar + '"][value="' + deger + '"]');
        if (d) d.checked = true;
      }
    }
  } catch (e) { /* kutu yoksa onemsiz */ }
  try { ib_kapsamini_yaz(); } catch (e) { /* kutu yoksa onemsiz */ }
  try { ne_olacak_yenile(); } catch (e) { /* kutu yoksa onemsiz */ }
  try { adim_uyarisini_yenile(); } catch (e) { /* kutu yoksa onemsiz */ }
  try { ek_analiz_rozetini_yenile(); } catch (e) { /* rozet yoksa */ }
  try { gelismis_rozeti_yenile(); } catch (e) { /* rozet yoksa */ }
  try { hedef_bilgisi(); } catch (e) { /* hedef secilmemisse */ }
  try { sayac_guncelle(); } catch (e) { /* kutu yoksa onemsiz */ }
  try {
    adim_listesini_ciz(son_kunye && son_kunye.ilerleme_duz
      && Number.isFinite(son_kunye.ilerleme_duz.asama)
      ? son_kunye.ilerleme_duz.asama : null);
  } catch (e) { /* is ekrani acik degilse onemsiz */ }
  try {
    if (son_kunye) $("durum").textContent = durum_metni(son_kunye.durum);
  } catch (e) { /* is ekrani acik degilse onemsiz */ }
});
