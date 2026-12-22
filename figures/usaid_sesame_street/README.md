# USAID committed $80 million to Sesame Workshop, the maker of Sesame Street

![One large number, $80 million, over three bars for Bangladesh, Iraq and Egypt](CARD.png)

In fiscal years 2001 to 2025 USAID committed $79,554,316 to Sesame Workshop, the nonprofit that makes Sesame Street. The ledger shows $80,483,420 as disbursed.

The ledger names 11 countries and territories and three regions. In Bangladesh the show is called "Sisimpur".

| Place on the ledger | Committed | Paid out |
| --- | ---: | ---: |
| Bangladesh | $27,650,025 | $27,572,653 |
| Iraq | $16,031,739 | $15,820,579 |
| Egypt | $10,766,349 | $12,809,240 |
| Indonesia | $8,283,731 | $8,283,731 |
| Nigeria | $5,181,786 | $5,181,786 |
| South Africa | $3,642,410 | $3,642,410 |
| West Bank and Gaza | $2,481,565 | $2,481,565 |
| Jordan | $1,795,728 | $1,795,728 |
| India | $1,500,000 | $674,743 |
| Sub-Saharan Africa Region | $1,000,000 | $1,000,002 |
| Central and Eastern Europe Region | $482,200 | $482,200 |
| Tanzania | $444,412 | $444,412 |
| Latin America and Caribbean Region | $221,588 | $221,588 |
| Kenya | $72,783 | $72,783 |

- **The tables behind the card:**
  - [by_place.tsv](tables/by_place.tsv): the sums by place
  - [activities.tsv](tables/activities.tsv): every activity with its name on the ledger
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
- **What it does not show:** what the children learned, or whether it could have been done for less. See [LIMITS.md](LIMITS.md).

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
