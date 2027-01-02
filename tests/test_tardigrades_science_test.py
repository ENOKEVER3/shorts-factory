"""Scientific test narration stays separate from the active MAKOKOGW bank."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TardigradeScienceTests(unittest.TestCase):
    def setUp(self):
        self.draft = json.loads((ROOT / 'procedural/science_tests/tardigrades_narration.json').read_text())
        bank = json.loads((ROOT / 'content/scripts_flagship.json').read_text())
        self.original = next(row['sentences'] for row in bank if row['id'] == 'e-036-tardigrades')

    def test_only_declared_lines_add_sourced_detail(self):
        lines = self.draft['sentences']
        self.assertEqual(len(lines), 9)
        self.assertEqual([i for i, (old, new) in enumerate(zip(self.original, lines)) if old != new], [0, 5, 7])
        for i in (0, 5):
            self.assertTrue(lines[i].startswith(self.original[i][:-1]))
        self.assertEqual(len(self.draft['additions']), 3)
        self.assertTrue(lines[7].endswith(self.original[7]))
        self.assertIn('far fewer recovered after unfiltered solar ultraviolet', lines[7])
        self.assertIn('https://www.cell.com/current-biology/fulltext/S0960-9822(08)00805-1',
                      self.draft['additions'][0]['sources'])

    def test_draft_retains_survival_and_reproduction_caveats(self):
        lines = self.draft['sentences']
        self.assertIn('some survived', lines[1])
        self.assertIn('not immortal', lines[6])
        self.assertIn('not evidence', lines[7])
        self.assertIn('reproduce normally', lines[7])