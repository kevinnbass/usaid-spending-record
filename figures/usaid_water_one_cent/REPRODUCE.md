# Reproduce

Run from this folder. It needs no other folder of the repository and no network.

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
python3 -IB build/redraw.py
```

`build/count.py` makes `ranking.tsv`, `by_year.tsv` and `summary.tsv` from the other tables and compares them. Its last line is `count: PASS`. `build/redraw.py` checks every file against `MANIFEST.sha256`, counts the tables again with its own rules, holds the sums against `ranking.tsv` and `summary.tsv`, draws the card again and compares. Its last line is `redraw: PASS`. Add `--out NEW_FOLDER` to keep the new files. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow `ALT.txt` must still be the same, the picture may differ by a few pixels.

To start from the government's own 3.75 GB file, use `build/extract.py` and `build/outside_label.py` as the [README](README.md) shows.

## The rules

- Everything is obligations of USAID as the managing agency, fiscal years 2001 to 2025, by the government's U.S. sector: $483,174,832,399 under 40 labels.
- "1 cent" is the label "Water Supply and Sanitation", $6,111,099,515, 1.26% of the whole, rounded. "99 cents" is every other label, $477,063,732,884, 98.74%, rounded.
- The bars are the 17 largest labels in cents of a dollar, each rounded by itself. The other 23 are $58,951,763,668 together, 12.2 cents. Labels stand as the government prints them, without the abbreviation "(PIOET)" at place 14. The words "humanitarian relief" on the first bar are ours.
- "Macroeconomic Support" is the one activity of that name for Ukraine in fiscal year 2023, with the World Bank Group as the partner, $14,400,000,000. It is filed under label 4, "Macroeconomic Foundation for Growth", and is inside its bar.
- "38%" is the water money whose country is Jordan, $1,604,234,209, or the West Bank and Gaza, $708,890,613. "20%" is the water money with the international purpose "Water sector policy and administrative management", $1,230,515,518. The two can overlap.
- "About 2 cents" is the label with every activity under another label whose name has a water word (water, WASH, sanitation, hygiene, wells, borehole, latrine), $9,449,624,588, 1.96%. The words are in `build/outside_label.py`, the sums by label in `tables/water_words.tsv`.

## The files

- `CARD.png`, the card. `ALT.txt`, the same in words. `card.json`, every line with its place on the picture.
- `tables/`, the government's file summed by label, year, country, purpose, partner and activity. Tab-separated, nothing quoted.
- `sources.tsv`, `LIMITS.md` (what the card does not show), `README.md` (the count in words), `build/` (the programs and the two typefaces with their licences).
