"""Check the as-published data and exercise the comparison rules on isolated examples."""
import unittest
from quarterly_record import compare, snapshot, render_record


class ComparisonChecks(unittest.TestCase):
    def setUp(self):
        self.a = dict(metric='example', population='example group', definition='v1', unit='percent',
                      selection='last month', status='endpoint', start='2026-12', end='2026-12',
                      published='2027-01-15', retrieved='', evidence_through='2027-07-30', value='0')
        self.b = dict(self.a, start='2027-03', end='2027-03', published='2027-04-01', value='0.1')

    def test_quarter_assignment(self):
        rows = compare([self.b, self.a])
        self.assertEqual(rows[1]['previous_quarter'],'2026-Q4')
        self.assertEqual(rows[1]['change_points'],'0.1')

    def test_no_splice(self):
        for k in ('definition','population','selection','unit'):
            next_row = dict(self.b, **{k:'percent year on year' if k=='unit' else 'revised'})
            r = compare([self.a, next_row])[1]
            self.assertEqual(r['comparison'],'Series break')
            self.assertEqual(r['change_points'],'')

    def test_missing(self):
        for row in (dict(self.b,status='interim'),dict(self.b,start='2027-06',end='2027-06',published='2027-07-05')):
            self.assertEqual(compare([self.a,row])[1]['change_points'],'')

    def test_refuse_duplicates_or_future_data(self):
        with self.assertRaises(ValueError):
            compare([self.a,self.a.copy()])
        with self.assertRaises(AssertionError):
            compare([dict(self.a,published='2029-01-01')])

    def test_snapshot(self):
        rows = snapshot()
        self.assertEqual(len(rows),23)
        self.assertTrue(all(r['change_points']=='' for r in rows if r['quarter']=='2026-Q4'))
        self.assertEqual({r['metric']:r['change_points'] for r in rows if r['quarter']=='2026-Q3'
                          and r['status']=='endpoint'},
                         dict(employer_use='2.1',frequent_use='2',payroll_high='0.6',payroll_low='0.2'))
        self.assertIn('id="quarterly-record"',render_record())


if __name__ == '__main__':
    unittest.main()
