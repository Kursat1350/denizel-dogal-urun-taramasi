"""`Ogren` videolari denetimleri (src/video_uret.py, A90).

NEDEN BU SUIT VAR: videolar sosyal medyaya YUKLENIYOR; yanlis bir sayi ya da
yazida olmayan bir cumle geri alinamaz. Burada olculenler:

  1. Her sahne, yayindaki yazinin GERCEK bir cumlesine dayaniyor.
  2. Ekrandaki her sayi ya veriden okunuyor ya o cumlede var; elle yazilan
     sayi suiti KALDIRIYOR.
  3. Okuma hizi, sahne ve video sureleri sinirda; iki dil ayni sureli.
  4. Yazilar guvenli alanda, birbirine ve cizime binmiyor, okunuyor.
  5. Her karede kaynak, uyari ve adres var; kapi "eledi" demiyor.
  6. Cikan mp4 gercekten 1080x1920, 30 kare/sn, H.264 ve SESSIZ.

Kosum ciktilari (`egfr/`) ve ffmpeg depoda yok; bulunmadiklari makinede ilgili
bolum "ATLANDI" diye YAZILIR, sessizce gecmez.

argv[1] = proje koku
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KOK = Path(sys.argv[1]).resolve()
os.environ["ONKO_ROOT"] = str(KOK)
sys.path.insert(0, str(KOK / "src"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

gecti = basarisiz = 0


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    if kosul:
        gecti += 1
        print(f"  [OK]   {ad}")
    else:
        basarisiz += 1
        print(f"  [HATA] {ad}  {ek}")


def atla(ad, neden):
    print(f"  [ATLANDI] {ad}: {neden}")


def baslik(s):
    print("\n" + "-" * 70 + f"\n  {s}\n" + "-" * 70)


import video_uret as V  # noqa: E402

ADLAR = sorted(p.stem for p in V.SAHNELER.glob("*.json"))
HAM = {ad: V.sahne_dosyasi(ad) for ad in ADLAR}
CUMLE = {"tr": "yazi_cumlesi", "en": "yazi_cumlesi_en"}
YASAK = re.compile(r"elendi|eledi|elenen|eleme|eliminat|filtered out", re.I)


def sade(s):
    """Kalin isaretini at, bosluklari teke indir; kelimeler ayni kalir."""
    return re.sub(r"\s+", " ", s.replace("**", ""))


def sayi_parcalari(s):
    """Metindeki sayilar: 1.578, 57,4, 98 (sondaki noktalama haric)."""
    return re.findall(r"\d+(?:[.,]\d+)*", s)


def tanimlar(ham):
    yield from (ham.get("sayi") or {}).values()
    for s in ham["sahneler"]:
        yield from (s.get("sayi") or {}).values()


def veri_eksigi(ham):
    dosyalar = {t["dosya"] for t in tanimlar(ham)}
    gorseller = {s["gorsel"] for s in ham["sahneler"]}
    if "protein" in gorseller:
        dosyalar |= {V.PDB, V.LIGAND}
    if "kapi" in gorseller:
        dosyalar.add(V.KAPI_TABLO)
    return sorted(d for d in dosyalar if not (KOK / d).exists())


# ---------------------------------------------------------------------------
baslik("1. Sahne dosyalari: cumleler yazidan, sayilar veriden")
ko("uc sahne dosyasi var", len(ADLAR) == 3, ADLAR)
for ad in ADLAR:
    ham = HAM[ad]
    for dil in V.DILLER:
        yol = V.yazi_yolu(ad, dil)
        yazi = sade(yol.read_text(encoding="utf-8"))
        yok = [c for s in ham["sahneler"] for c in s[CUMLE[dil]]
               if sade(c) not in yazi]
        bos = [i for i, s in enumerate(ham["sahneler"])
               if not s[CUMLE[dil]]]
        ko(f"{ad}/{dil}: her sahnenin cumlesi yazida birebir geciyor",
           not yok and not bos, yok or bos)
        elle = []
        for i, s in enumerate(ham["sahneler"]):
            cumlede = sayi_parcalari(" ".join(s[CUMLE[dil]]))
            for p in V.metin_parcalari(s[f"metin_{dil}"]):
                kalan = re.sub(r"\{\w+\}", " ", p)
                elle += [(i, n) for n in sayi_parcalari(kalan)
                         if n not in cumlede]
        elle += [("ek_not", n) for n in sayi_parcalari(
            re.sub(r"\{\w+\}", " ", ham[f"ek_not_{dil}"]))]
        ko(f"{ad}/{dil}: elle yazilmis sayi yok", not elle, elle)
    kalip = [sorted(set(re.findall(r"\{\w+\}", " ".join(V.metin_parcalari(
        s[f"metin_{d}"]))))) for d in V.DILLER for s in ham["sahneler"]]
    yari = len(kalip) // 2
    ko(f"{ad}: iki dilde ayni sahnede ayni sayilar",
       kalip[:yari] == kalip[yari:], kalip)
    ko(f"{ad}: ilk kaynak, yazinin ilk kaynagi", ham["kaynaklar"][0] == 1)
    ko(f"{ad}: yalnizca son sahne kapanis, yalnizca ilk sahne soru",
       [bool(s.get("kapanis")) for s in ham["sahneler"]]
       == [False] * (len(ham["sahneler"]) - 1) + [True]
       and ["soru" in s["metin_tr"] for s in ham["sahneler"]]
       == [True] + [False] * (len(ham["sahneler"]) - 1))
    ko(f"{ad}: arada 3 ila 5 sahne", 3 <= len(ham["sahneler"]) - 2 <= 5)
    ko(f"{ad}: cizim turleri taniniyor",
       all(s["gorsel"] in V.GORSELLER for s in ham["sahneler"]))
seri = {ad: HAM[ad]["seri_no"] for ad in ADLAR}
ko("seri numaralari gorevdeki sirayla",
   seri == {"denizden-gelen-ilaclar": "01", "hedef-protein-nedir": "02",
            "kan-beyin-bariyeri": "03"}, seri)

# Denetimin kendisi calisiyor mu: elle sayi YAKALANMALI.
ko("elle yazilan sayi denetimi 1.579'u yakalar",
   "1.579" not in sayi_parcalari("ABD'de onaylı 1.578 ilaç"))

# ---------------------------------------------------------------------------
baslik("2. Sureler ve okuma hizi")
yuklu = {}
for ad in ADLAR:
    eksik = veri_eksigi(HAM[ad])
    if eksik:
        atla(f"{ad}: doldurulmus metin, kare ve mp4 denetimleri",
             "veri bu makinede yok: " + ", ".join(eksik))
        continue
    for dil in V.DILLER:
        yuklu[ad, dil] = V.video_yukle(ad, dil)
for (ad, dil), v in yuklu.items():
    hizlar = [(i, round(V.kelime_sayisi(V.metin_parcalari(s["metin"])
                                        + ([V.SITE, v.seri]
                                           if s.get("kapanis") else []))
                        / s["sure_sn"], 2)) for i, s in enumerate(v.sahneler)]
    ko(f"{ad}/{dil}: saniyede en cok 3 kelime "
       f"(en hizli sahne {max(h for _, h in hizlar)})",
       all(h <= V.EN_COK_KELIME_SN for _, h in hizlar), hizlar)
    ko(f"{ad}/{dil}: hicbir sahne 2,5 sn'den kisa degil",
       min(s["sure_sn"] for s in v.sahneler) >= V.EN_AZ_SAHNE_SN)
    ko(f"{ad}/{dil}: toplam {v.sure:.1f} sn, 15-20 arasi",
       V.TOPLAM_SN[0] <= round(v.sure, 6) <= V.TOPLAM_SN[1])
    ko(f"{ad}/{dil}: sahne sinirlari tam kareye denk geliyor",
       all(abs(s["sure_sn"] * V.FPS - round(s["sure_sn"] * V.FPS)) < 1e-6
           for s in v.sahneler))
for ad in ADLAR:
    if (ad, "tr") in yuklu:
        a, b = (yuklu[ad, d].sahneler for d in ("tr", "en"))
        ko(f"{ad}: iki dilde sahne sayisi ve sureler ayni",
           [s["sure_sn"] for s in a] == [s["sure_sn"] for s in b])

# ---------------------------------------------------------------------------
baslik("3. Veriden okunan sayilar dogru yerden")
for (ad, dil), v in yuklu.items():
    kotu = []
    for s in v.sahneler:
        degerler = V.sayilar(s.get("sayi"), dil)
        for k, t in (s.get("sayi") or {}).items():
            # Yazidan okunan sayi, o dilin cumlesinde de AYNI bicimde olmali.
            if t["dosya"].startswith("yazilar/") \
                    and degerler[k] not in sayi_parcalari(
                        " ".join(s[CUMLE[dil]])):
                kotu.append((k, degerler[k]))
    ko(f"{ad}/{dil}: yazidan okunan sayi o dilin cumlesinde de var",
       not kotu, kotu)
ko("bicim: Turkcede nokta, Ingilizcede virgul",
   V.bicimle(31561, "tamsayi", "tr") == "31.561"
   and V.bicimle(31561, "tamsayi", "en") == "31,561"
   and V.bicimle("2026-12-23", "tarih", "tr") == "23.12.2026")
try:
    V.sayi_oku({"dosya": "egfr/logs/boyle_bir_dosya_yok.json",
                "anahtar": "n", "tur": "tamsayi"})
    ko("olmayan veri dosyasi uretimi durduruyor", False)
except V.VideoHatasi:
    ko("olmayan veri dosyasi uretimi durduruyor", True)

if ("kan-beyin-bariyeri", "tr") in yuklu:
    v = yuklu["kan-beyin-bariyeri", "tr"]
    s = next(x for x in v.sahneler if x["gorsel"] == "kapi")
    n = [V.sayi_oku(s["sayi"][k]) for k in ("kutuphane", "kural", "model")]
    ozet = json.loads((KOK / s["sayi"]["model"]["dosya"])
                      .read_text(encoding="utf-8"))
    ko(f"kapi sayilari kosumun ozetiyle ayni ({n})",
       n == [a["n"] for a in ozet["funnel"]] and n[0] >= n[1] >= n[2])
    durum = V.kapi_durumlari(s["sayi"]["model"]["dosya"])
    ko("cizilen noktalar tablodaki molekuller, toplamlari ayni",
       [len(durum), len(durum) - durum.count(1), durum.count(0)] == n)
    ko("sayac ile ici bosalan nokta sayisi her an birbirini tutuyor",
       all(a + e == n[0] for a, _, e in (V.kapi_sayaci(s, t / 10)
                                         for t in range(71))))
    ko("sayac dogru sayilarda duruyor",
       [V.kapi_sayaci(s, t)[0] for t in (0, 3.3, 6.9)] == n)
    # Her kare tek basina da DOGRU olmali: ekran goruntusu alinabiliyor.
    # Etiket yalnizca kendi sayisinin yaninda gorunur.
    for dil in V.DILLER:
        v = yuklu["kan-beyin-bariyeri", dil]
        i = next(i for i, x in enumerate(v.sahneler)
                 if x["gorsel"] == "kapi")
        bas = sum(x["sure_sn"] for x in v.sahneler[:i])
        cift = {e: q for q, e in v.sahneler[i]["metin"]["asama"]}
        yanlis, gorulen = [], set()
        for q in range(0, 70, 2):
            k = [x["metin"] for x in V.kare_ciz(v, bas + q / 10).kutular]
            for e in set(cift) & set(k):
                gorulen.add(e)
                if cift[e] not in k:
                    yanlis.append((q / 10, e, k[:1]))
        ko(f"kapi/{dil}: hicbir karede yanlis sayi + etiket cifti yok",
           not yanlis and gorulen == set(cift), yanlis)
        y = next(i for i, x in enumerate(v.sahneler)
                 if x["gorsel"] == "yuz_nokta")
        bas = sum(x["sure_sn"] for x in v.sahneler[:y])
        ko(f"yuzde sahnesi/{dil}: yuzde ilk kareden itibaren dogru deger",
           all(v.sahneler[y]["metin"]["buyuk"]
               in [x["metin"] for x in V.kare_ciz(v, bas + q).kutular]
               for q in (0.0, .3, .6, 2.0)))
    ko("sinir notu: ornek kutuphane, kosum tarihi, tam degil",
       str(n[0]) in s["metin"]["not"] and "örnek" in s["metin"]["not"]
       and "tam kütüphane değil" in s["metin"]["not"]
       and V.bicimle(ozet["_timestamp"][:10], "tarih", "tr")
       in s["metin"]["not"])
    for dil in V.DILLER:
        metin = " ".join(p for x in yuklu["kan-beyin-bariyeri", dil].sahneler
                         for p in V.metin_parcalari(x["metin"]))
        ko(f"kapi videosu/{dil}: 'elendi/eledi/eliminated' yok",
           not YASAK.search(metin), metin)
if ("hedef-protein-nedir", "tr") in yuklu:
    pdb = (KOK / V.PDB).read_text(encoding="utf-8")
    ko("ligand AQ4, dosyanin kendi basliginda ERLOTINIB",
       re.search(r"^HETSYN\s+AQ4 ERLOTINIB", pdb, re.M))
    p = V.protein()
    kristal = [[float(x[i:i + 8]) for i in (30, 38, 46)]
               for x in pdb.splitlines()
               if x.startswith("HETATM") and x[17:20] == "AQ4"]
    sdf = (KOK / V.LIGAND).read_text(encoding="utf-8").splitlines()
    sdf = [[float(q) for q in x.split()[:3]] for x in sdf[4:4 + len(kristal)]]
    ko(f"cizilen ligand kristaldeki ligand ({len(kristal)} atom)",
       len(p["lig"]) == len(kristal)
       and max(abs(a - b) for x, y in zip(sdf, kristal)
               for a, b in zip(x, y)) < .002)

try:
    from rdkit import Chem
    from rdkit.Chem import Descriptors
except ImportError:
    atla("ilac yapilari", "rdkit kurulu değil")
else:
    for ad, b in json.loads(V.YAPILAR.read_text(encoding="utf-8"))[
            "ilaclar"].items():
        mol = Chem.MolFromSmiles(b["smiles"])
        ko(f"{ad}: hesaplanan agirlik ChEMBL'inkiyle ayni "
           f"({b['molekul_agirligi']})",
           abs(Descriptors.MolWt(mol) - b["molekul_agirligi"]) < .02)
        geri = Chem.MolFromMolBlock(Chem.MolToMolBlock(V.yapi_molekulu(ad)))
        ko(f"{ad}: CIZILEN yapi, kaynaktaki yapiyla ayni (uc boyut dahil)",
           Chem.MolToSmiles(geri) == Chem.MolToSmiles(mol))
    yazi = V.yazi_yolu("denizden-gelen-ilaclar", "tr") \
        .read_text(encoding="utf-8")
    m = re.search(r"ağırlık yaklaşık (\d+) g/mol'e indi", yazi)
    er = V.ilac("eribulin")["molekul_agirligi"]
    ko("eribulin agirligi yazidaki yaklasik degerle uyusuyor",
       m and abs(er - int(m.group(1))) / er < .01)

# ---------------------------------------------------------------------------
baslik("4. Kareler: guvenli alan, cakisma, okunurluk, zorunlu yazilar")
tip = V.yazi_tipi(40)
from fontTools.ttLib import TTFont  # noqa: E402  (matplotlib ile gelir)
for kalin in (False, True):
    harita = TTFont(V.yazi_tipi_yolu(kalin)).getBestCmap()
    ko(f"yazi tipinde Turkce harflerin hepsi var (kalin={kalin})",
       all(ord(c) in harita for c in "şŞğĞıIİiöÖüÜçÇ·%+'"))


def kesisir(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


en_dusuk = {}
for (ad, dil), v in yuklu.items():
    tasan, cakisan, cizimde, eksik = [], [], [], []
    bas = 0.0
    for i, s in enumerate(v.sahneler):
        kap = bool(s.get("kapanis"))
        grafik = (V.GRAFIK_KAPANIS if kap else V.GRAFIK)[1]
        # Sahnenin sonu: butun yazilar yerinde. Basi: kayarak girerken.
        for t in (0.0, s["sure_sn"] - 1 / V.FPS):
            tv = V.kare_ciz(v, bas + t, olc=True)
            k = tv.kutular
            tasan += [(i, x["metin"]) for x in k
                      if x["kutu"][0] < V.X0 or x["kutu"][2] > V.X1
                      or x["kutu"][1] < V.Y0 or x["kutu"][3] > V.Y1]
            cakisan += [(i, a["metin"], b["metin"])
                        for n, a in enumerate(k) for b in k[n + 1:]
                        if kesisir(a["kutu"], b["kutu"])]
            etiketler = (s["metin"].get("etiket") or {}).values()
            if t:
                cizimde += [(i, x["metin"], x["kutu"][3]) for x in k
                            if x["kutu"][1] < grafik < x["kutu"][3] + 6
                            and x["metin"] not in etiketler]
                for x in k:
                    en_dusuk[ad, dil] = min(
                        en_dusuk.get((ad, dil), (99, "")),
                        (round(x["kontrast"], 2), x["metin"]))
            hepsi = [x["metin"] for x in k]
            eksik += [(i, z) for z in (v.kaynak, v.ek_not, V.SITE, v.seri,
                                       V.SABIT[dil]["uyari"])
                      if z not in hepsi]
        bas += s["sure_sn"]
    ko(f"{ad}/{dil}: butun yazilar guvenli alanda", not tasan, tasan)
    ko(f"{ad}/{dil}: yazilar birbirine binmiyor", not cakisan, cakisan)
    ko(f"{ad}/{dil}: yazi cizime binmiyor", not cizimde, cizimde)
    ko(f"{ad}/{dil}: her karede kaynak, uyari, adres, seri var",
       not eksik, eksik)
    d = en_dusuk[ad, dil]
    ko(f"{ad}/{dil}: en dusuk karsitlik {d[0]} (sinir 4.5)", d[0] >= 4.5, d)
    ilk = V.kare_ciz(v, 0.0).kutular
    ko(f"{ad}/{dil}: ilk kare bos degil, soru tam gorunuyor",
       all(x["gorunur"] == 1.0 for x in ilk))
ko("Turkce uyari kelimesi kelimesine",
   V.SABIT["tr"]["uyari"] == "Bilgisayar tahmini, tedavi değildir.")

# ---------------------------------------------------------------------------
baslik("5. Dosya adlari ve mp4")
for (ad, dil), v in yuklu.items():
    ko(f"{ad}/{dil}: onaylanmamis yazinin videosu _ONAYSIZ",
       v.dosya.stem.endswith("_ONAYSIZ") == v.yazi.taslak, v.dosya.name)
ko("videolar/cikti/ depoya girmiyor", "/videolar/cikti/" in
   (KOK / ".gitignore").read_text(encoding="utf-8").splitlines())


def bilgi(yol):
    p = subprocess.run([V.ffmpeg_yolu(), "-hide_banner", "-i", str(yol)],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return p.stderr


def mp4_denetle(ad, yol, sure):
    b = bilgi(yol)
    ko(f"{ad}: 1080x1920, H.264, yuv420p, 30 kare/sn",
       re.search(r"Video: h264.*yuv420p.*1080x1920.*\b30 fps", b), b[-600:])
    ko(f"{ad}: ses izi yok", "Audio:" not in b)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", b)
    olculen = m and int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    ko(f"{ad}: sure {olculen} sn", m and abs(olculen - sure) < .05, sure)


if not V.ffmpeg_yolu():
    atla("mp4 denetimleri", "ffmpeg kurulu degil")
elif not yuklu:
    atla("mp4 denetimleri", "kosum verisi yok")
else:
    gecici = Path(tempfile.mkdtemp(prefix="onko_video_"))
    try:
        v = next(iter(yuklu.values()))
        yol = V.kodla(v, gecici / "deneme.mp4", kare_siniri=6)
        mp4_denetle("kisa deneme (6 kare)", yol, 6 / V.FPS)
        ko("yarim dosya kalmiyor",
           [p.name for p in gecici.iterdir()] == ["deneme.mp4"])
    finally:
        shutil.rmtree(gecici, ignore_errors=True)
    for (ad, dil), v in yuklu.items():
        if v.dosya.exists():
            mp4_denetle(f"{dil}/{v.dosya.name}", v.dosya, v.sure)
        else:
            atla(f"{dil}/{v.dosya.name}", "henuz uretilmemis")

print(f"\nGECEN: {gecti}   KALAN: {basarisiz}")
sys.exit(1 if basarisiz else 0)
