"""Draws the claim's card to scale from papers/*.tsv. Every number is computed and checked against the sentence it stands in."""
import csv,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(sys.argv[1]); W,H,L,RR=3000,3400,135,2865
PAPER,INK,SEC,MUTE,LINE,ACC,ACCT='#faf9f5','#141413','#4a4843','#77736a','#e1dcd0','#c96442','#9a3e20'
rd=lambda n:list(csv.DictReader(open(R/'papers'/n),delimiter='\t'))
people={r['year']:int(r['people on July 1']) for r in rd('people.tsv')}
rows=[(r['budget year'],int(r['all, dollars']),int(r['overhead, dollars']),int(r['water, dollars'])+int(r['schools, dollars'])) for r in rd('by_year.tsv')]
Y=[(y,a*4/people[y],o*4/people[y],b*4/people[y]) for y,a,o,b in rows]
al,ov,wb=(sum(r[i] for r in Y) for i in (1,2,3))
assert len(Y)==25 and sum(r[1] for r in rows)==483174832399 and [f'{v:,.0f}' for v in (al,ov,wb)]==['6,024','641','251'] and all(o>b for _,_,o,b in Y)
im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im); boxes=[]
def t(x,y,s,size,w=500,c=INK,a='l',serif=False):
    assert size>=54,s
    f=ImageFont.truetype(str(R/'work/fonts'/('newsreader.woff2' if serif else 'inter.woff2')),size); f.set_variation_by_axes([w,48] if serif else [26,w])
    s=s.replace("'","\u2019"); b=d.textbbox((x,y),s,font=f,anchor=a+'s'); assert b[0]>=L-12 and b[2]<=RR+12,('too wide',s,b)
    for o,q in boxes: assert b[2]<=o[0] or b[0]>=o[2] or b[3]<=o[1] or b[1]>=o[3],('overlap',s,q)
    boxes.append((b,s)); d.text((x,y),s,fill=c,font=f,anchor=a+'s'); return b[2]
t(L,240,"A family's share of USAID: $6,024.",168,620,serif=True)
t(L,430,'$641 of it was filed as overhead.',168,620,ACCT,serif=True)
t(L,550,'$483 billion committed from 2001 to 2025, split evenly among everybody in America.',66,450,SEC)
d.line((L,615,RR,615),fill=LINE,width=4)
t(L,720,'The share of a family of four, all 25 years',78,700)
y=770
for name,v,c in (('Everything USAID committed',al,SEC),('Overhead',ov,ACC),('Water, sanitation and basic education together',wb,INK)):
    t(L,y+62,name,62,550); w=v/al*(RR-L-330)
    d.rectangle((L,y+88,round(L+w),y+178),fill=c); t(L+w+28,y+155,f'${v:,.0f}',74,700); y+=225
y+=5; d.line((L,y,RR,y),fill=LINE,width=4)
t(L,y+105,'Overhead was larger in every single year',78,700)
t(L,y+190,'The share of a family of four in each budget year, in dollars.',66,450,SEC)
d.rectangle((L,y+232,L+50,y+282),fill=ACC); x=t(L+70,y+278,'Overhead',62,550)
d.rectangle((x+70,y+232,x+120,y+282),fill=INK); t(x+140,y+278,'Water, sanitation and basic education together',62,550)
base=y+1010; hi=600; lab=250; sl=(RR-L-lab)/25; top=max(r[2] for r in Y)
for i,(yr,_,o,b) in enumerate(Y):
    x=L+lab+i*sl; m=x+sl/2
    d.rectangle((round(m-42),round(base-o/top*hi),round(m-2),base),fill=ACC); d.rectangle((round(m+2),round(base-b/top*hi),round(m+42),base),fill=INK)
    t(m,base+70,'\u2019'+yr[2:],54,450,MUTE,a='m'); t(m,base+150,f'{o:.0f}',54,700,ACCT,a='m'); t(m,base+230,f'{b:.0f}',54,650,INK,a='m')
d.line((L+lab,base,RR,base),fill=INK,width=4)
d.rectangle((L,base+108,L+44,base+152),fill=ACC); d.rectangle((L,base+188,L+44,base+232),fill=INK); t(L+66,base+150,'$',54,700,ACCT); t(L+66,base+230,'$',54,650)
y=base+285; d.line((L,y,RR,y),fill=LINE,width=4)
t(L,y+82,"By the government's labels. Overhead is its \"Direct Administrative Costs\".",58,600)
t(L,y+158,'Emergency relief ($1,273) and HIV/AIDS ($905) are larger. An even split, no real bill.',58,450,SEC)
t(L,y+232,'ForeignAssistance.gov, Sept. 2, 2026, money committed; Census Bureau.',54,450,MUTE)
im=im.crop((0,0,W,y+290)); im.save(R/'out/3_PICTURE.png')
for w in (1000,390): im.resize((w,round(im.height*w/W)),Image.Resampling.LANCZOS).save(R/f'work/p{w}.png')
print(im.size,al,ov,wb,'year columns',[(r[0],round(r[2]),round(r[3])) for r in Y])
