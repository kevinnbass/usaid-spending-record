#!/usr/bin/env python3
"""Draws CARD.png from sources/ (Python 3 and Pillow)."""
import csv, os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER, INK, INK2, MUTE, LINE, BLUE, RED = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#33608f', '#c4331f'
W, L, R = 3000, 135, 2865
def tsv(n):
    with open(f'{ROOT}/sources/{n}.tsv', encoding='utf-8') as f: return list(csv.reader(f, delimiter='\t'))[1:]
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
im = Image.new('RGB', (W, 3750), PAPER); d = ImageDraw.Draw(im); boxes = []
def t(x, y, s, size, col=INK, wt=400, a='la', k='i'):
    f = font(k, size, wt); d.text((x, y), s, font=f, fill=col, anchor=a); b = d.textbbox((x, y), s, font=f, anchor=a)
    assert b[0] >= 40 and b[2] <= W - 40, ('runs out', s, b)
    for q, n in boxes: assert b[2] <= q[0] or b[0] >= q[2] or b[3] <= q[1] or b[1] >= q[3], ('covers', s, n)
    boxes.append((b, s)); return b
u = {r[0]: (int(r[2]), int(r[3])) for r in tsv('usaid_givers')}; ag = {r[0]: (int(r[1]), int(r[2])) for r in tsv('federal_agencies_2024')}
ten = tsv('ten_groups_givers')[-1]; allf = tsv('other_counts')[0]
t(L, 85, 'WHO GAVE MONEY, ELECTION OF 2024', 76, MUTE, 600); d.rectangle([L, 190, R, 193], fill=LINE)
title = ['At USAID, 207 gave to Biden', 'and Harris. Four gave to Trump']; z = 232; y = 228
while max(d.textlength(l, font=font('n', z, 650)) for l in title) > R - L: z -= 2
for l in title: t(L, y, l, z, INK, 650, k='n'); y += int(z * 1.04)
y += 50; b = t(L, y, 'Each dot is one person.', 92, INK2); b = t(b[2] + 50, y, '207 Biden, then Harris', 92, BLUE, 700); t(b[2] + 50, y, '4 Trump', 92, RED, 700); y += 165
cols = 27; n, m = u['2024']; step = (R - L) / cols; r = 40
for i in range(n + m):
    cx = L + step * (i % cols) + step / 2; cy = y + step * (i // cols) + step / 2; c = BLUE if i < n else RED; q = r
    d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=c)
y += int(step * -(-(n + m) // cols)) + 50
rows = [('USAID, election of 2020', u['2020']), ('USAID, election of 2016', u['2016']), ('Ten largest U.S. groups in', (int(ten[5]), int(ten[6])), "USAID's file"), ('State Department', ag['State Department']), ('All federal agencies', (int(allf[1]), int(allf[2]))), ('Postal Service', ag['Postal Service'])]
t(L, y, 'The same count, other years and employers', 92, INK, 700); y += 145
x0, x1, h = 1400, 2480, 176
for row in rows:
    (dem, rep), c = row[1], y + h / 2; d.rectangle([L, y, R, y + 3], fill=LINE)
    if len(row) == 3: t(L, c - 42, row[0], 82, INK, 500, 'lm'); t(L, c + 42, row[2], 82, INK, 500, 'lm')
    else: t(L, c, row[0], 92, INK, 500, 'lm')
    cut = x0 + (x1 - x0) * dem / (dem + rep); d.rectangle([x0, c - 54, cut, c + 54], fill=BLUE)
    if rep: d.rectangle([cut, c - 54, x1, c + 54], fill=RED)
    t(x0 + 30, c, f'{dem:,}', 92, PAPER, 700, 'lm'); t(R, c, f'{rep:,}', 100, RED, 700, 'rm'); y += h
d.rectangle([L, y, R, y + 3], fill=LINE); y += 32
for l in ('Blue: Clinton 2016, Biden 2020, Biden, then Harris 2024. Red: Trump.', 'Gifts, not votes, by the employer each person wrote, to the campaigns', 'and their joint funds. The file mostly starts above $200. Source: FEC.'):
    t(L, y, l, 78, MUTE); y += 94
im = im.crop((0, 0, W, int(y) + 30)); assert im.height <= 1.25 * W, im.height
im.save(f'{ROOT}/CARD.png', optimize=True); print('CARD.png', im.size)
