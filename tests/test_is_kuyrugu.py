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
import json
import re
import shutil
import subprocess
import sys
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
ok("sayfa: onizleme uyarisi ve 'isci henuz yazilmadi' acik yaziyor",
   "ÖNİZLEME" in html and "henüz yazılmadı" in html)
ok("sayfa: innerHTML KULLANILMIYOR (isciden gelen metin textContent ile)",
   "innerHTML" not in hjs and "outerHTML" not in hjs and "insertAdjacentHTML" not in hjs)
ok("sayfa: anahtar fetch govdesine/URL'ye koyulmuyor",
   "fetch(" not in re.sub(r'fetch\("hesapla-hedefler\.json"\)', "", hjs))
ok("sayfa: eval/new Function yok", "eval(" not in hjs and "new Function" not in hjs)
ok("sayfa: ana sayfadan (index.html) baglanmiyor",
   "hesapla.html" not in oku("docs/index.html"))
import subprocess as _sp
# -X utf8 SART: -I (yalitik kip) PYTHONIOENCODING gibi ortam
# degiskenlerini yoksayar, bu yuzden cocuk surec Windows'ta cp1254 ile
# yaziyordu. Betik bir uzun tire ("\u2014", cp1254'te 0x97) bastigi icin
# bu testin okuma is parcacigi UnicodeDecodeError ile oluyor, r.stdout
# None kaliyor ve bir alt satir AttributeError ile butun suiti
# dusuruyordu. -X utf8 bir BAYRAKTIR, -I onu bastirmaz.
r = _sp.run([sys.executable, "-I", "-X", "utf8",
             str(KOK / "src/hesapla_hedef_listesi.py")],
            capture_output=True, text=True, encoding="utf-8", cwd=str(GECICI))
guncel = (KOK / "docs/hesapla-hedefler.json").read_text(encoding="utf-8")
ok("hedef listesi katalogla GUNCEL (src/hesapla_hedef_listesi.py --yaz)",
   r.returncode == 0 and r.stdout.strip() == guncel.strip(), r.stderr[-200:])

print(f"\n{GECEN} denetim gecti, {KALAN} kaldi")
sys.exit(1 if KALAN else 0)
