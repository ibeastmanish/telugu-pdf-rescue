# Other Indian languages: first automatic check

Same test as the Telugu detector (`python -m rescue.multiscript LANG URL...`): OCR page 1 with Tesseract for that language and compare letter pairs with the PDF's hidden text. Under 0.5 = clearly broken; 0.5 to 0.8 = borderline; 0.8 or more = OK. No hidden text in the script at all = broken.

**Limits:** links found by one web search, page 1 only, no healthy controls for these scripts yet, and not checked by native readers. Treat as a lead, not a result.

| Language | Verdict | Agreement | PDF |
|---|---|---|---|
| Kannada | BROKEN | 0.288 | https://www.newsonair.gov.in/wp-content/uploads/2024/12/bang-18.pdf |
| Kannada | BROKEN | 0.325 | https://newsonair.gov.in/wp-content/uploads/2026/05/1840kna.pdf |
| Kannada | BROKEN | 0.298 | https://www.newsonair.gov.in/wp-content/uploads/2025/12/bang-ext-1840-5.pdf |
| Kannada | BROKEN | 0.299 | https://www.newsonair.gov.in/wp-content/uploads/2024/09/KANN1840.pdf |
| Kannada | BROKEN | 0.0 | https://www.newsonair.gov.in/wp-content/uploads/2025/09/kan-0705-7.pdf |
| Kannada | BROKEN | 0.066 | https://newsonair.gov.in/wp-content/uploads/2026/06/bang-text-1840.pdf |
| Tamil | BROKEN | 0.282 | https://www.newsonair.gov.in/wp-content/uploads/2025/01/puducherry.pdf |
| Tamil | BORDERLINE | 0.799 | https://www.newsonair.gov.in/wp-content/uploads/2025/12/tamil1830.pdf |
| Tamil | OK | 0.827 | https://www.newsonair.gov.in/wp-content/uploads/2025/11/tamilnn.pdf |
| Tamil | BROKEN | 0.142 | https://newsonair.gov.in/wp-content/uploads/2025/12/TAMIL1240.pdf |
| Tamil | BROKEN | 0.333 | https://www.newsonair.gov.in/wp-content/uploads/2026/04/puddu1810.pdf |
| Tamil | BORDERLINE | 0.774 | https://newsonair.gov.in/wp-content/uploads/2025/12/tamiii.pdf |
| Malayalam | BROKEN | 0.0 | https://www.newsonair.gov.in/wp-content/uploads/2025/07/malay-nsd-6.pdf |
| Malayalam | BROKEN | 0.0 | https://www.newsonair.gov.in/wp-content/uploads/2025/11/malayalam1250-5.pdf |
| Malayalam | BORDERLINE | 0.69 | https://www.newsonair.gov.in/wp-content/uploads/2025/07/tpuram-1230-11.pdf |
| Malayalam | BROKEN | 0.286 | https://newsonair.gov.in/wp-content/uploads/2025/12/malayalam1250-3.pdf |
| Malayalam | BROKEN | 0.469 | https://newsonair.gov.in/wp-content/uploads/2026/04/Malayalam-7.pdf |
| Malayalam | BROKEN | 0.0 | https://www.newsonair.gov.in/wp-content/uploads/2025/11/Mal1925-2.pdf |

Totals: {'BROKEN': 14, 'BORDERLINE': 3, 'OK': 1}
