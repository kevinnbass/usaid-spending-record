"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and picks the 68 awards again out of the whole file."""
import argparse
import csv
import hashlib
import html
import re
import sys
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
LATE, BEF = 'signed with FHI 360 since July 1, 2011, dollars', 'signed with the Academy, dollars since October 2007'
SU, ZD = 'of it while the Academy was suspended, December 8, 2010 to June 30, 2011, dollars', 'signed with the suspended Academy, dollars'
AE, FH = 'signed with the Academy, dollars', 'signed with FHI 360, dollars'
NEW = {'FHI DEVELOPMENT 360 LLC', 'FAMILY HEALTH INTERNATIONAL'}
DAY, STOP = '2011-07-01', '2010-12-08'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def cents(v):
    return round(float(v)*100)


def usd(v):
    return ('−' if v < 0 else '')+f'${abs(v)/100:,.0f}'


def check(args):
    Y, A, S, X = [draw_card.table(n) for n in ('year_by_year', 'the_68_awards', 'the_sentences', 'every_signature')]
    Z = draw_card.table('while_it_was_suspended')
    ST = draw_card.table('the_state_award')[0]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(A), len(Y), len(S), len(X)) == (68, 16, 32, 726) and len(Z) == 21, 'a row is missing')
    award, year = defaultdict(int), defaultdict(int)
    for r in X:
        y = int(r['day'][:4])+(r['day'][5:7] >= '10')
        need(int(r['fiscal year']) == y, 'a fiscal year')
        need(r['counted as'] == ('FHI 360' if r['day'] >= DAY and r['name in the file'] in NEW else 'the Academy'), 'a name, '+r['award number'])
        award[r['award number'], r['counted as']] += cents(r['dollars'])
        year[y, r['counted as']] += cents(r['dollars'])
    for r in A:
        need((award[r['award number'], 'the Academy'], award[r['award number'], 'FHI 360']) == (cents(r[BEF]), cents(r[LATE])), 'the sum of '+r['award number'])
    under = defaultdict(int)
    for r in X:
        if STOP <= r['day'] < DAY and cents(r['dollars']):
            under[r['award number']] += cents(r['dollars'])
    need(under == {r['award number']: cents(r[ZD]) for r in Z} and all(r['first day of the award in the file'] < STOP for r in Z), 'an award under the suspension')
    s31 = sum(under.values())
    need(s31 == 3108524600 and all(cents(r[SU]) == (s31 if r['fiscal year'] == '2011' else 0) for r in Y), 'the 31 million')
    need(f'USAID signed {usd(s31)} more with the suspended Academy itself**, on {len(Z)} of the same awards' in page and f'USAID signed {usd(s31)} more with it' in page, 'the 31 million on the page')
    need('$31 million of the 2011 money' in alt, 'the 31 million in the description')
    more = sum(cents(r[LATE]) > 0 for r in A)
    need(more == 45 and f'{more} of the 68 got more' in page and f'{more} of the 68 got more' in limits and f'the last {68-more} lost $5 million in total, net' in alt, 'the 45 that got more')
    low = {r['award number'] for r in A if cents(r[LATE]) <= 0}
    moves = [(r['award number'], cents(r['dollars'])) for r in X if r['award number'] in low and r['counted as'] == 'FHI 360']
    plus, minus = sum(v for _, v in moves if v > 0), sum(v for _, v in moves if v < 0)
    need((len({a for a, v in moves if v > 0}), plus, minus) == (5, 97359700, -562912480), 'the new money of the last 23')
    need(f'The last {len(low)} lost {usd(-plus-minus)} in total, net: five of them got {usd(plus)} in new money, and USAID took {usd(-minus)} back' in page, 'the last 23 on the page')
    ends = {r['award number']: r['last day of the award, by USAspending on December 31, 2026'] for r in draw_card.table('when_they_ended')}
    need(set(ends) == {r['award number'] for r in A} and sum(v < STOP for v in ends.values()) == 3 == sum(v < DAY for v in ends.values()), 'the three that had ended')
    need('Three had ended before the suspension' in page and 'Three of the 68 awards had ended before the suspension' in limits, 'the three on the page')
    need('stand under both names' in page and 'stand under both names' in alt, 'both names')
    eth = next(r[LATE] for r in A if r['award number'] == 'AID663C000900417')
    need(f'signed {usd(cents(eth))} more on it' in page, 'the schools in Ethiopia')
    for r in Y:
        need((year[int(r['fiscal year']), 'the Academy'], year[int(r['fiscal year']), 'FHI 360']) == (cents(r[AE]), cents(r[FH])), 'the year '+r['fiscal year'])
        need(f"| {r['fiscal year']} | {usd(cents(r[AE]))} | {usd(cents(r[SU]))} | {usd(cents(r[FH]))} |" in page, 'a year on the page')
    after, before = sum(cents(r[LATE]) for r in A), sum(cents(r[BEF]) for r in A)
    need((after, sum(cents(r[FH]) for r in Y), sum(cents(r[AE]) for r in Y)) == (39346826063, after, before), 'the 393 million')
    need(f'USAID signed {usd(after)} more on them**' in page and f'| Together | {usd(before)} | {usd(s31)} | {usd(after)} |' in page, 'the sum on the page')
    need(all(f"| {usd(cents(r[BEF]))} | {usd(cents(r[LATE]))} | [{r['award number']}]({r['record']}) |" in page for r in A[:12]), 'an award on the page')
    need(all(f"{r['on the card']}, {r['place on the card']}, {float(r[LATE])/1e6:.0f}" in alt for r in A[:12]), 'an award in the description')
    need(all(f"{r['fiscal year']}: {float(r[AE])/1e6:.0f} and {float(r[FH])/1e6:.0f}" in alt for r in Y[2:9]), 'a year in the description')
    need(usd(cents(ST['dollars'])) in page and ST['dollars'] == '323688046.00', 'the State Department award')
    com, paid = 'committed since July 2011 by the foreign aid file, dollars', 'paid out since July 2011 by the foreign aid file, dollars'
    led = [r for r in A if r[com]]
    need(f"has {len(led)} of the 68 awards" in page and all(usd(100*sum(int(r[c]) for r in led)) in page for c in (com, paid)), 'the second file on the page')
    need(all(flat(r['its words']) in flat(page) for r in S if r['key'] not in ('kits', 'big', 'name', 'seventythree', 'settled')), 'a passage is wrong on the page')
    for text, n in ((page.split('](CARD.png)', 1)[1], 'page'), (alt, 'description'), (limits, 'limits')):
        words = flat(' '.join(r['its words'] for r in S)+' Prior to AED’s suspension and its ultimate dissolution, '+' '.join(r['its words'] for r in S))
        for z in re.findall(r'"([^"]+)"', text):
            need(flat(z) in words or all(any(flat(p) in flat(r['its words']) or flat(p) in words for r in S) for p in re.split(r'(?<=[.,]) (?=[A-Zae])', z)), 'the '+n+' quotes what is in no table: '+z[:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        for r in S:
            need(flat(r['its words']) in flat((args.papers/r['saved file']).read_text(encoding='utf-8', errors='replace')), r['saved file']+': '+r['its words'][:60])
        with (args.papers/'usaspending_aed_awards_all_receivers_20261229.csv').open(encoding='utf-8', newline='') as f:
            whole = [r for r in csv.DictReader(f) if r['Awarding Agency'] == 'Agency for International Development']
        need(len({(r['generated_internal_id'], r['Mod'], r['Action Date'], r['Transaction Amount'], r['Transaction Description']) for r in whole}) == len(whole), 'a row stands twice')
        old = {r['Award ID'] for r in whole if r['Recipient Name'].startswith('ACADEMY') and r['Action Date'] < DAY}
        late = [r for r in whole if r['Recipient Name'] in NEW and r['Action Date'] >= DAY]
        need({r['Award ID'] for r in late} & old == {r['award number'] for r in A}, 'the 68 out of the whole file')
        need(sum(cents(r['Transaction Amount']) for r in late if r['Award ID'] in old) == after, 'the sum out of the whole file')
        again = [r for r in whole if r['Recipient Name'].startswith('ACADEMY') and STOP <= r['Action Date'] < DAY and r['Award ID'] in {x['award number'] for x in A} and cents(r['Transaction Amount'])]
        need(sum(cents(r['Transaction Amount']) for r in again) == s31 and {r['Award ID'] for r in again} == set(under), 'the 31 million out of the whole file')
        with (args.papers/'ledger_rows_of_the_awards.csv').open(encoding='utf-8', newline='') as f:
            second = [r for r in csv.DictReader(f) if r['date'] >= '2011-07']
        for c, o in ((com, '1'), (paid, '0')):
            need(abs(sum(float(r['dollars']) for r in second if r['obligation'] == o)-sum(int(r[c]) for r in led)) < 70, 'the second file')
        print(len(S), 'quotations found in their papers, the 68 awards and the 21 picked again out of', len(whole), 'signatures.')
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
