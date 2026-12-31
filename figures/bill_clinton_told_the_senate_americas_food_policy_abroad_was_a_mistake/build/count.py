"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and reads every year out of the USDA file again."""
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
COLS = {'from abroad, 1,000 tons': 'Imports', 'eaten, 1,000 tons': 'Domestic Consumption', 'harvest in Haiti, milled, 1,000 tons': 'Production',
        'in store at the start, 1,000 tons': 'Beginning Stocks', 'in store at the end, 1,000 tons': 'Ending Stocks'}
IMP, EAT, OWN, _, _ = COLS
ALL, USA = 'shipped in, calendar year, 1,000 tons', 'American part of that, 1,000 tons'
SH = 'from abroad for every 100 tons eaten'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def check(args):
    Y, S, B = [draw_card.table(n) for n in ('rice_by_year', 'the_sentences', 'six_pounds')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(Y), len(S), len(B)) == (51, 29, 2), 'a row is missing')
    by = {int(r['year on the card']): {k: int(r[k]) for k in (*COLS, SH, ALL)} | {USA: int(r[USA]) if r[USA].isdigit() else None} | {'period': r['period'], 'file': int(r['market year in the USDA file'])} for r in Y}
    need(sorted(by) == list(range(1976, 2027)) and all(r['file'] == y-1 for y, r in by.items()), 'the years')
    for y, r in by.items():
        need(r[SH] == round(100*r[IMP]/r[EAT]), f'the share of {y}')
        need(r[IMP]+r[OWN]+r['in store at the start, 1,000 tons'] == r[EAT]+r['in store at the end, 1,000 tons'], f'the balance of {y}')
        need(y == 1976 or r['in store at the start, 1,000 tons'] == by[y-1]['in store at the end, 1,000 tons'], f'the store of {y}')
    head, body = page.split('](CARD.png)', 1)
    need(page.startswith("# Bill Clinton told the Senate America's food policy abroad was a mistake\n") and alt.strip() in head and len(alt) < 900, 'headline or ALT')
    for y in (1985, 1986, 1994, 1995, 2010, 2025):
        r = by[y]
        need(f"| {r['period']} | {r[IMP]},000 | {r[EAT]},000 | {r[OWN]},000 | {r[SH]} |" in body, f'{y} on the page')
    for s in (f'{by[1985][SH]} in 1985', '1986: Haiti opens its market', f'{by[1994][SH]} in 1994', f'{by[1995][SH]} in 1995', f'{by[2010][SH]} in 2010', f'{by[2025][SH]} in 2025', 'is 2006', 'From abroad means every country', 'in 1986, before Clinton'):
        need(s in alt, 'the description: '+s)
    need(max(r[SH] for y, r in by.items() if 1985 <= y <= 2025) == by[2006][SH] and f'that column stands at {by[2006][SH]}' in limits, 'the highest')
    five = lambda a: 100*sum(by[y][IMP] for y in range(a, a+5))/sum(by[y][EAT] for y in range(a, a+5))
    ten = lambda a: round(sum(by[y][OWN] for y in range(a, a+10))/10)
    way = lambda y: 100*by[y][IMP]/(by[y][IMP]+by[y][OWN])
    need(f'it is {five(2008):.0f} for the years to June 2008' in body and f'and {five(2021):.0f} for those to June 2021' in body, 'the five-year shares')
    need(all(f'{ten(1976)},000 tons a year in 1976 to 1985 and {ten(2016)},000 in 2016 to 2025' in x for x in (body, limits)), 'the ten-year harvests')
    need(f'{way(1985):.1f} in 1985, {way(2010):.1f} in 2010 and {way(2025):.1f} in 2025' in body, 'the second way')
    us = lambda *n: round(100*sum(by[y][USA] for y in n)/sum(by[y][ALL] for y in n))
    need([y for y, r in by.items() if r[USA] is None] == [2026], 'a year without its American part')
    need(all(f'{us(2010)} were American in 2010 and {us(2025)} in 2025' in x for x in (body, limits)), 'the American part')
    need(all(f'over five years it is {us(*range(2008, 2013))} for 2008 to 2012 and {us(*range(2021, 2026))} for 2021 to 2025' in x.replace('Over', 'over') for x in (body, limits)), 'the American part over five years')
    need(f'{by[2010][USA]},000 of {by[2010][ALL]},000 tons were American in 2010 and {by[2025][USA]},000 of {by[2025][ALL]},000 in 2025. That is {us(2010)} and {us(2025)} of' in body and f'from {by[2010][USA]},000 to {by[2025][USA]},000' in body and f'{us(2011)} in 2011 and {us(2012)} in 2012.' in body, 'the American tons')
    low = [by[y][SH] for y in range(1982, 1986)]
    need(f'From 1982 to 1985 it was {min(low)} to {max(low)} of every 100 tons, but in 1980 it was {by[1980][SH]} and in 1981 {by[1981][SH]}.' in body and f'gives {by[2026][SH]} for the year to June 2026' in limits, 'the other years')
    q = {r['key']: r['its words'] for r in S}
    need(all(r['its words'] in body for r in S if r['key'] not in ('title', 'next', 'envoy', 'before', 'share')), 'a passage is wrong below the picture')
    need(q['mistake'].startswith(draw_card.SAID) and f'"{draw_card.SAID}"' in alt and draw_card.LIMIT in alt, 'the words on the card')
    need(q['thin'] in limits, 'the thin harvest data')
    need(all(f"${r['price of six pounds, dollars']}" in x for r in B for x in (limits, q['prices'])), 'a price')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = lambda n: (args.papers/n).read_text(encoding='utf-8-sig', errors='replace')
        for r in S:
            need(flat(r['its words']) in flat(text(r['saved file'])), r['saved file']+': '+r['its words'][:60])
        need('this is a sentence nobody said' not in flat(text('ap_haiti_2010.txt')), 'control')
        usda = {}
        with (args.papers/'psd_haiti_rice.csv').open(encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                need((r['Country_Name'], r['Commodity_Description']) == ('Haiti', 'Rice, Milled'), 'another country or crop')
                usda[int(r['Market_Year']), r['Attribute_Description']] = float(r['Value'])
        for y, r in by.items():
            need(all(usda[r['file'], c] == r[k] for k, c in COLS.items()), f'{y} against the USDA file')
            need(usda[r['file'], 'TY Imports'] == r[ALL] and usda[r['file'], 'TY Imp. from U.S.'] == (r[USA] or 0), f'the American part of {y} against the USDA file')
        print_ = text('chrg111_61631_html.txt')
        need(len(re.findall(r'\brice\b', print_, re.I)) == 1 and len(re.findall(r'\bfood\b', print_[print_.index('because of what I did.'):], re.I)) > 5, 'the word rice in the hearing')
        need('7,000 metric tons in 1985 to 25,000 metric tons in 1986' in re.sub(r'\s+', ' ', text('ers_rcs16a01.txt')) and (by[1985][IMP], by[1986][IMP], by[1995][IMP]) == (7, 25, 207), "the report's own years")
        print(len(S), 'quotations found in their papers,', len(Y), 'years read out of the USDA file again.')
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
