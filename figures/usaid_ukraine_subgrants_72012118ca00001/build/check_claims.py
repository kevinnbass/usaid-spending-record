"""Check the source extracts, claims and drawing references without rendering a picture."""
import argparse
from collections import Counter
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import evidence
import sources
from record import ROOT, SUB_ADDRESS, SUB_WORK, CODE, amounts, check, digest, rows

def same_as_saved(files):
    for name,data in files.items():
        check((ROOT/name).read_bytes()==data,'rebuilt file differs '+name)

def manifest():
    pinned = {}
    for line in (ROOT/'MANIFEST.sha256').read_text(encoding='utf-8').splitlines():
        sha,name = line.split('  ',1)
        check(name not in pinned,'repeated manifest member')
        check(digest((ROOT/name).read_bytes())==sha,'manifest mismatch '+name)
        pinned[name] = sha
    found = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()
             and p.relative_to(ROOT).parts[0] not in {'rebuild','rebuilt'}
             and '__pycache__' not in p.relative_to(ROOT).parts and p!=ROOT/'MANIFEST.sha256'}
    check(found==set(pinned),'manifest inventory '+repr(sorted(found ^ set(pinned))))
    return pinned

def check_windows(files):
    sub = rows(files['record/subgrants.tsv'])
    cy = {r['report_id'] for r in sub if r['cy2022']=='1'}
    fy = {r['report_id'] for r in sub if r['fy2022']=='1'}
    ids = {r['report_id'] for r in sub}
    check(len(ids)==len(sub),'repeated ID in subgrant table')
    check(cy=={r['report_id'] for r in sub if r['date'].startswith('2022-')}
          and fy=={r['report_id'] for r in sub if '2021-10-01'<=r['date']<'2022-10-01'},'date window flags')
    groups = {'FY2022_only':fy-cy,'both':cy&fy,'CY2022_only':cy-fy,
              'FY2022':fy,'CY2022':cy,'either_window':cy|fy,'all_saved':ids}
    windows = rows(files['record/windows.tsv'])
    check([r['window'] for r in windows]==list(groups),'window inventory')
    for win in windows:
        wanted = groups[win['window']]
        group = [r for r in sub if r['report_id'] in wanted]
        dates = {r['date'] for r in group}
        total = sum(Decimal(r['amount_usd']) for r in group)
        check(len(wanted)==int(win['distinct_subgrant_ids'])==int(win['UA_in_both']) and
              len(dates)==int(win['distinct_date_values']) and
              total==Decimal(win['reported_amount_usd']),'window arithmetic '+win['window'])
    return len(cy),len(fy),len(cy&fy)

def verify_labels(files,prime,batch):
    n,usd,start,end = amounts(prime,batch)
    labels = rows(files['record/labels.tsv'])
    text = ' '.join(r['text'] for r in labels)
    needed = [
        f'{n} of {n} reported subgrant IDs carry Ukraine’s code twice.',
        f'${usd:,.2f} reported under one USAID agreement.',
        'Ukraine (UA) for both the subrecipient’s address and the place of performance.',
        'Prime recipient '+prime['recipient']['recipient_name'],
        '1275 First St NE, Washington, DC Place of performance Ukraine',
        'USAID names Internews as the implementing partner.',
        'USAID activity sheet, p. 96 p. 97 Implementing Partner(s) / POC: Internews,',
        'These reports don’t show how much was paid or whether they cover all the program’s subgrants.',
        f"USAspending · {prime['fain']} · Subgrant dates {start.year}–{end.year}"]
    for phrase in needed:
        check(phrase in text,'missing figure statement '+phrase)
    alt = files['ALT.txt'].decode()
    for phrase in (f'{n} of {n}',f'${usd:,.2f}',start.isoformat(),end.isoformat(),prime['fain'],
                   'UA (Ukraine) for both', 'The Washington address is attached to the generic listing.',
                   'do not establish how much was paid or whether every subgrant is included.'):
        check(phrase in alt,'missing ALT statement '+phrase)
    return labels

def verify_links(files,prime,batch):
    record = rows(files['record/record.tsv'])
    by_id = {r['id']:r for r in record}
    check(len(by_id)==len(record),'record ID collision')
    for ref in {r['source_file'] for r in record}:
        check(ref in files or (ROOT/ref).is_file(),'record source '+ref)
    elements = rows(files['elements.tsv'])
    claims = rows(files['claims.tsv'])
    for table,id_field,link in ((claims,'claim_id','rests_on'),(elements,'element','record_ids')):
        check(len({r[id_field] for r in table})==len(table),'drawing or claim ID collision')
        for r in table:
            if r.get('kind') in ('rule','background','accent'):
                continue
            check(set(r[link].split(evidence.DELIM))<=by_id.keys(),'missing record link '+r[id_field])
    labels = verify_labels(files,prime,batch)
    drawn = [e for e in elements if e['kind'] in ('text','crop')]
    check([e['text'] for e in drawn]==[r['text'] for r in labels],'label inventory')
    for e,line,refs in zip(drawn,labels,evidence.LABEL_REFS,strict=True):
        check(e['record_ids']==evidence.DELIM.join(refs.split()),'label record references')
        check(e['left']==line['left'] and e['top']==line['top'] and e['right']==line['right']
              and int(e['bottom'])+16*int(e['kind']=='crop')==int(line['bottom']),'label position')
    kinds = Counter(e['kind'] for e in elements)
    check(kinds=={'text':19,'crop':2,'underline':2,'square':len(batch),'background':1,'accent':1,'rule':6},
          'drawing element inventory')
    marks = rows(files['marks.tsv'])
    squares = [e for e in elements if e['kind']=='square']
    sub = rows(files['record/subgrants.tsv'])
    check(len(marks)==len(batch)==len(sub)==len(squares),'mark count')
    positions = set()
    for i,(m,item,cell,s) in enumerate(zip(marks,batch,squares,sub,strict=True),1):
        f = item['fields']
        rid = evidence.report_key(i)
        check(cell['record_ids']==rid and by_id[rid]['value']==m['reported_ID']==s['report_id']
              and m['reported_ID']==f['Sub-Award ID'] and int(m['square'])==i==int(s['square'])
              and m['source']==item['page']==s['source'] and int(m['result'])==item['result']==int(s['result'])
              and Decimal(m['reported_USD'])==Decimal(f['Sub-Award Amount'])==Decimal(s['amount_usd'])
              and m['date']==f['Sub-Award Date']==s['date']
              and m['address_country']==f[SUB_ADDRESS][CODE]==s['recipient_code']
              and m['performance_country']==f[SUB_WORK][CODE]==s['performance_code'],'mark evidence '+str(i))
        x,y,d = map(int,(m['left'],m['top'],m['size']))
        check(tuple(int(cell[k]) for k in ('left','top','right','bottom'))==(x,y,x+d,y+d)
              and (x,y) not in positions,'square geometry')
        positions.add((x,y))
    return len(claims),len(elements),len(marks)

def read_sources(directory=None,pictures=False):
    refs = sources.read_catalog()
    prime,batch = sources.reports(refs,directory)
    extracts = sources.documents(refs,pictures)
    extracts['record/inputs/reports.jsonl'] = sources.json_lines(batch)
    return prime,batch,extracts

def report(files,prime,batch):
    cy,fy,overlap = check_windows(files)
    claim_n,element_n,mark_n = verify_links(files,prime,batch)
    n,total,first,last = amounts(prime,batch)
    print(f'Reported IDs {n} | USD {total:,.2f} | {first} to {last}')
    print(f'2022 IDs | calendar {cy} | federal fiscal {fy} | in both {overlap}')
    print(f'Claims {claim_n} | drawing elements {element_n} | distinct squares {mark_n}')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pages',type=Path,help='optional directory of original saved FYyyyy/pNNNN.json pages')
    args = parser.parse_args()
    manifest()
    prime,batch,extracts = read_sources(args.pages)
    files = evidence.tables(prime,batch,extracts)
    same_as_saved(files)
    for name in ('record/labels.tsv','elements.tsv','marks.tsv','ALT.txt'):
        files[name] = (ROOT/name).read_bytes()
    report(files,prime,batch)
    print('Claims and sources match.')

if __name__=='__main__':
    main()
