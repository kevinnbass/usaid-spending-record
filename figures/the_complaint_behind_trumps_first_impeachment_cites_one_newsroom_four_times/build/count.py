"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved document and reads every sum out of the returns and spending files again."""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
GOV, REV, CENTS = 'government grants, dollars', 'all revenue, dollars', 'cents of every dollar from governments'
WORDS = 'the whole footnote or the sentence that names the newsroom'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', html.unescape(t).lower())


def check(args):
    Y, G, A, P, F, S, N, R = [draw_card.table(n) for n in ('the_twelve_years', 'the_three_agreements', 'every_signature', 'passed_on', 'the_four_footnotes', 'the_sentences', 'news_outlets_in_the_12_footnotes', 'five_state_department_awards')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    usd = lambda n: f'${int(n):,}'
    need((len(Y), len(G), len(A), len(P), len(F), len(S), len(N), len(R)) == (12, 3, 41, 6, 4, 31, 13, 5), 'a row is missing')
    gov, rev, signed = sum(int(r[GOV]) for r in Y), sum(int(r[REV]) for r in Y), sum(int(r['dollars signed']) for r in G)
    need((gov, rev, signed) == (70688629, 125986880, 31508692) and round(100*gov/rev) == 56, 'the three sums')
    need([r['year'] for r in Y] == [str(n) for n in range(2013, 2025)] and all(round(100*int(r[GOV])/int(r[REV])) == int(r[CENTS]) for r in Y), 'the twelve years')
    for r in G:
        need(sum(int(x['dollars signed']) for x in A if x['agreement'] == r['agreement']) == int(r['dollars signed']), 'the signatures of '+r['agreement'])
    first = sum(int(r['dollars signed']) for r in A if '2017-01-20' <= r['day'] < '2021-01-20')
    passed = sum(int(r['dollars']) for r in P if r['who got it'].startswith('JOURNALISM DEV'))
    need((first, passed) == (6751989, 8754880), 'the first term, or what was passed on')
    spent, onward, five = sum(int(r['all spending, dollars']) for r in Y), sum(int(r['grants passed on to others, dollars']) for r in Y), sum(int(r['dollars signed']) for r in R)
    need((spent, onward, five) == (107129875, 21816366, 8208317), 'the spending, or the State Department')
    outlets = {o: [r['footnote'] for r in N if r['news outlet'] == o] for o in {r['news outlet'] for r in N}}
    need(outlets['OCCRP'] == [r['footnote'] for r in F] and all(len(v) < 4 and len(set(v)) == len(v) for o, v in outlets.items() if o != 'OCCRP') and len(outlets['Fox News']) == 3, 'the news outlets')
    head, body = page.split('](CARD.png)', 1)
    need(page.startswith("# The complaint behind Trump's first impeachment cites one newsroom four times\n") and len(alt) < 2200, 'headline or ALT')
    need(all(f"| {r['year']} | {usd(r[GOV])} | {usd(r[REV])} | {r[CENTS]} |" in body for r in Y), 'a year on the page')
    need(all(f"| {r['first signed']} | {r['what for, in short']} | {usd(r['dollars signed'])} | {r['signed with']} |" in body for r in G), 'an agreement on the page')
    need(all(f"| {r['footnote']} | {r['page of the letter']} | {r[WORDS]} |" in body and 'OCCRP' in r[WORDS] for r in F) and [r['footnote'] for r in F] == ['4', '9', '10', '11'], 'a footnote on the page')
    need(all(r['its words'] in body for r in S if r['key'] not in ('share', 'mediapart', 'judge', 'four', 'stay')), 'a passage is wrong below the picture')
    need(f'**{usd(gov)} of government grants in {usd(rev)} of revenue, 56 cents of every dollar**' in body and f'These three come to {usd(signed)},' in body and f'together **{usd(five)}**' in body and f'show {usd(onward)} of grants' in body and f'spending of {usd(spent)}, the government grants are {round(100*gov/spent)} percent' in body and 'stands at $119,602' in body and 'stands at $119,602' in limits and f'{usd(first)}, net, was signed' in body and f'{usd(passed)} is reported' in body and f'more than half in {sum(2*int(r[GOV]) > int(r[REV]) for r in Y)} of the twelve' in body, 'a sum below the picture')
    need(all(f'| {o} | {len(v)} | {", ".join(v)} |' in body for o, v in outlets.items()) and all(f"| {r['starts']} |" in body and f"| {usd(r['dollars signed'])} | [record]({r['address']}) |" in body for r in R), 'a row on the page')
    need(usd(gov) in limits and usd(signed) in limits, 'a sum in the limits')
    need(all(f"{r['year']} {r[CENTS]} of ${int(r[REV])/1e6:.1f}" in alt for r in Y) and all(f"{r['first signed'][:4]} ${int(r['dollars signed'])/1e6:.2f} million" in alt for r in G) and 'twelve years 56 cents of $126 million' in alt and 'agreements for the newsroom\'s work, $31.5 million' in alt, 'a sum in the description')
    pool = flat(' '.join(r['its words'] for r in S)+' '.join(r[WORDS] for r in F))
    for name, t in (('page', body), ('limits', limits), ('description', alt)):
        for q in re.findall(r'"([^"]*)"', t):
            if len(q) > 11 and q.lower().strip('.') != 'chief of party':
                need(flat(q) in pool, f'the {name} quotes what is in no table: {q[:60]}')
        need(not re.search(r'reveal|USAID paid for the|paid to OCCRP|USAID signed \$31|sided with', t), f'the {name} says a word that it must not')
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
        letter = text('yale_whistleblower.txt')
        for r in F:
            need(flat(r[WORDS]) in flat(letter), 'footnote '+r['footnote'])
        need(letter.count('OCCRP') == 4 and letter.count('Bloomberg') >= 2, 'how often the letter names the newsroom')
        for r in N:
            need(flat(r['the words that name it']) in flat(letter), 'the outlet in footnote '+r['footnote'])
        got = sorted((x['Start Date'], x['Award ID'], round(x['Award Amount'])) for x in json.loads(text(R[0]['saved file']))['answer']['results'] if x['Start Date'] >= '2014')
        need(got == sorted((r['starts'], r['award number'], int(r['dollars signed'])) for r in R), 'the State Department awards')
        report = text('house_report_116-335.txt')
        need(not re.search(r'occrp|crime and corruption reporting', report, re.I) and report.lower().count('whistleblower complaint') > 20, 'the House report')
        one = lambda t, tag: int(re.search(rf'<{tag}>(\d+)</{tag}>', t)[1])
        for r in Y:
            t = text(r['saved file'])
            need((one(t, 'GovernmentGrantsAmt'), one(t, 'CYTotalRevenueAmt')) == (int(r[GOV]), int(r[REV])) and '<EIN>260898750</EIN>' in t and f"<TaxPeriodEndDt>{r['year']}-12-31<" in t, 'the return for '+r['year'])
            need((one(t, 'CYTotalExpensesAmt'), one(t, 'CYGrantsAndSimilarPaidAmt')) == (int(r['all spending, dollars']), int(r['grants passed on to others, dollars'])), 'the spending of '+r['year'])
        for r in G:
            d = json.loads(text(r['saved file']))
            need(round(d['total_obligation']) == int(r['dollars signed']) and d['description'] == r['its words in the government’s file'], 'the award of '+r['first signed'])
        need(round(d['total_account_outlay']) == 13915209, 'what was paid out')
        for n in {r['saved file'] for r in A}:
            got = sorted((x['action_date'], round(x['federal_action_obligation'])) for x in json.loads(text(n))['results'])
            need(got == sorted((r['day'], int(r['dollars signed'])) for r in A if r['saved file'] == n), 'the signatures in '+n)
        need(sorted((x['recipient_name'], round(x['amount'])) for x in json.loads(text(P[0]['saved file']))['results']) == sorted((r['who got it'], int(r['dollars'])) for r in P), 'what was passed on')
        print(len(S)+len(F), 'quotations found in their documents, every sum read again.')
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
