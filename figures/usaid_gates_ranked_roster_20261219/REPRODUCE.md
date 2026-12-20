# Reproduce the comparison and the roster

## Single summary picture

Follow the [summary instructions](summary/REPRODUCE.md) from within the `summary` folder. Its command rebuilds one picture, the labels, the statements, the drawing records, the group totals and the organization table. The [input inventory](summary/data/entry_inputs.tsv) names the parent files used in those calculations. Its first ten rows identify the full copies. The other rows identify the sources of selected values or lines. The summary gives subrecipient identity evidence its own column.

The [summary checks](summary/AUDIT.md) start from those tables. For a recount against the original files, use the instructions under “Original data” below. The [full figure notes](FIGURE_NOTES.txt) and [roster limits](LIMITS.md) cover the four pictures and supply the passages in [the summary source lines](summary/data/basis.tsv).

## Four roster pictures

Return to this folder, one level above `summary`. The two builds have separate output directories. The command below rebuilds the roster and checks the additional factual sentences. It leaves the separate summary build to its own command.

Start in this folder on Linux with Python 3.14.4 and Pillow 12.1.1 built with FreeType 2.14.2 and RAQM 0.10.4. The variable fonts fonts/inter.woff2 and fonts/newsreader.woff2 are included with their SIL Open Font License 1.1 texts in fonts/inter-license.txt and fonts/newsreader-license.txt. The Pillow version is also listed in build/requirements.txt. Rendering uses Newsreader for headings and large numbers and Inter for the rest. Other font engines, Pillow builds and PNG compressors may change pixels or bytes. The comparison requires matching bytes.

Run the following once with a fresh output directory. The command reads only files in this folder.

~~~sh
python3 -I -B build/reproduce.py rebuilt
~~~

The expected output is

~~~text
Rank check passed for 847 of 848 matches. IBRD evidence includes 91 actions across seven awards.
Mark check passed for 524 marks including 349 text elements and 47 bars.
Identical rebuilt files 11
Grant calculation 40 organizations 41 printed names 2931 grants 26846943376 committed USD
World Food Programme signed actions 4024 net USD 34216335664.78
Supported figure statements 29 additional factual statements 24
Additional deliberate faults detected 21
Deliberate faults detected 30
Reproduction passed.
~~~

The program rejects a directory that already exists. For a second attempt, give it a different output directory. An interrupted copy can stay where it is.

## What the command reads and writes

1. build/make_record.py reads the checked input tables and builds record/record.tsv and record/story_counts.json. The first file gives each value, its calculation and its source row. Some historical labels and quantities here document the inputs. The current display names are in record/additional.tsv.
2. [build/make_matched.py](build/make_matched.py) writes [record/matched_organisations.tsv](record/matched_organisations.tsv) using the name, location and identity decisions in the input tables. It keeps the original pair grades. The `source_ids` field identifies the two dollar series. U1 and U2 supply the USAID prime assistance obligations and G1 supplies the Gates commitments. See LIMITS.md for the four additional identity decisions.
3. build/details.py checks the match rows against the category inputs, computes the remainder by sign, the shares and the labels, and writes record/additional.tsv and record/categories_by_rank.tsv. The latter keeps each of the nine categories and the named sector separate by recipient.
4. build/layout.py writes record/drawing.tsv. Each instruction specifies the element, its visible text or mark, its source keys, bounds, color and type. Shape and spacing checks precede output.
5. build/build.py reads that drawing table. It writes ranked_roster_1_of_4.png, ranked_roster_2_of_4.png, ranked_roster_3_of_4.png, ranked_roster_4_of_4.png and elements.tsv. The last file records the actual drawing calls, including bars, track lengths, labels and decorative rules.
6. build/check.py checks the ranking, the dollar and percentage labels, source links, bank components, type bounds, overlay collisions and selected pixels from the saved images. The reproduction program compares all generated files against those in this folder. build/self_test.py exercises the figure faults listed in AUDIT.md.
7. build/check_claims.py uses build/claims.py to compare the selected names and numbers in claims.tsv with their cited rows and marks. It also reads TEXT_CLAIMS.tsv, checks its cited keys, compares its numbers and selected wording, and calculates the supporting amounts. It tests changed copies in memory. The last column gives the scope of claims that depend on a preceding comparison.

In [TEXT_CLAIMS.tsv](TEXT_CLAIMS.tsv), U1 and U2 refer to the corresponding sets of fiscal-year files in [sources.tsv](sources.tsv). U3, F1 and G1 are individual source identifiers. The `source_ids` in this table also cover the identities used to select a group. F1 supplies the separate ForeignAssistance.gov categories. References in `rests_on` point to the id column in record/record.tsv and record/additional.tsv, to the element column in elements.tsv, or to the named identity and transaction files. For a name written more than one way, read FIGURE_NOTES.txt together with LIMITS.md.

## How to identify the 339 subrecipient matches

The U3 index covers fiscal 2008 through the saved part of fiscal 2027. Its records provide identity evidence only. The USAID amounts in the comparison cover fiscal years 2001–2025 and exclude subaward amounts.

In [USASPENDING_UNITS.tsv](record/inputs/USASPENDING_UNITS.tsv), take the distinct `row_id` values with `relationship` equal to `sub`. Remove any that also appear with `relationship` equal to `prime`. Join the remaining keys to the table of all matches. The 339 organizations have zero net prime obligations in the comparison and $5,536,770,381 in Gates commitments.

For each subrecipient name, match the key, unit and country code in [SUBRECIPIENTS.tsv](record/inputs/SUBRECIPIENTS.tsv). The `source_id` links to [SUBAWARD_PAGES.tsv](record/inputs/SUBAWARD_PAGES.tsv) and `result_position` gives the one-based row in that response. For example, the record for PPHI SINDH has a subaward date of October 14, 2026. That date falls in fiscal 2027.

## How to compare the ranked groups

To check the comparison, sort record/matched_organisations.tsv by the numeric rank and skip the one blank rank. Include the bank once. The field in_totals alone would omit the bank in this table. Compare ranks 1–40 with 41–847. Repeat after keeping only strictly positive USAID net amounts in ranks 41–847. In each calculation keep the same organizations in both columns. Each Gates commitment remains separate from the USAID amounts. Round only after addition and division.

For the last roster picture use the linked government category total in `STRIP:shared:TOTAL reached by award number:usd`. It sums the nine categories rounded to cents. The separate sum of organization rows in `WHOLE:fa` is two cents lower. The [roster limits](LIMITS.md) explain the two calculations.

The checked tables are inputs. Rebuilding the pictures does not repeat the original entity decisions or read gigabytes of external source data. The scripts below support a separate numerical recount using the dated files.

## Original data

The 26 USAspending source records U1 and U2 in sources.tsv identify the USAID assistance files. U1 points to the FY2007 through FY2026 ZIPs. U2 points to the six earlier ZIPs in sources/ and the accompanying request descriptions. The category file F1 and grant file G1 change over time. Check the byte count and SHA-256 before using a later download. U3 names the index of the saved subaward responses. Each indexed page has its own byte count and hash in record/inputs/SUBAWARD_PAGES.tsv. Current responses may differ.

For an optional recount, call build/recount.py with four positional arguments in order. Supply a directory containing the files in the U1 rows, in one FYyyyy subdirectory per fiscal year, the Gates CSV, the ForeignAssistance CSV and a new output directory. The program reads the included U2 files as well. It checks each source size and hash before completing the corresponding phase. The output directory holds prime.json, gates.json, foreign.json and world_food_programme.json. Compare the latter with record/world_food_programme.json. This file maps each assistance_transaction_unique_key to a record with the source ID, fiscal year, action date, award number, recipient, country and signed obligation. The selection uses the prime units for R0002 in USASPENDING_UNITS.tsv, USAID awarding agency code 072, a nonempty normalized award ID and fiscal years 2001–2025. Sum federal_action_obligation across those keys, including negative values. An incomplete pair of prime and action files requires a fresh directory. Completed phases are reused, so use a new directory if any input changes. Give that directory to build/check_bulk.py as its first argument. An optional second argument names a fresh TSV file for the cell comparisons.

To repeat the grant-name comparison, give build/separate_names.py the G1 CSV and a new output filename. Compare that file with record/inputs/SEPARATE_NAMES.tsv. The program checks grant IDs, groups printed names and compares the date of each earlier grant with October 2000. The subset omits unrelated grants. Its record_after_header column starts at one after the column headings, excluding the update line.

For the saved subaward pages, build/subsources.py takes the page directory and a new output directory. The page directory contains one FYyyyy folder per fiscal year, p0001.json and following pages and a DONE file whose first word is the page count. Requests to the public search endpoint were for subawards of USAID as awarding agency, assistance types 02 through 11, one fiscal year of subaward dates per query, ordered by descending subaward amount, 100 rows per page. The query continued from the last record of each page. The program reads files already saved and makes no requests. Compare SUBAWARD_PAGES.tsv and SUBRECIPIENTS.tsv with their namesakes in record/inputs/.

## Data tables

Two files in record/inputs/ are plain tab-separated text. GATES_GRANTEES_848.tsv and TOTALS_checked.tsv use one row per line, with literal quotation marks. Every other TSV uses tab-separated fields with CSV quoting. All are UTF-8.

The input tables in record/inputs/ serve the following purposes.

- ORG_CATEGORY_checked.tsv and TOTALS_checked.tsv give the recipient and group category amounts, the agency amounts and the award-number joins. The prior values beside corrected cells document the UNAIDS change.
- ACTIVITIES_TOP_checked.tsv contains leading activities for reference. The first activity fields pass into the data record and do not appear in the four pictures.
- GATES_GRANTEES_848.tsv gives the grant-list groups. GATES_SIDE_checked.tsv contains only reader_org, committed_total_reader and n_grants for ranks 1–40. Join reader_org to the row_id in record/matched_organisations.tsv. Split gates_ids on spaces and sum committed_usd and n_grants over the corresponding gates_id rows in GATES_GRANTEES_848.tsv. Rank 21 has two spellings. ORG_CHECKS.tsv and MATCH_PAIRS.tsv preserve the identity evidence.
- SEPARATE_NAMES.tsv gives grant IDs for the separately listed grantees and the earlier grants used in the qualifications. A row can serve both purposes. The grant ID is counted once. This table does not increase either column on the pictures.
- USASPENDING_UNITS.tsv lists the recipient names and country codes for the accepted matches. SUBRECIPIENTS.tsv gives a saved page and row for each matched subrecipient unit. The page index U3 supplies its hash.
- BANK_ALL_YEARS_AWARDS.tsv and BANK_ALL_YEARS_TRANSACTIONS.tsv retain the full seven-award check. BANK_SEVEN_AWARDS.tsv and BANK_SEVEN_TRANSACTIONS.tsv retain the earlier annual-archive subset for comparison. Only the full version governs the caption.
- OECD_VARIANTS.tsv resolves two transaction keys whose standardized names use different spellings.
- WORDING.tsv records definitions, category language and name qualifications. Its fragments are historical source notes. The drawing table carries the displayed wording. The combined arithmetic for the two separately listed PATH grantees in the historical notes and in record/additional.tsv is a calculation check only. Neither amount enters rank 32. The two individual amounts and their names are in FIGURE_NOTES.txt and LIMITS.md.

FILE_SIZES.tsv gives byte counts for the payload. MANIFEST.sha256 gives SHA-256 hashes for that inventory and the payload. Both include the entire summary folder, including its own [size table](summary/FILE_SIZES.tsv) and [hashes](summary/MANIFEST.sha256). The summary instructions describe the files and table formats there. README.md links the pictures and inventories the additional factual statements and transaction records. LIMITS.md and FIGURE_NOTES.txt record the interpretation. AUDIT.md describes the checks.
