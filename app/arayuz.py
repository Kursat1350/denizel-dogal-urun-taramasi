#!/usr/bin/env python3
"""
arayuz.py — OnkoSilico: web arayuzu.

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
import contextvars
import html as _html
import os
import re
import secrets
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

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
import alanlar as AL  # noqa: E402
import hedefler as HED  # noqa: E402
import is_yoneticisi as IY  # noqa: E402
import onbellek as OB
import hiz_kaydi as HK  # noqa: E402
import temizlik as TEM  # noqa: E402
import hata_bildirimi as HB  # noqa: E402
import sonuclar as SON  # noqa: E402

try:
    import gradio as gr
except ImportError:  # noqa: BLE001
    sys.exit("gradio kurulu degil. Kur:  pip install 'gradio>=4.44'")

if not hasattr(gr, "Timer"):
    sys.exit(f"gradio surumu cok eski ({getattr(gr, '__version__', '?')}). "
             f"Canli gunluk icin gr.Timer gerekiyor:\n"
             f"  pip install -U 'gradio>=4.44'")

# ---------------------------------------------------------------------------
# CALISMA ALANI BAGLAMI
#
# ESKIDEN burada tek bir satir vardi: YONETICI = IY.YON(). Tek yonetici +
# tek config koku demek, siteye giren herkesin ayni kosuyu ve ayni sonuc
# klasorunu paylasmasi demekti (bkz. app/alanlar.py baslik notu).
#
# Artik her istek bir ALANA baglanir. Bunu her fonksiyonda elle yazmak yerine
# @alanli sarmalayicisi kullaniliyor: sarilan fonksiyonun ILK parametresi
# alan anahtari olur, govdesi ise config'in dogru koke bagli oldugu bir
# baglam icinde kosar.
# ---------------------------------------------------------------------------
_AKTIF_ALAN: contextvars.ContextVar = contextvars.ContextVar(
    "gbm_aktif_alan", default=None)
# Kullanicinin YAZDIGI ham anahtar. Yalnizca alan_degistir'in isine yarar
# (gecersiz anahtari "gecersizdi, yenisini actim" diye soyleyebilmek icin);
# sarmalayici ilk argumani tukettigi icin ic fonksiyona ulasmiyor.
_HAM_ANAHTAR: contextvars.ContextVar = contextvars.ContextVar(
    "gbm_ham_anahtar", default="")


def YON() -> "IY.IsYoneticisi":
    """Bu isteğin alanina ait is yoneticisi.

    Alan baglami yoksa (ornek: dogrudan cagrilan bir test) eski tek
    kullanicilik yoneticiye donulur; sessizce baska bir alana yazmaktan iyidir.
    """
    alan = _AKTIF_ALAN.get()
    if alan is None:
        return IY.YONETICI
    return IY.yonetici_al(alan.kok, AL.alt_surec_ortami(alan))


def aktif_alan():
    """Bu isteğin alani (yoksa None)."""
    return _AKTIF_ALAN.get()


def alanli(fn=None, *, olustur: bool = False):
    """Handler'i alan baglamina sar. Sarilan imza: fn(anahtar, *eski_args).

    Gradio girdilerinde bu yuzden alan durumu HER ZAMAN ilk sirada olmali.
    Unutulursa handler baska bir kullanicinin klasorunu okur; bunu yakalamak
    icin tests/test_arayuz.py yapisal bir denetim kosuyor.
    """
    def sar(f):
        def sarmal(anahtar=None, *a, **kw):
            alan, _yeni = AL.alan_ac(anahtar)
            jeton = _AKTIF_ALAN.set(alan)
            ham = _HAM_ANAHTAR.set("" if anahtar is None else str(anahtar))
            try:
                with AL.alan_baglami(alan, olustur=olustur):
                    return f(*a, **kw)
            finally:
                _AKTIF_ALAN.reset(jeton)
                _HAM_ANAHTAR.reset(ham)
        # functools.wraps BILEREK kullanilmiyor: __wrapped__ birakiyor ve
        # Gradio imzayi inspect ile oradan okuyor. O zaman her olay icin
        # "Expected 0 arguments, received 1" uyarisi basiliyor (alan
        # anahtarini fazladan argument saniyor). Ad ve docstring elle
        # kopyalaniyor, imza ise *a ile acik kaliyor.
        sarmal.__name__ = getattr(f, "__name__", "sarmal")
        sarmal.__qualname__ = getattr(f, "__qualname__", sarmal.__name__)
        sarmal.__doc__ = f.__doc__
        sarmal.__gbm_alanli__ = True            # yapisal test bunu ariyor
        sarmal.__gbm_ic__ = f
        return sarmal
    return sar if fn is None else sar(fn)

# ---------------------------------------------------------------------------
# Giris bilgileri (ISTEGE BAGLI)
#
# VARSAYILAN: SIFRE YOK. Colab'da arayuzu acan herkes kendi calisma
# ortamini ve kendi rastgele baglantisini alir; herkesin kullanmasi istenen
# yol bu.
#
# ESKI HAL (kapandi, DUZELTILECEKLER A37): kullanici adi ve sifre bu
# dosyaya ve ARAYUZ.md'ye DUZ METIN yazilmisti. Depo herkese acik oldugu
# icin sifre herkesin okuyabilecegi yerdeydi (ve git gecmisinde kalir):
# gercek bir koruma saglamiyor, ustelik "korunuyor" izlenimi veriyordu.
# Sifre kaynaktan CIKARILDI. Yerine ISTEGE BAGLI bir giris var: sunucuyu
# kuran kisi kendi bilgisini ortam degiskeninden verir.
#
#   ONKO_KULLANICI ve ONKO_SIFRE ikisi de doluysa giris SORULUR.
#   Ikisi de yoksa giris sorulmaz.
#   Yalniz biri varsa sunucu BASLAMAZ (yarim bilgi sessizce "sifresiz"
#   gibi davranmasin).
#
# Bilgiyi kaynaga, belgeye ya da depoya YAZMA.
# ---------------------------------------------------------------------------
# Gizlilik metninin adresi. Depodaki GIZLILIK.md'ye bakar; dosya yerelde de
# duruyor ama arayuz Colab'da kosarken yerel yol tiklanabilir olmadigi icin
# depo adresi veriliyor.
GIZLILIK_ADRESI = ("https://github.com/Kursat1350/"
                   "denizel-dogal-urun-taramasi/blob/main/GIZLILIK.md")

KULLANICI = config.ortam_oku("KULLANICI") or None
SIFRE = config.ortam_oku("SIFRE") or None


def giris_gerekli(kullanici, sifre) -> bool:
    """Giris yalnizca IKI bilgi de dolu ise sorulur."""
    return bool(kullanici) and bool(sifre)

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
# UCUNCU TUZAK (cok kullanicili duzen): indirme yollari artik SUNUCU kokunun
# altinda degil, her kullanicinin kendi alaninin altinda. Alanlar calisma
# aninda aciliyor, Gradio izin listesi ise bir kez kuruluyor; o yuzden tek tek
# alanlar degil ALANLAR KLASORU aciliyor. Bu klasorde yalnizca pipeline
# ciktilari ve kullanicinin yukledigi ligandlar var -- kod yok, yani
# arayuz.py'deki acik metin sifre bu ucla ALINAMAZ. Bir alanin icerigine
# erisim 16 haneli alan anahtarini bilmeye bagli (bkz. alanlar.py).
def _indirilebilir_yollar() -> list:
    anahtarlar = list(HED.KATALOG) + [config.HEDEF.anahtar]
    yollar = []
    for anahtar in dict.fromkeys(anahtarlar):          # sira korunur, tekil
        d = config.hedef_dizinleri(anahtar)
        yollar += [d["results"], d["figures"], d["site"]]
    yollar.append(AL.ALANLAR_DIZIN)
    return [str(p) for p in yollar]


INDIRILEBILIR_YOLLAR = _indirilebilir_yollar()

GIRIS_NOTU = (
    "<div style='text-align:left;max-width:46rem;margin:0 auto'>"
    "<b>Giriş</b><br>Bu arayüzü kuran kişi bir giriş bilgisi tanımladı. "
    "Kullanıcı adını ve şifreyi ona sor. Büyük/küçük harf ve fazla boşluk "
    "farkı sorun değil.</div>")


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


def giris_yazdir(kullanici: str, sifre: str | None = None) -> None:
    """Giris istendigini konsola yazar. SIFREYI YAZMAZ: konsol ve Colab
    ciktilari paylasilir/kaydedilir; sifreyi veren kisi zaten bilir."""
    print("\n" + "=" * 70)
    print("  GIRIS ISTENIYOR  (kullanici adi ve sifre senin verdigin bilgiler)")
    print(f"    kullanici : [{kullanici}]")
    print("    sifre     : (gizli; yazdirilmaz)")
    print("=" * 70)


CSS = """
.gbm-baslik {font-size: 1.35rem; font-weight: 700; margin-bottom: .1rem}
.gbm-alt {opacity: .72; font-size: .9rem}
#buyuk_tus button {font-size: 1.05rem !important; padding: .85rem !important}
.gbm-cubuk {height: 16px; background: #243244; border-radius: 9px; overflow: hidden}
.gbm-dolgu {height: 100%; background: linear-gradient(90deg,#2f8f6b,#49c196);
            transition: width .4s ease}
.gbm-gpu {border-radius: 10px; padding: 14px 18px; margin: 10px 0 4px;
           font-size: 1rem; line-height: 1.55}
.gbm-gpu-yok {border: 3px solid #b3261e; background: #fdecea; color: #5f1512}
.gbm-gpu-var {border: 2px solid #1b7f37; background: #e8f7ec; color: #0f3d1c}
.gbm-gpu-bas {font-size: 1.35rem; font-weight: 800; margin-bottom: .35rem}
.gbm-gpu b, .gbm-gpu strong, .gbm-gpu code {color: inherit}
.gbm-gpu code {background: rgba(0,0,0,.08); padding: 1px 5px; border-radius: 4px}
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


def hiz_kaynagi() -> Tuple[float | None, str]:
    """Ligand basina kac saniye, VE bu sayinin NEREDEN geldigi.

    A40 madde 5. Uc hal var ve ucu de kullaniciya ayri ayri soylenir:

    1. Bu makinede olculdu  -> `src/hiz_kaydi.py` dosyasindaki son olcum.
       En guvenilir sayi budur, cunku kullanicinin kendi donaniminda,
       kendi paralellik ayariyla alindi.
    2. Baska makinede olculdu -> config.YERLESTIRME_SANIYE_PER_LIGAND.
       Gercek bir olcum ama BASKA bir bilgisayara ait (10 Aralik 2026,
       i7-5500U, 4 paralel is). Colab'da 2 islemci cekirdegi veriliyorsa
       bu sayi iyimser kalir. Eskiden ekranda "bu makinede" yaziyordu;
       dogru olcum, yanlis makine icin sunuluyordu.
    3. Hic olcum yok -> sayi verilmez. Uydurmuyoruz.

    Donen sure DUVAR SAATIYLE ligand basinadir: olcum tek iscinin gordugu
    sureyi sakliyor, burada paralel is sayisina bolunuyor.
    """
    return HK.duvar_saati(getattr(config, "VINA_EXHAUSTIVENESS", None))


def sure_metni() -> str:
    """Yerlestirme suresi tahminini OLCULEN degerden uretir.

    ESKIDEN burada elle yazilmis sabit bir saat araligi vardi; hicbir
    olcume bagli degildi. Sonra sabit bir OLCUME baglandi, ama o olcum
    baska bir makineye aitti ve ekranda "bu makinede" yaziyordu. Artik
    once bu makinenin kendi olcumune bakiliyor (bkz. hiz_kaynagi).
    """
    sn, kaynak = hiz_kaynagi()
    if not sn:
        return ("Yerlestirmenin bu makinede ne kadar surdugu <b>henuz "
                "olculmedi</b>, bu yuzden sure yazmiyoruz. Ilk kosunun "
                "ilk ligandlari bitince ekranda gercek ortalama gorunur "
                "ve bir sonraki kosuda buraya da yazilir. Sayfayi "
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
    if kaynak == "bu makinede olculdu":
        bas = (f"Yerlestirme bu makinede ligand basina <b>~{sn:.0f} s</b> "
               f"surer — bu sayi <b>burada, senin kosunda olculdu</b>.")
    else:
        bas = (f"Yerlestirme ligand basina <b>~{sn:.0f} s</b> surebilir. "
               f"<b>Dikkat:</b> bu sayi bu makinede degil, <b>baska bir "
               f"bilgisayarda</b> olculdu (4 paralel is). Colab'da daha az "
               f"islemci cekirdegi verilirse daha uzun surer. Ilk kosundan "
               f"sonra burada senin makinenin gercek sayisi yazacak.")
    parca = [bas]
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
            f"hic dokunulmaz. Ilk kosu bitince kalan parti icin yeniden "
            f"baslatman yeterli. Sinir donanim kaynakli, bilimsel bir "
            f"tercih degil.")


def kurulum_uyarisi() -> str:
    """Tusa basmadan ONCE: ilk kurulum mu, yoksa her sey hazir mi? (A29)

    OLCULEN KUSUR (18 Aralik 2026): tusun ustunde "10-20 dk" yaziyordu.
    Ekran karti olmayan bir makinede tusa basildi; asama 0 once torch
    (547 MB) + CUDA paketlerini, sonra GNINA'yi (1.9 GB) ve IKINCI bir CUDA
    takimini indirmeye basladi. 4,5 GB'ta durduruldu, hala bitmemisti ve
    indirilenlerin hicbiri kullanilmayacakti. Kullanici ne kadar veri
    inecegini, ne kadar disk gidecegini ONCEDEN goremiyordu.

    Sayilar UYDURULMUYOR: sunucunun kendi yorumlayicisinda hangi paketin
    kurulu oldugu gercekten olculuyor, GNINA icin `bin/gnina` dosyasina
    bakiliyor. Olculemeyen sey (geri kalan paketlerin toplam boyutu) "bilinmiyor"
    diye yaziliyor.
    """
    import importlib.util as _iu
    paketler = {"rdkit": "rdkit", "pandas": "pandas", "numpy": "numpy",
                "scipy": "scipy", "scikit-learn": "sklearn",
                "matplotlib": "matplotlib", "tqdm": "tqdm", "joblib": "joblib",
                "chembl_webresource_client": "chembl_webresource_client",
                "openbabel-wheel": "openbabel", "meeko": "meeko",
                "pdb2pqr": "pdb2pqr", "propka": "propka", "plip": "plip",
                "prolif": "prolif", "MDAnalysis": "MDAnalysis"}
    eksik = [ad for ad, modul in paketler.items() if not _iu.find_spec(modul)]
    gnina_var = (config.BIN_DIR / "gnina").exists()
    gnina_inecek = config.GNINA_ETKIN and not gnina_var

    if not eksik and not gnina_inecek:
        return ("**Sure:** bu sunucuda her sey kurulu, indirme yok — "
                "kisa prova 10-20 dakikada biter.")

    satir = ["**ILK KURULUM: once paketler inecek, bu 10-20 dakika DEGIL.**"]
    satir.append(f"Eksik paket sayisi: {len(eksik)}"
                 + (f" ({', '.join(eksik[:6])}"
                    + (" ..." if len(eksik) > 6 else "") + ")" if eksik else ""))
    if gnina_inecek:
        satir.append("GNINA ikilisi de inecek: **~1.9 GB** (yalnizca ekran "
                     "karti varsa ise yarar; kart yoksa asama 0 bunu "
                     "kendiliginden atlar).")
    satir.append("Geri kalan paketlerin toplam boyutu OLCULMEDI. Gercek "
                 "gozlem: 18 Aralik 2026'da ekran kartsiz bir makinede "
                 "indirme 4,5 GB'a ulasti ve hala bitmemisti.")
    satir.append("Kosu basladiginda asama 0, indirmeden ONCE ne inecegini "
                 "satir satir yazar.")
    return " ".join(satir)


# Yerlestirme kipi. Operatorun --butce 0'i TUM sunucuyu kuyruk kipine alir;
# bu secenek ARASTIRMACININ kendi kosusu icindir: "benim ligandlarim az,
# hepsinin yerlestirilmesini isterim, beklerim".
KIP_SECENEK = [
    ("Hizli — sunucu butcesi kadar yerlestir (onerilen)", "hizli"),
    ("Tam — hepsi yerlestirilsin, bos bir ani bekle", "tam"),
]
KIP_BILGI = ("Tam kipte butce uygulanmaz, ama kuyruga giren her istek "
             "senden once kosar: kosun ancak sunucu bosaldiginda baslar. "
             "Hizli kipte hemen sira alirsin, karsiliginda ligand sayin "
             "butceden coksa en iyileri yerlestirilir.")


def tam_mi(kip) -> bool:
    """Radyo degeri -> tam kip mi. Tanimadigi deger HIZLI sayilir:
    bilinmeyen bir girdi yuzunden kimse farkinda olmadan tum sunucuyu
    bekletmeye baslamasin."""
    return str(kip or "").strip().lower() == "tam"


# ---------------------------------------------------------------------------
# Bilimsel ayarlar (A18 fark 8)
# ---------------------------------------------------------------------------
# NEDEN VAR: bu bayraklar bugune kadar YALNIZCA komut satirindan
# verilebiliyordu. Yani projeyi kuran kisi bariyer esigini degistirebiliyor,
# siteye giren arastirmaci degistiremiyordu -- "tek deneyim" ilkesinin
# (DUZELTILECEKLER.md A18) en somut ihlali. Ayrim su: SUNUCU ISLETME ayarlari
# (butce, temizlik, onbellek paylasimi) operatorde kalir, BILIMSEL ayarlar
# kullanicida olur. Asagidakilerin hepsi bilimsel.
#
# Her ayar, TANIDIGI asamaya gider (bkz. run_all.asama_ek_ayristir). Hepsini
# --extra ile gecirmek AŞAMA 1'i "unrecognized arguments" ile dusururdu.
BILIMSEL_VARSAYILAN = {
    "bbb_esik": float(config.BBB_PROB_THRESHOLD),
    "sadece_kural": False,
    "yeniden_egit": False,
    "top_n": 0,            # 0 / bos = otomatik (kip karari: kontrol/tarama)
    "konformersiz": False,
    "vina_sure": 0,        # 0 = config.VINA_TIMEOUT_S
}


def _sayi(deger, varsayilan=0.0) -> float:
    """Gradio bos bir sayi alanini None ya da "" olarak gonderir."""
    try:
        if deger is None or str(deger).strip() == "":
            return float(varsayilan)
        return float(deger)
    except (TypeError, ValueError):
        return float(varsayilan)


def bilimsel_bayraklar(bbb_esik=None, sadece_kural=False, yeniden_egit=False,
                       top_n=None, konformersiz=False, vina_sure=None,
                       ) -> Tuple[Dict[int, List[str]], List[str]]:
    """Arayuz degerleri -> ({asama: [bayrak...]}, degistirilenlerin ozeti).

    Yalnizca VARSAYILANDAN FARKLI olanlar bayraga cevrilir; boylece hicbir
    seye dokunmayan kullanicinin komutu bugunku komutla birebir ayni kalir
    ve davranis degismez.

    Ozet listesi kullaniciya geri yazilir: sessizce degisen bir bilimsel
    ayar, sonucu okuyan kisinin goremedigi bir karardir.

    Saf fonksiyon: dosya okumaz, ekrana basmaz (bkz. tests/test_arayuz.py).
    """
    ek: Dict[int, List[str]] = {}
    ozet: List[str] = []

    esik = round(_sayi(bbb_esik, BILIMSEL_VARSAYILAN["bbb_esik"]), 3)
    if abs(esik - BILIMSEL_VARSAYILAN["bbb_esik"]) > 1e-9:
        if not 0.0 <= esik <= 1.0:
            raise ValueError("Bariyer olasilik esigi 0 ile 1 arasinda olmali.")
        ek.setdefault(2, []).extend(["--prob-threshold", repr(esik)])
        ozet.append(f"bariyer olasilik esigi {esik:g} "
                    f"(varsayilan {BILIMSEL_VARSAYILAN['bbb_esik']:g})")
    if sadece_kural:
        ek.setdefault(2, []).append("--no-ml-bbb")
        ozet.append("bariyer kapisi YALNIZCA kural tabanli "
                    "(ML modeli kullanilmayacak)")
    if yeniden_egit:
        ek.setdefault(2, []).append("--retrain-bbb")
        ozet.append("bariyer modeli yeniden egitilecek (birkac dakika ekler)")

    n = int(_sayi(top_n, 0))
    if n > 0:
        ek.setdefault(3, []).extend(["--top-n", str(n)])
        ozet.append(f"yerlestirilecek aday sayisi elle {n} "
                    f"(otomatik kip karari devre disi)")
    elif n < 0:
        raise ValueError("Aday sayisi negatif olamaz.")
    if konformersiz:
        ek.setdefault(3, []).append("--konformersiz-de-sec")
        ozet.append("3B konformeri olmayan molekuller de aday secilebilir "
                    "(secilirse yerlestirilemezler)")

    sure = int(_sayi(vina_sure, 0))
    if sure > 0:
        ek.setdefault(4, []).extend(["--vina-timeout", str(sure)])
        ozet.append(f"yerlestirme zaman siniri ligand basina {sure} s "
                    f"(varsayilan {config.VINA_TIMEOUT_S} s)")
    elif sure < 0:
        raise ValueError("Zaman siniri negatif olamaz.")
    return ek, ozet


def onbellek_cumlesi() -> str:
    """Bu hedef icin onbellekte NE HAZIR.

    DUZELTME: eskiden her grup icin OB.girdi_yolu(grup) cagriliyordu, ama
    `ek=` VERILMEDEN. model ve yapi gruplarinin parmak izine asamalar
    `ek` (donem sayisi, redock exhaustiveness...) ekliyor; yani buradan
    hesaplanan yol asamanin kullandigi yol DEGILDI ve bu iki grup
    onbellekte DURUYORKEN de "henuz yok" diye gorunuyordu. Artik diskteki
    kunyeler okunuyor (OB.listele): grup + hedef eslesmesine bakiliyor.

    Kesinlik siniri DURUSTCE yaziliyor: girdinin VAR olmasi onu bu
    kosunun KULLANACAGI anlamina gelmez (ornegin donem sayisini
    degistirirsen parmak izi tutmaz). Bu yuzden "hazir" degil "onbellekte
    var" deniyor.
    """
    try:
        girdiler = OB.listele()
    except Exception:  # noqa: BLE001
        return ""
    if not OB.etkin():
        return ("Paylasilan onbellek <b>kapali</b>: her alan ChEMBL "
                "indirmesini ve model egitimini kendisi yapar.")
    simdiki = config.HEDEF.anahtar
    var_gruplar = set()
    for g in girdiler:
        tanim = OB.GRUPLAR.get(g["grup"]) or {}
        if tanim.get("hedeften_bagimsiz") or g.get("hedef") == simdiki:
            var_gruplar.add(g["grup"])
    hazir, eksik = [], []
    for grup, tanim in sorted(OB.GRUPLAR.items(),
                              key=lambda kv: kv[1]["asama"]):
        # A33: "chembl (asama 1)" yerine "chembl (Molekuller hazirlaniyor)".
        # Numara ana ekrandan kalkti; grup adlari (chembl, bbb, model...)
        # kaliyor cunku onbellek defterinde ayni adla goruluyorlar.
        etiket = f"{grup} ({sade_ad(tanim['asama'])})"
        if tanim.get("kullanici_dosyasi"):
            etiket += "*"
        (hazir if grup in var_gruplar else eksik).append(etiket)
    mb = sum(g["boyut"] for g in girdiler) / (1024 * 1024)
    ozel = sum(1 for g in girdiler if g.get("ozel"))
    satir = (f"Onbellek: <b>{len(girdiler)}</b> girdi, {mb:.1f} MB"
             + (f" ({ozel} tanesi yalnizca senin alaninda)" if ozel else "")
             + ".")
    if hazir:
        satir += (f" Bu hedef icin onbellekte VAR: <b>{', '.join(hazir)}</b> "
                  f"— bu isler buyuk olasilikla yeniden yapilmayacak.")
    if eksik:
        satir += (f" Henuz yok: {', '.join(eksik)} — ilk kosan uretir.")
    if any(t.get("kullanici_dosyasi") for t in OB.GRUPLAR.values()):
        satir += ("<br><span style='opacity:.75'>* senin molekullerinden "
                  "tureyen hesap: yalnizca SENIN alaninda saklanir, baska "
                  "alanlar gormez.</span>")
    return satir


def butce_simdi():
    """(etkin alan sayisi, simdi baslasan bu kosuma dusecek yerlestirme).

    Bütçe 0 ise kapalidir: kimse kisilmaz, kalabalik kuyrukta bekler.
    """
    aktif = IY.etkin_kullanici_sayisi(YON())
    return aktif, int(config.kullanici_butcesi(aktif))


def butce_cumlesi() -> str:
    aktif, butce = butce_simdi()
    if not butce:
        return ("Yerlestirme butcesi <b>kapali</b>: herkes tum ligandlarini "
                "yerlestirir, kalabalikta kuyrukta beklenir.")
    # Ayni sayfanin ust satiriyla AYNI kaynaktan: eskiden burasi sabiti,
    # ustteki satir olculen degeri kullaniyordu ve iki ayri sure yaziyordu.
    sn, _kaynak = hiz_kaynagi()
    sure = f" (~{butce * sn / 60:.0f} dk)" if sn else ""
    return (f"Simdi baslatsan bu kosuna <b>{butce}</b> yerlestirme hakki "
            f"duser{sure} — su an <b>{aktif}</b> calisma alani etkin. "
            f"Ligandin bundan coksa en iyileri yerlestirilir; kacinin "
            f"disarida kaldigi gunlukte sayiyla yazar ve molekullerin "
            f"silinmez. Hepsinin yerlestirilmesini istiyorsan en alttaki "
            f"<b>Gelismis</b> bolumunu ac ve <b>Yerlestirme kipi</b>'ni "
            f"<b>Tam</b> yap: butce uygulanmaz, karsiliginda bos bir an "
            f"beklersin.")


# ---------------------------------------------------------------------------
# A33: SADE ADIM ADLARI
#
# Boru hattinin asamalari kodda 0-7 diye numarali ve teknik adli. Bu
# numaralar BIR YERDE kalmali (gunluk, defter, hata ayiklama), ama ana
# ekranda duran kisi icin hicbir sey ifade etmiyorlar: "AŞAMA 3:
# D-MPNN" cumlesi kullaniciya ne yapildigini soylemiyor.
#
# Bu tablo numarayi SILMIYOR, yanina sade bir ad ve bir gerekce koyuyor.
# Numara yalnizca "Gelismis" bolumunde ve gunlukte gorunur.
# ---------------------------------------------------------------------------
SADE_ADIMLAR: dict = {
    0: ("Hazirlik",
        "Gereken programlar ve veri dosyalari indiriliyor. Ilk kosumda uzun "
        "surer, sonrakilerde neredeyse hic surmez."),
    1: ("Molekuller hazirlaniyor",
        "Denizel molekul kutuphanesi tek bir duzene sokuluyor (tuz temizligi, "
        "yuk duzeltmesi) ve hedefe karsi daha once olculmus molekuller "
        "toplaniyor — model bunlardan ogrenecek."),
    2: ("Beyne gecebilir mi? / Ilac benzerligi",
        "Her molekule bir KAPI uygulaniyor. Hedef beyinle ilgiliyse molekulun "
        "kan-beyin bariyerini gecip gecemeyecegine bakilir; degilse agizdan "
        "alinan bir ilaca benzeyip benzemedigine. Kapidan gecemeyen molekul "
        "bu kosumun ilerisine gitmez."),
    3: ("Hedefe uyanlar tahmin ediliyor",
        "Bir yapay ogrenme modeli, olculmus molekullerden ogrendigiyle kalan "
        "molekullerin hedefe baglanma ihtimalini tahmin ediyor. En umut "
        "verici dilim bir sonraki adima gecer; bu adim ucuz, sonraki pahali."),
    4: ("Hedefe yerlestirme",
        "Her aday molekul, hedef proteinin cebine binlerce farkli duruşta "
        "deneniyor ve en dusuk enerjili yerlesimi bulunuyor. Kosumun en uzun "
        "suren adimi budur."),
    5: ("Yerlesimler yeniden puanlaniyor",
        "Bulunan yerlesimler ikinci bir yontemle yeniden puanlaniyor ve "
        "molekulun proteine hangi noktalardan tutundugu cikariliyor. Bu adim "
        "ekran karti gerektirir; yoksa atlanir ve bu acikca yazilir."),
    6: ("Siralama",
        "Butun puanlar ortak bir olcege cekilip tek bir siralama uretiliyor. "
        "Tek bir yontemin yanilmasina karsi birden fazla puan birlikte "
        "kullanilir."),
    7: ("Sonuc sayfasi yaziliyor",
        "Kosumun sonucu tek bir sayfa olarak yaziliyor: hangi molekuller, "
        "hangi sirayla, neye gore — ve nelerin yapilamadigi."),
}


def sade_ad(asama) -> str:
    """Asama numarasindan sade ad. Tanimadigi numarada numarayi doner."""
    kayit = SADE_ADIMLAR.get(asama)
    return kayit[0] if kayit else (f"Adim {asama}" if asama is not None else "")


def sade_adim_html(asamalar=None) -> str:
    """Kosumun adimlarini SADE adlariyla ve gerekceleriyle listeler.

    A33: "asama numarasi yerine sade adimlar ve her adimin altinda 1-2
    cumle: ne yapiyor, neden." Numarayi burada hic yazmiyoruz; numaraya
    ihtiyaci olan kisi Gelismis bolumunde bulur.
    """
    asamalar = [a for a in (asamalar or TUM_ASAMALAR) if a in SADE_ADIMLAR]
    satir = []
    for sira, a in enumerate(asamalar, start=1):
        ad, nicin = SADE_ADIMLAR[a]
        satir.append(
            f"<div style='margin:.45rem 0'>"
            f"<b>{sira}. {_html.escape(ad)}</b>"
            f"<div class='gbm-alt'>{_html.escape(nicin)}</div></div>")
    return "".join(satir)


def kutuphane_karti() -> str:
    """Molekul kutuphanesi VAR MI — kosu baslamadan ONCE soylenir.

    A30'un kokunu kullaniciya goruyor kilar: kutuphane yokken kosu
    basliyor ve dokuz dakika sonra cokuyordu. Artik ekranda, basmadan
    once yaziyor.
    """
    try:
        import common as _C  # noqa: PLC0415
        yol = _C.find_input_file()
    except Exception:  # noqa: BLE001
        return ("❌ <b>Molekul kutuphanesi yok.</b> Asagidan bir dosya "
                "yuklemeden kosu baslatirsan kosu bir sure ilerler ve sonra "
                "durur. Hazir denizel kutuphane icin: cmnpd.org → Downloads.")
    try:
        bayt = yol.stat().st_size
    except OSError:
        bayt = 0
    # Deneme dosyalari kucuk: "0.0 MB" yazmak dosya bozuk sanilmasina yol
    # aciyordu. 1 MB altinda KB yaziliyor.
    boyut = (f"{bayt / 1e6:.1f} MB" if bayt >= 1e6 else
             f"{max(bayt, 1) / 1024:.0f} KB")
    return (f"✅ <b>Molekul kutuphanesi hazir:</b> "
            f"<code>{_html.escape(yol.name)}</code> ({boyut}). "
            f"Baska bir dosya yuklersen bu dosyanin yerine o kullanilabilir.")


def ne_olacak_metni() -> str:
    """A33 adim 3: BASLAMADAN ONCE okunacak kutu. Surpriz birakmaz.

    Burada hicbir yeni karar verilmiyor; zaten var olan dogrular
    (kapi, sure, butce, onbellek, girdi siniri) TEK YERDE ve basmadan
    ONCE toplaniyor. Daha once bu bilgiler dort ayri yere dagilmisti ve
    bir kismi ancak kosu basladiktan sonra gunlukte goruluyordu.
    """
    h = config.HEDEF
    kapi = config.kapi_adi()
    if h.cns:
        kapi_cumle = (
            f"<b>Hangi kapi calisacak:</b> {_html.escape(kapi)}. "
            f"<b>{_html.escape(h.gorunur_ad)}</b> beyinle ilgili bir hedef "
            f"oldugu icin molekullerin kan-beyin bariyerini gecip gecemedigine "
            f"bakilacak; gecemeyenler elenir. Olculen kutuphanede bu kapidan "
            f"molekullerin yaklasik <b>%63</b>'u geciyor, yani her uc "
            f"molekulden biri burada elenir. "
            f"<b>Neden bu kapi:</b> {_html.escape(config.kapi_gerekcesi())}")
    else:
        kapi_cumle = (
            f"<b>Hangi kapi calisacak:</b> {_html.escape(kapi)}. "
            f"<b>{_html.escape(h.gorunur_ad)}</b> beyin disi bir hedef oldugu "
            f"icin kan-beyin bariyeri elemesi UYGULANMAZ — beyne gecmeyen bir "
            f"molekul bu hedef icin kusurlu degildir. Onun yerine agizdan "
            f"alinan ilaclara benzerlik araniyor; olculen kutuphanede "
            f"Lipinski'den <b>%80</b>, Veber'den <b>%74</b> geciyor. "
            f"<b>Neden bu kapi:</b> {_html.escape(config.kapi_gerekcesi())}"
            + (f" <b>Kaynak:</b> {_html.escape(config.kapi_kaynagi())}"
               if config.kapi_kaynagi() else ""))
    etiket_cumle = (
        "<b>Hicbir molekulu kaybetmeyen olcumler:</b> PAINS, Brenk, QED, "
        "sentezlenebilirlik ve dogal urun benzerligi her molekul icin "
        "hesaplanir ama <b>eleme yapmaz</b>: yalnizca sonuc tablosunda "
        "etiket olarak gorunur, karari sen verirsin.")
    indirme_cumle = (
        "<b>Ilk kosumda indirme:</b> gereken programlar ve veri dosyalari "
        "ilk kez <b>birkac gigabayt</b> yer kaplar ve internet hizina gore "
        "uzun surebilir. Ikinci kosumda bu adim neredeyse hic surmez.")
    parca = [
        f"<b>Tahmini sure:</b> {sure_metni()}",
        kapi_cumle,
        etiket_cumle,
        indirme_cumle,
        f"<b>Bu kosuma dusen pay:</b> {butce_cumlesi()}",
    ]
    onb = onbellek_cumlesi()
    if onb:
        parca.append(f"<b>Zaten hazir olanlar:</b> {onb}")
    colab = colab_notu()
    if colab:
        parca.append(colab)
    # sinir_metni() markdown uretiyor (**kalin**); bu kutu HTML oldugu icin
    # kalin isaretleri cevriliyor. Metnin KENDISI degismiyor: ayni cumle
    # yukleme bolumunde de gorunuyor, iki yerde iki ayri dogru olmasin.
    sinir = sinir_metni().strip()
    if sinir:
        parca.append(re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>",
                            sinir.replace("\n", " ")).strip())
    return ("<div class='gbm-alt' style='line-height:1.75'>"
            + "<br><br>".join(parca) + "</div>")


def colab_notu() -> str:
    """A40 madde 6: UCRETSIZ COLAB ICIN DURUST KULLANIM NOTU.

    Neden burada: kullanici "basla" tusuna basmadan once ucretsiz Colab'in
    ne GARANTI ETMEDIGINI bilmeli. Bugune kadar bunu ancak oturumu
    kapandiktan sonra ogreniyordu.

    Bu kutuda HILE YOK ve olmayacak (A40 madde 7): oturumu yapay
    etkinlikle "canli tutan" kodlar Colab'in verdigi bir yol degil ve
    kisitlari dolanma girisimi oturumun sonlandirilmasina yol
    acabilir. Onun yerine kullaniciya gercekten ise yarayan uc sey
    soyleniyor: sekmeyi kapatma, bilgisayari uyutma, ve isin ne kadar
    surecegine gore bolmeyi dusun.

    Yalnizca gecici bir Colab oturumunda gorunur: Drive'a baglanmis ya
    da kendi bilgisayarinda kosan kullaniciyi ilgilendirmiyor.
    """
    try:
        if not SON.gecici_oturum_mu():
            return ""
    except Exception:  # noqa: BLE001
        return ""
    satir = [
        "<b>Ucretsiz Colab hakkinda durust not:</b> Google ucretsiz "
        "oturumun ne kadar sureceginin GARANTISINI vermiyor; bosta "
        "kalan oturum kapanir, sureleri yayimlamiyorlar ve ucretsiz "
        "katmanda bir defter en fazla 12 saat kosar. Bu yuzden:",
        "• <b>Sekmeyi kapatma</b> ve bilgisayarin uyumasin — oturum "
        "tarayici sekmesine bagli.",
        "• Bu araç kapanmaya <b>dayanikli</b> yazildi: biten her "
        "yerlestirme ve her puanlama parcasi aninda diske yaziliyor, "
        "yeniden baslatirsan is BASTAN degil kaldigi yerden surer. Ama "
        "oturum kapanirsa dosyalar da silinir — bu yuzden asagidaki "
        "<b>ara sonucu indir</b> dugmesi var.",
        "• Oturumu <b>yapay olarak canli tutan hicbir numara eklemedik</b>; "
        "Google boyle bir yol vermiyor ve kisitlari dolanmaya calismak "
        "oturumun kapatilmasina yol acabilir.",
        "• Daha uzun ve kesintisiz oturum istiyorsan Colab'in ucretli "
        "plani (Colab Pro) bir secenek — <b>zorunlu degil</b>, bu araç "
        "ucretsiz katmanda calisacak bicimde yazildi.",
    ]
    return "<br>".join(satir)


def durum_metni() -> str:
    d = YON().durum()
    if d["kuyrukta"]:
        # Kuyruk hali "Hazir" ile karistirilamaz: kullanici tusa BASTI, istek
        # kabul edildi, sadece sirasi gelmedi. Eskiden bu hal yoktu cunku
        # ikinci istek reddediliyordu.
        k = d["kuyruk"]
        if d.get("tam"):
            # TAM kipte sira numarasi YANILTICI olurdu: 1. sirada olsa bile
            # arkadan gelen her normal istek onune geciyor. Kullaniciya
            # beklemesinin GERCEK kuralini soylemek zorundayiz.
            onunde = max(0, k["bekleyen"] - 1)
            return (f"### ⏸ Kuyrukta — **tam kip**, bos an bekleniyor\n"
                    f"Butce uygulanmayacak: ligandlarinin **hepsi** "
                    f"yerlestirilecek. Karsiligi bekleme — kuyruga giren "
                    f"her istek senden ONCE kosar.\n\n"
                    f"Su an **{k['kosan']}** kosu suruyor, **{onunde}** "
                    f"istek seni gecebilir. Beklenen sure: "
                    f"{_sure(d['bekleyen_s'])} oldu.\n\n"
                    f"Beklemek istemiyorsan **DURDUR**'a bas ve kipi "
                    f"*Hizli*'ya alip yeniden baslat: o zaman hemen sira "
                    f"alirsin, karsiliginda butce kadar yerlestirme "
                    f"yapilir. Hicbir hesap baslamadigi icin kaybedilen "
                    f"is olmaz.")
        return (f"### ⏸ Kuyrukta — sirada **{d['sira']}.** istek sensin\n"
                f"Istegin kabul edildi ve bekliyor; sira gelince "
                f"**kendiliginden** baslayacak, tusa tekrar basmana gerek yok. "
                f"Sayfayi kapatabilirsin.\n\n"
                f"Su an **{k['kosan']}** kosu suruyor, **{k['bekleyen']}** istek "
                f"bekliyor; es zamanli sinir **{k['sinir']}** "
                f"(donanim kaynakli — Vina tum cekirdekleri kullanir). "
                f"Beklenen sure: {_sure(d['bekleyen_s'])} oldu.\n\n"
                f"Vazgecersen **DURDUR**: hicbir hesap baslamadigi icin "
                f"kaybedilen is olmaz.")
    if not d["baslatildi_mi"]:
        devam = IY.IsYoneticisi.devam_asamasi()
        biten = IY.IsYoneticisi.biten_asamalar_diskten()
        # A33: "asama 3 bitti" degil, hangi ISIN bittigi yaziliyor.
        if biten:
            bitenler = ", ".join(sade_ad(a) for a in sorted(biten))
            gecmis = (f"Daha once tamamlanmis adimlar: **{bitenler}** — "
                      f"bunlar yeniden yapilmayacak.")
        else:
            gecmis = "Bu alanda henuz hicbir adim tamamlanmis degil."
        # Butce cumlesi BURADA TEKRARLANMIYOR: ayni cumle 3. adimdaki
        # "ne olacak?" kutusunda, basmadan ONCE okunacagi yerde zaten var.
        # Iki yerde ayni metin, ekrani uzatmaktan baska is gormuyordu.
        return (f"### Hazir — baslamadi\n"
                f"{gecmis} Baslatirsan **{sade_ad(devam)}** adimindan devam "
                f"eder.")

    if d["calisiyor"]:
        # A33: ana ekranda asama NUMARASI degil, sade ad yaziyor. Numara ve
        # teknik ad silinmedi — hemen altinda, kucuk puntoda duruyor; hata
        # ararken ve gunlukle karsilastirirken gerekiyor.
        if d["asama"] is not None:
            ad = sade_ad(d["asama"])
            bas = f"### ⏳ Suren adim: {ad}"
            satir = [bas]
            kayit = SADE_ADIMLAR.get(d["asama"])
            if kayit:
                satir.append(f"<span class='gbm-alt'>{_html.escape(kayit[1])}"
                             f"</span>")
            satir.append(f"<span class='gbm-alt'>(teknik karsiligi: AŞAMA "
                         f"{d['asama']} — {_html.escape(d['asama_adi'])})"
                         f"</span>")
        else:
            satir = ["### ⏳ Kosu basladi"]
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
                f"bulunmus yerlesimler saklandi, yeniden baslatirsan kaldigi "
                f"yerden devam eder, bastan baslamaz.")
    if rc == 0:
        liste = ", ".join(sade_ad(a) for a in d["plan"])
        return (f"### ✅ Bitti\n"
                f"Su adimlar tamamlandi: {liste} ({_sure(d['gecen_s'])}). "
                f"Sonucunu **Sonuc sayfam** sekmesinde acabilirsin.")
    if rc is None:
        return "### Kosu bitiyor…"
    return (f"### ❌ Kosu bir hatayla durdu\n"
            f"{_sure(d['gecen_s'])} sonra durdu. Neyin ters gittigi asagidaki "
            f"**Uyarilar** listesinde ozetleniyor; ayrintisi 'Teknik gunluk' "
            f"bolumunde.\n\n"
            f"<span class='gbm-alt'>(teknik: cikis kodu rc={rc}; gunlukte son "
            f"`[DIKKAT]` / `!!` satirlarina bak)</span>")


def ilerleme_html() -> str:
    d = YON().durum()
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
    d = YON().durum()
    satirlar = []
    for etiket, deger, ok in reversed(d["denetimler"][-120:]):
        isaret = "—" if ok is None else ("OK" if ok else "DIKKAT")
        satirlar.append([isaret, etiket, deger])
    return satirlar or [["—", "(henuz dogrulama satiri yok)", ""]]


def uyari_metni() -> str:
    d = YON().durum()
    if not d["uyarilar"]:
        return "**Uyarilar:** yok."
    son = d["uyarilar"][-25:]
    return ("**Uyarilar** (en yenisi ustte):\n" +
            "\n".join(f"- {u}" for u in reversed(son)))


@alanli
def ne_olacak_yenile():
    """ADIM 3 kutusu — hedef degisince ya da dosya yuklenince tazelenir."""
    return ne_olacak_metni()


@alanli
def kutuphane_yenile():
    """ADIM 2'deki 'kutuphane hazir mi?' satiri."""
    return kutuphane_karti()


@alanli
def canli_yenile():
    d = YON().durum()
    return (durum_metni(), ilerleme_html(),
            SON.hatirlatma_karti(d["gecen_s"], d["calisiyor"]),
            YON().log_metni(500), denetim_tablosu(), uyari_metni())


# ---------------------------------------------------------------------------
# Calisma alani sekmesi
# ---------------------------------------------------------------------------
# Anahtari ADRESTE tasimak (20 Aralik 2026).
#
# "Baska cihazdan ayni oturuma gir" isteginin ikinci yarisi bu. Anahtar
# tarayicida duruyor ve ikinci cihaza KENDILIGINDEN gecmiyor; kullanicinin
# 16 haneli bir diziyi elle tasimasi gerekiyordu. Artik adres cubugunda
# `?alan=<anahtar>` duruyor: adresi kopyalayip oteki cihazda acmak yetiyor.
#
# Okuma: sayfa acilirken adresteki anahtar, tarayicida duranin ONUNE gecer
# (kullanici bir baglantiyi bilerek acmistir).
# Yazma: alan cozuldukten sonra anahtar adrese yazilir (history.replaceState
# -- yeni bir gecmis kaydi birakmaz, geri tusunu bozmaz).
JS_ADRESTEN_OKU = ("(a) => new URLSearchParams(location.search).get('alan') "
                   "|| a")
JS_ADRESE_YAZ = (
    "(a) => { try { if (a) { const u = new URL(location.href); "
    "u.searchParams.set('alan', a); "
    "history.replaceState(null, '', u.toString()); } } "
    "catch (e) {} return []; }")


def tek_alan_notu() -> str:
    """Tek sahipli kipte EKRANDA yazmasi gereken sey.

    Sessizce davranis degistirmek en kotusu olurdu: kullanici, baglantiyi
    actigi herkesin ayni alani gordugunu bilmeli.
    """
    if not AL.tek_alan_kipi():
        return ""
    return (
        "<div class='gbm-gpu gbm-gpu-var' style='font-size:.95rem'>"
        "🔗 <b>Tek kisilik kip acik.</b> Sonuclar bir Google Drive "
        "klasorune yaziliyor, yani bu kurulum tek kisiye ait. Bu yuzden "
        "<b>baska bir cihazdan bu baglantiyi actiginda ayni calisma "
        "alanina</b> dusersin — anahtar yapistirmana gerek yok. "
        "Bunun diger yuzu: baglantiyi verdigin herkes de ayni alani gorur. "
        "Ayri alanlar istiyorsan <code>ONKO_TEK_ALAN=0</code> ile kapat."
        "</div>")


def alan_karti(alan=None) -> str:
    """Kullaniciya kendi alanini anlat: anahtar, klasor, ne zaman acildi."""
    alan = alan or aktif_alan()
    if alan is None:
        return ""
    kunye = alan.kunye()
    olusma = kunye.get("olusturuldu")
    tarih = (time.strftime("%d.%m.%Y %H:%M", time.localtime(olusma))
             if isinstance(olusma, (int, float)) else "?")
    kuyruk = IY.KUYRUK.durum()
    return (
        "<div class='gbm-alt' style='line-height:1.8'>"
        f"<b>Alan anahtarin:</b> <code>{_html.escape(alan.anahtar)}</code><br>"
        f"Acilis: {tarih} &nbsp;·&nbsp; hedef: "
        f"<code>{_html.escape(alan.hedef_istek())}</code><br>"
        f"Ligandlarin, ara dosyalarin ve sonuclarin yalnizca bu alanda. "
        f"Baska bir arastirmacinin kosusu senin sonuclarinin uzerine "
        f"<b>yazamaz</b> ve onun sekmelerinde senin verin <b>gorunmez</b>."
        f"<br>Su an sunucuda <b>{kuyruk['kosan']}</b> kosu suruyor, "
        f"<b>{kuyruk['bekleyen']}</b> istek kuyrukta "
        f"(es zamanli sinir {kuyruk['sinir']})."
        f"<br>{butce_cumlesi()}"
        f"<br>{onbellek_cumlesi()}"
        "</div>"
        + baska_cihaz_notu())


def baska_cihaz_notu() -> str:
    """Ayni alani baska cihazda acmanin IKI yolu."""
    if AL.tek_alan_kipi():
        return ("<div class='gbm-alt' style='margin-top:.5rem'>"
                "<b>Baska cihazdan:</b> bu sayfanin adresini oteki cihazda "
                "ac, yeter. Tek kisilik kip acik oldugu icin ayni alana "
                "dusersin.</div>")
    return (
        "<div class='gbm-alt' style='margin-top:.5rem'>"
        "<b>Baska cihazdan ayni alana girmek icin:</b> adres cubugundaki "
        "adresi oldugu gibi kopyala (sonunda <code>?alan=...</code> "
        "yaziyor) ve oteki cihazda ac. Adresi tasiyamiyorsan, yukaridaki "
        "anahtari asagidaki kutuya yapistirmak da ayni ise yarar."
        "</div>")


ALAN_NOTU = (
    "Bu arac hesap tutmaz. Her tarayiciya bir **alan anahtari** verilir ve "
    "tarayicinda saklanir; sayfayi kapatip acsan da ayni alana donersin. "
    "Anahtar **adres cubugunda da** durur (`?alan=...`): adresi baska bir "
    "cihazda acmak ayni alana girmeye yeter. Adresi tasiyamiyorsan "
    "anahtari asagiya yapistir.\n\n"
    "⚠️ Anahtar bir sifre degildir — anahtari bilen alanin icerigini gorur. "
    "Alanlar birbirinden ayridir, ama anahtarini paylasirsan alanini da "
    "paylasirsin.")


@alanli(olustur=True)
def oturum_ac():
    """Sayfa her acildiginda: alani cozumle ve anahtari tarayiciya geri yaz.

    Anahtar hem BrowserState'e hem de kutuya AYNI cagrida yaziliyor. Eskiden
    kutu ayri bir `.then(lambda a: a, alan_durum, alan_kutu)` ile
    dolduruluyordu; o zincir, BrowserState istemcide henuz guncellenmeden
    kostugu icin kutu BOS kaliyordu -- yani kullanici anahtarini goremiyor,
    dolayisiyla bir yere yazamiyordu.
    """
    alan = aktif_alan()
    return (alan.anahtar, alan.anahtar, alan_karti(alan), hedef_karti(),
            hedef_etiketi())


@alanli(olustur=True)
def alan_degistir():
    """Kullanicinin yapistirdigi anahtara gec. Gecersizse YENI alan acilir.

    ARGUMAN ALMAZ. Sarmalayici ilk girdiyi (burada alan_kutu'nun degeri)
    anahtar olarak TUKETIR; ham metne _HAM_ANAHTAR uzerinden bakiliyor.
    Ic fonksiyona parametre eklemek TypeError verir -- bu tam olarak bir kez
    oldu, bu yuzden tests/test_alanlar.py artik her olayin girdi sayisiyla
    handler'in parametre sayisini karsilastiriyor.
    """
    alan = aktif_alan()
    yeni_anahtar = _HAM_ANAHTAR.get()
    temiz = AL.anahtar_temizle(yeni_anahtar)
    if yeni_anahtar and temiz is None:
        mesaj = ("⚠️ Anahtar bicimi gecersiz (16 haneli onaltilik bekleniyor). "
                 f"Yeni bir alan acildi: `{alan.anahtar}`")
    elif not (yeni_anahtar or "").strip():
        mesaj = f"✅ Yeni calisma alani acildi: `{alan.anahtar}`"
    else:
        mesaj = f"✅ Calisma alanina gecildi: `{alan.anahtar}`"
    return (alan.anahtar, alan.anahtar, mesaj, alan_karti(alan),
            hedef_karti(), hedef_etiketi())


@alanli(olustur=True)
def alan_sifirla():
    """Yeni bos alan ac.

    Girdi ALMAZ -- @alanli anahtar gelmediginde yeni alan acar. Bu, arayuzde
    "her olayin ilk girdisi alan_durum" kuralinin iki bilinen istisnasindan
    biri; digeri alan_degistir (o da kullanicinin YAPISTIRDIGI anahtari
    almak zorunda). Istisnalar tests/test_alanlar.py'de ADIYLA listelidir ve
    liste kapali: ucuncu bir olay bu kurali atlayamaz.
    """
    alan = aktif_alan()
    return (alan.anahtar, alan.anahtar,
            f"✅ Yeni calisma alani acildi: `{alan.anahtar}`",
            alan_karti(alan), hedef_karti(), hedef_etiketi())


# ---------------------------------------------------------------------------
# Buton eylemleri
# ---------------------------------------------------------------------------
def _baslat(asamalar, smoke=False, kip="hizli", bilimsel=None):
    # Bilimsel ayarlar burada bayraga cevriliyor. Gecersiz bir deger
    # (negatif sure, 0-1 disinda esik) kosuyu BASLATMAZ: alt surec zaten
    # argparse hatasiyla duserdi ve kullanici ekranda alakasiz bir
    # "unrecognized arguments" yazisi gorurdu.
    try:
        asama_ek, ozet = bilimsel_bayraklar(**(bilimsel or {}))
    except ValueError as exc:
        return f"⚠️ Bilimsel ayar gecersiz: {exc}"
    # A49: yan etki hedefleri alt surece BU alanin secimiyle gidiyor.
    # Secim yoksa None gecirilir ve davranis degismez (proje varsayilani).
    _alan = aktif_alan()
    _yan = _alan.yan_hedefler() if _alan is not None else None
    oldu, mesaj = YON().baslat(asamalar, smoke=smoke, tam=tam_mi(kip),
                               asama_ek=asama_ek, yan_hedefler=_yan)
    on = "✅ " if oldu else "⚠️ "
    ek = f"  (hedef: **{config.HEDEF.ad}**)" if oldu else ""
    # Degistirilen ayar MESAJDA yazar: kullanici kaydiriciyi oynatip
    # unutursa sonucu varsayilan ayarin sonucu sanardi.
    if oldu and ozet:
        ek += ("\n\n**Varsayilandan farkli bilimsel ayarlar:** "
               + "; ".join(ozet) + ".")
    # A49: yan hedef secimi varsayilandan farkliysa MESAJDA yazar. Aksi
    # halde kullanici secimi unutup sonucu varsayilanin sonucu sanardi --
    # ozellikle taramayi KAPATTIYSA, cunku o zaman rapor "olculmedi" der.
    if oldu and _yan is not None and list(_yan) != list(config.YAN_HEDEFLER):
        ek += ("\n\n**Yan etki hedefleri:** "
               + (", ".join(f"`{a}`" for a in _yan) if _yan
                  else "**hicbiri secilmedi, tarama KAPALI**") + ".")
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
    satir = [
        f"<b>{_html.escape(h.gorunur_ad)}</b>",
        f"ChEMBL <code>{_html.escape(h.chembl_id)}</code> · "
        f"PDB <code>{_html.escape(h.pdb_id)}</code>"
        + (f" · ko-kristal ligand <code>{_html.escape(h.ligand_resname)}</code>"
           if h.ligand_resname else " · ko-kristal ligand: otomatik secilecek"),
        f"On eleme kapisi: <b>{_html.escape(config.kapi_adi())}</b>"
        + ("" if h.cns else
           " — hedef CNS DEGIL, kan-beyin bariyeri elemesi UYGULANMAZ")
        # A3: kapinin ADI yaziyordu, NEDENI yazmiyordu.
        + f"<br><span class='gbm-alt'>Neden: "
          f"{_html.escape(config.kapi_gerekcesi())}</span>",
        f"Pozitif kontrol: {_html.escape(h.kontrol_adi or '(ko-kristal liganddan turetilecek)')}",
    ]
    # A33: SUNUCU KLASOR YOLU ana ekrandan kalkti. Dis kullaniciya
    # "C:\\Users\\...\\alanlar\\1f392..." satiri hicbir sey soylemiyor,
    # ustelik sunucunun ic duzenini gosteriyor. Yol silinmedi: sonucu
    # indirmek zaten "Sonuc sayfam" sekmesinden yapiliyor, yolu gormesi
    # gereken operator onu gunlukte ve Gelismis bolumunde buluyor.
    # A26: once GLIOBLASTOMADAKI ROL, sonra bilinen ilac alani. Eskiden
    # yalnizca "Hastalik/alan: Alzheimer hastaligi" yaziyordu ve kullanici
    # bu hedefin NE ICIN kostugunu goremiyordu.
    yan_etki = h.anahtar in set(config.YAN_HEDEFLER)
    rol = _html.escape(h.gbm_rolu_metni(yan_etki))
    if h.gbm_kaynak:
        rol += f" <i>({_html.escape(h.gbm_kaynak)})</i>"
    satir.insert(1, f"Glioblastomadaki rolu: {rol}")
    if h.hastalik:
        satir.insert(2, f"Bilinen ilac alani: {_html.escape(h.hastalik)}")
    if h.gbm_notu:
        satir.append(f"<i>Gerekce notu: {_html.escape(h.gbm_notu)}</i>")
    if h.notlar:
        satir.append(f"<i>Not: {_html.escape(h.notlar)}</i>")
    return ("<div class='gbm-alt' style='line-height:1.7'>"
            + "<br>".join(satir) + "</div>")


# ---------------------------------------------------------------------------
# A49: YAN ETKI HEDEFLERINI KULLANICI SECIYOR
#
# Yan etki (off-target) isaretlemesi, adayin ISTENMEYEN bir proteine de
# baglanip baglanmadigini soyluyor. Bugune kadar bakilan hedefler SABITTI
# (`config.YAN_HEDEFLER` = ache + maob) ve yalnizca bir ortam degiskeniyle
# degisiyordu, yani arayuzden degil. Kendi reseptorunu ekleyen biri (A27)
# adaylarinin KENDI ilgilendigi baska bir proteine baglanip baglanmadigini
# goremiyordu.
#
# ONEMLI DURUSTLUK NOKTASI: bir hedefin yan hedef olabilmesi icin o hedefin
# KENDI kosusunun bitmis olmasi gerekiyor (kendi sonuc tablosu ve kendi
# referans esigi lazim -- bkz. capraz_hedef.yan_hedef_isaretle). Kosmamis
# bir hedef secilirse uyari URETILMEZ; asama 6 bunu "atlandi" diye yazar.
# O yuzden secenekler, hangisinin kosmus oldugunu SOYLEYEREK sunuluyor:
# kullanici "sectim demek ki bakildi" sanmasin.
# ---------------------------------------------------------------------------
def _yan_hedef_adi(anahtar: str) -> str:
    h = HED.KATALOG.get(anahtar)
    return h.ad if h else anahtar


def yan_hedef_secenekleri() -> List[str]:
    """Secilebilecek yan hedefler, kosmus olup olmadigi YAZILI.

    Havuz: bu alanda kosmus hedefler (kendi ekledigi hedef dahil -- A27
    tanimli hedefler de klasor adiyla burada gorunur) + projenin varsayilan
    yan hedefleri + o an secili olanlar. Son ikisi, henuz kosmamis olsalar
    bile listede durmali: yoksa kullanicinin kendi secimi listeden dusup
    sessizce iptal olurdu.
    """
    kosmus = set(SON.capraz_hedef_secenekleri())
    secili = set(_yan_hedef_secili_anahtarlar())
    havuz = kosmus | set(config.YAN_HEDEFLER) | secili
    havuz.discard(config.HEDEF.anahtar)      # ana hedef yan hedef olamaz
    secenek = []
    for a in sorted(havuz):
        durum = "koşmuş" if a in kosmus else "koşmamış: uyarı üretmez"
        secenek.append(f"{a} — {_yan_hedef_adi(a)} ({durum})")
    return secenek


def _etiketten_yan_anahtar(etiket: str) -> str:
    return str(etiket).split(" — ", 1)[0].strip()


def _yan_hedef_secili_anahtarlar() -> List[str]:
    """Bu alanda SECILI yan hedefler (secim yoksa projenin varsayilani)."""
    alan = aktif_alan()
    secim = alan.yan_hedefler() if alan is not None else None
    if secim is None:
        secim = list(config.YAN_HEDEFLER)
    return [a for a in secim if a != config.HEDEF.anahtar]


def yan_hedef_secili_etiketler() -> List[str]:
    """Secili anahtarlarin ETIKET karsiligi (Gradio deger listesi)."""
    anahtarlar = set(_yan_hedef_secili_anahtarlar())
    return [e for e in yan_hedef_secenekleri()
            if _etiketten_yan_anahtar(e) in anahtarlar]


def yan_hedef_karti() -> str:
    """Secimin BUGUNKU anlamini yazar: neye bakilacak, neye BAKILMAYACAK."""
    alan = aktif_alan()
    secim = alan.yan_hedefler() if alan is not None else None
    etkin = config.yan_hedefler()
    kosmus = set(SON.capraz_hedef_secenekleri())
    if secim is None:
        bas = ("**Seçim yapılmadı**, projenin varsayılanı işliyor: "
               + ", ".join(f"`{a}`" for a in config.YAN_HEDEFLER) + ".")
    elif not secim:
        return ("**Yan etki taraması KAPALI.** Bu seçimle koşarsan "
                "adaylarının başka bir proteine bağlanıp bağlanmadığı "
                "**hiç ölçülmez** ve raporda \"ölçülmedi\" diye yazar. "
                "Bu, \"yan etkisi yok\" demek DEĞİLDİR.")
    else:
        bas = "**Seçilen:** " + ", ".join(f"`{a}`" for a in etkin) + "."
    bekleyen = [a for a in etkin if a not in kosmus]
    if bekleyen:
        bas += ("\n\n⚠️ Şunlar bu çalışma alanında **henüz koşmadı**: "
                + ", ".join(f"`{a}`" for a in bekleyen)
                + ". Bir hedefin yan etki taramasına girebilmesi için "
                "**kendi koşusunun** bitmiş olması gerekiyor (kendi sonuç "
                "tablosu ve kendi referans ilacı gerekli). Bunlar için uyarı "
                "ÜRETİLMEZ; raporda \"atlandı\" diye yazar. Önce o hedefi "
                "`Çalıştır` sekmesinden koştur.")
    return bas


@alanli(olustur=True)
def yan_hedef_uygula(secim):
    """Secimi bu ALANIN kunyesine yaz (sunucu capinda DEGIL)."""
    alan = aktif_alan()
    if alan is None:
        return "⚠️ Çalışma alanı bulunamadı; sayfayı yenile.", gr.update()
    d = YON().durum()
    if d["calisiyor"] or d["kuyrukta"]:
        return ("⚠️ Koşu sürerken yan hedefler değiştirilemez: koşan aşama "
                "eski listeyle yazardı, ekranda ise yenisi görünürdü.",
                gr.update())
    anahtarlar = [_etiketten_yan_anahtar(e) for e in (secim or [])]
    alan.yan_hedefler_ayarla(anahtarlar)
    config.yan_hedef_sec(alan.yan_hedefler())
    return ("✅ Yan etki hedefleri kaydedildi.\n\n" + yan_hedef_karti(),
            gr.update(choices=yan_hedef_secenekleri(),
                      value=yan_hedef_secili_etiketler()))


@alanli(olustur=True)
def yan_hedef_varsayilana_don():
    """Secimi KALDIR: projenin varsayilani tekrar islesin."""
    alan = aktif_alan()
    if alan is None:
        return "⚠️ Çalışma alanı bulunamadı; sayfayı yenile.", gr.update()
    alan.yan_hedefler_ayarla(None)
    config.yan_hedef_sec(None)
    return ("✅ Seçim kaldırıldı.\n\n" + yan_hedef_karti(),
            gr.update(choices=yan_hedef_secenekleri(),
                      value=yan_hedef_secili_etiketler()))


@alanli(olustur=True)
def yan_hedef_yenile():
    """Secenekleri tazele (yeni bir hedef kosmus olabilir)."""
    return (yan_hedef_karti(),
            gr.update(choices=yan_hedef_secenekleri(),
                      value=yan_hedef_secili_etiketler()))


# ---------------------------------------------------------------------------
# A27: KENDI HEDEFINI ARAYUZDEN EKLE
#
# Bugune kadar bu is yalnizca komut satirindan yapilabiliyordu:
#   python src/hedefler.py --sablon hedefim.json   (sonra dosyayi elle doldur)
#   python src/run_all.py --hedef hedefim.json
# Yazilimci olmayan bir arastirmaci icin bu, ozelligin HIC olmamasi demekti
# (A18: Arat dahil herkes ayni deneyimi yasar).
#
# DOGRULAMA AYNI DOGRULAMA. Arayuz kendine gevsek bir kontrol yazmiyor;
# hedefler.formdan() cagiriliyor, o da Hedef.dogrula()'yi calistiriyor.
# Boylece komut satirinda kabul edilen her tanim arayuzde de kabul ediliyor
# ve tersi. Iki ayri kontrol yazilsaydi, biri otekinin reddettigini kabul
# ederdi ve hangisinin dogru oldugu belirsiz kalirdi.
#
# HEDEF ALANA YAZILIYOR, SUNUCUYA DEGIL. Tanim kullanicinin KENDI calisma
# alaninin icine bir .json olarak yaziliyor ve alanin kunyesine o dosyanin
# yolu gecirliyor. Modul duzeyinde ayarlansaydi bir arastirmacinin ekledigi
# hedef siteye giren HERKESIN hedefi olurdu.
# ---------------------------------------------------------------------------
OZEL_HEDEF_DOSYASI = "hedefim.json"

# A19/A27: eklenen hedefin ROLUNU kullanici seciyor. Bu secim suslu degil --
# 2. asamadaki ON ELEME KAPISINI degistiriyor: beyinle ilgili bir hedefte
# molekulun kan-beyin bariyerini gecebilmesi aranir, beyin disi bir hedefte
# aranmaz (beyne gecmeyen bir molekul o hedef icin kusurlu degildir).
# Etiketin METNINDEN tahmin etmek yerine acik bir esleme var: metin
# degistiginde (ya da cevrildiginde) kapinin sessizce yer degistirmesi
# ihtimali kalmasin.
ROL_CNS = "Beyinle ilgili — kan-beyin bariyeri kapısı uygulansın"
ROL_CNS_DISI = "Beyin dışı — ilaç benzerliği kapısı uygulansın"
ROL_SECENEKLERI = {ROL_CNS: True, ROL_CNS_DISI: False}


def _rol_hatasi():
    """Rol secilmemisse VARSAYMA, sor.

    Varsayilan koymak (ornegin "beyin disi") sessizce yanlis kapiyi
    calistirabilirdi: kullanici beyin tumoru hedefi eklerken bariyer
    elemesi hic uygulanmaz ve bunu hicbir yerde gormezdi.
    """
    raise HED.HedefHatasi(
        "Hedefin rolünü seçmedin. Bu seçim ön eleme kapısını belirliyor: "
        "beyinle ilgili bir hedefte molekülün kan-beyin bariyerini "
        "geçebilmesi aranır, beyin dışı bir hedefte aranmaz. Varsayılan "
        "koymuyoruz, çünkü yanlış kapı sessizce çalışırdı.")


def ozel_hedef_kaydet(alan, h):
    """Tanimi alanin icine yaz ve DOSYADAN geri oku.

    Geri okumak sus degil: Hedef.kaynak_istek() ancak "json:<yol>"
    kaynagindan sonra dosya yolunu dondurur. Yazmadan kullanilirsa alt
    surec hedefi katalogda arar ve bulamaz.
    """
    yol = Path(alan.kok) / OZEL_HEDEF_DOSYASI
    HED.json_yaz(h, yol)
    return HED.json_oku(yol)


def ilk_kosu_notu(h=None) -> str:
    """Yeni bir hedefin ILK kosusunda ne olacagi ve ne kadar surecegi.

    NEDEN: katalogdaki bir hedefte agir islerin cogu paylasilan onbellekten
    geliyor. Yepyeni bir hedefte gelmiyor -- ChEMBL'den o hedefin olculmus
    molekulleri indirilecek, aktivite modeli o veriyle egitilecek, PDB yapisi
    indirilip referans ligand dogrulanacak. Bunu onceden soylemezsek
    kullanici "program dondu" sanip durdurur.

    SURE: uydurulmuyor. Yerlestirme suresi bu makinede OLCULMUSSE
    hiz_kaydi'ndan geliyor; olculmemisse bunu acikca soyluyoruz.
    """
    h = h or config.HEDEF
    olcum = HK.ozet_cumlesi()
    satir = [
        "**Bu hedef ilk kez koşacak. Şunlar bir kez yapılacak:**",
        "- ChEMBL'den bu hedefe karşı **ölçülmüş moleküller** indirilecek "
        "(hedefin veri miktarına göre birkaç dakika).",
        "- Aktivite tahmin modeli **bu hedefin kendi verisiyle** eğitilecek.",
        "- PDB'den yapı indirilip **ko-kristal ligand, zincir ve kilit "
        "rezidüler** otomatik belirlenecek; referans ilaç doğrulanacak.",
        "",
        "Bunlar bir kez olur: sonuçlar paylaşılan önbelleğe yazılır, aynı "
        "hedefi ikinci kez koşturan beklemez.",
    ]
    if olcum:
        satir += ["", f"**Bu makinede ölçülen hız:** {olcum}."]
    else:
        satir += ["", "**Süre tahmini yok:** bu makinede henüz hiç "
                      "yerleştirme ölçülmedi. İlk koşu bittiğinde süre "
                      "kendiliğinden ölçülecek ve bundan sonra burada "
                      "gerçek sayı yazacak."]
    satir += [
        "",
        f"**Ön eleme kapısı:** {config.kapi_adi()}"
        + ("" if h.cns else
           " — bu hedefi *beyin dışı* işaretledin, kan-beyin bariyeri "
           "elemesi UYGULANMAYACAK."),
        f"**Bu kapı neden:** {config.kapi_gerekcesi()}",
    ]
    return "\n".join(satir)


@alanli(olustur=True)
def ozel_hedef_ekle(ad, chembl_id, pdb_id, gen, rol_secimi, tam_ad,
                    kontrol_adi, kontrol_smiles, kontrol_chembl,
                    gbm_rolu, gbm_kaynak):
    """Formdaki alanlardan hedef kur, dogrula, bu ALAN icin aktif yap."""
    alan = aktif_alan()
    d = YON().durum()
    if d["calisiyor"] or d["kuyrukta"]:
        return ("⚠️ Koşu sürerken hedef eklenemez. Önce DURDUR'a bas ya da "
                "bitmesini bekle.", hedef_karti(), gr.update(),
                alan_karti(alan))
    if alan is None:
        return ("⚠️ Çalışma alanı bulunamadı; sayfayı yenile.",
                hedef_karti(), gr.update(), alan_karti(alan))
    try:
        h = HED.formdan(
            ad=ad, chembl_id=chembl_id, pdb_id=pdb_id, gen=gen,
            cns=ROL_SECENEKLERI[str(rol_secimi)]
            if str(rol_secimi) in ROL_SECENEKLERI else _rol_hatasi(),
            tam_ad=tam_ad, kontrol_adi=kontrol_adi,
            kontrol_smiles=kontrol_smiles, kontrol_chembl=kontrol_chembl,
            gbm_rolu=gbm_rolu, gbm_kaynak=gbm_kaynak)
        h = ozel_hedef_kaydet(alan, h)
        config.hedef_sec(h.kaynak_istek())
    except Exception as exc:            # noqa: BLE001  (HedefHatasi dahil)
        # Hatanin KENDI metni gosteriliyor: hedefler.py zaten nedenini ve
        # ornegini Turkce yaziyor. Ustune "bir hata olustu" demek, bilgiyi
        # azaltip korkutmak olurdu.
        return (f"⚠️ **Eklenemedi.** {exc}", hedef_karti(), gr.update(),
                alan_karti(alan))
    alan.hedef_ayarla(h.kaynak_istek())
    config.ensure_dirs()
    return (f"✅ **{h.ad}** eklendi ve bu çalışma alanı için etkin "
            f"({h.chembl_id} / PDB {h.pdb_id}, klasör adı `{h.anahtar}`). "
            f"Tanım kendi alanına `{OZEL_HEDEF_DOSYASI}` olarak kaydedildi.\n\n"
            + ilk_kosu_notu(h),
            hedef_karti(h),
            gr.update(choices=hedef_secenekleri(), value=hedef_etiketi(h)),
            alan_karti(alan))


@alanli(olustur=True)
def ozel_hedef_json_yukle(dosya):
    """Hazir bir hedef tanim dosyasini yukle (komut satiri yolunun esi)."""
    alan = aktif_alan()
    d = YON().durum()
    if d["calisiyor"] or d["kuyrukta"]:
        return ("⚠️ Koşu sürerken hedef eklenemez.", hedef_karti(),
                gr.update(), alan_karti(alan))
    if not dosya:
        return ("⚠️ Dosya seçilmedi.", hedef_karti(), gr.update(),
                alan_karti(alan))
    if alan is None:
        return ("⚠️ Çalışma alanı bulunamadı; sayfayı yenile.",
                hedef_karti(), gr.update(), alan_karti(alan))
    try:
        yol = Path(getattr(dosya, "name", dosya))
        h = HED.json_oku(yol)
        h = ozel_hedef_kaydet(alan, h)
        config.hedef_sec(h.kaynak_istek())
    except Exception as exc:            # noqa: BLE001
        return (f"⚠️ **Dosya kabul edilmedi.** {exc}", hedef_karti(),
                gr.update(), alan_karti(alan))
    alan.hedef_ayarla(h.kaynak_istek())
    config.ensure_dirs()
    return (f"✅ **{h.ad}** dosyadan yüklendi ve bu çalışma alanı için "
            f"etkin ({h.chembl_id} / PDB {h.pdb_id}).\n\n" + ilk_kosu_notu(h),
            hedef_karti(h),
            gr.update(choices=hedef_secenekleri(), value=hedef_etiketi(h)),
            alan_karti(alan))


@alanli(olustur=True)
def hedef_uygula(etiket: str):
    """Secilen hedefi bu CALISMA ALANI icin aktif yap.

    Kosu sirasinda ya da istek kuyrukta beklerken DEGISTIRILEMEZ: alt surec
    eski hedefe yazarken sekmelerin yeni hedefin (bos) klasorunu okumasina
    yol acardi; ekranda her sey "dosya yok" gorunurdu ve kullanici kosunun
    coktugunu sanardi.

    DEGISIKLIK: hedef artik ALANIN KUNYESINE yaziliyor. Eskiden
    config.hedef_sec() ile modul duzeyinde degistiriliyordu, yani bir
    arastirmacinin hedefi degistirmesi SITEYE GIREN HERKESIN hedefini
    degistiriyordu -- ve bu hicbir yerde gorunmuyordu.
    """
    alan = aktif_alan()
    anahtar = _etiketten_anahtar(etiket)
    d = YON().durum()
    if d["calisiyor"] or d["kuyrukta"]:
        return ("⚠️ Kosu surerken ya da istegin kuyrukta beklerken hedef "
                "degistirilemez. Once DURDUR'a bas ya da bitmesini bekle.",
                hedef_karti(), hedef_etiketi(), alan_karti(alan))
    if not anahtar:
        return ("⚠️ Hedef secilmedi.", hedef_karti(), hedef_etiketi(),
                alan_karti(alan))
    if anahtar == config.HEDEF.anahtar:
        return (f"Hedef degismedi: **{config.HEDEF.ad}**", hedef_karti(),
                hedef_etiketi(), alan_karti(alan))
    try:
        h = config.hedef_sec(anahtar)
    except Exception as exc:            # noqa: BLE001  (HedefHatasi dahil)
        return (f"⚠️ Hedef ayarlanamadi: {exc}", hedef_karti(),
                hedef_etiketi(), alan_karti(alan))
    if alan is not None:
        alan.hedef_ayarla(h.kaynak_istek())
    config.ensure_dirs()
    return (f"✅ Hedef **{h.ad}** ({h.chembl_id} / PDB {h.pdb_id}) — "
            f"yalnizca SENIN calisma alanin icin. Asamalari bu hedef icin "
            f"kosacak; sekmeler bu hedefin klasorunu okuyacak.",
            hedef_karti(h), hedef_etiketi(h), alan_karti(alan))


# DÜZELTME: bu üç listede AŞAMA 7 (statik yayın) YOKTU. Aşama run_all.py'ye,
# ASAMA_ADLARI'na ve sonuc sekmesine eklenmis ama butonlara eklenmemisti;
# yani arayuzden "TUM TARAMAYI BASLAT" diyen biri site/ klasorunu HIC
# uretmiyordu — projenin asil teslimi o. Liste artik tek kaynaktan
# (IY.ASAMA_ADLARI) turetiliyor, bir sonraki asama eklenince yine kirilmasin.
TUM_ASAMALAR = sorted(IY.ASAMA_ADLARI)
SON_ASAMA = TUM_ASAMALAR[-1]


# Butonlarin HEPSI @alanli: ilk girdi daima alan durumu. Sarmalayici
# olmayan bir buton, en son hangi kullanici istek yaptiysa ONUN klasorune
# yazardi -- sessizce.
# Bilimsel ayarlarin SIRASI: her butonun girdi listesinde kip'ten SONRA bu
# alti bilesen gelir. Dort butondan biri unutulursa o butona basan kullanici
# ayarlarinin yok sayildigini EKRANDAN ANLAYAMAZ (kusur 10'da tam bu olmustu);
# tests/test_giris.py dordunu de denetliyor.
BILIMSEL_SIRA = ("bbb_esik", "sadece_kural", "yeniden_egit",
                 "top_n", "konformersiz", "vina_sure")


def _bilimsel(degerler) -> dict:
    return dict(zip(BILIMSEL_SIRA, degerler))


@alanli(olustur=True)
def tus_tam(kip="hizli", *bilim):
    return _baslat(TUM_ASAMALAR, smoke=False, kip=kip,
                   bilimsel=_bilimsel(bilim))


@alanli(olustur=True)
def tus_duman(kip="hizli", *bilim):
    return _baslat(TUM_ASAMALAR, smoke=True, kip=kip,
                   bilimsel=_bilimsel(bilim))


@alanli(olustur=True)
def tus_devam(kip="hizli", *bilim):
    bas = IY.IsYoneticisi.devam_asamasi()
    return _baslat([a for a in TUM_ASAMALAR if a >= bas], smoke=False,
                   kip=kip, bilimsel=_bilimsel(bilim))


@alanli(olustur=True)
def tus_secili(secimler, kip="hizli", *bilim):
    nolar = sorted(int(str(s).split(" ")[0]) for s in (secimler or []))
    return _baslat(nolar, smoke=False, kip=kip, bilimsel=_bilimsel(bilim))


@alanli
def tus_durdur():
    oldu, mesaj = YON().durdur()
    return ("⏹ " if oldu else "⚠️ ") + mesaj


@alanli(olustur=True)
def tus_ornek(secim):
    return SON.ornek_kutuphane_kullan(secim or "")


@alanli(olustur=True)
def tus_yukle(dosya):
    yol = getattr(dosya, "name", dosya)
    return SON.kutuphane_kaydet(yol or "")


@alanli
def tus_paket():
    yol, mesaj = SON.paket_yap()
    if yol is None:
        return gr.update(value=None, visible=False), "⚠️ " + mesaj
    return gr.update(value=yol, visible=True), "✅ " + mesaj


@alanli
def tus_devam_paketi():
    """Devam paketi: sonuclar + ara dosyalar (A38 madde 9b)."""
    yol, mesaj = SON.devam_paketi_yap()
    if yol is None:
        return gr.update(value=None, visible=False), "⚠️ " + mesaj
    return gr.update(value=yol, visible=True), "✅ " + mesaj


@alanli
def oto_indir_notu() -> str:
    """Kendiliginden indirmenin SINIRLARINI onceden soyler.

    Bu kutu olmadan ozellik yanlis anlasilirdi: kullanici isaretleyip
    sekmeyi kapatir ve dosyalarin gelmeye devam ettigini sanardi.
    """
    return ("<span class='gbm-alt'>Isaretlersen, tablolarda <b>degisiklik "
            "oldukca</b> kucuk bir zip kendiliginden iner (olculen boyut: "
            "ayni veride devam paketi 4,7 MB iken bu paket <b>89 KB</b>). "
            "Bilmen gerekenler: <b>sekme acik kalmali</b> — kapanirsa "
            "indirme de durur; tarayicin <b>'bu site birden fazla dosya "
            "indirmek istiyor'</b> diye izin sorabilir, izin vermezsen "
            "hicbir sey inmez; ayni icerik iki kez inmez. Bu paket "
            "<b>devam etmek icin degil</b>, sonuclari saklamak icin — "
            "kaldigin yerden devam etmek istersen yukaridaki devam "
            "paketini indir.</span>")


# Gradio'nun kendi indirme baglantisina TIKLAYAN javascript. Adresi elle
# kurmuyoruz: tarayicida olculdu, Gradio 6 dosyalari
# /gradio_api/file=<yol> adresinden veriyor, ama bu adres bicimi Gradio
# surumuyle degisebilir. Bilesenin KENDI baglantisina tiklamak hangi
# surum olursa olsun calisir.
#
# GIRDISI alan_durum: bu arayuzde HER olayin ilk girdisi alan_durum olmak
# zorunda (test_alanlar.py bunu olcuyor ve bu kurali yakaladi; ayni dosyadaki
# oteki javascript adimlari da boyle bagli). Bu adim anahtari KULLANMIYOR --
# tarayicida kosuyor ve bilesene zaten elem_id ile ulasiyor -- ama kurali
# gevsetmek icin istisna acmaktansa kurala uymak dogru: istisna listesi
# buyudukce kural ise yaramaz hale gelir.
#
# AYNI dosyayi iki kez indirmeme isi de burada: sunucu tarafi "yeni bir
# sey yok" dedinde bilesen ESKI degerinde kaliyor, yani baglanti yerinde
# duruyor. Son tiklanan adresi hatirlamazsak her dakika ayni dosya
# yeniden inerdi.
JS_OTO_INDIR = (
    "(_alan) => { try { const k = document.querySelector('#oto_indir_dosya'); "
    "if (!k) return; const a = k.querySelector('a[href]'); if (!a) return; "
    "const h = a.getAttribute('href'); "
    "if (window.__onkoSonIndirme === h) return; "
    "window.__onkoSonIndirme = h; a.click(); } catch (e) {} }")


@alanli
def tus_oto_indir(acik):
    """Dakikada bir: gerekiyorsa kucuk ara paketi uretir.

    Hicbir sey yapilmayacaksa gr.skip() donuyor: her dakika bos bir
    guncelleme gondermek, kullanicinin ekranini bos yere titretirdi.
    """
    if not acik:
        return gr.skip(), gr.skip()
    try:
        # "Kosu suruyor mu" diye BAKMIYORUZ ve bu bilincli: kosu bittikten
        # sonraki son tablo, kullanicinin en cok istedigi dosyadir; onu
        # atlamak ozelligi anlamsiz kilardi. Gereksiz indirmeyi engelleyen
        # sey kosu degil, ICERIK: tablolar degismediyse hicbir sey inmez,
        # yani biten bir kosuda tam bir kez iner ve sonra susar.
        gerek, _neden = SON.oto_indir_zamani_mi()
        if not gerek:
            return gr.skip(), gr.skip()
        yol, mesaj = SON.oto_indir_yap()
    except Exception as e:  # noqa: BLE001 — indirme kosuyu dusurmemeli
        return gr.skip(), f"⚠️ Kendiliginden indirme yapilamadi: {e}"
    if yol is None:
        return gr.skip(), "⚠️ " + mesaj
    saat = time.strftime("%H:%M")
    return (gr.update(value=yol, visible=True),
            f"⬇️ {saat} — ara sonuc kendiliginden indirildi. {mesaj}")


@alanli
def devam_kodu_durum():
    """Sunucunun hali + bu alandan daha once yuklenmis paket (A41/1).

    demo.load zincirine GIRIYOR. Modul import'unda uretilseydi -- 21 numarali
    kusurun aynisi -- hicbir kullanici yokken SUNUCUNUN kokune bakardi ve
    kullanici baskasinin devam kodunu gorurdu.
    """
    metin = SON.sunucu_durum_metni()
    onceki = SON.devam_kodu_bilgisi()
    return metin + (("\n\n" + onceki) if onceki else "")


@alanli
def tus_devam_kodu_al():
    """Paketi sunucuya birak, devam kodunu al."""
    return SON.devam_kodu_al("devam")


@alanli
def tus_devam_kodu_getir(kod):
    """Devam koduyla paketi indir ve bu alana ac."""
    return SON.devam_kodu_ile_getir(kod or "")


@alanli
def tus_devam_kodu_sil():
    return SON.devam_kodu_sil()


@alanli
def tus_devam_yukle(gecici):
    """Yuklenen devam paketini bu alana acar ve ne bulundugunu yazar."""
    return SON.devam_paketi_ac(gecici.name if hasattr(gecici, "name")
                               else gecici)


@alanli
def yayin_goster():
    """Bu alanin AŞAMA 7 sayfasini arayuzun icinde goster (A18 fark 9)."""
    cerceve, mesaj = SON.yayin_sayfasi()
    return cerceve, mesaj


@alanli
def yayin_dosya_ver():
    yol, mesaj = SON.yayin_indir()
    if yol is None:
        return gr.update(value=None, visible=False), "⚠️ " + mesaj
    return gr.update(value=yol, visible=True), "✅ " + mesaj


@alanli
def sonuc_yenile(tablo_adi):
    df, bilgi = SON.tablo_getir(tablo_adi)
    bos = [["(dosya henuz yok)"]]
    return (SON.protokol_karti(), SON.secim_karti(), SON.kurulum_karti(),
            SON.genel_durum(),
            SON.asama_durumu_df(), bilgi,
            df if df is not None else bos)


@alanli
def capraz_yenile():
    """Alan degisince capraz sekmesinin secenekleri de degisir."""
    secenek = SON.capraz_hedef_secenekleri()
    # Ilk ikisi hazir secili gelsin: kullanici "ne secmeliyim" diye
    # durmasin. Tek hedef varsa secim yapilmaz, metin zaten aciklar.
    deger = secenek[:2] if len(secenek) >= 2 else []
    return (gr.update(choices=secenek, value=deger),
            SON.capraz_durum_metni())


@alanli
def capraz_hesapla(hedefler, top, en_az):
    df, bilgi = SON.capraz_kesisim(hedefler, int(top), int(en_az))
    return bilgi, (df if df is not None else [["(ortak aday yok)"]])


@alanli
def yan_hedef_goster(esik):
    df, bilgi = SON.yan_hedef_raporu(esik=float(esik))
    return bilgi, (df if df is not None else [["(isaretli aday yok)"]])


@alanli
def poz_yenile():
    adlar = SON.poz_adlari()
    secim = adlar[0] if adlar else None
    return gr.update(choices=adlar, value=secim), SON.goruntuleyici_html(secim)


# sonuclar.py fonksiyonlari dogrudan handler olarak baglanamaz: alan
# baglamina girmeleri gerekiyor. Asagidakiler yalnizca o sarmalayicilar.
@alanli
def poz_goster(ligand_id):
    return SON.goruntuleyici_html(ligand_id)


@alanli
def rapor_metni():
    return SON.top10_metni()


@alanli
def galeri_yenile():
    return gr.update(value=SON.figurler())


@alanli
def model_yenile():
    return SON.model_karti()


# ---------------------------------------------------------------------------
# Aciklama metni (arayuz kendi kendini anlatsin)
# ---------------------------------------------------------------------------
# A33: ana ekranda komut satiri YOK. Kendi hedefini eklemek isteyen kisiye
# ne yapmasi gerektigi burada, katlanmis bir bolumde anlatiliyor. Bunun
# arayuzden yapilabilmesi ayri bir acik is: A27.
HEDEF_DAHA_FAZLA = f"""
**Hedef ne demek?** Hucrede is goren bir proteindir. Tumor hucresinin
bolunmesini, damar yapmasini ya da yayilmasini bu proteinlerden biri
yurutuyorsa, o proteine baglanip isini durduran bir molekul ilac adayi
olabilir. Bu arac tam olarak bunu arar: secilen proteine baglanabilecek
molekulleri.

**Listede ne var?** Gomulu katalogda {len(HED.KATALOG)} hedef var. Her birinin
yaninda, o hedefin **glioblastomadaki rolu** kaynagiyla birlikte yaziyor —
hangisi ana hedef, hangisi yalnizca yontem ornegi, acikca belirtilmis
durumda. Hedefi sectiginde bu bilgiler hemen yukarida beliriyor.

**Kapi hedefe gore degisir.** Hedef beyinle ilgiliyse molekulun kan-beyin
bariyerini gecebilmesi aranir. Beyin disi bir hedefse bu aranmaz — beyne
gecmeyen bir molekul o hedef icin kusurlu degildir. Hangi kapinin
calisacagini asagidaki **3. adim** kutusu yaziyor.

**Katalogda olmayan bir protein.** Artik buradan ekleyebilirsin:
asagidaki **"Listede olmayan bir protein ekle"** kutusunu ac. Iki kimlik
yetiyor (ChEMBL hedef kimligi + PDB kimligi) ve hedefin **rolunu** sen
seciyorsun. Elinde hazir bir tanim dosyasi varsa onu da yukleyebilirsin.
Komut satirina gerek YOK.

**Her hedefin sonucu ayridir.** Iki hedefin sonuclari birbirine karismaz;
istersen sonradan **Capraz hedef** sekmesinde ikisini karsilastirabilirsin.
"""



# A27: form kutusunun ustunde duran aciklama. Kullanici iki kimlik girecek;
# bu kimliklerin NE OLDUGUNU ve NEREDEN bulunacagini bilmiyorsa form bir ise
# yaramaz. "ChEMBL hedef kimligi" bir arastirmaci icin bile tek basina
# yeterince acik degil: hangi sayfada, nasil gorunur, yazmak gerekiyor.
OZEL_HEDEF_ANLAT = """
Katalogda olmayan bir proteini buradan ekleyebilirsin. **Iki kimlik**
gerekiyor:

**1. ChEMBL hedef kimligi** — bu proteine karsi ÖLÇÜLMÜŞ moleküllerin
nerede olduğunu söyler; aktivite tahmin modeli bu veriyle eğitilecek.
<a href="https://www.ebi.ac.uk/chembl/" target="_blank">ChEMBL</a>
sitesinde proteini aratıp "Targets" sonucuna girersen adres çubuğunda
`CHEMBL203` gibi bir kimlik görürsün.

**2. PDB kimliği** — yerleştirmenin yapılacağı **3B yapı**.
<a href="https://www.rcsb.org/" target="_blank">RCSB PDB</a> sitesinde
proteini aratıp bir yapı seçersen `1M17` gibi dört karakterlik bir kimlik
görürsün. Mümkünse **içinde bir ligand bulunan** (ko-kristal) yapı seç:
bağlanma cebi ve kıyas eşiği o liganddan türetilebiliyor.

Geri kalan her şey isteğe bağlı: ko-kristal ligand, zincir ve kilit
rezidüler **otomatik** belirlenir.

*Yanlış bir kimlik yazarsan program durur ve nedenini söyler — koşu
başlamadan önce.*
"""

NASIL = f"""
## Bu arac ne yapiyor?

Sectigin **hedef proteine** baglanabilecek **denizel dogal urunleri**
bilgisayarda tarar ve deneysel olarak test edilmeye deger ilk 10 adayi
siralar. Hicbir aktivite iddiasi icermez: cikti bir **on eleme** listesidir.

Hedef, **Calistir** sekmesinin 1. adimindan secilir. Gomulu katalogda
{len(HED.KATALOG)} hedef var (EGFR, VEGFR2, BRAF, ABL1, AChE, MAO-B, CDK2,
PARP1, karbonik anhidraz II). Her hedefin ciktilari KENDI klasorune yazilir,
yani iki hedefin sonuclari birbirine karismaz.

Huni, her adimda molekul sayisini dusurur ve her adim bir sonrakine girdi
verir. Soldaki numara **programin kendi asama numarasi**dir: gunlukte ve
hata mesajlarinda bu numarayi gorursun, ana ekranda ise sade adi.

| # | Sade adi | Ne yapar | Arac |
|---|---|---|---|
| **0** | Hazirlik | Ortami kurar, programlari indirir, ekran kartini dogrular | pip / apt |
| **1** | Molekuller hazirlaniyor | Hedefe karsi olculmus ChEMBL kayitlarini temizler; CMNPD denizel kutuphanesini standartlastirir | ChEMBL API, RDKit |
| **2** | Beyne gecebilir mi? / Ilac benzerligi | Eleme kapisi: CNS hedefinde kan-beyin bariyeri (kural + ML), degilse ilac-benzerligi (Lipinski/Veber) | RDKit, scikit-learn |
| **3** | Hedefe uyanlar tahmin ediliyor | Grafik sinir agi (D-MPNN) ile aktivite tahmini; en iyi dilim yerlestirmeye gider | Chemprop |
| **4** | Hedefe yerlestirme | Her adayi hedefin ko-kristal ligandiyla tanimlanan cebe yerlestirir | AutoDock Vina |
| **5** | Yerlesimler yeniden puanlaniyor | Pozlari 3B evrisimli ag ile yeniden skorlar, etkilesimleri cikarir | GNINA, PLIP |
| **6** | Siralama | Butun skorlari Z-normalize edip konsensus siralamasi uretir | pandas/numpy |
| **7** | Sonuc sayfasi yaziliyor | Sonucu STATIK bir web sayfasi olarak yazar | — |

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
* **Kisa prova (eski adiyla duman testi):** gercek kosunun kucultulmus provasi — 300
  molekul, 5 epoch, exhaustiveness 4. Amaci sonuc uretmek **degil**, borularin
  bagli oldugunu dogrulamak: dosyalar yaziliyor mu, binary'ler calisiyor mu,
  asamalar birbirine veri aktariyor mu. Veri uydurmaz,
  yalnizca kuculttur; ciktilari bilimsel olarak kullanilmaz.
  **Sure:** her sey kuruluysa 10-20 dakika; ILK kurulumda bundan cok daha
  uzun, cunku once paketler iniyor (18 Aralik 2026'da olculdu: ekran kartsiz
  bir makinede indirme 4,5 GB'a ulasti ve hala bitmemisti). Kosu basladiginda
  asama 0 ne inecegini indirmeden ONCE yaziyor.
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
* Son adim sonucu tek bir web sayfasi olarak yazar: tek dosya, sunucu
  gerektirmez, arama ve sutun siralamasi tarayicida calisir. Ziyaretci
  hicbir hesaplama tetiklemedigi icin yayinlama maliyeti sifirdir. Rapor,
  kosumun GERCEKTEN ne yaptigini yazar (yeniden puanlama atlandiysa
  sebebiyle birlikte).
"""


# ---------------------------------------------------------------------------
# Arayuz
# ---------------------------------------------------------------------------
def arayuz_kur() -> "gr.Blocks":
    asama_secenekleri = [f"{n} — {ad}" for n, ad in IY.ASAMA_ADLARI.items()]

    with gr.Blocks(title="OnkoSilico",
                   css=CSS, theme=gr.themes.Soft()) as demo:
        # sanitize_html=False: basliklarda ve notlarda kendi CSS siniflarimizi
        # kullaniyoruz. Bu metinlerin degisken kisimlari kaynagında
        # html.escape'ten geciyor (bkz. durum_metni / ilerleme_html).
        gr.Markdown(
            "<div class='gbm-baslik'>OnkoSilico</div>"
            "<div class='gbm-alt'>Denizel dogal urunler arasinda, beyin "
            "tumoru hedeflerine baglanabilecek molekulleri bilgisayarda "
            "arar.</div>"
            "<div class='gbm-alt'>Asagidaki adimlari sirayla izle: hedefini "
            "sec, molekullerini ver, ne olacagini oku, baslat. Sonucta "
            "deneyde denenmeye deger ilk 10 aday siralanir. "
            "<b>Bu bir on elemedir; hicbir molekulun gercekten etkili "
            "oldugu iddia edilmez.</b></div>",
            sanitize_html=False)

        # GPU uyarisi SAYFANIN EN USTUNDE. Kurulum ciktisindaki kutuyu
        # kaciran kullanici (Arat dahil) burada gormeli: kosu baslamadan
        # once bakilan tek yer bu sayfa.
        gr.Markdown(SON.gpu_karti(), sanitize_html=False)

        # Tek kisilik kip aciksa bunu SOYLE. Davranisi sessizce degistirmek
        # (baglantiyi acan herkesin ayni alani gormesi) en kotusu olurdu.
        _tek = tek_alan_notu()
        if _tek:
            gr.Markdown(_tek, sanitize_html=False)

        # Alan anahtari TARAYICIDA saklanir (localStorage). Sunucu tarafinda
        # bir oturum tablosu tutmuyoruz: sunucu yeniden baslasa da kullanici
        # ayni alanina doner, cunku anahtar onun tarayicisinda.
        # secret: SABIT olmali -- yoksa gradio her sunucu baslangicinda
        # rastgele bir anahtar uretir, eski deger cozulemez ve kullanici
        # sayfayi actiginda kendini BOS bir alanda bulur (bkz.
        # alanlar.tarayici_siri docstring'i).
        alan_durum = gr.BrowserState("", storage_key="gbm_alan_anahtari",
                                     secret=AL.tarayici_siri())

        with gr.Tabs():
            # ---------------------------------------------------------- KOS
            with gr.Tab("Calistir"):
                # ===========================================================
                # A33: TEK ANA SAYFA, ADIM ADIM.
                #
                # ESKIDEN bu sekme bir operator panosuydu: hedef secici,
                # dort baslatma dugmesi, yerlestirme kipi, bilimsel ayarlar,
                # kutuphane yukleme, tek tek asama secimi ve canli gunluk
                # hepsi AYNI duzlemde, yan yana duruyordu. Dis kullanici
                # nereden baslayacagini bilemiyordu.
                #
                # Artik ekran bes numarali adim: sec → ver → oku → baslat →
                # izle. Operatore ait olan her sey SILINMEDI, en altta
                # "Gelismis" basligi altinda kapali duruyor.
                # ===========================================================

                # --- ADIM 1: hedef -----------------------------------------
                gr.Markdown("## 1. Hangi hedefe bakalim?")
                gr.Markdown(
                    "<span class='gbm-alt'>Hedef, tumor hucresinde rol "
                    "oynayan bir <b>protein</b>dir. Molekuller bu proteine "
                    "baglanip onu durdurabiliyor mu diye bakacagiz. Bir hedef "
                    "sec ve <b>Hedefi uygula</b>'ya bas.</span>",
                    sanitize_html=False)
                with gr.Accordion("🎯  Hedef protein", open=True):
                    with gr.Row():
                        hedef_sec_bilesen = gr.Dropdown(
                            choices=hedef_secenekleri(),
                            value=hedef_etiketi(),
                            label="Hedef",
                            info="Koşudan ONCE sec. Kosu basladiktan sonra "
                                 "degistirilemez.",
                            scale=3)
                        hedef_tus = gr.Button("Hedefi uygula", scale=1)
                    hedef_kart = gr.Markdown(hedef_karti(),
                                             sanitize_html=False)
                    hedef_mesaj = gr.Markdown("")
                    with gr.Accordion("Daha fazla bilgi — hedef ne demek, "
                                      "kendi hedefimi ekleyebilir miyim?",
                                      open=False):
                        gr.Markdown(HEDEF_DAHA_FAZLA)
                    # --- A27: kendi hedefini buradan ekle ------------------
                    with gr.Accordion("➕  Listede olmayan bir protein ekle",
                                      open=False):
                        gr.Markdown(OZEL_HEDEF_ANLAT)
                        with gr.Row():
                            oh_ad = gr.Textbox(
                                label="Kısa ad *", max_lines=1,
                                placeholder="EGFR",
                                info="Ekranda ve raporlarda görünür. Klasör "
                                     "adı da bundan türetilir.")
                            oh_gen = gr.Textbox(
                                label="Gen simgesi", max_lines=1,
                                placeholder="EGFR",
                                info="İsteğe bağlı; doğrulamada kullanılır.")
                        with gr.Row():
                            oh_chembl = gr.Textbox(
                                label="ChEMBL hedef kimliği *", max_lines=1,
                                placeholder="CHEMBL203",
                                info="Eğitim verisi buradan inecek.")
                            oh_pdb = gr.Textbox(
                                label="PDB kimliği *", max_lines=1,
                                placeholder="1M17",
                                info="Yerleştirmenin yapılacağı 3B yapı.")
                        oh_rol = gr.Radio(
                            choices=list(ROL_SECENEKLERI),
                            label="Bu hedefin rolü *",
                            info="Ön eleme kapısını BU seçim belirliyor.")
                        oh_tam_ad = gr.Textbox(
                            label="Tam ad", max_lines=1,
                            placeholder="insan EGFR kinaz alanı",
                            info="İsteğe bağlı; raporlarda görünür.")
                        with gr.Accordion("Referans ilaç (isteğe bağlı) — "
                                          "kıyas eşiği koymak istersen",
                                          open=False):
                            gr.Markdown(
                                "<span class='gbm-alt'>Bilinen bir ilacı "
                                "kıyas eşiği yapabilirsin: adaylar onunla "
                                "karşılaştırılır. <b>Yapısını (SMILES) "
                                "vermeden yalnızca kimliğini yazmak "
                                "yetmez</b> — kimlik tek başına bir kıyas "
                                "eşiği üretmez. Boş bırakırsan eşik "
                                "ko-kristal liganddan türetilir.</span>",
                                sanitize_html=False)
                            oh_k_ad = gr.Textbox(label="Referans ilacın adı",
                                                 max_lines=1,
                                                 placeholder="erlotinib")
                            oh_k_smiles = gr.Textbox(
                                label="Referans ilacın SMILES'i", max_lines=2)
                            oh_k_chembl = gr.Textbox(
                                label="Referans ilacın ChEMBL kimliği",
                                max_lines=1, placeholder="CHEMBL553")
                        with gr.Accordion("Glioblastomadaki rolü (isteğe "
                                          "bağlı) — kaynağıyla", open=False):
                            gr.Markdown(
                                "<span class='gbm-alt'>Bu hedefin beyin "
                                "tümöründe ne işe yaradığını yazarsan "
                                "<b>kaynağını da yazmalısın</b>. Kaynağı "
                                "gösterilmeyen bir cümle raporda literatür "
                                "gibi görünür. İkisini de boş bırakabilirsin: "
                                "o zaman \"gerekçe girilmedi\" diye "
                                "yazılır.</span>", sanitize_html=False)
                            oh_rol_metin = gr.Textbox(
                                label="Rol (tek cümle)", max_lines=3)
                            oh_rol_kaynak = gr.Textbox(
                                label="Kaynak", max_lines=2,
                                placeholder="Le Rhun ve ark. 2019, "
                                            "Cancer Treat Rev 80:101896")
                        oh_tus = gr.Button("Doğrula ve ekle",
                                           variant="primary")
                        gr.Markdown(
                            "<span class='gbm-alt'>Elinde hazır bir tanım "
                            "dosyası varsa (komut satırındaki "
                            "<code>--hedef hedefim.json</code> ile aynı "
                            "dosya) doğrudan yükleyebilirsin.</span>",
                            sanitize_html=False)
                        oh_dosya = gr.File(label="Hedef tanım dosyası (.json)",
                                           file_types=[".json"])
                        oh_yukle_tus = gr.Button("Dosyadan yükle")
                        oh_mesaj = gr.Markdown("")

                    # --- A49: yan etki hedefleri --------------------------
                    with gr.Accordion("⚠️  Yan etki hedefleri — adaylar "
                                      "başka neye bağlanıyor?", open=False):
                        gr.Markdown(
                            "<span class='gbm-alt'>Bir aday, istenen "
                            "proteine bağlanırken <b>istenmeyen</b> bir "
                            "proteine de bağlanabiliyorsa bu bir yan etki "
                            "işaretidir. Burada hangi proteinlerde "
                            "bakılacağını sen seçiyorsun. Seçim "
                            "<b>yalnızca senin çalışma alanına</b> yazılır."
                            "</span>", sanitize_html=False)
                        yan_sec = gr.CheckboxGroup(
                            choices=yan_hedef_secenekleri(),
                            value=yan_hedef_secili_etiketler(),
                            label="Yan etki olarak bakılacak hedefler",
                            info="Koşudan ONCE sec. Hicbirini secmezsen "
                                 "yan etki taramasi KAPANIR.")
                        yan_hedef_kart = gr.Markdown(yan_hedef_karti(),
                                                     sanitize_html=False)
                        with gr.Row():
                            yan_uygula_tus = gr.Button("Seçimi kaydet",
                                                       variant="primary")
                            yan_varsayilan_tus = gr.Button(
                                "Projenin varsayılanına dön")
                            yan_yenile_tus = gr.Button("Listeyi tazele")
                        yan_hedef_mesaj = gr.Markdown("")

                # --- ADIM 2: molekuller -------------------------------
                gr.Markdown("## 2. Hangi molekullere bakalim?")
                gr.Markdown(
                    "<span class='gbm-alt'>Arac, deniz canlilarindan elde "
                    "edilmis dogal molekullerden olusan bir kutuphaneyi tarar. "
                    "Asagidaki satir, su an elinde bir kutuphane olup "
                    "olmadigini soyluyor.</span>",
                    sanitize_html=False)
                kutuphane_md = gr.Markdown(kutuphane_karti(),
                                           sanitize_html=False)
                # HAZIR DENEME KUMELERI (Arat, 20 Aralik 2026): araci ilk
                # kez deneyen kisi, bir seyin calistigini gormek icin once
                # cmnpd.org'dan 11 MB'lik dosya indirmek zorundaydi.
                _ornekler = SON.ornek_secenekler()
                if _ornekler:
                    with gr.Accordion("Hazir deneme kutuphanesi kullan "
                                      "(indirme yok)", open=False):
                        gr.Markdown(
                            "<span class='gbm-alt'>Depoyla birlikte gelen "
                            "kucuk CMNPD alt kumeleri. Kucukten buyuge dogru "
                            "ic icedirler: 10'luk kume 50'ligin icindedir. "
                            "<b>Bunlar bir sonuc degildir</b> — boru hattini "
                            "denemek ve sure olcmek icindir; gercek tarama "
                            "icin tam kutuphaneyi yukle.</span>",
                            sanitize_html=False)
                        with gr.Row():
                            ornek_sec = gr.Dropdown(
                                choices=_ornekler, value=_ornekler[0],
                                label="Kac molekul denensin?")
                            ornek_tus = gr.Button("Bunu kullan",
                                                  variant="primary")
                        ornek_mesaj = gr.Markdown("")

                with gr.Accordion("Kendi molekul dosyani yukle", open=False):
                    gr.Markdown(
                        "Kabul edilen dosya bicimleri: SDF, CSV, TSV, SMI "
                        "(sikistirilmis de olabilir: .gz, .zip). Hazir denizel "
                        "kutuphane icin: **cmnpd.org → Downloads**."
                        + sinir_metni())
                    with gr.Row():
                        dosya = gr.File(label="Dosya sec",
                                        file_types=[".sdf", ".csv", ".tsv",
                                                    ".txt", ".smi", ".gz",
                                                    ".zip"])
                        yukle_tus = gr.Button("Bu dosyayi kullan",
                                              variant="primary")
                    yukle_mesaj = gr.Markdown("")

                # --- ADIM 3: ne olacak --------------------------------
                # A33: "Hicbir surpriz kalmasin." Bu kutu BASMADAN ONCE
                # okunur; icindeki her sey zaten baska yerlerde dogruydu
                # ama dagilmisti ve bir kismi ancak kosu basladiktan
                # sonra canli gunlukte goruluyordu.
                gr.Markdown("## 3. Baslamadan once: ne olacak?")
                ne_olacak_md = gr.Markdown(ne_olacak_metni(),
                                           sanitize_html=False)
                with gr.Accordion("Kosu hangi adimlardan gececek?",
                                  open=False):
                    gr.Markdown(sade_adim_html(), sanitize_html=False)

                # --- ADIM 4: baslat -----------------------------------
                gr.Markdown("## 4. Baslat")
                with gr.Row():
                    tam = gr.Button("▶  TARAMAYI BASLAT",
                                    variant="primary", elem_id="buyuk_tus",
                                    scale=3)
                    durdur = gr.Button("⏹  DURDUR", variant="stop", scale=1)
                gr.Markdown(
                    "<span class='gbm-alt'>Basinca kosu <b>sunucuda</b> "
                    "baslar: sayfayi kapatabilir, sonra geri gelip kaldigi "
                    "yerden izleyebilirsin. DURDUR'a basarsan o ana kadar "
                    "yapilan is korunur, bastan baslanmaz.</span>",
                    sanitize_html=False)
                mesaj = gr.Markdown("")

                # --- ADIM 5: izle -------------------------------------
                gr.Markdown("## 5. Kosuyu izle")
                durum_md = gr.Markdown(durum_metni(), sanitize_html=False)
                ilerleme = gr.HTML("")
                # A38 madde 12-b: kosu uzadikca "simdi indir" hatirlatmasi.
                # Colab oturumu haber vermeden kapanabiliyor; gecici kipte
                # butun dosyalar o anda siliniyor. Hatirlatma ilerlemenin
                # HEMEN ALTINDA, kullanicinin zaten baktigi yerde duruyor.
                hatirlatma = gr.HTML(SON.hatirlatma_karti())
                # Hatirlatmanin hemen yaninda DUGMESI de olmali: "indir"
                # diyip kullaniciyi baska bir sekmede dugme aramaya
                # birakmak, hatirlatmayi ise yaramaz kilardi.
                with gr.Row():
                    kismi_tus = gr.Button(
                        "🧩 Devam paketini simdi indir (kosu durmaz)")
                kismi_dosya = gr.File(label="Indir", visible=False)
                kismi_mesaj = gr.Markdown("")
                # A40 madde 8-b: UC KATMANLI KAYDETMENIN IKINCI KATMANI.
                # Birincisi Drive (acikken en iyisi), ucuncusu proje
                # sunucusu (Arat'in istegiyle ERTELENDI). Bu katman
                # arada: Drive'a baglanmayan kullanicinin elinde, oturum
                # kapandiginda, en azindan son tablolar kalsin.
                # VARSAYILAN KAPALI -- kimsenin Indirilenler klasorunu
                # sormadan doldurmayiz.
                oto_indir = gr.Checkbox(
                    label=(f"Sonuc tablolarini kendiliginden indir "
                           f"(en sik {SON.OTO_INDIR_DK} dakikada bir)"),
                    value=False)
                gr.Markdown(oto_indir_notu(), sanitize_html=False)
                oto_dosya = gr.File(label="Kendiliginden inen dosya",
                                    visible=False, elem_id="oto_indir_dosya")
                oto_mesaj = gr.Markdown("")
                uyari = gr.Markdown("**Uyarilar:** yok.")
                # Gunluk ve dogrulama satirlari ARTIK KAPALI GELIYOR.
                # Silinmediler: hata ararken ikisi de gerekiyor. Ama bir
                # kosuyu izleyen kisinin ilk gordugu sey 22 satirlik ham
                # program ciktisi olmamali.
                with gr.Accordion("Teknik gunluk ve dogrulama satirlari "
                                  "(hata ararken ac)", open=False):
                    with gr.Row():
                        with gr.Column(scale=3):
                            # show_copy_button gradio 6'da kaldirildi.
                            gunluk = gr.Textbox(
                                label="Canli gunluk (programin ham ciktisi)",
                                value="(henuz cikti yok)",
                                lines=22, max_lines=22, autoscroll=True)
                        with gr.Column(scale=2):
                            denetim = gr.Dataframe(
                                headers=["durum", "dogrulama", "deger"],
                                label="Canli dogrulama satirlari "
                                      "(en yenisi ustte)",
                                value=denetim_tablosu(), wrap=True,
                                column_widths=["14%", "56%", "30%"],
                                max_height=420)

                # --- ADIM 6: sonuc ------------------------------------
                gr.Markdown("## 6. Sonucunu ac")
                gr.Markdown(
                    "<span class='gbm-alt'>Kosu bitince sonucun tek bir "
                    "sayfada toplanir: hangi molekuller, hangi sirayla, neye "
                    "gore — ve nelerin yapilamadigi. Yukaridaki "
                    "<b>Sonuc sayfam</b> sekmesinden acilir; ayni sayfayi "
                    "indirip baskasina da gonderebilirsin. Her kullanici "
                    "ayni rapor bicimini gorur.</span>",
                    sanitize_html=False)

                # ===========================================================
                # GELISMIS — kapali gelir.
                #
                # A33: "Ekrandan kalkacaklar: sunucu klasor yollari, ortam
                # degiskenleri, her ekranda python komutu, asama numaralari
                # (ana akista)." Kalkmak SILINMEK degil: hepsi burada,
                # tek bir katlanmis baslik altinda duruyor.
                # ===========================================================
                gr.Markdown("---")
                with gr.Accordion("⚙️  Gelismis — ayarlar, tek tek adimlar, "
                                  "calisma alani (acmak zorunda degilsin)",
                                  open=False):
                    gr.Markdown(
                        "<span class='gbm-alt'>Buradaki hicbir ayari "
                        "degistirmezsen kosu, degistirmeden once nasil "
                        "kosuyorsa oyle kosar. Her degisiklik koşu mesajinda "
                        "ve gunlukte yazilir.</span>",
                        sanitize_html=False)

                    kip_sec = gr.Radio(choices=KIP_SECENEK, value="hizli",
                                       label="Yerlestirme kipi",
                                       info=KIP_BILGI)

                    with gr.Accordion("Kisa prova ve kaldigi yerden devam",
                                      open=False):
                        gr.Markdown(
                            "**Kisa prova:** gercek kosunun kucultulmus "
                            "provasi (300 molekul). Amaci sonuc uretmek "
                            "DEGIL, her seyin birbirine bagli oldugunu "
                            "dogrulamak. Ciktisi "
                            "**bilimsel olarak kullanilmaz**.\n\n"
                            # A29: "10-20 dk" vaadi ILK kurulumda yanlisti.
                            # Olculen: ekran kartsiz bir makinede tusa
                            # basildi, 4,5 GB indi ve hala bitmemisti;
                            # indirilenlerin hicbiri kullanilmayacakti.
                            + kurulum_uyarisi() + "\n\n"
                            "**Kaldigi yerden devam:** yarim kalmis bir "
                            "kosuyu bastan degil, durdugu adimdan surdurur.")
                        with gr.Row():
                            duman = gr.Button("Kisa prova calistir")
                            devam = gr.Button("Kaldigi yerden devam et")

                    # A18 fark 8: bu ayarlar bugune kadar YALNIZCA komut
                    # satirindaydi. Araci kuran kisi bariyer esigini
                    # degistirebiliyor, siteye giren arastirmaci
                    # degistiremiyordu. Varsayilanlar degismedi: hicbirine
                    # dokunmayan kullanicinin kosusu oncekiyle birebir ayni.
                    with gr.Accordion("🔬  Bilimsel ayarlar (varsayilanlar "
                                      "degistirilmedikce onceki gibi kosar)",
                                      open=False):
                        gr.Markdown(
                            "Bu ayarlar **bilimsel** kararlardir ve senindir. "
                            "Sunucu isletme ayarlari (es zamanli kosu sayisi, "
                            "disk temizligi, paylasimli onbellek) burada DEGIL: "
                            "onlar sunucuyu kuran kisiye ait ve herkesi birden "
                            "etkiler. Degistirdigin her ayar koşu mesajinda ve "
                            "gunlukte yazilir.")
                        with gr.Row():
                            b_esik = gr.Slider(
                                0.0, 1.0, value=BILIMSEL_VARSAYILAN["bbb_esik"],
                                step=0.05, label="Kan-beyin bariyeri olasilik esigi",
                                info="Modelin 'bu molekul beyne gecer' olasiligi "
                                     "bu degerin altindaysa molekul kapidan "
                                     "gecmez. Yukseltmek kapiyi SIKILASTIRIR, "
                                     "dusurmek gevsetir. Yalnizca CNS hedeflerinde "
                                     "etkili.")
                            b_topn = gr.Number(
                                value=0, precision=0, minimum=0,
                                label="Yerlestirilecek aday sayisi (0 = otomatik)",
                                info="0 birakirsan arac kendi karar verir: "
                                     f"havuz {config.HEPSINI_YERLESTIR_SINIRI} "
                                     "molekulun altindaysa HEPSI, ustundeyse ust "
                                     "dilim. Sayi verirsen o sayi kazanir.")
                        with gr.Row():
                            b_sure = gr.Number(
                                value=0, precision=0, minimum=0,
                                label="Yerlestirme zaman siniri (saniye, 0 = "
                                      f"varsayilan {config.VINA_TIMEOUT_S})",
                                info="Bir ligand bu sureyi asarsa atlanir ve "
                                     "defterde 'yerlestirme zaman asimi' yazar. "
                                     "Buyuk ve esnek molekuller siniri asar; "
                                     "yukseltmek onlari kurtarir ama kosuyu "
                                     "uzatir.")
                            with gr.Column():
                                b_kural = gr.Checkbox(
                                    value=False,
                                    label="Bariyer kapisi yalnizca kural tabanli "
                                          "olsun (ML modeli kullanilmasin)")
                                b_egit = gr.Checkbox(
                                    value=False,
                                    label="Bariyer modelini bu kosuda yeniden egit")
                                b_konf = gr.Checkbox(
                                    value=False,
                                    label="3B konformeri olmayan molekuller de "
                                          "aday secilebilsin")
                        gr.Markdown(
                            "<span class='gbm-alt'>Son kutu hakkinda: 3B "
                            "konformeri uretilemeyen bir molekul "
                            "<b>yerlestirilemez</b>. Isaretlersen yuksek skorlu "
                            "ama yerlestirilemeyen molekuller de aday "
                            "sayilir ve kota bos kalir — olculen koşumda 20 "
                            "adayin 9'u bu yuzden sonucsuz kalmisti. Kapali "
                            "birakmak onerilir; atlanan molekuller zaten "
                            "adlariyla raporlaniyor.</span>",
                            sanitize_html=False)

                    bilimsel_bilesenler = [b_esik, b_kural, b_egit,
                                           b_topn, b_konf, b_sure]

                    # Tek tek adim secimi: numaralar BURADA kaliyor, cunku
                    # bu bolumu acan kisi zaten gunluge ve defterdeki
                    # numaralara bakiyor. Ana akista numara yok.
                    with gr.Accordion("Tek tek adim sec (ileri duzey)",
                                      open=False):
                        gr.Markdown("Adimlar sirayla kosar ve birbirinin "
                                    "ciktisina baglidir; atlanan bir adimin "
                                    "cikti dosyasi yoksa sonraki adim durur. "
                                    "Numaralar programin kendi asama "
                                    "numaralaridir ve gunlukle ayni.")
                        secim = gr.CheckboxGroup(choices=asama_secenekleri,
                                                 label="Kosulacak adimlar")
                        secili_tus = gr.Button("Secili adimlari kos")

                    # Calisma alani: A33'e gore ana ekrandan kalkti.
                    # Kullanicinin %99'u buna hic dokunmuyor; anahtar zaten
                    # tarayicisinda saklaniyor ve sayfa acildiginda
                    # kendiliginden doluyor.
                    with gr.Accordion("Calisma alanin (ayni sunucuyu birden "
                                      "fazla kisi kullandiginda)", open=False):
                        gr.Markdown(ALAN_NOTU)
                        alan_kart = gr.Markdown("", sanitize_html=False)
                        with gr.Row():
                            alan_kutu = gr.Textbox(
                                label="Alan anahtari",
                                placeholder="(sayfa acilinca dolar)",
                                info="Baska bir alana gecmek icin anahtari "
                                     "yapistir ve 'Alana gec'e bas.", scale=3)
                            alan_gec_tus = gr.Button("Alana gec", scale=1)
                            alan_yeni_tus = gr.Button("Yeni bos alan ac",
                                                      scale=1)
                        alan_mesaj = gr.Markdown("")

                zaman = gr.Timer(2.0)
                canli_cikti = [durum_md, ilerleme, hatirlatma, gunluk,
                               denetim, uyari]
                # HER olayin ILK girdisi alan_durum. Unutulan tek bir olay,
                # en son istek yapan kullanicinin klasorunu okur/yazar.
                zaman.tick(canli_yenile, alan_durum, canli_cikti)
                kismi_tus.click(tus_devam_paketi, alan_durum,
                                [kismi_dosya, kismi_mesaj])

                # Ayri ve YAVAS bir zamanlayici: canli yenileme 2 saniyede
                # bir donuyor, indirme denetimini oraya koymak her iki
                # saniyede bir disk taramasi demekti.
                oto_zaman = gr.Timer(60.0)
                oto_zaman.tick(tus_oto_indir, [alan_durum, oto_indir],
                               [oto_dosya, oto_mesaj]).then(
                    None, alan_durum, None, js=JS_OTO_INDIR)

                _hedef_olay = hedef_tus.click(
                    hedef_uygula,
                    [alan_durum, hedef_sec_bilesen],
                    [hedef_mesaj, hedef_kart, hedef_sec_bilesen, alan_kart])
                # A33 adim 3: hedef degisince "ne olacak?" kutusu da
                # degismek ZORUNDA — kapi hedefe gore degisiyor. Kutu eski
                # hedefin kapisini yazmaya devam ederse, basmadan once
                # okunan metin YANLIS olur.
                _hedef_olay.then(ne_olacak_yenile, alan_durum, ne_olacak_md)
                # A27: kendi hedefini ekleme. Ekledikten sonra "ne olacak?"
                # kutusu da yenileniyor -- yeni hedefin kapisi farkli
                # olabilir ve eski metin yanlis kalirdi.
                _ozel_olay = oh_tus.click(
                    ozel_hedef_ekle,
                    [alan_durum, oh_ad, oh_chembl, oh_pdb, oh_gen, oh_rol,
                     oh_tam_ad, oh_k_ad, oh_k_smiles, oh_k_chembl,
                     oh_rol_metin, oh_rol_kaynak],
                    [oh_mesaj, hedef_kart, hedef_sec_bilesen, alan_kart])
                _ozel_olay.then(ne_olacak_yenile, alan_durum, ne_olacak_md)
                _ozel_yukle = oh_yukle_tus.click(
                    ozel_hedef_json_yukle,
                    [alan_durum, oh_dosya],
                    [oh_mesaj, hedef_kart, hedef_sec_bilesen, alan_kart])
                _ozel_yukle.then(ne_olacak_yenile, alan_durum, ne_olacak_md)
                # A49: yan etki hedefi secimi.
                yan_uygula_tus.click(yan_hedef_uygula, [alan_durum, yan_sec],
                                     [yan_hedef_mesaj, yan_sec])
                yan_varsayilan_tus.click(yan_hedef_varsayilana_don,
                                         alan_durum,
                                         [yan_hedef_mesaj, yan_sec])
                yan_yenile_tus.click(yan_hedef_yenile, alan_durum,
                                     [yan_hedef_kart, yan_sec])
                # DORT basla-butonunun DORDU de bilimsel ayarlari almali;
                # biri unutulursa o butona basan kullanicinin ayarlari
                # sessizce yok sayilir (bkz. kusur 10).
                tam.click(tus_tam,
                          [alan_durum, kip_sec, *bilimsel_bilesenler], mesaj)
                duman.click(tus_duman,
                            [alan_durum, kip_sec, *bilimsel_bilesenler], mesaj)
                devam.click(tus_devam,
                            [alan_durum, kip_sec, *bilimsel_bilesenler], mesaj)
                durdur.click(tus_durdur, alan_durum, mesaj)
                secili_tus.click(
                    tus_secili,
                    [alan_durum, secim, kip_sec, *bilimsel_bilesenler], mesaj)
                # Yukleme bitince ADIM 2'deki "kutuphane hazir mi?" satiri
                # ve ADIM 3'teki kutu tazeleniyor: kullanici dosyayi
                # yukledikten sonra hala "kutuphane yok" yazsaydi, dogru
                # olani yapmis olmasina ragmen yanlis bilgi okurdu.
                if _ornekler:
                    _ornek_olay = ornek_tus.click(
                        tus_ornek, [alan_durum, ornek_sec], ornek_mesaj)
                    _ornek_olay.then(kutuphane_yenile, alan_durum,
                                     kutuphane_md)
                    _ornek_olay.then(ne_olacak_yenile, alan_durum,
                                     ne_olacak_md)

                _yukle_olay = yukle_tus.click(tus_yukle,
                                              [alan_durum, dosya], yukle_mesaj)
                _yukle_olay.then(kutuphane_yenile, alan_durum, kutuphane_md)
                _yukle_olay.then(ne_olacak_yenile, alan_durum, ne_olacak_md)

            # ----------------------------------------------------- SONUCLAR
            with gr.Tab("Sonuclar"):
                yenile_tus = gr.Button("🔄 Yenile", variant="primary")
                protokol = gr.Markdown(SON.protokol_karti(), sanitize_html=False)
                # A18 fark 2 ve 3: boru hatti girdi buyukligune gore iki
                # ayri kipte calisiyor ve kapi kucuk girdide molekul geri
                # aliyor. Ikisi de dogru, ama kullanici goremiyordu.
                secim = gr.Markdown(SON.secim_karti(), sanitize_html=False)
                # A18 fark 4: operator ayarlari (butce, yan hedefler, CNN,
                # onbellek paylasimi, veri omru) kullaniciya gorunmuyordu.
                kurulum = gr.Markdown(SON.kurulum_karti(),
                                      sanitize_html=False)
                genel = gr.Markdown(SON.genel_durum())
                asama_df = gr.Dataframe(
                    value=SON.asama_durumu_df(), label="Asama durumu", wrap=True,
                    column_widths=["7%", "27%", "11%", "13%", "42%"])

                tablo_sec = gr.Dropdown(choices=list(SON.TABLOLAR),
                                        value="Ilk 10 oncu aday",
                                        label="Tablo")
                tablo_bilgi = gr.Markdown("")
                tablo_df = gr.Dataframe(label="Tablo icerigi", wrap=True)

                # A38 madde 9: Colab'da Drive'a baglanmak artik istege
                # bagli; baglanmayan kullanicinin sonuclari oturum kapaninca
                # SILINIYOR. Iki care de burada: indir, ve yeni bir oturumda
                # geri yukleyip kaldigi asamadan devam et.
                gr.Markdown(
                    "### Sonuclarini indir ve kaldigin yerden devam et\n"
                    "Colab'da **sonuclarimi kaydet** kutusunu isaretlemediysen "
                    "bu alandaki her sey oturum kapaninca **silinir**. "
                    "Asagidaki paketi indirirsen hicbir sey kaybolmaz.")
                with gr.Row():
                    paket_tus = gr.Button("📦 Sonuc paketi (tablolar, "
                                          "grafikler, sonuc sayfasi)")
                    devam_tus = gr.Button("🧩 Devam paketi (sonuclar + ara "
                                          "dosyalar)")
                paket_dosya = gr.File(label="Indir", visible=False)
                paket_mesaj = gr.Markdown("")
                with gr.Accordion("Yarim kalan bir isi surdur "
                                  "(devam paketi yukle)", open=False):
                    gr.Markdown(
                        "Onceki bir oturumda indirdigin **devam paketini** "
                        "buraya yukle; dosyalar bu alana acilir ve hangi "
                        "asamadan devam edebilecegin yazar. Sonra "
                        "**Gelismis → Kaldigi yerden devam** ile o asamadan "
                        "baslatabilirsin.\n\n"
                        "Paketin icinde hangi hedefe ait oldugu yazili: "
                        "baska bir hedefin paketi **acilmaz**, cunku yanlis "
                        "hedefe acmak hatasiz ama yanlis bir kosum uretirdi.")
                    devam_yukle = gr.File(
                        label="Devam paketi (.zip)", file_types=[".zip"],
                        file_count="single")
                    devam_mesaj = gr.Markdown("")

                # ----------------------------------------- DEVAM KODU (A41)
                # Zip'i indirip saklamak zorunda kalmadan surdurme yolu.
                # Dikkat: buradan giden sey kullanicinin MOLEKULLERI, bu
                # yuzden ne gonderildigi dugmeden ONCE ve acikca yaziyor;
                # yukleme kendiliginden ASLA olmuyor.
                with gr.Accordion("Devam kodu — paketi sunucuda sakla "
                                  "(istege bagli)", open=False):
                    gr.Markdown(
                        "Zip'i indirip saklamak istemiyorsan paketi "
                        "**sunucuya birakabilirsin**; karsiliginda bir "
                        "**devam kodu** alirsin ve yeni bir oturumda o kodu "
                        "girip kaldigin yerden devam edersin.\n\n"
                        "**Ne gonderiliyor:** bu kosudaki **kendi "
                        "molekullerin** ve sonuclarin (tablolar, ara "
                        "dosyalar, yerlestirme pozlari). Gonderilmesini "
                        "istemiyorsan bu bolumu hic kullanma — yukaridaki "
                        "**Devam paketi** dugmesi ayni zip'i senin kendi "
                        "bilgisayarina indirir.\n\n"
                        "**Hesap yok.** Kimligin devam kodundan ibaret: "
                        "e-posta, IP ve tarayici bilgisi saklanmiyor. "
                        "Ama bu yuzden **kodu kaybedersen paketi kimse geri "
                        "getiremez.**\n\n"
                        # Gizlilik metni kullanicinin ONUNDE olmali, bir
                        # altyazida degil: burada verilen karar, kendi
                        # molekullerini baskasinin sunucusuna birakmak.
                        "**Saklama 7 gun.** Paketler sifrelenmis degildir; "
                        "sunucuyu isleten kisi teknik olarak iceriklerini "
                        "gorebilir ve dosyalar Cloudflare'da barinir. "
                        "Hasta verisi, kisisel veri ya da patent oncesi "
                        "gizli yapilarla **bu bolumu kullanma** — "
                        "**Devam paketi** dugmesi ayni isi gorur ve hicbir "
                        "sey disari cikmaz.\n\n"
                        f"Tamami: [GIZLILIK.md]({GIZLILIK_ADRESI})")
                    devam_kodu_durum_md = gr.Markdown("")
                    with gr.Row():
                        kodu_al_tus = gr.Button(
                            "☁️ Paketi sunucuya birak, devam kodu al",
                            variant="primary")
                        kodu_yenile_tus = gr.Button("🔄 Sunucu durumu")
                    kodu_al_mesaj = gr.Markdown("")
                    gr.Markdown("---")
                    with gr.Row():
                        kod_kutu = gr.Textbox(
                            label="Devam kodu",
                            placeholder="ORNEK: A4KP-QWVR-EK06",
                            scale=3)
                        kodu_getir_tus = gr.Button(
                            "⬇️ Kodla geri yukle", scale=1)
                    gr.Markdown(
                        "<span class='gbm-alt'>Kodu girince paket iner ve "
                        "<b>bu calisma alanina acilir</b>; sonra "
                        "<b>Gelismis → Kaldigi yerden devam</b> ile o "
                        "asamadan baslatabilirsin. Baska bir hedefin paketi "
                        "acilmaz.</span>")
                    kodu_getir_mesaj = gr.Markdown("")
                    with gr.Accordion("Paketimi sunucudan sil", open=False):
                        gr.Markdown(
                            "Paket zaten 7 gun sonra kendiliginden siliniyor. "
                            "Hemen silmek istersen: **bu geri alinamaz** ve "
                            "silindikten sonra devam kodu ise yaramaz.")
                        kodu_sil_tus = gr.Button("🗑 Paketimi sil")
                        kodu_sil_mesaj = gr.Markdown("")

                with gr.Accordion("Ilk 10 aday — rapor metni "
                                  "(top10_summary.md)", open=False):
                    rapor = gr.Markdown(SON.top10_metni())

                sonuc_cikti = [protokol, secim, kurulum, genel, asama_df,
                               tablo_bilgi, tablo_df]
                yenile_tus.click(sonuc_yenile, [alan_durum, tablo_sec],
                                 sonuc_cikti)
                yenile_tus.click(rapor_metni, alan_durum, rapor)
                tablo_sec.change(sonuc_yenile, [alan_durum, tablo_sec],
                                 sonuc_cikti)
                paket_tus.click(tus_paket, alan_durum,
                                [paket_dosya, paket_mesaj])
                devam_tus.click(tus_devam_paketi, alan_durum,
                                [paket_dosya, paket_mesaj])
                devam_yukle.upload(tus_devam_yukle,
                                   [alan_durum, devam_yukle], devam_mesaj)
                # Devam kodu (A41/1). Her olayin ILK girdisi alan anahtari;
                # @alanli onu tuketiyor. Bunu atlamak 8 ve 10 numarali
                # kusurlarda iki kez yasandi: kullanici bir alanda
                # otekinin paketini gorurdu.
                kodu_al_tus.click(tus_devam_kodu_al, alan_durum,
                                  kodu_al_mesaj)
                kodu_al_tus.click(devam_kodu_durum, alan_durum,
                                  devam_kodu_durum_md)
                kodu_yenile_tus.click(devam_kodu_durum, alan_durum,
                                      devam_kodu_durum_md)
                kodu_getir_tus.click(tus_devam_kodu_getir,
                                     [alan_durum, kod_kutu],
                                     kodu_getir_mesaj)
                kodu_sil_tus.click(tus_devam_kodu_sil, alan_durum,
                                   kodu_sil_mesaj)
                kodu_sil_tus.click(devam_kodu_durum, alan_durum,
                                   devam_kodu_durum_md)
                # Sayfa acilisi artik tek bir zincirde (demo.load) yapiliyor:
                # alan anahtari COZULMEDEN once okuma yapilirsa yeni ve bos
                # bir alan acilir ve kullanici kendi sonuclarini gormezdi.

            # ------------------------------------------------- SONUC SAYFAM
            # A18 fark 9: AŞAMA 7 kullanicinin alaninda da kosup
            # <alan>/site/index.html uretiyordu, ama arayuz onu yalnizca
            # ANLATIYORDU ("bu klasoru GitHub'a koyabilirsin"). Projeyi kuran
            # kisinin sonuclari yayinda okunurken arastirmacininki bir dosya
            # yolu olarak kaliyordu. Ayni arac, iki ayri deneyim.
            with gr.Tab("Sonuc sayfam"):
                gr.Markdown(
                    "Bu, **senin kosunun** sonuc sayfasi — onkosilico.me'de "
                    "yayinlanan sayfalarla **ayni koddan** (AŞAMA 7) "
                    "uretiliyor. Tek dosyadir: indirip istedigin yerde "
                    "acabilir, oldugu gibi yayinlayabilirsin.")
                with gr.Row():
                    yayin_yenile_tus = gr.Button("🔄 Sayfayi yenile",
                                                 variant="primary", scale=1)
                    yayin_indir_tus = gr.Button("⬇ Sayfayi indir", scale=1)
                yayin_mesaj = gr.Markdown("")
                yayin_dosya = gr.File(label="index.html", visible=False)
                # Ilk deger BOS: bu bilesen modul import'unda, yani henuz
                # hicbir kullanici yokken kuruluyor; dolu birakilsa
                # sunucunun kendi kokundeki sayfa gosterilirdi (kusur 21).
                # Gercek deger demo.load zincirinden gelir.
                yayin_cerceve = gr.HTML("")
                yayin_yenile_tus.click(yayin_goster, alan_durum,
                                       [yayin_cerceve, yayin_mesaj])
                yayin_indir_tus.click(yayin_dosya_ver, alan_durum,
                                      [yayin_dosya, yayin_mesaj])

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
                poz_sec.change(poz_goster, [alan_durum, poz_sec], izleyici)
                poz_yenile_tus.click(poz_yenile, alan_durum,
                                     [poz_sec, izleyici])

            # -------------------------------------------------- CAPRAZ HEDEF
            with gr.Tab("Capraz hedef"):
                gr.Markdown(
                    "Tamamlanmis **farkli hedef kosumlarini** bir arada "
                    "okur. Iki soru, ayni mekanizma:\n\n"
                    "1. **Polifarmakoloji kesisimi** — birden fazla hedefte "
                    "ust siraya giren ortak denizel adaylar. GBM'de tek "
                    "hedefi inhibe etmek cogu zaman yetmiyor; bypass "
                    "yolaklari devreye giriyor.\n"
                    "2. **Yan hedef (off-target) isareti** — beyin ici yan "
                    "hedeflerde (AChE, MAO-B) de siki baglanan adaylar. "
                    "**Hicbiri silinmez**, yalnizca isaretlenir.\n\n"
                    "> **SINIR:** Vina skorlari farkli reseptorler arasinda "
                    "dogrudan kiyaslanamaz — cebin hacmi skoru sistematik "
                    "kaydirir. Bu sekmedeki her kiyas, her hedefin **kendi "
                    "referans ilacina** ya da **kendi siralamasina** gore "
                    "kurulmustur.")
                capraz_tus = gr.Button("🔄 Kosumlari yenile", variant="primary")
                capraz_durum = gr.Markdown(SON.capraz_durum_metni())

                with gr.Accordion("1) Polifarmakoloji kesisimi", open=True):
                    _sec = SON.capraz_hedef_secenekleri()
                    with gr.Row():
                        capraz_sec = gr.CheckboxGroup(
                            choices=_sec,
                            value=_sec[:2] if len(_sec) >= 2 else [],
                            label="Kiyaslanacak hedefler (en az 2)", scale=3)
                        capraz_top = gr.Slider(5, 500, value=50, step=5,
                                               label="Ust dilim (her hedefte "
                                                     "ilk N aday)", scale=2)
                        capraz_enaz = gr.Slider(2, 6, value=2, step=1,
                                                label="Kac hedefte birden",
                                                scale=1)
                    kesisim_tus = gr.Button("Kesisimi hesapla",
                                            variant="primary")
                    kesisim_bilgi = gr.Markdown("")
                    kesisim_df = gr.Dataframe(label="Ortak adaylar", wrap=True)

                with gr.Accordion("2) Yan hedef (off-target) isareti",
                                  open=True):
                    gr.Markdown(
                        "Aktif hedefin adaylari, **yan hedefin kendi "
                        "referans ilaciyla** kiyaslanir. Esik 0.0 = "
                        "\"referansla ayni ya da daha iyi\". Gevsetmek "
                        "icin esigi buyut.\n\n"
                        "Hangi hedeflere bakildigini **Calistir** "
                        "sekmesindeki \"Yan etki hedefleri\" kutusundan "
                        "sen seciyorsun (A49); burada o secim okunuyor.")
                    with gr.Row():
                        yan_esik = gr.Slider(-2.0, 3.0,
                                             value=config.YAN_HEDEF_ESIK,
                                             step=0.1,
                                             label="Uyari esigi (kcal/mol)",
                                             scale=3)
                        yan_tus = gr.Button("Yan hedefleri tara",
                                            variant="primary", scale=1)
                    yan_bilgi = gr.Markdown("")
                    yan_df = gr.Dataframe(label="Isaretli adaylar", wrap=True)

                capraz_tus.click(capraz_yenile, alan_durum,
                                 [capraz_sec, capraz_durum])
                kesisim_tus.click(capraz_hesapla,
                                  [alan_durum, capraz_sec, capraz_top,
                                   capraz_enaz],
                                  [kesisim_bilgi, kesisim_df])
                yan_tus.click(yan_hedef_goster, [alan_durum, yan_esik],
                              [yan_bilgi, yan_df])

            # ----------------------------------------------------- GRAFIKLER
            with gr.Tab("Grafikler"):
                grafik_tus = gr.Button("🔄 Yenile", variant="primary")
                galeri = gr.Gallery(value=SON.figurler(), columns=2,
                                    height=620, label="figures/ klasoru",
                                    show_label=True)
                grafik_tus.click(galeri_yenile, alan_durum, galeri)

            # -------------------------------------------------- NASIL CALISIR
            with gr.Tab("Nasil calisiyor"):
                gr.Markdown(NASIL)
                model_tus = gr.Button("🔄 Model durumunu yenile")
                model_md = gr.Markdown(SON.model_karti(), sanitize_html=False)
                model_tus.click(model_yenile, alan_durum, model_md)

        # -------------------------------------------------------------------
        # SAYFA ACILISI — tek zincir, SIRASI onemli.
        #
        # Once oturum_ac(): tarayicidan gelen anahtari cozumler, alani acar ve
        # anahtari tarayiciya GERI yazar. Ancak bundan SONRA sekmeler
        # okunabilir; daha once okunursa alan henuz cozulmemis olur ve
        # kullaniciya bos (hatta yeni acilmis) bir alan gosterilirdi.
        # -------------------------------------------------------------------
        acilis = demo.load(
            oturum_ac, alan_durum,
            [alan_durum, alan_kutu, alan_kart, hedef_kart, hedef_sec_bilesen],
            js=JS_ADRESTEN_OKU)
        # Cozulen anahtar adrese yazilir: "adresi oteki cihazda ac" yolu
        # ancak boyle calisir.
        acilis.then(None, alan_durum, None, js=JS_ADRESE_YAZ)
        acilis.then(sonuc_yenile, [alan_durum, tablo_sec], sonuc_cikti)
        acilis.then(rapor_metni, alan_durum, rapor)
        acilis.then(poz_yenile, alan_durum, [poz_sec, izleyici])
        acilis.then(galeri_yenile, alan_durum, galeri)
        acilis.then(canli_yenile, alan_durum, canli_cikti)
        # Capraz sekmesi de bu zincire GIRMEK ZORUNDA. Bilesenlerin ilk
        # degeri modul import'unda, yani HENUZ HICBIR KULLANICI YOKKEN
        # uretiliyor ve sunucunun kendi kokunu gosteriyor. Zincire
        # girmezse kullanici, kendi alaninda hic kosmamis hedefleri
        # "tamamlanmis" diye gorurdu -- app/alanlar.py'nin onlemek icin
        # yazildigi sizinti.
        acilis.then(capraz_yenile, alan_durum, [capraz_sec, capraz_durum])
        # "Sonuc sayfam" da ayni sebeple zincirde: zincire girmezse kullanici
        # BASKA bir alanin sayfasini kendi sonucu sanardi.
        acilis.then(yayin_goster, alan_durum, [yayin_cerceve, yayin_mesaj])
        # Devam kodu kutusu da zincirde (A41/1): hem sunucunun dolulugu hem
        # "bu alandan daha once yuklenmis paket" ALANA BAGLI. Zincire
        # girmezse kullanici BASKA bir alanin devam kodunu kendi kodu
        # sanardi -- 21 numarali kusurun ta kendisi.
        acilis.then(devam_kodu_durum, alan_durum, devam_kodu_durum_md)

        alan_cikti = [alan_durum, alan_kutu, alan_mesaj, alan_kart,
                      hedef_kart, hedef_sec_bilesen]
        gec = alan_gec_tus.click(alan_degistir, alan_kutu, alan_cikti)
        yen = alan_yeni_tus.click(alan_sifirla, None, alan_cikti)
        for _olay in (gec, yen):
            # Adres cubugu da degismeli. Degismezse sayfa yenilendiginde
            # adresteki ESKI anahtar tekrar okunur ve kullanici az once
            # ciktigi alana geri duserdi.
            _olay.then(None, alan_durum, None, js=JS_ADRESE_YAZ)
            # Alan degisince sekmeler ESKI alanin verisini gostermeye devam
            # etmesin: aynen acilista oldugu gibi hepsi yenilenir.
            _olay.then(sonuc_yenile, [alan_durum, tablo_sec], sonuc_cikti)
            _olay.then(rapor_metni, alan_durum, rapor)
            _olay.then(poz_yenile, alan_durum, [poz_sec, izleyici])
            _olay.then(galeri_yenile, alan_durum, galeri)
            _olay.then(canli_yenile, alan_durum, canli_cikti)
            _olay.then(capraz_yenile, alan_durum,
                       [capraz_sec, capraz_durum])
            _olay.then(yayin_goster, alan_durum,
                       [yayin_cerceve, yayin_mesaj])
            _olay.then(devam_kodu_durum, alan_durum, devam_kodu_durum_md)

    return demo


def main() -> None:
    ap = argparse.ArgumentParser(
        description="OnkoSilico — denizel dogal urun sanal tarama arayuzu")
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
                    help="giris istiyorsan: --sifre ile BIRLIKTE ver "
                         "(ya da ONKO_KULLANICI). Verilmezse giris sorulmaz")
    ap.add_argument("--sifre", default=SIFRE,
                    help="giris istiyorsan: --kullanici ile BIRLIKTE ver "
                         "(ya da ONKO_SIFRE). Komut satirina yazilan sifre "
                         "kabuk gecmisinde kalir; ortam degiskeni daha iyi")
    ap.add_argument("--acik", action="store_true",
                    help="giris SORMA. Artik varsayilan zaten sifresiz; bu "
                         "bayrak yalniz eski komutlar bozulmasin diye duruyor")
    ap.add_argument("--es-zamanli", dest="es_zamanli", type=int, default=None,
                    help=f"ayni anda kac kosu (varsayilan "
                         f"{IY.ES_ZAMANLI_SINIR}; fazlasi hepsini yavaslatir)")
    ap.add_argument("--butce", type=int, default=None,
                    help=f"bir kuyruk turunda ustlenilen TOPLAM yerlestirme "
                         f"(varsayilan {config.YERLESTIRME_BUTCESI}); etkin "
                         f"alan sayisina bolunur, taban "
                         f"{config.KULLANICI_BASINA_EN_AZ_YERLESTIRME}. "
                         f"0 = butce yok, herkes kuyrukta bekler")
    args = ap.parse_args()

    if args.es_zamanli:
        IY.KUYRUK.sinir = max(1, int(args.es_zamanli))
    if args.butce is not None:
        config.YERLESTIRME_BUTCESI = max(0, int(args.butce))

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
    if not args.acik and bool(args.kullanici) != bool(args.sifre):
        # Yarim bilgi: biri eksik. Sessizce "sifresiz" calismak, sifre
        # koydugunu sanan kisiyi korumasiz birakir.
        sys.exit("Giris bilgisi YARIM: kullanici adi ve sifre IKISI BIRDEN "
                 "verilmeli (ONKO_KULLANICI + ONKO_SIFRE ya da --kullanici + "
                 "--sifre). Ikisini de vermezsen giris sorulmaz.")
    if not args.acik and giris_gerekli(args.kullanici, args.sifre):
        kimlik = kimlik_fonksiyonu(args.kullanici, args.sifre)
        giris_notu = GIRIS_NOTU
        giris_yazdir(args.kullanici)
    elif args.paylas or args.adres not in ("127.0.0.1", "localhost", "::1"):
        # Sifresiz ve disariya acik: baglantiyi/adresi bulan herkes kosu
        # baslatabilir ve dosya yukleyebilir. Sessizce gecilmemeli.
        print("\n!! UYARI: giris sifresi YOK ve arayuz disariya aciliyor. "
              "Baglantiyi/adresi ele geciren herkes kosu baslatabilir ve "
              "dosya yukleyebilir. Yalniz guvendigin kisilerle paylas; "
              "sifre istersen ONKO_KULLANICI ve ONKO_SIFRE ver.\n")
    if args.paylas:
        # Calisma alanlari kullanicilarin verisini BIRBIRINDEN ayirir; ama
        # alan anahtari bir sifre degildir ve siteye giren herkes kosu
        # baslatabilir. Bunu sessizce gecmek yanlis bir guven verirdi.
        print("!! NOT: calisma alanlari kullanicilari BIRBIRINDEN ayirir, "
              "ama alan anahtari bir sifre degildir: anahtari bilen o alanin "
              "icerigini gorur.\n")

    print(f"  proje klasoru: {config.PROJECT_ROOT}")
    print(f"  calisma alanlari: {AL.ALANLAR_DIZIN}")
    print(f"  paylasilan bin  : {AL.PAYLASILAN_BIN}")
    if not (config.ortam_oku("ONBELLEK") or "").strip():
        os.environ["ONKO_ONBELLEK"] = str(AL.PAYLASILAN_ONBELLEK)
    if OB.etkin():
        print(f"  paylasilan onbellek: {OB.kok()} "
              f"(hedefe bagli hesaplar; ONKO_ONBELLEK=0 kapatir)")
        print(f"  ligand turevi onbellek: "
              + ("PAYLASILIYOR (ONKO_ONBELLEK_LIGAND acik)"
                 if OB._ligand_paylasimi() else
                 "her alanin KENDI dizininde (kullanici molekulleri "
                 "paylasilmaz)"))
    else:
        print("  paylasilan onbellek: KAPALI (her alan ChEMBL indirmesini "
              "ve model egitimini kendisi yapar)")
    # DISK: eski alanlar ve kullanilmayan onbellek girdileri sonsuza kadar
    # birikiyordu ve ilk haber "disk full" ile coken bir kosu oluyordu.
    # Burada yalnizca RAPOR var; silme operatorun acik eylemi
    # (python app/temizlik.py --uygula). Bir alanin icindekiler bir
    # arastirmacinin saatler suren kosusu ve yedegi yok.
    try:
        _ta = TEM.alan_adaylari(TEM.ALAN_GUN)
        _to = TEM.onbellek_adaylari(TEM.ONBELLEK_GUN)
        if _ta or _to:
            _mb = TEM._mb(sum(a.boyut for a in _ta + _to))
            print(f"  DISK: {len(_ta)} eski calisma alani + {len(_to)} "
                  f"kullanilmayan onbellek girdisi = {_mb} MB. "
                  f"Silinmedi; bakmak icin: python app/temizlik.py")
    except Exception as exc:  # noqa: BLE001
        print(f"  (disk raporu alinamadi: {type(exc).__name__})")
    # Hata bildirimi VARSAYILAN KAPALI. Durumunu her acilista basiyoruz:
    # "kapali oldugunu bilmek, kapali oldugunu bilmemekten iyi". Acikken
    # de ne gonderilMEDIGI yaziyor, cunku bu sunucu arastirmacinin kendi
    # molekul kutuphanesini tasiyor.
    print(f"  hata bildirimi : {HB.baslat()}")
    print(f"  es zamanli kosu : {IY.KUYRUK.sinir} "
          f"(fazlasi icin --es-zamanli ya da GBM_ES_ZAMANLI)")
    if config.YERLESTIRME_BUTCESI > 0:
        print(f"  yerlestirme butcesi: {config.YERLESTIRME_BUTCESI} toplam, "
              f"taban {config.KULLANICI_BASINA_EN_AZ_YERLESTIRME}/alan "
              f"-> 1 alan {config.kullanici_butcesi(1)}, "
              f"4 alan {config.kullanici_butcesi(4)}, "
              f"8 alan {config.kullanici_butcesi(8)} yerlestirme")
    else:
        print("  yerlestirme butcesi: KAPALI (herkes tum ligandlarini "
              "yerlestirir, kalabalik kuyrukta bekler)")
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
