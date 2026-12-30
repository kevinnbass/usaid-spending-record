"""Check the tables, the page, the card and all pixels. --papers FOLDER looks up every quotation in its saved paper and reads the test results out of the report again."""
import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path
from PIL import Image, ImageChops

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def flat(t):
    return re.sub(r'[^a-z0-9$]', '', t.lower())


def check(args):
    W, K, S, F = [draw_card.table(n) for n in ('the_water_tests', 'who_runs_it', 'the_sentences', 'the_fact_sheet_online')]
    page, limits, alt = [(ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt')]
    q = {r['key']: r['its words'] for r in S}
    done = [r for r in W if r['conclusion'] != 'N/A']
    coli = sum(r['E. coli'] == 'Unacceptable level' for r in done)
    need((len(W), len(done), coli, len(S), len(F)) == (20, 19, 15, 38, 4), 'a row or a result is wrong')
    need(all((r['conclusion'], r['total coliform'], r['chlorine']) == ('Unsafe for drinking', 'Unacceptable level', 'Unacceptable level') for r in done), 'a result is wrong')
    need(len({(r['place'], r['where']) for r in W}) == 10, 'ten places')
    need([(r['planned'], r['found']) for r in K] == [('4', '1'), ('2', '0'), ('33', '1')], 'who runs it')
    need(page.startswith('# America paid $23 million for clean water. Every sample was unsafe.\n') and len(alt) < 1900, 'headline or ALT')
    body = page.split('](CARD.png)', 1)[1]
    need(all(f"| {r['place']}, {r['where']} | {r['laboratory']} | {r['chlorine']} | {r['total coliform']} | {r['E. coli']} | {r['conclusion']} |" in body for r in W), 'a test on the page')
    need(all(f"| {r['saved by the Internet Archive, UTC']} | [copy]({r['address of the copy']}) |" in body for r in F), 'a copy on the page')
    need('**All 19 results' in body and '19 of 19 results are unsafe' in body and '15 of 19 have too much E. coli' in body and '15 of 19 results did' in limits, 'a count below the picture')
    need('19 results, all UNSAFE; 15 had' in alt and '1 of 4, electricians 0 of 2; 1 percent of the costs covered by water bills, 33 percent planned' in alt and '1 of 4 engineers, 0 of 2 electricians, 1 percent of the costs covered by water bills, 33 percent planned' in page, 'a count in the description')
    known = [flat(r['its words']) for r in S+K]
    known += [flat(x) for x in ('Unsafe for drinking', '2023', 'All 19 results of the two laboratories say')]
    for n, text in (('page', body), ('limits', limits), ('description', alt)):
        for p in text.replace('“', '').replace('”', '').split('\n'):
            for x in re.findall(r'"([^"]+)"', re.sub(r'\]\([^)]*\)', ']', p)):
                need(any(flat(x) in k for k in known), f'the {n} quotes what is in no table: {x[:60]}')
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers:
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        read = lambda n: (args.papers/n).read_text(encoding='utf-8', errors='replace')
        strip = lambda t: flat(re.sub(r'USAID Office of Inspector General\s+\d+\n', '\n', t))
        audit = 'oig_5-391-25-001-P.txt'
        texts = {n: strip(read(n)) for n in {r['saved file'] for r in S}}
        texts[audit] += '|'+strip(read('oig_plain.txt'))
        for r in S:
            need(flat(r['its words']) in texts[r['saved file']], 'not in its paper: '+r['its words'][:60])
        for r in K:
            need(flat(r['its words']) in texts[audit], 'not in its paper: '+r['its words'][:60])
        # a second way of counting: the words of the appendix, without its rows
        t = read(audit)
        i = t.index('Table 3. Lab 1\n')
        t = t[i:t.index('Appendix C. Agency Comments\n', i)]
        need((t.count('Unsafe for drinking'), len(re.findall(r'\bAcceptable level', t)), t.count('Unacceptable level')) == (19, 4, 19*2+15), 'the appendix counted by its words')
        labs = t.split('Table 4. Lab 2')
        for lab, part in zip('12', labs):
            seen = re.findall(r'^ *(House \d|Water Tank)-? +(Unacceptable level|Acceptable level|N/A) +(Unacceptable level|Acceptable level|N/A) +(Unacceptable level|Acceptable level|N/A) +(Unsafe for drinking|N/A)', part, re.M)
            need(seen == [(r['place'], r['chlorine'], r['total coliform'], r['E. coli'], r['conclusion']) for r in W if r['laboratory'] == lab], 'the rows of laboratory '+lab)
        cap = [l.split() for l in read('cdx1.txt').splitlines() if 'infrastructure%20fact%20sheet.pdf' in l.split()[0]]
        need([c[5] for c in cap] == [r['fingerprint of the file at the Archive'] for r in F] and all(c[1] in r['address of the copy'] for c, r in zip(cap, F)) and len({c[5] for c in cap}) == 1, 'the copies of the fact sheet')
        need(len({digest(args.papers/n) for n in ('fs_20240927.pdf', 'fs_20241215.pdf', 'fs_20250115.pdf')}) == 1, 'the three copies are not the same')
        listed = [x.lower() for x in re.findall(r'href="([^"]*/fact-sheet/[^"]*)"', read('pk_fs.html'))]
        need(any('sindh' in x for x in listed) and not any('infrastructure' in x for x in listed), 'the list of fact sheets')
        print(len(S+K), 'quotations found in their papers, all test results read out of the report again.')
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
