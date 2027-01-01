#!/usr/bin/env python3
"""USAID and its contractor Vistant (PM Consulting Group LLC): makes the tables from sources/ and tests every number of the post.
  python3 build/count.py           writes tables/*.tsv, then tests
  python3 build/count.py --check   writes nothing; exit 1 when a number or a table has changed
Python 3, standard library only."""
import csv, os, sys
from datetime import date
from decimal import Decimal as D
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tsv(n):
    with open(f'{ROOT}/sources/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t'))
ACTIVE, PUBLISHED, SUED, LIFTED, CONFESSED = '2023-11-07', '2023-11-09', '2024-01-18', '2024-01-30', '2025-06-12'
FROM, TO = '2024-01-31', '2025-01-19'
ROWS = tsv('usaid_actions_with_vistant'); LATER = tsv('all_agencies_after_june_12_2025')
S = lambda z, c='committed_dollars': sum((D(r[c]) for r in z), D(0))
IN = [r for r in ROWS if FROM <= r['day'] <= TO]
OLD = [r for r in IN if r['award_first_signed'] < FROM]; NEW = [r for r in IN if r['award_first_signed'] >= FROM]
def part(a, b): return [r for r in ROWS if a <= r['day'] <= b]
def days(a, b): return (date.fromisoformat(b) - date.fromisoformat(a)).days
PERIODS = [('before the suspension', '2018-08-14', '2023-11-06'), ('while suspended', ACTIVE, LIFTED), ('after it was lifted, to January 19, 2025', FROM, TO), ('January 20, 2025 and later', '2025-01-20', '2026-12-30')]
def tables():
    o = {}
    o['1_every_commitment_after_the_suspension.tsv'] = [['day', 'award', 'change_number', 'committed_dollars', 'award_first_signed', 'kind']] + [[r['day'], r['award'], r['change_number'], r['committed_dollars'], r['award_first_signed'], 'new order' if r in NEW else 'award it already had'] for r in IN]
    o['2_the_sum_and_its_two_parts.tsv'] = [['part', 'actions', 'awards', 'committed_dollars']] + [[n, len(z), len({r['award'] for r in z}), S(z)] for n, z in (('on contracts and orders signed before the suspension was lifted', OLD), ('on orders signed after it', NEW), ('together', IN))]
    o['3_before_during_after.tsv'] = [['period', 'from', 'to', 'actions', 'committed_dollars']] + [[n, a, b, len(part(a, b)), S(part(a, b))] for n, a, b in PERIODS]
    a = defaultdict(list); [a[r['award']].append(r) for r in IN]
    o['4_by_award.tsv'] = [['award', 'first_signed', 'actions', 'committed_dollars']] + [[k, z[0]['award_first_signed'], len(z), S(z)] for k, z in sorted(a.items(), key=lambda x: (-S(x[1]), x[0]))]
    a = defaultdict(list); [a[r['agency_that_signed']].append(r) for r in LATER]
    o['5_who_still_bought_after_june_12_2025.tsv'] = [['agency_that_signed', 'actions', 'committed_dollars']] + [[k, len(z), S(z)] for k, z in sorted(a.items(), key=lambda x: (-S(x[1]), x[0]))] + [['together', len(LATER), S(LATER)]]
    o['6_the_days.tsv'] = [['day', 'what_happened', 'record']] + [list(x) for x in (
        (ACTIVE, "Vistant's suspension takes effect", 'ruling, page 5'), (PUBLISHED, 'USAID publishes it, and tells the joint venture that it is an apparent winner', 'ruling, page 5'),
        ('2023-11-13', 'USAID tells the joint venture that it will not get the contract', 'ruling, page 5'), ('2023-11', "Vistant's owner hands over control of the company", 'Justice agreement, page 4'),
        (SUED, 'the joint venture sues', 'docket of case 24-79'), (LIFTED, "USAID lifts Vistant's suspension", 'ruling, page 6'), ('2024-06-12', "a judge voids USAID's no and orders a new look", 'ruling, page 21; public since June 24, 2024'),
        ('2024-08-16', 'USAID signs the contract with the joint venture: ceiling $800,000,000, committed $10,000, spent $0', 'USAspending.gov, 72051924D00017'), ('2025-02-26', 'USAID ends that contract', 'USAspending.gov, 72051924D00017'),
        (CONFESSED, 'Vistant admits a conspiracy to bribe a public official', 'Justice release and agreement'))]
    return {k: '\n'.join('\t'.join(map(str, r)) for r in v) + '\n' for k, v in o.items()}
def check():
    bad = []
    def ok(what, got, want=True): print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, x in tables().items():
        with open(f'{ROOT}/tables/{n}', encoding='utf-8') as f: ok('table ' + n, f.read() == x)
    ok('committed, January 31, 2024 to January 19, 2025', (len(IN), S(IN)), (181, D('30378251.62')))
    ok('on awards it already had: actions, awards, dollars', (len(OLD), len({r['award'] for r in OLD}), S(OLD)), (116, 70, D('24400194.19')))
    ok('on new orders: actions, orders, dollars', (len(NEW), len({r['award'] for r in NEW}), S(NEW)), (65, 41, D('5978057.43')))
    L = 'dollars_in_live_service_dec_30_2026'; live = [r for r in IN if r[L][-1].isdigit()]; gone = [r for r in IN if not r[L][-1].isdigit()]
    ok('second count, the live service', (len(live), S(live, L)), (178, D('29654278.15'))); ok('three orders now under the State Department', (len(gone), S(gone)), (3, D('723973.47'))); ok('the two counts agree', S(live, L) + S(gone) == S(IN))
    c = part('2018-08-14', '2023-11-06'); ok('control: everything before the suspension, both counts', (len(c), S(c), S(c, L)), (267, D('156847351.75'), D('156847351.75')))
    ok('while suspended', (len(part(ACTIVE, LIFTED)), S(part(ACTIVE, LIFTED))), (14, D('-26108.85'))); ok('every award has its first day', all(r['award_first_signed'] for r in ROWS)); ok('no action twice', len({(r['day'], r['award'], r['change_number']) for r in ROWS}), len(ROWS))
    ok('suspension in days, in weeks', (days(ACTIVE, LIFTED), days(ACTIVE, LIFTED) / 7), (84, 12.0)); ok('from the notice to the confession, days', days(PUBLISHED, CONFESSED), 581); ok('from the lawsuit to the lifting, days', days(SUED, LIFTED), 12); ok('the window is within a year', days(LIFTED, TO) < 366)
    ok('all agencies after June 12, 2025', S(LATER), D('2352076.06'))
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    if '--check' not in sys.argv:
        for n, x in tables().items():
            with open(f'{ROOT}/tables/{n}', 'w', encoding='utf-8') as f: f.write(x)
    sys.exit(check())
