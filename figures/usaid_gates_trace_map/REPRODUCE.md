# REPRODUCE: USAID and the Gates Foundation: the 848 organisations on both lists, traced

Directions to rebuild this figure from this folder. Run every command from this folder (`figures/usaid_gates_trace_map/`); `python3` is the
interpreter with the packages of `build/requirements.txt`.

## The build these bytes were made with
Python 3.14.4 with numpy 2.5.3, pillow 12.3.0 and playwright 1.62.0 (`build/requirements.txt`); Google Chrome 158.0.8127.88 at /usr/bin/google-chrome, started by Playwright (the environment variable CHROME names another binary); the Inter font, version 4.001, installed system-wide; Linux. On that build every file was rebuilt byte for byte. On that machine Chrome did not start when the environment variable TMPDIR named a folder with a long path; a short one, or none, worked. With another browser, font or operating system, `record/` and `elements.tsv` must still come out byte for byte; an image may differ, and `build/pixeldiff.py` accepts it when it has the same size, a mean difference of 3.0 or less per channel, 4% or fewer pixels changed by more than 48 and a correlation of 0.9995 or more at 64 x 64; the line of that image then reads `NEAR` in place of `SAME`, and the last line says `within tolerance`.

## 1. Rebuild the record, the elements table and the figure
```sh
python3 -I -B build/reproduce.py
```
It runs `build/prep.py` (the record: `rebuilt/record/record.tsv`, `rebuilt/record/nodes.json`), `build/make_matched.py`
(`rebuilt/record/matched_organisations.tsv`) and `build/build.py` (`rebuilt/figure.png`, `rebuilt/elements.tsv`), each
reading `record/inputs/` and the record rebuilt before it, then compares every file of `record/` and `elements.tsv` with
this folder's byte for byte and `rebuilt/figure.png` with `trace_map.png`. It prints, among its lines:
```text
SAME  record/record.tsv
SAME  elements.tsv
SAME  trace_map.png (byte for byte)
reproduce: PASS (4 record and elements files byte-equal; figures: trace_map.png byte-equal)
```

## 2. Check the claims
```sh
python3 -I -B build/check_claims.py
```
Every number and name in `claims.tsv` must be found in the record rows or elements its claim rests on (the rules are at
the top of the script). Its last line:
```text
claims: PASS (28 claims; 0 failing)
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

## Where the input tables come from
`record/inputs/` holds the tables the figure is drawn from. They were computed from the sources below by a match of the
two lists and a join to the government's categories, made before this folder was written by scripts that are not in it;
those computations read gigabytes and are not rerun here. The rules, so that a row can be recomputed by hand from the
sources: USAID's side is USAspending's prime obligations (award types 02 to 11, net of de-obligations) for fiscal years
2001 to 2025, summed over the recipient names and places matched to the organisation; an award number joins
ForeignAssistance.gov's lines whose Managing Agency Acronym is USAID (transaction type Obligations, "Current Dollar
Amount", fiscal years 2001 to 2025): both numbers are upper-cased and kept to letters and digits, and a line's number
matches a USAspending award number when it, or the same with "AID" put before it, is equal; the lines the file prints
under the same award number with an "M" added (money of the Department of State managed by USAID) are joined too; the
category shares are of the joined lines' obligations, by US Category; the foundation's side is the sum of "AMOUNT
COMMITTED" over the list's rows of the organisation's grantee ids.

## Sources
Every source, with its public address, the date it was saved and its sha256, is a row of `sources.tsv`.

## Tables
Each table of this folder is one of these, stated once here:
- **Plain tab-separated text** (one row per line, cells split at every tab, nothing quoted; a cell may begin with a quotation mark, which is part of the cell): `record/inputs/GATES_GRANTEES_848.tsv`, `record/inputs/TOTALS_checked.tsv`, `record/record.tsv`
- **Tab-separated text with csv quoting** (a cell that holds a quotation mark, a tab or a line break is put in quotation marks and each quotation mark inside it is doubled; read with Python's csv module, delimiter tab): `claims.tsv`, `elements.tsv`, `record/inputs/ACTIVITIES_TOP_checked.tsv`, `record/inputs/MATCH_PAIRS.tsv`, `record/inputs/ORG_CATEGORY_checked.tsv`, `record/inputs/ORG_CHECKS.tsv`, `record/matched_organisations.tsv`, `sources.tsv`

## Every file in this folder
| file | what it is | named in |
|---|---|---|
| `AUDIT.md` | what was compared with what, and which checks this folder repeats | `build/build.py`, `build/prep.py` |
| `LIMITS.md` | what the tables show, the limits printed on the figure, what the figure does not show | `build/build.py` |
| `MANIFEST.sha256` | the sha256 of every other file of this folder (`sha256sum -c MANIFEST.sha256`) |  |
| `REPRODUCE.md` | these directions | `build/build.py` |
| `build/build.py` | draws the figure and writes elements.tsv from the record | `build/prep.py`, `build/reproduce.py` |
| `build/check_claims.py` | checks claims.tsv against the record and the elements |  |
| `build/make_matched.py` | computes record/matched_organisations.tsv from record/inputs/ | `build/reproduce.py` |
| `build/pixeldiff.py` | the tolerance for an image rebuilt on another machine | `build/reproduce.py` |
| `build/prep.py` | computes record/record.tsv and record/nodes.json from record/inputs/ | `build/build.py`, `build/reproduce.py` |
| `build/reproduce.py` | step 1: runs the three build scripts into rebuilt/ and compares | `build/self_test.py` |
| `build/requirements.txt` | the interpreter, libraries, browser and font of the build |  |
| `build/self_test.py` | plants faults in a copy of this folder and requires the rebuild to report each (its list: `--list`) |  |
| `claims.tsv` | every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims") | `build/check_claims.py` |
| `elements.tsv` | every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1 | `build/build.py`, `build/check_claims.py`, `build/reproduce.py`, `build/self_test.py` |
| `record/inputs/ACTIVITIES_TOP_checked.tsv` | each drawn organisation's largest activities as the government names them | `build/prep.py` |
| `record/inputs/GATES_GRANTEES_848.tsv` | the rows of the foundation's list for the 848 organisations | `build/build.py`, `build/make_matched.py` |
| `record/inputs/MATCH_PAIRS.tsv` | every pair of names of the match, with its grade and rule | `build/make_matched.py` |
| `record/inputs/ORG_CATEGORY_checked.tsv` | each organisation: USAID's obligations, the money ForeignAssistance.gov's file reaches on the same award numbers, its split by US Category, the foundation's committed total | `build/make_matched.py`, `build/prep.py` |
| `record/inputs/ORG_CHECKS.tsv` | each organisation's check of the match against both lists | `build/make_matched.py` |
| `record/inputs/TOTALS_checked.tsv` | the lines of the strip of categories | `build/prep.py`, `build/self_test.py` |
| `record/matched_organisations.tsv` | every one of the 848 organisations on both lists: both names and places, both amounts, the match grade and rule | `build/make_matched.py` |
| `record/nodes.json` | the lines of the map as drawn (amounts, names, activities), from record/record.tsv | `build/build.py`, `build/prep.py` |
| `record/record.tsv` | every number, name and label drawn, one row each, with the input table, row and column it comes from | `build/build.py`, `build/check_claims.py`, `build/prep.py`, `build/self_test.py` |
| `sources.tsv` | every source: what it is, its public address, the date saved, its sha256 |  |
| `sources/usaspending_usaid_prime_FY2001.request.json` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2001.zip` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2002.request.json` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2002.zip` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2003.request.json` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2003.zip` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2004.request.json` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2004.zip` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2005.request.json` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2005.zip` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2006.request.json` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `sources/usaspending_usaid_prime_FY2006.zip` | USAspending files of fiscal years 2001 to 2006 (source U2), included whole with the request that made each; no script here reads them (sha256 in sources.tsv) |  |
| `trace_map.png` | the figure | `build/reproduce.py` |
