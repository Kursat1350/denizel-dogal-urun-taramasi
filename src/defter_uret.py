#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPU'LU DEFTERİ ÜRET — `notebooks/BASLA_GPU.ipynb` (A70).

Arat'ın kararı (25 Aralık 2026): ana koşum artık hiçbir zaman GPU'ya
bağlı değil. `BASLA.ipynb`'nin meta verisi bugüne dek T4 GPU istiyordu;
bu kalktı. GPU isteyen **ek koşum** için ayrı bir defter var.

NİÇİN ÜRETİLİYOR, ELLE YAZILMIYOR: iki defterin gövdesi aynı işi yapıyor
(depoyu klonla, eşleştirme dizesini gizli kutuda sor, işçiyi başlat). İki
kopya elle tutulsaydı biri düzeltilip öteki unutulurdu — bu projede tam
bu kusur birkaç kez ölçüldü. Bu yüzden GPU'lu defter `BASLA.ipynb`'den
TÜRETİLİYOR ve yalnızca şu üçü değişiyor:

  1. Colab meta verisi: hızlandırıcı GPU (T4),
  2. başlıktaki açıklama (bu defter ek koşum içindir),
  3. `cnn_yeniden_skorlama` kutusu açık başlar.

`tests/test_ek_kosum.py` iki defterin gövdesinin bu üç fark DIŞINDA
birebir aynı kaldığını denetliyor.

Kullanım: python src/defter_uret.py [--yaz]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
KAYNAK_DEFTER = KOK / "notebooks" / "BASLA.ipynb"
HEDEF_DEFTER = KOK / "notebooks" / "BASLA_GPU.ipynb"

# Ana defterde DEĞİŞTİRİLEN satır ve GPU defterindeki karşılığı.
CNN_KAPALI = 'cnn_yeniden_skorlama = False  #@param {type:"boolean"}'
CNN_ACIK = 'cnn_yeniden_skorlama = True  #@param {type:"boolean"}'

GPU_META = {"gpuType": "T4"}

BASLIK = """# OnkoSilico — EK KOŞUM (GPU'lu)

**Bu defter ek koşum içindir.** Ana taramanı
[BASLA.ipynb](https://colab.research.google.com/github/Kursat1350/denizel-dogal-urun-taramasi/blob/main/notebooks/BASLA.ipynb)
ile koştur; o defter GPU İSTEMEZ.

Ek koşum, ana koşum **bittikten sonra** yalnızca CNN yeniden skorlaması
(GNINA) için koşar. Yerleştirmeyi tekrarlamaz: pozlar ana koşumun devam
paketinden geliyor. Bu yüzden yalnızca aşama 5-7 koşar.

**GPU gerekiyor.** Çalışma Zamanı → Çalışma zamanı türünü değiştir →
**T4 GPU** seçili olmalı. GPU yoksa işçi, 1,9 GB'lık GNINA indirmesine
**başlamadan** durur ve sebebini yazar.

**Ek koşum sıralamayı DEĞİŞTİRİR, sütun eklemekle kalmaz:** CNN'siz
konsensüste toplam ağırlık 2,5 iken CNN'li koşumda 4,5 oluyor ve CNN'in
payı yaklaşık %44. Ana koşumun sıralaması silinmiyor; sonuç sayfasında
"Gelişmiş" altında kapalı duruyor.
"""


def uret() -> dict:
    """GPU'lu defterin JSON gövdesi."""
    d = json.loads(KAYNAK_DEFTER.read_text(encoding="utf-8"))

    # 1) Meta veri: GPU.
    meta = dict(d.get("metadata") or {})
    colab = dict(meta.get("colab") or {})
    colab.update(GPU_META)
    meta["colab"] = colab
    meta["accelerator"] = "GPU"
    d["metadata"] = meta

    # 2) Başlık hücresi.
    if not d.get("cells") or d["cells"][0].get("cell_type") != "markdown":
        raise SystemExit("BASLA.ipynb'nin ilk hucresi markdown degil; "
                         "defter yapisi degismis, uretici guncellenmeli.")
    d["cells"][0]["source"] = BASLIK.splitlines(keepends=True)

    # 3) CNN kutusu açık.
    bulundu = False
    for h in d["cells"]:
        if h.get("cell_type") != "code":
            continue
        yeni = []
        for satir in h["source"]:
            if satir.rstrip("\n") == CNN_KAPALI:
                yeni.append(satir.replace(CNN_KAPALI, CNN_ACIK))
                bulundu = True
            else:
                yeni.append(satir)
        h["source"] = yeni
    if not bulundu:
        raise SystemExit(
            f"BASLA.ipynb icinde beklenen satir bulunamadi: {CNN_KAPALI!r}. "
            "Defter degismis; uretici guncellenmeli (sessizce GPU'suz bir "
            "ek kosum defteri uretmek yerine duruyoruz).")
    return d


def main() -> int:
    d = uret()
    metin = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    if "--yaz" in sys.argv[1:]:
        HEDEF_DEFTER.write_bytes(metin.encode("utf-8").replace(b"\r\n", b"\n"))
        print(f"yazildi: {HEDEF_DEFTER}")
    else:
        eski = (HEDEF_DEFTER.read_text(encoding="utf-8")
                if HEDEF_DEFTER.exists() else "")
        if eski == metin:
            print("guncel")
        else:
            print("ESKIMIS -- 'python src/defter_uret.py --yaz' calistir")
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
