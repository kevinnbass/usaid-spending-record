#!/usr/bin/env python3
"""Counts every number of this page again, draws both cards again and holds the files against MANIFEST.sha256.
  python3 -IB build/count.py --check                    writes nothing; exit 1 when something differs
  python3 -IB build/count.py --check --papers FOLDER    also reads table 2 and every quotation out of the three PDFs, saved under the names in sources.tsv (needs pdftotext)"""
import csv, hashlib, io, json, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageChops
ROOT = Path(__file__).resolve().parent.parent; BAD = []
def ok(what, good):
    print('OK ' if good else 'BAD', what); good or BAD.append(what)
def tsv(n): return list(csv.DictReader(io.StringIO((ROOT/n).read_text(encoding='utf-8')), delimiter='\t', quoting=csv.QUOTE_NONE))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def plain(s):
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('"', "'"), ('—', '-'), ('–', '-')): s = s.replace(a, b)
    return re.sub(r'[\s-]+', '', s)
def sheet(pdf, n, *how): return subprocess.run(['pdftotext', *how, '-f', str(n), '-l', str(n), str(pdf), '-'], check=True, capture_output=True, text=True).stdout
def table2(text):
    t = text[text.index('Table 2. Methods'):text.index('The reported connections are')]; R = []
    for l in t.splitlines():
        m = re.match(r'(20\d\d)\s{3,}(.+?)\s{3,}([\d,]{7,})\s*$', l)
        if m: R.append([m[1], m[3].replace(',', ''), m[2].strip()])
        elif R and re.match(r'\s{10,}\S', l): R[-1][2] += ' '+l.strip()
    return R
def main(papers):
    T, Q, S = tsv('tables/connections_by_year.tsv'), {r['key']: r for r in tsv('tables/quotations.tsv')}, {r['id']: r for r in tsv('sources.tsv')}
    page, limits = (ROOT/'README.md').read_text(encoding='utf-8'), (ROOT/'LIMITS.md').read_text(encoding='utf-8')
    num = lambda k, p: float(re.search(p, Q[k]['exact_words'])[1].replace(',', ''))
    total, people, lamps, share = num('passage', r'total of ([\d.]+) million'), num('passage', r'approximately (\d+) million'), num('share_78', r'([\d.]+) million or'), num('share_78', r'or (\d+) percent')
    ok('10.6 million connections times five people is 53 million', round(total*5, 1) == people == 53 and 'five people on average' in Q['passage']['exact_words'])
    ok('8.3 of 10.6 million is 78 percent', round(100*lamps/total) == share == 78 and num('share_78', r'the ([\d.]+) million') == total)
    ok('two million larger connections, ten million people: five each, too', 'two million' in Q['two_million']['exact_words'] and num('two_million', r'than (\d+) million') == 2*5)
    V = {r['year']: int(r['reported_connections']) for r in T}
    ok('2014: 2,792 megawatts times 2,000', num('method_2014', r'the ([\d,]+) megawatts')*2000 == V['2014'] == 5584000)
    ok('2017 in the table is the 10.6 million of the report', V['2017'] == round(total*10**6))
    ok('12 million lanterns are 20 percent of 60 million', num('cap', r'at (\d+) million') == num('cap', r'(\d+) million connections goal')*num('cap', r'\((\d+) percent')/100)
    ok('four years, four methods', list(V) == ['2014', '2015', '2016', '2017'] and len({r['method_as_printed'] for r in T}) == 4)
    ok('the table on the page is the table', all(f"| {r['year']} | {int(r['reported_connections']):,} | {r['method_as_printed']} |" in page for r in T))
    said = re.findall(r'[“"]([^“”"\n]{12,})[”"]', re.sub(r'!\[[^\]]*\]', '', page)+limits); all_words = plain(' '.join(r['exact_words'] for r in Q.values()))
    lost = [s for s in said if plain(s.rstrip('.')) not in all_words]; ok(f'{len(said)} quotations on the page and in LIMITS.md stand in tables/quotations.tsv {lost or ""}', len(said) > 10 and not lost)
    P = json.loads((ROOT/'build/passage.json').read_text(encoding='utf-8')); ok('the passage on the card is the quotation', plain(Q['passage']['exact_words']) in plain(P['all_words_in_the_cut']) and plain(P['words_in_yellow']) in plain(Q['passage']['exact_words']))
    sys.path.insert(0, str(ROOT/'build')); import draw
    for f, d in (('CARD.png', draw.passage), ('CARD_2.png', draw.chart)):
        a, b = d().convert('RGB'), Image.open(ROOT/f).convert('RGB'); ok(f'{f} drawn again, pixel for pixel', a.size == b.size and ImageChops.difference(a, b).getbbox() is None)
    if papers:
        for s in S.values(): ok(f"{s['file']} is the same file", sha(Path(papers)/s['file']) == s['sha256'])
        for r in Q.values():
            s = S[r['source']]; a, *z = (int(x)+int(s['sheet_minus_printed_page']) for x in r['printed_page'].split('-')); t = {h: ''.join(sheet(Path(papers)/s['file'], n, *h) for n in range(a, (z or [a])[0]+1)) for h in ((), ('-raw',))}
            if z: t = {h: re.sub(r'17\s+Such devices.*?International Development\s+11', '', x, flags=re.S) for h, x in t.items()}      # the notes and the foot of page 11 stand between the two halves
            ok(f"{r['key']}: in {s['file']}, page {r['printed_page']}", any(plain(r['exact_words']) in plain(x) for x in t.values()))
        ok('table 2 read out of the audit', table2(sheet(Path(papers)/S['S2']['file'], 15, '-layout')) == [[r['year'], r['reported_connections'], r['method_as_printed']] for r in T])
        ok('control: a changed quotation is not found', plain(Q['five']['exact_words'].replace('five', 'six')) not in plain(sheet(Path(papers)/S['S1']['file'], 8)))
    M = dict(reversed(l.split('  ', 1)) for l in (ROOT/'MANIFEST.sha256').read_text().splitlines()); F = {p.relative_to(ROOT).as_posix(): sha(p) for p in ROOT.rglob('*') if p.is_file() and p.name != 'MANIFEST.sha256' and '__pycache__' not in p.parts}
    ok(f'MANIFEST.sha256, {len(M)} files', M == F)
    print('count: PASS' if not BAD else f'count: {len(BAD)} BAD'); return bool(BAD)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] != ['--check'] or len(a) not in (1, 3) or len(a) == 3 and a[1] != '--papers': sys.exit(__doc__)
    sys.exit(main(a[2] if len(a) == 3 else None))
