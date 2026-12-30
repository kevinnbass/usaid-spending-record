"""Draws CARD.png and three previews: the five answers, trust, the money, and two passages of the evaluation."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, TRACK, RUST, GRAY, MARK = '#faf9f5', '#141413', '#4a4843', '#6a665d', '#ece7db', '#b23a14', '#8f897c', '#ffe27a'
# each crop: left and top edge and width in points of its page; the marked words: x from, x to, top of the line
CROPS = {'informant': (66, 644, 466), 'police': (66, 99.6, 466)}
MARKED = {'informant': ((248.7, 452.1, 660.7), (455.1, 519.3, 660.7), (72, 236.8, 674.7)), 'police': ((470.2, 518.7, 114.2), (72, 219.1, 128.2))}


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

    def para(x, y, s, size, width, w=450, c=INK, lh=1.24, serif=False):
        f, line = font(size, w, serif), ''
        for z in s.split():
            if line and d.textlength(line+' '+z, font=f) > width:
                d.text((x, y), line, fill=c, font=f, anchor='ls')
                y, line = y+size*lh, z
            else:
                line = (line+' '+z).strip()
        d.text((x, y), line, fill=c, font=f, anchor='ls')
        return y+size*lh

    def rule(y):
        d.line((L, y, RR, y), fill=INK, width=4)

    def crop(name, y, marks):
        """a cut-out of the evaluation over the whole width, the marked words on yellow"""
        x0, y0, wide = CROPS[name]
        with Image.open(ROOT/'build/crops'/(name+'.png')) as c:
            c = c.convert('RGB')
        k = (RR-L)/wide
        c = c.resize((RR-L, round(c.height*(RR-L)/c.width)), Image.Resampling.LANCZOS)
        on = Image.new('RGB', c.size, 'white')
        p = ImageDraw.Draw(on)
        for a, b, top in marks:
            p.rectangle(((a-x0-1.5)*k, (top-y0-.4)*k, (b-x0+1.5)*k, (top-y0+13.2)*k), fill=MARK)
        c = ImageChops.multiply(c.point(lambda v: max(0, 255-round((255-v)*1.6))), on)  # darker print, same words
        r, b = c.width-1, c.height-1
        edge = [(0, 0), (r, 0), (r, b), (0, b)]
        im.paste(c, (L, int(y)))
        d.line([(L+u, int(y)+v) for u, v in edge+edge[:2]], fill='#bdb6a6', width=4)
        return int(y)+c.height

    A = table('the_five_answers')
    G = table('the_draw_by_commune')[-1]
    money = sum(int(r['dollars']) for r in table('the_money'))
    q = {r['key']: r['the words'] for r in table('the_passages')}
    need([r['answer'] for r in A if r['clear difference'] == 'yes'] == ['Contact the authorities'] and len(A) == 5, 'the five answers')
    need((G['listening sessions'], G['no sessions'], money) == ('66', '66', 31471235), 'the draw or the money')
    need('sought out by the armed group' in q['informant'] and 'reveals the police to be corrupt and abusive' in q['no surprise'] and 'confidence and trust' in q['trust'] and 'small effects on willingness' in q['small'] and 'Al-Qaeda' in q['al-Qaeda'], 'the passages')

    t(L, 214, 'USAID funded a radio soap opera', 230, 600, serif=True, width=RR-L)
    t(L, 458, 'in which an informant is hunted', 230, 600, RUST, serif=True, width=RR-L)
    y = para(L, 592, 'Researchers compared 132 villages and town districts in Burkina Faso. In 66 of them, drawn by lot, people were offered paid sessions to listen to it.', 86, RR-L, 560, INK)
    rule(y-52)

    y += 66
    t(L, y, '1  In the show, an armed group looks for the informant', 112, 760, width=RR-L)
    y = crop('informant', y+42, MARKED['informant'])
    t(L, y+98, 'In real life, groups tied to al-Qaeda were active in that region.', 88, 560, INK, width=RR-L)
    y += 142
    rule(y)

    y += 118
    t(L, y, '2  People invited to hear it leaned more toward the authorities', 112, 760, width=RR-L)
    t(L, y+108, 'Asked: Somebody suspicious makes you a financial offer and wants help. What would you do?', 84, 540, SEC, width=RR-L)
    y += 226
    # the scale: the estimate of the evaluation, plus means more likely
    x0, x1, lo, hi = 1500, RR-30, -.30, .30
    X = lambda v: round(x0+(v-lo)/(hi-lo)*(x1-x0))
    t(X(0)-50, y, '← less likely', 88, 640, SEC, 'r')
    t(X(0)+50, y, 'more likely →', 88, 640, SEC)
    top = y+34
    step = 234
    need(all(lo < float(r['lower end of the 95% range']) and float(r['upper end of the 95% range']) < hi for r in A), 'the scale')
    for i, r in enumerate(A):
        c = top+step*i+step//2
        yes = r['clear difference'] == 'yes'
        a, b, m = (X(float(r[k])) for k in ('lower end of the 95% range', 'upper end of the 95% range', 'drawn: more likely is plus'))
        if yes:
            d.rectangle((L, c-step//2+4, RR, c+step//2-4), fill='#f6e3d8')
        col, th = (RUST, 32) if yes else (GRAY, 22)
        d.rounded_rectangle((a, c-th, b, c+th), th, fill=RUST if yes else '#cbc5b7')
        d.ellipse((m-50, c-50, m+50, c+50), fill=col, outline=PAPER, width=8)
        need(t(L+(30 if yes else 0), c-6, r['answer'], 98 if yes else 88, 740 if yes else 600, RUST if yes else INK) < x0-L-30, 'label too long')
        need(t(L+(30 if yes else 0), c+76, 'a clear but small difference' if yes else 'no clear difference', 80, 560 if yes else 540, RUST if yes else SEC) < x0-L-30, 'label too long')
    end = top+step*len(A)
    for z in range(int(top), int(end)-20, 34):
        d.line((X(0), z, X(0), z+18), fill=INK, width=7)
    t(L, end+72, 'Bar: margin of error (95%). If it crosses the dotted line, there is no clear difference.', 80, 520, SEC, width=RR-L)
    y = end+112
    rule(y)

    y += 118
    t(L, y, '3  Trust in the police: no clear difference', 112, 760, width=RR-L)
    y = crop('police', y+42, MARKED['police'])
    t(L, y+98, 'The show has more scenes of abuse and corruption than of cooperation with the police.', 88, 560, INK, width=RR-L)
    y += 142
    rule(y)

    y += 136
    w = t(L, y, f'${money:,}', 124, 640, RUST, serif=True)
    t(L+w+36, y, 'committed to the whole program in five countries, 2016 to 2021', 88, 600, INK, width=RR-L-w-36)
    y = para(L, y+104, 'The show’s price isn’t known. People were paid for coming, no pay for informing is named. This is a survey, nobody counted real tips. Show and paid sessions were tested together.', 80, RR-L, 540, SEC, lh=1.2)
    t(L, y+2, 'Source: evaluation by NORC for USAID, 2019, pages 1, 3, 8, 9, 14, 21, 25, 33, 43, 45, 73; USAspending.gov. The yellow is mine.', 62, 480, MUTE, width=RR-L)
    y += 60
    return im.crop((0, 0, W, int(y+4)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        if n == 'CARD.png':
            print(p.size, round(p.height/p.width, 3))
