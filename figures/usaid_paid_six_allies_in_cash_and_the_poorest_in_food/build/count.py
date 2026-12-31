"""count.py --check [--papers FOLDER] : counts the tables again and holds README.md, LIMITS.md and ALT.txt against them; checks MANIFEST.sha256.
--papers also finds every quotation in its paper, the vote in the Clerk's file and the six allies in the State Department's rules. The last line is "count: PASS"."""
import argparse, csv, hashlib, html, re
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SIX = ['Jordan', 'Israel', 'Pakistan', 'Egypt', 'Turkey', 'Tunisia']


def need(ok, what):
    if not ok:
        raise SystemExit('count: FAIL '+what)


def rows(p):
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def plain(s):
    s = html.unescape(re.sub(r'<<NOTE:.*?>>|\[\[Page.*?\]\]|<[^>]+>', ' ', s, flags=re.S))
    return re.sub(r'\s+', '', s)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--check', action='store_true')
    a.add_argument('--papers', type=Path)
    papers = a.parse_args().papers
    page, limits, alt = ((ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    tab = lambda n: rows(ROOT/'tables'/n)
    acts, both = tab('budget_support_every_activity.tsv'), tab('cash_and_food_by_country_and_year.tsv')
    need(len(acts) == 155 and 'all 155 activities' in page, '155 activities')
    c = Counter()
    for r in acts:
        c[r['country']] += int(r['paid_usd'])
        need((r['country'] in SIX) == (r['one_of_the_six'] == 'yes'), 'the six: '+r['country'])
    total, six = sum(c.values()), sum(c[k] for k in SIX)
    d = Counter()
    for r in both:
        d[r['country']] += int(r['budget_support_usd'])
    need(all(abs(c[k]-d[k]) < 200 for k in set(c) | set(d)), 'the two tables differ')
    need(len(c) == 21, 'countries with budget support')
    need(f'paid out ${total/1e6:,.0f} million that' in page and f'Six allies got {six/total:.1%}'.replace('%', ' percent') in page, 'the finding')
    for k in SIX+['Liberia', 'Uganda', 'Senegal']:
        need(f'| {k} | {c[k]/1e6:,.0f} | {c[k]/total:.1%} |' in page, 'not on the page: '+k)
    named = sum(int(r['paid_usd']) for r in acts if 'cash transfer' in r['activity'].lower())/total
    need(f'{named:.0%}'.replace('%', ' percent')+' is named "Cash Transfer"' in page and round(100*named) == 86, 'named cash')
    for x, y in ((2001, 2008), (2009, 2016), (2017, 2020), (2021, 2024)):
        p = [r for r in both if x <= int(r['year']) <= y]
        v = sum(int(r['budget_support_usd']) for r in p if r['country'] in SIX)/sum(int(r['budget_support_usd']) for r in p)
        need(f'{v:.1%}'.replace('%', ' percent')+f' in {x} to {y}' in page, f'period {x}')
    land = [r for r in both if r['a_country'] == 'yes']
    poor = [r for r in land if r['among_20_poorest_that_year'] == 'yes']
    food, pfood = sum(int(r['food_title_ii_usd']) for r in land), sum(int(r['food_title_ii_usd']) for r in poor)
    pcash = sum(int(r['budget_support_usd']) for r in poor)
    region = sum(int(r['food_title_ii_usd']) for r in both if r['a_country'] != 'yes')
    need(f'${food/1e6:,.0f} million of it has a country, and the 20 poorest countries got ${pfood/1e6:,.0f} million. Another ${region/1e6:,.0f} million' in page, f'food {food} {pfood} {region}')
    need(f'the 20 poorest got {100*pfood/food:.1f} percent' in page and f'The 20 poorest countries got {100*pcash/total:.1f} percent' in page, 'shares of the 20 poorest')
    need(f'${total/1e9:.1f} billion labeled' in alt and f'${food/1e9:.1f} billion in food aid: the 20 poorest countries {pfood/food:.0%}' in alt, 'the card in words')
    by = Counter(r['year'] for r in tab('the_20_poorest_by_year.tsv'))
    need(len(by) == 24 and set(by.values()) == {20}, 'the lists of 20')
    need(sum(int(r['budget_support_usd']) for r in both if r['country'] == 'Burundi') == 0, 'Burundi')
    for r in tab('wider_and_narrower_counts.tsv'):
        need(f"| {r['what_is_counted']} | {int(r['usd_million']):,} | {r['share_of_the_six']} | {r['share_of_the_20_poorest']} | {r['share_of_the_20_poorest_without_afghanistan']} |" in page, 'wider counts: '+r['what_is_counted'][:40])
    W = {r['code']: r for r in tab('all_150_countries.tsv')}
    need(len(W) == 150 and all(W[k]['aid_per_head_a_year_usd'] in page for k in ('JOR', 'BDI')), '150 countries')
    hiv = sum(float(r['of_it_hiv']) for r in W.values())
    need(f'${hiv/1e3:.1f} billion by country' in page and f'${hiv/1e3:.1f} billion went to countries' in limits, 'HIV money')
    Q, S = tab('exact_words.tsv'), {r['id']: r for r in rows(ROOT/'sources.tsv')}
    for q in Q:
        need(q['source'] in S and q['exact_words'] in page, 'not on the page: '+q['exact_words'][:50])
    for link in re.findall(r'\]\((?!https?:|\.\./)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = line.split('  ')
        need(hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == h, 'changed file: '+n)
    if papers:
        T = {}
        for i, r in S.items():
            if r['file']:
                b = (papers/r['file']).read_bytes()
                need(hashlib.sha256(b).hexdigest() == r['sha256'], 'another file: '+r['file'])
                T[i] = b.decode('utf-8', 'replace')
        for q in Q:
            need(plain(q['exact_words']) in plain(T[q['source']]), 'not in its paper: '+q['exact_words'][:60])
        v = re.search(r'<totals-by-vote>.*?<yea-total>(\d+)</yea-total>\s*<nay-total>(\d+)', T['S8'], re.S).groups()
        need(v == ('6', '421') and '15-Jul-2026' in T['S8'] and f'{v[0]} for, {v[1]} against' in page, 'the vote')
        ally = T['S2'][T['S2'].index('designated as major non-NATO allies'):][:600]
        need(all(k in ally for k in SIX if k != 'Turkey') and 'Turkey' in T['S2'][:T['S2'].index('designated as major non-NATO allies')].replace('Türkiye', 'Turkey'), 'the allies')
        print(f'papers: {len(T)} files, {len(Q)} quotations')
    print(f'{len(acts)} activities, ${total:,}, the six {six/total:.2%}, the 20 poorest {pcash/total:.2%}; food ${food:,}, the 20 poorest {pfood/food:.2%}')
    print('count: PASS')


if __name__ == '__main__':
    main()
