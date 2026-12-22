# USAID committed $115 million to cacao, most of it for Peru in old coca country

![One large number, $115 million, over three bars for Peru, El Salvador and Colombia](CARD.png)

In fiscal years 2001 to 2025 USAID committed $114,897,865 to activities with cacao, cocoa or chocolate in their names. 60% of it is for Peru.

The Peru Cacao Alliance is to "Increase licit economic opportunities for farmers and producers in former illegal coca producing areas". One small award to Peru's cacao growers, $243,000, is to help with the "International Salon del Cacao y Chocolate in Peru", to "contribute to the 2024 membership of the Salon du Chocolat in Paris, France" and to organize roundtables.

| Place on the ledger | Committed | Paid out |
| --- | ---: | ---: |
| Peru | $68,788,092 | $68,525,727 |
| El Salvador | $14,885,258 | $14,885,258 |
| Colombia | $14,628,607 | $12,347,200 |
| World | $12,379,741 | $12,379,743 |
| Indonesia | $2,766,375 | $2,766,376 |
| Latin America and Caribbean Region | $649,856 | $649,856 |
| Philippines | $500,000 | $499,999 |
| Nepal | $299,936 | $271,037 |

- **The tables behind the card:**
  - [by_place.tsv](tables/by_place.tsv): the sums by place
  - [activities.tsv](tables/activities.tsv): every activity counted here with its partner
  - [words.tsv](tables/words.tsv): the words quoted here and where they stand
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
  - USAID, Rapid Evaluation of the Peru Cocoa Alliance, January 2016: https://docs.aiddata.org/ad4/pdfs/usaid-archive/txt/PA00M1N4.txt
  - USAID, Final Performance Evaluation of Three Global Development Alliances, March 2023: https://docs.aiddata.org/ad4/pdfs/usaid-archive/txt/PA0214GP.txt
- **What it does not show:** how many farmers left coca. See [LIMITS.md](LIMITS.md).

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
