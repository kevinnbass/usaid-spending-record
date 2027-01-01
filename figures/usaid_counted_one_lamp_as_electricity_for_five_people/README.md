# USAID counted one lamp as electricity for five people

**In August 2017 USAID reported 10.6 million new electricity connections in Africa since 2013 and counted them as about 53 million people, five for each. About two thirds of the connections were solar lanterns: "a single light and mobile phone charging".**

![The passage of USAID's report with the yellow on: approximately 53 million people (each household has five people on average) have access to electricity. Below: USAID counted 10.6 million connections as 53 million people, five on average](CARD.png)

[The cards in words](ALT.txt) · [What this page does not show](LIMITS.md) · [Every quotation with its page](tables/quotations.tsv) · [Sources](sources.tsv)

## The count, step by step

| Step | Number | Where |
|---|---:|---|
| Homes and businesses connected "to power solutions" | 10.6 million | [USAID's report](https://web.archive.org/web/20180905093719/https://www.usaid.gov/sites/default/files/documents/1860/PA_FINAL_508c.PDF), pages 4 and 6 |
| People in a household, on average | 5 | the same, pages 4 and 6 |
| People with "access to electricity": 10.6 million times 5 | 53 million | the same, pages 4 and 6 |
| Share of solar lanterns, by USAID | about two thirds | the same, page 6 |
| Share of solar lanterns, by its inspector general | 8.3 million, 78 percent | [the audit of March 7, 2019](https://oig.usaid.gov/sites/default/files/2019-03/4-698-19-001-P.pdf), page 11 |

The program is Power Africa. Twelve U.S. agencies took part in it, and USAID was the lead agency (audit, page 4).

## Four years, four ways of counting

![Four bars, the running total of connections by year: 2014 5,584,000, 2015 5,000,000, 2016 3,500,000, 2017 10,600,000, each with its own way of counting](CARD_2.png)

| Year | Connections reported, running total | How they were counted, in the audit's words |
|---|---:|---|
| 2014 | 5,584,000 | 1 megawatt = 2,000 connections |
| 2015 | 5,000,000 | Inferred calculation based on the average number of households that could be served by new on-grid megawatts financially closed and projected connections from off-grid solutions |
| 2016 | 3,500,000 | Counting projected connections from off-grid projects and partners |
| 2017 | 10,600,000 | Counting actual connections from on-grid and off-grid projects and partners |

This is the whole of table 2 on page 11 of the audit ([as a table](tables/connections_by_year.tsv)). Its note says: "the fluctuation in reporting is a result of the changes in methodology."

## What speaks against it

- **A lamp is a lot when there was no light.** USAID's report calls it "a critical first step" for many households. In its answer to the auditors USAID wrote that lanterns are "life-changing, first-level access" (audit, page 22).
- **A scale of the World Bank and the United Nations counts it, too.** A lantern is Tier 1 on it. Tier 0 is no access, Tier 5 is full service (audit, page 22).
- **USAID printed the share of lanterns and the five people itself**, on page 6 of the same report. It added that larger systems "are required to provide people with the power they need to run major appliances and create businesses".
- **The count of 2017 was the first of actual connections.** The three before it were projections or conversions.
- **USAID set a limit in 2017:** at most 12 million lanterns, 20 percent of the goal of 60 million connections (audit, page 23).

More in [LIMITS.md](LIMITS.md). Another page here counts the same program's megawatts: [9,500 reported in 2018, 2,393 online](../power_africa_reported_9500_megawatts_in_2018_and_2393_were_online/).

## Sources

- USAID, Power Africa, [Annual Report](https://web.archive.org/web/20180905093719/https://www.usaid.gov/sites/default/files/documents/1860/PA_FINAL_508c.PDF), August 2017, pages 4 and 6. Kept by the Internet Archive on September 5, 2018.
- USAID's Office of Inspector General, [audit 4-698-19-001-P](https://oig.usaid.gov/sites/default/files/2019-03/4-698-19-001-P.pdf), March 7, 2019, pages 4, 10 to 12 and 21 to 23.
- USAID, Power Africa, [Annual Report](https://web.archive.org/web/20180905123228/https://www.usaid.gov/sites/default/files/documents/1860/PA_2015_Report_V16_TAGGING_508.pdf), July 2015, page 25. Kept by the Internet Archive on September 5, 2018.

[sources.tsv](sources.tsv) has the checksum of each file and the day of our copy.

## How to check it

Python 3.11 or later and [Pillow](build/requirements.txt), from this folder:

```sh
python3 -IB build/count.py --check
python3 -IB build/draw.py OUT.png
python3 -IB build/draw.py OUT_2.png 2
```

The first counts every number again, draws both cards and compares them pixel by pixel. The other two draw the cards. With the three PDFs saved under the names in sources.tsv, `python3 -IB build/count.py --check --papers FOLDER` also reads table 2 and every quotation out of them (needs `pdftotext`).
