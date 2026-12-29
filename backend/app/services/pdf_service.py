"""ReportLab PDF generator for official-style A4 application preparation sheets.

IMPORTANT:
Every generated PDF is clearly marked as a PREPARED DRAFT — NOT OFFICIALLY
SUBMITTED TO ANY GOVERNMENT PORTAL. No fake government reference numbers are
ever created.
"""

from __future__ import annotations

import base64
import io
from datetime import datetime, timezone
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY = colors.HexColor("#122B48")
TEAL = colors.HexColor("#237A70")
AMBER_BG = colors.HexColor("#FEF6E4")
AMBER_BORDER = colors.HexColor("#D97706")
LIGHT_BG = colors.HexColor("#F3F6FA")
HEADER_BG = colors.HexColor("#E8EEF5")
BORDER = colors.HexColor("#94A3B8")
DARK_BORDER = colors.HexColor("#1E3A5F")
MUTED = colors.HexColor("#475569")

FORM_CODE_MAP = {
    "tpl-income-certificate": "REV-INC-01",
    "tpl-senior-pension": "SWD-OAP-02",
    "tpl-scholarship": "NSP-PMS-03",
    "tpl-aadhaar-address": "UID-ADR-04",
}


def _esc(value: Any) -> str:
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _format_display_value(field: dict[str, Any], raw_val: Any) -> str:
    if raw_val in (None, ""):
        return "[Not provided]"
    ftype = field.get("type", "text")
    val_s = str(raw_val).strip()
    if ftype == "date" and len(val_s) == 10 and val_s[4] == "-" and val_s[7] == "-":
        parts = val_s.split("-")
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    if ftype == "number":
        try:
            num = float(val_s)
            if num.is_integer():
                n = int(num)
                # Indian digit grouping for rupee values
                if "income" in field.get("name", ""):
                    s = str(n)
                    if len(s) > 3:
                        last3 = s[-3:]
                        rest = s[:-3]
                        groups = []
                        while len(rest) > 2:
                            groups.insert(0, rest[-2:])
                            rest = rest[:-2]
                        if rest:
                            groups.insert(0, rest)
                        return f"Rs. {','.join(groups)},{last3}"
                    return f"Rs. {s}"
                return str(n)
        except ValueError:
            pass
    return _esc(val_s)


def _decode_signature_image(data_url: str | None) -> Image | None:
    if not data_url or not data_url.startswith("data:image/png;base64,"):
        return None
    try:
        raw_b64 = data_url.split(",", 1)[1]
        img_bytes = base64.b64decode(raw_b64, validate=True)
        if len(img_bytes) > 250_000:
            return None
        buf = io.BytesIO(img_bytes)
        img = Image(buf, width=42 * mm, height=14 * mm, kind="proportional")
        return img
    except Exception:
        return None


def _draw_page_frame(canvas, doc) -> None:
    """Draw a crisp double-border official form frame and honest footer watermark."""
    canvas.saveState()
    w, h = A4
    margin = 10 * mm
    # Outer thick frame
    canvas.setStrokeColor(DARK_BORDER)
    canvas.setLineWidth(1.4)
    canvas.rect(margin, margin, w - 2 * margin, h - 2 * margin)
    # Inner thin frame
    inner = margin + 1.8 * mm
    canvas.setLineWidth(0.5)
    canvas.rect(inner, inner, w - 2 * inner, h - 2 * inner)

    # Diagonal subtle watermark
    canvas.saveState()
    canvas.translate(w / 2, h / 2)
    canvas.rotate(35)
    canvas.setFillColor(colors.Color(0.75, 0.78, 0.82, alpha=0.16))
    canvas.setFont("Helvetica-Bold", 38)
    canvas.drawCentredString(0, 0, "PREPARED DRAFT - NOT OFFICIAL")
    canvas.restoreState()

    # Running footer
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(inner + 3 * mm, margin + 3.2 * mm, "ACCESSMATE AI | Official-Style Preparation Copy — NOT submitted to any government portal")
    canvas.drawRightString(w - inner - 3 * mm, margin + 3.2 * mm, f"Page {doc.page}")
    canvas.restoreState()


def generate_application_pdf(
    *,
    service: dict[str, Any],
    template: dict[str, Any],
    values: dict[str, Any],
    is_practice_mode: bool = False,
    place: str | None = None,
    declaration_date: str | None = None,
    signature_data_url: str | None = None,
) -> bytes:
    """Build an authentic printable A4 official-style application form PDF."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=17 * mm,
        title=f"ACCESSMATE AI - {template.get('title', {}).get('en', 'Preparation Sheet')}",
    )

    styles = getSampleStyleSheet()
    kicker_style = ParagraphStyle(
        "Kicker", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.5, textColor=TEAL, spaceAfter=2
    )
    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=14, textColor=NAVY, spaceAfter=3, leading=17
    )
    dept_style = ParagraphStyle(
        "DeptStyle", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, textColor=MUTED, spaceAfter=3
    )
    section_style = ParagraphStyle(
        "SectionStyle", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10, textColor=NAVY, spaceBefore=0, spaceAfter=0
    )
    label_style = ParagraphStyle(
        "LabelStyle", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=NAVY, leading=11.5
    )
    value_style = ParagraphStyle(
        "ValueStyle", parent=styles["Normal"], fontName="Helvetica", fontSize=9.2, textColor=colors.HexColor("#0F172A"), leading=12
    )
    body_style = ParagraphStyle(
        "BodyStyle", parent=styles["Normal"], fontName="Helvetica", fontSize=8.6, textColor=colors.HexColor("#1E293B"), leading=12
    )
    small_muted = ParagraphStyle(
        "SmallMuted", parent=styles["Normal"], fontName="Helvetica", fontSize=7.5, textColor=MUTED, leading=10, alignment=1
    )
    banner_style = ParagraphStyle(
        "BannerStyle", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.2, textColor=colors.HexColor("#78350F"), leading=11
    )

    story: list[Any] = []
    content_w = 178 * mm
    form_code = str(template.get("form_code") or FORM_CODE_MAP.get(template.get("id", ""), "GEN-APP-01"))
    generated_at = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    status_tag = "SAFE PRACTICE MODE (FICTIONAL DATA)" if is_practice_mode else "PREPARED DRAFT — NOT SUBMITTED"

    # Top metadata strip
    meta_strip = Table(
        [
            [
                Paragraph(f"<b>FORM CODE:</b> {_esc(form_code)}", body_style),
                Paragraph(f"<b>STATUS:</b> {_esc(status_tag)}", body_style),
                Paragraph(f"<b>DATE:</b> {_esc(declaration_date or datetime.now(timezone.utc).strftime('%d/%m/%Y'))}", body_style),
            ]
        ],
        colWidths=[42 * mm, 92 * mm, 44 * mm],
    )
    meta_strip.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), HEADER_BG),
                ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(meta_strip)
    story.append(Spacer(1, 5))

    # Official-style Header + Passport Photo Box
    dept_name = _esc(template.get("department", {}).get("en") or "Public Service Preparation Sheet")
    form_title = _esc(template.get("title", {}).get("en") or "Application Form")
    header_left = [
        Paragraph("ACCESSMATE AI — OFFICIAL-STYLE PREPARATION FORM", kicker_style),
        Paragraph(dept_name, dept_style),
        Paragraph(form_title, title_style),
        Paragraph(f"Generated: {generated_at} &nbsp;|&nbsp; Submit only via the official department portal.", small_muted),
    ]
    photo_box = Table(
        [[Paragraph("Affix Recent<br/>Passport Size<br/>Photograph<br/>(35 mm × 45 mm)<br/><br/><i>Optional — for<br/>printed copy</i>", small_muted)]],
        colWidths=[30 * mm],
        rowHeights=[34 * mm],
    )
    photo_box.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ]
        )
    )
    header_tbl = Table([[header_left, photo_box]], colWidths=[content_w - 34 * mm, 34 * mm])
    header_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (0, 0), 2),
                ("RIGHTPADDING", (1, 0), (1, 0), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(header_tbl)
    story.append(Spacer(1, 4))

    # Honest non-government notice banner
    banner_table = Table(
        [
            [
                Paragraph(
                    "IMPORTANT NOTICE: This document is a personal preparation sheet generated by ACCESSMATE AI "
                    "to help you review details before applying on the official portal. It is NOT an official "
                    "government application, receipt, or approval.",
                    banner_style,
                )
            ]
        ],
        colWidths=[content_w],
    )
    banner_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
                ("BOX", (0, 0), (-1, -1), 0.9, AMBER_BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(banner_table)
    story.append(Spacer(1, 6))

    # Numbered sections & fields matching template layout
    sections = template.get("sections") or [
        {"id": 0, "title": {"en": "1. Applicant & Application Details"}}
    ]
    all_fields = template.get("fields") or []
    field_counter = 1

    for sec in sections:
        sec_title = _esc(sec.get("title", {}).get("en", "Details"))
        sec_fields = [f for f in all_fields if f.get("step", 0) == sec["id"]] if len(sections) > 1 else all_fields
        if not sec_fields:
            continue

        sec_hdr = Table([[Paragraph(f"<b>{sec_title}</b>", section_style)]], colWidths=[content_w])
        sec_hdr.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), HEADER_BG),
                    ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                    ("LINEBEFORE", (0, 0), (0, -1), 3, NAVY),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(sec_hdr)

        rows: list[list[Any]] = []
        for field in sec_fields:
            fname = field["name"]
            label = _esc(field.get("label", {}).get("en", fname))
            display_val = _format_display_value(field, values.get(fname))
            rows.append(
                [
                    Paragraph(f"<b>{field_counter}.</b>", label_style),
                    Paragraph(label, label_style),
                    Paragraph(display_val, value_style),
                ]
            )
            field_counter += 1

        tbl = Table(rows, colWidths=[10 * mm, 68 * mm, content_w - 78 * mm])
        tbl.setStyle(
            TableStyle(
                [
                    ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, LIGHT_BG]),
                    ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(tbl)
        story.append(Spacer(1, 6))

    # Supporting Enclosures Checklist Table
    docs = template.get("document_checklist") or service.get("required_documents") or []
    if docs:
        encl_hdr = Table([[Paragraph("<b>Enclosures / Supporting Documents Checklist</b>", section_style)]], colWidths=[content_w])
        encl_hdr.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), HEADER_BG),
                    ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                    ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(encl_hdr)
        doc_rows: list[list[Any]] = [
            [
                Paragraph("<b>S.No</b>", label_style),
                Paragraph("<b>Document Name</b>", label_style),
                Paragraph("<b>Type</b>", label_style),
                Paragraph("<b>Ready?</b>", label_style),
            ]
        ]
        for idx, d in enumerate(docs, start=1):
            dlabel = _esc(d.get("label", {}).get("en") or d.get("name", {}).get("en") or "Document")
            dtype = "Required" if d.get("required", True) else "Optional"
            doc_rows.append(
                [
                    Paragraph(str(idx), body_style),
                    Paragraph(dlabel, body_style),
                    Paragraph(dtype, body_style),
                    Paragraph("&#9744; Yes &nbsp; &#9744; No", body_style),
                ]
            )
        doc_tbl = Table(doc_rows, colWidths=[12 * mm, 108 * mm, 24 * mm, 34 * mm], repeatRows=1)
        doc_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BG),
                    ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                    ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(doc_tbl)
        story.append(Spacer(1, 6))

    # Official-style Declaration & Signature Block
    applicant_name = _esc(values.get("applicant_name") or "__________________________")
    place_val = _esc(place or values.get("district") or "_____________________")
    date_val = _esc(declaration_date or datetime.now(timezone.utc).strftime("%d/%m/%Y"))
    sig_img = _decode_signature_image(signature_data_url)

    decl_hdr = Table([[Paragraph("<b>Applicant Declaration &amp; Signature</b>", section_style)]], colWidths=[content_w])
    decl_hdr.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), HEADER_BG),
                ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                ("LINEBEFORE", (0, 0), (0, -1), 3, NAVY),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(decl_hdr)

    decl_text = Paragraph(
        f"I, <b>{applicant_name}</b>, hereby declare that I have reviewed all the details entered above "
        "and confirm they are true and accurate to the best of my knowledge. I understand this is a "
        "personal preparation sheet created with ACCESSMATE AI and does not constitute an official government submission.",
        body_style,
    )
    sig_content: Any = sig_img if sig_img else Paragraph("<br/><i>Sign here on printed copy</i>", small_muted)
    sig_box = Table(
        [
            [
                Paragraph(f"<b>Place:</b> {place_val}<br/><br/><b>Date:</b> {date_val}", body_style),
                Table(
                    [[sig_content], [Paragraph("<b>Signature of Applicant</b>", small_muted)]],
                    colWidths=[62 * mm],
                    rowHeights=[16 * mm, 6 * mm],
                    style=TableStyle(
                        [
                            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                            ("VALIGN", (0, 0), (0, 0), "MIDDLE"),
                            ("LINEABOVE", (0, 1), (-1, 1), 0.6, DARK_BORDER),
                            ("TOPPADDING", (0, 0), (-1, -1), 2),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                        ]
                    ),
                ),
            ]
        ],
        colWidths=[content_w - 72 * mm, 66 * mm],
    )
    decl_tbl = Table([[decl_text], [sig_box]], colWidths=[content_w])
    decl_tbl.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.75, DARK_BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(decl_tbl)
    story.append(Spacer(1, 5))

    # Official Portal Reference Note
    official_url = _esc(service.get("official_website") or template.get("official_portal_url") or "Verify on your state portal")
    last_verified = _esc(service.get("last_verified_date") or "Unverified")
    story.append(
        Paragraph(
            f"<b>Official Portal:</b> {official_url} &nbsp;|&nbsp; "
            f"<b>Last Verified:</b> {last_verified} &nbsp;|&nbsp; "
            f"<b>Fees:</b> {_esc(service.get('fees_verified', 'Verify on official portal.'))}",
            body_style,
        )
    )

    doc.build(story, onFirstPage=_draw_page_frame, onLaterPages=_draw_page_frame)
    return buffer.getvalue()
