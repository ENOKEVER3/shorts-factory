"""The 28 corrected Channel 3 vertical 3D survival reels are approved and queued."""
import json
from pathlib import Path
import unittest

from channels.pipnpop.builds import make, publish
from procedural.render import settings

ROOT = Path(__file__).resolve().parents[1]


class Next28Tests(unittest.TestCase):
    def test_exactly_28_unique_stories_in_approved_order(self):
        batch = json.loads((make.BUILDS / 'next-28.json').read_text())['reels']
        self.assertEqual(len(batch), 28)
        self.assertEqual(len({row['slug'] for row in batch}), 28)
        self.assertEqual([int(row['story'].split('-')[1]) for row in batch], list(range(21, 49)))

    def test_all_28_have_real_3d_sources_and_nine_narration_stages(self):
        batch = json.loads((make.BUILDS / 'next-28.json').read_text())['reels']
        for row in batch:
            with self.subTest(slug=row['slug']):
                _, script = make.load_script(row['slug'])
                self.assertEqual(len(script['lines']), 9)
                self.assertEqual(len(script['stage_labels']), 9)
                self.assertIs(script['made_for_kids'], False)
                source = (ROOT / 'procedural' / script['scene']).read_text()
                self.assertIn('survival_', source)
                self.assertNotIn('TextureLoader', source)
                self.assertNotIn('photos', script)

    def test_batch_uses_only_vertical_render_settings(self):
        self.assertEqual(settings(720, 1280, 24, 52)['frames'], 1248)
        with self.assertRaises(ValueError):
            settings(1280, 720, 24, 52)

    def test_all_28_are_approved_and_queued_in_order(self):
        queue = json.loads((make.BUILDS / 'queue.json').read_text())
        batch = json.loads((make.BUILDS / 'next-28.json').read_text())['reels']
        slugs = [row['slug'] for row in batch]
        self.assertEqual(queue[-28:], slugs)
        for row in batch:
            with self.subTest(slug=row['slug']):
                folder, meta = publish.load_build(row['slug'])
                self.assertIs(meta['approved'], True)
                self.assertTrue(list(folder.glob('reel.mp4.part*')))