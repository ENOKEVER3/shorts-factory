"""Longer body mysteries are a small eligible addition, not a new scheduler."""
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from src import content

ROOT = Path(__file__).resolve().parents[1]
IDS = {'c-026-recorded-voice', 'c-027-scar-skin', 'c-028-eyelid-twitch',
       'z-003-brain-freeze', 'p-074-goosebumps'}


class LongerBodyMysteriesTest(unittest.TestCase):
    def test_longer_batch_is_small_and_selectable(self):
        cfg = json.loads((ROOT / 'config.json').read_text())
        active = content.allowed_scripts(cfg)
        batch = [s for s in active if s.get('duration_target_seconds') == 58]
        self.assertEqual({s['id'] for s in batch}, IDS)
        self.assertLess(len(batch) / len(active), 0.05)
        for s in batch:
            with self.subTest(script=s['id']):
                self.assertTrue(content._valid(s))
                self.assertGreaterEqual(len(' '.join(s['sentences']).split()), 125)
                self.assertLessEqual(len(' '.join(s['sentences']).split()), 130)
                self.assertEqual(len(s['photos']), len(s['sentences']))
                self.assertTrue(all(p['source'] == 'stock' for p in s['photos']))
                self.assertEqual([i for b in s['story_beats'] for i in b['sentence_indices']],
                                 list(range(len(s['sentences']))))

    def test_longer_batch_does_not_leak_into_uriel(self):
        with patch.object(content, 'PROFILE', 'uriel'), patch.object(content, 'BASE', ROOT / 'channels/uriel'), patch.object(content, 'GENERATED', ROOT / 'channels/uriel/content/generated'):
            self.assertTrue(IDS.isdisjoint({s['id'] for s in content.all_scripts()}))

    def test_studio_mirror_preserves_longer_scripts(self):
        path = ROOT.parent / 'src/content/shorts-scripts.json'
        if not path.exists():
            self.skipTest('Studio mirror exists only in the web checkout')
        mirror = {s['id']: s for s in json.loads(path.read_text())}
        bank = {s['id']: s for s in content.all_scripts()}
        for sid in IDS:
            self.assertEqual(mirror[sid], bank[sid])
