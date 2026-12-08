# AUDIT: what was compared with what

Every check below is made by a script. No check by a person is claimed.

## Checks this folder repeats
1. Record to images. `build/make_record.py` rebuilds `record/figure_record.tsv` from `record/pass/` and `record/texts.tsv`
   alone, and `build/draw.py` redraws `elements.tsv` and both images from it; each is compared with this folder's file
   (REPRODUCE.md, step 1).
   ```sh
   python3 -I -B build/make_record.py --out rebuild_record.tsv
   cmp rebuild_record.tsv record/figure_record.tsv
   python3 -I -B build/draw.py
   cmp rebuild/elements.tsv elements.tsv
   cmp rebuild/figure.png figure.png
   cmp rebuild/figure_2.png figure_2.png
   ```
   ```text
   make_record: 516 rows -> rebuild_record.tsv
   ```
2. The source to `record/pass/`. With the downloaded file (REPRODUCE.md, step 4) the scripts in `build/` read it again and
   their tables must equal `record/pass/` byte for byte.
   ```sh
   mkdir -p out_pass out_bs
   python3 -I build/pass_complete.py us_foreign_aid_complete.csv out_pass
   python3 -I build/bs_pass.py us_foreign_aid_complete.csv out_bs
   python3 -I build/cut_s25.py out_bs/bs_rows.tsv out_s25_rows.tsv
   for f in agg_usaid_cat.tsv agg_usaid_sector25_country.tsv agg_usaid_15153.tsv agg_all_sector.tsv agg_usaid_year.tsv pass_summary.txt; do cmp out_pass/$f record/pass/$f; done
   cmp out_s25_rows.tsv record/pass/s25_rows.tsv
   ```
   ```text
   cut_s25: 15944 rows
   ```
3. The claims. `build/check_claims.py` finds every number and name of `claims.tsv` in the record or the elements.
   ```sh
   python3 -I -B build/check_claims.py
   ```
   ```text
   claims: 36 claims, 51 numbers and names, 0 failures; PASS
   ```
4. The self-test. `build/self_test.py` plants each fault below in a copy of this folder; the rebuilt record must differ
   (a crash is not counted) and, drawn from it, the figure must print another number. Its list, as the script prints it:
   ```sh
   python3 -I -B build/self_test.py --list
   ```
   ```text
   P1: in record/pass/agg_usaid_cat.tsv, fiscal 2023 obligations filed under Humanitarian Assistance, US Sector 37, one billion dollars more (	8660176617 -> 	9660176617)
   P2: in record/pass/agg_usaid_cat.tsv, fiscal 2023 obligations filed under Democracy, Human Rights, and Governance, US Sector 10, one billion dollars more (	461401442 -> 	1461401442)
   ```
   ```sh
   python3 -I -B build/self_test.py
   ```
   ```text
   self-test: 2 of 2 planted faults caught
   ```

## Made before this folder was written, by a script that is not in it
- A second pass over the source file with its own reader summed amounts in whole cents and took the file's sha256 while
  reading: the same sha256, the same totals for US Sector 25, for its Ukraine lines and for Humanitarian Assistance, the
  same fiscal 2023 pair, and the same cents for Health.
- A second route for the numbers of the subtitle and the call-outs: each was computed a second time by a separate recipe
  over the tables of `record/pass/`, and each matched.
- Text and layout: every string drawn was compared with the record row it cites, and 39 planted faults were each rejected
  for their own reason.
