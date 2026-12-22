import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from generate import generate

def sql(name):
    return Path('sql', name + '.sql').read_text(encoding='utf8').strip()

def reference(rows):
    searches, converted = {}, set()
    for r in rows:
        key = (r['visitor_id'], r['session_id'], r['search_id'])
        if r['event_name'] == 'search_performed':
            assert key not in searches
            searches[key] = r
        elif r['source'] == 'search' and key in searches:
            origin = searches[key]
            if origin['results_count'] and 0 <= r['ts'] - origin['ts'] <= 1800:
                converted.add(key)
    daily = Counter()
    opened = Counter()
    for k, r in searches.items():
        day = datetime.fromtimestamp(r['ts'], timezone.utc).date().isoformat()
        daily[day] += 1
        opened[day] += int(k in converted)
    return [(day, n, opened[day], round(100*opened[day]/n, 4))
            for day, n in sorted(daily.items())]

def offline(rows):
    db = sqlite3.connect(':memory:')
    db.create_function('toDateTime', 2, lambda x, tz: x)
    db.create_function('toDate', 1, lambda x: datetime.fromtimestamp(x, timezone.utc).date().isoformat())
    db.execute('CREATE TABLE events (' + ','.join(rows[0]) + ')')
    db.executemany('INSERT INTO events VALUES (' + ','.join('?'*len(rows[0])) + ')',
                   (tuple(r.values()) for r in rows))
    db.execute(sql('searches').replace('countIf(', 'sum('))
    db.execute(sql('funnel'))
    for i in range(5):
        lo = 1764547200 + 604800*i
        for segment in ['1', "device='mobile'", "device='desktop'"]:
            print(i+1, segment, db.execute("""
                SELECT count(*),sum(success),round(100.0*avg(success),2),
                       round(100.0*avg(hits=0),2),round(100.0*sum(success)/sum(hits>0),2)
                FROM funnel WHERE started>=? AND started<? AND """ + segment, (lo, lo+604800)).fetchone())
    return db.execute(sql('daily')).fetchall()

def ch(query, data=b''):
    req = Request('http://clickhouse:8123/', query.encode()+b'\n'+data,
                  {'X-ClickHouse-User': 'loader', 'X-ClickHouse-Key': 'local_demo'})
    with urlopen(req, timeout=90) as result:
        return result.read().decode().splitlines()

def load(rows):
    ch(sql('schema'))
    for name in ['funnel', 'searches']:
        ch('DROP VIEW IF EXISTS ' + name)
    ch('TRUNCATE TABLE events')
    ch('INSERT INTO events FORMAT JSONEachRow', b'\n'.join(json.dumps(r).encode() for r in rows))
    for name in ['searches', 'funnel']:
        ch(sql(name))
    ch("CREATE USER IF NOT EXISTS viewer IDENTIFIED BY 'demo_view'")
    ch("GRANT SELECT ON default.* TO viewer")
    assert int(ch('SELECT count() FROM events')[0]) == len(rows)
    for result in ch(sql('checks')):
        print(result)
        assert int(result.split()[1]) == 0
    return [(day, int(n), int(k), float(p)) for day, n, k, p in
            (line.split() for line in ch(sql('daily')))]

if __name__ == '__main__':
    rows = list(generate())
    assert len({r['event_id'] for r in rows}) == len(rows)
    actual = offline(rows) if '--offline' in sys.argv else load(rows)
    expected = reference(rows)
    assert len(actual) == 35 and actual == expected, (actual, expected)
    print('OK:', len(rows), 'events,', sum(r[1] for r in actual), 'searches,',
          sum(r[2] for r in actual), 'converted, 35 days verified')
