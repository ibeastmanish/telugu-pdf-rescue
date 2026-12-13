"""Check whether the hidden text of PDFs in other Indian scripts matches the page.

Same agreement test as the Telugu detector: render page 1, OCR it with
Tesseract for that language, and compare letter pairs from the script's
Unicode block in the text layer with the OCR output.

Usage: python -m rescue.multiscript LANG URL [URL ...]   (LANG: kan, tam, mal)
"""
import subprocess, sys, tempfile, os
from collections import Counter

BLOCKS = {"kan": (0x0C80, 0x0CFF), "tam": (0x0B80, 0x0BFF), "mal": (0x0D00, 0x0D7F), "tel": (0x0C00, 0x0C7F)}


def pairs(text, lo, hi):
    cs = [c for c in text if lo <= ord(c) <= hi]
    return Counter(a + b for a, b in zip(cs, cs[1:])), len(cs)


def check(lang, url):
    lo, hi = BLOCKS[lang]
    with tempfile.TemporaryDirectory() as d:
        pdf = os.path.join(d, "f.pdf")
        subprocess.run(["curl", "-s", "-L", "-o", pdf, url], check=True)
        layer = subprocess.run(["pdftotext", "-f", "1", "-l", "1", "-enc", "UTF-8", pdf, "-"], capture_output=True, text=True).stdout
        subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "200", "-png", pdf, os.path.join(d, "p")], check=True)
        img = [f for f in os.listdir(d) if f.startswith("p")][0]
        ocr = subprocess.run(["tesseract", os.path.join(d, img), "-", "-l", lang], capture_output=True, text=True).stdout
    lp, ln = pairs(layer, lo, hi)
    op, on = pairs(ocr, lo, hi)
    agree = sum((lp & op).values()) / max(1, sum(op.values()))
    if on < 50:
        verdict = "no_text_on_page"
    elif ln < 20:
        verdict = "broken_no_script_text"
    else:
        verdict = "ok" if agree >= 0.8 else "broken"
    return verdict, round(agree, 3), ln, on


if __name__ == "__main__":
    lang = sys.argv[1]
    print("lang,verdict,agreement,layer_chars,ocr_chars,url")
    for u in sys.argv[2:]:
        try:
            v, a, ln, on = check(lang, u)
        except Exception as e:
            v, a, ln, on = "error", 0, 0, 0
        print(f"{lang},{v},{a},{ln},{on},{u}", flush=True)
