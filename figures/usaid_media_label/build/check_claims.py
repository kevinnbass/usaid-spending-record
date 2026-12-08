#!/usr/bin/env python3
"""check_claims.py: every number and name in claims.tsv must be found in the record rows or figure elements its claim
rests on.

  python3 -I -B build/check_claims.py [--entry DIR]

For each claim: every id in rests_on must be a record id (record/record.tsv) or an element id (elements.tsv); every number
in the claim's sentence must be listed in numbers_and_names (or stand inside a listed name, such as 19 in COVID-19); and
every listed item must be found in those rows: "$X billion" as a record value that rounds to X billions (or the text "$XB"
or "$X billion" on an element), "$X million" likewise in millions, "X%" as a record value of X or the text "X%", a plain
number as a record value or a number in the text, and a name word for word (in a row's value or text, or in its id,
which names a category). The by-year table's rows are cited as by_year.<fiscal year>, and a claim
"In every fiscal year A to B, ..." must hold there (both yes columns) in every year A to B. Prints one line per claim and a last line
'claims: PASS ...' or 'claims: FAIL ...'; exit 0 on PASS."""
import argparse, csv, os, re, sys
from decimal import Decimal as D, InvalidOperation
ap = argparse.ArgumentParser()
ap.add_argument('--entry', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E = ap.parse_args().entry


def tsv(p):
    return list(csv.DictReader(open(os.path.join(E, p), encoding='utf-8', newline=''), delimiter='\t'))


rec = {r['id']: r['value'] for r in tsv('record/record.tsv')}
el = {}
for r in tsv('elements.tsv'):
    el.setdefault(r.get('element_id') or r.get('element'), []).append(r['text'])
BY = {r['fiscal_year']: r for r in tsv('record/tables/by_year_withheld_and_two_names.tsv')}
for y, r in BY.items():
    el['by_year.' + y] = ['fiscal ' + y + ' ' + ' '.join(r.values())]
NUM = re.compile(r'\$?\d[\d,]*(?:\.\d+)?%?(?: (?:billion|million))?')


def dec(s):
    try:
        return D(s.replace(',', ''))
    except (InvalidOperation, AttributeError):
        return None


def found(tok, ids):
    vals = [rec[i] for i in ids if i in rec]
    texts = vals + [t for i in ids for t in el.get(i, [])]
    m = re.fullmatch(r'\$(\d[\d,]*(?:\.\d+)?) (billion|million)', tok)
    if m:
        x, unit = m.group(1), m.group(2)
        nd = len(x.split('.')[1]) if '.' in x else 0
        div = D(10) ** (9 if unit == 'billion' else 6)
        for v in vals:
            d = dec(v)
            if d is not None and f'{d / div:.{nd}f}' == x:
                return True
        return any(f'${x}{unit[0].upper()}' in t or f'${x} {unit}' in t for t in texts)
    m = re.fullmatch(r'(\d+(?:\.\d+)?)%', tok)
    if m:
        return any(v == m.group(1) for v in vals) or any(tok in t for t in texts)
    if re.fullmatch(r'\d[\d,]*(?:\.\d+)?', tok):
        return any(v == tok for v in vals) or any(re.search(r'(?<![\d.])' + re.escape(tok) + r'(?![\d])', t) for t in texts)
    return any(tok in t for t in texts) or any(tok in i for i in ids)  # a name may be the row's own id (a category)


fails, n = [], 0
for c in tsv('claims.tsv'):
    n += 1
    ids = [x.strip() for x in c['rests_on'].split(' ; ') if x.strip()]
    toks = [x.strip() for x in c['numbers_and_names'].split(' ; ') if x.strip()]
    bad = [i for i in ids if i not in rec and i not in el]
    names = [t for t in toks if not NUM.fullmatch(t)]
    for num in NUM.findall(c['claim']):
        num = num.rstrip(',')
        if num not in toks and not any(num in t for t in names):
            bad.append('number not listed: ' + num)
    bad += ['not found: ' + t for t in toks if not found(t, ids)]
    for m in re.finditer(r'[Ii]n every fiscal year (\d{4}) to (\d{4})', c['claim']):
        no = [y for y in range(int(m.group(1)), int(m.group(2)) + 1) if str(y) not in BY or
              BY[str(y)]['withheld_share_above_0'] != 'yes' or BY[str(y)]['both_names_with_obligations_above_0'] != 'yes']
        bad += ['does not hold in fiscal %d (by-year table)' % y for y in no]
    print(f"{c['claim_id']}: " + ('OK' if not bad else 'FAIL ' + ' | '.join(bad)))
    if bad:
        fails.append(c['claim_id'])
print(f'claims: {"PASS" if not fails else "FAIL"} ({n} claims; {len(fails)} failing{": " + ", ".join(fails) if fails else ""})')
sys.exit(1 if fails else 0)
