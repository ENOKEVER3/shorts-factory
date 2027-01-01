"""Week of 2026-12-19: sixteen road and transit survival stories as Channel 3 3D reels."""
import json
import re
import unittest
from pathlib import Path

from channels.pipnpop.builds import publish as builds
from channels.pipnpop.builds.make import load_script

ROOT = Path(__file__).resolve().parents[1]
SCENES = ROOT / 'procedural'
FIRST = ['flood-proof-house', 'storm-shelter', 'sinking-car-escape', 'elevator-cable-snaps', 'flooded-road']
ROAD = ['brakes-fail-downhill', 'hydroplaning', 'stalled-on-train-tracks', 'stuck-elevator',
        'sleeping-in-running-car', 'tire-blowout', 'hood-flies-open', 'truck-blind-spots',
        'escalator-trap', 'subway-tracks', 'stranded-snow-car', 'pedestrian-at-night',
        'ev-battery-fire', 'burning-car-hood', 'dutch-reach', 'wrong-way-driver']


class RoadBatchTests(unittest.TestCase):
    def test_two_a_day_for_eight_days_follow_the_first_five(self):
        queue = json.loads((builds.BUILDS / 'queue.json').read_text())
        self.assertEqual(queue[:len(FIRST + ROAD)], FIRST + ROAD)
        self.assertEqual(len(ROAD), 2 * 8)

    def test_every_story_has_its_own_code_drawn_scene(self):
        scenes = set()
        for slug in ROAD:
            _, script = load_script(slug)
            source = (SCENES / script['scene']).read_text()
            self.assertIsNone(re.search(r'https?://|fetch\(|TextureLoader|\.(png|jpe?g|glb|gltf)\b', source), slug)
            self.assertEqual(set(re.findall(r"from '([^']+)'", source)), {'./kit.mjs', './props.mjs'}, slug)
            self.assertNotIn('photos', script)
            scenes.add(script['scene'])
        self.assertEqual(len(scenes), len(ROAD))

    def test_narration_comes_from_the_banked_story(self):
        bank = {row['id']: row for row in json.loads((ROOT / 'channels/pipnpop/survival/scripts.json').read_text())}
        for slug in ROAD:
            _, script = load_script(slug)
            banked = bank[script['story']]['sentences']
            self.assertEqual(len(script['lines']), len(banked), slug)
            same = sum(a == b for a, b in zip(script['lines'], banked))
            self.assertGreaterEqual(same, len(banked) - 3, slug)  # a few lines are shortened to fit under 58 s

    def test_listings_are_general_audience_and_complete(self):
        for slug in ROAD:
            _, script = load_script(slug)
            self.assertIs(script['made_for_kids'], False)
            self.assertLessEqual(len(script['title']), 70)
            self.assertTrue(script['title'].endswith('#Shorts'))
            self.assertIn('Background:', script['description'])
            self.assertIn('not a substitute', script['description'])

    def test_each_queued_reel_is_bound_to_its_exact_file(self):
        metas = {m['slug']: m for m in builds.queued()}
        for slug in ROAD:
            self.assertTrue(metas[slug]['approved'], slug)
            self.assertRegex(metas[slug]['sha256'], r'^[0-9a-f]{64}$')
            self.assertIn('Post by themselves', metas[slug]['approval'])


if __name__ == '__main__':
    unittest.main()
