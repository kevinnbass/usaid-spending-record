# Comparisons and remaining gaps

[Claims](claims.tsv) · [Drawing elements](elements.tsv) · [Record values](record/record.tsv) · [Mark locations](marks.tsv) · [Source inventory](sources.tsv)

## Agreement and selection

The comparison started with the [USAspending detail](record/inputs/award.json) and 484 saved pages of USAID assistance subaward results. The saved page inventory spans FY2008 through the available part of FY2027. It contains 47,297 results. Each was checked against the full award key, the agreement number and the internal award ID. A match on only one or two keys stops the build.

The 129 matching reports are on 71 pages. The complete saved bodies of those pages are in [search.zip](record/inputs/search.zip). The other 413 pages have their result-level agreement keys in that archive and their sizes and hashes in [sources.tsv](sources.tsv). This allows the selection to be repeated offline. Checking the projection against every field of the 413 remaining page bodies requires those additional saved bodies.

An independent source comparison matched each report’s position, ID, date, amount, two country codes and square coordinates. Both original page crops and the agreement fields were also checked against the saved originals. The count and sum reproduce the USAspending award detail’s `subaward_count` and `total_subaward_amount`. Neither field is a separate payment record.

## What each part of the figure draws from

| Element | Comparison |
|---|---|
| Program and agreement | USAID activity sheet, PDF pp. 96–97, and the prime record’s `fain`. |
| Headline | Count distinct IDs meeting both UA tests. Compare with the count recorded on the agreement. |
| Dollar line | Add each reported Sub-Award Amount once with decimal arithmetic. Compare with the prime record’s subaward total. |
| Squares | Each of three rows has 43 squares. Match every location and ID to the saved page and one-based result in [marks.tsv](marks.tsv). Check every center pixel in the full image and the three smaller versions. |
| Prime table | Compare the recipient name, street, city, state and performance country to the award detail. Capitalization changes for display. |
| Implementing partner | Compare the sheet’s label and value on different pages to the two marked crops. Both original color excerpts remain available. |
| Coverage and payments | Compare the program count in the [NORC review](record/inputs/publication-018.pdf#page=72) with [date windows](record/windows.tsv) as a check on scope. The saved reports record amounts without tracing payments. |
| Source line | Check the first and last Sub-Award Dates and the agreement number. |

The [record table](record/record.tsv) links each fact to its source and field. The [element table](elements.tsv) includes the text, crops, underlines, squares, background, accent mark and rules. The [control tests](build/self_test.py) alter inputs in memory to check that the program detects omissions, repeats, changed cents, wrong country fields, incorrect dates and broken source links. The [rebuild](build/reproduce.py) compares the resulting files byte for byte. These checks establish reproduction of this saved cut only.

## Remaining gaps

The [limits](LIMITS.md) and [open questions](README.md#open-questions) explain why the review’s 49 cannot be reconciled to individual saved IDs and why the amounts cannot establish payments. Neither gap is closed by the count on the prime detail.

audit: incomplete — the dated program roster, matching rules and recipient payment evidence remain outside the saved material.
