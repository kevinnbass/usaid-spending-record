"""count.py --check [--papers FOLDER]: counts the numbers of this page again, holds README.md, LIMITS.md and ALT.txt against the tables, draws the card again and checks MANIFEST.sha256.
--papers also finds every quotation on its sheet of the saved paper (a PDF needs its text beside it, made by pdftotext -layout). The last line is "count: PASS"."""
import argparse, csv, hashlib, html, json, re, sys
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(n):
    with (ROOT/n).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    s = re.sub('[\u2018\u2019]', "'", re.sub('[\u201c\u201d]', '"', s)).replace('\u2014', '-')
    return re.sub(r'[\s-]+', '', s).lower()


def check(papers):
    A = {r['what'].split(',')[0].split(' (')[0]: int(r['number']) for r in rows('tables/the_audit.tsv')}
    need(A['partners asked'] == 144 and A['partners that answered'] == 65, 'asked or answered')
    need(A['partners asked']-A['partners that answered'] == A['partners that did not answer'] == 79, 'did not answer')
    need(A['partners that reported payments']+A['partners that reported none'] == 65, 'reported')
    total = A['taxes']+A['utilities']+A['fees']+A['customs duties']
    need(10_850_000 <= total < 10_950_000, f'the four parts make {total}')
    Q, S = rows('tables/answers_and_warnings.tsv'), {r['id']: r for r in rows('sources.tsv')}
    need(len(Q) == 29 and all(r['source'] in S for r in Q), 'rows of the table')
    page = (ROOT/'README.md').read_text(encoding='utf-8')
    limits, alt = (ROOT/'LIMITS.md').read_text(encoding='utf-8'), (ROOT/'ALT.txt').read_text(encoding='utf-8')
    for r in Q:
        need(r['exact_words'] in page, 'not on the page: '+r['exact_words'][:50])
    for n in ('| 144 |', '| 65 |', '| 79 |', '| 38 |', '$10.9 million', '$346,839', '$176,596', '$9,215'):
        need(n in page, 'the page lacks '+n)
    card = json.loads((ROOT/'card.json').read_text(encoding='utf-8'))
    need([b['value'] for b in card['bars']['rows']] == [65, 79] and 'Answered 65' in alt and "Didn't answer 79" in alt, 'bars')
    if papers:
        for r in S.values():
            need(digest(papers/r['file']) == r['sha256'], 'another file: '+r['file'])
        T = {}
        for i, r in S.items():
            t = (papers/r['file']).with_suffix('.txt' if r['file'].endswith('.pdf') else Path(r['file']).suffix).read_text(encoding='utf-8', errors='replace')
            T[i] = [html.unescape(re.sub('<[^>]+>', ' ', t))] if r['file'].endswith('.html') else t.split('\f')
        for r in Q:
            t = T[r['source']]
            t = t[int(r['sheet_of_the_file'])-1] if r['sheet_of_the_file'] else ' '.join(t)
            need(plain(r['exact_words']) in plain(t), 'not on its sheet: '+r['exact_words'][:60])
        need(plain(card['passage'][0]['says'].replace('==', '')) in plain(T['S1'][7]), 'the passage of the card')
        for n in ('144', '65', '38', '346,839', '176,596', '9,215', '$10.4million'):
            need(n in plain(T['S2'][1]).replace('sixty', '65'), 'not in the audit: '+n)
        print('Every quotation stands on its sheet.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    import bigcard
    im, _ = bigcard.Card(bigcard.curl(card)).draw(ROOT)
    for n, w in (('CARD.png', None), ('preview1000.png', 1000), ('preview390.png', 390)):
        want = im if w is None else im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)
        with Image.open(ROOT/n) as saved:
            need(saved.size == want.size and ImageChops.difference(saved.convert('RGB'), want).getbbox() is None, 'the picture differs: '+n)
    for l in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = l.split('  ', 1)
        need(digest(ROOT/n) == h, 'manifest: '+n)
    print(f'144 asked, 65 answered, 79 did not, 38 paid; the four parts make ${total:,}.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args().papers)
    except (ValueError, KeyError, OSError) as e:
        sys.exit('count: FAIL: '+str(e))
