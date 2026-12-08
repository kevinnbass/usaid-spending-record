#!/usr/bin/env python3
"""Rebuild record/figure_record.tsv (every number, name and sentence drawn on figure.png and figure_2.png) from the
tables in record/pass/ and the sentences in record/texts.tsv. Paths are relative to the entry's root.

Usage (from the entry's root):  python3 build/make_record.py [--out FILE]
Writes record/figure_record.tsv by default. Every value is recomputed here; nothing is copied from the figure.
Amounts are obligations for activities USAID managed (the file's Managing Agency Acronym "USAID"), fiscal years 2001
to 2025, in the dollars of each year, from the complete file the site built on September 2, 2026 (source S1).
"""
import csv
import re
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

FIRST, LAST = 2001, 2025
BN, MN = Decimal(10) ** 9, Decimal(10) ** 6
P = 'record/pass/'
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'record/figure_record.tsv'
ROWS = []


def rec(rid, value, display, what, source):
    ROWS.append((rid, str(value), display, what, source))


def bn1(v):
    return '$%s billion' % (Decimal(v) / BN).quantize(Decimal('0.1'), ROUND_HALF_UP)


def mn1(v):
    if Decimal(v) == 0:
        return '$0'
    if abs(Decimal(v)) >= BN:
        return '$%s billion' % (Decimal(v) / BN).quantize(Decimal('0.01'), ROUND_HALF_UP)
    return '$%s million' % (Decimal(v) / MN).quantize(Decimal('0.1'), ROUND_HALF_UP)


def pct0(n, d):
    return int((Decimal(n) * 100 / Decimal(d)).quantize(Decimal('1'), ROUND_HALF_UP))


def pct2(n, d):
    return (Decimal(n) * 100 / Decimal(d)).quantize(Decimal('0.01'), ROUND_HALF_UP)


def tsv(name, **kw):
    with open(P + name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t', **kw))


def inspan(fy):
    return fy.isdigit() and FIRST <= int(fy) <= LAST


def years(ys):
    return ' and '.join(', '.join(str(y) for y in ys[:-1]).split(', ') + [str(ys[-1])]) if len(ys) > 1 else str(ys[0])


TEXT = {r['id']: r for r in csv.DictReader(open('record/texts.tsv', newline='', encoding='utf-8'), delimiter='\t')}
SRC = {l.split('\t')[0]: l.rstrip('\n').split('\t')[1] for l in open(P + 'source.txt', encoding='utf-8')}
SUM = {l.split('\t')[0]: l.rstrip('\n').split('\t')[1] for l in open(P + 'pass_summary.txt', encoding='utf-8')}


def main():
    rec('src.sha256', SRC['sha256'], SRC['sha256'], 'sha256 of the complete file', 'S1')
    rec('src.build_date', '2026-09-02', 'September 2, 2026', 'the build of the complete file (Last-Modified: %s)'
        % SRC['last_modified'], 'S1')
    assert SRC['last_modified'].startswith('Wed, 02 Sep 2026')
    rec('src.rows', SUM['rows_read'], '{:,}'.format(int(SUM['rows_read'])), 'rows read from the complete file', 'S1')
    ld = SUM['latest_transaction_date_in_file']
    rec('src.latest_date', ld, '%s %d, %s' % (['January', 'February', 'March', 'April', 'May', 'June', 'July',
                                               'August', 'September', 'October', 'November', 'December'][int(ld[5:7]) - 1],
                                              int(ld[8:10]), ld[:4]), 'latest Transaction Date in the file', 'S1')
    cat_rows = tsv('agg_usaid_cat.tsv')
    o = [r for r in cat_rows if r['transaction_type'] == 'Obligations']
    y00 = sum(Decimal(r['current_dollars']) for r in o if r['fiscal_year'] == '2000')
    s00 = sum(Decimal(r['current_dollars']) for r in o if r['fiscal_year'] == '2000' and r['us_sector_id'] == '25')
    rec('yr.2000.obl', y00, bn1(y00), 'FY2000 obligations (not drawn: before the complete span)', 'S1')
    rec('yr.2000.s25_pct', pct2(s00, y00), '%d%%' % pct0(s00, y00), 'FY2000 share filed under US Sector 25', 'S1')
    n27 = sum(int(r['rows']) for r in cat_rows if r['fiscal_year'] == '2027')
    rec('yr.2027.rows', n27, str(n27), 'FY2027 rows', 'S1')
    cat, cname, sec, sname, scat = defaultdict(Decimal), {}, defaultdict(Decimal), {}, {}
    ycat, ys25 = defaultdict(Decimal), defaultdict(Decimal)
    for r in o:
        if not inspan(r['fiscal_year']):
            continue
        v = Decimal(r['current_dollars'])
        cat[r['us_category_id']] += v
        cname[r['us_category_id']] = r['us_category_name']
        sec[r['us_sector_id']] += v
        sname[r['us_sector_id']] = r['us_sector_name']
        scat[r['us_sector_id']] = r['us_category_id']
        ycat[(int(r['fiscal_year']), r['us_category_id'])] += v
        if r['us_sector_id'] == '25':
            ys25[int(r['fiscal_year'])] += v
    tot = sum(cat.values())
    Y = list(range(FIRST, LAST + 1))
    rec('span.first', FIRST, str(FIRST), 'first fiscal year drawn', 'S1')
    rec('span.last', LAST, str(LAST), 'last fiscal year drawn', 'S1')
    rec('span.ncat', len(cat), str(len(cat)), 'US Categories with obligations FY%d-FY%d' % (FIRST, LAST), 'S1')
    rec('span.ncat_other', len(cat) - 1, str(len(cat) - 1), 'categories other than Humanitarian Assistance', 'S1')
    rec('tot.obl', tot, bn1(tot), 'obligations FY%d-FY%d, all categories' % (FIRST, LAST), 'S1')
    order = sorted(cat, key=lambda k: -cat[k])
    for rank, k in enumerate(order, 1):
        rec('cat.%s.name' % k, cname[k], cname[k], 'US Category %s as printed' % k, 'S1')
        rec('cat.%s.obl' % k, cat[k], bn1(cat[k]) if cat[k] >= BN / 10 else mn1(cat[k]), 'obligations, %s' % cname[k], 'S1')
        p0 = pct0(cat[k], tot)
        rec('cat.%s.share' % k, pct2(cat[k], tot), '%d%%' % p0 if p0 >= 1 else 'less than 0.01%' if
            pct2(cat[k], tot) < Decimal('0.01') else '<1%', 'share of all obligations, %s' % cname[k], 'S1')
        rec('cat.%s.rank' % k, rank, str(rank), 'rank by obligations', 'S1')
    ha = [k for k in cat if cname[k] == 'Humanitarian Assistance'][0]
    rec('ha.id', ha, ha, 'US Category id of Humanitarian Assistance', 'S1')
    lc = pct0(cat[order[0]], tot)
    rec('largest.cents', lc, '%d cents' % lc, 'cents of every dollar under the largest category (%s)' % cname[order[0]], 'S1')
    rec('largest.id', order[0], cname[order[0]], 'the largest US Category', 'S1')
    for k in sorted(sec, key=lambda s: (scat[s], -sec[s])):
        rec('sec.%s.name' % k, sname[k], sname[k], 'US Sector %s as printed' % k, 'S1')
        rec('sec.%s.obl' % k, sec[k], bn1(sec[k]) if abs(sec[k]) >= BN / 10 else mn1(sec[k]), 'obligations, US Sector %s'
            % sname[k], 'S1')
        rec('sec.%s.cat' % k, scat[k], cname[scat[k]], 'category of US Sector %s' % k, 'S1')
    ed = scat['25']
    rec('ed.rest', cat[ed] - sec['25'], bn1(cat[ed] - sec['25']), '%s without US Sector 25' % cname[ed], 'S1')
    for y in Y:
        t = sum(v for (f, k), v in ycat.items() if f == y)
        rec('yr.%d.tot' % y, t, bn1(t), 'FY%d obligations' % y, 'S1')
        for k in order:
            rec('yr.%d.cat.%s' % (y, k), ycat[(y, k)], bn1(ycat[(y, k)]), 'FY%d obligations, %s' % (y, cname[k]), 'S1')
        rec('yr.%d.s25' % y, ys25[y], bn1(ys25[y]), 'FY%d obligations, US Sector 25' % y, 'S1')
        rec('yr.%d.ha_share' % y, pct2(ycat[(y, ha)], t), '%d%%' % pct0(ycat[(y, ha)], t),
            'FY%d Humanitarian Assistance share' % y, 'S1')
    sh = [(ycat[(y, ha)] / sum(v for (f, k), v in ycat.items() if f == y), y) for y in Y]
    rec('ha.low.fy', min(sh)[1], 'FY%d' % min(sh)[1], 'year of the lowest Humanitarian Assistance share', 'S1')
    rec('ha.high.fy', max(sh)[1], 'FY%d' % max(sh)[1], 'year of the highest Humanitarian Assistance share', 'S1')
    ukr, s25c = defaultdict(Decimal), defaultdict(Decimal)
    for r in tsv('agg_usaid_sector25_country.tsv'):
        if r['transaction_type'] == 'Obligations' and inspan(r['fiscal_year']):
            if int(r['fiscal_year']) >= 2022:
                s25c[r['country_name']] += Decimal(r['current_dollars'])
            if r['country_name'] == 'Ukraine':
                ukr[int(r['fiscal_year'])] += Decimal(r['current_dollars'])
    u = sum(ukr[y] for y in (2022, 2023, 2024, 2025))
    rec('ukr.s25', u, bn1(u), 'obligations FY2022-FY2025, US Sector 25, Country Name "Ukraine"', 'S1')
    rec('s25.2022_2025', sum(s25c.values()), bn1(sum(s25c.values())), 'obligations FY2022-FY2025, US Sector 25', 'S1')
    for y in (2022, 2023, 2024, 2025):
        rec('ukr.s25.%d' % y, ukr[y], bn1(ukr[y]), 'FY%d, US Sector 25, Ukraine' % y, 'S1')
    drg = [k for k in cname if cname[k] == 'Democracy, Human Rights, and Governance'][0]
    drg_secs = sorted({(r['us_sector_id'], r['us_sector_name']) for r in tsv('agg_all_sector.tsv')
                       if r['us_category_id'] == drg}, key=lambda x: int(x[0]))
    rec('drg.nsec', len(drg_secs), str(len(drg_secs)), 'US Sectors filed under %s (all agencies, all years)' % cname[drg], 'S1')
    for sid, sn in drg_secs:
        if sid not in sec:
            rec('sec.%s.name' % sid, sn, sn, 'US Sector %s as printed (no USAID-managed row)' % sid, 'S1')
            rec('sec.%s.obl' % sid, 0, '$0', 'obligations, US Sector %s: no USAID-managed row' % sn, 'S1')
    p, pname = defaultdict(Decimal), set()
    for r in tsv('agg_usaid_15153.tsv'):
        if r['transaction_type'] == 'Obligations' and inspan(r['fiscal_year']):
            p[r['us_sector_name']] += Decimal(r['current_dollars'])
            pname.add(r['purpose_name'])
    pt = sum(p.values())
    rec('p15153.name', ' / '.join(sorted(pname)), ' / '.join(sorted(pname)), 'International Purpose Name of code 15153', 'S1')
    rec('p15153.obl', pt, bn1(pt), 'obligations, purpose code 15153', 'S1')
    rec('p15153.share', pct2(pt, tot), '%s%%' % pct2(pt, tot), 'share of all obligations, purpose code 15153', 'S1')
    two = p['Civil Society'] + p['Good Governance']
    rec('p15153.in_cs_gg', pct2(two, pt), '%s%%' % pct2(two, pt).quantize(Decimal('0.1')),
        'share of code 15153 under Civil Society and Good Governance', 'S1')
    # the sector's own rows (US Sector 25, FY2001-FY2025), with the activities' words
    s25 = [r for r in tsv('s25_rows.tsv', quoting=csv.QUOTE_NONE) if inspan(r['Fiscal Year'])]
    for r in s25:
        r['usd'] = Decimal(r['current_dollars'])
    assert sum(r['usd'] for r in s25) == sec['25']
    words = lambda r: ' '.join((r['Activity Name'], r['Activity Description'], r['International Purpose Name']))
    form = [r'budget\s*support', r'direct\s+budget\s+support', r'budgetary\s+support', r'cash\s*transfer',
            r'budget(?:ary)?\s+assistance']
    rxf = '|'.join('(?:%s)' % x for x in form)
    mt = [r for r in s25 if re.search(rxf, words(r), re.I)]
    X = sum(r['usd'] for r in mt)
    rec('bs.b.s25.matched', X, bn1(X), 'US Sector 25 dollars whose activity name, description or purpose name says '
        'budget support, direct budget support, budgetary support, cash transfer or budget assistance', 'S1')
    for lab, rx in (('budget_support', form[0]), ('cash_transfer', form[3])):
        mm = [r for r in s25 if re.search(rx, words(r), re.I)]
        v = sum(r['usd'] for r in mm)
        rec('bs.b.s25.%s' % lab, v, '%s; %d rows; %s%%' % (bn1(v), sum(int(r['rows']) for r in mm), pct2(v, sec['25'])),
            'US Sector 25 dollars whose words say %s' % lab.replace('_', ' '), 'S1')
    mts = sorted(mt, key=lambda r: -r['usd'])
    t2 = mts[1]
    rec('bs.b.top.2', t2['usd'], bn1(t2['usd']), 'second largest matched line: FY%s, %s, partner %s, "%s"' % (
        t2['Fiscal Year'], t2['Country Name'], t2['Implementing Partner Name'], t2['Activity Name']), 'S1')
    share = pct2(X, sec['25'])
    branch = 'covers' if share >= 90 else 'part' if share > 0 else 'neither'
    rec('bs.branch', branch, branch, 'the matched share is %s%%: the activities say it of part of the sector' % share, 'S1')
    g = TEXT['bs.gloss.both']['value'].replace('[X]', bn1(X))
    rec('bs.gloss.both', g, g, 'the gloss on US Sector 25, X from bs.b.s25.matched', 'S3')
    uk = [r for r in s25 if r['Country Name'] == 'Ukraine' and 2022 <= int(r['Fiscal Year']) <= 2025]
    TU = sum(r['usd'] for r in uk)
    assert TU == u
    part = defaultdict(Decimal)
    for r in uk:
        part[r['Implementing Partner Name']] += r['usd']
    top = max(part, key=lambda k: part[k])
    rec('bs.c.name', top, top, 'the partner of the Ukraine FY2022-FY2025 dollars of US Sector 25, as the file prints it', 'S1')
    rec('bs.c.wbg', part[top], bn1(part[top]), 'of them, with that partner', 'S1')
    wh = sum(v for k, v in part.items() if 'Redacted' in k)
    rec('bs.c.withheld', wh, mn1(wh), 'of them, with the partner\'s name withheld ("... Redacted")', 'S1')
    rec('bs.c.withheld_pct', pct2(wh, TU), '%s%%' % pct2(wh, TU), 'share withheld', 'S1')
    act = defaultdict(Decimal)
    meta = {}
    for r in s25:
        if r['Fiscal Year'] == '2023':
            act[r['Activity ID']] += r['usd']
            meta[r['Activity ID']] = r
    a = max(act, key=lambda k: act[k])
    rec('act4.2023.obl', act[a], bn1(act[a]), 'FY2023 obligations of US Sector 25\'s largest activity that year '
        '(Activity ID %s)' % a, 'S1')
    rec('act4.name', meta[a]['Activity Name'], meta[a]['Activity Name'], 'its Activity Name', 'S1')
    ph = TEXT['act4.desc']['value']
    assert ph in meta[a]['Activity Description']
    rec('act4.desc', ph, ph, 'words of its Activity Description', 'S1')
    rec('act4.gt_ha', 'yes' if act[a] > ycat[(2023, ha)] else 'no', 'yes' if act[a] > ycat[(2023, ha)] else 'no',
        'it exceeds all of Humanitarian Assistance in FY2023', 'S1')
    # the comparisons of the year chart and the bracket
    rec('r4.span.nyears', len(Y), str(len(Y)), 'fiscal years drawn', 'S1')
    gt = [y for y in Y if ys25[y] > ycat[(y, ha)]]
    rec('r4.gt_ha.n', len(gt), str(len(gt)), 'years in which US Sector 25 exceeds all of Humanitarian Assistance', 'S1')
    rec('r4.gt_ha.years', ','.join(map(str, gt)), years(gt), 'those years', 'S1')
    gu = [y for y in Y if ukr[y] > ycat[(y, ha)]]
    rec('r4.ukr_gt_ha.years', ','.join(map(str, gu)), years(gu), 'years in which its Ukraine dollars alone exceed all '
        'of Humanitarian Assistance', 'S1')
    ps = cat['8']
    three = cat['4'] + cat['1'] + cat['6']
    rec('r4.ps3.obl', three, bn1(three), 'Education and Social Services, Peace and Security and Environment together', 'S1')
    rec('r4.ps3.lt_ps', 'yes' if three < ps else 'no', 'yes' if three < ps else 'no', 'the three are less than '
        'Program Support', 'S1')
    pc = pct0(ps, tot)
    rec('r4.ps.cents', pc, '%d cents' % pc, 'cents of every dollar under Program Support', 'S1')
    hl = [k for k in cat if cname[k] == 'Health'][0]
    gh = [y for y in Y if ys25[y] > ycat[(y, hl)]]
    rec('r4.gt_health.years', ','.join(map(str, gh)), years(gh), 'years in which US Sector 25 exceeds all of Health', 'S1')
    rec('bs.c.wbg_pct', pct2(part[top], TU), '%s%%' % pct2(part[top], TU), 'share of the Ukraine FY2022-FY2025 dollars '
        'of US Sector 25 with that partner', 'S1')
    # sentences (record/texts.tsv)
    for k in ('q.required', 'q.ruling.label', 'q.ruling.largest', 'q.ruling.ps_gloss', 'q.site.pre2001'):
        t = TEXT[k]['value'].replace('[first]', str(FIRST)).replace('[last]', str(LAST))
        rec(k, t, t, TEXT[k]['what'], TEXT[k]['source_id'])
    w = TEXT['q.ruling.withheld']['value'].replace('[share]', '%s%%' % pct2(wh, TU))
    rec('q.ruling.withheld', w, w, TEXT['q.ruling.withheld']['what'], TEXT['q.ruling.withheld']['source_id'])
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        wr = csv.writer(f, delimiter='\t', lineterminator='\n')
        wr.writerow(['id', 'value', 'display', 'what', 'source_id'])
        wr.writerows(sorted(ROWS))
    print('make_record: %d rows -> %s' % (len(ROWS), OUT))


if __name__ == '__main__':
    main()
