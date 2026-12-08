#!/usr/bin/python3 -I
"""Round 2, section 1: one pass over ForeignAssistance.gov's complete file for the basis of the gloss on US Sector 25.

Usage: python3 -I bs_pass.py <us_foreign_aid_complete.csv> <out_dir>

Reads every row (csv module) through a reader that hashes the raw bytes (sha256 of the whole file).
Keeps only rows with Managing Agency Acronym = USAID and Transaction Type Name = Obligations, and of those only
US Sector ID 25 (Macroeconomic Foundation for Growth) or US Category Name Humanitarian Assistance (the control).
Writes into <out_dir>:
  bs_rows.tsv   one line per distinct (fiscal year, US Category, US Sector ID, US Sector Name, Country Name,
                Activity ID, Activity Name, Activity Description, Implementing Partner Name, Implementing Partner
                Category Name, Implementing Partner Sub-category Name, International Purpose Name, aid_type_name,
                Aid Type Group Name, Funding Account Name, Activity Project Number): rows, sum of Current Dollar Amount
  bs_summary.txt  rows read, sha256, kept rows, columns of the file
Writes nothing else and removes nothing.
"""
import csv
import hashlib
import io
import sys
from collections import defaultdict
from decimal import Decimal

KEYCOLS = ['Fiscal Year', 'US Category Name', 'US Sector ID', 'US Sector Name', 'Country Name', 'Activity ID',
           'Activity Name', 'Activity Description', 'Implementing Partner Name', 'Implementing Partner Category Name',
           'Implementing Partner Sub-category Name', 'International Purpose Name', 'aid_type_name',
           'Aid Type Group Name', 'Funding Account Name', 'Activity Project Number']


class HashRaw(io.RawIOBase):
    def __init__(self, f):
        self.f = f
        self.h = hashlib.sha256()
        self.n = 0

    def readable(self):
        return True

    def readinto(self, b):
        k = self.f.readinto(b)
        if k:
            self.h.update(memoryview(b)[:k])
            self.n += k
        return k


def main():
    src, out = sys.argv[1], sys.argv[2]
    csv.field_size_limit(1 << 30)
    raw = HashRaw(open(src, 'rb', buffering=0))
    txt = io.TextIOWrapper(io.BufferedReader(raw, 1 << 20), encoding='utf-8', errors='strict', newline='')
    agg = defaultdict(lambda: [0, Decimal(0)])
    n = kept = 0
    r = csv.reader(txt)
    h = next(r)
    ix = {k: i for i, k in enumerate(h)}
    ki = [ix[k] for k in KEYCOLS]
    i_ma, i_tt, i_sid, i_cn, i_cur = (ix['Managing Agency Acronym'], ix['Transaction Type Name'], ix['US Sector ID'],
                                      ix['US Category Name'], ix['Current Dollar Amount'])
    for row in r:
        n += 1
        if row[i_ma] != 'USAID' or row[i_tt] != 'Obligations':
            continue
        if row[i_sid] != '25' and row[i_cn] != 'Humanitarian Assistance':
            continue
        kept += 1
        a = agg[tuple(row[i].replace('\t', ' ').replace('\r', ' ').replace('\n', ' ') for i in ki)]
        a[0] += 1
        v = row[i_cur]
        a[1] += Decimal(0) if v in ('', 'NULL') else Decimal(v)
    while txt.read(1 << 20):
        pass
    digest = raw.h.hexdigest()
    with open(out + '/bs_rows.tsv', 'w', encoding='utf-8') as g:
        g.write('\t'.join(KEYCOLS + ['rows', 'current_dollars']) + '\n')
        for k in sorted(agg):
            g.write('\t'.join(k) + '\t%d\t%s\n' % (agg[k][0], agg[k][1]))
    with open(out + '/bs_summary.txt', 'w') as g:
        g.write('rows_read\t%d\nbytes_read\t%d\nsha256\t%s\nkept_rows\t%d\nkept_keys\t%d\ncolumns\t%s\n'
                % (n, raw.n, digest, kept, len(agg), '|'.join(h)))
    print('rows_read', n, 'bytes', raw.n, 'sha256', digest, 'kept_rows', kept, 'keys', len(agg))


if __name__ == '__main__':
    main()
