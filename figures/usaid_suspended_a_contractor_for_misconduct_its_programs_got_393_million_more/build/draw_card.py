"""Draws CARD.png and three previews: 68 awards year by year, the twelve biggest, a marked page and the inspector general's words."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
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

    Y, A, S = [table(n) for n in ('year_by_year', 'the_68_awards', 'the_sentences')]
    q = {r['key']: r['its words'] for r in S}
    old, new = 'signed with the Academy, dollars', 'signed with FHI 360, dollars'
    late = 'signed with FHI 360 since July 1, 2011, dollars'
    after = sum(float(r[new]) for r in Y)
    before = sum(float(r[old]) for r in Y)
    each = [float(r[late]) for r in A]
    need(len(A) == 68 and round(after/1e6) == 393 and abs(sum(each)-after) < 1, 'the 68 and their sum')
    mil = lambda v, n=0: ('−' if v < 0 else '')+f'${abs(v)/1e6:,.{n}f} million'
    with (ROOT/'build/crops/yellow.tsv').open(encoding='utf-8') as f:
        yellow = list(csv.DictReader(f, delimiter='\t'))
    with (ROOT/'build/crops/full_stop.tsv').open(encoding='utf-8') as f:
        stops = list(csv.DictReader(f, delimiter='\t'))

    def cut(n, x, y, foot=True):
        """a cut-out of the original page with the yellow of the table laid over it"""
        with Image.open(ROOT/'build/crops'/(n+'.png')) as c:
            c = c.convert('RGB')
        o = Image.new('RGB', c.size, '#ffffff')
        g = ImageDraw.Draw(o)
        for r in yellow:
            if r['cut'] == n:
                g.rectangle([int(r[k]) for k in ('left', 'top', 'right', 'bottom')], fill=MARK)
        x, y = round(x), round(y)
        im.paste(ImageChops.multiply(c, o), (x, y))
        sx, sy = [x+int(r['left']) for r in stops if r['cut'] == n][0], [y+int(r['top']) for r in stops if r['cut'] == n][0]
        x2, y2 = x+c.width-1, y+c.height-1
        d.rectangle((sx, sy, x2+2, y2+2), fill=PAPER)
        d.line(((x, y), (x2, y), (x2, sy), (sx, sy), (sx, y2), (x, y2), (x, y)), fill='#8d877a', width=4)
        return y+c.height, c.width

    t(L, 206, 'USAID suspended a contractor for misconduct.', 210, 600, serif=True, width=RR-L)
    t(L, 398, 'Its programs got $393 million more', 210, 600, RUST, serif=True, width=RR-L)
    y = para(L, 528, 'The contractor was the Academy for Educational Development (AED). Another nonprofit, FHI 360, took over its programs. FHI 360 didn’t commit the misconduct.', 68, RR-L, 520, SEC, 1.22, serif=False)
    y -= 36
    d.line((L, y, RR, y), fill=INK, width=4)

    # 1: the same 68 awards, year by year
    y += 94
    t(L, y, '1  The same 68 awards went on under a new name', 84, 780, width=RR-L)
    t(L, y+76, 'What USAID signed on them, minus what it took back, in millions of dollars, by fiscal year (October to September)', 56, 500, SEC, width=RR-L)
    top, base = y+190, y+770
    under = 'of it while the Academy was suspended, December 8, 2010 to June 30, 2011, dollars'
    show = [r for r in Y if 2010 <= int(r['fiscal year']) <= 2016]
    rest = sum(float(r[old])+float(r[new]) for r in Y if int(r['fiscal year']) > 2016)
    held = sum(float(r[under]) for r in Y)
    need(round(held/1e6) == 31, 'the suspended Academy')
    k = (base-top)/max(float(r[old])+float(r[new]) for r in show)
    step = (RR-L+52)/len(show)
    GRAY = '#8a857a'
    for i, r in enumerate(show):
        x, z = round(L+i*step), round(L+i*step+step-52)
        s, b = float(r[under]), float(r[new])
        a = float(r[old])-s
        small = None
        mid, low, n = (x+z)//2, base, sum(v > 0 for v in (a, s, b))
        for v, c in ((a, GRAY), (s, INK), (b, RUST)):
            if not v:
                continue
            up = low-round(v*k)
            d.rectangle((x, up, z, low-(6 if low < base else 0)), fill=c)
            if n > 1 and v > 2e7:
                t(mid, (low+up)//2+29, f'{v/1e6:.0f}', 84, 760, '#ffffff', a='m')
            elif v > 5e6:
                t(mid, up-24, f'{v/1e6:.0f}', 84, 760, c if c != GRAY else INK, a='m')
            else:
                small = (mid, up-30, f'+ {v/1e6:.0f} Academy')
            low = up
        if small:
            t(*small, 58, 660, '#ffffff', a='m')
        t(mid, base+76, r['fiscal year'], 70, 640, a='m')
    d.line((L, base, RR, base), fill=INK, width=4)
    X = round(L+2*step)+20
    for j, (c, s, e) in enumerate(((GRAY, 'Signed with the Academy', INK), (INK, f'{mil(held)} signed with the Academy after its suspension in December 2010', INK), (RUST, f'{mil(after)} signed with FHI 360, on top of that, from July 2011', RUST))):
        yy = top-32+j*80
        d.rectangle((X, yy-50, X+54, yy+4), fill=c)
        t(X+80, yy, s, 70, 700, e, width=RR-X-80)
    t(RR, top+252, f'2017 to 2023: {mil(-rest)} taken back', 62, 600, SEC, a='r')

    # 2: where it went
    y = base+114
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    t(L, y, 'Where the $393 million went, the twelve biggest', 78, 760, width=RR-L)
    y += 92
    big = A[:12]
    need(each == sorted(each, reverse=True) and all(r['on the card'] for r in big), 'the order')
    col = 1660
    kk = 560/each[0]
    for i, (r, v) in enumerate(zip(big, each)):
        x, yy = (L, y+i*78) if i < 6 else (L+col+80, y+(i-6)*78)
        w = t(x, yy, r['on the card'], 56, 700, width=700)
        place = r['place on the card']
        if place:
            t(x+w+20, yy, place, 56, 480, SEC, width=960-w-20)
        x0 = x+980
        d.rectangle((x0, yy-46, x0+round(v*kk), yy+12), fill=RUST)
        t(x0+round(v*kk)+18, yy, f'{v/1e6:.0f}', 58, 740, RUST)
    y += 6*78+4
    more = [v for v in each[12:] if v > 0]
    none = [v for v in each if v <= 0]
    need(len(more)+len(none)+12 == 68, 'the rest')
    t(L, y, f'{len(more)} other awards got {mil(sum(more))} together. The last {len(none)} got nothing new, and {mil(-sum(none))} was taken back.', 56, 520, SEC, width=RR-L)

    # 3: the papers
    y += 46
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    t(L, y, '2  Why it was suspended', 84, 780, width=RR-L)
    y, w = cut('suspends', L, y+38)
    for j, s in enumerate(('USAID’s inspector', 'general, report to', 'Congress, March 2011')):
        t(L+w+44, y-210+j*78, s, 60, 480, SEC, width=RR-L-w-44)
    y += 50
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 92
    XR = 1960
    t(L, y, '3  Its employee wrote USAID’s request', 84, 780, width=XR-L-90)
    t(XR, y, '4  It hired relatives of USAID’s overseer', 84, 780, width=RR-XR)
    s1, s2, s3 = q['wrote'], q['won'], q['relatives']
    cutoff = 'inappropriately hired relatives'
    need(s1.startswith('an employee of AED') and cutoff in s3, 'the words')
    a1 = para(L, y+112, '“... '+s1, 80, XR-L-90, 520, lh=1.17, mark='a request by a USAID employee to write the request for applications')
    a1 = para(L, a1+6, s2+'”', 80, XR-L-90, 520, lh=1.17, mark='won the $100 million award.”')
    t(L, a1+2, 'The same office, September 2011', 60, 480, SEC, width=XR-L-90)
    a2 = para(XR, y+112, '“... '+s3[s3.index(cutoff):]+'”', 80, RR-XR, 520, lh=1.17, mark=cutoff)
    t(XR, a2+2, 'The same office, September 2010', 60, 480, SEC)
    a2 += 134
    t(XR, a2, '5  Ethiopia’s schools: old contract, new name', 84, 780, width=RR-XR)
    a2 = para(XR, a2+106, f'“{q["novation"]}”', 84, RR-XR, 600, mark=f'“{q["novation"]}”', lh=1.08)
    t(XR, a2+2, 'USAID’s own record, August 2011', 60, 480, SEC)
    y = max(a1+2, a2+2)+48
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 10
    for s, c, z in (('Signed isn’t paid. The Academy settled and admitted no liability. Somebody had to finish the programs, and no report I have read says that this money was misused.', INK, 68),
                    ('Sources: USAspending, December 29, 2026; USAID’s inspector general. All addresses are on the page. The yellow is mine.', MUTE, 54)):
        y = para(L, y+z*1.14, s, z, RR-L, 540 if c == INK else 470, c, lh=1.2, serif=False)-z*1.2+16
    return im.crop((0, 0, W, int(y+50)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
