"""Draw the agreement card from the bundled records. See reproduce.py for the CLI."""
import functools
import io
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps, features

sys.path.insert(0, str(Path(__file__).resolve().parent))
from record import ROOT, SUB_ADDRESS, SUB_WORK, CODE, check, amounts, tsv, rows

# Frontier Ledger model card. Font names refer to the bundled OFL variable fonts.
PALETTE = dict(paper='#faf9f5', ink='#141413', text='#4a4843', mute='#77736a',
               line='#e1dcd0', accent='#c96442', rust='#9a3e20')
TYPE = dict(
    kicker=('inter', 79, 640), number=('newsreader', 455, 650),
    finding=('inter', 108, 650), total=('inter', 102, 590),
    body=('inter', 100, 460), heading=('newsreader', 147, 635),
    label=('inter', 93, 450), value=('inter', 96, 620),
    partner=('inter', 100, 580), foot=('inter', 92, 610),
    source=('inter', 77, 490), small=('inter', 81, 570),
)
W, H, M = 3000, 3640, 135
R = W - M
PREVIEWS = (1200,430,390)


@functools.lru_cache(maxsize=None)
def face(role):
    family,size,weight = TYPE[role]
    check(features.check('raqm'), 'Pillow needs libraqm')
    f = ImageFont.truetype(ROOT/'fonts'/(family+'.woff2'), size)
    check(f.getname()[0].lower() == family, role+' font')
    f.set_variation_by_axes([weight,42] if family == 'newsreader' else [14,weight])
    return f


def png(image):
    out = io.BytesIO()
    image.save(out, format='PNG')
    return out.getvalue()


def bounded(box, other):
    x,y,r,b = box
    check(M-6 <= x < r <= R+6 and 0 < y < b < H, f'outside bounds {box}')
    for a,c,d,e in other:
        check(r<=a or d<=x or b<=c or e<=y, f'overlap {box}, {(a,c,d,e)}')


class Page:
    def __init__(self):
        self.im = Image.new('RGB',(W,H),PALETTE['paper'])
        self.draw = ImageDraw.Draw(self.im)
        self.labels = []
        self.boxes = []
        self.marks = []
        self.layers = [('background', (0,0,W,H), 'paper', '', '')]

    def add(self,role,box,text,ref):
        bounded(box,self.boxes)
        self.boxes.append(box)
        self.labels.append((role,*box,text,ref))

    def line(self,y):
        self.layers.append(('rule', (M,y,R,y+4), 'line', '', ''))
        self.draw.rectangle((M,y,R-1,y+3),fill=PALETTE['line'])

    def text(self, role, x, y, text, ref, color='ink', *, end=False, track=0):
        font = face(role)
        parts = list(text) if track else [text]
        widths = [font.getlength(p) for p in parts]
        if end:
            x -= round(sum(widths)+track*(len(parts)-1))
        baseline = y-font.getbbox(text,anchor='ls')[1]
        bounds = []
        for p,width in zip(parts,widths):
            at = (round(x),baseline)
            bounds.append(self.draw.textbbox(at,p,font=font,anchor='ls'))
            self.draw.text(at,p,fill=PALETTE[color],font=font,anchor='ls')
            x += width+track
        x0,y0,x1,y1 = zip(*bounds)
        self.add(role,(min(x0),min(y0),max(x1),max(y1)),text,ref)
        self.layers.append(('text', self.boxes[-1], color, role, len(self.labels)))

    def grid(self, data, y):
        # One record per square, ordered by the date on the report and then ID.
        cols, remain = divmod(len(data),3)
        check(not remain and cols > 1,'grid grouping')
        side,step = 46,65
        region = (M,y,R,y+2*step+side)
        bounded(region,self.boxes)
        self.boxes.append(region)
        for n,item in enumerate(data):
            line, col = divmod(n,cols)
            x = M + round(col*(R-M-side)/(cols-1))
            top = y+line*step
            self.draw.rectangle((x,top,x+side-1,top+side-1),fill=PALETTE['accent'])
            self.layers.append(('square', (x,top,x+side,top+side), 'accent', '', n+1))
            r = item['fields']
            self.marks.append((n+1,x,top,side,r['Sub-Award ID'],r['Sub-Award Date'],
                               f"{r['Sub-Award Amount']}",r[SUB_ADDRESS][CODE],
                               r[SUB_WORK][CODE],item['page'],item['result']))

    def crop(self, page, x, top, name, data):
        # Original RGB crops are retained. A single grayscale conversion removes
        # the sheet's saturated cyan. No word is redrawn. The rule sits below.
        original = Image.open(io.BytesIO(data))
        mono = ImageOps.autocontrast(original.convert('L'))
        paper = ImageOps.colorize(mono,black=PALETTE['ink'],white=PALETTE['paper'])
        size = tuple(round(k*1.25) for k in original.size)
        end,bottom = x+size[0],top+size[1]
        self.add('crop',(x,top,end,bottom+16),name,f'SHEET p. {page}')
        self.layers.append(('crop', (x,top,end,bottom), 'ink', '', len(self.labels)))
        self.layers.append(('underline', (x,bottom+7,end,bottom+16), 'accent', '', len(self.labels)))
        self.im.paste(paper.resize(size,Image.Resampling.LANCZOS),(x,top))
        self.draw.rectangle((x,bottom+7,end-1,bottom+15),fill=PALETTE['accent'])


def compose(prime, batch, extracts):
    count, usd, start, end = amounts(prime,batch)
    sheet = rows(extracts['record/inputs/sheet.tsv'])
    check(sheet[0]['value'] == prime['fain'],'agreement on activity sheet')
    recipient = prime['recipient']
    loc = recipient['location']
    place = prime['place_of_performance']['country_name'].title()
    street = loc['address_line1'].title().removesuffix('Ne')+'NE'
    street += f", {loc['city_name'].title()}, {loc['state_code']}"
    label = recipient['recipient_name']
    partner = sheet[3]['value'].rstrip(',')
    total = f'${usd:,.2f}'
    reports = 'marks.tsv all IDs'
    p = Page()
    t = p.text
    t('kicker',M,96,'USAID   ·   '+sheet[1]['value'].upper(),'PRIME, SHEET p. 97','mute',track=10)
    p.line(222)
    p.layers.append(('accent', (M,312,M+21,834), 'accent', '', ''))
    p.draw.rectangle((M,312,M+20,833),fill=PALETTE['accent'])
    t('number',M+89,324,f'{count} of {prime["subaward_count"]}',reports+', PRIME')
    t('finding',M+89,740,f'reported subgrant IDs carry {place}’s code twice.',reports)
    t('total',M,951,total+' reported under one USAID agreement.',reports+', PRIME','rust')
    p.grid(batch,1150)
    t('body',M,1415,'Each square is one ID with Ukraine (UA) for both the',reports,'text')
    t('body',M,1547,'subrecipient’s address and the place of performance.',reports,'text')
    p.line(1725)
    t('heading',M,1825,'The prime award lists a D.C. address','PRIME')
    for i,(field,value) in enumerate([('Prime recipient',label),('Address',street),
                                        ('Place of performance',place)]):
        y = 2045+i*168
        t('label',M,y,field,'PRIME','text')
        t('value',R,y,value,'PRIME','rust' if i==2 else 'ink',end=True)
        p.line(y+128)
    t('partner',M,2610,f'USAID names {partner} as the implementing partner.','SHEET pp. 96–97')
    right = R-600
    t('small',M,2775,'USAID activity sheet, p. 96','SHEET p. 96','text')
    t('small',right,2775,'p. 97','SHEET p. 97','text')
    p.crop(96,M,2885,sheet[2]['value'],extracts['record/inputs/sheet-p96.png'])
    p.crop(97,right,2885,sheet[3]['value'],extracts['record/inputs/sheet-p97.png'])
    p.line(3150)
    t('foot',M,3225,'These reports don’t show how much was paid or',reports,'text')
    t('foot',M,3345,'whether they cover all the program’s subgrants.',
      reports+', REVIEW p. 72','text')
    t('source',M,3488,f'USAspending · {prime["fain"]} · Subgrant dates {start.year}–{end.year}',
      reports+', PRIME','mute')
    alt = (f"USAID’s {sheet[1]['value']}. In the saved USAspending reports for agreement "
           f"{prime['fain']}, {count} of {prime['subaward_count']} distinct reported subgrant "
           f"IDs carry UA (Ukraine) for both the subrecipient’s address and the place of "
           f"performance. Each square stands for one ID. The reported subgrants total {total}. "
           f"The subaward dates run from {start.isoformat()} to {end.isoformat()}. "
           f"The prime award lists {label} at {street} and gives {place} as the place of "
           f"performance. The USAID activity sheet names {partner} as implementing partner "
           f"on pages 96 and 97. The Washington address is attached to the generic listing. "
           f"The reports do not establish how much was paid or whether every subgrant is included.\n")
    return p, alt


def render(prime, batch, extracts):
    page, alt = compose(prime, batch, extracts)
    result = {
        'card.png':png(page.im),
        'ALT.txt':alt.encode(),
        'marks.tsv':tsv(('square','left','top','size','reported_ID','date','reported_USD',
                         'address_country','performance_country','source','result'),page.marks),
        'record/labels.tsv':tsv(('role','left','top','right','bottom','text','source'),page.labels),
    }
    for width in PREVIEWS:
        result[f'card-{width}.png'] = png(page.im.resize((width,round(width*H/W)),
                                                          Image.Resampling.LANCZOS))
    return result, page.layers
