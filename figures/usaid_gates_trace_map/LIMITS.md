# LIMITS

## What the tables show
Counted by script from the tables in this folder:
- `claims.tsv`: 28 rows. Every factual sentence of the text placed with the figure, with the numbers and names in it and the rows it rests on (step "Check the claims").
- `elements.tsv`: 179 rows. Every string drawn on the figure, with the record rows it rests on; rebuilt and compared in step 1.
- `record/inputs/ACTIVITIES_TOP_checked.tsv`: 210 rows. Each drawn organisation's largest activities as the government names them.
- `record/inputs/GATES_GRANTEES_848.tsv`: 861 rows. The rows of the foundation's list for the 848 organisations.
- `record/inputs/MATCH_PAIRS.tsv`: 1479 rows. Every pair of names of the match, with its grade and rule.
- `record/inputs/ORG_CATEGORY_checked.tsv`: 854 rows. Each organisation: USAID's obligations, the money ForeignAssistance.gov's file reaches on the same award numbers, its split by US Category, the foundation's committed total.
- `record/inputs/ORG_CHECKS.tsv`: 848 rows. Each organisation's check of the match against both lists.
- `record/inputs/TOTALS_checked.tsv`: 44 rows. The lines of the strip of categories.
- `record/matched_organisations.tsv`: 848 rows. Every one of the 848 organisations on both lists: both names and places, both amounts, the match grade and rule.
- `record/record.tsv`: 464 rows. Every number, name and label drawn, one row each, with the input table, row and column it comes from.
- `sources.tsv`: 30 rows. Every source: what it is, its public address, the date saved, its sha256.

## Printed on the figure, word for word
- Gates: $0.32 billion to "UNICEF Headquarters" (two grants of 2008) and $2.14 billion to the United States Fund for UNICEF, a separate body (element `N_R0007.unicef`)
- Categories are the U.S. government's own: ForeignAssistance.gov labels each activity with a US Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: money committed for activities USAID managed, fiscal years 2001 to 2025, in the dollars of each year (not adjusted for inflation), from the file the site built on September 2, 2026. (element `foot.owner5`)
- The government withholds the partner's name for 15.6% of these dollars. (element `foot.withheld`)
- Joined by award number: 86.6% of the shared organisations' USAspending obligations of fiscal years 2001 to 2025. (element `foot.joined`)
- An obligation is a commitment in USAID's books, not a payment; the foundation's amounts are commitments, not payments. (element `foot.oblig`)
- Two funders giving to the same organisation does not mean either paid the other, and none of these records shows what any organisation did with either sum. (element `foot.twofunders`)
- Pipe widths are USAspending's prime obligations (net of de-obligations; subawards never added; contracts not shown). Colors split each pipe's reached part by the shares of ForeignAssistance.gov's obligations on the same award numbers ($163.02 billion there against USAspending's $153.57 billion on the awards found): the two records differ in kind. For some organisations they differ widely: Catholic Relief Services $5.86 billion in ForeignAssistance.gov against $3.89 billion in USAspending on the awards found. (element `foot.records`)
- The government's two records do not agree award by award. ForeignAssistance.gov lists food-aid lines named 'Title II' under the same award numbers, which USAspending's award records do not carry. So for food-aid organisations its sums run higher. (element `foot.titleii`)
- Each organisation's USAID figure is a floor: USAspending prints some of its awards under names or countries the match did not cover (Gavi $0.17 billion). (element `foot.floor`)
- USAID: fiscal years 2001 to 2025. Gates Foundation: grants dated 1994 to 2026 (its list as updated Dec. 1, 2026); $851,403,951 of the 848 organisations' committed total is dated before October 2000. A grant is dated by the month it was committed. (element `foot.years`)
- The International Finance Corporation, on both lists, is held out on both sides: its USAspending figure carries other funds' money. With it the foundation's side is $54.22 billion. (element `foot.ifc`)
- Each foundation amount is committed to the name as the list prints it; Mercy Corps is on the list as "Prosper Global". The list prints some bodies apart, never added to the named row: a further $1.14 billion under "The GAVI Campaign", a separate body; $1.41 billion to 13 of the World Health Organization's country and regional offices; $155.2 million to "FHI Solutions LLC". Two more are on both lists themselves and are counted among the other 827: the "International Development Association" ($216.7 million) and the United States Fund for UNICEF ($2.14 billion). (element `foot.names`)
- Tag: the USAID Files print an award number of Family Health International (72061121LA00002) on the data sheet of an activity the catalogue lists (Open Spaces, Zambia; "Disinformation Activity Data Sheet", p. 101); the award is $11.4 million on USAspending; the tag says nothing of its other awards, and the award is not summed. (element `foot.files`)
- The post this figure follows counts 621 organisations. Matched here by name with place: 848, a floor. (element `foot.621`)
- Sources: USAspending.gov assistance award files (USAID); ForeignAssistance.gov, the complete file built September 2, 2026; the Gates Foundation's Committed Grants Database, updated Dec. 1, 2026. Matched by name with place and counted by script. (element `foot.src`)

## What the figure does not show
- What any organisation did with either funder's money: the records show obligations and commitments, not what was done.
- Money paid out: USAID's side is obligations and the foundation's side commitments; neither is a payment.
- That either funder paid the other, or acted with the other.
- Organisations matched only as candidates (grade B) or listed for review (grade C): they are in
  `record/inputs/MATCH_PAIRS.tsv` and are not counted.
- What any document of the USAID Files says about an organisation's work.
- Any revision of a source after the date saved in `sources.tsv`.
