# USAID committed $2 billion to other countries' elections, more than a quarter of it for Afghanistan

![One large number, $2 billion, over bars for the three countries with the most, Afghanistan far ahead, and a cut from the inspector general's final report with the words "to keep the facade of democracy intact" marked](CARD.png)

Also on this page: [the "Political Party Development Program" in Pakistan](#pakistans-political-parties-a-program-of-242-million).

In fiscal years 2001 to 2025 USAID committed $2,075.2 million under the purpose "Elections" in the government's own ledger. $559.1 million of it, 26.9%, is for Afghanistan. The ledger names 95 countries and territories.

| Purpose on the ledger | Committed | Paid out |
| --- | ---: | ---: |
| Elections | $2,075.2 million | $2,056.3 million |
| Legislatures and political parties | $960.4 million | $952.6 million |

## Pakistan's political parties: a program of $24.2 million

![USAID paid $24.2 million for a 'Political Party Development Program' in Pakistan. One bar a fiscal year, payments less money booked back: 2011 $398,275, 2012 $2,872,535, 2013 $4,333,652, 2014 $3,308,406, 2015 $2,669,002, 2016 $3,578,140, 2017 $4,084,341, 2018 $3,344,539. In 2019 and 2020, $350,901 more was booked back than paid. $18.3 million is filed under legislatures and political parties, $5.9 million under elections. Source: ForeignAssistance.gov, dataset of September 2, 2026.](CARD__v2.png)

USAID paid $24,237,989 for the "Political Party Development Program" in Pakistan, on the government's own ledger, payments less money booked back, fiscal 2011 to 2020. The partner is the National Democratic Institute. The aim, in the words of USAID's inspector general: "To help Pakistan's political parties become more effective and responsive to local concerns".

![USAID on its Political Party Development Program in Pakistan, September 21, 2015. A cut from the page, with this sentence marked: 'PWGs have developed 62 policies, 40 of which have been incorporated into party platforms and five have been proposed as provincial legislation.' Under it: USAID's own count in 2015: 40 of the 62 policies that party members drafted in the program went into party platforms. Five were proposed as provincial laws. PWGs are the program's policy working groups, Pakistani party leaders and grassroots members. Source: USAID's answer in its inspector general's audit of October 26, 2015, page 24.](CARD__v3.png)

What came of it, by USAID's own count of September 21, 2015: party members drafted 62 policies in the program's working groups. 40 went into party platforms, and five were proposed as provincial legislation. USAID gave this count in its answer to an audit by its inspector general. The audit itself says that "program activities largely stalled", and that at the midpoint it was "doubtful the program would achieve its objectives".

- **The tables behind the chart:** [by year](tables/pakistan_by_year.tsv), [by purpose](tables/pakistan_by_purpose.tsv), [the sums](tables/pakistan_sums.tsv), [all 119 ledger rows of the program](tables/pakistan_rows.tsv).
- **Two purposes:** $18.3 million is filed under "Legislatures and political parties", the part in the table of [the largest activities](tables/largest_activities.tsv). $5.9 million is filed under "Elections" and is in the $43.0 million for Pakistan below.
- **The sources:** the dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data) as built on September 2, 2026, and the [audit of October 26, 2015](https://oig.usaid.gov/sites/default/files/2018-06/g-391-16-001-p.pdf), pages 2, 3 and 24 (S1 and S12 in [sources.tsv](sources.tsv)).
- **What it does not show:** that Americans wrote the parties' policies, or that USAID backed one party. See [LIMITS.md](LIMITS.md).
- **The cards in words:** [the chart](ALT__v2.txt), [the marked page](ALT__v3.txt).

## The ten countries with the most, elections only

| Country on the ledger | Committed |
| --- | ---: |
| Afghanistan | $559.1 million |
| Sudan (former) | $127.2 million |
| Iraq | $99.6 million |
| Nigeria | $95.9 million |
| Haiti | $68.6 million |
| Ukraine | $64.2 million |
| Libya | $50.0 million |
| Pakistan | $43.0 million |
| Democratic Republic of the Congo | $39.9 million |
| Kenya | $38.0 million |

Another $137.1 million is filed under "World" or under a region.

- **The tables behind the card:** [by place](tables/by_place.tsv), [by year](tables/by_year.tsv), [Haiti and Libya by year](tables/haiti_and_libya_by_year.tsv), [Afghanistan in four periods](tables/afghanistan_by_period.tsv), [the sums](tables/sums.tsv), [the largest activities with a named partner](tables/largest_activities.tsv), [the words quoted here and where they stand](tables/words.tsv).
- **The source:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026. Addresses and hashes, with those of the reports below, are in [sources.tsv](sources.tsv).
- **What it does not show:** that USAID chose a winner anywhere, or how a vote would have gone without the money. See [LIMITS.md](LIMITS.md).

## What became of three of them

- **Afghanistan**, $559.1 million, nearly all of it committed before the last vote there, of September 28, 2019. The Special Inspector General for Afghanistan Reconstruction wrote in his office's final report of December 2025: "the elections that did take place were marred by accusations of fraud, low turnout, corruption, and voter manipulation". Of the presidential election of 2019 it says that "only an estimated 10 percent of eligible voters went to the polls", and that afterwards "Kabul hosted the spectacle of two parallel presidential inaugurations on March 9, 2020". In May 2020 the two sides signed a power-sharing agreement. In February 2021, before Kabul fell, the same office wrote in its report on the elections: "the return on the U.S. government's $620 million investment in supporting Afghan elections has been poor." That office's number is higher than the one on this page, see [LIMITS.md](LIMITS.md). On December 25, 2021 the Taliban government dissolved the election commission. "There is no need for these commissions to exist and operate", said its spokesman.
- **Haiti**, $68.6 million, $62.3 million of it by the end of fiscal 2016, before its last national election, of November 20, 2016. "Haiti has not held national elections since 2016", wrote the United Nations in October 2026. The next vote is set for July 18, 2027.
- **Libya**, $50.0 million. A national election was scheduled for December 2021 and collapsed. Town councils have been elected since, between 2024 and 2026. In August 2026 the rival parties agreed to hold a national election within 24 months.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the government's file (about 4 million rows, a minute or two):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
python3 -IB build/count.py --check
```

`count.py` also adds up the 119 rows of the program in Pakistan. `extract.py` prints the hash of the file it read and says whether the rows are the same. A later build can give slightly different numbers.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from Special Inspector General for Afghanistan Reconstruction, Final Report, December 2025, page 87, https://mwi.westpoint.edu/wp-content/uploads/2026/02/sigar-final-report-1.pdf. Whole lines of page 97, rendered from the PDF at 432 dots an inch, nothing set anew. The hash of the page and the place of the cut are in `page/CUT.json`.

The two cards on Pakistan, from the tables here and a cut from page 24 of the audit:

```sh
python3 -IB build/pakistan/draw.py chart OUT.png
python3 -IB build/pakistan/draw.py page OUT.png
```

Each says whether the picture is the same as the card here, pixel for pixel. `build/pakistan/passage.png` is the cut, drawn from the PDF at 400 dots an inch. The end of the sentence before is white in it. Its place on the page is in `build/pakistan/passage.json`.
