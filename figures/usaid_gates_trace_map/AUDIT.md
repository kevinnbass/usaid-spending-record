# AUDIT: what was compared with what

Every check below is made by a script. No check by a person is claimed.

## Checks this folder repeats
1. The rebuild. `build/reproduce.py` rebuilds `record/` and `elements.tsv` from `record/inputs/` and compares them, and the
   figure, with this folder's files (REPRODUCE.md, step 1).
   ```sh
   python3 -I -B build/reproduce.py
   ```
   ```text
   reproduce: PASS (4 record and elements files byte-equal; figures: trace_map.png byte-equal)
   ```
2. The claims. `build/check_claims.py` finds every number and name of `claims.tsv` in the record rows or elements each
   claim rests on.
   ```sh
   python3 -I -B build/check_claims.py
   ```
   ```text
   claims: PASS (28 claims; 0 failing)
   ```
3. The self-test. `build/self_test.py` plants each fault below in a copy of this folder; the rebuild must report it as a
   difference (a crash is not counted) and the figure must print another number. Its list, as the script prints it:
   ```sh
   python3 -I -B build/self_test.py --list
   ```
   ```text
   P1: in record/inputs/TOTALS_checked.tsv, Health's share of the money reached for the 848, five points more (	40.2	 -> 	45.2	)
   P2: in record/inputs/TOTALS_checked.tsv, Humanitarian Assistance's share of the money reached for the 848, one point more (	28.4	 -> 	29.4	)
   ```
   ```sh
   python3 -I -B build/self_test.py
   ```
   ```text
   self-test: 2 of 2 planted faults caught
   ```

## Made before this folder was written, by a script that is not in it
- The match of the two lists: USAID's prime assistance recipients in USAspending.gov (sources U1, U2) against the grantees
  of the Gates Foundation's list (G1), by normalised name with place (country or city). Grade A is a match (the same
  normalised name and the same country or city, USAspending's own parent field, or an alias with the place agreeing);
  grade B is a candidate; grade C is listed and never counted. `record/inputs/MATCH_PAIRS.tsv` holds every pair with its
  grade and rule. A second script read 60 grade-A pairs against both lists: 0 wrong; of the grade-B pairs it read, about
  one in five was wrong, so grade B is not counted.
- The government's categories: a second script recounted, from the sources, the rows of `record/inputs/` (the
  organisations, the lines of the strip, the five largest activities of each drawn organisation, the foundation's side of
  the largest 40); the first column of each input table (`reader_verdict`) holds that recount's verdict for the row.
- The foundation's side: a script compared every amount and name on this figure and the ranked roster with the tables of
  the Gates list kept with the list's download: 244 comparisons agree; with two sums changed it found 19 differences.
- The figure's own check compared every drawn string and number with the record and the input tables and rejected each
  of its planted faults; its last lines: `plants rejected: 17 of 17; check: PASS`.
