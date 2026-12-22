# About one cent of every USAID dollar was filed under water and sanitation

![USAID's money by label, with water and sanitation marked](CARD.png)

USAID committed $483.17 billion in fiscal years 2001 to 2025. The government filed $6.11 billion of it under "Water Supply and Sanitation". That is 1.26%, about one cent of every dollar, and 17th among the 40 U.S. sectors in USAID's part of the file.

- **The tables behind the card:** [all 40 labels, ranked](tables/ranking.tsv), [the share in each year](tables/by_year.tsv), [the water money by country](tables/water_countries.tsv), [by purpose](tables/water_purposes.tsv), [by partner](tables/water_partners.tsv) and [by activity](tables/water_activities.tsv), and [every number on this page](tables/summary.tsv).
- **The source:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026. Its address and hash are in [sources.tsv](sources.tsv).
- **What it does not show:** this counts one label. Water in refugee camps is filed under humanitarian relief. Counting every activity named after water, it is about 2 cents: $9.45 billion, 1.96%. See [LIMITS.md](LIMITS.md).

## Six ways to count it give the same answer

| Way of counting | Water and sanitation | All | Share |
| --- | ---: | ---: | ---: |
| U.S. sector, committed | $6.11 billion | $483.17 billion | 1.26% |
| U.S. sector, paid out | $5.73 billion | $470.34 billion | 1.22% |
| U.S. sector, committed, constant dollars | $7.93 billion | $621.59 billion | 1.28% |
| International sector, committed | $5.98 billion | $483.17 billion | 1.24% |
| International sector, paid out | $5.66 billion | $470.34 billion | 1.20% |
| International sector, committed, constant dollars | $7.80 billion | $621.59 billion | 1.25% |

In no year did the share pass 2.1%. The highest are 2002 with 2.06% and 2017 with 2.01% ([table](tables/by_year.tsv)).

## What is inside the $6.11 billion

- $1.60 billion is for Jordan and $708.9 million for the West Bank and Gaza, together 37.9%. The Democratic Republic of the Congo has $166.2 million ([table](tables/water_countries.tsv)).
- $1.23 billion, 20.1%, has the international purpose "Water sector policy and administrative management" ([table](tables/water_purposes.tsv)).

## One activity in one year

In fiscal year 2023 the activity "Macroeconomic Support" for Ukraine, with the World Bank Group as the partner, has $14.40 billion ([table](tables/ukraine_macroeconomic.tsv)). That is 2.36 times the water money of all 25 years.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To draw the card again and compare it with this one:

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

The last line is `redraw: PASS`. [REPRODUCE.md](REPRODUCE.md) has the rules behind every number on the card. To start from the government's own file (3.75 GB):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/outside_label.py
python3 -IB build/count.py --check
```

`tables/source_file.tsv` then shows the file's sha256 and row count. The site can put a newer build at the same address, and the numbers can then differ.
