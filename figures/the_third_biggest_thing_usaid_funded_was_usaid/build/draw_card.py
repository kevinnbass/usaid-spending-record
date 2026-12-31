"""Draws CARD.png and two previews: what USAID committed from 2001 to 2025 by the government's labels, largest first, with its own overhead marked."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, R = 3000, 3600, 90, 2910
PAPER, INK, SEC, MUTE, RUST, BAR = '#faf9f5', '#141413', '#4a4843', '#77736a', '#b8321a', '#c9c2b2'
SELF = 'Direct Administrative Costs'
PLAIN = {'Protection, Assistance and Solutions': 'Emergency relief', 'HIV/AIDS': 'HIV/AIDS', SELF: 'ITS OWN OVERHEAD', 'Macroeconomic Foundation for Growth': 'Economic support', 'Good Governance': 'Good governance',
         'Agriculture': 'Agriculture', 'Maternal and Child Health': 'Mothers’ and children’s health', 'Basic Education': 'Basic education', 'Infrastructure': 'Infrastructure', 'Family Planning and Reproductive Health': 'Family planning',
         'Malaria': 'Malaria', 'Water Supply and Sanitation': 'Clean water and sanitation'}
THREE = ('Maternal and Child Health', 'Basic Education', 'Water Supply and Sanitation')


def table():
    with (ROOT/'tables/labels.tsv').open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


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
        if size < 40:
            raise ValueError('too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')

    K = table()
    v = {r['label in the government file']: int(r['dollars']) for r in K}
    rank = {r['label in the government file']: int(r['rank']) for r in K}
    if rank[SELF] != 3 or [k for k in rank if rank[k] <= 11] != list(PLAIN)[:11]:
        raise ValueError('the ranks')
    t(L, 210, 'The third-biggest thing', 220, 640, serif=True, width=R-L)
    t(L, 430, 'USAID funded: USAID', 250, 640, RUST, serif=True, width=R-L)
    t(L, 540, f'What it committed from 2001 to 2025, by the government’s own {len(K)} labels, in billions of dollars', 62, 480, SEC, width=R-L)
    d.line((L, 590, R, 590), fill=INK, width=4)
    y, x0, top = 622, 1230, max(v.values())
    for k, lab in PLAIN.items():
        me = k == SELF
        if k == 'Water Supply and Sanitation':
            t(x0-34, y+34, '· · ·', 50, 700, MUTE, 'r')
            y += 50
        h = 170 if me else 104
        t(x0-34, y+h//2+24, f'{rank[k]}. {lab}', 82 if me else 60, 800 if me else 540, RUST if me else INK, 'r', width=x0-34-L)
        x1 = x0+round(v[k]/top*(R-x0-300))
        d.rectangle((x0, y, x1, y+h), fill=RUST if me else BAR)
        t(x1+26, y+h//2+(38 if me else 26), f'${v[k]/1e9:.0f}' if v[k] >= 9.95e9 else f'${v[k]/1e9:.1f}', 116 if me else 74, 780, RUST if me else INK)
        y += h+30
    y += 16
    d.line((L, y, R, y), fill=INK, width=4)
    s3 = sum(v[k] for k in THREE)
    t(L, y+100, 'More than these three put together', 84, 780)
    y += 140
    full = R-L-560
    for parts, tot, c in (((SELF,), v[SELF], RUST), (THREE, s3, '#5d5a52')):
        x = L
        for i, k in enumerate(parts):
            x1 = x+round(v[k]/v[SELF]*full)
            d.rectangle((x, y, x1-(8 if len(parts) > 1 else 0), y+124), fill=c)
            t(x+24, y+80, {'Maternal and Child Health': 'Mothers and children', 'Basic Education': 'Education', 'Water Supply and Sanitation': 'Water', SELF: 'Its own overhead'}[k], 58, 700, 'white', width=x1-x-40)
            x = x1
        t(x+26, y+92, f'${tot/1e9:.0f} billion', 92, 780, RUST if c == RUST else INK)
        y += 150
    y += 10
    d.line((L, y, R, y), fill=INK, width=4)
    for s, c in (('The label is “Direct Administrative Costs”: salaries, travel, rent. It also pays staff who oversee projects. Committed, not all paid.', SEC),
                 ('Some water and schooling, as in refugee camps, is filed under emergency relief.', SEC),
                 ('Source: ForeignAssistance.gov, the complete file of September 2, 2026, USAID as managing agency, budget years 2001 to 2025.', MUTE)):
        y += 70
        t(L, y, s, 52, 480, c, width=R-L)
    return im.crop((0, 0, W, y+56))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for name, p in pictures():
        p.save(ROOT/name)
        print(name, p.size)
