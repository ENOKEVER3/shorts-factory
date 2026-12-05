"""MAKOKOGW queue stays curiosity-only; next five open fast with a hook sound."""
import json
import unittest
from pathlib import Path

from src import content, sfx

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'config.json').read_text())
NEXT_FIVE = ['n-001-north-pole-on-the-move', 'v3-015-why-robots-struggle-with-towels',
             'n-004-the-waiting-list', 'n-006-the-graveyard-ring', 'f-002-nvidia-dennys']


class CuriosityLockTest(unittest.TestCase):
    def test_no_textbook_scripts_in_active_queue(self):
        active = content.allowed_scripts(CFG)
        ids = {s['id'] for s in active}
        self.assertNotIn('v2-002-what-is-a-large-language-model-explained', ids)
        self.assertNotIn('v2-056-what-is-a-neural-network-explained-simpl', ids)
        self.assertNotIn('v2-003-why-is-my-phone-battery-draining-so-fast', ids)
        self.assertIn('bio-elephant-cancer', ids)
        self.assertIn('v2-005-rusty-nail-tetanus-myth', ids)

    def test_next_five_hooks_are_short(self):
        bank = {s['id']: s for s in content.allowed_scripts(CFG)}
        for sid in NEXT_FIVE:
            self.assertLessEqual(len(bank[sid]['sentences'][0].split()), 18, sid)
            self.assertTrue(content._valid(bank[sid]), sid)

    def test_hook_whoosh_opens_makokogw_only(self):
        timeline = [(0.0, 3.0, 'a'), (3.0, 6.0, 'b')]
        words = [[(0.2, 0.5, 'hello')], [(3.5, 3.8, 'pops')]]
        cues = sfx.events(timeline, words, 6.0, hook=sfx.hook_enabled(CFG))
        self.assertEqual((cues[0]['effect'], cues[0]['time']), ('whoosh', 0.05))
        self.assertEqual(cues[1]['effect'], 'pop')
        self.assertFalse(sfx.hook_enabled({'channel_name': 'Uriel.'}))
        self.assertEqual(sfx.events(timeline, words, 6.0), [cues[1]])
