"""Checks the tables, the page, the card and its pixels. --papers FOLDER reads the numbers and every quotation in the saved papers again."""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
QUOTES = str.maketrans({'‘': "'", '’': "'", '“': '"', '”': '"', '\xa0': ' '})


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return ' '.join(t.translate(QUOTES).split())


def num(s):
    return int(re.sub(r'\D', '', s))


def check(args):
    P, Y, A, U, W = [draw_card.table(n) for n in ('the_plan_and_the_counts', 'who_counted_by_year', 'ages_in_2012', 'the_usaid_award', 'words_of_the_papers')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(P), len(Y), len(A), len(U), len(W)) == (5, 11, 7, 4, 25), 'a row is missing or too many')
    goal, c11, c3, prog, target = [int(r['number']) for r in P]
    year = {r['year']: int(r['circumcisions in Swaziland, all ages']) for r in Y}
    age = {r['age']: int(r['circumcisions in Swaziland in 2012']) for r in A}
    need(c11 == year['2011'], 'the count of 2011 in two tables')
    need(c3 == year['2010']+year['2011']+year['2012'], 'the three years added up')
    need(sum(age.values()) == year['2012'], 'the ages of 2012 added up')
    need(age['10-14'] == max(age.values()) and 0.45 < age['10-14']/year['2012'] < 0.5, 'nearly half from 10 to 14')
    need(0.18 < prog/goal < 0.23, 'about one in five')
    total = {float(r['total committed, as the record gives it']) for r in U}
    need(len(total) == 1 and f'${total.pop():,.0f}' in page, 'the sum of the award')
    need(f"${sum(float(r['dollars committed on that day']) for r in U):,.0f}" in page, 'the four lines of the award')
    for v in (goal, c11, c3, prog):
        need(f'{v:,}' in page and f'{v:,}' in alt, f'{v:,} on the page and in ALT.txt')
    for k, v in (('first lines', (goal, c11, c3, prog)), ('the picture in words', (goal, c11, c3))):
        part = page.split('\n## ')[0].split('](CARD.png)')[k == 'first lines']
        need({num(x) for x in re.findall(r'\d{2,3},\d{3}', part)} == set(v), 'the numbers in '+k)
    for r in P:
        need(f"| {int(r['number']):,} | {r['what it covers']} |" in page, 'the row '+r['what'])
    for k, v in year.items():
        need(f'| {k} | {v:,} |' in page, 'the year '+k)
    need(f'{sum(year.values()):,}' in page and f"{sum(v for k, v in year.items() if k > '2012'):,}" in page, 'the sums of the years')
    need(f"{age['10-14']:,} of {year['2012']:,}" in alt and all(f'| {v:,} |' in page for v in age.values()), 'the ages')
    later = f"For 2012 the WHO gives a national target of 80% of males from 10 to 24 by 2014, and 10,000 circumcisions for the year; {year['2012']:,} were counted."
    need(page.count(later) == 2 and later in limits and 'when the national target was ages 10 to 24' in alt, 'the target for 2012')
    need('lowered the minimum age from 15 to 10 in 2012, in response to demand among boys from 10 to 15.' in page, 'the minimum age')
    need(f'{target:,}' in page and f'{target:,}' in limits, 'what the country needed')
    for r in W:
        need('"'+r['words']+'"' in page, 'a quotation on the page: '+r['words'][:60])
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        def paper(n):
            return flat((args.papers/n).read_text(encoding='utf-8', errors='replace'))
        for r in W:
            need(flat(r['words']) in paper(r['saved file']), r['saved file']+': '+r['words'][:60])
        need(num(re.search(r'circumcising approximately ([\d,]+) men', paper('plos_edgil_2011.txt'))[1]) == goal, 'the plan')
        who = paper('who_2013_pages_read.txt')
        need({y: num(n) for y, n in re.findall(r'(20\d\d): ([\d,]+) \|', re.search(r'Table 6\] Swaziland.*?Total', who)[0])} == {k: v for k, v in year.items() if k < '2013'}, 'the years in the WHO report')
        need([num(n) for n in re.findall(r': (\d[\d ,]*)', re.search(r'Table 7\] Swaziland.*?Total', who)[0])] == list(age.values()), 'the ages in the WHO report')
        need(re.search(r'national target is 80% of males (\d+-\d+) years circumcised by 2014. Annual targets are ([\d,]+) MCs in 2012', who).groups() == ('10-24', '10,000'), 'the target for 2012 in the WHO report')
        need(re.search(r'among (\d+)- to (\d+)-year-olds, the Ministry of Health decided to reduce the minimum age for VMMC from (\d+) to (\d+) years in 2012', paper('plosone_age_targeting_2016.txt')).groups() == ('10', '15', '15', '10'), 'the minimum age in PLOS ONE')
        brief = re.search(r'Eswatini .*', (args.papers/'who_2019_brief.txt').read_text(encoding='utf-8', errors='replace'))[0]
        need([num(x) for x in re.split(r'\s{2,}', brief.strip())[1:12]] == list(year.values()), 'the years in the brief of 2019')
        need(num(re.search(r'or (\d+ \d{3}) – of the targeted demographic', paper('mg_irin_2013.txt'))[1]) == prog, 'the press number')
        need(json.loads((args.papers/'usaspending_award_api.json').read_text())['total_obligation'] == float(U[0]['total committed, as the record gives it']), 'the award')
        got = []
        for y in ('2011', '2012'):
            with (args.papers/f'usaspending_lake_{y}.tsv').open(encoding='utf-8', newline='') as f:
                got += [(r['action_date'], r['modification_number'], r['federal_action_obligation']) for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]
        need(sorted(got) == sorted((r['day'], r['modification'], r['dollars committed on that day']) for r in U), 'the lines of the award')
        print(len(W), 'quotations found in their papers, all counts read again.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for n, im in draw_card.pictures():
        with Image.open(ROOT/n) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'image differs: '+n)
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
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit('count: FAIL: '+str(exc))
