"""python3 -IB build/ask_site.py   asks USAspending.gov for the grant and for its entry 0003, today. Needs the network, nothing else."""
import json, urllib.request
A, key = 'https://api.usaspending.gov/api/v2/', 'ASST_NON_AID620A001000007_072'
def ask(path, body=None):
    r = urllib.request.Request(A + path, json.dumps(body).encode() if body else None, {'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(r, timeout=60))
total = ask('awards/' + key + '/')['total_obligation']
entry = [t for t in ask('transactions/', {'award_id': key, 'page': 1, 'limit': 100, 'sort': 'action_date', 'order': 'asc'})['results'] if t['modification_number'] == '0003'][0]
print('the grant: ${:,.2f}'.format(total)); print('entry 0003 of {}: ${:,.2f}'.format(entry['action_date'], entry['federal_action_obligation'])); print(entry['description'])
print('still there' if entry['federal_action_obligation'] == 1879648378 else 'it has changed')
