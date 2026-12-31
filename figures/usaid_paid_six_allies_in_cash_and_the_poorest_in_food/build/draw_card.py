"""draw_card.py OUT.png : two bars of equal length, cash and food, drawn from tables/cash_and_food_by_country_and_year.tsv. The same tables always give the same picture."""
import csv, sys
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
W, L, R = 3000, 110, 2890
PAPER, INK, SEC, RUST = '#faf9f5', '#141413', '#4a4843', '#9a3e20'
ALLY = ['#5d5a52', '#7b776d', '#96917f', '#ada898', '#c0bbad', '#cfcabd']
REST = '#e2ded3'
SIX = ['Jordan', 'Israel', 'Pakistan', 'Egypt', 'Turkey', 'Tunisia']


def font(n, w, serif=False):
    f = ImageFont.truetype(str(HERE/'fonts'/('newsreader.woff2' if serif else 'inter.woff2')), n)
    f.set_variation_by_axes([w, 48] if serif else [24, w])
    return f


def sums():
    cash, food, poor = defaultdict(int), 0, [0, 0]
    with (HERE.parent/'tables'/'cash_and_food_by_country_and_year.tsv').open(encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
            if r['a_country'] != 'yes':
                continue
            c, g, p = int(r['budget_support_usd']), int(r['food_title_ii_usd']), r['among_20_poorest_that_year'] == 'yes'
            cash[r['country']] += c
            food += g
            poor[0] += c*p
            poor[1] += g*p
    return cash, food, poor


def main(out):
    cash, food, poor = sums()
    total = sum(cash.values())
    im = Image.new('RGB', (W, 2700), PAPER)
    g = ImageDraw.Draw(im)
    T = lambda x, y, s, f, c=INK, a='ls': g.text((x, y), s, font=f, fill=c, anchor=a)
    t = font(196, 650, True)
    T(L, 250, 'Six allies got 99% of', t)
    T(L, 456, 'USAID\u2019s \u201cbudget support\u201d.', t)
    T(L, 662, 'The poorest got food.', t, RUST)
    T(L, 790, 'What USAID paid out, budget years 2001 to 2024', font(68, 520), SEC)
    head, name, num, H = font(92, 700), font(70, 620), font(96, 650, True), 330
    # cash
    y = 1010
    T(L, y, 'CASH', head)
    T(L+g.textlength('CASH', head)+34, y, f'${total/1e9:.1f} billion labeled "Budget support"', font(72, 520), SEC)
    y += 50
    k = (R-L)/total
    x = L
    x1 = x+poor[0]*k
    g.rectangle((x, y, x1, y+H), fill=RUST)
    x = x1
    for n, c in zip(SIX, ALLY):
        x1 = x+cash[n]*k
        g.rectangle((x+8, y, x1, y+H), fill=c)
        if n in SIX[:4]:
            col = 'white' if n in SIX[:2] else INK
            T((x+8+x1)/2, y+H/2-14, n, name if n == 'Jordan' or g.textlength(n, name) < x1-x-24 else font(58, 620), col, 'ms')
            T((x+8+x1)/2, y+H/2+92, f'${cash[n]/1e9:.1f}'+(' billion' if n == 'Jordan' else ''), num, col, 'ms')
        x = x1
    g.rectangle((x+8, y, R, y+H), fill=REST)
    lab = y+H+100
    T(L, lab, f'The 20 poorest countries: {poor[0]/total:.1%}'.replace('0.8%', 'under 1%'), font(78, 700), RUST)
    T(R, lab, 'Turkey, Tunisia, others', font(64, 560), SEC, 'rs')
    # food
    y = lab+240
    T(L, y, 'FOOD', head)
    T(L+g.textlength('FOOD', head)+34, y, f'${food/1e9:.1f} billion in food aid', font(72, 520), SEC)
    y += 50
    x1 = L+(R-L)*poor[1]/food
    g.rectangle((L, y, x1, y+H), fill=RUST)
    g.rectangle((x1+8, y, R, y+H), fill=REST)
    T((L+x1)/2, y+H/2-14, 'The 20 poorest countries', name, 'white', 'ms')
    T((L+x1)/2, y+H/2+92, f'{poor[1]/food:.0%}', num, 'white', 'ms')
    T((x1+R)/2, y+H/2-14, 'All other countries', name, INK, 'ms')
    T((x1+R)/2, y+H/2+92, f'{1-poor[1]/food:.0%}', num, INK, 'ms')
    y += H+120
    small = font(50, 500)
    for s in ('Per person, the poorest countries got more American aid than the others. This is about the kind of aid.',
              'Under other labels: $25 billion for Ukraine through the World Bank, $1.4 billion for an Afghan trust fund.',
              'Food: Title II. The 20 poorest of each year by income per person. Allies: the State Department\u2019s list of 2025.',
              'Of the cash bar, 86% is named “Cash Transfer”. Dollars of each year. Source: ForeignAssistance.gov.'):
        T(L, y, s, small, SEC)
        y += 68
    im = im.crop((0, 0, W, y+10))
    p = Path(out)
    im.save(p)
    for w in (390, 1000):
        im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(p.with_name(f'{p.stem}_{w}.png'))
    print('ok', im.size)


if __name__ == '__main__':
    main(sys.argv[1])
