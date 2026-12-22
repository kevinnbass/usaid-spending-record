# Reproduce

Run from this folder, `figures/usaid_spending_site_two_names_20261221/`.

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

`build/redraw.py` checks every file against `MANIFEST.sha256`, reads the two saved award pages in `record/` again, draws the card again and compares. Its last line is `redraw: PASS`. Add `--out NEW_FOLDER` to keep the new files. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow `ALT.txt` must still be the same, the picture may differ by a few pixels.

The six cuts come from USAID's sheet, which stands in the companion repository https://github.com/kevinnbass/usaid-files-data as `originals/batch1/disinformation-activity-data-sheet-b61218963f8b.pdf`. Save it, then cut them again (poppler's `pdftoppm`, version 26.01.0 here):

```sh
python3 -IB build/crops.py disinformation-activity-data-sheet-b61218963f8b.pdf NEW_FOLDER
```

`build/crops.tsv` gives the page, the box in points and the words of each cut. The mark over the number and the name was added here. The black field and the green field are the sheet's own.

## The rules

- The money is `total_obligation` of the saved award page, the words in the grey field are its `recipient.recipient_name`.
- The name is the first partner that the sheet prints beside the same award number.

## The files

- `card.png`, the card. `ALT.txt`, the same in words. `card.json`, every line with its place on the picture.
- `record/`, the two award pages as USAspending.gov's service returned them, each with the address and time of the reading.
- `tables/awards.tsv`, one row an award. `tables/foreignassistance_rows.tsv`, the 16 rows of the two awards under the media label. Tab-separated, nothing quoted.
- `sources.tsv`, every source with its address, date and sha256. A cell that holds a quotation mark is quoted.
- `build/`, the program, the six cuts and the two typefaces with their licences. `LIMITS.md`, what the card does not show.
