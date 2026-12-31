"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every number and quotation in its saved page."""
import argparse
import csv
import hashlib
import html
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'USAID graded its own homework'
A, B, UA, UB = 'let stand, dollars', 'rejected at first, dollars', 'of what was let stand: questioned as unsupported', 'of what was rejected: questioned as unsupported'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(re.sub(r'<[^>]+>', '', t)).lower())


def check(args):
    X = draw_card.table('the_next_half_year')
    Q = draw_card.table('the_second_bill_in_iraq')
    R, V, I, G, S, D = [draw_card.table(n) for n in ('the_26_half_years', 'the_revised_decisions', 'one_bill_in_iraq', 'signed_later_with_the_same_group', 'the_sentences', 'the_139_decisions')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    a, b, u = [sum(int(r[k]) for r in R) for k in (A, B, UA)]
    need((len(R), a, b, u) == (26, 945931562, 703808760, 619183678), 'the sums of the half-years')
    need(sum(int(r[A]) > int(r[B]) for r in R) == 19, '19 of 26')
    want = ['April to September 2009']+[x for y in range(2009, 2022) for x in (f'October {y} to March {y+1}', f'April to September {y+1}')][:-1]
    need([r['half-year'] for r in R] == want, 'a half-year is missing or twice')
    own = [r for r in V if r['who changed it'] == 'USAID']
    need((len(V), len(own), sum(int(r[B]) for r in own), sum(int(r['rejected at the end, dollars']) for r in own)) == (6, 4, 115419729, 2695226), 'the revised decisions')
    need([int(r['dollars']) for r in I] == [314760396, 40043349, 38149310, 39900000, 39891000, 2575000], 'the bill in Iraq')
    q = [int(r['dollars']) for r in Q]
    need(q == [69707089, 3655779, 73362868, 6632] and q[0]+q[1] == q[2], 'the second bill in Iraq')
    need([(int(r[B]), int(r['rejected at the end, dollars'])) for r in V if r['who'] == 'BearingPoint, second Iraq contract'] == [(q[2], q[3])], 'the second bill and the revised decisions')
    need([int(r[B]) >= q[2] for r in R if r['half-year'] == 'October 2009 to March 2010'] == [True], 'the second bill is larger than its half-year')
    need(round(sum(float(r['net dollars signed by USAID']) for r in G)/1e6) == 183, 'signed later')
    n, m = [[int(r[k]) for r in D] for k in ('decisions', 'dollars let stand')]
    need((n, sum(n), sum(m), sum(m[:2]), sum(m[2:])) == ([95, 37, 6, 1], 139, 63296018, 58469132, 4826886), 'the 139 decisions')
    for r in D:
        need(f"| {r['decisions']} | ${int(r['dollars let stand']):,} |" in page, 'the page: '+r['the words'])
    for w in ('132 of 139', '$58,469,132 of $63,296,018', '$4,826,886'):
        need(page.count(w) == 2, 'the sample on the page: '+w)
    need('132 of 139' in limits, 'the sample in the limits')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.') and len(alt) < 1200, 'headline or ALT')
    for r in R:
        need(f"| {r['half-year']} | ${int(r[A]):,} | ${int(r[B]):,} |" in page, 'the page: '+r['half-year'])
    need(len(X) == 1 and X[0]['half-year'] == 'April to September 2022', 'the next half-year')
    for name, words in (('the page', page), ('the limits', limits)):
        need(f"${int(X[0][A]):,}" in words and f"${int(X[0][B]):,}" in words and X[0]['address'] in words, name+': the next half-year')
        need('no such total' not in words and 'tables end on' not in words, name+' says that the tables stop')
    for r in V:
        need(f"| {r['who']} | ${int(r[B]):,} | ${int(r['rejected at the end, dollars']):,} | {r['who changed it']} |" in page, 'the page: '+r['who'])
    for r in I+Q:
        need(f"${int(r['dollars']):,}" in page, 'the page: '+r['what'])
    for w in ('$1.65 billion', '$946 million', '$704 million', '19 of 26', '$619 million', '$39.9 million', '$2.6 million', '$96.8 million', '$205.0 million', '$73.4 million', '$6,632'):
        need(w in alt, 'missing in the description: '+w)
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt), ('the card', drawn)):
        for bad in ('stolen', 'wasted', 'fraud', 'illegal', '$131', 'six times out of six', 'until today', 'paid back', 'was one group', 'president', 'Trump', 'Obama', 'Biden'):
            need(bad not in words, name+' says: '+bad)
    said = [flat(r['the words']) for r in S]
    for name, words in (('the page', page), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: (args.papers/n).read_text(encoding='utf-8', errors='replace') for n in {r['saved file'] for r in R+X+V+I+Q+G+S+D}}
        words = {n: flat(t) for n, t in text.items()}
        for r in S+V+I+Q+D:
            need(flat(r['the words']) in words[r['saved file']], r['saved file']+': '+r['the words'][:60])
        for r in R+X:
            for k, kind in ((A, 'allowed'), (B, 'disallowed')):
                n, m = f'{int(r[k]):,}', f'{int(r[UA if k == A else UB]):,}'
                hit = [i for i, l in enumerate(text[r['saved file']].split('\n')) if n in l and m in l]
                need(hit, r['half-year']+': '+n)
                near = ' '.join(text[r['saved file']].split('\n')[max(0, hit[0]-1):hit[0]+2])
                need(re.search(r'\b'+kind+r'\b', near, re.I), r['half-year']+': '+kind)
        for r in G:
            need(str(float(r['net dollars signed by USAID']))[:11] in text[r['saved file']], 'signed in '+r['budget year'])
        print(len(R+X)*4, 'numbers of the half-years and', len(S+V+I+Q+D), 'passages found in their pages.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ', 1)
        need(digest(ROOT/n) == h, n)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL — '+str(exc))
