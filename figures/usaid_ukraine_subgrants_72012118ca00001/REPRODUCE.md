# Reproduce the agreement figure

Run the commands from the directory containing this file. The default build reads local files, uses no live services and writes no output files. The [sources](sources.tsv) include public addresses for reference. Everything needed for the figure is here, including the full saved search pages containing the matches, the two PDFs, the fonts and the drawing instructions.

## One command

The reference build used Linux, Python 3.14.4, Pillow 12.1.1, FreeType 2.14.2 with WOFF2 support, RAQM 0.10.4, zlib 1.3.1 and Poppler 26.01.0. The Poppler programs `pdftotext` and `pdftoppm` must be on the command path. [requirements.txt](build/requirements.txt) lists the Python package. Different libraries can alter the source crops, glyphs or PNG encoding. The byte comparison allows no tolerance.

~~~sh
python3 -I -B build/reproduce.py
~~~

The expected output is

~~~text
Reported IDs 129 | USD 31,145,780.54 | 2018-12-15 to 2023-09-11
2022 IDs | calendar 5 | federal fiscal 10 | in both 3
Claims 14 | drawing elements 160 | distinct squares 129
Controls detected 25 selection faults and 20 table or figure faults.
Card SHA-256 0b82a15d72f4f008a8412171c60b6abcb01c7e6f973283ed36ecaa138a886674
Reproduction passed. 17 files match byte for byte.
~~~

To keep rebuilt copies, use the following commands. The script creates missing members, leaves identical files alone and stops on a conflicting file. It writes `SHA256SUMS` last. Run the same command after an interruption between files. If a file was truncated, preserve that directory and use the alternative output name `rebuild`.

~~~sh
set -e
python3 -I -B build/reproduce.py rebuilt
(cd rebuilt && sha256sum --quiet -c SHA256SUMS)
~~~

## Check only the records

The commands below require Python and `pdftotext`. They can run without Pillow, the system font renderer or `pdftoppm`. The first command verifies the saved bytes and prints nothing on success. The next two end with `Claims and sources match.` and `Controls passed.` respectively.

~~~sh
set -e
sha256sum --quiet -c MANIFEST.sha256
python3 -I -B build/check_claims.py
python3 -I -B build/self_test.py
~~~

## Rebuild the selection

1. The [source catalog](sources.tsv) names the [award](record/inputs/award.json), its public address, the [activity sheet](record/inputs/publication-022.pdf) and the [NORC review](record/inputs/publication-018.pdf). It also identifies every search response by year, page, saved size and SHA-256. The [award receipt](record/inputs/award.meta.json) has the retrieval timestamp. Search dates and PDF dates use the saved copies’ UTC modification dates. Each PDF row also lists official capture times in UTC.
2. The saved search used the USAspending `spending_by_award` POST endpoint. It selected `subawards`, the Agency for International Development as the top-tier awarding agency and assistance award type codes 02 through 11. The date filters ran October 1 through September 30 for each fiscal year from 2008 through 2027. The December 8, 2026 snapshot covers only part of FY2027. Requests used up to 100 results per page in descending Sub-Award Amount order, with the preceding page’s last record ID and sort value. The files are the responses saved as JSON after parsing. A new search can return different records, formatting or page boundaries.
3. The [ZIP](record/inputs/search.zip) contains `keys.tsv` with all 47,297 results in page order and 71 complete matching response pages named `FYyyyy/pNNNN.json`. In `keys.tsv`, `generated_unique_award_id`, `fain` and `internal_id` are **prime** keys. They reproduce the result fields `prime_award_generated_internal_id`, `Prime Award ID` and `prime_award_internal_id`. An empty field stands for an absent value. The individual subgrant ID is a separate field. The three required values are `ASST_NON_72012118CA00001_072`, `72012118CA00001` and `83275635`. The program checks the indexed page sequence and compares each available body with its size, hash, result count and projected keys.
4. Only the 71 pages with matches need their full bodies for the rebuild. For a comparison with all 484 bodies, if the exact original files are available under a directory named `saved_pages` beside this figure folder, run `python3 -I -B build/check_claims.py --pages ../saved_pages`. That directory must contain `FYyyyy/pNNNN.json` files. The command checks all bodies against the catalog and repeats the same selection. It makes no requests.
5. Each selected report must have type `sub-grant`, the prime recipient’s entity identifier and an unambiguous Sub-Award ID. Each Sub-Award Date must fall in the fiscal year of its query. Repeated IDs and conflicting agreement keys stop the rebuild. The [full selected reports](record/inputs/reports.jsonl) retain every returned field, with floating-point tokens represented as strings for decimal calculations. The one-based `result` counts entries in each page’s `results` array.
6. The [subgrant table](record/subgrants.tsv) follows Sub-Award Date then Sub-Award ID. The two `location_country_code` fields come from `Sub-Recipient Location` and `Sub-Award Primary Place of Performance`. The [window table](record/windows.tsv) uses inclusive endpoints. The first three rows partition the union of calendar 2022 and federal FY2022. The later rows overlap. Adding the seven rows would count the same ID more than once.
7. The [sheet extract](record/inputs/sheet.tsv) and [review passages](record/review.tsv) are compared with their original PDF text layers using layout order and normalized whitespace. The short program name omits the sheet’s parenthesized classification. The review’s contract header identifies the review. The activity sheet supplies the program’s agreement number. See [LIMITS.md](LIMITS.md) before comparing the review’s count with any date window.

## Rebuild the image

The [renderer](build/card.py) takes the recalculated reports and fresh PDF crops. At 720 dpi the rectangles in left, top, width, height order are `517, 1898, 1575, 123` on page 96 and `517, 1898, 480, 123` on page 97. The original color crops are [the field label](record/inputs/sheet-p96.png) and [the value](record/inputs/sheet-p97.png). The renderer converts their luminance to the paper and ink colors and scales each by 1.25 with Lanczos filtering. The rule below each crop preserves the original letters and the comma after Internews.

The full [card](card.png) is 3000 × 3640 pixels. [1200](card-1200.png), [430](card-430.png) and [390](card-390.png) pixel copies use the same composition. [ALT.txt](ALT.txt) describes the full card. In [elements.tsv](elements.tsv) the coordinates refer to the full-size image with right and bottom edges excluded. The [label table](record/labels.tsv) includes the underline space in each crop’s bounding box. Each [square](marks.tsv) has its own one-based position, left and top edges, side length, record, source page and result.

## File and table conventions

All tables are UTF-8, with a header and tab separators. Read them with CSV quoting, doubled double quotes and no backslash escapes. Row references count data rows from one. `record_ids` in the element table and `rests_on` in [claims.tsv](claims.tsv) point to the `id` column of [record/record.tsv](record/record.tsv). Multiple values use a spaced vertical bar. A square’s identifier there matches its position with an S prefix and three digits. The record’s source row gives the line in the selected reports. The page and result locate the original.

| File | Role |
|---|---|
| [build/record.py](build/record.py) | Award keys, amounts, country fields and table encoding |
| [build/sources.py](build/sources.py) | Saved-page comparisons, document passages and crops |
| [build/evidence.py](build/evidence.py) | Subgrants, windows, record values, claims and elements |
| [build/card.py](build/card.py) | Drawing, labels, marks, image description and previews |
| [build/check_claims.py](build/check_claims.py) | Source, date, claim and drawing checks |
| [build/self_test.py](build/self_test.py) | Deliberate omissions and changes in memory |
| [build/reproduce.py](build/reproduce.py) | End-to-end rebuild, pixel checks and optional saved output |
| [fonts/inter.woff2](fonts/inter.woff2) and [fonts/newsreader.woff2](fonts/newsreader.woff2) | Variable fonts under the SIL Open Font License 1.1, with the [Inter](fonts/inter-license.txt) and [Newsreader](fonts/newsreader-license.txt) license texts |
| [MANIFEST.sha256](MANIFEST.sha256) | SHA-256 of every other distributed file in this folder |
| [README.md](README.md), [AUDIT.md](AUDIT.md) and [LIMITS.md](LIMITS.md) | Finding, comparisons, open questions and scope |
