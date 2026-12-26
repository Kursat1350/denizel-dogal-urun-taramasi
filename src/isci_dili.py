#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
İŞÇİ MESAJLARININ İNGİLİZCESİ (A72/4).

İşçi (`src/is_isci.py`) Colab'dan sayfaya Türkçe cümleler gönderiyor:
ilerleme mesajı (`bildir`), uyarılar (`uyarilar.append`) ve girdi
hataları (`raise ValueError`). Çoğunun içinde DEĞİŞKEN bir değer var
(hedefin adı, dosya adı, hatanın türü).

İŞÇİ DEĞİŞTİRİLMEDİ. Onun yerine kalıplar işçinin KAYNAK KODUNDAN
çıkarılıyor (Python'un kendi sözdizimi ağacıyla, `ast`): her cümlenin
sabit parçaları aynen, değişken parçaları `{0}`, `{1}`… olarak. Sayfa
gelen Türkçe cümleyi bu kalıpla eşleştiriyor ve İngilizcesine değişken
parçaları aynen koyuyor. Üç faydası var:
  1. Sunucuya giden veri biçimi değişmedi (eski işçi defteri de çalışır).
  2. Daha önce indirilmiş sonuç paketlerinin uyarıları da çevriliyor.
  3. Kalıp elle kopyalanmıyor: işçide bir cümle değişirse kalıp da
     değişir, İngilizcesi bulunamaz ve `--eksik` onu gösterir; YANLIŞ
     bir çeviri yapışmaz, cümle Türkçe kalır.

İngilizceler `ISCI_EN` sözlüğünde; anahtar Türkçe kalıp.

Kullanım:
    py -3 -X utf8 src/isci_dili.py --eksik     (çevirisi olmayan kalıplar)
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

KOK = Path(__file__).resolve().parent.parent
ISCI = KOK / "src" / "is_isci.py"


def _kalip(dugum) -> Optional[str]:
    """Bir ifadeyi kalıba çevir; dize değilse None."""
    parcalar: List[object] = []

    def yuru(d) -> bool:
        if isinstance(d, ast.Constant) and isinstance(d.value, str):
            parcalar.append(d.value)
            return True
        if isinstance(d, ast.JoinedStr):
            for v in d.values:
                if isinstance(v, ast.Constant):
                    parcalar.append(str(v.value))
                else:
                    parcalar.append(None)
            return True
        if isinstance(d, ast.BinOp) and isinstance(d.op, ast.Add):
            return yuru(d.left) and yuru(d.right)
        parcalar.append(None)
        return True

    if not (isinstance(dugum, (ast.Constant, ast.JoinedStr, ast.BinOp))):
        return None
    if isinstance(dugum, ast.Constant) and not isinstance(dugum.value, str):
        return None
    yuru(dugum)
    if not any(isinstance(p, str) and p.strip() for p in parcalar):
        return None
    cikti, n = [], 0
    for p in parcalar:
        if p is None:
            # Art arda iki değişken tek yer tutucu: ayırt edilemezler.
            if cikti and cikti[-1].endswith("}") and re.search(
                    r"\{\d+\}$", cikti[-1]):
                continue
            cikti.append("{%d}" % n)
            n += 1
        else:
            cikti.append(p.replace("{", "{{").replace("}", "}}"))
    return "".join(cikti)


def isci_kaliplari() -> List[str]:
    """İşçinin sayfaya gönderdiği cümlelerin kalıpları (sırasıyla, tekil)."""
    agac = ast.parse(ISCI.read_text(encoding="utf-8"))
    bulunan: List[str] = []

    def ekle(d):
        k = _kalip(d)
        if k and k not in bulunan:
            bulunan.append(k)

    for d in ast.walk(agac):
        if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute):
            ad = d.func.attr
            sahip = d.func.value
            sahip_ad = getattr(sahip, "id", getattr(sahip, "attr", ""))
            if ad == "append" and "uyari" in str(sahip_ad) and d.args:
                ekle(d.args[0])
            elif ad == "bildir":
                # bildir(asama, ad, yuzde, mesaj, durum=None)
                if len(d.args) >= 2:
                    ekle(d.args[1])
                if len(d.args) >= 4:
                    ekle(d.args[3])
        if isinstance(d, ast.Raise) and isinstance(d.exc, ast.Call):
            f = d.exc.func
            if getattr(f, "id", "") in ("ValueError", "GirdiHatasi") \
                    and d.exc.args:
                ekle(d.exc.args[0])
    return bulunan


def duzenli_ifade(kalip: str) -> str:
    """Kalıbı JavaScript'in de okuyabileceği bir düzenli ifadeye çevir."""
    parcalar = re.split(r"(\{\d+\})", kalip)
    cikti = []
    for p in parcalar:
        if re.fullmatch(r"\{\d+\}", p):
            cikti.append("([\\s\\S]*?)")
        else:
            duz = p.replace("{{", "{").replace("}}", "}")
            cikti.append(re.sub(r"([\\^$.|?*+()\[\]{}/-])", r"\\\1", duz))
    return "^" + "".join(cikti) + "$"


def ingilizce_listesi() -> List[list]:
    """[[düzenli ifade, İngilizce kalıp], …] — `dil-en-sayfa.js`e girer."""
    from isci_ingilizce import ISCI_EN
    cikti = []
    for k in isci_kaliplari():
        if k in ISCI_EN:
            cikti.append([duzenli_ifade(k), ISCI_EN[k]])
    # Değişkensiz (tam) kalıplar önce: daha özgül olanı önce dene.
    cikti.sort(key=lambda x: x[0].count("([\\s\\S]*?)"))
    return cikti


def eksikler() -> List[str]:
    from isci_ingilizce import ISCI_EN
    return [k for k in isci_kaliplari() if k not in ISCI_EN]


def olu_ceviriler() -> List[str]:
    from isci_ingilizce import ISCI_EN
    var = set(isci_kaliplari())
    return [k for k in ISCI_EN if k not in var]


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if "--hepsi" in sys.argv:
        import json
        for k in isci_kaliplari():
            print(json.dumps(k, ensure_ascii=False))
    if "--eksik" in sys.argv:
        e = eksikler()
        print("cevirisi yok:", len(e))
        for k in e:
            print(" ", k)
        o = olu_ceviriler()
        print("isci kodunda olmayan ceviri:", len(o))
        for k in o:
            print(" ", k)
