from unittest import TestCase
from generate import generate
from pipeline import offline, reference
from contextlib import redirect_stdout
from io import StringIO

class FunnelTest(TestCase):
    def test_attribution(self):
        rows = []
        for i, delays in enumerate([[0, 60], [1800], [1801], [], [10], [10]], 1):
            search = dict(next(generate()), search_id=i, results_count=0 if i == 4 else 3,
                          event_id=i*10)
            rows.append(search)
            for j, delay in enumerate(delays, 1):
                rows.append(dict(search, event_id=i*10+j, event_name='product_viewed',
                                 ts=search['ts']+delay, results_count=None, product_id=j,
                                 query_text='', source='direct' if i == 5 else 'search',
                                 session_id=99 if i == 6 else search['session_id']))
        expected = [('2025-12-01', 6, 2, 33.3333)]
        self.assertEqual(reference(rows), expected)
        with redirect_stdout(StringIO()):
            self.assertEqual(offline(rows), expected)
