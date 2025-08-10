# server/services/pdf_parser.py
from __future__ import annotations
import io
from typing import List

def _pymupdf_extract(path: str) -> str:
    import fitz  # PyMuPDF
    texts: List[str] = []
    with fitz.open(path) as doc:
        for page in doc:
            # "blocks" returns tuples: (x0, y0, x1, y1, text, block_no, block_type, ...)
            blocks = page.get_text("blocks")
            # keep non-empty text blocks
            blocks = [b for b in blocks if len(b) >= 5 and (b[4] or "").strip()]
            # simple multi-column heuristic: sort by y (rounded) then x
            blocks.sort(key=lambda b: (round(b[1] / 5), b[0]))
            texts.extend(b[4].strip() for b in blocks)
    return "\n\n".join(texts)

def _pdfplumber_extract(path: str) -> str:
    import pdfplumber
    pages: List[str] = []
    with pdfplumber.open(path) as pdf:
        for p in pdf.pages:
            # tighter tolerances preserve reading order better on many resumes
            txt = p.extract_text(x_tolerance=1, y_tolerance=1) or ""
            pages.append(txt.strip())
    return "\n\n".join(pages)

def parse_pdf_to_text(path: str) -> str:
    """
    Extract text from a PDF file. Tries PyMuPDF first (usually better layout),
    falls back to pdfplumber if needed.
    """
    try:
        return _pymupdf_extract(path)
    except Exception:
        pass

    try:
        return _pdfplumber_extract(path)
    except Exception as e:
        raise RuntimeError(f"Failed to parse PDF: {e}") from e
