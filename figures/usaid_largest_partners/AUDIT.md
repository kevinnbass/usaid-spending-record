# AUDIT: what was compared with what

Every check below is made by a script. No check by a person is claimed.

## Checks this folder repeats
1. The record from the source. `build/reproduce.py --csv` reads the downloaded file (REPRODUCE.md, step 2), rebuilds
   `record/` and compares it byte for byte; `build/compute.py` asserts that the five parts of the strip add to the whole.
   ```sh
   python3 -I -B build/reproduce.py --csv us_foreign_aid_complete.csv --out rebuilt_check
   ```
   ```text
   record/: 6 files compared byte for byte, 0 differ
   REPRODUCE: PASS
   ```
2. The drawing. `build/reproduce.py --draw` draws both images and `elements.tsv` from `record/` and compares them.
   ```sh
   python3 -I -B build/reproduce.py --draw --out rebuilt
   ```
   ```text
   REPRODUCE: PASS
   ```
3. The claims. `build/check_claims.py` finds every number and quotation of `claims.tsv` in the record rows it names or on
   the figure.
   ```sh
   python3 -I -B build/check_claims.py
   ```
   ```text
   CLAIMS: PASS (14 claims, 0 failures)
   ```
4. The self-test. `build/self_test.py` plants each fault below in a copy of this folder; the drawing must report it as a
   difference (a crash is not counted) and the figure must print another number. Its list, as the script prints it:
   ```sh
   python3 -I -B build/self_test.py --list
   ```
   ```text
   P1: in record/record.tsv, the share of the whole whose partner's name is withheld, as the record displays it, one point more (	18.0%	 -> 	19.0%	)
   P2: in record/record.tsv, the World Food Program's obligations as the record displays them, one billion dollars more (	$45.91B	 -> 	$46.91B	)
   ```
   ```sh
   python3 -I -B build/self_test.py
   ```
   ```text
   self-test: 2 of 2 planted faults caught
   ```

## Made before this folder was written, by a script that is not in it
- A second pass over the same file by another program (read by column name, amounts parsed into integer cents, the file
  hashed on its own) gave the same total to the cent, 483174832399.00 dollars.
- A checking script recomputed every amount, share, count, name, category and largest activity on the two images from
  that second pass and compared each with `record/record.tsv`: 0 differences; it rejected 31 faults planted one at a time,
  each for its own reason.
- Merges: in this universe every id carries one name and every name one id; ids that may be one body are listed in
  `record/MERGE_CANDIDATES.md` with the rank each group would hold.
