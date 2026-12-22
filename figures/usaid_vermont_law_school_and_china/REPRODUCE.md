# The rules behind the card

- $6.1 million: sum of committed, 6 rows in tables/by_year.tsv. Exactly $6,100,000.
- 2006: the first year of fiscal_year in tables/by_year.tsv.
- 2012: the last year of fiscal_year in tables/by_year.tsv.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
