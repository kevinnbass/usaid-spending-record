"""python3 -IB build/count.py --check   adds up every number of this page again from data/. No network, nothing else needed."""
import csv, hashlib, json, re
from datetime import date
from decimal import Decimal as D
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
J = lambda n: json.loads((P / 'data' / n).read_text(encoding='utf-8'), parse_float=D)
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8')
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
M = 'January February March April May June July August September October November December'.split()
day = lambda s: '{} {}, {}'.format(M[int(s[5:7]) - 1], int(s[8:]), s[:4])
sg = lambda v: '-' if v < 0 else ''
usd = lambda v: sg(v) + '${:,.0f}'.format(abs(v)); cent = lambda v: sg(v) + '${:,.2f}'.format(abs(v)); mil = lambda v: sg(v) + '${:,.1f} million'.format(abs(v) / 10 ** 6)
flat = lambda t: ' '.join(t.split())
sums, days = set(), set()
def has(t, *v):
    sums.update(re.findall(r'\$\d[\d,]*(?:\.\d+)?', ' '.join(v))); return all(x in t for x in v)
# the files
S = rd('sources.tsv')
for s in S:
    ok(s['address'].startswith('https://'), 'source ' + s['source_id'])
    if s['file'] != 'not kept here': ok(hashlib.sha256((P / s['file']).read_bytes()).hexdigest() == s['sha256'], 'the hash of ' + s['file'])
ok({s['file'] for s in S if s['file'].startswith('data/')} == {'data/' + p.name for p in (P / 'data').iterdir()}, 'the list of the files')
# every January by day
A, F, W, Y, B = rd('data/january_days.tsv'), rd('data/five_days_actions.tsv'), rd('data/five_days_awards.tsv'), rd('tables/same_five_days.tsv'), rd('tables/january_2025_by_day.tsv')
for a in A: ok(a['weekday'] == date.fromisoformat(a['date']).strftime('%A') and a['date'][5:7] == '01' and D(a['net_dollars']) <= D(a['new_money']), 'the day ' + a['date'])
ok(len({(a['date'], a['kind']) for a in A}) == len(A) and len(Y) == 18 and [y['year'] for y in Y] == [str(n) for n in range(2008, 2026)], 'the years')
def total(y, a, b, k='net_dollars'): return sum((D(x[k]) for x in A if '{}-01-{:02d}'.format(y, a) <= x['date'] <= '{}-01-{:02d}'.format(y, b)), D(0))
five = {}
for y in Y:
    n = y['year']; five[n] = total(n, 15, 19)
    ok('{:.0f} {:.0f} {:.0f} {:.0f}'.format(total(n, 15, 19, 'actions'), five[n], total(n, 17, 17), total(n, 1, 31)) == ' '.join(y[k] for k in ('actions_january_15_to_19', 'january_15_to_19', 'january_17', 'whole_january')), 'the year ' + n)
    f = D(y['in_dollars_of_2025']) / D(y['january_15_to_19']); ok(f == 1 if n == '2025' else 1 < f < D('1.47'), 'the factor of ' + n)
    ok(has(R, '| {} | {} | {} | {} | {} | {} |'.format(n, y['actions_january_15_to_19'], usd(D(y['january_15_to_19'])), usd(D(y['in_dollars_of_2025'])), usd(D(y['january_17'])), usd(D(y['whole_january'])))), 'the row of ' + n)
fs = [D(y['in_dollars_of_2025']) / D(y['january_15_to_19']) for y in Y]; ok(fs == sorted(fs, reverse=True), 'the order of the factors')
before = max(v for k, v in five.items() if k != '2025'); T = five['2025']
pic = R.splitlines()[2]; ok(pic.startswith('![Eighteen bars') and pic.endswith('](CARD.png)') and '$1.5 billion' in pic and '${:.0f} million'.format(before / 10 ** 6) in pic, 'the picture line')
E24 = ' '.join(x['description'] for x in J('renamed_energy_actions.json')); ok(all(w in pic and w in E24 for w in ('SCALING UP RENEWABLE ENERGY II', 'SCALING UP RESILIENT ENERGY II')), 'the two names in the picture line')
ok(before == five['2017'] and has(R.splitlines()[0], mil(before)) and has(R.splitlines()[0], '$1.5 billion') and D('1.45') <= T / 10 ** 9 < D('1.55') and T > 8 * before, 'the first line')
ok(max(D(y['in_dollars_of_2025']) for y in Y[:-1]) * 6 < T and max(D(y['january_17']) for y in Y[:-1]) < 44 * 10 ** 6, 'the years before')
d25 = sorted({a['date'] for a in A if a['date'][:4] == '2025'}); ok(len(d25) == len(B) == 31, 'January 2025')
for b in B:
    x = [a for a in A if a['date'] == b['date']]; days.add(day(b['date']))
    ok(sum(D(a['net_dollars']) for a in x) == D(b['net_dollars']) and sum(int(a['actions']) for a in x) == int(b['actions']) and has(R, '| {} | {} | {} | {} |'.format(day(b['date']), x[0]['weekday'], b['actions'], usd(D(b['net_dollars'])))), 'the day ' + b['date'])
ok(has(R, mil(total('2025', 20, 31)), mil(total('2025', 18, 19))) and '{:.0f} actions, {}'.format(total('2025', 18, 19, 'actions'), mil(total('2025', 18, 19))) in R, 'the days after and the weekend')
# all days outside September
O = rd('data/days_outside_september.tsv'); jan = [o for o in O if o['date'] == '2025-01-17'][0]; n = lambda o, k='net_dollars': D(o[k])
ok(len({o['date'] for o in O}) == len(O) and not any(o['date'][5:7] == '09' for o in O) and '2007-10-01' <= min(o['date'] for o in O) < max(o['date'] for o in O) <= '2025-08-31' and len({o['date'][:7] for o in O}) == 198 and '{:,} days with USAID papers'.format(len(O)) in R, 'the days outside September')
for o in O:
    if o['date'][5:7] == '01': x = [a for a in A if a['date'] == o['date']]; ok(sum(D(a['net_dollars']) for a in x) == n(o) and sum(int(a['actions']) for a in x) == int(o['actions']), 'January and all days: ' + o['date'])
big = sorted((o for o in O if n(o) > n(jan)), key=lambda o: -n(o)); X = rd('tables/larger_days.tsv')
ok([(o['date'], '{:.0f}'.format(n(o)), '{:.0f}'.format(n(o, 'net_dollars_without_them'))) for o in big] == [(x['date'], x['net_dollars'], x['net_dollars_without_actions_over_100_million']) for x in X] and all(int(o['actions_over_100_million']) > 0 for o in big) and jan['actions_over_100_million'] == '0' and 'Every one of the {} has'.format(len(big)) in R and '- {} of them have a larger sum'.format(len(big)) in R, 'the larger days')
z = sorted(O, key=lambda o: -n(o, 'net_dollars_without_them')); e = sorted(O, key=lambda o: -int(o['with_new_money'])); sums.add('$100'); days |= {day(z[1]['date']), day(e[0]['date']), 'November 5, 2010', 'August 16, 2017'}
ok(z[0] is jan and has(R, 'largest of all these days: {}. The next one is {}, with {}.'.format(mil(n(jan, 'net_dollars_without_them')), day(z[1]['date']), mil(n(z[1], 'net_dollars_without_them')))), 'the largest day without the large payments')
ok(e[1] is jan and 'it is second, with {}. {}, has {}.'.format(jan['with_new_money'], day(e[0]['date']), e[0]['with_new_money']) in R, 'the papers with new money')
r17 = J('renamed_2017.json'); ok(len(r17) == 1 and r17[0]['Award ID'] == 'AID294TO1600006' and r17[0]['Action Date'] == '2017-08-16', 'the entry of 2017')
# the 530 actions and 506 awards
aw = {}
for f in F: aw[f['award']] = aw.get(f['award'], D(0)) + D(f['dollars'])
ok(sum(aw.values()) == T and len(F) == total('2025', 15, 19, 'actions') and set(aw) == {w['award'] for w in W} and len(W) == len(aw), 'the awards')
for x in {(f['date'], f['kind']) for f in F}: ok(sum(D(f['dollars']) for f in F if (f['date'], f['kind']) == x) == sum(D(a['net_dollars']) for a in A if (a['date'], a['kind']) == x), 'the actions of ' + ' '.join(x))
V = sorted(aw.values(), reverse=True)
ok(has(R, '{} actions on {} awards, {}'.format(len(F), len(aw), usd(T)), 'The largest award holds {}.'.format(mil(V[0])), 'the largest two the five days are {}'.format(mil(T - sum(V[:2]))), 'the largest ten {}'.format(mil(T - sum(V[:10])))), 'the largest awards')
n = [D(f['dollars']) for f in F if f['entry'] == 'new']; a = [D(f['dollars']) for f in F if f['entry'] == 'addition']
ok(len(n) + len(a) == len(F) and has(R, '{} additions, {}'.format(len(a), mil(sum(a))), 'New awards: {}, {}'.format(len(n), mil(sum(n)))) and D('.87') < sum(a) / T < D('.9'), 'new and running')
# what became of them
C = rd('tables/what_became.tsv'); kind = {f['award']: f['kind'] for f in F}
for c in C:
    I = [w for w in W if (kind[w['award']] == 'contracts') == (c['kind'] == 'contracts')]; s = lambda X: sum((aw[w['award']] for w in X), D(0))
    ok(all(kind[w['award']] == w['kind'] and (not w['first_termination_on_record'] or w['first_termination_on_record'] >= '2025-01-20') for w in I), 'the kinds')
    e = [w for w in I if w['first_termination_on_record']]; m = [w for w in e if w['first_termination_on_record'] < '2025-03-01']
    ok([str(len(I)), '{:.0f}'.format(s(I)), str(len(m)), '{:.0f}'.format(s(m)), str(len(e)), '{:.0f}'.format(s(e)), '{:.0f}'.format(sum(D(w['taken_back_since_january_20']) for w in I))] == list(c.values())[1:], 'what became of the ' + c['kind'])
    ok(has(R, '| {} | {} | {} | {}, with {} | {}, with {} |'.format(c['kind'].capitalize(), len(I), mil(s(I)), len(m), mil(s(m)), len(e), mil(s(e)))), 'the row of the ' + c['kind'])
ok(has(R, 'taken back {} since'.format(mil(-sum(D(w['taken_back_since_january_20']) for w in W)))), 'the money taken back')
# the other agencies
G = rd('tables/other_agencies.tsv')
for g in G: ok('| {} | {} |'.format(g['agency'], ' | '.join('{:,}'.format(int(v)) for k, v in g.items() if k != 'agency')) in R, 'the row of the ' + g['agency'])
for g in G:
    if g['agency'] == 'Agency for International Development': ok(all(round(five[k] / 10 ** 6) == int(v) for k, v in g.items() if k != 'agency'), 'USAID among the agencies')
    big = max(int(v) for k, v in g.items() if k not in ('agency', '2025')) > int(g['2025']); ok(big == (g['agency'] in ('Department of Education', 'Department of Housing and Urban Development', 'Millennium Challenge Corporation')), 'the larger years of the ' + g['agency'])
# the three papers of January 17
for f, num, who, keep in (('renamed_energy', '7200AA20F00013', 'TETRA TECH ES, INC.', ('0', 'P00007', 'P00018', 'P00021', 'P00022', 'P00023')), ('climate_finance', '7200AA22C00044', 'CHEMONICS INTERNATIONAL, INC.', ('P00004', 'P00011', 'P00012', 'P00013')), ('staff_training', '72038625P00005', 'DRAPER UNIVERSITY LLC', ('0', 'P00001', 'P00002'))):
    o, t = J(f + '.json'), J(f + '_actions.json'); ok(o['piid'] == num and num in R and o['recipient']['recipient_name'] == who and sum(D(str(x['federal_action_obligation'] or 0)) for x in t) == D(str(o['total_obligation'])), 'the record ' + num)
    for x in t:
        if x['modification_number'] in keep: days.add(day(x['action_date'])); ok(has(R, '| {} | {} | {} | "{}" | {} |'.format(day(x['action_date']), x['modification_number'], (x['action_type_description'] or 'the award itself').capitalize(), flat(x['description']), cent(D(str(x['federal_action_obligation'] or 0))))), 'the entry {} of {}'.format(x['modification_number'], num))
    ok({x['modification_number'] for x in t if x['action_date'] == '2025-01-17'} == {{'renamed_energy': 'P00022', 'climate_finance': 'P00012', 'staff_training': '0'}[f]}, 'January 17 in ' + num)
t = J('renamed_energy_actions.json'); ok(len(t) == 24 and 'All 24 entries' in R and not any('RESILIENT' in x['description'].upper() for x in t if x['action_date'] < '2025-01-17'), 'the word resilient')
ok(sum(x['modification_number'] in ('P00004', 'P00011') and x['description'].startswith('CLIMATE FINANCE FOR DEVELOPMENT ACCELERATOR') for x in J('climate_finance_actions.json')) == 2, 'the title before')
# the quotations, and every sum and day on the page
Q = rd('tables/quotations.tsv'); known = flat(' '.join(q['words'] for q in Q)).lower(); looked = 0
for q in Q:
    ok(flat(q['words']) in flat(R + L), 'the quotation {} on the page'.format(q['id']))
    if q['file'].startswith('data/'): ok(flat(q['words']).lower() in flat(' '.join(str(v) for x in J(q['file'][5:]) for v in x.values())).lower(), 'the quotation {} in {}'.format(q['id'], q['file'])); looked += 1
    else: ok(q['file'] == 'read at the address' and 'read at the address' in q['what'] or 'printed there' in q['what'], 'the mark of ' + q['id'])
text = R + L
rest = re.sub(r'(?m)^\|.*$|^!\[.*$', '', text)
for q in Q: rest = rest.replace('"' + q['words'] + '"', '').replace(q['words'], '')
for w in re.findall(r'"([^"\n]{3,}?)"', rest): ok(flat(w).lower().rstrip('.') in known or w in ('Transaction History', 'resilient', 'renewable', 'Ended', 'Climate Finance for Development Accelerator', '$18 796 483.78'), 'words in quotation marks that are in no table: ' + w[:60])
sums |= {'$1,879,648,378', '$18', '$6.8', '$164'}
has('', '$1,453.1 million', '$1,915 million', '$1,818 million', '$3.9 million', '$9,170,728', '$338,867', '$1,579,000.00', '$7,667,000.00', '$36,495,949.', '$300,000,', *(mil(five[k]) for k in ('2009', '2017', '2021')))
ok(all(mil(five[k]) in L for k in ('2009', '2017', '2021')) and round((T - 9170728 - 338867) / 10 ** 5) == 14531 and round(total('2025', 1, 31) / 10 ** 6) == 1915, 'the sums of the limits')
clean = lambda x: x.rstrip(',.')
for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', text): ok(clean(x) in {clean(s) for s in sums}, 'a sum that no table has: ' + x)
days |= {day(x) for x in ('2024-11-15', '2025-03-01', '2026-12-22')}
for x in re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', text): ok(x in days, 'a day that no table has: ' + x)
for x in re.findall(r'\]\(((?:pages|data|tables)/[^)]*|LIMITS\.md|sources\.tsv)\)', text): ok((P / x).exists(), 'the link ' + x)
ok({p.name for p in (P / 'pages').iterdir()} == set(re.findall(r'\(pages/([^)]+)\)', R)), 'the pictures')
print('{} days outside September,'.format(len(O)), '{} rows of January days, {} actions, {} awards, {} quotations, {} looked up in data/'.format(len(A), len(F), len(W), len(Q), looked))
print('count: PASS')
