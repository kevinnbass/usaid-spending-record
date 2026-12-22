# The rules behind the card

- Every sum is obligations of USAID as the managing agency in fiscal year 2023, October 1, 2022 to September 30, 2023, unless the card says "paid out".
- "Ukraine" is the country name Ukraine: $16,427,310,503. The strong part of its bar is the one activity "Macroeconomic Support", partner World Bank Group: $14,400,000,000.
- "All of Africa" is the file's region "Sub-Saharan Africa" with Algeria, Egypt, Libya, Morocco and Tunisia: $11,768,005,961.
- "World" is the money filed under that name and under no country: $5,459,314,247. Africa with all of it has $17,227,320,208, 4.9% more than Ukraine.
- Paid out in the same year: $16,023,126,315 for Ukraine and $12,148,299,080 for Africa.
- The small bars are the same two sums for each fiscal year from 2001 to 2025 (`tables/by_year.tsv`), on one scale. Ukraine is ahead in 2023 alone, committed and paid out. The closest other year is 2025, Africa ahead by $2,098,383.
- Each sum is rounded by itself, from the exact sum.

`build/count.py --check` recounts the tables. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
