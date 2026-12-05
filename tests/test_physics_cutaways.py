import importlib.util
import math
import unittest
from pathlib import Path
from src import explainer_3d as e


def load(name):
    spec = importlib.util.spec_from_file_location(name, e.LIBRARY_DIR / f'{name}.py')
    if spec is None or spec.loader is None:
        raise RuntimeError('Missing optional generator')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


physics = load('physics_scenes')
generator = load('render_scene')
CFG = {'channel_name': 'MAKOKOGW', 'real_images_only': True}


class PhysicsCutawayTest(unittest.TestCase):
    def test_three_new_models_preserve_four_seconds(self):
        for name in ('mars_entry', 'earth_dynamo', 'submarine_pressure'):
            with self.subTest(scene=name):
                cfg = generator.settings(name, 'preview', 'cycles', 16)
                self.assertEqual((cfg['frames'], cfg['fps']), (120, 30))
                self.assertEqual((cfg['width'], cfg['height']), (540, 960))

    def test_new_models_do_not_inherit_six_original_approvals(self):
        for name in physics.SCENES:
            with self.subTest(scene=name):
                self.assertIsNone(e.approved_clip(name))

    def test_liquid_markers_stay_outside_inner_core_and_inside_outer_core(self):
        for phase in range(120):
            point = physics.convection_position(phase * math.tau / 120, math.pi * 1.25)
            radius = math.sqrt(sum(x*x for x in point))
            self.assertGreater(radius, .65)
            self.assertLess(radius, 1.65)

    def test_flow_markers_actually_move(self):
        self.assertNotEqual(physics.convection_position(0, math.pi),
                            physics.convection_position(math.pi / 2, math.pi))

    def test_hull_deformation_is_bounded_and_does_not_collapse(self):
        self.assertEqual(physics.hull_radius(0), 1)
        self.assertAlmostEqual(physics.hull_radius(1), .94)
        with self.assertRaises(ValueError):
            physics.hull_radius(2)

    def test_explicit_new_unapproved_cue_preserves_photo(self):
        photo = Path('documentary.jpg')
        script = {'story_beats': [{'beat': 'mechanism', 'sentence_indices': [0]}],
                  'explainer_cues': [{'scene': 'submarine_pressure', 'sentence_index': 0}]}
        segments = [(photo, 0, 8)]
        self.assertEqual(e.apply_clips(script, CFG, segments, [(0, 8)], 8), segments)

    def test_hull_nomination_does_not_replace_different_hatch_mechanism(self):
        rows = e.scene_plan({'sentences': ['The pressure hull resists external water pressure.',
                                          'An escape chamber equalizes pressure before the hatch opens.']}, CFG)
        self.assertEqual(rows[0]['candidate'], 'submarine_pressure')
        self.assertIsNone(rows[1]['candidate'])

    def test_other_channels_not_given_new_keyword_candidates(self):
        for channel in ('Uriel.', 'Pip & Pop!'):
            row = e.scene_plan({'sentences': ['External water pressure loads a pressure hull.']},
                               {**CFG, 'channel_name': channel})[0]
            self.assertIsNone(row['candidate'])