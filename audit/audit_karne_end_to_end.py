"""
Personel Karne Projesi icin prim current view -> karne view -> PDF audit scripti.

Kontroller:
1. Gunluk ve aylik view satir eslesmeleri
2. View alanlarinin prim current view'lariyla dogrulugu
3. Fetcher katmaninin yalnizca view'lardan okuyor olmasi
4. PDF gosterim mantigindaki kritik sapmalar
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pyodbc


ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "audit" / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "audit_karne_end_to_end.txt"

PRIM_MASTER_CURRENT = "[VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Master_Tablo_Current]"
PRIM_ISCI_OZET_CURRENT = "[VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current]"
PRIM_AYLIK_OZET_CURRENT = "[VAT_DWH].[dbo].[vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current]"
KARNE_GUNLUK_VIEW = "[VAT_DWH].[dbo].[vw_Personel_Karne_Gunluk]"
KARNE_AYLIK_VIEW = "[VAT_DWH].[dbo].[vw_Personel_Karne_Aylik]"

PASS = "PASS"
FAIL = "FAIL"
WARN = "WARN"
INFO = "INFO"

results: list[tuple[str, str]] = []


def p(msg: str = "") -> None:
    print(msg)
    with OUT_FILE.open("a", encoding="utf-8") as fh:
        fh.write(msg + "\n")


def log(status: str, msg: str, detail: str = "") -> None:
    results.append((status, msg))
    icon = {
        PASS: "[OK]",
        FAIL: "[!!]",
        WARN: "[??]",
        INFO: "[--]",
    }[status]
    p(f"{icon} {msg}")
    if detail:
        for line in detail.rstrip().splitlines():
            p(f"     {line}")


def load_cfg() -> dict:
    with (ROOT / "config.json").open(encoding="utf-8") as fh:
        return json.load(fh)


def build_conn_strings(cfg: dict) -> list[str]:
    db = cfg["database"]
    base = (
        f"DRIVER={db['driver']};"
        f"SERVER={db['server']};"
        f"DATABASE={db['database']};"
        f"Trusted_Connection={db['trusted_connection']};"
    )
    conn_strings = [base]
    if "\\" in db["server"]:
        conn_strings.append(base + "Network=dbmslpcn;")
    return conn_strings


def connect(cfg: dict) -> pyodbc.Connection:
    last_error = None
    for conn_str in build_conn_strings(cfg):
        try:
            return pyodbc.connect(conn_str)
        except pyodbc.Error as exc:
            last_error = exc
    raise last_error


def read_sql(cfg: dict, sql: str, params: list | None = None) -> pd.DataFrame:
    with connect(cfg) as conn:
        return pd.read_sql(sql, conn, params=params)


def scalar(cfg: dict, sql: str, params: list | None = None):
    with connect(cfg) as conn:
        cur = conn.cursor()
        cur.execute(sql, params or [])
        row = cur.fetchone()
        return row[0] if row else None


def latest_month(cfg: dict) -> tuple[int, int] | None:
    row = read_sql(
        cfg,
        f"""
        SELECT TOP 1 Yil, Ay
        FROM {KARNE_AYLIK_VIEW}
        ORDER BY Yil DESC, Ay DESC
        """,
    )
    if row.empty:
        return None
    return int(row.iloc[0]["Yil"]), int(row.iloc[0]["Ay"])


def run_db_audit(cfg: dict) -> None:
    p("=" * 80)
    p("PERSONEL KARNE END-TO-END AUDIT")
    p(f"Tarih: {pd.Timestamp.now():%Y-%m-%d %H:%M:%S}")
    p("=" * 80)

    max_master_ver = scalar(
        cfg,
        f"SELECT ISNULL(MAX(VersiyonID), 0) FROM {PRIM_MASTER_CURRENT}",
    )
    max_ozet_ver = scalar(
        cfg,
        f"SELECT ISNULL(MAX(VersiyonID), 0) FROM {PRIM_ISCI_OZET_CURRENT}",
    )
    max_aylik_ver = scalar(
        cfg,
        f"SELECT ISNULL(MAX(VersiyonID), 0) FROM {PRIM_AYLIK_OZET_CURRENT}",
    )
    log(INFO, f"Current view versiyonlari: master={max_master_ver}, isci_ozet={max_ozet_ver}, aylik_ozet={max_aylik_ver}")

    dup_ozet = scalar(
        cfg,
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT UretimTarihi, Vardiya, Isci
            FROM {PRIM_ISCI_OZET_CURRENT}
            GROUP BY UretimTarihi, Vardiya, Isci
            HAVING COUNT(*) > 1
        ) x
        """,
    )
    if int(dup_ozet or 0) == 0:
        log(PASS, "Isci ozet current view'da duplicate yok")
    else:
        log(FAIL, f"Isci ozet current view'da {dup_ozet} duplicate kombinasyon var")

    dup_aylik = scalar(
        cfg,
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT Yil, Ay, Isci
            FROM {PRIM_AYLIK_OZET_CURRENT}
            GROUP BY Yil, Ay, Isci
            HAVING COUNT(*) > 1
        ) x
        """,
    )
    if int(dup_aylik or 0) == 0:
        log(PASS, "Aylik ozet current view'da duplicate yok")
    else:
        log(FAIL, f"Aylik ozet current view'da {dup_aylik} duplicate kombinasyon var")

    daily_view_count = scalar(
        cfg,
        f"SELECT COUNT(*) FROM {KARNE_GUNLUK_VIEW}",
    )
    uniq_ozet_count = scalar(
        cfg,
        f"""
        SELECT COUNT(*)
        FROM {PRIM_ISCI_OZET_CURRENT}
        """,
    )
    if int(daily_view_count or 0) == int(uniq_ozet_count or 0):
        log(PASS, "Karne gunluk view satir sayisi isci ozet current view ile birebir eslesiyor")
    else:
        log(
            FAIL,
            "Karne gunluk view satir sayisi isci ozet current view ile eslesmiyor",
            f"view={daily_view_count}, isci_ozet_current={uniq_ozet_count}",
        )

    monthly_view_count = scalar(
        cfg,
        f"SELECT COUNT(*) FROM {KARNE_AYLIK_VIEW}",
    )
    uniq_aylik_count = scalar(
        cfg,
        f"""
        SELECT COUNT(*)
        FROM {PRIM_AYLIK_OZET_CURRENT}
        """,
    )
    if int(monthly_view_count or 0) == int(uniq_aylik_count or 0):
        log(PASS, "Karne aylik view satir sayisi aylik ozet current view ile birebir eslesiyor")
    else:
        log(
            FAIL,
            "Karne aylik view satir sayisi aylik ozet current view ile eslesmiyor",
            f"view={monthly_view_count}, aylik_current={uniq_aylik_count}",
        )

    daily_field_checks = [
        ("Gercek_Skor", "Gercek_Skor"),
        ("Referans_Skor", "Referans_Skor"),
        ("Ref_Gerceklesme_Pct", "Performans_Yuzdesi"),
        ("Kazanilan_Isil_Para", "Kazanilan_Isil_Para"),
        ("Isil_Para_Birim_Fiyati", "Isil_Para_Birim_Fiyati"),
        ("Capa_Esik_Performans_Yuzdesi", "Capa_Esik_Performans_Yuzdesi"),
        ("Prim_Hakettigi_Mi", "Prim_Hakettigi_Mi"),
        ("Kaybedilen_Isil_Para", "Kaybedilen_Isil_Para_TL"),
    ]
    for view_col, src_col in daily_field_checks:
        mismatches = scalar(
            cfg,
            f"""
            SELECT COUNT(*)
            FROM {KARNE_GUNLUK_VIEW} v
            JOIN {PRIM_ISCI_OZET_CURRENT} o
              ON o.UretimTarihi = v.UretimTarihi
             AND o.Vardiya = v.Vardiya
             AND o.Isci = v.Isci
            WHERE
                (
                    v.[{view_col}] IS NULL AND o.[{src_col}] IS NOT NULL
                )
                OR (
                    v.[{view_col}] IS NOT NULL AND o.[{src_col}] IS NULL
                )
                OR (
                    v.[{view_col}] IS NOT NULL
                    AND o.[{src_col}] IS NOT NULL
                    AND ABS(CAST(v.[{view_col}] AS FLOAT) - CAST(o.[{src_col}] AS FLOAT)) > 0.01
                )
            """,
        )
        if int(mismatches or 0) == 0:
            log(PASS, f"Gunluk view alan eslesmesi dogru: {view_col} -> current.{src_col}")
        else:
            log(FAIL, f"Gunluk view alan eslesmesi bozuk: {view_col} -> current.{src_col}", f"mismatch={mismatches}")

    monthly_field_checks = [
        ("Performans_Yuzdesi", "Performans_Yuzdesi"),
        ("Toplam_Kazanilan_Prim_TL", "Toplam_Kazanilan_Prim_TL"),
        ("Aylik_Net_Kazanilan_TL", "Aylik_Net_Kazanilan_TL"),
        ("Gun_Bazli_Duzeltilmis_Prim_TL", "Gun_Bazli_Duzeltilmis_Prim_TL"),
        ("Atik_Duzeltmeli_Prim_TL", "Atik_Duzeltmeli_Prim_TL"),
        ("Capa_Esik_Performans_Yuzdesi", "Capa_Esik_Performans_Yuzdesi"),
    ]
    for view_col, src_col in monthly_field_checks:
        mismatches = scalar(
            cfg,
            f"""
            SELECT COUNT(*)
            FROM {KARNE_AYLIK_VIEW} v
            JOIN {PRIM_AYLIK_OZET_CURRENT} a
              ON a.Yil = v.Yil
             AND a.Ay = v.Ay
             AND a.Isci = v.Isci
            WHERE
                (
                    v.[{view_col}] IS NULL AND a.[{src_col}] IS NOT NULL
                )
                OR (
                    v.[{view_col}] IS NOT NULL AND a.[{src_col}] IS NULL
                )
                OR (
                    v.[{view_col}] IS NOT NULL
                    AND a.[{src_col}] IS NOT NULL
                    AND ABS(CAST(v.[{view_col}] AS FLOAT) - CAST(a.[{src_col}] AS FLOAT)) > 0.01
                )
            """,
        )
        if int(mismatches or 0) == 0:
            log(PASS, f"Aylik view alan eslesmesi dogru: {view_col} -> current.{src_col}")
        else:
            log(FAIL, f"Aylik view alan eslesmesi bozuk: {view_col} -> current.{src_col}", f"mismatch={mismatches}")

    sure_over_100 = read_sql(
        cfg,
        f"""
        SELECT
            COUNT(*) AS Adet,
            MAX(Sure_Verimliligi_Pct) AS MaxSurePct
        FROM {KARNE_GUNLUK_VIEW}
        WHERE Sure_Verimliligi_Pct > 100
        """,
    )
    over_count = int(sure_over_100.iloc[0]["Adet"] or 0)
    max_sure_pct = sure_over_100.iloc[0]["MaxSurePct"]
    if over_count == 0:
        log(PASS, "Gunluk view Sure_Verimliligi_Pct hicbir satirda %100'u asmiyor")
    else:
        log(
            WARN,
            "Gunluk view Sure_Verimliligi_Pct %100'u asan satirlar iceriyor",
            f"adet={over_count}, max={float(max_sure_pct):.2f}%",
        )

    month = latest_month(cfg)
    if month is not None:
        yil, ay = month
        worker_row = read_sql(
            cfg,
            f"""
            SELECT TOP 1 Isci, COUNT(*) AS SatirSayisi
            FROM {KARNE_GUNLUK_VIEW}
            WHERE Yil = ? AND Ay = ?
            GROUP BY Isci
            ORDER BY COUNT(*) DESC, Isci
            """,
            [yil, ay],
        )
        if not worker_row.empty:
            isci = str(worker_row.iloc[0]["Isci"])
            satir_sayisi = int(worker_row.iloc[0]["SatirSayisi"])
            log(INFO, "Ornek PDF testi icin secilen kayit", f"{isci} | {yil}-{ay:02d} | {satir_sayisi} satir")

            sample = read_sql(
                cfg,
                f"""
                SELECT TOP 5
                    UretimTarihi, Vardiya, Makine,
                    Gercek_Skor, Referans_Skor, Ref_Gerceklesme_Pct,
                    Kazanilan_Isil_Para, Isil_Para_Birim_Fiyati,
                    Kaybedilen_Isil_Para, Prim_Hakettigi_Mi
                FROM {KARNE_GUNLUK_VIEW}
                WHERE Isci = ? AND Yil = ? AND Ay = ?
                ORDER BY UretimTarihi, Vardiya
                """,
                [isci, yil, ay],
            )
            p("")
            p("Ornek gunluk satirlar:")
            p(sample.to_string(index=False))


def run_static_audit() -> None:
    pdf_src = (ROOT / "src" / "pdf_generator.py").read_text(encoding="utf-8")
    fetcher_src = (ROOT / "src" / "data_fetcher.py").read_text(encoding="utf-8")
    gunluk_sql = (ROOT / "sql" / "create_view_karne_gunluk.sql").read_text(encoding="utf-8")
    aylik_sql = (ROOT / "sql" / "create_view_karne_aylik.sql").read_text(encoding="utf-8")

    if 's = df["Kazanilan_Isil_Para"].dropna().astype(float).sum()' in pdf_src:
        log(
            FAIL,
            "PDF totals satirinda kaybedilen Isil Para negatifleri toplama dahil degil",
            "Negatif vardiyalarda satir icinde eksi gosteriliyor ama toplam satiri sadece pozitif Kazanilan_Isil_Para'yi topluyor.",
        )

    if 'kaz_sum = (df["Kazanilan_Isil_Para"].dropna().astype(float) *' in pdf_src:
        log(
            FAIL,
            "PDF totals satirinda kaybedilen Prim TL negatifleri toplama dahil degil",
            "Prim TL toplaminda sadece pozitif Kazanilan_Isil_Para x birim fiyat hesabi var; Kaybedilen_Isil_Para eksi toplamdan dusulmuyor.",
        )

    if "FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Gunluk]" in fetcher_src:
        log(PASS, "Gunluk fetcher karne gunluk view'undan veri okuyor")
    else:
        log(FAIL, "Gunluk fetcher karne gunluk view'undan okumuyor")

    if "FROM [VAT_DWH].[dbo].[vw_Personel_Karne_Aylik]" in fetcher_src:
        log(PASS, "Aylik fetcher karne aylik view'undan veri okuyor")
    else:
        log(FAIL, "Aylik fetcher karne aylik view'undan okumuyor")

    if "vw_Toc_Prim_Sistemi_Isci_Ozet_Tablo_Current" in gunluk_sql:
        log(PASS, "Karne gunluk SQL prim isci ozet current view'undan besleniyor")
    else:
        log(FAIL, "Karne gunluk SQL prim isci ozet current view'undan beslenmiyor")

    if "vw_Toc_Prim_Sistemi_Aylik_Ozet_Tablo_Current" in aylik_sql:
        log(PASS, "Karne aylik SQL prim aylik ozet current view'undan besleniyor")
    else:
        log(FAIL, "Karne aylik SQL prim aylik ozet current view'undan beslenmiyor")

    if "ROW_NUMBER()" in gunluk_sql or "ROW_NUMBER()" in aylik_sql:
        log(FAIL, "Karne SQL scriptlerinde artik prim versiyon secimi yapilmamali")
    else:
        log(PASS, "Karne SQL scriptlerinde lokal prim versiyon secimi yok")


def summarize() -> None:
    p("")
    p("=" * 80)
    p("OZET")
    p("=" * 80)
    pass_count = sum(1 for status, _ in results if status == PASS)
    fail_count = sum(1 for status, _ in results if status == FAIL)
    warn_count = sum(1 for status, _ in results if status == WARN)
    info_count = sum(1 for status, _ in results if status == INFO)

    p(f"PASS: {pass_count}")
    p(f"FAIL: {fail_count}")
    p(f"WARN: {warn_count}")
    p(f"INFO: {info_count}")

    if fail_count:
        p("")
        p("Kritik bulgular:")
        for status, msg in results:
            if status == FAIL:
                p(f" - {msg}")


def main() -> None:
    OUT_FILE.write_text("", encoding="utf-8")
    cfg = load_cfg()
    run_db_audit(cfg)
    p("")
    p("-" * 80)
    p("STATIK KOD AUDIT")
    p("-" * 80)
    run_static_audit()
    summarize()
    p("")
    p(f"Cikti dosyasi: {OUT_FILE}")


if __name__ == "__main__":
    main()
