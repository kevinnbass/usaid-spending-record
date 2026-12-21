# AGENTS

## Layout
- `figures/<slug>/`: one folder per figure, complete in itself: the image(s), `elements.tsv` (every string drawn, with the
  record rows it rests on), `claims.tsv` (the factual sentences placed with the figure, with the rows behind each),
  `record/` (the rows behind every mark and the input tables they are computed from), `sources.tsv`, `build/` (the
  scripts), `REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`, `MANIFEST.sha256`.
- `figures/usaid_gates_ranked_roster_20261219/` also holds `FIGURE_NOTES.txt`, `TEXT_CLAIMS.tsv` (additional factual sentences, with the rows behind
  each), `fonts/` (Inter and Newsreader, with their SIL Open Font License 1.1 texts) and `summary/`, the one-picture summary,
  complete in itself (`summary.png`, `ALT.txt`, `elements.tsv`, `claims.tsv`, `groups.tsv`, `organizations.tsv`, `data/`,
  `build/`, `fonts/`, `REPRODUCE.md`, `AUDIT.md`, `LIMITS.md`, `MANIFEST.sha256`).
- Figures: `usaid_gates_trace_map`, `usaid_gates_ranked_roster`, `usaid_media_label`, `usaid_largest_partners`, `usaid_by_category`, `usaid_gates_ranked_roster_20261219`, `usaid_ukraine_subgrants_72012118ca00001`.
- The Ukraine folder includes `card.png`, `ALT.txt` and `marks.tsv`. Its `record/record.tsv` identifies the sources behind the drawing and the claims. `record/inputs/search.zip` contains the saved agreement keys and complete matching search pages. `record/windows.tsv` compares two overlapping 2022 windows. These are reported subgrant amounts. Keep the earlier Gates roster’s identity-only use of the search index unchanged.

## Commands
Each figure's `REPRODUCE.md` gives its commands and the lines they print; run them from the figure's folder. Every
folder has `build/check_claims.py` and `build/self_test.py`; the summary of
`usaid_gates_ranked_roster_20261219` has its own `build/self_test.py`, run from `summary/`.

## Trace a number to its source
1. Find the text or mark in `elements.tsv` and follow `record_ids` where present. For the trace map use `source`, and for the one-picture roster summary follow `groups`, `reader_lines` and `sources`.
2. Find those ids in the folder's record table (`record/record.tsv`, or `record/figure_record.tsv` for the categories):
   the value, and where it comes from.
3. Follow it into `record/inputs/` or `record/pass/` (the tables computed from the sources), or `record/` itself for the
   largest partners.
4. `sources.tsv` gives the public file it comes from, with its sha256; `REPRODUCE.md` gives the rules that compute a row.

## Never
- Never change an image, a record or an elements table by hand: change an input or a script, rebuild and compare.
- Never call an obligation or a commitment a payment, or say either funder paid the other.
- Never read a table in the other dialect: each `REPRODUCE.md` says which tables use csv quoting.
