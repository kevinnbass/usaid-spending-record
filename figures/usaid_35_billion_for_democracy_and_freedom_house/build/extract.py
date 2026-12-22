"""USAID's money for democracy, human rights and governance, from the government's own complete file, against the tables of this page.

    curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py

Reads about 4 million rows from standard input and adds up commitments (obligations) and payments (disbursements) of fiscal 2001 to 2025. The last line is extract: PASS when every table is the same."""
import csv,hashlib,io,sys
from collections import defaultdict
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';csv.field_size_limit(10**9);C=defaultdict(float);n=0
class S(io.RawIOBase):
    h=hashlib.sha256()
    def readable(s):return True
    def readinto(s,b):
        d=sys.stdin.buffer.read(len(b));s.h.update(d);b[:len(d)]=d;return len(d)
r=csv.reader(io.TextIOWrapper(io.BufferedReader(S(),1<<22),encoding='utf-8',newline=''));I={k.lstrip('\ufeff'):i for i,k in enumerate(next(r))}
g=[I[k] for k in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Country Name','Implementing Partner Name','US Category Name','US Sector Name','International Purpose Code','Activity Name','Current Dollar Amount')]
for x in r:
    n+=1;a,t,y,c,p,k,s,u,q,v=(x[i] for i in g)
    if a!='USAID' or t not in('Obligations','Disbursements') or not '2001'<=y<='2025':continue
    w=t=='Disbursements';v=float(v);C['all',w]+=v
    if u.startswith('151') and s!='Macroeconomic Foundation for Growth' and k!='Program Support':C['purpose',w]+=v
    d=k=='Democracy, Human Rights, and Governance'
    if not w and p=='Freedom House' and q.startswith('Nations in Transit'):C['two',1,False]+=v;C['two',1,True]+=v*d
    if not w and y=='2001' and p=='Government of Israel' and q.startswith('Cash Transfer 2000') and s=='Good Governance':C['two',0,False]+=v;C['two',0,True]+=v*d
    if not d:continue
    c=' '.join(c.split());C['cat',w]+=v;C['no2',w]+=v*(c not in('Afghanistan','Iraq'));C['nogov',w]+=v*(s!='Good Governance');C['2006',w]+=v*(y>='2006');C['sec',s,w]+=v;C['year',y,w]+=v;C['place',c,w]+=v;C['sy',y,s,w]+=v
    if p=='Freedom House':C['fh',w]+=v;C['fhs',s,w]+=v;C['fhy',y,w]+=v;C['fhp',c,w]+=v
L=lambda f:list(csv.DictReader(open(T/(f+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=set();done=0
def same(f,z,key,A='committed',B='paid_out'):
    global done
    for w,c in enumerate((A,B)):
        done+=1
        if abs(int(z[c])-C[(*key,bool(w))])>1:e.add(f+'.tsv')
for z,k in zip(L('ways_to_count'),('all','cat','no2','nogov','2006','purpose','fh')):same('ways_to_count',z,(k,))
for z in L('by_sector'):same('by_sector',z,('sec',z['sector_of_the_democracy_category']))
for z in L('by_year'):same('by_year',z,('year',z['fiscal_year']));same('by_year',z,('fhy',z['fiscal_year']),'freedom_house_committed','freedom_house_paid_out')
for z in L('by_sector_and_year'):same('by_sector_and_year',z,('sy',z['fiscal_year'],z['sector']))
for z in L('freedom_house_by_sector'):same('freedom_house_by_sector',z,('fhs',z['sector']))
for i,z in enumerate(L('two_lines_to_know')):same('two_lines_to_know',z,('two',i),'committed','inside_the_35_billion')
for f,k in(('by_place','place'),('freedom_house_by_place','fhp')):
    P=L(f)
    for z in P[:-1]:same(f,z,(k,z['place']))
    for w,c in enumerate(('committed','paid_out')):C['rest',bool(w)]=sum(v for q,v in C.items() if q[0]==k and q[-1]==bool(w))-sum(C[k,z['place'],bool(w)] for z in P[:-1])
    same(f,P[-1],('rest',))
print('rows',n,'sha256',S.h.hexdigest(),'numbers compared',done);print('extract: PASS' if not e else 'extract: DIFFERENT, a later build of the file or a changed table: '+', '.join(sorted(e)));sys.exit(bool(e))
