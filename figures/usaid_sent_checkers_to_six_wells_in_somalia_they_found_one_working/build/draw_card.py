"""Draws CARD.png and three previews: twelve wells, the page of the audit and 21 checks."""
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

    WE, C = table('the_twelve_wells'), {r['year of the report']: r for r in table('the_two_counts')}
    groups = [(g, sum(r['group on the card'] == g for r in WE)) for g in ('worked', 'did not work', 'not confirmed', 'not on the list')]
    need([n for _, n in groups] == [1, 2, 3, 6] and len(WE) == 12, 'the twelve')
    for r in C.values():
        need(int(r['all']) == int(r['without'])+int(r['rest']), 'a count')
    GRAY = '#b9b3a6'

    t(L, 218, 'USAID sent checkers to six wells in Somalia.', 212, 600, serif=True, width=RR-L)
    t(L, 430, 'They found one working.', 212, 600, RUST, serif=True, width=RR-L)
    y = para(L, 584, 'A USAID project was supposed to build 12 wells. USAID’s own staff couldn’t often go and look, so it paid a company in Virginia to check its projects.', 76, RR-L, 520, SEC, 1.25, serif=False)
    d.line((L, y-20, RR, y-20), fill=INK, width=4)

    # 1: twelve wells
    y += 74
    t(L, y, '1  Twelve wells planned, six on the list in June 2014, one found working', 88, 780, width=RR-L)
    gap, slot = 84, (RR-L-3*84)/12
    x, spans = L, []
    for g, n in groups:
        spans.append((g, n, x, x+n*slot))
        x += n*slot+gap
    by = y+140
    t((L+spans[2][3])/2, by-22, 'the six that the checkers were sent to', 74, 620, SEC, a='m')
    d.line((L, by+34, L, by, spans[2][3], by, spans[2][3], by+34), fill=SEC, width=5)
    ground, deep, half = by+290, 540, 74
    for g, n, x0, x1 in spans:
        col = {'worked': GREEN, 'did not work': RUST, 'not confirmed': RUST, 'not on the list': GRAY}[g]
        dash = g == 'not confirmed'
        d.line((x0, ground, x1, ground), fill=INK if g != 'not on the list' else GRAY, width=7)
        for i in range(n):
            c = round(x0+slot*(i+.5))
            wall, roof = ground-84, ground-222

            def seg(a, b, w=9):
                (ax, ay), (bx, bh) = a, b
                if not dash:
                    d.line((ax, ay, bx, bh), fill=col, width=w)
                    return
                m = max(1, round(max(abs(bx-ax), abs(bh-ay))/38))
                for k in range(m):
                    p, q = k/m, (k+.55)/m
                    d.line((ax+(bx-ax)*p, ay+(bh-ay)*p, ax+(bx-ax)*q, ay+(bh-ay)*q), fill=col, width=w)
            if g == 'worked':
                d.rectangle((c-half, ground+170, c+half, ground+deep), fill=GREEN)
            elif g == 'did not work':
                d.rectangle((c-half, ground, c+half, ground+deep), fill=SAND)
            for sx in (-1, 1):
                seg((c+sx*half, ground), (c+sx*half, ground+deep))
                seg((c+sx*(half+16), wall), (c+sx*(half+16), ground))
                seg((c+sx*62, roof+44), (c+sx*62, wall))
                seg((c, roof), (c+sx*108, roof+58))
            seg((c-half, ground+deep), (c+half, ground+deep))
            seg((c-half-16, wall), (c+half+16, wall))
            if g == 'did not work':
                for sx in (-1, 1):
                    d.line((c-sx*44, ground+236, c+sx*44, ground+324), fill=RUST, width=16)
            if dash:
                t(c, ground+330, '?', 170, 640, RUST, a='m', serif=True)
    y = ground+deep
    for (g, n, x0, x1), s in zip(spans, ('worked', 'didn’t work', 'couldn’t be confirmed', 'weren’t on the list for this check')):
        col = {'worked': GREEN, 'not on the list': SEC}.get(g, RUST)
        t((x0+x1)/2, y+176, str(n), 190, 640, col, a='m', serif=True)
        t((x0+x1)/2, y+262, s, 76, 680, col, a='m', width=x1-x0+70)
    y += 330

    def cut(name, x, y, width):
        x, y = round(x), round(y)
        with Image.open(ROOT/'build/crops'/name) as f:
            c = f.convert('RGB')
        c = c.resize((width-8, round(c.height*(width-8)/c.width)), Image.Resampling.LANCZOS)
        im.paste(c, (x+4, y+4))
        d.rectangle((x, y, x+width, y+c.height+8), outline='#8d877a', width=4)
        return y+c.height+8

    # the page
    y += 80
    t(L, y, 'USAID had been told of problems in 2012', 88, 780)
    t(RR, y, 'Inspector general, Sept. 2015, page 8', 72, 500, SEC, a='r')
    y = cut('audit_page_8.png', L, y+44, RR-L)+56
    d.line((L, y, RR, y), fill=INK, width=4)

    # 2: every check
    a = C['2015']
    n, bad, rest = int(a['all']), int(a['without']), int(a['rest'])
    y += 112
    t(L, y, f'2  {bad} of {n} checks: USAID couldn’t prove that any problem was fixed', 88, 780, width=RR-L)
    y = para(L, y+100, 'One square is one check in a $100 million program: checkers visit a project, see if it works and report the problems to USAID.', 76, RR-L, 500, SEC, 1.24, serif=False)
    step, size = (RR-L)/n, 138
    y -= 34
    for i in range(n):
        q = round(L+i*step+(step-size)/2)
        d.rectangle((q, y, q+size, y+size), fill=RUST if i < bad else SAND)
    y += size+96
    t(L+12, y, f'{bad} without proof of a fix', 80, 680, RUST)
    t(RR-12, y, f'{rest} others', 80, 680, SEC, a='r')
    y += 58
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 26
    for s, col, n in (('The checkers were hired to look, not to build. The audit doesn’t name the builder. “Couldn’t be confirmed” doesn’t prove that a well was never built. The inspector picked three of eight programs, not all. The head of one program said that its own system had already found the same problems as the checkers and that they were addressed.', INK, 76),
                      ('Source: USAID inspector general, audit 4-649-15-005-P, 2015. Wells drawn, not to scale. The yellow is mine.', SEC, 64)):
        y = para(L, y+n*1.14, s, n, RR-L, 520 if col == INK else 470, col, lh=1.22, serif=False)-n*1.22+20
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
