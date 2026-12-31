"""Adds up every action again and checks tables, page, card and all pixels. --papers FOLDER counts from the saved government rows."""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Of every USAID dollar for Haiti, 2.64 cents had a Haitian address.'
HALVES = {'2010 to 2019': (2010, 2019), '2010 to 2014': (2010, 2014), '2015 to 2019': (2015, 2019)}
GROUPS = ('Haiti', 'United States', 'another country', 'no name given')
NAMELESS = {'DOMESTIC AWARDEES (UNDISCLOSED)', 'FOREIGN AWARDEES (UNDISCLOSED)', 'MISCELLANEOUS FOREIGN AWARDEES', 'MISCELLANEOUS FOREIGN CONTRACTORS'}
CODES = {'HTI': 'Haiti', 'UKR': 'Ukraine', 'BGD': 'Bangladesh', 'AFG': 'Afghanistan', 'IRQ': 'Iraq', 'ETH': 'Ethiopia'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cents(s):
    """whole cents, no rounding"""
    m = re.fullmatch(r'(-?)(\d+)(?:\.(\d{1,2})0*)?', s)
    need(m, 'no sum: '+s)
    return (-1 if m[1] else 1)*(int(m[2])*100+int((m[3] or '0').ljust(2, '0')))


def money(c):
    return f"{'-' if c < 0 else ''}${abs(c)//100:,}.{abs(c)%100:02d}"


def plain(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def budget(day):
    return int(day[:4])+(day[5:7] >= '10')


def known_zero(rows, r):
    """the guarantee stands among the actions, with an address in Haiti and no dollars"""
    return [(x['day'], x['address of the recipient'], cents(x['dollars'])) for x in rows if x['award'] == r['award']] == [(r['day'], 'Haiti', 0)] and cents(r['committed, dollars']) == 0


def check(args):
    T, A, K, Q, Y, V, S = [draw_card.table(n) for n in ('haiti_actions', 'by_address', 'ranking', 'six_countries', 'six_countries_by_year', 'the_order', 'passages')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(len(T) == len({r['transaction'] for r in T}) == 3521, 'the number of actions')
    need(all(budget(r['day']) == int(r['budget year']) and r['address of the recipient'] in GROUPS for r in T), 'a day or an address')
    need(len(A) == 15, 'a row by address')
    for r in A:
        a, b = HALVES[r['budget years']]
        rows = [x for x in T if a <= int(x['budget year']) <= b]
        mine = [x for x in rows if r['address of the recipient'] in ('all', x['address of the recipient'])]
        c, whole = (sum(cents(x['dollars']) for x in z) for z in (mine, rows))
        need(len(mine) == int(r['actions']) and c == cents(r['dollars']) and f'{100*c/whole:.2f}' == r['cents of each dollar'], 'by address: '+r['budget years']+' '+r['address of the recipient'])
        need(f"| {r['budget years']} | {r['address of the recipient']} | {len(mine):,} | {money(c)} | {r['cents of each dollar']} |" in page, 'by address, on the page')
    sums, times = defaultdict(int), defaultdict(int)
    for x in T:
        k = x['recipient, if it is one of the twelve on the card'] or {'Haiti': 'Everybody with an address in Haiti', 'no name given': 'No name given'}.get(x['address of the recipient'])
        if k:
            sums[k] += cents(x['dollars'])
            times[k] += 1
    need([r['recipient'] for r in K] == sorted(sums, key=lambda k: -sums[k]) and len(K) == 14, 'the order of the list')
    for r in K:
        c = sums[r['recipient']]
        need(c == cents(r['dollars']) >= 5e9 and times[r['recipient']] == int(r['actions']), 'the list: '+r['recipient'])
        need(f"| {r['rank']} | {r['recipient']} | {r['address']} | {r['actions']} | {money(c)} |" in page, 'the list, on the page: '+r['recipient'])
        need(f"{'all 79 names in Haiti together' if 'in Haiti' in r['recipient'] else 'no name in the receiver field' if r['recipient'] == 'No name given' else r['recipient']} {c/1e8:.0f}" in alt, 'the list, in words: '+r['recipient'])
    haiti = sums['Everybody with an address in Haiti']
    need(sum(c > haiti for k, c in sums.items() if k != 'No name given') == 8 and f"{sums['Chemonics']/haiti:.2f} times" == '3.33 times' and '3.33 times' in page, 'eight above Haiti')
    need(len(Q) == 6, 'a country')
    for r in Q:
        rows = [y for y in Y if y['country of the work'] == r['country of the work']]
        cols = ('dollars', 'recipients with an address in that country, dollars', 'recipients without a name or country, dollars')
        c = [sum(cents(y[k]) for y in rows) for k in cols]
        own, none = r['address in that country, cents of each dollar'], r['without a name or country, cents of each dollar']
        need(c == [cents(r[k]) for k in cols] and sum(int(y['actions']) for y in rows) == int(r['actions']), 'the years of '+r['country of the work'])
        need((own, none) == tuple(f'{100*v/c[0]:.2f}' for v in c[1:]), 'the cents of '+r['country of the work'])
        need(f"| {r['country of the work']} | {int(r['actions']):,} | {money(c[0])} | {own} | {none} |" in page, 'a country on the page: '+r['country of the work'])
        if r['country of the work'] == 'Haiti':
            need(c == [sum(cents(x['dollars']) for x in T if g in ('', x['address of the recipient'])) for g in ('', 'Haiti', 'no name given')], 'two counts of Haiti')
            need(f'{100*(c[1]+c[2])/c[0]:.2f} cents' in page, 'the share with all that has no name')
    known = {x['transaction']: x for x in T}
    for r in V:
        need((r['country of the work in the file'] == 'Haiti') == (r['transaction'] in known) and (r['transaction'] not in known or cents(known[r['transaction']]['dollars']) == cents(r['dollars'])), 'the order')
    need(sum(cents(r['dollars']) for r in V if r['country of the work in the file'] == 'Haiti') == 4100000000, 'the 41 million dollars')
    order = sum(cents(r['dollars']) for r in V)
    need(money(order) == '$65,681,017.74' and all(money(order) in w for w in (page, limits)) and all('65.7 million' in w for w in (page, alt)), 'the whole order')
    Z, E = draw_card.table('haiti_by_year'), draw_card.table('haitian_addresses_2010')
    need([r['budget year'] for r in Z] == [str(n) for n in range(2010, 2020)], 'the ten years')
    for r in Z:
        rows = [x for x in T if x['budget year'] == r['budget year']]
        c = [sum(cents(x['dollars']) for x in rows if g in ('', x['address of the recipient'])) for g in ('', 'Haiti', 'no name given', 'United States', 'another country')]
        need(c == [cents(r[k]) for k in ('dollars', 'address in Haiti, dollars', 'no name given, dollars', 'United States, dollars', 'another country, dollars')], 'the budget year '+r['budget year'])
        share = [f'{100*v/c[0]:.2f}' for v in c[1:3]]
        need(share == [r['address in Haiti, cents of each dollar'], r['no name given, cents of each dollar']], 'the cents of '+r['budget year'])
        need(f"| {r['budget year']} | {money(c[0])} | {money(c[1])} | {share[0]} | {money(c[2])} | {share[1]} |" in page, 'a budget year on the page: '+r['budget year'])
        need(f"{r['budget year']} {c[0]/1e8:.0f} and "+('0.04 ($43,750)' if r['budget year'] == '2010' else f'{c[1]/1e8:.1f}') in alt, 'a budget year in words: '+r['budget year'])
    first = sorted((x['day'], x['award'], cents(x['dollars'])) for x in T if x['budget year'] == '2010' and x['address of the recipient'] == 'Haiti')
    need(first == sorted((r['day'], r['award'], cents(r['dollars'])) for r in E) and sum(x[2] for x in first) == 4375000, 'the entries of 2010')
    need(all(f"| {r['day']} | {r['recipient']} | {money(cents(r['dollars']))} |" in page for r in E), 'an entry of 2010 on the page')
    G, D = draw_card.table('loan_guarantees'), draw_card.table('named_in_description')
    cost = {n: sum(cents(r['estimated cost to the government, dollars']) for r in G if r['budget year'] in n) for n in (('2010',), tuple(str(n) for n in range(2010, 2020)))}
    one, all_ten = cost.values()
    need(len(G) == 6 and all(known_zero(T, r) for r in G) and sum(r['budget year'] == '2010' for r in G) == 2, 'the loan guarantees')
    need(all(money(c) in w for c in (one, all_ten) for w in (page, limits)), 'the cost of the loan guarantees')
    everything = sum(cents(x['dollars']) for x in T)
    need(all(f'{100*(haiti+all_ten)/(everything+all_ten):.2f} cents of each dollar' in w for w in (page, limits)), 'the share with the loan guarantees')
    need(sum(c > haiti+all_ten for k, c in sums.items() if k not in ('No name given', 'Everybody with an address in Haiti')) == 6 and 'six named recipients would stand above them' in page, 'six above Haiti with the loan guarantees')
    need(len(D) == 5 and all((known[r['transaction']]['address of the recipient'], known[r['transaction']]['budget year'], known[r['transaction']]['day'], cents(known[r['transaction']]['dollars'])) == ('no name given', '2010', r['day'], cents(r['dollars'])) and r['company in the description'].upper() in r['first sentence of the description'] for r in D), 'a name in a description')
    need(all(money(sum(cents(r['dollars']) for r in D)) in w for w in (page, limits)), 'the names in the descriptions')
    before = [x for x in T if x['day'] < '2010-01-12']
    need(money(sum(cents(x['dollars']) for x in before)) in page and not any(x['address of the recipient'] == 'Haiti' for x in before), 'before the earthquake')
    part = {(r['budget years'], r['address of the recipient']): cents(r['dollars']) for r in A}
    ten = '2010 to 2019'
    need(f"{100*(part[ten, 'United States']+part[ten, 'another country'])/part[ten, 'all']:.2f} cents had a name and an address outside Haiti" in page, 'a name and an address outside Haiti')
    need(all(f"{100*(part[h, 'Haiti']+part[h, 'no name given'])/part[h, 'all']:.2f}" in page for h in list(HALVES)[1:]), 'the halves with all that has no name')
    O = draw_card.table('passed_on')
    most = defaultdict(int)
    for r in O:
        k = (r['recipient with an address in Haiti'], r['first award'], r['number of the sub-award'])
        most[k] = max(most[k], cents(r['dollars']))
    sub, whole = sum(cents(r['dollars']) for r in O), part[ten, 'all']
    need(len(O) == 320 and money(sub) in page and money(sub) in limits and money(sum(most.values())) in page, 'the sub-awards')
    need(f"{100*(haiti+sub)/whole:.2f} cents of each dollar" in page and f"{100*(haiti+sub+part[ten, 'no name given'])/whole:.2f} cents with the sub-awards" in page, 'the share with the sub-awards')
    need(all('2011-01-01' <= r['day'] <= '2019-09-30' for r in O), 'a day of a sub-award')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline')
    for x in ("It doesn't show where the money was spent", 'Jake Johnston', 'The share rose', "Committed isn't paid", 'The Haitian government may be missing', '**$43,750** of it', 'almost 15 cents of each dollar', '13.01 to 2.43', '3.25 cents', '$15,144,910.10', '90.68 cents', '1.17 cents', '4.74 cents', '22 of 141', '1,250'):
        need(x in page, 'a limit is missing: '+x)
    for x in ('**Where the money was spent.**', '**Payments.**', '**Ownership.**', '**The Haitian government.**', '$443,279.17', '8.64 cents', '1.17 cents', '$73.1 million'):
        need(x in limits, 'missing in the limits: '+x)
    need(len(re.findall('died from lack of care', page)) == len(re.findall('from lack of', page)) == 2, 'the seedlings in the description of the picture or in the quotation')
    top = page.split('](CARD.png)')[0]
    need(all(x in top for x in ('Chemonics 221', 'no name in the receiver field 217', 'CARE 136', 'DAI 130', 'together 66', '553 million', '43,750 dollars')), 'the description of the picture')
    said = plain(' '.join(r['words'] for r in S))
    for x in re.findall(r'"([^"]+)"', page+' '+alt):
        need(plain(x) in said, 'a quotation that is in no table: '+x)
    for w in (page, alt, limits):
        need(not re.search(r'\b(stolen|embezzled|went to Haiti)\b', w), 'says too much')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        src = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    if args.papers:
        P = args.papers
        for r in src:
            need(digest(P/r['file']) == r['sha256'], 'another file: '+r['file'])
        for r in S:
            need(plain(r['words']) in plain((P/r['saved file']).read_text(encoding='utf-8', errors='replace')), 'not in the document: '+r['words'][:60])
        rows = {r['tx']: r for r in csv.DictReader((P/'haiti_rows.csv').open(newline=''))}
        need(rows.keys() == known.keys(), 'other actions')
        saved = list(csv.DictReader((P/'loan_guarantees.csv').open(newline='')))
        need(sorted((r['action_date'], r['assistance_award_unique_key'], cents(r['federal_action_obligation']), cents(r['original_loan_subsidy_cost']), cents(r['face_value_of_loan'])) for r in saved) == sorted((r['day'], r['award'], cents(r['committed, dollars']), cents(r['estimated cost to the government, dollars']), cents(r['value of the loans, dollars'])) for r in G), 'the saved loan guarantees')
        saved = {r['tx']: r for r in csv.DictReader((P/'named_in_description.csv').open(newline=''))}
        need(saved.keys() == {r['transaction'] for r in D} and all(saved[r['transaction']]['transaction_description'].startswith(r['first sentence of the description']) and cents(saved[r['transaction']]['usd']) == cents(r['dollars']) for r in D), 'the saved descriptions')
        saved = json.loads((P/'haiti_passed_on.json').read_text(encoding='utf-8'))
        need(sorted((r['day'], r['first_award'], cents(r['dollars'])) for r in saved) == sorted((r['day'], r['first award'], cents(r['dollars'])) for r in O), 'the saved sub-awards')
        need({r['first_award'] for r in saved} <= {r['award'].split('_')[2] for r in rows.values() if r['cc'] not in ('HTI', 'HAITI')}, 'a sub-award of another award')
        named, local, fhi = defaultdict(int), set(), 0
        for k, r in rows.items():
            n = r['name'].upper()
            g = 'no name given' if n in NAMELESS else {'HTI': 'Haiti', 'HAITI': 'Haiti', 'USA': 'United States'}.get(r['cc'], 'another country')
            need((g, cents(r['usd']), r['day'], r['award']) == (known[k]['address of the recipient'], cents(known[k]['dollars']), known[k]['day'], known[k]['award']), 'an action: '+k)
            named[n] += cents(r['usd'])
            fhi += cents(r['usd'])*(n in ('FAMILY HEALTH INTERNATIONAL', 'FHI DEVELOPMENT 360 LLC'))
            if g == 'Haiti':
                local.add(n)
        need(len(local) == 79, 'the names in Haiti')
        need(f'${fhi/1e8:.1f} million' == '$73.1 million', 'Family Health International')
        need(f"${named['CEMEX HAITI']/1e8:.1f} million" == '$7.0 million', 'CEMEX Haiti')
        foreign = sum(c for n, c in named.items() if n in NAMELESS and 'FOREIGN' in n)
        need(money(foreign) in page and f"{100*(haiti+foreign)/sum(named.values()):.2f} cents" in page, 'the labels that say foreign')
        need(sorted((r['name'].upper(), r['award'], cents(r['usd'])) for r in rows.values() if budget(r['day']) == 2010 and r['cc'] in ('HTI', 'HAITI')) == sorted((r['recipient'], r['award'], cents(r['dollars'])) for r in E), 'the names of 2010')
        listed = {n for r in K for n in r['name in the government file'].split('; ')}
        need(all(sum(named[n] for n in r['name in the government file'].split('; ')) == cents(r['dollars']) for r in K if 'in Haiti' not in r['recipient']), 'a name of the list')
        need(all(c < 5e9 for n, c in named.items() if n not in listed), 'somebody with 50 million dollars is missing')
        got = defaultdict(lambda: [0, 0, 0, 0])
        for r in csv.DictReader((P/'six_rows.csv').open(newline='')):
            w = CODES.get(r['work']) or r['work_name'].title()
            code = next(a for a, b in CODES.items() if b == w)
            t, c = got[w, str(budget(r['day']))], cents(r['usd'])
            t[0] += 1
            t[1] += c
            if r['country'] in (code, w.upper()):
                t[2] += c
            elif r['label'] in NAMELESS or not r['country']:
                t[3] += c
        need(len(got) == len(Y) and all(got[y['country of the work'], y['budget years']] == [int(y['actions'])]+[cents(y[k]) for k in ('dollars', 'recipients with an address in that country, dollars', 'recipients without a name or country, dollars')] for y in Y), 'the six countries, counted again')
        print('Haiti counted from', len(rows), 'rows, six countries from a separate reading; every quotation found.')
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
        sys.exit('count: FAIL: '+str(exc))
