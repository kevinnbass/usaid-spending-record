# The rules behind the card

- $80 million: sum of committed, 14 rows in tables/by_place.tsv. Exactly $79,554,316.
- $80 million: sum of paid_out, 14 rows in tables/by_place.tsv. Exactly $80,483,420.
- $27.7 million: sum of committed, 1 row in tables/by_place.tsv, where place is "Bangladesh". Exactly $27,650,025.
- $16.0 million: sum of committed, 1 row in tables/by_place.tsv, where place is "Iraq". Exactly $16,031,739.
- $10.8 million: sum of committed, 1 row in tables/by_place.tsv, where place is "Egypt". Exactly $10,766,349.
- 11: rows in tables/by_place.tsv, where kind is "country or territory". Exactly 11.
- 2001: the first year of first_year in tables/by_place.tsv.
- 2025: the last year of last_year in tables/by_place.tsv.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
