# =====================================================================
#  OnkoSilico — TEK BASLATICI
#
#  Eskiden uc ayri baslangic dosyasi vardi (ARAYUZ_BASLAT.py,
#  KUR_VE_CALISTIR.py, COLAB_BASLAT.py) ve kullanicinin ilk isi
#  "hangisini secmeliyim?" sorusuna cevap vermekti. Normal kullanici icin
#  cevap HER ZAMAN ayniydi, yani soru gereksizdi (DUZELTILECEKLER A9 +
#  A38 madde 6). Artik tek dosya var ve varsayilan hali arayuzu acar.
#
#  KIPLER (vermezsen: --arayuz)
#    --arayuz           Kurar ve web arayuzunu acar. Bundan sonra kimse
#                       komut yazmaz: hedefi sec, molekulunu yukle, basla.
#    --kosum            Arayuz acmadan tek bir kosum baslatir.
#    --yalniz-kurulum   Yalnizca kurar; hicbir sey kosturmaz.
#
#  SECENEKLER
#    --kalici           Sonuclar Google Drive'a yazilsin (izin penceresi
#                       acilir). Vermezsen Drive HIC istenmez ve sonuclar
#                       Colab oturumu kapaninca SILINIR.
#    --dal <ad>         Kodun hangi dalindan inecegi (varsayilan: main).
#    --kod <dizin>      Kodu indirme, su dizindekini kullan (gelistirme).
#
#  Bu dosya Colab icin yazildi ama Colab disinda da calisir: orada Drive
#  ve GPU adimlari kendiliginden atlanir.
# =====================================================================
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

# Kod buradan iner. Depo herkese acik; indirme icin hesap/anahtar gerekmez.
DEPO = "https://github.com/Kursat1350/denizel-dogal-urun-taramasi.git"

# Kodun indigi yer ile SONUCLARIN yazildigi yer AYRI.
#   * Kod her oturumda yeniden inebilir (kucuk, saniyeler surer) ve
#     yeniden inmesi iyidir: boylece kullanici her zaman guncel surumu alir.
#   * Sonuclar ise saatler suren bir hesabin urunu; onlari kullanici
#     isterse Drive'a koyuyoruz.
# Eskiden ikisi ayni klasordu (Drive icindeki OnkoSilico); kodu Drive'a
# yazmak hem yavasti hem de eski bir kopya orada kalip guncel surumun
# uzerine karisabiliyordu.
KOD_DIZINI = Path("/content/onkosilico-kod")
GECICI_KOK = Path("/content/OnkoSilico")
DRIVE_KOK = Path("/content/drive/MyDrive/OnkoSilico")
DRIVE_BAGLANTI_NOKTASI = Path("/content/drive/MyDrive")

KIPLER = ("--arayuz", "--kosum", "--yalniz-kurulum")


# --- Sade dille konusan yardimcilar -----------------------------------
# A38 madde 8: kullaniciya Python hata dokumu degil "sunu yap" cumlesi.
# Bu fonksiyonlar SAF: disariyla hicbir isleri yok, bu yuzden testten
# dogrudan cagrilabiliyorlar.

def sorun_metni(ne_oldu: str, ne_yapmali: str) -> str:
    """Bir aksaklgi iki satirda anlatir: ne oldu, ne yapmali.

    Ikisi birden ZORUNLU. 'Ne yapmali' satiri olmayan bir hata mesaji,
    kullaniciyi ekrandaki metni arama motoruna yapistirmaya birakir.
    """
    if not ne_oldu.strip() or not ne_yapmali.strip():
        raise ValueError("sorun_metni: iki satir da dolu olmali")
    return ("\n" + "=" * 68 + "\nOLMADI — " + ne_oldu.strip()
            + "\nNE YAPMALISIN: " + ne_yapmali.strip()
            + "\n" + "=" * 68)


def dur(ne_oldu: str, ne_yapmali: str) -> "None":
    raise SystemExit(sorun_metni(ne_oldu, ne_yapmali))


def gpu_mesaji(gpu_adi: str | None) -> str:
    """GPU durumunu kullaniciya anlatan metin.

    KURALLAR (A38 madde 4, Arat'in istegi):
      * Kart adi yerine "GPU" denir; 'T4' kullaniciya bir sey ifade etmiyor.
        (Bulunan kartin adi yine de yazilir — hangisinin verildigini
        gormek isteyen gorsun.)
      * GPU yoksa SESSIZCE yavas calisilmaz: ne olacagi ve iki secenek
        acikca yazilir.
      * SURE SAYISI YAZILMAZ. GPU'suz GNINA bu projede hic olculmedi;
        olculmemis bir sayiyi tahmin etmek, kullaniciya yanlis bir soz
        vermektir (A38 madde 10'da olcum ayri bir is olarak duruyor).
    """
    if gpu_adi:
        return (f"GPU VAR ({gpu_adi}). Butun asamalar calisir; "
                "yerlesimleri yeniden puanlama (asama 5) da yapilabilir.")
    return (
        "GPU YOK — bu oturuma ekran karti verilmemis.\n"
        "\n"
        "Ne anlama geliyor: asama 1-4 (molekul hazirligi, eleme, tahmin, "
        "hedefe yerlestirme) NORMAL calisir. Yalnizca asama 5, yani "
        "yerlesimlerin GNINA ile yeniden puanlanmasi, islemcide cok yavas "
        "kosar. Ne kadar yavas oldugu bu projede HENUZ OLCULMEDI, o yuzden "
        "buraya bir sure yazmiyorum.\n"
        "\n"
        "Iki secenegin var:\n"
        "  1) GPU iste: ustteki menuden Runtime -> Change runtime type -> "
        "donanim hizlandirici olarak GPU -> Save; sonra bu hucreyi tekrar "
        "calistir. Once bunu yap: calisma zamanini degistirmek kurulan "
        "paketleri siler.\n"
        "  2) Boyle devam et: asama 5 atlanir, sonuclarin geri kalani "
        "etkilenmez. Yayindaki bes ornek kosumun hepsi zaten GNINA'siz "
        "yapildi, yani bu bir sapma degil.")


GPU_BASLIK_YOK = "GPU YOK  —  BU OTURUMA EKRAN KARTI VERILMEMIS"
GPU_BASLIK_VAR = "GPU VAR"


def kutu(baslik: str, govde: str, isaret: str = "!") -> str:
    """Metni kacirilmasi zor bir cerceveye al.

    KUSUR (20 Aralik 2026, Arat bildirdi): GPU uyarisi duz bir satir olarak
    basiliyordu ve kurulum ciktisinin icinde kayboluyordu -- projeyi yazan
    kisi bile kacirdi. Colab'da kullanici ekrani kaydirirken yalnizca
    buyuk ve renkli olani goruyor.
    """
    import textwrap  # noqa: PLC0415

    en, ic = 68, 62
    ust = isaret * en
    satirlar = [ust, isaret * 2 + baslik.center(en - 4) + isaret * 2, ust]
    for ham in govde.splitlines():
        if not ham.strip():
            satirlar.append(f"{isaret}  {'':{ic}}  {isaret}")
            continue
        # Satirin KENDI girintisi korunarak sarmalaniyor; yoksa alt
        # maddelerin devami sola kacip liste okunmaz hale geliyordu.
        girinti = ham[:len(ham) - len(ham.lstrip())]
        # Devam satirlari maddenin metniyle hizali olsun (+3: "1) " kadar).
        devam = girinti + ("   " if girinti else "")
        for s in textwrap.wrap(ham.strip(), width=ic,
                               initial_indent=girinti,
                               subsequent_indent=devam) or [""]:
            satirlar.append(f"{isaret}  {s:{ic}}  {isaret}")
    satirlar.append(ust)
    return "\n".join(satirlar)


def colab_mi() -> bool:
    """Burasi Colab mi?

    KUSUR (20 Aralik 2026): bu fonksiyon dosyada IKI KEZ tanimliydi ve
    ikincisi birincisini sessizce eziyordu; iki tanimin olcutu de farkliydi
    (biri COLAB_RELEASE_TAG'e, oteki /content klasorune bakiyordu). Tek tanim
    kaldi ve UC olcutun herhangi biri yetiyor.
    """
    return ("google.colab" in sys.modules
            or bool(os.environ.get("COLAB_RELEASE_TAG"))
            or Path("/content").is_dir())


def gpu_goster(ad: "str | None") -> None:
    """GPU durumunu EKRANDA KACIRILMAYACAK bicimde goster.

    Colab'da buyuk renkli bir kutu cizilir (HTML); duz terminalde ayni
    bilgi ASCII cerceve icinde basilir. Ikisi de ayni metni kullanir:
    iki yerde iki ayri dogru olmasin.
    """
    metin = gpu_mesaji(ad)
    baslik = GPU_BASLIK_VAR + f" ({ad})" if ad else GPU_BASLIK_YOK
    print("\n" + kutu(baslik, metin, "!" if not ad else "="))
    if not colab_mi():
        return
    try:
        from IPython.display import HTML, display  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return
    if ad:
        display(HTML(
            "<div style=\"border:3px solid #1b7f37;background:#e8f7ec;"
            "color:#0f3d1c;padding:14px 18px;border-radius:10px;"
            "font-size:17px;line-height:1.5;margin:10px 0\">"
            "<b style='font-size:20px'>&#9989; GPU VAR</b><br>"
            f"Bulunan kart: <b>{ad}</b>. Butun asamalar calisir."
            "</div>"))
        return
    display(HTML(
        "<div style=\"border:4px solid #b3261e;background:#fdecea;"
        "color:#5f1512;padding:18px 20px;border-radius:10px;"
        "font-size:17px;line-height:1.6;margin:14px 0\">"
        "<div style='font-size:26px;font-weight:700;margin-bottom:6px'>"
        "&#9888;&#65039; GPU YOK — BU OTURUMA EKRAN KARTI VERILMEDI</div>"
        "<b>Asama 1-4 normal calisir.</b> Yalnizca asama 5 (yerlesimlerin "
        "GNINA ile yeniden puanlanmasi) islemcide <b>cok yavas</b> kosar. "
        "Ne kadar yavas oldugu bu projede henuz olculmedi, o yuzden buraya "
        "bir sure yazmiyoruz."
        "<div style=\"background:#fff;border-radius:8px;padding:12px 14px;"
        "margin-top:12px\">"
        "<b>1) GPU istersen:</b> ustteki menuden "
        "<b>Runtime &rarr; Change runtime type &rarr; GPU &rarr; Save</b>, "
        "sonra bu hucreyi <b>tekrar calistir</b>. Bunu once yap: calisma "
        "zamanini degistirmek kurulan paketleri siler.<br>"
        "<b>2) Boyle devam edersen:</b> kosu baslar, yalnizca ikinci "
        "puanlama yapilmaz. Yayindaki bes ornek kosumun hepsi zaten "
        "GNINA'siz yapildi, yani bu bir sapma degil."
        "</div></div>"))


def kapanma_metni(kalici: bool) -> str:
    """Colab oturumu kapanirsa ne olur — kosu BASLAMADAN once yazilir.

    NEDEN (A38 madde 12). Arat, Colab'in is bitmeden oturumu kapattigini
    gozledi. Colab SSS'si boyle bir kapanmanin olabilecegini soyluyor ama
    olcutlerini yayimlamiyor. Kapanmayi ONLEYEMIYORUZ; yapabilecegimiz tek
    saglam sey, bedelini kucultmek ve kullaniciya ONCEDEN soylemek.

    Oturumu sahte etkinlikle "canli tutma" hilesi BILEREK YOK (madde 12-e):
    Google boyle bir yol vermiyor, ucretsiz katmanin sinirlarini dolanmaya
    calismak oturumun sonlandirilmasina yol acabilir.
    """
    ortak = (
        "Colab oturumlari haber vermeden kapanabilir (bosta kalma, 12 saat "
        "siniri, sekmenin kapanmasi). Bu araç buna DAYANIKLI yazildi: her "
        "tamamlanan yerlestirme ve her puanlama parcasi aninda diske yaziliyor, "
        "yani yeniden baslatirsan is BASTAN degil KALDIGI YERDEN surer.")
    if kalici:
        return ortak + ("\n\nSonuclarin Google Drive'inda durdugu icin oturum "
                        "kapansa bile dosyalarin yerinde kalir; ayni hucreyi "
                        "tekrar calistirmak yeter.")
    return ortak + (
        "\n\nAMA sonuclarin bu oturumun diskinde duruyor ve oturumla birlikte "
        "o disk de siliniyor. Uzun bir taramada arada bir arayuzdeki 'Devam "
        "paketini simdi indir' dugmesine bas: o zip'i yeni bir oturumda geri "
        "yukleyince tarama kaldigi yerden devam eder.")


def kok_sec(kalici: bool) -> Path:
    """Sonuclarin yazilacagi klasor.

    A38 madde 5: Drive VARSAYILAN OLARAK SORULMAZ. Eskiden her baslangicta
    bir Google izin penceresi aciliyordu ve neden istendigi ekranda
    yazmiyordu. Artik yalnizca kullanici kaliciligi kendisi isterse.
    """
    return DRIVE_KOK if kalici else GECICI_KOK


def kalicilik_metni(kalici: bool) -> str:
    """Secimin BEDELINI acikca yazar (A38 madde 5)."""
    if kalici:
        return ("SONUCLAR KALICI: Google Drive'ina yazilacak. Birazdan bir\n"
                "  izin penceresi acilacak; o pencere Drive'a yazabilmek icin.\n"
                "  Oturum kapansa bile sonuclarin durur ve sonraki sefer\n"
                "  kaldigi yerden devam edebilirsin.\n"
                "  Bu kipte arayuz TEK KISILIK calisir: baska bir cihazdan\n"
                "  ayni baglantiyi actiginda ayni calisma alanina dusersin.\n"
                "  Ayri alanlar istersen ONKO_TEK_ALAN=0 ver.")
    return ("SONUCLAR GECICI: bu Colab oturumunun icinde duracak ve oturum\n"
            "  kapaninca SILINECEK. Uzun bir tarama yarim kalirsa bastan\n"
            "  baslamak gerekir.\n"
            "  Iki caren var: (1) is bitince arayuzdeki 'Sonuclari indir'\n"
            "  dugmesiyle zip'i kendi bilgisayarina al; (2) kaliciligi\n"
            "  istiyorsan bu hucreyi 'sonuclarimi kaydet' secili calistir.\n"
            "  Drive izni ISTENMEYECEK.")


def kipi_coz(argumanlar: list) -> str:
    """Komut satirindan kipi secer; hicbiri verilmezse arayuz.

    Birden fazla kip verilirse SESSIZCE birini secmiyoruz: kullanici iki
    sey istedigini saniyor, biri hic olmuyor.
    """
    verilen = [a for a in argumanlar if a in KIPLER]
    if len(verilen) > 1:
        raise ValueError("Tek kip sec: " + ", ".join(verilen))
    return verilen[0] if verilen else "--arayuz"


def bayrak_degeri(argumanlar: list, ad: str, varsayilan: str = "") -> str:
    """--dal main / --dal=main bicimlerinin ikisini de okur."""
    for i, a in enumerate(argumanlar):
        if a == ad and i + 1 < len(argumanlar):
            return argumanlar[i + 1]
        if a.startswith(ad + "="):
            return a.split("=", 1)[1]
    return varsayilan


# --- Ortam ------------------------------------------------------------
# (colab_mi() yukarida, GPU kutusunun yaninda tanimli: eskiden burada IKINCI
#  bir tanimi vardi ve birincisini sessizce eziyordu.)

def gpu_adi() -> "str | None":
    """Ekran kartini torch'u import ETMEDEN bulur.

    torch import etmek yuz megabaytlarca modulu yukluyor ve GPU sorusunu
    cevaplamak icin gereksiz; ustelik torch kurulu degilse eski kod
    sessizce 'GPU var mi' sorusunu hic sormuyordu (except ImportError: pass).
    nvidia-smi her zaman kurulu olur, kart olmasa bile.
    """
    yol = shutil.which("nvidia-smi")
    if not yol:
        return None
    try:
        c = subprocess.run([yol, "--query-gpu=name", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=30)
    except Exception:  # noqa: BLE001
        return None
    ad = (c.stdout or "").strip().splitlines()
    return ad[0].strip() if c.returncode == 0 and ad and ad[0].strip() else None


def drive_bagla() -> None:
    if DRIVE_BAGLANTI_NOKTASI.exists():
        print("  Drive zaten bagli.")
        return
    try:
        from google.colab import drive  # type: ignore
    except ImportError:
        dur("Google Drive yalnizca Colab'da baglanabilir, burasi Colab degil.",
            "Bu bilgisayarda calistiriyorsan 'sonuclarimi kaydet' secenegini "
            "kapat; sonuclar zaten diskinde kalir.")
    print("  Drive baglaniyor — acilan pencerede hesabini sec ve izin ver.")
    drive.mount("/content/drive")
    if not DRIVE_BAGLANTI_NOKTASI.exists():
        dur("Drive baglanmadi (izin verilmemis olabilir).",
            "Hucreyi tekrar calistir ve acilan pencerede izni onayla; ya da "
            "'sonuclarimi kaydet' secenegini kapatip gecici kipte devam et.")


# --- Kodu indir -------------------------------------------------------

def depo_adresi(deger: str = "") -> str:
    """Depo adini tam indirme adresine cevirir.

    Iki bicim de kabul ediliyor: 'kullanici/depo' ve tam bir https adresi.
    Sebep tek kaynak: not defteri icindeki `DEPO = "kullanici/depo"` satirini
    AŞAMA 7 yayin sirasinda kendisi gunceller (iki yerde elle tutulmasin
    diye). Not defteri o adi oldugu gibi buraya geciriyor; catal bir depoda
    calisan biri de kendi kopyasini cekmis oluyor.
    """
    d = (deger or "").strip() or DEPO
    if "://" in d:
        return d
    if d.count("/") != 1 or not all(d.split("/")):
        raise ValueError("Depo adi 'kullanici/depo' biciminde olmali: " + d)
    return f"https://github.com/{d}.git"


def kodu_getir(dal: str = "main", hazir_kod: str = "", depo: str = "") -> Path:
    """Depoyu indirir ve kod dizinini dondurur.

    NEDEN ZIP YUKLEME KALKTI. Eskiden kullanici elle bir
    `OnkoSilico_FIXED.zip` secip yukluyordu ve baslatici o zip'in
    uyelerini bir IZIN LISTESINE gore yerlerine dagitiyordu. O duzen dort
    ayri kez sessizce kirildi: listeye eklenmeyen yeni bir modul Colab'a
    hic kopyalanmiyor, ilk import'ta cokuyordu (DEVAM.md kusur 20, 27 ve
    devami). Depo 17 Aralik'ta herkese acik oldugu icin artik kodu dogrudan
    indirebiliyoruz: indirilen kopyada depodaki HER dosya var, yani 'listeye
    eklemeyi unutma' tuzagi YAPISAL OLARAK ortadan kalkiyor. Ustelik
    kullanicinin yapistiracagi kod ve secip yukleyecegi dosya da kalmiyor.
    """
    if hazir_kod:
        yol = Path(hazir_kod).expanduser()
        if not (yol / "src").is_dir():
            dur(f"Verilen kod dizininde src/ klasoru yok: {yol}",
                "--kod bayragini kaldir; kod GitHub'dan kendisi insin.")
        print(f"  Kod indirilmedi, verilen dizin kullaniliyor: {yol}")
        return yol

    try:
        adres = depo_adresi(depo)
    except ValueError as e:
        dur(str(e), "--depo bayragini kaldir; varsayilan depo kullanilsin.")

    if not shutil.which("git"):
        dur("Bu ortamda 'git' komutu yok, kod indirilemiyor.",
            "Colab'da git kuruludur; kendi bilgisayarindaysan git kur ya da "
            "depoyu elle indirip --kod <dizin> ile goster.")

    if (KOD_DIZINI / ".git").is_dir():
        print("  Kod zaten inmis, guncelleniyor…")
        c = subprocess.run(["git", "-C", str(KOD_DIZINI), "pull", "--ff-only",
                            "origin", dal], capture_output=True, text=True)
        if c.returncode == 0:
            return KOD_DIZINI
        # Guncelleme tutmazsa (ornegin yerel degisiklik varsa) eski kopyayi
        # DUZELTMEYE calismiyoruz: silip yeniden indirmek hem kesin hem
        # hizli. Yarim duzeltilmis bir kopya en kotu sonuctur.
        print("  Guncelleme tutmadi, kopya yenileniyor.")
        shutil.rmtree(KOD_DIZINI, ignore_errors=True)

    print(f"  Kod indiriliyor ({dal} dali) — birkac saniye…")
    c = subprocess.run(["git", "clone", "--depth", "1", "--branch", dal,
                        adres, str(KOD_DIZINI)], capture_output=True, text=True)
    if c.returncode != 0:
        dur("Kod indirilemedi (internet ya da GitHub erisimi).",
            "Birkac dakika sonra hucreyi tekrar calistir. Surmesi halinde "
            "github.com/Kursat1350/denizel-dogal-urun-taramasi adresini "
            "tarayicida acip erisebiliyor musun diye bak.\n"
            "git'in soyledigi: " + (c.stderr or "").strip()[-300:])
    return KOD_DIZINI


def kod_dogrula(kod: Path) -> None:
    """Indirilen kopya gercekten calistirilabilir mi.

    Dosya ADLARINI saymiyoruz: bir onceki duzende sayim 'tamam' diyor ama
    eksik modul yine de cokertiyordu. Burada dogrudan boru hattinin ve
    arayuzun GIRIS noktalarina bakiliyor.
    """
    gerekli = [kod / "src" / "run_all.py", kod / "src" / "config.py",
               kod / "app" / "arayuz.py"]
    eksik = [str(p.relative_to(kod)) for p in gerekli if not p.is_file()]
    if eksik:
        dur("Inen kopya eksik: " + ", ".join(eksik),
            "Bu beklenmedik bir durum. /content/onkosilico-kod klasorunu sil "
            "ve hucreyi tekrar calistir.")


# --- Kurulum ----------------------------------------------------------

def gradio_kur() -> None:
    print("\nArayuz paketi kuruluyor (ilk kurulumda ~1 dakika)…")
    kur = subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                          "gradio>=4.44"], capture_output=True, text=True)
    if kur.returncode != 0:
        dur("Arayuz paketi (gradio) kurulamadi.",
            "Menuden Runtime -> Restart session yap ve hucreyi tekrar "
            "calistir.\npip'in soyledigi: " + (kur.stderr or "")[-300:])


def klasorleri_ac(kok: Path) -> None:
    # Asama klasorlerini (interim/results/...) BURADA ACMIYORUZ: hedef
    # secilebilir oldugu icin her hedef kendi klasorunu kendisi aciyor.
    for d in ("input", "bin", "alanlar"):
        (kok / d).mkdir(parents=True, exist_ok=True)


def calisma_zamani_metni() -> str:
    """GPU'yu YALNIZCA gereken asamada kullanma yolu (A38 madde 12-c).

    Colab'in SSS'si, GPU'lu bir calisma zamaninda GPU kullanilmiyorsa
    standart calisma zamanina gecilmesini oneriyor. Bu araçta GPU'ya
    gercekten ihtiyac duyan TEK asama 5'tir (GNINA'nin CNN puanlamasi);
    asama 4 (Vina) salt islemcide kosar ve saatler surebilir -- yani GPU o
    sirada gercekten bostadir.

    Bu yuzden isi IKIYE bolebilirsin. Zorunlu degil: tek parca halinde de
    calisir. Ama oturumu kapanan kullanici icin en saglam yol budur.
    """
    return (
        "1) STANDART calisma zamaninda (GPU'suz) asama 1-4'u kostur:\n"
        "     BASLAT.py --kosum --from 1 --to 4\n"
        "2) Bitince 'Devam paketini indir' ile zip'i bilgisayarina al.\n"
        "3) Runtime -> Change runtime type -> GPU -> Save (oturum sifirlanir,\n"
        "   kurulan paketler silinir -- zip'i almadan bunu YAPMA).\n"
        "4) Yeni oturumda zip'i geri yukle ve yalniz asama 5-7'yi kostur:\n"
        "     BASLAT.py --kosum --from 5\n"
        "Arayuzden yapiyorsan ayni sey: 'Secili adimlari kos' ile once 1-4,\n"
        "sonra devam paketini indir, GPU'ya gec, paketi yukle, 5-7'yi kos.")


# --- Kosumu izle ------------------------------------------------------

# Kosum surerken kac dakikada bir "indir" hatirlatmasi basilsin (A38 madde
# 12-b). 15 dakika: ekrani dolduracak kadar sik degil, bir oturum kapanmasinda
# kaybedilecek kadar seyrek de degil.
HATIRLATMA_DK = 15


def kosumu_kostur(kod: Path, kok: Path, ek_bayraklar: list,
                  kalici: bool = False) -> int:
    """Boru hattini alt surecte kosturur ve ciktisini hucreye basar.

    Ciktiyi boruyla okuyup satir satir basiyoruz: Colab alt surecin dogrudan
    yazdigi ciktiyi hucreye degil cekirdek gunluguna koyuyor, yani eskiden
    kullanici hatalari HIC gormuyordu.
    """
    ortam = dict(os.environ, PYTHONUNBUFFERED="1", ONKO_ROOT=str(kok))
    t0 = time.time()
    surec = subprocess.Popen(
        [sys.executable, "-u", str(kod / "src" / "run_all.py"),
         "--from", "0"] + ek_bayraklar,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        bufsize=1, errors="replace", env=ortam, cwd=str(kod))
    assert surec.stdout is not None

    son_zaman = [time.time()]
    son_satir = [""]
    bitti = threading.Event()

    son_hatirlatma = [time.time()]

    def nabiz() -> None:
        # Paket indirme ve konformer uretimi dakikalarca sessiz kalabiliyor.
        # Nabiz olmadan "takildi mi, calisiyor mu" ayirt edilemiyor.
        while not bitti.wait(20):
            sessiz = time.time() - son_zaman[0]
            if sessiz >= 60:
                print(f"    ... {sessiz:.0f} saniyedir sessiz ama CALISIYOR "
                      f"(toplam {(time.time() - t0)/60:.1f} dk). "
                      f"Son satir: {son_satir[0][:90] or '(yok)'}", flush=True)
                son_zaman[0] = time.time()
            # A38 madde 12-b: gecici kipte duzenli "indir" hatirlatmasi.
            # Kalici kipte hatirlatma YOK: dosyalar Drive'da, indirmeye
            # cagirmak gereksiz gurultu olurdu.
            if kalici or not colab_mi():
                continue
            if time.time() - son_hatirlatma[0] >= HATIRLATMA_DK * 60:
                son_hatirlatma[0] = time.time()
                print("\n" + kutu(
                    f"{(time.time() - t0)/60:.0f} DAKIKADIR CALISIYOR — "
                    f"ARA SONUCU INDIR",
                    "Sonuclarin bu Colab oturumunun diskinde. Oturum kapanirsa "
                    "silinir.\n"
                    "Tamamlanan is diske yazildigi icin yeniden baslatirsan "
                    "kaldigi yerden surer, ama o disk oturumla gider.\n"
                    "\n"
                    "Simdi yapabilecegin: BASKA bir hucrede su komutu calistir, "
                    "inen zip'i bilgisayarina kaydet:\n"
                    f"  !python {kod / 'src' / 'devam_paketi.py'} "
                    f"--kok {kok} --kapsam devam --yaz /content/devam.zip\n"
                    "Yeni bir oturumda o zip'i geri yukleyince tarama kaldigi "
                    "yerden devam eder."), flush=True)

    iplik = threading.Thread(target=nabiz, daemon=True)
    iplik.start()
    try:
        for satir in surec.stdout:
            son_zaman[0] = time.time()
            if satir.strip():
                son_satir[0] = satir.strip()
            print(satir, end="", flush=True)
        rc = surec.wait()
    finally:
        bitti.set()
    print(f"\n(toplam sure: {(time.time() - t0)/60:.1f} dakika)")
    return rc


# --- Arayuzu baslat ---------------------------------------------------

def arayuzu_baslat(kod: Path, kok: Path) -> None:
    os.environ["ONKO_ROOT"] = str(kok)
    os.environ["GBM_ROOT"] = str(kok)   # eski ad, geriye donuk uyum
    sys.path.insert(0, str(kod / "app"))
    sys.path.insert(0, str(kod / "src"))
    os.chdir(kod)

    import arayuz  # noqa: E402  (kod/app icinden)

    # VARSAYILAN: SIFRE YOK (A37). Giris yalnizca ONKO_KULLANICI ve
    # ONKO_SIFRE IKISI BIRDEN verilirse sorulur.
    if bool(arayuz.KULLANICI) != bool(arayuz.SIFRE):
        dur("Giris bilgisi yarim verilmis.",
            "ONKO_KULLANICI ve ONKO_SIFRE degiskenlerinin IKISINI birden ver, "
            "ya da ikisini de bos birak (o zaman giris sorulmaz).")
    giris = arayuz.giris_gerekli(arayuz.KULLANICI, arayuz.SIFRE)

    # A56 (23 Aralik 2026, Arat'in karari): gradio.live ARTIK VARSAYILAN
    # DEGIL. Ana yol onkosilico.me sayfasi + kullanicinin kendi Colab'indaki
    # isci (`notebooks/BASLA.ipynb`); bu arayuz yalnizca KENDI BILGISAYARINDA
    # calistirma secenegi icin duruyor (A32, simdilik kapali). Disari acan
    # paylasim tuneli artik ACIK ISTEK ister: `--paylas`.
    paylas = "--paylas" in sys.argv
    print("\n" + "=" * 68)
    print("  ARAYUZ ACILIYOR")
    if paylas:
        print("  --paylas verildi: Asagida 'Running on public URL:")
        print("  https://....gradio.live' diye bir satir cikacak ve ARAYUZ")
        print("  INTERNETE ACILACAK. Baglanti ~72 saat gecerli ve")
        print("  paylasilabilir; baglantiyi bilen herkes kosu baslatabilir.")
    else:
        print("  Arayuz YALNIZCA BU BILGISAYARDA aciliyor (127.0.0.1).")
        print("  Disariya acmak istersen --paylas ekle; o zaman gradio.live")
        print("  tuneli acilir. Bunu bilerek varsayilan YAPMADIK (A56):")
        print("  ana yol onkosilico.me sayfasi + kendi Colab'indaki isci.")
    print("  Bu hucre CALISIR durumda kalmali: sunucu bu hucrenin icinde kosar.")
    if giris:
        arayuz.giris_yazdir(arayuz.KULLANICI)
    else:
        print("  Giris sifresi YOK: baglantiyi bilen herkes bu oturumda kosu")
        print("  baslatabilir. Baglantiyi yalniz guvendigin kisilerle paylas.")
    print("=" * 68 + "\n")

    demo = arayuz.arayuz_kur()
    demo.queue(max_size=32).launch(
        share=paylas,
        auth=(arayuz.kimlik_fonksiyonu(arayuz.KULLANICI, arayuz.SIFRE)
              if giris else None),
        auth_message=arayuz.GIRIS_NOTU if giris else None,
        show_error=True, allowed_paths=arayuz.INDIRILEBILIR_YOLLAR)


# --- Ana akis ---------------------------------------------------------

def ana(argumanlar: list) -> int:
    try:
        kip = kipi_coz(argumanlar)
    except ValueError as e:
        dur(str(e), "Bir kip yeter: " + ", ".join(KIPLER))
    kalici = "--kalici" in argumanlar
    dal = bayrak_degeri(argumanlar, "--dal", "main")
    hazir_kod = bayrak_degeri(argumanlar, "--kod")
    depo = bayrak_degeri(argumanlar, "--depo")

    print("=" * 68)
    print("  OnkoSilico — denizel dogal urun sanal tarama araci")
    print("=" * 68)

    print("\n1) Ekran karti")
    _gpu = gpu_adi()
    gpu_goster(_gpu)

    print("\n2) Sonuclar nereye yazilacak")
    print("  " + kalicilik_metni(kalici).replace("\n", "\n  "))
    kok = kok_sec(kalici)
    if kalici:
        drive_bagla()
    klasorleri_ac(kok)
    print(f"  Klasor: {kok}")

    print("\n3) Kod")
    kod = kodu_getir(dal, hazir_kod, depo)
    kod_dogrula(kod)
    print(f"  Hazir: {kod}")

    if kip == "--yalniz-kurulum":
        print("\nKURULUM BITTI. Hicbir sey kosturulmadi (--yalniz-kurulum).")
        print(f"  Kod    : {kod}")
        print(f"  Sonuclar: {kok}")
        return 0

    if kip == "--kosum":
        ek = [a for a in argumanlar
              if a not in KIPLER and a != "--kalici"
              and not a.startswith(("--dal", "--kod", "--depo"))]
        # --dal main / --kod x bicimindeki AYRI degerleri de ayikla
        for bayrak in ("--dal", "--kod", "--depo"):
            deger = bayrak_degeri(argumanlar, bayrak)
            if deger in ek:
                ek.remove(deger)
        if not _gpu:
            gpu_goster(_gpu)
        print("\n4) Oturum kapanirsa ne olur")
        print(kutu("OTURUM KAPANIRSA", kapanma_metni(kalici),
                   "=" if kalici else "!"))
        print("\n5) Kosum basliyor — ilk kurulum birkac dakika surer")
        rc = kosumu_kostur(kod, kok, ek, kalici=kalici)
        if rc == 0:
            print("\nBITTI. Sonuclar: " + str(kok))
            # Asama 5 kosmadiysa (GPU yok ya da kullanici 1-4 dedi) isi
            # ikiye bolme yolunu BURADA yaziyoruz: kullanicinin gozu tam
            # simdi "sirada ne var" sorusunda.
            if not _gpu or any(a in ("--to", "--only") for a in ek):
                print("\n" + kutu(
                    "GPU'YU YALNIZ GEREKEN ASAMADA KULLANMAK ISTERSEN",
                    calisma_zamani_metni(), "="))
        else:
            print(sorun_metni(
                f"Kosum tamamlanmadi (cikis kodu {rc}).",
                "Yukaridaki [DIKKAT] ve [UYARI] satirlarina bak; sorun orada "
                "duz dille yaziyor. Molekul kutuphanesi eksikse input/ "
                "klasorune koyup tekrar calistir."))
        return rc

    gradio_kur()
    # GPU uyarisini BIR KEZ DAHA, baglantinin hemen ustunde goster: ilk
    # kutunun ustune onlarca satir kurulum ciktisi biniyor ve kullanicinin
    # gozu ekranin ALT ucundaki baglantida oluyor.
    if not _gpu:
        gpu_goster(_gpu)
    # Oturum kapanmasi: kullanici arayuze gecmeden ONCE bilsin. Arayuzde de
    # yaziyor (kosu surerken hatirlatma kutusu), ama orada ancak kosu
    # basladiktan sonra gorunuyor.
    print("\n" + kutu("OTURUM KAPANIRSA", kapanma_metni(kalici),
                      "=" if kalici else "!"))
    arayuzu_baslat(kod, kok)
    return 0


if __name__ == "__main__":
    raise SystemExit(ana(sys.argv[1:]))
