"""Check the tables, the page, the card and all pixels. --papers FOLDER counts every share again from the saved files."""
import argparse
import csv
import hashlib
import re
import sys
import zipfile
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
TITLE = "A family of four's share of 25 years of USAID was $6,024."
KEYS = {'USAID': 'all', 'overhead': 'overhead', 'water and sanitation': 'water', 'basic education': 'schools', 'Ukraine': 'ukraine', 'Africa': 'africa', 'USAID, paid out': 'paid', 'USAID in 2025 dollars': 'inflation-adjusted'}


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sheet(p):
    """the years above the row of the United States and that row, read out of the workbook's own XML, without a workbook library"""
    z = zipfile.ZipFile(p)
    s = [re.sub('<[^>]+>', '', x) for x in re.findall(r'(?s)<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode())]
    rows = []
    for r in re.findall(r'(?s)<row.*?</row>', re.sub(r'<c [^>]*/>', '', z.read('xl/worksheets/sheet1.xml').decode())):
        cells = re.findall(r'(?s)<c r="([A-Z]+)\d+"([^>]*)>(?:(?!</c>).)*?<v>(.*?)</v>', r)
        rows.append({a: (s[int(v)] if 't="s"' in c else v) for a, c, v in cells})
    i = next(i for i, r in enumerate(rows) if r.get('A') == 'United States')
    return {int(float(v)): int(float(rows[i][a])) for r in rows[:i] for a, v in r.items() if a in rows[i] and a != 'A' and re.fullmatch(r'20\d\d(\.0)?', v)}


def check(args):
    Y, S, N, B = [draw_card.table(n) for n in ('by_year', 'sums', 'people', 'labels')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    people = {r['year']: int(r['people on July 1']) for r in N}
    need([r['budget year'] for r in Y] == [str(y) for y in range(2001, 2026)] == list(people), 'a year is missing')
    for r in Y:
        for k in KEYS.values():
            need(abs(int(r[k+', dollars'])*4/people[r['budget year']]-float(r[k+', family of four'])) < .0051, 'a share: '+k+' '+r['budget year'])
        need(f"| {r['budget year']} | {people[r['budget year']]:,} | ${int(r['all, dollars']):,} | ${float(r['all, family of four']):.2f} | ${float(r['overhead, family of four']):.2f} | ${float(r['inflation-adjusted, family of four']):.2f} |" in page, 'a year on the page')
        need(f"{r['budget year']} {float(r['all, family of four']):.0f}" in alt, 'a year in the description')
    need(len(S) == 10, 'a sum is missing')
    for r in S:
        k, when = re.fullmatch(r'(.*?),? (?:in )?(2001 to 2025|\d{4})', r['what']).groups()
        rows = [y for y in Y if when == '2001 to 2025' or y['budget year'] == when]
        money = sum(int(y[KEYS[k]+', dollars']) for y in rows)
        share = sum(int(y[KEYS[k]+', dollars'])*4/people[y['budget year']] for y in rows)
        need(int(r['dollars']) == money and abs(share-float(r['family of four'])) < .0051, 'a sum: '+r['what'])
        need(abs(share/237.10-float(r['weeks of groceries at 237.10 dollars'])) < .0051, 'the weeks: '+r['what'])
        need(abs(money*4/people['2025']-float(r['family of four if all is divided by the people of 2025'])) < .0051, 'the other way: '+r['what'])
        need(f"| ${money:,} | ${share:,.2f} |" in page, 'a sum on the page: '+r['what'])
    need(len(B) == 40 and [int(r['rank']) for r in B] == list(range(1, 41)) and [float(r['family of four']) for r in B] == sorted((float(r['family of four']) for r in B), reverse=True), 'the order of the labels')
    need(sum(int(r['dollars']) for r in B) in range(int(S[0]['dollars'])-50, int(S[0]['dollars'])+50), 'the labels do not add up to all of USAID')
    named = {r['label in the government file']: r for r in B}
    for k, n in (('overhead, 2001 to 2025', 'Direct Administrative Costs'), ('water and sanitation, 2001 to 2025', 'Water Supply and Sanitation'), ('basic education, 2001 to 2025', 'Basic Education')):
        a = next(r for r in S if r['what'] == k)
        need(a['family of four'] == named[n]['family of four'] and a['dollars'] == named[n]['dollars'], 'a label: '+n)
    need([r['label in the government file'] for r in B[:3]] == ['Protection, Assistance and Solutions', 'HIV/AIDS', 'Direct Administrative Costs'], 'the three largest labels')
    need(all(f"${float(r['family of four']):,.0f}" in x for r in B[:3] for x in (page, alt)), 'the three largest labels on page and in the description')
    need(abs(int(Y[-1]['inflation-adjusted, dollars'])-int(Y[-1]['all, dollars'])) < 2, 'constant dollars are not those of 2025')
    top = float(S[0]['family of four'])
    need(f'{top:,.0f}' == '6,024' and round(top/25) == 241, 'the title')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    for x in ('No real family got this bill', '$241 a year', 'Committed is not paid', '$237.10', 'is filed under emergency relief', 'counted as project costs'):
        need(x in page, 'a limit is missing: '+x)
    known = {round(float(v)) for r in S+Y+B for c, v in r.items() if 'family of four' in c} | {241, 237, 578}
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for x in re.findall(r'\$(\d{1,3}(?:,\d{3})?)(?!\d|,\d|\.\d| million| billion)', words):
            need(int(x.replace(',', '')) in known, name+' has a sum that is in no table: $'+x)
        need(not re.search(r'\b(your family paid|stolen|embezzled)\b', words, re.I), name+' says too much')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        P = args.papers
        q = {int(r['YEAR']): int(r['TOT_POP']) for r in csv.DictReader((P/'us-est00int-tot.csv').open()) if r['MONTH'] == '7' and '2000' < r['YEAR'] < '2010'}
        q |= sheet(P/'nst-est2020int-pop.xlsx') | sheet(P/'NST-EST2025-POP.xlsx')
        need({str(y): v for y, v in q.items()} == people, 'the people are not those of the Census files')
        rd = lambda n: list(csv.DictReader((P/n).open(encoding='utf-8', newline=''), delimiter='\t'))
        years = {str(y) for y in range(2001, 2026)}
        total = {(r['fiscal_year'], r['transaction_type']): round(float(r['current_dollars'])) for r in rd('second_count_all_by_year.tsv')}
        need(all(abs(total[r['budget year'], 'Obligations']-int(r['all, dollars'])) < 2 and abs(total[r['budget year'], 'Disbursements']-int(r['paid, dollars'])) < 2 for r in Y), 'the second count of the years')
        const = {r['fiscal_year']: round(float(r['constant_dollars'])) for r in rd('second_count_all_by_year.tsv') if r['transaction_type'] == 'Obligations'}
        need(all(const[r['budget year']] == int(r['inflation-adjusted, dollars']) for r in Y), 'the 2025 dollars')
        need(sum(int(r['inflation-adjusted, dollars']) for r in Y) == next(int(r['of_usd']) for r in rd('usaid_water_summary.tsv') if 'U.S. government sector, committed, constant' in r['what']), 'the 2025 dollars on the page on water')
        water = {r['us_sector_name']: int(r['activity_name_has_a_water_word_usd']) for r in rd('usaid_water_words.tsv')}
        wide = int(named['Water Supply and Sanitation']['dollars'])+sum(v for k, v in water.items() if k != 'Water Supply and Sanitation')
        need(f'${wide/1e9:.2f} billion' == '$9.45 billion' and '$9.45 billion' in limits and f"${water['Protection, Assistance and Solutions']/1e9:.2f} billion" == '$2.10 billion' and '$2.10 billion' in limits, 'all that is named after water')
        oecd = [r for r in rd('usaid_admin_by_year.tsv') if r['label_system'].startswith('international') and r['fiscal_year'] in years]
        other = sum(int(r['administrative_usd'])*4/people[r['fiscal_year']] for r in oecd)
        need(len(oecd) == 25 and f'${other:.0f}' == '$578' and '$578' in limits and f"${sum(int(r['administrative_usd']) for r in oecd)/1e9:.1f} billion" in limits, 'overhead by the other set of labels')
        crs = re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', (P/'crs_R48150.html').read_text(errors='replace')))
        for x in re.findall(r'CRS: "([^"]+)"', page):
            need(x in crs, 'not in the report: '+x)
        need('CRS: "' in page, 'the words of the report')
        name = {'overhead': 'Direct Administrative Costs', 'water': 'Water Supply and Sanitation', 'schools': 'Basic Education'}
        two = {}
        for r in rd('second_count_sectors_by_year.tsv'):
            if r['transaction_type'] == 'Obligations' and r['fiscal_year'] in years:
                a = r['fiscal_year'], r['us_sector_name']
                two[a] = two.get(a, 0)+float(r['current_dollars'])
        need(all(abs(sum(v for (y, x), v in two.items() if x == r['label in the government file'])-int(r['dollars'])) < 1 and abs(sum(v*4/people[y] for (y, x), v in two.items() if x == r['label in the government file'])-float(r['family of four'])) < .0051 for r in B) and len({x for _, x in two}) == 40, 'the labels, counted again')
        need(all(abs(two[r['budget year'], n]-int(r[k+', dollars'])) < 2 for r in Y for k, n in name.items()), 'the second count of the labels')
        food = (P/'CostofFoodNov2026Thrifty.txt').read_text()
        need(re.search(r'and Two Children, 6.8 and 9.11 years\s+\$237\.10\s+\$1,027\.60', food), 'the price')
        print('People, money and price counted again from the saved files; the money by a second set of tables.')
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
