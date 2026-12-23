"""Build the sample PDFs from the sample text files."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

SAMPLES = Path(__file__).resolve().parents[1] / "frontend" / "public" / "samples"
BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14)
HEAD = ParagraphStyle("head", parent=BODY, fontName="Helvetica-Bold", spaceBefore=6)
TITLE = ParagraphStyle("title", parent=HEAD, fontSize=20, leading=25, spaceBefore=0)


def build(name, title):
    lines = (SAMPLES / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    story = [Paragraph(escape(lines[0]), TITLE)]
    for line in lines[1:]:
        if not line:
            story.append(Spacer(1, 6))
        else:
            story.append(Paragraph(escape(line), HEAD if line.isupper() else BODY))
    SimpleDocTemplate(str(SAMPLES / f"{name}.pdf"), pagesize=A4, title=title, author="").build(story)


if __name__ == "__main__":
    build("sample_resume", "Maya Shah - Resume")
    build("sample_syllabus", "Data Analytics Foundations - Syllabus")
