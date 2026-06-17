# CLAUDE.md - Proje Rehberi

Bu repo, Flexiva personelleri icin aylik performans karnesi PDF'leri uretir.
Guncel durum itibariyla uygulamanin veri kontrati SQL view katmani uzerinden tanimlanmistir.

## 1. Mimari

Veri akisi:

1. `vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current` + `Metraj_Atik_Analiz_Tablosu`
2. `vw_Personel_Karne_Gunluk`
3. `vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current`
4. `vw_Personel_Karne_Aylik`
5. `src/data_fetcher.py`
6. `src/pdf_generator.py`
7. `main.py`

Temel ilke:

- Python katmani kaynak tablolardan degil, yalnizca view'lardan okur.
- Prim current/son versiyon secimi prim hesaplama projesinin `vw_Toc_Prim_Sistemi_*_Current` view katmaninda tutulur.

## 2. View'lar

### `sql/create_view_karne_gunluk.sql`

- View adi: `vw_Personel_Karne_Gunluk`
- Taban kaynak: `vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current`
- Lokal `ROW_NUMBER()` ile prim versiyon secimi yapmaz; current secimi prim projesindeki view'dan gelir.
- Metraj ve makine toplamlari: `Metraj_Atik_Analiz_Tablosu`
- Join tipi: `LEFT JOIN`

Bu kritik tasarimdir. Gunluk karnede satirin kaybolmamasi icin taban kayit isci ozetten gelmelidir.

### `sql/create_view_karne_aylik.sql`

- View adi: `vw_Personel_Karne_Aylik`
- Taban kaynak: `vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current`
- Lokal `ROW_NUMBER()` ile prim versiyon secimi yapmaz; current secimi prim projesindeki view'dan gelir.
- Her donem ve isci icin tek satir uretir
- `Toplam_Tahmini_Agirlik_Kg` kolonu `Uretim_Agirlik_Kg` adiyla expose edilir ("tahmini" kelimesinden kacinmak icin)

View mantigi degistiginde script SSMS'de tekrar calistirilmalidir.

## 3. Python Katmani

### `src/data_fetcher.py`

- `get_daily_data()` -> `vw_Personel_Karne_Gunluk`
- `get_monthly_summary()` -> `vw_Personel_Karne_Aylik`
- `get_cumulative_negative_prim()` -> `vw_Personel_Karne_Aylik`
- `get_all_workers()` -> `vw_Personel_Karne_Aylik`

### `src/db_connector.py`

- `pyodbc` ile baglanir
- named instance ortamlari icin `Network=dbmslpcn` fallback dener

### `src/pdf_generator.py`

- tek sayfa A4 landscape PDF uretir
- gunluk tablo + aylik ozet + net prim hesaplamasi bolumlerini cizer
- toplam satirinda kaybedilen primleri signed toplama dahil eder

### `main.py`

- `--isci` ve `--tumIsci` modlarini destekler
- blacklist kontrolu yapar
- toplu calismada birlesik PDF olusturur

## 4. Blacklist

Kaynak:

- `config.json` -> `karne.kara_liste_isciler`

Davranisi:

- blacklist'teki isciler `--tumIsci` sonuc listesine alinmaz
- `--isci` ile dogrudan cagri yapilsa bile PDF uretilmez
- isim eslesmesi normalize edilerek yapilir

## 5. Audit

Script:

- `audit/audit_karne_end_to_end.py`

Kontroller:

- gunluk view satir eslesmesi
- aylik view satir eslesmesi
- view alan dogrulugu
- fetcher katmaninin view kullanim zorunlulugu
- kritik gosterim uyumsuzluklari

Cikti:

- `audit/outputs/audit_karne_end_to_end.txt`

## 6. Bilinen Semantik Not

`Sure_Verimliligi_Pct` bazi satirlarda `%100` ustune cikabilir.

Bu alan su an isci doluluk metrigi olmaktan cok, isciye bagli makine calisma yukunun vardiya suresine oranina benzer davranir. Veri kaybi degildir; is kurali ve adlandirma konusu olarak ele alinmalidir.

## 7. Degisiklik Kurali

Gunluk alan degisecekse:

1. `sql/create_view_karne_gunluk.sql`
2. Gerekirse `src/data_fetcher.py`
3. Gerekirse `src/pdf_generator.py`
4. `python audit/audit_karne_end_to_end.py`

Aylik alan degisecekse:

1. `sql/create_view_karne_aylik.sql`
2. Gerekirse `src/data_fetcher.py`
3. Gerekirse `src/pdf_generator.py`
4. `python audit/audit_karne_end_to_end.py`

## 8. Son Dogrulama Durumu

2026-03-12 itibariyla:

- gunluk view ve aylik view olusturuldu
- uygulama yalnizca view'lardan veri okuyor
- blacklist aktif
- toplu PDF uretimi Ocak 2026 icin basariyla calistirildi
- audit sonucunda kritik `FAIL` kalmadi
