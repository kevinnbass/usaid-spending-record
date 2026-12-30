"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper."""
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
TITLE = 'USAID sent checkers to six wells in Somalia. They found one working.'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    for a, b in (('ﬃ', 'ffi'), ('ﬀ', 'ff'), ('ﬁ', 'fi'), ('ﬂ', 'fl')):
        t = t.replace(a, b)
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def check(args):
    W, C, S = [draw_card.table(n) for n in ('the_twelve_wells', 'the_two_counts', 'the_sentences')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    q = {r['key']: r['its words'] for r in S}
    need((len(W), len(C), len(S), len(q)) == (12, 2, 37, 37), 'a row is missing')
    n = {g: sum(r['group on the card'] == g for r in W) for g in ('worked', 'did not work', 'not confirmed', 'not on the list')}
    need(list(n.values()) == [1, 2, 3, 6], 'the twelve wells')
    # the counts once more, out of the sentences themselves
    word = {'one': 1, 'three': 3, 'six': 6}
    m = re.search(r'build (\d+) wells in 6 districts.*only (\w+) of (\w+) wells they were meant to check, and only (\w+) of those was working', q['wells'])
    built, seen, sent, works = int(m[1]), word[m[2]], word[m[3]], word[m[4]]
    need((built, sent, seen, works) == (len(W), sum(n.values())-n['not on the list'], n['worked']+n['did not work'], n['worked']), 'the wells against the audit')
    m = re.search(r'during (\d+) of the (\d+) monitoring', q['proof'])
    need((m[1], m[2]) == (C[0]['without'], C[0]['all']) and int(m[2])-int(m[1]) == int(C[0]['rest']), 'the checks against the audit')
    m = re.search(r'Of the (\d+) .* (\d+) were identified', q['four'])
    left = re.search(r'remaining (\d+)', q['noreason'])[1]
    need((m[1], m[2], left) == (C[1]['all'], C[1]['rest'], C[1]['without']) and int(m[1])-int(m[2]) == int(left), 'the recommendations against the report')
    need(page.startswith(f'# {TITLE}\n') and alt.startswith('Title: '+TITLE) and len(alt) < 1700, 'headline or ALT')
    need(all(v in flat(page) for v in map(flat, q.values()) if v not in (flat(q[k]) for k in ('travel', 'hired', 'sites', 'reported', 'eyes', 'tpm', 'elmi'))), 'a passage is wrong on the page')
    pool = ''.join(flat(v)+'|' for v in q.values())+flat("Couldn't be verified never built COR Actionable TPM couldn't be confirmed")+'|couldntbeverified|neverbuilt|'
    for name, text in (('the page', page.replace('> "', '"')), ('the description', alt)):
        for a in re.findall(r'"([^"\n]+)"', text):
            need(flat(a) in pool, name+' quotes what is in no table: '+a[:60])
    for name, text in (('the page', page.split('](CARD.png)')[0]), ('the description', alt)):
        need(all(x in text for x in ('1 worked', "2 didn't work", "3 couldn't be confirmed", "6 weren't on the list")), 'a count in '+name)
    need('for 18 of 21 checks' in alt and '18 of them dark' in page and '**18 of 21.**' in page and 'held 35 of its' in page and '**That the 31 recommendations' in limits and 'after four of eight visits' in limits, 'a count in words')
    need(re.search(r'only (\w+) out of (\w+) visits', q['fourofeight']).groups() == ('four', 'eight') and '56 visits' in q['visits56'], 'the visits')
    need(page.index('## What speaks against') < page.index(q['ownsystem']) < page.index('2. **The checkers were hired'), 'the best answer against us comes first')
    need(all(f'| {a} | {b}' in page for a, b in ((built, 'supposed'), (sent, 'the checkers'), (seen, 'they could'), (works, 'was working'))), 'the table of the wells')
    need("three couldn't be verified, two didn't work and one did" in limits, 'the limits')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if not r['address'].startswith('http'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r in S:
            need(flat(r['its words']) in flat((args.papers/r['saved file']).read_text(encoding='utf-8', errors='replace')), r['key']+': not in its paper')
        print(len(S), 'quotations found in their papers.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, name = line.split('  ', 1)
        need(digest(ROOT/name) == a, name)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, TypeError) as exc:
        sys.exit('count: FAIL — '+str(exc))
