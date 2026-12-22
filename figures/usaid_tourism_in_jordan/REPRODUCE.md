# The rules behind the card

- $113 million: sum of committed, 8 rows in tables/activities.tsv. Exactly $112,663,932.
- $102 million: sum of paid_out, 8 rows in tables/activities.tsv. Exactly $101,912,805.
- 8: rows in tables/activities.tsv. Exactly 8.
- 2005: the first year of first_year in tables/activities.tsv.
- 2025: the last year of last_year in tables/activities.tsv.
- $99.7 million: sum of committed, 6 rows in tables/activities.tsv, where partner is "Chemonics International, Inc.". Exactly $99,663,932.
- $13.0 million: all less ch. Exactly $13,000,000.
- 88%: ch as a part of all. Exactly 88.4613.
- $9.0 million: sum of committed, 1 row in tables/activities.tsv, where activity is "Green Growth Tourism Agreement". Exactly $9,000,000.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
