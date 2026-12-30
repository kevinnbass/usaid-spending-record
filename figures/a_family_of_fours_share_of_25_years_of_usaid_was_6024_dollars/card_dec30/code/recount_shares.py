"""Second count of the shares, from the government's rows (usaid.db, from ForeignAssistance.gov's complete file) against the page's saved tables. One pass over the rows."""
import sqlite3,csv,sys
P=sys.argv[1]+'/'
rd=lambda n:list(csv.DictReader(open(P+n),delimiter='\t'))
people={int(r['year']):int(r['people on July 1']) for r in rd('people.tsv')}
page={int(r['budget year']):r for r in rd('by_year.tsv')}
db=sqlite3.connect('file:usaid.db?mode=ro&immutable=1',uri=True)
g={}
for fy,sec,pc,n,s in db.execute("select fy,sec,substr(pc,1,3),count(*),sum(usd) from r where o=1 and fy between 2001 and 2025 group by 1,2,3"): 
    g[fy,sec]=g.get((fy,sec),0)+s; g[fy,'ALL']=g.get((fy,'ALL'),0)+s; g[fy,'n']=g.get((fy,'n'),0)+n; g[fy,'pc'+str(pc)]=g.get((fy,'pc'+str(pc)),0)+s
O,W,E='Direct Administrative Costs','Water Supply and Sanitation','Basic Education'
Y=sorted(people); sh=lambda f:sum(f(y)*4/people[y] for y in Y); v=lambda k:(lambda y:g.get((y,k),0))
both=lambda y:v(W)(y)+v(E)(y)
print('rows',sum(g[y,'n'] for y in Y),'years',len(Y),'all',round(sum(map(v('ALL'),Y))))
for n,f in (('all',v('ALL')),('overhead',v(O)),('water+sanitation',v(W)),('basic education',v(E)),('water+sanitation+basic education',both)): print(n,round(sum(map(f,Y))),'family',round(sh(f),2))
bad=[y for y in Y if abs(v(O)(y)-int(page[y]['overhead, dollars']))>2 or abs(v(W)(y)-int(page[y]['water, dollars']))>2 or abs(v(E)(y)-int(page[y]['schools, dollars']))>2]
print('years that differ from the page:',bad)
win=[y for y in Y if v(O)(y)>both(y)]; r={y:v(O)(y)/both(y) for y in Y}
print('overhead larger in',len(win),'of',len(Y),'closest',min(r,key=r.get),round(min(r.values()),2))
hiv=[y for y in Y if v('HIV/AIDS')(y)>both(y)]
print('CONTROL, overhead against HIV/AIDS, must not win every year:',sum(v(O)(y)>v('HIV/AIDS')(y) for y in Y),'of',len(Y))
print('by people of 2025: overhead',round(sum(map(v(O),Y))*4/people[2025],2),'both',round(sum(map(both,Y))*4/people[2025],2))
he=lambda y:both(y)+v('Higher Education')(y); print('with higher education: family',round(sh(he),2),'overhead larger in',sum(v(O)(y)>he(y) for y in Y))
tot={}
for (y,k),s in g.items():
    if k not in('ALL','n') and not str(k).startswith('pc'): tot[k]=tot.get(k,0)+s
print('labels',len(tot),'largest',[(k,round(s/1e9,2)) for k,s in sorted(tot.items(),key=lambda x:-x[1])[:4]])
