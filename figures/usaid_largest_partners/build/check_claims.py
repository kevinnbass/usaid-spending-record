#!/usr/bin/env python3
"""check_claims.py: every number and quoted name in claims.tsv must be found in record/ or elements.tsv.

Usage: python3 -I -B build/check_claims.py [--entry <folder>]     (default: the folder above build/)
Numbers: dollar amounts ($45.9 billion, $45.91B, $812.3M), shares (18.0%), counts and years. Each must be a display or
value of a record row the claim names, or appear in an element of the figure. Quotations ("...") must be in an element
or a record display. Last line: CLAIMS: PASS or FAIL with counts; exit 0 only on PASS. Reads only.
"""
import csv
import os
import re
import sys

NUM = re.compile(r'\$\d[\d,.]*(?: billion|B|M)?|\d+(?:\.\d+)?%|\b\d[\d,]*\b')


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if '--entry' in sys.argv:
        root = sys.argv[sys.argv.index('--entry') + 1]
    rd = lambda p: list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    rec = {r['id']: r for r in rd(root + '/record/record.tsv')}
    els = '\n'.join(r['text'] for r in rd(root + '/elements.tsv'))
    fails, n = [], 0
    for c in rd(root + '/claims.tsv'):
        n += 1
        ids = [x for x in c['record_ids'].split(',') if x]
        pool = [els]
        for i in ids:
            if i not in rec:
                fails.append('%s: unknown record id %s' % (c['claim_id'], i))
                continue
            pool += [rec[i]['display'], rec[i]['value']]
        pool = '\n'.join(pool)
        for m in NUM.findall(c['claim']):
            if m not in pool:
                fails.append('%s: number not in its record rows or the figure: %s' % (c['claim_id'], m))
        for q in re.findall(r'"([^"]+)"', c['claim']):
            if q.rstrip('.') not in pool:
                fails.append('%s: quotation not in its record rows or the figure: %r' % (c['claim_id'], q[:60]))
        print('%s: %s' % (c['claim_id'], 'OK' if not [f for f in fails if f.startswith(c['claim_id'] + ':')] else 'FAIL'))
    for f in fails:
        print('FAIL', f)
    print('CLAIMS: %s (%d claims, %d failures)' % ('PASS' if not fails else 'FAIL', n, len(fails)))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
