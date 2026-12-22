# The rules behind the card

- $24.0 billion: sum of committed, 1 row in tables/companies.tsv, where partner_as_the_ledger_prints_it is "Enterprise - United States Redacted". Exactly $23,997,359,840.
- $10.4 billion: sum of committed, 1 row in tables/companies.tsv, where partner_as_the_ledger_prints_it is "Chemonics International, Inc.". Exactly $10,389,533,197.
- 2.3: redacted divided by named. Exactly 2.3098.
- $21.9 billion: sum of paid_out, 1 row in tables/companies.tsv, where partner_as_the_ledger_prints_it is "Enterprise - United States Redacted". Exactly $21,924,823,967.
- $10.0 billion: sum of paid_out, 1 row in tables/companies.tsv, where partner_as_the_ledger_prints_it is "Chemonics International, Inc.". Exactly $9,999,626,710.
- $24.0 billion: largest of committed, 10 rows in tables/companies.tsv. Exactly $23,997,359,840.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
