
// A72/2: ceviri yardimcisi. Gerekcesi `dil-metin.js`in basinda
// yazili (ozetle: dairesel bagimlilik olmasin diye ayri dosyada).
import { T } from "./dil-metin.js";
// OnkoSilico — kendi hedefini ekleme: SAF dogrulama (A57 madde 6 / A27)
//
// Bu dosya hesapla.js'ten AYRI, cunku buradaki her sey SAFTIR: DOM yok,
// ag yok, anahtar yok. Boylece GERCEKTEN kosturularak denetlenebiliyor
// (`sunucu/test/ozel_hedef.test.mjs`), metin aramasiyla degil. hesapla.js
// icinde kalsaydi, `location`a dokunan tepe seviyesi yuzunden Node'da
// import edilemez ve yalnizca "su dize kaynakta var mi" diye bakilabilirdi
// -- kusur 16'nin dersi tam olarak bu.
//
// SAYFA SON SOZU SOYLEMEZ. Buradaki denetimler kullaniciyi erken uyarmak
// icin; asil dogrulama iscide, `hedefler.formdan()` ile yapiliyor -- komut
// satirindaki `--hedef hedefim.json` yolunun kullandigi AYNI dogrulama.
// Kaliplar BIREBIR `src/hedefler.py`den alindi; biri degisirse digeri de
// degismeli (ayrisirlarsa sayfa, iscide reddedilecek bir tanimi "eklendi"
// diye gosterir).

// SMILES icin izin verilen karakterler. Molekul listesi de bunu kullaniyor
// (hesapla.js buradan aliyor): tek kaynak.
export const SMILES_KARAKTER = /^[A-Za-z0-9@+\-\[\]()\\/=#$%.:*]+$/;

const CHEMBL_KALIBI = /^CHEMBL\d+$/;
const PDB_KALIBI = /^[0-9][A-Za-z0-9]{3}$/;
const RESNAME_KALIBI = /^[A-Z0-9]{1,3}$/;
const ZINCIR_KALIBI = /^[A-Za-z0-9]$/;

// Sayfanin uydurdugu anahtar, iscinin `ANAHTAR_KALIBI`sine uymali: bu ad
// bir KLASOR adi olarak kullaniliyor.
export function ozel_anahtar(ad, chembl) {
  // SIRA ONEMLI, ve bu olculerek ogrenildi: once `toLowerCase()` cagirip
  // sonra Turkce harfleri degistiren bir surum "Çöğüşİı" icin "cogusi-i"
  // uretiyordu. Sebebi: JavaScript'te "İ".toLowerCase() TEK harf degil, "i"
  // + U+0307 (birlesen nokta) veriyor; o nokta da harf/rakam olmadigi icin
  // tireye donuyordu. Bu yuzden noktali/noktasiz i'ler EN BASTA, kucultmeden
  // once cevriliyor; geri kalan isaretleri (ç, ö, ğ, ü, ş ve her turlu
  // aksan) NFD ile ayirip atiyoruz.
  let a = (ad || "")
    .replace(/ı/g, "i").replace(/İ/g, "I")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
  if (!a) a = (chembl || "").toLowerCase().replace(/[^a-z0-9]/g, "");
  if (!/^[a-z0-9]/.test(a)) a = "h" + a;
  return a.slice(0, 32).replace(/-+$/, "");
}

// Formu oku ve SAYFADA gorulebilecek hatalari don. Donen `alanlar` dogrudan
// ise giden nesnedir; sayfa kendi basina bir sey TUREtMEZ.
export function ozel_hedefi_oku(d) {
  const al = (k) => (d[k] || "").trim();
  const hatalar = [];
  const ad = al("ad");
  const chembl = al("chembl_id").toUpperCase();
  const pdb = al("pdb_id");
  if (!ad) {
    hatalar.push(T("oh.ad-bos",
      "Kısa ad boş. Bu ad ekranda ve raporlarda görünüyor."));
  }
  if (!CHEMBL_KALIBI.test(chembl)) {
    hatalar.push(T("oh.chembl-gecersiz",
      "ChEMBL kimliği geçersiz: “{deger}”. CHEMBL ve rakam olmalı (örnek: "
      + "CHEMBL2147).", { deger: chembl || T("oh.bos", "(boş)") }));
  }
  if (!PDB_KALIBI.test(pdb)) {
    hatalar.push(T("oh.pdb-gecersiz",
      "PDB kimliği geçersiz: “{deger}”. 4 karakter ve rakamla başlamalı "
      + "(örnek: 2O3P).", { deger: pdb || T("oh.bos", "(boş)") }));
  }
  const resname = al("ligand_resname").toUpperCase();
  if (resname && !RESNAME_KALIBI.test(resname)) {
    hatalar.push(T("oh.resname-gecersiz",
      "Ko-kristal ligand kodu geçersiz: “{deger}” (1-3 karakter; otomatik "
      + "seçim için boş bırak).", { deger: resname }));
  }
  const zincir = al("zincir");
  if (zincir && !ZINCIR_KALIBI.test(zincir)) {
    hatalar.push(T("oh.zincir-gecersiz",
      "Zincir geçersiz: “{deger}” (tek karakter; otomatik seçim için boş "
      + "bırak).", { deger: zincir }));
  }
  const rol = al("gbm_rolu"), kaynak = al("gbm_kaynak");
  if (rol && !kaynak) {
    hatalar.push(T("oh.rol-kaynaksiz",
      "Rol açıklaması yazdın ama kaynağını yazmadın. Kaynağı gösterilmeyen "
      + "bir cümle raporda literatür gibi görünür. Ya kaynağı yaz ya da rol "
      + "kutusunu boş bırak."));
  }
  const refs = al("kontrol_smiles"), refc = al("kontrol_chembl").toUpperCase();
  if (refc && !CHEMBL_KALIBI.test(refc)) {
    hatalar.push(T("oh.ref-chembl-gecersiz",
      "Referans ilacın ChEMBL kimliği geçersiz: “{deger}”.",
      { deger: refc }));
  }
  if (refc && !refs) {
    hatalar.push(T("oh.ref-smiles-yok",
      "Referans ilacın kimliğini yazdın ama SMILES'ini yazmadın. Yapısı "
      + "olmadan kimliği tek başına bir kıyas eşiği üretmez."));
  }
  if (refs && !SMILES_KARAKTER.test(refs)) {
    hatalar.push(T("oh.ref-smiles-gecersiz",
      "Referans ilacın SMILES'i geçersiz karakter içeriyor. (Molekül olarak "
      + "okunup okunmadığına işçi RDKit ile bakar.)"));
  }
  const anahtar = ozel_anahtar(ad, chembl);
  if (!anahtar) {
    hatalar.push(T("oh.klasor-adi-yok",
      "Kısa addan bir klasör adı üretilemedi; harf ya da rakam kullan."));
  }
  return {
    hatalar, anahtar,
    alanlar: {
      ad, chembl_id: chembl, pdb_id: pdb, gen: al("gen"), tam_ad: al("tam_ad"),
      cns: !!d.cns, gbm_rolu: rol, gbm_kaynak: kaynak,
      ligand_resname: resname, zincir,
      kontrol_adi: al("kontrol_adi"), kontrol_smiles: refs, kontrol_chembl: refc,
    },
  };
}

// Secili hedef: katalogdan ya da kullanicinin ekledigi tanimdan. TEK YER --
// iki ayri yerde `hedefler.find(...)` yazsaydik biri ozel hedefi gormezdi ve
// "Ne olacak?" kutusu sessizce bos kalirdi (A48).
export function secili_hedefi_kur(anahtar, katalog, ozel) {
  const k = katalog.find((x) => x.anahtar === anahtar);
  if (k) return k;
  if (!ozel || ozel.anahtar !== anahtar) return null;
  const a = ozel.alanlar;
  // Katalogdakiyle AYNI bicim; eksik olan ne varsa dogrusunu yaziyoruz:
  // kapi gerekcesi "kullanici secti", rol gerekceli DEGIL.
  return {
    anahtar: ozel.anahtar, ad: a.ad, tam_ad: a.tam_ad || a.ad, rol: "ana",
    ozel: true,
    gbm_gerekceli: !!(a.gbm_rolu && a.gbm_kaynak),
    gbm_rolu: a.gbm_rolu,
    kapi_modu: a.cns ? "bbb" : "ilac_benzeri",
    kapi_adi: a.cns ? "BBB kural kapısı" : "ilaç-benzerliği kapısı (Lipinski+Veber)",
    kapi_gerekcesi: a.cns
      ? "Bu hedefi beyinle ilgili olarak sen işaretledin."
      : "Bu hedefi beyin dışı olarak sen bıraktın.",
    kapi_kaynagi: "",
    uyari: "Bu hedefi sen ekledin. Katalogdaki hedeflerin yerleştirme yöntemi " +
      "redocking ile doğrulanmıştır; bununki DOĞRULANMADI. Koşum redocking " +
      "denetimini geçemezse DURUR. ChEMBL ve PDB kimliklerinin gerçekten var " +
      "olduğu da ancak koşum başlayınca anlaşılır.",
  };
}
