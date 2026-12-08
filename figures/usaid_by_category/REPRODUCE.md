# REPRODUCE: USAID's money by the government's own categories, fiscal years 2001 to 2025

Directions to rebuild this figure. Run every command from this folder (`figures/usaid_by_category/`); `python3` is the interpreter with
the packages of `requirements.txt` (every script but the drawing of the images needs the standard library only).

## The build these bytes were made with
Python 3.14.4 with numpy 2.5.3, pillow 12.3.0 and playwright 1.62.0 (`requirements.txt`); Google Chrome 158.0.8127.88 at /usr/bin/google-chrome, started by Playwright; the Inter font, version 4.001, installed system-wide; Linux. On that build every file was rebuilt byte for byte. On that machine Chrome did not start when the environment variable TMPDIR named a folder with a long path; a short one, or none, worked. Without Playwright's own browsers (the environment variable PLAYWRIGHT_BROWSERS_PATH unset) `build/draw.py` uses
Google Chrome; with them it uses Playwright's Chromium, with which the images also came out byte for byte. With another
browser, font or operating system the record and `elements.tsv` must still come out byte for byte; the images may move
by some pixels, and `build/draw.py` must still report no layout fault.

## 1. Rebuild the record, the elements table and both images
```sh
python3 -I -B build/make_record.py --out rebuild_record.tsv
cmp rebuild_record.tsv record/figure_record.tsv
python3 -I -B build/draw.py --elements-only
cmp rebuild/elements.tsv elements.tsv
python3 -I -B build/draw.py
cmp rebuild/figure.png figure.png
cmp rebuild/figure_2.png figure_2.png
```
`make_record.py` reads only `record/pass/` and `record/texts.tsv`; `draw.py` reads only `record/figure_record.tsv`, writes
`rebuild/` and refuses to write an image when text boxes overlap, sit outside the page or sit on a bar. Each `cmp` prints
nothing when the files are equal. The scripts print:
```text
make_record: 516 rows -> rebuild_record.tsv
draw: 169 elements
build: figure_2 3000 x 2204, 0 layout faults
```

## 2. Check the claims
```sh
python3 -I -B build/check_claims.py
```
```text
claims: 36 claims, 51 numbers and names, 0 failures; PASS
```

## 3. Show that the rebuild can fail
```sh
python3 -I -B build/self_test.py
```
Each planted fault changes one number in a copy of `record/pass/`; the record rebuilt in step 1 must differ, and drawn
from it the figure must print another number (AUDIT.md lists them). Its last line:
```text
self-test: 2 of 2 planted faults caught
```

## 4. From the government's file to record/pass/
Download source S1 (address in `sources.tsv`) and save it, or a link to it, in this folder as `us_foreign_aid_complete.csv`.
```sh
sha256sum us_foreign_aid_complete.csv
mkdir -p out_pass out_bs
python3 -I build/pass_complete.py us_foreign_aid_complete.csv out_pass
python3 -I build/bs_pass.py us_foreign_aid_complete.csv out_bs
python3 -I build/cut_s25.py out_bs/bs_rows.tsv out_s25_rows.tsv
for f in agg_usaid_cat.tsv agg_usaid_sector25_country.tsv agg_usaid_15153.tsv agg_all_sector.tsv agg_usaid_year.tsv pass_summary.txt; do cmp out_pass/$f record/pass/$f; done
cmp out_s25_rows.tsv record/pass/s25_rows.tsv
```
Each `cmp` prints nothing when the files are equal. The scripts print:
```text
db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11  us_foreign_aid_complete.csv
rows_read 3990705 wrong_field_count 0 amount_unparsed 0 usaid_no_category 0 latest_date 2026-06-01
rows_read 3990705 bytes 3753448682 sha256 db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11 kept_rows 102503 keys 82750
cut_s25: 15944 rows
```
`pass_complete.py` also writes `out_pass/agg_all_cat.tsv`, which the figure does not use. `record/pass/source.txt` (the
file's sha256, size, server date and column count, as saved) is not written by these steps; `bs_pass.py` prints the same
sha256 and size.

## The rules
Amounts are obligations ("Obligations" transactions) in current dollars, for rows whose Managing Agency Acronym is USAID,
fiscal years 2001 to 2025; the file's US Category and US Sector labels are used as the file prints them. Each table's
header names its columns.

## Sources
Every source, with its public address, the date it was saved and its sha256, is a row of `sources.tsv`.

## Tables
Each table of this folder is one of these, stated once here:
- **Plain tab-separated text** (one row per line, cells split at every tab, nothing quoted; a cell may begin with a quotation mark, which is part of the cell): `record/pass/agg_all_sector.tsv`, `record/pass/agg_usaid_15153.tsv`, `record/pass/agg_usaid_cat.tsv`, `record/pass/agg_usaid_sector25_country.tsv`, `record/pass/agg_usaid_year.tsv`, `record/pass/s25_rows.tsv`, `record/texts.tsv`, `sources.tsv`
- **Tab-separated text with csv quoting** (a cell that holds a quotation mark, a tab or a line break is put in quotation marks and each quotation mark inside it is doubled; read with Python's csv module, delimiter tab): `claims.tsv`, `elements.tsv`, `record/figure_record.tsv`

## Every file in this folder
| file | what it is | named in |
|---|---|---|
| `AUDIT.md` | what was compared with what, and which checks this folder repeats |  |
| `LIMITS.md` | what the tables show, the limits printed on the figure, what the figure does not show |  |
| `MANIFEST.sha256` | the sha256 of every other file of this folder (`sha256sum -c MANIFEST.sha256`) |  |
| `REPRODUCE.md` | these directions |  |
| `build/bs_pass.py` | step 4: the lines of US Sector 25 and of Humanitarian Assistance, with names and descriptions | `build/cut_s25.py` |
| `build/check_claims.py` | checks claims.tsv against the record and the elements |  |
| `build/cut_s25.py` | step 4: cuts record/pass/s25_rows.tsv from what bs_pass.py writes |  |
| `build/draw.py` | step 1: writes elements.tsv and draws both images from record/figure_record.tsv | `build/self_test.py` |
| `build/make_record.py` | step 1: computes record/figure_record.tsv from record/pass/ and record/texts.tsv | `build/self_test.py` |
| `build/pass_complete.py` | step 4: one pass over the downloaded file, the tables of record/pass/ |  |
| `build/self_test.py` | plants faults in a copy of this folder and requires the rebuild to report each (its list: `--list`) |  |
| `claims.tsv` | every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims") | `build/check_claims.py` |
| `elements.tsv` | every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1 | `build/check_claims.py`, `build/draw.py`, `build/self_test.py` |
| `figure.png` | image 1 of the figure | `build/draw.py`, `build/make_record.py` |
| `figure_2.png` | image 2 of the figure | `build/draw.py`, `build/make_record.py` |
| `record/figure_record.tsv` | every number, name and sentence drawn, one row each, with its source id | `build/check_claims.py`, `build/draw.py`, `build/make_record.py`, `build/self_test.py` |
| `record/pass/agg_all_sector.tsv` | all agencies by fiscal year, US Category and US Sector | `build/make_record.py`, `build/pass_complete.py` |
| `record/pass/agg_usaid_15153.tsv` | International Purpose 15153 by fiscal year | `build/make_record.py`, `build/pass_complete.py` |
| `record/pass/agg_usaid_cat.tsv` | USAID-managed amounts by fiscal year, transaction type, US Category and US Sector | `build/make_record.py`, `build/pass_complete.py`, `build/self_test.py` |
| `record/pass/agg_usaid_sector25_country.tsv` | US Sector 25 by fiscal year and country | `build/make_record.py`, `build/pass_complete.py` |
| `record/pass/agg_usaid_year.tsv` | USAID-managed rows by fiscal year and type; written and compared in step 4, not used by the figure | `build/pass_complete.py` |
| `record/pass/pass_summary.txt` | rows read, rows with a wrong field count, amounts that do not parse, the latest transaction date | `build/make_record.py`, `build/pass_complete.py` |
| `record/pass/s25_rows.tsv` | every line of US Sector 25 with its activity, partner, place and description | `build/cut_s25.py`, `build/make_record.py`, `build/self_test.py` |
| `record/pass/source.txt` | the downloaded file's sha256, size, server date and column count | `build/make_record.py` |
| `record/texts.tsv` | the fixed sentences the figure prints, with their source ids | `build/check_claims.py`, `build/make_record.py` |
| `requirements.txt` | the interpreter and libraries of the build |  |
| `sources.tsv` | every source: what it is, its public address, the date saved, its sha256 |  |
