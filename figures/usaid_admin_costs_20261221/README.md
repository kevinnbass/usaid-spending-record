# "Direct Administrative Costs" against water, sanitation and basic education

USAID committed $51.65 billion in fiscal years 2001 to 2025 under the label "Direct Administrative Costs". Under "Water Supply and Sanitation" it committed $6.11 billion and under "Basic Education" $13.98 billion, together $20.09 billion. The administrative label has 2.57 times as much, and it is ahead in every one of the 25 years, the closest in 2009 with 1.49 times. By the international sectors in the same file it is ahead in every one of the 25 years too, the closest in 2009 with 1.18 times (`tables/by_year.tsv`). The labels in the first line are the government's own U.S. sectors on ForeignAssistance.gov.

![The card: "Direct Administrative Costs" $51.7 billion against water, sanitation and basic education together $20.1 billion](card.png)

[The comparison table (tables/comparison.tsv)](tables/comparison.tsv) · [What is inside the label (tables/inside.tsv)](tables/inside.tsv) · [The list of sources, with their addresses (sources.tsv)](sources.tsv) · [What this does not show](#what-this-does-not-show) · [How to check it](#check-it)

Sources: ForeignAssistance.gov, the complete dataset, https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv, and its data dictionary; every source with its address and sha256 is in [sources.tsv](sources.tsv).

| Way of counting | Administrative | Water and sanitation | Basic education | Together | Times |
| --- | ---: | ---: | ---: | ---: | ---: |
| U.S. sector, committed | $51.65 billion | $6.11 billion | $13.98 billion | $20.09 billion | 2.57 |
| U.S. sector, paid out | $49.94 billion | $5.73 billion | $13.73 billion | $19.46 billion | 2.57 |
| U.S. sector, committed, constant dollars | $65.96 billion | $7.93 billion | $18.35 billion | $26.28 billion | 2.51 |
| International sector, committed | $46.61 billion | $5.98 billion | $13.11 billion | $19.09 billion | 2.44 |
| International sector, paid out | $45.00 billion | $5.66 billion | $12.68 billion | $18.34 billion | 2.45 |

Of the 40 U.S. sectors in USAID's part of the file, two are larger: "Protection, Assistance and Solutions" (humanitarian relief) with $102.81 billion and "HIV/AIDS" with $72.95 billion.

Inside the $51.65 billion, `tables/inside.tsv`:

- $16.66 billion where the name of the activity reads "USAID redacted this field in accordance with the exceptions outlined in the Foreign Aid Transparency and Accountability Act". On $13.75 billion of it USAID itself is the listed partner.
- $886.3 million under the name "USAID Travel and Transportation".
- $168.8 million under the name "Capital Security Cost Sharing - USAID share to construct new embassy compounds".

## What the label means

The file's data dictionary says that the U.S. categories and sectors are "initially based upon" the State Department's Standardized Program Structure and Definitions. That document has no line with the words "Direct Administrative Costs". The nearest published definition is its area "Administration and Oversight", which speaks of program-funded costs: salaries of staff "managing, administering, and supporting programs", their "housing, travel, transportation, education allowances etc", "rent, IT services", "vehicle fuel and maintenance" and "janitorial services". The Congressional Research Service writes: "Administrative costs are funds used to deliver or implement aid that do not fit the definitions of project aid or budget support/core contributions." And: "By contrast, administrative work by USAID implementing partners is considered a project cost." Addresses and hashes are in `sources.tsv`.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. To start from the government's own file (3.75 GB, about a minute):

```sh
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py
python3 -IB build/count.py --check
```

`tables/source_file.tsv` then shows the file's sha256 and row count. The site can put a newer build at the same address, and the numbers can then differ.

## What this does not show

That the money was wasted, or that it was only office work. The label also covers staff who oversee projects, and part of it went to other U.S. agencies. Water and classes in refugee camps can stand under humanitarian relief. The amounts are commitments, not payments. The rest is in [LIMITS.md](LIMITS.md).
