# Karne Teknik Hesap Dokumani

- Uretim zamani: 2026-03-17T15:12:33
- Kaynak modu: live+trace
- Karne katalogu: VAT_DWH
- Referans katalogu: STG_VAT
- Bu dokuman canli SQL verisi + trace dosyalari ile uretildi.

## 1. Kontrol Ozeti

| Kontrol | Durum | Detay |
| --- | --- | --- |
| senaryo-canli-esleme::S1 | PASS | Gunluk view eslesmesi bulundu. |
| senaryo-ref-skor::S1 | PASS | Uyumlu | Trace=3174.7883 | View=3174.7883 |
| senaryo-gercek-skor::S1 | PASS | Uyumlu | Trace=2852.7487 | View=2852.7487 |
| senaryo-performans::S1 | PASS | Uyumlu | Trace=89.8563 | View=89.86 |
| senaryo-prim-tl::S1 | PASS | Versiyon drift | Trace=252.9451 | View=246.97902618000003 |
| senaryo-aylik-esleme::S1 | PASS | Aylik view eslesmesi bulundu. |
| senaryo-aylik-net::S1 | PASS | Versiyon drift | Trace=1898.2214 | View=2038.1192 |
| senaryo-aylik-gun-bazli::S1 | PASS | Versiyon drift | Trace=1947.9118 | View=2177.832 |
| senaryo-canli-esleme::S2 | PASS | Gunluk view eslesmesi bulundu. |
| senaryo-ref-skor::S2 | PASS | Uyumlu | Trace=3505.7052 | View=3505.7052 |
| senaryo-gercek-skor::S2 | PASS | Uyumlu | Trace=2274.8457 | View=2274.8457 |
| senaryo-performans::S2 | PASS | Uyumlu | Trace=64.8898 | View=64.89 |
| senaryo-prim-tl::S2 | PASS | Versiyon drift | Trace=-44.881 | View=-43.8432 |
| senaryo-aylik-esleme::S2 | PASS | Aylik view eslesmesi bulundu. |
| senaryo-aylik-net::S2 | PASS | Versiyon drift | Trace=-272.1331 | View=-434.0749 |
| senaryo-aylik-gun-bazli::S2 | PASS | Uyumlu | Trace=0.0 | View=0.0 |
| senaryo-canli-esleme::S3 | PASS | Gunluk view eslesmesi bulundu. |
| senaryo-ref-skor::S3 | PASS | Uyumlu | Trace=108.2724 | View=108.2724 |
| senaryo-gercek-skor::S3 | PASS | Uyumlu | Trace=64.4152 | View=64.4152 |
| senaryo-performans::S3 | PASS | Uyumlu | Trace=59.4936 | View=59.49 |
| senaryo-prim-tl::S3 | PASS | Versiyon drift | Trace=-55.9463 | View=-55.9897 |
| senaryo-aylik-esleme::S3 | PASS | Aylik view eslesmesi bulundu. |
| senaryo-aylik-net::S3 | PASS | Versiyon drift | Trace=2682.4858 | View=2683.3719 |
| senaryo-aylik-gun-bazli::S3 | PASS | Versiyon drift | Trace=3079.904 | View=3081.1961 |
| senaryo-canli-esleme::S4 | PASS | Gunluk view eslesmesi bulundu. |
| senaryo-ref-skor::S4 | PASS | Uyumlu | Trace=415.907 | View=415.907 |
| senaryo-gercek-skor::S4 | PASS | Uyumlu | Trace=732.7366 | View=732.7366 |
| senaryo-performans::S4 | PASS | Uyumlu | Trace=176.178 | View=176.18 |
| senaryo-prim-tl::S4 | PASS | Versiyon drift | Trace=479.7789 | View=398.33887756999997 |
| senaryo-aylik-esleme::S4 | PASS | Aylik view eslesmesi bulundu. |
| senaryo-aylik-net::S4 | PASS | Versiyon drift | Trace=6035.1745 | View=5008.3464 |
| senaryo-aylik-gun-bazli::S4 | PASS | Versiyon drift | Trace=6414.5992 | View=5325.6813 |
| senaryo-canli-esleme::S5 | PASS | Gunluk view eslesmesi bulundu. |
| senaryo-ref-skor::S5 | PASS | Versiyon drift | Trace=1022.7067 | View=2955.5579 |
| senaryo-gercek-skor::S5 | PASS | Versiyon drift | Trace=710.3965 | View=2603.2294 |
| senaryo-performans::S5 | PASS | Versiyon drift | Trace=69.4624 | View=88.08 |
| senaryo-prim-tl::S5 | PASS | Versiyon drift | Trace=-32.0094 | View=242.09421426 |
| senaryo-aylik-esleme::S5 | PASS | Aylik view eslesmesi bulundu. |
| senaryo-aylik-net::S5 | PASS | Versiyon drift | Trace=694.2881 | View=1710.132 |
| senaryo-aylik-gun-bazli::S5 | PASS | Versiyon drift | Trace=781.9966 | View=1802.4775 |
| senaryo-canli-esleme::S6 | PASS | Gunluk view eslesmesi bulundu. |
| senaryo-ref-skor::S6 | PASS | Versiyon drift | Trace=0.0 | View=1955.4408 |
| senaryo-gercek-skor::S6 | PASS | Versiyon drift | Trace=0.0 | View=2208.2579 |
| senaryo-performans::S6 | PASS | Versiyon drift | Trace=None | View=112.93 |
| senaryo-prim-tl::S6 | PASS | Trace ve canli deger birlikte bos. |
| senaryo-aylik-esleme::S6 | PASS | Aylik view eslesmesi bulundu. |
| senaryo-aylik-net::S6 | PASS | Uyumlu | Trace=0.0 | View=0.0 |
| senaryo-aylik-gun-bazli::S6 | PASS | Uyumlu | Trace=0.0 | View=0.0 |
| senaryo-canli-esleme::S7 | PASS | Gunluk view eslesmesi bulundu. |
| senaryo-ref-skor::S7 | PASS | Versiyon drift | Trace=0.0 | View=2302.9032 |
| senaryo-gercek-skor::S7 | PASS | Versiyon drift | Trace=0.0 | View=1703.7915 |
| senaryo-performans::S7 | PASS | Versiyon drift | Trace=None | View=73.98 |
| senaryo-prim-tl::S7 | PASS | Versiyon drift | Trace=-0.0 | View=-13.8488 |
| senaryo-aylik-esleme::S7 | PASS | Aylik view eslesmesi bulundu. |
| senaryo-aylik-net::S7 | PASS | Versiyon drift | Trace=919.2162 | View=655.5712 |
| senaryo-aylik-gun-bazli::S7 | PASS | Versiyon drift | Trace=1341.7175 | View=1113.9528 |
| aylik-zincir-esleme::Pozitif | PASS | Aylik view ornegi bulundu. |
| aylik-vardiya-sayisi::Pozitif | PASS | Gunluk=13 | Aylik=13 |
| aylik-calisan-gun::Pozitif | PASS | Gunluk=12 | Aylik=12 |
| aylik-performans::Pozitif | PASS | Gunluk=99.7053 | Aylik=99.7053 |
| aylik-gun-bazli-formul::Pozitif | PASS | Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani |
| aylik-atik-formul::Pozitif | PASS | Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani |
| aylik-net-formul::Pozitif | PASS | Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL |
| aylik-zincir-esleme::Negatif | PASS | Aylik view ornegi bulundu. |
| aylik-vardiya-sayisi::Negatif | PASS | Gunluk=12 | Aylik=12 |
| aylik-calisan-gun::Negatif | PASS | Gunluk=12 | Aylik=12 |
| aylik-performans::Negatif | PASS | Gunluk=67.0484 | Aylik=67.0484 |
| aylik-gun-bazli-formul::Negatif | PASS | Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani |
| aylik-atik-formul::Negatif | PASS | Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani |
| aylik-net-formul::Negatif | PASS | Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL |
| canli-okuma-gunluk | PASS | Gunluk view kolon adedi: 21 |
| canli-okuma-aylik | PASS | Aylik view kolon adedi: 23 |
| canli-okuma-ref-master | PASS | Referans katalogu: [STG_VAT].[dbo].[Referans_Hedef_Master_Tablosu] |
| trace-kapsam | PASS | Bulunan senaryolar: S1, S2, S3, S4, S5, S6, S7 |
| referans-kapsam | PASS | L1=1055, L2=391, L3=38, L5=22 |
| alan-soy-agaci-gunluk::Uretim Tarihi | PASS | UretimTarihi |
| alan-soy-agaci-gunluk::Vardiya | PASS | Vardiya |
| alan-soy-agaci-gunluk::Makine | PASS | Makine |
| alan-soy-agaci-gunluk::Ort. Devir | PASS | Ort_Devir |
| alan-soy-agaci-gunluk::Calisma Suresi / Durus Suresi | PASS | Calisma_Saat, Durus_Saat |
| alan-soy-agaci-gunluk::Isci Toc Skoru | PASS | Gercek_Skor |
| alan-soy-agaci-gunluk::Referans Toc Skoru | PASS | Referans_Skor |
| alan-soy-agaci-gunluk::Toc Ref.Ger.% / Prim Hak.% | PASS | Capa_Esik_Performans_Yuzdesi, Ref_Gerceklesme_Pct |
| alan-soy-agaci-gunluk::Sure Verimliligi | PASS | Sure_Verimliligi_Pct |
| alan-soy-agaci-gunluk::Metraj / Uretilen Adet / Atik Kg | PASS | Atik_Kg, Metraj, Uretilen_Adet |
| alan-soy-agaci-gunluk::Kazan. / Kayb. Isil Para | PASS | Isil_Para_Birim_Fiyati, Kaybedilen_Isil_Para, Kazanilan_Isil_Para |
| alan-soy-agaci-gunluk::Kazan. / Kayb. Prim TL | PASS | Isil_Para_Birim_Fiyati, Kaybedilen_Isil_Para, Kazanilan_Isil_Para |
| alan-soy-agaci-aylik::Personelin Calistigi Gun / Fabrikanin Calistigi Gun | PASS | Aydaki_Uretim_Gunu_Sayisi, Calisan_Gun_Sayisi |
| alan-soy-agaci-aylik::Toplam Vardiya / Prim Hakedilen Vardiya | PASS | Prim_Hakettigi_Vardiya_Sayisi, Toplam_Vardiya_Sayisi |
| alan-soy-agaci-aylik::Kritik Esik | PASS | Capa_Esik_Performans_Yuzdesi |
| alan-soy-agaci-aylik::Performans Farki | PASS | Capa_Esik_Performans_Yuzdesi, Performans_Yuzdesi |
| alan-soy-agaci-aylik::Toplam Metraj | PASS | Toplam_Isci_Toplam_Metraj |
| alan-soy-agaci-aylik::Kazanilan Isil Para | PASS | Aylik_Kazanilan_Isil_Para |
| alan-soy-agaci-aylik::Isil Para Birim Fiyati | PASS | Isil_Para_Birim_Fiyati |
| alan-soy-agaci-aylik::Personel Aylik Performansi | PASS | Performans_Yuzdesi |
| alan-soy-agaci-aylik::Prim Haketme Siniri | PASS | Capa_Esik_Performans_Yuzdesi |
| alan-soy-agaci-aylik::Saat Devam Orani / Saat Bazli Duzeltilmis Prim TL | PASS | Saat_Bazli_Duzeltilmis_Prim_TL, Saat_Devam_Orani |
| alan-soy-agaci-aylik::Gun Devam Orani / Gun Bazli Duzeltilmis Prim TL | PASS | Gun_Bazli_Duzeltilmis_Prim_TL, Gun_Devam_Orani |
| alan-soy-agaci-aylik::Atik Verimlilik Orani / Atik Duzenlemeli Prim TL | PASS | Atik_Duzeltmeli_Prim_TL, Atik_Verimlilik_Orani |
| alan-soy-agaci-aylik::Kaybedilen Isil Para / Kaybedilen TL / Net Prim TL | PASS | Aylik_Kaybedilen_Isil_Para, Aylik_Kaybedilen_Isil_Para_TL, Aylik_Net_Kazanilan_TL |
| anonimlestirme-markdown | PASS | Markdown icinde gercek isim yok. |
| anonimlestirme-pdf | PASS | PDF icinde gercek isim yok. |
| pdf-uretimi | PASS | PDF boyutu: 140872 bayt |
| anonimlestirme-markdown | PASS | Markdown icinde gercek isim yok. |
| anonimlestirme-pdf | PASS | PDF icinde gercek isim yok. |
| pdf-uretimi | PASS | PDF boyutu: 141966 bayt |

## 2. Sistem Soy Agaci

| Proje | Konum | Rol | Ana Cikti |
| --- | --- | --- | --- |
| Toc_Referans_Belirleme_Projesi | ../Toc_Referans_Belirleme_Projesi | Ham uretim ve PLC verisinden referans RPM, kalite seviyesi ve versiyon gecmisi uretir. | Referans_Hedef_Master_Tablosu, Referans_Versiyon_Gecmisi, Referans_Havuz_Detay_Tablosu |
| Toc_MKRP_Prim_Hesaplama_Projesi | ../Toc_MKRP_Prim_Hesaplama_Projesi | Referanslari kullanarak senaryo, skor, cappa ve prim hesaplarini yapar. | Toc_Prim_Sistemi_Master_Tablo, Toc_Prim_Sistemi_Isci_Ozet_Tablo, Toc_Prim_Sistemi_Aylik_Ozet_Tablo |
| Personel_Karne_Projesi | . | Hazir ozetleri SQL view uzerinden okuyup gorsel karneye donusturur; yeni prim veya referans hesaplamaz. | vw_Personel_Karne_Gunluk, vw_Personel_Karne_Aylik, PDF karne ciktilari |

- Personel_Karne_Projesi yeniden referans veya prim hesaplamaz; sadece view katmanindaki sonuclari gorunsellestirir.
- `kilavuz_gen.py` legacy anlatim referansidir; bu teknik dokumandaki sayisal ornekler canli SQL ve trace kaynaklarindan gelir.

## 3. Referans Belirleme Matemati

- Dominant TOC esigi `0.80` dir. Ayni isci-vardiya icinde tek TOC yoksa, dominant orani `%80` ustu olan TOC referans havuzuna tasinir.
- Dominant TOC secildiginde calisma saati `MakineCalismaSaat x DominantTocOrani` ile duzeltilir.
- Temsil gucu puani `RefKayitRpm x RefKayitCalismaSaat` olarak kullanilir.
- Anomali filtresi `|ZSkoruMetraj| > 3` veya `|ZSkoruRpm| > 3` kayitlarini eler.
- Canli tabloda mevcut dagilim `L1/L2/L3/L5` seviyeleridir; `L4/NONE` ornegi canli tarafta yoksa arsiv/trace etiketiyle not edilir.

### Canli Referans Dagilimi

| ReferansSeviyesi | Adet |
| --- | --- |
| L1 | 1055 |
| L2 | 391 |
| L3 | 38 |
| L5 | 22 |

### Canli L1 ornegi

- TOC: `TCNONE163`
- Tarih: 2026-03-12
- Makine: MersinMakine9
- Vardiya: 08:00 / 16:00
- Anonim isci: Personel-4E436A

| Alan | Deger |
| --- | --- |
| ReferansSeviyesi | L1 |
| KaliteSeviyesi | S1 |
| HedefReferansRpm | 161,1550 |
| Hedef1SaatlikMetraj | 1.552,41 |
| RefKayitPuan | 1.007,22 |
| RefKayitCalismaSaat | 6,2500 |
| RefKayitGercekMetraj | 9.702,56 |
| RefKayitMetrajFarkYuzdesi | 17,4100 |
| ZSkoruMetraj | 0,5624 |
| ZSkoruRpm | -0,5940 |
| AnomaliDurumu | Normal |
| ReferansAciklama | L1: Birebir eslesme (HavuzAdi + Ozellik + Cap) |
| KaliteAciklama | S1 - MUKEMMEL: Birebir eslesme (L1), metraj sapması <%50, calisma suresi >5 saat, havuzda >50 kayit. Yuksek guvenilirlik. |

#### Havuz Detayi

| MasterToc | MasterReferansSeviyesi | AdayUretimTarihi | AdayMakine | AdayVardiya | AdayIsci | AdayRpm | AdayMetraj | AdayCalismaSaat | AdayTemsilPuan | AdayMetrajFarkYuzdesi | AdayKaliteSeviyesi | ZSkoruMetraj | ZSkoruRpm | AnomaliDurumu | ReferansDegerMi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TCNONE163 | L1 | 2026-03-12 | MersinMakine9 | 08:00 / 16:00 | Personel-4E436A | 161,1550 | 9.702,56 | 6,2500 | 1.007,22 | 17,4100 | S1 | 0,5637 | -0,5937 | Normal | Evet |
| TCNONE163 | L1 | 2026-03-13 | MersinMakine9 | 08:00 / 16:00 | Personel-4E436A | 156,7270 | 5.794,58 | 5,4900 | 860,4300 | 67,9400 | S3 | -0,9308 | -0,7184 | Normal | Hayir |
| TCNONE163 | L1 | 2026-03-11 | MersinMakine9 | 16:00 / 24:00 | Personel-15B291 | 157,7100 | 7.007,41 | 5,0000 | 788,5500 | 27,2700 | S2 | -0,4670 | -0,6908 | Normal | Hayir |
| TCNONE163 | L1 | 2026-03-12 | MersinMakine9 | 16:00 / 24:00 | Personel-05BACC | 121,4220 | 7.276,92 | 6,1900 | 751,6000 | 16,8100 | S1 | -0,3639 | -1,7130 | Normal | Hayir |

#### Versiyon Gecmisi

| VersiyonNo | AktifMi | HedefReferansRpm | Hedef1SaatlikMetraj | ReferansSeviyesi | KaliteSeviyesi | RefAlinanTarih | RefAlinanMakine | RefAlinanVardiya | RefAlinanIsci | DegisiklikNedeni | GecerlilikBaslangicTarihi | GecerlilikBitisTarihi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | Evet | 161,1550 | 1.552,41 | L1 | S1 | 2026-03-12 | MersinMakine9 | 08:00 / 16:00 | Personel-4E436A | Yeni Rekor (Kronolojik) | 2026-03-12 | None |
| 1 | Hayir | 157,7100 | 1.401,48 | L1 | S2 | 2026-03-11 | MersinMakine9 | 16:00 / 24:00 | Personel-15B291 | Ilk Kayit (2025 Sonrasi Baslangic) | 2026-03-11 | 2026-03-12 |

- L1: Birebir eslesme (HavuzAdi + Ozellik + Cap)
- S1 - MUKEMMEL: Birebir eslesme (L1), metraj sapması <%50, calisma suresi >5 saat, havuzda >50 kayit. Yuksek guvenilirlik.
- PASS | referans-L1-pool | L1 icin havuz detay adedi: 4
- PASS | referans-L1-history | L1 icin versiyon gecmisi adedi: 2

### Canli L5 ornegi

- TOC: `WWİBS315`
- Tarih: 2026-02-07
- Makine: MersinMakine14
- Vardiya: 08:00 / 16:00
- Anonim isci: Personel-0309B5

| Alan | Deger |
| --- | --- |
| ReferansSeviyesi | L5 |
| KaliteSeviyesi | S5 |
| HedefReferansRpm | 440,9340 |
| Hedef1SaatlikMetraj | 2.929,38 |
| RefKayitPuan | 1.292,48 |
| RefKayitCalismaSaat | 6,8100 |
| RefKayitGercekMetraj | 19.949,11 |
| RefKayitMetrajFarkYuzdesi | 27,5700 |
| ZSkoruMetraj | 0,1131 |
| ZSkoruRpm | 1,5159 |
| AnomaliDurumu | Normal |
| ReferansAciklama | L5: Ayni UrunGrubu fallback (Ayni/Yakin cap + maksimum RPM) |
| KaliteAciklama | S5 - COK ZAYIF: L5 fallback (Ayni UrunGrubu) ile gecici referans atandi. Ilk L4/L3/L2/L1 kaydinda guncellenmeli. |

#### Havuz Detayi

| MasterToc | MasterReferansSeviyesi | AdayUretimTarihi | AdayMakine | AdayVardiya | AdayIsci | AdayRpm | AdayMetraj | AdayCalismaSaat | AdayTemsilPuan | AdayMetrajFarkYuzdesi | AdayKaliteSeviyesi | ZSkoruMetraj | ZSkoruRpm | AnomaliDurumu | ReferansDegerMi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WWİBS315 | L5 | 2023-05-10 | I | 08:00 / 16:00 | Personel-0630A5 | 377,9180 | 11.458,55 | 3,4200 | 1.292,48 | 27,5700 | S5 | 0,1131 | 1,5159 | Normal | Evet |
| WWİBS315 | L5 | 2023-05-06 | F | 24:00 / 08:00 | Personel-A24D55 | 948,2570 | 11.024,51 | 7,9900 | 7.576,57 | 677,2600 | S5 | 0,0173 | 8,4350 | Anomali | Hayir |
| WWİBS315 | L5 | 2026-02-07 | MersinMakine14 | 08:00 / 16:00 | Personel-0309B5 | 440,9340 | 19.949,11 | 6,8100 | 3.002,76 | 70,2400 | S5 | 1,9857 | 2,2804 | Normal | Hayir |
| WWİBS315 | L5 | 2022-04-25 | L | 08:00 / 16:00 | Personel-E56FDF | 481,4410 | 8.214,44 | 6,2200 | 2.994,56 | 312,2900 | S5 | -0,6024 | 2,7718 | Normal | Hayir |
| WWİBS315 | L5 | 2026-01-06 | MersinMakine10 | 08:00 / 16:00 | Personel-8DF836 | 398,9270 | 20.608,85 | 7,0300 | 2.804,46 | 28,2500 | S5 | 2,1312 | 1,7708 | Normal | Hayir |
| WWİBS315 | L5 | 2025-11-10 | MersinMakine6 | 08:00 / 16:00 | Personel-CA4A5C | 398,1430 | 19.109,15 | 7,0400 | 2.802,93 | 38,2400 | S5 | 1,8005 | 1,7613 | Normal | Hayir |
| WWİBS315 | L5 | 2023-04-10 | I | 16:00 / 24:00 | Personel-7FEA34 | 435,4260 | 20.461,69 | 6,2000 | 2.699,64 | 49,2200 | S5 | 2,0988 | 2,2136 | Normal | Hayir |
| WWİBS315 | L5 | 2026-02-07 | MersinMakine14 | 16:00 / 24:00 | Personel-4D1BE2 | 426,8100 | 17.051,41 | 6,0800 | 2.595,00 | 72,1200 | S5 | 1,3466 | 2,1091 | Normal | Hayir |

#### Versiyon Gecmisi

| VersiyonNo | AktifMi | HedefReferansRpm | Hedef1SaatlikMetraj | ReferansSeviyesi | KaliteSeviyesi | RefAlinanTarih | RefAlinanMakine | RefAlinanVardiya | RefAlinanIsci | DegisiklikNedeni | GecerlilikBaslangicTarihi | GecerlilikBitisTarihi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | Evet | 440,9340 | 2.929,38 | L5 | S5 | 2026-02-07 | MersinMakine14 | 08:00 / 16:00 | Personel-0309B5 | Yeni Rekor (Kronolojik) | 2026-02-07 | None |
| 1 | Hayir | 481,4410 | 1.320,65 | L5 | S5 | 2022-04-25 | L | 08:00 / 16:00 | Personel-E56FDF | Ilk Kayit (2022-2024 Baseline) | 2022-01-01 | 2026-02-07 |

- L5: Ayni UrunGrubu fallback (Ayni/Yakin cap + maksimum RPM)
- S5 - COK ZAYIF: L5 fallback (Ayni UrunGrubu) ile gecici referans atandi. Ilk L4/L3/L2/L1 kaydinda guncellenmeli.
- PASS | referans-L5-pool | L5 icin havuz detay adedi: 8
- PASS | referans-L5-history | L5 icin versiyon gecmisi adedi: 2

## 4. Prim Hesap Akisi

### Senaryo Dagilimi

| Senaryo | Adet |
| --- | --- |
| S1 | 7807 |
| S2 | 4372 |
| S3 | 127 |
| S4 | 26 |
| S5 | 79 |
| S6 | 3 |
| S7 | 287 |

### Sabit Formuller

- `Isci_Sure_Payi = Makine_Calisma_Saat x (Isci_Toplam_Metraj / Makine_Toplam_Metraj)`
- `TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj)`
- `Referans_Skor = SUM(Hedef_RPM x TOC_Sure)`
- `Gercek_Skor = Makine_Devir_Ortalama x Referansli_Sure_Toplam`
- `Performans = (Gercek_Skor / Referans_Skor) x 100`
- `Isil_Para_Birim_Fiyati = Aylik_Performans / 30`
- `Gun_Bazli_Duzeltilmis_Prim_TL = Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani`
- `Atik_Duzeltmeli_Prim_TL = Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani`
- `Aylik_Net_Kazanilan_TL = Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL`

### S1 TEK_ISCI_TEK_TOC

- Tarih: 2026-03-09
- Vardiya: 16:00 / 24:00
- Makine: MersinMakine7
- Anonim isci: Personel-CA4A5C
- TOC listesi: MTİBR160

#### Trace Ozet

| Alan | Deger |
| --- | --- |
| Scenario | S1 |
| RefBulunan | 1 |
| RefBulunamayan | 0 |
| IsciSayisi | 1 |
| TOCSayisi | 1 |
| IsciToplamMetraj | 24.868,19 |
| IsciSurePayi | 6,1300 |
| ReferansSkor | 3.174,79 |
| GercekSkor | 2.852,75 |
| Performans | 89,8563 |
| Capa | 80,8333 |
| KazanilanTL | 252,9451 |

#### TOC Detaylari

| Toc | Metraj | Sure | RefRPM | RefSkor |
| --- | --- | --- | --- | --- |
| MTİBR160 | 24.868,19 | 6,1300 | 517,9100 | 3.174,79 |

#### Adim Adim Hesap

1. Senaryo sinifi neden bu?
- Saat=6.13, RefBulunan=1, RefBulunamayan=0, MakinedekiIsci=1, TOC=1
- Kural: Saat>0, tum referanslar var, 1 isci, 1 TOC.
1. Isci metraj orani ve sure payi
- Isci_Metraj_Orani = IsciToplamMetraj / MakineToplamMetraj = 24868.1900 / 24868.1900 = 1.000000
- Tablodaki Isci_Metraj_Orani = 1.000000
- Isci_Sure_Payi = Makine_Calisma_Saat x Isci_Metraj_Orani = 6.1300 x 1.000000 = 6.1300
- Tablodaki Isci_Sure_Payi = 6.1300
1. TOC bazli sure ve referans skor
- TOC-1: MTİBR160
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 6.1300 x (24868.1861 / 24868.1900) = 6.1300
- Tablodaki Sure = 6.1300
- Ref_Skor = Ref_RPM x TOC_Sure = 517.9100 x 6.1300 = 3174.7883
- Tablodaki Ref_Skor = 3174.7883
1. Gercek skor ve performans
- Referansli sure toplami = 6.1300
- Gercek_Skor = Makine_Devir_Ortalama x ReferansliSure = 465.3750 x 6.1300 = 2852.7487
- Tablodaki Gercek_Skor = 2852.7487
- Referans_Skor toplami = 3174.7883
- Performans = Gercek / Referans x 100 = 2852.7487 / 3174.7883 x 100 = 89.8563
- Tablodaki Performans = 89.8563
1. Prim karari
- 3AyPerf=79.9786 | AylikPerf=84.4498 | Capa=80.8333 | Prim=True
- Kural: Performans >= Capa ? 89.8563 >= 80.8333 -> True
- Kazanilan_Isil_Para_TL = BirimFiyat x Performans = 2.8150 x 89.8563 = 252.9455
- Tablodaki Kazanilan_Isil_Para_TL = 252.9451

#### Canli View Dogrulamasi

| Alan | Deger |
| --- | --- |
| View Referans Skor | 3.174,79 |
| View Gercek Skor | 2.852,75 |
| View Performans | 89,8600 |
| View Signed Gunluk Prim TL | 246,9790 |
| View Aylik Net TL | 2.038,12 |
| View Capa | 80,8409 |
| View Isil Para Birim Fiyati | 2,7486 |

- Trace dagilim adedi: 7807
- PASS | senaryo-canli-esleme::S1 | Gunluk view eslesmesi bulundu.
- PASS | senaryo-ref-skor::S1 | Uyumlu | Trace=3174.7883 | View=3174.7883
- PASS | senaryo-gercek-skor::S1 | Uyumlu | Trace=2852.7487 | View=2852.7487
- PASS | senaryo-performans::S1 | Uyumlu | Trace=89.8563 | View=89.86
- PASS | senaryo-prim-tl::S1 | Versiyon drift | Trace=252.9451 | View=246.97902618000003
- PASS | senaryo-aylik-esleme::S1 | Aylik view eslesmesi bulundu.
- PASS | senaryo-aylik-net::S1 | Versiyon drift | Trace=1898.2214 | View=2038.1192
- PASS | senaryo-aylik-gun-bazli::S1 | Versiyon drift | Trace=1947.9118 | View=2177.832

### S2 TEK_ISCI_COKLU_TOC

- Tarih: 2026-03-09
- Vardiya: 08:00 / 16:00
- Makine: MersinMakine6
- Anonim isci: Personel-3054FD
- TOC listesi: MTİBR203, SKİBR230

#### Trace Ozet

| Alan | Deger |
| --- | --- |
| Scenario | S2 |
| RefBulunan | 2 |
| RefBulunamayan | 0 |
| IsciSayisi | 1 |
| TOCSayisi | 2 |
| IsciToplamMetraj | 21.915,92 |
| IsciSurePayi | 5,9500 |
| ReferansSkor | 3.505,71 |
| GercekSkor | 2.274,85 |
| Performans | 64,8898 |
| Capa | 80,8333 |
| KazanilanTL | 0,0000 |

#### TOC Detaylari

| Toc | Metraj | Sure | RefRPM | RefSkor |
| --- | --- | --- | --- | --- |
| MTİBR203 | 13.929,66 | 3,7818 | 572,2570 | 2.164,16 |
| SKİBR230 | 7.986,26 | 2,1682 | 618,7360 | 1.341,55 |

#### Adim Adim Hesap

1. Senaryo sinifi neden bu?
- Saat=5.95, RefBulunan=2, RefBulunamayan=0, MakinedekiIsci=1, TOC=2
- Kural: Saat>0, tum referanslar var, 1 isci, 1den fazla TOC.
1. Isci metraj orani ve sure payi
- Isci_Metraj_Orani = IsciToplamMetraj / MakineToplamMetraj = 21915.9200 / 21915.9200 = 1.000000
- Tablodaki Isci_Metraj_Orani = 1.000000
- Isci_Sure_Payi = Makine_Calisma_Saat x Isci_Metraj_Orani = 5.9500 x 1.000000 = 5.9500
- Tablodaki Isci_Sure_Payi = 5.9500
1. TOC bazli sure ve referans skor
- TOC-1: MTİBR203
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 5.9500 x (13929.6565 / 21915.9200) = 3.7818
- Tablodaki Sure = 3.7818
- Ref_Skor = Ref_RPM x TOC_Sure = 572.2570 x 3.7818 = 2164.1615
- Tablodaki Ref_Skor = 2164.1575
- TOC-2: SKİBR230
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 5.9500 x (7986.2592 / 21915.9200) = 2.1682
- Tablodaki Sure = 2.1682
- Ref_Skor = Ref_RPM x TOC_Sure = 618.7360 x 2.1682 = 1341.5434
- Tablodaki Ref_Skor = 1341.5477
1. Gercek skor ve performans
- Referansli sure toplami = 5.9500
- Gercek_Skor = Makine_Devir_Ortalama x ReferansliSure = 382.3270 x 5.9500 = 2274.8457
- Tablodaki Gercek_Skor = 2274.8457
- Referans_Skor toplami = 3505.7049
- Performans = Gercek / Referans x 100 = 2274.8457 / 3505.7049 x 100 = 64.8898
- Tablodaki Performans = 64.8898
1. Prim karari
- 3AyPerf=79.9786 | AylikPerf=84.4498 | Capa=80.8333 | Prim=False
- Kural: Performans >= Capa ? 64.8898 >= 80.8333 -> False
- Prim yoksa gunluk Kazanilan_Isil_Para_TL = 0.0

#### Canli View Dogrulamasi

| Alan | Deger |
| --- | --- |
| View Referans Skor | 3.505,71 |
| View Gercek Skor | 2.274,85 |
| View Performans | 64,8900 |
| View Signed Gunluk Prim TL | -43,8432 |
| View Aylik Net TL | -434,0749 |
| View Capa | 80,8409 |
| View Isil Para Birim Fiyati | 2,7486 |

- Trace dagilim adedi: 4372
- PASS | senaryo-canli-esleme::S2 | Gunluk view eslesmesi bulundu.
- PASS | senaryo-ref-skor::S2 | Uyumlu | Trace=3505.7052 | View=3505.7052
- PASS | senaryo-gercek-skor::S2 | Uyumlu | Trace=2274.8457 | View=2274.8457
- PASS | senaryo-performans::S2 | Uyumlu | Trace=64.8898 | View=64.89
- PASS | senaryo-prim-tl::S2 | Versiyon drift | Trace=-44.881 | View=-43.8432
- PASS | senaryo-aylik-esleme::S2 | Aylik view eslesmesi bulundu.
- PASS | senaryo-aylik-net::S2 | Versiyon drift | Trace=-272.1331 | View=-434.0749
- PASS | senaryo-aylik-gun-bazli::S2 | Uyumlu | Trace=0.0 | View=0.0

### S3 COKLU_ISCI_TEK_TOC

- Tarih: 2026-02-26
- Vardiya: 08:00 / 16:00
- Makine: MersinMakine8
- Anonim isci: Personel-CA4A5C
- TOC listesi: AINONE112

#### Trace Ozet

| Alan | Deger |
| --- | --- |
| Scenario | S3 |
| RefBulunan | 1 |
| RefBulunamayan | 0 |
| IsciSayisi | 2 |
| TOCSayisi | 1 |
| IsciToplamMetraj | 648,1600 |
| IsciSurePayi | 0,2634 |
| ReferansSkor | 108,2724 |
| GercekSkor | 64,4152 |
| Performans | 59,4936 |
| Capa | 80,8333 |
| KazanilanTL | 0,0000 |

#### TOC Detaylari

| Toc | Metraj | Sure | RefRPM | RefSkor |
| --- | --- | --- | --- | --- |
| AINONE112 | 648,1602 | 0,2634 | 411,1330 | 108,2724 |

#### Adim Adim Hesap

1. Senaryo sinifi neden bu?
- Saat=6.96, RefBulunan=1, RefBulunamayan=0, MakinedekiIsci=2, TOC=1
- Kural: Saat>0, tum referanslar var, 1den fazla isci, 1 TOC.
1. Isci metraj orani ve sure payi
- Isci_Metraj_Orani = IsciToplamMetraj / MakineToplamMetraj = 648.1600 / 17129.9500 = 0.037838
- Tablodaki Isci_Metraj_Orani = 0.037838
- Isci_Sure_Payi = Makine_Calisma_Saat x Isci_Metraj_Orani = 6.9600 x 0.037838 = 0.2634
- Tablodaki Isci_Sure_Payi = 0.2634
1. TOC bazli sure ve referans skor
- TOC-1: AINONE112
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 0.2634 x (648.1602 / 648.1600) = 0.2634
- Tablodaki Sure = 0.2634
- Ref_Skor = Ref_RPM x TOC_Sure = 411.1330 x 0.2634 = 108.2924
- Tablodaki Ref_Skor = 108.2724
1. Gercek skor ve performans
- Referansli sure toplami = 0.2634
- Gercek_Skor = Makine_Devir_Ortalama x ReferansliSure = 244.5980 x 0.2634 = 64.4271
- Tablodaki Gercek_Skor = 64.4152
- Referans_Skor toplami = 108.2924
- Performans = Gercek / Referans x 100 = 64.4271 / 108.2924 x 100 = 59.4936
- Tablodaki Performans = 59.4936
1. Prim karari
- 3AyPerf=80.8333 | AylikPerf=78.6506 | Capa=80.8333 | Prim=False
- Kural: Performans >= Capa ? 59.4936 >= 80.8333 -> False
- Prim yoksa gunluk Kazanilan_Isil_Para_TL = 0.0

#### Canli View Dogrulamasi

| Alan | Deger |
| --- | --- |
| View Referans Skor | 108,2724 |
| View Gercek Skor | 64,4152 |
| View Performans | 59,4900 |
| View Signed Gunluk Prim TL | -55,9897 |
| View Aylik Net TL | 2.683,37 |
| View Capa | 80,8409 |
| View Isil Para Birim Fiyati | 2,6228 |

- Trace dagilim adedi: 127
- PASS | senaryo-canli-esleme::S3 | Gunluk view eslesmesi bulundu.
- PASS | senaryo-ref-skor::S3 | Uyumlu | Trace=108.2724 | View=108.2724
- PASS | senaryo-gercek-skor::S3 | Uyumlu | Trace=64.4152 | View=64.4152
- PASS | senaryo-performans::S3 | Uyumlu | Trace=59.4936 | View=59.49
- PASS | senaryo-prim-tl::S3 | Versiyon drift | Trace=-55.9463 | View=-55.9897
- PASS | senaryo-aylik-esleme::S3 | Aylik view eslesmesi bulundu.
- PASS | senaryo-aylik-net::S3 | Versiyon drift | Trace=2682.4858 | View=2683.3719
- PASS | senaryo-aylik-gun-bazli::S3 | Versiyon drift | Trace=3079.904 | View=3081.1961

### S4 COKLU_ISCI_COKLU_TOC

- Tarih: 2026-01-20
- Vardiya: 16:00 / 24:00
- Makine: MersinMakine21
- Anonim isci: Personel-307C48
- TOC listesi: ESİBR102, ESNONE127

#### Trace Ozet

| Alan | Deger |
| --- | --- |
| Scenario | S4 |
| RefBulunan | 2 |
| RefBulunamayan | 0 |
| IsciSayisi | 2 |
| TOCSayisi | 2 |
| IsciToplamMetraj | 2.184,26 |
| IsciSurePayi | 5,7272 |
| ReferansSkor | 415,9070 |
| GercekSkor | 732,7366 |
| Performans | 176,1780 |
| Capa | 79,0662 |
| KazanilanTL | 479,7789 |

#### TOC Detaylari

| Toc | Metraj | Sure | RefRPM | RefSkor |
| --- | --- | --- | --- | --- |
| ESİBR102 | 2.039,18 | 5,3468 | 71,6140 | 382,9069 |
| ESNONE127 | 145,0845 | 0,3804 | 86,7470 | 33,0001 |

#### Adim Adim Hesap

1. Senaryo sinifi neden bu?
- Saat=5.88, RefBulunan=2, RefBulunamayan=0, MakinedekiIsci=2, TOC=2
- Kural: Saat>0, tum referanslar var, 1den fazla isci, 1den fazla TOC.
1. Isci metraj orani ve sure payi
- Isci_Metraj_Orani = IsciToplamMetraj / MakineToplamMetraj = 2184.2600 / 2242.5300 = 0.974016
- Tablodaki Isci_Metraj_Orani = 0.974019
- Isci_Sure_Payi = Makine_Calisma_Saat x Isci_Metraj_Orani = 5.8800 x 0.974019 = 5.7272
- Tablodaki Isci_Sure_Payi = 5.7272
1. TOC bazli sure ve referans skor
- TOC-1: ESİBR102
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 5.7272 x (2039.1792 / 2184.2600) = 5.3468
- Tablodaki Sure = 5.3468
- Ref_Skor = Ref_RPM x TOC_Sure = 71.6140 x 5.3468 = 382.9057
- Tablodaki Ref_Skor = 382.9069
- TOC-2: ESNONE127
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 5.7272 x (145.0845 / 2184.2600) = 0.3804
- Tablodaki Sure = 0.3804
- Ref_Skor = Ref_RPM x TOC_Sure = 86.7470 x 0.3804 = 32.9986
- Tablodaki Ref_Skor = 33.0001
1. Gercek skor ve performans
- Referansli sure toplami = 5.7272
- Gercek_Skor = Makine_Devir_Ortalama x ReferansliSure = 127.9390 x 5.7272 = 732.7322
- Tablodaki Gercek_Skor = 732.7366
- Referans_Skor toplami = 415.9043
- Performans = Gercek / Referans x 100 = 732.7322 / 415.9043 x 100 = 176.1781
- Tablodaki Performans = 176.1780
1. Prim karari
- 3AyPerf=79.0662 | AylikPerf=81.6979 | Capa=79.0662 | Prim=True
- Kural: Performans >= Capa ? 176.1780 >= 79.0662 -> True
- Kazanilan_Isil_Para_TL = BirimFiyat x Performans = 2.7233 x 176.1780 = 479.7855
- Tablodaki Kazanilan_Isil_Para_TL = 479.7789

#### Canli View Dogrulamasi

| Alan | Deger |
| --- | --- |
| View Referans Skor | 415,9070 |
| View Gercek Skor | 732,7366 |
| View Performans | 176,1800 |
| View Signed Gunluk Prim TL | 398,3389 |
| View Aylik Net TL | 5.008,35 |
| View Capa | 79,0683 |
| View Isil Para Birim Fiyati | 2,7241 |

- Trace dagilim adedi: 26
- PASS | senaryo-canli-esleme::S4 | Gunluk view eslesmesi bulundu.
- PASS | senaryo-ref-skor::S4 | Uyumlu | Trace=415.907 | View=415.907
- PASS | senaryo-gercek-skor::S4 | Uyumlu | Trace=732.7366 | View=732.7366
- PASS | senaryo-performans::S4 | Uyumlu | Trace=176.178 | View=176.18
- PASS | senaryo-prim-tl::S4 | Versiyon drift | Trace=479.7789 | View=398.33887756999997
- PASS | senaryo-aylik-esleme::S4 | Aylik view eslesmesi bulundu.
- PASS | senaryo-aylik-net::S4 | Versiyon drift | Trace=6035.1745 | View=5008.3464
- PASS | senaryo-aylik-gun-bazli::S4 | Versiyon drift | Trace=6414.5992 | View=5325.6813

### S5 REFERANS_EKSIK_KISMI

- Tarih: 2026-03-07
- Vardiya: 16:00 / 24:00
- Makine: MersinMakine3
- Anonim isci: Personel-AD701E
- TOC listesi: AINONE152, MANONE165

#### Trace Ozet

| Alan | Deger |
| --- | --- |
| Scenario | S5 |
| RefBulunan | 1 |
| RefBulunamayan | 1 |
| IsciSayisi | 1 |
| TOCSayisi | 2 |
| IsciToplamMetraj | 25.327,02 |
| IsciSurePayi | 6,3400 |
| ReferansSkor | 1.022,71 |
| GercekSkor | 710,3965 |
| Performans | 69,4624 |
| Capa | 80,8333 |
| KazanilanTL | 0,0000 |

#### TOC Detaylari

| Toc | Metraj | Sure | RefRPM | RefSkor |
| --- | --- | --- | --- | --- |
| AINONE152 | 6.911,50 | 1,7301 | 591,1170 | 1.022,71 |
| MANONE165 | 18.415,52 | 4,6099 | None | None |

#### Adim Adim Hesap

1. Senaryo sinifi neden bu?
- Saat=6.34, RefBulunan=1, RefBulunamayan=1, MakinedekiIsci=1, TOC=2
- Kural: Saat>0, en az 1 referans var ama en az 1 TOC referanssiz.
1. Isci metraj orani ve sure payi
- Isci_Metraj_Orani = IsciToplamMetraj / MakineToplamMetraj = 25327.0200 / 25327.0200 = 1.000000
- Tablodaki Isci_Metraj_Orani = 1.000000
- Isci_Sure_Payi = Makine_Calisma_Saat x Isci_Metraj_Orani = 6.3400 x 1.000000 = 6.3400
- Tablodaki Isci_Sure_Payi = 6.3400
1. TOC bazli sure ve referans skor
- TOC-1: AINONE152
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 6.3400 x (6911.5038 / 25327.0200) = 1.7301
- Tablodaki Sure = 1.7301
- Ref_Skor = Ref_RPM x TOC_Sure = 591.1170 x 1.7301 = 1022.6915
- Tablodaki Ref_Skor = 1022.7067
- TOC-2: MANONE165
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 6.3400 x (18415.5201 / 25327.0200) = 4.6099
- Tablodaki Sure = 4.6099
- Ref_RPM yok -> bu TOC referans skoruna girmez
1. Gercek skor ve performans
- Referansli sure toplami = 1.7301
- Gercek_Skor = Makine_Devir_Ortalama x ReferansliSure = 410.6040 x 1.7301 = 710.3860
- Tablodaki Gercek_Skor = 710.3965
- Referans_Skor toplami = 1022.6915
- Performans = Gercek / Referans x 100 = 710.3860 / 1022.6915 x 100 = 69.4624
- Tablodaki Performans = 69.4624
1. Prim karari
- 3AyPerf=79.9786 | AylikPerf=84.4498 | Capa=80.8333 | Prim=False
- Kural: Performans >= Capa ? 69.4624 >= 80.8333 -> False
- Prim yoksa gunluk Kazanilan_Isil_Para_TL = 0.0

#### Canli View Dogrulamasi

| Alan | Deger |
| --- | --- |
| View Referans Skor | 2.955,56 |
| View Gercek Skor | 2.603,23 |
| View Performans | 88,0800 |
| View Signed Gunluk Prim TL | 242,0942 |
| View Aylik Net TL | 1.710,13 |
| View Capa | 80,8409 |
| View Isil Para Birim Fiyati | 2,7486 |

- Trace dagilim adedi: 79
- PASS | senaryo-canli-esleme::S5 | Gunluk view eslesmesi bulundu.
- PASS | senaryo-ref-skor::S5 | Versiyon drift | Trace=1022.7067 | View=2955.5579
- PASS | senaryo-gercek-skor::S5 | Versiyon drift | Trace=710.3965 | View=2603.2294
- PASS | senaryo-performans::S5 | Versiyon drift | Trace=69.4624 | View=88.08
- PASS | senaryo-prim-tl::S5 | Versiyon drift | Trace=-32.0094 | View=242.09421426
- PASS | senaryo-aylik-esleme::S5 | Aylik view eslesmesi bulundu.
- PASS | senaryo-aylik-net::S5 | Versiyon drift | Trace=694.2881 | View=1710.132
- PASS | senaryo-aylik-gun-bazli::S5 | Versiyon drift | Trace=781.9966 | View=1802.4775

### S6 REFERANS_EKSIK_TAMAMEN

- Tarih: 2025-03-15
- Vardiya: 08:00 / 16:00
- Makine: MersinMakine8
- Anonim isci: Personel-70E603
- TOC listesi: SKCEK166

#### Trace Ozet

| Alan | Deger |
| --- | --- |
| Scenario | S6 |
| RefBulunan | 0 |
| RefBulunamayan | 1 |
| IsciSayisi | 1 |
| TOCSayisi | 1 |
| IsciToplamMetraj | 16.098,02 |
| IsciSurePayi | 6,0600 |
| ReferansSkor | 0,0000 |
| GercekSkor | 0,0000 |
| Performans | None |
| Capa | None |
| KazanilanTL | None |

#### TOC Detaylari

| Toc | Metraj | Sure | RefRPM | RefSkor |
| --- | --- | --- | --- | --- |
| SKCEK166 | 16.098,02 | 6,0600 | None | None |

#### Adim Adim Hesap

1. Senaryo sinifi neden bu?
- Saat=6.06, RefBulunan=0, RefBulunamayan=1, MakinedekiIsci=1, TOC=1
- Kural: Saat>0 ama hic referans bulunamamis.
1. Isci metraj orani ve sure payi
- Isci_Metraj_Orani = IsciToplamMetraj / MakineToplamMetraj = 16098.0200 / 16098.0200 = 1.000000
- Tablodaki Isci_Metraj_Orani = 1.000000
- Isci_Sure_Payi = Makine_Calisma_Saat x Isci_Metraj_Orani = 6.0600 x 1.000000 = 6.0600
- Tablodaki Isci_Sure_Payi = 6.0600
1. TOC bazli sure ve referans skor
- TOC-1: SKCEK166
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 6.0600 x (16098.0168 / 16098.0200) = 6.0600
- Tablodaki Sure = 6.0600
- Ref_RPM yok -> bu TOC referans skoruna girmez
1. Gercek skor ve performans
- Referansli sure toplami = 0.0000
- Gercek_Skor = Makine_Devir_Ortalama x ReferansliSure = 364.3990 x 0.0000 = 0.0000
- Tablodaki Gercek_Skor = 0.0000
- Referans skoru 0 oldugu icin performans hesaplanmiyor (None).
1. Prim karari
- 3AyPerf=None | AylikPerf=61.3667 | Capa=None | Prim=None
- Performans veya Capa bos oldugu icin prim karari uretilmiyor / bos kaliyor.
- Prim yoksa gunluk Kazanilan_Isil_Para_TL = None

#### Canli View Dogrulamasi

| Alan | Deger |
| --- | --- |
| View Referans Skor | 1.955,44 |
| View Gercek Skor | 2.208,26 |
| View Performans | 112,9300 |
| View Signed Gunluk Prim TL | None |
| View Aylik Net TL | 0,0000 |
| View Capa | None |
| View Isil Para Birim Fiyati | 2,0498 |

- Trace dagilim adedi: 3
- PASS | senaryo-canli-esleme::S6 | Gunluk view eslesmesi bulundu.
- PASS | senaryo-ref-skor::S6 | Versiyon drift | Trace=0.0 | View=1955.4408
- PASS | senaryo-gercek-skor::S6 | Versiyon drift | Trace=0.0 | View=2208.2579
- PASS | senaryo-performans::S6 | Versiyon drift | Trace=None | View=112.93
- PASS | senaryo-prim-tl::S6 | Trace ve canli deger birlikte bos.
- PASS | senaryo-aylik-esleme::S6 | Aylik view eslesmesi bulundu.
- PASS | senaryo-aylik-net::S6 | Uyumlu | Trace=0.0 | View=0.0
- PASS | senaryo-aylik-gun-bazli::S6 | Uyumlu | Trace=0.0 | View=0.0

### S7 SIFIR_CALISMA

- Tarih: 2026-01-19
- Vardiya: 16:00 / 24:00
- Makine: MersinMakine16
- Anonim isci: Personel-3054FD
- TOC listesi: JOİBR165

#### Trace Ozet

| Alan | Deger |
| --- | --- |
| Scenario | S7 |
| RefBulunan | 1 |
| RefBulunamayan | 0 |
| IsciSayisi | 1 |
| TOCSayisi | 1 |
| IsciToplamMetraj | 9.903,46 |
| IsciSurePayi | 0,0000 |
| ReferansSkor | 0,0000 |
| GercekSkor | 0,0000 |
| Performans | None |
| Capa | 79,0662 |
| KazanilanTL | 0,0000 |

#### TOC Detaylari

| Toc | Metraj | Sure | RefRPM | RefSkor |
| --- | --- | --- | --- | --- |
| JOİBR165 | 9.903,46 | 0,0000 | 227,1380 | 0,0000 |

#### Adim Adim Hesap

1. Senaryo sinifi neden bu?
- Saat=0.0, RefBulunan=1, RefBulunamayan=0, MakinedekiIsci=1, TOC=1
- Kural: Makine_Calisma_Saat 0 veya NULL oldugu icin once S7ye dusuyor.
1. Isci metraj orani ve sure payi
- Isci_Metraj_Orani = IsciToplamMetraj / MakineToplamMetraj = 9903.4600 / 9903.4600 = 1.000000
- Tablodaki Isci_Metraj_Orani = 1.000000
- Isci_Sure_Payi = Makine_Calisma_Saat x Isci_Metraj_Orani = 0.0000 x 1.000000 = 0.0000
- Tablodaki Isci_Sure_Payi = 0.0000
1. TOC bazli sure ve referans skor
- TOC-1: JOİBR165
- TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj) = 0.0000 x (9903.4575 / 9903.4600) = 0.0000
- Tablodaki Sure = 0.0000
- Ref_Skor = Ref_RPM x TOC_Sure = 227.1380 x 0.0000 = 0.0000
- Tablodaki Ref_Skor = 0.0000
1. Gercek skor ve performans
- Referansli sure toplami = 0.0000
- Gercek_Skor = Makine_Devir_Ortalama x ReferansliSure = 0.0000 x 0.0000 = 0.0000
- Tablodaki Gercek_Skor = 0.0000
- Referans skoru 0 oldugu icin performans hesaplanmiyor (None).
1. Prim karari
- 3AyPerf=79.0662 | AylikPerf=81.6979 | Capa=79.0662 | Prim=False
- Performans veya Capa bos oldugu icin prim karari uretilmiyor / bos kaliyor.
- Prim yoksa gunluk Kazanilan_Isil_Para_TL = 0.0

#### Canli View Dogrulamasi

| Alan | Deger |
| --- | --- |
| View Referans Skor | 2.302,90 |
| View Gercek Skor | 1.703,79 |
| View Performans | 73,9800 |
| View Signed Gunluk Prim TL | -13,8488 |
| View Aylik Net TL | 655,5712 |
| View Capa | 79,0683 |
| View Isil Para Birim Fiyati | 2,7241 |

- Trace dagilim adedi: 287
- PASS | senaryo-canli-esleme::S7 | Gunluk view eslesmesi bulundu.
- PASS | senaryo-ref-skor::S7 | Versiyon drift | Trace=0.0 | View=2302.9032
- PASS | senaryo-gercek-skor::S7 | Versiyon drift | Trace=0.0 | View=1703.7915
- PASS | senaryo-performans::S7 | Versiyon drift | Trace=None | View=73.98
- PASS | senaryo-prim-tl::S7 | Versiyon drift | Trace=-0.0 | View=-13.8488
- PASS | senaryo-aylik-esleme::S7 | Aylik view eslesmesi bulundu.
- PASS | senaryo-aylik-net::S7 | Versiyon drift | Trace=919.2162 | View=655.5712
- PASS | senaryo-aylik-gun-bazli::S7 | Versiyon drift | Trace=1341.7175 | View=1113.9528

## 5. Gunlukten Ayliga Gecis

### Pozitif net prim ornegi

- Donem: 2026-03
- Anonim isci: Personel-E2AED4

#### Gunlukten Turetilen Ozet

| Alan | Deger |
| --- | --- |
| VardiyaSayisi | 13 |
| CalisanGunSayisi | 12 |
| PrimHakedilenVardiya | 12 |
| ToplamGercekSkor | 41.146,72 |
| ToplamReferansSkor | 41.268,33 |
| GunluktenHesaplananPerformansPct | 99,7053 |
| ToplamSignedPrimTL | 3.268,09 |

#### Aylik View

| Alan | Deger |
| --- | --- |
| Toplam_Vardiya_Sayisi | 13 |
| Calisan_Gun_Sayisi | 12 |
| Prim_Hakettigi_Vardiya_Sayisi | 12 |
| Performans_Yuzdesi | 99,7053 |
| Toplam_Kazanilan_Prim_TL | 3.357,43 |
| Gun_Devam_Orani | 1,0000 |
| Gun_Bazli_Duzeltilmis_Prim_TL | 3.357,43 |
| Atik_Verimlilik_Orani | 0,9919 |
| Atik_Duzeltmeli_Prim_TL | 3.330,12 |
| Aylik_Kaybedilen_Isil_Para_TL | 89,3424 |
| Aylik_Net_Kazanilan_TL | 3.240,78 |

#### Ilk 5 Gunluk Satir

| UretimTarihi | Vardiya | Makine | Gercek_Skor | Referans_Skor | Ref_Gerceklesme_Pct | Prim_Hakettigi_Mi | Kazanilan_Isil_Para | Kaybedilen_Isil_Para |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-03-02 | 16:00 / 24:00 | MersinMakine5 | 2.600,88 | 3.039,84 | 85,5600 | Evet | 85,5596 | 0,0000 |
| 2026-03-03 | 16:00 / 24:00 | MersinMakine5 | 3.828,68 | 3.822,25 | 100,1700 | Evet | 100,1682 | 0,0000 |
| 2026-03-04 | 16:00 / 24:00 | MersinMakine5 | 3.804,67 | 3.733,23 | 101,9100 | Evet | 101,9135 | 0,0000 |
| 2026-03-05 | 16:00 / 24:00 | MersinMakine5 | 3.294,87 | 3.886,10 | 84,7900 | Evet | 84,7860 | 0,0000 |
| 2026-03-06 | 16:00 / 24:00 | MersinMakine5 | 3.433,86 | 3.518,67 | 97,5900 | Evet | 97,5898 | 0,0000 |

1. Gunluk vardiyalar ayni isci-ay kombinasyonunda toplanir; vardiya sayisi ve calisan gun sayisi buradan gelir.
| Alan | Deger |
| --- | --- |
| ToplamVardiya | 13 |
| CalisanGun | 12 |
1. SUM(Gercek_Skor) ve SUM(Referans_Skor) ile aylik performans tekrar hesaplanir.
| Alan | Deger |
| --- | --- |
| ToplamGercekSkor | 41.146,72 |
| ToplamReferansSkor | 41.268,33 |
| GunluktenHesaplananPerformansPct | 99,7053 |
1. Toplam kazanilan prim TL once gun devam oranina, sonra atik verimlilik oranina gore duzeltilir.
| Alan | Deger |
| --- | --- |
| ToplamKazanilanPrimTL | 3.357,43 |
| GunDevamOrani | 1,0000 |
| AtikVerimlilikOrani | 0,9919 |
1. Kaybedilen isil para TL dusulerek aylik net kazanim elde edilir.
| Alan | Deger |
| --- | --- |
| AtikDuzeltmeliPrimTL | 3.330,12 |
| KaybedilenTL | 89,3424 |
| NetTL | 3.240,78 |

- PASS | aylik-zincir-esleme::Pozitif | Aylik view ornegi bulundu.
- PASS | aylik-vardiya-sayisi::Pozitif | Gunluk=13 | Aylik=13
- PASS | aylik-calisan-gun::Pozitif | Gunluk=12 | Aylik=12
- PASS | aylik-performans::Pozitif | Gunluk=99.7053 | Aylik=99.7053
- PASS | aylik-gun-bazli-formul::Pozitif | Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani
- PASS | aylik-atik-formul::Pozitif | Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani
- PASS | aylik-net-formul::Pozitif | Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL

### Negatif net prim ornegi

- Donem: 2026-03
- Anonim isci: Personel-3054FD

#### Gunlukten Turetilen Ozet

| Alan | Deger |
| --- | --- |
| VardiyaSayisi | 12 |
| CalisanGunSayisi | 12 |
| PrimHakedilenVardiya | 0 |
| ToplamGercekSkor | 30.079,95 |
| ToplamReferansSkor | 44.863,02 |
| GunluktenHesaplananPerformansPct | 67,0484 |
| ToplamSignedPrimTL | -434,0750 |

#### Aylik View

| Alan | Deger |
| --- | --- |
| Toplam_Vardiya_Sayisi | 12 |
| Calisan_Gun_Sayisi | 12 |
| Prim_Hakettigi_Vardiya_Sayisi | 0 |
| Performans_Yuzdesi | 67,0484 |
| Toplam_Kazanilan_Prim_TL | 0,0000 |
| Gun_Devam_Orani | 1,0000 |
| Gun_Bazli_Duzeltilmis_Prim_TL | 0,0000 |
| Atik_Verimlilik_Orani | 0,9877 |
| Atik_Duzeltmeli_Prim_TL | 0,0000 |
| Aylik_Kaybedilen_Isil_Para_TL | 434,0749 |
| Aylik_Net_Kazanilan_TL | -434,0749 |

#### Ilk 5 Gunluk Satir

| UretimTarihi | Vardiya | Makine | Gercek_Skor | Referans_Skor | Ref_Gerceklesme_Pct | Prim_Hakettigi_Mi | Kazanilan_Isil_Para | Kaybedilen_Isil_Para |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-03-02 | 16:00 / 24:00 | MersinMakine6 | 2.692,81 | 4.467,47 | 60,2800 | Hayir | 0,0000 | 56,5247 |
| 2026-03-03 | 16:00 / 24:00 | MersinMakine6 | 3.067,48 | 4.550,97 | 67,4000 | Hayir | 0,0000 | 36,9360 |
| 2026-03-04 | 16:00 / 24:00 | MersinMakine6 | 2.769,78 | 4.648,39 | 59,5900 | Hayir | 0,0000 | 58,4218 |
| 2026-03-05 | 16:00 / 24:00 | MersinMakine6 | 2.166,13 | 2.990,99 | 72,4200 | Hayir | 0,0000 | 23,1405 |
| 2026-03-06 | 16:00 / 24:00 | MersinMakine4 | 1.552,56 | 2.282,56 | 68,0200 | Hayir | 0,0000 | 35,2445 |

1. Gunluk vardiyalar ayni isci-ay kombinasyonunda toplanir; vardiya sayisi ve calisan gun sayisi buradan gelir.
| Alan | Deger |
| --- | --- |
| ToplamVardiya | 12 |
| CalisanGun | 12 |
1. SUM(Gercek_Skor) ve SUM(Referans_Skor) ile aylik performans tekrar hesaplanir.
| Alan | Deger |
| --- | --- |
| ToplamGercekSkor | 30.079,95 |
| ToplamReferansSkor | 44.863,02 |
| GunluktenHesaplananPerformansPct | 67,0484 |
1. Toplam kazanilan prim TL once gun devam oranina, sonra atik verimlilik oranina gore duzeltilir.
| Alan | Deger |
| --- | --- |
| ToplamKazanilanPrimTL | 0,0000 |
| GunDevamOrani | 1,0000 |
| AtikVerimlilikOrani | 0,9877 |
1. Kaybedilen isil para TL dusulerek aylik net kazanim elde edilir.
| Alan | Deger |
| --- | --- |
| AtikDuzeltmeliPrimTL | 0,0000 |
| KaybedilenTL | 434,0749 |
| NetTL | -434,0749 |

- PASS | aylik-zincir-esleme::Negatif | Aylik view ornegi bulundu.
- PASS | aylik-vardiya-sayisi::Negatif | Gunluk=12 | Aylik=12
- PASS | aylik-calisan-gun::Negatif | Gunluk=12 | Aylik=12
- PASS | aylik-performans::Negatif | Gunluk=67.0484 | Aylik=67.0484
- PASS | aylik-gun-bazli-formul::Negatif | Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani
- PASS | aylik-atik-formul::Negatif | Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani
- PASS | aylik-net-formul::Negatif | Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL

## 6. Net Prim Zinciri

- Zincir gorunen PDF akisi: Toplam_Kazanilan_Prim_TL -> Gun_Bazli_Duzeltilmis_Prim_TL -> Atik_Duzeltmeli_Prim_TL -> Aylik_Kaybedilen_Isil_Para_TL -> Aylik_Net_Kazanilan_TL
- Saat_Bazli_Duzeltilmis_Prim_TL tabloda saklanir fakat aylik karne zincirinin ana gorsel basamagi degildir.

### Pozitif net prim ornegi

| Alan | Deger |
| --- | --- |
| ToplamKazanilanPrimTL | 3.357,43 |
| GunBazliDuzeltilmisPrimTL | 3.357,43 |
| AtikDuzeltmeliPrimTL | 3.330,12 |
| KaybedilenTL | 89,3424 |
| NetPrimTL | 3.240,78 |

### Negatif net prim ornegi

| Alan | Deger |
| --- | --- |
| ToplamKazanilanPrimTL | 0,0000 |
| GunBazliDuzeltilmisPrimTL | 0,0000 |
| AtikDuzeltmeliPrimTL | 0,0000 |
| KaybedilenTL | 434,0749 |
| NetPrimTL | -434,0749 |

## 7. Karne Alan Sozlugu - Gunluk

| Karne Alani | Kaynak | Formul / Kural | Yuvarlama / Not |
| --- | --- | --- | --- |
| Uretim Tarihi | vw_Personel_Karne_Gunluk.UretimTarihi | Isci ozet view satirinin vardiya tarihi. | Gun.ay.yil formatinda gosterilir. |
| Vardiya | vw_Personel_Karne_Gunluk.Vardiya | Kaynak vardiya stringi dogrudan kullanilir. | Metin olarak gosterilir. |
| Makine | vw_Personel_Karne_Gunluk.Makine | Gunluk view, ayni gun-vardiya-isci icin makine listesini `STRING_AGG` ile toplar. | PDF katmani `MersinMakineX -> MMX` kisaltmasi uygular. |
| Ort. Devir | vw_Personel_Karne_Gunluk.Ort_Devir | Gunluk metraj view icindeki `AVG(MakineDevirSifirHaricOrtalama)`. | PDF ekranda 1 ondalik gosterir. |
| Calisma Suresi / Durus Suresi | vw_Personel_Karne_Gunluk.Calisma_Saat / Durus_Saat | Metraj_Atik_Analiz_Tablosu toplamlari. | Ondalik saat gosterilir; ayrica HH:MM kolonuna donusturulur. |
| Isci Toc Skoru | vw_Personel_Karne_Gunluk.Gercek_Skor | `Makine_Devir_Ortalama x Referansli_Sure_Toplam`. | PDF ekranda 2 ondalik gosterir. |
| Referans Toc Skoru | vw_Personel_Karne_Gunluk.Referans_Skor | `SUM(Hedef_RPM x TOC_Sure)`. | PDF ekranda 2 ondalik gosterir. |
| Toc Ref.Ger.% / Prim Hak.% | vw_Personel_Karne_Gunluk.Ref_Gerceklesme_Pct + Capa_Esik_Performans_Yuzdesi | Sol taraf gerceklesme, sag taraf cappa esigidir. | Sol taraf 2, sag taraf 1 ondalik ile gosterilir. |
| Sure Verimliligi | vw_Personel_Karne_Gunluk.Sure_Verimliligi_Pct | `Calisma_Saat / 7.5 x 100`. | %100 ustu olabilir; veri kaybi degildir. |
| Metraj / Uretilen Adet / Atik Kg | vw_Personel_Karne_Gunluk.Metraj / Uretilen_Adet / Atik_Kg | Gunluk metraj toplamlari. | Metraj ve atik 2 ondalik, adet tam sayi gibi gosterilir. |
| Kazan. / Kayb. Isil Para | vw_Personel_Karne_Gunluk.Kazanilan_Isil_Para + Kaybedilen_Isil_Para + Isil_Para_Birim_Fiyati | Prim kazanildiysa `Kazanilan_Isil_Para`; kaybedildiyse PDF katmani `-(Kaybedilen_Isil_Para / Isil_Para_Birim_Fiyati)` gosterir. | Signed gosterim PDF katmaninda turetilir. |
| Kazan. / Kayb. Prim TL | vw_Personel_Karne_Gunluk.Kazanilan_Isil_Para / Isil_Para_Birim_Fiyati / Kaybedilen_Isil_Para | Prim kazanildiysa `Kazanilan_Isil_Para x Isil_Para_Birim_Fiyati`; kaybedildiyse `-Kaybedilen_Isil_Para`. | Signed gosterim PDF katmaninda turetilir. |

## 8. Karne Alan Sozlugu - Aylik

| Karne Alani | Kaynak | Formul / Kural | Yuvarlama / Not |
| --- | --- | --- | --- |
| Personelin Calistigi Gun / Fabrikanin Calistigi Gun | vw_Personel_Karne_Aylik.Calisan_Gun_Sayisi / Aydaki_Uretim_Gunu_Sayisi | Aylik gun bazli agregasyon. | Tam sayi gosterilir. |
| Toplam Vardiya / Prim Hakedilen Vardiya | vw_Personel_Karne_Aylik.Toplam_Vardiya_Sayisi / Prim_Hakettigi_Vardiya_Sayisi | Aylik grup icindeki vardiya sayaci. | Tam sayi gosterilir. |
| Kritik Esik | PDF katmani, Capa_Esik_Performans_Yuzdesi | `Capa_Esik_Performans_Yuzdesi - 10`. | Yalnizca gorsel katmanda hesaplanir. |
| Performans Farki | PDF katmani, Performans_Yuzdesi + Capa_Esik_Performans_Yuzdesi | `Performans_Yuzdesi - Capa_Esik_Performans_Yuzdesi`; pozitif ise 0 gosterilir. | Negatif fark kirmizi gosterilir. |
| Toplam Metraj | vw_Personel_Karne_Aylik.Toplam_Isci_Toplam_Metraj | Aylik toplu metraj. | 2 ondalik gosterilir. |
| Kazanilan Isil Para | vw_Personel_Karne_Aylik.Aylik_Kazanilan_Isil_Para | Prim kazandirilan vardiyalardaki isil para adetleri toplami. | 2 ondalik gosterilir. |
| Isil Para Birim Fiyati | vw_Personel_Karne_Aylik.Isil_Para_Birim_Fiyati | `Aylik_Performans / 30`. | TL/adet olarak gosterilir. |
| Personel Aylik Performansi | vw_Personel_Karne_Aylik.Performans_Yuzdesi | `SUM(Gercek_Skor) / SUM(Referans_Skor) x 100`. | % olarak gosterilir. |
| Prim Haketme Siniri | vw_Personel_Karne_Aylik.Capa_Esik_Performans_Yuzdesi | 3 aylik sistem performansinin high-water-mark cappa esigi. | PDF ekranda 1 ondalik gosterir. |
| Saat Devam Orani / Saat Bazli Duzeltilmis Prim TL | vw_Personel_Karne_Aylik.Saat_Devam_Orani / Saat_Bazli_Duzeltilmis_Prim_TL | `Toplam_Isci_Sure_Payi / Calismasi_Gereken_Saat`, sonra `Toplam_Kazanilan_Prim_TL x Saat_Devam_Orani`. | Aylik tabloda saklanir; PDF zincirinde arka plan metriği olarak kalir. |
| Gun Devam Orani / Gun Bazli Duzeltilmis Prim TL | vw_Personel_Karne_Aylik.Gun_Devam_Orani / Gun_Bazli_Duzeltilmis_Prim_TL | `Calisan_Gun_Sayisi / Aydaki_Uretim_Gunu_Sayisi`, sonra `Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani`. | PDF net prim zincirinde kullanilan devam kesintisi budur. |
| Atik Verimlilik Orani / Atik Duzenlemeli Prim TL | vw_Personel_Karne_Aylik.Atik_Verimlilik_Orani / Atik_Duzeltmeli_Prim_TL | `(Toplam_Tahmini_Agirlik_Kg - Toplam_Atik_Kg) / Toplam_Tahmini_Agirlik_Kg`, sonra `Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani`. | Oran 0-1 arasidir; PDF bunu yuzde gibi gosterir. |
| Kaybedilen Isil Para / Kaybedilen TL / Net Prim TL | vw_Personel_Karne_Aylik.Aylik_Kaybedilen_Isil_Para / Aylik_Kaybedilen_Isil_Para_TL / Aylik_Net_Kazanilan_TL | Kayip adetleri `Capa - Performans` farklarindan gelir; TL'ye cevrildikten sonra `Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL` neti verir. | Net prim negatif olabilir. |

## 9. Kaynaklar

- `C:\Users\ali.cinar\Documents\Toc_MKRP_Prim_Hesaplama_Projesi\scenario_samples_2026-03-11.txt`
- `C:\Users\ali.cinar\Documents\Toc_MKRP_Prim_Hesaplama_Projesi\scenario_trace_detailed_2026-03-11.txt`
- `C:\Users\ali.cinar\Documents\Toc_Referans_Belirleme_Projesi`
- `C:\Users\ali.cinar\Documents\Toc_MKRP_Prim_Hesaplama_Projesi`
- `C:\Users\ali.cinar\Documents\Personel_Karne_Projesi`
