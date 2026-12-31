"""Draws CARD.png and three previews: 26 half-years of decisions from tables/the_26_half_years.tsv, and the passage on who decides."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 4010, 100, 3500
PAPER, INK, SEC, RULE, RUST, GRAY, MARK = '#faf9f5', '#141413', '#4a4843', '#e1dcd0', '#b23a14', '#b9b3a6', '#ffe27a'
SHORT = {'April': 'Apr.', 'September': 'Sept.', 'October': 'Oct.', 'March': 'March'}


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


def numbers():
    R = [(r['half-year'], int(r['let stand, dollars']), int(r['rejected at first, dollars']), int(r['of what was let stand: questioned as unsupported'])) for r in table('the_26_half_years')]
    need(len(R) == 26, 'not 26 half-years')
    return R


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    R = numbers()
    stand, rej, uns = (sum(r[i] for r in R) for i in (1, 2, 3))
    more = sum(r[1] > r[2] for r in R)
    m = lambda n: f'${n/1e6:.0f} million'
    bill = {(r['when'], r['what']): int(r['dollars']) for r in table('one_bill_in_iraq')}
    first, last = bill['February 2011', 'rejected by USAID'], bill['June 2011', 'rejected by USAID, second revision']

    x = L+t(L, 256, 'USAID ', 222, 600, serif=True)
    need(x+t(x, 256, 'graded its own homework', 222, 600, RUST, serif=True) <= RR, 'the title runs off the card')
    t(L, 396, f'Auditors questioned ${(stand+rej)/1e9:.2f} billion in USAID spending. USAID itself decided, April 2009 to March 2022.', 74, 520, SEC, width=RR-L)
    d.line((L, 440, RR, 440), fill=INK, width=4)

    # the two sums, which are the key to the colours
    a = t(L, 624, m(stand), 178, 620, RUST, serif=True)
    t(L+a+36, 624, 'let stand', 74, 700, RUST)
    b = t(1810, 624, m(rej), 178, 620, SEC, serif=True)
    need(1810+b+36+t(1810+b+36, 624, 'rejected at first', 74, 700, SEC) <= RR, 'the second sum is too wide')
    t(L, 756, f'In {more} of {len(R)} half-years USAID let more stand than it rejected', 80, 760)
    t(RR, 756, 'millions of dollars', 60, 500, SEC, a='r')

    # 26 rows, one scale
    top, step, bar, x0 = 800, 92, 66, 1010
    k = (RR-210-x0)/max(r[1]+r[2] for r in R)
    for i, (name, s, r, _) in enumerate(R):
        y = top+i*step
        if i % 2 == 0:
            d.rectangle((L, y, RR, y+step-1), fill='#f3f0e7')
        p = name.split()
        lab = f'{SHORT[p[0]]} to {SHORT[p[2]]} {p[3]}' if len(p) == 4 else f'{SHORT[p[0]]} {p[1]} to {SHORT[p[3]]} {p[4]}'
        t(L+14, y+68, lab, 60, 520, width=630)
        t(x0-26, y+70, f'{s/1e6:.1f}', 66, 780, RUST, a='r')
        x1, x2, yb = x0+s*k, x0+(s+r)*k, y+(step-bar)/2
        d.rectangle((x0, yb, x1, yb+bar), fill=RUST)
        d.rectangle((x1+4, yb, max(x2, x1+8), yb+bar), fill=GRAY)
        t(max(x2, x1+8)+20, y+70, f'{r/1e6:.1f}', 66, 640, SEC)
    # one note, beside the half-year in which the bill from Iraq was first rejected
    i = [r[0] for r in R].index('October 2010 to March 2011')
    y = top+i*step
    need(R[i][2] > first, 'the bill from Iraq is larger than its half-year')
    xe = x0+(R[i][1]+R[i][2])*k+190
    d.line((xe, y+step/2, xe+90, y+step/2), fill=INK, width=5)
    t(xe+110, y+66, f'${first/1e6:.1f} million of this came from one group’s bill in Iraq.', 54, 640, width=RR-xe-130)
    t(xe+110, y+66+step, f'From June 2011 only ${last/1e6:.1f} million stayed rejected.', 54, 640, width=RR-xe-130)

    # a second note, under the half-year in which BearingPoint's bill was first rejected
    bp = {(r['when'], r['what']): int(r['dollars']) for r in table('the_second_bill_in_iraq')}
    first2, last2 = bp['November 2009', 'rejected by USAID'], bp['March 2011', 'rejected by USAID, revised']
    i = [r[0] for r in R].index('October 2009 to March 2010')
    need(R[i][2] > first2, 'the second bill is larger than its half-year')
    y = top+(i+1)*step
    xn = 1490  # further left than the note below, so that both have one size
    wide = t(xn+110, y+66, f'${first2/1e6:.1f} million: BearingPoint’s bill in Iraq. Later only ${last2:,} stayed rejected.', 54, 640)
    need(xn+110+wide <= RR-14, 'the second note is too wide')
    d.line((xn+50, y-(step-bar)/2+6, xn+50, y+46, xn+94, y+46), fill=INK, width=5)

    # the passage
    y = top+len(R)*step+34
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+100, 'USAID’s managers decide. The inspector general, Fall 2023:', 80, 760)
    with Image.open(ROOT/'build/crops/oig_fall_2023_page_35.png') as c:
        crop = c.convert('RGB')
    need(crop.size == (3480, 316), 'the crop')
    hl = Image.new('RGB', crop.size, 'white')
    h = ImageDraw.Draw(hl)
    h.rectangle((464, 108, 3204, 206), fill=MARK)
    h.rectangle((14, 212, 806, 312), fill=MARK)
    crop = ImageChops.multiply(crop, hl).crop((0, 0, 3270, 316))
    # one whole sentence: what stands before and after it on the same lines is covered
    c = ImageDraw.Draw(crop)
    c.rectangle((0, 0, 916, 105), fill='white')
    c.rectangle((810, 209, 3270, 316), fill='white')
    y += 136
    d.rectangle((L, y, RR, y+356), fill='#ffffff', outline=RULE, width=4)
    im.paste(crop, (L+65, int(y)+20))
    y += 356
    foot = (f'A questioned cost is not proven wrong. ${uns/1e6:.0f} million of what was let stand had been questioned because documents were missing or too weak.',
            'Rejected sums are first decisions, and some were cut later. Other agencies decide under the same law.',
            'Source: the inspector general’s 26 half-yearly reports to Congress. Yellow added.')
    for j, s in enumerate(foot):
        t(L, y+78+j*66, s, 50, 500, SEC, width=RR-L)
    need(y+78+2*66 < H-20, 'the foot runs off the card')
    return im


def pictures():
    im = draw()
    yield 'CARD.png', im
    for w in (1000, 430, 390):
        yield f'preview{w}.png', im.resize((w, round(H*w/W)), Image.LANCZOS)


if __name__ == '__main__':
    need(sys.argv[1:] == ['--write'], 'use --write')
    for n, p in pictures():
        p.save(ROOT/n, optimize=False)
