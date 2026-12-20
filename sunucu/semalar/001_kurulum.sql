-- OnkoSilico devam kodu alicisi — D1 semasi (surum 1).
--
-- NE SAKLANIYOR: yalnizca DIZIN bilgisi. Molekuller, skorlar ve pozlar
-- R2'de duruyor; bu tablolarda molekul adi, SMILES ya da skor YOKTUR.
--
-- NE SAKLANMIYOR: IP adresi, tarayici bilgisi, e-posta, hesap. Hesap yok;
-- kullanicinin kimligi devam kodundan ibaret (A41/6).

CREATE TABLE IF NOT EXISTS oturum (
  kod            TEXT PRIMARY KEY,         -- kullanicinin yazdigi devam kodu
  yazma_ozeti    TEXT NOT NULL,            -- yazma anahtarinin SHA-256'si
  hedef          TEXT NOT NULL,            -- egfr, vegfr2, ...
  kapsam         TEXT NOT NULL,            -- ara / sonuc / devam
  parca_sayisi   INTEGER NOT NULL,         -- paketin kac parcaya bolundugu
  bildirilen     INTEGER NOT NULL,         -- istemcinin bildirdigi toplam bayt
  yuklenen       INTEGER NOT NULL DEFAULT 0,
  tamam          INTEGER NOT NULL DEFAULT 0,
  olusturma      INTEGER NOT NULL,         -- unix saniye
  biter          INTEGER NOT NULL          -- unix saniye; bundan sonra silinir
);

-- Suresi dolanlari aramak her istekte oluyor; indeks olmadan tam tarama olur.
CREATE INDEX IF NOT EXISTS oturum_biter ON oturum (biter);

-- Her parcanin kaydi. Istemcinin bildirdigi SHA-256 BURADA saklanir ve
-- INDIRIRKEN ISTEMCI dogrular. Sunucu dogrulamaz, cunku 90 MB'lik bir
-- parcayi Worker'da ozetlemek ucretsiz plandaki 10 ms islemci butcesini
-- kat kat asar. Bu bir eksiklik degil, bilincli yer degisimi: bozulma yine
-- yakalanir, yalnizca indiren tarafta yakalanir.
CREATE TABLE IF NOT EXISTS parca (
  kod      TEXT NOT NULL,
  sira     INTEGER NOT NULL,
  boyut    INTEGER NOT NULL,
  ozet     TEXT NOT NULL,                  -- istemcinin bildirdigi sha256
  PRIMARY KEY (kod, sira)
);

-- Toplam depolama sayaci. Neden SUM() ile hesaplanmiyor: her yeni oturum
-- isteginde butun tabloyu toplamak, oturum sayisi buyudukce D1'in gunluk
-- satir okuma butcesini yer. Tek satirlik sayac O(1). Sayacin kaymasina
-- karsi `/v1/bakim/sayac-duzelt` ucu var (yonetici anahtari ister).
CREATE TABLE IF NOT EXISTS sayac (
  ad    TEXT PRIMARY KEY,
  deger INTEGER NOT NULL
);

INSERT OR IGNORE INTO sayac (ad, deger) VALUES ('toplam_bayt', 0);
