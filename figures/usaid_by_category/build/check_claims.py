#!/usr/bin/env python3
"""check_claims.py: every number and name in claims.tsv must stand in record/ or elements.tsv, and every element or record
id a claim cites must exist.

  python3 -I -B build/check_claims.py [--entry DIR]     (DIR: this folder by default)

Numbers are dollar amounts ("$14.4 billion"), shares ("29%"), "N cents" and whole numbers; names are the fixed list NAMES
below, when the claim holds them. A number or name counts as found when it stands in the text of any element
(elements.tsv) or in the value or display of any row of record/figure_record.tsv or record/texts.tsv; a whole number only
where no digit, comma or point stands before it and no digit after it. claims.tsv, elements.tsv and
record/figure_record.tsv are tab-separated text with csv quoting; record/texts.tsv is plain tab-separated text.
Prints each failure and a last line 'claims: N claims, M numbers and names, F failures; PASS' (or FAIL); exit 0 on PASS."""
import argparse, csv, os, re, sys
ap = argparse.ArgumentParser()
ap.add_argument('--entry', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ent = ap.parse_args().entry


def rows(rel, quoted):
    f = open(os.path.join(ent, rel), encoding='utf-8', newline='')
    return list(csv.DictReader(f, delimiter='\t') if quoted else csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


els = {r['element']: r['text'] for r in rows('elements.tsv', True)}
rec = {r['id']: r['value'] + '\t' + r['display'] for r in rows('record/figure_record.tsv', True)}
for r in rows('record/texts.tsv', False):
    rec.setdefault(r['id'], r['value'])
corpus = '\n'.join(els.values()) + '\n' + '\n'.join(rec.values())
NAMES = ['Health', 'Humanitarian Assistance', 'Economic Development', 'Program Support', 'Macroeconomic Foundation for Growth',
         'Macroeconomic Support', 'Education and Social Services', 'Peace and Security', 'Environment',
         'Democracy, Human Rights, and Governance', 'World Bank Group', 'Ukraine', 'ForeignAssistance.gov', 'USAID']
fails, n, ntok = [], 0, 0
for r in rows('claims.tsv', True):
    n += 1
    s = r['claim']
    toks = re.findall(r'\$[0-9][0-9,.]* (?:billion|million)|[0-9][0-9,.]*%|[0-9]+ cents|\b[0-9][0-9,]*\b', s)
    toks += [x for x in NAMES if x in s]
    for t in toks:
        ntok += 1
        if t.isdigit():
            ok = re.search(r'(?<![0-9.,])%s(?![0-9])' % re.escape(t), corpus) is not None
        else:
            ok = t in corpus
        if not ok:
            fails.append('claim %s: "%s" is in neither record/ nor elements.tsv' % (r['n'], t))
    for kind, i in re.findall(r'(element|record) ([\w.]+)', r['rests_on']):
        if (kind == 'element' and i not in els) or (kind == 'record' and i not in rec):
            fails.append('claim %s: cites %s %s, which does not exist' % (r['n'], kind, i))
for f in fails:
    print(f)
print('claims: %d claims, %d numbers and names, %d failures; %s' % (n, ntok, len(fails), 'PASS' if not fails else 'FAIL'))
sys.exit(1 if fails else 0)
