"""Repair a Telugu PDF whose text layer is wrong.

Each page is rendered to an image and read with Tesseract (Telugu + English).
Outputs:
  <name>.fixed.pdf  same page images, with a correct, invisible Unicode text layer,
                    so copy, search and screen readers get the real words
  <name>.txt        plain Unicode text
  <name>.html       simple accessible HTML (lang="te"), one section per page
"""

from __future__ import annotations

import html
import io
from pathlib import Path

import pymupdf
import pytesseract

from .detect import render

LANG = "tel+eng"


def repair_pdf(path: str, out_dir: str, dpi: int = 300) -> dict[str, str]:
    src = pymupdf.open(path)
    out = pymupdf.open()
    pages_text = []
    for page in src:
        img = render(page, dpi)
        pdf_bytes = pytesseract.image_to_pdf_or_hocr(img, lang=LANG, extension="pdf")
        ocr_page = pymupdf.open(stream=io.BytesIO(pdf_bytes), filetype="pdf")
        out.insert_pdf(ocr_page)
        pages_text.append(pytesseract.image_to_string(img, lang=LANG))

    stem = Path(path).stem
    outd = Path(out_dir)
    outd.mkdir(parents=True, exist_ok=True)
    pdf_path = outd / f"{stem}.fixed.pdf"
    txt_path = outd / f"{stem}.txt"
    html_path = outd / f"{stem}.html"

    out.save(pdf_path, garbage=3, deflate=True)
    txt_path.write_text("\n\f\n".join(pages_text), encoding="utf-8")

    sections = []
    for i, t in enumerate(pages_text, 1):
        paras = [p.strip() for p in t.split("\n\n") if p.strip()]
        body = "\n".join(f"<p>{html.escape(p)}</p>" for p in paras)
        sections.append(f'<section aria-label="Page {i}">\n<h2>Page {i}</h2>\n{body}\n</section>')
    html_path.write_text(
        '<!DOCTYPE html>\n<html lang="te">\n<head><meta charset="utf-8">'
        f"<title>{html.escape(stem)}</title></head>\n<body>\n"
        f"<h1>{html.escape(stem)}</h1>\n" + "\n".join(sections) + "\n</body>\n</html>\n",
        encoding="utf-8",
    )
    return {"pdf": str(pdf_path), "txt": str(txt_path), "html": str(html_path)}
