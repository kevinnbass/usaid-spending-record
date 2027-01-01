#!/usr/bin/env python3
"""Draws CARD.png and CARD_2.png from sources/ and build/crops/ (Python 3 and Pillow)."""
import csv, os, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, ROWS, S, OLD, NEW, IN, ACTIVE, LIFTED, CONFESSED, TO
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897f'
W, L, R = 3000, 135, 2865
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
class Card:
    def __init__(s): s.i = Image.new('RGB', (W, 3750), PAPER); s.d = ImageDraw.Draw(s.i); s.boxes = []
    def t(s, x, y, txt, size, col=INK, wt=400, a='la', k='i'):
        f = font(k, size, wt); s.d.text((x, y), txt, font=f, fill=col, anchor=a); b = s.d.textbbox((x, y), txt, font=f, anchor=a)
        assert b[0] >= 40 and b[2] <= W - 40 and b[3] <= 3750, ('runs out', txt, b)
        for q, n in s.boxes: assert b[2] <= q[0] or b[0] >= q[2] or b[3] <= q[1] or b[1] >= q[3], ('covers', txt, n)
        s.boxes.append((b, txt)); return b
    def head(s, kick, title):
        s.t(L, 85, kick.upper(), 72, MUTE, 600); s.d.rectangle([L, 185, R, 188], fill=LINE); y = 225; z = 232
        while max(s.d.textlength(l, font=font('n', z, 650)) for l in title) > R - L: z -= 2
        for l in title: s.t(L, y, l, z, INK, 650, k='n'); y += int(z * 1.02)
        return y + 40
    def foot(s, y, src):
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 30
        for l in src: s.t(L, y, l, 70, MUTE); y += 84
        s.i = s.i.crop((0, 0, W, y + 30))
    def save(s, n): assert s.i.height <= 1.25 * W, s.i.height; s.i.save(f'{ROOT}/{n}', optimize=True); print(n, s.i.size)
def passage(width):
    """three whole lines of page 13 of the ruling, the key words marked; 68 and 509.2 are the crop's corner in points"""
    i = Image.open(f'{ROOT}/build/crops/ruling_page_13.png').convert('RGB'); k = 600 / 72
    with open(f'{ROOT}/build/crops/marks.tsv', encoding='utf-8') as f: marks = list(csv.DictReader(f, delimiter='\t'))
    for m in marks:
        b = [int((float(m[c]) - o) * k) for c, o in (('x0', 68), ('y0', 509.2), ('x1', 68), ('y1', 509.2))]; c = i.crop(b); i.paste(Image.composite(c, Image.new('RGB', c.size, '#ffd84d'), c.convert('L').point(lambda v: 255 - v)), b[:2])
    return i.resize((width, round(i.height * width / i.width)), Image.LANCZOS)
M = lambda z: f'${float(S(z)) / 1e6:.1f} million'
def card1():
    c = Card(); y = c.head('USAID and its contractor Vistant', ['USAID suspended a', 'contractor, then committed', '$30 million more to it'])
    c.t(L, y, 'November 2023: USAID suspends it. Its notice, in a court ruling:', 84, INK2, 500); y += 130
    p = passage(R - L - 60); c.d.rectangle([L, y, R, y + p.height + 60], fill='#ffffff', outline=LINE, width=4); c.i.paste(p, (L + 30, y + 30)); y += p.height + 130
    c.t(L, y, 'Twelve weeks later: the suspension is lifted. Within a year:', 84, INK2, 500); y += 130
    b = c.t(L, y, M(IN), 250, ACCT, 700); c.t(b[2] + 50, b[3] - 8, 'committed', 110, INK, 600, 'ls'); y += 330
    w = R - L; cut = L + round(w * float(S(OLD) / S(IN))); c.d.rectangle([L, y, cut - 6, y + 250], fill=GREY); c.d.rectangle([cut + 6, y, R, y + 250], fill=ACC)
    c.t(L + 50, y + 125, M(OLD), 110, '#ffffff', 700, 'lm'); y += 280
    c.t(L, y, 'on contracts and orders', 84, INK2, 500); c.t(L, y + 100, 'it already had', 84, INK2, 500); c.t(R, y, M(NEW), 110, ACCT, 700, 'ra'); c.t(R, y + 130, f"on {len({r['award'] for r in NEW})} new orders", 84, INK2, 500, 'ra'); y += 290
    c.d.rectangle([L, y, R, y + 3], fill=LINE); y += 45
    c.t(L, y, 'June 12, 2025: the company admits a', 110, INK, 700); c.t(L, y + 130, 'conspiracy to bribe a USAID official.', 110, INK, 700); y += 310
    c.foot(y, ['Committed, not paid, minus money taken back: Jan. 31, 2024 to Jan. 19, 2025.', 'Sources: U.S. Court of Federal Claims, No. 24-79, p. 13; USAspending.gov;', 'U.S. Department of Justice.']); c.save('CARD.png')
def card2():
    c = Card(); y = c.head('USAID and its contractor Vistant', ['Twelve weeks out,', 'then the money came back'])
    c.t(L, y, 'Dollars USAID committed to Vistant since the day it suspended it,', 84, INK2); c.t(L, y + 105, 'added up day by day, in millions', 84, INK2); y += 290
    d0 = date.fromisoformat(ACTIVE); d1 = date(2025, 6, 30); x0, x1 = 330, R - 30; top, bot = y + 190, y + 1750
    X = lambda s: x0 + (date.fromisoformat(s) - d0).days * (x1 - x0) / (d1 - d0).days; Y = lambda v: bot - v * (bot - top) / 32
    c.d.rectangle([X(ACTIVE), top, X(LIFTED), bot], fill='#ece7da')
    for v in (0, 10, 20, 30): c.d.rectangle([x0, Y(v) - 1, x1, Y(v) + 1], fill=MUTE if v == 0 else LINE); c.t(x0 - 30, Y(v), f'${v}m' if v else '0', 78, MUTE, 400, 'rm')
    by = {}
    for r in ROWS:
        if ACTIVE <= r['day'] <= '2025-06-12': by[r['day']] = by.get(r['day'], 0) + float(r['committed_dollars']) / 1e6
    v = 0; pts = [(X(ACTIVE), Y(0))]
    for q in sorted(by): pts.append((X(q), Y(v))); v += by[q]; pts.append((X(q), Y(v)))
    pts.append((X(CONFESSED), Y(v))); c.d.line(pts, fill=ACC, width=18, joint='curve')
    c.t(X(ACTIVE) + 10, y - 30, 'Suspended', 92, INK, 700); c.t(X(ACTIVE) + 10, y + 85, 'for 12 weeks', 70, MUTE, 500)
    c.t(X(LIFTED) + 60, Y(20) - 300, 'Suspension lifted', 92, INK, 700); c.t(X(LIFTED) + 60, Y(20) - 190, 'January 30, 2024', 78, MUTE, 500)
    c.d.rectangle([X(LIFTED) - 3, top, X(LIFTED) + 3, bot], fill=INK); xc = X(CONFESSED); c.d.rectangle([xc - 3, Y(v), xc + 3, bot], fill=INK); c.d.ellipse([xc - 26, Y(v) - 26, xc + 26, Y(v) + 26], fill=INK)
    c.t(xc - 50, Y(9), 'June 12, 2025', 78, MUTE, 500, 'rs'); c.t(xc - 50, Y(9) + 90, 'The company admits a', 92, INK, 700, 'rs'); c.t(xc - 50, Y(9) + 200, 'bribery conspiracy', 92, INK, 700, 'rs')
    c.t(x1, y + 20, f'${v:.1f} million', 130, ACCT, 700, 'ra')
    for s, n in (('2024-01-01', 'Jan. 2024'), ('2024-07-01', 'July 2024'), ('2025-01-01', 'Jan. 2025')): c.d.rectangle([X(s) - 2, bot, X(s) + 2, bot + 24], fill=MUTE); c.t(X(s), bot + 40, n, 78, MUTE, 400, 'ma')
    c.foot(bot + 190, ['Committed, not paid, minus money taken back. Most of it was for contracts and', 'orders the company already had. Sources: USAspending.gov; U.S. Court of Federal', 'Claims, No. 24-79; U.S. Department of Justice.']); c.save('CARD_2.png')
card1(); card2()
