#!/usr/bin/env python3
"""Cut record/pass/s25_rows.tsv from bs_pass.py's bs_rows.tsv: the rows of US Sector 25 (Macroeconomic Foundation for
Growth), the columns the record reads, each line as bs_pass.py printed it.
Usage: python3 build/cut_s25.py <bs_rows.tsv> <out s25_rows.tsv>"""
import sys

KEEP = ['Fiscal Year', 'US Category Name', 'US Sector ID', 'US Sector Name', 'Country Name', 'Activity ID',
        'Activity Name', 'Activity Description', 'Implementing Partner Name', 'International Purpose Name',
        'aid_type_name', 'rows', 'current_dollars']
src, out = sys.argv[1], sys.argv[2]
n = 0
with open(src, encoding='utf-8', newline='') as f, open(out, 'w', encoding='utf-8', newline='') as g:
    h = f.readline().rstrip('\n').split('\t')
    ix = [h.index(k) for k in KEEP]
    sid = h.index('US Sector ID')
    g.write('\t'.join(KEEP) + '\n')
    for line in f:
        c = line.rstrip('\n').split('\t')
        if c[sid] == '25':
            g.write('\t'.join(c[i] for i in ix) + '\n')
            n += 1
print('cut_s25: %d rows' % n)
