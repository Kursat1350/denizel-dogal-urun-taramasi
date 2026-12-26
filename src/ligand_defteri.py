#!/usr/bin/env python3
"""
LİGAND DEFTERİ — "hiçbir ligand sessizce düşmez" değişmezi
===========================================================

NEDEN VAR
---------
Bu boru hattı bir TARAMA aracı olarak yazıldı: büyük bir kütüphaneyi süz,
üst dilimi seç, onları yerleştir. Ama asıl kullanıcısı, beyin tümörü
reseptörlerinin inhibisyonunu çalışan ve KENDİ birkaç ligandını kontrol
etmek isteyen araştırmacı. Onun için "elenmek" diye bir sonuç yok; her
ligandının ne olduğunu öğrenmesi gerekir.

Ölçülen durum (10 Aralık 2026, 200 bileşiklik koşum): 20 aday seçildi,
13'ü yolda düştü (9'unun 3B konformeri üretilemedi, 4'ü Vina süre sınırını
aştı) ve bu 13 kimliğin HİÇBİRİ üretilen sitede geçmiyordu — sıfır kez.
Kullanıcı 20 ligand verip 7 sonuç görüyor, diğer 13'e ne olduğunu
hiçbir yerden öğrenemiyordu. Konsol günlüğü ve özet JSON'lar dürüsttü;
ürün olan YÜZ sessizdi.

DEĞİŞMEZ
--------
    girdideki her ligand  ==  defterde tam olarak bir satır

Bu modül aşamaları değiştirmez; onların ürettiği eserler arasındaki KÜME
FARKINDAN her ligandın akıbetini çıkarır. Böylece defter, aşamalar yeniden
yazılsa bile bozulmaz ve tek bir yerde doğrulanabilir.

ÖNCELİK SIRASI (bir ligand hangi adımda durduysa o adım yazılır)
----------------------------------------------------------------
  1. standartlaştırılamadı        (AŞAMA 1, SMILES okunamadı)
  2. elemeden geçmedi             (AŞAMA 2, ADMET/BBB kuralı)
  3. 3B konformer yok             (AŞAMA 2, ETKDGv3 üretemedi / süre aştı)
  4. ML sıralamasında seçilmedi   (AŞAMA 3, üst dilime girmedi)
  5. yerleştirme hatası/zaman aşımı (AŞAMA 4)
  6. tamam                        (nihai raporda)

3. adımın 2.'den SONRA gelmesi tesadüf değil: AŞAMA 2 yalnızca kapıdan
geçen moleküller için 3B üretir. Ayrıca AŞAMA 3, adayları SDF'den değil
`bbb_filtered_cmnpd.csv`'den seçtiği için 3B konformeri OLMAYAN bir
molekülü aday seçebilir; AŞAMA 4 de onu yerleştiremez. Bu koşumdaki
9 kaybın mekanizması tam olarak budur.

Çıktı:
  results/tum_ligandlar_durum.csv     <- her girdi ligandı, bir satır
  logs/ligand_defteri_summary.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config

STAGE = "ligand_defteri"

# SDF etiket satiri bosluklu ve sonekli gelir: ">  <cmnpd_id>  (1) "
_ETIKET_CMNPD = re.compile(r">\s*<\s*cmnpd_id\s*>")

# Kullanıcıya gösterilecek açıklamalar. Kod adı sabit, açıklama Türkçe.
DURUM_ACIKLAMA: Dict[str, str] = {
    "tamam":
        "Yerleştirildi ve nihai raporda yer aldı.",
    "standartlastirilamadi":
        "Bu kaydın SMILES'i okunamadı/standartlaştırılamadı, molekül "
        "kurulamadı. Girdi dosyasındaki yapıyı kontrol et.",
    "elemeden_gecmedi":
        "ADMET/BBB kuralını geçmedi. Bu bir HATA DEĞİL, bir sonuçtur: "
        "molekül hesaplanan özellikleriyle bu kapıya uymuyor.",
    "3b_konformer_uretilemedi":
        "ETKDGv3 bu molekül için 3B konformer üretemedi. Yerleştirme 3B "
        "yapı gerektirdiği için yerleştirilemedi (büyük/gergin halkalı "
        "yapılarda olağan).",
    "3b_konformer_zaman_asimi":
        "3B konformer üretimi süre sınırını aştı ve atlandı. Süreyi "
        "artırmak için: --embed-timeout",
    "ml_siralamasinda_secilmedi":
        "ML ön elemesinde üst dilime girmediği için yerleştirilmedi. "
        "Tahmin skoru defterde yazılı.",
    # A7 OLCUMU (25 Aralik 2026, bes yayin kosumunun 105 ligandi):
    # sure en cok molekulun BUYUKLUGUYLE artiyor (agir atom sayisiyla
    # iliski 0,53), esneklikle daha az (donebilen bag 0,38). Eski metin
    # yalnizca esneklikten soz ediyordu; olcum onu tek sebep saymayi
    # desteklemiyor.
    "yerlestirme_zaman_asimi":
        "Vina süre sınırını aştı ve YERLEŞTİRİLMEDİ (aşama 5-6'ya "
        "girmedi). Süre en çok molekülün büyüklüğüyle artıyor; süreyi "
        "artırmak için: --vina-timeout",
    "yerlestirme_hatasi":
        "Yerleştirme teknik bir hatayla sonuçlandı; sebep 'hata' "
        "sütununda.",
    # KUSUR (25 Aralik 2026, A7 olcumu sirasinda bulundu): bu durum
    # "nihai siralama tablosuna girmedi" diyordu, ama sayfanin siralama
    # tablosunda bu molekuller DURUYOR -- defter top10_lead_candidates.csv
    # ile karsilastiriyor. Yani "rapor" iki ayri sey demek oluyordu ve
    # okuyan kisi tabloda GORDUGU molekul icin "rapora girmedi" yazisini
    # okuyordu. Dogru ifade: ilk-10 kisa listesine girmedi.
    "yerlestirildi_raporda_yok":
        "Yerleştirildi ve sonuç tablosunda yer alıyor, ama ilk-10 kısa "
        "listesine (top10_lead_candidates.csv) girmedi.",
    # KUSUR 42 (23 Aralık 2026) — aşağıdaki iki durumun AÇIKLAMASI YOKTU.
    # Kod bunları üretiyordu ("islenmedi"), ama sözlükte karşılıkları
    # olmadığı için üç şey birden oluyordu: (a) açıklama sütununa "Durum
    # eşlenemedi; boru hattı beklenmedik bir yolda sonlandı." yazılıyor,
    # (b) durduğu aşama "?" kalıyor, (c) `dogrula()` "sözlükte olmayan
    # durum" diyerek DEĞİŞMEZİ BOZUK ilan ediyordu. Oysa değişmez sağlam:
    # girdideki her ligandın defterde tam olarak bir satırı var. Yani
    # kullanıcı, gerçek bir tutarsızlık olmadığı hâlde "defter güvenilmez"
    # uyarısı görüyordu; bir süre sonra o uyarıyı ciddiye almayı bırakırdı.
    # Doğru cevap durumu GİZLEMEK değil, ADINI KOYMAK.
    "aday_secildi_yerlestirilmedi":
        "ML ön elemesinde aday seçildi ama yerleştirme kaydı yok: AŞAMA 4 "
        "bu molekül için hiç koşmadı (koşum aşama 4'ten önce durmuş ya da "
        "o aşama bu ligand sırasına gelmeden kesilmiş olabilir). Molekül "
        "ATILMADI; aynı ligandlarla yeniden koşarsan yerleştirilir.",
    "islenmedi":
        "Molekül kütüphaneye girdi ama hakkında başka hiçbir kayıt yok: "
        "boru hattı bu molekülün sırası gelmeden sonlandı (örnek: yalnızca "
        "aşama 1 ve 2 koşturuldu). Bir hata değil, koşumun kapsamıdır.",
}

# Hangi aşamada durdu (kullanıcıya "nerede kaldı" demek için)
DURUM_ASAMA: Dict[str, str] = {
    "standartlastirilamadi": "AŞAMA 1",
    "elemeden_gecmedi": "AŞAMA 2",
    "3b_konformer_uretilemedi": "AŞAMA 2",
    "3b_konformer_zaman_asimi": "AŞAMA 2",
    "ml_siralamasinda_secilmedi": "AŞAMA 3",
    "yerlestirme_zaman_asimi": "AŞAMA 4",
    "yerlestirme_hatasi": "AŞAMA 4",
    "yerlestirildi_raporda_yok": "AŞAMA 6",
    "aday_secildi_yerlestirilmedi": "AŞAMA 4",
    "islenmedi": "AŞAMA 3",
    "tamam": "—",
}


def _csv(yol: Path) -> Optional[pd.DataFrame]:
    """Yoksa None döndürür: aşama henüz koşmamış olabilir."""
    if not yol.exists():
        return None
    try:
        # A75: eski adli sutun varsa yeni ada cevrilir.
        return C.eski_sutun_adlarini_cevir(
            pd.read_csv(yol, low_memory=False))
    except Exception as exc:  # noqa: BLE001
        print(f"    [UYARI] {yol.name} okunamadi: {type(exc).__name__}: {exc}")
        return None


def _kimlikler(df: Optional[pd.DataFrame], kolonlar=("cmnpd_id", "ligand_id",
                                                     "source_id")) -> Set[str]:
    if df is None or df.empty:
        return set()
    for k in kolonlar:
        if k in df.columns:
            return set(df[k].astype(str))
    return set()


def _sdf_kimlikleri(yol: Path) -> Set[str]:
    """SDF'teki 3B moleküllerin kimlikleri. RDKit'e bağımlı olmadan,
    etiket bloklarını metin düzeyinde okur: defter, RDKit'in o anki
    sürümüne ya da moleküllerin yeniden okunabilirliğine bağlı olmasın."""
    if not yol.exists():
        return set()
    bulunan: Set[str] = set()
    try:
        metin = yol.read_text(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return set()
    for kayit in metin.split("$$$$"):
        satirlar = kayit.splitlines()
        dolu = [s for s in satirlar if s.strip()]
        if not dolu:
            continue
        kimlik: Optional[str] = None
        for i, s in enumerate(satirlar):
            # RDKit'in yazdığı GERÇEK biçim: ">  <cmnpd_id>  (1) " --
            # iki boşluk ve sonda kayıt numarası. Düz eşitlik denetimi
            # bunu KAÇIRIR; ölçüldü: 189 molekülün 188'i görünmez oldu
            # ve defter 185 molekülü yanlışlıkla "3B yok" saydı.
            if _ETIKET_CMNPD.search(s):
                for sonraki in satirlar[i + 1:]:
                    if sonraki.strip():
                        kimlik = sonraki.strip()
                        break
                break
        if kimlik is None:
            # Etiket yoksa SDF'in ilk dolu satırı molekül adıdır.
            kimlik = dolu[0].strip()
        if kimlik:
            bulunan.add(kimlik)
    return {b for b in bulunan if b}


def _metin_ya_da(deger: Any, varsayilan: str) -> str:
    """Bos/NaN hucreyi varsayilana cevirir.

    KUSUR (26 Aralik 2026, kendi testim yakaladi): `deger or varsayilan`
    YETMIYOR. Pandas bos hucreyi NaN okur ve NaN Python'da DOGRU sayilir,
    yani `NaN or "bakilmadi"` NaN doner. Sonuc: sutunu olmayan eski bir
    kosumda "bakilmadi" yerine bos hucre kaliyordu -- yani "bakilmadi" ile
    "bakildi, temiz" ayrimi tam da korumak istedigim yerde kayboluyordu.
    """
    if deger is None:
        return varsayilan
    try:
        if pd.isna(deger):
            return varsayilan
    except (TypeError, ValueError):
        pass
    metin = str(deger).strip()
    return metin if metin else varsayilan


def _stereo_alanlari(sk: Dict[str, Any],
                     smiles: Optional[str]) -> Dict[str, Any]:
    """A81: stereo sayilari + okunabilir not. Kaynak: once boru hattinin
    kendi sutunlari, yoksa SMILES'tan yeniden hesap."""
    deger: Dict[str, Any] = {}
    eksik = False
    for k in C.STEREO_ALANLARI:
        if k in sk and pd.notna(sk[k]):
            deger[k] = sk[k]
        else:
            eksik = True
    if eksik:
        deger = dict(C.stereo_durumu(smiles))
    deger["stereo_notu"] = C.stereo_notu(deger)
    return deger


def _zaman_asimi_kimlikleri() -> Tuple[Set[str], Set[str]]:
    """(3B zaman aşımı, yerleştirme zaman aşımı) kimlikleri — özet
    JSON'lardan. Bu listeler aşamalar tarafından zaten yazılıyor."""
    embed_to: Set[str] = set()
    dock_to: Set[str] = set()
    y2 = config.LOG_DIR / "02_bbb_admet_summary.json"
    if y2.exists():
        try:
            d = json.loads(y2.read_text(encoding="utf-8"))
            embed_to = {str(x) for x in (d.get("embed", {})
                                         .get("timeout_ids") or [])}
        except Exception:  # noqa: BLE001
            pass
    y4 = config.LOG_DIR / "04_docking_summary.json"
    if y4.exists():
        try:
            d = json.loads(y4.read_text(encoding="utf-8"))
            dock_to = {str(x) for x in (d.get("docking_cost", {})
                                        .get("timeout_ids") or [])}
        except Exception:  # noqa: BLE001
            pass
    return embed_to, dock_to


def _bayat_mi() -> Optional[str]:
    """Standartlaştırılamayanlar dosyası bu koşuma mı ait? AŞAMA 1 özetinin
    hunisiyle çapraz denetlenir. (Bu dosya 10 Aralık 2026'ya kadar yalnızca
    başarısız kayıt VARSA yazılıyordu; eski koşumun dosyası diskte
    kalabiliyordu.)"""
    ozet = config.LOG_DIR / "01_data_prep_summary.json"
    dosya = config.INTERIM_DIR / "cmnpd_standartlastirilamayan.csv"
    if not (ozet.exists() and dosya.exists()):
        return None
    try:
        d = json.loads(ozet.read_text(encoding="utf-8"))
        huni = {h["step"]: h["n"] for h in d.get("cmnpd", {}).get("funnel", [])}
        dolu = int(huni.get("SMILES dolu", 0))
        gecti = int(huni.get("standartlastirma gecti", 0))
        beklenen = dolu - gecti
        df = _csv(dosya)
        gercek = 0 if df is None else len(df)
        if gercek != beklenen:
            return (f"{dosya.name} bu kosuma ait degil gorunuyor: "
                    f"kosum {beklenen} basarisiz bildirdi, dosyada {gercek} "
                    f"kayit var. Dosya YOK SAYILDI.")
    except Exception:  # noqa: BLE001
        return None
    return None


def defter_olustur() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    I, R = config.INTERIM_DIR, config.RESULTS_DIR
    uyarilar: List[str] = []

    std = _csv(I / "cmnpd_standardized.csv")
    if std is None:
        raise FileNotFoundError(
            f"{I / 'cmnpd_standardized.csv'} yok. Once "
            "'python src/01_data_prep.py' calistir.")

    bayat = _bayat_mi()
    basarisiz = _csv(I / "cmnpd_standartlastirilamayan.csv")
    if bayat:
        uyarilar.append(bayat)
        basarisiz = None

    gecen = _csv(I / "bbb_filtered_cmnpd.csv")
    skorlar = _csv(R / "cmnpd_dl_scores_all.csv")
    secilen = _csv(I / "dl_selected_candidates.csv")
    dock = _csv(R / "docking_results.csv")
    nihai = _csv(R / "top10_lead_candidates.csv")

    uc_b = _sdf_kimlikleri(I / "bbb_filtered_cmnpd.sdf")
    embed_to, dock_to = _zaman_asimi_kimlikleri()

    k_gecen = _kimlikler(gecen)
    k_secilen = _kimlikler(secilen)
    k_nihai = _kimlikler(nihai)

    # Yerleştirme sonuçları: ligand başına durum/hata/süre zaten kayıtlı.
    dock_bilgi: Dict[str, Dict[str, Any]] = {}
    if dock is not None and "ligand_id" in dock.columns:
        for sat in dock.to_dict("records"):
            dock_bilgi[str(sat["ligand_id"])] = sat

    skor_bilgi: Dict[str, Dict[str, Any]] = {}
    if skorlar is not None:
        kk = "cmnpd_id" if "cmnpd_id" in skorlar.columns else None
        if kk:
            for sat in skorlar.to_dict("records"):
                skor_bilgi[str(sat[kk])] = sat

    satirlar: List[Dict[str, Any]] = []

    # --- 1) Standartlaştırılamayanlar: kütüphaneye hiç giremediler --------
    if basarisiz is not None and not basarisiz.empty:
        for sat in basarisiz.to_dict("records"):
            satirlar.append({
                "ligand_id": str(sat.get("source_id", "")),
                "source_name": sat.get("source_name"),
                "smiles": sat.get("raw_smiles"),
                "durum": "standartlastirilamadi",
            })

    # --- 2) Standart kütüphanedeki her molekül ----------------------------
    kimlik_k = "cmnpd_id" if "cmnpd_id" in std.columns else std.columns[0]
    for sat in std.to_dict("records"):
        lid = str(sat[kimlik_k])
        kayit: Dict[str, Any] = {
            "ligand_id": lid,
            "source_name": sat.get("source_name"),
            "smiles": sat.get("smiles"),
        }
        sk = skor_bilgi.get(lid, {})
        for k in ("MW", "cLogP", "TPSA", "RotB", "bbb_composite",
                  "aktivite_tahmini", "pass_mode"):
            if k in sk:
                kayit[k] = sk[k]
        # A81 (26 Aralik 2026): belirtilmemis stereo merkezi molekul BASINA.
        # Boru hattinin kendi sutunlari varsa onlar kullanilir (yeniden
        # hesaplamak ayni sayiyi iki yerden uretmek olurdu); YOKSA -- yani
        # bu tablo 26 Aralik'tan onceki bir kosumdan kaldiysa -- defter
        # sayiyi SMILES'tan kendisi cikarir, cunku defterin isi "bu ligana
        # ne oldu" sorusunu her kosumda cevaplayabilmek.
        kayit.update(_stereo_alanlari(sk, kayit.get("smiles")))

        d = dock_bilgi.get(lid)
        # A81: poz stereosu, ligandin YERLESTIRME KAYDI varsa yazilir --
        # durumundan bagimsiz. (Kendi kusurum: once yalnizca "raporda yok"
        # dalinda yaziyordum, yani ilk-10'a GIREN ligandlarin, yani
        # kullanicinin en cok baktiklarinin poz stereosu gorunmuyordu.)
        if d is not None:
            kayit["poz_stereo"] = _metin_ya_da(d.get("poz_stereo"),
                                               "bakilmadi")
            _pn = _metin_ya_da(d.get("poz_stereo_not"), "")
            if _pn:
                kayit["poz_stereo_not"] = _pn
        if lid in k_nihai:
            kayit["durum"] = "tamam"
        elif d is not None:
            durum_ham = str(d.get("status", "")).lower()
            if durum_ham in ("ok", "basarili", "success", "tamam"):
                kayit["durum"] = "yerlestirildi_raporda_yok"
            elif lid in dock_to or "timeout" in durum_ham or \
                    "zaman" in durum_ham:
                kayit["durum"] = "yerlestirme_zaman_asimi"
            else:
                kayit["durum"] = "yerlestirme_hatasi"
            kayit["hata"] = d.get("error")
            kayit["vina_affinity"] = d.get("vina_affinity")
            kayit["yerlestirme_s"] = d.get("seconds")
        elif lid in dock_to:
            kayit["durum"] = "yerlestirme_zaman_asimi"
        elif k_gecen and lid not in k_gecen:
            kayit["durum"] = "elemeden_gecmedi"
        elif uc_b and lid not in uc_b:
            kayit["durum"] = ("3b_konformer_zaman_asimi" if lid in embed_to
                              else "3b_konformer_uretilemedi")
        elif k_secilen and lid not in k_secilen:
            kayit["durum"] = "ml_siralamasinda_secilmedi"
        elif k_secilen and lid in k_secilen:
            # KUSUR 42: burası eskiden "islenmedi" diyordu, yani iki ayrı
            # durum tek ada sıkışıyordu. Fark önemli: bu molekül ML'in
            # SEÇTİĞİ bir aday, yani kullanıcının en çok merak ettiği
            # ligandlardan biri; yerleştirme kaydının olmaması AŞAMA 4'ün
            # onun için hiç koşmadığı anlamına gelir. "işlenmedi" demek,
            # hiç seçilmemiş bir molekülle aynı kefeye koymaktı.
            kayit["durum"] = "aday_secildi_yerlestirilmedi"
        else:
            kayit["durum"] = "islenmedi"
        satirlar.append(kayit)

    defter = pd.DataFrame(satirlar)
    defter["aciklama"] = defter["durum"].map(DURUM_ACIKLAMA).fillna(
        "Durum eşlenemedi; boru hattı beklenmedik bir yolda sonlandı.")
    defter["durdugu_asama"] = defter["durum"].map(DURUM_ASAMA).fillna("?")
    defter["yerlestirildi"] = defter["durum"].isin(
        ["tamam", "yerlestirildi_raporda_yok"])
    # A81: poz stereosu sutununda BOS HUCRE kalmaz. Uc ayri cevap var ve
    # ucu de ayri yazilir: hic yerlestirilmedi / yerlestirildi ama o kosum
    # stereoya bakmadi (26 Aralik 2026 oncesi) / bakildi, sonucu su.
    if "poz_stereo" in defter.columns:
        defter["poz_stereo"] = defter["poz_stereo"].fillna("yerlestirilmedi")

    on = ["ligand_id", "durum", "durdugu_asama", "yerlestirildi",
          "vina_affinity", "aktivite_tahmini", "aciklama",
          # A81: stereo notu kullanicinin GORECEGI yerde dursun.
          "stereo_notu", "poz_stereo"]
    sira = [c for c in on if c in defter.columns] + \
           [c for c in defter.columns if c not in on]
    defter = defter[sira]

    # KUSUR 42: bu iki durum artık "sözlükte olmayan durum" diye DEĞİŞMEZ
    # ihlali sayılmıyor; ama görünmez de olmuyor. Değişmez sağlam olduğu
    # hâlde koşumun eksik kaldığını söyleyen tek yer burası.
    for _d, _c in (("aday_secildi_yerlestirilmedi",
                    "aday seçildi ama AŞAMA 4 onlar için hiç koşmadı"),
                   ("islenmedi",
                    "kütüphaneye girdi ama koşum sıraları gelmeden bitti")):
        _n = int((defter["durum"] == _d).sum())
        if _n:
            uyarilar.append(f"{_n} ligand: {_c} (durum: {_d}). Bu bir "
                            "tutarsızlık değil, koşumun kapsamıdır.")

    ozet: Dict[str, Any] = {
        "n_defter": int(len(defter)),
        "n_standart_kutuphane": int(len(std)),
        "n_standartlastirilamadi": int(
            (defter["durum"] == "standartlastirilamadi").sum()),
        "durum_dagilimi": {k: int(v) for k, v in
                           defter["durum"].value_counts().items()},
        # A81 (26 Aralik 2026): kac ligandda belirtilmemis stereo var.
        # ELEME DEGIL, etiket; sayinin kendisi kosumun kunyesine giriyor.
        "stereo_belirsiz_ligand": int((
            (pd.to_numeric(defter.get("stereo_merkez_belirsiz"),
                           errors="coerce").fillna(0) > 0)
            | (pd.to_numeric(defter.get("stereo_bag_belirsiz"),
                             errors="coerce").fillna(0) > 0)
        ).sum()) if "stereo_merkez_belirsiz" in defter.columns else None,
        "poz_stereo_dagilimi": ({k: int(v) for k, v in
                                 defter["poz_stereo"].value_counts().items()}
                                if "poz_stereo" in defter.columns else {}),
        "uyarilar": uyarilar,
    }
    return defter, ozet


def dogrula(defter: pd.DataFrame, n_girdi: int) -> List[str]:
    """DEĞİŞMEZ denetimi. Bozulursa sebebini döndürür (boş liste = sağlam)."""
    sorun: List[str] = []
    if len(defter) != n_girdi:
        sorun.append(f"defter {len(defter)} satir, girdi {n_girdi} ligand: "
                     "esit olmali")
    tekrar = defter["ligand_id"].duplicated()
    if tekrar.any():
        sorun.append(f"{int(tekrar.sum())} ligand defterde birden fazla kez: "
                     f"{defter.loc[tekrar, 'ligand_id'].tolist()[:5]}")
    bos = defter["durum"].isna() | (defter["durum"] == "")
    if bos.any():
        sorun.append(f"{int(bos.sum())} ligandin durumu bos")
    bilinmeyen = set(defter["durum"]) - set(DURUM_ACIKLAMA)
    if bilinmeyen:
        sorun.append(f"sozlukte olmayan durum: {sorted(bilinmeyen)}")
    return sorun


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hedef", default=None)
    args = ap.parse_args()
    if args.hedef:
        config.hedef_sec(args.hedef)
    C.banner("LİGAND DEFTERİ — hiçbir ligand sessizce düşmez")

    defter, ozet = defter_olustur()
    yol = config.RESULTS_DIR / "tum_ligandlar_durum.csv"
    defter.to_csv(yol, index=False)

    C.step("Durum dagilimi")
    for durum, n in sorted(ozet["durum_dagilimi"].items(),
                           key=lambda kv: -kv[1]):
        C.check(f"{durum:32s}", n)
    for u in ozet["uyarilar"]:
        C.warn(u)

    n_girdi = ozet["n_standart_kutuphane"] + ozet["n_standartlastirilamadi"]
    sorun = dogrula(defter, n_girdi)
    if sorun:
        for s in sorun:
            C.warn(f"DEGISMEZ BOZULDU: {s}")
    else:
        C.check("degismez: girdi == defter satiri", f"{n_girdi} [OK]")
    ozet["degismez_sorunlari"] = sorun
    C.check("defter", yol.name)
    C.write_summary(STAGE, ozet)
    return 1 if sorun else 0


if __name__ == "__main__":
    sys.exit(main())
