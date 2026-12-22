"""USAID and Afghanistan, from the government's own complete file.

    curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py [--out tables]

Reads about 4 million rows from standard input and writes tables/afghanistan_rows.tsv: every row of USAID on Afghanistan, fiscal 2001 to 2025, commitments (obligations) and payments (disbursements), rows of one year, partner, sector and kind added up. Writes the hash of the file and, added up apart from the rows, the two sums into tables/the_file.tsv. Prints the hash of the file it read."""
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
g=[I[k] for k in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Country Name','Current Dollar Amount','Implementing Partner Name','US Category Name','US Sector Name')]
A=defaultdict(float);C=defaultdict(float);n=0;Y={str(y) for y in range(2001,2026)}
for x in r:
    n+=1;ag,t,y,c,v,p,k,s=(x[i] for i in g)
    if ag!='USAID' or t not in('Obligations','Disbursements') or y not in Y:continue
    v=float(v);w='committed' if t=='Obligations' else 'paid_out'
    if c=='Afghanistan':C[w]+=v;A[(w,y,k,s,p)]+=v
q=lambda z:' '.join(z.split())
with open(O/'afghanistan_rows.tsv','w',encoding='utf-8') as o:
    o.write('kind\tfiscal_year\tcategory\tsector\tpartner\tusd\n');o.writelines('\t'.join(map(q,k))+f'\t{v:.2f}\n' for k,v in sorted(A.items()))
(O/'the_file.tsv').write_text(f"rows\t{n}\nsha256\t{S.h.hexdigest()}\ncommitted for Afghanistan, 2001 to 2025\t{C['committed']:.2f}\npaid out\t{C['paid_out']:.2f}\n");print(n,S.h.hexdigest())
