"""Draws CARD.png and three previews: a sentence of USAID's report on disinformation, how many of its offices said what, and two more passages."""
import csv
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
W, H, L, RR = 3600, 5200, 100, 3500
PAPER, INK, SEC, MUTE, RULE, RUST, MARK = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#b23a14', '#f6df8e'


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

    def t(x, y, s, size=54, w=550, c=INK, serif=False, width=None, a='l'):
        while width and d.textlength(s, font=font(size, w, serif)) > width:
            size -= 1
        need(size >= 44, 'too small: '+s)
        d.text((x, y), s, fill=c, font=font(size, w, serif), anchor=a+'s')
        return d.textlength(s, font=font(size, w, serif))

    def para(x, y, s, size, width, w=480, lh=1.2, mark=''):
        """words in lines no wider than width; the words of mark stand on yellow"""
        words, f, line, lines = s.split(), font(size, w, True), [], []
        a = b = -1
        if mark:
            m = mark.split()
            hits = [i for i in range(len(words)) if words[i:i+len(m)] == m]
            need(len(hits) == 1, 'mark: '+mark)
            a, b = hits[0], hits[0]+len(m)
        for i in range(len(words)):
            if line and d.textlength(' '.join(words[line[0]:i+1]), font=f) > width:
                lines.append(line)
                line = []
            line.append(i)
        for line in lines+[line]:
            on = [i for i in line if a <= i < b]
            if on:
                x1 = x+d.textlength(' '.join(words[line[0]:on[0]])+(' ' if on[0] > line[0] else ''), font=f)
                x2 = x+d.textlength(' '.join(words[line[0]:on[-1]+1]), font=f)
                d.rectangle((x1-8, y-size*.84, x2+8, y+size*.28), fill=MARK)
            d.text((x, y), ' '.join(words[i] for i in line), fill=INK, font=f, anchor='ls')
            y += size*lh
        return y

    def crop(name, y):
        y = int(y)
        with Image.open(ROOT/'build/crops'/name) as z:
            z = z.convert('RGB')
        h = z.height+64
        d.rectangle((L, y, RR, y+h), fill='#bdb6a6')
        d.rectangle((L+3, y+3, RR-3, y+h-3), fill='#ffffff')
        im.paste(z, ((W-z.width)//2, y+32))
        return y+h

    Q = {}
    for r in table('quotations'):
        Q.setdefault((r['about'], r['how many said it']), r)

    t(L, 200, 'USAID offices on their', 200, 600, serif=True)
    t(L, 404, '“communication nightmares”:', 200, 600, serif=True)
    t(L, 608, 'they came from Americans', 200, 600, RUST, serif=True)
    need('21 Missions' in Q[('the interviews', '')]['exact words'], '21 missions')
    t(L, 722, 'USAID asked its offices abroad about disinformation. “Some” of them said this, and the report gives no number.', 58, 450, SEC, width=RR-L)
    d.line((L, 768, RR, 768), fill=INK, width=4)
    t(L, 862, '1  The sentence, cut out of page 14 of USAID’s report', 66, 780)
    y = crop('nightmares.png', 906)
    t(L, y+76, 'A mission is one of USAID’s offices abroad. The report doesn’t name the groups or the think tanks.', 56, 550, SEC, width=RR-L)
    y += 124
    d.line((L, y, RR, y), fill=INK, width=4)
    z = t(L, y+214, '21', 236, 700, serif=True)
    t(L+z+44, y+118, '2  How many offices said what', 84, 780)
    t(L+z+44, y+204, 'USAID interviewed staff of 21 missions between October 2022 and February 2023.', 58, 450, SEC, width=RR-L-z-44)
    y += 262
    x2 = 800
    for key, head, lead, s, m in (
            (('tech companies', 'all'), 'All', 'wanted to work with tech companies', '', ''),
            (('is disinformation a problem', '67%'), '67%', 'saw disinformation as a', 'significant concern', ''),
            (('no answer', 'most'), 'Most', '', 'most Missions prefer to not respond as the best course of action', ''),
            (('the sentence', 'some'), 'Some', '', 'communication nightmares actually came from certain corridors of the US', 'corridors of the US”'),
            (('tech platforms', 'one person'), 'One person', '', 'USAID needs to have better links to American tech platforms', '')):
        r = Q[key]
        if key[0] == 'tech companies':
            s, lead = 'Coordination and collaboration with tech companies and social media platforms was of interest to all USAID Missions', ''
        need(s in r['exact words'], s)
        d.line((L, y, RR, y), fill=RULE, width=3)
        t(L, y+104, head, 104, 700, RUST if head == 'Some' else INK, serif=True, width=x2-L-30)
        t(RR, y+94, 'page '+r['page'], 46, 500, MUTE, a='r')
        y = max(y+144, para(x2, y+94, (lead+' ' if lead else '')+'“'+s.replace("'", '’')+'”', 74, RR-x2-220, mark=m)-74*1.2+50)
    y += 14
    d.line((L, y, RR, y), fill=INK, width=4)
    t(L, y+96, '3  It was for staff only, and USAID had no approved list of its terms', 66, 780, width=RR-L)
    t(L, y+176, 'Page 1. In the published copy the line is struck out in red', 50, 600, SEC)
    y = crop('first_page.png', y+200)
    t(L, y+74, 'Page 4, a footnote', 50, 600, SEC)
    y = crop('footnote.png', y+98)+50
    d.line((L, y, RR, y), fill=INK, width=4)
    for s, wt, col in (('It is one sentence in 21 pages. Most missions preferred not to answer, and the report’s best strategy is “to monitor, wait and see”.', 600, INK),
                       ('The report doesn’t say who the groups are, which side they are on, or that anything they said was false.', 450, SEC),
                       ('Source: USAID, “Findings – Information Resilience: USAID Mission Consultations Read Out”, 2023. The pink marks are ours, the red line through page 1 is not.', 450, MUTE)):
        y += 74
        t(L, y, s, 54, wt, col, width=RR-L)
    need(y+56 <= W*1.2, 'too tall')
    return im.crop((0, 0, W, int(y+56)))


def pictures():
    p = draw()
    yield 'CARD.png', p
    for w in (390, 430, 1000):
        yield f'preview{w}.png', p.resize((w, round(p.height*w/W)), Image.Resampling.LANCZOS)


if __name__ == '__main__' and '--write' in sys.argv:
    for n, p in pictures():
        p.save(ROOT/n)
        print(n, p.size)
