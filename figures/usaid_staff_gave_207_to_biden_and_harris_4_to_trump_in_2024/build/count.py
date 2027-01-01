#!/usr/bin/env python3
"""Makes tables/ from sources/ and tests every number of the post and the card.
  python3 build/count.py           writes tables/*.tsv, then tests
  python3 build/count.py --check   writes nothing; exit 1 when a number or a table has changed
Python 3, standard library only. To count the people again from the FEC's own file: build/count_from_fec.py"""
import csv, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tsv(n):
    with open(f'{ROOT}/sources/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t'))
I = lambda r, *k: tuple(int(r[x]) for x in k)
def share(a, b): return 100 * a / (a + b) if a + b else 0
U = {r['election']: r for r in tsv('usaid_givers')}; TEN = {r['partner_name_as_printed']: r for r in tsv('ten_groups_givers')}
BIG = tsv('american_partners_of_1_billion_or_more'); AG = {r['agency']: I(r, 'gave_to_biden_then_harris', 'gave_to_trump') for r in tsv('federal_agencies_2024')}
OTHER = {r['what']: r for r in tsv('other_counts')}; ALLTEN = 'all ten, each person once'
def other(k): r = OTHER[k]; return int(r['democrat_or_number']), int(r['trump'] or 0)
def tables():
    o = {}
    a = [['election', 'democrat', 'gave_to_democrat', 'gave_to_trump', 'democrat_of_100_givers', 'only_200_dollars_or_more', 'people_told_apart_by_name_initial_and_zip', 'dollars']]
    for y, r in sorted(U.items()):
        x, t = I(r, 'gave_to_democrat', 'gave_to_trump'); a.append([y, r['democrat'], x, t, f'{share(x, t):.1f}', f"{r['democrat_200_dollars_or_more']} to {r['trump_200_dollars_or_more']}", f"{r['democrat_by_name_initial_and_zip']} to {r['trump_by_name_initial_and_zip']}", f"{int(r['dollars_democrat']):,} to {int(r['dollars_trump']):,}"])
    o['1_usaid_three_elections.tsv'] = a
    b = [['rank', 'partner', 'label_in_the_file', 'committed_billion_dollars_2001_to_2025', 'givers_2016', 'givers_2020', 'givers_2024']]
    pair = lambda r, y: f"{r['democrat_' + y]} to {r['trump_' + y]}"
    for r in BIG[:10]: g = TEN[r['partner_name_as_printed']]; b.append([r['rank'], r['partner_name_as_printed'], r['label_in_the_file'], f"{int(float(r['committed_dollars_2001_to_2025'])) / 1e9:.3f}"] + [pair(g, y) for y in ('2016', '2020', '2024')])
    b.append(['', ALLTEN, '', f"{sum(float(r['committed_dollars_2001_to_2025']) for r in BIG[:10]) / 1e9:.3f}"] + [pair(TEN[ALLTEN], y) for y in ('2016', '2020', '2024')]); o['2_the_ten_largest_american_partners.tsv'] = b
    o['3_federal_agencies_2024.tsv'] = [['agency', 'gave_to_biden_then_harris', 'gave_to_trump', 'democrat_of_100_givers']] + [[k, x, t, f'{share(x, t):.1f}'] for k, (x, t) in sorted(AG.items(), key=lambda z: -share(*z[1]))]
    return {k: '\n'.join('\t'.join(map(str, r)) for r in v) + '\n' for k, v in o.items()}
def check():
    bad = []
    def ok(what, got, want=True): print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, x in tables().items():
        with open(f'{ROOT}/tables/{n}', encoding='utf-8') as f: ok('table ' + n, f.read() == x)
    for y, w in (('2016', (142, 0)), ('2020', (227, 13)), ('2024', (207, 4))): ok('USAID ' + y, I(U[y], 'gave_to_democrat', 'gave_to_trump'), w)
    ok('USAID 2024, $200 or more', I(U['2024'], 'democrat_200_dollars_or_more', 'trump_200_dollars_or_more'), (174, 3)); ok('USAID 2024, by ZIP', I(U['2024'], 'democrat_by_name_initial_and_zip', 'trump_by_name_initial_and_zip'), (217, 4))
    ok('USAID in the table of agencies', AG['USAID'], (207, 4)); ok('USAID of 100', round(share(207, 4)), 98)
    ok('the ten, 2016, 2020, 2024', [I(TEN[ALLTEN], 'democrat_' + y, 'trump_' + y) for y in ('2016', '2020', '2024')], [(187, 3), (354, 4), (317, 6)])
    # one person can stand at two of the ten; each column of the ten adds up to the total or a little more
    ok('the ten add up, 2024', [sum(int(r[k]) for n, r in TEN.items() if n != ALLTEN) for k in ('democrat_2024', 'trump_2024')], [318, 6])
    ok('Catholic Relief Services 2024, second by money', (I(TEN['Catholic Relief Services'], 'democrat_2024', 'trump_2024'), BIG[1]['partner_name_as_printed']), ((14, 0), 'Catholic Relief Services'))
    m = [float(r['committed_dollars_2001_to_2025']) for r in BIG]; ok('largest first', m == sorted(m, reverse=True)); ok('the ten have givers listed', [r['partner_name_as_printed'] for r in BIG[:10]] == [k for k in TEN if k != ALLTEN])
    ok('dollars of the ten', int(sum(m[:10])), 60365786598); ok('38 partners, all over 1 billion, dollars', (len(m), min(m) >= 1e9, int(sum(m))), (38, True, 113871158748)); ok('the ten, filed under health, percent', round(100 * sum(float(r['of_it_health']) for r in BIG[:10]) / sum(m[:10])), 49)
    ok('agencies counted, more to Biden and Harris, more to Trump', (len(AG), sum(x > t for x, t in AG.values()), sum(t > x for x, t in AG.values())), (47, 43, 4))
    ok('Postal Service', AG['Postal Service'], (741, 833)); ok('State Department', AG['State Department'], (711, 57)); ok('State, how many to one', int(711 / 57), 12)
    a = other('all federal agencies together, 2024, each person once'); ok('all agencies', (a, round(share(*a))), ((16718, 6234), 73)); d = other('all donors who named an employer, 2024'); ok('all donors with an employer, of ten', (d, round(share(*d) / 10)), ((543229, 225441), 7))
    ok('agencies add up to the total or a little more', all(a[i] <= sum(v[i] for v in AG.values()) < 1.05 * a[i] for i in (0, 1)))
    ok('38 partners', other('all 38 American partners of $1 billion or more, 2024'), (1220, 109)); ok('every party committee', other('USAID 2024, every committee marked Democratic or Republican'), (259, 10))
    ok('near Washington and elsewhere', other('USAID 2024, givers in Washington, Maryland or Virginia')[0] + other('USAID 2024, givers elsewhere')[0], 207)
    ok('votes, Harris and Trump', other('votes of 2024'), (75017613, 77302580)); ok('USAID employees', other('USAID employees, March 2024')[0], 4675)
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    if '--check' not in sys.argv:
        for n, x in tables().items():
            with open(f'{ROOT}/tables/{n}', 'w', encoding='utf-8') as f: f.write(x)
    sys.exit(check())
