"""USAID's commitments and payments by month, from the government's own complete file, against the tables of this page.

    curl -sS --fail https://s3.amazonaws.com/files.explorer.devtechlab.com/us_foreign_aid_complete.csv | python3 -IB build/extract.py

Reads about 4 million rows from standard input and adds up commitments (obligations) and payments (disbursements) of fiscal 2001 to 2025. The last line is extract: PASS when every table is the same."""
import csv,hashlib,io,sys
from collections import defaultdict
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';csv.field_size_limit(10**9);C=defaultdict(float);n=0
MON=dict(zip('OCT NOV DEC JAN FEB MAR APR MAY JUN JUL AUG SEP'.split(),'October November December January February March April May June July August September'.split()))
class S(io.RawIOBase):
    h=hashlib.sha256()
    def readable(s):return True
    def readinto(s,b):
        d=sys.stdin.buffer.read(len(b));s.h.update(d);b[:len(d)]=d;return len(d)
r=csv.reader(io.TextIOWrapper(io.BufferedReader(S(),1<<22),encoding='utf-8',newline=''));I={k.lstrip('\ufeff'):i for i,k in enumerate(next(r))}
g=[I[k] for k in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Transaction Date','US Category Name','Current Dollar Amount','Constant Dollar Amount')]
for x in r:
    n+=1;a,t,y,d,k,v,q=(x[i] for i in g)
    if a!='USAID' or t not in('Obligations','Disbursements') or not '2001'<=y<='2025':continue
    w=t[0];v=float(v);m=MON[d[2:5]] if len(d)==9 else 'no date';C[w,y,m]+=v
    if w=='O':C['K',y,m]+=float(q or 0)
    if w=='O' and m=='September':C['30',y]+=v*(d[:2]=='30');C['cat',k]+=v*(y=='2024')
L=lambda f:list(csv.DictReader(open(T/(f+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=set();done=0;Y=[str(i) for i in range(2001,2026)]
def same(f,a,b):
    global done
    done+=1
    if abs(int(a)-b)>1:e.add(f+'.tsv')
for z in L('by_month'):
    m=z['month_in_the_order_of_the_budget_year'];o=[C['O',y,m] for y in Y];same('by_month',z['committed'],sum(o));same('by_month',z['committed_without_fiscal_2002_to_2005'],sum(o)-sum(o[1:5]));p=[C['D',y,m] for y in Y];same('by_month',z['paid_out'],sum(p));same('by_month',z['paid_out_without_fiscal_2002_to_2005'],sum(p)-sum(p[1:5]))
for z in L('by_year'):
    y=z['fiscal_year'];o={m:C['O',y,m] for m in[*MON.values(),'no date']};same('by_year',z['committed'],sum(o.values()));same('by_year',z['committed_in_september'],o['September']);same('by_year',z['committed_without_a_date'],o['no date']);same('by_year',z['of_september_dated_the_30th'],C['30',y]);same('by_year',z['paid_out'],sum(C['D',y,m] for m in o));same('by_year',z['paid_out_in_september'],C['D',y,'September'])
    b=max(MON.values(),key=o.get)
    if y!='2001':
        same('by_year',z['committed_in_that_month'],o[b])
        if b!=z['month_with_the_most']:e.add('by_year.tsv')
for z in L('by_month_and_year'):same('by_month_and_year',z['committed'],C['O',z['fiscal_year'],z['month']]);same('by_month_and_year',z['paid_out'],C['D',z['fiscal_year'],z['month']])
for z in L('constant_dollars'):
    y=z['fiscal_year'];o={m:C['K',y,m] for m in[*MON.values(),'no date']};same('constant_dollars',z['committed'],sum(o.values()));same('constant_dollars',z['committed_in_september'],o['September']);b=max(MON.values(),key=o.get)
    if y!='2001':
        same('constant_dollars',z['committed_in_that_month'],o[b])
        if b!=z['month_with_the_most']:e.add('constant_dollars.tsv')
for z in L('september_2024_by_category'):same('september_2024_by_category',z['committed'],C['cat',z['category_on_the_ledger']])
print('rows',n,'sha256',S.h.hexdigest(),'numbers compared',done);print('extract: PASS' if not e else 'extract: DIFFERENT, a later build of the file or a changed table: '+', '.join(sorted(e)));sys.exit(bool(e))
