#!/usr/bin/env python3
"""The plan to slow births in poor countries, 1974 to 1977: tests every number and every quoted line of this page.
  python3 build/count.py --check                 exit 1 when a number, a quotation or a table has changed
  python3 build/count.py --check --papers DIR    also looks for each quotation in the saved web pages (DIR/d113.html, d114.html ... d284.html)
Python 3, standard library only."""
import csv, datetime, html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tsv(n):
    with open(f'{ROOT}/tables/{n}.tsv', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t'))
def words(): return tsv('1_what_the_documents_say')
def countries(): return [r['country'] for r in tsv('2_the_13_countries')]
def india(): return tsv('3_india_sterilizations_by_state')
COLS = ('target_1975_76', 'done_1975_76', 'target_1976_77', 'done_1976_77')
WANT = (2485000, 2624755, 4255500, 8132209)
NAMES = ['India', 'Bangladesh', 'Pakistan', 'Nigeria', 'Mexico', 'Indonesia', 'Brazil', 'Philippines', 'Thailand', 'Egypt', 'Turkey', 'Ethiopia', 'Colombia']
def flat(s): return re.sub(r'\s+', ' ', html.unescape(s).replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\u00a0', ' ')).strip()
def check(papers=None):
    bad = []
    def ok(what, got, want=True):
        print('OK ' if got == want else 'BAD', what, got if got != want or not isinstance(got, bool) else '', '' if got == want else f'wanted {want}'); got == want or bad.append(what)
    rows = india(); st = [r for r in rows if r['state'] != 'Total']; total = [r for r in rows if r['state'] == 'Total'][0]
    ok('rows of states and territories', len(st), 31)
    for c, w in zip(COLS, WANT): ok(f'{c}: printed total', int(total[c]), w); ok(f'{c}: the rows added up', sum(int(r[c] or 0) for r in st), w)
    ok('1976-77 over the target, percent', round(100 * (WANT[3] / WANT[2] - 1)), 91)
    ok('the 13 countries', countries(), NAMES)
    ok('days from the order to the lunch', (datetime.date(1974, 5, 31) - datetime.date(1974, 4, 24)).days, 37)
    w = words(); text = ' | '.join(flat(r['exact_words']) for r in w)
    for q in ('almost half (47%) of the present population growth', '3 billion below it in 2050', 'a two-child family on the average', 'over 11 billion'): ok('number in the quoted lines: ' + q, q in text)
    with open(f'{ROOT}/README.md', encoding='utf-8') as f: readme = flat(f.read())
    for n in ('8,132,209', '4,255,500', '47 percent', '3 billion', '13 countries'): ok('in README: ' + n, n in readme)
    quoted = re.findall(r'"([^"]{12,})"', readme); ok('quotations in README that are not in table 1', [q for q in quoted if q.rstrip('.,?') not in text], [])
    if papers:
        for r in w:
            d = r['address'].rsplit('/', 1)[1]
            with open(os.path.join(papers, d + '.html'), encoding='utf-8') as f: page = flat(re.sub(r'<[^>]+>', '', f.read()))
            ok(f'{d}: {r["exact_words"][:50]}', flat(r['exact_words']) in page)
            ok(f'{d}: a planted line is not found', flat(r['exact_words']) + ' zebra' in page, False)
    print('ALL OK' if not bad else f'{len(bad)} BAD'); return bool(bad)
if __name__ == '__main__':
    a = sys.argv[1:]; sys.exit(check(a[a.index('--papers') + 1] if '--papers' in a else None))
