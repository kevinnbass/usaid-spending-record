"""count.py --check [--papers FOLDER] : counts the tables again, holds README.md, LIMITS.md and ALT.txt against them and checks MANIFEST.sha256.
--papers also takes the yearly sums and the price index from the source files and finds every quotation on its sheet. The last line is "count: PASS"."""
import argparse, csv, hashlib, html, re, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise SystemExit('count: FAIL '+what)


def rows(p, sep='\t'):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=sep, quoting=csv.QUOTE_NONE if sep == '\t' else csv.QUOTE_MINIMAL))


def plain(s):
    s = re.sub('[\u2018\u2019]', "'", html.unescape(s)).replace('\u2014', '-')
    return re.sub(r'[\s-]+', '', s).lower()


def price_index(f):
    """budget year -> GDP (chained) price index, the third column of Table 10.1"""
    z = zipfile.ZipFile(f)
    text = [html.unescape(re.sub('<[^>]+>', '', x)) for x in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode(), re.S)] if 'xl/sharedStrings.xml' in z.namelist() else []
    sheet, out = z.read(next(n for n in z.namelist() if n.startswith('xl/worksheets/sheet'))).decode(), {}
    for row in re.findall(r'<row[^>]*>(.*?)</row>', sheet, re.S):
        cells = []
        for a, b in re.findall(r'<c ([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r'<v>(.*?)</v>', b or '')
            if v:
                cells.append(text[int(v[1])] if 't="s"' in a else v[1])
            elif b and '<t' in b:
                cells.append(html.unescape(re.sub('<[^>]+>', '', b)))
        if cells and re.fullmatch(r'20\d\d', cells[0].strip()):
            out[int(cells[0])] = float(cells[2])
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--check', action='store_true')
    a.add_argument('--papers', type=Path)
    papers = a.parse_args().papers
    page, limits, alt = ((ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    Y = {int(r['year']): [float(v) for k, v in r.items() if k != 'year'] for r in rows(ROOT/'tables'/'ethiopia_by_year.tsv')}
    need(sorted(Y) == list(range(2012, 2025)), 'the 13 years')
    G = {int(r['budget_year']): float(r['gdp_chained_price_index_2017_is_1']) for r in rows(ROOT/'tables'/'price_index.tsv')}
    need(sorted(G) == list(range(2008, 2025)), 'the price index')
    for y, (c, p, o, c0, p0, _) in Y.items():
        need(abs(c-c0/1e6*G[2024]/G[y]) < .001 and abs(p-p0/1e6*G[2024]/G[y]) < .001, f'not in 2024 dollars: {y}')
        need(f'| {y} | {c:,.0f} | {p:,.0f} | {o:,.0f} | {c0/1e6:,.0f} |' in page, f'not on the page: {y}')
        need(f'{y}: {c:,.0f}' in alt, f'not in the card in words: {y}')
    need(f'from ${Y[2015][0]:,.0f} million (2015) to ${Y[2022][0]:,.0f} million (2022), in dollars of 2024' in page, 'the first sentence')
    need(f'was {sum(Y[y][0] for y in range(2016, 2023))/7/Y[2015][0]:.1f} times 2015. The year 2015 itself was no low point: ${Y[2015][0]:,.0f} million, and ${sum(Y[y][0] for y in (2012, 2013, 2014))/3:,.0f} million on average' in limits, 'limits, the years around')
    need(f'in 2020 (${Y[2020][2]:,.0f} million) than in 2015 (${Y[2015][2]:,.0f} million)' in limits, 'limits, all agencies')
    times = [Y[2022][i]/Y[2015][i] for i in range(3)]
    after = [sum(Y[y][i] for y in (2016, 2017, 2018))/3/Y[2015][i]-1 for i in range(3)]
    need('| to 2022 | '+' | '.join(f'{t:.1f} times' for t in times)+' |' in page, f'times {times}')
    need('| to the average of 2016 to 2018 | '+' | '.join(f'up {t:.0%}' for t in after)+' |' in page, f'three years after {after}')
    need('was up {:.0f}, {:.0f} and {:.0f} percent'.format(*(100*t for t in after)) in limits, 'limits, three years after')
    need('2022 was {:.1f} times 2015. Paid out by USAID it was {:.1f} times, and paid out by all agencies {:.1f} times'.format(*times) in limits, 'limits, times')
    need(f'it was {times[1]:.1f} times for USAID and {times[2]:.1f} times for all American agencies, against {times[0]:.1f} times in commitments' in page, 'the page, times')
    need([y for y in range(2016, 2025) if Y[y][0] < Y[y-1][0]] == [2018, 2023, 2024], 'years in which it fell')
    C = rows(ROOT/'tables'/'nine_countries.tsv')
    up = flat = down = 0
    for r in C:
        y = int(r['year0'])
        day = [float(r[k]) for k in ('usaid_year0_million_dollars_of_the_day', 'plus1_of_the_day', 'plus2_of_the_day', 'plus3_of_the_day')]
        v = [float(r[k]) for k in ('usaid_year0_million_2024_dollars', 'plus1_2024_dollars', 'plus2_2024_dollars', 'plus3_2024_dollars')]
        need(all(abs(b-a*G[2024]/G[y+i]) < .13 for i, (a, b) in enumerate(zip(day, v))), 'not in 2024 dollars: '+r['country'])
        x = sum(v[1:])/3/v[0]-1
        need(abs(100*x-float(r['change_2024_dollars'].rstrip('%'))) < 1, 'change '+r['country'])
        up, flat, down = up+(x > .1), flat+(-.1 <= x <= .1), down+(x < -.1)
        need(r['mark'] == ('AGAINST' if x < -.1 or r['country'] == 'Yemen' else 'FOR' if x > .1 else 'UNCLEAR'), 'mark '+r['country'])
        need(f"| {r['country']} | {r['year0']} | {r['administration_in_year0']} | {v[0]:,.0f} | {r['change_2024_dollars']} | {r['oecd_change_all_agencies_2024_dollars']} | {r['mark'].lower()} |" in page, 'not on the page: '+r['country'])
    need((len(C), up, flat, down) == (9, 3, 2, 4), f'nine countries: {up} {flat} {down}')
    m = [r['mark'] for r in C]
    need((m.count('FOR'), m.count('UNCLEAR'), m.count('AGAINST')) == (2, 2, 5), 'marks')
    Q, S = rows(ROOT/'tables'/'exact_words.tsv'), {r['id']: r for r in rows(ROOT/'sources.tsv')}
    for q in Q:
        need(q['source'] in S and q['exact_words'] in page, 'not on the page: '+q['exact_words'][:50])
    for link in re.findall(r'\]\((?!https?:)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    listed = set()
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ')
        listed.add(n)
        need(hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == h, 'changed file: '+n)
    need({'README.md', 'LIMITS.md', 'CARD.png', 'tables/ethiopia_by_year.tsv', 'tables/nine_countries.tsv', 'tables/price_index.tsv'} <= listed, 'the manifest')
    if papers:
        T = {}
        for i, r in S.items():
            f = papers/r['file']
            need(hashlib.sha256(f.read_bytes()).hexdigest() == r['sha256'], 'another file: '+r['file'])
            if f.suffix in ('.pdf', '.htm'):
                T[i] = (f.with_suffix('.txt') if f.suffix == '.pdf' else f).read_text(encoding='utf-8', errors='replace').split('\f')
        for q in Q:
            t = T[q['source']]
            t = t[int(q['sheet_of_the_file'])-1] if q['sheet_of_the_file'] else ' '.join(t)
            need(plain(q['exact_words']) in plain(t), 'not on its sheet: '+q['exact_words'][:60])
        A = {(r['country_name'], int(r['fiscal_year'])): r for r in rows(papers/S['S2']['file'])}
        for r in C:
            for i, k in enumerate(('usaid_year0_million_dollars_of_the_day', 'plus1_of_the_day', 'plus2_of_the_day', 'plus3_of_the_day')):
                need(abs(float(A[r['country'], int(r['year0'])+i]['obligations_usd'])/1e6-float(r[k])) < .051, f"USAID file {r['country']} +{i}")
        P = price_index(papers/S['S10']['file'])
        need(all(P[y] == v for y, v in G.items()), 'the price index in Table 10.1')
        U = {y: r for (c, y), r in A.items() if c == 'Ethiopia'}
        for y in Y:
            need([float(U[y]['obligations_usd']), float(U[y]['disbursements_usd'])] == Y[y][3:5], f'USAID file {y}')
        D = {(r['PRICE_BASE'], int(r['TIME_PERIOD'])): r['OBS_VALUE'] for r in rows(papers/S['S8']['file'], ',') if r['RECIPIENT'] == 'ETH'}
        for y in Y:
            need([float(D['Q', y]), float(D['V', y])] == [Y[y][2], Y[y][5]], f'OECD file {y}')
    print('count: PASS'+(', with the papers' if papers else ''))


if __name__ == '__main__':
    main()
