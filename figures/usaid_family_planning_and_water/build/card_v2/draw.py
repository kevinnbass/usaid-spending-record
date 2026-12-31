#!/usr/bin/env python3
"""Draws CARD__v2.png from tables/five_year_periods.tsv and the words in SPEC.json. Every bar is as long as its number in the table.

    python3 -IB build/card_v2/draw.py OUT.png"""
import csv, functools, json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; ENTRY = HERE.parents[1]
FONTS = ENTRY / 'build/fonts'
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT, YELLOW = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', (255, 226, 122)
W, M, CW, TALL = 2000, 90, 1820, 1.25
SMALL = 47        # the smallest letter
class Bad(Exception): pass

@functools.lru_cache(256)
def font(name, size, *axes): f = ImageFont.truetype(str(FONTS / name), size); f.set_variation_by_axes(list(axes)); return f
def inter(size, weight=400): return font('inter.woff2', size, min(32, max(14, size)), weight)
def serif(size, weight=650): return font('newsreader.woff2', size, weight, 72)
def table(p): return list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter='\t' if str(p).endswith('.tsv') else ','))
def number(s):
    s = str(s).strip(); neg = s.startswith(('-', '(', '−')); s = re.sub(r'[^\d.]', '', s)
    if not re.fullmatch(r'\d+(\.\d*)?|\.\d+', s): raise Bad(f'no number: {s!r}')
    return -float(s) if neg else float(s)
def pick(d, k, default):
    """a number out of a table of the paper"""
    if isinstance(k, (int, float)): return float(k)
    rows = [r for r in table(Path(d) / (k.get('file') or default)) if all(str(r.get(c, '')).strip() == str(v) for c, v in (k.get('where') or {}).items())]; do = k.get('do', 'one')
    if do == 'count': return float(len(rows))
    if not rows or (do == 'one' and len(rows) != 1): raise Bad(f'{len(rows)} rows of the table fit {json.dumps(k, ensure_ascii=False)}')
    return sum(number(r[k['column']]) for r in rows)
def lines(text, f, width):
    """as few lines as fit, and those as even as they get: no single word alone on the last one"""
    L = wrap(text, f, width); lo, hi = width * .5, width
    if len(L) > 1 and '\n' not in text:
        for _ in range(10):
            mid = (lo + hi) / 2
            try: q = wrap(text, f, mid)
            except Bad: lo = mid; continue
            if len(q) <= len(L): hi = mid; L = q
            else: lo = mid
    return L
def wrap(text, f, width):
    out = []
    for para in text.split('\n'):
        cur = ''
        for w in para.split():
            t = (cur + ' ' + w).strip()
            if f.getlength(t) <= width: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    wide = max(f.getlength(l) for l in out)
    if wide > width: raise Bad(f'a word is wider than the picture: {max(out, key=len)[:60]}')
    return out

class Card:
    def __init__(s): s.im = Image.new('RGB', (W, 9000), PAPER); s.d = ImageDraw.Draw(s.im); s.y = 78; s.said = []
    def text(s, role, t, f, fill=INK, lh=1.25):
        if f.size < SMALL: raise Bad(f'{role}: letters of {f.size} px, at least {SMALL}')
        s.said.append([role, t, f.size])
        for l in lines(t, f, CW): s.d.text((M, s.y), l, font=f, fill=fill); s.y += round(f.size * lh)
    def rule(s, fill=LINE, h=4): s.d.rectangle([M, s.y, W - M, s.y + h - 1], fill=fill); s.y += h
    def done(s, low=66):
        h = s.y + low
        if h > TALL * W: raise Bad(f'{h / W:.2f} times as tall as wide, at most {TALL}: a shorter passage or fewer rows')
        return s.im.crop((0, 0, W, h))
def draw_bars(d, p):
    s = p['source']; V = [None if isinstance(r['value'], dict) and r['value'].get('rest') else pick(d, r['value'], s['file']) for r in p['rows']]
    if None in V:
        if V.count(None) > 1 or p.get('whole') is None: raise Bad('rest: one row, and only with whole')
        V[V.index(None)] = pick(d, p['whole'], s['file']) - sum(v for v in V if v is not None)
    if not 2 <= len(V) <= 14: raise Bad(f'{len(V)} rows, 2 to 14')
    if min(V) < 0: raise Bad('a bar below zero')
    if p.get('whole') is not None and abs(sum(V) - pick(d, p['whole'], s['file'])) > .5: raise Bad(f'the rows add up to {sum(V):,.0f}, the whole is {pick(d, p["whole"], s["file"]):,.0f}')
    for bh, step, lab in ((74, 34, 54), (56, 24, 50), (44, 16, 48)):
        c = Card(); c.text('top', p['top'], serif(104), INK, 1.08); c.y += 16; c.text('below', p['below'], inter(50), INK2, 1.3); c.y += 24; c.rule(); c.y += 28; fv = inter(lab + 4, 700); room = max(fv.getlength(r['shown']) for r in p['rows']) + 30
        for r, v in zip(p['rows'], V):
            on = bool(r.get('point')); c.text('label', r['label'], inter(lab, 600 if on else 500), ACCT if on else INK, 1.25); w = max(4, (CW - room) * v / max(max(V), 1e-9)); c.y += 4
            c.d.rectangle([M, c.y, M + w, c.y + bh], fill=ACC if on else INK2); c.d.text((M + w + 22, c.y + bh / 2), r['shown'], font=fv, fill=INK, anchor='lm'); c.said.append(['value', r['shown'], fv.size]); c.y += bh + step
        c.rule(); c.y += 22; c.text('foot', p['foot'], inter(48), MUTED, 1.32)
        try: return c.done(), c.said, dict(line=None, seen=[], marks=[], values=V)
        except Bad as e: last = e
    raise last
def main(out):
    p = json.loads((HERE / 'SPEC.json').read_text(encoding='utf-8')); im, _, info = draw_bars(ENTRY, p)
    for r, v in zip(p['rows'], info['values']):
        if r['shown'] != f'${v / 1e9:.2f} billion': raise Bad(f"{r['label']}: {r['shown']} on the card, {v:,.0f} in the table")
    im.save(out)
if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'): sys.exit(__doc__)
    main(sys.argv[1])
