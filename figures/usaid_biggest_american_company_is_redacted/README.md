# The biggest American company on USAID's ledger is called "Redacted"

![Two large numbers with bars, $24.0 billion under the label Redacted and $10.4 billion for Chemonics, the biggest company with a name](CARD.png)

From fiscal 2001 to 2025 USAID committed $24.0 billion to partners that its ledger prints only as "Enterprise - United States Redacted". The label stands for many companies.

The biggest American company with a name is "Chemonics International, Inc.", with $10.4 billion. Paid out were $21.9 billion and $10.0 billion.

| Place | Partner as the ledger prints it | Committed | Paid out |
| --- | --- | ---: | ---: |
| 1 | Enterprise - United States Redacted | $23,997,359,840 | $21,924,823,967 |
| 2 | Chemonics International, Inc. | $10,389,533,197 | $9,999,626,710 |
| 3 | Development Alternatives, Inc. | $7,296,787,270 | $6,773,870,552 |
| 4 | Abt Associates, Inc. | $5,176,681,405 | $5,083,104,870 |
| 5 | Enterprise - Non United States Redacted | $4,798,852,457 | $4,665,248,978 |
| 6 | Enterprise - Non United States Other | $3,556,906,821 | $3,672,091,874 |
| 7 | Enterprise - United States Other | $3,470,920,533 | $4,616,537,977 |
| 8 | ARD, Inc. | $2,903,682,629 | $2,809,568,359 |
| 9 | Futures Group Global | $2,246,280,014 | $2,058,995,058 |
| 10 | Bechtel Corporation | $2,190,185,502 | $2,201,941,541 |

- **The tables behind the card:**
  - [companies.tsv](tables/companies.tsv): the ten largest partners that the ledger files as enterprises
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
  - ForeignAssistance.gov, heading "Data Redaction", in the site script as captured on November 28, 2026 (hash of the file as served): https://web.archive.org/web/20261128134442id_/https://foreignassistance.gov/assets/main.1078002fe7d1ff131d3d.js
- **What it does not show:** who the companies are, or when and why each name was taken out. See [LIMITS.md](LIMITS.md).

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
