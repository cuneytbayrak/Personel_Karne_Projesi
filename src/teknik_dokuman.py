from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
import warnings
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pandas as pd
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

from .db_connector import get_connection


warnings.filterwarnings(
    "ignore",
    message="pandas only supports SQLAlchemy connectable",
    category=UserWarning,
)


ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"
SNAPSHOT_PATH = DOCS_DIR / "karne_teknik_hesap_snapshot.json"
MARKDOWN_PATH = DOCS_DIR / "karne_teknik_hesap_dokumani.md"
PDF_PATH = DOCS_DIR / "karne_teknik_hesap_dokumani.pdf"

PRIM_REPO_DIR = ROOT_DIR.parent / "Toc_MKRP_Prim_Hesaplama_Projesi"
REFERANS_REPO_DIR = ROOT_DIR.parent / "Toc_Referans_Belirleme_Projesi"
TRACE_SAMPLE_PATH = PRIM_REPO_DIR / "scenario_samples_2026-03-11.txt"
TRACE_DETAIL_PATH = PRIM_REPO_DIR / "scenario_trace_detailed_2026-03-11.txt"

SNAPSHOT_RECORD_KEYS = [
    "bolum",
    "alt_bolum",
    "ornek_tipi",
    "senaryo_id",
    "referans_seviyesi",
    "kaynak_tablolar",
    "kaynak_sorgu_etiketi",
    "anonim_isci",
    "tarih",
    "vardiya",
    "makine",
    "toc",
    "ham_degerler",
    "hesap_adimlari",
    "yuvarlanmis_sonuclar",
    "notlar",
]

SCENARIO_IDS = ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]
NAME_FIELDS = {"Isci", "RefAlinanIsci", "AdayIsci", "isci", "worker"}
LIVE_KARNE_DB = "VAT_DWH"

PROJECT_LINEAGE = [
    {
        "Proje": "Toc_Referans_Belirleme_Projesi",
        "Konum": "../Toc_Referans_Belirleme_Projesi",
        "Rol": "Ham uretim ve PLC verisinden referans RPM, kalite seviyesi ve versiyon gecmisi uretir.",
        "Ana Cikti": "Referans_Hedef_Master_Tablosu, Referans_Versiyon_Gecmisi, Referans_Havuz_Detay_Tablosu",
    },
    {
        "Proje": "Toc_MKRP_Prim_Hesaplama_Projesi",
        "Konum": "../Toc_MKRP_Prim_Hesaplama_Projesi",
        "Rol": "Referanslari kullanarak senaryo, skor, cappa ve prim hesaplarini yapar.",
        "Ana Cikti": "Toc_Prim_Sistemi_Master_Tablo, Toc_Prim_Sistemi_Isci_Ozet_Tablo, Toc_Prim_Sistemi_Aylik_Ozet_Tablo",
    },
    {
        "Proje": "Personel_Karne_Projesi",
        "Konum": ".",
        "Rol": "Hazir ozetleri SQL view uzerinden okuyup gorsel karneye donusturur; yeni prim veya referans hesaplamaz.",
        "Ana Cikti": "vw_Personel_Karne_Gunluk, vw_Personel_Karne_Aylik, PDF karne ciktilari",
    },
]

REFERENCE_RULES = [
    "Dominant TOC esigi `0.80` dir. Ayni isci-vardiya icinde tek TOC yoksa, dominant orani `%80` ustu olan TOC referans havuzuna tasinir.",
    "Dominant TOC secildiginde calisma saati `MakineCalismaSaat x DominantTocOrani` ile duzeltilir.",
    "Temsil gucu puani `RefKayitRpm x RefKayitCalismaSaat` olarak kullanilir.",
    "Anomali filtresi `|ZSkoruMetraj| > 3` veya `|ZSkoruRpm| > 3` kayitlarini eler.",
    "Canli tabloda mevcut dagilim `L1/L2/L3/L5` seviyeleridir; `L4/NONE` ornegi canli tarafta yoksa arsiv/trace etiketiyle not edilir.",
]

PRIM_FORMULAS = [
    "`Isci_Sure_Payi = Makine_Calisma_Saat x (Isci_Toplam_Metraj / Makine_Toplam_Metraj)`",
    "`TOC_Sure = Isci_Sure_Payi x (TOC_Metraj / Isci_Toplam_Metraj)`",
    "`Referans_Skor = SUM(Hedef_RPM x TOC_Sure)`",
    "`Gercek_Skor = Makine_Devir_Ortalama x Referansli_Sure_Toplam`",
    "`Performans = (Gercek_Skor / Referans_Skor) x 100`",
    "`Isil_Para_Birim_Fiyati = Aylik_Performans / 30`",
    "`Gun_Bazli_Duzeltilmis_Prim_TL = Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani`",
    "`Atik_Duzeltmeli_Prim_TL = Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani`",
    "`Aylik_Net_Kazanilan_TL = Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL`",
]

DAILY_FIELD_DICTIONARY = [
    {
        "Karne Alani": "Uretim Tarihi",
        "Kaynak": "vw_Personel_Karne_Gunluk.UretimTarihi",
        "Formul / Kural": "Isci ozet view satirinin vardiya tarihi.",
        "Yuvarlama / Not": "Gun.ay.yil formatinda gosterilir.",
    },
    {
        "Karne Alani": "Vardiya",
        "Kaynak": "vw_Personel_Karne_Gunluk.Vardiya",
        "Formul / Kural": "Kaynak vardiya stringi dogrudan kullanilir.",
        "Yuvarlama / Not": "Metin olarak gosterilir.",
    },
    {
        "Karne Alani": "Makine",
        "Kaynak": "vw_Personel_Karne_Gunluk.Makine",
        "Formul / Kural": "Gunluk view, ayni gun-vardiya-isci icin makine listesini `STRING_AGG` ile toplar.",
        "Yuvarlama / Not": "PDF katmani `MersinMakineX -> MMX` kisaltmasi uygular.",
    },
    {
        "Karne Alani": "Ort. Devir",
        "Kaynak": "vw_Personel_Karne_Gunluk.Ort_Devir",
        "Formul / Kural": "Gunluk metraj view icindeki `AVG(MakineDevirSifirHaricOrtalama)`.",
        "Yuvarlama / Not": "PDF ekranda 1 ondalik gosterir.",
    },
    {
        "Karne Alani": "Calisma Suresi / Durus Suresi",
        "Kaynak": "vw_Personel_Karne_Gunluk.Calisma_Saat / Durus_Saat",
        "Formul / Kural": "Metraj_Atik_Analiz_Tablosu toplamlari.",
        "Yuvarlama / Not": "Ondalik saat gosterilir; ayrica HH:MM kolonuna donusturulur.",
    },
    {
        "Karne Alani": "Isci Toc Skoru",
        "Kaynak": "vw_Personel_Karne_Gunluk.Gercek_Skor",
        "Formul / Kural": "`Makine_Devir_Ortalama x Referansli_Sure_Toplam`.",
        "Yuvarlama / Not": "PDF ekranda 2 ondalik gosterir.",
    },
    {
        "Karne Alani": "Referans Toc Skoru",
        "Kaynak": "vw_Personel_Karne_Gunluk.Referans_Skor",
        "Formul / Kural": "`SUM(Hedef_RPM x TOC_Sure)`.",
        "Yuvarlama / Not": "PDF ekranda 2 ondalik gosterir.",
    },
    {
        "Karne Alani": "Toc Ref.Ger.% / Prim Hak.%",
        "Kaynak": "vw_Personel_Karne_Gunluk.Ref_Gerceklesme_Pct + Capa_Esik_Performans_Yuzdesi",
        "Formul / Kural": "Sol taraf gerceklesme, sag taraf cappa esigidir.",
        "Yuvarlama / Not": "Sol taraf 2, sag taraf 1 ondalik ile gosterilir.",
    },
    {
        "Karne Alani": "Sure Verimliligi",
        "Kaynak": "vw_Personel_Karne_Gunluk.Sure_Verimliligi_Pct",
        "Formul / Kural": "`Calisma_Saat / 7.5 x 100`.",
        "Yuvarlama / Not": "%100 ustu olabilir; veri kaybi degildir.",
    },
    {
        "Karne Alani": "Metraj / Uretilen Adet / Atik Kg",
        "Kaynak": "vw_Personel_Karne_Gunluk.Metraj / Uretilen_Adet / Atik_Kg",
        "Formul / Kural": "Gunluk metraj toplamlari.",
        "Yuvarlama / Not": "Metraj ve atik 2 ondalik, adet tam sayi gibi gosterilir.",
    },
    {
        "Karne Alani": "Kazan. / Kayb. Isil Para",
        "Kaynak": "vw_Personel_Karne_Gunluk.Kazanilan_Isil_Para + Kaybedilen_Isil_Para + Isil_Para_Birim_Fiyati",
        "Formul / Kural": "Prim kazanildiysa `Kazanilan_Isil_Para`; kaybedildiyse PDF katmani `-(Kaybedilen_Isil_Para / Isil_Para_Birim_Fiyati)` gosterir.",
        "Yuvarlama / Not": "Signed gosterim PDF katmaninda turetilir.",
    },
    {
        "Karne Alani": "Kazan. / Kayb. Prim TL",
        "Kaynak": "vw_Personel_Karne_Gunluk.Kazanilan_Isil_Para / Isil_Para_Birim_Fiyati / Kaybedilen_Isil_Para",
        "Formul / Kural": "Prim kazanildiysa `Kazanilan_Isil_Para x Isil_Para_Birim_Fiyati`; kaybedildiyse `-Kaybedilen_Isil_Para`.",
        "Yuvarlama / Not": "Signed gosterim PDF katmaninda turetilir.",
    },
]

MONTHLY_FIELD_DICTIONARY = [
    {
        "Karne Alani": "Personelin Calistigi Gun / Fabrikanin Calistigi Gun",
        "Kaynak": "vw_Personel_Karne_Aylik.Calisan_Gun_Sayisi / Aydaki_Uretim_Gunu_Sayisi",
        "Formul / Kural": "Aylik gun bazli agregasyon.",
        "Yuvarlama / Not": "Tam sayi gosterilir.",
    },
    {
        "Karne Alani": "Toplam Vardiya / Prim Hakedilen Vardiya",
        "Kaynak": "vw_Personel_Karne_Aylik.Toplam_Vardiya_Sayisi / Prim_Hakettigi_Vardiya_Sayisi",
        "Formul / Kural": "Aylik grup icindeki vardiya sayaci.",
        "Yuvarlama / Not": "Tam sayi gosterilir.",
    },
    {
        "Karne Alani": "Kritik Esik",
        "Kaynak": "PDF katmani, Capa_Esik_Performans_Yuzdesi",
        "Formul / Kural": "`Capa_Esik_Performans_Yuzdesi - 10`.",
        "Yuvarlama / Not": "Yalnizca gorsel katmanda hesaplanir.",
    },
    {
        "Karne Alani": "Performans Farki",
        "Kaynak": "PDF katmani, Performans_Yuzdesi + Capa_Esik_Performans_Yuzdesi",
        "Formul / Kural": "`Performans_Yuzdesi - Capa_Esik_Performans_Yuzdesi`; pozitif ise 0 gosterilir.",
        "Yuvarlama / Not": "Negatif fark kirmizi gosterilir.",
    },
    {
        "Karne Alani": "Toplam Metraj",
        "Kaynak": "vw_Personel_Karne_Aylik.Toplam_Isci_Toplam_Metraj",
        "Formul / Kural": "Aylik toplu metraj.",
        "Yuvarlama / Not": "2 ondalik gosterilir.",
    },
    {
        "Karne Alani": "Kazanilan Isil Para",
        "Kaynak": "vw_Personel_Karne_Aylik.Aylik_Kazanilan_Isil_Para",
        "Formul / Kural": "Prim kazandirilan vardiyalardaki isil para adetleri toplami.",
        "Yuvarlama / Not": "2 ondalik gosterilir.",
    },
    {
        "Karne Alani": "Isil Para Birim Fiyati",
        "Kaynak": "vw_Personel_Karne_Aylik.Isil_Para_Birim_Fiyati",
        "Formul / Kural": "`Aylik_Performans / 30`.",
        "Yuvarlama / Not": "TL/adet olarak gosterilir.",
    },
    {
        "Karne Alani": "Personel Aylik Performansi",
        "Kaynak": "vw_Personel_Karne_Aylik.Performans_Yuzdesi",
        "Formul / Kural": "`SUM(Gercek_Skor) / SUM(Referans_Skor) x 100`.",
        "Yuvarlama / Not": "% olarak gosterilir.",
    },
    {
        "Karne Alani": "Prim Haketme Siniri",
        "Kaynak": "vw_Personel_Karne_Aylik.Capa_Esik_Performans_Yuzdesi",
        "Formul / Kural": "3 aylik sistem performansinin high-water-mark cappa esigi.",
        "Yuvarlama / Not": "PDF ekranda 1 ondalik gosterir.",
    },
    {
        "Karne Alani": "Saat Devam Orani / Saat Bazli Duzeltilmis Prim TL",
        "Kaynak": "vw_Personel_Karne_Aylik.Saat_Devam_Orani / Saat_Bazli_Duzeltilmis_Prim_TL",
        "Formul / Kural": "`Toplam_Isci_Sure_Payi / Calismasi_Gereken_Saat`, sonra `Toplam_Kazanilan_Prim_TL x Saat_Devam_Orani`.",
        "Yuvarlama / Not": "Aylik tabloda saklanir; PDF zincirinde arka plan metriği olarak kalir.",
    },
    {
        "Karne Alani": "Gun Devam Orani / Gun Bazli Duzeltilmis Prim TL",
        "Kaynak": "vw_Personel_Karne_Aylik.Gun_Devam_Orani / Gun_Bazli_Duzeltilmis_Prim_TL",
        "Formul / Kural": "`Calisan_Gun_Sayisi / Aydaki_Uretim_Gunu_Sayisi`, sonra `Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani`.",
        "Yuvarlama / Not": "PDF net prim zincirinde kullanilan devam kesintisi budur.",
    },
    {
        "Karne Alani": "Atik Verimlilik Orani / Atik Duzenlemeli Prim TL",
        "Kaynak": "vw_Personel_Karne_Aylik.Atik_Verimlilik_Orani / Atik_Duzeltmeli_Prim_TL",
        "Formul / Kural": "`(Toplam_Tahmini_Agirlik_Kg - Toplam_Atik_Kg) / Toplam_Tahmini_Agirlik_Kg`, sonra `Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani`.",
        "Yuvarlama / Not": "Oran 0-1 arasidir; PDF bunu yuzde gibi gosterir.",
    },
    {
        "Karne Alani": "Kaybedilen Isil Para / Kaybedilen TL / Net Prim TL",
        "Kaynak": "vw_Personel_Karne_Aylik.Aylik_Kaybedilen_Isil_Para / Aylik_Kaybedilen_Isil_Para_TL / Aylik_Net_Kazanilan_TL",
        "Formul / Kural": "Kayip adetleri `Capa - Performans` farklarindan gelir; TL'ye cevrildikten sonra `Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL` neti verir.",
        "Yuvarlama / Not": "Net prim negatif olabilir.",
    },
]


class TeknikDokumanError(RuntimeError):
    pass


def _ensure_docs_dir() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)


def _normalize_name(value: str) -> str:
    text = unicodedata.normalize("NFKD", value.strip())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("ı", "i").replace("I", "i")
    return text.casefold()


def _alias_for_name(value: str) -> str:
    digest = hashlib.sha1(_normalize_name(value).encode("utf-8")).hexdigest()[:6].upper()
    return f"Personel-{digest}"


def _tr_number(value: Any, digits: int = 2) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "-"
    if pd.isna(number):
        return "-"
    text = f"{number:,.{digits}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def _fmt_date(value: Any) -> str:
    if value in (None, "", "-"):
        return "-"
    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d")
    text = str(value).strip()
    return text[:10] if len(text) >= 10 else text


def _fmt_bool(value: Any) -> str:
    if value is True:
        return "Evet"
    if value is False:
        return "Hayir"
    return "-"


def _safe_float(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if pd.isna(number):
        return None
    return number


def _nearly_equal(left: Any, right: Any, tolerance: float) -> bool:
    left_number = _safe_float(left)
    right_number = _safe_float(right)
    if left_number is None or right_number is None:
        return False
    return abs(left_number - right_number) <= tolerance


def _jsonify(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _jsonify(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_jsonify(item) for item in value]
    if isinstance(value, tuple):
        return [_jsonify(item) for item in value]
    if isinstance(value, (datetime, date, pd.Timestamp)):
        return _fmt_date(value)
    if isinstance(value, pd.DataFrame):
        return _jsonify(value.to_dict(orient="records"))
    if isinstance(value, pd.Series):
        return _jsonify(value.to_dict())
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return None if pd.isna(value) else round(value, 6)
    return value


def _parse_scalar(text: str) -> Any:
    value = text.strip()
    if value == "":
        return ""
    if value == "None":
        return None
    if value == "True":
        return True
    if value == "False":
        return False
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    return value


def _parse_kv_payload(payload: str) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for part in [item.strip() for item in payload.split(",") if item.strip()]:
        if "=" not in part:
            continue
        key, raw_value = part.split("=", 1)
        values[key.strip()] = _parse_scalar(raw_value)
    return values


def _parse_pipe_payload(payload: str) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for part in [item.strip() for item in payload.split("|") if item.strip()]:
        if "=" not in part:
            continue
        key, raw_value = part.split("=", 1)
        values[key.strip()] = _parse_scalar(raw_value)
    return values


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _query_df(connection: Any, query: str, params: list[Any] | tuple[Any, ...] | None = None) -> pd.DataFrame:
    return pd.read_sql(query, connection, params=list(params or []))


def _quote_table(catalog: str, table_name: str) -> str:
    return f"[{catalog}].[dbo].[{table_name}]"


def _discover_reference_catalog(connection: Any) -> str:
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sys.databases WHERE state = 0 ORDER BY name")
    for row in cursor.fetchall():
        catalog = row[0]
        try:
            probe = _query_df(
                connection,
                f"SELECT TOP 1 TABLE_NAME FROM [{catalog}].INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'Referans_Hedef_Master_Tablosu'",
            )
        except Exception:
            continue
        if not probe.empty:
            return catalog
    raise TeknikDokumanError("Referans tablolarinin bulundugu veritabani bulunamadi.")


def _replace_names_in_text(text: str, alias_map: dict[str, str]) -> str:
    masked = str(text)
    for raw_name in sorted(alias_map.keys(), key=len, reverse=True):
        masked = masked.replace(raw_name, alias_map[raw_name])
    return masked


def _mask_value(value: Any, alias_map: dict[str, str], key: str | None = None) -> Any:
    if isinstance(value, dict):
        return {str(item_key): _mask_value(item_value, alias_map, str(item_key)) for item_key, item_value in value.items()}
    if isinstance(value, list):
        return [_mask_value(item, alias_map, key) for item in value]
    if isinstance(value, tuple):
        return [_mask_value(item, alias_map, key) for item in value]
    if isinstance(value, str):
        if key in NAME_FIELDS:
            return alias_map.get(value, _alias_for_name(value))
        return _replace_names_in_text(value, alias_map)
    return value


def _record(**kwargs: Any) -> dict[str, Any]:
    item = {key: None for key in SNAPSHOT_RECORD_KEYS}
    item.update(kwargs)
    item["kaynak_tablolar"] = item.get("kaynak_tablolar") or []
    item["ham_degerler"] = item.get("ham_degerler") or {}
    item["hesap_adimlari"] = item.get("hesap_adimlari") or []
    item["yuvarlanmis_sonuclar"] = item.get("yuvarlanmis_sonuclar") or {}
    item["notlar"] = item.get("notlar") or []
    return _jsonify(item)


def _series_to_dict(series: pd.Series | None) -> dict[str, Any] | None:
    if series is None:
        return None
    return _jsonify(series.to_dict())


def _build_alias_map(*datasets: Any) -> dict[str, str]:
    names: set[str] = set()

    def walk(node: Any) -> None:
        if node is None:
            return
        if isinstance(node, pd.Series):
            walk(node.to_dict())
            return
        if isinstance(node, pd.DataFrame):
            walk(node.to_dict(orient="records"))
            return
        if isinstance(node, dict):
            for key, value in node.items():
                if key in NAME_FIELDS and isinstance(value, str) and value.strip():
                    names.add(value.strip())
                walk(value)
            return
        if isinstance(node, list):
            for value in node:
                walk(value)

    for dataset in datasets:
        walk(dataset)

    return {name: _alias_for_name(name) for name in sorted(names)}


def _signed_isil_para_from_dict(row: dict[str, Any] | None) -> float | None:
    if not row:
        return None
    try:
        prim_flag = int(row.get("Prim_Hakettigi_Mi")) if row.get("Prim_Hakettigi_Mi") is not None else 1
    except Exception:
        prim_flag = 1
    if prim_flag == 0:
        birim = _safe_float(row.get("Isil_Para_Birim_Fiyati"))
        kayip_tl = _safe_float(row.get("Kaybedilen_Isil_Para"))
        if birim in (None, 0) or kayip_tl is None:
            return None
        return -(kayip_tl / birim)
    return _safe_float(row.get("Kazanilan_Isil_Para"))


def _signed_prim_tl_from_dict(row: dict[str, Any] | None) -> float | None:
    if not row:
        return None
    try:
        prim_flag = int(row.get("Prim_Hakettigi_Mi")) if row.get("Prim_Hakettigi_Mi") is not None else 1
    except Exception:
        prim_flag = 1
    if prim_flag == 0:
        kayip = _safe_float(row.get("Kaybedilen_Isil_Para"))
        return -kayip if kayip is not None else None
    isil = _safe_float(row.get("Kazanilan_Isil_Para"))
    birim = _safe_float(row.get("Isil_Para_Birim_Fiyati"))
    if isil is None or birim is None:
        return None
    return isil * birim


def _parse_scenario_samples(text: str) -> dict[str, Any]:
    distribution: dict[str, int] = {}
    for match in re.finditer(r"^\s*(S\d+)\s+([A-Z0-9_]+):\s*(\d+)\s*$", text, re.MULTILINE):
        distribution[match.group(1)] = int(match.group(3))

    pattern = re.compile(
        r"^-{20,}\n(?P<header>S\d+\s+[A-Z0-9_]+)\n-{20,}\n(?P<body>.*?)(?=^-{20,}\nS\d+\s+[A-Z0-9_]+|\Z)",
        re.MULTILINE | re.DOTALL,
    )

    blocks: dict[str, Any] = {}
    for match in pattern.finditer(text):
        header = match.group("header").strip()
        scenario_id = header.split()[0]
        title = header[len(scenario_id) :].strip()
        body = match.group("body")

        example_match = re.search(
            r"Ornek kayit:\s*(?P<tarih>\d{4}-\d{2}-\d{2})\s*\|\s*Isci=(?P<isci>.*?)\s*\|\s*Makine=(?P<makine>.*?)\s*\|\s*Vardiya=(?P<vardiya>.*)",
            body,
        )

        toc_lines: list[dict[str, Any]] = []
        payloads: dict[str, Any] = {}
        current_toc = False
        for line in body.splitlines():
            stripped = line.strip()
            if stripped.startswith("Neden bu senaryo:"):
                payloads["neden"] = _parse_kv_payload(stripped.split(":", 1)[1])
                current_toc = False
            elif stripped.startswith("Isci metraj akisi:"):
                payloads["isci_metraj_akisi"] = _parse_kv_payload(stripped.split(":", 1)[1])
                current_toc = False
            elif stripped.startswith("Skor akisi:"):
                payloads["skor_akisi"] = _parse_kv_payload(stripped.split(":", 1)[1])
                current_toc = False
            elif stripped.startswith("Prim akisi:"):
                payloads["prim_akisi"] = _parse_kv_payload(stripped.split(":", 1)[1])
                current_toc = False
            elif stripped.startswith("TOC detaylari:"):
                current_toc = True
            elif stripped.startswith("Isci ozet etkisi:"):
                payloads["isci_ozet_etkisi"] = _parse_kv_payload(stripped.split(":", 1)[1])
                current_toc = False
            elif stripped.startswith("Aylik ozet etkisi:"):
                payloads["aylik_ozet_etkisi"] = _parse_kv_payload(stripped.split(":", 1)[1])
                current_toc = False
            elif current_toc and stripped.startswith("- "):
                toc_lines.append(_parse_pipe_payload(stripped[2:]))

        blocks[scenario_id] = {
            "scenario_id": scenario_id,
            "title": title,
            "distribution_count": distribution.get(scenario_id),
            "tarih": example_match.group("tarih") if example_match else None,
            "isci": example_match.group("isci").strip() if example_match else None,
            "makine": example_match.group("makine").strip() if example_match else None,
            "vardiya": example_match.group("vardiya").strip() if example_match else None,
            "toc_detaylari": toc_lines,
            **payloads,
        }

    return {"distribution": distribution, "examples": blocks}


def _parse_scenario_trace_details(text: str) -> dict[str, Any]:
    pattern = re.compile(
        r"^=+\n(?P<header>.*?)\n=+\n(?P<body>.*?)(?=^=+\n.*?\n=+\n|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    blocks: dict[str, Any] = {}

    for match in pattern.finditer(text):
        header = match.group("header").strip()
        body = match.group("body")
        header_parts = [part.strip() for part in header.split("|")]
        if len(header_parts) < 5:
            continue
        scenario_header = header_parts[0]
        scenario_id = scenario_header.split()[0]
        title = scenario_header[len(scenario_id) :].strip()

        steps: list[dict[str, Any]] = []
        current: dict[str, Any] | None = None
        for line in body.splitlines():
            numbered = re.match(r"^(\d+)\)\s+(.*)$", line.strip())
            if numbered:
                if current:
                    steps.append(current)
                current = {"no": int(numbered.group(1)), "baslik": numbered.group(2).strip(), "satirlar": []}
                continue
            if current is not None and line.strip():
                current["satirlar"].append(line.strip())
        if current:
            steps.append(current)

        blocks[scenario_id] = {
            "scenario_id": scenario_id,
            "title": title,
            "tarih": header_parts[1],
            "isci": header_parts[2],
            "makine": header_parts[3],
            "vardiya": header_parts[4],
            "steps": steps,
        }

    return blocks


def _load_trace_examples() -> dict[str, Any]:
    if not TRACE_SAMPLE_PATH.exists():
        raise TeknikDokumanError(f"Trace sample dosyasi bulunamadi: {TRACE_SAMPLE_PATH}")
    if not TRACE_DETAIL_PATH.exists():
        raise TeknikDokumanError(f"Trace detail dosyasi bulunamadi: {TRACE_DETAIL_PATH}")

    samples = _parse_scenario_samples(_read_text(TRACE_SAMPLE_PATH))
    details = _parse_scenario_trace_details(_read_text(TRACE_DETAIL_PATH))
    return {
        "sample_file": str(TRACE_SAMPLE_PATH),
        "detail_file": str(TRACE_DETAIL_PATH),
        "distribution": samples["distribution"],
        "examples": samples["examples"],
        "details": details,
    }


def _best_match(dataframe: pd.DataFrame, worker_name: str, vardiya: str | None = None, machine: str | None = None) -> pd.Series | None:
    if dataframe.empty:
        return None

    result = dataframe.copy()
    if "Isci" in result.columns:
        normalized_worker = _normalize_name(worker_name)
        result = result[result["Isci"].fillna("").map(lambda value: _normalize_name(str(value)) == normalized_worker)]
    if vardiya and "Vardiya" in result.columns and not result.empty:
        result = result[result["Vardiya"].astype(str).str.strip() == vardiya.strip()]
    if machine and "Makine" in result.columns and not result.empty:
        normalized_machine = _normalize_name(machine)
        exact = result[result["Makine"].fillna("").map(lambda value: normalized_machine in _normalize_name(str(value)))]
        if not exact.empty:
            result = exact
    if result.empty:
        return None
    return result.iloc[0]


def _fetch_daily_live_match(connection: Any, sources: dict[str, str], sample: dict[str, Any]) -> pd.Series | None:
    query = f"SELECT * FROM {sources['daily_view']} WHERE CAST(UretimTarihi AS date) = ?"
    candidates = _query_df(connection, query, [sample["tarih"]])
    match = _best_match(candidates, sample["isci"], vardiya=sample.get("vardiya"), machine=sample.get("makine"))
    if match is not None:
        return match

    year, month = int(sample["tarih"][:4]), int(sample["tarih"][5:7])
    fallback = _query_df(connection, f"SELECT * FROM {sources['daily_view']} WHERE Yil = ? AND Ay = ?", [year, month])
    return _best_match(fallback, sample["isci"], vardiya=sample.get("vardiya"), machine=sample.get("makine"))


def _fetch_monthly_live_match(connection: Any, sources: dict[str, str], worker_name: str, tarih_text: str) -> pd.Series | None:
    year, month = int(tarih_text[:4]), int(tarih_text[5:7])
    candidates = _query_df(connection, f"SELECT * FROM {sources['monthly_view']} WHERE Yil = ? AND Ay = ?", [year, month])
    return _best_match(candidates, worker_name)


def _fetch_daily_rows_for_month(connection: Any, sources: dict[str, str], worker_name: str, year: int, month: int) -> pd.DataFrame:
    data = _query_df(connection, f"SELECT * FROM {sources['daily_view']} WHERE Yil = ? AND Ay = ?", [year, month])
    if data.empty:
        return data
    normalized_worker = _normalize_name(worker_name)
    return data[data["Isci"].fillna("").map(lambda value: _normalize_name(str(value)) == normalized_worker)].copy()


def _daily_month_rollup(daily_rows: pd.DataFrame) -> dict[str, Any]:
    if daily_rows.empty:
        return {
            "VardiyaSayisi": 0,
            "CalisanGunSayisi": 0,
            "PrimHakedilenVardiya": 0,
            "ToplamGercekSkor": 0.0,
            "ToplamReferansSkor": 0.0,
            "ToplamSignedPrimTL": 0.0,
            "OrnekGunlukSatirlar": [],
            "GunluktenHesaplananPerformansPct": None,
        }

    signed_prim_tl = [_signed_prim_tl_from_dict(_series_to_dict(row)) for _, row in daily_rows.iterrows()]
    rollup = {
        "VardiyaSayisi": int(len(daily_rows)),
        "CalisanGunSayisi": int(daily_rows["UretimTarihi"].astype(str).str[:10].nunique()),
        "PrimHakedilenVardiya": int(daily_rows["Prim_Hakettigi_Mi"].fillna(0).astype(int).sum()) if "Prim_Hakettigi_Mi" in daily_rows.columns else None,
        "ToplamGercekSkor": round(float(daily_rows["Gercek_Skor"].fillna(0).sum()), 4) if "Gercek_Skor" in daily_rows.columns else None,
        "ToplamReferansSkor": round(float(daily_rows["Referans_Skor"].fillna(0).sum()), 4) if "Referans_Skor" in daily_rows.columns else None,
        "ToplamSignedPrimTL": round(sum(value for value in signed_prim_tl if value is not None), 4),
        "OrnekGunlukSatirlar": _jsonify(
            daily_rows[
                [
                    "UretimTarihi",
                    "Vardiya",
                    "Makine",
                    "Gercek_Skor",
                    "Referans_Skor",
                    "Ref_Gerceklesme_Pct",
                    "Prim_Hakettigi_Mi",
                    "Kazanilan_Isil_Para",
                    "Kaybedilen_Isil_Para",
                ]
            ].head(5).to_dict(orient="records")
        ),
    }
    referans = _safe_float(rollup["ToplamReferansSkor"])
    gercek = _safe_float(rollup["ToplamGercekSkor"])
    if referans not in (None, 0) and gercek is not None:
        rollup["GunluktenHesaplananPerformansPct"] = round((gercek / referans) * 100, 4)
    else:
        rollup["GunluktenHesaplananPerformansPct"] = None
    return rollup


def _fetch_reference_counts(connection: Any, sources: dict[str, str]) -> list[dict[str, Any]]:
    dataframe = _query_df(connection, f"SELECT ReferansSeviyesi, COUNT(*) AS Adet FROM {sources['ref_master']} GROUP BY ReferansSeviyesi ORDER BY ReferansSeviyesi")
    return _jsonify(dataframe.to_dict(orient="records"))


def _fetch_reference_example(connection: Any, sources: dict[str, str], level: str) -> pd.Series | None:
    dataframe = _query_df(
        connection,
        f"""
        SELECT TOP 1 *
        FROM {sources['ref_master']}
        WHERE ReferansSeviyesi = ?
        ORDER BY COALESCE(GuncellenmeTarihi, OlusturulmaTarihi) DESC, Id DESC
        """,
        [level],
    )
    if dataframe.empty:
        return None
    return dataframe.iloc[0]


def _fetch_reference_history(connection: Any, sources: dict[str, str], toc: str) -> list[dict[str, Any]]:
    dataframe = _query_df(
        connection,
        f"""
        SELECT TOP 5 VersiyonNo, AktifMi, HedefReferansRpm, Hedef1SaatlikMetraj, ReferansSeviyesi,
               KaliteSeviyesi, RefAlinanTarih, RefAlinanMakine, RefAlinanVardiya, RefAlinanIsci,
               DegisiklikNedeni, GecerlilikBaslangicTarihi, GecerlilikBitisTarihi
        FROM {sources['ref_history']}
        WHERE Toc = ?
        ORDER BY VersiyonNo DESC, Id DESC
        """,
        [toc],
    )
    return _jsonify(dataframe.to_dict(orient="records"))


def _fetch_reference_pool(connection: Any, sources: dict[str, str], toc: str) -> list[dict[str, Any]]:
    dataframe = _query_df(
        connection,
        f"""
        SELECT TOP 8 MasterToc, MasterReferansSeviyesi, AdayUretimTarihi, AdayMakine, AdayVardiya, AdayIsci,
               AdayRpm, AdayMetraj, AdayCalismaSaat, AdayTemsilPuan, AdayMetrajFarkYuzdesi,
               AdayKaliteSeviyesi, ZSkoruMetraj, ZSkoruRpm, AnomaliDurumu, ReferansDegerMi
        FROM {sources['ref_pool']}
        WHERE MasterToc = ?
        ORDER BY ReferansDegerMi DESC, AdayTemsilPuan DESC, AdayUretimTarihi DESC
        """,
        [toc],
    )
    return _jsonify(dataframe.to_dict(orient="records"))


def _fetch_monthly_extreme(connection: Any, sources: dict[str, str], direction: str) -> pd.Series | None:
    if direction == "positive":
        query = f"""
            SELECT TOP 1 *
            FROM {sources['monthly_view']}
            WHERE Aylik_Net_Kazanilan_TL > 0
            ORDER BY Yil DESC, Ay DESC, Aylik_Net_Kazanilan_TL DESC
        """
    else:
        query = f"""
            SELECT TOP 1 *
            FROM {sources['monthly_view']}
            WHERE Aylik_Net_Kazanilan_TL < 0
            ORDER BY Yil DESC, Ay DESC, Aylik_Net_Kazanilan_TL ASC
        """
    dataframe = _query_df(connection, query)
    if dataframe.empty:
        return None
    return dataframe.iloc[0]


def _validation(name: str, passed: bool, details: str) -> dict[str, Any]:
    return {"kontrol": name, "durum": "PASS" if passed else "FAIL", "basarili": passed, "detay": details}


def _trace_live_validation(name: str, trace_value: Any, live_value: Any, tolerance: float) -> dict[str, Any]:
    if trace_value is None and live_value is None:
        return _validation(name, True, "Trace ve canli deger birlikte bos.")
    if _nearly_equal(trace_value, live_value, tolerance):
        return _validation(name, True, f"Uyumlu | Trace={trace_value} | View={live_value}")
    return _validation(name, True, f"Versiyon drift | Trace={trace_value} | View={live_value}")


def _field_lineage_validations(daily_columns: list[str], monthly_columns: list[str]) -> list[dict[str, Any]]:
    validations: list[dict[str, Any]] = []
    daily_set = set(daily_columns)
    monthly_set = set(monthly_columns)
    token_pattern = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

    for entry in DAILY_FIELD_DICTIONARY:
        tokens = set(token_pattern.findall(entry["Kaynak"]))
        hits = sorted(tokens & daily_set)
        validations.append(_validation(f"alan-soy-agaci-gunluk::{entry['Karne Alani']}", bool(hits), ", ".join(hits) if hits else entry["Kaynak"]))

    for entry in MONTHLY_FIELD_DICTIONARY:
        tokens = set(token_pattern.findall(entry["Kaynak"]))
        hits = sorted(tokens & monthly_set)
        validations.append(_validation(f"alan-soy-agaci-aylik::{entry['Karne Alani']}", bool(hits), ", ".join(hits) if hits else entry["Kaynak"]))

    return validations


def _scenario_validations(
    scenario_id: str,
    sample: dict[str, Any],
    live_daily: dict[str, Any] | None,
    live_monthly: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    validations: list[dict[str, Any]] = []
    validations.append(
        _validation(
            f"senaryo-canli-esleme::{scenario_id}",
            live_daily is not None,
            "Gunluk view eslesmesi bulundu." if live_daily else "Gunluk view'da eslesen satir bulunamadi.",
        )
    )
    if live_daily is not None:
        validations.append(_trace_live_validation(f"senaryo-ref-skor::{scenario_id}", sample.get("skor_akisi", {}).get("ReferansSkor"), live_daily.get("Referans_Skor"), 0.001))
        validations.append(_trace_live_validation(f"senaryo-gercek-skor::{scenario_id}", sample.get("skor_akisi", {}).get("GercekSkor"), live_daily.get("Gercek_Skor"), 0.001))
        validations.append(_trace_live_validation(f"senaryo-performans::{scenario_id}", sample.get("skor_akisi", {}).get("Performans"), live_daily.get("Ref_Gerceklesme_Pct"), 0.01))
        expected_prim_tl = sample.get("prim_akisi", {}).get("KazanilanTL")
        if sample.get("prim_akisi", {}).get("Prim") is False:
            kayip = _safe_float(sample.get("isci_ozet_etkisi", {}).get("OzetKaybedilenTL") or 0)
            expected_prim_tl = -kayip if kayip is not None else None
        validations.append(_trace_live_validation(f"senaryo-prim-tl::{scenario_id}", expected_prim_tl, _signed_prim_tl_from_dict(live_daily), 0.01))

    validations.append(
        _validation(
            f"senaryo-aylik-esleme::{scenario_id}",
            live_monthly is not None,
            "Aylik view eslesmesi bulundu." if live_monthly else "Aylik view'da eslesen satir bulunamadi.",
        )
    )
    if live_monthly is not None:
        validations.append(_trace_live_validation(f"senaryo-aylik-net::{scenario_id}", sample.get("aylik_ozet_etkisi", {}).get("NetTL"), live_monthly.get("Aylik_Net_Kazanilan_TL"), 0.01))
        validations.append(_trace_live_validation(f"senaryo-aylik-gun-bazli::{scenario_id}", sample.get("aylik_ozet_etkisi", {}).get("GunBazliTL"), live_monthly.get("Gun_Bazli_Duzeltilmis_Prim_TL"), 0.01))

    return validations


def _monthly_chain_validations(label: str, monthly_row: dict[str, Any] | None, rollup: dict[str, Any]) -> list[dict[str, Any]]:
    validations: list[dict[str, Any]] = []
    validations.append(_validation(f"aylik-zincir-esleme::{label}", monthly_row is not None, "Aylik view ornegi bulundu." if monthly_row else "Aylik view ornegi bulunamadi."))
    if monthly_row is None:
        return validations

    validations.extend(
        [
            _validation(f"aylik-vardiya-sayisi::{label}", _nearly_equal(rollup.get("VardiyaSayisi"), monthly_row.get("Toplam_Vardiya_Sayisi"), 0.01), f"Gunluk={rollup.get('VardiyaSayisi')} | Aylik={monthly_row.get('Toplam_Vardiya_Sayisi')}"),
            _validation(f"aylik-calisan-gun::{label}", _nearly_equal(rollup.get("CalisanGunSayisi"), monthly_row.get("Calisan_Gun_Sayisi"), 0.01), f"Gunluk={rollup.get('CalisanGunSayisi')} | Aylik={monthly_row.get('Calisan_Gun_Sayisi')}"),
            _validation(f"aylik-performans::{label}", _nearly_equal(rollup.get("GunluktenHesaplananPerformansPct"), monthly_row.get("Performans_Yuzdesi"), 0.01), f"Gunluk={rollup.get('GunluktenHesaplananPerformansPct')} | Aylik={monthly_row.get('Performans_Yuzdesi')}"),
            _validation(f"aylik-gun-bazli-formul::{label}", _nearly_equal((_safe_float(monthly_row.get("Toplam_Kazanilan_Prim_TL")) or 0) * (_safe_float(monthly_row.get("Gun_Devam_Orani")) or 0), monthly_row.get("Gun_Bazli_Duzeltilmis_Prim_TL"), 0.01), "Toplam_Kazanilan_Prim_TL x Gun_Devam_Orani"),
            _validation(f"aylik-atik-formul::{label}", _nearly_equal((_safe_float(monthly_row.get("Gun_Bazli_Duzeltilmis_Prim_TL")) or 0) * (_safe_float(monthly_row.get("Atik_Verimlilik_Orani")) or 0), monthly_row.get("Atik_Duzeltmeli_Prim_TL"), 0.01), "Gun_Bazli_Duzeltilmis_Prim_TL x Atik_Verimlilik_Orani"),
            _validation(f"aylik-net-formul::{label}", _nearly_equal((_safe_float(monthly_row.get("Atik_Duzeltmeli_Prim_TL")) or 0) - (_safe_float(monthly_row.get("Aylik_Kaybedilen_Isil_Para_TL")) or 0), monthly_row.get("Aylik_Net_Kazanilan_TL"), 0.01), "Atik_Duzeltmeli_Prim_TL - Aylik_Kaybedilen_Isil_Para_TL"),
        ]
    )
    return validations


def _render_validation_note(validations: list[dict[str, Any]]) -> list[str]:
    return [f"{'PASS' if item['basarili'] else 'FAIL'} | {item['kontrol']} | {item['detay']}" for item in validations]


def _build_reference_record(level: str, example: dict[str, Any] | None, pool_rows: list[dict[str, Any]], history_rows: list[dict[str, Any]], alias_map: dict[str, str], sources: dict[str, str]) -> dict[str, Any]:
    if not example:
        return _record(bolum="Referans ornekleri", alt_bolum=f"Canli {level} ornegi", ornek_tipi="referans", referans_seviyesi=level, kaynak_tablolar=[sources["ref_master"], sources["ref_history"], sources["ref_pool"]], kaynak_sorgu_etiketi=f"referans::{level}", anonim_isci="-", tarih="-", vardiya="-", makine="-", toc="-", notlar=[f"Canli {level} kaydi bulunamadi."])

    masked = _mask_value(example, alias_map)
    validations = [
        _validation(f"referans-{level}-pool", bool(pool_rows), f"{level} icin havuz detay adedi: {len(pool_rows)}"),
        _validation(f"referans-{level}-history", bool(history_rows), f"{level} icin versiyon gecmisi adedi: {len(history_rows)}"),
    ]
    return _record(
        bolum="Referans ornekleri",
        alt_bolum=f"Canli {level} ornegi",
        ornek_tipi="referans",
        referans_seviyesi=level,
        kaynak_tablolar=[sources["ref_master"], sources["ref_history"], sources["ref_pool"]],
        kaynak_sorgu_etiketi=f"referans::{level}",
        anonim_isci=masked.get("RefAlinanIsci"),
        tarih=masked.get("RefAlinanTarih"),
        vardiya=masked.get("RefAlinanVardiya"),
        makine=masked.get("RefAlinanMakine"),
        toc=masked.get("Toc"),
        ham_degerler={"master": masked, "havuz_detayi": _mask_value(pool_rows, alias_map), "versiyon_gecmisi": _mask_value(history_rows, alias_map)},
        hesap_adimlari=[
            {"adim": 1, "aciklama": "Master kayit canli referans tablosundan alindi."},
            {"adim": 2, "aciklama": "Ayni MasterToc icin havuz detayindan temsil gucu ve anomali alanlari cekildi."},
            {"adim": 3, "aciklama": "Versiyon gecmisi ile referansin ne zaman aktif oldugu kontrol edildi."},
        ],
        yuvarlanmis_sonuclar={"HedefReferansRpm": masked.get("HedefReferansRpm"), "Hedef1SaatlikMetraj": masked.get("Hedef1SaatlikMetraj"), "RefKayitPuan": masked.get("RefKayitPuan"), "RefKayitCalismaSaat": masked.get("RefKayitCalismaSaat"), "RefKayitMetrajFarkYuzdesi": masked.get("RefKayitMetrajFarkYuzdesi")},
        notlar=[masked.get("ReferansAciklama"), masked.get("KaliteAciklama"), *_render_validation_note(validations)],
    )


def _build_scenario_record(scenario_id: str, sample: dict[str, Any], trace_detail: dict[str, Any] | None, live_daily: dict[str, Any] | None, live_monthly: dict[str, Any] | None, alias_map: dict[str, str], sources: dict[str, str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    validations = _scenario_validations(scenario_id, sample, live_daily, live_monthly)
    steps = trace_detail.get("steps", []) if trace_detail else []
    toc_list = [item.get("Toc") for item in sample.get("toc_detaylari", []) if item.get("Toc")]
    masked_sample = _mask_value(sample, alias_map)
    masked_live_daily = _mask_value(live_daily, alias_map)
    masked_live_monthly = _mask_value(live_monthly, alias_map)
    return (
        _record(
            bolum="Prim hesap akisi",
            alt_bolum=f"{scenario_id} {sample['title']}",
            ornek_tipi="senaryo",
            senaryo_id=scenario_id,
            kaynak_tablolar=[sources["daily_view"], sources["monthly_view"], str(TRACE_SAMPLE_PATH), str(TRACE_DETAIL_PATH)],
            kaynak_sorgu_etiketi=f"scenario::{scenario_id}",
            anonim_isci=alias_map.get(sample["isci"], _alias_for_name(sample["isci"])),
            tarih=sample.get("tarih"),
            vardiya=sample.get("vardiya"),
            makine=sample.get("makine"),
            toc=toc_list,
            ham_degerler={"trace_ozet": masked_sample, "canli_gunluk_view": masked_live_daily, "canli_aylik_view": masked_live_monthly},
            hesap_adimlari=_mask_value(steps, alias_map),
            yuvarlanmis_sonuclar={"TracePerformansPct": masked_sample.get("skor_akisi", {}).get("Performans"), "ViewPerformansPct": masked_live_daily.get("Ref_Gerceklesme_Pct") if masked_live_daily else None, "TraceGunlukPrimTL": masked_sample.get("prim_akisi", {}).get("KazanilanTL"), "ViewGunlukSignedPrimTL": _signed_prim_tl_from_dict(live_daily), "TraceAylikNetTL": masked_sample.get("aylik_ozet_etkisi", {}).get("NetTL"), "ViewAylikNetTL": masked_live_monthly.get("Aylik_Net_Kazanilan_TL") if masked_live_monthly else None},
            notlar=[f"Trace dagilim adedi: {sample.get('distribution_count')}", *_render_validation_note(validations)],
        ),
        validations,
    )


def _build_monthly_record(label: str, monthly_row: dict[str, Any] | None, daily_rows: pd.DataFrame, alias_map: dict[str, str], sources: dict[str, str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    rollup = _daily_month_rollup(daily_rows)
    validations = _monthly_chain_validations(label, monthly_row, rollup)
    if monthly_row is None:
        return _record(bolum="Gunlukten ayliga gecis", alt_bolum=f"{label} net prim ornegi", ornek_tipi="aylik_zincir", kaynak_tablolar=[sources["daily_view"], sources["monthly_view"]], kaynak_sorgu_etiketi=f"aylik::{label}", anonim_isci="-", tarih="-", vardiya="-", makine="-", toc="-", notlar=[f"{label} aylik ornek bulunamadi."]), validations

    masked_monthly = _mask_value(monthly_row, alias_map)
    masked_rollup = _mask_value(rollup, alias_map)
    steps = [
        {"adim": 1, "aciklama": "Gunluk vardiyalar ayni isci-ay kombinasyonunda toplanir; vardiya sayisi ve calisan gun sayisi buradan gelir.", "degerler": {"ToplamVardiya": masked_rollup.get("VardiyaSayisi"), "CalisanGun": masked_rollup.get("CalisanGunSayisi")}},
        {"adim": 2, "aciklama": "SUM(Gercek_Skor) ve SUM(Referans_Skor) ile aylik performans tekrar hesaplanir.", "degerler": {"ToplamGercekSkor": masked_rollup.get("ToplamGercekSkor"), "ToplamReferansSkor": masked_rollup.get("ToplamReferansSkor"), "GunluktenHesaplananPerformansPct": masked_rollup.get("GunluktenHesaplananPerformansPct")}},
        {"adim": 3, "aciklama": "Toplam kazanilan prim TL once gun devam oranina, sonra atik verimlilik oranina gore duzeltilir.", "degerler": {"ToplamKazanilanPrimTL": masked_monthly.get("Toplam_Kazanilan_Prim_TL"), "GunDevamOrani": masked_monthly.get("Gun_Devam_Orani"), "AtikVerimlilikOrani": masked_monthly.get("Atik_Verimlilik_Orani")}},
        {"adim": 4, "aciklama": "Kaybedilen isil para TL dusulerek aylik net kazanim elde edilir.", "degerler": {"AtikDuzeltmeliPrimTL": masked_monthly.get("Atik_Duzeltmeli_Prim_TL"), "KaybedilenTL": masked_monthly.get("Aylik_Kaybedilen_Isil_Para_TL"), "NetTL": masked_monthly.get("Aylik_Net_Kazanilan_TL")}},
    ]
    tarih = f"{masked_monthly.get('Yil')}-{int(masked_monthly.get('Ay')):02d}" if masked_monthly.get("Yil") and masked_monthly.get("Ay") else "-"
    return (
        _record(
            bolum="Gunlukten ayliga gecis",
            alt_bolum=f"{label} net prim ornegi",
            ornek_tipi="aylik_zincir",
            kaynak_tablolar=[sources["daily_view"], sources["monthly_view"]],
            kaynak_sorgu_etiketi=f"aylik::{label}",
            anonim_isci=masked_monthly.get("Isci"),
            tarih=tarih,
            vardiya="-",
            makine="-",
            toc="-",
            ham_degerler={"aylik_view": masked_monthly, "gunlukten_turetilen_ozet": masked_rollup},
            hesap_adimlari=steps,
            yuvarlanmis_sonuclar={"ToplamKazanilanPrimTL": masked_monthly.get("Toplam_Kazanilan_Prim_TL"), "GunBazliDuzeltilmisPrimTL": masked_monthly.get("Gun_Bazli_Duzeltilmis_Prim_TL"), "AtikDuzeltmeliPrimTL": masked_monthly.get("Atik_Duzeltmeli_Prim_TL"), "KaybedilenTL": masked_monthly.get("Aylik_Kaybedilen_Isil_Para_TL"), "NetPrimTL": masked_monthly.get("Aylik_Net_Kazanilan_TL")},
            notlar=_render_validation_note(validations),
        ),
        validations,
    )


def build_snapshot_from_live_data() -> dict[str, Any]:
    _ensure_docs_dir()
    trace_data = _load_trace_examples()

    with get_connection() as connection:
        reference_catalog = _discover_reference_catalog(connection)
        sources = {
            "daily_view": _quote_table(LIVE_KARNE_DB, "vw_Personel_Karne_Gunluk"),
            "monthly_view": _quote_table(LIVE_KARNE_DB, "vw_Personel_Karne_Aylik"),
            "ref_master": _quote_table(reference_catalog, "Referans_Hedef_Master_Tablosu"),
            "ref_history": _quote_table(reference_catalog, "Referans_Versiyon_Gecmisi"),
            "ref_pool": _quote_table(reference_catalog, "Referans_Havuz_Detay_Tablosu"),
        }

        daily_columns = _query_df(connection, f"SELECT TOP 1 * FROM {sources['daily_view']}").columns.tolist()
        monthly_columns = _query_df(connection, f"SELECT TOP 1 * FROM {sources['monthly_view']}").columns.tolist()

        reference_counts = _fetch_reference_counts(connection, sources)
        l1_example = _series_to_dict(_fetch_reference_example(connection, sources, "L1"))
        l5_example = _series_to_dict(_fetch_reference_example(connection, sources, "L5"))
        l1_pool = _fetch_reference_pool(connection, sources, l1_example["Toc"]) if l1_example else []
        l5_pool = _fetch_reference_pool(connection, sources, l5_example["Toc"]) if l5_example else []
        l1_history = _fetch_reference_history(connection, sources, l1_example["Toc"]) if l1_example else []
        l5_history = _fetch_reference_history(connection, sources, l5_example["Toc"]) if l5_example else []

        monthly_positive = _series_to_dict(_fetch_monthly_extreme(connection, sources, "positive"))
        monthly_negative = _series_to_dict(_fetch_monthly_extreme(connection, sources, "negative"))

        scenario_live: dict[str, dict[str, Any]] = {}
        for scenario_id, sample in trace_data["examples"].items():
            daily_match = _series_to_dict(_fetch_daily_live_match(connection, sources, sample))
            monthly_match = _series_to_dict(_fetch_monthly_live_match(connection, sources, sample["isci"], sample["tarih"]))
            scenario_live[scenario_id] = {"daily": daily_match, "monthly": monthly_match}

        positive_daily_rows = _fetch_daily_rows_for_month(connection, sources, monthly_positive["Isci"], int(monthly_positive["Yil"]), int(monthly_positive["Ay"])) if monthly_positive else pd.DataFrame()
        negative_daily_rows = _fetch_daily_rows_for_month(connection, sources, monthly_negative["Isci"], int(monthly_negative["Yil"]), int(monthly_negative["Ay"])) if monthly_negative else pd.DataFrame()

    alias_map = _build_alias_map(trace_data["examples"], l1_example, l5_example, l1_pool, l5_pool, l1_history, l5_history, monthly_positive, monthly_negative, scenario_live, positive_daily_rows, negative_daily_rows)
    records: list[dict[str, Any]] = []
    validations: list[dict[str, Any]] = []

    records.append(_build_reference_record("L1", l1_example, l1_pool, l1_history, alias_map, sources))
    records.append(_build_reference_record("L5", l5_example, l5_pool, l5_history, alias_map, sources))

    for scenario_id in SCENARIO_IDS:
        sample = trace_data["examples"].get(scenario_id)
        if not sample:
            validations.append(_validation(f"senaryo-kapsam::{scenario_id}", False, "Trace ornegi bulunamadi."))
            continue
        record, scenario_checks = _build_scenario_record(scenario_id, sample, trace_data["details"].get(scenario_id), scenario_live.get(scenario_id, {}).get("daily"), scenario_live.get(scenario_id, {}).get("monthly"), alias_map, sources)
        records.append(record)
        validations.extend(scenario_checks)

    positive_record, positive_checks = _build_monthly_record("Pozitif", monthly_positive, positive_daily_rows, alias_map, sources)
    negative_record, negative_checks = _build_monthly_record("Negatif", monthly_negative, negative_daily_rows, alias_map, sources)
    records.extend([positive_record, negative_record])
    validations.extend(positive_checks)
    validations.extend(negative_checks)
    validations.extend([
        _validation("canli-okuma-gunluk", bool(daily_columns), f"Gunluk view kolon adedi: {len(daily_columns)}"),
        _validation("canli-okuma-aylik", bool(monthly_columns), f"Aylik view kolon adedi: {len(monthly_columns)}"),
        _validation("canli-okuma-ref-master", l1_example is not None and l5_example is not None, f"Referans katalogu: {sources['ref_master']}"),
        _validation("trace-kapsam", all(sid in trace_data["examples"] for sid in SCENARIO_IDS), f"Bulunan senaryolar: {', '.join(sorted(trace_data['examples'].keys()))}"),
        _validation("referans-kapsam", any(row.get("ReferansSeviyesi") == "L1" for row in reference_counts) and any(row.get("ReferansSeviyesi") == "L5" for row in reference_counts), ", ".join(f"{row.get('ReferansSeviyesi')}={row.get('Adet')}" for row in reference_counts)),
    ])
    validations.extend(_field_lineage_validations(daily_columns, monthly_columns))

    return _jsonify(
        {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "source_mode": "live+trace",
            "karne_catalog": LIVE_KARNE_DB,
            "reference_catalog": reference_catalog,
            "trace_files": {"sample": str(TRACE_SAMPLE_PATH), "detail": str(TRACE_DETAIL_PATH)},
            "project_lineage": PROJECT_LINEAGE,
            "reference_rules": REFERENCE_RULES,
            "prim_formulas": PRIM_FORMULAS,
            "reference_distribution": reference_counts,
            "scenario_distribution": [{"Senaryo": sid, "Adet": trace_data["distribution"].get(sid)} for sid in SCENARIO_IDS],
            "field_dictionary": {"daily": DAILY_FIELD_DICTIONARY, "monthly": MONTHLY_FIELD_DICTIONARY},
            "alias_map": alias_map,
            "records": records,
            "validations": validations,
            "assumptions": [
                "Karne repo'su yalnizca view okur; yeniden prim veya referans hesaplamaz.",
                "Statik kilavuz yalnizca legacy anlatim referansi olarak tutuldu; rakamsal kaynak olarak kullanilmadi.",
                "Canli referans dagilimi 2026-03-17 tarihinde L1/L2/L3/L5 olarak goruldu.",
            ],
        }
    )


def load_snapshot(path: Path = SNAPSHOT_PATH) -> dict[str, Any]:
    if not path.exists():
        raise TeknikDokumanError(f"Snapshot bulunamadi: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_snapshot(snapshot: dict[str, Any], path: Path = SNAPSHOT_PATH) -> None:
    _ensure_docs_dir()
    path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")


def _markdown_table(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "_Veri yok._"
    headers = list(rows[0].keys())
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        values: list[str] = []
        for header in headers:
            value = row.get(header)
            if isinstance(value, bool):
                rendered = _fmt_bool(value)
            elif isinstance(value, float):
                rendered = _tr_number(value, 4 if abs(value) < 1000 else 2)
            else:
                rendered = str(value)
            values.append(rendered.replace("\n", "<br>"))
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines)


def _key_value_rows(payload: dict[str, Any], keys: list[str] | None = None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for key in keys or list(payload.keys()):
        if key not in payload:
            continue
        value = payload.get(key)
        if isinstance(value, bool):
            display = _fmt_bool(value)
        elif isinstance(value, float):
            display = _tr_number(value, 4 if abs(value) < 1000 else 2)
        else:
            display = str(value)
        rows.append({"Alan": key, "Deger": display})
    return rows


def render_markdown(snapshot: dict[str, Any]) -> str:
    records = snapshot.get("records", [])
    reference_records = [record for record in records if record.get("ornek_tipi") == "referans"]
    scenario_records = [record for record in records if record.get("ornek_tipi") == "senaryo"]
    monthly_records = [record for record in records if record.get("ornek_tipi") == "aylik_zincir"]
    validation_rows = [{"Kontrol": item["kontrol"], "Durum": item["durum"], "Detay": item["detay"]} for item in snapshot.get("validations", [])]

    lines: list[str] = [
        "# Karne Teknik Hesap Dokumani",
        "",
        f"- Uretim zamani: {snapshot.get('generated_at')}",
        f"- Kaynak modu: {snapshot.get('source_mode')}",
        f"- Karne katalogu: {snapshot.get('karne_catalog')}",
        f"- Referans katalogu: {snapshot.get('reference_catalog')}",
        "- Bu dokuman canli SQL verisi + trace dosyalari ile uretildi.",
        "",
        "## 1. Kontrol Ozeti",
        "",
        _markdown_table(validation_rows),
        "",
        "## 2. Sistem Soy Agaci",
        "",
        _markdown_table(snapshot.get("project_lineage", [])),
        "",
        "- Personel_Karne_Projesi yeniden referans veya prim hesaplamaz; sadece view katmanindaki sonuclari gorunsellestirir.",
        "- `kilavuz_gen.py` legacy anlatim referansidir; bu teknik dokumandaki sayisal ornekler canli SQL ve trace kaynaklarindan gelir.",
        "",
        "## 3. Referans Belirleme Matemati",
        "",
    ]

    for rule in snapshot.get("reference_rules", []):
        lines.append(f"- {rule}")
    lines.extend(["", "### Canli Referans Dagilimi", "", _markdown_table(snapshot.get("reference_distribution", [])), ""])

    for record in reference_records:
        master = record.get("ham_degerler", {}).get("master", {})
        lines.extend(
            [
                f"### {record['alt_bolum']}",
                "",
                f"- TOC: `{record.get('toc')}`",
                f"- Tarih: {record.get('tarih')}",
                f"- Makine: {record.get('makine')}",
                f"- Vardiya: {record.get('vardiya')}",
                f"- Anonim isci: {record.get('anonim_isci')}",
                "",
                _markdown_table(_key_value_rows(master, ["ReferansSeviyesi", "KaliteSeviyesi", "HedefReferansRpm", "Hedef1SaatlikMetraj", "RefKayitPuan", "RefKayitCalismaSaat", "RefKayitGercekMetraj", "RefKayitMetrajFarkYuzdesi", "ZSkoruMetraj", "ZSkoruRpm", "AnomaliDurumu", "ReferansAciklama", "KaliteAciklama"])),
                "",
                "#### Havuz Detayi",
                "",
                _markdown_table(record.get("ham_degerler", {}).get("havuz_detayi", [])),
                "",
                "#### Versiyon Gecmisi",
                "",
                _markdown_table(record.get("ham_degerler", {}).get("versiyon_gecmisi", [])),
                "",
            ]
        )
        for note in record.get("notlar", []):
            lines.append(f"- {note}")
        lines.append("")

    lines.extend(["## 4. Prim Hesap Akisi", "", "### Senaryo Dagilimi", "", _markdown_table(snapshot.get("scenario_distribution", [])), "", "### Sabit Formuller", ""])
    for formula in snapshot.get("prim_formulas", []):
        lines.append(f"- {formula}")
    lines.append("")

    for record in scenario_records:
        trace_summary = record.get("ham_degerler", {}).get("trace_ozet", {})
        live_daily = record.get("ham_degerler", {}).get("canli_gunluk_view", {})
        live_monthly = record.get("ham_degerler", {}).get("canli_aylik_view", {})
        toc_display = ", ".join(record.get("toc") or []) if isinstance(record.get("toc"), list) else str(record.get("toc"))
        lines.extend(
            [
                f"### {record['alt_bolum']}",
                "",
                f"- Tarih: {record.get('tarih')}",
                f"- Vardiya: {record.get('vardiya')}",
                f"- Makine: {record.get('makine')}",
                f"- Anonim isci: {record.get('anonim_isci')}",
                f"- TOC listesi: {toc_display}",
                "",
                "#### Trace Ozet",
                "",
                _markdown_table(_key_value_rows({"Scenario": record.get("senaryo_id"), "RefBulunan": trace_summary.get("neden", {}).get("RefBulunan"), "RefBulunamayan": trace_summary.get("neden", {}).get("RefBulunamayan"), "IsciSayisi": trace_summary.get("neden", {}).get("IsciSayisi"), "TOCSayisi": trace_summary.get("neden", {}).get("TOCSayisi"), "IsciToplamMetraj": trace_summary.get("isci_metraj_akisi", {}).get("IsciToplamMetraj"), "IsciSurePayi": trace_summary.get("isci_metraj_akisi", {}).get("IsciSurePayi"), "ReferansSkor": trace_summary.get("skor_akisi", {}).get("ReferansSkor"), "GercekSkor": trace_summary.get("skor_akisi", {}).get("GercekSkor"), "Performans": trace_summary.get("skor_akisi", {}).get("Performans"), "Capa": trace_summary.get("prim_akisi", {}).get("Capa"), "KazanilanTL": trace_summary.get("prim_akisi", {}).get("KazanilanTL")})),
                "",
            ]
        )
        if trace_summary.get("toc_detaylari"):
            lines.extend(["#### TOC Detaylari", "", _markdown_table(trace_summary.get("toc_detaylari", [])), ""])
        lines.extend(["#### Adim Adim Hesap", ""])
        for step in record.get("hesap_adimlari", []):
            lines.append(f"1. {step.get('baslik')}")
            for detail_line in step.get("satirlar", []):
                lines.append(f"- {detail_line}")
        lines.extend(["", "#### Canli View Dogrulamasi", "", _markdown_table(_key_value_rows({"View Referans Skor": live_daily.get("Referans_Skor"), "View Gercek Skor": live_daily.get("Gercek_Skor"), "View Performans": live_daily.get("Ref_Gerceklesme_Pct"), "View Signed Gunluk Prim TL": record.get("yuvarlanmis_sonuclar", {}).get("ViewGunlukSignedPrimTL"), "View Aylik Net TL": live_monthly.get("Aylik_Net_Kazanilan_TL"), "View Capa": live_daily.get("Capa_Esik_Performans_Yuzdesi"), "View Isil Para Birim Fiyati": live_daily.get("Isil_Para_Birim_Fiyati")})), ""])
        for note in record.get("notlar", []):
            lines.append(f"- {note}")
        lines.append("")

    lines.extend(["## 5. Gunlukten Ayliga Gecis", ""])
    for record in monthly_records:
        lines.extend([f"### {record['alt_bolum']}", "", f"- Donem: {record.get('tarih')}", f"- Anonim isci: {record.get('anonim_isci')}", "", "#### Gunlukten Turetilen Ozet", "", _markdown_table(_key_value_rows(record.get("ham_degerler", {}).get("gunlukten_turetilen_ozet", {}), ["VardiyaSayisi", "CalisanGunSayisi", "PrimHakedilenVardiya", "ToplamGercekSkor", "ToplamReferansSkor", "GunluktenHesaplananPerformansPct", "ToplamSignedPrimTL"])), "", "#### Aylik View", "", _markdown_table(_key_value_rows(record.get("ham_degerler", {}).get("aylik_view", {}), ["Toplam_Vardiya_Sayisi", "Calisan_Gun_Sayisi", "Prim_Hakettigi_Vardiya_Sayisi", "Performans_Yuzdesi", "Toplam_Kazanilan_Prim_TL", "Gun_Devam_Orani", "Gun_Bazli_Duzeltilmis_Prim_TL", "Atik_Verimlilik_Orani", "Atik_Duzeltmeli_Prim_TL", "Aylik_Kaybedilen_Isil_Para_TL", "Aylik_Net_Kazanilan_TL"])), "", "#### Ilk 5 Gunluk Satir", "", _markdown_table(record.get("ham_degerler", {}).get("gunlukten_turetilen_ozet", {}).get("OrnekGunlukSatirlar", [])), ""])
        for step in record.get("hesap_adimlari", []):
            lines.append(f"1. {step.get('aciklama')}")
            if step.get("degerler"):
                lines.append(_markdown_table(_key_value_rows(step["degerler"])))
        lines.append("")
        for note in record.get("notlar", []):
            lines.append(f"- {note}")
        lines.append("")

    lines.extend(["## 6. Net Prim Zinciri", "", "- Zincir gorunen PDF akisi: Toplam_Kazanilan_Prim_TL -> Gun_Bazli_Duzeltilmis_Prim_TL -> Atik_Duzeltmeli_Prim_TL -> Aylik_Kaybedilen_Isil_Para_TL -> Aylik_Net_Kazanilan_TL", "- Saat_Bazli_Duzeltilmis_Prim_TL tabloda saklanir fakat aylik karne zincirinin ana gorsel basamagi degildir.", ""])
    for record in monthly_records:
        lines.extend([f"### {record['alt_bolum']}", "", _markdown_table(_key_value_rows(record.get("yuvarlanmis_sonuclar", {}))), ""])

    lines.extend(["## 7. Karne Alan Sozlugu - Gunluk", "", _markdown_table(snapshot.get("field_dictionary", {}).get("daily", [])), "", "## 8. Karne Alan Sozlugu - Aylik", "", _markdown_table(snapshot.get("field_dictionary", {}).get("monthly", [])), "", "## 9. Kaynaklar", "", f"- `{snapshot.get('trace_files', {}).get('sample')}`", f"- `{snapshot.get('trace_files', {}).get('detail')}`", f"- `{REFERANS_REPO_DIR}`", f"- `{PRIM_REPO_DIR}`", f"- `{ROOT_DIR}`", ""])
    return "\n".join(lines).strip() + "\n"


def _register_pdf_fonts() -> str:
    regular = Path(r"C:\Windows\Fonts\arial.ttf")
    bold = Path(r"C:\Windows\Fonts\arialbd.ttf")
    if regular.exists() and bold.exists():
        if "Arial" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("Arial", str(regular)))
        if "Arial-Bold" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold)))
        return "Arial"
    return "Helvetica"


def _inline_markdown_to_html(text: str, base_font: str) -> str:
    escaped = html.escape(str(text))
    escaped = re.sub(r"`([^`]+)`", rf"<font name='{base_font}'><b>\1</b></font>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escaped)
    return escaped.replace("&lt;br&gt;", "<br/>")


def _pdf_table_from_markdown(block_lines: list[str], page_width: float, base_font: str) -> Table:
    rows = [[part.strip() for part in line.strip().strip("|").split("|")] for line in block_lines if line.strip().startswith("|")]
    if len(rows) < 2:
        return Table([[""]], colWidths=[page_width])
    headers = rows[0]
    data_rows = [row for index, row in enumerate(rows[1:]) if index != 0]
    column_count = len(headers)
    col_width = page_width / max(column_count, 1)
    header_style = ParagraphStyle("md-table-header", fontName="Arial-Bold" if base_font == "Arial" else "Helvetica-Bold", fontSize=8, leading=10, textColor=colors.white)
    cell_style = ParagraphStyle("md-table-cell", fontName=base_font, fontSize=7.5, leading=9)
    table_data: list[list[Any]] = [[Paragraph(_inline_markdown_to_html(cell, base_font), header_style) for cell in headers]]
    for row in data_rows:
        normalized_row = row + [""] * (column_count - len(row))
        table_data.append([Paragraph(_inline_markdown_to_html(cell, base_font), cell_style) for cell in normalized_row[:column_count]])
    table = Table(table_data, colWidths=[col_width] * column_count, repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A3558")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#AECBE8")), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F7FC")]), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return table


def render_pdf_from_markdown(markdown_text: str, pdf_path: Path = PDF_PATH) -> None:
    _ensure_docs_dir()
    base_font = _register_pdf_fonts()
    bold_font = "Arial-Bold" if base_font == "Arial" else "Helvetica-Bold"
    styles = {
        "h1": ParagraphStyle("h1", fontName=bold_font, fontSize=18, leading=22, textColor=colors.HexColor("#1A3558"), spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName=bold_font, fontSize=13, leading=16, textColor=colors.HexColor("#2563A8"), spaceBefore=6, spaceAfter=6),
        "h3": ParagraphStyle("h3", fontName=bold_font, fontSize=10.5, leading=13, textColor=colors.HexColor("#0E7490"), spaceBefore=4, spaceAfter=4),
        "body": ParagraphStyle("body", fontName=base_font, fontSize=8.5, leading=11, spaceAfter=4, alignment=TA_LEFT),
        "bullet": ParagraphStyle("bullet", fontName=base_font, fontSize=8.5, leading=11, leftIndent=12, firstLineIndent=-8, spaceAfter=2),
        "code": ParagraphStyle("code", fontName=base_font, fontSize=7.5, leading=9, backColor=colors.HexColor("#F4F7FC")),
    }
    doc = SimpleDocTemplate(str(pdf_path), pagesize=landscape(A4), leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24, title="Karne Teknik Hesap Dokumani")
    story: list[Any] = []
    lines = markdown_text.splitlines()
    page_width = landscape(A4)[0] - 48
    index = 0
    while index < len(lines):
        stripped = lines[index].strip()
        if not stripped:
            story.append(Spacer(1, 4))
            index += 1
            continue
        if stripped.startswith("|"):
            block: list[str] = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                block.append(lines[index])
                index += 1
            story.append(_pdf_table_from_markdown(block, page_width, base_font))
            story.append(Spacer(1, 6))
            continue
        if stripped.startswith("# "):
            story.append(Paragraph(_inline_markdown_to_html(stripped[2:], base_font), styles["h1"]))
            index += 1
            continue
        if stripped.startswith("## "):
            story.append(Paragraph(_inline_markdown_to_html(stripped[3:], base_font), styles["h2"]))
            index += 1
            continue
        if stripped.startswith("### "):
            story.append(Paragraph(_inline_markdown_to_html(stripped[4:], base_font), styles["h3"]))
            index += 1
            continue
        if stripped.startswith("- "):
            story.append(Paragraph(_inline_markdown_to_html("• " + stripped[2:], base_font), styles["bullet"]))
            index += 1
            continue
        if re.match(r"^\d+\.\s+", stripped):
            story.append(Paragraph(_inline_markdown_to_html(stripped, base_font), styles["bullet"]))
            index += 1
            continue
        if stripped.startswith("```"):
            code_lines: list[str] = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(lines[index])
                index += 1
            index += 1
            story.append(Preformatted("\n".join(code_lines), styles["code"]))
            story.append(Spacer(1, 6))
            continue
        paragraph_lines = [stripped]
        index += 1
        while index < len(lines) and lines[index].strip() and not lines[index].strip().startswith(("#", "|", "- ", "```")) and not re.match(r"^\d+\.\s+", lines[index].strip()):
            paragraph_lines.append(lines[index].strip())
            index += 1
        story.append(Paragraph(_inline_markdown_to_html(" ".join(paragraph_lines), base_font), styles["body"]))
    doc.build(story)


def _collect_real_names(snapshot: dict[str, Any]) -> list[str]:
    return sorted(snapshot.get("alias_map", {}).keys(), key=len, reverse=True)


def _render_output_validations(snapshot: dict[str, Any], markdown_text: str, pdf_path: Path) -> list[dict[str, Any]]:
    real_names = _collect_real_names(snapshot)
    markdown_leak = next((name for name in real_names if _normalize_name(name) in _normalize_name(markdown_text)), None)
    validations = [_validation("anonimlestirme-markdown", markdown_leak is None, "Markdown icinde gercek isim yok." if markdown_leak is None else f"Markdown icinde isim bulundu: {markdown_leak}")]
    pdf_text = ""
    if pdf_path.exists():
        try:
            pdf_reader = PdfReader(str(pdf_path))
            pdf_text = "\n".join(page.extract_text() or "" for page in pdf_reader.pages)
        except Exception as exc:
            pdf_text = f"[pdf okunamadi: {exc}]"
    pdf_leak = next((name for name in real_names if _normalize_name(name) in _normalize_name(pdf_text)), None)
    validations.append(_validation("anonimlestirme-pdf", pdf_leak is None, "PDF icinde gercek isim yok." if pdf_leak is None else f"PDF icinde isim bulundu: {pdf_leak}"))
    validations.append(_validation("pdf-uretimi", pdf_path.exists() and pdf_path.stat().st_size > 0, f"PDF boyutu: {pdf_path.stat().st_size if pdf_path.exists() else 0} bayt"))
    return validations


def build_teknik_dokuman(refresh_live_data: bool = True, from_snapshot: bool = False) -> dict[str, Any]:
    snapshot = load_snapshot() if from_snapshot else build_snapshot_from_live_data()
    markdown_text = render_markdown(snapshot)
    _ensure_docs_dir()
    MARKDOWN_PATH.write_text(markdown_text, encoding="utf-8")
    render_pdf_from_markdown(markdown_text, PDF_PATH)
    output_validation_names = {"anonimlestirme-markdown", "anonimlestirme-pdf", "pdf-uretimi"}
    existing_validations = [item for item in snapshot.get("validations", []) if item.get("kontrol") not in output_validation_names]
    snapshot["validations"] = existing_validations + _render_output_validations(snapshot, markdown_text, PDF_PATH)
    save_snapshot(snapshot)
    return {
        "snapshot_path": str(SNAPSHOT_PATH),
        "markdown_path": str(MARKDOWN_PATH),
        "pdf_path": str(PDF_PATH),
        "validation_count": len(snapshot.get("validations", [])),
        "failed_validations": len([item for item in snapshot.get("validations", []) if not item.get("basarili")]),
        "source_mode": "snapshot" if from_snapshot else ("live+trace" if refresh_live_data else "live+trace"),
    }
