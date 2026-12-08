#!/usr/bin/python3 -I
"""Draw figure.png and figure_2.png from record/figure_record.tsv (nothing else is read for a fact).

Usage (from the entry's root):
  python3 build/draw.py --elements-only     write rebuild/elements.tsv only (no browser needed)
  python3 build/draw.py                     also render rebuild/figure.png and rebuild/figure_2.png (needs playwright
                                            with Chromium, and PIL)
elements.tsv: every text element (id, image, kind, text, the record ids behind it). A render with any text box
overlapping another, or outside the page, is refused.
"""
import csv
import html
import os
import re
import sys

HERE = os.getcwd()  # the entry's root
OUT = os.path.join(HERE, 'rebuild')
W = 3000

R = {}
with open(os.path.join(HERE, 'record', 'figure_record.tsv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        R[r['id']] = r

ELS = []  # (element id, image, kind, text, record ids)

# round 3: the gloss of record bs.gloss.both, split for two lines at fixed words (the two halves join to the record's
# words with one space; check.py tests that)
_G3 = R['bs.gloss.both']['display'] + '.'
G3A, G3B = _G3.split(' as budget support or', 1)[0], 'as budget support or' + _G3.split(' as budget support or', 1)[1]
C3A, C3B = _G3.split(' themselves as', 1)[0], 'themselves as' + _G3.split(' themselves as', 1)[1]

ACCENT = '#E4572E'
INK = '#1d232a'
INK2 = '#5b6670'
PAPER = '#FBFAF7'
# quiet family, in stack order (adjacent pairs alternate dark and light)
COL = {'3': '#2B4556', '5': '#9DB3C4', '8': '#556B7A', '2': '#C3CED7', '4': '#3E5566', '1': '#A9B6C1', '6': '#607382',
       '9': '#D4DCE2', '7': ACCENT}
HATCH_INK = '#2B4556'
UKR_INK = '#1F3341'  # round 4: the dark hatch of the part filed for Ukraine
BAND = '#EFE6D6'  # round 4: the shade of the years in which the sector is larger


def D(rid):
    return R[rid]['display']


def V(rid):
    return R[rid]['value']


def fill(s):
    """Replace {record.id} with the record's display; return the text and the ids used."""
    ids = []

    def sub(m):
        ids.append(m.group(1))
        return D(m.group(1))
    return re.sub(r'\{([a-z0-9_.A-Z-]+)\}', sub, s), ids


def el(eid, img, kind, template, extra_ids=()):
    text, ids = fill(template)
    ids = list(ids) + [i for i in extra_ids if i not in ids]
    for i in ids:
        assert i in R, i
    ELS.append((eid, img, kind, text, ','.join(ids)))
    return eid, text


def H(eid, img, kind, template, extra_ids=(), tag='div', cls='', style=''):
    eid, text = el(eid, img, kind, template, extra_ids)
    return '<%s class="%s" data-el="%s" style="%s">%s</%s>' % (tag, cls, eid, style, html.escape(text, quote=False), tag)


def T(eid, img, kind, template, x, y, size, weight=400, anchor='start', color=INK, extra_ids=(), italic=False):
    eid, text = el(eid, img, kind, template, extra_ids)
    return ('<text data-el="%s" x="%.1f" y="%.1f" font-size="%d" font-weight="%d" text-anchor="%s" fill="%s"%s>%s</text>'
            % (eid, x, y, size, weight, anchor, color, ' font-style="italic"' if italic else '',
               html.escape(text, quote=False)))


def bshort(v):
    return '$%.1fB' % (float(v) / 1e9)


CSS = """
@page { margin: 0 }
* { box-sizing: border-box }
body { margin: 0; background: %s; font-family: Inter, 'DejaVu Sans', sans-serif; color: %s;
       font-variant-numeric: lining-nums; -webkit-font-smoothing: antialiased }
#page { width: %dpx; padding: 96px 110px 80px 110px; position: relative }
.kick { display: flex; justify-content: space-between; font-size: 30px; letter-spacing: 3px; color: %s;
        font-weight: 600; text-transform: uppercase; border-bottom: 2px solid #d9d6cf; padding-bottom: 22px }
.title { font-size: 84px; line-height: 1.12; font-weight: 800; margin-top: 44px; letter-spacing: -1px; max-width: 2720px }
.title .acc { color: %s }
.sub { font-size: 38px; line-height: 1.4; color: %s; margin-top: 30px; max-width: 2700px }
.panelhead { font-size: 32px; letter-spacing: 2.5px; font-weight: 700; color: %s; text-transform: uppercase;
             margin-top: 64px }
.foot { margin-top: 40px; border-top: 2px solid #d9d6cf; padding-top: 28px; font-size: 29px; line-height: 1.45;
        color: %s; max-width: 2780px }
.foot .req { color: %s; font-weight: 600; margin-top: 16px }
.foot .src { margin-top: 16px }
svg text { font-family: Inter, 'DejaVu Sans', sans-serif }
""" % (PAPER, INK, W, INK2, '#B83A16', INK2, INK, INK2, INK)


def hatch_def(pid, base, ink, sw=7, gap=20):
    return ('<pattern id="%s" patternUnits="userSpaceOnUse" width="%d" height="%d" patternTransform="rotate(45)">'
            '<rect width="%d" height="%d" fill="%s"/><line x1="0" y1="0" x2="0" y2="%d" stroke="%s" stroke-width="%d"/>'
            '</pattern>' % (pid, gap, gap, gap, gap, base, gap, ink, sw))


# ------------------------------------------------------------------------------------------------ figure 1
# Figure 1 leads with the 2023 column. Panel B (year by year) now comes first and draws, per fiscal year, the sector Macroeconomic Foundation for
# Growth (its Ukraine part in dark hatch) beside the whole of Humanitarian Assistance; the two years in which the
# sector is larger are shaded. Panel A (the nine categories, Health the longest bar) follows, unchanged, with one
# bracket: Program Support against the three categories below Democracy, Human Rights, and Governance together.
def figure1(lead_x=None):
    img = 'figure'
    order = sorted([k for k in R if re.fullmatch(r'cat\.\d+\.rank', k)], key=lambda k: int(V(k)))
    cats = [k.split('.')[1] for k in order]
    ha = V('ha.id')
    ed = V('sec.25.cat')
    first, last = int(V('span.first')), int(V('span.last'))
    parts = []
    parts.append('<div class="kick">%s%s</div>' % (
        H('f1.kicker', img, 'kicker', "USAID's money by the government's own categories, fiscal years {span.first}-{span.last}",
          tag='span'),
        H('f1.kicker_r', img, 'kicker', "From ForeignAssistance.gov's complete file", tag='span')))
    parts.append(H('f1.title', img, 'title', "In fiscal 2023, more of USAID's money was filed under one sector, "
                   '{sec.25.name}, than under all of {cat.%s.name}: {yr.2023.s25} against {yr.2023.cat.%s} obligated'
                   % (ha, ha), cls='title'))
    parts.append(H('f1.sub', img, 'subtitle', 'It happened in {r4.gt_ha.n} of the {r4.span.nyears} fiscal years from '
                   '{span.first} to {span.last}: {r4.gt_ha.years}, and in both the sector\'s money filed for Ukraine '
                   'alone was larger than all of {cat.%s.name}. Over the whole span {cat.3.name} is {q.ruling.largest}: {largest.cents} of every '
                   'dollar of the {tot.obl} obligated for activities USAID managed.' % ha, cls='sub',
                   extra_ids=('r4.ukr_gt_ha.years', 'largest.id')))

    # ---- panel B (first): the sector beside Humanitarian Assistance, year by year
    parts.append(H('f1.panelB', img, 'panel', 'Year by year: one sector of {cat.%s.name} beside all of {cat.%s.name}, '
                   'in dollars obligated' % (ed, ha), cls='panelhead'))
    leg = ['<div style="display:flex;flex-wrap:wrap;gap:14px 44px;margin-top:22px;font-size:31px;color:%s">' % INK]
    sw2 = ('<span style="display:inline-block;width:34px;height:34px;vertical-align:-6px;margin-right:12px;'
           'background:repeating-linear-gradient(45deg,%s 0 6px,%s 6px 15px)"></span>' % (HATCH_INK, COL[ed]))
    leg.append('<span>%s%s</span>' % (sw2, H('f1.B.leg.s25', img, 'legend', 'hatched: {sec.25.name}', tag='span')))
    sw4 = ('<span style="display:inline-block;width:34px;height:34px;vertical-align:-6px;margin-right:12px;'
           'background:repeating-linear-gradient(45deg,%s 0 6px,%s 6px 15px)"></span>' % (COL[ed], UKR_INK))
    leg.append('<span>%s%s</span>' % (sw4, H('f1.B.leg.ukr', img, 'legend', 'dark hatch: the part of it filed for '
                                             'Ukraine', tag='span', extra_ids=('ukr.s25',))))
    sw = ('<span style="display:inline-block;width:34px;height:34px;background:%s;vertical-align:-6px;'
          'margin-right:12px"></span>' % COL[ha])
    leg.append('<span>%s%s</span>' % (sw, H('f1.B.leg.%s' % ha, img, 'legend', '{cat.%s.name}' % ha, tag='span')))
    leg.append('</div>')
    parts.append(''.join(leg))

    years = list(range(first, last + 1))
    shaded = V('r4.gt_ha.years').split(',')
    pw = 2780
    plot_top, plot_h, px0 = 70, 760, 150
    ph = plot_top + plot_h + 330
    step = (pw - px0 - 80) / len(years)  # room on the right for the last year's label beside its bar
    bw = step * 0.34
    ymax = 18e9
    sy = plot_h / ymax
    base = plot_top + plot_h
    s = ['<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg"><defs>%s%s</defs>'
         % (pw, ph, pw, ph, hatch_def('hB', COL[ed], HATCH_INK, 6, 17), hatch_def('hU', UKR_INK, COL[ed], 6, 17))]
    for j, y in enumerate(years):
        if str(y) in shaded:
            c = px0 + (j + 0.5) * step
            s.append('<rect class="band" x="%.1f" y="%d" width="%.1f" height="%d" fill="%s"/>'
                     % (c - step / 2 + 2, plot_top - 40, step - 4, plot_h + 40, BAND))
    for g in (5, 10, 15):
        gy = base - g * 1e9 * sy
        s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e4e0d8" stroke-width="2"/>' % (px0 - 10, gy, pw, gy))
        s.append(T('f1.B.tick.%d' % g, img, 'axis', '$%dB' % g, px0 - 22, gy + 10, 28, 400, 'end', INK2))
    s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#9a958b" stroke-width="2"/>' % (px0 - 10, base, pw, base))
    lo, hi = V('ha.low.fy'), V('ha.high.fy')
    geo = {}
    for j, y in enumerate(years):
        fy = str(y)
        c = px0 + (j + 0.5) * step
        xs, xh = c - bw - 1.5, c + 1.5  # the sector left, Humanitarian Assistance right
        s25 = float(V('yr.%s.s25' % fy))
        uk = float(V('ukr.s25.%s' % fy)) if ('ukr.s25.%s' % fy) in R else 0.0
        hv = float(V('yr.%s.cat.%s' % (fy, ha)))
        hu = uk * sy
        hr = (s25 - uk) * sy
        if hu > 0.5:
            s.append('<rect data-year="%s" data-part="s25ukr" x="%.1f" y="%.1f" width="%.1f" height="%.1f" '
                     'fill="url(#hU)"/>' % (fy, xs, base - hu, bw, hu))
        if hr > 0.5:
            s.append('<rect data-year="%s" data-part="s25" x="%.1f" y="%.1f" width="%.1f" height="%.1f" '
                     'fill="url(#hB)"/>' % (fy, xs, base - hu - hr, bw, hr))
        s.append('<rect data-year="%s" data-part="ha" x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>'
                 % (fy, xh, base - hv * sy, bw, max(hv * sy, 0.8), COL[ha]))
        geo[fy] = (xs, base - hu - hr, bw, hu + hr)
        if fy in shaded and fy != '2023':  # 2023's numbers stand in the title and the call-out; its leader comes in
            s.append(T('f1.B.v.s25.%s' % fy, img, 'value', bshort(V('yr.%s.s25' % fy)), xs + bw / 2,
                       base - (hu + hr) - 14, 27, 700, 'middle', INK, extra_ids=('yr.%s.s25' % fy,)))
            s.append(T('f1.B.v.ha.%s' % fy, img, 'value', bshort(V('yr.%s.cat.%s' % (fy, ha))), xh + bw + 6,
                       base - hv * sy + 10, 27, 700, 'start', INK, extra_ids=('yr.%s.cat.%s' % (fy, ha),)))
        s.append(T('f1.B.year.%s' % fy, img, 'axis_year', fy, c, base + 44, 30, 600, 'middle', INK,
                   extra_ids=('yr.%s.tot' % fy,)))
        bold = fy in (lo, hi)
        s.append(T('f1.B.share.%s' % fy, img, 'value', '{yr.%s.ha_share}' % fy, c, base + 148, 34,
                   800 if bold else 500, 'middle', INK))
        if bold:
            s.append(T('f1.B.sharetag.%s' % fy, img, 'callout', 'lowest' if fy == lo else 'highest', c,
                       base + 188, 27, 600, 'middle', INK2, extra_ids=('ha.low.fy' if fy == lo else 'ha.high.fy',)))
        s.append(T('f1.B.tot.%s' % fy, img, 'value', bshort(V('yr.%s.tot' % fy)), c, base + 298, 23, 600,
                   'middle', INK, extra_ids=('yr.%s.tot' % fy,)))
    s.append('<rect x="%d" y="%d" width="22" height="22" fill="%s"/>' % (0, base + 78, ACCENT))
    s.append(T('f1.B.sharehead', img, 'label', "{cat.%s.name}'s share of each year's total" % ha, 34, base + 98, 30,
               700, 'start', INK))
    s.append(T('f1.B.tothead', img, 'label', "Each year's total, all {span.ncat} categories", 0, base + 250, 30,
               700, 'start', INK))
    # the call-out, over the low pairs of the 2000s; its third line's leader comes in from above onto 2023's sector bar
    tx, ty = px0 + 24, plot_top + 6
    L_ = [('f1.B.call1', 'Hatched: {sec.25.name},', 700, ()),
          ('f1.B.call1b', C3A, 400, ('bs.gloss.both', 'bs.b.s25.matched', 'bs.branch', 'bs.b.s25.budget_support',
                                     'bs.b.s25.cash_transfer', 'bs.b.top.2')),
          ('f1.B.call1c', C3B, 400, ('bs.gloss.both', 'bs.b.s25.matched', 'bs.branch', 'bs.b.s25.budget_support',
                                     'bs.b.s25.cash_transfer', 'bs.b.top.2')),
          ('f1.B.call2', 'From 2022 to 2025 it holds {s25.2022_2025}; {ukr.s25} of that is filed for Ukraine,', 400,
           ('ukr.s25.2022', 'ukr.s25.2025')),
          ('f1.B.call2b', '{bs.c.wbg} of it with the {bs.c.name} as the partner.', 400, ()),
          ('f1.B.call3', 'In 2023 alone: {yr.2023.s25} of it, against {yr.2023.cat.%s} of {cat.%s.name}.' % (ha, ha),
           700, ()),
          ('f1.B.call5', 'Its largest activity that year, "{act4.name}": {act4.2023.obl},', 400, ('act4.gt_ha',)),
          ('f1.B.call5b', '"{act4.desc}".', 400, ('act4.2023.obl',)),
          ('f1.B.call4', 'Shaded: the {r4.gt_ha.n} years of {r4.span.nyears} in which the sector is larger than all of '
           '{cat.%s.name}, {r4.gt_ha.years}.' % ha, 400, ())]
    for i, (eid, tmpl, wt, ex) in enumerate(L_):
        s.append(T(eid, img, 'callout', tmpl, tx, ty + 34 + i * 50, 34, wt, 'start', INK, extra_ids=ex))
    ylv = ty + 34 + 5 * 50 - 11
    xr = (lead_x[1] + 18) if lead_x else px0 + years.index(2017) * step
    x3 = (lead_x[0] + 18) if lead_x else xr - 100
    xs23, yt23, bw23, h23 = geo['2023']
    xend = xs23 + bw23 / 2
    ytop = plot_top - 26
    yhit = yt23 + 30
    assert yhit < yt23 + h23
    for (xa, ya, xb, yb) in ((x3, ylv, xr, ylv), (xr, ylv, xr, ytop), (xr, ytop, xend, ytop), (xend, ytop, xend, yhit)):
        s.append('<path class="lead" d="M %.1f %.1f L %.1f %.1f" fill="none" stroke="%s" stroke-width="3"/>'
                 % (xa, ya, xb, yb, INK))
    s.append('<circle class="leadend" cx="%.1f" cy="%.1f" r="7" fill="%s"/>' % (xend, yhit, INK))
    s.append('</svg>')
    parts.append('<div style="margin-top:34px">%s</div>' % ''.join(s))

    # ---- panel A (second): ranked bars, the whole span; Health the longest
    parts.append(H('f1.panelA', img, 'panel', 'The whole span, {span.first} to {span.last}: all {span.ncat} '
                   'categories, largest first', cls='panelhead'))
    rowh, top, x0, L = 138, 70, 1200, 1050
    EXTRA = 44
    EXTRA2 = 2 * EXTRA
    hA = top + rowh * len(cats) + 10 + EXTRA2
    maxs = float(V('cat.%s.obl' % cats[0]))
    s = ['<svg width="2780" height="%d" viewBox="0 0 2780 %d" xmlns="http://www.w3.org/2000/svg"><defs>%s</defs>'
         % (hA, hA, hatch_def('hA', COL[ed], HATCH_INK))]
    s.append(T('f1.A.colhead', img, 'axis_head', 'Share of the whole', 2780, 36, 30, 600, 'end', INK2))
    sublines = {
        '3': 'Largest sectors: {sec.11.name} {sec.11.obl}, {sec.16.name} {sec.16.obl}, {sec.17.name} {sec.17.obl}',
        '7': 'Its two sectors: {sec.37.name} {sec.37.obl}; {sec.38.name} {sec.38.obl}',
        '5': 'Hatched, {sec.25.obl}: {sec.25.name}, ' + G3A,
        '8': '{q.ruling.ps_gloss}: the sectors {sec.41.name} {sec.41.obl} and {sec.42.name} {sec.42.obl}',
        '2': 'Largest sector: {sec.8.name} {sec.8.obl}',
        '4': 'Largest sectors: {sec.20.name} {sec.20.obl}, {sec.24.name} {sec.24.obl}, {sec.23.name} {sec.23.obl}',
        '1': 'Largest sectors: {sec.6.name} {sec.6.obl}, {sec.4.name} {sec.4.obl}',
        '6': 'Sectors: {sec.36.name} {sec.36.obl}, {sec.35.name} {sec.35.obl}',
        '9': 'One sector, {sec.52.name}: too small to draw at this scale',
    }
    rowy = {}
    for i, c in enumerate(cats):
        y = top + i * rowh + (EXTRA2 if i > cats.index(ed) else 0)
        cy = y + 44
        rowy[c] = cy
        v = float(V('cat.%s.obl' % c))
        ln = L * v / maxs
        name_w = 800 if c == ha else 600
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#9a958b" stroke-width="2"/>' % (x0 - 1, cy - 38, x0 - 1,
                                                                                           cy + 38))
        s.append(T('f1.A.name.%s' % c, img, 'label', '{cat.%s.name}' % c, 0, cy + 16, 48, name_w, 'start', INK))
        if c == ed:
            rest = float(V('ed.rest'))
            lr = L * rest / maxs
            s.append('<rect data-bar="%s" x="%d" y="%d" width="%.1f" height="58" fill="%s"/>' % (c, x0, cy - 29, lr - 3, COL[c]))
            s.append('<rect data-bar="%s" x="%.1f" y="%d" width="%.1f" height="58" fill="url(#hA)"/>' % (c, x0 + lr, cy - 29, ln - lr))
        elif ln >= 1:
            s.append('<rect data-bar="%s" x="%d" y="%d" width="%.1f" height="58" fill="%s"/>' % (c, x0, cy - 29, ln, COL[c]))
        s.append(T('f1.A.amt.%s' % c, img, 'value', '{cat.%s.obl}' % c, x0 + max(ln, 0) + 22, cy + 16, 46,
                   800 if c == ha else 700, 'start', INK))
        s.append(T('f1.A.share.%s' % c, img, 'value', '{cat.%s.share}' % c, 2780, cy + 18, 52 if float(V('cat.%s.share' % c))
                   >= 1 else 34, 800 if c == ha else 700, 'end', INK))
        s.append(T('f1.A.sub.%s' % c, img, 'label', sublines[c], 0, cy + 76, 31, 400, 'start', INK2,
                   extra_ids=('bs.gloss.both', 'bs.b.s25.matched', 'bs.branch', 'bs.b.s25.budget_support', 'bs.b.s25.cash_transfer', 'bs.b.top.2') if c == ed else ()))
        if c == ed:
            s.append(T('f1.A.sub.5c', img, 'label', G3B, 0, cy + 76 + EXTRA, 31, 400, 'start', INK2, extra_ids=('bs.gloss.both', 'bs.b.s25.matched', 'bs.branch', 'bs.b.s25.budget_support', 'bs.b.s25.cash_transfer', 'bs.b.top.2')))
            s.append(T('f1.A.sub.5b', img, 'label', 'Other sectors {ed.rest}, largest {sec.29.name} {sec.29.obl} and '
                       '{sec.28.name} {sec.28.obl}', 0, cy + 76 + EXTRA2, 31, 400, 'start', INK2))
    # round 4: the second point. A bracket over the rows of the three categories below Democracy, Human Rights, and
    # Governance, set against Program Support.
    three = [c for c in cats if c in ('4', '1', '6')]
    yb0, yb1, bx = rowy[three[0]] - 34, rowy[three[-1]] + 34, 1900
    s.append('<path class="bracket" d="M %d %d L %d %d L %d %d L %d %d" fill="none" stroke="%s" stroke-width="3"/>'
             % (bx - 22, yb0, bx, yb0, bx, yb1, bx - 22, yb1, INK))
    ym = (yb0 + yb1) / 2
    s.append(T('f1.A.ps3.a', img, 'callout', 'These three together: {r4.ps3.obl},', bx + 30, ym - 34, 34, 700, 'start',
               INK, extra_ids=('cat.4.obl', 'cat.1.obl', 'cat.6.obl')))
    s.append(T('f1.A.ps3.b', img, 'callout', "less than {cat.8.name}'s {cat.8.obl},", bx + 30, ym + 16, 34, 400,
               'start', INK, extra_ids=('r4.ps3.lt_ps',)))
    s.append(T('f1.A.ps3.c', img, 'callout', 'which is {r4.ps.cents} of every dollar.', bx + 30, ym + 66, 34, 400, 'start',
               INK, extra_ids=('cat.8.share',)))
    s.append('</svg>')
    parts.append('<div style="margin-top:18px">%s</div>' % ''.join(s))

    # ---- foot (unchanged)
    foot = []
    foot.append(H('f1.foot.not', img, 'foot', 'Not shown: fiscal year 2000 ({yr.2000.s25_pct} of USAID\'s {yr.2000.obl} '
                  'that year is filed under {sec.25.name}; the site says data before 2001 "did not contain detailed, '
                  'activity-level information, nor did it contain disbursements"); fiscal years 2026 and 2027 (the '
                  "file's latest transaction is dated {src.latest_date}); activities USAID funded but another agency "
                  'managed. {cat.9.name} holds {cat.9.obl}. Shares are rounded to whole percents.',
                  extra_ids=('q.site.pre2001', 'yr.2027.rows', 'span.first')))
    foot.append(H('f1.foot.withheld', img, 'foot', 'The partner named in the call-out, for the {ukr.s25} filed for '
                  'Ukraine: {q.ruling.withheld}', extra_ids=('bs.c.withheld_pct', 'bs.c.withheld')))
    foot.append(H('f1.foot.req', img, 'required', '{q.required}', cls='req'))
    foot.append(H('f1.foot.src', img, 'source', 'Source: ForeignAssistance.gov, the complete dataset '
                  '(us_foreign_aid_complete.csv) as the site built it on {src.build_date}, {src.rows} rows; every '
                  'number recomputed by script from that file.', cls='src', extra_ids=('src.sha256',)))
    parts.append('<div class="foot">%s</div>' % ''.join(foot))
    return page(parts)


def page(parts):
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s</style></head><body><div id="page">%s</div>'
            '</body></html>' % (CSS, ''.join(parts)))


# ------------------------------------------------------------------------------------------------ figure 2
def figure2():
    img = 'figure_2'
    drg = V('sec.8.cat')
    secs = sorted([k.split('.')[1] for k in R if re.fullmatch(r'sec\.\d+\.cat', k) and V(k) == drg] + ['46'],
                  key=lambda s: -float(V('sec.%s.obl' % s)))
    parts = []
    parts.append('<div class="kick">%s%s</div>' % (
        H('f2.kicker', img, 'kicker', "USAID's money by the government's own categories: one category's sectors",
          tag='span'),
        H('f2.kicker_r', img, 'kicker', "From ForeignAssistance.gov's complete file", tag='span')))
    parts.append(H('f2.title', img, 'title', '{cat.%s.name}: {cat.%s.obl} of what USAID managed from {span.first} to '
                   '{span.last}, in the government\'s own {drg.nsec} sectors' % (drg, drg), cls='title'))
    parts.append(H('f2.sub', img, 'subtitle', 'Obligations for activities USAID managed, by the US Sector '
                   'ForeignAssistance.gov gives each activity within the US Category {cat.%s.name} ({cat.%s.share} of '
                   'the whole {tot.obl}). Below them, apart and not added: one purpose code the same activities also '
                   'carry.' % (drg, drg), cls='sub'))
    parts.append(H('f2.panelA', img, 'panel', 'The category\'s {drg.nsec} sectors, as the government names them',
                   cls='panelhead'))
    rowh, top, x0, L = 120, 40, 1300, 1150
    hA = top + rowh * len(secs) + 10
    maxs = float(V('sec.%s.obl' % secs[0]))
    s = ['<svg width="2780" height="%d" viewBox="0 0 2780 %d" xmlns="http://www.w3.org/2000/svg">' % (hA, hA)]
    for i, sc in enumerate(secs):
        cy = top + i * rowh + 40
        v = float(V('sec.%s.obl' % sc))
        ln = L * v / maxs
        s.append(T('f2.A.name.%s' % sc, img, 'label', '{sec.%s.name}' % sc, 0, cy + 16, 44, 700, 'start', INK))
        if ln >= 1:
            s.append('<rect x="%d" y="%d" width="%.1f" height="58" fill="%s"/>' % (x0, cy - 29, ln, COL[drg]))
        txt = '{sec.%s.obl}' % sc if v > 0 else '{sec.%s.obl}: no USAID-managed activity is filed here' % sc
        s.append(T('f2.A.amt.%s' % sc, img, 'value', txt, x0 + ln + 22, cy + 16, 44, 700, 'start', INK))
    s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#bdb8ae" stroke-width="2"/>' % (x0, top - 10, x0, hA - 30))
    s.append('</svg>')
    parts.append('<div style="margin-top:22px">%s</div>' % ''.join(s))
    # the purpose code, apart
    box = ['<div style="margin-top:56px;border:3px solid %s;padding:36px 44px;max-width:2780px">' % INK]
    box.append(H('f2.B.head', img, 'panel', 'Apart, not added to the sectors above: a purpose code',
                 cls='panelhead', style='margin-top:0'))
    box.append(H('f2.B.line', img, 'value', 'Purpose code 15153, "{p15153.name}": {p15153.obl}, {p15153.share} of all '
                 'USAID-managed obligations from {span.first} to {span.last}', style='font-size:50px;font-weight:800;'
                 'margin-top:22px;line-height:1.25', extra_ids=('tot.obl',)))
    box.append(H('f2.B.where', img, 'label', 'A second label on some of the same dollars: {p15153.in_cs_gg} of it is '
                 'filed under the sectors {sec.10.name} and {sec.8.name}, so it is not added to them.',
                 style='font-size:36px;color:%s;margin-top:18px' % INK2))
    box.append(H('f2.B.label', img, 'required', '{q.ruling.label}', style='font-size:38px;font-weight:600;'
                 'margin-top:26px;line-height:1.4'))
    box.append('</div>')
    parts.append(''.join(box))
    foot = [H('f2.foot.req', img, 'required', '{q.required}', cls='req', style='margin-top:0'),
            H('f2.foot.src', img, 'source', 'Source: ForeignAssistance.gov, the complete dataset '
              '(us_foreign_aid_complete.csv) as the site built it on {src.build_date}, {src.rows} rows; every number '
              'recomputed by script from that file.', cls='src', extra_ids=('src.sha256',))]
    parts.append('<div class="foot">%s</div>' % ''.join(foot))
    return page(parts)


MEASURE_JS = """
() => {
  const out = [];
  for (const e of document.querySelectorAll('[data-el]')) {
    const r = e.getBoundingClientRect();
    out.push([e.getAttribute('data-el'), r.left, r.top, r.right, r.bottom]);
  }
  for (const e of document.querySelectorAll('svg rect:not(.band), svg path, svg circle')) {
    const r = e.getBoundingClientRect();
    out.push(['__mark', r.left, r.top, r.right, r.bottom]);
  }
  const p = document.getElementById('page').getBoundingClientRect();
  return {els: out, page: [p.left, p.top, p.right, p.bottom]};
}
"""


def overlaps(dom, H):
    faults = []
    els = [e for e in dom['els'] if e[0] != '__mark']
    marks = [e for e in dom['els'] if e[0] == '__mark']
    nest = {}
    for a in els:
        if a[1] < 0 or a[2] < 0 or a[3] > W + 0.5 or a[4] > H + 0.5:
            faults.append('outside page: %s' % a[0])
    for i, a in enumerate(els):
        for b in els[i + 1:]:
            ix = min(a[3], b[3]) - max(a[1], b[1])
            iy = min(a[4], b[4]) - max(a[2], b[2])
            if ix > 1 and iy > 1:
                # an element inside another (a span inside its div) is not a collision
                inside = (a[1] <= b[1] + 1 and a[3] >= b[3] - 1 and a[2] <= b[2] + 1 and a[4] >= b[4] - 1) or \
                         (b[1] <= a[1] + 1 and b[3] >= a[3] - 1 and b[2] <= a[2] + 1 and b[4] >= a[4] - 1)
                if not inside:
                    faults.append('overlap: %s / %s' % (a[0], b[0]))
    for a in els:
        if not (a[0].startswith('f1.B.tot') or a[0].startswith('f1.B.call') or a[0].startswith('f1.A.amt') or
                a[0].startswith('f1.A.sub') or a[0].startswith('f1.A.name') or a[0].startswith('f1.B.v.') or
                a[0].startswith('f1.A.ps3') or a[0].startswith('f1.B.year') or a[0].startswith('f1.B.share')):
            continue
        for m in marks:
            ix = min(a[3], m[3]) - max(a[1], m[1])
            iy = min(a[4], m[4]) - max(a[2], m[2])
            if ix > 2 and iy > 2:
                faults.append('text on a mark: %s' % a[0])
                break
    return faults


def write_elements():
    with open(os.path.join(OUT, 'elements.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        w.writerow(['element', 'image', 'kind', 'text', 'record_ids'])
        for e in ELS:
            w.writerow(e)
    print('draw: %d elements' % len(ELS))


def main():
    os.makedirs(OUT, exist_ok=True)
    if '--elements-only' in sys.argv:
        figure1()
        figure2()
        write_elements()
        return
    from playwright.sync_api import sync_playwright
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    allfaults = []
    with sync_playwright() as pw:
        # if the playwright Chromium is not found, the system Chrome renders the same HTML
        br = pw.chromium.launch() if os.path.isdir(os.environ.get('PLAYWRIGHT_BROWSERS_PATH', '/nonexistent')) else \
            pw.chromium.launch(executable_path='/usr/bin/google-chrome',
                               args=['--headless=new', '--disable-crash-reporter', '--disable-crashpad-for-testing',
                                     '--crash-dumps-dir=' + os.path.join(OUT, 'chrome_home')],
                               env=dict(os.environ, HOME=os.path.join(OUT, 'chrome_home'),
                                        XDG_CONFIG_HOME=os.path.join(OUT, 'chrome_home'),
                                        XDG_CACHE_HOME=os.path.join(OUT, 'chrome_home')))
        pg = br.new_page(viewport={'width': W, 'height': 2000}, device_scale_factor=1)
        pg.set_content(figure1(), wait_until='load')
        pg.evaluate('document.fonts.ready')
        rx = pg.evaluate("Math.max(...[...document.querySelectorAll('[data-el^=\"f1.B.call\"]')].map(e => "
                         "e.getBoundingClientRect().right))") - 110
        rx = (pg.evaluate("document.querySelector('[data-el=\"f1.B.call3\"]').getBoundingClientRect().right") - 110,
              rx)
        pg.close()
        del ELS[:]
        pages = [('figure', figure1(lead_x=rx)), ('figure_2', figure2())]
        for name, doc in pages:
            pg = br.new_page(viewport={'width': W, 'height': 2000}, device_scale_factor=1)
            pg.set_content(doc, wait_until='load')
            pg.evaluate('document.fonts.ready')
            Hh = int(pg.evaluate("document.getElementById('page').getBoundingClientRect().height"))
            Hh += Hh % 2
            pg.set_viewport_size({'width': W, 'height': Hh})
            dom = pg.evaluate(MEASURE_JS)
            faults = overlaps(dom, Hh)
            png = os.path.join(OUT, name + '.png')
            pg.screenshot(path=png, full_page=False, clip={'x': 0, 'y': 0, 'width': W, 'height': Hh})
            pg.close()
            open(os.path.join(OUT, name + '.html'), 'w', encoding='utf-8').write(doc)
            im = Image.open(png).convert('RGB')
            im.save(png)
            for wpx in (1600, 1200, 560):  # round 4: and a 1600 copy
                im.resize((wpx, round(Hh * wpx / W)), Image.LANCZOS).save(os.path.join(OUT, '%s_%d.png' % (name, wpx)))
            print('build: %s %d x %d, %d layout faults%s' % (name, W, Hh, len(faults),
                                                             (': ' + '; '.join(faults[:12])) if faults else ''))
            allfaults += faults
        br.close()
    write_elements()
    if allfaults:
        sys.exit('build: %d layout faults' % len(allfaults))


if __name__ == '__main__':
    main()
