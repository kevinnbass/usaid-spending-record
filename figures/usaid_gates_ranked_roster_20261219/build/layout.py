"""Compose the four pictures as a table of source-linked drawing instructions."""
import argparse
from decimal import Decimal as D
from functools import lru_cache
from pathlib import Path
import re, sys
from PIL import ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
from details import read,ENTRY,money,write,COLS,MACRO

STYLE=dict(paper='#faf9f5',ink='#141413',secondary='#4a4843',muted='#77736a',rule='#e1dcd0',
           panel='#eeebe2',accent='#c96442',warm='#9a3e20',serif='newsreader.woff2',sans='inter.woff2',
           kicker=9.35,headline=25,number=31,body=11.25,small=9.55,serif_weight=650,
           width=3000,height=3720,left=17,right=373)
FILES=['ranked_roster_'+str(i)+'_of_4.png' for i in range(1,5)]
W,H=STYLE['width'],STYLE['height']
L,R=STYLE['left'],STYLE['right']
S=W/390
XUSA,XG=307,R
NAME=35
KEY='SOURCE:USAID|SOURCE:Gates'
PERIOD='DATES:USAID|DATES:Gates'
SCOPE='WHOLE:n_orgs|WHOLE:n_drawn|CUT:top|LABEL:IFC'
USAID='SOURCE:USAID|DATES:USAID|S:obligation'
GATES='SOURCE:Gates|DATES:Gates|S:obligation'
MASTER='ORG:R0002:total'
BOTH='WHOLE:usas|WHOLE:gates_drawn'
def px(x): return round(x*S)

@lru_cache(None)
def font(face,sz,weight):
    f=ImageFont.truetype(str(ENTRY/'fonts'/STYLE[face]),sz,layout_engine=ImageFont.Layout.RAQM)
    axes=f.get_variation_axes()
    assert len(axes)==2
    f.set_variation_by_axes([weight,32] if face=='serif' else [14,weight])
    return f

def overlap(a,b):
    return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])

class Page:
    def __init__(self,n,v,order):
        self.n=n
        self.v=v
        self.order=order
        self.elements=[]
        self.ids=set()
        self.errors=[]
        self.rect('paper',0,0,390,H/S,'paper',kind='background')
        self.text('kicker','USAID AND THE GATES FOUNDATION',L,15.2,STYLE['kicker'],600,'muted',KEY,tracking=1.10)
        self.text('page',f'{n} / {len(FILES)}',R,15.2,STYLE['kicker'],600,'muted',right=True)
        self.line('mast',25)
    def add(self,id,kind,value,box,color,refs='',face='',sz='',weight='',aux=''):
        key=f'{self.n}.{id}'
        assert key not in self.ids,key
        self.ids.add(key)
        sources=list(dict.fromkeys(k for k in refs.split('|') if k))
        missing=set(sources)-self.v.keys()
        assert not missing,(key,missing)
        l,t,r,b=box
        if not (0<=l<r<=W and 0<=t<b<=H):
            self.errors.append(f'extent {key} {box} {value}')
        if kind=='text':
            if sz<70: self.errors.append(f'type {sz} {key}')
            if l<px(L-1.2) or r>px(R+1.2): self.errors.append(f'margin {key} {l/S:.1f} {r/S:.1f} {value}')
        self.elements.append(dict(image=FILES[self.n-1],element=key,kind=kind,text=str(value),record_ids=' | '.join(sources),
                                left=l,top=t,right=r,bottom=b,colour=STYLE[color],font=face,px=sz,weight=weight,derivation=aux,x_origin='',baseline='',glyph_offsets=''))
    def rect(self,id,x,y,w,h,color,refs='',kind='rule',value='',aux=''):
        l,t=px(x),px(y)
        r,b=px(x+w),px(y+h)
        if not r>l and kind=='bar': raise ValueError((id,'invisible'))
        self.add(id,kind,value,(l,t,r,b),color,refs,aux=aux)
    def line(self,id,y,x=L,end=R):
        self.rect(id,x,y,end-x,0.456,'rule')
    def bar(self,id,x,y,width,height,amount,base,color='ink'):
        val=D(self.v[amount])
        den=D(self.v[base])
        assert 0<val<=den,(amount,base)
        self.rect(id+'.track',x,y+height/2-.235,width,.47,'rule',base,'track',self.v[base],'Linear scale from zero to '+base)
        self.rect(id+'.value',x,y,width*float(val/den),height,color,amount+'|'+base,'bar',self.v[amount],f'{width} * {amount} / {base}')
    def text(self,id,s,x,y,size=None,weight=400,color='ink',refs='',*,face='sans',right=False,limit=None,tracking=0,baseline=None,aux=''):
        s=str(s)
        sz=px(size or STYLE['body'])
        feat=['tnum'] if face=='sans' else []
        while True:
            f=font(face,sz,weight)
            if tracking:
                starts=[round(sum(f.getlength(c)+tracking*S for c in s[:i])) for i in range(len(s))]
                bounds=[f.getbbox(c,anchor='ls') for c in s]
                box=(bounds[0][0],min(b[1] for b in bounds),starts[-1]+bounds[-1][2],max(b[3] for b in bounds))
            else: box=f.getbbox(s,anchor='ls',features=feat)
            if limit is None or box[2]-box[0]<=px(limit) or sz<=70: break
            sz-=1
        if limit and box[2]-box[0]>px(limit): self.errors.append(f'width {id} {(box[2]-box[0])/S:.1f} > {limit} {s}')
        if baseline is not None: base=px(baseline)
        elif face=='serif': base=round(px(y)-(box[1]+box[3])/2)
        else: base=round(px(y)-f.getbbox('H',anchor='ls')[1]/2)
        ox=px(x)-box[2] if right else px(x)
        self.add(id,'text',s,(ox+box[0],base+box[1],ox+box[2],base+box[3]),color,refs,STYLE[face],sz,weight,aux)
        self.elements[-1].update(x_origin=ox,baseline=base,glyph_offsets=' '.join(map(str,starts)) if tracking else '')
    def wrap(self,id,s,y,size,dy,refs,color='secondary',weight=400,width=R-L):
        f=font('sans',px(size),weight)
        lines=[]
        current=''
        for w in s.split():
            combine=(current+' '+w).strip()
            if f.getlength(combine,features=['tnum'])<=px(width): current=combine
            else: lines.append(current);current=w
        if current: lines.append(current)
        # Keep a whole phrase with a short last line when the same rows can carry it.
        for i in range(len(lines)-1,0,-1):
            prev=lines[i-1].split()
            while len(prev)>1 and f.getlength(lines[i],features=['tnum'])<px(width*.58):
                candidate=prev[-1]+' '+lines[i]
                if f.getlength(candidate,features=['tnum'])>px(width):break
                if f.getlength(' '.join(prev[:-1]),features=['tnum'])<px(width*.52):break
                lines[i]=candidate
                prev.pop()
                lines[i-1]=' '.join(prev)
        for i,line in enumerate(lines):
            self.text(id+f'.{i+1}',line,L,y+i*dy,size,weight,color,refs)
        return y+len(lines)*dy
    def title(self,s,refs):
        self.text('title',s,L,41.8,STYLE['headline'],STYLE['serif_weight'],'ink',refs,face='serif',limit=R-L)
    def subtitle(self,s,refs):
        self.text('sub',s,L,61.0,11.2,450,'secondary',refs,limit=R-L)
    def big(self,id,s,x,y,refs,size=31):
        self.rect(id+'.accent',x,y-size*.42,2.6,size*.85,'accent',refs,'accent')
        self.text(id+'.numeral',s,x+9,y,size,STYLE['serif_weight'],'ink',refs,face='serif')
    def rowkey(self,n):
        return 'ORG:'+self.order[n-1]
    def tablehead(self,y,lo,hi):
        refs='|'.join([self.rowkey(lo)+':rank',self.rowkey(hi)+':rank',SCOPE])
        self.line('table.top',y-10)
        self.text('table.rank',f'Ranks {lo}–{hi} of the top '+self.v['CUT:top'],L,y,10.5,700,'ink',refs)
        self.text('table.guide','Bars show net USAID obligations',L,y+11.3,9.45,450,'secondary',USAID)
        self.text('table.usaid','USAID',XUSA,y,10.5,700,'ink',USAID,right=True)
        self.text('table.gates','Gates',XG,y,10.5,700,'ink',GATES,right=True)
        self.text('table.uyear',self.v['DATES:USAID'],XUSA,y+11.3,9.35,500,'secondary',USAID,right=True)
        self.text('table.gyear',self.v['DATES:Gates'],XG,y+11.3,9.35,500,'secondary',GATES,right=True)
        self.line('table.head',y+19)
    def row(self,n,y,step,channel=False):
        key='CH:R0001-C'+str(n) if channel else self.rowkey(n)
        ident='row.'+key
        isbank=(n==1 and not channel)
        color='secondary' if channel else 'ink'
        if not channel:
            self.text(ident+'.rank',n,29,y,10.2,550,'secondary',key+':rank',right=True)
        else:
            self.rect(ident+'.indent',NAME,y-1.4,2.7,2.7,'muted',key+':print','indent')
        xx=NAME+9 if channel else NAME
        refs=key+':name|'+key+':print'
        if channel and n==3: refs=key+':print|BANK:Research|BANK:CGAP'
        if channel and n==1: refs=key+':print|S:usaid_ukraine_row'
        if not channel and n==12: refs+='|S:owner_mercy'
        if not channel and n==21: refs+='|S:owner_gc'
        if n==12 and not channel:
            first,rest=self.v[key+':print'].split(' (')
            for q,part in enumerate([first,'('+rest]):
                self.text(ident+'.label'+str(q+1),part,xx,y+q*10.1-5.05,9.85,510 if not q else 430,'ink' if not q else 'secondary',refs,limit=221-xx)
        elif n==21 and not channel:
            for q,part in enumerate(self.v[key+':print'].split(' / ')):
                self.text(ident+'.label'+str(q+1),part if q==0 else '(also '+part+')',xx,y+(q*10.1)-5.05,9.85,500 if q==0 else 430,color if q==0 else 'secondary',refs,limit=221-xx)
        else:
            self.text(ident+'.label',self.v[key+':print'],xx,y-.23 if n==13 else y,10.45 if channel else 10.56,680 if isbank else 480,color,refs,limit=221-xx)
        self.text(ident+'.usaid',money(self.v[key+':total']),XUSA,y,10.65,650 if isbank else 560,color,key+':total|'+USAID,right=True,limit=58)
        if not channel:
            self.text(ident+'.gates',money(self.v[key+':gates']),XG,y,10.65,560,color,key+':gates|'+GATES,right=True,limit=59)
        else:
            self.text(ident+'.gates','—',XG,y,10.4,400,'muted','ORG:R0001:gates',right=True,aux='Bank commitments apply to the parent only')
        by=y+step/2+0.31
        self.line(ident+'.rule',by,L,R)
        if not isbank:
            self.bar(ident+'.usaid',226,y-2.3,27,4.6,key+':total',MASTER,'accent' if key==self.rowkey(2) else 'secondary')

    def figures_note(self,parts):
        y=367.8
        for key,s,refs,weight in parts:
            y=self.wrap('foot.'+key,s,y,9.48,10.99,refs,weight=weight)
            y+=.56
        if y-10.99>448: self.errors.append(f'foot {self.n} ends at {y-10.99:.1f}')
        self.text('method',self.v['S:gates_src'],L,458.6,9.4,480,'secondary','S:gates_src|SOURCE:Gates|SOURCE:USAID')
        self.text('source','USAspending.gov  ·  Gates Foundation grant list, Dec. 1, 2026',L,470.3,9.45,500,'muted',KEY,limit=R-L)
    def check(self):
        boxes=lambda a:(a['left'],a['top'],a['right'],a['bottom'])
        for i,a in enumerate(self.elements):
            if a['kind']!='text': continue
            for j,b in enumerate(self.elements):
                if b['kind'] in ('background','panel') or i==j or (b['kind']=='text' and i>j): continue
                if overlap(boxes(a),boxes(b)):
                    self.errors.append('overlap '+a['element']+' '+b['element'])
        return self.errors

def one(p):
    v=p.v
    p.title('The top '+v['CUT:top']+' of '+v['WHOLE:n_drawn']+' matches',SCOPE)
    p.subtitle('Ranked by net USAID obligations to prime recipients.',USAID+'|'+SCOPE)
    for i,(x,k,part,whole,label) in enumerate([(L,'STORY:top40_share','STORY:top40_usas','WHOLE:usas','of USAID obligations'),
                 (201,'CUT:gates_share','STORY:gates_top40','WHOLE:gates_drawn','of Gates grant commitments')]):
        p.big('share'+str(i),v[k]+'%',x,83.8,k,28.5)
        p.text('funder'+str(i),label,x,103.5,10.8,600,'ink',k+'|'+PERIOD)
        p.text('amt'+str(i),money(v[part])+' of '+money(v[whole]),x,116.7,11.1,440,'secondary',part+'|'+whole)
    p.tablehead(138,1,10)
    gap=13.31
    for i,(n,ch) in enumerate([(1,False)]+[(j,True) for j in range(1,6)]+[(j,False) for j in range(2,11)]):
        p.row(n,164.85+i*gap,gap,ch)
    bank='The World Bank ('+v['ORG:R0001:name']+') is drawn only as its channels, by award. Gates lists the bank as a whole.'
    held="The International Finance Corporation is held out: USAspending's figure for it carries other funds' money."
    unicef='Gates Foundation committed '+v['S:owner_unicef'].removesuffix('a separate body')+v['S:gates_unicef_807']
    p.figures_note([
        ('bank',bank,'ORG:R0001:name|ORG:R0001:total|ORG:R0001:gates|CH:R0001-C1:total|CH:R0001-C2:total|CH:R0001-C3:total|CH:R0001-C4:total|CH:R0001-C5:total',520),
        ('held',held,'LABEL:IFC|IFC:usas|IFC:gates',450),
        ('unicef',unicef,'S:owner_unicef|S:gates_unicef_807|GRANTS:UNICEF|GRANTS:USfund|OTHER:n|OTHER:USfund:grants|OTHER:USfund:rank|ORG:R0007:gates',445),
        ('floor',v['S:floor']+' '+v['S:floors'],'S:floor|S:floors|WHOLE:n_orgs',520)])

def two(p):
    v=p.v
    p.title('Where the Gates total was higher','CUT:larger|CUT:top|'+BOTH)
    p.subtitle('The top '+v['CUT:top']+' of '+v['WHOLE:n_drawn']+' matches by net USAID prime obligations.',SCOPE+'|'+USAID)
    extra, offices = re.search(r'(\$[0-9.]+) billion more to ([0-9]+)', v['S:owner_who']).groups()
    p.big('larger',v['CUT:larger'],L,90,'CUT:larger',35)
    p.text('larger.unit','of '+v['CUT:top'],L+6,115.6,10.4,590,'ink','CUT:top')
    p.text('exceptions.c','Organization',68,75,9.35,590,'secondary','CUT:larger|'+GATES)
    p.text('exceptions.u','USAID',XUSA,75,9.35,610,'secondary',USAID,right=True)
    p.text('exceptions.g','Gates',XG,75,9.35,610,'secondary',GATES,right=True)
    for i,n in enumerate([9,32,40]):
        k=p.rowkey(n)
        y=88.4+i*13.5
        p.text('larger.n'+str(i),v[k+':print'],68,y,10.8,515,'ink',k+':name|'+k+':gates|'+k+':total',limit=179)
        p.text('larger.u'+str(i),money(v[k+':total']),XUSA,y,10.8,530,'ink',k+':total',right=True)
        p.text('larger.g'+str(i),money(v[k+':gates']),XG,y,10.8,650,'warm',k+':gates',right=True)
    p.tablehead(138,11,25)
    start=157.6
    for i in range(15):
        step=21.3 if i in (1,10) else 12.05
        p.row(i+11,start+(step/2),step)
        start+=step
    committed="Committed amounts are from the Gates Foundation's list of committed grants, each to the name as the list prints it; the list prints some bodies under other names and splits others into offices."
    spans="USAID: fiscal years 2001 to 2025 as drawn. "+v['S:owner_spans']+" Dec. 1, 2026); "+v['S:owner_pre2000']+" of the "+v['WHOLE:n_orgs']+"'s committed total is dated before October 2000."
    p.figures_note([
        ('who','The list shows another '+extra+'B for '+offices+' World Health Organization offices.','S:owner_who|ORG:R0009:name|GRANTS:WHO|GRANTS:WHO_offices',550),
        ('names',committed,'S:owner_who|S:owner_jhu|S:owner_path|SOURCE:Gates|GRANTS:Hopkins|GRANTS:WHO_offices|GRANTS:PATH',440),
        ('dates',spans,'S:owner_spans|S:owner_pre2000|GRANTS:earlier_total|SOURCE:Gates|WHOLE:n_orgs|'+PERIOD+'|DATES:legacy',440),
        ('held','Both totals omit the International Finance Corporation.',SCOPE+'|IFC:usas|IFC:gates',510)])

def three(p):
    v=p.v
    p.title('The other '+v['OTHER:n']+' matches','OTHER:n|CUT:top|WHOLE:n_drawn')
    p.subtitle('Beyond the top '+v['CUT:top']+' of '+v['WHOLE:n_drawn']+' by net USAID prime obligations.',SCOPE+'|OTHER:n|'+USAID)
    p.text('groups.guide','USAID balance',L,73.5,9.65,630,'secondary',USAID)
    p.text('groups.count','Count',137,73.5,9.65,630,'secondary','OTHER:n',right=True)
    p.text('groups.usaid','USAID',XUSA,73.5,10.1,650,'ink',USAID,right=True)
    p.text('groups.gates','Gates',XG,73.5,10.1,650,'ink',GATES,right=True)
    for i,(tag,label) in enumerate([('positive','Positive'),('zero','Zero'),('negative','Negative')]):
        k='SIGN:'+tag+':'
        y=85.2+i*11.6
        p.text(k+'label',label,L,y-.28,10.55,510,'ink',k+'count|'+USAID)
        p.text(k+'n',v[k+'count'],137,y,10.9,620,'ink',k+'count',right=True)
        p.bar(k+'group',146,y-1.85,81,3.7,k+'count','OTHER:n','secondary')
        p.text(k+'net',money(v[k+'usaid']),XUSA,y,10.8,540,'ink',k+'usaid',right=True)
        p.text(k+'grants',money(v[k+'gates']),XG,y,10.8,540,'ink',k+'gates',right=True)
    p.line('grp.rule',114.9)
    for code,x,s,key in [('label',L,'All '+v['OTHER:n'],'OTHER:n'),('total',XUSA,money(v['OTHER:total']),'OTHER:total'),('grants',XG,money(v['OTHER:gates']),'OTHER:gates')]:
        p.text('other.'+code,s,x,121.45,11.5,680,'warm',key,right=(x!=L))
    p.tablehead(138,26,40)
    gap=13.31
    for i in range(15): p.row(i+26,164.85+i*gap,gap)
    p.figures_note([
        ('subs',v['SIGN:sub']+' of the '+v['SIGN:zero:count']+' zero balances matched only as subrecipients.','SIGN:sub|SIGN:zero:count',560),
        ('balance','A net balance cannot establish payment or rule out other aid.','S:obligation|SOURCE:USAID|SIGN:prime_zero',460),
        ('amounts',v['S:obligation'],'S:obligation|'+PERIOD,440),
        ('separate',v['S:twofunders'],'S:twofunders|SOURCE:USAID|SOURCE:Gates',440),
        ('held','Totals use unrounded sums. Both omit the International Finance Corporation.',SCOPE+'|OTHER:total|OTHER:gates',490)])

def four(p):
    v=p.v
    fa='SOURCE:FA|S:section5|CUT:reach|S:joined'
    all_total='STRIP:all:TOTAL:usd'
    matched='STRIP:shared:TOTAL reached by award number:usd'
    health='STORY:topcat_count:Health'
    human='STORY:topcat_count:Humanitarian Assistance'
    p.title('USAID obligations by category',fa)
    p.big('health',v[health],L,78,health+'|CUT:top',35)
    p.text('health.desc','of the top '+v['CUT:top']+' by net USAID obligations had Health',77,65,11.25,590,'ink',health+'|CUT:top|'+USAID,limit=296)
    p.text('health.desc2','as their largest category on the linked awards.',77,78.6,11.25,465,'secondary',health+'|S:usaid_sub_reached',limit=296)
    p.text('health.desc3','Humanitarian Assistance led for '+v[human]+'.',77,92.2,11.25,465,'secondary',human)
    p.text('guide.a',v['DATES:USAID']+' · Awards linked within the '+v['WHOLE:n_drawn']+' matches',L,104.9,10.4,560,'ink',matched+'|WHOLE:n_drawn|DATES:USAID')
    p.text('guide.at',money(v[matched]),R,104.9,11.05,640,'warm',matched,right=True)
    p.text('guide.b','All activities managed by USAID',L,117.1,10.55,510,'ink',all_total+'|S:section5')
    p.text('guide.bt',money(v[all_total]),R,117.1,11.05,620,'ink',all_total,right=True)
    p.line('cat.start',125.4)
    for i,(x,s,ref) in enumerate([(L,'US Category',fa),(229,'Largest for',health+'|'+human),(307,'Linked',matched),(R,'All USAID',all_total)]):
        p.text('head.'+str(i),s,x,133.7,10.2,650,'secondary',ref,right=i>0)
    p.line('cat.head',141.5)
    data=[(label,148.27+12.55*i+(9.85 if i>3 else 0)) for i,label in enumerate([*COLS[:3],MACRO,*COLS[3:]])]
    for i,(name,y) in enumerate(data):
        key=f'c{i}'
        a='STRIP:shared:'+name+':pct'
        b='STRIP:all:'+name+':pct'
        top='STORY:topcat_count:'+name
        sector=(name==MACRO)
        if sector:
            p.text(key+'.label',name,L+9,y,9.6,540,'secondary',a+'|'+b,limit=229-L-9)
            p.text(key+'.gloss','Part of Economic Development',L+9,y+10,9.25,430,'secondary',a+'|'+b)
        else:
            p.text(key+'.label',name,L,y,10.7,580 if i==0 else 470,'ink',a+'|'+b,limit=194)
            p.text(key+'.led',v[top],229,y,10.9,610,'ink',top,right=True)
        p.text(key+'.match',v[a]+'%' if D(v[a]) else '0%',307,y,10.95,650,'warm' if i==0 else 'ink',a,right=True)
        p.text(key+'.all',v[b]+'%' if D(v[b]) else '<0.1%',R,y,10.95,530,'secondary',b+'|'+b[:-3]+'usd',right=True)
        p.line(key+'.rule',y+(16.55 if sector else 6.65))
    p.text('gloss','Program Support covers '+v['S:program_support_gloss']+'.',L,284.6,9.4,500,'secondary','S:program_support_gloss',limit=R-L)
    p.text('missing',v['CUT:unlinked']+'% of the USAspending total was not reached by award number.',L,296.2,9.7,540,'secondary','CUT:unlinked|WHOLE:reached|WHOLE:usas',limit=R-L)
    dy=10.49
    end=p.wrap('diff',v['S:twofa']+'. '+v['S:titleII'],308.0,9.52,dy,'S:twofa|S:titleII|SOURCE:FA|WHOLE:reached|'+matched,weight=500)
    end=p.wrap('owner',v['S:section5'],end+1.9,9.56,dy,fa)
    end=p.wrap('coverage',v['S:joined'],end+1.8,9.66,dy,fa+'|WHOLE:usas|WHOLE:reached',weight=520)
    base='ForeignAssistance.gov lists '+money(v[matched])+' on the linked awards.'
    evidence='SOURCE:FA|S:withheld|CUT:withheld|'+matched
    p.text('withheld.1',base,L,end+1.3,9.55,540,'secondary',evidence,limit=R-L)
    p.text('withheld.2',v['S:withheld'],L,end+1.3+dy,9.55,540,'secondary',evidence,limit=R-L)
    if end+1.3+dy>474: p.errors.append(f'category foot {end+1.3+dy:.1f}')

def run(out):
    values={r['id']:r['value'] for filename in ['record.tsv','additional.tsv'] for r in read(out/'record'/filename)}
    order=[r['row_id'] for r in read(out/'record/categories_by_rank.tsv') if r['rank_by_net_usaid']]
    assert len(order)==40
    rows=[]
    problems=[]
    for n,draw in enumerate([one,two,three,four],1):
        p=Page(n,values,order)
        draw(p)
        problems.extend(p.check())
        rows.extend(p.elements)
    if problems:
        print(*problems[:52],sep='\n')
        raise ValueError(f'{len(problems)} layout defects')
    write(out/'record/drawing.tsv',rows)
    print('Drawing instructions',len(rows),'minimum type',min(r['px'] for r in rows if r['px']))
    return rows

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path,help='fresh directory containing rebuilt record/')
    run(parser.parse_args().out)
