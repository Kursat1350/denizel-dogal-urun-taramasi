"""A46: test paketi depo kokunu KIRLETEMIYOR mu?

argv[1] = proje koku

Bu suit testlerin KENDISINI deniyor. Sebebi 23 Aralik 2026'da olculdu:
bir sueti elle cagirirken argumani yanlis sirada yazmak
(`py -3 tests/test_asama7.py src .`) sessizce calisiyordu ve argv[2]
olarak verilen yere -- yani depo kokune -- sahte bir kosum agaci
yaziyordu. Sahte bir kok uzerinde olculdu: `notebooks/BASLA.ipynb`
SILINDI, `egfr/logs/*.json` ve `egfr/site/veri.json` sahte fikstur ile
yazildi, `bin/ input/ nb_satir_sonu/` klasorleri birakildi -- ve test
"GECTI" dedi (cikis 0), cunku testin kendi acisindan her sey dogruydu.

Iki sey deneniyor:
  1. Koruma dogru karar veriyor mu (kok, kokun alti, gercek gecici).
  2. Gecici dizin ALAN her suit korumayi GERCEKTEN cagiriyor mu. Bu
     ikincisi daha onemli: yarin eklenen yeni bir suit korumayi
     unutursa delik geri gelir, ve o zaman kimse fark etmez.
"""
import ast
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gecici_dizin as GD  # noqa: E402

KOK = Path(sys.argv[1]).resolve()
TESTLER = Path(__file__).resolve().parent
GECEN = KALAN = 0


def ok(ad, kosul, ek=""):
    global GECEN, KALAN
    if kosul:
        GECEN += 1
        print(f"  [OK ] {ad}")
    else:
        KALAN += 1
        print(f"  [HATA] {ad}" + (f"  -> {ek}" if ek else ""))


print("== A) KORUMA DOGRU KARAR VERIYOR MU ==")
ok("depo kokunun kendisi proje kopyasi sayiliyor",
   GD.proje_kopyasi_mi(KOK))
ok("depo kokunu iceren proje = kokun kendisi",
   GD.iceren_proje(KOK) == KOK)
ok("tests/ depo kokunun icinde goruluyor",
   GD.iceren_proje(TESTLER) == KOK)
ok("derin bir alt klasor de kokun icinde goruluyor",
   GD.iceren_proje(KOK / "src" / "olmayan" / "derin") == KOK)

_gercek = Path(tempfile.mkdtemp(prefix="gbm_a46_")).resolve()
ok("gercek gecici dizin proje kopyasi SAYILMIYOR",
   GD.iceren_proje(_gercek) is None, str(_gercek))

# .git olmayan bir kopya da yakalanmali (zip indirme, Colab kopyasi).
_sahte = _gercek / "sahte_kopya"
(_sahte).mkdir(parents=True, exist_ok=True)
(_sahte / "DEVAM.md").write_text("x", encoding="utf-8")
ok(".git olmasa da isaret dosyasiyla proje kopyasi yakalaniyor",
   GD.iceren_proje(_sahte / "altinda") == _sahte)

# dogrula(): reddederken HICBIR SEY yazmiyor mu?
_hedef = _sahte / "yazilmamali"
try:
    GD.dogrula(_hedef, cagiran="test_gecici_dizin.py")
    _reddetti = False
except SystemExit as _e:
    _reddetti = (_e.code == 2)
ok("dogrula() proje icindeki yolu reddediyor (cikis 2)", _reddetti)
ok("reddedilen yol DISKTE ACILMADI", not _hedef.exists())
ok("dogrula() gercek gecici dizini kabul ediyor",
   GD.dogrula(_gercek) == _gercek)

print("\n== B) GECICI DIZIN ALAN HER SUIT KORUMAYI CAGIRIYOR MU ==")
# argv[2]'yi yazma hedefi olarak kullanan suitler kaynaktan BULUNUYOR;
# elle yazilmis bir liste eskir ve yeni suit atlanir.
_argv2_kullanan, _korumasiz = [], []
for _yol in sorted(TESTLER.glob("test_*.py")):
    _kaynak = _yol.read_text(encoding="utf-8")
    if "sys.argv[2]" not in _kaynak:
        continue
    _agac = ast.parse(_kaynak)
    # sys.argv[2] DOGRUDAN bir Path/dogrula cagrisina gidiyor mu, yoksa
    # yalnizca alt surece mi veriliyor (test_giris.py boyle: argv[2]'yi
    # kendi yazdigi kod parcasinin ICINDE metin olarak gecirir)?
    _yazma_hedefi = False
    for _d in ast.walk(_agac):
        if not isinstance(_d, ast.Subscript):
            continue
        if (isinstance(_d.value, ast.Attribute)
                and _d.value.attr == "argv"
                and isinstance(_d.slice, ast.Constant)
                and _d.slice.value == 2):
            _yazma_hedefi = True
    if not _yazma_hedefi:
        continue
    _argv2_kullanan.append(_yol.name)
    if "gecici_dizin" not in _kaynak or "dogrula(" not in _kaynak:
        _korumasiz.append(_yol.name)

ok("gecici dizin alan suit SAYISI makul (>= 11)",
   len(_argv2_kullanan) >= 11, f"bulunan: {len(_argv2_kullanan)}")
ok("gecici dizin alan HER suit korumayi cagiriyor",
   not _korumasiz, "korumasiz: " + ", ".join(_korumasiz))
for _ad in _argv2_kullanan:
    _k = (TESTLER / _ad).read_text(encoding="utf-8")
    ok(f"{_ad} GD.dogrula ile aliyor", "GD.dogrula(sys.argv[2]" in _k)

print("\n== C) KOSTURUCU DEPO ICINE GECICI DIZIN VERMIYOR MU ==")
_kostur = (TESTLER / "hepsini_kostur.py").read_text(encoding="utf-8")
ok("kosturucu kendi gecici dizinini tempfile ile aciyor",
   "tempfile.mkdtemp" in _kostur)
ok("kosturucu bitince gecici dizini siliyor",
   "shutil.rmtree" in _kostur)
# plan() gercekten gecici kokun ALTINI veriyor mu: planı calistirip
# yollara bakiyoruz (metin aramak yerine, cunku metin yaniltabilir).
sys.path.insert(0, str(TESTLER))
import hepsini_kostur as HK  # noqa: E402

_sahte_gecici = Path(tempfile.mkdtemp(prefix="gbm_a46_plan_")).resolve()
_disarida = []
for _dosya, _argv, _ in HK.plan(_sahte_gecici):
    for _a in (_argv or []):
        _p = Path(_a)
        # Proje kokunu (ve src/ gibi alt yollarini) OKUMAK icin veriyor;
        # sorun yalnizca YAZILACAK gecici dizinde. Gecici dizin, plan
        # icinde _sahte_gecici altinda duran yoldur.
        if not _p.is_absolute():
            continue
        try:
            _p.relative_to(_sahte_gecici)
        except ValueError:
            continue
        if GD.iceren_proje(_p) is not None:
            _disarida.append(f"{_dosya}: {_a}")
ok("plan()'in verdigi gecici yollarin hicbiri proje icinde degil",
   not _disarida, "; ".join(_disarida[:3]))
ok("plan() en az 25 suit tanimliyor",
   len(HK.plan(_sahte_gecici)) >= 25, str(len(HK.plan(_sahte_gecici))))

print("\n" + "=" * 60)
print(f"  GECEN: {GECEN}   KALAN: {KALAN}")
print("=" * 60)
sys.exit(1 if KALAN else 0)
