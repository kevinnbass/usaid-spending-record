"""USAID's money by country, region and fiscal year, committed and paid out, fiscal years 2001 to 2025. The government's own file on standard input.
curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py"""
import csv,sys,io,hashlib
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
csv.field_size_limit(10**9);H=hashlib.sha256();O=Path(__file__).resolve().parent.parent/'tables';O.mkdir(exist_ok=True)
class S(io.RawIOBase):
    def readable(s):return True
    def readinto(s,b):
        d=sys.stdin.buffer.read(len(b));H.update(d);b[:len(d)]=d;return len(d)
r=csv.reader(io.TextIOWrapper(io.BufferedReader(S(),1<<22),encoding='utf-8',newline=''));h=next(r);I={k:i for i,k in enumerate(h)}
a,t,y,v,CO,RE,SE,AC,PA=(I[x] for x in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Current Dollar Amount','Country Name','Region Name','US Sector Name','Activity Name','Implementing Partner Name'))
Y={str(i) for i in range(2001,2026)};J={'Obligations':0,'Disbursements':1};C=defaultdict(lambda:[D(0),D(0)]);U=defaultdict(lambda:[D(0),D(0)]);W=defaultdict(lambda:[D(0),D(0)]);n=u=0
for x in r:
    n+=1
    if x[a]!='USAID' or x[y] not in Y or x[t] not in J:continue
    u+=1;j=J[x[t]];m=D(x[v]);C[x[y],x[RE],x[CO]][j]+=m
    if x[y]=='2023':
        if x[CO]=='Ukraine':U[x[SE],x[AC],x[PA]][j]+=m
        elif x[CO]=='World':W[x[SE],'',''][j]+=m
cl=lambda s:' '.join(s.split())
def w(f,head,R):(O/f).write_text('\t'.join(head)+'\n'+''.join('\t'.join([*(cl(k) for k in q),*(f'{z:.0f}' for z in m)])+'\n' for q,m in R),encoding='utf-8')
M=['obligations_usd','disbursements_usd'];w('countries_by_year.tsv',['fiscal_year','region_name','country_name',*M],sorted(C.items()));w('ukraine_2023.tsv',['us_sector_name','activity_name','implementing_partner_name',*M],sorted(U.items(),key=lambda z:-z[1][0]));w('world_2023.tsv',['us_sector_name','a','b',*M],sorted(W.items(),key=lambda z:-z[1][0]))
s=[sum(m[i] for m in C.values()) for i in(0,1)];(O/'source_file.tsv').write_text(f'sha256\trows_in_file\trows_used\tobligations_usd\tdisbursements_usd\n{H.hexdigest()}\t{n}\t{u}\t{s[0]:.0f}\t{s[1]:.0f}\n')
