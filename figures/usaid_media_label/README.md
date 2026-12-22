# USAID committed $1.23 billion under the government's media label, fiscal 2001 to 2025

![image 1](figure_1.png)

![image 2](figure_2.png)

USAID obligated $1.23 billion in fiscal years 2001 to 2025 under International Purpose 15153, "Media and free flow of information", 0.25% of all it managed; 32.7% was obligated to two partners, and for 27.3% the file withholds the partner's name.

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
