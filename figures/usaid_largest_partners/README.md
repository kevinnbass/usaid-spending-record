# The 40 largest named partners hold 47.7% of the $483.2 billion USAID committed, fiscal 2001 to 2025

![image 1](figure_1.png)

![image 2](figure_2.png)

Every dollar obligated for activities USAID managed in fiscal years 2001 to 2025, $483.2 billion, by the partner the file names: 47.7% to the 40 largest named bodies; for 18.0% the file withholds the partner's name; the U.S. government's own agencies stand apart ($42.8 billion).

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
