from __future__ import annotations

import io
import re

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


_SECTION_TITLES = {
    "summary",
    "skills",
    "experience",
    "projects",
    "education",
    "certifications",
    "languages",
}


def _escape_xml(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _md_inline_cleanup(text: str) -> str:
    # Convert markdown links: [Text](url) -> Text (url)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    # Remove bold/italic markers
    text = text.replace("**", "")
    text = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*(?!\w)", r"\1", text)
    # Remove horizontal rules
    if text.strip() in {"---", "***", "___"}:
        return ""
    return text.strip()


def _md_to_paragraphs(md: str) -> list[str]:
    """
    Minimal markdown-to-text conversion suitable for a clean 1-page PDF.
    Supports:
    - Headings (#, ##)
    - Bullets (-, *)
    - Blank lines as spacing
    """
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    for line in lines:
        line = _md_inline_cleanup(line.strip())
        if not line:
            out.append("")
            continue
        line = re.sub(r"^#{1,6}\s+", "", line)  # remove heading markers
        if re.match(r"^[-*]\s+", line):
            line = "• " + re.sub(r"^[-*]\s+", "", line)
        # Drop common placeholder lines
        if line.lower() in {"details not provided.", "details not provided", "—"}:
            continue
        out.append(line)
    return out


def build_resume_pdf_bytes(
    *,
    resume_markdown: str,
    title: str = "Resume",
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title=title,
    )

    styles = getSampleStyleSheet()
    name_style = ParagraphStyle(
        "resume_name",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        spaceAfter=6,
    )
    subhead_style = ParagraphStyle(
        "resume_subhead",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=14,
        spaceAfter=2,
    )
    normal = ParagraphStyle(
        "resume_normal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=13,
        spaceAfter=4,
    )
    header = ParagraphStyle(
        "resume_header",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12.5,
        leading=16,
        spaceBefore=8,
        spaceAfter=6,
    )

    story = []
    lines = _md_to_paragraphs(resume_markdown)
    # Remove consecutive blanks
    compact: list[str] = []
    for ln in lines:
        if ln == "" and compact and compact[-1] == "":
            continue
        compact.append(ln)

    # First non-empty line is treated as name header
    i = 0
    while i < len(compact) and compact[i] == "":
        i += 1
    if i < len(compact):
        story.append(Paragraph(_escape_xml(compact[i]), name_style))
        i += 1
        # Next 1-3 lines (until blank/section title) are treated as header block
        header_block = 0
        while i < len(compact) and compact[i] != "":
            lowered = compact[i].strip().lower()
            if lowered in _SECTION_TITLES:
                break
            story.append(Paragraph(_escape_xml(compact[i]), subhead_style))
            header_block += 1
            i += 1
            if header_block >= 3:
                break
        story.append(Spacer(1, 8))

    # Remaining lines render with section headers + body
    for line in compact[i:]:
        if not line:
            story.append(Spacer(1, 6))
            continue
        lowered = line.strip().lower()
        if lowered in _SECTION_TITLES:
            story.append(Paragraph(_escape_xml(line.upper()), header))
        else:
            story.append(Paragraph(_escape_xml(line), normal))

    doc.build(story)
    return buffer.getvalue()

