/* OnkoSilico — 3B yerleştirme pozu görüntüleyici (A61/3b).
 *
 * BU DOSYA NE YAPIYOR. Sonuç paketinden çıkan yerleştirme dosyalarını
 * (A61/3a) okuyup ekranda 3B gösteriyor: adayın pozu, kristaldeki gerçek
 * ilaç, etkileşim çizgileri, cebin yüzeyi ve kilit rezidülerin adları.
 *
 * İKİYE AYRILMIŞ DURUMDA. Üst yarı SAF ayrıştırma (SDF/JSON okuma):
 * tarayıcı gerekmez, node ile test edilir. Alt yarı görüntüleyici:
 * 3Dmol.js'i kullanır, ancak tarayıcıda denenebilir.
 *
 * KÜTÜPHANE TEMBEL YÜKLENİYOR. `docs/vendor/3Dmol.es6-min.js` 579 kB;
 * sayfaya gelen herkese indirtmenin anlamı yok. Kullanıcı "3B'yi aç"
 * deyince bir kez iniyor. CSP'ye dokunulmadı: dosya sitenin kendi
 * klasöründe (`script-src 'self'`), CDN yok.
 *
 * HİÇBİR SAYI UYDURULMUYOR. Skor dosyadan gelir; yoksa "yok" yazar.
 * Etkileşimler yalnızca dosyanın söylediği poz için çizilir; başka poza
 * geçilince çizgiler kalkar ve SEBEBİ yazılır.
 */

// A72/2: ceviri yardimcisi. Gerekcesi `dil-metin.js`in basinda
// yazili (ozetle: dairesel bagimlilik olmasin diye ayri dosyada).
import { T } from "./dil-metin.js";

/** Poz dosyasındaki özellik adları (aşama 4 bunları yazıyor). */
export const OZ_LIGAND = "ligand_id";
export const OZ_POZ = "pose_index";
export const OZ_EN_IYI = "en_iyi";
export const OZ_SKOR = "vina_affinity";

/** Bir SDF metnini kayıtlara böl; her kayıt ham metni ve özellikleriyle.
 *
 * SDF'te kayıtlar `$$$$` ile ayrılır, özellikler `> <ad>` satırından
 * sonraki satır(lar)dır. Burada RDKit yok: yalnızca bu iki kuralı
 * okuyoruz, çünkü tarayıcıya kimya kütüphanesi indirmiyoruz.
 */
export function sdf_bol(metin) {
  const kayitlar = [];
  if (typeof metin !== "string" || !metin.trim()) return kayitlar;
  // Satır sonu ne olursa olsun (Windows/Unix) aynı sonucu verelim.
  const parcalar = metin.replace(/\r\n/g, "\n").split(/^\$\$\$\$\s*$/m);
  for (const p of parcalar) {
    if (!p.trim()) continue;
    const satirlar = p.replace(/^\n+/, "").split("\n");
    const ozellik = {};
    for (let i = 0; i < satirlar.length; i += 1) {
      const m = /^>\s+<([^>]+)>/.exec(satirlar[i]);
      if (!m) continue;
      const deger = [];
      for (let j = i + 1; j < satirlar.length && satirlar[j].trim() !== ""; j += 1) {
        deger.push(satirlar[j]);
      }
      ozellik[m[1]] = deger.join("\n").trim();
    }
    // Kaydı 3Dmol'e geri verirken `$$$$` gerekiyor: tek kayıtlık SDF.
    kayitlar.push({ ham: p.replace(/^\n+/, "").replace(/\n+$/, "") + "\n$$$$\n",
                    ozellik });
  }
  return kayitlar;
}

/** Ligand kimliğine göre poz listesi: her pozun sırası, skoru, en iyi mi.
 *
 * Sıralama DOSYADAN gelir, burada yeniden sıralanmaz: "en iyi" bilgisini
 * aşama 4 yazdı (`en_iyi=1`), sayfa TAHMİN ETMİYOR. Kayıtta sıra yoksa
 * dosyadaki görünme sırası kullanılıyor ve bu bir varsayım olduğu için
 * `sira_varsayildi` ile işaretleniyor.
 */
export function poz_tablosu(metin) {
  const tablo = new Map();
  for (const k of sdf_bol(metin)) {
    const kimlik = (k.ozellik[OZ_LIGAND] || "").trim();
    if (!kimlik) continue;
    const dizi = tablo.get(kimlik) || [];
    const ham_no = parseInt(k.ozellik[OZ_POZ], 10);
    const skor = parseFloat(k.ozellik[OZ_SKOR]);
    dizi.push({
      no: Number.isFinite(ham_no) ? ham_no : dizi.length + 1,
      sira_varsayildi: !Number.isFinite(ham_no),
      skor: Number.isFinite(skor) ? skor : null,
      en_iyi: String(k.ozellik[OZ_EN_IYI] || "") === "1",
      ham: k.ham,
    });
    tablo.set(kimlik, dizi);
  }
  for (const dizi of tablo.values()) dizi.sort((a, b) => a.no - b.no);
  return tablo;
}

/** Etkileşim dosyasını (A61/3a `interactions.json`) oku.
 *
 * Dönen `hangi_poz` ÖNEMLİ: aşama 5 etkileşimleri yalnızca en iyi poz
 * için çıkarıyor. Bu sayı olmasaydı görüntüleyici 2. pozu gösterirken 1.
 * pozun çizgilerini çizerdi ve kimse farkı anlamazdı.
 */
export function etkilesim_oku(metin) {
  const bos = { hangi_poz: null, ligandlar: new Map(), raporsuz: [], not: "" };
  let d;
  try {
    d = JSON.parse(typeof metin === "string" ? metin : "");
  } catch (e) {
    return bos;
  }
  if (!d || typeof d !== "object") return bos;
  const ligandlar = new Map();
  for (const [kimlik, kayit] of Object.entries(d.ligandlar || {})) {
    const liste = Array.isArray(kayit && kayit.etkilesimler) ? kayit.etkilesimler : [];
    const temiz = [];
    for (const e of liste) {
      if (!e || !e.residue) continue;
      temiz.push({
        tur: String(e.type || "?"),
        rezidu: String(e.residue),
        zincir: String(e.chain || ""),
        // Mesafe ya da koordinat yoksa null: UYDURULMUYOR, o çizgi
        // çizilmiyor ve sayısı ekranda "koordinatı olmayan" diye yazılıyor.
        mesafe: Number.isFinite(e.mesafe) ? e.mesafe : null,
        ligand_xyz: _xyz(e.ligand_xyz),
        protein_xyz: _xyz(e.protein_xyz),
      });
    }
    ligandlar.set(kimlik, temiz);
  }
  return {
    hangi_poz: Number.isFinite(d.hangi_poz) ? d.hangi_poz : null,
    ligandlar,
    raporsuz: Array.isArray(d.raporsuz) ? d.raporsuz.map(String) : [],
    not: typeof d.not === "string" ? d.not : "",
  };
}

function _xyz(v) {
  if (!Array.isArray(v) || v.length !== 3) return null;
  const s = v.map(Number);
  return s.every((x) => Number.isFinite(x)) ? s : null;
}

/** "MET769" -> {ad:"MET", no:769}. Tutmazsa null (uydurmuyoruz). */
export function rezidu_ayikla(metin) {
  const m = /^([A-Za-z]{1,4})(-?\d+)([A-Za-z]?)$/.exec(String(metin || "").trim());
  if (!m) return null;
  return { ad: m[1].toUpperCase(), no: parseInt(m[2], 10) };
}

/** Pozun ekranda yazılacak skor metni. Skor yoksa "yok" — boş bırakmak
 *  "skor sıfır" ya da "ölçülmedi" diye okunurdu (kusur 35 ailesi). */
export function skor_metni(poz) {
  if (!poz || poz.skor == null) {
    return T("poz.vina-skoru-yok", "Vina skoru: yok (dosyada yazmıyor)");
  }
  return `Vina skoru: ${poz.skor.toFixed(2)} kcal/mol`;
}

/* ======================================================================
 * GÖRÜNTÜLEYİCİ
 * ==================================================================== */

let _kutuphane = null;

/** 3Dmol.js'i bir kez yükle. Tembel: 579 kB, yalnızca istenince iner. */
export async function kutuphaneyi_yukle() {
  if (!_kutuphane) _kutuphane = await import("./vendor/3Dmol.es6-min.js");
  return _kutuphane;
}

/** Yüklenmiş mi? (Düğme yazısını değiştirmek için; yükleme BAŞLATMAZ.) */
export function kutuphane_hazir() { return _kutuphane !== null; }

export const RENK = {
  aday: "#4FC3F7",        // adayın pozu
  kristal: "#FFB74D",     // kristaldeki gerçek ilaç
  etkilesim: "#E57373",   // etkileşim çizgisi
  yuzey: "#9E9E9E",       // cep yüzeyi
};

/**
 * Görüntüleyiciyi kur. `yer` boş bir div; içine WebGL tuvali konur.
 *
 * Reseptör BİR KEZ yükleniyor: bütün adaylar aynı cebe oturuyor, her
 * seçimde proteini yeniden okumak sayfayı boşuna yavaşlatırdı.
 */
export async function gorunum_kur(yer, reseptor_metni) {
  const mol = await kutuphaneyi_yukle();
  const g = mol.createViewer(yer, { backgroundColor: "#11161c" });
  g.addModel(reseptor_metni, "pdb");
  g.setStyle({}, { cartoon: { color: "#5c6b7a", opacity: 0.85 } });
  return { mol, g, reseptor: g.getModel(0), ekler: [], etiketler: [], yuzeyler: [] };
}

/** Ekrandaki ligandları/çizgileri/etiketleri temizle (reseptör kalır). */
export function temizle(gorunum) {
  for (const m of gorunum.ekler) gorunum.g.removeModel(m);
  gorunum.ekler = [];
  for (const e of gorunum.etiketler) gorunum.g.removeLabel(e);
  gorunum.etiketler = [];
  gorunum.g.removeAllShapes();
  for (const y of gorunum.yuzeyler) {
    try { gorunum.g.removeSurface(y); } catch (e) { /* zaten gitti */ }
  }
  gorunum.yuzeyler = [];
}

/** Bir SDF kaydını (tek poz) ekle ve çubuk olarak çiz. */
export function ligand_ekle(gorunum, sdf_metni, renk, hidrojen) {
  const m = gorunum.g.addModel(sdf_metni, "sdf");
  gorunum.ekler.push(m);
  // HİDROJEN VARSAYILAN GİZLİ (Arat'ın kararı): pakette duruyor, ekranı
  // kalabalıklaştırmasın diye gösterilmiyor; kullanıcı açabiliyor.
  const sec = hidrojen ? {} : { not: { elem: "H" } };
  // DIKKAT: `colorscheme: null` yazilmamali. 3Dmol o alani NESNE sanip
  // `.prop` okuyor ve "Cannot read properties of null" ile cokuyor --
  // atomu olmayan bir molekulde fark edilmiyor, gercek molekulde cokuyor
  // (bu oturumda olculdu). Tek renk icin yalnizca `color` yeter.
  m.setStyle(sec, { stick: { radius: 0.17, color: renk } });
  if (!hidrojen) m.setStyle({ elem: "H" }, {});
  return m;
}

/** Etkileşimleri kesik çizgi + mesafe etiketi olarak çiz. */
export function etkilesim_ciz(gorunum, etkilesimler) {
  let cizilen = 0, koordinatsiz = 0;
  for (const e of etkilesimler) {
    if (!e.ligand_xyz || !e.protein_xyz) { koordinatsiz += 1; continue; }
    gorunum.g.addCylinder({
      start: { x: e.ligand_xyz[0], y: e.ligand_xyz[1], z: e.ligand_xyz[2] },
      end: { x: e.protein_xyz[0], y: e.protein_xyz[1], z: e.protein_xyz[2] },
      radius: 0.06, dashed: true, fromCap: 1, toCap: 1, color: RENK.etkilesim,
    });
    const orta = {
      x: (e.ligand_xyz[0] + e.protein_xyz[0]) / 2,
      y: (e.ligand_xyz[1] + e.protein_xyz[1]) / 2,
      z: (e.ligand_xyz[2] + e.protein_xyz[2]) / 2,
    };
    // Mesafe yoksa ETIKET DE YOK: "0.00 Å" yazmak uydurmak olurdu.
    if (e.mesafe != null) {
      gorunum.etiketler.push(gorunum.g.addLabel(
        `${e.tur} ${e.mesafe.toFixed(2)} Å`,
        { position: orta, fontSize: 10, backgroundOpacity: 0.65,
          backgroundColor: "#000000", fontColor: "#ffd9d9" }));
    }
    cizilen += 1;
  }
  return { cizilen, koordinatsiz };
}

/** Etkileşimdeki rezidüleri adlarıyla etiketle ve çubuk olarak göster. */
export function rezidu_etiketle(gorunum, etkilesimler) {
  const gorulen = new Set();
  let etiketlenen = 0, bulunamayan = 0;
  for (const e of etkilesimler) {
    const r = rezidu_ayikla(e.rezidu);
    if (!r) { bulunamayan += 1; continue; }
    const anahtar = `${e.zincir}:${r.no}`;
    if (gorulen.has(anahtar)) continue;
    gorulen.add(anahtar);
    const sec = { resi: r.no, not: { elem: "H" } };
    if (e.zincir) sec.chain = e.zincir;
    const atomlar = gorunum.reseptor.selectedAtoms(sec);
    if (!atomlar.length) { bulunamayan += 1; continue; }
    gorunum.reseptor.setStyle(sec, {
      cartoon: { color: "#5c6b7a", opacity: 0.85 },
      stick: { radius: 0.11, colorscheme: "whiteCarbon" },
    });
    gorunum.etiketler.push(gorunum.g.addLabel(e.rezidu, {
      position: _ortalama(atomlar), fontSize: 11, backgroundOpacity: 0.6,
      backgroundColor: "#000000", fontColor: "#d7f0ff",
    }));
    etiketlenen += 1;
  }
  return { etiketlenen, bulunamayan };
}

function _ortalama(atomlar) {
  let x = 0, y = 0, z = 0;
  for (const a of atomlar) { x += a.x; y += a.y; z += a.z; }
  const n = atomlar.length || 1;
  return { x: x / n, y: y / n, z: z / n };
}

/** Cebin yüzeyi: ligandın 8 Å yakınındaki reseptör atomları.
 *
 * Bütün proteinin yüzeyini çıkarmak hem yavaş hem anlamsız: bakılan yer
 * cep. Kütüphane işçi (Worker) kullanamadığı için (CSP'de `worker-src`
 * yok, A61/3a'da ölçüldü) hesap ana iş parçacığında yapılıyor; bu yüzden
 * yüzey VARSAYILAN KAPALI. ÖLÇÜLDÜ (gerçek EGFR cebi): 0,1 saniye —
 * yavaş bir makinede daha uzun sürebilir, bu yüzden ekran önce
 * "hesaplanıyor" yazıyor ve gerçek süreyi sonunda bildiriyor.
 */
export async function yuzey_ciz(gorunum, merkez_atomlari) {
  const mol = gorunum.mol;
  const sec = { within: { distance: 8, sel: { model: merkez_atomlari } },
                not: { elem: "H" } };
  const y = await gorunum.g.addSurface(mol.SurfaceType.VDW,
    { opacity: 0.55, color: RENK.yuzey }, sec);
  const kimlik = (y && y.surfid !== undefined) ? y.surfid : y;
  gorunum.yuzeyler.push(kimlik);
  return kimlik;
}
