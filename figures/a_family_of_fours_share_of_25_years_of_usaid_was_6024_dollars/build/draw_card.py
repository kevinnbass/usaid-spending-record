"""Draws CARD.png and three previews from the tables."""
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

    S = {r['what']: r for r in table('sums')}
    Y = table('by_year')
    every, over, one = S['USAID, 2001 to 2025'], S['overhead, 2001 to 2025'], S['water and sanitation, 2001 to 2025']
    top, const = table('labels')[:3], S['USAID in 2025 dollars, 2001 to 2025']
    wk, sh = 'weeks of groceries at 237.10 dollars', 'family of four'
    need(abs(sum(float(r['all, family of four']) for r in Y)-float(every[sh])) < .2, 'the years do not add up to the share')

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    t(L, 236, 'A family of four’s share of 25 years', 224, 600, serif=True, width=RR-L)
    t(L, 474, f"of USAID was ${float(every[sh]):,.0f}.", 224, 600, RUST, serif=True)
    para(L, 604, 'What USAID committed from 2001 to 2025, split evenly among everybody in America. One square is one week of groceries for a family of four, at the Department of Agriculture’s price: $237.10.', 74, RR-L, 520, SEC, 1.25, serif=False)
    rule(756)

    # the squares: one square is one week, everywhere on this card
    step, side = (RR-L)/26, 112

    def weeks(y, n, c):
        k = 0
        while n > 1e-9:
            x, part = L+k*step, min(1, n)
            d.rectangle((x, y, x+side, y+side), fill='#efe9dc')
            d.rectangle((x, y, x+side*part, y+side), fill=c)
            n, k = n-part, k+1

    y = 990
    rows = ((every, '25 years of USAID', '$483 billion', '25 weeks of groceries, one a year', RUST),
            (over, 'Overhead', '$52 billion, with the salaries of USAID’s staff. Label: “Direct Administrative Costs”', 'almost 3 weeks of groceries (19 days)', INK),
            (one, 'Filed under water', '$6 billion. Label: “Water Supply and Sanitation”', 'a third of a week of groceries (2 days)', INK))
    need([round(int(r[0]['dollars'])/1e9) for r in rows] == [483, 52, 6], 'the billions')
    need((int(float(every[wk])), round(float(over[wk])*7), round(float(one[wk])*7), round(float(one[wk]), 1)) == (25, 19, 2, .3), 'the weeks')
    for r, what, big, food, c in rows:
        w = t(L, y, f"${float(r[sh]):,.0f}", 220, 640, c, serif=True)
        t(L+w+60, y-94, what, 92, 760)
        t(L+w+60, y+4, big, 72, 500, SEC)
        t(RR, y-94, food, 92, 760, c, a='r')
        weeks(y+58, float(r[wk]), c)
        y += 470
    y -= 170
    need([r['label in the government file'] for r in top] == ['Protection, Assistance and Solutions', 'HIV/AIDS', 'Direct Administrative Costs'], 'the largest labels')
    y = para(L, y, f"Overhead and water are parts of the ${float(every[sh]):,.0f}. Of USAID’s 40 labels only two are larger than overhead: emergency relief (${float(top[0][sh]):,.0f}) and HIV/AIDS (${float(top[1][sh]):,.0f}).", 66, RR-L, 560, INK, 1.27, serif=False)-10
    rule(y)

    t(L, y+122, 'One year’s share rose from $98 in 2001 to $504 in 2023', 96, 780, width=RR-L)
    a, b = [int(r['inflation-adjusted, dollars'])*4/int(p['people on July 1']) for r, p in zip(Y, table('people')) if r['budget year'] in ('2001', '2023')]
    t(L, y+222, f"In dollars of each year. In 2025 dollars it rose from ${a:.0f} to ${b:.0f}, and all 25 years come to ${float(const[sh]):,.0f}.", 66, 500, SEC, width=RR-L)
    base, hi, bw = y+1040, 640, (RR-L)/25
    for i, r in enumerate(Y):
        v, x = float(r['all, family of four']), L+i*bw
        h = v/504.18*hi
        c = RUST if r['budget year'] == '2023' else SAND
        d.rectangle((x+8, base-h, x+bw-8, base), fill=c)
        t(x+bw/2, base-h-18, f'{v:.0f}', 60, 700, RUST if c == RUST else INK, a='m')
        t(x+bw/2, base+68, '’'+r['budget year'][2:], 60, 540, SEC, a='m')
    d.line((L, base, RR, base), fill=INK, width=4)
    y = base+116
    rule(y)
    y = para(L, y+82, 'No real family got this bill: some pay far more in taxes, some far less. It is $241 a year. Committed money, less what was taken back; paid out, the share is $5,857. Overhead isn’t waste, it also pays staff who oversee projects. Some water, as in refugee camps, is filed under emergency relief. Budget years; USAID was wound down in 2025.', 64, RR-L, 500, SEC, 1.27, serif=False)
    y = para(L, y+14, 'Sources: ForeignAssistance.gov, file of September 2, 2026; Census Bureau, people on July 1 of each year; Department of Agriculture, Thrifty Food Plan, November 2026.', 54, RR-L, 480, MUTE, 1.27, serif=False)
    return im.crop((0, 0, W, int(y+10)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
