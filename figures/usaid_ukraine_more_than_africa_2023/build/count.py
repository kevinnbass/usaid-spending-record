"""Ukraine against Africa in USAID's money, from the tables that extract.py makes. Writes tables/comparison.tsv, by_year.tsv, africa_2023.tsv and summary.tsv, or compares them with --check.
Africa is the file's region "Sub-Saharan Africa" with Algeria, Egypt, Libya, Morocco and Tunisia, which the file puts in "Middle East and North Africa"."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
T=Path(__file__).resolve().parent.parent/'tables';L=lambda n:list(csv.DictReader(open(T/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE));NA=('Algeria','Egypt','Libya','Morocco','Tunisia');M=(('obligations_usd','committed'),('disbursements_usd','paid out'))
AF=lambda r:r['region_name']=='Sub-Saharan Africa' or r['country_name'] in NA;UA=lambda r:r['country_name']=='Ukraine';WO=lambda r:r['country_name']=='World'
def make():
    R=L('countries_by_year.tsv');U=L('ukraine_2023.tsv');W=L('world_2023.tsv');s=lambda y,m,f=lambda r:1:sum(int(r[m]) for r in R if r['fiscal_year']==y and f(r));c=['money\tukraine_usd\tafrica_usd\ttimes\tsub_saharan_africa_usd\tnorth_africa_usd\tfiled_under_world_usd\tof_that_administrative_costs_usd\tafrica_with_all_of_world_usd\tafrica_with_world_without_administrative_costs_usd\tall_usaid_usd\tukraine_share_pct']
    for m,n in M:
        u,a,w,t=s('2023',m,UA),s('2023',m,AF),s('2023',m,WO),s('2023',m);na=s('2023',m,lambda r:r['country_name'] in NA);ad=sum(int(r[m]) for r in W if r['us_sector_name']=='Direct Administrative Costs')
        c.append(f'{n}\t{u}\t{a}\t{D(u)/a:.2f}\t{a-na}\t{na}\t{w}\t{ad}\t{a+w}\t{a+w-ad}\t{t}\t{D(u)/t*100:.1f}')
    y=['fiscal_year\tukraine_committed_usd\tafrica_committed_usd\tukraine_paid_out_usd\tafrica_paid_out_usd\tall_committed_usd\tall_paid_out_usd']+['\t'.join([str(k)]+[str(s(str(k),m,f)) for m,f in((M[0][0],UA),(M[0][0],AF),(M[1][0],UA),(M[1][0],AF),(M[0][0],lambda r:1),(M[1][0],lambda r:1))]) for k in range(2001,2026)]
    q=sorted((r for r in R if r['fiscal_year']=='2023' and AF(r)),key=lambda r:(-int(r['obligations_usd']),r['country_name']));f=['country_name\tregion_name\tobligations_usd\tdisbursements_usd']+[f"{r['country_name']}\t{r['region_name']}\t{r['obligations_usd']}\t{r['disbursements_usd']}" for r in q]
    k=[r for r in U if r['activity_name']=='Macroeconomic Support'];u=s('2023',M[0][0],UA);mm=sum(int(r['obligations_usd']) for r in k);sec={}
    for r in U:sec[r['us_sector_name']]=sec.get(r['us_sector_name'],0)+int(r['obligations_usd'])
    z=['what\tvalue',f'Ukraine, activity Macroeconomic Support, committed, usd\t{mm}',f'its share of the Ukraine money, pct\t{D(mm)/u*100:.1f}',f"its partner\t{' | '.join(sorted({r['implementing_partner_name'] for r in k}))}",f'Ukraine without that activity, usd\t{u-mm}',f"largest in Africa\t{q[0]['country_name']}, {q[0]['obligations_usd']}",f"Ukraine, humanitarian relief sector, usd\t{sec.get('Protection, Assistance and Solutions',0)}",f"years 2001 to 2025 in which Ukraine is ahead of Africa, committed\t{', '.join(x.split(chr(9))[0] for x in y[1:] if int(x.split(chr(9))[1])>int(x.split(chr(9))[2]))}",f"the same, paid out\t{', '.join(x.split(chr(9))[0] for x in y[1:] if int(x.split(chr(9))[3])>int(x.split(chr(9))[4]))}",f"largest year of all, committed\t{max(range(2001,2026),key=lambda k:s(str(k),M[0][0]))}"]
    return {'comparison.tsv':c,'by_year.tsv':y,'africa_2023.tsv':f,'summary.tsv':z}
if __name__=='__main__':
    for n,x in make().items():
        t='\n'.join(x)+'\n'
        if '--check' in sys.argv:
            if (T/n).read_text(encoding='utf-8')!=t:sys.exit('count: FAIL '+n)
        else:(T/n).write_text(t,encoding='utf-8')
    print('count: PASS' if '--check' in sys.argv else 'tables written')
