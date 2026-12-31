"""draw_card.py CARD.png: draws the card from tables/megawatts.tsv and crops/audit_page_11.png. One scale from zero for every bar; the dashed line is the promise of 2013. The same files always give the same picture."""
import csv, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'build'))
from bigcard import font, W, L, R, PAPER, INK, SEC, RULE, RUST, YELLOW
PROMISE = 10_000
TITLE = ['Power Africa reported 9,500', 'megawatts in 2018. *2,393 were online.*']
SUB = "America's program for electricity in Africa. Megawatts reported and megawatts online."
FOOT = ['Reported: the deals had closed. Plants came later, as the bars of 2023 show. In 2014 the goal became 30,000.',
        "Sources: USAID's inspector general, March 7, 2019, page 11 (above, the yellow is ours); White House, June 30, 2013;",
        'Power Africa, Annual Report 2023.']
# left, top, right, bottom of the marked words in the crop
MARKS = [(1590, 312, 2310, 386), (0, 389, 568, 463)]


def data():
    with (ROOT/'tables/megawatts.tsv').open(encoding='utf-8', newline='') as f:
        t = {r['report']: r for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)}
    return [(y, int(t[y]['reported']), int(t[y]['online'])) for y in ('2018', '2023')]


def draw():
    im = Image.new('RGB', (W, 3600), PAPER)
    g = ImageDraw.Draw(im)
    y = 60
    f = font(156, 650, True)
    for s in TITLE:
        y += 164
        x = L
        for i, part in enumerate(s.replace("'", '\u2019').split('*')):
            g.text((x, y), part, font=f, fill=RUST if i % 2 else INK, anchor='ls')
            x += f.getlength(part)
        assert x <= R, x
    y += 104
    f = font(66, 520)
    assert f.getlength(SUB) <= R-L
    g.text((L, y), SUB.replace("'", '\u2019'), font=f, fill=SEC, anchor='ls')
    rows = data()
    k = (R-L-6)/max(r[1] for r in rows)
    px = L+PROMISE*k
    top = y+90
    y = top+96
    lab = font(70, 650)
    g.text((px, top+50), 'Promised in 2013: more than 10,000', font=lab, fill=INK, anchor='rs')
    for n, (year, rep, on) in enumerate(rows):
        h = 330 if n == 0 else 190
        big, small = (font(150, 650, True), font(70, 620)) if n == 0 else (font(104, 650, True), font(62, 620))
        g.text((L, y+84), 'In 2018' if n == 0 else 'In 2023', font=font(78, 650), fill=INK, anchor='ls')
        y += 116
        g.rectangle((L, y, L+rep*k, y+h), fill='white', outline=INK, width=9)
        g.rectangle((L, y, L+on*k, y+h), fill=RUST)
        s, w = f'{on:,}', 'online'
        g.text((L+36, y+h/2+(14 if n == 0 else 0)), s, font=big, fill='white', anchor='ls' if n == 0 else 'lm')
        if n == 0:
            g.text((L+36, y+h/2+104), w, font=small, fill='white', anchor='ls')
            g.text((L+on*k+60, y+h/2+14), f'{rep:,}', font=big, fill=INK, anchor='ls')
            g.text((L+on*k+60, y+h/2+104), 'reported', font=small, fill=INK, anchor='ls')
        else:
            g.text((L+36+big.getlength(s)+26, y+h/2+6), w, font=small, fill='white', anchor='lm')
            a = px+60
            g.text((a, y+h/2), f'{rep:,}', font=big, fill=INK, anchor='lm')
            g.text((a+big.getlength(f'{rep:,}')+26, y+h/2+6), 'reported', font=small, fill=INK, anchor='lm')
        y += h+50
    for t in range(round(top+74), round(y-20), 44):                 # the promise, across both bars
        g.line((px, t, px, min(t+26, y-20)), fill=INK, width=9)
    y += 40
    c = Image.open(ROOT/'crops/audit_page_11.png').convert('RGB')
    for b in MARKS:
        part = c.crop(b)
        c.paste(ImageChops.multiply(part, Image.new('RGB', part.size, YELLOW)), b)
    q = (R-L-100)/c.width
    c = c.resize((R-L-100, round(c.height*q)), Image.Resampling.LANCZOS)
    g.rectangle((L, y, R, y+c.height+90), fill='white', outline=RULE, width=4)
    im.paste(c, (L+50, round(y+45)))
    y += c.height+90+30
    f = font(48, 500)
    for s in FOOT:
        y += 63
        assert f.getlength(s) <= R-L, s
        g.text((L, y), s.replace("'", '\u2019'), font=f, fill=SEC, anchor='ls')
    return im.crop((0, 0, W, round(y+74)))


if __name__ == '__main__':
    im = draw()
    out = Path(sys.argv[1])
    im.save(out)
    for w in (1000, 390):
        im.resize((w, round(im.height*w/W)), Image.Resampling.LANCZOS).save(out.with_name(f'preview{w}.png'))
    print('ok', im.size)
