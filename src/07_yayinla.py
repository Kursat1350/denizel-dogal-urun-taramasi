#!/usr/bin/env python3
"""
AŞAMA 7 — Statik yayın (GitHub Pages'e hazır)
==============================================

NEDEN BU AŞAMA VAR
------------------
Bu taramanın cevabı SONLU: belirli sayıda aday, bir kez hesaplanıyor. Onu
canlı bir servis olarak sunmak (her ziyaretçi geldiğinde saatlerce docking
koşturmak) ne Colab'ın kurallarına ne de herhangi bir bütçeye sığıyor.
Doğru biçim şu: bir kez düzgün koştur, sonucu STATİK olarak yayınla.

Üretilenler:
  site/index.html   — tek dosya, sunucu gerekmez, veri içine gömülü
  site/veri.json    — aynı veri, makine okunur (atıf/yeniden kullanım için)
  site/figures/     — varsa aşama grafikleri

site/ klasörünü bir GitHub deposuna koy, Settings -> Pages -> "Deploy from
branch" seç; birkaç dakika içinde yayında olur. Hiçbir sunucu, kota ya da
ödeme gerekmez; trafik sınırı yoktur çünkü hesaplama yapılmıyor.

İKİ KATMANLI YAYIN
------------------
Ziyaretçilerin büyük kısmı SONUCA bakmaya gelir; onlar sayfayı açar açmaz
tabloyu görür (hesaplama yok, bekleme yok). Gerçekten koşturmak isteyen
azınlık için sayfanın en üstünde ince bir şerit vardır: "kendi molekülünü
dene" -> Google Colab. O koşum ZİYARETÇİNİN KENDİ Colab kotasında olur;
bu projenin sahibine sunucu, kuyruk ya da fatura çıkmaz. Şeridin bağlantısı
bir GitHub deposu gerektirir (bkz. --colab-depo ve YAYINLA.md).

DÜRÜSTLÜK KURALI
----------------
Rapor, koşumun GERÇEKTEN ne yaptığını yazar. GNINA (CNN yeniden skorlama)
koşmadıysa sayfada bunu açıkça söyler ve sebebini yazar; sessizce atlanmış
gibi görünmez. Eksik bileşen varsa konsensüsün hangi bileşenlerle kurulduğu
listelenir.

Kullanım:
  python src/07_yayinla.py
  python src/07_yayinla.py --cikti site --baslik "VEGFR2 denizel tarama"
  python src/07_yayinla.py --hedef vegfr2        # baslik hedeften uretilir
  python src/07_yayinla.py --colab-depo kullanici/depo     # Colab seridi
  python src/07_yayinla.py --colab-yok                     # serit olmasin
"""

from __future__ import annotations

import argparse
import html as _html
import json
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C
import config
# A61/4: kart gorunumu ADMET etiketlerini KADEMEYE gore ayiriyor; kademe
# sozcukleri tek kaynakta (admet_modelleri) duruyor, burada yazilmiyor.
import admet_modelleri as AM
# Y4: metal uyarisinin metni ve hangi hedefte gecerli oldugu hedef
# katalogunda, tek kaynakta duruyor.
import hedefler as H
# A69: "KAPATILDI" sozu de tek kaynakta (src/testler.py); kart ve kunye
# onu kendi yazmiyor, yoksa yarin metin degisince kart eski sozu arardi.
import testler as T
import model_motoru as MM

STAGE = "07_yayinla"

# (kolon, başlık, ondalık) — yalnızca tabloda VAR OLANLAR gösterilir
# --------------------------------------------------------------------------
# ADMET ETIKET UC NOKTALARI — TEK KAYNAK (A2, 23 Aralik 2026)
#
# Kolon adlari ve uzun adlar eskiden bu dosyada UC ayri yerde elle
# yaziliydi. A2'nin "M" harfi icin bes CYP eklenince, elle yazilan her
# yer yeni uc noktalari SESSIZCE disarida birakti: olculmus bir sey
# sayfada hic gorunmedi. Artik hepsi admet_modelleri.HEDEFLER'den.
#
# ICE AKTARIM BASARISIZ OLURSA sayfa COKMEZ: bilinen iki uc noktaya
# duseriz (tahmin degil, en kucuk dogru kume) ve uyari basariz.
def _admet_uc_noktalar() -> List[str]:
    try:
        import admet_modelleri as _AM
        return sorted(_AM.HEDEFLER)
    except Exception as exc:                                 # noqa: BLE001
        print(f"  [UYARI] admet_modelleri okunamadi ({exc}); etiket "
              "kolonlari eski iki uc noktaya dusuruldu", file=sys.stderr)
        return ["herg", "pgp"]


def _admet_uzun_adlar() -> Dict[str, str]:
    """Yontem metninde gecen insan okunur adlar."""
    sabit = {"pgp": "P-gp (ABCB1, dışarı atma pompası)",
             "herg": "hERG (KCNH2, kalp potasyum kanalı)"}
    try:
        import admet_modelleri as _AM
        for _a, _h in _AM.HEDEFLER.items():
            sabit.setdefault(_a, f"{_h['kisa']} ({_h.get('gen', '?')})")
    except Exception:                                        # noqa: BLE001
        pass
    return sabit


def _admet_etiket_kolonlari() -> List[Tuple[str, str, Optional[int]]]:
    """(kolon, baslik, ondalik) uclusu: her uc nokta icin etiket + yakinlik.

    `*_etiket` kolonu ZORUNLU ve `*_yakinlik`tan ayri duruyor: icinde hem
    kademe ("uyari yok" / "sinirda" / "UYARI") hem de -- molekul modelin
    egitim kimyasinin disindaysa -- ekstrapolasyon uyarisi var. Olasiligi
    tek basina gostermek, tasiyamayacagi bir guvence vermek olurdu.
    """
    try:
        import admet_modelleri as _AM
        kisa = {a: _AM.HEDEFLER[a]["kisa"] for a in _AM.HEDEFLER}
    except Exception:                                        # noqa: BLE001
        kisa = {"pgp": "P-gp (pompa)", "herg": "hERG (kalp)"}
    satirlar: List[Tuple[str, str, Optional[int]]] = []
    for a in _admet_uc_noktalar():
        satirlar.append((f"{a}_etiket", f"{kisa.get(a, a)} etiketi", None))
    for a in _admet_uc_noktalar():
        satirlar.append((f"{a}_yakinlik",
                         f"{kisa.get(a, a)} modeline yakınlık", 2))
    return satirlar


_ADMET_ETIKET_KOLONLARI = _admet_etiket_kolonlari()


KOLONLAR = [
    ("consensus_rank", "#", 0),
    ("ligand_id", "Ligand", None),
    # DÜZELTME: burada "name" yazılıydı. consensus_ranking.csv'de böyle bir
    # kolon YOK (AŞAMA 2'den gelen ad kolonunun adı `source_name`), dolayısıyla
    # "Ad" kolonu hiç çizilmiyor ve aşağıdaki JS araması da bu anahtarda hiçbir
    # şey bulamıyordu. Sentetik test tablosunda `name` olduğu için gözden
    # kaçmıştı.
    ("source_name", "Ad", None),
    ("consensus_z", "Konsensüs Z", 3),
    ("aktivite_tahmini", "Tahmini pAktivite", 2),
    ("vina_affinity", "Vina (kcal/mol)", 2),
    # Referans (pozitif kontrol) esiginden fark. NEGATIF = referanstan iyi
    # bagliyor. Mutlak olcut: konsensus hesaplanamasa bile dolu olur.
    ("ref_delta", "Referanstan fark", 2),
    ("gnina_CNNscore", "CNNscore", 3),
    ("gnina_CNNaffinity", "CNNaffinity", 2),
    ("bbb_prob", "BBB olasılık", 2),
    # A44: BBB modeline yakinlik, molekul BASINA. P-gp/hERG'de bu kolon
    # vardi, BBB'de yoktu; oysa BBB ELEME yapiyor. Dusuk deger "model bu
    # molekule benzer bir sey gormemis" demek, yani sagdaki olasilik bir
    # tahmin degil bir EKSTRAPOLASYON.
    ("bbb_yakinlik", "BBB modeline yakınlık", 2),
    # ADMET ETIKETLERI (A22 P-gp, A23 hERG, A2 bes CYP). Satirlar
    # SILINMEZ: bu sayilarin hicbiri molekul elemedi, adaylar bunlara
    # bakilmadan siralandi. Liste yukarida tek kaynaktan uretiliyor;
    # eskiden burada ELLE yaziliydi ve yeni uc noktalar sessizce
    # sayfaya cikmiyordu.
    *_ADMET_ETIKET_KOLONLARI,
    # Yan hedef (off-target) isareti. Satir SILINMEZ: uyari bir hukum degil.
    # `yan_hedef_durum` BOS BIRAKILAMAZ: isaretsiz bir satir "olculdu ve
    # temiz" de olabilir "hic olculmedi" de, ve ikisi bambaska seyler
    # (kusur 31). Okuyan hangisi oldugunu molekul basina gormeli.
    ("yan_hedef_durum", "Yan hedef taraması", None),
    ("yan_hedef_liste", "Yan hedef uyarısı", None),
    # Etiket filtreleri: HICBIRI molekul elemedi (bkz. src/filtreler.py).
    # Aday basina GORUNUR olmalarinin sebebi kural 7: hicbir filtre bir
    # molekulu sessizce kaybettirmez, ama etiketi de gizlenmez.
    ("filtre_etiketleri", "Filtre etiketleri", None),
    ("sa_skoru", "Sentez zorluğu (SA)", 2),
    ("np_skoru", "Doğal ürün benzerliği (NP)", 2),
    ("key_residue_hits", "Anahtar kalıntı teması", 0),
    ("MW", "MA", 1),
    ("TPSA", "TPSA", 1),
    ("scaffold", "İskelet", None),
    ("smiles", "SMILES", None),
]


def _temiz(v: Any) -> Any:
    """JSON'a yazılabilir hale getir. json.dumps NaN/Infinity için GEÇERSİZ
    JSON üretir (literal `NaN`), tarayıcıda JSON.parse patlar.

    DÜZELTME: eski sıra `isinstance(v, (int, str, bool))` idi ve numpy
    skalerlerini kaçırıyordu. np.float64 Python float'ının alt sınıfıdır ama
    np.int64 int'in alt sınıfı DEĞİLDİR; o dal `str(v)` ile bitiyor, yani
    tamsayı kolonları JSON'a METİN olarak giriyordu. Sonuç: tarayıcıda
    `typeof deger === 'number'` yanlış çıkıp sıralama alfabetik oluyor
    ("10" < "2") ve ilk-10 kalınlaştırması çalışmıyordu. Kolonların hepsi
    sayısal olduğunda (iterrows tek tipli Seri döndürür) gerçekleşen bir
    durumdu; karışık tipli tabloda pandas Python int'i verdiği için
    sentetik testte görünmüyordu.
    """
    if v is None:
        return None
    if isinstance(v, (str, bool, np.bool_)):
        return bool(v) if isinstance(v, np.bool_) else v
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        f = float(v)
        return None if not math.isfinite(f) else round(f, 6)
    return str(v)


def _kacir(v: Any) -> str:
    """HTML gövdesine/öznitelik değerine güvenli gömme.

    DÜZELTME: künye değerleri, yöntem satırları ve `--baslik` ham olarak
    şablona yazılıyordu. Tablo verisi JSON'a gömüldüğü için zaten güvendeydi
    ama bunlar değildi; `&`, `<` içeren bir başlık ya da aşama özetinden gelen
    bir metin sayfanın işaretlemesini bozabilirdi.
    """
    return _html.escape("" if v is None else str(v), quote=True)


# ---------------------------------------------------------------------------
# "Kendi molekülünü dene" şeridi (Colab)
# ---------------------------------------------------------------------------
# Depo adı GitHub'ın izin verdiği karakterlerle sınırlanır. Bu yalnızca
# düzen denetimi değil GÜVENLİK denetimidir: bu değer bir URL'nin YOL kısmına
# giriyor; boşluk, "?", "#", "//" ya da ".." içeren bir girdi bağlantıyı başka
# bir yere çevirebilirdi.
DEPO_KALIBI = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*$")
NOTEBOOK_KALIBI = re.compile(r"^[A-Za-z0-9._/-]+\.ipynb$")
# git remote adresinden kullanici/depo çıkarma: hem https hem ssh biçimi.
GIT_KALIBI = re.compile(
    r"github\.com[:/]+(?P<depo>[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*?)"
    r"(?:\.git)?/?$")


def _git_deposu(kok: Path) -> Optional[str]:
    """Proje kökündeki git deposunun GitHub adını döndür (yoksa None).

    Depo adını elle vermek zorunda kalmamak için. git kurulu değilse, klasör
    bir depo değilse ya da `origin` GitHub'da değilse sessizce None döner —
    bu bir hata değil, yalnızca "otomatik çözülemedi" demektir.
    """
    try:
        sonuc = subprocess.run(
            ["git", "-C", str(kok), "config", "--get", "remote.origin.url"],
            capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None
    if sonuc.returncode != 0:
        return None
    m = GIT_KALIBI.search((sonuc.stdout or "").strip())
    return m.group("depo") if m else None


def colab_depo_coz(acik: Optional[str] = None,
                   kok: Optional[Path] = None) -> Tuple[Optional[str], str]:
    """(depo, nereden_geldigi) döndür. Sıra: CLI -> ortam -> git remote."""
    for deger, kaynak in ((acik, "--colab-depo"),
                          (config.COLAB_DEPO, "GBM_COLAB_DEPO")):
        if deger:
            temiz = str(deger).strip().removeprefix("https://github.com/")
            temiz = temiz.strip("/").removesuffix(".git")
            if not DEPO_KALIBI.match(temiz):
                raise ValueError(
                    f"{kaynak} ile verilen depo adi gecersiz: {deger!r}. "
                    "Beklenen bicim: kullanici/depo")
            return temiz, kaynak
    bulunan = _git_deposu(kok or config.PROJECT_ROOT)
    if bulunan and DEPO_KALIBI.match(bulunan):
        return bulunan, "git remote origin"
    return None, "cozulemedi"


def colab_baglantisi(depo: str, dal: str, notebook: str) -> str:
    if not DEPO_KALIBI.match(depo):
        raise ValueError(f"gecersiz depo adi: {depo!r}")
    if not NOTEBOOK_KALIBI.match(notebook) or ".." in notebook:
        raise ValueError(f"gecersiz notebook yolu: {notebook!r}")
    dal_t = dal.strip().strip("/")
    if not re.match(r"^[A-Za-z0-9._/-]+$", dal_t) or ".." in dal_t:
        raise ValueError(f"gecersiz dal adi: {dal!r}")
    return (f"https://colab.research.google.com/github/{depo}/blob/"
            f"{dal_t}/{notebook.lstrip('/')}")


def colab_blogu(baglanti: Optional[str]) -> str:
    """Sayfanın en üstündeki ince şerit.

    Neden ince: ziyaretçilerin çoğu sonuca bakmaya geliyor; tabloyu ekranın
    altına iten bir tanıtım bloğu onların işini zorlaştırırdı. Şerit tek
    satır, tablo yine ilk ekranda kalıyor.

    Neden Colab'in kendi rozet görseli (colab-badge.svg) KULLANILMIYOR: o
    görsel her ziyaretçide Google'a bir istek demek — hem dış bağımlılık hem
    de ziyaretçinin IP'sinin üçüncü tarafa gitmesi. Buton CSS ile çizildi;
    sayfa hâlâ tek dosya ve tamamen çevrimdışı açılabiliyor.
    """
    # A56 (23 Aralik 2026, Arat'in karari): dugme artik DOGRUDAN Colab'a
    # degil, SITENIN KENDI sayfasina gidiyor. Sebep: ana yol "sitede kur,
    # kendi Colab'inda kostur" oldu; ziyaretciyi once deftere atmak, onu
    # taramayi nereden kuracagini bilmeden Colab'da birakiyordu. Defter
    # baglantisi ikincil olarak duruyor (isi koşturacak taraf hala o).
    #
    # `../hesapla.html`: bu serit <hedef>/sonuc.html icinde, yani bir klasor
    # derinde duruyor; sayfa docs/ kokunde. Bagin BURADA uretilmesinin
    # sebebi, uretilmis HTML'i elle duzenlememek (A56 madde 3).
    if not baglanti:
        return ""
    return (
        '<div class="kolab">'
        '<span class="kolab-metin"><b>Kendi molekülünü dene.</b> '
        'Bu tarama senin SMILES\'inle, <b>senin kendi ücretsiz Colab '
        'kotanla</b> koşar — bu sayfa hiçbir hesaplama yapmaz, sunucusu '
        'yoktur. Taramayı sitede kurarsın, hesap senin Colab\'ında döner. '
        # YOLUN DENENME DURUMU BURADA YAZMIYOR, BILEREK (24 Aralik 2026).
        # Burada "bu yol henuz uctan uca denenmedi" yaziyordu; o cumle 24
        # Aralik'ta YANLIS oldu (yol o gun bastan sona kostu) ve bu sayfalar
        # yeniden uretilmedigi icin yanlis hali YAYINLANMAMISTI -- yani bir
        # sonraki uretimde sessizce yayina cikacakti. Olcum tek yerde
        # dursun diye (A48'in dersi) seridin isi yalnizca yonlendirmek:
        # durumun TAM ve OLCULMUS hali, dugmenin goturdugu hesapla.html
        # sayfasinin en ustunde duruyor.
        f'(İşçi defterini doğrudan açmak istersen: '
        f'<a href="{_kacir(baglanti)}" target="_blank" '
        'rel="noopener noreferrer">BASLA.ipynb</a>)</span>'
        '<a class="kolab-tus" href="../hesapla.html">Kendi molekülünü tara '
        '&#9655;</a>'
        '</div>')


def colab_notebook_guncelle(depo: str,
                            notebook: Optional[Path] = None) -> Optional[str]:
    """Ziyaretçi notebook'undaki `DEPO = "..."` satırını depo adıyla yaz.

    Buton ile notebook'un klonladığı depo AYNI olmak zorunda; biri
    güncellenip diğeri unutulursa buton açılıyor ama notebook yanlış (ya da
    var olmayan) bir depoyu klonluyor olurdu. Döndürülen: ne yapıldığı
    (None = dosya yok / değişiklik gerekmedi).
    """
    yol = notebook or (config.PROJECT_ROOT / config.COLAB_NOTEBOOK)
    if not yol.exists():
        # Proje kökü ile depo kökü ayrı olabilir (GBM_ROOT Drive'da, kaynak
        # başka yerde): notebook'u kaynak agacinin yaninda da ara.
        yedek = Path(__file__).resolve().parent.parent / config.COLAB_NOTEBOOK
        if not yedek.exists():
            return None
        yol = yedek
    try:
        ham = yol.read_bytes()
        belge = json.loads(ham.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        C.warn(f"notebook okunamadi ({yol.name}): {exc}")
        return None
    # DOSYANIN KENDI SATIR SONUNU KORU.
    #
    # KUSUR (11 Aralik 2026, CI ilk kosusunda yakalandi): burada
    # read_text + write_text kullaniliyordu. read_text evrensel satir
    # sonu cevirisi yapar (CRLF -> \n), write_text da platformun
    # varsayilanini yazar. Windows'ta bu gidip geliyordu ve hic belli
    # olmuyordu; LINUX'ta ise depoda CRLF duran notebook'u butunuyle
    # LF'ye ceviriyordu -- 460 satirlik sahte bir diff, ve icindeki
    # gercek tek satirlik degisiklik okunamaz hale geliyordu.
    # (Ayni tuzak DEVAM.md 3.1c'de yaziliydi; kodda kalmis.)
    satir_sonu = "\r\n" if ham.count(b"\r\n") > ham.count(b"\n") // 2 else "\n"

    yeni_satir = f'{config.COLAB_NOTEBOOK_ANAHTAR}"{depo}"'
    degisti = False
    for hucre in belge.get("cells", []):
        kaynak = hucre.get("source")
        if not isinstance(kaynak, list):
            continue
        for i, satir in enumerate(kaynak):
            if not satir.startswith(config.COLAB_NOTEBOOK_ANAHTAR):
                continue
            kuyruk = "\n" if satir.endswith("\n") else ""
            # Satirin sonundaki aciklamayi koru.
            yorum = ""
            if "#" in satir:
                yorum = "  " + satir[satir.index("#"):].rstrip("\n").strip()
            hedef = yeni_satir + yorum + kuyruk
            if satir != hedef:
                kaynak[i] = hedef
                degisti = True
    if not degisti:
        return None
    yol.write_text(json.dumps(belge, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8", newline=satir_sonu)
    return f"{yol.name} -> DEPO = \"{depo}\""


# Asama ozetlerinin hepsinde `_versions` var (common.write_summary onu
# kendiliginden ekliyor) ve icinde o asamayi KOSAN makinenin platformu
# yaziyor. Asama 0'in ozeti yoksa bile kosumun platformu buradan
# okunabiliyor. Sira: once asama 0'in okunakli adi ("Colab", "WSL2"),
# sonra isin agir asamalari.
PLATFORM_ASAMALARI = (
    ("04_docking", "aşama 4 (yerleştirme) özeti"),
    ("05_rescoring", "aşama 5 (yeniden skorlama) özeti"),
    ("03_dl_screening", "aşama 3 (tarama) özeti"),
    ("01_data_prep", "aşama 1 (veri hazırlığı) özeti"),
    ("06_consensus_ranking", "aşama 6 (sıralama) özeti"),
)


def _kosum_platformu(C, s0: Dict[str, Any],
                     ek_kosum_mu: bool = False
                     ) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """(platform, kosum tarihi, nereden okundugu). Yoksa (None, None, None).

    SAYFAYI URETEN makineye ASLA dusmuyor: bu alan kosumun nerede
    yapildigini soyluyor ve yayin baska bir makinede yapilabilir
    (ornegin kosum Colab'da, yayin WSL'de).

    Tarih de ayni kayittan geliyor: `_timestamp`, o asamayi kosan
    makinenin YEREL saati (saat dilimi yazmiyor), bu yuzden ekranda
    nereden geldigi belirtiliyor.
    """
    # EK KOSUMDA ASAMA 0'IN OZETI KULLANILMIYOR (kusur, olculdu 25 Aralik
    # 2026): ek kosumda asama 0 YENIDEN kosuyor ve kendi ozetini yaziyor,
    # yani buradaki "once asama 0" kurali kunyedeki "Kosum tarihi"ni
    # SESSIZCE ek kosumun tarihi yapiyordu -- ana kosum 2026-12-23 iken
    # kunye 2026-12-25 gosteriyordu. Asagidaki asamalar (4, 5, 3, 1) ek
    # kosumda yeniden kosmuyor, yani ozetleri ANA kosumun kaliyor.
    if s0.get("platform") and not ek_kosum_mu:
        return (str(s0["platform"]), s0.get("_timestamp"), "aşama 0 özeti")
    for asama, nereden in PLATFORM_ASAMALARI:
        ozet = C.read_summary(asama)
        ham = (ozet.get("_versions") or {}).get("platform")
        if ham:
            return str(ham), ozet.get("_timestamp"), nereden
    return None, None, None


def koken_bilgisi() -> Dict[str, Any]:
    """Her aşamanın summary json'undan koşumun gerçek künyesini topla.

    DÜZELTME (KRİTİK — yayınlanan rapor koşumu YANLIŞ anlatıyordu): buradaki
    anahtarların yarısı hiçbir özet dosyasında yoktu, bu yüzden hepsi sessizce
    None dönüyordu:
      * `s4["redock_rmsd"]`  -> gerçeği `s4["redock_validation"]["rmsd_top_pose"]`.
        Sonuç: redocking 1.48 Å ile GEÇMİŞ olsa bile sayfa "Protokol
        doğrulaması bu koşumda kayıtlı değil" yazıyordu. Bu dosyanın kendi
        "DÜRÜSTLÜK KURALI" başlığının tam tersi.
      * `s3["n_scored"]`     -> gerçeği `n_candidates_scored`
      * `s4["n_docked"]`     -> gerçeği `n_docked_ok`
      * `s1["n_final"]`      -> gerçeği `s1["chembl"]["n_molecules"]`
    Ayrıca exhaustiveness ve Vina sürümü config'ten okunuyordu: `--smoke`
    koşumunda gerçek değer 4'ken rapor 16 yazıyordu. Artık ikisi de AŞAMA 4'ün
    özetinden, yani KOŞUMUN KENDİSİNDEN geliyor; özet yoksa config'e düşülür
    ve bu durum alanın adında belli olur.
    """
    s0 = C.read_summary("00_setup")
    # A71 madde 8-iii: bu sonuc kac kosumda uretildi? Kaydi isci, ek
    # kosumun BASINDA yaziyor; burada yalnizca okunuyor.
    import ek_kosum as _EK  # noqa: PLC0415
    ek_kosum_kaydi = _EK.kosum_kaydini_oku(config.LOG_DIR)
    kosum_platformu = _kosum_platformu(C, s0, bool(ek_kosum_kaydi))
    s1 = C.read_summary("01_data_prep")
    # ASAMA 2'nin ozeti: filtre kunyesi (hangi filtre eledi/etiketledi ve
    # esigin kaynagi) buradan okunuyor.
    s2 = C.read_summary("02_bbb_admet")
    # A68: adim araligini isci yaziyor; asama ozetleriyle ayni
    # klasorde durdugu icin ayni okuyucu ile okunuyor.
    _s_aralik = C.read_summary("adim_araligi")
    s3 = C.read_summary("03_dl_screening")
    s4 = C.read_summary("04_docking")
    _maliyet = s4.get("docking_cost") or {}
    s5 = C.read_summary("05_rescoring")
    s6 = C.read_summary("06_consensus_ranking")
    # DAMGASIZ OZET (25 Aralik 2026, A5 olcumu sirasinda bulundu).
    # `common.write_summary` her ozete `_stage` ve `_timestamp` basiyor.
    # Bu damgayi tasimayan bir dosya boru hattinin yazdigi ozet DEGILDIR
    # (elle yazilmis ya da baska bir kosumdan kalmis olabilir). Yayindaki
    # EGFR sayfasinda tam bu oldu: asama 3 ozeti uc satirlik elle yazilmis
    # bir dosyaydi ve sayfa oradan "Taranan molekul 1204 / Aday secimi
    # 120" yaziyordu -- o kosum 200 ligandla kosmustu. Sayilari silmiyoruz
    # (okuyan kisi hic bir sey gormemekten kotu durumda kalmasin), ama
    # NEREDEN geldiklerini soyluyoruz.
    damgasiz = [ad for ad, oz in (("1 (veri hazırlığı)", s1),
                                  ("2 (ADMET/BBB)", s2),
                                  ("3 (tarama)", s3),
                                  ("4 (yerleştirme)", s4),
                                  ("5 (yeniden skorlama)", s5),
                                  ("6 (sıralama)", s6))
                if oz and not oz.get("_stage")]

    chembl = s1.get("chembl") or {}
    cmnpd = s1.get("cmnpd") or {}
    redock = s4.get("redock_validation") or {}
    bilesenler = s6.get("components_used") or []
    bilesen_metni = ", ".join(
        f"{b.get('component')}({'+' if (b.get('direction') or 0) > 0 else '-'},"
        f" w={b.get('weight')})"
        for b in bilesenler if isinstance(b, dict)) or None

    gnina_kullanildi = bool(s5.get("gnina_used"))
    cozum = config.hedef_cozum()
    ch = (cozum.get("chembl") or {})
    lig = cozum.get("ligand_resname") or config.LIGAND_RESNAME
    hedef_metni = (f"{config.HEDEF.gorunur_ad} — ChEMBL "
                   f"{config.TARGET_CHEMBL_ID}, PDB {config.PDB_ID}"
                   + (f", ko-kristal ligand {lig}" if lig else ""))
    if ch.get("pref_name"):
        hedef_metni += f" (ChEMBL adı: {ch['pref_name']})"
    return {
        "tarih": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        # KUSUR (25 Aralik 2026): burada `or config.platform_adi()` vardi.
        # Asama 0'in ozeti yoksa kunye, SAYFAYI URETEN makinenin adini
        # "Koşum platformu" diye yaziyordu. Yayindaki bes ornek sayfanin
        # hepsinde "WSL2" yaziyordu, oysa o makine yalnizca sayfayi
        # uretmisti. Yanlis bir cevap "bilinmiyor"dan kotudur (Kural 7).
        # Artik deger yalnizca KOSUMUN kendi ozetlerinden geliyor;
        # bulunamazsa alan "bilinmiyor" diyor ve ureten makine AYRI bir
        # satirda duruyor.
        "platform": kosum_platformu[0],
        "kosum_tarihi": kosum_platformu[1],
        # Ek kosum kaydi: kunyedeki "kac kosumda uretildi" satiri.
        "ek_kosum_satiri": _EK.kunye_satiri(ek_kosum_kaydi,
                                            kosum_platformu[1]),
        "ek_kosum_sayisi": len(ek_kosum_kaydi),
        "platform_kaynagi": kosum_platformu[2],
        "yayin_platformu": config.platform_adi(),
        "hedef": hedef_metni,
        "hedef_anahtari": config.HEDEF.anahtar,
        "hedef_adi": config.HEDEF.ad,
        "hastalik": config.HEDEF.hastalik or None,
        "hedef_notu": config.HEDEF.notlar or None,
        "kristal_ligand": lig,
        "kristal_ligand_secimi": cozum.get("ligand_secim_yolu"),
        "reseptor_zinciri": cozum.get("zincir"),
        "chembl_dogrulandi": ch.get("durum") == "dogrulandi",
        "chembl_pref_name": ch.get("pref_name"),
        "kapi_modu": config.KAPI_MODU,
        # A69: kapiyi kullanici da secebiliyor. ONCE o kosumun ASAMA 2
        # ozetinden okunuyor, yoksa bugunku katalogtan -- `kapi_gerekce`
        # ile ayni kalip. Kodun bugunku varsayilanini yazmak, kapisi elle
        # degistirilmis bir kosumun kunyesine YANLIS kapi adi koyardi.
        "kapi_adi": (s2.get("kapi_adi") or config.kapi_adi()),
        "bbb_uygulandi": bool(config.BBB_GEREKLI),
        # KULLANICININ TEST SECIMI (A69). Sayfanin en ustundeki serit ve
        # kunyedeki satir bunlari okuyor. Bos liste = hicbir sey
        # kapatilmadi; kunye bu durumda da bir sey yaziyor.
        # KAYIT YOKSA `None`, bos liste DEGIL. Bos liste "hicbiri kapali
        # degil" demek; eski bir kosumda o kaydi hic yazmamistik, yani
        # dogru soz "bilmiyoruz". Bos liste yazmak, bilmedigimiz bir sey
        # icin guvence vermek olurdu.
        "test_kapali_ozeti": (list(s2["kapali_ozeti"])
                              if "kapali_ozeti" in s2 else None),
        "test_secimi": (dict(s2["test_secimi"])
                        if s2.get("test_secimi") else None),
        # A68: adim araligini ISCI yaziyor (kosum agacindaki
        # logs/adim_araligi_summary.json). Burada da "yoksa None": kayit
        # olmayan bir kosum icin "hepsi kostu" demiyoruz.
        "adim_araligi": (dict(_s_aralik) if _s_aralik else None),
        "test_beyin_kapisi_kapali": bool(s2.get("beyin_kapisi_kapali")),
        "test_admet_kapali_uclar": list(s2.get("admet_kapali_uclar") or []),
        "test_ilac_benzerligi_acik": s2.get(
            "ilac_benzerligi_etiketleri_acik"),
        # A3: kapinin gerekcesi. ONCE o kosumun ASAMA 2 ozetinden okunuyor;
        # yoksa (eski kosum) bugunku katalogtan. Boylece eski bir sayfa
        # yeniden uretilince o kosumda gecerli olan cumle cikiyor.
        "kapi_gerekce": (s2.get("kapi_gerekce")
                         or config.kapi_gerekcesi()),
        "kapi_kaynak": (s2.get("kapi_kaynak")
                        or config.kapi_kaynagi() or None),
        # BBB MODEL KUNYESI (A44). Asama 2 bunu ozetine yaziyordu ama
        # asama 7 HIC OKUMUYORDU: sitede yalnizca "BBB olasilik" sayisi
        # goruluyor, o sayinin hangi veriyle egitilmis bir modelden
        # geldigi, ne kadar isabetli oldugu ve hangi esikle kullanildigi
        # gorunmuyordu. Ustelik P-gp ve hERG bunlari YAZIYOR -- ve BBB bu
        # projede ELEME yapan tek ADMET olcutu, yani en agir sorumlulugu
        # tasiyan sayi en az seffaf olandi (kural 7: her esik ve filtre
        # kaynakli olmali).
        "bbb_kart": s2.get("bbb_model_card") or {},
        "bbb_uygulanabilirlik": s2.get("bbb_uygulanabilirlik") or {},
        # Filtre kunyesi ASAMA 2'nin ozetinden geliyor: sayfa, o kosumda
        # GERCEKTEN calisan filtreleri yaziyor, kodun bugunku halini
        # degil. Eski bir kosumun sayfasi yeniden uretilirse o kosumun
        # kunyesi cikar.
        "filtre_kunyesi": s2.get("filtre_kunyesi") or {},
        # P-gp (A22) ve hERG (A23) etiketleri. `admet_etiket_acik`
        # ZORUNLU ve ayri okunuyor: sayilarin bos olmasi "uyari cikmadi"
        # da olabilir "model hic kosmadi" da, ve ikisi bambaska seyler.
        "admet_etiket_acik": bool(s2.get("admet_etiket_acik")),
        "admet_etiket_kartlari": s2.get("admet_etiket_kartlari") or {},
        "admet_etiket_sayilari": s2.get("admet_etiket_sayilari") or {},
        "filtre_eklenmeyenler": s2.get("filtre_eklenmeyenler") or {},
        "kontrol_adi": (s6.get("control_name") or s4.get("control_name")
                        or config.kontrol_adi()),
        # Referans esigi: kontrolun NE OLDUGU ve adaylarin ona gore yeri.
        "referans": s6.get("referans") or {},
        "yan_hedef": s6.get("yan_hedef") or {},
        "kalinti_kaynagi": config.kilit_rezidu_kaynagi(),
        "ligand_kaynagi": "CMNPD (denizel doğal ürünler)",
        "egitim_verisi": chembl.get("n_molecules"),
        "kutuphane_molekulu": cmnpd.get("n_molecules"),
        "taranan_molekul": s3.get("n_candidates_scored"),
        "docking_secilen": s3.get("n_selected_for_docking"),
        # A18 fark 2 ve 3: kip ve guvenlik agi esigi SAYFADA yaziyor.
        # Ikisi de zaten asama 2/3'un ozet JSON'unda vardi; eksik olan,
        # kullanicinin bunlari gorebilmesiydi.
        "secim_kipi": s3.get("secim_kipi"),
        "yerlestirilebilir_havuz": s3.get("yerlestirilebilir_havuz"),
        "hepsini_yerlestir_siniri": s3.get("hepsini_yerlestir_siniri"),
        "tamamlama_esigi": s2.get("tamamlama_esigi"),
        "docking_yapilan": s4.get("n_docked_ok"),
        "redock_rmsd": redock.get("rmsd_top_pose"),
        "redock_gecti": redock.get("passed"),
        "redock_atlandi": bool(redock.get("skipped")),
        "redock_esik": redock.get("cutoff", config.REDOCK_RMSD_CUTOFF),
        # A7 (25 Aralik 2026): ZAMAN ASIMI kunyede yaziyor. Sinirini asan
        # ligand yerlestirilmeden atiliyor ve asama 5-6'ya hic girmiyor;
        # defterde sebebiyle duruyor ama kunyeye bakan kisi "Yerlestirilen
        # 20" satirini gorup hepsinin yerlestirildigini saniyordu. Sayi
        # SIFIR olsa da yaziliyor: "asan yok" demek, hic soylememekten
        # farklidir (kusur 35 ailesi).
        "vina_zaman_siniri_s": _maliyet.get("vina_timeout_s"),
        "zaman_asimi_n": _maliyet.get("n_timeout"),
        "zaman_asimi_idler": _maliyet.get("timeout_ids") or [],
        "vina_surum": s4.get("vina_version") or config.VINA_VERSION,
        # --- A83 (26 Aralik 2026): DIS ARACLARIN SURUMU -------------------
        # Bulunan bosluk: `common.package_versions()` python paketlerinin
        # surumunu yaziyordu, ama vina/gnina/obabel icin yalnizca DOSYA
        # YOLUNU; kunyede de yalnizca Vina'nin surumu vardi. Yol yeniden
        # uretilebilirlik icin yetmez. Surumu, araci GERCEKTEN KULLANAN
        # asama kendi ozetine yaziyor (obabel -> asama 4, gnina -> asama
        # 5); burada yalnizca OKUNUYOR. Eski bir kosumda alan yoksa None
        # kalir ve sayfa "kayitli degil" der -- bugunku makinenin surumunu
        # yazmak, o kosumu YANLIS anlatmak olurdu (ayni tuzaga "platform"
        # alaninda dusulmustu).
        "obabel_surum": s4.get("obabel_surum"),
        "gnina_surum": s5.get("gnina_surum"),
        "vina_exhaustiveness": s4.get("exhaustiveness",
                                      config.VINA_EXHAUSTIVENESS),
        "gnina_kullanildi": gnina_kullanildi,
        "gnina_atlanma_sebebi": s5.get("gnina_skipped_reason"),
        "gnina_skorlanan": s5.get("n_rescored"),
        "etkilesim_motoru": s5.get("interaction_engine"),
        "etkilesim_profili": s5.get("n_profiles"),
        "konsensus_bilesenleri": bilesenler or None,
        "konsensus_bilesen_metni": bilesen_metni,
        # Göreli (Z) skor her koşuda hesaplanamaz. Sitede bunun SEBEBİ
        # yazmalı: boş bir kolon "hesap tutmamış" gibi okunur, oysa az
        # molekülde doğru cevap "hesaplanamaz"dır.
        "konsensus_durumu": s6.get("consensus_durumu") or "hesaplandi",
        "konsensus_aciklamasi": s6.get("consensus_aciklama"),
        "siralama_olcutu": s6.get("siralama_olcutu"),
        "model_motoru": (s3.get("test_metrics") or {}).get("model_backend"),
        # Yedek modele NEDEN dusuldugu, kosumun kendi kaydindan (A5,
        # 25 Aralik 2026). Eski metin sebebi UYDURUYORDU: "Chemprop
        # kurulamadi" diyordu, oysa kurulu olup cagrilamamis da olabilir
        # -- bes yayin kosumunda tam bu oldu (konsol betigi PATH'te
        # olmadigi icin calismayan bir komut deneniyordu).
        "yedek_model_sebebi": s3.get("yedek_model_sebebi"),
        "metal_uyarisi": H.metal_uyarisi(H.korunan_metaller(config.HEDEF)),
        "damgasiz_ozetler": damgasiz,
        "damgasiz_ozetler_metni": (
            ("aşama " + ", ".join(damgasiz)
             + " — bu dosyalar boru hattının damgasını (_stage/_timestamp) "
               "taşımıyor; elle yazılmış ya da başka bir koşumdan kalmış "
               "olabilir, oradan gelen sayılar bu koşumu anlatmayabilir")
            if damgasiz else None),
        "anahtar_kalintilar": config.kilit_rezidular(),
        # --- A83 (26 Aralik 2026): TOHUMLAR --------------------------------
        # Rastgelelik tohumu zaten her asama ozetine yaziliyordu
        # (`common.write_summary` -> `_seed`), Vina'nin tohumu da asama
        # 4'un ozetinde duruyordu; kunyede IKISI DE YOKTU. Tohumsuz bir
        # kunye "ayni sonucu nasil tekrar alirim" sorusunu cevaplayamaz.
        # Deger KOSUMUN kendi ozetinden okunuyor; yoksa None -- bugunku
        # config'in tohumunu yazmak, tohumu degistirilmis bir kosumu
        # yanlis anlatirdi.
        "tohumlar": {
            "random_seed": (s6.get("_seed") if s6.get("_seed") is not None
                            else s4.get("_seed")),
            "vina_seed": s4.get("seed"),
        },
        # --- A83: GIRDI KUTUPHANESININ KUNYESI -----------------------------
        # Bu alanlar asama 1'in ozetinde ZATEN vardi (dosya adi, boyut,
        # sha256'nin ilk 16 hanesi); eksik olan, kunyenin onlari
        # OKUMAMASIYDI. "CMNPD" demek yetmez: hangi dosya, hangi surum?
        # Ozet bu alanlari tasimiyorsa (eski kosum) None kalir.
        "girdi_kunyesi": {
            "dosya": cmnpd.get("input_file"),
            "bayt": cmnpd.get("input_bytes"),
            "sha256_16": cmnpd.get("input_sha256_16"),
            "molekul": cmnpd.get("n_molecules"),
        },
        # --- A83: KODUN GIT SURUMU -----------------------------------------
        # "Bu sonuc hangi kodla uretildi" sorusunun tek kesin cevabi.
        # KOSUMUN ozetinden okunuyor (`_depo`), sayfayi ureten makinenin
        # bugunku deposundan DEGIL. Eski kosumlarda alan yok -> None.
        "depo_surumu": (s6.get("_depo") or s4.get("_depo")
                        or s1.get("_depo") or {}),
        # --- A83: ATIF METNI ------------------------------------------------
        # KASITLI OLARAK YOK. Atif metni makale cikinca anlamli olur ve
        # Y8 kararina bagli; simdi yazmak, olmayan bir yayina atif
        # uydurmak olurdu.
        "atif_metni": None,
    }


# Yan hedef durumunun makine degeri -> sayfada okunacak Turkce karsiligi.
# Kod icinde makine degeri kalmali (suzgec ve testler ona bakiyor), ama
# sayfada "olculmedi" yazmak kullaniciya hicbir sey anlatmaz.
YAN_DURUM_METNI = {
    "olculmedi": "ölçülmedi",
    "kismen_olculdu": "kısmen ölçüldü",
    "olculdu_temiz": "ölçüldü — temiz",
    "olculdu_uyari": "ölçüldü — UYARI",
}


def veriyi_oku(tablo: Path) -> Dict[str, Any]:
    # A75: yayindaki ve indirilmis eski kosumlar "chemprop_pred" yaziyor.
    df = C.eski_sutun_adlarini_cevir(pd.read_csv(tablo))
    kolonlar = [(k, b, d) for k, b, d in KOLONLAR if k in df.columns]
    kayitlar: List[Dict[str, Any]] = []
    for _, satir in df.iterrows():
        kayit = {k: _temiz(satir[k]) for k, _, _ in kolonlar}
        if "yan_hedef_durum" in kayit:
            kayit["yan_hedef_durum"] = YAN_DURUM_METNI.get(
                str(kayit["yan_hedef_durum"]), kayit["yan_hedef_durum"])
        kayitlar.append(kayit)
    return {
        "kolonlar": [{"anahtar": k, "baslik": b, "ondalik": d}
                     for k, b, d in kolonlar],
        "satirlar": kayitlar,
        "n": len(kayitlar),
    }


def onceki_siralama_blogu() -> str:
    """ANA KOŞUMUN (CNN'siz) sıralaması — "Gelişmiş" altında, KAPALI (A70).

    Arat'ın kararı: ek koşumdan sonra iki sıralama da görünür, ama eski
    olan gelişmiş bir özelliktir ve kapalı durur. Normal kullanıcı yalnızca
    güncel (CNN'li) sıralamayı görür.

    Dosya YOKSA bu blok hiç çıkmaz: bu normal bir koşumdur, saklanmış bir
    önceki sıralama da yoktur. "Yok" diye bir bölüm göstermek, olmayan bir
    şeyi arattırırdı.
    """
    import ek_kosum as EK  # noqa: PLC0415
    yol = config.RESULTS_DIR / EK.ONCEKI_SIRALAMA_ADI
    if not yol.is_file():
        return ""
    try:
        df = pd.read_csv(yol)
    except (OSError, ValueError) as exc:
        return ('<p class="sinir">Önceki (CNN\'siz) sıralama dosyası '
                f'okunamadı: {_kacir(type(exc).__name__)}. Dosya duruyor: '
                f'<code>{_kacir(EK.ONCEKI_SIRALAMA_ADI)}</code>.</p>')
    kolonlar = [c for c in ("consensus_rank", "ligand_id", "source_name",
                            "consensus_z", "vina_affinity", "components_used")
                if c in df.columns]
    if not kolonlar or df.empty:
        return ""
    bas = "".join(f"<th>{_kacir(c)}</th>" for c in kolonlar)
    satirlar = []
    for _, r in df.head(10).iterrows():
        huc = "".join(f"<td>{_kacir(str(r[c]))}</td>" for c in kolonlar)
        satirlar.append(f"<tr>{huc}</tr>")
    return (
        '<details class="gelismis-siralama">'
        '<summary>Gelişmiş: ana koşumun (CNN\'siz) sıralaması</summary>'
        f'<p class="sinir">{_kacir(EK.ONCEKI_SIRALAMA_NOTU)}</p>'
        f'<div class="tablo-kaydir"><table><thead><tr>{bas}</tr></thead>'
        f'<tbody>{"".join(satirlar)}</tbody></table></div>'
        f'<p>Tamamı: <code>{_kacir(EK.ONCEKI_SIRALAMA_ADI)}</code> '
        f'({len(df)} satır).</p>'
        '</details>')


def _esik_basarisi_metni(kartlar: Dict[str, Any],
                         adlar: Dict[str, str]) -> Any:
    """A67: "0,30 sinirini biz uydurmadik" iddiasinin OLCULMUS dayanagi.

    SORUN NEYDI (25 Aralik 2026, yayin denetimi Y7). Sayfa "0,30'un alti
    egitim kimyasinin disinda sayilir ve bu sinir uydurulmadi, olculdu"
    diyordu, ama dayanak olarak YALNIZCA egitim setinin kendi ici yakinligini
    gosteriyordu. O sayi esigin NEREDE durdugunu anlatir, esigin HATAYA
    karsilik geldigini anlatmaz. Okuyan kisi uyarinin bir olcume mi yoksa bir
    tahmine mi dayandigini goremiyordu.

    SAYILAR BU KOSUMUN KENDI MODEL KARTLARINDAN. Sabit yazilmiyorlar: egitim
    verisi degisirse bu sayilar da degisir. Kartta yoksa cumle KURULMUYOR --
    cagiran yer "bu kosumun kaydinda yazmiyor" diyor (kural 7).
    """
    parcalar, dusen, toplam = [], 0, 0
    for ad in sorted(kartlar):
        _ub = (kartlar.get(ad) or {}).get("uygulanabilirlik_basarisi") or {}
        _alt = (_ub.get("esik_alti") or {}).get("roc_auc")
        _ust = (_ub.get("esik_ustu") or {}).get("roc_auc")
        if _alt is None or _ust is None:
            continue
        toplam += 1
        if _alt < _ust:
            dusen += 1
        _kisa = str(adlar.get(ad, ad)).split(" (")[0]
        parcalar.append(f"{_kisa}: {_alt:.3f} / {_ust:.3f}")
    if not parcalar:
        return ""
    return (f"{dusen} / {toplam}", "; ".join(parcalar))


def yontem_metni(k: Dict[str, Any]) -> List[str]:
    """Koşumun gerçeğine göre yazılan yöntem/sınır listesi."""
    # A70 — ÖLÇÜLEN YALAN DÜZELTİLDİ. Burada "D-MPNN (Chemprop) ön
    # taraması" SABİTİ duruyordu; beş yayın koşumunun beşinde de yanlıştı
    # (hepsi rf_morgan_fallback ile koştu) ve aynı sayfa birkaç satır
    # aşağıda "Bu bir D-MPNN DEĞİL" diyordu. Ad artık koşumun KENDİ
    # kaydından geliyor; kayıt yoksa ad uydurulmuyor.
    satirlar = [
        f"Hedef: {k['hedef']}. Ligand kaynağı: {k['ligand_kaynagi']}.",
        f"Akış: {MM.ne_yapar(k.get('model_motoru'))} → BBB/ADMET süzgeci → "
        f"AutoDock Vina {k['vina_surum']} (exhaustiveness "
        f"{k['vina_exhaustiveness']}) ile yerleştirme → konsensüs sıralama.",
    ]
    # METAL KOORDINASYONU (Y4, 25 Aralik 2026). Reseptorde metal iyonu
    # korunan hedeflerde (karbonik anhidrazlarda Zn), iyonu KORUMAK onu
    # DOGRU PUANLAMAK demek degil: olculdu, Vina puanlayamiyor (A50).
    # Benzer araclarin "metal-guvenli hazirlama" ozelligi de bundan
    # fazlasini yapmiyor. Metin tek kaynaktan (hedefler.py) geliyor.
    if k.get("metal_uyarisi"):
        satirlar.append(str(k["metal_uyarisi"]))
    if k.get("redock_rmsd") is not None:
        gecti = k.get("redock_gecti")
        satirlar.append(
            f"Protokol doğrulaması: ko-kristal ligandın yeniden "
            f"yerleştirilmesi (redocking) RMSD = {k['redock_rmsd']} Å "
            f"(eşik {k.get('redock_esik', config.REDOCK_RMSD_CUTOFF)} Å) → "
            + ("GEÇTİ. Bu, yerleştirme kurgusunun bilinen pozu yeniden "
               "üretebildiğini gösterir."
               if gecti else
               "GEÇMEDİ. Yerleştirme kurgusu bilinen pozu eşiğin altında "
               "yeniden üretemedi; aşağıdaki skorlar doğrulanmamış bir "
               "protokolden gelmektedir."))
    elif k.get("redock_atlandi"):
        satirlar.append(
            "SINIR — Protokol doğrulaması (redocking) ATLANDI "
            "(`--skip-redock`). Yerleştirme kurgusunun deneysel pozu yeniden "
            "üretebildiği GÖSTERİLMEDİ.")
    else:
        satirlar.append(
            "!! Protokol doğrulaması (redocking) bu koşumda kayıtlı değil.")

    if k.get("model_motoru"):
        # A70 — "YEDEK MODEL" DİLİ BİTTİ. Arat'ın kararı: bu projede
        # D-MPNN kullanılmıyor, Random Forest ASIL modeldir. "Yedeğe
        # düşüldü, sebebi şu" demek yanıltıcı olurdu: düşme yok, seçim
        # var. Kayıttaki dize (rf_morgan_fallback) DEĞİŞTİRİLMEDİ — o beş
        # koşumun bilimsel kaydı — ama okunurken doğru anlatılıyor.
        _not = ""
        # A5'IN KURALI DURUYOR: kaydı "fallback" diyen bir koşum GERÇEKTEN
        # yedeğe düşmüştü ve SEBEBİ yazılmalı. A70, yeni koşumlarda düşme
        # olmadığını söylüyor; eski koşumların tarihini silmiyor. Sebep
        # kayıtta yoksa bu da AÇIKÇA yazılıyor -- sessiz kalmak, sebebin
        # bilindiğini ima ederdi.
        if "fallback" in str(k["model_motoru"]):
            _sebep = k.get("yedek_model_sebebi")
            _not += (" Bu koşum, karardan ÖNCE koştu: chemprop denendi ve "
                     "başarısız olduğu için yedeğe DÜŞTÜ. Sebep: "
                     + (str(_sebep) if _sebep
                        else "bu koşumun kaydında yazmıyor (aşama 3 "
                             "özeti sebebi tutmuyordu)") + ".")
        # Projenin bugünkü kararı EN SONA: önce bu koşumda ne olduğu,
        # sonra bundan sonra ne olacağı. Tersi olsaydı iki cümle
        # birbiriyle çelişiyormuş gibi okunurdu (ölçüldü).
        if not MM.dmpnn_mi(k.get("model_motoru")):
            _not += " " + MM.KARAR_NOTU
        satirlar.append(
            f"Aktivite tahmini motoru: {MM.sade_ad(k['model_motoru'])} "
            f"(kayıttaki ad: {k['model_motoru']})." + _not)
    ref = k.get("referans") or {}
    if ref.get("var"):
        _kc = ref.get("chembl")
        satirlar.append(
            f"Referans eşiği: {ref.get('kontrol_adi')} "
            f"({ref.get('kaynak_metni') or '-'}"
            + (f", {_kc}" if _kc else "") + ") = "
            f"{float(ref['ref_vina']):.2f} kcal/mol. Denizel adayların "
            f"{int(ref.get('n_ustunde', 0))} / {int(ref.get('n_aday', 0))} "
            "tanesi bu eşiğin ÜSTÜNDE bağlanıyor (daha negatif afinite). "
            "Tablodaki “Referanstan fark” kolonu adayın eşikten farkıdır: "
            "negatif = referanstan iyi. Eşiğin üstündeki satırlar ★ ile "
            "işaretlidir.")
        satirlar.append(
            "SINIR — “Referanstan iyi BAĞLANIYOR”, “referanstan iyi İLAÇ” "
            "demek değildir. Vina skoru seçicilik, kan-beyin bariyeri "
            "geçişi, farmakokinetik ve toksisite ölçmez; tek bir yapıya ve "
            "rijit reseptör varsayımına koşulludur.")
    else:
        satirlar.append(
            "SINIR — Referans eşiği YOK: adayların klinikte kullanılan bir "
            "molekülle kıyası bu koşuda yapılamadı"
            + (f" ({ref.get('sebep')})" if ref.get("sebep") else "")
            + ". Tablodaki skorlar yalnızca birbirleriyle kıyaslanabilir.")
    yan = k.get("yan_hedef") or {}
    if yan and not yan.get("atlandi") and (yan.get("bakilan") or []):
        _bak = ", ".join(yan.get("bakilan") or [])
        _atl = ", ".join((yan.get("atlanan") or {}).keys())
        _n_isaret = int(yan.get("n_isaretli", 0))
        _n_aday = int(yan.get("n_aday", 0))
        _n_hic = int(yan.get("n_hic_olculmeyen", 0))
        _n_kismen = int(yan.get("n_kismen_olculen", 0))
        _kapsam = yan.get("olcum_kapsami") or {}
        # KAPSAM CUMLESI HER ZAMAN YAZILIR (kusur 31). Yan hedef taramasi
        # iki BAGIMSIZ kosumu ligand kimliginden birlestiriyor; bir aday
        # yan hedefin kendi elemesinden ve ML siralamasindan gecmediyse o
        # hedefe HIC yerlestirilmemistir. Eski metin bu adaylari da
        # "tarama kostu ve temiz cikti" diye anlatiyordu.
        # A71 / A21(a): iki yol var ve AYNI GUVENDE DEGILLER. Dogrudan
        # yerlestirmede her aday olculur; eski yolda yalnizca tesadufen o
        # hedefin havuzuna girmis olanlar. Kunye hangisinin hangisi
        # oldugunu SOYLEMEK zorunda.
        _dogrudan = list(yan.get("dogrudan") or [])
        _birlesik = [y for y in (yan.get("bakilan") or [])
                     if y not in _dogrudan]
        if _dogrudan:
            satirlar.append(
                "YÖNTEM — Şu yan hedeflere adaylar DOĞRUDAN yerleştirildi "
                f"(AutoDock Vina, işlemci): {', '.join(_dogrudan)}. Her aday "
                "ölçüldü ve her hedefin KENDİ kontrol ilacı AYNI koşumda "
                "yerleştirilerek ölçü çubuğu kuruldu — başka bir koşumdan "
                "alınmış referansla kıyaslamak, reseptörler arası cep "
                "kaymasını adayın hanesine yazardı.")
        if _birlesik:
            satirlar.append(
                "SINIR — Şu yan hedeflere doğrudan yerleştirme YAPILMADI; "
                f"başka koşumların bitmiş tabloları birleştirildi: "
                f"{', '.join(_birlesik)}. Bu bir ölçüm değildir: bir adayın o "
                "tabloda bulunması, o hedefin kendi elemesinden ve kendi "
                "sıralamasından geçmiş olmasına, yani tesadüfe bağlıdır.")
        if _kapsam:
            _dokum = ", ".join(f"{h}: {n} / {_n_aday}"
                               for h, n in _kapsam.items())
            satirlar.append(
                "KAPSAM — Bu koşumda her yan hedefte ölçülen aday sayısı — "
                f"{_dokum}. "
                + (f"Adayların {_n_hic} / {_n_aday} tanesi hiçbir yan hedefte "
                   "ölçülmedi; bu adaylar için 'temiz' DENEMEZ, doğru söz "
                   "'bilinmiyor'. " if _n_hic else "")
                + (f"{_n_kismen} aday yalnızca bir kısmında ölçüldü. "
                   if _n_kismen else "")
                + "Her adayın kendi durumu tabloda 'Yan hedef taraması' "
                  "kolonunda yazıyor.")
        if _n_isaret:
            satirlar.append(
                f"Yan hedef (off-target) taraması: {_bak}. Adayların "
                f"{_n_isaret} / {_n_aday} tanesi bu hedeflerin KENDİ referans "
                "ilacından daha iyi bağlanıyor ve tabloda ⚠ ile işaretlendi. "
                "Hiçbiri silinmedi."
                + (f" Bakılamayan yan hedef: {_atl}." if _atl else ""))
        else:
            # SIFIR durumu ayri yazilmak ZORUNDA: "0 / 21 tanesi ... ⚠ ile
            # isaretlendi" cumlesi, sayfada hic gorunmeyen bir isaretten
            # soz ediyor ve okuyan "isaret kayip mi?" diye dusunuyor.
            # Asil ayrim ise BAKILDI ile BAKILMADI arasinda: ikisi de bos
            # tablo gosterir ama bilimsel degerleri bambaskadir.
            #
            # KUSUR 31 (18 Aralik 2026): burasi eskiden kosulsuz olarak
            # "Bu, bakilmadigi anlamina GELMEZ: tarama kostu ve sonucu
            # temiz cikti" diyordu. Olculdu: EGFR'de adaylarin 0/7'si yan
            # hedefte olculmustu, yani cumle TAM TERSINI soyluyordu. Artik
            # gercekten olculen aday sayisina gore uc ayri cumle var.
            _n_olculen = _n_aday - _n_hic
            if _n_olculen == 0:
                satirlar.append(
                    f"Yan hedef (off-target) taraması: {_bak}. Bu koşumda "
                    f"adayların HİÇBİRİ ({0} / {_n_aday}) bu yan hedeflerde "
                    "ölçülemedi, çünkü hiçbiri yan hedeflerin kendi aday "
                    "havuzuna girmedi. Yani uyarı işareti olmaması "
                    "'temiz çıktı' DEĞİL, 'BAKILMADI' demektir. Bu adayların "
                    "yan etki profili hakkında bu sayfa hiçbir şey söylemiyor."
                    + (f" Bakılamayan yan hedef: {_atl}." if _atl else ""))
            else:
                satirlar.append(
                    f"Yan hedef (off-target) taraması: {_bak}. Ölçülebilen "
                    f"{_n_olculen} / {_n_aday} adayın hiçbiri bu yan "
                    "hedeflerde kendi referans ilacı kadar iyi bağlanmadı, "
                    "yani uyarı işareti alan aday yok. Ölçülenler için bu, "
                    "bakılmadığı anlamına GELMEZ: tarama koştu ve sonucu "
                    "temiz çıktı."
                    + (f" Kalan {_n_hic} aday ölçülmedi; onlar için sonuç "
                       "'temiz' değil 'bilinmiyor'." if _n_hic else "")
                    + (f" Bakılamayan yan hedef: {_atl}." if _atl else ""))
        satirlar.append(
            "SINIR — Yan hedef bağlanması bir UYARIDIR, bir hüküm değil: "
            "seçicilik deneyle ölçülür. Vina skorları farklı reseptörler "
            "arasında doğrudan kıyaslanamadığı için ölçüt mutlak kcal/mol "
            "değil, her hedefin KENDİ referansına göre farktır.")
    # -------------------------------------------------------------------
    # BBB MODELININ KUNYESI (A44)
    #
    # Burasi A44'un istedigi yer. Sayfada "BBB olasilik" diye bir sayi
    # vardi ve o sayinin NEREDEN geldigi hicbir yerde yazmiyordu. Ustelik
    # BBB bu projede ELEME yapan tek ADMET olcutu: P-gp ve hERG yalnizca
    # etiket basiyor, BBB molekul duSURUYOR. Yani en agir sorumlulugu
    # tasiyan sayi, en az seffaf olandi.
    #
    # HICBIR SAYI SABIT YAZILMIYOR: hepsi bu kosumun kendi model kartindan
    # ve kendi olcumunden geliyor. Kart yoksa bu bolum HIC YAZILMAZ --
    # bos bir kunyeden daha dogrusu, kunyenin olmadigini soylemektir.
    # -------------------------------------------------------------------
    _bk = k.get("bbb_kart") or {}
    _bu = k.get("bbb_uygulanabilirlik") or {}
    if k.get("bbb_uygulandi") and _bk:
        _bc = _bk.get("celiski") or {}
        _esik_b = _bk.get("threshold", config.BBB_PROB_THRESHOLD)
        satirlar.append(
            "BBB MODELİ (bu koşumda ELEME YAPAN ölçüt) — kaynak "
            f"{_bk.get('source', '?')}; {_bk.get('n_total', '?')} molekülle "
            f"eğitildi ({_bk.get('n_train', '?')} eğitim / "
            f"{_bk.get('n_test', '?')} test), bölme "
            f"{_bk.get('split', '?')}, girdi {_bk.get('features', '?')}. "
            f"Ölçülen başarı: test ROC-AUC {_bk.get('test_roc_auc', '?')}, "
            f"dengeli doğruluk {_bk.get('test_balanced_accuracy', '?')}, "
            f"MCC {_bk.get('test_mcc', '?')}. Eleme eşiği p ≥ {_esik_b} ve "
            "bu eşik bir SÖZLEŞMEDİR, bir ölçüm değil: 0,50 yazı-tura "
            "noktasıdır, deneyle bulunmuş bir sınır değil. Eşik değişirse "
            "elenen molekül kümesi de değişir."
            + (f" UYARI: {_bk['warning']}." if _bk.get("warning") else ""))
        # TAVAN: %91'lik bir skoru dogru okuyabilmek icin sart. Celiskili
        # satirlar skoru SISIRMEZ, dusururler; bu yuzden "tavan" bir
        # mazeret degil, olcunun kendisinin siniri.
        _bo = _bk.get("celiski_once") or {}
        _bz = _bk.get("celiski_cozumu") or {}
        if _bo.get("n_celiskili_molekul") and _bz:
            # A53. Veri DEGISTIRILDI; ne yapildigi sayiyla yazilmak zorunda
            # (kural 7: hicbir filtre bir molekulu sessizce kaybettirmez).
            satirlar.append(
                "BBB VERİSİNDE DÜZELTİLEN ÇELİŞKİ — ham veride aynı girdi "
                "satırına düşüp ZIT etiket taşıyan "
                f"{_bo.get('n_celiskili_molekul', '?')} / "
                f"{_bz.get('n_once', '?')} molekül vardı "
                f"(%{_bo.get('yuzde_celiskili', '?')}; "
                f"{_bo.get('n_celiskili_grup', '?')} grup). Sebebi: "
                f"{_bo.get('sebep', '?')}. Bu bir ölçüm hatası değil, bir "
                "TEMSİL eksikliğidir: modelin girdisi, veri kaynağının "
                "anlamlı saydığı bir bilgiyi görmüyor. Yapılan: "
                f"çoğunluğu olan {_bz.get('n_grup_cogunluk', '?')} grupta "
                f"azınlıktaki {_bz.get('n_yeniden_etiketlenen', '?')} molekül "
                "çoğunluk etiketine çekildi; çoğunluğu OLMAYAN "
                f"{_bz.get('n_grup_berabere', '?')} grup "
                f"({_bz.get('n_dusen_molekul', '?')} molekül) eğitimden "
                "ÇIKARILDI, çünkü doğru etiketleri bilinmiyor — bir etiket "
                "seçmek etiket uydurmak olurdu. Eğitim verisi böylece "
                f"{_bz.get('n_once', '?')} molekülden "
                f"{_bz.get('n_sonra', '?')} moleküle indi.")
        if _bc.get("tavan_dogruluk") is not None:
            _tavan = round(100.0 * float(_bc["tavan_dogruluk"]), 2)
            if _bz and float(_bc["tavan_dogruluk"]) >= 0.9999:
                # EN ONEMLI CUMLE: tavanin yukselmesi MODELIN iyilesmesi
                # degil. Bu soylenmezse sayfa, veriyi duzelterek kazanilmis
                # bir seyi modelin basarisi gibi gosterir.
                satirlar.append(
                    "TAVAN — Yukarıdaki düzeltmeden sonra test setinde "
                    "çelişkili satır KALMADI, yani ulaşılabilir en yüksek "
                    f"doğruluk %{_tavan}. DİKKAT: bu yükseliş modelin "
                    "iyileşmesi DEĞİLDİR; etiketler uyumlulaştırıldığı ve "
                    "kararsız satırlar çıkarıldığı için oldu. Düzeltmeden "
                    "önce bu test setinde tavan daha düşüktü ve modelin "
                    "kaçınılmaz olarak yanıldığı satırlar vardı. Aşağıdaki "
                    "başarı sayıları düzeltilmiş veri üzerinde ölçülmüştür; "
                    "düzeltmeden önceki koşumların sayılarıyla doğrudan "
                    "kıyaslanamaz.")
            else:
                satirlar.append(
                    "TAVAN — Test setinde aynı girdiye zıt etiket taşıyan "
                    f"{_bc.get('test_celiskili', '?')} molekül kaldı; "
                    f"kaçınılmaz yanlış {_bc.get('test_kacinilmaz_yanlis', '?')} "
                    "molekül, yani model ne kadar iyi olursa olsun bu test "
                    f"setinde ulaşabileceği en yüksek doğruluk %{_tavan}. "
                    "Yukarıdaki ROC-AUC bu tavanın altında okunmalıdır.")
        # UYGULANABILIRLIK: molekul basina kolon tabloda; burada ozeti.
        if _bu.get("n_molekul"):
            _bn = _bu["n_molekul"]
            _bd = _bu.get("n_egitim_disinda") or 0
            satirlar.append(
                "BBB MODELİNİN KAPSAMI — bu kütüphane modelin eğitim "
                f"kimyasıyla aynı şey değil: {_bd} / {_bn} molekül "
                f"(%{round(100.0 * _bd / _bn) if _bn else 0}) eğitim "
                "setindeki en benzer moleküle "
                f"{_bu.get('uzak_esigi', '?')}'den uzak. Yakınlık ortancası "
                f"{_bu.get('yakinlik_ortanca', '?')}; kütüphanenin en yakın "
                f"molekülü {_bu.get('yakinlik_en_yuksek', '?')}. Yani "
                "kütüphanenin KÜÇÜK bir kısmı gerçekten bu modelin "
                "kimyasına yakın, çoğu değil; uzak moleküller için BBB "
                "olasılığı bir tahmin değil bir EKSTRAPOLASYONDUR. Her "
                "adayın kendi yakınlığı tabloda 'BBB modeline yakınlık' "
                "kolonunda yazıyor — bu ayrım molekül başına görünmeli, "
                "çünkü tek bir genel cümle hepsine aynı güveni verirdi.")
        # KONTROL: olculerek bulundu ki pozitif kontrol B3DB'nin ICINDE.
        # Bunun soylenmesi SART, cunku referans esigi kontrolden
        # hesaplaniyor: okuyan, kontrolun BBB olasiligini adaylarinkiyle
        # ayni turden bir tahmin sanmamali.
        _ky = _bu.get("kontrol_yakinlik")
        if _ky is not None and float(_ky) >= 0.99:
            satirlar.append(
                "POZİTİF KONTROLÜN BBB SAYISI BİR TAHMİN DEĞİL — bu "
                f"koşumun kontrolü ({k.get('kontrol_adi', '?')}) BBB "
                "modelinin eğitim verisinin İÇİNDE: eğitim setindeki en "
                f"benzer moleküle yakınlığı {_ky}, yani birebir aynısı "
                "orada duruyor. Onaylı bir ilaç olduğu için beklenen bir "
                "durum, ama sonucu şu: kontrolün BBB olasılığı modelin "
                "EZBERİNDEN gelebilir, adaylarınki ise ezberden gelemez. "
                "Tablodaki BBB sayıları bu yüzden kontrol ile adaylar "
                "arasında doğrudan kıyaslanmamalıdır. Docking ve konsensüs "
                "tarafındaki referans karşılaştırması bundan etkilenmez: "
                "orada ölçülen şey bağlanma, BBB değil.")
    elif k.get("bbb_uygulandi") and not _bk:
        # Kusur 31'in dersi: "olculmedi" ile "temiz" ayni sey degil.
        satirlar.append(
            "BBB MODELİ — bu koşumun özetinde BBB model künyesi YOK, yani "
            "modelin kaynağı ve ölçülen başarısı bu sayfadan "
            "doğrulanamıyor. Tablodaki BBB olasılığı bu yüzden kaynaksızdır; "
            "'model iyi' ya da 'model kötü' denemez, doğru söz "
            "'bilinmiyor'dur.")

    # -------------------------------------------------------------------
    # P-gp (A22) ve hERG (A23) ETIKETLERI
    #
    # A22 maddesinin kendi istegi: "Kaynagi ve kapsami sitede yazsin."
    # Burasi o yer. Hicbir sayi SABIT YAZILMIYOR: hepsi bu kosumun kendi
    # olcumunden (asama 2'nin ozeti) geliyor, cunku kutuphane degisirse
    # sayilar da degisir ve sabit bir sayi sessizce yalan olur.
    # -------------------------------------------------------------------
    _et_kart = k.get("admet_etiket_kartlari") or {}
    _et_say = k.get("admet_etiket_sayilari") or {}
    if not k.get("admet_etiket_acik"):
        # "Bakilmadi" ile "uyari yok" AYRI. Sessiz gecmek, sorulmayan
        # soruyu cevaplanmis gibi gostermek olurdu (kusur 31'in dersi).
        satirlar.append(
            "KAPSAM — ADMET etiketleri (P-gp, hERG ve CYP enzimleri) bu "
            "koşumda HESAPLANMADI. Tablodaki ilgili kolonlar bu yüzden boş; "
            "bu \"uyarı çıkmadı\" DEĞİL, \"bakılmadı\" demektir. Bu "
            "sorular sorulmadığı için adayların bu özellikleri hakkında bu "
            "sayfadan hiçbir sonuç çıkarılamaz.")
    elif _et_kart:
        _adlar = _admet_uzun_adlar()
        _kaynaklar = []
        for _a in sorted(_et_kart):
            _kk = _et_kart.get(_a) or {}
            if not _kk:
                continue
            _kaynaklar.append(
                f"{_adlar[_a]} — kaynak {_kk.get('source', '?')}, "
                f"UniProt {_kk.get('uniprot', '?')}; "
                f"{_kk.get('n_total', '?')} molekülle eğitildi "
                f"({_kk.get('n_aktif', '?')} aktif / "
                f"{_kk.get('n_inaktif', '?')} inaktif), "
                f"iskelet (Bemis-Murcko) bölmesinde test ROC-AUC "
                f"{_kk.get('test_roc_auc', '?')}")
        satirlar.append(
            "ADMET ETİKETLERİ — bu sayılar HİÇBİR MOLEKÜLÜ ELEMEDİ. "
            "Adaylar bu sayılara bakılmadan sıralandı; etiket bir uyarıdır, "
            "bir hüküm değil. P-gp beyin damarı hücrelerindeki dışarı atma "
            "pompasıdır: bir molekül kan-beyin bariyerini geçse bile bu "
            "pompa onu kana geri atabilir, yani BBB geçişi tek başına "
            "\"beyinde kalıyor\" demek değildir. hERG kalp ritmini düzenleyen "
            "potasyum kanalıdır ve tıkanması ciddi bir güvenlik sorunudur. "
            "CYP enzimleri ise karaciğerde ilaçları parçalar; buradaki sayı "
            "molekülün o enzimi BASKILAYIP baskılamadığının tahminidir, "
            "yani bir ilaç-ilaç etkileşimi sorusudur. Molekülün o enzimde "
            "YIKILIP yıkılmadığı ÖLÇÜLMEDİ: o ayrı bir deney türüdür ve bu "
            "koşumun verisinde yoktur. "
            + " | ".join(_kaynaklar) + ".")
        # ESIK BIR SOZLESME, OLCUM DEGIL -- ve kaynagi gosterilemeyen esik
        # esik sayilmaz (DUZELTILECEKLER.md kural 7).
        _esik = (_et_kart.get("herg") or _et_kart.get("pgp") or {}).get("esik_um")
        # 10.0 degil 10: Turkce metinde gereksiz ondalik, sayiya olmayan
        # bir hassasiyet yakistirir.
        try:
            _esik = (int(_esik) if float(_esik) == int(float(_esik))
                     else float(_esik))
        except (TypeError, ValueError):
            _esik = "?"
        satirlar.append(
            f"EŞİK — Aktif/inaktif ayrımı {_esik} µM'de yapıldı ve bu sayı "
            "bir SÖZLEŞMEDİR, bir ölçüm değil: alanda tek bir yetkili eşik "
            "yoktur. hERG için 10 µM en yaygın varsayılandır ama bazı "
            "çalışmalar 1 µM'yi savunur ve hiçbir düzenleyici kılavuz eşiği "
            "sabitlemez; P-gp için alanın özgün derlemesi (Broccatelli 2011) "
            "ikili eşik yerine bir BOŞLUK kullanır (inhibitör ≤ 15 µM, "
            "inhibitör olmayan ≥ 100 µM). Eşik değişirse etiketlerin anlamı "
            "da değişir.")
        # EN ONEMLI CUMLE: bu kutuphane modellerin kimyasi degil.
        _uyari = []
        for _a in sorted(_et_say):
            _s = _et_say.get(_a) or {}
            if not _s:
                continue
            _n = _s.get("n_molekul") or 0
            _d = _s.get("n_egitim_disinda") or 0
            _yuzde = round(100.0 * _d / _n) if _n else 0
            _uyari.append(
                f"{_adlar[_a].split(' (')[0]}: {_d} / {_n} molekül "
                f"(%{_yuzde}) modelin eğitim kimyasının dışında, "
                f"eğitim setindeki en benzer moleküle yakınlık ortancası "
                f"{_s.get('yakinlik_ortanca', '?')}; bu koşumdaki en yüksek "
                f"olasılık {_s.get('en_yuksek_olasilik', '?')}, uyarı "
                f"eşiğini geçen aday {_s.get('n_uyari', 0)}")
        if _uyari:
            satirlar.append(
                "SINIR — BU KÜTÜPHANE MODELLERİN TANIDIĞI KİMYA DEĞİL. "
                "Modellerin hepsi ChEMBL'deki ağırlıklı olarak SENTETİK ilaç "
                "kimyasıyla eğitildi; deniz doğal ürünleri bu kimyadan "
                "yapısal olarak uzaktır. Bu koşumda ölçüldü — "
                + ". ".join(_uyari) + ". "
                "Yani modeller bu adayların neredeyse hepsi için "
                "tanımadıkları bir araziye tahmin yapıyor "
                "(EKSTRAPOLASYON). Bunun pratik sonucu şudur: düşük bir "
                f"olasılık ya da \"{AM.KADEME_UYARI_YOK}\" etiketi, "
                "o molekülde risk "
                "OLMADIĞI anlamına GELMEZ — yalnızca modelin güvenle "
                "konuşamadığı anlamına gelir. Tablodaki yakınlık kolonu "
                "her aday için bu uzaklığı tek tek gösteriyor; "
                "0,30'un altı \"eğitim kimyasının dışında\" sayılıyor ve bu "
                "sınır uydurulmadı, ölçüldü (eğitim setinin kendi içinde "
                "yakınlık ortancası 0,75–0,84'tür). Gerçek karar deneyle "
                "verilir: hERG için patch-clamp, P-gp için hücresel "
                "taşıma testi.")
            # A67 (27 Aralik 2026): "olculdu" demek yetmiyordu -- ESIGIN
            # KARSILIGI da yazmali. Asagidaki sayilar bu kosumun kendi model
            # kartlarindan; kartta yoksa cumle "yazmiyor" diyor (kural 7).
            _eb = _esik_basarisi_metni(_et_kart, _adlar)
            if _eb:
                satirlar.append(
                    "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI — 0,30 sınırının gerçekten "
                    "hataya karşılık geldiği bu koşumda ölçüldü. Her uç "
                    "noktanın sınav kümesi, eğitim setine yakınlığına göre "
                    "ikiye ayrıldı ve başarı iki yanda AYRI hesaplandı. "
                    f"Sonuç (eşiğin altındaki ROC-AUC / üstündeki): {_eb[1]}. "
                    f"Ölçülebilen uç noktaların {_eb[0]} kadarında eşiğin "
                    "altında başarı DAHA DÜŞÜK çıktı. Yani uyarı bir tahmin "
                    "değil: model, tanımadığı kimyada gerçekten daha kötü "
                    "ayırt ediyor. 0,5'lik bir ROC-AUC \"yazı tura kadar\" "
                    "demektir; bir uç noktada o değere yaklaşan sayı, o "
                    "moleküller için etiketin bilgi taşımadığı anlamına "
                    "gelir.")
            else:
                satirlar.append(
                    "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI — 0,30 sınırının hataya "
                    "karşılık gelip gelmediği bu koşumun kaydında YAZMIYOR: "
                    "model kartları eşiğin iki yanındaki başarıyı ayrı "
                    "taşımıyor: bu alan bu koşumdan sonra eklendi. "
                    "Sınırın kendisi geçerli, ama bu "
                    "sayfadan doğrulanamıyor; doğru söz \"bu koşumda "
                    "bakılmadı\"dır.")
    if str(k.get("konsensus_durumu")).upper() == "HESAPLANAMAZ":
        satirlar.append(
            "SINIR — Konsensüs (göreli Z) skoru bu koşuda HESAPLANAMADI. "
            + (str(k.get("konsensus_aciklamasi") or "")) +
            " Tablodaki Konsensüs Z kolonu bu yüzden BOŞ (sıfır değil, yok). "
            + (f"Sıralama ölçütü: {k['siralama_olcutu']}. "
               if k.get("siralama_olcutu") else "")
            + "Mutlak değerlendirme (kcal/mol ve pozitif kontrolle kıyas) "
              "her molekül sayısında geçerlidir.")
    elif k.get("konsensus_bilesen_metni"):
        satirlar.append(
            "Konsensüs skoru, bileşen Z-skorlarının ağırlıklı ORTALAMASI "
            "(toplamı değil; eksik bileşeni olan satır cezalandırılmaz). "
            f"Kullanılan bileşenler: {k['konsensus_bilesen_metni']}.")

    if k["gnina_kullanildi"]:
        satirlar.append(
            f"GNINA CNN yeniden skorlaması uygulandı "
            f"({k.get('gnina_skorlanan')} poz).")
    else:
        sebep = k.get("gnina_atlanma_sebebi") or "GPU bulunmadığı için"
        # A70: "D-MPNN tahmini" SABİTİ buradaydı ve aynı kusurdandı.
        satirlar.append(
            "SINIR — CNN yeniden skorlama YAPILMADI ({}). Sıralama Vina "
            "skoru, {} ve ADMET bileşenleriyle kuruldu; derin öğrenme "
            "tabanlı poz yeniden skorlaması bu koşumda yapılmadı.".format(
                sebep, MM.siralama_bileseni(k.get("model_motoru"))))

    if k.get("etkilesim_profili"):
        kalintilar = [str(r) for r in (k.get("anahtar_kalintilar") or [])]
        satirlar.append(
            f"Etkileşim analizi: {k.get('etkilesim_motoru') or 'PLIP'} ile "
            f"{k['etkilesim_profili']} poz; anahtar cep kalıntıları "
            f"({k.get('kalinti_kaynagi') or 'kaynak belirtilmedi'}): "
            + (", ".join(kalintilar) if kalintilar else "liste yok") + ".")

    # FILTRE KUNYESI — hangi filtre ELEDI, hangisi yalnizca ETIKETLEDI,
    # esigi nereden geliyor. Kaynagi gosterilemeyen esik esik sayilmaz
    # (DUZELTILECEKLER.md kural 7). Metin src/filtreler.py'den okunuyor;
    # tek kaynak orasi, yoksa uc yerde uc farkli metin olusur.
    kunye = k.get("filtre_kunyesi") or {}
    if kunye:
        # ELEYEN kapi KOSUMDAN okunuyor, filtre listesinden DEGIL: hangi
        # kuralin eledigi hedefe bagli (CNS'te BBB, CNS disinda
        # Lipinski+Veber). Ilk yazdigimda listeden turetiyordum ve EGFR
        # sayfasi "eleyen: Veber" diyordu -- yanlisti.
        # 27 Aralik 2026: `eler` artik UC degerli (None = hedefe bagli).
        # Beyin disi kosumda eleyen kapi Lipinski + Veber'dir; o kosumda
        # bu ikisini "hicbir molekulu elemedi" listesine yazmak, iki satir
        # yukaridaki kapi adiyla CELISIYORDU (VEGFR2 sayfasinda goruldu).
        kapinin_parcasi = (set() if k.get("bbb_uygulandi")
                           else {"lipinski", "veber"})
        etiket = [b.get("ad", a) for a, b in kunye.items()
                  if b.get("eler") is not True and a not in kapinin_parcasi]
        satirlar.append(
            "Filtreler — ELEYEN ve ETİKETLEYEN ayrımı: bu koşumda molekül "
            "elemesi YALNIZCA şu kapıdan geçti: "
            + (k.get("kapi_adi") or "—")
            + ". Şu filtreler hesaplandı ama HİÇBİR molekülü elemedi, "
              "yalnızca etiketlendi: " + ", ".join(etiket) + ". Sebep "
              "ölçümdür: denizel doğal ürün kütüphanesinin tamamında "
              "(4268 molekül) Brenk uyarısı molekullerin %89,4'ünü, NIH "
              "%44'ünü işaretliyor; bunlar eleme olarak kullanılsaydı "
              "kütüphanenin neredeyse tamamı kaybolurdu. Her adayın hangi "
              "etiketi taşıdığı tabloda 'Filtre etiketleri' kolonunda "
              "yazıyor.")
        satirlar.append(
            "Filtre eşiklerinin kaynakları: "
            + "; ".join(f"{b.get('ad', a)} — {b.get('kaynak')}"
                        for a, b in kunye.items() if b.get("kaynak")) + ".")
    eklenmeyen = k.get("filtre_eklenmeyenler") or {}
    if eklenmeyen:
        satirlar.append(
            "SINIR — Bilerek EKLENMEYEN filtreler ve sebepleri: "
            + " ".join(f"{a}: {s}" for a, s in eklenmeyen.items())
            + " Bu liste, 'bakmadık' ile 'bakmamaya karar verdik, sebebi "
              "şu' ayrımını görünür kılmak için yazılıyor.")

    # Hedefe bağlı sınır: BBB elemesi yalnızca CNS hedeflerinde uygulanır.
    if k.get("bbb_uygulandi") is False:
        # A3: eski hali yalnizca "bu hedef CNS hedefi olmadigi icin" diyordu.
        # Amac beyin tumoru olunca bu cumle, unutulmus bir ayar gibi
        # okunuyordu. Artik GEREKCE de burada ve sayilarin oteki hedeflerle
        # kiyaslanamayacagi ayrica yaziyor.
        satirlar.append(
            "Ön eleme kapısı ilaç-benzerliği (Lipinski + Veber) olarak "
            "uygulandı; bu hedef CNS hedefi olarak İŞARETLENMEDİĞİ için "
            "KAN-BEYİN BARİYERİ elemesi YAPILMADI. Hedef dokuya maruziyet "
            "bu taramada değerlendirilmemiştir. BU KAPI NEDEN SEÇİLDİ: "
            + (k.get("kapi_gerekce") or "gerekçesi yazılmadı.")
            + (f" Kaynak: {k['kapi_kaynak']}" if k.get("kapi_kaynak") else "")
            + " Bu sayfadaki sayılar, bariyer kapısından geçmiş hedeflerin "
              "sayılarıyla AYNI elemeden geçmiş sayılar değildir; yan yana "
              "koyup doğrudan kıyaslamayın.")
    elif k.get("bbb_uygulandi") is True and k.get("kapi_gerekce"):
        # CNS hedefinde de gerekce yaziyor: "neden bariyer kapisi acik"
        # sorusu da cevapsiz kalmasin.
        satirlar.append(
            "Ön eleme kapısı kan-beyin bariyeri kuralıyla uygulandı. BU "
            "KAPI NEDEN SEÇİLDİ: " + k["kapi_gerekce"]
            + (f" Kaynak: {k['kapi_kaynak']}" if k.get("kapi_kaynak") else ""))
    if k.get("chembl_dogrulandi") is False:
        satirlar.append(
            "SINIR — Hedefin ChEMBL kimliği çevrimiçi DOĞRULANAMADI (ağ "
            "erişimi yoktu). Eğitim verisinin bu proteine ait olduğu "
            "varsayılmıştır, kaynağa sorulmamıştır.")
    if k.get("kristal_ligand_secimi"):
        satirlar.append(
            f"Bağlanma cebi, {k.get('kristal_ligand')} ko-kristal ligandının "
            f"konumundan tanımlandı (ligand seçimi: "
            f"{k['kristal_ligand_secimi']}"
            + (f"; reseptör zinciri {k.get('reseptor_zinciri')}"
               if k.get("reseptor_zinciri") else "") + ").")
    if k.get("hedef_notu"):
        satirlar.append(f"Hedefe özgü sınır: {k['hedef_notu']}")

    satirlar.append(
        "SINIR — Bunlar HESAPLAMALI tahminlerdir. Hiçbir bileşik deneysel "
        "olarak test edilmemiştir. Yerleştirme skorları bağlanma serbest "
        "enerjisi değildir ve deneysel aktiviteyle ilişkisi zayıftır. "
        "Önerilen sonraki adım: MD (100-200 ns) + MM/PBSA ve hedefe uygun "
        "biyokimyasal/hücresel deneyler.")
    satirlar.append(
        "Bu sayfa bir ARAŞTIRMA PROTOTİPİDİR. Tıbbi tavsiye değildir; "
        "klinik ya da tedavi kararlarında kullanılamaz.")
    if k.get("colab_baglanti"):
        satirlar.append(
            "Tekrarlanabilirlik: yukarıdaki şeritteki bağlantı, aynı kodu ve "
            "aynı protokolü kendi molekülünle Google Colab'da koşturur "
            "(kendi ücretsiz kotanla). Bu sayfadaki sayıları üreten akışın "
            "aynısıdır; tek fark ligand kütüphanesinin senin verdiğin "
            "moleküller olmasıdır.")
    return satirlar


SAYFA = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__BASLIK__</title>
<link rel="icon" href="simge.svg" type="image/svg+xml">
<!-- A62: renkler ve sekmeler SITENIN ORTAK dosyalarindan geliyor
     (docs/temalar.css, docs/tema.js, docs/sekme.js). Asama 7 bu uc
     dosyayi cikti klasorune KOPYALIYOR: boylece sayfa cift tiklanarak
     acildiginda da calisiyor ("sunucu gerekmez" sozu).
     Betikler KLASIK (modul degil): `file://` ile acilan bir sayfada
     modul ithali engellenir, klasik betik calisir. -->
<link rel="stylesheet" href="temalar.css">
<script src="tema.js"></script>
<script src="simge.js"></script>
<script src="sekme.js" defer></script>
<script src="sahneler.js" defer></script>
<!-- A72: ikinci dil. `dil-en.js` sitenin ortak sozlugu (3B goruntuleyici
     de oradan okuyor), `dil-en-sayfa.js` bu URETILEN sayfanin Ingilizcesi
     (src/sayfa_ingilizce.py'den uretilir), `dil.js` dil secicisi.
     27 Aralik 2026: SOZLUKLER ERTELENMIS (`defer`), `dil.js` DEGIL --
     gerekcesi `src/kapak.py` icindeki ayni yorumda. -->
<script src="dil-en.js" defer></script>
<script src="dil-en-sayfa.js" defer></script>
<script src="dil.js"></script>
<style>
  /* RENK YOK: butun renkler `temalar.css`ten geliyor (A62). Burada
     bir renk yazarsak o renk temalarla birlikte DEGISMEZ ve koyu kipte
     okunmaz hale gelir -- 25 Aralik 2026'da tam bu oldu: sayfanin
     zemini temadan, yazisi buradan geliyordu ve kunyenin yarisi koyu
     zeminde koyu yaziyla GORUNMEZ oldu. */
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--zemin); color: var(--yazi);
         font: 0.9375rem/1.6 -apple-system, "Segoe UI", Roboto, sans-serif; }
  .sarmal { max-width: 1180px; margin: 0 auto; padding: 32px 20px 80px; }
  h1 { font-size: 1.625rem; margin: 0 0 6px; color: var(--mur); }
  .alt { color: var(--soluk); margin: 0 0 28px; }
  h2 { font-size: 1.125rem; margin: 34px 0 12px; color: var(--mur); }
  .kunye { display: grid; gap: 10px 26px; background: var(--kart-2);
           border: 1px solid var(--kenar); border-radius: 8px; padding: 16px 18px;
           grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); }
  .kunye div { font-size: 0.84375rem; }
  .kunye b { color: var(--soluk); font-weight: 600; display: block;
             font-size: 0.71875rem; text-transform: uppercase; letter-spacing: .04em; }
  /* --- "Her ligandin akibeti" bolumu ---------------------------------- */
  p.defter-ozet { margin: 10px 0; line-height: 1.55; }
  p.capa { margin: 12px 0; padding: 10px 13px; border-radius: 6px;
           background: var(--dikkat-zemin); color: var(--dikkat-yazi);
           line-height: 1.55; }
  p.uyari { margin: 12px 0; padding: 10px 13px; border-radius: 6px;
            background: var(--dikkat-zemin); color: var(--dikkat-yazi);
            line-height: 1.55; }
  table.defter { width: 100%; border-collapse: collapse; font-size: 0.875rem; }
  table.defter th, table.defter td { padding: 7px 9px; text-align: left;
                                     border-bottom: 1px solid var(--kenar);
                                     vertical-align: top; }
  table.defter th { background: var(--kart-2); font-weight: 600; }
  button { font: inherit; background: var(--tus-zemin); color: var(--tus-yazi);
           border: 1px solid var(--tus-kenar); border-radius: 6px;
           padding: 6px 12px; cursor: pointer; }
  button:hover { background: var(--kart-2); }
  button:focus-visible { outline: 3px solid var(--odak); outline-offset: 2px; }
  select { font: inherit; background: var(--tus-zemin); color: var(--tus-yazi);
           border: 1px solid var(--tus-kenar); border-radius: 6px;
           padding: 5px 8px; }
  a { color: var(--bag); }
  details > summary { cursor: pointer; margin: 14px 0 8px;
                      font-weight: 600; }
  ul.yontem { padding-left: 20px; }
  ul.yontem li { margin-bottom: 9px; }
  ul.yontem li.sinir { color: var(--dikkat-yazi);
                       background: var(--dikkat-zemin);
                       padding: 8px 12px; border-radius: 6px;
                       border-left: 3px solid var(--dikkat-kenar); list-style: none;
                       margin-left: -20px; }
  .araclar { display: flex; gap: 10px; flex-wrap: wrap; align-items: center;
             margin: 14px 0; }
  label.suz { display: inline-flex; align-items: center; gap: 6px;
                font-size: 0.8125rem; color: var(--yazi); cursor: pointer;
                max-width: 100%; }
  label.suz input { cursor: pointer; }
  tr.refustu td:first-child::after { content: " \\2605"; color: var(--iyi-kenar);
                                     font-size: 0.6875rem; }
  tr.yanuyari { background: var(--dikkat-zemin); }
  tr.yanuyari td:first-child::before { content: "\\26A0 "; color: var(--dikkat-kenar); }
  input[type=search] { flex: 1 1 260px; padding: 9px 12px; font-size: 0.875rem;
    border: 1px solid var(--kenar-koyu); border-radius: 6px;
    background: var(--kart); color: var(--yazi); }
  .sayi { color: var(--soluk); font-size: 0.8125rem; }
  .kaydir { overflow-x: auto; border: 1px solid var(--kenar);
            border-radius: 8px; background: var(--kart); }
  table { border-collapse: collapse; width: 100%; font-size: 0.84375rem; }
  th, td { padding: 8px 11px; text-align: right; white-space: nowrap;
           border-bottom: 1px solid var(--kenar); }
  th:nth-child(-n+3), td:nth-child(-n+3) { text-align: left; }
  th { position: sticky; top: 0; background: var(--kart-2); cursor: pointer;
       user-select: none; font-size: 0.75rem; text-transform: uppercase;
       letter-spacing: .03em; color: var(--soluk); }
  th:hover { background: var(--bilgi-zemin); }
  tbody tr:hover { background: var(--bilgi-zemin); }
  tr.ilk10 td:first-child { font-weight: 700; color: var(--mur); }
  td.smiles { font-family: ui-monospace, Consolas, monospace; font-size: 0.75rem;
              max-width: 320px; overflow: hidden; text-overflow: ellipsis; }
  footer { margin-top: 44px; padding-top: 18px; border-top: 1px solid var(--kenar);
           color: var(--soluk); font-size: 0.8125rem; }
  footer a { color: var(--mur); }
  .figurler { display: grid; gap: 16px;
              grid-template-columns: repeat(auto-fit, minmax(min(330px, 100%), 1fr)); }
  .figurler figure { margin: 0; border: 1px solid var(--kenar);
                     border-radius: 8px; padding: 10px;
                     background: var(--kart); }
  .figurler img { width: 100%; height: auto; display: block; }
  .figurler figcaption { font-size: 0.75rem; color: var(--soluk);
                         margin-top: 8px; text-align: center; }
  /* ILK ADAYLARIN KARTLARI (A61/2 cizim + A61/4 kart gorunumu).
     Cizimin ZEMINI BEYAZ: SVG'deki baglar siyah ciziliyor ve koyu kipte
     koyu zeminde molekul gorunmezdi. */
  /* A61/3b: 3B poz goruntuleyici. Kimlikler `docs/hesapla.html` ile AYNI:
     ekran mantigi iki sayfada da `docs/poz-bolum.js`'den geliyor. */
  .poz-durustluk { border-left: 4px solid var(--uyari-kenar); padding-left: 12px;
                   margin: 14px 0; }
  .poz-kontrol { display: flex; flex-wrap: wrap; gap: 10px;
                 align-items: center; margin: 8px 0; }
  .poz-anahtarlar label { display: inline-flex; align-items: center;
                          gap: 5px; font-size: 0.8125rem; }
  .poz-pozlar { display: inline-flex; flex-wrap: wrap; gap: 5px; }
  .poz-pozlar button[aria-pressed="true"] { outline: 2px solid var(--odak); }
  /* OLCU SINIFTAN geliyor, kimlikten DEGIL: tek sayfada
     (docs/index.html) kimliklerin sonuna `--<hedef>` ekleniyor, yani
     kimlige bagli bir kural orada hicbir seye uymaz ve pencere 0 piksel
     yuksekliginde kalir (24 Aralik 2026, canli sitede goruldu). */
  /* Olcu `temalar.css`te (tek yer): pencere BUYUK ve tam ekrana
     acilabiliyor. Burada ikinci bir olcu yazsaydik ikisi ayrilirdi. */
  .gizli { display: none; }
  .kartlar { display: grid; gap: 14px;
             grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
  .kart-aday { margin: 0; border: 1px solid var(--kenar);
               border-radius: 8px; padding: 10px; background: var(--kart); }
  .kart-aday h3 { margin: 0 0 8px; font-size: 0.875rem; overflow-wrap: anywhere; }
  .kart-aday img { width: 100%; height: auto; display: block;
                   background: #fff; border-radius: 4px; }
  .kart-aday dl { display: grid; grid-template-columns: 1fr auto;
                  gap: 2px 10px; margin: 10px 0 0; font-size: 0.8125rem; }
  .kart-aday dt { color: var(--soluk); }
  .kart-aday dd { margin: 0; text-align: right; font-variant-numeric: tabular-nums; }
  .kart-aday p { font-size: 0.75rem; margin: 8px 0 0; overflow-wrap: anywhere; }
  .kart-aday .kart-not, .kart-aday .cizim-yok { color: var(--soluk); }
  .kart-aday .cizim-yok { padding: 24px 6px; text-align: center; }
  .kart-kontrol { font-weight: normal; color: var(--soluk); }
  /* "Kendi molekulunu dene" seridi — tek satir kalmali ki tablo ilk ekranda
     kalsin; dar ekranda alt alta duser. */
  .kolab { display: flex; gap: 14px; align-items: center; flex-wrap: wrap;
           background: var(--bilgi-zemin); border: 1px solid var(--bilgi-kenar);
           border-radius: 8px;
           padding: 10px 14px; margin: 0 0 22px; font-size: 0.84375rem; }
  .kolab-metin { flex: 1 1 320px; color: var(--bilgi-yazi); }
  .kolab-metin b { color: var(--mur); }
  .kolab-tus { flex: 0 0 auto; background: var(--secili-zemin);
               color: var(--secili-yazi);
               text-decoration: none; font-weight: 600; font-size: 0.84375rem;
               padding: 9px 16px; border-radius: 6px; white-space: nowrap; }
  .kolab-tus:hover { filter: brightness(1.12); }
  .kolab-tus:focus-visible { outline: 3px solid var(--odak);
                             outline-offset: 2px; }
  @media print { .kolab { display: none; } }
</style>
</head>
<body>
<div class="sarmal">
  __KOLAB__
  <!-- Tema secici: `tema.js` dolduruyor. Betik yoksa bos kutu kaliyor,
       yaniltici bir bos acilir liste gorunmuyor. -->
  <div class="tema-yeri" id="tema-yeri"></div>
  <h1>__BASLIK__</h1>
  <p class="alt">__ALTBASLIK__</p>
  <!-- A69: AYAR SERIDI. Kullanici varsayilan testlerden ayrildiysa bu
       serit sayfanin EN USTUNDE, sekmelerin DISINDA duruyor -- sekme
       icine konsaydi baska bir sekmedeki okuyucu onu hic gormezdi.
       Hicbir ayar degismediyse serit HIC uretilmiyor (bos bir kutu,
       "bir sey var ama bos" diye okunurdu). -->
  __AYAR_SERIDI__

  <!-- A62: SEKMELER. Sayfa eskiden tek uzun akisti (kunye, yontem,
       tablo, kartlar, 3B, defter, grafikler alt alta; 150 kB'lik bir
       sayfada kaydirarak bitmiyordu). Bolumlerin hepsi hala burada ve
       HICBIRI silinmedi -- yalnizca bese ayrildi. Betik inmezse
       bolumler GORUNUR kalir ve sayfa eski haline doner (A61/1'de
       yayinda yasanan onbellek kusurundan sonra benimsenen kalip). -->
  <div class="sekme-grubu" data-sekme-ad="__GRUP__">

  <section class="sekme-bolum" data-sekme="Özet">
  <div class="kunye">__KUNYE__</div>
  __OZET_KART__
  </section>

  <section class="sekme-bolum" data-sekme="Adaylar">
  <h2>Sıralama</h2>
  <div class="araclar">
    <input type="search" id="ara" placeholder="Ligand, ad, iskelet veya SMILES icinde ara...">
    __SUZGECLER__
    <span class="sayi" id="sayi"></span>
  </div>
  <div class="kaydir">
    <table id="tablo"><thead><tr>__BASLIKLAR__</tr></thead><tbody></tbody></table>
  </div>

  __DEFTER__
  </section>

  <section class="sekme-bolum" data-sekme="Yapılar">
  <!-- Ic sekme: ayni molekulun iki gorunumu. Arat'in karari (25 Aralik):
       "2B ve 3B ayni sekmede ama sekme icinde sekme ile ayrilsin". -->
  <div class="sekme-grubu" data-sekme-ad="__GRUP__-yapi">
    <section class="sekme-bolum" data-sekme="2B çizimler">
    __CIZIMLER__
    </section>
    <section class="sekme-bolum" data-sekme="3B poz">
    __POZLAR__
    </section>
  </div>
  </section>

  <section class="sekme-bolum" data-sekme="Grafikler">
  __FIGURLER__
  </section>

  <section class="sekme-bolum" data-sekme="Yöntem ve sınırlar">
  <h2>Yöntem ve sınırlar</h2>
  <ul class="yontem">__YONTEM__</ul>
  __ONCEKI_SIRALAMA__
  </section>

  </div>

  <footer>
    <p>Üretim: __TARIH__ · Veri: <a href="veri.json">veri.json</a> ·
       Hesaplamalı tahmin, deneysel doğrulama yoktur.</p>
    <p>Biyoaktivite verisi ChEMBL'den alınmıştır (CC BY-SA 3.0; türetilmiş
       veriyi yeniden yayınlarken atıf ve aynı lisans koşulu geçerlidir).</p>
    <p><strong>Ligand kütüphanesi CMNPD'dendir: atıf zorunlu, türetilen
       veri aynı lisansla verilmeli ve <u>ticari kullanım yasaktır</u>.</strong>
       CMNPD verisi
       <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>
       ile verilmektedir.
       Bu sayfadaki CMNPD kimlikleri ve SMILES'lar bu koşula tabidir.
       Atıf: Lyu ve ark., <em>Nucleic Acids Research</em> 49(D1):D509–D515
       (2021), <a href="https://doi.org/10.1093/nar/gkaa763">doi:10.1093/nar/gkaa763</a>.
       Bu aracın <em>kodu</em> Apache 2.0 ile serbesttir; kodun lisansı
       verinin lisansını değiştirmez.</p>
  </footer>
</div>

__POZ_BETIK__
<script type="application/json" id="veri">__VERI__</script>
<script>
const VERI = JSON.parse(document.getElementById('veri').textContent);
const govde = document.querySelector('#tablo tbody');
const sayiEl = document.getElementById('sayi');
let siraAnahtar = null, siraYon = 1;

function bicim(deger, ondalik) {
  if (deger === null || deger === undefined || deger === '') return '\\u2014';
  // A72/4: metin degerler (ADMET notu, yan hedef durumu) secili dilde.
  if (ondalik === null || typeof deger !== 'number')
    return (window.OnkoDil && OnkoDil.deger) ? OnkoDil.deger(String(deger))
                                             : String(deger);
  return deger.toFixed(ondalik);
}

function ciz(satirlar) {
  govde.innerHTML = '';
  const parca = document.createDocumentFragment();
  satirlar.forEach(s => {
    const tr = document.createElement('tr');
    const sinif = [];
    if (typeof s.consensus_rank === 'number' && s.consensus_rank <= 10)
      sinif.push('ilk10');
    // Referanstan IYI baglananlar yildizla isaretleniyor. Isaret skorun
    // kendisi degil, esige gore konumu: ref_delta < 0.
    if (typeof s.ref_delta === 'number' && s.ref_delta < 0)
      sinif.push('refustu');
    // Yan hedef uyarisi: satir SILINMEZ, yalnizca isaretlenir.
    if (s.yan_hedef_liste) sinif.push('yanuyari');
    tr.className = sinif.join(' ');
    VERI.kolonlar.forEach(k => {
      const td = document.createElement('td');
      td.textContent = bicim(s[k.anahtar], k.ondalik);
      if (k.anahtar === 'smiles') { td.className = 'smiles'; td.title = s.smiles || ''; }
      tr.appendChild(td);
    });
    parca.appendChild(tr);
  });
  govde.appendChild(parca);
  const yazi = satirlar.length + ' / ' + VERI.n + ' bileşik';
  sayiEl.textContent = (window.OnkoDil && OnkoDil.deger) ? OnkoDil.deger(yazi) : yazi;
}

function suzgecli() {
  const q = document.getElementById('ara').value.trim().toLowerCase();
  let s = !q ? VERI.satirlar.slice() : VERI.satirlar.filter(r =>
    ['ligand_id', 'source_name', 'scaffold', 'smiles'].some(a =>
      r[a] && String(r[a]).toLowerCase().includes(q)));
  const refKutu = document.getElementById('refsuz');
  if (refKutu && refKutu.checked)
    s = s.filter(r => typeof r.ref_delta === 'number' && r.ref_delta < 0);
  const offKutu = document.getElementById('offsuz');
  if (offKutu && offKutu.checked) s = s.filter(r => !r.yan_hedef_liste);
  if (siraAnahtar) {
    s.sort((a, b) => {
      const x = a[siraAnahtar], y = b[siraAnahtar];
      if (x === null || x === undefined) return 1;
      if (y === null || y === undefined) return -1;
      if (typeof x === 'number' && typeof y === 'number') return (x - y) * siraYon;
      return String(x).localeCompare(String(y), 'tr') * siraYon;
    });
  }
  return s;
}

document.getElementById('ara').addEventListener('input', () => ciz(suzgecli()));
['refsuz', 'offsuz'].forEach(id => {
  const k = document.getElementById(id);
  if (k) k.addEventListener('change', () => ciz(suzgecli()));
});
document.querySelectorAll('#tablo th').forEach(th => {
  th.addEventListener('click', () => {
    const a = th.dataset.anahtar;
    siraYon = (siraAnahtar === a) ? -siraYon : 1;
    siraAnahtar = a;
    ciz(suzgecli());
  });
});
ciz(suzgecli());
// A72/4: dil degisince tablo hucreleri yeniden yaziliyor.
document.addEventListener('onko-dil', () => ciz(suzgecli()));
</script>
</body>
</html>
"""


def suzgec_blogu(veri: Dict[str, Any]) -> str:
    """Tabloya tek tıklık süzgeçler. YALNIZCA verisi olan süzgeç çizilir.

    Çalışmayan bir onay kutusu, olmayan bir süzgeçten daha kötüdür:
    kullanıcı tıklar, hiçbir şey olmaz ve sayfanın bozuk olduğunu sanır.
    """
    anahtarlar = {k["anahtar"] for k in veri.get("kolonlar", [])}
    satirlar = veri.get("satirlar", [])
    parcalar: List[str] = []
    if "ref_delta" in anahtarlar and any(
            isinstance(r.get("ref_delta"), (int, float)) for r in satirlar):
        parcalar.append(
            '<label class="suz" title="Referans (pozitif kontrol) ilaçtan '
            'daha negatif Vina afinitesi gösteren adaylar">'
            '<input type="checkbox" id="refsuz"> '
            'Yalnızca referanstan iyi bağlananlar</label>')
    # NOT: `yan_hedef_uyari` (sayi) tabloya KOLON olarak girmiyor, yalnizca
    # `yan_hedef_liste` giriyor. Suzgec ve satir isareti bu yuzden listeye
    # bakar. Ilk yazdigimda sayiya bakiyordu: onay kutusu hic cizilmedi,
    # cizilse de hicbir sey suzmezdi.
    if "yan_hedef_liste" in anahtarlar and any(
            r.get("yan_hedef_liste") for r in satirlar):
        parcalar.append(
            '<label class="suz" title="Beyin içi yan hedeflerde (AChE, MAO-B '
            'gibi) de yüksek bağlanma gösteren adaylar">'
            '<input type="checkbox" id="offsuz"> '
            'Yan hedef uyarısı olanları gizle</label>')
    return "\n    ".join(parcalar)


def secim_aciklamasi(kip: Any, havuz: Any, secilen: Any, sinir: Any,
                     taranan: Any) -> tuple:
    """Aday secim kipini sade Turkce anlatir. Doner: (kisa, uzun).

    NEDEN VAR (DUZELTILECEKLER A18 fark 2): boru hatti IKI AYRI KIPTE
    calisiyor. Yerlestirilebilir havuz `HEPSINI_YERLESTIR_SINIRI`nin
    altindaysa kip `kontrol`dur ve HEPSI yerlestirilir; ustundeyse kip
    `tarama`dir ve yalnizca ust dilim yerlestirilir. Karar dogru, ama
    kullanici bunu hicbir yerden GOREMIYORDU: ayni araci iki kere
    kullanip farkli davranis goruyor ve sebebini bilemiyordu. Kip zaten
    asama 3'un ozet JSON'unda duruyordu; eksik olan, URUNDE yazmasiydi.

    Saf fonksiyon: dosya okumaz, ekrana basmaz.
    """
    def _s(v):
        try:
            return int(v)
        except (TypeError, ValueError):
            return None

    havuz, secilen, sinir, taranan = (_s(havuz), _s(secilen),
                                      _s(sinir), _s(taranan))
    kip = str(kip or "").strip().lower()
    if not kip:
        return "", ""
    if kip == "kontrol":
        kisa = f"KONTROL — havuzdaki {havuz} ligandın hepsi"
        uzun = (
            f"Bu koşum <b>kontrol kipinde</b> çalıştı: yerleştirilebilir "
            f"havuzda <b>{havuz}</b> ligand vardı ve "
            f"<b>hepsi yerleştirildi</b>, hiçbiri sıralamayla elenmedi. "
            f"Kip, havuz <b>{sinir}</b> ligandın altında kaldığı için "
            f"böyle seçildi. Kendi moleküllerini kontrol eden biri için "
            f"doğru davranış budur: az sayıda molekülde \"üst dilime "
            f"girmedi\" diye bir şey olmamalı.")
    elif kip == "tarama":
        kisa = f"TARAMA — {taranan} molekülün en iyi {secilen} tanesi"
        uzun = (
            f"Bu koşum <b>tarama kipinde</b> çalıştı: skorlanan "
            f"<b>{taranan}</b> molekülün yalnızca en iyi <b>{secilen}</b> "
            f"tanesi yerleştirildi. Kip, yerleştirilebilir havuz "
            f"(<b>{havuz}</b> ligand) <b>{sinir}</b> sınırının üstünde "
            f"olduğu için böyle seçildi; hepsini yerleştirmek günler "
            f"sürerdi. Yerleştirilmeyen moleküller <b>atılmadı</b> ve "
            f"skorları tabloda duruyor — yalnızca üç boyutlu yerleştirme "
            f"yapılmadı.")
    elif kip == "elle":
        kisa = f"ELLE — istenen {secilen} aday"
        uzun = (f"Yerleştirilecek aday sayısı <b>elle verildi</b> "
                f"(<b>{secilen}</b>). Kip otomatik seçilmedi.")
    elif kip == "smoke":
        kisa = f"DUMAN TESTİ — {secilen} aday"
        uzun = ("Bu bir <b>duman testi</b> koşumudur: boru hattının baştan "
                "sona çalıştığını görmek için çok az molekülle koşuldu. "
                "Sonuçları bilimsel olarak okumayın.")
    else:
        kisa = f"{kip.upper()} — {secilen} aday"
        uzun = (f"Aday seçimi <b>{_kacir(kip)}</b> kipinde yapıldı; "
                f"<b>{secilen}</b> ligand yerleştirildi.")
    return kisa, uzun


def defteri_gerekirse_uret() -> Tuple[bool, str]:
    """Ligand defteri yoksa BURADA uretir. (uretildi_mi, aciklama) doner.

    NEDEN BURADA (A31, 23 Aralik 2026): defter
    `results/tum_ligandlar_durum.csv` yalnizca `python src/ligand_defteri.py`
    elle kosturulunca olusuyordu. `run_all.py` onu uretmiyor, arayuzdeki
    "Calistir" tusu da uretmiyordu. Sonuc olculdu: SIRADAN her kosumda
    "Her ligandin akibeti" bolumu bos cikiyor ve sayfa "defter bu kosumda
    uretilmemis" diyordu. Yani projenin TEMEL SOZU -- "hicbir ligand
    sessizce dusmez" -- yayinlanan sayfalarin cogunda yerine getirilmiyordu.
    Dogru kaldirac AŞAMA 7: defter bir hesap degil, onceki asamalarin
    biraktigi eserler arasindaki KUME FARKI, yani her zaman yeniden
    uretilebilir ve yeniden uretmek sonucu degistirmez.

    NEDEN run_all.py'ye AYRI BIR ADIM OLARAK EKLENMEDI: boru hattinin tek
    girisi run_all.py degil. Arayuz, `BASLAT.py`, Colab defteri ve elle
    `python src/07_yayinla.py` diyen kullanici ayni yoldan gecmiyor. AŞAMA 7
    ise siteyi kim uretirse uretsin kosuyor; defteri buraya baglamak
    bes giristen BIRINI degil hepsini kapatiyor.

    VAR OLAN DEFTERE DOKUNULMAZ -- BAYAT DEGILSE. Kullanici
    `ligand_defteri.py`'yi elle kosturduysa onun dosyasi korunur.

    BAYAT DEFTER (kusur, 25 Aralik 2026'da A7 olcumu sirasinda bulundu):
    defter yerlestirme sonuclarindan ONCE yazilmissa, o sonuclari degil
    bir ONCEKI denemeyi anlatir. Yayindaki EGFR sayfasinda tam bu oldu:
    defter 04:10'da, `docking_results.csv` 04:12'de yazilmisti; sayfa ayni
    anda "21 ligand yerlestirildi" (tablo) ve "4 ligand zaman asimindan
    dustu, 16 aday yerlestirilmedi" (defter) diyordu. Ikisi ayni kosum
    DEGILDI. Defter bir hesap degil, onceki asamalarin eserleri
    arasindaki kume farki; yeniden uretmek sonucu DEGISTIRMEZ. Bu yuzden
    sonuclardan eski bir defter yeniden uretiliyor. Uretilemezse eski
    dosya silinmiyor ama durum SEBEBIYLE bildiriliyor.
    """
    yol = config.RESULTS_DIR / "tum_ligandlar_durum.csv"
    dock = config.RESULTS_DIR / "docking_results.csv"
    bayat = (yol.exists() and dock.exists()
             and yol.stat().st_mtime < dock.stat().st_mtime)
    if yol.exists() and not bayat:
        return False, "zaten vardi (dokunulmadi)"
    try:
        import ligand_defteri as LD
    except Exception as exc:  # noqa: BLE001
        return False, f"defter modulu yuklenemedi: {type(exc).__name__}: {exc}"
    try:
        defter, ozet = LD.defter_olustur()
    except Exception as exc:  # noqa: BLE001
        # AŞAMA 7 BURADA COKMEZ. Defter onceki asamalarin eserlerini okur;
        # bir eser eksikse (ornek yalnizca 6 ve 7 yeniden kosturulduysa)
        # defter uretilemez. Site yine de yayinlanmali, ama sayfa SEBEBI
        # yazmali -- sessizce eksik kalmamali.
        if bayat:
            # Eski dosya duruyor ama YERLESTIRME SONUCLARINDAN ESKI.
            # Sessizce gostermek, sayfanin iki ayri kosumu tek kosum gibi
            # anlatmasi demek olurdu.
            return False, ("BAYAT: defter yerlestirme sonuclarindan eski "
                           f"ve yeniden uretilemedi ({type(exc).__name__}: "
                           f"{exc})")
        return False, f"uretilemedi: {type(exc).__name__}: {exc}"

    n_girdi = int(ozet.get("n_standart_kutuphane", 0)) + \
        int(ozet.get("n_standartlastirilamadi", 0))
    sorun = LD.dogrula(defter, n_girdi)
    try:
        defter.to_csv(yol, index=False)
    except Exception as exc:  # noqa: BLE001
        return False, f"yazilamadi: {type(exc).__name__}: {exc}"

    # DEGISMEZ BOZUKSA DEFTER YINE DE YAZILIR, AMA SOYLENIR. Silmek, "defter
    # yok" demekle ayni kapiya cikardi ve okuyan kisi ligandlarin akibetini
    # hic goremezdi; sessizce yayinlamak ise eksik bir defteri tam gibi
    # gosterirdi. Ucuncu yol: yaz, ve bozuk oldugunu sayfada da yaz.
    nicin = ("yerlestirme sonuclarindan ESKIYDI, yeniden uretildi"
             if bayat else "uretildi")
    if sorun:
        return True, f"DEGISMEZ BOZUK ({nicin}): " + "; ".join(sorun)
    return True, f"{nicin}, {len(defter)} ligand (degismez saglam)"


def defter_blogu(kunye: Optional[Dict[str, Any]] = None,
                 uretim_notu: Optional[str] = None) -> str:
    """"Her ligandin akibeti" bolumu.

    NEDEN VAR: olculen durumda (10 Aralik 2026) 20 ligandin 13'u yolda
    dustu ve bu 13 kimligin HICBIRI uretilen sitede gecmiyordu -- sifir
    kez. Kullanici 20 ligand verip 7 sonuc goruyor, digerlerine ne
    oldugunu hicbir yerden ogrenemiyordu. Konsol gunlugu durusttu, URUN
    sessizdi. Bu blok o sessizligi kapatir: girdideki her ligand burada
    ya sonucuyla ya da dusme sebebiyle gorunur.
    """
    # A18 fark 2: hangi kipte kosuldugu URUNDE yaziyor.
    #
    # HATA (18 Aralik 2026, uctan uca kosumda bulundu -- A18 fark 7):
    # bu hesap eskiden fonksiyonun ORTASINDA, defter dosyasi okunduktan
    # SONRA yapiliyordu. Defter (`results/tum_ligandlar_durum.csv`)
    # `run_all.py` tarafindan URETILMIYOR -- ayrica `ligand_defteri.py`
    # kosmak gerekiyor. Yani SIRADAN bir kosumda fonksiyon yukaridaki
    # erken return'den donuyor ve kip aciklamasi sayfaya HIC girmiyordu.
    # Hicbir sey cokmedigi icin de fark edilmiyordu. Aciklama artik
    # defterden BAGIMSIZ: basta hesaplaniyor ve DORT return'un hepsinde
    # sayfaya giriyor.
    _kisa, _uzun = secim_aciklamasi(
        (kunye or {}).get("secim_kipi"),
        (kunye or {}).get("yerlestirilebilir_havuz"),
        (kunye or {}).get("docking_secilen"),
        (kunye or {}).get("hepsini_yerlestir_siniri"),
        (kunye or {}).get("taranan_molekul"))
    secim_blok = (f'<p class="capa"><b>Adaylar nasıl seçildi?</b> {_uzun}</p>'
                  if _uzun else "")

    # A31: defter artik AŞAMA 7'de kendiliginden uretiliyor
    # (bkz. defteri_gerekirse_uret). Bu dal yalnizca uretim BASARISIZ
    # olduğunda kalir, ve o zaman SEBEBINI yazar: "uretilmemis" demek
    # kullaniciya ne yapacagini soylemiyordu.
    yol = config.RESULTS_DIR / "tum_ligandlar_durum.csv"
    if not yol.exists():
        # Defter yoksa bunu SOYLE; sessizce atlama.
        sebep = (f" Sebep: <code>{_kacir(uretim_notu)}</code>."
                 if uretim_notu else "")
        return ("<h2>Her ligandın akıbeti</h2>" + secim_blok
                + "<p class=\"uyari\">"
                "Ligand defteri (<code>results/tum_ligandlar_durum.csv</code>) "
                "bu koşumda üretilemedi, bu yüzden hangi ligandın neden "
                f"rapora girmediği burada gösterilemiyor.{sebep} "
                "Defter önceki aşamaların bıraktığı dosyalardan türetilir; "
                "o dosyalar eksikse (örnek: yalnızca aşama 6 ve 7 yeniden "
                "koşturulduysa) üretilemez. Elle denemek için: "
                "<code>python src/ligand_defteri.py</code></p>")

    # Degismez bozuksa sayfa bunu YAZAR. Defterin tamami gosteriliyor ama
    # "girdideki her ligand burada" guvencesi bu kosumda verilemiyor; o
    # guvenceyi vermeden gostermek, vermeyip gizlemekten iyidir.
    degismez_uyari = ""
    # BAYAT DEFTER yeniden uretilemediyse: sayfa iki ayri kosumu tek kosum
    # gibi anlatmasin diye durum ACIKCA yaziliyor (25 Aralik 2026).
    if uretim_notu and uretim_notu.startswith("BAYAT"):
        degismez_uyari = (
            '<p class="uyari"><b>Bu defter, yerleştirme sonuçlarından '
            'ESKİ.</b> Yani aşağıdaki akıbetler bu sayfanın tablosundaki '
            'koşumu değil, ondan önceki bir denemeyi anlatıyor olabilir; '
            'yeniden üretmek de denendi, olmadı. Sayılar çelişiyorsa '
            'doğru olan tablodur. Düzeltmek için: '
            '<code>python src/ligand_defteri.py</code> ve sayfayı yeniden '
            f'üret. Ayrıntı: <code>{_kacir(uretim_notu)}</code></p>')
    if uretim_notu and uretim_notu.startswith("DEGISMEZ BOZUK"):
        degismez_uyari = (
            '<p class="uyari"><b>Defterin tutarlılık denetimi geçmedi.</b> '
            'Aşağıdaki liste yine de gösteriliyor, ama bu koşumda '
            '"girdideki her ligand defterde tam olarak bir satır" güvencesi '
            f'<b>verilemiyor</b>. Denetimin bulduğu: '
            f'<code>{_kacir(uretim_notu)}</code></p>')
    try:
        d = pd.read_csv(yol)
    except Exception as exc:  # noqa: BLE001
        return ("<h2>Her ligandın akıbeti</h2>" + secim_blok
                + f"<p class=\"uyari\">Defter "
                f"okunamadı: {_kacir(type(exc).__name__)}</p>")

    n = len(d)
    n_tamam = int((d["durum"] == "tamam").sum())
    kalan = d[d["durum"] != "tamam"]

    # --- Mutlak capa: pozitif kontrol ------------------------------------
    capa = ""
    try:
        dr = pd.read_csv(config.RESULTS_DIR / "docking_results.csv")
        kad = config.kontrol_adi()
        ks = dr[dr["ligand_id"].astype(str) == str(kad)]
        if not ks.empty and pd.notna(ks.iloc[0].get("vina_affinity")):
            ka = float(ks.iloc[0]["vina_affinity"])
            aday = dr[dr["ligand_id"].astype(str) != str(kad)]
            iyi = int((pd.to_numeric(aday["vina_affinity"],
                                     errors="coerce") < ka).sum())
            capa = (f'<p class="capa"><b>Mutlak kıyas.</b> Pozitif kontrol '
                    f'<b>{_kacir(kad)}</b> aynı protokolde '
                    f'<b>{ka:.2f} kcal/mol</b> aldı. Bundan daha iyi '
                    f'skorlayan ligand: <b>{iyi}</b>. Sıralamadaki göreli '
                    f'skorlar az sayıda ligandda anlamını yitirir; '
                    f'kcal/mol cinsinden bu kıyas her koşumda geçerlidir.</p>')
    except Exception:  # noqa: BLE001
        pass

    # --- Kapi kararinin DURUSTCE bildirilmesi ----------------------------
    # Kodda `config.BBB_MIN_KEEP` ("en az 300'e tamamla") kurali var. Kucuk
    # girdilerde kapi daraltiyor, sonra tamamlama her seyi geri aliyor:
    # olculen hali (200 bilesik, 10 Aralik 2026) 200 -> kural 139 ->
    # ML BBB 105 -> tamamlama 200. Bu, KULLANICI ICIN dogru davranis
    # (kendi ligandi atilmasin) ama "kapidan gecti" diye etiketlenmesi
    # YANLIS olurdu. Bu yuzden iki sayi ayri ayri yaziliyor.
    kapi_blok = ""
    if "pass_mode" in d.columns:
        gecti = int((d["pass_mode"] == "filtre").sum())
        tamamlanan = int((d["pass_mode"] == "tamamlama").sum())
        # A18 fark 3: tamamlamanin CALISIP CALISMADIGI girdi buyuklugune
        # bagli, ve bu kullaniciya hic soylenmiyordu. Esik yaziliyor ki
        # ayni araci iki kere kullanan biri davranis farkinin sebebini
        # gorebilsin.
        _esik = (kunye or {}).get("tamamlama_esigi")
        _esik_c = (f' Güvenlik ağı eşiği bu koşumda <b>{int(_esik)}</b> '
                   f'ligandtı: kapıdan bu sayıdan az ligand geçerse, '
                   f'kalanlar birleşik skora göre buraya tamamlanır.'
                   if isinstance(_esik, (int, float)) else "")
        if tamamlanan:
            kapi_blok = (
                f'<p class="capa"><b>ADMET/BBB kapısı.</b> '
                f'<b>{gecti}</b> ligand kuralı geçti. Kuralı geçmeyen '
                f'<b>{tamamlanan}</b> ligand <b>atılmadı, yine de '
                f'işlendi</b> — kendi molekülünü kontrol eden biri için '
                f'"kuralı geçmedi" bir sonuçtur, molekülün kaybolma '
                f'sebebi değildir. Bu ligandların satırında '
                f'<code>pass_mode = tamamlama</code> yazar; sonuçlarını '
                f'bu etiketle okuyun.{_esik_c}</p>')
        elif gecti:
            kapi_blok = (f'<p class="capa"><b>ADMET/BBB kapısı.</b> '
                         f'<b>{gecti}</b> ligandın hepsi kuralı geçti, '
                         f'güvenlik ağı hiç çalışmadı.{_esik_c}</p>')

    # --- A81 (26 Aralik 2026): STEREO ETIKETI, KAPI DEGIL ----------------
    # Denizel dogal urunler stereo merkez bakimindan zengin. Bir SMILES'ta
    # merkez BELIRTILMEMISSE 3B yapi uretilirken yon kendiliginden secilir;
    # molekul keyfi bir stereoizomer olarak yerlestirilmis olur. Bu sayfada
    # yazmasinin sebebi kural 7: hicbir sey molekul basina gorunmeden
    # olmaz. Hicbir ligand bu yuzden ELENMEZ.
    stereo_blok = ""
    if "stereo_merkez_belirsiz" in d.columns:
        _mb = pd.to_numeric(d["stereo_merkez_belirsiz"],
                            errors="coerce").fillna(0)
        _bb = pd.to_numeric(d.get("stereo_bag_belirsiz"),
                            errors="coerce").fillna(0) \
            if "stereo_bag_belirsiz" in d.columns else _mb * 0
        n_belirsiz = int(((_mb > 0) | (_bb > 0)).sum())
        stereo_blok = (
            f'<p class="capa"><b>Stereo.</b> Girdideki <b>{n}</b> ligandın '
            f'<b>{n_belirsiz}</b> tanesinde en az bir stereo merkezi ya da '
            f'çift bağ geometrisi <b>belirtilmemiş</b>. Böyle bir merkez '
            f'için 3B yapı üretilirken yön kendiliğinden seçilir, yani '
            f'molekül keyfî bir stereoizomer olarak yerleştirilmiş olur. '
            f'Bu bir eleme sebebi <b>değildir</b>, bir etikettir: hiçbir '
            f'ligand bu yüzden atılmadı. Her ligandın kendi sayısı '
            f'defterin <code>stereo_notu</code> sütununda yazılıdır.</p>')
        if "poz_stereo" in d.columns:
            _pz = d["poz_stereo"].astype(str)
            _korundu = int((_pz == "korundu").sum())
            _degisti = int((_pz == "degisti").sum())
            if _korundu or _degisti:
                stereo_blok += (
                    f'<p class="capa">Yerleştirilen pozlarda girdinin '
                    f'belirtilmiş stereosu <b>{_korundu}</b> pozda korundu, '
                    f'<b>{_degisti}</b> pozda değişti. Stereosu değişen poz '
                    f'atılmaz, <code>poz_stereo</code> sütununda '
                    f'işaretlenir.</p>')
            else:
                stereo_blok += (
                    '<p class="capa">Bu koşumun pozlarında stereo '
                    'denetimi yapılmadı: denetim bu koşumdan sonra '
                    'eklendi, daha eski koşumlar onu taşımıyor. '
                    '"Bakılmadı" ile "bakıldı, temiz" ayrı '
                    'şeylerdir.</p>')

    # SAYILAR OKUYANIN GORDUGUYLE UYUSMALI (25 Aralik 2026). Eski cumle
    # "n_tamam tanesi raporda, kalani rapora girmedi" diyordu; oysa
    # "yerlestirildi_raporda_yok" dedigi molekuller sayfanin siralama
    # tablosunda DURUYOR (defter yalnizca ilk-10 kisa listesiyle
    # karsilastiriyor). Yani sayfa, okuyanin gozuyle gordugu bir molekul
    # icin "rapora girmedi" diyordu.
    n_raporda_yok = int((d["durum"] == "yerlestirildi_raporda_yok").sum())
    n_yerles = n_tamam + n_raporda_yok
    ozet = (f'<p class="defter-ozet">Girdide <b>{n}</b> ligand vardı '
            f'(pozitif kontrol kütüphaneye dahil değildir, defterde yer '
            f'almaz). <b>{n_yerles}</b> tanesi yerleştirildi ve bu '
            f'sayfanın sonuç tablosunda yer alıyor; bunlardan '
            f'<b>{n_tamam}</b> tanesi ilk-10 kısa listesine girdi. '
            f'<b>{n - n_yerles}</b> ligand hiç yerleştirilmedi. Aşağıdaki '
            f'tablo her grubun sebebini yazıyor. <b>Hiçbir ligand sessizce '
            f'düşmedi:</b> her biri burada sebebiyle listelidir.</p>')

    if kalan.empty:
        return ("<h2>Her ligandın akıbeti</h2>" + degismez_uyari + ozet + capa +
                secim_blok + kapi_blok + stereo_blok +
                '<p class="defter-ozet">Girdideki bütün ligandlar '
                'yerleştirildi.</p>')

    # Sebep ozeti
    satir = []
    for durum, grup in kalan.groupby("durum", sort=False):
        acik = str(grup.iloc[0].get("aciklama", ""))
        asama = str(grup.iloc[0].get("durdugu_asama", ""))
        satir.append(f"<tr><td><code>{_kacir(durum)}</code></td>"
                     f"<td style=\"text-align:right\"><b>{len(grup)}</b></td>"
                     f"<td>{_kacir(asama)}</td><td>{_kacir(acik)}</td></tr>")
    sebep_tablo = ('<div class="kaydir"><table class="defter"><thead><tr>'
                   '<th>durum</th><th>ligand</th><th>aşama</th>'
                   '<th>ne anlama geliyor</th></tr></thead><tbody>'
                   + "".join(satir) + '</tbody></table></div>')

    # Tam liste (acilir)
    tam = []
    for s in kalan.to_dict("records"):
        tam.append("<tr><td><code>%s</code></td><td><code>%s</code></td>"
                   "<td>%s</td></tr>" % (
                       _kacir(s.get("ligand_id")),
                       _kacir(s.get("durum")),
                       _kacir(s.get("durdugu_asama"))))
    tam_blok = ('<details><summary>İşlenemeyen ligandların tam listesi '
                f'({len(kalan)})</summary><div class="kaydir">'
                '<table class="defter"><thead><tr><th>ligand</th>'
                '<th>durum</th><th>aşama</th></tr></thead><tbody>'
                + "".join(tam) + '</tbody></table></div></details>')

    return ("<h2>Her ligandın akıbeti</h2>" + degismez_uyari + ozet + capa +
            secim_blok + kapi_blok + stereo_blok + sebep_tablo + tam_blok)


def _cizim_dosya_adi(sira: int, ligand_id: Any) -> str:
    """Çizim dosyasının adı: sıra + temizlenmiş ligand kimliği.

    Sıra numarası ÖNDE, çünkü ligand kimliği tekrar edebilir ya da dosya
    adında kullanılamayacak karakterler taşıyabilir (CMNPD kimlikleri
    temiz ama kullanıcının kendi molekülünün adı temiz olmayabilir).
    Temizlik SESSİZ DEĞİL: ad değişirse de dosya sırasından hangi adaya ait
    olduğu okunabiliyor, ve çizim veri.json'daki satırın kendi alanında
    gösteriliyor.
    """
    ham = str(ligand_id if ligand_id not in (None, "") else "ligand")
    guvenli = "".join(c if (c.isalnum() or c in "-_.") else "_" for c in ham)
    return f"{sira:02d}-{guvenli[:40]}.svg"


def cizimleri_uret(cikti: Path, veri: Dict[str, Any],
                   en_cok: int) -> Tuple[int, str]:
    """İlk `en_cok` adayın 2B yapısını SVG olarak yaz (A61 madde 2).

    NEDEN İŞÇİ ÇİZİYOR (Arat'ın kararı, 24 Aralık 2026): çizimi tarayıcıda
    yapmak RDKit'in tarayıcı sürümünü (~5-10 MB) her ziyaretçiye indirmek
    demekti. Burada çizen, taramayı zaten koşturan RDKit: ek indirme yok,
    sonuç paketi birkaç KB büyüyor.

    HİÇBİR ŞEY SESSİZCE DÜŞMEZ: çizilemeyen molekülün sebebi satırın kendi
    `cizim_notu` alanına yazılıyor ve rapor onu gösteriyor. RDKit hiç yoksa
    (çok eski bir ortam) çizim bloğu "yapılmadı, sebebi şu" diyor —
    bloğun hiç görünmemesi, kullanıcıya hiçbir şey söylemezdi.

    Döner: (yazılan çizim sayısı, ekrana basılacak not).
    """
    satirlar = veri.get("satirlar") or []
    if not satirlar:
        return 0, "aday yok"
    try:
        from rdkit import Chem                               # noqa: PLC0415
        from rdkit.Chem import rdDepictor                    # noqa: PLC0415
        from rdkit.Chem.Draw import rdMolDraw2D              # noqa: PLC0415
    except Exception as e:                                   # noqa: BLE001
        not_ = f"YAPILMADI — RDKit yok ({type(e).__name__})"
        for s in satirlar[:en_cok]:
            s["cizim_notu"] = not_
        return 0, not_
    # Koordinat üreteci: aynı molekül her koşumda AYNI çizilsin diye
    # CoordGen seçiliyor (RDKit'in eski üreteci daha kararsız).
    try:
        rdDepictor.SetPreferCoordGen(True)
    except Exception:                                        # noqa: BLE001
        pass
    hedef = cikti / "cizimler"
    hedef.mkdir(parents=True, exist_ok=True)
    # ESKI CIZIMLER SILINIYOR. Testte yakalandi (24 Aralik 2026): ayni
    # klasore ikinci bir kosum yapilinca onceki kosumun cizimleri yerinde
    # kaliyor ve pakete giriyordu. O zaman sayfa, BU kosumda hic olmayan
    # bir molekulun resmini gosterebilirdi -- hem yanlis, hem fark
    # edilmesi zor. Yalnizca kendi urettigimiz desen siliniyor.
    for eski in hedef.glob("*.svg"):
        try:
            eski.unlink()
        except OSError:
            pass
    en, boy = config.SITE_CIZIM_BOYUTU
    yazilan = 0
    cizilemeyen = 0
    for i, satir in enumerate(satirlar[:en_cok], start=1):
        smiles = satir.get("smiles")
        if not smiles or not isinstance(smiles, str):
            satir["cizim_notu"] = "çizilemedi — bu satırda SMILES yok"
            cizilemeyen += 1
            continue
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            satir["cizim_notu"] = ("çizilemedi — RDKit bu SMILES'ı "
                                   "okuyamadı")
            cizilemeyen += 1
            continue
        try:
            rdDepictor.Compute2DCoords(mol)
            cizer = rdMolDraw2D.MolDraw2DSVG(en, boy)
            rdMolDraw2D.PrepareAndDrawMolecule(cizer, mol)
            cizer.FinishDrawing()
            svg = cizer.GetDrawingText()
            # RDKit basliga encoding='iso-8859-1' yaziyor, dosyayi ise
            # UTF-8 yaziyoruz. Bugunku cizimlerde ASCII disi karakter yok
            # ama bir gun olursa (isaretli atom, ozel etiket) tarayici
            # yanlis cozerdi: beyan dosyanin GERCEGIYLE ayni olmali.
            svg = svg.replace("iso-8859-1", "UTF-8", 1)
        except Exception as e:                               # noqa: BLE001
            satir["cizim_notu"] = f"çizilemedi — {type(e).__name__}"
            cizilemeyen += 1
            continue
        ad = _cizim_dosya_adi(i, satir.get("ligand_id"))
        with open(hedef / ad, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        satir["cizim"] = f"cizimler/{ad}"
        yazilan += 1
    not_ = f"{yazilan} çizim (ilk {min(en_cok, len(satirlar))} aday)"
    if cizilemeyen:
        not_ += f", {cizilemeyen} molekül çizilemedi (sebebi raporda)"
    return yazilan, not_


# Kartta GOSTERILEN sayilar. Anahtarlar KOLONLAR'da tanimli: baslik ve
# ondalik basamak oradan geliyor, burada TEKRAR yazilmiyor. Liste
# veri.json'a da yaziliyor (`kart_sayilari`), cunku sitedeki sonuc ekrani
# AYNI sayilari gostermeli ve ikinci bir liste tutmak (A48) iki tarafin
# sessizce ayrismasi demekti.
KART_SAYILARI = ("consensus_z", "aktivite_tahmini", "vina_affinity",
                 "ref_delta", "bbb_prob")


def _kart_etiket_ozeti(satir: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """Satırın ADMET etiketlerini kademeye göre ayır.

    Döner: (uyarı taşıyan etiketler, not satırları).

    NEDEN HEPSİ YAZILMIYOR: dokuz uç noktanın tam metni bir kartı
    okunmaz yapardı. NEDEN GİZLENMİYOR: temiz kademenin dışında kalan her
    etiket tek tek yazılıyor; geri kalanların SAYISI da yazılıyor, yani
    kaç ölçüm yapıldığı görünüyor. (Kademenin sözcüğü burada bilerek
    yazılmıyor; tek kaynağı `admet_modelleri.KADEME_*`.) Ölçülmeyen uç nokta "temiz" sayılmıyor,
    adıyla "ölçülmedi" diye geçiyor (kusur 35 ailesi).
    """
    uyarilar: List[str] = []
    temiz = 0
    olculmeyen: List[str] = []
    kapatilan: List[str] = []
    ekstrapolasyon = 0
    for anahtar, baslik, _ in _ADMET_ETIKET_KOLONLARI:
        if not anahtar.endswith("_etiket"):
            continue
        deger = satir.get(anahtar)
        if deger in (None, ""):
            olculmeyen.append(baslik.replace(" etiketi", ""))
            continue
        metin = str(deger)
        # A69: UC AYRI SEBEP, UC AYRI SOZ. "Kullanici kapatti", "model
        # kosamadi" ve "model kostu, uyari cikti" bambaska seyler; ucunu
        # de uyari sayan eski hal, kullanicinin kendi kararini modelin
        # bulgusu gibi gosteriyordu.
        if metin.startswith(T.KAPATILDI.split(" (")[0]):
            kapatilan.append(baslik.replace(" etiketi", ""))
            continue
        if metin.strip().lower() in ("bakilmadi", "bakılmadı"):
            olculmeyen.append(baslik.replace(" etiketi", ""))
            continue
        if AM.EKSTRAPOLASYON_ISARETI in metin:
            ekstrapolasyon += 1
        if AM.KADEME_UYARI_YOK in metin:
            temiz += 1
        else:
            # Olasılık ve ekstrapolasyon notu tabloda duruyor; kartta
            # kademenin kendisi ve hangi uç nokta olduğu yazıyor.
            uyarilar.append(metin.split(" — ")[0])
    notlar: List[str] = []
    if temiz:
        notlar.append(f"{temiz} uç noktada {AM.KADEME_UYARI_YOK}")
    if kapatilan:
        # Kademe sozcugu BURADA YAZILMIYOR: tek kaynagi AM.KADEME_UYARI_YOK.
        notlar.append("KAPATILDI (kullanıcı istemedi): "
                      + ", ".join(kapatilan)
                      + f" — bu uç noktalarda \"{AM.KADEME_UYARI_YOK}\" "
                        "DEĞİL, \"hiç bakılmadı\" geçerlidir")
    if olculmeyen:
        notlar.append("ölçülmedi: " + ", ".join(olculmeyen))
    if ekstrapolasyon:
        notlar.append(f"{ekstrapolasyon} uç noktada molekül modelin eğitim "
                      "kimyasının DIŞINDA (tahmin ekstrapolasyondur)")
    return uyarilar, notlar


def kart_blogu(veri: Dict[str, Any],
               kunye: Optional[Dict[str, Any]] = None) -> str:
    """İlk adayların kart görünümü: çizim + sayılar + etiketler (A61/4).

    NEDEN KART: aday tablosunda 40 sütun var; ilk adayları okumak için
    sağa kaydırmak gerekiyordu. Kart, tablonun YERİNE geçmiyor — tablo
    altında aynen duruyor ve kartta yazan her sayı orada da var. Kart bir
    ÖZETTIR ve bunu kendisi söylüyor.

    UYARI METNİ ZORUNLU: çizim molekülün DÜZ ŞEMASIDIR, yerleştirme pozu
    değildir. İkisini karıştıran okuyucu, bir tahmini "proteine şöyle
    oturuyor" diye okur.
    """
    satirlar = [s for s in (veri.get("satirlar") or [])
                if s.get("cizim") or s.get("cizim_notu")]
    if not satirlar:
        return ""
    kolonlar = {k["anahtar"]: k for k in (veri.get("kolonlar") or [])}
    # Pozitif kontrol (referans ilac) siralamaya KATILIYOR ama bir ADAY
    # DEGIL. Karti aday gibi gostermek, bilinen bir ilaci "aday" diye
    # okutmak olurdu.
    kontrol = str((kunye or {}).get("kontrol_adi") or "")
    kartlar = []
    for s in satirlar:
        kimlik = _kacir(str(s.get("ligand_id") or "?"))
        baslik = kimlik
        sira = s.get("consensus_rank")
        if sira not in (None, ""):
            baslik = f"#{_kacir(str(sira))} · " + baslik
        ad = s.get("source_name")
        if ad:
            baslik += f" — {_kacir(str(ad))}"
        if kontrol and str(s.get("ligand_id")) == kontrol:
            baslik += ' <span class="kart-kontrol">referans ilaç (aday değil)</span>'
        if s.get("cizim"):
            gorsel = (f'<img src="{_kacir(str(s["cizim"]))}" '
                      f'alt="{kimlik} molekülünün yapı çizimi" loading="lazy">')
        else:
            gorsel = f'<p class="cizim-yok">{_kacir(str(s.get("cizim_notu")))}</p>'
        # Sayilar: baslik ve ondalik KOLONLAR'dan. Eksik deger BOS
        # BIRAKILMIYOR -- bos hucre "sonuc yok" diye okunur (kusur 35).
        sayilar = []
        for anahtar in KART_SAYILARI:
            k = kolonlar.get(anahtar)
            if not k:
                continue
            deger = s.get(anahtar)
            if deger is None or deger == "":
                metin = "yok"
            elif isinstance(deger, (int, float)) and k.get("ondalik") is not None:
                metin = f"{deger:.{int(k['ondalik'])}f}"
            else:
                metin = str(deger)
            sayilar.append(f'<dt>{_kacir(str(k.get("baslik") or anahtar))}</dt>'
                           f'<dd>{_kacir(metin)}</dd>')
        uyarilar, notlar = _kart_etiket_ozeti(s)
        satir_html = [f'<h3>{baslik}</h3>', gorsel,
                      "<dl>" + "".join(sayilar) + "</dl>"]
        if s.get("filtre_etiketleri"):
            satir_html.append('<p class="kart-etiket">Filtreler: '
                              f'{_kacir(str(s["filtre_etiketleri"]))}</p>')
        if uyarilar:
            satir_html.append('<p class="kart-uyari">⚠ '
                              + _kacir(" · ".join(uyarilar)) + "</p>")
        if s.get("yan_hedef_liste"):
            satir_html.append('<p class="kart-uyari">⚠ Yan hedef: '
                              f'{_kacir(str(s["yan_hedef_liste"]))}</p>')
        elif s.get("yan_hedef_durum"):
            satir_html.append('<p class="kart-not">Yan hedef taraması: '
                              f'{_kacir(str(s["yan_hedef_durum"]))}</p>')
        if notlar:
            satir_html.append('<p class="kart-not">'
                              + _kacir(" · ".join(notlar)) + "</p>")
        kartlar.append('<article class="kart-aday">'
                       + "".join(satir_html) + "</article>")
    return ("<h2>İlk adaylar</h2>"
            '<p class="alt">Bu kartlar aşağıdaki tablonun ilk '
            f"{config.SITE_CIZIM_SAYISI} satırının <strong>özetidir</strong>; "
            "kartta yazan her sayı tabloda da var, tablo hiçbir satırı "
            "atlamıyor. Çizimler molekülün <strong>düz şemasıdır</strong> — "
            "proteine nasıl oturduğunu göstermez; yerleştirme pozu ayrı bir "
            "şeydir ve bu sayfada yoktur.</p>"
            # "olculmedi" bir TEMIZLIK BELGESI DEGILDIR. Kartta tek sozcuk
            # ("ölçülmedi") duruyor; o sozcugun ne demek OLMADIGI burada,
            # bir kez yaziliyor -- her kartta tekrarlamak kartlari okunmaz
            # yapardi.
            + ('<p class="alt">Kartlarda "Yan hedef taraması: ölçülmedi" '
               "yazıyorsa bu, o molekülün yan etkisi olmadığı anlamına "
               "GELMEZ; o ölçüm bu koşumda yapılmadı demektir.</p>"
               if any("ölçülmedi" in str(s0.get("yan_hedef_durum") or "")
                      for s0 in satirlar) else "")
            + '<div class="kartlar">' + "".join(kartlar) + "</div>")


def figur_blogu(cikti: Path, fig_kaynak: Path) -> str:
    if not fig_kaynak.is_dir():
        return ""
    pngler = sorted(p for p in fig_kaynak.glob("*.png"))
    if not pngler:
        return ""
    hedef = cikti / "figures"
    hedef.mkdir(parents=True, exist_ok=True)
    parcalar = []
    for p in pngler:
        shutil.copy2(p, hedef / p.name)
        ad = _kacir(p.stem.replace("_", " "))
        parcalar.append(
            f'<figure><img src="figures/{_kacir(p.name)}" alt="{ad}" '
            f'loading="lazy"><figcaption>{ad}</figcaption></figure>')
    return ("<h2>Grafikler</h2><div class=\"figurler\">"
            + "".join(parcalar) + "</div>")


# Sitenin ortak dosyalari (A62). Sayfanin `<head>`i bunlari ADIYLA
# cagiriyor; liste orayla AYNI olmali (tests/test_asama7.py zorluyor).
# A72: `dil.js` ve `dil-en.js` de ORTAK. Kullanicinin indirdigi sonuc
# zip'i diskten (`file://`) aciliyor; bu iki dosya kopyalanmazsa orada
# dil dugmesi hic calismaz ve sayfa sessizce yalniz Turkce kalir.
# A72/3: `dil-en-katalog.js` de ORTAK. Hedef katalogunun Ingilizcesi
# orada ve `src/hesapla_hedef_listesi.py` tarafindan URETILIYOR; sonuc
# sayfasi katalogdan gelen cumleleri (hedefin uyarisi, kapi gerekcesi)
# gosteriyor. Kopyalanmazsa diskten acilan zip'te o cumleler Turkce
# kalirdi -- sayfanin geri kalani Ingilizceyken.
# A72/4: `dil-en-sayfa.js` bu sonuc sayfasinin KENDI Ingilizcesi
# (`src/sayfa_dili.py --yaz` uretir); sayfa onu `<head>`de yukluyor.
# A78: her tema sahnesi KENDI dosyasinda; `sahneler.js` dordunu de
# kendi YANINDAN yukluyor. Kopyalanmazsa indirilen
# zip'te tema renkleri calisir ama sahne sessizce hic cikmaz.
ORTAK_DOSYALAR = ("temalar.css", "tema.js", "sekme.js",
                  "dil.js", "dil-en.js", "dil-en-katalog.js",
                  "dil-en-sayfa.js", "sahneler.js",
                  "sahne-deniz.js", "sahne-yilbasi.js",
                  "sahne-molekul.js", "sahne-gece.js",
                  "simge.js", "simge.svg")
# 3B goruntuleyicinin dosyalari. Yayin yerlesiminde (`docs/<hedef>/`)
# bunlar bir ust klasorde zaten var ve KOPYALANMIYOR; kopyalansalardi
# 579 kB'lik kutuphane bes kez depoya girerdi.
POZ_MODULLERI = ("poz-bolum.js", "hesapla-poz.js")
POZ_KUTUPHANE = ("vendor/3Dmol.es6-min.js", "vendor/3Dmol-LICENSE.txt")


def _site_kaynagi() -> Path:
    """Deponun `docs/` klasoru: ortak dosyalarin TEK kaynagi."""
    return Path(__file__).resolve().parent.parent / "docs"


def ortak_dosyalari_kopyala(cikti: Path) -> None:
    """Tema ve sekme dosyalarini cikti klasorune koyar (A62).

    NEDEN KOPYA: sayfa cift tiklanarak da acilabiliyor ve bir kosum
    klasorunde (`<kok>/<hedef>/site/`) deponun `docs/` agaci YOK. Baglanti
    vermek yetmezdi: dosya bulunamaz, sayfa renksiz ve sekmesiz acilirdi.
    Kopyalar aslin BIREBIR aynisi; `tests/test_asama7.py` bunu olcuyor,
    yani ikisi sessizce ayrilamaz.
    """
    kaynak = _site_kaynagi()
    for ad in ORTAK_DOSYALAR:
        q = kaynak / ad
        if not q.is_file():
            C.check(f"ortak dosya {ad}", f"BULUNAMADI ({q})", ok=False)
            continue
        shutil.copy2(q, cikti / ad)
    C.check("ortak dosyalar (tema + sekme)",
            ", ".join(ORTAK_DOSYALAR) + f" -> {cikti.name}/")


def poz_modulleri_gerekirse_kopyala(cikti: Path) -> str:
    """3B modullerinin yolunu dondurur; gerekiyorsa kopyalar (A62).

    Yayin yerlesiminde sayfa `docs/<hedef>/sonuc.html`, modul bir ust
    klasorde: `../poz-bolum.js`. Bir KOSUM klasorunde ust klasorde oyle
    bir dosya yok; o zaman moduller (ve 579 kB'lik kutuphane) cikti
    klasorune kopyalaniyor ve yol `./poz-bolum.js` oluyor. Bu kopyalama
    OLMASAYDI kosum klasorundeki sayfanin 3B bolumu sessizce olu kalirdi:
    dugme duruyor, tiklaniyor, hicbir sey olmuyor.
    """
    if (cikti.parent / "poz-bolum.js").is_file():
        return "../"
    kaynak = _site_kaynagi()
    (cikti / "vendor").mkdir(parents=True, exist_ok=True)
    bayt = 0
    for ad in POZ_MODULLERI + POZ_KUTUPHANE:
        q = kaynak / ad
        if not q.is_file():
            C.check(f"3B dosyasi {ad}", f"BULUNAMADI ({q})", ok=False)
            continue
        shutil.copy2(q, cikti / ad)
        bayt += q.stat().st_size
    C.check("3B modulleri bu klasore kopyalandi",
            f"{len(POZ_MODULLERI + POZ_KUTUPHANE)} dosya, {bayt/1024:.0f} kB "
            "(ust klasorde yok; kosum klasoru kendi basina calissin diye)")
    return "./"


def poz_blogu(cikti: Path, hedef_kok: Path) -> Tuple[str, str]:
    """3B poz bölümü: dosyaları kopyala, HTML'i ve betiği döndür (A61/3b).

    AYNI BÖLÜM `hesapla.html`'de de var ve ekran mantığı tek yerde:
    `docs/poz-bolum.js`. Buradaki HTML yalnızca o modülün aradığı
    kimlikleri taşıyor; iki sayfaya ayrı mantık yazsaydık biri
    düzeltilince öteki sessizce eski kalırdı (A48).

    DOSYA LİSTESİ DE TEK KAYNAK: `devam_paketi.sonuc_docking_dosyalari()`
    — işçinin sonuç paketine koyduğu dosyaların aynısı.

    Dosya yoksa bölüm HİÇ KONMUYOR (boş bir görüntüleyici "bozuk" diye
    okunurdu); sebebi aşağıdaki C.check satırında yazıyor.
    """
    import devam_paketi  # noqa: PLC0415

    dosyalar = devam_paketi.sonuc_docking_dosyalari(hedef_kok)
    if not dosyalar:
        sebep = ("Bu koşumda 3B için gereken poz dosyaları YOK (bakılan "
                 f"yer: <code>{_kacir(str(hedef_kok / 'docking'))}</code>). "
                 "Yerleştirme yapılmamış ya da bu sayfa poz dosyaları "
                 "üretilmeden önceki bir koşumdan kalmış olabilir; "
                 "aşağıdaki \u201cHer ligandın akıbeti\u201d bölümü her "
                 "liganda ne olduğunu tek tek yazıyor.")
        C.check("3B poz bölümü", "poz dosyası yok, bölüm konmadı "
                f"(bakılan yer: {hedef_kok / 'docking'})", ok=False)
        return f'<p class="not">{sebep}</p>', ""
    hedef = cikti / "docking"
    hedef.mkdir(parents=True, exist_ok=True)
    toplam = 0
    for q in dosyalar:
        shutil.copy2(q, hedef / q.name)
        toplam += q.stat().st_size
    C.check("3B poz dosyaları yayına kopyalandı",
            f"{len(dosyalar)} dosya, {toplam/1024:.0f} kB "
            f"({', '.join(q.name for q in dosyalar)})")

    html = """  <h2>3B yerleştirme pozu</h2>
  <div class="poz-durustluk">
    <p><strong>Bu bir TAHMİNDİR.</strong> Aşağıda gördüğün duruş, bilgisayarın
    hesapladığı bir <em>yerleştirme tahminidir</em>; deneyle ölçülmüş bir yapı
    değildir. Doğru molekülün yanlış duruşla iyi puan alması olağandır.</p>
    <p class="not" id="poz-durustluk-ek"></p>
  </div>
  <p class="not" id="poz-not"></p>
  <p>
    <button type="button" id="poz-ac">3B görüntüleyiciyi aç</button>
    <span class="not" id="poz-durum"></span>
  </p>
  <div id="poz-alan" class="gizli">
    <div class="poz-kontrol">
      <label for="poz-ligand">Molekül:</label>
      <select id="poz-ligand"></select>
      <span id="poz-pozlar" class="poz-pozlar"></span>
    </div>
    <div class="poz-kontrol poz-anahtarlar">
      <label><input type="checkbox" id="poz-kristal"> Kristaldeki gerçek ilaç</label>
      <label><input type="checkbox" id="poz-etkilesim" checked> Etkileşim çizgileri</label>
      <label><input type="checkbox" id="poz-rezidu" checked> Rezidü adları</label>
      <label><input type="checkbox" id="poz-yuzey"> Cep yüzeyi</label>
      <label><input type="checkbox" id="poz-hidrojen"> Hidrojenler</label>
    </div>
    <div id="poz-goruntu" class="poz-goruntu"></div>
    <p class="not" id="poz-bilgi"></p>
    <p>
      <button type="button" id="poz-tam">Tam ekran</button>
      <button type="button" id="poz-png">Görüntüyü PNG indir</button>
      <button type="button" id="poz-sdf">Bu pozu SDF indir</button>
      <button type="button" id="poz-pdb">Reseptörü PDB indir</button>
    </p>
  </div>"""

    adlar = ", ".join(f'"{q.name}"' for q in dosyalar)
    ozet = (f"Bu koşumun {len(dosyalar)} poz dosyası yayında "
            f"({toplam/1024:.0f} kB): pozlar, cep kutusu, reseptör, "
            "kristal referans ligandı ve etkileşim listesi. "
            "Açınca inerler; beklemeden sayfayı okumaya devam edebilirsin.")
    modul_yolu = poz_modulleri_gerekirse_kopyala(cikti)
    betik = ("""<script type="module">
// A61/3b: ekran mantigi `../poz-bolum.js`'de (hesapla.html ile AYNI kod).
// Buradaki tek is, dosyalari sunucudan okuyup o module vermek.
import * as PB from "__MODUL__poz-bolum.js";
const VERI_3B = JSON.parse(document.getElementById("veri").textContent);
// DOSYADAN ACILINCA (file://) tarayici ne modul ithalina ne de yerel
// dosya okumaya izin veriyor. Sessizce bos kalmak yerine SEBEBI yaziliyor.
if (location.protocol === "file:") {
  document.getElementById("poz-ac").disabled = true;
  document.getElementById("poz-durum").textContent =
    "3B yalnizca siteden (http/https) acinca calisir; dosyadan acinca " +
    "tarayici guvenlik kurali geregi engelliyor. Poz dosyalari " +
    "docking/ klasorunde duruyor.";
} else {
  PB.olaylari_bagla("");
  let katalog = null;
  try {
    const y = await fetch("../hesapla-hedefler.json");
    if (y.ok) katalog = await y.json();
  } catch (e) { /* katalog yoksa hedef uyarisi yazilmaz, uydurulmaz */ }
  // DOSYALAR ANCAK "AC" DENINCE INIYOR: her ziyarette birkac yuz kB
  // indirmenin anlami yok. Inmeden once ne oldugunu ozet cumlesi yaziyor.
  PB.hazirla({
    ek: "",
    yukle: () => PB.kaynagi_indir("docking/", [__ADLAR__]),
    ozet: __OZET__,
    satirlar: VERI_3B.satirlar, kunye: VERI_3B.kunye || {}, katalog,
  });
  // A72/4: dil degisince 3B bolumunun yazilari secili dilde.
  document.addEventListener("onko-dil", () => PB.yazilari_yenile(""));
}
</script>""".replace("__ADLAR__", adlar)
             .replace("__MODUL__", modul_yolu)
             .replace("__OZET__", json.dumps(ozet, ensure_ascii=False)))
    return html, betik


# A62: "Bu sayfada ne var". Sekme adlari TEK YERDE: asagidaki liste hem
# bu kilavuzu hem de sayfanin sekmelerini anlatiyor; sablondaki
# `data-sekme` degerleriyle ayni olmasini `tests/test_asama7.py`
# zorluyor. Burada HIC SAYI YOK: sayilar kunyede ve tablodadir, ikinci
# kez yazsaydik biri eskirdi (A48).
SEKME_KILAVUZU = [
    ("Özet", "bu kutu ve koşumun künyesi: hedef, kütüphane, sürümler, "
             "redocking ölçüsü."),
    ("Adaylar", "bütün adayların tablosu (her sütun, gizlenen satır yok) "
                "ve \u201cHer ligandın akıbeti\u201d: hiçbir ligand "
                "sessizce düşmez."),
    ("Yapılar", "ilk adayların 2B çizimleri ve 3B yerleştirme pozu "
                "(aynı molekülün iki görünümü, iki alt sekmede)."),
    ("Grafikler", "aşamaların ürettiği grafikler."),
    ("Yöntem ve sınırlar", "ne ölçüldü, ne ölçülmedi, neye güvenilmez."),
]


def ozet_blogu() -> str:
    """Uzun sayfanin basinda kisa bir kilavuz (A62)."""
    satirlar = "".join(
        f"<li><strong>{_kacir(ad)}:</strong> {metin}</li>"
        for ad, metin in SEKME_KILAVUZU)
    return ('<h2>Bu sayfada ne var</h2>'
            '<p class="not">Sayfa beş sekmeye ayrıldı; <strong>hiçbir bölüm '
            'kaldırılmadı</strong>, yalnızca bölündü. Sekmeler çalışmazsa '
            '(betik inmediyse) hepsi alt alta görünür.</p>'
            f'<ul class="yontem">{satirlar}</ul>')


def ayar_seridi(k: Dict[str, Any]) -> str:
    """A69: kullanıcının kapattığı testleri sayfanın EN ÜSTÜNDE söyler.

    İKİ AYRI ŞEY YAZIYOR:
      * **Zorunlu şerit** — beyinle ilgili bir hedefte kan-beyin bariyeri
        kapısı uygulanmadıysa, sonuç "beyne geçebilir" iddiası taşımaz
        (A4, A69 tasarım maddesi 5). Bu cümle bir seçenek değil: proje
        glioblastoma için yazıldı, ve o kapıyı kapatan bir koşumun
        sayfası bunu söylemeden yayımlanamaz.
      * **Kapatılan testler** — hangi sorunun hiç sorulmadığı.

    Metin aşama 2'nin ÖZETİNDEN geliyor (`kapali_ozeti`), kodun bugünkü
    varsayılanından değil: eski bir koşumun sayfası yeniden üretilirse o
    koşumda geçerli olan ayarlar çıkar.
    """
    satirlar = [str(x) for x in (k.get("test_kapali_ozeti") or []) if x]
    if not satirlar:
        return ""
    bas = ("<p class=\"uyari\"><strong>Bu koşum varsayılan ayarlarla "
           "yapılmadı.</strong> Aşağıdaki testler kullanıcının seçimiyle "
           "değiştirildi ya da kapatıldı. <strong>Kapalı bir test "
           "&quot;temiz&quot; demek değildir</strong>, ve farklı ayarlarla "
           "yapılmış iki koşumun sıraları birbiriyle "
           "<strong>kıyaslanamaz</strong>.</p>")
    liste = "".join(f"<li>{_kacir(x)}</li>" for x in satirlar)
    return bas + f'<ul class="yontem">{liste}</ul>'


def zaman_asimi_metni(k: Dict[str, Any]) -> Optional[str]:
    """Yerlestirme zaman siniri ve bu kosumda kac ligandin astigi.

    A7 olcumu (25 Aralik 2026): yayindaki bes kosumda 105 ligandin
    1'i siniri asti; tamamlananlarin ortancasi 56 s, en uzunu 513 s.
    Yani sinir cogu molekule genis geliyor ama bir kismina yetmiyor --
    ve asan ligand sessizce degil, SAYIYLA gorunmeli.
    """
    sinir = k.get("vina_zaman_siniri_s")
    n = k.get("zaman_asimi_n")
    if sinir:
        bas = f"ligand başına {sinir} s"
    elif n is None:
        return None                      # bu koşumun aşama 4 özeti yok
    else:
        # Sinir kosumun kaydinda yok. Bugunku ayari KOSUMUN ayariymis gibi
        # yazmak yanlis olurdu (A63'teki kusurun aynisi): ayrimi soyluyoruz.
        bas = (f"bu koşumun kaydında yazmıyor; bugünkü varsayılan "
               f"{config.VINA_TIMEOUT_S} s")
    if n is None:
        return f"{bas} — kaç ligandın aştığı KAYDEDİLMEMİŞ"
    if not n:
        return f"{bas} — aşan ligand yok"
    idler = ", ".join(str(x) for x in (k.get("zaman_asimi_idler") or [])[:5])
    return (f"{bas} — {n} ligand aştı ve YERLEŞTİRİLMEDİ"
            + (f" ({idler})" if idler else "")
            + "; defterde sebebiyle duruyor, aşama 5-6'ya girmedi")


def _adim_araligi_metni(k: Dict[str, Any]) -> Optional[str]:
    """Künyedeki "Bu koşumda koşmayan adımlar" satırı (A68).

    Üç ayrı durum, üç ayrı davranış:
      * kayıt YOK -> satır hiç çıkmaz (bu koşumda aralık diye bir şey
        olmamış ya da eski bir koşum; "hepsi koştu" diye güvence VERMİYORUZ)
      * kayıt var, aralık varsayılan -> "hepsi koştu" yazar
      * kayıt var, aşama atlanmış -> hangi aşamaların koşmadığını yazar

    Neden künyede: bu sayfa indirilip saklanıyor. Aşama 1-3'ü atlayıp
    yalnızca yerleştirme koşturan birinin sayfası, tam bir koşumun
    sayfasından AYIRT EDİLEBİLİR olmalı.
    """
    kayit = k.get("adim_araligi")
    if not isinstance(kayit, dict) or not kayit:
        return None
    ozet = [str(x) for x in (kayit.get("ozet") or [])]
    if not ozet:
        return ("hiçbiri — bu koşum bütün adımları baştan sona koştu "
                f"(aşama {kayit.get('basla')}-{kayit.get('bitir')})")
    return " ".join(ozet)


def _test_secimi_metni(k: Dict[str, Any]) -> Optional[str]:
    """Künyedeki "Bu koşumda kapalı olanlar" satırı (A69).

    Üç ayrı durum, üç ayrı cümle:
      * aşama 2 özetinde kayıt YOK  -> satır hiç çıkmaz (bilmiyoruz)
      * kayıt var, hiçbir şey kapalı değil -> "hiçbiri" yazar
      * kayıt var, kapalı olan var -> tek tek yazar
    """
    if "test_secimi" not in k or not k.get("test_secimi"):
        return None
    kapali = [str(x) for x in (k.get("test_kapali_ozeti") or []) if x]
    if not kapali:
        return ("hiçbiri — kapı katalogtaki kapıdır, dokuz ADMET uç "
                "noktası ve ilaç benzerliği etiketlerinin hepsi hesaplandı")
    return " | ".join(kapali)


def kunye_blogu(k: Dict[str, Any]) -> str:
    if k.get("redock_rmsd") is not None:
        redock = (f"{k['redock_rmsd']} Å — "
                  f"{'GEÇTİ' if k.get('redock_gecti') else 'GEÇMEDİ'} "
                  f"(eşik {k.get('redock_esik', config.REDOCK_RMSD_CUTOFF)} Å)")
    elif k.get("redock_atlandi"):
        redock = "ATLANDI"
    else:
        redock = None
    alanlar = [
        ("Hedef", k["hedef"]),
        ("Ön eleme kapısı", k.get("kapi_adi")),
        ("Bu kapı neden", k.get("kapi_gerekce")),
        # A69: BU KOSUMDA KAPALI OLANLAR. Hicbir sey kapatilmadiysa da
        # yaziyor -- sessiz bir alan, okuyanin "demek ki sorulmamis" diye
        # yorumlamasina acik olurdu. Alan yoksa (eski kosum) satir hic
        # cikmiyor: olmayan bir kaydi "hepsi acikti" diye okumak, o
        # kosumda gercekten ne kostugunu BILMEDIGIMIZ halde guvence
        # vermek olurdu.
        ("Bu koşumda kapalı olanlar", _test_secimi_metni(k)),
        # A68: HANGI ADIMLAR KOSMADI. Kayit yoksa satir hic cikmaz; olmayan
        # bir kaydi "hepsi kostu" diye okumak, o kosumda gercekten ne
        # kostugunu BILMEDIGIMIZ halde guvence vermek olurdu.
        ("Bu koşumda koşmayan adımlar", _adim_araligi_metni(k)),
        ("Pozitif kontrol", k.get("kontrol_adi")),
        ("Ligand kaynağı", k["ligand_kaynagi"]),
        ("Kütüphane", k.get("kutuphane_molekulu")),
        ("Eğitim verisi (ChEMBL)", k.get("egitim_verisi")),
        ("Taranan molekül", k.get("taranan_molekul")),
        ("Aday seçimi", secim_aciklamasi(
            k.get("secim_kipi"), k.get("yerlestirilebilir_havuz"),
            k.get("docking_secilen"), k.get("hepsini_yerlestir_siniri"),
            k.get("taranan_molekul"))[0]),
        ("Yerleştirilen", k.get("docking_yapilan")),
        ("Yerleştirme zaman sınırı", zaman_asimi_metni(k)),
        ("Vina", (f"{k.get('vina_surum')} · exhaustiveness "
                  f"{k.get('vina_exhaustiveness')}")),
        # --- A83 (26 Aralik 2026) -----------------------------------------
        # BURADA YALNIZCA cevirisi KARARLI satirlar var. Sebep (A72):
        # kunye satirinin DEGERI de ceviri anahtari aliyor ve anahtar
        # metnin kendisinden hesaplaniyor. Degerinde kosuma gore degisen
        # bir METIN (dosya adi, commit kimligi, sha256, araclarin surum
        # cumlesi) olan bir satir, her kosumda BASKA bir anahtar uretir;
        # sozlukte karsiligi olamaz ve Ingilizce sayfada Turkce kalirdi.
        # Bu yuzden o alanlar MAKINE OKUNUR kunyede (`site/veri.json`)
        # duruyor -- A83'un istedigi de zaten oydu. Sayfada gostermek
        # icin "tanitici" kuralinin (bkz. sayfa_dili.SAYI) onaltilik
        # kimlikleri de kapsamasi gerekir; o degisiklik dil.js'i de
        # ilgilendirdigi icin karar Arat'a birakildi (DUZELTILECEKLER A83).
        ("Rastgelelik tohumu", _tohum_metni(k)),
        ("Kodun çalışma ağacı", _calisma_agaci_metni(k)),
        ("Redocking RMSD", redock),
        ("CNN yeniden skorlama",
         "uygulandı" if k["gnina_kullanildi"] else "YAPILMADI"),
        ("Etkileşim analizi", k.get("etkilesim_motoru")),
        ("Koşum platformu",
         (f"{k['platform']} — kaynak: {k['platform_kaynagi']}"
          if k.get("platform")
          else "bilinmiyor — bu koşumun aşama özetlerinde yazmıyor")),
        # Taramanin KENDI tarihi. Kunyenin ustundeki tarih sayfanin
        # uretildigi andir; ikisi gunlerce ayri olabiliyor (ornek
        # kosumlarda 2-9 gun). Saat dilimi kayitta yok: o makinenin yerel
        # saati oldugunu yaziyoruz, uydurmuyoruz.
        ("Koşum tarihi",
         (f"{k['kosum_tarihi']} (koşum makinesinin yerel saati, "
          f"kaynak: {k['platform_kaynagi']})" if k.get("kosum_tarihi")
          else None)),
        # A71 madde 8-iii (Arat onayladi, 25 Aralik 2026): dosya tek
        # kosumun urunu gibi duruyor (tek siralama, tek tablo takimi) ama
        # BU SATIR kaliyor. Sebebi: siralamanin BILESENLERI degismis
        # olabilir (CNN'li / CNN'siz) ve referans ilacin ayni bilesenlerle
        # skorlanip skorlanmadigi sonucu okuyan icin onemli. Ek kosum
        # yoksa satir HIC cikmiyor: her sonucta "1 kosum" yazmak, okuyana
        # hicbir sey katmayan bir gurultu olurdu.
        ("Kaç koşumda üretildi", k.get("ek_kosum_satiri")),
        # AYRI satir: bu makine sayfayi URETTI, taramayi yapmis olmak
        # zorunda degil. Ikisi ayni satirda olsaydi okuyan kisi yayin
        # makinesini kosum makinesi sanardi -- kusurun kendisi buydu.
        ("Sayfayı üreten makine", k.get("yayin_platformu")),
        ("Damgasız aşama özeti", k.get("damgasiz_ozetler_metni")),
    ]
    return "".join(f"<div><b>{_kacir(ad)}</b>{_kacir(deger)}</div>"
                   for ad, deger in alanlar if deger not in (None, ""))


def _tohum_metni(k: Dict[str, Any]) -> Optional[str]:
    """A83: koşumun tohumları. Hiçbiri kayıtlı değilse satır çıkmaz."""
    # Degerler, config'teki DEGISKEN ADLARIYLA yaziliyor: hem iki dilde
    # ayni, hem de okuyan kisi ayni sonucu almak icin neyi ayarlayacagini
    # dogrudan goruyor.
    th = k.get("tohumlar") or {}
    parcalar = []
    if th.get("random_seed") is not None:
        parcalar.append(f"random_seed={th['random_seed']}")
    if th.get("vina_seed") is not None:
        parcalar.append(f"vina_seed={th['vina_seed']}")
    return " · ".join(parcalar) if parcalar else None


def _calisma_agaci_metni(k: Dict[str, Any]) -> Optional[str]:
    """A83: koşum sırasında kodda commit'lenmemiş değişiklik var mıydı?

    AYRI bir satır, çünkü cevabı SABİT iki Türkçe cümleden biri; commit
    kimliğiyle aynı hücrede olsaydı çevirinin anahtarı her commit'te
    değişirdi ve hiçbiri çevrilemezdi (A72).

    "Temiz" ile "değişiklik vardı" ayrı yazılıyor: ikincisi, commit
    kimliğinin o koşumu TAM OLARAK anlatmadığı anlamına gelir.
    """
    d = k.get("depo_surumu") or {}
    if not d.get("commit"):
        return None
    if d.get("kirli") is True:
        return "commit'lenmemiş değişiklik vardı"
    if d.get("kirli") is False:
        return "temizdi"
    return None


# Alan adi bicimi. Nokta ile ayrilmis en az iki etiket; her etiket harf
# veya sayiyla baslar/biter, arasinda tire olabilir. Sema ("https://"),
# yol ("/a") ve port ("...:8080") KABUL EDILMIYOR -- GitHub Pages CNAME
# dosyasinda yalnizca cipcilak alan adi duruyor, fazlasi sayfayi
# yayindan dusuruyor.
RE_ALAN_ADI = re.compile(
    r"^(?=.{1,253}$)[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?"
    r"(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+$")


def _alan_adi_dogrula(ham: str) -> tuple:
    """(temiz_ad, hata_metni) dondurur; hata yoksa ikincisi bos."""
    ad = ham.strip().strip(".").lower()
    for onek in ("https://", "http://"):
        if ad.startswith(onek):
            return "", (f"sema ile verilmis ({ham!r}); CNAME dosyasinda "
                        f"yalnizca alan adi olmali, ornek: ornek.com")
    if "/" in ad:
        return "", f"yol icermemeli ({ham!r}); ornek: ornek.com"
    if ":" in ad:
        return "", f"port icermemeli ({ham!r}); ornek: ornek.com"
    if not RE_ALAN_ADI.match(ad):
        return "", f"gecerli bir alan adi degil ({ham!r}); ornek: ornek.com"
    return ad, ""


def main() -> None:
    ap = argparse.ArgumentParser(description="Asama 7: statik yayin uret")
    ap.add_argument("--cikti", default=None,
                    help="varsayilan: <proje kokü>/site")
    ap.add_argument("--baslik", default=None,
                    help="varsayilan: hedeften uretilir "
                         "('<hastalik> / <hedef> denizel dogal urun "
                         "taramasi — OnkoSilico')")
    ap.add_argument("--tablo", default=None,
                    help="varsayilan: results/consensus_ranking.csv")
    ap.add_argument("--colab-depo", default=None, metavar="KULLANICI/DEPO",
                    help="'kendi molekulunu dene' seridinin isaret edecegi "
                         "GitHub deposu. Verilmezse GBM_COLAB_DEPO ortam "
                         "degiskeni, sonra git remote origin denenir.")
    ap.add_argument("--colab-dal", default=config.COLAB_DAL,
                    help=f"notebook'un bulundugu dal (varsayilan: "
                         f"{config.COLAB_DAL})")
    ap.add_argument("--colab-notebook", default=config.COLAB_NOTEBOOK,
                    help=f"depo icindeki notebook yolu (varsayilan: "
                         f"{config.COLAB_NOTEBOOK})")
    ap.add_argument("--alan-adi", default=None, metavar="ORNEK.COM",
                    help="GitHub Pages ozel alan adi. Verilirse cikti "
                         "klasorune CNAME dosyasi yazilir. GBM_ALAN_ADI "
                         "ortam degiskeniyle de verilebilir.")
    ap.add_argument("--colab-yok", action="store_true",
                    help="serit hic eklenmesin")
    C.hedef_bayragi_ekle(ap)
    args = ap.parse_args()

    C.hedef_bayragini_isle(args)
    config.ensure_dirs()
    C.get_logger(STAGE)
    C.banner("ASAMA 7 | STATIK YAYIN URETIMI")
    print(f"  Hedef : {C.hedef_satiri()}")

    # A26: baslik artik `hastalik` ile kurulmuyor. AChE kosumunun sayfasi
    # "Alzheimer hastaligi / AChE" diye basliyordu; o reseptor Alzheimer
    # ilaci icin DEGIL, yan etki kontrolu icin kosuyor.
    baslik = args.baslik or (
        f"{config.hedef_baglami()} / {config.HEDEF.ad} "
        "denizel doğal ürün taraması — OnkoSilico")

    tablo = Path(args.tablo) if args.tablo else \
        config.RESULTS_DIR / "consensus_ranking.csv"
    if not tablo.exists():
        raise FileNotFoundError(
            f"{tablo} yok. Once 'python src/06_consensus_ranking.py' calistir.")

    cikti = Path(args.cikti) if args.cikti else config.SITE_DIR
    cikti.mkdir(parents=True, exist_ok=True)

    C.step("1) Veri ve kosum kunyesi")
    veri = veriyi_oku(tablo)
    kunye = koken_bilgisi()
    C.check("bilesik", veri["n"], ok=veri["n"] > 0)
    C.check("kolon", len(veri["kolonlar"]))
    # Kunyenin bos cikmasi sessiz bir hataydi: ozet anahtarlari yanlis
    # yazildiginda rapor "kayitli degil" diyordu ve kimse fark etmiyordu.
    # Artik uretim sirasinda hangi alanlarin dolduruldugu ekrana basiliyor.
    if kunye.get("redock_rmsd") is not None:
        C.check("redocking RMSD (ozetten)",
                f"{kunye['redock_rmsd']} A -> "
                f"{'GECTI' if kunye.get('redock_gecti') else 'GECMEDI'}",
                ok=bool(kunye.get("redock_gecti")))
    else:
        C.check("redocking RMSD (ozetten)",
                "ATLANDI" if kunye.get("redock_atlandi") else "KAYITLI DEGIL",
                ok=None if kunye.get("redock_atlandi") else False)
    C.check("Vina (ozetten)",
            f"{kunye.get('vina_surum')} / exh {kunye.get('vina_exhaustiveness')}")
    bos_alan = [a for a in ("egitim_verisi", "taranan_molekul",
                            "docking_yapilan") if kunye.get(a) is None]
    C.check("kunye alani eksik", ", ".join(bos_alan) or "yok",
            ok=not bos_alan)
    if bos_alan:
        C.warn("yukaridaki alanlar ilgili asamanin ozet dosyasindan "
               "okunamadi; o asamalari kosmadiysan normaldir, kostuysan "
               "logs/*_summary.json dosyalarina bak")
    C.check("CNN yeniden skorlama",
            "uygulandi" if kunye["gnina_kullanildi"] else
            f"YAPILMADI ({kunye.get('gnina_atlanma_sebebi') or 'sebep kayitli degil'})",
            ok=None)

    # --- Ligand defteri (A31) ---------------------------------------------
    # "Hicbir ligand sessizce dusmez" sozunu URUNDE yerine getiren dosya.
    # Yoksa BURADA uretiliyor; varsa dokunulmuyor. Ne yapildigi her kosumda
    # ekrana basiliyor: sessizce uretmek de sessizce atlamak kadar kotu
    # olurdu, cunku okuyan kisi defterin hangi kosuma ait oldugunu bilemezdi.
    defter_uretildi, defter_notu = defteri_gerekirse_uret()
    C.check("ligand defteri", defter_notu,
            ok=None if defter_uretildi or defter_notu.startswith("zaten")
            else False)
    if defter_notu.startswith("DEGISMEZ BOZUK"):
        C.warn("defter yazildi ama tutarlilik denetimi gecmedi; sayfa bunu "
               "okuyucuya da soyluyor")

    # --- "kendi molekulunu dene" seridi -----------------------------------
    # Sunucusuz ikinci katman: ziyaretci kendi Colab kotasinda kosar.
    colab_baglanti = None
    colab_depo = None
    if args.colab_yok:
        C.check("Colab seridi", "KAPALI (--colab-yok)", ok=None)
    else:
        colab_depo, nereden = colab_depo_coz(args.colab_depo)
        if colab_depo:
            colab_baglanti = colab_baglantisi(colab_depo, args.colab_dal,
                                              args.colab_notebook)
            C.check("Colab seridi", f"{colab_depo} ({nereden})", ok=True)
            yerel_nb = config.PROJECT_ROOT / args.colab_notebook
            kaynak_nb = (Path(__file__).resolve().parent.parent
                         / args.colab_notebook)
            # Butonun isaret ettigi notebook GERCEKTEN var mi? Yoksa buton
            # GitHub'da 404 verir ve bunu ancak ziyaretci gorur.
            C.check("ziyaretci notebook'u",
                    args.colab_notebook if (yerel_nb.exists()
                                            or kaynak_nb.exists())
                    else f"BULUNAMADI ({args.colab_notebook})",
                    ok=yerel_nb.exists() or kaynak_nb.exists())
            if not (yerel_nb.exists() or kaynak_nb.exists()):
                C.warn("serit yayinlanacak ama notebook bu agacta yok; "
                       "depoya eklemeyi unutursan buton 404 verir")
            yazildi = colab_notebook_guncelle(colab_depo)
            if yazildi:
                print(f"    [kolab] notebook deposu guncellendi: {yazildi}")
        else:
            C.check("Colab seridi", "EKLENMEDI (depo adi cozulemedi)", ok=False)
            C.warn("serit icin depo adi gerekiyor: "
                   "python src/07_yayinla.py --colab-depo kullanici/depo "
                   "(ya da GBM_COLAB_DEPO=kullanici/depo). Olu bir baglanti "
                   "yayinlamak yerine serit hic eklenmedi.")
    kunye["colab_baglanti"] = colab_baglanti
    kunye["colab_depo"] = colab_depo

    # --- 2B yapi cizimleri (A61 madde 2) ----------------------------------
    # veri.json'dan ONCE kosuyor: cizilen her satira `cizim` alani ekleniyor
    # ve o alan JSON'a giriyor. Sonuc sayfasi (docs/hesapla.html) cizimleri
    # bu alandan buluyor; dosyalarin kendisi pakette `site/cizimler/`
    # altinda geliyor.
    cizim_n, cizim_notu = cizimleri_uret(cikti, veri, config.SITE_CIZIM_SAYISI)
    C.check("yapı çizimleri", cizim_notu, ok=bool(cizim_n))
    kunye["cizim_sayisi"] = cizim_n

    C.step("2) veri.json")
    # `kart_sayilari`: sitedeki sonuc ekrani kartlarda AYNI sayilari
    # gostersin diye anahtar listesi veriyle birlikte gidiyor. Sayfaya
    # ikinci bir liste yazsaydik (A48) biri degisince iki taraf sessizce
    # ayrisirdi. Basliklar ve ondalik yine `kolonlar` icinde.
    paket = {"kunye": kunye, "kart_sayilari": list(KART_SAYILARI), **veri}
    # allow_nan=False: NaN sizarsa SESSIZCE gecersiz JSON uretmek yerine
    # burada patlasin (tarayicida JSON.parse hatasi olarak gormek beterdi).
    gomulu = json.dumps(paket, ensure_ascii=False, allow_nan=False)
    with open(cikti / "veri.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(gomulu)
    C.check("veri.json", f"{len((cikti / 'veri.json').read_bytes())/1000:.1f} kB")

    C.step("3) index.html")
    # Yöntem satırları ve künye değerleri HTML gövdesine giriyor -> kaçırılır.
    yontem = "".join(
        f'<li class="sinir">{_kacir(s)}</li>' if s.startswith(("SINIR", "!!"))
        else f"<li>{_kacir(s)}</li>"
        for s in yontem_metni(kunye))
    basliklar = "".join(
        f'<th data-anahtar="{_kacir(k["anahtar"])}" '
        f'title="{_kacir(k["anahtar"])}">{_kacir(k["baslik"])}</th>'
        for k in veri["kolonlar"])
    # "Tarih" diye yazsaydik okuyan kisi KOSUM tarihi sanardi: bu deger
    # sayfanin URETILDIGI an (asama 7 kosarken alindi).
    altbaslik = (f"{veri['n']} bileşik · {kunye['hedef']} · "
                 f"sayfa üretimi {kunye['tarih']}")

    ortak_dosyalari_kopyala(cikti)
    poz_html, poz_betik = poz_blogu(cikti, config.DOCKING_DIR.parent)

    # A62: BOS SEKME OLMAZ. Bir bolum uretilemediyse sekme yine duruyor
    # ama icinde SEBEBI yaziyor. Bos bir sekme "burada hicbir sey yok"
    # degil, "arac bozuk" diye okunur (kusur 35 ailesi).
    def _yoksa(parca: str, sebep: str) -> str:
        return parca if parca.strip() else f'<p class="not">{sebep}</p>'

    kartlar = _yoksa(kart_blogu(veri, kunye),
                     "Bu koşumda yapı çizimi yok: ya çizimler bu özellik "
                     "gelmeden önce üretildi, ya da çizim kütüphanesi "
                     "molekülleri çizemedi. Hangi adayın çizimi neden yok, "
                     "o adayın kendi kartında/satırında yazıyor.")
    figurler = _yoksa(figur_blogu(cikti, config.FIG_DIR),
                      "Bu koşumda aşama grafiği yok: "
                      f"<code>{_kacir(str(config.FIG_DIR))}</code> klasörü "
                      "boş ya da hiç yok. Grafikler koşum sırasında "
                      "üretilir; sonradan üretilemez.")
    sayfa = (SAYFA
             .replace("__GRUP__", _kacir(str(kunye.get("hedef_anahtari")
                                             or "sonuc")))
             .replace("__AYAR_SERIDI__", ayar_seridi(kunye))
             .replace("__OZET_KART__", ozet_blogu())
             .replace("__CIZIMLER__", kartlar)
             .replace("__FIGURLER__", figurler)
             .replace("__POZLAR__", poz_html)
             .replace("__POZ_BETIK__", poz_betik)
             .replace("__KOLAB__", colab_blogu(colab_baglanti))
             .replace("__BASLIK__", _kacir(baslik))
             .replace("__ALTBASLIK__", _kacir(altbaslik))
             .replace("__KUNYE__", kunye_blogu(kunye))
             .replace("__YONTEM__", yontem)
             # A70: ek kosumdan sonra ANA KOSUMUN siralamasi. Dosya yoksa
             # bos dize -- normal kosumda boyle bir bolum cikmiyor.
             .replace("__ONCEKI_SIRALAMA__", onceki_siralama_blogu())
             .replace("__BASLIKLAR__", basliklar)
             .replace("__SUZGECLER__", suzgec_blogu(veri))
             .replace("__DEFTER__", defter_blogu(kunye, defter_notu))
             .replace("__TARIH__", _kacir(kunye["tarih"]))
             # </script> gomulu JSON icinde gecerse HTML ayristiricisi
             # script'i ERKEN kapatir ve sayfa bozulur.
             .replace("__VERI__", gomulu.replace("</", "<\\/")))
    # SATIR SONU: newline="\n" ACIKCA veriliyor. `write_text` platformun
    # varsayilanini yazar; Windows'ta ayni kod CRLF uretiyordu. Uretilen
    # site dosyasi HANGI MAKINEDE kosuldugundan BAGIMSIZ ayni olmali,
    # yoksa `docs/` depoya girdigi icin tek commit butun satirlari
    # degismis gosterir (kusur 15'in ayni ailesi; 18 Aralik 2026'da bes
    # hedefin sitesi Windows'ta yeniden uretilince tam bu oldu ve
    # tests/satir_sonu_denetimi.py yakaladi).
    # A72: Turkce bloklara dil anahtari (`src/sayfa_dili.py`). Anahtar
    # metinden turuyor, yani sayilari farkli bir koşumun sayfasi da
    # ayni ceviriyi buluyor.
    import sayfa_dili as SD
    sayfa = SD.anahtarla_guvenli(sayfa)
    with open(cikti / "index.html", "w", encoding="utf-8", newline="\n") as f:
        f.write(sayfa)
    C.check("index.html", f"{len(sayfa)/1000:.1f} kB")

    # .nojekyll: GitHub Pages varsayilan olarak Jekyll'den geciriyor ve
    # alt cizgiyle baslayan dosyalari YAYINLAMIYOR. Su anki cikti iki
    # dosya oldugu icin sorun cikarmiyor ama ileride bir varlik eklenirse
    # sessizce kaybolurdu. Bos dosya, maliyeti yok.
    (cikti / ".nojekyll").write_text("", encoding="utf-8")
    C.check(".nojekyll", "yazildi (Jekyll islemesi kapali)")

    alan_adi = (args.alan_adi or config.ortam_oku("ALAN_ADI") or "").strip()
    if alan_adi:
        temiz, hata = _alan_adi_dogrula(alan_adi)
        if hata:
            # GECERSIZ ALAN ADI SESSIZ KALMAMALI: bozuk bir CNAME dosyasi
            # Pages'i yayindan dusurur ve sebebi hicbir yerde gorunmez.
            C.check("CNAME", f"YAZILMADI -- {hata}", ok=False)
        else:
            (cikti / "CNAME").write_text(temiz + "\n", encoding="utf-8")
            C.check("CNAME", f"{temiz} (GitHub Pages ozel alan adi)")

    C.write_summary(STAGE, {"output_dir": str(cikti), "n_compounds": veri["n"],
                            "gnina_used": kunye["gnina_kullanildi"],
                            "hedef": config.HEDEF.anahtar,
                            "baslik": baslik,
                            "colab_repo": colab_depo,
                            "colab_url": colab_baglanti,
                            # A31: defterin bu kosumda ne oldugu kayda gecer.
                            "ligand_defteri_uretildi": defter_uretildi,
                            "ligand_defteri_notu": defter_notu,
                            "cizim_sayisi": cizim_n,
                            "cizim_notu": cizim_notu,
                            "provenance": kunye})
    C.banner("ASAMA 7 TAMAM")
    print(f"  Klasor : {cikti}")
    print(f"  Ac     : {cikti / 'index.html'}  (cift tikla, sunucu gerekmez)")
    if colab_baglanti:
        print(f"  Colab  : {colab_baglanti}")
    print("\n  GitHub Pages'e koymak icin (ayrintisi: YAYINLA.md):")
    print("    1) Bu klasorun icerigini bir depoya koy (ornek: docs/)")
    print("    2) Settings -> Pages -> Deploy from branch -> /docs")
    print("    3) Birkac dakika sonra yayinda; trafik siniri yok.")
    if alan_adi and (cikti / "CNAME").exists():
        print(f"    + CNAME yazildi ({alan_adi}). Pages'te 'Custom domain'")
        print("      alanina AYNI adi gir ve 'Enforce HTTPS'i isaretle.")
        print("      DNS tarafi: ayrintisi YAYINLA.md -> 'Ozel alan adi'.")
    else:
        print("    + Ozel alan adi icin: --alan-adi ornek.com "
              "(ayrintisi YAYINLA.md)")
    if not colab_baglanti and not args.colab_yok:
        print("    4) 'Kendi molekulunu dene' seridi icin depo adini ver:")
        print("       python src/07_yayinla.py --colab-depo kullanici/depo")
    print("\n  Atif alabilen surum icin: zenodo.org'a ayni klasoru yukle, DOI al.")


if __name__ == "__main__":
    main()
