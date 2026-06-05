# backend/utils/reportlab_generator.py
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
import datetime
import os
import re

# Fonts
DEFAULT_FONT = "Helvetica"
DEFAULT_BOLD = "Helvetica-Bold"

# Characters to strip (squares, bullets, replacement chars etc.)
_CLEAN_RE = re.compile(r'[\u25A0\u25A1\uFFFD\u2022\u2023\u25CF\u25CB\u25AA\u25AB]')

# Inline BL markers to remove from question text (we'll append a clean BL suffix instead)
_BL_INLINE_RE = re.compile(r"\(?\s*BL\s*[-:\)]?\s*\d+\s*\)?", re.IGNORECASE)

def _normalize_to_bl_tag(bl_value):
    """Return BL tag like 'BL1'..'BL6' or 'BL?'."""
    if not bl_value:
        return "BL?"
    v = str(bl_value).strip()
    m = re.search(r"BL\s*(\d+)", v, flags=re.IGNORECASE)
    if m:
        return f"BL{m.group(1)}"
    if v.upper().startswith("BL"):
        return v.upper()
    return "BL?"

def _sanitize_text(text: str) -> str:
    """Remove control/bullet characters, inline BL markers and collapse whitespace."""
    if not text:
        return ""
    t = str(text)
    t = _CLEAN_RE.sub('', t)                 # remove bullets/squares
    t = _BL_INLINE_RE.sub('', t)             # remove inline BL markers
    t = re.sub(r'\s+', ' ', t).strip()       # collapse whitespace
    return t

def _wrap_text(text, font_name, font_size, max_width):
    """Wrap text manually using pdfmetrics.stringWidth."""
    words = text.split()
    if not words:
        return []
    lines = []
    cur = words[0]
    for w in words[1:]:
        candidate = cur + " " + w
        if pdfmetrics.stringWidth(candidate, font_name, font_size) <= max_width:
            cur = candidate
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines

def _draw_header(c, title, page_width, page_height, font_name, font_size):
    c.setFont(font_name, font_size)
    c.drawCentredString(page_width / 2.0, page_height - 1.2 * cm, title)
    c.setLineWidth(0.5)
    c.line(2 * cm, page_height - 1.45 * cm, page_width - 2 * cm, page_height - 1.45 * cm)

def _draw_footer(c, page_num, page_width, font_name, font_size):
    c.setFont(font_name, font_size)
    footer_text = f"Page {page_num}    Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    c.drawCentredString(page_width / 2.0, 1 * cm, footer_text)

def generate_pdf(file_path, sections, title="Question Paper"):
    """
    sections: list of {"section": "SECTION A", "questions": [ { 'text':..., 'bl':... , 'id':... }, ... ] }
    """
    out_dir = os.path.dirname(file_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    c = canvas.Canvas(file_path, pagesize=A4)
    page_width, page_height = A4

    left_margin = 2 * cm
    right_margin = 2 * cm
    top_margin = 3 * cm
    bottom_margin = 2 * cm
    usable_width = page_width - left_margin - right_margin

    title_font_size = 20
    section_font_size = 14
    body_font_size = 11
    line_spacing = body_font_size * 1.4

    page_num = 1
    y = page_height - top_margin

    def start_new_page():
        nonlocal page_num, y
        if page_num > 1:
            c.showPage()
        # Title (bold, centered)
        _draw_header(c, title, page_width, page_height, DEFAULT_BOLD, title_font_size)
        _draw_footer(c, page_num, page_width, DEFAULT_FONT, 8)
        y = page_height - top_margin - 0.5 * cm
        c.setFont(DEFAULT_FONT, body_font_size)

    start_new_page()

    q_counter = 1
    for sec in (sections or []):
        sec_name = sec.get("section", "")
        # Section heading (bold, centered)
        if y - line_spacing * 2 < bottom_margin:
            page_num += 1
            start_new_page()
        c.setFont(DEFAULT_BOLD, section_font_size)
        c.drawCentredString(page_width / 2.0, y, sec_name)
        y -= line_spacing * 1.2
        c.setFont(DEFAULT_FONT, body_font_size)

        for q in sec.get("questions", []):
            raw_text = q.get("text") or ""
            text = _sanitize_text(raw_text)
            if not text:
                continue
            bl_tag = _normalize_to_bl_tag(q.get("bl"))
            bl_suffix = f" ({bl_tag})"

            # Wrap the main body
            wrapped_body = _wrap_text(text, DEFAULT_FONT, body_font_size, usable_width)
            if not wrapped_body:
                wrapped_body = [""]

            # Append BL suffix to the last line, and re-wrap last segment if needed
            last_line = wrapped_body[-1] + " " + bl_suffix
            wrapped_last = _wrap_text(last_line, DEFAULT_FONT, body_font_size, usable_width)
            lines_to_print = wrapped_body[:-1] + wrapped_last

            # Add numbering at first line
            if lines_to_print:
                lines_to_print[0] = f"{q_counter}. {lines_to_print[0]}"

            for ln in lines_to_print:
                if y - line_spacing < bottom_margin:
                    page_num += 1
                    start_new_page()
                c.setFont(DEFAULT_FONT, body_font_size)
                c.drawString(left_margin, y, ln)
                y -= line_spacing

            # small gap after question
            y -= line_spacing * 0.2
            if y - line_spacing < bottom_margin:
                page_num += 1
                start_new_page()

            q_counter += 1

    # finalize without extra blank page
    c.save()
