from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path
from datetime import datetime

def _normalize_output(text: str) -> str:
    """Clean and normalize review text."""
    if not text:
        return ""
    return text.replace("\u2022", "-").strip()


def _write_report_md(content: str, filename: str = "REPORT.md", title: str = "Code Review") -> str:
    """Write review to a Markdown file."""
    filepath = Path(filename)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write(content)

    print(f"📝 Saved review as Markdown: {filepath}")
    return str(filepath)


def _write_report_pdf(content: str, filename: str = "REPORT.pdf", title: str = "Code Review") -> str:
    """Write review to a PDF file with automatic line wrapping."""
    filepath = Path(filename)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    c = canvas.Canvas(str(filepath), pagesize=A4)
    width, height = A4
    margin = 40
    y = height - margin

    # Title
    c.setFont("Helvetica-Bold", 14)
    c.drawString(margin, y, title)
    y -= 30

    # Body text
    c.setFont("Helvetica", 10)
    max_chars_per_line = 95  # control wrapping width

    for line in content.splitlines():
        while len(line) > max_chars_per_line:
            c.drawString(margin, y, line[:max_chars_per_line])
            line = line[max_chars_per_line:]
            y -= 15
            if y < margin:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = height - margin
        if line:
            c.drawString(margin, y, line)
            y -= 15
        if y < margin:
            c.showPage()
            c.setFont("Helvetica", 10)
            y = height - margin

    c.save()
    print(f"📄 Saved review as PDF: {filepath}")
    return str(filepath)
