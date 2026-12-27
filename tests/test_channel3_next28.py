"""The approved next 28 are isolated vertical 3D sources, not ready posts."""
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

    def test_sources_are_not_added_to_the_posting_queue_before_render(self):
        queue = json.loads((make.BUILDS / 'queue.json').read_text())
        batch = json.loads((make.BUILDS / 'next-28.json').read_text())['reels']
        for row in batch:
            if not (make.BUILDS / row['slug'] / 'build.json').exists():
                self.assertNotIn(row['slug'], queue)
                with self.assertRaises(publish.BuildError):
                    publish.load_build(row['slug'])