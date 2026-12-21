"""Read the one-agreement cut of the saved USAspending reports.

Renderer and checks share these accounting rules. No PDF tools, network or database.
"""
import csv
from datetime import date
from decimal import Decimal
import hashlib
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / 'record' / 'inputs'
PRIME = 'ASST_NON_72012118CA00001_072'
FAIN = '72012118CA00001'
INTERNAL = 83275635
SUB_ADDRESS = 'Sub-Recipient Location'
SUB_WORK = 'Sub-Award Primary Place of Performance'
CODE = 'location_country_code'
CENTS = Decimal('0.01')


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def frozen_write(path, data):
    """Creation is explicit. Identical reruns keep the existing file and timestamp."""
    if path.is_file():
        check(data == path.read_bytes(), f'different saved result at {path}')
    else:
        with path.open('xb') as out:
            out.write(data)


def tsv(header, rows):
    s = io.StringIO(newline='')
    writer = csv.writer(s, delimiter='\t', lineterminator='\n')
    writer.writerow(header)
    writer.writerows(rows)
    return s.getvalue().encode()


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode(), newline=''), delimiter='\t'))


def matches(report):
    hits = (report['prime_award_generated_internal_id'] == PRIME,
            report['Prime Award ID'] == FAIN,
            report['prime_award_internal_id'] == INTERNAL)
    check(not any(hits) or all(hits), 'partial award key match')
    return all(hits)


def amounts(prime, saved):
    check((prime['generated_unique_award_id'], prime['fain'], prime['id']) ==
          (PRIME, FAIN, INTERNAL), 'agreement key')
    check(prime['type'] == '05' and 'COOPERATIVE AGREEMENT' in prime['type_description']
          and prime['awarding_agency']['toptier_agency']['abbreviation'] == 'USAID',
          'instrument or agency')
    recipient = prime['recipient']
    loc = recipient['location']
    work = prime['place_of_performance']
    check(recipient['recipient_name'] == 'MISCELLANEOUS FOREIGN AWARDEES',
          'generic recipient field')
    check((loc['address_line1'], loc['city_name'], loc['state_code'], loc[CODE]) ==
          ('1275 FIRST ST NE', 'WASHINGTON', 'DC', 'USA'), 'recipient address')
    check((work['country_name'],work[CODE]) == ('UKRAINE','UKR'), 'prime performance')
    ids, total, days = set(), Decimal(0), []
    for row in saved:
        r = row['fields']
        key = r['Sub-Award ID']
        check(matches(r) and r['Prime Award Recipient UEI'] == recipient['recipient_uei'],
              'award link')
        check(r['Prime Recipient Name'] == 'MISCELLANEOUS FOREIGN CONTRACTORS'
              and r['Sub-Award Type'] == 'sub-grant', 'report type or prime field')
        check(key.strip() and key == r['internal_id'] and key not in ids,
              'blank, inconsistent or repeated subgrant ID')
        ids.add(key)
        check(r['Awarding Agency'] == prime['awarding_agency']['toptier_agency']['name'],
              'awarding agency')
        check(r[SUB_ADDRESS]['country_name'] is None and r[SUB_WORK]['country_name'] is None,
              'country-name field')
        check(r[SUB_ADDRESS][CODE] == 'UA', 'subrecipient country')
        check(r[SUB_WORK][CODE] == 'UA', 'subgrant performance country')
        value = Decimal(r['Sub-Award Amount'])
        check(value.is_finite() and value == value.quantize(CENTS), 'subgrant precision')
        total += value
        day = date.fromisoformat(r['Sub-Award Date'])
        check(row['page'].startswith(f'U3.FY{day.year+int(day.month>=10)}.'), 'subaward date and query year')
        days.append(day)
    check(ids and len(ids) == prime['subaward_count'], 'reported count reconciliation')
    check(Decimal(prime['total_subaward_amount']) == total, 'reported sum reconciliation')
    order = list(zip(days, [item['fields']['Sub-Award ID'] for item in saved]))
    check(order == sorted(order), 'date and ID order')
    return len(ids), total, days[0], days[-1]
