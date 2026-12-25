"""NASA publishes no 'medium' size for some pictures; the same picture must still download."""
import io
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from src import visuals


def _jpeg() -> bytes:
    import random
    rnd = random.Random(7)
    im = Image.new("RGB", (640, 640))
    im.putdata([(rnd.randrange(256), rnd.randrange(256), rnd.randrange(256)) for _ in range(640 * 640)])
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return buf.getvalue()


class NasaSizeFallbackTest(unittest.TestCase):
    MEDIUM = "https://images-assets.nasa.gov/image/X1/X1~medium.jpg"

    def test_missing_medium_size_falls_back_to_the_same_picture(self):
        asked = []

        def opener(req, timeout=None):
            asked.append(req.full_url)
            if "~orig." not in req.full_url:
                raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", {}, None)
            return io.BytesIO(_jpeg())

        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(visuals, "PHOTO_CACHE", Path(tmp) / "cache"), \
                patch.object(visuals, "_nasa", return_value=[(self.MEDIUM, "credit")]), \
                patch.object(visuals.urllib.request, "urlopen", side_effect=opener):
            visuals._PHOTO_STATE.documentary = False
            dst = Path(tmp) / "out.jpg"
            credit = visuals.find_photo({"source": "nasa", "query": "ozone hole"}, dst, set())
            self.assertEqual(credit, "credit")
            self.assertTrue(visuals._valid_image(dst))
        self.assertEqual([u.rsplit("~", 1)[1] for u in asked], ["medium.jpg", "large.jpg", "orig.jpg"])

    def test_other_sources_are_asked_once(self):
        self.assertEqual(visuals._size_links("https://images.pexels.com/a~medium.jpg"),
                         ["https://images.pexels.com/a~medium.jpg"])


if __name__ == "__main__":
    unittest.main()
