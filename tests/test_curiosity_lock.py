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

    def test_speculative_we_could_pattern_never_queues(self):
        ids = {s['id'] for s in content.allowed_scripts(CFG)}
        for sid in ('v3-060-what-if-we-could-copy-a-human-mind', 'v3-049-what-if-we-built-a-space-elevator',
                    'v3-055-what-if-we-sent-a-probe-to-another-star', 'v3-024-what-if-fusion-power-became-practical'):
            self.assertNotIn(sid, ids)
        self.assertIn('v3-003-what-if-earth-had-rings', ids)

    def test_next_five_hooks_are_short(self):
        bank = {s['id']: s for s in content.allowed_scripts(CFG)}
        for sid in NEXT_FIVE:
            self.assertLessEqual(len(bank[sid]['sentences'][0].split()), 18, sid)
            self.assertTrue(content._valid(bank[sid]), sid)

    def test_lab_grown_organs_never_queue(self):
        ids = {s['id'] for s in content.allowed_scripts(CFG)}
        self.assertNotIn('v3-051-why-lab-grown-organs-need-plumbing', ids)
        self.assertIn('c-023-liver-regrow', ids)

    def test_long_form_mind_copying_title_is_rejected(self):
        self.assertFalse(content.curiosity_locked(CFG, {
            'title': 'What would happen if we could copy a human mind?',
            'narrative_style': 'cause_effect_4beat', 'theme': 'biology'}))

    def test_similar_abstract_technology_explainers_never_queue(self):
        ids = {s['id'] for s in content.allowed_scripts(CFG)}
        for sid in (
            'v3-022-how-a-brain-implant-reads-a-movement-intention',
            'v3-031-why-ai-invents-believable-references',
            'v3-016-a-robot-tested-in-unfamiliar-homes-what-counts',
            'v3-025-why-a-quantum-computer-is-not-faster-at-everything',
            'v3-048-why-ai-needs-more-than-a-giant-memory',
            'v3-013-fusion-gain-is-not-the-same-as-a-power-station',
            'v3-054-why-a-humanoid-shape-is-not-proof-of-human-intelligence',
            'v3-034-why-a-battery-breakthrough-needs-more-than-capacity',
        ):
            with self.subTest(script=sid):
                self.assertNotIn(sid, ids)

    def test_exclusions_do_not_apply_to_other_channels(self):
        self.assertTrue(content.curiosity_locked({'channel_name': 'Uriel.'}, {
            'title': 'Why lab-grown organs need plumbing'}))

    def test_stale_plan_cannot_select_rejected_scripts(self):
        from src import plan
        old = {'items': [
            {'script_id': 'v3-051-why-lab-grown-organs-need-plumbing'},
            {'script_id': 'v3-060-what-if-we-could-copy-a-human-mind'},
            {'script_id': 'c-023-liver-regrow'},
        ]}
        selected = plan.next_script(old, CFG, set())
        self.assertIsNotNone(selected)
        self.assertEqual(selected['id'], 'c-023-liver-regrow')

    def test_hook_whoosh_opens_makokogw_only(self):
        timeline = [(0.0, 3.0, 'a'), (3.0, 6.0, 'b')]
        words = [[(0.2, 0.5, 'hello')], [(3.5, 3.8, 'pops')]]
        cues = sfx.events(timeline, words, 6.0, hook=sfx.hook_enabled(CFG))
        self.assertEqual((cues[0]['effect'], cues[0]['time']), ('whoosh', 0.05))
        self.assertEqual(cues[1]['effect'], 'pop')
        self.assertFalse(sfx.hook_enabled({'channel_name': 'Uriel.'}))
        self.assertEqual(sfx.events(timeline, words, 6.0), [cues[1]])
