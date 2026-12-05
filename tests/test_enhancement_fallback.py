import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src import main


class EnhancementFallbackTest(unittest.TestCase):
    def test_optional_bad_clip_restores_original_scene_and_audio(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            photo, clip = root / 'photo.jpg', root / 'bad.mp4'
            script = {'id': 'fixture', 'title': 'Original fallback test', 'sentences': ['An actual input sentence.']}
            cfg = {'channel_name': 'MAKOKOGW', 'real_images_only': True, 'voice': {},
                   'whisper_captions': False, 'video': {'width': 1080, 'height': 1920, 'max_seconds': 58},
                   'sound_effects': False}
            original = [(photo, 0, 2)]
            enhanced = [(clip, 0, 2)]
            with patch.object(main, 'OUT', root), patch.object(main.photo_plan, 'ensure'), \
                 patch.object(main.tts, 'synthesize', return_value=(root / 'narration.wav', [(0, 1.2, script['sentences'][0])], 'fixture')), \
                 patch.object(main.captions, 'build_ass', return_value=root / 'captions.ass'), \
                 patch.object(main.visuals, 'illustrate', return_value=[photo]), \
                 patch.object(main.visuals, 'segments', return_value=original), \
                 patch.object(main.trajectories, 'animate', return_value=original), \
                 patch.object(main.explainer_3d, 'apply_clips', return_value=enhanced), \
                 patch.object(main.render, 'render', side_effect=[RuntimeError('invalid optional MP4'), root / 'fixture.mp4']) as renderer:
                self.assertEqual(main.produce(script, 0, cfg), root / 'fixture.mp4')
            self.assertEqual(renderer.call_count, 2)
            self.assertEqual(renderer.call_args_list[0].args[6], enhanced)
            self.assertEqual(renderer.call_args_list[1].args[6], original)
            self.assertNotIn('_cutaway', script)