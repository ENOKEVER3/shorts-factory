import copy
from datetime import datetime, timezone
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.cartoon_pipeline import initialize, readiness, finish, artwork_batch
from src.cartoon_production import validate_timeline, select_moment, draft_dialogue
from src.cartoon_publish import episode_metadata, upload_body, approval_snapshot
from src.util import ROOT, load_json


class ChristmasProductionTests(unittest.TestCase):
    def setUp(self):
        self.campaign = load_json(ROOT / 'channels/pipnpop/christmas-2026.json')
        self.manifest = load_json(ROOT / 'channels/pipnpop/production/christmas-2026/S01E01/episode.json')

    def test_christmas_day_special_targets_december_23(self):
        special = [e for e in self.campaign['episodes'] if e['special']]
        self.assertEqual(len(special), 1)
        self.assertEqual(special[0]['target_date'], '2026-12-23')
        self.assertEqual(special[0]['title'], 'Pip & Pop Christmas Day')

    def test_christmas_companion_short_targets_december_23(self):
        special = next(e for e in self.campaign['episodes'] if e['code'] == 'S01E07')
        self.assertEqual(special['short_target_date'], '2026-12-23')

    def test_two_episodes_with_one_source_short_each(self):
        self.assertEqual(self.campaign['cadence']['episodes_per_week'], 2)
        self.assertEqual(self.campaign['cadence']['shorts_per_episode'], 1)
        self.assertEqual(self.campaign['cadence']['short_duration_seconds'], [30, 45])

    def test_special_short_targets_five_am_nigeria_without_enabling_upload(self):
        special = next(e for e in self.campaign['episodes'] if e['code'] == 'S01E07')
        self.assertEqual(special['short_target_at'], '2026-12-23T05:00:00+01:00')
        self.assertEqual(special['short_target_timezone'], 'Africa/Lagos')
        utc = datetime.fromisoformat(special['short_target_at']).astimezone(timezone.utc)
        self.assertEqual(utc.isoformat(), '2026-12-23T04:00:00+00:00')
        manifest = load_json(ROOT / 'channels/pipnpop/production/christmas-2026/S01E07/episode.json')
        self.assertEqual(manifest['schedule']['short'], '')

    def test_target_dates_do_not_enable_unapproved_uploads(self):
        self.assertTrue(self.campaign['dates_are_targets'])
        self.assertEqual(self.manifest['schedule'], {'episode': '', 'short': ''})
        self.assertFalse(self.manifest['screenplay_approved'])

    def test_channel_three_isolation(self):
        self.assertEqual(self.campaign['channel_id'], 'UCWh0qTM8cB4rHugjUts37kA')
        self.assertEqual(self.campaign['channel_handle'], '@PipNPopKids')

    def test_both_scripted_workspaces_target_300_seconds_and_30_second_intro(self):
        for code in ('S01E01', 'S01E07'):
            m = load_json(ROOT / f'channels/pipnpop/production/christmas-2026/{code}/episode.json')
            self.assertEqual(validate_timeline(m), 300)
            self.assertEqual(sum(s['duration'] for s in m['scenes'] if s['id'].startswith('intro_')), 30)
            self.assertEqual(select_moment(m)['duration'], 35)
            self.assertEqual(select_moment(m)['scene_id'], 'scene_05')

    def test_both_uploads_remain_made_for_kids(self):
        m = load_json(ROOT / 'channels/pipnpop/production/christmas-2026/S01E07/episode.json')
        metadata = episode_metadata(m)
        for kind in ('episode', 'short'):
            body = upload_body(metadata, kind, 'https://www.youtube.com/watch?v=confirmed', '')
            self.assertIs(body['status']['selfDeclaredMadeForKids'], True)
            self.assertIn('Pip & Pop Christmas Day', body['snippet']['title'])

    def test_campaign_cannot_select_arbitrary_metadata(self):
        with self.assertRaises(ValueError):
            episode_metadata({**self.manifest, 'campaign': '../other-channel'})
        with self.assertRaises(ValueError):
            episode_metadata({**self.manifest, 'title': 'Unreviewed replacement'})

    def test_existing_workspace_and_approvals_are_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            initialize(base, 'S01E01')
            before = (base / 'episode.json').read_bytes()
            with self.assertRaisesRegex(ValueError, 'already exists'):
                initialize(base, 'S01E07')
            self.assertEqual((base / 'episode.json').read_bytes(), before)
            report = readiness(self.manifest, base)
            self.assertFalse(report['episode_rendered_current'])
            self.assertFalse(report['publication_approved'])
            self.assertEqual(report['artwork']['reviewed'], 0)

    def test_outlines_are_not_pretended_to_be_screenplays(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, 'outline'):
                initialize(Path(d), 'S01E02')

    def test_render_failure_never_cuts_unrelated_short(self):
        with patch('src.cartoon_pipeline.assemble', side_effect=ValueError('Unapproved animation')), \
             patch('src.cartoon_pipeline.promotional_short') as short:
            with self.assertRaises(ValueError):
                finish(self.manifest, Path('/tmp/episode'))
            short.assert_not_called()

    def test_connected_finish_cuts_from_same_workspace_without_upload(self):
        base = Path('/tmp/episode')
        with patch('src.cartoon_pipeline.assemble', return_value=base / 'exports/episode.mp4') as render, \
             patch('src.cartoon_pipeline.promotional_short', return_value=base / 'exports/promo-short.mp4') as short, \
             patch('src.cartoon_publish.publish') as upload:
            result = finish(self.manifest, base)
            render.assert_called_once_with(self.manifest, base)
            short.assert_called_once_with(self.manifest, base)
            upload.assert_not_called()
            self.assertEqual(result['publication'], 'awaiting manual review')

    def test_character_generation_is_held_without_identity_references(self):
        m = copy.deepcopy(self.manifest)
        with tempfile.TemporaryDirectory() as d, patch('src.cartoon_artwork.generate') as generate:
            result = artwork_batch(m, Path(d), 'character', 'cpu')
            self.assertEqual(len(result['held']), 4)
            self.assertEqual(result['generated'], [])
            generate.assert_not_called()

    def test_changed_campaign_metadata_invalidates_approval_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / 'exports').mkdir()
            (base / 'episode.json').write_text(__import__('json').dumps(self.manifest))
            for name in ('episode.mp4', 'promo-short.mp4', 'promo.json'):
                (base / 'exports' / name).write_text('fixture')
            with patch('src.cartoon_publish.digest', return_value='hash'), \
                 patch('src.cartoon_publish.probe_video'), \
                 patch('src.cartoon_publish.load_json', side_effect=[self.manifest, {'manifest_sha256':'hash','episode_sha256':'hash'}, {'source_sha256':'hash','short_sha256':'hash','duration':35}]), \
                 patch('src.cartoon_publish.episode_metadata', return_value={'title':'Reviewed title'}):
                before = approval_snapshot(base)
            with patch('src.cartoon_publish.digest', return_value='hash'), \
                 patch('src.cartoon_publish.probe_video'), \
                 patch('src.cartoon_publish.load_json', side_effect=[self.manifest, {'manifest_sha256':'hash','episode_sha256':'hash'}, {'source_sha256':'hash','short_sha256':'hash','duration':35}]), \
                 patch('src.cartoon_publish.episode_metadata', return_value={'title':'Changed title'}):
                after = approval_snapshot(base)
            self.assertNotEqual(before['hashes']['metadata'], after['hashes']['metadata'])

    def test_dialogue_overflow_is_reported_not_silently_truncated(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            voice=base/'voice.wav'
            voice.write_bytes(b'fixture')
            manifest={'scenes':[{'id':'scene_01','start':30,'duration':1,'dialogue':[{'character':'Pip','text':'Hello','offset':0}]}]}
            with patch('src.tts._synth_kokoro', return_value=[voice]), \
                 patch('src.cartoon_production.media_duration', return_value=2):
                with self.assertRaisesRegex(ValueError, 'timing needs review'):
                    draft_dialogue(manifest,base)
            self.assertEqual(load_json(base/'audio/dialogue-cues.json')[0]['duration'],2)
            self.assertFalse(load_json(base/'audio/dialogue-cues.json')[0]['timing_reviewed'])
            self.assertEqual(len(load_json(base/'audio/timing-review.json')['issues']),1)


if __name__ == '__main__':
    unittest.main()