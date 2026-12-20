"""Exercise the correspondence between the labels, values, source rows and geometry.
Mutations are in memory. An exception outside the expected finding is a failure.
"""
import sys
from pathlib import Path
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import read, read_record, structure, dimensions, validate_rank, recipients, ENTRY, need, Finding
from build import paint
from claims import verify

CASES=[
    ('denominator','1.amt1','text','$26.85B of $54.22B','Use the commitments including the IFC'),
    ('date range','2.table.uyear','text','FY2001–2026','Add a fiscal year'),
    ('recipient name','1.row.ORG:R0002.label','text','World Food Program','Change the name of the second recipient'),
    ('bank name','1.row.CH:R0001-C3.label','text','Research awards','Omit CGAP from the seven-award subtotal'),
    ('Ukraine name','1.row.CH:R0001-C1.label','text','Ukraine transfer','Give the Ukraine line an unsupported description'),
    ('government qualification','4.owner.2','text','Each label shows what was done.','Change a required sentence'),
    ('withheld denominator','4.withheld.1','text','USAspending lists $153.57B on the linked awards.','Put the partner-name rate against the other government total'),
    ('withheld source','4.withheld.2','record_ids','S:withheld | CUT:withheld','Omit the linked amount from the partner-name evidence'),
    ('negative sign','3.SIGN:negative:net','text','$433,309','Lose the negative sign'),
    ('small category','4.c9.all','text','0%','Round the positive Multi-sector comparison to zero'),
    ('obsolete wording','3.source','text','Reference to Dec. 6.','Restore the old reference'),
    ('missing mark','2.row.ORG:R0015.rank','drop','','Omit a rank'),
    ('source reference','2.row.ORG:R0016.label','record_ids','DROPPED','Supply a missing source key'),
    ('unsupported number','3.SIGN:positive:n','text','452','Change the count of positive balances'),
    ('bar length','1.row.ORG:R0003.usaid.value','right','1939','Make the direct Global Fund bar too long'),
    ('font floor','4.coverage.1','px','69','Reduce an explanation below the type floor'),
    ('bounds','2.page','right','3022','Place a page number outside the image'),
    ('straight quotation marks','3.foot.balance.1','text','\u201cBalance\u201d','Add curly quotation marks'),
    ('palette','1.kicker','colour','#000000','Use a color outside the figure palette'),
    ('printed qualification','1.foot.unicef.3','text','a separate body.','Omit the U.S. fund from the remaining matches'),
    ('scope statement','2.foot.dates.3','text','committed total is dated before January 2000.','Shift the pre-period boundary'),
    ('printed qualification','4.diff.4','text','The government lists food aid in both.','Lose the Title II distinction'),
    ('match method','1.method','text','Match by name only.','Omit the place comparison'),
    ('sector wording','4.c3.gloss','text','Part of Economic Development and budget support','Turn the sector name into an unsupported description'),
    ('offices','2.foot.who.1','text','The list includes 14 World Health Organization offices.','Misstate the separate WHO entries'),
    ('overlap','4.health.numeral','right','920','Collide the count with its explanation')]
EXTRA=[
    ('shape','Restore the old tall first image'),
    ('claim support','Use an unsupported dollar amount in a factual statement'),
    ('IFC exclusion','Give the held organization a rank'),
    ('numeric replay','Change a printed number and compare the resulting pixels')]

def fault(name,action):
    try: action()
    except Finding as ex:
        if ex.name==name: return
        raise AssertionError(f'Expected {name}, got {ex}') from ex
    raise AssertionError(f'Missed {name}')

def run(root):
    records=read_record(root)
    plan=list(read(root/'record/drawing.tsv'))
    marks=list(read(root/'elements.tsv'))
    structure(marks,records,plan)
    for code,k,col,v,desc in CASES:
        rows=[r.copy() for r in marks]
        r=next(item for item in rows if item['element']==k)
        if col=='drop': rows.remove(r)
        else: r[col]=v
        fault(code,lambda:structure(rows,records,plan))
    fault('shape',lambda:dimensions((3000,4023)))
    claims=list(read(root/'claims.tsv'))
    c=next(r for r in claims if r['claim_id']=='F17')
    for field in ['claim','numbers_and_names']: c[field]=c[field].replace('$17.02B','$99.11B')
    fault('claim support',lambda:verify(claims,root))
    org,matches,ranks=recipients(ENTRY/'record/inputs',root)
    org['R0021']['rank_fy_span']='21'
    fault('IFC exclusion',lambda:validate_rank(org,matches,ranks))
    # An ink check on an actual recomposition. The source files remain unchanged.
    rows=[r.copy() for r in plan if r['image']=='ranked_roster_1_of_4.png']
    before=next(r for r in rows if r['element']=='1.share0.numeral')
    need(before['text']=='90.4%','numeric source')
    before['text']='99.4%'
    image,ledger=paint(rows)
    from PIL import Image
    with Image.open(root/'ranked_roster_1_of_4.png') as original:
        box=tuple(int(before[f]) for f in ('left','top','right','bottom'))
        need(image.crop(box).tobytes()!=original.crop(box).tobytes(),'numeric replay')
    need(next(r['text'] for r in ledger if r['element']=='1.share0.numeral')=='99.4%','numeric replay label')
    print('Deliberate faults detected',len(CASES)+len(EXTRA))

def report():
    return '\n'.join(f'{i}. {desc}.' for i,desc in enumerate([r[-1] for r in CASES+EXTRA],1))

if __name__=='__main__':
    if sys.argv[1:]==['--list']: print(report())
    elif len(sys.argv)==2: run(Path(sys.argv[1]))
    else: raise SystemExit('Use --list or the entry folder')
