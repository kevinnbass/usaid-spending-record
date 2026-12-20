"""Connect the figure's statements to the organization table, marks and source lines."""
from pathlib import Path
from decimal import Decimal as D
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from amounts import index, need, ROOT, read, sha


def source_bytes():
    items = read(ROOT/'data/entry_inputs.tsv')
    expected = index(items, 'entry_path')
    for row in items:
        if row['use'].startswith(('data/', 'fonts/')):
            p = ROOT/row['use']
            need(p.stat().st_size == int(row['bytes']) and sha(p) == row['sha256'],
                 'input bytes '+p.name)
    for line in read(ROOT/'data/basis.tsv'):
        need(line['entry_path'] in expected and line['id'][1:] == line['line'] and
             line['excerpt'].strip(), 'reader reference')
    return len(items)


def dollars(value):
    return '$'+format(value / D(10)**9, '.2f')+' billion'


def verify_text(rows, values):
    by_id = index(rows, 'element')
    v = values
    expected = {
        'kicker':'USAID AND THE GATES FOUNDATION',
        'headline':f"The same {v['cut']} organizations",
        'selection.1':f"Both totals cover {v['population']} matches. These {v['cut']} rank highest",
        'selection.2':'by net USAID prime assistance obligations.',
        'usa.label':'of net USAID prime obligations',
        'usa.dates':'Fiscal years '+v['usa_years'],
        'gates.label':'of listed Gates commitments',
        'gates.dates':'Grants dated '+v['gates_years'],
        'sub.1':f"{v['sub']} of the {v['population']} matched only as subrecipients.",
        'sub.2':'They add $'+format(v['sub_prime'], '.0f')+' in prime obligations. Gates commitments to them count.',
        'sub.3':'The USAID total excludes subaward amounts.',
        'match':f"Names, places and other records support at least {v['floor']} matches.",
        'excluded.1':f"Both totals omit the {v['ifc']}.",
        'excluded.2':'Its USAspending entry includes money for other funds.',
        'limit.1':'Neither total shows who was paid, whether one funder',
        'limit.2':'paid the other or how a recipient used the money.',
        'source':v['source']+'  ·  Gates Foundation grant list, '+v['edition']
    }
    for k in ('usa', 'gates'):
        expected[k+'.amounts'] = ' of '.join(dollars(v[k+i]) for i in ('_top','_total'))
        expected[k+'.share'] = format(D(100)*v[k+'_top']/v[k+'_total'], '.1f')+'%'
    need({r['element'] for r in rows if r['kind']=='text'} == set(expected), 'label set')
    for label, text in expected.items():
        need(by_id[label]['text'] == text, 'label '+label)


def claims(rows, values):
    verify_text(rows, values)
    marks = index(rows, 'element')
    result = []
    def add(code, labels, finding):
        refs = [marks[name] for name in labels.split()]
        def keys(column):
            return ' '.join(dict.fromkeys(word for r in refs for word in r[column].split()))
        result.append(dict(id=code, statement=finding, elements=labels,
                           groups=keys('groups'), reader_lines=keys('reader_lines'), sources=keys('sources')))
    v = values
    add('group', 'headline selection.1 selection.2',
        f"Within {v['population']} ranked organizations, the same {v['cut']} with the largest net USAID prime assistance obligations form both numerators.")
    for k, label in [('usa','net USAID prime assistance obligations'),('gates','listed Gates grant commitments')]:
        marks_here = ' '.join(k+'.'+suffix for suffix in ['label','dates','amounts','share','bar','track'])
        add(k, marks_here, f"{marks[k+'.dates']['text']}. The first {v['cut']} account for {marks[k+'.amounts']['text']} in {label} ({marks[k+'.share']['text']}).")
    add('sub', 'sub.1 sub.2 sub.3',
        f"{v['sub']} matched only as subrecipients. Their listed commitments enter the Gates total. Their prime obligations add $"+format(v['sub_prime'],'.0f')+'. The USAID total excludes subaward amounts.')
    add('scope', 'match excluded.1 excluded.2',
        f"The evidence supports at least {v['floor']} matches. Both sums exclude the {v['ifc']} because its government entry includes other funds.")
    add('limits', 'limit.1 limit.2', marks['limit.1']['text']+' '+marks['limit.2']['text'])
    add('records', 'kicker source', marks['source']['text'])
    need(set(m['element'] for m in rows if m['kind'] in {'bar','text','track'}) ==
         set(q for row in result for q in row['elements'].split()), 'claim coverage')
    return result
