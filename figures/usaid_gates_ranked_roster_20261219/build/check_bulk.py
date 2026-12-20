"""Compare every matched organization's dollars with summaries of dated bulk files.
Read-only by default. Pass a second positional output path to write a per-cell table.
"""
import csv
from decimal import Decimal as D
from collections import Counter, defaultdict
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from recount import ENTRY, IN, MACRO, COLS, read, column

def match(cache):
    pr,gr,fa = [json.loads((cache/f'{name}.json').read_text()) for name in ('prime','gates','foreign')]
    orgs = {r['row_id']:r for r in read(IN/'ORG_CATEGORY_checked.tsv') if '+' not in r['row_id']}
    gts = {r['gates_id']:r for r in read(IN/'GATES_GRANTEES_848.tsv')}
    rows = []
    def check(tab,ident,col,new,actual):
        rows.append([tab,ident,col,str(new),str(actual), 'agrees' if (new==actual) else 'differs'])
    def cash(tab,ident,col,usd,row):
        check(tab,ident,col,D(usd).quantize(D('.01')),D(row[col] or 0))
    gids=Counter(gid for r in orgs.values() if r['row_kind'].startswith('organisation') for gid in r['gates_ids'].split())
    assert gids.keys()==gts.keys()==gr['grants'].keys()
    assert all(v==1 for v in gids.values())
    for gid,r in gts.items():
        awards=gr['grants'][gid]
        dates=[x[1] for x in awards]
        check('GATES_GRANTEES',gid,'n_grants',len(awards),int(r['n_grants']))
        cash('GATES_GRANTEES',gid,'committed_usd',sum(D(x[2]) for x in awards),r)
        check('GATES_GRANTEES',gid,'first_date',min(dates),r['first_date'])
        check('GATES_GRANTEES',gid,'last_date',max(dates),r['last_date'])
    totals=defaultdict(lambda:defaultdict(D))
    awards=defaultdict(dict)
    for f,holders in pr['full'].items():
        den=sum(D(v) for v in holders.values() if D(v)>0)
        for h,raw in holders.items():
            if h=='other': continue
            net=D(raw)
            sp=D(pr['span'].get(f,{}).get(h,0))
            share=net/den if net>0 and den>0 else D(0)
            joined=f in fa['linked']
            for k in ([h,h+'-'+pr['channels'][f]] if h=='R0001' else [h]):
                t=totals[k]
                t['all']+=net
                t['USAID']+=sp
                t['count']+=1
                if joined:
                    t['joined']+=1
                    t['reached']+=sp
                    for cat,usd in fa['linked'][f].items():
                        t[cat]+=D(usd)*share
                awards[k][f]=dict(span=str(sp),share=str(share),linked=joined)
    def cashfield(cat):
        if cat==MACRO: return 'fa_economic_development_of_which_macroeconomic_foundation_for_growth'
        if cat=='W': return 'fa_reached_partner_name_withheld'
        if cat=='ALL': return 'fa_reached_obligations_span'
        return column(cat)
    for k,r in orgs.items():
        t=totals[k]
        if r['row_kind'].startswith('organisation'):
            gates=sum(D(x[2]) for gid in r['gates_ids'].split() for x in gr['grants'][gid])
            cash('ORG',k,'gates_committed_reader',gates,r)
            cash('ORG',k,'usas_prime_fy2001_2026_reader',t['all'],r)
        for field,what in [('usas_prime_span','USAID'),('usas_span_awards_found_in_fa','reached')]:
            cash('ORG',k,field,t[what],r)
        for name in COLS+(MACRO,'ALL','W'):
            cash('ORG',k,cashfield(name),t[name],r)
        check('ORG',k,'n_awards',int(t['count']),int(r['n_awards'] or 0))
        check('ORG',k,'n_awards_found_in_fa_span',int(t['joined']),int(r['n_awards_found_in_fa_span'] or 0))
    subset={k:totals[k] for k,r in orgs.items() if r['rank_fy_span']}
    ranks=sorted(subset,key=lambda k:int(orgs[k]['rank_fy_span']))
    for i,(k,expected) in enumerate(zip(ranks,sorted((t['USAID'] for t in subset.values()), reverse=True)),1):
        check('ORDER',k,'net_at_rank',expected,subset[k]['USAID'])
    groups={'all_usaid_managed':{k:D(v) for k,v in fa['base'].items()}}
    for n,group in ((847,'shared_848'),(40,'top40'),(15,'top15')):
        groups[group]={key:sum(subset[k][key] for k in ranks[:n]) for key in COLS+(MACRO,'ALL','W','reached','USAID')}
    # The corrected agency table adds the nine cent-rounded categories for these two groups.
    for g in ('top40','shared_848'):
        groups[g]['ALL']=sum(round(groups[g][c],2) for c in COLS)
    for r in read(IN/'TOTALS_checked.tsv'):
        name=r['line']
        key='ALL' if name.startswith('TOTAL') else MACRO if name.startswith(MACRO) else name
        group=groups[r['group']]
        label=r['group']+'/'+key
        cash('TOTALS',label,'obligations',group[key],r)
        check('TOTALS',label,'share_of_line_total_pct',round(100*group[key]/group['ALL'],1),D(r['share_of_line_total_pct']))
        if r['group']!='all_usaid_managed':
            cash('TOTALS',label,'usas_prime_span',group['USAID'],r)
            cash('TOTALS',label,'usas_span_awards_found_in_fa',group['reached'],r)
            for field,part,whole in [('reached_share_of_usas_span_pct','reached','USAID'),('fa_reached_partner_name_withheld_pct','W','ALL')]:
                check('TOTALS',label,field,round(100*group[part]/group[whole],1),D(r[field]))
    return rows,awards

def main(cache, path=None):
    rows,awards=match(cache)
    diff=[r for r in rows if r[-1]!='agrees']
    print('Cells',len(rows),'by table',dict(Counter(r[0] for r in rows)), 'matched awards',sum(len(f) for k,f in awards.items() if '-' not in k))
    print('Differences',len(diff),'by field',dict(Counter(r[2] for r in diff)))
    for row in diff[:8]: print(*row)
    if path:
        with Path(path).open('x',encoding='utf-8',newline='') as f:
            writer=csv.writer(f,delimiter='\t',lineterminator='\n')
            writer.writerow(['table','id','field','recomputed','in_input','verdict'])
            writer.writerows(rows)
    if diff: raise SystemExit(1)
if __name__=='__main__':
    if not 2<=len(sys.argv)<=3: raise SystemExit('Use the recount cache directory, then optionally a comparison file')
    main(*map(Path,sys.argv[1:]))
