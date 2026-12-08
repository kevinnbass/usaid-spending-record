# LIMITS

## What the tables show
Counted by script from the tables in this folder:
- `claims.tsv`: 36 rows. Every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims").
- `elements.tsv`: 169 rows. Every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1.
- `record/figure_record.tsv`: 516 rows. Every number, name and sentence drawn, one row each, with its source id.
- `record/pass/agg_all_sector.tsv`: 2868 rows. All agencies by fiscal year, US Category and US Sector.
- `record/pass/agg_usaid_15153.tsv`: 116 rows. International Purpose 15153 by fiscal year.
- `record/pass/agg_usaid_cat.tsv`: 1846 rows. USAID-managed amounts by fiscal year, transaction type, US Category and US Sector.
- `record/pass/agg_usaid_sector25_country.tsv`: 6378 rows. US Sector 25 by fiscal year and country.
- `record/pass/agg_usaid_year.tsv`: 105 rows. USAID-managed rows by fiscal year and type; written and compared in step 4, not used by the figure.
- `record/pass/s25_rows.tsv`: 15944 rows. Every line of US Sector 25 with its activity, partner, place and description.
- `record/texts.tsv`: 8 rows. The fixed sentences the figure prints, with their source ids.
- `sources.tsv`: 3 rows. Every source: what it is, its public address, the date saved, its sha256.

## Printed on the figure, word for word
- Categories are the U.S. government's own: ForeignAssistance.gov labels each activity with a US Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: money committed for activities USAID managed, fiscal years 2001 to 2025, in the dollars of each year (not adjusted for inflation), from the file the site built on September 2, 2026. (element `f1.foot.req`)
- Source: ForeignAssistance.gov, the complete dataset (us_foreign_aid_complete.csv) as the site built it on September 2, 2026, 3,990,705 rows; every number recomputed by script from that file. (element `f1.foot.src`)
- The partner named in the call-out, for the $30.8 billion filed for Ukraine: The government withholds the partner's name for 0.07% of these dollars. (element `f1.foot.withheld`)
- Not shown: fiscal year 2000 (86% of USAID's $6.8 billion that year is filed under Macroeconomic Foundation for Growth; the site says data before 2001 "did not contain detailed, activity-level information, nor did it contain disbursements"); fiscal years 2026 and 2027 (the file's latest transaction is dated June 1, 2026); activities USAID funded but another agency managed. Multi-sector holds $2.5 million. Shares are rounded to whole percents. (element `f1.foot.not`)
- These are the government's labels. A label says how an activity was filed, not what was done; the work described in the USAID Files is not all filed under these labels, and most money under them is other work. (element `f2.B.label`)

## What the figure does not show
- What any dollar did: a US Category or US Sector says how an activity was filed.
- That money outside Humanitarian Assistance is not aid: water, nutrition, farming and schooling are filed under other
  categories too.
- Money paid out (disbursements); they differ from obligations year by year.
- That everything filed under Macroeconomic Foundation for Growth is budget support: the activities describe only part of
  it so (record row `bs.b.s25.matched`).
- The act of Congress behind the fiscal 2023 activity, which its own description names ("Additional Ukraine Supplemental
  Appropriations Act, 2022 (P.L. 117-128)"; `record/pass/s25_rows.tsv`, Activity ID 221969).
- Any revision of the file after the build named in `sources.tsv`.
