// Sonuc paketi okuyucusunun DENEMESI (DUZELTILECEKLER A57 madde 4).
//
// Metin aramasi yapmiyor: gercek bir ZIP kuruyor (hem saklanmis hem
// deflate'li girdiyle), `paketi_ac`i KOSTURUYOR ve ne dondurdugune bakiyor.
// Kusur 16'nin dersi: "su cagri kodda yok" diye metin arayan bir denetim
// kendi yorumunu bulur; davranisi olcmek gerekir.

import { deflateRawSync } from "node:zlib";
import { paketi_ac, csv_satirlari, EN_COK_SATIR, EN_COK_CIZIM,
         EN_COK_POZ_BAYT } from "../../docs/hesapla-sonuc.js";

let gecen = 0, kalan = 0;
function ok(ad, kosul, ek = "") {
  if (kosul) { gecen++; console.log(`  [OK]   ${ad}`); }
  else { kalan++; console.log(`  [HATA] ${ad}${ek ? "  -> " + ek : ""}`); }
}

// --- elle ZIP kurucu -------------------------------------------------------
// `docs/hesapla-dosya.js` ZIP'i merkezi dizinden okuyor; buradaki kurucu da
// gercek bir ZIP'in yapisini (yerel baslik + merkezi dizin + EOCD) birebir
// kuruyor, yoksa denemenin bir anlami olmazdi.
function crc32(b) {
  let c, t = [];
  for (let n = 0; n < 256; n++) {
    c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c >>> 0;
  }
  let r = 0xffffffff;
  for (const x of b) r = t[(r ^ x) & 0xff] ^ (r >>> 8);
  return (r ^ 0xffffffff) >>> 0;
}

function zip_kur(dosyalar) {
  const parcalar = [], dizin = [];
  let yer = 0;
  for (const [ad, icerik, sikistir] of dosyalar) {
    const ham = Buffer.from(icerik);
    const govde = sikistir ? deflateRawSync(ham) : ham;
    const adb = Buffer.from(ad, "utf-8");
    const yerel = Buffer.alloc(30);
    yerel.writeUInt32LE(0x04034b50, 0);
    yerel.writeUInt16LE(20, 4);
    yerel.writeUInt16LE(sikistir ? 8 : 0, 8);
    yerel.writeUInt32LE(crc32(ham), 14);
    yerel.writeUInt32LE(govde.length, 18);
    yerel.writeUInt32LE(ham.length, 22);
    yerel.writeUInt16LE(adb.length, 26);
    parcalar.push(yerel, adb, govde);
    const m = Buffer.alloc(46);
    m.writeUInt32LE(0x02014b50, 0);
    m.writeUInt16LE(20, 4); m.writeUInt16LE(20, 6);
    m.writeUInt16LE(sikistir ? 8 : 0, 10);
    m.writeUInt32LE(crc32(ham), 16);
    m.writeUInt32LE(govde.length, 20);
    m.writeUInt32LE(ham.length, 24);
    m.writeUInt16LE(adb.length, 28);
    m.writeUInt32LE(yer, 42);
    dizin.push(m, adb);
    yer += yerel.length + adb.length + govde.length;
  }
  const dizin_b = Buffer.concat(dizin);
  const eocd = Buffer.alloc(22);
  eocd.writeUInt32LE(0x06054b50, 0);
  eocd.writeUInt16LE(dosyalar.length, 8);
  eocd.writeUInt16LE(dosyalar.length, 10);
  eocd.writeUInt32LE(dizin_b.length, 12);
  eocd.writeUInt32LE(yer, 16);
  return new Uint8Array(Buffer.concat([...parcalar, dizin_b, eocd]));
}

// --- ornek paket: gercek kosumun biraktiginin kucugu -----------------------
const VERI = {
  kunye: {
    hedef: "insan EGFR kinaz alani", tarih: "2026-12-24 10:00 UTC",
    kapi_adi: "BBB kural kapisi", kapi_gerekce: "tumor beyinde",
    redock_rmsd: 1.48, redock_gecti: true, redock_esik: 2.0,
    gnina_kullanildi: false, gnina_atlanma_sebebi: "GPU yok",
    referans: { ad: "erlotinib", vina: -8.1, ustunde: 2 },
    yan_hedef: { bakilan: ["her2", "vegfr2"] },
    bbb_kart: { source: "B3DB", n_total: 7592, split: "scaffold",
                test_roc_auc: 0.9191, threshold: 0.5 },
  },
  kolonlar: [
    { anahtar: "consensus_rank", baslik: "sira" },
    { anahtar: "ligand_id", baslik: "kimlik" },
    { anahtar: "vina_affinity", baslik: "Vina" },
    { anahtar: "ref_delta", baslik: "referans farki" },
    { anahtar: "yan_hedef_liste", baslik: "yan hedef" },
    { anahtar: "durum", baslik: "durum" },
  ],
  satirlar: [
    { consensus_rank: 1, ligand_id: "CMNPD-1", vina_affinity: -9.4,
      ref_delta: -1.3, yan_hedef_liste: null, durum: "siralandi",
      cizim: "cizimler/01-CMNPD-1.svg" },
    { consensus_rank: 2, ligand_id: "CMNPD-2", vina_affinity: -7.2,
      ref_delta: 0.9, yan_hedef_liste: "her2", durum: "siralandi",
      cizim: "cizimler/02-CMNPD-2.svg" },
    { consensus_rank: null, ligand_id: "CMNPD-3", vina_affinity: null,
      ref_delta: null, yan_hedef_liste: null, durum: "BBB kapisinda elendi" },
  ],
  n: 3,
};

const PNG = Buffer.from("89504e470d0a1a0a0000000d49484452", "hex");
const SVG = '<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0h9"/></svg>';
const SVG_KOTU = '<svg xmlns="http://www.w3.org/2000/svg">'
  + '<script>window.kotu_svg=1</script></svg>';
const CSV = 'ligand_id,smiles,not\nA,"C(=O),N",iki virgullu\nB,CCO,sade\n';

const paket_bayt = zip_kur([
  ["site/", "", false],
  ["site/veri.json", JSON.stringify(VERI), true],
  ["site/index.html", "<h1>rapor</h1><script>window.kotu=1</script>", true],
  ["site/figures/02_bbb_funnel.png", PNG, false],
  ["site/figures/01_huni.png", PNG, false],
  // A61/2: yapi cizimleri. Ikincisinin icine BETIK konuyor: okuyucunun
  // SVG'yi metin olarak degil BAYT olarak verdigi ve sayfanin onu <img>
  // ile gosterdigi burada kilitleniyor.
  ["site/cizimler/02-CMNPD-2.svg", SVG_KOTU, true],
  ["site/cizimler/01-CMNPD-1.svg", SVG, true],
  ["results/consensus_ranking.csv", CSV, true],
  ["results/tum_ligandlar_durum.csv", "ligand_id,durum\nA,oldu\n", true],
  ["logs/03_model.log", "gunluk", true],
  ["docking/olmamali.pdbqt", "x", false],
]);

console.log("A) Sonuc paketi okuyucusu");
const p = await paketi_ac(paket_bayt);

ok("paket acildi, kunye okundu", p.veri && p.veri.kunye &&
   p.veri.kunye.hedef === "insan EGFR kinaz alani");
ok("aday satirlari geldi (elenen molekul dahil)",
   p.veri.satirlar.length === 3 &&
   p.veri.satirlar[2].durum === "BBB kapisinda elendi");
ok("kolon tanimlari geldi", p.veri.kolonlar.length === 6);

// Grafikler: ADIYLA ve SIRALI gelmeli; `site/` oneki duslmeli.
ok("grafikler bulundu ve siralandi",
   p.figurler.length === 2 && p.figurler[0].ad === "01_huni.png" &&
   p.figurler[1].ad === "02_bbb_funnel.png",
   JSON.stringify(p.figurler.map((f) => f.ad)));
ok("grafigin baytlari gercekten PNG",
   p.figurler[0].bayt[0] === 0x89 && p.figurler[0].bayt[1] === 0x50);

// A61/2: yapi cizimleri de ADIYLA ve SIRALI gelmeli.
ok("yapi cizimleri bulundu ve siralandi",
   p.cizimler.length === 2 && p.cizimler[0].ad === "01-CMNPD-1.svg" &&
   p.cizimler[1].ad === "02-CMNPD-2.svg",
   JSON.stringify(p.cizimler.map((c) => c.ad)));
ok("cizim BAYT olarak geliyor (sayfa <img> ile gosterecek)",
   p.cizimler[0].bayt instanceof Uint8Array);
// Cizim dosya adi veri.json'daki satirla ESLESIYOR: sayfa altyaziya sira
// ve molekul adini bu eslestirmeden yaziyor.
ok("cizim adi veri.json satirindaki adla ayni",
   p.veri.satirlar[0].cizim.endsWith(p.cizimler[0].ad));

ok("ham tablolar listelendi (yalnizca results/*.csv)",
   p.tablolar.length === 2 &&
   p.tablolar.map((t) => t.ad).join(",") ===
     "consensus_ranking.csv,tum_ligandlar_durum.csv",
   JSON.stringify(p.tablolar.map((t) => t.ad)));

// EN ONEMLI DENETIM: paketteki HTML hicbir yerde geri verilmiyor.
// Verilseydi sayfada bir cerceveye konabilir, oradan da betik calisabilirdi.
const cikti_metni = JSON.stringify({
  veri: p.veri, figurler: p.figurler.map((f) => f.ad),
  tablolar: p.tablolar.map((t) => t.ad), eksikler: p.eksikler,
});
ok("paketteki HTML geri DONDURULMUYOR (cerceveye konacak bir sey yok)",
   !cikti_metni.includes("<h1>") && !cikti_metni.includes("window.kotu"));
ok("site/index.html yalnizca dosya LISTESINDE gorunuyor",
   p.dosyalar.includes("site/index.html"));

// Tembel cozme: tablo ancak istenince okunuyor, ve dogru okunuyor.
const t = await (await import("../../docs/hesapla-sonuc.js"))
  .tabloyu_coz(p, "consensus_ranking.csv");
ok("secilen tablo cozuldu", t.basliklar.join("|") === "ligand_id|smiles|not");
ok("TIRNAKLI alandaki virgul tabloyu kaydirmiyor (SMILES)",
   t.satirlar[0][1] === "C(=O),N", JSON.stringify(t.satirlar[0]));
ok("satir sayisi dogru", t.toplam === 2 && t.satirlar.length === 2);

// Eksikler sessiz gecilmiyor.
const bos = await paketi_ac(zip_kur([["logs/x.log", "y", true]]));
ok("veri.json yoksa SEBEBI yaziliyor",
   bos.veri === null && bos.eksikler.some((e) => e.includes("site/veri.json")),
   JSON.stringify(bos.eksikler));
ok("grafik yoksa SOYLENIYOR", bos.eksikler.some((e) => e.includes("grafik")));
// "Cizim yok" ile "cizim ozelliginden onceki paket" ayri seyler; ikisi de
// ayni cumlede soyleniyor, cunku bos bir bolum "molekul yok" diye okunur.
ok("cizim yoksa SEBEBI yaziliyor",
   bos.eksikler.some((e) => e.includes("yapı çizimi")),
   JSON.stringify(bos.eksikler));
ok("ham tablo yoksa SOYLENIYOR", bos.eksikler.some((e) => e.includes("ham tablo")));

const bozuk = await paketi_ac(zip_kur([["site/veri.json", "{bu json degil", true]]));
ok("bozuk veri.json SESSIZCE yutulmuyor",
   bozuk.veri === null && bozuk.eksikler.some((e) => e.includes("okunamad")),
   JSON.stringify(bozuk.eksikler));

const satirsiz = await paketi_ac(zip_kur([["site/veri.json", '{"kunye":{}}', true]]));
ok('"satirlar" listesi yoksa tablo cizilmiyor ve sebebi yaziliyor',
   satirsiz.veri === null &&
   satirsiz.eksikler.some((e) => e.includes("satırlar")),
   JSON.stringify(satirsiz.eksikler));

// Cizim tavani: asilirsa KAC tanesinin gosterilmedigi soylenmeli.
const cok_cizim = await paketi_ac(zip_kur(
  Array.from({ length: EN_COK_CIZIM + 3 },
             (_, i) => [`site/cizimler/${String(i).padStart(3, "0")}.svg`,
                        SVG, true])));
ok("cizim tavani uygulaniyor",
   cok_cizim.cizimler.length === EN_COK_CIZIM,
   String(cok_cizim.cizimler.length));
ok("tavan asilinca KAC cizim gosterilmedigi soyleniyor",
   cok_cizim.eksikler.some((e) => e.includes("yapı çizimi var")),
   JSON.stringify(cok_cizim.eksikler));

// Satir tavani: asilirsa KESILDIGI soylenmeli.
const cok = "a,b\n" + Array.from({ length: EN_COK_SATIR + 7 },
                                 (_, i) => `${i},x`).join("\n") + "\n";
const d = csv_satirlari(cok);
ok("satir tavani uygulaniyor", d.satirlar.length === EN_COK_SATIR);
ok("tavan asilinca TOPLAM satir sayisi yine biliniyor",
   d.toplam === EN_COK_SATIR + 7, String(d.toplam));

// Sekme ile ayrilmis dosya (TSV) da okunabilmeli.
const tsv = csv_satirlari("a\tb\tc\n1\t2\t3\n");
ok("sekmeyle ayrilmis tablo da okunuyor",
   tsv.basliklar.length === 3 && tsv.satirlar[0][2] === "3");

// --- A61/3a: YERLESTIRME POZLARI -----------------------------------------
// Isci uc dosyayi pakete koyuyor: en iyi pozlar (SDF), yerlestirme kutusu
// ve temizlenmis reseptor. Sayfa bunlari HENUZ cizmiyor (3B goruntuleyici
// ayri bir is), ama okudugunu ve eksigi SOYLEDIGINI burada olcuyoruz.
const SDF = "poz\n     RDKit          3D\n\n  1  0  0  0  0  0  0  0  0  0999 V2000\n";
const pozlu = await paketi_ac(zip_kur([
  ["site/veri.json", JSON.stringify({ satirlar: [], kolonlar: [] }), true],
  ["docking/docking_poses_best.sdf", SDF, true],
  ["docking/docking_poses_top3.sdf", SDF, true],
  ["docking/interactions.json", '{"ligandlar":{}}', true],
  ["docking/grid_box.json", '{"center_x":1}', true],
  ["docking/receptor_clean.pdb", "ATOM      1  N   GLY A 1\n", true],
  ["docking/ligand_AQ4_crystal.sdf", SDF, true],
]));
ok("poz dosyalari okunuyor", pozlu.pozlar.length === 6,
   JSON.stringify(pozlu.pozlar.map((p) => p.ad)));
ok("kristal referans ligandi DESENLE bulunuyor (adi hedefe gore degisir)",
   pozlu.pozlar.some((p) => p.ad === "ligand_AQ4_crystal.sdf"),
   JSON.stringify(pozlu.pozlar.map((p) => p.ad)));
ok("uc poz dosyasi ve etkilesim dosyasi da okunuyor",
   pozlu.pozlar.some((p) => p.ad === "docking_poses_top3.sdf")
   && pozlu.pozlar.some((p) => p.ad === "interactions.json"));

// Kristal referans YOKSA: adiyla soyleniyor (desen tutmadi diye sessiz
// kalmak, "bindirme neden yok" sorusunu cevapsiz birakirdi).
const kristalsiz = await paketi_ac(zip_kur([
  ["site/veri.json", JSON.stringify({ satirlar: [], kolonlar: [] }), true],
  ["docking/docking_poses_best.sdf", SDF, true],
  ["docking/docking_poses_top3.sdf", SDF, true],
  ["docking/interactions.json", "{}", true],
  ["docking/grid_box.json", "{}", true],
  ["docking/receptor_clean.pdb", "ATOM\n", true],
]));
ok("kristal referans eksikse ADIYLA yaziliyor",
   kristalsiz.eksikler.some((e) => e.includes("kristal ligand")),
   JSON.stringify(kristalsiz.eksikler));
ok("kristal eksikken digerleri yine okunuyor", kristalsiz.pozlar.length === 5);
ok("poz dosyasinin adi klasorsuz veriliyor",
   pozlu.pozlar.some((p) => p.ad === "grid_box.json"),
   JSON.stringify(pozlu.pozlar.map((p) => p.ad)));
ok("poz dosyasinin BAYTLARI geliyor (ad degil, icerik)",
   pozlu.pozlar[0].bayt instanceof Uint8Array && pozlu.pozlar[0].bayt.length > 0);
ok("poz varken 'poz yok' denmiyor",
   !pozlu.eksikler.some((e) => e.includes("yerleştirme pozu")),
   JSON.stringify(pozlu.eksikler));

// Hic poz yoksa: iki ayri sebep de yaziliyor (kusur 35 ailesi).
const pozsuz = await paketi_ac(zip_kur([
  ["site/veri.json", JSON.stringify({ satirlar: [], kolonlar: [] }), true],
]));
ok("poz hic yoksa SEBEBI yaziliyor",
   pozsuz.eksikler.some((e) => e.includes("yerleştirme pozu (docking/) yok")),
   JSON.stringify(pozsuz.eksikler));
ok("poz yokken liste BOS donuyor (uydurulmuyor)", pozsuz.pozlar.length === 0);

// Bir kismi eksikse: hangisinin eksik oldugu ADIYLA yaziliyor.
const yarim = await paketi_ac(zip_kur([
  ["site/veri.json", JSON.stringify({ satirlar: [], kolonlar: [] }), true],
  ["docking/docking_poses_best.sdf", SDF, true],
]));
ok("eksik poz dosyasi ADIYLA yaziliyor",
   yarim.eksikler.some((e) => e.includes("grid_box.json")
                             && e.includes("receptor_clean.pdb")),
   JSON.stringify(yarim.eksikler));
ok("eksik olmayan poz dosyasi yine okunuyor", yarim.pozlar.length === 1);

// Tavan: cok buyuk bir poz dosyasi ACILMIYOR ama sessiz de kalinmiyor.
const dev = "A".repeat(EN_COK_POZ_BAYT + 10);
const buyuk = await paketi_ac(zip_kur([
  ["site/veri.json", JSON.stringify({ satirlar: [], kolonlar: [] }), true],
  ["docking/receptor_clean.pdb", dev, true],
]));
ok("tavani asan poz dosyasi acilmiyor",
   !buyuk.pozlar.some((p) => p.ad === "receptor_clean.pdb"),
   JSON.stringify(buyuk.pozlar.map((p) => p.ad)));
ok("acilmayan poz dosyasinin SEBEBI yaziliyor",
   buyuk.eksikler.some((e) => e.includes("receptor_clean.pdb")
                             && e.includes("açılmadı")),
   JSON.stringify(buyuk.eksikler));

/* ======================================================================
 * A61/3b: 3B goruntuleyicinin SAF kismi (tarayici gerekmez).
 *
 * Goruntuleyicinin kendisi ancak tarayicida denenebilir; burada okuma
 * mantigi siniliyor: bozuk/eksik veride NE OLDUGU. Bu dosyalar paketten
 * geliyor ve icerigine guvenilmiyor.
 * ==================================================================== */
const POZ = await import("../../docs/hesapla-poz.js");

const SDF3 = [
  "poz1", "  OnkoSilico", "", "  0  0  0  0  0  0  0  0  0  0999 V2000",
  "M  END",
  ">  <ligand_id>  (1)", "LIG_A", "",
  ">  <pose_index>  (1)", "1", "",
  ">  <en_iyi>  (1)", "1", "",
  ">  <vina_affinity>  (1)", "-9.130", "", "$$$$",
  "poz2", "  OnkoSilico", "", "  0  0  0  0  0  0  0  0  0  0999 V2000",
  "M  END",
  ">  <ligand_id>  (1)", "LIG_A", "",
  ">  <pose_index>  (1)", "2", "",
  ">  <en_iyi>  (1)", "0", "",
  ">  <vina_affinity>  (1)", "-8.400", "", "$$$$",
  "poz3", "  OnkoSilico", "", "  0  0  0  0  0  0  0  0  0  0999 V2000",
  "M  END",
  ">  <ligand_id>  (1)", "LIG_B", "",
  ">  <pose_index>  (1)", "1", "",
  ">  <en_iyi>  (1)", "1", "", "$$$$", "",
].join("\n");

const tablo = POZ.poz_tablosu(SDF3);
ok("SDF ligand kimligine gore ayriliyor",
   tablo.size === 2 && tablo.has("LIG_A") && tablo.has("LIG_B"),
   JSON.stringify([...tablo.keys()]));
ok("bir ligandin pozlari sirayla geliyor",
   tablo.get("LIG_A").map((x) => x.no).join(",") === "1,2");
ok("en iyi poz DOSYADAN okunuyor (tahmin edilmiyor)",
   tablo.get("LIG_A")[0].en_iyi === true && tablo.get("LIG_A")[1].en_iyi === false);
ok("her pozun kendi skoru okunuyor",
   tablo.get("LIG_A")[0].skor === -9.13 && tablo.get("LIG_A")[1].skor === -8.4);
ok("skoru olmayan poz icin UYDURULMUYOR (null)",
   tablo.get("LIG_B")[0].skor === null);
ok("skor yoksa ekranda 'yok' yaziyor (bos birakilmiyor)",
   POZ.skor_metni(tablo.get("LIG_B")[0]).includes("yok"),
   POZ.skor_metni(tablo.get("LIG_B")[0]));
ok("skor varsa iki ondalikla yaziliyor",
   POZ.skor_metni(tablo.get("LIG_A")[0]).includes("-9.13"));
ok("her kayit tek basina acilabilir SDF olarak duruyor",
   tablo.get("LIG_A")[0].ham.trim().endsWith("$$$$"));
ok("bos metin cokmeden bos tablo veriyor",
   POZ.poz_tablosu("").size === 0 && POZ.sdf_bol(null).length === 0);
// Poz sirasi dosyada yoksa VARSAYILDIGI isaretleniyor.
const sirasiz = POZ.poz_tablosu([
  "x", "", "", "M  END", ">  <ligand_id>  (1)", "LIG_C", "", "$$$$", ""].join("\n"));
ok("poz sirasi dosyada yoksa VARSAYIM oldugu isaretleniyor",
   sirasiz.get("LIG_C")[0].sira_varsayildi === true);

const ETK = JSON.stringify({
  hangi_poz: 1,
  not: "Etkileşimler YALNIZCA bu poz için çıkarıldı.",
  raporsuz: ["LIG_Z"],
  ligandlar: {
    LIG_A: { klasor: "LIG_A_abc", ligand_id: "LIG_A", etkilesimler: [
      { type: "H-bagi", residue: "MET769", chain: "A", mesafe: 2.9,
        ligand_xyz: [1, 2, 3], protein_xyz: [4, 5, 6] },
      { type: "hidrofobik", residue: "LEU694", chain: "A", mesafe: null,
        ligand_xyz: null, protein_xyz: [4, 5, 6] },
    ] },
  },
});
const e = POZ.etkilesim_oku(ETK);
ok("etkilesim dosyasi ligand kimligiyle okunuyor", e.ligandlar.has("LIG_A"));
ok("hangi poz icin oldugu okunuyor (yanlis poza cizilmesin)", e.hangi_poz === 1);
ok("raporu olmayan ligand listesi tasiniyor",
   e.raporsuz.length === 1 && e.raporsuz[0] === "LIG_Z");
ok("mesafe ve iki uc nokta okunuyor",
   e.ligandlar.get("LIG_A")[0].mesafe === 2.9
   && e.ligandlar.get("LIG_A")[0].ligand_xyz[2] === 3);
ok("koordinati olmayan etkilesim UYDURULMUYOR (null kaliyor)",
   e.ligandlar.get("LIG_A")[1].ligand_xyz === null
   && e.ligandlar.get("LIG_A")[1].mesafe === null);
ok("bozuk JSON cokmeden bos sonuc veriyor",
   POZ.etkilesim_oku("{bu json degil").ligandlar.size === 0);
ok("rezidu adi ve numarasi ayriliyor",
   POZ.rezidu_ayikla("MET769").no === 769 && POZ.rezidu_ayikla("MET769").ad === "MET");
ok("tutmayan rezidu adi icin UYDURULMUYOR",
   POZ.rezidu_ayikla("???") === null && POZ.rezidu_ayikla("") === null);
ok("kutuphane kendiliginden YUKLENMIYOR (579 kB, istenince iner)",
   POZ.kutuphane_hazir() === false);

console.log(`\n${gecen + kalan} denetim, ${kalan} basarisiz`);
process.exit(kalan ? 1 : 0);
