"""Compose the standalone square, with one evidence entry for every drawing operation."""
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
from amounts import ROOT, calculate, inputs, need, sha, write

STYLE = dict(paper='#faf9f5', ink='#141413', secondary='#4a4843', muted='#77736a',
             line='#e1dcd0', accent='#c96442', warm='#9a3e20',
             serif='newsreader.woff2', sans='inter.woff2', serif_weight=650,
             kicker=10, headline=27, large=37, measure=14.4, amount=13.2,
             dates=12, lead=12.75, body=11.0, source=10.2,
             width=3000, left=17, right=373, basis=390)
SIZE = STYLE['width']
L, R = STYLE['left'], STYLE['right']
IMAGE = 'summary.png'
PREVIEWS = (390, 430, 1200)
ALL = 'U1 U2 U3 G1'
USA = 'U1 U2'
DATES = 'N5 N7 N15'


def px(x):
    return round(x*SIZE/STYLE['basis'])


@lru_cache(None)
def face(family, size, weight):
    font = ImageFont.truetype(str(ROOT/'fonts'/STYLE[family]), size,
                              layout_engine=ImageFont.Layout.RAQM)
    axes = [e['name'].decode().lower() for e in font.get_variation_axes()]
    need(set(axes) == {'weight', 'optical size'}, 'font axes')
    font.set_variation_by_axes([weight if axis == 'weight' else
                                32 if family == 'serif' else 14 for axis in axes])
    return font


def billion(amount):
    return '$'+f'{amount/D("1e9"):.2f} billion'


class Card:
    def __init__(self):
        self.image = Image.new('RGB', (SIZE, SIZE), STYLE['paper'])
        self.draw = ImageDraw.Draw(self.image)
        self.marks = []
        self.rect('paper', 'paper', (0, 0, SIZE, SIZE), 'paper', 'ranked', 'N3',
                  'Paper behind the complete comparison.')

    def add(self, label, kind, box, color, groups, lines, why, text='', sources=ALL,
            family='', size='', weight='', origin='', baseline='', tracking=''):
        l, t, r, b = box
        need(0 <= l < r <= SIZE and 0 <= t < b <= SIZE, 'canvas '+label)
        if kind == 'text':
            need(70 <= size and l >= px(L-1) and r <= px(R+1),
                 f'type or margin {label} {l} {r} {size} {text}')
        self.marks.append(dict(element=label, kind=kind, text=text, groups=groups,
                               reader_lines=lines, sources=sources, calculation=why,
                               left=l, top=t, right=r, bottom=b, colour=STYLE[color],
                               font=STYLE[family] if family else '', px=size, weight=weight,
                               origin=origin, baseline=baseline, tracking=tracking))

    def rect(self, label, kind, box, color, groups, lines, why):
        self.add(label, kind, box, color, groups, lines, why)
        l, t, r, b = box
        self.draw.rectangle((l, t, r-1, b-1), fill=STYLE[color])

    def line(self, label, y):
        self.rect(label, 'rule', (px(L), px(y), px(R), px(y)+4), 'line',
                  'ranked', 'N3 N15', 'Separator between sections. No quantitative scale.')

    def text(self, label, phrase, y, role, groups, lines, why, *, x=L, family='sans',
             weight=450, color='ink', tracking=0, width=None, sources=ALL):
        size = px(STYLE[role])
        features = ['tnum'] if family == 'sans' else []
        while True:
            font = face(family, size, weight)
            if tracking:
                offsets, shift = [], 0
                glyphs = []
                for c in phrase:
                    dx = round(shift)
                    offsets.append(dx)
                    a, b, d, e = font.getbbox(c, anchor='ls')
                    glyphs.append((dx+a, b, dx+d, e))
                    shift += font.getlength(c)+tracking*SIZE/STYLE['basis']
                box = (min(g[0] for g in glyphs), min(g[1] for g in glyphs),
                       max(g[2] for g in glyphs), max(g[3] for g in glyphs))
            else:
                box = font.getbbox(phrase, anchor='ls', features=features)
            if width is None or box[2]-box[0] <= px(width):
                break
            size -= 1
            need(size >= 70, 'minimum type '+label)
        ox = px(x)
        if family == 'serif':
            base = round(px(y)-(box[1]+box[3])/2)
        else:
            base = round(px(y)-font.getbbox('H', anchor='ls')[1]/2)
        bounds = (ox+box[0], base+box[1], ox+box[2], base+box[3])
        self.add(label, 'text', bounds, color, groups, lines, why, phrase, sources,
                 family, size, weight, ox, base, tracking)
        if tracking:
            for c, dx in zip(phrase, offsets, strict=True):
                self.draw.text((ox+dx, base), c, anchor='ls', fill=STYLE[color], font=font)
        else:
            self.draw.text((ox, base), phrase, font=font, fill=STYLE[color],
                           anchor='ls', features=features)

    def comparison(self, v, k, y, caption, date, lines, column):
        part, whole, share = (v[k+'_'+q] for q in ('top', 'total', 'share'))
        groups = 'top ranked'
        ratio = f'Sum {column} for top divided by sum for ranked. Same recipients in both bars.'
        self.text(k+'.share', f'{share*100:.1f}%', y, 'large', groups, lines+' L17',
                  ratio+' Round the percentage once to one decimal place.',
                  family='serif', weight=STYLE['serif_weight'])
        self.text(k+'.label', caption, y-8, 'measure', groups, lines,
                  'Measure within the matched group.', x=139, weight=650, width=R-139)
        self.text(k+'.dates', date, y+9, 'dates', groups, lines+' N15',
                  'Period of the amounts. The identity search uses additional fiscal years.',
                  x=139, weight=460, color='secondary', sources=USA if k == 'usa' else 'G1')
        left, right, t, b = px(L), px(R), px(y+23), px(y+32)
        self.rect(k+'.track', 'track', (left, t, right, b), 'line', 'ranked', lines+' L17',
                  'Full track represents the total '+column+' for ranked organizations.')
        edge = left+round((right-left)*share)
        self.rect(k+'.bar', 'bar', (left, t, edge, b), 'accent', groups, lines+' L17',
                  ratio+' Multiply the exact ratio by the common track width and round to one pixel.')
        self.text(k+'.amounts', billion(part)+' of '+billion(whole), y+45.5,
                  'amount', groups, lines+' L17',
                  f'Sums of {column} for top and ranked. Divide each by one billion and round to two decimals.',
                  weight=580)

    def assemble(self, v):
        self.text('kicker', 'USAID AND THE GATES FOUNDATION', 15.3, 'kicker',
                  'ranked', DATES, 'Names of the awarding agency and grant list publisher.',
                  tracking=1.22, weight=600, color='muted')
        self.line('kicker.rule', 25)
        self.text('headline', f"The same {v['cut']} organizations", 45.5, 'headline',
                  'top ranked', 'L9 L17 N13', 'Count distinct organizations at the cutoff. Keep them fixed in both bars.',
                  family='serif', weight=STYLE['serif_weight'], width=R-L)
        self.text('selection.1', f"Both totals cover {v['population']} matches. These {v['cut']} rank highest", 66, 'lead',
                  'top ranked', 'L9 L17 N3', 'Use one ranking and one cutoff for both columns.',
                  color='secondary', weight=475)
        self.text('selection.2', 'by net USAID prime assistance obligations.', 81.5, 'lead',
                  'top ranked', 'L9 L11 N5', 'Sort by signed prime assistance obligations, largest first.',
                  color='secondary', weight=475)
        self.comparison(v, 'usa', 108, 'of net USAID prime obligations',
                        'Fiscal years '+v['usa_years'], 'L11 N5 N13', 'net_usaid_usd')
        self.line('comparison.rule', 166)
        self.comparison(v, 'gates', 189, 'of listed Gates commitments',
                        'Grants dated '+v['gates_years'], 'L13 N7 N13', 'gates_commitments_usd')
        self.line('foot.rule', 248)
        rows = [
            ('sub.1', f"{v['sub']} of the {v['population']} matched only as subrecipients.", 260,
             'subrecipient_only ranked', 'L5 L26 N133', 'Relationship set is sub alone.', 660, 'ink'),
            ('sub.2', 'They add $'+f"{v['sub_prime']:.0f} in prime obligations. Gates commitments to them count.", 273.2,
             'subrecipient_only ranked', 'N13 N133 N135 L17', 'Sum net prime obligations for this subset. Keep its listed commitments.', 465, 'secondary'),
            ('sub.3', 'The USAID total excludes subaward amounts.', 286.4,
             'ranked', 'L11 N13', 'No subaward dollars are summed.', 465, 'secondary'),
            ('match', f"Names, places and other records support at least {v['floor']} matches.", 303.8,
             'all', 'L5 L7 N9', 'Count all accepted identities, including additional identity decisions.', 465, 'secondary'),
            ('excluded.1', f"Both totals omit the {v['ifc']}.", 317,
             'all excluded ranked', 'L9 N11', 'Remove the unranked organization from both denominators.', 465, 'secondary'),
            ('excluded.2', 'Its USAspending entry includes money for other funds.', 330.2,
             'excluded', 'L9 N11', 'The agency record combines funds.', 465, 'secondary'),
            ('limit.1', 'Neither total shows who was paid, whether one funder', 346.7,
             'ranked', 'N17 L13 L111', 'Neither measure establishes a disbursement or transfer.', 595, 'ink'),
            ('limit.2', 'paid the other or how a recipient used the money.', 359.9,
             'ranked', 'N17 L13 L111', 'The records do not establish use by the recipient.', 595, 'ink'),
        ]
        for name, phrase, y, groups, refs, rule, weight, color in rows:
            self.text(name, phrase, y, 'body', groups, refs, rule, weight=weight, color=color, width=R-L)
        self.text('source', v['source']+'  ·  Gates Foundation grant list, '+v['edition'], 375.4,
                  'source', 'all', DATES, 'Public sources and grant list update date.',
                  color='muted', weight=500, width=R-L)
        return self


def render(out, previews=None):
    values, ledger, totals, notes = calculate(inputs())
    card = Card().assemble(values)
    from check import geometry
    geometry(card.marks, values, totals, notes)
    from statements import claims
    write(out/'claims.tsv', claims(card.marks, values))
    write(out/'organizations.tsv', ledger)
    write(out/'groups.tsv', totals)
    write(out/'elements.tsv', card.marks)
    with (out/'ALT.txt').open('x', encoding='utf8') as f:
        f.write('\n'.join(r['text'] for r in card.marks if r['kind'] == 'text')+'\n')
    with (out/IMAGE).open('xb') as f:
        card.image.save(f, format='PNG', compress_level=4)
    if previews:
        previews.mkdir()
        for w in PREVIEWS:
            thumb = card.image.resize((w, w), Image.Resampling.LANCZOS)
            with (previews/f'summary_{w}.png').open('xb') as f:
                thumb.save(f, format='PNG', compress_level=4)
    print('Rendered', IMAGE, sha(out/IMAGE))
    print('Organizations', len(ledger), 'groups', len(totals), 'elements', len(card.marks))
    return card.marks
