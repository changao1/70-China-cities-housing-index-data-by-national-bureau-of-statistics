import unittest
import pandas as pd
from compute_stats import compute_city_stats

class ComputeCityStatsTests(unittest.TestCase):
    def stats(self, values, months=None):
        if months is None:
            months = list(range(1, len(values) + 1))
        df = pd.DataFrame({'city': ['A'] * len(values), 'year': [2011] * len(values), 'month': months, 'index': values})
        return compute_city_stats(df, 'index')['A']
    def test_decline_from_baseline(self):
        result = self.stats([90, 90])
        self.assertEqual(result['peak_date'], '2010-12')
        self.assertEqual(result['peak'], 100.0)
        self.assertEqual(result['current'], 81.0)
        self.assertEqual(result['drop_pct'], -19.0)
        self.assertEqual(result['peak_growth_pct'], 0.0)
    def test_peak_after_rise_and_sorting(self):
         result = self.stats([90, 110], [2, 1])
         self.assertEqual(result['peak_date'], '2011-01')
         self.assertEqual(result['peak'], 110.0)
         self.assertEqual(result['current'], 99.0)
         self.assertEqual(result['drop_pct'], -10.0)
    def test_rejects_missing_invalid_and_gaps(self):
        for values, months in [([None], [1]), ([0], [1]), ([float('inf')], [1]), ([100, 100], [1, 3]), ([100, 100], [1, 1])]:
            with self.assertRaises(ValueError):
                self.stats(values, months)
