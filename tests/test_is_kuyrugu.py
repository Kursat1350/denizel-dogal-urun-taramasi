#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A43 is kuyrugu: sunucu + tarayici sifrelemesi + Python sifrelemesi.

Kullanim: python tests/test_is_kuyrugu.py <kok> <gecici>

NE OLCULUYOR
  1. Worker (sunucu/src/is.js) ve tarayici modulleri (docs/hesapla-*.js)
     birbirine karsi, gercek SQL'e karsi (Node'un dahili SQLite'i):
     `sunucu/test/is_kuyrugu.test.mjs`, 80+ denetim.
  2. Python <-> tarayici sifreleme UYUMU, IKI YONLU: tarayicinin sifreledigini
     Python cozer, Python'un sifreledigini tarayici cozer, ayni anahtardan
     ayni yetki belirteclerini turetirler.
  3. Statik: CORS izin listesi dar mi, sayfa disaridan kod yukluyor mu,
     anahtar sunucuya giden bir govdeye giriyor mu.

NE OLCULMUYOR (acikca): gercek Cloudflare (D1/R2 davranisi, ucretsiz plan
islemci butcesi, gercek ag), gercek tarayici, Colab. Worker bu oturumda
DAGITILMADI.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

KOK = Path(sys.argv[1]).resolve()
GECICI = GD.dogrula(sys.argv[2], cagiran="test_is_kuyrugu.py")
GECICI.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(KOK / "src"))

GECEN = KALAN = 0


def ok(ad, kosul, ek=""):
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [GECTI] {ad}")
    else:
        KALAN += 1
        print(f"  [KALDI] {ad}  {ek}")


def oku(yol):
    return (KOK / yol).read_text(encoding="utf-8")


print("A) Statik denetimler")
idx, isjs = oku("sunucu/src/index.js"), oku("sunucu/src/is.js")
ok("CORS: joker (*) YOK", '"access-control-allow-origin", "*"' not in idx
   and "allow-origin: *" not in idx.lower())
m = re.search(r"IZINLI_KOKENLER = \[(.*?)\]", idx, re.S)
kokenler = re.findall(r'"([^"]+)"', m.group(1)) if m else []
ok("CORS izin listesi yalniz sitenin kendi adresleri",
   kokenler == ["https://onkosilico.me", "https://www.onkosilico.me"], str(kokenler))
ok("is.js sifre anahtarini ISTEMEZ: 'anahtar' alani okunmuyor",
   not re.search(r"g\.anahtar|g\.key|g\.sifre", isjs))
ok("is.js yalnizca belirtecin OZETINI saklar (ham belirtec D1'e yazilmaz)",
   "ozetle(yaz)" in isjs and "ozetle(isci)" in isjs)
ist = oku("docs/hesapla-istemci.js")
govdeler = re.findall(r"JSON\.stringify\(\{([^}]*)\}\)", ist)
ok("istemci sunucuya giden JSON govdelerinde ANAHTAR yok",
   govdeler and all("anahtar" not in g for g in govdeler), str(govdeler))
ok("istemci anahtari URL'ye koymuyor",
   not re.search(r"/v1/is/\$\{[^}]*anahtar", ist))
sema = oku("sunucu/semalar/002_is_kuyrugu.sql")
tablo = sema.split("CREATE TABLE IF NOT EXISTS is_kaydi", 1)[1].split(");", 1)[0]
ok("D1 is_kaydi: hedef/smiles/skor/molekul sutunu YOK",
   not re.search(r"\b(hedef|smiles|skor|molekul|ligand)\b", tablo, re.I), tablo[:80])
ok("wrangler.toml'da yeni gizli deger yok",
   not re.search(r"(token|secret|api[_-]?key)\s*=", oku("sunucu/wrangler.toml"), re.I))

print("B) Python sifreleme")
try:
    import is_sifre as P
    import os
    a = os.urandom(32)
    x = P.sifrele(a, "girdi", "Çapraz ğü".encode())
    ok("Python gidis-donus", P.coz(a, "girdi", x).decode() == "Çapraz ğü")
    for ad, f in (("yanlis AAD", lambda: P.coz(a, "sonuc", x)),
                  ("yanlis anahtar", lambda: P.coz(os.urandom(32), "girdi", x)),
                  ("bozulmus bayt", lambda: P.coz(a, "girdi", x[:20] + bytes([x[20] ^ 1]) + x[21:]))):
        try:
            f(); ok(f"Python {ad} REDDEDILIR", False)
        except ValueError as e:
            ok(f"Python {ad} REDDEDILIR", "Cozulemedi" in str(e))
    b32 = P.base32_kodla(a)
    ok("Python base32 gidis-donus", P.base32_coz(b32) == a and len(b32) == 52)
    kod, anahtar = P.eslestirme_coz("abcd-efgh-jkmn." + "-".join(b32[i:i + 4] for i in range(0, 52, 4)))
    ok("Python eslestirme_coz", kod == "ABCDEFGHJKMN" and anahtar == a)
    PY_OK = True
except Exception as e:  # noqa: BLE001
    ok("Python sifreleme kullanilabilir ('cryptography' kurulu mu?)", False, repr(e))
    PY_OK = False

print("C) Worker + tarayici modulleri (Node)")
node = shutil.which("node")
NODE_OK = False
if not node:
    print("  [ATLANDI] node bulunamadi: Worker ve tarayici testi KOSMADI "
          "(bu 'gecti' DEGILDIR)")
else:
    mjs = KOK / "sunucu/test/is_kuyrugu.test.mjs"
    r = subprocess.run([node, "--no-warnings", str(mjs)], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    son = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    m = re.search(r"(\d+) denetim, (\d+) basarisiz", son)
    ok("Node testi bitti (son satir okunabildi)", bool(m), (r.stderr or r.stdout)[-400:])
    if m:
        ok(f"Node testi: {m.group(1)} denetimin hepsi gecti",
           r.returncode == 0 and m.group(2) == "0" and int(m.group(1)) >= 80,
           "\n".join(l for l in r.stdout.splitlines() if "[HATA]" in l)[:600])
        NODE_OK = True

print("D) Python <-> tarayici uyumu (iki yonlu)")
if not (node and PY_OK and NODE_OK):
    print("  [ATLANDI] Node ya da Python sifreleme yok: uyum KOSMADI")
else:
    mjs = str(KOK / "sunucu/test/is_kuyrugu.test.mjs")
    f1, f2 = GECICI / "tarayicidan.json", GECICI / "python_dan.json"
    r = subprocess.run([node, "--no-warnings", mjs, "--uret", str(f1)], capture_output=True, text=True, encoding="utf-8")
    ok("tarayici modulu Python icin ornek uretti", r.returncode == 0 and f1.exists(), r.stderr[-300:])
    o = json.loads(f1.read_text(encoding="utf-8"))
    anahtar = P.base32_coz(o["anahtar_b32"])
    ok("TARAYICININ sifreledigini PYTHON cozdu",
       P.coz(anahtar, o["ad"], bytes.fromhex(o["sifreli_hex"])).decode() == o["duz"])
    yaz, isci = P.belirtecler(anahtar)
    ok("Python ayni anahtardan AYNI yetki belirteclerini turetti",
       yaz == o["yaz_tok"] and isci == o["isci_tok"])
    duz = "Python'dan tarayiciya: CCO çğış"
    f2.write_text(json.dumps({
        "anahtar_b32": o["anahtar_b32"], "ad": "ozet", "duz": duz,
        "sifreli_hex": P.sifrele(anahtar, "ozet", duz.encode()).hex(),
        "yaz_tok": yaz, "isci_tok": isci}), encoding="utf-8")
    r = subprocess.run([node, "--no-warnings", mjs, "--oku", str(f2)], capture_output=True, text=True, encoding="utf-8")
    ok("PYTHON'un sifreledigini TARAYICI modulu cozdu",
       r.returncode == 0 and "0 basarisiz" in r.stdout, (r.stdout + r.stderr)[-400:])

print("A2) Site sayfasi (hesapla.html / hesapla.js)")
html, hjs = oku("docs/hesapla.html"), oku("docs/hesapla.js")
ok("sayfa: dis kaynaktan betik/CDN yok",
   not re.search(r'<script[^>]+src="https?://', html)
   and "<script>" not in html)
ok("sayfa: CSP var ve script-src 'self'",
   "Content-Security-Policy" in html and "script-src 'self'" in html)
ok("sayfa: CSP connect-src yalniz sunucu + yerel",
   re.search(r"connect-src 'self' https://onkosilico-devam\.onkosilico\.workers\.dev http://127", html) is not None)
# ONIZLEME METNI DOGRU MU: isci artik yazildi, ama HIC uctan uca
# denenmedi. Sayfa ikisini de soylemek zorunda; "isci yok" demesi artik
# YANLIS olurdu, "her sey hazir" demesi de yanlis olurdu.
# 24 Aralik 2026: arac uctan uca BIR KEZ kostu. "Hic denenmedi" artik
# dogru degil, ama "hazir" da degil. Uyari KALDIRILMADI; dogrulandi.
# Denetim de ona gore: kart duruyor mu, ve hem OLCULENI hem
# OLCULMEYENI soyluyor mu.
ok("sayfa: yenilik/olgunluk uyarisi KARTI duruyor",
   'id="onizleme"' in html and "onizleme" in html)
ok("sayfa: 'isci henuz yazilmadi' DEMIYOR (yazildi)",
   "işçi henüz yazılmadı" not in html and "Colab işçisi henüz yazılmadı" not in html)
ok("sayfa: uctan uca KOSTUGUNU yaziyor (olculen)",
   "bir kez çalıştı" in html and "32 dakika" in html)
ok("sayfa: NEYIN hala denenmedigini tek tek yaziyor",
   "denenmedi" in html
   and "Yarıda kesilip devam etme denenmedi" in html
   and "GNINA açık koşum denenmedi" in html
   and "Yüzlerce moleküllük bir koşum hiç denenmedi" in html)
ok("sayfa: olculen kosumun SINIRINI soyluyor (10 molekul, hizli kip)",
   "10 molekül" in html and "hızlı kip" in html)
ok("sayfa: hizli kipin siralamasina bilimsel demiyor",
   "bilimsel bir sıralama değildir" in html)
ok("sayfa: isci defterine Colab baglantisi var",
   "colab.research.google.com/github/" in html and "BASLA.ipynb" in html)
ok("sayfa: Colab baglantisi rel=noopener tasiyor",
   re.search(r'colab\.research[^"]*"[^>]*rel="noopener', html) is not None
   or re.search(r'rel="noopener noreferrer"', html) is not None)
ok("sayfa: innerHTML KULLANILMIYOR (isciden gelen metin textContent ile)",
   "innerHTML" not in hjs and "outerHTML" not in hjs and "insertAdjacentHTML" not in hjs)
# A57: sayfa artik IKI statik dosya daha okuyor -- hazir deneme kutuphanesi.
# Denetimin ASIL amaci degismedi: anahtar ya da molekul bir ADRESE ya da bir
# istek govdesine KOYULMASIN. Asagidaki iki `fetch` yalnizca AYNI SITEDEN
# sabit dosya INDIRIYOR; hicbir sey gondermiyor. Istisnalar tek tek yaziliyor,
# cunku "fetch serbest" demek denetimi tamamen kaldirmak olurdu.
_fetchsiz = re.sub(r'fetch\("hesapla-hedefler\.json"\)', "", hjs)
_fetchsiz = re.sub(r'fetch\(`ornek_kutuphaneler/deneme_\$\{n\}_molekul\.csv`\)',
                   "", _fetchsiz)
# A61/4: ucuncu istisna -- "ornek sonucu ac" dugmesi. Bu da AYNI SITEDEN
# sabit bir dosya INDIRIYOR (ORNEK_YOL, sabit bir dize); hicbir sey
# gondermiyor, anahtarla ilgisi yok. Istisna tek tek yaziliyor.
_fetchsiz = re.sub(r'fetch\(ORNEK_YOL, \{ cache: "no-store" \}\)', "", _fetchsiz)
ok("sayfa: anahtar fetch govdesine/URL'ye koyulmuyor",
   "fetch(" not in _fetchsiz,
   [s for s in _fetchsiz.split("\n") if "fetch(" in s][:2])
ok("sayfa: deneme kutuphanesi AYNI SITEDEN, sabit bir yoldan okunuyor",
   "ornek_kutuphaneler/deneme_" in hjs and "https://" not in
   hjs[max(0, hjs.find("ornek_kutuphaneler")) - 120:hjs.find("ornek_kutuphaneler")])
ok("sayfa: eval/new Function yok", "eval(" not in hjs and "new Function" not in hjs)
# A56 (23 Aralik 2026): BU DENETIM TERSINE DONDU, bilerek. Eskiden sayfa
# ana sayfadan BAGLANMIYORDU ve denetim bunu koruyordu: "uctan uca
# denenmeden baglama" diye. Arat 23 Aralik aksami acikca "ana sayfadan
# hesapla.html'e baglanti, Colab'da uctan uca deneme yapilmadan konsun"
# dedi. Karar onun; risk de yazili: sunucu dagitilmadan bu yol calismaz,
# bu yuzden hem ana sayfa hem hesapla.html "ONIZLEME / denenmedi" diyor.
_ana = oku("docs/index.html")
ok("sayfa: ana sayfadan BAGLANIYOR (A56, Arat'in karari)",
   "hesapla.html" in _ana)
# A84 (27 Aralik 2026): eski ana sayfa `sonuclar.html` oldu, yerine kisa bir
# giris geldi. Uyari IKISINDE de araniyor: uzun hali tasinan sayfada, kisa
# hali yeni giriste (araca oradan da gidiliyor).
_son = oku("docs/sonuclar.html")
ok("sonuclar sayfasindan da BAGLANIYOR", "hesapla.html" in _son)
ok("sonuclar sayfasi ayni gercegi yaziyor: bir kez kostu, sinirlari var",
   "uçtan uca bir kez" in _son and "hâlâ denenmedi" in _son
   and "10 molekül" in _son)
ok("giris sayfasi yolun yeni oldugunu ve kac molekulle denendigini yaziyor",
   "tarama yolu yeni" in _ana and "yalnızca 10 molekülle denendi" in _ana)
import subprocess as _sp
# -X utf8 ZORUNLU, iki sebeple birden:
#   * Betigin ciktisinda uzun tire (—) ve Turkce harfler var.
#   * -I (yalitilmis kip) PYTHONUTF8 ve PYTHONIOENCODING'i YOK SAYAR, yani
#     alt surec Windows'ta kod sayfasiyla (cp1254) yazar; biz utf-8 diye
#     okuyunca UnicodeDecodeError ile COKERDI (23 Aralik 2026'da tam test
#     paketinde boyle coktu). -X utf8 bir komut satiri secenegi oldugu icin
#     yalitilmis kipte de GECERLIDIR.
# Cozmeyi kendimiz yapiyoruz (text=True yerine): bir gun yine bozulursa
# anlasilmaz bir yigin izi degil, okunabilir bir "KALDI" satiri cikar.
r = _sp.run([sys.executable, "-I", "-X", "utf8",
             str(KOK / "src/hesapla_hedef_listesi.py")],
            capture_output=True, cwd=str(GECICI))
# \r\n -> \n: Windows'ta Python stdout'a metin kipinde yazarken satir
# sonlarini \r\n yapar. `text=True` bunu kendiliginden geri cevirirdi;
# baytlari kendimiz cozdugumuz icin burada acikca yapiyoruz, yoksa
# karsilastirma yalnizca satir sonu yuzunden tutmaz.
def _coz(ham):
    return ham.decode("utf-8", errors="replace").replace("\r\n", "\n")


r_cikti = _coz(r.stdout)
r_hata = _coz(r.stderr)
guncel = (KOK / "docs/hesapla-hedefler.json").read_text(encoding="utf-8")
ok("hedef listesi katalogla GUNCEL (src/hesapla_hedef_listesi.py --yaz)",
   r.returncode == 0 and r_cikti.strip() == guncel.strip(), r_hata[-200:])

print("D2) A57: dosya yukleme, hazir kutuphane, 'Ne olacak?', adim listesi")
_hd = oku("docs/hesapla-dosya.js")
_hh = oku("docs/hesapla.html")
# --- dosya okuma: AYRI dosya, ag yok, anahtar yok ------------------------
ok("dosya okuyucu AYRI dosyada (anahtari tutan koddan ayrilmis)",
   "hesapla-dosya.js" in hjs and "dosyayi_oku" in _hd)
ok("dosya okuyucu AG ISTEGI yapmiyor",
   "fetch(" not in _hd and "XMLHttpRequest" not in _hd)
# "anahtar" kelimesi dosyanin BASINDAKI aciklamada geciyor ("anahtara
# dokunmaz" diye); denetim kodu ariyor, metni degil: sifre modulu ice
# aktarilmiyor ve YORUM OLMAYAN hicbir satirda anahtar gecmiyor.
_hd_kod = [l for l in _hd.split("\n") if not l.strip().startswith("//")]
ok("dosya okuyucu anahtara/sifreye dokunmuyor",
   "hesapla-sifre" not in _hd
   and not [l for l in _hd_kod if "anahtar" in l.lower()],
   [l.strip()[:70] for l in _hd_kod if "anahtar" in l.lower()][:2])
ok("dosya okuyucu DOM'a yazmiyor (yalnizca metin cozuyor)",
   "document." not in _hd)
for _b in ("csv", "tsv", "sdf", "smi", "txt", "gz", "zip"):
    ok(f"dosya okuyucu {_b} biciminden haberdar", _b in _hd)
# NOT: sayfada bu cumlenin ortasinda <em> etiketi var, bu yuzden tek parca
# aranmiyor; iki parcasi da ayri ayri aranıyor.
ok("SDF SINIRI sayfada ACIKCA yaziyor (atom blogu okunamaz)",
   "atom" in _hh and "okuyamaz" in _hh and "RDKit" in _hh and "SDF" in _hh)
ok("SDF'te SMILES alani yoksa SESSIZ kalmiyor, sebebini soyluyor",
   "SMILES alanı yok" in _hd or "hiç veri alanı yok" in _hd)
ok("sikistirilmis dosya acilamazsa acik hata veriyor",
   "DecompressionStream yok" in _hd)
ok("ZIP'te bilinmeyen sikistirma yontemi SESSIZCE yutulmuyor",
   "bilinmeyen bir yöntemle" in _hd)
ok("dosya boyutuna ust sinir var", "EN_BUYUK_DOSYA" in _hd)
# --- hazir deneme kutuphanesi --------------------------------------------
import json as _json  # noqa: E402
_ok_kok = KOK / "ornek_kutuphaneler"
_ok_docs = KOK / "docs" / "ornek_kutuphaneler"
ok("deneme kutuphaneleri docs/ altina kopyalandi", _ok_docs.is_dir())
_fark = [f.name for f in sorted(_ok_kok.glob("*"))
         if f.is_file() and f.suffix in (".csv", ".json")
         and (not (_ok_docs / f.name).exists()
              or (_ok_docs / f.name).read_bytes() != f.read_bytes())]
ok("docs/ kopyasi kaynakla BAYT BAYT ayni (src/hesapla_hedef_listesi.py --yaz)",
   not _fark, _fark)
ok("sayfa deneme kutuphanesini sunuyor", 'id="ornek"' in _hh)
ok("sayfa CMNPD lisansini yaziyor (CC BY-NC-SA, ticari YASAK)",
   "CC BY-NC-SA" in _hh and "ticari kullanım yasak" in _hh)
ok("sayfa KAYNAK.json kunyesine bag veriyor",
   "ornek_kutuphaneler/KAYNAK.json" in _hh)
ok("deneme kutuphanesinin SONUC OLMADIGI yaziyor",
   "bilimsel bir iddia" in _hh and "değildirler" in _hh)
# --- "Ne olacak?" kutusu ---------------------------------------------------
_kat = _json.loads((KOK / "docs/hesapla-hedefler.json").read_text(encoding="utf-8"))
ok("katalogta KAPI bilgisi var (hangi kapi, neden, kaynak)",
   all(k in _kat["hedefler"][0] for k in
       ("kapi_modu", "kapi_adi", "kapi_gerekcesi", "kapi_kaynagi")))
ok("katalogta OLCULEN sabitler var (sure, kapi gecme orani)",
   isinstance(_kat.get("tahmin"), dict)
   and _kat["tahmin"].get("yerlestirme_sn_ligand")
   and _kat["tahmini" if False else "tahmin"].get("kapi_gecme_orani"))
ok("sure sayisinin NEREDE olculdugu da tasiniyor",
   "ÖLÇÜLMEDİ" in _kat["tahmin"]["yerlestirme_olcum_notu"])
ok("sayfada 'Ne olacak?' kutusu var", 'id="ne-olacak"' in _hh)
# DIKKAT: `.lower()` BURADA KULLANILMAZ. Turkce 'İ' harfinin kucugu
# Python'da 'i' degil, 'i' + birlesen nokta oluyor; "İlk".lower() ile "ilk"
# ESIT DEGIL. Bu denetim tam da bu yuzden bir kez yanlis "KALDI" verdi.
ok("kutu ilk kosumdaki INDIRMEYI yaziyor (A29)",
   "lk koşumda indirme" in hjs and "gigabayt" in hjs)
ok("kutu Colab'in neyi GARANTI ETMEDIGINI yaziyor (A40 madde 6)",
   "garanti etmiyor" in hjs and "yarıda kalır" in hjs)
ok("kutu yan hedef KAPALIYKEN 'yan etkisi yok demek degildir' diyor",
   "yan etkisi yok" in hjs and "demek değildir" in hjs)
ok("kutu olculen kapi gecme oranini KULLANIYOR (elle yazmiyor)",
   "kapi_gecme_orani" in hjs and "%63" not in hjs)
ok("prova ayarinda SURE UYDURULMUYOR",
   "hiç ölçülmedi" in hjs and "sayı vermiyoruz" in hjs)
# --- adim listesi ----------------------------------------------------------
# NOT: listenin iscinin GERCEK asamalariyla ayni oldugu E bolumunde
# denetleniyor; `is_isci` modulu orada ice aktariliyor.
ok("katalogta sade adim listesi var", isinstance(_kat.get("adimlar"), list)
   and len(_kat["adimlar"]) >= 8)
ok("her adimin sade adi VE nicini var",
   all(a["ad"].strip() and a["nicin"].strip() for a in _kat["adimlar"]))
ok("teknik ad SILINMEDI (gunlukte/ayrintida duruyor)",
   all(a["teknik"].strip() for a in _kat["adimlar"]))
ok("sayfa adim listesini ciziyor", 'id="adim-listesi"' in _hh
   and "adim_listesini_ciz" in hjs)
ok("adim adlari DUZGUN TURKCE (diakritikli)",
   any("ğ" in a["ad"] or "ş" in a["ad"] or "İ" in a["ad"] or "ı" in a["ad"]
       for a in _kat["adimlar"]))
# --- derinlik (hizli / tam) ------------------------------------------------
ok("sayfada derinlik secimi var", 'name="kip"' in _hh)
ok("sayfa derinligi ISE koyuyor", "hizli_mod: kip_hizli_mi()" in hjs)
ok("sayfa provanin BILIMSEL SIRALAMA OLMADIGINI yaziyor",
   "bilimsel bir sıralama" in _hh)
ok("sayfa Gradio'daki 'hizli/tam'in BASKA sey oldugunu soyluyor",
   "sunucu kuyruğu" in _hh)

print("D3) A57 madde 4: sonuc ekrani (rapor, grafikler, tablo seciciler)")
_hs = oku("docs/hesapla-sonuc.js")
# --- EN ONEMLI KARAR: paketten gelen HTML CALISTIRILMIYOR ----------------
# Sonuc paketinde asama 7'nin urettigi `site/index.html` hazir duruyor. Onu
# bir cerceveye koymak en kolay yoldu; secilmedi, cunku o HTML sunucudan
# geliyor ve esleştirme dizesini ele geciren biri sonuc blobunu
# degistirebilir. Asagidaki denetimler bu kararin KODDA durdugunu olcuyor.
ok("sayfa paketten gelen HTML'i cerceveye KOYMUYOR",
   "<iframe" not in _hh and "iframe" not in hjs and "srcdoc" not in hjs,
   [l.strip()[:60] for l in (hjs + _hh).split("\n") if "iframe" in l][:2])
ok("sayfa paketten gelen HTML'i innerHTML ile YAZMIYOR",
   "innerHTML" not in hjs,
   [l.strip()[:70] for l in hjs.split("\n") if "innerHTML" in l][:2])
ok("rapor site/veri.json'dan (VERIDEN) ciziliyor, HTML'den degil",
   "site/veri.json" in _hs and "veri.json" in _hs)
ok("bu karar GEREKCESIYLE yazili (sonraki oturum geri almasin)",
   "SONUCTAN DA KOD DEGIL VERI" in _hs and "kusur 35" in _hs)
# --- modul sinirlari: sonuc okuyucu da SAF ---------------------------------
ok("sonuc okuyucu AG ISTEGI yapmiyor",
   "fetch(" not in _hs and "XMLHttpRequest" not in _hs)
_hs_kod = [l for l in _hs.split("\n")
           if not l.strip().startswith(("//", "*", "/*"))]
ok("sonuc okuyucu anahtara/sifreye dokunmuyor",
   "hesapla-sifre" not in _hs
   and not [l for l in _hs_kod if "anahtar" in l.lower()],
   [l.strip()[:70] for l in _hs_kod if "anahtar" in l.lower()][:2])
ok("sonuc okuyucu DOM'a yazmiyor (cizim sayfada)", "document." not in _hs)
ok("ZIP okuyucu TEK: sonuc modulu dosya modulunden aliyor (A48 dersi)",
   "zip_dizini" in _hs and "zip_dizini" in _hd and "from \"./hesapla-dosya.js\"" in _hs)
# --- CSP: grafikler icin blob: acildi, baskasi acilmadi -------------------
_csp = [l for l in _hh.split("\n") if "Content-Security-Policy" in l]
ok("CSP satiri bulundu", len(_csp) == 1, str(len(_csp)))
if _csp:
    # A73'te img-src'e 'self' eklendi: sekme simgesi (`simge.svg`) sayfanin
    # KENDI dosyasi ve 'self' olmadan tarayici onu ENGELLIYORDU (olculdu).
    # Bu denetimlerin NIYETI "disaridan resim gelmesin"; 'self' disarisi
    # degil. Onceki yazilislari CSP dizesini harfi harfine sabitliyordu,
    # yani niyeti degil BICIMI olcuyordu.
    _img = re.search(r"img-src ([^;]*);", _csp[0])
    ok("CSP grafikler icin blob: veriyor",
       bool(_img) and "blob:" in _img.group(1))
    ok("CSP sayfanin KENDI simgesine izin veriyor ('self')",
       bool(_img) and "'self'" in _img.group(1),
       _img.group(1) if _img else "")
    ok("CSP disaridan resim ADRESINE izin VERMIYOR",
       bool(_img) and not any(x in _img.group(1)
                              for x in ("http", "*", "data:")),
       _img.group(1) if _img else "")
    ok("CSP cerceveye (frame-src) izin VERMIYOR",
       "frame-src" not in _csp[0] and "child-src" not in _csp[0])
    ok("CSP hala disaridan BETIK almiyor",
       "script-src 'self'" in _csp[0] and "unsafe-eval" not in _csp[0])
# --- ekranda ne var -------------------------------------------------------
for _e, _ad in (("rapor-karti", "rapor karti"), ("kunye-tablo", "kunye tablosu"),
                ("aday-tablo", "aday tablosu"), ("figurler", "grafikler"),
                ("tablo-sec", "ham tablo secici"), ("ham-tablo", "ham tablo"),
                ("suz-ref", "referans suzgeci"), ("suz-yan", "yan hedef suzgeci")):
    ok(f"sayfada {_ad} var", f'id="{_e}"' in _hh)
ok("rapor dugmesi sonuc gelince gorunuyor",
   'id="raporu-ac"' in _hh and 'raporu-ac").classList.remove' in hjs)
# --- yon hatasi: ref_delta NEGATIF olan iyidir ----------------------------
# Ters yazilsaydi tablo tersine donerdi ve hicbir sey cokmezdi.
ok("referans suzgeci DOGRU yonde (ref_delta < 0 iyidir)",
   "r.ref_delta < 0" in hjs and "ref_delta > 0" not in hjs)
ok("yonun NEDEN boyle oldugu yazili", "daha negatif" in hjs)
# --- durustluk: eksik olan SOYLENIYOR -------------------------------------
ok("pakette olmayan sey SESSIZ gecilmiyor",
   "eksikler" in _hs and "eksikler" in hjs)
ok("kesilen satir sayisi SOYLENIYOR (eksik tablo tam gibi gorunmesin)",
   "tanesi gösteriliyor" in hjs or "tanesi gösteriliyor" in _hs)
ok("yan hedef taramasinin YOKLUGU 'yan etki yok' diye okunmuyor",
   "yok demek DEĞİLDİR" in hjs)
ok("BBB esiginin bir SOZLESME oldugu yaziliyor", "SÖZLEŞME" in hjs)
ok("redocking ATLANDIYSA protokolun dogrulanmadigi yaziliyor",
   "protokol doğrulanmadı" in hjs)
ok("grafiklerin blob adresleri birakiliyor (bellek sizmasin)",
   "revokeObjectURL" in hjs and "figurleri_birak" in hjs)
# --- GERCEK TARAYICIDA GORULUP DUZELTILENLER (24 Aralik) ------------------
# Aday tablosunda 40 sutun var. Varsayilan davranisla tarayici tabloyu
# sayfa genisligine SIKISTIRIYOR ve basliklar harf harf alt alta diziliyor:
# tablo okunmuyordu. Hicbir sey cokmedigi icin yalnizca BAKARAK gorulur.
ok("genis tablo sikisip okunmaz hale gelmiyor (yatay kaydirma)",
   "#aday-tablo th, #aday-tablo td" in _hh and "white-space:nowrap" in _hh)
ok("tablo sarmalayicisi yatay kaydiriyor", ".tablo-kaydir { overflow-x:auto; }" in _hh)
ok("cok uzun SMILES tabloyu ekran disina itmiyor",
   "text-overflow:ellipsis" in _hh)
ok("suzgecler tek satirda akiyor (ayrac alt satira dusmuyor)",
   ".suzgecler { display:flex" in _hh and "&nbsp;·&nbsp;" not in _hh)
# --- Node denemesi: paketi GERCEKTEN acip olcuyor -------------------------
if not node:
    print("  [ATLANDI] node yok: sonuc paketi okuyucusunun DENEMESI KOSMADI "
          "(bu 'gecti' DEGILDIR)")
else:
    _r = subprocess.run([node, "--no-warnings",
                         str(KOK / "sunucu/test/sonuc_paketi.test.mjs")],
                        capture_output=True, text=True, encoding="utf-8",
                        timeout=300)
    _son = _r.stdout.strip().splitlines()[-1] if _r.stdout.strip() else ""
    _m = re.search(r"(\d+) denetim, (\d+) basarisiz", _son)
    ok("sonuc paketi denemesi bitti", bool(_m), (_r.stderr or _r.stdout)[-400:])
    if _m:
        ok(f"sonuc paketi denemesi: {_m.group(1)} denetimin hepsi gecti",
           _r.returncode == 0 and _m.group(2) == "0" and int(_m.group(1)) >= 19,
           "\n".join(l for l in _r.stdout.splitlines() if "[HATA]" in l)[:600])

# --- A57/6: kendi hedefini ekleme ----------------------------------------
print("D4) A57 madde 6 — sayfadan kendi hedefini ekleme (A27)")
_hd = oku("docs/hesapla-hedef.js")
_hj = oku("docs/hesapla.js")

# Sayfada form var mi, ve her alan GERCEKTEN bagli mi? (Bir kutuyu HTML'e
# koyup JS'te okumamak sessiz bir kusurdur: kullanici doldurur, etkisi olmaz.)
_kutular = ["oh-ad", "oh-chembl", "oh-pdb", "oh-gen", "oh-tam", "oh-cns",
            "oh-rol", "oh-kaynak", "oh-resname", "oh-zincir",
            "oh-ref-ad", "oh-ref-smiles", "oh-ref-chembl"]
ok("formdaki her kutu sayfada VAR",
   all(f'id="{k}"' in _hh for k in _kutular),
   [k for k in _kutular if f'id="{k}"' not in _hh])
ok("formdaki her kutu JS'te OKUNUYOR (koyulup unutulan kutu yok)",
   all(f'"{k}"' in _hj for k in _kutular),
   [k for k in _kutular if f'"{k}"' not in _hj])
ok("'Dogrula ve ekle' dugmesi var ve bagli",
   'id="oh-ekle"' in _hh and '$("oh-ekle").addEventListener' in _hj)
ok("'kaldir' dugmesi var ve bagli",
   'id="oh-sil"' in _hh and '$("oh-sil").addEventListener' in _hj)

# SINIR: sayfa bir YOL ya da ADRES kutusu SUNMUYOR. Sunsaydi, isle kod degil
# veri gelmesi kuralinin delinmesi icin ilk adim atilmis olurdu.
ok("sayfa PDB dosyasi YUKLETMIYOR (adresi iscinin kodu kuruyor)",
   "oh-pdb-dosya" not in _hh and "pdb_url" not in _hd)
ok("sayfa bir ADRES kutusu sunmuyor",
   not any(x in _hh for x in ('id="oh-url"', 'id="oh-adres"', 'type="url"')))

# Dogrulama kaliplari iscideki ile BIREBIR ayni mi? Ayrisirsa sayfa, iscide
# reddedilecek bir tanimi "eklendi" diye gosterir.
_py = oku("src/hedefler.py")
ok("ChEMBL kalibi iscideki ile ayni",
   r"^CHEMBL\d+$" in _py and r"/^CHEMBL\d+$/" in _hd)
ok("PDB kalibi iscideki ile ayni",
   r"^[0-9][A-Za-z0-9]{3}$" in _py and r"/^[0-9][A-Za-z0-9]{3}$/" in _hd)
ok("HET kodu kalibi iscideki ile ayni",
   r"^[A-Z0-9]{1,3}$" in _py and r"/^[A-Z0-9]{1,3}$/" in _hd)
ok("sayfa kaliplarin kopya oldugunu ve birlikte degismesi gerektigini YAZIYOR",
   "BIREBIR" in _hd and "hedefler.py" in _hd)

# Saflik: bu modul kosturulabilir olmali (DOM/ag/anahtar yok).
for _yasak, _ad in ((["document.", "window."], "DOM"),
                    (["fetch("], "ag"),
                    # "anahtar" ARANMIYOR: bu dosyada o kelime HEDEF
                    # anahtarini (klasor adini) anlatiyor, sifre anahtarini
                    # degil. Aranan sey sifreleme: crypto ve sifre modulu.
                    (["crypto.subtle", "hesapla-sifre"], "sifre anahtari")):
    ok(f"hesapla-hedef.js {_ad} kullanmiyor (bu yuzden gercekten kosturulabiliyor)",
       not any(y in _hd for y in _yasak),
       [y for y in _yasak if y in _hd])

# Durustluk: dogrulanmamis hedef oldugu SOYLENIYOR mu?
ok("sayfa redocking dogrulamasinin YAPILMADIGINI soyluyor",
   "redocking" in _hh and "DOĞRULANMADI" in _hd)
ok("secicide 'dogrulanmamis' etiketi var",
   "kendi eklediğin hedef (doğrulanmamış)" in _hj)
ok("sayfa kimliklerin gercekten var oldugunun ANCAK kosumda anlasildigini yaziyor",
   "koşum başlayınca" in _hj or "koşum başlayınca" in _hd)
ok("sayfa yanlis kapi seciminin ne demek oldugunu anlatiyor",
   "kan-beyin bariyeri kapısı" in _hh and "yanlış" in _hh.lower())
ok("ko-kristal ligandi olan bir yapi secilmesi gerektigi yaziyor",
   "Ko-kristal ligandı olan" in _hh)

# Katalogdaki dogrulanmis bir tanimin USTUNE yazilamaz.
ok("katalog anahtariyla cakisma REDDEDILIYOR",
   "katalogdaki bir hedefle çakışıyor" in _hj)

# Is bicimi: alan gonderilmiyorsa HIC gonderilmiyor (eski isciyi kirmasin).
ok("ozel_hedef alani yalnizca VARSA gonderiliyor",
   "{ ozel_hedef: ozel_hedef.alanlar } : {}" in _hj)

# Iscinin izin listesi ile sayfanin urettigi alanlar birebir mi?
_isci_src = oku("src/is_isci.py")
_m_alan = re.search(r"OZEL_HEDEF_ALANLARI = \(([^)]*)\)", _isci_src, re.S)
_isci_alanlari = set(re.findall(r'"([a-z_]+)"', _m_alan.group(1))) if _m_alan else set()
_sayfa_alanlari = set(re.findall(r'^\s{6}([a-z_]+)[:,]', _hd, re.M))
ok("isci izin listesi 13 alan",
   len(_isci_alanlari) == 13, sorted(_isci_alanlari))
ok("sayfanin urettigi alanlar iscinin izin listesinin ICINDE "
   "(fazlasi sessizce atilirdi)",
   _sayfa_alanlari <= _isci_alanlari or not _sayfa_alanlari,
   sorted(_sayfa_alanlari - _isci_alanlari))

# Isci tarafi: yol HALA reddediliyor, tanimi isci KENDI yaziyor.
ok("isci hala 'isle kod degil veri gelir' diyor",
   "isle kod degil veri gelir" in _isci_src)
ok("isci ozel hedefi hedefler.formdan() ile dogruluyor (komut satiriyla AYNI)",
   "H.formdan(" in _isci_src)
ok("isci tanim dosyasini KENDI yaziyor",
   "hedef_istegini_hazirla" in _isci_src and "H.json_yaz(" in _isci_src)
ok("isci referans SMILES'ini de RDKit ile okuyor",
   "Referans ilacin SMILES'ini RDKit" in _isci_src)
ok("katalog + ozel birlikte gelirse REDDEDILIYOR",
   "Ikisinden yalnizca biri olmali" in _isci_src)
ok("taninmayan alan SESSIZCE atilmiyor, yaziliyor",
   "taninmayan alan(lar) yok sayildi" in _isci_src)

# --- Node denemesi: dogrulama GERCEKTEN kosuyor --------------------------
if not node:
    print("  [ATLANDI] node yok: ozel hedef dogrulamasinin DENEMESI KOSMADI "
          "(bu 'gecti' DEGILDIR)")
else:
    _r6 = subprocess.run([node, "--no-warnings",
                          str(KOK / "sunucu/test/ozel_hedef.test.mjs")],
                         capture_output=True, text=True, encoding="utf-8",
                         timeout=300)
    _son6 = _r6.stdout.strip().splitlines()[-1] if _r6.stdout.strip() else ""
    _m6 = re.search(r"(\d+) denetim, (\d+) basarisiz", _son6)
    ok("ozel hedef denemesi bitti", bool(_m6), (_r6.stderr or _r6.stdout)[-400:])
    if _m6:
        ok(f"ozel hedef denemesi: {_m6.group(1)} denetimin hepsi gecti",
           _r6.returncode == 0 and _m6.group(2) == "0" and int(_m6.group(1)) >= 58,
           "\n".join(l for l in _r6.stdout.splitlines() if "[KALDI]" in l)[:600])

# --- A57/5: devam paketi KULLANICIYA anlatiliyor mu ----------------------
# A40'in kurali: "Kullaniciya acikca soylenir: molekullerin ve ara
# sonuclarin bu sure boyunca projenin sunucusunda durur. Gizlilik metni
# olmadan acilmaz."
ok("sayfa devam paketinden SOZ EDIYOR (gizlilik bolumunde)",
   "Devam paketi" in _hh and "devam paketi" in _hh)
ok("sayfa devam paketinin de SIFRELI oldugunu yaziyor",
   "senin anahtarınla şifrelenir" in _hh)
ok("sayfa devam paketinin 7 gun sonra silindigini yaziyor",
   "7 gün sonra silinir" in _hh)
ok("sayfa AYRI BIR DEVAM KODU OLMADIGINI soyluyor",
   'Ayrı bir "devam kodu" yok' in _hh)
_defter = oku("notebooks/BASLA.ipynb")
ok("defter oturum kapanirsa NE YAPILACAGINI yaziyor",
   "Colab oturunun kapanırsa" in _defter or "oturumun kapanırsa" in _defter)
ok("defter AYNI dizenin yapistirilacagini soyluyor",
   "AYNI eşleştirme dizesini" in _defter)
ok("defter devam paketinin sifreli oldugunu yaziyor",
   "senin anahtarınla şifreli" in _defter)

print("E) Colab iscisi (src/is_isci.py)")
import importlib  # noqa: E402

try:
    W = importlib.import_module("is_isci")
    ISCI_OK = True
except Exception as e:  # noqa: BLE001
    ok("is_isci.py ice aktarilabiliyor", False, repr(e))
    ISCI_OK = False

if ISCI_OK:
    ok("sayfanin adim listesi iscinin GERCEK asamalariyla ayni (A57)",
       [a["no"] for a in _kat["adimlar"]] == [a[0] for a in W.ASAMALAR],
       f"{[a['no'] for a in _kat['adimlar']]} vs {[a[0] for a in W.ASAMALAR]}")
    KAT = ["egfr", "vegfr2", "ache", "maob", "ca9"]

    def dogrula(**ek):
        g = {"surum": 1, "hedef": "egfr",
             "ligandlar": [{"ad": f"m{i}", "smiles": "CCO"} for i in range(6)]}
        g.update(ek)
        return W.girdiyi_dogrula(g, KAT, ("ache", "maob"))

    def reddedilir(ad, **ek):
        try:
            dogrula(**ek)
            ok(ad, False, "reddedilmedi")
        except ValueError as e:
            ok(ad, True)
            return str(e)
        return ""

    # --- ISE KOD GELMEZ, YALNIZCA VERI ---------------------------------
    m = reddedilir("hedef DOSYA YOLU olamaz (isle kod gelmez)", hedef="hedefim.json")
    ok("reddetme gerekcesi KATALOGU soyluyor", "katalogda yok" in m, m[:80])
    reddedilir("hedef CHEMBL/PDB kisa bicimi olamaz", hedef="CHEMBL279/4ASD")
    reddedilir("hedef mutlak yol olamaz", hedef="/etc/passwd")
    reddedilir("hedef bos olamaz", hedef="")
    reddedilir("hedef katalog disi anahtar olamaz", hedef="braf2")
    reddedilir("bilinmeyen girdi surumu reddedilir", surum=2)
    reddedilir("ligand listesi bos olamaz", ligandlar=[])
    reddedilir("1000'den cok molekul reddedilir",
               ligandlar=[{"smiles": "CCO"}] * 1001)
    reddedilir("yan_hedefler metin olamaz (null | [] | liste)", yan_hedefler="ache")

    # --- SESSIZCE DUSMEZ ------------------------------------------------
    d = dogrula(ligandlar=[{"ad": "iyi", "smiles": "CCO"},
                           {"ad": "bozuk", "smiles": "C1CC"},
                           {"ad": "cokuzun", "smiles": "C" * 501},
                           {"ad": "bos", "smiles": ""},
                           {"ad": "kotu_karakter", "smiles": "CC`whoami`"}])
    ok("gecerli molekul alindi", [x["ad"] for x in d["ligandlar"]] == ["iyi"],
       str(d["ligandlar"]))
    ok("dusen 4 molekulun HEPSI nedeniyle raporlandi", len(d["dusen"]) == 4,
       str(d["dusen"]))
    ok("her dusenin adi uyarilarda geciyor (sessizce dusmedi)",
       all(any(x["ad"] in u for u in d["uyarilar"]) for x in d["dusen"]))
    ok("RDKit'in okumadigi SMILES nedeniyle ayri yaziliyor",
       any("RDKit" in x["sebep"] for x in d["dusen"]), str(d["dusen"]))

    # --- AD TEMIZLIGI: .smi bicimi ve dosya adlari -----------------------
    k = set()
    ok("adda bosluk kalmaz (.smi bicimi bosluga gore ayirir)",
       " " not in W.ad_temizle("iki kelime", 1, k))
    ok("yol parcasi temizlenir", "/" not in W.ad_temizle("../../etc/passwd", 1, set())
       and "\\" not in W.ad_temizle("..\\win\\x", 1, set()))
    k2 = set()
    ok("ayni ad iki kez gelirse BENZERSIZ yapilir",
       [W.ad_temizle("aspirin", 1, k2), W.ad_temizle("aspirin", 2, k2)]
       == ["aspirin", "aspirin_2"])
    ok("bos ad yerine sira numarali ad", W.ad_temizle("   ", 7, set()) == "molekul_7")
    ok("kontrol karakteri temizlenir",
       "\n" not in W.ad_temizle("a\nb", 1, set()))

    # --- YAN HEDEF: null / [] / liste AYRI SEYLER ------------------------
    ok("yan_hedefler yoksa (null) None kalir", dogrula()["yan_hedefler"] is None)
    bos = dogrula(yan_hedefler=[])
    ok("bos liste = KAPALI (None degil)", bos["yan_hedefler"] == [])
    ok("KAPALI iken 'yan etkisi yok DEMEK DEGILDIR' yaziyor",
       any("DEMEK DEGILDIR" in u for u in bos["uyarilar"]), str(bos["uyarilar"]))
    sec = dogrula(yan_hedefler=["ache", "egfr", "yok_boyle", "ache"])
    ok("ana hedefin kendisi yan hedef olamaz, tekrar atilir",
       sec["yan_hedefler"] == ["ache"], str(sec["yan_hedefler"]))
    ok("alinmayan yan hedefler nedeniyle raporlandi",
       sum("alinmadi" in u for u in sec["uyarilar"]) >= 2, str(sec["uyarilar"]))
    az = dogrula(ligandlar=[{"smiles": "CCO"}, {"smiles": "CCN"}])
    ok("5'ten az molekulde Z-skoru uyarisi veriliyor",
       any("Z-skor" in u for u in az["uyarilar"]), str(az["uyarilar"]))

    # --- ILERLEME TAVANI: sunucu 4096 karakterden fazlasini REDDEDIYOR ---
    if PY_OK:
        a = os.urandom(32)
        b64 = W.ilerleme_paketi(a, 4, "Asama 4", 55, "X" * 50000)
        ok("cok uzun ilerleme mesaji 4096 karakter tavanini ASMIYOR",
           len(b64) <= 4096, str(len(b64)))
        ok("ilerleme base64 alfabesinde (sunucu bunu denetliyor)",
           re.fullmatch(r"[A-Za-z0-9+/=]*", b64) is not None)
        import base64 as _b64
        geri = json.loads(P.coz(a, "ilerleme", _b64.b64decode(b64)).decode())
        ok("kirpilmis ilerleme yine COZULUYOR ve kirpildigi yaziliyor",
           geri["asama"] == 4 and "kirpildi" in geri["mesaj"], str(geri)[:120])
        kisa = W.ilerleme_paketi(a, 1, "Asama 1", 12, "kisa mesaj")
        ok("kisa ilerleme oldugu gibi gidiyor",
           json.loads(P.coz(a, "ilerleme", _b64.b64decode(kisa)).decode())["mesaj"]
           == "kisa mesaj")

    # --- TAVANLAR SUNUCUYLA AYNI MI --------------------------------------
    isci_kaynak = oku("src/is_isci.py")
    ok("isci ozet tavani sunucudakiyle ayni (1 MB)",
       W.OZET_TAVANI == 1 * 1000 * 1000 and "OZET_TAVANI = 1 * 1000 * 1000" in isjs)
    ok("isci sonuc tavani sunucudakiyle ayni (90 MiB)",
       W.SONUC_TAVANI == 90 * 1024 * 1024
       and "SONUC_TAVANI = 90 * 1024 * 1024" in isjs)
    ok("isci molekul tavani sayfayla ayni (1000)",
       W.EN_COK_MOLEKUL == 1000 and "EN_COK_MOLEKUL = 1000" in hjs)

    # --- GUVENLIK: statik ------------------------------------------------
    ok("isci kabuk (shell=True) KULLANMIYOR", "shell=True" not in isci_kaynak)
    ok("isci redocking denetimini KENDILIGINDEN atlatmiyor",
       "--continue-on-redock-fail" not in isci_kaynak)
    ok("isci anahtari ekrana BASMIYOR",
       not re.search(r"print\([^)]*\banahtar\b", isci_kaynak))
    ok("isci girdiden gelen degeri ortam degiskeni YAPMIYOR",
       not re.search(r'o\[[^]]*\]\s*=\s*(girdi|g)\[', isci_kaynak))
    ok("isci alt surecleri liste bicimiyle cagiriyor (komut dizesi degil)",
       "subprocess.Popen(komut" in isci_kaynak and "os.system" not in isci_kaynak)
    ok("defter kodu GitHub'dan indiriyor (isle kod gelmez)",
       "git\", \"clone" in oku("notebooks/BASLA.ipynb").replace("\\\"", "\""))
    ok("defter eslestirme dizesini FORMA yazmiyor (anahtar kaydedilmesin)",
       "getpass" in oku("notebooks/BASLA.ipynb"))

    # --- SONUC PAKETI -----------------------------------------------------
    sahte = GECICI / "sahte_hedef"
    for alt, ad in (("site", "index.html"), ("results", "consensus_ranking.csv"),
                    ("logs", "04_docking_summary.json"), ("docking", "poz.pdbqt"),
                    ("docking", "docking_poses_best.sdf"),
                    ("docking", "docking_poses_top3.sdf"),
                    ("docking", "interactions.json"),
                    ("docking", "grid_box.json"),
                    ("docking", "receptor_clean.pdb"),
                    ("docking", "ligand_AQ4_crystal.sdf"),
                    ("models", "model.pt")):
        (sahte / alt).mkdir(parents=True, exist_ok=True)
        (sahte / alt / ad).write_text("x" * 100, encoding="utf-8")
    gunlukler = GECICI / "isci_gunlukleri"
    gunlukler.mkdir(exist_ok=True)
    (gunlukler / "asama4_04_docking.log").write_text("gunluk", encoding="utf-8")
    zip_yolu = GECICI / "paket.zip"
    W.sonuc_paketi(sahte, gunlukler, zip_yolu)
    import zipfile as _zf
    icerik = _zf.ZipFile(zip_yolu).namelist()
    ok("pakette site, results, logs ve isci gunlugu var",
       any(x.startswith("site/") for x in icerik)
       and any(x.startswith("results/") for x in icerik)
       and any(x.startswith("logs/") for x in icerik)
       and any(x.startswith("isci_gunlukleri/") for x in icerik), str(icerik))
    # A61/3a: `docking/` klasorunun TAMAMI hala disarida (200 ligandlik bir
    # kosumda yuz megabaytlari buluyor), ama UC dosya sonucun kendisi
    # sayilir ve kucuktur: en iyi pozlar, kutu, temizlenmis reseptor.
    ok("ham yerlestirme ciktisi ve modeller pakete GIRMIYOR (zip sismesin)",
       "docking/poz.pdbqt" not in icerik
       and not any(x.startswith("models/") for x in icerik), str(icerik))
    import devam_paketi as _DP
    ok("poz dosyalari pakete giriyor (3B icin)",
       all(f"docking/{ad}" in icerik for ad in _DP.SONUC_DOCKING_DOSYALARI),
       str([x for x in icerik if x.startswith("docking/")]))
    # Kristal referans ligandinin adi hedefe gore degisiyor; DESENLE
    # bulunuyor, yoksa EGFR'nin AQ4'u disinda hicbir hedefte girmezdi.
    ok("kristal referans ligandi da (deseniyle) pakete giriyor",
       "docking/ligand_AQ4_crystal.sdf" in icerik,
       str([x for x in icerik if x.startswith("docking/")]))
    ok("poz listesi TEK yerde (devam_paketi), iscide kopyasi yok",
       "SONUC_DOCKING_DOSYALARI" in isci_kaynak
       and "docking_poses_best.sdf" not in isci_kaynak.split("def poz_dosyalari")[1]
           .split("def sonuc_paketi")[0].replace(
               "* `docking_poses_best.sdf`  her ligandin EN IYI pozu (3B)", ""))
    # Poz dosyasi YOKSA sessiz gecilmiyor.
    _bos = GECICI / "pozsuz_hedef"
    (_bos / "site").mkdir(parents=True, exist_ok=True)
    (_bos / "site" / "index.html").write_text("x", encoding="utf-8")
    _v, _y = W.poz_dosyalari(_bos)
    ok("poz yoksa EKSIK OLARAK bildiriliyor (sessiz gecilmiyor)",
       not _v and len(_y) == len(_DP.SONUC_DOCKING_DOSYALARI) + 1
       and any("kristal" in x for x in _y), str(_y))
    ok("poz eksikse isci UYARI yaziyor",
       "Yerlestirme pozlari pakete TAM girmedi" in isci_kaynak)

    # --- OZET: HER LIGAND ICIN TAM OLARAK BIR SATIR ----------------------
    try:
        import pandas as _pd
        ligandlar = [{"ad": f"m{i}", "smiles": "CCO"} for i in range(1, 4)]
        _pd.DataFrame([{"ligand_id": "m1", "durum": "tamam"},
                       {"ligand_id": "m2", "durum": "elemeden_gecmedi"},
                       {"ligand_id": "m3", "durum": "tamam"}]
                      ).to_csv(sahte / "results" / "tum_ligandlar_durum.csv",
                               index=False)
        _pd.DataFrame([{"ligand_id": "m1", "consensus_rank": 1, "consensus_z": 1.2},
                       {"ligand_id": "m3", "consensus_rank": 2, "consensus_z": 0.3}]
                      ).to_csv(sahte / "results" / "consensus_ranking.csv",
                               index=False)
        dusen = [{"ad": "bozuk1", "smiles": "C1CC", "sebep": "RDKit okumadi"}]
        o = W.ozet_uret(sahte, ligandlar, dusen, [])
        adlar = [str(r.get("ligand_id")) for r in o["adaylar"]]
        ok("ozette her ligand icin bir satir var (eleneni de, reddedileni de)",
           sorted(adlar) == ["bozuk1", "m1", "m2", "m3"], str(adlar))
        ok("girdide reddedilen ligandin satirinda SEBEP yaziyor",
           any("reddedildi" in str(r.get("durum")) for r in o["adaylar"]),
           str(o["adaylar"]))
        ok("ozet JSON'a cevrilebiliyor (NaN yok)",
           isinstance(json.dumps(o), str))
    except ImportError as e:  # noqa: BLE001
        print(f"  [ATLANDI] pandas yok: ozet denetimi KOSMADI ({e})")

    # --- A58/2: ISTEK KIMLIGI (KUSUR 41 geri gelmesin) -------------------
    # NEDEN: Cloudflare, Python'un varsayilan kimligini (`Python-urllib/3.x`)
    # bot sayip 403 Forbidden donduruyor. 21 Aralik'ta ayni Worker'da
    # olculdu; `sunucu_istemci.py` o gun duzeltildi ama isci kendi
    # isteklerine kimlik koymuyordu. Metin aramasi YAPMIYORUZ: istegin
    # KENDISI yakalanip basligina bakiliyor (kusur 16'nin dersi).
    import urllib.request as _ur_k

    SI = importlib.import_module("sunucu_istemci")
    _yakalanan = []

    def _yakala(istek, timeout=None):  # noqa: ARG001
        _yakalanan.append(istek)
        raise _ur_k.URLError("test: ag yok")

    _eski = _ur_k.urlopen
    try:
        _ur_k.urlopen = _yakala
        s = W.Sunucu("https://ornek.gecersiz", "KOD", "tok")
        try:
            s.yoklama()
        except Exception:  # noqa: BLE001
            pass
    finally:
        _ur_k.urlopen = _eski

    ok("isci gercekten bir istek kurdu", len(_yakalanan) == 1,
       str(len(_yakalanan)))
    if _yakalanan:
        _ua = _yakalanan[0].get_header("User-agent")
        ok("iscinin isteginde user-agent basligi VAR (A58/2, kusur 41)",
           bool(_ua), repr(_ua))
        ok("kimlik Python'un varsayilani DEGIL (Cloudflare 403 verir)",
           bool(_ua) and "urllib" not in str(_ua).lower(), repr(_ua))
        ok("kimlik eski istemciyle AYNI tek kaynaktan geliyor",
           _ua == SI.ISTEMCI_KIMLIGI, f"{_ua!r} vs {SI.ISTEMCI_KIMLIGI!r}")
        ok("kimlikte kisisel bilgi yok (yalnizca proje adi)",
           str(_ua).startswith("OnkoSilico/")
           and "@" not in str(_ua) and " " not in str(_ua), repr(_ua))

print("F) Isci <-> Worker, GERCEK HTTP uzerinden")
# NE OLCULUYOR: Python iscisi (src/is_isci.py) gercek bir TCP baglantisi
# uzerinden, GERCEK `sunucu/src/is.js` koduna karsi konusuyor. Basliklari
# (content-length dahil) Node'un HTTP yigini ve Python'un urllib'i koyuyor,
# test degil. Isi SAYFANIN kendi modulleri birakiyor.
# NE OLCULMUYOR: gercek Cloudflare (D1 yerine bellekte SQLite, R2 yerine
# Map), ucretsiz plan islemci butcesi, gercek ag gecikmesi. Ve hicbir asama
# KOSMUYOR: bu bolum isin ALINMA tarafini olcer, taramayi degil.
if not (node and PY_OK and ISCI_OK):
    print("  [ATLANDI] node / Python sifreleme / isci yok: GERCEK HTTP denemesi KOSMADI")
else:
    import base64 as _b64
    import urllib.request as _ur

    bilgi = GECICI / "yerel_is.json"
    girdi_yolu = GECICI / "yerel_girdi.json"
    girdi_yolu.write_text(json.dumps({
        "surum": 1, "hedef": "egfr",
        "ligandlar": [{"ad": "aspirin", "smiles": "CC(=O)Oc1ccccc1C(=O)O"},
                      {"ad": "kafein", "smiles": "Cn1cnc2c1c(=O)n(C)c(=O)n2C"},
                      {"ad": "bozuk molekul", "smiles": "C1CC"},
                      {"ad": "../../kotu ad", "smiles": "CCO"}],
        "yan_hedefler": []}, ensure_ascii=False), encoding="utf-8")

    surec = subprocess.Popen(
        [node, "--no-warnings", str(KOK / "sunucu/test/yerel_sunucu.mjs"),
         "--port", "0", "--hazirla", str(bilgi), "--girdi", str(girdi_yolu)],
        stdout=subprocess.PIPE, stdin=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8")
    try:
        ilk = (surec.stdout.readline() or "").strip()
        ok("yerel Worker sunucusu ayaga kalkti", ilk.startswith("HAZIR "),
           ilk or (surec.stderr.read() if surec.poll() is not None else "")[-300:])
        if ilk.startswith("HAZIR "):
            b = json.loads(bilgi.read_text(encoding="utf-8"))
            adres, kod = b["adres"], b["kod"]
            anahtar = P.base32_coz(b["anahtar_b32"])
            yaz_tok, isci_tok = P.belirtecler(anahtar)
            ok("sayfanin urettigi eslestirme dizesini PYTHON de ayni kuruyor",
               P.eslestirme_dizesi(kod, anahtar) == b["eslestirme"], b["eslestirme"])

            # KUSUR (A57, 23 Aralik 2026): burada cocugun ciktisi utf-8
            # diye COZULUYORDU, ama Windows'ta Python yonlendirilmis
            # stdout'a KONSOL kod sayfasiyla (cp1254) yazar. Isciye ASCII
            # DISI tek bir karakter (uzun tire) girince cozme patladi,
            # `r.stdout` None oldu ve test "NoneType is not a container"
            # diye coktu -- yani asil hatayi degil, cozme hatasini gosterdi.
            # Iki yerden birden kapatildi: cocuga PYTHONIOENCODING veriliyor
            # ve cozulemeyen bayt dusurulmek yerine isaretleniyor.
            _ortam = dict(os.environ, PYTHONIOENCODING="utf-8")

            def isciyi_kostur(*ek):
                r = subprocess.run(
                    [sys.executable, "-u", str(KOK / "src/is_isci.py"),
                     "--eslestirme", b["eslestirme"], "--sunucu", adres,
                     "--kok", str(GECICI / "kosum"), "--kaynak", str(KOK), *ek],
                    capture_output=True, text=True, encoding="utf-8",
                    errors="replace", env=_ortam, timeout=300)
                return r

            r = isciyi_kostur("--yalniz-dogrula")
            ok("isci isi buldu, girdiyi COZDU ve dogruladi (gercek HTTP)",
               r.returncode == 0 and "hedef    : egfr" in r.stdout,
               (r.stdout + r.stderr)[-400:])
            ok("isci bozuk SMILES'i RDKit ile yakaladi ve RAPORLADI",
               "bozuk_molekul" in r.stdout and "OKUYAMADI" in r.stdout,
               r.stdout[-300:])
            ok("isci yol parcasi tasiyan adi temizledi",
               "../" not in r.stdout.split("molekul  :")[-1][:200])
            ok("isci 'yan etkisi yok demek degildir' uyarisini yazdi",
               "DEMEK DEGILDIR" in r.stdout)
            ok("isci ANAHTARI ekrana basmadi",
               b["anahtar_b32"] not in r.stdout and b["eslestirme"] not in r.stdout)

            # --- isci sinifi: ilerleme ve ozet gercekten yukleniyor mu ----
            S2 = W.Sunucu(adres, kod, isci_tok)
            y = S2.yoklama()
            ok("yoklama: girdi_var ve sunucunun istedigi aralik geliyor",
               y.get("girdi_var") is True and y.get("en_az_bekle_sn") == 5, str(y))
            ok("ust uste yoklama 429 verince isci BEKLEYIP yeniden deniyor "
               "(hata saymiyor)", S2.yoklama().get("durum") == "bekliyor")
            b64 = W.ilerleme_paketi(anahtar, 4, "Asama 4", 55, "yerlestirme")
            S2.ilerleme_yaz("calisiyor", b64)
            ozet = P.sifrele(anahtar, "ozet", json.dumps(
                {"adaylar": [{"ligand_id": "aspirin", "consensus_z": 1.1}],
                 "uyarilar": ["deneme"]}).encode("utf-8"))
            S2.blob_yaz("ozet", ozet)

            # Sayfa tarafi: kunyeyi oku, ilerlemeyi ve ozeti COZ.
            with _ur.urlopen(f"{adres}/v1/is/{kod}", timeout=30) as c:
                k = json.loads(c.read().decode("utf-8"))
            ok("sayfa iscinin yazdigi durumu goruyor", k["durum"] == "calisiyor", str(k))
            ilerleme = json.loads(
                P.coz(anahtar, "ilerleme", _b64.b64decode(k["ilerleme"])).decode())
            ok("sayfa iscinin ILERLEMESINI cozebiliyor",
               ilerleme["yuzde"] == 55 and ilerleme["asama"] == 4, str(ilerleme))
            istek_ozet = _ur.Request(f"{adres}/v1/is/{kod}/ozet",
                                     headers={"x-onko-anahtar": yaz_tok})
            with _ur.urlopen(istek_ozet, timeout=30) as c:
                o = json.loads(P.coz(anahtar, "ozet", c.read()).decode())
            ok("sayfa iscinin OZETINI cozebiliyor",
               o["adaylar"][0]["ligand_id"] == "aspirin", str(o))

            # --- bitmis is YENIDEN kosturulmaz ----------------------------
            S2.ilerleme_yaz("bitti", None)
            r = isciyi_kostur()
            ok("bitmis isi isci YENIDEN KOSTURMUYOR",
               r.returncode == 0 and "zaten 'bitti'" in r.stdout,
               (r.stdout + r.stderr)[-300:])

            # --- iptal edilmis is DIRILTILMEZ -----------------------------
            iptal = _ur.Request(f"{adres}/v1/is/{kod}/iptal", method="POST",
                                headers={"x-onko-anahtar": yaz_tok})
            with _ur.urlopen(iptal, timeout=30) as c:
                ok("sayfa isi iptal edebildi",
                   json.loads(c.read().decode())["durum"] == "iptal")
            r = isciyi_kostur()
            ok("iptal edilmis isi isci DIRILTMIYOR",
               r.returncode == 0 and "IPTAL EDILMIS" in r.stdout,
               (r.stdout + r.stderr)[-300:])

            # --- olmayan is ------------------------------------------------
            sahte = P.eslestirme_dizesi("00000000000X", anahtar)
            r = subprocess.run(
                [sys.executable, "-u", str(KOK / "src/is_isci.py"),
                 "--eslestirme", sahte, "--sunucu", adres,
                 "--kok", str(GECICI / "kosum"), "--yalniz-dogrula"],
                capture_output=True, text=True, encoding="utf-8", timeout=120)
            ok("olmayan is kodu ACIK bir hata veriyor (sessizce beklemiyor)",
               r.returncode != 0 and "bulunamadi" in (r.stdout + r.stderr),
               (r.stdout + r.stderr)[-300:])
    finally:
        try:
            surec.stdin.close()
            surec.wait(timeout=15)
        except Exception:  # noqa: BLE001
            surec.kill()

print("G) Asama kosturma: gunluk, hata kuyrugu, IPTAL")
# Bu, iscinin en riskli parcasi: alt surec + yoklama dongusu. Gercek asamalar
# saatler surdugu icin burada SAHTE asama betikleri kullaniliyor; olculen sey
# dongunun kendisidir (cikti akiyor mu, hata kuyrugu geliyor mu, iptal
# edildiginde alt surec GERCEKTEN durduruluyor mu).
if not ISCI_OK:
    print("  [ATLANDI] is_isci yok")
else:
    sahte_kaynak = GECICI / "sahte_kaynak"
    (sahte_kaynak / "src").mkdir(parents=True, exist_ok=True)
    (sahte_kaynak / "src" / "iyi.py").write_text(
        "print('asama calisti')\n", encoding="utf-8")
    (sahte_kaynak / "src" / "kotu.py").write_text(
        "import sys\n"
        "for i in range(40): print(f'satir {i}')\n"
        "print('SON SATIR: sebep burada', file=sys.stderr)\n"
        "sys.exit(7)\n", encoding="utf-8")
    (sahte_kaynak / "src" / "uzun.py").write_text(
        "import time, sys\n"
        "print('basladim', flush=True)\n"
        "time.sleep(120)\n", encoding="utf-8")

    class SahteSunucu:
        """Ag yok: yalnizca iscinin kullandigi iki yontem."""

        def __init__(self, durum="bekliyor"):
            self.durum = durum
            self.ilerlemeler = []

        def yoklama(self):
            return {"durum": self.durum, "girdi_var": True}

        def ilerleme_yaz(self, durum=None, ilerleme_b64=None):
            self.ilerlemeler.append((durum, ilerleme_b64))
            return {"durum": durum or self.durum}

    def isci_kur(ss):
        # akis=io.StringIO: alt surecin ciktisi testin ekranini doldurmasin
        # (gercekte sys.stdout'a akiyor; "gunluk dosyasi yazildi mi" ayrica
        # denetleniyor).
        return W.Isci(ss, os.urandom(32), sahte_kaynak, GECICI / "asama_kok",
                      hizli=True, gnina=False, yoklama_sn=5,
                      gunluk=lambda *a: None, akis=io.StringIO())

    ss = SahteSunucu()
    i1 = isci_kur(ss)
    kod_ = i1.asama_kostur("iyi.py", [], 1, "Sahte asama", 10, dict(os.environ))
    gunluk = (GECICI / "asama_kok" / "isci_gunlukleri" / "asama1_iyi.log")
    ok("basarili asama 0 donuyor ve gunluk dosyasi yaziliyor",
       kod_ == 0 and gunluk.exists()
       and "asama calisti" in gunluk.read_text(encoding="utf-8", errors="replace"))
    ok("asama basinda ILERLEME sunucuya yazildi", len(ss.ilerlemeler) >= 1)

    try:
        isci_kur(SahteSunucu()).asama_kostur(
            "kotu.py", [], 4, "Dusen asama", 55, dict(os.environ))
        ok("dusen asama HATA atiyor", False, "atmadi")
    except W.AsamaHatasi as e:
        ok("dusen asama HATA atiyor", True)
        ok("hatada cikis kodu ve son satirlar var",
           e.kod == 7 and "SON SATIR: sebep burada" in e.kuyruk, e.kuyruk[-120:])
        ok("hata kuyrugu KIRPILMIS (butun gunluk degil, son satirlar)",
           "satir 0" not in e.kuyruk and "satir 39" in e.kuyruk)

    # IPTAL: sunucu 'iptal' derse alt surec GERCEKTEN durdurulmali.
    ss2 = SahteSunucu("iptal")
    t0 = time.time()
    try:
        isci_kur(ss2).asama_kostur("uzun.py", [], 4, "Uzun asama", 55,
                                   dict(os.environ))
        ok("iptal edilince asama durduruluyor", False, "Iptal atilmadi")
    except W.Iptal:
        gecen = time.time() - t0
        ok("iptal edilince asama durduruluyor (120 sn beklemiyor)",
           gecen < 45, f"{gecen:.1f} sn")
    except W.AsamaHatasi as e:  # noqa: BLE001
        ok("iptal edilince asama durduruluyor", False, f"AsamaHatasi: {e}")

print("H) Devam paketi: Colab kapanirsa is bastan kosmasin (A57/5)")
# NE OLCULUYOR: isci gercek bir Worker'a devam paketi birakiyor mu, paket
# SIFRELI mi, agir klasorler disarida mi, ve YENI bir isci onu indirip
# dogru asamadan devam edebiliyor mu. Metin aramasi yok: calisma agaci
# gercekten kuruluyor, siliniyor ve geri geliyor.
if not (node and PY_OK and ISCI_OK):
    print("  [ATLANDI] node / Python sifreleme / isci yok: devam paketi KOSMADI")
else:
    import urllib.request as _ur2

    D = importlib.import_module("devam_paketi")
    d_bilgi = GECICI / "devam_is.json"
    d_girdi = GECICI / "devam_girdi.json"
    d_girdi.write_text(json.dumps({
        "surum": 1, "hedef": "egfr",
        "ligandlar": [{"ad": "aspirin", "smiles": "CC(=O)Oc1ccccc1C(=O)O"}],
        "yan_hedefler": []}, ensure_ascii=False), encoding="utf-8")

    d_surec = subprocess.Popen(
        [node, "--no-warnings", str(KOK / "sunucu/test/yerel_sunucu.mjs"),
         "--port", "0", "--hazirla", str(d_bilgi), "--girdi", str(d_girdi)],
        stdout=subprocess.PIPE, stdin=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8")
    try:
        d_ilk = (d_surec.stdout.readline() or "").strip()
        ok("devam denemesi icin yerel Worker kalkti", d_ilk.startswith("HAZIR "),
           d_ilk or "")
        if d_ilk.startswith("HAZIR "):
            b = json.loads(d_bilgi.read_text(encoding="utf-8"))
            d_adres, d_kod = b["adres"], b["kod"]
            d_anahtar = P.base32_coz(b["anahtar_b32"])
            d_yaz_tok, d_isci_tok = P.belirtecler(d_anahtar)

            # --- sahte ama GERCEKCI bir calisma agaci ---------------------
            # Dosyalar `devam_paketi.ASAMA_GIRDILERI`nin istedikleri: bu
            # tablo projenin kendi tek kaynagi, test kendi listesini
            # uydurmuyor.
            d_kok = GECICI / "devam_kok"
            agac = d_kok / "egfr"
            for yol, icerik in (
                    ("interim/cmnpd_standardized.csv", "smiles,ad\nCCO,a\n"),
                    ("interim/bbb_filtered_cmnpd.csv", "smiles\nCCO\n"),
                    ("interim/dl_selected_candidates.csv", "ligand_id\na\n"),
                    ("results/docking_results.csv", "ligand_id,vina\na,-7.1\n"),
                    ("docking/docking_poses_best.sdf", "poz\n$$$$\n"),
                    ("docking/yarim/plip/a_1.json", '{"kismi": true}'),
                    # Bunlar AGIR ve asama 5 yeniden uretiyor: pakete
                    # GIRMEMELI.
                    ("docking/plip/a_rapor.xml", "<plip/>" + "x" * 2000),
                    ("docking/complexes/a.pdb", "ATOM" + "y" * 3000)):
                f = agac / yol
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(icerik, encoding="utf-8")

            class _SahteIsci:
                """Gercek Isci'nin devam paketinin kullandigi KADARI."""
                def __init__(self):
                    self.s = W.Sunucu(d_adres, d_kod, d_isci_tok)
                    self.anahtar = d_anahtar
                    self.kok = d_kok
                    self.uyarilar = []
                    self.satirlar = []
                def yaz(self, m):
                    self.satirlar.append(str(m))

            isci1 = _SahteIsci()
            boyut = W.devam_paketi_yaz(isci1, "egfr")
            ok("isci devam paketini sunucuya BIRAKTI",
               isinstance(boyut, int) and boyut > 0,
               f"{boyut} / {isci1.satirlar}")

            # Kunye boyutu gosteriyor mu?
            with _ur2.urlopen(f"{d_adres}/v1/is/{d_kod}", timeout=30) as c:
                d_k = json.loads(c.read().decode("utf-8"))
            ok("kunye devam paketinin boyutunu soyluyor",
               d_k.get("ara_boyut") == boyut, str(d_k.get("ara_boyut")))

            # --- paket SIFRELI mi, icinde ne var? -------------------------
            d_istek = _ur2.Request(f"{d_adres}/v1/is/{d_kod}/ara",
                                   headers={"x-onko-anahtar": d_isci_tok})
            with _ur2.urlopen(d_istek, timeout=30) as c:
                d_ham = c.read()
            ok("sunucudaki paket DUZ ZIP DEGIL (sifreli)",
               not d_ham.startswith(b"PK"), d_ham[:4].hex())
            d_zip = P.coz(d_anahtar, "ara", d_ham)
            ok("ayni anahtarla cozulunce ZIP cikiyor", d_zip.startswith(b"PK"))

            import zipfile as _zf
            d_liste = _zf.ZipFile(io.BytesIO(d_zip)).namelist()
            ok("pakette kismi kayitlar VAR (asama 5 bastan kosmasin)",
               "egfr/docking/yarim/plip/a_1.json" in d_liste, str(d_liste))
            ok("pakette pozlar VAR (pahali olan sey bu)",
               "egfr/docking/docking_poses_best.sdf" in d_liste)
            ok("AGIR plip/ pakete GIRMEDI (asama 5 yeniden uretiyor)",
               not any(a.startswith("egfr/docking/plip/") for a in d_liste),
               str([a for a in d_liste if "/plip/" in a]))
            ok("AGIR complexes/ pakete GIRMEDI",
               not any(a.startswith("egfr/docking/complexes/") for a in d_liste))
            ok("pakette kunye var (hangi hedef, hangi asamalar bitti)",
               D.KUNYE_ADI in d_liste)

            # --- YENI isci: agaci sil, paketten geri getir ----------------
            import shutil as _sh
            _sh.rmtree(agac)
            ok("calisma agaci gercekten silindi", not agac.exists())

            isci2 = _SahteIsci()
            d_geri = W.devam_paketi_al(isci2, "egfr")
            ok("yeni isci devam paketini indirip ACTI",
               isinstance(d_geri, dict) and d_geri.get("hedef") == "egfr",
               f"{d_geri} / {isci2.satirlar}")
            ok("silinen dosyalar GERI GELDI",
               (agac / "results/docking_results.csv").is_file()
               and (agac / "docking/yarim/plip/a_1.json").is_file())
            ok("atilan agir klasorler geri GELMEDI (zaten pakette yoktu)",
               not (agac / "docking/plip").exists())

            # --- hangi asamadan devam edilecek? ---------------------------
            surulebilir = D.devam_edilebilir_asamalar(d_kok, "egfr")
            ok("devam edilecek asama DISKE bakilarak bulunuyor",
               max(surulebilir) == 6, str(surulebilir))

            # --- BASKA HEDEFIN paketi sessizce kullanilmaz ----------------
            isci3 = _SahteIsci()
            d_baska = W.devam_paketi_al(isci3, "maob")
            ok("baska hedefin devam paketi KULLANILMIYOR", d_baska is None)
            ok("ve bunun SEBEBI kullaniciya yaziliyor",
               any("baska bir hedefe ait" in u for u in isci3.uyarilar),
               str(isci3.uyarilar))

            # --- paket YOKSA sessizce bastan baslanir ---------------------
            d_bos = GECICI / "devam_bos.json"
            d_bos_girdi = GECICI / "devam_bos_girdi.json"
            d_bos_girdi.write_text(d_girdi.read_text(encoding="utf-8"),
                                   encoding="utf-8")
            s2 = subprocess.Popen(
                [node, "--no-warnings", str(KOK / "sunucu/test/yerel_sunucu.mjs"),
                 "--port", "0", "--hazirla", str(d_bos),
                 "--girdi", str(d_bos_girdi)],
                stdout=subprocess.PIPE, stdin=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, encoding="utf-8")
            try:
                i2 = (s2.stdout.readline() or "").strip()
                if i2.startswith("HAZIR "):
                    bb = json.loads(d_bos.read_text(encoding="utf-8"))
                    ak = P.base32_coz(bb["anahtar_b32"])
                    _, it = P.belirtecler(ak)

                    class _Bos(_SahteIsci):
                        def __init__(self):
                            self.s = W.Sunucu(bb["adres"], bb["kod"], it)
                            self.anahtar = ak
                            self.kok = GECICI / "devam_bos_kok"
                            self.uyarilar = []
                            self.satirlar = []

                    bos_isci = _Bos()
                    ok("devam paketi YOKSA hata vermiyor, None donuyor",
                       W.devam_paketi_al(bos_isci, "egfr") is None)
                    ok("ve 404 icin gereksiz uyari YAZMIYOR",
                       not any("sorulamadi" in m for m in bos_isci.satirlar),
                       str(bos_isci.satirlar))
                    # Paketlenecek hicbir sey yokken de cokmemeli.
                    ok("paketlenecek sey yokken devam paketi yazmak COKMUYOR",
                       W.devam_paketi_yaz(bos_isci, "egfr") is None)
            finally:
                s2.stdin.close()
                s2.terminate()
                s2.wait(timeout=20)
    finally:
        d_surec.stdin.close()
        d_surec.terminate()
        d_surec.wait(timeout=20)

# ---------------------------------------------------------------------------
# D5) ASAMA 0'IN GIRDI KAPISI — isci bu kapiya takilmamali
#     (A57 sonrasi, 24 Aralik 2026; GERCEK UCTAN UCA KOSUMDA OLCULDU)
#
# OLCULEN KUSUR: ilk gercek Colab kosumu asama 0'da durdu. Sebep: isci
# molekulleri asama 0'DAN SONRA yaziyor (RDKit'i o asama kuruyor, SMILES'lar
# ancak ondan sonra GERCEKTEN okunabiliyor), ama `00_setup.py` "input/
# klasorunde kutuphane yok" deyip cikis kodu 1 donuyordu. `--girdi-gerekli`
# bayragi tam bu ayrimi yapmak icin vardi ve erken denetim ona bakiyordu;
# `ready` ise BAKMIYORDU, yani bayraksiz cagiran da dusuyordu.
#
# NEDEN AST: "su cagri kaynakta gecmiyor" diye metin aramak kusur 16'nin
# dersidir (yorum satirindaki bir kelime denetimi kandirir). Asama 0 bu
# bilgisayarda hic kosmuyor -- Windows'ta AutoDock Vina yok, betik en basta
# cikis kodu 2 ile reddediyor -- bu yuzden burada KARARIN YAPISI AST ile
# dogrulaniyor; davranisin kendisi gercek kosumda olculdu.
print("\nD5) Asama 0'in girdi kapisi")
import ast as _ast  # noqa: E402

_kaynak0 = (KOK / "src" / "00_setup.py").read_text(encoding="utf-8")
_agac0 = _ast.parse(_kaynak0)


def _adlar(dugum):
    return {n.id for n in _ast.walk(dugum) if isinstance(n, _ast.Name)}


def _nitelikler(dugum):
    return {f"{n.value.id}.{n.attr}"
            for n in _ast.walk(dugum)
            if isinstance(n, _ast.Attribute) and isinstance(n.value, _ast.Name)}


_atamalar = {}
for _d in _ast.walk(_agac0):
    if isinstance(_d, _ast.Assign):
        for _h in _d.targets:
            if isinstance(_h, _ast.Name):
                _atamalar.setdefault(_h.id, []).append(_d)

_kb = _atamalar.get("kutuphane_bloklar", [])
ok("asama 0'da 'kutuphane_bloklar' TEK bir yerde kuruluyor (A48: tek kaynak)",
   len(_kb) == 1, f"{len(_kb)} atama")

if len(_kb) == 1:
    _deger = _kb[0].value
    ok("'kutuphane_bloklar' hem kutuphanenin yokluguna hem BAYRAGA bakiyor",
       "girdi_var" in _adlar(_deger)
       and "args.girdi_gerekli" in _nitelikler(_deger),
       _ast.dump(_deger)[:140])
    ok("'kutuphane_bloklar' yokluk kosulunu TERSLIYOR (not girdi_var)",
       any(isinstance(n, _ast.UnaryOp) and isinstance(n.op, _ast.Not)
           and "girdi_var" in _adlar(n)
           for n in _ast.walk(_deger)))

_rd = _atamalar.get("ready", [])
ok("asama 0'da 'ready' TEK bir yerde kuruluyor", len(_rd) == 1, f"{len(_rd)} atama")
if len(_rd) == 1:
    # A30'UN OLGUSU KORUNDU. "Asama 1 SU AN kosabilir mi?" sorusu kutuphaneyi
    # hala sayiyor (18 Aralik 2026'da olculen kusur bunu gerektirdi). Kusur 44
    # bu olguyu degistirmekle degil, CIKIS KODUNU ona baglamakla ilgiliydi:
    # olgu bayragi bilmez, karar bilir.
    ok("'ready' A30'un olgusunu koruyor (hala 'girdi_var'a bakiyor)",
       "girdi_var" in _adlar(_rd[0].value), _ast.dump(_rd[0].value)[:140])

_bcg = _atamalar.get("bu_cagri_gecti", [])
ok("asama 0'da 'bu_cagri_gecti' TEK bir yerde kuruluyor (A48)",
   len(_bcg) == 1, f"{len(_bcg)} atama")
if len(_bcg) == 1:
    ok("'bu_cagri_gecti' 'kutuphane_bloklar'i okuyor",
       "kutuphane_bloklar" in _adlar(_bcg[0].value),
       _ast.dump(_bcg[0].value)[:140])
    ok("'bu_cagri_gecti' DOGRUDAN 'girdi_var'a bakmiyor (karar, olgu degil)",
       "girdi_var" not in _adlar(_bcg[0].value),
       _ast.dump(_bcg[0].value)[:140])

# KUSUR 44'NIN TA KENDISI: cikis kodu `ready`ye bagliydi, `ready` ise bayragi
# bilmeyen bir olgudur; bu yuzden "dosyayi sonra koyacagim" diyen cagiran da
# dusuyordu. Artik cikis kodu KARARA bagli.
_cikislar = [n for n in _ast.walk(_agac0)
             if isinstance(n, _ast.Call) and isinstance(n.func, _ast.Attribute)
             and n.func.attr == "exit" and isinstance(n.func.value, _ast.Name)
             and n.func.value.id == "sys" and n.args]
_son_cikis = max(_cikislar, key=lambda c: c.lineno) if _cikislar else None
ok("asama 0 sys.exit ile bitiyor", _son_cikis is not None)
if _son_cikis is not None:
    _ca = _adlar(_son_cikis)
    ok("cikis kodu 'bu_cagri_gecti'ye bagli", "bu_cagri_gecti" in _ca,
       str(sorted(_ca)))
    ok("cikis kodu artik 'ready'ye bagli DEGIL (kusurun kendisi buydu)",
       "ready" not in _ca, str(sorted(_ca)))

# Eksiklik raporundaki "ASAMA 1 CALISMAZ" satiri da ayni karara bagli olmali.
_blok_if = [n for n in _ast.walk(_agac0)
            if isinstance(n, _ast.If) and isinstance(n.test, _ast.Name)
            and n.test.id == "kutuphane_bloklar"
            and any("bloklayan.append" in _nitelikler(_g) or
                    (isinstance(_g, _ast.Expr) and isinstance(_g.value, _ast.Call)
                     and "bloklayan.append" in _nitelikler(_g.value))
                    for _g in _ast.walk(n))]
ok("'ASAMA 1 CALISMAZ' satiri da 'kutuphane_bloklar'a bagli",
   len(_blok_if) >= 1, f"{len(_blok_if)} blok")

# DURUSTLUK: kutuphanenin gercekten var olup olmadigi ozete HALA yaziliyor.
# Kapiyi gevsetmek, olguyu gizlemek demek degil.
_ozet_alan = [n for n in _ast.walk(_agac0)
              if isinstance(n, _ast.Constant) and n.value == "girdi_kutuphanesi_var"]
ok("ozet hala 'girdi_kutuphanesi_var' olgusunu kaydediyor (olgu gizlenmedi)",
   len(_ozet_alan) >= 1, f"{len(_ozet_alan)} gecis")

# --- Iscinin tarafi: sira ve bayraklar -------------------------------------
_kaynakI = (KOK / "src" / "is_isci.py").read_text(encoding="utf-8")
_agacI = _ast.parse(_kaynakI)
_fn = next((n for n in _ast.walk(_agacI)
            if isinstance(n, _ast.FunctionDef) and n.name == "isi_kostur"), None)
ok("is_isci.py'de 'isi_kostur' bulundu", _fn is not None)

if _fn is not None:
    _asama_cagrilari = [n for n in _ast.walk(_fn)
                        if isinstance(n, _ast.Call)
                        and isinstance(n.func, _ast.Attribute)
                        and n.func.attr == "asama_kostur"]
    _ilk = min(_asama_cagrilari, key=lambda c: c.lineno) if _asama_cagrilari else None
    ok("isi_kostur asama betiklerini asama_kostur ile cagiriyor",
       _ilk is not None, f"{len(_asama_cagrilari)} cagri")

    if _ilk is not None:
        _sabitler = {n.value for n in _ast.walk(_ilk)
                     if isinstance(n, _ast.Constant) and isinstance(n.value, str)}
        ok("asama 0 cagrisi '--install-deps' veriyor",
           "--install-deps" in _sabitler, str(sorted(_sabitler))[:140])
        # SOZLESME: isci bu bayragi VERMEZ, cunku molekulleri asama 0'dan
        # SONRA yaziyor. Verirse asama 0 hakli olarak duser.
        ok("asama 0 cagrisi '--girdi-gerekli' VERMIYOR (sozlesme)",
           "--girdi-gerekli" not in _sabitler, str(sorted(_sabitler))[:140])

        # SIRA: once asama 0, SONRA molekul dosyasi. Bu sira kusurun sebebiydi
        # ve bilerek boyle; tersine cevrilirse SMILES'lar RDKit'siz yazilir.
        _yazma = [n for n in _ast.walk(_fn)
                  if isinstance(n, _ast.Call)
                  and isinstance(n.func, _ast.Attribute)
                  and n.func.attr == "write_text"
                  and isinstance(n.func.value, _ast.Name)
                  and n.func.value.id == "smi"]
        ok("molekul dosyasi 'smi.write_text' ile yaziliyor", len(_yazma) == 1,
           f"{len(_yazma)} yazma")
        if _yazma:
            ok("molekuller asama 0'DAN SONRA yaziliyor (kusurun sebebi: bilerek)",
               _yazma[0].lineno > _ilk.lineno,
               f"asama0 satir {_ilk.lineno}, yazma satir {_yazma[0].lineno}")


# ---------------------------------------------------------------------------
# D6) ISCININ CAGIRDIGI BETIKLER VE BAYRAKLAR GERCEKTEN VAR MI
#     (Kusur 44'nin KARDESLERI, 24 Aralik 2026)
#
# Kusur 44'nin kalibi suydu: isci bir asama betigini cagiriyor, betik komut
# satirindan cagrildigini varsayiyor ve sifirdan farkli bir kodla cikiyor.
# Ayni kalibin iki kardesi daha var ve ikisi de YALNIZCA gercek kosumda
# gorunur, cunku yerel testler asama betiklerini TAKLIT ediyor:
#   * betigin adi degisirse (ornek: 02_admet.py -> 02_bbb_admet.py) isci onu
#     bulamaz; aradaki fark hicbir testte gorunmez.
#   * isci bir bayrak veriyor ama betik onu tanimiyorsa argparse cikis kodu 2
#     verir ve kosum o asamada olur.
# Ikisi de burada, gercek dosyalara ve gercek argparse tanimlarina bakilarak
# denetleniyor.
print("\nD6) Iscinin cagirdigi betikler ve bayraklar")

_SRC = KOK / "src"
_isci_agac = _ast.parse((_SRC / "is_isci.py").read_text(encoding="utf-8"))


def _liste_degeri(ad, agac):
    for _n in _ast.walk(agac):
        if isinstance(_n, _ast.Assign) and any(
                isinstance(_t, _ast.Name) and _t.id == ad for _t in _n.targets):
            return _n.value
    return None


_as_dugum = _liste_degeri("ASAMALAR", _isci_agac)
ok("is_isci.py'de ASAMALAR listesi bulundu", _as_dugum is not None)

_asamalar = []
if _as_dugum is not None:
    for _el in _as_dugum.elts:
        _asamalar.append((_el.elts[0].value, _el.elts[1].value))
ok("ASAMALAR 8 asama tasiyor (0-7)", len(_asamalar) == 8, str(len(_asamalar)))

# 1) Her betik GERCEKTEN diskte var mi?
_eksik = [b for _, b in _asamalar if not (_SRC / b).exists()]
ok("iscinin cagirdigi butun asama betikleri diskte VAR",
   not _eksik, f"eksik: {_eksik}")
ok("asama disi 'ligand_defteri.py' da diskte VAR",
   (_SRC / "ligand_defteri.py").exists())

# 2) run_all.py ayni asamaya AYNI betigi mi veriyor? Ikisi ayrismissa biri
#    yanlis asamayi kosturur ve kimse fark etmez.
_ra_agac = _ast.parse((_SRC / "run_all.py").read_text(encoding="utf-8"))
_st = _liste_degeri("STAGES", _ra_agac)
_stages = {}
if _st is not None and isinstance(_st, _ast.Dict):
    for _k, _v in zip(_st.keys, _st.values):
        if isinstance(_k, _ast.Constant):
            _stages[_k.value] = _v.elts[0].value
_ayrik = [(n, b, _stages.get(n)) for n, b in _asamalar if _stages.get(n) != b]
ok("isci ve run_all.py her asamaya AYNI betigi veriyor",
   not _ayrik, f"ayrisan: {_ayrik}")

# 3) Iscinin verdigi bayraklari betikler TANIYOR mu? (argparse cikis kodu 2)
def _tanidigi_bayraklar(dosya):
    _t = _ast.parse((_SRC / dosya).read_text(encoding="utf-8"))
    _b, _yrd = set(), False
    for _n in _ast.walk(_t):
        if isinstance(_n, _ast.Call) and isinstance(_n.func, _ast.Attribute):
            if _n.func.attr == "add_argument":
                for _a in _n.args:
                    if isinstance(_a, _ast.Constant) and isinstance(_a.value, str) \
                       and _a.value.startswith("-"):
                        _b.add(_a.value)
            elif _n.func.attr == "hedef_bayragi_ekle":
                _yrd = True
    if _yrd:
        _b.add("--hedef")          # C.hedef_bayragi_ekle ekliyor
    return _b


_tanir = {b: _tanidigi_bayraklar(b) for _, b in _asamalar}
_tanir["ligand_defteri.py"] = _tanidigi_bayraklar("ligand_defteri.py")

ok("her asama betigi '--hedef' bayragini taniyor",
   all("--hedef" in v for v in _tanir.values()),
   str([k for k, v in _tanir.items() if "--hedef" not in v]))

_fn_k = next((n for n in _ast.walk(_isci_agac)
              if isinstance(n, _ast.FunctionDef) and n.name == "isi_kostur"), None)
ok("isi_kostur bulundu (bayrak taramasi icin)", _fn_k is not None)

if _fn_k is not None:
    # asama 0: dogrudan cagrinin kendi listesi
    _c0 = min((n for n in _ast.walk(_fn_k)
               if isinstance(n, _ast.Call) and isinstance(n.func, _ast.Attribute)
               and n.func.attr == "asama_kostur"), key=lambda c: c.lineno)
    _b0 = {n.value for n in _ast.walk(_c0)
           if isinstance(n, _ast.Constant) and isinstance(n.value, str)
           and n.value.startswith("--")}
    _bilinmeyen0 = sorted(_b0 - _tanir["00_setup.py"])
    ok("asama 0'a verilen BUTUN bayraklari 00_setup.py taniyor",
       not _bilinmeyen0, f"tanimayan: {_bilinmeyen0}")

    # asama N'ye ozel bayraklar: `if/elif no == N:` dallari
    _betik = dict(_asamalar)
    _kotu = []
    for _d in _ast.walk(_fn_k):
        if not isinstance(_d, _ast.If):
            continue
        _t = _d.test
        if not (isinstance(_t, _ast.Compare) and isinstance(_t.left, _ast.Name)
                and _t.left.id == "no" and len(_t.comparators) == 1
                and isinstance(_t.comparators[0], _ast.Constant)):
            continue
        _n = _t.comparators[0].value
        # YALNIZCA bu dalin GOVDESI. `_ast.walk(_d)` demek, `elif` zincirinin
        # tamamina girmek demektir (elif, If dugumunun `orelse`'unda durur) --
        # o zaman asama 3'un bayraklari asama 1'in dalinda gorunur ve denetim
        # yanlis yere "tanimiyor" der. Bu, denetimi KOSTURUNCA bulundu.
        _bay = {c.value for _g in _d.body for c in _ast.walk(_g)
                if isinstance(c, _ast.Constant)
                and isinstance(c.value, str) and c.value.startswith("--")}
        _hedefb = _betik.get(_n)
        if _hedefb:
            _bilinmeyen = sorted(_bay - _tanir.get(_hedefb, set()))
            if _bilinmeyen:
                _kotu.append((_n, _hedefb, _bilinmeyen))
    ok("asamaya OZEL bayraklari da hedef betikler taniyor",
       not _kotu, f"tanimayan: {_kotu}")


# ---------------------------------------------------------------------------
# D7) YAPISTIRMA BOZULMALARI (A59 madde 4, 24 Aralik 2026)
#
# NEDEN: kullanici dizeyi Colab'daki GIZLI kutuya yapistiriyor; orada yazdigi
# sey gorunmez, yani bir harf eksik gittigini goremez. Eski davranis bozuk her
# yapistirmaya "Eslestirme dizesi 'KOD.ANAHTAR' biciminde olmali" diyordu:
# dogru ama kullaniciya NE yapacagini soylemiyordu, ve adresin tamamini
# yapistirmak gibi tamamen kurtarilabilir bir hatayi da reddediyordu.
#
# Burada uc sey olculuyor:
#   (a) hangi bozulmalar SESSIZCE duzeltiliyor,
#   (b) duzeltilemeyenlerde mesaj SEBEBI yaziyor mu,
#   (c) tarayici tarafi (docs/hesapla-sifre.js) ile Python tarafi AYNI karari
#       veriyor mu -- sayfanin kabul ettigi bir dizeyi isci reddederse
#       kullanici cikmaza girer, tersi de olur.
# ---------------------------------------------------------------------------
print("\nD7) Yapistirma bozulmalari (A59/4)")

_A32 = bytes(range(32))
try:
    import is_sifre as _S7
    _DIZE = _S7.eslestirme_dizesi("ABCDEFGHJKMN", _A32)
    _ANAHTAR_B32 = _S7.base32_kodla(_A32)
except Exception as _e7:  # noqa: BLE001
    _S7, _DIZE, _ANAHTAR_B32 = None, "", ""
    ok("is_sifre okunabildi (D7 kosabilsin)", False, repr(_e7))

# (ad, girdi, beklenen) -- beklenen True ise KABUL edilmeli, metinse hata
# mesajinda o metin GECMELI.
_YAPISTIRMALAR = [
    ("duz dize", _DIZE, True),
    ("adresin tamami (#'li)", "https://onkosilico.me/hesapla.html#" + _DIZE, True),
    ("tirnak icinde", '"' + _DIZE + '"', True),
    ("iki satira bolunmus", _DIZE[:20] + "\n" + _DIZE[20:], True),
    ("sondaki nokta", _DIZE + ".", True),
    ("bastaki nokta", "." + _DIZE, True),
    ("ikilenmis nokta", _DIZE.replace(".", ".."), True),
    ("bastaki-sondaki bosluk", "  " + _DIZE + "  ", True),
    ("kucuk harf", _DIZE.lower(), True),
    ("parantez icinde", "(" + _DIZE + ")", True),
    ("bos yapistirma", "", "bos geldi"),
    ("noktasi hic yok", _DIZE.replace(".", ""), "NOKTA yok"),
    ("iki kez yapistirilmis", _DIZE + _DIZE, "nokta var"),
    ("anahtar yarim kalmis", _DIZE[:-5], "52 karakter olmali"),
    ("yanina metin karismis", "Dize: " + _DIZE, "Is kodu 12 karakter"),
]

_PY_KARAR = {}
if _S7 is not None:
    for _ad, _girdi, _bek in _YAPISTIRMALAR:
        try:
            _k, _a = _S7.eslestirme_coz(_girdi)
            _PY_KARAR[_ad] = True
            ok(f"PY duzeltiyor: {_ad}",
               _bek is True and _k == "ABCDEFGHJKMN" and _a == _A32,
               "kabul edildi ama reddedilmeliydi" if _bek is not True else "kod/anahtar tutmadi")
        except ValueError as _e7:
            _PY_KARAR[_ad] = False
            if _bek is True:
                ok(f"PY duzeltiyor: {_ad}", False, str(_e7))
            else:
                ok(f"PY reddetti ve SEBEBINI yazdi: {_ad}", _bek in str(_e7), str(_e7))
            # Colab ciktisi kaydedilir ve paylasilabilir: hata metni anahtarin
            # kendisini ASLA tasimamali.
            ok(f"hata metninde anahtar YOK: {_ad}", _ANAHTAR_B32[:12] not in str(_e7))

# --- (c) iki taraf ayni mi -------------------------------------------------
if not (node and _S7 is not None):
    print("  [ATLANDI] node yok: tarayici tarafi KOSMADI (bu 'gecti' DEGILDIR)")
else:
    _d7j = GECICI / "d7_yapistirmalar.json"
    _d7j.write_text(json.dumps([[a, g] for a, g, _ in _YAPISTIRMALAR]), encoding="utf-8")
    _d7m = GECICI / "d7_dene.mjs"
    _d7m.write_text(
        "import { readFileSync } from 'node:fs';\n"
        "const S = await import(" + json.dumps((KOK / "docs/hesapla-sifre.js").as_uri()) + ");\n"
        "const liste = JSON.parse(readFileSync(" + json.dumps(str(_d7j)) + ", 'utf8'));\n"
        "const sonuc = {};\n"
        "for (const [ad, girdi] of liste) {\n"
        "  try { const r = S.eslestirme_coz(girdi); sonuc[ad] = r.kod; }\n"
        "  catch (e) { sonuc[ad] = { hata: String(e.message) }; }\n"
        "}\n"
        "console.log(JSON.stringify(sonuc));\n", encoding="utf-8")
    _r7 = subprocess.run([node, "--no-warnings", str(_d7m)], capture_output=True,
                         text=True, encoding="utf-8", timeout=120)
    ok("tarayici modulu D7 girdilerini kosturdu", _r7.returncode == 0,
       (_r7.stderr or _r7.stdout)[-400:])
    if _r7.returncode == 0:
        _js = json.loads(_r7.stdout.strip().splitlines()[-1])
        _ayrilan = [a for a, _, _ in _YAPISTIRMALAR
                    if (_js.get(a) == "ABCDEFGHJKMN") != _PY_KARAR.get(a)]
        ok("tarayici ve Python AYNI dizeleri kabul ediyor",
           not _ayrilan, f"ayrilan: {_ayrilan}")
        _sizan = [a for a, v in _js.items()
                  if isinstance(v, dict) and _ANAHTAR_B32[:12] in v["hata"]]
        ok("tarayicinin hata metinlerinde de anahtar YOK", not _sizan, str(_sizan))

# --- A59/1 ve A59/3: sayfa tarafi -----------------------------------------
_h5 = oku("docs/hesapla.html")
# Y4 yan bulgusu (25 Aralik 2026): hedef eslesmeyince uyari kutusu
# gizleniyordu ama METNI iceride kaliyordu -- onceki hedefin uyarisi.
_juy = oku("docs/hesapla.js")
_blok = _juy.split("if (!h) {", 1)[1].split("return;", 1)[0]
ok("eslesme yoksa uyari METNI de siliniyor",
   '$("hedef-uyari").textContent = ""' in _blok)
ok("eslesme yoksa uyari kutusu gizleniyor",
   'classList.add("gizli")' in _blok)

_j5 = oku("docs/hesapla.js")
ok("A59/1: sayfada 'Colab'i ac' dugmesi var", 'id="colab-ac"' in _h5)
ok("A59/1: dugme hem panoya yaziyor hem defteri aciyor",
   "panoya_yaz()" in _j5 and '$("colab-bag").click()' in _j5)
# NEDEN bu denetim: `await`ten SONRA tarayici artik \"kullanici jesti\" saymaz
# ve yeni sekmeyi engeller. Iki cagri ayni tiklamanin icinde, BEKLEMEDEN
# yapilmali; biri `await`in arkasina duserse dugme sessizce yarim calisir.
ok("A59/1: pano cagrisi BEKLENMEDEN yapiliyor (jest kaybolmasin)",
   re.search(r"const soz = panoya_yaz\(\);\s*\n\s*\$\(\"colab-bag\"\)\.click\(\);", _j5)
   is not None)
ok("A59/1: pano reddedilirse YEDEK duruyor ('Yalnizca kopyala' + dizenin kendisi)",
   'id="kopyala"' in _h5 and 'id="dize"' in _h5 and "panoya yazmayı reddetti" in _j5)
_m5 = re.search(r'<ol class="sirada">(.*?)</ol>', _h5, re.S)
ok("A59/3: yonlendirme numarali bir liste", _m5 is not None)
# `<li>` yerine `<li` sayiliyor: A72'de her bloga `data-dil` ozniteligi
# eklendi ve birebir "<li>" aramasi 0 madde buluyordu. Liste UC maddeydi;
# bozulan denetimin YONTEMIYDI, denetledigi sey degil.
_li5 = len(re.findall(r"<li\b", _m5.group(1))) if _m5 else 0
ok("A59/3: liste UC adim (ac / bas / yapistir)", _li5 == 3, f"{_li5} madde")
ok("A59/3: defter adi/yolu aratmiyor (bagi dugme aciyor)",
   "defter adını aramana gerek yok" in _h5)

# --- A59/4: defter tarafi --------------------------------------------------
_d5 = oku("notebooks/BASLA.ipynb")
ok("A59/4: defter temizlemeyi is_sifre'ye yaptiriyor",
   "eslestirme_duzelt" in _d5)
ok("A59/4: defter kurali KOPYALAMIYOR (tek yer: src/is_sifre.py)",
   "not in eslestirme" not in _d5 and "re.sub" not in _d5)
ok("A59/4: defter Ctrl+V diyor", "Ctrl+V" in _d5)
ok("A59/4: defter hatayi ERKEN ve tek satirda soyluyor",
   "Dize okunamadi" in _d5)
# NOT: .ipynb bir JSON dosyasi, yani icindeki kod satirlari KACISLI duruyor
# (`print(\"...\")`). Ilk yazisimda tirnakli aradim ve denetim haksiz yere
# KALDI; artik tirnaksiz parcalar araniyor. Koşturunca bulundu, okuyarak degil.
ok("defter hala anahtari EKRANA BASMIYOR (yalnizca is kodu)",
   "is kodu   :" in _d5 and "is_kodu)" in _d5
   and re.search(r"print\([^)]*anahtar", _d5) is None)

# --- D7) SONUC KARTI: ELENEN MOLEKUL VE ATLANAN SIRA OKUNABILIYOR MU ----
# OLCULDU (24 Aralik 2026, ilk gercek uctan uca kosum). Sonuc kartindaki
# onizleme isciden gelen OZETI ciziyor ve sutunlari `Object.keys` sirasiyla
# aliyordu. Iki sey okunamiyordu:
#   * Kapida elenen 4 molekul BOMBOS satir gibi duruyordu; sebebi tasiyan
#     `durum` sutunu `ligand_id`'den yedi sutun uzaktaydi. Bos hucre tek
#     basina "sonuc yok" diye okunur -- kusur 35, bu projede 3 kez oldu.
#   * Siralama 1'den 3'e atliyordu. Atlanan numara pozitif kontrole ait
#     (referans siralamaya katilir, aday tablosunda gosterilmez), ama bunu
#     sayfa hicbir yerde SOYLEMIYORDU.
# Denetimler metin uzerinde: bu suitin hesapla.js icin kullandigi bicim bu
# (JS burada kosturulamiyor). Yine de davranisin KENDISI soruluyor, "su
# fonksiyon var mi" degil.
print()
print("D7) Sonuc karti: elenen molekul ve atlanan sira okunabiliyor mu")
_j7 = oku("docs/hesapla.js")
_h7 = oku("docs/hesapla.html")

ok("sebep sutunu kimligin yanina alindi",
   re.search(r'once\s*=\s*\[\s*"ligand_id"\s*,\s*"durum"', _j7) is not None)
ok("durdugu_asama da one alindi", '"durdugu_asama"' in _j7)
ok("sira ham `Object.keys` degil, yeniden duzenlenmis liste",
   re.search(r'const sutunlar = once\.filter', _j7) is not None)
ok("basliklar yeniden duzenlenmis listeden ciziliyor",
   re.search(r'for \(const s of sutunlar\).*createElement\("th"\)', _j7) is not None)
ok("elenen satir 'tamam' disindaki duruma gore isaretleniyor",
   re.search(r'String\(r\.durum\)\s*!==\s*"tamam"', _j7) is not None)
ok("isaret CSS sinifi ekleniyor", 'classList.add("elenmis")' in _j7)
ok("sayfada elenmis satir bicimi tanimli", "tr.elenmis td" in _h7)
# YALNIZCA `sonucu_goster`in govdesi. Once butun dosyanin kalanina
# bakiyordum ve `adaylari_ciz`deki arama kutusu suzgecini gorup yanlis yere
# "satir siliniyor" diyordu -- bu, denetimi KOSTURUNCA bulundu.
_g7 = _j7.split("async function sonucu_goster", 1)[-1]
_g7 = re.split(r"\n(?:async )?function ", _g7, maxsplit=1)[0]
ok("elenen satir SILINMIYOR (yalnizca isaretleniyor)",
   'classList.add("elenmis")' in _g7 and "satirlar.filter" not in _g7)
ok("her satir ciziliyor (suzgecsiz dongu)",
   re.search(r"for \(const r of satirlar\)", _g7) is not None)

ok("okuma notu uretiliyor", "function tablo_okuma_notu" in _j7)
ok("okuma notu cagriliyor", "tablo_okuma_notu(satirlar, elenen)" in _j7)
ok("sayfada notun yeri var", 'id="sonuc-okuma"' in _h7)
ok("not: elenen molekullerin sebebini soyluyor",
   "kapida elendigi icin" in _j7)
ok("not: ligand defterine yonlendiriyor",
   "tum_ligandlar_durum.csv" in _j7)
ok("not: atlanan sirayi POZITIF KONTROLE bagliyor",
   "pozitif" in _j7 and "kontrole" in _j7)
ok("not: referansin neden tabloda olmadigini soyluyor",
   "bir ADAY olmadigi icin" in _j7)
ok("not: ham baslik uyarisi var", "Basliklar ham sutun adlaridir" in _j7)
# Sorun yokken not YAZILMAMALI: her kosumda cikan bir uyari, okunmayan bir
# uyaridir. `parcalar` bos ise ham baslik cumlesi de eklenmiyor.
ok("sorun yoksa not bos kaliyor",
   re.search(r'if \(parcalar\.length\) \{\s*\n\s*parcalar\.push', _j7) is not None)
ok("eksik sira 1..enbuyuk araliginda araniyor",
   re.search(r'for \(let n = 1; n <= siralar\[siralar\.length - 1\]', _j7) is not None)

print("\nD8) A61 madde 1: sekmeler, 'Nasil calisiyor', SSS")
_h8 = oku("docs/hesapla.html")
_j8 = oku("docs/hesapla.js")
_k8 = _json.loads((KOK / "docs/hesapla-hedefler.json").read_text(encoding="utf-8"))

# --- sekmelerin kendisi ----------------------------------------------------
# A62: sekme kodu artik UCUNCU bir dosyada (`docs/sekme.js`) ve ayni kodu
# yayindaki sayfalar da kullaniyor. Bu sayfada yalnizca "hangi sekme" kaldi.
# Sekme davranisinin kendisi `tests/test_tema.py`de olculuyor.
for _ad, _pan in (("Tara", "panel-tara"),
                  ("Sonuçlar", "panel-sonuc"),
                  ("Nasıl çalışıyor", "panel-nasil"),
                  ("Gizlilik ve SSS", "panel-gizlilik")):
    ok(f"sekme bolumu var: {_ad}",
       f'id="{_pan}" class="sekme-bolum" data-sekme="{_ad}"' in _h8)
ok("sekmeleri ortak kod kuruyor (sayfa kendi kopyasini tasimiyor)",
   '<script src="sekme.js" defer></script>' in _h8
   and "function sekmeleri_kur" not in _j8)
# HATA KUTUSU PANELLERIN DISINDA olmali: baska bir sekmedeyken gelen hata
# gizlenirse kullanici sessizce yarim kalmis bir sayfayla kalir.
ok("hata kutusu sekmelerin DISINDA (hep gorunur)",
   _h8.find('id="hata"') < _h8.find('<section id="panel-tara"'))
# PANELLER HTML'DE GIZLI BASLAMAMALI. Tarayicida sayfanin ESKI bir
# kopyasi onbellekte kalabilir (GitHub Pages: max-age=600); yeni HTML +
# eski betik, sekmeleri olan ama hicbiri calismayan bir sayfa demekti.
# Gizlemeyi JS yapiyor: betik kosmazsa sayfa eski haline, tek uzun akisa
# doner ve hicbir bolum kaybolmaz.
_panel_gizli = [p for p in ("panel-sonuc", "panel-nasil", "panel-gizlilik")
                if f'id="{p}"' in _h8
                and 'class="gizli"' in _h8[_h8.index(f'id="{p}"'):
                                           _h8.index(f'id="{p}"') + 160]]
ok("paneller HTML'de gizli BASLAMIYOR (betik kosmazsa sayfa okunur kalir)",
   not _panel_gizli, _panel_gizli)
# SEKME ADI ADRESE YAZILMAZ: adresin "#" kismi eslestirme dizesini, yani
# SIFRE ANAHTARINI tasiyor. Oraya sekme adi yazan bir kod dizeyi bozar ve
# kullanici isini bir daha acamaz.
_sekme_js = oku("docs/sekme.js")
ok("sekme adi ADRESE yazilmiyor (dize bozulmasin)",
   not any(x in _sekme_js for x in ("location.hash", "pushState",
                                    "replaceState")))

# --- is birakilinca ne oluyor ---------------------------------------------
_ise = _j8[_j8.index("function is_ekranini_ac"):_j8.index("// --- ilerleme")]
ok("is birakilinca SONUCLAR sekmesine geciliyor",
   "sekmeyi_ac(SEKME_SONUC)" in _ise)
# A61/1 ONCESI form GIZLENIYORDU; artik "Tara" sekmesinde duruyor.
ok("form artik gizlenmiyor (Tara sekmesinde duruyor)",
   '$("form-bolumu").classList.add' not in _ise)
# Ama ikinci is ayni sayfadan acilamaz: adresteki dize degisirdi ve
# birincinin anahtari GERI GETIRILEMEZDI. Dugme kilitleniyor VE sebebi
# yaziliyor -- sessizce calismayan dugme birakilmiyor.
ok("ikinci is engelleniyor: dugme kilitleniyor",
   '$("olustur").disabled = true' in _ise)
ok("kilidin SEBEBI ekranda yaziyor",
   'id="olustur-kilit"' in _h8 and "olustur-kilit" in _ise
   and "geri getiremez" in _ise)
# Rozeti artik ortak kod koyuyor: bolum `data-rozet` diyorsa serit
# basligina bir yer aciliyor (`sekme.js`), sayfa da oraya yaziyor.
ok("sekme basliginda durum rozeti var",
   'data-rozet="1"' in _h8 and "function rozeti_yaz" in _j8
   and "sekme-rozet" in oku("docs/sekme.js"))
ok("Sonuclar sekmesi is yokken bos degil (ne yapilacagini soyluyor)",
   'id="sonuc-bos"' in _h8 and "Henüz bir iş yok" in _h8)

# --- "Nasil calisiyor" -----------------------------------------------------
for _kap in ("nasil-adimlar", "nasil-kapi", "nasil-bbb-tablo", "nasil-filtre",
             "nasil-eklenmeyen", "nasil-etiket"):
    ok(f"'Nasil calisiyor' kabi sayfada: {_kap}", f'id="{_kap}"' in _h8)
    ok(f"'Nasil calisiyor' kabi JS'te dolduruluyor: {_kap}", _kap in _j8)
# ADIM LISTESI IKINCI KEZ YAZILMADI: ayni kurucu iki <ol> icin kullaniliyor.
ok("adim listesi TEK kurucudan geliyor (ikinci kopya yok)",
   "function adim_listesi_kur" in _j8
   and _j8.count("Teknik ayrıntı: aşama") == 1)
# Bos tablo "veri yok" diye okunur (kusur 35'in ailesi). Tablolar
# cizilmediyse sebebi ekranda yaziyor ve uyari CIZILINCE kalkiyor.
ok("tablolar cizilmediyse sebebi yaziliyor",
   'id="nasil-bos"' in _h8 and "eski bir kopyasını" in _h8
   and '$("nasil-bos").classList.add("gizli")' in _j8)
ok("'Nasil calisiyor' katalogtan ciziliyor (elle yazilmiyor)",
   "nasil_calisiyor_ciz" in _j8 and "nasil_calisiyor" in _j8)
ok("sayfa yerlestirmenin TAHMIN oldugunu yaziyor",
   "laboratuvar sonucu değildir" in _h8 and "tahmindir" in _h8)

# KUNYE: kosum platformu (kusur, 25 Aralik 2026). Sayfanin cizdigi
# kunyede "Koşum platformu" satiri VAR ve degeri kosumun kendi
# kaydindan geliyor; bilinmiyorsa SEBEBI yaziliyor, sayfayi ureten
# makine ise ayri bir satirda duruyor.
# A72/2: pencere SABIT 4000 karakterle kesiliyordu. `kunyeyi_ciz` metinler
# `T()` ile sarilinca uzadi ve son satirlar pencerenin DISINDA kaldi --
# sayfada hicbir sey eksik olmadigi halde dort denetim dustu (olculdu).
# Simdi pencere, islevden SONRAKI islev tanimina kadar gidiyor.
_kun_bas = _j8.index("function kunyeyi_ciz")
_kun_son = _j8.find("\nfunction ", _kun_bas + 10)
_kun = _j8[_kun_bas:_kun_son if _kun_son > _kun_bas else len(_j8)]
ok("kunyede kosum platformu satiri var", '"Koşum platformu"' in _kun)
ok("bilinmiyorsa sebebi yaziliyor (bos birakilmiyor)",
   "bilinmiyor — bu koşumun aşama özetlerinde yazmıyor" in _kun)
ok("sayfayi ureten makine AYRI satirda",
   '"Sayfayı üreten makine"' in _kun and "yayin_platformu" in _kun)
ok("tarih KOSUM tarihi diye sunulmuyor",
   '"Sonuç sayfasının üretim tarihi"' in _kun and '["Tarih", k.tarih]' not in _j8)

_n8 = _k8.get("nasil_calisiyor") or {}
ok("katalogta 'nasil_calisiyor' bolumu var", bool(_n8))
ok("eleme/etiket ayrimi katalogtan geliyor",
   "eleyen" in (_n8.get("eleme_ve_etiket") or {})
   and "etiketleyen" in (_n8.get("eleme_ve_etiket") or {}))
_bbb = _n8.get("bbb_modeli") or {}
ok("BBB modelinin kaynagi, bolmesi ve esigi katalogta (A44'un sayfa tarafi)",
   _bbb.get("veri_kaynagi") and _bbb.get("bolme") and _bbb.get("esik") is not None
   and _bbb.get("veri_adresleri"))
# OLCULEN BASARI (ROC-AUC) SAYFAYA SABIT YAZILMAZ: o sayi modelin egitim
# anina aittir ve kosumun kendi kunyesinde durur. Sabit yazilsaydi baska
# bir kutuphaneyle egitilmis bir modelin basarisi bugunku kosuma mal
# edilirdi.
ok("ROC-AUC sayisi sayfaya SABIT yazilmamis",
   not re.search(r"ROC-AUC\s*[0-9]", _h8)
   and not re.search(r"ROC-AUC\s*[0-9]", _j8))
ok("sayfa olculen basarinin NEREDE oldugunu soyluyor",
   "kunyesinde" in (_bbb.get("olculen_basari_nerede") or "")
   or "künyesinde" in (_bbb.get("olculen_basari_nerede") or ""))
ok("filtre tablosu katalogta ve bos degil",
   isinstance(_n8.get("filtreler"), dict) and len(_n8["filtreler"]) >= 10)
# KURAL 7: kaynagi gosterilemeyen esik esik sayilmaz. Sayfaya cikan her
# filtre satirinin kaynagi OLMAK ZORUNDA.
_kaynaksiz = [k for k, v in (_n8.get("filtreler") or {}).items()
              if not (v.get("kaynak") or "").strip()]
ok("her filtrenin KAYNAGI var (kural 7)", not _kaynaksiz, _kaynaksiz)
ok("bilerek eklenmeyenler de sayfaya cikiyor",
   isinstance(_n8.get("eklenmeyenler"), dict) and len(_n8["eklenmeyenler"]) >= 4)
ok("dokuz ADMET uc noktasi katalogta",
   isinstance(_n8.get("etiket_uclari"), list) and len(_n8["etiket_uclari"]) == 9)
# DILI/Ames'te 10 uM sozlesmesi YOK: olmayan bir esigi varmis gibi
# gostermek bu projenin reddettigi tek sey (A2-T).
_esiksiz = [u["anahtar"] for u in (_n8.get("etiket_uclari") or [])
            if u.get("esik_um") is None]
ok("esigi OLMAYAN uc noktalar esiksiz yaziliyor (DILI, Ames)",
   sorted(_esiksiz) == ["ames", "dili"], _esiksiz)
# Filtre esikleri SAYFAYA elle yazilmamali: tek kaynak filtreler.py.
ok("filtre esikleri sayfaya elle yazilmamis",
   "MW<=500" not in _h8 and "cLogP<=5" not in _h8)

# --- SSS -------------------------------------------------------------------
ok("SSS bolumu var", 'class="kart sss"' in _h8 and "Sık sorulanlar" in _h8)
for _soru in ("Moleküllerim kimin eline geçer?",
              "Google hesabı şart mı?",
              "Ne kadar sürer?",
              "En fazla kaç molekül gönderebilirim?",
              "Sekmeyi kapatırsam iş durur mu?",
              "Eşleştirme dizesini kaybedersem?",
              "Çıkan sıralama bir buluş mu?"):
    ok(f"SSS sorusu var: {_soru[:34]}", _soru in _h8)
# SSS OLCULENI ve OLCULMEYENI ayirmak zorunda: "32 dakika" olculdu,
# yuzlerce molekul OLCULMEDI.
ok("SSS sure sorusu olculeni ve olculmeyeni ayiriyor",
   "32 dakika" in _h8 and "ölçülmedi" in _h8)
# Parti tavani SAYFADA yaziyor: 1000 molekul gonderip 200'unun kostugunu
# sonradan ogrenmek, eksik bir tabloyu tam sanmak demekti.
ok("SSS parti tavanini soyluyor (1000 kabul, 200 kosar)",
   "1000" in _h8 and "200" in _h8 and "ilk partiyi" in _h8.lower())
# GIZLILIK bolumundeki "henuz olculmeyenler" satiri 24 Aralik'a kadar
# ESKIYDI: sunucu o gun gercek Cloudflare'a dagitilmis ve sayfa gercek
# tarayicida denenmisti, ama satir hala ikisini "olculmedi" diye
# sayiyordu. Olculmus bir seye "olculmedi" demek de, olculmemise
# "olculdu" demek kadar yanlis.
ok("gizlilik bolumu olculeni olculmedi diye saymiyor",
   "gerçek Cloudflare'da davranış" not in _h8
   and "<strong>Ölçülenler:</strong>" in _h8)
ok("gizlilik bolumu olculmeyenleri hala tek tek sayiyor",
   "yarıda kesilip devam etme" in _h8 and "GNINA açık koşum" in _h8
   and "ne kadar süre ayakta" in _h8)
ok("SSS devam etmenin DENENMEDIGINI yaziyor",
   "kurtarma gerçek bir Colab'da hiç denenmedi" in _h8
   and "kullanılmadı" in _h8)

print("\nD9) A61 madde 2: moleküllerin 2B cizimi (cizen ISCI, sayfa degil)")
def kodu_ayikla(js):
    """JS kaynagindan YORUMLARI at.

    Bu dosyada niyet yorumlarla anlatiliyor ("CDN yok", "redocking'i
    gecmeyen hedef"...). Yorumlarda gecen bir sozcuk yuzunden denetimin
    kalmasi, aciklama yazmayi cezalandirirdi; onun yerine yorumlar
    eleniyor ve KODA bakiliyor.
    """
    js = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
    return "\n".join(l.split("//")[0] if not l.strip().startswith("*") else ""
                      for l in js.splitlines())


_h9 = oku("docs/hesapla.html")
_j9 = oku("docs/hesapla.js")
_s9 = oku("docs/hesapla-sonuc.js")

# --- EN ONEMLI KARAR: CIZIMI TARAYICI YAPMIYOR --------------------------
# Arat'in karari (24 Aralik 2026): cizimi isci (asama 7 / RDKit) uretip
# pakete koyuyor. Alternatifi, her ziyaretciye ~5-10 MB'lik RDKit tarayici
# surumunu indirtmekti. Asagidaki denetimler o karari KODDA tutuyor.
ok("sayfa kimya kutuphanesi INDIRMIYOR (ne paket ne CDN)",
   "rdkit-js" not in _j9.lower() and "cdn" not in kodu_ayikla(_j9).lower()
   and "<script src=\"http" not in _h9)
ok("cizim pakettEN geliyor (site/cizimler/*.svg)",
   "site\\/cizimler" in _s9 or "site/cizimler" in _s9)
ok("cizimi iscinin urettigi KOD ICINDE yazili (sonraki oturum geri almasin)",
   "CIZIMI ISCI YAPTI" in _j9)

# --- GUVENLIK: SVG sayfaya GOMULMUYOR, <img> ile gosteriliyor -----------
# Gomulu bir SVG'nin icindeki <script> CALISIR; <img src="blob:"> icindeki
# calismaz. Paket sunucudan geliyor: icerigi guvenilmez sayiliyor. Bu,
# "paketteki index.html'i cerceveye koyma" kararinin aynisi.
_c9 = _j9[_j9.index("function cizimleri_ciz"):_j9.index("function figurleri_ciz")]
_kart9 = _j9[_j9.index("function kart_etiketleri"):_j9.index("function cizimleri_ciz")]
ok("cizim <img> olarak gosteriliyor",
   'createElement("img")' in _c9 and "blob" not in _c9.lower()
   or "URL.createObjectURL" in _c9)
ok("SVG blob olarak veriliyor (image/svg+xml)",
   'type: "image/svg+xml"' in _c9)
ok("SVG sayfaya GOMULMUYOR (createElementNS / outerHTML yok)",
   "createElementNS" not in _j9 and "outerHTML" not in _j9)
ok("neden gomulmedigi GEREKCESIYLE yazili (sonraki oturum geri almasin)",
   "icindeki betik CALISIR" in _j9)
ok("cizim blob adresleri de birakiliyor (bellek sizmasin)",
   "figur_urlleri.push(url)" in _c9)

# --- ekranda ne var -----------------------------------------------------
ok("sayfada ilk adaylar bolumu var",
   'id="cizimler"' in _h9 and "İlk adaylar" in _h9)
ok("cizim notu icin yer var", 'id="cizim-not"' in _h9)
ok("rapor acilinca cizimler de ciziliyor", "cizimleri_ciz();" in _j9)
ok("acilis ozetinde kac cizim geldigi yaziliyor",
   "yapı çizimi" in _j9)

# --- DURUSTLUK ----------------------------------------------------------
# 1) Cizim POZ DEGILDIR. Ikisini karistiran okuyucu, bir duz semayi
#    "proteine soyle oturuyor" diye okur.
# A72/2: "DÜZ ŞEMASIDIR" iki satira bolundu (cumle `T()` ile sarildi).
ok("cizimin POZ OLMADIGI sayfada yaziliyor",
   "DÜZ " in _j9 and "ŞEMASIDIR" in _j9 and "yerleştirme pozu" in _j9)
# 2) Cizim yoksa SEBEBI yaziliyor (bos bolum "molekul yok" diye okunur).
ok("cizim yoksa sebebi yaziliyor", "Bu pakette yapı çizimi yok" in _j9)
ok("cizilemeyen molekulun sebebi tek tek yaziliyor", "cizim_notu" in _j9)
# 3) Pozitif kontrol bir ADAY DEGIL; cizimi de oyle etiketleniyor.
ok("referans ilacin cizimi ADAY diye gosterilmiyor",
   "referans ilaç (aday değil)" in _j9)

# --- A61/4: KART GORUNUMU ------------------------------------------------
# Kart, 40 sutunlu tablonun ilk satirlarini okunur hale getiriyor. Tablonun
# YERINE GECMIYOR: tablo altinda duruyor ve kart bunu kendisi soyluyor.
ok("kartlar <article> olarak ciziliyor",
   'createElement("article")' in _c9 and 'createElement("dl")' in _c9)
ok("kartin bir OZET oldugu ekranda yaziyor",
   "ÖZETİDİR" in _c9 and "tabloda da var" in _c9)
# Sayilarin ANAHTAR listesi pakette geliyor (veri.json -> kart_sayilari),
# basliklari ve ondaligi `kolonlar`dan. Sayfaya ikinci bir liste yazsaydik
# aşama 7 ile sessizce ayrisirdi (A48).
ok("kart sayilari PAKETTEN geliyor, sayfada liste yok",
   "kart_sayilari" in _c9 and "consensus_z" not in _c9,
   [l.strip()[:60] for l in _c9.split("\n") if "consensus_z" in l][:2])
ok("eski paket (kart_sayilari yok) SESSIZ gecilmiyor",
   "kart görünümünden önce üretilmiş" in _c9)
ok("sayi yoksa hucre BOS birakilmiyor",
   'return "yok"' in _j9)
# ADMET kademelerinin SOZCUKLERI katalogdan; sayfaya elle yazilsaydi biri
# degisince kart "uyari yok" diyeni UYARI sanardi.
ok("kademe sozcukleri KATALOGDAN okunuyor",
   "kademeler" in _kart9 and "k.uyari_yok" in _kart9 and "k.ekstrapolasyon" in _kart9)
ok("kademe sozcukleri sayfaya ELLE yazilmamis",
   "uyarı yok" not in _kart9 and "MODELİN EĞİTİM" not in _kart9)
ok("katalog yoksa SINIFLANDIRMIYOR, etiketlerin tamamini yaziyor",
   "if (!etiketler.length || !k)" in _kart9)
ok("katalogda kademe sozcukleri var",
   set(_k8["nasil_calisiyor"]["kademeler"]) >= {"uyari", "sinirda",
                                                "uyari_yok", "ekstrapolasyon"},
   str(_k8["nasil_calisiyor"].get("kademeler")))
# Olculmeyen uc nokta "temiz" sayilmiyor; yan hedef "olculmedi" bir
# temizlik belgesi degil (kusur 31/35 ailesi).
ok("olculmeyen uc nokta sayiliyor ve soyleniyor",
   "uç nokta ölçülmedi" in _kart9)
ok("'yan hedef olculmedi' ne demek OLMADIGI yaziliyor",
   "anlamına GELMEZ" in _c9)

# --- TEK KAYNAK ---------------------------------------------------------
# Cizim sayisi (10) sayfaya ELLE yazilmiyor; "Nasil calisiyor" sekmesindeki
# asama 7 metni de katalogdan geliyor.
ok("cizim sayisi sayfaya elle yazilmamis",
   "ilk 10" not in _j9 and "ilk 10" not in _h9)
_adim7 = [a for a in _k8["adimlar"] if str(a.get("no")) == "7"]
ok("katalogda 7. asama var", bool(_adim7), str(list(_k8.keys()))[:120])
if _adim7:
    ok("7. asamanin anlatimi cizimden soz ediyor (tek kaynak: sade_adimlar)",
       "çiziliyor" in _json.dumps(_adim7[0], ensure_ascii=False),
       _json.dumps(_adim7[0], ensure_ascii=False)[:200])

# ==========================================================================
# D10) A61/4: CANLI ADIM SEMASI ve "ORNEK SONUCU AC"
# ==========================================================================
print("\nD10) A61 madde 4: canli adim semasi ve \"ornek sonucu ac\"")

_sema9 = _j9[_j9.index("function sema_kur"):_j9.index("export function adim_listesini_ciz")]
_orn9 = _j9[_j9.index("const ORNEK_YOL"):_j9.index("function figurleri_ciz")]

# --- canli adim semasi ---------------------------------------------------
ok("sayfada sema icin yer var", 'id="adim-sema"' in _h9 and 'id="sema-ozet"' in _h9)
ok("sema asamalari katalogdan kuruluyor",
   "for (const a of adimlar)" in _sema9 and "a.kisa" in _sema9)
ok("katalogda her asamanin KISA adi var",
   all(str(a.get("kisa") or "").strip() for a in _k8["adimlar"]),
   str([a.get("kisa") for a in _k8["adimlar"]]))
# Kisa adlar semayi KURAN kodda gecmemeli (katalogdan okunuyorlar).
# Sayfanin baska yerlerinde ayni kelimeler baska cumlelerde gecebilir.
ok("kisa adlar semanin koduna ELLE yazilmamis",
   not any(str(a["kisa"]) in _sema9 for a in _k8["adimlar"]),
   str([a["kisa"] for a in _k8["adimlar"] if str(a["kisa"]) in _sema9]))
# Asama SAYISI da elle yazilmiyor: bir asama eklenirse sema kendiliginden
# degismeli.
ok("asama sayisi sayfada elle yazili degil",
   "adimlar.length" in _sema9 and "8 aşama" not in _j9)
ok("sema LISTENIN yerine gecmiyor (liste hala ciziliyor)",
   "adim_listesi_kur(ol)" in _j9 and 'id="adim-listesi"' in _h9)
# "Bitti" isareti neyi soyluyor: isci o asamayi GECTI, sonuc dogru degil.
# A72/2: cumle `T()` ile sarilinca "doğru olduğunu değil" iki satira
# bolundu. Niyet: yesil isaretin "gecti" demek oldugu, "dogru" demek
# OLMADIGI yazili olsun.
ok("yesil isaretin ne demek OLMADIGI yaziliyor",
   "GEÇTİĞİNİ" in _sema9 and "doğru olduğunu" in _sema9
   and "değil" in _sema9)
ok("asama bildirilmemisse sema BOS BIRAKILMIYOR",
   "bildirmedi" in _sema9)
ok("sema is ekrani acilir acilmaz kuruluyor (ilk yoklamayi beklemeden)",
   "adim_listesini_ciz(null)" in _j9)
ok("sema ekran okuyucuya tekrar okutulmuyor (liste zaten var)",
   'id="adim-sema" aria-hidden="true"' in _h9)

# --- "ornek sonucu ac" ---------------------------------------------------
ok("sayfada ornek dugmesi var",
   'id="ornek-sonuc-ac"' in _h9 and 'id="ornek-sonuc-durum"' in _h9)
_zip = KOK / "docs" / "ornek" / "sonuc-paketi.zip"
ok("ornek paket yayinda duruyor", _zip.is_file(), str(_zip))
# Sayfanin aradigi yol ile uretici betigin yazdigi yol AYNI olmali.
_op = (KOK / "src" / "ornek_paket.py").read_text(encoding="utf-8")
ok("sayfanin aradigi yol ile uretilen dosyanin yolu ayni",
   'ORNEK_YOL = "ornek/sonuc-paketi.zip"' in _j9
   and 'Path("docs") / "ornek" / "sonuc-paketi.zip"' in _op)
# Ornek UYDURULMUYOR: isci paketini isci kodu hazirliyor.
ok("ornek paket iscinin kendi paketleme koduyla hazirlaniyor",
   "is_isci.sonuc_paketi" in _op)
ok("ornek AYNI kodla aciliyor (ayri bir tanitim ekrani degil)",
   "paketi_ac(bayt)" in _orn9 and "adaylari_ciz()" in _orn9
   and "cizimleri_ciz()" in _orn9)
# Seritteki hedef/tarih PAKETTEN; sayfaya elle yazilsaydi paket yenilenince
# yazi sessizce yanlis kalirdi.
ok("serit hedefi ve tarihi PAKETIN kunyesinden okuyor",
   "kunye.hedef_adi" in _orn9 and "kunye.tarih" in _orn9)
ok("serit hedefi/tarihi sayfaya elle yazilmamis",
   "EGFR" not in _orn9 and "2026-12" not in _orn9)
ok("serit bunun kullanicinin kosumu OLMADIGINI yaziyor",
   "bu senin koşumun değil" in _orn9)
ok("serit ornegin SIFRESIZ oldugunu ve kendi paketinin sifrelendigini yaziyor",
   "şifreli değildir" in _orn9 and "şifrelenir" in _orn9)
ok("serit tek degisikligi (yollarin gizlendigini) yaziyor",
   "yol-gizlendi" in _orn9 and "hiçbir sayıya dokunulmadı" in _orn9)
ok("indirilen boyut ekranda yaziyor", "kB indirildi" in _orn9)
ok("ornek acilamazsa SEBEBI yaziliyor (sessiz dugme yok)",
   "Örnek açılamadı" in _orn9)
# Ornek ve KENDI isin ayni ekranda durmamali.
ok("is acilinca ornek kapaniyor",
   "ornegi_kapat();" in _j9[_j9.index("function is_ekranini_ac"):
                            _j9.index("function is_ekranini_ac") + 900])
ok("kendi raporun acilirken de ornek kapaniyor",
   "ornegi_kapat();" in _j9[_j9.index("async function raporu_ac"):
                            _j9.index("async function raporu_ac") + 300])
ok("ornek kapaninca kart ICI de bosaliyor (gizli sayi kalmiyor)",
   "kunye-tablo" in _j9[_j9.index("function ornegi_kapat"):
                        _j9.index("function ornek_serit_yaz")])
ok("ornegin blob adresleri birakiliyor",
   "figurleri_birak()" in _j9[_j9.index("function ornegi_kapat"):
                              _j9.index("function ornek_serit_yaz")])

# --- ornek pakette KISISEL BILGI OLMAMALI --------------------------------
# Gercek bir pakette CSV'ler ve gunlukler kosumu yapan makinenin tam
# yollarini (kullanici adi dahil) tasiyor. Bu dosya herkese acik bir
# sitede duruyor.
if _zip.is_file():
    import zipfile as _zf
    _iz = []
    with _zf.ZipFile(_zip) as _z:
        for _i in _z.infolist():
            _b = _z.read(_i.filename)
            for _d in (b"/mnt/", b"C:\\Users", b"/home/", b"/Users/"):
                if _d in _b:
                    _iz.append(_i.filename)
                    break
    ok("ornek pakette makine yolu / kullanici adi YOK", not _iz, str(_iz[:4]))
# Yol gizleyen fonksiyonun KENDISI: mutlak yollar gidiyor, goreli yollar
# (paketin kendi ic duzeni) KALIYOR -- hepsini silseydik tablolardaki
# dosya adlari da giderdi.
sys.path.insert(0, str(KOK / "src"))
import ornek_paket as _OP  # noqa: E402

ok("mutlak yol (WSL) gizleniyor",
   _OP.yollari_gizle(b"a=/mnt/c/Users/X/b.csv")[0] == b"a=<yol-gizlendi>")
ok("mutlak yol (Windows) gizleniyor",
   b"X" not in _OP.yollari_gizle(b"a=C:\\Users\\X\\b.sdf")[0])
ok("mutlak yol (ev klasoru) gizleniyor",
   b"kullanici" not in _OP.yollari_gizle(b"a=/home/kullanici/b.log")[0])
ok("GORELI yol dokunulmadan kaliyor",
   _OP.yollari_gizle(b"x=results/a.csv")[0] == b"x=results/a.csv")
ok("sayilara dokunulmuyor",
   _OP.yollari_gizle(b"vina=-8.56,z=1.065")[0] == b"vina=-8.56,z=1.065")
ok("ikili dosyalar (png) temizlikten muaf",
   ".png" in str(_OP.IKILI_UZANTILAR))

# KUSUR (olculdu 25 Aralik 2026): desen `[A-Za-z]:[\\/]` yalniz Windows
# surucu harfini degil, HER ADRESIN sema ayracini da yakaliyordu --
# "http://..." icinde `p://...` eslesip "htt<yol-gizlendi>" kaliyordu.
# Sonucu: ornek paketteki 10 yapi ciziminin HEPSI bozuldu (SVG ad alani
# gidince tarayici resmi cizemez) ve site/index.html, site/veri.json
# icindeki baglantilar kirildi. Asagidaki denetimler bunu sabitliyor.
ok("http adresi GIZLENMIYOR (surucu harfi sanilmiyor)",
   _OP.yollari_gizle(b"xmlns='http://www.w3.org/2000/svg'")[0]
   == b"xmlns='http://www.w3.org/2000/svg'")
ok("https adresi GIZLENMIYOR",
   _OP.yollari_gizle(b"<a href='https://onkosilico.me/a'>")[0]
   == b"<a href='https://onkosilico.me/a'>")
ok("ama GERCEK surucu harfi hala gizleniyor",
   _OP.yollari_gizle(b"bak C:/is/veri.csv dedi")[0]
   == b"bak <yol-gizlendi> dedi")
ok("SVG icerigine hic dokunulmuyor (cizimde makine yolu yok)",
   ".svg" in _OP.IKILI_UZANTILAR)

if _zip.is_file():
    _zz = _zf.ZipFile(_zip)
    ok("ornek paket gercek bir kosum (veri.json ve cizimler iceriyor)",
       any(n.endswith("site/veri.json") for n in _zz.namelist())
       and any("site/cizimler/" in n for n in _zz.namelist()))
    _svgler = [n for n in _zz.namelist() if n.lower().endswith(".svg")]
    ok("pakette yapi cizimi var", len(_svgler) >= 1, f"{len(_svgler)} adet")
    ok("HER cizimin SVG ad alani SAGLAM (yoksa tarayici cizemez)",
       all(b"xmlns='http://www.w3.org/2000/svg'" in _zz.read(n)
           or b'xmlns="http://www.w3.org/2000/svg"' in _zz.read(n)
           for n in _svgler),
       f"{len(_svgler)} cizim")
    _kirik = [n for n in _zz.namelist()
              if b"htt<yol-gizlendi>" in _zz.read(n)
              or b"http<yol-gizlendi>" in _zz.read(n)]
    ok("pakette KIRIK adres yok", not _kirik, ", ".join(_kirik[:3]))
    # Gizlemenin ASIL AMACI hala tutuyor mu: makine yolu sizmasin.
    _sizan = []
    for _n in _zz.namelist():
        _t = _zz.read(_n).decode("utf-8", "replace")
        for _m in re.finditer(
                r"(?:[A-Za-z]:[\\/]|/mnt/[a-z]/|/home/|/Users/)[^\s\"',;]{3,}",
                _t):
            if "://" not in _m.group(0)[:8]:
                _sizan.append(f"{_n}: {_m.group(0)[:40]}")
    ok("pakette MUTLAK makine yolu sizmiyor", not _sizan,
       "; ".join(_sizan[:3]))

# ==========================================================================
# D11) A61/3a: YERLESTIRME POZLARI SONUC PAKETINDE
# ==========================================================================
print("\nD11) A61 madde 3a: yerlestirme pozlari sonuc paketinde")

_ps9 = oku("docs/hesapla-sonuc.js")
ok("sayfa poz dosyalarini ADIYLA ariyor (beyaz liste)",
   "POZ_DOSYALARI" in _ps9 and "docking/docking_poses_best.sdf" in _ps9)
import devam_paketi as _DP11  # noqa: E402
ok("sayfanin aradigi adlar iscinin yazdigi adlarla AYNI",
   all(f"docking/{ad}" in _ps9 for ad in _DP11.SONUC_DOCKING_DOSYALARI),
   str(_DP11.SONUC_DOCKING_DOSYALARI))
ok("poz dosyasina boyut tavani var (sisirilmis paket tarayiciyi doldurmasin)",
   "EN_COK_POZ_BAYT" in _ps9)
ok("tavan ACILMIS boyuta bakiyor (sikisik boyut yaniltir)",
   "boyut: boyut === 0xFFFFFFFF" in oku("docs/hesapla-dosya.js"))
ok("poz hic yoksa iki ayri sebep de yaziliyor",
   "özelliğinden önce üretilmiş" in _ps9 and "yapılamamış" in _ps9)
ok("ekran kac yerlestirme dosyasi geldigini yaziyor",
   "yerleştirme dosyası" in _j9)
# 3B HENUZ YOK: sayfa bunu saklamiyor, soyluyor. Yoksa kullanici
# dosyalarin acilmadigini bir sey bozuk sanabilir.
ok("sayfa 3B'nin HENUZ gosterilmedigini soyluyor",
   "3B görüntüleyici henüz yok" in _j9)
# Dosyalar duruyor: kullanici onlari baska bir programla acabilir. Bunu
# yazmazsak "indirdim ama ne yapacagim" sorusu cevapsiz kalir.
ok("sayfa poz dosyalarinin baska programla acilabilecegini soyluyor",
   "PyMOL" in _j9 and "pakette" in _j9)

# ==========================================================================
# D12) A61/3a: POZ CIKTILARI, KAYIPSIZLIK ve 3Dmol.js
# ==========================================================================
print("\nD12) A61 madde 3a: poz ciktilari, kayipsizlik ve kutuphane")

import poz_ciktilari as _PC  # noqa: E402

# --- etkilesim dosyasi: tek ayristirici, koordinatli/koordinatsiz --------
_xml_ornek = """<?xml version='1.0'?><report><bindingsite>
  <identifiers><hetid>LIG</hetid></identifiers>
  <interactions><hydrogen_bonds><hydrogen_bond id="1">
    <resnr>769</resnr><restype>MET</restype><reschain>A</reschain>
    <dist>2.90</dist>
    <ligcoo><x>1.0</x><y>2.0</y><z>3.0</z></ligcoo>
    <protcoo><x>4.0</x><y>5.0</y><z>6.0</z></protcoo>
  </hydrogen_bond></hydrogen_bonds></interactions>
</bindingsite></report>"""
_xd = GECICI / "plip_dene"
(_xd / "LIG_abc").mkdir(parents=True, exist_ok=True)
(_xd / "LIG_abc" / "report.xml").write_text(_xml_ornek, encoding="utf-8")
(_xd / "bos_klasor").mkdir(exist_ok=True)          # tanimadigimiz bos klasor
_cikti = GECICI / "etkilesim.json"
_bilgi = _PC.etkilesimleri_yaz(_xd, _cikti, adlar={"LIG_abc": "CMNPD1"})
_ej = _json.loads(_cikti.read_text(encoding="utf-8"))
ok("etkilesim dosyasi LIGAND KIMLIGIYLE anahtarlaniyor",
   "CMNPD1" in _ej["ligandlar"], str(list(_ej["ligandlar"])))
ok("etkilesim kaydinda tur, rezidu, mesafe ve IKI UC NOKTA var",
   _ej["ligandlar"]["CMNPD1"]["etkilesimler"][0] ==
   {"type": "H-bagi", "residue": "MET769", "chain": "A", "mesafe": 2.9,
    "ligand_xyz": [1.0, 2.0, 3.0], "protein_xyz": [4.0, 5.0, 6.0]},
   str(_ej["ligandlar"]["CMNPD1"]["etkilesimler"][0]))
ok("dosya HANGI POZ icin oldugunu yaziyor (yanlis poza cizilmesin)",
   _ej["hangi_poz"] == 1 and "başka bir poz" in _ej["not"])
ok("tanimadigimiz bos klasor 'eksik' diye YANLIS ALARM uretmiyor",
   _ej["raporsuz"] == [] and _ej["okunamayan"] == [],
   str(_ej["raporsuz"]) + str(_ej["okunamayan"]))
# Bilinen bir ligandin raporu yoksa ESKIK diye yaziliyor.
_bilgi2 = _PC.etkilesimleri_yaz(_xd, _cikti,
                                adlar={"LIG_abc": "CMNPD1", "bos_klasor": "CMNPD2"})
_ej2 = _json.loads(_cikti.read_text(encoding="utf-8"))
ok("raporu olmayan BILINEN ligand eksik olarak yaziliyor",
   _ej2["raporsuz"] == ["CMNPD2"], str(_ej2["raporsuz"]))
ok("asama 5 ayni ayristiriciyi kullaniyor (iki kopya yok)",
   "PC.etkilesimleri_topla" in oku("src/05_rescoring.py")
   and "INTERACTION_TAGS = PC." in oku("src/05_rescoring.py"))

# --- poz sayisi tek kaynak ----------------------------------------------
# --- KAYIPSIZLIK: pozun koordinatlari DEGISMEDEN tasiniyor mu? ----------
# Arat'in karari (24 Aralik 2026): "pozun koordinatlari isciden siteye
# degismeden tasinir; Colab'daki poz ile sitedeki pozun ayniligi TESTLE
# dogrulanir."
#
# GERCEK KOSUMDA OLCULDU (EGFR, 24 Aralik 2026): SDF'e yazilan 63 pozun
# 63'unun de agir atom koordinatlari, Vina'nin yazdigi PDBQT MODEL'leriyle
# BIREBIR ayni cikti (3 ondalik). Ilk olcumde 12'si "farkli" gorunmustu;
# sebebi ariza degil, Meeko'nun makrohalkalari esnetmek icin PDBQT'ye
# koydugu SAHTE atomlardi (G0/G1: gercek atom degil, kopartilan bagin yer
# tutucusu). Onlar elenince fark kalmadi.
#
# Buradaki test PDBQT->RDKit cevirisini YAPMIYOR: o is meeko/obabel'a
# dusuyor ve ikisi de bu bilgisayarda kurulu degil (olcum WSL'de yapildi).
# Test, cevirinin verdigi molekule BIZIM dokunup dokunmadigimizi siniyor:
# koordinatlar oldugu gibi mi yaziliyor, hangi etiketler konuyor.
from rdkit import Chem as _Chem  # noqa: E402
from rdkit.Geometry import Point3D as _P3  # noqa: E402

import common as _C9  # noqa: E402


def _sahte_mol(koordinatlar):
    m = _Chem.RWMol(_Chem.MolFromSmiles("CO"))
    k = _Chem.Conformer(m.GetNumAtoms())
    for i, (x, y, z) in enumerate(koordinatlar):
        k.SetAtomPosition(i, _P3(x, y, z))
    m.AddConformer(k)
    return m.GetMol()


_K1 = [(1.234, 5.678, 9.012), (-3.141, -2.718, 0.577)]
_K2 = [(2.345, 6.789, 0.123), (-4.252, -3.829, 1.688)]
_eski_cevir, _eski_skor = _C9.pdbqt_to_rdkit, _C9.parse_vina_scores
_C9.pdbqt_to_rdkit = lambda *a, **k: [_sahte_mol(_K1), _sahte_mol(_K2)]
_C9.parse_vina_scores = lambda *a, **k: [{"affinity": -9.13}, {"affinity": -8.4}]
try:
    _pq = GECICI / "poz_dene.pdbqt"
    _pq.write_text("MODEL 1\nENDMDL\n", encoding="utf-8")
    _sdf = GECICI / "top_dene.sdf"
    _satir = {"ligand_id": "LIG_X", "smiles": "CO",
              "pose_pdbqt": str(_pq), "status": "ok"}
    _tb = _PC.top_pozlari_yaz([dict(_satir)], _sdf, 3)
    _kayitlar = [m for m in _Chem.SDMolSupplier(str(_sdf), removeHs=False,
                                                sanitize=False) if m is not None]

    def _koor(m):
        c = m.GetConformer()
        return [(round(c.GetAtomPosition(i).x, 3),
                 round(c.GetAtomPosition(i).y, 3),
                 round(c.GetAtomPosition(i).z, 3))
                for i in range(m.GetNumAtoms()) if m.GetAtomWithIdx(i).GetSymbol() != "H"]

    ok("her poz ayri bir SDF kaydi oluyor", len(_kayitlar) == 2,
       f"{len(_kayitlar)} kayit, bilgi={_tb}")
    ok("1. pozun koordinatlari DEGISMEDEN yaziliyor (kayipsizlik)",
       bool(_kayitlar) and _koor(_kayitlar[0]) == _K1,
       str(_koor(_kayitlar[0]) if _kayitlar else None))
    ok("2. pozun koordinatlari da DEGISMEDEN yaziliyor",
       len(_kayitlar) > 1 and _koor(_kayitlar[1]) == _K2,
       str(_koor(_kayitlar[1]) if len(_kayitlar) > 1 else None))
    ok("her pozun KENDI Vina skoru yaziliyor",
       [m.GetProp("vina_affinity") for m in _kayitlar] == ["-9.130", "-8.400"],
       str([m.GetProp("vina_affinity") for m in _kayitlar]))
    ok("en iyi poz ISARETLI (sayfa tahmin etmesin)",
       [m.GetProp("en_iyi") for m in _kayitlar] == ["1", "0"])
    ok("kayitta ligand kimligi ve poz sirasi duruyor",
       _kayitlar[0].GetProp("ligand_id") == "LIG_X"
       and [m.GetProp("pose_index") for m in _kayitlar] == ["1", "2"])

    # Skor OKUNAMAZSA uydurulmuyor: alan bos kaliyor.
    _C9.parse_vina_scores = lambda *a, **k: []
    _sdfb = GECICI / "top_skorsuz.sdf"
    _PC.top_pozlari_yaz([dict(_satir)], _sdfb, 3)
    _ks = [m for m in _Chem.SDMolSupplier(str(_sdfb), sanitize=False) if m]
    ok("skor okunamadiysa UYDURULMUYOR (alan bos)",
       all(m.GetProp("vina_affinity") == "" for m in _ks), str(len(_ks)))

    # Yerlestirmesi BASARISIZ olan liganda poz uydurulmuyor.
    _sdf0 = GECICI / "top_dene0.sdf"
    _tb0 = _PC.top_pozlari_yaz([{"ligand_id": "LIG_Y", "smiles": "CO",
                                 "pose_pdbqt": str(_pq), "status": "failed"}],
                               _sdf0, 3)
    ok("yerlestirmesi basarisiz liganda poz UYDURULMUYOR",
       _tb0["yazilan"] == 0, str(_tb0))

    # Poz dosyasi DISKTE YOKSA atlanani sayiyor, cokmuyor.
    _tb1 = _PC.top_pozlari_yaz([{"ligand_id": "LIG_Z", "smiles": "CO",
                                 "pose_pdbqt": str(GECICI / "olmayan.pdbqt"),
                                 "status": "ok"}], GECICI / "top_yok.sdf", 3)
    ok("poz dosyasi yoksa sessizce degil SAYILARAK atlaniyor",
       _tb1 == {"yazilan": 0, "atlanan": 1}, str(_tb1))
finally:
    _C9.pdbqt_to_rdkit, _C9.parse_vina_scores = _eski_cevir, _eski_skor

# Koordinata DOKUNAN hicbir cagri olmamali: enerji dusurme, yeniden
# gomme, hizalama. Biri eklenirse poz artik "Colab'daki poz" olmaz.
_pc_kod = oku("src/poz_ciktilari.py")
ok("poz yazarken koordinat OYNATAN hicbir cagri yok",
   not any(x in _pc_kod for x in ("EmbedMolecule", "Optimize", "AlignMol",
                                  "MMFF", "UFF", "Compute2DCoords")),
   "koordinat oynatan cagri bulundu")

import config as _cfg  # noqa: E402

ok("ligand basina poz sayisi config'de",
   isinstance(getattr(_cfg, "SITE_POZ_SAYISI", None), int)
   and _cfg.SITE_POZ_SAYISI >= 1, str(getattr(_cfg, "SITE_POZ_SAYISI", None)))
ok("asama 4 poz sayisini config'den okuyor",
   "config.SITE_POZ_SAYISI" in oku("src/04_docking.py"))

# --- 3Dmol.js: SITENIN KENDI DOSYASI, lisansiyla -------------------------
_lib = KOK / "docs" / "vendor" / "3Dmol.es6-min.js"
_lis = KOK / "docs" / "vendor" / "3Dmol-LICENSE.txt"
ok("3Dmol.js sitenin kendi dosyasi olarak duruyor", _lib.is_file(), str(_lib))
ok("kutuphanenin lisans metni yaninda duruyor (BSD-3 sarti)",
   _lis.is_file() and "BSD-3-Clause" in _lis.read_text(encoding="utf-8"))
if _lib.is_file():
    _lk = _lib.read_text(encoding="utf-8", errors="replace")[:400]
    ok("kutuphanenin telif basligi KORUNDU (BSD-3 sarti)",
       "3dmol" in _lk.lower() and "Author" in _lk, _lk[:120])
# CSP: sayfa disaridan betik YUKLEMIYOR ve eval'e izin VERMIYOR.
ok("CSP disaridan betige izin vermiyor",
   "script-src 'self'" in _h9 and "unsafe-eval" not in _h9)
ok("sayfa kutuphaneyi CDN'den degil KENDI dosyasindan alacak",
   "3dmol.org" not in _j9.lower() and "cdn" not in kodu_ayikla(_j9).lower())
ok("lisans tablosunda 3Dmol.js var",
   "3Dmol.js" in oku("KAYNAKLAR_VE_LISANSLAR.md"))

# ==========================================================================
# D13) A61/3b: 3B POZ GORUNTULEYICI (sayfa tarafi)
# ==========================================================================
print("\nD13) A61 madde 3b: 3B poz goruntuleyici")

_p3 = oku("docs/hesapla-poz.js")       # cizim ve okuma
_pb = oku("docs/poz-bolum.js")         # ekran mantigi (iki sayfada ortak)
_p3k = kodu_ayikla(_p3)
_pbk = kodu_ayikla(_pb)

# --- GUVENLIK: kutuphane siteden, CSP gevsemeden -------------------------
ok("goruntuleyici kutuphaneyi SITENIN KENDI dosyasindan aliyor",
   './vendor/3Dmol.es6-min.js"' in _p3k and "cdn" not in _p3k.lower(),
   "kodda (yorumlar haric) CDN adresi var")
ok("kutuphane TEMBEL yukleniyor (sayfaya gelen herkes indirmiyor)",
   "await import(" in _p3 and "kutuphaneyi_yukle" in _p3)
ok("CSP gevsetilmedi (unsafe-eval / worker-src eklenmedi)",
   "unsafe-eval" not in _h9 and "worker-src" not in _h9)
ok("goruntuleyici kodunda innerHTML/eval yok",
   not any(x in _p3 + _pb for x in ("innerHTML", "eval(", "new Function")))
# Paketten gelen metin EKRANA HTML olarak yazilmamali: rezidu adi, tur ve
# ligand kimligi iscinin paketinden geliyor ve icerigine guvenilmiyor.
ok("poz metinleri textContent ile yaziliyor", _j9.count("innerHTML") == 0)

# --- TEK KAYNAK: ekran mantigi iki sayfada da AYNI dosyadan --------------
ok("ekran mantigi ortak modulde (hesapla.js kopyalamiyor)",
   'import * as PB from "./poz-bolum.js"' in _j9
   and "function dosyalari_isle" not in _j9)
ok("yayindaki sayfa da ayni modulu kullaniyor",
   "../poz-bolum.js" in oku("src/07_yayinla.py"))
ok("poz dosya adlari sayfa tarafinda TEK yerde",
   _pb.count('top: "docking_poses_top3.sdf"') == 1
   and _j9.count("docking_poses_top3.sdf") == 0)
ok("yayin tarafi dosya listesini TEK KAYNAKTAN aliyor",
   "sonuc_docking_dosyalari" in oku("src/07_yayinla.py"))

# --- SAYFA: dugmeler ve kutular yerinde ----------------------------------
for _id in ("poz-ac", "poz-ligand", "poz-pozlar", "poz-goruntu", "poz-bilgi",
            "poz-kristal", "poz-etkilesim", "poz-rezidu", "poz-yuzey",
            "poz-hidrojen", "poz-png", "poz-sdf", "poz-pdb", "poz-durustluk"):
    ok(f"sayfada {_id} var", f'id="{_id}"' in _h9)
# OLCU SINIFTAN gelmeli: tek sayfada kimlige `--<hedef>` ekleniyor ve
# kimlige bagli bir kural hicbir seye uymuyor (pencere 0 piksel kalir).
# A62: olcu ORTAK dosyada (`temalar.css`). Sayfanin kendi icinde ikinci
# bir olcu olsaydi ikisi ayrilirdi; pencere orada BUYUK (72vh) ve tam
# ekrana acilabiliyor.
_tema_css = oku("docs/temalar.css")
ok("goruntu kutusunun OLCUSU var (0x0 tuval gorunmez olurdu)",
   ".poz-goruntu {" in _tema_css and "height: clamp(" in _tema_css
   and "height:440px" not in _h9.replace(" ", ""))
ok("olcu kurali SINIFA bagli (kimlige degil)",
   'id="poz-goruntu" class="poz-goruntu"' in _h9
   and "#poz-goruntu" not in _h9)
ok("alan ONCE gorunur olup SONRA tuval kuruluyor",
   _pb.index('$("poz-alan", ek).classList.remove("gizli")')
   < _pb.index("POZ.gorunum_kur("))

# --- DURUSTLUK KUTUSU ----------------------------------------------------
ok("durustluk kutusu pozun TAHMIN oldugunu yaziyor",
   "Bu bir TAHMİNDİR" in _h9 and "deneyle ölçülmüş" in _h9
   and "yapı değildir" in " ".join(_h9.split()))
_dk = _pbk.split("function durustluk_yaz")[1][:1200]
ok("hedefin uyarisi KATALOGDAN geliyor (sayfaya elle yazilmadi)",
   "katalog" in _dk and "redocking" not in _dk.lower(), _dk[:160])
ok("hidrojenlerin varsayilan gizli oldugu yaziliyor",
   "Hidrojenler dosyalarda duruyor" in _pb)
ok("etkilesimlerin HANGI POZ icin oldugu yaziliyor",
   "poz için çıkarıldı" in _pb)
# Baska poz gosterilirken cizgiler cizilmiyor VE sebebi yaziliyor.
_dilim = _pb.split("export async function ciz")[1][:5000]
ok("baska poza gecilince etkilesim cizgileri GOSTERILMIYOR",
   "hangi_poz !== secili.no" in _dilim and "GÖSTERİLMİYOR" in _dilim)
ok("ekranda hangi rengin ne oldugu yaziliyor (aday / kristal)",
   "Mavi: adayın pozu" in _dilim and "Turuncu: kristaldeki gerçek ilaç" in _dilim)

# --- KUSUR 35 AILESI: bos birakilmiyor, sebebi yaziliyor ------------------
_h3 = _pb.split("function dosyalari_isle")[1][:5000]
ok("yerlestirilmeyen molekulun SEBEBI yaziliyor",
   "YERLEŞTİRİLMEDİ" in _h3 and "bu bir hata değil" in _h3)
ok("kristal ligand yoksa SOYLENIYOR",
   "Kristaldeki gerçek ilaç burada yok" in _h3)
ok("etkilesim dosyasi yoksa SOYLENIYOR",
   "Etkileşim dosyası burada yok" in _h3)
ok("yalnizca en iyi pozu tasiyan eski kosum SOYLENIYOR",
   "yalnızca EN İYİ pozu taşıyor" in _h3)
ok("eksik dosya ADIYLA yaziliyor",
   "POZ_DOSYA.top" in _h3 and "POZ_DOSYA.reseptor" in _h3)
ok("3B acilamazsa sebebi yaziliyor (sessiz kalmiyor)",
   "3B açılamadı: " in _pb)
ok("pozu olmayan molekule dugme KONMUYOR", "PB.pozu_var(kimlik)" in _j9)

# --- DISA AKTARMA --------------------------------------------------------
ok("PNG, SDF ve reseptor indirmesi var",
   all(x in _pb for x in ("function png(", "function sdf(", "function pdb(")))
ok("indirilen SDF, kosumdakinin AYNISI (yeniden uretilmiyor)",
   "indir(p.ham," in _pb)
ok("indirilen reseptor, kosumdakinin AYNISI", "indir(d.reseptor," in _pb)

# --- YAYINDAKI SAYFALAR --------------------------------------------------
_y7 = oku("src/07_yayinla.py")
ok("yayin sayfasi poz dosyalarini kopyaliyor", "def poz_blogu" in _y7)
ok("dosyadan (file://) acilinca SEBEBI yaziliyor",
   'location.protocol === "file:"' in _y7)
ok("yayin sayfasi dosyalari ANCAK istenince indiriyor (2 MB bedava inmesin)",
   "yukle:" in _y7 or "kaynagi_indir" in _y7)
ok("kutuphane surumu ve lisansi yayinda duruyor",
   (KOK / "docs" / "vendor" / "3Dmol.es6-min.js").is_file()
   and (KOK / "docs" / "vendor" / "3Dmol-LICENSE.txt").is_file())

print(f"\n{GECEN} denetim gecti, {KALAN} kaldi")
# KUSUR (A57, 24 Aralik 2026): bu suite ozetini YALNIZCA yukaridaki bicimde
# yaziyordu. `tests/hepsini_kostur.py` ise "GECEN: n   KALAN: m" ariyor, bu
# yuzden suite "gecti" diye gorunuyor ama denetimleri TOPLAMA HIC
# GIRMIYORDU -- yani tam paketin "N denetim" sayisi bu dosyanin (bugun 142)
# denetimini saymiyordu. Alttaki satir onu duzeltiyor; ustteki satir eski
# ciktiya aliskin gozler icin duruyor.
print(f"GECEN: {GECEN}   KALAN: {KALAN}")
sys.exit(1 if KALAN else 0)
