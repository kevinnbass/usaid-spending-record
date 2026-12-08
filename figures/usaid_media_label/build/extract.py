#!/usr/bin/env python3
"""extract.py: one pass over ForeignAssistance.gov's complete file (us_foreign_aid_complete.csv, source F1 in
sources.tsv) that writes the inputs of this entry's record.

  python -I -B build/extract.py <us_foreign_aid_complete.csv> <out_dir>

<out_dir> must not hold these files already (they are opened with mode 'x'; nothing is ever removed). Writes:
  rows_15153.csv          EVERY row the figure counts: Managing Agency Acronym = USAID, Transaction Type Name =
                          Obligations, Fiscal Year 2001 to 2025, International Purpose Code = 15153; all 56 columns
                          (header + rows, re-quoted by Python's csv module)
  usaid_obl_fy.tsv        USAID-managed obligations by fiscal year (all years, all labels): rows, sum
  usaid_obl_cat_sector.tsv  the same by fiscal year, US Category and US Sector: rows, sum
  usaid_obl_purpose_media.tsv  the same by fiscal year and International Category, Sector and Purpose (with US Category
                          and US Sector), only where the International Purpose, International Sector or US Sector name
                          holds the word media or information
  us_category_2_sector_names.tsv  every (US Sector ID, US Sector Name) of US Category ID 2 in the whole file (all
                          agencies, all years, all transaction types)
  source_check.tsv        the file's sha256, rows read, rows with a wrong field count, amounts that do not parse
Amounts are summed exactly (decimal). About 4 million rows; a few minutes on one core."""
import csv
import hashlib
import re
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation

WORD = re.compile(r'\b(media|information)\b', re.I)


def amount(s):
    if s in ('', 'NULL'):
        return Decimal(0), True
    try:
        return Decimal(s), True
    except InvalidOperation:
        return Decimal(0), False


def main():
    src, out = sys.argv[1], sys.argv[2]
    csv.field_size_limit(1 << 30)
    h256 = hashlib.sha256()
    with open(src, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h256.update(chunk)
    fy = defaultdict(lambda: [0, Decimal(0)])
    cs = defaultdict(lambda: [0, Decimal(0)])
    pu = defaultdict(lambda: [0, Decimal(0)])
    names = set()
    n = bad_fields = bad_amt = nsel = 0
    with open(src, newline='', encoding='utf-8', errors='strict') as f, \
            open(out + '/rows_15153.csv', 'x', newline='', encoding='utf-8') as g:
        r = csv.reader(f)
        w = csv.writer(g, lineterminator='\n')
        h = next(r)
        w.writerow(h)
        ix = {k: i for i, k in enumerate(h)}
        nh = len(h)
        i_ma, i_fy, i_tt = ix['Managing Agency Acronym'], ix['Fiscal Year'], ix['Transaction Type Name']
        i_cid, i_cn = ix['US Category ID'], ix['US Category Name']
        i_sid, i_sn = ix['US Sector ID'], ix['US Sector Name']
        i_ic, i_isc, i_isn = ix['International Category Name'], ix['International Sector Code'], ix['International Sector Name']
        i_pc, i_pn = ix['International Purpose Code'], ix['International Purpose Name']
        i_cur = ix['Current Dollar Amount']
        for row in r:
            n += 1
            if len(row) != nh:
                bad_fields += 1
                continue
            if row[i_cid] == '2':
                names.add((row[i_sid], row[i_sn]))
            if row[i_ma] != 'USAID' or row[i_tt] != 'Obligations':
                continue
            cur, ok = amount(row[i_cur])
            if not ok:
                bad_amt += 1
            y = row[i_fy]
            if row[i_pc] == '15153' and y.isdigit() and 2001 <= int(y) <= 2025:
                w.writerow(row)
                nsel += 1
            a = fy[(y,)]
            a[0] += 1
            a[1] += cur
            a = cs[(y, row[i_cid], row[i_cn], row[i_sid], row[i_sn])]
            a[0] += 1
            a[1] += cur
            if WORD.search(row[i_pn]) or WORD.search(row[i_isn]) or WORD.search(row[i_sn]):
                a = pu[(y, row[i_ic], row[i_isc], row[i_isn], row[i_pc], row[i_pn], row[i_cn], row[i_sn])]
                a[0] += 1
                a[1] += cur

    def dump(name, head, dd):
        with open(out + '/' + name, 'x', encoding='utf-8') as g:
            g.write('\t'.join(head) + '\n')
            for k in sorted(dd):
                g.write('\t'.join(k) + '\t%d\t%s\n' % (dd[k][0], dd[k][1]))

    dump('usaid_obl_fy.tsv', ['fiscal_year', 'rows', 'current_dollars'], fy)
    dump('usaid_obl_cat_sector.tsv', ['fiscal_year', 'us_category_id', 'us_category_name', 'us_sector_id',
                                      'us_sector_name', 'rows', 'current_dollars'], cs)
    dump('usaid_obl_purpose_media.tsv', ['fiscal_year', 'intl_category_name', 'intl_sector_code', 'intl_sector_name',
                                         'intl_purpose_code', 'intl_purpose_name', 'us_category_name', 'us_sector_name',
                                         'rows', 'current_dollars'], pu)
    with open(out + '/us_category_2_sector_names.tsv', 'x', encoding='utf-8') as g:
        g.write('us_sector_id\tus_sector_name\n')
        for k in sorted(names):
            g.write('%s\t%s\n' % k)
    with open(out + '/source_check.tsv', 'x', encoding='utf-8') as g:
        g.write('item\tvalue\nsha256\t%s\nrows_read\t%d\nrows_wrong_field_count\t%d\namount_unparsed\t%d\n'
                'rows_15153_counted\t%d\ncolumns\t%d\n' % (h256.hexdigest(), n, bad_fields, bad_amt, nsel, nh))
    print('extract: sha256 %s rows_read %d wrong_field_count %d amount_unparsed %d rows_15153 %d'
          % (h256.hexdigest(), n, bad_fields, bad_amt, nsel))


if __name__ == '__main__':
    main()
