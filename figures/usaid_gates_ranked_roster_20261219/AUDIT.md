# What the checks cover

The computation starts from the accepted recipient identities. The checks establish arithmetic and correspondence to the supplied records. They do not identify every possible alias, establish a transfer between funders or establish what a recipient did.

## Single summary picture

The [summary checks](summary/AUDIT.md) and [summary reproduction instructions](summary/REPRODUCE.md) cover the single picture separately. Its command rebuilds six files, checks the seven statements against the drawing records and exercises the failures in the summary's own list. The [summary input table](summary/data/entry_inputs.tsv) gives the parent file hashes. The following sections cover the four roster pictures and the additional statements.

## From the saved sources

The optional programs in REPRODUCE.md read saved files. build/recount.py compared 26 government ZIPs and both bulk CSV files with the byte counts and hashes in sources.tsv. The ZIPs supplied 103,054 distinct USAID prime transaction keys through FY2026. Only fiscal years 2001 through 2025 set the displayed amounts. The Grants file contained 42,796 grants. The accepted name and country pairs linked 11,704 grants in 861 grantee groups. The ForeignAssistance file held 3,990,705 rows, of which 983,818 were USAID-managed obligations in the fiscal years used here. The full category comparison covers those rows.

build/check_bulk.py printed these results on the saved files.

~~~text
Cells 19855 by table {'GATES_GRANTEES': 3444, 'ORG': 15344, 'ORDER': 847, 'TOTALS': 220} matched awards 10649
Differences 0 by field {}
~~~

The last count in the first output line is recipient and award-number pairs. Several recipients can share one award number. The checks recompute net obligations, linked amounts, recipient categories, rank order, group amounts and shares, and grant counts, dates and totals.

build/subsources.py printed the following for the saved subaward responses.

~~~text
Pages 484 reports 47297 subrecipient units 704 found 704 matched reports 8395
~~~

build/separate_names.py printed these results on the dated grant file.

~~~text
Subset 2340 grant IDs, WHO offices 13 listed commitments 1413880646 matched grants before October 2000 139
Grants naming Ukraine in a listed field 4 IBRD 0
~~~

The grant subset includes the related names discussed in LIMITS.md and earlier commitments for all accepted matches. The same grant can belong to both sets. Counting by grant ID prevents adding it twice. A field search is limited to the words in this edition of the grant list.

The comparison checks the accepted name and country pairs. An occurrence of the same name and country does not settle every possible entity question.

## Corrections carried into these figures

- Three UNAIDS award numbers have additional records with an M suffix. The category calculation includes them. The matched share for UNAIDS is 100.0%. Its category-file obligations are $1,251,688,642.00, including $1,250,459,999.24 in Health.
- The source record for the World Bank grouped seven awards under an agricultural research label. Two name the Consultative Group to Assist the Poor. The corrected display label is "Research and CGAP awards". Five awards concern research and two concern CGAP. Natural resources are among the subjects of one research award. The bank's share of the seven and the overall totals remain unchanged.
- The FY2012 ZIP prints ORGANISATION where the earlier transaction extract uses ORGANIZATION. The two French recipient rows have matching keys, identifier EEGWTBHFNYA4, DUNS 132220443 and submitted name. The check reconciles only those two keys. It preserves both spellings in OECD_VARIANTS.tsv and excludes the other country code.
- The group below rank 40 includes positive, zero and negative balances. It stays whole in both totals. Holding out the International Finance Corporation leaves 847 organizations. The figures use that same population on both sides.

## From the data to the pictures

The command in REPRODUCE.md runs build/check.py, build/check_claims.py and build/self_test.py. The claims check calls build/claims.py for the figure statements. Its expected output is given there. Every mark in elements.tsv links to its instruction in record/drawing.tsv. Each data mark links to entries in record/record.tsv or record/additional.tsv. Text boxes are checked for overlap and visible ink. Bar lengths and colors are checked at the saved resolution. The checks do not interpret the meaning of every sentence.

build/self_test.py prints this list with its --list option. A crash does not count as detecting a planned fault.

1. Use the commitments including the IFC.
2. Add a fiscal year.
3. Change the name of the second recipient.
4. Omit CGAP from the seven-award subtotal.
5. Give the Ukraine line an unsupported description.
6. Change a required sentence.
7. Put the partner-name rate against the other government total.
8. Omit the linked amount from the partner-name evidence.
9. Lose the negative sign.
10. Round the positive Multi-sector comparison to zero.
11. Restore the old reference.
12. Omit a rank.
13. Supply a missing source key.
14. Change the count of positive balances.
15. Make the direct Global Fund bar too long.
16. Reduce an explanation below the type floor.
17. Place a page number outside the image.
18. Add curly quotation marks.
19. Use a color outside the figure palette.
20. Omit the U.S. fund from the remaining matches.
21. Shift the pre-period boundary.
22. Lose the Title II distinction.
23. Omit the place comparison.
24. Turn the sector name into an unsupported description.
25. Misstate the separate WHO entries.
26. Collide the count with its explanation.
27. Restore the old tall first image.
28. Use an unsupported dollar amount in a factual statement.
29. Give the held organization a rank.
30. Change a printed number and compare the resulting pixels.

## The additional comparisons

The checks in build/check_claims.py compare all 40 organization keys with the numeric ranks in the input and sum the corresponding groups in GATES_GRANTEES_848.tsv. The calculation keeps the key, commitment total and grant count. The first 40 organizations cover 41 printed names and 2,931 grants. At rank 21 the two names for Global Communities have the same country and website host. The notes list the two entries separately.

The subrecipient comparison checks the 704 unit records against the page index and the accepted names. It distinguishes matches with a prime unit from those with only subrecipient evidence. The latter group has 339 organizations. Their Gates commitments total $5,536,770,381. The check keeps the U3 identity evidence separate from both dollar series.

The signed action file for the World Food Programme contains 2,208 positive actions, 1,489 zero actions and 327 negative actions. The program checks source IDs, fiscal years, dates, recipient names and country codes against the accepted scope. It adds the signed values and compares the net with the second ranked organization. The separate source recount rebuilds the transaction file from the ZIPs.

For the statements in TEXT_CLAIMS.tsv the program compares source identifiers and record references, recalculates the amounts and differences, and checks the numerical text and selected phrases. The principal checks cover both groups below rank 40, the change in the Gates comparison and the linked denominator for Humanitarian Assistance. The checks cannot settle every interpretation of a sentence.

build/check_claims.py prints this list with its --list option. Each change must produce the specified finding.

1. Add a column to the grant table.
2. Drop the last grant row.
3. Repeat one grant row in place of another.
4. Change one commitment total.
5. Change one grant count.
6. Omit the full name of Catholic Relief Services from the notes.
7. Give the two entries at rank 21 different website hosts.
8. Omit the shorter of the two rank 21 entries from the notes.
9. Move a signed action past the fiscal cutoff.
10. Omit a negative action.
11. Add one dollar to a positive action.
12. Omit a claim.
13. Replace the reference for a claim.
14. Replace the positive-only calculation with the full comparison.
15. Use the amount before the IFC exclusion.
16. Append a number with no support.
17. Treat the subaward index as a monetary source.
18. Omit the subaward examples for one match.
19. Stop the identity evidence before the saved part of FY2027.
20. Omit a commitment to one organization matched only as a subrecipient.
21. Omit U3 from the population comparison.

audit: incomplete The final pictures and any accompanying text still need a separate reader's confirmation.
