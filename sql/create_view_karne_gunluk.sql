-- =============================================
-- Personel Karne Projesi - Gunluk Veri VIEW
-- Kaynak 1: [VAT_DWH].[dbo].[Metraj_Atik_Analiz_Tablosu]
-- Kaynak 2: [VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current]
-- Guncelleme: 2026-04-27
-- =============================================

USE [VAT_DWH];
GO

CREATE OR ALTER VIEW [dbo].[vw_Personel_Karne_Gunluk]
AS
WITH GunlukMetraj AS (
    SELECT
        m.UretimTarihi,
        m.Vardiya,
        m.Isci,
        STRING_AGG(m.Mak_No, ', ') WITHIN GROUP (ORDER BY m.Mak_No) AS Makine,
        ROUND(AVG(m.MakineDevirSifirHaricOrtalama), 1)               AS Ort_Devir,
        ROUND(SUM(m.MakineCalismaSaat), 2)                           AS Calisma_Saat,
        ROUND(SUM(m.MakineDurusSaat), 2)                             AS Durus_Saat,
        ROUND(
            CASE
                WHEN SUM(m.MakineCalismaSaat) IS NULL THEN NULL
                ELSE SUM(m.MakineCalismaSaat) / 7.5 * 100
            END
        , 1)                                                         AS Sure_Verimliligi_Pct,
        ROUND(SUM(m.ToplamMetraj), 2)                                AS Metraj,
        SUM(m.ToplamUretimAdet)                                      AS Uretilen_Adet,
        ROUND(SUM(m.ToplamAtikMiktarKg), 2)                          AS Atik_Kg
    FROM [VAT_DWH].[dbo].[Metraj_Atik_Analiz_Tablosu] m
    GROUP BY
        m.UretimTarihi,
        m.Vardiya,
        m.Isci
)
SELECT
    i.UretimTarihi,
    i.Vardiya,
    gm.Makine,
    i.Isci,
    gm.Ort_Devir,
    gm.Calisma_Saat,
    gm.Durus_Saat,
    gm.Sure_Verimliligi_Pct,
    gm.Metraj,
    gm.Uretilen_Adet,
    gm.Atik_Kg,
    i.Gercek_Skor,
    i.Referans_Skor,
    ROUND(i.Performans_Yuzdesi, 2)                                   AS Ref_Gerceklesme_Pct,
    i.Kazanilan_Isil_Para,
    i.Isil_Para_Birim_Fiyati,
    i.Capa_Esik_Performans_Yuzdesi,
    i.Kaybedilen_Isil_Para_TL                                        AS Kaybedilen_Isil_Para,
    i.Prim_Hakettigi_Mi,
    i.Yil,
    i.Ay
FROM [VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current] i
LEFT JOIN GunlukMetraj gm
    ON  gm.UretimTarihi = i.UretimTarihi
    AND gm.Vardiya      = i.Vardiya
    AND gm.Isci         = i.Isci;
GO

-- Test sorgusu (SSMS'de calistirmak icin):
-- SELECT *
-- FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Gunluk]
-- WHERE Isci = 'Yakup Aslan'
--   AND Yil  = 2026
--   AND Ay   = 1
-- ORDER BY UretimTarihi, Vardiya;
