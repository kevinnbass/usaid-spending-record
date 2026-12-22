"""python3 -IB build/count.py --check   adds up the tables against each other and compares every number on this page with them."""
import csv
from pathlib import Path
H=Path(__file__).resolve().parents[1];L=lambda n:list(csv.DictReader(open(H/'tables'/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));u=lambda R,k='committed':sum(int(r[k]) for r in R);m=lambda v:f'${int(v)/1e6:,.1f} million';R=(H/'README.md').read_text(encoding='utf-8');M=(H/'LIMITS.md').read_text(encoding='utf-8')
def ok(c,w):
    if not c:raise SystemExit('count: FAIL '+w)
one=lambda t,x,w:ok(t.count(x)==1,w)
K=L('ways_to_count');SE=L('by_sector');PL=L('by_place');Y=L('by_year');SY=L('by_sector_and_year');FS=L('freedom_house_by_sector');FP=L('freedom_house_by_place');D=L('who_paid_for_the_report');Q=L('words');X2=L('two_lines_to_know');v=lambda i,k='committed':int(K[i][k]);T=v(1);F=v(6)
for k in('committed','paid_out'):
    ok(all(abs(u(X,k)-v(1,k))<=60 for X in(SE,PL,Y,SY)),'sector, place and year against the category, '+k);ok(all(abs(u(X,k)-v(6,k))<=30 for X in(FS,FP)) and abs(u(Y,'freedom_house_'+k)-v(6,k))<=30,'Freedom House, '+k)
    ok(abs(v(1,k)-int(PL[0][k])-int(PL[1][k])-v(2,k))<=3 and abs(v(1,k)-int(SE[0][k])-v(3,k))<=3 and abs(u([r for r in Y if r['fiscal_year']>='2006'],k)-v(4,k))<=30,'other ways, '+k)
    for s in SE:ok(abs(u([r for r in SY if r['sector']==s['sector_of_the_democracy_category']],k)-int(s[k]))<=30,'sector by year '+s['sector_of_the_democracy_category'])
    for y in Y:ok(abs(u([r for r in SY if r['fiscal_year']==y['fiscal_year']],k)-int(y[k]))<=5,'year '+y['fiscal_year'])
ok([r['fiscal_year'] for r in Y]==[str(i) for i in range(2001,2026)] and [PL[0]['place'],PL[1]['place'],SE[0]['sector_of_the_democracy_category']]==['Afghanistan','Iraq','Good Governance'],'order');ok(all(int(a['committed'])>=int(b['committed']) for X in(SE,PL[:-1],FS,FP[:-1]) for a,b in zip(X,X[1:])),'largest first')
ok(R.startswith('# USAID committed $35 billion to democracy, human rights and governance in other countries, $532 million of it for projects of Freedom House\n') and round(T/1e9)==35 and round(F/1e6)==532 and 35e9<=T,'title');one(R,f'USAID committed {m(T)} under','the category');one(R,f'For {m(F)} of it the partner is Freedom House.','Freedom House')
for X,k in((SE,'sector_of_the_democracy_category'),(PL[:10],'place'),(FS,'sector')):
    for r in X:one(R,f"\n| {r[k]} | {m(r['committed'])} | {m(r['paid_out'])} |\n",'row '+r[k])
one(R,f"It has {100*int(SE[0]['committed'])/T:.0f}% of the money. Without it {m(v(3))} is left.",'Good Governance');one(R,f"Afghanistan and Iraq have {100*(int(PL[0]['committed'])+int(PL[1]['committed']))/T:.1f}% together.",'two countries');ok(100*int(SE[0]['committed'])>50*T,'more than half')
one(R,'The five largest lines by place are '+', '.join(f"{r['place']} ({m(r['committed'])})" for r in FP[:4])+f" and {FP[4]['place']} ({m(FP[4]['committed'])}).",'five places');one(R,'took in $89,974,858, and $80,002,507 of it was federal grants','accounts');ok(f'{100*80002507/89974858:.1f}'=='88.9' and 'this page give 88.9%' in M,'share of the grants')
one(M,f'Without that sector it is {m(v(3))}, and by purpose instead of category {m(v(5))}.','limits, ways');one(M,f'and {m(v(4))} of the money was committed since fiscal 2006.','limits, since 2006');one(M,'holds 17 places with small sums together','small places');ok(PL[-1]['place']=='17 places with small sums together','small places in the table')
ned=sorted(r['edition'] for r in D if r['the_national_endowment_for_democracy_is_a_donor']=='yes');ok(len(D)==10 and ned==['2020','2021','2023'] and all(('National Endowment for Democracy' in r['the_words'])==(r['edition'] in ned) and r['usaid_is_a_donor']=='no' and 'USAID' not in r['the_words'] for r in D),'donors');one(R,f'Those of {ned[0]}, {ned[1]} and {ned[2]} name the National Endowment for Democracy among their donors','donors on the page');ok('2022' not in {r['edition'] for r in D} and 'The edition of 2022 and those before 2016 were not read' in M,'what was not read')
A=R+M;isr,nit=X2;ok(int(isr['committed'])==int(isr['inside_the_35_billion']) and int(PL[5]['committed'])>=int(isr['committed']) and PL[5]['place']=='Israel' and int(SE[0]['committed'])>int(isr['committed']),'Israel in the tables')
one(M,f"One line of it, {m(isr['committed'])} in fiscal 2001, is a cash transfer to the Government of Israel. The ledger files it under \"Good Governance\". Without it the total is {m(T-int(isr['committed']))}. The count by purpose, {m(v(5))}, does not have it.",'limits, Israel');one(R,f"{m(isr['committed'])} of it is one cash transfer to the Government of Israel",'Israel on the page')
for D0 in(R,M):one(D0,f"The ledger has ${int(nit['committed']):,} for it from fiscal {nit['fiscal_years']}, and ${int(nit['inside_the_35_billion']):,} of that is inside the $532 million.",'the other report')
one(M,'USAID also committed $88.9 million for Freedom House under other categories','outside the category')
for q,s in((Q[0]['words'],'the 20th year'),(Q[1]['words'],'no government funding'),(Q[2]['words'],'the United States'),(Q[3]['words'],'canceled'),(Q[5]['words'].split(',')[0],'the Endowment')):ok(f'"{q}"' in A,'words, '+s)
print(m(T),'for democracy,',m(F),'with Freedom House');print('count: PASS')
