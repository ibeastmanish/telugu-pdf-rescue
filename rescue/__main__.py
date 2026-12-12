"""Command line: python -m rescue check|fix|audit ...

  check FILE.pdf [...]          say whether each PDF's Telugu text layer is broken
  fix FILE.pdf [--out DIR]      write a repaired PDF, txt and html
  audit LIST.txt [...]          download every link in the lists and write results/audit.md
"""

import argparse
import json
from dataclasses import asdict

from .audit import audit, write
from .detect import check_pdf, pdf_verdict
from .repair import repair_pdf


def main() -> None:
    ap = argparse.ArgumentParser(prog="rescue", description="Find and fix broken Telugu PDF text layers.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="detect broken Telugu text layers")
    c.add_argument("pdfs", nargs="+")
    c.add_argument("--pages", type=int, default=2, help="pages to check per PDF (default 2)")
    c.add_argument("--fast", action="store_true", help="skip OCR, use only the character check")

    f = sub.add_parser("fix", help="repair a PDF with OCR")
    f.add_argument("pdfs", nargs="+")
    f.add_argument("--out", default="fixed")

    a = sub.add_parser("audit", help="audit lists of PDF links")
    a.add_argument("lists", nargs="+")

    args = ap.parse_args()
    if args.cmd == "check":
        for p in args.pdfs:
            reps = check_pdf(p, max_pages=args.pages, use_ocr=not args.fast)
            print(json.dumps({"file": p, "verdict": pdf_verdict(reps), "pages": [asdict(r) for r in reps]}, ensure_ascii=False))
    elif args.cmd == "fix":
        for p in args.pdfs:
            print(json.dumps(repair_pdf(p, args.out)))
    elif args.cmd == "audit":
        write(audit(args.lists))
        print("wrote results/audit.md and results/audit.csv")


if __name__ == "__main__":
    main()
