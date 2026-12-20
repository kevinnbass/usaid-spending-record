"""Read the dated government and foundation files, never the network.
The role/name/place match is the accepted input to this numerical reproduction.
Use a new output folder. Successful phases can be reused if one source is missing.
"""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
import zipfile

ENTRY = Path(__file__).resolve().parents[1]
IN = ENTRY / 'record/inputs'
MACRO = 'Macroeconomic Foundation for Growth'
UNAIDS = {'AIDGHIO1200001M', 'AIDGHAG000300007M', '7200GH22IO00004M'}
UKRAINE = {'7200EE22IO00001','7200EE22IO00002','7200EE22IO00003'}
COLS = ('Health', 'Humanitarian Assistance', 'Economic Development',
        'Education and Social Services', 'Democracy, Human Rights, and Governance',
        'Peace and Security', 'Environment', 'Program Support', 'Multi-sector')
csv.field_size_limit(sys.maxsize)

def read(p, raw=False):
    with p.open(encoding='utf8', newline='') as inp:
        yield from csv.DictReader(inp, delimiter='\t', quoting=csv.QUOTE_NONE if raw else csv.QUOTE_MINIMAL)

def validate(f, spec, digest):
    assert f.stat().st_size == int(spec['bytes']), f
    assert digest == spec['sha256'], f

def num(s):
    return re.sub(r'[^A-Z0-9]', '', s.upper())

def column(s):
    return 'fa_' + re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')

RESEARCH_AND_CGAP = {'AIDBFSG1100002','AIDBFSIO1700005','AIDEEMG000400010','AIDEEMG000400013','AIDPCEG000000039','AIDAEGG000700006','AIDPPLIO1400002'}

def channel(f, desc):
    if f in UKRAINE: return 'C1'
    if f == 'AIDGHHG000200002': return 'C2'
    # Reproduce the seven-award subtotal by ID. The old text match captured two CGAP awards.
    if f in RESEARCH_AND_CGAP: return 'C3'
    if 'GLOBAL PARTNERSHIP FOR EDUCATION' in desc or '(GPE)' in desc: return 'C4'
    return 'C5'

def prime(archive, sources, out):
    orgs = {(r['recipient_unit'], r['country_code']): r['row_id']
            for r in read(IN/'USASPENDING_UNITS.tsv') if r['relationship']=='prime'}
    all_years = defaultdict(lambda: defaultdict(D))
    span = defaultdict(lambda: defaultdict(D))
    bank_names = defaultdict(set)
    wfp = {}
    seen = set()
    variants = {r['transaction_key']:r for r in read(IN/'OECD_VARIANTS.tsv')}
    seven = {r['transaction_key']:r for r in read(IN/'BANK_ALL_YEARS_TRANSACTIONS.tsv')}
    counts = Counter()
    for src,spec in sorted(sources.items()):
        # U3 indexes subaward responses. Only U1 and U2 are ZIPs of prime actions.
        if not src.startswith(('U1.FY','U2.FY')): continue
        path = (archive/src.split('.')[1]/spec['public_address'].split('/')[-1]
                if src.startswith('U1') else ENTRY/spec['in_this_entry'])
        blob = path.read_bytes()
        validate(path, spec, sha256(blob).hexdigest())
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            for filename in z.namelist():
                if not filename.endswith('.csv') or 'subaward' in filename.lower(): continue
                with z.open(filename) as f:
                    for r in csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig', newline='')):
                        if r['awarding_agency_code'] != '072': continue
                        key = r['assistance_transaction_unique_key']
                        assert key and key not in seen, key
                        seen.add(key)
                        counts[src] += 1
                        fain = num(r['award_id_fain'])
                        if not fain: continue
                        name = r['recipient_name']
                        raw = r['recipient_name_raw']
                        loc = r['recipient_country_code']
                        org = orgs.get((name+' [as submitted: '+raw+']',loc),orgs.get((name,loc),'other'))
                        if key in variants:
                            variant=variants.pop(key)
                            assert (name,raw,loc,r['recipient_uei'],r['recipient_duns'],fain)==tuple(variant[k] for k in ('recipient_name','recipient_name_raw','country','uei','duns','award'))
                            assert name.replace('ORGANISATION','ORGANIZATION') == variant['prior_name']
                            org=orgs[variant['prior_name'],loc]
                            assert org==variant['row_id']
                        amount = D(r['federal_action_obligation'] or 0)
                        if fain in RESEARCH_AND_CGAP:
                            record=seven.pop(key)
                            assert (record['award'],D(record['obligations']),record['description'],record['base_description'])==(fain,amount,r['transaction_description'],r['prime_award_base_transaction_description'])
                            assert (record['counts_in_bank']=='yes')==(org=='R0001' and 2001<=int(r['action_date_fiscal_year'])<=2025)
                        all_years[fain][org] += amount
                        if 2001 <= int(r['action_date_fiscal_year']) <= 2025:
                            span[fain][org] += amount
                            if org == 'R0002':
                                wfp[key] = dict(source_id=src,
                                    fiscal_year=int(r['action_date_fiscal_year']),
                                    action_date=r['action_date'], award_id_fain=r['award_id_fain'],
                                    recipient_name=r['recipient_name'], country_code=r['recipient_country_code'],
                                    federal_action_obligation=str(amount))
                        if org == 'R0001':
                            bank_names[fain].add(' '.join([raw,r['transaction_description'],r['prime_award_base_transaction_description']]).upper())
    channels = {f:channel(f,' '.join(sorted(t))) for f,t in bank_names.items()}
    assert {f for f,c in channels.items() if c=='C1'} == UKRAINE
    assert len(counts)==26, counts
    assert not seven and not variants
    print('USAspending ZIPs',len(counts),'prime actions',len(seen),'normalized numbers',len(all_years),'Bank',Counter(channels.values()),flush=True)
    assert sum(D(row['federal_action_obligation']) for row in wfp.values()) == sum(parts.get('R0002',D(0)) for parts in span.values())
    write(out.with_name('world_food_programme.json'),wfp)
    write(out, {'counts':counts, 'full':all_years, 'span':span, 'channels':channels})

def grants(path, spec, out):
    blob = path.read_bytes()
    validate(path,spec,sha256(blob).hexdigest())
    lines = io.StringIO(blob.decode('utf-8-sig'),newline='')
    updated = lines.readline().strip()
    grantees = {(r['grantee_as_printed'],r['country_as_printed']):r['gates_id'] for r in read(IN/'GATES_GRANTEES_848.tsv',True)}
    ids=set()
    grouped=defaultdict(list)
    dates=[]
    ukraine = Counter()
    for r in csv.DictReader(lines):
        grant = r['GRANT ID']
        assert grant and grant not in ids, grant
        ids.add(grant)
        dates.append(r['DATE COMMITTED'])
        gid = grantees.get((r['GRANTEE'],r['GRANTEE COUNTRY']))
        if 'ukraine' in ' '.join(r.values()).lower(): ukraine[gid or 'other'] += 1
        if gid:
            grouped[gid].append([grant,r['DATE COMMITTED'],r['AMOUNT COMMITTED']])
    print('Gates',updated,'dates',min(dates),max(dates),'grants',len(ids),'linked',sum(map(len,grouped.values())),
          'groups',len(grouped),'Ukraine mentions',sum(ukraine.values()),'Bank',ukraine['G00008'],flush=True)
    write(out, {'count':len(ids),'grants':grouped,'update':updated,'dates':[min(dates),max(dates)],'Ukraine':ukraine})

def foreign(path, spec, all_numbers, out):
    digest = sha256()
    def lines(f):
        for b in f:
            digest.update(b)
            yield b.decode('utf-8','surrogateescape')
    base = defaultdict(D)
    linked = defaultdict(lambda:defaultdict(D))
    corrections = defaultdict(D)
    withheld = re.compile('redact|withh|not disclosed',re.I)
    usa = 0
    with path.open('rb') as f:
        reader = csv.reader(lines(f))
        ix = {n:i for i,n in enumerate(next(reader))}
        for n,r in enumerate(reader,1):
            if r[ix['Managing Agency Acronym']]!='USAID' or r[ix['Transaction Type Name']]!='Obligations': continue
            fy=r[ix['Fiscal Year']]
            if not fy.isdigit() or not 2001<=int(fy)<=2025: continue
            usa += 1
            amount=D(r[ix['Current Dollar Amount']] or 0)
            keys=['ALL',r[ix['US Category Name']]]
            if r[ix['US Sector Name']]==MACRO: keys.append(MACRO)
            if withheld.search(r[ix['Implementing Partner Name']]): keys.append('W')
            for k in keys: base[k]+=amount
            code=num(r[ix['Activity Project Number']])
            if not code or code=='NULL' or 'REDACTED' in code: continue
            if code in UNAIDS:
                corrections[code] += amount
                code=code[:-1]
            if code not in all_numbers: code='AID'+code
            if code in all_numbers:
                for k in keys: linked[code][k]+=amount
    validate(path,spec,digest.hexdigest())
    print('ForeignAssistance rows',n,'in scope',usa,'linked numbers',len(linked),'baseline',base['ALL'],'UNAIDS M',dict(corrections),flush=True)
    write(out,{'count':n,'usaid':usa,'base':base,'linked':linked,'corrections':corrections})

def write(p,data):
    with p.open('x',encoding='utf-8') as f:
        json.dump(data,f,default=str,sort_keys=True,separators=(',',':'))
        f.write('\n')

def main():
    p = argparse.ArgumentParser()
    p.add_argument('archive', type=Path,help='folder containing FY2007 through FY2026, one directory per year')
    p.add_argument('grants',type=Path,help='Gates CSV')
    p.add_argument('foreign',type=Path,help='ForeignAssistance CSV')
    p.add_argument('out',type=Path,help='local cache folder')
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    sources={r['source_id']:r for r in read(ENTRY/'sources.tsv')}
    pr,gr,fa=(args.out/f'{name}.json' for name in ['prime','gates','foreign'])
    action_file=pr.with_name('world_food_programme.json')
    if pr.exists() != action_file.exists():
        raise SystemExit('Prime output is incomplete. Choose a fresh directory.')
    if not pr.exists(): prime(args.archive,sources,pr)
    if not gr.exists(): grants(args.grants,sources['G1'],gr)
    if not fa.exists(): foreign(args.foreign,sources['F1'],set(json.loads(pr.read_text())['full']),fa)
    print('Saved aggregates',args.out)

if __name__=='__main__': main()
