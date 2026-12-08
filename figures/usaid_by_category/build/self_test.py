#!/usr/bin/env python3
"""self_test.py: shows that this folder's rebuild can fail. Each planted fault below changes one number in a table the
figure is built from, in a fresh copy of this folder (under rebuilt/self_test/<time>/<plant>/; nothing is removed). The
folder's own rebuild must then report a difference: the comparison step ends with exit 1 and no Python traceback (a crash
is NOT counted as a fault caught). And the fault must reach the figure: the elements table rebuilt from the changed copy
must print at least one number that differs from the one in this folder's elements.tsv.

  python3 -I -B build/self_test.py           run every plant
  python3 -I -B build/self_test.py --list    print the planted faults, one per line, and nothing else

Prints one line per plant and a last line 'self-test: N of N planted faults caught' (exit 0) or
'self-test: FAIL (...)' (exit 1)."""
import argparse, csv, io, os, re, shutil, subprocess, sys, time
csv.field_size_limit(1 << 30)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
# --- configuration of this folder (the planted faults are listed by --list) ---
PLANTS = [  # (id, table, a text the line must hold, the text replaced, its replacement, what the change is)
    ('P1', 'record/pass/agg_usaid_cat.tsv', '2023\tObligations\t7\tHumanitarian Assistance\t37\t', '\t8660176617', '\t9660176617', 'fiscal 2023 obligations filed under Humanitarian Assistance, US Sector 37, one billion dollars more'),
    ('P2', 'record/pass/agg_usaid_cat.tsv', '2023\tObligations\t2\tDemocracy, Human Rights, and Governance\t10\t', '\t461401442', '\t1461401442', 'fiscal 2023 obligations filed under Democracy, Human Rights, and Governance, US Sector 10, one billion dollars more'),
]
STEPS = [['{py}', '-I', '-B', 'build/make_record.py', '--out', 'rebuild_record.tsv'], ['cmp', 'rebuild_record.tsv', 'record/figure_record.tsv']]  # the rebuild and its comparison, run in the copy
PROPAGATE = [['cp', 'rebuild_record.tsv', 'record/figure_record.tsv'], ['{py}', '-I', '-B', 'build/draw.py', '--elements-only']]  # carries the change on to the elements table, where the comparison stops before it
REBUILT_ELEMENTS = 'rebuild/elements.tsv'
ELEMENTS_QUOTED = True  # elements.tsv uses csv quoting (True) or is plain tab-separated text (False)
IGNORE = ['rebuilt', 'rebuild', '__pycache__', 'chrome_home', 'out_pass', 'out_bs', 'out_s25_rows.tsv', 'rebuild_record.tsv', 'us_foreign_aid_complete.csv']  # not copied: rebuilds, caches, the downloaded file
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')


def elements(path):
    raw = open(path, encoding='utf-8', newline='').read()
    rows = list(csv.reader(io.StringIO(raw, newline=''), delimiter='\t')) if ELEMENTS_QUOTED else \
        [l.split('\t') for l in raw.split('\n') if l]
    head = rows[0]
    ti = head.index('text')
    ki = next((head.index(k) for k in ('element_id', 'element', 'id') if k in head), 0)
    return {r[ki] + '|' + str(i): r[ti] for i, r in enumerate(rows[1:]) if len(r) > ti}


def copy_folder(dst):
    def ignore(d, names):
        return [n for n in names if n in IGNORE] if os.path.abspath(d) == HERE else [n for n in names if n == '__pycache__']
    shutil.copytree(HERE, dst, ignore=ignore)


def run(plant, base):
    pid, rel, line_has, old, new, what = plant
    c = os.path.join(base, pid)
    copy_folder(c)
    p = os.path.join(c, rel)
    lines = open(p, encoding='utf-8', newline='').read().split('\n')
    hit = [i for i, l in enumerate(lines) if line_has in l and old in l]
    if len(hit) != 1:
        return False, 'plant not applied: %d lines hold both %r and %r' % (len(hit), line_has, old)
    lines[hit[0]] = lines[hit[0]].replace(old, new, 1)
    open(p, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
    last = None
    for step in STEPS:
        argv = [a.format(py=PY, c=c) for a in step]
        last = subprocess.run(argv, cwd=c, capture_output=True, text=True)
        if 'Traceback' in last.stderr or 'Traceback' in last.stdout:
            return False, 'a step crashed (traceback), not counted: ' + ' '.join(step[1:4])
        if last.returncode != 0:
            break
    if last.returncode != 1:
        return False, 'the comparison did not report it (exit %d)' % last.returncode
    for step in PROPAGATE:
        r = subprocess.run([a.format(py=PY, c=c) for a in step], cwd=c, capture_output=True, text=True)
        if r.returncode != 0 or 'Traceback' in r.stderr:
            return False, 'the step that carries the change to the figure failed (exit %d)' % r.returncode
    reb = os.path.join(c, REBUILT_ELEMENTS)
    if not os.path.exists(reb):
        return False, 'no rebuilt elements table at ' + REBUILT_ELEMENTS
    a, b = elements(os.path.join(HERE, 'elements.tsv')), elements(reb)
    changed = [k for k in a if k in b and a[k] != b[k] and NUM.findall(a[k]) != NUM.findall(b[k])]
    if not changed:
        return False, 'reported, but no number the figure prints changed'
    k = changed[0]
    x, y = NUM.findall(a[k]), NUM.findall(b[k])
    i = next((j for j in range(min(len(x), len(y))) if x[j] != y[j]), 0)
    return True, 'reported (exit 1); element %s would print %s where this folder prints %s' % (
        k.split('|')[0], y[i] if y else '(none)', x[i] if x else '(none)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.list:
        for pid, rel, line_has, old, new, what in PLANTS:
            print('%s: in %s, %s (%s -> %s)' % (pid, rel, what, old, new))
        return 0
    base = os.path.join(HERE, 'rebuilt', 'self_test', time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
    n = 0
    for plant in PLANTS:
        ok, msg = run(plant, base)
        n += ok
        print('%s: %s; %s' % (plant[0], 'CAUGHT' if ok else 'NOT CAUGHT', msg))
    if n == len(PLANTS):
        print('self-test: %d of %d planted faults caught' % (n, len(PLANTS)))
        return 0
    print('self-test: FAIL (%d of %d planted faults caught)' % (n, len(PLANTS)))
    return 1


if __name__ == '__main__':
    sys.exit(main())
