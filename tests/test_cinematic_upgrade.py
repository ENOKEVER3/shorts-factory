import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src import content, explainer_3d, plan, sfx

ROOT = Path(__file__).resolve().parents[1]


class CinematicUpgradeTest(unittest.TestCase):
    def test_half_bank_rewrite_plus_three_longer_topics(self):
        rows = [s for p in (ROOT / 'content').glob('scripts*.json') if p.name not in ('scripts_peril.json', 'scripts_flagship.json', 'scripts_survival.json') for s in json.loads(p.read_text())]
        self.assertEqual(len(rows), 242)  # Original 239 plus three distinct body mysteries.
        self.assertEqual(len({s['id'] for s in rows}), 242)
        self.assertEqual(sum(s.get('narrative_style') == 'cause_effect_4beat' for s in rows), 123)
        self.assertEqual(sum(s['id'].startswith('z-') for s in rows), 20)
        self.assertTrue(all(content._valid(s) for s in rows))

    def test_new_styles_mix_without_duplicates_and_exclude_used(self):
        cfg = {'channel_name': 'MAKOKOGW', 'themes': ['biology', 'space', 'curiosity'], 'rotation_seed': 1, 'generate_scripts': False}
        a = content.allowed_scripts(cfg)
        b = content.allowed_scripts({**cfg, 'rotation_seed': 2})
        self.assertNotEqual([s['id'] for s in a], [s['id'] for s in b])
        self.assertEqual(set(s['id'] for s in a), set(s['id'] for s in b))
        self.assertEqual(len(a), len({s['id'] for s in a}))
        used = {s['id'] for s in a[:10]}
        self.assertNotIn(content.next_script(used, cfg)['id'], used)

    def test_other_profile_selection_is_not_randomized(self):
        with patch.object(content, 'all_scripts', return_value=[{'id': 'a', 'theme': 'escape'}, {'id': 'b', 'theme': 'escape'}]):
            self.assertEqual([s['id'] for s in content.allowed_scripts({'channel_name': 'Uriel.', 'themes': ['escape']})], ['a', 'b'])

    def test_existing_plan_still_precedes_random_new_candidates(self):
        cfg = {'channel_name': 'MAKOKOGW', 'themes': ['biology'], 'rotation_seed': 2}
        p = {'items': [{'script_id': 'v2-005-rusty-nail-tetanus-myth'}]}
        self.assertEqual(plan.next_script(p, cfg, set())['id'], 'v2-005-rusty-nail-tetanus-myth')

    def test_asset_templates_keep_vertical_four_second_target(self):
        spec = importlib.util.spec_from_file_location('draft_renderer', ROOT / 'explainers/render_scene.py')
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        self.assertEqual(len(module.SCENES), 9)
        for scene in module.SCENES:
            options = module.settings(scene)
            self.assertEqual((options['width'], options['height'], options['fps'], options['frames']), (540, 960, 30, 120))

    def test_approved_cutaway_replaces_only_mechanism_and_restores_photo(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); (root / 'blood_flow.mp4').write_bytes(b'fixture')
            (root / 'approved.json').write_text(json.dumps({'blood_flow': {'sha256': hashlib.sha256(b'fixture').hexdigest(),
                'scientific_review': 'test reviewer', 'rights_review': 'fixture only', 'disclosure': True, 'render_seconds': 1}}))
            script = {'story_beats': [{'beat': 'mechanism', 'sentence_indices': [1]}],
                      'explainer_cues': [{'sentence_index': 1, 'scene': 'blood_flow'}]}
            photo = Path('photo.jpg')
            result = explainer_3d.apply_clips(script, {'channel_name': 'MAKOKOGW', 'real_images_only': True},
                [(photo, 0, 12)], [(0, 2, 'Hook'), (2, 9, 'Blood flow'), (9, 12, 'Payoff')], 12, root)
            self.assertEqual([(a, b) for p, a, b in result], [(0, 2), (2, 6), (6, 12)])
            self.assertEqual(result[-1][0], photo)
            script['story_beats'][0]['sentence_indices'] = [2]
            self.assertEqual(explainer_3d.apply_clips(script, {'channel_name': 'MAKOKOGW', 'real_images_only': True},
                [(photo, 0, 12)], [(0, 2, 'Hook'), (2, 9, 'Blood flow')], 12, root), [(photo, 0, 12)])

    def test_missing_rights_or_render_measurement_blocks_clip(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); (root / 'blood_flow.mp4').write_bytes(b'fixture')
            (root / 'approved.json').write_text(json.dumps({'blood_flow': {'sha256': hashlib.sha256(b'fixture').hexdigest(), 'scientific_review': 'ok'}}))
            self.assertIsNone(explainer_3d.approved_clip('blood_flow', root))

    def test_foley_limits_prevent_a_wall_of_effects(self):
        timeline = [(i * 2, i * 2 + 1, 'It snaps and pops.') for i in range(12)]
        words = [[(i * 2, i * 2 + .2, 'snaps'), (i * 2 + .4, i * 2 + .6, 'pops')] for i in range(12)]
        self.assertEqual(len(sfx.events(timeline, words, 24)), 8)