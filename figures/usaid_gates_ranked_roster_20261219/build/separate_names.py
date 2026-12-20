"""Read the saved Gates grant file for separately printed grantee names, offices and the date boundary."""
import argparse,csv,hashlib,io,sys
from decimal import Decimal as D
from collections import defaultdict,Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from recount import ENTRY,IN,read,validate
from details import write,money
LABELS={'The GAVI Campaign':'GAVI campaign','GAVI Alliance':'GAVI alliance',
'World Health Organization':'WHO Geneva','Johns Hopkins University':'Johns Hopkins',
'Johns Hopkins University School of Medicine':'Hopkins schools',
'Johns Hopkins University Bloomberg School of Public Health':'Hopkins schools',
'Johns Hopkins Center for Communication Programs':'Hopkins center',
'FHI Solutions LLC':'FHI Solutions','Family Health International':'FHI',
'PATH Drug Solutions':'PATH related','PATH Vaccine Solutions':'PATH related','PATH':'PATH',
'United States Fund for UNICEF':'US fund','UNICEF Headquarters':'UNICEF',
'International Bank for Reconstruction and Development':'IBRD',
'International Development Association':'IDA'}
FIELDS=['GRANT ID','GRANTEE','GRANTEE COUNTRY','GRANTEE CITY','DATE COMMITTED','AMOUNT COMMITTED']
def validate_names(rows):
    by=defaultdict(list)
    all_ids=set()
    for r in rows:
        assert r['source_id']=='G1'
        assert r['GRANT ID'] not in all_ids,r['GRANT ID']
        all_ids.add(r['GRANT ID'])
        by[r['group']].append(r)
    summed={group:sum(D(r['AMOUNT COMMITTED']) for r in items) for group,items in by.items()}
    names={r['GRANTEE'] for r in rows}
    offices={x for x in names if x.startswith('World Health Organization ')}
    assert len(offices)==13 and money(summed['WHO offices'])=='$1.41B'
    assert all(r['GRANTEE'] in offices for r in by['WHO offices'])
    for k,value in {'IBRD':1827856781,'IDA':216744358,'WHO Geneva':4637576406,'US fund':2142825783,
        'UNICEF':319176587,'FHI Solutions':155181446,'PATH related':517560632,
        'Hopkins schools':248298299,'Hopkins center':43991555,'GAVI campaign':1137924662}.items():
        assert value==summed[k],k
    assert len(by['IBRD'])==257
    assert len(by['UNICEF'])==2 and {r['DATE COMMITTED'][:4] for r in by['UNICEF']}=={'2008'}
    assert set(LABELS.values())|{'WHO offices','Before Oct 2000'}==set(by)
    earlier=[r for r in rows if r['DATE COMMITTED']<'2000-10' and r['in_match']=='yes']
    assert sum(D(r['AMOUNT COMMITTED']) for r in earlier)==851403951
    return summed,len(offices),len(earlier)
def main(grants,destination):
    spec=next(r for r in read(ENTRY/'sources.tsv') if r['source_id']=='G1')
    source=grants.read_bytes()
    validate(grants,spec,hashlib.sha256(source).hexdigest())
    table=io.StringIO(source.decode('utf-8-sig'),newline='')
    table.readline()
    matches={(r['grantee_as_printed'],r['country_as_printed']) for r in read(IN/'GATES_GRANTEES_848.tsv',True)}
    kept=[]
    ukraine=Counter()
    for n,row in enumerate(csv.DictReader(table),1):
        name=row['GRANTEE']
        key=name,row['GRANTEE COUNTRY']
        matched=key in matches
        group=LABELS.get(name)
        if not group and name.startswith('World Health Organization '): group='WHO offices'
        if not group and matched and row['DATE COMMITTED']<'2000-10': group='Before Oct 2000'
        if 'ukraine' in ' '.join(row.values()).lower(): ukraine[group or 'other']+=1
        if group:
            kept.append(dict(source_id='G1',record_after_header=n,group=group,in_match='yes' if matched else 'no',
                          **{k:row[k] for k in FIELDS}))
    assert not ukraine.get('IBRD',0) and sum(ukraine.values())>0
    total,n,earlier=validate_names(kept)
    write(destination,kept)
    print('Subset',len(kept),'grant IDs, WHO offices',n,'listed commitments',total['WHO offices'],
          'matched grants before October 2000',earlier)
    print('Grants naming Ukraine in a listed field',sum(ukraine.values()),'IBRD',ukraine.get('IBRD',0))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('grants',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    main(args.grants,args.output)
