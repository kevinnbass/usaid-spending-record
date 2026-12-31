"""count.py --check [--papers FOLDER]: counts the numbers of this page again, holds README.md, LIMITS.md and ALT.txt against the tables, draws the card again and checks MANIFEST.sha256.
--papers also finds every quotation in its saved paper, for the audit and the yearly report on its page (a PDF needs its text beside it, made by pdftotext -layout). The last line is "count: PASS"."""
import argparse, csv, hashlib, html, re, sys
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
FIRST = {'S1': 4, 'S4': 0}                                          # sheet of the PDF = printed page + this


def need(ok, what):
    if not ok:
        raise ValueError(what)


def rows(n):
    with (ROOT/n).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plain(s):
    s = re.sub('[\u2018\u2019]', "'", re.sub('[\u201c\u201d]', '"', s)).replace('\u2014', '-').replace('\u2013', '-')
    return re.sub(r'[\s-]+', '', s).lower()


def check(papers):
    M, P, Q, S = {r['report']: r for r in rows('tables/megawatts.tsv')}, rows('tables/the_22_programs.tsv'), rows('tables/quotations.tsv'), {r['id']: r for r in rows('sources.tsv')}
    page, limits, alt = ((ROOT/n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md', 'ALT.txt'))
    for y, r in M.items():
        need(f"| {int(r['reported']):,} |" in page, 'the page lacks the sum of '+y)
        need(not r['online'] or f"| {int(r['online']):,} |" in page, 'the page lacks what was online in '+y)
    need((M['2018']['reported'], M['2018']['online']) == ('9500', '2393') and (M['2023']['reported'], M['2023']['online']) == ('14300', '7600'), 'the two pairs')
    off = 1-2393/9500
    need(0.74 < off < 0.76 and 'about three of every four' in page, 'three of four')
    need(0.25 < int(M['2014']['reported'])/10000 < 0.30 and 'a little more than a quarter' in page, 'a quarter')
    need(all(n in alt for n in ('9,500', '2,393', '14,300', '7,600', '10,000', 'of which 2,393 megawatts were actually online')), 'ALT.txt')
    c = Counter(r['for_or_against'] for r in P)
    need(len(P) == 22 and c == {'for': 6, 'against': 5, 'unclear': 5, 'not counted': 6}, f'the count of the programs: {dict(c)}')
    need('6 speak for it, 5 against it, 5 are unclear and 6 have no number' in page, 'the count on the page')
    for r in P:
        need((r['for_or_against'] == 'for') == (r['mark'] in ('missed', 'dropped', 'never measured')) and (r['for_or_against'] == 'against') == (r['mark'] == 'met'), 'mark and side: '+r['program'])
        need(r['program'] in page, 'not on the page: '+r['program'])
    need(all(r['source'] in S for r in P+Q+list(M.values())), 'a source without its row')
    if papers:
        T = {}
        for i, r in S.items():
            f = papers/r['file']
            need(digest(f) == r['sha256'], 'another file: '+r['file'])
            t = (f.with_suffix('.txt') if f.suffix == '.pdf' else f).read_text(encoding='utf-8', errors='replace')
            T[i] = [html.unescape(re.sub('<[^>]+>', ' ', t))] if f.suffix == '.html' else t.split('\f')
        for r in Q+[dict(r, printed_page='') for r in P]+[dict(source=r['source'], printed_page=r['page'], exact_words=r['what_the_paper_says']) for y, r in M.items() if y in ('2018', '2018-12-07', '2023')]:
            t = T[r['source']]
            t = t[int(r['printed_page'])+FIRST[r['source']]-1] if r['printed_page'] else ' '.join(t)
            need(plain(r['exact_words']) in plain(t), 'not in its paper: '+r['exact_words'][:60])
        for y, n in (('2014', '2,792'), ('2015', '4,129'), ('2017', '7,200')):
            need(n in T['S1'][int(M[y]['page'])+3], 'not in the audit: '+n)
        print(f'{len(Q)} quotations and the words of the 22 programs stand in their papers.')
    for link in re.findall(r'\]\((?!https?:)([^)#]+)\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    import draw_card
    im = draw_card.draw()
    for n, w in (('CARD.png', None), ('preview1000.png', 1000), ('preview390.png', 390)):
        want = im if w is None else im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)
        with Image.open(ROOT/n) as saved:
            need(saved.size == want.size and ImageChops.difference(saved.convert('RGB'), want).getbbox() is None, 'the picture differs: '+n)
    for l in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        h, n = l.split('  ', 1)
        need(digest(ROOT/n) == h, 'manifest: '+n)
    print(f'2018: 2,393 of 9,500 online, {off:.1%} not. 2023: 7,600 of 14,300. Programs: {dict(c)}')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args().papers)
    except (ValueError, KeyError, OSError, IndexError) as e:
        sys.exit('count: FAIL: '+str(e))
