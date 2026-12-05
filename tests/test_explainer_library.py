import hashlib, json, tempfile, unittest
from pathlib import Path
from src import explainer_3d as e

CFG = {'channel_name': 'MAKOKOGW', 'real_images_only': True}

class LibraryTest(unittest.TestCase):
    def test_blood_flow_line_maps_to_blood_scene(self):
        self.assertEqual(e.scene_plan({'sentences': ['Red blood cells race through arteries.']}, CFG)[0]['candidate'], 'blood_flow')

    def test_reconnection_maps_to_field_scene(self):
        self.assertEqual(e.scene_plan({'sentences': ['Magnetic reconnection flings particles.']}, CFG)[0]['candidate'], 'magnetic_particles')

    def test_unapproved_clip_is_never_inserted(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'blood_flow.mp4').write_bytes(b'x')
            Path(d, 'approved.json').write_text('{}')
            self.assertIsNone(e.approved_clip('blood_flow', Path(d)))

    def test_approved_hash_inserts_and_changed_file_does_not(self):
        with tempfile.TemporaryDirectory() as d:
            clip = Path(d, 'blood_flow.mp4'); clip.write_bytes(b'clip')
            Path(d, 'approved.json').write_text(json.dumps({'blood_flow': {'sha256': hashlib.sha256(b'clip').hexdigest(), 'scientific_review': 'ok', 'rights_review': 'original', 'disclosure': True, 'render_seconds': 1}}))
            plan = e.insertion_plan({'sentences': ['Blood flow slows.']}, CFG, Path(d))
            self.assertEqual(plan[0]['status'], 'approved_clip')
            clip.write_bytes(b'edited')
            self.assertIsNone(e.approved_clip('blood_flow', Path(d)))

    def test_six_owner_approved_originals_match_reviewed_hashes(self):
        scenes = ('blood_flow', 'cavitation_joint', 'peristalsis_stomach',
                  'catalase_foam', 'alveoli_expansion', 'plug_door_pressure')
        measurements = json.loads((e.LIBRARY_DIR / 'previews' / 'first-batch-measurements.json').read_text())
        originals = {row['scene']: row for row in measurements['scenes']}
        for scene in scenes:
            with self.subTest(scene=scene):
                clip = e.approved_clip(scene)
                self.assertIsNotNone(clip)
                self.assertEqual(hashlib.sha256(clip.read_bytes()).hexdigest(), originals[scene]['video_sha256'])

    def test_original_clip_replaces_only_four_second_mechanism_interval(self):
        photo = Path('documentary.jpg')
        script = {'story_beats': [{'beat': 'mechanism', 'sentence_indices': [1]}],
                  'explainer_cues': [{'scene': 'blood_flow', 'sentence_index': 1}]}
        segments = e.apply_clips(script, CFG, [(photo, 0, 8)], [(0, 1), (1, 7), (7, 8)], 8)
        self.assertEqual(segments, [(photo, 0, 1), (e.LIBRARY_DIR / 'blood_flow.mp4', 1, 5), (photo, 5, 8)])

    def test_new_render_cannot_inherit_original_approval(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'approved.json').write_bytes((e.LIBRARY_DIR / 'approved.json').read_bytes())
            (root / 'blood_flow.mp4').write_bytes(b'a different upgraded render')
            self.assertIsNone(e.approved_clip('blood_flow', root))
