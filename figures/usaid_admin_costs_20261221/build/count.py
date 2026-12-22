"""Direct Administrative Costs against water, sanitation and basic education, from the tables that extract.py makes. Writes tables/comparison.tsv, by_year.tsv and inside.tsv, or compares them with --check."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables'
L=lambda n:list(csv.DictReader(open(T/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
M=(('obligations_usd','committed'),('disbursements_usd','paid out'),('obligations_constant_usd','committed, constant dollars'))
def make():
    S,P,Y,A=L('sectors.tsv'),L('purposes.tsv'),L('years.tsv'),L('admin_activities.tsv')
    out=['label_system\tmoney\tadministrative_usd\twater_and_sanitation_usd\tbasic_education_usd\ttogether_usd\ttimes\tadministrative_share_of_all_pct']
    for m,n in M:
        for sysn,R,k,a,w,e in(('U.S. government sector',S,'us_sector_name','Direct Administrative Costs','Water Supply and Sanitation','Basic Education'),('international sector (OECD)',P,'international_sector_name','Operating Expenses','Water Supply and Sanitation','Basic Education')):
            f=lambda q:sum(int(r[m]) for r in R if r[k]==q);x,y,z=f(a),f(w),f(e);t=sum(int(r[m]) for r in R)
            out.append(f'{sysn}\t{n}\t{x}\t{y}\t{z}\t{y+z}\t{D(x)/(y+z):.2f}\t{D(x)/t*100:.1f}')
    by=['label_system\tfiscal_year\tadministrative_usd\twater_and_sanitation_usd\tbasic_education_usd\ttimes']
    for sysn,R,k,ad in(('U.S. government sector',Y,'us_sector_name','Direct Administrative Costs'),('international sector (OECD)',L('years_international.tsv'),'international_sector_name','Operating Expenses')):
        g={}
        for r in R:g.setdefault(r['fiscal_year'],{})[r[k]]=int(r['obligations_usd'])
        for y,d in sorted(g.items()):
            a,w,e=(d.get(x,0) for x in(ad,'Water Supply and Sanitation','Basic Education'));by.append(f'{sysn}\t{y}\t{a}\t{w}\t{e}\t{D(a)/(w+e):.2f}')
    q=[('the name of the activity is redacted',lambda n:n.startswith('USAID redacted this field')),('USAID Travel and Transportation',lambda n:n=='USAID Travel and Transportation'),('Capital Security Cost Sharing - USAID share to construct new embassy compounds',lambda n:n=='Capital Security Cost Sharing - USAID share to construct new embassy compounds'),('all',lambda n:True)]
    ins=['what\tactivity_names\tobligations_usd']
    for n,f in q:
        R=[r for r in A if f(r['activity_name'])];ins.append(f"{n}\t{len({r['activity_name'] for r in R})}\t{sum(int(r['obligations_usd']) for r in R)}")
        if n.startswith('the name of the activity is redacted'):U=[r for r in R if r['implementing_partner_name']=='U.S. Government - U.S. Agency for International Development'];ins.append(f"of it, USAID itself is the listed partner\t{len({r['activity_name'] for r in U})}\t{sum(int(r['obligations_usd']) for r in U)}")
    return {'comparison.tsv':out,'by_year.tsv':by,'inside.tsv':ins}
if __name__=='__main__':
    for n,x in make().items():
        t='\n'.join(x)+'\n'
        if '--check' in sys.argv:
            if (T/n).read_text(encoding='utf-8')!=t:sys.exit('count: FAIL '+n)
        else:(T/n).write_text(t,encoding='utf-8')
    print('count: PASS' if '--check' in sys.argv else 'tables written')
