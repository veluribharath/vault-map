import asyncio
from pathlib import Path

from fpdf import FPDF

from mcp.knowledge_vault.ingest import load_markdown_text, load_pdf_text


def test_markdown_ingest(tmp_path: Path):
    md_path = tmp_path / "sample.md"
    md_path.write_text(
        "---\ntitle: Example Doc\nauthor: Test\n---\n\n# Heading\n\nContent body.",
        encoding="utf-8",
    )
    text, meta = load_markdown_text(str(md_path))
    assert "Heading" in text
    assert meta["title"] == "Example Doc"


def test_pdf_ingest(tmp_path: Path):
    pdf_path = tmp_path / "sample.pdf"
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Hello PDF world", ln=1)
    pdf.output(str(pdf_path))

    text = load_pdf_text(str(pdf_path))
    assert "Hello PDF world" in text

