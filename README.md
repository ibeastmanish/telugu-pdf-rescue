# Telugu PDF Rescue

**Find and fix Telugu government PDFs that screen readers read as the wrong words.**

**Demo video (1:32):** https://youtu.be/ihtVDzxAR8U

**Try it in your browser:** https://ibeastmanish.github.io/telugu-pdf-rescue/ (search test and read aloud test, original vs repaired, on a real AIR bulletin)

Built solo for the Blindspot Hackathon, Dec 12 to 13, 2026. Key phrase: **After the headlines.**


![The live website](docs/img/site.png)

| The real AIR bulletin (what you see) | What a screen reader gets |
|---|---|
| ![Top of a real AIR Hyderabad Telugu bulletin, 6 July 2026](docs/bulletin.png) | ఆకహవరహణి ఴైదమహఫాద్ కేందరేం |

| 18 of 18 AIR Telugu bulletins broken | Not only Telugu (first automatic check) |
|---|---|
| ![Scorecard from the demo video](docs/img/scorecard.png) | ![Kannada, Tamil and Malayalam results from the demo video](docs/img/other_languages.png) |

![Doodle explainer video frame](docs/doodle.jpg)

## Why this matters

* **About 8 crore people speak Telugu** (Census 2011). Government news and notices reach many of them as PDFs.
* **Blind and low vision readers** depend on the text layer. When it is wrong, the screen reader speaks nonsense while the page looks perfect, so nobody sighted notices.
* **It is a rights issue, not a nicety.** The Supreme Court held in 2025 that digital access is part of the right to life. Broken text layers quietly defeat that ruling for Telugu readers.
* **Search and AI break too.** Nobody can find a bulletin by searching for its words, and AI models scraped from these files learn broken Telugu.
* **Existing tools miss it.** Accessibility checkers look for a *missing* Unicode map. Here the map exists and is wrong, so these files pass.
* **A widely used version** of this tool would let publishers check a file before upload, let readers fix one they already have, and let auditors measure a whole site in minutes.

## The headline

On 30 April 2025 the Supreme Court of India ruled in *Amar Jain v. Union of India* that digital access is part of the right to life under Article 21. The petitioner, a visually impaired lawyer, pointed out that most government websites and digital services are inaccessible to blind people. It was national news.

## After the headlines

All India Radio (Prasar Bharati, a central government broadcaster) publishes its Telugu regional news bulletins as PDFs on newsonair.gov.in. They look correct on screen. But the text inside them, the text that screen readers speak, that search engines index and that you get when you copy, is wrong.

| What the page shows | What a screen reader gets |
|---|---|
| ఆకాశవాణి హైదరాబాద్ కేంద్రం | ఆకహవరహణి ఴైదమహఫాద్ కేందరేం |
| ప్రాంతీయ వార్తా విభాగం | నుహరేంతీమ రహమహా విఫాగేం |

A blind Telugu reader hears nonsense. A sighted person who searches for a news item cannot find it. Nobody notices, because the page looks fine.

## What we measured

We checked page 1 of **18 AIR Telugu bulletins** uploaded between Feb 2024 and Jul 2026 ([full scorecard](results/audit.md)).

| Result | PDFs |
|---|---|
| **Broken text layer** | **18 of 18** |
| of which uploaded after the 30 Apr 2025 ruling | 14 |
| Controls (Telugu Wikipedia PDFs) wrongly flagged | 0 of 3 |

The 18 broken files fail in three different ways:

| Kind | Fonts | What copying gives you | Files |
|---|---|---|---|
| Wrong Telugu letters | Gautami (from Word) | `ఆకహవరహణి ఴైదమహఫాద్`: real Telugu letters, wrong ones | 7 |
| Telugu mixed with junk | unnamed subset fonts F1 to F6 | `ఆĥాశĺాణ ľÁêదĸాబ` | 10 |
| Old pre Unicode font | Priyaanka, Deepika | `Äø±X¯yêDÏ $»j·Tyê`, no Telugu at all | 1 |

**Is it everywhere? State government sites ([state scorecard](results/state_audit.md)).** I crawled two state sites one level deep, removed duplicate files, and checked up to 3 pages of each PDF.

| Source | Unique PDFs | Contain Telugu | Broken | OK |
|---|---|---|---|---|
| Telangana SCERT (scert.telangana.gov.in) | 18 | 1 | 0 | 1 |
| AP Non Resident Telugu Society (apnrts.ap.gov.in, mostly its Telugu online magazine) | 20 | 16 | 3 old pre Unicode font (Vivek), plus 1 scanned page with no text at all | 12 |

So the picture is mixed. Newer AP magazine issues use Unicode Telugu fonts (Anek Telugu, Ramabhadra) and work. Older ones do not. Most Telangana SCERT PDFs we found were English. The worst case we found is AIR, where every bulletin we checked is broken. This also shows the detector does not simply flag everything: it passed 13 of the 17 state Telugu PDFs.

**Repair quality (human spot check):** on one repaired bulletin, a native Telugu reader compared the first 10 lines (60 words) with the printed page and found **4 wrong words, about 93% correct**. In the original text layer, only 3 of the first 60 Telugu words were real words. See [results/human_check.md](results/human_check.md).

## How it works

1. **Detect** (`rescue check`). Two signals:
   * a fast character check: broken mappings produce unassigned or archaic Telugu code points (ఴ, ఱ, ఩) that modern text almost never uses;
   * an OCR check: render the page, read it with Tesseract (Telugu), and compare Telugu letter pairs in the text layer with the OCR output. Healthy PDFs agree (0.93 to 0.97 on our controls); broken ones do not (0.23 to 0.49).

   The fast check alone catches only the first kind of failure. The OCR check catches all three.
2. **Repair** (`rescue fix`). OCR every page and write a new PDF with the same page images and a correct, invisible Unicode text layer, plus plain text and a simple accessible HTML file (`lang="te"`).
3. **Audit** (`rescue audit`). Download a list of links, check each one, and write a scorecard.

## Run it

Needs Python 3.10+, and Tesseract with Telugu (`brew install tesseract tesseract-lang` on macOS, `apt install tesseract-ocr tesseract-ocr-tel` on Debian or Ubuntu).

```
pip install -r requirements.txt
python -m rescue check some.pdf            # broken or ok, page by page
python -m rescue check --fast some.pdf     # character check only, no OCR
python -m rescue fix some.pdf --out fixed  # writes fixed/some.fixed.pdf, .txt, .html
python -m rescue audit data/urls.txt data/controls.txt
```

## New lead: not only Telugu

`python -m rescue.multiscript LANG URL...` runs the same agreement test for Kannada, Tamil and Malayalam. A first check of 18 AIR bulletins in those languages (links from one web search, page 1 only): **14 clearly broken, 3 borderline, 1 OK** ([results/other_languages.md](results/other_languages.md)). There are no controls for these scripts yet and no native reader has checked them, so this is a lead, not a result.

## Experimental: glyph map (no OCR)

`python -m rescue.glyphmap TRAIN_LAYER TRAIN_OCR TEST_LAYER TEST_OCR` learns which broken letter sequences line up with which correct ones in one Gautami bulletin, then applies that table to a **different** bulletin. Result on one held out AIR file (Oct 2025): Telugu letter pair agreement with OCR went from **0.496 to 0.530**, with 15 learned rules (for example `ఱహ` to `శా`, `బ` to `మ`). That is a small gain, so OCR repair stays the main method. The mapping is not a simple one to one swap (vowel signs are reordered too), which is why a table alone is not enough.

## Who else is working on this?

What I looked for and found:

* **Generic PDF accessibility checkers** (Acrobat Preflight, CommonLook) can flag a missing Unicode map. Here the map exists and is wrong, so in principle these files pass that kind of check. I have not yet tested those tools on these files.
* **W3C accessibility list, 2017:** describes the same mechanism for Burmese and Karen PDFs ("essentially useless" Unicode maps from legacy fonts). No tool came out of it for Telugu.
* **Adobe community, 2026:** a user who paid for a year of Acrobat reports Read Aloud failing on a Telugu PDF. The reply asks whether the text can be copied. No fix.
* **Indian government:** I found no guidance from MeitY or NIC on Telugu PDF text layers.

I found nobody measuring or repairing this for Telugu government PDFs. I may have missed someone, and would be glad to be corrected.

## Limits (honest)

* AIR: only page 1 of each PDF is audited. State sites: up to 3 pages, and only two sites, crawled one level deep. Many more publishers exist.
* The accuracy number comes from one page and one reader. It is a spot check, not a benchmark.
* OCR makes mistakes, especially with numbers and English words inside Telugu text (for example "13.10" became `1౨ఎ.10`).
* The real fix is upstream: publishers should export PDFs with Unicode fonts (for example Noto Sans Telugu) and test with a screen reader. This tool is a stopgap and a way to measure the problem.

## Why 24 hours was enough

The goal was small: prove the problem with evidence, build a working detector and repair tool, and leave a clear next step. Next step: audit Telangana and Andhra Pradesh state government Telugu PDFs, and send the scorecard to Prasar Bharati.

## Declarations

* **AI tools:** I used Claude Code (Anthropic, model Claude Opus 5.5) to write most of the Python code and to search for sources, working with me in a terminal. Commits it helped write carry a `Co-Authored-By: Claude` line. I chose the problem, checked the Telugu output as a native speaker, and directed the work.
* **Work before the build start:** on the morning of Dec 12, before kickoff, I checked six AIR Telugu PDFs by hand and found their text was broken. Between kickoff and the build start I collected more PDF links and sources. No code was written before 1:00 PM ET on Dec 12; this repository's history starts after it.
* **Tools used by the code:** Tesseract OCR, PyMuPDF, Pillow, pytesseract.
