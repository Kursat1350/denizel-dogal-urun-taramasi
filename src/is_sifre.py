# -*- coding: utf-8 -*-
"""Is kuyrugu sifreleme — Python tarafi (DUZELTILECEKLER A43).

Tarayici modulu `docs/hesapla-sifre.js` ile AYNI bicimi okur ve yazar; ikisinin
uyumu `tests/test_is_kuyrugu.py` icinde iki yonlu denetlenir. Bu dosyayi Colab iscisi (`src/is_isci.py`) kullanir.

Bicim (surum 1):  [0x01] [IV: 12 bayt] [sifreli metin + 16 bayt GCM etiketi]
Ek veri (AAD) = "onkosilico/v1/<ad>".

`cryptography` paketi gerekir (Colab'da kurulu gelir; yerel WSL ortaminda
YOKTU, 23 Aralik 2026). Eksikse acik bir hata verir, sessizce atlamaz.
"""
import hashlib
import re

ALFABE = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"   # Crockford base32
SURUM = 1
IV_BAYT = 12
ANAHTAR_HANE = 52


def _aesgcm():
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError as e:  # pragma: no cover
        raise RuntimeError(
            "Sifreleme icin 'cryptography' paketi gerekli (pip install cryptography)."
        ) from e
    return AESGCM


def base32_kodla(bayt: bytes) -> str:
    bit = deger = 0
    s = []
    for b in bayt:
        deger = (deger << 8) | b
        bit += 8
        while bit >= 5:
            s.append(ALFABE[(deger >> (bit - 5)) & 31])
            bit -= 5
        deger &= (1 << bit) - 1
    if bit:
        s.append(ALFABE[(deger << (5 - bit)) & 31])
    return "".join(s)


def base32_duzelt(metin: str) -> str:
    """Crockford base32 normalizasyonu (tarayicidaki `base32_duzelt` ile AYNI).

    Kullanici anahtari ELLE yaziyor ya da yapistiriyor. Alfabede I, L, O, U
    YOK; ama goz "1"i "l", "0"i "O" okur. Crockford'un kendi kurali bu
    dordunu cozerken esleme sayar: I/L -> 1, O -> 0. (U hicbir seye
    eslenmez: kasitli.) Tire, bosluk ve noktalama atilir, kucuk harf buyur.
    """
    temiz = re.sub(r"[^0-9A-Z]", "", str(metin).upper())
    return temiz.replace("I", "1").replace("L", "1").replace("O", "0")


def base32_coz(metin: str) -> bytes:
    temiz = base32_duzelt(metin)
    if len(temiz) != ANAHTAR_HANE:
        raise ValueError(f"Anahtar {ANAHTAR_HANE} karakter olmali, {len(temiz)} geldi.")
    bit = deger = 0
    cikti = bytearray()
    for h in temiz:
        # NEDEN ayri denetim: `ALFABE.index` bulamazsa "substring not found"
        # der; kullaniciya bunu gostermek bir sey anlatmaz.
        if h not in ALFABE:
            raise ValueError(f"Anahtarda gecersiz karakter: {h}")
        deger = (deger << 5) | ALFABE.index(h)
        bit += 5
        if bit >= 8:
            cikti.append((deger >> (bit - 8)) & 255)
            bit -= 8
        deger &= (1 << bit) - 1
    if deger != 0:
        raise ValueError("Anahtar bozuk (son karakter tutmuyor).")
    return bytes(cikti)


def eslestirme_coz(dize: str):
    """'KOD.ANAHTAR' -> (kod, anahtar_bayt)."""
    parca = str(dize).strip().split(".")
    if len(parca) != 2:
        raise ValueError("Eslestirme dizesi 'KOD.ANAHTAR' biciminde olmali.")
    kod = base32_duzelt(parca[0])
    if len(kod) != 12:
        raise ValueError("Is kodu 12 karakter olmali.")
    return kod, base32_coz(parca[1])


def eslestirme_dizesi(kod: str, anahtar: bytes) -> str:
    """(kod, anahtar) -> 'KOD.ANAHTAR' (dortlu gruplar, tireli).

    Tarayicidaki `eslestirme_dizesi` ile ayni dizeyi uretir; isci kendi
    aldigi dizeyi gunluge basarken bunu kullanmaz (anahtar gunluge
    yazilmaz), ama testler iki tarafin ayni dizeyi urettigini denetler.
    """
    def grupla(s: str) -> str:
        return "-".join(s[i:i + 4] for i in range(0, len(s), 4))
    return grupla(kod) + "." + grupla(base32_kodla(anahtar))


def _turet(anahtar: bytes, etiket: str) -> bytes:
    return hashlib.sha256(anahtar + b"onkosilico/v1/" + etiket.encode("utf-8")).digest()


def belirtecler(anahtar: bytes):
    """(yaz_tok, isci_tok) onaltilik metin olarak."""
    return _turet(anahtar, "yaz").hex(), _turet(anahtar, "isci").hex()


def sifrele(anahtar: bytes, ad: str, duz: bytes) -> bytes:
    import os
    iv = os.urandom(IV_BAYT)
    ct = _aesgcm()(_turet(anahtar, "aes")).encrypt(
        iv, duz, ("onkosilico/v1/" + ad).encode("utf-8"))
    return bytes([SURUM]) + iv + ct


def coz(anahtar: bytes, ad: str, bayt: bytes) -> bytes:
    if len(bayt) < 1 + IV_BAYT + 16:
        raise ValueError("Sifreli veri cok kisa.")
    if bayt[0] != SURUM:
        raise ValueError(f"Bilinmeyen sifre surumu: {bayt[0]}")
    iv, ct = bayt[1:1 + IV_BAYT], bayt[1 + IV_BAYT:]
    try:
        return _aesgcm()(_turet(anahtar, "aes")).decrypt(
            iv, ct, ("onkosilico/v1/" + ad).encode("utf-8"))
    except Exception as e:
        # Tek mesaj: yanlis anahtar, bozulma ve yanlis blob ayirt edilemesin.
        raise ValueError("Cozulemedi: anahtar yanlis ya da veri bozulmus.") from e
