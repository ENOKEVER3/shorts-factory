"""Everyday survival stories: owner-ordered ahead of the Earth batch, complete, and MAKOKOGW-only."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import content, main, metadata, plan
from tests.test_profiles import probe

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'config.json').read_text())
ROWS = json.loads((ROOT / 'content' / 'scripts_survival.json').read_text())
IDS = [s['id'] for s in ROWS]


class SurvivalBatchTest(unittest.TestCase):
    def test_twenty_road_stories_are_complete_and_in_the_target_length(self):
        self.assertEqual(len(ROWS), 20)
        self.assertEqual(len(set(IDS)), 20)
        for s in ROWS:
            with self.subTest(s['id']):
                self.assertTrue(content._valid(s))
                self.assertTrue(content.curiosity_locked(CFG, s))
                self.assertEqual(s['theme'], 'curiosity')
                self.assertEqual(s['editorial_batch'], 'everyday-survival')
                self.assertEqual(s['duration_target_range_seconds'], [50, 55])
                self.assertTrue(140 <= len(' '.join(s['sentences']).split()) <= 160)  # first render: 138 words measured 47.6s
                self.assertLessEqual(len(s['sentences'][0].split()), 20)
                self.assertEqual(len(s['photos']), len(s['sentences']))
                self.assertEqual(len(s['visuals']), len(s['sentences']))
                self.assertTrue(all(p['source'] == 'stock' and p['query'].strip() for p in s['photos']))
                self.assertEqual([i for b in s['story_beats'] for i in b['sentence_indices']], list(range(len(s['sentences']))))
                self.assertTrue(s['fact_sources'][0]['url'].startswith('https://'))

    def test_road_stories_post_back_to_back_before_the_earth_batch(self):
        self.assertEqual(CFG['priority_script_ids'][:20], IDS)
        self.assertEqual(IDS[0], 'sv-001-sinking-car-door')
        used = set()
        for expected in IDS:
            self.assertEqual(content.next_script(used, CFG, 'curiosity')['id'], expected)
            used.add(expected)
        self.assertTrue(content.next_script(used, CFG)['id'].startswith('e-'))

    def test_old_plan_cannot_precede_the_first_survival_story(self):
        self.assertEqual(plan.next_script({'items': [{'script_id': 'e-004-trauma-no-pain'}]}, CFG, set())['id'], IDS[0])

    def test_posted_survival_stories_are_never_repeated(self):
        self.assertFalse(set(content.priority_ids(CFG, set(IDS))) & set(IDS))

    def test_titles_do_not_repeat_existing_stories(self):
        titles = [s['title'].lower() for s in content.all_scripts()]
        self.assertEqual(len(titles), len(set(titles)))

    def test_survival_stories_never_reach_uriel(self):
        self.assertEqual(set(probe('')['ids']) & set(IDS), set(IDS))
        self.assertEqual(set(probe('uriel')['ids']) & set(IDS), set())

    def test_safety_ending_is_never_cut_off(self):
        s = {'id': IDS[0], 'title': 'A survival story', 'sentences': ['Complete ending'], 'editorial_batch': 'everyday-survival'}
        with tempfile.TemporaryDirectory() as d, patch.object(main, 'OUT', Path(d)), \
                patch.object(main.tts, 'synthesize', return_value=(Path(d) / 'voice.wav', [(0, 59, 'Complete ending')], 'fixture')), \
                patch.object(main.render, 'render') as renderer:
            with self.assertRaisesRegex(ValueError, 'never cut off'):
                main.produce(s, 0, {**CFG, 'illustrations': False, 'real_images_only': False})
            renderer.assert_not_called()

    def test_hashtags_are_survival_tags_not_crime_or_tech(self):
        for s in ROWS:
            with self.subTest(s['id']), patch.object(metadata.trends, 'matches', return_value=[]):
                self.assertEqual(metadata.hashtags(s), ['#SurvivalTips', '#SafetyTips', '#ScienceFacts', '#Shorts', '#MAKOKOGW'])

    def test_studio_mirror_carries_the_new_rows(self):
        p = ROOT.parent / 'src/content/shorts-scripts.json'
        if not p.exists():
            self.skipTest('Studio mirror only exists in web checkout')
        mirror = {s['id']: s for s in json.loads(p.read_text())}
        for s in ROWS:
            self.assertEqual(mirror[s['id']], s)


if __name__ == '__main__':
    unittest.main()
