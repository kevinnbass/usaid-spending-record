#!/usr/bin/env python3
"""Draws CARD.png and CARD_2.png from sources/ (Python 3 and Pillow)."""
import os, sys
from datetime import date
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count import ROOT, D, words
from PIL import Image, ImageDraw, ImageFont
PAPER, INK, INK2, MUTE, LINE, ACC, ACCT, GREY, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', '#8d897f', '#f6cdb8'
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
    def head(s, kick, title, top=232):
        s.t(L, 85, kick.upper(), 72, MUTE, 600); s.d.rectangle([L, 185, R, 188], fill=LINE); y = 225; z = top
        while max(s.d.textlength(l, font=font('n', z, 650)) for l in title) > R - L: z -= 2
        for l in title: s.t(L, y, l, z, INK, 650, k='n'); y += int(z * 1.02)
        return y + 40
    def marked(s, y, text, marks, size, x0=L, x1=R):
        """the passage set word by word; the words of each marked phrase get a coloured ground"""
        on = [False] * len(text)
        for m in marks:
            a = text.index(m); on[a:a + len(m)] = [True] * len(m)
        f = font('n', size, 500); g = font('n', size, 700); sp = s.d.textlength(' ', font=f); lines = [[]]; x = x0; p = 0
        for w in text.split(' '):
            hot = on[p + 1 if w[0] == '"' and len(w) > 1 else p]; p += len(w) + 1; n = s.d.textlength(w, font=g if hot else f)
            if x + n > x1: lines.append([]); x = x0
            lines[-1].append((x, w, n, hot)); x += n + sp
        for l in lines:
            for j, (x, w, n, hot) in enumerate(l):
                if hot: s.d.rectangle([x - 8, y - size * .02, x + n + (sp + 1 if j + 1 < len(l) and l[j + 1][3] else 8), y + size * 1.08], fill=MARK)
            for x, w, n, hot in l: s.d.text((x, y), w, font=g if hot else f, fill=ACCT if hot else INK)
            y += int(size * 1.3)
        return y
    def foot(s, y, src):
        s.d.rectangle([L, y, R, y + 3], fill=LINE); y += 30
        for l in src: s.t(L, y, l, 70, MUTE); y += 84
        s.i = s.i.crop((0, 0, W, y + 30))
    def save(s, n): assert s.i.height <= 1.25 * W, s.i.height; s.i.save(f'{ROOT}/{n}', optimize=True); print(n, s.i.size)
def card1():
    c = Card(); y = c.head('Kyrgyzstan, 2003 to 2007', ['America paid for a', 'printing press. The next', 'government raided it.'])
    c.t(L, y, 'It printed independent newspapers from 2003 on.', 92, INK2); y += 118
    c.t(L, y, 'In 2007, the State Department said of the raid:', 92, INK2); y += 175
    c.d.rectangle([L, y, L + 16, y + 10], fill=ACC); top = y
    y = c.marked(y, '"' + words('The State Department on the raid') + '"', ['act of censorship', 'benefited from a free press', 'disappointing'], 168, L + 75)
    c.d.rectangle([L, top, L + 16, y - 20], fill=ACC); y += 50
    c.foot(y, ['State Department spokesman, April 20, 2007. The prime minister later apologized.', 'The State Department paid, Norway and the Open Society Institute helped.', 'Sources: Radio Free Europe/Radio Liberty, Freedom House.']); c.save('CARD.png')
def card2():
    c = Card(); y = c.head('Kyrgyzstan, 2003 to 2010', ['One American-paid press,', 'two presidents'])
    a0, a1 = date(2003, 7, 1), date(2010, 7, 1); x0, x1 = L, R; X = lambda d: x0 + (d - a0).days * (x1 - x0) / (a1 - a0).days; y += 20
    c.t(L, y, 'Who ruled', 84, INK2, 700); y += 115
    def bar(a, b, t, col, sub, yy):
        c.d.rectangle([X(a) + 4, yy, X(b) - 4, yy + 220], fill=col); m = (X(a) + X(b)) / 2; c.t(m, yy + 80, t, 104, '#ffffff', 700, 'mm'); c.t(m, yy + 168, sub, 70, '#ffffff', 500, 'mm')
    bar(a0, D['akayev'], 'Akayev', GREY, 'fled March 2005', y); bar(D['akayev'], date(2010, 4, 7), 'Bakiyev', INK2, 'fled April 2010', y); ytop = y + 220; y += 320
    c.t(L, y, 'The press', 84, INK2, 700); y += 115
    c.d.rectangle([X(D['opened']), y, x1, y + 130], fill='#eac9b9'); py = y
    for k in ('cut', 'raid'): c.d.rectangle([X(D[k]) - 13, y - 30, X(D[k]) + 13, y + 190], fill=ACC)
    c.t(X(D['opened']) + 30, y + 65, 'opens', 78, ACCT, 700, 'lm'); y += 220
    for k, al, big, rest in (('cut', 'la', 'Feb. 22, 2005', ['Power cut,', 'five days before', 'a vote. The U.S.', 'embassy sends', 'two generators.']), ('raid', 'la', 'April 20, 2007', ['Raid by some 30', 'security officers.', 'Four newspapers', 'seized.'])):
        x = X(D[k]) - 13; c.t(x, y, big, 92, ACCT, 700, al); q = y + 125
        for l in rest: c.t(x, q, l, 84, INK, 500, al); q += 104
    y += 125 + 5 * 104 + 40
    c.d.rectangle([x0, y, x1, y + 4], fill=MUTE)
    for a in range(2004, 2011): c.d.rectangle([X(date(a, 1, 1)) - 2, y, X(date(a, 1, 1)) + 2, y + 24], fill=MUTE); c.t(X(date(a, 1, 1)), y + 40, str(a), 72, MUTE, 400, 'ma')
    y += 165
    c.foot(y, ['The authorities denied a political reason for the power cut.', 'The prime minister later apologized for the raid.', 'Sources: OSCE, Committee to Protect Journalists, New York Times, Freedom House.']); c.save('CARD_2.png')
card1(); card2()
