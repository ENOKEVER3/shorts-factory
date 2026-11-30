import copy
import tempfile
import unittest
from pathlib import Path
from src.cartoon_production import parse_screenplay, validate_timeline, select_moment, safe_file, draft_instrumental
from src.cartoon_publish import upload_body, scheduled_status, verify_approval, read_back, _publish_locked
from src.util import ROOT, load_json


class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.manifest = load_json(ROOT / 'channels/pipnpop/production/S01E01/episode.json')
        self.episode = load_json(ROOT / 'channels/pipnpop/episodes.json')['seasons'][0]['episodes'][0]

    def test_five_minutes_including_intro(self):
        self.assertEqual(validate_timeline(self.manifest), 300)
        self.assertEqual(sum(s['duration'] for s in self.manifest['scenes'] if s['id'].startswith('intro_')), 30)
        bad = copy.deepcopy(self.manifest)
        bad['scenes'][0]['duration'] = 50
        with self.assertRaises(ValueError): validate_timeline(bad)

    def test_source_short_thirty_to_forty_five(self):
        selected = select_moment(self.manifest)
        self.assertEqual(selected['episode_code'], 'S01E01')
        self.assertEqual(selected['scene_id'], 'scene_05')
        self.assertEqual(selected['duration'], 35)
        bad = copy.deepcopy(self.manifest)
        for s in bad['scenes']: s['promo_duration'] = 46
        with self.assertRaises(ValueError): select_moment(bad)
        for s in bad['scenes']: s['promo_duration'] = 29
        with self.assertRaises(ValueError): select_moment(bad)

    def test_spoilers_excluded(self):
        for s in self.manifest['scenes']: s['spoiler'] = True
        with self.assertRaises(ValueError): select_moment(self.manifest)

    def test_kids_on_both_uploads(self):
        for kind in ('episode', 'short'):
            self.assertIs(upload_body(self.episode, kind, 'https://www.youtube.com/watch?v=example', '')['status']['selfDeclaredMadeForKids'], True)

    def test_short_requires_full_episode_url(self):
        with self.assertRaises(ValueError): upload_body(self.episode, 'short', '', '')

    def test_no_incomplete_approval(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): verify_approval(Path(d))

    def test_upload_requires_explicit_permission(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): _publish_locked(Path(d), False)

    def test_wrong_channel_and_not_kids_readback_rejected(self):
        from unittest.mock import MagicMock
        yt = MagicMock()
        yt.videos.return_value.list.return_value.execute.return_value = {'items': [{'snippet': {'channelId': 'other-channel'}, 'status': {'selfDeclaredMadeForKids': True}}]}
        with self.assertRaises(RuntimeError): read_back(yt, 'video', 'UCWh0qTM8cB4rHugjUts37kA')
        yt.videos.return_value.list.return_value.execute.return_value = {'items': [{'snippet': {'channelId': 'UCWh0qTM8cB4rHugjUts37kA'}, 'status': {'selfDeclaredMadeForKids': False}}]}
        with self.assertRaises(RuntimeError): read_back(yt, 'video', 'UCWh0qTM8cB4rHugjUts37kA')

    def test_changed_export_invalidates_approval(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / 'publication-approval.json').write_text('{"code":"S01E01","hashes":{"episode":"old"},"quality_reviewed":true,"licenses_reviewed":true}')
            with patch('src.cartoon_publish.approval_snapshot', return_value={'code':'S01E01','hashes':{'episode':'new'}}):
                with self.assertRaises(ValueError): verify_approval(p)

    def test_schedule_future_timezone(self):
        with self.assertRaises(ValueError): scheduled_status('2020-01-01T12:00:00Z')
        with self.assertRaises(ValueError): scheduled_status('2099-01-01T12:00:00')
        self.assertEqual(scheduled_status('2099-01-01T12:00:00Z')['privacyStatus'], 'private')

    def test_paths_cannot_escape(self):
        with self.assertRaises(ValueError): safe_file(Path('/tmp/episode'), '../credentials')

    def test_parser_uses_actual_timestamps(self):
        text = 'SCENE 1 — Workshop (0:00 - 5:00)\n**PIP**\n(softly)\nHello Pop.'
        m = parse_screenplay(text)
        self.assertEqual(m['scenes'][0]['duration'], 300)
        self.assertEqual(m['scenes'][0]['dialogue'][0]['text'], 'Hello Pop.')
        self.assertFalse(m['screenplay_approved'])

    def test_original_music_thirty_seconds(self):
        import wave
        with tempfile.TemporaryDirectory() as d:
            p = draft_instrumental(Path(d))
            with wave.open(str(p)) as f:
                self.assertEqual(f.getnframes()/f.getframerate(), 30)


if __name__ == '__main__': unittest.main()