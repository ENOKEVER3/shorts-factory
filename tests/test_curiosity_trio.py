"""The approved trio must be selectable, mirrored, and preserve the replacement slot."""
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

from src import content, plan

ROOT = Path(__file__).resolve().parents[1]
IDS = ('v2-005-rusty-nail-tetanus-myth', 'n-009-why-space-burps-can-be-wet',
       'n-010-submarine-hatch-at-1000-feet')
OLD = 'v2-005-what-is-machine-learning-the-60-second-v'


class CuriosityTrioTest(unittest.TestCase):
    def setUp(self):
        self.bank = {s['id']: s for filename in ['scripts_next.json', 'scripts_v2.json']
                     for s in json.loads((ROOT / 'content' / filename).read_text())}
        mirror_path = ROOT.parent / 'src/content/shorts-scripts.json'
        self.mirror = ({s['id']: s for s in json.loads(mirror_path.read_text())}
                       if mirror_path.exists() else None)

    def check_script(self, sid, theme):
        s = self.bank[sid]
        self.assertTrue(content._valid(s))
        self.assertEqual(s['theme'], theme)
        if self.mirror is not None:
            self.assertEqual(self.mirror[sid], s)
        self.assertEqual([b['beat'] for b in s['story_beats']],
                         ['hook', 'problem', 'mechanism', 'payoff'])
        self.assertEqual([i for b in s['story_beats'] for i in b['sentence_indices']],
                         list(range(len(s['sentences']))))
        self.assertEqual(len(s['photos']), len(s['sentences']))
        self.assertTrue(all(p['source'] in {'stock', 'nasa'} for p in s['photos']))
        self.assertGreaterEqual(len(s['fact_sources']), 2)

    def test_tetanus_replaces_machine_learning(self):
        self.check_script(IDS[0], 'biology')
        self.assertNotIn(OLD, self.bank)
        if self.mirror is not None:
            self.assertNotIn(OLD, self.mirror)

    def test_space_burp_is_in_priority_bank(self):
        self.check_script(IDS[1], 'space')

    def test_submarine_is_in_priority_bank(self):
        self.check_script(IDS[2], 'curiosity')

    def test_replacement_is_planned_without_changing_posting_slots(self):
        cfg = json.loads((ROOT / 'config.json').read_text())
        cfg['rotation_seed'] = 7
        cfg['priority_script_ids'] = []  # Exercise legacy plan behavior when no owner batch overrides it.
        slots = [dict(slot) for slot in cfg['slots_utc']]
        previous = {'items': [{'script_id': OLD}, {'script_id': IDS[0]}]}
        rows = plan.build(cfg, [], [], datetime(2026, 12, 26, 12, tzinfo=timezone.utc), previous)['items']
        row = next(r for r in rows if r['script_id'] == IDS[0])
        self.assertEqual((row['date'], row['status']), ('2026-12-26', 'planned'))
        self.assertEqual((row['slot'], row['hour_utc']),
                         (slots[0]['name'], slots[0]['start_hour']))
        self.assertEqual(cfg['slots_utc'], slots)
        self.assertFalse(any(r['script_id'] == OLD for r in rows))


if __name__ == '__main__':
    unittest.main()