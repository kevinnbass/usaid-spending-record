#!/usr/bin/env python3
"""Counts people who gave, by employer, from the FEC's own bulk file "Contributions by individuals".
  python3 build/count_from_fec.py 2024 itcont.txt [more files]
Get the file for an election from https://www.fec.gov/data/browse-data/?tab=bulk-data (indiv24.zip, indiv20.zip, indiv16.zip; itcont.txt is inside).
Prints totals only, never a person. Python 3, standard library only."""
import collections, re, sys
DEM = {'2016': {'C00575795', 'C00586537', 'C00619411'}, '2020': {'C00703975', 'C00744946', 'C00746651'}, '2024': {'C00703975', 'C00744946', 'C00838912'}}
REP = {'2016': {'C00580100', 'C00618371', 'C00618389'}, '2020': {'C00580100', 'C00618371', 'C00618389'}, '2024': {'C00828541', 'C00873893', 'C00770941', 'C00867937', 'C00867275'}}
PLATFORMS = {'C00401224', 'C00694323'}   # ActBlue, WinRed: they name the campaign that the gift was for
US = r'^(U\.? ?S\.? ?|UNITED STATES (OF AMERICA )?)?'
GROUPS = [('USAID', r'\bUSAID\b|^U\.? ?S\.? ?A\.?I\.?D\.?$|AGENCY (FOR|OF) INT\S* ?DEV'),
 ('Chemonics', r'^CHEMONICS(?! CAP)'), ('Catholic Relief Services', r'^CATHOLIC RELIEF SERV'), ('FHI 360', r'^FHI ?-?360|^FAMILY HEALTH INTERNATIONAL'),
 ('DAI', r'^DAI$|^DAI,? (GLOBAL|INC)|^DEVELOPMENT ALTERNATIVES'), ('JSI', r'^JSI R|^JOHN SNOW,? ?(INC|INST|INT|$)|^JSI$'), ('Abt', r'^ABT (ASSOC|GLOBAL)'),
 ('RTI', r'^RTI INT|^RESEARCH TRIANGLE INST'), ('Partnership for Supply Chain Management', r'PARTNERSHIP FOR SUPPLY CHAIN|^PFSCM'),
 ('Management Sciences for Health', r'^MANAGEMENT SCIENCES FOR H'), ('CARE', r'^CARE (USA|INTERNATIONAL)|^CARE$'),
 ('Postal Service', US + r'(POSTAL SERVICE|POST OFFICE|MAIL$)|^U\.?S\.?P\.?S\b'), ('State Department', US + r'(DEP\S* OF STATE|STATE DEP\S*)$|^(U\.? ?S\.? |UNITED STATES )DEP\S* OF STATE\b')]
TEN = [g for g, _ in GROUPS[1:11]]
# two short names that other firms use, too: the job has to fit
JOB = {'JSI': r'HEALTH|LIBRAR|PROGRAM|NON-?PROF|NGO|EDITOR|CONSULTAN|TECHNICAL ADV|DEVELOPMENT|ANTHROP|POLICY|RESEARCH', 'CARE': r'HUMANITAR|NGO|NON-?PROF|FOOD SEC|INTERNATIONAL|GLOBAL|ADVOCA|RELIEF|DEVELOPMENT'}
GROUPS = [(g, re.compile(r)) for g, r in GROUPS]; ANY = re.compile('|'.join('(?:%s)' % r.pattern for _, r in GROUPS)); OUT = re.compile(r'RETIRED|FORMER|\bEX-')
def person(name):
    last, _, first = name.upper().partition(',')
    first = re.sub(r'[^A-Z ]', '', re.sub(r'\b(MR|MRS|MS|DR|MISS|HON)\b\.?', '', first)).split()
    return re.sub(r'\b(JR|SR|II|III|IV)\b\.?|[^A-Z]', '', last), first[0] if first else ''
def count(year, lines):
    seen = set(); who = collections.defaultdict(set)
    for l in lines:
        c = l.rstrip('\n').split('|')
        if len(c) < 21: continue
        emp = c[11].upper().strip()
        if not ANY.search(emp): continue
        job = c[12].upper(); group = next(g for g, r in GROUPS if r.search(emp))
        if OUT.search(emp) or OUT.search(job) or (emp in JOB and not re.search(JOB[emp], job)) or c[20] in seen: continue
        seen.add(c[20])
        if float(c[14] or 0) <= 0 or c[6] not in ('IND', 'CAN', ''): continue
        to = c[0]
        if to in PLATFORMS: to = c[15] if re.match(r'C\d{8}$', c[15]) and c[15] != to else (re.findall(r'C\d{8}', c[19]) or [''])[0]
        elif c[18] == 'X' or c[5] not in ('15', '15E'): continue
        side = 'democrat' if to in DEM[year] else 'trump' if to in REP[year] else None
        if side: who[group, side].add(person(c[7]))
    return who
def main(year, files):
    who = count(year, (l for f in files for l in open(f, encoding='utf-8', errors='replace')))
    print('employer\tdemocrat\ttrump')
    for g, _ in GROUPS: print(g, len(who[g, 'democrat']), len(who[g, 'trump']), sep='\t')
    print('the ten together', *(len(set().union(*[who[g, s] for g in TEN])) for s in ('democrat', 'trump')), sep='\t')
if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in DEM: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
