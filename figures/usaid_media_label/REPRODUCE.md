# REPRODUCE: USAID's money under the government's media label, fiscal years 2001 to 2025

Directions to rebuild this figure from this folder. Run every command from this folder (`figures/usaid_media_label/`); `python3` is the
interpreter with the packages of `build/requirements.txt`.

## The build these bytes were made with
Python 3.14.4 with numpy 2.5.3, pillow 12.3.0 and playwright 1.62.0 (`build/requirements.txt`); Google Chrome 158.0.8127.88 at /usr/bin/google-chrome, started by Playwright (the environment variable CHROME names another binary; when PLAYWRIGHT_BROWSERS_PATH names a folder, Playwright's own Chromium is used); the Inter font, version 4.001, installed system-wide; Linux. On that build every file was rebuilt byte for byte. On that machine Chrome did not start when the environment variable TMPDIR named a folder with a long path; a short one, or none, worked. With another browser, font or operating system, `record/` and `elements.tsv` must still come out byte for byte; an image may differ, and `build/pixeldiff.py` accepts it when it has the same size, a mean difference of 3.0 or less per channel, 4% or fewer pixels changed by more than 48 and a correlation of 0.9995 or more at 64 x 64; the line of that image then reads `NEAR` in place of `SAME`, and the last line says `within tolerance`.

## 1. Rebuild the record, the tables, the elements table and both images
```sh
python3 -I -B build/reproduce.py
```
It runs `build/compute.py` (`rebuilt/record/record.tsv` and `rebuilt/record/tables/`), `build/by_year.py`
(`rebuilt/record/tables/by_year_withheld_and_two_names.tsv`) and `build/build.py` (`rebuilt/figure_1.png`,
`rebuilt/figure_2.png`, `rebuilt/elements.tsv`), all from `record/inputs/`, then compares each with this folder's file.
It prints, among its lines:
```text
step compute.py: exit 0; compute: 415 record rows; label 15153 "Media and free flow of information" 1229008727 (0.25% of USAID-managed); partners 127 named; top5 43.3%; withheld 27.3%;
SAME  record/record.tsv
SAME  elements.tsv
SAME  figure_1.png (byte for byte)
SAME  figure_2.png (byte for byte)
reproduce: PASS (9 record, table and elements files byte-equal; figures: figure_1.png byte-equal; figure_2.png byte-equal)
```

## 2. Check the claims
```sh
python3 -I -B build/check_claims.py
```
Every number and name in `claims.tsv` must be found in the record rows or elements its claim rests on (the rules are at
the top of the script). Its last line:
```text
claims: PASS (20 claims; 0 failing)
```

## 3. Show that the rebuild can fail
```sh
python3 -I -B build/self_test.py
```
Each planted fault changes one number in a copy of `record/inputs/`; the rebuild of step 1 must report it and the figure
must print another number (AUDIT.md lists them). Its last line:
```text
self-test: 2 of 2 planted faults caught
```

## 4. From the government's file
Download source F1 (address in `sources.tsv`) and save it, or a link to it, in this folder as `us_foreign_aid_complete.csv`.
```sh
sha256sum us_foreign_aid_complete.csv
python3 -I -B build/reproduce.py --extract us_foreign_aid_complete.csv --out rebuilt_from_file
```
`build/extract.py` reads all of the file's rows once and writes the six files of `record/inputs/` that come from it into
`rebuilt_from_file/record/inputs/`; each must equal this folder's byte for byte, and then the steps of 1 run on them.
`files_awards.tsv` and `files_award_pages.tsv` come from sources A1 and D1 and are not rebuilt. Among the lines printed:
```text
db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11  us_foreign_aid_complete.csv
step extract.py: exit 0; extract: sha256 db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11 rows_read 3990705 wrong_field_count 0 amount_unparsed 0 rows_15153 1569
SAME  record/inputs/rows_15153.csv
SAME  record/inputs/usaid_obl_fy.tsv
reproduce: PASS (9 record, table and elements files byte-equal; figures: figure_1.png byte-equal; figure_2.png byte-equal)
```

## The rules, so that a number can be recomputed by hand
A row is counted when Managing Agency Acronym is USAID, Transaction Type Name is Obligations, Fiscal Year is 2001 to 2025
and International Purpose Code is 15153; its amount is Current Dollar Amount, summed exactly (negative rows,
deobligations, are netted). A partner is its Implementing Partner Name as printed; a name containing "Redacted" is a name
the government withholds; a name ending "Other" (or empty) is left unnamed; a partner whose sub-category is "Government -
United States" is a U.S. government entity; these three are drawn apart and never ranked. A place is its Country Name as
printed. An activity is its Activity ID. An award number is tagged when the activity's Activity Project Number,
upper-cased and kept to letters and digits, equals an award number printed in a row of the catalogue (A1) the same way,
and the page named prints it.

## Sources
Every source, with its public address, the date it was saved and its sha256, is a row of `sources.tsv`.

## Tables
Each table of this folder is one of these, stated once here:
- **Plain tab-separated text** (one row per line, cells split at every tab, nothing quoted; a cell may begin with a quotation mark, which is part of the cell): `record/inputs/files_award_pages.tsv`, `record/inputs/files_awards.tsv`, `record/inputs/source_check.tsv`, `record/inputs/us_category_2_sector_names.tsv`, `record/inputs/usaid_obl_cat_sector.tsv`, `record/inputs/usaid_obl_fy.tsv`, `record/inputs/usaid_obl_purpose_media.tsv`, `record/tables/activities.tsv`, `record/tables/by_year_withheld_and_two_names.tsv`, `record/tables/countries.tsv`, `record/tables/drg_sectors.tsv`, `record/tables/media_labels.tsv`, `record/tables/partners.tsv`, `record/tables/years.tsv`
- **Tab-separated text with csv quoting** (a cell that holds a quotation mark, a tab or a line break is put in quotation marks and each quotation mark inside it is doubled; read with Python's csv module, delimiter tab): `claims.tsv`, `elements.tsv`, `record/record.tsv`, `sources.tsv`
- **Comma-separated text with csv quoting** (the same quoting, delimiter comma): `record/inputs/rows_15153.csv`

## Every file in this folder
| file | what it is | named in |
|---|---|---|
| `AUDIT.md` | what was compared with what, and which checks this folder repeats |  |
| `LIMITS.md` | what the tables show, the limits printed on the figure, what the figure does not show |  |
| `MANIFEST.sha256` | the sha256 of every other file of this folder (`sha256sum -c MANIFEST.sha256`) |  |
| `REPRODUCE.md` | these directions |  |
| `build/build.py` | draws both images and writes elements.tsv from the record | `build/reproduce.py` |
| `build/by_year.py` | computes record/tables/by_year_withheld_and_two_names.tsv | `build/reproduce.py` |
| `build/check_claims.py` | checks claims.tsv against the record and the elements |  |
| `build/compute.py` | computes record/record.tsv and record/tables/ from record/inputs/ | `build/reproduce.py` |
| `build/extract.py` | step 4: reads the downloaded file once and writes six tables of record/inputs/ | `build/compute.py`, `build/reproduce.py` |
| `build/pixeldiff.py` | the tolerance for an image rebuilt on another machine | `build/reproduce.py` |
| `build/reproduce.py` | steps 1 and 4: runs the build scripts and compares | `build/self_test.py` |
| `build/requirements.txt` | the interpreter, libraries, browser and font of the build |  |
| `build/self_test.py` | plants faults in a copy of this folder and requires the rebuild to report each (its list: `--list`) |  |
| `claims.tsv` | every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims") | `build/check_claims.py` |
| `elements.tsv` | every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1 | `build/build.py`, `build/check_claims.py`, `build/reproduce.py`, `build/self_test.py` |
| `figure_1.png` | image 1 of the figure | `build/build.py`, `build/reproduce.py` |
| `figure_2.png` | image 2 of the figure | `build/build.py`, `build/reproduce.py` |
| `record/inputs/files_award_pages.tsv` | for each such award number, the page of the data sheet (D1) that prints it | `build/compute.py`, `build/self_test.py` |
| `record/inputs/files_awards.tsv` | the rows of the USAID Files catalogue (A1) whose award number is an award number of this label | `build/compute.py` |
| `record/inputs/rows_15153.csv` | every row of the government file the figure counts (International Purpose 15153, USAID, obligations, fiscal 2001 to 2025) | `build/by_year.py`, `build/compute.py`, `build/extract.py`, `build/reproduce.py` |
| `record/inputs/source_check.tsv` | the downloaded file's sha256 and row counts, as extract.py read them | `build/compute.py`, `build/extract.py`, `build/reproduce.py` |
| `record/inputs/us_category_2_sector_names.tsv` | the US Sectors of Democracy, Human Rights, and Governance, as the file names them | `build/compute.py`, `build/extract.py`, `build/reproduce.py` |
| `record/inputs/usaid_obl_cat_sector.tsv` | all USAID-managed obligations by fiscal year, US Category and US Sector | `build/compute.py`, `build/extract.py`, `build/reproduce.py` |
| `record/inputs/usaid_obl_fy.tsv` | all USAID-managed obligations by fiscal year | `build/compute.py`, `build/extract.py`, `build/reproduce.py`, `build/self_test.py` |
| `record/inputs/usaid_obl_purpose_media.tsv` | obligations by fiscal year under the international purposes whose names hold media or information | `build/compute.py`, `build/extract.py`, `build/reproduce.py` |
| `record/record.tsv` | every number, name and label drawn, one row each, with its source | `build/build.py`, `build/by_year.py`, `build/check_claims.py`, `build/compute.py`, `build/reproduce.py`, `build/self_test.py` |
| `record/tables/activities.tsv` | the tables behind the ranked lists and the year panel (partners, places, activities, years, labels) | `build/compute.py` |
| `record/tables/by_year_withheld_and_two_names.tsv` | the tables behind the ranked lists and the year panel (partners, places, activities, years, labels) | `build/by_year.py`, `build/check_claims.py` |
| `record/tables/countries.tsv` | the tables behind the ranked lists and the year panel (partners, places, activities, years, labels) | `build/compute.py` |
| `record/tables/drg_sectors.tsv` | the tables behind the ranked lists and the year panel (partners, places, activities, years, labels) | `build/compute.py` |
| `record/tables/media_labels.tsv` | the tables behind the ranked lists and the year panel (partners, places, activities, years, labels) | `build/compute.py` |
| `record/tables/partners.tsv` | the tables behind the ranked lists and the year panel (partners, places, activities, years, labels) | `build/compute.py` |
| `record/tables/years.tsv` | the tables behind the ranked lists and the year panel (partners, places, activities, years, labels) | `build/compute.py` |
| `sources.tsv` | every source: what it is, its public address, the date saved, its sha256 | `build/extract.py` |
