# LIMITS

## What the tables show
Counted by script from the tables in this folder:
- `claims.tsv`: 14 rows. Every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims").
- `elements.tsv`: 361 rows. Every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1.
- `record/LABELS_NOT_BODIES.tsv`: 153 rows. Every id set apart and why.
- `record/partners_all.tsv`: 3629 rows. Every Implementing Partner ID of the universe: its group, rank, category, obligations and their split by US Category.
- `record/record.tsv`: 2018 rows. Every number, name and label drawn, one row each (id, value, display, what, source, script line).
- `record/withheld_labels.tsv`: 94 rows. The labels the file prints in place of a name, ranked by dollars.
- `sources.tsv`: 1 rows. Every source: what it is, its public address, the date saved, its sha256.

## Printed on the figure, word for word
- Categories are the U.S. government's own: ForeignAssistance.gov labels each activity with a US Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: money committed for activities USAID managed, fiscal years 2001 to 2025, in the dollars of each year (not adjusted for inflation), from the file the site built on September 2, 2026. The government withholds the partner's name for 18.0% of these dollars. (element `1.foot.req`)
- Partners are ranked by Implementing Partner ID with the name the file prints for it; in these years each id has one name and each name one id, so nothing is merged. The file also prints bodies close to a ranked one under ids of their own (for example "7 ids of the sub-category Multilateral - World Bank Group"); merged, their obligations would be $34.49B at the same rank. Labels that withhold or do not give a name are never ranked, nor are the U.S. government's own agencies (sub-category "Government - United States"); foreign governments (sub-category "Government - Non United States") are bodies a reader takes as partners and are ranked. An obligation is a commitment in USAID's books, not a payment; the file does not show what any partner did with the money. (element `1.foot.not`)
- Source: ForeignAssistance.gov, the complete dataset (us_foreign_aid_complete.csv) as the site built it on September 2, 2026, 3,990,705 rows; Managing Agency USAID, transaction type Obligations; every number recomputed by script from that file. (element `1.foot.src`)

## What the figure does not show
- What any partner did with the money: the file records obligations, not what was done with them.
- Why a partner's name is withheld: the file gives no reason per partner.
- Who stands behind a label that withholds a name: each such label names only its kind.
- Amounts adjusted for inflation.
- Fiscal years 2000 and 2026: not complete in this build of the file; left out.
