"""Channel 3 is 3D-only: survival stories are made as 3D scenes, never from stock photos."""
import json
import re
import unittest
from pathlib import Path

from channels.pipnpop.builds.make import load_script

ROOT = Path(__file__).resolve().parents[1]
BUILDS = ROOT / 'channels' / 'pipnpop' / 'builds'
SCENES = ROOT / 'procedural'
SURVIVAL = ('sinking-car-escape', 'elevator-cable-snaps', 'flooded-road')


class SurvivalSceneTests(unittest.TestCase):
    def test_each_survival_story_has_its_own_3d_scene(self):
        scenes = set()
        for slug in SURVIVAL:
            _, script = load_script(slug)
            self.assertTrue((SCENES / script['scene']).exists(), slug)
            scenes.add(script['scene'])
        self.assertEqual(len(scenes), len(SURVIVAL))

    def test_narration_is_the_banked_survival_story_word_for_word(self):
        bank = json.loads((ROOT / 'channels/pipnpop/survival/scripts.json').read_text())
        bank = {row['id']: row for row in (bank if isinstance(bank, list) else bank['scripts'])}
        for slug in SURVIVAL:
            _, script = load_script(slug)
            self.assertEqual(script['lines'], bank[script['story']]['sentences'], slug)

    def test_survival_scenes_use_no_photos_or_downloads(self):
        for slug in SURVIVAL:
            _, script = load_script(slug)
            self.assertNotIn('photos', script)
            source = (SCENES / script['scene']).read_text() + (SCENES / 'props.mjs').read_text()
            self.assertIsNone(re.search(r'https?://|fetch\(|TextureLoader|\.(png|jpe?g|glb|gltf)\b', source), slug)
            self.assertEqual(set(re.findall(r"from '([^']+)'", (SCENES / script['scene']).read_text())), {'./kit.mjs', './props.mjs'})

    def test_survival_reels_are_general_audience(self):
        for slug in SURVIVAL:
            _, script = load_script(slug)
            self.assertIs(script['made_for_kids'], False)
            self.assertLessEqual(len(script['title']), 70)

    def test_photo_survival_workflow_has_no_3d_bypass(self):
        workflow = (ROOT / '.github/workflows/pipnpop-survival.yml').read_text()
        self.assertNotIn('builds.publish', workflow)
        self.assertNotIn('schedule:', workflow)
        self.assertNotIn('cron:', workflow)
        self.assertIn('DRY_RUN: "1"', workflow)


if __name__ == '__main__':
    unittest.main()
