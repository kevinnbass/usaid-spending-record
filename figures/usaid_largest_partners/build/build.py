#!/usr/bin/env python3
"""build.py: draw the top-partners roster (two images) from record.tsv with matplotlib (pixel coordinates, 1 pt = 1 px).

Run: MPLCONFIGDIR=<writable dir> python3 -I -B build/build.py <record_dir> <out_dir>
Every number, name and quotation on the images is a record.tsv display cell, joined by layout words registered with L()
(headings, joiners, the owner's required sentences), which go to out/layout_words.json and are marked in elements.tsv.
Writes <out_dir>/figure.png (rows 1-20) and figure_2.png (rows 21-40, the other named partners, the U.S. government's
own agencies, the labels that name no partner), each 3000 wide with _1600, _1200 and _560 copies, elements.tsv,
layout.json, layout_words.json. Never removes anything
(new file, then rename).
"""
import csv
import sys
import json
import os
from decimal import Decimal as D

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from matplotlib.transforms import Bbox
from PIL import Image

RECDIR = sys.argv[1].rstrip('/')
OUT = sys.argv[2].rstrip('/')
W, HBIG = 3000, 9000
PX_PER_B = 32.0                 # one dollar scale for every bar of both images
AXIS_MAX_B = 45
INK, INK2, INK3, RULE, PAPER, ACC = '#191919', '#474747', '#5e5e5e', '#dedad2', '#fbfaf7', '#a3271f'
CAT_COL = {'Humanitarian Assistance': '#d2352b', 'Health': '#2f63a8', 'Economic Development': '#5f7d32',
           'Education and Social Services': '#3f9b9b', 'Democracy, Human Rights, and Governance': '#7656a6',
           'Peace and Security': '#46525e', 'Environment': '#a3bd73', 'Program Support': '#a9a49a',
           'Multi-sector': '#d9cfb4'}
STRIP_COL = {'top': '#191919', 'rest': '#8d8a83', 'usg': '#4f6a8a', 'red': '#c9c4b8', 'unn': '#ece8de'}
X0, XR = 70, 2930
X_RANK, X_NAME, NAME_W = 70, 140, 800
X_BAR = 1000
plt.rcParams['hatch.linewidth'] = 3.0
plt.rcParams['hatch.color'] = '#ffffff'

rec = {r['id']: r for r in csv.DictReader(open(RECDIR + '/record.tsv', newline='', encoding='utf-8'), delimiter='\t',
                                          quoting=csv.QUOTE_NONE)}
data = json.load(open(RECDIR + '/data.json'))
CATS = data['cats']
LAYOUT = {}


def S(i):
    return rec[i]['display']


def V(i):
    return rec[i]['value']


def L(i, t):
    assert LAYOUT.get(i, t) == t, i
    LAYOUT[i] = t
    return t


class Canvas:
    def __init__(self, n):
        self.n = n
        self.fig = plt.figure(figsize=(W / 72, HBIG / 72), dpi=72)
        self.fig.patch.set_facecolor(PAPER)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, W)
        self.ax.set_ylim(HBIG, 0)
        self.ax.axis('off')
        self.r = self.fig.canvas.get_renderer()
        self.elements, self.texts, self.rects = [], [], []

    def width(self, s, size, weight='normal', style='normal'):
        fp = FontProperties(family='Inter', weight=weight, size=size, style=style)
        return self.r.get_text_width_height_descent(s, fp, ismath=False)[0]

    def wrap(self, s, size, weight, maxw):
        lines, cur = [], ''
        for word in s.split(' '):
            t = (cur + ' ' + word) if cur else word
            if cur and self.width(t, size, weight) > maxw:
                lines.append(cur)
                cur = word
            else:
                cur = t
        lines.append(cur)
        return lines

    def text(self, eid, kind, s, refs, x, y, size, weight='normal', color=INK, maxw=None, va='top', ha='left',
             ls=1.3, style='normal'):
        eid = '%d.%s' % (self.n, eid)
        lines = self.wrap(s, size, weight, maxw) if maxw else [s]
        t = self.ax.text(x, y, '\n'.join(lines), fontsize=size, fontfamily='Inter', fontweight=weight, color=color,
                         va=va, ha=ha, linespacing=ls, parse_math=False, fontstyle=style)
        bb = t.get_window_extent(renderer=self.r)
        box = {'id': eid, 'x': bb.x0, 'y': HBIG - bb.y1, 'w': bb.width, 'h': bb.height, 'font': size,
               'lines': len(lines)}
        self.texts.append(box)
        self.elements.append((self.n, eid, kind, s, refs))
        return box['y'] + box['h']

    def rect(self, rid, kind, x, y, w, h, face, edge=None, lw=0, hatch=None, usd=None):
        p = Rectangle((x, y), w, h, facecolor=face, edgecolor=edge if edge else face, linewidth=lw, hatch=hatch)
        self.ax.add_patch(p)
        self.rects.append({'id': '%d.%s' % (self.n, rid), 'kind': kind, 'x': x, 'y': y, 'w': w, 'h': h,
                           'usd': None if usd is None else str(usd), 'face': face, 'hatch': hatch or ''})

    def hline(self, y, x0=X0, x1=XR, color=RULE, lw=2):
        self.ax.plot([x0, x1], [y, y], color=color, linewidth=lw, solid_capstyle='butt')


def bar(c, rid, x, y, h, cats, hatch=None):
    """Stacked bar by the nine US Categories; each width is the record's dollars times PX_PER_B."""
    cur = x
    for i, cn in enumerate(CATS):
        v = D(cats[cn])
        if v <= 0:
            continue
        w = float(v) / 1e9 * PX_PER_B
        c.rect('%s.seg%d' % (rid, i), 'segment', cur, y, w, h, CAT_COL[cn], hatch=hatch, usd=v)
        cur += w
    return cur


def years(p):
    a, b = V(p + 'act.fy1'), V(p + 'act.fy2')
    return S(p + 'act.fy1') if a == b else '%s-%s' % (S(p + 'act.fy1'), b)


def header(c, part):
    y = 60
    y = c.text('kick', 'kicker', L('kicka', "USAID'S IMPLEMENTING PARTNERS, RANKED · FISCAL YEARS ") + S('span.first') +
               L('kickb', '-') + S('span.last') + L('kick%d' % part, ' · %d OF 2' % part), ['span.first', 'span.last'],
               X0, y, 28, 'bold', ACC) + 20
    if part == 1:
        t = (S('top.pct') + L('t1b', ' of the ') + S('tot.obl') +
             L('t1c3', ' obligated for activities USAID managed was obligated to 40 named partners. For ') +
             S('wh.red.pct') +
             L('t1d', ", the file withholds the partner's name."))
        y = c.text('title', 'title', t, ['top.pct', 'tot.obl', 'wh.red.pct'], X0, y, 58, 'bold', INK, XR - X0, ls=1.18) + 24
        sub = (L('s1a', 'Every dollar of obligations for activities USAID managed, fiscal years ') + S('span.first') +
               L('s1b', ' to ') + S('span.last') + L('s1c', ', by the implementing partner as ForeignAssistance.gov\'s '
               'complete file names it (name and id as printed; none merged). Each bar is coloured by the US Category '
               'the government filed the dollars under. The U.S. government\'s own agencies are not ranked. Rows 21 '
               'to 40, the other named partners, the U.S. government\'s own agencies and the labels that withhold a '
               'name: image 2.'))
        y = c.text('sub', 'subtitle', sub, ['span.first', 'span.last'], X0, y, 31, 'normal', INK2, XR - X0) + 30
    else:
        t = (L('t2a3', 'Rows 21 to 40; ') + S('rest.obl') + L('t2b3', ' was obligated to the other ') + S('rest.n') +
             L('t2c3', ' named partners') +
             L('t2e', "; apart: the U.S. government's own agencies, ") + S('usg.obl') + L('t2f', ', and ') +
             S('wh.red.obl') + L('t2d', " sits under labels that withhold the partner's name"))
        y = c.text('title', 'title', t, ['rest.n', 'rest.obl', 'usg.obl', 'wh.red.obl'], X0, y, 54, 'bold', INK,
                   XR - X0, ls=1.18) + 24
        sub = (L('s2a', 'Same dollar scale as image 1. Obligations for activities USAID managed, fiscal years ') +
               S('span.first') + L('s1b', ' to ') + S('span.last') + L('s2b', ', coloured by the US Category the '
               'government filed them under.'))
        y = c.text('sub', 'subtitle', sub, ['span.first', 'span.last'], X0, y, 31, 'normal', INK2, XR - X0) + 30
    return y


def strip(c, y):
    """The whole, split in five: the 40, the other named partners, the U.S. government's own agencies, withheld
    (Redacted), labels naming no partner."""
    tot = D(V('tot.obl'))
    BOXH = 300
    c.rect('stripbox', 'box', X0, y, XR - X0, BOXH, '#f1eee6')
    c.rect('stripedge', 'box', X0, y, 8, BOXH, ACC)
    yy = c.text('strip.head', 'strip', L('sh1', 'The whole: ') + S('tot.obl') + L('sh2', ' obligated, fiscal years ') +
                S('span.first') + L('s1b', ' to ') + S('span.last') + L('sh3b', ', in five parts'),
                ['tot.obl', 'span.first', 'span.last'], X0 + 36, y + 22, 30, 'bold', INK) + 16
    x = X0 + 36
    full = XR - X0 - 72
    parts = [('top', D(V('top.obl')), L('sp1', '40 largest named partners'), 'top.obl', 'top.pct', None),
             ('rest', D(V('rest.obl')), L('sp2', 'the other ') + S('rest.n') + L('sp3', ' named partners'), 'rest.obl',
              'rest.pct', None),
             ('usg', D(V('usg.obl')), L('sp8', "the U.S. government's own agencies"), 'usg.obl', 'usg.pct', None),
             ('red', D(V('wh.red.obl')), L('sp4', 'name withheld ("Redacted")'), 'wh.red.obl', 'wh.red.pct', '//'),
             ('unn', D(V('wh.unn.obl')), L('sp5', 'labels that name no partner'), 'wh.unn.obl', 'wh.unn.pct', None)]
    xs = []
    h_of = {p[0]: p[5] for p in parts}
    for key, v, lab, r1, r2, h in parts:
        w = float(v / tot) * full
        c.rect('strip.%s' % key, 'strip', x, yy, w, 56, STRIP_COL[key], hatch=h, usd=v,
               edge='#8d8a83' if key == 'unn' else None, lw=2 if key == 'unn' else 0)
        xs.append((x, w, key, lab, r1, r2))
        x += w
    ylab = yy + 70
    ystack = yy + 70
    for i, (x, w, key, lab, r1, r2) in enumerate(xs):
        refs = [r1, r2] + (['rest.n'] if key == 'rest' else [])
        if i < 2:
            c.text('strip.%s.pct' % key, 'strip', S(r2), [r2], x, ylab, 34, 'bold', INK)
            c.text('strip.%s.lab' % key, 'strip', lab + L('sp6', ', ') + S(r1), refs, x, ylab + 44, 22, 'normal', INK2)
        else:
            # the three parts set apart are narrow: their labels stand stacked under the right end, right-aligned,
            # each with a swatch of its part
            lt = lab + L('sp6', ', ') + S(r1) + L('sp7', ': ') + S(r2)
            c.text('strip.%s.lab' % key, 'strip', lt, refs, XR - 36, ystack, 24, 'bold', INK2, ha='right')
            sw = c.width(lt, 24, 'bold')
            c.rect('strip.%s.sw' % key, 'key', XR - 36 - sw - 40, ystack + 4, 28, 28, STRIP_COL[key], hatch=h_of[key],
                   edge='#8d8a83' if key == 'unn' else None, lw=2 if key == 'unn' else 0)
            ystack += 42
    return y + BOXH + 26


def key(c, y, withheld):
    x = X0
    items = [(cn, CAT_COL[cn], None) for cn in CATS]
    if withheld:
        items.append((L('kw', 'name withheld: the same colours, hatched'), '#9a958b', '//'))
    for i, (lab, col, h) in enumerate(items):
        w = c.width(lab, 24) + 70
        if x + w > XR:
            x = X0
            y += 40
        c.rect('key.%d' % i, 'key', x, y + 4, 26, 26, col, hatch=h)
        refs = ['cat.%d.name' % CATS.index(lab)] if lab in CATS else []
        c.text('key.%d.t' % i, 'key', lab, refs, x + 36, y, 24, 'normal', INK2)
        x += w
    y += 44
    y = c.text('key.note', 'note', L('kn', 'Under each name: the partner category and sub-category as the file prints '
               'them, then its largest US Category. Under each bar: its largest activity as the file names it '
               '(largest country, fiscal years, obligations).'), [], X0, y, 22, 'normal', INK3, XR - X0) + 26
    return y


def axis(c, y):
    c.text('axis.t', 'axis', L('ax', 'Obligations, fiscal years ') + S('span.first') + L('s1b', ' to ') +
           S('span.last') + L('ax2', ', by US Category'), ['span.first', 'span.last'], X_BAR, y, 24, 'bold', INK2)
    y += 44
    for b in range(0, AXIS_MAX_B + 1, 5):
        x = X_BAR + b * PX_PER_B
        c.text('axis.%d' % b, 'axis', L('ax%d' % b, '$%dB' % b), [], x, y, 21, 'normal', INK3, ha='center')
        c.ax.plot([x, x], [y + 30, y + 40], color='#999999', linewidth=2)
    c.hline(y + 40, X_BAR, X_BAR + AXIS_MAX_B * PX_PER_B, '#bbbbbb', 2)
    return y + 58


def row(c, p, y):
    pre = 'p%02d.' % p['rank']
    rid = 'r%02d' % p['rank']
    c.text(rid + '.rank', 'rank', str(p['rank']), [pre + 'id'], X_RANK, y, 30, 'bold', INK3)
    yl = c.text(rid + '.name', 'name', S(pre + 'name'), [pre + 'name'], X_NAME, y, 30, 'bold', INK, NAME_W, ls=1.2)
    sub = S(pre + 'psub') + L('j1', ' · largest: ') + S(pre + 'topcat') + L('j2', ' ') + S(pre + 'topcat_pct')
    yl = c.text(rid + '.pcat', 'pcat', sub, [pre + 'pcat', pre + 'psub', pre + 'topcat', pre + 'topcat_pct'], X_NAME,
                yl + 6, 21, 'normal', INK3, NAME_W)
    xe = bar(c, rid + '.bar', X_BAR, y + 2, 34, p['cats'])
    c.rects.append({'id': '%d.%s.bar' % (c.n, rid), 'kind': 'bar', 'x': X_BAR, 'y': y + 2, 'w': xe - X_BAR, 'h': 34,
                    'usd': V(pre + 'obl'), 'face': '', 'hatch': ''})
    c.text(rid + '.amt', 'amount', S(pre + 'obl'), [pre + 'obl'], xe + 16, y, 30, 'bold', INK)
    aw = c.width(S(pre + 'obl'), 30, 'bold')
    c.text(rid + '.pct', 'share', S(pre + 'pct'), [pre + 'pct'], xe + 16 + aw + 18, y + 4, 24, 'normal', INK3)
    n = int(V(pre + 'act.ncty'))
    place = S(pre + 'act.cty')
    prefs = [pre + 'act.cty']
    if n > 1:
        place += L('j3', ' (') + S(pre + 'act.cty_pct') + L('j4', ') and others')
        prefs.append(pre + 'act.cty_pct')
    act = (L('j5', 'Largest activity: "') + S(pre + 'act.name') + L('j6', '", ') + place + L('j7', ', ') + years(pre) +
           L('j7', ', ') + S(pre + 'act.obl'))
    yr = c.text(rid + '.act', 'activity', act, [pre + 'act.name'] + prefs + [pre + 'act.fy1', pre + 'act.fy2',
                pre + 'act.obl'], X_BAR, y + 48, 21, 'normal', INK2, XR - X_BAR)
    yb = max(yl, yr) + 18
    c.hline(yb, X0, XR, RULE, 2)
    return yb + 16


def rest_row(c, y):
    c.rect('restbox', 'box', X0, y - 10, XR - X0, 120, '#f1eee6')
    c.text('rest.name', 'name', L('rn1', 'The other ') + S('rest.n') + L('rn2', ' named partners'), ['rest.n'], X_NAME, y,
           30, 'bold', INK, NAME_W)
    cut = AXIS_MAX_B * PX_PER_B
    tot = D(V('rest.obl'))
    # cut bar: its category split kept in proportion, drawn over the scale's full width and cut there
    cur = X_BAR
    for i, cn in enumerate(CATS):
        v = D(V('rest.cat.%d' % i))
        w = float(v / tot) * cut
        if w > 0:
            c.rect('rest.seg%d' % i, 'segment-cut', cur, y + 2, w, 34, CAT_COL[cn], usd=v)
        cur += w
    xe = X_BAR + cut
    c.ax.add_patch(Rectangle((xe - 40, y - 4), 16, 46, facecolor='#f1eee6', edgecolor='#f1eee6', zorder=5))
    c.ax.plot([xe - 46, xe - 30], [y + 44, y - 6], color=INK, linewidth=3, zorder=6)
    c.ax.plot([xe - 34, xe - 18], [y + 44, y - 6], color=INK, linewidth=3, zorder=6)
    c.text('rest.amt', 'amount', S('rest.obl'), ['rest.obl'], xe + 16, y, 30, 'bold', INK)
    aw = c.width(S('rest.obl'), 30, 'bold')
    c.text('rest.pct', 'share', S('rest.pct'), ['rest.pct'], xe + 16 + aw + 18, y + 4, 24, 'normal', INK3)
    c.text('rest.note', 'note', L('rn3', 'Cut at the edge of the scale: drawn to scale this bar would run past the image. '
           'Its colours keep their proportions.'), [], X_BAR, y + 50, 21, 'normal', INK2, XR - X_BAR)
    return y + 130


def usg_block(c, y):
    """The U.S. government's own agencies as the file names them: one group, never ranked, with its total and its
    largest three by name in small type (the owner's test 2)."""
    y += 10
    head = (L('ug1', "NOT RANKED: THE U.S. GOVERNMENT'S OWN AGENCIES AS THE FILE CLASSES THEM (") + S('usg.n') +
            L('ug2', ' IDS, ') + S('usg.obl') + L('wh3', ', ') + S('usg.pct') + L('wh4', ')'))
    y = c.text('usg.head', 'heading', head, ['usg.n', 'usg.obl', 'usg.pct'], X0, y, 28, 'bold', ACC) + 12
    y = c.text('usg.sub', 'note', L('ug3', 'Every id whose partner sub-category the file prints as "Government - United '
               'States", in one bar on the same scale. The government itself, not a partner in the sense a reader takes.'),
               [], X0, y, 24, 'normal', INK2, XR - X0) + 18
    c.text('usg.name', 'name', L('ug4', "The U.S. government's own agencies"), [], X_NAME, y, 30, 'bold', INK, NAME_W)
    xe = bar(c, 'usg.bar', X_BAR, y + 2, 34, data['usg']['cats'])
    c.text('usg.amt', 'amount', S('usg.obl'), ['usg.obl'], xe + 16, y, 30, 'bold', INK)
    aw = c.width(S('usg.obl'), 30, 'bold')
    c.text('usg.pct', 'share', S('usg.pct'), ['usg.pct'], xe + 16 + aw + 18, y + 4, 24, 'normal', INK3)
    parts = []
    refs = []
    for j in (1, 2, 3):
        parts.append('"%s" %s' % (S('usg.u%d.name' % j), S('usg.u%d.obl' % j)))
        refs += ['usg.u%d.name' % j, 'usg.u%d.obl' % j]
    t = L('ug5', 'Largest three: ') + '; '.join(parts) + L('ug6', '. Every id with its dollars: LABELS_NOT_BODIES.tsv.')
    y = c.text('usg.top3', 'note', t, refs, X_BAR, y + 50, 21, 'normal', INK2, XR - X_BAR) + 22
    c.hline(y, X0, XR, RULE, 2)
    return y + 16


def withheld(c, y):
    y += 10
    head = (L('wh1', 'NOT RANKED: LABELS THE FILE PRINTS IN PLACE OF A NAME (') + S('wh.n_labels') + L('wh2', ' LABELS, ') +
            S('wh.all.obl') + L('wh3', ', ') + S('wh.all.pct') + L('wh4', ')'))
    y = c.text('wh.head', 'heading', head, ['wh.n_labels', 'wh.all.obl', 'wh.all.pct'], X0, y, 28, 'bold', ACC) + 12
    y = c.text('wh.sub', 'note', S('wh.n_redacted') + L('wh5', ' labels end in "Redacted": the partner\'s name is withheld, ') +
               S('wh.red.obl') + L('wh6', ' (') + S('wh.red.pct') + L('wh7', '), each label below as printed, on the '
               'same scale.'), ['wh.n_redacted', 'wh.red.obl', 'wh.red.pct'], X0, y, 24, 'normal', INK2, XR - X0) + 18
    for j, r in enumerate(data['labels']['red'], 1):
        pre = 'wh.r%d.' % j
        c.text('wh%d.name' % j, 'name', S(pre + 'name'), [pre + 'name'], X_NAME, y, 24, 'bold', INK2, NAME_W,
               style='italic')
        xe = bar(c, 'wh%d.bar' % j, X_BAR, y + 2, 26, r['cats'], hatch='//')
        if xe - X_BAR < 2:
            xe = X_BAR + 2
        c.text('wh%d.amt' % j, 'amount', S(pre + 'obl'), [pre + 'obl'], xe + 14, y, 24, 'bold', INK2)
        aw = c.width(S(pre + 'obl'), 24, 'bold')
        c.text('wh%d.pct' % j, 'share', S(pre + 'pct'), [pre + 'pct'], xe + 14 + aw + 14, y + 2, 21, 'normal', INK3)
        y += 42
    y += 14
    others = data['labels']['other']
    parts = []
    refs = ['wh.n_unnamed', 'wh.unn.obl', 'wh.unn.pct', 'wh.uv.n', 'wh.uv.obl']
    for j in range(1, len(others) + 1):
        parts.append('"%s" %s' % (S('wh.o%d.name' % j), S('wh.o%d.obl' % j)))
        refs += ['wh.o%d.name' % j, 'wh.o%d.obl' % j]
    t = (S('wh.n_unnamed') + L('wh8', ' labels name no partner, ') + S('wh.unn.obl') + L('wh6', ' (') + S('wh.unn.pct') +
         L('wh9', '): ') + S('wh.uv.n') + L('wh10', ' labels that begin "Unspecified Vendors - ", ') +
         S('wh.uv.obl') + L('wh11', ' together (the largest "') + S('wh.u1.name') + L('wh12', '" ') + S('wh.u1.obl') +
         L('wh13', '), and ') + '; '.join(parts) + L('wh14b', '. Every label with its dollars: LABELS_NOT_BODIES.tsv.'))
    refs += ['wh.u1.name', 'wh.u1.obl']
    y = c.text('wh.unn', 'note', t, refs, X0, y, 22, 'normal', INK2, XR - X0) + 20
    return y


def foot(c, y):
    c.hline(y, X0, XR, '#bbbbbb', 3)
    y += 22
    req = (L('f1', 'Categories are the U.S. government\'s own: ForeignAssistance.gov labels each activity with a US '
           'Category and a US Sector. A label says how an activity was filed, not what was done. Amounts are obligations: '
           'money committed for activities USAID managed, fiscal years ') + S('span.first') + L('s1b', ' to ') +
           S('span.last') + L('f2', ', in the dollars of each year (not adjusted for inflation), from the file the site '
           'built on ') + S('src.build_date') + L('f3', '.') + L('f4', ' The government withholds the partner\'s name for ')
           + S('wh.red.pct') + L('f5', ' of these dollars.'))
    y = c.text('foot.req', 'foot', req, ['span.first', 'span.last', 'src.build_date', 'wh.red.pct'], X0, y, 23, 'bold',
               INK, XR - X0) + 14
    n2 = (L('f6', 'Partners are ranked by Implementing Partner ID with the name the file prints for it; in these years '
          'each id has one name and each name one id, so nothing is merged. The file also prints bodies close to a ranked '
          'one under ids of their own (for example "') + S('mg.world_bank_group.n') +
          L('f7', ' ids of the sub-category Multilateral - World Bank Group"); merged, their obligations would be ') +
          S('mg.world_bank_group.obl') + L('f8b', ' at the same rank. Labels that withhold or do not give a name are '
          'never ranked, nor are the U.S. government\'s own agencies (sub-category "Government - United States"); '
          'foreign governments (sub-category "Government - Non United States") are bodies a reader takes as partners and '
          'are ranked. An obligation is a commitment in USAID\'s books, not a payment; the file does not show what any '
          'partner did with the money.'))
    y = c.text('foot.not', 'foot', n2, ['mg.world_bank_group.n', 'mg.world_bank_group.obl'], X0, y, 22, 'normal', INK2,
               XR - X0) + 14
    src = (L('f9', 'Source: ForeignAssistance.gov, the complete dataset (us_foreign_aid_complete.csv) as the site built it '
           'on ') + S('src.build_date') + L('f10', ', ') + S('src.rows') + L('f11', ' rows; Managing Agency USAID, '
           'transaction type Obligations; every number recomputed by script from that file.'))
    y = c.text('foot.src', 'foot', src, ['src.build_date', 'src.rows'], X0, y, 21, 'normal', INK3, XR - X0) + 40
    return y


def save(c, name, H):
    os.makedirs(OUT, exist_ok=True)
    tmp = OUT + '/.%s.tmp.png' % name
    c.fig.savefig(tmp, dpi=72, facecolor=PAPER, bbox_inches=Bbox([[0, (HBIG - H) / 72], [W / 72, HBIG / 72]]),
                  format='png')
    plt.close(c.fig)
    im = Image.open(tmp).convert('RGB')
    assert im.size[0] == W, im.size
    for wpx, suf in ((W, ''), (1600, '_1600'), (1200, '_1200'), (560, '_560')):
        t2 = OUT + '/.%s%s.tmp2.png' % (name, suf)
        (im if wpx == W else im.resize((wpx, round(im.size[1] * wpx / W)), Image.LANCZOS)).save(t2, optimize=True)
        os.replace(t2, OUT + '/%s%s.png' % (name, suf))
    os.replace(tmp, OUT + '/.%s.full.png' % name)
    return im.size


def main():
    allel, lay = [], {}
    # image 1
    c = Canvas(1)
    y = header(c, 1)
    y = strip(c, y)
    y = key(c, y, False)
    y = axis(c, y)
    for p in data['partners'][:20]:
        y = row(c, p, y)
    y = foot(c, y + 10)
    size1 = save(c, 'figure', y)
    allel += c.elements
    lay['1'] = {'texts': c.texts, 'rects': c.rects, 'height': y}
    # image 2
    c = Canvas(2)
    y = header(c, 2)
    y = key(c, y, True)
    y = axis(c, y)
    for p in data['partners'][20:]:
        y = row(c, p, y)
    y = rest_row(c, y + 6)
    y = usg_block(c, y)
    y = withheld(c, y)
    y = foot(c, y + 10)
    size2 = save(c, 'figure_2', y)
    allel += c.elements
    lay['2'] = {'texts': c.texts, 'rects': c.rects, 'height': y}
    lines = ['image\telement_id\tkind\ttext\trecord_ids']
    for n, eid, kind, s, refs in allel:
        lines.append('%d\t%s\t%s\t%s\t%s' % (n, eid, kind, s, ','.join(refs)))
    for path, txt in ((OUT + '/elements.tsv', '\n'.join(lines) + '\n'),
                      (OUT + '/layout.json', json.dumps(lay, indent=0)),
                      (OUT + '/layout_words.json', json.dumps(LAYOUT, indent=1))):
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as g:
            g.write(txt)
        os.replace(tmp, path)
    print('figure.png', size1, 'figure_2.png', size2, 'elements', len(allel))


if __name__ == '__main__':
    main()
