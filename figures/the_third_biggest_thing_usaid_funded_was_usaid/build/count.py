"""Check the table, the page, the limits and all image pixels."""
import argparse, hashlib, re, sys
from pathlib import Path
from PIL import Image, ImageChops
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_card
ROOT = Path(__file__).resolve().parent.parent


def need(ok, what):
    if not ok:
        raise ValueError(what)


def check():
    K = draw_card.table()
    v = [int(r['dollars']) for r in K]
    need(len(K) == 40 and sum(v) == 483174832399 and v == sorted(v, reverse=True) and [int(r['rank']) for r in K] == list(range(1, 41)), 'the labels')
    need(K[2]['label in the government file'] == draw_card.SELF and v[2] == 51653141883, 'the third')
    need(v[2] > sum(int(r['dollars']) for r in K if r['label in the government file'] in draw_card.THREE), 'the three together')
    page, limits, alt = [(ROOT/k).read_text(encoding='utf-8') for k in ('README.md', 'LIMITS.md', 'ALT.txt')]
    need(page.startswith('# The third-biggest thing USAID funded was USAID\n') and len(alt) < 1000, 'headline or ALT')
    need(all(f"| {r['rank']} | {r['label in the government file']} | ${int(r['dollars'])/1e9:.1f} billion |" in page for r in K[:17]), 'the ranking on the page')
    for link in re.findall(r'\]\((?!https:)([^)#]+)[^)]*\)', page+limits):
        need((ROOT/link).is_file(), 'local link '+link)
    for name, im in draw_card.pictures():
        with Image.open(ROOT/name) as saved:
            need(saved.size == im.size and ImageChops.difference(saved.convert('RGB'), im).getbbox() is None, 'Image differs: '+name)
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        a, k = line.split('  ', 1)
        need(hashlib.sha256((ROOT/k).read_bytes()).hexdigest() == a, k)
    print('40 labels, 483.2 billion dollars. Card, previews and manifest match.')
    print('count: PASS')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    p.parse_args()
    try:
        check()
    except (ValueError, KeyError) as exc:
        sys.exit('count: FAIL: '+str(exc))
