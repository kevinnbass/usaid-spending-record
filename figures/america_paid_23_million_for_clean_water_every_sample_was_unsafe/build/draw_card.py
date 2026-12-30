"""Draws CARD.png and three previews: the promise, every water test, the words of the report, who runs the system, and the water cart."""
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

    T, K, S, F = [table(n) for n in ('the_water_tests', 'who_runs_it', 'the_sentences', 'the_fact_sheet_online')]
    q = {r['key']: r['its words'] for r in S}
    done = [r for r in T if r['conclusion'] != 'N/A']
    bad = [r for r in done if r['conclusion'] == 'Unsafe for drinking']
    coli = [r for r in done if r['E. coli'] == 'Unacceptable level']
    need((len(T), len(done), len(bad), len(coli)) == (20, 19, 19, 15) and all(r['total coliform'] == 'Unacceptable level' for r in done), 'the tests')
    need(F[2]['saved by the Internet Archive, UTC'].startswith('2025-01-16') and len({r['fingerprint of the file at the Archive'] for r in F}) == 1, 'the fact sheet')
    need('$23 million' in q['cost'], 'the cost')
    need('less than half' in q['half'] and '2-year delay' in q['wastewater'], 'the city officials')

    t(L, 226, 'America paid $23 million for clean water.', 212, 600, serif=True, width=RR-L)
    t(L, 436, 'Every sample was unsafe.', 212, 600, RUST, serif=True, width=RR-L)
    y = para(L, 556, 'In November 2024 USAID’s independent watchdog had the water in Jacobabad, Pakistan, tested.', 68, RR-L, 520, SEC, 1.25, serif=False)
    y -= 30
    d.line((L, y, RR, y), fill=INK, width=4)

    def paste(n, x, y):
        y = round(y)
        with Image.open(ROOT/'build/crops'/n) as c:
            im.paste(c.convert('RGB'), (x, y))
            d.rectangle((x-1, y-1, x+c.width, y+c.height), outline='#8d877a', width=4)
            return y+c.height

    # 1: the promise
    y += 96
    t(L, y, '1  USAID promised “reliable, clean drinking water”', 80, 780, width=RR-L)
    y = paste('promise.png', L, y+42)
    y = para(L, y+76, 'USAID’s own fact sheet on its Pakistan projects. Yellow added.', 62, RR-L, 520, SEC, 1.2, serif=False)

    # 2: every test
    y += 42
    top = y
    X2 = 2260
    gw = X2-120
    t(L, y, '2  Two labs tested it: unsafe, every time', 80, 780, width=gw-L)
    c1, c2, cw = 860, 1510, 630
    y += 60
    for c, s in ((RUST, 'too many coliform bacteria, and too much E. coli'), (SAND, 'too many coliform bacteria, E. coli within the limit')):
        y += 30
        d.rectangle((L, y-8, L+48, y+40), fill=c)
        t(L+70, y+36, s, 58, 520, SEC, width=gw-L-70)
        y += 44
    y += 90
    for x, s in ((c1, 'Laboratory 1'), (c2, 'Laboratory 2')):
        t(x+cw//2, y, s, 64, 720, a='m')
    y += 34
    keys = []
    for r in T:
        if (r['place'], r['where']) not in keys:
            keys.append((r['place'], r['where']))
    need(len(keys) == 10, 'ten places')
    RH = 180
    for p, wh in keys:
        s = p if p.startswith('House') else 'Water tank'
        t(L, y+72, s, 70, 720)
        t(L, y+130, wh, 50, 480, SEC)
        for lab, x in (('1', c1), ('2', c2)):
            r = [r for r in T if (r['place'], r['where'], r['laboratory']) == (p, wh, lab)][0]
            box = (x, y+4, x+cw-20, y+RH-14)
            if r['conclusion'] == 'N/A':
                d.rectangle(box, outline='#8d877a', width=4)
                t(x+(cw-20)//2, y+70, 'not enough water', 54, 560, SEC, a='m')
                t(x+(cw-20)//2, y+130, 'to test', 54, 560, SEC, a='m')
            else:
                hot = r['E. coli'] == 'Unacceptable level'
                d.rectangle(box, fill=RUST if hot else SAND)
                t(x+(cw-20)//2, y+109, 'UNSAFE', 72, 800, '#ffffff' if hot else INK, a='m')
        y += RH
    low = y

    # the inspectors' words
    y = top
    t(X2, y, '3  The inspectors’ words', 80, 780, width=RR-X2)
    y = paste('inspectors.png', X2, y+42)
    t(X2, y+76, 'The report’s text says 18, its tables 19: all unsafe.', 58, 560, width=RR-X2)
    y += 146
    # the cart
    y += 0
    d.line((X2, y-20, RR, y-20), fill=INK, width=4)
    y += 76
    for s in ('4  People still bought', 'water from carts'):
        t(X2 if s[0] == '4' else X2+84, y, s, 80, 780)
        y += 92
    y -= 50
    low2 = paste('cart.png', X2, y)
    X3 = X2+566+44
    yy = para(X3, y+58, '“'+q['cart']+'”', 70, RR-X3, 580, RUST, lh=1.16)
    para(X3, yy+20, 'The inspectors’ photo and caption, September 2024. Photo cropped.', 50, RR-X3, 480, SEC, 1.24, serif=False)
    y = low2
    need(abs(y-low) < 60, f'columns {y} {low}')

    # who runs it
    y = max(low, y)+44
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 100
    t(L, y, '5  The city had too few people and too little money to run it', 80, 780, width=RR-L)
    y += 116
    n, h = [[int(r[c]) for r in K] for c in ('planned', 'found')]
    for x, i in ((L, 0), (L+1100, 1)):
        x += t(x, y, K[i]['what'], 70, 700)+34
        for j in range(n[i]):
            d.ellipse((x, y-56, x+64, y+8), fill=RUST if j < h[i] else PAPER, outline=RUST, width=6)
            x += 82
        t(x+14, y, f'{h[i]} of {n[i]}', 70, 700, RUST)
    x = L+2060
    x += t(x, y, 'All staff', 70, 700)+30
    t(x, y, 'less than half of the need', 70, 700, RUST, width=RR-x)
    y += 104
    x = L+t(L, y, f'{h[2]} percent of the costs covered by water bills,', 70, 700, RUST)+20
    t(x, y, f'{n[2]} percent planned', 70, 700)
    y += 48
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 14
    for s, col, n in (('Water did come, once or twice a week, and some residents praised it. One round of tests, ten places. The city was responsible for the system from April 2021. USAID said it was too early to judge the project, since the wastewater part wasn’t finished. The aid freeze came after the tests, in January 2025.', INK, 64),
                      ('Sources: USAID inspector general, March 4, 2025; USAID fact sheet, Internet Archive; AFP. “All staff” by the word of city officials.', MUTE, 50)):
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
