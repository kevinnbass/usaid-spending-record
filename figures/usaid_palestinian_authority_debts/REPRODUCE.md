# The rules behind the card

- $1.5 billion: sum of committed, 13 rows in tables/by_year.tsv. Exactly $1,535,000,000.
- $1,198 million: sum of committed, 5 rows in tables/by_year.tsv, where period is "to the Authority's account". Exactly $1,198,000,000.
- $245 million: sum of committed, 3 rows in tables/by_year.tsv, where period is "straight to its creditors". Exactly $245,000,000.
- $92 million: sum of committed, 5 rows in tables/by_year.tsv, where period is "hospital bills". Exactly $92,000,000.
- $1.5 billion: account plus creditors plus hospitals. Exactly $1,535,000,000.
- 2008: the first year of fiscal_year in tables/by_year.tsv.
- 2025: the last year of fiscal_year in tables/by_year.tsv.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
