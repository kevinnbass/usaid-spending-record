# One of every five dollars USAID committed was committed in September, the last month of the government's budget year

![Twelve columns in the order of the budget year, October to September. September, in color, is more than twice as high as any other. Below it a cut from the inspector general's paper with the words "25-30 percent in September" marked](CARD.png)

The government's budget year begins on October 1 and ends on September 30. In fiscal years 2001 to 2025 USAID committed $483.2 billion. **In the lowest count 20.1% of it was committed in September. In the full count it is 25.5%.** An even share would be 8.3%, one month in twelve.

In 18 of USAID's last 20 years, fiscal 2006 to 2025, no month had more.

**A second card, September alone, year by year:**

![USAID committed over $3 billion every September, 14 years running. Fourteen bars, fiscal 2011 to 2024, from $3.3 billion in 2013 to $8.4 billion in 2024](CARD__v2.png)

[That card in words](ALT__v2.txt) · [the numbers by year](tables/by_year.tsv) · [the numbers by month](tables/by_month_and_year.tsv). The least of the 14 is fiscal 2013 with $3,259.9 million, the most is fiscal 2024 with $8,439.9 million. July 2024 was the next largest month of that year, with $7,191.6 million. The source is the same file of ForeignAssistance.gov, as built on September 2, 2026 (S1 in [sources.tsv](sources.tsv)).

**All 25 years, month by month:**

| Month | Committed, lowest count | Committed, full count | Paid out, lowest count | Paid out, full count |
| --- | ---: | ---: | ---: | ---: |
| October | 3.4% | 3.4% | 6.9% | 7.0% |
| November | 5.2% | 5.4% | 7.6% | 8.1% |
| December | 7.3% | 7.5% | 7.7% | 7.9% |
| January | 4.3% | 4.5% | 5.7% | 5.9% |
| February | 4.7% | 5.0% | 6.6% | 7.0% |
| March | 6.6% | 6.9% | 7.8% | 8.2% |
| April | 4.4% | 4.6% | 5.7% | 5.9% |
| May | 5.9% | 6.1% | 7.4% | 7.7% |
| June | 7.7% | 7.9% | 7.0% | 7.2% |
| July | 8.4% | 9.0% | 8.0% | 8.6% |
| August | 8.7% | 9.0% | 7.8% | 8.2% |
| September | 20.1% | 25.5% | 8.8% | 12.9% |
| No date | 4.0% | 5.2% | 4.2% | 5.4% |

Every share is a share of all 25 years. The lowest count leaves out everything from fiscal 2002 to 2005, because the dates of those years are in doubt, but it keeps their money in the whole. So its shares add up to less than 100%.

- **The tables:** [by month](tables/by_month.tsv), [by year](tables/by_year.tsv), [every month of every year](tables/by_month_and_year.tsv), [in dollars of constant value](tables/constant_dollars.tsv), [September 2024 by category](tables/september_2024_by_category.tsv), [the words quoted here](tables/words.tsv).
- **The source:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026, and a paper of USAID's own inspector general. Addresses and hashes are in [sources.tsv](sources.tsv).
- **What it does not show:** that money committed in September was spent worse than other money. See [LIMITS.md](LIMITS.md).

## USAID's inspector general saw it too

"However, historically much of the obligation activity occurred in the last quarter of the fiscal year, with 25-30 percent in September." That is from page 4 of [a memorandum of March 2, 2021](https://oig.usaid.gov/sites/default/files/2021-03/Lessons%20from%20USAIDs%20FY%202019%20Budget%20Process.pdf). "Obligation" is what this page calls committed. The same paper gives the reasons:

- **Congress is late.** "In FY 2018, appropriations came 174 days after the fiscal year began. In FY 2019, this occurred 138 days after the fiscal year began." (page 3)
- **Most of the money is good for two years.** "USAID has 2 years from the beginning of the fiscal year to obligate the bulk of its congressionally appropriated funding before it expires" (page 2)
- **Almost nothing was lost.** "In FY 2019, USAID reported that less than $400,000 expired." Over the three years before it was "approximately 0.02 percent" (page 4)

## Year by year

| Fiscal year | Committed in September | Share of the year | Month with the most |
| --- | ---: | ---: | --- |
| 2006 | $3,186.8 million | 30.8% | September |
| 2007 | $4,022.3 million | 34.2% | September |
| 2008 | $4,717.2 million | 34.1% | September |
| 2009 | $5,061.2 million | 30.9% | September |
| 2010 | $5,747.3 million | 32.8% | September |
| 2011 | $4,764.5 million | 29.9% | September |
| 2012 | $4,248.2 million | 23.2% | September |
| 2013 | $3,259.9 million | 18.8% | September |
| 2014 | $5,101.2 million | 28.6% | September |
| 2015 | $4,288.3 million | 22.1% | September |
| 2016 | $5,135.3 million | 26.5% | September |
| 2017 | $4,853.9 million | 23.6% | September |
| 2018 | $3,913.9 million | 19.5% | September |
| 2019 | $4,817.0 million | 22.7% | September |
| 2020 | $5,308.5 million | 20.3% | September |
| 2021 | $6,479.3 million | 21.8% | September |
| 2022 | $6,139.3 million | 14.8% | August |
| 2023 | $7,753.9 million | 18.3% | September |
| 2024 | $8,439.9 million | 23.8% | September |
| 2025 | -$36.8 million | -0.2% | December |

No September of these 20 years was larger than that of 2024, in the dollars of each year and in dollars of constant value. In September 2025 more was taken back than newly committed. The State Department had written on July 1, 2025: "As of July 1, USAID will officially cease to implement foreign assistance."

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the government's file (about 4 million rows, a minute or two):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
```

`extract.py` prints the hash of the file it read and says whether the tables are the same. A later build can give slightly different numbers.

## Who read it

The money was counted by programs. The inspector general's paper was read by Claude, an AI model.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from page 4 of the inspector general's paper, https://oig.usaid.gov/sites/default/files/2021-03/Lessons%20from%20USAIDs%20FY%202019%20Budget%20Process.pdf . The sentence begins in the middle of a line, so the card shows it in two pieces at one scale, nothing set anew. The color under the words is ours. The hash of the paper and the place of the cut are in `page/CUT.json`. The columns come from `tables/by_month.tsv`, column `lowest_count_share_of_all_25_years_pct`.

The second card is drawn from `tables/by_year.tsv` and `tables/by_month_and_year.tsv`:

```sh
python3 -IB build/card_v2/draw.py OUT.png
python3 -IB build/card_v2/draw.py --check
```

The first line writes the picture to `OUT.png`. The second counts every number on that card and in the text under it again, draws the card and compares it with `CARD__v2.png`. Its last line is `card v2: PASS`.
