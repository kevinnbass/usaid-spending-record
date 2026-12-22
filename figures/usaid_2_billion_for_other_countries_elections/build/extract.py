"""USAID's money under the purposes "Elections" and "Legislatures and political parties", from the government's own complete file, against the tables of this page.

    curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py

Reads about 4 million rows from standard input and adds up commitments (obligations) and payments (disbursements) of fiscal 2001 to 2025 by purpose code: the sums, the places, the years, Haiti and Libya by year and Afghanistan in four periods. The last line is extract: PASS when every table is the same."""
import csv,hashlib,io,sys
from collections import defaultdict
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';csv.field_size_limit(10**9);N={'15151':'Elections','15152':'Legislatures and political parties'};D=lambda:defaultdict(lambda:[0.0,0.0])
class S(io.RawIOBase):
    h=hashlib.sha256()
    def readable(s):return True
    def readinto(s,b):
        d=sys.stdin.buffer.read(len(b));s.h.update(d);b[:len(d)]=d;return len(d)
r=csv.reader(io.TextIOWrapper(io.BufferedReader(S(),1<<22),encoding='utf-8',newline=''));I={k.lstrip('\ufeff'):i for i,k in enumerate(next(r))}
g=[I[k] for k in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Country Name','Current Dollar Amount','International Purpose Code')];M={k:D() for k in('sums','by_place','by_year','haiti_and_libya_by_year','afghanistan_by_period')};n=0
for x in r:
    n+=1;a,t,y,c,v,p=(x[i] for i in g)
    if a!='USAID' or p not in N or t not in('Obligations','Disbursements') or not '2001'<=y<='2025':continue
    c=' '.join(c.split());w=t=='Disbursements';v=float(v);K=[('sums',(N[p],))]
    if p=='15151':
        K+=[('by_place',(c,)),('by_year',(y,))]
        if c in('Haiti','Libya'):K.append(('haiti_and_libya_by_year',(c,y)))
        if c=='Afghanistan':K.append(('afghanistan_by_period',(next(f'{b} to {z}' for b,z in((2001,2004),(2005,2009),(2010,2014),(2015,2019),(2020,2025)) if b<=int(y)<=z),)))
    for k,q in K:M[k][q][w]+=v
e=[];key={'sums':('purpose',),'by_place':('place',),'by_year':('fiscal_year',),'haiti_and_libya_by_year':('place','fiscal_year'),'afghanistan_by_period':('fiscal_years',)}
for k,q in key.items():
    W={tuple(r[i] for i in q):(int(r['committed']),int(r['paid_out'])) for r in csv.DictReader(open(T/(k+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)}
    if W!={i:(round(v[0]),round(v[1])) for i,v in M[k].items()}:e.append(k+'.tsv')
print('rows',n,'sha256',S.h.hexdigest());print('extract: PASS' if not e else 'extract: DIFFERENT, a later build of the file or a changed table: '+', '.join(e));sys.exit(bool(e))
