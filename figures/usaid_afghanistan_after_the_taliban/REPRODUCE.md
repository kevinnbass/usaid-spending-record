# The rules behind the card

- The numbers are USAID's rows for Afghanistan in the government's own file (`tables/afghanistan_rows.tsv`). "Committed" is what the file calls obligations.
- The large number is fiscal years 2022 to 2025: $2,490,190,880. Fiscal 2022 began on October 1, 2021, six weeks after Kabul fell. The six weeks before are in fiscal 2021 and are not in the number.
- This is money for Afghanistan, not money to the Taliban. $1,852,909,983 of it, 74.4%, is filed as humanitarian assistance.
- "Name of the partner redacted" is every row in which the file prints a label with the word "Redacted" in place of a name: $1,647,746,025 since fiscal 2022, 66.2%. The file does not show who took a name out, when, or why.
- The bar is the whole sum in two parts, true to $1,647,746,025 and $842,444,855.
- "Names were redacted before Kabul fell, too": in most years from 2008 to 2021 the file has no partner's name for more than half of the money for Afghanistan (`tables/by_year.tsv`, every year since 2001).
- In fiscal 2025 more was taken back than committed, -$4,420,303. It is part of the large number.
- `page/CUT.png` is a cut from the Testimony of the Special Inspector General for Afghanistan Reconstruction, SIGAR 23-22-TY, page 4. Three whole lines, rendered from the PDF at 432 dots an inch, nothing set anew. The tint marks: "State and USAID have instructed their employees not to talk to SIGAR". The hash of the file and the place of the cut are in `page/CUT.json`, the words are in `tables/inspector_general.tsv`, where the document comes from is in `sources.tsv`.

`build/count.py --check` adds up the tables against each other. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
