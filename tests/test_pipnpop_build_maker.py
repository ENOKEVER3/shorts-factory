import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest

from channels.pipnpop.builds import make, publish
from procedural import render as procedural

NEW_BUILDS = ['flood-proof-house', 'storm-shelter']


class BuildMakerTests(unittest.TestCase):
    def test_every_scripted_build_has_one_narration_line_per_3d_stage(self):
        for slug in NEW_BUILDS:
            _, script = make.load_script(slug)
            scene = (make.SCENES / script['scene']).read_text()
            stages = max(int(n) for n in re.findall(r'\bat\((\d+)', scene) + re.findall(r'prog\(s, (\d+)', scene)) + 1
            self.assertEqual(len(script['lines']), stages, slug)
            self.assertIs(script['made_for_kids'], False)
            self.assertLessEqual(len(script['title']), 70)
            self.assertGreaterEqual(len(script['tags']), 8)
            self.assertIn('not an engineering design', script['description'])

    def test_stage_cues_come_from_measured_narration(self):
        starts, total = make.cues([(0.0, 3.0, 'a'), (3.2, 7.5, 'b'), (7.7, 30.0, 'c')])
        self.assertEqual(starts, [0.0, 3.2, 7.7, 31.2])
        self.assertEqual(total, 31.2)

    def test_narration_over_58_seconds_is_refused_not_trimmed(self):
        with self.assertRaises(publish.BuildError):
            make.cues([(0.0, 57.0, 'too long')])

    def test_reels_stay_vertical(self):
        self.assertEqual(procedural.settings(720, 1280, 24, 40)['frames'], 960)
        with self.assertRaises(ValueError):
            procedural.settings(1280, 720, 24, 40)
        with self.assertRaises(ValueError):
            procedural.settings(720, 1280, 24, 59)

    def test_captions_cover_each_line_inside_the_reel(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = make.captions([(0.0, 2.0, 'What if your house could float?'), (2.2, 4.0, 'It starts with a dock.')], 5.0,
                                Path(tmp) / 'c.ass', 720, 1280)
            text = out.read_text()
        self.assertIn('FLOAT?', text)
        self.assertIn('PlayResX: 720', text)
        self.assertGreaterEqual(text.count('Dialogue:'), 4)

    def test_approval_binds_to_the_exact_file_the_owner_watched(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, work = Path(tmp) / 'builds', Path(tmp) / 'work'
            (root / 'storm-shelter').mkdir(parents=True)
            work.mkdir()
            script = json.loads((publish.BUILDS / 'storm-shelter' / 'script.json').read_text())
            (root / 'storm-shelter' / 'script.json').write_text(json.dumps(script))
            (work / 'reel.mp4').write_bytes(b'watched reel')
            good = hashlib.sha256(b'watched reel').hexdigest()
            with self.assertRaises(publish.BuildError):
                make.approve('storm-shelter', hashlib.sha256(b'other').hexdigest(), 'Owner approved in chat 2026-12-16', root, work)
            with self.assertRaises(publish.BuildError):
                make.approve('storm-shelter', good, '', root, work)
            self.assertFalse((root / 'storm-shelter' / 'build.json').exists())
            make.approve('storm-shelter', good, 'Owner approved in chat 2026-12-16', root, work)
            folder, meta = publish.load_build('storm-shelter', root)
            self.assertEqual(publish.assemble(folder, meta, Path(tmp) / 'check').read_bytes(), b'watched reel')

    def test_unapproved_drafts_cannot_be_posted(self):
        for slug in NEW_BUILDS:
            if not (publish.BUILDS / slug / 'build.json').exists():
                with self.assertRaises(publish.BuildError):
                    publish.load_build(slug)


if __name__ == '__main__':
    unittest.main()
