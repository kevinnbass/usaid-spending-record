"""Offline comparison of the three agreement keys, saved response pages and PDFs."""
import csv
import io
import json
import re
import subprocess
from datetime import date
from decimal import Decimal
from zipfile import ZipFile

from record import ROOT, INPUTS, FAIN, PRIME, INTERNAL, amounts, check, digest, matches, rows, tsv

TARGET = PRIME, FAIN, str(INTERNAL)
KEYS = ['source','one_based_result','generated_unique_award_id','fain','internal_id']
CROPS = {96:(517,1898,1575,123), 97:(517,1898,480,123)}
PROGRAM = 'Media Program in Ukraine'
REVIEW = (
    ('NORC.date', 2, 'Cover', 'AUGUST 2023'),
    ('NORC.author', 2, 'Submitted by', 'Contractor: NORC at the University of Chicago'),
    ('NORC.program', 70, 'Annex A1', 'Name: Media Program in Ukraine (MPU)'),
    ('NORC.implementer', 70, 'Annex A1', 'Implementer: Internews Network'),
    ('NORC.count', 72, 'Program activities', 'In 2022, 49 sub-grants were awarded.'),
    ('NORC.annual', 137, 'Annex G, item 3(o)', 'o) MPU Annual Report October 2021-September 2022'),
    ('NORC.list', 137, 'Annex G, item 3(q)', 'q) Attachment 2 List of Subgrants October 2021-September 2022'),
)

def read_catalog():
    catalog = rows((ROOT/'sources.tsv').read_bytes())
    refs = {r['source_id']:r for r in catalog}
    check(len(refs)==len(catalog) and list(refs)[:3]==['PRIME','SHEET','REVIEW'], 'source identifiers')
    for ref in catalog:
        date.fromisoformat(ref['date_saved'])
        check(ref['public_address'].startswith('https://'), 'source address')
    for r in catalog[:3]:
        check_bytes((ROOT/r['in_this_entry']).read_bytes(), r)
    meta = json.loads((INPUTS/'award.meta.json').read_bytes())
    prime = refs['PRIME']
    check(meta['address']==prime['public_address'] and meta['http_status']==200
          and meta['fetched_utc'][:10]==prime['date_saved'] and meta['sha256']==prime['sha256'],
          'award retrieval metadata')
    return refs

def check_bytes(data, ref):
    check(len(data)==int(ref['bytes']) and digest(data)==ref['sha256'], 'source bytes '+ref['source_id'])

def locations(refs):
    """Yield the query pages in order and check their within-year pagination."""
    year, last_page, more = 2007, 0, False
    for ref in list(refs.values())[3:]:
        y, p = map(int, re.fullmatch(r'U3\.FY(\d{4})\.p(\d{4})',ref['source_id']).groups())
        check((y,p)==((year,last_page+1) if more else (year+1,1)), 'page sequence')
        check(ref['has_next'] in ('0','1') and 0<=int(ref['matches'])<=int(ref['response_rows'])<=100,
              'page counts')
        year, last_page, more = y,p,ref['has_next']=='1'
        check(ref['member']==(f'FY{y}/p{p:04d}.json' if int(ref['matches']) else 'keys.tsv')
              and ref['in_this_entry']=='record/inputs/search.zip', 'search member')
        yield ref, p
    check(year==2027 and not more, 'final page')

def key_match(line, source, pos):
    check(len(line)==len(KEYS) and line[:2]==[source,str(pos)], 'key locator')
    hits = [a==b for a,b in zip(line[2:],TARGET,strict=True)]
    check(not any(hits) or all(hits), 'partial indexed key')
    return all(hits)

def reports(refs, directory=None):
    """With --pages, also compare the full saved bodies of the pages without hits."""
    prime = json.loads((INPUTS/'award.json').read_bytes(),parse_float=Decimal)
    batch = []
    with ZipFile(INPUTS/'search.zip') as z, z.open('keys.tsv') as f:
        parsed = csv.reader(io.TextIOWrapper(f,encoding='utf-8',newline=''),delimiter='\t')
        check(next(parsed)==KEYS,'index header')
        members = {'keys.tsv'}
        for ref, number in locations(refs):
            source = ref['source_id']
            member = ref['member']
            data = None
            if member!='keys.tsv':
                members.add(member)
                data = z.read(member)
            if directory is not None:
                path = directory / (source[3:].replace('.','/')+'.json')
                full = path.read_bytes()
                check(data is None or data==full,'external page comparison')
                data = full
            n = int(ref['response_rows'])
            if data is not None:
                check_bytes(data,ref)
                saved = json.loads(data,parse_float=str)
                meta = saved['page_metadata']
                check(meta['page']==number and int(meta['hasNext'])==int(ref['has_next'])
                      and len(saved['results'])==n,'response metadata')
            hits = 0
            for pos in range(1,n+1):
                line = next(parsed)
                hit = key_match(line,source,pos)
                if data is not None:
                    r = saved['results'][pos-1]
                    actual = [r['prime_award_generated_internal_id'],r['Prime Award ID'],r['prime_award_internal_id']]
                    check(line[2:]==['' if x is None else str(x) for x in actual] and matches(r)==hit,
                          'indexed and original keys')
                if hit:
                    check(data is not None and member!='keys.tsv','full response required')
                    batch.append(dict(page=source,result=pos,fields=r))
                    hits += 1
            check(hits==int(ref['matches']),'page match count')
        check(next(parsed,None) is None,'unexpected extra index row')
        check(sorted(members)==sorted(z.namelist()),'ZIP member inventory')
    batch.sort(key=lambda item:(item['fields']['Sub-Award Date'],item['fields']['Sub-Award ID']))
    amounts(prime,batch)
    return prime,batch

def json_lines(batch):
    return b''.join((json.dumps(item,ensure_ascii=False)+'\n').encode() for item in batch)

def pdf_text(path, page):
    out = subprocess.run(['pdftotext','-enc','UTF-8','-layout','-f',str(page),'-l',str(page),
                          str(path),'-'],stdout=subprocess.PIPE,check=True)
    return ' '.join(out.stdout.decode().split())

def crop(path, page):
    from PIL import Image
    x,y,w,h = CROPS[page]
    out = subprocess.run(['pdftoppm','-r','720','-f',str(page),'-l',str(page),'-singlefile',
                          '-x',str(x),'-y',str(y),'-W',str(w),'-H',str(h),str(path)],
                         stdout=subprocess.PIPE,check=True)
    image = Image.open(io.BytesIO(out.stdout))
    check(image.mode=='RGB' and image.size==(w,h),'PDF crop geometry')
    buf = io.BytesIO()
    image.save(buf,format='PNG')
    return buf.getvalue()

def documents(refs, pictures=True):
    sheet = ROOT/refs['SHEET']['in_this_entry']
    review = ROOT/refs['REVIEW']['in_this_entry']
    texts = {p:pdf_text(sheet,p) for p in CROPS}
    check('Award Number: Activity Name:' in texts[96] and
          'Implementing Partner(s) / POC:' in texts[96] and
          texts[97].startswith(FAIN+' (SBU) '+PROGRAM) and 'Internews, Standalone' in texts[97],
          'sheet fields')
    review_text = {page:pdf_text(review,page) for page in sorted({r[1] for r in REVIEW})}
    for key,page,section,words in REVIEW:
        check(words in review_text[page],key+' quote on PDF page '+str(page))
    check('3) Media Program in Ukraine (MPU)' in review_text[137] and
          'PROGRAM ACTIVITIES' in review_text[72], 'review headings')
    files = {'record/inputs/sheet.tsv':tsv(['page','field','value'],[
        (97,'Award Number',FAIN),(97,'Activity Name',PROGRAM),
        (96,'field','Implementing Partner(s) / POC:'),(97,'Implementing Partner(s) / POC','Internews,')]),
        'record/review.tsv':tsv(['id','pdf_page','section','words'],REVIEW)}
    if pictures:
        for page in CROPS:
            files[f'record/inputs/sheet-p{page}.png'] = crop(sheet,page)
    return files
