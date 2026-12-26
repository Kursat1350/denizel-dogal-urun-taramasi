#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ADIM ARALIĞI — A68'in regresyon süiti (25 Aralık 2026).

A68: kullanıcı koşumun hangi adımdan başlayıp hangisinde biteceğini
seçebiliyor ("yalnızca yerleştirme" dahil).

NE SABİTLİYOR — dördü de bozulursa kullanıcı YANLIŞ okur:

  1. **Varsayılan = bugünkü davranış.** Hiçbir şey seçmeyen kullanıcı için
     tek bir değişiklik bile olmuyor: aşama 1'den (devam paketi varsa
     kaldığı yerden) 7'ye. Bu süitin en önemli denetimi.
  2. **İmkânsız seçim koşum BAŞLAMADAN reddedilir.** Sıfırdan "yalnız
     aşama 4" koşmak isteyen biri eskiden aşama 4'te `FileNotFoundError`
     ile çökerdi; artık hiç başlamadan, hangi dosyanın eksik olduğu ve onu
     hangi aşamanın ürettiği yazılarak reddediliyor.
  3. **Koşmayan aşama sessiz kalmaz.** Aralık 7'den önce bitiyorsa sonuç
     sayfası üretilmiyor; bu, ekrana, uyarılara, koşum özetine ve sonuç
     sayfasının künyesine yazılıyor. Kayıt YOKSA satır hiç çıkmıyor:
     olmayan bir kaydı "hepsi koştu" diye okumak güvence uydurmak olurdu.
  4. **Aşama adları ve numaraları TEK KAYNAKTAN** (`sade_adimlar`); ne
     modülde ne sayfada elle yazılı.

Kullanım: python tests/test_adim_araligi.py <proje kökü>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

GECEN, KALAN = 0, 0


def ok(ad: str, kosul: bool, ek: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {ad}" + (f"  -- {ek}" if ek else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {ad}" + (f"  -- {ek}" if ek else ""))


def baslik(s: str) -> None:
    print("\n" + "-" * 70)
    print(f"  {s}")
    print("-" * 70)


PROJE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
sys.path.insert(0, str(PROJE / "src"))

import adim_araligi as AA        # noqa: E402
import devam_paketi as D         # noqa: E402
import sade_adimlar as SA        # noqa: E402

K_AA = (PROJE / "src" / "adim_araligi.py").read_text(encoding="utf-8")
K_ISCI = (PROJE / "src" / "is_isci.py").read_text(encoding="utf-8")
K_A7 = (PROJE / "src" / "07_yayinla.py").read_text(encoding="utf-8")
K_HTML = (PROJE / "docs" / "hesapla.html").read_text(encoding="utf-8")
K_JS = (PROJE / "docs" / "hesapla.js").read_text(encoding="utf-8")
K_BICIM = (PROJE / "sunucu" / "IS_BICIMI.md").read_text(encoding="utf-8")
JSON_YOL = PROJE / "docs" / "hesapla-hedefler.json"

print("=" * 70)
print("  ADIM ARALIGI (A68) — nereden baslasin, nerede bitsin")
print("=" * 70)

# ===========================================================================
baslik("1) VARSAYILAN = BUGUNKU DAVRANIS (suitin en onemli denetimi)")
V = AA.varsayilan()
ok("varsayilan baslangic KENDILIGINDEN (None)", V["basla"] is None,
   "bir sayi olsaydi herkes elle secim yapmis sayilirdi")
ok("varsayilan bitis SON asama", V["bitir"] == AA.son_asama(),
   f"bitir={V['bitir']}")
ok("varsayilan_mi(None) dogru", AA.varsayilan_mi(None) is True)
ok("varsayilanda 'kapali ozeti' BOS", AA.kapali_ozeti(None) == [],
   "varsayilan kosum hicbir uyari uretmiyor")
ok("varsayilanda bayrak URETILMIYOR", AA.bayraklar(None) == [])
ok("alan HIC yoksa varsayilan", AA.dogrula(None) == V)
ok("bos nesne de varsayilan", AA.dogrula({}) == V)
_bastan = AA.baslangici_coz(None, [])
ok("devam paketi yokken ilk asamadan", _bastan[0] == AA.ilk_asama())
_devam = AA.baslangici_coz(None, [1, 2, 3])
ok("devam paketi varken EN ILERI asamadan", _devam[0] == 3,
   "bugunku davranis: paket neredeyse oradan")
ok("sebep kayda giriyor", "kendiliginden" in _devam[1])

# ===========================================================================
baslik("2) ASAMA 0 ARALIGIN DISINDA (kurulum her kosumda kosar)")
ok("ilk secilebilir asama 1", AA.ilk_asama() == 1)
ok("asama 0 secenek listesinde YOK",
   all(a["no"] >= 1 for a in AA.kayit()["adimlar"]))
_u = []
AA.dogrula({"basla": 0}, _u)
ok("basla=0 reddediliyor", bool(_u) and "0 olamaz" in _u[0])
ok("sebebi yaziliyor (kurulum)", any("kurulum" in x for x in _u))
ok("kayitta kurulum notu var", "Aşama 0" in AA.kayit()["kurulum_notu"])

# ===========================================================================
baslik("3) IZIN LISTESI — bozuk deger SESSIZCE ATILMIYOR")
for _ham, _ad in [({"basla": 9}, "sinir ustu"),
                  ({"bitir": 0}, "sinir alti"),
                  ({"basla": "4"}, "metin"),
                  ({"basla": True}, "mantiksal (bool da int'tir)"),
                  ({"basla": 1.5}, "ondalik")]:
    _u = []
    _s = AA.dogrula(_ham, _u)
    ok(f"{_ad} reddedildi ve varsayilana dusuldu", _s == V and len(_u) == 1,
       (_u[0][:60] if _u else "UYARI YAZILMADI"))
_u = []
AA.dogrula({"baslangic": 4}, _u)
ok("taninmayan ALAN uyariya yaziliyor",
   bool(_u) and "TANINMADI" in _u[0], "sessizce atilmiyor")
try:
    AA.dogrula("4-7")
    ok("nesne olmayan alan ValueError atiyor", False)
except ValueError as _e:
    ok("nesne olmayan alan ValueError atiyor", True, str(_e)[:50])

_u = []
_ters = AA.dogrula({"basla": 5, "bitir": 3}, _u)
ok("ters aralik varsayilana dusuyor", _ters == V)
ok("ters aralik SEBEBIYLE yaziliyor",
   bool(_u) and "bitis baslangictan kucuk olamaz" in _u[0])

_u = []
ok("gecerli aralik oldugu gibi aliniyor",
   AA.dogrula({"basla": 4, "bitir": 4}, _u) == {"basla": 4, "bitir": 4}
   and _u == [])
ok("yalniz bitis de gecerli",
   AA.dogrula({"bitir": 3}) == {"basla": None, "bitir": 3})

# ===========================================================================
baslik("4) IMKANSIZ SECIM KOSUM BASLAMADAN REDDEDILIYOR")
ok("her asamanin zorunlu girdisi tek kaynaktan",
   "devam_paketi" in K_AA and "ASAMA_GIRDILERI" in K_AA,
   "tabloyu elle kopyalamiyor")
ok("asama 4'un girdisi tabloda",
   4 in D.ASAMA_GIRDILERI and D.ASAMA_GIRDILERI[4])
ok("asama 4'un girdisini asama 3 uretiyor",
   AA.ureten_asama(D.ASAMA_GIRDILERI[4][0]) == 3,
   "ureten asama TABLODAN cikariliyor, elle eslenmiyor")
_bos = PROJE / "tests" / "__yok_boyle_bir_kok__"
_eksik = AA.eksik_girdiler(4, _bos, "egfr")
ok("bos agacta asama 4'un girdisi EKSIK gorunuyor", len(_eksik) == 1)
ok("eksik girdi, ureten asamayi da soyluyor",
   bool(_eksik) and _eksik[0]["ureten"] == 3)
ok("isci ELLE secimde eksik girdiyi DENETLIYOR",
   "AA.eksik_girdiler(baslanacak, isci.kok, hedef)" in K_ISCI)
ok("isci tarama BASLAMADAN hata atiyor",
   "TARAMA HIC BASLAMADI" in K_ISCI,
   "eskiden asama 4'te FileNotFoundError ile cokerdi")
ok("yalnizca kurulumun kostugu DURUSTCE yaziliyor",
   "yalnizca kurulum asamasi" in K_ISCI,
   "kurulum, devam paketini acabilmek icin asama 0'da kosmak zorunda")
ok("hata hangi dosyanin eksik oldugunu yaziyor",
   "zorunlu \" \n                \"girdisi" in K_ISCI
   or "zorunlu " in K_ISCI and "asama {ureten} uretir" in K_ISCI)
ok("denetim yalnizca ELLE secimde (kendiliginden zaten diske bakiyor)",
   'if aralik.get("basla") is not None:' in K_ISCI)

# ===========================================================================
baslik("5) KOSMAYAN ASAMA SESSIZ KALMIYOR")
_oz = AA.kapali_ozeti({"basla": 4, "bitir": 4})
ok("atlanan asamalar tek tek sayiliyor",
   any("aşama 1, 2, 3 bu koşumda" in x for x in _oz))
ok("'o cikti onceki kosumdan geldi' deniyor",
   any("önceki bir koşumdan" in x for x in _oz),
   "bu kosum onlari uretmedi ve denetlemedi")
ok("durdugu yer yaziliyor", any("DURDURULDU" in x for x in _oz))
ok("SONUC SAYFASI uretilmedigi yaziliyor",
   any("Sonuç sayfası ÜRETİLMEDİ" in x for x in _oz))
ok("siralama yapilmadigi yaziliyor",
   any("sıralaması YAPILMADI" in x for x in _oz))
_oz7 = AA.kapali_ozeti({"basla": None, "bitir": 7})
ok("tam aralik hicbir sey demiyor", _oz7 == [])
_oz6 = AA.kapali_ozeti({"basla": None, "bitir": 6})
ok("6'da biten kosum 'sonuc sayfasi yok' diyor",
   any("Sonuç sayfası ÜRETİLMEDİ" in x for x in _oz6))
ok("6'da biten kosum 'siralanmadi' DEMIYOR",
   not any("sıralaması YAPILMADI" in x for x in _oz6),
   "asama 6 kostu: siralama YAPILDI")
ok("isci ozeti ekrana yaziyor", "BUTUN ASAMALARI KOSTURMUYOR" in K_ISCI)
ok("isci ozeti kullanicinin uyarilarina da yaziyor",
   "isci.uyarilar.append(_satir)" in K_ISCI)
ok("kosum ozetinde aralik var", '"adim_araligi": d.get("adim_araligi")' in K_ISCI)
ok("kosum ozetinde GERCEKTEN kosan asamalar var",
   '"kosan_asamalar"' in K_ISCI,
   "iddia degil: sure kaydindan cikariliyor")

ok("bos aralikta 'durduruldu' DEMIYOR",
   AA.bos_aralik_notu(4, 3) is not None
   and "DURDURULDU" not in AA.bos_aralik_notu(4, 3),
   "OLCULDU ve duzeltildi: asama 3 kosmadigi halde 'asama 3 sonunda "
   "durduruldu' yaziyordu")
ok("bos aralik 'HICBIR ASAMA KOSMADI' diyor",
   "HİÇBİR AŞAMA KOŞMADI" in (AA.bos_aralik_notu(4, 3) or ""))
ok("bos aralik, elindeki sonucun ONCEKI kosumdan oldugunu soyluyor",
   "önceki koşumun" in (AA.bos_aralik_notu(4, 3) or ""))
ok("dolu aralikta bos notu CIKMIYOR", AA.bos_aralik_notu(4, 7) is None)
ok("isci bos araligi ayri ele aliyor",
   "AA.bos_aralik_notu(baslanacak, bitis)" in K_ISCI)
ok("bos aralikta yanlis ozet BASILMIYOR",
   "if not AA.varsayilan_mi(aralik) and not _bos:" in K_ISCI)
ok("bos aralikta '4-3 ile sinirli' YAZILMIYOR",
   "bu aralikta koscak asama yok" in K_ISCI)
# A72/2: cumle `T()` ile sarilinca "buradan bilemiyoruz" iki satira
# bolundu. Denetimin niyeti "sayfa guvence VERMIYOR, olasiligi soyluyor";
# anahtar o cumlenin kimligi, satir kirilimi degil.
ok("sayfa bu olasiligi soyluyor, guvence VERMIYOR",
   '"adim.kendiliginden-erken-bitis"' in K_JS
   and "HİÇBİR adım " in K_JS and "bilemiyoruz" in K_JS,
   "sayfa devam paketini goremez: o sunucuda, sifreli")

# ===========================================================================
baslik("6) DONGU ARALIGA UYUYOR")
ok("baslangictan onceki asamalar atlaniyor", "if no < baslanacak:" in K_ISCI)
ok("bitisten sonraki asamalar KOSMUYOR", "if no > bitis:" in K_ISCI)
ok("atlama sebebi ELLE/DEVAM diye ayriliyor",
   "kullanici bu asamadan baslatti" in K_ISCI
   and "devam paketinde zaten bitmis" in K_ISCI,
   "'kullanici secti' ile 'zaten bitmisti' ayni sey degil")
ok("kosacak_asamalar araligi veriyor",
   AA.kosacak_asamalar(4, 4) == [4]
   and AA.kosacak_asamalar(1, 7) == [1, 2, 3, 4, 5, 6, 7])

# ===========================================================================
baslik("7) ASAMA ADLARI TEK KAYNAKTAN")
ok("modul sade_adimlar'i okuyor", "import sade_adimlar as SA" in K_AA)
_adlar = {a["no"]: a["ad"] for a in AA.kayit()["adimlar"]}
ok("adlar SADE_ADIMLAR ile birebir",
   all(_adlar[n] == SA.SADE_ADIMLAR[n][0] for n in _adlar))
ok("kisa adlar KISA_ADLAR ile birebir",
   all(a["kisa"] == SA.KISA_ADLAR[a["no"]] for a in AA.kayit()["adimlar"]))
ok("asama sayisi SADE_ADIMLAR'dan",
   len(AA.kayit()["adimlar"]) == len(SA.SADE_ADIMLAR) - 1,
   "0 disarida")
for _n, (_ad, _) in SA.SADE_ADIMLAR.items():
    ok(f"asama {_n} adi ('{_ad[:22]}') modulde ELLE yazili degil",
       _ad not in K_AA)
for _n, _kisa in SA.KISA_ADLAR.items():
    ok(f"asama {_n} kisa adi ('{_kisa}') modulde ELLE yazili degil",
       f'"{_kisa}"' not in K_AA,
       "asama adina gore dallanmak, ad degisince sessizce bozulur")

# ===========================================================================
baslik("8) SAYFA — gelismis bolumde, varsayilan kapali (A33)")
ok("alan GELISMIS bolumun icinde",
   K_HTML.index('id="adim-alani"') > K_HTML.index('id="gelismis-testler"')
   and K_HTML.index('id="adim-alani"')
   < K_HTML.index("</details>", K_HTML.index('id="gelismis-testler"')))
ok("bolum varsayilan KAPALI (details'te open yok)",
   '<details id="gelismis-testler">' in K_HTML)
ok("baslangic ve bitis secicileri var",
   'id="adim-basla"' in K_HTML and 'id="adim-bitir"' in K_HTML)
ok("secenekler HTML'e elle yazilmamis",
   "Hedefe yerleştirme" not in K_HTML,
   "liste kayittan kuruluyor")
ok("kayit yoksa alan HIC gorunmuyor",
   'alan.classList.add("gizli")' in K_JS)
ok("varsayilan 'kendiliginden' secenegi var",
   "Kendiliğinden (önerilen)" in K_JS)
ok("alan kendi kirmizi uyarisini tasiyor", 'id="adim-uyari"' in K_HTML)
ok("uyari metinleri DOM dugumu ile yaziliyor",
   "pr.textContent" in K_JS and "innerHTML" not in K_JS)
ok("rozet adim araligini da sayiyor", "adim_kaydi.varsayilan || {}" in K_JS)
ok("ise gonderilen alan istege bagli",
   "...(adim_secimi ? { adim_araligi: adim_secimi } : {})" in K_JS)
ok("eski sayfa alani HIC gondermiyor",
   "if (!adim_kaydi) return null;" in K_JS)

# ===========================================================================
baslik("9) 'NE OLACAK?' KUTUSU ARALIGA UYUYOR")
ok("elle baslangic kutuda yaziyor", "adımından başlayacak" in K_JS)
ok("erken bitis kutuda yaziyor", "adımından sonra duracak" in K_JS)
ok("sonuc sayfasi uretilmeyecegi kutuda",
   "Sonuç sayfası üretilmeyecek" in K_JS)
ok("UYGULANACAK aralik anlatiliyor, secilen degil",
   "function adim_uygulanacak()" in K_JS
   and "const a_secim = adim_uygulanacak();" in K_JS,
   "ters aralik yok sayilacaksa kutu 'kosmayacak' DEMEMELI")
# A72/2: cumle `T()` ile sarildi, "adımını kapsamıyor" iki satira
# bolundu. Denetimin niyeti "aralik disinda kalan adim icin AYRI bir
# cumle var"; anahtar o cumlenin kimligi, satir kirilimi degil.
ok("sure tahmini araliga gore",
   '"sure.aralik-disi"' in K_JS and "seçtiğin aralık" in K_JS
   and "kapsamıyor" in K_JS)
ok("yerlestirme disinda SAYI UYDURULMUYOR",
   "süresi hiç ölçülmedi, bu yüzden sayı " in K_JS,
   "oteki adimlarin suresi olculmedi")
ok("sure cumlesi de UYGULANACAK araligi kullaniyor",
   "const _a = adim_uygulanacak();" in K_JS)

# ===========================================================================
baslik("10) KAYIT docs/hesapla-hedefler.json ICINDE")
_kayit = json.loads(JSON_YOL.read_text(encoding="utf-8")).get("adim_araligi")
ok("kayit uretilmis", isinstance(_kayit, dict) and bool(_kayit))
ok("ilk/son kayitta", _kayit.get("ilk") == 1 and _kayit.get("son") == 7)
ok("varsayilan kayitta ve 'kendiliginden'",
   _kayit.get("varsayilan", {}).get("basla") is None)
ok("yedi adim kayitta", len(_kayit.get("adimlar") or []) == 7)
ok("elle secimin sinirlari kayitta",
   "hiç başlamadan" in (_kayit.get("elle_notu") or ""))
ok("ureteci kaydi yaziyor",
   '"adim_araligi": AA.kayit()' in
   (PROJE / "src" / "hesapla_hedef_listesi.py").read_text(encoding="utf-8"))

# ===========================================================================
baslik("11) SONUC SAYFASI (asama 7) KUNYESI")
ok("kunyede 'kosmayan adimlar' satiri var",
   '("Bu koşumda koşmayan adımlar", _adim_araligi_metni(k))' in K_A7)
ok("kayit YOKSA satir hic cikmiyor",
   "if not isinstance(kayit, dict) or not kayit:\n        return None" in K_A7,
   "olmayan kaydi 'hepsi kostu' diye okumuyoruz")
ok("kayit varsa ve hepsi kostuysa oyle yaziyor",
   "bu koşum bütün adımları baştan sona koştu" in K_A7)
ok("asama 7 kaydi ozet okuyucusuyla okuyor",
   'C.read_summary("adim_araligi")' in K_A7)
ok("isci kaydi kosum agacina yaziyor",
   "adim_araligi_summary.json" in K_ISCI)
ok("kayit yazilamazsa kosum DUSMUYOR ama sessiz de kalmiyor",
   "adim araligi kaydi yazilamadi" in K_ISCI)

# ===========================================================================
baslik("12) IS BICIMI BELGESI")
ok("`adim_araligi` alani semada", "adim_araligi: {...}|yok" in K_BICIM)
ok("alanin kendi bolumu var", "`adim_araligi`, A68" in K_BICIM)
ok("izin listesi belgede", "`basla`" in K_BICIM and "`bitir`" in K_BICIM)
ok("asama 0'in her zaman kostugu belgede",
   "Aşama 0 her koşumda koşar" in K_BICIM)
ok("koşum BASLAMADAN reddedildigi belgede",
   "BAŞLAMADAN reddedilir" in K_BICIM)
ok("eski coku's belgede (FileNotFoundError)",
   "FileNotFoundError" in K_BICIM)
ok("surumun neden artmadigi yazili",
   K_BICIM.count("Sürüm neden artmadı") >= 2,
   "A69 ve A68 icin ayri ayri")

# ===========================================================================
print("\n" + "=" * 70)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("  SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
