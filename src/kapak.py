#!/usr/bin/env python3
"""
kapak.py — OnkoSilico'nun SONUCLAR sayfasi (`docs/sonuclar.html`).

A84 (27 Aralik 2026, Arat'in karari): bu sayfa ESKIDEN sitenin ana
sayfasiydi (`docs/index.html`). Sayfanin KENDISI degismedi, yalnizca
ADRESI degisti; ana adreste artik kisa bir giris var (`ana_sayfa.py`).
Eski baglar olmesin diye:
  * `onkosilico.me/egfr/`  -> `sonuclar.html#egfr` (yonlendirme_yaz)
  * `onkosilico.me/#egfr`  -> `sonuclar.html#egfr` (giris sayfasindaki betik)
Bu komut BUTUN siteyi uretir: once sonuclar sayfasi, sonra giris,
"Ogren" bolumu ve site haritasi (bkz. `main` sonu).

NEDEN AYRI BIR MODUL: 07_yayinla.py TEK bir hedefin sitesini uretir ve
oyle kalmali -- bir hedefi yayinlamak icin otekilerin kosmus olmasi
gerekmiyor. Bu modul o kosumlari BIR ARAYA getirir.

A33 (2. parca, Arat'in karari): hedef basina ayri sayfa YOK. Eskiden
`docs/` altinda bir kapak + bes ayri sayfa vardi (`egfr/`, `vegfr2/`,
`met/`, `ache/`, `maob/`) ve hedef secmek "baska bir yere gitmek"
demekti. Arat bunu istemiyor: **hedef bir SECIMDIR, ayri bir yer
degil.** Artik tek bir sonuclar sayfasi var; hedefler o sayfanin
icinde dugmeyle secilir, sonuc tablosu yerinde degisir.

Bu modul hicbir skor hesaplamaz ve hicbir tabloyu yeniden yorumlamaz.
Her hedefin sonuc govdesini, o hedefin YAYINLANMIS sayfasindan oldugu
gibi alir (bkz. sonuc_gorunumu.py -- ayni karar A25'te de verilmisti:
tek kaynak, yeniden hesap yok).

Kosum: python src/kapak.py --cikti docs --kok docs
"""
from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

SRC = Path(__file__).resolve().parent
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import config  # noqa: E402
import hedefler as H  # noqa: E402
import sonuc_gorunumu as SG  # noqa: E402
import sayfa_dili as SD  # noqa: E402

# Sayfanin dosya adi. Yonlendirmeler, giris sayfasi, "Ogren" yazilari ve
# site haritasi hep BURADAN okuyor; adres bir daha degisirse tek yer (A48).
SAYFA_ADI = "sonuclar.html"

CSS = """
/* A62: RENK YOK. Butun renkler `docs/temalar.css`ten geliyor; bu sayfa
   da hedef bolumlerinin bicimi de ayni degiskenleri kullaniyor.
   ONCEDEN: kapak karanlik kipe uyuyordu, hedef sayfalari yalnizca acik
   kip icin yazilmisti; ikisi tek sayfada birlesince govde BEYAZ,
   kapagin kutulari SIYAH cikiyordu. O yuzden tek sayfa karanlik kipi
   TAMAMEN KAPATMISTI (CSS_TEK_KIP). Artik iki taraf da tek bir renk
   kaynagindan okudugu icin kapatmaya gerek kalmadi ve Arat'in istedigi
   temalar calisiyor. */
* { box-sizing: border-box; }
body { margin:0; padding:2rem 1rem; font:1rem/1.6 system-ui,-apple-system,
       "Segoe UI",Roboto,sans-serif; background:var(--zemin); color:var(--yazi); }
.kutu { max-width: 56rem; margin: 0 auto; }
/* A84: girise donus bagi. Dil/tema seciciyle AYNI satirda, solda; secicileri
   betik sonradan ekledigi icin yeri `order` ile sabit. */
.ana-bag { order:-1; margin-right:auto; }
h1 { font-size: 2rem; margin:0 0 .25rem; letter-spacing:-.02em; }
h2 { font-size: 1.15rem; margin:2.5rem 0 .25rem; letter-spacing:-.01em; }
.alt { color:var(--soluk); margin:0 0 2rem; }
h2 + .alt { margin-bottom:.9rem; font-size:.9rem; }
table { border-collapse: collapse; width:100%; font-size:.95rem; }
th,td { padding:.6rem .7rem; border-bottom:1px solid var(--kenar);
        text-align:left; overflow-wrap:anywhere; }
/* KUSUR 38 — sayfanin ekseni kaymisti. Tablo hucrelerinde bolunemeyen
   uzun parcalar var (ornek: doi:10.1016/j.ctrv.2019.101896). Tarayici
   boyle bir parcayi kirpmaz, tabloyu genisletir; tablo 1554 piksele
   cikinca BUTUN sayfa yana kaydi ve basliklar ortadan kacti.
   Iki katmanli cozum: (1) hucrelerde uzun parcalar artik bolunebiliyor,
   (2) yine de sigmazsa yana kayan sey yalnizca TABLO olur, sayfa degil. */
.tablo-kaydir { overflow-x:auto; }
/* Sutun genisliklerini SABITLIYORUZ. Sebep: serbest birakilinca
   tarayici "Glioblastomadaki rolu" sutununu sarmak yerine 1018 piksele
   uzatiyor ve tablo kutuya hic sigmiyordu. Yuzdelerin toplami 100. */
.tablo-kaydir table { table-layout:fixed; min-width:40rem; }
/* KUSUR 38'in ASIL SEBEBI. Hedef sayfalarinin kendi bicimi bu sayfaya
   da giriyor ve icinde `th,td { white-space:nowrap; text-align:right }`
   var. O bicim ana sayfanin CSS'inden SONRA yaziliyor, bu yuzden
   kapagin kendi tablolarini da eziyordu: aciklama metni hic sarmiyor,
   tablo 1554 piksele uzuyor, sayfa yana kayiyordu. Asagidaki iki
   satir yalnizca KAPAGIN tablolarini geri aliyor; hedef bolumlerinin
   kendi tablolari oldugu gibi kaliyor. */
.tablo-kaydir th, .tablo-kaydir td { white-space:normal; text-align:left; }
.tablo-kaydir th.sayi, .tablo-kaydir td.sayi { text-align:right; }
.tablo-kaydir th:nth-child(1) { width:8%; }
.tablo-kaydir th:nth-child(2) { width:43%; }
.tablo-kaydir th:nth-child(3) { width:15%; }
.tablo-kaydir th:nth-child(4) { width:7%; }
.tablo-kaydir th:nth-child(5) { width:17%; }
.tablo-kaydir th:nth-child(6) { width:10%; }
th { font-weight:600; font-size:.8rem; text-transform:uppercase;
     letter-spacing:.04em; color:var(--soluk); }
td.sayi { text-align:right; font-variant-numeric: tabular-nums; }
a { color:var(--bag); text-decoration:none; }
a:hover { text-decoration:underline; }
.not { margin-top:2rem; padding:1rem 1.1rem; border-left:3px solid var(--kenar);
       background:var(--kart-2); font-size:.9rem; }
footer { margin-top:2.5rem; font-size:.85rem; color:var(--soluk); }
"""

# A33: tek sayfanin KENDI eklentileri. Hedef secici ve bolum gizleme
# disinda hicbir sey; sonuc govdelerinin kendi CSS'i 07_yayinla'dan
# oldugu gibi geliyor (bkz. SG._stil).
CSS_SECICI = """
.hedef-secici { display:flex; flex-wrap:wrap; gap:.5rem; margin:.4rem 0 1.4rem; }
.hedef-tus { font:inherit; font-size:.95rem; padding:.5rem .95rem; cursor:pointer;
             border:1px solid var(--tus-kenar); border-radius:999px;
             background:var(--tus-zemin); color:var(--tus-yazi); }
.hedef-tus:hover { border-color:var(--bag); }
.hedef-tus[aria-selected="true"] { background:var(--secili-zemin);
             border-color:var(--secili-zemin); color:var(--secili-yazi);
             font-weight:600; }
.hedef-tus:focus-visible { outline:3px solid var(--odak); outline-offset:2px; }
.rozet { font-size:.72em; text-transform:uppercase; letter-spacing:.04em;
         opacity:.75; }
.hedef-bolum[hidden] { display:none; }
.bolum-basligi { margin:0 0 .3rem; font-size:1.35rem; }
.bolum-alt { color:var(--soluk); margin:0 0 1.2rem; font-size:.9rem; }
@media print { .hedef-secici { display:none; } .hedef-bolum[hidden]{display:block} }
"""

# A62: ESKIDEN BURADA `CSS_TEK_KIP` VARDI -- tek sayfa karanlik kipi
# TAMAMEN kapatiyordu. Sebep gercekti: kapagin CSS'i karanliga uyuyordu,
# hedef sayfalarinin CSS'i yalnizca acik kip icin yazilmisti; ikisi
# birlesince govde BEYAZ, kapagin kutulari SIYAH cikiyor ve "Ornek
# kosumlardir" uyarisi okunamaz bir kara seride kaliyordu. 25 Aralik
# 2026'da iki tarafin renkleri de `docs/temalar.css`e tasindi, yani
# celiski ortadan kalkti; kip kapatmasi kaldirildi ve yerine Arat'in
# istedigi temalar geldi. Bu notu siliyorsan once o dosyaya bak.

# ---------------------------------------------------------------------------
# A33 (3. parca) + A32: SITE ILE HESAPLAMA ARAYUZU TEK KAPI
#
# Durum: onkosilico.me GitHub Pages'te DURAN bir sayfa; kendisi hicbir
# hesap yapamaz. Hesaplama icin arkada calisan bir sunucu gerekiyor ve o
# sunucu Arat'in bilgisayari olacak (A32). Yani sayfanin iki hali var:
#
#   ACIK   — sunucuya ulasilabiliyor: hesaplama arayuzu AYNI sayfada,
#            cerceve icinde aciliyor. Ziyaretci baska bir urune gecmis
#            gibi hissetmiyor.
#   KAPALI — ulasilamiyor: Arat'in SON karari (18 Aralik aksam) geregi
#            BEKLEME SIRASI YOK. Sayfa yalnizca "sistem su an kapali"
#            der ve TEK secenek sunar: Colab. "Kendi bilgisayarinda
#            calistir" secenegi SUNULMAZ.
#
# ===========================================================================
# ARAT ICIN NOT — SISTEMI KENDI BILGISAYARINA BAGLAMAK ISTEDIGINDE
# ===========================================================================
# Bugun (18 Aralik 2026) sayfa HICBIR bilgisayara bagli degil ve bu
# bilerek boyle. Kapali halde arayuzun yalnizca CANSIZ bir ornek
# gorunumu var; kosede kirmizi "BAGLI DEGIL" yaziyor.
#
# Baglamak istedigin gun yapman gerekenler, sirayla:
#
#   1. Arayuzu kendi bilgisayarinda baslat:
#          python app/arayuz.py --acik
#      (`--acik` sifre sormaz. Disariya acacaksan sifre koy:
#       `--kullanici ... --sifre ...`)
#
#   2. O adresi disaridan erisilebilir hale getir. Ev bilgisayarini
#      dogrudan internete acma; bir tunel hizmeti kullan. BU ADIMIN
#      GUVENLIK SONUCLARI VAR: DUZELTILECEKLER.md A32 maddesini
#      okumadan herkese acma.
#
#   3. docs/sunucu.json icindeki "adres" alanina o adresi yaz ve
#      depoya gonder. Baska hicbir sey degistirme; sayfayi yeniden
#      uretmene de gerek yok.
#
#   4. Kapatmak icin ayni alani yeniden BOSALT.
#
# Sayfa adresi gorur gormez kendiliginden "Sistem acik" der, ornek
# gorunumu kaldirir ve GERCEK arayuzu cerceve icinde acar. Yani
# baglamak icin bu dosyada DEGISIKLIK YAPMAN GEREKMIYOR.
#
# Adres kurali: ya `https://` olmali, ya da `http://localhost` /
# `http://127.0.0.1`. Duz http bir dis adres tarayici tarafindan
# engellenir ve sayfa sebebini soylemeden "kapali" gorunur.
#
# Adim adim anlatim: YAYINLA.md -> "3c. Siteyle hesaplama arayuzunun
# birlesmesi".
# ===========================================================================
#
# NEDEN SIRA YOK (Arat'in gerekcesi): sira, hep acik bir bekleme yeri,
# veri saklama ve gizlilik kurali gibi ek dertler getirirdi. Bu yuzden
# kapaliyken sayfada YUKLEME KUTUSU DA YOKTUR -- hicbir kullanici
# molekulu saklanmaz, cunku hic alinmaz.
#
# YOKLAMA NASIL YAPILIYOR (ve siniri): `fetch(..., {mode:'no-cors'})`.
# Bu istek sunucudan OZEL BIR BASLIK ISTEMEZ, yani hesaplama sunucusunda
# hicbir degisiklik gerektirmiyor -- calisan bir kurulumu bozma riski
# sifir. Karsiligi: yanitin ICERIGI okunamaz. Yani bu yoklama
# "o adreste bir sunucu yanit verdi" der; "hesaplama saglikli" DEMEZ.
# Bu sinir sayfada da yazili, gizlenmiyor.
# A56: YOKLAMA KALKTI. Bu betik `sunucu.json`daki adresi yokluyor ve
# ulasilabiliyorsa Gradio arayuzunu sayfaya cerceve icinde gomuyordu.
# Gradio arayuzu kullanici yolundan tamamen kalktigi icin gomulecek bir sey
# kalmadi; yoklamayi birakmak, olmayan bir seye bakan olu kodu birakmaktan
# iyidir. `docs/sunucu.json` dosyasi DURUYOR (A32 ikinci secenek acilirsa
# yeniden gerekecek) ama sayfa artik onu OKUMUYOR.
# A61/3b: tek sayfadaki 3B bolumlerinin baglanmasi. `poz_betigi()` bunun
# basina hedef haritasini koyuyor. AYRI SABIT: sayfa iskeletinden bagimsiz
# okunabilsin ve testler govdesine bakabilsin.
POZ_JS = """
if (location.protocol === "file:") {
  // DOSYADAN ACILINCA tarayici ne modul ithalina ne de yerel dosya
  // okumaya izin veriyor. Sessizce bos kalmak yerine SEBEBI yaziliyor.
  for (const anahtar of Object.keys(POZ_HARITA)) {
    const d = document.getElementById("poz-ac--" + anahtar);
    if (!d) continue;
    d.disabled = true;
    document.getElementById("poz-durum--" + anahtar).textContent =
      "3B yalnizca siteden (http/https) acinca calisir; dosyadan acinca " +
      "tarayici guvenlik kurali geregi engelliyor. Poz dosyalari " +
      anahtar + "/docking/ klasorunde duruyor.";
  }
} else {
  let katalog = null;
  try {
    const y = await fetch("./hesapla-hedefler.json");
    if (y.ok) katalog = await y.json();
  } catch (e) { /* katalog yoksa hedef uyarisi yazilmaz, uydurulmaz */ }
  for (const [anahtar, bilgi] of Object.entries(POZ_HARITA)) {
    const ek = "--" + anahtar;
    if (!PB.bolum_var(ek)) continue;
    PB.olaylari_bagla(ek);
    PB.hazirla({
      ek,
      yukle: () => PB.kaynagi_indir(anahtar + "/docking/", bilgi.adlar),
      ozet: bilgi.ozet,
      satirlar: (VERILER[anahtar] || {}).satirlar || [],
      kunye: (VERILER[anahtar] || {}).kunye || {},
      katalog,
    });
  }
  // A72/4: dil degisince 3B bolumlerinin yazilari secili dilde.
  document.addEventListener("onko-dil", () => {
    for (const anahtar of Object.keys(POZ_HARITA)) {
      PB.yazilari_yenile("--" + anahtar);
    }
  });
}
"""

SUNUCU_JS = ""

CSS_HESAPLA = """
.hesapla { border:1px solid var(--bilgi-kenar); background:var(--bilgi-zemin);
           border-radius:8px;
           padding:1.1rem 1.2rem; margin:0 0 1.8rem; }
.hesapla h2 { margin:0 0 .3rem; font-size:1.2rem; }
.hesapla h3 { margin:0 0 .3rem; font-size:1rem; color:var(--soluk); }
.hesapla p { margin:.45rem 0; }
.hesapla-tus { display:inline-block; background:var(--secili-zemin);
               color:var(--secili-yazi);
               text-decoration:none; font-weight:600; padding:.6rem 1.1rem;
               border-radius:6px; margin:.5rem .5rem .2rem 0; }
.hesapla-tus:hover { filter:brightness(1.12); text-decoration:none; }
.hesapla-tus:focus-visible { outline:3px solid var(--odak); outline-offset:2px; }
.hesapla-kucuk { font-size:.85rem; color:var(--soluk); }
/* Ikinci secenek (A32) gorunuyor ama kapali: griye cekiliyor ki ana yolla
   karistirilmasin. Gizlemiyoruz -- A56 "ikinci sirada yeri olsun" diyor. */
#hesapla-ikinci { margin-top:1.2rem; padding-top:.9rem;
                  border-top:1px solid var(--bilgi-kenar); color:var(--soluk); }
#hesapla-ikinci p { font-size:.9rem; }
@media print { .hesapla { display:none; } }
"""


def hesapla_blogu(colab: str = "") -> str:
    """Sayfanin en ustundeki "kendi molekulunle dene" bolumu.

    A56 (23 Aralik 2026, Arat'in karari) bu bolumu bastan yazdirdi.
    ESKIDEN: sayfanin uc hali vardi (bakiliyor / acik / kapali). "Acik"
    demek, Arat'in kendi bilgisayarinda kosan GRADIO arayuzunun bu sayfaya
    cerceve icinde gomulmesi demekti; "kapali" halde tek secenek, Gradio'yu
    kullanicinin kendi Colab'inda acip gradio.live tuneliyle baglanmakti.
    SIMDI: Arat "Gradio arayuzu tamamen kalksin" dedi ve ANA YOL belirledi
    -- tarama BU SITEDE kurulur, hesaplama kullanicinin KENDI Colab'inda
    kosar (A43). Dolayisiyla:
      * Yoklama (sunucu.json) ve cerceve YOK: gomulecek bir arayuz kalmadi.
      * Ornek gorunum (cansiz Gradio taklidi) YOK: artik yanlis seyi
        gosteriyordu.
      * "Kendi bilgisayarinda calistir" (A32) IKINCI SECENEK olarak
        GORUNUYOR ama acikca "simdilik kapali" yaziyor. 18 Aralik'ta bu
        secenek hic sunulmuyordu; A56 yerini ikinci siraya verdi.

    Tek hal kaldi, yani JavaScript kapali bir tarayicida da sayfa AYNI
    seyi gosteriyor: ana yol calisir, cunku hedefi oldugu sayfa (hesapla.html)
    ayni sitede duran duz bir sayfa.
    """
    # Dugme ANA YOLA gider: ayni sitedeki hesapla.html. Colab adresi ikincil
    # bir baglanti olarak duruyor (isi koşturacak defter). `colab` bos
    # gelirse o baglanti HIC basilmiyor: olu bir baglanti, olmayan bir
    # baglantidan kotudur.
    _bag = html.escape(colab, quote=True) if colab else ""
    _defter = (
        ' İşi senin Colab\'ında koşturacak defteri doğrudan da açabilirsin: '
        '<a id="hesapla-defter" href="%s" target="_blank" '
        'rel="noopener noreferrer">işçi defteri</a>.' % _bag) if _bag else ""
    return """
<div class="hesapla" id="hesapla-kutu">
<h2>Kendi molekülünle dene</h2>

<p><strong>Ana yol:</strong> taramayı <em>bu sitede</em> kurarsın; hesaplama
senin <strong>kendi Google Colab hesabında</strong>, kendi ücretsiz kotanla
koşar. Molekülün <strong>senin tarayıcında şifrelenir</strong> ve şifre
anahtarı sunucuya hiç gitmez — yani sunucuyu işleten kişi molekülünü
okuyamaz. Kurulum gerekmez. <strong>Sıra yok, bekleme yeri yok, takip kodu
yok.</strong></p>

<p><a class="hesapla-tus" id="hesapla-bag"
   href="hesapla.html">Kendi molekülünü tara &#9655;</a></p>

<p class="hesapla-kucuk"><strong>YENİ — uçtan uca bir kez
çalıştı.</strong> 24 Aralık 2026'da bu yol baştan sona koştu: siteden bırakılan
iş Colab'da 32 dakikada bitti ve sonuç buraya döndü. Denenen tek koşum
<strong>10 molekül, hızlı kip</strong>; yüzlerce moleküllük koşum, GNINA açık
koşum ve yarıda kesilip devam etme <strong>hâlâ denenmedi</strong>. Açılan
sayfa neyin ölçülüp neyin ölçülmediğini tek tek yazıyor. Sen &quot;işi
bırak&quot; demeden önce molekülün <strong>hiçbir yere yüklenmez ve hiçbir
yerde saklanmaz</strong>.__DEFTER__</p>

<div id="hesapla-ikinci">
  <h3>İkinci seçenek: kendi bilgisayarında çalıştır</h3>
  <p><strong>Şimdilik kapalı.</strong> Taramayı kendi bilgisayarında
  koşturmak tasarımda ikinci sırada duruyor, ama bugün <em>açık değil</em>:
  denenebilecek ikinci bir makine olmadığı için hiç ölçülmedi. Açıldığında
  burada yazacak. Beklemene gerek yok — yukarıdaki ana yol kendi Colab'ında
  zaten çalışıyor.</p>
</div>
</div>
""".replace("__DEFTER__", _defter)


# Tek sayfanin tablo motoru. 07_yayinla'nin sayfa ici JS'iyle AYNI isi
# yapar (bicim / ciz / suzgecli / sutuna tiklayinca sirala) ama tek bir
# tabloya degil, SECILI hedefin tablosuna bakar.
#
# NEDEN KOPYA DEGIL DE YENIDEN YAZILDI: oradaki surum `#tablo`, `#ara`
# gibi TEK id'lere bagliydi. Bes hedefin govdesi yan yana konunca bes
# tane `id="tablo"` olusuyor ve tarayici yalnizca ilkini buluyor --
# otekilerin tablosu sonsuza kadar bos kalirdi. Burada her secici hedef
# anahtariyla kapatiliyor.
JS = """
const VERILER = JSON.parse(document.getElementById('veriler').textContent);
const durum = {};   // hedef -> {siraAnahtar, siraYon}

function bicim(deger, ondalik) {
  if (deger === null || deger === undefined || deger === '') return '\\u2014';
  // A72/4: metin degerler (ADMET notu, yan hedef durumu) secili dilde.
  if (ondalik === null || typeof deger !== 'number')
    return (window.OnkoDil && OnkoDil.deger) ? OnkoDil.deger(String(deger))
                                             : String(deger);
  return deger.toFixed(ondalik);
}

function el(anahtar, ad) { return document.getElementById(ad + '--' + anahtar); }

function ciz(anahtar, satirlar) {
  const veri = VERILER[anahtar];
  const tablo = el(anahtar, 'tablo');
  if (!tablo) return;
  const govde = tablo.querySelector('tbody');
  govde.innerHTML = '';
  const parca = document.createDocumentFragment();
  satirlar.forEach(s => {
    const tr = document.createElement('tr');
    const sinif = [];
    if (typeof s.consensus_rank === 'number' && s.consensus_rank <= 10)
      sinif.push('ilk10');
    if (typeof s.ref_delta === 'number' && s.ref_delta < 0) sinif.push('refustu');
    if (s.yan_hedef_liste) sinif.push('yanuyari');
    tr.className = sinif.join(' ');
    veri.kolonlar.forEach(k => {
      const td = document.createElement('td');
      td.textContent = bicim(s[k.anahtar], k.ondalik);
      if (k.anahtar === 'smiles') { td.className = 'smiles'; td.title = s.smiles || ''; }
      tr.appendChild(td);
    });
    parca.appendChild(tr);
  });
  govde.appendChild(parca);
  const sayiEl = el(anahtar, 'sayi');
  const yazi = satirlar.length + ' / ' + veri.n + ' bileşik';
  if (sayiEl) sayiEl.textContent = (window.OnkoDil && OnkoDil.deger)
    ? OnkoDil.deger(yazi) : yazi;
}

function suzgecli(anahtar) {
  const veri = VERILER[anahtar];
  const d = durum[anahtar] || (durum[anahtar] = {siraAnahtar: null, siraYon: 1});
  const araEl = el(anahtar, 'ara');
  const q = araEl ? araEl.value.trim().toLowerCase() : '';
  let s = !q ? veri.satirlar.slice() : veri.satirlar.filter(r =>
    ['ligand_id', 'source_name', 'scaffold', 'smiles'].some(a =>
      r[a] && String(r[a]).toLowerCase().includes(q)));
  const refKutu = el(anahtar, 'refsuz');
  if (refKutu && refKutu.checked)
    s = s.filter(r => typeof r.ref_delta === 'number' && r.ref_delta < 0);
  const offKutu = el(anahtar, 'offsuz');
  if (offKutu && offKutu.checked) s = s.filter(r => !r.yan_hedef_liste);
  if (d.siraAnahtar) {
    s.sort((a, b) => {
      const x = a[d.siraAnahtar], y = b[d.siraAnahtar];
      if (x === null || x === undefined) return 1;
      if (y === null || y === undefined) return -1;
      if (typeof x === 'number' && typeof y === 'number') return (x - y) * d.siraYon;
      return String(x).localeCompare(String(y), 'tr') * d.siraYon;
    });
  }
  return s;
}

function hedefSec(anahtar, adresiYaz) {
  if (!VERILER[anahtar]) return;
  document.querySelectorAll('.hedef-bolum').forEach(b => {
    b.hidden = (b.dataset.hedef !== anahtar);
  });
  document.querySelectorAll('.hedef-tus').forEach(t => {
    t.setAttribute('aria-selected', String(t.dataset.hedef === anahtar));
  });
  ciz(anahtar, suzgecli(anahtar));
  if (adresiYaz && history.replaceState)
    history.replaceState(null, '', '#' + anahtar);
}

Object.keys(VERILER).forEach(anahtar => {
  const araEl = el(anahtar, 'ara');
  if (araEl) araEl.addEventListener('input', () => ciz(anahtar, suzgecli(anahtar)));
  ['refsuz', 'offsuz'].forEach(ad => {
    const k = el(anahtar, ad);
    if (k) k.addEventListener('change', () => ciz(anahtar, suzgecli(anahtar)));
  });
  const tablo = el(anahtar, 'tablo');
  if (tablo) tablo.querySelectorAll('th').forEach(th => {
    th.addEventListener('click', () => {
      const d = durum[anahtar] || (durum[anahtar] = {siraAnahtar: null, siraYon: 1});
      const a = th.dataset.anahtar;
      d.siraYon = (d.siraAnahtar === a) ? -d.siraYon : 1;
      d.siraAnahtar = a;
      ciz(anahtar, suzgecli(anahtar));
    });
  });
});

document.querySelectorAll('.hedef-tus').forEach(t => {
  t.addEventListener('click', () => hedefSec(t.dataset.hedef, true));
});
window.addEventListener('hashchange', () => {
  hedefSec(location.hash.replace('#', ''), false);
});

// HER tablo acilista bir kez ciziliyor, yalnizca secili olan degil.
// NEDEN (ekranda goruldu): tablolar yalnizca secilince cizilince,
// yazdirma gorunumunde butun bolumler acildigi halde secilmemis
// hedeflerin tablosu BOS cikiyordu. Kagitta bos tablo, hic tablo
// olmamasindan kotudur. Maliyeti yok: bes hedefte toplam ~90 satir.
Object.keys(VERILER).forEach(anahtar => ciz(anahtar, suzgecli(anahtar)));
// A72/4: dil degisince tablo hucreleri secili dilde yeniden yaziliyor.
document.addEventListener('onko-dil', () =>
  Object.keys(VERILER).forEach(anahtar => ciz(anahtar, suzgecli(anahtar))));

// Acilista: adreste hedef varsa o, yoksa ilk hedef. Eski adresler
// (`/egfr/`) buraya `#egfr` olarak yonlendiriliyor; yani eski bir bag
// hala DOGRU hedefi aciyor, yalnizca kapagi degil.
const ilk = location.hash.replace('#', '');
hedefSec(VERILER[ilk] ? ilk : Object.keys(VERILER)[0], false);
"""


def yerlesim_bul(hedef: str, kok: Path) -> Optional[Dict[str, Path]]:
    """Bir hedefin sayfasini ve ozet dosyasini iki yerlesimde de arar.

    NEDEN IKI YERLESIM (DUZELTILECEKLER A25): kapak once yalnizca
    KOSUM KOKUNE bakiyordu (`<hedef>/site/index.html` +
    `<hedef>/logs/06_consensus_ranking_summary.json`). Kosum kokleri
    silinince ya da baska bir bilgisayara gecilince kapak yeniden
    uretilemiyordu; 18 Aralik 2026'da tam olarak bu oldu ve kapak tek
    seferlik bir betikle uretilmek zorunda kalindi.

    YAYINLANMIS yerlesimde (`docs/<hedef>/index.html` + `veri.json`)
    kapagin ihtiyac duydugu her sayi ZATEN var: aday sayisi `n`
    alaninda, referans ilac ve esigi gecen sayisi
    `kunye.referans` icinde. Yani yeni bir dosya uretmeye gerek yok --
    eksik olan, kapagin oraya BAKMAMASIYDI. Boylece ayni sayi iki
    dosyaya yazilmiyor, tek kaynak korunuyor.

    Oncelik kosum kokunde: elinde gercek kosum varsa en ayrintili
    kaynak odur (`n_leads` gibi alanlar yalnizca orada).
    """
    taban = kok / hedef
    kosum = taban / "site" / "index.html"
    if kosum.exists():
        return {"sayfa": kosum, "bicim": "kosum",
                "ozet": taban / "logs" / "06_consensus_ranking_summary.json"}
    # A33: yayinlanmis yerlesimde `index.html` artik tek sayfaya giden
    # bir YONLENDIRME olabilir; hedefin gercek sonuc sayfasi o zaman
    # `sonuc.html` adiyla duruyor. Once ona bakiliyor, cunku
    # yonlendirmeden sonuc govdesi cikarilamaz.
    for ad in ("sonuc.html", "index.html"):
        yayin = taban / ad
        if yayin.exists():
            return {"sayfa": yayin, "bicim": "yayin",
                    "ozet": taban / "veri.json"}
    return None


def _ozetten_doldur(bilgi: Dict, bicim: str, o: Dict) -> None:
    """Okunan JSON'dan kapak alanlarini doldurur (bicime gore)."""
    if bicim == "kosum":
        # OLCULDU: kosum ozetinde aday sayisi "n_ranked" adiyla duruyor
        # (referans blogundaki "n_aday" kontrol satirini DISLAYAN
        # sayidir, ayri bir sey).
        bilgi["aday"] = o.get("n_ranked")
        bilgi["lider"] = o.get("n_leads")
        ref = o.get("referans") or {}
    else:
        # Yayinlanmis veri.json: tablodaki bilesik sayisi "n", referans
        # blogu da kunyenin icinde. `n_leads` burada YOK -- uydurmak
        # yerine None birakiliyor (kapak zaten kullanmiyor).
        bilgi["aday"] = o.get("n")
        ref = ((o.get("kunye") or {}).get("referans")) or {}
    if ref.get("kontrol_adi"):
        bilgi["referans"] = ref["kontrol_adi"]
        bilgi["ref_vina"] = ref.get("ref_vina")
        bilgi["esik_gecen"] = ref.get("n_ustunde")
        bilgi["ref_aday"] = ref.get("n_aday")


def kosum_bilgisi(hedef: str, kok: Path) -> Optional[Dict]:
    """Bir hedefin kosumundan kapak icin gereken ozeti cikar.

    Sayfa YOKSA None doner: olmayan bir sayfaya link vermek, linki hic
    vermemekten kotudur.
    """
    yer = yerlesim_bul(hedef, kok)
    if yer is None:
        return None
    bilgi: Dict = {"anahtar": hedef, "ad": hedef, "aday": None,
                   "referans": None, "esik_gecen": None, "tarih": None,
                   "kaynak": yer["bicim"]}
    # Yan hedef mi? Gerekce metni buna gore degisiyor: yan hedefte
    # "gerekce bulunamadi" demek YANLIS olur -- orada gerekce aranmadi,
    # cunku o hedef zaten ilac icin kosmuyor.
    yan_etki = hedef in set(config.YAN_HEDEFLER)
    tanim = H.KATALOG.get(hedef)
    if tanim is not None:
        bilgi["ad"] = tanim.ad
        bilgi["hastalik"] = getattr(tanim, "hastalik", "") or ""
        bilgi["gbm_gerekceli"] = tanim.gbm_gerekceli
        bilgi["gbm_rolu_metni"] = tanim.gbm_rolu_metni(yan_etki)
        bilgi["gbm_kaynak"] = tanim.gbm_kaynak or ""
        # A18 fark 6 / A3: her hedef AYNI kapidan gecmiyor. CNS hedefinde
        # kan-beyin bariyeri kapisi, otekilerde ilac-benzerligi kapisi
        # calisiyor. Kapakta bu hic yazmiyordu; bes hedef ayni tabloda
        # yan yana durdugu icin ayni olcutle elenmis gibi okunuyordu.
        bilgi["cns"] = bool(tanim.cns)
        # A3: kapinin ADI yetmedi -- NEDEN o kapi oldugu da kapaga geliyor.
        bilgi["kapi_gerekce"] = tanim.kapi_gerekce_metni()
    else:
        # Katalogda olmayan hedef (kisa bicim / JSON): rolu bilemeyiz.
        # Uydurmak yerine bilmedigimizi yaziyoruz.
        bilgi["hastalik"] = ""
        bilgi["gbm_gerekceli"] = False
        bilgi["gbm_rolu_metni"] = ("Katalogda tanımlı değil — "
                                   "glioblastomadaki rolü kayıtlı değil.")
        bilgi["gbm_kaynak"] = ""
        bilgi["cns"] = None
        bilgi["kapi_gerekce"] = ""
    if yer["ozet"].exists():
        try:
            _ozetten_doldur(bilgi, yer["bicim"],
                            json.loads(yer["ozet"].read_text(
                                encoding="utf-8")))
        except (OSError, ValueError):
            pass
    try:
        bilgi["tarih"] = datetime.fromtimestamp(
            yer["sayfa"].stat().st_mtime,
            timezone.utc).strftime("%d.%m.%Y")
    except OSError:
        pass
    return bilgi


def _satir(b: Dict, ic_bag: bool = False) -> str:
    ad = html.escape(b["ad"])
    anahtar = html.escape(b["anahtar"])
    # A33: hedef adi artik BASKA BIR SAYFAYA degil, ayni sayfadaki
    # bolume gidiyor. `ic_bag` kapaliysa (sonuc govdeleri gomulmemisse)
    # eski davranis suruyor -- yoksa hicbir yere gitmeyen bir bag
    # birakmis olurduk.
    bag = f"#{anahtar}" if ic_bag else f"{anahtar}/"
    # A26: sutun artik "Hastalık" degil, "Glioblastomadaki rolü". Eski
    # haliyle kapak AChE icin "Alzheimer hastaligi", BRAF icin "melanom",
    # CA II icin "glokom" yaziyordu ve site baska hastaliklara bakiyormus
    # gibi gorunuyordu. Bilgi dogruydu ama SORULAN SORU degildi.
    rol = html.escape(b.get("gbm_rolu_metni") or "")
    if not b.get("gbm_gerekceli"):
        # Gerekcesizlik soluk yazilmiyor: ayni puntoda, acikca.
        rol = f'<em>{rol}</em>'
    if b.get("gbm_kaynak"):
        rol += (f'<br><span style="color:#777;font-size:.85em">'
                f'{html.escape(b["gbm_kaynak"])}</span>')
    aday = "—" if b.get("aday") is None else str(b["aday"])
    if b.get("referans") and b.get("ref_vina") is not None:
        ref = (f'{html.escape(str(b["referans"]))}<br>'
               f'<span style="color:#777">{b["ref_vina"]:.2f} kcal/mol</span>')
    else:
        ref = "—"
    if b.get("esik_gecen") is None:
        gecen = "—"
    else:
        gecen = f'{b["esik_gecen"]} / {b.get("ref_aday") or "?"}'
    # A18 fark 6 / A3: hangi kapidan gectigi satirda yaziyor.
    if b.get("cns") is True:
        kapi = "BBB (kan-beyin bariyeri)"
    elif b.get("cns") is False:
        kapi = "ilaç-benzerliği"
    else:
        kapi = "—"
    return (f'    <tr><td><a href="{bag}">{ad}</a></td>'
            f'<td>{rol or "—"}</td>'
            f'<td>{kapi}</td>'
            f'<td class="sayi">{aday}</td><td>{ref}</td>'
            f'<td class="sayi">{gecen}</td></tr>')


def hedefleri_ayir(kosumlar: List[Dict],
                   yanlar: Optional[List[str]] = None) -> tuple:
    """Kosumlari (ana hedefler, yan hedefler) diye ikiye ayirir.

    NEDEN: AChE (Alzheimer) ve MAO-B (Parkinson) bugun yalnizca
    glioblastoma adaylarinin YAN ETKI KONTROLU icin kosuyor. Kapakta
    otekilerle ayni tabloda listelendiklerinde site "Alzheimer ilaci da
    ariyoruz" diye okunuyordu -- kimse boyle bir sey iddia etmemisti.
    Ayirmak hicbir kosumu gizlemiyor, yalnizca hangisinin NE ICIN
    kostugunu yaziyor. Ileride bu ikisi baska bir hastalik profilinin
    ANA hedefi olursa (DUZELTILECEKLER A19), yalnizca `YAN_HEDEFLER`
    degisir, bu fonksiyon degismez.
    """
    kume = set(yanlar if yanlar is not None else config.YAN_HEDEFLER)
    ana = [b for b in kosumlar if b.get("anahtar") not in kume]
    yan = [b for b in kosumlar if b.get("anahtar") in kume]
    return ana, yan


def _tablo(kosumlar: List[Dict], sutun: str = "Glioblastomadaki rolü",
           ic_bag: bool = False) -> str:
    satirlar = "\n".join(_satir(b, ic_bag) for b in kosumlar)
    # Sarmalayici KUSUR 38 icin: tablo sigmazsa yana kayan sey TABLO
    # olsun, sayfanin tamami degil.
    return f"""<div class="tablo-kaydir">
<table>
  <thead><tr>
    <th>Hedef</th><th>{html.escape(sutun)}</th><th>Ön eleme kapısı</th>
    <th class="sayi">Aday</th>
    <th>Referans ilaç eşiği</th><th class="sayi">Eşiği geçen</th>
  </tr></thead>
  <tbody>
{satirlar}
  </tbody>
</table>
</div>"""


def poz_betigi(paketler: List[Dict]) -> str:
    """Tek sayfadaki 3B bolumlerini `poz-bolum.js`'e baglar (A61/3b).

    Her hedefin bolumu AYNI kimlikleri tasiyor, sonuna `--<hedef>`
    eklenmis halde (`sonuc_gorunumu.CAKISAN_IDLER`). Modul o soneki
    aliyor ve her hedefin durumunu ayri tutuyor; ekran mantigi tek
    yerde kaliyor (A48).

    DOSYALAR ANCAK "AC" DENINCE INIYOR. Bes hedefin pozu ~2 MB; her
    ziyarette indirmek, bakmayan herkese bedavadan 2 MB demek olurdu.
    Inmeden once ne oldugu (kac dosya, kac kB) yaziyor.
    """
    pozlu = [p for p in paketler if p.get("poz_adlar")]
    if not pozlu:
        return ""
    harita = {p["anahtar"]: {
        "adlar": p["poz_adlar"],
        "ozet": (f"Bu koşumun {len(p['poz_adlar'])} poz dosyası yayında "
                 f"({p['poz_bayt'] / 1024:.0f} kB): pozlar, cep kutusu, "
                 "reseptör, kristal referans ligandı ve etkileşim listesi. "
                 "Açınca inerler; beklemeden sayfayı okumaya devam "
                 "edebilirsin."),
    } for p in pozlu}
    gomulu = json.dumps(harita, ensure_ascii=False).replace("</", "<\\/")
    return ('<script type="module">\n'
            "// A61/3b: ekran mantigi `poz-bolum.js`'de; burasi yalnizca\n"
            "// hangi hedefin dosyalarinin NEREDE oldugunu soyluyor.\n"
            "import * as PB from \"./poz-bolum.js\";\n"
            f"const POZ_HARITA = {gomulu};\n"
            + POZ_JS + "\n</script>")


def _bolumler_blogu(paketler: List[Dict], yanlar: set) -> str:
    """Her hedefin sonuc govdesi, kendi (gizlenebilir) bolumunde.

    Bolumlerin HEPSI sayfada duruyor, yalnizca secili olan gorunuyor.
    NEDEN hepsi birden: sayfa sunucu gerektirmeden calismali (cift
    tiklanarak da acilabilmeli), yani bir hedefi SONRADAN indirmek diye
    bir secenek yok. Gizleme CSS ile; yazdirirken hepsi aciliyor.
    """
    parcalar = []
    for sira, p in enumerate(paketler):
        anahtar = html.escape(p["anahtar"])
        ad = html.escape(p["hedef_adi"])
        if p["anahtar"] in yanlar:
            alt = ("Bu hedefte <em>ilaç aranmadı</em>. Aşağıdaki sonuçlar, "
                   "ana hedeflerin adaylarının istenmeyen biçimde buraya da "
                   "bağlanıp bağlanmadığını ölçmek içindir.")
        else:
            alt = ("Tarama bu hedef için yapıldı. Aşağıdaki her şey o "
                   "koşumun kendi kaydıdır; sayılar yeniden hesaplanmadı.")
        gizli = "" if sira == 0 else " hidden"
        parcalar.append(
            f'<section class="hedef-bolum" data-hedef="{anahtar}"'
            f'{gizli}>\n'
            f'<h2 class="bolum-basligi">{ad}</h2>\n'
            f'<p class="bolum-alt">{alt}</p>\n'
            f'{p["govde"]}\n</section>')
    return "\n\n".join(parcalar)


def _kapi_gerekceleri(kosumlar: List[Dict]) -> str:
    """A3: CNS olmayan hedeflerin kapi gerekcesini uyarinin altina yazar.

    NEDEN: uyari eskiden "bu hedeflerde beyne gecis olculmedi, acik is
    A3" diyordu. Okuyan icin bu, duzeltilmeyi bekleyen bir HATA gibi
    gorunuyordu. Oysa VEGFR2 gibi bir hedefte kapi bilerek boyle: hedef
    damarin KAN tarafinda. Gerekce artik hedefin yaninda duruyor
    (hedefler.py kapi_gerekce) ve buraya oradan geliyor; kapakta ikinci
    bir kopyasi YOK.
    """
    parcalar = []
    for b in kosumlar:
        if b.get("cns") is not False:
            continue
        gerekce = b.get("kapi_gerekce") or ""
        if not gerekce:
            tanim = H.KATALOG.get(b.get("anahtar") or "")
            gerekce = tanim.kapi_gerekce_metni() if tanim else ""
        if gerekce:
            parcalar.append(f"<strong>{html.escape(b['ad'])}:</strong> "
                            f"{html.escape(gerekce)}")
    if not parcalar:
        return ""
    return ("<br><br><strong>Bu kapı neden böyle seçildi:</strong> "
            + " ".join(parcalar))


def kapak_html(kosumlar: List[Dict], alan_adi: str = "",
               paketler: Optional[List[Dict]] = None,
               colab: str = "", bas_ek: str = "") -> str:
    # `bas_ek`: <head>e giren arama motoru etiketleri (`site_seridi.seo`).
    # Ziyaretcinin gordugu hicbir seyi degistirmiyor.
    # `colab`: "Colab'da ac" dugmesinin HTML icine YAZILAN adresi. Eskiden
    # href="#" idi ve adres yalnizca JavaScript ile, sunucu.json okunduktan
    # sonra konuyordu; JavaScript kapali bir tarayicida dugme hicbir yere
    # gitmiyordu. Sayfanin kapali hali zaten "tek secenek Colab" diyor, yani
    # tam o durumda calismayan dugme en kotu yerdeydi. Artik adres sayfada
    # yazili; sunucu.json varsa yine onu EZER (operator degistirebilsin).
    # `ic_bag`: sonuc govdeleri bu sayfaya gomulduyse tablodaki hedef
    # adlari ayni sayfadaki bolume gider (#egfr), yoksa eski adrese
    # (egfr/). Tablolardan ONCE belirleniyor, cunku satirlari o kuruyor.
    paketler = paketler or []
    ic_bag = bool(paketler)
    ana, yan = hedefleri_ayir(kosumlar)
    bolumler = []
    if ana:
        # Gerekcesi olmayan hedef varsa bunu BASLIKTA soyle. Tabloda
        # "yontem ornegi" yazip sebebini hic anlatmamak, okuyanı
        # tabloya bakip tahmin etmeye birakir.
        gerekcesiz = [b for b in ana if not b.get("gbm_gerekceli")]
        ek = ""
        if gerekcesiz:
            adlar = ", ".join(html.escape(b["ad"]) for b in gerekcesiz)
            ek = (f" {adlar} için kaynaklı bir glioblastoma gerekçesi "
                  "bulunamadı; katalogdan çıkarılmadılar ama "
                  "<em>yöntem örneği</em> diye işaretlendiler — kaynak "
                  "bulunmadan &quot;ilgili&quot; de &quot;ilgisiz&quot; de "
                  "denmiyor.")
        bolumler.append("<h2>Ana hedefler</h2>\n"
                        '<p class="alt">Tarama bu hedefler için yapıldı.'
                        + ek + "</p>\n"
                        + _tablo(ana, ic_bag=ic_bag))
    if yan:
        bolumler.append(
            "<h2>Güvenlik taraması (yan hedefler)</h2>\n"
            '<p class="alt">Bu hedeflerde <em>ilaç aranmadı</em>. Yukarıdaki '
            "adayların istenmeyen bir şekilde buralara da bağlanıp "
            "bağlanmadığını ölçmek için koşuldu; sonuçlar kontrol amaçlıdır."
            "</p>\n" + _tablo(yan, "Nörolojik yan etki kontrolü", ic_bag))
    if not bolumler:
        bolumler.append("<p>Henüz yayınlanmış koşum yok.</p>")
    # A18 fark 6 / A3: hedeflerin HEPSI ayni kapidan gecmiyorsa bunu
    # sayla. Bes hedef yan yana listelendiginde okuyan hepsinin ayni
    # olcutle elendigini varsayiyor; oysa CNS olmayan hedefte beyne
    # gecis HIC OLCULMUYOR. Bu, sayilari karsilastirilabilir sanmaya
    # yol aciyordu.
    kapilar = {b.get("cns") for b in kosumlar if b.get("cns") is not None}
    if len(kapilar) > 1:
        disi = [html.escape(b["ad"]) for b in kosumlar
                if b.get("cns") is False]
        bolumler.append(
            '<div class="not"><strong>Hedefler aynı kapıdan geçmedi.</strong> '
            "Beyin hedefi işaretli olanlarda ön eleme <em>kan-beyin "
            "bariyeri</em> kuralıyla, ötekilerde <em>ilaç-benzerliği</em> "
            "(Lipinski+Veber) kuralıyla yapıldı. Yani "
            + ", ".join(disi) +
            " adaylarının beyne geçip geçemeyeceği <strong>hiç "
            "ölçülmedi</strong>. Bu hedeflerin &quot;eşiği geçen&quot; "
            "sayıları, beyin hedefleriyle aynı elemeden geçmiş sayılar "
            "değildir; yan yana koyup doğrudan kıyaslamayın."
            + _kapi_gerekceleri(kosumlar) + "</div>")
    govde = "\n\n".join(bolumler)
    bugun = datetime.now(timezone.utc).strftime("%d.%m.%Y")
    adres = (f'<p class="alt">{html.escape(alan_adi)}</p>' if alan_adi else "")

    # ------------------------------------------------------------------
    # A33: SONUCLAR AYNI SAYFADA.
    #
    # `paketler` verilmezse sayfa eskisi gibi yalnizca bir ICINDEKILER
    # olur. Verilirse hedef secici, hedef bolumleri ve tablo motoru
    # eklenir. Ikisinin de calismasi gerekiyor: bir hedefin sonucu
    # okunamazsa (bozuk veri.json, eksik sayfa) tek sayfa URETILMEYE
    # devam etmeli, yalnizca o hedef eksik kalmali -- hepsi birden
    # kaybolmamali.
    # ------------------------------------------------------------------
    yan_kume = set(config.YAN_HEDEFLER)
    if paketler:
        hesapla = hesapla_blogu(colab)
        secici = ('<h2>Sonuçlar</h2>\n'
                  '<p class="alt">Hedefi seç; sonuç aşağıda, aynı sayfada '
                  'değişir. Başka bir yere gitmiyorsun.</p>\n'
                  + SG.notlar_blogu(paketler)
                  + SG.secici_blogu(paketler, yan_kume))
        bolum_html = _bolumler_blogu(paketler, yan_kume)
        veri_script = ('<script type="application/json" id="veriler">'
                       + SG.veri_blogu(paketler) + "</script>")
        js_script = (f"<script>{JS}</script>\n"
                     f"<script>{SUNUCU_JS}</script>\n"
                     + poz_betigi(paketler))
        ek_stil = SG._stil_ortak(paketler) + CSS_SECICI + CSS_HESAPLA
        sayfa_sonu = ("Yöntem, sınırlar ve ham tablolar yukarıda, "
                      "seçilen hedefin kendi bölümünde.")
    else:
        hesapla = secici = bolum_html = veri_script = js_script = ""
        ek_stil = ""
        sayfa_sonu = ("Yöntem, sınırlar ve ham tablolar her hedefin kendi "
                      "bölümünde.")

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OnkoSilico — denizel doğal ürün sanal taraması</title>
<meta name="description" content="Hedefi seçilebilir denizel doğal ürün
sanal tarama aracı. Aşağıdakiler bu araçla yapılmış örnek koşumlardır.">
<!-- A62: renkler ve sekmeler sitenin ORTAK dosyalarindan. Betikler
     KLASIK (modul degil): bu sayfa cift tiklanarak da aciliyor ve
     `file://` ile acilan sayfada modul ithali engellenir. -->
<link rel="stylesheet" href="temalar.css">
<script src="tema.js"></script>
<script src="simge.js"></script>
<script src="sekme.js" defer></script>
<script src="sahneler.js" defer></script>
<!-- A72: ikinci dil. `dil-en.js` sitenin ortak sozlugu (3B goruntuleyici
     de oradan okuyor), `dil-en-sayfa.js` bu URETILEN sayfanin Ingilizcesi
     (src/sayfa_ingilizce.py'den uretilir), `dil.js` dil secicisi.
     27 Aralik 2026: SOZLUKLER ERTELENMIS (`defer`), `dil.js` DEGIL.
     Sebebi olculdu: ertelenmemisken sayfanin ilk boyanmasi bu iki
     dosyayi bekliyordu. Sozluk ceviri aninda okunuyor ve ceviri
     `DOMContentLoaded`te yapiliyor; ertelenen betik ondan ONCE
     calistigi icin sira bozulmuyor. `dil.js` ertelenemez: `<html lang>`
     cizimden once yazilmali (tests/test_dil.py). -->
<script src="dil-en.js" defer></script>
<script src="dil-en-sayfa.js" defer></script>
<script src="dil.js"></script>
<link rel="icon" href="simge.svg" type="image/svg+xml">
{bas_ek}<style>{CSS}{ek_stil}</style>
</head>
<body>
<div class="kutu">
<div class="tema-yeri" id="tema-yeri"><a class="ana-bag" href="index.html">Ana sayfa</a></div>
<h1>OnkoSilico</h1>
<p class="alt">Hedefi seçilebilir denizel doğal ürün sanal tarama
<strong>aracı</strong>. İlk hedefi glioblastoma.</p>
{adres}

{hesapla}

<div class="not">
<strong>Aşağıdakiler bu araçla yapılmış örnek koşumlardır.</strong>
Bir keşif iddiası, bir bulgu duyurusu ya da bitmiş bir çalışma değildir;
aracın ne ürettiğini göstermek için buradalar. Aynı koşumu kendi
molekülünüzle siz de yapabilirsiniz — yukarıdaki <em>Kendi molekülünle
dene</em> kutusundan.
</div>

{govde}

{secici}

{bolum_html}

<div class="not">
<strong>Bu sayılar ne demek değil.</strong> &quot;Eşiği geçen&quot;, adayın
o hedefte klinik referans ilaçtan daha iyi bir Vina skoru aldığı anlamına
gelir — <em>ilaç olacağı</em> anlamına gelmez. Docking skoru bir sıralama
aracıdır, bağlanma serbest enerjisinin ölçümü değildir. Vina skorları
farklı reseptörler arasında doğrudan kıyaslanamaz; her hedef yalnızca
<em>kendi</em> referansıyla karşılaştırılır. Hiçbir sonuç deneysel
doğrulama yerine geçmez.
</div>

<footer>
<p>Üretim: <code>python src/kapak.py</code> — {bugun}.
{sayfa_sonu}</p>
<p>Biyoaktivite verisi ChEMBL'den alınmıştır (CC BY-SA 3.0; türetilmiş
veriyi yeniden yayınlarken atıf ve aynı lisans koşulu geçerlidir).</p>
<p><strong>Ligand kütüphanesi CMNPD'dendir: atıf zorunlu, türetilen veri aynı
lisansla verilmeli ve <u>ticari kullanım yasaktır</u>.</strong> CMNPD verisi
<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>
ile verilmektedir. Bu sayfadaki ve alt sayfalardaki
CMNPD kimlikleri ve SMILES'lar bu koşula tabidir. Atıf: Lyu ve ark.,
<em>Nucleic Acids Research</em> 49(D1):D509–D515 (2021),
<a href="https://doi.org/10.1093/nar/gkaa763">doi:10.1093/nar/gkaa763</a>.
Bu aracın <em>kodu</em> Apache 2.0 ile serbesttir; kodun lisansı verinin
lisansını değiştirmez.</p>
</footer>
</div>
{veri_script}
{js_script}
</body>
</html>
"""


YONLENDIRME = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=../__SAYFA__#__ANAHTAR__">
<link rel="canonical" href="../__SAYFA__#__ANAHTAR__">
<title>Taşındı — OnkoSilico</title>
</head>
<body>
<p>Bu sayfa taşındı. Bütün hedeflerin sonuçları artık tek sayfada; hedef orada seçiliyor.</p>
<p><a href="../__SAYFA__#__ANAHTAR__">OnkoSilico — __ANAHTAR__ sonuçları</a></p>
</body>
</html>
"""


def yonlendirme_yaz(cikti: Path, anahtar: str) -> Optional[Path]:
    """Eski `docs/<hedef>/index.html` adresini sonuclar sayfasina yonlendirir.

    NEDEN SILMIYORUZ DA YONLENDIRIYORUZ: `onkosilico.me/egfr/` adresi
    yayindaydi. Dosyayi silmek o adresi 404 yapardi; birinin kaydettigi
    ya da paylastigi bag sessizce olurdu. Yonlendirme ayni bagi DOGRU
    hedefe goturuyor (`../sonuclar.html#egfr`), yani eski bag bugun de calisiyor ve
    acildiginda zaten o hedef secili geliyor.

    `veri.json` ve `figures/` AYNI YERDE kaliyor: tek sayfa figurleri
    oradan gosteriyor ve kapak kendini oradan yeniden uretiyor (A25).

    TUZAK (ilk yazdigimda icine dustum): yonlendirmeyi dogrudan
    `index.html`in uzerine yazarsan, bir SONRAKI uretim o klasorde
    gercek sayfa yerine yonlendirmeyi bulur ve govdeyi cikaramaz --
    yani tek sayfa IKINCI kosumda sonuclari kaybeder. Bu yuzden gercek
    sayfa once `sonuc.html` adiyla saklaniyor; yonlendirme ancak ondan
    sonra yaziliyor. Boylece yeniden uretim her zaman gercek sayfayi
    bulur ve islem tekrarlanabilir (ayni komut iki kez kosunca ayni
    sonucu verir).
    """
    klasor = cikti / anahtar
    if not klasor.is_dir():
        return None
    gercek = klasor / "sonuc.html"
    yol = klasor / "index.html"
    if yol.exists():
        ham = yol.read_text(encoding="utf-8")
        if SG.BAS_ISARET in ham and not gercek.exists():
            gercek.write_text(ham, encoding="utf-8", newline="\n")
    yol.write_text(YONLENDIRME.replace("__SAYFA__", SAYFA_ADI)
                   .replace("__ANAHTAR__", anahtar),
                   encoding="utf-8", newline="\n")
    return yol


SUNUCU_VARSAYILAN = {
    "_okubeni": ("Hesaplama sunucusunun adresi. Bu dosyayi SAYFA okur; "
                 "sayfayi yeniden uretmeye gerek kalmadan sistemi acip "
                 "kapatabilmek icin ayri duruyor."),
    "adres": "",
    "_adres_nedir": ("Hesaplama arayuzunun ACIK adresi "
                     "(ornek: https://onko.ornek-tunel.app). BOS "
                     "birakilirsa sayfa hic yoklama yapmaz ve dogrudan "
                     "'sistem kapali' der."),
    "yoklama_ms": 6000,
    "colab": "",
}


def sunucu_ayari_yaz(cikti: Path, colab: str = "") -> Path:
    """`sunucu.json` yoksa GUVENLI varsayilanla olusturur; VARSA dokunmaz.

    NEDEN DOKUNMUYOR: bu dosya Arat'in sistemi acip kapatma dugmesi.
    Sayfayi her yeniden urettigimizde ustune yazsaydik, Arat sistemi
    actiktan sonra ilk uretimde SESSIZCE kapanirdi.

    NEDEN VARSAYILAN BOS: hicbir makine, sahibi acikca yazmadan
    disariya acilmis gorunmesin. Bos adres = sayfa yoklama bile
    yapmaz, dogrudan "sistem kapali" der.
    """
    yol = cikti / "sunucu.json"
    if yol.exists():
        # TEK ISTISNA: `colab` alani. O bir operator dugmesi DEGIL, kodun
        # karari (hangi defter giris noktasi). A38'de defter degisti ve bu
        # dosya dokunulmadigi icin sitedeki dugme hala eski deftere
        # gidiyordu -- kirik olmadigi icin kimse fark etmezdi. `adres` ve
        # geri kalan her alan OLDUGU GIBI korunuyor.
        if colab:
            try:
                mevcut = json.loads(yol.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                print(f"  [UYARI] sunucu.json okunamadi, dokunulmadi: {e}")
                return yol
            if isinstance(mevcut, dict) and mevcut.get("colab") != colab:
                mevcut["colab"] = colab
                yol.write_text(
                    json.dumps(mevcut, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")
                print(f"  sunucu.json: Colab defteri guncellendi -> {colab}")
        return yol
    ayar = dict(SUNUCU_VARSAYILAN)
    if colab:
        ayar["colab"] = colab
    yol.write_text(json.dumps(ayar, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8", newline="\n")
    return yol


def defteri_guncelle(bag: str) -> str:
    """Baglantidaki defter yolunu BUGUNKU giris defteriyle degistirir.

    Depo ve dal yayinlanmis kunyeden gelir (tek kaynak), ama HANGI defterin
    giris noktasi oldugu bir KOD kararidir ve zaman icinde degisir: A38 ile
    siteden acilan defter tek tusluk `notebooks/BASLA.ipynb` oldu. Kunyeler
    ise kosumun yapildigi gunku defteri yaziyor. Guncellenmezse site
    ziyaretciyi hala 16 hucrelik ileri duzey deftere gonderirdi -- kirik bir
    bag degil, ama yanlis deneyim; yani kimse fark etmezdi.
    """
    onek = "https://colab.research.google.com/github/"
    if not bag.startswith(onek):
        return bag
    kuyruk = bag[len(onek):]
    parcalar = kuyruk.split("/blob/", 1)
    if len(parcalar) != 2:
        return bag
    depo = parcalar[0]
    dal_ve_defter = parcalar[1].split("/", 1)
    if len(dal_ve_defter) != 2:
        return bag
    dal = dal_ve_defter[0]
    return f"{onek}{depo}/blob/{dal}/{config.COLAB_NOTEBOOK}"


def colab_bagini_bul(paketler: List[Dict]) -> str:
    """Yayinlanmis kunyelerden Colab baglantisini okur.

    Bag zaten her hedefin `veri.json`'unda duruyor (07_yayinla yaziyor).
    Ikinci kez elle yazmak yerine oradan aliniyor -- tek kaynak. Yalnizca
    defter yolu bugunku giris defteriyle degistiriliyor (bkz. yukarisi).
    """
    for p in paketler:
        kunye = (p.get("veri") or {}).get("kunye") or {}
        bag = (kunye.get("colab_baglanti") or "").strip()
        if bag.startswith("https://colab.research.google.com/"):
            return defteri_guncelle(bag)
    return ""


def main() -> None:
    ap = argparse.ArgumentParser(
        description="OnkoSilico sitesi: sonuclar, giris, Ogren, site haritasi")
    ap.add_argument("--cikti", default="docs", help="varsayilan: docs")
    ap.add_argument("--kok", default=None,
                    help="kosumlarin bulundugu kok (varsayilan: proje koku)")
    ap.add_argument("--alan-adi", default=None)
    ap.add_argument("--yalniz-icindekiler", action="store_true",
                    dest="yalniz_icindekiler",
                    help="sonuc govdelerini GOMME; yalnizca eski bicim "
                         "icindekiler sayfasi uret")
    ap.add_argument("--yonlendirme-yok", action="store_true",
                    dest="yonlendirme_yok",
                    help="eski <hedef>/index.html adresleri DEGISTIRILMESIN")
    args = ap.parse_args()

    kok = Path(args.kok).expanduser().resolve() if args.kok \
        else config.PROJECT_ROOT
    cikti = Path(args.cikti).expanduser().resolve()
    # Alan adi ucuncu bir yerden de okunuyor: yayin klasorundeki CNAME.
    # NEDEN (A25'in ikinci yarisi): kapak yayindan yeniden uretilirken
    # --alan-adi unutulunca adres satiri SESSIZCE dusuyordu. Alan adi
    # zaten `docs/CNAME` dosyasinda yaziyor -- GitHub Pages onu okuyor,
    # kapak da okuyabilir. Boylece yeniden uretim hicbir bayrak
    # gerektirmiyor.
    alan = args.alan_adi or (config.ortam_oku("ALAN_ADI") or "")
    if not alan:
        cname = cikti / "CNAME"
        if cname.exists():
            try:
                alan = cname.read_text(encoding="utf-8").strip().splitlines()[0]
            except (OSError, IndexError):
                alan = ""

    kosumlar = []
    for anahtar in H.KATALOG:
        b = kosum_bilgisi(anahtar, kok)
        if b:
            kosumlar.append(b)
    if not kosumlar:
        sys.exit(
            f"[HATA] {kok} altinda sitesi uretilmis hedef YOK.\n"
            "  Iki yerlesim araniyor:\n"
            f"    - kosum koku  : {kok}/<hedef>/site/index.html\n"
            f"    - yayinlanmis : {kok}/<hedef>/index.html\n"
            "  Kosum kokun baska bir yerdeyse --kok ile goster; yayindan\n"
            "  uretmek icin: python src/kapak.py --kok docs --cikti docs\n"
            "  Hic kosum yoksa once 07_yayinla.py kostur.")

    # --- A33: her hedefin SONUC govdesi de ayni sayfaya giriyor -------
    paketler = []
    eksik = []
    if not args.yalniz_icindekiler:
        for b in kosumlar:
            yer = yerlesim_bul(b["anahtar"], kok)
            if yer is None:
                continue
            # Kosum yerlesiminde veri.json sayfanin YANINDA duruyor.
            veri_yolu = yer["sayfa"].parent / "veri.json"
            if not veri_yolu.exists():
                eksik.append((b["anahtar"], f"{veri_yolu} yok"))
                continue
            try:
                paketler.append(SG.hedef_paketi(b["anahtar"], yer["sayfa"],
                                                veri_yolu))
            except SG.GovdeYok as exc:
                # Bir hedefin govdesi okunamazsa OTEKILER yayinlanmaya
                # devam etsin; ama sebep EKRANA yazilsin, sessiz bir
                # eksilme olmasin.
                eksik.append((b["anahtar"], str(exc)))

    cikti.mkdir(parents=True, exist_ok=True)
    # Gec yukleme: bu uc modul `kapak`i kendileri de yukluyor.
    import ana_sayfa
    import ogren
    import site_haritasi
    import site_seridi as SS
    # "Ogren" EN ONCE: bir yazida hata varsa uretim burada durur ve hicbir
    # sayfa degismez. Giris sayfasi ve site haritasi da YAYINDAKI yazilari
    # buradan aliyor (taslaklar hicbirinde yok).
    yazilar = ogren.uret(cikti, kok=kok, alan=alan)
    sayfa = kapak_html(
        kosumlar, alan, paketler, colab_bagini_bul(paketler),
        bas_ek=SS.seo("OnkoSilico: örnek tarama sonuçları",
                      "Beş hedef proteinde yapılmış örnek denizel doğal ürün "
                      "taramalarının sonuçları, yöntemi ve sınırları.",
                      SAYFA_ADI, alan))
    # A72: Turkce bloklara dil anahtari (`src/sayfa_dili.py`).
    sayfa = SD.anahtarla_guvenli(sayfa)
    (cikti / SAYFA_ADI).write_text(sayfa, encoding="utf-8", newline="\n")
    boyut = (cikti / SAYFA_ADI).stat().st_size / 1000
    print(f"  [ok] {cikti / SAYFA_ADI}  ({len(kosumlar)} hedef, "
          f"{len(paketler)} sonuc govdesi, {boyut:.0f} kB)")
    for b in kosumlar:
        # Sayilarin NEREDEN okundugu yaziliyor: ayni kapak iki farkli
        # kaynaktan uretilebiliyor, hangisinin kullanildigi gorunmezse
        # eksik bir sayinin sebebi aranamaz.
        govde = "govde VAR" if any(p["anahtar"] == b["anahtar"]
                                   for p in paketler) else "govde YOK"
        print(f"    - {b['ad']:10s} aday={b.get('aday')}  "
              f"esigi gecen={b.get('esik_gecen')}  "
              f"[{b.get('kaynak')}, {govde}]")
    for anahtar, sebep in eksik:
        print(f"    [DIKKAT] {anahtar}: sonuc govdesi alinamadi — {sebep}")

    # --- Sistemin acik/kapali dugmesi ---------------------------------
    ayar_yolu = sunucu_ayari_yaz(cikti, colab_bagini_bul(paketler))
    try:
        _ayar = json.loads(ayar_yolu.read_text(encoding="utf-8"))
        _adres = (_ayar.get("adres") or "").strip()
    except (OSError, ValueError) as exc:
        _adres = ""
        print(f"    [DIKKAT] {ayar_yolu} okunamadi ({exc}); sayfa her "
              f"durumda 'sistem kapali' gosterecek.")
    print(f"    [sunucu] {ayar_yolu.name}: "
          + (f"adres={_adres} (sayfa yoklayacak)" if _adres else
             "adres BOS -> sayfa dogrudan 'sistem kapali' diyecek"))

    # --- Eski adresler kirilmasin -------------------------------------
    if paketler and not args.yonlendirme_yok:
        for p in paketler:
            yaz = yonlendirme_yaz(cikti, p["anahtar"])
            if yaz:
                print(f"    [yonlendirme] {yaz}")

    # --- A84: sitenin geri kalani -------------------------------------
    ana_sayfa.yaz(cikti, kosumlar, yazilar, alan)
    site_haritasi.yaz(cikti, yazilar, alan)


if __name__ == "__main__":
    main()
