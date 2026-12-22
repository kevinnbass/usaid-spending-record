# The rules behind the card

- $115 million: sum of committed, 8 rows in tables/by_place.tsv. Exactly $114,897,865.
- $112 million: sum of paid_out, 8 rows in tables/by_place.tsv. Exactly $112,325,196.
- $68.8 million: sum of committed, 1 row in tables/by_place.tsv, where place is "Peru". Exactly $68,788,092.
- $14.9 million: sum of committed, 1 row in tables/by_place.tsv, where place is "El Salvador". Exactly $14,885,258.
- $14.6 million: sum of committed, 1 row in tables/by_place.tsv, where place is "Colombia". Exactly $14,628,607.
- 60%: pe as a part of all. Exactly 59.8689.
- $243,000: sum of committed, 1 row in tables/activities.tsv, where activity is "Appcacao Institutional Strengthening". Exactly $243,000.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
