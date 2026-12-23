# -*- coding: utf-8 -*-
"""docs/hesapla-hedefler.json uretir: hesapla.html'in hedef secici listesi.

NEDEN AYRI BIR DOSYA: sayfa Python calistirmaz; katalog `src/hedefler.py`
icinde. Listeyi sayfaya elle yazmak katalogla AYRILMASINA yol acardi (yeni
hedef eklenir, sayfa bilmez). Bu betik tek kaynaktan uretir ve
`tests/test_is_kuyrugu.py` dosyanin GUNCEL olup olmadigini denetler.

Kullanim:  python src/hesapla_hedef_listesi.py [--yaz]
  (--yaz olmadan yalnizca ekrana basar.)
"""
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import config      # noqa: E402
import hedefler as H  # noqa: E402

YOL = KOK / "docs" / "hesapla-hedefler.json"


def uret():
    yan = set(config.YAN_HEDEFLER)
    liste = []
    for anahtar, h in H.KATALOG.items():
        # Redocking'i GECMEYEN hedef (A50): sayfa bunu kullaniciya soylemeli;
        # aksi halde kullanici dogrulanmamis bir sirlama bekler.
        uyari = ""
        if "REDOCKING GEÇMEDİ" in (h.notlar or "") or "REDOCKING GECMEDI" in (h.notlar or ""):
            uyari = ("Bu hedefte protokol doğrulaması (redocking) geçmedi; "
                     "aşama 4 normalde durur. Ayrıntı: DUZELTILECEKLER.md A50.")
        liste.append({
            "anahtar": anahtar,
            "ad": h.ad,
            "tam_ad": h.tam_ad,
            # "yan": AChE ve MAO-B yalnizca nörolojik yan etki kontrolu icin
            # katalogda (A1/A19). Ana hedef olarak sunulmaz.
            "rol": "yan" if anahtar in yan else "ana",
            "gbm_gerekceli": bool(h.gbm_gerekceli),
            "gbm_rolu": h.gbm_rolu or "",
            "uyari": uyari,
        })
    return {"_uretici": "src/hesapla_hedef_listesi.py — ELLE DUZENLEME",
            "varsayilan": H.VARSAYILAN_ANAHTAR, "hedefler": liste}


if __name__ == "__main__":
    metin = json.dumps(uret(), ensure_ascii=False, indent=2) + "\n"
    if "--yaz" in sys.argv:
        YOL.write_bytes(metin.encode("utf-8"))
        print("yazildi:", YOL)
    else:
        print(metin)
