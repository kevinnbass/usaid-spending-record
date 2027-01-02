"""Draws CARD.png and the previews: the plan's own sentence cut out of the journal page, the planned number beside the counted ones, and the WHO's sentence on what was left."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, R = 3600, 4320, 120, 3480
PAPER, INK, SEC, MUTE, EDGE, RUST, MARK = '#faf9f5', '#141413', '#3f3d38', '#5f5b52', '#a39c8d', '#b23a14', '#ffe27a'
# what is marked, and what is covered in white because it belongs to the sentence before or after: left, top, right, bottom in points of the PDF page, from the page's own word positions
PLAN = dict(box=(312, 368.2, 557.3, 420.6), marks=[(409.0, 378.4, 554.9, 388.2), (314.6, 388.9, 408.3, 398.7), (449.0, 399.3, 554.9, 409.1), (314.6, 409.9, 363.9, 419.7)], white=[(385.2, 409.6, 557.3, 420.6)])
KITS = dict(box=(52.8, 251.4, 559.2, 299), marks=[(340.3, 251.9, 463.6, 265.9), (524.5, 267.5, 558.4, 281.5), (54.0, 283.1, 156.9, 297.1)], white=[(52.8, 251.4, 238, 266.4)])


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


def passage(name, spec, width):
    """the crop with the key words marked and the neighboring sentences covered; the yellow lies under the letters"""
    p = Image.open(ROOT/'build/crops'/(name+'.png')).convert('RGB')
    x0, y0, x1, y1 = spec['box']
    k = p.width/(x1-x0)
    w = ImageDraw.Draw(p)
    for a, b, c, e in spec['white']:
        w.rectangle([round(v) for v in ((a-x0)*k, (b-y0)*k, (c-x0)*k, (e-y0)*k)], fill='#ffffff')
    y = Image.new('RGB', p.size, '#ffffff')
    d = ImageDraw.Draw(y)
    for a, b, c, e in spec['marks']:
        d.rectangle([round(v) for v in ((a-x0)*k, (b-y0)*k, (c-x0)*k, (e-y0)*k)], fill=MARK)
    p = ImageChops.multiply(p, y)
    return p.resize((width, round(p.height*width/p.width)), Image.Resampling.LANCZOS)


def draw():
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)

    def t(x, y, s, size, w=550, c=INK, a='l', serif=False, width=None):
        if width:
            need(d.textlength(s, font=font(size, w, serif)) <= width, 'too wide: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=480, c=INK, lh=1.3):
        f, line, lines = font(size, w), '', []
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                lines.append(line)
                line = z
            else:
                line = (line+' '+z).strip()
        for line in lines+[line]:
            d.text((x, y), line, fill=c, font=f, anchor='ls')
            y += size*lh
        return y

    def framed(y, name, spec, pad=44):
        p = passage(name, spec, R-L-2*pad)
        d.rectangle((L, y, R, y+p.height+2*pad), fill='#ffffff', outline=EDGE, width=5)
        im.paste(p, (L+pad, y+pad))
        return y+p.height+2*pad

    N = {r['what']: int(r['number']) for r in table('the_plan_and_the_counts')}
    plan, y11, y3, prog = N['the plan, by the end of 2011'], N['counted in all of 2011'], N['counted in 2010, 2011 and 2012 together'], N['the program itself, from 2010 to March 30, 2012']
    ages = {r['age']: int(r['circumcisions in Swaziland in 2012']) for r in table('ages_in_2012')}
    boys, all12 = ages['10-14'], sum(ages.values())
    need(boys == max(ages.values()), 'the biggest age group')

    t(L, 270, 'The plan: circumcise 80%', 236, 600, serif=True, width=R-L)
    a = t(L, 520, 'of a country’s men ', 236, 600, serif=True)
    t(L+a, 520, 'in a year', 236, 600, RUST, serif=True, width=R-L-a)
    t(L, 672, 'Swaziland, a program backed with American money under the Obama administration', 76, 520, SEC, width=R-L)

    t(L, 860, 'What the plan said', 80, 760)
    y = framed(900, 'plan', PLAN)
    t(L, y+72, 'VMMC is voluntary medical male circumcision. PLOS Medicine, Nov. 29, 2011, page 2.', 56, 480, MUTE, width=R-L)

    y += 210
    t(L, y, 'The plan and the count', 80, 760)
    y += 285
    cols = ((L, f'{plan:,}', INK, 'about this many men', 'were wanted in one year'), (1400, f'{y11:,}', RUST, 'circumcisions in the', 'whole country in 2011'), (2500, f'{y3:,}', RUST, 'in 2010, 2011 and 2012', 'together'))
    for x, n, c, one, two in cols:
        t(x, y, n, 270, 620, c, serif=True)
        t(x, y+116, one, 72, 600)
        t(x, y+202, two, 72, 600)

    y += 372
    t(L, y, 'What was left over', 80, 760)
    y = framed(y+40, 'kits', KITS)
    t(L, y+72, 'MC kits are circumcision kits. World Health Organization, report on 2012, page 16.', 56, 480, MUTE, width=R-L)
    y = para(L, y+190, f'The counts are the WHO’s and take in all ages. The campaign alone did about {prog:,} in all, a 2013 press report says. Swaziland’s government asked for the campaign, and the U.S. embassy said it was no failure. In 2012, when the national target was ages 10 to 24, boys from 10 to 14 were the biggest age group, {boys:,} of {all12:,}. Trials found that circumcision cuts a man’s risk of getting HIV from a woman by about 60%.', 58, R-L, 500, SEC)
    y = para(L, y+16, 'The yellow is ours. Also: USAspending; PBS NewsHour and GlobalPost, July 5, 2012; IRIN in the Mail & Guardian, May 15, 2013.', 48, R-L, 460, MUTE)
    return im.crop((0, 0, W, int(y+30)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
