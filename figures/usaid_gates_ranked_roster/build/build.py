#!/usr/bin/env python3
"""Draw the ranked roster (two images) from record/record.tsv (under the output folder) with matplotlib (pixel coordinates, 1 pt = 1 px at 72 dpi).
Nothing on the figure is typed here that is not in the record, except the layout words registered through L() (headings, legend
words, joiners), written to layout_words.json and marked in elements.tsv.

Run: MPLCONFIGDIR=<writable dir> python -I -B build/build.py [output folder, default rebuilt/] (REPRODUCE.md)
Writes figure_1.png and figure_2.png (3000 wide) with _1600, _1200 and _560 copies, elements.tsv, layout.json (every text box, bar,
segment and mark as rendered, with font sizes), layout_words.json. Never removes anything (new file, then rename).
"""
import csv, json, os, re, sys
from decimal import Decimal as D
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties
from matplotlib.transforms import Bbox
from PIL import Image

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the entry folder
OUTROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ENTRY, 'rebuilt')
HERE = OUTROOT
os.makedirs(HERE, exist_ok=True)
W = 3000
HBIG = 9000
PX_PER_B = 40.0           # one dollar scale for every bar and every Gates mark, in both images
AXIS_MAX_B = 35
INK, INK2, INK3, RULE, PAPER, NOTE = '#191919', '#474747', '#5e5e5e', '#dedad2', '#fbfaf7', '#7a2a24'
CATS = [('humanitarian_assistance', 'Humanitarian Assistance', '#d2352b'),
        ('health', 'Health', '#2f63a8'),
        ('economic_development', 'Economic Development', '#5f7d32'),
        ('education_and_social_services', 'Education and Social Services', '#3f9b9b'),
        ('democracy_human_rights_and_governance', 'Democracy, Human Rights, and Governance', '#7656a6'),
        ('peace_and_security', 'Peace and Security', '#46525e'),
        ('environment', 'Environment', '#a3bd73'),
        ('program_support', 'Program Support', '#a9a49a'),
        ('multi_sector', 'Multi-sector', '#d9cfb4')]
MFG_FACE, MFG_EDGE = '#c9d6b2', '#5f7d32'
UNREACHED_EDGE = '#8a8a8a'
plt.rcParams['hatch.linewidth'] = 4.0

# columns (px)
X0, XR = 60, 2940
X_RANK, X_NAME, NAME_W = 60, 130, 620
X_BAR = 790
X_GRULE, X_GMARK = 2480, 2500

rec = {r['id']: r for r in csv.DictReader(open(HERE + '/record/record.tsv', newline='', encoding='utf-8'), delimiter='\t')}
V = lambda i: rec[i]['value']
LAYOUT = {}


def L(i, t):
    LAYOUT[i] = t
    return t


def money(v):
    v = D(v)
    a = abs(v)
    if a >= D('1e9'):
        s = f'${a / D("1e9"):.2f}B'
    elif a >= D('1e6'):
        s = f'${a / D("1e6"):.1f}M'
    else:
        s = f'${a:,.0f}'
    return ('-' if v < 0 else '') + s


def billion(v):
    return f'${D(v) / D("1e9"):.2f} billion'


def years(y):
    a, b = y.split('-')
    return f'FY{a}' if a == b else f'FY{a}-{b}'


def place(p):
    # the checked UNAIDS rows (F1) separate places with ', ' where the others use '; '
    parts = re.split(r'(?<=%\)); |(?<=%\)), ', p)
    return parts[0] + (' and others' if len(parts) > 1 else '')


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

    def width(self, s, size, weight):
        w, h, d = self.r.get_text_width_height_descent(s, FontProperties(family='Inter', weight=weight, size=size), ismath=False)
        return w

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

    def text(self, eid, kind, s, refs, x, y, size, weight='normal', color=INK, maxw=None, va='top', ha='left', ls=1.32, layout_only=False):
        """Draw one text element; return its bottom y (px, from the top). The element id is registered with its text and record ids."""
        eid = f'{self.n}.{eid}'
        lines = self.wrap(s, size, weight, maxw) if maxw else [s]
        t = self.ax.text(x, y, '\n'.join(lines), fontsize=size, fontfamily='Inter', fontweight=weight, color=color, va=va, ha=ha,
                         linespacing=ls, parse_math=False)
        bb = t.get_window_extent(renderer=self.r)
        box = {'id': eid, 'x': bb.x0, 'y': HBIG - bb.y1, 'w': bb.width, 'h': bb.height, 'font': size, 'lines': len(lines)}
        self.texts.append(box)
        self.elements.append((self.n, eid, kind, s, refs))
        return box['y'] + box['h']

    def rect(self, rid, kind, x, y, w, h, face, edge=None, lw=0, hatch=None, usd=None):
        p = Rectangle((x, y), w, h, facecolor=face, edgecolor=edge if edge else face, linewidth=lw, hatch=hatch)
        self.ax.add_patch(p)
        self.rects.append({'id': rid, 'kind': kind, 'x': x, 'y': y, 'w': w, 'h': h, 'usd': None if usd is None else f'{usd:.2f}', 'face': face, 'hatch': hatch or ''})

    def hline(self, y, x0=X0, x1=XR, color=RULE, lw=2):
        self.ax.plot([x0, x1], [y, y], color=color, linewidth=lw, solid_capstyle='butt')

    def vline(self, x, y0, y1, color=RULE, lw=3):
        self.ax.plot([x, x], [y0, y1], color=color, linewidth=lw, solid_capstyle='butt')


def draw_bar(c, prefix, x, y, h):
    """Stacked bar: the reached part by the government's categories (Macroeconomic Foundation for Growth hatched inside Economic
    Development), the unreached part hollow. Each width is the record's dollars times PX_PER_B."""
    cur = x
    for stem, name, col in CATS:
        v = D(V(f'{prefix}:seg:{stem}'))
        if stem == 'economic_development':
            m = D(V(f'{prefix}:seg:mfg'))
            rest = v - m
            if rest > 0:
                w = float(rest) / 1e9 * PX_PER_B
                c.rect(f'{prefix}:seg:economic_development_rest', 'segment', cur, y, w, h, col, usd=rest)
                cur += w
            if m > 0:
                w = float(m) / 1e9 * PX_PER_B
                c.rect(f'{prefix}:seg:mfg', 'segment', cur, y, w, h, MFG_FACE, edge=MFG_EDGE, lw=0, hatch='//', usd=m)
                cur += w
            continue
        if v > 0:
            w = float(v) / 1e9 * PX_PER_B
            c.rect(f'{prefix}:seg:{stem}', 'segment', cur, y, w, h, col, usd=v)
            cur += w
    u = D(V(f'{prefix}:unreached'))
    if u > 0:
        w = float(u) / 1e9 * PX_PER_B
        c.rect(f'{prefix}:unreached', 'segment', cur + 1, y + 1, max(w - 2, 0.5), h - 2, '#ffffff', edge=UNREACHED_EDGE, lw=2, usd=u)
        cur += w
    tot = D(V(prefix + ':total'))
    c.rects.append({'id': prefix, 'kind': 'bar', 'x': x, 'y': y, 'w': cur - x, 'h': h, 'usd': f'{tot:.2f}'})
    return cur


def line2_text(prefix):
    parts, refs = [], []
    if prefix + ':reached_pct' in rec:
        parts.append(f"{V(prefix + ':reached_pct')}% {L('w_reached', 'reached')}")
        refs.append(prefix + ':reached_pct')
    if prefix + ':act_name' in rec:
        parts.append(f"\"{V(prefix + ':act_name')}\", {place(V(prefix + ':act_place'))}, "
                     f"{years(V(prefix + ':act_years'))}, {money(V(prefix + ':act_amt'))}")
        refs += [prefix + ':act_name', prefix + ':act_place', prefix + ':act_years', prefix + ':act_amt']
    return ' · '.join(parts), refs


def notes():
    n = {}
    n['R0003'] = (f"{L('w_gf1', 'Plus')} {billion(V('CH:R0001-C2:total'))} {L('w_gf2', "as the World Bank's part of the trustee award (row 1, its Global Fund channel):")} "
                  f"{billion(V('GF:with_trustee'))} {L('w_gf3', 'in all, each dollar drawn once.')}", ['CH:R0001-C2:total', 'GF:with_trustee'])
    n['R0004'] = (V('S:owner_gavi'), ['S:owner_gavi'])
    n['R0005'] = (f"{L('w_onlist', 'On the list,')} {V('S:owner_fhi')}.", ['S:owner_fhi'])
    n['R0007'] = (f"{L('w_committed', 'Gates Foundation committed')} {V('S:owner_unicef')}{V('S:gates_unicef_807')[len('a separate body'):]}", ['S:owner_unicef', 'S:gates_unicef_807'])
    n['R0009'] = (f"{L('w_committed', 'Gates Foundation committed')} {billion(V('ORG:R0009:gates'))} {L('w_to', 'to')} \"{V('ORG:R0009:name')}\" {V('S:owner_who')}",
                  ['ORG:R0009:gates', 'ORG:R0009:name', 'S:owner_who'])
    n['R0012'] = (f"{L('w_mercy', 'On the list as')} \"{V('ORG:R0012:name')}\".", ['ORG:R0012:name'])
    n['R0018'] = (f"{L('w_onlist', 'On the list,')} {V('S:owner_jhu')} {V('S:owner_jhu2')}", ['S:owner_jhu', 'S:owner_jhu2'])
    n['R0022'] = (L('w_gc', "Two names on the list, one body by the list's own fields."), ['S:owner_gc'])
    n['R0033'] = (f"{L('w_onlist', 'On the list,')} {V('S:owner_path')}.", ['S:owner_path'])
    return n


NOTES = notes()


def row_name(rid):
    if rid == 'R0012':
        return V('S:owner_mercy'), ['S:owner_mercy', 'ORG:R0012:name']
    if rid == 'R0022':
        return V('ORG:R0022:name').replace(' | ', ' / '), ['ORG:R0022:name']
    return V(f'ORG:{rid}:name'), [f'ORG:{rid}:name']


BAR_H = 36
G_CAP = 300


def gates_cell(c, e, amount_id, ymid):
    g = D(V(amount_id))
    w = max(float(g) / 1e9 * PX_PER_B, 2.0)
    if w > G_CAP:   # longer than the column: drawn cut, with a white gap and slashes, never at another scale
        c.rect('G:' + amount_id, 'gates mark (cut)', X_GMARK, ymid - 6, G_CAP, 12, INK, usd=g)
        c.rects[-1]['cut'] = True
        c.rects[-1]['w_to_scale'] = w
        for dx in (G_CAP - 46, G_CAP - 30):
            c.ax.add_patch(Rectangle((X_GMARK + dx, ymid - 12), 9, 24, facecolor='#f1eee6', edgecolor='#f1eee6', linewidth=0, zorder=5))
            c.ax.plot([X_GMARK + dx - 3, X_GMARK + dx + 12], [ymid + 13, ymid - 13], color=INK, linewidth=2, zorder=6)
        w = G_CAP
    else:
        c.rect('G:' + amount_id, 'gates mark', X_GMARK, ymid - 6, w, 12, INK, usd=g)
    c.text(e + '.gamt', 'gates amount', money(g), [amount_id], X_GMARK + w + 12, ymid, 29, 'semibold', INK, va='center')


def generic_row(c, y, e, rank_txt, rank_ref, name, nrefs, prefix, gates_id, note=None, indent=0, name_size=31, name_weight='bold', shade=None):
    top = y
    y += 7
    if rank_txt:
        c.text(e + '.rank', 'rank', rank_txt, [rank_ref], X_RANK, y, 30, 'bold', INK3)
    nb = c.text(e + '.name', 'name', name, nrefs, X_NAME + indent, y, name_size, name_weight, INK if not indent else INK2, maxw=NAME_W - indent)
    ymid = y + BAR_H / 2 + 2
    end = draw_bar(c, prefix, X_BAR, ymid - BAR_H / 2, BAR_H)
    c.text(e + '.tot', 'USAID total', money(V(prefix + ':total')), [prefix + ':total'], end + 14, ymid, 29, 'bold', INK, va='center')
    if gates_id:
        gates_cell(c, e, gates_id, ymid)
    yb = max(nb, ymid + BAR_H / 2) + 5
    t, refs = line2_text(prefix)
    if t:
        tot_end = c.texts[-1]['x'] + c.texts[-1]['w'] if not gates_id else [b for b in c.texts if b['id'] == f'{c.n}.{e}.tot'][0]
        if isinstance(tot_end, dict):
            tot_end = tot_end['x'] + tot_end['w']
        x2 = tot_end + 34
        avail = X_GRULE - 24 - x2
        if avail > 500 and len(c.wrap(t, 25, 'normal', avail)) <= 2:
            if len(c.wrap(t, 25, 'normal', avail)) == 1:
                c.text(e + '.l2', 'row detail', t, refs, x2, ymid, 25, 'normal', INK3, va='center')
            else:
                b2 = c.text(e + '.l2', 'row detail', t, refs, x2, ymid - 17, 25, 'normal', INK3, maxw=avail, ls=1.25)
                yb = max(yb, b2 + 5)
        else:
            yb = c.text(e + '.l2', 'row detail', t, refs, X_NAME + indent, yb, 25, 'normal', INK3, maxw=XR - X_NAME - indent) + 2
    if note:
        yb = c.text(e + '.note', 'row note', note[0], note[1], X_NAME + indent, yb, 25, 'normal', NOTE, maxw=XR - X_NAME - indent) + 4
    yb += 4
    c.vline(X_GRULE, top, yb)
    c.hline(yb, lw=1)
    return yb


def org_row(c, y, rid):
    p = 'ORG:' + rid
    nm, nrefs = row_name(rid)
    return generic_row(c, y, f'r{V(p + ":rank")}', V(p + ':rank'), p + ':rank', nm, nrefs, p, p + ':gates', NOTES.get(rid))


def bank_rows(c, y):
    p = 'ORG:R0001'
    top = y
    y += 14
    c.text('r1.rank', 'rank', V(p + ':rank'), [p + ':rank'], X_RANK, y, 30, 'bold', INK3)
    nb = c.text('r1.name', 'name', f"{V(p + ':name')} {L('w_bank', '(the World Bank), drawn only as its five channels:')} {L('w_bank_all', 'all channels')} {money(V(p + ':total'))}",
                [p + ':name', p + ':total'], X_NAME, y, 31, 'bold', INK, maxw=X_GRULE - X_NAME - 30)
    ymid = y + BAR_H / 2 + 2
    gates_cell(c, 'r1', p + ':gates', ymid)
    yb = max(nb, ymid + 20) + 4
    yb = c.text('r1.note', 'row note', f"{L('w_bank_g', 'Gates Foundation committed to the Bank as a whole, never split by channel; the list prints the')} \"International Development Association\" {L('w_bank_ida', 'apart, and it is counted among the other')} {V('OTHER:n')}.",
                [p + ':gates', 'S:owner_ida', 'OTHER:n'], X_NAME, yb, 25, 'normal', NOTE, maxw=XR - X_NAME) + 12
    c.vline(X_GRULE, top, yb)
    for i, ch in enumerate(['R0001-C1', 'R0001-C2', 'R0001-C3', 'R0001-C4', 'R0001-C5']):
        q = 'CH:' + ch
        nm, nref = (V('S:usaid_ukraine_row'), ['S:usaid_ukraine_row', q + ':name']) if ch == 'R0001-C1' else (V(q + ':name'), [q + ':name'])
        yb = generic_row(c, yb, f'r1c{i + 1}', '', '', nm, nref, q, None, indent=34, name_size=28, name_weight='semibold')
    return yb


def axis(c, y):
    c.hline(y, lw=2)
    y += 22
    yb1 = c.text('h.usaid', 'column head', L('h_usaid', "USAID's obligations, fiscal years 2001 to 2025 (USAspending), by the government's US Category"), [], X_BAR, y, 27, 'bold', INK2, maxw=X_GRULE - X_BAR - 30)
    yb2 = c.text('h.gates', 'column head', L('h_gates', 'Gates Foundation, committed; same dollar scale'), ['S:owner_spans'], X_GMARK, y, 27, 'bold', INK2, maxw=XR - X_GMARK)
    y = max(yb1, yb2) + 10
    for b in range(0, AXIS_MAX_B + 1, 5):
        x = X_BAR + b * PX_PER_B
        c.text(f'ax{b}', 'axis', L(f'ax{b}', f'${b}B'), [], x, y, 25, 'normal', INK3, ha='center')
        c.ax.plot([x, x], [y + 34, y + 46], color='#999999', linewidth=2)
    for b in (0, 5):
        x = X_GMARK + b * PX_PER_B
        c.text(f'gax{b}', 'axis', L(f'gax{b}', f'${b}B'), [], x, y, 25, 'normal', INK3, ha='center')
        c.ax.plot([x, x], [y + 34, y + 46], color='#999999', linewidth=2)
    c.hline(y + 46, X_BAR, X_BAR + AXIS_MAX_B * PX_PER_B, '#bbbbbb', 2)
    c.hline(y + 46, X_GMARK, X_GMARK + 6.5 * PX_PER_B, '#bbbbbb', 2)
    return y + 56


def key(c, y, mini=False):
    items = []
    for stem, name, col in ([c_ for c_ in CATS if c_[0] == 'program_support'] if mini else CATS):
        nm = name + (f" ({V('S:program_support_gloss')})" if stem == 'program_support' else '')
        items.append((f'k.{stem}', nm, ['S:program_support_gloss'] if stem == 'program_support' else [], dict(face=col)))
    items.append(('k.mfg', L('w_mfg', 'Macroeconomic Foundation for Growth, part of Economic Development'), [], dict(face=MFG_FACE, edge=MFG_EDGE, hatch='//')))
    items.append(('k.un', L('w_un', 'not reached by award number (no category)'), [], dict(face='#ffffff', edge=UNREACHED_EDGE, lw=2)))
    items.append(('k.g', L('w_g', 'Gates Foundation, committed (its own column)'), [], dict(face=INK, small=True)))
    items.append(('k.small', L('h_small', 'Small type: the share reached by award number, then the largest activity, as the government names it (places, fiscal years, obligations)'), [], dict(none=True)))
    x, rowh = X0, 45
    for eid, t, refs, st in items:
        w = c.width(t, 27, 'normal') + 34 + 12
        if x + w > XR:
            x = X0
            y += rowh
        if st.get('none'):
            c.text(eid, 'legend', t, refs, x, y + 2, 27, 'normal', INK3)
            x += c.width(t, 27, 'normal') + 40
            continue
        if st.get('small'):
            c.rect('key:' + eid, 'chip', x, y + 14, 34, 10, st['face'])
        else:
            c.rect('key:' + eid, 'chip', x, y + 4, 34, 26, st['face'], edge=st.get('edge'), lw=st.get('lw', 0), hatch=st.get('hatch'))
        c.text(eid, 'legend', t, refs, x + 46, y + 2, 27, 'normal', INK2)
        x += w + 40
    return y + rowh + 6


def strip(c, y):
    c.hline(y)
    y = c.text('s.head', 'strip head', L('s_head', "Where the money sits, by the government's own US Category: the reached part for the organisations on both lists beside everything USAID managed, fiscal years 2001 to 2025"),
               [], X0, y + 24, 30, 'bold', INK, maxw=XR - X0) + 14
    SX, SW = 704, 2236
    for grp, lab, tot_id in (('shared', L('s_shared', 'These 847 organisations'), 'STRIP:shared:TOTAL reached by award number:usd'),
                             ('all', L('s_all', 'All obligations for activities USAID managed'), 'STRIP:all:TOTAL:usd')):
        tot = D(V(tot_id))
        lb = c.text(f's.{grp}.lab', 'strip label', f"{lab} ({billion(tot)})", [tot_id], X0, y + 4, 28, 'semibold', INK, maxw=SX - X0 - 24)
        cur = SX
        for stem, name, col in CATS:
            usd = D(V(f'STRIP:{grp}:{name}:usd'))
            if name == 'Economic Development':
                m = D(V(f'STRIP:{grp}:Macroeconomic Foundation for Growth:usd'))
                w = float(usd - m) / float(tot) * SW
                c.rect(f'strip:{grp}:{name}:rest', 'strip segment', cur, y, w, 50, col)
                cur += w
                w = float(m) / float(tot) * SW
                c.rect(f'strip:{grp}:mfg', 'strip segment', cur, y, w, 50, MFG_FACE, edge=MFG_EDGE, hatch='//')
                cur += w
            else:
                w = float(usd) / float(tot) * SW
                if w > 0:
                    c.rect(f'strip:{grp}:{name}', 'strip segment', cur, y, w, 50, col)
                cur += w
        y = max(lb, y + 50) + 10
        # the share of every category, in the bar's order, chips matching
        x = SX
        for stem, name, col in CATS:
            txt = f"{name} {V(f'STRIP:{grp}:{name}:pct')}%"
            refs = [f'STRIP:{grp}:{name}:pct']
            if name == 'Economic Development':
                txt += f" ({L('w_ofwhich', 'of it')} {V(f'STRIP:{grp}:Macroeconomic Foundation for Growth:pct')} {L('w_mfgshort', 'points Macroeconomic Foundation for Growth')})"
                refs.append(f'STRIP:{grp}:Macroeconomic Foundation for Growth:pct')
            w = c.width(txt, 26, 'normal') + 32
            if x + w > XR:
                x = SX
                y += 43
            c.rect(f'pchip:{grp}:{stem}', 'chip', x, y + 6, 22, 20, col)
            c.text(f's.{grp}.{stem}', 'strip share', txt, refs, x + 30, y + 2, 26, 'normal', INK2)
            x += w + 28
        y += 50
    return y + 6


def foot(c, y):
    c.hline(y + 8)
    y += 24
    paras = [
        ('f.s5', 'foot (required)', f"{V('S:section5')} {V('S:joined')} {V('S:withheld')}", ['S:section5', 'S:joined', 'S:withheld']),
        ('f.bar', 'foot', f"{L('f_bar1', 'Bars: USAID prime obligations as USAspending names the recipient, net of de-obligations, subaward reports never added; coloured by the shares of the categories ForeignAssistance.gov gives the same award numbers; hollow: not reached by award number.')} "
         f"{V('S:twofa')}. {V('S:titleII')} {V('S:floors')}", ['S:twofa', 'S:titleII', 'S:floors']),
        ('f.bank', 'foot', f"{L('f_bank1', 'The World Bank (International Bank for Reconstruction and Development) is drawn only as its channels, by award. The International Finance Corporation (USAID')} "
         f"{billion(V('IFC:usas'))}; {L('f_bank2', 'committed')} {money(V('IFC:gates'))}) {L('f_bank3', "is held out: USAspending's figure for it carries other funds' money.")}", ['IFC:usas', 'IFC:gates', 'S:ifc_held']),
        ('f.gates', 'foot', f"{L('f_g1', "Committed amounts are from the Gates Foundation's list of committed grants, each to the name as the list prints it; the list prints some bodies under other names and splits others into offices. USAID: fiscal years 2001 to 2025 as drawn.")} "
         f"{V('S:owner_spans')} {L('f_g2', 'Dec. 1, 2026);')} {V('S:owner_pre2000')} {L('f_g3', "of the 848's committed total is dated before October 2000. USAID's dollars and the foundation's are never added together.")}",
         ['S:owner_spans', 'S:owner_pre2000']),
        ('f.obl', 'foot (required)', f"{V('S:obligation')} {V('S:twofunders')} {L('f_621a', 'Matched by name with place,')} {V('WHOLE:n_orgs')} {L('f_621b', 'organisations are on both lists.')} {V('S:floor')} {L('f_621c', 'The post of Dec. 6, 2026 counts')} {V('S:post621')}.",
         ['S:obligation', 'S:twofunders', 'WHOLE:n_orgs', 'S:floor', 'S:post621']),
    ]
    for eid, kind, t, refs in paras:
        y = c.text(eid, kind, t, refs, X0, y, 25, 'normal', INK2, maxw=XR - X0, ls=1.3) + 8
    c.hline(y + 4, lw=1)
    y = c.text('f.src', 'sources', f"{L('f_src', "Sources: USAspending.gov; ForeignAssistance.gov (file built September 2, 2026); the Gates Foundation's Committed Grants Database (updated Dec. 1, 2026).")} {V('S:gates_src')}",
               ['S:gates_src'], X0, y + 14, 25, 'normal', INK3, maxw=XR - X0, ls=1.3)
    return y + 40


def page(n):
    c = Canvas(n)
    y = 48
    if n == 1:
        y = c.text('kick', 'kicker', L('kick1', 'USAID AND THE GATES FOUNDATION · THE ORGANISATIONS ON BOTH LISTS, RANKED · 1 OF 2'), [], X0, y, 28, 'bold', '#a3271f') + 18
        t = (f"{L('t1a', "Of the 40 organisations on the Gates Foundation's list that USAID obligated the most to,")} {V('STORY:topcat_count:Health')} "
             f"{L('t1b', 'have Health as their largest category and')} {V('STORY:topcat_count:Humanitarian Assistance')} {L('t1c', 'Humanitarian Assistance')}")
        y = c.text('title', 'title', t, ['STORY:topcat_count:Health', 'STORY:topcat_count:Humanitarian Assistance'], X0, y, 62, 'heavy', INK, maxw=XR - X0, ls=1.12) + 22
        y = c.text('sub', 'subtitle', f"{L('sub1a', 'USAID obligated')} {billion(V('WHOLE:usas'))} {L('sub1b', 'in fiscal years 2001 to 2025 to organisations on both lists; these 40 hold')} {V('STORY:top40_share')}% "
                   f"{L('sub1c', 'of it. Each bar is what USAID obligated, coloured by the category the government filed it under')} {V('S:usaid_sub_reached')} "
                   f"{L('sub1d', "at the right, what the Gates Foundation's list of committed grants commits to the same name.")} {V('S:usaid_sub_top')}",
                   ['WHOLE:usas', 'STORY:top40_share', 'S:usaid_sub_reached', 'S:usaid_sub_top'], X0, y, 33, 'normal', INK2, maxw=XR - X0, ls=1.38) + 22
        t = (f"{V('WHOLE:n_orgs')} {L('wh1', 'on both lists · USAID')} {billion(V('WHOLE:usas'))} {L('wh2', 'obligated, FY2001-2025 · Gates Foundation')} {billion(V('WHOLE:gates_drawn'))} "
             f"{L('wh3', 'committed')} · {L('wh4', 'by name: the 40 largest; the other')} {V('OTHER:n')} {L('wh5', 'in one row (image 2); the IFC held out')}")
        yb = c.text('whole', 'the whole', t, ['WHOLE:n_orgs', 'WHOLE:usas', 'WHOLE:gates_drawn', 'OTHER:n'], X0 + 32, y + 18, 31, 'semibold', INK, maxw=XR - X0 - 56, ls=1.38)
        c.rect('wholebox', 'box', X0, y, XR - X0, yb - y + 18, '#f1eee6')
        c.rect('wholebar', 'box', X0, y, 8, yb - y + 18, '#a3271f')
        c.ax.patches[-2].set_zorder(0)
        c.ax.patches[-1].set_zorder(0)
        y = yb + 30
        y = key(c, y)
        y = axis(c, y + 4)
        y = bank_rows(c, y)
        for rid in [f'R{i:04d}' for i in range(2, 21)]:
            y = org_row(c, y, rid)
    else:
        y = c.text('kick', 'kicker', L('kick2', 'USAID AND THE GATES FOUNDATION · THE ORGANISATIONS ON BOTH LISTS, RANKED · 2 OF 2'), [], X0, y, 28, 'bold', '#a3271f') + 18
        t = (f"{L('t2a', 'Rows 21 to 40, and the other')} {V('OTHER:n')}{L('t2b', ': USAID obligated')} {billion(V('OTHER:total'))} {L('t2c', 'to those')} {V('OTHER:n')}"
             f"{L('t2d', "; the Gates Foundation's list commits")} {billion(V('OTHER:gates'))} {L('t2e', 'to them')}")
        y = c.text('title', 'title', t, ['OTHER:n', 'OTHER:total', 'OTHER:gates'], X0, y, 66, 'heavy', INK, maxw=XR - X0, ls=1.12) + 22
        y = c.text('sub', 'subtitle', L('sub2', "Same dollar scale as image 1. Each bar is what USAID obligated in fiscal years 2001 to 2025, coloured by the category the government filed it under; at the right, what the Gates Foundation's list of committed grants commits to the same name."),
                   [], X0, y, 33, 'normal', INK2, maxw=XR - X0, ls=1.38) + 22
        y = strip(c, y)
        y = key(c, y, mini=True)
        y = axis(c, y + 4)
        ids = sorted([k[4:9] for k in rec if k.startswith('ORG:') and k.endswith(':rank') and 21 <= int(rec[k]['value']) <= 40], key=lambda i: int(V(f'ORG:{i}:rank')))
        for rid in ids:
            y = org_row(c, y, rid)
        top = y
        c.rect('restbox', 'box', X0, y + 2, XR - X0, 10, '#f1eee6')
        box = c.ax.patches[-1]
        box.set_zorder(0)
        y = generic_row(c, y, 'rest', '', '', f"{L('w_other1', 'The other')} {V('OTHER:n')} {L('w_other2', 'organisations on both lists')}", ['OTHER:n'], 'OTHER', 'OTHER:gates',
                        note=(L('w_cut', "Their committed mark is cut at the column's edge (the gap); drawn to the same scale it would run past the image."), []))
        box.set_height(y - top - 2)
        c.rects[-1 - 0]  # keep order
        for rr in c.rects:
            if rr['id'] == 'restbox':
                rr['h'] = y - top - 2
        c.hline(y, lw=3, color='#bbbbbb')
    y = foot(c, y + 10)
    return c, int(round(y))


layout, elements, sizes = {}, [], {}
for n in (1, 2):
    c, H = page(n)
    tmp = HERE + f'/figure_{n}.tmp.png'
    c.fig.savefig(tmp, dpi=72, facecolor=PAPER, bbox_inches=Bbox([[0, (HBIG - H) / 72], [W / 72, HBIG / 72]]), format='png')
    plt.close(c.fig)
    im = Image.open(tmp).convert('RGB')
    im.save(HERE + f'/figure_{n}.png.tmp', format='png', optimize=True)
    os.replace(HERE + f'/figure_{n}.png.tmp', HERE + f'/figure_{n}.png')
    os.replace(tmp, HERE + f'/figure_{n}.raw.png')
    sizes[n] = [im.width, im.height]
    for wd in (1600, 1200, 560):
        im.resize((wd, round(im.height * wd / im.width)), Image.LANCZOS).save(HERE + f'/figure_{n}_{wd}.png', optimize=True)
    layout[n] = {'texts': c.texts, 'rects': c.rects, 'height': H}
    elements += c.elements
layout['sizes'] = sizes
layout['px_per_billion'] = PX_PER_B
json.dump(layout, open(HERE + '/layout.json.tmp', 'w'), indent=0)
os.replace(HERE + '/layout.json.tmp', HERE + '/layout.json')
with open(HERE + '/elements.tsv.tmp', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['image', 'element', 'kind', 'text', 'record_ids'])
    for e in elements:
        w.writerow([e[0], e[1], e[2], e[3], ' ; '.join(e[4])])
os.replace(HERE + '/elements.tsv.tmp', HERE + '/elements.tsv')
json.dump(LAYOUT, open(HERE + '/layout_words.json.tmp', 'w'), indent=1, ensure_ascii=False)
os.replace(HERE + '/layout_words.json.tmp', HERE + '/layout_words.json')
print(json.dumps({'sizes': sizes, 'elements': len(elements)}))
if any(s[1] > 4096 for s in sizes.values()):
    sys.exit('TOO TALL')
