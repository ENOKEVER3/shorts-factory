import hashlib
import json
import tempfile
import unittest
import subprocess
from pathlib import Path
from unittest.mock import patch

from channels.uriel import stock_video
from src import render, visuals


class StockVideoTests(unittest.TestCase):
    def test_only_portrait_subject_matched_live_action_is_shortlisted(self):
        item = {'type': 'film', 'tags': 'security camera', 'pageURL': 'https://pixabay.com/videos/security-camera-1/',
                'user': 'Author', 'videos': {'medium': {'url': 'https://cdn.pixabay.com/video/clip.mp4',
                                                     'width': 720, 'height': 1280}}}
        self.assertEqual(len(stock_video.candidates('pixabay', 'security camera', {'hits': [item]})), 1)
        for changes in ({'tags': 'beach'}, {'type': 'animation'}, {'pageURL': 'https://evil.test/clip'}):
            self.assertEqual(stock_video.candidates('pixabay', 'security camera', {'hits': [{**item, **changes}]}), [])
        item['videos']['medium']['width'] = 1920
        self.assertEqual(stock_video.candidates('pixabay', 'security camera', {'hits': [item]}), [])

    def test_cached_search_does_not_call_provider_within_24_hours(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict('os.environ', {'PIXABAY_API_KEY': 'test-only'}), \
                patch.object(stock_video.urllib.request, 'urlopen') as opened:
            opened.return_value.__enter__.return_value.read.return_value = b'{"hits": []}'
            stock_video.search('pixabay', 'camera', Path(tmp))
            stock_video.search('pixabay', 'camera', Path(tmp))
            self.assertEqual(opened.call_count, 1)

    def test_missing_key_never_attempts_paid_or_other_provider(self):
        with patch.dict('os.environ', {}, clear=True), patch.object(stock_video.urllib.request, 'urlopen') as opened:
            self.assertEqual(stock_video.search('pexels', 'camera', Path('/tmp/unused')), [])
            opened.assert_not_called()

    def test_review_binds_file_sentence_and_rights(self):
        script = {'id': 'u-test', 'sentences': ['A camera records footage.']}
        with tempfile.TemporaryDirectory() as tmp, patch.object(stock_video, 'valid_clip', return_value=True):
            directory = Path(tmp) / script['id']; directory.mkdir()
            (directory / 'scene_01.mp4').write_bytes(b'test clip')
            record = {'scene': 1, 'sentence': script['sentences'][0], 'provider': 'pixabay',
                      'license_url': stock_video.LICENSES['pixabay'], 'source_page': 'https://pixabay.com/videos/camera-1/',
                      'creator': 'Author', 'reviewed_by': 'Owner', 'file': 'scene_01.mp4',
                      'sha256': hashlib.sha256(b'test clip').hexdigest(), 'approved': True,
                      'subject_matches': True, 'commercial_use_checked': True, 'people_context_checked': True}
            manifest = directory / 'review.json'
            manifest.write_text(json.dumps([record]))
            self.assertIsNotNone(stock_video.reviewed_clip(script, 0, Path(tmp)))
            for changes in ({'approved': False}, {'people_context_checked': False}, {'sha256': 'old'},
                            {'sentence': 'Different narration.'}, {'file': '../scene_01.mp4'}, {'creator': ''}):
                manifest.write_text(json.dumps([{**record, **changes}]))
                self.assertIsNone(stock_video.reviewed_clip(script, 0, Path(tmp)))

    def test_video_first_is_isolated_to_uriel_and_preserves_credits(self):
        script = {'id': 'u-test', 'title': 'T', 'sentences': ['A camera.'],
                  'photos': [{'query': 'camera', 'source': 'stock'}]}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(stock_video, 'reviewed_clip', return_value=(Path(tmp) / 'scene.mp4', 'clip credit')) as clip, \
                patch.object(visuals, '_pregenerated', return_value=None), \
                patch.object(visuals, 'find_photo', return_value='photo credit') as photo, \
                patch.object(visuals.quality, 'check_image', return_value=(True, 'ok')):
            cfg = {'channel_name': 'Uriel.', 'real_images_only': True, 'stock_video': {'enabled': True}}
            self.assertEqual(visuals.illustrate(script, Path(tmp), 0, cfg)[0].suffix, '.mp4')
            self.assertEqual(script['_credits'], ['clip credit'])
            photo.assert_not_called()
            clip.reset_mock()
            visuals.illustrate(script, Path(tmp), 0, {**cfg, 'channel_name': 'MAKOKOGW'})
            clip.assert_not_called()

    def test_missing_review_retains_matched_photo_path(self):
        script = {'id': 'u-test', 'title': 'T', 'sentences': ['A camera.'],
                  'photos': [{'query': 'camera', 'source': 'stock'}]}
        with tempfile.TemporaryDirectory() as tmp, patch.object(stock_video, 'reviewed_clip', return_value=None), \
                patch.object(visuals, '_pregenerated', return_value=None), \
                patch.object(visuals, 'find_photo', return_value='photo credit'), \
                patch.object(visuals.quality, 'check_image', return_value=(True, 'ok')):
            cfg = {'channel_name': 'Uriel.', 'real_images_only': True, 'stock_video': {'enabled': True}}
            self.assertEqual(visuals.illustrate(script, Path(tmp), 0, cfg)[0].suffix, '.jpg')

    def test_full_screen_video_crop_does_not_change_other_channels(self):
        args = ([(Path('clip.mp4'), 0, 2)], render.PALETTES[0], 30)
        uriel, _ = render.illustration_chain(*args, documentary_style=True, stock_video_style=True)
        other, _ = render.illustration_chain(*args, documentary_style=True)
        self.assertIn('crop=1080:1920', uriel)
        self.assertNotIn('pad=1080:1920', uriel)
        self.assertIn('pad=1080:1920', other)

    def test_reviewed_video_cannot_be_held_into_unreviewed_sentence(self):
        script = {'id': 'u-test', 'title': 'T', 'sentences': ['A camera.', 'Another camera.'],
                  'photos': [{'query': 'camera', 'source': 'stock'}] * 2}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(stock_video, 'reviewed_clip', side_effect=[(Path(tmp) / 'scene.mp4', 'credit'), None]), \
                patch.object(visuals, '_pregenerated', return_value=None), \
                patch.object(visuals, 'find_photo', return_value=None):
            cfg = {'channel_name': 'Uriel.', 'real_images_only': True, 'stock_video': {'enabled': True}}
            with self.assertRaisesRegex(RuntimeError, 'Uriel scenes 2'):
                visuals.illustrate(script, Path(tmp), 0, cfg)

    def test_real_ffmpeg_render_loops_motion_and_keeps_vertical_audio(self):
        """A synthetic test pattern tests plumbing, not stock quality or story relevance."""
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            clip, narration, out = work / 'clip.mp4', work / 'voice.wav', work / 'out.mp4'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i',
                            'testsrc2=size=540x960:rate=30:duration=0.5', '-threads', '2',
                            '-c:v', 'libx264', '-preset', 'ultrafast', str(clip)], check=True)
            self.assertTrue(stock_video.valid_clip(clip))
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i',
                            'sine=frequency=440:duration=2.4', str(narration)], check=True)
            ass = work / 'captions.ass'
            ass.write_text('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n'
                           '[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, '
                           'OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, '
                           'Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
                           'Style: Default,Anton,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,'
                           '0,0,0,0,100,100,0,0,1,2,0,2,10,10,40,1\n'
                           '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
            cfg = {'channel_name': 'Uriel.', 'real_images_only': True, 'music': False,
                   'stock_video': {'enabled': True}, 'video': {'width': 1080, 'height': 1920,
                   'fps': 30, 'preset': 'ultrafast', 'crf': 25}}
            render.render(narration, ass, out, 0, cfg, 2.4, [(clip, 0, 1.2), (clip, 1.2, 2.4)])
            info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                                      '-show_format', '-of', 'json', str(out)]))
            video = next(s for s in info['streams'] if s['codec_type'] == 'video')
            self.assertEqual((video['width'], video['height']), (1080, 1920))
            self.assertTrue(any(s['codec_type'] == 'audio' for s in info['streams']))
            self.assertAlmostEqual(float(info['format']['duration']), 2.4, delta=0.1)
            def frame(second):
                return subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(second), '-i', str(out),
                                                '-frames:v', '1', '-vf', 'scale=54:96', '-f', 'rawvideo',
                                                '-pix_fmt', 'rgb24', '-'])
            first, later = frame(0.1), frame(0.8)
            self.assertEqual(len(later), 54 * 96 * 3)
            self.assertNotEqual(first, later)  # motion continues after the source clip ends


if __name__ == '__main__':
    unittest.main()