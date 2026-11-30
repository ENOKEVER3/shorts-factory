import copy
import tempfile
import unittest
import wave
from pathlib import Path
from src.cartoon_music import attach, generate, samples
from src.util import load_json
import numpy as np


class ChristmasMusicTests(unittest.TestCase):
    def test_original_stems_have_30_seconds_and_no_clipping(self):
        backing, choir = samples()
        self.assertEqual(backing.shape, (720000, 2))
        self.assertEqual(choir.shape, (720000, 2))
        self.assertGreater(float(np.max(np.abs(choir))), .1)
        self.assertLess(float(np.max(np.abs(.65*backing+.35*choir))), .95)

    def test_music_attaches_intro_and_finale_without_approval(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            m={'campaign':'christmas-2026','audio_tracks':[]}
            attach(m,base)
            self.assertEqual([t['start'] for t in m['audio_tracks']], [0,0,270,270])
            self.assertEqual(len(m['audio_tracks']),4)
            self.assertTrue(all(t['license_reviewed'] is False for t in m['audio_tracks']))
            with wave.open(str(base/m['audio_tracks'][0]['path'])) as f:
                self.assertEqual(f.getnframes()/f.getframerate(),30)
            m['audio_tracks'][0]['gain']=.13
            m['audio_tracks'][0]['license_reviewed']=True
            before=copy.deepcopy(m)
            attach(m,base)
            self.assertEqual(m,before)
            (base/m['audio_tracks'][0]['path']).write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'changed'):
                attach(m,base)

    def test_music_cannot_attach_to_other_channels_or_campaigns(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                attach({'audio_tracks':[]},Path(d))

    def test_provenance_identifies_synthetic_not_human_choir(self):
        with tempfile.TemporaryDirectory() as d:
            generate(Path(d))
            p=load_json(Path(d)/'audio/music/christmas-provenance.json')
            self.assertTrue(p['synthetic_wordless_choir'])
            self.assertFalse(p['human_children'])
            self.assertFalse(p['approved'])