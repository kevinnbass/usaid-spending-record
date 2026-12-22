# The 40 largest organizations on both the USAID and Gates Foundation lists hold 90.4% of USAID's money to the group

![image 1](ranked_roster_1.png)

![image 2](ranked_roster_2.png)

The 40 organisations on both lists with the most USAID obligations hold 90.4% of the $177.30 billion; for 23 of them the government's largest category is Health, for 13 Humanitarian Assistance. The other 807 are one row.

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
