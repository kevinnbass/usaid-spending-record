"""python3 -IB build/count.py --check   checks every number and quotation of this page against data/. No network, nothing else needed."""
import csv, hashlib, json, re
from decimal import Decimal as D
from pathlib import Path
P = Path(__file__).resolve().parents[1]
rd = lambda n: list(csv.DictReader(open(P / n, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
J = lambda n: json.loads((P / 'data' / n).read_text(encoding='utf-8'), parse_float=D)
R, L = (P / 'README.md').read_text(encoding='utf-8'), (P / 'LIMITS.md').read_text(encoding='utf-8'); text = R + L
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
M = 'January February March April May June July August September October November December'.split()
day = lambda s: '{} {}, {}'.format(M[int(s[5:7]) - 1], int(s[8:]), s[:4]); flat = lambda t: ' '.join(t.split())
cent = lambda v: ('-' if v < 0 else '') + '${:,.2f}'.format(abs(v)); usd = lambda v: '${:,.0f}'.format(v); mil = lambda v: '${:,.0f} million'.format(v)
S = rd('sources.tsv'); known = set()
def has(t, *v): known.update(x.rstrip('.,') for w in v for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', w)); return all(w in t for w in v)
for s in S:
    ok(s['address'].startswith('https://'), 'source ' + s['source_id'])
    if s['file'].startswith('data/'): ok(hashlib.sha256((P / s['file']).read_bytes()).hexdigest() == s['sha256'], 'the hash of ' + s['file'])
ok({s['file'] for s in S if s['file'].startswith('data/')} == {'data/' + p.name for p in (P / 'data').iterdir()}, 'the list of the files')
# the grant and its entries
A, E, T = J('award.json'), J('entries.json'), rd('tables/entries.tsv'); total = D(str(A['total_obligation'])); v = {t['modification_number']: D(str(t['federal_action_obligation'])) for t in E}
ok(len(E) == len(T) == len(v) == 14 and sum(v.values()) == total and sorted((t['action_date'], t['modification_number'], flat(t['description']), '{:.2f}'.format(v[t['modification_number']])) for t in E) == sorted((t['date'], t['entry'], t['words'], t['dollars']) for t in T), 'the entries')
days = set()
for t in T:
    x = cent(D(t['dollars'])); days.add(day(t['date'])); ok(has(R, '| {} | {} | "{}" | {} |'.format(day(t['date']), t['entry'], t['words'], '**' + x + '**' if t['entry'] == '0003' else x)), 'the row of entry ' + t['entry'])
bad = v['0003']; words = [t['description'] for t in E if t['modification_number'] == '0003'][0]; own = D(re.search(r'\$([\d ]+\.\d\d)', words)[1].replace(' ', ''))
ok(bad == own * 100 and str(int(bad)) == re.sub(r'\D', '', str(own)) and '0004' not in v and 'no entry with the number 0004' in R, 'the lost point')
ok(has(R, 'the words of the same entry | | {} |'.format(cent(own))), 'the row of the words')
ok(has(R, 'The difference is ' + cent(bad - own)) and '$1.86 billion' == '${:.2f} billion'.format((bad - own) / 10 ** 9) and has(R.splitlines()[0], '$1.86 billion') and has(R, 'the amount ' + cent(total), 'stands there with ' + cent(bad), '| Together | ' + cent(total)), 'the difference')
ok(E[-1]['action_date'][:4] == '2019' and has(R, 'took back ' + cent(-min(v.values()))), 'the last entry')
# the ledger
G = rd('data/ledger_award.tsv'); led = sum(D(g['committed']) for g in G); nov = [D(g['committed']) for g in G if g['month'] == '2010-11'][0]
ok(has(R, '| {} | {} (November 2010) |'.format(usd(led), usd(nov)), '| {} | {} |'.format(usd(total), usd(bad)), 'on USAspending.gov is {}. The ledger has {} less'.format(usd(total - bad + own), usd(total - bad + own - led))) and has(L, usd(led) + ' committed for this grant and ' + usd(sum(D(g['paid_out']) for g in rd('data/ledger_award_paid.tsv'))) + ' paid out'), 'the three records')
ok(abs((total - bad + own - led) - (own - nov)) < 1 and all(abs(D(g['committed'])) <= 20 * 10 ** 6 for g in G), 'the difference of the ledger')
W = rd('tables/three_records.tsv'); ok([(w['whole_award'], w['the_paper_of_november_5_2010']) for w in W] == [('{:.2f}'.format(total), '{:.2f}'.format(bad)), ('', '{:.2f}'.format(own)), ('{:.2f}'.format(led), '{:.2f}'.format(nov))], 'the table of the three records')
# the site's totals
Z = J('site_totals_in_millions.json'); C, N = dict(Z['countries_2011']), Z['recipients_2011']; H = {r['what']: D(r['committed']) / 10 ** 6 for r in rd('data/ledger_fiscal_2011.tsv')}; k = 'Consortium for Elections and Political Process Strengthening'
order = [c for c, x in Z['countries_2011'] if c != 'UNITED STATES']; ok(order[:2] == ['NIGERIA', 'AFGHANISTAN'] and C['NIGERIA'] == Z['nigeria_usaid']['2011'] and N[0][0].startswith('CONSORTIUM FOR ELECTIONS') and N[0][1] == Z['consortium']['2011'] == max(x for _, x in N), 'the first of the lists')
ok(has(R, '| Nigeria | {} | {} |'.format(mil(C['NIGERIA']), mil(H['Nigeria'])), '| Afghanistan | {} | {} |'.format(mil(C['AFGHANISTAN']), mil(H['Afghanistan'])), '| The consortium | {} | {} |'.format(mil(N[0][1]), mil(H[k]))), 'the totals of 2011')
R2 = {a: b for a, b in N}; ok(has(R, 'World Bank ({})'.format(mil(R2['INTERNATIONAL BANK FOR RECONSTRUCTION AND DEVELOPMENT'])), 'World Food Programme ({})'.format(mil(R2['UNITED NATIONS WORLD FOOD PROGRAMME']))) and 'Afghanistan has {:.1f} times as much'.format(H['Afghanistan'] / H['Nigeria']) in R, 'the others')
ok(has(R, 'the site has {} for fiscal 2011. {:.0f} percent'.format(mil(Z['usaid_all']['2011']), (bad - own) / 10 ** 4 / Z['usaid_all']['2011'])), 'the share of the year')
ok(has(L, '"United States" ({} in fiscal 2011)'.format(mil(C['UNITED STATES'])), 'Nigeria has {} on the site'.format(mil(C['NIGERIA'] - (bad - own) / 10 ** 6))), 'the totals of the limits')
U = {r['what']: (r['site_millions'], r['ledger_millions']) for r in rd('tables/site_totals.tsv')}
ok([D(U[w][0]) for w in U] == [C['NIGERIA'], C['AFGHANISTAN'], N[0][1], Z['usaid_all']['2011']] and [D(U[w][1]) for w in list(U)[:3]] == [round(H[x], 1) for x in ('Nigeria', 'Afghanistan', k)], 'the table of the totals')
# the second award
B = [t for t in J('second_award_entries.json') if t['modification_number'] == '0008'][0]; b = D(str(B['federal_action_obligation'])); days.add(day(B['action_date']))
ok(b == 100 * D(re.search(r'\$(\d+)', B['description'])[1]) and has(R, '{}, two days before the other one: {}'.format(day(B['action_date']), cent(b))), 'the second award')
# quotations, sums, days, links
Q = rd('tables/quotations.tsv')
for q in Q:
    ok('"' + q['words'] + '"' in text, 'the quotation {} on the page'.format(q['id']))
    if q['file'].startswith('data/'): ok(flat(q['words']).lower() in flat(json.dumps(json.loads((P / q['file']).read_text(encoding='utf-8')), ensure_ascii=False)).lower(), 'the quotation {} in {}'.format(q['id'], q['file']))
    else: ok(q['file'] == 'read at the address' and 'read at the address' in q['what'] or (P / q['file']).is_file() and 'read on the picture' in q['what'], 'the mark of ' + q['id'])
rest = text
for q in Q: rest = rest.replace('"' + q['words'] + '"', '')
for w in re.findall(r'"([^"\n]{3,}?)"', rest): ok(w in ('Transaction History', '$0.00'), 'words in quotation marks that are in no table: ' + w)
pic = R.splitlines()[2]
ok(pic.startswith('![') and pic.endswith('](CARD.png)') and all(w in pic for w in ('$1.86 billion', '$1.9 Billion', flat(E[0]['description']), day('2010-11-05'), '$18 796 483.78', usd(bad))) and '{:.1f}'.format(total / 10 ** 9) == '1.9' and '18 796 483.78' == '{:,.2f}'.format(own).replace(',', ' '), 'the picture line')
known |= {'$1.9', '$0.00', '$18', '$123064', '$14', '$1', '$8.5'}
for x in re.findall(r'\$\d[\d,]*(?:\.\d+)?', text): ok(x.rstrip('.,') in known, 'a sum that no record has: ' + x)
days |= {'December 22, 2026'}
for x in re.findall(r'(?:' + '|'.join(M) + r') \d{1,2}, \d{4}', text): ok(x in days, 'a day that no record has: ' + x)
for x in re.findall(r'\]\(((?:pages|data|tables)/[^)]*|LIMITS\.md|sources\.tsv)\)', text): ok((P / x).exists(), 'the link ' + x)
print('{} entries, {} months of the ledger, {} quotations'.format(len(E), len(G), len(Q))); print('count: PASS')
