#!/usr/bin/env python3
"""
Çapraz hedef analizi — TAMAMLANMIŞ koşumları bir arada okur.

İKİ SORUYU YANITLAR, AYNI MEKANİZMAYLA:

  1) POLİFARMAKOLOJİ KESİŞİMİ (istenen çoklu etki)
     "EGFR, VEGFR2 ve c-MET'in HER ÜÇÜNDE de üst sıralara giren denizel
     aday hangisi?" Glioblastomada tek hedefi inhibe etmek çoğu zaman
     yetmiyor; bypass yolakları devreye giriyor. Birden fazla sürücüyü
     aynı anda tutan bir molekül bu yüzden ayrıca değerli.

  2) OFF-TARGET UYARISI (istenmeyen çoklu etki)
     "Bu aday AChE ya da MAO-B gibi BEYİN İÇİ yan hedeflere de sıkı
     bağlanıyor mu?" CNS hedefli bir molekülün kolinerjik ya da
     monoaminerjik sistemi de vurması bir yan etki sinyalidir.

İkisi de aynı işlemdir: farklı hedeflerin sonuç tablolarını ligand
kimliğinden birleştirmek. Fark NİYETTEDİR, hesapta değil. Bu yüzden tek
modül: iki ayrı kod yolu tutmak, ikisinden birinin sessizce bozulması
demekti.

HİÇBİR ŞEY SİLİNMEZ. Bu modül yalnızca İŞARETLER. Bir adayı yan hedef
uyarısı yüzünden ham veriden atmak, araştırmacının göremediği bir karar
vermek olurdu; uyarı etiketi ise görebileceği bir karardır.

────────────────────────────────────────────────────────────────────────
DÜRÜST SINIR — BUNU OKUMADAN SONUÇLARI KULLANMA
────────────────────────────────────────────────────────────────────────
Vina afiniteleri FARKLI RESEPTÖRLER ARASINDA doğrudan kıyaslanamaz.
Skor, cebin hacmine ve atom sayısına göre sistematik olarak kayar: büyük
bir cebe sahip protein, aynı moleküle neredeyse her zaman daha negatif
skor verir. Yani "CMNPD123 AChE'de -9.1, EGFR'de -8.4, demek ki AChE'yi
daha çok seviyor" cümlesi YANLIŞTIR.

Bu modül bu yüzden iki ölçüt kullanır ve HANGİSİNİ kullandığını her
satırda söyler:

  * `referans` (TERCİH EDİLEN): adayın skoru, O HEDEFİN KENDİ referans
    ilacının skoruna göre. Her hedef kendi eşiğiyle ölçüldüğü için cep
    kayması büyük ölçüde sadeleşir. "Donepezil'den iyi bağlanıyor"
    cümlesi, "-9.1 kcal/mol" cümlesinden çok daha anlamlıdır.
  * `sira` (YEDEK): referans yoksa, adayın o hedefteki konsensüs sırası.
    Sıra görelidir, kütüphaneye bağlıdır ve hedefler arasında ancak
    kabaca kıyaslanır.

Mutlak kcal/mol farkı hiçbir yerde hedefler arası ölçüt olarak
KULLANILMAZ — yalnızca bilgi olarak gösterilir.

Kullanım:
    python src/capraz_hedef.py --liste
    python src/capraz_hedef.py --kesisim egfr,vegfr2,met --top 50
    python src/capraz_hedef.py --yan-hedef egfr --yan ache,maob
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import hedefler as HD  # noqa: E402

import pandas as pd  # noqa: E402

SONUC_DOSYASI = "consensus_ranking.csv"
OZET_DOSYASI = "06_consensus_ranking_summary.json"

# Yan hedef uyarısı için varsayılan ölçüt: aday, YAN HEDEFİN kendi referans
# ilacından daha iyi bağlanıyorsa işaretlenir. Eşik 0.0 kcal/mol, yani
# "referansla aynı ya da daha iyi". Gevşetmek için --yan-esik ver.
YAN_ESIK_VARSAYILAN = 0.0

# Kesişimde "üst sıra" sayılan varsayılan dilim.
KESISIM_TOP_VARSAYILAN = 50

# ---------------------------------------------------------------------------
# BU MODÜLÜN NE YAPMADIĞI — tek kaynak (A71, 25 Aralık 2026)
# ---------------------------------------------------------------------------
# ÖLÇÜLDÜ (25 Aralık 2026): tek hedefli bir çalışma ağacında (Colab işçisinin
# kurduğu ağacın aynısı) yan hedef seçili olarak aşama 6 koşturuldu. Sonuç:
# `ache` ve `maob` "koşum yok (FileNotFoundError)" diye ATLANDI, 21 adayın
# 21'i de "yan hedefte hiç ölçülmedi" çıktı. Yani kullanıcı yan hedef seçse
# bile Colab yolunda BUGÜN hiçbir şey ölçülmüyor.
#
# Sebep kusur değil, tasarım: bu modül yerleştirme YAPMAZ, iki ayrı koşumun
# bitmiş sonuç tablolarını ligand kimliğinden BİRLEŞTİRİR. İşçi yalnızca ana
# hedefi koşturduğu için yan hedeflerin tablosu o ağaçta yoktur.
#
# Bu cümleler SAYFAYA da gidiyor (docs/hesapla-hedefler.json → hesapla.js):
# tek yerde duruyorlar ki sayfa "yarım saat uzatır" gibi ölçülmemiş bir söz
# veremesin. Gerçek ölçüm için adayların yan hedeflere DOĞRUDAN
# yerleştirilmesi gerekiyor (DUZELTILECEKLER.md A21/a, A71).
# A71 / A21(a) — 25 Aralık 2026: ARTIK İKİ YOL VAR.
#
# Eskiden tek yol vardı ve o yol ölçüm değildi: başka hedeflerin bitmiş
# koşumlarını ligand kimliğinden birleştirmek. Ölçüldü (25 Aralık 2026):
# tek hedefli bir Colab ağacında 21 adayın 21'i "hiç ölçülmedi" çıktı.
# Şimdi `src/yan_hedef_kosumu.py` adayları yan hedeflere DOĞRUDAN
# yerleştiriyor ve o yolda her aday ölçülüyor (ölçüldü: 20/20).
#
# Aşağıdaki cümleler bu yüzden İKİ KÜMEYE ayrıldı. Hangisinin
# gösterileceğini `yan_hedef_durust_notlar(dogrudan=...)` seçiyor; sayfa
# ve işçi aynı kaynaktan okuyor, iki yerde ayrı cümle yazılmıyor.
YAN_HEDEF_NE_YAPAR = (
    "Yan hedef taraması adayları yan hedeflere DOĞRUDAN yerleştirir "
    "(AutoDock Vina, işlemci — GPU gerekmez) ve her adayı o hedefin kendi "
    "kontrol ilacıyla kıyaslar.")
YAN_HEDEF_ESKI_YOL = (
    "Doğrudan yerleştirme yapılmamışsa eski yola düşülür: başka hedeflerin "
    "BİTMİŞ koşumlarının tabloları molekül kimliğinden birleştirilir. O yol "
    "ölçüm değildir — bir adayın orada bulunması, o hedefin kendi elemesinden "
    "ve kendi sıralamasından geçmiş olmasına, yani tesadüfe bağlıdır.")
YAN_HEDEF_COLAB_SINIRI = (
    "Doğrudan yerleştirme yapılmazsa, kendi Colab'ında yalnızca ANA hedef "
    "koştuğu için yan hedef taraması hiçbir şey ÖLÇMEZ: her molekül için "
    "'yan hedefte hiç ölçülmedi' yazar. Ölçüldü (25 Aralık 2026): 21 adayın "
    "21'i böyle çıkmıştı.")
YAN_HEDEF_SURE = (
    "Doğrudan yerleştirme koşuma SÜRE EKLER: aday sayısı × yan hedef sayısı "
    "kadar Vina koşumu. Colab'da ölçülmedi; yerelde ölçülen tek sayı "
    "~87,5 s/ligand (başka bir makinede, 4 paralel iş).")
YAN_HEDEF_GERCEK_OLCUM = (
    "Her yan hedef kendi kontrol ilacıyla ölçülür ve kontrol AYNI koşumda "
    "yerleştirilir; kontrol yerleşmezse o hedef için uyarı ÜRETİLMEZ ve "
    "sebebi yazılır (uydurma eşikle 'temiz' demek, bakmamaktan kötüdür).")


def yan_hedef_durust_notlar(dogrudan: bool = True) -> List[str]:
    """Sayfanın ve işçinin kullandığı cümleler, bu sırayla.

    `dogrudan=True` (varsayılan): adaylar yan hedeflere gerçekten
    yerleştirilecek. `dogrudan=False`: eski yol, yani ölçüm yok.

    Tek yerde: aynı sözü sayfaya, "Ne olacak?" kutusuna ve işçinin uyarı
    listesine elle yazmak, birinin eskimesi demekti (A48'in dersi).
    """
    if dogrudan:
        return [YAN_HEDEF_NE_YAPAR, YAN_HEDEF_SURE, YAN_HEDEF_GERCEK_OLCUM,
                YAN_HEDEF_ESKI_YOL]
    return [YAN_HEDEF_ESKI_YOL, YAN_HEDEF_COLAB_SINIRI, YAN_HEDEF_GERCEK_OLCUM]


def yan_hedef_kisa_not(dogrudan: bool = True) -> str:
    """Tek cümle: "Şifreli gönder"e basmadan önce okunması gereken şey.

    "Ne olacak?" kutusuna cümlelerin tamamını koymak kutuyu kalabalık
    yapıyordu; kart hepsini gösteriyor.
    """
    return YAN_HEDEF_NE_YAPAR if dogrudan else YAN_HEDEF_COLAB_SINIRI


# ---------------------------------------------------------------------------
# Koşumları bulma
# ---------------------------------------------------------------------------
def hedef_kokleri(kok: Optional[Path] = None) -> Path:
    """Hedef klasörlerinin bulunduğu dizin.

    HER ÇAĞRIDA yeniden türetiliyor: config.PROJECT_ROOT çalışma anında
    kok_sec() ile değişebiliyor ve import anında yakalanan bir değer
    yanlış dizine bakardı (app/temizlik.py'de tam olarak bu kusur çıktı).
    """
    return Path(kok) if kok is not None else Path(config.PROJECT_ROOT)


def kosu_yolu(hedef: str, kok: Optional[Path] = None) -> Path:
    return hedef_kokleri(kok) / hedef / "results" / SONUC_DOSYASI


def kosulan_hedefler(kok: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Sonuç tablosu DİSKTE OLAN hedefler.

    Katalogda olup koşulmamış hedefi listelemez: "var" ile "koşuldu"
    karıştırılırsa kesişim sessizce eksik çıkar.
    """
    taban = hedef_kokleri(kok)
    bulunan: List[Dict[str, Any]] = []
    if not taban.is_dir():
        return bulunan
    for yol in sorted(taban.iterdir()):
        if not yol.is_dir():
            continue
        tablo = yol / "results" / SONUC_DOSYASI
        if not tablo.is_file():
            continue
        h = HD.KATALOG.get(yol.name)
        kayit: Dict[str, Any] = {
            "anahtar": yol.name,
            "ad": h.ad if h else yol.name,
            "tablo": tablo,
            "katalogda": h is not None,
            "n": None,
            "referans_adi": None,
            "referans_vina": None,
        }
        ozet = yol / "logs" / OZET_DOSYASI
        if not ozet.is_file():                       # eski düzen / farklı kök
            ozet = yol / OZET_DOSYASI
        if ozet.is_file():
            try:
                o = json.loads(ozet.read_text(encoding="utf-8"))
                ref = (o.get("referans") or {})
                kayit["referans_adi"] = ref.get("kontrol_adi") or o.get("control_name")
                kayit["referans_vina"] = ref.get("ref_vina")
                kayit["n"] = o.get("n_ranked")
            except (OSError, json.JSONDecodeError):
                pass
        bulunan.append(kayit)
    return bulunan


def hedef_tablosu(hedef: str, kok: Optional[Path] = None) -> pd.DataFrame:
    """Bir hedefin sonuç tablosu, KONTROL SATIRI AYIKLANMIŞ halde.

    Kontrol bir aday değil, bir ölçü çubuğudur. Kesişimde ya da yan hedef
    taramasında aday gibi sayılırsa her hedefte "ortak bulunan molekül"
    olarak çıkardı.
    """
    yol = kosu_yolu(hedef, kok)
    if not yol.is_file():
        raise FileNotFoundError(
            f"{hedef} icin sonuc tablosu yok: {yol}\n"
            f"Once bu hedefi kostur: python src/run_all.py --hedef {hedef}")
    df = pd.read_csv(yol)
    if "ligand_id" not in df.columns:
        raise ValueError(f"{yol} icinde 'ligand_id' kolonu yok.")
    if "is_control" in df.columns:
        df = df[df["is_control"].fillna(0).astype(int) == 0]
    df = df.copy()
    df["hedef"] = hedef
    return df.reset_index(drop=True)


def dogrudan_tablo(yan: str, kok: Optional[Path] = None,
                   ana: Optional[str] = None) -> Optional[pd.DataFrame]:
    """Yan hedefe DOĞRUDAN yerleştirmeden çıkan tablo (A21/a, A71).

    `src/yan_hedef_kosumu.py` her yan hedef için ana ağaca
    `results/yan_hedef_docking_<yan>.csv` yazıyor: adaylar o yan hedefe
    gerçekten yerleştirilmiş, ölçü çubuğu da aynı koşumdaki kontrol
    ilacı. Böyle bir tablo varsa **o kullanılır**, çünkü bu gerçek bir
    ölçümdür; yoksa `None` döner ve çağıran eski yola (başka bir hedefin
    tamamlanmış koşumu) düşer.

    İki yol arasındaki fark, "ölçüldü mü" sorusunun cevabını değiştirir:
    doğrudan yerleştirmede HER aday ölçülür, eski yolda yalnızca
    tesadüfen o hedefin havuzuna girmiş olanlar.
    """
    import yan_hedef_kosumu as YK  # noqa: PLC0415
    kk = Path(kok) if kok else hedef_kokleri()
    anahtar = ana or config.HEDEF.anahtar
    yol = kk / anahtar / "results" / YK.tablo_adi(yan)
    if not yol.is_file():
        return None
    df = pd.read_csv(yol)
    if "ligand_id" not in df.columns:
        return None
    df = df.copy()
    df["ligand_id"] = df["ligand_id"].astype(str)
    df["hedef"] = yan
    # Nereden geldigi KAYBOLMUYOR: ozet ve sonuc sayfasi "bu yan hedef
    # gercekten olculdu" diyebilsin diye.
    df["yan_kaynak"] = "dogrudan_yerlestirme"
    return df.reset_index(drop=True)


def _olcut_kolonu(df: pd.DataFrame) -> Tuple[str, str]:
    """Hangi ölçütle kıyaslayacağız? (kolon_adi, olcut_adi)

    Tercih sırası modül docstring'inde gerekçesiyle yazılı.
    """
    if "ref_delta" in df.columns and df["ref_delta"].notna().any():
        return "ref_delta", "referans"
    if "consensus_rank" in df.columns:
        return "consensus_rank", "sira"
    return "vina_affinity", "mutlak"


# ---------------------------------------------------------------------------
# 1) Polifarmakoloji kesişimi
# ---------------------------------------------------------------------------
def kesisim(hedef_listesi: List[str], top: int = KESISIM_TOP_VARSAYILAN,
            kok: Optional[Path] = None, en_az: int = 2
            ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Birden fazla hedefin üst diliminde ORTAK olan adaylar.

    top: her hedefte "üst sıra" sayılan aday sayısı (consensus_rank'e göre).
    en_az: kaç hedefte birden görünmesi gerektiği.

    Döndürülen tablo her ortak aday için: kaç hedefte geçtiği, hangi
    hedeflerde, her hedefteki sırası ve referans farkı.
    """
    if len(hedef_listesi) < 2:
        raise ValueError("Kesisim icin en az iki hedef gerekli.")
    ozet: Dict[str, Any] = {"hedefler": list(hedef_listesi), "top": int(top),
                            "en_az": int(en_az), "hedef_bilgi": {}, "uyari": []}
    parcalar: List[pd.DataFrame] = []
    for h in hedef_listesi:
        df = hedef_tablosu(h, kok)
        kolon, olcut = _olcut_kolonu(df)
        if "consensus_rank" in df.columns:
            df = df.sort_values("consensus_rank")
        ust = df.head(top).copy()
        ozet["hedef_bilgi"][h] = {"n_toplam": int(len(df)),
                                  "n_ust": int(len(ust)),
                                  "olcut": olcut}
        if olcut == "mutlak":
            ozet["uyari"].append(
                f"{h}: ne referans esigi ne de konsensus sirasi var; bu "
                "hedefte yalnizca mutlak kcal/mol kaldi ve o hedefler "
                "arasinda kiyaslanamaz.")
        kucuk = ust[["ligand_id", "hedef"]].copy()
        for ek in ("consensus_rank", "ref_delta", "vina_affinity",
                   "source_name", "smiles"):
            kucuk[ek] = ust[ek] if ek in ust.columns else pd.NA
        parcalar.append(kucuk)

    uzun = pd.concat(parcalar, ignore_index=True)
    sayim = uzun.groupby("ligand_id")["hedef"].nunique()
    ortak = sorted(sayim[sayim >= en_az].index)
    ozet["n_ortak"] = len(ortak)
    if not ortak:
        return pd.DataFrame(columns=["ligand_id", "n_hedef", "hedefler"]), ozet

    satirlar: List[Dict[str, Any]] = []
    for lid in ortak:
        alt = uzun[uzun["ligand_id"] == lid]
        kayit: Dict[str, Any] = {
            "ligand_id": lid,
            "n_hedef": int(alt["hedef"].nunique()),
            "hedefler": "|".join(sorted(alt["hedef"].unique())),
        }
        ad = alt["source_name"].dropna()
        kayit["source_name"] = ad.iloc[0] if len(ad) else None
        smi = alt["smiles"].dropna()
        kayit["smiles"] = smi.iloc[0] if len(smi) else None
        for h in hedef_listesi:
            sat = alt[alt["hedef"] == h]
            kayit[f"sira_{h}"] = (int(sat["consensus_rank"].iloc[0])
                                  if len(sat) and pd.notna(
                                      sat["consensus_rank"].iloc[0]) else None)
            kayit[f"reffark_{h}"] = (round(float(sat["ref_delta"].iloc[0]), 3)
                                     if len(sat) and pd.notna(
                                         sat["ref_delta"].iloc[0]) else None)
        # En kötü sırası: polifarmakolojide zayıf halka belirleyicidir.
        siralar = [kayit[f"sira_{h}"] for h in hedef_listesi
                   if kayit[f"sira_{h}"] is not None]
        kayit["en_kotu_sira"] = max(siralar) if siralar else None
        farklar = [kayit[f"reffark_{h}"] for h in hedef_listesi
                   if kayit[f"reffark_{h}"] is not None]
        # Hepsinde referansı geçiyor mu? Polifarmakoloji iddiasının en
        # güçlü hali budur.
        kayit["hepsinde_referans_ustu"] = (
            bool(farklar) and len(farklar) == kayit["n_hedef"]
            and all(f < 0 for f in farklar))
        satirlar.append(kayit)

    out = pd.DataFrame(satirlar)
    out = out.sort_values(["n_hedef", "en_kotu_sira"],
                          ascending=[False, True], na_position="last")
    return out.reset_index(drop=True), ozet


# ---------------------------------------------------------------------------
# 2) Off-target (yan hedef) işaretleme
# ---------------------------------------------------------------------------
def yan_hedef_isaretle(ana_df: pd.DataFrame, yan_hedefler: List[str],
                       esik: float = YAN_ESIK_VARSAYILAN,
                       kok: Optional[Path] = None,
                       ana: Optional[str] = None
                       ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Ana hedefin tablosuna yan hedef uyarısı kolonları ekle.

    ÖLÇÜT: aday, YAN HEDEFİN KENDİ referans ilacından daha iyi (ya da
    `esik` kadar yakın) bağlanıyorsa işaretlenir. Her hedef kendi eşiğiyle
    ölçüldüğü için bu kıyas reseptörler arası cep kaymasından büyük
    ölçüde arınıktır.

    Yan hedefte referans eşiği yoksa o hedef için uyarı ÜRETİLMEZ ve
    sebebi özette yazılır — uydurma bir eşikle "uyarı yok" demek,
    gerçekten bakmış olmaktan daha kötüdür.

    ────────────────────────────────────────────────────────────────────
    KUSUR 31 (18 Aralık 2026) — "ÖLÇÜLMEDİ" ile "TEMİZ" AYNI ŞEY DEĞİL
    ────────────────────────────────────────────────────────────────────
    Bu fonksiyon iki BAĞIMSIZ koşunun sonuç tablosunu ligand kimliğinden
    birleştiriyor. Bir adayın yan hedefin tablosunda bulunması için o yan
    hedefin KENDİ elemesinden geçmiş, KENDİ ML sıralamasında üst dilime
    girmiş ve o hedefe yerleştirilmiş olması gerekiyor. Bu tesadüfe kalır.

    Eski kod, tabloda bulunmayan ligandı `continue` ile atlıyordu; ligand
    0 uyarıyla, yani TEMİZ görünerek tabloya giriyordu. Ölçülmemiş molekül
    ile ölçülüp temiz çıkmış molekül birbirinden ayırt edilemiyordu.

    ÖLÇÜLDÜ (gerçek koşum verisi, 18 Aralık 2026):
      EGFR    7 aday -> AChE'de 0/7,  MAO-B'de 0/7  ölçüldü
      VEGFR2 19 aday -> AChE'de 3/19, MAO-B'de 4/19 ölçüldü
      c-MET  20 aday -> AChE'de 6/20, MAO-B'de 5/20 ölçüldü
    Buna rağmen yayındaki EGFR sayfası "tarama koştu ve sonucu temiz çıktı"
    diyordu. Cümle, dürüst olmak için yazılmıştı; kapsam denetlenmediği
    için dürüstlüğün tersine dönmüştü.

    HİÇBİR SATIR SİLİNMEZ. Eklenen kolonlar:
      yan_hedef_uyari     : kaç yan hedefte işaret var (0 = işaret yok)
      yan_hedef_liste     : hangileri, farkıyla ("ache:-0.84|maob:-0.12")
      yan_hedef_bakilan   : tablosu bulunan yan hedef sayısı (KOŞUM düzeyi)
      yan_hedef_olculen   : BU ligandın gerçekten ölçüldüğü yan hedef
                            sayısı (MOLEKÜL düzeyi — asıl soru bu)
      yan_hedef_olculmeyen: bu ligandın ölçülmediği yan hedefler
      yan_hedef_durum     : olculmedi | kismen_olculdu | olculdu_temiz |
                            olculdu_uyari

    `ana`: ana hedefin anahtarı. Doğrudan yerleştirme tabloları ANA
    hedefin ağacında duruyor; verilmezse `config.HEDEF.anahtar`
    kullanılıyor. Açıkça geçirilebilmesi, aşama 6'nın hangi hedefi
    işlediğini örtük bırakmamak için.

    `yan_hedef_bakilan` tek başına YETMEZ: o yalnızca koşumun kaç yan
    hedefe baktığını söyler, BU molekülün o hedeflerde ölçülüp
    ölçülmediğini değil. Kusur tam olarak bu ikisinin karıştırılmasıydı.
    """
    df = ana_df.copy()
    ozet: Dict[str, Any] = {"yan_hedefler": list(yan_hedefler),
                            "esik": float(esik), "bakilan": [],
                            "atlanan": {}, "n_isaretli": 0}
    isaretler: Dict[str, List[str]] = {str(l): [] for l in df["ligand_id"]}
    # Hangi ligand hangi yan hedefte GERCEKTEN olculdu: isaret var mi
    # sorusundan AYRI tutuluyor, cunku "olculdu ve temiz" ile "hic
    # olculmedi" ayni isaretsiz hali veriyor.
    olculdu: Dict[str, List[str]] = {str(l): [] for l in df["ligand_id"]}

    # Hangi yan hedef DOGRUDAN yerlestirmeyle olculdu: ozete yaziliyor,
    # cunku "gercekten olculdu" ile "baska bir kosumun tablosuyla
    # birlestirildi" ayni guvende degil.
    ozet["dogrudan"] = []
    for yan in yan_hedefler:
        # A21(a) / A71: once GERCEK olcum aranıyor. Varsa o kullanılıyor;
        # eski yol (baska bir hedefin tamamlanmis kosumu) yalnizca YEDEK.
        ydf = dogrudan_tablo(yan, kok, ana)
        if ydf is not None:
            ozet["dogrudan"].append(yan)
        else:
            try:
                ydf = hedef_tablosu(yan, kok)
            except (FileNotFoundError, ValueError) as exc:
                ozet["atlanan"][yan] = (
                    f"kosum yok ({type(exc).__name__}) -- bu yan hedefe "
                    "dogrudan yerlestirme de yapilmamis")
                continue
        if "ref_delta" not in ydf.columns or not ydf["ref_delta"].notna().any():
            ozet["atlanan"][yan] = (
                "referans esigi yok -- bu yan hedefte uyari URETILMEDI "
                "(uydurma esikle 'temiz' demek, bakmamaktan kotudur)")
            continue
        ozet["bakilan"].append(yan)
        eslesme = ydf.set_index(ydf["ligand_id"].astype(str))["ref_delta"]
        for lid in isaretler:
            if lid not in eslesme.index:
                # Bu ligand yan hedefin havuzuna hic girmemis: OLCUM YOK.
                # Atlamak serbest, ama atlandigi KAYDEDILMELI -- yoksa
                # asagida "temiz" sayilir (kusur 31).
                continue
            fark = eslesme.loc[lid]
            if hasattr(fark, "iloc"):              # aynı kimlik birden çok kez
                fark = fark.iloc[0]
            if pd.isna(fark):
                # Satir var ama ref_delta bos: olcu cubugu yok, yani bu
                # ligand icin de olcum YAPILMAMIS sayilir.
                continue
            olculdu[lid].append(yan)
            if float(fark) <= esik:
                isaretler[lid].append(f"{yan}:{float(fark):+.2f}")

    bakilan = list(ozet["bakilan"])
    n_bakilan = len(bakilan)

    def _durum(lid: str) -> str:
        """Molekül başına yan hedef durumu. Dört değer, hepsi ayrı anlam.

        Sira onemli: bir uyari varsa olcum kesinlikle yapilmistir, bu
        yuzden uyari once bakilir.
        """
        if isaretler[lid]:
            return "olculdu_uyari"
        n_olc = len(olculdu[lid])
        if n_olc == 0:
            return "olculmedi"
        if n_olc < n_bakilan:
            return "kismen_olculdu"
        return "olculdu_temiz"

    kimlikler = [str(l) for l in df["ligand_id"]]
    df["yan_hedef_uyari"] = [len(isaretler[l]) for l in kimlikler]
    df["yan_hedef_liste"] = ["|".join(isaretler[l]) for l in kimlikler]
    df["yan_hedef_bakilan"] = n_bakilan
    df["yan_hedef_olculen"] = [len(olculdu[l]) for l in kimlikler]
    df["yan_hedef_olculmeyen"] = [
        "|".join([y for y in bakilan if y not in olculdu[l]]) for l in kimlikler]
    df["yan_hedef_durum"] = [_durum(l) for l in kimlikler]

    ozet["n_isaretli"] = int((df["yan_hedef_uyari"] > 0).sum())
    ozet["n_aday"] = int(len(df))
    # KOSUM duzeyinde kapsam: site ve rapor bu sayilari kullanarak
    # "bakildi-temiz" ile "bakilmadi"yi AYRI cumlelerle anlatiyor.
    ozet["n_hic_olculmeyen"] = int((df["yan_hedef_durum"] == "olculmedi").sum())
    ozet["n_kismen_olculen"] = int((df["yan_hedef_durum"] == "kismen_olculdu").sum())
    ozet["n_tam_olculen"] = int((df["yan_hedef_olculen"] == n_bakilan).sum()
                                ) if n_bakilan else 0
    # Yan hedef basina kac aday olculdu: hangi hedefin kapsamsiz kaldigi
    # tek bir toplamda kaybolmasin.
    ozet["olcum_kapsami"] = {
        y: int(sum(1 for l in kimlikler if y in olculdu[l])) for y in bakilan}
    return df, ozet


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _liste_yaz(kayitlar: List[Dict[str, Any]]) -> None:
    if not kayitlar:
        print("  Hic tamamlanmis kosum yok.")
        print(f"  Aranan: <kok>/<hedef>/results/{SONUC_DOSYASI}")
        print(f"  Kok: {hedef_kokleri()}")
        return
    print(f"  {'hedef':10s} {'ad':10s} {'aday':>6s}  referans esigi")
    print("  " + "-" * 64)
    for k in kayitlar:
        ref = ("-" if k["referans_vina"] is None
               else f"{k['referans_adi']} = {k['referans_vina']:.2f} kcal/mol")
        etiket = k["ad"] + ("" if k["katalogda"] else " (katalog disi)")
        print(f"  {k['anahtar']:10s} {etiket:10.10s} "
              f"{(k['n'] if k['n'] is not None else '?'):>6}  {ref}")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Capraz hedef analizi: polifarmakoloji kesisimi ve "
                    "yan hedef isaretlemesi.")
    ap.add_argument("--kok", default=None,
                    help="Proje kokü (varsayilan: GBM_ROOT ya da bu depo)")
    ap.add_argument("--liste", action="store_true",
                    help="Tamamlanmis kosumlari listele ve cik")
    ap.add_argument("--kesisim", default=None, metavar="H1,H2[,H3]",
                    help="Bu hedeflerin ust diliminde ortak adaylari bul")
    ap.add_argument("--top", type=int, default=KESISIM_TOP_VARSAYILAN,
                    help=f"Kesisimde ust dilim (varsayilan {KESISIM_TOP_VARSAYILAN})")
    ap.add_argument("--en-az", type=int, default=2,
                    help="Kac hedefte birden gorunsun (varsayilan 2)")
    ap.add_argument("--yan-hedef", default=None, metavar="ANA",
                    help="Bu hedefin adaylarini yan hedeflere karsi isaretle")
    ap.add_argument("--yan", default="ache,maob", metavar="H1,H2",
                    help="Yan hedefler (varsayilan: ache,maob)")
    ap.add_argument("--yan-esik", type=float, default=YAN_ESIK_VARSAYILAN,
                    help="Yan hedef uyari esigi, kcal/mol "
                         f"(varsayilan {YAN_ESIK_VARSAYILAN})")
    ap.add_argument("--cikti", default=None, help="Sonucu bu CSV'ye yaz")
    ap.add_argument("--json", action="store_true", help="Ozeti JSON bas")
    args = ap.parse_args(argv)

    if args.kok:
        config.kok_sec(Path(args.kok))
    elif not (config.ortam_oku("ROOT") or "").strip():
        config.kok_sec(Path(__file__).resolve().parent.parent)

    kayitlar = kosulan_hedefler()
    if args.liste or (not args.kesisim and not args.yan_hedef):
        print("=" * 70)
        print("  TAMAMLANMIS KOSUMLAR")
        print(f"  kok: {hedef_kokleri()}")
        print("=" * 70)
        _liste_yaz(kayitlar)
        if not args.liste:
            print("\n  Ne yapabilirsin:")
            print("    --kesisim egfr,vegfr2,met   ortak adaylar")
            print("    --yan-hedef egfr --yan ache,maob   yan etki isareti")
        return 0

    if args.kesisim:
        hedef_listesi = [h.strip() for h in args.kesisim.split(",") if h.strip()]
        try:
            out, ozet = kesisim(hedef_listesi, args.top, en_az=args.en_az)
        except (ValueError, FileNotFoundError) as exc:
            print(f"[HATA] {exc}")
            return 1
        print("=" * 70)
        print(f"  POLIFARMAKOLOJI KESISIMI: {', '.join(hedef_listesi)}")
        print("=" * 70)
        for h, bilgi in ozet["hedef_bilgi"].items():
            print(f"  {h:10s} {bilgi['n_ust']:4d} / {bilgi['n_toplam']:4d} aday "
                  f"(olcut: {bilgi['olcut']})")
        for u in ozet["uyari"]:
            print(f"  [DIKKAT] {u}")
        print(f"\n  En az {args.en_az} hedefte ortak: {ozet['n_ortak']} aday")
        if not out.empty:
            goster = ["ligand_id", "n_hedef", "hedefler", "en_kotu_sira",
                      "hepsinde_referans_ustu"]
            with pd.option_context("display.width", 200,
                                   "display.max_columns", 30):
                print()
                print(out[goster].head(25).to_string(index=False))
            n_hep = int(out["hepsinde_referans_ustu"].sum())
            print(f"\n  Hepsinde referans ilaci GECEN: {n_hep}")
        print("\n  SINIR: Vina skorlari farkli reseptorler arasinda dogrudan")
        print("  kiyaslanamaz. Bu tablo her hedefin KENDI referansina ya da")
        print("  kendi siralamasina gore kurulmustur; mutlak kcal/mol farki")
        print("  hedefler arasi olcut olarak KULLANILMAMISTIR.")
        if args.cikti:
            Path(args.cikti).parent.mkdir(parents=True, exist_ok=True)
            out.to_csv(args.cikti, index=False)
            print(f"\n  yazildi: {args.cikti}")
        if args.json:
            print(json.dumps(ozet, ensure_ascii=False, indent=2, default=str))
        return 0

    # --yan-hedef
    yanlar = [h.strip() for h in args.yan.split(",") if h.strip()]
    try:
        ana = hedef_tablosu(args.yan_hedef)
    except (FileNotFoundError, ValueError) as exc:
        print(f"[HATA] {exc}")
        return 1
    out, ozet = yan_hedef_isaretle(ana, yanlar, args.yan_esik)
    print("=" * 70)
    print(f"  YAN HEDEF ISARETLEMESI: ana hedef {args.yan_hedef}")
    print("=" * 70)
    print(f"  bakilan yan hedef : {', '.join(ozet['bakilan']) or 'HICBIRI'}")
    for h, sebep in ozet["atlanan"].items():
        print(f"  [ATLANDI] {h}: {sebep}")
    print(f"  isaretlenen aday  : {ozet['n_isaretli']} / {ozet['n_aday']}")
    # KAPSAM, isaretten AYRI basiliyor: "0 isaret" cumlesi tek basina
    # yaniltici (kusur 31). Once kac adayin gercekten olculdugu soyleniyor.
    print(f"  HIC olculmeyen    : {ozet['n_hic_olculmeyen']} / {ozet['n_aday']}"
          "  <- bu adaylar icin 'temiz' DENEMEZ")
    print(f"  kismen olculen    : {ozet['n_kismen_olculen']} / {ozet['n_aday']}")
    print(f"  tam olculen       : {ozet['n_tam_olculen']} / {ozet['n_aday']}")
    for _y, _n in (ozet.get("olcum_kapsami") or {}).items():
        print(f"    {_y}: {_n} / {ozet['n_aday']} aday olculdu")
    print("  (HICBIR SATIR SILINMEDI -- yalnizca isaretlendi)")
    if ozet["n_isaretli"]:
        g = out[out["yan_hedef_uyari"] > 0]
        kolon = [k for k in ("ligand_id", "consensus_rank", "vina_affinity",
                             "ref_delta", "yan_hedef_liste") if k in g.columns]
        print()
        print(g[kolon].head(25).to_string(index=False))
    if args.cikti:
        Path(args.cikti).parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(args.cikti, index=False)
        print(f"\n  yazildi: {args.cikti}")
    if args.json:
        print(json.dumps(ozet, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
