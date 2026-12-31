# USAID committed $2.5 billion for Afghanistan after the Taliban took Kabul

![The $2.5 billion in one bar, about two thirds of it with the partner's name redacted](CARD.png)

**A second card, what the partners said they paid to the Taliban-controlled government:**

![USAID's partners say they paid the Taliban-controlled government $8.24 million, partners of the State Department $2.18 million, of the U.S. Agency for Global Media $18,000](CARD__v2.png)

[That card in words](ALT_V2.txt) · [the audit's numbers by agency, with its words and pages](build/card_v2/tables/by_agency.tsv) · [its total by kind](build/card_v2/tables/figure_1_by_kind.tsv). The source is the audit of May 2024 (S4 in [sources.tsv](sources.tsv)), pages 16, 23 and 24 of the file. The fourth bar is our subtraction from the audit's total. To draw it again: `python3 -IB build/card_v2/draw.py build/card_v2`.

Kabul fell on August 15, 2021. In fiscal years 2022 to 2025, which began on October 1, 2021, USAID committed $2,490.2 million for Afghanistan. For $1,647.7 million of it, 66.2%, the government's own ledger does not print the partner's name. In its place it prints a label with the word "Redacted".

| Fiscal 2022 to 2025 | Committed | Paid out |
| --- | ---: | ---: |
| All | $2,490.2 million | $2,973.2 million |
| The partner is redacted | $1,647.7 million, 66.2% | $1,978.0 million, 66.5% |
| Humanitarian assistance | $1,852.9 million, 74.4% | $2,000.8 million, 67.3% |
| The partner is only a label, "Multilateral - United Nations Organization Redacted" | $733.8 million | $950.5 million |

More was paid out than committed, because money committed before 2022 was still being paid.

- **The tables behind the card:** [by year since 2001](tables/by_year.tsv), [by partner as the file prints it](tables/partners_2022_to_2025.tsv), [all sums](tables/summary.tsv), [Afghanistan by year, sector and partner](tables/afghanistan_rows.tsv), [what the inspector general wrote](tables/inspector_general.tsv).
- **The source:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026, and the reports of the Special Inspector General for Afghanistan Reconstruction. See [sources.tsv](sources.tsv).
- **What it does not show:** that this money went to the Taliban. It was committed for Afghanistan, most of it for relief. See [LIMITS.md](LIMITS.md).

## What the inspector general wrote

Congress created the Special Inspector General for Afghanistan Reconstruction (SIGAR) in 2008 to oversee this money.

| Day | Document | Words |
| --- | --- | --- |
| October 30, 2022 | 57th quarterly report, letter to Congress | "SIGAR, for the first time in its history, is unable this quarter to provide Congress and the American people with a full accounting of this U.S. government spending" |
| October 30, 2022 | the same letter | "The United States Agency for International Development (USAID), which administers the majority of U.S. government spending for Afghanistan, and the Treasury Department refused to cooperate with SIGAR in any capacity" |
| April 19, 2023 | Testimony of John F. Sopko, the Special Inspector General, to the House Committee on Oversight, page 4 | "I cannot report to this Committee or the American people on the extent to which our government may be funding the Taliban and other nefarious groups with U.S. taxpayer dollars. We simply do not know since the Department of State, USAID, the UN and other agencies are refusing to give us basic information" |
| April 19, 2023 | the same testimony, page 4 | "State and USAID have instructed their employees not to talk to SIGAR" |
| May 2024 | Audit 24-22, on taxes and fees paid to the Taliban-controlled government, page 23 of the file | "USAID's Bureau for Humanitarian Assistance provided us with 0 of 25 foreign tax reports for FYs 2021 and 2022, stating, '[N]o partners have reported paying taxes in Afghanistan...'" |
| May 2024 | the same page | "While the 23 foreign tax reports for FYs 2021 and 2022 provided by USAID detailed that implementing partners paid over $2.75 million in taxes, USAID's respondents to our questionnaire told us that they paid $8.24 million in taxes, fees, duties, and utilities." |

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It counts every number of this page again from the rows. To start from the government's file (about 4 million rows, a minute or two):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
python3 -IB build/count.py --check
```

`extract.py` prints the hash of the file it read. The hash of the build used here is in [tables/the_file.tsv](tables/the_file.tsv). A later build can give slightly different numbers.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
