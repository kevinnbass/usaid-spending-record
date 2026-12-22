"""Counts every number of this page from tables/afghanistan_rows.tsv. Writes the small tables, or compares them with --check, and looks whether the README gives the same numbers."""
import csv,sys
from collections import defaultdict
from pathlib import Path
H=Path(__file__).resolve().parent.parent;T=H/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));e=[]
R=L('afghanistan_rows');C=dict(l.split('\t') for l in (T/'the_file.tsv').read_text(encoding='utf-8').strip().split('\n'));W=('2022','2023','2024','2025')
for r in R:r['usd']=float(r['usd'])
for w,k in(('committed','committed for Afghanistan, 2001 to 2025'),('paid_out','paid out')):
    if abs(sum(r['usd'] for r in R if r['kind']==w)-float(C[k]))>.5:e.append(w+': the rows do not add up to the sum of the file')
s=lambda w,f=lambda r:True,Y=W:sum(r['usd'] for r in R if r['kind']==w and r['fiscal_year'] in Y and f(r));red=lambda r:'Redacted' in r['partner'];hum=lambda r:r['category']=='Humanitarian Assistance';un=lambda r:r['partner']=='Multilateral - United Nations Organization Redacted'
f=lambda v:f'{v:.0f}'
S=[('what','committed','paid_out')]+[(n,f(s('committed',q)),f(s('paid_out',q))) for n,q in(('fiscal 2022 to 2025, all',lambda r:True),('of this, the partner is redacted',red),('of this, humanitarian assistance',hum),('of this, only the label of a United Nations organization, name redacted',un))]
S+=[('partner redacted, pct',*(f"{100*s(w,red)/s(w):.1f}" for w in('committed','paid_out'))),('humanitarian assistance, pct',*(f"{100*s(w,hum)/s(w):.1f}" for w in('committed','paid_out')))]
Y=[('fiscal_year','committed','committed_partner_redacted','paid_out','paid_out_partner_redacted')]+[(y,*(f(s(w,q,(str(y),))) for w in('committed','paid_out') for q in(lambda r:True,red))) for y in range(2001,2026)]
P=defaultdict(lambda:[0,0])
for r in R:
    if r['fiscal_year'] in W:P[r['partner']][r['kind']=='paid_out']+=r['usd']
PP=[('partner_as_the_file_prints_it','committed','paid_out')]+[(k,f(a),f(b)) for k,(a,b) in sorted(P.items(),key=lambda x:-x[1][0])]
t=(H/'README.md').read_text(encoding='utf-8') if (H/'README.md').exists() else ''
if t:
    for v in(s('committed'),s('committed',red),s('committed',hum),s('committed',un),s('paid_out'),s('paid_out',red)):
        if f'${v/1e6:,.1f} million' not in t:e.append(f'README lacks ${v/1e6:,.1f} million')
    for w in('committed','paid_out'):
        if f'{100*s(w,red)/s(w):.1f}%' not in t:e.append('README lacks the redacted share, '+w)
for n,x in(('summary',S),('by_year',Y),('partners_2022_to_2025',PP)):
    o='\n'.join('\t'.join(map(str,q)) for q in x)+'\n';p=T/(n+'.tsv')
    if '--check' in sys.argv:
        if p.read_text(encoding='utf-8')!=o:e.append(n+'.tsv differs')
    else:p.write_text(o,encoding='utf-8');print(o if n!='partners_2022_to_2025' else '\n'.join(o.split('\n')[:9]))
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
