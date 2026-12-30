"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every passage in its document and adds up every single action again."""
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
TITLE = 'USAID paid for four chicken houses. Mercy Corps forgot the water.'
NET, CO, REST = 'signed, net, dollars', 'of it in cooperative agreements, dollars', 'of it in other forms, dollars'
SIDE = 'before or after the audit'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$%]', '', html.unescape(t).lower())


def bare(n, t):
    return re.sub(r'(?s)<(script|style).*?</\1>|<[^>]+>', ' ', t) if n.endswith('.html') else t


def check(args):
    S, Y, B = [draw_card.table(n) for n in ('the_sentences', 'the_years', 'the_kinds')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need((len(S), len(Y), len(B)) == (48, 20, 12), 'a row is missing')
    kind = {(r[SIDE], r['type code']): int(r[NET]) for r in B}
    for s in ('before', 'after'):
        rows = [r for r in Y if r[SIDE] == s]
        need(sum(int(r[NET]) for r in rows) == kind[s, 'all'], 'the years do not add up, '+s)
        need(sum(int(r[CO]) for r in rows) == kind[s, '05'], 'the agreements do not add up, '+s)
        need(sum(v for (a, c), v in kind.items() if a == s and c != 'all') == kind[s, 'all'], 'the kinds do not add up, '+s)
    need(all(int(r[NET]) == int(r[CO])+int(r[REST]) for r in Y), 'a year does not add up')
    need((kind['after', 'all'], kind['after', '05']) == (1914318664, 1249547144), 'the two sums')
    need(page.startswith('# '+TITLE+'\n') and alt.startswith('Title: '+TITLE), 'headline or ALT')
    top, body = page.split('](CARD.png)', 1)
    for r in Y:
        need(f"| {r['fiscal year']} | {r['from']} to {r['to']} | ${int(r[NET]):,} | ${int(r[CO]):,} |" in body, 'a year on the page')
        need(f"{int(r[NET])/1e6:.0f}" in alt, 'a year in the description')
    for v in (kind['after', 'all'], kind['after', '05'], kind['before', 'all']):
        need(f'${v:,}' in body, 'a sum on the page')
    need(round(kind['after', 'all']/14.25/1e6) == 134 and round(kind['before', 'all']/(4+8/12)/1e6) == 108, 'the sums per year')
    said = [flat(r['its words']) for r in S]
    said += [flat('NEW MERCY CORPS SUDAN CASH CONSORTIUM AWARD'), flat('move funding from USAID to State systems')]  # in the single actions, below
    words = {r['key']: flat(r['its words']) for r in S}
    joined = [words[a]+words[b] for a, b in (('fiasco', 'water'), ('repulsed', 'nothing'), ('since_2007', 'say'))]  # neighbors in the audit
    said += joined
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for quoted in re.findall(r'"([^"]+)"', words):
            need(any(flat(quoted) in w for w in said), name+' quotes what is in no table: '+quoted[:60])
        need(set(re.findall(r'(\d+) years and (\d+) months', words)) == {('4', '8'), ('14', '3')}, name+' has another span of years')
        need(not re.search(r'\b(stolen|stole|embezzl\w+|lied)\b', words, re.I), name+' says too much')
    known = {int(r[c]) for r in Y for c in (NET, CO)} | set(kind.values()) | {2000000, 22975052, 1576419, 100000, 70687321, 34000000, 7824191}
    known |= {int(x.replace(',', '')) for r in S for x in re.findall(r'\$(\d{1,3}(?:,\d{3})*)(?!,?\d|\.\d| million| billion)', r['its words'])}
    for name, words in (('the page', page), ('the limits', limits), ('the description', alt)):
        for x in re.findall(r'\$(\d{1,3}(?:,\d{3})*)(?!,?\d|\.\d| million| billion)', words):
            need(int(x.replace(',', '')) in known, name+' has a sum that is in no table: $'+x)
        need(not re.search(r'(?<!in part )because Mercy Corps forgot', words), name+' drops the words in part')
    need(all(x in body for x in ('in part because', 'Norwegian People', 'signed is not paid', 'saw neither the chicken houses nor the training center', 'all over the world', '14 years and 3 months')), 'a limit is missing')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        text = {n: flat(bare(n, (args.papers/n).read_text(encoding='utf-8-sig', errors='replace'))) for n in {r['saved file'] for r in S}}
        need(all(x in text[S[0]['saved file']] for x in joined), 'neighbors')
        for r in S:
            need(flat(r['its words']) in text[r['saved file']], r['saved file']+': '+r['its words'][:60])
        # the second way: every single action, not the site's own totals
        acts = json.loads((args.papers/'mercy_corps_after_audit_transactions.json').read_text())['transactions']
        acts += json.loads((args.papers/'mercy_corps_after_audit_other_types.json').read_text())['results']
        acts = [a for a in acts if a['Recipient Name'] == 'MERCY CORPS']
        years = {}
        for a in acts:
            y = int(a['Action Date'][:4])+(int(a['Action Date'][5:7]) > 9)
            years[str(y)] = years.get(str(y), 0)+int(a['Transaction Amount'])
        named = {a['Award ID'] for a in acts if 'SUDAN' in json.dumps(a).upper()}-{'AID623A000500323', 'AID650A000900004'}
        sums = {i: sum(a['Transaction Amount'] for a in acts if a['Award ID'] == i) for i in named}
        need((len(named), round(sum(sums.values())), round(max(sums.values()))) == (15, 70687321, 34000000), 'the later awards for Sudan')
        texts = [(a['Award ID'], a['Transaction Description'], round(a['Transaction Amount']), a['Action Date']) for a in acts]
        need(any(i == max(sums, key=sums.get) and s == 'NEW MERCY CORPS SUDAN CASH CONSORTIUM AWARD' for i, s, v, d in texts), 'the largest award for Sudan')
        need(any('MOVE FUNDING FROM USAID TO STATE SYSTEMS' in s and (v, d) == (-7824191, '2026-08-13') for i, s, v, d in texts), 'the last action')
        need(max(d for i, s, v, d in texts) == '2026-08-13', 'the last day')
        need(years == {r['fiscal year']: int(r[NET]) for r in Y if r[SIDE] == 'after'}, 'the single actions give other years')
        print(len(S), 'passages found in their documents;', len(acts), f'single actions add up to ${sum(years.values()):,}.')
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
