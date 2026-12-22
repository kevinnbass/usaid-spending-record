# Reproduce

Run from this folder, `figures/usaid_american_partners_20261221/`, inside a full copy of the repository.

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
python3 -IB build/redraw.py
```

`build/count.py` makes the two tables from `../usaid_largest_partners/record/partners_all.tsv` (sha256 a7e73e52f7c08e71731b24e22ea4ec8c14ea82be7c5d1b909c2c24f914d9a157) and compares them. Its last line is `count: PASS`. `build/redraw.py` checks every file against `MANIFEST.sha256`, counts the same list again with its own rules, holds the sums against `tables/parts.tsv`, draws the card again and compares. Its last line is `redraw: PASS`. Add `--out NEW_FOLDER` to keep the new files. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow `ALT.txt` must still be the same, the picture may differ by a few pixels.

To start from the government's own 3.75 GB file, follow step 2 of `../usaid_largest_partners/REPRODUCE.md`.

## The rules

- The home of a partner is the file's own label, its Implementing Partner Sub-category. A label that ends in "- United States" is American, one that ends in "- Non United States" is foreign.
- "American charities, universities, churches" on the card is every American label except companies ("Enterprises") and the government's offices ("Government").
- "Every foreign partner" is every foreign label, foreign church groups with $1.09 billion among them.
- "UN, World Bank, other multilateral bodies" is the category "Multilateral". "International charities and networks" is what is left: "NGO - International", public and private partnerships, and networks.
- Each sum is rounded by itself, from the exact sum.

## The files

- `card.png`, the card. `ALT.txt`, the same in words. `card.json`, every line with its place on the picture.
- `tables/parts.tsv`, every label with its sum. `tables/largest.tsv`, the 15 largest named partners of each part. Tab-separated, nothing quoted.
- `sources.tsv`, `LIMITS.md` (what the card does not show), `README.md` (the count in words), `build/` (the programs and the two typefaces with their licences).
