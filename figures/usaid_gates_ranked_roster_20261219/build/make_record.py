#!/usr/bin/env python3
"""Build record/record.tsv (under the output folder; default rebuilt/) from the tables in record/inputs/. Nothing typed: every value is read or recomputed here.

Run: python3 -I -B build/make_record.py [output folder]
Writes record/record.tsv (id, value, what, source_file, source_row, source_column, source_words) and story_counts.json.
Never removes anything: writes a new file and renames it over the old one.
"""
import csv, json, os, re
from decimal import Decimal as D

import sys
ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the entry folder
OUTROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ENTRY, 'rebuilt')
HERE = os.path.join(OUTROOT, 'record')
os.makedirs(HERE, exist_ok=True)

# the government's nine US Categories, in the order the figure draws them (ORG_CATEGORY column stem, name as printed)
CATS = [('humanitarian_assistance', 'Humanitarian Assistance'), ('health', 'Health'),
        ('economic_development', 'Economic Development'), ('education_and_social_services', 'Education and Social Services'),
        ('democracy_human_rights_and_governance', 'Democracy, Human Rights, and Governance'),
        ('peace_and_security', 'Peace and Security'), ('environment', 'Environment'),
        ('program_support', 'Program Support'), ('multi_sector', 'Multi-sector')]
MFG_COL = 'fa_economic_development_of_which_macroeconomic_foundation_for_growth'

rows = []


def add(i, value, what, src, srow='', scol='', words=''):
    rows.append([i, str(value), what, src, srow, scol, words])


def rd(path):
    return list(csv.DictReader(open(os.path.join(ENTRY, path), newline='', encoding='utf-8'), delimiter='\t'))


def text_of(path):
    return open(path, encoding='utf-8').read()


CHK = 'record/inputs'  # the checked tables (corrections 1 and 2 applied; AUDIT.md)
org = rd(CHK + '/ORG_CATEGORY_checked.tsv')
byid = {r['row_id']: r for r in org}
OC = CHK + '/ORG_CATEGORY_checked.tsv'

ranked = sorted([r for r in org if r['rank_fy_span']], key=lambda r: int(r['rank_fy_span']))
top = [r for r in ranked if int(r['rank_fy_span']) <= 40]
assert len(top) == 40 and top[0]['row_id'] == 'R0001'
channels = [r for r in org if r['row_kind'] == 'World Bank channel']
assert [c['row_id'] for c in channels] == ['R0001-C%d' % i for i in range(1, 6)]
ifc = byid['R0021']
assert ifc['row_kind'] == 'organisation (HELD)' and not ifc['rank_fy_span']
in_totals = [r for r in org if r['in_totals'] == 'yes']
other = [r for r in in_totals if r['row_kind'] == 'organisation' and int(r['rank_fy_span']) > 40]

acts = [a for a in rd(CHK + '/ACTIVITIES_TOP_checked.tsv') if not a['reader_verdict'].startswith('SUPERSEDED')]
gates_side = {r['reader_org']: r for r in rd(CHK + '/GATES_SIDE_checked.tsv')}
totals = rd(CHK + '/TOTALS_checked.tsv')


def bar_parts(prefix, r, label_src):
    """One bar: total = USAspending prime obligations in the span; reached part = awards found by number; split by the
    shares of ForeignAssistance.gov's categories on the same award numbers; hollow = not reached by award number."""
    T, R, U = D(r['usas_prime_span']), D(r['usas_span_awards_found_in_fa']), D(r['not_reached_usas_award_not_found_in_fa'])
    assert T == R + U, (prefix, T, R, U)
    F = D(r['fa_reached_obligations_span'])
    add(prefix + ':total', r['usas_prime_span'], 'USAID prime obligations FY2001-2025, USAspending (bar length, total at its end)', OC, r['row_id'], 'usas_prime_span')
    add(prefix + ':reached', r['usas_span_awards_found_in_fa'], 'part on award numbers ForeignAssistance.gov prints (reached)', OC, r['row_id'], 'usas_span_awards_found_in_fa')
    add(prefix + ':unreached', r['not_reached_usas_award_not_found_in_fa'], 'not reached by award number (hollow)', OC, r['row_id'], 'not_reached_usas_award_not_found_in_fa')
    add(prefix + ':reached_pct', r['reached_share_of_usas_span_pct'], 'reached share, per cent', OC, r['row_id'], 'reached_share_of_usas_span_pct')
    add(prefix + ':fa', r['fa_reached_obligations_span'], 'ForeignAssistance.gov obligations on the reached award numbers (base of the shares)', OC, r['row_id'], 'fa_reached_obligations_span')
    for stem, name in CATS:
        v = D(r['fa_' + stem])
        seg = (R * v / F) if F else D(0)
        add(f'{prefix}:seg:{stem}', f'{seg:.2f}', f'drawn width of {name}: reached x fa_{stem} / fa_reached_obligations_span', OC, r['row_id'],
            f'usas_span_awards_found_in_fa * fa_{stem} / fa_reached_obligations_span', f'fa_{stem}={r["fa_" + stem]}')
    m = D(r[MFG_COL])
    add(prefix + ':seg:mfg', f'{(R * m / F) if F else D(0):.2f}', 'drawn width of Macroeconomic Foundation for Growth (part of Economic Development)', OC, r['row_id'],
        'usas_span_awards_found_in_fa * ' + MFG_COL + ' / fa_reached_obligations_span', f'{MFG_COL}={r[MFG_COL]}')
    best = max(CATS, key=lambda c: D(r['fa_' + c[0]]))
    add(prefix + ':topcat', best[1], "the government's largest US Category of the reached part", OC, r['row_id'], 'fa_' + best[0])
    add(prefix + ':topcat_share', r['share_' + best[0]], 'its share of the reached part, per cent', OC, r['row_id'], 'share_' + best[0])


def activity(prefix, rank, channel=None):
    # top5_checked (F1, UNAIDS with its M lines) prints org_rank 27 for R0027, whose rank is 26: match the org by its row id
    rid = prefix.split(':')[1]
    cands = [a for a in acts if a['kind'] in ('top5', 'top5_checked') and (a['org_rank'] == str(rank) and a['world_bank_channel'] == channel if channel else a['reader_org'] == rid)]
    if not cands:
        return
    a = min(cands, key=lambda a: int(a['activity_rank']))
    src = CHK + '/ACTIVITIES_TOP_checked.tsv'
    key = f"top5 {a['reader_org']} activity_rank {a['activity_rank']} (fa_activity_id {a['fa_activity_id']})"
    add(prefix + ':act_name', a['fa_activity_name_as_printed'], "largest activity, as the government names it", src, key, 'fa_activity_name_as_printed', a['fa_activity_name_as_printed'])
    add(prefix + ':act_place', a['country_largest_first'], 'its places, largest first, as printed', src, key, 'country_largest_first', a['country_largest_first'])
    add(prefix + ':act_years', a['fiscal_years'], 'its fiscal years', src, key, 'fiscal_years', a['fiscal_years'])
    add(prefix + ':act_amt', a['fa_obligations_span_attributed'], 'its obligations FY2001-2025 attributed to this organisation', src, key, 'fa_obligations_span_attributed')
    add(prefix + ':act_cat', a['us_category_largest_first'], 'its US Category, as printed', src, key, 'us_category_largest_first')


# ---- the forty rows
for r in top:
    p = 'ORG:' + r['row_id']
    add(p + ':rank', r['rank_fy_span'], 'rank by USAID prime obligations FY2001-2025', OC, r['row_id'], 'rank_fy_span')
    add(p + ':name', r['name_on_gates_list'], 'name as the Gates Foundation list prints it', OC, r['row_id'], 'name_on_gates_list', r['name_on_gates_list'])
    add(p + ':gates', r['gates_committed_reader'], "Gates Foundation committed, to the name as the list prints it (list dated 1994-2026)", OC, r['row_id'], 'gates_committed_reader')
    gs = gates_side[r['row_id']]
    assert gs['committed_total_reader'] == r['gates_committed_reader'], r['row_id']
    add(p + ':gates_grants', gs['n_grants'], 'its grants on the list', CHK + '/GATES_SIDE_checked.tsv', r['row_id'], 'n_grants')
    if r['row_id'] == 'R0001':
        add(p + ':total', r['usas_prime_span'], 'the Bank as a whole (printed on the heading only; never drawn as one bar)', OC, r['row_id'], 'usas_prime_span')
        best = max(CATS, key=lambda c: D(r['fa_' + c[0]]))
        add(p + ':topcat', best[1], "the government's largest US Category of the reached part", OC, r['row_id'], 'fa_' + best[0])
        add(p + ':topcat_share', r['share_' + best[0]], 'its share, per cent', OC, r['row_id'], 'share_' + best[0])
        for c in channels:
            q = 'CH:' + c['row_id']
            nm = re.search(r'\(channel: (.*)\)$', c['name_on_gates_list']).group(1)
            add(q + ':name', nm, 'World Bank channel, as the category table names it', OC, c['row_id'], 'name_on_gates_list', c['name_on_gates_list'])
            bar_parts(q, c, OC)
            activity(q, 1, c['row_id'])
    else:
        bar_parts(p, r, OC)
    activity(p, int(r['rank_fy_span']))

# ---- the rest (807 organisations; the IFC held out)
n_other = len(other)
add('OTHER:n', n_other, 'organisations on both lists after the 40 largest (IFC held, not counted)', OC, 'in_totals=yes, row_kind=organisation, rank_fy_span>40', 'count')
agg = {k: sum(D(r[k]) for r in other) for k in ['usas_prime_span', 'usas_span_awards_found_in_fa', 'not_reached_usas_award_not_found_in_fa', 'fa_reached_obligations_span', MFG_COL] + ['fa_' + c for c, _ in CATS]}
agg['gates_committed_reader'] = sum(D(r['gates_committed_reader'] or 0) for r in other)
agg['reached_share_of_usas_span_pct'] = f"{agg['usas_span_awards_found_in_fa'] / agg['usas_prime_span'] * 100:.1f}"
agg['row_id'] = 'sum of the 807 rows'
for c, _ in CATS:
    agg['share_' + c] = f"{agg['fa_' + c] / agg['fa_reached_obligations_span'] * 100:.1f}"
agg = {k: (f'{v:.2f}' if isinstance(v, D) else v) for k, v in agg.items()}
bar_parts('OTHER', agg, OC)
add('OTHER:gates', agg['gates_committed_reader'].split('.')[0], 'Gates Foundation committed to the 807, summed over their rows', OC, 'sum of the 807 rows', 'gates_committed_reader')

# ---- the whole
add('WHOLE:n_orgs', len([r for r in org if r['row_kind'].startswith('organisation')]), 'organisations on both lists on proof (name with place)', OC, 'row_kind organisation*', 'count')
add('WHOLE:n_drawn', len([r for r in org if r['row_kind'] == 'organisation' or r['row_id'] == 'R0001']), 'organisations drawn (IFC held)', OC, '', 'count')
add('WHOLE:usas', f"{sum(D(r['usas_prime_span']) for r in in_totals):.2f}", 'USAID prime obligations FY2001-2025 to them (IFC held; the Bank as channels)', OC, 'in_totals=yes', 'usas_prime_span')
add('WHOLE:reached', f"{sum(D(r['usas_span_awards_found_in_fa']) for r in in_totals):.2f}", 'of it on award numbers ForeignAssistance.gov prints', OC, 'in_totals=yes', 'usas_span_awards_found_in_fa')
add('WHOLE:fa', f"{sum(D(r['fa_reached_obligations_span']) for r in in_totals):.2f}", 'ForeignAssistance.gov obligations on those numbers', OC, 'in_totals=yes', 'fa_reached_obligations_span')
gates_all = sum(int(r['gates_committed_reader'] or 0) for r in org if r['row_kind'].startswith('organisation'))
add('WHOLE:gates848', gates_all, 'Gates Foundation committed to all 848 (the IFC included)', OC, 'row_kind organisation*', 'gates_committed_reader')
add('WHOLE:gates_drawn', gates_all - int(ifc['gates_committed_reader']), 'Gates Foundation committed to the 847 drawn (IFC held out)', OC, 'row_kind organisation* minus R0021', 'gates_committed_reader')
add('IFC:usas', ifc['usas_prime_span'], 'IFC, held: USAID prime obligations FY2001-2025', OC, 'R0021', 'usas_prime_span')
add('IFC:gates', ifc['gates_committed_reader'], 'IFC, held: Gates committed', OC, 'R0021', 'gates_committed_reader')
add('GF:with_trustee', byid['R0003+R0001-C2']['usas_prime_span'], 'Global Fund with the trustee award (display only, never summed)', OC, 'R0003+R0001-C2', 'usas_prime_span')

# ---- story counts
top_usas = sum(D(r['usas_prime_span']) for r in top)
whole = D(sum(D(r['usas_prime_span']) for r in in_totals))
add('STORY:top40_usas', f'{top_usas:.2f}', 'USAID to the 40 largest', OC, 'rank 1-40', 'usas_prime_span')
add('STORY:top40_share', f'{top_usas / whole * 100:.1f}', 'share of the whole the 40 hold, per cent', OC, 'rank 1-40 / in_totals', 'usas_prime_span')
from collections import Counter
cnt = Counter(max(CATS, key=lambda c: D(r['fa_' + c[0]]))[1] for r in top)
for _, name in CATS:
    add('STORY:topcat_count:' + name, cnt.get(name, 0), f'of the 40, how many have {name} as their largest category', OC, 'rank 1-40', 'fa_<category>')
add('STORY:gates_top40', sum(int(r['gates_committed_reader']) for r in top), 'Gates committed to the 40', OC, 'rank 1-40', 'gates_committed_reader')
g10 = sorted(top, key=lambda r: -int(r['gates_committed_reader']))[:10]
add('STORY:gates_top10', ' ; '.join(r['row_id'] for r in g10), 'the ten of the 40 with the largest Gates commitments', OC, 'rank 1-40', 'gates_committed_reader')
add('STORY:gates_top10_health', sum(1 for r in g10 if max(CATS, key=lambda c: D(r['fa_' + c[0]]))[1] == 'Health'), 'of those ten, how many have Health as their largest USAID category', OC, '', '')

# ---- the strip (TOTALS.tsv)
for t in totals:
    if t['group'] in ('shared_848', 'all_usaid_managed'):
        nm = 'Macroeconomic Foundation for Growth' if t['line'].startswith('Macroeconomic') else t['line']
        key = 'STRIP:' + ('shared' if t['group'] == 'shared_848' else 'all') + ':' + nm
        add(key + ':usd', t['obligations'], f"{t['group']} {t['line']} obligations", CHK + '/TOTALS_checked.tsv', f"group {t['group']} line {t['line']}", 'obligations')
        add(key + ':pct', t['share_of_line_total_pct'], f"{t['group']} {t['line']} share, per cent", CHK + '/TOTALS_checked.tsv', f"group {t['group']} line {t['line']}", 'share_of_line_total_pct')

# ---- the figure's wording, each row with its source ids (record/inputs/WORDING.tsv); the computed figures in it are checked here
tot848 = {t['line']: t for t in totals if t['group'] == 'shared_848'}
wh = tot848['TOTAL reached by award number']['fa_reached_partner_name_withheld_pct']
fa_b = '$%.2f billion' % (float(tot848['TOTAL reached by award number']['obligations']) / 1e9)
us_b = '$%.2f billion' % (float(tot848['TOTAL reached by award number']['usas_span_awards_found_in_fa']) / 1e9)
WORD = 'record/inputs/WORDING.tsv'
for r in rd(WORD):
    add(r['id'], r['text'], 'wording drawn or cited; its facts from the sources named', WORD, r['source_ids'], 'text', r['text'])
wd = {r[0]: r[1] for r in rows}
assert wh + '%' in wd['S:withheld'], (wh, wd['S:withheld'])
assert fa_b in wd['S:twofa'] and us_b in wd['S:twofa'], (fa_b, us_b)

tmp = HERE + '/record.tsv.tmp'
with open(tmp, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['id', 'value', 'what', 'source_file', 'source_row', 'source_column', 'source_words'])
    w.writerows(rows)
os.replace(tmp, HERE + '/record.tsv')
ids = [r[0] for r in rows]
assert len(ids) == len(set(ids)), 'duplicate ids'
sc = {r[0]: r[1] for r in rows if r[0].startswith(('STORY', 'WHOLE', 'OTHER:n', 'OTHER:total', 'OTHER:gates', 'IFC', 'GF'))}
json.dump(sc, open(HERE + '/story_counts.json', 'w'), indent=1)
print(len(rows), 'record rows')
print(json.dumps(sc, indent=1))
