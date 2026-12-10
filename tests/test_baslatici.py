#!/usr/bin/env python3
"""ARAYUZ_BASLAT.py'nin zip yonlendirmesini GERCEK zip uzerinde sinar.

Betigin tamami Colab'a bagli oldugu icin kosturulamaz; bu yuzden AST'den
yalnizca saf fonksiyonlar ve sabit listeler cikarilip gercek kodla calistirilir.
Daha once tam olarak bu yerde sessiz bir kusur olmustu: Windows'ta yapilmis
zip'in ters bolulu uye adlari Linux'ta ayirici sayilmiyor ve HICBIR dosya
yerine gitmiyordu ("src/ guncellendi: 0 / 10 dosya").
"""
from __future__ import annotations

import ast
import sys
import zipfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

BETIK = Path(sys.argv[1])
ZIP = Path(sys.argv[2])
GECEN, KALAN = 0, 0


def ok(etiket: str, kosul: bool, ayrinti: str = "") -> None:
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))
    else:
        KALAN += 1
        print(f"  [YOK] {etiket}" + (f"  — {ayrinti}" if ayrinti else ""))


# --- Betikten saf parcalari cikar --------------------------------------
agac = ast.parse(BETIK.read_text(encoding="utf-8"))
istenen_fn = {"temel_ad", "uye_dizini"}
istenen_sabit = {"STAGE_FILES", "APP_FILES", "IZ_RUN", "ALT_KLASORLER"}
parcalar = []
for dugum in agac.body:
    if isinstance(dugum, ast.FunctionDef) and dugum.name in istenen_fn:
        parcalar.append(dugum)
    elif isinstance(dugum, ast.Assign):
        adlar = {t.id for t in dugum.targets if isinstance(t, ast.Name)}
        if adlar & istenen_sabit:
            parcalar.append(dugum)
ortam: dict = {}
exec(compile(ast.Module(body=parcalar, type_ignores=[]), "<baslatici>", "exec"),
     ortam)

temel_ad = ortam["temel_ad"]
uye_dizini = ortam["uye_dizini"]
STAGE_FILES = ortam["STAGE_FILES"]
APP_FILES = ortam["APP_FILES"]
IZ_RUN = ortam["IZ_RUN"]
ALT_KLASORLER = ortam["ALT_KLASORLER"]

print("\n--- 1) Ad ayristirma ---")
ok("egik cizgili uye", temel_ad("src/04_docking.py") == "04_docking.py")
ok("TERS bolulu uye (Linux'ta kritik)",
   temel_ad("src\\04_docking.py") == "04_docking.py",
   temel_ad("src\\04_docking.py"))
ok("dizin adi egik cizgiden", uye_dizini("app/arayuz.py") == "app")
ok("dizin adi ters boludan", uye_dizini("app\\arayuz.py") == "app")
ok("koktekı dosyanin dizini bos", uye_dizini("README.md") == "")
ok("sondaki ayirici kirpiliyor", temel_ad("src/") == "src")


def yonlendir(uye: str):
    """ARAYUZ_BASLAT.py'deki karar agacinin birebir aynisi."""
    if uye.endswith(("/", "\\")):
        return None
    nm = temel_ad(uye)
    dz = uye_dizini(uye)
    if nm.endswith(".ipynb"):
        return f"notebooks/{nm}"
    if dz == "app" and nm in APP_FILES:
        return f"app/{nm}"
    if dz != "tests" and nm in STAGE_FILES:
        return f"src/{nm}"
    if dz == "tests":
        return f"tests/{nm}"
    if (nm.endswith(".md") or nm in ("COLAB_BASLAT.py", "KUR_VE_CALISTIR.py",
                                     "ARAYUZ_BASLAT.py")) \
            and dz not in ALT_KLASORLER:
        return nm
    return None


print("\n--- 2) Gercek zip'in yonlendirilmesi ---")
with zipfile.ZipFile(ZIP) as z:
    uyeler = z.namelist()
    run_all_metni = z.read("src/run_all.py").decode("utf-8", "replace")

hedefler = {u: yonlendir(u) for u in uyeler}
src_gelen = sorted(temel_ad(v) for v in hedefler.values()
                   if v and v.startswith("src/"))
app_gelen = sorted(temel_ad(v) for v in hedefler.values()
                   if v and v.startswith("app/"))
kok_gelen = sorted(v for v in hedefler.values() if v and "/" not in v)

ok(f"{len(STAGE_FILES)} asama dosyasinin TAMAMI src/'ye gidiyor",
   src_gelen == sorted(STAGE_FILES), f"{len(src_gelen)}/{len(STAGE_FILES)}")
ok(f"{len(APP_FILES)} arayuz dosyasinin TAMAMI app/'e gidiyor",
   app_gelen == sorted(APP_FILES),
   f"{len(app_gelen)}/{len(APP_FILES)}  {app_gelen}")
ok("not defteri notebooks/'a gidiyor",
   any(v and v.startswith("notebooks/") for v in hedefler.values()))
ok("ARAYUZ.md koke gidiyor", "ARAYUZ.md" in kok_gelen, str(kok_gelen))
ok("ARAYUZ_BASLAT.py koke gidiyor", "ARAYUZ_BASLAT.py" in kok_gelen)
ok("surum izi run_all.py icinde", IZ_RUN in run_all_metni, IZ_RUN)

print("\n--- 2b) tests/ klasoru ---")
# REGRESYON: yonlendirme yalnizca DOSYA ADINA bakiyordu. Zip'e tests/ eklenince
# tests/README.md koktaki README.md'nin uzerine yaziliyordu.
ok("tests/README.md koke DEGIL tests/'e gidiyor",
   yonlendir("tests/README.md") == "tests/README.md",
   str(yonlendir("tests/README.md")))
ok("koktaki README.md yine koke gidiyor",
   yonlendir("README.md") == "README.md")
ok("tests/ icindeki test dosyasi tests/'e gidiyor",
   yonlendir("tests/test_arayuz.py") == "tests/test_arayuz.py")
# tests/ icinde STAGE_FILES ile ayni adi tasiyan bir dosya olsa src/'yi EZMEMELI
ok("tests/common.py src/common.py'yi ezmiyor",
   yonlendir("tests/common.py") == "tests/common.py",
   str(yonlendir("tests/common.py")))
ok("app/ icindeki README src/ ya da koke sizmiyor",
   yonlendir("app/README.md") is None, str(yonlendir("app/README.md")))
if any(u.startswith("tests/") for u in uyeler):
    test_gelen = sorted(v for v in hedefler.values()
                        if v and v.startswith("tests/"))
    # Klasor girdileri DOSYA degildir. `git archive` ile uretilen zip
    # "tests/" diye bir dizin uyesi de tasir; elle yapilmis eski zip
    # tasimiyordu. Baslatici bu uyeleri dogru sekilde atliyor, ama bu
    # denetim onlari sayiyordu ve saglam bir zip'te YANLIS YERE kaliyordu.
    t_dosya = sum(1 for u in uyeler
                  if u.startswith("tests/") and not u.endswith(("/", "\\")))
    ok("zip'teki tum tests/ uyeleri tests/'e gidiyor",
       len(test_gelen) == t_dosya, f"{len(test_gelen)} / {t_dosya} dosya")
    ok("tests/ ciktisi koke sizmadi",
       all(v not in ("README.md",) for u, v in hedefler.items()
           if u.startswith("tests/")))

print("\n--- 2c) src/ icindeki HER .py src/'e gidiyor ---")
# OLCULEN KUSUR: yonlendirme STAGE_FILES izin listesine bakiyordu ve
# listede olmayan yeni bir modul SESSIZCE dusuyordu -- baslatici ustelik
# "src/: 11/11 dosya" diye BASARILI rapor veriyordu. Boylece
# src/hedefler.py (config.py onu import eder, yani HER asama) ve
# src/ligand_defteri.py (AŞAMA 3 onu import eder) Colab'a hic
# kopyalanmiyordu: Colab yolu ilk import'ta cokuyordu.
_src_dizin = BETIK.parent / "src"
if _src_dizin.is_dir():
    _modul = sorted(f.name for f in _src_dizin.glob("*.py"))
    _dusen = [m for m in _modul
              if yonlendir(f"src/{m}") != f"src/{m}"]
    ok("depodaki her src/*.py modulu src/'e gidiyor",
       not _dusen, f"{len(_modul)} modul, dusen: {_dusen or 'yok'}")
    for _kritik in ("hedefler.py", "ligand_defteri.py"):
        if _kritik in _modul:
            ok(f"{_kritik} src/'e gidiyor (yoksa Colab ilk import'ta coker)",
               yonlendir(f"src/{_kritik}") == f"src/{_kritik}",
               str(yonlendir(f"src/{_kritik}")))
    ok("eksiklik raporu her src modulunu kapsiyor (sessiz dusme olmaz)",
       all(m in STAGE_FILES for m in _modul),
       f"kapsanmayan: {[m for m in _modul if m not in STAGE_FILES] or 'yok'}")

# AYNI DENETIM app/ ICIN DE GEREKLI. Yoktu ve bir modul (alanlar.py) tam
# boyle kacti: arayuz.py onu import ediyor, yani Colab yolu ilk import'ta
# cokerdi ve bunu hicbir test gostermiyordu.
_app_dizin = BETIK.parent / "app"
if _app_dizin.is_dir():
    _amodul = sorted(f.name for f in _app_dizin.glob("*.py"))
    _adusen = [m for m in _amodul if yonlendir(f"app/{m}") != f"app/{m}"]
    ok("depodaki her app/*.py modulu app/'e gidiyor",
       not _adusen, f"{len(_amodul)} modul, dusen: {_adusen or 'yok'}")
    ok("eksiklik raporu her app modulunu kapsiyor",
       all(m in APP_FILES for m in _amodul),
       f"kapsanmayan: {[m for m in _amodul if m not in APP_FILES] or 'yok'}")

# Ayni zip Windows'ta ters bolulu uye adlariyla yapilmis olsaydi?
ters = {u.replace("/", "\\"): yonlendir(u.replace("/", "\\")) for u in uyeler}
src_ters = sorted(temel_ad(v) for v in ters.values()
                  if v and v.startswith("src/"))
app_ters = sorted(temel_ad(v) for v in ters.values()
                  if v and v.startswith("app/"))
ok(f"TERS bolulu zip'te de {len(STAGE_FILES)} asama dosyasi yerine gidiyor",
   src_ters == sorted(STAGE_FILES), f"{len(src_ters)}/{len(STAGE_FILES)}")
ok(f"TERS bolulu zip'te de {len(APP_FILES)} arayuz dosyasi yerine gidiyor",
   app_ters == sorted(APP_FILES), f"{len(app_ters)}/{len(APP_FILES)}")

print("\n--- 3) Eski (arayuzsuz) zip reddediliyor mu ---")
eski = [u for u in uyeler if not u.startswith("app/")]
eski_app = sorted(temel_ad(v) for v in
                  (yonlendir(u) for u in eski) if v and v.startswith("app/"))
ok("arayuz dosyasi olmayan zip'te app/ bos kaliyor",
   eski_app == [], str(eski_app))
ok("boylece baslatici 'eski zip' diye durabilir",
   [f for f in APP_FILES if f not in set(eski_app)] == APP_FILES)

print("\n" + "=" * 70)
print(f"GECEN: {GECEN}   KALAN: {KALAN}")
print("SONUC: " + ("GECTI" if KALAN == 0 else "BASARISIZ"))
print("=" * 70)
sys.exit(0 if KALAN == 0 else 1)
