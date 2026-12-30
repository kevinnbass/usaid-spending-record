"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage and price in its saved page."""
import argparse
import csv
import hashlib
import re
import sys
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'You could hire Rosa Martinez for 57 cents an hour'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', t.lower())


def check(args):
    R, V, Y = [draw_card.table(n) for n in ('the_passages', 'one_hour', 'the_days')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(R), len(V), len(Y)) == (32, 4, 4), 'a row is missing')
    for r in V:      # the number of a row stands in its own words
        c = int(r['cents an hour'])
        need((f'{c} cents' if c < 100 else f'${c/100:.2f}') in r['the words'], 'a price and its words: '+r['year'])
    p = {(r['year'], r['whose']): int(r['cents an hour']) for r in V}
    for y in ('1990', '1991'):
        need(f"| {y} | {p[y, 'the ad']} cents | ${p[y, 'American minimum wage']/100:.2f} |" in page, 'the table on the page: '+y)
        need(f"{y}: the ad {p[y, 'the ad']} cents" in alt and f"${p[y, 'American minimum wage']/100:.2f}" in alt, 'the description: '+y)
    d = [date.fromisoformat(r['day']) for r in Y]
    need([(x-d[0]).days for x in d] == [0, 3, 9, 16], 'the days')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.'), 'headline')
    body = page.split('](CARD.png)', 1)[1]
    for r in R:
        need(r['the words'] in body or r['key'] in ('trade', 'approved', 'senate_agrees'), 'a passage is wrong on the page: '+r['key'])
    said = [flat(r['the words']) for r in R]
    for name, words in (('the page', page), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words.replace('"Rosa Martinez"', 'Rosa Martinez')):
            need(any(flat(quoted) in w or w in flat(quoted) for w in said), name+' quotes what is in no table: '+quoted[:60])
    drawn = (ROOT/'build/draw_card.py').read_text(encoding='utf-8')
    for name, words in (('the page', page), ('the description', alt), ('the card', drawn)):
        for bad in ("USAID's ad", 'still the law', 'every year since', 'lied'):
            need(bad not in words, name+' says: '+bad)
    for words, where in (('did not pay for the ad', page), ('did not pay for the ad', drawn), ('everything the foundation did', alt), ('real person', limits)):
        need(words in where, 'missing: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat((args.papers/n).read_text(encoding='utf-8', errors='replace')) for n in {r['saved file'] for r in R+V}}
        for r in R+V:
            need(flat(r['the words']) in text[r['saved file']], r['saved file']+': '+r['the words'][:60])
        print(len(R+V), 'passages and prices found in their pages.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+n)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, n = line.split('  ', 1)
        need(digest(ROOT/n) == a, n)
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
