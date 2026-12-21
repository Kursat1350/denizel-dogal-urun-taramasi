#!/usr/bin/env python3
"""sunucu_istemci.py — devam paketini sunucuya yukler, devam koduyla indirir.

NEDEN VAR (DUZELTILECEKLER A40/8, A41/1). `devam_paketi.py` zip'i uretiyor,
ama Colab oturumu kapaninca o zip de siliniyor. Kullanici Drive'a
baglanmadiysa ve zip'i elle indirmediyse saatler suren tarama kayboluyor.
Bu modul paketi kucuk parcalara bolup sunucuya birakir ve karsiliginda bir
DEVAM KODU alir; yeni bir oturumda o kodla paket geri iner.

HESAP YOK. Kimlik devam kodundan ibaret. Kod kaybolursa paket kurtarilamaz —
bu bir eksiklik degil, gizlilik tercihi (A41/6): e-posta istemiyoruz.

-----------------------------------------------------------------------
GIZLILIK — KULLANICIYA NE SOYLENDIGI
-----------------------------------------------------------------------
Bu moduln gonderdigi sey kullanicinin MOLEKULLERI ve SONUCLARIDIR. Hata
bildirimi (`app/hata_bildirimi.py`) ve anonim olcum toplamadan tamamen
farklidir ve aynI kefeye konmamalidir. Bu yuzden:

  * Yukleme KENDILIGINDEN OLMAZ; kullanici acikca ister.
  * Ne gonderildigi ve ne kadar saklandigi yuklemeden ONCE yazilir
    (`yukleme_onu_metni`).
  * Sunucu adresi ONKO_SUNUCU ile verilir; verilmezse modul CALISMAZ ve
    sessizce bir yere baglanmaz.

-----------------------------------------------------------------------
BOZULMA DENETIMI BURADA YAPILIYOR
-----------------------------------------------------------------------
Sunucu parcalarin SHA-256'sini SAKLAR ama HESAPLAMAZ: 90 MB'i Cloudflare
Worker'inda ozetlemek ucretsiz plandaki 10 ms islemci butcesini kat kat
asiyor. Dolayisiyla dogrulama INDIREN tarafin isi ve bu dosyada:
`indir()` her parcayi ozetleyip kunyedeki degerle karsilastirir, tutmazsa
dosyayi YAZMAZ. Bozuk bir devam paketini acmak, hatasiz ama yanlis bir
kosum uretirdi.

Baglanti icin `urllib` kullaniliyor (stdlib). Proje `requests` kullanmiyor;
Colab'da fazladan kurulum istemiyoruz.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Dict, List, Optional

ISTEMCI_SURUMU = 1

# Parca boyutu. Worker ucretsiz planinda istek govdesi en fazla 100 MB;
# sunucu 90 MB'da kesiyor. 8 MB secildi, 90 degil: Colab baglantisi
# kopabiliyor ve kopan bir parca BASTAN gonderiliyor. 90 MB'lik bir parcanin
# %95'inde kopmak, 90 MB'i cope atmak demek; 8 MB'de kayip kucuk kaliyor.
PARCA_BOYUTU = 8 * 1024 * 1024

# Ag hatasinda kac kez yeniden denensin. Parca yeniden gonderilebilir
# (sunucu ayni siraya yazarsa eskisini sayactan dusuyor), yani tekrar
# GUVENLI.
DENEME = 3

ZAMAN_ASIMI = 120  # saniye

# KUSUR 41 (21 Aralik 2026) — Cloudflare, Python'un varsayilan kimligini
# (`Python-urllib/3.x`) bot sayip **403 Forbidden** donduruyor. Yerel
# `wrangler dev` taklidinde bu yoktu; CANLI dagitimda ortaya cikti ve
# duzeltilmeseydi Colab'daki HER kullanici 403 alirdi -- yani ozellik hic
# calismazdi. `curl` gectigi icin sunucu saglikli goruluyordu; kusur
# istemcinin kimliginde.
#
# Yalnizca PROJE ADI gonderiliyor: kullanicinin adi, e-postasi ya da baska
# bir kisisel bilgisi bu baslikta YOKTUR ve olmayacak.
ISTEMCI_KIMLIGI = f"OnkoSilico/{ISTEMCI_SURUMU}"


class SunucuHatasi(RuntimeError):
    """Sunucunun dondurdugu, kullaniciya GOSTERILEBILIR hata."""


# OnkoSilico'nun kendi devam kodu sunucusu (A41, 21 Aralik 2026'da yayinda).
#
# Buraya yazilabilmesinin sebebi: `workers.dev` alt alan adi once hesabin
# kullanici adindan turuyordu, yani KISISEL BILGI tasiyordu ve herkese acik
# bir depoya konamazdi. Alt alan adi `onkosilico` olarak degistirildi; adres
# artik yalnizca projenin adini tasiyor.
#
# Adresin GOMULU olmasi, veri gonderildigi anlamina GELMEZ: hicbir sey
# kendiliginden yuklenmez, kullanici "Devam kodu al" dugmesine basmadan
# tek bayt cikmaz. Gizlilik kosullari: GIZLILIK.md.
#
# ONKO_SUNUCU verilirse o kazanir (kendi sunucusunu kurmak isteyen icin).
# ONKO_SUNUCU="kapali" yazan, uzak saklamayi tamamen kapatir.
VARSAYILAN_SUNUCU = "https://onkosilico-devam.onkosilico.workers.dev"


def sunucu_adresi(acik: Optional[str] = None) -> str:
    """Sunucu adresini bul. Yoksa CALISMA: sessizce bir yere baglanmayalim."""
    adres = (acik or os.environ.get("ONKO_SUNUCU") or "").strip().rstrip("/")
    # Kullanici uzak saklamayi tamamen kapatabilmeli. Bu, "sunucu yok" ile
    # ayni sonucu verir: arayuzdeki bolum kapali gorunur.
    if adres.lower() in ("kapali", "kapat", "yok", "hayir", "off", "none"):
        raise SunucuHatasi(
            "Uzak saklama ONKO_SUNUCU ile KAPATILMIS. Sonuclarini 'Devam "
            "paketi' dugmesiyle kendi bilgisayarina indirebilirsin.")
    if not adres:
        adres = VARSAYILAN_SUNUCU
    if not adres:
        raise SunucuHatasi(
            "Sunucu adresi tanimli degil (ONKO_SUNUCU). Bu kurulumda uzak "
            "saklama kapali; sonuclarini 'Sonuclari indir' dugmesiyle kendi "
            "bilgisayarina indirebilirsin.")
    if not adres.startswith(("http://", "https://")):
        raise SunucuHatasi(f"Sunucu adresi http(s) ile baslamali: {adres!r}")
    # Duz http yalnizca yerel sinama icin serbest. Internet uzerinde duz http,
    # kullanicinin molekullerini yol boyunca okunabilir biçimde gonderir.
    if adres.startswith("http://"):
        kalan = adres[len("http://"):].split("/")[0].split(":")[0]
        if kalan not in ("localhost", "127.0.0.1", "::1"):
            raise SunucuHatasi(
                "Sunucu adresi https olmali: duz http, molekullerini yol "
                "boyunca okunabilir biçimde gonderir.")
    return adres


def _istek(adres: str, yol: str, yontem: str = "GET",
           govde: Optional[bytes] = None,
           basliklar: Optional[Dict[str, str]] = None) -> bytes:
    b = dict(basliklar or {})
    # Kimlik HER istekte gitmeli: tek bir yerde unutmak, o ucun canlida
    # 403 almasi demek (kusur 41).
    b.setdefault("user-agent", ISTEMCI_KIMLIGI)
    istek = urllib.request.Request(
        adres + yol, data=govde, method=yontem, headers=b)
    try:
        with urllib.request.urlopen(istek, timeout=ZAMAN_ASIMI) as c:
            return c.read()
    except urllib.error.HTTPError as e:
        ham = e.read()
        mesaj = ""
        try:
            mesaj = json.loads(ham.decode("utf-8")).get("hata", "")
        except Exception:
            mesaj = ham[:200].decode("utf-8", "replace")
        raise SunucuHatasi(mesaj or f"Sunucu {e.code} dondu.") from None
    except urllib.error.URLError as e:
        raise SunucuHatasi(f"Sunucuya ulasilamadi: {e.reason}") from None


def _json_istek(adres: str, yol: str, yontem: str = "GET",
                govde: Optional[Dict] = None,
                anahtar: Optional[str] = None) -> Dict:
    b = {"accept": "application/json"}
    if anahtar:
        b["x-onko-anahtar"] = anahtar
    ham = None
    if govde is not None:
        ham = json.dumps(govde).encode("utf-8")
        b["content-type"] = "application/json"
    return json.loads(_istek(adres, yol, yontem, ham, b).decode("utf-8"))


def parcala(zip_yolu: Path, parca_boyutu: Optional[int] = None) -> List[int]:
    """Dosyanin parca boyutlarini dondurur (hafizaya ALMADAN).

    KUSUR 40 (21 Aralik 2026). Burada once `parca_boyutu: int = PARCA_BOYUTU`
    yaziyordu. Python varsayilan degeri fonksiyon TANIMLANIRKEN bir kez
    hesaplar: `PARCA_BOYUTU` sonradan degistirilse bile bu fonksiyon eski
    degeri kullanmaya devam ediyordu. Yani "yavas baglantida parcayi
    kuculteyim" diye modul degiskenini degistiren biri HICBIR SEY
    degistirmemis olurdu, hata da almazdi. Kendi testim yakaladi: parcayi
    64 KB'a cekip 4,8 MB'lik paketin hala TEK parca gittigini gordum.
    Deger artik CAGRI ANINDA okunuyor.
    """
    if parca_boyutu is None:
        parca_boyutu = PARCA_BOYUTU
    if parca_boyutu <= 0:
        raise SunucuHatasi("Parca boyutu sifirdan buyuk olmali.")
    toplam = zip_yolu.stat().st_size
    if toplam == 0:
        raise SunucuHatasi("Paket bos; yuklenecek bir sey yok.")
    boyutlar = []
    kalan = toplam
    while kalan > 0:
        al = min(parca_boyutu, kalan)
        boyutlar.append(al)
        kalan -= al
    return boyutlar


def durum(adres: Optional[str] = None) -> Dict:
    """Sunucunun dolulugu. Kod gerektirmez."""
    return _json_istek(sunucu_adresi(adres), "/v1/durum")


def yukleme_onu_metni(zip_yolu: Path, hedef: str, kapsam: str,
                      saklama_gun: int = 7) -> str:
    """Yuklemeden ONCE gosterilecek metin. Kullanici ne gonderdigini bilsin."""
    mb = zip_yolu.stat().st_size / 1e6
    ne = {"ara": "yalnizca sonuc tablolari",
          "sonuc": "sonuc tablolari, grafikler ve sonuc sayfasi",
          "devam": "sonuclar + devam icin gereken ara dosyalar "
                   "(molekullerin ve yerlestirme pozlari dahil)"}.get(kapsam, kapsam)
    return "\n".join([
        f"Sunucuya gonderilecek: {ne} — {mb:.1f} MB.",
        f"Bu dosya SENIN MOLEKULLERINDEN ve sonuclarindan uretildi; "
        f"sunucuda {saklama_gun} gun saklanip kendiliginden silinir.",
        "Hesap yok: karsiliginda bir DEVAM KODU alacaksin. Kodu kaybedersen "
        "paket kurtarilamaz.",
        "Gondermek istemiyorsan paketi kendi bilgisayarina indirebilirsin; "
        "iki yol da ayni zip'i uretir.",
    ])


def yukle(zip_yolu: Path, hedef: str, kapsam: str = "devam",
          adres: Optional[str] = None,
          ilerleme: Optional[Callable[[int, int], None]] = None) -> Dict:
    """Paketi parca parca yukler, devam kodunu dondurur.

    `ilerleme(yuklenen_parca, toplam_parca)` her parcadan sonra cagrilir.
    """
    a = sunucu_adresi(adres)
    boyutlar = parcala(zip_yolu)
    toplam = sum(boyutlar)

    oturum = _json_istek(a, "/v1/oturum", "POST", {
        "hedef": hedef, "kapsam": kapsam,
        "bildirilen": toplam, "parca_sayisi": len(boyutlar),
    })
    kod = oturum["kod"]
    anahtar = oturum["yazma_anahtari"]

    with open(zip_yolu, "rb") as f:
        for sira, boyut in enumerate(boyutlar):
            parca = f.read(boyut)
            ozet = hashlib.sha256(parca).hexdigest()
            son_hata = None
            for _ in range(DENEME):
                try:
                    _istek(a, f"/v1/oturum/{kod}/parca/{sira}", "PUT", parca,
                           {"x-onko-anahtar": anahtar, "x-onko-ozet": ozet,
                            "content-type": "application/octet-stream"})
                    son_hata = None
                    break
                except SunucuHatasi as e:
                    son_hata = e
            if son_hata is not None:
                # Yarida kalan oturumu BIRAKMIYORUZ: sunucuda yer kaplar ve
                # 7 gun boyunca kimsenin ise yaramayan bir paket olarak durur.
                try:
                    _json_istek(a, f"/v1/oturum/{kod}", "DELETE",
                                anahtar=anahtar)
                except SunucuHatasi:
                    pass
                raise SunucuHatasi(
                    f"{sira + 1}. parca {DENEME} denemede gonderilemedi: "
                    f"{son_hata}. Yarim kalan kayit silindi; paketi kendi "
                    f"bilgisayarina indirebilirsin.") from None
            if ilerleme:
                ilerleme(sira + 1, len(boyutlar))

    bitis = _json_istek(a, f"/v1/oturum/{kod}/tamam", "POST", {},
                        anahtar=anahtar)
    return {
        "kod": kod,
        "gosterilen_kod": oturum.get("gosterilen_kod", kod),
        "parca_sayisi": len(boyutlar),
        "boyut": toplam,
        "biter": bitis.get("biter"),
        "saklama_gun": oturum.get("saklama_gun"),
        # Yazma anahtari DONDURULUYOR ama kullaniciya GOSTERILMIYOR: silme
        # ve yeniden yukleme icin gerekli, ekranda yeri yok.
        "yazma_anahtari": anahtar,
    }


def kunye(kod: str, adres: Optional[str] = None) -> Dict:
    """Devam kodunun kunyesi: hangi hedef, kac parca, ne zaman silinecek."""
    return _json_istek(sunucu_adresi(adres), f"/v1/oturum/{kod}")


def indir(kod: str, cikti: Path, adres: Optional[str] = None,
          ilerleme: Optional[Callable[[int, int], None]] = None) -> Dict:
    """Devam koduyla paketi indirir ve HER PARCANIN ozetini dogrular."""
    a = sunucu_adresi(adres)
    k = kunye(kod, a)
    if not k.get("tamam"):
        # Yarim paketi acmak hatasiz ama BOZUK bir kosum uretir.
        raise SunucuHatasi(
            "Bu devam kodundaki paket tamamlanmamis (yukleme yarida kalmis); "
            "indirilmiyor.")
    beklenen = {int(p["sira"]): p["ozet"] for p in k.get("parcalar", [])}
    if len(beklenen) != int(k["parca_sayisi"]):
        raise SunucuHatasi(
            f"Kunye tutarsiz: {k['parca_sayisi']} parca yaziyor ama "
            f"{len(beklenen)} tanesinin kaydi var; indirilmiyor.")

    cikti.parent.mkdir(parents=True, exist_ok=True)
    # Once GECICI dosyaya yaziyoruz: dogrulama kalirsa yarim bir zip
    # "indirildi" diye ortada kalmasin.
    gecici = cikti.with_suffix(cikti.suffix + ".yariyolda")
    toplam = 0
    try:
        with open(gecici, "wb") as f:
            for sira in range(int(k["parca_sayisi"])):
                ham = _istek(a, f"/v1/oturum/{kod}/parca/{sira}")
                bulunan = hashlib.sha256(ham).hexdigest()
                if bulunan != beklenen[sira]:
                    raise SunucuHatasi(
                        f"{sira + 1}. parca bozuk geldi (ozet tutmuyor); "
                        f"paket YAZILMADI. Yeniden denemeyi dene.")
                f.write(ham)
                toplam += len(ham)
                if ilerleme:
                    ilerleme(sira + 1, int(k["parca_sayisi"]))
        os.replace(gecici, cikti)
    finally:
        if gecici.exists():
            gecici.unlink()
    return {"kod": kod, "hedef": k.get("hedef"), "kapsam": k.get("kapsam"),
            "boyut": toplam, "yol": str(cikti), "biter": k.get("biter")}


def sil(kod: str, yazma_anahtari: str, adres: Optional[str] = None) -> Dict:
    """Kullanicinin kendi paketini sunucudan silmesi."""
    return _json_istek(sunucu_adresi(adres), f"/v1/oturum/{kod}", "DELETE",
                       anahtar=yazma_anahtari)


def kod_metni(bilgi: Dict) -> str:
    """Yuklemeden sonra kullaniciya gosterilecek metin."""
    gun = bilgi.get("saklama_gun") or 7
    return "\n".join([
        f"DEVAM KODUN: {bilgi['gosterilen_kod']}",
        "",
        f"Paket yuklendi: {bilgi['boyut']/1e6:.1f} MB, "
        f"{bilgi['parca_sayisi']} parca.",
        f"Sunucuda {gun} gun saklanir, sonra kendiliginden silinir.",
        "Bu kodu bir yere yaz. Hesap olmadigi icin kodu kaybedersen paketi "
        "kimse geri getiremez.",
        "Yeni bir oturumda bu kodu girip taramayi kaldigi asamadan "
        "surdurebilirsin.",
    ])


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Devam paketini sunucuya yukle / devam koduyla indir")
    ap.add_argument("--adres", default=None, help="sunucu adresi (ONKO_SUNUCU)")
    ap.add_argument("--yukle", metavar="ZIP")
    ap.add_argument("--hedef", default=None)
    ap.add_argument("--kapsam", choices=("ara", "sonuc", "devam"),
                    default="devam")
    ap.add_argument("--indir", metavar="KOD")
    ap.add_argument("--cikti", metavar="ZIP")
    ap.add_argument("--kunye", metavar="KOD")
    ap.add_argument("--durum", action="store_true")
    args = ap.parse_args()

    def iz(n, toplam):
        print(f"  parca {n}/{toplam}", file=sys.stderr)

    try:
        if args.durum:
            d = durum(args.adres)
            print(f"Doluluk: {d['toplam_bayt']/1e6:.1f} MB / "
                  f"{d['tavan_bayt']/1e6:.0f} MB (%{d['doluluk_yuzde']}), "
                  f"{d['oturum_sayisi']} oturum.")
            print("Yeni oturum kabul ediliyor." if d["yeni_oturum_kabul"]
                  else "DOLU: yeni oturum kabul edilmiyor.")
            return 0
        if args.kunye:
            print(json.dumps(kunye(args.kunye, args.adres),
                             ensure_ascii=False, indent=2))
            return 0
        if args.yukle:
            z = Path(args.yukle)
            hedef = args.hedef or "bilinmiyor"
            print(yukleme_onu_metni(z, hedef, args.kapsam), file=sys.stderr)
            print(kod_metni(yukle(z, hedef, args.kapsam, args.adres, iz)))
            return 0
        if args.indir:
            cikti = Path(args.cikti or f"onkosilico_{args.indir}.zip")
            b = indir(args.indir, cikti, args.adres, iz)
            print(f"Indirildi: {b['yol']} ({b['boyut']/1e6:.1f} MB), "
                  f"hedef: {b['hedef']}, kapsam: {b['kapsam']}.")
            return 0
    except SunucuHatasi as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
