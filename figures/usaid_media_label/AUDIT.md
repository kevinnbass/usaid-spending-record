# AUDIT: what was compared with what

Every check below is made by a script. No check by a person is claimed.

## Checks this folder repeats
1. The rebuild. `build/reproduce.py` rebuilds `record/`, `elements.tsv` and both images from `record/inputs/` and compares
   them with this folder's files (REPRODUCE.md, step 1).
   ```sh
   python3 -I -B build/reproduce.py
   ```
   ```text
   reproduce: PASS (9 record, table and elements files byte-equal; figures: figure_1.png byte-equal; figure_2.png byte-equal)
   ```
2. The source. With the downloaded file (REPRODUCE.md, step 4), `build/extract.py` reads every row once and its six
   tables must equal `record/inputs/` byte for byte.
   ```sh
   python3 -I -B build/reproduce.py --extract us_foreign_aid_complete.csv --out rebuilt_check
   ```
   ```text
   step extract.py: exit 0; extract: sha256 db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11 rows_read 3990705 wrong_field_count 0 amount_unparsed 0 rows_15153 1569
   reproduce: PASS (9 record, table and elements files byte-equal; figures: figure_1.png byte-equal; figure_2.png byte-equal)
   ```
3. The claims. `build/check_claims.py` finds every number and name of `claims.tsv` in the record rows or elements each
   claim rests on.
   ```sh
   python3 -I -B build/check_claims.py
   ```
   ```text
   claims: PASS (20 claims; 0 failing)
   ```
4. The self-test. `build/self_test.py` plants each fault below in a copy of this folder; the rebuild must report it as a
   difference (a crash is not counted) and the figure must print another number. Its list, as the script prints it:
   ```sh
   python3 -I -B build/self_test.py --list
   ```
   ```text
   P1: in record/inputs/usaid_obl_fy.tsv, all USAID-managed obligations of fiscal 2010, one billion dollars more (	17506085635 -> 	18506085635)
   P2: in record/inputs/files_award_pages.tsv, the page of the data sheet that prints award 72012118CA00001, one page later (	97	 -> 	98	)
   ```
   ```sh
   python3 -I -B build/self_test.py
   ```
   ```text
   self-test: 2 of 2 planted faults caught
   ```

## Made before this folder was written, by a script that is not in it
- A second route: a separate script read the complete file on its own (integer cents, its own parser) and recomputed
  every drawn number it can make: `check pass: rows 3990705, sha256 db909dd045e0cd4100a89bd0810d5b9aa4222c9d6a049c2261248ec56fd2ba11, label rows 1569, total cents 122900872700`.
  The figure's checker then compared every number element with that route, the elements table with the rendered pages
  both ways, and the required foot sentences: `check: 391 elements (171 numbers), 415 record rows, 0 failures`, and it
  rejected 18 of 18 planted faults, each for its own reason.
- The total of all USAID-managed obligations for fiscal years 2001 to 2025 (483174832399 dollars) equals the total of an
  earlier pass over the same file, by another script.
- The two tags: each tagged award number is the activity's Activity Project Number in the file, stands in a row of the
  catalogue (A1) and is printed on the page of D1 that `record/inputs/files_award_pages.tsv` names.
