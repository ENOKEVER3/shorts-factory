"""MAKOKOGW moving footage: sharp, long enough, matched to the sentence, photos on any miss."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from channels.uriel import stock_video
from src import render, visuals
from src.util import ROOT


def hit(n, tags, files, duration=12):
    return {'type': 'film', 'tags': tags, 'pageURL': f'https://pixabay.com/videos/clip-{n}/', 'user': 'Ann',
            'duration': duration,
            'videos': {k: {'url': f'https://cdn.pixabay.com/video/{n}_{k}.mp4', 'width': w, 'height': h, 'size': 9_000_000}
                       for k, (w, h) in files.items()}}


class MakokogwFootageTests(unittest.TestCase):
    def test_config_asks_for_sharp_automatic_footage_and_other_profiles_are_untouched(self):
        cfg = json.loads((ROOT / 'config.json').read_text())
        self.assertEqual(cfg['stock_video'], {'enabled': True, 'auto': True, 'quality': 'high',
                                              'min_seconds': 6, 'budget_seconds': 120})
        uriel = json.loads((ROOT / 'channels/uriel/config.json').read_text())
        self.assertEqual(uriel['stock_video'], {'enabled': True, 'auto': True, 'budget_seconds': 90})
        survival = json.loads((ROOT / 'channels/pipnpop/survival/config.json').read_text())
        self.assertNotIn('stock_video', survival)

    def test_high_quality_rejects_soft_short_or_off_subject_clips(self):
        data = {'hits': [
            hit(1, 'ocean wave', {'m': (1080, 1920)}),                 # sharp portrait: kept
            hit(2, 'ocean wave', {'m': (2560, 1440)}),                 # sharp enough after the crop: kept
            hit(3, 'ocean wave', {'m': (1920, 1080)}),                 # would be upscaled: rejected
            hit(4, 'ocean wave', {'m': (720, 1280)}),                  # soft portrait: rejected
            hit(5, 'ocean wave', {'m': (1080, 1920)}, duration=3),     # would loop: rejected
            hit(6, 'city street', {'m': (1080, 1920)}),                # wrong subject: rejected
        ]}
        found = stock_video.candidates('pixabay', 'ocean wave', data, 8, stock_video.SHARP, 6)
        self.assertEqual([c['source_page'].rsplit('-', 1)[1] for c in found], ['1/', '2/'])
        # Uriel's existing bar is unchanged.
        self.assertEqual(len(stock_video.candidates('pixabay', 'ocean wave', data, 8)), 5)

    def test_stock_scenes_move_nasa_scenes_stay_and_no_clip_is_shown_twice(self):
        script = {'id': 'e-test', 'title': 'T', 'sentences': ['Waves.', 'Jupiter.', 'A reef.', 'A storm.'],
                  'photos': [{'query': 'ocean wave', 'source': 'stock'}, {'query': 'jupiter', 'source': 'nasa'},
                             {'query': 'coral reef', 'source': 'stock'}, {'query': 'storm cloud', 'source': 'stock'}]}
        seen = []
        def fake(queries, ordinal, deadline, cache=None, **kw):
            seen.append((queries[0], kw))
            if queries[0] == 'storm cloud':
                return None
            return Path(tmp) / 'same.mp4', 'clip credit (illustrative)'
        with tempfile.TemporaryDirectory() as tmp, patch.object(stock_video, 'auto_clip', side_effect=fake), \
                patch.object(stock_video, 'reviewed_clip') as reviewed, \
                patch.object(visuals, '_pregenerated', return_value=None), \
                patch.object(visuals, 'find_photo', return_value='photo credit'), \
                patch.object(visuals.quality, 'check_image', return_value=(True, 'ok')):
            cfg = json.loads((ROOT / 'config.json').read_text())
            out = visuals.illustrate(script, Path(tmp), 0, cfg)
        self.assertEqual([p.suffix for p in out], ['.mp4', '.jpg', '.jpg', '.jpg'])
        self.assertEqual(sorted(q for q, _ in seen), ['coral reef', 'ocean wave', 'storm cloud'])
        self.assertTrue(all(kw == {'min_size': stock_video.SHARP, 'min_seconds': 6.0, 'note': 'illustrative'}
                            for _, kw in seen))
        self.assertEqual(script['_sources'][0], 'illustrative stock video')
        reviewed.assert_not_called()

    def test_credit_does_not_borrow_the_true_crime_wording(self):
        found = [{'download_url': 'https://cdn.pixabay.com/video/1.mp4', 'creator': 'Ann',
                  'source_page': 'https://pixabay.com/videos/1/', 'license_url': stock_video.LICENSES['pixabay']}]
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(stock_video, 'search', side_effect=lambda p, q, c, limit=2, **kw: found if p == 'pixabay' else []), \
                patch.object(stock_video, 'valid_clip', return_value=True), \
                patch.object(stock_video, 'download', side_effect=lambda c, dst, d=None, *a: dst.write_bytes(b'x')):
            credit = stock_video.auto_clip(['ocean'], 0, stock_video.time.monotonic() + 60, Path(tmp),
                                           min_size=stock_video.SHARP, min_seconds=6, note='illustrative')[1]
        self.assertIn('(illustrative)', credit)
        self.assertNotIn('case evidence', credit)

    def test_only_downloaded_footage_fills_the_screen_and_loops(self):
        stock = Path('/home/x/.cache/shorts-factory/stock-video/clips/a.mp4')
        globe = Path('/tmp/work/orbit_01.mp4')
        chain, _ = render.illustration_chain([(stock, 0, 2), (globe, 2, 4)], render.PALETTES[0], 30,
                                             documentary_style=True, stock_video_style='cached')
        first, second = [p for p in chain.split(';') if 'trim=duration' in p]
        self.assertIn('crop=1080:1920', first)
        self.assertIn('pad=1080:1920', second)
        self.assertTrue(render._stock_clip(stock, 'cached'))
        self.assertFalse(render._stock_clip(globe, 'cached'))
        self.assertFalse(render._stock_clip(stock, False))


if __name__ == '__main__':
    unittest.main()
