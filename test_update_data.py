import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from add_data import update_data as u

class ParserValidationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / '202601.html'
        self.path.write_text('<table></table>' * 6, encoding='utf-8')
        cities = list(u.CITY_CN_TO_EN)
        self.price = {c: 100.0 for c in cities}
        self.a = {c: ('', '', '') for c in cities[:35]}
        self.b = {c: ('', '', '') for c in cities[35:]}
    def parse(self, price1=None, a=None, b=None):
        prices = [self.price if price1 is None else price1, self.price]
        sizes = [self.a if a is None else a, self.b if b is None else b, self.a, self.b]
        with patch.object(u, 'parse_table_1_2', side_effect=prices), patch.object(u, 'parse_table_3_4_half', side_effect=sizes):
            return u.parse_html_file(str(self.path))
    def test_complete_city_tables(self):
        self.assertEqual(len(self.parse()), len(self.price))
    def test_missing_city_rejected(self):
        incomplete = self.price.copy()
        incomplete.pop(next(iter(incomplete)))
        with self.assertRaisesRegex(ValueError, 'cities differ'):
            self.parse(price1=incomplete)
    def test_invalid_primary_rejected(self):
        bad = self.price.copy()
        bad[next(iter(bad))] = ''
        with self.assertRaisesRegex(ValueError, 'invalid or missing'):
            self.parse(price1=bad)
    def test_overlapping_halves_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate city'):
            self.parse(a=self.a, b=self.a)
    def test_too_few_tables_rejected(self):
        self.path.write_text('<table></table>', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'expected at least 6'):
            u.parse_html_file(str(self.path))
    def test_duplicate_within_tables_rejected(self):
        price = u.BeautifulSoup('<table><tr></tr><tr></tr><tr><td>北京</td><td>100</td><td>100</td><td>北京</td><td>100</td><td>100</td></tr></table>', 'html.parser').table
        size_row = '<tr><td>北京</td>' + '<td>100</td>' * 6 + '</tr>'
        size = u.BeautifulSoup('<table>' + '<tr></tr>' * 3 + size_row * 2 + '</table>', 'html.parser').table
        for parser, table in ((u.parse_table_1_2, price), (u.parse_table_3_4_half, size)):
            with self.assertRaisesRegex(ValueError, 'duplicate city'):
                parser(table)
