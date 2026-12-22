# 848 organizations are on both USAID's and the Gates Foundation's lists

![USAID and the Gates Foundation: the 848 organisations on both lists, traced](trace_map.png)

USAID obligated $177.30 billion in fiscal years 2001 to 2025 to the 847 organisations drawn that are also on the Gates Foundation's list of committed grants, which commits $54.17 billion to them (the International Finance Corporation held out on both sides; 848 organisations are on both lists). Five lines hold $100.35 billion of USAID's side, 56.6%.

## What is here

- [The records](record/)
- [The sources, with addresses](sources.tsv)
- [What this does not show](LIMITS.md)
- [How to check it and draw it again](REPRODUCE.md)
- [The audit](AUDIT.md)

## How to check it

Run in this folder, inside a full copy of the repository:

```sh
python3 -I -B build/check_claims.py
```

It tests the statements in claims.tsv against the tables of this folder. [REPRODUCE.md](REPRODUCE.md) has the rest.

Part of [usaid-spending-record](../../README.md). Amounts are commitments (obligations), not payments.
