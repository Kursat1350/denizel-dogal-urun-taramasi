#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AKTİVİTE TAHMİNİ MOTORU — hangi model koştu, adı ne (A70).

Arat'ın kararı (25 Aralık 2026): **"D-MPNN olmasın."** Seçenek olarak da
sunulmayacak; aşama 3 Random Forest ile koşar (yayındaki beş koşumla aynı).

NİÇİN BU DOSYA VAR — ÖLÇÜLEN YALAN:

Beş yayın koşumunun her birinde `docs/index.html` kendi kendisiyle
çelişiyordu. Aynı sayfada, birkaç satır arayla:

  * "Akış: ChEMBL biyoaktivite verisiyle eğitilmiş **D-MPNN (Chemprop)**
    ön taraması → ..."           (aşama 7'ye ELLE yazılmıştı)
  * "Aktivite tahmini motoru: rf_morgan_fallback. **Bu bir D-MPNN
    DEĞİL**, açıkça etiketlenmiş Random Forest ..."  (kayıttan okunmuştu)

Birinci cümle koşumun kaydına değil, kodda duran sabit bir metne
dayanıyordu. Aynı kusur "Sıralama Vina skoru, **D-MPNN tahmini** ve ADMET
bileşenleriyle kuruldu" cümlesinde de vardı. Yani sayfa, yapılmayan bir
şeyi yapılmış gibi gösteriyordu — bu projenin kaçındığı tam o kusur.

Artık model adının TEK KAYNAĞI burası ve adı koşumun kendi kaydından
(`model_backend`) çıkıyor. Kayıt yoksa ad UYDURULMUYOR.

"YEDEK MODEL" DİLİ DE BURADA BİTİYOR. Random Forest artık yedek değil,
ASIL model: "yedeğe düşüldü, sebebi şu" demek yanıltıcı olurdu (düşme
yok, seçim var). Eski koşumların kaydındaki `rf_morgan_fallback` dizesi
DEĞİŞTİRİLMİYOR — o beş koşumun bilimsel kaydıdır — ama okunurken
"yedek" diye değil, "bu projenin modeli" diye anlatılıyor.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

# Bu projede koşan model. Dize `src/03_dl_screening.py`'nin yazdığı
# `model_backend` değeriyle AYNI olmalı; test bunu denetliyor.
RF_ANAHTAR = "rf_morgan_fallback"

# Kullanıcıya görünen ad. "fallback"/"yedek" sözcüğü BİLEREK yok.
RF_ADI = "Random Forest (Morgan parmak izi üzerinde)"

# Aşama 3'ün ne yaptığının tek cümlesi; sayfa ve README buradan okuyor.
RF_NE_YAPAR = ("ChEMBL biyoaktivite verisiyle eğitilmiş Random Forest "
               "(Morgan parmak izi) ön taraması")

# Arat'ın kararının gerekçesi, kullanıcıya görünen hâliyle.
# DİKKAT: bu not, PROJENİN bugünkü kararını söylüyor; tek bir koşumun
# geçmişi hakkında HİÇBİR ŞEY söylemiyor. Önceki hâli "bu bir arıza ya da
# yedeğe düşme değil" diyordu ve yayındaki beş koşumun sayfasında, "bu
# koşum yedeğe DÜŞMÜŞTÜ" cümlesinin hemen yanında çıkıyordu: iki cümle
# birbiriyle çelişiyordu. O beş koşum gerçekten chemprop'u deneyip
# başarısız oldu (A5); karar sonradan verildi.
KARAR_NOTU = ("Bu projede grafik sinir ağı (D-MPNN / Chemprop) "
              "KULLANILMIYOR: aşama 3 Random Forest ile koşuyor. Bu, "
              "25 Aralık 2026'da verilmiş bir KARAR — o tarihten sonraki "
              "koşumlarda chemprop hiç denenmiyor, yani \"yedeğe düşme\" "
              "diye bir şey de olmuyor.")

# Kayıtta model adı YOKSA söylenecek söz. Hiçbir yerde ad uydurulmuyor.
KAYIT_YOK = "bu koşumun kaydında yazmıyor"


def sade_ad(model_backend: Optional[str]) -> str:
    """Kayıttaki motor dizesinin kullanıcıya görünen adı.

    Tanınmayan bir dize GİZLENMİYOR: olduğu gibi gösteriliyor, çünkü
    başka bir model koştuysa okuyanın bunu görmesi gerekir.
    """
    ham = (model_backend or "").strip()
    if not ham:
        return KAYIT_YOK
    if ham == RF_ANAHTAR or ham.startswith("rf_morgan"):
        return RF_ADI
    return ham


def ne_yapar(model_backend: Optional[str]) -> str:
    """"Akış" cümlesinin ilk halkası — koşumun KENDİ kaydından.

    Eskiden burada "D-MPNN (Chemprop) ön taraması" sabiti duruyordu ve
    beş koşumda da yanlıştı.
    """
    ham = (model_backend or "").strip()
    if not ham:
        return ("aktivite tahmini ön taraması (hangi modelle yapıldığı "
                f"{KAYIT_YOK})")
    if ham == RF_ANAHTAR or ham.startswith("rf_morgan"):
        return RF_NE_YAPAR
    return f"{ham} ile aktivite tahmini ön taraması"


def siralama_bileseni(model_backend: Optional[str]) -> str:
    """Konsensüs cümlesindeki model payının adı ("... tahmini")."""
    ham = (model_backend or "").strip()
    if not ham:
        return f"aktivite tahmini (modeli {KAYIT_YOK})"
    if ham == RF_ANAHTAR or ham.startswith("rf_morgan"):
        return "Random Forest tahmini"
    return f"{ham} tahmini"


def dmpnn_mi(model_backend: Optional[str]) -> bool:
    """Bu kayıt gerçekten bir D-MPNN koşumu mu?

    Eski koşumların sayfası için duruyor: bir gün D-MPNN'li bir kayıt
    açılırsa metin ona göre yazılsın, "Random Forest" diye yalan
    söylenmesin.
    """
    ham = (model_backend or "").lower()
    return "chemprop" in ham or "mpnn" in ham


def kayit() -> Dict[str, Any]:
    """Sayfanın okuduğu kayıt (A69/A68 yolu)."""
    return {"anahtar": RF_ANAHTAR, "ad": RF_ADI, "ne_yapar": RF_NE_YAPAR,
            "karar_notu": KARAR_NOTU, "kayit_yok": KAYIT_YOK}
