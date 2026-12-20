# Rebuild the square comparison

Start in this folder with its files in place. The picture uses Linux, Python 3.14.4 and Pillow 12.1.1 with FreeType 2.14.2, RAQM 0.10.4 and zlib 1.3.1. The Pillow version is in `build/requirements.txt`. Use an interpreter or virtual environment with Pillow available in isolated mode. The command ignores packages installed only in the user site directory.

The included variable fonts are `fonts/newsreader.woff2` for the headline and shares and `fonts/inter.woff2` for the other labels. Both carry the SIL Open Font License 1.1. The license texts are `fonts/newsreader-license.txt` and `fonts/inter-license.txt`.

Use a new output directory. The command reads this folder alone and makes no network requests.

~~~sh
python3 -I -B build/reproduce.py rebuilt
~~~

Expected output on the reference build follows.

~~~text
Rendered summary.png 43a7f0197a1803a36cedd55e4e4d7c066cabd8a5b8943875b3b0d9ef599914d6
Organizations 848 groups 6 elements 29
Statements 7 text labels 21 bars 2
Identical rebuilt files 6
Deliberate faults detected 28
Reproduction passed.
~~~

The comparison requires the six outputs to be byte for byte identical. A different font engine or PNG compressor can change the image. Even then the calculated rows, displayed text and geometry should match on the reference type stack. A path already in use is refused. After an interruption, leave the partial directory in place and use a new name.

## What to check

1. `build/reproduce.py` creates the output directory and calls `build/statements.py` to compare the complete input copies and fonts with the hashes in `data/entry_inputs.tsv`. That inventory also records the original files used to extract selected lines. The extracts are included here.
2. `build/amounts.py` reads `data/matched_organisations.tsv`. Sort on numeric `rank_by_usaid_fy2001_2025`. The single blank rank is excluded from both totals. The bank's parent is already counted in the ranking. Filtering solely on `in_totals` would drop it.
3. The same script groups `data/USASPENDING_UNITS.tsv` by organization. It compares each subrecipient unit with `data/SUBRECIPIENTS.tsv` and checks the reported page position against `data/SUBAWARD_PAGES.tsv`. Membership through a subaward supplies an identity only. The prime amount field is `usaid_prime_obligations_fy2001_2025_usd`.
4. Split the matched table’s `gates_ids` on spaces and sum `committed_usd` and `n_grants` across `data/GATES_GRANTEES_848.tsv`. The three fields in `data/GATES_SIDE_checked.tsv` give the same organization key, commitment and grant count for each of the first 40. The script compares the order and values.
5. `data/parameters.tsv` supplies the cutoff, periods, source labels and comparison values. `data/reference.tsv` gives count and amount checks from the roster calculations. The labels beginning L and N in `data/basis.tsv` identify quoted lines in the roster limits and accompanying figure notes. These rows supply the qualifications and checks on the amounts.
6. `build/card.py` writes `organizations.tsv`, `groups.tsv`, `elements.tsv`, `claims.tsv`, `ALT.txt` and `summary.png`. The first two give each organization and the sums and members of each group. The next two record every drawing operation and the supporting statements. The text file transcribes the labels line by line. For each bar, multiply the pixel width of its track by the unrounded share and round once to a whole pixel.
7. `build/check.py` checks the rows, label positions, references, bars and selected image pixels. The statement checks compare the displayed strings and derived shares. `build/self_test.py` uses changed copies in memory to test the failures listed in `AUDIT.md`. The comparison with the six originals uses SHA-256.

All tables are UTF-8 with tab separators. `data/GATES_GRANTEES_848.tsv` has literal quotation marks. The other TSVs use standard CSV quoting. `FILE_SIZES.tsv` covers the payload. `MANIFEST.sha256` adds that size inventory to the list of hashes. `README.md` explains the comparison and `LIMITS.md` lists the table sizes and scope.

## The original sources

`data/sources.tsv` gives the public addresses, saved dates, byte counts and SHA-256 values. A figure rebuild starts from the included organization amounts and accepted identities. The original bulk files are unnecessary for that step.

For a separate source recount, U1 identifies USAspending’s annual agency assistance archives. U2 identifies the six earlier prime transaction files. G1 is the Gates Foundation’s grant list. Use the recorded file hashes, since new versions at the same address can differ. U3 identifies the subaward page index. Its hash refers to the index, and the index contains the saved response hashes. The source references U1 and U2 in the tables refer to all fiscal-year records with those prefixes. The input match table’s source column names the monetary sources. The separate identity column in the rebuilt organization table adds U3 when subrecipients contributed to an identity. The surrounding roster supplies its own route to recount the dated source files.
