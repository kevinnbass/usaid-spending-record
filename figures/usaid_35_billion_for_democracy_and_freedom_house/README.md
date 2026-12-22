# USAID committed $35 billion to democracy, human rights and governance in other countries, $532 million of it for projects of Freedom House

![Two large lines, "$35 billion" and "20 years in a row", over a cut from Freedom House's report with the words "for the 20th consecutive year" marked](CARD.png)

In fiscal years 2001 to 2025 USAID committed $35,204.9 million under "Democracy, Human Rights, and Governance", a category of the government's own ledger. For $532.4 million of it the partner is Freedom House.

Freedom House also publishes "Freedom in the World", a yearly report that grades the countries of the world on a scale of 100 points. Two sentences on the edition of 2026, as saved on December 22, 2026:

| Freedom House writes | Where | sha256 of the saved page |
| --- | --- | --- |
| "Global freedom declined for the 20th consecutive year in 2025." | [the report](https://freedomhouse.org/report/freedom-world/2026/growing-shadow-autocracy) | `21f731970721ecd29eac388b5f4c392e39e3c086302c24a127f612eecb9c876a` |
| "The report is funded entirely through donations from foundations, individuals, and corporations, and receives no government funding." | [the press release](https://freedomhouse.org/article/new-report-global-freedom-declined-20th-consecutive-year-2025) | `c32a3057cafde89a66759d6eaeb1b8f9ecc0a62fc44787fa99a7de7fb81649b9` |

**Earlier editions had help from an endowment that Congress funds.** Those of 2020, 2021 and 2023 name the National Endowment for Democracy among their donors. The Endowment's own site says that its support for groups abroad is "Funded largely by the U.S. Congress". USAID is named as a donor in none of the ten editions that were read. [All ten, in their own words](tables/who_paid_for_the_report.tsv).

**USAID did help pay for another report of the group,** "Nations in Transit", on "the state of democracy in the region stretching from Central Europe to Central Asia". The ledger has $1,925,000 for it from fiscal 2019 to 2025, and $1,275,000 of that is inside the $532 million.

- **The tables:** [by sector](tables/by_sector.tsv), [by place](tables/by_place.tsv), [by year](tables/by_year.tsv), [by sector and year](tables/by_sector_and_year.tsv), [Freedom House by sector](tables/freedom_house_by_sector.tsv) and [by place](tables/freedom_house_by_place.tsv), [other ways to count](tables/ways_to_count.tsv), [two lines to know](tables/two_lines_to_know.tsv), [the words quoted here](tables/words.tsv).
- **The source:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026. All addresses and hashes are in [sources.tsv](sources.tsv).
- **What it does not show:** that the money failed, or how free the world would be without it. See [LIMITS.md](LIMITS.md).

## What the $35 billion was for

| Sector on the ledger | Committed | Paid out |
| --- | ---: | ---: |
| Good Governance | $19,753.2 million | $19,676.4 million |
| Civil Society | $6,931.4 million | $6,794.3 million |
| Rule of Law and Human Rights | $4,978.4 million | $4,622.5 million |
| Political Competition and Consensus-Building | $3,541.9 million | $3,448.5 million |

"Good Governance" is ministries, budgets and local administration. It has 56% of the money. Without it $15,451.8 million is left. $838.2 million of it is one cash transfer to the Government of Israel, in fiscal 2001.

## The ten places with the most

| Place on the ledger | Committed | Paid out |
| --- | ---: | ---: |
| Afghanistan | $5,914.4 million | $5,901.9 million |
| Iraq | $2,972.3 million | $2,932.9 million |
| Ukraine | $1,697.3 million | $1,558.3 million |
| World | $1,381.6 million | $1,248.8 million |
| Jordan | $1,013.7 million | $975.4 million |
| Israel | $838.2 million | $838.2 million |
| Pakistan | $729.6 million | $728.0 million |
| Indonesia | $675.1 million | $736.1 million |
| Mexico | $614.0 million | $608.4 million |
| Honduras | $602.3 million | $561.2 million |

Afghanistan and Iraq have 25.2% together. "World" is the ledger's own word for money that is not for one country.

## What the money for Freedom House was for

| Sector on the ledger | Committed | Paid out |
| --- | ---: | ---: |
| Rule of Law and Human Rights | $278.6 million | $266.3 million |
| Good Governance | $114.7 million | $103.4 million |
| Civil Society | $114.4 million | $117.3 million |
| Political Competition and Consensus-Building | $24.7 million | $24.7 million |

The five largest lines by place are World ($60.5 million), Honduras ($54.9 million), Zimbabwe ($39.9 million), Venezuela ($36.1 million) and Somalia ($24.0 million). These are projects in and for other countries. No line of the ledger names the yearly report "Freedom in the World".

In fiscal 2024 Freedom House took in $89,974,858, and $80,002,507 of it was federal grants. That is from its audited accounts, and it has the grants of USAID and of the State Department together.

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

The money was counted by programs. The reports, their lists of donors and the audited accounts were read by Claude, an AI model.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from the first line of Freedom House's report, https://freedomhouse.org/report/freedom-world/2026/growing-shadow-autocracy . It shows two whole lines, as an ordinary browser 380 points wide showed the page on December 22, 2026, nothing set anew. The color under the words is ours. The hash of the page as it was opened and the place of the cut are in `page/CUT.json`. The two sums on the card come from `tables/ways_to_count.tsv`.
