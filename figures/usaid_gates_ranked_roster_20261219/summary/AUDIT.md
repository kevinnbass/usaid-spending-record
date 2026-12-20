# Checks on the square comparison

The checks below run by script. They supply no finding by a human reader.

The command in [the reproduction instructions](REPRODUCE.md) recomputes group membership, signed net amounts and grant sums from the input tables. It compares the selected organizations with the grant calculation and checks that the grant groups are used once. It tests the subrecipient evidence against the supplied unit list and page index. The records use the previously established identities.

The script compares the share and amount labels with the calculations, checks that each graphical element refers to groups and reader lines and tests for text collisions. It checks pixels inside each label, on rules and across each colored bar’s endpoint. It compares all six rebuilt outputs by SHA-256.

These checks start from the included tables. They do not reread the underlying transaction archives, grant CSV or subaward responses. They do not decide the identities anew.

## Deliberate changes tested

The list below comes from the failure tests in `build/self_test.py`. Each changed copy must produce its specific expected finding. An unrelated error stops the run.

- Drop the ranked World Bank by using in_totals.
- Include the International Finance Corporation in the ranking.
- Give the top two organizations the same rank.
- Swap the top two USAID amounts.
- Substitute the longer fiscal window in the first USAID amount.
- Change the first organization’s Gates commitment.
- Use a grantee group twice.
- Change the order of the three-column grant calculation.
- Add an extra field to the grant calculation.
- Change a grant count in the three-column calculation.
- Remove one subrecipient reference.
- Use a page position beyond the saved results.
- Assign prime obligations to an organization matched only through a subaward.
- Change the Gates period.
- Change the USAID period.
- Swap the percentage printed for USAID.
- Change the displayed Gates total.
- Shorten one bar by one pixel.
- Change the common scale.
- Place the source line beyond the image edge.
- Let a heading overlap the source.
- Remove a reader-line reference.
- Give a bar the wrong denominator.
- Omit the subaward exclusion.
- Change the minimum number of matches.
- Replace the limit on payments.
- Change the grant list date.
- Delete a mark.

audit: incomplete The final picture and surrounding record still need a separate reader’s comparison with the source materials.
