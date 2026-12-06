import copy
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.facebook import FacebookError, check_media, eligible_posts, publish, published, upload_url_allowed
from src.util import load_json


class FakeGraph:
    def __init__(self, page='123', fail=None):
        self.page = page
        self.fail = fail
        self.starts = 0
        self.uploads = 0
        self.finishes = 0
        self.done = True

    def call(self, method, path, **kwargs):
        if path == 'me':
            return {'id': self.page}
        if method == 'GET':
            return {'status': {'publishing_phase': {'status': 'complete' if self.done else 'in_progress'}}}
        phase = kwargs['json']['upload_phase']
        if phase == 'start':
            self.starts += 1
            if self.fail == 'start':
                raise FacebookError('uncertain')
            return {'video_id': '456', 'upload_url': 'https://rupload.facebook.com/video-upload/456'}
        self.finishes += 1
        if self.fail == 'finish':
            raise FacebookError('uncertain')
        return {'success': True}

    def upload(self, url, path):
        self.uploads += 1


class FacebookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.video = self.root / 'short.mp4'
        self.video.write_bytes(b'original reviewed render fixture')
        self.ledger = self.root / 'ledger.json'
        self.post = {'video_id': 'yt-original', 'title': 'Why does this happen?'}

    def tearDown(self):
        self.tmp.cleanup()

    def send(self, graph, page='123'):
        return publish(self.video, self.post, 'Original narration. #science', page, graph, self.ledger)

    def test_correct_page_and_three_step_publish_then_readback(self):
        graph = FakeGraph()
        self.assertEqual(self.send(graph)['stage'], 'published')
        self.assertEqual((graph.starts, graph.uploads, graph.finishes), (1, 1, 1))

    def test_wrong_page_fails_before_upload(self):
        graph = FakeGraph(page='999')
        with self.assertRaises(FacebookError):
            self.send(graph)
        self.assertEqual(graph.starts, 0)

    def test_uriel_cli_cannot_read_main_channel_bank(self):
        from src.facebook import main
        with patch.dict(os.environ, {'SF_PROFILE': '', 'FB_ENABLED': 'true'}), \
             patch.object(sys, 'argv', ['facebook', '--profile', 'uriel', '--run-id', '123']):
            with self.assertRaisesRegex(FacebookError, 'SF_PROFILE differ'):
                main()

    def test_repeat_youtube_id_never_uploads_twice(self):
        graph = FakeGraph()
        self.send(graph)
        self.send(graph)
        self.assertEqual(graph.starts, 1)

    def test_changed_bytes_do_not_reuse_submission(self):
        graph = FakeGraph()
        self.send(graph)
        self.video.write_bytes(b'changed footage')
        with self.assertRaises(FacebookError):
            self.send(graph)
        self.assertEqual(graph.starts, 1)

    def test_uncertain_initialization_is_not_replayed(self):
        graph = FakeGraph(fail='start')
        with self.assertRaises(FacebookError):
            self.send(graph)
        self.assertEqual(load_json(self.ledger)['entries']['123:yt-original']['stage'], 'initializing')
        with self.assertRaises(FacebookError):
            self.send(graph)
        self.assertEqual(graph.starts, 1)

    def test_uncertain_finish_reconciles_same_id_without_reupload(self):
        graph = FakeGraph(fail='finish')
        with self.assertRaises(FacebookError):
            self.send(graph)
        graph.fail = None
        self.assertEqual(self.send(graph)['stage'], 'published')
        self.assertEqual(graph.starts, 1)
        self.assertEqual(graph.finishes, 1)

    def test_pending_is_not_reported_as_published(self):
        graph = FakeGraph()
        graph.done = False
        self.assertEqual(self.send(graph)['stage'], 'submitted')
        with self.assertRaises(FacebookError):
            self.send(graph)
        self.assertEqual(graph.starts, 1)

    def test_only_exact_facebook_upload_host_receives_token(self):
        self.assertTrue(upload_url_allowed('https://rupload.facebook.com/video-upload/v27.0/456'))
        for url in ['https://rupload.facebook.com.evil.test/video-upload/456',
                    'http://rupload.facebook.com/video-upload/456',
                    'https://user@rupload.facebook.com/video-upload/456',
                    'https://rupload.facebook.com:444/video-upload/456']:
            self.assertFalse(upload_url_allowed(url))

    def test_rolling_30_submission_cap(self):
        from src.util import save_json
        now = datetime.now(timezone.utc)
        save_json(self.ledger, {'entries': {str(i): {'page_id': '123', 'started_at': now.isoformat()}
                                          for i in range(30)}})
        graph = FakeGraph()
        with self.assertRaises(FacebookError):
            self.send(graph)
        self.assertEqual(graph.starts, 0)

    def test_only_confirmed_posts_inside_source_run(self):
        run = {'run_started_at': '2026-12-06T12:00:00Z', 'updated_at': '2026-12-06T12:10:00Z'}
        valid = {'uploaded_at': '2026-12-06T12:02:00+00:00', 'script_id': 'peril-001', 'video_id': 'abc'}
        old = {**valid, 'uploaded_at': '2026-12-06T11:59:00+00:00'}
        unsafe = {**valid, 'script_id': '../another-channel'}
        missing = {**valid, 'video_id': ''}
        self.assertEqual(eligible_posts([old, unsafe, valid, missing], run), [valid])

    def test_reel_technical_boundaries(self):
        info = {'format': {'duration': '15'}, 'streams': [
            {'codec_type': 'video', 'width': 1080, 'height': 1920, 'avg_frame_rate': '30/1',
             'codec_name': 'h264', 'pix_fmt': 'yuv420p'},
            {'codec_type': 'audio', 'codec_name': 'aac', 'sample_rate': '48000', 'channels': 2, 'bit_rate': '192000'}]}
        check_media(info)
        for duration in ['2.9', '90.1']:
            bad = copy.deepcopy(info)
            bad['format']['duration'] = duration
            with self.assertRaises(FacebookError):
                check_media(bad)
        for duration in ['3', '90']:
            good = copy.deepcopy(info)
            good['format']['duration'] = duration
            check_media(good)

    def test_low_resolution_or_mono_audio_rejected(self):
        info = {'format': {'duration': '15'}, 'streams': [
            {'codec_type': 'video', 'width': 384, 'height': 672, 'avg_frame_rate': '24/1',
             'codec_name': 'h264', 'pix_fmt': 'yuv420p'}]}
        with self.assertRaises(FacebookError):
            check_media(info)


if __name__ == '__main__':
    unittest.main()