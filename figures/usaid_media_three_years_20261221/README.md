# USAID committed $378 million to media work abroad in three years, and the spending record redacts the names behind $150 million of it

![USAID money committed to media work, fiscal 2001 to 2024, named and redacted](card.png)

USAID committed $378,020,666 in fiscal years 2022 to 2024 under International Purpose 15153, "Media and free flow of information", the three largest years since 2001. For $149,649,618 of it the file prints "Redacted" in place of the partner's name. For Ukraine it does so for $72,650,000 of $76,581,118. Two of those Ukraine awards, $71.9 million, are named in other public places.

## What is here

- [The tables](tables/)
- [The sources, with addresses](sources.tsv)
- [What this does not show](LIMITS.md)
- [How to check it and draw it again](REPRODUCE.md)

## How to check it

Run in this folder, inside a full copy of the repository:

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against the manifest, counts again, draws the card again and compares. [REPRODUCE.md](REPRODUCE.md) has the rest.

Part of [usaid-spending-record](../../README.md). Amounts are commitments (obligations), not payments.
