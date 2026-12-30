# A family of four's share of 25 years of USAID was $6,024.

## The card with the post, Dec. 30, 2026

![A family's share of USAID: $6,024. $641 of it was filed as overhead.](card_dec30/CARD.png)

USAID committed $483,174,832,399 from 2001 to 2025. Split evenly among everybody in America, year by year, the share of a family of four is $6,024. Of that, $641 was filed as overhead ("Direct Administrative Costs") and $251 as water, sanitation and basic education together. Overhead was larger in each of the 25 years.

- [card_dec30/EVIDENCE.tsv](card_dec30/EVIDENCE.tsv): every word and number on this card, the exact words of its source, the address and the place.
- [card_dec30/tables/by_year.tsv](card_dec30/tables/by_year.tsv): all money, overhead, water and basic education for each budget year
- [card_dec30/tables/people.tsv](card_dec30/tables/people.tsv): the people of the United States on July 1 of each year
- [card_dec30/tables/sums.tsv](card_dec30/tables/sums.tsv): the sums on the card

**What stands against it**

- Emergency relief ($1,273) and HIV/AIDS ($905) are each larger than overhead.
- The label holds all salaries of the staff, also of those who oversee projects, and $6.0 billion of it has the State Department as partner.
- Some water and some classes, as in refugee camps, are filed under emergency relief. That's why the card says "filed as".
- With higher education added, too, overhead is still larger in all 25 years.
- Committed isn't the same as paid. It is an even split, no family got this bill.

**Sources of this card**

- ForeignAssistance.gov, complete dataset, version of Sept. 2, 2026: https://foreignassistance.gov/data
- Census Bureau, population estimates: in people.tsv

**Make it again.** `draw.py` draws from the three tables and stops when a number doesn't match its sentence. `recount_shares.py` counts the government's rows again.

The earlier card of this page stays below as `CARD.png`.

![Three shares, drawn in weeks of groceries: 25 years of USAID, $6,024 or 25 weeks; the overhead in those years, $641 or 19 days; what was filed under water, $76 or two days. Below, bars for the share in each budget year, from $98 in 2001 to $504 in 2023 and $192 in 2025.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [430 px](preview430.png) · [1000 px](preview1000.png)

USAID committed $483,174,832,399 in the budget years 2001 to 2025. Each year's money divided by the number of people in America in that year, times four, adds up to **$6,023.90**. The Department of Agriculture's [Thrifty Food Plan](https://www.fns.usda.gov/sites/default/files/resource-files/CostofFoodNov2026Thrifty.pdf) puts a week of groceries for a family of four at $237.10 in November 2026, so the share would buy 25.4 weeks of them.

In 2025 dollars, the share is $7,806.83, which would buy 32.9 weeks.

**No real family got this bill.** It is an even split among everybody, children included. Some families pay far more in taxes and some far less. It is $241 a year, one week of groceries every year. Committed is not paid: by what was paid out, the share is $5,857.

## The shares

| What | Committed (two last rows: paid out; in 2025 dollars) | Share of a family of four | Weeks of groceries | Share if all is divided by the people of 2025 |
| --- | ---: | ---: | ---: | ---: |
| USAID, 2001 to 2025 | $483,174,832,399 | $6,023.90 | 25.4 | $5,654.72 |
| USAID in 2023 | $42,446,457,533 | $504.18 | 2.1 | $496.76 |
| overhead, 2001 to 2025 | $51,653,141,883 | $641.29 | 2.7 | $604.51 |
| water and sanitation, 2001 to 2025 | $6,111,099,515 | $76.28 | 0.3 | $71.52 |
| basic education, 2001 to 2025 | $13,978,536,130 | $175.18 | 0.7 | $163.59 |
| Ukraine in 2023 | $16,427,310,503 | $195.12 | 0.8 | $192.25 |
| Africa in 2023 | $11,768,005,961 | $139.78 | 0.6 | $137.72 |
| USAID in 2001 | $6,950,946,607 | $97.57 | 0.4 | $81.35 |
| USAID, paid out, 2001 to 2025 | $470,342,718,580 | $5,857.42 | 24.7 | $5,504.55 |
| USAID in 2025 dollars, 2001 to 2025 | $621,590,912,997 | $7,806.83 | 32.9 | $7,274.65 |

The rows overlap. The overhead, water, basic education and every single year are parts of the first row and don't come on top of it.

The last column is the simplest way to do it, and it gives the smallest shares, because more people live in America now than in 2001.

## The largest labels, and water

The government files USAID's money under 40 labels ([all of them](tables/labels.tsv)). "Protection, Assistance and Solutions" is its label for emergency relief, inside the category "Humanitarian Assistance".

| Rank | Label | Committed, 2001 to 2025 | Share of a family of four |
| ---: | --- | ---: | ---: |
| 1 | Protection, Assistance and Solutions | $102.81 billion | $1,273.46 |
| 2 | HIV/AIDS | $72.95 billion | $905.23 |
| 3 | Direct Administrative Costs | $51.65 billion | $641.29 |
| 18 | Water Supply and Sanitation | $6.11 billion | $76.28 |

In whole dollars: emergency relief $1,273, HIV/AIDS $905, overhead $641, water and sanitation $76.

## Every year

| Budget year | People on July 1 | USAID committed | Share of a family of four | Of it, overhead | Share in 2025 dollars |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2001 | 284,968,955 | $6,950,946,607 | $97.57 | $9.05 | $168.66 |
| 2002 | 287,625,193 | $9,265,954,626 | $128.86 | $9.38 | $219.31 |
| 2003 | 290,107,933 | $11,853,271,115 | $163.43 | $10.20 | $272.90 |
| 2004 | 292,805,298 | $12,122,266,550 | $165.60 | $12.12 | $269.93 |
| 2005 | 295,516,599 | $11,497,698,494 | $155.63 | $11.33 | $246.19 |
| 2006 | 298,379,912 | $10,356,154,932 | $138.83 | $11.49 | $212.71 |
| 2007 | 301,231,207 | $11,774,454,432 | $156.35 | $12.77 | $233.13 |
| 2008 | 304,093,966 | $13,815,564,623 | $181.73 | $14.07 | $265.46 |
| 2009 | 306,771,529 | $16,394,548,986 | $213.77 | $18.92 | $309.10 |
| 2010 | 309,378,227 | $17,506,085,635 | $226.34 | $28.32 | $324.47 |
| 2011 | 311,839,461 | $15,915,741,566 | $204.15 | $24.39 | $286.90 |
| 2012 | 314,339,099 | $18,292,093,357 | $232.77 | $28.34 | $321.29 |
| 2013 | 316,726,282 | $17,315,935,160 | $218.69 | $29.37 | $296.47 |
| 2014 | 319,257,560 | $17,822,826,461 | $223.30 | $29.65 | $297.31 |
| 2015 | 321,815,121 | $19,412,057,657 | $241.28 | $31.28 | $317.95 |
| 2016 | 324,353,340 | $19,358,094,076 | $238.73 | $30.68 | $312.09 |
| 2017 | 326,608,609 | $20,553,071,737 | $251.72 | $35.35 | $323.60 |
| 2018 | 328,529,577 | $20,065,004,469 | $244.30 | $33.56 | $307.25 |
| 2019 | 330,226,227 | $21,212,834,022 | $256.95 | $33.66 | $317.35 |
| 2020 | 331,578,104 | $26,163,065,350 | $315.62 | $34.17 | $384.75 |
| 2021 | 332,100,166 | $29,739,080,637 | $358.19 | $37.66 | $422.28 |
| 2022 | 333,996,304 | $41,512,561,634 | $497.16 | $41.08 | $547.41 |
| 2023 | 336,755,052 | $42,446,457,533 | $504.18 | $43.61 | $530.60 |
| 2024 | 340,003,797 | $35,438,525,608 | $416.92 | $45.46 | $427.90 |
| 2025 | 341,784,857 | $16,390,537,132 | $191.82 | $25.36 | $191.82 |

The budget year runs from October to September. USAID was wound down in 2025. The last column takes the file's constant dollars, which are the same as current dollars in 2025.

The water label looks like a hole in 2006, with $1,257,714 in [the table](tables/by_year.tsv) between $180 million and $91 million. Both counts have it. The sums are net of money taken back.

## Where the numbers come from

- **USAID's money:** ForeignAssistance.gov, the complete dataset as built on September 2, 2026, as counted on three other pages of this repository: [every year](https://github.com/kevinnbass/usaid-spending-record/tree/main/figures/usaid_one_dollar_in_five_in_september/), [the overhead](https://github.com/kevinnbass/usaid-spending-record/tree/main/figures/usaid_admin_costs_20261221/), [Ukraine and Africa](https://github.com/kevinnbass/usaid-spending-record/tree/main/figures/usaid_ukraine_more_than_africa_2023/). The years and the labels were compared with a second count of the same government file, on [the page on categories](https://github.com/kevinnbass/usaid-spending-record/tree/main/figures/usaid_by_category/). They agree in every year. The 2025 dollars and the ranking of the labels come from that second count. What is named after water under other labels is on [the page on water](https://github.com/kevinnbass/usaid-spending-record/tree/main/figures/usaid_water_one_cent/). The government's file itself was not downloaded again for this page.
- **People:** Census Bureau, residents on July 1: [2001 to 2009](https://www2.census.gov/programs-surveys/popest/datasets/2000-2010/intercensal/national/us-est00int-tot.csv), [2010 to 2019](https://www2.census.gov/programs-surveys/popest/tables/2010-2020/intercensal/national/nst-est2020int-pop.xlsx), [2020 to 2025](https://www2.census.gov/programs-surveys/popest/tables/2020-2025/state/totals/NST-EST2025-POP.xlsx).
- **Groceries:** the plan's "Reference Family" is a man and a woman of 20 to 50 years and two children of 6 to 8 and 9 to 11 years, with all meals and snacks made at home. The same family sets the largest food stamp benefit. It is the cheapest of the department's four food plans for this family.
- **Overhead:** the government's label is "Direct Administrative Costs". The Congressional Research Service describes administrative costs as "funds used to deliver or implement aid that do not fit the definitions of project aid or budget support/core contributions" ([R48150, page 7](https://www.everycrsreport.com/files/2024-08-08_R48150_4608454bcddc03f739fc987b581e92abb55e879a.html)). On USAID's salaries, CRS: "including when those employees are working to oversee a project activity". On what contractors and charities spend, CRS: "By contrast, administrative work by USAID implementing partners is considered a project cost." So their own administration is counted as project costs and isn't in the overhead here.

## What speaks against a big reading

1. **It is spread over 25 years.** $241 a year is one week of groceries a year.
2. **Nobody pays an even share.** Taxes depend on income, and part of the budget is borrowed.
3. **Committed is not paid.** Paid out, it is $5,857 instead of $6,024.
4. **Old dollars, new groceries.** The money is in the dollars of each year, the groceries are at the price of November 2026. In 2025 dollars the share is $7,807 and not $6,024, so this makes it look smaller, not bigger. The climb from 2001 to 2023 is smaller in 2025 dollars: from $169 to $531, three times and not five.
5. **2023 was the largest of these 25 years in dollars of each year.** In 2025 dollars it was 2022. $195 of the $504 of 2023 was for Ukraine, most of it budget support through the World Bank that Congress had voted for.
6. **Overhead isn't waste.** The label holds the salaries of USAID's staff, also of those who oversee projects, and part of it went to other agencies.
7. **Emergency relief and HIV/AIDS are larger than the overhead:** $1,273 and $905 against $641.
8. **Water isn't only under the water label.** Some water, as in refugee camps, is filed under emergency relief. With every activity named after water it is about two cents of each dollar instead of one ([how much](LIMITS.md)).

## The tables

- [Every year](tables/by_year.tsv)
- [The shares](tables/sums.tsv)
- [The people](tables/people.tsv)
- [All 40 labels, ranked](tables/labels.tsv)

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt). From this directory:

```sh
python3 -IB build/count.py --check
sha256sum -c MANIFEST.sha256
```

Success ends with `count: PASS`. With the saved files, `--papers FOLDER` counts people, money, labels and price again. [Addresses and file hashes](sources.tsv).
