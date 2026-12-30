"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every passage in the saved evaluation and counts villages, answers and money again."""
import argparse
import csv
import hashlib
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent
PLUS, LOW, HIGH = 'drawn: more likely is plus', 'lower end of the 95% range', 'upper end of the 95% range'
MEAN, SE = 'estimate as printed (minus means more likely)', 'standard error'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%.]', '', t.lower())


def check(args):
    A, G, M, Q = [draw_card.table(n) for n in ('the_five_answers', 'the_draw_by_commune', 'the_money', 'the_passages')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(A), len(G), len(M), len(Q)) == (5, 7, 13, 34), 'a row is missing')
    for r in A:
        b, s = -Decimal(r[MEAN]), Decimal(r[SE])
        need(Decimal(r[PLUS]) == b, 'the sign: '+r['answer'])
        for k, v in ((LOW, b-Decimal('1.96')*s), (HIGH, b+Decimal('1.96')*s)):
            need(abs(Decimal(r[k])-v) < Decimal('.00051'), 'the range: '+r['answer'])
        need((Decimal(r[LOW])*Decimal(r[HIGH]) > 0) == (r['clear difference'] == 'yes'), 'clear or not: '+r['answer'])
        need(f"| {r['answer']} | {Decimal(r[PLUS]):+.3f} | {Decimal(r[LOW]):+.3f} to {Decimal(r[HIGH]):+.3f} | {r['clear difference']} |" in page, 'an answer on the page: '+r['answer'])
        need(r['answer'].lower() in alt.lower(), 'an answer in the description')
    for k in ('listening sessions', 'no sessions', 'of these, swapped by mistake'):
        need(sum(int(r[k]) for r in G[:-1]) == int(G[-1][k]), 'the sum of the communes')
    need((G[-1]['listening sessions'], G[-1]['no sessions'], G[-1]['of these, swapped by mistake']) == ('66', '66', '4'), 'the draw')
    money = sum(int(r['dollars']) for r in M)
    need(all(f'${money:,}' in x for x in (page, limits, alt)), 'the money')
    early = sum(int(r['dollars']) for r in M if r['day'] <= '2018-06-27')
    need(f'${early:,}' in page, 'the money by the end of the trial')
    need('-0.027 with a standard error of 0.049' in page, 'the estimate on danger')
    need(all(r['the words'] in page for r in Q), 'a passage is wrong on the page')
    said = [flat(r['the words']) for r in Q]
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
        for bad in ('63.1', '58.1', 'paid to inform on', 'million for a soap opera', 'never for informing', 'no sign'):
            need(bad not in words, name+' says: '+bad)
    for words in ('No tip was counted', 'names no pay for informing', 'broadcast in 132 villages', 'five countries', 'tested together', 'no village is named'):
        need(words.lower() in limits.lower(), 'missing in the limits: '+words)
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        sources = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    if args.papers:
        for r in sources:
            need(digest(args.papers/r['file']) == r['sha256'], r['file'])
        leaf = (args.papers/'voices.txt').read_text(encoding='utf-8').split('\f')
        for r in Q:
            n = int(r['page'])+5
            need(flat(r['the words']) in flat(leaf[n]), 'page '+r['page']+': '+r['the words'][:60])
        need(flat('people were paid for tips') not in flat(' '.join(leaf)), 'control')
        # the villages, first way: every line of Appendix C
        lines = [x.split() for n in range(57, 62) for x in leaf[n].splitlines() if re.search(r'(Control|Treatment)\*?\s*$', x)]
        need(len(lines) == len({tuple(x[:-1]) for x in lines}) == 132, 'the villages, Appendix C')
        for r in G[:-1]:
            of = [x[-1] for x in lines if x[0].title() == r['commune']]
            need((sum(x.startswith('T') for x in of), sum(x.startswith('C') for x in of), sum('*' in x for x in of)) == (int(r['listening sessions']), int(r['no sessions']), int(r['of these, swapped by mistake'])), r['commune'])
        # second way: people asked at the start, 22 a village, 1,452 a group
        need(re.search(r'Control\s+7\.85%\s+1452', leaf[23]) and re.search(r'Treatment\s+4\.89%\s+1452', leaf[23]) and 1452 % 22 == 0 and 1452//22 == 66, 'the villages, second way')
        # the answers: Table I2 on page 73, and the first of them again in Table 3 on page 32
        for r in A:
            need(re.search(r'\s'+re.escape(r[MEAN])+r'(\*\*\*)?\s+'+re.escape(r['estimate with other facts held equal'])+r'(\*\*\*)?\s', leaf[78]) and '('+r[SE]+')' in leaf[78], 'Table I2: '+r['answer'])
        need(re.search(r'Contact official authorities.*1\.862\s+-0\.166\*\*\*\s+-0\.157\*\*\*', leaf[37]), 'Table 3')
        need(re.search(r'Police collaboration is dangerous scale\s+2\.235\s+-0\.027\s', leaf[38]) and '(0.049)' in leaf[38], 'Table 4, danger')
        need(flat('Wuro Potal was broadcast in 132 villages') in flat((args.papers/'assessment.txt').read_text(encoding='utf-8')), 'the report of 2026')
        # the money: the 13 actions, and the total that the record gives itself
        acts = list(csv.DictReader((args.papers/'award_actions.csv').open(encoding='utf-8')))
        need(sorted(int(Decimal(r['usd'])) for r in acts) == sorted(int(r['dollars']) for r in M), 'the actions')
        need(json.loads((args.papers/'v4p.json').read_text())['total_obligation'] == money, 'the total of the record')
        print(len(Q), 'passages found on their pages; 132 villages, 5 answers and 13 actions counted again.')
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
