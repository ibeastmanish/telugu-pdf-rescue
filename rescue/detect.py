"""Detect Telugu PDFs whose text layer does not match what is printed on the page.

Two signals:

1. Suspicious characters (fast, no OCR). Broken font mappings produce code points
   that modern Telugu almost never uses: unassigned code points in the Telugu block,
   and archaic letters such as U+0C34 (LLLA) and U+0C31 (RRA).

2. OCR agreement (slow, strong). Render the page, OCR it with Tesseract (Telugu),
   and compare the Telugu letters in the text layer with the Telugu letters in the
   OCR output. A healthy text layer agrees closely with OCR. A broken one does not.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, asdict

import pymupdf
import pytesseract
from PIL import Image

TELUGU_START, TELUGU_END = 0x0C00, 0x0C7F

# Letters that exist in Unicode but are archaic and very rare in modern text.
ARCHAIC = {0x0C31, 0x0C34}


def is_telugu(ch: str) -> bool:
    return TELUGU_START <= ord(ch) <= TELUGU_END


def is_unassigned(ch: str) -> bool:
    return unicodedata.category(ch) == "Cn"


def telugu_only(text: str) -> str:
    return "".join(ch for ch in text if is_telugu(ch))


def latin_junk_ratio(text: str) -> float:
    """Share of letters that are accented Latin (U+00C0 to U+024F) or symbols from
    8 bit legacy font encodings. Real Telugu text has almost none."""
    letters = [ch for ch in text if not ch.isspace() and not ch.isdigit()]
    if not letters:
        return 0.0
    junk = sum(1 for ch in letters if 0x00A0 <= ord(ch) <= 0x024F or 0x0080 <= ord(ch) <= 0x009F)
    return junk / len(letters)


def failure_kind(layer: str) -> str:
    """Describe how a broken text layer is broken."""
    if len(layer.strip()) == 0:
        return "no_text_layer"
    if len(telugu_only(layer)) == 0:
        return "legacy_8bit_font"
    if latin_junk_ratio(layer) > 0.02:
        return "telugu_mixed_with_junk"
    return "wrong_telugu_letters"


def suspicious_ratio(text: str) -> float:
    """Share of Telugu characters that are unassigned or archaic."""
    tel = telugu_only(text)
    if not tel:
        return 0.0
    bad = sum(1 for ch in tel if is_unassigned(ch) or ord(ch) in ARCHAIC)
    return bad / len(tel)


def bigrams(s: str) -> set[str]:
    return {s[i : i + 2] for i in range(len(s) - 1)}


def agreement(layer: str, ocr: str) -> float:
    """Jaccard similarity of Telugu character bigrams (0 = nothing shared, 1 = same)."""
    a, b = bigrams(telugu_only(layer)), bigrams(telugu_only(ocr))
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def render(page: pymupdf.Page, dpi: int = 300) -> Image.Image:
    pix = page.get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def ocr_page(page: pymupdf.Page, dpi: int = 300) -> str:
    return pytesseract.image_to_string(render(page, dpi), lang="tel+eng")


@dataclass
class PageReport:
    page: int
    layer_telugu_chars: int
    ocr_telugu_chars: int
    suspicious: float
    agreement: float
    verdict: str
    kind: str = ""


# Thresholds, chosen from the first samples and checked again in the audit.
SUSPICIOUS_LIMIT = 0.01
AGREEMENT_LIMIT = 0.5


def judge(layer: str, ocr: str | None) -> tuple[float, float, str]:
    sus = suspicious_ratio(layer)
    layer_tel = len(telugu_only(layer))
    if ocr is None:
        if layer_tel == 0:
            return sus, 0.0, "no_text_layer"
        return sus, 0.0, "broken" if sus > SUSPICIOUS_LIMIT else "unknown"
    ocr_tel = len(telugu_only(ocr))
    agr = agreement(layer, ocr)
    if ocr_tel < 20:
        verdict = "not_telugu"
    elif len(layer.strip()) == 0:
        verdict = "no_text_layer"
    elif agr < AGREEMENT_LIMIT or sus > SUSPICIOUS_LIMIT:
        verdict = "broken"
    else:
        verdict = "ok"
    return sus, agr, verdict


def check_pdf(path: str, max_pages: int | None = 2, use_ocr: bool = True) -> list[PageReport]:
    doc = pymupdf.open(path)
    reports = []
    for i, page in enumerate(doc):
        if max_pages is not None and i >= max_pages:
            break
        layer = page.get_text()
        ocr = ocr_page(page) if use_ocr else None
        sus, agr, verdict = judge(layer, ocr)
        reports.append(
            PageReport(
                page=i + 1,
                layer_telugu_chars=len(telugu_only(layer)),
                ocr_telugu_chars=len(telugu_only(ocr)) if ocr else 0,
                suspicious=round(sus, 4),
                agreement=round(agr, 4),
                verdict=verdict,
                kind=failure_kind(layer) if verdict == "broken" else "",
            )
        )
    return reports


def pdf_verdict(reports: list[PageReport]) -> str:
    verdicts = {r.verdict for r in reports}
    for v in ("broken", "no_text_layer", "ok", "unknown", "not_telugu"):
        if v in verdicts:
            return v
    return "empty"


if __name__ == "__main__":
    import json
    import sys

    for path in sys.argv[1:]:
        reps = check_pdf(path)
        print(json.dumps({"file": path, "verdict": pdf_verdict(reps), "pages": [asdict(r) for r in reps]}, ensure_ascii=False, indent=1))
