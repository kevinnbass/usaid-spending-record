# USAID committed $1.5 billion to pay the Palestinian Authority's debts

![One large number, $1.5 billion, over three bars for the three ways in which the money went](CARD.png)

In fiscal years 2008 to 2025 USAID committed $1,535,000,000 under the activity "Private Sector Debt Payments", all of it for the West Bank and Gaza.

From 2008 to 2013 it was for the Authority's own treasury account, with American approval of every payment from it. From 2015 to 2017 it was for its creditors directly. Since 2021 it is for the bills of six hospitals in East Jerusalem.

| Fiscal year | Committed | Paid out | How |
| --- | ---: | ---: | --- |
| 2008 | $150,000,000 | $150,000,000 | to the Authority's account |
| 2009 | $350,000,000 | $350,000,000 | to the Authority's account |
| 2010 | $150,000,000 | $150,000,000 | to the Authority's account |
| 2011 | $200,000,000 | $200,000,000 | to the Authority's account |
| 2013 | $348,000,000 | $348,000,000 | to the Authority's account |
| 2015 | $100,000,000 | $100,000,000 | straight to its creditors |
| 2016 | $75,000,000 | $75,000,000 | straight to its creditors |
| 2017 | $70,000,000 | $70,000,000 | straight to its creditors |
| 2021 | $10,000,000 | $0 | hospital bills |
| 2022 | $14,500,000 | $24,500,000 | hospital bills |
| 2023 | $25,500,000 | $0 | hospital bills |
| 2024 | $27,000,000 | $25,500,000 | hospital bills |
| 2025 | $15,000,000 | $27,000,000 | hospital bills |

- **The tables behind the card:**
  - [by_year.tsv](tables/by_year.tsv): the activity by fiscal year, committed and paid out, with the way it went
  - [words.tsv](tables/words.tsv): the names on the government's ledger
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
  - Congressional Research Service, U.S. Foreign Aid to the Palestinians, RS22967, July 3, 2014: https://www.everycrsreport.com/files/20140703_RS22967_b85493f25e67192545033f6d00f3a83f53062f44.pdf
  - GAO-18-612, U.S. Assistance for the West Bank and Gaza, Fiscal Years 2015 and 2016, August 2018, page 10: https://www.gao.gov/assets/gao-18-612.pdf
  - GAO-15-823, U.S. Assistance for the West Bank and Gaza for Fiscal Years 2012-2014, September 2015, page 7: https://www.gao.gov/assets/gao-15-823.pdf
  - GAO-24-106243, West Bank and Gaza Aid: USAID Generally Ensured Compliance with Anti-terrorism Policies and Addressed Instances of Noncompliance, December 2023, pages 2 and 17: https://www.gao.gov/assets/D24106243.pdf
  - GAO-26-107939, West Bank and Gaza: State Should Incorporate Leading Practices and Lessons Learned into Anti-terrorism Oversight, September 2026: https://files.gao.gov/reports/GAO-26-107939/index.html
- **What it does not show:** every creditor by name. The ledger does not give them. See [LIMITS.md](LIMITS.md).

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
