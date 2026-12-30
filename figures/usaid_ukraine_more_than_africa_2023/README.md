# USAID committed more money for Ukraine in fiscal 2023 than for all of Africa

![USAID's money for Ukraine and for Africa, fiscal year 2023](CARD.png)

In fiscal year 2023 USAID committed $16.43 billion for Ukraine and $11.77 billion for all the countries and regions of Africa together. Ukraine had 38.7% of the $42.45 billion USAID committed that year, its largest year. $14.40 billion of it is one activity, "Macroeconomic Support", with the World Bank Group as the partner. 2023 is the only year from 2001 to 2025 in which Ukraine is ahead.

- **The tables behind the card:** [the comparison](tables/comparison.tsv), [every year](tables/by_year.tsv), [Africa by country](tables/africa_2023.tsv), [Ukraine by activity](tables/ukraine_2023.tsv), [what is filed under "World"](tables/world_2023.tsv), [every country and year](tables/countries_by_year.tsv) and [the other numbers on this page](tables/summary.tsv).
- **The source:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026. Its address and hash are in [sources.tsv](sources.tsv).
- **What it does not show:** where the $5.46 billion filed under "World" was used. Some of it was for Africa. If every dollar of it had gone to Africa, Africa would be ahead by 5%. See [LIMITS.md](LIMITS.md).

## Ukraine in 2023 beside Afghanistan from 2001 to 2010

![USAID committed 16.4 billion dollars for Ukraine in 2023 and 10.5 billion dollars for Afghanistan from 2001 to 2010](CARD_UKRAINE_AND_AFGHANISTAN.png)

For Ukraine it was $16.4 billion in fiscal 2023 alone, for Afghanistan $10.5 billion in the ten years from 2001 to 2010. In other ten years Afghanistan had more: $16.7 billion from 2008 to 2017. Every country and every year: [countries_by_year.tsv](tables/countries_by_year.tsv).

## Committed and paid out

| Fiscal 2023 | Ukraine | Africa | Times | Filed under "World" | Africa with all of "World" |
| --- | ---: | ---: | ---: | ---: | ---: |
| Committed | $16.43 billion | $11.77 billion | 1.40 | $5.46 billion | $17.23 billion |
| Paid out | $16.02 billion | $12.15 billion | 1.32 | $6.06 billion | $18.21 billion |

$2.03 billion of the money committed under "World" is filed as "Direct Administrative Costs". Without it, Africa with all the rest of "World" has $15.20 billion, less than Ukraine.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the government's own file (3.75 GB):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
python3 -IB build/count.py --check
```

`tables/source_file.tsv` then shows the file's sha256 and row count. The site can put a newer build at the same address, and the numbers can then differ.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
