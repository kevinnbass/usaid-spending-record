# USAID's $483.2 billion by the government's own categories, fiscal 2001 to 2025: health is the largest

![image 1](figure.png)

![image 2](figure_2.png)

USAID's obligations of fiscal years 2001 to 2025, $483.2 billion, by the government's own US Categories (Health is the largest, $140.8 billion). In fiscal 2023, $16.1 billion was filed under one sector, Macroeconomic Foundation for Growth, against $9.4 billion under Humanitarian Assistance.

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
