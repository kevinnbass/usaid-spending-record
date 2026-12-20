"""Compute both shares from the same recipients. Group solely by numeric USAID rank."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import csv
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
RANK = 'rank_by_usaid_fy2001_2025'
US = 'usaid_prime_obligations_fy2001_2025_usd'
GF = 'gates_committed_usd'
IFC = 'International Finance Corporation'
SIDE_FIELDS = ('reader_org', 'committed_total_reader', 'n_grants')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    mode = csv.QUOTE_NONE if path.name == 'GATES_GRANTEES_848.tsv' else csv.QUOTE_MINIMAL
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=mode))


def write(path, records):
    with path.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, list(records[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def index(records, key):
    result = {r[key]: r for r in records}
    need(len(result) == len(records) and '' not in result, 'duplicate or missing '+key)
    return result


def inputs():
    return {p: read(ROOT/'data'/(p+'.tsv')) for p in [
        'matched_organisations', 'GATES_GRANTEES_848', 'GATES_SIDE_checked',
        'USASPENDING_UNITS', 'SUBRECIPIENTS', 'SUBAWARD_PAGES', 'sources', 'parameters', 'basis', 'reference'
    ]}


def calculate(data):
    param = {k: r['value'] for k, r in index(data['parameters'], 'id').items()}
    notes = {k: r['excerpt'] for k, r in index(data['basis'], 'id').items()}
    src = index(data['sources'], 'source_id')
    source_keys = {f'U{2 if y < 2007 else 1}.FY{y}' for y in range(2001, 2027)}
    need(set(src) == source_keys | {'U3', 'G1'}, 'source inventory')
    need(src['U3']['sha256'] == sha(ROOT/'data/SUBAWARD_PAGES.tsv'), 'subaward index')
    need('Identity evidence only.' in src['U3']['what'], 'subaward scope')
    dates_us = param['DATES:USAID'].removeprefix('FY')
    dates_gf = param['DATES:Gates']
    for values, key in ((dates_us, 'N5'), (dates_gf, 'N7')):
        need(values.replace('–', ' to ') in notes[key], 'dates '+key)
    edition = param['SOURCE:Gates'].split(', updated ')[1]
    need(edition in notes['N7'], 'grant edition')
    day = re.fullmatch(r'(\w+) (\d+), (\d{4})', edition)
    need(day and 'Updated '+day[2]+' '+day[1]+', '+day[3] in src['G1']['what'], 'grant date')
    entries = index(data['matched_organisations'], 'row_id')
    groups = index(data['GATES_GRANTEES_848'], 'gates_id')
    pages = index(data['SUBAWARD_PAGES'], 'source_id')
    units = defaultdict(set)
    expected = set()
    for line in data['USASPENDING_UNITS']:
        k, relation = line['row_id'], line['relationship']
        need(relation in ('prime', 'sub'), 'recipient type')
        units[k].add(relation)
        if relation == 'sub':
            expected.add((k, line['recipient_unit'], line['country_code']))
    need(set(units) == set(entries), 'recipient coverage')
    observed = set()
    for s in data['SUBRECIPIENTS']:
        need(s['source_id'] in pages and
             1 <= int(s['result_position']) <= int(pages[s['source_id']]['rows']), 'page reference')
        observed.add((s['row_id'], s['unit'], s['country_code']))
    need(observed == expected and len(observed) == len(data['SUBRECIPIENTS']), 'subrecipient evidence')
    ordered = sorted((r for r in entries.values() if r[RANK]), key=lambda r: int(r[RANK]))
    omitted = [r for r in entries.values() if not r[RANK]]
    need([r['name_on_gates_list'] for r in omitted] == [IFC] and
         omitted[0]['recount_check'] == 'SAME-BUT-MISATTRIBUTED', 'IFC exclusion')
    need([int(r[RANK]) for r in ordered] == list(range(1, len(ordered)+1)), 'numeric ranks')
    need(all(D(a[US]) >= D(b[US]) for a, b in zip(ordered, ordered[1:])), 'USAID ranking')
    need(len(entries) == 848 and len(ordered) == 847 and
         f'at least {len(entries)}' in notes['N9'] and str(len(ordered)) in notes['N13'], 'ranked population')
    cut = int(param['CUT:top'])
    n = len(ordered)
    need(0 < cut < n and D(ordered[cut-1][US]) > D(ordered[cut][US]), 'cutoff')
    top = ordered[:cut]
    side = data['GATES_SIDE_checked']
    need(side and all(tuple(r) == SIDE_FIELDS for r in side), 'grant columns')
    need([r['reader_org'] for r in side] == [r['row_id'] for r in top], 'same organizations')
    used = Counter(g for r in entries.values() for g in r['gates_ids'].split())
    need(used == Counter(groups.keys()), 'grantee groups used once')
    ledger = []
    for r in ordered+omitted:
        k = r['row_id']
        span = [groups[g] for g in r['gates_ids'].split()]
        amount = sum(D(g['committed_usd']) for g in span)
        count = sum(int(g['n_grants']) for g in span)
        need(amount == D(r[GF]) == D(r['gates_committed_usd_sum_of_ids']), 'grant sum '+k)
        ranked = bool(r[RANK])
        first = ranked and int(r[RANK]) <= cut
        if first:
            item = side[int(r[RANK])-1]
            need(amount == D(item['committed_total_reader']) and count == int(item['n_grants']),
                 'three-column amount '+k)
        single = units[k] == {'sub'}
        need(not single or (ranked and D(r[US]) == 0 and not first), 'subrecipient amount '+k)
        ledger.append(dict(row_id=k, rank=r[RANK], group='top' if first else 'rest' if ranked else 'excluded',
                           grantee=r['name_on_gates_list'], gates_ids=r['gates_ids'], n_grants=count,
                           relationship=' '.join(sorted(units[k])), subrecipient_only=int(single),
                           net_usaid_usd=r[US], gates_commitments_usd=r[GF],
                           identity_sources='U1 U2 U3 G1' if 'sub' in units[k] else 'U1 U2 G1',
                           dollar_sources='U1 U2 G1'))
    need(Counter(r['match_grade'] for r in entries.values()) == {'A': 844, 'B': 2, '': 2}, 'identity checks')
    singles = [r for r in ordered if units[r['row_id']] == {'sub'}]
    need(len(singles) == int(param['SIGN:sub']) and str(len(singles)) in notes['N133'], 'subrecipient count')
    need(all(D(r[GF]) > 0 for r in singles), 'subrecipient commitments')
    rest = ordered[cut:]
    need(Counter(D(r[US]).compare(D(0)) for r in rest) == {1:451, 0:350, -1:6}, 'zero and negative balances')
    cohorts = [('all', ordered+omitted), ('excluded', omitted), ('ranked', ordered), ('top', top),
               ('rest', rest), ('subrecipient_only', singles)]
    totals = []
    for name, rows in cohorts:
        totals.append(dict(group=name, organizations=len(rows), net_usaid_usd=sum(D(r[US]) for r in rows),
                           gates_commitments_usd=sum(D(r[GF]) for r in rows),
                           row_ids=' '.join(r['row_id'] for r in rows)))
    stats = index(totals, 'group')
    values = dict(cut=cut, population=n, floor=len(entries), sub=len(singles),
                  sub_prime=stats['subrecipient_only']['net_usaid_usd'], ifc=omitted[0]['name_on_gates_list'],
                  source=param['SOURCE:USAID'], edition=edition.replace('December', 'Dec.'),
                  usa_years=dates_us, gates_years=dates_gf)
    for key, column in (('usa', 'net_usaid_usd'), ('gates', 'gates_commitments_usd')):
        part, whole = (stats[g][column] for g in ('top', 'ranked'))
        need(0 < part < whole, 'scope '+key)
        need(part+stats['rest'][column] == whole and
             whole+stats['excluded'][column] == stats['all'][column], 'cohort sums')
        for x in (part, whole):
            shown = f'{x:,.2f}' if key == 'usa' else f'{x:,.0f}'
            need('$'+shown in notes['L17'], 'reader amount '+key)
        values[key+'_top'] = part
        values[key+'_total'] = whole
        values[key+'_share'] = part/whole
    need(f"{values['gates_share']*100:.1f}" == param['CUT:gates_share'], 'Gates share')
    expected = {r['id']: D(r['value']) for r in data['reference']}
    reported = {
        'WHOLE:n_orgs': len(entries), 'WHOLE:n_drawn': len(ordered),
        'WHOLE:usas': values['usa_total'], 'WHOLE:gates_drawn': values['gates_total'],
        'IFC:usas': stats['excluded']['net_usaid_usd'], 'IFC:gates': stats['excluded']['gates_commitments_usd'],
        'STORY:top40_usas': values['usa_top'], 'STORY:gates_top40': values['gates_top'],
        'STORY:top40_share': round(100*values['usa_share'], 1),
        'OTHER:n': len(rest), 'OTHER:total': stats['rest']['net_usaid_usd'],
        'OTHER:gates': stats['rest']['gates_commitments_usd'],
    }
    need(expected == reported and len(expected) == len(data['reference']), 'reference amounts')
    return values, ledger, totals, notes
