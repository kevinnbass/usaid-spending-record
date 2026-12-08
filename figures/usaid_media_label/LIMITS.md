# LIMITS

## What the tables show
Counted by script from the tables in this folder:
- `claims.tsv`: 20 rows. Every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims").
- `elements.tsv`: 391 rows. Every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1.
- `record/inputs/files_award_pages.tsv`: 5 rows. For each such award number, the page of the data sheet (D1) that prints it.
- `record/inputs/files_awards.tsv`: 5 rows. The rows of the USAID Files catalogue (A1) whose award number is an award number of this label.
- `record/inputs/rows_15153.csv`: 1569 rows. Every row of the government file the figure counts (International Purpose 15153, USAID, obligations, fiscal 2001 to 2025).
- `record/inputs/source_check.tsv`: 6 rows. The downloaded file's sha256 and row counts, as extract.py read them.
- `record/inputs/us_category_2_sector_names.tsv`: 5 rows. The US Sectors of Democracy, Human Rights, and Governance, as the file names them.
- `record/inputs/usaid_obl_cat_sector.tsv`: 958 rows. All USAID-managed obligations by fiscal year, US Category and US Sector.
- `record/inputs/usaid_obl_fy.tsv`: 79 rows. All USAID-managed obligations by fiscal year.
- `record/inputs/usaid_obl_purpose_media.tsv`: 86 rows. Obligations by fiscal year under the international purposes whose names hold media or information.
- `record/record.tsv`: 415 rows. Every number, name and label drawn, one row each, with its source.
- `record/tables/activities.tsv`: 466 rows. The tables behind the ranked lists and the year panel (partners, places, activities, years, labels).
- `record/tables/by_year_withheld_and_two_names.tsv`: 25 rows. The tables behind the ranked lists and the year panel (partners, places, activities, years, labels).
- `record/tables/countries.tsv`: 84 rows. The tables behind the ranked lists and the year panel (partners, places, activities, years, labels).
- `record/tables/drg_sectors.tsv`: 5 rows. The tables behind the ranked lists and the year panel (partners, places, activities, years, labels).
- `record/tables/media_labels.tsv`: 3 rows. The tables behind the ranked lists and the year panel (partners, places, activities, years, labels).
- `record/tables/partners.tsv`: 148 rows. The tables behind the ranked lists and the year panel (partners, places, activities, years, labels).
- `record/tables/years.tsv`: 25 rows. The tables behind the ranked lists and the year panel (partners, places, activities, years, labels).
- `sources.tsv`: 3 rows. Every source: what it is, its public address, the date saved, its sha256.

## Printed on the figure, word for word
- These are the government's labels. A label says how an activity was filed, not what was done; the work described in the USAID Files is not all filed under these labels, and most money under them is other work. (element `f1.foot.label`)
- The government withholds the partner's name for 27.3% of these dollars. (element `f1.foot.withheld`)
- Categories are the U.S. government's own: ForeignAssistance.gov labels each activity with a US Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: money committed for activities USAID managed, fiscal years 2001 to 2025, in the dollars of each year (not adjusted for inflation), from the file the site built on September 2, 2026. (element `f1.foot.req`)
- Another label of the file with media in its name, "Radio/television/print media" (International Purpose 22030, filed under the US Sector Infrastructure), holds $3.2M and is not drawn. Sums are net of 211 rows of deobligations. (element `f1.foot.note`)
- Source: ForeignAssistance.gov, the complete dataset (us_foreign_aid_complete.csv) as the site built it on September 2, 2026, 3,990,705 rows; every number recomputed by script from that file. (element `f1.foot.src`)
- Tag: the award number the file prints for the activity is printed in a document of the USAID Files that the catalogue carries; the amount is that award's obligation under this label, by number only, not the cost of what the document describes. (element `f2.foot.tag`)
- Sums are net of 211 rows of deobligations. (element `f2.foot.note`)

## What the figure does not show
- What was done with the money: the file records obligations, not the work.
- Media work filed under other labels; and the other labels of the file whose names hold media or information, such as
  International Purpose 22040, "Information and communication technology (ICT)" ($251.2 million obligated in the same
  years; record row `lab.2`).
- Why a partner's name is withheld: the file gives no reason per partner.
- Who a withheld partner is: another public document may name one (the data sheet, source D1, names implementers of
  the two tagged awards); the figure joins no such name to a dollar.
- The cost of what a document of the USAID Files describes.
- Money paid out (disbursements).
- One framework across all years: the framework element named for media freedom begins in fiscal 2007, and the label is
  filed under another US Sector from fiscal 2018; the year panel is the label as filed.
- Other spellings of one body: partner names are printed as the file prints them and never merged.
