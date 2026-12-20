# Organizations in the USAID and Gates Foundation records

Of 847 ranked organizations, the first 40 by net USAID prime assistance obligations account for 90.4% of those obligations and 49.6% of the Gates Foundation's listed commitments to the group.

The two lists have at least 848 matches. Both totals exclude the International Finance Corporation because its USAspending entry includes money for other funds. That leaves 847 organizations in the ranking.

The ranking uses USAID obligations for fiscal years 2001–2025. The foundation's list covers grants dated 1994–2026 and was updated December 1, 2026. Neither column establishes payment, a transfer between funders, joint work or how a recipient used the money.

## Start with the comparison

[Open the single summary picture](summary/summary.png) or [read the labels in order](summary/ALT.txt). The two bars use the same 40 organizations and different dollar totals. Ranking by USAID obligations selects for large USAID amounts.

Of the 847, 339 matched only as subrecipients. They contribute zero in net USAID prime obligations and $5,536,770,381 in Gates commitments. The USAID column excludes all reported subaward amounts.

The [summary statements](summary/claims.tsv) point to the picture's [labels and marks](summary/elements.tsv). The [group totals](summary/groups.tsv) link each calculation to the [individual organizations](summary/organizations.tsv). The summary has [its own reproduction instructions](summary/REPRODUCE.md) and [checks](summary/AUDIT.md).

## Read the four roster pictures together

1. [Ranks 1 through 10 and the two shares](ranked_roster_1_of_4.png)
2. [Ranks 11 through 25 and three cases with higher Gates amounts](ranked_roster_2_of_4.png)
3. [Ranks 26 through 40 and the other 807 matches](ranked_roster_3_of_4.png)
4. [The government's categories on linked awards](ranked_roster_4_of_4.png)

The [notes for all four pictures](FIGURE_NOTES.txt) and [limits](LIMITS.md) give the full names, the separate offices, the time periods and the award-number comparison. The 40 organizations have 41 printed grant-list names. Two spellings of Global Communities belong to rank 21. Each grant counts once.

## Why the comparison changes

| Organizations ranked by net USAID obligations | Net USAID prime assistance obligations | Gates commitments |
|---|---:|---:|
| First 40 | $160,271,291,036.61 | $26,846,943,376 |
| Remaining 807 | $17,024,898,951.81 | $27,324,156,971 |
| All 847 | $177,296,189,988.42 | $54,171,100,347 |
| Of the remaining 807, the 451 with positive net obligations | $17,025,332,260.81 | $19,459,185,319 |

The last row is a subset. The main comparison includes all 350 zero balances and six negative balances. The six negative balances lower the USAID total by $433,309. The zeros leave that total unchanged.

The World Food Programme ranks second. Its $34,216,335,664.78 in net USAID obligations exceeds twice the amount for the 807 below rank 40 by $166,537,761.16. Counting only the 451 with positive net obligations below rank 40 leaves a difference of $165,671,143.16.

The Gates comparison reverses. The full 807 account for $477,213,595 more than the first 40. Restricting the comparison to organizations with positive net USAID obligations puts the first 40 ahead by $7,387,758,057.

## Check the records

- The [table of all matches](record/matched_organisations.tsv) includes the excluded International Finance Corporation. Sort on the numeric rank. The ranked World Bank entry already includes its five components.
- The table's `source_ids` field identifies the two dollar series. U1 and U2 supply the USAID obligations and G1 supplies the Gates commitments. [Subaward records indexed as U3](record/inputs/SUBAWARD_PAGES.tsv) supply identity evidence through the saved part of fiscal 2027. [These instructions](REPRODUCE.md) show how to identify the 339 matches using [the reported subrecipients](record/inputs/SUBRECIPIENTS.tsv) and [the list of prime and subrecipient names](record/inputs/USASPENDING_UNITS.tsv).
- [The category table](record/categories_by_rank.tsv) gives the first 40 and each bank component. [The seven-award detail](record/inputs/BANK_ALL_YEARS_AWARDS.tsv) distinguishes research and CGAP.
- [The grant calculation](record/inputs/GATES_SIDE_checked.tsv) gives the organization key, commitment total and grant count for each of the first 40. [The grant-list names](record/inputs/GATES_GRANTEES_848.tsv) supply the underlying names and amounts.
- [The World Food Programme actions](record/world_food_programme.json) give the 4,024 signed transactions behind the net figure. Positive actions total $35,034,356,572.00 and reductions total $818,020,907.22.
- The [roster inventory](claims.tsv) covers the 29 claims listed in [the limits](LIMITS.md). The [additional statement table](TEXT_CLAIMS.tsv) gives 24 factual sentences with their supporting calculations and source references. Its first two rows describe the [single-picture comparison](summary/README.md). The last three give other ways to describe the World Food Programme amount. The three inventories cover some of the same facts.
- [Source locations](sources.tsv), [reproduction instructions](REPRODUCE.md) and [checks](AUDIT.md) describe the inputs and calculations.

## Fonts

This folder includes [Inter](fonts/inter.woff2) and [Newsreader](fonts/newsreader.woff2). Both fonts carry the SIL Open Font License 1.1. See the full licenses for [Inter](fonts/inter-license.txt) and [Newsreader](fonts/newsreader-license.txt). The summary folder includes the same two font files and both license texts. These terms apply to the font files. The repository's terms for code, original tables, text and figures apply separately.

## Open check

The calculation starts from the accepted recipient identities. The final set of pictures, notes and accompanying claims still needs a separate reader's comparison with the source records.
