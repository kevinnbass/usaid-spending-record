# USAID more than tripled what it committed for the West Bank and Gaza in the budget year of October 7

![Two bars on one scale, $282 million in fiscal 2023 and $918 million in fiscal 2024, with the part whose partner is redacted in black, over a marked sentence from the inspector general's audit](CARD.png)

Fiscal 2024 began on October 1, 2023, six days before Hamas attacked Israel. In that year USAID committed $917.6 million for the West Bank and Gaza, after $282.5 million the year before. For $652.7 million of it, 71.1%, the government's own ledger prints a label with the word Redacted in place of the partner's name. USAID's inspector general has published the biggest partner in emergency relief there, the UN's World Food Programme.

| Fiscal year | Committed | Of it, partner redacted | Paid out |
| --- | ---: | ---: | ---: |
| 2022 | $151.3 million | $44.8 million, 29.6% | $109.2 million |
| 2023 | $282.5 million | $26.0 million, 9.2% | $106.4 million |
| 2024 | $917.6 million | $652.7 million, 71.1% | $247.9 million |
| 2025 | $546.2 million | $406.0 million, 74.3% | $426.9 million |

- **The tables:** [by year](tables/by_year.tsv), [fiscal 2024 by category](tables/fiscal_2024_by_category.tsv), [the audit's words](tables/audit.tsv), [the World Food Programme in the audit](tables/world_food_programme.tsv).
- **The sources:** the complete dataset of [ForeignAssistance.gov](https://foreignassistance.gov/data), as built on September 2, 2026, and [the audit of May 14, 2026](https://oig.usaid.gov/sites/default/files/2026-05/Final%20Audit%20Report%20-%20West%20Bank%20and%20Gaza%20Partner%20Vetting%20Audit%20%288-294-26-003-P%29.pdf) by USAID's inspector general. See [sources.tsv](sources.tsv).
- **What it does not show:** that money reached anybody it should not have. See [LIMITS.md](LIMITS.md).

## What it was for

70.7% of the money of fiscal 2024 is filed as emergency relief, under Humanitarian Assistance.

| Category on the ledger, fiscal 2024 | Committed |
| --- | ---: |
| Humanitarian Assistance | $648.6 million |
| Health | $85.1 million |
| Democracy, Human Rights, and Governance | $66.6 million |
| Economic Development | $51.5 million |
| Program Support | $34.5 million |
| Education and Social Services | $33.7 million |
| Peace and Security | -$2.4 million |

## Who was checked

USAID checked people and groups that its partners sent in against terrorism databases. It calls that vetting. Its inspector general looked at it in an audit.

| Page | The audit's words |
| --- | --- |
| 2 | "In November 2023, we identified humanitarian assistance to West Bank and Gaza as high risk for potential diversion and misuse." |
| 3 | "We also independently found evidence connecting several current or former employees of the United Nations Relief and Works Agency for Palestine Refugees in the Near East (UNRWA) to the October 7, 2023, terror attacks" |
| 3 | "While USAID did not provide direct funding to UNRWA, much of the aid it provided through its assistance awards in Gaza was distributed and delivered using UNRWA's infrastructure, according to USAID personnel" |
| 7 | "UN agencies were not required to submit their staff for vetting." |
| 9 | "None of the estimated 200 locally-based UN staff from the 2 awards in our sample were subject to vetting." |
| 8 | "USAID had not updated the vetting thresholds in Mission Order 21 since USAID/West Bank and Gaza issued the order in 2007" |

The World Food Programme had $390.3 million in USAID's emergency awards there as of October 2024 (page 15). Of the people and groups it sent in for the check, 424 were found eligible and 5 ineligible (page 7), and "the eligibility notices did not disclose the reasons for their ineligibility".

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the government's file (about 4 million rows, a minute or two):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
python3 -IB build/count.py --check
```

`extract.py` prints the hash of the file it read. The hash of the build used here is in [tables/the_file.tsv](tables/the_file.tsv). A later build can give slightly different numbers.

## Who read it

Claude, an AI model, read the whole audit, 15 pages. The ledger was added up by the program on this page.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/draw_card.py
```

It checks every file against `MANIFEST.sha256`, takes the numbers from the tables, draws the card and compares it with this one. The last line is `card: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. `page/CUT.png` is a cut from Table 2 of the audit, printed page 7, sheet 10 of the PDF, https://oig.usaid.gov/sites/default/files/2026-05/Final%20Audit%20Report%20-%20West%20Bank%20and%20Gaza%20Partner%20Vetting%20Audit%20%288-294-26-003-P%29.pdf , rendered at 864 dots an inch, with blank paper above and below, nothing set anew. The color under the words is ours. The hash of the PDF and the place of the cut are in `page/CUT.json`. Both sums and both shares come from `tables/by_year.tsv`. The black part of a bar is the money without a partner's name, true to scale. The sentence below is about the check of names against terrorism databases, and it does not say who stands behind the black part.
