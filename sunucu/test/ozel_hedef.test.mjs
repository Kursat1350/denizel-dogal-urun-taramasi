// Kendi hedefini ekleme: SAF dogrulamanin GERCEK kosumu (A57 madde 6 / A27).
//
// Bu dosya `docs/hesapla-hedef.js`i gercekten import edip cagiriyor. Metin
// aramasi YOK: "su kalip kaynakta var" demek, o kalibin dogru calistigini
// gostermez (kusur 16'nin dersi).
//
// Kosum: node sunucu/test/ozel_hedef.test.mjs

import { ozel_anahtar, ozel_hedefi_oku, secili_hedefi_kur, SMILES_KARAKTER }
  from "../../docs/hesapla-hedef.js";

let gecen = 0, kalan = 0;
function ol(ad, kosul) {
  if (kosul) { gecen++; console.log(`  [GECTI] ${ad}`); }
  else { kalan++; console.log(`  [KALDI] ${ad}`); }
}

const TEMEL = { ad: "PIM1", chembl_id: "CHEMBL2147", pdb_id: "2O3P", gen: "PIM1" };
const oku = (ek = {}) => ozel_hedefi_oku({ ...TEMEL, ...ek });

console.log("A) Gecerli tanim");
{
  const r = oku({ cns: true });
  ol("hatasiz geciyor", r.hatalar.length === 0);
  ol("anahtar uretildi", r.anahtar === "pim1");
  ol("ChEMBL buyuk harfe cevrildi", r.alanlar.chembl_id === "CHEMBL2147");
  ol("cns tasindi", r.alanlar.cns === true);
}

console.log("B) Zorunlu alanlar");
{
  ol("ad bos -> hata", oku({ ad: "" }).hatalar.some((h) => h.includes("Kısa ad boş")));
  ol("ChEMBL bos -> hata", oku({ chembl_id: "" }).hatalar.some((h) => h.includes("ChEMBL")));
  ol("PDB bos -> hata", oku({ pdb_id: "" }).hatalar.some((h) => h.includes("PDB")));
  // Kucuk harfli ChEMBL kabul edilmeli (buyutuluyor), bozuk olan edilmemeli.
  ol("kucuk harfli chembl2147 geciyor", oku({ chembl_id: "chembl2147" }).hatalar.length === 0);
  ol("'CHEMBL' tek basina -> hata", oku({ chembl_id: "CHEMBL" }).hatalar.length > 0);
  ol("'ABCD' PDB -> hata (rakamla baslamali)", oku({ pdb_id: "ABCD" }).hatalar.length > 0);
  ol("5 karakterli PDB -> hata", oku({ pdb_id: "2O3PX" }).hatalar.length > 0);
}

console.log("C) Enjeksiyon denemeleri REDDEDILIYOR");
for (const kotu of ["CHEMBL2147; rm -rf /", "../../etc/passwd", "CHEMBL2147/../x",
                    "http://kotu/x", "CHEMBL 2147"]) {
  ol(`chembl_id=${JSON.stringify(kotu)} -> hata`, oku({ chembl_id: kotu }).hatalar.length > 0);
}
for (const kotu of ["../x", "1ab/", "1 ab", "<x>"]) {
  ol(`pdb_id=${JSON.stringify(kotu)} -> hata`, oku({ pdb_id: kotu }).hatalar.length > 0);
}

console.log("D) Anahtar bir KLASOR adi olarak guvenli");
{
  // Isciin ANAHTAR_KALIBI'si: ^[a-z0-9][a-z0-9_-]{0,31}$
  const kalip = /^[a-z0-9][a-z0-9_-]{0,31}$/;
  const adlar = ["PIM1", "Kinaz 1", "../../kotu", "a/b/c", "ÇÖĞÜŞİı", "   ",
                 "X".repeat(80), "...", "-bas-", "3-fosfo inositid kinaz"];
  let hepsi = true, bos = 0;
  for (const a of adlar) {
    const k = ozel_anahtar(a, "CHEMBL1");
    if (k === "") { bos++; continue; }
    if (!kalip.test(k)) { hepsi = false; console.log(`    ! ${JSON.stringify(a)} -> ${JSON.stringify(k)}`); }
  }
  ol("uretilen her anahtar isciin kalibina uyuyor", hepsi);
  ol("hicbiri bos kalmadi (bos anahtar hata verirdi)", bos === 0);
  ol("egik cizgi kayboluyor", !ozel_anahtar("a/b/c", "").includes("/"));
  ol("nokta kayboluyor", !ozel_anahtar("../../kotu", "").includes("."));
  ol("Turkce harfler cevriliyor", ozel_anahtar("Çöğüşİı", "") === "cogusii");
  ol("32 karakteri asmiyor", ozel_anahtar("X".repeat(80), "").length <= 32);
}

console.log("E) Kaynaksiz rol REDDEDILIYOR");
{
  ol("rol var kaynak yok -> hata",
     oku({ gbm_rolu: "Glioblastomda asiri ifade edilir." }).hatalar
       .some((h) => h.includes("kaynağını yazmadın")));
  ol("rol + kaynak -> gecerli",
     oku({ gbm_rolu: "Asiri ifade edilir.", gbm_kaynak: "Smith 2019, J X 1:1" })
       .hatalar.length === 0);
  ol("ikisi de bos -> gecerli", oku().hatalar.length === 0);
  ol("kaynak var rol yok -> gecerli (rapor bir sey iddia etmiyor)",
     oku({ gbm_kaynak: "Smith 2019" }).hatalar.length === 0);
}

console.log("F) Referans ilac");
{
  ol("kimlik var SMILES yok -> hata",
     oku({ kontrol_chembl: "CHEMBL553" }).hatalar
       .some((h) => h.includes("SMILES'ini yazmadın")));
  ol("ikisi birden -> gecerli",
     oku({ kontrol_chembl: "CHEMBL553", kontrol_smiles: "CCO" }).hatalar.length === 0);
  ol("yalniz SMILES -> gecerli", oku({ kontrol_smiles: "CCO" }).hatalar.length === 0);
  ol("bozuk SMILES karakteri -> hata",
     oku({ kontrol_smiles: "CC<script>" }).hatalar.length > 0);
  ol("bozuk referans kimligi -> hata",
     oku({ kontrol_chembl: "553", kontrol_smiles: "CCO" }).hatalar.length > 0);
}

console.log("G) Ko-kristal ligand ve zincir");
{
  ol("gecerli HET kodu", oku({ ligand_resname: "AQ4" }).hatalar.length === 0);
  ol("kucuk harf buyutuluyor", oku({ ligand_resname: "aq4" }).alanlar.ligand_resname === "AQ4");
  ol("4 karakterli HET -> hata", oku({ ligand_resname: "ABCD" }).hatalar.length > 0);
  ol("bos HET -> gecerli (otomatik)", oku({ ligand_resname: "" }).hatalar.length === 0);
  ol("tek karakter zincir", oku({ zincir: "A" }).hatalar.length === 0);
  ol("iki karakter zincir -> hata", oku({ zincir: "AB" }).hatalar.length > 0);
  ol("bos zincir -> gecerli (otomatik)", oku({ zincir: "" }).hatalar.length === 0);
}

console.log("H) Secili hedefi kurma");
{
  const katalog = [{ anahtar: "egfr", ad: "EGFR", kapi_modu: "bbb", rol: "ana" }];
  const ozel = { anahtar: "pim1", alanlar: { ...TEMEL, cns: false } };
  ol("katalog hedefi oldugu gibi donuyor",
     secili_hedefi_kur("egfr", katalog, ozel).ad === "EGFR");
  ol("katalog hedefinde 'ozel' isareti YOK",
     !secili_hedefi_kur("egfr", katalog, ozel).ozel);
  const k = secili_hedefi_kur("pim1", katalog, ozel);
  ol("ozel hedef kuruluyor", k && k.ad === "PIM1");
  ol("'ozel' isareti var", k.ozel === true);
  ol("cns yok -> ilac benzerligi kapisi", k.kapi_modu === "ilac_benzeri");
  ol("kapi adi yaziliyor", k.kapi_adi.includes("Lipinski"));
  ol("rol gerekceli DEGIL", k.gbm_gerekceli === false);
  ol("uyari redocking'i soyluyor", k.uyari.includes("redocking"));
  ol("uyari kimliklerin dogrulanmadigini soyluyor", k.uyari.includes("ancak koşum başlayınca"));
  const k2 = secili_hedefi_kur("pim1", katalog,
    { anahtar: "pim1", alanlar: { ...TEMEL, cns: true } });
  ol("cns -> BBB kapisi", k2.kapi_modu === "bbb");
  ol("rol+kaynak varsa gerekceli",
     secili_hedefi_kur("x", [], { anahtar: "x", alanlar: {
       ...TEMEL, gbm_rolu: "r", gbm_kaynak: "k" } }).gbm_gerekceli === true);
  ol("baska anahtar -> null", secili_hedefi_kur("yok", katalog, ozel) === null);
  ol("ozel yokken -> null", secili_hedefi_kur("pim1", katalog, null) === null);
}

console.log("I) Sayfa kendi basina bir sey TUREtMIYOR");
{
  // Donen `alanlar`, ise giden nesnedir. Iscinin izin listesinde OLMAYAN bir
  // alan buradan cikarsa isci onu "taninmadi" diye atar ve kullanici neden
  // etkisiz kaldigini anlamaz; bu yuzden listeler birebir olmali.
  const ISCI_ALANLARI = ["ad", "chembl_id", "pdb_id", "gen", "tam_ad", "cns",
    "kontrol_smiles", "kontrol_adi", "kontrol_chembl",
    "ligand_resname", "zincir", "gbm_rolu", "gbm_kaynak"];
  const cikan = Object.keys(oku().alanlar).sort();
  ol("alan listesi isciinkiyle BIREBIR ayni",
     JSON.stringify(cikan) === JSON.stringify([...ISCI_ALANLARI].sort()));
  ol("anahtar `alanlar` icinde DEGIL (isci onu `hedef` alanindan alir)",
     !("anahtar" in oku().alanlar));
  ol("SMILES kalibi disa aciliyor (molekul listesiyle tek kaynak)",
     SMILES_KARAKTER instanceof RegExp && SMILES_KARAKTER.test("CCO"));
}

console.log(`\n${gecen + kalan} denetim, ${kalan} basarisiz`);
process.exit(kalan ? 1 : 0);
