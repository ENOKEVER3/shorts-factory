import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from src import documentary, visuals
from channels.uriel.visual_plan import resolve


class UrielVisuals(unittest.TestCase):
    def test_full_screen_landscape_has_no_small_foreground_or_blurred_margins(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            image = Image.new('RGB', (800, 400), (220, 80, 40))
            image.save(root / 'source.png')
            documentary.prepare_photo(root / 'source.png', root / 'frame.jpg', (540, 960), framing='cover')
            with Image.open(root / 'frame.jpg') as frame:
                self.assertEqual(frame.size, (540, 960))
                for xy in [(0, 0), (539, 959), (270, 480)]:
                    self.assertGreater(frame.getpixel(xy)[0], 210)

    def test_legacy_rotation_follows_each_sentence(self):
        bank = json.loads((Path(__file__).resolve().parents[1] / 'channels/uriel/scripts.json').read_text())
        script = next(s for s in bank if s['id'] == 'u-046')
        plan = resolve(script, list(zip(script['visuals'], script['photos'])))
        self.assertEqual(plan[0][1]['query'], 'airport cargo')
        self.assertEqual(plan[1][1]['query'], 'jewelry')
        self.assertEqual(plan[6][1]['query'], 'courthouse')
        self.assertEqual(plan[8][1]['query'], 'cinema')

    def test_every_multiword_query_has_same_subject_alternates(self):
        from channels.uriel.visual_plan import _with_alternates
        bank = json.loads((Path(__file__).resolve().parents[1] / 'channels/uriel/scripts.json').read_text())
        missing = sorted({p['query'] for s in bank for p in s.get('photos') or []
                          if p and p.get('source') != 'nasa' and ' ' in p.get('query', '')
                          and not _with_alternates(p).get('alternates')})
        self.assertEqual(missing, [])

    def test_dna_collection_story_is_not_held_by_legacy_wording(self):
        bank = json.loads((Path(__file__).resolve().parents[1] / 'channels/uriel/scripts.json').read_text())
        script = next(s for s in bank if s['id'] == 'u-056')
        plan = resolve(script, list(zip(script['visuals'], script['photos'])))
        for index in (1, 3, 6):
            self.assertTrue(plan[index][1].get('alternates'), plan[index][1])
        from channels.uriel.visual_plan import _with_alternates
        self.assertEqual(_with_alternates({'query': 'evidence bags'})['alternates'], ['evidence', 'forensic', 'laboratory'])
        self.assertEqual(_with_alternates({'query': 'crime scene investigator suit'})['alternates'],
                         ['crime scene', 'forensic', 'police'])
        # Alternates never loosen the strict check: an unrelated label is still refused.
        with patch.object(visuals._PHOTO_STATE, 'strict_subject', True, create=True):
            self.assertFalse(visuals._candidate_matches('forensic', 'A beach at sunset'))
            self.assertTrue(visuals._candidate_matches('forensic', 'Forensic scientist at work'))

    def test_unrelated_stock_result_rejected_only_for_uriel(self):
        with patch.object(visuals._PHOTO_STATE, 'strict_subject', True, create=True):
            self.assertFalse(visuals._candidate_matches('airport cargo', 'People at a beach'))
            self.assertFalse(visuals._candidate_matches('airport cargo', 'An airport lobby'))
            self.assertTrue(visuals._candidate_matches('airport cargo', 'Cargo containers at an airport'))
        with patch.object(visuals._PHOTO_STATE, 'strict_subject', False, create=True):
            self.assertTrue(visuals._candidate_matches('airport cargo', ''))

    def test_fingerprint_story_ridges_are_not_court_records_or_magnifying_glasses(self):
        bank = json.loads((Path(__file__).resolve().parents[1] / 'channels/uriel/scripts.json').read_text())
        script = next(s for s in bank if s['id'] == 'u-041')
        plan = resolve(script, list(zip(script['visuals'], script['photos'])))
        self.assertEqual([p['query'] for _, p in plan],
                         ['fingerprint'] * 7 + ['computer', 'fingerprint'])
        self.assertEqual(plan[3][1]['query'], 'fingerprint')

    def test_database_millions_are_not_money_in_other_legacy_stories(self):
        sentence = 'Computer databases search millions of records.'
        plan = [('Computer', {'source': 'stock', 'query': 'computer'})] * 6
        script = {'title': 'How examiners search records', 'sentences': [sentence] * 6}
        self.assertEqual([p['query'] for _, p in resolve(script, plan)], ['computer'] * 6)
        script['sentences'] = ['The thieves stole millions of dollars.'] * 6
        self.assertEqual(resolve(script, plan)[0][1]['query'], 'banknotes')

    def test_investigation_query_is_a_concrete_subject_not_court_records(self):
        script = {'title': 'An investigation', 'sentences': ['Police investigators questioned witnesses.'] * 6}
        plan = [('Old', {'source': 'stock', 'query': 'court records'})] * 6
        self.assertEqual(resolve(script, plan)[0][1]['query'], 'police')

    def test_curated_fingerprint_plans_are_preserved(self):
        script = {'title': 'Why fingerprints are unique', 'sentences': ['Fingerprint evidence.'] * 6}
        plan = [('Reviewed', {'source': 'stock', 'query': q})
                for q in ['fingerprint', 'laboratory', 'computer', 'microscope', 'hand', 'scanner']]
        self.assertEqual(resolve(script, plan), plan)

    def test_fingerprint_metadata_still_rejects_unrelated_photos(self):
        with patch.object(visuals._PHOTO_STATE, 'strict_subject', True, create=True):
            self.assertTrue(visuals._candidate_matches('fingerprint', 'A fingerprint on glass'))
            self.assertFalse(visuals._candidate_matches('fingerprint', 'Court documents and a magnifying glass'))
            self.assertFalse(visuals._candidate_matches('computer', 'Banknotes and dollar bills'))

    def test_missing_scene_never_holds_unrelated_picture_for_uriel(self):
        script = {'id': 'u-test', 'title': 'T', 'sentences': ['Airport.', 'Prison.'],
                  'photos': [{'source': 'stock', 'query': q} for q in ['airport', 'prison']]}
        def fetch(photo, dst, used):
            if photo['query'] == 'prison':
                return None
            dst.write_bytes(b'test'); return 'stock'
        with tempfile.TemporaryDirectory() as tmp, patch.object(visuals, '_pregenerated', return_value=None), \
                patch.object(visuals, 'find_photo', side_effect=fetch), \
                patch.object(visuals.quality, 'check_image', return_value=(True, '')):
            with self.assertRaisesRegex(RuntimeError, 'Uriel scenes 2'):
                visuals.illustrate(script, Path(tmp), 0, {'channel_name': 'Uriel.', 'real_images_only': True})

    def test_facial_recognition_story_shows_faces_computers_police_and_crowds(self):
        bank = json.loads((Path(__file__).resolve().parents[1] / 'channels/uriel/scripts.json').read_text())
        script = next(s for s in bank if s['id'] == 'u-043')
        plan = resolve(script, list(zip(script['visuals'], script['photos'])))
        self.assertEqual([p['query'] for _, p in plan],
                         ['portrait', 'computer', 'computer', 'portrait', 'portrait', 'portrait',
                          'police', 'police', 'crowd', 'portrait'])
        self.assertEqual(plan[0][1]['alternates'], ['face', 'person'])

    def test_alternate_is_used_only_after_precise_query_misses_and_stays_strict(self):
        searched = []
        def source(query):
            searched.append(query)
            return [('https://example.test/face.jpg', 'credit')] if query == 'face' else []
        photo = {'source': 'stock', 'query': 'portrait', 'alternates': ['face', 'person']}
        with tempfile.TemporaryDirectory() as tmp, patch.object(visuals, '_pexels', source), \
                patch.object(visuals, '_unsplash', source), patch.object(visuals, '_pixabay', source), \
                patch.object(visuals, 'PHOTO_CACHE', Path(tmp) / 'cache'), \
                patch.object(visuals, '_valid_image', return_value=True), \
                patch.object(visuals.urllib.request, 'urlopen') as opened:
            opened.return_value.__enter__.return_value.read.return_value = b'jpg'
            self.assertEqual(visuals.find_photo(photo, Path(tmp) / 'out.jpg', set()), 'credit')
        self.assertEqual(searched, ['portrait'] * 3 + ['face'])
        with patch.object(visuals._PHOTO_STATE, 'strict_subject', True, create=True):
            self.assertFalse(visuals._candidate_matches('face', 'Banknotes on a table'))

    def test_legacy_multiword_query_gets_same_subject_alternates_only(self):
        script = {'title': 'A story', 'sentences': ['Nothing here.'] * 6}
        plan = [('Old', {'source': 'stock', 'query': 'facial recognition screen'})] * 6
        self.assertEqual(resolve(script, plan)[0][1]['alternates'], ['face', 'portrait'])
        plan = [('Old', {'source': 'stock', 'query': 'parachute'})] * 6
        self.assertNotIn('alternates', resolve(script, plan)[0][1])
