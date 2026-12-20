"""Read back every mark, recompute the numerical statements, and trace each mark to the drawing and data.
A failed test has a short name. Test cases count a fault as detected only under the expected name.
"""
import argparse
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
import csv, hashlib, math, re, sys
from PIL import Image, ImageColor
sys.path.insert(0,str(Path(__file__).resolve().parent))
from details import ENTRY, read, write, COLS, MACRO, column, USAID, GATES

class Finding(Exception):
    def __init__(self,name,where=''):
        self.name=name
        super().__init__(f'{name} {where}')

def need(ok,name,where=''):
    if not ok: raise Finding(name,where)

def usd(v):
    a=abs(D(v))
    n=f'{a:,.0f}'
    if a>=1000000000: n=format(a/1000000000,'.2f')+'B'
    elif a>=1000000: n=format(a/1000000,'.1f')+'M'
    return ('−$' if D(v)<0 else '$')+n

def pct(part,whole):
    return f'{D(part)/D(whole)*100:.1f}%'

def tokens(s):
    return set(re.findall(r'\d+(?:,\d{3})*(?:\.\d+)?',s))

def documentation(source):
    values=set()
    for s in source:
        values.update(tokens(str(s)))
        if re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?',str(s)):
            values.update(tokens(usd(s)))
            if D(s)%1==0: values.add(str(D(s).quantize(D(1))))
    return values

def read_record(root):
    data=[r for n in ('record','additional') for r in read(root/f'record/{n}.tsv')]
    byid={r['id']:r for r in data}
    need(len(byid)==len(data),'record id')
    return byid

def recipients(source,root):
    org={r['row_id']:r for r in read(source/'ORG_CATEGORY_checked.tsv')}
    matches={r['row_id']:r for r in read(root/'record/matched_organisations.tsv')}
    ranks=sorted([r for r in org.values() if r['rank_fy_span']],key=lambda r:int(r['rank_fy_span']))
    validate_rank(org,matches,ranks)
    return org,matches,ranks

def validate_rank(org,matches,ranks):
    need(len(matches)==848 and set(matches)=={r['row_id'] for r in ranks}|{'R0021'},'match population')
    need([int(r['rank_fy_span']) for r in ranks]==list(range(1,848)),'ranking sequence')
    need(not org['R0021']['rank_fy_span'] and org['R0021']['in_totals']=='no','IFC exclusion')
    previous=D('Infinity')
    for r in ranks:
        k=r['row_id']
        need(D(r[USAID])<=previous,'net order',k)
        previous=D(r[USAID])
    for k,r in matches.items():
        q=org[k]
        need(q['rank_fy_span']==r['rank_by_usaid_fy2001_2025'],'rank input',k)
        need(q['gates_ids']==r['gates_ids'] and q['name_on_gates_list']==r['name_on_gates_list'],'matched name',k)
        need(D(q[USAID])==D(r['usaid_prime_obligations_fy2001_2025_usd']),'prime amount',k)
        need(D(q[GATES])==D(r['gates_committed_usd'])==D(r['gates_committed_usd_sum_of_ids']),'Gates amount',k)
    need({k for k,r in matches.items() if r['match_grade']!='A'}=={'R0002','R0008','R0012','R0032'},'special identities')
    need(sum(D(r[USAID]) for r in ranks)==sum(D(r[USAID]) for r in org.values() if r['in_totals']=='yes'),'one bank')
    need(sum(D(r[USAID]) for r in ranks if int(r['rank_fy_span'])>40)==D('17024898951.81'),'remainder obligations')
    need(sum(D(r[GATES]) for r in ranks if int(r['rank_fy_span'])>40)==D('27324156971'),'remainder commitments')

def check_bank(source,org):
    acts=list(read(source/'BANK_ALL_YEARS_TRANSACTIONS.tsv'))
    brief=list(read(source/'BANK_ALL_YEARS_AWARDS.tsv'))
    old=list(read(source/'BANK_SEVEN_TRANSACTIONS.tsv'))
    need([r for r in acts if int(r['fy'])>=2007]==old,'archive subset')
    need(len(acts)==len({r['transaction_key'] for r in acts})==91,'bank actions')
    allowed=[r for r in acts if r['counts_in_bank']=='yes']
    need(len(allowed)==77 and all(r['recipient_name']=='INTERNATIONAL BANK FOR RECONSTRUCTION AND DEVELOPMENT' for r in allowed),'bank recipient')
    need(any(r['fy']=='2004' and D(r['obligations'])==0 for r in allowed),'zero action')
    need({r['transaction_key'][-4:] for r in allowed if r['award']=='AIDAEGG000700006'}=={'0002','0005'},'CGAP exclusions')
    for group,expected,n in [('Research',D('1882199305'),64),('CGAP',D('5280000'),13)]:
        codes={r['award'] for r in brief if r['group']==group}
        group_rows=[r for r in allowed if r['award'] in codes]
        need(len(group_rows)==n and sum(D(r['obligations']) for r in group_rows)==expected,'CGAP group',group)
    for a in brief:
        items=[r for r in allowed if r['award']==a['award']]
        need(len(items)==int(a['actions']) and sum(D(r['obligations']) for r in items)==D(a['ibrd_obligations_usd']),'award split',a['award'])
        need(any(r['transaction_key']==a['transaction_key'] and a['source_text'] in (r['base_description'],r['description']) for r in items),'record excerpt',a['award'])
    held=org['R0001-C3']
    need(D(held[USAID])==D('1887479305') and D(held['usas_span_awards_found_in_fa'])==D('1882499305') and D(held['reached_share_of_usas_span_pct'])==D('99.7'),'CGAP linked')
    need(D(org['R0027']['fa_reached_obligations_span'])==D('1251688642') and D(org['R0027']['fa_health'])==D('1250459999.24'),'UNAIDS correction')
    variants=list(read(source/'OECD_VARIANTS.tsv'))
    need({r['award'] for r in variants}=={'AIDAFRIO1200003','AID514G1200001'} and len(variants)==2,'OECD awards')
    need(all(r['country']=='FRA' and r['uei']=='EEGWTBHFNYA4' and r['duns']=='132220443' and r['prior_name']==r['recipient_name'].replace('ORGANISATION','ORGANIZATION') for r in variants),'OECD identity')
    return len(acts)

def check_sub(source):
    pages=list(read(source/'SUBAWARD_PAGES.tsv'))
    sub=list(read(source/'SUBRECIPIENTS.tsv'))
    units=list(read(source/'USASPENDING_UNITS.tsv'))
    need(len(pages)==484 and sum(int(r['rows']) for r in pages)==47297,'page inventory')
    need(len(sub)==704 and {(r['unit'],r['country_code'],r['row_id']) for r in sub}=={(r['recipient_unit'],r['country_code'],r['row_id']) for r in units if r['relationship']=='sub'},'subrecipient census')
    loc={p['source_id']:int(p['rows']) for p in pages}
    need(all(1<=int(r['result_position'])<=loc.get(r['source_id'],0) for r in sub),'subrecipient row')
    return {r['row_id'] for r in units if r['relationship']=='sub'}-{r['row_id'] for r in units if r['relationship']=='prime'}

def numeric_claims(root,org,ranks,detail,marks,sub):
    get=lambda key:marks[key]['text']
    total=lambda segment,c:sum(D(r[c]) for r in segment)
    check=lambda key,v:need(get(key)==str(v),'number',key+' expected '+str(v))
    for i,c in enumerate([USAID,GATES]):
        top=total(ranks[:40],c)
        allnet=total(ranks,c)
        check(f'1.share{i}.numeral',pct(top,allnet))
        check(f'1.amt{i}',usd(top)+' of '+usd(allnet))
        check('3.other.'+('total' if i==0 else 'grants'),usd(total(ranks[40:],c)))
    need(total(ranks,USAID)==D('177296189988.42') and total(ranks,GATES)==D('54171100347'),'matched totals')
    need(total(ranks[:40],USAID)==D('160271291036.61') and total(ranks[:40],GATES)==D('26846943376'),'largest 40')
    greater=[r for r in ranks[:40] if D(r[GATES])>D(r[USAID])]
    check('2.larger.numeral',len(greater))
    for i,r in enumerate(greater):
        check(f'2.larger.u{i}',usd(r[USAID]))
        check(f'2.larger.g{i}',usd(r[GATES]))
        check(f'2.larger.n{i}',r['name_on_gates_list'])
    for name,op in [('positive',lambda x:x>0),('zero',lambda x:x==0),('negative',lambda x:x<0)]:
        seg=[r for r in ranks[40:] if op(D(r[USAID]))]
        check(f'3.SIGN:{name}:n',len(seg))
        check(f'3.SIGN:{name}:net',usd(total(seg,USAID)))
        check(f'3.SIGN:{name}:grants',usd(total(seg,GATES)))
        if name=='zero':
            need(len(sub)==339 and len(seg)==350 and sub.issubset({r['row_id'] for r in seg}),'zero subset')
            need(tokens(get('3.foot.subs.1'))=={str(len(sub)),str(len(seg))},'zero label')
    need(len(detail)==45 and [r['row_id'] for r in detail[:40]]==[r['row_id'] for r in ranks[:40]],'detail order')
    counts=Counter()
    for n,r in enumerate(detail):
        k=r['row_id']
        base=org[k]
        channel=n>=40
        page=1 if n<10 or channel else 2 if n<25 else 3
        key=f'{page}.row.'+('CH:' if channel else 'ORG:')+k
        check(key+'.usaid',usd(base[USAID]))
        check(key+'.gates','—' if channel else usd(base[GATES]))
        if not channel:
            check(key+'.rank',n+1)
            counts[max(COLS,key=lambda c:D(base[column(c)]))]+=1
        if n==11:
            label=get(key+'.label1')+' '+get(key+'.label2')
        elif n==20:
            label=get(key+'.label1')+' / '+get(key+'.label2').removeprefix('(also ').removesuffix(')')
        else: label=get(key+'.label')
        need(label==r['name_or_component'],'actor',k)
        if k=='R0001-C3': need(label=='Research and CGAP awards','CGAP caption')
        if k=='R0001-C1': need(label=='Three awards for Ukraine','Ukraine caption')
        need(D(r['share_linked_pct'])==D(base['reached_share_of_usas_span_pct']),'coverage',k)
        for c in COLS:
            need(D(r[c+' USD'])==D(base[column(c)]) and r[c+' pct']+'%'==pct(base[column(c)],base['fa_reached_obligations_span']),'category table',k)
    cat_rows=list(read(ENTRY/'record/inputs/TOTALS_checked.tsv'))
    groups={}
    for g in ('shared_848','all_usaid_managed'):
        groups[g]={r['line'].split(' (budget support')[0]:D(r['obligations']) for r in cat_rows if r['group']==g}
    check('4.health.numeral',counts['Health'])
    need(str(counts['Humanitarian Assistance']) in tokens(get('4.health.desc3')),'humanitarian count')
    for j,label in enumerate((COLS[0],COLS[1],COLS[2],MACRO,*COLS[3:])):
        check(f'4.c{j}.label',label)
        if label!=MACRO: check(f'4.c{j}.led',counts[label])
        for g,ext in [('shared_848','match'),('all_usaid_managed','all')]:
            cells=groups[g]
            amount=cells[label]
            den=next(v for k,v in cells.items() if k.startswith('TOTAL'))
            rate=pct(amount,den)
            check(f'4.c{j}.{ext}','0%' if not amount else '<0.1%' if rate=='0.0%' else rate)
    check('4.guide.at',usd(groups['shared_848']['TOTAL reached by award number']))
    check('4.guide.bt',usd(groups['all_usaid_managed']['TOTAL']))
    need(len([r for r in detail[:40] if D(r['share_linked_pct'])<75])==8,'coverage below 75')
    need(sum(counts.values())==40 and counts['Health']==23 and counts['Humanitarian Assistance']==13,'category leaders')

def dimensions(pair):
    w,h=pair
    need(w>0 and h>0 and h*4<=w*5,'shape')
    need((w,h)==(3000,3720),'canvas')

def rect(r):
    return tuple(int(r[k]) for k in ('left','top','right','bottom'))

def structure(marklist,records,plan):
    byid={r['element']:r for r in marklist}
    need(len(marklist)==len(byid),'duplicate mark')
    need([r['element'] for r in plan]==list(byid),'missing mark')
    need(len([r for r in marklist if r['kind']=='bar'])==47,'bar count')
    need(len([r for r in marklist if r['element'].endswith('.rank') and '.row.' in r['element']])==40,'rank count')
    need('1.row.ORG:R0001.usaid.value' not in byid,'parent bar')
    get=lambda key:byid[key]['text']
    body=' '.join(r['text'] for r in marklist if r['kind']=='text')
    need(not re.search(r'\b621\b|Dec(?:ember|\.)? 6\b|Benz|CGIAR fund|Ukraine government budget|paid to|grade A only|all 807 received',body,re.I),'obsolete wording')
    need(not re.search(r'[\u2018\u2019\u201c\u201d]',body),'straight quotation marks')
    need(not re.search(r'\b[RGP]\d{4,}|\.tsv\b|\.csv\b|\.png\b|\.json\b',body),'visible internal label')
    s=' '.join(records[k]['value'] for k in ('S:section5','S:joined'))
    need(s in body and get('4.withheld.2')==records['S:withheld']['value'],'government qualification')
    linked='STRIP:shared:TOTAL reached by award number:usd'
    context='ForeignAssistance.gov lists '+usd(records[linked]['value'])+' on the linked awards.'
    need(get('4.withheld.1')==context and context+' '+get('4.withheld.2') in body,'withheld denominator')
    need(linked in byid['4.withheld.2']['record_ids'] and records['CUT:withheld']['value']+'%' in get('4.withheld.2'),'withheld source')
    need(records['S:program_support_gloss']['value'] in body and 'Part of Economic Development' in body,'sector gloss')
    for n in (1,2,3):
        need(get(f'{n}.method')==records['S:gates_src']['value'],'match method')
    for key in ['obligation','twofunders','floor','floors','owner_spans','owner_pre2000','owner_unicef','gates_unicef_807','owner_mercy','twofa','titleII']:
        need(body.count(records['S:'+key]['value'])==1,'printed qualification',key)
    for phrase in ["is drawn only as its channels, by award.",'is held out', 'not reached by award number',
                   'Gates Foundation: grants dated 1994 to 2026 (its list as updated Dec. 1, 2026)',
                   "$851,403,951 of the 848's committed total is dated before October 2000."]:
        need(body.count(phrase)==1,'scope statement',phrase)
    need('budget support' not in body.lower() and 'government budget' not in body.lower(),'sector wording')
    need(get('1.row.CH:R0001-C3.label')=='Research and CGAP awards','bank name')
    need(get('1.row.CH:R0001-C1.label')=='Three awards for Ukraine','Ukraine name')
    need(get('1.row.ORG:R0002.label')=='World Food Programme','recipient name')
    need(get('1.amt0')=='$160.27B of $177.30B' and get('1.amt1')=='$26.85B of $54.17B','denominator')
    need(get('3.SIGN:negative:net')=='−$433,309','negative sign')
    need(get('4.c9.all')=='<0.1%' and get('4.c9.match')=='0%','small category')
    for i in (1,2,3):
        need(get(f'{i}.table.uyear')=='FY2001–2025' and get(f'{i}.table.gyear')=='1994–2026','date range')
        need(get(f'{i}.source')=='USAspending.gov  ·  Gates Foundation grant list, Dec. 1, 2026','source caption')
    need('FY2001–2025' in get('4.guide.a'),'category period')
    need(get('4.missing').startswith('13.4%'),'category coverage')
    need(get('1.table.rank')=='Ranks 1–10 of the top 40' and get('2.table.rank')=='Ranks 11–25 of the top 40' and get('3.table.rank')=='Ranks 26–40 of the top 40','rank spans')
    who=records['GRANTS:WHO']['value']
    offices=records['GRANTS:WHO_offices']['value']
    need(usd(who) in get('2.foot.who.1') and offices in get('2.foot.who.1'),'offices')
    need(D(records['GRANTS:earlier_total']['value'])==D('851403951'),'date boundary')
    need(D(records['GRANTS:UNICEF']['value'])==D(records['ORG:R0007:gates']['value']),'UNICEF headquarters')
    need(D(records['GRANTS:USfund']['value'])==D(records['OTHER:USfund:grants']['value']),'US Fund')
    need(all(int(records['OTHER:'+k+':rank']['value'])>40 for k in ['USfund','IDA']),'remaining grantees')
    need(len({get(f'{i}.kicker') for i in range(1,5)})==1,'subject')
    need([get(f'{i}.page') for i in range(1,5)]==[f'{i} / 4' for i in range(1,5)],'page order')
    palette={'#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#eeebe2','#c96442','#9a3e20'}
    traces=[]
    widths={}
    for row in marklist:
        k=row['element']
        need(row['image']==f'ranked_roster_{k[0]}_of_4.png','image order',k)
        sources=row['record_ids'].split(' | ') if row['record_ids'] else []
        need(set(sources)<=records.keys(),'source reference',k)
        need(row['colour'] in palette,'palette',k)
        x,y,r,b=rect(row)
        need(0<=x<r<=3000 and 0<=y<b<=3720,'bounds',k)
        if row['kind']=='text':
            need(int(row['px'])>=70,'font floor',k)
            need(bool(sources) or k.endswith('.page'),'text evidence',k)
            need(row['font'] in ('inter.woff2','newsreader.woff2'),'typeface',k)
            if not k.endswith('.page'):
                supported=documentation([records[z]['value'] for z in sources])
                if k=='4.c9.all':
                    # The published one-decimal share rounds down to zero. The actual numerator is positive.
                    tiny=D(records['STRIP:all:Multi-sector:usd']['value'])*100/D(records['STRIP:all:TOTAL:usd']['value'])
                    need(0<tiny<D('0.1'),'small category interval')
                    supported.add('0.1')
                unsupported=tokens(row['text'])-supported
                need(not unsupported,'unsupported number',k+' '+str(unsupported))
            for other in marklist:
                if other['image']!=row['image'] or other['kind']=='background' or other is row: continue
                a,c,d,e=rect(other)
                need(min(d,r)<=max(x,a) or min(e,b)<=max(c,y),'overlap',k+' '+other['element'])
            reason='Text and support correspond to the drawing record'
        elif row['kind']=='bar':
            tk=k.removesuffix('.value')+'.track'
            track=byid[tk]
            x0,_,x1,_=rect(track)
            need(x==x0 and r<=x1,'bar origin',k)
            amount=D(row['text'])
            scale=D(track['text'])
            need(D(records[sources[0]]['value'])==amount and scale==D(records[track['record_ids']]['value']),'bar amount',k)
            need(abs(float(amount/scale)*(x1-x0)-(r-x))<=1.1,'bar length',k)
            if '.row.' in k:
                need(scale==D('34216335664.78'),'bar scale',k)
                widths[k]=r-x
            else:
                need(scale==807,'sign denominator',k)
            reason='Linear length from zero on the stated scale'
        elif row['kind']=='track':
            need(row['text']==records[sources[0]]['value'],'track endpoint',k)
            reason='Reference value for the bar'
        else: reason='Page furniture or indentation'
        traces.append(dict(image=row['image'],element=k,kind=row['kind'],printed=row['text'],record_ids=row['record_ids'],
                          evidence=' || '.join(' / '.join(records[z][f] for f in ('source_file','source_row','source_column')) for z in sources),
                          check=reason))
    need(max(widths,key=widths.get)=='1.row.ORG:R0002.usaid.value','longest bar')
    for expected,actual in zip(plan,marklist):
        need(all(expected[k]==v for k,v in actual.items()),'drawing difference',actual['element'])
    return traces

def readback(root,marks):
    inspected=0
    for name in sorted({x['image'] for x in marks}):
        with Image.open(root/name) as image:
            dimensions(image.size)
            need(image.mode=='RGB','image mode',name)
            image.load()
            for m in [x for x in marks if x['image']==name]:
                x,t,r,b=rect(m)
                if m['kind']=='text':
                    l,h=image.crop((x,t,r,b)).getextrema()[0]
                    need(h-l>20,'missing ink',m['element'])
                elif m['kind']=='bar':
                    need(image.getpixel(((x+r-1)//2,(t+b-1)//2))==ImageColor.getrgb(m['colour']),'bar ink',m['element'])
                inspected+=1
    return inspected

def validate(root,output=None):
    inp=ENTRY/'record/inputs'
    from separate_names import validate_names
    validate_names(list(read(inp/'SEPARATE_NAMES.tsv')))
    org,matches,ranks=recipients(inp,root)
    n=check_bank(inp,org)
    sub=check_sub(inp)
    records=read_record(root)
    plan=list(read(root/'record/drawing.tsv'))
    marklist=list(read(root/'elements.tsv'))
    traces=structure(marklist,records,plan)
    numeric_claims(root,org,ranks,list(read(root/'record/categories_by_rank.tsv')),{r['element']:r for r in marklist},sub)
    inspected=readback(root,marklist)
    need(len(traces)==inspected,'ink inventory')
    if output is not None: write(output,traces)
    print(f'Rank check passed for {len(ranks)} of {len(matches)} matches. IBRD evidence includes {n} actions across seven awards.')
    print(f'Mark check passed for {len(traces)} marks including {sum(t["kind"]=="text" for t in traces)} text elements and {sum(t["kind"]=="bar" for t in traces)} bars.')
    return traces

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--evidence',type=Path)
    args=p.parse_args()
    try: validate(args.root,args.evidence)
    except Finding as exc: raise SystemExit(str(exc))
