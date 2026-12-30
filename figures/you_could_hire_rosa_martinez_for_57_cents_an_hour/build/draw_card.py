"""Draws CARD.png and three previews: one hour to scale beside the words of the ad, the money, USAID's answer, the sixteen days."""
import csv
import sys
from datetime import date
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
    q = {r['key']: r['the words'] for r in table('the_passages')}
    V = {(r['year'], r['whose']): int(r['cents an hour']) for r in table('one_hour')}
    days = [date.fromisoformat(r['day']) for r in table('the_days')]

    def t(x, y, s, size=54, w=550, c=INK, a='l', serif=False, width=None):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 40, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=450, c=INK, lh=1.26, serif=False, a='l'):
        """words in lines no wider than width; ~ keeps two words together"""
        f, line, lines = font(size, w, serif), '', []
        for z in s.split():
            z = z.replace('~', ' ')
            if line and d.textlength(line+' '+z, font=f) > width:
                lines.append(line)
                line = ''
            line = (line+' '+z).strip()
        for z in lines+[line]:
            d.text((x, y), z, fill=c, font=f, anchor=a+'s')
            y += size*lh
        return y

    def said(key, words):
        need(words in q[key], 'not in the table: '+words)
        return words

    def clip(x, y, name, width):
        """a cut-out of the saved page on white with a thin edge"""
        with Image.open(ROOT/'build/crops'/(name+'.png')) as c:
            c = c.convert('RGB').resize((width-40, round((width-40)*c.height/c.width)), Image.Resampling.LANCZOS)
        d.rectangle((x, y, x+width, y+c.height+40), fill='#ffffff')
        im.paste(c, (x+20, round(y)+20))
        for a, b in (((x, y), (x+width, y)), ((x, y+c.height+40), (x+width, y+c.height+40)), ((x, y), (x, y+c.height+40)), ((x+width, y), (x+width, y+c.height+40))):
            d.line(a+b, fill='#b9b3a5', width=3)
        return y+c.height+40

    t(L, 250, 'You could hire Rosa Martinez', 270, 600, serif=True, width=RR-L)
    t(L, 508, f"for {V['1990', 'the ad']} cents an hour", 270, 600, RUST, serif=True, width=RR-L)
    y = para(L, 630, 'An ad to American clothing makers said so. USAID gave over $100~million to the foundation in El~Salvador that placed the ad.', 78, RR-L, 520, SEC)
    y -= 36
    d.line((L, y, RR, y), fill=INK, width=4)

    # 1: one hour to scale, beside the ad's words in the Record
    X1, X2 = 1700, 1860
    y += 100
    t(L, y, '1  One hour of work, to scale', 82, 780)
    t(X2, y, 'The ad, quoted in the House', 66, 720)
    t(RR, y, 'Sept. 30, 1992', 52, 520, SEC, a='r')
    a = clip(X2, y+40, 'ad_57', RR-X2)
    a += 104
    t(X2, a, 'A year later, the same ad said 33 cents', 66, 720, RUST, width=1240)
    t(RR, a, 'in the Senate', 52, 520, SEC, a='r')
    a = clip(X2, a+40, 'ad_33', RR-X2)
    base = a-214
    k = (base-(y+190))/V['1991', 'American minimum wage']
    bw, x = 330, L
    for year, label in (('1990', '1990'), ('1991', '1991')):
        for who, c in (('the ad', RUST), ('American minimum wage', SAND)):
            v = V[year, who]
            top = base-round(v*k)
            d.rectangle((x, top, x+bw, base), fill=c)
            t(x+bw/2, top-34, f'{v}¢' if v < 100 else f'${v/100:.2f}', 150 if v < 100 else 124, 640, RUST if v < 100 else INK, a='m', serif=True)
            for j, s in enumerate(('the ad',) if who == 'the ad' else ('American', 'minimum wage')):
                t(x+bw/2, base+68+j*60, s, 54, 640 if who == 'the ad' else 520, RUST if who == 'the ad' else SEC, a='m', width=bw+30)
            x += bw+30
        t(x-bw-45, base+206, label, 72, 780, a='m')
        x += 120
    d.line((L, base, X1-10, base), fill=INK, width=4)

    # 2 and 3: the money and the answer
    y = a+64
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 96
    t(L, y, '2  USAID gave the foundation the money', 76, 780, width=X1-L)
    t(X2, y, '3  USAID said it did not pay for the ad', 76, 780, width=RR-X2)
    a = clip(L, y+40, 'million', X1-L)
    b = clip(X2, y+40, 'answer', RR-X2)
    a += 82
    t(L, a, 'A.I.D. is USAID, FUSADES the foundation. What it did, says USAID:', 56, 520, SEC, width=X1-L)
    n = int(said('six_percent', 'only 6% of').split()[1][:-1])
    xs = L+round((X1-L)*n/100)
    d.rectangle((L, a+30, X1, a+130), fill=SAND)
    d.rectangle((L, a+30, xs, a+130), fill=RUST)
    t(L, a+192, f'{n}% promotion', 56, 740, RUST)
    t(X1, a+192, 'farming, small business, housing and more', 54, 520, SEC, a='r', width=1130)
    b = para(X2, b+88, 'USAID and the foundation both disavowed the ad, and it was canceled.', 62, RR-X2, 560)
    para(X2, b+14, 'USAID on the charge that it paid for the ad and endorsed it: “'+said('disavowed', 'Untrue.')+'”', 62, RR-X2, 520, SEC)

    # 4: sixteen days, to scale
    y = a+262
    d.line((L, y, RR, y), fill=INK, width=4)
    y += 96
    n = (days[2]-days[0]).days
    need(n == 9, 'nine days')
    t(L, y, '4  Nine days after 60 Minutes took up the program, a ban was law', 76, 780, width=RR-L)
    y += 92
    at = [L+18+(x-days[0]).days*150 for x in days]
    d.line((at[0], y, at[3], y), fill=INK, width=6)
    for x in range((days[3]-days[0]).days+1):
        d.line((at[0]+x*150, y-12, at[0]+x*150, y+12), fill=INK, width=4)
    words = ('60~Minutes reports on the aid programs.', 'The ad is quoted in both houses of Congress. The Senate votes for a ban.',
             'The ban is law: no aid money to get a company to move abroad if that is likely to cut its American jobs.', 'Al Gore attacks the program in the vice presidential debate. Dan Quayle: “'+said('quayle', 'We do not have any program that encourages companies to close down here')+' …”')
    low = 0
    for i, (x, s, wide) in enumerate(zip(at, words, (420, 830, 990, 990))):
        c = GREEN if i == 2 else INK
        d.ellipse((x-26, y-26, x+26, y+26), fill=c)
        t(x-18, y+100, days[i].strftime('%b. %-d, 1992').replace('Sep.', 'Sept.'), 60, 780, c)
        low = max(low, para(x-18, y+176, s, 54, wide, 520, INK if i == 2 else SEC))
    y = low+4
    d.line((L, y, RR, y), fill=INK, width=4)
    y = para(L, y+72, 'The $100~million was for everything the foundation did; USAID says over 80% of it went on to small farmers, small businesses and industrial firms. No record here says that Rosa Martinez was a real person.', 52, RR-L, 540, SEC)
    y = para(L, y+4, 'Sources: Congressional Record, Sept. 30, 1992, pages 28939, 28940, 28947, 28950, 28951 and 29078; Public Laws 101-157 and 102-391; debate transcript; Whalen, “Sweatshops Here and There”, 2002, for the order and years of the two prices. Minimum wage: federal, from April 1 of each year. Yellow added.', 46, RR-L, 480, MUTE)
    return im.crop((0, 0, W, int(y+6)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
