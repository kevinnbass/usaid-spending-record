"""USAID's obligations and disbursements, fiscal years 2001 to 2025, summed by sector, purpose, aid type and year, from the government's own file on standard input.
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
a,t,y,v,c=(I[x] for x in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Current Dollar Amount','Constant Dollar Amount'))
SEC=I['US Sector Name']
K={'sectors':(('US Category Name','US Sector Name'),0),'purposes':(('International Sector Name','International Purpose Code','International Purpose Name'),0),'aid_types':(('Aid Type Group Name','aid_type_name'),0),'years':(('Fiscal Year','US Sector Name'),0),'years_international':(('Fiscal Year','International Sector Name'),0),
 'admin_purposes':(('International Purpose Code','International Purpose Name','Aid Type Group Name'),1),'admin_partners':(('Implementing Partner Sub-category Name','Implementing Partner Name'),1),'admin_accounts':(('Funding Account Name','Funding Agency Name'),1),'admin_activities':(('Activity Name','Implementing Partner Name'),1)}
C={k:([I[x] for x in n],z) for k,(n,z) in K.items()}
T={k:defaultdict(lambda:[D(0),D(0),D(0)]) for k in K};n=u=0;Y={str(i) for i in range(2001,2026)};J={'Obligations':0,'Disbursements':1}
for x in r:
    n+=1
    if x[a]!='USAID' or x[y] not in Y or x[t] not in J:continue
    j=J[x[t]];u+=1;m=D(x[v]);q=x[SEC]=='Direct Administrative Costs'
    for k,(ix,z) in C.items():
        if z and not q:continue
        e=T[k][tuple(x[i] for i in ix)];e[j]+=m
        if not j:e[2]+=D(x[c] or 0)
cl=lambda s:' '.join(s.split())
for k,d in T.items():
    R=sorted(d.items(),key=(lambda z:z[0]) if k.startswith('years') else (lambda z:(-z[1][0],z[0])))
    with open(O/(k+'.tsv'),'w',encoding='utf-8') as f:
        f.write('\t'.join([s.lower().replace(' ','_').replace('-','_') for s in K[k][0]]+['obligations_usd','disbursements_usd','obligations_constant_usd'])+'\n')
        for q,m in R:f.write('\t'.join([cl(s) for s in q]+[f'{z:.0f}' for z in m])+'\n')
s=[sum(m[i] for m in T['sectors'].values()) for i in(0,1,2)]
(O/'source_file.tsv').write_text(f'sha256\trows_in_file\trows_used\tobligations_usd\tdisbursements_usd\tobligations_constant_usd\n{H.hexdigest()}\t{n}\t{u}\t{s[0]:.0f}\t{s[1]:.0f}\t{s[2]:.0f}\n')
