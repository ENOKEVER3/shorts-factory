from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from channels.pipnpop import facebook_reels as fb
from src.facebook import FacebookError


class ChannelThreeFacebookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / 'channels' / 'pipnpop'
        self.release = self.base / 'releases' / 'S01E01'
        (self.release / 'exports').mkdir(parents=True)
        self.short = self.release / 'exports' / 'promo-short.mp4'
        self.short.write_bytes(b'the current reviewed companion short')
        self.sha = hashlib.sha256(self.short.read_bytes()).hexdigest()
        (self.release / 'episode.json').write_text(json.dumps({'code': 'S01E01', 'title': 'Reviewed adventure'}))
        self.approval = {'code': 'S01E01', 'hashes': {'short': self.sha}}

    def tearDown(self):
        self.tmp.cleanup()

    def test_explicit_upload_required_before_approval_or_network(self):
        with self.assertRaises(FacebookError):
            fb.checked_release('S01E01', False)

    def test_release_path_cannot_escape_channel_three(self):
        with self.assertRaises(FacebookError):
            fb.checked_release('../../uriel', True)

    def test_current_approved_companion_is_the_only_source(self):
        with patch.object(fb, 'BASE', self.base), \
             patch('src.cartoon_publish.verify_approval', return_value=self.approval) as verify, \
             patch('src.cartoon_publish.episode_metadata', return_value={'title': 'Reviewed adventure'}):
            source, post, _ = fb.checked_release('S01E01', True)
        verify.assert_called_once_with(self.release)
        self.assertEqual(source, self.short)
        self.assertEqual(post['source_kind'], 'approved_pipnpop_companion')
        self.assertIn(self.sha, post['video_id'])

    def test_changed_companion_cannot_reuse_approval(self):
        self.short.write_bytes(b'different footage')
        with patch.object(fb, 'BASE', self.base), \
             patch('src.cartoon_publish.verify_approval', return_value=self.approval):
            with self.assertRaisesRegex(FacebookError, 'changed after approval'):
                fb.checked_release('S01E01', True)

    def test_existing_quality_and_rights_gate_not_bypassed(self):
        with patch.object(fb, 'BASE', self.base), \
             patch('src.cartoon_publish.verify_approval', side_effect=ValueError('Publication approval is missing or stale.')):
            with self.assertRaises(ValueError):
                fb.checked_release('S01E01', True)

    def test_future_release_time_is_not_published_early(self):
        (self.release / 'episode.json').write_text(json.dumps({'code': 'S01E01', 'schedule': {'short': '2026-12-25T12:00:00Z'}}))
        with patch.object(fb, 'BASE', self.base), \
             patch('src.cartoon_publish.verify_approval', return_value=self.approval):
            with self.assertRaisesRegex(FacebookError, 'not due yet'):
                fb.checked_release('S01E01', True, datetime(2026, 12, 6, tzinfo=timezone.utc))