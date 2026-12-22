# Reproduce

Run from this folder, `figures/usaid_media_three_years_20261221/`, inside a full copy of the repository.

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

`build/redraw.py` checks every file against `MANIFEST.sha256`, reads the government's rows in `../usaid_media_label/record/inputs/rows_15153.csv` (sha256 95172f87914199ab602479819db0dd9de66b2d98cf3b0c51c929c9594bb38897), counts them again, draws the card again and compares. Its last line is `redraw: PASS`. Add `--out NEW_FOLDER` to keep the new files. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the tables and `ALT.txt` must still be the same, the picture may differ by a few pixels.

To start from the government's own 3.75 GB file, follow step 4 of `../usaid_media_label/REPRODUCE.md`, which rebuilds those rows.

## The rules

- A row counts when Managing Agency Acronym is USAID, Transaction Type Name is Obligations and International Purpose Code is 15153. Its amount is Current Dollar Amount. Negative rows are subtracted.
- A dollar is redacted when the Implementing Partner Name of its row ends in "Redacted", the record's own word. No row has an empty partner field.
- The year is Fiscal Year as printed. The place is Country Name as printed. In `tables/places_2022_2024.tsv` Zimbabwe shows more redacted than committed, because money was taken back from named partners there.
- $378,020,666 is the sum of fiscal 2022, 2023 and 2024, and $149,649,618 is its redacted part. For Ukraine it is $72,650,000 of $76,581,118, 94.9%, which the card gives as 95 cents of every dollar.

## The files

- `card.png`, the card, and `ALT.txt`, the same in words with every bar's two amounts.
- `card.json`, every line of the card with its place on the picture.
- `tables/years.tsv`, one row a fiscal year. `tables/places_2022_2024.tsv`, one row a place for the three years. Tab-separated, nothing quoted.
- `sources.tsv`, every source with its address, date and sha256. A cell that holds a quotation mark is quoted, as in the other folders.
- `build/`, the program and the two typefaces with their licences. `LIMITS.md`, what the card does not show.
