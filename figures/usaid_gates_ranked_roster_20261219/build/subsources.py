"""Locate each accepted subrecipient name and country in saved USAspending subaward pages.
No subaward amount enters the money columns.
"""
import csv, hashlib, json, sys
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
ENTRY=Path(__file__).resolve().parents[1]
# ISO 3166-1 alpha-2 -> alpha-3, for the subaward search API's location codes (it mixes the two forms); old and local codes as
# USAspending uses them: CS (Serbia and Montenegro) -> SRB, TP (East Timor) -> TLS, XK/XKS (Kosovo) -> XKS, WBK/XWB (West Bank)
# and GZS/XGZ (Gaza) left as they are.
ISO2 = dict(x.split(':') for x in (
 'AE:ARE AF:AFG AL:ALB AM:ARM AO:AGO AR:ARG AT:AUT AU:AUS AZ:AZE BA:BIH BB:BRB BD:BGD BE:BEL BF:BFA BI:BDI BJ:BEN BM:BMU BO:BOL BR:BRA '
 'BS:BHS BT:BTN BW:BWA BZ:BLZ CA:CAN CD:COD CF:CAF CG:COG CH:CHE CI:CIV CL:CHL CM:CMR CN:CHN CO:COL CR:CRI CS:SRB CZ:CZE DE:DEU DJ:DJI '
 'DK:DNK DO:DOM DZ:DZA EC:ECU EG:EGY ES:ESP ET:ETH FI:FIN FJ:FJI FM:FSM FR:FRA GB:GBR GD:GRD GE:GEO GH:GHA GI:GIB GM:GMB GN:GIN GT:GTM '
 'GW:GNB GY:GUY HK:HKG HN:HND HR:HRV HT:HTI HU:HUN ID:IDN IE:IRL IL:ISR IN:IND IQ:IRQ IT:ITA JM:JAM JO:JOR JP:JPN KE:KEN KG:KGZ KH:KHM '
 'KN:KNA KZ:KAZ LA:LAO LB:LBN LC:LCA LK:LKA LR:LBR LS:LSO LT:LTU LY:LBY MA:MAR MD:MDA MG:MDG MH:MHL MK:MKD ML:MLI MM:MMR MN:MNG MR:MRT '
 'MU:MUS MV:MDV MW:MWI MX:MEX MY:MYS MZ:MOZ NA:NAM NE:NER NG:NGA NI:NIC NL:NLD NO:NOR NP:NPL NZ:NZL PA:PAN PE:PER PG:PNG PH:PHL PK:PAK '
 'PL:POL PS:PSE PY:PRY QA:QAT RU:RUS RW:RWA SD:SDN SE:SWE SG:SGP SI:SVN SL:SLE SM:SMR SN:SEN SO:SOM SR:SUR SV:SLV SY:SYR SZ:SWZ TD:TCD '
 'TG:TGO TH:THA TJ:TJK TN:TUN TO:TON TP:TLS TR:TUR TT:TTO TW:TWN TZ:TZA UA:UKR UG:UGA UY:URY UZ:UZB VC:VCT VE:VEN VN:VNM VU:VUT WS:WSM '
 'XK:XKS YE:YEM ZA:ZAF ZM:ZMB ZW:ZWE').split())
def to_iso3(cc):
    cc = (cc or '').strip().upper()
    return ISO2.get(cc, cc) if len(cc) == 2 else cc

def dump(path, rows):
    with path.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f, list(rows[0]),delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def main(root, out):
    out.mkdir(exist_ok=True,parents=True)
    with (ENTRY/'record/inputs/USASPENDING_UNITS.tsv').open() as f:
        wanted={(r['recipient_unit'],r['country_code']):r['row_id'] for r in csv.DictReader(f,delimiter='\t') if r['relationship']=='sub'}
    first={}
    pages=[]
    hits=Counter()
    for year in range(2008,2028):
        d=root/f'FY{year}'
        for page in range(1,int((d/'DONE').read_text().split()[0])+1):
            p=d/f'p{page:04d}.json'
            b=p.read_bytes()
            obj=json.loads(b)
            rows=obj['results']
            sid=f'U3.FY{year}.p{page:04d}'
            pages.append(dict(source_id=sid,filename=f'{d.name}/{p.name}',rows=len(rows),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
            for i,r in enumerate(rows,1):
                name=(r.get('Sub-Awardee Name') or '').strip()
                raw=(r.get('Sub-Recipient Location') or {}).get('location_country_code','')
                key=(name,to_iso3(raw))
                if key in wanted:
                    first.setdefault(key,dict(row_id=wanted[key],unit=name,country_code=key[1],country_as_served=raw,
                        source_id=sid,result_position=i,subaward_id=r['Sub-Award ID'],prime_award_id=r['Prime Award ID'],subaward_date=r['Sub-Award Date']))
                    hits[key]+=1
    print('Pages',len(pages),'reports',sum(p['rows'] for p in pages),'subrecipient units',len(wanted),'found',len(first),'matched reports',sum(hits.values()))
    assert first.keys()==wanted.keys(), (wanted.keys()-first.keys())
    dump(out/'SUBAWARD_PAGES.tsv',pages)
    dump(out/'SUBRECIPIENTS.tsv',[dict(first[k],reports=hits[k]) for k in sorted(first)])
if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('Use saved subaward pages and a fresh output directory')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
