"""kullanim_kilavuzu.py

Gerçek snapshot verisinden yararlanarak profesyonel görünümlü
MAKİNE PERSONELİ PERFORMANS KARNESİ Kullanım Kılavuzu PDF'i üretir.
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .teknik_dokuman import (
    DOCS_DIR,
    SNAPSHOT_PATH,
    _fmt_date,
    _tr_number,
    build_snapshot_from_live_data,
    load_snapshot,
    save_snapshot,
)

WORKER_GUIDE_PDF_PATH = DOCS_DIR / "karne_kullanim_kilavuzu.pdf"
WORKER_GUIDE_MD_PATH  = DOCS_DIR / "karne_kullanim_kilavuzu.md"

# ── Renk paleti ───────────────────────────────────────────────────────────────
C_DARK        = colors.HexColor("#1A3558")   # lacivert – ana başlık
C_BLUE        = colors.HexColor("#2563A8")   # mavi – alt başlık
C_BLUE_MID    = colors.HexColor("#3B82C4")   # orta mavi
C_BLUE_BG     = colors.HexColor("#EAF3FF")   # çok açık mavi – vurgu alanı
C_BLUE_BG2    = colors.HexColor("#DBEAFE")   # formül satırı
C_ORANGE      = colors.HexColor("#D97706")   # turuncu – aksent
C_ORANGE_BG   = colors.HexColor("#FFF7ED")   # çok açık turuncu
C_ORANGE_DK   = colors.HexColor("#B45309")   # koyu turuncu – "Örnek:"
C_YELLOW_BG   = colors.HexColor("#FEFCE8")   # sarı vurgu
C_GREEN_DK    = colors.HexColor("#166534")   # koyu yeşil – net prim
C_GREEN_BG    = colors.HexColor("#DCFCE7")   # açık yeşil
C_RED         = colors.HexColor("#991B1B")
C_GRID        = colors.HexColor("#CBD5E1")   # çizgi
C_ROW_ALT     = colors.HexColor("#F8FAFC")   # tablo satır alt
C_GREY        = colors.HexColor("#64748B")
C_GREY_LT     = colors.HexColor("#F1F5F9")
C_WHITE       = colors.white
C_BLACK       = colors.HexColor("#1E293B")

# ── Geometri ─────────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4
L_MAR = 18 * mm
R_MAR = 18 * mm
T_MAR = 26 * mm
B_MAR = 22 * mm
CW    = PAGE_W - L_MAR - R_MAR   # ≈ 559 pt

# ── Font ─────────────────────────────────────────────────────────────────────
_READY = False
_R = "Helvetica"
_B = "Helvetica-Bold"


def _setup_fonts() -> None:
    global _READY, _R, _B
    if _READY:
        return
    reg  = Path(r"C:\Windows\Fonts\arial.ttf")
    bold = Path(r"C:\Windows\Fonts\arialbd.ttf")
    if reg.exists() and bold.exists():
        if "Arial"      not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("Arial",      str(reg)))
        if "Arial-Bold" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold)))
        _R, _B = "Arial", "Arial-Bold"
    _READY = True


def _st() -> dict[str, ParagraphStyle]:
    return {
        # Kapak
        "brand_top":  ParagraphStyle("brand_top",  fontName=_B, fontSize=9,  leading=11, textColor=C_WHITE,    alignment=TA_CENTER),
        "cover_title":ParagraphStyle("cover_title",fontName=_B, fontSize=26, leading=32, textColor=C_DARK,     alignment=TA_CENTER),
        "cover_sub":  ParagraphStyle("cover_sub",  fontName=_B, fontSize=14, leading=17, textColor=C_BLUE,     alignment=TA_CENTER),
        "cover_desc": ParagraphStyle("cover_desc", fontName=_R, fontSize=9,  leading=13, textColor=C_GREY,     alignment=TA_CENTER),
        "toc_head":   ParagraphStyle("toc_head",   fontName=_B, fontSize=9,  leading=11, textColor=C_WHITE),
        "toc_num":    ParagraphStyle("toc_num",    fontName=_B, fontSize=8,  leading=10, textColor=C_WHITE,    alignment=TA_CENTER),
        "toc_item":   ParagraphStyle("toc_item",   fontName=_R, fontSize=9,  leading=13, textColor=C_BLACK),
        "toc_pg":     ParagraphStyle("toc_pg",     fontName=_B, fontSize=9,  leading=13, textColor=C_BLUE,     alignment=TA_RIGHT),
        # Bölüm başlıkları
        "sec_num":    ParagraphStyle("sec_num",    fontName=_B, fontSize=8,  leading=10, textColor=C_WHITE,    alignment=TA_CENTER),
        "sec_title":  ParagraphStyle("sec_title",  fontName=_B, fontSize=13, leading=16, textColor=C_WHITE),
        "sub_title":  ParagraphStyle("sub_title",  fontName=_B, fontSize=9.5,leading=12, textColor=C_DARK),
        # Alan kutuları
        "fld_title":  ParagraphStyle("fld_title",  fontName=_B, fontSize=9.5,leading=12, textColor=C_DARK),
        "fld_body":   ParagraphStyle("fld_body",   fontName=_R, fontSize=8.5,leading=11, textColor=C_BLACK),
        "fld_form":   ParagraphStyle("fld_form",   fontName=_R, fontSize=8.5,leading=11, textColor=C_BLUE),
        "fld_ex":     ParagraphStyle("fld_ex",     fontName=_R, fontSize=8.5,leading=11, textColor=C_ORANGE_DK),
        # Genel metin
        "body":       ParagraphStyle("body",       fontName=_R, fontSize=8.5,leading=12, textColor=C_BLACK),
        "body_b":     ParagraphStyle("body_b",     fontName=_B, fontSize=8.5,leading=12, textColor=C_BLACK),
        "small":      ParagraphStyle("small",      fontName=_R, fontSize=7.5,leading=10, textColor=C_GREY),
        # Not / bilgi kutuları
        "note_lbl":   ParagraphStyle("note_lbl",   fontName=_B, fontSize=8.5,leading=11, textColor=C_ORANGE),
        "note_body":  ParagraphStyle("note_body",  fontName=_R, fontSize=8.5,leading=11, textColor=C_BLACK),
        "info_lbl":   ParagraphStyle("info_lbl",   fontName=_B, fontSize=8.5,leading=11, textColor=C_BLUE),
        "info_body":  ParagraphStyle("info_body",  fontName=_R, fontSize=8.5,leading=11, textColor=C_BLACK),
        # Tablo
        "tbl_h":      ParagraphStyle("tbl_h",      fontName=_B, fontSize=8,  leading=10, textColor=C_WHITE),
        "tbl_c":      ParagraphStyle("tbl_c",      fontName=_R, fontSize=7.5,leading=10, textColor=C_BLACK),
        "tbl_b":      ParagraphStyle("tbl_b",      fontName=_B, fontSize=7.5,leading=10, textColor=C_BLACK),
        # Adım
        "step_num":   ParagraphStyle("step_num",   fontName=_B, fontSize=10, leading=12, textColor=C_WHITE,    alignment=TA_CENTER),
        "step_t":     ParagraphStyle("step_t",     fontName=_B, fontSize=8.5,leading=11, textColor=C_DARK),
        "step_b":     ParagraphStyle("step_b",     fontName=_R, fontSize=8,  leading=11, textColor=C_BLACK),
        # Hesap
        "calc_l":     ParagraphStyle("calc_l",     fontName=_R, fontSize=8.5,leading=11, textColor=C_BLACK),
        "calc_v":     ParagraphStyle("calc_v",     fontName=_B, fontSize=8.5,leading=11, textColor=C_BLACK,    alignment=TA_RIGHT),
        "net_l":      ParagraphStyle("net_l",      fontName=_B, fontSize=9,  leading=11, textColor=C_WHITE),
        "net_v":      ParagraphStyle("net_v",      fontName=_B, fontSize=9,  leading=11, textColor=C_WHITE,    alignment=TA_RIGHT),
        # Bağlam
        "ctx_lbl":    ParagraphStyle("ctx_lbl",    fontName=_B, fontSize=7.5,leading=10, textColor=C_ORANGE),
        "ctx_b":      ParagraphStyle("ctx_b",      fontName=_R, fontSize=8.5,leading=11, textColor=C_BLACK),
        # Footer
        "footer":     ParagraphStyle("footer",     fontName=_R, fontSize=6.5,leading=9,  textColor=C_GREY,     alignment=TA_CENTER),
        "footer_pg":  ParagraphStyle("footer_pg",  fontName=_B, fontSize=7,  leading=9,  textColor=C_DARK,     alignment=TA_RIGHT),
    }


# ── Üst-/Altbilgi ─────────────────────────────────────────────────────────────
def _draw_page(canvas: Any, doc: Any) -> None:
    canvas.saveState()
    brand = "Flexiva \u2014 Esnek Hava Kanal\u0131 \u00dcretimi | Personel Performans Karnesi A\u00e7\u0131klamalar\u0131"
    # Üst çizgi + metin
    canvas.setStrokeColor(C_DARK)
    canvas.setLineWidth(1.2)
    canvas.line(L_MAR, PAGE_H - 14.5*mm, PAGE_W - R_MAR, PAGE_H - 14.5*mm)
    canvas.setFont(_R, 7)
    canvas.setFillColor(C_GREY)
    canvas.drawCentredString(PAGE_W / 2, PAGE_H - 12*mm, brand)
    # Alt çizgi + metin + sayfa
    canvas.setLineWidth(0.8)
    canvas.setStrokeColor(C_GRID)
    canvas.line(L_MAR, 14*mm, PAGE_W - R_MAR, 14*mm)
    canvas.setFont(_R, 6.5)
    canvas.drawString(L_MAR, 10*mm, brand)
    canvas.setFont(_B, 7)
    canvas.setFillColor(C_DARK)
    canvas.drawRightString(PAGE_W - R_MAR, 10*mm, f"Sayfa {doc.page}")
    canvas.restoreState()


def _draw_cover(canvas: Any, doc: Any) -> None:
    canvas.saveState()
    # Alt marka çizgisi
    canvas.setStrokeColor(C_GRID)
    canvas.setLineWidth(0.6)
    canvas.line(L_MAR, 14*mm, PAGE_W - R_MAR, 14*mm)
    canvas.setFont(_R, 6.5)
    canvas.setFillColor(C_GREY)
    canvas.drawCentredString(
        PAGE_W / 2, 10*mm,
        "Flexiva \u2014 Esnek Hava Kanal\u0131 \u00dcretimi | Personel Performans Karnesi A\u00e7\u0131klamalar\u0131",
    )
    canvas.restoreState()


# ── Yardımcı metin ────────────────────────────────────────────────────────────
def _repair_text(v: Any) -> Any:
    if not isinstance(v, str):
        return v
    t = v
    if any(m in t for m in ("Ã", "Ä", "Å", "â")):
        try:
            t = t.encode("latin1").decode("utf-8")
        except Exception:
            pass
    for old, new in {
        "Ä°": "İ", "Ä±": "ı", "Ãœ": "Ü", "Ã¼": "ü",
        "Ã–": "Ö", "Ã¶": "ö", "Ã‡": "Ç", "Ã§": "ç",
        "Äž": "Ğ", "ÄŸ": "ğ", "Åž": "Ş", "ÅŸ": "ş",
        "\u00e2\u0080\u0094": "-", "\u00e2\u0080\u0093": "-",
        "\u00e2\u0080\u0099": "'",
    }.items():
        t = t.replace(old, new)
    return t


def _get(d: dict[str, Any], k: str) -> Any:
    return _repair_text(d.get(k))


def _hhmm(v: Any) -> str:
    try:
        n = float(v)
    except (TypeError, ValueError):
        return "-"
    h, m = int(n), int(round((n - int(n)) * 60))
    if m == 60:
        h += 1; m = 0
    return f"{h:02d}:{m:02d}"


def _esc(t: Any) -> str:
    return html.escape(str(t) if t is not None else "-")


def _sp(h: float = 4) -> Spacer:
    return Spacer(1, h)


def _hr(color: Any = None, thickness: float = 0.5) -> HRFlowable:
    return HRFlowable(width="100%", thickness=thickness,
                      color=color or C_GRID, spaceAfter=4)


# ── Snapshot veri erişimi ─────────────────────────────────────────────────────
def _scenario_record(snap: dict, sid: str) -> dict:
    for r in snap.get("records", []):
        if r.get("ornek_tipi") == "senaryo" and r.get("senaryo_id") == sid:
            return r
    raise RuntimeError(f"Senaryo bulunamadı: {sid}")


def _monthly_record(snap: dict, label: str) -> dict:
    for r in snap.get("records", []):
        if r.get("ornek_tipi") == "aylik_zincir" and \
           r.get("alt_bolum") == f"{label} net prim ornegi":
            return r
    raise RuntimeError(f"Aylık kayıt bulunamadı: {label}")


def _reference_record(snap: dict, level: str) -> dict:
    for r in snap.get("records", []):
        if r.get("ornek_tipi") == "referans" and r.get("referans_seviyesi") == level:
            return r
    raise RuntimeError(f"Referans kaydı bulunamadı: {level}")


def _build_context(snap: dict) -> dict:
    pos_d = (_scenario_record(snap,"S1").get("ham_degerler",{})
             .get("canli_gunluk_view") or {}).copy()
    neg_d = (_scenario_record(snap,"S2").get("ham_degerler",{})
             .get("canli_gunluk_view") or {}).copy()
    pos_m = (_monthly_record(snap,"Pozitif").get("ham_degerler",{})
             .get("aylik_view") or {}).copy()
    neg_m = (_monthly_record(snap,"Negatif").get("ham_degerler",{})
             .get("aylik_view") or {}).copy()
    l1r   = _reference_record(snap,"L1")
    return {
        "pos_d": pos_d, "neg_d": neg_d,
        "pos_m": pos_m, "neg_m": neg_m,
        "l1":    (l1r.get("ham_degerler",{}).get("master") or {}).copy(),
        "l1_history": l1r.get("ham_degerler",{}).get("versiyon_gecmisi") or [],
    }


# ═══════════════════════════════════════════════════════════════════════════════
#  GÖRSEL BİLEŞENLER
# ═══════════════════════════════════════════════════════════════════════════════

def _section_header(num: int, title: str) -> Table:
    """Lacivert bant — sol turuncu rozet + başlık."""
    st = _st()
    badge = Table([[Paragraph(str(num), st["sec_num"])]],
                  colWidths=[11*mm], rowHeights=[None])
    badge.setStyle(TableStyle([
        ("BACKGROUND", (0,0),(-1,-1), C_ORANGE),
        ("VALIGN",     (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1),6),
    ]))
    lbl = Paragraph("BÖLÜM", ParagraphStyle(
        "bsec", fontName=_B, fontSize=6, leading=7, textColor=C_WHITE,
        alignment=TA_CENTER))

    inner = Table([[lbl], [badge]], colWidths=[11*mm])
    inner.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_ORANGE),
        ("TOPPADDING",   (0,0),(-1,-1), 0),
        ("BOTTOMPADDING",(0,0),(-1,-1), 0),
        ("LEFTPADDING",  (0,0),(-1,-1), 0),
        ("RIGHTPADDING", (0,0),(-1,-1), 0),
    ]))

    t = Table(
        [[inner, Paragraph(_esc(title), st["sec_title"])]],
        colWidths=[14*mm, CW - 14*mm],
    )
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0,0),(-1,-1), C_DARK),
        ("BACKGROUND",  (0,0),(0,0),   C_ORANGE),
        ("VALIGN",      (0,0),(-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0),(0,0),   0),
        ("RIGHTPADDING",(0,0),(0,0),   0),
        ("LEFTPADDING", (1,0),(1,0),   10),
        ("RIGHTPADDING",(1,0),(1,0),   8),
        ("TOPPADDING",  (0,0),(-1,-1), 10),
        ("BOTTOMPADDING",(0,0),(-1,-1),10),
        ("LINEABOVE",   (0,0),(-1,0),  3, C_ORANGE),
    ]))
    return t


def _subsection_header(title: str) -> Table:
    """Sol mavi çizgi + lacivert başlık metni."""
    st = _st()
    stripe = Table([[""]], colWidths=[4], rowHeights=[None])
    stripe.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_BLUE),
        ("TOPPADDING",   (0,0),(-1,-1), 0),
        ("BOTTOMPADDING",(0,0),(-1,-1), 0),
        ("LEFTPADDING",  (0,0),(-1,-1), 0),
        ("RIGHTPADDING", (0,0),(-1,-1), 0),
    ]))
    t = Table(
        [[stripe, Paragraph(_esc(title), st["sub_title"])]],
        colWidths=[5, CW - 5],
    )
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_BLUE_BG),
        ("BACKGROUND",   (0,0),(0,0),   C_BLUE),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("LEFTPADDING",  (0,0),(0,0),   0),
        ("RIGHTPADDING", (0,0),(0,0),   0),
        ("LEFTPADDING",  (1,0),(1,0),   10),
        ("RIGHTPADDING", (1,0),(1,0),   8),
        ("TOPPADDING",   (0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LINEBELOW",    (0,0),(-1,0),  0.5, C_GRID),
    ]))
    return t


def _field_box(title: str, desc: str,
               formula: str | None = None,
               example: str | None = None) -> Table:
    """
    Başlık satırı (açık mavi), açıklama (beyaz),
    formül satırı (mavi nokta), örnek satırı (turuncu nokta).
    """
    st = _st()
    rows: list[list[Any]] = []
    bgs:  list[Any]       = []

    # Başlık
    rows.append([[Paragraph(_esc(title), st["fld_title"])]])
    bgs.append(C_BLUE_BG)

    # Açıklama
    rows.append([[Paragraph(_esc(desc), st["fld_body"])]])
    bgs.append(C_WHITE)

    # Formül
    if formula:
        p = [
            Paragraph(f"<b>Formül:</b>  {_esc(formula)}", st["fld_form"]),
        ]
        rows.append([p])
        bgs.append(C_BLUE_BG2)

    # Örnek
    if example:
        p = [
            Paragraph(f"<b>Örnek:</b>  {_esc(example)}", st["fld_ex"]),
        ]
        rows.append([p])
        bgs.append(C_YELLOW_BG)

    data = [[cell] for cell in rows]
    t = Table(data, colWidths=[CW])
    style = [
        ("BOX",          (0,0),(-1,-1), 0.8, C_GRID),
        ("VALIGN",       (0,0),(-1,-1), "TOP"),
        ("LEFTPADDING",  (0,0),(-1,-1), 9),
        ("RIGHTPADDING", (0,0),(-1,-1), 9),
        ("TOPPADDING",   (0,0),(-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("LINEBELOW",    (0,0),(0,0),   0.5, C_GRID),
    ]
    for i, bg in enumerate(bgs):
        style.append(("BACKGROUND", (0,i),(0,i), bg))
    t.setStyle(TableStyle(style))
    return t


def _note_box(items: list[Any]) -> Table:
    """Sol turuncu şerit — uyarı kutusu."""
    t = Table([[items]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_ORANGE_BG),
        ("LINEBEFORE",   (0,0),(0,-1),  4, C_ORANGE),
        ("BOX",          (0,0),(-1,-1), 0.5, C_ORANGE),
        ("LEFTPADDING",  (0,0),(-1,-1), 10),
        ("RIGHTPADDING", (0,0),(-1,-1), 8),
        ("TOPPADDING",   (0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("VALIGN",       (0,0),(-1,-1), "TOP"),
    ]))
    return t


def _info_box(items: list[Any]) -> Table:
    """Sol mavi şerit — bilgi / bağlam kutusu."""
    t = Table([[items]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_BLUE_BG),
        ("LINEBEFORE",   (0,0),(0,-1),  4, C_BLUE),
        ("BOX",          (0,0),(-1,-1), 0.5, C_GRID),
        ("LEFTPADDING",  (0,0),(-1,-1), 10),
        ("RIGHTPADDING", (0,0),(-1,-1), 8),
        ("TOPPADDING",   (0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("VALIGN",       (0,0),(-1,-1), "TOP"),
    ]))
    return t


def _yellow_box(items: list[Any]) -> Table:
    """Sol gri şerit — ek örnek kutusu."""
    t = Table([[items]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_YELLOW_BG),
        ("LINEBEFORE",   (0,0),(0,-1),  3, C_GREY),
        ("BOX",          (0,0),(-1,-1), 0.5, C_GRID),
        ("LEFTPADDING",  (0,0),(-1,-1), 10),
        ("RIGHTPADDING", (0,0),(-1,-1), 8),
        ("TOPPADDING",   (0,0),(-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("VALIGN",       (0,0),(-1,-1), "TOP"),
    ]))
    return t


def _context_box(label: str, items: list[str]) -> Table:
    """Lacivert başlık şeridi + içerik — senaryo bağlamı."""
    st = _st()
    content: list[Any] = [Paragraph(_esc(label), st["ctx_lbl"])]
    content += [Paragraph(_esc(i), st["ctx_b"]) for i in items]
    t = Table([[content]], colWidths=[CW])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_BLUE_BG),
        ("LINEBEFORE",   (0,0),(0,-1),  4, C_DARK),
        ("BOX",          (0,0),(-1,-1), 0.5, C_GRID),
        ("LEFTPADDING",  (0,0),(-1,-1), 10),
        ("RIGHTPADDING", (0,0),(-1,-1), 8),
        ("TOPPADDING",   (0,0),(-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("VALIGN",       (0,0),(-1,-1), "TOP"),
    ]))
    return t


def _numbered_boxes(items: list[tuple[int, str, str]]) -> list[Any]:
    """Numaralı açıklama kutuları (turuncu numara rozeti)."""
    st = _st()
    result: list[Any] = []
    for num, title, body in items:
        num_cell = Paragraph(str(num), ParagraphStyle(
            "nb", fontName=_B, fontSize=11, leading=13, textColor=C_WHITE,
            alignment=TA_CENTER))
        content: list[Any] = []
        if title:
            content.append(Paragraph(_esc(title), st["step_t"]))
        if body:
            content.append(Paragraph(_esc(body), st["body"]))

        t = Table([[num_cell, content]], colWidths=[12*mm, CW - 12*mm])
        t.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(0,0),   C_ORANGE),
            ("BACKGROUND",   (1,0),(1,0),   C_WHITE),
            ("BOX",          (0,0),(-1,-1), 0.5, C_GRID),
            ("LINEAFTER",    (0,0),(0,-1),  0.5, C_GRID),
            ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
            ("LEFTPADDING",  (0,0),(0,0),   2),
            ("RIGHTPADDING", (0,0),(0,0),   2),
            ("TOPPADDING",   (0,0),(-1,-1), 7),
            ("BOTTOMPADDING",(0,0),(-1,-1), 7),
            ("LEFTPADDING",  (1,0),(1,0),   9),
            ("RIGHTPADDING", (1,0),(1,0),   9),
        ]))
        result.append(t)
        result.append(_sp(2))
    return result


def _letter_box(letter: str, bg: Any, title: str, desc: str, example: str = None) -> Table:
    """T / Ö / Ç harfi kutuları."""
    st = _st()
    ltr_p = Paragraph(f"<b>{letter}</b>",
                      ParagraphStyle("lp", fontName=_B, fontSize=20, leading=24,
                                     textColor=C_WHITE, alignment=TA_CENTER))
    content: list[Any] = [
        Paragraph(_esc(title),
                  ParagraphStyle("lt", fontName=_B, fontSize=9,  leading=11, textColor=C_DARK)),
        Paragraph(_esc(desc),
                  ParagraphStyle("ld", fontName=_R, fontSize=7.5,leading=10, textColor=C_GREY)),
    ]
    if example:
        content.append(Paragraph(_esc(f"\u00d6rnek: {example}"),
                  ParagraphStyle("le", fontName=_R, fontSize=8,  leading=10, textColor=C_BLACK)))
    t = Table([[ltr_p, content]], colWidths=[16*mm, CW - 16*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(0,0),   bg),
        ("BACKGROUND",   (1,0),(1,0),   C_GREY_LT),
        ("BOX",          (0,0),(-1,-1), 0.5, C_GRID),
        ("LINEAFTER",    (0,0),(0,-1),  0.5, C_GRID),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("TOPPADDING",   (0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
        ("LEFTPADDING",  (0,0),(0,0),   3),
        ("LEFTPADDING",  (1,0),(1,0),   10),
        ("RIGHTPADDING", (1,0),(1,0),   10),
    ]))
    return t


def _data_table(headers: list[str], rows: list[list[str]],
                col_widths: list[float] | None = None) -> Table:
    st = _st()
    cw = col_widths or [CW / max(len(headers), 1)] * len(headers)
    hrow = [Paragraph(_esc(h), st["tbl_h"]) for h in headers]
    data = [hrow]
    for row in rows:
        data.append([Paragraph(_esc(str(c)), st["tbl_c"]) for c in row])
    t = Table(data, colWidths=cw, repeatRows=1)
    n = len(rows)
    style = [
        ("BACKGROUND",   (0,0),(-1,0),  C_DARK),
        ("GRID",         (0,0),(-1,-1), 0.3, C_GRID),
        ("VALIGN",       (0,0),(-1,-1), "TOP"),
        ("LEFTPADDING",  (0,0),(-1,-1), 6),
        ("RIGHTPADDING", (0,0),(-1,-1), 6),
        ("TOPPADDING",   (0,0),(-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
    ]
    for i in range(n):
        if i % 2 == 1:
            style.append(("BACKGROUND", (0,i+1),(-1,i+1), C_ROW_ALT))
    t.setStyle(TableStyle(style))
    return t


def _calc_table_rows(rows: list[tuple[str, str]],
                     net_row: tuple[str, str] | None = None) -> Table:
    st = _st()
    data = [[Paragraph(_esc(l), st["calc_l"]),
             Paragraph(_esc(v), st["calc_v"])] for l, v in rows]
    if net_row:
        data.append([Paragraph(_esc(net_row[0]), st["net_l"]),
                     Paragraph(_esc(net_row[1]), st["net_v"])])
    t = Table(data, colWidths=[CW * 0.72, CW * 0.28])
    style = [
        ("GRID",         (0,0),(-1,-1), 0.3, C_GRID),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("LEFTPADDING",  (0,0),(-1,-1), 8),
        ("RIGHTPADDING", (0,0),(-1,-1), 8),
        ("TOPPADDING",   (0,0),(-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
    ]
    n = len(rows)
    for i in range(n):
        style.append(("BACKGROUND", (0,i),(-1,i),
                       C_WHITE if i % 2 == 0 else C_GREY_LT))
    if net_row:
        style += [
            ("BACKGROUND", (0,n),(-1,n), C_GREEN_DK),
            ("TOPPADDING", (0,n),(-1,n), 6),
            ("BOTTOMPADDING",(0,n),(-1,n),6),
        ]
    t.setStyle(TableStyle(style))
    return t


def _step_header(num: int, title: str) -> Table:
    """Bölüm 3 adım başlıkları: turuncu numara + lacivert başlık."""
    st = _st()
    num_p = Paragraph(str(num),
                      ParagraphStyle("sh_n", fontName=_B, fontSize=13, leading=15,
                                     textColor=C_WHITE, alignment=TA_CENTER))
    sub_p = Paragraph("ADIM",
                      ParagraphStyle("sh_s", fontName=_B, fontSize=6.5, leading=8,
                                     textColor=C_WHITE, alignment=TA_CENTER))
    lbl = Table([[sub_p], [num_p]], colWidths=[14*mm])
    lbl.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_ORANGE),
        ("TOPPADDING",   (0,0),(-1,-1), 2),
        ("BOTTOMPADDING",(0,0),(-1,-1), 2),
        ("LEFTPADDING",  (0,0),(-1,-1), 0),
        ("RIGHTPADDING", (0,0),(-1,-1), 0),
    ]))
    title_p = Paragraph(_esc(title), st["sec_title"])
    t = Table([[lbl, title_p]], colWidths=[15*mm, CW - 15*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_DARK),
        ("BACKGROUND",   (0,0),(0,0),   C_ORANGE),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("LEFTPADDING",  (0,0),(0,0),   0),
        ("RIGHTPADDING", (0,0),(0,0),   0),
        ("LEFTPADDING",  (1,0),(1,0),   10),
        ("TOPPADDING",   (0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 8),
        ("LINEABOVE",    (0,0),(-1,0),  1.5, C_ORANGE),
    ]))
    return t


def _flow_steps(steps: list[tuple[int, str, str]]) -> list[Any]:
    """Ok bağlantılı özet akış adımları."""
    st = _st()
    result: list[Any] = []
    for i, (num, title, body) in enumerate(steps):
        is_last = (i == len(steps) - 1)
        bg = C_DARK if is_last else (C_BLUE_BG if i % 2 == 0 else C_WHITE)
        num_style = ParagraphStyle(
            f"fn{num}", fontName=_B, fontSize=11, leading=13,
            textColor=C_WHITE, alignment=TA_CENTER)
        t_style = ParagraphStyle(
            f"ft{num}", fontName=_B, fontSize=8.5, leading=11,
            textColor=C_WHITE if is_last else C_DARK)
        b_style = ParagraphStyle(
            f"fb{num}", fontName=_R, fontSize=8, leading=11,
            textColor=C_WHITE if is_last else C_BLACK)
        num_bg = C_ORANGE if is_last else C_DARK
        content: list[Any] = [Paragraph(_esc(title), t_style)]
        if body:
            content.append(Paragraph(_esc(body), b_style))
        row = Table(
            [[Paragraph(str(num), num_style), content]],
            colWidths=[12*mm, CW - 12*mm],
        )
        row.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(0,0),   num_bg),
            ("BACKGROUND",   (1,0),(1,0),   bg),
            ("BOX",          (0,0),(-1,-1), 0.5, C_GRID),
            ("LINEAFTER",    (0,0),(0,0),   0.5, C_GRID),
            ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
            ("LEFTPADDING",  (0,0),(0,0),   2),
            ("RIGHTPADDING", (0,0),(0,0),   2),
            ("TOPPADDING",   (0,0),(-1,-1), 6),
            ("BOTTOMPADDING",(0,0),(-1,-1), 6),
            ("LEFTPADDING",  (1,0),(1,0),   10),
            ("RIGHTPADDING", (1,0),(1,0),   10),
        ]))
        result.append(row)
        if not is_last:
            # Ok bağlantısı
            arrow = Paragraph(
                "▼",
                ParagraphStyle("arrow", fontName=_B, fontSize=9, leading=9,
                               textColor=C_ORANGE, alignment=TA_CENTER))
            result.append(Table([[arrow]], colWidths=[CW]))
            result[-1].setStyle(TableStyle([
                ("TOPPADDING",   (0,0),(-1,-1), 1),
                ("BOTTOMPADDING",(0,0),(-1,-1), 1),
            ]))
    return result


# ═══════════════════════════════════════════════════════════════════════════════
#  KAPAK
# ═══════════════════════════════════════════════════════════════════════════════
def _build_cover(story: list[Any]) -> None:
    _setup_fonts()
    st = _st()

    # Üst banner — lacivert bant
    banner = Table(
        [[Paragraph("FLEXİVA — Esnek Hava Kanalı Üretimi", st["brand_top"])]],
        colWidths=[CW],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), C_DARK),
        ("TOPPADDING",   (0,0),(-1,-1), 10),
        ("BOTTOMPADDING",(0,0),(-1,-1), 10),
    ]))
    story.append(banner)
    story.append(_sp(20))

    # Büyük başlık
    story.append(Paragraph(
        "MAKİNE PERSONELİ<br/>PERFORMANS KARNESİ",
        st["cover_title"]))
    story.append(_sp(6))
    story.append(HRFlowable(width="55%", thickness=2.5, color=C_ORANGE,
                             spaceAfter=6, hAlign="CENTER"))
    story.append(Paragraph("PERSONEL PERFORMANS KARNESI A\u00c7IKLAMALARI", st["cover_sub"]))
    story.append(_sp(8))
    story.append(Paragraph(
        "Karnenizde yer alan her değerin anlamı, hesaplanma biçimi ve priminize "
        "nasıl yansıdığı — gerçek örnekler ve açıklamalarla",
        st["cover_desc"]))
    story.append(_sp(20))
    story.append(_hr(C_GRID, 0.8))
    story.append(_sp(8))

    # İçindekiler
    toc_sections = [
        (0, "Töç Nedir? Esnek Hava Kanalı Üretiminde Referans Değerler"),
        (1, "Günlük Tablo: Her Sütunun Anlamı ve Hesabı"),
        (2, "Aylık Özet Değerler"),
        (3, "Net Prim Hesaplaması: Adım Adım Matematik"),
        (4, "Renklerin ve İşaretlerin Anlamı"),
        (5, "Prim Hesabı Özet Akışı"),
    ]
    header_row = [
        Paragraph("İÇİNDEKİLER", st["toc_head"]),
        Paragraph("", st["toc_head"]),
        Paragraph("Sayfa", ParagraphStyle(
            "tp2", fontName=_B, fontSize=9, leading=11,
            textColor=C_WHITE, alignment=TA_RIGHT)),
    ]
    toc_data: list[list[Any]] = [header_row]
    for i, (num, label) in enumerate(toc_sections):
        num_p = Paragraph(str(num),
                          ParagraphStyle("tcn", fontName=_B, fontSize=8, leading=10,
                                         textColor=C_WHITE, alignment=TA_CENTER))
        num_cell = Table([[num_p]], colWidths=[8*mm])
        num_cell.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,-1), C_ORANGE),
            ("TOPPADDING",   (0,0),(-1,-1), 3),
            ("BOTTOMPADDING",(0,0),(-1,-1), 3),
        ]))
        toc_data.append([
            num_cell,
            Paragraph(_esc(label), st["toc_item"]),
            Paragraph(str(i + 2), st["toc_pg"]),
        ])
    toc = Table(toc_data, colWidths=[10*mm, CW - 26*mm, 16*mm])
    toc.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,0),  C_DARK),
        ("SPAN",         (0,0),(1,0)),
        ("GRID",         (0,0),(-1,-1), 0.3, C_GRID),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[C_WHITE, C_GREY_LT]),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("LEFTPADDING",  (0,0),(-1,-1), 5),
        ("RIGHTPADDING", (0,0),(-1,-1), 5),
        ("TOPPADDING",   (0,0),(-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("TOPPADDING",   (0,0),(-1,0),  7),
        ("BOTTOMPADDING",(0,0),(-1,0),  7),
        ("LEFTPADDING",  (0,1),(-1,-1), 4),
    ]))
    story.append(toc)
    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 0 — Töç Nedir?
# ═══════════════════════════════════════════════════════════════════════════════
def _build_bolum0(story: list[Any], ctx: dict) -> None:
    l1      = ctx["l1"]
    history = ctx["l1_history"]
    toc_code= _repair_text(l1.get("Toc") or "MTİBR160")
    ref_rpm = _tr_number(l1.get("HedefReferansRpm"), 1)
    st      = _st()

    story.append(_section_header(0, "Töç Nedir? Esnek Hava Kanalı Üretiminde Referans Değerler"))
    story.append(_sp(8))

    story.append(_subsection_header("Karneniz Üç Sistemin Ürünüdür"))
    story.append(_sp(5))
    story.append(Paragraph(
        "Karnenizdeki her sayı, birbiriyle bağlantılı üç sistemin birlikte çalışmasıyla oluşur. "
        "Bu sistemleri anlamak, karnenizdeki değerlerin nereden geldiğini açıklar.",
        st["body"]))
    story.append(_sp(5))
    story.extend(_numbered_boxes([
        (1, "Referans Belirleme Sistemi — Hedef devir nereden geliyor?",
         "PLC sensörleri 2022'den bu yana her makineyi saniye saniye ölçüyor. Her Töç kombinasyonu için "
         "milyonlarca kaydı inceleyerek tarihin en yüksek güvenilir devir değerini otomatik belirliyor "
         "ve \"hedef devir\" olarak kaydediyor."),
        (2, u"Prim Hesaplama Sistemi \u2014 Performans ne kadar, prim ne oldu?",
         u"Her vardiya sonunda \u00e7al\u0131\u015ft\u0131\u011f\u0131n\u0131z vardiyadaki "
         u"duru\u015flar\u0131n\u0131z hari\u00e7 ortalama devriniz ile \u00e7al\u0131\u015fma "
         u"saatinizin \u00e7arp\u0131m\u0131yla T\u00f6\u00e7 skoru olarak nitelendirdi\u011fimiz "
         u"performans puan\u0131n\u0131z hesaplan\u0131r ve birinci maddede belirlenen referans "
         u"T\u00f6\u00e7 skorla kar\u015f\u0131la\u015ft\u0131r\u0131l\u0131r. Birden fazla "
         u"farkl\u0131 benzersiz \u00fcr\u00fcn \u00fcretmeniz durumunda o vardiyadaki toplam "
         u"\u00fcretti\u011finiz metraj\u0131n y\u00fczdelik pay\u0131 hesaplan\u0131r; ilgili "
         u"\u00fcr\u00fcn\u00fcn referans de\u011ferinin toplam metraj\u0131n\u0131z \u00fczerinden "
         u"hesaplanan y\u00fczdelik de\u011fer kadar\u0131 al\u0131n\u0131r ve t\u00fcm referans "
         u"de\u011ferler o vardiya i\u00e7in toplanarak referans de\u011feriniz belirlenir. "
         u"T\u00f6\u00e7 Referans Ger\u00e7ekle\u015fme y\u00fczdeniz o ay ge\u00e7erli prim "
         u"haketme y\u00fczdesine e\u015fit ya da b\u00fcy\u00fcks\u00e4 ilgili vardiyada prim "
         u"kazan\u0131rs\u0131n\u0131z; alt\u0131ndaysa kay\u0131p yaz\u0131l\u0131r. Ayl\u0131k "
         u"sonu\u00e7 t\u00fcm vardiyalar\u0131n birikmesiyle, ard\u0131ndan devam oran\u0131 "
         u"\u00d7 at\u0131k oran\u0131 \u00e7arpanlar\u0131 ve birikmi\u015f kay\u0131plar "
         u"d\u00fc\u015f\u00fclerek hesaplan\u0131r. Bu k\u0131lavuzda hesaplamalar \u00f6rneklerle "
         u"ayr\u0131nt\u0131l\u0131 a\u00e7\u0131klanm\u0131\u015ft\u0131r."),
        (3, "Karne Sistemi — Bu sayılar size nasıl gösterilir?",
         "Prim hesaplama sisteminden gelen veriler bir SQL görünümü (view) katmanından okunur ve her ay "
         "her işçi için tek sayfa A4 boyutunda bir karne PDF'ine dönüştürülür."),
    ]))
    story.append(_sp(5))
    story.append(_note_box([
        Paragraph(
            "<b>NOT:</b> Bu belge her üç katmanı da açıklıyor: Referans devrinin nasıl belirlendiği "
            "bu bölümün devamında, prim hesabının ayrıntıları Bölüm 1–3'te, tam akış şeması "
            "Bölüm 5'te.",
            st["note_body"]),
    ]))
    story.append(_sp(10))

    story.append(_subsection_header("\"Töç\" Kelimesinin Anlamı"))
    story.append(_sp(5))
    story.append(Paragraph(
        "Flexiva'da üretilen her esnek hava kanalı üç teknik özellikte tanımlanır. "
        "Bu üç özelliğin baş harfleri bir araya gelerek <b>\"Töç\"</b> kavramını oluşturur.",
        st["body"]))
    story.append(_sp(5))

    # T / Ö / Ç — 3 kutu
    story.append(_letter_box("T", colors.HexColor("#1D4ED8"),
                             "T\u0130P \u2014 Kanal\u0131n malzeme ailesi veya yap\u0131 kategorisi",
                             "Pvc, metalize, izolasyonlu vb. \u2014 \u00d6rnek: MT, SK, MA, ES, JO",
                             "MT \u2192 Metalize esnek kanal"))
    story.append(_sp(3))
    story.append(_letter_box("\u00d6", colors.HexColor("#166534"),
                             "\u00d6ZELL\u0130K \u2014 Kanal\u0131n izolasyon ve yap\u0131sal \u00f6zelli\u011fi",
                             "\u00d6rnek: NONE, \u0130BR, CEK, IZOC"))
    story.append(_sp(3))
    story.append(_letter_box("Ç", C_ORANGE,
                             "ÇAP — Kanalın milimetre cinsinden iç çapı",
                             "Örnek: 80 mm, 102 mm, 112 mm, 127 mm, 160 mm, 165 mm, 203 mm, 230 mm",
                             "160 → 160 mm iç çaplı kanal"))
    story.append(PageBreak())

    story.append(Paragraph("Flexiva'da üretilen bazı gerçek Töç kombinasyonları:", st["body"]))
    story.append(_sp(3))
    story.append(_data_table(
        ["Töç Kodu", "Tip", "Özellik", "Çap", "Anlamı"],
        [
            ["J1NONE80",  "J1", "NONE", "80 mm",  "PVC esnek kanal, 80 mm"],
            ["MTİBR160",  "MT", "İBR",  "160 mm", "Metalize esnek kanal, 160 mm"],
            ["AINONE112", "AI", "NONE", "112 mm", "Alüminyum esnek hava kanalı 112 mm"],
            ["SKİBR230",  "SK", "İBR",  "230 mm", "Alüminyum esnek hava kanalı 230 mm"],
            ["ESNONE127", "ES", "NONE", "127 mm", "PVC esnek hava kanalı 127 mm"],
        ],
        [26*mm, 16*mm, 22*mm, 22*mm, CW - 86*mm],
    ))
    story.append(_sp(5))
    story.append(_note_box([
        Paragraph(
            "<b>NOT:</b> Her Töç kombinasyonu için farklı bir hedef devir belirlenir. "
            "160 mm'lik kanal ile 80 mm'lik kanal aynı devirde üretilemez; performans "
            "karşılaştırması her ürün için ayrı ayrı yapılır.",
            st["note_body"]),
    ]))
    story.append(_sp(10))

    story.append(_subsection_header("Referans T\u00f6\u00e7 Skoru Nas\u0131l Belirlenir?"))
    story.append(_sp(5))
    story.append(Paragraph(
        "Referans T\u00f6\u00e7 Skorlar\u0131 bir uzman taraf\u0131ndan belirlenmez.",
        st["body"]))
    story.append(_sp(5))
    story.extend(_numbered_boxes([
        (1, "2022'den bu yana devir verisi ve makinenin \u00e7al\u0131\u015ft\u0131\u011f\u0131 s\u00fcre bilgisi kaydedilir",
         "Her makine PLC sistemleri arac\u0131l\u0131\u011f\u0131yla saniye saniye bu bilgileri kaydeder."),
        (2, "\u00dcretim kay\u0131tlar\u0131yla e\u015fle\u015ftirilir",
         "Kim, hangi makinede, hangi T\u00f6\u00e7'\u00fc ka\u00e7 metre \u00fcretti bilgisi PLC'den al\u0131nan verilerle birle\u015ftirilir."),
        (3, "G\u00fcvenilmez vardiyalar elenir",
         "Veri eksik olan, birden fazla i\u015f\u00e7inin ayn\u0131 makinede \u00e7al\u0131\u015ft\u0131\u011f\u0131 veya ayn\u0131 T\u00f6\u00e7 oran\u0131 "
         "%80'in alt\u0131nda kalan vardiyalar referansa al\u0131nmaz."),
        (4, "Ayk\u0131r\u0131 de\u011ferler istatistiksel olarak temizlenir",
         "Ar\u0131za s\u0131ras\u0131nda anormal okunan de\u011ferler standart sapma filtresiyle elenmi\u015f olur."),
        (5, "En y\u00fcksek g\u00fcvenilir devir o T\u00f6\u00e7'\u00fcn referans\u0131 olur",
         "Kalan ge\u00e7erli kay\u0131tlar aras\u0131nda en y\u00fcksek t\u00f6\u00e7 skoruna ula\u015f\u0131lan vardiya, "
         "o T\u00f6\u00e7'\u00fcn hedef referans\u0131 olarak sisteme kaydedilir."),
    ]))
    story.append(_sp(10))

    story.append(_subsection_header("Versiyon Sistemi — Rekorlar Nasıl Güncellenir?"))
    story.append(_sp(5))
    story.append(Paragraph(
        "Bir işçi belirli bir Töç için o güne kadarki en yüksek devir performansını "
        "sergilediğinde sistem bunu otomatik tespit eder ve <b>yeni rekoru referans olarak "
        "kaydeder.</b> Tüm geçmiş versiyonlar saklanır:",
        st["body"]))
    story.append(_sp(5))
    if history:
        _anon_names = ["Mehmet A.", "Ahmet \u00c7.", "Mehmet A.", "Ahmet \u00c7.", "Mehmet A.", "Ahmet \u00c7."]
        ver_rows = []
        for i, h in enumerate(history[:6]):
            aktif = "G\u00fcncel" if h.get("AktifMi") else "Ge\u00e7mi\u015f"
            skor  = int(h.get("HedefReferansRpm") or 0) * 10
            ver_rows.append([
                str(h.get("VersiyonNo", i + 1)),
                str(h.get("RefAlinanTarih", "-"))[:10],
                f"{skor} (ort. devir \u00d7 \u00c7al\u0131\u015f\u0131lan Saat)",
                _anon_names[i],
                aktif,
            ])
        story.append(_data_table(
            ["Ver.", "Tarih", "Hedef Skor", "Rekoru K\u0131ran", "Durum"],
            ver_rows,
            [12*mm, 24*mm, CW - 79*mm, 22*mm, 21*mm],
        ))
    else:
        story.append(_data_table(
            ["Ver.", "Tarih", "Hedef Devir", "Töç", "Rekoru Kıran", "Durum"],
            [
                ["1.", "07.09.2024", "440 d/dak", toc_code, "Örnek Kişi A", "Geçmiş"],
                ["2.", "12.01.2025", f"{ref_rpm} d/dak", toc_code, "Örnek Kişi B", "Güncel"],
            ],
            [14*mm, 28*mm, 28*mm, 30*mm, CW - 120*mm, 20*mm],
        ))
    story.append(_sp(5))
    story.append(_note_box([
        Paragraph(
            "<b>Önemli kural:</b> Referans değerler yalnızca yukarı gider, aşağı gitmez. "
            "Fabrikada düşük performans yaşanan bir ay, hedef devrin gerilemesine neden olmaz.",
            st["note_body"]),
    ]))
    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 1 — Günlük Tablo
# ═══════════════════════════════════════════════════════════════════════════════
def _build_bolum1(story: list[Any], ctx: dict) -> None:
    pos = ctx["pos_d"]
    st  = _st()

    story.append(_section_header(1, "Günlük Tablo: Her Sütunun Anlamı ve Hesabı"))
    story.append(_sp(6))
    story.append(Paragraph(
        "Karnenizin üst yarısındaki tabloda her satır, "
        "<b>bir günde bir vardiyada yaptığınız üretimi</b> temsil eder. "
        "Aynı gün iki farklı vardiyada çalıştıysanız o gün iki satır görürsünüz.",
        st["body"]))
    story.append(_sp(10))

    # — Kimlik —
    story.append(_subsection_header("Kimlik Sütunları"))
    story.append(_sp(5))
    story.append(_field_box(
        "Üretim Tarihi",
        "Üretimin yapıldığı takvim günüdür.",
        example=f"{_fmt_date(_get(pos,'UretimTarihi'))} → bu satır o tarihin vardiyasına aittir.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Vardiya",
        "O g\u00fcn hangi \u00e7al\u0131\u015fma diliminde \u00fcretim yap\u0131ld\u0131\u011f\u0131n\u0131 g\u00f6sterir.",
        example="24:00 / 08:00  |  16:00 / 24:00",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Makine",
        "Esnek hava kanal\u0131 \u00fcretiminin yap\u0131ld\u0131\u011f\u0131 makineyi g\u00f6sterir. "
        "\"MersinMakine\" k\u0131salt\u0131larak \"MM\" olarak g\u00f6sterilir.",
        example="MersinMakine7 \u2192 MM7",
    ))
    story.append(_sp(10))

    # — Süre —
    story.append(_subsection_header("Süre Sütunları"))
    story.append(_sp(5))
    story.append(_field_box(
        "Ort. Devir (Ortalama Devir)",
        "Makinenin o vardiyada dakikada ortalama ka\u00e7 kez d\u00f6nd\u00fc\u011f\u00fcd\u00fcr. "
        "\u00dcretilen T\u00f6\u00e7 kombinasyonuna ve makinenin \u00f6zelli\u011fine g\u00f6re de\u011fi\u015fir.",
        example=f"{_tr_number(pos.get('Ort_Devir'),1)} d/dak → Makine bu vardiyada ortalama "
                f"{_tr_number(pos.get('Ort_Devir'),1)} devir/dakika çalıştı.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "\u00c7al\u0131\u015fma S\u00fcresi (ondalık)",
        "Makinenin o vardiyada fiilen \u00e7al\u0131\u015ft\u0131\u011f\u0131 s\u00fcre, ondalık saat cinsinden. "
        "30 dakika \u2192 0,50  |  15 dakika \u2192 0,25  |  45 dakika \u2192 0,75  |  48 dakika \u2192 0,80",
        example=f"{_tr_number(pos.get('Calisma_Saat'),2)} \u2192 {_hhmm(pos.get('Calisma_Saat'))} saat \u00e7al\u0131\u015f\u0131ld\u0131.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Çalışma Süresi (Sa,Dk)",
        "Aynı çalışma süresinin saat:dakika formatındaki karşılığıdır.",
        example=f"{_hhmm(pos.get('Calisma_Saat'))} → {_tr_number(pos.get('Calisma_Saat'),2)} ondalık saat",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Duruş Süresi",
        "Makinenin o vardiyada durduğu toplam süre, ondalık saat cinsindendir. "
        "Bakım, malzeme değişimi veya arıza kaynaklı olabilir.",
        example=f"{_tr_number(pos.get('Durus_Saat'),2)} → Makine {_hhmm(pos.get('Durus_Saat'))} durdu.",
    ))
    story.append(PageBreak())
    story.append(_field_box(
        "Süre Verimliliği",
        "Makinenin çalışma süresinin vardiya toplam süresine oranıdır.",
        formula="(Çalışma Süresi ÷ Vardiya Toplam Süresi) × 100",
        example=f"{_tr_number(pos.get('Calisma_Saat'),2)} ÷ 7,5 × 100 = "
                f"%{_tr_number(pos.get('Sure_Verimliligi_Pct'),1)} → Vardiyanın bu kadarı üretimle geçti.",
    ))
    story.append(_sp(10))

    # — Töç Performans —
    story.append(_subsection_header("Töç Performans Sütunları — Primini Belirleyen Değerler"))
    story.append(_sp(5))
    story.append(Paragraph(
        "Bu üç sütun karnenizin <b>prim kararını doğrudan belirleyen</b> bölümüdür.",
        st["body"]))
    story.append(_sp(4))
    story.append(_context_box(
        "BAĞLAM — Gerçek örnek",
        [
            f"Makine: {_get(pos,'Makine')}  |  Vardiya: {_get(pos,'Vardiya')}  |  "
            f"Töç: {_get(pos,'Toc') or 'MTİBR160'}",
            f"Çalışma: {_tr_number(pos.get('Calisma_Saat'),2)} saat  |  "
            f"Ort. devir: {_tr_number(pos.get('Ort_Devir'),1)} d/dak",
        ],
    ))
    story.append(_sp(5))
    story.append(_field_box(
        "\u0130\u015f\u00e7i T\u00f6\u00e7 Skoru",
        "O vardiyadaki ger\u00e7ek \u00fcretim performans\u0131n\u0131z\u0131 tek bir say\u0131ya indirgeyen de\u011ferdir. "
        "Sonu\u00e7 ne kadar b\u00fcy\u00fcks\u00e4 o kadar \u00e7ok \u00fcretim performans\u0131 ortaya konmu\u015f demektir.",
        formula="\u0130\u015f\u00e7i T\u00f6\u00e7 Skoru = Ortalama Devir \u00d7 \u00c7al\u0131\u015fma S\u00fcresi (saat)",
        example=f"465,4 \u00d7 6,13 = 2.852,75",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Referans Töç Skoru",
        "Aynı makine, aynı Töç ve aynı süre için tarihin en iyi güvenilir performansının skorudur. "
        "Bölüm 0'da açıklanan referans belirleme sistemiyle her Töç için hedef devir belirlenir "
        "ve bu değer çalışma süresiyle çarpılır.",
        formula="Referans Töç Skoru = Hedef Devir × Çalışma Süresi (saat)",
        example=f"Hedef devir × {_tr_number(pos.get('Calisma_Saat'),2)} saat = "
                f"{_tr_number(pos.get('Referans_Skor'),2)}",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "T\u00f6\u00e7 Ref.Ger.% / Prim Hak.%",
        "E\u011fik \u00e7izgiyle (/) ayr\u0131lm\u0131\u015f iki farkl\u0131 bilgi: "
        "SOL \u2014 T\u00f6\u00e7 Referans Ger\u00e7ekle\u015fme Y\u00fczdesi: ger\u00e7ek performans\u0131n\u0131z\u0131n referansa oran\u0131. "
        "Priminiz bu de\u011ferle orant\u0131l\u0131d\u0131r. "
        "SA\u011e \u2014 Prim Haketme S\u0131n\u0131r\u0131: prim kazanmak i\u00e7in bu de\u011ferin \u00fcst\u00fcnde veya e\u015fitinde olman\u0131z gerekir.",
        formula="Ger\u00e7ekle\u015fme % = (\u0130\u015f\u00e7i T\u00f6\u00e7 Skoru \u00f7 Referans T\u00f6\u00e7 Skoru) \u00d7 100",
        example=f"(2.852,75 \u00f7 3.174,79) \u00d7 100 = %89,86 \u2014 E\u015fik %{_tr_number(pos.get('Capa_Esik_Performans_Yuzdesi'),2)}: %89,86 e\u015fi\u011fi ge\u00e7iyor \u2192 Prim kazand\u0131n\u0131z!",
    ))
    story.append(_sp(10))

    # — Üretim —
    story.append(_subsection_header("Üretim Sütunları"))
    story.append(_sp(5))
    story.append(_field_box(
        "Metraj",
        "O vardiyadaki \u00fcretim yapt\u0131\u011f\u0131n\u0131z \u00fcr\u00fcnlerin toplam uzunlu\u011fudur, metre cinsindendir.",
        example="24.868,19 m \u2192 Bu vardiyada bu kadar esnek kanal \u00fcretildi.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Üretilen Adet",
        "O vardiyadaki toplam ürün adedidir.",
        example=f"{int(pos.get('Uretilen_Adet') or 0)} adet üretildi.",
    ))
    story.append(PageBreak())
    story.append(_field_box(
        "Atık Miktarı (Kg)",
        "Üretim sırasında ortaya çıkan fire, atık veya hatalı ürünlerin kilogram cinsinden ağırlığıdır. "
        "Az atık, ay sonu priminde daha az kesinti demektir.",
        example=f"{_tr_number(pos.get('Atik_Kg'),2)} kg hammadde atığa gitti.",
    ))
    story.append(_sp(10))

    story.append(_subsection_header("Prim Sütunları — O Vardiyadaki Kazanç veya Kayıp"))
    story.append(_sp(5))
    story.append(_field_box(
        "Kazan. / Kayb. I\u015f\u0131l Para (Kazan\u0131lan / Kaybedilen I\u015f\u0131l Para)",
        "I\u015f\u0131l para, prim sisteminin i\u00e7inde kulland\u0131\u011f\u0131 bir birimdir; T\u00fcrk Liras\u0131 de\u011fildir. "
        "Ay sonunda birim fiyat\u0131yla \u00e7arp\u0131larak TL'ye d\u00f6n\u00fc\u015ft\u00fcr\u00fcl\u00fcr. "
        "Prim kazand\u0131ysan\u0131z: Bir vardiyada t\u00f6\u00e7 referans ger\u00e7ekle\u015fme y\u00fczdeniz prim haketme s\u0131n\u0131r\u0131na e\u015fit ya da y\u00fcksekse "
        "t\u00f6\u00e7 referans ger\u00e7ekle\u015fme y\u00fczdeniz bir ayl\u0131k katsay\u0131 ile \u00e7arp\u0131larak hakettu\u011finiz \u0131\u015f\u0131l para adeti hesaplan\u0131r; "
        "her vardiya ba\u011f\u0131ms\u0131z hesaplan\u0131r. "
        "Prim kazanamad\u0131ysan\u0131z: Kritik E\u015fik ile T\u00f6\u00e7 referans y\u00fczdesi \u00d7 ayl\u0131k katsay\u0131 aras\u0131ndaki fark kadar \u0131\u015f\u0131l para kaybedersiniz.",
        formula="Kazan\u0131lan: Vardiya T\u00f6\u00e7 referans ger\u00e7ekle\u015fme y\u00fczdesi \u00d7 Ayl\u0131k Katsay\u0131 (Bu katsay\u0131 performans\u0131 hesaplanamayan personellere pay ayr\u0131l\u0131yor ayl\u0131k toplam prim TL'den)  |  "
        "Kaybedilen: Kritik e\u015fik \u2212 Vardiya T\u00f6\u00e7 Referans Ger\u00e7ekle\u015fme Y\u00fczdesi (e\u015fi\u011fin alt\u0131nda kal\u0131nd\u0131\u011f\u0131nda)",
        example="Prim \u00e7\u0131kan: +89,86 I\u015f\u0131l para adet  |  Prim \u00e7\u0131kmayan: -15,95 I\u015f\u0131l Para adet",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Kazan. / Kayb. Prim TL (Kazan\u0131lan / Kaybedilen Prim TL)",
        "I\u015f\u0131l para adetinin T\u00fcrk Liras\u0131 kar\u015f\u0131l\u0131\u011f\u0131d\u0131r. "
        "Birim fiyat her ay sistemin genel performans\u0131na g\u00f6re de\u011fi\u015fir. "
        "Ayl\u0131k t\u00fcm i\u015f\u00e7ilerin \u0130\u015f\u00e7i T\u00f6\u00e7 Skorlar\u0131 ve Referans T\u00f6\u00e7 Skorlar\u0131 ayr\u0131 ayr\u0131 toplan\u0131r; "
        "Toplam Ayl\u0131k \u0130\u015f\u00e7i T\u00f6\u00e7 Skoru \u00f7 Toplam Referans T\u00f6\u00e7 Skoru i\u015flemiyle Ayl\u0131k Performans Y\u00fczdesi elde edilir. "
        "Bu y\u00fczde, sistem veya y\u00f6netici taraf\u0131ndan belirlenen I\u015f\u0131l Para B\u00f6len Say\u0131s\u0131na b\u00f6l\u00fcnerek I\u015f\u0131l Para Birim Fiyat\u0131 bulunur.",
        formula="I\u015f\u0131l Para Birim Fiyat (T\u00fcm sistemin performans y\u00fczdesine g\u00f6re her ay belirlenir) = Ayl\u0131k Performans Y\u00fczdesi \u00f7 30  |  "
        "Kazan\u0131lan TL = I\u015f\u0131l Para Adeti (Bir vardiyada kazan\u0131lan ya da kaybedilen I\u015f\u0131l para adeti) \u00d7 I\u015f\u0131l Para Birim Fiyat\u0131",
    ))
    story.append(_sp(5))
    story.append(_note_box([
        Paragraph(
            "<b>NOT \u2014 Toplam / Ort. Sat\u0131r\u0131:</b> Tablonun en alt\u0131ndaki koyu lacivert sat\u0131r "
            "t\u00fcm vardiyalar\u0131n \u00f6zetidir. Adet ve At\u0131k toplam\u0131; Devir ve S\u00fcre ortalamas\u0131; "
            "I\u015f\u0131l Para ile Prim TL kay\u0131plar eksi say\u0131larak toplam\u0131 g\u00f6sterir.",
            st["note_body"]),
    ]))
    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 2 — Aylık Özet
# ═══════════════════════════════════════════════════════════════════════════════
def _build_bolum2(story: list[Any], ctx: dict) -> None:
    pos = ctx["pos_m"]
    neg = ctx["neg_m"]
    st  = _st()

    story.append(_section_header(2, "Aylık Özet Değerler"))
    story.append(_sp(6))
    story.append(Paragraph(
        "Karnenizin alt yarısının sol bölümündeki panel, "
        "o aydaki tüm çalışmanızın özetini gösterir.",
        st["body"]))
    story.append(_sp(10))

    story.append(_subsection_header("Çalışma Günleri ve Vardiya Sayıları"))
    story.append(_sp(5))
    story.append(_field_box(
        "Personelin Çalıştığı Gün",
        "O ay kaç farklı takvim gününde üretime katıldığınızdır.",
        example=f"{pos.get('Calisan_Gun_Sayisi')} → O ay bu kadar günde çalıştınız.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Fabrikanın Çalıştığı Gün Sayısı",
        "O ay fabrikada herhangi bir üretimin yapıldığı gün sayısıdır. "
        "Siz izinliyken fabrika üretim yapmış olabilir; bu sayı sizin çalıştığınız günden fazla olabilir.",
        example=f"Fabrika {pos.get('Aydaki_Uretim_Gunu_Sayisi')} gün üretti, "
                f"siz {pos.get('Calisan_Gun_Sayisi')} gün çalıştınız.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Personelin Çalıştığı Toplam Vardiya",
        "O ay çalıştığınız toplam vardiya sayısıdır.",
        example=f"{pos.get('Calisan_Gun_Sayisi')} günde "
                f"{pos.get('Toplam_Vardiya_Sayisi')} vardiya (günde ortalama 2 vardiya).",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Prim Hakedilen Vardiya Sayısı",
        "Prim eşiğini geçerek prim kazandığınız vardiya sayısıdır.",
        example=f"Pozitif ay: {pos.get('Prim_Hakettigi_Vardiya_Sayisi')} vardiya  |  "
                f"Negatif ay: {neg.get('Prim_Hakettigi_Vardiya_Sayisi')} vardiya",
    ))
    story.append(_sp(10))

    story.append(_subsection_header("Performans Eşikleri — Kritik Bilgiler"))
    story.append(_sp(5))
    story.append(_field_box(
        "Prim Haketme S\u0131n\u0131r\u0131",
        "O ay i\u00e7in ge\u00e7erli olan prim e\u015fi\u011fidir. "
        "Bir vardiyada t\u00f6\u00e7 referans ger\u00e7ekle\u015fme y\u00fczdeniz bu de\u011ferin \u00fcst\u00fcndeyse veya e\u015fitse prim kazan\u0131rs\u0131n\u0131z; "
        "bu de\u011ferin alt\u0131ndaysan\u0131z o vardiya primsiz olur. "
        "Belirleme y\u00f6ntemi: Sistem ge\u00e7mi\u015f \u00fc\u00e7 ay\u0131n t\u00fcm makinelerdeki toplam i\u015f\u00e7i t\u00f6\u00e7 skorunu toplam referans t\u00f6\u00e7 skoruna b\u00f6ler. "
        "Bu \u00fc\u00e7 ayl\u0131k sistem ortalamas\u0131 tarihin en y\u00fcksek de\u011ferine ula\u015ft\u0131\u011f\u0131nda yeni \u00e7apa (prim haketme s\u0131n\u0131r\u0131) olarak kal\u0131c\u0131 bi\u00e7imde kaydedilir.",
        formula="3 Ayl\u0131k Sistem Perf.% = Toplam Ger\u00e7ek Skor \u00f7 Toplam Referans Skor \u00d7 100  |  "
                "Prim S\u0131n\u0131r\u0131 = Tarihin En Y\u00fcksek 3 Ayl\u0131k Sistem Performans\u0131 (hi\u00e7 d\u00fc\u015fmez)",
        example=f"Bu \u00f6rnek ayda s\u0131n\u0131r %{_tr_number(pos.get('Capa_Esik_Performans_Yuzdesi'),2)}.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Kritik Eşik",
        "Prim Haketme Sınırı − 10 puan. Kritik eşiğin altına düşerseniz o vardiyanın primini "
        "kaybetmenin yanı sıra ay sonu net primden ek ceza kesintisi de uygulanır.",
        formula=f"Kritik Eşik = Prim Sınırı − 10 = "
                f"%{_tr_number(pos.get('Capa_Esik_Performans_Yuzdesi'),2)} − 10 = "
                f"%{_tr_number((pos.get('Capa_Esik_Performans_Yuzdesi') or 0) - 10, 2)}",
        example=f"%75: Prim yok ama kritik eşik üstünde.  |  "
                f"%68: Prim yok VE kritik eşik altı — daha yüksek ceza!",
    ))
    story.append(PageBreak())
    story.append(_field_box(
        "Performans Farkı",
        "Aylık ortalama performansınızın kritik eşikten ne kadar uzakta olduğunu gösterir. "
        "Kritik eşiğin üstündeyseniz 0 görünür; altındaysanız kırmızı ve eksi rakam yazar.",
        formula="Performans Farkı = Aylık Performans % − Kritik Eşik %",
        example=f"%{_tr_number(pos.get('Performans_Yuzdesi'),2)} performans → Fark = 0 (eşik üstü)  |  "
                f"%{_tr_number(neg.get('Performans_Yuzdesi'),2)} performans → Fark eksi çıkabilir (kırmızı)",
    ))
    story.append(_sp(10))

    story.append(_subsection_header("Üretim ve Prim Metrikleri"))
    story.append(_sp(5))
    story.append(_field_box(
        "Toplam Metraj",
        "O ay boyunca t\u00fcm vardiyalarda \u00fcretti\u011finiz \u00fcr\u00fcnlerin toplam uzunlu\u011fudur.",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Kazan\u0131lan I\u015f\u0131l Para",
        "Prim kazand\u0131\u011f\u0131n\u0131z vardiyalerdeki \u0131\u015f\u0131l para adetlerinin toplam\u0131d\u0131r. "
        "Prim kaybetti\u011finiz vardiyalardaki \u0131\u015f\u0131l para adetleri bu toplama dahil edilmez.",
        example="Pozitif ay: 1.221,51 \u0131\u015f\u0131l para adet  |  Negatif ay: 0,00 \u0131\u015f\u0131l para adet",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "I\u015f\u0131l Para Birim Fiyat\u0131",
        "Bir adet \u0131\u015f\u0131l paran\u0131n o ay ka\u00e7 TL etti\u011fini g\u00f6sterir. "
        "Sistemin o aydaki genel \u00fcretim performans\u0131na g\u00f6re otomatik hesaplan\u0131r.",
        formula="I\u015f\u0131l Para Birim Fiyat = (Ayl\u0131k Toplam \u0130\u015f\u00e7i T\u00f6\u00e7 Skoru / Ayl\u0131k Toplam Referans T\u00f6\u00e7 Skoru) \u00f7 30 (I\u015f\u0131l Para B\u00f6len Say\u0131s\u0131)",
        example="Aral\u0131k Ay\u0131 1 Adet I\u015f\u0131l Para Fiyat\u0131 = %99,71 (T\u00fcm Sistem Ayl\u0131k Performans Y\u00fczdesi) \u00f7 30 (I\u015f\u0131l Para B\u00f6len Say\u0131s\u0131) = 2,7486 TL",
    ))
    story.append(_sp(3))
    story.append(_field_box(
        "Personel Ayl\u0131k Performans\u0131",
        "T\u00fcm ay boyunca \u00fcrettu\u011finiz toplam t\u00f6\u00e7 skorunun, ayn\u0131 d\u00f6nemin referans skoruna oran\u0131d\u0131r.",
        formula="(Ayl\u0131k Toplam \u0130\u015f\u00e7i T\u00f6\u00e7 Skoru \u00f7 Ayl\u0131k Toplam Referans T\u00f6\u00e7 Skoru) \u00d7 100",
        example="Pozitif ay: %99,71  |  Negatif ay: %67,05",
    ))
    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 3 — Net Prim Hesaplaması
# ═══════════════════════════════════════════════════════════════════════════════
def _build_bolum3(story: list[Any], ctx: dict) -> None:
    pos   = ctx["pos_m"]
    st    = _st()

    isci    = "Mehmet A."
    yil_ay  = f"{pos.get('Yil','—')}/{int(pos.get('Ay',0) or 0):02d}"
    ham     = pos.get("Toplam_Kazanilan_Prim_TL") or 0
    c_gun   = pos.get("Calisan_Gun_Sayisi")    or 0
    f_gun   = pos.get("Aydaki_Uretim_Gunu_Sayisi") or 0
    g_dev   = pos.get("Gun_Devam_Orani")       or 0
    g_duz   = pos.get("Gun_Bazli_Duzeltilmis_Prim_TL") or 0
    agirlik = pos.get("Uretim_Agirlik_Kg") or pos.get("Toplam_Tahmini_Agirlik_Kg") or 0
    atik    = pos.get("Toplam_Atik_Kg")        or 0
    a_ver   = pos.get("Atik_Verimlilik_Orani") or 0
    a_duz   = pos.get("Atik_Duzeltmeli_Prim_TL") or 0
    k_isil  = pos.get("Aylik_Kaybedilen_Isil_Para") or 0
    k_tl    = pos.get("Aylik_Kaybedilen_Isil_Para_TL") or 0
    net     = pos.get("Aylik_Net_Kazanilan_TL")  or 0
    birim   = pos.get("Isil_Para_Birim_Fiyati")  or 0
    kaz_isil= pos.get("Aylik_Kazanilan_Isil_Para") or 0
    perf    = pos.get("Performans_Yuzdesi") or 0

    story.append(_section_header(3, "Net Prim Hesaplaması: Adım Adım Matematik"))
    story.append(_sp(6))
    story.append(Paragraph(
        "Karnenizin sağ alt bölümündeki net prim rakamı, aşağıda anlatılan "
        "<b>dört kesinti adımı</b> uygulandıktan sonra ortaya çıkar.",
        st["body"]))
    story.append(_sp(4))
    story.append(_context_box(
        "BAĞLAM — Gerçek Senaryo",
        [f"İşçi: {isci}  —  {yil_ay}  —  Tüm ay hesabı bu çalışanın verilerinden alınmıştır."],
    ))
    story.append(_sp(8))

    # Adım 1
    story.append(_step_header(1, "Ham Kazanılan Prim"))
    story.append(_sp(4))
    story.append(Paragraph(
        "Prim kazand\u0131\u011f\u0131n\u0131z vardiyalar\u0131n TL de\u011ferlerinin toplam\u0131d\u0131r. Hi\u00e7bir kesinti uygulanmam\u0131\u015ft\u0131r.",
        st["body"]))
    story.append(_sp(4))
    story.append(_calc_table_rows([
        ("Aylık toplam kazanılan ışıl para:",
         f"{_tr_number(kaz_isil,2)} adet"),
        (f"Birim fiyat (%{_tr_number(perf,2)} ÷ 30):",
         f"{_tr_number(birim,4)} TL/adet"),
        (f"Ham Kazanılan Prim = {_tr_number(kaz_isil,2)} × {_tr_number(birim,4)}:",
         f"{_tr_number(ham,2)} TL"),
    ]))
    story.append(_sp(8))

    # Adım 2
    story.append(_step_header(2, "Devam Oranı Kesintisi"))
    story.append(_sp(4))
    story.append(Paragraph(
        "Fabrikanın açık olduğu günlerin ne kadarında orada bulunduğunuzu ölçer. "
        "<b>Her gün çalıştıysanız bu kesinti sıfırdır.</b>",
        st["body"]))
    story.append(_sp(4))
    story.append(_calc_table_rows([
        ("Personelin çalıştığı gün:",   f"{c_gun} gün"),
        ("Fabrikanın çalıştığı gün:",   f"{f_gun} gün"),
        (f"Devam Oranı = {c_gun} ÷ {f_gun}:",
         f"{_tr_number(g_dev,4)} (%{_tr_number(g_dev*100,2)})"),
        (f"Düzeltilmiş Prim = {_tr_number(ham,2)} × {_tr_number(g_dev,4)}:",
         f"{_tr_number(g_duz,2)} TL"),
        ("Bu adımda düşülen miktar:",   f"{_tr_number(ham - g_duz,2)} TL"),
    ]))
    story.append(_sp(4))
    story.append(_yellow_box([
        Paragraph(
            f"<b>Ek örnek:</b> 1 gün izin kullanılsaydı: "
            f"Oran = {f_gun-1} ÷ {f_gun} = {_tr_number((f_gun-1)/f_gun if f_gun else 0,3)}  →  "
            f"Prim = {_tr_number(ham * ((f_gun-1)/f_gun if f_gun else 0),2)} TL",
            st["note_body"]),
    ]))
    story.append(_sp(8))

    # Adım 3
    story.append(_step_header(3, "Atık Oranı Kesintisi"))
    story.append(_sp(4))
    story.append(Paragraph(
        "Ne kadar az hammadde israf edilirse o kadar az kesinti uygulanır. "
        "Sistem o ay ürettiğiniz tüm ürünlerin ağırlığını hesaplar ve "
        "atık kilogramını bu değerden çıkarır.",
        st["body"]))
    story.append(_sp(4))
    story.append(_calc_table_rows([
        ("Aylık toplam tahmini üretim ağırlığı:", f"{_tr_number(agirlik,2)} kg"),
        ("Aylık toplam atık miktarı:",             f"{_tr_number(atik,2)} kg"),
        (f"Atık Verimliliği = ({_tr_number(agirlik,2)} − {_tr_number(atik,2)}) ÷ {_tr_number(agirlik,2)}:",
         f"{_tr_number(a_ver,4)} (%{_tr_number(a_ver*100,2)})"),
        (f"Atık Düzeltmeli = {_tr_number(g_duz,2)} × {_tr_number(a_ver,4)}:",
         f"{_tr_number(a_duz,2)} TL"),
        ("Bu adımda düşülen miktar:", f"{_tr_number(g_duz - a_duz,2)} TL"),
    ]))
    story.append(PageBreak())

    # Adım 4
    story.append(_step_header(4, "Kaybedilen Işıl Para Kesintisi"))
    story.append(_sp(4))
    story.append(Paragraph(
        "Prim eşiğinin altında kaldığınız vardiyelerde kaybettiğiniz ışıl para adetleri "
        "TL'ye çevrilerek net primden düşülür.",
        st["body"]))
    story.append(_sp(4))
    basarisiz = int(pos.get("Toplam_Vardiya_Sayisi",0) or 0) - int(pos.get("Prim_Hakettigi_Vardiya_Sayisi",0) or 0)
    story.append(_calc_table_rows([
        ("Toplam başarısız vardiya sayısı:", f"{basarisiz} vardiya"),
        ("Toplam kaybedilen ışıl para:",     f"{_tr_number(k_isil,2)} adet"),
        ("Birim fiyat:",                     f"{_tr_number(birim,4)} TL/adet"),
        (f"Kaybedilen TL = {_tr_number(k_isil,2)} × {_tr_number(birim,4)}:",
         f"{_tr_number(k_tl,2)} TL"),
    ]))
    story.append(_sp(4))
    story.append(_yellow_box([
        Paragraph(
            f"<b>Ek örnek:</b> 3 vardiyada eşiğin altında kalmış olsaydınız "
            f"(eşik %{_tr_number(pos.get('Capa_Esik_Performans_Yuzdesi'),2)}): "
            f"Toplam ~7,99 adet × {_tr_number(birim,4)} TL = "
            f"{_tr_number(7.99*(birim or 0),2)} TL net primden düşer.",
            st["note_body"]),
    ]))
    story.append(_sp(8))

    # Sonuç
    story.append(_info_box([
        Paragraph(f"<b>{isci} — {yil_ay} Net Prim Hesabı</b>", st["info_lbl"]),
    ]))
    story.append(_sp(4))
    story.append(_calc_table_rows(
        [
            ("Ham Kazanılan Prim:",           f"{_tr_number(ham,2)} TL"),
            (f"× Devam Oranı (%{_tr_number(g_dev*100,2)}):", f"{_tr_number(g_duz,2)} TL"),
            (f"× Atık Verimliliği (%{_tr_number(a_ver*100,2)}):", f"{_tr_number(a_duz,2)} TL"),
            ("− Kaybedilen Işıl Para TL:",    f"−{_tr_number(k_tl,2)} TL"),
        ],
        net_row=("NET KAZANILAN PRİM:", f"{_tr_number(net,2)} TL"),
    ))
    story.append(_sp(8))

    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 4 — Renklerin ve İşaretlerin Anlamı
# ═══════════════════════════════════════════════════════════════════════════════
def _build_bolum4(story: list[Any]) -> None:
    st = _st()
    story.append(_section_header(4, "Renklerin ve İşaretlerin Anlamı"))
    story.append(_sp(6))
    story.append(Paragraph(
        "Karneyi hızlıca yorumlamak için renk kodlarını öğrenmek yeterlidir.",
        st["body"]))
    story.append(_sp(6))

    # Renk tablosu — ilk sütun renk örneği, sonra açıklamalar
    swatch_defs = [
        (colors.white,                C_GRID,  "Normal satır (beyaz / açık mavi)",
         "Günlük tablo veri satırları",
         "O vardiyada prim eşiğini geçtiniz; prim kazandınız."),
        (colors.HexColor("#FEE2E2"),  C_RED,   "Kırmızı arka plan",
         "Işıl Para ve Prim TL sütunları",
         "O vardiyada eşiğin altında kaldınız; prim kaybettiniz."),
        (colors.HexColor("#FEE2E2"),  C_RED,   "Eksi (−) ve kırmızı rakam",
         "Işıl para ve Prim TL hücreleri",
         "Kayıp miktarını gösterir."),
        (colors.HexColor("#FEF9C3"),  C_ORANGE,"Sarı kutu",
         "Birim Fiyat ve Aylık Performans hücreleri",
         "O ay için hesaplanan kritik değerler; prim hesabında kullanılır."),
        (colors.HexColor("#DBEAFE"),  C_BLUE,  "Töç sütunları (açık mavi)",
         "İşçi Töç, Referans Töç, Ref.Ger.% sütunları",
         "Performans ölçümü için kritik sütunlar; prim kararı buradan verilir."),
        (colors.HexColor("#DCFCE7"),  C_GREEN_DK,"Yeşil büyük kutu (Net Prim)",
         "Net Prim Hesaplaması bölümü sağ sütunu",
         "Tüm kesintilerden sonra eline geçecek net prim."),
        (colors.HexColor("#FEE2E2"),  C_RED,   "Koyu kırmızı büyük kutu (Net Prim)",
         "Net Prim Hesaplaması bölümü sağ sütunu",
         "Kesintiler kazancı aştı; net prim negatife döndü."),
        (colors.HexColor("#FEE2E2"),  C_RED,   "Kırmızı rakam (Ref.Ger.% sütunu)",
         "Töç Ref.Ger.% / Prim Hak.% sütunu",
         "Gerçekleşme yüzdeniz prim eşiğinin altında kaldı; prim yok."),
    ]

    hrow = [Paragraph("Renk", st["tbl_h"]),
            Paragraph("Renk / İşaret", st["tbl_h"]),
            Paragraph("Nerede görünür?", st["tbl_h"]),
            Paragraph("Ne anlama gelir?", st["tbl_h"])]
    data: list[list[Any]] = [hrow]
    for i, (bg, border, label, where, meaning) in enumerate(swatch_defs):
        swatch = Table([[""]], colWidths=[9*mm], rowHeights=[7*mm])
        swatch.setStyle(TableStyle([
            ("BACKGROUND",   (0,0),(-1,-1), bg),
            ("BOX",          (0,0),(-1,-1), 1, border),
        ]))
        data.append([
            swatch,
            Paragraph(_esc(label),   st["tbl_b"]),
            Paragraph(_esc(where),   st["tbl_c"]),
            Paragraph(_esc(meaning), st["tbl_c"]),
        ])
    t = Table(data, colWidths=[12*mm, 48*mm, 55*mm, CW - 115*mm], repeatRows=1)
    col_style = [
        ("BACKGROUND",   (0,0),(-1,0),  C_DARK),
        ("GRID",         (0,0),(-1,-1), 0.3, C_GRID),
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("LEFTPADDING",  (0,0),(-1,-1), 5),
        ("RIGHTPADDING", (0,0),(-1,-1), 5),
        ("TOPPADDING",   (0,0),(-1,-1), 4),
        ("BOTTOMPADDING",(0,0),(-1,-1), 4),
    ]
    for i in range(len(swatch_defs)):
        if i % 2 == 1:
            col_style.append(("BACKGROUND", (1,i+1),(-1,i+1), C_ROW_ALT))
    t.setStyle(TableStyle(col_style))
    story.append(t)
    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
#  BÖLÜM 5 — Özet Akış
# ═══════════════════════════════════════════════════════════════════════════════
def _build_bolum5(story: list[Any], ctx: dict) -> None:
    pos_d = ctx["pos_d"]
    pos_m = ctx["pos_m"]
    st    = _st()

    ref_rpm  = _tr_number(
        (pos_d.get("Referans_Skor") / pos_d.get("Calisma_Saat"))
        if (pos_d.get("Referans_Skor") and pos_d.get("Calisma_Saat")) else None, 1)
    birim    = pos_m.get("Isil_Para_Birim_Fiyati") or 0
    perf     = pos_m.get("Performans_Yuzdesi")     or 0
    g_dev    = pos_m.get("Gun_Devam_Orani")         or 0
    a_ver    = pos_m.get("Atik_Verimlilik_Orani")   or 0
    c_gun    = pos_m.get("Calisan_Gun_Sayisi")       or 0
    f_gun    = pos_m.get("Aydaki_Uretim_Gunu_Sayisi") or 0
    agirlik  = pos_m.get("Uretim_Agirlik_Kg") or pos_m.get("Toplam_Tahmini_Agirlik_Kg") or 0
    atik     = pos_m.get("Toplam_Atik_Kg")           or 0
    ham      = pos_m.get("Toplam_Kazanilan_Prim_TL") or 0
    g_duz    = pos_m.get("Gun_Bazli_Duzeltilmis_Prim_TL") or 0
    a_duz    = pos_m.get("Atik_Duzeltmeli_Prim_TL") or 0
    net      = pos_m.get("Aylik_Net_Kazanilan_TL")   or 0
    k_tl     = pos_m.get("Aylik_Kaybedilen_Isil_Para_TL") or 0
    kaz_isil = pos_m.get("Aylik_Kazanilan_Isil_Para") or 0

    story.append(_section_header(5, "Prim Hesabı Özet Akışı"))
    story.append(_sp(6))
    story.append(Paragraph(
        "Aşağıdaki şema, bir Flexiva personelinin priminin en başından sonuna "
        "nasıl hesaplandığını adım adım gösterir.",
        st["body"]))
    story.append(_sp(8))

    story.extend(_flow_steps([
        (1,  "Töç Kimliği Belirlenir",
         f"Makine hangi esnek kanalı üretiyor? Tip + Özellik + Çap → Töç kodu "
         f"(örn. {_repair_text(_get(pos_d,'Toc') or 'MTİBR160')})"),
        (2,  "Referans T\u00f6\u00e7 Skor Atan\u0131r",
         "O T\u00f6\u00e7 i\u00e7in tarihsel en iyi g\u00fcvenilir skor referans olarak atan\u0131r."),
        (3,  "Töç Skorları Hesaplanır",
         f"Gerçek Skor = Ort.Devir × Çalışma Süresi  |  "
         f"Referans Skor = Hedef Devir × Çalışma Süresi\n"
         f"Örn: {_tr_number(pos_d.get('Ort_Devir'),1)} × {_tr_number(pos_d.get('Calisma_Saat'),2)} = "
         f"{_tr_number(pos_d.get('Gercek_Skor'),2)}  |  "
         f"{ref_rpm} × {_tr_number(pos_d.get('Calisma_Saat'),2)} = "
         f"{_tr_number(pos_d.get('Referans_Skor'),2)}"),
        (4,  "Gerçekleşme Yüzdesi Hesaplanır",
         f"({_tr_number(pos_d.get('Gercek_Skor'),2)} ÷ {_tr_number(pos_d.get('Referans_Skor'),2)}) × 100 = "
         f"%{_tr_number(pos_d.get('Ref_Gerceklesme_Pct'),2)}"),
        (5,  "Prim Kararı — Vardiya Bazında",
         f"%{_tr_number(pos_d.get('Ref_Gerceklesme_Pct'),2)} ≥ "
         f"%{_tr_number(pos_d.get('Capa_Esik_Performans_Yuzdesi'),2)} (eşik) → Prim KAZANILDI!\n"
         f"Işıl Para = %{_tr_number(pos_d.get('Ref_Gerceklesme_Pct'),2)} × katsayı = "
         f"{_tr_number(pos_d.get('Kazanilan_Isil_Para'),2)} adet"),
        (6,  "Ham Prim TL Hesaplanır",
         f"Birim Fiyat = %{_tr_number(perf,2)} ÷ 30 = {_tr_number(birim,4)} TL  |  "
         f"Ham TL = {_tr_number(kaz_isil,2)} × {_tr_number(birim,4)} = {_tr_number(ham,2)} TL"),
        (7,  "Devam Oranı Uygulanır",
         f"{_tr_number(ham,2)} × ({c_gun} ÷ {f_gun}) = {_tr_number(g_duz,2)} TL"),
        (8,  "Atık Oranı Uygulanır",
         f"{_tr_number(g_duz,2)} × (({_tr_number(agirlik,2)} − {_tr_number(atik,2)}) ÷ "
         f"{_tr_number(agirlik,2)}) = {_tr_number(a_duz,2)} TL"),
        (9,  "Kaybedilen Işıl Para Düşülür",
         f"{_tr_number(a_duz,2)} − {_tr_number(k_tl,2)} = {_tr_number(net,2)} TL"),
        (10, "NET KAZANILAN PRİM",
         f"Tüm kesintiler sonrası eline geçecek tutar: {_tr_number(net,2)} TL — "
         "karnenizin sağ alt köşesinde yeşil veya kırmızı kutuda görünür."),
    ]))
    story.append(_sp(10))
    story.append(_note_box([
        Paragraph(
            "Priminizin net tutar\u0131n\u0131n y\u00fcksek olmas\u0131n\u0131 istiyorsan\u0131z makine devrinizi, "
            "\u00e7al\u0131\u015fma saatinizi y\u00fcksek tutmal\u0131s\u0131n\u0131z; ayr\u0131ca at\u0131k oran\u0131n\u0131z d\u00fc\u015f\u00fck olmal\u0131, "
            "\u00fcretti\u011finiz \u00fcr\u00fcnde \u015firket kalite kriterlerine uygun olup hatas\u0131z olmal\u0131 "
            "ve devams\u0131zl\u0131k yapmamal\u0131s\u0131n\u0131z.",
            _st()["note_body"]),
    ]))
    story.append(_sp(8))
    story.append(_hr(C_GRID, 0.8))
    story.append(_sp(5))
    story.append(Paragraph(
        "Bu k\u0131lavuz hakk\u0131nda sorular\u0131n\u0131z i\u00e7in l\u00fctfen y\u00f6neticinize dan\u0131\u015f\u0131n\u0131z.",
        ParagraphStyle("ctr", fontName=_R, fontSize=8, leading=11,
                       textColor=C_GREY, alignment=TA_CENTER)))
    story.append(_sp(3))
    story.append(Paragraph(
        "<b>Flexiva — Esnek Hava Kanalı Üretimi | Makine Personeli Performans Karnesi Sistemi</b>",
        ParagraphStyle("ctrb", fontName=_B, fontSize=9, leading=11,
                       textColor=C_DARK, alignment=TA_CENTER)))


# ═══════════════════════════════════════════════════════════════════════════════
#  ANA PDF ÜRETİCİ
# ═══════════════════════════════════════════════════════════════════════════════
def render_worker_guide_pdf(snapshot: dict[str, Any],
                             pdf_path: Path = WORKER_GUIDE_PDF_PATH) -> None:
    _setup_fonts()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    ctx   = _build_context(snapshot)
    story: list[Any] = []

    _build_cover(story)
    _build_bolum0(story, ctx)
    _build_bolum1(story, ctx)
    _build_bolum2(story, ctx)
    _build_bolum3(story, ctx)
    _build_bolum4(story)
    _build_bolum5(story, ctx)

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=L_MAR, rightMargin=R_MAR,
        topMargin=T_MAR,  bottomMargin=B_MAR,
        title="Personel Performans Karnesi A\u00e7\u0131klamalar\u0131",
        author="Flexiva",
    )
    doc.build(story, onFirstPage=_draw_cover, onLaterPages=_draw_page)


def build_kullanim_kilavuzu(refresh_live_data: bool = True,
                             from_snapshot: bool = False) -> dict[str, Any]:
    if from_snapshot:
        snapshot = load_snapshot()
    else:
        snapshot = build_snapshot_from_live_data()
        save_snapshot(snapshot, SNAPSHOT_PATH)

    render_worker_guide_pdf(snapshot, WORKER_GUIDE_PDF_PATH)
    return {
        "snapshot_path": str(SNAPSHOT_PATH),
        "pdf_path":      str(WORKER_GUIDE_PDF_PATH),
    }
