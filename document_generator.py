"""
document_generator.py — Converts LLM-generated tailored resume text into
a professionally formatted .docx file.
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


# ── Section headers the LLM is instructed to use ──────────────────────────────
SECTION_HEADERS = {
    "CONTACT INFORMATION",
    "PROFESSIONAL SUMMARY",
    "SKILLS",
    "EXPERIENCE",
    "PROJECTS",
    "EDUCATION",
    "CERTIFICATIONS",
}

# ── Brand colours ──────────────────────────────────────────────────────────────
DARK_BLUE  = RGBColor(0x1F, 0x38, 0x64)   # #1F3864
MID_GREY   = RGBColor(0x44, 0x44, 0x44)   # #444444


def _set_heading(para, text: str):
    """Style a paragraph as a resume section heading."""
    para.clear()
    run = para.add_run(text.upper())
    run.bold      = True
    run.font.size = Pt(11)
    run.font.color.rgb = DARK_BLUE
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Bottom border as a divider
    from docx.oxml.ns import qn
    from docx.oxml   import OxmlElement
    pPr  = para._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),   "single")
    bottom.set(qn("w:sz"),    "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "1F3864")
    pBdr.append(bottom)
    pPr.append(pBdr)


def _set_body(para, text: str, bold: bool = False):
    """Style a paragraph as regular body text."""
    para.clear()
    run = para.add_run(text)
    run.bold           = bold
    run.font.size      = Pt(10)
    run.font.color.rgb = MID_GREY
    para.alignment     = WD_ALIGN_PARAGRAPH.LEFT


def generate_docx(tailored_text: str, output_path: str, job_title: str, company: str):
    """
    Parses the plain-text tailored resume and writes a formatted .docx.
    """
    doc = Document()

    # ── Page margins ───────────────────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin    = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin   = Inches(0.85)
        section.right_margin  = Inches(0.85)

    # ── Default paragraph style ────────────────────────────────────────────────
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)

    # ── Parse & render ─────────────────────────────────────────────────────────
    lines = tailored_text.splitlines()

    for line in lines:
        stripped = line.strip()

        if not stripped:
            # blank line → small spacer paragraph
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            continue

        upper = stripped.upper()

        if upper in SECTION_HEADERS:
            # Add a small gap before sections (except the very first)
            doc.add_paragraph().paragraph_format.space_after = Pt(4)
            _set_heading(doc.add_paragraph(), stripped)

        elif stripped.startswith("- ") or stripped.startswith("• "):
            # Bullet point
            content = stripped.lstrip("-•").strip()
            p = doc.add_paragraph(style="List Bullet")
            run = p.add_run(content)
            run.font.size      = Pt(10)
            run.font.color.rgb = MID_GREY
            p.paragraph_format.left_indent   = Inches(0.25)
            p.paragraph_format.space_after   = Pt(2)

        else:
            # Regular line — detect if it looks like a job/company title
            is_bold_line = any(
                kw in stripped for kw in [company, job_title, "|", "–", "—"]
            ) and len(stripped) < 100

            _set_body(doc.add_paragraph(), stripped, bold=is_bold_line)

    doc.save(output_path)
