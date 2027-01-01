"""Draws CARD.png and three previews: the sermons counted, the page of the report, nine answers of the survey, and the later report."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, GREEN, SAND, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#2f6b4a', '#8a857a', '#ffe27a'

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

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    def crop(y):
        """a cut-out of page 28 over the whole width, from the first to the last word of the passage, the marked words on yellow"""
        x0, y0, x1 = 68, 524.9, 545
        with Image.open(ROOT/'build/crops/sermons.png') as c:
            c = c.convert('RGB')
        k = (RR-L)/(x1-x0)
        c = c.resize((RR-L, round(c.height*(RR-L)/c.width)), Image.Resampling.LANCZOS)
        on = Image.new('RGB', c.size, 'white')
        p = ImageDraw.Draw(on)
        for a, b, top in ((125.3, 464.1, 523.9), (480, 526.3, 559.7), (72, 331.1, 571.7)):
            p.rectangle(((a-x0-1.5)*k, max(0, top-y0+.6)*k, (b-x0+1.5)*k, (top-y0+12.2)*k), fill=MARK)
        c = ImageChops.multiply(c, on)
        r, b = c.width-1, c.height-1
        ax, ay, bx, by = round((122.4-x0)*k), round((536.4-y0)*k), round((333.2-x0)*k), round((571.9-y0)*k)
        edge = [(ax, 0), (r, 0), (r, by), (bx, by), (bx, b), (0, b), (0, ay), (ax, ay)]
        shape = Image.new('L', c.size, 0)
        ImageDraw.Draw(shape).polygon(edge, fill=255)
        im.paste(c, (L, int(y)), shape)
        d.line([(L+a, int(y)+z) for a, z in edge+edge[:2]], fill='#bdb6a6', width=4)
        return y+c.height

    def crop4(y):
        """a cut-out of page 4 of the later report, the marked words on yellow; the page has two columns, this is the left one"""
        x0, y0, wide = 64, 377.5, 1800
        with Image.open(ROOT/'build/crops/track.png') as c:
            c = c.convert('RGB')
        k = wide/285
        c = c.resize((wide, round(c.height*wide/c.width)), Image.Resampling.LANCZOS)
        on = Image.new('RGB', c.size, 'white')
        p = ImageDraw.Draw(on)
        for a, b, top in ((133.3, 345.1, 408.3), (84.1, 345.1, 423.3), (84.1, 133.2, 438.3)):
            p.rectangle(((a-x0-2)*k, (top-y0+.8)*k, (b-x0+2)*k, (top-y0+14.4)*k), fill=MARK)
        im.paste(ImageChops.multiply(c, on), (L, int(y)))
        d.rectangle((L, int(y), L+wide, int(y)+c.height), outline='#bdb6a6', width=4)
        return y+c.height

    C, A, B = table('the_sermons_counted'), table('what_people_had_heard_and_seen'), table('modern_birth_control')[1]
    OFF, ON = 'without the full program, percent as printed', 'with the full program, percent as printed'
    need(C[0]['sermons'] == '214' and sum(int(r['percent as printed']) for r in C[:3]) == 100 and len(A) == 13, 'the tables')

    t(L, 226, 'A USAID-funded project counted 214', 200, 600, serif=True, width=RR-L)
    t(L, 424, 'church sermons on family planning in Congo', 200, 600, RUST, serif=True, width=RR-L)
    t(L, 540, 'Counted by the local church network in eight churches in Kinshasa over 18 months.', 84, 560, INK, width=RR-L)
    rule(590)

    # 1, one bar: what the counted sermons were about
    y = 706
    t(L, y, '1  More than half of the counted sermons were on family planning', 100, 760, width=RR-L)
    x, y = L, y+40
    p = [r['percent as printed'] for r in C[:3]]
    for v, c, f, s in zip(p, (RUST, '#cfc8b8', '#e4dfd2'), (PAPER, INK, INK), (f"{C[0]['sermons']} on family planning ({p[0]}%)", f'equality, relationships ({p[1]}%)', f'violence ({p[2]}%)')):
        w = (RR-L)*int(v)/100
        d.rectangle((x, y, x+w-6, y+150), fill=c)
        if w < 400:  # the narrow part has its words in two lines
            for j, z in enumerate(s.split()):
                t(x+w/2, y+68+j*58, z, 60, 660, f, a='m')
        else:
            t(x+30, y+103, s, 88, 700, f, width=w-54)
        x += w
    y += 190
    rule(y)

    # 2, the page itself
    y += 112
    t(L, y, '2  When sermon numbers looked low, staff met with church leaders', 100, 760, width=RR-L)
    y = crop(y+40)
    t(RR, y-18, 'Page 28. ECC is the church network.', 76, 560, SEC, a='r')
    y += 40
    rule(y)

    # 3, the nine answers on sermons and group activities
    y += 112
    t(L, y, '3  With the full program or not, 65% had heard a family planning sermon', 100, 760, width=RR-L)
    y += 98
    for x, c, s in ((L, RUST, 'Eight churches with the full program, 407 people'), (L+1960, SAND, 'Nine without it, 384 people')):
        d.rectangle((x, y-56, x+62, y+6), fill=c)
        t(x+86, y, s, 76, 620)
    X0, unit = 1900, 1500/100
    heads = {'sermon': 'Heard a sermon in the last 3 months', 'activity': 'Seen or joined in the last 2 years'}
    y += 22
    last = ''
    for i, r in enumerate(r for r in A if r['kind'].split()[0] in heads):
        k = r['kind'].split()[0]
        if k != last:
            y += 14 if last else 0
            t(L, y+80, heads[k], 78, 760, RUST if k == 'sermon' else INK)
            y += 104
            last = k
        big = i == 0
        h = 70 if big else 52
        if big:
            d.rectangle((L-30, y-8, RR+30, y+2*h+14), fill=MARK)
        t(L, y+h+28, r['in plain words'], 80, 720 if big else 540, INK, width=X0-L-40)
        for j, (col, c) in enumerate(((ON, RUST), (OFF, SAND))):
            v = float(r[col])
            top = y+j*(h+4)
            d.rectangle((X0, top, X0+v*unit, top+h), fill=c)
            t(X0+v*unit+20, top+h-(9 if big else 6), f'{v:.1f}%', 74 if big else 56, 780 if big else 680, c if c == RUST else SEC)
        y += 2*h+(30 if big else 22)
    y = para(L, y+72, 'Many people changed churches, so both groups may have heard the message.', 78, RR-L, 640, INK, 1.2, serif=False)-52
    rule(y)

    # 4, the later report
    y += 112
    t(L, y, '4  A later report wanted the content of the sermons tracked, too', 100, 760, width=RR-L)
    top = y+40
    y = crop4(top)-6
    e = para(L+1870, top+92, 'Written for the expansion of the project, January 2022, page 4.', 78, 1520, 600, SEC, 1.26, serif=False)
    para(L+1870, e+22, 'It is a recommendation. No report here says that it was done.', 78, 1520, 600, SEC, 1.26, serif=False)
    y += 30
    rule(y)
    y = para(L, y+84, f"The report names no quota and no pay per sermon. Modern birth control was more common with the full program, {float(B[ON]):.0f}% against {float(B[OFF]):.0f}%, and the researchers call the program effective on birth control.", 74, RR-L, 560, SEC, 1.24, serif=False)
    y = para(L, y-2, 'Sources: Georgetown University and Tearfund, three project reports, 2020 to 2022. The yellow is mine.', 62, RR-L, 500, MUTE, 1.25, serif=False)
    return im.crop((0, 0, W, int(y+6)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
