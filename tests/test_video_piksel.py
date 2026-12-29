# -*- coding: utf-8 -*-
"""Piksel "Ogren" videosu denetimleri (src/video_piksel.py, A90).

NEDEN BU SUIT VAR: ilk videolar "hicbir sey ogretmiyor" diye geri dondu.
Arat'in istedigi bicim (8-bit cizim, en az 60 sn, arac ve ilkeler gecmez)
kural oldu; video yuklenince geri alinamadigi icin burada olculur:

  1. En az 60 sn; her yazi okunacak kadar ekranda; guvenli alanda.
  2. Her harf yazi tipinde var (Turkce harf sessizce kaybolmaz).
  3. Aracimiz ve ilkelerimiz yazilarda GECMIYOR; adres yalniz bir kez.
  4. Anlatim cumlesinin kaynagi var; % sayisi yayindaki yazida geciyor.
  5. Her sahne ciziliyor, bos ya da donuk degil; ayni an hep ayni kare.
  6. mp4 uretildiyse: 1080x1920, 30 kare/sn, H.264, SESSIZ, suresi tam.

mp4 depoda yok; bulunmadigi makinede "ATLANDI" yazilir.

argv[1] = proje koku
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

KOK = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(KOK / "src"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import video_piksel as P  # noqa: E402
import harf  # noqa: E402
import motor  # noqa: E402

gecti = basarisiz = 0


def ko(ad, kosul, ek=""):
    global gecti, basarisiz
    gecti, basarisiz = gecti + bool(kosul), basarisiz + (not kosul)
    print(f"  [{'OK' if kosul else 'HATA'}]   {ad}" + ("" if kosul else f"  {ek}"))


def satirlar(y):
    """(metin, kat, tip) uclusu; video_piksel ile ayni okuma."""
    for s in y["satir"]:
        yield (P.duz_yazi(s["m"]), s["kat"], y.get("tip", "K")) if isinstance(s, dict) else (P.duz_yazi(s), y.get("kat", 1), y.get("tip", "K"))


ARAC = re.compile(r"onkosilico(?!\.me)|araci|aracımız|kapıdan|eledi|elendi|elemez|etiket|bilgisayar tahmin|tedavi değil|docking|vina|gnina|aday", re.I)
# Guvenli alan (sanat pikseli): video pikseli olarak ust 250, alt 450, yan 90
UST, ALT, YAN = 62, motor.BOY - 113, 22

V = P.Video()
print(f"\n--- {V.ad} ({V.sure:.1f} sn, {V.kare} kare)")
ko("en az 60 sn", V.sure >= 60, V.sure)
ko("cok uzun degil (90 sn)", V.sure <= 90, V.sure)
ko("her sahnenin cizimi var", all(s["ad"] in V.mod.SAHNE for s in V.sahneler))
hepsi = []
for s in V.sahneler:
    hiz, kisa, tasan, eksik = [], [], [], []
    for y in s["yazilar"]:
        kelime = sum(len(m.split()) for m, *_ in satirlar(y))
        sure = y["son"] - y["bas"]
        if y.get("tip", "K") == "K":                     # kaynak satirlari okuma hizina girmez
            hiz.append(kelime / sure)
        kisa += [sure] if sure < 2.5 or y["son"] > s["sure"] + 1e-6 else []
        yy = y.get("y", 66)
        for m, kat, tip in satirlar(y):
            hepsi.append(m)
            w = harf.genislik(m, tip) * kat
            eksik += harf.var_mi(m, tip)
            alt = yy + harf.BOYU[tip] * kat
            if w > motor.EN - 2 * YAN or yy - 1 < UST or alt > ALT:
                tasan.append((m, w, yy, alt))
            yy += {("K", 1): 18, ("K", 2): 31, ("I", 1): 11}[tip, kat]
    ko(f"{s['ad']}: okuma hizi en cok 3 kelime/sn", max(hiz) <= 3, hiz)
    ko(f"{s['ad']}: yazilar en az 2,5 sn ekranda", not kisa, kisa)
    ko(f"{s['ad']}: yazilar guvenli alanda", not tasan, tasan)
    ko(f"{s['ad']}: butun harfler cizilebiliyor", not eksik, eksik)
    if s["ad"] not in ("acilis", "son"):
        ko(f"{s['ad']}: cumlenin kaynagi listede", s.get("kaynak") and all(k in V.v["kaynaklar"] for k in s["kaynak"]), s.get("kaynak"))

metin = "\n".join(hepsi)
ko("arac ve ilkeler gecmiyor", not ARAC.search(metin), ARAC.findall(metin))
ko("adres yalniz bir kez, en son sahnede", metin.count("onkosilico.me") == 1 and any("onkosilico.me" in m for y in V.sahneler[-1]["yazilar"] for m, *_ in satirlar(y)))
ko("cizimlerin sembolik oldugu yaziyor", "SEMBOLİK" in metin)
ko("kaynaklarin adresi var", all(k["url"].startswith("https://") for k in V.v["kaynaklar"].values()))
yazi = (KOK / V.v["yazi"]).read_text(encoding="utf-8")
ko("yazi yayinda (taslak degil)", re.search(r"^taslak: hayir", yazi, re.M))
for n in re.findall(r"%(\d+)", metin):
    ko(f"yuzde {n} yazida geciyor", re.search(rf"yüzde {n}(?!\d)", yazi))
listelenen = "\n".join(k["ad"] for k in V.v["kaynaklar"].values()).lower()
for ad, yil in re.findall(r"((?:DE )?[A-Z]+) (\d{4})", metin):
    ko(f"ekrandaki kaynak listede: {ad} {yil}", re.search(rf"{ad.lower()}.*\({yil}\)", listelenen))

for i, s in enumerate(V.sahneler):
    a, b = (V.cizim(V.bas[i] + s["sure"] * u) for u in (.5, .62))
    ko(f"{s['ad']}: cizim dolu", len(np.unique(a.reshape(-1, 3)[::7], axis=0)) > 12)
    ko(f"{s['ad']}: goruntu hareketli", (a != b).any(-1).mean() > .004, (a != b).any(-1).mean())
ko("ayni an hep ayni kareyi verir", (V.cizim(30.0) == V.cizim(30.0)).all())
ilk, sonk = V.cizim(0), V.cizim((V.kare - 1) / V.hiz)
fark = (ilk != sonk).any(-1)
ko("dongu: son kare ilk kareye baglaniyor (baslik disinda)", fark[165:].mean() < .06, fark[165:].mean())
kod = "".join((Path(P.PIKSEL) / f).read_text(encoding="utf-8") for f in ("motor.py", "karakter.py", "insan.py", "damar.py", "kan_beyin.py"))
ko("disaridan gorsel ya da ag kullanilmiyor", not re.search(r"Image\.open|urllib|requests|https?://", kod))

mp4 = Path(P.CIKTI) / f"piksel-{V.ad}.mp4"
try:
    from video_uret import ffmpeg_yolu
    ff = ffmpeg_yolu()
except Exception:                                        # ffmpeg kurulu olmayan makine
    ff = None
if not (mp4.exists() and ff):
    print("  [ATLANDI] mp4: uretilmemis ya da ffmpeg yok")
else:
    b = subprocess.run([ff, "-hide_banner", "-i", str(mp4)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    ko("mp4: 1080x1920, 30 kare/sn, H.264, yuv420p", all(x in b for x in ("h264", "1080x1920", "30 fps", "yuv420p")), b)
    ko("mp4: ses izi yok", "Audio:" not in b)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", b)
    ko("mp4: sure tanimla ayni", m and abs(int(m[2]) * 60 + float(m[3]) - V.sure) < .1, m and m[0])
    for t in (0.5, V.sure / 2, V.sure - 1):              # dosyadaki kare, cizimin kendisi mi
        n = round(t * V.hiz)
        ham = subprocess.run([ff, "-loglevel", "error", "-ss", str((n + .25) / V.hiz), "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={motor.EN}:{motor.BOY}:flags=area",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        px = np.frombuffer(ham, np.uint8).reshape(motor.BOY, motor.EN, 3).astype(int)
        d = min(np.abs(px - V.cizim(k / V.hiz)).mean() for k in (n, n + 1))
        ko(f"mp4: {t:.1f}. saniyedeki kare guncel cizimle ayni", d < 6, d)

print(f"\nGECEN: {gecti}   KALAN: {basarisiz}")
sys.exit(1 if basarisiz else 0)
