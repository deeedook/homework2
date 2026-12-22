import json
from urllib.request import Request, urlopen

with open('/tmp/view.json') as f:
    panels = json.load(f)['dashboard']['panels']
assert len(panels) == 7
for panel in panels:
    target = panel['targets'][0]
    target['rawSql'] = target['rawSql'].replace('${__from}', '1764547200000').replace('${__to}', '1767571200000')
    body = {'queries': [target], 'from': '1764547200000', 'to': '1767571200000'}
    request = Request('http://localhost:3000/api/ds/query', json.dumps(body).encode(),
                      {'Content-Type': 'application/json'})
    with urlopen(request, timeout=30) as response:
        result = json.load(response)['results']['A']
    assert not result.get('error'), result
    values = result['frames'][0]['data']['values'][0]
    assert len(values) == (1 if panel['type'] == 'stat' else 35)
    print(panel['id'], len(values))
