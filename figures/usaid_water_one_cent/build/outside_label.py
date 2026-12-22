"""How much money outside the water label names water, wells, sanitation or hygiene in the activity's name or description. USAID obligations, fiscal years 2001 to 2025, the government's own file on standard input."""
import csv,sys,io,re,hashlib
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
csv.field_size_limit(10**9);H=hashlib.sha256();O=Path(__file__).resolve().parent.parent/'tables'
class S(io.RawIOBase):
    def readable(s):return True
    def readinto(s,b):
        d=sys.stdin.buffer.read(len(b));H.update(d);b[:len(d)]=d;return len(d)
r=csv.reader(io.TextIOWrapper(io.BufferedReader(S(),1<<22),encoding='utf-8',newline=''));h=next(r);I={k:i for i,k in enumerate(h)}
a,t,y,v,SEC,AC,DE=(I[x] for x in('Managing Agency Acronym','Transaction Type Name','Fiscal Year','Current Dollar Amount','US Sector Name','Activity Name','Activity Description'))
W=re.compile(r'\bwater|\bwash\b|sanitation|hygiene|\bwells\b|borehole|latrine',re.I);Y={str(i) for i in range(2001,2026)};T=defaultdict(lambda:[D(0),D(0)]);memo={}
def hit(s):
    if s not in memo:
        if len(memo)>300000:memo.clear()
        memo[s]=bool(W.search(s))
    return memo[s]
for x in r:
    if x[a]!='USAID' or x[y] not in Y or x[t]!='Obligations':continue
    n=hit(x[AC]);d=n or hit(x[DE])
    if d:
        e=T[x[SEC]];m=D(x[v]);e[1]+=m
        if n:e[0]+=m
R=sorted(T.items(),key=lambda z:(-z[1][0],z[0]))
(O/'water_words.tsv').write_text('us_sector_name\tactivity_name_has_a_water_word_usd\tname_or_description_has_a_water_word_usd\n'+''.join(f'{k}\t{m[0]:.0f}\t{m[1]:.0f}\n' for k,m in R),encoding='utf-8');print(H.hexdigest())
