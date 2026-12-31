#!/usr/bin/env python3
"""Draws the two cards on Pakistan again and compares each with the card of this page, pixel for pixel.

    python3 -IB build/pakistan/draw.py chart OUT.png     CARD__v2.png, from tables/pakistan_by_year.tsv, pakistan_by_purpose.tsv and pakistan_sums.tsv
    python3 -IB build/pakistan/draw.py page OUT.png      CARD__v3.png, from passage.png, a cut from page 24 of the audit, and passage.json, the places of its words

Needs pillow (build/requirements.txt), no network and no other folder. The last line is card: PASS."""
import csv, functools, json, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parents[1]
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT, YELLOW = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', (255, 226, 122)
W, M, CW, TALL = 2000, 90, 1820, 1.25


class TooBig(Exception):
    pass


@functools.lru_cache(256)
def font(name, size, *axes):
    f = ImageFont.truetype(str(FOLDER / 'build/fonts' / name), size)
    f.set_variation_by_axes(list(axes))
    return f


def inter(size, weight=400): return font('inter.woff2', size, min(32, max(14, size)), weight)
def serif(size, weight=650): return font('newsreader.woff2', size, weight, 72)
def table(name): return list(csv.DictReader(open(FOLDER / f'tables/{name}.tsv', encoding='utf-8'), delimiter='\t'))


def wrap(text, f, width):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= width: cur = t
        else: out.append(cur); cur = w
    out.append(cur)
    if max(f.getlength(l) for l in out) > width: raise TooBig('a word is wider than the picture')
    return out


def lines(text, f, width):
    """as few lines as fit, and those as even as they get"""
    best = wrap(text, f, width); lo, hi = width * .5, width
    if len(best) > 1:
        for _ in range(10):
            mid = (lo + hi) / 2
            try: q = wrap(text, f, mid)
            except TooBig: lo = mid; continue
            if len(q) <= len(best): hi = mid; best = q
            else: lo = mid
    return best


class Card:
    def __init__(s): s.im = Image.new('RGB', (W, 9000), PAPER); s.d = ImageDraw.Draw(s.im); s.y = 78

    def text(s, t, f, fill=INK, lh=1.25):
        for l in lines(t, f, CW): s.d.text((M, s.y), l, font=f, fill=fill); s.y += round(f.size * lh)

    def rule(s): s.d.rectangle([M, s.y, W - M, s.y + 3], fill=LINE); s.y += 4

    def panel(s, im, bar=False, pad=30):
        left = 24 if bar else 0; w = CW - 2 * pad - left
        if im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        h = im.height + 2 * pad
        s.d.rectangle([M, s.y, W - M, s.y + h], fill='white' if bar else im.getpixel((2, 2)), outline=LINE, width=4)
        if bar: s.d.rectangle([M, s.y, M + 13, s.y + h], fill=ACC)
        s.im.paste(im, (M + pad + left, s.y + pad)); s.y += h

    def done(s):
        h = s.y + 66
        if h > TALL * W: raise TooBig(f'{h / W:.2f} times as tall as wide')
        return s.im.crop((0, 0, W, h))


def chart():
    paid = {r['fiscal_year']: int(r['paid_out']) for r in table('pakistan_by_year')}
    purpose = {r['purpose']: int(r['paid_out']) for r in table('pakistan_by_purpose')}
    sums = {r['what']: int(r['dollars']) for r in table('pakistan_sums')}
    bars = {y: v for y, v in paid.items() if y <= '2018'}; most = max(bars, key=bars.get); mio = lambda v: f'${v / 1e6:.1f} million'
    total, back = sums['paid out, fiscal 2011 to 2020, all'], sums['booked back less paid, fiscal 2019 and 2020']
    if sum(bars.values()) != sums['paid out, fiscal 2011 to 2018'] or sum(bars.values()) - back != total: raise SystemExit('the bars do not add up to the sums')
    foot = (f'Each bar is payments less money booked back. In 2019 and 2020, ${back:,} more was booked back than paid, so {mio(total)} remains. '
            f'{mio(purpose["Legislatures and political parties"])} is filed under legislatures and political parties, {mio(purpose["Elections"])} under elections. '
            'Source: ForeignAssistance.gov, dataset of September 2, 2026.')
    for high, step, size in ((74, 34, 54), (56, 24, 50), (44, 16, 48)):      # lower bars if the picture grows too tall
        c = Card(); c.text(f'USAID paid {mio(total)} for a “Political Party Development Program” in Pakistan', serif(104), INK, 1.08); c.y += 16
        c.text('Paid out in each fiscal year, on the government’s own ledger', inter(50), INK2, 1.3); c.y += 24; c.rule(); c.y += 28
        fv = inter(size + 4, 700); room = max(fv.getlength(f'${v:,}') for v in bars.values()) + 30
        for y, v in bars.items():
            on = y == most; c.text(y + (', the most in one year' if on else ''), inter(size, 600 if on else 500), ACCT if on else INK, 1.25); c.y += 4
            w = max(4, (CW - room) * v / bars[most]); c.d.rectangle([M, c.y, M + w, c.y + high], fill=ACC if on else INK2)
            c.d.text((M + w + 22, c.y + high / 2), f'${v:,}', font=fv, fill=INK, anchor='lm'); c.y += high + step
        c.rule(); c.y += 22; c.text(foot, inter(48), MUTED, 1.32)
        try: return c.done()
        except TooBig as e: last = e
    raise last


def mark(im, boxes):
    lay = Image.new('RGB', im.size, 'white'); d = ImageDraw.Draw(lay)
    for b in boxes: d.rectangle([round(v) for v in b], fill=YELLOW)
    return ImageChops.multiply(im, lay)


def shaved(c, h):
    """is a letter cut through at the upper or lower border of this cut?"""
    g = c.convert('L'); w, t = g.size; dark = max(60, g.resize((1, 1), Image.BOX).getpixel((0, 0)) * .55)
    for y in (0, t - 1):
        run = 0
        for v in [g.getpixel((x, y)) for x in range(w)] + [255]:
            if v < dark: run += 1
            else:
                if 0 < run < h * 2: return True
                run = 0
    return False


def enlarge(im, words, letter, width):
    """the marked words once more, cut out of the same picture and enlarged; only the line breaks are ours"""
    h0 = sorted(w[4] - w[2] for w in words)[len(words) // 2]; k = letter / h0; gap = letter * .24; rows, cur, x = [], [], 0
    for w in words:
        ww = (w[3] - w[1]) * k
        if cur and x + gap + ww > width: rows.append(cur); cur, x = [], 0
        cur.append(w); x += ww + (gap if x else 0)
    rows.append(cur); lh = letter * 1.22; out = Image.new('RGB', (width, round(lh * len(rows))), 'white'); boxes = []; e = h0 * .10
    for i, row in enumerate(rows):
        x = 8.; y = lh * i + (lh - letter) / 2
        for w in row:
            more = 0; cut = lambda: im.crop([round(w[1] - e / 2), round(w[2] - more), round(w[3] + e / 2), round(w[4] + more)]); c = cut()
            while more < h0 * .12 and shaved(c, h0): more += max(1, round(h0 * .03)); c = cut()
            c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS); px, py = round(x - e / 2 * k), round(y - more * k)
            out.paste(ImageChops.darker(out.crop((px, py, px + c.width, py + c.height)), c), (px, py)); end = x + (w[3] - w[1]) * k; x = end + gap
        boxes.append([0, lh * i + 3, end + 8, lh * (i + 1) - 3])
    return mark(out, boxes)


def page():
    im = Image.open(HERE / 'passage.png').convert('RGB'); J = json.loads((HERE / 'passage.json').read_text(encoding='utf-8'))
    for letter in (112, 100, 88, 76):      # smaller words if the picture grows too tall
        c = Card(); c.text('USAID on its Political Party Development Program in Pakistan, September 21, 2015', inter(60, 600), INK2, 1.2); c.y += 14; c.rule(); c.y += 40
        c.panel(mark(im, J['marks'])); c.y += 26; c.panel(enlarge(im, J['words'], letter, CW - 84), bar=True); c.y += 48
        c.text('USAID’s own count in 2015: 40 of the 62 policies that party members drafted in the program went into party platforms. Five were proposed as provincial laws.', serif(84), INK, 1.1); c.y += 14
        c.text('PPDP is the program. PWGs are its policy working groups: Pakistani party leaders and grassroots members, who drafted the policies. '
               'Source: USAID’s answer in its inspector general’s audit of October 26, 2015, page 24.', inter(48), MUTED, 1.35)
        try: return c.done()
        except TooBig as e: last = e
    raise last


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('chart', 'page'): raise SystemExit(__doc__)
    image, card = (chart(), 'CARD__v2.png') if sys.argv[1] == 'chart' else (page(), 'CARD__v3.png'); image.save(sys.argv[2])
    there = Image.open(FOLDER / card).convert('RGB'); same = image.size == there.size and ImageChops.difference(image, there).getbbox() is None
    print('SAME ' if same else 'OTHER', card); print('card: PASS' if same else 'card: DIFFERENT'); sys.exit(not same)
