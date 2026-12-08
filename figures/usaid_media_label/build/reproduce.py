#!/usr/bin/env python3
"""reproduce.py: rebuild this entry's record, tables, elements table and both images from record/inputs/ alone, then
compare each rebuilt file with this folder's.

  python -I -B build/reproduce.py [--out DIR] [--extract us_foreign_aid_complete.csv]

DIR defaults to rebuilt/ inside the entry (created; nothing is removed). With --extract, build/extract.py first reads the
downloaded complete file (source F1) into DIR/record/inputs/ and every file it writes must equal this folder's
record/inputs/ file byte for byte (a few minutes); without it, the steps start from this folder's record/inputs/.
Steps: build/compute.py, build/by_year.py, build/build.py, each given DIR. Then record/record.tsv, every
record/tables/*.tsv and elements.tsv must equal this folder's files byte for byte, and each image must equal this
folder's PNG byte for byte or lie within the tolerance of build/pixeldiff.py (fonts or browser of another machine).
Prints one line per file and a last line 'reproduce: PASS ...' or 'reproduce: FAIL ...'; exit 0 on PASS."""
import argparse, filecmp, os, shutil, subprocess, sys
B = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.dirname(B)
ap = argparse.ArgumentParser()
ap.add_argument('--out', default=os.path.join(ENTRY, 'rebuilt'))
ap.add_argument('--extract', default=None)
a = ap.parse_args()
out = os.path.abspath(a.out)
os.makedirs(out, exist_ok=True)
bad = []
if a.extract:
    os.makedirs(os.path.join(out, 'record', 'inputs'), exist_ok=True)
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'extract.py'), a.extract,
                        os.path.join(out, 'record', 'inputs')], capture_output=True, text=True)
    print('step extract.py: exit %d; %s' % (r.returncode, (r.stdout.strip().splitlines() or [''])[-1][:200]))
    if r.returncode:
        print(r.stderr[-2000:]); print('reproduce: FAIL (step extract.py)'); sys.exit(1)
    for f in ('rows_15153.csv', 'usaid_obl_fy.tsv', 'usaid_obl_cat_sector.tsv', 'usaid_obl_purpose_media.tsv',
              'us_category_2_sector_names.tsv', 'source_check.tsv'):
        ok = filecmp.cmp(os.path.join(ENTRY, 'record', 'inputs', f), os.path.join(out, 'record', 'inputs', f), shallow=False)
        print(('SAME  ' if ok else 'DIFF  ') + 'record/inputs/' + f)
        if not ok:
            bad.append('record/inputs/' + f)
for s in ('compute.py', 'by_year.py', 'build.py'):
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, s), out], capture_output=True, text=True)
    print('step %s: exit %d; %s' % (s, r.returncode, (r.stdout.strip().splitlines() or [''])[-1][:160]))
    if r.returncode:
        print(r.stderr[-2000:]); print('reproduce: FAIL (step %s)' % s); sys.exit(1)
pub = ['record/record.tsv'] + sorted('record/tables/' + f for f in os.listdir(os.path.join(ENTRY, 'record', 'tables'))) \
    + ['elements.tsv']
same, figs = 0, []
for p in pub:
    ok = os.path.exists(os.path.join(out, p)) and filecmp.cmp(os.path.join(ENTRY, p), os.path.join(out, p), shallow=False)
    print(('SAME  ' if ok else 'DIFF  ') + p)
    same += ok
    if not ok:
        bad.append(p)
for f in ('figure_1.png', 'figure_2.png'):
    pa, pb = os.path.join(ENTRY, f), os.path.join(out, f)
    if os.path.exists(pb) and filecmp.cmp(pa, pb, shallow=False):
        print('SAME  %s (byte for byte)' % f); figs.append(f + ' byte-equal'); continue
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'pixeldiff.py'), pb, pa], capture_output=True, text=True)
    print(('NEAR  ' if r.returncode == 0 else 'DIFF  ') + f + ': ' + r.stdout.strip())
    figs.append(f + (' within tolerance' if r.returncode == 0 else ' OUTSIDE tolerance'))
    if r.returncode:
        bad.append(f)
if bad:
    print('reproduce: FAIL (%d differ: %s)' % (len(bad), ', '.join(bad))); sys.exit(1)
print('reproduce: PASS (%d record, table and elements files byte-equal; figures: %s)' % (same, '; '.join(figs)))
