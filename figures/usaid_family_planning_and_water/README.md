# USAID committed $11.2 billion to family planning and reproductive health and $6.1 billion to water and sanitation

![Two large numbers side by side, $11.2 billion for family planning and reproductive health and $6.1 billion for water and sanitation](CARD.png)

By the ledger's own sectors, USAID committed $11,185,774,655 to "Family Planning and Reproductive Health" in fiscal years 2001 to 2025 and $6,111,099,515 to "Water Supply and Sanitation". In dollars of constant value it is $15.0 billion against $7.9 billion.

The first was larger in each of the 25 years. The closest was fiscal 2024, with $514.7 million against $446.5 million.

**A second card: the same two sectors, five fiscal years at a time.**

![Ten bars. USAID's family planning and reproductive health sector is ahead of its water sector in each of five periods: 2001 to 2005 $1.52 billion against $0.76 billion, 2006 to 2010 $2.03 billion against $0.69 billion, 2011 to 2015 $2.67 billion against $1.17 billion, 2016 to 2020 $2.62 billion against $1.75 billion, 2021 to 2025 $2.35 billion against $1.73 billion](CARD__v2.png)

[That card in words](ALT__v2.txt) · [the ten sums as a table](tables/five_year_periods.tsv)

The lead has shrunk. In fiscal years 2011 to 2015 USAID committed 2.3 times as much to family planning and reproductive health as to its water sector, in 2016 to 2020 1.5 times, in 2021 to 2025 1.4 times.

Outside both sectors, $2.10 billion was committed over the 25 years to emergency relief projects with water, sanitation or hygiene in their name. There are 253 such names, and 143 of them have the word health, food or shelter, too.

**Year by year**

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

- **The tables behind the cards:**
  - [by_year.tsv](tables/by_year.tsv): both sectors by year, also in constant dollars
  - [five_year_periods.tsv](tables/five_year_periods.tsv): the ten sums of the second card
  - [relief_water_names.tsv](tables/relief_water_names.tsv): the emergency relief projects with a water word in their name
  - [words.tsv](tables/words.tsv): the ledger's own names
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
  - Further Consolidated Appropriations Act, 2024, Public Law 118-47 of March 23, 2024, sections 7058(a) and 7060(i): https://www.govinfo.gov/content/pkg/PLAW-118publ47/html/PLAW-118publ47.htm
  - The same law as printed, pages 836 and 840: https://www.govinfo.gov/content/pkg/PLAW-118publ47/pdf/PLAW-118publ47.pdf
  - KFF, the statutory requirements for American family planning aid, the Helms Amendment among them, read December 22, 2026: https://www.kff.org/global-health-policy/fact-sheet/the-u-s-government-and-international-family-planning-reproductive-health-statutory-requirements-and-policies/
- **What it does not show:** how many people either of them reached, and how much of the emergency relief money went to water. See [LIMITS.md](LIMITS.md).

## What Congress wrote for fiscal 2024

Congress sets a sum for both. One law with foreign aid money for fiscal 2024, Public Law 118-47 of March 23, 2024, says "should" for the one and "shall" for the other:

> [...] of the funds appropriated under title III of this Act, not less than $575,000,000 should be made available for family planning/reproductive health, including in areas where population growth threatens biodiversity or endangered species.

Section 7058(a), page 836 of volume 138 of the Statutes at Large.

> Of the funds appropriated by this Act, not less than $451,000,000 shall be made available for water supply and sanitation projects pursuant to section 136 of the Foreign Assistance Act of 1961, of which not less than $225,500,000 shall be for programs in sub-Saharan Africa.

Section 7060(i), page 840.

These are sums that Congress set for one year of the 25. They are not what USAID committed.

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the programs that drew the cards. The last line is `count: PASS`. It needs nothing but Python.

## Draw the cards again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, both cards and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The second card alone: `python3 -IB build/card_v2/draw.py OUT.png`. The cards were drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
