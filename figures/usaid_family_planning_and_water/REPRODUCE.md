# The rules behind the cards

- $11.2 billion: sum of family_planning_and_reproductive_health, 25 rows in tables/by_year.tsv. Exactly $11,185,774,655.
- $6.1 billion: sum of water_supply_and_sanitation, 25 rows in tables/by_year.tsv. Exactly $6,111,099,515.
- $15.0 billion: sum of family_planning_constant, 25 rows in tables/by_year.tsv. Exactly $14,964,637,331.
- $7.9 billion: sum of water_constant, 25 rows in tables/by_year.tsv. Exactly $7,933,735,051.
- 25: rows in tables/by_year.tsv. Exactly 25.
- $514.7 million: sum of family_planning_and_reproductive_health, 1 row in tables/by_year.tsv, where fiscal_year is "2024". Exactly $514,687,247.
- $446.5 million: sum of water_supply_and_sanitation, 1 row in tables/by_year.tsv, where fiscal_year is "2024". Exactly $446,539,445.
- $1.3 million: sum of water_supply_and_sanitation, 1 row in tables/by_year.tsv, where fiscal_year is "2006". Exactly $1,257,714.
- $1.52 billion: sum of family_planning_and_reproductive_health, 5 rows in tables/by_year.tsv, where fiscal_year from 2001 and fiscal_year up to 2005. Exactly $1,516,932,435.
- $0.76 billion: sum of water_supply_and_sanitation, 5 rows in tables/by_year.tsv, where fiscal_year from 2001 and fiscal_year up to 2005. Exactly $759,400,772.
- $2.03 billion: sum of family_planning_and_reproductive_health, 5 rows in tables/by_year.tsv, where fiscal_year from 2006 and fiscal_year up to 2010. Exactly $2,027,513,456.
- $0.69 billion: sum of water_supply_and_sanitation, 5 rows in tables/by_year.tsv, where fiscal_year from 2006 and fiscal_year up to 2010. Exactly $693,627,661.
- $2.67 billion: sum of family_planning_and_reproductive_health, 5 rows in tables/by_year.tsv, where fiscal_year from 2011 and fiscal_year up to 2015. Exactly $2,666,997,966.
- $1.17 billion: sum of water_supply_and_sanitation, 5 rows in tables/by_year.tsv, where fiscal_year from 2011 and fiscal_year up to 2015. Exactly $1,174,621,534.
- $2.62 billion: sum of family_planning_and_reproductive_health, 5 rows in tables/by_year.tsv, where fiscal_year from 2016 and fiscal_year up to 2020. Exactly $2,622,025,861.
- $1.75 billion: sum of water_supply_and_sanitation, 5 rows in tables/by_year.tsv, where fiscal_year from 2016 and fiscal_year up to 2020. Exactly $1,753,073,499.
- $2.35 billion: sum of family_planning_and_reproductive_health, 5 rows in tables/by_year.tsv, where fiscal_year from 2021 and fiscal_year up to 2025. Exactly $2,352,304,937.
- $1.73 billion: sum of water_supply_and_sanitation, 5 rows in tables/by_year.tsv, where fiscal_year from 2021 and fiscal_year up to 2025. Exactly $1,730,376,049.
- 2.3: f3 divided by w3. Exactly 2.2705.
- 1.5: f4 divided by w4. Exactly 1.4957.
- 1.4: f5 divided by w5. Exactly 1.3594.
- $2.10 billion: sum of committed_2001_to_2025, 253 rows in tables/relief_water_names.tsv. Exactly $2,104,195,314.
- 253: rows in tables/relief_water_names.tsv. Exactly 253.
- 143: rows in tables/relief_water_names.tsv, where health_food_or_shelter_in_name is "yes". Exactly 143.
- $1.34 billion: sum of committed_2016_to_2020, 253 rows in tables/relief_water_names.tsv. Exactly $1,336,145,698.
- $3.09 billion: w4 plus r4. Exactly $3,089,219,197.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, both cards and the page again and compares. `build/card_v2/SPEC.json` has the words of the second card, `build/card_v2/draw.py` draws it.
