"""Additional counts and display names for the four pictures."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
import csv,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from recount import ENTRY,IN,COLS,MACRO,read,column

NAMES=(
    'World Bank (IBRD)', 'World Food Programme', 'Global Fund (direct award)',
    'GAVI Alliance', 'Family Health International', 'Catholic Relief Services',
    'UNICEF Headquarters', 'International Organization for Migration', 'World Health Organization',
    'Jhpiego Corporation','Save the Children Federation','Mercy Corps (Prosper Global since September 2026)',
    'JSI Research & Training Institute','RTI International','World Vision','CARE',
    'Population Services International','Johns Hopkins University','UN Food and Agriculture Organization',
    'Management Sciences for Health','Global Communities, Inc. / Global Communities',
    'International Rescue Committee','Abt Global LLC','Academy for Educational Development',
    'Palladium International LLC','UNAIDS','Pathfinder International','International Medical Corps',
    'IntraHealth International','Winrock International','KNCV Tuberculosis Foundation','PATH',
    'Education Development Center','University of North Carolina at Chapel Hill',
    'The Asia Foundation','Anova Health Institute','Elizabeth Glaser Pediatric AIDS Foundation',
    'ACTED','Wits Health Consortium','International AIDS Vaccine Initiative')
CHANNELS=('Three awards for Ukraine','Bank as trustee for the Global Fund','Research and CGAP awards',
          'Global Partnership for Education','Other World Bank awards')
MFG='fa_economic_development_of_which_macroeconomic_foundation_for_growth'
USAID='usas_prime_span'
GATES='gates_committed_reader'

def money(x):
    value=D(x)
    n=abs(value)
    if n>=D('1e9'): s=f'{n/D("1e9"):.2f}B'
    elif n>=D('1e6'): s=f'{n/D("1e6"):.1f}M'
    else: s=f'{n:,.0f}'
    return ('−' if value<0 else '')+'$'+s

def ratio(x,y):
    return f'{D(x)*100/D(y):.1f}'

def write(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f, list(rows[0]),delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def prepare(out):
    base=out/'record'
    oc='record/inputs/ORG_CATEGORY_checked.tsv'
    mc='record/matched_organisations.tsv'
    ba='record/inputs/BANK_ALL_YEARS_AWARDS.tsv'
    us='record/inputs/USASPENDING_UNITS.tsv'
    d={r['row_id']:r for r in read(ENTRY/oc)}
    matches={r['row_id']:r for r in read(base/'matched_organisations.tsv')}
    ordered=sorted((r for r in d.values() if r['rank_fy_span']),key=lambda r:int(r['rank_fy_span']))
    assert [int(r['rank_fy_span']) for r in ordered]==list(range(1,848))
    assert set(matches)=={r['row_id'] for r in ordered}|{'R0021'}
    assert all(D(a[USAID])>=D(b[USAID]) for a,b in zip(ordered,ordered[1:]))
    for k,q in matches.items():
        r=d[k]
        assert q['rank_by_usaid_fy2001_2025']==r['rank_fy_span']
        assert q['name_on_gates_list']==r['name_on_gates_list']
        assert q['gates_ids']==r['gates_ids']
        assert D(q['usaid_prime_obligations_fy2001_2025_usd'])==D(r[USAID])
        assert D(q['gates_committed_usd'])==D(q['gates_committed_usd_sum_of_ids'])==D(r[GATES])
    records=list(read(base/'record.tsv'))
    vals={r['id']:r['value'] for r in records}
    assert len(vals)==len(records)
    new=[]
    def add(k,v,desc,table,where,fields,words=''):
        assert k not in vals,k
        vals[k]=str(v)
        new.append(dict(id=k,value=str(v),what=desc,source_file=table,source_row=where,source_column=fields,source_words=words))
    def total(rows,field): return sum(D(r[field]) for r in rows)
    def equal(k,amount):
        assert D(vals[k])==amount,(k,vals[k],amount)
    top=ordered[:40]
    rest=ordered[40:]
    for rows,k1,k2 in [(top,'STORY:top40_usas','STORY:gates_top40'),(rest,'OTHER:total','OTHER:gates'),(ordered,'WHOLE:usas','WHOLE:gates_drawn')]:
        equal(k1,total(rows,USAID))
        equal(k2,total(rows,GATES))
    equal('WHOLE:n_orgs',len(matches))
    equal('WHOLE:n_drawn',len(ordered))
    equal('OTHER:n',len(rest))
    add('CUT:top',len(top),'Largest by net USAID prime obligations in the overlap',oc,'ranks 1 through 40','rank_fy_span')
    add('CUT:gates_share',ratio(total(top,GATES),total(ordered,GATES)),'Share of listed commitments for the top forty',oc,'rank 1–40 / rank 1–847',GATES)
    larger=[r for r in top if D(r[GATES])>D(r[USAID])]
    add('CUT:larger',len(larger),'Number among the top forty with larger Gates commitments',oc,','.join(r['row_id'] for r in larger),GATES+' > '+USAID)
    assert [int(r['rank_fy_span']) for r in larger]==[9,32,40]
    for rank,r in enumerate(top,1):
        k=r['row_id']
        key=f'ORG:{k}'
        assert int(vals[key+':rank'])==rank
        equal(key+':total',D(r[USAID]))
        equal(key+':gates',D(r[GATES]))
        add(key+':print',NAMES[rank-1],'Display name',mc,k,'name_on_gates_list, names_in_usaspending',r['name_on_gates_list'])
    for i,name in enumerate(CHANNELS,1):
        k=f'R0001-C{i}'
        add('CH:'+k+':print',name,'Bank component, never added to the parent total',
            ba if i==3 else oc, 'all seven' if i==3 else k,'subject' if i==3 else 'row_kind, name_on_gates_list',
            'CGAP and research awards' if i==3 else d[k]['name_on_gates_list'])
    comps=[d[f'R0001-C{i}'] for i in range(1,6)]
    equal('ORG:R0001:total',total(comps,USAID))
    equal('GF:with_trustee',D(d['R0003'][USAID])+D(comps[1][USAID]))
    seven=list(read(ENTRY/ba))
    tx=list(read(IN/'BANK_ALL_YEARS_TRANSACTIONS.tsv'))
    assert len({r['transaction_key'] for r in tx})==len(tx)
    assert len({r['award'] for r in seven})==7
    for a in seven:
        items=[r for r in tx if r['award']==a['award'] and r['counts_in_bank']=='yes']
        assert len(items)==int(a['actions'])
        assert total(items,'obligations')==D(a['ibrd_obligations_usd'])
        assert any(r['transaction_key']==a['transaction_key'] and a['source_text'] in (r['description'],r['base_description']) for r in items)
    for kind in ['Research','CGAP']:
        add('BANK:'+kind,total([r for r in seven if r['group']==kind],'ibrd_obligations_usd'),'Net obligations within the seven-award subtotal',ba,kind,'ibrd_obligations_usd')
    equal('CH:R0001-C3:total',D(vals['BANK:Research'])+D(vals['BANK:CGAP']))
    units=defaultdict(set)
    for r in read(ENTRY/us): units[r['row_id']].add(r['relationship'])
    assert set(units)==set(matches)
    bysign={'positive':[],'zero':[],'negative':[]}
    for r in rest:
        value=D(r[USAID])
        sign='positive' if value>0 else 'negative' if value<0 else 'zero'
        bysign[sign].append(r)
    for label,rows in bysign.items():
        for key,value,fields in [('count',len(rows),'rank_fy_span'),('usaid',total(rows,USAID),USAID),('gates',total(rows,GATES),GATES)]:
            add(f'SIGN:{label}:{key}',value,f'{key} for organizations with {label} net obligations beyond rank 40',oc,
                f'rank_fy_span > 40, {label} '+USAID,fields)
    zero_only=[r for r in bysign['zero'] if units[r['row_id']]=={'sub'}]
    assert {r['row_id'] for r in zero_only}=={k for k,v in units.items() if v=={'sub'}}
    add('SIGN:sub',len(zero_only),'Of the zero group, matched to a subrecipient only',us,'relationship set equals sub','row_id, relationship')
    add('SIGN:prime_zero',len(bysign['zero'])-len(zero_only),'Zero net amount with a matched prime unit',us,'remaining zero balances','row_id, relationship')
    for p,key,ident in [('USAID','U1.FY2007 through U1.FY2026, U2.FY2001 through U2.FY2006 and U3','USAspending.gov'),
                         ('Gates','G1','Gates Foundation Committed Grants Database, updated December 1, 2026'),
                         ('FA','F1','ForeignAssistance.gov, September 2, 2026')]:
        add('SOURCE:'+p,ident,'Source and vintage','sources.tsv',key,'what, public_address')
    add('DATES:USAID','FY2001–2025','Fiscal years of net obligations','record/inputs/TOTALS_checked.tsv','shared_848','fy_first, fy_last')
    add('DATES:Gates','1994–2026','Calendar years covered by the full committed grants file','sources.tsv','G1','DATE COMMITTED in original')
    add('LABEL:IFC','International Finance Corporation',d['R0021']['reader_note'] or 'Mixed funds under this recipient unit','record/inputs/ORG_CHECKS.tsv','R0021','recount_note')
    add('CUT:reach',ratio(vals['WHOLE:reached'],vals['WHOLE:usas']),'Percentage with an award number join',oc,'ranked organizations','usas_span_awards_found_in_fa / usas_prime_span')
    add('CUT:withheld',next(r['fa_reached_partner_name_withheld_pct'] for r in read(IN/'TOTALS_checked.tsv') if r['group']=='shared_848'),'Share of linked obligations with a withheld partner name','record/inputs/TOTALS_checked.tsv','shared_848','fa_reached_partner_name_withheld_pct')
    add('DATES:legacy','October 2000','First month of the USAID fiscal-year span','record/inputs/TOTALS_checked.tsv','shared_848','fy_first minus one calendar year in October')
    add('CUT:unlinked',ratio(D(vals['WHOLE:usas'])-D(vals['WHOLE:reached']),D(vals['WHOLE:usas'])),'Share without a category-file join',oc,'ranked organizations','(usas_prime_span - usas_span_awards_found_in_fa) / usas_prime_span')
    for k,name in [('R0073','IDA'),('R0844','USfund')]:
        assert int(matches[k]['rank_by_usaid_fy2001_2025'])>40
        for field,tag in [('name_on_gates_list','name'),('rank_by_usaid_fy2001_2025','rank'),('gates_committed_usd','grants')]:
            add('OTHER:'+name+':'+tag,matches[k][field],'A separate grantee in the remaining group',mc,k,field)
    from separate_names import validate_names
    proof='record/inputs/SEPARATE_NAMES.tsv'
    grantee_values,offices,before=validate_names(list(read(ENTRY/proof)))
    for code,group in [('WHO','WHO offices'),('Gavi','GAVI campaign'),('FHI','FHI Solutions'),('PATH','PATH related'),
                      ('Hopkins','Hopkins schools'),('Center','Hopkins center'),('UNICEF','UNICEF'),('USfund','US fund'),('IDA','IDA')]:
        add('GRANTS:'+code,grantee_values[group],'Listed commitments for the named group',proof,group,'AMOUNT COMMITTED')
    add('GRANTS:WHO_offices',offices,'Separately named WHO offices',proof,'WHO offices','distinct GRANTEE')
    add('GRANTS:earlier_count',before,'Earlier matched grants',proof,'in_match yes and DATE COMMITTED < 2000-10','count GRANT ID')
    add('GRANTS:earlier_total',sum(D(r['AMOUNT COMMITTED']) for r in read(ENTRY/proof) if r['in_match']=='yes' and r['DATE COMMITTED']<'2000-10'),
        'Earlier matched commitments',proof,'in_match yes and DATE COMMITTED < 2000-10','AMOUNT COMMITTED')
    cats=[]
    for r in top+comps:
        ident=r['row_id']
        category=max(COLS,key=lambda c:D(r[column(c)]))
        den=D(r['fa_reached_obligations_span'])
        cat={'row_id':ident,'rank_by_net_usaid':r['rank_fy_span'],'name_or_component':vals[('CH:' if '-' in ident else 'ORG:')+ident+':print'],
             'USAID_net_prime_obligations':r[USAID],'Gates_listed_commitments':r[GATES] if '-' not in ident else '',
             'net_USAID_on_linked_numbers':r['usas_span_awards_found_in_fa'],'share_linked_pct':r['reached_share_of_usas_span_pct'],
             'FA_obligations_on_linked_numbers':r['fa_reached_obligations_span'],'largest_category_on_linked_part':category,
             'largest_pct':ratio(r[column(category)],den)}
        for c in COLS:
            cat[c+' USD']=r[column(c)]
            cat[c+' pct']=ratio(r[column(c)],den)
        cat['Economic Development of which '+MACRO+' USD']=r[MFG]
        cat['Economic Development of which '+MACRO+' pct']=ratio(r[MFG],den)
        cats.append(cat)
    counts=Counter(c['largest_category_on_linked_part'] for c in cats[:40])
    for c in COLS:
        equal('STORY:topcat_count:'+c,counts[c])
    write(base/'categories_by_rank.tsv',cats)
    write(base/'additional.tsv',new)
    return vals,ordered

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Use an output directory after make_record.py and make_matched.py')
    v,orgs=prepare(Path(sys.argv[1]))
    print('Inventory',len(v),'records,',len(orgs),'ranked')
    for k,x in v.items():
        if k.startswith(('CUT:','SIGN:','BANK:')): print(k,x)
