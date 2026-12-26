#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sifreli is kuyrugunun ISCISI — kullanicinin kendi Colab'inda kosar (A43).

NE YAPIYOR
----------
Sitedeki `hesapla.html` sayfasi, kullanicinin molekullerini TARAYICIDA
sifreleyip sunucuya birakir ve ekranda bir "eslestirme dizesi" gosterir:

    ABCD-EFGH-JKMN.9QRS-TVWX-...          (KOD . ANAHTAR)

Kullanici bu dizeyi kendi Colab defterine yapistirir; bu betik o dizeyle
isini bulur, icerigi ACAR, boru hattini kosturur ve sonucu YINE SIFRELI
olarak geri birakir. Sayfa sonucu kendi tarayicisinda cozer.

Yani: hesaplama kullanicinin kendi Colab kotasindan gider, sunucu yalnizca
sifreli baytlari tasir, sunucuyu isleten kisi (Arat dahil) icerigi okuyamaz.

GUVENLIK ILKESI — ISLE KOD GELMEZ, YALNIZCA VERI
------------------------------------------------
Bu betigin en onemli kurali budur. Sunucudan inen sey bir molekul listesi
ve birkac ayardir; KOMUT, BETIK, DOSYA YOLU ya da PAKET ADI DEGILDIR.
Kod her zaman GitHub'daki depodan gelir (defter depoyu klonlar).

Bu yuzden girdinin her alani izin listesine karsi denetlenir:
  * `hedef` KATALOGDA olmalidir -- yalnizca `src/hedefler.py` icindeki
    anahtarlar kabul edilir. `--hedef hedefim.json` gibi bir DOSYA YOLU ya
    da `CHEMBL279/4ASD` gibi kisa bicim KABUL EDILMEZ: ikisi de iscinin
    disaridan gelen bir adresi okumasi demek olurdu.
  * `ligandlar[].smiles` RDKit ile GERCEKTEN okunur.
  * `ligandlar[].ad` dosya adina girdigi icin temizlenir.
  * `yan_hedefler` yine yalnizca katalog anahtarlari olabilir.
Denetimden gecemeyen hicbir sey SESSIZCE DUSMEZ: nedeni `ozet.uyarilar`
icine yazilir ve sayfada gorunur.

IPTAL
-----
Kullanici sayfadan "Iptal et" diyebilir. Isci her asamanin BASINDA ve
asama kosarken de birkac saniyede bir sunucuya sorar; iptal edilmis bir isi
DIRILTMEZ (sunucu da buna izin vermez).

KULLANIM
--------
    python src/is_isci.py --eslestirme "KOD.ANAHTAR"

Secenekler icin: `python src/is_isci.py --yardim`. Colab defteri:
`notebooks/BASLA.ipynb` (A56'dan beri siteden acilan defter BUDUR).
Bicim: `sunucu/IS_BICIMI.md`.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SRC = Path(__file__).resolve().parent
KAYNAK_KOK = SRC.parent
sys.path.insert(0, str(SRC))

import is_sifre as SIFRE  # noqa: E402

# KUSUR 41 (21 Aralik 2026) tekrar etmesin diye: Cloudflare, Python'un
# varsayilan kimligini (`Python-urllib/3.x`) bot sayip 403 Forbidden
# donduruyor. Bu AYNI Worker'da olculmustu ve `src/sunucu_istemci.py` o gun
# duzeltilmisti; ama BU betik (A43'un iscisi) sonradan yazildi ve kendi
# isteklerine kimlik KOYMUYORDU, yani dagitimdan sonra ilk istekte 403 alip
# isi hic bulamayabilirdi (A58 madde 2).
#
# Kimlik IKINCI BIR YERE YAZILMIYOR, eski istemciden okunuyor: ayni deger
# iki dosyada ayri dursaydi biri degisip oteki unutulurdu (A48'in dersi).
# Iceride yalnizca PROJE ADI var; kullanicinin adi, e-postasi ya da baska
# kisisel bilgisi bu baslikta YOKTUR ve olmayacak.
from sunucu_istemci import ISTEMCI_KIMLIGI  # noqa: E402
# A69: kullanicinin test secimi (kapi, ADMET uc noktalari, ilac benzerligi
# etiketleri). Dogrulama BURADA YAZILMIYOR: `testler.dogrula` sayfa, isci ve
# asama 2 icin TEK kaynak. Ikinci bir dogrulama yazilsaydi biri otekinin
# kabul ettigini reddederdi.
import testler as T
import adim_araligi as AA
import ek_kosum as EK  # noqa: E402

VARSAYILAN_SUNUCU = "https://onkosilico-devam.onkosilico.workers.dev"

# Sunucudaki tavanlarla AYNI olmak zorunda (sunucu/src/is.js). Buradaki sayi
# buyuk olsaydi isci sunucunun reddedecegi bir sonucu saatlerce hazirlar,
# sonra yukleyemezdi; kucuk olsaydi yukleyebilecegi seyi gondermezdi.
OZET_TAVANI = 1 * 1000 * 1000            # 1 MB  (sifreli)
SONUC_TAVANI = 90 * 1024 * 1024          # 90 MiB (sifreli)
EN_COK_MOLEKUL = 1000                    # girdi bicimi tavani
# Ilerleme metni base64 olarak en fazla 4096 karakter olabiliyor. Base64
# 3 bayti 4 karaktere cevirir, ustune 29 bayt sifreleme eki var:
#   4096 karakter -> 3072 bayt -> 3072 - 29 = 3043 bayt duz metin
# Pay birakiyoruz; mesaj uzunsa KIRPILIR (yukleme hic gitmemesindense
# kirpilmis bir mesaj iyidir).
ILERLEME_DUZ_TAVANI = 2800

# Konsensus Z-skoru GORELI bir olcudur: molekullerin birbirine gore durumunu
# soyler. Uc molekulle hesaplanan bir Z-skoru sayi uretir ama bir sey
# anlatmaz. `KENDI_MOLEKULUNU_DENE.ipynb` de ayni sayiyi kullaniyor.
EN_AZ_MOLEKUL = 5

# Sayfanin gosterecegi tablonun kolonlari. HEPSINI gondermiyoruz: konsensus
# tablosunda 50'den fazla kolon var ve sayfa basligi ilk satirdan uretiyor.
OZET_KOLONLARI = [
    "consensus_rank", "ligand_id", "source_name", "consensus_z",
    "aktivite_tahmini", "vina_affinity", "gnina_CNNscore", "bbb_prob",
    "pass_mode", "key_residue_hits", "yan_hedef_durum", "durum",
]

# Asamalar: (numara, betik, ad, yuzde). Yuzde, asama BASLARKEN gosterilir.
# Sayilar olculen surelerin kaba orani (yerlestirme acik ara en uzun adim).
ASAMALAR = [
    (0, "00_setup.py", "kurulum (paketler, AutoDock Vina)", 2),
    (1, "01_data_prep.py", "veri hazirligi (ChEMBL egitim verisi + molekullerin)", 12),
    (2, "02_bbb_admet.py", "on eleme kapisi ve ADMET tanimlayicilari", 28),
    # A70: "D-MPNN" yaziyordu ve YANLISTI -- bes yayin kosumunun besi de
    # Random Forest ile kosmustu; Arat'in karari da "D-MPNN olmasin".
    # Bu ad sayfanin "teknik" alanina da buradan gidiyor.
    (3, "03_dl_screening.py", "makine ogrenmesi siralamasi (Random Forest)", 45),
    (4, "04_docking.py", "redocking dogrulamasi + yerlestirme (EN UZUN ADIM)", 55),
    (5, "05_rescoring.py", "PLIP etkilesim analizi (+ GPU varsa CNN)", 82),
    (6, "06_consensus_ranking.py", "konsensus siralama", 90),
    (7, "07_yayinla.py", "sonuc sayfasi", 95),
]


# ---------------------------------------------------------------------------
# Sunucu istemcisi
# ---------------------------------------------------------------------------

class SunucuHatasi(Exception):
    """Sunucunun verdigi hata. `durum` HTTP kodu, `mesaj` Turkce metin."""

    def __init__(self, mesaj: str, durum: int = 0, ek: Optional[dict] = None):
        super().__init__(mesaj)
        self.mesaj = mesaj
        self.durum = durum
        self.ek = ek or {}


class Sunucu:
    """`/v1/is/<kod>/...` uclarini konusan ince bir istemci (yalniz stdlib).

    NEDEN `requests` DEGIL: Colab'da kurulu gelir ama bu betik kurulumdan
    ONCE de (asama 0'dan once) sunucuyla konusuyor. Standart kutuphane her
    zaman var.
    """

    def __init__(self, adres: str, kod: str, isci_tok: str, zaman_asimi: int = 60):
        self.adres = adres.rstrip("/")
        self.kod = kod
        self.isci_tok = isci_tok
        self.zaman_asimi = zaman_asimi

    def _cagir(self, yol: str, metot: str = "GET", govde: Optional[bytes] = None,
               icerik_turu: Optional[str] = None) -> Tuple[int, bytes]:
        istek = urllib.request.Request(
            f"{self.adres}/v1/is/{self.kod}{yol}", data=govde, method=metot)
        # Kimlik HER istege gidiyor (yoklama, girdi okuma, blob yazma...):
        # Cloudflare 403'u yola gore degil, isteyene gore veriyor.
        istek.add_header("user-agent", ISTEMCI_KIMLIGI)
        istek.add_header("x-onko-anahtar", self.isci_tok)
        if icerik_turu:
            istek.add_header("content-type", icerik_turu)
        if govde is not None:
            # content-length ZORUNLU (sunucu/src/is.js): govde bellege
            # okunmadan tavan denetlensin ve R2'ye akitilabilsin diye.
            # urllib bunu kendisi koyuyor; yine de acikca yaziyoruz ki
            # bir gun degisirse sessizce 411 almayalim.
            istek.add_header("content-length", str(len(govde)))
        try:
            with urllib.request.urlopen(istek, timeout=self.zaman_asimi) as y:
                return y.status, y.read()
        except urllib.error.HTTPError as e:
            ham = e.read()
            try:
                g = json.loads(ham.decode("utf-8"))
            except Exception:  # noqa: BLE001
                g = {}
            raise SunucuHatasi(g.get("hata") or f"Sunucu hatasi ({e.code}).",
                               e.code, g) from e
        except urllib.error.URLError as e:
            raise SunucuHatasi(f"Sunucuya ulasilamadi: {e.reason}", 0) from e

    def _json(self, yol: str, metot: str = "GET", nesne: Any = None) -> dict:
        govde = None if nesne is None else json.dumps(nesne).encode("utf-8")
        _, ham = self._cagir(yol, metot, govde,
                             "application/json" if govde else None)
        return json.loads(ham.decode("utf-8")) if ham else {}

    def yoklama(self) -> dict:
        """"Buradayim" de, isin durumunu ogren.

        429 (cok sik yokluyorsun) HATA DEGILDIR: sunucunun istek butcesini
        koruyan freni. Soylendigi kadar bekleyip yeniden deniyoruz.
        """
        for _ in range(5):
            try:
                return self._json("/yoklama", "POST")
            except SunucuHatasi as e:
                if e.durum != 429:
                    raise
                bekle = float(e.ek.get("yeniden_dene_sn") or 5) + 0.5
                time.sleep(min(bekle, 30))
        raise SunucuHatasi("Sunucu surekli 'cok sik yokluyorsun' diyor.", 429)

    def blob_oku(self, ad: str) -> bytes:
        """`girdi`/`ara` blob'unu oku (SIFRELI baytlar; cozmek cagirana ait)."""
        _, ham = self._cagir(f"/{ad}")
        return ham

    def girdi_oku(self) -> bytes:
        return self.blob_oku("girdi")

    def blob_yaz(self, ad: str, bayt: bytes) -> dict:
        """`ozet`/`sonuc`/`ara` blob'unu yaz (zaten SIFRELENMIS baytlar)."""
        _, ham = self._cagir(f"/{ad}", "PUT", bayt, "application/octet-stream")
        return json.loads(ham.decode("utf-8")) if ham else {}

    def ilerleme_yaz(self, durum: Optional[str] = None,
                     ilerleme_b64: Optional[str] = None) -> dict:
        g: Dict[str, Any] = {}
        if durum is not None:
            g["durum"] = durum
        if ilerleme_b64 is not None:
            g["ilerleme"] = ilerleme_b64
        return self._json("/ilerleme", "PUT", g)


# ---------------------------------------------------------------------------
# Girdi dogrulamasi — SAF fonksiyonlar (ag yok, dosya yok; testten cagrilir)
# ---------------------------------------------------------------------------

_AD_TEMIZ = re.compile(r"[^A-Za-z0-9_.+-]")
# SMILES'ta gecebilecek karakterler. Sayfadakiyle (docs/hesapla.js) ayni
# kume; asil denetim yine de RDKit'tir, bu yalnizca ucuz bir on elemedir.
_SMILES_KARAKTER = re.compile(r"^[A-Za-z0-9@+\-\[\]()\\/=#$%.:*]+$")


def ad_temizle(ham: Any, sira: int, kullanilan: set) -> str:
    """Ligand adini dosya adina girebilecek bicime getir ve BENZERSIZ yap.

    Ad `.smi` dosyasina yazilir; o bicim SMILES ile adi BOSLUKLA ayirir,
    yani adda bosluk olamaz. Ad ayrica dosya/klasor adlarina giriyor (poz
    dosyalari), bu yuzden `/`, `\\`, `..` gibi parcalar temizlenir -- yoksa
    girdi, iscinin BASKA bir yere dosya yazmasini soyleyebilirdi.
    """
    ad = _AD_TEMIZ.sub("_", str(ham or "").strip())[:64].strip("._")
    if not ad:
        ad = f"molekul_{sira}"
    temel, n = ad, 2
    while ad.lower() in kullanilan:
        ad = f"{temel}_{n}"
        n += 1
    kullanilan.add(ad.lower())
    return ad


def smiles_okunuyor_mu(smiles: str) -> bool:
    """RDKit bu SMILES'i gercekten bir molekul olarak okuyor mu?

    RDKit KURULU OLMALI. Kurulu degilse (asama 0 kosmadan once olabilir)
    cagiran taraf `rdkit_var_mi()` ile bakar ve denetimi asama 0'dan SONRA
    yeniden yapar -- 'gecerli' diye VARSAYMAZ (bkz. `isi_kostur`).
    """
    from rdkit import Chem, RDLogger  # noqa: PLC0415
    RDLogger.DisableLog("rdApp.*")
    return Chem.MolFromSmiles(smiles) is not None


def rdkit_var_mi() -> bool:
    try:
        import rdkit  # noqa: F401,PLC0415
        return True
    except Exception:  # noqa: BLE001
        return False


# Ozel hedef tanimindan ALINAN alanlar. IZIN LISTESI: burada olmayan bir
# alan sessizce gecmez, "taninmadi" diye uyariya yazilir. Liste
# `hedefler.formdan()`in imzasiyla birebir; oraya bir alan eklenirse burasi
# da guncellenmeli (ikisi ayrisirsa alan sessizce yok sayilir).
OZEL_HEDEF_ALANLARI = (
    "ad", "chembl_id", "pdb_id", "gen", "tam_ad", "cns",
    "kontrol_smiles", "kontrol_adi", "kontrol_chembl",
    "ligand_resname", "zincir", "gbm_rolu", "gbm_kaynak",
)
# Metin alanlari icin ust sinir. Bu metinler rapora ve ekrana giriyor;
# sinirsiz birakmak, ozeti sunucunun 1 MB tavanina dayandirabilirdi.
OZEL_METIN_TAVANI = 400


def ozel_hedefi_dogrula(ham: Any, beklenen_anahtar: str,
                        uyarilar: List[str],
                        rdkit_ile: bool = True) -> Dict[str, Any]:
    """Kullanicinin kendi hedef tanimini denetle (A57 madde 6 / A27).

    Dogrulamayi BURASI YAPMIYOR: `hedefler.formdan()` yapiyor, yani komut
    satirindaki `--hedef hedefim.json` yolunun kullandigi AYNI dogrulama.
    Burada yapilan tek sey, gelen JSON'u o fonksiyonun bekledigi bicime
    IZIN LISTESIYLE cevirmek. Ayri bir dogrulama yazsaydik iki yol farkli
    seyleri kabul ederdi.
    """
    if not isinstance(ham, dict):
        raise ValueError("'ozel_hedef' bir JSON nesnesi degil.")

    taninmayan = [k for k in ham if k not in OZEL_HEDEF_ALANLARI]
    if taninmayan:
        # Sessizce atmiyoruz: kullanici bir alan yazip etkisini gormezse
        # sebebini arayamaz.
        uyarilar.append(
            "Ozel hedef taniminda taninmayan alan(lar) yok sayildi: "
            + ", ".join(sorted(taninmayan)[:8]) + ".")

    alanlar: Dict[str, Any] = {}
    for k in OZEL_HEDEF_ALANLARI:
        d = ham.get(k)
        if k == "cns":
            if d is not None and not isinstance(d, bool):
                raise ValueError(
                    "'cns' yalnizca true/false olabilir (kan-beyin bariyeri "
                    "kapisi uygulansin mi).")
            alanlar[k] = bool(d)
            continue
        if d is None:
            alanlar[k] = ""
            continue
        if not isinstance(d, str):
            raise ValueError(f"Ozel hedefte '{k}' metin olmali.")
        if len(d) > OZEL_METIN_TAVANI:
            raise ValueError(
                f"Ozel hedefte '{k}' cok uzun ({len(d)} karakter; "
                f"ust sinir {OZEL_METIN_TAVANI}).")
        alanlar[k] = d.strip()

    # Referans ilacin SMILES'i de GERCEKTEN okunuyor -- ligandlarla ayni
    # ozen. Okunmayan bir yapiyla uretilen "referans esigi" sessiz bir
    # yalan olurdu.
    ks = alanlar.get("kontrol_smiles") or ""
    if ks:
        if len(ks) > 500 or not _SMILES_KARAKTER.match(ks):
            raise ValueError(
                "Referans ilacin SMILES'i bicim olarak gecersiz "
                "(karakter ya da uzunluk).")
        if rdkit_ile and not smiles_okunuyor_mu(ks):
            raise ValueError(
                "Referans ilacin SMILES'ini RDKit molekul olarak OKUYAMADI.")

    try:
        import hedefler as H  # noqa: PLC0415
        h = H.formdan(
            anahtar=beklenen_anahtar,
            **{k: (alanlar[k] or None)
               if k in ("kontrol_smiles", "kontrol_adi", "kontrol_chembl",
                        "ligand_resname", "zincir") else alanlar[k]
               for k in OZEL_HEDEF_ALANLARI})
    except Exception as e:  # noqa: BLE001
        # `HedefHatasi` zaten Turkce ve anlasilir; oldugu gibi gecsin.
        raise ValueError(f"Ozel hedef tanimi gecersiz: {e}") from None

    uyarilar.append(
        f"Bu kosum KATALOGDA OLMAYAN bir hedefte yapiliyor: {h.ad} "
        f"({h.chembl_id}, PDB {h.pdb_id}). Katalogdaki hedeflerin "
        "yerlestirme protokolu redocking ile dogrulanmistir; bu hedefinki "
        "DOGRULANMADI. Asama 4 redocking denetimini gecemezse kosum "
        "DURUR -- dogrulanmamis bir protokolden skor uretilmez.")
    if not (alanlar.get("gbm_rolu") or ""):
        uyarilar.append(
            "Bu hedefin glioblastomadaki rolu icin kaynakli bir gerekce "
            "girilmedi; rapor bunu boyle yaziyor.")
    return h.to_dict()


def girdiyi_dogrula(girdi: Any, katalog_anahtarlari, yan_varsayilan=(),
                    rdkit_ile: bool = True) -> Dict[str, Any]:
    """Sunucudan inen duz girdiyi IZIN LISTESINE karsi denetler.

    Geri doner: {hedef, ligandlar, yan_hedefler, uyarilar, dusen}
    Hata atar (ValueError) yalnizca isin HIC kosturulamayacagi durumlarda:
    bicim bozuk, hedef katalogda yok, gecerli molekul kalmadi.

    `dusen`: denetimden gecemeyen ligandlar, NEDENIYLE birlikte. Bunlar
    sessizce atilmaz; `uyarilar` icine de yazilir ve sayfada gorunur.
    """
    uyarilar: List[str] = []
    if not isinstance(girdi, dict):
        raise ValueError("Girdi bir JSON nesnesi degil.")
    surum = girdi.get("surum")
    if surum != 1:
        raise ValueError(
            f"Girdi surumu {surum!r}; bu isci yalnizca surum 1 okuyor. "
            "Depoyu guncelle (defteri yeniden calistir).")

    # --- hedef: katalog anahtari YA DA dogrulanmis OZEL HEDEF -------------
    #
    # SINIR DEGISMEDI: isle hala KOD degil VERI geliyor. `hedef` alani bir
    # dosya yolu ya da `CHEMBL279/4ASD` kisa bicimi OLAMAZ -- ikisi de
    # iscinin disaridan gelen bir ADRESI okumasi demek olurdu.
    #
    # Kendi hedefini eklemek (A57 madde 6 / A27) bunu DELMIYOR: kullanici
    # bir yol ya da dosya gondermiyor, yalnizca KIMLIK ve METIN alanlari
    # gonderiyor (ChEMBL kimligi, PDB kimligi, gen simgesi, kisa ad...).
    # Bunlar `hedefler.formdan()` ile dogrulaniyor -- komut satirindaki
    # `--hedef hedefim.json` yolunun kullandigi AYNI dogrulama
    # (`Hedef.dogrula`): ChEMBL `^CHEMBL\d+$`, PDB 4 karakter, zincir tek
    # karakter, HET kodu 1-3 karakter. Adresi kullanici degil, iscinin
    # KENDI kodu kuruyor (ChEMBL ve RCSB adres kaliplari `src/common.py`'de
    # sabit). Dogrulanan tanimi isci kendi calisma klasorune kendisi
    # yaziyor; disaridan dosya almiyor.
    hedef = girdi.get("hedef")
    ozel = girdi.get("ozel_hedef")
    ozel_hedef = None
    if not isinstance(hedef, str) or not hedef:
        raise ValueError("Girdide 'hedef' yok ya da metin degil.")
    if hedef not in set(katalog_anahtarlari):
        if ozel is None:
            raise ValueError(
                f"Hedef {hedef!r} katalogda yok. Isci yalnizca katalogdaki "
                "anahtarlari ya da dogrulanmis bir 'ozel_hedef' tanimini "
                "kabul eder (dosya yolu ya da CHEMBL/PDB kisa bicimi "
                "KABUL EDILMEZ: isle kod degil veri gelir). "
                f"Katalog: {', '.join(sorted(katalog_anahtarlari))}")
        ozel_hedef = ozel_hedefi_dogrula(ozel, hedef, uyarilar,
                                         rdkit_ile=rdkit_ile)
    elif ozel is not None:
        # Hem katalog anahtari hem ozel tanim: hangisi gecerli belli degil.
        # Sessizce birini secmek yanlis bir kosum uretirdi.
        raise ValueError(
            f"Hem katalog hedefi ({hedef!r}) hem de 'ozel_hedef' gonderildi. "
            "Ikisinden yalnizca biri olmali.")

    # --- ligandlar ---------------------------------------------------------
    ham_ligandlar = girdi.get("ligandlar")
    if not isinstance(ham_ligandlar, list) or not ham_ligandlar:
        raise ValueError("Girdide molekul listesi ('ligandlar') yok ya da bos.")
    if len(ham_ligandlar) > EN_COK_MOLEKUL:
        raise ValueError(
            f"{len(ham_ligandlar)} molekul geldi; ust sinir {EN_COK_MOLEKUL}.")

    ligandlar: List[Dict[str, str]] = []
    dusen: List[Dict[str, str]] = []
    kullanilan: set = set()
    for i, ham in enumerate(ham_ligandlar, start=1):
        if not isinstance(ham, dict):
            dusen.append({"ad": f"satir_{i}", "smiles": "",
                          "sebep": "kayit bir nesne degil"})
            continue
        smiles = str(ham.get("smiles") or "").strip()
        ad = ad_temizle(ham.get("ad"), i, kullanilan)
        if not smiles:
            dusen.append({"ad": ad, "smiles": "", "sebep": "SMILES bos"})
            continue
        if len(smiles) > 500 or not _SMILES_KARAKTER.match(smiles):
            dusen.append({"ad": ad, "smiles": smiles[:80],
                          "sebep": "SMILES bicimi gecersiz (karakter ya da uzunluk)"})
            continue
        if rdkit_ile and not smiles_okunuyor_mu(smiles):
            dusen.append({"ad": ad, "smiles": smiles[:80],
                          "sebep": "RDKit bu SMILES'i molekul olarak OKUYAMADI"})
            continue
        ligandlar.append({"ad": ad, "smiles": smiles})

    for d in dusen:
        uyarilar.append(f"'{d['ad']}' alinmadi: {d['sebep']}.")
    if not ligandlar:
        raise ValueError(
            "Gecerli molekul kalmadi; kosturulacak bir sey yok. "
            + (" ".join(uyarilar) if uyarilar else ""))
    if len(ligandlar) < EN_AZ_MOLEKUL:
        uyarilar.append(
            f"Yalnizca {len(ligandlar)} gecerli molekul var. Konsensus skoru bir "
            f"Z-skorudur, yani molekullerin BIRBIRINE gore durumunu olcer; "
            f"{EN_AZ_MOLEKUL}'ten az molekulle hesaplanan Z-skoru sayi uretir "
            "ama bir sey anlatmaz. Sirlamayi buna gore oku.")

    # --- yan hedefler ------------------------------------------------------
    ham_yan = girdi.get("yan_hedefler", None)
    yan: Optional[List[str]]
    if ham_yan is None:
        yan = None
        uyarilar.append(
            "Yan hedef taramasi icin secim yapilmadi; projenin varsayilani "
            f"({', '.join(yan_varsayilan) or 'yok'}) isliyor. Isaret ancak o "
            "hedeflerin TAMAMLANMIS bir kosumu varsa cikar; bu Colab'da "
            "yoksa yan hedef kolonu HIC olusmaz (uydurma bir 'temiz' raporu "
            "uretilmez).")
    elif isinstance(ham_yan, list):
        yan = []
        for h in ham_yan:
            if isinstance(h, str) and h in set(katalog_anahtarlari) and h != hedef:
                if h not in yan:
                    yan.append(h)
            else:
                uyarilar.append(
                    f"Yan hedef {h!r} alinmadi: katalogda yok ya da ana hedefin "
                    "kendisi (molekulun kendi hedefine baglanmasi 'yan etki' "
                    "degildir).")
        if yan:
            # A71 (25 Aralik 2026): secimini yapan kullanici bu dalda
            # HICBIR uyari duymuyordu. Artik isci yan hedeflere DOGRUDAN
            # yerlestirme kosturuyor (A21/a), yani tarama gercek bir olcum;
            # cumleler yine capraz_hedef'ten geliyor (tek kaynak) ama artik
            # "dogrudan yol" kumesinden.
            try:
                import capraz_hedef as _CH  # noqa: PLC0415
                uyarilar.append(
                    "SECTIGIN YAN HEDEFLER (" + ", ".join(yan) + ") icin: "
                    + " ".join(_CH.yan_hedef_durust_notlar(dogrudan=True)))
            except Exception as _exc:  # noqa: BLE001
                # Uyariyi yazamadiysak SESSIZ KALMIYORUZ: eksikligi soyluyoruz.
                uyarilar.append(
                    "Yan hedef taramasinin sinirlari yazilamadi "
                    f"({type(_exc).__name__}); DUZELTILECEKLER.md A71'e bak.")
        if not yan and not ham_yan:
            uyarilar.append(
                "YAN HEDEF TARAMASI KAPALI (kullanici istemedi). Bu 'yan etkisi "
                "yok' DEMEK DEGILDIR: yan etkilere hic BAKILMADI.")
        elif not yan:
            uyarilar.append(
                "Istenen yan hedeflerin hicbiri alinamadi; yan hedef taramasi "
                "YAPILMAYACAK. Bu 'yan etkisi yok' demek degildir.")
    else:
        raise ValueError(
            "'yan_hedefler' ya yok (null), ya bos liste, ya da katalog "
            f"anahtarlarindan olusan bir liste olmali; {type(ham_yan).__name__} geldi.")

    # --- derinlik (A57) ----------------------------------------------------
    # Sayfa artik "hizli (kisa prova)" ya da "tam kosum" diyor. Alan YOKSA
    # None doner ve isci kendi varsayilanini (defterdeki kutu) kullanir:
    # boylece bu alani bilmeyen eski bir sayfadan gelen is de kosar.
    # Izin listesi kati: yalnizca true/false/yok. Bir dize ya da sayi
    # gelirse SESSIZCE "hizli" sayilmaz -- reddedilir ve yazilir.
    ham_hizli = girdi.get("hizli_mod", None)
    if ham_hizli is None:
        hizli_mod = None
    elif isinstance(ham_hizli, bool):
        hizli_mod = ham_hizli
    else:
        hizli_mod = None
        uyarilar.append(
            f"'hizli_mod' alani {type(ham_hizli).__name__} geldi; yalnizca "
            "true/false kabul ediliyor. Yok sayildi: derinlik defterdeki "
            "kutudan okunacak.")

    # --- EK KOSUM (A70) ----------------------------------------------------
    # Alan ISTEGE BAGLI: yoksa normal kosum. VARSA eksik olamaz -- eksik bir
    # ek kosum istegi sessizce normal kosuma cevrilmiyor, reddediliyor:
    # kullanici CNN istedi, CNN'siz bir sonuc "istedigi sey" degil.
    ek = EK.dogrula(girdi.get("ek_kosum"), uyarilar)

    # --- hangi asamalar kosacak (A68) -------------------------------------
    # Alan ISTEGE BAGLI: yoksa bugunku davranis (asama 1'den -- devam
    # paketi varsa kaldigi yerden -- 7'ye). `testler` ile ayni kalip:
    # bicimi bozuk bir alan isi DUSURMUYOR, kendi kendini dusuruyor ve
    # sebebi yaziliyor. Sadece alanin TURU yanlissa (nesne degilse) is
    # reddediliyor, cunku o zaman ne istendigi hic bilinmiyor.
    try:
        adim_araligi = AA.dogrula(girdi.get("adim_araligi"), uyarilar)
    except ValueError as exc:
        adim_araligi = AA.varsayilan()
        uyarilar.append(
            f"'adim_araligi' alani okunamadi ({exc}) ve YOK SAYILDI: kosum "
            "bastan sona yapildi.")

    # --- hangi testler kosacak (A69) --------------------------------------
    # Alan ISTEGE BAGLI: yoksa bugunku davranis (hepsi acik, kapi
    # katalogtan). Taninmayan bir ad SESSIZCE ATILMAZ, sebebiyle uyariya
    # yazilir -- IS_BICIMI.md'nin kurali. Bicimi bozuk bir alan isi
    # DUSURMUYOR: varsayilana dusuyor ve dustugu yaziliyor; molekulleri
    # saatlerce bekletip bir yazim hatasi yuzunden isi iptal etmek,
    # kullaniciya kaybettirirdi.
    try:
        testler = T.dogrula(girdi.get("testler"), uyarilar)
    except ValueError as _te:
        # `hizli_mod` ile ayni kalip: ALAN reddedilir, IS reddedilmez.
        testler = T.varsayilan()
        uyarilar.append(
            f"'testler' alani okunamadi ({_te}) ve YOK SAYILDI: kosum "
            "varsayilan ayarlarla yapildi (kapi katalogtan, butun ADMET uc "
            "noktalari ve ilac benzerligi etiketleri acik).")

    return {"hedef": hedef, "ozel_hedef": ozel_hedef,
            "ligandlar": ligandlar, "yan_hedefler": yan,
            "adim_araligi": adim_araligi, "ek_kosum": ek,
            # A71: her ek analizin calisma bicimi ("ayni" / "ayri").
            "ek_analizler": EK.bicimleri_dogrula(
                girdi.get("ek_analizler"), uyarilar),
            "hizli_mod": hizli_mod,
            "testler": testler,
            "uyarilar": uyarilar, "dusen": dusen,
            "rdkit_ile_dogrulandi": bool(rdkit_ile)}


# ---------------------------------------------------------------------------
# Ilerleme
# ---------------------------------------------------------------------------

def ilerleme_paketi(anahtar: bytes, asama: Optional[int], asama_adi: str,
                    yuzde: Optional[float], mesaj: str) -> str:
    """Ilerlemeyi sifrele ve base64'e cevir; tavani ASMAZ (mesaji kirpar)."""
    def kur(m: str) -> bytes:
        return json.dumps({"asama": asama, "asama_adi": asama_adi,
                           "yuzde": yuzde, "mesaj": m},
                          ensure_ascii=False).encode("utf-8")
    duz = kur(mesaj)
    if len(duz) > ILERLEME_DUZ_TAVANI:
        # Kirpma SONDAN: hata mesajlarinda son satirlar en bilgilendirici
        # olanlardir, ama basi da lazim. Basi tutup sonuna isaret koyuyoruz.
        pay = ILERLEME_DUZ_TAVANI - (len(duz) - len(mesaj.encode("utf-8"))) - 16
        mesaj = mesaj.encode("utf-8")[:max(0, pay)].decode("utf-8", "ignore") + " […kirpildi]"
        duz = kur(mesaj)
    return base64.b64encode(SIFRE.sifrele(anahtar, "ilerleme", duz)).decode("ascii")


# ---------------------------------------------------------------------------
# Isci
# ---------------------------------------------------------------------------

class Isci:
    def __init__(self, sunucu: Sunucu, anahtar: bytes, kaynak: Path, kok: Path,
                 *, hizli: bool, gnina: bool, yoklama_sn: int = 15,
                 gunluk=print, akis=None, ana_paket: Optional[Path] = None):
        self.s = sunucu
        self.anahtar = anahtar
        self.kaynak = kaynak
        self.kok = kok
        self.hizli = hizli
        self.gnina = gnina
        # A71 madde 8 -- ELLE YUKLEME YOLU: ek kosum normalde ana kosumun
        # devam paketini SUNUCUDAN okuyor; o paket 7 gun sonra siliniyor.
        # Dolu ise, sunucu yerine BU DOSYA aciliyor. Dosya sunucuya hic
        # gitmiyor: Colab defterindeki dosya seciciden geliyor.
        self.ana_paket = Path(ana_paket) if ana_paket else None
        self.yoklama_sn = max(yoklama_sn, 5)   # sunucunun en az araligi 5 sn
        self.yaz = gunluk
        # Alt surecin ciktisi BURAYA aynen akitilir (Colab'da canli gorunsun).
        # Ayarlanabilir olmasi testin binlerce satir basmamasi icindir.
        self.akis = akis if akis is not None else sys.stdout
        self.uyarilar: List[str] = []
        self.son_durum: Optional[str] = None

    # -- sunucuyla konusma --------------------------------------------------

    def bildir(self, asama, ad, yuzde, mesaj, durum=None) -> None:
        """Ilerlemeyi hem ekrana hem sunucuya yaz.

        Ag hatasi burada isi DUSURMEZ: ilerleme bilgisi sustugu icin bir
        taramanin saatlerce kosan isi bosa gitmemeli. Ama sessiz de kalmaz.
        """
        self.yaz(f"[%{yuzde if yuzde is not None else '--'}] {ad}: {mesaj}")
        try:
            self.s.ilerleme_yaz(durum, ilerleme_paketi(
                self.anahtar, asama, ad, yuzde, mesaj))
        except SunucuHatasi as e:
            self.yaz(f"  !! ilerleme sunucuya yazilamadi ({e.mesaj}) -- is devam ediyor")

    def iptal_mi(self) -> bool:
        """Sunucuya sor: bu is iptal edildi mi? (Ag hatasi 'iptal' SAYILMAZ.)"""
        try:
            y = self.s.yoklama()
        except SunucuHatasi as e:
            self.yaz(f"  !! durum sorulamadi ({e.mesaj}) -- is devam ediyor")
            return False
        self.son_durum = y.get("durum")
        return self.son_durum == "iptal"

    # -- asama kosturma -----------------------------------------------------

    def ortam_kur(self, hedef: str, yan: Optional[List[str]]) -> Dict[str, str]:
        """Alt surecin ortami. YALNIZCA bizim koydugumuz degiskenler.

        Girdiden gelen hicbir sey ortam degiskeni OLAMAZ. `hedef` ya bir
        katalog anahtaridir ya da -- ozel hedefte -- ISCININ KENDI yazdigi
        tanim dosyasinin yoludur (`hedef_istegini_hazirla`); kullanicidan
        gelen bir yol degildir. Bayrakla ayni degeri koyuyoruz: `--hedef`
        bayragi zaten ortam degiskenini eziyor, ikisi FARKLI sey soylerse
        bayraksiz calisan bir yardimci betik sessizce baska bir hedefe
        bakardi. `yan` her zaman katalog anahtarlaridir.
        """
        o = dict(os.environ)
        o["ONKO_ROOT"] = str(self.kok)
        o["ONKO_HEDEF"] = hedef
        o["ONKO_GNINA"] = "1" if self.gnina else "0"
        if yan:
            o["ONKO_YAN_HEDEF"] = ",".join(yan)
        else:
            # Varsayilani ya da "kapali"yi ortamdan DEGIL bayraktan
            # yonetiyoruz; disaridan gelmis eski bir deger isi kirletmesin.
            o.pop("ONKO_YAN_HEDEF", None)
            o.pop("GBM_YAN_HEDEF", None)
        return o

    def asama_kostur(self, betik: str, bayraklar: List[str], asama: int,
                     ad: str, yuzde: int, ortam: Dict[str, str],
                     zorunlu: bool = True) -> int:
        """Bir asamayi alt surec olarak kostur; kosarken iptali de izle.

        CIKTI IKI YERE GIDER: ekrana (Colab'da canli gorunsun) ve bir
        gunluk dosyasina (sonuc paketine girsin, hata halinde son satirlar
        sayfaya yazilsin). Bunun icin AYRI BIR IS PARCACIGI KULLANILMIYOR:
        alt surec dosyaya yaziyor, biz de birkac saniyede bir dosyanin yeni
        kismini okuyup basiyoruz. Ayni uyanista sunucuya da soruyoruz, yani
        hem iptal goruluyor hem de sayfa "isci bagli" diyebiliyor.
        """
        gunluk_dizin = self.kok / "isci_gunlukleri"
        gunluk_dizin.mkdir(parents=True, exist_ok=True)
        gunluk = gunluk_dizin / f"asama{asama}_{betik.replace('.py', '')}.log"
        # -u ZORUNLU: alt surecin ciktisi bir DOSYAYA gidiyor, yani Python
        # onu bloklar halinde (8 KB) tamponlar. Tamponlu halde Colab'da
        # dakikalarca hicbir sey gorunmez ve "canli cikti" sozu yalan olur.
        komut = [sys.executable, "-u", str(self.kaynak / "src" / betik), *bayraklar]
        self.bildir(asama, ad, yuzde, f"basliyor ({betik})")
        self.yaz(">> " + " ".join(komut))

        son_haber = time.time()
        with open(gunluk, "wb") as yazilan, open(gunluk, "rb") as okunan:
            p = subprocess.Popen(komut, cwd=str(self.kaynak), env=ortam,
                                 stdout=yazilan, stderr=subprocess.STDOUT)
            try:
                while True:
                    try:
                        p.wait(timeout=3)
                        self._gunluk_akit(okunan)
                        break
                    except subprocess.TimeoutExpired:
                        self._gunluk_akit(okunan)
                        if time.time() - son_haber >= self.yoklama_sn:
                            son_haber = time.time()
                            if self.iptal_mi():
                                self.yaz("!! IPTAL EDILDI -- asama durduruluyor")
                                p.terminate()
                                try:
                                    p.wait(timeout=30)
                                except subprocess.TimeoutExpired:
                                    p.kill()
                                self._gunluk_akit(okunan)
                                raise Iptal()
            except KeyboardInterrupt:
                p.terminate()
                raise
        if p.returncode != 0 and zorunlu:
            kuyruk = self._son_satirlar(gunluk, 25)
            raise AsamaHatasi(asama, betik, p.returncode, kuyruk)
        if p.returncode != 0:
            self.uyarilar.append(
                f"Asama {asama} ({betik}) hata verdi (kod {p.returncode}) ama "
                "zorunlu olmadigi icin kosum surdu.")
        return p.returncode

    def _gunluk_akit(self, okunan) -> None:
        yeni = okunan.read()
        if yeni:
            self.akis.write(yeni.decode("utf-8", "replace"))
            self.akis.flush()

    @staticmethod
    def _son_satirlar(yol: Path, n: int) -> str:
        try:
            satirlar = yol.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return ""
        return "\n".join(satirlar[-n:])


class Iptal(Exception):
    """Kullanici sayfadan isi iptal etti."""


class AsamaHatasi(Exception):
    def __init__(self, asama: int, betik: str, kod: int, kuyruk: str):
        super().__init__(f"Asama {asama} ({betik}) basarisiz (cikis kodu {kod}).")
        self.asama = asama
        self.betik = betik
        self.kod = kod
        self.kuyruk = kuyruk


# ---------------------------------------------------------------------------
# Devam paketi: Colab kapanirsa is bastan kosmasin (A57 madde 5 / A40 8-c)
# ---------------------------------------------------------------------------
#
# SORUN. Ucretsiz Colab oturumu uyarisiz kapanabiliyor (en fazla 12 saat,
# bosta kalinca daha erken; sureler Google tarafindan yayimlanmiyor). Bugune
# kadar kapanirsa BUTUN is bastan kosuyordu: en uzun adim olan yerlestirme
# tek basina saatler suruyor.
#
# COZUM. Isci her asamadan sonra kucuk bir devam paketi birakiyor. Paket
# SIFRELI (ayni is anahtariyla, AAD = "ara"), yani sunucu icini goremiyor.
# Ayni eslestirme dizesiyle acilan yeni bir isci onu indirip aciyor ve
# kaldigi asamadan suruyor.
#
# NEDEN SUNUCUYA (Drive'a ya da indirmeye degil): A40 madde 8 uc katman
# sayiyor ve 8-c'yi "kullanicidan HIC izin istemez" diye tarif ediyor.
# Drive her oturumda izin penceresi acar, tarayiciya indirme sekmenin acik
# kalmasini ister. Is zaten bu sunucuda duruyor (7 gun) ve kullanicinin
# elinde zaten bir eslestirme dizesi var: devam kodu AYRI BIR SEY DEGIL,
# o dizenin kendisi.
#
# BOYUT OLCULDU (24 Aralik 2026, gercek kosum agaclari): yalin paket
# 3,4-3,8 MB zip. Tam paket 9-11 MB olurdu; farki asama 5'in yeniden
# uretebildigi iki klasor yapiyor (gerekce `devam_paketi.KOSUM_ATLANAN`).

DEVAM_KAPSAMI = "kosum"


def _devam_modulu():
    """`src/devam_paketi.py`'yi getir. Ayri fonksiyon: test degistirebilsin."""
    import devam_paketi  # noqa: PLC0415
    return devam_paketi


def devam_paketi_yaz(isci: "Isci", hedef: str) -> Optional[int]:
    """Devam paketini kur, sifrele, sunucuya birak. Doner: yazilan bayt.

    HATA ISI DUSURMEZ. Devam paketi bir KOLAYLIK: yazilamazsa tarama
    aynen surer, yalnizca kapanma halinde bastan baslanir. Saatlerce kosan
    bir isi bir yedekleme hatasi yuzunden oldurmek yanlis olurdu. Ama
    sessiz de kalmiyor: hem ekrana hem kullanicinin uyarilarina yaziliyor.
    """
    # Zip'i `devam_paketi.paket_yap` kuruyor, burada IKINCI BIR KOPYASI
    # yazilmiyor: kunyenin bicimi, izinli uzantilar ve "hangi asamalar
    # bitti" hesabi orada tek yerde duruyor (A48'in dersi).
    gecici = isci.kok / ".devam_yeni.zip"
    try:
        D = _devam_modulu()
        D.paket_yap(isci.kok, hedef, gecici, DEVAM_KAPSAMI)
        sifreli = SIFRE.sifrele(isci.anahtar, "ara", gecici.read_bytes())
        isci.s.blob_yaz("ara", sifreli)
        return len(sifreli)
    except FileNotFoundError:
        # Henuz paketlenecek bir sey yok (ilk asamalar). Hata degil.
        return None
    except Exception as e:  # noqa: BLE001
        isci.yaz(f"  !! devam paketi birakilamadi ({e}) -- tarama devam ediyor")
        return None
    finally:
        gecici.unlink(missing_ok=True)


def devam_paketi_al(isci: "Isci", hedef: str) -> Optional[Dict[str, Any]]:
    """Sunucuda devam paketi varsa indir ve ac. Doner: paketin kunyesi.

    HATA ISI DUSURMEZ: paket yoksa (404) ya da acilamiyorsa bastan
    baslanir -- bu her zaman gecerli bir davranistir, yalnizca yavastir.
    """
    try:
        sifreli = isci.s.blob_oku("ara")
    except SunucuHatasi as e:
        if e.durum != 404:
            isci.yaz(f"  !! devam paketi sorulamadi ({e.mesaj}) -- bastan baslaniyor")
        return None
    try:
        ham = SIFRE.coz(isci.anahtar, "ara", sifreli)
    except Exception as e:  # noqa: BLE001
        # Cozulemiyorsa BASKASININ paketi ya da bozuk: acmayi DENEMEYIZ.
        isci.yaz(f"  !! devam paketi cozulemedi ({e}) -- bastan baslaniyor")
        return None

    D = _devam_modulu()
    gecici = isci.kok / ".devam_paketi.zip"
    try:
        gecici.write_bytes(ham)
        bilgi = D.paketi_oku(gecici)
        if bilgi.get("hedef") != hedef:
            # Hedef uyusmazsa SESSIZCE devam EDILMEZ (devam_paketi.py'nin
            # kendi kurali); burada da ayni, sebebiyle.
            isci.uyarilar.append(
                f"Sunucudaki devam paketi baska bir hedefe ait "
                f"('{bilgi.get('hedef')}'), kullanilmadi; tarama bastan kosuyor.")
            isci.yaz("  ! " + isci.uyarilar[-1])
            return None
        D.paketi_ac(gecici, isci.kok)
        return bilgi
    except Exception as e:  # noqa: BLE001
        isci.yaz(f"  !! devam paketi acilamadi ({e}) -- bastan baslaniyor")
        return None
    finally:
        gecici.unlink(missing_ok=True)


def ana_isin_paketini_al(isci: "Isci", hedef: str,
                         ek: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """EK KOSUM: ANA KOSUMUN devam paketini indir ve bu agaca ac (A70).

    NEDEN BOYLE, PAKETI ISE KOYMAK YERINE. A70 iki yol oneriyordu: (i)
    sayfa bitmis isin paketini kendi tarayicisinda cozup YENI ISIN
    GIRDISINE koyar, (ii) sunucuya "ek kosum" durumu eklenir. Ucuncu bir
    yol olctum ve o secildi:

      * OLCULDU (sunucu tavanlari, `sunucu/src/is.js`): GIRDI tavani 8 MB,
        DEVAM PAKETI tavani 20 MB. Yani (i) yolu, paketi 8 MB'in altinda
        kalan kucuk kosumlarda calisir, buyuklerinde SESSIZCE kirilirdi.
        Olculen paket zaten 3,4-3,8 MB ve kutuphaneyle birlikte buyuyor.
      * OLCULDU (sunucu kodu, `blob_oku`): `GET /ara` yalnizca "is var mi,
        suresi dolmus mu, belirtec dogru mu, blob yuklenmis mi" diye
        bakiyor; ISIN DURUMUNA BAKMIYOR. Yani "bitti" durumundaki bir isin
        devam paketi okunabiliyor.
      * Eslestirme dizesinden (`KOD.ANAHTAR`) hem `isci` belirteci hem
        `aes` anahtari turuyor (`is_sifre.belirtecler`). Ek is, ANA ISIN
        kodunu ve anahtarini kendi SIFRELI girdisinde tasiyor; sunucu
        onlari goremiyor.

    Boylece sunucu DEGISMIYOR, yeniden dagitim gerekmiyor ve 20 MB'lik
    paket hicbir zaman 8 MB'lik girdiden gecmiyor.

    HATA ISI DUSURMEZ DEMIYORUZ: ek kosum paketi okunamazsa YAPILACAK IS
    KALMAZ (asama 1-4 bu kosumda kosmuyor), o yuzden burada hata ATILIYOR.
    """
    # A71 madde 8: ELLE YUKLENEN paket varsa sunucuya hic gidilmiyor.
    # Kullanicinin kendi elindeki dosya, sunucudakinden her zaman daha
    # gunceldir ve 7 gun sinirina takilmaz.
    if isci.ana_paket is not None:
        return elle_yuklenen_paketi_ac(isci, hedef)
    kod = str(ek["ana_is"])
    try:
        anahtar = SIFRE.base32_coz(str(ek["ana_anahtar"]))
    except Exception as exc:  # noqa: BLE001
        raise ValueError(
            "Ek kosumun tasidigi ANA KOSUM anahtari okunamadi "
            f"({type(exc).__name__}). Ek kosum ana kosumun paketinden "
            "suruyor; anahtarsiz o paket acilamaz.") from exc
    _, isci_tok = SIFRE.belirtecler(anahtar)
    ana = Sunucu(isci.s.adres, kod, isci_tok, isci.s.zaman_asimi)
    isci.yaz(f"Ek kosum: ana kosumun ({kod}) devam paketi okunuyor...")
    try:
        sifreli = ana.blob_oku("ara")
    except SunucuHatasi as e:
        raise ValueError(
            f"Ana kosumun ({kod}) devam paketi okunamadi: {e.mesaj} "
            f"(HTTP {e.durum}). Ek kosum YERLESTIRMEYI TEKRARLAMAZ; "
            "pozlar o paketten geliyor. Ana kosum bitmis olmali ve 7 "
            "gunluk suresi dolmamis olmali.\n"
            "ELLE YOL: ana kosumun 7 gunu dolduysa ya da sonucu baska bir "
            "bilgisayarda indirdiysen, indirdigin sonuc zip'ini defterdeki "
            "dosya seciciye yukle; dosya SUNUCUYA GITMEZ. Defterde "
            "'ana kosumun sonuc zip'i' kutusu bunun icin.") from e
    try:
        ham = SIFRE.coz(anahtar, "ara", sifreli)
    except Exception as exc:  # noqa: BLE001
        raise ValueError(
            "Ana kosumun devam paketi COZULEMEDI: anahtar bu ise ait "
            "degil ya da veri bozulmus.") from exc

    D = _devam_modulu()
    gecici = isci.kok / ".ek_kosum_paketi.zip"
    try:
        gecici.write_bytes(ham)
        bilgi = D.paketi_oku(gecici)
        if bilgi.get("hedef") != hedef:
            raise ValueError(
                f"Ana kosumun paketi baska bir hedefe ait "
                f"('{bilgi.get('hedef')}'), bu is ise '{hedef}'. Baska bir "
                "hedefin sonuclarini bu klasore dokmek hatasiz ama YANLIS "
                "bir kosum uretirdi.")
        D.paketi_ac(gecici, isci.kok)
        isci.yaz(f"  ana kosumun paketi acildi ({len(ham) / 1e6:.1f} MB, "
                 f"{bilgi.get('dosya_sayisi')} dosya)")
        return bilgi
    finally:
        gecici.unlink(missing_ok=True)


def elle_yuklenen_paketi_ac(isci: "Isci", hedef: str) -> Dict[str, Any]:
    """EK KOSUM: ana kosumun paketini ELLE YUKLENEN zip'ten ac (A71/8).

    NEDEN VAR: sunucudaki devam paketi isin 7 gunluk suresi dolunca
    siliniyor. 7 gunu gecmis bir is -- ya da baska bir bilgisayarda
    indirilmis bir sonuc -- icin otomatik yol calismaz.

    DOSYA SUNUCUYA GITMIYOR. Colab defterindeki dosya seciciden geliyor:
    sunucudaki GIRDI tavani 8 MB, sonuc paketi bundan buyuk olabiliyor ve
    dosyanin sunucudan gecmesine gerek de yok (sunucu zaten icerigi
    goremiyor, A43).

    IKI DUZEN de kabul ediliyor -- sayfadan indirilen SONUC zip'i ve
    sunucudan inmis DEVAM paketi. Hangisi oldugu bulunup EKRANA
    yaziliyor: yanlis dosyayi yukleyen kisi "hicbir sey olmadi" ile
    birakilmamali.
    """
    D = _devam_modulu()
    yol = isci.ana_paket
    if yol is None or not yol.is_file():
        raise ValueError(
            f"Elle yuklenen paket bulunamadi: {yol}. Defterdeki dosya "
            "seciciye zip'i yukledin mi?")
    try:
        duzen = D.zip_duzeni(yol)
    except Exception as exc:  # noqa: BLE001
        raise ValueError(
            f"Yuklenen dosya zip olarak acilamadi ({type(exc).__name__}). "
            "Sayfadan indirdigin sonuc paketini (.zip) yukle.") from exc
    isci.yaz(f"Ek kosum: ana kosumun paketi ELLE YUKLENEN dosyadan "
             f"aciliyor ({yol.name}, duzen: {duzen}). Sunucuya "
             "gidilmiyor.")
    if duzen == "devam":
        bilgi = D.paketi_ac(yol, isci.kok, beklenen_hedef=hedef)
        bilgi["elle"] = True
        isci.yaz(f"  devam paketi acildi ({len(bilgi.get('yazilan') or [])} "
                 "dosya)")
        return bilgi
    if duzen != "sonuc":
        raise ValueError(
            "Yuklenen zip ne SONUC paketine ne DEVAM paketine benziyor "
            "(icinde results/ figures/ site/ logs/ docking/ klasorlerinden "
            "hicbiri yok). Sayfadaki 'Sonuc paketini indir' dugmesinin "
            "verdigi dosyayi yukle.")
    bilgi = D.sonuc_zipini_ac(yol, isci.kok, hedef)
    bilgi["elle"] = True
    isci.yaz(f"  sonuc paketi acildi ({bilgi['dosya_sayisi']} dosya, "
             f"{bilgi['boyut'] / 1e6:.1f} MB)")
    if bilgi.get("atlanan"):
        isci.yaz(f"  ({len(bilgi['atlanan'])} uye atlandi: izin verilmeyen "
                 "uzanti ya da yol)")
    # DURUST SINIR: sonuc paketinde `interim/` ve `docking/`un buyuk kismi
    # YOK, yani asama 1-4 bu dosyadan TEKRAR KOSTURULAMAZ. Ek kosumun
    # kostugu asamalar icin gerekenler var; hangi asamalarin surulebildigi
    # DISKE BAKILARAK bulunuyor, paketin iddiasina gore degil.
    _sur = bilgi.get("devam_edilebilir_asamalar") or []
    isci.yaz(f"  bu dosyadan surulebilen asamalar: "
             f"{_sur if _sur else 'HICBIRI'}")
    if not _sur:
        raise ValueError(
            "Yuklenen sonuc paketinden hicbir asama surulemiyor: icinde "
            "yerlestirme sonuclari (results/docking_results.csv) yok. "
            "Bu, bitmemis bir kosumun paketi olabilir.")
    isci.uyarilar.append(
        "Ana kosumun paketi ELLE YUKLENEN dosyadan acildi (sunucudan "
        "degil). Sonuc paketinde ara dosyalar (interim/, docking/ un buyuk "
        f"kismi) YOKTUR; bu dosyadan surulebilen asamalar: {_sur}.")
    return bilgi


# ---------------------------------------------------------------------------
# Sonuc paketi ve ozet
# ---------------------------------------------------------------------------

# Sonuc zip'ine HANGI klasorler girer. Ham yerlestirme dosyalari (docking/,
# models/) BILEREK disarida: yuzlerce PDBQT ve egitilmis model dosyasi zip'i
# sunucu tavanini asacak kadar sisirir, oysa kullanicinin istedigi sonuc
# tablolari ve sayfadir. Colab'da duruyorlar, elle indirilebilirler.
PAKET_KLASORLERI = ("site", "results", "logs", "figures")


def poz_dosyalari(hedef_kok: Path) -> Tuple[List[Path], List[str]]:
    """Pakete girecek POZ dosyalari: (bulunanlar, bulunmayanlarin adlari).

    A61 madde 3a (24 Aralik 2026). `docking/` klasorunun TAMAMI disarida
    kalmaya devam ediyor -- 200 ligandlik bir kosumda yuz megabaytlari
    buluyor -- ama UC dosya sonucun KENDISI sayilir ve kucuktur:

      * `docking_poses_best.sdf`  her ligandin EN IYI pozu (3B)
      * `grid_box.json`           yerlestirme kutusu (nereye bakildi)
      * `receptor_clean.pdb`      temizlenmis reseptor

    Bunlar olmadan indirilen sonuc paketine bakip poza BAKILAMAZ: poz
    ligandin koordinatlari, kutu da onun hangi cepte arandigidir.

    OLCULDU (24 Aralik 2026, gercek EGFR kosumu, 21 ligand): ucu birlikte
    ham 240 kB, zip icinde 59 kB. 200 ligandlik bir kosumda SDF ~400 kB'a
    cikar (kayit basi ~2 kB olculdu), sikisik ~100 kB. Paket bugun 1,7 MB,
    yani buyume yuzde onun altinda.

    LISTE TEK YERDE: ayni uc dosya indirme paketinde de "sonuc" kapsamina
    giriyor (`devam_paketi.SONUC_DOCKING_DOSYALARI`). Buraya ikinci bir
    liste yazsaydik biri degisince oteki sessizce eskirdi (A48).
    """
    import devam_paketi  # noqa: PLC0415

    var = devam_paketi.sonuc_docking_dosyalari(hedef_kok)
    adlar = {p.name for p in var}
    yok = [ad for ad in devam_paketi.SONUC_DOCKING_DOSYALARI if ad not in adlar]
    # Kristal ligandin adi hedefe gore degisiyor; desenle arandigi icin
    # "yok" listesine ADIYLA degil, ne oldugu yazilarak giriyor.
    if not any(a.endswith("_crystal.sdf") for a in adlar):
        yok.append("kristal referans ligandi (ligand_*_crystal.sdf)")
    return var, yok


def sonuc_paketi(hedef_kok: Path, isci_gunlukleri: Path, cikti: Path) -> int:
    """Sonuclari tek zip'e koy. Geri doner: zip'in bayt boyutu."""
    with zipfile.ZipFile(cikti, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        # Pozlar (A61/3a). Hata YUTULMUYOR: liste okunamazsa poz da
        # girmez ve sebebi cagiranin gorebilecegi bir uyari olur.
        try:
            poz_var, _poz_yok = poz_dosyalari(hedef_kok)
        except Exception as e:  # noqa: BLE001
            poz_var, _poz_yok = [], [f"liste okunamadi ({type(e).__name__})"]
        for p in poz_var:
            z.write(p, str(Path("docking") / p.name))
        for klasor in PAKET_KLASORLERI:
            kaynak = hedef_kok / klasor
            if not kaynak.is_dir():
                continue
            for p in sorted(kaynak.rglob("*")):
                if p.is_file():
                    z.write(p, str(Path(klasor) / p.relative_to(kaynak)))
        if isci_gunlukleri.is_dir():
            for p in sorted(isci_gunlukleri.glob("*.log")):
                z.write(p, str(Path("isci_gunlukleri") / p.name))
    return cikti.stat().st_size


def _sayi(deger):
    """CSV'den gelen degeri JSON'a uygun hale getir (NaN JSON'da YOKTUR)."""
    try:
        import math  # noqa: PLC0415
        if deger is None:
            return None
        if isinstance(deger, float) and (math.isnan(deger) or math.isinf(deger)):
            return None
        if hasattr(deger, "item"):          # numpy sayilari
            deger = deger.item()
        if isinstance(deger, float):
            return round(deger, 4)
        return deger
    except Exception:  # noqa: BLE001
        return None


def ozet_uret(hedef_kok: Path, ligandlar, dusen, uyarilar,
              en_cok_satir: int = EN_COK_MOLEKUL) -> Dict[str, Any]:
    """Sayfanin gosterecegi ozeti kur: HER ligand icin tam olarak bir satir.

    DEGISMEZ (projenin `ligand_defteri.py` ilkesi): girdideki her ligand
    ozette gorunur. Sirlamaya giren bir molekul skorlariyla, yolda dusen bir
    molekul NEDENIYLE gorunur. "20 molekul verdim, 7 sonuc gordum, 13'une ne
    oldu?" sorusu burada da yanitlanmali.
    """
    import pandas as pd  # noqa: PLC0415

    satirlar: List[Dict[str, Any]] = []
    kaynak_notu = ""
    konsensus = hedef_kok / "results" / "consensus_ranking.csv"
    defter = hedef_kok / "results" / "tum_ligandlar_durum.csv"

    df = None
    if konsensus.exists():
        df = pd.read_csv(konsensus)
        # A75 (26 Aralik 2026): sutunun eski adi `chemprop_pred` idi.
        # Bu modul `common`i ISTEYEREK import etmiyor (Colab iscisi
        # rdkit'i yuklemek zorunda kalmasin diye), o yuzden cevirme
        # burada elle duruyor; kural `common.ESKI_SUTUN_ADLARI` ile AYNI.
        if ("chemprop_pred" in df.columns
                and "aktivite_tahmini" not in df.columns):
            df = df.rename(columns={"chemprop_pred": "aktivite_tahmini"})
        kaynak_notu = "results/consensus_ranking.csv"
    if defter.exists():
        d = pd.read_csv(defter)
        if df is not None and "ligand_id" in df.columns and "ligand_id" in d.columns:
            ortak = [k for k in df.columns if k not in d.columns or k == "ligand_id"]
            df = d.merge(df[ortak], on="ligand_id", how="left")
        else:
            df = d
        kaynak_notu = (kaynak_notu + " + " if kaynak_notu else "") + \
            "results/tum_ligandlar_durum.csv"

    if df is not None:
        if "consensus_rank" in df.columns:
            df = df.sort_values("consensus_rank", na_position="last")
        kolonlar = [k for k in OZET_KOLONLARI if k in df.columns]
        if not kolonlar:
            kolonlar = list(df.columns)[:8]
        for _, satir in df.head(en_cok_satir).iterrows():
            satirlar.append({k: _sayi(satir.get(k)) for k in kolonlar})
        if len(df) > en_cok_satir:
            uyarilar.append(
                f"Tabloda {len(df)} satirdan ilk {en_cok_satir} tanesi var "
                "(sunucudaki ozet tavani). Tamami sonuc paketinin icinde.")
    else:
        uyarilar.append(
            "Sonuc tablosu uretilemedi (results/consensus_ranking.csv yok). "
            "Asama gunluklerine bak: sonuc paketinde `logs/` klasoru var.")

    # Yolda hic baslamadan dusenler de tabloya girsin: gercekten HER ligand.
    bilinen = {str(s.get("ligand_id") or s.get("source_name") or "").lower()
               for s in satirlar}
    for d in dusen:
        if d["ad"].lower() not in bilinen:
            satir = {k: None for k in (satirlar[0].keys() if satirlar else ["ligand_id"])}
            satir["ligand_id"] = d["ad"]
            satir["durum"] = "girdide reddedildi: " + d["sebep"]
            satirlar.append(satir)

    return {"adaylar": satirlar, "uyarilar": uyarilar,
            "kaynak": kaynak_notu,
            "molekul_sayisi": {"alinan": len(ligandlar), "reddedilen": len(dusen)}}


# ---------------------------------------------------------------------------
# Ana akis
# ---------------------------------------------------------------------------

def isi_kostur(isci: Isci, dogrulanan: Dict[str, Any]) -> Dict[str, Any]:
    """Asamalari sirayla kostur. Geri doner: {hedef_kok, sureler}."""
    hedef = dogrulanan["hedef"]
    yan = dogrulanan["yan_hedefler"]

    hedef_istegi = hedef_istegini_hazirla(isci, dogrulanan)
    hizli = ["--smoke"] if isci.hizli else []
    sureler: Dict[str, float] = {}

    # --- EK KOSUM: GPU KAPISI, ASAMA 0'DAN ONCE (A70) ---------------------
    # GNINA ikilisini asama 0 indiriyor (1,9 GB). GPU'suz bir oturumda o
    # indirmeyi yapip sonra "CNN kosamadi" demek, kullanicinin kotasini da
    # dakikalarini da bos yere harcamak olurdu (A29'un mantigi).
    _ek = dogrulanan.get("ek_kosum")
    if _ek:
        _sebep = EK.gpu_kapisi(_ek)
        if _sebep:
            raise ValueError(_sebep)
        isci.yaz("Ek kosum: " + " ".join(x for x in EK.ozet(_ek) if x))
        # CNN'i ISIN KENDISI istiyor: defterdeki kutu degil, sayfadaki
        # secim gecerli (A57'nin kurali). Zorlamasaydik asama 5 hem
        # --skip-gnina hem --yalniz-gnina alir ve COKERDI; oysa burada
        # yapilacak dogru sey, kullanicinin istedigini yapmak.
        if not isci.gnina:
            isci.yaz("  CNN acildi: bu is CNN yeniden skorlamasi istiyor "
                     "(defterdeki kutu KAPALI idi; isin secimi gecerli).")
            isci.gnina = True

    # Ortam GPU kapisindan SONRA kuruluyor: `ONKO_GNINA` degerini
    # `isci.gnina` belirliyor ve ek kosum onu yukarida aciyor olabilir.
    ortam = isci.ortam_kur(hedef_istegi, yan)

    # --- ASAMA 0 EN BASTA, TEK BASINA ------------------------------------
    # Sebep: RDKit bu asamada kuruluyor. Girdi denetimi RDKit'siz yapildiysa
    # SMILES'lar GERCEKTEN okunup okunmadigi BILINMIYOR demektir; burada,
    # kurulumdan hemen sonra, bir daha bakiyoruz. "Kurulu degildi, gecerli
    # saydim" demiyoruz.
    no, betik, ad, yuzde = ASAMALAR[0]
    t0 = time.time()
    isci.asama_kostur(betik, ["--hedef", hedef_istegi, "--install-deps"]
                      + ([] if isci.gnina else ["--gnina-yok"]),
                      no, f"Asama {no} — {ad}", yuzde, ortam)
    sureler[str(no)] = round(time.time() - t0, 1)

    # --- DEVAM PAKETI: ayni is daha once yarim kalmis mi? -----------------
    # Asama 0'DAN SONRA bakiliyor, bilerek: paket diske aciliyor ve acma
    # isi RDKit/pandas degil, yalnizca `zipfile` istiyor -- ama kurulum
    # asamasi calisma agacini (klasorleri) kuruyor. Once kurulum, sonra
    # uzerine devam paketi.
    # Ek kosum ANA ISIN paketinden suruyor; kendi isinin paketi (henuz) yok.
    if _ek:
        devam = ana_isin_paketini_al(isci, hedef, _ek)
        # A71 madde 8-iii: bu sonucun KAC kosumda uretildigi kunyeye
        # yazilacak. Kayit, ana kosumun agaci acildiktan HEMEN SONRA ve
        # hicbir asama kosmadan once yaziliyor; ustune eklenerek, cunku
        # ek kosumlar zincirlenebiliyor (is 2 islemci -> is 3 GPU).
        try:
            _kk = EK.kosumu_kaydet(isci.kok / hedef / "logs",
                                   str(_ek.get("skorlama") or ""))
            isci.yaz(f"  Kosum kaydi: {len(_kk)} ek kosum "
                     "(kunyeye yazilacak)")
        except OSError as _e:
            # Kayit yazilamazsa KOSUM DURMUYOR, ama sessiz de kalmiyor:
            # eksik olan sey kunyedeki bir satir, sonuclar degil.
            isci.uyarilar.append(
                f"Ek kosum kaydi yazilamadi ({_e}); kunyedeki \"kac "
                "kosumda uretildi\" satiri bu sonucta eksik kalacak.")
            isci.yaz("  ! " + isci.uyarilar[-1])
    else:
        devam = devam_paketi_al(isci, hedef)
    D = _devam_modulu()
    # HANGI ASAMADAN SURULEBILECEGI DISKE BAKILARAK bulunuyor, paketin
    # kendi iddiasina gore degil: paket "asama 4 bitti" dese bile dosyalar
    # yoksa oradan devam etmek sessizce coker. Paket YOKSA da bakiyoruz:
    # A68'in elle secimi bu listeye karsi denetleniyor.
    surulebilir = D.devam_edilebilir_asamalar(isci.kok, hedef)

    # --- A68: ADIM ARALIGI -------------------------------------------------
    # EK KOSUMDA aralik KULLANICININ secimi degil, ek kosumun TANIMI: CNN
    # yeniden skorlamasi asama 5'te, sonuc ise asama 6-7'de olusuyor.
    # Kullanici ayrica bir aralik yollamissa yok sayiliyor ve SEBEBI
    # yaziliyor -- sessizce ezmek, "ben 3-4 demistim" diyen birini yanlis
    # birakirdi.
    if _ek:
        # A71: aralik EK ANALIZE gore degisiyor (CNN 5'ten, yan hedef
        # 6'dan). Kayit soyluyor, isci elle bir numara tasimiyor.
        _ek_aralik = EK.araligi(_ek.get("skorlama"))
        if (dogrulanan.get("adim_araligi")
                and not AA.varsayilan_mi(dogrulanan["adim_araligi"])):
            isci.uyarilar.append(
                "Bu bir EK KOSUM: adim araligini ek kosumun kendisi "
                f"belirliyor (asama {_ek_aralik['basla']}-"
                f"{_ek_aralik['bitir']}), gonderilen aralik yok sayildi.")
            isci.yaz("  ! " + isci.uyarilar[-1])
        aralik = dict(_ek_aralik)
    else:
        aralik = dogrulanan.get("adim_araligi") or AA.varsayilan()
    baslanacak, baslangic_sebebi = AA.baslangici_coz(aralik, surulebilir)
    if _ek:
        # "Kullanici bu asamadan baslatti" demek yanlis olurdu: ek kosumda
        # araligi kullanici degil ek kosumun TANIMI secti.
        baslangic_sebebi = ("EK KOSUM: aralik ek kosumun tanimindan geliyor "
                            "(yerlestirme tekrarlanmiyor)")
    bitis = int(aralik.get("bitir") or AA.son_asama())

    # ELLE secilen baslangicin ZORUNLU GIRDISI diskte var mi? Yoksa kosum
    # HIC BASLAMADAN reddediliyor: eskiden boyle bir is asama 4'e kadar
    # gelip orada FileNotFoundError ile coker, kullanici da neyin eksik
    # oldugunu bir yigin izinden okumak zorunda kalirdi (A68 kurali).
    if aralik.get("basla") is not None:
        eksik = AA.eksik_girdiler(baslanacak, isci.kok, hedef)
        if eksik:
            satirlar = []
            for e in eksik:
                ureten = e["ureten"]
                satirlar.append(
                    f"{e['dosya']}"
                    + (f" (asama {ureten} uretir)" if ureten is not None
                       else ""))
            # Ogut, isin TURUNE gore degisiyor: ek kosumda kullanici zaten
            # aralik secmiyor (ek kosumun tanimi belirliyor), o yuzden
            # "daha erken bir asama sec" demek YANLIS yol gosterirdi.
            if _ek:
                _ogut = ("Bu bir EK KOSUM: aralik ek kosumun tanimindan "
                         "geliyor, degistirilemez. Eksik dosya ANA KOSUMUN "
                         "devam paketinden gelmeliydi; demek ki ana kosum o "
                         "asamaya kadar gelmemis ya da paketi eksik. Once "
                         "ana kosumun bittiginden emin ol.")
            else:
                _ogut = ("Bu is sifirdan kosuyorsa o dosyalari kimse "
                         "uretmemistir: baslangici kendiliginden birak ya da "
                         "daha erken bir asama sec.")
            raise ValueError(
                f"Asama {baslanacak}'ten baslatilamaz: bu asamanin zorunlu "
                "girdisi bu calisma agacinda YOK -- "
                + "; ".join(satirlar) + ". " + _ogut
                + " (TARAMA HIC BASLAMADI: yalnizca kurulum asamasi "
                "kostu -- o da devam paketini acabilmek icin gerekiyordu. "
                "Molekullerin de, varsa onceki sonuclarin da kaybolmadi.)")

        # KOSUMU DURDURMAYAN ama SONUCU DEGISTIREN eksikler (A71, olculdu):
        # asama 6 yalnizca docking_results.csv ile KOSUYOR, ama konsensusu
        # uc bilesen yerine IKI bilesenle kuruyor. Kapi bunu soylemezse
        # kullanici "basladi, demek ki her sey yerinde" diye okur.
        for _d in AA.sonucu_degistiren_eksikler(baslanacak, isci.kok, hedef):
            isci.uyarilar.append(
                f"Asama {baslanacak} kosacak ama SONUC FARKLI olacak: "
                f"{_d['dosya']} yok -- {_d['etki']}. "
                "Kosum durdurulmadi; bunu bilerek yapiyorsan sorun yok.")
            isci.yaz("  ! " + isci.uyarilar[-1])

    if devam:
        atlanan = [n for n, *_ in ASAMALAR[1:] if n < baslanacak]
        if atlanan:
            isci.bildir(baslanacak, "Kaldigi yerden devam", 10,
                        f"Bu is daha once yarim kalmis. Asama "
                        f"{', '.join(str(a) for a in atlanan)} zaten bitmis, "
                        f"asama {baslanacak}'ten suruluyor.")
            isci.uyarilar.append(
                f"Bu kosum sifirdan baslamadi: sunucudaki devam paketinden "
                f"suruldu, asama {min(atlanan)}-{max(atlanan)} yeniden "
                f"kosturulmadi.")
        else:
            isci.yaz("Devam paketi bulundu ama devam edilebilecek bir asama "
                     "yok; tarama bastan kosuyor.")

    # Varsayilandan ayrilan aralik SESSIZ KALMIYOR: ekrana, uyari listesine
    # ve ozete giriyor. "Asama kosmadi" ile "asama kostu ve bir sey
    # bulamadi" ayni sey degil.
    # Aralikta koscak asama kalmadiysa: SESSIZ KALMIYOR. Ekrana, uyarilara
    # ve kosum agacindaki kayda ayni cumle giriyor; "asama 4-3" gibi bir
    # satir basip hicbir sey kosturmamak yanlis okunurdu.
    _bos = AA.bos_aralik_notu(baslanacak, bitis)
    if _bos:
        isci.yaz("!! " + _bos)
        isci.uyarilar.append(_bos)
    else:
        isci.yaz(f"adim araligi : asama {baslanacak}-{bitis} "
                 f"({baslangic_sebebi})")
    # Araligi KOSUM AGACINA da yaziyoruz. Neden: asama 7 (sonuc sayfasi)
    # kendi kunyesini asama ozetlerinden kuruyor; aralik yalnizca iscinin
    # belleginde kalsaydi, indirilen sonuc sayfasi yarim bir kosumu TAM bir
    # kosum gibi gosterirdi. Dosya adi `C.read_summary("adim_araligi")`
    # ile okunacak bicimde.
    try:
        _log = isci.kok / hedef / "logs"
        _log.mkdir(parents=True, exist_ok=True)
        (_log / "adim_araligi_summary.json").write_text(
            json.dumps({"basla": baslanacak, "bitir": bitis,
                        "elle_secildi": aralik.get("basla") is not None,
                        "baslangic_sebebi": baslangic_sebebi,
                        "ozet": ([_bos] if _bos
                                 else AA.kapali_ozeti(aralik))},
                       ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as _exc:
        # Yazilamamasi kosumu DUSURMEZ ama sessiz de kalmaz: o zaman sonuc
        # sayfasi araligi bilemeyecek demektir.
        isci.yaz(f"UYARI: adim araligi kaydi yazilamadi ({_exc}); sonuc "
                 "sayfasi hangi adimlarin kosmadigini yazamayacak.")
    if not AA.varsayilan_mi(aralik) and not _bos:
        isci.yaz("!! BU KOSUM BUTUN ASAMALARI KOSTURMUYOR:")
        for _satir in AA.kapali_ozeti(aralik):
            isci.yaz("   - " + _satir)
            isci.uyarilar.append(_satir)

    ligandlar = dogrulanan["ligandlar"]
    if not dogrulanan.get("rdkit_ile_dogrulandi"):
        isci.bildir(0, "SMILES denetimi", 8,
                    "RDKit kuruldu; molekuller simdi gercekten okunuyor")
        kalan, yeni_dusen = [], []
        for l in ligandlar:
            if smiles_okunuyor_mu(l["smiles"]):
                kalan.append(l)
            else:
                yeni_dusen.append({**l, "sebep":
                                   "RDKit bu SMILES'i molekul olarak OKUYAMADI"})
        for d in yeni_dusen:
            isci.uyarilar.append(f"'{d['ad']}' alinmadi: {d['sebep']}.")
            isci.yaz("  ! " + isci.uyarilar[-1])
        dogrulanan["dusen"].extend(yeni_dusen)
        dogrulanan["ligandlar"] = ligandlar = kalan
        if not ligandlar:
            raise ValueError(
                "RDKit denetiminden sonra gecerli molekul kalmadi; "
                "kosturulacak bir sey yok.")

    # Molekuller diske: pipeline bir KUTUPHANE DOSYASI okuyor.
    giris = isci.kok / "input"
    giris.mkdir(parents=True, exist_ok=True)
    smi = giris / "is_kuyrugu_molekulleri.smi"
    smi.write_text("".join(f"{l['smiles']} {l['ad']}\n" for l in ligandlar),
                   encoding="utf-8")
    isci.yaz(f"{len(ligandlar)} molekul yazildi -> {smi}")

    # --- ASAMA 1 ve sonrasi ----------------------------------------------
    for no, betik, ad, yuzde in ASAMALAR[1:]:
        if no < baslanacak:
            isci.yaz(f"Asama {no} atlandi ("
                     + ("kullanici bu asamadan baslatti"
                        if aralik.get("basla") is not None
                        else "devam paketinde zaten bitmis") + ").")
            continue
        if no > bitis:
            # A68: aralik burada bitti. "Durdu" demiyoruz, "istenmedi"
            # diyoruz: bu bir hata degil, kullanicinin secimi. Bos aralikta
            # "4-3 ile sinirli" yazmak okuyani yanlis yonlendirirdi; orada
            # sebebi bir kez, dogru sozcuklerle yukarida yaziyor.
            isci.yaz(f"Asama {no} KOSMADI ("
                     + ("bu aralikta koscak asama yok" if _bos
                        else f"adim araligi {baslanacak}-{bitis} ile "
                             "sinirli; kullanicinin secimi") + ").")
            continue
        if isci.iptal_mi():
            raise Iptal()
        bayraklar = ["--hedef", hedef_istegi]
        if no == 1:
            bayraklar += ["--input-file", str(smi)] + hizli
        elif no == 2:
            # A69: kullanicinin test secimi YALNIZCA asama 2'ye gidiyor --
            # kapi da, ADMET uc noktalari da, ilac benzerligi etiketleri de
            # orada hesaplaniyor. Bayraklari `testler.bayraklar()` uretiyor;
            # isci kendi dize kurmuyor ki kayitla ayrismasin.
            bayraklar += T.bayraklar(dogrulanan.get("testler")) + hizli
        elif no == 3:
            # --top-n: KULLANICININ molekullerinin HEPSI yerlestirilsin.
            # Varsayilan davranis bir TARAMA'nin ust dilimini secer; burada
            # eleme degil kontrol isteniyor.
            bayraklar += ["--top-n", str(len(ligandlar))] + hizli
        elif no == 5:
            bayraklar += ([] if isci.gnina else ["--skip-gnina"]) + hizli
        elif no == 6:
            # Bos liste = "yan hedef taramasi istemiyorum" (None'dan FARKLI).
            if yan is not None and not yan:
                bayraklar += ["--yan-hedef-yok"]
        elif no == 7:
            bayraklar += ["--baslik", "Is kuyrugundan kosan tarama", "--colab-yok"]
        else:
            bayraklar += hizli
        # A70: ek kosumun kendi bayraklari (asama 5'te --yalniz-gnina).
        # Zincirin DISINDA, cunku her asamaya bakmasi gerekiyor.
        bayraklar += EK.bayraklar(_ek, no)
        # A70: ANA KOSUMUN SIRALAMASINI SAKLA. Asama 6 consensus_ranking.csv'yi
        # uzerine yaziyor; kopyalamasaydik ek kosum ana kosumun siralamasini
        # YOK EDERDI. Arat'in karari: iki siralama da gorunur, eskisi
        # "Gelismis" altinda ve kapali.
        if _ek and no == 6:
            try:
                _ad = EK.onceki_siralamayi_sakla(
                    hedef_kokunu_bul(isci.kaynak, ortam, isci.kok, hedef)
                    / "results")
                isci.yaz("Ana kosumun siralamasi saklandi: "
                         + (_ad or "saklanacak siralama YOK"))
            except OSError as _exc:
                # Kosumu DUSURMUYOR ama sessiz de kalmiyor: o zaman sonuc
                # sayfasinda eski siralama GORUNMEYECEK demektir.
                isci.uyarilar.append(
                    f"Ana kosumun siralamasi saklanamadi ({_exc}); sonuc "
                    "sayfasinda CNN'siz siralama gorunmeyecek.")
                isci.yaz("  ! " + isci.uyarilar[-1])
        # A71: EK KOSUMDA, numarali olmayan ek analiz betigi kendi
        # asamasindan ONCE kosuyor (yan hedef yerlestirmesi asama 6'dan
        # once olmali: isaretlemeyi asama 6 yapiyor).
        _onceki = EK.asama_oncesi_betik(_ek, no)
        if _onceki:
            _yanlar = yan or list((_ek.get("yan_hedefler") or []))
            if _yanlar:
                _rc = isci.asama_kostur(
                    _onceki, ["--hedef", hedef_istegi, "--yan",
                              ",".join(_yanlar)],
                    no, f"Yan hedeflere dogrudan yerlestirme (asama {no} "
                        "oncesi)", max(10, yuzde - 20), ortam, zorunlu=False)
                if _rc not in (0, None):
                    isci.uyarilar.append(
                        f"Ek kosumun yan hedef yerlestirmesi KOSAMADI "
                        f"(cikis {_rc}); isaretleme eski yola duser.")
                    isci.yaz("  ! " + isci.uyarilar[-1])
            else:
                # SESSIZ KALMIYOR: yan hedef ek kosumu istenip hicbir hedef
                # gelmediyse, kosum "yapildi" gorunup hicbir sey olcmezdi.
                isci.uyarilar.append(
                    "Yan hedef ek kosumu istendi ama HICBIR yan hedef "
                    "gelmedi; yerlestirme yapilmadi.")
                isci.yaz("  ! " + isci.uyarilar[-1])
        if no == 4 and yan and not _ek and not _yan_ayni:
            # SESSIZ KALMIYOR: kullanici yan hedef SECTI ama "ayri kosumda"
            # dedi. Bu kosumda olculmeyecek; sonucta "hic olculmedi"
            # cikacak ve sebebini bilmeli.
            isci.uyarilar.append(
                "Yan hedef yerlestirmesi BU KOSUMDA YAPILMADI: 'Ek "
                "analizler' sekmesinde 'Ayri kosumda' secildi. Bu kosumun "
                "sonucunda yan hedefler 'hic olculmedi' cikacak; olcum icin "
                "bu is bitince ek kosum birak.")
            isci.yaz("  ! " + isci.uyarilar[-1])
        t0 = time.time()
        isci.asama_kostur(betik, bayraklar, no, f"Asama {no} — {ad}", yuzde, ortam)
        sureler[str(no)] = round(time.time() - t0, 1)

        # A71 / A21(a): YAN HEDEFE DOGRUDAN YERLESTIRME.
        #
        # Asama 4'ten HEMEN SONRA, asama 6'dan ONCE kosuyor: adaylar
        # asama 4'te yerlesmis olmali (yan hedefe gonderilecek molekuller
        # oradan geliyor) ve etiket tablolari asama 6 isaretlemeyi
        # yapmadan once hazir olmali.
        #
        # ISLEMCI isi, GPU gerekmez (A71 madde 3): GPU'lu bir oturumda
        # kosmasi gerekmiyor, kisitli ucretsiz GPU kotasini harcamasin.
        # A71: "ayri kosumda" secildiyse ana kosumun ICINDE kosmuyor;
        # kullanici sonradan ikinci bir is birakiyor. Alan gonderilmemisse
        # varsayilan "ayni", yani bugunku davranis degismiyor.
        _yan_ayni = EK.ayni_kosumda_mi(
            dogrulanan.get("ek_analizler"), "yan_hedef")
        if no == 4 and yan and not _ek and _yan_ayni:
            _ty = time.time()
            _rc = isci.asama_kostur(
                "yan_hedef_kosumu.py",
                ["--hedef", hedef_istegi, "--yan", ",".join(yan)],
                4, "Yan hedeflere dogrudan yerlestirme (A21/a)", 70, ortam,
                zorunlu=False)
            sureler["4y"] = round(time.time() - _ty, 1)
            # ZORUNLU DEGIL: yan hedef dusunce ana kosum devam etsin.
            # Ama SESSIZ de kalmiyor -- dusmusse isaretleme eski yola
            # duser ve "hic olculmedi" cikar; kullanici bunu bilmeli.
            if _rc not in (0, None):
                isci.uyarilar.append(
                    "Yan hedeflere dogrudan yerlestirme KOSAMADI "
                    f"(cikis {_rc}); yan hedef isaretlemesi eski yola "
                    "duser ve buyuk olasilikla 'hic olculmedi' cikar.")
                isci.yaz("  ! " + isci.uyarilar[-1])
        # Her asamadan SONRA devam paketi birakiliyor. Asama icinde degil:
        # en uzun adim (4) saatler surer ama ortasinda tutarli bir ara
        # durum yoktur; `kismi_kayit.py`'nin `yarim/` klasoru zaten pakete
        # giriyor, yani o asamanin yarisi da korunuyor.
        devam_paketi_yaz(isci, hedef)

    # Ligand defteri: "hicbir ligand sessizce dusmez" degismezi. Asama 7 de
    # uretiyor ama yoksa burada acikca uretelim; ozet bu dosyaya dayaniyor.
    isci.asama_kostur("ligand_defteri.py", ["--hedef", hedef_istegi], 7,
                      "Ligand defteri (her molekulun akibeti)", 97, ortam,
                      zorunlu=False)
    return {"sureler": sureler, "ortam": ortam}


def hedef_istegini_hazirla(isci: "Isci", dogrulanan: Dict[str, Any]) -> str:
    """Asamalara verilecek `--hedef` degeri. Ozel hedefse tanimi YAZAR.

    Kullanici bir DOSYA ya da YOL gondermedi; dogrulanmis alanlar geldi
    (bkz. `ozel_hedefi_dogrula`). Tanim dosyasini burada, iscinin KENDI
    calisma klasorunde uretiyoruz ve asamalara onun yolunu veriyoruz.
    Disaridan gelen bir yol hicbir zaman acilmiyor.

    Iki kez cagrilabilir (cikti klasorunu sorarken ve kosarken); ayni
    dosyayi yeniden yazmak zararsizdir, icerik aynidir.
    """
    hedef = dogrulanan["hedef"]
    ozel = dogrulanan.get("ozel_hedef")
    if not ozel:
        return hedef
    import hedefler as H  # noqa: PLC0415
    tanim = isci.kok / "ozel_hedefler" / f"{hedef}.json"
    if not tanim.exists():
        H.json_yaz(H.Hedef.from_dict(ozel), tanim)
        isci.yaz(f"Ozel hedef tanimi yazildi -> {tanim}")
    return str(tanim)


def hedef_kokunu_bul(kaynak: Path, ortam: Dict[str, str], kok: Path,
                     hedef: str) -> Path:
    """Hedefin cikti klasoru. CEVABI `config.py` VERIR, biz tahmin etmeyiz.

    `config.HEDEF_KOK` her zaman `<kok>/<hedef>` DEGILDIR: varsayilan hedefte
    eski "duz duzen" (hedef klasoru olmayan) hala destekleniyor
    (`config._duzen_koku`). Kurali burada bir daha yazsaydik, config degisince
    isci sessizce YANLIS klasore bakardi ve "sonuc uretilmedi" derdi. Bu
    yuzden alt surece soruyoruz; sorulamazsa bilinen kurala dusuyoruz.
    """
    try:
        r = subprocess.run(
            [sys.executable, "-I", "-X", "utf8", "-c",
             "import sys; sys.path.insert(0, 'src')\n"
             "import config; print(config.HEDEF_KOK)"],
            cwd=str(kaynak), env=ortam, capture_output=True, timeout=120)
        yol = r.stdout.decode("utf-8", "replace").strip().splitlines()
        if r.returncode == 0 and yol:
            return Path(yol[-1])
    except (OSError, subprocess.SubprocessError):
        pass
    return kok / hedef


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="OnkoSilico is kuyrugu iscisi (A43)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Ornek:\n"
               '  python src/is_isci.py --eslestirme "ABCD-EFGH-JKMN.9QRS-..."')
    ap.add_argument("--eslestirme", required=True, metavar="KOD.ANAHTAR",
                    help="sayfanin gosterdigi eslestirme dizesi")
    ap.add_argument("--sunucu", default=VARSAYILAN_SUNUCU)
    ap.add_argument("--kok", default=None,
                    help="kosum klasoru (varsayilan: ONKO_ROOT ya da ./is_kosumu)")
    ap.add_argument("--kaynak", default=str(KAYNAK_KOK),
                    help="depo kokku (asama betiklerinin yeri)")
    ap.add_argument("--tam", action="store_true",
                    help="HIZLI MOD KAPALI: tam epoch, tam ChEMBL, exhaustiveness 16 "
                         "(cok daha yavas, yayina uygun)")
    ap.add_argument("--gnina", action="store_true",
                    help="CNN yeniden skorlama (GPU + ~1.9 GB indirme ister)")
    ap.add_argument("--yoklama-sn", type=int, default=15,
                    help="sunucuya kac saniyede bir sorulacak (en az 5)")
    ap.add_argument("--bekle-dakika", type=float, default=60.0,
                    help="girdi gelmezse en fazla bu kadar beklenir")
    ap.add_argument("--yalniz-dogrula", action="store_true",
                    help="girdiyi indir ve denetle, HICBIR SEY kosturma")
    # A71 madde 8: ELLE YUKLEME YOLU. Yalnizca EK KOSUMDA anlamli.
    ap.add_argument("--ana-paket", default=None, metavar="ZIP",
                    help="EK KOSUM: ana kosumun sonuc zip'ini sunucudan "
                         "degil BU DOSYADAN oku (7 gunu gecmis is ya da "
                         "baska bilgisayarda indirilmis sonuc icin)")
    args = ap.parse_args(argv)

    try:
        kod, anahtar = SIFRE.eslestirme_coz(args.eslestirme)
    except ValueError as e:
        print(f"HATA: eslestirme dizesi okunamadi -- {e}", file=sys.stderr)
        return 2
    _, isci_tok = SIFRE.belirtecler(anahtar)
    s = Sunucu(args.sunucu, kod, isci_tok)
    kok = Path(args.kok or os.environ.get("ONKO_ROOT") or (Path.cwd() / "is_kosumu"))
    kaynak = Path(args.kaynak).resolve()

    print(f"is kodu  : {kod}")
    print(f"sunucu   : {s.adres}")
    print(f"kaynak   : {kaynak}")
    print(f"kosum    : {kok}")
    print(f"mod      : {'TAM' if args.tam else 'HIZLI (model zayif)'}")
    print(f"CNN      : {'acik' if args.gnina else 'KAPALI (PLIP yine kosar)'}")
    # ANAHTAR EKRANA BASILMAZ: Colab ciktisi defterle birlikte paylasilabilir
    # ve anahtari goren icerigi acar.

    isci = Isci(s, anahtar, kaynak, kok, hizli=not args.tam, gnina=args.gnina,
                yoklama_sn=args.yoklama_sn,
                ana_paket=Path(args.ana_paket) if args.ana_paket else None)
    if isci.ana_paket is not None:
        print(f"ana paket: {isci.ana_paket} (ELLE -- sunucuya gidilmiyor)")

    # --- 1) isi bekle ------------------------------------------------------
    bitis = time.time() + args.bekle_dakika * 60
    while True:
        y = s.yoklama()
        durum = y.get("durum")
        if durum == "iptal":
            print("Bu is IPTAL EDILMIS; yapilacak bir sey yok.")
            return 0
        if durum in ("bitti", "hata"):
            print(f"Bu is zaten '{durum}' durumunda; yeniden kosturulmuyor. "
                  "Yeni bir is birakmak icin sayfaya don.")
            return 0
        # `and not ...`: bu dongu girdi gelene kadar donuyor; uyari her
        # turda bir kez daha eklenmesin (ozette ayni cumle onlarca kez
        # gorunurdu).
        if durum == "calisiyor" and not any(
                u.startswith("Is 'calisiyor'") for u in isci.uyarilar):
            isci.uyarilar.append(
                "Is 'calisiyor' durumundayken alindi: ya onceki isci (Colab "
                "oturumu) kapandi ya da ayni is iki yerde kosuyor. Bu isci "
                "bastan kosturuyor.")
            print("!! " + isci.uyarilar[-1])
        if y.get("girdi_var"):
            break
        if time.time() > bitis:
            print("Girdi gelmedi (sayfa isi tamamlamamis olabilir); vazgecildi.")
            return 1
        bekle = max(args.yoklama_sn, int(y.get("onerilen_bekle_sn") or 15))
        print(f"girdi bekleniyor... ({bekle} sn sonra yeniden)")
        time.sleep(bekle)

    # --- 2) girdiyi indir, coz, DOGRULA ------------------------------------
    print("\ngirdi indiriliyor ve cozuluyor...")
    try:
        duz = SIFRE.coz(anahtar, "girdi", s.girdi_oku())
        girdi = json.loads(duz.decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        print(f"HATA: girdi cozulemedi -- {e}", file=sys.stderr)
        print("Eslestirme dizesini eksiksiz yapistirdigindan emin ol.", file=sys.stderr)
        return 2

    sys.path.insert(0, str(kaynak / "src"))
    try:
        import hedefler as H  # noqa: PLC0415
        import config as CFG  # noqa: PLC0415
        katalog = list(H.KATALOG.keys())
        yan_varsayilan = tuple(CFG.YAN_HEDEFLER)
        parti_tavani = int(CFG.MAX_LIGAND_PER_KOSUM)
        # A57: kisa provanin SAYILARI uyari metninde geciyor; elle yazilsa
        # config degisince metin yalan soylerdi.
        prova = dict(getattr(CFG, "SMOKE", {}) or {})
    except Exception as e:  # noqa: BLE001
        print(f"HATA: katalog okunamadi ({e}). Depo dogru klonlandi mi?",
              file=sys.stderr)
        return 2

    rdkit_ile = rdkit_var_mi()
    if not rdkit_ile:
        print("  (RDKit henuz kurulu degil; SMILES denetimi asama 0'dan SONRA "
              "yeniden yapilacak -- 'gecerli' diye VARSAYILMIYOR.)")
    try:
        d = girdiyi_dogrula(girdi, katalog, yan_varsayilan, rdkit_ile=rdkit_ile)
    except ValueError as e:
        mesaj = f"Girdi kabul edilmedi: {e}"
        print("HATA: " + mesaj, file=sys.stderr)
        isci.bildir(None, "Girdi denetimi", 0, mesaj, durum="hata")
        return 2

    print(f"hedef    : {d['hedef']}")
    print(f"molekul  : {len(d['ligandlar'])} gecerli, {len(d['dusen'])} reddedildi")
    print(f"yan hedef: {'secilmedi (varsayilan)' if d['yan_hedefler'] is None else (', '.join(d['yan_hedefler']) or 'KAPALI')}")
    # A69: SESSIZ AYAR OLMAZ. Varsayilandan ayrilan her secim ekrana ve
    # uyarilara giriyor; Colab'in ciktisina sonradan bakan kisi hangi
    # testlerin kosmadigini gormeli.
    _t_degisen = T.degisen_ayarlar(d.get("testler"))
    if _t_degisen:
        print("testler : VARSAYILANDAN AYRILDI -- " + "; ".join(_t_degisen))
        for _satir in T.kapali_ozeti(d.get("testler"), _hedef_cns_mi(d)):
            isci.uyarilar.append(_satir)
    else:
        print("testler : varsayilan (hepsi acik, kapi katalogtan)")
    # A68: adim araligi da ayni kurala tabi -- sessiz ayar olmaz.
    _ar = d.get("adim_araligi") or AA.varsayilan()
    if AA.varsayilan_mi(_ar):
        print("adimlar : varsayilan (bastan sona; devam paketi varsa "
              "kaldigi yerden)")
    else:
        print(f"adimlar : VARSAYILANDAN AYRILDI -- basla="
              f"{_ar.get('basla') if _ar.get('basla') is not None else 'kendiliginden'}"
              f", bitir={_ar.get('bitir')}")
        for _satir in AA.kapali_ozeti(_ar):
            print("          - " + _satir)
    # A57: derinligi SAYFA soyluyorsa onun dedigi gecerlidir; defterdeki kutu
    # yalnizca sayfanin bir sey demedigi iste (eski sayfa) gecerli kalir.
    # NEDEN sayfa kazaniyor: kosumu kuran kisi sayfada kuruyor, defterde
    # yalnizca dizeyi yapistiriyor. Ikisi celisirse kullanicinin GORDUGU
    # secim sayfadaki secimdir.
    if d["hizli_mod"] is None:
        print(f"derinlik : {'hizli (kisa prova)' if isci.hizli else 'tam kosum'}"
              " -- is bunu soylemedi, defterdeki kutudan alindi")
    else:
        if bool(d["hizli_mod"]) != bool(isci.hizli):
            isci.uyarilar.append(
                "Derinlik SAYFADAN geldi ve defterdeki kutudan farkliydi: "
                f"sayfa '{'hizli (kisa prova)' if d['hizli_mod'] else 'tam kosum'}' "
                f"dedi, defter '{'hizli' if isci.hizli else 'tam'}' diyordu. "
                "Sayfanin dedigi uygulandi.")
        isci.hizli = bool(d["hizli_mod"])
        print(f"derinlik : {'hizli (kisa prova)' if isci.hizli else 'tam kosum'}"
              " -- sayfadan geldi")
    if isci.hizli:
        isci.uyarilar.append(
            "KISA PROVA (hizli kip): yerlestirme kaba yapildi (exhaustiveness "
            f"{prova.get('exhaustiveness', '?')}), model "
            f"{prova.get('epochs', '?')} tur egitildi ve ogrenme kutuphanesi "
            f"{prova.get('max_cmnpd', '?')} molekule kirpildi. Cikan siralama "
            "BILIMSEL BIR SIRALAMA DEGILDIR; amaci boru hattinin calistigini "
            "gostermektir. Gercek sonuc icin sayfada 'Tam kosum' sec.")
    for u in d["uyarilar"]:
        print("  ! " + u)
    if args.yalniz_dogrula:
        print("\n--yalniz-dogrula verildi: hicbir sey kosturulmadi.")
        return 0

    isci.uyarilar.extend(d["uyarilar"])
    # DURUSTLUK: sayfa 1000 molekule izin veriyor, ama asama 1 bir kosumda en
    # fazla `config.MAX_LIGAND_PER_KOSUM` ligand isler ve kalanini KUYRUGA
    # yazar (sebep: donanim; olculen maliyet config.py icinde). Yani 1000
    # molekul gonderen kullanici bu kosumda ilk partinin sonucunu alir.
    # Bunu SOYLEMEDEN kosmak, eksik bir tabloyu tam gibi sunmak olurdu.
    if len(d["ligandlar"]) > parti_tavani:
        isci.uyarilar.append(
            f"{len(d['ligandlar'])} molekul gonderildi; bir kosumda en fazla "
            f"{parti_tavani} ligand isleniyor (donanim siniri). Bu is ILK "
            f"PARTIYI kapsar, kalan {len(d['ligandlar']) - parti_tavani} "
            "molekul kuyruga yazilir ve bu iste KOSMAZ. Tamami icin kalan "
            "partileri Colab'da `--parti 2`, `--parti 3` ... ile elle "
            "kosturman gerekir.")
        print("!! " + isci.uyarilar[-1])
    hedef_istegi = hedef_istegini_hazirla(isci, d)
    hedef_kok = hedef_kokunu_bul(
        kaynak, isci.ortam_kur(hedef_istegi, d["yan_hedefler"]), kok, d["hedef"])
    print(f"ciktilar : {hedef_kok}")

    # --- 3) kostur ---------------------------------------------------------
    t_basla = time.time()
    try:
        isci.bildir(0, "Baslangic", 1,
                    f"{len(d['ligandlar'])} molekul, hedef {d['hedef']}",
                    durum="calisiyor")
        sonuc = isi_kostur(isci, d)
    except Iptal:
        print("\nIS IPTAL EDILDI. Hicbir sonuc yazilmadi.")
        return 0
    except AsamaHatasi as e:
        print(f"\nHATA: {e}", file=sys.stderr)
        # RDKit asama 0'dan sonra kuruldu: SMILES'lar gercekten okunuyor mu
        # diye bir daha bakmadan 'hata' demeyelim -- ama asama zaten dustu.
        isci.bildir(e.asama, f"Asama {e.asama} basarisiz", None,
                    f"{e.betik} cikis kodu {e.kod}.\nSon satirlar:\n{e.kuyruk}",
                    durum="hata")
        _ozeti_yukle(isci, hedef_kok, d, {"hata": str(e)}, t_basla)
        return 1
    except ValueError as e:
        print(f"\nHATA: {e}", file=sys.stderr)
        isci.bildir(None, "Girdi denetimi", None, str(e), durum="hata")
        _ozeti_yukle(isci, hedef_kok, d, {"hata": str(e)}, t_basla)
        return 1
    except SunucuHatasi as e:
        print(f"\nHATA: sunucu -- {e.mesaj}", file=sys.stderr)
        return 1

    # --- 4) sonuc paketi, sonra ozet --------------------------------------
    # SIRA: once paket, sonra ozet. Paketleme sirasinda cikan uyarilar (paket
    # cok buyuk, yuklenemedi...) ozette GORUNSUN diye. Ozet tek kez yukleniyor:
    # 1 MB'lik bir blob'u iki kez gondermek istek butcesinden bosuna yer.
    isci.bildir(7, "Sonuc paketi", 98, "sonuc paketi hazirlaniyor (zip)")
    paket = kok / f"onkosilico_sonuc_{s.kod}.zip"
    try:
        boyut = sonuc_paketi(hedef_kok, kok / "isci_gunlukleri", paket)
        # A61/3a: poz dosyalari pakete girdi mi? Girmediyse SESSIZ
        # GECILMIYOR -- kullanici paketi acip "pozlar nerede" diye
        # aradiginda cevabi ozette bulsun.
        try:
            _pv, _py = poz_dosyalari(hedef_kok)
            if _py:
                isci.uyarilar.append(
                    "Yerlestirme pozlari pakete TAM girmedi; bulunamayan "
                    f"dosya(lar): {', '.join(_py)}. Pozlar olmadan 3B "
                    "goruntuleyici o kosumu gosteremez.")
                print("!! " + isci.uyarilar[-1])
        except Exception as e:  # noqa: BLE001
            isci.uyarilar.append(f"Poz dosyalari denetlenemedi ({e}).")
        sifreli = SIFRE.sifrele(anahtar, "sonuc", paket.read_bytes())
        if len(sifreli) > SONUC_TAVANI:
            isci.uyarilar.append(
                f"Sonuc paketi {boyut/1e6:.1f} MB; sunucu sinirinin "
                f"({SONUC_TAVANI/1048576:.0f} MiB) ustunde oldugu icin "
                f"YUKLENMEDI. Colab'da duruyor: {paket}")
            print("!! " + isci.uyarilar[-1])
        else:
            s.blob_yaz("sonuc", sifreli)
            print(f"sonuc yuklendi: {len(sifreli)/1e6:.1f} MB (sifreli)")
    except SunucuHatasi as e:
        isci.uyarilar.append(f"Sonuc paketi yuklenemedi: {e.mesaj}. "
                             f"Colab'da duruyor: {paket}")
        print("!! " + isci.uyarilar[-1])
    except (OSError, MemoryError, zipfile.BadZipFile) as e:
        isci.uyarilar.append(
            f"Sonuc paketi hazirlanamadi ({type(e).__name__}: {e}). Sonuclar "
            f"Colab'da duruyor: {hedef_kok}")
        print("!! " + isci.uyarilar[-1])

    _ozeti_yukle(isci, hedef_kok, d, sonuc, t_basla)
    isci.bildir(7, "Bitti", 100,
                f"{len(d['ligandlar'])} molekul, {round((time.time()-t_basla)/60)} dakika",
                durum="bitti")
    print("\nBITTI. Sayfa sonucu gosterecek.")
    return 0


def _hedef_cns_mi(d: Dict[str, Any]) -> bool:
    """Hedef beyinle ilgili mi? (kapi seridinin ve ozetin sordugu soru)

    Once kullanicinin KENDI ekledigi hedefin `cns` alanina, yoksa katalogun
    kendi kaydina bakiyor. Katalog okunamazsa False DONMUYOR -- False
    donmek "beyinle ilgili degil" demek olurdu ve beyin kapisi seridi
    sessizce kaybolurdu; bilinmiyorsa True donup serit YAZILIYOR, cunku
    fazladan bir uyari, eksik bir uyaridan iyidir.

    Bu yalnizca SAYFANIN sonuc ekrani icin: yayinlanan sayfadaki zorunlu
    serit asama 2'nin kendi kaydindan geliyor (`config.BBB_GEREKLI` ile
    hesaplanmis `kapali_ozeti`), yani orada tahmin yok. Buradaki dal zaten
    pratikte calismaz: `hedef` katalog anahtari olmak zorunda, yoksa is
    daha girdi denetiminde reddedilir.
    """
    ozel = d.get("ozel_hedef")
    if isinstance(ozel, dict) and "cns" in ozel:
        return bool(ozel.get("cns"))
    try:
        import hedefler as _H  # noqa: PLC0415
        h = _H.KATALOG.get(str(d.get("hedef")))
        if h is not None:
            return bool(h.cns)
    except Exception:  # noqa: BLE001
        return True
    return True


def _ozeti_yukle(isci: Isci, hedef_kok: Path, d: Dict[str, Any],
                 sonuc: Dict[str, Any], t_basla: float) -> None:
    """Ozeti kur, sifrele, yukle. Yuklenemezse is DUSMEZ, uyari basar."""
    try:
        ozet = ozet_uret(hedef_kok, d["ligandlar"], d["dusen"],
                         list(isci.uyarilar))
    except Exception as e:  # noqa: BLE001
        ozet = {"adaylar": [], "uyarilar": isci.uyarilar
                + [f"Ozet tablosu kurulamadi: {type(e).__name__}: {e}"]}
    ozet["kosum"] = {
        "hedef": d["hedef"],
        "yan_hedefler": d["yan_hedefler"],
        "hizli_mod": isci.hizli,
        # A69: SAYFA, KOSUMUN HANGI AYARLARLA YAPILDIGINI BURADAN OKUYOR.
        # Secimi ozete yazmasaydik, sayfa kendi form durumuna bakardi --
        # oysa gecerli olan, iscinin GERCEKTEN uyguladigidir (bir alan
        # reddedilmis olabilir).
        "testler": d.get("testler") or T.varsayilan(),
        "testler_kapali_ozeti": T.kapali_ozeti(
            d.get("testler"), bool(_hedef_cns_mi(d))),
        # A68: hangi asamalarin KOSTUGU. Sayfa "asama 5-7 kosmadi" diye
        # yazabilsin diye ozete giriyor; kosumun kendi kaydi, formun
        # durumu degil. Koscak asamalar ozete GERCEKTEN kosulandan
        # cikariliyor: `asama_sureleri_sn` her kosan asama icin bir satir.
        # A70: bu bir EK KOSUM mu? Sayfa iki siralamayi birbirine
        # karistirmasin diye kosumun kendi kaydinda duruyor.
        "ek_kosum": (dict(d["ek_kosum"]) if d.get("ek_kosum") else None),
        "ek_kosum_ozeti": [x for x in EK.ozet(d.get("ek_kosum")) if x],
        "adim_araligi": d.get("adim_araligi") or AA.varsayilan(),
        "adim_araligi_ozeti": AA.kapali_ozeti(d.get("adim_araligi")),
        "kosan_asamalar": sorted(int(k) for k in
                                 (sonuc.get("sureler") or {})),
        "cnn_yeniden_skorlama": isci.gnina,
        "dakika": round((time.time() - t_basla) / 60, 1),
        "asama_sureleri_sn": sonuc.get("sureler", {}),
    }
    if "hata" in sonuc:
        ozet["kosum"]["hata"] = sonuc["hata"]
    ham = json.dumps(ozet, ensure_ascii=False).encode("utf-8")
    try:
        sifreli = SIFRE.sifrele(isci.anahtar, "ozet", ham)
        if len(sifreli) > OZET_TAVANI:
            # Tabloyu kisalt: uyarilar ve kunye kalsin, satirlar azalsin.
            ozet["uyarilar"].append(
                f"Ozet {len(sifreli)/1e6:.2f} MB ile sunucu tavanini asti; "
                "tablo ilk 50 satira indirildi. Tamami sonuc paketinde.")
            ozet["adaylar"] = ozet["adaylar"][:50]
            sifreli = SIFRE.sifrele(isci.anahtar, "ozet",
                                    json.dumps(ozet, ensure_ascii=False).encode("utf-8"))
        isci.s.blob_yaz("ozet", sifreli)
        print(f"ozet yuklendi: {len(ozet['adaylar'])} satir, "
              f"{len(ozet['uyarilar'])} uyari")
    except SunucuHatasi as e:
        print(f"!! ozet yuklenemedi: {e.mesaj}")


if __name__ == "__main__":
    sys.exit(main())
