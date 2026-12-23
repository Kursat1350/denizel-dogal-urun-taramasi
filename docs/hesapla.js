// OnkoSilico — hesapla.html sayfa mantigi (DUZELTILECEKLER A43).
// Sifreleme: hesapla-sifre.js. Sunucu istemcisi: hesapla-istemci.js.
// Ekrana yazilan HER metin textContent ile yazilir (HTML olarak yorumlanmaz):
// sonuc ozeti isciden gelir ve ne icerdigine guvenilmez.
import * as S from "./hesapla-sifre.js";
import { Is, sunucu_adresi } from "./hesapla-istemci.js";
import { dosyayi_oku, csv_oku } from "./hesapla-dosya.js";

const SUNUCU = sunucu_adresi(location.search);
const is = new Is(SUNUCU);
const $ = (id) => document.getElementById(id);
const EN_COK_MOLEKUL = 1000;
const YOKLAMA_MS = 15000;     // 15 sn: Worker'in gunluk 100 bin istek butcesini yemesin
const YOKLAMA_EN_COK_MS = 120000;  // hicbir sey degismiyorsa 2 dakikaya kadar yavasla
const ISCI_CANLI_SN = 120;

let hedefler = [];
let adimlar = [];             // sade adim listesi (A33 adim 5 / A57)
let tahmin = null;            // olculen sure/eleme sabitleri (A57)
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
    return m + " — Sunucu bu özelliğe henüz geçmemiş (dağıtılmamış) ya da ulaşılamıyor olabilir.";
  }
  return m;
}

// --- hedefler --------------------------------------------------------------
async function hedefleri_yukle() {
  const y = await fetch("hesapla-hedefler.json");
  if (!y.ok) throw new Error("Hedef listesi yüklenemedi.");
  const d = await y.json();
  hedefler = d.hedefler;
  // A57: adim listesi ve olculen sabitler de ayni dosyadan geliyor. YOKSA
  // sayfa yine calisir, yalnizca "Ne olacak?" kutusu ve adim listesi
  // gorunmez -- eski bir dosyayla acilsa diye sessizce cokmuyoruz.
  adimlar = Array.isArray(d.adimlar) ? d.adimlar : [];
  tahmin = d.tahmin || null;
  const sec = $("hedef");
  for (const h of hedefler.filter((x) => x.rol === "ana")) {
    const o = document.createElement("option");
    o.value = h.anahtar;
    o.textContent = `${h.ad} — ${h.tam_ad}` + (h.uyari ? "  ⚠" : "") + (h.gbm_gerekceli ? "" : "  (yöntem örneği)");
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

function hedef_bilgisi() {
  const h = hedefler.find((x) => x.anahtar === $("hedef").value);
  // Eslesme YOKSA (liste bos geldi ya da varsayilan anahtar katalogda yok)
  // eskiden burada `h.gbm_gerekceli` ile COKUYORDU ve sayfa sessizce yarim
  // kaliyordu: hedef secici gorunur, ama hicbir dugme calismazdi.
  if (!h) {
    $("hedef-bilgi").textContent = "";
    $("hedef-uyari").classList.add("gizli");
    return;
  }
  $("hedef-bilgi").textContent = h.gbm_gerekceli
    ? "Glioblastomadaki rolü: " + h.gbm_rolu
    : "Bu hedefin glioblastomadaki rolü kaynaklı olarak gösterilemedi; katalogda bir yöntem örneği olarak duruyor.";
  const u = $("hedef-uyari");
  u.textContent = h.uyari;
  u.classList.toggle("gizli", !h.uyari);
}

// --- molekul girdisi -------------------------------------------------------
const SMILES_KARAKTER = /^[A-Za-z0-9@+\-\[\]()\\/=#$%.:*]+$/;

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
      sorunlar.push(`Satır ${i + 1}: SMILES biçimi geçersiz görünüyor.`);
      return;
    }
    ligandlar.push({ ad, smiles });
  });
  return { ligandlar, sorunlar };
}

function sayac_guncelle() {
  const { ligandlar, sorunlar } = molekulleri_ayikla($("molekuller").value);
  let m = `${ligandlar.length} molekül. En fazla ${EN_COK_MOLEKUL}. # ile başlayan satırlar atlanır.`;
  if (ligandlar.length > EN_COK_MOLEKUL) m += " SINIR AŞILDI.";
  if (sorunlar.length) m += ` ${sorunlar.length} satır biçim hatalı — aşağıda tek tek yazılı.`;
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
  $("sorun-basligi").textContent =
    `${sorunlar.length} satır atlandı — neden? (aç)`;
  for (const t of sorunlar.slice(0, 200)) {
    const li = document.createElement("li");
    li.textContent = t;
    liste.appendChild(li);
  }
  if (sorunlar.length > 200) {
    const li = document.createElement("li");
    li.textContent = `… ve ${sorunlar.length - 200} satır daha (ilk 200'ü gösteriliyor).`;
    liste.appendChild(li);
  }
  kutu.classList.remove("gizli");
}

// --- dosyadan yukleme ------------------------------------------------------
async function dosya_secildi(olay) {
  const dosya = olay.target.files && olay.target.files[0];
  if (!dosya) return;
  const d = $("dosya-durum");
  d.textContent = `"${dosya.name}" okunuyor…`;
  try {
    const { metin, sayi, not } = await dosyayi_oku(dosya);
    if (!sayi) {
      d.textContent = `"${dosya.name}" okundu ama hiç molekül çıkmadı. ${not}`;
      return;
    }
    $("molekuller").value = metin;
    sayac_guncelle();
    d.textContent = `"${dosya.name}": ${sayi} molekül okundu ve aşağıdaki kutuya yazıldı. ` +
      `${not} Dosyanın kendisi hiçbir yere gitmedi.` +
      (sayi > EN_COK_MOLEKUL
        ? ` DİKKAT: üst sınır ${EN_COK_MOLEKUL}; fazlasını kutudan silmen gerekiyor.` : "");
  } catch (e) {
    d.textContent = `"${dosya.name}" okunamadı: ${(e && e.message) || e}`;
  }
}

// --- hazir deneme kutuphanesi ----------------------------------------------
async function ornegi_kullan() {
  const n = $("ornek").value;
  const d = $("dosya-durum");
  if (!n) { d.textContent = "Önce listeden bir büyüklük seç."; return; }
  d.textContent = `${n} moleküllük deneme kütüphanesi indiriliyor…`;
  try {
    // Ayni siteden duran sabit bir dosya; anahtar ya da molekul BU ADRESE
    // GITMIYOR, yalnizca geliyor.
    const y = await fetch(`ornek_kutuphaneler/deneme_${n}_molekul.csv`);
    if (!y.ok) throw new Error(`Dosya alınamadı (HTTP ${y.status}).`);
    const { kayitlar, not } = csv_oku(await y.text());
    if (!kayitlar.length) throw new Error(not);
    $("molekuller").value = kayitlar
      .map((k) => (k.ad ? `${k.smiles} ${k.ad}` : k.smiles)).join("\n");
    sayac_guncelle();
    d.textContent = `Hazır kütüphane yüklendi: ${kayitlar.length} molekül (CMNPD, ` +
      `CC BY-NC-SA 4.0 — ticari kullanım yasak). Bunlar bir sonuç değil, deneme verisidir.`;
  } catch (e) {
    d.textContent = "Hazır kütüphane yüklenemedi: " + anlasilir(e);
  }
}

// --- "Ne olacak?" kutusu (A33 adim 3 / A57) --------------------------------
function kip_hizli_mi() {
  const r = document.querySelector('input[name="kip"]:checked');
  return !r || r.value !== "tam";
}

function sure_cumlesi(gecen) {
  if (!tahmin || !tahmin.yerlestirme_sn_ligand) {
    return "**Tahmini süre:** ölçüm yok, bu yüzden süre yazmıyoruz.";
  }
  if (kip_hizli_mi()) {
    return "**Tahmini süre:** prova (hızlı) ayarında yerleştirmenin ne kadar sürdüğü " +
      "**hiç ölçülmedi**, bu yüzden sayı vermiyoruz. Elimizdeki tek ölçüm tam ayara ait. " +
      "Prova tam koşumdan kısadır, ama ne kadar kısa olduğunu bilmiyoruz.";
  }
  const sn = gecen * tahmin.yerlestirme_sn_ligand;
  const dk = Math.round(sn / 60);
  const metin = dk >= 120 ? `~${(dk / 60).toFixed(1)} saat` : `~${dk} dakika`;
  return `**Tahmini süre:** yerleştirme adımı ${metin} sürebilir ` +
    `(${gecen} molekül × ligand başına ${tahmin.yerlestirme_sn_ligand} s). ` +
    "Öteki adımlar bunun üstüne biner. " +
    `**Bu sayı başka bir makinede ölçüldü** — ${tahmin.yerlestirme_olcum_notu} ` +
    "Colab'ın sana vereceği makine daha hızlı ya da daha yavaş olabilir.";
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
  const h = hedefler.find((x) => x.anahtar === $("hedef").value);
  const { ligandlar } = molekulleri_ayikla($("molekuller").value);
  const n = ligandlar.length;
  const parca = [];

  if (!n) {
    parca.push("**Henüz molekül girmedin.** Molekülleri girince burada bu koşumun " +
               "kaç molekülle, hangi kapıyla ve yaklaşık ne kadar süreceği yazacak.");
  }

  // 1) Kapi: hangisi, NEDEN, ve olculen gecme orani.
  if (h) {
    const oran = (tahmin && tahmin.kapi_gecme_orani) || {};
    let kapi;
    if (h.kapi_modu === "bbb") {
      kapi = `**Hangi kapı çalışacak:** ${h.kapi_adi}. ` +
        `**${h.ad}** beyinle ilgili bir hedef olduğu için moleküllerin kan-beyin ` +
        "bariyerini geçip geçemediğine bakılacak; geçemeyenler elenir. Ölçülen kütüphanede " +
        `bu kapıdan moleküllerin yaklaşık **%${oran.bbb ?? "?"}**'ü geçiyor.`;
    } else {
      kapi = `**Hangi kapı çalışacak:** ${h.kapi_adi}. ` +
        `**${h.ad}** beyin dışı bir hedef olduğu için kan-beyin bariyeri elemesi ` +
        "UYGULANMAZ — beyne geçmeyen bir molekül bu hedef için kusurlu değildir. Onun yerine " +
        "ağızdan alınan ilaçlara benzerlik aranıyor; ölçülen kütüphanede Lipinski'den " +
        `**%${oran.lipinski ?? "?"}**, Veber'den **%${oran.veber ?? "?"}** geçiyor.`;
    }
    kapi += ` **Neden bu kapı:** ${h.kapi_gerekcesi}`;
    if (h.kapi_kaynagi) kapi += ` **Kaynak:** ${h.kapi_kaynagi}`;
    parca.push(kapi);
  }

  // 2) Kac molekul elenebilir, kac tanesi yerlestirmeye gider.
  if (n && h) {
    const oran = (tahmin && tahmin.kapi_gecme_orani) || {};
    const yuzde = h.kapi_modu === "bbb" ? oran.bbb : oran.lipinski;
    const gecen = yuzde ? Math.max(1, Math.round((n * yuzde) / 100)) : n;
    parca.push(`**Kaç molekülle başlıyorsun:** ${n}. Ölçülen orana göre kapıdan kabaca ` +
      `**${gecen}** tanesi geçer, **${n - gecen}** tanesi burada elenir. Bu bir ` +
      "**tahmin**: senin moleküllerin ölçülen kütüphaneden farklı davranabilir. " +
      "Kapıdan geçenlerin **hepsi** yerleştirilir — bu yolda üst dilim seçilmez, " +
      "çünkü burada istenen eleme değil kontroldür.");
    parca.push(sure_cumlesi(gecen));
  } else if (h) {
    parca.push(sure_cumlesi(0));
  }

  // 3) Hicbir molekulu KAYBETMEYEN olcumler.
  parca.push("**Hiçbir molekülü kaybetmeyen ölçümler:** PAINS, Brenk, QED, " +
    "sentezlenebilirlik ve doğal ürün benzerliği her molekül için hesaplanır ama " +
    "**eleme yapmaz**: yalnızca sonuç tablosunda etiket olarak görünür, kararı sen verirsin.");

  // 4) Ilk kosumda inecek veri (A29).
  parca.push("**İlk koşumda indirme:** gereken programlar ve veri dosyaları Colab'a ilk kez " +
    "**birkaç gigabayt** olarak iner ve internet hızına göre uzun sürebilir. Colab oturumu " +
    "kapanırsa bu indirme **baştan** yapılır: oturum kalıcı değildir.");

  // 5) Colab'in ne GARANTI ETMEDIGI (A40 madde 6).
  parca.push("**Ücretsiz Colab ne garanti etmiyor:** oturum süresi, verilen makine ve ekran " +
    "kartı garanti değildir; Google oturumu istediği an kapatabilir. Oturum kapanırsa iş " +
    "**yarıda kalır** ve defteri yeniden çalıştırmak işi **baştan** koşturur — " +
    "kaldığı yerden devam yoktur. Sekmeyi kapatma, bilgisayarını uyutma.");

  // 6) Yan hedef taramasinin suresi.
  const yan = yan_hedefler_degeri();
  if (Array.isArray(yan) && yan.length) {
    parca.push(`**Yan hedef taraması:** ${yan.length} ek hedef seçtin. Her ek hedef taramayı ` +
      "yaklaşık yarım saat uzatır (yerelde ölçülen değer; Colab'da ölçülmedi).");
  } else if (Array.isArray(yan)) {
    parca.push("**Yan hedef taraması KAPALI.** Bu **“yan etkisi yok” demek değildir**: " +
      "yan etkilere hiç bakılmayacak ve sonuç sayfası bunu yazacak.");
  }

  for (const t of parca) kutu.appendChild(kalinli_paragraf(t));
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
  $("olustur").disabled = true;
  let j = null;
  try {
    j = await is.ac();
    await is.girdi_yaz(j.kod, j.anahtar, {
      surum: 1, hedef: $("hedef").value, ligandlar, yan_hedefler: yan,
      // A57: derinlik artik SAYFADAN geliyor. Eskiden yalnizca defterdeki
      // form kutusunda vardi ve VARSAYILANI "hizli" idi: yani sayfadan is
      // birakan herkes, haberi olmadan bir PROVA kosturuyordu. Alan yeni
      // oldugu icin surum artmadi -- eski bir isci bu alani gormezden gelir
      // (kendi varsayilanini kullanir), yeni isci eski bir iste alani
      // bulamazsa yine defterin kutusuna duser.
      hizli_mod: kip_hizli_mi(),
      olusturma: new Date().toISOString(),
    });
  } catch (e) {
    // Yarim kalan isi sunucuda BIRAKMA (girdisiz bir kayit gereksiz yer tutar).
    if (j) { try { await is.sil(j.kod, j.anahtar); } catch { /* sure dolunca silinir */ } }
    $("olustur").disabled = false;
    return hata_goster("İş oluşturulamadı: " + anlasilir(e));
  }
  aktif = { kod: j.kod, anahtar: j.anahtar };
  history.replaceState(null, "", "#" + j.dize);
  is_ekranini_ac(j.dize);
}

function is_ekranini_ac(dize) {
  $("form-bolumu").classList.add("gizli");
  $("onizleme").classList.add("gizli");
  $("is-bolumu").classList.remove("gizli");
  $("dize").textContent = dize;
  yokla();
}

// --- ilerleme --------------------------------------------------------------
const DURUM_METNI = {
  bekliyor: "İşçi bekleniyor — henüz kimse işi almadı.",
  calisiyor: "Çalışıyor.",
  bitti: "Bitti.",
  hata: "İşçi bir hata bildirdi.",
  iptal: "İptal edildi.",
};

async function yokla() {
  clearTimeout(zamanlayici);
  if (!aktif) return;
  try {
    const k = await is.kunye(aktif.kod, aktif.anahtar);
    son_kunye = k;
    $("durum").textContent = DURUM_METNI[k.durum] || k.durum;
    if (k.son_yoklama == null) {
      $("isci-durum").textContent = "Henüz hiçbir işçi bağlanmadı.";
    } else {
      const yas = Math.max(0, k.simdi - k.son_yoklama);
      $("isci-durum").textContent = yas <= ISCI_CANLI_SN
        ? `İşçi bağlı (son haber ${yas} sn önce).`
        : `İşçiden ${Math.round(yas / 60)} dakikadır haber yok — Colab oturumu kapanmış olabilir.`;
    }
    const p = k.ilerleme_duz;
    $("cubuk").style.width = `${p && Number.isFinite(p.yuzde) ? Math.min(100, Math.max(0, p.yuzde)) : 0}%`;
    $("ilerleme-mesaj").textContent = p
      ? `${p.asama != null ? "Aşama " + p.asama + ": " : ""}${p.mesaj || ""}`
      : (k.ilerleme_hatasi ? "İlerleme çözülemedi: " + k.ilerleme_hatasi : "");
    adim_listesini_ciz(p && Number.isFinite(p.asama) ? p.asama : null);
    if (k.durum === "bitti") await sonucu_goster();
    if (["bitti", "hata", "iptal"].includes(k.durum)) return;   // yoklamayi durdur
  } catch (e) {
    $("durum").textContent = "Durum alınamadı: " + anlasilir(e);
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
export function adim_listesini_ciz(simdiki) {
  const ol = $("adim-listesi");
  if (!ol || !adimlar.length) return;
  if (ol.dataset.kuruldu !== "1") {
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
      t.textContent = `Teknik ayrıntı: aşama ${a.no} — ${a.teknik}`;
      li.appendChild(t);
      ol.appendChild(li);
    }
    ol.dataset.kuruldu = "1";
  }
  for (const li of ol.children) {
    const no = Number(li.dataset.no);
    li.classList.toggle("simdi", simdiki != null && no === simdiki);
    li.classList.toggle("biten", simdiki != null && no < simdiki);
  }
}

async function sonucu_goster() {
  if (!son_kunye || $("sonuc-karti").dataset.yuklendi) return;
  $("sonuc-karti").classList.remove("gizli");
  const tablo = $("sonuc-tablo");
  try {
    if (son_kunye.ozet_boyut > 0) {
      const o = await is.ozet_oku(aktif.kod, aktif.anahtar);
      const satirlar = Array.isArray(o.adaylar) ? o.adaylar : [];
      if (satirlar.length) {
        const sutunlar = Object.keys(satirlar[0]);
        const bas = tablo.createTHead().insertRow();
        for (const s of sutunlar) { const th = document.createElement("th"); th.textContent = s; bas.appendChild(th); }
        const g = tablo.createTBody();
        for (const r of satirlar) {
          const tr = g.insertRow();
          for (const s of sutunlar) tr.insertCell().textContent = r[s] == null ? "" : String(r[s]);
        }
      }
      $("sonuc-not").textContent = Array.isArray(o.uyarilar) && o.uyarilar.length
        ? "İşçinin uyarıları: " + o.uyarilar.join(" · ") : "";
    } else {
      $("sonuc-not").textContent = "İşçi özet bırakmadı.";
    }
    if (son_kunye.sonuc_boyut > 0) $("indir").classList.remove("gizli");
    $("sonuc-karti").dataset.yuklendi = "1";
  } catch (e) {
    $("sonuc-not").textContent = "Sonuç çözülemedi: " + anlasilir(e);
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
  $("olustur").addEventListener("click", olustur);
  $("yenile").addEventListener("click", () => { yoklama_ms = YOKLAMA_MS; yokla(); });
  $("iptal").addEventListener("click", iptal_et);
  $("sil").addEventListener("click", sil_ve_kapat);
  $("indir").addEventListener("click", indir);
  $("kopyala").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText($("dize").textContent); $("kopyala").textContent = "Kopyalandı"; }
    catch { $("kopyala").textContent = "Kopyalanamadı — elle seç"; }
  });
  try { await hedefleri_yukle(); } catch (e) { hata_goster(anlasilir(e)); }
  ne_olacak_yenile();
  adim_listesini_ciz(null);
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
