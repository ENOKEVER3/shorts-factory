import os
import unittest
from unittest.mock import patch

from channels.uriel import facebook_reels as fb
from src.facebook import FacebookError


class UrielFacebookTests(unittest.TestCase):
    def test_disabled_uriel_never_calls_publisher(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(fb, 'crosspost') as send:
            fb.run(123)
        send.assert_not_called()

    def test_channel3_token_is_never_implicitly_used_for_uriel(self):
        env = {'SF_PROFILE': 'uriel', 'URIEL_FB_ENABLED': 'true',
               'FACEBOOK_ACCESSTOKEN': 'test-only-channel3-token', 'PIPPOP_FB_PAGE_ID': '192021378300953'}
        with patch.dict(os.environ, env, clear=True), patch.object(fb, 'crosspost') as send:
            with self.assertRaisesRegex(FacebookError, 'no implicit credential fallback'):
                fb.run(123)
        send.assert_not_called()

    def test_wrong_profile_cannot_publish_uriel(self):
        with patch.dict(os.environ, {'SF_PROFILE': '', 'URIEL_FB_ENABLED': 'true'}, clear=True):
            with self.assertRaisesRegex(FacebookError, 'own channel profile'):
                fb.run(123)

    def test_confirmed_shared_reelaimovies_destination_and_ledger_are_passed(self):
        env = {'SF_PROFILE': 'uriel', 'URIEL_FB_ENABLED': 'true',
               'URIEL_FB_PAGE_ID': '192021378300953', 'URIEL_FB_PAGE_ACCESS_TOKEN': 'test-only-uriel-token'}
        with patch.dict(os.environ, env, clear=True), patch.object(fb, 'crosspost') as send:
            fb.run(123)
            self.assertEqual(os.environ['FB_PAGE_ID'], '192021378300953')
            self.assertEqual(os.environ['FB_PAGE_ACCESS_TOKEN'], 'test-only-uriel-token')
        send.assert_called_once_with('uriel', 123, fb.LEDGER)
        self.assertEqual(fb.LEDGER.relative_to(fb.ROOT).as_posix(), 'out/facebook-ledger/ledger.json')

    def test_both_channel_publishers_restore_same_page_history(self):
        with patch('channels.pipnpop.scheduled.restore') as restore:
            fb.restore_history()
        restore.assert_called_once_with('facebook')

    def test_other_page_is_rejected_before_crossposting(self):
        env = {'SF_PROFILE': 'uriel', 'URIEL_FB_ENABLED': 'true',
               'URIEL_FB_PAGE_ID': '456', 'URIEL_FB_PAGE_ACCESS_TOKEN': 'test-only-token'}
        with patch.dict(os.environ, env, clear=True), patch.object(fb, 'crosspost') as send:
            with self.assertRaisesRegex(FacebookError, 'Reelaimovies'):
                fb.run(123)
        send.assert_not_called()

    def test_interrupted_publisher_without_newer_history_blocks(self):
        with patch('channels.pipnpop.scheduled.restore', side_effect=ValueError('Interrupted publisher')):
            with self.assertRaisesRegex(ValueError, 'Interrupted publisher'):
                fb.restore_history()


if __name__ == '__main__':
    unittest.main()