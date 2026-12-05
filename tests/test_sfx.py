import tempfile
import unittest
import wave
from pathlib import Path
from src import sfx


class FoleyTest(unittest.TestCase):
    def test_snap_pop_whoosh_dictionary(self):
        self.assertEqual([sfx.LOOKUP[w] for w in ['snaps', 'pops', 'rushes']], ['snap', 'pop', 'whoosh'])

    def test_electric_actions_map_to_spark(self):
        self.assertEqual([sfx.LOOKUP[w] for w in ['sparks', 'zapped', 'arcing']], ['spark'] * 3)

    def test_steam_actions_map_to_hiss(self):
        self.assertEqual([sfx.LOOKUP[w] for w in ['steam', 'hissing', 'sizzles']], ['hiss'] * 3)

    def test_low_frequency_actions_map_to_rumble(self):
        self.assertEqual([sfx.LOOKUP[w] for w in ['rumbling', 'roars', 'thunder']], ['rumble'] * 3)

    def test_mechanical_actions_map_to_click(self):
        self.assertEqual([sfx.LOOKUP[w] for w in ['clicks', 'latched', 'ticking']], ['click'] * 3)

    def test_new_sounds_are_distinct_non_silent_and_bounded(self):
        signals = []
        for kind in ['spark', 'hiss', 'rumble', 'click']:
            samples = list(sfx._samples(kind, 0))
            self.assertEqual(len(samples), int(sfx.SAMPLE_RATE * sfx.DICTIONARY[kind]['duration']))
            self.assertGreater(max(abs(v) for v in samples), .05)
            self.assertLessEqual(max(abs(v) for v in samples), 1)
            signals.append(tuple(samples[:100]))
        self.assertEqual(len(set(signals)), 4)

    def test_new_effects_preserve_negation_filter(self):
        for word in ['sparks', 'hisses', 'rumbles', 'clicks']:
            self.assertEqual(sfx.events([(0, 3, 'It never ' + word)], [[(0, .2, 'never'), (.4, .7, word)]], 3), [])

    def test_one_effect_per_sentence(self):
        cues = sfx.events([(0, 4, 'It sparks then hisses')], [[(.2, .4, 'sparks'), (2, 2.3, 'hisses')]], 4)
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0]['effect'], 'spark')

    def test_spacing_remains_1_2_seconds(self):
        cues = sfx.events([(0, .8, 'sparks'), (.8, 1.2, 'hisses'), (1.2, 3, 'clicks')],
                          [[(.1, .3, 'sparks')], [(.9, 1, 'hisses')], [(1.5, 1.7, 'clicks')]], 3)
        self.assertEqual([c['time'] for c in cues], [.1, 1.5])

    def test_eight_effect_limit(self):
        cues = sfx.events([(i * 2, i * 2 + 1, 'clicks') for i in range(10)],
                          [[(i * 2, i * 2 + .2, 'clicks')] for i in range(10)], 20)
        self.assertEqual(len(cues), 8)

    def test_trigger_uses_word_time(self):
        cues = sfx.events([(0, 3, 'The joint cracks.')], [[(0, .3, 'The'), (.4, .9, 'joint'), (1.15, 1.4, 'cracks.')]], 3)
        self.assertEqual(cues[0]['time'], 1.15)
        self.assertEqual(cues[0]['effect'], 'snap')

    def test_negation_does_not_sound_like_an_event(self):
        self.assertEqual(sfx.events([(0, 3, 'It does not explode or pop.')], [[(0, .2, 'not'), (.4, .6, 'pop')]], 3), [])

    def test_no_timing_no_invented_alignment(self):
        self.assertEqual(sfx.events([(0, 3, 'It snaps.')], None, 3), [])

    def test_third_channel_is_excluded(self):
        self.assertFalse(sfx.enabled({'channel_name': 'Pip & Pop'}))
        self.assertTrue(sfx.enabled({'channel_name': 'Uriel.'}))

    def test_local_track_has_exact_duration_and_safe_peak(self):
        with tempfile.TemporaryDirectory() as d:
            path = sfx.track([{'time': .5, 'effect': 'snap'}], 2, Path(d) / 'sfx.wav')
            with wave.open(str(path)) as w:
                self.assertEqual(w.getnframes(), 48000)
                self.assertEqual(w.getframerate(), 24000)
                self.assertNotEqual(set(w.readframes(w.getnframes())), {0})