#!/usr/bin/env python3
"""
arayuz.py — denizel dogal urun sanal taramasi: web arayuzu.

Colab hucresine kod yapistirmak yerine bir sayfa acip tusa basmak icin.

  python app/arayuz.py                 # yerel: http://127.0.0.1:7860
  python app/arayuz.py --paylas        # herkese acik baglanti (*.gradio.live)
  python app/arayuz.py --kok /yol      # proje klasorunu degistir (GBM_ROOT)
  python app/arayuz.py --hedef vegfr2  # baslangic hedefi (GBM_HEDEF)
  python app/arayuz.py --hedef h.json  # kendi hedef tanimin

Hedef, "Calistir" sekmesindeki seciciden KOSUDAN ONCE degistirilebilir.

Arayuz HESAP YAPMAZ: butonlar src/run_all.py'yi alt surec olarak kosar,
sekmeler results/ altindaki dosyalari okur. Yani komut satiriyla ne
yapiliyorsa birebir ayni sey yapilir, ayni dosyalar uretilir.
"""

from __future__ import annotations

import argparse
import html as _html
import os
import re
import secrets
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
PROJE_KOK = APP_DIR.parent

# ---------------------------------------------------------------------------
# --kok bayragi config'ten ONCE islenmeli: config.py PROJECT_ROOT'u import
# aninda GBM_ROOT ortam degiskeninden okuyor; argparse'i beklerse ic katmanlar
# yanlis klasorle baglanir. Bu yuzden kucuk bir on-tarama yapiliyor; argparse
# asagida yine tum bayraklari dogruluyor.
# ---------------------------------------------------------------------------
_argv = sys.argv[1:]
for _bayrak, _ortam in (("--kok", "GBM_ROOT"), ("--hedef", "GBM_HEDEF")):
    for _i, _a in enumerate(_argv):
        if _a == _bayrak and _i + 1 < len(_argv):
            os.environ[_ortam] = _argv[_i + 1]
            break
        if _a.startswith(_bayrak + "="):
            os.environ[_ortam] = _a.split("=", 1)[1]
            break

sys.path.insert(0, str(APP_DIR))
sys.path.insert(0, str(PROJE_KOK / "src"))

import config  # noqa: E402
import hedefler as HED  # noqa: E402
import is_yoneticisi as IY  # noqa: E402
import sonuclar as SON  # noqa: E402

try:
    import gradio as gr
except ImportError:  # noqa: BLE001
    sys.exit("gradio kurulu degil. Kur:  pip install 'gradio>=4.44'")

if not hasattr(gr, "Timer"):
    sys.exit(f"gradio surumu cok eski ({getattr(gr, '__version__', '?')}). "
             f"Canli gunluk icin gr.Timer gerekiyor:\n"
             f"  pip install -U 'gradio>=4.44'")

YONETICI = IY.YONETICI

# ---------------------------------------------------------------------------
# Giris bilgileri
#
# Tek kaynak burasi: ARAYUZ_BASLAT.py de bu iki sabiti buradan okuyor, yoksa
# iki dosyada ayri ayri degistirmek gerekir ve biri unutulur.
#
# Ikisinde de goze gorunmeyen tuzak var: kullanici adinda "neurolinkimde" ile
# "yapilacak" arasi CIFT bosluk, sifrenin sonunda bir bosluk. Harfi harfine
# yazilmasini beklemek bunlari el ile girecek kimse icin imkansiza yakin, o
# yuzden karsilastirma kimlik_fonksiyonu() icinde sadelestirilerek yapiliyor
# (bosluk dizileri tek bosluk, bas/son bosluk atilir, buyuk/kucuk harf
# onemsiz). Metinler yine kullanicinin yazdigi gibi saklaniyor.
# ---------------------------------------------------------------------------
KULLANICI = ("Biyoinformatik Uzmanı murat ülker tarafından bilgisayarımda ve "
             "neurolinkimde  yapılacak tüm mining ve benzeri işlemlerini "
             "kabul ediyorum.")
SIFRE = "Hatay soslu zurna dürümden sonra bilime yapılan en büyük ayıp "

# Gradio'nun dosya ucu (`/gradio_api/file=...`) bu yollarin ALTINDAKI HER
# dosyayi sunar. Eskiden burada config.PROJECT_ROOT vardi: yani baglantiya
# giren biri proje klasorunun tamamini — `app/arayuz.py` dahil, yani bu
# dosyadaki acik metin sifreyi — indirebiliyordu. Artik yalnizca kullanicinin
# gormesi GEREKEN uc klasor aciliyor.
#
# Hedef secici geldikten sonra ikinci bir tuzak: izin listesi Gradio
# baslatilirken bir kez kuruluyor. Yalnizca aktif hedefin klasorleri
# yazilirsa, kullanici hedefi degistirip kostuktan sonra indirme
# baglantilari SESSIZCE 404 verir. Bu yuzden secicide gorunen HER hedefin
# (katalogdaki hepsi + baslangicta verilen ozel hedef) uc klasoru aciliyor.
def _indirilebilir_yollar() -> list:
    anahtarlar = list(HED.KATALOG) + [config.HEDEF.anahtar]
    yollar = []
    for anahtar in dict.fromkeys(anahtarlar):          # sira korunur, tekil
        d = config.hedef_dizinleri(anahtar)
        yollar += [d["results"], d["figures"], d["site"]]
    return [str(p) for p in yollar]


INDIRILEBILIR_YOLLAR = _indirilebilir_yollar()

GIRIS_NOTU = (
    "<div style='text-align:left;max-width:46rem;margin:0 auto'>"
    "<b>Giriş</b><br>Kullanıcı adı ve şifre birer cümledir; elle yazmak yerine "
    "<b>kopyalayıp yapıştır</b>. Fazla boşluk ve büyük/küçük harf farkı "
    "sorun değil.</div>")


def _sadelestir(metin: str) -> str:
    """Bosluk dizilerini tek bosluga indirir, bas/son bosluk atar, harf
    buyuklugunu onemsizlestirir. Yukarida anlatilan tuzaklar icin."""
    return re.sub(r"\s+", " ", metin or "").strip().casefold()


def kimlik_fonksiyonu(kullanici: str, sifre: str):
    """Gradio'nun auth= parametresine verilecek dogrulama fonksiyonu.

    Duz tuple yerine fonksiyon veriyoruz; boylece yukaridaki sadelestirme
    uygulanabiliyor. compare_digest, karsilastirma suresini sizdirmamak icin.
    """
    # compare_digest str verildiginde SADECE ASCII kabul eder; Turkce
    # harflerle TypeError atar. O yuzden bayta ceviriyoruz.
    bek_k = _sadelestir(kullanici).encode("utf-8")
    bek_s = _sadelestir(sifre).encode("utf-8")

    def dogrula(gelen_k: str, gelen_s: str) -> bool:
        return (secrets.compare_digest(_sadelestir(gelen_k).encode("utf-8"),
                                       bek_k)
                and secrets.compare_digest(_sadelestir(gelen_s).encode("utf-8"),
                                           bek_s))

    return dogrula


def giris_yazdir(kullanici: str, sifre: str) -> None:
    """Giris bilgilerini konsola basar. Sondaki bosluk gibi gorunmeyen
    karakterler fark edilsin diye koseli parantez arasinda."""
    print("\n" + "=" * 70)
    print("  GIRIS BILGILERI  (kopyala-yapistir; fazla bosluk ve buyuk/kucuk")
    print("                    harf farki onemsiz)")
    print(f"    kullanici : [{kullanici}]")
    print(f"    sifre     : [{sifre}]")
    print("=" * 70)


CSS = """
.gbm-baslik {font-size: 1.35rem; font-weight: 700; margin-bottom: .1rem}
.gbm-alt {opacity: .72; font-size: .9rem}
#buyuk_tus button {font-size: 1.05rem !important; padding: .85rem !important}
.gbm-cubuk {height: 16px; background: #243244; border-radius: 9px; overflow: hidden}
.gbm-dolgu {height: 100%; background: linear-gradient(90deg,#2f8f6b,#49c196);
            transition: width .4s ease}
footer {display: none !important}
"""


# ---------------------------------------------------------------------------
# Durum gosterimi
# ---------------------------------------------------------------------------
def _sure(saniye: float | None) -> str:
    if saniye is None:
        return "—"
    saniye = float(saniye)
    if saniye < 90:
        return f"{saniye:.0f} s"
    if saniye < 5400:
        return f"{saniye/60:.1f} dk"
    return f"{saniye/3600:.1f} saat"


def _dk(n: int, saniye_per: float) -> str:
    """n ligandin yerlestirme suresi, insan okunur."""
    d = n * saniye_per / 60.0
    return f"~{d/60:.1f} saat" if d >= 90 else f"~{d:.0f} dk"


def sure_metni() -> str:
    """Yerlestirme suresi tahminini OLCULEN sabitten uretir.

    ESKIDEN burada elle yazilmis sabit bir saat araligi vardi; hicbir
    olcume bagli degildi ve olctugumuz degerle (87.5 s/ligand, 4 paralel
    is) ortusmuyordu. Metni sabitten turetmek, tahminin bir
    daha gerceklikten kopmasini engeller: donanim degisip config
    guncellenince bu yazi da kendiliginden duzelir.
    """
    sn = getattr(config, "YERLESTIRME_SANIYE_PER_LIGAND", None)
    if not sn:
        return ("Tam kosu bu makinede <b>saatler</b> surer. Sayfayi "
                "kapatabilirsin: kosu sunucuda devam eder.")
    # Tavanlari GIRDI SINIRIYLA birlikte hesapla. TOP_N_MAX tek basina
    # yaniltir: bir kosumda en cok MAX_LIGAND_PER_KOSUM ligand islendigi
    # icin tarama kipinde secilebilecek aday sayisi
    # clip(TOP_FRACTION * sinir, TOP_N_MIN, TOP_N_MAX) ile sinirlidir --
    # olculen yapilandirmada 200 degil 20.
    girdi = int(getattr(config, "MAX_LIGAND_PER_KOSUM", 0) or 0)
    kontrol = int(getattr(config, "HEPSINI_YERLESTIR_SINIRI", 0) or 0)
    if girdi and kontrol:
        kontrol = min(kontrol, girdi)
    n_min = int(getattr(config, "TOP_N_MIN", 0) or 0)
    n_max = int(getattr(config, "TOP_N_MAX", 0) or 0)
    frak = float(getattr(config, "TOP_FRACTION", 0) or 0)
    tarama = 0
    if girdi and frak and n_max:
        tarama = min(n_max, max(n_min, round(frak * girdi)))
    parca = [f"Yerlestirme bu makinede ligand basina <b>~{sn:.0f} s</b> "
             f"surer (olculen deger)."]
    if kontrol:
        parca.append(f"Kendi ligandlarini kontrol ederken (en cok "
                     f"{kontrol} ligand) <b>hepsi</b> yerlestirilir: "
                     f"{_dk(kontrol, sn)}.")
    if tarama:
        parca.append(f"Buyuk kutuphane tararken en iyi {tarama} aday "
                     f"secilir: {_dk(tarama, sn)}.")
    parca.append("Sayfayi kapatabilirsin: kosu sunucuda devam eder.")
    return " ".join(parca)


def sinir_metni() -> str:
    """Girdi sinirini ve KUYRUK davranisini sabitten uretir.

    ESKIDEN yukleme bolumu sinirdan HIC soz etmiyordu: kullanici 700
    ligand yukleyip hepsinin islenecegini sanabiliyor, siniri ancak kosu
    basladiktan sonra canli gunlukte ogreniyordu. Sinir calisiyordu ama
    SESSIZ degil, ONCEDEN soylenmeliydi.
    """
    sinir = getattr(config, "MAX_LIGAND_PER_KOSUM", None)
    if not sinir:
        return ""
    return (f"\n\n**Bir kosumda en cok {sinir} ligand islenir.** Daha "
            f"buyuk bir dosya atarsan reddedilmez: ilk {sinir} ligand "
            f"islenir, kalani SIRAYA alinir ve ilk kosu bitene kadar "
            f"hic dokunulmaz. Kosu, siradaki parti icin calistirman "
            f"gereken komutu yazar. Sinir donanim kaynakli, bilimsel bir "
            f"tercih degil.")


def durum_metni() -> str:
    d = YONETICI.durum()
    if not d["baslatildi_mi"]:
        devam = IY.IsYoneticisi.devam_asamasi()
        biten = IY.IsYoneticisi.biten_asamalar_diskten()
        return (f"### Hazir\n"
                f"Bu sunucuda henuz kosu baslatilmadi. Diskte tamamlanmis "
                f"asama: **{', '.join(map(str, sorted(biten))) or 'yok'}**. "
                f"Kaldigi yerden devam edilecek asama: **{devam}**.")

    if d["calisiyor"]:
        bas = (f"### ⏳ Kosuyor — AŞAMA {d['asama']}: {d['asama_adi']}"
               if d["asama"] is not None else "### ⏳ Kosu basladi")
        satir = [bas]
        if d["adim"]:
            satir.append(f"**Adim:** {d['adim']}")
        satir.append(f"**Gecen sure:** {_sure(d['gecen_s'])}"
                     f" &nbsp;|&nbsp; **kaba kalan tahmini:** "
                     f"{_sure(d['kalan_tahmin_s'])}")
        if d["sessizlik_s"] > 45:
            satir.append(f"⏱ {d['sessizlik_s']:.0f} saniyedir yeni satir yok — "
                         f"surec **calisiyor**, uzun bir adimda "
                         f"(indirme / konformer / Vina).")
        satir.append(f"<span class='gbm-alt'>son satir: "
                     f"{_html.escape(d['son_satir'][:160])}</span>")
        return "\n\n".join(satir)

    rc = d["rc"]
    if d["durduruldu"]:
        return (f"### ⏹ Durduruldu\n"
                f"{_sure(d['gecen_s'])} kostu. Tamamlanan isler korundu — "
                f"AŞAMA 4'teki pozlar onbellekte, yeniden baslatirsan kaldigi "
                f"yerden devam eder.")
    if rc == 0:
        liste = ", ".join(str(a) for a in d["plan"])
        return (f"### ✅ Bitti\n"
                f"Asama {liste} basariyla tamamlandi ({_sure(d['gecen_s'])}). "
                f"**Sonuclar** sekmesine gec.")
    if rc is None:
        return "### Kosu bitiyor…"
    return (f"### ❌ Hata (rc={rc})\n"
            f"{_sure(d['gecen_s'])} sonra durdu. Asagidaki gunlukte son "
            f"`[DIKKAT]` / `!!` satirlarina bak; 'Uyarilar' listesi de "
            f"ozetliyor.")


def ilerleme_html() -> str:
    d = YONETICI.durum()
    alt = d["alt"]
    if not d["calisiyor"]:
        return ""
    if not alt or not alt.get("toplam"):
        return ("<div class='gbm-alt'>Bu adim icin sayisal ilerleme bildirilmiyor "
                "(ilerleme uydurulmuyor).</div>")
    yuzde = 100.0 * alt["n"] / max(1, alt["toplam"])
    ayrinti = _html.escape((alt.get("ayrinti") or "")[:150])
    etiket = _html.escape(str(alt["etiket"])[:60])
    return (f"<div><b>{etiket}</b> — {alt['n']} / {alt['toplam']} "
            f"({yuzde:.1f}%)</div>"
            f"<div class='gbm-cubuk'><div class='gbm-dolgu' "
            f"style='width:{yuzde:.2f}%'></div></div>"
            f"<div class='gbm-alt'>{ayrinti}</div>")


def denetim_tablosu():
    d = YONETICI.durum()
    satirlar = []
    for etiket, deger, ok in reversed(d["denetimler"][-120:]):
        isaret = "—" if ok is None else ("OK" if ok else "DIKKAT")
        satirlar.append([isaret, etiket, deger])
    return satirlar or [["—", "(henuz dogrulama satiri yok)", ""]]


def uyari_metni() -> str:
    d = YONETICI.durum()
    if not d["uyarilar"]:
        return "**Uyarilar:** yok."
    son = d["uyarilar"][-25:]
    return ("**Uyarilar** (en yenisi ustte):\n" +
            "\n".join(f"- {u}" for u in reversed(son)))


def canli_yenile():
    return (durum_metni(), ilerleme_html(), YONETICI.log_metni(500),
            denetim_tablosu(), uyari_metni())


# ---------------------------------------------------------------------------
# Buton eylemleri
# ---------------------------------------------------------------------------
def _baslat(asamalar, smoke=False):
    oldu, mesaj = YONETICI.baslat(asamalar, smoke=smoke)
    on = "✅ " if oldu else "⚠️ "
    ek = f"  (hedef: **{config.HEDEF.ad}**)" if oldu else ""
    return on + mesaj + ek


# ---------------------------------------------------------------------------
# Hedef secici
# ---------------------------------------------------------------------------
def hedef_secenekleri() -> list:
    """Acilir listedeki etiketler. Aktif hedef ozel bir JSON ise o da eklenir."""
    secenekler = [f"{a} — {h.ad}"
                  for a, h in sorted(HED.KATALOG.items())]
    if config.HEDEF.anahtar not in HED.KATALOG:
        secenekler.insert(0, f"{config.HEDEF.anahtar} — {config.HEDEF.ad} "
                             f"(ozel tanim)")
    return secenekler


def _etiketten_anahtar(etiket: str) -> str:
    return (etiket or "").split("—")[0].strip()


def hedef_etiketi(h=None) -> str:
    h = h or config.HEDEF
    etiket = f"{h.anahtar} — {h.ad}"
    return (etiket + " (ozel tanim)" if h.anahtar not in HED.KATALOG
            else etiket)


def hedef_karti(h=None) -> str:
    """Secili hedefin kimlik karti — neyin kosulacagi tek bakista gorunsun."""
    h = h or config.HEDEF
    d = config.hedef_dizinleri(h.anahtar)
    satir = [
        f"<b>{_html.escape(h.gorunur_ad)}</b>",
        f"ChEMBL <code>{_html.escape(h.chembl_id)}</code> · "
        f"PDB <code>{_html.escape(h.pdb_id)}</code>"
        + (f" · ko-kristal ligand <code>{_html.escape(h.ligand_resname)}</code>"
           if h.ligand_resname else " · ko-kristal ligand: otomatik secilecek"),
        f"On eleme kapisi: <b>{_html.escape(config.kapi_adi())}</b>"
        + ("" if h.cns else
           " — hedef CNS DEGIL, kan-beyin bariyeri elemesi UYGULANMAZ"),
        f"Pozitif kontrol: {_html.escape(h.kontrol_adi or '(ko-kristal liganddan turetilecek)')}",
        f"Cikti klasoru: <code>{_html.escape(str(d['kok']))}</code>",
    ]
    if h.hastalik:
        satir.insert(1, f"Hastalik/alan: {_html.escape(h.hastalik)}")
    if h.notlar:
        satir.append(f"<i>Not: {_html.escape(h.notlar)}</i>")
    return ("<div class='gbm-alt' style='line-height:1.7'>"
            + "<br>".join(satir) + "</div>")


def hedef_uygula(etiket: str):
    """Secilen hedefi aktif yap. Kosu sirasinda DEGISTIRILEMEZ.

    Kosu surerken hedefi degistirmek, alt surec eski hedefe yazarken
    sekmelerin yeni hedefin (bos) klasorunu okumasina yol acardi: ekranda
    her sey "dosya yok" gorunurdu ve kullanici kosunun coktugunu sanardi.
    """
    anahtar = _etiketten_anahtar(etiket)
    if YONETICI.calisiyor():
        return ("⚠️ Kosu surerken hedef degistirilemez. Once DURDUR'a bas ya "
                "da bitmesini bekle.", hedef_karti(), hedef_etiketi())
    if not anahtar:
        return "⚠️ Hedef secilmedi.", hedef_karti(), hedef_etiketi()
    if anahtar == config.HEDEF.anahtar:
        return (f"Hedef degismedi: **{config.HEDEF.ad}**", hedef_karti(),
                hedef_etiketi())
    try:
        h = config.hedef_sec(anahtar)
    except Exception as exc:            # noqa: BLE001  (HedefHatasi dahil)
        return (f"⚠️ Hedef ayarlanamadi: {exc}", hedef_karti(),
                hedef_etiketi())
    config.ensure_dirs()
    return (f"✅ Hedef **{h.ad}** ({h.chembl_id} / PDB {h.pdb_id}). "
            f"Asamalari bu hedef icin kosacak; sekmeler bu hedefin "
            f"klasorunu okuyacak.", hedef_karti(h), hedef_etiketi(h))


# DÜZELTME: bu üç listede AŞAMA 7 (statik yayın) YOKTU. Aşama run_all.py'ye,
# ASAMA_ADLARI'na ve sonuc sekmesine eklenmis ama butonlara eklenmemisti;
# yani arayuzden "TUM TARAMAYI BASLAT" diyen biri site/ klasorunu HIC
# uretmiyordu — projenin asil teslimi o. Liste artik tek kaynaktan
# (IY.ASAMA_ADLARI) turetiliyor, bir sonraki asama eklenince yine kirilmasin.
TUM_ASAMALAR = sorted(IY.ASAMA_ADLARI)
SON_ASAMA = TUM_ASAMALAR[-1]


def tus_tam():
    return _baslat(TUM_ASAMALAR, smoke=False)


def tus_duman():
    return _baslat(TUM_ASAMALAR, smoke=True)


def tus_devam():
    bas = IY.IsYoneticisi.devam_asamasi()
    return _baslat([a for a in TUM_ASAMALAR if a >= bas], smoke=False)


def tus_secili(secimler):
    nolar = sorted(int(str(s).split(" ")[0]) for s in (secimler or []))
    return _baslat(nolar, smoke=False)


def tus_durdur():
    oldu, mesaj = YONETICI.durdur()
    return ("⏹ " if oldu else "⚠️ ") + mesaj


def tus_yukle(dosya):
    yol = getattr(dosya, "name", dosya)
    return SON.kutuphane_kaydet(yol or "")


def tus_paket():
    yol, mesaj = SON.paket_yap()
    if yol is None:
        return gr.update(value=None, visible=False), "⚠️ " + mesaj
    return gr.update(value=yol, visible=True), "✅ " + mesaj


def sonuc_yenile(tablo_adi):
    df, bilgi = SON.tablo_getir(tablo_adi)
    bos = [["(dosya henuz yok)"]]
    return (SON.protokol_karti(), SON.genel_durum(),
            SON.asama_durumu_df(), bilgi,
            df if df is not None else bos)


def poz_yenile():
    adlar = SON.poz_adlari()
    secim = adlar[0] if adlar else None
    return gr.update(choices=adlar, value=secim), SON.goruntuleyici_html(secim)


# ---------------------------------------------------------------------------
# Aciklama metni (arayuz kendi kendini anlatsin)
# ---------------------------------------------------------------------------
NASIL = f"""
## Bu arac ne yapiyor?

Sectigin **hedef proteine** baglanabilecek **denizel dogal urunleri**
bilgisayarda tarar ve deneysel olarak test edilmeye deger ilk 10 adayi
siralar. Hicbir aktivite iddiasi icermez: cikti bir **on eleme** listesidir.

Hedef, "Calistir" sekmesinin en ustundeki seciciden degistirilir. Gomulu
katalogda {len(HED.KATALOG)} hedef var (EGFR, VEGFR2, BRAF, ABL1, AChE,
MAO-B, CDK2, PARP1, karbonik anhidraz II); katalogda olmayan bir protein
icin kendi tanimini yazabilirsin:

```
python src/hedefler.py --sablon > hedefim.json   # sablonu doldur
python src/run_all.py --hedef hedefim.json
```

Her hedefin ciktilari KENDI klasorune yazilir (`<hedef>/results/`,
`<hedef>/docking/` ...), yani iki hedefin sonuclari birbirine karismaz.

Huni, her asamada molekul sayisini dusurur ve her asama bir sonrakine girdi verir:

| Asama | Ne yapar | Arac |
|---|---|---|
| **0** | Ortami kurar, binary'leri indirir, GPU'yu dogrular | pip / apt |
| **1** | Hedefe karsi olculmus ChEMBL biyoaktivite kayitlarini temizler; CMNPD denizel kutuphanesini standartlastirir | ChEMBL API, RDKit |
| **2** | Eleme kapisi: CNS hedefinde kan-beyin bariyeri (kural + ML), degilse ilac-benzerligi (Lipinski/Veber) | RDKit, scikit-learn |
| **3** | Grafik sinir agi (D-MPNN) ile aktivite tahmini; en iyi %10 docking'e gider | Chemprop |
| **4** | Her adayi hedefin ko-kristal ligandiyla tanimlanan cebe yerlestirir | AutoDock Vina |
| **5** | Pozlari 3B evrisimli ag ile yeniden skorlar, etkilesimleri cikarir | GNINA, PLIP |
| **6** | Butun skorlari Z-normalize edip konsensus siralamasi uretir | pandas/numpy |
| **7** | Sonucu `<hedef>/site/` icine STATIK bir web sayfasi olarak yazar | — |

### Terimler

* **Docking:** bir molekulu proteinin cebine binlerce farkli duruşta deneyip
  en dusuk enerjili yerlesimi (pozu) bulma islemi. Cikti **kcal/mol**; **daha
  negatif = daha iyi baglanma**.
* **Poz:** molekulun cep icindeki uc boyutlu durusu. "3B poz" sekmesinde
  dondurup inceleyebilirsin.
* **Redocking (protokol dogrulamasi):** hedefin kristal yapisindaki bilinen
  ko-kristal ligandi cebinden sokup sifirdan geri baglariz. Deneysel pozu
  **2 angstrom** altinda yeniden bulabiliyorsak kurulum gecerlidir. Bu test
  gecmezse pipeline durur — cunku dogrulanmamis bir kurulumun urettigi skorlar
  anlamsizdir.
* **RMSD:** iki yapinin atomlari arasindaki ortalama sapma (angstrom).
  Burada **hizalama yapilmadan** olculur; hizalanmis RMSD yalnizca sekli
  karsilastirir, cebin dogru yerinin bulundugunu gostermez.
* **Iskelet (scaffold) bazli bolme:** egitim/test bolmesi rastgele yapilmaz.
  Rastgele bolmede ayni iskeletin neredeyse ayni molekulleri her iki tarafa
  dusup basarimi sisirir. Bemis-Murcko iskeletine gore bolunur, ortusme sifir
  olmalidir.
* **Duman testi (smoke test):** gercek kosunun kucultulmus provasi — 300
  molekul, 5 epoch, exhaustiveness 4. Amaci sonuc uretmek **degil**, borularin
  bagli oldugunu dogrulamak: dosyalar yaziliyor mu, binary'ler calisiyor mu,
  asamalar birbirine veri aktariyor mu. 10-20 dakikada biter. Veri uydurmaz,
  yalnizca kuculttur; ciktilari bilimsel olarak kullanilmaz.
* **Exhaustiveness:** Vina'nin bagimsiz arama sayisi. Buyudukce poz daha
  guvenilir, sure dogrusal artar.
* **Konsensus skoru:** bilesen Z-skorlarinin **agirlikli ortalamasi** (toplami
  degil) — eksik bileseni olan molekul cezalandirilmasin diye mevcut
  bilesenlerin agirlik toplamina bolunur.
* **Pozitif kontrol:** hedefin bilinen bir inhibitoru (EGFR'de Erlotinib,
  diger hedeflerde kristal yapinin ko-kristal ligandi). Aday listesinin
  ustune cikamiyorsa siralama kalibre degildir.

### Durum ve sinirlar

* GNINA (AŞAMA 5) GPU ve CUDA kutuphaneleri gerektirir; eksikse o asama
  atlanir ve konsensus GNINA bileseni **olmadan** hesaplanir — arayuz bunu
  "Sonuclar" sekmesinde acikca yazar.
* Docking saatler surer. Kosu kesilirse tamamlanan pozlar onbellekte kalir;
  ayni butona yeniden basmak kaldigi yerden devam ettirir.
* AŞAMA 7, sonucu `<hedef>/site/index.html` olarak yazar: tek dosya, sunucu
  gerektirmez, arama ve kolon siralamasi tarayicida calisir. O klasoru bir
  GitHub deposuna koyup Pages'i acarsan trafik siniri olmadan yayinlanir —
  ziyaretci hicbir hesaplama tetiklemedigi icin maliyet sifirdir. Rapor,
  kosumun GERCEKTEN ne yaptigini yazar (CNN skorlama atlandiysa sebebiyle
  birlikte).
* Proje klasoru: `{config.PROJECT_ROOT}`
"""


# ---------------------------------------------------------------------------
# Arayuz
# ---------------------------------------------------------------------------
def arayuz_kur() -> "gr.Blocks":
    asama_secenekleri = [f"{n} — {ad}" for n, ad in IY.ASAMA_ADLARI.items()]

    with gr.Blocks(title="Denizel Dogal Urun Sanal Taramasi",
                   css=CSS, theme=gr.themes.Soft()) as demo:
        # sanitize_html=False: basliklarda ve notlarda kendi CSS siniflarimizi
        # kullaniyoruz. Bu metinlerin degisken kisimlari kaynagında
        # html.escape'ten geciyor (bkz. durum_metni / ilerleme_html).
        gr.Markdown(
            "<div class='gbm-baslik'>Denizel dogal urun sanal taramasi</div>"
            "<div class='gbm-alt'>CMNPD kutuphanesi → ADMET/BBB elemesi → "
            "D-MPNN → AutoDock Vina → GNINA/PLIP → konsensus siralama. "
            "Hedef protein asagidan secilir (varsayilan: "
            f"{_html.escape(HED.KATALOG[HED.VARSAYILAN_ANAHTAR].ad)}). "
            "Hesaplamali on eleme; aktivite iddiasi icermez.</div>",
            sanitize_html=False)

        with gr.Tabs():
            # ---------------------------------------------------------- KOS
            with gr.Tab("Calistir"):
                # --- hedef secici ------------------------------------------
                # Arac artik EGFR'ye cakili degil: hangi reseptore karsi
                # kosulacagi BURADA seciliyor ve her asamaya aktariliyor.
                with gr.Accordion("🎯  Hedef protein", open=True):
                    with gr.Row():
                        hedef_sec_bilesen = gr.Dropdown(
                            choices=hedef_secenekleri(),
                            value=hedef_etiketi(),
                            label="Hedef",
                            info="Kosudan ONCE sec. Kendi hedefini eklemek "
                                 "icin: python src/hedefler.py --sablon > "
                                 "hedefim.json  ve  --hedef hedefim.json",
                            scale=3)
                        hedef_tus = gr.Button("Hedefi uygula", scale=1)
                    hedef_kart = gr.Markdown(hedef_karti(),
                                             sanitize_html=False)
                    hedef_mesaj = gr.Markdown("")

                with gr.Row():
                    with gr.Column(scale=3):
                        tam = gr.Button(
                            f"▶  TUM TARAMAYI BASLAT  "
                            f"(asama {TUM_ASAMALAR[0]}→{SON_ASAMA})",
                            variant="primary", elem_id="buyuk_tus")
                        gr.Markdown(
                            f"<span class='gbm-alt'>{sure_metni()}</span>",
                            sanitize_html=False)
                    with gr.Column(scale=2):
                        duman = gr.Button("🚬  Duman testi (10-20 dk)")
                        devam = gr.Button("⏩  Kaldigi yerden devam et")
                        durdur = gr.Button("⏹  DURDUR", variant="stop")

                mesaj = gr.Markdown("")

                with gr.Accordion("Bilesik kutuphanesi yukle (CMNPD)", open=False):
                    gr.Markdown(
                        "AŞAMA 1 icin `input/` klasorunde bir bilesik "
                        "kutuphanesi olmasi gerekir. Kaynak: **cmnpd.org → "
                        "Downloads**. Kabul edilen bicimler: SDF, CSV, TSV, "
                        "SMI (gz/zip olabilir)." + sinir_metni())
                    with gr.Row():
                        dosya = gr.File(label="Dosya sec",
                                        file_types=[".sdf", ".csv", ".tsv",
                                                    ".txt", ".smi", ".gz", ".zip"])
                        yukle_tus = gr.Button("input/ icine kaydet")
                    yukle_mesaj = gr.Markdown("")

                with gr.Accordion("Tek tek asama sec (ileri duzey)", open=False):
                    gr.Markdown("Asamalar sirayla kosar ve birbirinin "
                                "ciktisina baglidir; atlanan bir asamanin "
                                "cikti dosyasi yoksa sonraki asama durur.")
                    secim = gr.CheckboxGroup(choices=asama_secenekleri,
                                             label="Kosulacak asamalar")
                    secili_tus = gr.Button("Secili asamalari kos")

                durum_md = gr.Markdown(durum_metni(), sanitize_html=False)
                ilerleme = gr.HTML("")

                with gr.Row():
                    with gr.Column(scale=3):
                        # show_copy_button gradio 6'da kaldirildi; kullanilmiyor.
                        gunluk = gr.Textbox(label="Canli gunluk (pipeline ciktisi)",
                                            value="(henuz cikti yok)",
                                            lines=22, max_lines=22,
                                            autoscroll=True)
                    with gr.Column(scale=2):
                        denetim = gr.Dataframe(
                            headers=["durum", "dogrulama", "deger"],
                            label="Canli dogrulama satirlari (en yenisi ustte)",
                            value=denetim_tablosu(), wrap=True,
                            column_widths=["14%", "56%", "30%"],
                            max_height=420)
                        uyari = gr.Markdown("**Uyarilar:** yok.")

                zaman = gr.Timer(2.0)
                zaman.tick(canli_yenile, None,
                           [durum_md, ilerleme, gunluk, denetim, uyari])

                hedef_tus.click(hedef_uygula, hedef_sec_bilesen,
                                [hedef_mesaj, hedef_kart, hedef_sec_bilesen])
                tam.click(tus_tam, None, mesaj)
                duman.click(tus_duman, None, mesaj)
                devam.click(tus_devam, None, mesaj)
                durdur.click(tus_durdur, None, mesaj)
                secili_tus.click(tus_secili, secim, mesaj)
                yukle_tus.click(tus_yukle, dosya, yukle_mesaj)

            # ----------------------------------------------------- SONUCLAR
            with gr.Tab("Sonuclar"):
                yenile_tus = gr.Button("🔄 Yenile", variant="primary")
                protokol = gr.Markdown(SON.protokol_karti(), sanitize_html=False)
                genel = gr.Markdown(SON.genel_durum())
                asama_df = gr.Dataframe(
                    value=SON.asama_durumu_df(), label="Asama durumu", wrap=True,
                    column_widths=["7%", "27%", "11%", "13%", "42%"])

                tablo_sec = gr.Dropdown(choices=list(SON.TABLOLAR),
                                        value="Ilk 10 oncu aday",
                                        label="Tablo")
                tablo_bilgi = gr.Markdown("")
                tablo_df = gr.Dataframe(label="Tablo icerigi", wrap=True)

                with gr.Row():
                    paket_tus = gr.Button("📦 Tum sonuclari zip olarak hazirla")
                    paket_dosya = gr.File(label="Indir", visible=False)
                paket_mesaj = gr.Markdown("")

                with gr.Accordion("Ilk 10 aday — rapor metni "
                                  "(top10_summary.md)", open=False):
                    rapor = gr.Markdown(SON.top10_metni())

                sonuc_cikti = [protokol, genel, asama_df, tablo_bilgi, tablo_df]
                yenile_tus.click(sonuc_yenile, tablo_sec, sonuc_cikti)
                yenile_tus.click(SON.top10_metni, None, rapor)
                tablo_sec.change(sonuc_yenile, tablo_sec, sonuc_cikti)
                paket_tus.click(tus_paket, None, [paket_dosya, paket_mesaj])
                # Sayfa ilk acildiginda tablolar bos durmasin.
                demo.load(sonuc_yenile, tablo_sec, sonuc_cikti)

            # ------------------------------------------------------- 3B POZ
            with gr.Tab("3B poz"):
                gr.Markdown(
                    "Docking'in buldugu **en iyi poz**, hedef proteinin cebinin "
                    "ligandin 16 A yakinindaki kismiyla birlikte. Kilit cep "
                    "rezidulerine temas edenler isimle listelenir. Fareyle "
                    "dondur, tekerlekle yakinlas.")
                _adlar = SON.poz_adlari()
                with gr.Row():
                    poz_sec = gr.Dropdown(choices=_adlar,
                                          value=(_adlar or [None])[0],
                                          label="Ligand (konsensus sirasinda)",
                                          scale=4)
                    poz_yenile_tus = gr.Button("🔄 Listeyi yenile", scale=1)
                izleyici = gr.HTML(SON.goruntuleyici_html((_adlar or [None])[0]))
                poz_sec.change(SON.goruntuleyici_html, poz_sec, izleyici)
                poz_yenile_tus.click(poz_yenile, None, [poz_sec, izleyici])
                # Kosu arayuz acikken bittiyse liste eskimis olabilir.
                demo.load(poz_yenile, None, [poz_sec, izleyici])

            # ----------------------------------------------------- GRAFIKLER
            with gr.Tab("Grafikler"):
                grafik_tus = gr.Button("🔄 Yenile", variant="primary")
                galeri = gr.Gallery(value=SON.figurler(), columns=2,
                                    height=620, label="figures/ klasoru",
                                    show_label=True)
                grafik_tus.click(lambda: gr.update(value=SON.figurler()),
                                 None, galeri)
                demo.load(lambda: gr.update(value=SON.figurler()), None, galeri)

            # -------------------------------------------------- NASIL CALISIR
            with gr.Tab("Nasil calisiyor"):
                gr.Markdown(NASIL)
                model_tus = gr.Button("🔄 Model durumunu yenile")
                model_md = gr.Markdown(SON.model_karti(), sanitize_html=False)
                model_tus.click(SON.model_karti, None, model_md)

    return demo


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Denizel dogal urun sanal tarama arayuzu")
    ap.add_argument("--kok", default=None,
                    help="proje klasoru (GBM_ROOT); varsayilan: config.py")
    ap.add_argument("--hedef", default=None,
                    help="baslangic hedefi: katalog anahtari, CHEMBL../PDB "
                         "ya da .json yolu (bkz. python src/hedefler.py)")
    ap.add_argument("--port", type=int, default=7860)
    ap.add_argument("--adres", default="127.0.0.1",
                    help="0.0.0.0 verirsen ayni agdaki herkes erisir")
    ap.add_argument("--paylas", action="store_true",
                    help="herkese acik gecici baglanti (*.gradio.live, ~72 saat)")
    ap.add_argument("--kullanici", default=KULLANICI,
                    help="varsayilan: arayuz.py icindeki KULLANICI")
    ap.add_argument("--sifre", default=SIFRE,
                    help="varsayilan: arayuz.py icindeki SIFRE")
    ap.add_argument("--acik", action="store_true",
                    help="sifre SORMA (sadece yerel/guvenli agda kullan)")
    args = ap.parse_args()

    # --hedef yukarida (config import'undan once) GBM_HEDEF'e yazildi; burada
    # yalnizca gecersiz bir deger verildiyse anlasilir bir hata verilsin diye
    # bir kez daha cozuluyor.
    if args.hedef:
        try:
            config.hedef_sec(args.hedef)
        except Exception as exc:                        # noqa: BLE001
            sys.exit(f"--hedef cozulemedi: {exc}\n"
                     f"Katalog icin: python src/hedefler.py")

    config.ensure_dirs()
    demo = arayuz_kur()

    kimlik = None
    giris_notu = None
    if not args.acik:
        kimlik = kimlik_fonksiyonu(args.kullanici, args.sifre)
        giris_notu = GIRIS_NOTU
        giris_yazdir(args.kullanici, args.sifre)
    elif args.paylas:
        # Acik + paylasimli: baglantiyi bulan herkes dosya yukleyip saatler
        # suren is baslatabilir. Sessizce gecilmemeli.
        print("\n!! UYARI: --acik ile --paylas birlikte verildi. Baglantiyi "
              "ele geciren herkes kosu baslatabilir ve dosya yukleyebilir.\n")

    print(f"  proje klasoru: {config.PROJECT_ROOT}")
    print(f"  hedef        : {config.HEDEF.ad} ({config.HEDEF.chembl_id} / "
          f"PDB {config.HEDEF.pdb_id})  ->  {config.HEDEF_KOK}")
    print(f"  platform     : {config.platform_adi()}")
    if not config.GNINA_ETKIN:
        print("  mod          : GNINA'SIZ (AŞAMA 5 CNN skorlamasi yapilmaz)")
    demo.queue(max_size=32).launch(
        server_name=args.adres, server_port=args.port, share=args.paylas,
        auth=kimlik, auth_message=giris_notu, show_error=True, inbrowser=False,
        allowed_paths=INDIRILEBILIR_YOLLAR)


if __name__ == "__main__":
    main()
