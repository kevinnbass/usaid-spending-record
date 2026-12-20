# usaid-spending-record

Figures drawn from the U.S. government's spending files. Each folder under `figures/` holds the figure, the record behind
every mark, its sources (address, date saved, sha256), the scripts that rebuild it, a table of every element drawn, the
factual sentences placed with it, what was compared with what, and its limits.

## What the dollars are
Every USAID dollar here is an obligation (money committed in USAID's books, not money paid), from the government's own
files as each folder's `sources.tsv` names them: ForeignAssistance.gov's complete file as the site built it on
September 2, 2026 (all six figures), and USAspending.gov's award files (the three figures with the Gates Foundation). The
Gates Foundation's amounts are commitments, from its Committed Grants Database as saved Dec. 6, 2026.

No dollar here is tied to an activity that a document of the USAID Files describes. Those documents, their catalogue and
their analysis have their own home, the repository github.com/kevinnbass/usaid-files-analysis. Where a figure here tags
an award number that such a document prints (the media label, two awards; the trace map, one), the amount beside it is
that award's obligations in the government's records, by number only, not the cost of what the document describes.

## Figures
### USAID and the Gates Foundation: the 848 organisations on both lists, traced
Status: posted (see POSTED.md)

![USAID and the Gates Foundation: the 848 organisations on both lists, traced](figures/usaid_gates_trace_map/trace_map.png)
USAID obligated $177.30 billion in fiscal years 2001 to 2025 to the 847 organisations drawn that are also on the Gates Foundation's list of committed grants, which commits $54.17 billion to them (the International Finance Corporation held out on both sides; 848 organisations are on both lists). Five lines hold $100.35 billion of USAID's side, 56.6%.

Folder: [figures/usaid_gates_trace_map/](figures/usaid_gates_trace_map/) (`REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`).

### USAID and the Gates Foundation: the 40 largest organisations on both lists, ranked
Status: placed, not yet posted

![image 1](figures/usaid_gates_ranked_roster/ranked_roster_1.png)
![image 2](figures/usaid_gates_ranked_roster/ranked_roster_2.png)
The 40 organisations on both lists with the most USAID obligations hold 90.4% of the $177.30 billion; for 23 of them the government's largest category is Health, for 13 Humanitarian Assistance. The other 807 are one row.

Folder: [figures/usaid_gates_ranked_roster/](figures/usaid_gates_ranked_roster/) (`REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`).

### Organizations in the USAID and Gates Foundation records
Status: not yet posted

![summary](figures/usaid_gates_ranked_roster_20261219/summary/summary.png)
![image 1](figures/usaid_gates_ranked_roster_20261219/ranked_roster_1_of_4.png)
![image 2](figures/usaid_gates_ranked_roster_20261219/ranked_roster_2_of_4.png)
![image 3](figures/usaid_gates_ranked_roster_20261219/ranked_roster_3_of_4.png)
![image 4](figures/usaid_gates_ranked_roster_20261219/ranked_roster_4_of_4.png)
Of 847 ranked organizations, the first 40 by net USAID prime assistance obligations account for 90.4% of those obligations and 49.6% of the Gates Foundation's listed commitments to the group. Both totals exclude the International Finance Corporation; the two lists have at least 848 matches.

Folder: [figures/usaid_gates_ranked_roster_20261219/](figures/usaid_gates_ranked_roster_20261219/) (`REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`, `FIGURE_NOTES.txt`); its one-picture summary has its own folder, [figures/usaid_gates_ranked_roster_20261219/summary/](figures/usaid_gates_ranked_roster_20261219/summary/) (`REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`). Its factual sentences are in three tables: [claims.tsv](figures/usaid_gates_ranked_roster_20261219/claims.tsv) (the four roster pictures), [summary/claims.tsv](figures/usaid_gates_ranked_roster_20261219/summary/claims.tsv) (the summary) and [TEXT_CLAIMS.tsv](figures/usaid_gates_ranked_roster_20261219/TEXT_CLAIMS.tsv) (additional sentences). It is a new folder; the earlier roster above stays as it is.

### USAID's money under the government's media label, fiscal years 2001 to 2025
Status: placed, not yet posted

![image 1](figures/usaid_media_label/figure_1.png)
![image 2](figures/usaid_media_label/figure_2.png)
USAID obligated $1.23 billion in fiscal years 2001 to 2025 under International Purpose 15153, "Media and free flow of information", 0.25% of all it managed; 32.7% was obligated to two partners, and for 27.3% the file withholds the partner's name.

Folder: [figures/usaid_media_label/](figures/usaid_media_label/) (`REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`).

### USAID's largest implementing partners, fiscal years 2001 to 2025
Status: placed, not yet posted

![image 1](figures/usaid_largest_partners/figure_1.png)
![image 2](figures/usaid_largest_partners/figure_2.png)
Every dollar obligated for activities USAID managed in fiscal years 2001 to 2025, $483.2 billion, by the partner the file names: 47.7% to the 40 largest named bodies; for 18.0% the file withholds the partner's name; the U.S. government's own agencies stand apart ($42.8 billion).

Folder: [figures/usaid_largest_partners/](figures/usaid_largest_partners/) (`REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`).

### USAID's money by the government's own categories, fiscal years 2001 to 2025
Status: placed, not yet posted

![image 1](figures/usaid_by_category/figure.png)
![image 2](figures/usaid_by_category/figure_2.png)
USAID's obligations of fiscal years 2001 to 2025, $483.2 billion, by the government's own US Categories (Health is the largest, $140.8 billion). In fiscal 2023, $16.1 billion was filed under one sector, Macroeconomic Foundation for Growth, against $9.4 billion under Humanitarian Assistance.

Folder: [figures/usaid_by_category/](figures/usaid_by_category/) (`REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`).

## What the figures do not say
Obligations are commitments in USAID's books and the foundation's amounts are commitments: neither is money paid. Two
funders giving to the same organisation does not mean either paid the other. None of these records shows what any
organisation did with the money. Categories are the government's own labels of how an activity was filed, not what was
done. Each figure's `LIMITS.md` gives every limit the figure prints, word for word.

## More
[REPRODUCE.md](REPRODUCE.md) to check the tree and rebuild each figure; [AGENTS.md](AGENTS.md) for the layout and how to
trace a number; [POSTED.md](POSTED.md) for which figure has been posted; [NOTICE](NOTICE) for the terms.
