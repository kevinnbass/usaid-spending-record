# The third-biggest thing USAID funded was USAID

![The third-biggest thing USAID funded: USAID. Bars, what it committed from 2001 to 2025 by the government's own 40 labels, in billions of dollars: 1 emergency relief 103, 2 HIV/AIDS 73, 3 its own overhead 52, 4 economic support 46, 5 good governance 20, 6 agriculture 19, 7 mothers' and children's health 18, 8 basic education 14, 9 infrastructure 13, 10 family planning 11, 11 malaria 11, 17 clean water and sanitation 6.1. Below: its own overhead, 52 billion, is more than mothers and children, education and water put together, 38 billion. The foot: the label is "Direct Administrative Costs", it also pays staff who oversee projects; some water and schooling is filed under emergency relief.](CARD.png)

[The card in words](ALT.txt) · [What this page does not show](LIMITS.md) · [390 px](preview390.png) · [1000 px](preview1000.png)

From 2001 to 2025 USAID committed $483 billion. The government files every activity under one of its own labels. This is the ranking, by dollars:

| Rank | Label in the government file | Committed |
| ---: | --- | ---: |
| 1 | Protection, Assistance and Solutions | $102.8 billion |
| 2 | HIV/AIDS | $72.9 billion |
| 3 | Direct Administrative Costs | $51.7 billion |
| 4 | Macroeconomic Foundation for Growth | $45.5 billion |
| 5 | Good Governance | $19.8 billion |
| 6 | Agriculture | $19.1 billion |
| 7 | Maternal and Child Health | $17.6 billion |
| 8 | Basic Education | $14.0 billion |
| 9 | Infrastructure | $13.3 billion |
| 10 | Family Planning and Reproductive Health | $11.2 billion |
| 11 | Malaria | $11.0 billion |
| 12 | Private Sector Competitiveness | $10.0 billion |
| 13 | Conflict Mitigation and Reconciliation | $8.5 billion |
| 14 | Pandemic Influenza and Other Emerging Threats (PIOET) | $7.3 billion |
| 15 | Civil Society | $6.9 billion |
| 16 | Other Public Health Threats | $6.4 billion |
| 17 | Water Supply and Sanitation | $6.1 billion |

[All 40 labels](tables/labels.tsv). On the card "Protection, Assistance and Solutions" is called emergency relief, "Direct Administrative Costs" its own overhead, and "Macroeconomic Foundation for Growth" economic support.

"Direct Administrative Costs" ($51.7 billion) is more than "Maternal and Child Health", "Basic Education" and "Water Supply and Sanitation" together ($37.7 billion).

What is inside the overhead, year by year and by name, stands on [the page about USAID's overhead](../usaid_admin_costs_20261221/README.md).

## What speaks against a big reading

1. **Overhead is 10.7 percent of the whole.** Most labels are small because USAID did many things.
2. **It isn't only office work.** It holds the salaries of staff who oversee projects, and a part of it has the State Department as partner.
3. **Water and schools stand under other labels, too.** With every activity that is named after water, wells, hygiene or latrines it is $9.5 billion of water instead of $6.1 billion. The three together are then $41.1 billion, still less than the overhead. Counting every activity that mentions water anywhere in its description, even when water is a small part of it, makes $22.2 billion of water. The three together are then $53.8 billion, a little more than the overhead.
4. **Committed is not paid.**
5. **Another set of labels exists.** By the international labels in the same file the overhead is $46.6 billion.

## Check it

`python3 -B build/count.py --check` compares the table, the page and every pixel of the card. `sha256sum -c MANIFEST.sha256` compares the files. The labels are added up from [the complete dataset](https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv) of ForeignAssistance.gov, build of September 2, 2026: managing agency USAID, transaction type obligations, fiscal years 2001 to 2025.
