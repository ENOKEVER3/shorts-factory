"""The owner's revised upcoming stories replace stale ready copies in the root only."""
import copy
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from src import content, queue, visuals, photo_plan, main
from src.util import ROOT

CFG = json.loads((ROOT / 'config.json').read_text())
BANK = json.loads((ROOT / 'content/scripts_flagship.json').read_text())
REVISED = [s for s in BANK if str(s.get('editorial_revision', '')).startswith('mak-motion-hooks-')]

class RevisionTests(unittest.TestCase):
    def test_old_render_is_not_selected_and_current_render_is(self):
        script = REVISED[0]
        old = {'script_id': script['id'], 'script': {**script, 'sentences': ['Old narration']},
               'created_at': datetime.now(timezone.utc).isoformat()}
        cfg = {**CFG, 'priority_script_ids': [script['id']]}
        with patch.object(queue, 'ready_file', return_value=Path(__file__)):
            self.assertIsNone(queue.select_ready({'items': [old]}, cfg, set()))
            self.assertTrue(queue.needs_more({'items': [old]}, cfg, set()))
            self.assertEqual(queue.prune({'items': [old]}, set(), cfg, datetime.now(timezone.utc))['items'], [])
            current = {**old, 'script': copy.deepcopy(script)}
            self.assertEqual(queue.select_ready({'items': [current]}, cfg, set()), current)

    def test_changed_visual_plan_also_requires_repreparation(self):
        script = REVISED[0]
        changed = copy.deepcopy(script)
        changed['photos'][0]['query'] = 'wrong older visual'
        self.assertFalse(queue.current_revision({'script_id': script['id'], 'script': changed}, CFG))

    def test_production_normalized_photos_still_match_authored_revision(self):
        script = copy.deepcopy(next(s for s in REVISED if s['id'] == 'e-015-earth-stopped-spinning'))
        with tempfile.TemporaryDirectory() as tmp, patch.object(main, 'OUT', Path(tmp)), \
             patch.object(main.tts, 'synthesize', side_effect=RuntimeError('stop before voice')), \
             patch.object(main.visuals, 'illustrate', return_value=[]):
            with self.assertRaisesRegex(RuntimeError, 'stop before voice'):
                main.produce(script, 0, CFG)
        self.assertNotEqual(script['photos'], script['_authored_photos'])
        self.assertTrue(queue.current_revision({'script_id': script['id'], 'script': script}, CFG))
        script['_authored_photos'][0]['query'] = 'different authored subject'
        self.assertFalse(queue.current_revision({'script_id': script['id'], 'script': script}, CFG))

    def test_other_profile_queues_and_unrevised_stories_are_unchanged(self):
        old = {'script_id': REVISED[0]['id'], 'script': {}}
        with patch.object(content, 'PROFILE', 'uriel'):
            self.assertTrue(queue.current_revision(old, CFG))
        self.assertTrue(queue.current_revision(old, {'channel_name': 'Uriel.'}))
        self.assertTrue(queue.current_revision({'script_id': 'e-001-ten-billion-people'}, CFG))
        self.assertTrue(queue.current_revision({'script_id': 'c-026-recorded-voice'}, CFG))

    def test_missing_revised_scene_cannot_borrow_unrelated_neighbour(self):
        script = {'id': 'revision-test', 'title': 'T', 'sentences': ['A wave.', 'A forest.'],
                  'require_matched_scenes': True,
                  'photos': [{'source': 'stock', 'query': 'ocean wave'}, {'source': 'stock', 'query': 'forest'}]}
        with tempfile.TemporaryDirectory() as tmp, patch.object(visuals, '_pregenerated', return_value=None), \
             patch.object(visuals, 'find_photo', side_effect=lambda photo, dst, used: 'matched' if photo['query'] == 'ocean wave' else None), \
             patch.object(visuals.quality, 'check_image', return_value=(True, 'ok')):
            with self.assertRaisesRegex(RuntimeError, 'MAKOKOGW scenes 2'):
                visuals.illustrate(script, Path(tmp), 0, {**CFG, 'stock_video': {}})

    def test_sixteen_stories_keep_complete_fact_and_timing_contracts(self):
        self.assertEqual(len(REVISED), 16)
        for s in REVISED:
            with self.subTest(story=s['id']):
                self.assertTrue(content._valid(s))
                self.assertTrue(s['sentences'][-1].endswith('?'))
                self.assertTrue(s['require_matched_scenes'])
                self.assertEqual(s['duration_target_range_seconds'], [50, 55])
                self.assertEqual(len(s['sentences']), len(s['photos']))
                self.assertEqual([i for b in s['story_beats'] for i in b['sentence_indices']], list(range(len(s['sentences']))))
                self.assertTrue(s['fact_sources'])
                # e-018 at 148 words measured 57.5 s + 0.8 s tail and was refused by the 58 s complete-story gate.
                self.assertLessEqual(len(' '.join(s['sentences']).split()), 140)

if __name__ == '__main__':
    unittest.main()
