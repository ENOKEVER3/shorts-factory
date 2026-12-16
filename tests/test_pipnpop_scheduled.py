from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from channels.pipnpop import scheduled as scheduler


class ScheduledChannelThreeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.release = self.base / 'releases' / 'S01E01'
        self.release.mkdir(parents=True)
        (self.release / 'publication-approval.json').write_text('{}')
        self.now = datetime(2026, 12, 7, 12, 17, tzinfo=timezone.utc)
        self.schedule = {'episode': '2026-12-08T17:00:00+01:00', 'short': '2026-12-08T17:00:00+01:00'}
        self.write_schedule()
        (self.base / 'scheduled-releases.json').write_text('["S01E01"]')

    def tearDown(self):
        self.tmp.cleanup()

    def write_schedule(self):
        (self.release / 'episode.json').write_text(json.dumps({'schedule': self.schedule}))

    def eligible(self, platform):
        with patch.object(scheduler, 'BASE', self.base), patch('src.cartoon_publish.verify_approval') as verify:
            result = scheduler.ready(platform, self.now)
        return result, verify

    def test_only_channel_three_explicit_queue_is_consumed(self):
        (self.base / 'scheduled-releases.json').write_text('[]')
        result, verify = self.eligible('youtube')
        self.assertEqual(result, [])
        verify.assert_not_called()

    def test_youtube_future_approved_pair_is_selected_without_schedule_changes(self):
        original = (self.release / 'episode.json').read_bytes()
        result, verify = self.eligible('youtube')
        self.assertEqual(result, [self.release])
        verify.assert_called_once_with(self.release)
        self.assertEqual((self.release / 'episode.json').read_bytes(), original)

    def test_missing_approval_never_enters_queue(self):
        (self.release / 'publication-approval.json').unlink()
        result, verify = self.eligible('youtube')
        self.assertEqual(result, [])
        verify.assert_not_called()

    def test_stale_hash_approval_blocks_selection(self):
        with patch.object(scheduler, 'BASE', self.base), patch('src.cartoon_publish.verify_approval', side_effect=ValueError('stale hash')):
            self.assertEqual(scheduler.ready('youtube', self.now), [])

    def test_overdue_youtube_schedule_is_not_silently_rewritten(self):
        self.schedule['short'] = '2026-12-01T17:00:00+01:00'
        self.write_schedule()
        self.assertEqual(self.eligible('youtube')[0], [])

    def test_timezone_required_for_release(self):
        with self.assertRaises(ValueError):
            scheduler.timestamp('2026-12-08T17:00:00')

    def test_facebook_cannot_publish_before_reviewed_release(self):
        result, verify = self.eligible('facebook')
        self.assertEqual(result, [])
        verify.assert_not_called()

    def test_facebook_lunch_and_evening_test_windows_in_lagos(self):
        self.assertEqual(scheduler.facebook_window(self.now), '2026-12-07T12:00:00+00:00')
        self.assertEqual(scheduler.facebook_window(self.now.replace(hour=18)), '2026-12-07T18:00:00+00:00')
        self.assertIsNone(scheduler.facebook_window(self.now.replace(hour=14)))

    def test_disabled_schedule_never_reaches_queue_or_network(self):
        with patch.dict('os.environ', {}, clear=True), patch.object(scheduler, 'ready') as ready:
            scheduler.run('youtube', now=self.now)
            scheduler.run('facebook', now=self.now)
        ready.assert_not_called()

    def test_dry_run_never_publishes_eligible_release(self):
        with patch.object(scheduler, 'ready', return_value=[self.release]), patch('src.cartoon_publish.publish') as publish:
            scheduler.run('youtube', dry_run=True, now=self.now)
        publish.assert_not_called()

    def test_empty_queue_never_starts_upload_or_render(self):
        with patch.dict('os.environ', {'PIPPOP_YT_SCHEDULE_ENABLED': 'true'}), patch.object(scheduler, 'ready', return_value=[]), patch('src.cartoon_publish.publish') as publish:
            scheduler.run('youtube', now=self.now)
        publish.assert_not_called()

    def test_interrupted_run_without_saved_history_blocks_restore(self):
        with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), patch.object(scheduler, 'BASE', self.base), patch.object(scheduler, 'gh_json', side_effect=[{'artifacts': []}, {'workflow_runs': [{'id': 200, 'conclusion': 'cancelled'}]}, {'jobs': [{'name': 'youtube', 'conclusion': 'cancelled'}]}]):
            with self.assertRaisesRegex(ValueError, 'Interrupted publisher'):
                scheduler.restore('youtube')

    def test_facebook_failure_does_not_block_successful_youtube_job(self):
        replies = [{'artifacts': []}, {'workflow_runs': [{'id': 200, 'conclusion': 'failure'}]},
                   {'jobs': [{'name': 'youtube', 'conclusion': 'success'}, {'name': 'facebook', 'conclusion': 'failure'}]},
                   {'workflow_runs': []}]
        with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), patch.object(scheduler, 'BASE', self.base), patch.object(scheduler, 'gh_json', side_effect=replies):
            scheduler.restore('youtube')

    def test_uriel_interrupted_write_blocks_shared_facebook_replay(self):
        replies = [{'artifacts': []}, {'workflow_runs': []}, {'workflow_runs': []},
                   {'workflow_runs': [{'id': 300, 'conclusion': 'cancelled'}]},
                   {'jobs': [{'name': 'post', 'conclusion': 'cancelled', 'steps': [{'name': 'Publish Reel', 'conclusion': 'cancelled'}]}]}]
        with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), \
             patch.object(scheduler, 'gh_json', side_effect=replies) as fetch:
            with self.assertRaisesRegex(ValueError, 'Interrupted publisher'):
                scheduler.restore('facebook')
        self.assertIn('uriel-facebook.yml/runs', fetch.call_args_list[3].args[0])

    def test_failure_before_upload_step_does_not_block(self):
        # Old channel-verification failures stopped before any upload started.
        replies = [{'artifacts': []}, {'workflow_runs': []},
                   {'workflow_runs': [{'id': 46525892581, 'conclusion': 'failure'}]},
                   {'jobs': [{'name': 'run', 'conclusion': 'failure', 'steps': [
                       {'name': 'Verify Channel 3 credentials point at @PipNPopKids (read-only)', 'conclusion': 'failure'},
                       {'name': 'Rebuild approved release and upload', 'conclusion': 'skipped'}]}]}]
        with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), patch.object(scheduler, 'BASE', self.base), patch.object(scheduler, 'gh_json', side_effect=replies):
            scheduler.restore('youtube')

    def test_failed_history_restore_in_scheduled_run_does_not_block(self):
        replies = [{'artifacts': []}, {'workflow_runs': [{'id': 48153173183, 'conclusion': 'failure'}]},
                   {'jobs': [{'name': 'youtube', 'conclusion': 'failure', 'steps': [
                       {'name': 'Restore private upload history', 'conclusion': 'failure'},
                       {'name': 'Upload only completed approved exports at their reviewed release times', 'conclusion': 'skipped'}]}]},
                   {'workflow_runs': []}]
        with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), patch.object(scheduler, 'BASE', self.base), patch.object(scheduler, 'gh_json', side_effect=replies):
            scheduler.restore('youtube')

    def test_restore_replaces_existing_history_file(self):
        # gh refuses to overwrite; a stale ledger must not crash the restore.
        state = self.base / 'state'
        state.mkdir(parents=True, exist_ok=True)
        (state / 'cartoon-publications.json').write_text('{"old": true}')
        replies = [{'artifacts': [{'name': 'channel3-youtube-ledger', 'expired': False, 'workflow_run': {'id': 500}}]},
                   {'workflow_runs': []}, {'workflow_runs': []}]

        def download(cmd, check):
            target = Path(cmd[cmd.index('-D') + 1])
            self.assertEqual(list(target.iterdir()), [])
            (target / 'cartoon-publications.json').write_text('{"new": true}')

        with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), patch.object(scheduler, 'BASE', self.base), \
             patch.object(scheduler, 'gh_json', side_effect=replies), patch.object(scheduler.subprocess, 'run', side_effect=download):
            scheduler.restore('youtube')
        self.assertEqual((state / 'cartoon-publications.json').read_text(), '{"new": true}')

    def test_started_upload_step_still_blocks(self):
        replies = [{'artifacts': []}, {'workflow_runs': []},
                   {'workflow_runs': [{'id': 9, 'conclusion': 'cancelled'}]},
                   {'jobs': [{'name': 'run', 'conclusion': 'cancelled', 'steps': [
                       {'name': 'Rebuild approved release and upload', 'conclusion': 'cancelled'}]}]}]
        with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), patch.object(scheduler, 'BASE', self.base), patch.object(scheduler, 'gh_json', side_effect=replies):
            with self.assertRaisesRegex(ValueError, 'Interrupted publisher'):
                scheduler.restore('youtube')

    def test_facebook_setup_failures_do_not_block_shared_history(self):
        for workflow, steps in (
            ('facebook.yml', [
                {'name': 'Install independent publisher prerequisites', 'conclusion': 'failure'},
                {'name': 'Verify current approvals and publish companion only', 'conclusion': 'skipped'},
            ]),
            ('uriel-facebook.yml', [
                {'name': 'Install independent publisher only', 'conclusion': 'success'},
                {'name': 'Check Uriel destination before restoring history', 'conclusion': 'failure'},
                {'name': 'Cross-post confirmed Uriel upload only', 'conclusion': 'skipped'},
            ]),
        ):
            with self.subTest(workflow=workflow):
                def reply(path):
                    if '/artifacts?' in path:
                        return {'artifacts': []}
                    if '/jobs?' in path:
                        return {'jobs': [{'name': 'publish', 'conclusion': 'failure', 'steps': steps}]}
                    return {'workflow_runs': [{'id': 200, 'conclusion': 'failure'}]
                            if f'/{workflow}/runs?' in path else []}
                with patch.dict('os.environ', {'GITHUB_REPOSITORY': 'owner/repo'}), \
                     patch.object(scheduler, 'ROOT', self.base), \
                     patch.object(scheduler, 'gh_json', side_effect=reply):
                    scheduler.restore('facebook')

    def test_facebook_other_page_is_rejected_before_network(self):
        with patch.dict('os.environ', {'PIPPOP_FB_SCHEDULE_ENABLED': 'true', 'PIPPOP_FB_PAGE_ID': '123'}), patch.object(scheduler, 'ready', return_value=[self.release]), patch.object(scheduler, 'load_json', return_value={'entries': {}}):
            with self.assertRaisesRegex(ValueError, 'restricted to Reelaimovies'):
                scheduler.run('facebook', now=self.now)

    def test_facebook_one_submission_per_window_including_pending(self):
        entry = {'page_id': '192021378300953', 'started_at': self.now.isoformat(), 'stage': 'initializing'}
        with patch.dict('os.environ', {'PIPPOP_FB_SCHEDULE_ENABLED': 'true', 'PIPPOP_FB_PAGE_ID': '192021378300953'}), patch.object(scheduler, 'ready', return_value=[self.release]), patch.object(scheduler, 'load_json', return_value={'entries': {'pending': entry}}), patch('src.facebook.Graph') as graph:
            scheduler.run('facebook', now=self.now)
        graph.assert_not_called()


if __name__ == '__main__':
    unittest.main()