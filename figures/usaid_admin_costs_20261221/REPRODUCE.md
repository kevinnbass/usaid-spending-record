# Reproduce

Run from this folder. It needs no other folder of the repository and no network.

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/count.py --check
python3 -IB build/redraw.py
```

`build/count.py` makes `comparison.tsv`, `by_year.tsv` and `inside.tsv` from the other tables and compares them. Its last line is `count: PASS`. `build/redraw.py` checks every file against `MANIFEST.sha256`, counts the tables again with its own rules, holds the sums against those three tables, draws the card again and compares. Its last line is `redraw: PASS`. Add `--out NEW_FOLDER` to keep the new files. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow `ALT.txt` must still be the same, the picture may differ by a few pixels.

To start from the government's own 3.75 GB file, use `build/extract.py` as the README shows.

## The rules

- Everything is obligations of USAID as the managing agency, fiscal years 2001 to 2025, by the government's U.S. sector: $483,174,832,399.
- "Direct Administrative Costs" is the sector of that name, $51,653,141,883. "Water, sanitation and basic education" is the sectors "Water Supply and Sanitation", $6,111,099,515, and "Basic Education", $13,978,536,130. Together $20,089,635,645.
- "2.6 times as much" is 2.57 before rounding. "Ahead in all 25 years" is counted in `tables/years.tsv`: in each year the administrative label is above the two others together.
- "Health, without water" is the category "Health" without "Water Supply and Sanitation". "Humanitarian aid" is the category "Humanitarian Assistance". "Everything else" is every other sector.
- "Activity name redacted" is every line of `tables/admin_activities.tsv` whose name begins "USAID redacted this field", $16,662,116,138. "USAID itself is the listed partner" is the lines among them with the partner "U.S. Government - U.S. Agency for International Development", $13,753,555,632. One more line, $400,000, has the name "[Redacted]" and is not in the sum.
- "USAID Travel and Transportation" is the one activity of that name, $886,311,360. "USAID share, new embassy compounds" is the one activity "Capital Security Cost Sharing - USAID share to construct new embassy compounds", $168,848,624. Other travel and other embassy costs stand under other names.
- Each sum is rounded by itself, from the exact sum.

## The files

- `card.png`, the card. `ALT.txt`, the same in words. `card.json`, every line with its place on the picture.
- `tables/`, the government's file summed by sector, year, purpose, partner and activity. Tab-separated, nothing quoted.
- `sources.tsv`, `LIMITS.md` (what the card does not show), `README.md` (the count in words), `build/` (the programs and the two typefaces with their licences).
