-- OnkoSilico is kuyrugu — D1 semasi (surum 2, EK; 001'e dokunmaz).
--
-- NE ISE YARIYOR (DUZELTILECEKLER A43): ana sitedeki sayfa, kullanicinin
-- KENDI Colab'inda kosan bir isci icin is birakir ve ilerlemeyi/sonucu geri
-- okur. Sunucu yalnizca SIFRELI baytlari tasir.
--
-- NE SAKLANIYOR: durum (bekliyor/calisiyor/bitti/hata/iptal), isciden son
-- haber zamani, boyutlar ve SIFRELI bir ilerleme metni.
--
-- NE SAKLANMIYOR (bilerek): hedef adi, molekul, SMILES, skor, ayar, sonuc.
-- Hepsi tarayicida sifrelenmis baytlarin ICINDE; sifre anahtari bu sunucuya
-- hic gelmiyor. Hedef adi bile burada yok, cunku hangi reseptor uzerinde
-- calisildigi de bir bilgidir.
--
-- Yetki: iki anahtar, ikisi de sifre anahtarindan TURETILMIS ve sunucuya
-- yalnizca ozeti (SHA-256) gelir. Bir ozetten anahtar geri cikmaz.
--   yaz_*   : sayfanin (tarayicinin) yetkisi
--   isci_*  : Colab iscisinin yetkisi

CREATE TABLE IF NOT EXISTS is_kaydi (
  kod          TEXT PRIMARY KEY,
  yaz_ozeti    TEXT NOT NULL,
  isci_ozeti   TEXT NOT NULL,
  durum        TEXT NOT NULL DEFAULT 'bekliyor',
  ilerleme     TEXT,                       -- SIFRELI (base64), en fazla 4096 karakter
  son_yoklama  INTEGER,                    -- unix saniye; isci en son ne zaman haber verdi
  girdi_boyut  INTEGER NOT NULL DEFAULT 0, -- bayt (sifreli)
  ozet_boyut   INTEGER NOT NULL DEFAULT 0,
  sonuc_boyut  INTEGER NOT NULL DEFAULT 0,
  olusturma    INTEGER NOT NULL,
  biter        INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS is_kaydi_biter ON is_kaydi (biter);
