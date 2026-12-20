"""Check the marks, words and denominator links both before and after rendering."""
from pathlib import Path
import sys
from itertools import combinations
from PIL import Image, ImageColor
sys.path.insert(0, str(Path(__file__).resolve().parent))
from amounts import need, index, read, calculate, inputs
from card import IMAGE, SIZE, STYLE, L, R, px, billion
from statements import claims


def bounds(r):
    return tuple(int(r[i]) for i in ('left', 'top', 'right', 'bottom'))


def geometry(rows, values, totals, notes):
    marks = index(rows, 'element')
    groups = index(totals, 'group')
    need(len(marks) == 29, 'mark count')
    for name, r in marks.items():
        need(r['groups'] and set(r['groups'].split()) <= groups.keys(), 'group references '+name)
        need(r['reader_lines'] and set(r['reader_lines'].split()) <= notes.keys(), 'note references '+name)
        need(r['calculation'] and r['sources'] and
             set(r['sources'].split()) <= {'U1', 'U2', 'U3', 'G1'}, 'source references '+name)
        a, b, c, d = bounds(r)
        need(0 <= a < c <= SIZE and 0 <= b < d <= SIZE, 'canvas '+name)
        if r['kind'] == 'text':
            need(int(r['px']) >= 70 and a >= px(L-1) and c <= px(R+1), 'type or margin '+name)
            need(r['font'] in (STYLE['serif'], STYLE['sans']) and r['text'], 'typeface '+name)
    for x, y in combinations(rows, 2):
        if 'paper' in (x['kind'], y['kind']):
            continue
        if x['kind'] == 'track' and x['element'].removesuffix('.track')+'.bar' == y['element']:
            continue
        a, b, c, d = bounds(x)
        e, f, g, h = bounds(y)
        need(min(c,g) <= max(a,e) or min(d,h) <= max(b,f),
             'collision '+x['element']+' '+y['element'])
    for key in ('usa', 'gates'):
        bar, track = (marks[key+'.'+tag] for tag in ('bar', 'track'))
        a, b, c, d = bounds(bar)
        e, f, g, h = bounds(track)
        need((a, b, d) == (e, f, h) and (e, g) == (px(L), px(R)), 'scale '+key)
        need(bar['groups'] == 'top ranked' and track['groups'] == 'ranked', 'denominator '+key)
        need(bar['colour'] == STYLE['accent'] and track['colour'] == STYLE['line'], 'bar colours '+key)
        ratio = values[key+'_share']
        need(c-a == round((g-e)*ratio), 'length '+key)
        need(marks[key+'.share']['text'] == f'{ratio*100:.1f}%', 'percentage '+key)
        need(marks[key+'.amounts']['text'] == billion(values[key+'_top'])+' of '+billion(values[key+'_total']),
             'dollars '+key)


def pixels(path, rows):
    with Image.open(path) as picture:
        need(picture.mode == 'RGB' and picture.size == (SIZE, SIZE), 'image size')
        for r in rows:
            a, b, c, d = bounds(r)
            color = ImageColor.getrgb(r['colour'])
            if r['kind'] == 'text':
                colors = picture.crop((a,b,c,d)).getcolors(maxcolors=4096)
                need(colors and color in {p for n,p in colors}, 'missing text '+r['element'])
            elif r['kind'] == 'paper':
                need(picture.getpixel((0, 0)) == color, 'paper')
            else:
                need(picture.getpixel((c-1, b)) == color, 'missing mark '+r['element'])
                if r['kind'] == 'bar':
                    need(picture.getpixel((c, b)) == ImageColor.getrgb(STYLE['line']), 'bar extent')


def check(out):
    v, data, totals, notes = calculate(inputs())
    rows = read(out/'elements.tsv')
    geometry(rows, v, totals, notes)
    pixels(out/IMAGE, rows)
    need(read(out/'claims.tsv') == claims(rows, v), 'claim table')
    need(read(out/'organizations.tsv') == [{k:str(x) for k,x in r.items()} for r in data], 'organization rows')
    need(read(out/'groups.tsv') == [{k:str(x) for k,x in r.items()} for r in totals], 'groups')
    need((out/'ALT.txt').read_text().splitlines() == [r['text'] for r in rows if r['kind']=='text'], 'text copy')
    return rows
