#!/usr/bin/env python3
"""The American-paid press in Kyrgyzstan: makes the tables from sources/ and tests every number of the post.
  python3 build/count.py           writes tables/*.tsv, then tests
  python3 build/count.py --check   writes nothing; exit 1 when a number, a day or a table has changed
Python 3, standard library only."""
import csv, os, re, sys
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tsv(n):
    with open(f'{ROOT}/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
SRC = {r['key']: r for r in tsv('sources')}; QUO = tsv('sources/quotations'); AID = {int(r['fiscal_year']): (float(r['democracy_million_usd_budgeted']), float(r['all_aid_million_usd_budgeted'])) for r in tsv('sources/aid_by_year')}
def words(what):
    r = [q for q in QUO if q['what'] == what]; assert len(r) == 1, what; return r[0]['exact_words']
def num(what, pattern): return float(re.search(pattern, words(what))[1].replace(',', ''))
# the days, each with the row of sources/quotations.tsv that carries it
DAYS = [('opened', date(2003, 11, 14), 'The press opens', 'The press opened; McCain and the foundation'), ('cut', date(2005, 2, 22), 'The electricity at the press is cut, a state power company is involved', 'The power cut'),
    ('generators', date(2005, 2, 23), 'The American embassy sends two generators', 'Two generators, nearly all 200,000 copies'), ('vote', date(2005, 2, 27), 'First round of the election for parliament', None),
    ('back', date(2005, 3, 8), 'The electricity is fully back', 'Politics denied, power back'), ('akayev', date(2005, 3, 24), 'President Askar Akayev flees', 'Akayev fled'),
    ('envoy', date(2005, 10, 5), "MSN's political editor presents credentials as the new government's envoy in Vienna", 'The political editor as envoy in Vienna'),
    ('raid', date(2007, 4, 20), 'Some 30 state security officers raid the press and take the print runs of four newspapers', 'The raid')]
D = {k: d for k, d, _, _ in DAYS}
def numbers():
    all_aid = num('All American aid, budgeted', r'\$([\d.]+) million'); share = num('Share for democracy', r'([\d.]+)%'); less = num('70 percent less capacity', r'by (\d+) percent')
    dem = sum(AID[y][0] for y in range(1992, 2005)); tot = sum(AID[y][1] for y in range(1992, 2005))
    return [('cost of the press, million dollars, about', num('State Department paid, about $1 million', r'\$([\d.]+) million')), ('lawsuits against MSN under its old name in two years', num('31 lawsuits in two years', r'faced (\d+) lawsuits')),
        ('days from the power cut to the vote', (D['vote'] - D['cut']).days), ('capacity lost on generators, percent', less), ('capacity left on generators, percent', 100 - less), ('copies of the special issue planned', num('Two generators, nearly all 200,000 copies', r'the ([\d,]+) copies')),
        ('days from the power cut to full power', (D['back'] - D['cut']).days), ('days from the power cut to the flight of the president', (D['akayev'] - D['cut']).days), ('days from the flight of the president to the raid', (D['raid'] - D['akayev']).days),
        ('security officers in the raid, some', num('The raid', r'some (\d+) KNB')), ('all American aid budgeted 1992 to 2004, million dollars', all_aid), ('share for democracy programs, percent', share),
        ('for democracy programs, million dollars, first way: share times total', round(all_aid * share / 100, 2)), ('for democracy programs, million dollars, second way: thirteen years added', round(dem, 2)), ('all aid, million dollars, thirteen years added', round(tot, 2)), ('one dollar in how many went to democracy programs', round(100 / share, 2))]
def tables():
    a = [['day', 'what_happened', 'exact_words', 'source', 'address']]
    for _, d, w, q in DAYS:
        r = next((x for x in QUO if x['what'] == q), None); s = SRC[r['source_key'] if r else 'osce_2005']; a.append([d.isoformat(), w, r['exact_words'] if r else 'title of the report: 27 February and 13 March 2005', s['source'], s['address']])
    o = {'1_the_press_day_by_day.tsv': a, '2_numbers_of_the_post.tsv': [['what', 'number']] + [[w, f'{n:g}'] for w, n in numbers()]}
    o['3_every_sentence_and_its_source.tsv'] = [['date', 'what', 'exact_words', 'source', 'address']] + [[q['date'], q['what'], q['exact_words'], SRC[q['source_key']]['source'], SRC[q['source_key']]['address']] for q in QUO]
    return {k: '\n'.join('\t'.join(r) for r in v) + '\n' for k, v in o.items()}
def check():
    bad = []
    def ok(what, got, want): print('OK ' if got == want else 'BAD', what, got, '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    for n, x in tables().items():
        with open(f'{ROOT}/tables/{n}', encoding='utf-8') as f: ok('table ' + n, f.read() == x, True)
    N = dict(numbers()); ok('numbers in order', list(N.values()), [1, 31, 5, 70, 30, 200000, 14, 30, 757, 30, 749, 14.6, 109.35, 109.26, 751.3, 6.85])
    ok('the two ways agree within a quarter of a million', abs(109.35 - sum(AID[y][0] for y in range(1992, 2005))) < .25, True)
    ok('control: 1993 to 2010 added against the printed total 190.97', abs(sum(v[0] for v in AID.values()) - 190.97) < .1, True)
    ok('days stand in the words', ['November 14, 2003' in words('The press opened; McCain and the foundation'), '22 February' in words('The power cut'), 'day after' in words('Two generators, nearly all 200,000 copies'), '8 March' in words('Politics denied, power back'), 'March 24' in words('Akayev fled')], [True] * 5)
    ok('four newspapers', 'four opposition newspapers' in words('The raid'), True); ok('every quotation has its source', all(q['source_key'] in SRC for q in QUO), True); ok('quotations', len(QUO), 42)
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    if '--check' not in sys.argv:
        for n, x in tables().items():
            with open(f'{ROOT}/tables/{n}', 'w', encoding='utf-8') as f: f.write(x)
    sys.exit(check())
