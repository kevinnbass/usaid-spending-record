"""USAID and the West Bank and Gaza, from the government's own complete file.

    curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py [--out tables]

Reads about 4 million rows from standard input and writes three small tables: by_year.tsv (fiscal 2022 to 2025, what USAID committed for the West Bank and Gaza, how much of it without a partner's name, and what it paid out), fiscal_2024_by_category.tsv, and the_file.tsv with the number of rows and the hash of the file it read. It prints nothing smaller than that, on purpose."""
import csv,hashlib,io,sys
from collections import defaultdict
from pathlib import Path
O=Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else Path(__file__).resolve().parent.parent/'tables'
csv.field_size_limit(10**9)
class S(io.RawIOBase):
    h=hashlib.sha256()
    def readable(s):return True
    def readinto(s,b):
        d=sys.stdin.buffer.read(len(b));s.h.update(d);b[:len(d)]=d;return len(d)
r=csv.reader(io.TextIOWrapper(io.BufferedReader(S(),1<<22),encoding='utf-8',newline=''));I={k.lstrip('\ufeff'):i for i,k in enumerate(next(r))}
g=[I[k] for k in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Country Name','Current Dollar Amount','Constant Dollar Amount','Implementing Partner Name','US Category Name')]
A=defaultdict(float);K=defaultdict(float);n=0;Y=('2022','2023','2024','2025')
for x in r:
    n+=1;ag,t,y,c,v,w,p,k=(x[i] for i in g)
    if ag!='USAID' or c!='West Bank and Gaza' or y not in Y:continue
    v=float(v or 0)
    if t=='Obligations':
        A[y,'committed']+=v;A[y,'constant']+=float(w or 0)
        if 'redacted' in p.lower():A[y,'redacted']+=v
        if y=='2024':K[' '.join(k.split())]+=v
    elif t=='Disbursements':A[y,'paid_out']+=v
f=lambda v:f'{v:.0f}'
(O/'by_year.tsv').write_text('fiscal_year\tcommitted\tof_it_partner_redacted\tpaid_out\tcommitted_in_constant_dollars\n'+''.join('\t'.join([y,f(A[y,'committed']),f(A[y,'redacted']),f(A[y,'paid_out']),f(A[y,'constant'])])+'\n' for y in Y),encoding='utf-8')
(O/'fiscal_2024_by_category.tsv').write_text('category\tcommitted\n'+''.join(f'{k}\t{f(v)}\n' for k,v in sorted(K.items(),key=lambda x:-x[1])),encoding='utf-8')
(O/'the_file.tsv').write_text(f'rows\t{n}\nsha256\t{S.h.hexdigest()}\n',encoding='utf-8');print(n,S.h.hexdigest())
