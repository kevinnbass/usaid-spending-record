"""Exercise controls for agreement selection, date windows, labels and square references."""
import argparse
from decimal import Decimal
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
from record import ROOT, CODE, SUB_ADDRESS, SUB_WORK, amounts, check, rows, tsv
import check_claims
import evidence
import sources

def reject(phrase, action):
    try:
        action()
    except (ValueError,RuntimeError) as exc:
        if phrase in str(exc):
            return 1
        raise
    raise AssertionError('control failed to detect '+phrase)

def changed(files,name,index,field,value):
    data = rows(files[name])
    check(data[index][field]!=value,'control must change a field')
    data[index][field] = value
    return {**files,name:tsv(list(data[0]),[list(r.values()) for r in data])}

def selection(prime,batch):
    n = reject('reported count',lambda:amounts(prime,batch[:-1]))
    n += reject('repeated subgrant ID',lambda:amounts(prime,batch+[batch[0]]))
    f = batch[0]['fields']
    faults = [
        (f,'Sub-Award ID','', 'blank'),
        (f,'Sub-Award Amount',str(Decimal(f['Sub-Award Amount'])+Decimal('0.01')),'reported sum'),
        (f,'Sub-Award Amount','0.001','subgrant precision'),
        (f,'Sub-Award Date','2017-12-15','subaward date and query year'),
        (f,'Prime Award ID','other','partial award key'),
        (f,'prime_award_generated_internal_id','other','partial award key'),
        (f,'prime_award_internal_id',0,'partial award key'),
        (f,'Prime Award Recipient UEI','other','award link'),
        (f,'Sub-Award Type','sub-contract','report type'),
        (f,'Prime Recipient Name','Internews','prime field'),
        (f,SUB_ADDRESS,{**f[SUB_ADDRESS],CODE:'US'},'subrecipient country'),
        (f,SUB_WORK,{**f[SUB_WORK],CODE:'US'},'subgrant performance country'),
        (f[SUB_ADDRESS],'country_name','Ukraine','country-name field'),
        (prime['recipient'],'recipient_name','Internews','generic recipient'),
        (prime['recipient']['location'],'city_name','OTHER','recipient address'),
        (prime['place_of_performance'],CODE,'USA','prime performance'),
        (prime,'total_subaward_amount',prime['total_obligation'],'reported sum'),
        (prime,'type','02','instrument'),
    ]
    for record,key,value,phrase in faults:
        with patch.dict(record,{key:value}):
            n += reject(phrase,lambda:amounts(prime,batch))
    unordered = list(batch)
    i = next(i for i in range(1,len(batch)) if
             batch[i-1]['fields']['Sub-Award Date']==batch[i]['fields']['Sub-Award Date'])
    unordered[i-1],unordered[i] = unordered[i],unordered[i-1]
    n += reject('date and ID order',lambda:amounts(prime,unordered))
    line = ['one','1',*sources.TARGET]
    n += reject('partial indexed key',lambda:sources.key_match(line[:-1]+['0'],'one',1))
    n += reject('key locator',lambda:sources.key_match(line,'one',2))
    refs = sources.read_catalog()
    with patch.dict(refs['U3.FY2008.p0001'],{'has_next':'1'}):
        n += reject('page sequence',lambda:list(sources.locations(refs)))
    n += reject('source bytes',lambda:sources.check_bytes(b'',refs['REVIEW']))
    return n

def regressions(files,prime,batch):
    n = 0
    for field in ('cy2022','fy2022'):
        faulty = changed(files,'record/subgrants.tsv',0,field,'1')
        n += reject('date window flags',lambda:check_claims.check_windows(faulty))
    for field in ('reported_amount_usd','distinct_date_values','distinct_subgrant_ids','UA_in_both'):
        faulty = changed(files,'record/windows.tsv',3,field,'0')
        n += reject('window arithmetic',lambda:check_claims.check_windows(faulty))
    for i in (2,13,17,19):
        faulty = changed(files,'record/labels.tsv',i,'text','')
        n += reject('missing figure statement',lambda:check_claims.verify_labels(faulty,prime,batch))
    faulty = {**files,'ALT.txt':files['ALT.txt'].split(b'The reports do not')[0]}
    n += reject('missing ALT statement',lambda:check_claims.verify_labels(faulty,prime,batch))
    faulty = changed(files,'claims.tsv',0,'rests_on','unknown')
    n += reject('missing record link',lambda:check_claims.verify_links(faulty,prime,batch))
    for field,value in [('performance_country','US'),('date','2022-01-01'),('reported_USD','0.00'),
                        ('source','other'),('result','0'),('reported_ID','other')]:
        faulty = changed(files,'marks.tsv',0,field,value)
        n += reject('mark evidence',lambda:check_claims.verify_links(faulty,prime,batch))
    faulty = changed(files,'marks.tsv',0,'top','99')
    n += reject('square geometry',lambda:check_claims.verify_links(faulty,prime,batch))
    faulty = changed(files,'claims.tsv',7,'claim','An amount was paid.')
    n += reject('rebuilt file differs',lambda:check_claims.same_as_saved({'claims.tsv':faulty['claims.tsv']}))
    return n

def controls(files,prime,batch):
    a = selection(prime,batch)
    b = regressions(files,prime,batch)
    print(f'Controls detected {a} selection faults and {b} table or figure faults.')

def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    check_claims.manifest()
    prime,batch,extracts = check_claims.read_sources()
    files = evidence.tables(prime,batch,extracts)
    check_claims.same_as_saved(files)
    for name in ('record/labels.tsv','elements.tsv','marks.tsv','ALT.txt'):
        files[name] = (ROOT/name).read_bytes()
    check_claims.report(files,prime,batch)
    controls(files,prime,batch)
    print('Controls passed.')

if __name__=='__main__':
    main()
