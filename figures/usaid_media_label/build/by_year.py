#!/usr/bin/env python3
"""by_year.py: for each fiscal year 2001 to 2025, under International Purpose 15153 (USAID-managed obligations), the share
whose partner name the government withholds (the file prints "... Redacted") and the obligations of the two largest
named partners (record rows p.01.name and p.02.name, names as the file prints them).

  python -I -B build/by_year.py [OUT_DIR]     (OUT_DIR defaults to the entry; reads OUT_DIR/record/record.tsv)

Reads record/inputs/rows_15153.csv; writes OUT_DIR/record/tables/by_year_withheld_and_two_names.tsv. Removes nothing."""
import csv
import os
import sys
from collections import defaultdict
from decimal import Decimal
ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ENTRY
csv.field_size_limit(1 << 30)
R = {r['id']: r for r in csv.DictReader(open(os.path.join(OUT, 'record', 'record.tsv'), newline='', encoding='utf-8'),
                                       delimiter='\t')}
N1, N2 = R['p.01.name']['value'], R['p.02.name']['value']
amt = lambda s: Decimal(0) if s in ('', 'NULL') else Decimal(s)
tot, wh, a1, a2 = (defaultdict(Decimal) for _ in range(4))
nwh, n1, n2 = (defaultdict(int) for _ in range(3))
with open(os.path.join(ENTRY, 'record', 'inputs', 'rows_15153.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        if not (r['International Purpose Code'] == '15153' and r['Transaction Type Name'] == 'Obligations'
                and r['Managing Agency Acronym'] == 'USAID' and r['Fiscal Year'].isdigit()
                and 2001 <= int(r['Fiscal Year']) <= 2025):
            continue
        y = int(r['Fiscal Year']); v = amt(r['Current Dollar Amount']); n = r['Implementing Partner Name']
        tot[y] += v
        if 'Redacted' in n:
            wh[y] += v; nwh[y] += 1
        if n == N1:
            a1[y] += v; n1[y] += 1
        if n == N2:
            a2[y] += v; n2[y] += 1
os.makedirs(os.path.join(OUT, 'record', 'tables'), exist_ok=True)
with open(os.path.join(OUT, 'record', 'tables', 'by_year_withheld_and_two_names.tsv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['fiscal_year', 'label_15153_obligations', 'withheld_obligations', 'withheld_share_pct', 'withheld_rows',
                N1 + '_obligations', N1 + '_rows', N2 + '_obligations', N2 + '_rows',
                'withheld_share_above_0', 'both_names_with_obligations_above_0'])
    for y in range(2001, 2026):
        sh = '%.1f' % (wh[y] * 100 / tot[y]) if tot[y] else ''
        w.writerow([y, tot[y], wh[y], sh, nwh[y], a1[y], n1[y], a2[y], n2[y], 'yes' if wh[y] > 0 else 'no',
                    'yes' if a1[y] > 0 and a2[y] > 0 else 'no'])
print('by_year: 25 fiscal years written')
