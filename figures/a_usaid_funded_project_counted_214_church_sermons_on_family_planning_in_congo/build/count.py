"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation on its page and counts again from the saved reports."""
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
TITLE = 'A USAID-funded project counted 214 church sermons on family planning in Congo'
ON, OFF = 'with the full program', 'without the full program'
PCT = ', percent as printed'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(s):
    return re.sub(r'\s+', ' ', s)


def check(args):
    A, C, M, Q, G = [draw_card.table(n) for n in ('what_people_had_heard_and_seen', 'the_sermons_counted', 'modern_birth_control', 'the_sentences', 'the_agreement_with_georgetown')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE+'.'), 'headline or ALT')
    need(len(A) == 13 and [sum(r['kind'].startswith(k) for r in A) for k in ('sermon', 'activity', 'health')] == [5, 4, 4], 'a question is missing')
    for r in A:
        for w, n in ((ON, 407), (OFF, 384)):
            need(abs(100*int(r[f'{w}, people of {n}'])/n-float(r[w+PCT])) < .25, 'a share does not fit its count: '+r['in plain words'])
        need(f"| {r['kind']} | {r['in plain words']} | {r[ON+', people of 407']} ({r[ON+PCT]}%) | {r[OFF+', people of 384']} ({r[OFF+PCT]}%) |" in page, 'an answer on the page: '+r['in plain words'])
        need(r['kind'].startswith('health') or f"{r['in plain words']}: {r[ON+PCT]}% with, {r[OFF+PCT]}% without" in alt, 'an answer in the description: '+r['in plain words'])
    gap = {k: [float(r[ON+PCT])-float(r[OFF+PCT]) for r in A if r['kind'].startswith(k)] for k in ('sermon', 'activity')}
    need(max(gap['sermon']) < 3.35 and min(gap['activity']) > 6.95 and max(gap['activity']) < 11.45, 'the distances named on the page')
    need('differ by 3.3 points or less' in page and 'differ by 7 to 11 points' in page, 'the distances on the page')
    need({f"{float(A[0][w+PCT]):.0f}" for w in (ON, OFF)} == {'65'} and 'In the churches with the full program 266 of 407 had (65.4%). In nine churches without it 248 of 384 had (64.6%).' in page, 'the main result')
    need(C[0]['sermons'] == '214' and [r['sermons'] for r in C[3:]] == ['385', '384', '384'] and all(round(21400/int(r['sermons'])) == 56 for r in C[3:]), 'the sermons')
    need(f"214 of the counted sermons, {C[0]['percent as printed']}%, were on family planning, {C[1]['percent as printed']}% on equality and relationships, {C[2]['percent as printed']}% against violence" in alt, 'the sermons in the description')
    need(all(x in alt for x in ('Heard a sermon in the last 3 months: ', 'Seen or joined in the last 2 years: ', 'both groups may have heard the message', 'framing and reach to ensure their alignment with intended messaging')), 'the description')
    for r, s in zip(C, ('Family planning | 214', 'Gender roles and healthy relationships | not printed', 'Violence between partners | not printed')):
        need(f"| {s} | {r['percent as printed']}% |" in page, 'the sermons on the page')
    for r in M:
        for w, o in ((ON, 'with, of'), (OFF, 'without, of')):
            need(abs(100*int(r[w+', people'])/int(r[o])-float(r[w+PCT])) < .06, 'birth control')
        need(f"| {r['survey']} | {r[ON+', people']} of {r['with, of']} ({r[ON+PCT]}%) | {r[OFF+', people']} of {r['without, of']} ({r[OFF+PCT]}%) |" in page, 'birth control on the page')
    need(f"{float(M[1][ON+PCT]):.0f}% against {float(M[1][OFF+PCT]):.0f}%" in alt, 'birth control in the description')
    need(len(G) == 23 and sum(int(r['dollars committed']) for r in G) == 23901146 and '$23,901,146' in page and [G[0]['day'][:4], G[-1]['day'][:4]] == ['2015', '2021'], 'the agreement')
    for r in Q:
        if r['key'] not in ('question', 'unexpected', 'stipend'):
            need('"'+r['the words']+'"' in page, 'a quotation on the page: '+r['key'])
    for x in ('no quota for sermons and no pay per sermon', "Equal shares don't show that the sermons failed", 'in several countries', 'no church, and many people had changed churches', 'Tracking the content was a recommendation', 'The aim on birth control was voluntary use', '## Check it', '[What this page does not show](LIMITS.md)'):
        need(x in page, 'a limit is missing: '+x)
    for x in ('The reports name neither', 'about $610,000', '385 in one place and 384 in two others', '637 sermons', 'nine of the 24', 'eight comparison and nine experimental congregations', 'No report here says that it was done', '791 people', '0.82'):
        need(x in limits, 'a limit is missing: '+x)
    need(407+384 == 791, 'the people asked')
    need(page.count('sermon numbers appeared to be low') == 2, 'the words on low numbers, in the picture\'s description and in the quotation')
    for name, now in draw_card.pictures():
        with Image.open(ROOT/name) as was:
            need(was.size == now.size and ImageChops.difference(was.convert('RGB'), now).getbbox() is None, 'pixels: '+name)
    listed = dict(reversed(x.split('  ', 1)) for x in (ROOT/'MANIFEST.sha256').read_text().splitlines())
    there = {str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file() and p.name != 'MANIFEST.sha256' and '__pycache__' not in str(p)}
    need(set(listed) == there and all(digest(ROOT/k) == v for k, v in listed.items()), 'the manifest')
    need(all(x in there for x in re.findall(r'\]\((?!http)([^)#]+)\)', page) if x), 'a link of the page leads nowhere')
    if args.papers:
        papers(Path(args.papers), A, C, M, Q, G)
    print('13 answers, 214 sermons, 23 changes of the agreement, all pixels' + (', every quotation in its report' if args.papers else ''))


def papers(P, A, C, M, Q, G):
    with (ROOT/'sources.tsv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            need(digest(P/r['file']) == r['sha256'], 'another file: '+r['file'])
    end, quant, scale, follow = [(P/n).read_text(encoding='utf-8').split('\f') for n in ('end.txt', 'quant.txt', 'scale.txt', 'follow.txt')]
    books = {'End of Project': (end, -1), 'Endline Quantit': (quant, 1), 'Learnings from ': (scale, -1), 'Post Endline Qu': (follow, 1)}
    # two passages stand beside another column, so the text of the page mixes the lines: there every line is looked up by itself
    lines = {'track': ('However, monitoring is needed to track the content,', 'framing and reach to ensure their alignment with intended', 'messaging.'),
             'monthly': ('Monthly reporting on project indicators and narrative report on project activities, challenges, and', 'adjustments submitted by the MFF ECC M&E Officer on the first week of the following month to', 'Tearfund.')}
    for r in Q:
        pages, off = books[r['report'][:15].strip() if r['report'].startswith('End of') else r['report'][:15]]
        text, parts = flat(pages[int(r['printed page'])+off]), lines.get(r['key'], (r['the words'],))
        need(' '.join(parts) == r['the words'] and all(flat(x) in text for x in parts), 'not in the report: '+r['key'])
    need(flat(quant[13]).count('eight comparison and nine experimental congregations') == 2 and 'eight congregations in experimental groups, and nine in control groups' in flat(quant[5]), 'the slip on page 12')
    need('using the original 9 control sites and an additional 15 congregations' in flat(end[56]) and '637 sermons' in flat(scale[5]) and '24 new' in flat(scale[5]), 'the expansion')
    # the second way: the numbers of page 42 in their order on the page, not by the words of the question
    lines = [x for x in quant[43].splitlines() if re.search(r'\d+ \(\d', x) and re.match(r'(In previous| How God| That men| Encouraging| Regarding)', x)]
    seen = {tuple(re.findall(r'(\d+) \((\d+\.\d)%\)', x)) for x in lines}
    mine = {((r[OFF+', people of 384'], r[OFF+PCT]), (r[ON+', people of 407'], r[ON+PCT])) for r in A}
    need(len(lines) == 13 and seen == mine, 'Table 26')
    need(re.search(r'Endline,\s+Endline,', quant[43]) and re.search(r'Comparison\s+Intervention', quant[43]) and re.search(r'Total \(n\)\s+384\s+407', quant[43]), 'the columns of Table 26')
    need('Out of a total of 385, 214 of these sermons (55%) were on FP and 37% were on gender roles and healthy relationships. The remaining 8% directly addressed IPV' in flat(end[27]), 'the sermons in the report')
    need([r['percent as printed'] for r in C[:3]] == ['55', '37', '8'] and '384 supportive sermons' in flat(end[6]) and '384 supportive sermons' in flat(end[23]), 'the sums in the report')
    line = next(x for x in quant[23].splitlines() if x.startswith('Currently use any MC'))
    need(re.findall(r'(\d+) \(([\d.]+)%\)', line) == [(r[w+', people'], r[w+PCT]) for r in M for w in (OFF, ON)], 'Table 5')
    need(all(not re.search(r'(?i)\bquotas?\b|per sermon|pay(?:ment)?s? for (?:each|every) sermon', x) for x in map(flat, end+quant+scale+follow)), 'a quota or pay per sermon in a report')
    award = json.loads((P/'passages.json').read_text())
    need(award['total_obligation'] == sum(int(r['dollars committed']) for r in G) and award['recipient']['recipient_name'] == 'GEORGETOWN UNIVERSITY' and award['date_signed'] == G[0]['day'], 'the agreement in the federal record')


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check', action='store_true')
    a.add_argument('--papers')
    try:
        check(a.parse_args())
    except Exception as e:
        print('count: FAIL,', e)
        sys.exit(1)
    print('count: PASS')
