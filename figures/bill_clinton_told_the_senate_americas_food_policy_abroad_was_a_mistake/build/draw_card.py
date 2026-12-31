"""Draws CARD.png: a column for every year since 1985, as high as the tons from abroad in every 100 tons of rice eaten in Haiti.
The column of 2010 is rust: there stands what Clinton told the Senate. Heights and the quotation come from tables/ (or from the same files beside this one).
python3 -IB draw_card.py [folder for the picture and its previews]"""
import csv
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, L, R = 3000, 3400, 130, 2870
PAPER, INK, SEC, MUTED, RUST, SAND = '#faf9f5', '#141413', '#4a4843', '#77736a', '#9a3e20', '#c9c1b3'
BASE, UNIT, GAP = 2850, 14, 8               # ground of the columns, height of one ton, white between two columns
TITLE = ('Bill Clinton told the Senate', 'America’s food policy abroad', 'was a mistake.')
UNDER = 'Of every 100 tons of rice eaten in Haiti, this many came from abroad'
SAID = 'It was a mistake.'
LIMIT = 'From abroad means every country. Haiti opened its market in 1986, before Clinton.'
FOOT = 'From 2008 on, a year ends in June. Sources: USDA database, file of December 10, 2026; Senate hearing, March 10, 2010.'


def table(name):
    p = next(q for q in (HERE/(name+'.tsv'), HERE.parent/'tables'/(name+'.tsv')) if q.is_file())
    with p.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def font(n, w, serif=False):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def draw():
    share = {int(r['year on the card']): int(r['from abroad for every 100 tons eaten']) for r in table('rice_by_year')}
    share = {y: v for y, v in share.items() if 1985 <= y <= 2025}
    if len(share) != 41 or [share[y] for y in (1985, 1994, 1995, 2010, 2025)] != [6, 64, 84, 80, 87]:
        raise ValueError('the shares')
    if not next(r for r in table('the_sentences') if r['key'] == 'mistake')['its words'].startswith(SAID):
        raise ValueError('the quotation')
    im = Image.new('RGB', (W, H), PAPER)
    g = ImageDraw.Draw(im)
    boxes = []

    def text(x, y, s, n, w=450, c=INK, serif=False, right=False):
        f = font(n, w, serif)
        t = Image.new('L', (3400, 500))                       # the ink, not the box, stands on the edge
        ImageDraw.Draw(t).text((100, 300), s, font=f, anchor='ls', fill=255)
        ink = t.point(lambda v: 255*(v > 100)).getbbox()
        x -= ink[2 if right else 0]-100
        b = (x+ink[0]-100, y+ink[1]-300, x+ink[2]-100, y+ink[3]-300)
        if n < 44 or b[0] < L-2 or b[2] > R+4 or b[3] > H-60:
            raise ValueError(f'out of bounds: {s} {b}')
        if any(b[2] > o[0] and b[0] < o[2] and b[3] > o[1] and b[1] < o[3] for o in boxes):
            raise ValueError('overlap: '+s)
        boxes.append(b)
        g.text((x, y), s, font=f, anchor='ls', fill=c)

    left = lambda year: L+round((year-1985)*(R-L+GAP)/41)
    edge = lambda year: left(year+1)-GAP                      # right side of a column
    top = lambda year: BASE-share[year]*UNIT
    for y in share:
        g.rectangle((left(y), top(y), edge(y)-1, BASE-1), fill=RUST if y == 2010 else SAND)
        boxes.append((left(y), top(y), edge(y), BASE))

    def line(year, y0, y1, c=INK):
        x = (left(year)+edge(year))//2
        g.rectangle((x-2, y0, x+2, y1), fill=c)

    for i, s in enumerate(TITLE):
        text(L, 290+i*225, s, 207, 640, RUST if i == 2 else INK, True)
    text(L, 890, UNDER, 76, 450, SEC)

    # what he said, over the one rust column
    text(left(2010), 1210, '“'+SAID+'”', 128, 640, RUST, True)
    text(left(2010), 1300, 'Clinton, March 2010', 62, 450, SEC)
    line(2010, 1345, top(2010)-150)
    text(edge(2010), top(2010)-30, str(share[2010]), 132, 640, RUST, True, right=True)

    # the first and the last year
    text(left(1985), top(1985)-24, str(share[1985]), 100, 640, INK, True)
    text(R, 1500, str(share[2025]), 132, 640, INK, True, right=True)
    line(2025, 1530, top(2025)-14)

    # the market opens, the tariff falls
    for i, s in enumerate(('1986', 'Haiti opens', 'its market')):
        text(left(1986), 1700+i*70, s, 57, 450 if i else 680, SEC if i else INK)
    line(1986, 1870, top(1986)-14)
    x = (left(1994)+edge(1994))//2-22
    text(x, 1700, '1994', 57, 680, right=True)
    text(x, 1800, str(share[1994]), 100, 640, INK, True, right=True)
    line(1994, 1658, top(1994)-14)
    for i, s in enumerate(('1995', 'Haiti cuts its', 'tariff to 3 percent')):
        text(left(1995), 1370+i*70, s, 57, 450 if i else 680, SEC if i else INK)
    text(left(1995), top(1995)-24, str(share[1995]), 100, 640, INK, True)

    g.rectangle((L, BASE, R, BASE+7), fill=INK)
    for y in (1985, 2010, 2025):
        text(R if y == 2025 else left(y), BASE+84, str(y), 54, 680 if y == 2010 else 500, INK if y == 2010 else SEC, right=y == 2025)
    text(L, H-215, LIMIT, 66, 500, INK)
    text(L, H-110, FOOT, 46, 450, MUTED)
    return im


def pictures():
    """the card and its previews, as build/count.py asks for them"""
    im = draw()
    yield 'CARD.png', im
    for w in (390, 430, 1000):
        yield f'preview{w}.png', im.resize((w, round(im.height*w/im.width)), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    to = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    for n, p in pictures():
        p.save(to/n, optimize=True)
