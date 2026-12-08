#!/usr/bin/env python3
"""build.py: draw the two images from record/record.tsv (nothing else is read for a fact).

  python -I -B build/build.py [OUT_DIR]     (OUT_DIR defaults to the entry; reads OUT_DIR/record/record.tsv)

Writes OUT_DIR/figure_1.png (the partners), OUT_DIR/figure_2.png (the places, the years, the 12 largest activities), the
HTML each was rendered from (figure_1.html, figure_2.html) and OUT_DIR/elements.tsv (element id, image, kind, text, record
ids). Rendered by Playwright's Chromium when PLAYWRIGHT_BROWSERS_PATH names a folder holding it, else by Google Chrome
(environment variable CHROME, default /usr/bin/google-chrome); the font is Inter. A build with a text box overlapping another,
or outside the page, is refused. Removes nothing.
"""
import csv
import html
import os
import re
import sys
from decimal import Decimal

ENTRY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ENTRY
W = 3000
ACCENT = '#E4572E'
QUIET = '#9DB3C4'
DARK = '#2B4556'
INK = '#1d232a'
INK2 = '#5b6670'
PAPER = '#FBFAF7'

R = {}
with open(os.path.join(OUT, 'record', 'record.tsv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        R[r['id']] = r
ELS = []


def D(rid):
    return R[rid]['display']


def V(rid):
    return Decimal(R[rid]['value'])


def fill(s):
    ids = []

    def sub(m):
        ids.append(m.group(1))
        return D(m.group(1))
    return re.sub(r'\{([a-z0-9_.A-Z-]+)\}', sub, s), ids


def H(eid, img, kind, template, tag='div', cls='', style=''):
    text, ids = fill(template)
    for i in ids:
        assert i in R, i
    assert all(e[0] != eid for e in ELS), eid
    ELS.append((eid, img, kind, text, ','.join(ids)))
    return '<%s class="%s" data-el="%s" style="%s">%s</%s>' % (tag, cls, eid, style, html.escape(text, quote=False), tag)


CSS = """
@page { margin: 0 }
* { box-sizing: border-box }
body { margin: 0; background: %(paper)s; font-family: Inter, 'DejaVu Sans', sans-serif; color: %(ink)s;
       font-variant-numeric: lining-nums tabular-nums; -webkit-font-smoothing: antialiased }
#page { width: 3000px; padding: 90px 110px 80px 110px; background: %(paper)s }
.kick { display: flex; justify-content: space-between; font-size: 30px; letter-spacing: 3px; color: %(ink2)s;
        font-weight: 600; text-transform: uppercase; border-bottom: 2px solid #d9d6cf; padding-bottom: 22px }
.title { font-size: 80px; line-height: 1.13; font-weight: 800; margin-top: 44px; letter-spacing: -1px }
.sub { font-size: 38px; line-height: 1.4; color: %(ink2)s; margin-top: 28px }
.strip { display: flex; gap: 30px; margin-top: 50px }
.tile { flex: 1; background: #f1eee7; border-radius: 10px; padding: 30px 34px }
.tile .big { font-size: 74px; font-weight: 800; line-height: 1.05 }
.tile .lbl { font-size: 31px; line-height: 1.35; color: %(ink2)s; margin-top: 12px }
.ph { font-size: 32px; letter-spacing: 2.5px; font-weight: 700; color: %(ink2)s; text-transform: uppercase;
      margin: 60px 0 22px 0 }
.row { display: flex; align-items: center; height: 60px }
.rk { width: 70px; font-size: 32px; color: %(ink2)s; text-align: right; padding-right: 22px; flex: none }
.nm { font-size: 37px; font-weight: 600; white-space: nowrap; overflow: visible; flex: none; display: inline-block }
.barw { display: flex; align-items: center; flex: none }
.bar { height: 40px; border-radius: 0 4px 4px 0; flex: none }
.val { font-size: 35px; font-weight: 700; margin-left: 18px; white-space: nowrap; flex: none }
.pc { font-size: 31px; color: %(ink2)s; margin-left: 14px; white-space: nowrap; flex: none }
.small { font-size: 29px; color: %(ink2)s; line-height: 1.4 }
.apart { border: 3px solid %(ink)s; border-radius: 10px; padding: 34px 40px 30px 40px; margin-top: 56px }
.foot { margin-top: 46px; border-top: 2px solid #d9d6cf; padding-top: 26px; font-size: 28px; line-height: 1.45;
        color: %(ink)s }
.foot div { margin-top: 10px }
.foot .req { font-weight: 600 }
.foot .src { color: %(ink2)s }
.tag { display: inline-block; border: 3px solid %(accent)s; color: %(ink)s; border-radius: 8px; padding: 4px 14px;
       font-size: 28px; font-weight: 700; margin-left: 18px; white-space: nowrap }
.hatch { background: repeating-linear-gradient(135deg, %(quiet)s 0 9px, #dfe6ec 9px 16px) }
""" % dict(paper=PAPER, ink=INK, ink2=INK2, accent=ACCENT, quiet=QUIET)


def page(body):
    return ('<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body><div id="page">%s</div>'
            '</body></html>' % (CSS, body))


def barrow(img, eid, rank, name_tpl, amt_id, pct_id, scale, color, name_w, cls='', extra=''):
    v = V(amt_id)
    w = max(0, float(v) * scale)
    return ('<div class="row">%s<div style="width:%dpx;flex:none">%s</div><div class="barw">'
            '<div class="bar %s" style="width:%.1fpx;background:%s"></div>%s%s</div>%s</div>'
            % (H(eid + '.rk', img, 'rank', rank, cls='rk') if rank else '<div class="rk"></div>', name_w,
               H(eid + '.name', img, 'label', name_tpl, cls='nm'), cls, w, color if not cls else '',
               H(eid + '.amt', img, 'number', '{%s}' % amt_id, cls='val'),
               H(eid + '.pct', img, 'number', '{%s}' % pct_id, cls='pc') if pct_id else '', extra))


FOOT_COMMON = [('foot.label', 'req', '{q.label}'), ('foot.withheld', 'req', '{q.withheld}'),
               ('foot.req', 'req', '{q.foot}')]


def foot(img, extra):
    out = ['<div class="foot">']
    for eid, cls, t in FOOT_COMMON + extra:
        out.append(H('%s.%s' % (img, eid), img, 'required' if cls == 'req' else 'foot', t, cls=cls))
    out.append(H('%s.foot.src' % img, img, 'source', 'Source: ForeignAssistance.gov, the complete dataset '
                 '(us_foreign_aid_complete.csv) as the site built it on {src.date}, {src.rows} rows; every number '
                 'recomputed by script from that file.', cls='src'))
    out.append('</div>')
    return ''.join(out)


def figure1():
    img = 'f1'
    b = []
    b.append('<div class="kick">%s%s</div>' % (
        H('f1.kick.l', img, 'kicker', 'USAID\'s money under the government\'s media label, fiscal {span.first} to '
          '{span.last}', tag='span'),
        H('f1.kick.r', img, 'kicker', 'From ForeignAssistance.gov\'s complete file', tag='span')))
    b.append(H('f1.title', img, 'title', 'USAID obligated {m.total} under the government\'s label "{m.name}". '
               '{p.top2.pct} of it was obligated to two partners; for {p.withheld.pct}, the government withholds the '
               'partner\'s name.', cls='title'))
    b.append(H('f1.sub', img, 'subtitle', 'Every partner as the file names it, ranked by obligations filed under '
               'the government\'s label: the file\'s column International Purpose, code {m.code}, "{m.name}"; '
               'activities USAID managed, fiscal years {span.first} to '
               '{span.last}. No US Sector carries the word media in its name; this is the label that does.',
               cls='sub'))
    tiles = [('t1', '{m.total}', 'obligated under the label, {span.first} to {span.last}'),
             ('t2', '{m.share_usaid}', 'of the {tot.usaid} USAID managed in those years'),
             ('t3', '{m.share_drg}', 'of the {drg.total} filed under the US Category {drg.name}, where '
              '{m.in_drg_pct} of the label is filed'),
             ('t4', '{p.withheld.pct}', 'with the partner\'s name withheld by the government')]
    b.append('<div class="strip">')
    for t, big, lbl in tiles:
        b.append('<div class="tile">%s%s</div>' % (H('f1.%s.big' % t, img, 'number', big, cls='big'),
                                                   H('f1.%s.lbl' % t, img, 'label', lbl, cls='lbl')))
    b.append('</div>')
    scale = 1150.0 / float(V('p.withheld.amt'))
    b.append(H('f1.ph.named', img, 'panelhead', 'The {p.named_n} named partners, ranked, each name as the file prints '
               'it (obligations; share of the {m.total})', cls='ph'))
    for i in range(1, 31):
        b.append(barrow(img, 'f1.p%02d' % i, str(i), '{p.%02d.name}' % i,
                        'p.%02d.amt' % i, 'p.%02d.pct' % i, scale, ACCENT if i <= 2 else QUIET, 1140))
    b.append(barrow(img, 'f1.prest', '', '{p.rest.n} more named partners, together', 'p.rest.amt', 'p.rest.pct',
                    scale, '#c9d3db', 1140))
    b.append('<div class="apart">')
    b.append(H('f1.ph.apart', img, 'panelhead', 'Not ranked: no partner\'s name in the file, or the U.S. government '
               'itself (same scale)', cls='ph', style='margin-top:0'))
    b.append(barrow(img, 'f1.wh', '', 'Name withheld by the government', 'p.withheld.amt', 'p.withheld.pct', scale,
                    DARK, 1070))
    b.append(H('f1.wh.list', img, 'label', 'The file prints {p.withheld.n} such labels: {p.withheld.1.name} '
               '{p.withheld.1.amt}; {p.withheld.2.name} {p.withheld.2.amt}; {p.withheld.3.name} {p.withheld.3.amt}; '
               '{p.withheld.4.name} {p.withheld.4.amt}; {p.withheld.5.name} {p.withheld.5.amt}; and four more.',
               cls='small', style='margin:6px 0 18px 70px'))
    b.append(barrow(img, 'f1.un', '', 'Left unnamed (a class ending "Other")', 'p.unnamed.amt', 'p.unnamed.pct',
                    scale, '#7d8f9c', 1070))
    b.append(barrow(img, 'f1.ug', '', 'U.S. government entities as partner', 'p.usgov.amt', 'p.usgov.pct', scale,
                    '#7d8f9c', 1070))
    b.append(H('f1.ug.list', img, 'label', '{p.usgov.1.name} {p.usgov.1.amt}; {p.usgov.2.name} {p.usgov.2.amt}; '
               '{p.usgov.3.name} {p.usgov.3.amt}; and three more.', cls='small', style='margin:6px 0 0 70px'))
    b.append('</div>')
    b.append(foot(img, [('foot.note', '', 'Another label of the file with media in its name, "{lab.22030.name}" '
                         '(International Purpose 22030, filed under the US Sector Infrastructure), holds {lab.22030} '
                         'and is not drawn. Sums are net of {m.neg_rows} rows of deobligations.')]))
    return page(''.join(b))


def figure2():
    img = 'f2'
    b = []
    b.append('<div class="kick">%s%s</div>' % (
        H('f2.kick.l', img, 'kicker', '"{m.name}": where and when, fiscal {span.first} to {span.last}', tag='span'),
        H('f2.kick.r', img, 'kicker', 'From ForeignAssistance.gov\'s complete file', tag='span')))
    b.append(H('f2.title', img, 'title', '{c.01.name} leads every place: {c.01.amt} obligated. {y.2224_pct} of the {m.total} was obligated in '
               'fiscal 2022 to 2024, and the two largest activities carry award numbers printed in the USAID Files.', cls='title'))
    b.append(H('f2.sub', img, 'subtitle', 'USAID-managed obligations filed under International Purpose {m.code} '
               '"{m.name}", by Country Name as the file prints it (countries, regions and "World"), by fiscal year, '
               'and by activity. One dollar scale for every bar.', cls='sub'))
    scale = 520.0 / float(V('c.01.amt'))
    nos = set(R['c.nosingle.amt']['quote'].split('; '))
    b.append('<div style="display:flex;gap:60px">')
    # left: places
    b.append('<div style="width:1660px;flex:none">')
    b.append(H('f2.ph.c', img, 'panelhead', 'The {c.n} places, ranked (hatched: no single country)', cls='ph'))
    for i in range(1, 31):
        hat = R['c.%02d.name' % i]['value'] in nos
        b.append(barrow(img, 'f2.c%02d' % i, str(i), '{c.%02d.name}' % i, 'c.%02d.amt' % i, 'c.%02d.pct' % i, scale,
                        ACCENT if i == 1 else QUIET, 740, cls='hatch' if hat else ''))
    b.append(barrow(img, 'f2.crest', '', '{c.rest.n} more places', 'c.rest.amt', 'c.rest.pct', scale, '#c9d3db', 740))
    b.append(H('f2.c.nos', img, 'label', 'Filed to "World" or a "... Region" row, no single country: '
               '{c.nosingle.amt}, {c.nosingle.pct}.', cls='small', style='margin:14px 0 0 70px'))
    b.append('</div>')
    # right: years
    b.append('<div style="width:1060px;flex:none">')
    b.append(H('f2.ph.y', img, 'panelhead', 'By fiscal year, as filed under this label', cls='ph'))
    peak = int(V('y.peak'))
    for y in range(2001, 2026):
        v = float(V('y.%d' % y))
        col = ACCENT if y == peak else (DARK if 2022 <= y <= 2024 else QUIET)
        b.append('<div class="row" style="height:57.6px">%s<div class="barw"><div class="bar" style="width:%.1fpx;'
                 'background:%s"></div>%s</div></div>'
                 % (H('f2.y%d.lbl' % y, img, 'label', str(y), cls='rk', style='width:120px'), max(0, v) * scale, col,
                    H('f2.y%d.amt' % y, img, 'number', '{y.%d}' % y, cls='val')))
    b.append(H('f2.y.n1', img, 'label', 'Peak: fiscal {y.peak}, {y.peak_amt}. Rows named for the framework element '
               '"Media Freedom and Freedom of Information" begin in fiscal {y.elem_first}. From fiscal {y.switch} '
               'the government files the label under the US Sector Good Governance instead of Civil Society; the '
               'label\'s own series runs on.', cls='small', style='margin:14px 0 0 0'))
    b.append('</div></div>')
    # activities
    b.append(H('f2.ph.a', img, 'panelhead', 'The 12 largest of its {a.n} activities, names as the file prints them',
               cls='ph'))
    for i in range(1, 13):
        k = 'a.%02d' % i
        tag = ''
        if k + '.files' in R:
            tag = H('f2.a%02d.tag' % i, img, 'tag', 'Award {%s.number}: %s' % (k, '{%s.files}' % k), tag='span',
                    cls='tag')
        v = float(V(k + '.amt'))
        b.append('<div style="display:flex;align-items:flex-start;margin-top:14px">%s<div style="width:1700px;'
                 'flex:none">%s%s</div><div class="barw" style="margin-top:8px"><div class="bar" style="width:%.1fpx;'
                 'background:%s"></div>%s</div></div>'
                 % (H('f2.a%02d.rk' % i, img, 'rank', str(i), cls='rk', style='margin-top:4px'),
                    H('f2.a%02d.name' % i, img, 'label', '"{%s.name}"' % k, cls='nm',
                      style='white-space:normal;font-size:35px;line-height:1.25'),
                    '<div style="margin-top:4px">%s%s</div>' % (
                        H('f2.a%02d.meta' % i, img, 'label', '{%s.place} · fiscal {%s.years} · partner: {%s.partner}'
                          % (k, k, k), tag='span', cls='small'), tag),
                    v * scale, ACCENT if tag else QUIET, H('f2.a%02d.amt' % i, img, 'number', '{%s.amt}' % k,
                                                             cls='val')))
    b.append(foot(img, [('foot.tag', '', 'Tag: the award number the file prints for the activity is printed in a '
                         'document of the USAID Files that the catalogue carries; the amount is that award\'s '
                         'obligation under this label, by number only, not the cost of what the document describes.'),
                        ('foot.note', '', 'Sums are net of {m.neg_rows} rows of deobligations.')]))
    return page(''.join(b))


MEASURE_JS = """
() => {
  const out = [];
  for (const e of document.querySelectorAll('[data-el]')) {
    const r = e.getBoundingClientRect();
    out.push([e.getAttribute('data-el'), r.left, r.top, r.right, r.bottom]);
  }
  for (const e of document.querySelectorAll('.bar')) {
    const r = e.getBoundingClientRect();
    out.push(['__mark', r.left, r.top, r.right, r.bottom]);
  }
  const p = document.getElementById('page').getBoundingClientRect();
  return {els: out, page: [p.left, p.top, p.right, p.bottom]};
}
"""


def overlaps(dom, Hh):
    faults = []
    els = [e for e in dom['els'] if e[0] != '__mark']
    marks = [e for e in dom['els'] if e[0] == '__mark']
    for a in els:
        if a[1] < 0 or a[2] < 0 or a[3] > W - 60 or a[4] > Hh + 0.5:
            faults.append('outside page: %s' % a[0])
    for i, a in enumerate(els):
        for c in els[i + 1:]:
            ix = min(a[3], c[3]) - max(a[1], c[1])
            iy = min(a[4], c[4]) - max(a[2], c[2])
            if ix > 1 and iy > 1:
                inside = (a[1] <= c[1] + 1 and a[3] >= c[3] - 1 and a[2] <= c[2] + 1 and a[4] >= c[4] - 1) or \
                         (c[1] <= a[1] + 1 and c[3] >= a[3] - 1 and c[2] <= a[2] + 1 and c[4] >= a[4] - 1)
                if not inside:
                    faults.append('overlap: %s / %s' % (a[0], c[0]))
        for m in marks:
            ix = min(a[3], m[3]) - max(a[1], m[1])
            iy = min(a[4], m[4]) - max(a[2], m[2])
            if ix > 2 and iy > 2:
                faults.append('text on a bar: %s' % a[0])
                break
    return faults


def main():
    from playwright.sync_api import sync_playwright
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    allfaults = []
    with sync_playwright() as pw:
        br = pw.chromium.launch() if os.path.isdir(os.environ.get('PLAYWRIGHT_BROWSERS_PATH', '/nonexistent')) else \
            pw.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'),
                               args=['--headless=new', '--disable-crash-reporter', '--disable-crashpad-for-testing'],
                               env=dict(os.environ, HOME=os.path.join(OUT, 'chrome_home')))
        for name, fn in (('figure_1', figure1), ('figure_2', figure2)):
            doc = fn()
            pg = br.new_page(viewport={'width': W, 'height': 2000}, device_scale_factor=1)
            pg.set_content(doc, wait_until='load')
            pg.evaluate('document.fonts.ready')
            Hh = int(pg.evaluate("document.getElementById('page').getBoundingClientRect().height"))
            Hh += Hh % 2
            pg.set_viewport_size({'width': W, 'height': Hh})
            faults = overlaps(pg.evaluate(MEASURE_JS), Hh)
            png = os.path.join(OUT, name + '.png')
            pg.screenshot(path=png, full_page=False, clip={'x': 0, 'y': 0, 'width': W, 'height': Hh})
            pg.close()
            open(os.path.join(OUT, name + '.html'), 'w', encoding='utf-8').write(doc)
            im = Image.open(png).convert('RGB')
            im.save(png)
            print('build: %s %d x %d, %d layout faults%s' % (name, W, Hh, len(faults),
                                                             (': ' + '; '.join(faults[:12])) if faults else ''))
            allfaults += faults
        br.close()
    with open(os.path.join(OUT, 'elements.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['element', 'image', 'kind', 'text', 'record_ids'])
        for e in ELS:
            w.writerow(e)
    print('build: %d elements' % len(ELS))
    if allfaults:
        sys.exit('build: %d layout faults' % len(allfaults))


if __name__ == '__main__':
    main()
