#!/usr/bin/python3 -I
"""One pass over ForeignAssistance.gov's complete file (build of 2026-09-02): USAID-managed money by implementing partner.

Usage: python3 -I pass_partners.py <us_foreign_aid_complete.csv> <out_dir>

Reads every row (csv module, exact Decimal sums), hashing the bytes as they are read. Writes into <out_dir> (new files
only; nothing is removed):
  agg_usaid_year.tsv     Managing Agency Acronym = USAID: fiscal year, transaction type, rows, sum of Current Dollar Amount
  agg_partner_cat.tsv    USAID, Obligations, FY2001-FY2025: partner id, partner name, partner category id and name,
                         sub-category id and name, US Category id and name, rows, sum
  agg_partner_act.tsv    USAID, Obligations, FY2001-FY2025: partner id, partner name, Activity ID, Activity Name, Country
                         Name, rows, sum, first and last fiscal year with a row, first and last fiscal year with a
                         positive row
  pass_summary.txt       rows read, wrong field counts, amounts that do not parse, the sha256 of the bytes read, the
                         number of activity names holding a tab or line break (printed with a space in their place)
Fields are written with tab, CR and LF replaced by one space each (counted in pass_summary.txt).
"""
import csv
import hashlib
import io
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation

SPAN = set(str(y) for y in range(2001, 2026))


class HashingRaw(io.RawIOBase):
    def __init__(self, path):
        self.f = open(path, 'rb')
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


def amount(s):
    if s in ('', 'NULL'):
        return Decimal(0), True
    try:
        return Decimal(s), True
    except InvalidOperation:
        return Decimal(0), False


def clean(s, counter):
    if '\t' in s or '\n' in s or '\r' in s:
        counter[0] += 1
        return s.replace('\t', ' ').replace('\r', ' ').replace('\n', ' ')
    return s


def main():
    src, out = sys.argv[1], sys.argv[2]
    csv.field_size_limit(1 << 30)
    raw = HashingRaw(src)
    text = io.TextIOWrapper(io.BufferedReader(raw, 1 << 22), encoding='utf-8', errors='strict', newline='')
    yr = defaultdict(lambda: [0, Decimal(0)])
    pc = defaultdict(lambda: [0, Decimal(0)])
    pa = {}
    n = bad_fields = bad_amt = 0
    cleaned = [0]
    r = csv.reader(text)
    h = next(r)
    ix = {k: i for i, k in enumerate(h)}
    nh = len(h)
    i_ma, i_fy, i_tt = ix['Managing Agency Acronym'], ix['Fiscal Year'], ix['Transaction Type Name']
    i_cid, i_cn = ix['US Category ID'], ix['US Category Name']
    i_pid, i_pn = ix['Implementing Partner ID'], ix['Implementing Partner Name']
    i_pcid, i_pcn = ix['Implementing Partner Category ID'], ix['Implementing Partner Category Name']
    i_psid, i_psn = ix['Implementing Partner Sub-category ID'], ix['Implementing Partner Sub-category Name']
    i_aid, i_an, i_cty = ix['Activity ID'], ix['Activity Name'], ix['Country Name']
    i_cur = ix['Current Dollar Amount']
    for row in r:
        n += 1
        if len(row) != nh:
            bad_fields += 1
            continue
        if row[i_ma] != 'USAID':
            continue
        cur, ok = amount(row[i_cur])
        if not ok:
            bad_amt += 1
        fy, tt = row[i_fy], row[i_tt]
        y = yr[(fy, tt)]
        y[0] += 1
        y[1] += cur
        if tt != 'Obligations' or fy not in SPAN:
            continue
        pid, pn = row[i_pid], clean(row[i_pn], cleaned)
        k = (pid, pn, row[i_pcid], clean(row[i_pcn], cleaned), row[i_psid], clean(row[i_psn], cleaned),
             row[i_cid], row[i_cn])
        a = pc[k]
        a[0] += 1
        a[1] += cur
        k = (pid, pn, row[i_aid], clean(row[i_an], cleaned), clean(row[i_cty], cleaned))
        a = pa.get(k)
        fyi = int(fy)
        if a is None:
            a = pa[k] = [0, Decimal(0), fyi, fyi, 0, 0]
        a[0] += 1
        a[1] += cur
        if fyi < a[2]:
            a[2] = fyi
        if fyi > a[3]:
            a[3] = fyi
        if cur > 0:
            if a[4] == 0 or fyi < a[4]:
                a[4] = fyi
            if fyi > a[5]:
                a[5] = fyi
    # drain anything after the last row so the hash covers every byte
    while text.read(1 << 22):
        pass

    def w(name, head, lines):
        with open(out + '/' + name, 'x') as g:
            g.write('\t'.join(head) + '\n')
            for ln in lines:
                g.write(ln + '\n')

    w('agg_usaid_year.tsv', ['fiscal_year', 'transaction_type', 'rows', 'current_dollars'],
      ['\t'.join(k) + '\t%d\t%s' % (v[0], v[1]) for k, v in sorted(yr.items())])
    w('agg_partner_cat.tsv', ['partner_id', 'partner_name', 'partner_category_id', 'partner_category_name',
                              'partner_subcategory_id', 'partner_subcategory_name', 'us_category_id',
                              'us_category_name', 'rows', 'current_dollars'],
      ['\t'.join(k) + '\t%d\t%s' % (v[0], v[1]) for k, v in sorted(pc.items())])
    w('agg_partner_act.tsv', ['partner_id', 'partner_name', 'activity_id', 'activity_name', 'country_name', 'rows',
                              'current_dollars', 'fy_first', 'fy_last', 'fy_first_positive', 'fy_last_positive'],
      ['\t'.join(k) + '\t%d\t%s\t%d\t%d\t%d\t%d' % tuple(v) for k, v in sorted(pa.items())])
    sha = raw.h.hexdigest()
    with open(out + '/pass_summary.txt', 'x') as g:
        g.write('rows_read\t%d\nrows_wrong_field_count\t%d\namount_unparsed\t%d\nbytes_read\t%d\nsha256\t%s\n'
                'fields_with_tab_or_linebreak\t%d\ncolumns\t%d\n' % (n, bad_fields, bad_amt, raw.n, sha, cleaned[0],
                                                                       nh))
    print('rows_read', n, 'wrong_field_count', bad_fields, 'amount_unparsed', bad_amt, 'bytes', raw.n, 'sha256', sha,
          'partner_cat_keys', len(pc), 'partner_act_keys', len(pa))


if __name__ == '__main__':
    main()
