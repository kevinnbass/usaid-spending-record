# USAID committed $1.8 billion to Deloitte

![One large number, $1.8 billion, over three bars for HIV and AIDS, economic policy and private business](CARD.png)

In fiscal years 2001 to 2025 USAID committed $1,847,835,315 to the partner "Deloitte". The ledger files it in 32 sectors. The largest is "HIV/AIDS" with $385,351,196, then "Macroeconomic Foundation for Growth" with $269,903,187 and "Private Sector Competitiveness" with $261,754,254.

| Sector on the ledger | Committed |
| --- | ---: |
| HIV/AIDS | $385,351,196 |
| Macroeconomic Foundation for Growth | $269,903,187 |
| Private Sector Competitiveness | $261,754,254 |
| Infrastructure | $247,997,025 |
| Good Governance | $240,637,396 |
| Trade and Investment | $138,447,541 |
| Clean Productive Environment | $63,623,324 |
| Financial Sector | $54,536,543 |
| Agriculture | $34,962,220 |
| Civil Society | $24,912,814 |
| Social Assistance | $24,159,396 |
| Conflict Mitigation and Reconciliation | $19,149,853 |
| Direct Administrative Costs | $11,787,568 |
| Political Competition and Consensus-Building | $10,600,000 |
| Maternal and Child Health | $10,369,932 |
| Family Planning and Reproductive Health | $8,698,110 |
| Rule of Law and Human Rights | $8,546,764 |
| Malaria | $8,140,746 |
| Tuberculosis | $4,626,192 |
| Higher Education | $4,349,051 |
| Policies, Regulations, and Systems | $3,958,552 |
| Nutrition | $2,318,583 |
| Natural Resources and Biodiversity | $2,290,466 |
| Pandemic Influenza and Other Emerging Threats (PIOET) | $1,858,054 |
| Other Public Health Threats | $1,002,064 |
| Economic Opportunity | $992,351 |
| Protection, Assistance and Solutions | $870,613 |
| Transnational Crime | $835,845 |
| Social Services | $708,274 |
| Water Supply and Sanitation | $256,315 |
| Basic Education | $146,118 |
| Disaster Readiness | $44,968 |

- **The tables behind the card:**
  - [by_sector.tsv](tables/by_sector.tsv): the sums by sector
  - [words.tsv](tables/words.tsv): the ledger's own name
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - ForeignAssistance.gov, the complete dataset, build of September 2, 2026: https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv
- **What it does not show:** what the work was worth. See [LIMITS.md](LIMITS.md).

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
