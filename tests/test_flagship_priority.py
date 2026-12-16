"""Natural-story priority, safe delivery, and profile isolation."""
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from src import content, main, plan, queue
ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT/'config.json').read_text())
FIRST = CFG['priority_script_ids'][0]  # owner's current first priority
FLAGSHIP_FIRST = 'e-001-ten-billion-people'

class FlagshipPriorityTest(unittest.TestCase):
    def test_fifty_distinct_natural_stories_have_complete_visual_plans(self):
        rows=json.loads((ROOT/'content/scripts_flagship.json').read_text())
        self.assertEqual(len(rows),50)
        self.assertEqual(len({s['id'] for s in rows}),50)
        self.assertEqual(len({s['title'] for s in rows}),50)
        self.assertLessEqual({s['id'] for s in rows},set(CFG['priority_script_ids']))
        order=[i for i in CFG['priority_script_ids'] if i.startswith('e-')]
        self.assertEqual(order[0],FLAGSHIP_FIRST)
        for s in rows:
            with self.subTest(script=s['id']):
                self.assertTrue(content._valid(s))
                self.assertIn(s['theme'],{'planet','space','biology','curiosity'})
                self.assertEqual(s['duration_target_range_seconds'],[50,55])
                self.assertEqual(len(s['photos']),len(s['sentences']))
                self.assertEqual([i for b in s['story_beats'] for i in b['sentence_indices']],list(range(len(s['sentences']))))
                self.assertTrue(all(p['source'] in ('nasa','stock') and p['query'].strip() for p in s['photos']))

    def test_owner_population_priority_overrides_old_plan(self):
        self.assertEqual(plan.next_script({'items':[{'script_id':'c-026-recorded-voice'}]},CFG,set())['id'],FIRST)
        self.assertEqual(content.next_script(set(),CFG,'planet')['id'],FIRST)

    def test_older_ready_is_deferred_not_deleted_and_does_not_fill_prepare_target(self):
        now=datetime.now(timezone.utc)
        q={'items':[{'script_id':'c-026-recorded-voice','created_at':now.isoformat()}]}
        with patch.object(queue,'ready_file',return_value=Path(__file__)):
            self.assertIsNone(queue.select_ready(q,CFG,set()))
        self.assertTrue(queue.needs_more(q,CFG,set()))
        self.assertEqual(len(queue.prune(q,set(),CFG,now)['items']),1)

    def test_first_priority_ready_is_selected_and_later_priority_cannot_bypass_it(self):
        with patch.object(queue,'ready_file',return_value=Path(__file__)):
            self.assertIsNone(queue.select_ready({'items':[{'script_id':CFG['priority_script_ids'][1]}]},CFG,set()))
            self.assertEqual(queue.select_ready({'items':[{'script_id':'c-026-recorded-voice'},{'script_id':FIRST}]},CFG,set())['script_id'],FIRST)

    def test_posted_priorities_are_never_repeated_and_older_rotation_resumes(self):
        used=set(CFG['priority_script_ids'])
        self.assertEqual(content.priority_ids(CFG,used),[])
        self.assertNotIn(content.next_script(used,CFG)['id'],used)
        self.assertEqual(plan.next_script({'items':[{'script_id':'c-026-recorded-voice'}]},CFG,used)['id'],'c-026-recorded-voice')

    def test_gadgets_cannot_enter_active_or_ready_queue(self):
        self.assertFalse(any(content.GADGET_TITLE.search(s['title']) for s in content.allowed_scripts(CFG)))
        now=datetime.now(timezone.utc)
        q={'items':[{'script_id':'v3-015-why-robots-struggle-with-towels','created_at':now.isoformat()}]}
        self.assertEqual(queue.prune(q,set(),CFG,now)['items'],[])

    def test_priority_and_rejection_do_not_apply_to_uriel(self):
        with patch.object(content,'PROFILE','uriel'),patch.object(content,'BASE',ROOT/'channels/uriel'),patch.object(content,'GENERATED',ROOT/'channels/uriel/generated'):
            self.assertEqual(content.priority_ids(CFG,set()),[])
            self.assertFalse(any(s.get('editorial_batch')=='earth-mysteries-50' for s in content.all_scripts()))
            self.assertTrue(content.curiosity_locked(CFG,{'title':'Why computer chips fail'}))

    def test_normal_slot_and_two_post_cap_remain(self):
        monthly=plan.build(CFG,[],[{'script_id':'c-026-recorded-voice'}],datetime(2026,12,12,12,tzinfo=timezone.utc),{'items':[{'script_id':'c-027-scar-skin'}]})
        self.assertEqual(monthly['items'][0]['script_id'],FIRST)
        self.assertEqual(monthly['items'][0]['slot'],'afternoon')
        self.assertEqual(monthly['items'][0]['hour_utc'],16)
        self.assertEqual(len([r for r in monthly['items'] if r['date']=='2026-12-12']),2)

    def test_manual_override_cannot_republish(self):
        state={'campaign_start':None,'posts':[{'script_id':FIRST}]}
        with patch.dict(os.environ,{'DRY_RUN':'1','FORCE':'1','SCRIPT_ID':FIRST,'MODE':''}),patch.object(main,'load_json',side_effect=[CFG,state]),patch.object(queue,'load',return_value={'items':[]}),patch.object(main,'pick_script',return_value=None),patch.object(main,'produce') as produce:
            with self.assertRaisesRegex(SystemExit,'already been published'):main.main()
            produce.assert_not_called()

    def test_batch_ending_is_not_silently_trimmed(self):
        s={'id':FIRST,'title':'A natural story','sentences':['Complete ending'],'editorial_batch':'earth-mysteries-50'}
        with tempfile.TemporaryDirectory() as d,patch.object(main,'OUT',Path(d)),patch.object(main.tts,'synthesize',return_value=(Path(d)/'voice.wav',[(0,59,'Complete ending')],'fixture')),patch.object(main.render,'render') as renderer:
            with self.assertRaisesRegex(ValueError,'never cut off'):main.produce(s,0,{**CFG,'illustrations':False,'real_images_only':False})
            renderer.assert_not_called()

    def test_studio_mirror_preserves_both_channels_and_new_rows(self):
        p=ROOT.parent/'src/content/shorts-scripts.json'
        if not p.exists():self.skipTest('Studio mirror only exists in web checkout')
        mirror={s['id']:s for s in json.loads(p.read_text())}
        for s in json.loads((ROOT/'content/scripts_flagship.json').read_text()):self.assertEqual(mirror[s['id']],s)
