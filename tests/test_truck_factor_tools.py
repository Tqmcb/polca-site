import json
import re
import subprocess
import unittest
from decimal import Decimal, ROUND_HALF_UP
from lxml import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TruckFactorInToolsTest(unittest.TestCase):
    def test_calculators_use_catalog_truck_factor(self):
        catalog = json.loads((ROOT / 'data/portal-catalog.json').read_text(encoding='utf-8'))
        value = str(next(r['value'] for r in catalog['datasets'] if r['id'] == 'POLCA-TRUCK-40T-DEFAULT-2026'))
        for path in ('js/kalkulator-kruszywa.js', 'js/kalkulator-mma.js'):
            factor = re.search(r'var EF_TRANSPORT = ([\d.]+);', (ROOT / path).read_text(encoding='utf-8')).group(1)
            self.assertEqual(factor, value, path)
        for path, select in (('kalkulator-kruszywa.html', 'aggSimpleEf'), ('transport-a4.html', 'transMode')):
            page = (ROOT / path).read_text(encoding='utf-8')
            options = re.search(rf'<select id="{select}".*?</select>', page, re.S).group(0)
            self.assertIn(f'value="{value}"', options, path)

    def test_static_transport_results_reflect_selected_defaults(self):
        page = html.fromstring((ROOT / 'transport-a4.html').read_text())
        distance, mass, factor, empty_return = (
            Decimal(page.get_element_by_id(name).value)
            for name in ('transDistance', 'transMass', 'transMode', 'transReturn')
        )
        per_tkm = factor * empty_return
        per_ton = per_tkm * distance
        for field, value, precision in [
            ('transResult', per_ton * mass, '0.1'),
            ('transPerTon', per_ton, '0.01'),
            ('transPerTkm', per_tkm, '0.001'),
        ]:
            with self.subTest(field=field):
                shown = page.get_element_by_id(field).text.replace(',', '.')
                self.assertEqual(Decimal(shown), value.quantize(Decimal(precision), rounding=ROUND_HALF_UP))

    def test_zero_transport_denominators(self):
        for distance, mass, expected in [
            ('100', '0', ['0', 'Nie dotyczy', 'Nie dotyczy']),
            ('0', '24', ['0', '0', 'Nie dotyczy']),
            ('0', '0', ['0', 'Nie dotyczy', 'Nie dotyczy']),
        ]:
            with self.subTest(distance=distance, mass=mass):
                shown = subprocess.check_output(
                    ['node', ROOT / 'scripts/transport-example.cjs', distance, mass, '0.0843', '1.5']
                )
                self.assertEqual(json.loads(shown), expected)

    def test_transport_choices_match_page_options(self):
        page = (ROOT / 'transport-a4.html').read_text(encoding='utf-8')
        options = re.findall(r'<option value="([\d.]+)"', re.search(r'<select id="transMode".*?</select>', page, re.S).group(0))
        script = (ROOT / 'js/narzedzia.js').read_text(encoding='utf-8')
        allowed = re.findall(r"'([\d.]+)'", re.search(r"choice\('transMode', \[(.*?)\]", script).group(1))
        self.assertEqual(options, allowed)


if __name__ == '__main__':
    unittest.main()
