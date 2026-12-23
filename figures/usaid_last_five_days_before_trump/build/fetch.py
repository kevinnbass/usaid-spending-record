"""python3 -IB build/fetch.py 2025   asks USAspending.gov again for USAID's actions of January 15 to 19 of that year and adds them up by day. Needs the network, nothing else."""
import json, sys, urllib.request
from decimal import Decimal as D
year = int(sys.argv[1]); url = 'https://api.usaspending.gov/api/v2/search/spending_by_transaction/'; day, n = {}, 0
for codes in (['A', 'B', 'C', 'D'], ['02', '03', '04', '05'], ['06', '07', '08', '09', '10', '11']):
    page = 1
    while True:
        ask = {'filters': {'agencies': [{'type': 'awarding', 'tier': 'toptier', 'name': 'Agency for International Development'}],
                           'time_period': [{'start_date': f'{year}-01-15', 'end_date': f'{year}-01-19'}], 'award_type_codes': codes},
               'fields': ['Award ID', 'Action Date', 'Transaction Amount', 'Mod'], 'page': page, 'limit': 100, 'sort': 'Transaction Amount', 'order': 'desc'}
        r = urllib.request.Request(url, json.dumps(ask).encode(), {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
        got = json.loads(urllib.request.urlopen(r, timeout=60).read(), parse_float=D)
        for t in got['results']: day[t['Action Date']] = day.get(t['Action Date'], D(0)) + D(str(t['Transaction Amount'] or 0)); n += 1
        if not got['page_metadata']['hasNext']: break
        page += 1
for d in sorted(day): print(d, '{:,.2f}'.format(day[d]))
print(year, n, 'actions', '{:,.2f}'.format(sum(day.values())))
