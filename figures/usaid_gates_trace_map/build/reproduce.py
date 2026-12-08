#!/usr/bin/env python3
"""reproduce.py: rebuild this entry's record, elements table and figure(s) from record/inputs/ alone, then compare each
rebuilt file with this folder's.

  python -I -B build/reproduce.py [--out DIR]      (DIR defaults to rebuilt/ inside the entry; it is created)

Steps, in order (each a script in build/, each given DIR): the record script (prep.py or make_record.py), make_matched.py,
build.py (the figure). Then: record/*.tsv, record/*.json and elements.tsv must equal this folder's files byte for byte; each
figure must equal this folder's PNG byte for byte, or else lie within the tolerance of build/pixeldiff.py (fonts or browser
of another machine). Prints one line per file and a last line 'reproduce: PASS ...' or 'reproduce: FAIL ...'.
Exit 0 on PASS, 1 on FAIL. Writes only inside DIR; removes nothing."""
import argparse, filecmp, os, subprocess, sys
B = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.dirname(B)
ap = argparse.ArgumentParser()
ap.add_argument('--out', default=os.path.join(ENTRY, 'rebuilt'))
out = os.path.abspath(ap.parse_args().out)
os.makedirs(out, exist_ok=True)
env = dict(os.environ, MPLCONFIGDIR=os.path.join(out, 'mpl'))
os.makedirs(env['MPLCONFIGDIR'], exist_ok=True)
first = 'prep.py' if os.path.exists(os.path.join(B, 'prep.py')) else 'make_record.py'
for s in (first, 'make_matched.py', 'build.py'):
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, s), out], env=env, capture_output=True, text=True)
    print(f'step {s}: exit {r.returncode}; ' + (r.stdout.strip().splitlines() or [''])[-1][:160])
    if r.returncode:
        print(r.stderr[-2000:])
        print('reproduce: FAIL (step ' + s + ')')
        sys.exit(1)
# this folder's file -> rebuilt file
FIG = {'trace_map.png': 'figure.png', 'ranked_roster_1.png': 'figure_1.png', 'ranked_roster_2.png': 'figure_2.png'}
same, bad, figs = 0, [], []
pub = sorted(os.path.join('record', f) for f in os.listdir(os.path.join(ENTRY, 'record')) if f.endswith(('.tsv', '.json'))) + ['elements.tsv']
for p in pub:
    ok = os.path.exists(os.path.join(out, p)) and filecmp.cmp(os.path.join(ENTRY, p), os.path.join(out, p), shallow=False)
    print(('SAME  ' if ok else 'DIFF  ') + p)
    same += ok
    if not ok:
        bad.append(p)
for f, g in FIG.items():
    if not os.path.exists(os.path.join(ENTRY, f)):
        continue
    a, b = os.path.join(ENTRY, f), os.path.join(out, g)
    if os.path.exists(b) and filecmp.cmp(a, b, shallow=False):
        print('SAME  ' + f + ' (byte for byte)')
        figs.append(f + ' byte-equal')
        continue
    r = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'pixeldiff.py'), b, a], capture_output=True, text=True)
    print(('NEAR  ' if r.returncode == 0 else 'DIFF  ') + f + ': ' + r.stdout.strip())
    figs.append(f + (' within tolerance' if r.returncode == 0 else ' OUTSIDE tolerance'))
    if r.returncode:
        bad.append(f)
if bad:
    print(f'reproduce: FAIL ({len(bad)} differ: {", ".join(bad)})')
    sys.exit(1)
print(f'reproduce: PASS ({same} record and elements files byte-equal; figures: {"; ".join(figs)})')
