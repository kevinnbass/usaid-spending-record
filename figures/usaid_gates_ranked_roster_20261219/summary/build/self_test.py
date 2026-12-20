"""Check known faults on changed in-memory copies, retaining the source files."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from amounts import ROOT, US, RANK, calculate, index, inputs, need, read
from check import geometry
from statements import verify_text

FAULTS = [
    'Drop the ranked World Bank by using in_totals.',
    'Include the International Finance Corporation in the ranking.',
    'Give the top two organizations the same rank.',
    'Swap the top two USAID amounts.',
    'Substitute the longer fiscal window in the first USAID amount.',
    'Change the first organization’s Gates commitment.',
    'Use a grantee group twice.',
    'Change the order of the three-column grant calculation.',
    'Add an extra field to the grant calculation.',
    'Change a grant count in the three-column calculation.',
    'Remove one subrecipient reference.',
    'Use a page position beyond the saved results.',
    'Assign prime obligations to an organization matched only through a subaward.',
    'Change the Gates period.',
    'Change the USAID period.',
    'Swap the percentage printed for USAID.',
    'Change the displayed Gates total.',
    'Shorten one bar by one pixel.',
    'Change the common scale.',
    'Place the source line beyond the image edge.',
    'Let a heading overlap the source.',
    'Remove a reader-line reference.',
    'Give a bar the wrong denominator.',
    'Omit the subaward exclusion.',
    'Change the minimum number of matches.',
    'Replace the limit on payments.',
    'Change the grant list date.',
    'Delete a mark.'
]


def run(rows):
    data = inputs()
    v, orgs, totals, notes = calculate(data)
    received = []
    def catch(tag, action):
        try:
            action()
        except ValueError as error:
            if str(error) != tag:
                raise
            received.append(tag)
        else:
            raise AssertionError('accepted '+tag)

    def test(table, edit, tag):
        changed = {**data, table:[r.copy() for r in data[table]]}
        edit(changed[table])
        catch(tag, lambda: calculate(changed))

    def change(label, tag, **altered):
        modified = [r.copy() for r in rows]
        index(modified, 'element')[label].update(altered)
        def check():
            geometry(modified, v, totals, notes)
            verify_text(modified, v)
        catch(tag, check)

    org = 'matched_organisations'
    side = 'GATES_SIDE_checked'
    parameters = 'parameters'
    original = data[org]
    def setfield(key, field, value):
        def edit(rows):
            index(rows, 'row_id')[key][field] = value
        return edit
    first = original[0]
    bank = first['row_id']
    test(org, setfield(bank, RANK, ''), 'IFC exclusion')
    test(org, setfield('R0021', RANK, str(len(orgs))), 'IFC exclusion')
    test(org, setfield(bank, RANK, '2'), 'numeric ranks')
    def swap(items):
        items[0][US], items[1][US] = items[1][US], items[0][US]
    test(org, swap, 'USAID ranking')
    test(org, setfield(bank, US, first['usaid_prime_obligations_fy2001_2026_usd']), 'reader amount usa')
    test(org, setfield(bank, 'gates_committed_usd', '1'), 'grant sum '+bank)
    test(org, setfield(bank, 'gates_ids', first['gates_ids']+' '+first['gates_ids']), 'grantee groups used once')
    test(side, lambda r:r.reverse(), 'same organizations')
    test(side, lambda r:r[0].update(extra='field'), 'grant columns')
    test(side, lambda r:r[0].update(n_grants='0'), 'three-column amount '+bank)
    test('SUBRECIPIENTS', lambda r:r.pop(), 'subrecipient evidence')
    test('SUBRECIPIENTS', lambda r:r[0].update(result_position='99999'), 'page reference')
    # A negative cent at the last zero preserves sort order and tests the actual subgroup rule.
    last_zero = next(r for r in reversed(orgs) if r['subrecipient_only'])
    test(org, setfield(last_zero['row_id'], US, '-0.01'), 'subrecipient amount '+last_zero['row_id'])
    test(parameters, lambda r:index(r, 'id')['DATES:Gates'].update(value='2001–2026'), 'dates N7')
    test(parameters, lambda r:index(r, 'id')['DATES:USAID'].update(value='FY2001–2026'), 'dates N5')
    marks = index(rows, 'element')
    change('usa.share', 'percentage usa', text=marks['gates.share']['text'])
    change('gates.amounts', 'dollars gates', text=marks['usa.amounts']['text'])
    change('gates.bar', 'length gates', right=int(marks['gates.bar']['right'])-1)
    change('gates.track', 'scale gates', right=int(marks['gates.track']['right'])-1)
    change('source', 'canvas source', bottom=9999)
    change('headline', 'collision headline source',
           top=marks['source']['top'], bottom=marks['source']['bottom'])
    change('match', 'note references match', reader_lines='')
    change('usa.bar', 'denominator usa', groups='top all')
    change('sub.3', 'label sub.3', text='The total includes subaward amounts.')
    change('match', 'label match', text=marks['match']['text'].replace(str(v['floor']), str(v['population'])))
    change('limit.1', 'label limit.1', text='Both totals show payments.')
    change('source', 'label source', text=marks['source']['text'].replace(v['edition'], 'January'))
    catch('mark count', lambda: geometry(rows[:-1], v, totals, notes))
    need(len(received) == len(FAULTS), 'test coverage')
    print('Deliberate faults detected', len(received))


def listing():
    return '\n'.join('- '+s for s in FAULTS)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    if args.list:
        print(listing())
    else:
        run(read(ROOT/'elements.tsv'))
