import pandas as pd
from .db_connector import get_connection


def get_daily_data(isci: str, yil: int, ay: int) -> pd.DataFrame:
    """
    Gunluk karne verilerini vardiyalik view'dan ceker.
    Her satir bir UretimTarihi + Vardiya kombinasyonudur.
    """
    sql = """
        SELECT
            UretimTarihi,
            Vardiya,
            Makine,
            Isci,
            Ort_Devir,
            Calisma_Saat,
            Durus_Saat,
            Sure_Verimliligi_Pct,
            Metraj,
            Uretilen_Adet,
            Atik_Kg,
            Gercek_Skor,
            Referans_Skor,
            Ref_Gerceklesme_Pct,
            Kazanilan_Isil_Para,
            Isil_Para_Birim_Fiyati,
            Capa_Esik_Performans_Yuzdesi,
            Kaybedilen_Isil_Para,
            Prim_Hakettigi_Mi
        FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Gunluk]
        WHERE Isci = ?
          AND Yil  = ?
          AND Ay   = ?
        ORDER BY UretimTarihi ASC, Vardiya ASC
    """
    with get_connection() as conn:
        df = pd.read_sql(sql, conn, params=[isci, yil, ay])
    return df


def get_monthly_summary(isci: str, yil: int, ay: int) -> pd.Series | None:
    """
    Aylik karne verilerini tekil aylik view'dan ceker.
    """
    sql = """
        SELECT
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
            Uretim_Agirlik_Kg,
            Atik_Duzeltmeli_Prim_TL,
            Aylik_Net_Kazanilan_TL,
            Toplam_Kazanilan_Prim_TL,
            Saat_Bazli_Duzeltilmis_Prim_TL,
            Gun_Bazli_Duzeltilmis_Prim_TL,
            Capa_Esik_Performans_Yuzdesi,
            Isci
        FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Aylik]
        WHERE Isci = ?
          AND Yil  = ?
          AND Ay   = ?
    """
    with get_connection() as conn:
        df = pd.read_sql(sql, conn, params=[isci, yil, ay])

    if df.empty:
        return None
    return df.iloc[0]


def get_cumulative_negative_prim(isci: str, yil: int, ay: int) -> float:
    """
    Aydan onceki aylarda iscinin negatif net primlerinin toplamini dondurur.
    View tekil en guncel satirlari tuttugu icin ek version secimi gerekmez.
    Subat (ay >= 2) itibaren gecerlidir; ay < 2 ise 0.0 dondurur.
    """
    if ay < 2:
        return 0.0
    sql = """
        SELECT COALESCE(SUM(Aylik_Net_Kazanilan_TL), 0) AS ToplamEksi
        FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Aylik]
        WHERE Isci = ?
          AND Yil = ?
          AND Ay < ?
          AND Aylik_Net_Kazanilan_TL < 0
    """
    with get_connection() as conn:
        df = pd.read_sql(sql, conn, params=[isci, yil, ay])
    if df.empty:
        return 0.0
    return float(df["ToplamEksi"].iloc[0])


def get_all_workers(yil: int, ay: int) -> list[str]:
    """
    Belirtilen yil ve ay icin tum benzersiz isci listesini dondurur.
    """
    sql = """
        SELECT DISTINCT Isci
        FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Aylik]
        WHERE Yil = ?
          AND Ay  = ?
        ORDER BY Isci
    """
    with get_connection() as conn:
        df = pd.read_sql(sql, conn, params=[yil, ay])
    return df["Isci"].tolist()
