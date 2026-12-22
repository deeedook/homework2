import random
from datetime import date
import json

START = date(2025, 12, 1)
TERMS = ['пылесос', 'куртка', 'велосипед', 'кресло', 'наушники']

def generate():
    rng = random.Random(29)
    sid = qid = eid = 0
    profiles = {}
    for d in range(35):
        weekend = d % 7 >= 5
        volume = int((360 + 5*d) * (1.24 if weekend else 1) * rng.uniform(.96, 1.04))
        for person in rng.sample(range(1, 1501 + 20*d), volume):
            if person not in profiles:
                profiles[person] = (rng.random() < .67, rng.uniform(-.16, .16),
                                    rng.choice([None, person, person]))
            mobile, intent, account = profiles[person]
            sid += 1
            hour = rng.choices([9, 13, 18, 21], [1, 2, 3, 4])[0]
            t = (START - date(1970, 1, 1)).days*86400 + d*86400 + hour*3600 + rng.randrange(3600)
            for _ in range(rng.choice([1, 1, 2, 2, 3])):
                qid += 1
                cat = rng.randint(1, 5)
                problem = mobile and 14 <= d < 21
                hits = 0 if rng.random() < (.25 if problem else .065) else rng.randint(2, 90)
                common = dict(visitor_id=person, session_id=sid, user_id=account,
                              device='mobile' if mobile else 'desktop', search_id=qid, category_id=cat)
                eid += 1
                yield dict(**common, event_id=eid, ts=t, event_name='search_performed',
                           query_text=TERMS[cat-1], results_count=hits, product_id=None, source='input')
                chance = .59 + intent - .06*mobile + .04*weekend - .12*problem + .05*(d >= 28)
                if hits and rng.random() < chance:
                    for item in rng.sample(range(hits), rng.choice([1, 1, 1, 2])):
                        t += rng.randint(4, 110)
                        eid += 1
                        yield dict(**common, event_id=eid, ts=t, event_name='product_viewed',
                                   query_text='', results_count=None, product_id=cat*1000+item, source='search')
                t += rng.randint(15, 120)

if __name__ == '__main__':
    for row in generate():
        print(json.dumps(row))
