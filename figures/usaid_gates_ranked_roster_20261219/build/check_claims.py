"""Check the calculation table, signed actions and factual comparisons.

Supply the entry folder to run the checks. Use --list alone to print
the additional checks exercised with deliberately changed inputs.
"""
from collections import Counter
from datetime import date
from decimal import Decimal as D
from pathlib import Path
import csv
import json
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import Finding, need, pct, read, read_record, recipients, tokens, check_sub, USAID, GATES
from claims import verify as check_figures

SIDE_COLUMNS = ['reader_org', 'committed_total_reader', 'n_grants']
SIDE = 'record/inputs/GATES_SIDE_checked.tsv'
ACTIONS = 'record/world_food_programme.json'
FIELDS = ['claim_id', 'claim', 'source_ids', 'rests_on', 'calculation_or_scope']
WFP = 'R0002'
HUMANITARIAN = 'STRIP:shared:Humanitarian Assistance:usd'
LINKED = 'STRIP:shared:TOTAL reached by award number:usd'
IDENTITY = ['record/inputs/'+name+'.tsv' for name in ('USASPENDING_UNITS','SUBRECIPIENTS','SUBAWARD_PAGES')]


def read_side(root):
    with (root / SIDE).open(encoding='utf8', newline='') as stream:
        return list(csv.reader(stream, delimiter='\t'))


def check_side(table, top, groups, values):
    need(table and table[0] == SIDE_COLUMNS and all(len(r) == 3 for r in table), 'grant columns')
    need(len(table) == 41 and [r[0] for r in table[1:]] == [r['row_id'] for r in top], 'grant roster')
    seen = set()
    for (key, amount, count), org in zip(table[1:], top, strict=True):
        ids = org['gates_ids'].split()
        need(ids and len(set(ids)) == len(ids) and not seen.intersection(ids), 'repeated grantee', key)
        seen.update(ids)
        need(set(ids) <= groups.keys(), 'missing grantee', key)
        dollars = sum(int(groups[g]['committed_usd']) for g in ids)
        number = sum(int(groups[g]['n_grants']) for g in ids)
        need(str(dollars) == amount == org[GATES] == values['ORG:'+key+':gates'], 'grant amount', key)
        need(str(number) == count == values['ORG:'+key+':gates_grants'], 'grant count', key)
    return sum(int(r[2]) for r in table[1:]), sum(int(r[1]) for r in table[1:])


def check_names(top, groups, labels, notes):
    ids = [k for r in top for k in r['gates_ids'].split()]
    printed = [groups[k]['grantee_as_printed'] for k in ids]
    need(len(ids) == len(set(printed)) == 41, 'distinct printed names')
    need(all(name in labels or name in notes for name in printed), 'printed name coverage')
    joint = [r for r in top if len(r['gates_ids'].split()) > 1]
    need(len(joint)==1 and joint[0]['rank_fy_span']=='21', 'joint rank')
    pair = [groups[k] for k in joint[0]['gates_ids'].split()]
    need({r['grantee_as_printed'] for r in pair} == {'Global Communities, Inc.', 'Global Communities'},
         'rank 21 names')
    need({r['country_as_printed'] for r in pair} == {'United States'} and
         {urlsplit(r['websites']).hostname for r in pair} == {'www.globalcommunities.org'}, 'shared host')
    for r in pair:
        entry = f"{r['grantee_as_printed']}  |  {r['n_grants']} grants  |  ${int(r['committed_usd']):,}"
        need(entry in notes.splitlines(), 'rank 21 evidence')


def distinct(pairs):
    result = dict(pairs)
    need(len(pairs) == len(result), 'duplicate key')
    return result


def check_actions(actions, sources, units, net):
    amounts = []
    for key, row in actions.items():
        year = row['fiscal_year']
        action = date.fromisoformat(row['action_date'])
        source = row['source_id']
        need(key and row['award_id_fain'] and 2001 <= year <= 2025, 'action scope', key)
        need(source in sources and source == ('U1' if year >= 2007 else 'U2')+'.FY'+str(year),
             'action file', key)
        need(action.year + (action.month >= 10) == year, 'action date', key)
        need((row['recipient_name'], row['country_code']) in units, 'action recipient', key)
        amounts.append(D(row['federal_action_obligation']))
    pos = sum(a for a in amounts if a > 0)
    neg = sum(a for a in amounts if a < 0)
    counts = Counter(a.compare(D(0)) for a in amounts)
    need(counts == {1: 2208, 0: 1489, -1: 327}, 'action signs')
    need(neg == D('-818020907.22') and pos + neg == net, 'net actions')
    return pos, neg


def usd(amount):
    return f'${amount:,.2f}'


def billion(amount):
    return f'${amount / D(10**9):.2f} billion'


def population(matches, only, evidence):
    need({r['source_ids'] for r in matches.values()} == {'U1;U2;G1'}, 'monetary sources')
    examples = {r['row_id'] for r in evidence if r['source_id'].startswith('U3.')}
    need(only <= examples and len(only) == 339, 'identity evidence')
    need(any(r['row_id'] in only and r['source_id'].startswith('U3.FY2027.') and
             r['subaward_date'] >= '2026-10' for r in evidence), 'identity period')
    dollars = sum(D(matches[k]['gates_committed_usd']) for k in only)
    need(dollars == 5536770381, 'subrecipient commitments')
    return dollars


def comparisons(root):
    inputs = root/'record/inputs'
    _, matches, ranked = recipients(inputs, root)
    records = {k: r['value'] for k, r in read_record(root).items()}
    shown = {r['element']: r['text'] for r in read(root/'elements.tsv')}
    src = {r['source_id'] for r in read(root/'sources.tsv')}
    need({f'U1.FY{fy}' for fy in range(2007, 2027)} | {f'U2.FY{fy}' for fy in range(2001, 2007)}
         | {'U3', 'G1', 'F1'} == src, 'source list')
    need(records['DATES:USAID'] == 'FY2001–2025' and records['DATES:Gates'] == '1994–2026', 'comparison years')
    top, rest = ranked[:40], ranked[40:]
    positive = [r for r in rest if D(r[USAID]) > 0]
    zero = [r for r in rest if D(r[USAID]) == 0]
    negative = [r for r in rest if D(r[USAID]) < 0]
    need(all(D(r[USAID]) > 0 for r in top), 'leading signs')
    need(len({r['row_id'] for r in ranked}) == len(ranked) == 847, 'rank count')
    need([ranked[i]['row_id'] for i in (0,1,39)] == ['R0001',WFP,'R0041'], 'named ranks')
    need(D(top[-1][USAID]) > D(rest[0][USAID]), 'rank boundary')
    need(len(positive)==451 and len(zero)==350 and len(negative)==6, 'sign counts')
    units = list(read(inputs/'USASPENDING_UNITS.tsv'))
    only = check_sub(inputs)
    evidence = list(read(inputs/'SUBRECIPIENTS.tsv'))
    matched_grants = population(matches, only, evidence)
    need(only <= {r['row_id'] for r in zero} and len(only) == int(records['SIGN:sub']) == 339,
         'subrecipient group')
    groups = list(read(inputs/'GATES_GRANTEES_848.tsv', True))
    gids = {r['gates_id']: r for r in groups}
    need(len(groups) == len(gids) == 861, 'grantee groups')
    table = read_side(root)
    count, total = check_side(table, top, gids, records)
    notes = (root/'FIGURE_NOTES.txt').read_text()
    labels = '\n'.join(shown.values())
    check_names(top, gids, labels, notes)
    need(total == D(records['STORY:gates_top40']) and count == 2931, 'grant column totals')
    actions = json.loads((root/ACTIONS).read_text(), object_pairs_hook=distinct)
    units_wfp = {(r['recipient_unit'],r['country_code']) for r in units
                 if r['row_id']==WFP and r['relationship']=='prime'}
    wfp = D(ranked[1][USAID])
    gross, reductions = check_actions(actions, src, units_wfp, wfp)
    name = matches[WFP]['name_on_gates_list']
    need(name == shown['1.row.ORG:R0002.label'] == 'World Food Programme', 'recipient label')
    need(D(top[0][USAID]) > wfp > D(top[2][USAID]), 'second place')
    need(D(ranked[1][GATES]) > 0, 'grantee entry')

    def sums(rows):
        return tuple(sum(D(r[c]) for r in rows) for c in (USAID,GATES))
    u, g = sums(ranked)
    ut, gt = sums(top)
    ur, gr = sums(rest)
    up, gp = sums(positive)
    need((ut+ur, gt+gr) == (u, g), 'full groups')
    need((up-ur) == -sums(negative)[0] > 0 and sums(zero)[0] == 0, 'negative balances')
    need(wfp > 2*up > 2*ur > 0, 'double both groups')
    need(gr > gt > gp > 0 and gr-gp == sums(zero)[1]+sums(negative)[1], 'reversal')
    values = {'WHOLE:usas':u,'WHOLE:gates_drawn':g,'STORY:top40_usas':ut,
              'STORY:gates_top40':gt,'OTHER:total':ur,'OTHER:gates':gr,
              'SIGN:positive:usaid':up,'SIGN:positive:gates':gp,'ORG:R0002:total':wfp,
              'WHOLE:n_drawn':len(ranked),'CUT:top':len(top),'OTHER:n':len(rest),
              'SIGN:positive:count':len(positive),'SIGN:negative:count':len(negative),
              'SIGN:zero:count':len(zero),'SIGN:negative:usaid':ur-up}
    for k, value in values.items():
        need(D(records[k]) == value, 'comparison record', k)
    need(2*ut>u and pct(ut,u) == records['STORY:top40_share']+'%', 'prime share')
    need(pct(gt,g) == records['CUT:gates_share']+'%', 'grant share')
    category = shown['4.c1.label']
    ha, linked = D(records[HUMANITARIAN]), D(records[LINKED])
    need(category == 'Humanitarian Assistance' and pct(ha,linked)==shown['4.c1.match'], 'category share')
    need(ha == D('46299571074.35') and linked == D('163021673398.27'), 'category base')

    # Each row names its supporting record keys. Operations use full precision.
    facts = {}
    def fact(key, sources, refs, proof, *required):
        need(all(r in records or r in shown or r==ACTIONS or r in IDENTITY for r in refs), 'unknown comparison key', key)
        need(set(sources.split(',')) <= {'U1','U2','U3','F1','G1'}, 'unknown source', key)
        facts[key] = (sources, ' | '.join(refs), proof, required)

    match = 'U1,U2,U3,G1'
    agency = 'U1,U2'
    all_grants = ['WHOLE:gates_drawn','WHOLE:n_drawn','WHOLE:n_orgs','LABEL:IFC',
                  'SOURCE:Gates','DATES:Gates','SOURCE:USAID','S:gates_src']
    grants = ['CUT:top','STORY:gates_top40','WHOLE:gates_drawn','CUT:gates_share']
    prime = ['CUT:top','STORY:top40_usas','WHOLE:usas','STORY:top40_share','DATES:USAID','WHOLE:n_drawn']
    food = ['ORG:R0002:total','ORG:R0002:name','ORG:R0002:rank','DATES:USAID',ACTIONS]
    sign = ['SIGN:positive:count','SIGN:positive:usaid','SIGN:zero:count',
            'SIGN:negative:count','SIGN:negative:usaid','OTHER:total']
    both = ['STORY:gates_top40','OTHER:gates','SIGN:positive:gates','SIGN:positive:count','CUT:top']
    grant_note = f'Grants dated 1994–2026. {len(ranked)} ranked matches after excluding the International Finance Corporation. Total {usd(g)}.'
    share_u = f'Net USAID prime assistance obligations for ranks 1–40 divided by ranks 1–847, FY2001–2025. {usd(ut)} / {usd(u)} = {pct(ut,u)}.'
    share_g = f'Gates commitments for the same first 40. {usd(gt)} / {usd(g)} = {pct(gt,g)}.'
    net = f'{name}, FY2001–2025. {usd(gross)} in positive actions less {usd(-reductions)} in reductions = {usd(wfp)}.'
    fact('T01', match, all_grants, grant_note, 'Gates Foundation',billion(g),'1994-2026',str(len(ranked)),'USAID')
    fact('T02', match, prime+grants[1:], share_u+' '+share_g, str(len(top)),pct(gt,g),pct(ut,u),billion(u),'net USAID prime assistance obligations','2001-2025')
    fact('T03', agency, food, net, name,billion(wfp),'USAID obligated','prime assistance','after reductions')
    fact('T04', match, food+['OTHER:n','OTHER:total','SOURCE:Gates'],
         f'Ranks 41–847 include every sign. {usd(wfp)} less twice {usd(ur)} leaves {usd(wfp-2*ur)}.',
         'more than twice','combined net USAID obligations',str(len(rest)),'Gates Foundation')
    fact('T05', match, prime+['SOURCE:Gates'], share_u, 'net USAID prime assistance obligations','Gates Foundation',
         'forty organizations','most',str(len(ranked)))
    fact('T06', match, ['DATES:USAID','1.table.guide','WHOLE:n_drawn','S:obligation'],
         'Numeric ranks use signed USAID prime assistance obligations in fiscal years 2001–2025. Subawards can establish a match but add no dollars.',
         'net USAID obligations','prime assistance','2001 through 2025')
    fact('T07', match, ['ORG:R0001:rank','ORG:R0041:rank','CUT:top','1.row.ORG:R0001.label','3.row.ORG:R0041.label'],
         'The World Bank (IBRD) is first. The International AIDS Vaccine Initiative is fortieth. The five IBRD channels count once within that organization.',
         'forty organizations')
    fact('T08', match, prime, share_u, pct(ut,u),billion(u),'net USAID prime assistance obligations')
    fact('T09', match, food+['ORG:R0001:total','ORG:R0003:total'],
         f'{name} ranks second among the {len(ranked)}. The amounts immediately above and below are {usd(D(top[0][USAID]))} and {usd(D(top[2][USAID]))}.',
         'second','net USAID obligations')
    fact('T10', match, ['OTHER:n','OTHER:total','DATES:USAID'],f'Net USAID prime assistance obligations to ranks 41–847 total {usd(ur)}.',billion(ur))
    fact('T11', match, ['SIGN:sub','SIGN:zero:count','3.foot.subs.1']+IDENTITY,
         f'{len(only)} of the {len(zero)} with zero net prime obligations matched only through reported subawards. Their Gates commitments total {usd(matched_grants)}. U3 identifies recipients through part of FY2027. No subaward dollars enter the comparison.',
         'only as subrecipients')
    fact('T12', match, sign, f'The six negative balances reduce the net by {usd(up-ur)}. Zero balances leave the sum unchanged.',
         'six negative balances', f'${up-ur:,.0f}', 'zeros leave it unchanged')
    fact('T13', match, sign, f'Ranks 41–847 with positive net prime obligations. {len(positive)} organizations and {usd(up)}.',str(len(positive)),'positive net obligations')
    fact('T14', match, food+sign, f'{usd(wfp)} less twice {usd(up)} leaves {usd(wfp-2*up)}.',name,"haven't caught up")
    fact('T15', match, all_grants, grant_note,'1994 through 2026',billion(g))
    fact('T16', match, grants, share_g,'forty',billion(gt),pct(gt,g))
    fact('T17', match, both, f'Ranks 41–847 together account for more in Gates commitments than ranks 1–40. {usd(gr)} less {usd(gt)} = {usd(gr-gt)}.',
         'Gates Foundation','committed more','forty')
    fact('T18', match, both, f'The Gates comparison reverses when restricted to positive net USAID amounts. {usd(gr)} > {usd(gt)} > {usd(gp)}.', 'answer changes')
    fact('T19', match, both, f'Gates commitments to the {len(positive)} with positive net USAID amounts below rank 40 total {usd(gp)}.',
         'Gates Foundation',billion(gp),'forty')
    fact('T20', match, both, f'Among organizations with positive net USAID amounts, the first 40 lead by {usd(gt-gp)}. Their share is {pct(gt,gt+gp)} of {usd(gt+gp)}.',
         'forty','most')
    fact('T21', 'F1,'+match, [HUMANITARIAN, LINKED,'4.c1.label','4.c1.match','S:joined','SOURCE:FA'],
         f'Linked ForeignAssistance.gov obligations filed under {category}. {usd(ha)} / {usd(linked)} = {pct(ha,linked)}. The denominator includes all nine linked categories.',
         '"'+category+'"','match by number')
    fact('T22', agency, food, net, name,billion(wfp),'USAID obligated','net prime assistance')
    fact('T23', agency, food, net, name,billion(wfp),'net USAID obligations','prime assistance')
    fact('T24', 'U1,U2,G1', food+['ORG:R0002:gates','ORG:R0002:gates_grants','SOURCE:Gates'],net+' This recipient appears on the grant list.',
         name,billion(wfp),'Gates Foundation grantee','USAID obligated a net')
    return facts, (table, top, gids, records, actions, src, units_wfp, wfp, labels, notes, matches, only, evidence), (count, total)


def verify(rows, facts):
    need([r['claim_id'] for r in rows] == list(facts), 'statement coverage')
    for row in rows:
        key = row['claim_id']
        sources, refs, proof, required = facts[key]
        need(list(row) == FIELDS and row['source_ids']==sources and row['rests_on']==refs, 'statement sources', key)
        need(row['calculation_or_scope']==proof, 'statement calculation', key)
        need(all(piece in row['claim'] for piece in required), 'statement literal', key)
        need(tokens(row['claim']) == tokens(' '.join(required)), 'statement numbers', key)
    return len(rows)


FAULTS = [
    ('grant columns','Add a column to the grant table'),
    ('grant roster','Drop the last grant row'),
    ('grant roster','Repeat one grant row in place of another'),
    ('grant amount','Change one commitment total'),
    ('grant count','Change one grant count'),
    ('printed name coverage','Omit the full name of Catholic Relief Services from the notes'),
    ('shared host','Give the two entries at rank 21 different website hosts'),
    ('rank 21 evidence','Omit the shorter of the two rank 21 entries from the notes'),
    ('action scope','Move a signed action past the fiscal cutoff'),
    ('action signs','Omit a negative action'),
    ('net actions','Add one dollar to a positive action'),
    ('statement coverage','Omit a claim'),
    ('statement sources','Replace the reference for a claim'),
    ('statement calculation','Replace the positive-only calculation with the full comparison'),
    ('statement literal','Use the amount before the IFC exclusion'),
    ('statement numbers','Append a number with no support'),
    ('monetary sources','Treat the subaward index as a monetary source'),
    ('identity evidence','Omit the subaward examples for one match'),
    ('identity period','Stop the identity evidence before the saved part of FY2027'),
    ('subrecipient commitments','Omit a commitment to one organization matched only as a subrecipient'),
    ('statement sources','Omit U3 from the population comparison')]


def exercise(rows, facts, inputs):
    from self_test import fault
    t, top, gids, rec, acts, src, units, wfp, labels, notes, matches, only, evidence = inputs
    def side(changed):
        return check_side(changed,top,gids,rec)
    def signed(changed):
        return check_actions(changed,src,units,wfp)
    def change(index, **kwargs):
        new=rows.copy()
        new[index]=dict(new[index],**kwargs)
        return verify(new,facts)
    pos, neg = (next(k for k,r in acts.items() if D(r['federal_action_obligation'])*sign>0) for sign in (1,-1))
    altered=str(D(acts[pos]['federal_action_obligation'])+1)
    one = min(k for k in only if D(matches[k]['gates_committed_usd']) > 0)
    cases=[
        lambda:side([t[0]+['extra']]+t[1:]),
        lambda:side(t[:-1]),
        lambda:side(t[:-1]+[t[-2]]),
        lambda:side(t[:-1]+[[t[-1][0],str(int(t[-1][1])+1),t[-1][2]]]),
        lambda:side(t[:-1]+[[*t[-1][:2],str(int(t[-1][2])+1)]]),
        lambda:check_names(top,gids,labels,notes.replace('Catholic Relief Services, Inc.','')),
        lambda:check_names(top,{**gids,'G00766':dict(gids['G00766'],websites='https://example.org/')},labels,notes),
        lambda:check_names(top,gids,labels,notes.replace('Global Communities  |  3 grants','3 grants')),
        lambda:signed({**acts,pos:dict(acts[pos],fiscal_year=2026)}),
        lambda:signed({k:v for k,v in acts.items() if k!=neg}),
        lambda:signed({**acts,pos:dict(acts[pos],federal_action_obligation=altered)}),
        lambda:verify(rows[:-1],facts),
        lambda:change(0,rests_on='OTHER:total'),
        lambda:change(13,calculation_or_scope=rows[3]['calculation_or_scope']),
        lambda:change(0,claim=rows[0]['claim'].replace('$54.17','$54.22')),
        lambda:change(0,claim=rows[0]['claim']+' 1'),
        lambda:population({**matches,one:dict(matches[one],source_ids='U1;U2;G1;U3')},only,evidence),
        lambda:population(matches,only,[r for r in evidence if r['row_id']!=one]),
        lambda:population(matches,only,[dict(r,subaward_date='2025-09-30') for r in evidence]),
        lambda:population({**matches,one:dict(matches[one],gates_committed_usd='0')},only,evidence),
        lambda:change(1,source_ids='U1,U2,G1')]
    for (code,_), case in zip(FAULTS,cases,strict=True):
        fault(code,case)
    return len(cases)


def main(root):
    figures = check_figures(list(read(root/'claims.tsv')),root)
    facts, inputs, (count,total) = comparisons(root)
    rows = list(read(root/'TEXT_CLAIMS.tsv'))
    names = {inputs[2][k]['grantee_as_printed'] for r in inputs[1] for k in r['gates_ids'].split()}
    print('Grant calculation',len(inputs[0])-1,'organizations',len(names),'printed names',count,'grants',total,'committed USD')
    print('World Food Programme signed actions',len(inputs[4]),'net USD',inputs[7])
    print('Supported figure statements',figures,'additional factual statements',verify(rows, facts))
    print('Additional deliberate faults detected',exercise(rows, facts, inputs))


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Supply the entry folder or --list')
    if sys.argv[1]=='--list':
        for i,(_,case) in enumerate(FAULTS,1): print(f'{i}. {case}.')
    else:
        try: main(Path(sys.argv[1]))
        except Finding as error: raise SystemExit(str(error))
