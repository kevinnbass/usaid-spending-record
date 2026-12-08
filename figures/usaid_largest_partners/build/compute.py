#!/usr/bin/env python3
"""compute.py: every number of the figure of USAID's largest implementing partners, from the pass's tables, into record/.

Usage: python3 -I build/compute.py <pass_dir> <out_root>
Reads  <pass_dir>/agg_partner_cat.tsv, agg_partner_act.tsv, agg_usaid_year.tsv, pass_summary.txt (written by
       build/pass.py from source S1) and sources.tsv beside build/ (S1's sha256 and its server Last-Modified date).
Writes <out_root>/record/record.tsv (id, value, display, what, source, source_words, script_line), data.json (what
       build/build.py draws), MERGE_CANDIDATES.md, withheld_labels.tsv, LABELS_NOT_BODIES.tsv, partners_all.tsv.

Definitions (stated on the figure):
  universe  Managing Agency Acronym = USAID, Transaction Type Name = Obligations, Fiscal Year 2001 to 2025.
  partner   one Implementing Partner ID with its Implementing Partner Name as the file prints it (in this universe every
            id carries exactly one name and every name exactly one id: record ids.*).
  U.S. government  every id whose partner sub-category the file prints as "Government - United States": set apart,
            never ranked, with its total. Foreign governments ("Government - Non United States") are ranked.
  no name   the labels the file uses in place of a partner's name: ids 3990001-3999999 or x999999, names ending
            " Other", and the names ending " - USAID" (a class of persons, not a body). "Withheld" = the labels whose
            name contains "Redacted"; the rest are "labels that name no partner".
The 40 are the 40 largest named bodies that are not the U.S. government.
"""
import csv
import sys
import inspect
import json
import os
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = sys.argv[1].rstrip('/') + '/'
OUTR = sys.argv[2].rstrip('/')
SRCS = {r['source_id']: r for r in csv.DictReader(open(HERE + '/sources.tsv', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE)}
SRCN = 'S1 (ForeignAssistance.gov complete file); build/pass.py, '
FIRST, LAST = 2001, 2025
NTOP = 40
CAT_ORDER = ['Humanitarian Assistance', 'Health', 'Economic Development', 'Education and Social Services',
             'Democracy, Human Rights, and Governance', 'Peace and Security', 'Environment', 'Program Support',
             'Multi-sector']

ROWS = []


def rec(rid, value, display, what, source, words=''):
    line = inspect.currentframe().f_back.f_lineno
    ROWS.append((rid, str(value), display, what, source, words, 'compute.py:%d' % line))


def q2(v):
    return Decimal(v).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def bn2(v):
    # $45.91B ; under a billion: $812.3M
    v = Decimal(v)
    if abs(v) >= Decimal(10) ** 9:
        return '$%sB' % q2(v / Decimal(10) ** 9)
    return '$%sM' % (v / Decimal(10) ** 6).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)


def bn1w(v):
    # $483.2 billion
    return '$%s billion' % (Decimal(v) / Decimal(10) ** 9).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)


def pct1(num, den):
    v = (Decimal(100) * Decimal(num) / Decimal(den)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    if v == 0 and num > 0:
        return 'under 0.1%'
    return '%s%%' % v


def pctv(num, den):
    return (Decimal(100) * Decimal(num) / Decimal(den)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def read_tsv(p):
    with open(p, newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def is_label(pid, name=''):
    # the file's placeholder ids, and any name that ends " Other" (the file's word for a remainder it does not name);
    # round 2: and any name that ends " - USAID" (a class of persons, not a body)
    return pid.startswith('399') or pid.endswith('999999') or name.endswith(' Other') or name.endswith(' - USAID')


USG_SUB = 'Government - United States'


def is_usg(psubs):
    # the file's own partner sub-category says the United States government
    return USG_SUB in psubs


def write_new(path, text):
    tmp = path + '.tmp.%d' % os.getpid()
    with open(tmp, 'x') as g:
        g.write(text)
    os.replace(tmp, path)


def main():
    summ = dict(l.rstrip('\n').split('\t') for l in open(P + 'pass_summary.txt'))
    rec('src.sha256', summ['sha256'], summ['sha256'], 'sha256 of the complete file, computed by the pass over every '
        'byte it read', 'build/pass.py: pass_summary.txt')
    sidecar = SRCS['S1']['sha256']
    rec('src.sha256_sidecar', sidecar, sidecar, 'the sha256 the saved copy must have (sources.tsv)',
        'sources.tsv: S1')
    assert sidecar == summ['sha256'], 'file hash differs from its saved sha256'
    rec('src.rows', int(summ['rows_read']), '{:,}'.format(int(summ['rows_read'])), 'data rows in the complete file',
        'build/pass.py: pass_summary.txt')
    lm = 'Last-Modified: ' + SRCS['S1']['server_last_modified']
    rec('src.build_date', '2026-09-02', 'September 2, 2026', 'the build of the complete file (server Last-Modified)',
        'sources.tsv: S1', lm)
    assert 'Wed, 02 Sep 2026' in lm
    rec('span.first', FIRST, str(FIRST), 'first fiscal year (FY2001-FY2025 are the complete years of this build of '
        'the file)', 'S1')
    rec('span.last', LAST, str(LAST), 'last fiscal year', 'S1')

    pc = read_tsv(P + 'agg_partner_cat.tsv')
    pa = read_tsv(P + 'agg_partner_act.tsv')
    yr = read_tsv(P + 'agg_usaid_year.tsv')

    # ---- the whole
    tot = sum(Decimal(r['current_dollars']) for r in pc)
    tot_y = sum(Decimal(r['current_dollars']) for r in yr if r['transaction_type'] == 'Obligations'
                and r['fiscal_year'] in set(str(y) for y in range(FIRST, LAST + 1)))
    assert tot == tot_y
    rec('tot.obl', tot, bn1w(tot), 'USAID-managed obligations FY2001-FY2025, all partners (to the cent: %s)' % q2(tot),
        SRCN + 'agg_partner_cat.tsv (equal to agg_usaid_year.tsv)')
    rec('tot.obl_display_short', tot, bn2(tot), 'the same total, short form', SRCN + 'agg_partner_cat.tsv')

    # ---- partners
    bid = defaultdict(Decimal)
    nm = defaultdict(set)
    pcat = defaultdict(lambda: defaultdict(Decimal))
    bcat = defaultdict(lambda: defaultdict(Decimal))
    allcat = defaultdict(Decimal)
    rows_id = defaultdict(int)
    for r in pc:
        v = Decimal(r['current_dollars'])
        k = r['partner_id']
        bid[k] += v
        nm[k].add(r['partner_name'])
        pcat[k][(r['partner_category_name'], r['partner_subcategory_name'])] += v
        bcat[k][r['us_category_name']] += v
        allcat[r['us_category_name']] += v
        rows_id[k] += int(r['rows'])
    assert set(allcat) == set(CAT_ORDER), sorted(allcat)
    byname = defaultdict(set)
    for k, ns in nm.items():
        for n in ns:
            byname[n].add(k)
    multi_name = sum(1 for k in nm if len(nm[k]) > 1)
    multi_id = sum(1 for n in byname if len(byname[n]) > 1)
    rec('ids.n', len(bid), '{:,}'.format(len(bid)), 'Implementing Partner IDs in the universe (named partners and '
        'labels)', SRCN + 'agg_partner_cat.tsv')
    rec('ids.multi_name', multi_name, str(multi_name), 'ids that carry more than one Implementing Partner Name',
        SRCN + 'agg_partner_cat.tsv')
    rec('ids.multi_id', multi_id, str(multi_id), 'Implementing Partner Names that carry more than one id',
        SRCN + 'agg_partner_cat.tsv')
    name = {k: sorted(v)[0] for k, v in nm.items()}
    for i, c in enumerate(CAT_ORDER):
        rec('cat.%d.name' % i, c, c, 'US Category name as printed', SRCN + 'agg_partner_cat.tsv')
        rec('cat.%d.obl' % i, allcat[c], bn2(allcat[c]), 'all USAID-managed obligations FY2001-FY2025 filed under '
            '%s' % c, SRCN + 'agg_partner_cat.tsv')
        rec('cat.%d.pct' % i, pctv(allcat[c], tot), pct1(allcat[c], tot), 'its share of the whole',
            SRCN + 'agg_partner_cat.tsv')

    psubs = {k: set(x[1] for x in pcat[k]) for k in pcat}
    usg = sorted([k for k in bid if is_usg(psubs[k])], key=lambda k: (-bid[k], k))
    for k in bid:   # the name rule agrees with the category rule
        assert (name[k].startswith('U.S. Government') and k not in usg) is False, k
    labels = sorted([k for k in bid if k not in usg and is_label(k, name[k])], key=lambda k: (-bid[k], k))
    named = sorted([k for k in bid if k not in usg and not is_label(k, name[k])], key=lambda k: (-bid[k], k))
    # where each U.S. government id would rank among the named bodies if it were ranked
    allnamed = sorted(named + usg, key=lambda k: (-bid[k], k))
    red = [k for k in labels if 'Redacted' in name[k]]
    unn = [k for k in labels if 'Redacted' not in name[k]]
    s_lab = sum(bid[k] for k in labels)
    s_usg = sum(bid[k] for k in usg)
    s_red = sum(bid[k] for k in red)
    s_unn = sum(bid[k] for k in unn)
    rec('wh.n_labels', len(labels), str(len(labels)), 'labels the file prints in place of a partner\'s name (ids '
        '399xxxx and x999999, names ending " Other" and names ending " - USAID"; the U.S. government\'s own ids apart)',
        SRCN + 'agg_partner_cat.tsv')
    rec('wh.n_redacted', len(red), str(len(red)), 'of them, labels whose name contains "Redacted"',
        SRCN + 'agg_partner_cat.tsv')
    rec('wh.n_unnamed', len(unn), str(len(unn)), 'of them, labels that name no partner without the word "Redacted" '
        '("... Other", "Unspecified Vendors - <country>", "... Vendor", "... - USAID")', SRCN + 'agg_partner_cat.tsv')
    cls = [k for k in unn if name[k].endswith(' - USAID')]
    s_cls = sum(bid[k] for k in cls)
    rec('wh.cls.n', len(cls), str(len(cls)), 'of them, names ending " - USAID" (a class of persons, not a body)',
        SRCN + 'agg_partner_cat.tsv')
    rec('wh.cls.obl', s_cls, bn2(s_cls), 'their obligations', SRCN + 'agg_partner_cat.tsv')
    # ---- the U.S. government's own agencies as the file names them (round 2): apart, never ranked
    rec('usg.n', len(usg), str(len(usg)), 'Implementing Partner IDs whose sub-category the file prints as "%s"'
        % USG_SUB, SRCN + 'agg_partner_cat.tsv')
    rec('usg.obl', s_usg, bn2(s_usg), 'their obligations', SRCN + 'agg_partner_cat.tsv')
    rec('usg.obl_words', s_usg, bn1w(s_usg), 'the same, in words', SRCN + 'agg_partner_cat.tsv')
    rec('usg.pct', pctv(s_usg, tot), pct1(s_usg, tot), 'their share of the whole', SRCN + 'agg_partner_cat.tsv')
    usgcat = defaultdict(Decimal)
    for k in usg:
        for c, v in bcat[k].items():
            usgcat[c] += v
    for c in CAT_ORDER:
        rec('usg.cat.%d' % CAT_ORDER.index(c), usgcat[c], bn2(usgcat[c]), 'of the U.S. government\'s own ids\' '
            'obligations, filed under %s' % c, SRCN + 'agg_partner_cat.tsv')
    ugr = 1 + sum(1 for k in named if bid[k] > s_usg)
    rec('usg.group_would_rank', ugr, str(ugr), 'the rank the U.S. government\'s own ids would hold together, as one '
        'row, among the named bodies (they are not ranked)', SRCN + 'agg_partner_cat.tsv')
    for j, k in enumerate(usg, 1):
        wr = allnamed.index(k) + 1
        rec('usg.u%d.name' % j, name[k], name[k], 'U.S. government id %d (id %s), as printed' % (j, k),
            SRCN + 'agg_partner_cat.tsv')
        rec('usg.u%d.obl' % j, bid[k], bn2(bid[k]), 'its obligations', SRCN + 'agg_partner_cat.tsv')
        rec('usg.u%d.obl_words' % j, bid[k], bn1w(bid[k]), 'the same, in words', SRCN + 'agg_partner_cat.tsv')
        rec('usg.u%d.pct' % j, pctv(bid[k], tot), pct1(bid[k], tot), 'its share of the whole',
            SRCN + 'agg_partner_cat.tsv')
        rec('usg.u%d.would_rank' % j, wr, str(wr), 'the rank it would hold if ranked with the named bodies',
            SRCN + 'agg_partner_cat.tsv')
        tcu = max(CAT_ORDER, key=lambda c: bcat[k][c])
        rec('usg.u%d.topcat' % j, tcu, tcu, 'its largest US Category', SRCN + 'agg_partner_cat.tsv')
        rec('usg.u%d.topcat_pct' % j, pctv(bcat[k][tcu], bid[k]) if bid[k] else 0,
            pct1(bcat[k][tcu], bid[k]) if bid[k] > 0 else 'n/a', 'that category\'s share of its obligations',
            SRCN + 'agg_partner_cat.tsv')
    n_usg_in40 = sum(1 for k in usg if allnamed.index(k) < NTOP)
    rec('usg.n_would_be_in40', n_usg_in40, str(n_usg_in40), 'U.S. government ids that would be among the 40 if ranked',
        SRCN + 'agg_partner_cat.tsv')
    rec('wh.all.obl', s_lab, bn2(s_lab), 'obligations under all those labels', SRCN + 'agg_partner_cat.tsv')
    rec('wh.all.pct', pctv(s_lab, tot), pct1(s_lab, tot), 'their share of the whole', SRCN + 'agg_partner_cat.tsv')
    rec('wh.red.obl', s_red, bn2(s_red), 'obligations under the "Redacted" labels: the partner\'s name withheld',
        SRCN + 'agg_partner_cat.tsv')
    rec('wh.red.pct', pctv(s_red, tot), pct1(s_red, tot), 'their share of the whole', SRCN + 'agg_partner_cat.tsv')
    rec('wh.red.obl_words', s_red, bn1w(s_red), 'the same, in words', SRCN + 'agg_partner_cat.tsv')
    rec('wh.unn.obl', s_unn, bn2(s_unn), 'obligations under the other labels that name no partner',
        SRCN + 'agg_partner_cat.tsv')
    rec('wh.unn.pct', pctv(s_unn, tot), pct1(s_unn, tot), 'their share of the whole', SRCN + 'agg_partner_cat.tsv')
    # Unspecified Vendors: one family of labels, one per country
    uv = [k for k in unn if name[k].startswith('Unspecified Vendors - ')]
    s_uv = sum(bid[k] for k in uv)
    rec('wh.uv.n', len(uv), str(len(uv)), 'labels "Unspecified Vendors - <country>"', SRCN + 'agg_partner_cat.tsv')
    rec('wh.uv.obl', s_uv, bn2(s_uv), 'obligations under them', SRCN + 'agg_partner_cat.tsv')
    other_unn = [k for k in unn if k not in uv]
    labels_tsv = ['rank\tgroup\tpartner_id\tlabel_as_printed\tobligations\tshare_of_whole_pct\tlargest_us_category\t'
                  'partner_category\tpartner_subcategory']
    WHY = {'usg': 'the U.S. government itself: the file prints the partner sub-category "Government - United States"',
           'red': 'the partner\'s name is withheld: the label ends "Redacted" and names only a class',
           'cls': 'a class of persons, not a body: the name ends " - USAID"',
           'oth': 'names no partner: the file\'s word "Other" for a remainder it does not name',
           'uv': 'names no partner: "Unspecified Vendors - <country>"',
           'ph': 'names no partner: one of the file\'s placeholder ids (399xxxx or x999999)'}
    lnb = ['group\tpartner_id\tlabel_as_printed\tpartner_category_as_printed\tpartner_subcategory_as_printed\t'
           'obligations\tshare_of_whole_pct\trank_it_would_hold_if_it_alone_were_ranked_with_the_named_bodies\twhy_apart']
    for k in usg + labels:
        if k in usg:
            g = 'usg'
        elif 'Redacted' in name[k]:
            g = 'red'
        elif name[k].endswith(' - USAID'):
            g = 'cls'
        elif name[k].startswith('Unspecified Vendors - '):
            g = 'uv'
        elif name[k].endswith(' Other'):
            g = 'oth'
        else:
            g = 'ph'
        pk = max(pcat[k], key=lambda x: pcat[k][x])
        wr = 1 + sum(1 for j in named if bid[j] > bid[k])
        lnb.append('\t'.join([{'usg': "U.S. government's own agencies", 'red': 'name withheld', 'cls': 'names no partner',
                                'uv': 'names no partner', 'oth': 'names no partner', 'ph': 'names no partner'}[g],
                               k, name[k], pk[0], pk[1], str(q2(bid[k])), str(pctv(bid[k], tot)), str(wr), WHY[g]]))
    for i, k in enumerate(labels, 1):
        g = 'withheld (Redacted)' if k in red else 'names no partner'
        lc = max(bcat[k], key=lambda c: bcat[k][c])
        pk = max(pcat[k], key=lambda x: pcat[k][x])
        labels_tsv.append('%d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s' % (i, g, k, name[k], q2(bid[k]), pctv(bid[k], tot), lc,
                                                                 pk[0], pk[1]))
    for j, k in enumerate(red, 1):
        rec('wh.r%d.name' % j, name[k], name[k], 'withheld label %d (id %s), as printed' % (j, k),
            SRCN + 'agg_partner_cat.tsv')
        rec('wh.r%d.obl' % j, bid[k], bn2(bid[k]), 'its obligations', SRCN + 'agg_partner_cat.tsv')
        rec('wh.r%d.pct' % j, pctv(bid[k], tot), pct1(bid[k], tot), 'its share of the whole',
            SRCN + 'agg_partner_cat.tsv')
        for c in CAT_ORDER:
            rec('wh.r%d.cat.%d' % (j, CAT_ORDER.index(c)), bcat[k][c], bn2(bcat[k][c]), 'of it, filed under %s' % c,
                SRCN + 'agg_partner_cat.tsv')
    for j, k in enumerate(other_unn, 1):
        rec('wh.o%d.name' % j, name[k], name[k], 'label naming no partner %d (id %s), as printed' % (j, k),
            SRCN + 'agg_partner_cat.tsv')
        rec('wh.o%d.obl' % j, bid[k], bn2(bid[k]), 'its obligations', SRCN + 'agg_partner_cat.tsv')
    for j, k in enumerate(uv, 1):
        rec('wh.u%d.name' % j, name[k], name[k], 'label "Unspecified Vendors" %d (id %s), as printed' % (j, k),
            SRCN + 'agg_partner_cat.tsv')
        rec('wh.u%d.obl' % j, bid[k], bn2(bid[k]), 'its obligations', SRCN + 'agg_partner_cat.tsv')

    # ---- named partners: the 40 and the rest
    top = named[:NTOP]
    rest = named[NTOP:]
    s_top = sum(bid[k] for k in top)
    s_rest = sum(bid[k] for k in rest)
    assert s_top + s_rest + s_usg + s_red + s_unn == tot
    assert not set(top) & set(usg)
    rec('named.n', len(named), '{:,}'.format(len(named)), 'named partners (ids that are not labels)',
        SRCN + 'agg_partner_cat.tsv')
    rec('named.obl', s_top + s_rest, bn2(s_top + s_rest), 'obligations to named partners', SRCN + 'agg_partner_cat.tsv')
    rec('named.pct', pctv(s_top + s_rest, tot), pct1(s_top + s_rest, tot), 'their share', SRCN + 'agg_partner_cat.tsv')
    rec('top.obl', s_top, bn2(s_top), 'obligations to the 40 largest named partners', SRCN + 'agg_partner_cat.tsv')
    rec('top.obl_words', s_top, bn1w(s_top), 'the same, in words', SRCN + 'agg_partner_cat.tsv')
    rec('top.pct', pctv(s_top, tot), pct1(s_top, tot), 'their share of the whole', SRCN + 'agg_partner_cat.tsv')
    rec('top.pct_of_named', pctv(s_top, s_top + s_rest), pct1(s_top, s_top + s_rest), 'their share of the dollars to '
        'named partners', SRCN + 'agg_partner_cat.tsv')
    rec('rest.n', len(rest), '{:,}'.format(len(rest)), 'the other named partners', SRCN + 'agg_partner_cat.tsv')
    rec('rest.obl', s_rest, bn2(s_rest), 'their obligations', SRCN + 'agg_partner_cat.tsv')
    rec('rest.pct', pctv(s_rest, tot), pct1(s_rest, tot), 'their share of the whole', SRCN + 'agg_partner_cat.tsv')
    restcat = defaultdict(Decimal)
    for k in rest:
        for c, v in bcat[k].items():
            restcat[c] += v
    for c in CAT_ORDER:
        rec('rest.cat.%d' % CAT_ORDER.index(c), restcat[c], bn2(restcat[c]), 'of the other named partners\' '
            'obligations, filed under %s' % c, SRCN + 'agg_partner_cat.tsv')
    labcat = defaultdict(Decimal)
    for k in labels:
        for c, v in bcat[k].items():
            labcat[c] += v
    # top 10, top 20 for the story
    for n in (1, 2, 3, 5, 10, 20):
        s = sum(bid[k] for k in named[:n])
        rec('top%d.obl' % n, s, bn2(s), 'obligations to the %d largest named partners' % n, SRCN + 'agg_partner_cat.tsv')
        rec('top%d.pct' % n, pctv(s, tot), pct1(s, tot), 'their share of the whole', SRCN + 'agg_partner_cat.tsv')
    s2 = bid[named[0]] + bid[named[1]]
    rec('cmp.red_minus_top2', s_red - s2, bn2(s_red - s2), 'withheld ("Redacted") obligations minus those of the two '
        'largest named partners together', SRCN + 'agg_partner_cat.tsv')
    # where would the largest withheld label rank among named partners
    r0 = red[0]
    rk = 1 + sum(1 for k in named if bid[k] > bid[r0])
    rec('cmp.red1_would_rank', rk, str(rk), 'the rank the largest withheld label (%s) would hold among named partners '
        'by its dollars (it is not ranked)' % name[r0], SRCN + 'agg_partner_cat.tsv')

    # activities per partner
    acts = defaultdict(lambda: defaultdict(lambda: {'obl': Decimal(0), 'names': defaultdict(Decimal),
                                                    'cty': defaultdict(Decimal), 'fy1': 9999, 'fy2': 0,
                                                    'fy1a': 9999, 'fy2a': 0}))
    topset = set(top) | set(usg[:3])
    for r in pa:
        k = r['partner_id']
        if k not in topset:
            continue
        a = acts[k][r['activity_id']]
        v = Decimal(r['current_dollars'])
        a['obl'] += v
        a['names'][r['activity_name']] += v
        a['cty'][r['country_name']] += v
        if int(r['fy_first_positive']):
            a['fy1'] = min(a['fy1'], int(r['fy_first_positive']))
            a['fy2'] = max(a['fy2'], int(r['fy_last_positive']))
        a['fy1a'] = min(a['fy1a'], int(r['fy_first']))
        a['fy2a'] = max(a['fy2a'], int(r['fy_last']))

    data = {'total': str(tot), 'cats': CAT_ORDER, 'partners': [], 'rest': {}, 'labels': {}}
    pcount = defaultdict(int)
    pobl = defaultdict(Decimal)
    topcat_count = defaultdict(int)
    for rank, k in enumerate(top, 1):
        pre = 'p%02d.' % rank
        rec(pre + 'id', k, k, 'Implementing Partner ID of rank %d' % rank, SRCN + 'agg_partner_cat.tsv')
        rec(pre + 'name', name[k], name[k], 'Implementing Partner Name of rank %d, as printed' % rank,
            SRCN + 'agg_partner_cat.tsv')
        rec(pre + 'obl', bid[k], bn2(bid[k]), 'its obligations FY2001-FY2025', SRCN + 'agg_partner_cat.tsv')
        rec(pre + 'obl_words', bid[k], bn1w(bid[k]), 'the same, in words', SRCN + 'agg_partner_cat.tsv')
        rec(pre + 'pct', pctv(bid[k], tot), pct1(bid[k], tot), 'its share of the whole', SRCN + 'agg_partner_cat.tsv')
        assert len(pcat[k]) == 1, (k, dict(pcat[k]))
        (pcn, psn), = pcat[k].keys()
        assert psn.startswith(pcn) or pcn == 'Enterprises' and psn.startswith('Enterprises'), (pcn, psn)
        rec(pre + 'pcat', pcn, pcn, 'Implementing Partner Category Name, as printed', SRCN + 'agg_partner_cat.tsv')
        rec(pre + 'psub', psn, psn, 'Implementing Partner Sub-category Name, as printed', SRCN + 'agg_partner_cat.tsv')
        pcount[pcn] += 1
        pobl[pcn] += bid[k]
        for c in CAT_ORDER:
            rec(pre + 'cat.%d' % CAT_ORDER.index(c), bcat[k][c], bn2(bcat[k][c]), 'of it, filed under %s' % c,
                SRCN + 'agg_partner_cat.tsv')
        tc = max(CAT_ORDER, key=lambda c: bcat[k][c])
        topcat_count[tc] += 1
        rec(pre + 'topcat', tc, tc, 'its largest US Category', SRCN + 'agg_partner_cat.tsv')
        rec(pre + 'topcat_pct', pctv(bcat[k][tc], bid[k]), pct1(bcat[k][tc], bid[k]), 'that category\'s share of '
            'its obligations', SRCN + 'agg_partner_cat.tsv')
        aid = max(acts[k], key=lambda a: (acts[k][a]['obl'], a))
        a = acts[k][aid]
        an = max(a['names'], key=lambda n: (a['names'][n], n))
        ctys = sorted(a['cty'], key=lambda c: (-a['cty'][c], c))
        c1 = ctys[0]
        fy1, fy2 = (a['fy1'], a['fy2']) if a['fy2'] else (a['fy1a'], a['fy2a'])
        rec(pre + 'act.id', aid, aid, 'Activity ID of its largest activity (summed over countries and years)',
            SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.name', an, an, 'its Activity Name, as printed (%d name(s) under this id for this partner)'
            % len(a['names']), SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.nnames', len(a['names']), str(len(a['names'])), 'Activity Names under that id for this partner',
            SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.obl', a['obl'], bn2(a['obl']), 'its obligations with this partner FY2001-FY2025',
            SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.pct_of_partner', pctv(a['obl'], bid[k]), pct1(a['obl'], bid[k]), 'its share of the partner\'s '
            'obligations', SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.cty', c1, c1, 'its largest Country Name, as printed', SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.cty_pct', pctv(a['cty'][c1], a['obl']), pct1(a['cty'][c1], a['obl']), 'that country\'s share '
            'of the activity\'s obligations', SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.ncty', len(ctys), str(len(ctys)), 'Country Names of the activity', SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.fy1', fy1, 'FY%d' % fy1, 'first fiscal year with a positive obligation for it',
            SRCN + 'agg_partner_act.tsv')
        rec(pre + 'act.fy2', fy2, 'FY%d' % fy2, 'last fiscal year with a positive obligation for it',
            SRCN + 'agg_partner_act.tsv')
        data['partners'].append({
            'rank': rank, 'id': k, 'name': name[k], 'obl': str(bid[k]), 'pcat': pcn, 'psub': psn,
            'cats': {c: str(bcat[k][c]) for c in CAT_ORDER}, 'topcat': tc,
            'act': {'id': aid, 'name': an, 'obl': str(a['obl']), 'cty': c1,
                    'cty_pct': str(pctv(a['cty'][c1], a['obl'])), 'ncty': len(ctys), 'fy1': fy1, 'fy2': fy2}})
    for pcn in sorted(pcount, key=lambda x: (-pcount[x], x)):
        slug = pcn.lower().replace(' ', '_')
        rec('cnt.pcat.%s.n' % slug, pcount[pcn], str(pcount[pcn]), 'of the 40, partners whose Implementing Partner '
            'Category Name is "%s"' % pcn, SRCN + 'agg_partner_cat.tsv')
        rec('cnt.pcat.%s.obl' % slug, pobl[pcn], bn2(pobl[pcn]), 'their obligations', SRCN + 'agg_partner_cat.tsv')
        rec('cnt.pcat.%s.pct' % slug, pctv(pobl[pcn], tot), pct1(pobl[pcn], tot), 'their share of the whole',
            SRCN + 'agg_partner_cat.tsv')
    for c in CAT_ORDER:
        rec('cnt.topcat.%d' % CAT_ORDER.index(c), topcat_count[c], str(topcat_count[c]), 'of the 40, partners whose '
            'largest US Category is %s' % c, SRCN + 'agg_partner_cat.tsv')
    # US-government partners among the 40 (sub-category "Government - United States")
    usg40 = [k for k in top if list(pcat[k])[0][1] == 'Government - United States']
    assert not usg40   # round 2: none of the 40 is the U.S. government
    rec('cnt.usg.n', len(usg40), str(len(usg40)), 'of the 40, partners of sub-category "Government - United States" '
        '(round 2: set apart, so 0)', SRCN + 'agg_partner_cat.tsv')
    fgov = [k for k in top if list(pcat[k])[0][1] == 'Government - Non United States']
    s_fgov = sum(bid[k] for k in fgov)
    rec('cnt.fgov.n', len(fgov), str(len(fgov)), 'of the 40, partners of sub-category "Government - Non United '
        'States"', SRCN + 'agg_partner_cat.tsv')
    rec('cnt.fgov.obl', s_fgov, bn2(s_fgov), 'their obligations', SRCN + 'agg_partner_cat.tsv')

    for j, k in enumerate(usg[:3], 1):
        aid = max(acts[k], key=lambda a: (acts[k][a]['obl'], a))
        a = acts[k][aid]
        an = max(a['names'], key=lambda n: (a['names'][n], n))
        rec('usg.u%d.act.name' % j, an, an, 'the Activity Name of its largest activity, as printed (not drawn)',
            SRCN + 'agg_partner_act.tsv')
        rec('usg.u%d.act.obl' % j, a['obl'], bn2(a['obl']), 'that activity\'s obligations (not drawn)',
            SRCN + 'agg_partner_act.tsv')
    r1k = red[1]
    rk2 = 1 + sum(1 for k in named if bid[k] > bid[r1k])
    rec('cmp.red2_would_rank', rk2, str(rk2), 'the rank the second withheld label (%s) would hold among named bodies '
        '(it is not ranked)' % name[r1k], SRCN + 'agg_partner_cat.tsv')
    data['rest'] = {'n': len(rest), 'obl': str(s_rest), 'cats': {c: str(restcat[c]) for c in CAT_ORDER}}
    data['labels'] = {'n': len(labels), 'obl': str(s_lab), 'cats': {c: str(labcat[c]) for c in CAT_ORDER},
                      'red': [{'id': k, 'name': name[k], 'obl': str(bid[k]),
                               'cats': {c: str(bcat[k][c]) for c in CAT_ORDER}} for k in red],
                      'red_obl': str(s_red), 'unn_obl': str(s_unn), 'uv_n': len(uv), 'uv_obl': str(s_uv),
                      'other': [{'id': k, 'name': name[k], 'obl': str(bid[k])} for k in other_unn]}
    data['usg'] = {'n': len(usg), 'obl': str(s_usg), 'cats': {c: str(usgcat[c]) for c in CAT_ORDER}}

    # ---- merge candidates (never merged: every id carries one name, so no merge is allowed by the file's ids)
    cands = []
    wbg = [k for k in named if list(pcat[k])[0][1] == 'Multilateral - World Bank Group']
    cands.append(('World Bank Group', 'the file\'s own sub-category "Multilateral - World Bank Group"', wbg))
    for k in top:
        if name[k].startswith('Government of '):
            g = [j for j in named if name[j] == name[k] or name[j].startswith(name[k] + ' - ')]
            if len(g) > 1:
                cands.append((name[k], 'names that begin "%s - "' % name[k], g))
    md = ['# MERGE_CANDIDATES (compute.py; nothing here is merged)', '',
          'In this universe (USAID-managed obligations FY2001-FY2025) every Implementing Partner ID carries exactly one '
          'Implementing Partner Name and every name one id (record ids.multi_name = %d, ids.multi_id = %d). So no merge '
          'is allowed by the file\'s own partner id, and the figure ranks each id as the file prints it.' %
          (multi_name, multi_id), '',
          'Candidates found by the file\'s own fields (sub-category, or a name that extends a ranked name), each with '
          'the rank the group would hold if merged:', '']
    for title, why, g in cands:
        s = sum(bid[j] for j in g)
        newrank = 1 + sum(1 for j in named if j not in g and bid[j] > s)
        oldrank = min(named.index(j) for j in g) + 1
        slug = title.lower().replace(' ', '_')
        rec('mg.%s.n' % slug, len(g), str(len(g)), 'merge candidate group "%s" (%s): ids' % (title, why),
            SRCN + 'agg_partner_cat.tsv')
        rec('mg.%s.obl' % slug, s, bn2(s), 'its obligations if merged', SRCN + 'agg_partner_cat.tsv')
        rec('mg.%s.rank' % slug, newrank, str(newrank), 'its rank if merged (now %d)' % oldrank,
            SRCN + 'agg_partner_cat.tsv')
        md.append('## %s (%s)' % (title, why))
        for j in g:
            md.append('- id %s, "%s", %s (%s), rank %d among named partners' % (j, name[j], bn2(bid[j]), q2(bid[j]),
                                                                              named.index(j) + 1))
        md.append('- If merged: %s, rank %d (now %d). The ranks of the 40 change by at most the moves this implies.' %
                  (bn2(s), newrank, oldrank))
        md.append('')
    # all candidates merged at once: the new top-40 list
    groups = {j: title for title, _, g in cands for j in g}
    mo = defaultdict(Decimal)
    for k in named:
        mo[groups.get(k, k)] += bid[k]
    morder = sorted(mo, key=lambda x: (-mo[x], x))
    mtop = morder[:NTOP]
    enter = [x for x in mtop if x not in set(groups.get(k, k) for k in top)]
    leave = [groups.get(k, k) for k in top if groups.get(k, k) not in set(mtop)]
    md.append('## All candidate groups merged at once')
    md.append('- The 40 would then hold %s (%s of the whole); entering: %s; leaving: %s.' % (
        bn2(sum(mo[x] for x in mtop)), pct1(sum(mo[x] for x in mtop), tot),
        ', '.join('"%s"' % (name.get(x, x)) for x in enter) or 'none',
        ', '.join('"%s"' % (name.get(x, x)) for x in leave) or 'none'))
    for i, x in enumerate(mtop, 1):
        old = (top.index(x) + 1) if x in top else '-'
        md.append('  %d. %s %s (now %s)' % (i, name.get(x, x), bn2(mo[x]), old))
    s_mtop = sum(mo[x] for x in mtop)
    rec('mg.all.top_obl', s_mtop, bn2(s_mtop), 'the 40 largest if every candidate group were merged',
        SRCN + 'agg_partner_cat.tsv')
    md.append('')
    md.append('Bodies in the withheld labels (for example "Multilateral - United Nations Organization Redacted", '
              '"Multilateral - World Bank Group Organization Redacted") are never merged into a named body: the file does '
              'not say which body they are.')
    md.append('Also not merged, though their names look alike: "Population Services International" and "Population '
              'Services Kenya"; "Management Sciences for Health" and "Management Sciences for Development, Inc."; '
              '"U.S. Government - U.S. Agency for International Development" and "Personal Services Contractors - USAID" '
              '(the file gives them different ids and different sub-categories or names).')

    # ---- write
    out = ['\t'.join(['id', 'value', 'display', 'what', 'source', 'source_words', 'script_line'])]
    seen = set()
    for r in ROWS:
        assert r[0] not in seen, r[0]
        seen.add(r[0])
        out.append('\t'.join(x.replace('\t', ' ').replace('\n', ' ') for x in r))
    R = OUTR + '/record'
    os.makedirs(R, exist_ok=True)
    write_new(R + '/record.tsv', '\n'.join(out) + '\n')
    write_new(R + '/data.json', json.dumps(data, indent=1))
    write_new(R + '/MERGE_CANDIDATES.md', '\n'.join(md) + '\n')
    write_new(R + '/withheld_labels.tsv', '\n'.join(labels_tsv) + '\n')
    write_new(R + '/LABELS_NOT_BODIES.tsv', '\n'.join(lnb) + '\n')
    # every id of the universe: its group, its rank among the named bodies, its dollars by US Category
    grp = {}
    for k in usg:
        grp[k] = "U.S. government's own agencies"
    for k in labels:
        grp[k] = 'name withheld' if 'Redacted' in name[k] else 'names no partner'
    for i, k in enumerate(named, 1):
        grp[k] = 'ranked: the 40' if i <= NTOP else 'other named partners'
    rk = {k: i for i, k in enumerate(named, 1)}
    pa_rows = ['group\trank_among_named_bodies\tpartner_id\tpartner_name_as_printed\tpartner_category\t'
               'partner_subcategory\tobligations\tshare_of_whole_pct\t' + '\t'.join(CAT_ORDER)]
    for k in sorted(bid, key=lambda k: (-bid[k], k)):
        pk = max(pcat[k], key=lambda x: pcat[k][x])
        pa_rows.append('\t'.join([grp[k], str(rk.get(k, '')), k, name[k], pk[0], pk[1], str(q2(bid[k])),
                                  str(pctv(bid[k], tot))] + [str(q2(bcat[k][c])) for c in CAT_ORDER]))
    write_new(R + '/partners_all.tsv', '\n'.join(pa_rows) + '\n')
    print('record rows', len(ROWS), 'total', q2(tot), 'top40', q2(s_top), pct1(s_top, tot),
          'withheld', q2(s_red), pct1(s_red, tot), 'unnamed', q2(s_unn), pct1(s_unn, tot), 'labels', len(labels),
          'usg', len(usg), q2(s_usg), pct1(s_usg, tot), 'five parts sum', q2(s_top + s_rest + s_usg + s_red + s_unn))
    print('partner categories of the 40:', dict(pcount))
    print('largest category of the 40:', dict(topcat_count))


if __name__ == '__main__':
    main()
