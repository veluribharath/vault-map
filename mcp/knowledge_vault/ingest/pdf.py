from __future__ import annotations

import pdfplumber


def load_pdf_text(path: str) -> str:
    """
    Extracts text from a PDF file using pdfplumber.
    """
    with pdfplumber.open(path) as pdf:
        pages = [page.extract_text() or "" for page in pdf.pages]
    return "\n".join(pages)

