"""Experimental: learn a glyph substitution table for one broken font family.

Aligns the broken text layer of a PDF with OCR text of the same page,
counts which broken letter sequences line up with which correct ones,
and keeps substitutions seen at least MIN_COUNT times. The table can then
repair other PDFs that use the same font without running OCR.

Usage: python -m rescue.glyphmap TRAIN_LAYER TRAIN_OCR TEST_LAYER TEST_OCR
"""
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher

MIN_COUNT = 2


def bigrams(s):
    s = [c for c in s if "ఀ" <= c <= "౿"]
    return Counter(a + b for a, b in zip(s, s[1:]))


def agreement(a, b):
    x, y = bigrams(a), bigrams(b)
    return sum((x & y).values()) / max(1, sum(y.values()))


def learn(layer, ocr):
    pairs = defaultdict(Counter)
    lw, ow = layer.split(), ocr.split()
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, lw, ow, autojunk=False).get_opcodes():
        if tag != "replace" or (i2 - i1) != (j2 - j1):
            continue
        for bw, gw in zip(lw[i1:i2], ow[j1:j2]):
            for t, a1, a2, b1, b2 in SequenceMatcher(None, bw, gw, autojunk=False).get_opcodes():
                if t == "replace" and a2 - a1 <= 3:
                    pairs[bw[a1:a2]][gw[b1:b2]] += 1
    table = {}
    for bad, c in pairs.items():
        good, n = c.most_common(1)[0]
        if n >= MIN_COUNT and n / sum(c.values()) >= 0.6:
            table[bad] = good
    return table


def apply(table, text):
    keys = sorted(table, key=len, reverse=True)
    out, i = [], 0
    while i < len(text):
        for k in keys:
            if text.startswith(k, i):
                out.append(table[k]); i += len(k); break
        else:
            out.append(text[i]); i += 1
    return "".join(out)


if __name__ == "__main__":
    tl, to, xl, xo = (open(p, encoding="utf-8").read() for p in sys.argv[1:5])
    table = learn(tl, to)
    fixed = apply(table, xl)
    print(f"rules learned: {len(table)}")
    print(f"held out page, agreement with OCR before: {agreement(xl, xo):.3f}")
    print(f"held out page, agreement with OCR after:  {agreement(fixed, xo):.3f}")
    for k, v in sorted(table.items(), key=lambda kv: -len(kv[0]))[:12]:
        print(f"  {k!r} -> {v!r}")
