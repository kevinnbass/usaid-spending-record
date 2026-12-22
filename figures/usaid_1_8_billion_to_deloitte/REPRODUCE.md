# The rules behind the card

- $1.8 billion: sum of committed, 32 rows in tables/by_sector.tsv. Exactly $1,847,835,315.
- $385 million: sum of committed, 1 row in tables/by_sector.tsv, where sector is "HIV/AIDS". Exactly $385,351,196.
- $270 million: sum of committed, 1 row in tables/by_sector.tsv, where sector is "Macroeconomic Foundation for Growth". Exactly $269,903,187.
- $262 million: sum of committed, 1 row in tables/by_sector.tsv, where sector is "Private Sector Competitiveness". Exactly $261,754,254.
- 32: rows in tables/by_sector.tsv. Exactly 32.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
