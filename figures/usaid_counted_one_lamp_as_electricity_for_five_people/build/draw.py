#!/usr/bin/env python3
"""Draws the two cards of this page again, pixel for pixel (needs Pillow):
  python3 -IB build/draw.py OUT.png      CARD.png, the passage of the report with the yellow marks
  python3 -IB build/draw.py OUT.png 2    CARD_2.png, the chart, from tables/connections_by_year.tsv
build/passage.png is the cut out of page 4 of the report at 400 dpi without marks; build/passage.json has the places of the yellow."""
import csv, json, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT, YELLOW = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', (255, 226, 122)
W, M, CW = 2000, 90, 1820

def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/name), size); f.set_variation_by_axes(list(axes)); return f
def inter(size, weight=400): return font('inter.woff2', size, min(32, max(14, size)), weight)
def serif(size): return font('newsreader.woff2', size, 650, 72)
def wrap(text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur+' '+w).strip()
        if f.getlength(t) <= width: cur = t
        else: out.append(cur); cur = w
    return out+[cur]
def lines(text, f):
    """as few lines as fit, and those as even as they get"""
    best = wrap(text, f, CW); lo, hi = CW*.5, CW
    if len(best) > 1:
        for _ in range(10):
            mid = (lo+hi)/2; q = wrap(text, f, mid)
            if max(f.getlength(l) for l in q) <= mid and len(q) <= len(best): hi = mid; best = q
            else: lo = mid
    return best

class Card:
    def __init__(s): s.im = Image.new('RGB', (W, 4000), PAPER); s.d = ImageDraw.Draw(s.im); s.y = 78
    def text(s, t, f, fill, lh):
        for l in lines(t, f): s.d.text((M, s.y), l, font=f, fill=fill); s.y += round(f.size*lh)
    def rule(s): s.d.rectangle([M, s.y, W-M, s.y+3], fill=LINE); s.y += 4
    def done(s): return s.im.crop((0, 0, W, s.y+66))

def passage():
    P = json.loads((ROOT/'build/passage.json').read_text(encoding='utf-8')); im = Image.open(ROOT/'build/passage.png').convert('RGB')
    lay = Image.new('RGB', im.size, 'white'); d = ImageDraw.Draw(lay)
    for b in P['yellow']: d.rectangle(b, fill=YELLOW)
    im = ImageChops.multiply(im, lay); w = CW-60; im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    c = Card(); c.text('USAID’s Power Africa, annual report, August 2017, page 4', inter(60, 600), INK2, 1.2); c.y += 14; c.rule(); c.y += 40
    h = im.height+60; c.d.rectangle([M, c.y, W-M, c.y+h], fill=im.getpixel((2, 2)), outline=LINE, width=4); c.im.paste(im, (M+30, c.y+30)); c.y += h+48
    c.text('USAID counted 10.6 million connections as 53 million people: five on average.', serif(84), INK, 1.1); c.y += 14
    c.text('Solar lanterns were about two thirds of these by the report’s own page 6, 78 percent by the inspector general’s audit of 2019. The report calls such a lamp “a critical first step” for many households. The yellow is ours.', inter(48), MUTED, 1.35)
    return c.done()

def chart():
    with open(ROOT/'tables/connections_by_year.tsv', encoding='utf-8', newline='') as f: R = list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    V = [int(r['reported_connections']) for r in R]; fv = inter(58, 700); room = max(fv.getlength(f'{v:,}') for v in V)+30
    c = Card(); c.text('Four years, four ways USAID counted new electricity in Africa', serif(104), INK, 1.08); c.y += 16
    c.text('New connections its Power Africa program reported, as a running total', inter(50), INK2, 1.3); c.y += 24; c.rule(); c.y += 28
    for r, v in zip(R, V):
        on = r['year'] == '2017'; c.text(f"{r['year']}: {r['label_on_the_card']}", inter(54, 600 if on else 500), ACCT if on else INK, 1.25); c.y += 4; w = (CW-room)*v/max(V)
        c.d.rectangle([M, c.y, M+w, c.y+74], fill=ACC if on else INK2); c.d.text((M+w+22, c.y+37), f'{v:,}', font=fv, fill=INK, anchor='lm'); c.y += 108
    c.rule(); c.y += 22; c.text('The audit: “the fluctuation in reporting is a result of the changes in methodology.” Source: USAID’s inspector general, audit of March 7, 2019, table 2, page 11.', inter(48), MUTED, 1.32)
    return c.done()

if __name__ == '__main__':
    if len(sys.argv) not in (2, 3) or sys.argv[1].startswith('-') or sys.argv[2:] not in ([], ['2']): sys.exit(__doc__)
    (chart if sys.argv[2:] else passage)().save(sys.argv[1])
