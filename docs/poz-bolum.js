/* OnkoSilico — 3B poz bölümünün EKRAN mantığı (A61/3b).
 *
 * NEDEN AYRI DOSYA. Bu bölüm İKİ yerde birden duruyor:
 *   1. `hesapla.html` — kullanıcının kendi koşumunun sonuç paketi
 *      (dosyalar ZIP'in içinden, bellekten geliyor),
 *   2. yayındaki örnek koşumlar — hem `docs/<hedef>/sonuc.html` hem de
 *      tek sayfa `docs/index.html` (dosyalar sunucudan `docking/`
 *      altından iniyor).
 * Her birine ayrı ayrı yazsaydık, biri düzeltilince ötekiler sessizce
 * eski kalırdı (A48: tek kaynak). Ekran mantığı burada tek yerde; sayfa
 * yalnızca DOSYALARI NEREDEN ALACAĞINI söylüyor.
 *
 * EK (id soneki). Tek sayfada beş hedefin gövdesi yan yana duruyor; aynı
 * `id` beş kez olamaz, o yüzden o sayfa her id'nin sonuna `--<hedef>`
 * ekliyor. Bu modül aynı eki alıp her hedefin durumunu ayrı tutuyor.
 * Tek bölümlü sayfalarda ek boş dizedir ve hiçbir şey değişmez.
 *
 * TEMBELLİK İKİ KATLI. (1) 3Dmol.js (579 kB) ancak "aç" denince iniyor.
 * (2) Yayındaki sayfada poz dosyaları (koşum başına ~400 kB) da ancak o
 * zaman iniyor — beş hedefi her ziyarette indirmek 2 MB olurdu.
 *
 * Çizim ve okuma işleri `hesapla-poz.js`'de; burası düğmeler, metinler
 * ve "neyin neden olmadığı" cümleleri.
 */
import * as POZ from "./hesapla-poz.js";
import { T, DEGER } from "./dil-metin.js";

/** Poz dosyalarının adları — SAYFA TARAFINDA TEK YER. */
export const POZ_DOSYA = {
  top: "docking_poses_top3.sdf",
  best: "docking_poses_best.sdf",
  etkilesim: "interactions.json",
  reseptor: "receptor_clean.pdb",
  kutu: "grid_box.json",
};
/** Kristal ligandın adı hedefe göre değişiyor; dar bir desenle aranıyor. */
export const KRISTAL_DESENI = /^(?:.*\/)?ligand_(.+)_crystal\.sdf$/i;

const durumlar = new Map();   // ek -> durum
let urller = [];              // indirme için üretilen blob: adresleri

const $ = (ad, ek) => document.getElementById(ad + (ek || ""));
const D = (ek) => durumlar.get(ek || "") || null;
const hata_metni = (e) => (e && e.message ? e.message : String(e));

/** Sayfada bu ekle bir 3B bölümü var mı? */
export function bolum_var(ek) { return !!$("poz-goruntu", ek); }

/** Bu molekülün pozu var mı? (Kart/tablo düğmesi buna bakıyor.) */
export function pozu_var(kimlik, ek) {
  const d = D(ek);
  return !!(d && d.tablo && d.tablo.has(String(kimlik)));
}

/**
 * Bölümü hazırla. Görüntüleyiciyi AÇMAZ.
 *
 * `kaynak`:
 *   ek       — id soneki ("" ya da "--egfr")
 *   dosyalar — [{ad, metin}] (elde varsa; `hesapla.html` böyle verir)
 *   yukle    — async () => [{ad, metin}] (yayındaki sayfa böyle verir;
 *              dosyalar ancak kullanıcı "aç" deyince iner)
 *   ozet     — yüklemeden önce ekranda yazacak cümle (kaç dosya, kaç kB)
 *   satirlar — aday tablosunun satırları (sıralama ve "pozu yok" sayısı)
 *   kunye    — koşumun künyesi (dürüstlük kutusundaki koşuma özel cümle)
 *   katalog  — `hesapla-hedefler.json` (hedefin uyarısı ORADAN gelir)
 */
export function hazirla(kaynak) {
  const ek = (kaynak && kaynak.ek) || "";
  if (!bolum_var(ek)) return;
  kapat(ek);
  durumlar.set(ek, {
    ek,
    yukle: (kaynak && kaynak.yukle) || null,
    satirlar: (kaynak && kaynak.satirlar) || [],
    kunye: (kaynak && kaynak.kunye) || {},
    katalog: (kaynak && kaynak.katalog) || null,
    ozet: (kaynak && kaynak.ozet) || "",
    tablo: new Map(), reseptor: null, kristal: null, etkilesim: null,
    gorunum: null, kimlik: null, poz_no: null, yuklendi: false,
  });
  if (kaynak && kaynak.dosyalar) {
    dosyalari_isle(ek, kaynak.dosyalar);
  } else {
    // Dosyalar henüz inmedi: ne olduğunu ÖZET cümlesi söylüyor. Boş
    // bırakmak "poz yok" diye okunurdu (kusur 35 ailesi).
    $("poz-not", ek).textContent = DEGER((kaynak && kaynak.ozet) || "");
    $("poz-ac", ek).disabled = false;
    $("poz-durum", ek).textContent =
      $("poz-durum", ek).textContent = T("poz.acinca-iner",
        "Açınca 3B kütüphanesi (579 kB) ve bu koşumun poz dosyaları iner; "
        + "hesap senin bilgisayarında yapılır.");
  }
  durustluk_yaz(ek);
}

/** İnen/elde olan dosyalardan durumu kur ve notları yaz. */
function dosyalari_isle(ek, dosyalar) {
  const d = D(ek);
  if (!d) return;
  // A72/2: dosya listesi SAKLANIYOR. Notlar dil degisince yeniden
  // yazilmali, ama yeniden yazmak icin ayni listeye gerek var; yoksa
  // 3B bolumunun notlari tek dilde donup kalirdi.
  d.son_dosyalar = dosyalar;
  const metin = (ad) => {
    const x = dosyalar.find((y) => y.ad === ad || y.ad.endsWith("/" + ad));
    return x ? x.metin : null;
  };
  const kristal_dosya = dosyalar.find((x) => KRISTAL_DESENI.test(x.ad));
  const top = metin(POZ_DOSYA.top);
  const best = metin(POZ_DOSYA.best);
  const sdf = top || best;
  const notlar = [];
  // En iyi poz dosyasında ligand başına TEK poz var; bunu söylemeden
  // tek poz göstermek "başka poz denenmedi" diye okunurdu.
  if (!top && best) {
    notlar.push(T("poz.yalnizca-en-iyi",
      "Bu koşum yalnızca EN İYİ pozu taşıyor (üç pozlu dosya A61/3a'dan "
      + "sonra üretiliyor): pozlar arasında geçilemez."));
  }
  d.reseptor = metin(POZ_DOSYA.reseptor);
  d.tablo = sdf ? POZ.poz_tablosu(sdf) : new Map();
  const etk = metin(POZ_DOSYA.etkilesim);
  d.etkilesim = etk ? POZ.etkilesim_oku(etk) : null;
  d.kristal = kristal_dosya
    ? { ad: (KRISTAL_DESENI.exec(kristal_dosya.ad) || [])[1] || "kristal",
        metin: kristal_dosya.metin }
    : null;
  d.yuklendi = true;

  // Sıralama aday tablosundakiyle aynı olsun; tabloda olmayan pozlar sona.
  const sirali = [];
  const kalan = new Set(d.tablo.keys());
  for (const r of d.satirlar) {
    const k = String(r.ligand_id);
    if (kalan.has(k)) { sirali.push(k); kalan.delete(k); }
  }
  for (const k of kalan) sirali.push(k);
  const sec = $("poz-ligand", ek);
  while (sec.firstChild) sec.removeChild(sec.firstChild);
  for (const k of sirali) {
    const o = document.createElement("option");
    o.value = k;
    o.textContent = `${k} (${d.tablo.get(k).length} poz)`;
    sec.appendChild(o);
  }

  if (!sdf || !d.reseptor) {
    // HANGİSİNİN eksik olduğu yazılıyor: "dosyalar yok" demek, neyin
    // aranacağını söylemez. İkisi birden eksikse ikisi de yazılıyor.
    const eksik = [];
    if (!sdf) {
      eksik.push(T("poz.eksik-poz-dosyasi", "poz dosyası ({ad})",
        { ad: POZ_DOSYA.top }));
    }
    if (!d.reseptor) {
      eksik.push(T("poz.eksik-reseptor", "reseptör dosyası ({ad})",
        { ad: POZ_DOSYA.reseptor }));
    }
    notlar.push(T("poz.gereken-yok",
      "Bu koşumda 3B için gereken {liste} yok; sebebi bu sayfadaki "
      + "eksikler satırında yazıyor.",
      { liste: eksik.join(T("poz.ve", " ve ")) }));
  } else {
    notlar.push(T("poz.kac-molekul", "{n} molekülün pozu var.",
      { n: d.tablo.size }));
    const pozsuz = d.satirlar.filter(
      (r) => !d.tablo.has(String(r.ligand_id))).length;
    if (pozsuz) {
      notlar.push(T("poz.yerlestirilmedi",
        "Tablodaki {n} molekül YERLEŞTİRİLMEDİ (yerleştirme pahalı olduğu "
        + "için yalnızca kapıdan geçen ilk moleküller yerleştirilir); onların "
        + "pozu yok, bu bir hata değil.", { n: pozsuz }));
    }
    if (!d.kristal) {
      notlar.push(T("poz.kristal-yok",
        "Kristaldeki gerçek ilaç burada yok: bindirme yapılamaz."));
    }
    if (!d.etkilesim) {
      notlar.push(T("poz.etkilesim-dosyasi-yok",
        "Etkileşim dosyası burada yok: çizgiler çizilemez."));
    }
  }
  $("poz-not", ek).textContent = notlar.join(" ");
  $("poz-ac", ek).disabled = !(sdf && d.reseptor);
  $("poz-durum", ek).textContent = (sdf && d.reseptor)
    ? T("poz.kutuphane-bir-kez",
        "3B kütüphanesi (579 kB) bir kez iner; hesap senin bilgisayarında "
        + "yapılır.")
    : "";
  durustluk_yaz(ek);
}

/** Dürüstlük kutusunun koşuma özel kısmı. */
function durustluk_yaz(ek) {
  const d = D(ek);
  const k = (d && d.kunye) || {};
  const parcalar = [];
  // Hedefin UYARISI KATALOGDAN: protokol doğrulamasını geçmeyen hedefte
  // (örneğin ca2) o cümle oradan gelir. Sayfaya elle yazsaydık, bir
  // hedefin durumu değişince burası sessizce yanlış kalırdı.
  const hedefler = (d && d.katalog && d.katalog.hedefler) || [];
  const h = hedefler.find((x) => x.anahtar === k.hedef_anahtari);
  // A72/4: katalogdan ve kunyeden gelen cumleler DEGER: `deger()` onlari
  // metinden bulup ceviriyor, karsiligi yoksa aynen birakiyor.
  if (h && h.uyari) parcalar.push("⚠ " + DEGER(h.uyari));
  if (k.hedef_notu) parcalar.push(DEGER(String(k.hedef_notu)));
  parcalar.push(T("poz.vina-tahmin",
    "Pozu Vina hesapladı; skor bir TAHMİNDİR ve moleküller arasında "
    + "kabaca karşılaştırmak içindir."));
  if (d && d.etkilesim && d.etkilesim.hangi_poz != null) {
    parcalar.push(T("poz.etkilesim-hangi-poz",
      "Etkileşim çizgileri yalnızca {no}. poz için çıkarıldı (aşama 5 onu "
      + "inceledi).", { no: d.etkilesim.hangi_poz }));
  }
  parcalar.push(T("poz.hidrojen",
    "Hidrojenler dosyalarda duruyor, ekranda varsayılan gizli."));
  $("poz-durustluk-ek", ek).textContent = parcalar.join(" ");
}

/** Bölümü kapat ve belleği bırak. */
/** Dil degisince NOTLARI yeniden yaz.
 *
 * 3B GORUNTULEYICIYE DOKUNMUYOR: `hazirla`yi yeniden cagirmak goruntuyu
 * sifirlar ve kullanici actigi molekulu kaybederdi. Yalnizca metinler
 * yeniden yaziliyor; sayilar ayni dosyalardan okunuyor.
 */
export function yazilari_yenile(ek) {
  const d = D(ek);
  if (!d) return;
  if (d.son_dosyalar) {
    dosyalari_isle(ek, d.son_dosyalar);
    return;
  }
  // A72/4: dosyalar HENÜZ İNMEDİYSE de açılıştaki üç yazı yenileniyor
  // (özet, "açınca iner", dürüstlük kutusu). Önce erken dönülüyordu ve
  // yayındaki sayfada bu yazılar dil değişince Türkçe kalıyordu.
  if (d.gorunum || d.yuklendi) return;
  $("poz-not", ek).textContent = DEGER(d.ozet || "");
  $("poz-durum", ek).textContent = T("poz.acinca-iner",
    "Açınca 3B kütüphanesi (579 kB) ve bu koşumun poz dosyaları iner; "
    + "hesap senin bilgisayarında yapılır.");
  durustluk_yaz(ek);
}

export function kapat(ek) {
  ek = ek || "";
  if (!bolum_var(ek)) return;
  const d = D(ek);
  if (d && d.gorunum) {
    POZ.temizle(d.gorunum);
    try { d.gorunum.g.clear(); } catch (e) { /* zaten kapandı */ }
  }
  if (!durumlar.size || durumlar.size === 1) {
    for (const u of urller) URL.revokeObjectURL(u);
    urller = [];
  }
  durumlar.delete(ek);
  $("poz-alan", ek).classList.add("gizli");
  const g = $("poz-goruntu", ek);
  while (g.firstChild) g.removeChild(g.firstChild);
  for (const ad of ["poz-not", "poz-durum", "poz-bilgi", "poz-durustluk-ek"]) {
    if ($(ad, ek)) $(ad, ek).textContent = "";
  }
  const pz = $("poz-pozlar", ek);
  while (pz.firstChild) pz.removeChild(pz.firstChild);
}

/** "3B'yi aç": gerekiyorsa dosyaları indir, kütüphaneyi yükle, çiz. */
export async function ac(kimlik, ek) {
  ek = ek || "";
  const d = D(ek);
  if (!d) return;
  $("poz-ac", ek).disabled = true;
  try {
    if (!d.yuklendi && d.yukle) {
      $("poz-durum", ek).textContent = T("poz.dosyalar-iniyor",
        "Poz dosyaları iniyor…");
      dosyalari_isle(ek, await d.yukle());
      if (!d.reseptor) return;            // sebebi `dosyalari_isle` yazdı
    }
    $("poz-durum", ek).textContent = POZ.kutuphane_hazir()
      ? T("poz.hazirlaniyor", "3B hazırlanıyor…")
      : T("poz.kutuphane-iniyor", "3B kütüphanesi indiriliyor (579 kB)…");
    // SIRA ÖNEMLİ: alan ÖNCE görünür oluyor. Gizli (display:none) bir
    // kutuda kurulan WebGL tuvali 0×0 piksel oluyor ve hiçbir şey
    // görünmüyor — çökmeden, sessizce (bu oturumda ölçüldü).
    $("poz-alan", ek).classList.remove("gizli");
    if (!d.gorunum) {
      d.gorunum = await POZ.gorunum_kur($("poz-goruntu", ek), d.reseptor);
    }
    $("poz-durum", ek).textContent = "";
    $("poz-ac", ek).textContent = T("poz.yenile", "3B görüntüleyiciyi yenile");
    const sec = $("poz-ligand", ek);
    if (kimlik && d.tablo.has(kimlik)) sec.value = kimlik;
    await ciz(sec.value, null, ek);
  } catch (e) {
    // Sessiz başarısızlık YOK: neden açılmadığı yazılıyor.
    $("poz-durum", ek).textContent = T("poz.acilamadi",
      "3B açılamadı: {hata} — poz dosyaları yerinde duruyor, başka bir "
      + "programla açılabilir.", { hata: hata_metni(e) });
  } finally {
    $("poz-ac", ek).disabled = false;
  }
}

/** Seçili molekülü ve pozu çiz. `no` null ise en iyi poz. */
export async function ciz(kimlik, no, ek) {
  ek = ek || "";
  const d = D(ek);
  if (!d || !d.gorunum) return;
  const liste = d.tablo.get(kimlik);
  if (!liste || !liste.length) {
    $("poz-bilgi", ek).textContent = T("poz.molekul-pozu-yok",
      "{ad} için poz yok.", { ad: kimlik });
    return;
  }
  const secili = liste.find((x) => x.no === no)
    || liste.find((x) => x.en_iyi) || liste[0];
  d.kimlik = kimlik; d.poz_no = secili.no;
  const g = d.gorunum;
  POZ.temizle(g);
  // Reseptörün temel biçimi her çizimde sıfırlanıyor: önceki molekülün
  // rezidü çubukları ekranda kalmasın.
  g.reseptor.setStyle({}, { cartoon: { color: "#5c6b7a", opacity: 0.85 } });
  const hidrojen = $("poz-hidrojen", ek).checked;
  const m = POZ.ligand_ekle(g, secili.ham, POZ.RENK.aday, hidrojen);

  // RENK NE ANLAMA GELİYOR: ekranda iki molekül birden olabiliyor
  // (aday + kristaldeki gerçek ilaç). Hangisinin hangisi olduğunu
  // yazmazsak, bindirmeye bakan kişiyi yanıltır.
  const bilgi = [T("poz.mavi", "Mavi: adayın pozu.")];
  if ($("poz-kristal", ek).checked) {
    if (d.kristal) {
      POZ.ligand_ekle(g, d.kristal.metin, POZ.RENK.kristal, hidrojen);
      bilgi.push(T("poz.turuncu",
        "Turuncu: kristaldeki gerçek ilaç ({ad}) — deneyle ölçülmüş yapı, "
        + "tahmin değil.", { ad: d.kristal.ad }));
    } else {
      bilgi.push(T("poz.kristal-bindirilemedi",
        "Kristaldeki gerçek ilaç burada yok, bindirilemedi."));
    }
  }
  bilgi.push(POZ.skor_metni(secili));
  if (secili.en_iyi) {
    bilgi.push(T("poz.en-iyi-poz", "Bu, bu molekülün EN İYİ pozu."));
  }
  else bilgi.push(`Bu ${secili.no}. poz; en iyisi ` +
                  `${(liste.find((x) => x.en_iyi) || liste[0]).no}. poz.`);

  // --- etkileşimler: YALNIZCA dosyanın söylediği poz için
  const etk = d.etkilesim;
  const liste_e = etk && etk.ligandlar.get(kimlik);
  if ($("poz-etkilesim", ek).checked || $("poz-rezidu", ek).checked) {
    if (!etk) {
      bilgi.push(T("poz.etkilesim-yok", "Etkileşim dosyası yok."));
    } else if (!liste_e) {
      bilgi.push(T("poz.etkilesim-kaydi-yok",
        "Bu molekül için etkileşim kaydı yok (PLIP raporu üretilememiş "
        + "olabilir)."));
    } else if (etk.hangi_poz != null && etk.hangi_poz !== secili.no) {
      bilgi.push(T("poz.etkilesim-baska-poz",
        "Etkileşimler {hangi}. poz için çıkarıldı, ekranda {simdiki}. poz "
        + "var: çizgiler GÖSTERİLMİYOR, çünkü bu poza ait değiller.",
        { hangi: etk.hangi_poz, simdiki: secili.no }));
    } else {
      if ($("poz-etkilesim", ek).checked) {
        const c = POZ.etkilesim_ciz(g, liste_e);
        bilgi.push(T("poz.cizilen", "{n} etkileşim çizildi.",
          { n: c.cizilen }));
        if (c.koordinatsiz) {
          bilgi.push(T("poz.koordinatsiz",
            "{n} etkileşimin koordinatı dosyada yok, o çizgiler çizilemedi.",
            { n: c.koordinatsiz }));
        }
      }
      if ($("poz-rezidu", ek).checked) {
        const r = POZ.rezidu_etiketle(g, liste_e);
        bilgi.push(T("poz.etiketlenen", "{n} rezidü adıyla etiketlendi.",
          { n: r.etiketlenen }));
        if (r.bulunamayan) {
          bilgi.push(T("poz.bulunamayan",
            "{n} rezidü reseptör dosyasında bulunamadı.", { n: r.bulunamayan }));
        }
      }
    }
  }

  // Önce ligandı ortala, sonra GERİ ÇEK: yalnızca liganda yakınlaşınca
  // cebin kendisi ekrandan taşıyor ve "nereye oturmuş" sorusu görünmüyor.
  g.g.zoomTo({ model: m });
  g.g.zoom(0.45);
  g.g.render();

  if ($("poz-yuzey", ek).checked) {
    $("poz-bilgi", ek).textContent = bilgi.join(" ") + " "
      + T("poz.cep-hesaplaniyor", "Cep yüzeyi hesaplanıyor…");
    // Tarayıcıya BOYAMA FIRSATI ver: yüzey hesabı ana iş parçacığında
    // oluyor ve beklemeden başlatsak "hesaplanıyor" yazısı hiç
    // görünmeden ekran donardı.
    await new Promise((r) => setTimeout(r, 50));
    const t0 = Date.now();
    try {
      await POZ.yuzey_ciz(g, m);
      bilgi.push(T("poz.cep-yuzeyi",
        "Cep yüzeyi: ligandın 8 Å yakınındaki reseptör atomları ({sn} sn "
        + "sürdü; hesap senin bilgisayarında yapıldı).",
        { sn: ((Date.now() - t0) / 1000).toFixed(1) }));
    } catch (e) {
      bilgi.push(T("poz.cep-cizilemedi", "Cep yüzeyi çizilemedi: {hata}",
        { hata: hata_metni(e) }));
    }
    g.g.render();
  }
  dugmeleri_ciz(liste, secili, ek);
  $("poz-bilgi", ek).textContent = bilgi.join(" ");
}

/** Poz düğmeleri: her pozun kendi skoru yanında, en iyisi işaretli. */
function dugmeleri_ciz(liste, secili, ek) {
  const yer = $("poz-pozlar", ek);
  while (yer.firstChild) yer.removeChild(yer.firstChild);
  for (const x of liste) {
    const b = document.createElement("button");
    b.type = "button";
    const skor = x.skor == null ? "skor yok" : x.skor.toFixed(2);
    b.textContent = `${x.no}. poz · ${skor}` + (x.en_iyi ? " ★ en iyi" : "");
    b.setAttribute("aria-pressed", x === secili ? "true" : "false");
    b.addEventListener("click", () => ciz(D(ek).kimlik, x.no, ek));
    yer.appendChild(b);
  }
}

/** Kart ya da tablo satırından "3B'de göster". */
export function git(kimlik, ek) {
  ek = ek || "";
  if (!pozu_var(kimlik, ek)) return;
  $("poz-ligand", ek).value = kimlik;
  // 3B kendi sekmesinde duruyor (A62): önce o sekmeyi aç, yoksa düğme
  // "hiçbir şey yapmadı" gibi görünür.
  if (window.OnkoSekme) window.OnkoSekme.gorunur_yap($("poz-goruntu", ek));
  if (D(ek).gorunum) {
    ciz(kimlik, null, ek);
    $("poz-goruntu", ek).scrollIntoView({ block: "center" });
  } else {
    ac(kimlik, ek);
  }
}

function indir(icerik, tur, ad) {
  const url = URL.createObjectURL(new Blob([icerik], { type: tur }));
  urller.push(url);
  const a = document.createElement("a");
  a.href = url; a.download = ad;
  document.body.appendChild(a); a.click(); a.remove();
}

function png(ek) {
  const d = D(ek);
  if (!d || !d.gorunum) return;
  const uri = d.gorunum.g.pngURI();
  const ham = atob(uri.split(",")[1] || "");
  const bayt = new Uint8Array(ham.length);
  for (let i = 0; i < ham.length; i += 1) bayt[i] = ham.charCodeAt(i);
  indir(bayt, "image/png", `onkosilico-poz-${d.kimlik}-${d.poz_no}.png`);
}

function sdf(ek) {
  const d = D(ek);
  if (!d || !d.kimlik) return;
  const p = (d.tablo.get(d.kimlik) || []).find((x) => x.no === d.poz_no);
  // İNDİRİLEN DOSYA KOŞUMDAKİNİN AYNISI: yeniden üretilmiyor, koordinata
  // dokunulmuyor (A61/3a kayıpsızlık ilkesi).
  if (p) indir(p.ham, "chemical/x-mdl-sdfile", `${d.kimlik}-poz${p.no}.sdf`);
}

function pdb(ek) {
  const d = D(ek);
  if (d && d.reseptor) indir(d.reseptor, "chemical/x-pdb", POZ_DOSYA.reseptor);
}

/**
 * Tam ekran (A62). Arat: "küçük bir ekrana sıkışmasını istemiyorum."
 *
 * KENDİ BÜYÜTMEMİZ, tarayıcının Fullscreen API'si DEĞİL. Sebebi ölçüldü:
 * sayfa bir çerçeve içinde açıldığında (önizleme penceresi, gömülü
 * görünüm) `requestFullscreen()` ne açılıyor ne de hata veriyor — düğme
 * sessizce hiçbir şey yapmış olmuyor. Kutuyu pencerenin tamamına
 * yaymak her yerde çalışıyor ve Esc ile kapanıyor.
 */
function tam_ekran(ek) {
  const kutu = $("poz-goruntu", ek);
  const tus = $("poz-tam", ek);
  if (!kutu) return;
  const acik = kutu.classList.toggle("poz-genis");
  if (tus) {
    tus.textContent = acik ? T("poz.tam-ekrandan-cik", "Tam ekrandan çık")
                           : T("poz.tam-ekran", "Tam ekran");
  }
  $("poz-durum", ek).textContent = acik
    ? T("poz.tam-ekran-notu",
        "Tam ekran: çıkmak için Esc'e bas ya da aynı düğmeye tekrar tıkla.")
    : "";
  olcuyu_tazele(ek);
}

/** Pencere boyu değişince 3Dmol'ün tuvali de ölçülmeli, yoksa görüntü
 *  gerilir ya da kenarda boşluk kalır. */
function olcuyu_tazele(ek) {
  const d = D(ek);
  if (!d || !d.gorunum) return;
  try { d.gorunum.g.resize(); d.gorunum.g.render(); } catch (e) { /* kapandı */ }
}

/** Düğmeleri bağla (bölüm başına bir kez). Satır içi betik YOK (CSP). */
export function olaylari_bagla(ek) {
  ek = ek || "";
  if (!bolum_var(ek)) return;
  $("poz-ac", ek).addEventListener("click", () => ac(null, ek));
  $("poz-ligand", ek).addEventListener(
    "change", () => ciz($("poz-ligand", ek).value, null, ek));
  for (const ad of ["poz-kristal", "poz-etkilesim", "poz-rezidu",
                    "poz-yuzey", "poz-hidrojen"]) {
    $(ad, ek).addEventListener("change", () => {
      const d = D(ek);
      if (d && d.gorunum && d.kimlik) ciz(d.kimlik, d.poz_no, ek);
    });
  }
  if ($("poz-tam", ek)) {
    $("poz-tam", ek).addEventListener("click", () => tam_ekran(ek));
  }
  // Tam ekrana girip çıkınca ve pencere boyu değişince tuval yeniden
  // ölçülüyor (3Dmol tuvali kendiliğinden büyümüyor).
  // Esc: büyütülmüş pencereyi kapatır (tarayıcının tam ekranında Esc
  // zaten çıkartıyor; kendi büyütmemizde bunu biz yapıyoruz).
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    const kutu = $("poz-goruntu", ek);
    if (kutu && kutu.classList.contains("poz-genis")) tam_ekran(ek);
  });
  window.addEventListener("resize", () => olcuyu_tazele(ek));
  $("poz-png", ek).addEventListener("click", () => png(ek));
  $("poz-sdf", ek).addEventListener("click", () => sdf(ek));
  $("poz-pdb", ek).addEventListener("click", () => pdb(ek));
}

/**
 * Yayındaki sayfa için: poz dosyalarını sunucudan indir.
 *
 * Olmayan dosya SESSİZCE atlanmıyor: listeye girmiyor ve `dosyalari_isle`
 * eksik olanı adıyla yazıyor.
 */
export async function kaynagi_indir(kok, adlar) {
  const dosyalar = [];
  for (const ad of adlar) {
    try {
      const y = await fetch(kok + ad);
      if (!y.ok) continue;
      dosyalar.push({ ad, metin: await y.text() });
    } catch (e) { /* ağ hatası: dosya yokmuş gibi, sebebi ekranda yazılır */ }
  }
  return dosyalar;
}
