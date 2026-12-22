"""USAID's money by the home of the partner. Reads ../../usaid_largest_partners/record/partners_all.tsv (or the path given), writes tables/parts.tsv and tables/largest.tsv, or compares with --check.
The home is the government's own sub-category: '... - United States' is American, '... - Non United States' is foreign, everything else is neither."""
import csv,sys
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path as P
H=P(__file__).resolve().parent.parent;a=[x for x in sys.argv[1:] if not x.startswith('--')];SRC=P(a[0]) if a else H.parent/'usaid_largest_partners/record/partners_all.tsv'
R=list(csv.DictReader(open(SRC,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
def part(r):
    s=r['partner_subcategory']
    if s.endswith('Non United States'):return 'Foreign partners'
    if s.endswith('- United States'):return 'American partners'
    return 'UN bodies, the World Bank and other multilateral bodies' if r['partner_category']=='Multilateral' else 'International charities, partnerships and networks'
ORDER=['American partners','UN bodies, the World Bank and other multilateral bodies','Foreign partners','International charities, partnerships and networks']
def tables(R):
    v=lambda r:D(r['obligations']);T=sum(map(v,R));S=Counter();N=Counter();W=Counter();G=Counter()
    for r in R:
        k=(part(r),r['partner_subcategory']);S[k]+=v(r);N[k]+=1;G[k[0]]+=v(r)
        if r['group']=='name withheld':W[k]+=v(r)
    A=['part\tpartner_subcategory\tpartner_ids\tobligations_usd\tshare_pct\tname_withheld_usd']
    for g in ORDER:
        A.append('\t'.join((g,'ALL',str(sum(n for k,n in N.items() if k[0]==g)),f'{G[g]:.0f}',f'{G[g]/T*100:.2f}',f'{sum(w for k,w in W.items() if k[0]==g):.0f}')))
        A+=['\t'.join((g,k[1],str(N[k]),f'{x:.0f}',f'{x/T*100:.2f}',f'{W[k]:.0f}')) for k,x in sorted(S.items(),key=lambda q:(-q[1],q[0])) if k[0]==g]
    A.append('\t'.join(('WHOLE','ALL',str(len(R)),f'{T:.0f}','100.00',f'{sum(W.values()):.0f}')))
    B=['part\tplace\tpartner\tpartner_subcategory\tobligations_usd']
    for g in ORDER:
        q=sorted((r for r in R if part(r)==g and r['group'] not in('name withheld','names no partner')),key=lambda r:(-v(r),r['partner_name_as_printed']))[:15]
        B+=['\t'.join((g,str(i),r['partner_name_as_printed'],r['partner_subcategory'],f'{v(r):.0f}')) for i,r in enumerate(q,1)]
    return '\n'.join(A)+'\n','\n'.join(B)+'\n'
if __name__=='__main__':
    x=tables(R)
    for n,t in zip(('parts.tsv','largest.tsv'),x):
        p=H/'tables'/n
        if '--check' in sys.argv:
            if p.read_text(encoding='utf-8')!=t:sys.exit('count: FAIL '+n)
        else:p.write_text(t,encoding='utf-8')
    print('count: PASS' if '--check' in sys.argv else 'tables written')
