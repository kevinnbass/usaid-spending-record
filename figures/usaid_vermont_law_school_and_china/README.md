# USAID committed $6.1 million to Vermont Law School for environmental law in China

![One large number, $6.1 million, over a line on the twelve judges](CARD.png)

**A second card, one point only:**

![USAID committed $6.1 million to Vermont Law School for Chinese environmental law](CARD__v2.png)

[That card in words](ALT__v2.txt). Draw it again: `python build/bigcard.py build/card_v2.json CARD__v2.png`.

In fiscal years 2006 to 2012 USAID committed $6,100,000 to Vermont Law School under the country China. The activity is called "Partnership for Environmental Law in China".

The school's newsletter of fall 2012 tells of a four-week study tour in the summer for "12 senior judges from across China" and three instructors of China's National Judges College. For the first two weeks they had classes in Vermont. Then they met judges and agencies in New York, Washington and San Francisco.

| Fiscal year | Committed |
| --- | ---: |
| 2006 | $1,800,000 |
| 2008 | $300,000 |
| 2009 | $1,000,000 |
| 2010 | $725,000 |
| 2011 | $1,275,000 |
| 2012 | $1,000,000 |

- **The tables behind the card:**
  - [by_year.tsv](tables/by_year.tsv): the sums by year
  - [words.tsv](tables/words.tsv): the words quoted here
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
  - Vermont Law School, U.S.-China Partnership for Environmental Law, newsletter of fall 2012, page 1: https://www.vermontlaw.edu/sites/default/files/Assets/us-asia-partnerships/newsletters/newsletter-fall-2012.pdf
- **What it does not show:** which grant the study tour came from. The newsletter does not say. See [LIMITS.md](LIMITS.md).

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
