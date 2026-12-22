# USAID committed $2 billion to other countries' elections, more than a quarter of it for Afghanistan

![One large number, $2 billion, over bars for the three countries with the most, Afghanistan far ahead, and a cut from the inspector general's final report with the words "to keep the facade of democracy intact" marked](CARD.png)

In fiscal years 2001 to 2025 USAID committed $2,075.2 million under the purpose "Elections" in the government's own ledger. $559.1 million of it, 26.9%, is for Afghanistan. The ledger names 95 countries and territories.

| Purpose on the ledger | Committed | Paid out |
| --- | ---: | ---: |
| Elections | $2,075.2 million | $2,056.3 million |
| Legislatures and political parties | $960.4 million | $952.6 million |

## The ten countries with the most, elections only

| Country on the ledger | Committed |
| --- | ---: |
| Afghanistan | $559.1 million |
| Sudan (former) | $127.2 million |
| Iraq | $99.6 million |
| Nigeria | $95.9 million |
| Haiti | $68.6 million |
| Ukraine | $64.2 million |
| Libya | $50.0 million |
| Pakistan | $43.0 million |
| Democratic Republic of the Congo | $39.9 million |
| Kenya | $38.0 million |

Another $137.1 million is filed under "World" or under a region.

- **The tables behind the card:** [by place](tables/by_place.tsv), [by year](tables/by_year.tsv), [Haiti and Libya by year](tables/haiti_and_libya_by_year.tsv), [Afghanistan in four periods](tables/afghanistan_by_period.tsv), [the sums](tables/sums.tsv), [the largest activities with a named partner](tables/largest_activities.tsv), [the words quoted here and where they stand](tables/words.tsv).
- **The source:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026. Addresses and hashes, with those of the reports below, are in [sources.tsv](sources.tsv).
- **What it does not show:** that USAID chose a winner anywhere, or how a vote would have gone without the money. See [LIMITS.md](LIMITS.md).

## What became of three of them

- **Afghanistan**, $559.1 million, nearly all of it committed before the last vote there, of September 28, 2019. The Special Inspector General for Afghanistan Reconstruction wrote in his office's final report of December 2025: "the elections that did take place were marred by accusations of fraud, low turnout, corruption, and voter manipulation". Of the presidential election of 2019 it says that "only an estimated 10 percent of eligible voters went to the polls", and that afterwards "Kabul hosted the spectacle of two parallel presidential inaugurations on March 9, 2020". In May 2020 the two sides signed a power-sharing agreement. In February 2021, before Kabul fell, the same office wrote in its report on the elections: "the return on the U.S. government's $620 million investment in supporting Afghan elections has been poor." That office's number is higher than the one on this page, see [LIMITS.md](LIMITS.md). On December 25, 2021 the Taliban government dissolved the election commission. "There is no need for these commissions to exist and operate", said its spokesman.
- **Haiti**, $68.6 million, $62.3 million of it by the end of fiscal 2016, before its last national election, of November 20, 2016. "Haiti has not held national elections since 2016", wrote the United Nations in October 2026. The next vote is set for July 18, 2027.
- **Libya**, $50.0 million. A national election was scheduled for December 2021 and collapsed. Town councils have been elected since, between 2024 and 2026. In August 2026 the rival parties agreed to hold a national election within 24 months.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the government's file (about 4 million rows, a minute or two):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
python3 -IB build/count.py --check
```

`extract.py` prints the hash of the file it read and says whether the rows are the same. A later build can give slightly different numbers.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from Special Inspector General for Afghanistan Reconstruction, Final Report, December 2025, page 87, https://mwi.westpoint.edu/wp-content/uploads/2026/02/sigar-final-report-1.pdf. Whole lines of page 97, rendered from the PDF at 432 dots an inch, nothing set anew. The hash of the page and the place of the cut are in `page/CUT.json`.
