"""Adds up the tables of this page against each other and looks whether README and LIMITS give the same numbers. Last line: count: PASS"""
import csv,sys
from pathlib import Path
H=Path(__file__).resolve().parent.parent;T=H/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[];u=lambda q,k='committed':sum(int(r[k]) for r in q);m=lambda v:f'${v/1e6:,.1f} million'
S={r['purpose']:r for r in L('sums')};E=S['Elections'];G=S['Legislatures and political parties'];P=L('by_place');Y=L('by_year');Z=L('haiti_and_libya_by_year');A=L('afghanistan_by_period');C={r['place']:int(r['committed']) for r in P};N=[r['place'] for r in P if r['kind']!='region']
for k in('committed','paid_out'):
    if not u(P,k)==u(Y,k)==int(E[k]):e.append('places, years and the sum differ, '+k)
    for c in('Haiti','Libya'):
        if u([r for r in Z if r['place']==c],k)!=u([r for r in P if r['place']==c],k):e.append(c+' by year differs, '+k)
    if u(A,k)!=u([r for r in P if r['place']=='Afghanistan'],k):e.append('Afghanistan by period differs, '+k)
if len(C)!=len(P) or any(not '2001'<=r['fiscal_year']<='2025' for r in Y):e.append('a place twice or a year outside')
top=sorted(N,key=lambda k:-C[k]);a=C['Afghanistan'];s=int(E['committed'])
if top[0]!='Afghanistan' or a<4*C[top[1]] or 4*a<=s or not 2.0e9<=s<2.1e9:e.append('Afghanistan is not far ahead, not more than a quarter, or it is not $2 billion')
if u([r for r in A if r['fiscal_years']!='2020 to 2025'])<.99*a:e.append('Afghanistan: not nearly all before the last vote')
t=(H/'README.md').read_text(encoding='utf-8');l=(H/'LIMITS.md').read_text(encoding='utf-8')
for w in(f"| Elections | {m(s)} | {m(int(E['paid_out']))} |",f"| Legislatures and political parties | {m(int(G['committed']))} | {m(int(G['paid_out']))} |",f'{m(a)} of it, {100*a/s:.1f}%',f'names {len(N)} countries',f"**Haiti**, {m(C['Haiti'])}, {m(u([r for r in Z if r['place']=='Haiti' and r['fiscal_year']<='2016']))} of it",f"**Libya**, {m(C['Libya'])}",f"Another {m(u([r for r in P if r['kind']=='region']))}",*(f'| {k} | {m(C[k])} |' for k in top[:10])):
    if w not in t:e.append('README lacks '+w)
for w in(f'of the {m(s)} has a partner',f'The ledger has {m(a)} for Afghanistan',f"In Libya {m(u([r for r in Z if r['place']=='Libya' and r['fiscal_year']>='2022']))} was committed"):
    if w not in l:e.append('LIMITS lacks '+w)
for w in L('words'):
    k=w['words'].split(' to broker')[0].rstrip('.')
    if w['words'].startswith(('There is no need','Haiti has','the elections that did','the return on')) and k not in t or w['words'].startswith(('were not suff','Contributing','a significant','The 2014 election')) and k not in l:e.append('the page lacks the words '+w['words'][:30])
# the program in Pakistan: every table again from the ledger's rows, and the page against them
K=L('pakistan_rows');f=lambda kind,**q:round(sum(float(r['dollars']) for r in K if r['kind']==kind and all(r[k] in v for k,v in q.items())));z=lambda a,b:[str(y) for y in range(a,b+1)];V={r['what']:int(r['dollars']) for r in L('pakistan_sums')};J=L('pakistan_by_year');X={r['purpose']:int(r['paid_out']) for r in L('pakistan_by_purpose')}
if len(K)!=119 or {(r['country'],r['partner'],r['activity'],r['project_number']) for r in K}!={('Pakistan','National Democratic Institute','Political Party Development Program','AID-391-A-11-00004')}:e.append('Pakistan: not 119 rows of one program')
if [r['fiscal_year'] for r in J]!=z(2011,2020) or any((int(r['paid_out']),int(r['committed']))!=(f('paid out',fiscal_year=[r['fiscal_year']]),f('committed',fiscal_year=[r['fiscal_year']])) for r in J):e.append('Pakistan: a year differs')
if set(X)!={r['purpose'] for r in K} or any(v!=f('paid out',purpose=[k]) for k,v in X.items()):e.append('Pakistan: a purpose differs')
if V!={'paid out, fiscal 2011 to 2020, all':f('paid out'),'committed, fiscal 2011 to 2020, all':f('committed'),'paid out, fiscal 2011 to 2018':f('paid out',fiscal_year=z(2011,2018)),'booked back less paid, fiscal 2019 and 2020':-f('paid out',fiscal_year=z(2019,2020)),'paid out to September 30, 2014':f('paid out',fiscal_year=z(2011,2014)),'committed to September 30, 2014':f('committed',fiscal_year=z(2011,2014))}:e.append('Pakistan: a sum differs')
o=[float(r['dollars']) for r in K if r['kind']=='paid out' and r['fiscal_year'] in z(2019,2020)];b=X['Legislatures and political parties'];c=X['Elections'];g=f('paid out')
if b!=next(int(r['paid_out']) for r in L('largest_activities') if r['activity']=='Political Party Development Program') or b+c!=g:e.append('Pakistan: the two purposes do not make the whole')
for w in(f'USAID paid ${g:,} for',f'a program of {m(g)}',f'{m(b)} is filed under "Legislatures',f'{m(c)} is filed under "Elections" and is in the {m(C["Pakistan"])} for Pakistan'):
    if w not in t:e.append('README lacks '+w)
for w in(f'${-sum(x for x in o if x<0):,.0f} was booked back and ${sum(x for x in o if x>0):,.0f} paid',f"add up to ${f('paid out',fiscal_year=z(2011,2018)):,}, and ${g:,} remains",f"add up to ${f('committed',fiscal_year=z(2011,2014)):,} and ${f('paid out',fiscal_year=z(2011,2014)):,}"):
    if w not in l:e.append('LIMITS lacks '+w)
q=[r['words'] for r in L('words') if 'G-391-16-001-P' in r['source']]
for w,h in((q[5],t),(q[7][:32],t),('doubtful the program would achieve its objectives',t),(q[1],l),(q[2],l),(q[4],l),(q[7],l),('just after a six month hiatus',l),('proposed as provincial legislation',l)):
    if w not in h or not any(w in x for x in q):e.append('the page or the audit lacks the words '+w[:40])
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
