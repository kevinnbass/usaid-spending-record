"""draw_card.py OUT.png : the card from tables/ethiopia_by_year.tsv and the cut of the hearing's page."""
import csv, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
W, L, R = 3000, 110, 2890
PAPER, INK, SEC, RULE, RUST, YELLOW, GRAY = '#faf9f5', '#141413', '#4a4843', '#cfc9bb', '#9a3e20', '#ffe27a', '#c4beb0'
X, Y = 143, 412.0                                   # upper left corner of the cut on the printed page, in points
MARKS = ((395.0, 411.0, 466.0, 419.9), (146.0, 418.9, 188.0, 427.8), (383.0, 426.8, 466.5, 435.7))


@lru_cache(None)
def font(n, w, serif=False):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def main(out):
    rows = list(csv.DictReader((HERE.parent/'tables'/'ethiopia_by_year.tsv').open(encoding='utf-8'), delimiter='\t'))
    V = [(int(r['year']), float(r['usaid_committed_million_2024_dollars_budget_year'])) for r in rows]
    cut = Image.open(HERE.parent/'crops'/'hearing_2015_page_20.png').convert('RGB')
    k = 400/72
    for a, b, c, d in MARKS:
        box = tuple(round(v*k) for v in (a-X, b-Y, c-X, d-Y))
        box = (max(0, box[0]), max(0, box[1]), min(cut.width, box[2]), min(cut.height, box[3]))
        part = cut.crop(box)
        cut.paste(ImageChops.multiply(part, Image.new('RGB', part.size, YELLOW)), box)
    q = (R-L-80)/cut.width
    cut = cut.resize((round(cut.width*q), round(cut.height*q)), Image.Resampling.LANCZOS)
    base, full = 2100, 1130
    top = base+230
    H = top+cut.height+80+5*64+90
    im = Image.new('RGB', (W, H), PAPER)
    g = ImageDraw.Draw(im)
    f = font(178, 650, True)
    g.text((L, 230), 'USAID\u2019s money for Ethiopia grew', font=f, fill=INK, anchor='ls')
    a = 'between '
    g.text((L, 430), a, font=f, fill=INK, anchor='ls')
    g.text((L+f.getlength(a), 430), 'two food thefts', font=f, fill=RUST, anchor='ls')
    g.text((L, 552), 'What USAID committed for Ethiopia each budget year, in millions of 2024 dollars', font=font(68, 520), fill=SEC, anchor='ls')
    n = len(V)
    step = (R-L)/n
    top_of = {}
    for i, (y, v) in enumerate(V):
        x0, x1 = L+i*step+14, L+(i+1)*step-14
        t = base-full*v/max(z for _, z in V)
        c = RUST if y in (2015, 2023) else GRAY
        g.rectangle((x0, t, x1, base), fill=c)
        top_of[y] = ((x0+x1)/2, t)
        g.text(((x0+x1)/2, t-22), f'{v:,.0f}', font=font(82, 680), fill=RUST if c == RUST else INK, anchor='ms')
        g.text(((x0+x1)/2, base+84), str(y), font=font(74, 600), fill=RUST if c == RUST else SEC, anchor='ms')
    g.line((L, base, R, base), fill=INK, width=4)
    x, t = top_of[2015]
    g.line((x, 830, x, t-125), fill=RUST, width=7)
    for j, s in enumerate(('July 2015: \u201ctheft on', 'an industrial scale\u201d')):
        g.text((L, 700+j*98), s, font=font(88, 680), fill=RUST, anchor='ls')
    x, t = top_of[2023]
    g.line((x, 830, x, t-125), fill=RUST, width=7)
    for j, s in enumerate(('June to December 2023:', 'food aid stopped')):
        g.text((R, 700+j*98), s, font=font(88, 680), fill=RUST, anchor='rs')
    g.rectangle((L, top, R, top+cut.height+80), fill='#ffffff', outline=RULE, width=4)
    im.paste(cut, (L+40, top+40))
    y = top+cut.height+80+26
    for s in ('Above: USAID\u2019s inspector to a House subcommittee, July 9, 2015. The printed answers name the country, Ethiopia.',
              'The yellow is ours. Bars: all USAID aid, not only food. Budget years end on September 30.',
              'Inflation is taken out with the GDP price index of the White House budget office (Table 10.1).',
              'Drought in 2016 and 2017 and war in the north from 2020 to 2022 drove the need.',
              'Sources: ForeignAssistance.gov; Serial No. 114-21, page 20; CRS, R47898; Senate hearing, July 18, 2017.'):
        y += 64
        g.text((L, y), s, font=font(48, 500), fill=SEC, anchor='ls')
    im.save(out)
    print(im.size, round(H/W, 3))


if __name__ == '__main__':
    main(sys.argv[1])
