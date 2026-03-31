"""
resume_extractor.py — Extracts plain text from candidate_resume.docx.
Preserves section structure so the LLM can understand the layout.
"""

from docx import Document


def extract_resume_text(docx_path: str) -> str:
    """
    Reads a .docx file and returns its content as a clean string.
    Headings are prefixed with '## ' to help the LLM identify sections.
    """
    doc   = Document(docx_path)
    lines = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            lines.append("")          # preserve blank lines between sections
            continue

        style = para.style.name.lower()
        if "heading" in style:
            lines.append(f"\n## {text}")
        else:
            lines.append(text)

    # Also grab text from tables (skills grids, etc.)
    for table in doc.tables:
        for row in table.rows:
            row_text = "  |  ".join(
                cell.text.strip() for cell in row.cells if cell.text.strip()
            )
            if row_text:
                lines.append(row_text)

    full_text = "\n".join(lines).strip()

    if not full_text:
        raise ValueError(f"Could not extract any text from '{docx_path}'. Is it a valid .docx?")

    return full_text
