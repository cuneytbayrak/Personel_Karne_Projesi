# Personel Karne Projesi

Flexiva personelleri icin aylik performans karnesi PDF'leri ureten Python projesi.

## Ozet

Bu repo, prim sisteminin current view katmanini iki karne SQL view'u uzerinden okuyup her isci icin tek sayfalik A4 yatay PDF karne uretir.

Guncel veri akisi:

1. `vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current` + `Metraj_Atik_Analiz_Tablosu`
2. `vw_Personel_Karne_Gunluk`
3. `vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current`
4. `vw_Personel_Karne_Aylik`
5. `src/data_fetcher.py`
6. `src/pdf_generator.py`
7. `main.py`

Uygulama gunluk ve aylik prim verisini dogrudan versiyonlu prim tablolarindan degil, prim projesinin current view'lari uzerinden okur.

## Proje Yapisi

```text
Personel_Karne_Projesi/
|-- main.py
|-- config.json
|-- requirements.txt
|-- CLAUDE.md
|-- audit/
|   `-- audit_karne_end_to_end.py
|-- sql/
|   |-- create_view_karne_gunluk.sql
|   `-- create_view_karne_aylik.sql
`-- src/
    |-- db_connector.py
    |-- data_fetcher.py
    `-- pdf_generator.py
```

## Veri Kaynaklari

Kaynak view ve tablolar:

- `[VAT_DWH].[dbo].[Metraj_Atik_Analiz_Tablosu]`
- `[VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current]`
- `[VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current]`

Uygulamanin okudugu view'lar:

- `[VAT_DWH].[dbo].[vw_Personel_Karne_Gunluk]`
- `[VAT_DWH].[dbo].[vw_Personel_Karne_Aylik]`

### `vw_Personel_Karne_Gunluk`

Vardiya bazli karne verisini uretir.

- Taban kayit: `vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current`
- Son versiyon/current secimi: prim hesaplama projesindeki current view katmani
- Metraj ve makine alanlari: `Metraj_Atik_Analiz_Tablosu` toplamlari
- Join tipi: `LEFT JOIN`

Bu tasarim kritik olarak su sorunu cozer: metraj tablosunda eksik kayit olsa bile isci ozetindeki vardiya satiri karneden dusmez.

### `vw_Personel_Karne_Aylik`

Aylik ozet verisini uretir.

- Taban kayit: `vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current`
- Son versiyon/current secimi: prim hesaplama projesindeki current view katmani
- Her `Yil + Ay + Isci` icin tek satir uretir

## Kurulum

Gereksinimler:

- Python 3.10+
- ODBC Driver 17 for SQL Server
- `config.json` icinde tanimli SQL Server instance'ina erisim

Kurulum:

```bash
pip install -r requirements.txt
```

## SQL View Kurulumu

SSMS uzerinde su scriptleri calistir:

1. `sql/create_view_karne_gunluk.sql`
2. `sql/create_view_karne_aylik.sql`

Bu scriptler `CREATE OR ALTER VIEW` kullandigi icin guvenle tekrar calistirilabilir.

View mantigi degistiginde uygulamadan once SQL scriptleri tekrar calistirilmalidir.

## Kullanim

Tek isci:

```bash
python main.py --isci "ORNEK ISCI" --yil 2026 --ay 1
```

Tum isciler:

```bash
python main.py --yil 2026 --ay 1 --tumIsci
```

Ornek cikti klasoru:

```text
C:\Users\ali.cinar\Documents\Personel_Karneleri\Ocak_2026\
```

Ornek dosya adlari:

- `ORNEK_ISCI_OCAK_2026.pdf`
- `TUM_KARNELER_OCAK_2026.pdf`

## Konfigurasyon

Tum ayarlar `config.json` icindedir. Bu dosya kisisel veri ve ortam bilgisi
icerdigi icin `.gitignore`'dadir; ilk kurulumda sablondan kopyalayin:

```powershell
Copy-Item config.example.json config.json
# ardindan config.json icindeki server ve klasor yollarini kendi ortamina gore doldur
```

Onemli alanlar:

- `database`: SQL baglanti bilgileri
- `uretim.vardiya_suresi_saat`: sure verimliligi baz saati
- `karne.kara_liste_isciler`: karnesi hic uretilmeyecek isciler
- `cikti.karne_klasoru`: PDF cikti ana klasoru
- `pdf`: logo, font ve renk ayarlari

Ornek blacklist:

```json
"karne": {
  "kara_liste_isciler": [
    "ORNEK ISCI 1",
    "ORNEK ISCI 2"
  ]
}
```

Blacklist davranisi:

- `--tumIsci` calismasinda bu isimler otomatik dislanir
- `--isci` ile tekil cagri yapilsa bile PDF uretilmez
- isim eslesmesi normalize edilerek yapilir

## Audit

Kapsamli audit scripti:

```bash
python audit/audit_karne_end_to_end.py
```

Script su kontrolleri yapar:

- gunluk view satir sayisi ve kaynak tablo eslesmesi
- aylik view satir sayisi ve kaynak tablo eslesmesi
- view alanlarinin kaynak kolonlarla dogrulanmasi
- `src/data_fetcher.py` katmaninin yalnizca view'lardan okuyor olmasi
- kritik gosterim riskleri

Audit ciktilari:

- `audit/outputs/audit_karne_end_to_end.txt`

## Teknik Dokuman

Karne hesap mantigini canli SQL verisi + trace dosyalari ile aciklayan teknik dokuman hattisi eklendi.

Komutlar:

```bash
python build_teknik_dokuman.py --refresh-live-data
python build_teknik_dokuman.py --from-snapshot
```

Varsayilan calisma `--refresh-live-data` ile aynidir; komut bayraksiz da calistirilabilir:

```bash
python build_teknik_dokuman.py
```

Uretilen dosyalar:

- `docs/karne_teknik_hesap_snapshot.json`
- `docs/karne_teknik_hesap_dokumani.md`
- `docs/karne_teknik_hesap_dokumani.pdf`

Bu hat:

- `vw_Personel_Karne_Gunluk`
- `vw_Personel_Karne_Aylik`
- `STG_VAT.dbo.Referans_Hedef_Master_Tablosu`
- `STG_VAT.dbo.Referans_Versiyon_Gecmisi`
- `STG_VAT.dbo.Referans_Havuz_Detay_Tablosu`
- `../Toc_MKRP_Prim_Hesaplama_Projesi/scenario_samples_2026-03-11.txt`
- `../Toc_MKRP_Prim_Hesaplama_Projesi/scenario_trace_detailed_2026-03-11.txt`

kaynaklarini kullanir.

## Personel Kullanim Kilavuzu

Teknik dokumandan ayri olarak, hic bilmeyen bir personelin karnedeki kolonlari okuyabilmesi icin sade dilli kullanim kilavuzu da uretilebilir.

Komutlar:

```bash
python build_kullanim_kilavuzu.py --refresh-live-data
python build_kullanim_kilavuzu.py --from-snapshot
```

Varsayilan calisma `--refresh-live-data` ile aynidir:

```bash
python build_kullanim_kilavuzu.py
```

Uretilen dosyalar:

- `docs/karne_kullanim_kilavuzu.md`
- `docs/karne_kullanim_kilavuzu.pdf`

## Son Guncellemeler

- Gunluk veri kaynagi `vw_Personel_Karne_Gunluk` olarak sabitlendi
- Aylik veri kaynagi `vw_Personel_Karne_Aylik` olarak eklendi
- PDF toplamlarinda kaybedilen primler signed toplam olarak duzeltildi
- SQL baglantisina shared-memory fallback eklendi
- blacklist destegi eklendi

## Bilinen Not

`Sure_Verimliligi_Pct` bazi satirlarda `%100` ustune cikabilir.

Bu su an veri kaybi veya prim hatasi degildir. Alan, isci bazli calisma suresinden cok toplu makine calisma saatlerinin vardiya saatine bolunmesiyle olusur. Bu nedenle operasyonel bir gosterim semantigi konusu olarak degerlendirilmelidir.

## Pratik Notlar

- `pandas.read_sql` ve `pyodbc` birlikte kullanildiginda `UserWarning` gorulebilir
- `src/db_connector.py`, local named instance ortamlar icin `Network=dbmslpcn` fallback dener
- Logo ve font yollari makineye baglidir; farkli ortamda `config.json` guncellenmelidir
