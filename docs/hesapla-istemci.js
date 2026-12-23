// OnkoSilico — is kuyrugu istemcisi (tarayici). DUZELTILECEKLER A43.
// Sunucu: sunucu/src/is.js. Sifreleme: hesapla-sifre.js. Her sey sifreli
// gider; sunucu iceriği goremez.
import * as S from "./hesapla-sifre.js";

export const VARSAYILAN_SUNUCU = "https://onkosilico-devam.onkosilico.workers.dev";

/** Adres secimi. `?sunucu=` yalnizca YEREL adres icin kabul edilir: aksi halde
 *  hazirlanmis bir baglanti, kullanicinin (sifreli de olsa) verisini baska bir
 *  sunucuya gonderebilirdi. */
export function sunucu_adresi(arama, varsayilan = VARSAYILAN_SUNUCU) {
  const v = new URLSearchParams(arama || "").get("sunucu");
  if (v && /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(v)) return v;
  return varsayilan;
}

export class Is {
  constructor(sunucu, fetch_fn) {
    this.sunucu = sunucu.replace(/\/+$/, "");
    this.f = fetch_fn || ((...a) => fetch(...a));
  }

  async _json(yanit) {
    let g = null;
    try { g = await yanit.json(); } catch { /* govde JSON degil */ }
    if (!yanit.ok) throw new Error((g && g.hata) || `Sunucu hatasi (${yanit.status})`);
    return g;
  }

  /** Yeni is ac. Donen nesne: {kod, gosterilen_kod, biter, ...} + anahtar. */
  async ac() {
    const anahtar = S.yeni_anahtar();
    const t = await S.belirtecler(anahtar);
    const g = await this._json(await this.f(this.sunucu + "/v1/is", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ yaz_tok: t.yaz_tok, isci_tok: t.isci_tok }),
    }));
    return { ...g, anahtar, dize: S.eslestirme_dizesi(g.kod, anahtar) };
  }

  async girdi_yaz(kod, anahtar, girdi) {
    const t = await S.belirtecler(anahtar);
    return this._json(await this.f(`${this.sunucu}/v1/is/${kod}/girdi`, {
      method: "PUT",
      headers: { "content-type": "application/octet-stream", "x-onko-anahtar": t.yaz_tok },
      body: await S.json_sifrele(anahtar, "girdi", girdi),
    }));
  }

  /** Kunye + (varsa) cozulmus ilerleme. Ilerleme cozulemezse hata yerine
   *  `ilerleme_hatasi` doner: yanlis anahtar tum sayfayi dusurmesin. */
  async kunye(kod, anahtar) {
    const g = await this._json(await this.f(`${this.sunucu}/v1/is/${kod}`));
    g.ilerleme_duz = null;
    if (g.ilerleme) {
      try {
        g.ilerleme_duz = await S.json_coz(anahtar, "ilerleme", S.base64_coz(g.ilerleme));
      } catch (e) { g.ilerleme_hatasi = String(e.message || e); }
    }
    return g;
  }

  async _oku(kod, anahtar, ad) {
    const t = await S.belirtecler(anahtar);
    const y = await this.f(`${this.sunucu}/v1/is/${kod}/${ad}`,
      { headers: { "x-onko-anahtar": t.yaz_tok } });
    if (!y.ok) await this._json(y);
    return new Uint8Array(await y.arrayBuffer());
  }
  async ozet_oku(kod, anahtar) {
    return S.json_coz(anahtar, "ozet", await this._oku(kod, anahtar, "ozet"));
  }
  async sonuc_oku(kod, anahtar) {
    return S.coz(anahtar, "sonuc", await this._oku(kod, anahtar, "sonuc"));
  }

  async iptal(kod, anahtar) {
    const t = await S.belirtecler(anahtar);
    return this._json(await this.f(`${this.sunucu}/v1/is/${kod}/iptal`,
      { method: "POST", headers: { "x-onko-anahtar": t.yaz_tok } }));
  }
  async sil(kod, anahtar) {
    const t = await S.belirtecler(anahtar);
    return this._json(await this.f(`${this.sunucu}/v1/is/${kod}`,
      { method: "DELETE", headers: { "x-onko-anahtar": t.yaz_tok } }));
  }
}
