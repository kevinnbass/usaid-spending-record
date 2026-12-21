# REPRODUCE

Directions to check this tree and rebuild its figures. From the top of the tree:
```sh
sha256sum --quiet -c MANIFEST.sha256
```
It prints nothing when every file is as listed, and exits 0.

Each figure rebuilds from its own folder; its `REPRODUCE.md` gives the build the bytes were made with, the commands in
order, the lines they print, the tolerance for another machine, the dialect of every table and every file:
- `figures/usaid_gates_trace_map/REPRODUCE.md`
- `figures/usaid_gates_ranked_roster/REPRODUCE.md`
- `figures/usaid_media_label/REPRODUCE.md`
- `figures/usaid_largest_partners/REPRODUCE.md`
- `figures/usaid_by_category/REPRODUCE.md`
- `figures/usaid_gates_ranked_roster_20261219/REPRODUCE.md` (its one-picture summary: `figures/usaid_gates_ranked_roster_20261219/summary/REPRODUCE.md`)
- [Ukraine agreement 72012118CA00001](figures/usaid_ukraine_subgrants_72012118ca00001/REPRODUCE.md) uses the bundled search archive, saved award detail and two PDFs. From that figure’s directory, run `python3 -I -B build/reproduce.py`. It compares 17 files byte for byte. The optional `--pages` check accepts a complete set of the original saved response pages.

Three of them (the media label, the largest partners, the categories) also rebuild their tables from ForeignAssistance.gov's
complete file (3.75 GB, not included): their step "From the government's file" says how. The roster of
`usaid_gates_ranked_roster_20261219` gives an optional recount from the original files under its step "Original data".

## Every file at the top
| file | what it is |
|---|---|
| `README.md` | the figures, what the dollars are, what the figures do not say |
| `REPRODUCE.md` | these directions |
| `AGENTS.md` | the layout, the commands, how to trace a number to its source |
| `llms.txt` | a short index of the tree |
| `POSTED.md` | which figure has been posted, and the files it equals |
| `NOTICE` | the sources and the terms |
| `.gitignore` | what a rebuild writes, and the downloaded file, which git does not keep |
| `MANIFEST.sha256` | the sha256 of every other file of the tree |
| `figures/` | one folder per figure |
