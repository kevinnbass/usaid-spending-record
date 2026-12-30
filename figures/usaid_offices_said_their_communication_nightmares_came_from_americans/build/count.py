"""Check the tables, the page, the card and all pixels. --papers FOLDER finds every quotation on its page of the PDFs and counts the letters again (needs pdftotext)."""
import argparse
import csv
import hashlib
import re
import subprocess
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


def pages(p):
    out = subprocess.run(['pdftotext', '-raw', str(p), '-'], capture_output=True, text=True, check=True).stdout
    return [re.sub(r'\s+', ' ', x) for x in out.split('\f')[:-1]]


def bare(s):
    return re.sub(r'\s', '', s)


def papers(folder, Q, C, files):
    P = {k: pages(folder/files[a]) for k, a in (('report', Q[0]['address']), ('backup version', Q[-1]['address']))}
    need((len(P['report']), len(P['backup version'])) == (21, 19), 'pages')
    for r in Q:
        x = bare(P[r['document']][int(r['page'])-1])
        need(bare(r['exact words']) in x and bare(r['exact words'])+'zz' not in x, 'quotation: '+r['exact words'][:60])
    for r in C:
        c = [x.lower().count(r['letters'].lower()) for x in P['report']]
        on = [str(i+1) for i, n in enumerate(c) if n]
        need(sum(c) == int(r['times']), 'counted again: '+r['letters'])
        need(r['pages'] == ((', '.join(on) if len(on) < 13 else f'{len(on)} of 21 pages') or 'none'), 'pages: '+r['letters'])
    print(len(Q), 'quotations found,', len(C), 'words counted again.')


def check(args):
    Q, C = [draw_card.table(n) for n in ('quotations', 'words_counted')]
    need((len(Q), len(C)) == (15, 15), 'tables')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# USAID offices on their "communication nightmares": they came from Americans\n') and len(alt) < 1000, 'headline or ALT')
    words = [r['exact words'] for r in Q]
    for q in re.findall(r'^> (.+)$', page, re.M)+re.findall(r'^\| [^|]+ \| "(.+)" \| \d+ \|$', page, re.M):
        need(q in words, 'quoted on the page only: '+q[:60])
    need(words[0] in alt, 'the sentence in ALT')
    for r in C:
        need('| '+' | '.join(r.values())+' |' in page, 'count on the page: '+r['letters'])
    files = {}
    with (ROOT/'sources.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            files[r['address']] = r['file']
            if r['address'].startswith('tables/'):
                need(digest(ROOT/r['address']) == r['sha256'], r['file'])
            elif args.papers and r['file'].endswith('.pdf'):
                need(digest(args.papers/r['file']) == r['sha256'], r['file'])
    if args.papers:
        papers(args.papers, Q, C, files)
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(digest(ROOT/k) == a, k)
    print('Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.add_argument('--papers', type=Path)
    try:
        check(p.parse_args())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit('count: FAIL: '+str(exc))
