"""Water and sanitation in USAID's commitments, from the tables that extract.py makes. Writes tables/summary.tsv, ranking.tsv and by_year.tsv, or compares them with --check."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';W='Water Supply and Sanitation'
L=lambda n:list(csv.DictReader(open(T/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));o=lambda r,m='obligations_usd':int(r[m])
def make():
    S,I,Y=L('sectors.tsv'),L('international_sectors.tsv'),L('years.tsv');out=['what\tusd\tof_usd\tshare_pct']
    row=lambda n,a,b:out.append(f'{n}\t{a}\t{b}\t{D(a)/b*100:.2f}')
    for m,n in(('obligations_usd','committed'),('disbursements_usd','paid out'),('obligations_constant_usd','committed, constant dollars')):
        for s,R,k in(('U.S. government sector',S,'us_sector_name'),('international sector (OECD)',I,'international_sector_name')):row(f'water and sanitation, {s}, {n}',sum(o(r,m) for r in R if r[k]==W),sum(o(r,m) for r in R))
    w=sum(o(r) for r in S if r['us_sector_name']==W);C={r['country_name']:o(r) for r in L('water_countries.tsv')};P={r['international_purpose_name']:o(r) for r in L('water_purposes.tsv')}
    for c in('Jordan','West Bank and Gaza','Democratic Republic of the Congo'):row('of the water money, country '+c,C[c],w)
    row('of the water money, Jordan with the West Bank and Gaza',C['Jordan']+C['West Bank and Gaza'],w)
    q='Water sector policy and administrative management';row('of the water money, purpose '+q,P[q],w)
    u=sum(o(r) for r in L('ukraine_macroeconomic.tsv') if r['fiscal_year']=='2023' and r['activity_name']=='Macroeconomic Support');row('Ukraine, activity Macroeconomic Support, fiscal year 2023, against 25 years of water',u,w)
    t=sum(map(o,S));rk=['place\tus_category_name\tus_sector_name\tobligations_usd\tcents_of_a_dollar']+[f"{i}\t{r['us_category_name']}\t{r['us_sector_name']}\t{o(r)}\t{D(o(r))/t*100:.2f}" for i,r in enumerate(sorted(S,key=lambda r:(-o(r),r['us_sector_name'])),1)]
    g={}
    for r in Y:
        e=g.setdefault(r['fiscal_year'],[0,0]);e[1]+=o(r)
        if r['us_sector_name']==W:e[0]+=o(r)
    return {'summary.tsv':out,'ranking.tsv':rk,'by_year.tsv':['fiscal_year\twater_usd\tall_usd\tcents_of_a_dollar']+[f'{y}\t{a}\t{b}\t{D(a)/b*100:.2f}' for y,(a,b) in sorted(g.items())]}
if __name__=='__main__':
    for n,x in make().items():
        t='\n'.join(x)+'\n'
        if '--check' in sys.argv:
            if (T/n).read_text(encoding='utf-8')!=t:sys.exit('count: FAIL '+n)
        else:(T/n).write_text(t,encoding='utf-8')
    print('count: PASS' if '--check' in sys.argv else 'tables written')
