#!/usr/bin/env python3
"""reproduce.py: rebuild record/ and elements.tsv from source S1 and compare them byte for byte with this folder's.

Usage: python3 -I -B build/reproduce.py --csv <us_foreign_aid_complete.csv> --out <new empty folder>
       python3 -I -B build/reproduce.py --draw --out <folder>       (draw from this folder's record/ and compare)
       python3 -I -B build/reproduce.py --rebuilt <folder> --out <folder>   (compare record/ with an earlier rebuild)
Steps: (1) the CSV's sha256 must be the one sources.tsv gives for S1; (2) build/pass.py reads it into <out>/pass/;
(3) build/compute.py writes <out>/record/; (4) each file of record/ must equal this folder's byte for byte.
--draw: build/build.py draws from record/ into <out>/draw/; elements.tsv must equal this folder's byte for byte and
each figure must equal this folder's bytes or differ in no pixel (fonts: Inter; matplotlib as in requirements.txt).
Last line: REPRODUCE: PASS or REPRODUCE: FAIL with what differed. Exit 0 only on PASS. Removes nothing.
"""
import argparse
import csv
import filecmp
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv')
    ap.add_argument('--out', required=True)
    ap.add_argument('--draw', action='store_true')
    ap.add_argument('--rebuilt', help='compare record/ with <rebuilt>/record only (no pass), for a control')
    a = ap.parse_args()
    bad = []
    os.makedirs(a.out, exist_ok=True)
    if a.rebuilt:
        names = sorted(os.listdir(ROOT + '/record'))
        bad = ['record/' + n for n in names if not filecmp.cmp(ROOT + '/record/' + n, a.rebuilt + '/record/' + n,
                                                               shallow=False)]
        print('record/: %d files compared byte for byte, %d differ' % (len(names), len(bad)))
    elif not a.draw:
        want = {r['source_id']: r for r in csv.DictReader(open(ROOT + '/sources.tsv', newline=''), delimiter='\t',
                                                          quoting=csv.QUOTE_NONE)}['S1']['sha256']
        h = hashlib.sha256()
        with open(a.csv, 'rb') as f:
            for b in iter(lambda: f.read(1 << 22), b''):
                h.update(b)
        if h.hexdigest() != want:
            print('REPRODUCE: FAIL (the CSV is not S1: sha256 %s)' % h.hexdigest())
            sys.exit(1)
        print('S1 sha256 equal to sources.tsv')
        os.makedirs(a.out + '/pass', exist_ok=True)
        subprocess.run([PY, '-I', '-B', ROOT + '/build/pass.py', a.csv, a.out + '/pass'], check=True)
        subprocess.run([PY, '-I', '-B', ROOT + '/build/compute.py', a.out + '/pass', a.out], check=True)
        names = sorted(os.listdir(ROOT + '/record'))
        for n in names:
            if not filecmp.cmp(ROOT + '/record/' + n, a.out + '/record/' + n, shallow=False):
                bad.append('record/' + n)
        extra = sorted(set(os.listdir(a.out + '/record')) - set(names))
        bad += ['record/%s (not in this folder)' % n for n in extra]
        print('record/: %d files compared byte for byte, %d differ' % (len(names), len(bad)))
    else:
        env = dict(os.environ, MPLCONFIGDIR=a.out + '/mpl')
        subprocess.run([PY, '-I', '-B', ROOT + '/build/build.py', ROOT + '/record', a.out + '/draw'], check=True, env=env)
        if not filecmp.cmp(ROOT + '/elements.tsv', a.out + '/draw/elements.tsv', shallow=False):
            bad.append('elements.tsv')
        from PIL import Image, ImageChops
        for pub, new in (('figure_1.png', 'figure.png'), ('figure_2.png', 'figure_2.png')):
            if filecmp.cmp(ROOT + '/' + pub, a.out + '/draw/' + new, shallow=False):
                print('%s: byte-equal' % pub)
                continue
            x, y = Image.open(ROOT + '/' + pub).convert('RGB'), Image.open(a.out + '/draw/' + new).convert('RGB')
            if x.size != y.size or ImageChops.difference(x, y).getbbox() is not None:
                bad.append(pub)
            else:
                print('%s: equal pixel for pixel (bytes differ)' % pub)
    print('REPRODUCE: %s' % ('PASS' if not bad else 'FAIL (%s)' % ', '.join(bad)))
    sys.exit(0 if not bad else 1)


if __name__ == '__main__':
    main()
