"""Collect PDF links from a government site (the start page plus pages it links to
on the same site, one level deep).

Usage: python -m rescue.crawl START_URL OUT.txt [--max 60]
"""

from __future__ import annotations

import argparse
import re
import urllib.parse
import subprocess

UA = "Mozilla/5.0 (compatible; telugu-pdf-rescue/0.1; accessibility research; +https://github.com/ibeastmanish/telugu-pdf-rescue)"
HREF = re.compile(r'href="([^"]+)"', re.I)


def get(url: str) -> str:
    # curl, because several government sites serve incomplete certificate chains
    # that Python's ssl module rejects but curl (system trust store) accepts.
    r = subprocess.run(["curl", "-sL", "-m", "30", "-A", UA, url], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""


def links(page_url: str, html: str) -> list[str]:
    out = []
    for h in HREF.findall(html):
        h = h.replace("\\", "/").strip()
        if h.startswith(("mailto:", "javascript:", "#")):
            continue
        out.append(urllib.parse.urljoin(page_url, h))
    return out


def crawl(start: str, max_pdfs: int) -> list[str]:
    host = urllib.parse.urlparse(start).netloc
    pdfs: list[str] = []
    seen_pages = {start}
    pages = [start]
    first = links(start, get(start))
    for u in first:
        if urllib.parse.urlparse(u).netloc == host and not u.lower().endswith(".pdf") and u not in seen_pages:
            seen_pages.add(u)
            pages.append(u)
    for p in pages:
        found = first if p == start else links(p, get(p))
        for u in found:
            if u.lower().endswith(".pdf") and urllib.parse.urlparse(u).netloc == host and u not in pdfs:
                pdfs.append(urllib.parse.quote(u, safe=":/?=&%+"))
                if len(pdfs) >= max_pdfs:
                    return pdfs
    return pdfs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("start")
    ap.add_argument("out")
    ap.add_argument("--max", type=int, default=60)
    a = ap.parse_args()
    found = crawl(a.start, a.max)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(f"# PDFs found by crawling {a.start} (one level deep, same site)\n")
        f.write("\n".join(found) + "\n")
    print(f"{len(found)} PDFs -> {a.out}")
