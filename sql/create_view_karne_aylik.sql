-- =============================================
-- Personel Karne Projesi - Aylik Ozet VIEW
-- Kaynak: [VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current]
-- Guncelleme: 2026-04-27
-- =============================================

USE [VAT_DWH];
GO

CREATE OR ALTER VIEW [dbo].[vw_Personel_Karne_Aylik]
AS
SELECT
    Yil,
    Ay,
    Isci,
    Calisan_Gun_Sayisi,
    Aydaki_Uretim_Gunu_Sayisi,
    Toplam_Vardiya_Sayisi,
    Prim_Hakettigi_Vardiya_Sayisi,
    Performans_Yuzdesi,
    Toplam_Isci_Toplam_Metraj,
    Isil_Para_Birim_Fiyati,
    Aylik_Kazanilan_Isil_Para,
    Aylik_Kaybedilen_Isil_Para,
    Aylik_Kaybedilen_Isil_Para_TL,
    Saat_Devam_Orani,
    Gun_Devam_Orani,
    Atik_Verimlilik_Orani,
    Toplam_Atik_Kg,
    Toplam_Tahmini_Agirlik_Kg AS Uretim_Agirlik_Kg,
    Atik_Duzeltmeli_Prim_TL,
    Aylik_Net_Kazanilan_TL,
    Toplam_Kazanilan_Prim_TL,
    Saat_Bazli_Duzeltilmis_Prim_TL,
    Gun_Bazli_Duzeltilmis_Prim_TL,
    Capa_Esik_Performans_Yuzdesi,
    VersiyonID
FROM [VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current];
GO

-- Test sorgusu (SSMS'de calistirmak icin):
-- SELECT *
-- FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Aylik]
-- WHERE Isci = 'Yakup Aslan'
--   AND Yil  = 2026
--   AND Ay   = 1;
