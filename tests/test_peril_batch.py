"""100 bodily-limits scripts for MAKOKOGW and 100 manhunt/forensics scripts for Uriel stay isolated and postable."""
import json
import unittest
from pathlib import Path

from src import content
from tests.test_profiles import probe

ROOT = Path(__file__).resolve().parents[1]
PERIL = json.loads((ROOT / 'content' / 'scripts_peril.json').read_text())
URIEL = json.loads((ROOT / 'channels' / 'uriel' / 'scripts.json').read_text())
URIEL_NEW = {f'u-{n:03d}' for n in range(30, 130)}


class PerilBatchTest(unittest.TestCase):
    def test_makokogw_gets_100_valid_four_beat_scripts(self):
        self.assertEqual(len(PERIL), 100)
        self.assertEqual(len({s['id'] for s in PERIL}), 100)
        cfg = json.loads((ROOT / 'config.json').read_text())
        for s in PERIL:
            with self.subTest(s['id']):
                self.assertTrue(content._valid(s))
                self.assertEqual(s['narrative_style'], 'cause_effect_4beat')
                self.assertIn(s['theme'], cfg['themes'])
                self.assertLessEqual(len(s['sentences'][0].split()), 20)
                self.assertEqual(len(s['photos']), len(s['sentences']))

    def test_all_peril_scripts_reach_makokogw_queue_only(self):
        ids = {s['id'] for s in PERIL}
        self.assertEqual(set(probe('')['ids']) & ids, ids)
        self.assertEqual(set(probe('uriel')['ids']) & ids, set())

    def test_no_title_repeats_an_existing_makokogw_title(self):
        titles = [s['title'].lower() for s in content.all_scripts()]
        self.assertEqual(len(titles), len(set(titles)))

    def test_uriel_gets_100_new_valid_stories_only_on_uriel(self):
        new = [s for s in URIEL if s['id'] in URIEL_NEW]
        self.assertEqual(len(new), 100)
        self.assertEqual(len({s['id'] for s in URIEL}), len(URIEL))
        self.assertEqual(len({s['title'].lower() for s in URIEL}), len(URIEL))
        for s in new:
            with self.subTest(s['id']):
                self.assertTrue(content._valid(s))
                self.assertIn(s['theme'], {'con-artist', 'escape', 'case-mystery'})
        self.assertEqual(set(probe('uriel')['ids']) & URIEL_NEW, URIEL_NEW)
        self.assertEqual(set(probe('')['ids']) & URIEL_NEW, set())


if __name__ == '__main__':
    unittest.main()
