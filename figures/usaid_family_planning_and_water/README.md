# USAID committed $11.2 billion to family planning and reproductive health and $6.1 billion to water and sanitation

![Two large numbers side by side, $11.2 billion for family planning and reproductive health and $6.1 billion for water and sanitation](CARD.png)

By the ledger's own sectors, USAID committed $11,185,774,655 to "Family Planning and Reproductive Health" in fiscal years 2001 to 2025 and $6,111,099,515 to "Water Supply and Sanitation". In dollars of constant value it is $15.0 billion against $7.9 billion.

The first was larger in each of the 25 years. The closest was fiscal 2024, with $514.7 million against $446.5 million.

| Fiscal year | Family planning and reproductive health | Water and sanitation |
| --- | ---: | ---: |
| 2001 | $339,845,773 | $88,541,166 |
| 2002 | $334,097,786 | $191,120,672 |
| 2003 | $305,436,419 | $134,834,539 |
| 2004 | $275,123,485 | $164,716,590 |
| 2005 | $262,428,972 | $180,187,805 |
| 2006 | $238,825,630 | $1,257,714 |
| 2007 | $389,734,899 | $91,055,825 |
| 2008 | $429,619,779 | $113,123,073 |
| 2009 | $465,973,624 | $260,199,451 |
| 2010 | $503,359,524 | $227,991,598 |
| 2011 | $483,096,352 | $216,590,213 |
| 2012 | $638,703,096 | $299,898,669 |
| 2013 | $444,878,598 | $239,076,779 |
| 2014 | $494,599,716 | $171,950,318 |
| 2015 | $605,720,204 | $247,105,555 |
| 2016 | $563,694,270 | $306,864,822 |
| 2017 | $497,660,650 | $412,941,136 |
| 2018 | $549,855,272 | $351,689,586 |
| 2019 | $513,066,451 | $373,714,010 |
| 2020 | $497,749,218 | $307,863,945 |
| 2021 | $511,278,512 | $325,983,242 |
| 2022 | $487,931,208 | $396,093,708 |
| 2023 | $559,462,774 | $420,049,702 |
| 2024 | $514,687,247 | $446,539,445 |
| 2025 | $278,945,196 | $141,709,952 |

- **The tables behind the card:**
  - [by_year.tsv](tables/by_year.tsv): both sectors by year, also in constant dollars
  - [words.tsv](tables/words.tsv): the ledger's own names
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
  - Further Consolidated Appropriations Act, 2024, Public Law 118-47, section 7060: https://www.govinfo.gov/content/pkg/PLAW-118publ47/html/PLAW-118publ47.htm
  - KFF, the statutory requirements for American family planning aid, the Helms Amendment among them, read December 22, 2026: https://www.kff.org/global-health-policy/fact-sheet/the-u-s-government-and-international-family-planning-reproductive-health-statutory-requirements-and-policies/
- **What it does not show:** how many people either of them reached. See [LIMITS.md](LIMITS.md).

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
