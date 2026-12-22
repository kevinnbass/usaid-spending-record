"""python3 -IB build/count.py --check   counts this page again from its tables."""
import csv,re
from pathlib import Path
P=Path(__file__).resolve().parents[1];rd=lambda n:list(csv.DictReader(open(P/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
Y={r['fiscal_year']:{k:int(v) for k,v in r.items()} for r in rd('tables/by_year.tsv')};K=rd('tables/fiscal_2024_by_category.tsv');W=rd('tables/audit.tsv');F={r['what']:r for r in rd('tables/world_food_programme.tsv')};S={r['source_id']:r for r in rd('sources.tsv')};R=(P/'README.md').read_text(encoding='utf-8');L=(P/'LIMITS.md').read_text(encoding='utf-8')
def ok(c,w):
    if not c:raise SystemExit('count: FAIL '+w)
m=lambda v:f"{'-' if v<0 else ''}${abs(v)/1e6:,.1f} million";p=lambda a,b:f'{100*a/b:.1f}%';a,b=Y['2023'],Y['2024']
ok(sorted(Y)==['2022','2023','2024','2025'],'four years');ok(b['committed']>3*a['committed'] and b['committed_in_constant_dollars']>3*a['committed_in_constant_dollars'],'more than tripled, in both kinds of dollars')
for y,r in Y.items():ok(f"| {y} | {m(r['committed'])} | {m(r['of_it_partner_redacted'])}, {p(r['of_it_partner_redacted'],r['committed'])} | {m(r['paid_out'])} |" in R,'row '+y)
ok(f"committed {m(b['committed'])} for the West Bank and Gaza, after {m(a['committed'])} the year before. For {m(b['of_it_partner_redacted'])} of it, {p(b['of_it_partner_redacted'],b['committed'])}, the" in R,'the first paragraph');ok(0.7<=b['of_it_partner_redacted']/b['committed']<0.75,'seven of every ten')
s=sum(int(k['committed']) for k in K);ok(abs(s-b['committed'])<=len(K),'the categories add up')
for k in K:ok(f"| {k['category']} | {m(int(k['committed']))} |" in R,'category '+k['category'])
ok(K[0]['category']=='Humanitarian Assistance' and f"{p(int(K[0]['committed']),b['committed'])} of the money of fiscal 2024 is filed as emergency relief" in R,'emergency relief')
for w in W:ok(f"| {w['page'][5:]} | \"{w['words']}\" |" in R or w['words'] in R or w['page']=='page 2','words of '+w['page'])
have=[w['words'] for w in W]+['reporting agencies can limit the disclosure of data if such information jeopardizes the priorities or interests of the U.S. government or the health and safety of its implementing partners']
for n,t in(('README',R),('LIMITS',L)):
    for q in [z for z in re.findall(r'"([^"]*)"',t) if len(z)>=25]:ok(any(q in h for h in have),n+' has a quotation that no table has: '+q[:60])
for q,g in re.findall(r'\| (\d+) \| "([^"]+)" \|',R):ok(any(w['words']==g and w['page']=='page '+q for w in W),'page of '+g[:40])
n=lambda k:F[k]['number'];ok(f"${n('awards as of October 2024, in millions of dollars')} million in USAID's emergency awards there as of October 2024 (page 15)" in R and f"{n('people and organizations found eligible')} were found eligible and {n('people and organizations found ineligible')} ineligible (page 7)" in R,'the World Food Programme');ok([F[k]['page'] for k in F]==['page 15','page 7','page 7'],'its pages')
ok(f"it is {b['committed_in_constant_dollars']/a['committed_in_constant_dollars']:.2f} times the year before, in current dollars {b['committed']/a['committed']:.2f} times" in L and f"In fiscal 2024 {m(b['paid_out'])} was paid out" in L,'limits');ok('not money to Hamas' in L and 'does not say which line' in L,'limits, words')
ok((P/'tables/the_file.tsv').read_text().split('sha256\t')[1].strip()==S['S1']['sha256'],'the hash of the file');print(len(Y),'years,',len(K),'categories,',len(W),'quotations');print('count: PASS')
