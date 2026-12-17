import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from channels.pipnpop.builds import publish as builds


def info(width=720, height=1280, duration=24, audio=True):
    streams = [{'codec_type': 'video', 'width': width, 'height': height}]
    if audio:
        streams.append({'codec_type': 'audio'})
    return {'streams': streams, 'format': {'duration': str(duration)}}


class BuildReelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.folder = self.root / 'tree'
        self.folder.mkdir()
        (self.folder / 'reel.mp4.part00').write_bytes(b'approved ')
        (self.folder / 'reel.mp4.part01').write_bytes(b'reel')
        self.meta = {'slug': 'tree', 'approved': True, 'approval': 'owner asked',
                     'sha256': hashlib.sha256(b'approved reel').hexdigest(), 'made_for_kids': False,
                     'title': 'A build', 'description': 'd', 'tags': ['a']}
        self.save()

    def tearDown(self):
        self.tmp.cleanup()

    def save(self):
        (self.folder / 'build.json').write_text(json.dumps(self.meta))

    def test_real_treehouse_build_is_registered_and_not_made_for_kids(self):
        _, meta = builds.load_build('treehouse-penthouse')
        self.assertIs(meta['made_for_kids'], False)
        self.assertEqual(meta['sha256'], '67d2796e8e0cb836661b40ba10e9fb2346902f12e9bd84bb7be79930cb098470')

    def test_unapproved_build_is_refused(self):
        self.meta['approved'] = False
        self.save()
        with self.assertRaisesRegex(builds.BuildError, 'approval'):
            builds.load_build('tree', self.root)

    def test_made_for_kids_build_is_refused(self):
        self.meta['made_for_kids'] = True
        self.save()
        with self.assertRaisesRegex(builds.BuildError, 'made_for_kids'):
            builds.load_build('tree', self.root)

    def test_name_cannot_escape_builds_folder(self):
        with self.assertRaises(builds.BuildError):
            builds.load_build('../releases/S01E01', self.root)

    def test_approved_bytes_are_reassembled(self):
        video = builds.assemble(self.folder, self.meta, self.root / 'work')
        self.assertEqual(video.read_bytes(), b'approved reel')

    def test_changed_reel_is_blocked_and_removed(self):
        (self.folder / 'reel.mp4.part01').write_bytes(b'other')
        with self.assertRaisesRegex(builds.BuildError, 'changed after approval'):
            builds.assemble(self.folder, self.meta, self.root / 'work')
        self.assertFalse((self.root / 'work' / 'reel.mp4').exists())

    def test_horizontal_video_is_never_posted(self):
        builds.check_vertical(info())
        with self.assertRaisesRegex(builds.BuildError, 'vertical'):
            builds.check_vertical(info(1920, 1080))

    def test_silent_or_overlong_reel_is_refused(self):
        with self.assertRaises(builds.BuildError):
            builds.check_vertical(info(audio=False))
        with self.assertRaises(builds.BuildError):
            builds.check_vertical(info(duration=75))

    def test_check_mode_never_uploads_to_youtube(self):
        with patch.object(builds, 'channel_client', return_value=(MagicMock(), 'UC')), \
             patch.object(builds, 'existing_titles', return_value=set()), \
             patch('src.youtube.upload') as upload:
            self.assertEqual(builds.post_youtube(self.meta, Path('x.mp4'), False), 'checked')
        upload.assert_not_called()

    def test_same_title_already_on_channel_is_not_uploaded_twice(self):
        with patch.object(builds, 'channel_client', return_value=(MagicMock(), 'UC')), \
             patch.object(builds, 'existing_titles', return_value={'A build'}), \
             patch('src.youtube.upload') as upload:
            self.assertEqual(builds.post_youtube(self.meta, Path('x.mp4'), True), 'duplicate')
        upload.assert_not_called()

    def test_youtube_upload_is_public_and_confirmed_on_channel_three(self):
        yt = MagicMock()
        yt.videos().list().execute.return_value = {'items': [{'snippet': {'channelId': 'UC'},
                                                              'status': {'privacyStatus': 'public', 'madeForKids': False}}]}
        with patch.object(builds, 'channel_client', return_value=(yt, 'UC')), \
             patch.object(builds, 'existing_titles', return_value=set()), \
             patch('src.youtube.upload', return_value='vid') as upload:
            self.assertEqual(builds.post_youtube(self.meta, Path('x.mp4'), True), 'vid')
        self.assertEqual(upload.call_args.args[5]['privacy_status'], 'public')
        self.assertEqual(upload.call_args.args[5]['expected_channel_id'], 'UC')

    def test_upload_on_another_channel_is_reported_not_accepted(self):
        yt = MagicMock()
        yt.videos().list().execute.return_value = {'items': [{'snippet': {'channelId': 'OTHER'}, 'status': {}}]}
        with patch.object(builds, 'channel_client', return_value=(yt, 'UC')), \
             patch.object(builds, 'existing_titles', return_value=set()), \
             patch('src.youtube.upload', return_value='vid'):
            with self.assertRaises(builds.BuildError):
                builds.post_youtube(self.meta, Path('x.mp4'), True)

    def test_facebook_only_goes_to_reelaimovies(self):
        env = {'PIPPOP_FB_ENABLED': 'true', 'PIPPOP_FB_PAGE_ID': '456', 'FACEBOOK_ACCESSTOKEN': 'test-only'}
        with patch.dict('os.environ', env, clear=True), patch('src.facebook.publish') as send:
            with self.assertRaisesRegex(builds.BuildError, 'Reelaimovies'):
                builds.post_facebook(self.meta, Path('x.mp4'), True, self.root)
        send.assert_not_called()

    def test_facebook_switch_off_posts_nothing(self):
        with patch.dict('os.environ', {}, clear=True), patch('src.facebook.publish') as send:
            self.assertEqual(builds.post_facebook(self.meta, Path('x.mp4'), True, self.root), 'disabled')
        send.assert_not_called()

class BuildQueueTests(unittest.TestCase):
    """Owner, 2026-12-17: two daily slots from the uploaded Nigeria-time template."""
    CFG = {k: v for k, v in json.loads(builds.SCHEDULE.read_text()).items() if k != 'hold_until_utc'}
    METAS = [{'slug': 'a', 'title': 'A'}, {'slug': 'b', 'title': 'B'}]

    def at(self, hour, minute=0, day=16):
        from datetime import datetime, timezone
        return datetime(2026, 12, day + hour // 24, hour % 24, minute, tzinfo=timezone.utc)

    def test_one_reel_per_posting_window_in_queue_order(self):
        self.assertIsNone(builds.due(self.METAS, {}, self.CFG, self.at(11))[0])
        self.assertEqual(builds.due(self.METAS, {}, self.CFG, self.at(19, 59))[0]['slug'], 'a')  # late catch-up
        self.assertIsNone(builds.due(self.METAS, {}, self.CFG, self.at(20))[0])
        self.assertEqual(builds.due(self.METAS, {}, self.CFG, self.at(17))[0]['slug'], 'a')
        posted = {'A': '2026-12-16T17:20:00Z'}
        self.assertIsNone(builds.due(self.METAS, posted, self.CFG, self.at(17, 30))[0])
        self.assertEqual(builds.due(self.METAS, posted, self.CFG, self.at(23))[0]['slug'], 'b')
        self.assertEqual(builds.due(self.METAS, posted, self.CFG, self.at(23, 30))[0]['slug'], 'b')
        posted['B'] = '2026-12-16T23:10:00Z'
        self.assertIsNone(builds.due(self.METAS, posted, self.CFG, self.at(17, day=17))[0])

    def test_scheduled_posting_reads_its_own_template_not_makokogw(self):
        now = self.at(17)
        with patch.object(builds, 'channel_client', return_value=(MagicMock(), 'UC')), \
             patch.object(builds, 'uploads', return_value={}), \
             patch.object(builds, 'queued', return_value=self.METAS), \
             patch.object(builds, 'due', return_value=(None, 'closed')) as due:
            self.assertEqual(builds.post_next(True, now), 'skipped')
        self.assertEqual(due.call_args.args[2], json.loads(builds.SCHEDULE.read_text()))
        self.assertNotEqual(due.call_args.args[2], json.loads((builds.ROOT / 'config.json').read_text()))

    def test_approved_queued_reel_uploads_without_interactive_confirmation(self):
        meta = {'slug': 'flood-proof-house', 'title': 'This House Floats When the Flood Comes'}
        video = Path('approved-reel.mp4')
        yt = MagicMock()
        with patch.object(builds, 'channel_client', return_value=(yt, 'UC')), \
             patch.object(builds, 'uploads', return_value={}), \
             patch.object(builds, 'queued', return_value=[meta]), \
             patch.object(builds, 'due', return_value=(meta, 'window open')), \
             patch.object(builds, 'assemble', return_value=video), \
             patch.object(builds, 'probe', return_value=info()), \
             patch.object(builds, '_upload', return_value='published-video') as upload, \
             patch('builtins.input', side_effect=AssertionError('Scheduled uploads must not prompt')):
            self.assertEqual(builds.post_next(True, self.at(16, 17)), 'published-video')
        upload.assert_called_once_with(yt, 'UC', meta, video)

    def test_queue_holds_only_approved_hash_bound_builds(self):
        metas = builds.queued()
        self.assertEqual([m['slug'] for m in metas], json.loads(builds.QUEUE.read_text()))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'queue.json').write_text('["draft"]')
            (root / 'draft').mkdir()
            (root / 'draft' / 'build.json').write_text(json.dumps({'slug': 'draft', 'approved': False}))
            with self.assertRaises(builds.BuildError):
                builds.queued(root)

    def test_three_survival_reels_follow_the_two_existing_builds(self):
        metas = builds.queued()
        self.assertEqual([meta['slug'] for meta in metas], [
            'flood-proof-house', 'storm-shelter', 'sinking-car-escape',
            'elevator-cable-snaps', 'flooded-road',
        ])
        posted = {meta['title']: '2026-12-16T12:20:00Z' for meta in metas[:2]}
        for meta in metas[2:]:
            next_meta, _ = builds.due(metas, posted, self.CFG, self.at(17, day=17))
            self.assertIsNotNone(next_meta)
            self.assertEqual(next_meta['slug'], meta['slug'])
            self.assertIs(meta['made_for_kids'], False)
            posted[meta['title']] = '2026-12-16T21:10:00Z'

    def test_committed_survival_parts_match_the_approved_video_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for slug in ['sinking-car-escape', 'elevator-cable-snaps', 'flooded-road']:
                folder, meta = builds.load_build(slug)
                video = builds.assemble(folder, meta, Path(tmp) / slug)
                self.assertEqual(hashlib.sha256(video.read_bytes()).hexdigest(), meta['sha256'])
                builds.check_vertical(builds.probe(video))

    def test_scheduled_queue_never_posts_to_facebook(self):
        import re
        flows = builds.ROOT / '.github' / 'workflows'
        text = (flows / 'pipnpop-builds.yml').read_text()
        crons = lambda t: re.findall(r'cron: "([^"]+)"', t)
        self.assertNotEqual(crons(text), crons((flows / 'shorts.yml').read_text()))
        self.assertIn("if: github.event_name == 'workflow_dispatch' && inputs.facebook && vars.PIPPOP_FB_ENABLED == 'true'", text)


if __name__ == '__main__':
    unittest.main()
