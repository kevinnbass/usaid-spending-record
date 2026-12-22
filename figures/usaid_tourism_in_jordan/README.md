# USAID committed $113 million to tourism in Jordan

![One large number, $113 million, over two bars, Chemonics and all others](CARD.png)

In fiscal years 2005 to 2025 USAID committed $112,663,932 in 8 activities named for tourism in Jordan. The ledger shows $101,912,805 as disbursed.

$99,663,932 of it, 88%, was committed to one American company, Chemonics.

USAID says in a case study of 2004 that it "helped create a strategy" for Jordan with one goal: "double Jordan's tourism economy by 2010".

| Activity | Partner | Committed | Paid out |
| --- | --- | ---: | ---: |
| Building Economic Sustainability through Tourism Program | Chemonics International, Inc. | $41,792,509 | $41,272,276 |
| Jordan Tourism Development Project II | Chemonics International, Inc. | $31,501,372 | $31,501,374 |
| Siyaha Jordan Tourism Development Project | Chemonics International, Inc. | $11,315,266 | $11,315,267 |
| Economic Growth Through Sustainable Tourism Project (Siyaha) | Chemonics International, Inc. | $9,470,618 | $9,470,618 |
| Green Growth Tourism Agreement | Enterprise - Non United States Other | $9,000,000 | $0 |
| Building EconomicSustainability through Tourism project (BEST) | Chemonics International, Inc. | $4,100,000 | $4,100,000 |
| Jordan Tourism Board Activity | SEGURA Consulting LLC | $4,000,000 | $2,769,102 |
| Tourism Development Project | Chemonics International, Inc. | $1,484,167 | $1,484,168 |

- **The tables behind the card:**
  - [activities.tsv](tables/activities.tsv): the activities named for tourism in Jordan
  - [other_places.tsv](tables/other_places.tsv): the same count for every other place on the ledger
  - [words.tsv](tables/words.tsv): the words quoted here and where they stand
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
  - USAID, case study, "Jordan's Treasures Become Tourist Destinations", as kept by the University of North Texas: https://webarchive.library.unt.edu/eot2008/20080924124257/http://www.usaid.gov/stories/jordan/cs_jordan_petra.pdf
- **What it does not show:** how many visitors came because of it. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
