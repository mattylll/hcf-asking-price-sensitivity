import copy
import json
import unittest
from analyse import SOURCE, analyse, describe


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(SOURCE.read_bytes())

    def test_frozen_source_and_threshold_results(self):
        result = analyse(self.data)
        self.assertEqual([(r['models'], r['listings'], r['median_premium_pct']) for r in result['scenarios'][:3]], [(9, 21, 32.1), (5, 17, 20.8), (4, 15, 18.1)])

    def test_rows_are_not_weighted_by_listing_count(self):
        rows = [{'listings': 1, 'median_vs_list_pct': 0, 'marque': 'A', 'model': 'A'}, {'listings': 100, 'median_vs_list_pct': 20, 'marque': 'B', 'model': 'B'}]
        self.assertEqual(describe('test', rows)['median_premium_pct'], 10)

    def test_empty_selection_has_no_median(self):
        self.assertIsNone(describe('empty', [])['median_premium_pct'])

    def test_duplicate_rows_rejected(self):
        self.data['rows'].append(copy.deepcopy(self.data['rows'][0]))
        with self.assertRaises(ValueError):
            analyse(self.data)

    def test_changed_premium_rejected(self):
        self.data['rows'][0]['median_vs_list_pct'] = 100
        with self.assertRaises(ValueError):
            analyse(self.data)

    def test_changed_headline_rejected(self):
        self.data['summary']['models_in_headline'] = 10
        with self.assertRaises(ValueError):
            analyse(self.data)

    def test_unknown_flag_rejected(self):
        self.data['rows'][0]['in_headline_figures'] = 'maybe'
        with self.assertRaises(ValueError):
            analyse(self.data)


if __name__ == '__main__':
    unittest.main()
