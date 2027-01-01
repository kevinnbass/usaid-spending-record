"""Draws CARD__v2.png from tables/by_year.tsv and tables/by_month_and_year.tsv. Every number on it is counted here.

    python3 -IB build/card_v2/draw.py OUT.png    write the card to OUT.png
    python3 -IB build/card_v2/draw.py --check    compare the numbers, the words and the picture with this folder
    python3 -IB build/card_v2/draw.py --alt      print the card in words
"""
import csv
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
PAPER, INK, INK2, MUTED, LINE, ACCENT, ACCENT_TEXT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20'
WIDTH, LEFT, INNER = 2000, 90, 1820
BAR, STEP = 44, 16


def table(name):
    with open(ROOT / 'tables' / name, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def need(good, what):
    if not good:
        raise SystemExit('card v2: FAIL ' + what)


SEPT = {int(r['fiscal_year']): int(r['committed_in_september']) for r in table('by_year.tsv')}
MONTH = {(int(r['fiscal_year']), r['month']): int(r['committed']) for r in table('by_month_and_year.tsv')}
YEARS = list(range(2011, 2025))
JULY = MONTH[2024, 'July']
OTHERS = [v for (y, m), v in MONTH.items() if y == 2024 and m not in ('July', 'September', 'no date')]
MEAN = sum(OTHERS) / len(OTHERS)
need(all(SEPT[y] > 3e9 for y in YEARS) and min(SEPT[y] for y in YEARS) < 4e9, 'over $3 billion every September')
need(all(SEPT[y] > 3e9 for y in range(2006, 2011)), '2006 to 2010')
need([m for (y, m), v in MONTH.items() if y == 2022 and v > SEPT[2022]] == ['July', 'August'], 'July and August 2022')
need(SEPT[2025] < 0, 'September 2025')
need(len(OTHERS) == 10 and MONTH[2024, 'no date'] == 0, 'the other ten months of 2024')
need(all(abs(MONTH[y, 'September'] - SEPT[y]) <= 4 for y in YEARS), 'the two tables against each other')

billion = lambda v: f'${v / 1e9:.1f} billion'
million = lambda v: f'${v / 1e6:,.1f} million'
TOP = f'USAID committed over $3 billion every September, {len(YEARS)} years running'
BELOW = f'Committed in September alone, by fiscal year. In 2024 July had {billion(JULY)}, the other ten months averaged {billion(MEAN)}.'
FOOT = '2006 to 2010 were over $3 billion too. In 2022 July and August had more. September 2025 was below zero. Source: ForeignAssistance.gov, dollars of each year.'


def font(name, size, *axes):
    f = ImageFont.truetype(str(ROOT / 'build/fonts' / name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400):
    return font('inter.woff2', size, min(32, max(14, size)), weight)


def wrap(text, f, width):
    out, line = [], ''
    for word in text.split():
        longer = (line + ' ' + word).strip()
        if f.getlength(longer) <= width:
            line = longer
        else:
            out.append(line)
            line = word
    return out + [line]


def even_lines(text, f):
    """as few lines as fit, as even as they get"""
    best = wrap(text, f, INNER)
    low, high = INNER / 2, INNER
    for _ in range(10 if len(best) > 1 else 0):
        middle = (low + high) / 2
        lines = wrap(text, f, middle)
        if len(lines) <= len(best) and max(map(f.getlength, lines)) <= middle:
            high, best = middle, lines
        else:
            low = middle
    return best


def draw():
    im = Image.new('RGB', (WIDTH, 4000), PAPER)
    d = ImageDraw.Draw(im)
    y = 78

    def text(words, f, fill, height):
        nonlocal y
        for line in even_lines(words, f):
            d.text((LEFT, y), line, font=f, fill=fill)
            y += round(f.size * height)

    def rule():
        nonlocal y
        d.rectangle([LEFT, y, WIDTH - LEFT, y + 3], fill=LINE)
        y += 4

    text(TOP, font('newsreader.woff2', 104, 650, 72), INK, 1.08)
    y += 16
    text(BELOW, inter(50), INK2, 1.3)
    y += 24
    rule()
    y += 28
    bold = inter(52, 700)
    full = INNER - max(bold.getlength(billion(SEPT[n])) for n in YEARS) - 30
    for n in YEARS:
        last = n == YEARS[-1]
        text(str(n), inter(48, 600 if last else 500), ACCENT_TEXT if last else INK, 1.25)
        y += 4
        w = full * SEPT[n] / max(SEPT[k] for k in YEARS)
        d.rectangle([LEFT, y, LEFT + w, y + BAR], fill=ACCENT if last else INK2)
        d.text((LEFT + w + 22, y + BAR / 2), billion(SEPT[n]), font=bold, fill=INK, anchor='lm')
        y += BAR + STEP
    rule()
    y += 22
    text(FOOT, inter(48), MUTED, 1.32)
    return im.crop((0, 0, WIDTH, y + 66))


def alt():
    bars = ', '.join(f'{n} {billion(SEPT[n])}' for n in YEARS)
    return f'{TOP}\n{BELOW}\nFourteen bars, one for each fiscal year: {bars}. The bar of 2024 is in color.\n{FOOT}\n'


def check():
    page = (ROOT / 'README.md').read_text(encoding='utf-8')
    limits = (ROOT / 'LIMITS.md').read_text(encoding='utf-8')
    low, high = min(YEARS, key=SEPT.get), max(YEARS, key=SEPT.get)
    rest = [v for (y, m), v in MONTH.items() if y == 2024 and m not in ('July', 'September')]
    need(JULY > max(rest), 'July 2024 is the next largest month')
    for where, words in (
        (page, f'Fourteen bars, fiscal {YEARS[0]} to {YEARS[-1]}, from {billion(SEPT[low])} in {low} to {billion(SEPT[high])} in {high}'),
        (page, f'The least of the {len(YEARS)} is fiscal {low} with {million(SEPT[low])}, the most is fiscal {high} with {million(SEPT[high])}.'),
        (page, f'July 2024 was the next largest month of that year, with {million(JULY)}.'),
        (limits, f"In fiscal 2022 July had {million(MONTH[2022, 'July'])} and August {million(MONTH[2022, 'August'])}, against {million(SEPT[2022])} in September."),
        (limits, f'{million(JULY)}. The other ten months of that year, without July and September, averaged {million(MEAN)}.'),
    ):
        need(where.count(words) == 1, words)
    need((ROOT / 'ALT__v2.txt').read_text(encoding='utf-8') == alt(), 'ALT__v2.txt')
    old, new = Image.open(ROOT / 'CARD__v2.png').convert('RGB'), draw()
    need(old.size == new.size and ImageChops.difference(old, new).getbbox() is None, 'the picture differs')
    print('card v2: PASS')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == '--check':
        check()
    elif sys.argv[1] == '--alt':
        print(alt(), end='')
    else:
        draw().save(sys.argv[1], format='PNG')
