"""Isolated light-years 3D test: script fidelity, labels, shader safety and no production wiring."""
import importlib.util
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'procedural' / 'science_tests'
spec = importlib.util.spec_from_file_location('lightyears_render', FOLDER / 'lightyears_render.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
SCENE, KIT = (FOLDER / 'lightyears.mjs').read_text(), (FOLDER / 'lightyears_kit.mjs').read_text()
LABELS = ['YOU SEE THE PAST', 'LIGHT TAKES TIME', 'MOON ~1 SECOND / SUN ~8 MINUTES', 'SIRIUS ~9 YEARS',
          'ANDROMEDA ~2.5 MILLION YEARS', 'LIGHT >13 BILLION YEARS OLD', 'THEN ≠ NOW', 'LIGHT-YEAR = DISTANCE', 'A SKY OF DIFFERENT AGES']


class LightYearsTests(unittest.TestCase):
    def test_only_the_declared_sentences_differ_from_the_script_bank(self):
        source, draft = module.record()['sentences'], module.narration_lines()
        self.assertEqual(len(draft), 9)
        self.assertEqual([i for i, (a, b) in enumerate(zip(source, draft)) if a != b], [2, 4, 7])
        for i in (2, 4, 7):
            self.assertTrue(draft[i].startswith(source[i][:-1]))
        self.assertTrue(draft[7].endswith('during one full year, about nine and a half trillion kilometers.'))

    def test_light_year_distance_is_correct(self):
        self.assertAlmostEqual(299792.458 * 365.25 * 86400 / 1e12, 9.5, delta=0.05)

    def test_nine_stages_with_approved_labels_and_disclosure(self):
        listed = re.search(r'LABELS = \[(.*?)\];', SCENE).group(1)
        self.assertEqual(re.findall(r"'([^']*)'", listed), LABELS)
        self.assertIn('3D scientific illustration • not to scale', SCENE)
        self.assertEqual(len(re.findall(r'^function stage\d', SCENE, re.M)), 9)

    def test_changed_star_keeps_shining(self):
        for banned in ('shell(', 'supernova', 'debris', 'explo'):
            self.assertNotIn(banned, SCENE.lower())

    def test_glsl_smoothstep_edges_are_ascending(self):
        edges = re.findall(r'smoothstep\((-?[\d.]+),(-?[\d.]+),', KIT)
        self.assertTrue(edges)
        for low, high in edges:
            self.assertLess(float(low), float(high))

    def test_motion_depends_only_on_time(self):
        for source in (SCENE, KIT):
            for banned in ('Math.random', 'Date.now', 'performance.now', 'requestAnimationFrame', 'fetch('):
                self.assertNotIn(banned, source)

    def test_media_stays_outside_the_repository_and_nothing_publishes(self):
        source = (FOLDER / 'lightyears_render.py').read_text()
        self.assertEqual(source.count("default=Path('/mnt/documents/"), 2)
        for banned in ('executable_path', 'wait_for_timeout', 'kaggle', 'youtube', 'posted.json', 'atempo'):
            self.assertNotIn(banned, source.lower())


if __name__ == '__main__':
    unittest.main()
