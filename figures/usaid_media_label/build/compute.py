#!/usr/bin/env python3
"""compute.py: every number and string the two images draw, into record/record.tsv and record/tables/*.tsv.

  python -I -B build/compute.py [OUT_DIR]      (OUT_DIR defaults to the entry itself; OUT_DIR/record/ is created)

Reads only record/inputs/ of this entry (made by build/extract.py from source F1, plus files_awards.tsv and
files_award_pages.tsv for the two award-number tags, sources A1 and D1). Writes OUT_DIR/record/record.tsv (columns: id,
value, display, what, source, quote) and OUT_DIR/record/tables/*.tsv. Removes nothing.
"""
import csv
import inspect
import os
import re
import sys
from collections import defaultdict
from decimal import Decimal

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASS = os.path.join(ENTRY, 'record', 'inputs')
HERE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ENTRY
CAT = os.path.join(PASS, 'files_awards.tsv')
SRC = 'F1 via record/inputs/'
FY0, FY1 = 2001, 2025
PURPOSE = '15153'
csv.field_size_limit(1 << 30)

REC = []


def rec(rid, value, display, what, source, quote=''):
    line = inspect.currentframe().f_back.f_lineno
    assert all(r[0] != rid for r in REC), rid
    REC.append((rid, str(value), display, what, source, quote, 'compute.py:%d' % line))


def inyears(y):
    return y.isdigit() and FY0 <= int(y) <= FY1


def amt(s):
    return Decimal(0) if s in ('', 'NULL') else Decimal(s)


def bil(v, nd=2):
    if Decimal(v) == 0:
        return '$0'
    return '$%.*f billion' % (nd, Decimal(v) / Decimal(10) ** 9)


def mil(v):
    v = Decimal(v)
    return ('-' if v < 0 else '') + '$%.1fM' % (abs(v) / Decimal(10) ** 6)


def pct(a, b, nd=1):
    return '%.*f%%' % (nd, Decimal(a) * 100 / Decimal(b))


def tsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_table(name, head, rows):
    os.makedirs(HERE + '/record/tables', exist_ok=True)
    with open(HERE + '/record/tables/' + name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(head)
        for r in rows:
            w.writerow(r)


def main():
    # ---- the source and the totals ----------------------------------------------------------------------------------
    summ = dict(l.rstrip('\n').split('\t') for l in open(PASS + '/source_check.tsv', encoding='utf-8'))
    sha = summ['sha256']
    rec('src.sha256', sha, sha[:8], 'sha256 of the complete file, read by build/extract.py', SRC + 'source_check.tsv')
    rec('src.rows', summ['rows_read'], '{:,}'.format(int(summ['rows_read'])), 'rows read by build/extract.py',
        SRC + 'source_check.tsv')
    rec('src.date', '2026-09-02', 'September 2, 2026', 'the date the site built the file (HTTP Last-Modified)',
        'F1 (the HTTP header of the download)',
        'Last-Modified: Wed, 02 Sep 2026 17:40:59 GMT')
    rec('span.first', FY0, str(FY0), 'first fiscal year drawn', 'the period chosen for the figure')
    rec('span.last', FY1, str(FY1), 'last fiscal year drawn', 'the period chosen for the figure')

    tot = sum(amt(r['current_dollars']) for r in tsv(PASS + '/usaid_obl_fy.tsv') if inyears(r['fiscal_year']))
    print('total USAID-managed obligations FY2001-FY2025: %s' % tot)
    rec('tot.usaid', tot, bil(tot, 1), 'USAID-managed obligations FY2001-FY2025, all labels', SRC + 'usaid_obl_fy.tsv')

    # ---- every US Sector of the category Democracy, Human Rights, and Governance -----------------------------------
    names = {}
    for r in tsv(PASS + '/us_category_2_sector_names.tsv'):
        names[r['us_sector_id']] = r['us_sector_name']
    drg = defaultdict(Decimal)
    catname = ''
    for r in tsv(PASS + '/usaid_obl_cat_sector.tsv'):
        if inyears(r['fiscal_year']) and r['us_category_id'] == '2':
            catname = r['us_category_name']
            drg[r['us_sector_id']] += amt(r['current_dollars'])
            names[r['us_sector_id']] = r['us_sector_name']
    drg_tot = sum(drg.values())
    rec('drg.name', catname, catname, 'the US Category, as the file prints it', SRC + 'usaid_obl_cat_sector.tsv')
    rec('drg.total', drg_tot, bil(drg_tot, 1), 'USAID-managed obligations FY2001-FY2025 in the category',
        SRC + 'usaid_obl_cat_sector.tsv')
    rec('drg.share_usaid', '%.4f' % (drg_tot * 100 / tot), pct(drg_tot, tot, 1), 'the category\'s share of all '
        'USAID-managed obligations', 'drg.total / tot.usaid')
    trows = []
    for i, sid in enumerate(sorted(names, key=lambda s: -drg.get(s, 0)), 1):
        v = drg.get(sid, Decimal(0))
        rec('drg.s%d.name' % i, sid, names[sid], 'US Sector %s of the category' % sid, SRC + 'usaid_obl_cat_sector.tsv'
            ' and us_category_2_sector_names.tsv (names, all agencies)')
        rec('drg.s%d.obl' % i, v, bil(v, 1), 'its USAID-managed obligations FY2001-FY2025', SRC + 'usaid_obl_cat_sector.tsv')
        trows.append((sid, names[sid], v))
    media_in_us_sector = [n for s, n, v in trows if re.search(r'\b(media|information)\b', n, re.I)]
    rec('drg.media_named_sectors', len(media_in_us_sector), str(len(media_in_us_sector)),
        'US Sectors of the category whose name holds the word media or information', SRC + 'usaid_obl_cat_sector.tsv')
    write_table('drg_sectors.tsv', ['us_sector_id', 'us_sector_name', 'usaid_obligations_fy2001_2025'], trows)

    # ---- every label of the file that names media or information (US Sector, International Sector or Purpose) ----
    lab = defaultdict(Decimal)
    for r in tsv(PASS + '/usaid_obl_purpose_media.tsv'):
        if not inyears(r['fiscal_year']):
            continue
        for kind, code, name in (('International Purpose', r['intl_purpose_code'], r['intl_purpose_name']),
                                 ('International Sector', r['intl_sector_code'], r['intl_sector_name']),
                                 ('US Sector', '', r['us_sector_name'])):
            if re.search(r'\b(media|information)\b', name, re.I):
                lab[(kind, code, name)] += amt(r['current_dollars'])
    lrows = sorted(lab.items(), key=lambda x: -x[1])
    for i, ((kind, code, name), v) in enumerate(lrows, 1):
        rec('lab.%d' % i, v, '%s %s "%s": %s' % (kind, code, name, mil(v)), 'a label of the file whose name holds '
            'media or information, USAID-managed obligations FY2001-FY2025', SRC + 'usaid_obl_purpose_media.tsv')
    write_table('media_labels.tsv', ['kind', 'code', 'name', 'usaid_obligations_fy2001_2025'],
                [(k[0], k[1], k[2], v) for k, v in lrows])
    r22030 = [v for (k, c, n), v in lrows if c == '22030']
    rec('lab.22030', r22030[0], mil(r22030[0]), 'International Purpose 22030 "Radio/television/print media" (filed '
        'under the US Sector Infrastructure), USAID-managed obligations FY2001-FY2025', SRC + 'usaid_obl_purpose_media.tsv')
    r22030name = [n for (k, c, n), v in lrows if c == '22030'][0]
    rec('lab.22030.name', r22030name, r22030name, 'its name as the file prints it', SRC + 'usaid_obl_purpose_media.tsv')

    # ---- the label drawn: International Purpose 15153 -------------------------------------------------------------
    with open(PASS + '/rows_15153.csv', newline='', encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f) if r['International Purpose Code'] == PURPOSE and
                r['Transaction Type Name'] == 'Obligations' and r['Managing Agency Acronym'] == 'USAID' and
                inyears(r['Fiscal Year'])]
    pname = rows[0]['International Purpose Name']
    assert all(r['International Purpose Name'] == pname for r in rows)
    isec = sorted({(r['International Sector Code'], r['International Sector Name']) for r in rows})
    M = sum(amt(r['Current Dollar Amount']) for r in rows)
    check_m = sum(v for (k, c, n), v in lrows if c == PURPOSE)
    assert M == check_m, (M, check_m)
    S = SRC + 'rows_15153.csv (purpose 15153, Obligations, FY2001-FY2025)'
    rec('m.code', PURPOSE, PURPOSE, 'International Purpose Code', S)
    rec('m.name', pname, pname, 'International Purpose Name, as the file prints it', S)
    rec('m.isector', isec[0][1], isec[0][1], 'International Sector Name of every such row (%d distinct)' % len(isec), S)
    rec('m.rows', len(rows), '{:,}'.format(len(rows)), 'obligation rows', S)
    rec('m.total', M, bil(M, 2), 'USAID-managed obligations FY2001-FY2025 under the label', S)
    rec('m.total_exact', M, '${:,}'.format(M), 'the same, to the dollar', S)
    rec('m.share_usaid', '%.4f' % (M * 100 / tot), pct(M, tot, 2), 'share of all USAID-managed obligations', 'm.total / '
        'tot.usaid')
    neg = [r for r in rows if amt(r['Current Dollar Amount']) < 0]
    rec('m.neg_rows', len(neg), str(len(neg)), 'rows with a negative amount (deobligations), netted in every sum', S)
    rec('m.neg_sum', sum(amt(r['Current Dollar Amount']) for r in neg), mil(sum(amt(r['Current Dollar Amount'])
                                                                              for r in neg)), 'their sum', S)
    byus = defaultdict(Decimal)
    for r in rows:
        byus[(r['US Category Name'], r['US Sector Name'])] += amt(r['Current Dollar Amount'])
    in_drg = sum(v for (c, s), v in byus.items() if c == catname)
    rec('m.in_drg', in_drg, bil(in_drg, 2), 'of it, filed under a US Sector of the category %s' % catname, S)
    rec('m.in_drg_pct', '%.4f' % (in_drg * 100 / M), pct(in_drg, M, 1), 'share of the label filed in that category', S)
    rec('m.share_drg', '%.4f' % (in_drg * 100 / drg_tot), pct(in_drg, drg_tot, 1), 'the in-category part as a share of '
        'the category\'s obligations', 'm.in_drg / drg.total')
    for i, ((c, s), v) in enumerate(sorted(byus.items(), key=lambda x: -x[1]), 1):
        rec('m.us%d' % i, v, '%s (%s): %s' % (s, c, mil(v)), 'the label\'s dollars by US Sector', S)
    cs_gg = byus.get((catname, 'Civil Society'), 0) + byus.get((catname, 'Good Governance'), 0)
    rec('m.cs_gg_pct', '%.4f' % (cs_gg * 100 / M), pct(cs_gg, M, 1), 'share filed under Civil Society or Good '
        'Governance', S)

    # by year, and the US Sector the label sits under each year (a test for a revision of the framework)
    fy = defaultdict(Decimal)
    fyus = defaultdict(Decimal)
    for r in rows:
        fy[int(r['Fiscal Year'])] += amt(r['Current Dollar Amount'])
        fyus[(int(r['Fiscal Year']), r['US Sector Name'])] += amt(r['Current Dollar Amount'])
    cs_all = defaultdict(Decimal)
    for r in tsv(PASS + '/usaid_obl_cat_sector.tsv'):
        if inyears(r['fiscal_year']) and r['us_category_id'] == '2':
            cs_all[(int(r['fiscal_year']), r['us_sector_name'])] += amt(r['current_dollars'])
    yrows = []
    for y in range(FY0, FY1 + 1):
        rec('y.%d' % y, fy[y], mil(fy[y]), 'the label\'s obligations in fiscal year %d' % y, S)
        yrows.append((y, fy[y], fyus[(y, 'Civil Society')], fyus[(y, 'Good Governance')],
                      cs_all[(y, 'Civil Society')], cs_all[(y, 'Good Governance')]))
    write_table('years.tsv', ['fiscal_year', 'label_15153', 'label_under_civil_society', 'label_under_good_governance',
                              'us_sector_civil_society_all', 'us_sector_good_governance_all'], yrows)
    peak = max(fy, key=lambda y: fy[y])
    rec('y.peak', peak, str(peak), 'the fiscal year with the most obligations under the label', S)
    rec('y.peak_amt', fy[peak], mil(fy[peak]), 'its obligations', S)
    rec('y.peak_pct', '%.4f' % (fy[peak] * 100 / M), pct(fy[peak], M, 1), 'its share of the 25 years', S)
    p3 = fy[2022] + fy[2023] + fy[2024]
    rec('y.2224', p3, mil(p3), 'fiscal years 2022, 2023 and 2024 together', S)
    rec('y.2224_pct', '%.4f' % (p3 * 100 / M), pct(p3, M, 1), 'their share of the 25 years', S)
    early = sum(fy[y] for y in range(2001, 2007))
    rec('y.0106', early, mil(early), 'fiscal years 2001 to 2006 together', S)
    elem = sorted({int(r['Fiscal Year']) for r in rows if r['Activity Name'] == 'Media Freedom and Freedom of Information'})
    rec('y.elem_first', elem[0], str(elem[0]), 'first fiscal year with rows named "Media Freedom and Freedom of '
        'Information" (framework-element rows, project number 2.4.2)', S)
    # the switch of US Sector (Civil Society -> Good Governance)
    sw = min(y for y in range(FY0, FY1 + 1) if fyus[(y, 'Good Governance')] > fyus[(y, 'Civil Society')])
    rec('y.switch', sw, str(sw), 'first fiscal year in which more of the label is filed under the US Sector Good '
        'Governance than under Civil Society (before: Civil Society)', S)
    rec('y.switch_cs_before', fyus[(sw - 1, 'Civil Society')], mil(fyus[(sw - 1, 'Civil Society')]),
        'the label under Civil Society the year before', S)
    rec('y.switch_gg_after', fyus[(sw, 'Good Governance')], mil(fyus[(sw, 'Good Governance')]),
        'the label under Good Governance that year', S)

    # ---- partners ---------------------------------------------------------------------------------------------------
    def pclass(r):
        n = r['Implementing Partner Name']
        if 'Redacted' in n:
            return 'withheld'
        if n in ('', 'NULL') or n.endswith(' Other'):
            return 'unnamed'
        if r['Implementing Partner Sub-category Name'] == 'Government - United States':
            return 'usgov'
        return 'named'
    pa = defaultdict(Decimal)
    pcl = {}
    pcat = {}
    for r in rows:
        k = r['Implementing Partner Name']
        pa[k] += amt(r['Current Dollar Amount'])
        c = pclass(r)
        assert pcl.get(k, c) == c, k
        pcl[k] = c
        pcat[k] = r['Implementing Partner Sub-category Name']
    named = sorted([k for k in pa if pcl[k] == 'named'], key=lambda k: (-pa[k], k))
    SP = S + ', column Implementing Partner Name'
    rec('p.named_n', len(named), str(len(named)), 'distinct partner names that name a body (not withheld, not '
        '"Other", not a U.S. government entity)', SP)
    prow = []
    for i, k in enumerate(named[:30], 1):
        rec('p.%02d.name' % i, k, k, 'partner rank %d, name as the file prints it' % i, SP)
        rec('p.%02d.amt' % i, pa[k], mil(pa[k]), 'its obligations under the label', SP)
        rec('p.%02d.pct' % i, '%.4f' % (pa[k] * 100 / M), pct(pa[k], M, 1), 'its share of the label', SP)
        prow.append(('rank', i, k, pcat[k], pa[k]))
    rest = named[30:]
    rv = sum(pa[k] for k in rest)
    rec('p.rest.n', len(rest), str(len(rest)), 'named partners below the 30 largest', SP)
    rec('p.rest.amt', rv, mil(rv), 'their obligations together', SP)
    rec('p.rest.pct', '%.4f' % (rv * 100 / M), pct(rv, M, 1), 'their share', SP)
    for k in rest:
        prow.append(('rest', '', k, pcat[k], pa[k]))
    top5 = sum(pa[k] for k in named[:5])
    rec('p.top5.amt', top5, mil(top5), 'the 5 largest named partners together', SP)
    rec('p.top5.pct', '%.4f' % (top5 * 100 / M), pct(top5, M, 1), 'their share of the label', SP)
    top2 = sum(pa[k] for k in named[:2])
    rec('p.top2.amt', top2, mil(top2), 'the 2 largest named partners together', SP)
    rec('p.top2.pct', '%.4f' % (top2 * 100 / M), pct(top2, M, 1), 'their share of the label', SP)
    for cl, what in (('withheld', 'names withheld by the government (the file prints "... Redacted")'),
                     ('unnamed', 'left unnamed (the file prints a class ending "Other")'),
                     ('usgov', 'U.S. government entities in the partner column')):
        ks = sorted([k for k in pa if pcl[k] == cl], key=lambda k: (-pa[k], k))
        v = sum(pa[k] for k in ks)
        rec('p.%s.amt' % cl, v, mil(v), 'obligations whose partner is %s' % what, SP, '; '.join(ks))
        rec('p.%s.pct' % cl, '%.4f' % (v * 100 / M), pct(v, M, 1), 'their share of the label', SP)
        rec('p.%s.n' % cl, len(ks), str(len(ks)), 'distinct labels of that kind', SP)
        for j, k in enumerate(ks, 1):
            prow.append((cl, '', k, pcat[k], pa[k]))
            rec('p.%s.%d.name' % (cl, j), k, k, 'a partner label of that kind, as the file prints it', SP)
            rec('p.%s.%d.amt' % (cl, j), pa[k], mil(pa[k]), 'its obligations under the label', SP)
    write_table('partners.tsv', ['class', 'rank', 'implementing_partner_name', 'sub_category', 'obligations'], prow)
    assert sum(r[4] for r in prow) == M

    # ---- countries --------------------------------------------------------------------------------------------------
    ca = defaultdict(Decimal)
    for r in rows:
        ca[r['Country Name']] += amt(r['Current Dollar Amount'])
    cs = sorted(ca, key=lambda k: (-ca[k], k))
    SC = S + ', column Country Name'
    rec('c.n', len(cs), str(len(cs)), 'distinct Country Name values (countries, regions and "World")', SC)
    crow = []
    for i, k in enumerate(cs[:30], 1):
        rec('c.%02d.name' % i, k, k, 'place rank %d, as the file prints it' % i, SC)
        rec('c.%02d.amt' % i, ca[k], mil(ca[k]), 'its obligations under the label', SC)
        rec('c.%02d.pct' % i, '%.4f' % (ca[k] * 100 / M), pct(ca[k], M, 1), 'its share', SC)
        crow.append(('rank', i, k, ca[k]))
    crest = cs[30:]
    cv = sum(ca[k] for k in crest)
    rec('c.rest.n', len(crest), str(len(crest)), 'places below the 30 largest', SC)
    rec('c.rest.amt', cv, mil(cv), 'their obligations together', SC)
    rec('c.rest.pct', '%.4f' % (cv * 100 / M), pct(cv, M, 1), 'their share', SC)
    for k in crest:
        crow.append(('rest', '', k, ca[k]))
    nosingle = sorted([k for k in ca if k == 'World' or k.endswith(' Region')], key=lambda k: -ca[k])
    nv = sum(ca[k] for k in nosingle)
    rec('c.nosingle.amt', nv, mil(nv), 'obligations filed to "World" or to a row whose name ends "Region" (no single '
        'country)', SC, '; '.join(nosingle))
    rec('c.nosingle.pct', '%.4f' % (nv * 100 / M), pct(nv, M, 1), 'their share', SC)
    rec('c.nosingle.n', len(nosingle), str(len(nosingle)), 'such rows', SC)
    write_table('countries.tsv', ['class', 'rank', 'country_name', 'obligations'], crow)
    assert sum(r[3] for r in crow) == M

    # ---- activities -------------------------------------------------------------------------------------------------
    cat_aw = {}
    for r in tsv(CAT):
        for a in re.split(r'[;, ]+', r['award_printed']):
            if a:
                cat_aw.setdefault(re.sub(r'[^A-Z0-9]', '', a.upper()), []).append(r)
    act = defaultdict(lambda: {'amt': Decimal(0), 'names': set(), 'c': defaultdict(Decimal), 'y': set(),
                               'p': set(), 'pn': set()})
    for r in rows:
        x = act[r['Activity ID']]
        v = amt(r['Current Dollar Amount'])
        x['amt'] += v
        x['names'].add(r['Activity Name'])
        x['c'][r['Country Name']] += v
        x['y'].add(int(r['Fiscal Year']))
        x['p'].add(r['Implementing Partner Name'])
        x['pn'].add(r['Activity Project Number'])
    acts = sorted(act, key=lambda k: (-act[k]['amt'], k))
    rec('a.n', len(acts), str(len(acts)), 'distinct Activity ID values under the label', S)
    SA = S + ', grouped by Activity ID'
    arow = []
    for i, k in enumerate(acts, 1):
        x = act[k]
        assert len(x['names']) == 1, k
        nm = next(iter(x['names']))
        cl = sorted(x['c'], key=lambda c: -x['c'][c])
        place = cl[0] if len(cl) == 1 else '%s and %d more places' % (cl[0], len(cl) - 1)
        yrs = '%d-%d' % (min(x['y']), max(x['y'])) if len(x['y']) > 1 else str(min(x['y']))
        partner = '; '.join(sorted(x['p']))
        pn = '; '.join(sorted(x['pn']))
        files = []
        for p in x['pn']:
            for cr in cat_aw.get(re.sub(r'[^A-Z0-9]', '', p.upper()), []):
                files.append(cr)
        arow.append((i, k, nm, place, yrs, partner, pn, x['amt'], '; '.join(sorted({c['activity_id'] for c in files}))))
        if i > 12:
            continue
        rec('a.%02d.id' % i, k, k, 'activity rank %d, its Activity ID' % i, SA)
        rec('a.%02d.name' % i, nm, nm, 'its Activity Name, as the file prints it', SA)
        rec('a.%02d.place' % i, place, place, 'its Country Name (the largest when several)', SA,
            '; '.join('%s %s' % (c, x['c'][c]) for c in cl))
        rec('a.%02d.years' % i, yrs, yrs, 'fiscal years with obligations under the label', SA)
        rec('a.%02d.partner' % i, partner, partner, 'its Implementing Partner Name, as the file prints it', SA)
        rec('a.%02d.amt' % i, x['amt'], mil(x['amt']), 'its obligations under the label', SA)
        rec('a.%02d.number' % i, pn, pn, 'its Activity Project Number, as the file prints it', SA)
        if files:
            num = pn
            cr = files[0]
            doc = cr['document']
            pg = None
            for pr in tsv(PASS + '/files_award_pages.tsv'):
                if pr['document'] == doc and pr['award_number'] == num:
                    pg, quote = int(pr['first_page_printing_it']), pr['line_printing_it']
                    break
            assert pg, (num, doc)
            rec('a.%02d.files' % i, num, 'named in the USAID Files: "%s", p. %d' % (cr['document_title'], pg),
                'the award number is printed in a document of the USAID Files whose row the catalogue carries '
                '(catalogue activity %s, row %s, grade "%s", tests %s)' % (cr['activity_id'], cr['row'], cr['grade'],
                                                                          cr['tests']),
                'D1 page %d (record/inputs/files_award_pages.tsv); A1 (record/inputs/files_awards.tsv)' % pg, quote)
    write_table('activities.tsv', ['rank', 'activity_id', 'activity_name', 'place', 'fiscal_years', 'partner',
                                   'project_number', 'obligations', 'catalogue_activity_ids_by_award_number'], arow)
    a2 = sum(act[k]['amt'] for k in acts[:2])
    tagged = [r for r in arow[:12] if r[8]]
    rec('a.top12_tagged', len(tagged), str(len(tagged)), 'of the 12 largest activities, those whose award number a '
        'catalogue row of the USAID Files carries', SA)
    rec('a.ukr', ca['Ukraine'], mil(ca['Ukraine']), 'Ukraine, all activities (equals c.01.amt)', SC)

    # ---- the foot's required sentences, filled -----------------------------------------------------------------------
    rec('q.foot', '', 'Categories are the U.S. government\'s own: ForeignAssistance.gov labels each activity with a US '
        'Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: '
        'money committed for activities USAID managed, fiscal years %d to %d, in the dollars of each year (not adjusted '
        'for inflation), from the file the site built on September 2, 2026.' % (FY0, FY1),
        'a sentence of the figure\'s foot (the wording the data\'s owner requires)', 'the figure\'s foot')
    wp = [x for x in REC if x[0] == 'p.withheld.pct'][0][2]
    rec('q.withheld', '', 'The government withholds the partner\'s name for %s of these dollars.' % wp,
        'a sentence of the figure\'s foot where partner names appear, the share = p.withheld.pct', 'the figure\'s foot')
    rec('q.label', '', 'These are the government\'s labels. A label says how an activity was filed, not what was done; '
        'the work described in the USAID Files is not all filed under these labels, and most money under them is other '
        'work.', 'a sentence of the figure\'s foot for purpose code 15153', 'the figure\'s foot')

    os.makedirs(HERE + '/record', exist_ok=True)
    with open(HERE + '/record/record.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['id', 'value', 'display', 'what', 'source', 'quote'])
        for r in REC:
            w.writerow(r[:6])
    print('compute: %d record rows; label %s "%s" %s (%s of USAID-managed); partners %d named; top5 %s; withheld %s; '
          'peak FY%s %s' % (len(REC), PURPOSE, pname, M, [x for x in REC if x[0] == 'm.share_usaid'][0][2], len(named),
                            [x for x in REC if x[0] == 'p.top5.pct'][0][2], wp, peak,
                            [x for x in REC if x[0] == 'y.peak_amt'][0][2]))


if __name__ == '__main__':
    main()
