#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Devam kodu sunucusu: istemci + Worker frenleri.

Kullanım: python tests/test_sunucu.py <kök> <geçici>

NE ÖLÇÜLÜYOR (DUZELTILECEKLER A41 madde 1, A40 madde 8)
-------------------------------------------------------
Bu süit İKİ bölümden oluşuyor:

A. SUNUCUSUZ (her zaman koşar) — istemcinin kendi mantığı:
   1. Sunucu adresi yoksa modül ÇALIŞMAZ; sessizce bir yere bağlanmaz.
   2. İnternet üzerinde düz `http` REDDEDİLİR (molekülleri yol boyunca
      okunabilir biçimde göndermek); yalnızca localhost serbest.
   3. Parçalama aritmetiği: parçaların toplamı dosyanın tam boyutu.
   4. Worker kaynağındaki frenler gerçekten yazılı ve tutarlı
      (tavan < ücretsiz 10 GB, parça < Worker'ın 100 MB istek sınırı).
   5. D1 şemasında molekül/SMILES/skor alanı YOK — yalnızca dizin.
   6. Yükleme öncesi metni ne gönderildiğini ve saklama süresini SÖYLÜYOR.
   7. `sunucu/` içinde gizli değer (jeton, anahtar, hesap kimliği) yok.

B. CANLI (yalnızca yerel Worker açıksa koşar; ONKO_SUNUCU ile verilir) —
   gerçek uçtan uca:
   8. Yükle → indir → BİREBİR AYNI baytlar.
   9. Çok parçalı paket de birebir aynı geliyor.
  10. Tireli/küçük harfli kod kabul ediliyor (kullanıcı elle yazıyor).
  11. Yanlış yazma anahtarıyla silme ve yazma REDDEDİLİYOR.
  12. Eksik parçayla "tamam" demek REDDEDİLİYOR (yarım paket = bozuk zip).
  13. Bildirilen boyuttan fazlasını yüklemek REDDEDİLİYOR (tavanı atlatma).
  14. Bozuk parça indirme tarafında YAKALANIYOR ve dosya YAZILMIYOR.
  15. Oturum tavanını aşan paket REDDEDİLİYOR.
  16. Silme gerçekten siliyor ve sayacı düşürüyor.
  17. İndirilen paket `devam_paketi.paketi_ac` ile GERÇEKTEN açılıyor ve
      aşamalardan devam edilebiliyor (zincirin asıl amacı bu).

B bölümü atlanırsa bu AÇIKÇA yazılır; "geçti" diye gösterilmez.
"""
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

# A46: verilen gecici dizin depo icini gosteriyorsa paket YAZMADAN
# durur. Ayrintisi tests/gecici_dizin.py icinde.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

KOK = Path(sys.argv[1]).resolve()
GECICI = GD.dogrula(sys.argv[2], cagiran="test_sunucu.py")
GECICI.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(KOK / "src"))

import sunucu_istemci as SI          # noqa: E402
import devam_paketi as DP            # noqa: E402

GECEN = KALAN = 0


def ok(ad, kosul, ek=""):
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [GECTI] {ad}")
    else:
        KALAN += 1
        print(f"  [BASARISIZ] {ad}" + (f" -> {ek}" if ek else ""))


def hata_bekle(ad, cagri, parca=""):
    """Çağrı hata vermeli; vermezse başarısız."""
    try:
        cagri()
    except SI.SunucuHatasi as e:
        ok(ad, (parca.lower() in str(e).lower()) if parca else True,
           f"mesaj: {e}")
        return
    except Exception as e:                     # noqa: BLE001
        ok(ad, False, f"yanlis hata turu: {type(e).__name__}: {e}")
        return
    ok(ad, False, "hata vermedi")


# ===========================================================================
print("\n== A1) Sunucu adresi yoksa modul CALISMAZ ==")
# ===========================================================================
def _mesaj(cagri):
    try:
        cagri()
    except SI.SunucuHatasi as e:
        return str(e)
    return ""


_eski = os.environ.pop("ONKO_SUNUCU", None)
# 21 Aralik 2026: adres artik koda gomulu, yani "ONKO_SUNUCU yok" demek
# "sunucu yok" demek DEGIL. Kapatma yolu ONKO_SUNUCU="kapali". Eskiden bu
# denetimler bos ortami kapali sayiyordu; davranis BILEREK degisti, bu
# yuzden denetim de degisti -- silinmedi, kapali hali hala sinaniyor.
os.environ["ONKO_SUNUCU"] = "kapali"
hata_bekle("uzak saklama kapatilinca acik hata",
           lambda: SI.sunucu_adresi(), "KAPATILMIS")
ok("hata metni kullaniciya yol gosteriyor ('indir' secenegi)",
   "indir" in _mesaj(lambda: SI.sunucu_adresi()).lower())
del os.environ["ONKO_SUNUCU"]


print("\n== A2) Internet uzerinde duz http REDDEDILIYOR ==")
ok("https kabul", SI.sunucu_adresi("https://ornek.workers.dev")
   == "https://ornek.workers.dev")
ok("sondaki / atiliyor",
   SI.sunucu_adresi("https://ornek.workers.dev/") == "https://ornek.workers.dev")
hata_bekle("http://ornek.com reddediliyor",
           lambda: SI.sunucu_adresi("http://ornek.com"), "https")
for yerel in ("http://localhost:8787", "http://127.0.0.1:8787"):
    try:
        SI.sunucu_adresi(yerel)
        ok(f"{yerel} serbest (yerel sinama)", True)
    except SI.SunucuHatasi as e:
        ok(f"{yerel} serbest (yerel sinama)", False, str(e))
hata_bekle("sema yoksa reddediliyor",
           lambda: SI.sunucu_adresi("ornek.workers.dev"), "http")

print("\n== A3) Parcalama aritmetigi ==")
p = GECICI / "parca_deneme.bin"
for boyut, pb in ((1, 8), (8, 8), (9, 8), (100, 8), (4_814_987, 8 * 1024 * 1024)):
    p.write_bytes(b"x" * boyut)
    b = SI.parcala(p, pb)
    ok(f"{boyut} bayt / {pb} parca -> toplam dogru", sum(b) == boyut,
       f"{sum(b)} != {boyut}")
    ok(f"{boyut} bayt / {pb} -> hicbir parca sinirdan buyuk degil",
       all(x <= pb for x in b))
    ok(f"{boyut} bayt / {pb} -> bos parca yok", all(x > 0 for x in b))
p.write_bytes(b"")
hata_bekle("bos dosya reddediliyor", lambda: SI.parcala(p), "bos")

# ===========================================================================
print("\n== A4) Worker frenleri kaynakta yazili ve tutarli ==")
# ===========================================================================
W = (KOK / "sunucu" / "src" / "index.js").read_text(encoding="utf-8")


def sabit(ad):
    m = re.search(rf"const {ad} = ([^;]+);", W)
    if not m:
        return None
    ifade = m.group(1).split("//")[0].strip()
    try:
        return eval(ifade, {"__builtins__": {}}, {})   # yalnizca sayi/carpim
    except Exception:                                   # noqa: BLE001
        return None


toplam = sabit("TOPLAM_TAVAN")
oturum = sabit("OTURUM_TAVANI")
parca = sabit("PARCA_TAVANI")
gun = sabit("SAKLAMA_GUN")
ok("TOPLAM_TAVAN tanimli", toplam is not None)
ok("OTURUM_TAVANI tanimli", oturum is not None)
ok("PARCA_TAVANI tanimli", parca is not None)
# Ucretsiz R2 10 GB; R2 ASIMI ENGELLEMIYOR, FATURALANIYOR (Arat 21 Aralik'ta
# panelde harcama uyarisi BULAMADI). Bu yuzden tavan tek frenimiz.
ok("TOPLAM_TAVAN ucretsiz 10 GB'in ALTINDA", toplam < 10 * 1000 * 1000 * 1000,
   str(toplam))
ok("OTURUM_TAVANI toplamdan kucuk", oturum < toplam)
# Worker ucretsiz planinda istek govdesi en fazla 100 MB.
ok("PARCA_TAVANI Worker'in 100 MB istek sinirinin altinda",
   parca < 100 * 1024 * 1024, str(parca))
ok("istemcinin parca boyutu sunucu tavanindan kucuk",
   SI.PARCA_BOYUTU < parca, f"{SI.PARCA_BOYUTU} >= {parca}")
ok("saklama suresi 7 gun (A41/8 karari)", gun == 7, str(gun))
ok("en cok parca x parca tavani, oturum tavanindan buyuk (sinir oturumdur)",
   sabit("EN_COK_PARCA") * parca > oturum)

# --- A55: parca govdesi bellege DEGIL R2'ye akitiliyor mu --------------
# Eskiden govde HER ZAMAN `request.arrayBuffer()` ile bellege okunuyordu.
# PARCA_TAVANI 90 MiB, Worker'in bellek siniri 128 MB: tavana yakin bir
# parca hem govde hem R2 kopyasi olarak bellekte durur ve Worker duser.
#
# OLCULDU (24 Aralik 2026): kendi istemcimiz 8 MiB gonderiyor, yani kusur
# PRATIKTE tetiklenmiyordu. Bu yuzden `is.js`ten farkli olarak
# content-length ZORUNLU KILINMADI -- bu uc CANLI, basliksiz bir istemciyi
# reddetmek calisan bir yolu kirardi. Asagidaki denetimler ikisini birden
# soruyor: akitma VAR mi, ve eski yol YEDEK olarak duruyor mu.
_ix = (KOK / "sunucu" / "src" / "index.js").read_text(encoding="utf-8")
ok("parca govdesi content-length varsa akitiliyor",
   "akitiliyor" in _ix and 'request.headers.get("content-length")' in _ix)
ok("R2'ye yazarken akis kullaniliyor",
   "akitiliyor ? request.body : govde" in _ix)
ok("baslik yoksa ESKI yol yedek duruyor (canli uc kirilmasin)",
   "akitiliyor ? null : await request.arrayBuffer()" in _ix)
ok("boyut akitirken content-length'ten aliniyor",
   "akitiliyor ? _cl : govde.byteLength" in _ix)
# Akitma ancak govde baska bir sey icin gerekmiyorsa guvenli: sunucu
# ozeti KENDI hesaplamiyor, istemciden geleni sakliyor.
ok("parca ozeti ISTEMCIDEN geliyor (sunucu govdeyi ozetlemiyor)",
   "x-onko-ozet" in _ix
   and not re.search(r"digest\([^)]*\b(govde|request\.body)\b", _ix))

print("\n== A5) R2 once, D1 sonra siliniyor (sahipsiz dosya kalmasin) ==")
sil_govde = W[W.index("async function oturum_sil"):]
sil_govde = sil_govde[:sil_govde.index("\n}")]
ok("silmede once PAKET.delete geciyor",
   sil_govde.index("PAKET.delete") < sil_govde.index("DELETE FROM oturum"))
ok("sebebi yorumda yazili", "SAHIPSIZ" in W or "sahipsiz" in W)

print("\n== A6) Sema yalnizca DIZIN tutuyor (molekul/skor yok) ==")
S = (KOK / "sunucu" / "semalar" / "001_kurulum.sql").read_text(encoding="utf-8")
# YORUMLARI AT: semanin aciklamasi "molekul adi, SMILES ya da skor YOKTUR"
# diyor, yani tam da aradigimiz kelimeler ACIKLAMADA geciyor. Ilk yazdigimda
# bunu tek bir replace ile kirpmaya calistim ve iki denetim bosuna kaldi.
# Dogrusu: yalnizca GERCEK SQL satirlarina bakmak.
SQL_SATIR = "\n".join(
    s.split("--")[0] for s in S.splitlines()).lower()
for yasak in ("smiles", "molekul", "skor", "affinity", "ligand", "eposta",
              "email", "ip_adres"):
    ok(f"semada '{yasak}' alani YOK", yasak not in SQL_SATIR, "sema alani")
ok("semada oturum tablosu var", "CREATE TABLE IF NOT EXISTS oturum" in S)
ok("biter sutunu indeksli (her istekte taraniyor)",
   "oturum_biter" in S)

print("\n== A7) sunucu/ icinde gizli deger yok ==")
SIR = re.compile(
    r"(CLOUDFLARE_API_TOKEN\s*=\s*\S|account_id\s*=\s*[\"'][0-9a-f]{20,}"
    r"|[\"'][0-9a-f]{32,}[\"'])")
gizli = []
for f in sorted((KOK / "sunucu").rglob("*")):
    if not f.is_file() or "node_modules" in f.parts:
        continue
    if f.suffix not in (".js", ".toml", ".json", ".sql", ".md"):
        continue
    if SIR.search(f.read_text(encoding="utf-8", errors="replace")):
        gizli.append(f.name)
ok("hicbir dosyada jeton/hesap kimligi yok", not gizli, ", ".join(gizli))
_wt = (KOK / "sunucu" / "wrangler.toml").read_text(encoding="utf-8")
_dbid = re.search(r'database_id\s*=\s*"([^"]*)"', _wt)
# database_id GIZLI DEGILDIR (tek basina erisim vermez) ve dagitim icin
# dolu olmak zorunda. Denetim: ya yer tutucu (dagitilmamis) ya da gecerli
# bir UUID olsun -- bos ya da yarim birakilmis bir kimlik, dagitimda
# anlasilmaz bir hataya donusur.
ok("wrangler.toml'da database_id var",
   _dbid is not None and bool(_dbid.group(1)), "eksik")
ok("database_id ya yer tutucu ya gecerli UUID",
   _dbid is not None and (
       "BURAYA-WRANGLER" in _dbid.group(1)
       or re.fullmatch(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}",
                       _dbid.group(1)) is not None),
   _dbid.group(1) if _dbid else "")

print("\n== A7b) Istemci kimligi (kusur 41) ==")
# Cloudflare, Python'un varsayilan kimligini bot sayip 403 donduruyor.
# Yerel taklitte gorunmez; CANLI dagitimda her istegi dusurur.
ok("istemci kendi kimligini gonderiyor",
   "ISTEMCI_KIMLIGI" in (KOK / "src" / "sunucu_istemci.py").read_text(
       encoding="utf-8"))
ok("kimlik yalnizca proje adi (kisisel bilgi yok)",
   SI.ISTEMCI_KIMLIGI.startswith("OnkoSilico/")
   and "@" not in SI.ISTEMCI_KIMLIGI, SI.ISTEMCI_KIMLIGI)
ok("kimlik tek yerde, her istege ekleniyor",
   'b.setdefault("user-agent", ISTEMCI_KIMLIGI)' in
   (KOK / "src" / "sunucu_istemci.py").read_text(encoding="utf-8"))

print("\n== A8) Yukleme oncesi metni ne gonderildigini SOYLUYOR ==")
z = GECICI / "metin.zip"
z.write_bytes(b"x" * 1_500_000)
m = SI.yukleme_onu_metni(z, "egfr", "devam")
ok("boyut yaziyor", "1.5 MB" in m, m)
ok("'senin molekullerinden' uyarisi var", "MOLEKULLERINDEN" in m.upper())
ok("saklama suresi yaziyor", "7 gun" in m)
ok("hesap olmadigi yaziyor", "hesap yok" in m.lower())
ok("indirme secenegi de hatirlatiliyor", "indirebilirsin" in m)
ok("'devam' kapsaminda pozlarin gittigi yaziyor",
   "poz" in SI.yukleme_onu_metni(z, "egfr", "devam").lower())
ok("'ara' kapsaminda yalnizca tablolar deniyor",
   "tablo" in SI.yukleme_onu_metni(z, "egfr", "ara").lower())

# ===========================================================================
# B. CANLI BOLUM
# ===========================================================================
ADRES = (os.environ.get("ONKO_SUNUCU_TEST") or "").strip().rstrip("/")
CANLI = False
_CANLI_HATA = ""
if ADRES:
    try:
        # Istemcinin KENDI yolundan soruyoruz (kimlik basligi dahil).
        # Duz urlopen ile sorsaydik canlida 403 alirdik ve bolum sessizce
        # atlanirdi -- kusur 41 boyle gizlenmisti.
        CANLI = SI.durum(ADRES).get("surum") == 1
    except Exception as exc:                       # noqa: BLE001
        _CANLI_HATA = f"{type(exc).__name__}: {exc}"
        CANLI = False

if ADRES and not CANLI:
    # ADRES VERILMIS AMA ULASILAMIYOR -> bu bir BASARISIZLIKTIR, atlama
    # degil. Ilk canli kosumda tam bu oldu: Cloudflare 403 donduruyordu,
    # suit "atlandi" deyip gecti ve kusur 41 neredeyse gozden kacti.
    ok("adres verilmisken canli sunucuya ULASILIYOR", False,
       f"{ADRES} yanit vermedi ({_CANLI_HATA})")

if not CANLI:
    # ATLANDIGI ACIKCA YAZILIYOR; "gecti" diye gosterilmiyor.
    print("\n== B) CANLI BOLUM ATLANDI ==")
    print("   Yerel Worker acik degil. Acmak icin:")
    print("     cd sunucu && npm install && npm run sema && npm run yerel")
    print("   sonra: ONKO_SUNUCU_TEST=http://127.0.0.1:8787 ile bu testi kostur.")
    print("   Bu bolum 10 uctan uca denetim ICERIR ve SIMDI OLCULMEDI.")
else:
    print(f"\n== B) CANLI BOLUM: {ADRES} ==")

    def _var_mi(kod):
        """Kod sunucuda hala duruyor mu (silmeyi DOGRULAMAK icin)."""
        try:
            SI.kunye(kod, ADRES)
            return True
        except SI.SunucuHatasi:
            return False

    def paket_yap(boyut):
        yol = GECICI / f"canli_{boyut}.zip"
        with zipfile.ZipFile(yol, "w") as zz:
            zz.writestr("paket.json", json.dumps(
                {"surum": 1, "hedef": "egfr", "kapsam": "devam"}))
            zz.writestr("egfr/results/x.csv", "a,b\n" + "1,2\n" * boyut)
        return yol

    _bas_bayt = SI.durum(ADRES)["toplam_bayt"]

    print("\n-- B8) Yukle -> indir -> birebir ayni --")
    kaynak = paket_yap(500)
    b = SI.yukle(kaynak, "egfr", "devam", ADRES)
    ok("devam kodu 12 hane", len(b["kod"]) == 12, b["kod"])
    ok("gosterilen kod tireli", b["gosterilen_kod"].count("-") == 2)
    geri = GECICI / "geri1.zip"
    SI.indir(b["kod"], geri, ADRES)
    ok("baytlar birebir ayni",
       hashlib.sha256(kaynak.read_bytes()).hexdigest()
       == hashlib.sha256(geri.read_bytes()).hexdigest())
    ok("zip gercekten saglam", zipfile.ZipFile(geri).testzip() is None)

    print("\n-- B9) Cok parcali paket --")
    _eski_pb = SI.PARCA_BOYUTU
    # 8 KB: paketin zip'i sikistigi icin 64 KB ile yalnizca 2 parca cikiyordu
    # ve "cok parcali" denetimi zayif kaliyordu. Burada en az 5-6 parca olusur.
    SI.PARCA_BOYUTU = 8 * 1024
    try:
        kaynak2 = paket_yap(20000)
        b2 = SI.yukle(kaynak2, "egfr", "devam", ADRES)
        ok("birden cok parcaya bolundu", b2["parca_sayisi"] > 3,
           str(b2["parca_sayisi"]))
        geri2 = GECICI / "geri2.zip"
        SI.indir(b2["kod"], geri2, ADRES)
        ok("cok parcali paket birebir ayni",
           hashlib.sha256(kaynak2.read_bytes()).hexdigest()
           == hashlib.sha256(geri2.read_bytes()).hexdigest())
        # TEST KENDI COPUNU TOPLAR. Ilk canli kosumda bu paket silinmeden
        # kaldi (80 KB) ve her kosumda bir tane daha birakacakti. Yerelde
        # zararsiz, CANLI sunucuda faturalanan depolama: suit kendi
        # artigini birakmamali.
        SI.sil(b2["kod"], b2["yazma_anahtari"], ADRES)
        ok("cok parcali deneme paketi sunucudan silindi",
           not _var_mi(b2["kod"]))
    finally:
        SI.PARCA_BOYUTU = _eski_pb

    print("\n-- B10) Kullanicinin elle yazdigi kod --")
    for yazim in (b["gosterilen_kod"], b["gosterilen_kod"].lower(),
                  b["kod"], " " + b["gosterilen_kod"] + " "):
        try:
            k = SI.kunye(yazim.strip(), ADRES)
            ok(f"kabul: {yazim.strip()!r}", k["hedef"] == "egfr")
        except SI.SunucuHatasi as e:
            ok(f"kabul: {yazim.strip()!r}", False, str(e))
    hata_bekle("uydurma kod bulunamiyor",
               lambda: SI.kunye("ZZZZZZZZZZZZ", ADRES), "bulunamadi")
    hata_bekle("kisa kod bicim hatasi veriyor",
               lambda: SI.kunye("ABC", ADRES), "bicim")

    print("\n-- B11) Yanlis yazma anahtari --")
    hata_bekle("yanlis anahtarla silme reddediliyor",
               lambda: SI.sil(b["kod"], "Y" * 32, ADRES), "anahtar")
    ok("dogru anahtar hala calisiyor (kunye duruyor)",
       SI.kunye(b["kod"], ADRES)["tamam"] is True)

    print("\n-- B12/B13) Eksik parca ve bildirilen boyut --")
    kaynak3 = paket_yap(300)
    toplam3 = kaynak3.stat().st_size
    o3 = SI._json_istek(ADRES, "/v1/oturum", "POST",
                        {"hedef": "egfr", "kapsam": "devam",
                         "bildirilen": toplam3, "parca_sayisi": 2})
    hata_bekle(
        "eksik parcayla 'tamam' reddediliyor",
        lambda: SI._json_istek(ADRES, f"/v1/oturum/{o3['kod']}/tamam", "POST",
                               {}, anahtar=o3["yazma_anahtari"]),
        "tamamlanmad")
    buyuk = b"z" * (toplam3 + 10_000)
    hata_bekle(
        "bildirilen boyuttan fazlasi reddediliyor",
        lambda: SI._istek(
            ADRES, f"/v1/oturum/{o3['kod']}/parca/0", "PUT", buyuk,
            {"x-onko-anahtar": o3["yazma_anahtari"],
             "x-onko-ozet": hashlib.sha256(buyuk).hexdigest()}),
        "reddedildi")
    hata_bekle(
        "ozetsiz parca reddediliyor",
        lambda: SI._istek(ADRES, f"/v1/oturum/{o3['kod']}/parca/0", "PUT",
                          b"abc", {"x-onko-anahtar": o3["yazma_anahtari"]}),
        "ozet")
    hata_bekle(
        "yarim oturumdan indirme reddediliyor",
        lambda: SI.indir(o3["kod"], GECICI / "olmaz.zip", ADRES),
        "tamamlanmam")
    ok("yarim indirme dosya BIRAKMADI", not (GECICI / "olmaz.zip").exists())
    SI.sil(o3["kod"], o3["yazma_anahtari"], ADRES)

    print("\n-- B14) Bozuk parca indirirken yakalaniyor --")
    kaynak4 = paket_yap(200)
    icerik4 = kaynak4.read_bytes()
    o4 = SI._json_istek(ADRES, "/v1/oturum", "POST",
                        {"hedef": "egfr", "kapsam": "devam",
                         "bildirilen": len(icerik4), "parca_sayisi": 1})
    # Kasten YANLIS ozet bildiriyoruz: sunucu ozet hesaplamadigi icin kabul
    # eder; yakalamasi gereken INDIREN taraftir.
    SI._istek(ADRES, f"/v1/oturum/{o4['kod']}/parca/0", "PUT", icerik4,
              {"x-onko-anahtar": o4["yazma_anahtari"],
               "x-onko-ozet": "0" * 64})
    SI._json_istek(ADRES, f"/v1/oturum/{o4['kod']}/tamam", "POST", {},
                   anahtar=o4["yazma_anahtari"])
    bozuk = GECICI / "bozuk.zip"
    hata_bekle("ozet tutmayinca indirme duruyor",
               lambda: SI.indir(o4["kod"], bozuk, ADRES), "bozuk")
    ok("bozuk paket DISKE YAZILMADI", not bozuk.exists())
    SI.sil(o4["kod"], o4["yazma_anahtari"], ADRES)

    print("\n-- B15) Oturum tavani --")
    hata_bekle(
        "tavani asan paket reddediliyor",
        lambda: SI._json_istek(ADRES, "/v1/oturum", "POST",
                               {"hedef": "egfr", "kapsam": "devam",
                                "bildirilen": oturum + 1, "parca_sayisi": 1}),
        "ust sinir")
    hata_bekle(
        "cok fazla parca reddediliyor",
        lambda: SI._json_istek(ADRES, "/v1/oturum", "POST",
                               {"hedef": "egfr", "kapsam": "devam",
                                "bildirilen": 1000, "parca_sayisi": 9999}),
        "parca sayisi")
    hata_bekle(
        "gecersiz kapsam reddediliyor",
        lambda: SI._json_istek(ADRES, "/v1/oturum", "POST",
                               {"hedef": "egfr", "kapsam": "hepsi",
                                "bildirilen": 1000, "parca_sayisi": 1}),
        "kapsam")

    print("\n-- B16) Silme gercekten siliyor ve sayaci dusuruyor --")
    once = SI.durum(ADRES)["toplam_bayt"]
    SI.sil(b["kod"], b["yazma_anahtari"], ADRES)
    sonra = SI.durum(ADRES)["toplam_bayt"]
    ok("sayac dustu", sonra < once, f"{once} -> {sonra}")
    ok("sayac eksiye dusmedi", sonra >= 0)
    hata_bekle("silinen kod artik bulunamiyor",
               lambda: SI.kunye(b["kod"], ADRES), "bulunamadi")

    print("\n-- B17) Inen paket GERCEKTEN aciliyor ve devam edilebiliyor --")
    # Zincirin asil amaci bu: kod almak degil, taramayi surdurebilmek.
    alan = GECICI / "yeni_alan"
    alan.mkdir(exist_ok=True)
    gercek = KOK / "egfr"
    if (gercek / "results").is_dir():
        kaynak5 = GECICI / "gercek.zip"
        DP.paket_yap(KOK, "egfr", kaynak5, "devam")
        b5 = SI.yukle(kaynak5, "egfr", "devam", ADRES)
        geri5 = GECICI / "gercek_geri.zip"
        SI.indir(b5["kod"], geri5, ADRES)
        ok("gercek paket birebir ayni",
           hashlib.sha256(kaynak5.read_bytes()).hexdigest()
           == hashlib.sha256(geri5.read_bytes()).hexdigest())
        bilgi = DP.paketi_ac(geri5, alan)
        ok("paket yeni alanda acildi", len(bilgi["yazilan"]) > 50,
           str(len(bilgi["yazilan"])))
        ok("taninmayan dosya atlanmadi (paket temiz)", not bilgi["atlanan"],
           str(bilgi["atlanan"][:3]))
        ok("asamalardan devam edilebiliyor",
           len(bilgi["devam_edilebilir_asamalar"]) >= 2,
           str(bilgi["devam_edilebilir_asamalar"]))
        SI.sil(b5["kod"], b5["yazma_anahtari"], ADRES)
    else:
        ok("gercek EGFR ciktisi yok -> B17 olculemedi", False,
           "egfr/results bulunamadi; bu denetim ATLANMADI, OLCULEMEDI")

# ===========================================================================
# C. ARAYÜZ BAĞLANTISI (A41/1 — 21 Aralık 2026)
#
# Sunucu olmadan da koşar: burada ölçülen şey arayüzün YAPISI ve sunucu
# kapalıyken DAVRANIŞI. Üç tuzak var ve üçü de daha önce bu projede yaşandı:
#   * 21 numaralı kusur: yeni bir kutu `demo.load` zincirine girmezse ilk
#     değeri modül import'unda, yani hiçbir kullanıcı yokken üretilir ve
#     SUNUCUNUN kökünü gösterir -> kullanıcı başkasının devam kodunu görür.
#   * 8/10 numaralı kusur: her olayın ilk girdisi çalışma alanı anahtarı
#     olmalı, yoksa alanlar birbirine karışır.
#   * Rıza: buradan giden şey kullanıcının MOLEKÜLLERİ; ne gönderildiği
#     düğmeden ÖNCE ekranda yazmalı ve yükleme kendiliğinden olmamalı.
# ===========================================================================
    print("\n-- B18) Suit kendi copunu birakmadi --")
    # Canli sunucuda her artik faturalanan depolamadir. Suit sonunda
    # sunucu, suit baslamadan onceki haline donmus olmali.
    son = SI.durum(ADRES)
    ok("suit sonunda deneme paketi kalmadi",
       son["toplam_bayt"] <= _bas_bayt,
       f"basta {_bas_bayt}, sonda {son['toplam_bayt']}")

print("\n== C) Arayuz baglantisi ==")
A = (KOK / "app" / "arayuz.py").read_text(encoding="utf-8")
SN = (KOK / "app" / "sonuclar.py").read_text(encoding="utf-8")

ok("devam kodu bolumu arayuzde var", "Devam kodu" in A)
for tus in ("kodu_al_tus", "kodu_getir_tus", "kodu_sil_tus",
            "kodu_yenile_tus"):
    ok(f"{tus} tanimli ve baglanmis",
       f"{tus} = gr.Button" in A and f"{tus}.click" in A)

print("\n-- C1) demo.load ve alan degisimi zincirlerinde (kusur 21) --")
ok("devam_kodu_durum demo.load zincirinde",
   "acilis.then(devam_kodu_durum" in A)
ok("alan degisiminde de yenileniyor",
   "_olay.then(devam_kodu_durum" in A)
ok("sebebi yorumda yazili (21 numarali kusur)",
   "21 numarali kusur" in A)

print("\n-- C2) Her olayin ilk girdisi alan anahtari (kusur 8/10) --")
for olay in re.findall(r"kodu_\w+_tus\.click\(([^)]*)\)", A, re.S):
    parcalar = [x.strip() for x in olay.replace("\n", " ").split(",")]
    islev = parcalar[0]
    girdi = parcalar[1] if len(parcalar) > 1 else ""
    ok(f"{islev}: ilk girdi alan_durum",
       girdi.startswith("alan_durum") or girdi.startswith("[alan_durum"),
       girdi)
for islev in ("devam_kodu_durum", "tus_devam_kodu_al",
              "tus_devam_kodu_getir", "tus_devam_kodu_sil"):
    m = re.search(rf"(@alanli[^\n]*\n)def {islev}\(", A)
    ok(f"{islev} @alanli ile sarilmis", m is not None)

print("\n-- C3) Riza: ne gonderildigi dugmeden ONCE yaziyor --")
bolum = A[A.index("Devam kodu — paketi sunucuda sakla"):]
bolum = bolum[:bolum.index("kodu_al_tus = gr.Button")]
ok("'Ne gonderiliyor' basligi dugmeden once",
   "Ne gonderiliyor" in bolum)
ok("'kendi molekullerin' acikca yaziyor",
   "molekullerin" in bolum)
ok("yerlestirme pozlarinin da gittigi yaziyor", "poz" in bolum.lower())
ok("hesap olmadigi ve kodun kaybolmasi uyarisi var",
   "Hesap yok" in bolum and "geri" in bolum)
ok("indirme secenegi alternatif olarak hatirlatiliyor",
   "kendi\n                        \"bilgisayarina" in bolum
   or "bilgisayarina indirir" in bolum)
ok("silme geri alinamaz diye yaziyor", "geri alinamaz" in A)

print("\n-- C4) Yukleme KENDILIGINDEN olmuyor --")
# Kendiliginden indirme (oto_indir) bir zamanlayiciya bagli; devam kodu
# yuklemesi ASLA oyle olmamali: kullanicinin molekullerini habersiz
# gondermek, bu projenin butun gizlilik kararlarini bosa cikarirdi.
ok("devam kodu yuklemesi yalnizca .click ile tetikleniyor",
   "tus_devam_kodu_al" in A
   and not re.search(r"\.tick\([^)]*tus_devam_kodu_al", A)
   and not re.search(r"every=[^)]*tus_devam_kodu_al", A))
ok("oto indirme hala AYRI bir islev (karismadi)",
   "oto_indir_yap" in SN and "devam_kodu_al" in SN)

print("\n-- C5) Uzak saklama KAPATILINCA arayuz CALISMAYA devam ediyor --")
sys.path.insert(0, str(KOK / "app"))
_kaydet = os.environ.pop("ONKO_SUNUCU", None)
import sonuclar as SON                       # noqa: E402
# Adres gomulu oldugu icin kapali hali artik ONKO_SUNUCU="kapali" ile
# kuruluyor. Onemli olan sey degismedi: kapaliyken arayuz COKMEMELI ve
# kullaniciya kendi bilgisayarina indirme yolunu GOSTERMELI.
os.environ["ONKO_SUNUCU"] = "kapali"
ok("sunucu_acik_mi() False donuyor", SON.sunucu_acik_mi() is False)
dm = SON.sunucu_durum_metni()
ok("durum metni 'kapali' diyor", "kapali" in dm.lower(), dm[:120])
ok("durum metni indirme secenegini gosteriyor", "indir" in dm.lower())
ok("kod alma cokmuyor, uyari donuyor",
   SON.devam_kodu_al("devam").startswith("⚠️"))
ok("kodla getirme cokmuyor, uyari donuyor",
   SON.devam_kodu_ile_getir("A4KPQWVREK06").startswith("⚠️"))
ok("bos kod uyari donuyor", "yazilmadi" in SON.devam_kodu_ile_getir(""))
ok("kayit yokken silme uyari donuyor",
   SON.devam_kodu_sil().startswith("⚠️"))
ok("onceki kod bilgisi bos (kayit yok)", SON.devam_kodu_bilgisi() == "")
if _kaydet is not None:
    os.environ["ONKO_SUNUCU"] = _kaydet

print("\n-- C6) Yazma anahtari ekranda GOSTERILMIYOR --")
# Anahtar SILME yetkisi tasiyor. Kod paylasilabilir, anahtar paylasilamaz.
ok("kod_metni yazma anahtarini basmiyor",
   "yazma_anahtari" not in SI.kod_metni(
       {"gosterilen_kod": "AAAA-BBBB-CCCC", "boyut": 1, "parca_sayisi": 1,
        "saklama_gun": 7}))
ok("arayuz anahtari hicbir ciktiya koymuyor",
   "yazma_anahtari" not in A)
ok("anahtar alanin KENDI dizininde saklaniyor",
   "DEVAM_KODU_DOSYASI" in SN and "config.PROJECT_ROOT" in SN)
ok("anahtar dosyasi paketin icine GIRMIYOR (alan kokunde, hedef altinda degil)",
   not DP.guvenli_uye_mi(SON.DEVAM_KODU_DOSYASI))

print("\n-- C7) Hedef uyusmazligi INDIRMEDEN once yakalaniyor --")
ind = SN[SN.index("def devam_kodu_ile_getir"):]
ind = ind[:ind.index("\ndef ")]
ok("kunye kontrolu indirmeden once geliyor",
   ind.index("k.get(\"hedef\") != config.HEDEF.anahtar") < ind.index("SI.indir"))
ok("sebebi yazili (yanlis hedefe acmak)", "YANLIS bir kosum" in ind)

# ===========================================================================
# D. GİZLİLİK METNİ KODLA ÇELİŞMİYOR (A41/8-c — 21 Aralık 2026)
#
# Bir gizlilik metninin en kötü hâli yanlış olanıdır: "7 gün saklanır" yazıp
# 30 gün saklamak, hiç metin yazmamaktan kötüdür, çünkü okuyan kişi bakıp
# güvenir. Metindeki her sayı koddaki sabitle AYNI olmak zorunda; biri
# değişip öteki kalırsa bu süit kalır.
# ===========================================================================
print("\n== A8) Varsayilan sunucu adresi (21 Aralik 2026) ==")
# Adres artik koda GOMULU. Gomulu olmasi tehlikeli degil (tek bayt bile
# dugmeye basilmadan cikmiyor) ama adresin KENDISI denetlenmeli: kisisel
# bilgi tasimamali, duz http olmamali ve kullanici kapatabilmeli.
_ortam_eski = os.environ.pop("ONKO_SUNUCU", None)
try:
    ok("ONKO_SUNUCU yokken varsayilan adres kullaniliyor",
       SI.sunucu_adresi() == SI.VARSAYILAN_SUNUCU, SI.sunucu_adresi())
    ok("varsayilan adres https",
       SI.VARSAYILAN_SUNUCU.startswith("https://"), SI.VARSAYILAN_SUNUCU)
    # Alt alan adi once hesabin kullanici adindan turuyordu; adres bu yuzden
    # uzun sure depoya YAZILMADI. Denetim OLUMLU kuruldu: adresin TAM olarak
    # ne olmasi gerektigini soyluyor. Yasak adi yazmak, tam da gizlemek
    # istedigimiz seyi depoya kaydetmek olurdu.
    ok("varsayilan adres BEKLENEN adresin aynisi",
       SI.VARSAYILAN_SUNUCU
       == "https://onkosilico-devam.onkosilico.workers.dev",
       SI.VARSAYILAN_SUNUCU)
    ok("adreste e-posta izi yok", "@" not in SI.VARSAYILAN_SUNUCU)

    for kapatma in ("kapali", "KAPALI", "yok", "off"):
        os.environ["ONKO_SUNUCU"] = kapatma
        try:
            SI.sunucu_adresi()
            ok(f"ONKO_SUNUCU={kapatma} uzak saklamayi kapatiyor", False,
               "kapanmadi")
        except SI.SunucuHatasi:
            ok(f"ONKO_SUNUCU={kapatma} uzak saklamayi kapatiyor", True)

    os.environ["ONKO_SUNUCU"] = "https://baska.ornek"
    ok("ONKO_SUNUCU verilince O kazaniyor",
       SI.sunucu_adresi() == "https://baska.ornek", SI.sunucu_adresi())
finally:
    os.environ.pop("ONKO_SUNUCU", None)
    if _ortam_eski is not None:
        os.environ["ONKO_SUNUCU"] = _ortam_eski

print("\n== D) Gizlilik metni ==")
G = (KOK / "GIZLILIK.md").read_text(encoding="utf-8")
# Metin ~75 sutunda sariliyor, yani aranan ifade SATIR SONUNDAN bolunmus
# olabilir ("şifrelenmiş\ndeğil"). Ilk yazdigimda bunu unuttum ve denetim
# bosuna kaldi: metin dogruydu, arama yanlisti. Bosluklari tekilleştir.
GD = re.sub(r"\s+", " ", G)

print("\n-- D1) Sayilar kodla ayni --")
ok(f"metinde saklama suresi {gun} gun yaziyor", f"{gun} gün" in GD, "bulunamadi")
ok("metinde baska bir saklama suresi YOK",
   not re.search(r"\b(?!%d\b)\d+\s*gün\s+saklan" % gun, GD))
oturum_mb = int(oturum / 1e6)
ok(f"metinde oturum tavani {oturum_mb} MB yaziyor",
   f"{oturum_mb} MB" in GD, "bulunamadi")
ok("sunucu /v1/durum ucunda da ayni sure var",
   f"saklama_gun: SAKLAMA_GUN" in W)

print("\n-- D1b) Metin 'varsayilan kapali' DEMIYOR --")
# Adres koda gomulduğu an, "bu ozellik varsayilan olarak kapalidir" cumlesi
# YANLIS olur. Dogru olan sey: kendiliginden bir sey GONDERILMEDIGI. Metin
# eski cumleye geri donerse bu denetim kalir.
ok("metin 'varsayilan olarak kapali' demiyor",
   "varsayılan olarak kapalı" not in GD,
   "sunucu adresi artik gomulu; bu cumle yanlis")
ok("metin kendiliginden gonderilmedigini soyluyor",
   "Kendiliğinden hiçbir şey gönderilmez" in GD, "eksik")
ok("metin dugmeye basmak gerektigini soyluyor", "düğmesine bas" in GD)

print("\n-- D2) Dusuk haberler GIZLENMEMIS --")
# Bir gizlilik metni yalnizca iyi haberleri sayiyorsa reklamdir.
for konu, aranan in (
        ("sifrelenmemis oldugu", "şifrelenmiş değil"),
        ("isletenin gorebildigi", "teknik olarak"),
        ("ucuncu tarafta (Cloudflare) durdugu", "Cloudflare"),
        ("verinin hangi ulkede oldugunun garanti edilemedigi",
         "hangi ülkede"),
        ("kodu bilenin indirebilecegi", "indirebilir"),
        ("hasta verisi konmamasi gerektigi", "hasta"),
        ("patent oncesi yapilar icin uyari", "patent"),
        ("kod kaybolursa kurtarilamayacagi", "kaybettiysen"),
):
    ok(f"metin {konu} soyluyor", aranan in GD, "eksik")

print("\n-- D3) Kisisel veri yayinlanmamis --")
# Depo herkese acik. Bir kisinin e-posta adresini gizlilik metnine koymak,
# o kisi adina kalici bir gizlilik karari vermektir.
ok("metinde e-posta adresi YOK",
   not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", G),
   re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", G)[:2])
ok("iletisim yolu yine de gosterilmis", "issues" in GD)
ok("e-posta konmama sebebi yazili", "Neden buraya bir e-posta" in GD)

print("\n-- D4) Arayuz metne baglaniyor --")
ok("arayuzde gizlilik adresi sabiti var", "GIZLILIK_ADRESI" in A)
ok("devam kodu bolumunde gosteriliyor", "GIZLILIK_ADRESI})" in A)
ok("arayuz sifrelenmemis oldugunu da yaziyor",
   "sifrelenmis degildir" in A)
ok("arayuz hasta verisi uyarisini da yaziyor", "Hasta verisi" in A)
ok("arayuz saklama suresini yaziyor", f"{gun} gun" in A.replace("7 gün", "7 gun"))

print("\n-- D5) Sunucu kendi kosullarini bildiriyor --")
ok("/v1/durum gizlilik alani donuyor", "gizlilik: {" in W)
ok("sifreli: false acikca yaziyor", "sifreli: false" in W)
ok("gizlilik adresi sunucuda da var", "GIZLILIK_ADRESI" in W)
if CANLI:
    d = SI.durum(ADRES)
    g = d.get("gizlilik") or {}
    ok("canli sunucu gizlilik bilgisini donduruyor", bool(g), str(d)[:120])
    ok("canli sunucudaki saklama suresi metinle ayni",
       int(g.get("saklama_gun", -1)) == gun)
    ok("canli sunucu 'sifreli: false' diyor", g.get("sifreli") is False)
    ok("canli sunucu hesap olmadigini soyluyor", g.get("hesap") == "yok")

if _eski is not None:
    os.environ["ONKO_SUNUCU"] = _eski

print(f"\nGECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
sys.exit(1 if KALAN else 0)
