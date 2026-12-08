#!/usr/bin/python3 -I
"""One pass over ForeignAssistance.gov's complete file (build of 2026-09-02), for the figure of this folder.

Usage: python3 -I pass_complete.py <us_foreign_aid_complete.csv> <out_dir>

Reads every row (csv module). Writes into <out_dir>:
  agg_usaid_cat.tsv       Managing Agency Acronym = USAID: fiscal year, transaction type, US Category id and name,
                          US Sector id and name, rows, sum of Current Dollar Amount (exact decimal)
  agg_usaid_15153.tsv     same rows with International Purpose Code 15153: fiscal year, type, purpose name, US Sector,
                          rows, sum
  agg_usaid_sector25_country.tsv  same rows with US Sector ID 25: fiscal year, type, country name, rows, sum
  agg_usaid_year.tsv      per fiscal year and type: rows, distinct Activity IDs, rows whose Constant Dollar Amount differs
                          from the Current Dollar Amount, sum current, sum constant, earliest and latest Transaction Date
                          (as YYYY-MM-DD), rows per transaction month
  agg_all_cat.tsv         ALL agencies: fiscal year, type, US Category id and name, rows, sum current
  agg_all_sector.tsv      ALL agencies: fiscal year, type, US Category id and name, US Sector id and name, rows, sum
  pass_summary.txt        rows read, rows with a wrong field count, amounts that do not parse, USAID-managed rows with an
                          empty or NULL US Category, latest Transaction Date in the whole file
"""
import csv
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation

MONTHS = {m: i + 1 for i, m in enumerate(
    ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'])}


def dkey(s):
    # '01MAR2006' -> '2006-03-01'; anything else -> ''
    if len(s) == 9 and s[2:5] in MONTHS and s[:2].isdigit() and s[5:].isdigit():
        return '%s-%02d-%s' % (s[5:], MONTHS[s[2:5]], s[:2])
    return ''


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
    cat = defaultdict(lambda: [0, Decimal(0)])
    p15153 = defaultdict(lambda: [0, Decimal(0)])
    s25 = defaultdict(lambda: [0, Decimal(0)])
    allcat = defaultdict(lambda: [0, Decimal(0)])
    allsec = defaultdict(lambda: [0, Decimal(0)])
    yr = defaultdict(lambda: {'rows': 0, 'acts': set(), 'const_ne': 0, 'cur': Decimal(0), 'con': Decimal(0),
                              'dmin': '', 'dmax': '', 'months': defaultdict(int)})
    n = bad_fields = bad_amt = no_cat = 0
    latest = ''
    with open(src, newline='', encoding='utf-8', errors='strict') as f:
        r = csv.reader(f)
        h = next(r)
        ix = {k: i for i, k in enumerate(h)}
        nh = len(h)
        i_ma, i_fy, i_tt = ix['Managing Agency Acronym'], ix['Fiscal Year'], ix['Transaction Type Name']
        i_cid, i_cn = ix['US Category ID'], ix['US Category Name']
        i_sid, i_sn = ix['US Sector ID'], ix['US Sector Name']
        i_pc, i_pn = ix['International Purpose Code'], ix['International Purpose Name']
        i_cur, i_con = ix['Current Dollar Amount'], ix['Constant Dollar Amount']
        i_act, i_td, i_cty = ix['Activity ID'], ix['Transaction Date'], ix['Country Name']
        for row in r:
            n += 1
            if len(row) != nh:
                bad_fields += 1
                continue
            cur, ok = amount(row[i_cur])
            if not ok:
                bad_amt += 1
            fy, tt = row[i_fy], row[i_tt]
            a = allcat[(fy, tt, row[i_cid], row[i_cn])]
            a[0] += 1
            a[1] += cur
            a = allsec[(fy, tt, row[i_cid], row[i_cn], row[i_sid], row[i_sn])]
            a[0] += 1
            a[1] += cur
            d = dkey(row[i_td])
            if d > latest:
                latest = d
            if row[i_ma] != 'USAID':
                continue
            if row[i_cid] in ('', 'NULL') or row[i_cn] in ('', 'NULL'):
                no_cat += 1
            c = cat[(fy, tt, row[i_cid], row[i_cn], row[i_sid], row[i_sn])]
            c[0] += 1
            c[1] += cur
            if row[i_pc] == '15153':
                p = p15153[(fy, tt, row[i_pn], row[i_sid], row[i_sn])]
                p[0] += 1
                p[1] += cur
            if row[i_sid] == '25':
                s = s25[(fy, tt, row[i_cty])]
                s[0] += 1
                s[1] += cur
            con, _ = amount(row[i_con])
            y = yr[(fy, tt)]
            y['rows'] += 1
            y['acts'].add(row[i_act])
            if con != cur:
                y['const_ne'] += 1
            y['cur'] += cur
            y['con'] += con
            if d:
                if not y['dmin'] or d < y['dmin']:
                    y['dmin'] = d
                if d > y['dmax']:
                    y['dmax'] = d
                y['months'][d[:7]] += 1
            else:
                y['months']['no-date'] += 1

    def dump(name, head, dd):
        with open(out + '/' + name, 'w') as g:
            g.write('\t'.join(head) + '\n')
            for k in sorted(dd):
                g.write('\t'.join(k) + '\t%d\t%s\n' % (dd[k][0], dd[k][1]))

    dump('agg_usaid_cat.tsv', ['fiscal_year', 'transaction_type', 'us_category_id', 'us_category_name', 'us_sector_id',
                               'us_sector_name', 'rows', 'current_dollars'], cat)
    dump('agg_usaid_15153.tsv', ['fiscal_year', 'transaction_type', 'purpose_name', 'us_sector_id', 'us_sector_name',
                                 'rows', 'current_dollars'], p15153)
    dump('agg_usaid_sector25_country.tsv', ['fiscal_year', 'transaction_type', 'country_name', 'rows',
                                            'current_dollars'], s25)
    dump('agg_all_cat.tsv', ['fiscal_year', 'transaction_type', 'us_category_id', 'us_category_name', 'rows',
                             'current_dollars'], allcat)
    dump('agg_all_sector.tsv', ['fiscal_year', 'transaction_type', 'us_category_id', 'us_category_name', 'us_sector_id',
                                'us_sector_name', 'rows', 'current_dollars'], allsec)
    with open(out + '/agg_usaid_year.tsv', 'w') as g:
        g.write('fiscal_year\ttransaction_type\trows\tdistinct_activity_ids\trows_constant_ne_current\tcurrent_dollars\t'
                'constant_dollars\tearliest_transaction_date\tlatest_transaction_date\trows_by_month\n')
        for k in sorted(yr):
            y = yr[k]
            months = ';'.join('%s=%d' % (m, y['months'][m]) for m in sorted(y['months']))
            g.write('%s\t%s\t%d\t%d\t%d\t%s\t%s\t%s\t%s\t%s\n' % (k[0], k[1], y['rows'], len(y['acts']), y['const_ne'],
                                                               y['cur'], y['con'], y['dmin'], y['dmax'], months))
    with open(out + '/pass_summary.txt', 'w') as g:
        g.write('rows_read\t%d\nrows_wrong_field_count\t%d\namount_unparsed\t%d\nusaid_managed_rows_no_category\t%d\n'
                'latest_transaction_date_in_file\t%s\ncolumns\t%d\n' % (n, bad_fields, bad_amt, no_cat, latest, nh))
    print('rows_read', n, 'wrong_field_count', bad_fields, 'amount_unparsed', bad_amt, 'usaid_no_category', no_cat,
          'latest_date', latest)


if __name__ == '__main__':
    main()
