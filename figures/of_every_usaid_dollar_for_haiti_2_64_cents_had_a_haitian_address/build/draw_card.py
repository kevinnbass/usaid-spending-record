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

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    def bar(x0, y0, x1, y1, kind):
        """rust: an address in Haiti; hatched: nobody named; sand: an address elsewhere"""
        if x1-x0 < 1:
            return
        x0, y0, x1, y1 = (round(v) for v in (x0, y0, x1, y1))
        if kind != 'hatch':
            d.rectangle((x0, y0, x1, y1), fill=kind)
            return
        p = Image.new('RGB', (x1-x0+1, y1-y0+1), '#ebe6da')
        q = ImageDraw.Draw(p)
        for i in range(-p.height, p.width, 26):
            q.line((i, p.height, i+p.height, 0), fill='#8f897c', width=7)
        im.paste(p, (x0, y0))

    A = {(r['budget years'], r['address of the recipient']): r for r in table('by_address')}
    K, Y = table('ranking'), table('haiti_by_year')
    c = 'cents of each dollar'
    ten, five, last = (float(A[p, 'Haiti'][c]) for p in ('2010 to 2019', '2010 to 2014', '2015 to 2019'))
    need(sum(float(r['dollars']) >= 5e7 for r in K) == len(K) == 14, 'the list')

    t(L, 236, 'Of every USAID dollar for Haiti,', 224, 600, serif=True, width=RR-L)
    t(L, 474, f'{ten:.2f} cents had a Haitian address.', 224, 600, RUST, serif=True, width=RR-L)
    y = para(L, 596, f"${float(A['2010 to 2019', 'all']['dollars'])/1e9:.1f} billion that USAID committed to work in Haiti in the budget years 2010 to 2019, by the address of whoever got the award. It was {five:.1f} cents in the first five years and {last:.1f} cents in the last five.", 74, RR-L, 520, SEC, 1.25, serif=False)
    rule(y-22)

    y += 90
    t(L, y, 'Eight named recipients each had more than all Haitian addresses together', 100, 780, width=RR-L)
    t(L, y+88, 'Everybody with $50 million or more, ten years, in millions of dollars', 66, 500, SEC)
    y += 118
    x0, top, step, thick = 1390, float(K[0]['dollars']), 90, 72
    above = [r for r in K if 'Haiti' not in r['recipient'] and r['recipient'] != 'No name given' and float(r['dollars']) > float(next(h for h in K if 'in Haiti' in h['recipient'])['dollars'])]
    need(len(above) == 8, 'eight')
    for r in K:
        v = float(r['dollars'])
        haiti, none = 'in Haiti' in r['recipient'], r['recipient'] == 'No name given'
        col = RUST if haiti else 'hatch' if none else SAND
        name = f"All {r['name in the government file'].split()[0]} names in Haiti together" if haiti else 'No name in the receiver field' if none else {'International Organization for Migration': 'Int. Organization for Migration'}.get(r['recipient'], r['recipient'])
        if haiti:
            d.rectangle((L-40, y-8, RR+40, y+thick+8), fill='#f6e3d9')
        t(x0-36, y+58, name, 68, 800 if haiti else 600, RUST if haiti else INK, a='r')
        w = (RR-x0-560)*v/top
        bar(x0, y, x0+w, y+thick, col)
        n = t(x0+w+26, y+62, f'{v/1e6:.0f}', 74, 800, RUST if haiti else INK)
        town = {'No name given': '', 'Everybody with an address in Haiti': ''}.get(r['recipient'], r['address'].split(';')[0].split(',')[0])
        town = {'International Organization for Migration': 'Washington, New York', 'Management Sciences for Health': 'Cambridge and Medford, Mass.', 'World Vision': 'Washington State', 'Research Triangle Institute': 'North Carolina', 'Family Health International': 'North Carolina', 'Silver Spring': '', 'Caris Foundation': 'Texas'}.get(r['recipient'], town)
        if town:
            t(x0+w+26+n+30, y+58, town, 56, 480, MUTE)
        y += step
    y += 16
    rule(y)

    first = Y[0]
    amount = lambda v: f'${v:,.0f}' if v < 1e6 else f'${v/1e6:.1f} million'
    need(first['budget year'] == '2010' and len(Y) == 10, 'the years')
    t(L, y+112, f"In the budget year of the earthquake, it was {amount(float(first['address in Haiti, dollars']))} of ${float(first['dollars'])/1e6:.0f} million", 100, 780, width=RR-L)
    t(L, y+196, f"Committed by budget year. Earthquake: Jan. 12, 2010. In 2010, {float(first['no name given, cents of each dollar']):.0f} cents of each dollar had no name in the receiver field.", 66, 500, SEC, width=RR-L)
    ky = y+284
    x = L
    for kind, words in ((RUST, 'address in Haiti'), ('hatch', 'no name in the receiver field'), (SAND, 'named, address elsewhere')):
        bar(x, ky-50, x+64, ky+8, kind)
        x += 64+22
        x += t(x, ky, words, 64, 520, SEC)+80
    t(RR, ky, 'address in Haiti', 64, 700, RUST, a='r')
    y = ky+36
    bx, bw, most = 330, 2100, max(float(r['dollars']) for r in Y)
    for r in Y:
        whole, own, none = (float(r[k]) for k in ('dollars', 'address in Haiti, dollars', 'no name given, dollars'))
        hot = r is first
        if hot:
            d.rectangle((L-40, y-4, RR+40, y+58), fill='#f6e3d9')
        t(bx-36, y+47, r['budget year'], 60, 800 if hot else 600, RUST if hot else INK, a='r')
        k = bw/most
        bar(bx, y, bx+k*whole, y+54, SAND)
        bar(bx, y, bx+k*own, y+54, RUST)
        bar(bx+k*own, y, bx+k*(own+max(none, 0)), y+54, 'hatch')
        t(bx+k*whole+26, y+47, f'${whole/1e6:.0f} million', 60, 700)
        t(RR, y+47, amount(own), 60, 800, RUST, a='r')
        y += 64
    y += 14
    rule(y)

    t(L, y+112, 'An order without a name was for Chemonics: $41 million in 2011', 100, 780, width=RR-L)
    y += 192
    o = [r['words'] for r in table('passages') if r['saved file'] == 'award.json']
    need(sum(float(r['dollars']) for r in table('the_order') if r['country of the work in the file'] == 'Haiti') == 41e6, 'the order')
    order = sum(float(r['dollars']) for r in table('the_order'))
    t(RR, y, f'The whole order: ${order/1e6:.1f} million', 66, 520, SEC, a='r')
    n = t(L, y, 'Recipient: ', 66, 520, SEC)
    n += t(L+n, y, o[0], 66, 720)
    y += 80
    n = t(L, y, 'Description: ', 66, 520, SEC)
    part = 'WITH CHEMONICS TO SUPPORT THE HAITI RECOVERY INITIATIVE II.'
    need(o[2].endswith(part), 'the description')
    t(L+n, y, '“... '+part+'”', 66, 720, width=RR-L-n)
    y += 80
    t(L, y, 'USAID’s inspector general, who checked 22 of its 141 projects, on the Haitian town of Limonade:', 66, 520, SEC)
    with Image.open(ROOT/'build/crops/seedlings.png') as q:
        q = q.convert('RGB')
        im.paste(q, ((W-q.width)//2, int(y+34)))
        d.rectangle(((W-q.width)//2-2, y+32, (W+q.width)//2+2, y+36+q.height), outline='#cfc8b8', width=3)
        y += 34+q.height
    y += 36
    rule(y)
    y = para(L, y+76, 'An address never says where the money was spent: these groups can hire and buy in Haiti, and across all awards, recipients reported passing on up to $80 million to Haitian addresses. This program helped move about 1,250 families out of two camps. Committed money, less what was taken back, without loan guarantees.', 64, RR-L, 500, SEC, 1.22, serif=False)
    y = para(L, y+4, 'Sources: USAspending.gov; USAID Office of Inspector General, Sept. 26, 2012, page 6. Jake Johnston wrote about this money first, in The Nation, Jan. 21, 2015.', 62, RR-L, 480, MUTE, 1.22, serif=False)
    return im.crop((0, 0, W, int(y-10)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
