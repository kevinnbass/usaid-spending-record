# REPRODUCE: USAID's largest implementing partners, fiscal years 2001 to 2025

Directions to rebuild this figure. Run every command from this folder (`figures/usaid_largest_partners/`); `python3` is the interpreter with
the packages of `build/requirements.txt` (`build/pass.py` and `build/compute.py` need the standard library only).

## The build these bytes were made with
Python 3.14.4 with matplotlib 3.11.1 and pillow 12.3.0 (`build/requirements.txt`); the Inter font, version 4.001, installed
where matplotlib finds it; Linux. On that build every file was rebuilt byte for byte. `build/reproduce.py --draw` sets
MPLCONFIGDIR to a folder inside its output. With another matplotlib or another copy of the font, text can move by a pixel:
then an image may fail the comparison, and what must still hold is `record/` (step 2) and `elements.tsv` (step 1) byte for
byte.

## 1. Draw both images from the record
```sh
python3 -I -B build/reproduce.py --draw --out rebuilt
```
It draws both images and `elements.tsv` from `record/` with `build/build.py` into `rebuilt/draw/`, and requires
`elements.tsv` byte for byte and each image equal to `figure_1.png` and `figure_2.png` byte for byte or pixel for pixel.
It prints, among its lines:
```text
figure_1.png: byte-equal
figure_2.png: byte-equal
REPRODUCE: PASS
```

## 2. Rebuild the record from the government's file
Download source S1 (address in `sources.tsv`) and save it, or a link to it, in this folder as `us_foreign_aid_complete.csv`.
```sh
sha256sum us_foreign_aid_complete.csv
python3 -I -B build/reproduce.py --csv us_foreign_aid_complete.csv --out rebuilt_from_file
```
It checks the file's sha256 against `sources.tsv`, runs `build/pass.py` (one pass over every row: USAID-managed
obligations, fiscal years 2001 to 2025, summed by partner and US Category, and by partner and activity) into
`rebuilt_from_file/pass/`, then `build/compute.py` (the ranking, the groups set apart, every drawn number) into
`rebuilt_from_file/record/`, and compares each file with `record/` byte for byte. Among the lines printed:
```text
db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11  us_foreign_aid_complete.csv
rows_read 3990705 wrong_field_count 0 amount_unparsed 0 bytes 3753448682 sha256 db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11 partner_cat_keys 9029 partner_act_keys 146385
S1 sha256 equal to sources.tsv
record/: 6 files compared byte for byte, 0 differ
REPRODUCE: PASS
```

## 3. Check the claims
```sh
python3 -I -B build/check_claims.py
```
Every number and quotation in `claims.tsv` must stand in the record rows it names or on the figure. Its last line:
```text
CLAIMS: PASS (14 claims, 0 failures)
```

## 4. Show that the rebuild can fail
```sh
python3 -I -B build/self_test.py
```
Each planted fault changes one number in a copy of `record/`; the drawing of step 1 must report it and the figure must
print another number (AUDIT.md lists them). Its last line:
```text
self-test: 2 of 2 planted faults caught
```

## The rules
USAID-managed obligations: rows whose Managing Agency Acronym is USAID and Transaction Type Name Obligations, fiscal years
2001 to 2025, Current Dollar Amount summed exactly. Partners are ranked by Implementing Partner ID with the name the file
prints for it. Set apart and never ranked: ids whose sub-category is "Government - United States"; labels that end in
"Redacted"; labels that name no partner (`record/LABELS_NOT_BODIES.tsv` gives each id and why).

## Sources
Every source, with its public address, the date it was saved and its sha256, is a row of `sources.tsv`.

## Tables
Each table of this folder is one of these, stated once here:
- **Plain tab-separated text** (one row per line, cells split at every tab, nothing quoted; a cell may begin with a quotation mark, which is part of the cell): `claims.tsv`, `elements.tsv`, `record/LABELS_NOT_BODIES.tsv`, `record/partners_all.tsv`, `record/record.tsv`, `record/withheld_labels.tsv`, `sources.tsv`

## Every file in this folder
| file | what it is | named in |
|---|---|---|
| `AUDIT.md` | what was compared with what, and which checks this folder repeats |  |
| `LIMITS.md` | what the tables show, the limits printed on the figure, what the figure does not show |  |
| `MANIFEST.sha256` | the sha256 of every other file of this folder (`sha256sum -c MANIFEST.sha256`) |  |
| `REPRODUCE.md` | these directions |  |
| `build/build.py` | step 1: draws both images and writes elements.tsv from record/ | `build/compute.py`, `build/reproduce.py` |
| `build/check_claims.py` | checks claims.tsv against the record and the elements |  |
| `build/compute.py` | step 2: computes record/ from the pass | `build/reproduce.py` |
| `build/pass.py` | step 2: one pass over the downloaded file | `build/compute.py`, `build/reproduce.py` |
| `build/reproduce.py` | steps 1 and 2: runs the build scripts and compares | `build/self_test.py` |
| `build/requirements.txt` | the interpreter, libraries and font of the build | `build/reproduce.py` |
| `build/self_test.py` | plants faults in a copy of this folder and requires the rebuild to report each (its list: `--list`) |  |
| `claims.tsv` | every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims") | `build/check_claims.py` |
| `elements.tsv` | every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1 | `build/build.py`, `build/check_claims.py`, `build/reproduce.py`, `build/self_test.py` |
| `figure_1.png` | image 1 of the figure | `build/reproduce.py` |
| `figure_2.png` | image 2 of the figure | `build/build.py`, `build/reproduce.py` |
| `record/LABELS_NOT_BODIES.tsv` | every id set apart and why | `build/build.py`, `build/compute.py` |
| `record/MERGE_CANDIDATES.md` | ids that may be one body, not merged, with the rank each group would hold | `build/compute.py` |
| `record/data.json` | what build/build.py draws (bars and their splits) | `build/build.py`, `build/compute.py` |
| `record/partners_all.tsv` | every Implementing Partner ID of the universe: its group, rank, category, obligations and their split by US Category | `build/compute.py` |
| `record/record.tsv` | every number, name and label drawn, one row each (id, value, display, what, source, script line) | `build/build.py`, `build/check_claims.py`, `build/compute.py`, `build/self_test.py` |
| `record/withheld_labels.tsv` | the labels the file prints in place of a name, ranked by dollars | `build/compute.py` |
| `sources.tsv` | every source: what it is, its public address, the date saved, its sha256 | `build/compute.py`, `build/reproduce.py` |
