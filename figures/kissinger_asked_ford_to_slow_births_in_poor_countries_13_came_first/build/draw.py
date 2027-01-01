#!/usr/bin/env python3
"""Draws CARD.png and CARD_2.png from tables/ (Python 3 and Pillow)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, words, countries, flat
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, MARK, GREY = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#f6cdb9', '#d5d0c3'
W, L, R = 3000, 135, 2865
def font(kind, size, wt=400):
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'fonts', ('newsreader' if kind == 'n' else 'inter') + '.woff2'), size); f.set_variation_by_axes([wt, 60] if kind == 'n' else [28, wt]); return f
class Card:
    def __init__(s): s.i = Image.new('RGB', (W, 3750), PAPER); s.d = ImageDraw.Draw(s.i)
    def t(s, x, y, txt, size, col=INK, wt=400, a='la', k='i'):
        f = font(k, size, wt); b = s.d.textbbox((x, y), txt, font=f, anchor=a); assert b[0] >= 40 and b[2] <= W - 40 and b[3] <= 3750, ('runs out', txt, b); s.d.text((x, y), txt, font=f, fill=col, anchor=a); return b
    def head(s, kick, title, z=232):
        s.t(L, 85, kick.upper(), 72, MUTE, 600); s.d.rectangle([L, 185, R, 188], fill=LINE); y = 225
        while max(s.d.textlength(l, font=font('n', z, 650)) for l in title) > R - L: z -= 2
        for l in title: s.t(L, y, l, z, INK, 650, k='n'); y += int(z * 1.04)
        return y + 60
    def passage(s, y, who, txt, key, z=150):
        """the document's words, set line by line; the words of key lie on a marked ground"""
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 42; s.t(L, y, who, 84, ACCT, 700); y += 135
        assert key in txt, key
        f = font('n', z, 450); txt = '\u201c' + txt.replace("'", '\u2019') + '\u201d'; a = txt.index(key); e = a + len(key); pos = 0; lines = []; cur = []
        for w in txt.split(' '):
            if cur and s.d.textlength(' '.join(c[0] for c in cur) + ' ' + w, font=f) > R - L: lines.append(cur); cur = []
            cur.append((w, pos)); pos += len(w) + 1
        lines.append(cur)
        for l in lines:
            st = ' '.join(c[0] for c in l); p0 = l[0][1]; i, j = max(a, p0) - p0, min(e, p0 + len(st)) - p0
            if i < j: x1 = L + s.d.textlength(st[:i], font=f); x2 = L + s.d.textlength(st[:j], font=f); s.d.rectangle([x1 - 10, y + 8, x2 + 10, y + int(z * 1.14)], fill=MARK)
            s.d.text((L, y), st, font=f, fill=INK); y += int(z * 1.24)
        return y + 50
    def foot(s, y, src):
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 34
        for l in src: s.t(L, y, l, 72, MUTE); y += 90
        s.i = s.i.crop((0, 0, W, y + 34))
    def save(s, n): assert s.i.height <= 1.25 * W, s.i.height; s.i.save(f'{ROOT}/{n}', optimize=True); print(n, s.i.size)
def line(part): return [flat(r['exact_words']) for r in words() if part in flat(r['exact_words'])][0]
def card1():
    c = Card(); y = c.head('The State Department\u2019s own pages', ['Washington wanted fewer', 'births in poor countries.', 'It worried how that looked.'])
    y = c.passage(y, 'Letter to President Ford with the plan, December 1974', line('minimize criticism that'), 'minimize criticism')
    y = c.passage(y, 'Henry Kissinger, April 1976', line('hold others down'), 'we cannot look just as if we are trying to hold others down')
    c.foot(y, ['13 countries came first. Ford\u2019s decision asked for free choice.', 'Source: Foreign Relations of the United States, 1969-1976, E-14.']); c.save('CARD.png')
def card2():
    n = countries(); assert len(n) == 13
    c = Card(); y = c.head('The plan that went to President Ford, 1974', ['13 countries came first:', '47% of the world\u2019s', 'population growth']); h = 250; m = L + (R - L) * .47
    c.d.rectangle([L, y, m, y + h], fill=ACC); c.d.rectangle([m + 10, y, R, y + h], fill=GREY)
    c.t(L + 45, y + h / 2, '13 countries: 47%', 124, PAPER, 700, 'lm'); c.t(m + 60, y + h / 2, 'All others: 53%', 124, INK2, 600, 'lm'); y += h + 80
    for i, x in enumerate(n): c.t(L + (i // 5) * 950, y + (i % 5) * 190, x, 140, INK, 600)
    y += 5 * 190 + 30
    c.foot(y, ['Share of the world\u2019s population growth as the study of 1974 gave it.', 'Source: Foreign Relations of the United States, 1969-1976, E-14.']); c.save('CARD_2.png')
if __name__ == '__main__': card1(); card2()
