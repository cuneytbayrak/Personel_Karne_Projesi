"""
Personel Performans Karnesi - PDF Uretici
A4 Yatay (Landscape) format, ReportLab kutuphanesi
"""
import json
import os
import re
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer, Paragraph, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

# ---------------------------------------------------------------------------
# Config yükleme
# ---------------------------------------------------------------------------
def _load_pdf_config() -> dict:
    cfg_path = Path(__file__).parent.parent / "config.json"
    try:
        with open(cfg_path, encoding="utf-8") as f:
            return json.load(f).get("pdf", {})
    except Exception:
        return {}

_PDF_CFG = _load_pdf_config()


# ---------------------------------------------------------------------------
# Font kaydi — Arial ile tam Türkçe karakter desteği
# ---------------------------------------------------------------------------
_FONT_REGISTERED = False

def _register_fonts():
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return
    paths = {
        "Arial":        _PDF_CFG.get("font_arial",        r"C:\Windows\Fonts\arial.ttf"),
        "Arial-Bold":   _PDF_CFG.get("font_arial_bold",   r"C:\Windows\Fonts\arialbd.ttf"),
        "Arial-Italic": _PDF_CFG.get("font_arial_italic", r"C:\Windows\Fonts\ariali.ttf"),
    }
    if os.path.exists(paths["Arial"]):
        pdfmetrics.registerFont(TTFont("Arial",        paths["Arial"]))
        pdfmetrics.registerFont(TTFont("Arial-Bold",   paths["Arial-Bold"]))
        pdfmetrics.registerFont(TTFont("Arial-Italic", paths["Arial-Italic"]))
        pdfmetrics.registerFontFamily(
            "Arial",
            normal="Arial",
            bold="Arial-Bold",
            italic="Arial-Italic",
            boldItalic="Arial-Bold",
        )
        _FONT_REGISTERED = True


def _f(bold=False):
    """Aktif font adını döndürür."""
    if _FONT_REGISTERED:
        return "Arial-Bold" if bold else "Arial"
    return "Helvetica-Bold" if bold else "Helvetica"


def _ps(size, bold=False, color=colors.black, align=TA_LEFT, leading=None):
    """ParagraphStyle kısayolu."""
    return ParagraphStyle(
        "s",
        fontName=_f(bold),
        fontSize=size,
        textColor=color,
        alignment=align,
        leading=leading or (size + 2.5),
        spaceAfter=0,
        spaceBefore=0,
    )


# ---------------------------------------------------------------------------
# Renk paleti — config'den okunur, varsayılan değer fallback
# ---------------------------------------------------------------------------
def _c(key: str, default: str) -> colors.HexColor:
    return colors.HexColor(_PDF_CFG.get("renkler", {}).get(key, default))

C_NAVY      = _c("navy",      "#1A3558")   # Başlık arka planı
C_BLUE      = _c("blue",      "#2563A8")   # Tablo başlık mavi
C_BLUE_LITE = _c("blue_lite", "#3D7EC6")   # İkinci başlık satırı
C_ROW_ALT   = _c("row_alt",   "#EEF4FB")   # Zebra satır
C_ROW_ODD   = colors.white
C_GREEN     = _c("green",     "#1A6B37")   # Net TL kutu
C_OZET_BG   = _c("ozet_bg",   "#F4F7FC")   # Özet arka plan
C_OZET_HEAD = _c("ozet_head", "#2563A8")   # Özet başlık
C_BORDER    = _c("border",    "#AECBE8")   # Çerçeve
C_LABEL     = _c("label",     "#6B7D8F")   # Etiket rengi
C_VALUE     = _c("value",     "#1A3558")   # Değer rengi
C_WHITE     = colors.white

# ---------------------------------------------------------------------------
# Sayfa boyutu
# ---------------------------------------------------------------------------
PAGE_SIZE = landscape(A4)                           # 841.89 × 595.27 pt
MARGIN    = _PDF_CFG.get("margin", 20)              # kenar boşluğu (pt)
DOC_W     = PAGE_SIZE[0] - 2 * MARGIN
DOC_H     = PAGE_SIZE[1] - 2 * MARGIN

# ---------------------------------------------------------------------------
# Türkçe sayı formatı yardımcısı  (binlik → "." , ondalık → ",")
# ---------------------------------------------------------------------------
def _tr(value, decimals: int = 2, prefix: str = "") -> str:
    try:
        f = float(value)
        if pd.isna(f):
            return "-"
        s = f"{f:,.{decimals}f}"
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return prefix + s
    except Exception:
        return "-"


# ---------------------------------------------------------------------------
# Ay isimleri
# ---------------------------------------------------------------------------
AYLAR = {
    1: "Ocak",    2: "Şubat",   3: "Mart",    4: "Nisan",
    5: "Mayıs",   6: "Haziran", 7: "Temmuz",  8: "Ağustos",
    9: "Eylül",  10: "Ekim",   11: "Kasım",  12: "Aralık",
}

# ---------------------------------------------------------------------------
# Günlük tablo kolon tanımları
# (kolon_adi, başlık, genişlik_pt, hizalama, format_fn)
# ---------------------------------------------------------------------------
DAILY_COLS = [
    # 0
    ("UretimTarihi",        "Üretim\nTarihi",               50,  "CENTER",
        lambda v: v.strftime("%d.%m.%Y") if hasattr(v, "strftime") else str(v)),
    # 1
    ("Vardiya",             "Vardiya",                      46,  "CENTER",
        lambda v: str(v) if pd.notna(v) else "-"),
    # 2
    ("Makine",              "Makine",                       54,  "CENTER",
        lambda v: _kisa_makine(v) if pd.notna(v) else "-"),
    # 3
    ("Ort_Devir",           "Ort.\nDevir",                  36,  "CENTER",
        lambda v: _tr(v, 1) if pd.notna(v) else "-"),
    # 4
    ("Calisma_Saat",        "Çalışma\nSüresi",              36,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
    # 5
    ("Calisma_Saat",        "Çalışma\nSüresi\n(Sa,Dk)",     36,  "CENTER",
        lambda v: _decimal_to_hhmm(v) if pd.notna(v) else "-"),
    # 6
    ("Durus_Saat",          "Duruş\nSüresi",                34,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
    # 7  — Töç vurgu başlar
    ("Gercek_Skor",         "İşçi\nTöç Skoru",              44,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
    # 8  — Töç
    ("Referans_Skor",       "Referans\nTöç Skoru",          44,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
    # 9  — Töç (özel hücre: Ref.Ger.% / Capa_Esik — _build_daily_table içinde)
    ("Ref_Gerceklesme_Pct", "Töç Ref.\nGer.% / Prim\nHak.%", 52, "CENTER",
        lambda v: f"%{_tr(v, 2)}" if pd.notna(v) else "-"),
    # 10
    ("Sure_Verimliligi_Pct","Süre\nVerimliliği",            38,  "CENTER",
        lambda v: f"%{_tr(v, 1)}" if pd.notna(v) else "-"),
    # 11
    ("Metraj",              "Metraj",                       56,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
    # 12
    ("Uretilen_Adet",       "Üretilen\nAdet",               38,  "CENTER",
        lambda v: f"{int(v):,}".replace(",", ".") if pd.notna(v) else "-"),
    # 13
    ("Atik_Kg",             "Atık\nMiktarı(Kg)",            46,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
    # 14 — Kazanılan/Kaybedilen Işıl Para (ADET) — özel işlem
    ("Kazanilan_Isil_Para", "Kazan. /\nKayb.\nIşıl Para",   56,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
    # 15 — Yeni: Prim TL — özel işlem
    ("Kazanilan_Isil_Para", "Kazan. /\nKayb.\nPrim TL",     62,  "CENTER",
        lambda v: _tr(v, 2) if pd.notna(v) else "-"),
]

# Sabit indeksler
_ISIL_PARA_COL_IDX = 14   # Işıl Para adet kolonu
_PRIM_TL_COL_IDX   = 15   # Prim TL kolonu
_TOC_COLS          = [7, 8, 9]  # Töç renk vurgusu uygulanacak kolonlar


# ---------------------------------------------------------------------------
# Yardımcı fonksiyonlar
# ---------------------------------------------------------------------------
def _kisa_makine(mak_str) -> str:
    """MersinMakine5 → MM5"""
    return re.sub(r'[A-Za-zÇçÖöŞşÜüĞğİı]+Makine', 'MM', str(mak_str))


def _decimal_to_hhmm(saat) -> str:
    """6.5 → 06:30"""
    try:
        f = float(saat)
        h = int(f)
        m = int(round((f - h) * 60))
        return f"{h:02d}:{m:02d}"
    except Exception:
        return "-"


def _signed_isil_para(row: pd.Series) -> float | None:
    try:
        phm = int(row.get("Prim_Hakettigi_Mi")) if pd.notna(row.get("Prim_Hakettigi_Mi")) else 1
    except Exception:
        phm = 1

    if phm == 0:
        try:
            birim_f = float(row.get("Isil_Para_Birim_Fiyati"))
            kayb_f = float(row.get("Kaybedilen_Isil_Para"))
            return -(kayb_f / birim_f) if birim_f != 0 else 0.0
        except Exception:
            return None

    try:
        return float(row.get("Kazanilan_Isil_Para"))
    except Exception:
        return None


def _signed_prim_tl(row: pd.Series) -> float | None:
    try:
        phm = int(row.get("Prim_Hakettigi_Mi")) if pd.notna(row.get("Prim_Hakettigi_Mi")) else 1
    except Exception:
        phm = 1

    if phm == 0:
        try:
            return -float(row.get("Kaybedilen_Isil_Para"))
        except Exception:
            return None

    try:
        return float(row.get("Kazanilan_Isil_Para")) * float(row.get("Isil_Para_Birim_Fiyati"))
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Logo ve başlık ayarları
# ---------------------------------------------------------------------------
LOGO_PATH = _PDF_CFG.get("logo_yolu", r"C:\Users\ali.cinar\Desktop\logo-flexiva.png")
HEADER_H  = _PDF_CFG.get("baslik_yuksekligi", 30)  # başlık satır yüksekliği (pt)


# ---------------------------------------------------------------------------
# Başlık bloğu
# ---------------------------------------------------------------------------
def _build_header(isci: str, yil: int, ay: int) -> Table:
    ay_str = AYLAR.get(ay, str(ay))

    # Logo hücresi — dosya varsa göster, yoksa boş bırak
    if os.path.exists(LOGO_PATH):
        img_h     = HEADER_H - 8          # üst/alt dolgu düşülmüş
        logo_cell = Image(LOGO_PATH, height=img_h, width=img_h * 3.5, kind="proportional")
        logo_w    = DOC_W * 0.14
    else:
        logo_cell = Paragraph("", _ps(8))
        logo_w    = 0

    baslik = Paragraph("MAKİNE PERSONELİ PERFORMANS KARNESİ",
                        _ps(9, bold=True, color=C_WHITE, align=TA_LEFT))
    isim   = Paragraph(isci, _ps(14, bold=True, color=C_WHITE, align=TA_CENTER))
    tarih  = Paragraph(f"{ay_str}  {yil}", _ps(11, bold=True, color=C_WHITE, align=TA_RIGHT))

    kalan  = DOC_W - logo_w
    tbl = Table(
        [[logo_cell, baslik, isim, tarih]],
        colWidths=[logo_w, kalan * 0.22, kalan * 0.48, kalan * 0.30],
        rowHeights=[HEADER_H],
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), C_NAVY),
        ("BACKGROUND",    (0, 0), (0,  0),  colors.white),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN",         (0, 0), (0,  0),  "CENTER"),
        ("LEFTPADDING",   (0, 0), (0,  0),  5),
        ("RIGHTPADDING",  (0, 0), (0,  0),  6),
        ("LEFTPADDING",   (1, 0), (1,  0),  8),
        ("RIGHTPADDING",  (3, 0), (3,  0),  10),
        ("TOPPADDING",    (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEAFTER",     (0, 0), (0,  0),  0.5, colors.HexColor("#3D5A7A")),
        ("BOX",           (0, 0), (0,  0),  0.5, colors.HexColor("#3D5A7A")),
    ]))
    return tbl


# ---------------------------------------------------------------------------
# Günlük veri tablosu
# ---------------------------------------------------------------------------
C_RED_LIGHT  = colors.HexColor("#FFEBEB")   # Kaybedilen satır arka planı
C_TOTALS_BG  = colors.HexColor("#1A3558")   # Totals satırı arka planı
C_TOC_BG     = colors.HexColor("#D6EAF8")   # Töç sütunları veri arka plan
C_TOC_HEADER = colors.HexColor("#154E8A")   # Töç sütunları başlık arka plan


def _build_daily_table(df: pd.DataFrame) -> Table:
    col_widths_raw = [w for (_, _, w, _, _) in DAILY_COLS]
    scale      = DOC_W / sum(col_widths_raw)
    col_widths = [w * scale for w in col_widths_raw]

    # Başlık satırı
    header_row = []
    for (_, baslik, _, _, _) in DAILY_COLS:
        header_row.append(Paragraph(baslik, _ps(6.0, bold=True, color=C_WHITE, align=TA_CENTER, leading=7.5)))
    table_data = [header_row]

    # Veri satırları
    for _, row in df.iterrows():
        data_row = []
        try:
            phm = int(row.get("Prim_Hakettigi_Mi")) if pd.notna(row.get("Prim_Hakettigi_Mi")) else 1
        except Exception:
            phm = 1
        birim  = row.get("Isil_Para_Birim_Fiyati")
        kayb   = row.get("Kaybedilen_Isil_Para")
        kaz    = row.get("Kazanilan_Isil_Para")
        ref_pct   = row.get("Ref_Gerceklesme_Pct")
        capa_esik = row.get("Capa_Esik_Performans_Yuzdesi")

        for i, (col, _, _, _, fmt) in enumerate(DAILY_COLS):
            val = row.get(col)

            if i == 9:  # Ref_Gerceklesme_Pct / Prim Haketme % — birleşik hücre
                gercek_str = f"%{_tr(ref_pct, 2)}" if pd.notna(ref_pct) else "%–"
                esik_str   = f"%{_tr(capa_esik, 1)}" if pd.notna(capa_esik) else "%–"
                txt = f"{gercek_str} / {esik_str}"
                color = colors.HexColor("#CC0000") if phm == 0 else C_VALUE
                data_row.append(Paragraph(txt, _ps(6.0, color=color, align=TA_CENTER)))

            elif i == _ISIL_PARA_COL_IDX:  # 14 — Işıl Para adet
                if phm == 0:
                    try:
                        birim_f = float(birim)
                        kayb_f  = float(kayb)
                        adet = kayb_f / birim_f if birim_f != 0 else 0.0
                        txt = f"−{_tr(adet, 2)}"
                    except Exception:
                        txt = "-"
                    cell = Paragraph(txt, _ps(6.5, color=colors.HexColor("#CC0000"), align=TA_CENTER))
                else:
                    txt = _tr(val, 2) if pd.notna(val) else "-"
                    cell = Paragraph(txt, _ps(6.5, color=C_VALUE, align=TA_CENTER))
                data_row.append(cell)

            elif i == _PRIM_TL_COL_IDX:  # 15 — Prim TL
                if phm == 0:
                    try:
                        txt = f"−₺{_tr(float(kayb), 2)}"
                    except Exception:
                        txt = "-"
                    cell = Paragraph(txt, _ps(6.5, color=colors.HexColor("#CC0000"), align=TA_CENTER))
                else:
                    try:
                        tl = float(kaz) * float(birim)
                        txt = f"₺{_tr(tl, 2)}"
                    except Exception:
                        txt = "-"
                    cell = Paragraph(txt, _ps(6.5, color=C_VALUE, align=TA_CENTER))
                data_row.append(cell)

            else:
                try:
                    txt = fmt(val)
                except Exception:
                    txt = str(val) if pd.notna(val) else "-"
                data_row.append(Paragraph(txt, _ps(6.5, color=C_VALUE, align=TA_CENTER)))

        table_data.append(data_row)

    # Totals satırı
    # Metin kolonları: UretimTarihi(0), Vardiya(1), Makine(2), Calisma HH:MM(5)
    TEXT_COLS = {0, 1, 2, 5}
    # SUM kolonları: Uretilen_Adet(12), Atik_Kg(13)
    SUM_COLS  = {12, 13}
    # Yok kolonlar (toplamı/ortalaması gösterilmeyen): index 9 (Ref.Ger.%)
    NO_AGG    = {9}

    totals_row = []
    for i, (col, _, _, _, _) in enumerate(DAILY_COLS):
        if i in TEXT_COLS:
            cell_txt = "TOPLAM / ORT." if i == 0 else ""
            totals_row.append(Paragraph(cell_txt, _ps(6.0, bold=True, color=C_WHITE, align=TA_CENTER)))
        elif i in NO_AGG:
            totals_row.append(Paragraph("-", _ps(6.0, bold=True, color=C_WHITE, align=TA_CENTER)))
        elif i in SUM_COLS:
            try:
                s = df[col].dropna().astype(float).sum()
                cell_txt = _tr(s, 2) if col == "Atik_Kg" else f"{int(s):,}".replace(",", ".")
            except Exception:
                cell_txt = "-"
            totals_row.append(Paragraph(cell_txt, _ps(6.0, bold=True, color=C_WHITE, align=TA_CENTER)))
        elif i == _ISIL_PARA_COL_IDX:  # 14 — kazanılan adet toplamı
            try:
                s = pd.Series([_signed_isil_para(r) for _, r in df.iterrows()], dtype="float64").dropna().sum()
                cell_txt = _tr(s, 2)
            except Exception:
                cell_txt = "-"
            totals_row.append(Paragraph(cell_txt, _ps(6.0, bold=True, color=C_WHITE, align=TA_CENTER)))
        elif i == _PRIM_TL_COL_IDX:  # 15 — kazanılan TL toplamı
            try:
                kaz_sum = pd.Series([_signed_prim_tl(r) for _, r in df.iterrows()], dtype="float64").dropna().sum()
                if kaz_sum < 0:
                    cell_txt = f"−₺{_tr(abs(kaz_sum), 2)}"
                else:
                    cell_txt = f"₺{_tr(kaz_sum, 2)}"
            except Exception:
                cell_txt = "-"
            totals_row.append(Paragraph(cell_txt, _ps(6.0, bold=True, color=C_WHITE, align=TA_CENTER)))
        else:
            # Sayısal — AVG
            try:
                vals = df[col].dropna().astype(float)
                avg = vals.mean()
                cell_txt = _tr(avg, 2) if len(vals) > 0 else "-"
            except Exception:
                cell_txt = "-"
            totals_row.append(Paragraph(cell_txt, _ps(6.0, bold=True, color=C_WHITE, align=TA_CENTER)))
    table_data.append(totals_row)

    n_data = len(table_data) - 2  # başlık ve totals hariç
    row_heights = [20] + [11] * n_data + [11]
    tbl = Table(table_data, colWidths=col_widths, rowHeights=row_heights, repeatRows=1)

    totals_row_idx = len(table_data) - 1

    style = [
        # Başlık arka planı
        ("BACKGROUND",    (0, 0), (-1, 0), C_BLUE),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("LEFTPADDING",   (0, 0), (-1, -1), 2),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 2),
        ("BOX",           (0, 0), (-1, -1), 0.6, C_BORDER),
        ("INNERGRID",     (0, 0), (-1, -1), 0.25, C_BORDER),
        ("LINEBELOW",     (0, 0), (-1, 0), 1.0, C_NAVY),
        # Totals satırı
        ("BACKGROUND",    (0, totals_row_idx), (-1, totals_row_idx), C_TOTALS_BG),
        ("LINEABOVE",     (0, totals_row_idx), (-1, totals_row_idx), 1.0, C_NAVY),
    ]

    # Zebra (veri satırları)
    for i in range(1, totals_row_idx):
        bg = C_ROW_ALT if i % 2 == 0 else C_ROW_ODD
        style.append(("BACKGROUND", (0, i), (-1, i), bg))

    # Töç kolonları başlık vurgusu
    for c in _TOC_COLS:
        style.append(("BACKGROUND", (c, 0), (c, 0), C_TOC_HEADER))

    # Töç kolonları veri arka planı (zebra üstüne override)
    for ri in range(1, totals_row_idx):
        for c in _TOC_COLS:
            style.append(("BACKGROUND", (c, ri), (c, ri), C_TOC_BG))

    # Kaybedilen satırlar — kırmızı arka plan
    for df_idx, (_, row) in enumerate(df.iterrows()):
        row_idx = df_idx + 1  # +1 başlık
        try:
            phm = int(row.get("Prim_Hakettigi_Mi"))
        except Exception:
            phm = 1
        if phm == 0:
            style.append(("BACKGROUND", (_ISIL_PARA_COL_IDX, row_idx), (_ISIL_PARA_COL_IDX, row_idx), C_RED_LIGHT))
            style.append(("BACKGROUND", (_PRIM_TL_COL_IDX,   row_idx), (_PRIM_TL_COL_IDX,   row_idx), C_RED_LIGHT))

    tbl.setStyle(TableStyle(style))
    return tbl


# ---------------------------------------------------------------------------
# Aylık özet bölümü — flat tablo, kaymasız
# ---------------------------------------------------------------------------
def _v(val, fmt="num2") -> str:
    """Değeri Türk formatında biçimlendir. None / NaN durumunda '-' döndür."""
    if val is None:
        return "-"
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return str(val)
    if pd.isna(fval):
        return "-"
    if fmt == "int":   return f"{int(fval):,}".replace(",", ".")
    if fmt == "num2":  return _tr(fval, 2)
    if fmt == "num4":  return _tr(fval, 2)   # 2 ondalık
    if fmt == "pct1":  return f"%{_tr(fval, 1)}"
    if fmt == "pct2":  return f"%{_tr(fval, 2)}"
    if fmt == "tl":    return f"₺{_tr(fval, 2)}"
    if fmt == "tl4":   return f"₺{_tr(fval, 2)}"   # 2 ondalık
    if fmt == "oran":  return _tr(fval, 2)
    return str(fval)


def _metric_cell(label: str, value: str) -> Paragraph:
    """Üstte küçük etiket, altta büyük değer — tek Paragraph."""
    return Paragraph(
        f'<font size="6" color="#6B7D8F">{label}</font><br/>'
        f'<font size="8.5"><b>{value}</b></font>',
        _ps(8.5, bold=False, color=C_VALUE, align=TA_LEFT, leading=10),
    )


C_CHAIN_GRAY = colors.HexColor("#F0F0F0")   # Prim zinciri gri satır (bilgi)
C_CHAIN_RED  = colors.HexColor("#FFF0F0")   # Prim zinciri kırmızı satır


def _build_monthly_summary(s, birikmis_prim: float = 0.0) -> Table:
    if s is None:
        data = [[Paragraph("Aylık özet verisi bulunamadı.", _ps(8, align=TA_CENTER))]]
        return Table(data, colWidths=[DOC_W])

    # Kritik Eşik ve Fark hesapla
    try:
        capa_esik_f = float(s.get("Capa_Esik_Performans_Yuzdesi", 0) or 0)
        perf_f      = float(s.get("Performans_Yuzdesi", 0) or 0)
    except Exception:
        capa_esik_f = perf_f = 0.0

    kritik_esik_f   = capa_esik_f - 10.0
    kritik_esik_str = f"%{_tr(kritik_esik_f, 1)}"
    fark_f          = perf_f - kritik_esik_f

    def _fark_cell() -> Paragraph:
        label = "Performans Farkı"
        if fark_f < 0:
            val_html = f'<font size="8.5" color="#CC0000"><b>\u2212%{_tr(abs(fark_f), 2)}</b></font>'
        else:
            val_html = '<font size="8.5"><b>0</b></font>'
        return Paragraph(
            f'<font size="6" color="#6B7D8F">{label}</font><br/>{val_html}',
            _ps(8.5, bold=False, color=C_VALUE, align=TA_LEFT, leading=10),
        )

    # 12 metrik hücre — layout: 2×6 grid
    # Satır 1: 4 normal + Kritik Eşik + Fark
    # Satır 2: 3 normal + 2 özel renkli (sarı) + Prim Haketme Yüzdesi
    metrics = [
        # Satır 1
        _metric_cell("Personelin Çalıştığı Gün",             _v(s.get("Calisan_Gun_Sayisi"),                "int")),
        _metric_cell("Fabrikanın Çalıştığı Gün Sayısı",      _v(s.get("Aydaki_Uretim_Gunu_Sayisi"),         "int")),
        _metric_cell("Personelin Çalıştığı Toplam Vardiya",  _v(s.get("Toplam_Vardiya_Sayisi"),             "int")),
        _metric_cell("Prim Hakedilen Vardiya Sayısı",         _v(s.get("Prim_Hakettigi_Vardiya_Sayisi"),     "int")),
        _metric_cell("Kritik Eşik",                           kritik_esik_str),
        _fark_cell(),
        # Satır 2
        _metric_cell("Toplam Metraj",                         _v(s.get("Toplam_Isci_Toplam_Metraj"),         "num2")),
        _metric_cell("Kazanılan Işıl Para",                   _v(s.get("Aylik_Kazanilan_Isil_Para"),         "num2")),
        Paragraph("", _ps(8)),   # boş hücre
        _metric_cell("Işıl Para Birim Fiyatı",                _v(s.get("Isil_Para_Birim_Fiyati"),            "tl")),   # özel renk
        _metric_cell("Personel Aylık Performansı",            _v(s.get("Performans_Yuzdesi"),                "pct2")),  # özel renk
        _metric_cell("Prim Haketme Sınırı",                   _v(s.get("Capa_Esik_Performans_Yuzdesi"),      "pct1")),
    ]

    n_metric_cols = 6
    metric_w = DOC_W / n_metric_cols

    row1 = metrics[0:6]
    row2 = metrics[6:12]

    grid_data = [row1, row2]
    grid_widths = [metric_w] * n_metric_cols

    C_HIGHLIGHT_BG  = colors.HexColor("#FFF3CD")   # Özel hücre arka planı (açık sarı)
    C_HIGHLIGHT_BOX = colors.HexColor("#F0A500")    # Özel hücre çerçevesi

    grid_tbl = Table(grid_data, colWidths=grid_widths, rowHeights=[32, 32])
    grid_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), C_OZET_BG),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING",   (0, 0), (-1, -1), 7),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 4),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("BOX",           (0, 0), (-1, -1), 0.8, C_BORDER),
        ("INNERGRID",     (0, 0), (-1, -1), 0.3, C_BORDER),
        ("LINEBELOW",     (0, 0), (-1, 0),  0.5, C_BORDER),
        # Özel renkli hücreler: satır 2, kolon 3 (Birim Fiyat) ve kolon 5 (Prim Haketme %)
        ("BACKGROUND",    (3, 1), (3, 1), C_HIGHLIGHT_BG),
        ("BOX",           (3, 1), (3, 1), 1.0, C_HIGHLIGHT_BOX),
        ("BACKGROUND",    (5, 1), (5, 1), C_HIGHLIGHT_BG),
        ("BOX",           (5, 1), (5, 1), 1.0, C_HIGHLIGHT_BOX),
    ]))

    # ------------------------------------------------------------------
    # Prim düzeltme zinciri tablosu
    # ------------------------------------------------------------------
    def _chain_lbl(txt, italic=False, color=C_VALUE):
        return Paragraph(txt, _ps(7.5, bold=False, color=color, align=TA_LEFT))

    def _chain_val(txt, bold=False, color=C_VALUE, align=TA_RIGHT):
        return Paragraph(txt, _ps(7.5, bold=bold, color=color, align=align))

    # Oran değerleri — yüzde olarak
    def _oran_pct(key):
        try:
            v = float(s.get(key))
            return f"%{v * 100:.1f}"
        except Exception:
            return "-"

    gun_oran_str  = _oran_pct("Gun_Devam_Orani")
    atik_oran_str = _oran_pct("Atik_Verimlilik_Orani")

    # Atık kg bilgisi
    try:
        atik_kg_f   = float(s.get("Toplam_Atik_Kg",   0) or 0)
        uretim_kg_f = float(s.get("Uretim_Agirlik_Kg", 0) or 0)
        atik_kg_html = (
            f'<br/><font size="6" color="#888888">'
            f'  {_tr(atik_kg_f, 1)} kg atık / {_tr(uretim_kg_f, 1)} kg üretim'
            f'</font>'
        )
    except Exception:
        atik_kg_html = ""

    # TL değerleri
    ham_tl  = _v(s.get("Toplam_Kazanilan_Prim_TL"),       "tl")
    gun_tl  = _v(s.get("Gun_Bazli_Duzeltilmis_Prim_TL"),  "tl")
    atik_tl = _v(s.get("Atik_Duzeltmeli_Prim_TL"),        "tl")
    kayb_tl_v = s.get("Aylik_Kaybedilen_Isil_Para_TL")
    try:
        kayb_f = float(kayb_tl_v) if kayb_tl_v is not None else 0.0
    except Exception:
        kayb_f = 0.0
    kayb_tl = f"−₺{_tr(kayb_f, 2)}" if kayb_f > 0 else f"−₺{_tr(0.0, 2)}"

    # Kaybedilen ışıl para adet hesabı (Oran kolonunda gösterilecek)
    try:
        birim_f_v = float(s.get("Isil_Para_Birim_Fiyati", 0) or 0)
        kayb_adet_f = kayb_f / birim_f_v if birim_f_v != 0 else 0.0
    except Exception:
        kayb_adet_f = 0.0
    kayb_adet_str = f"{_tr(kayb_adet_f, 2)} adet" if kayb_adet_f > 0 else "-"

    # Oran kolonunda gösterilecek TL eksilme miktarları
    try:
        ham_f  = float(s.get("Toplam_Kazanilan_Prim_TL", 0) or 0)
        gun_f  = float(s.get("Gun_Bazli_Duzeltilmis_Prim_TL", 0) or 0)
        atik_f = float(s.get("Atik_Duzeltmeli_Prim_TL", 0) or 0)
        gun_eksilen_f  = ham_f - gun_f
        atik_eksilen_f = gun_f - atik_f
    except Exception:
        gun_eksilen_f = atik_eksilen_f = 0.0

    def _oran_cell(oran_str: str, eksilen_f: float) -> Paragraph:
        """Oran yüzdesi + altında kırmızı TL eksilme."""
        tl_str = f"−₺{_tr(abs(eksilen_f), 2)}" if eksilen_f > 0.005 else ""
        html = f'<font size="7.5">{oran_str}</font>'
        if tl_str:
            html += f'<br/><font size="6" color="#CC0000">{tl_str}</font>'
        return Paragraph(html, _ps(7.5, color=C_VALUE, align=TA_CENTER, leading=9))

    # NET TL hücresi (chain tablosunda sağ kolon)
    net_tl_str = _v(s.get("Aylik_Net_Kazanilan_TL"), "num2")
    try:
        net_tl_f = float(s.get("Aylik_Net_Kazanilan_TL", 0) or 0)
    except Exception:
        net_tl_f = 0.0
    net_negatif = net_tl_f < 0
    C_NET_BG    = colors.HexColor("#7B0000") if net_negatif else C_GREEN
    C_NET_LABEL = "#FFAAAA"                  if net_negatif else "#AEDFA3"
    # Birikimli kayıp metni (Şubat'tan itibaren, geçmiş negatif varsa)
    cumul_html = ""
    if birikmis_prim < 0:
        if net_negatif:
            total_f = birikmis_prim + net_tl_f
            cumul_html = (
                f'<br/><font size="5.5" color="{C_NET_LABEL}">───────────────</font>'
                f'<br/><font size="6" color="{C_NET_LABEL}">₺{_tr(birikmis_prim, 2)} + ₺{_tr(net_tl_f, 2)}</font>'
                f'<br/><font size="6.5" color="{C_NET_LABEL}"><b>Toplam Birikimli Kayıp: ₺{_tr(total_f, 2)}</b></font>'
            )
        else:
            cumul_html = (
                f'<br/><font size="5.5" color="{C_NET_LABEL}">───────────────</font>'
                f'<br/><font size="6.5" color="{C_NET_LABEL}"><b>Toplam Birikimli Kayıp: ₺{_tr(birikmis_prim, 2)}</b></font>'
            )

    # cumul_html varsa (Şubat'tan itibaren) 5 satır hücreye sığması için küçült
    _net_amt_size = 13 if cumul_html else 17
    _net_leading  = 14 if cumul_html else 22

    net_cell = Paragraph(
        f'<font size="7.5" color="{C_NET_LABEL}">NET KAZANILAN PRİM</font><br/>'
        f'<font size="{_net_amt_size}"><b>₺{net_tl_str}</b></font>'
        + cumul_html,
        _ps(_net_amt_size, bold=True, color=C_WHITE, align=TA_CENTER, leading=_net_leading),
    )

    # Başlık satırı (4 kolon)
    chain_header = [
        Paragraph("NET PRİM HESAPLAMASI",
                  _ps(7.5, bold=True, color=C_WHITE, align=TA_LEFT)),
        Paragraph("Oran", _ps(7.5, bold=True, color=C_WHITE, align=TA_CENTER)),
        Paragraph("Tutar", _ps(7.5, bold=True, color=C_WHITE, align=TA_RIGHT)),
        net_cell,   # NET TL — bu satırdan span başlar
    ]

    chain_rows = [
        chain_header,
        [_chain_lbl("Ham Kazanılan Prim"),
         _chain_val("", align=TA_CENTER),
         _chain_val(ham_tl, bold=True),
         ""],
        [_chain_lbl("  ↳ Devam Oranı Kesintisi"),
         _oran_cell(gun_oran_str, gun_eksilen_f),
         _chain_val(gun_tl, bold=True),
         ""],
        [Paragraph(
             f'  ↳ Atık Oranı Kesintisi{atik_kg_html}',
             _ps(7.5, bold=False, color=C_VALUE, align=TA_LEFT, leading=9)),
         _oran_cell(atik_oran_str, atik_eksilen_f),
         _chain_val(atik_tl, bold=True),
         ""],
        [_chain_lbl("  ↳ Kaybedilen Işıl Para"),
         _chain_val(kayb_adet_str, align=TA_CENTER,
                    color=colors.HexColor("#CC0000") if kayb_adet_f > 0 else C_VALUE),
         _chain_val(kayb_tl, bold=True,
                    color=colors.HexColor("#CC0000") if kayb_f > 0 else C_VALUE),
         ""],
    ]

    # Sütun genişlikleri (4 kolon)
    cw_desc = DOC_W * 0.45
    cw_oran = DOC_W * 0.12
    cw_tl   = DOC_W * 0.20
    cw_net  = DOC_W * 0.23

    chain_tbl = Table(chain_rows,
                      colWidths=[cw_desc, cw_oran, cw_tl, cw_net],
                      rowHeights=[14, 14, 17, 22, 14])
    chain_style = [
        # Başlık
        ("BACKGROUND",    (0, 0), (2, 0), C_NAVY),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING",   (0, 0), (2, -1), 6),
        ("RIGHTPADDING",  (0, 0), (2, -1), 6),
        ("BOX",           (0, 0), (-1, -1), 0.8, C_BORDER),
        ("INNERGRID",     (0, 0), (2, -1),  0.3, C_BORDER),
        # NET TL sütunu — tüm satırlara span + yeşil
        ("SPAN",          (3, 0), (3, 4)),
        ("BACKGROUND",    (3, 0), (3, 4), C_NET_BG),
        ("ALIGN",         (3, 0), (3, 4), "CENTER"),
        ("VALIGN",        (3, 0), (3, 4), "MIDDLE"),
        ("LEFTPADDING",   (3, 0), (3, 4), 4),
        ("RIGHTPADDING",  (3, 0), (3, 4), 4),
        ("LINEAFTER",     (2, 0), (2, 4), 1.5, C_NAVY),
        # Veri satırları arka planları
        ("BACKGROUND",    (0, 1), (2, 1), C_OZET_BG),
        ("BACKGROUND",    (0, 2), (2, 3), C_OZET_BG),
        ("BACKGROUND",    (0, 4), (2, 4),
         C_CHAIN_RED if kayb_f > 0 else C_OZET_BG),
    ]
    chain_tbl.setStyle(TableStyle(chain_style))

    # İki tabloyu üst üste döndür: grid + chain
    # Wrapper tablo (2 satır)
    wrapper_data = [[grid_tbl], [chain_tbl]]
    wrapper = Table(wrapper_data, colWidths=[DOC_W])
    wrapper.setStyle(TableStyle([
        ("LEFTPADDING",   (0, 0), (-1, -1), 0),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 0),
        ("TOPPADDING",    (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 0),
    ]))
    return wrapper


# ---------------------------------------------------------------------------
# Özet bölüm başlığı
# ---------------------------------------------------------------------------
def _build_ozet_header() -> Table:
    lbl = Paragraph("AYLIK ÖZET DEĞERLER", _ps(7.5, bold=True, color=C_WHITE, align=TA_LEFT))
    tbl = Table([[lbl]], colWidths=[DOC_W], rowHeights=[12])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), C_OZET_HEAD),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return tbl


# ---------------------------------------------------------------------------
# Ana fonksiyon
# ---------------------------------------------------------------------------
def generate_pdf(
    isci: str,
    yil: int,
    ay: int,
    df_daily: pd.DataFrame,
    monthly_summary,
    output_path: str,
    birikmis_prim: float = 0.0,
) -> None:
    _register_fonts()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=PAGE_SIZE,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=40,
        title=f"Performans Karnesi – {isci} – {AYLAR.get(ay, ay)} {yil}",
    )

    story = [
        _build_header(isci, yil, ay),
        Spacer(1, 3),
    ]

    if df_daily.empty:
        story.append(Paragraph(
            f"{isci} için {AYLAR.get(ay, ay)} {yil} dönemi verisi bulunamadı.",
            _ps(9, align=TA_CENTER),
        ))
    else:
        story.append(_build_daily_table(df_daily))

    story += [
        Spacer(1, 3),
        _build_ozet_header(),
        Spacer(1, 1),
        _build_monthly_summary(monthly_summary, birikmis_prim),
    ]

    font_normal = _f(bold=False)
    font_bold   = _f(bold=True)
    c_dark      = C_NAVY
    c_line      = C_BORDER
    c_bg        = C_OZET_BG
    pw          = PAGE_SIZE[0]

    def _draw_footer(canvas, _doc):
        canvas.saveState()
        x0, x1  = MARGIN, pw - MARGIN
        y_bot   = 4
        y_top   = 36
        height  = y_top - y_bot
        third   = (x1 - x0) / 3

        # Zemin + dış çerçeve
        canvas.setFillColor(c_bg)
        canvas.setStrokeColor(c_line)
        canvas.setLineWidth(0.5)
        canvas.rect(x0, y_bot, x1 - x0, height, fill=1, stroke=1)

        # Dikey ayraçlar
        canvas.setLineWidth(0.4)
        canvas.line(x0 + third,     y_bot, x0 + third,     y_top)
        canvas.line(x0 + third * 2, y_bot, x0 + third * 2, y_top)

        # İmza çizgileri
        sig_y   = y_bot + 8
        sig_pad = 14
        canvas.setLineWidth(0.6)
        canvas.setStrokeColor(c_dark)
        canvas.line(x0 + third + sig_pad,     sig_y, x0 + third * 2 - sig_pad, sig_y)
        canvas.line(x0 + third * 2 + sig_pad, sig_y, x1 - sig_pad,             sig_y)

        # Etiketler
        canvas.setFillColor(c_dark)
        label_y = y_top - 11
        canvas.setFont(font_bold, 7.5)
        canvas.drawString(x0 + 8, label_y, "Personel:")
        canvas.setFont(font_normal, 7.5)
        canvas.drawCentredString(x0 + third * 1.5, label_y, "Personel İmzası")
        canvas.drawCentredString(x0 + third * 2.5, label_y, "Onaylayan İmzası")

        # Personel adı
        canvas.setFont(font_bold, 8.5)
        canvas.drawString(x0 + 8, y_bot + 12, isci)

        canvas.restoreState()

    doc.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
    print(f"[OK] PDF oluşturuldu: {output_path}")
