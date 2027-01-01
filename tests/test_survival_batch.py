"""Everyday survival stories: a separate posting line on the Pip & Pop channel, never MAKOKOGW or Uriel."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import captions, content, documentary, main, metadata, sfx
from tests.test_profiles import probe

ROOT = Path(__file__).resolve().parents[1]
PROFILE = 'pipnpop/survival'
HOME = ROOT / 'channels' / 'pipnpop' / 'survival'
CFG = json.loads((HOME / 'config.json').read_text())
MAIN = json.loads((ROOT / 'config.json').read_text())
CARTOON = json.loads((ROOT / 'channels' / 'pipnpop' / 'config.json').read_text())
ROWS = json.loads((HOME / 'scripts.json').read_text())
IDS = [s['id'] for s in ROWS]
WORKFLOW = (ROOT / '.github' / 'workflows' / 'pipnpop-survival.yml').read_text()


class SurvivalBatchTest(unittest.TestCase):
    def test_sixty_stories_are_complete_and_in_the_target_length(self):
        self.assertEqual(len(ROWS), 60)  # 20 road, 20 water and outdoors, 20 sudden medical
        self.assertEqual(len(set(IDS)), 60)
        self.assertEqual(len({s['title'].lower() for s in ROWS}), 60)
        self.assertEqual([int(i[3:6]) for i in IDS], list(range(1, 61)))  # the owner's order, back to back
        for s in ROWS:
            with self.subTest(s['id']):
                self.assertTrue(content._valid(s))
                self.assertEqual(s['theme'], 'curiosity')
                self.assertEqual(s['editorial_batch'], 'everyday-survival')
                self.assertEqual(s['duration_target_range_seconds'], [50, 55])
                self.assertIn(len(s['sentences']), (8, 9))
                self.assertTrue(140 <= len(' '.join(s['sentences']).split()) <= 160)  # first render: 138 words measured 47.6s
                self.assertLessEqual(len(s['sentences'][0].split()), 20)
                self.assertEqual(len(s['photos']), len(s['sentences']))
                self.assertEqual(len(s['visuals']), len(s['sentences']))
                self.assertTrue(all(p['source'] == 'stock' and p['query'].strip() for p in s['photos']))
                self.assertEqual([i for b in s['story_beats'] for i in b['sentence_indices']], list(range(len(s['sentences']))))
                self.assertTrue(s['fact_sources'][0]['url'].startswith('https://'))

    def test_survival_stories_post_on_pip_and_pop_only(self):
        line = probe(PROFILE)
        self.assertEqual(line['ch'], CARTOON['expected_channel_id'])
        self.assertTrue(line['state'].endswith('channels/pipnpop/survival/state'))
        self.assertEqual(line['ids'], IDS)  # back to back, in the owner's order
        self.assertEqual(set(probe('')['ids']) & set(IDS), set())
        self.assertEqual(set(probe('uriel')['ids']) & set(IDS), set())
        self.assertFalse(any(i.startswith('sv-') for i in MAIN['priority_script_ids']))
        self.assertFalse((ROOT / 'content' / 'scripts_survival.json').exists())

    def test_makokogw_resumes_its_earth_and_space_order(self):
        self.assertTrue(content.next_script(set(), MAIN)['id'].startswith('e-'))

    def test_line_uses_channel_three_sign_in_and_never_the_other_channels(self):
        self.assertIn('SF_PROFILE: pipnpop/survival', WORKFLOW)
        self.assertIn('YT_REFRESH_TOKEN: ${{ secrets.PIPPOP_YT_REFRESH_TOKEN }}', WORKFLOW)
        self.assertNotIn('secrets.YT_REFRESH_TOKEN', WORKFLOW)
        self.assertNotIn('secrets.YT_CLIENT_ID', WORKFLOW)
        self.assertNotIn('URIEL_YT', WORKFLOW)
        self.assertIn('git add channels/pipnpop/survival/state', WORKFLOW)

    def test_cartoon_gates_are_untouched(self):
        self.assertIs(CARTOON['publishing_enabled'], False)
        self.assertIs(CARTOON['made_for_kids'], True)
        self.assertEqual(CFG['video']['width'] * 16, CFG['video']['height'] * 9)  # vertical only
        self.assertEqual(CFG['max_posts_per_day'], 2)
        self.assertEqual(CFG['providers']['monthly_limit_usd'], 0)

    def test_uploads_are_never_marked_made_for_kids(self):
        source = (ROOT / 'src' / 'youtube.py').read_text()
        self.assertIn('"selfDeclaredMadeForKids": False', source)

    def test_same_real_photo_look_and_quiet_music_as_the_earth_stories(self):
        self.assertTrue(documentary.enabled(CFG))
        self.assertTrue(sfx.enabled(CFG) and sfx.hook_enabled(CFG))
        self.assertEqual(CFG['music_volume'], MAIN['music_volume'])
        self.assertEqual(CFG['voice'], MAIN['voice'])
        self.assertFalse(documentary.enabled(CARTOON) or sfx.enabled(CARTOON))
        with tempfile.TemporaryDirectory() as d:
            timeline = [(0.0, 2.0, 'Stay calm and unbuckle')]
            styled = captions.build_ass(timeline, 3, CFG['channel_name'], Path(d) / 'a.ass', 1080, 1920, 'Title',
                                        documentary_style=documentary.channel(CFG)).read_text()
            reference = captions.build_ass(timeline, 3, 'MAKOKOGW', Path(d) / 'b.ass', 1080, 1920, 'Title').read_text()
        self.assertEqual(styled.replace('PIP & POP', 'MAKOKOGW'), reference)

    def test_safety_ending_is_never_cut_off(self):
        s = {'id': IDS[0], 'title': 'A survival story', 'sentences': ['Complete ending'], 'editorial_batch': 'everyday-survival'}
        with tempfile.TemporaryDirectory() as d, patch.object(main, 'OUT', Path(d)), \
                patch.object(main.tts, 'synthesize', return_value=(Path(d) / 'voice.wav', [(0, 59, 'Complete ending')], 'fixture')), \
                patch.object(main.render, 'render') as renderer:
            with self.assertRaisesRegex(ValueError, 'never cut off'):
                main.produce(s, 0, {**CFG, 'illustrations': False, 'real_images_only': False})
            renderer.assert_not_called()

    def test_hashtags_and_sources_fit_the_new_channel(self):
        with patch.dict(os.environ, {'SF_PROFILE': PROFILE}), patch.object(metadata.trends, 'matches', return_value=[]):
            for s in ROWS:
                with self.subTest(s['id']):
                    self.assertEqual(metadata.hashtags(s), [s['hashtag'], '#SurvivalTips', '#SafetyTips', '#Shorts', '#PipAndPop'])
            text = metadata.description(ROWS[0], CFG)
            self.assertIn('what to do if', metadata.tags(ROWS[0]))
        self.assertIn('\n\nSources:\n- https://', text)
        self.assertNotIn('MAKOKOGW', text)

    def test_every_upload_carries_a_full_search_ready_listing(self):
        with patch.dict(os.environ, {'SF_PROFILE': PROFILE}), patch.object(metadata.trends, 'matches', return_value=[]):
            for s in ROWS:
                with self.subTest(s['id']):
                    title, tags, text = metadata.title(s), metadata.tags(s), metadata.description(s, CFG)
                    self.assertLessEqual(len(title), 70)  # shown whole on a phone
                    self.assertRegex(s['hashtag'], r'^#[A-Za-z]+$')
                    self.assertGreaterEqual(len(s['tags']), 10)
                    self.assertEqual(len({x.lower() for x in s['tags']}), len(s['tags']))
                    self.assertGreaterEqual(len(tags), 15)
                    self.assertLessEqual(sum(len(x) + 3 for x in tags), 500)  # YouTube's tag limit
                    self.assertEqual(tags[0], title.lower())
                    self.assertTrue(text.startswith(title))
                    self.assertIn(' '.join(s['sentences']), text)
                    self.assertIn('Subscribe to Pip & Pop', text)
                    self.assertIn('AI voice', text)
                    self.assertTrue(text.endswith(' '.join(metadata.hashtags(s))))
                    self.assertLessEqual(text.count('#'), 15)  # more than 15 hashtags and YouTube ignores them all

    def test_posts_at_the_same_times_as_makokogw(self):
        from datetime import datetime, timedelta, timezone
        hours = lambda cfg: [(s['start_hour'], s['end_hour']) for s in cfg['slots_utc']]
        self.assertEqual(hours(CFG), hours(MAIN))
        self.assertEqual(CFG['day_rollover_hour_utc'], MAIN['day_rollover_hour_utc'])
        (first_start, _), (second_start, _) = hours(CFG)
        at = lambda h, m=0: datetime(2026, 12, 16, tzinfo=timezone.utc) + timedelta(hours=h, minutes=m)
        self.assertEqual(main.plan_post(CFG, [], at(first_start, 17))[0], 'midday')
        self.assertIsNone(main.plan_post(CFG, [], at(first_start - 1))[0])
        first = [{'date': '2026-12-16', 'slot': 'midday', 'uploaded_at': at(first_start, 30).isoformat()}]
        self.assertEqual(main.plan_post(CFG, first, at(second_start, 7))[0], 'night')

    def test_photo_survival_workflow_has_no_schedule_and_stays_render_only(self):
        self.assertNotIn('schedule:', WORKFLOW)
        self.assertNotIn('cron:', WORKFLOW)
        self.assertIn('DRY_RUN: "1"', WORKFLOW)

    def test_other_channels_keep_their_own_brand(self):
        with patch.object(metadata.trends, 'matches', return_value=[]):
            with patch.dict(os.environ, {'SF_PROFILE': ''}):
                self.assertEqual(metadata.hashtags(ROWS[0])[-1], '#MAKOKOGW')
            with patch.dict(os.environ, {'SF_PROFILE': 'uriel'}):
                self.assertEqual(metadata.hashtags(ROWS[0])[-1], '#Uriel')

    def test_studio_mirror_carries_the_rows(self):
        p = ROOT.parent / 'src/content/shorts-scripts.json'
        if not p.exists():
            self.skipTest('Studio mirror only exists in web checkout')
        mirror = {s['id']: s for s in json.loads(p.read_text())}
        for s in ROWS:
            self.assertEqual(mirror[s['id']], s)


if __name__ == '__main__':
    unittest.main()
