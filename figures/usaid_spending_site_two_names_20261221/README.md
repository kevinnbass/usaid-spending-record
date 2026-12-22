# Two USAID media awards in Ukraine, $135 million: the spending site leaves the names off, and they are Internews and Chemonics

![Two USAID awards in Ukraine: what USAspending.gov prints as the recipient, and the name](card.png)

USAspending.gov gives the recipient of a $95,125,000 award as "MISCELLANEOUS FOREIGN AWARDEES" and of a $40,147,622.70 contract as "DOMESTIC AWARDEES (UNDISCLOSED)". USAID's own "Disinformation Activity Data Sheet" prints Internews and Chemonics beside the same award numbers, and both groups had printed their names in public before. The amounts are committed, not paid.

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
