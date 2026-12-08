# LIMITS

## What the tables show
Counted by script from the tables in this folder:
- `claims.tsv`: 26 rows. Every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims").
- `elements.tsv`: 310 rows. Every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1.
- `record/inputs/ACTIVITIES_TOP_checked.tsv`: 210 rows. Each drawn organisation's largest activities as the government names them.
- `record/inputs/GATES_GRANTEES_848.tsv`: 861 rows. The rows of the foundation's list for the 848 organisations.
- `record/inputs/GATES_SIDE_checked.tsv`: 40 rows. The foundation's side of the largest 40.
- `record/inputs/MATCH_PAIRS.tsv`: 1479 rows. Every pair of names of the match, with its grade and rule.
- `record/inputs/ORG_CATEGORY_checked.tsv`: 854 rows. Each organisation: USAID's obligations, the money ForeignAssistance.gov's file reaches on the same award numbers, its split by US Category, the foundation's committed total.
- `record/inputs/ORG_CHECKS.tsv`: 848 rows. Each organisation's check of the match against both lists.
- `record/inputs/TOTALS_checked.tsv`: 44 rows. The lines of the strip of categories.
- `record/inputs/WORDING.tsv`: 36 rows. The figure's fixed wording rows, with their source ids.
- `record/matched_organisations.tsv`: 848 rows. Every one of the 848 organisations on both lists: both names and places, both amounts, the match grade and rule.
- `record/record.tsv`: 1254 rows. Every number, name and label drawn, one row each, with the input table, row and column it comes from.
- `sources.tsv`: 30 rows. Every source: what it is, its public address, the date saved, its sha256.

## Printed on the figure, word for word
- Categories are the U.S. government's own: ForeignAssistance.gov labels each activity with a US Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: money committed for activities USAID managed, fiscal years 2001 to 2025, in the dollars of each year (not adjusted for inflation), from the file the site built on September 2, 2026. Joined by award number: 86.6% of the shared organisations' USAspending obligations of fiscal years 2001 to 2025. The government withholds the partner's name for 15.6% of these dollars. (element `1.f.s5`)
- Bars: USAID prime obligations as USAspending names the recipient, net of de-obligations, subaward reports never added; coloured by the shares of the categories ForeignAssistance.gov gives the same award numbers; hollow: not reached by award number. On the same award numbers ForeignAssistance.gov records $163.02 billion against USAspending's $153.57 billion for the awards found. The government's two records do not agree award by award. ForeignAssistance.gov lists food-aid lines named 'Title II' under the same award numbers, which USAspending's award records do not carry. So for food-aid organisations its sums run higher. The organisations' figures are floors. (element `1.f.bar`)
- The World Bank (International Bank for Reconstruction and Development) is drawn only as its channels, by award. The International Finance Corporation (USAID $1.42 billion; committed $53.8M) is held out: USAspending's figure for it carries other funds' money. (element `1.f.bank`)
- Committed amounts are from the Gates Foundation's list of committed grants, each to the name as the list prints it; the list prints some bodies under other names and splits others into offices. USAID: fiscal years 2001 to 2025 as drawn. Gates Foundation: grants dated 1994 to 2026 (its list as updated Dec. 1, 2026); $851,403,951 of the 848's committed total is dated before October 2000. USAID's dollars and the foundation's are never added together. (element `1.f.gates`)
- An obligation is a commitment in USAID's books, not a payment; the foundation's amounts are commitments, not payments. Two funders giving to the same organisation does not mean either paid the other, and none of these records shows what any organisation did with either sum. Matched by name with place, 848 organisations are on both lists. The count on proof (848) is a floor. The post of Dec. 6, 2026 counts 621 different Gates Foundation grantees or partners. (element `1.f.obl`)
- Sources: USAspending.gov; ForeignAssistance.gov (file built September 2, 2026); the Gates Foundation's Committed Grants Database (updated Dec. 1, 2026). Matched by name with place and counted by script. (element `1.f.src`)

## What the figure does not show
- What any organisation did with either funder's money: the records show obligations and commitments, not what was done.
- Money paid out: USAID's side is obligations and the foundation's side commitments; neither is a payment.
- That either funder paid the other, or acted with the other.
- Organisations matched only as candidates (grade B) or listed for review (grade C): they are in
  `record/inputs/MATCH_PAIRS.tsv` and are not counted.
- The foundation's commitments by year or by purpose of the grant.
- Any revision of a source after the date saved in `sources.tsv`.
