"""Compute date windows, traceable record rows and factual statements for the figure."""
from datetime import date
from decimal import Decimal
import re

from record import FAIN, SUB_ADDRESS, SUB_WORK, CODE, check, amounts, rows, tsv

RECORD_FIELDS = ('id','value','what','source_file','source_row','source_column','source_words')
SUB_FIELDS = ('square','report_id','date','calendar_year','fiscal_year','cy2022','fy2022',
              'amount_usd','subrecipient','sub_uei','recipient_code','performance_code','source',
              'result','description')
WINDOW_FIELDS = ('window','first_date_inclusive','last_date_inclusive','distinct_subgrant_ids',
                 'distinct_date_values','reported_amount_usd','UA_in_both')
ELEMENT_FIELDS = ('image','element','kind','text','record_ids','left','top','right','bottom','colour',
                  'font','px','weight','derivation')
CLAIM_FIELDS = ('claim_id','claim','numbers_and_names','rests_on')
DELIM = ' | '

def subgrants(batch):
    for i,item in enumerate(batch,1):
        f = item['fields']
        day = date.fromisoformat(f['Sub-Award Date'])
        fy = day.year + int(day.month>=10)
        yield (i,f['Sub-Award ID'],day,day.year,fy,int(day.year==2022),int(fy==2022),
               f"{Decimal(f['Sub-Award Amount']):.2f}",f['Sub-Awardee Name'],f['Sub-Recipient UEI'],
               f[SUB_ADDRESS][CODE],f[SUB_WORK][CODE],item['page'],item['result'],f['Sub-Award Description'])

def windows(subs):
    # Inclusive endpoints. Only the first three rows partition the union.
    spans = [('FY2022_only','2021-10-01','2021-12-31'),
             ('both','2022-01-01','2022-09-30'),
             ('CY2022_only','2022-10-01','2022-12-31'),
             ('FY2022','2021-10-01','2022-09-30'),
             ('CY2022','2022-01-01','2022-12-31'),
             ('either_window','2021-10-01','2022-12-31'),
             ('all_saved',subs[0]['date'],subs[-1]['date'])]
    for name,lo,hi in spans:
        selected = [r for r in subs if lo<=r['date']<=hi]
        check(len({r['report_id'] for r in selected})==len(selected),'repeated window ID')
        dates = len({r['date'] for r in selected})
        value = sum(Decimal(r['amount_usd']) for r in selected)
        ua = sum(r['recipient_code']==r['performance_code']=='UA' for r in selected)
        yield name,lo,hi,len(selected),dates,f'{value:.2f}',ua

def report_key(square):
    return f'S{int(square):03d}'

def records(prime,batch,files):
    count,usd,start,end = amounts(prime,batch)
    recipient = prime['recipient']
    loc = recipient['location']
    work = prime['place_of_performance']
    rec = []
    def detail(key,value,what,fields):
        rec.append((key,value,what,'record/inputs/award.json','PRIME',fields,value))
    detail('award',prime['fain'],'Agreement number','fain')
    detail('agency',prime['awarding_agency']['toptier_agency']['abbreviation'],'Awarding agency',
           'awarding_agency.toptier_agency.abbreviation')
    detail('instrument',prime['type_description'],'Assistance type','type_description')
    detail('prime_name',recipient['recipient_name'],'Recipient field in the award detail','recipient.recipient_name')
    detail('prime_address',', '.join(loc[k] for k in ('address_line1','city_name','state_code')),
           'Address on that listing','recipient.location.{address_line1,city_name,state_code}')
    detail('prime_country',work['country_name'],'Prime place of performance','place_of_performance.country_name')
    detail('prime_code',work[CODE],'Prime performance country code','place_of_performance.'+CODE)
    detail('prime_count',prime['subaward_count'],'Subaward count in the same reporting system','subaward_count')
    detail('prime_subamount',prime['total_subaward_amount'],'Subaward total in the same reporting system',
           'total_subaward_amount')
    for key,r in zip(('sheet_award','program','partner_label','partner'),rows(files['record/inputs/sheet.tsv']),strict=True):
        rec.append((key,r['value'],r['field'],'record/inputs/publication-022.pdf',
                    'PDF p. '+r['page'],r['field'],r['value']))
    for r in rows(files['record/review.tsv']):
        value = r['words']
        if r['id']=='NORC.count':
            value = re.fullmatch(r'In 2022, (\d+) sub-grants were awarded\.',value).group(1)
        rec.append((r['id'],value,r['section'],'record/inputs/publication-018.pdf',
                    'PDF p. '+r['pdf_page'],r['section'],r['words']))
    subs = rows(files['record/subgrants.tsv'])
    for r in subs:
        rec.append((report_key(r['square']),r['report_id'],'One reported subgrant, square '+r['square'],
                    'record/inputs/reports.jsonl',r['square'],'fields.Sub-Award ID',
                    r['source']+' result '+r['result']))
    rec.append(('report_prime',batch[0]['fields']['Prime Recipient Name'],'Prime label on every subgrant report',
                'record/inputs/reports.jsonl','all','fields.Prime Recipient Name',''))
    rec.append(('report_date_start',start,'First Sub-Award Date','record/subgrants.tsv','1','date',''))
    rec.append(('report_date_end',end,'Last Sub-Award Date','record/subgrants.tsv',count,'date',''))
    for win in rows(files['record/windows.tsv']):
        key = win['window']
        for field,what in [('distinct_subgrant_ids','Distinct IDs'),('distinct_date_values','Distinct dates'),
                           ('reported_amount_usd','Sum of reported amounts in USD'),('UA_in_both','UA in both fields')]:
            rec.append((key+'.'+field,win[field],what,'record/windows.tsv',key,field,
                        win['first_date_inclusive']+' to '+win['last_date_inclusive']))
    rec.append(('address_code',subs[0]['recipient_code'],'Country code on every subrecipient address',
                'record/subgrants.tsv','all','recipient_code',''))
    rec.append(('performance_code',subs[0]['performance_code'],'Country code on every subaward performance location',
                'record/subgrants.tsv','all','performance_code',''))
    rec.append(('country_names','null','Both country_name fields on every subgrant report',
                'record/inputs/reports.jsonl','all','fields.{'+SUB_ADDRESS+','+SUB_WORK+'}.country_name',''))
    rec.append(('payment_scope','Reported amounts only','No payment measure in these reports',
                'record/inputs/reports.jsonl','all','fields.Sub-Award Amount',''))
    rec.append(('coverage_scope','Program coverage unknown','No common ID list links the two counts',
                'record/inputs/publication-018.pdf','PDF pp. 72 and 137','Program activities and Annex G, item 3',''))
    values = {r[0]:str(r[1]) for r in rec}
    check(len(values)==len(rec) and values['sheet_award']==FAIN,'record keys')
    check(values['all_saved.distinct_subgrant_ids']==str(count) and
          Decimal(values['all_saved.reported_amount_usd'])==usd,'summary reconciliation')
    return tsv(RECORD_FIELDS,rec),values

def statements(v):
    n = v['all_saved.distinct_subgrant_ids']
    both = v['all_saved.UA_in_both']
    total = f"${Decimal(v['all_saved.reported_amount_usd']):,.2f}"
    cy,fy,overlap = [v[k+'.distinct_subgrant_ids'] for k in ('CY2022','FY2022','both')]
    partner = v['partner'].rstrip(',')
    yield ('F01',f"USAID’s activity sheet associates {v['award']} with the {v['program']}.",
           DELIM.join((v['agency'],v['award'],v['program'])),'agency award sheet_award program')
    yield ('F02',f"On PDF pages 96 and 97 the sheet names {partner} as implementing partner.",
           DELIM.join(('96','97',partner)),'partner_label partner sheet_award')
    yield ('F03',f"The USAspending award detail lists {v['prime_name']} at {v['prime_address']}.",
           DELIM.join((v['prime_name'],v['prime_address'])),'award prime_name prime_address')
    yield ('F04',f"The same cooperative agreement lists {v['prime_country'].title()} as its place of performance.",
           v['prime_country'].title(),'award instrument prime_country prime_code')
    yield ('F05',f"The subgrant reports use {v['report_prime']} for the prime recipient.",
           v['report_prime'],'award report_prime')
    yield ('F06',f"Each square represents one of {n} distinct Sub-Award IDs in the saved reports for this agreement.",
           n,'award all_saved.distinct_subgrant_ids prime_count')
    yield ('F07',f"All {both} reports carry UA for both the subrecipient’s address and the place of performance.",
           DELIM.join((both,'UA')),'all_saved.UA_in_both address_code performance_code country_names')
    yield ('F08',f"The reported subgrant amounts total {total}.",total,
           'all_saved.reported_amount_usd prime_subamount')
    yield ('F09',f"Sub-Award Dates range from {v['report_date_start']} through {v['report_date_end']}.",
           DELIM.join((v['report_date_start'],v['report_date_end'])),'report_date_start report_date_end')
    yield ('F10',f"NORC’s August 2023 review for USAID says of the program, “In 2022, {v['NORC.count']} sub-grants were awarded.”",
           DELIM.join(('NORC','2023','USAID','2022',v['NORC.count'])),
           'NORC.author NORC.date NORC.program NORC.implementer NORC.count')
    yield ('F11',"Annex G lists an annual report and a list of subgrants covering October 2021 through September 2022.",
           DELIM.join(('2021','2022')),'NORC.annual NORC.list')
    yield ('F12',f"Sub-Award Dates place {cy} IDs in calendar 2022 and {fy} in federal fiscal 2022, with {overlap} in both.",
           DELIM.join((cy,'2022',fy,overlap)),
           'CY2022.distinct_subgrant_ids FY2022.distinct_subgrant_ids both.distinct_subgrant_ids')
    yield ('F13',"The review supplies no list linking its count to the reported IDs.",
           '','NORC.count NORC.list coverage_scope')
    yield ('F14',"These reports don’t show how much was paid or whether they cover all the program’s subgrants.",
           '','payment_scope coverage_scope NORC.count')

def tables(prime,batch,extracts):
    files = dict(extracts)
    files['record/subgrants.tsv'] = tsv(SUB_FIELDS,subgrants(batch))
    files['record/windows.tsv'] = tsv(WINDOW_FIELDS,windows(rows(files['record/subgrants.tsv'])))
    files['record/record.tsv'],values = records(prime,batch,files)
    claims = []
    for cid,wording,tokens,refs in statements(values):
        check(set(refs.split())<=values.keys(),cid+' record keys')
        check(all(token in wording for token in tokens.split(DELIM)),cid+' names and numbers')
        claims.append((cid,wording,tokens,DELIM.join(refs.split())))
    files['claims.tsv'] = tsv(CLAIM_FIELDS,claims)
    return files

# One row for each entry in the original label table, in drawing order.
LABEL_REFS = [
    'agency program sheet_award', 'all_saved.UA_in_both prime_count',
    'address_code performance_code prime_country', 'award agency all_saved.reported_amount_usd prime_subamount',
    'address_code performance_code all_saved.UA_in_both', 'address_code performance_code',
    'prime_address', 'prime_name', 'prime_name', 'prime_address', 'prime_address', 'prime_country',
    'prime_country', 'partner_label partner sheet_award', 'partner_label', 'partner', 'partner_label', 'partner',
    'payment_scope', 'coverage_scope NORC.count', 'award report_date_start report_date_end',
]

def elements(files,layers,palette,types):
    labels = rows(files['record/labels.tsv'])
    check(len(labels)==len(LABEL_REFS),'drawing labels')
    result = []
    for i,(kind,bounds,colour,role,position) in enumerate(layers,1):
        ref = text = method = ''
        if kind=='square':
            ref = report_key(position)
            method = f'marks.tsv square {position}'
        elif position:
            line = labels[position-1]
            ref = DELIM.join(LABEL_REFS[position-1].split())
            text = '' if kind=='underline' else line['text']
            method = f'record/labels.tsv row {position}'
            if kind=='crop':
                method += ', monochrome from '+line['source']
        face,size,weight = types[role] if role else ('','','')
        result.append(('card.png',f'E{i:03d}',kind,text,ref,*bounds,palette[colour],
                       face+'.woff2' if face else '',size,weight,method))
    return tsv(ELEMENT_FIELDS,result)
