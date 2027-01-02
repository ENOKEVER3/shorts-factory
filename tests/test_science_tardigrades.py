"""Isolated 3D tardigrade science test: text, labels, timing and isolation (no rendering)."""
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

FACTORY = Path(__file__).resolve().parents[1]
FOLDER = FACTORY / 'procedural' / 'science_tests'
spec = importlib.util.spec_from_file_location('render_tardigrades', FOLDER / 'render_tardigrades.py')
science = importlib.util.module_from_spec(spec)
spec.loader.exec_module(science)
SCENE = (FOLDER / 'tardigrades.mjs').read_text()


class TardigradeScienceTests(unittest.TestCase):
    def test_narration_is_bank_text_plus_only_the_documented_sourced_addition(self):
        data = json.loads((FOLDER / 'tardigrades_narration.json').read_text())
        lines, bank = list(data['sentences']), science.bank_sentences()
        self.assertEqual(len(lines), 9)
        for extra in data['additions']:
            self.assertTrue(extra['sources'])
            index = extra['stage'] - 1
            self.assertIn(extra['text'], lines[index])
            lines[index] = lines[index].replace(extra['text'] + ' ', '').replace(extra['text'], '')
        self.assertEqual(lines, bank)

    def test_nine_labels_fit_and_disclosure_lasts_the_whole_video(self):
        from PIL import ImageFont
        self.assertEqual(len(science.LABELS), 9)
        for text in science.LABELS:
            font = ImageFont.truetype(str(FACTORY / 'assets/fonts/Anton-Regular.ttf'), science.fitted(text))
            self.assertLessEqual(62 + font.getlength(text) + len(text), science.WIDTH - 90, text)
        cues = [float(i * 6) for i in range(10)]
        with tempfile.TemporaryDirectory() as tmp:
            body = science.labels(cues, Path(tmp) / 'labels.ass').read_text()
        note = next(line for line in body.splitlines() if science.DISCLOSURE in line)
        self.assertIn(f'{science.stamp(0)},{science.stamp(54)}', note)

    def test_every_narrated_stage_has_contiguous_shots(self):
        found = [(int(a), float(b), float(c)) for a, b, c in re.findall(r'\n  shot\((\d), ([\d.]+), ([\d.]+), s,', SCENE)]
        for stage in range(9):
            parts = [(a, b) for n, a, b in found if n == stage]
            self.assertEqual(parts[0][0], 0, stage)
            self.assertEqual(parts[-1][1], 1, stage)
            for left, right in zip(parts, parts[1:]):
                self.assertEqual(left[1], right[0], stage)

    def test_scene_uses_only_the_pinned_local_dependency_and_stays_out_of_production(self):
        self.assertEqual(re.findall(r"from '([^']+)'", SCENE), ['../node_modules/three/build/three.module.js'])
        self.assertNotRegex(SCENE, r'https?://')
        for path in [*(FACTORY / 'src').rglob('*.py'), FACTORY / 'config.json']:
            self.assertNotIn('science_tests', path.read_text(encoding='utf-8'), path)


if __name__ == '__main__':
    unittest.main()
