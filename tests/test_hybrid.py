import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from src import content, explainer_3d, metadata

BANK = Path(__file__).resolve().parents[1] / 'content' / 'scripts_next.json'


class HybridTest(unittest.TestCase):
    def test_nasa_photo_is_default_even_for_eligible_cutaway(self):
        script = {'sentences': ['The heat shield protects the rover.'], 'photos': [{'source': 'nasa'}]}
        plan = explainer_3d.scene_plan(script, {'channel_name': 'MAKOKOGW', 'real_images_only': True})
        self.assertEqual(plan[0]['default'], 'nasa_photo')
        self.assertEqual(plan[0]['candidate'], 'mars_entry')
        self.assertEqual(plan[0]['status'], 'review_required')

    def test_ordinary_mars_scenery_stays_photographic(self):
        plan = explainer_3d.scene_plan({'sentences': ['Mars has dusty terrain.']},
                                     {'channel_name': 'MAKOKOGW', 'real_images_only': True})
        self.assertIsNone(plan[0]['candidate'])

    def test_other_channels_never_get_new_cgi(self):
        for name in ['Uriel', 'Pip & Pop']:
            plan = explainer_3d.scene_plan({'sentences': ['Ice melts beside a heat shield.']},
                                         {'channel_name': name, 'real_images_only': True})
            self.assertIsNone(plan[0]['candidate'])

    def test_body_topic_has_no_unrelated_space_query(self):
        with patch.dict(os.environ, {'SF_PROFILE': ''}):
            tags = metadata.tags({'title': 'Why organ transplants need a match', 'theme': 'biology'})
        self.assertNotIn('space facts', tags)
        self.assertNotIn('what would happen if', tags)

    def test_uriel_keyword_contract_unchanged(self):
        with patch.dict(os.environ, {'SF_PROFILE': 'uriel'}):
            self.assertIn('true crime', [t.lower() for t in metadata.tags({'title': 'Why an escape failed', 'theme': 'escape'})])

    def test_three_rewrites_keep_four_beats_and_valid_narration(self):
        scripts = json.loads(BANK.read_text())
        selected = [s for s in scripts if s['id'] in {
            'n-001-north-pole-on-the-move', 'n-003-no-brakes-at-mars', 'n-005-mines-cooled-with-ice'}]
        self.assertEqual(len(selected), 3)
        for s in selected:
            self.assertTrue(content._valid(s), s['id'])
            self.assertEqual([b['beat'] for b in s['story_beats']], ['hook', 'problem', 'mechanism', 'payoff'])
            self.assertEqual([i for b in s['story_beats'] for i in b['sentence_indices']], list(range(len(s['sentences']))))
            self.assertEqual(len(s['photos']), len(s['sentences']))

    def test_mars_claim_is_mission_specific(self):
        script = next(s for s in json.loads(BANK.read_text()) if s['id'] == 'n-003-no-brakes-at-mars')
        self.assertIn('Perseverance', ' '.join(script['sentences']))
        self.assertNotIn('most missions', ' '.join(script['sentences']))

    def test_source_links_preserve_photo_attribution(self):
        text = metadata.description({'title': 'Why Mars landings are difficult', 'sentences': [],
            'fact_sources': [{'url': 'https://science.nasa.gov/'}], '_credits': ['NASA/JPL-Caltech']},
            {'channel_name': 'MAKOKOGW', 'description_footer': 'AI narration.'})
        self.assertIn('https://science.nasa.gov/', text)
        self.assertIn('NASA/JPL-Caltech', text)