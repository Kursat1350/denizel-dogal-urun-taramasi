# =====================================================================
#  BU DOSYA BIRLESTI — artik tek baslatici var: BASLAT.py
#
#  Eskiden uc baslangic dosyasi vardi ve kullanicinin ilk isi "hangisini
#  secmeliyim?" sorusuna cevap vermekti (DUZELTILECEKLER A9 + A38/6).
#  Ucunun isi BASLAT.py icinde toplandi. Bu dosya SILINMEDI, cunku eski
#  not defterlerinde ve Drive kopyalarinda hala duruyor olabilir; burada
#  kalip isi dogru yere devrediyor, boylece eski bir kopya calismayi
#  birakmiyor.
#
#  Yeni kullanim: BASLAT.py  (kipsiz calistirirsan arayuzu acar)
# =====================================================================
from pathlib import Path
import runpy
import sys
import urllib.request

KIP = "--arayuz"   # bu dosyanin eski isi: arayuzu acmak
HAM = ("https://raw.githubusercontent.com/Kursat1350/"
       "denizel-dogal-urun-taramasi/main/BASLAT.py")

print("NOT: bu dosya BASLAT.py ile birlesti; is ona devrediliyor.\n")

yerel = Path(__file__).resolve().parent / "BASLAT.py"
if not yerel.is_file():
    yerel = Path("BASLAT.py")
    print("BASLAT.py indiriliyor…")
    yerel.write_bytes(urllib.request.urlopen(HAM, timeout=60).read())

sys.argv = [str(yerel), KIP] + [a for a in sys.argv[1:] if a != KIP]
runpy.run_path(str(yerel), run_name="__main__")
