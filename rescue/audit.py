"""Audit a list of Telugu PDF links and write a scorecard.

Usage: python -m rescue.audit data/urls.txt [data/controls.txt ...]
Writes results/audit.csv and results/audit.md.
"""

from __future__ import annotations

import csv
import hashlib
import re
import sys
import subprocess
from pathlib import Path

import pymupdf

from .detect import check_pdf, pdf_verdict

CACHE = Path("cache")
RESULTS = Path("results")
UA = "Mozilla/5.0 (compatible; telugu-pdf-rescue/0.1; accessibility research; +https://github.com/ibeastmanish/telugu-pdf-rescue)"


def read_urls(path: str) -> list[str]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.startswith("#")]


def fetch(url: str) -> Path | None:
    CACHE.mkdir(exist_ok=True)
    dest = CACHE / (hashlib.sha1(url.encode()).hexdigest()[:12] + ".pdf")
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    r = subprocess.run(["curl", "-sL", "-m", "90", "-A", UA, url], capture_output=True)
    if r.returncode != 0:  # network errors are recorded, not fatal
        print(f"  fetch failed: curl exit {r.returncode}", file=sys.stderr)
        return None
    data = r.stdout
    if not data.startswith(b"%PDF"):
        return None
    dest.write_bytes(data)
    return dest


def upload_month(url: str) -> str:
    m = re.search(r"/uploads/(\d{4})/(\d{2})/", url)
    return f"{m.group(1)}-{m.group(2)}" if m else ""


def fonts(path: Path) -> str:
    names = set()
    doc = pymupdf.open(path)
    for page in doc:
        for f in page.get_fonts():
            names.add(f[3].split("+")[-1])
        break
    return ";".join(sorted(names))


def audit(lists: list[str], pages: int = 1) -> list[dict]:
    rows = []
    seen: set[tuple[str, str]] = set()  # identical files linked under several URLs are checked once
    for lst in lists:
        group = Path(lst).stem
        for url in read_urls(lst):
            print(f"[{group}] {url}", file=sys.stderr)
            path = fetch(url)
            if path is None:
                rows.append({"group": group, "url": url, "uploaded": upload_month(url), "verdict": "download_failed"})
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if (group, digest) in seen:
                print("  duplicate of an earlier file, skipped", file=sys.stderr)
                continue
            seen.add((group, digest))
            try:
                reps = check_pdf(str(path), max_pages=pages)
            except Exception as e:  # damaged or encrypted files are recorded, not fatal
                print(f"  check failed: {e}", file=sys.stderr)
                rows.append({"group": group, "url": url, "uploaded": upload_month(url), "verdict": "unreadable"})
                continue
            # Report the first page that actually contains Telugu (covers are often images).
            telugu_pages = [x for x in reps if x.verdict != "not_telugu"]
            r = telugu_pages[0] if telugu_pages else (reps[0] if reps else None)
            rows.append(
                {
                    "group": group,
                    "url": url,
                    "uploaded": upload_month(url),
                    "verdict": pdf_verdict(reps),
                    "kind": r.kind if r else "",
                    "suspicious": r.suspicious if r else "",
                    "agreement": r.agreement if r else "",
                    "layer_telugu_chars": r.layer_telugu_chars if r else "",
                    "ocr_telugu_chars": r.ocr_telugu_chars if r else "",
                    "fonts": fonts(path),
                }
            )
    return rows


def write(rows: list[dict], name: str = "audit", pages: int = 1) -> None:
    RESULTS.mkdir(exist_ok=True)
    cols = ["group", "uploaded", "verdict", "kind", "suspicious", "agreement", "layer_telugu_chars", "ocr_telugu_chars", "fonts", "url"]
    with open(RESULTS / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    lines = ["# Audit scorecard", ""]
    for group in dict.fromkeys(r["group"] for r in rows):
        g = [r for r in rows if r["group"] == group]
        counts = {}
        for r in g:
            counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
        summary = ", ".join(f"{v}: {n}" for v, n in sorted(counts.items()))
        lines += [f"## {group} ({len(g)} PDFs)", "", summary, ""]
        lines += ["| Uploaded | Verdict | Kind | Suspicious | Agreement | Fonts | Link |", "|---|---|---|---|---|---|---|"]
        for r in sorted(g, key=lambda r: r["uploaded"]):
            lines.append(
                f"| {r['uploaded']} | {r['verdict']} | {r.get('kind', '')} | {r.get('suspicious', '')} | {r.get('agreement', '')} | {r.get('fonts', '')} | [pdf]({r['url']}) |"
            )
        lines.append("")
    lines += [
        "Suspicious = share of Telugu characters in the text layer that are unassigned or archaic code points.",
        "Agreement = Telugu bigram overlap between the text layer and Tesseract OCR of the same page (1.0 = identical).",
        f"Up to {pages} page(s) of each PDF are checked; the row shows the first page that contains Telugu.",
        "not_telugu = no Telugu found by OCR on the checked pages (English documents, image covers).",
    ]
    (RESULTS / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("lists", nargs="*", default=["data/urls.txt", "data/controls.txt"])
    ap.add_argument("--pages", type=int, default=1)
    ap.add_argument("--name", default="audit")
    a = ap.parse_args()
    write(audit(a.lists, a.pages), a.name, a.pages)
    print((RESULTS / f"{a.name}.md").read_text(encoding="utf-8"))
