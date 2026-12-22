# The rules behind the card

- $11.2 billion: sum of family_planning_and_reproductive_health, 25 rows in tables/by_year.tsv. Exactly $11,185,774,655.
- $6.1 billion: sum of water_supply_and_sanitation, 25 rows in tables/by_year.tsv. Exactly $6,111,099,515.
- $15.0 billion: sum of family_planning_constant, 25 rows in tables/by_year.tsv. Exactly $14,964,637,331.
- $7.9 billion: sum of water_constant, 25 rows in tables/by_year.tsv. Exactly $7,933,735,051.
- 25: rows in tables/by_year.tsv. Exactly 25.
- $514.7 million: sum of family_planning_and_reproductive_health, 1 row in tables/by_year.tsv, where fiscal_year is "2024". Exactly $514,687,247.
- $446.5 million: sum of water_supply_and_sanitation, 1 row in tables/by_year.tsv, where fiscal_year is "2024". Exactly $446,539,445.
- $1.3 million: sum of water_supply_and_sanitation, 1 row in tables/by_year.tsv, where fiscal_year is "2006". Exactly $1,257,714.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
