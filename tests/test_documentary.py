import tempfile
import unittest
from pathlib import Path

from PIL import Image
from src import documentary, visuals
from unittest.mock import patch
import json
import hashlib


class DocumentaryTest(unittest.TestCase):
    def test_only_makokogw_real_photo_production_gets_new_presentation(self):
        self.assertTrue(documentary.enabled({'channel_name': 'MAKOKOGW', 'real_images_only': True}))
        self.assertTrue(documentary.enabled({'channel_name': 'Uriel.', 'real_images_only': True}))
        self.assertFalse(documentary.enabled({'channel_name': 'Uriel.', 'real_images_only': False}))
        self.assertFalse(documentary.enabled({'channel_name': 'Pip & Pop', 'real_images_only': True}))
        self.assertFalse(documentary.enabled({'channel_name': 'MAKOKOGW', 'real_images_only': False}))

    def test_uriel_profile_config_gets_photo_presentation(self):
        cfg = json.loads((Path(__file__).resolve().parents[1] / 'channels' / 'uriel' / 'config.json').read_text())
        self.assertTrue(documentary.enabled(cfg))

    def test_landscape_subject_edges_survive_portrait_preparation(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / 'source.png', Path(tmp) / 'prepared.jpg'
            image = Image.new('RGB', (800, 400), (20, 120, 40))
            image.paste((240, 20, 20), (0, 0, 80, 400))
            image.paste((20, 20, 240), (720, 0, 800, 400))
            image.save(source)
            original = source.read_bytes()
            documentary.prepare_photo(source, target, (540, 960))
            with Image.open(target) as result:
                self.assertEqual(result.size, (540, 960))
                left, right = result.getpixel((20, 403)), result.getpixel((520, 403))
                self.assertGreater(left[0], 200)
                self.assertGreater(right[2], 200)
            self.assertEqual(source.read_bytes(), original)

    def test_preparation_applies_photograph_exif_orientation(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / 'source.jpg', Path(tmp) / 'prepared.jpg'
            image = Image.new('RGB', (400, 800), (50, 130, 200))
            exif = image.getexif()
            exif[274] = 6
            image.save(source, exif=exif)
            documentary.prepare_photo(source, target, (540, 960))
            with Image.open(target) as result:
                self.assertEqual(result.size, (540, 960))
                self.assertIsNone(result.getexif().get(274))

    def test_blurry_candidate_is_skipped_for_next_matching_photo(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            urls = ['https://example.org/soft.jpg', 'https://example.org/sharp.jpg']
            for url in urls:
                Image.new('RGB', (800, 800), (100, 100, 100)).save(cache / (hashlib.sha256(url.encode()).hexdigest() + '.jpg'))
            visuals._PHOTO_STATE.documentary = True
            try:
                with patch.object(visuals, 'PHOTO_CACHE', cache), patch.object(visuals, '_valid_image', return_value=True), \
                        patch.object(visuals, '_nasa', return_value=[(urls[0], 'soft'), (urls[1], 'sharp')]), \
                        patch.object(visuals.quality, 'check_image', side_effect=[(False, 'blur'), (True, 'ok')]):
                    credit = visuals.find_photo({'source': 'nasa', 'query': 'Earth'}, cache / 'chosen.jpg', set())
                self.assertEqual(credit, 'sharp')
            finally:
                visuals._PHOTO_STATE.documentary = False


if __name__ == '__main__':
    unittest.main()