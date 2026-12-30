"""Draws CARD.png and three previews: twelve years of tax returns, four footnotes, three agreements and the lawsuit."""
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
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, serif), [], []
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
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.86, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    Y, G, F, N = [table(n) for n in ('the_twelve_years', 'the_three_agreements', 'the_four_footnotes', 'news_outlets_in_the_12_footnotes')]
    many = {o: len({r['footnote'] for r in N if r['news outlet'] == o}) for o in {r['news outlet'] for r in N}}
    need(sorted(many.values(), reverse=True)[:3] == [4, 3, 2] and (many['OCCRP'], many['Fox News']) == (4, 3), 'the outlets')
    gov, rev, cents = 'government grants, dollars', 'all revenue, dollars', 'cents of every dollar from governments'
    a, b = sum(int(r[gov]) for r in Y), sum(int(r[rev]) for r in Y)
    need((len(Y), a, b, len(F)) == (12, 70688629, 125986880, 4) and all(round(100*int(r[gov])/int(r[rev])) == int(r[cents]) for r in Y), 'the twelve years')
    signed = [int(r['dollars signed']) for r in G]
    need(sum(signed) == 31508692, 'the agreements')
    m = lambda n: f'${n/1e6:.1f} million'

    def cut(n, x, y, k):
        with Image.open(ROOT/'build/crops'/(n+'.png')) as c:
            c = c.convert('RGB').resize((round(c.width*k), round(c.height*k)), Image.Resampling.LANCZOS)
        im.paste(c, (round(x), round(y)))
        return round(y)+c.height

    t(L, 212, 'The complaint behind Trump’s first impeachment', 212, 600, serif=True, width=RR-L)
    t(L, 412, 'cites one newsroom four times', 212, 600, RUST, serif=True, width=RR-L)
    para(L, 528, f'Governments gave that newsroom {round(100*a/b)} cents of every dollar it took in over twelve years. When Trump froze foreign aid, it sued him.', 72, RR-L, 520, SEC, 1.25, serif=False)
    d.line((L, 672, RR, 672), fill=INK, width=4)

    # 1: twelve years
    x1, X2 = 1850, 1950
    top, CX = 780, 1400
    t(L, top, f'1  Governments gave it {m(a)}', 82, 780, width=x1-L)
    y = top+84
    for i, (col, q) in enumerate(((RUST, 'from governments'), (SAND, 'from everybody else'))):
        d.rectangle((L, y-50+i*62, L+48, y-6+i*62), fill=col)
        t(L+66, y-10+i*62, q, 54, 560, SEC)
    for i, (p, q) in enumerate((('cents of', 'all'), ('each dollar', 'revenue'))):
        t(CX, y-10+i*62, p, 50, 620, RUST, a='r')
        t(CX+40, y-10+i*62, q, 50, 620, SEC)
    y += 40
    x0, k = L+190, 860/max(int(r[rev]) for r in Y)
    y += 58
    for r in Y:
        g, v = int(r[gov]), int(r[rev])
        d.rectangle((x0, y, x0+round(v*k), y+88), fill=SAND)
        d.rectangle((x0, y, x0+round(g*k), y+88), fill=RUST)
        t(L, y+66, r['year'], 66, 680)
        t(CX, y+72, r[cents]+'¢', 88, 640, RUST, a='r', serif=True)
        t(CX+40, y+66, f'${v/1e6:.1f} million', 60, 520, SEC, width=x1-CX-40)
        y += 126
    d.line((L, y, x1, y), fill=INK, width=4)
    t(L, y+108, 'All twelve years', 76, 760)
    t(CX, y+116, f'{round(100*a/b)}¢', 120, 640, RUST, a='r', serif=True)
    t(CX+40, y+108, f'${b/1e6:.0f} million', 64, 700, width=x1-CX-40)
    low1 = y+158

    # 2: the footnotes
    y = top
    t(X2, y, '2  Four footnotes, one newsroom', 82, 780, width=RR-X2)
    t(X2, y+80, 'The whistleblower’s letter of August 12, 2019', 56, 520, SEC, width=RR-X2)
    y += 120
    d.rectangle((X2, y, RR, y+1010), fill='#ffffff', outline='#8d877a', width=4)
    y += 26
    for r in F:
        t(X2+34, y+58, f'Footnote {r["footnote"]}', 56, 720, width=600)
        t(RR-34, y+58, f'page {r["page of the letter"]}', 50, 520, SEC, a='r')
        cut('footnote_'+r['footnote'], X2+34, y+98, 1.55 if r['footnote'] == '4' else 2.1)
        y += 242
    y = top+120+1010
    y = para(X2, y+76, 'All four are about the same story, on two associates of Rudy Giuliani in Ukraine. No other news outlet is in more of the letter’s 12 footnotes: Fox News is in three, and once in the main text. The newsroom is OCCRP, the Organized Crime and Corruption Reporting Project.', 58, RR-X2, 500, SEC, 1.22, serif=False)

    # 4: the lawsuit
    y4 = y+0
    d.line((X2, y4, RR, y4), fill=INK, width=4)
    t(X2, y4+104, '4  Trump froze the aid. It sued.', 82, 780, width=RR-X2)
    y = y4+150
    d.rectangle((X2, y, RR, y+700), fill='#ffffff', outline='#8d877a', width=4)
    t(X2+34, y+72, 'Who sued: the newsroom, by its legal name', 54, 520, SEC, width=RR-X2-68)
    e = cut('lawsuit_newsroom', X2+34, y+100, 1.6)
    t(X2+34, e+90, 'Whom it sued, among others', 54, 520, SEC, width=RR-X2-68)
    e = cut('lawsuit_trump', X2+34, e+120, 1.6)
    need(e < y+690, f'lawsuit {e-y}')
    y = para(X2, y+780, 'Filed February 10, 2025, together with an AIDS group. Names from the amended complaint of May 2, 2025. The newsroom told the court that the freeze cut its budget “by 29 percent”.', 58, RR-X2, 500, SEC, 1.22, serif=False)
    low2 = y-58

    # 3: the agreements
    y3 = low1+20
    d.line((L, y3, x1, y3), fill=INK, width=4)
    t(L, y3+104, f'3  Three USAID agreements: {m(sum(signed))}', 82, 780, width=x1-L)
    y = y3+150
    for r, v in zip(G, signed):
        d.rectangle((x0, y, x0+round(v*k), y+88), fill=GREEN)
        t(L, y+66, r['first signed'][:4], 66, 680)
        z = t(x0+round(v*k)+24, y+66, f'${v/1e6:.2f} million', 62, 720, GREEN)
        y += 126
    y = para(L, y+40, 'For the newsroom’s work, by the year of the first signature. The money of 2011 went first to another nonprofit. Part of this money is already in the red bars above, so the two sums can’t be added. A further USAID award, for Paraguay, isn’t in the sum. It now stands at $119,602.', 58, x1-L, 480, SEC, 1.24, serif=False)
    y = max(y-20, low2+30)
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col, n in (('No document I have shows that USAID ordered or paid for the Giuliani story, and the newsroom denies it. It says that donors have no say in its stories. “Governments” are all of them, not only America’s: the tax returns don’t name them. Signed means promised, not yet paid out.', INK, 64),
                      ('Sources: the complaint; twelve tax returns; USAspending.gov; court filing, May 2, 2025. The yellow is mine. All addresses are on the page.', MUTE, 52)):
        y = para(L, y+n*1.14, s, n, RR-L, 520 if col == INK else 470, col, lh=1.22, serif=False)-n*1.22+18
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
