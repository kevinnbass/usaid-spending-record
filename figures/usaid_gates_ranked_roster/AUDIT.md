# AUDIT: what was compared with what

Every check below is made by a script. No check by a person is claimed.

## Checks this folder repeats
1. The rebuild. `build/reproduce.py` rebuilds `record/` and `elements.tsv` from `record/inputs/` and compares them, and both
   images, with this folder's files (REPRODUCE.md, step 1).
   ```sh
   python3 -I -B build/reproduce.py
   ```
   ```text
   reproduce: PASS (4 record and elements files byte-equal; figures: ranked_roster_1.png byte-equal; ranked_roster_2.png byte-equal)
   ```
2. The claims. `build/check_claims.py` finds every number and name of `claims.tsv` in the record rows or elements each
   claim rests on.
   ```sh
   python3 -I -B build/check_claims.py
   ```
   ```text
   claims: PASS (26 claims; 0 failing)
   ```
3. The self-test. `build/self_test.py` plants each fault below in a copy of this folder; the rebuild must report it as a
   difference (a crash is not counted) and the figure must print another number. Its list, as the script prints it:
   ```sh
   python3 -I -B build/self_test.py --list
   ```
   ```text
   P1: in record/inputs/TOTALS_checked.tsv, Health's share of the money reached for the 848, five points more (	40.2	 -> 	45.2	)
   P2: in record/inputs/ACTIVITIES_TOP_checked.tsv, the obligations of the World Bank's largest activity for Ukraine, one billion dollars more (	27513754863.00	 -> 	28513754863.00	)
   ```
   ```sh
   python3 -I -B build/self_test.py
   ```
   ```text
   self-test: 2 of 2 planted faults caught
   ```

## Made before this folder was written, by a script that is not in it
- The match of the two lists and the recount of the government's categories, as for the trace map drawn from the same
  input tables: grade A pairs only are counted; the first column of each input table (`reader_verdict`) holds the
  recount's verdict for the row.
- The foundation's side: a script compared every amount and name on this figure and the trace map with the tables of the
  Gates list kept with the list's download: 244 comparisons agree; with two sums changed it found 19 differences.
- The figure's own check compared the 310 elements with the record and the input tables, the 46 named rows with both
  lists, and rejected each of its 24 planted faults.
