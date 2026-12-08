#!/usr/bin/env python3
"""make_matched.py: write record/matched_organisations.tsv (under the output folder; default rebuilt/): one row for each of the
848 organisations on both lists, with USAID's obligations (USAspending, prime awards), the Gates Foundation's committed total
(its Committed Grants Database), the names and places on each list, and the rule that joined them.
Reads only record/inputs/ORG_CATEGORY_checked.tsv, MATCH_PAIRS.tsv, ORG_CHECKS.tsv and GATES_GRANTEES_848.tsv.
Run: python3 -I -B build/make_matched.py [output folder]. Writes a new file and renames it into place; removes nothing."""
import csv, os, sys
from decimal import Decimal as D
ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ENTRY, 'rebuilt'), 'record')
I = os.path.join(ENTRY, 'record', 'inputs')


def rows(n):
    return list(csv.DictReader(open(os.path.join(I, n), encoding='utf-8', newline=''), delimiter='\t'))


org = [r for r in rows('ORG_CATEGORY_checked.tsv') if r['row_kind'].startswith('organisation')]
assert len(org) == 848, len(org)
pairs, checks = {}, {r['row_id']: r for r in rows('ORG_CHECKS.tsv')}
for p in rows('MATCH_PAIRS.tsv'):
    pairs.setdefault(p['row_id'], []).append(p)
gg = {g['gates_id']: g for g in rows('GATES_GRANTEES_848.tsv')}
out = []
for r in org:
    ps = pairs.get(r['row_id'], [])
    c = checks[r['row_id']]
    best = min((p['grade'] for p in ps), default='')
    basis = sorted({p['rule'] for p in ps if p['grade'] == best}) if ps else []
    gids = r['gates_ids'].split()
    out.append([r['row_id'], r['row_kind'], r['in_totals'], r['rank_fy_span'], r['name_on_gates_list'], ' '.join(gids),
                ' | '.join(gg[g]['country_as_printed'] for g in gids), ' | '.join(gg[g]['cities_as_printed'] for g in gids),
                r['names_in_usaspending'], r['country'],
                ' | '.join(sorted({p['usaspending_cities'] for p in ps if p['usaspending_cities']})),
                r['usas_prime_span'], r['usas_prime_fy2001_2026_reader'], r['gates_committed_reader'],
                sum(D(gg[g]['committed_usd']) for g in gids),
                best, ' '.join(sorted({p['pair_id'] for p in ps})), ' || '.join(basis) if basis else c['recount_note'],
                c['recount_check'], 'U1;U2;G1'])
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'matched_organisations.tsv.new'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['row_id', 'row_kind', 'in_totals', 'rank_by_usaid_fy2001_2025', 'name_on_gates_list', 'gates_ids', 'gates_country_as_printed',
                'gates_cities_as_printed', 'names_in_usaspending', 'usaspending_country', 'usaspending_cities',
                'usaid_prime_obligations_fy2001_2025_usd', 'usaid_prime_obligations_fy2001_2026_usd', 'gates_committed_usd',
                'gates_committed_usd_sum_of_ids', 'match_grade', 'match_pair_ids', 'match_basis', 'recount_check', 'source_ids'])
    w.writerows(out)
os.replace(os.path.join(OUT, 'matched_organisations.tsv.new'), os.path.join(OUT, 'matched_organisations.tsv'))
print('matched organisations:', len(out), '; with a grade-A pair:', sum(1 for o in out if o[15] == 'A'),
      '; USAID FY2001-2025 total of the 848:', sum(D(o[11] or 0) for o in out), '; Gates committed total of the 848:', sum(D(o[13] or 0) for o in out))
