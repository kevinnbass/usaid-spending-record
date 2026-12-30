"""Draws CARD.png and three previews: two passages of the audit and the years before and after it."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#e9b79f', '#ffe27a'

def table(n):
    with (ROOT/'tables'/(n+'.tsv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def need(ok, what):
    if not ok:
        raise ValueError(what)


@lru_cache(None)
def font(s, w=550, serif=False):
    f = ImageFont.truetype(str(ROOT/'build/fonts'/('newsreader.woff2' if serif else 'inter.woff2')), s)
    f.set_variation_by_axes([w, 48] if serif else [26, w])
    return f


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.28, serif=True, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow, ~ keeps two words together"""
        words, f, line, lines = [z.replace('~', ' ') for z in s.split()], font(size, w, serif), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i, z in enumerate(words):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        lines, y0 = lines+[line], y
        for line in lines:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y0-size*.82, x2+8, y0+size*.25), fill=MARK)
            y0 += size*lh
        for line in lines:
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    S, Y, B = [table(n) for n in ('the_sentences', 'the_years', 'the_kinds')]
    q = {r['key']: r['its words'] for r in S}
    net, co = 'signed, net, dollars', 'of it in cooperative agreements, dollars'
    tot = {r['before or after the audit']: int(r[net]) for r in B if r['type code'] == 'all'}
    coop = {r['before or after the audit']: int(r[net]) for r in B if r['type code'] == '05'}
    for s in tot:
        need(sum(int(r[net]) for r in Y if r['before or after the audit'] == s) == tot[s], 'the sum '+s)
        need(sum(int(r[co]) for r in Y if r['before or after the audit'] == s) == coop[s], 'the agreements '+s)
    need((len(Y), tot['after'], coop['after']) == (20, 1914318664, 1249547144), 'the years')
    need('$81,600' in q['fiasco'] and '$1,125,000' in q['center_sum'] and '$575,500' in q['estimate'], 'the prices')

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    def cut(y, name):
        c = Image.open(ROOT/'build/crops'/(name+'.png')).convert('RGB')
        w = RR-L-60
        c = c.resize((w, round(c.height*w/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((L, y, RR, y+c.height+44), fill='#ffffff', outline='#8d877a', width=4)
        im.paste(c, (L+30, y+22))
        return y+c.height+44

    t(L, 226, 'USAID paid for four chicken houses.', 214, 600, serif=True, width=RR-L)
    t(L, 442, 'Mercy Corps forgot the water.', 214, 600, RUST, serif=True, width=RR-L)
    para(L, 566, 'No chicken ever lived in them, USAID’s inspector general wrote in 2012. After that, USAID signed $1.9~billion more with the same charity, for work all over the world. Signed is not paid.', 70, RR-L, 520, SEC, 1.25, serif=False)
    rule(712)

    t(L, 822, '1  The chicken houses cost $81,600', 86, 780)
    t(RR, 822, 'audit of May 25, 2012, page 10; “MC-BRIDGE” is the program', 58, 500, SEC, a='r')
    y = cut(862, 'chicken')

    y += 112
    t(L, y, '2  The training center: about $1,125,000 spent, unfinished in 2011', 86, 780, width=2980)
    t(RR, y, 'audit, page 12', 58, 500, SEC, a='r')
    y = cut(y+40, 'center')

    # the years, one scale
    y += 54
    rule(y)
    y += 108
    t(L, y, '3  After the audit, USAID signed $1.9 billion more with Mercy Corps', 92, 780, width=RR-L)
    t(L, y+78, 'New money signed in each budget year (October to September), in millions of dollars, for work all over the world', 62, 500, SEC, width=RR-L)
    need('as opposed to a contract' in q['say'], 'little say')
    for i, (c, s) in enumerate(((RUST, 'in cooperative agreements, like both programs in the audit: USAID has less say than in a contract'), (SAND, 'in other forms, mostly grants'))):
        d.rectangle((L, y+128+i*84, L+52, y+180+i*84), fill=c)
        t(L+74, y+174+i*84, s, 62, 560, width=RR-L-74)
    top, base = y+350, y+1496
    step, bw = (RR-L-60)/20, 136
    k = (base-top)/max(int(r[net]) for r in Y)
    for i, r in enumerate(Y):
        after = r['before or after the audit'] == 'after'
        x = L+i*step+(60 if after else 0)+14
        v, c = int(r[net]), int(r[co])
        need(0 < c <= v, 'bar '+r['fiscal year'])
        d.rectangle((x, base-round(v*k), x+bw, base), fill=SAND)
        d.rectangle((x, base-round(c*k), x+bw, base), fill=RUST)
        t(x+bw/2, base-round(v*k)-22, str(round(v/1e6)), 72, 740, INK, a='m')
        t(x+bw/2, base+74, r['fiscal year'], 58, 620, SEC, a='m')
    xa = L+5*step+30-6
    for z in range(int(top+90), int(base+70), 34):
        d.line((xa, z, xa, z+20), fill=INK, width=6)
    t(xa+28, top+136, 'The audit,', 68, 780)
    t(xa+28, top+216, 'May 25, 2012', 68, 780)
    t(L, top+118, 'Before', 68, 700, SEC)
    t(L, top+246, f'${tot["before"]/1e6:.0f} million', 124, 640, INK, serif=True)
    t(L, top+322, 'in 4 years and 8 months', 62, 600, SEC)
    x = L+8*step+90
    t(x, top+4, 'After', 68, 700, SEC)
    t(x, top+178, f'${tot["after"]/1e9:.1f} billion', 180, 640, RUST, serif=True)
    for i, s in enumerate(('in 14 years and 3 months,', 'for work all over the world;', 'signed is not paid')):
        t(x, top+264+i*74, s, 62, 640, SEC, width=800)
    t(RR, base+158, '2026: to August', 54, 500, SEC, a='r')
    d.line((L, base, RR, base), fill=INK, width=5)
    t(L, base+158, f'After the audit, ${coop["after"]/1e9:.2f} billion was signed in cooperative agreements.', 58, 620, INK)

    y = base+204
    rule(y)
    y += 14
    for s, col, n in (('The auditors saw neither the chicken houses nor the center; Mercy Corps officials described them. A partner, Norwegian People’s Aid, built the center. Sudan expelled Mercy Corps in 2009, and by the time of the audit all staff had been evacuated from the area of the chicken houses. USAID asked for the audit and ended both programs early. The audit alleges no fraud.', INK, 68),
                      ('Sources: USAID inspector general, audit 4-668-12-009-P; USAspending.gov, December 30, 2026. The yellow is mine.', SEC, 54)):
        y = para(L, y+n*1.1, s, n, RR-L, 520 if col == INK else 470, col, lh=1.24, serif=False)-n*1.24+20
    return im.crop((0, 0, W, int(y+52)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
