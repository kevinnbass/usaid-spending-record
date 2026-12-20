"""Check the stated names and values against their cited rows and drawing instructions."""
from pathlib import Path
from decimal import Decimal as D
import csv, re, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import read_record,read,need,usd,tokens,Finding

def verify(claims,root):
    refs={k:r['value'] for k,r in read_record(root).items()}
    refs.update({r['element']:r['text'] for r in read(root/'elements.tsv')})
    ids=set()
    for r in claims:
        key=r['claim_id']
        need(key and key not in ids,'claim key',key)
        ids.add(key)
        pieces=r['numbers_and_names'].split(' | ')
        rest=r['rests_on'].split(' | ')
        need(set(rest)<=refs.keys(),'claim references',key+' '+str(set(rest)-refs.keys()))
        available={refs[k] for k in rest}
        for raw in list(available):
            if re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?',raw): available.add(usd(raw))
        quoted=' '.join(sorted(available)).lower()
        for item in pieces:
            need(item.lower() in r['claim'].lower(),'claim literal',key+' '+item)
            need(item.lower() in quoted,'claim support',key+' '+item)
        need(tokens(r['claim'])<=tokens(' '.join(pieces)),'unlisted claim number',key)
    need(len(ids)>0,'empty claims')
    return len(ids)

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Use the entry folder')
    root=Path(sys.argv[1])
    try: print('Supported factual statements',verify(list(read(root/'claims.tsv')),root))
    except Finding as exc: raise SystemExit(str(exc))
