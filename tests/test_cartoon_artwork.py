import copy
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from PIL import Image
from src.cartoon_artwork import generation_plan, generate, MODEL
from src.cartoon_production import digest
from src.util import ROOT, load_json, save_json


class ArtworkTests(unittest.TestCase):
    def setUp(self):
        self.manifest = copy.deepcopy(load_json(ROOT / "channels/pipnpop/production/S01E01/episode.json"))

    def test_backgrounds_do_not_require_new_character_designs(self):
        plan = generation_plan(self.manifest, Path("/tmp/workspace"), "bg_valley")
        self.assertEqual(plan["references"], [])
        self.assertEqual(plan["output"], "assets/bg_valley-draft.png")
        self.assertEqual(plan["model"], MODEL)
        self.assertFalse(plan["approved"])

    def test_approved_artwork_never_regenerated(self):
        asset = next(a for a in self.manifest["assets"] if a["id"] == "bg_valley")
        asset["approved"] = True
        with self.assertRaisesRegex(ValueError, "locked"):
            generation_plan(self.manifest, Path("/tmp/workspace"), "bg_valley")

    def test_characters_and_storyboards_require_approved_identity(self):
        for identifier in ("character_pip", "intro_frame_02"):
            with self.subTest(identifier=identifier), self.assertRaisesRegex(ValueError, "reference"):
                generation_plan(self.manifest, Path("/tmp/workspace"), identifier)

    def test_reference_approval_bound_to_content_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            image = base / "pip.png"
            Image.new("RGB", (32, 32), "green").save(image)
            asset = next(a for a in self.manifest["assets"] if a["id"] == "character_pip")
            asset["reference"] = {"path": "pip.png", "sha256": digest(image), "approved": True}
            self.assertEqual(generation_plan(self.manifest, base, "character_pip")["references"], [str(image)])
            Image.new("RGB", (32, 32), "red").save(image)
            with self.assertRaisesRegex(ValueError, "changed"):
                generation_plan(self.manifest, base, "character_pip")

    def test_unsafe_asset_ids_rejected(self):
        with self.assertRaises(ValueError):
            generation_plan(self.manifest, Path("/tmp/workspace"), "../../secrets")

    def test_draft_generation_records_provenance_without_approval(self):
        # Mock inference only: this verifies real file/manifest handoff, not model art quality.
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            save_json(base / "episode.json", self.manifest)
            pipeline = MagicMock(return_value=SimpleNamespace(images=[Image.new("RGB", (768, 512), "green")], nsfw_content_detected=[False]))
            with patch("src.cartoon_artwork.load_pipeline", return_value=pipeline), patch.dict("sys.modules", {"torch": MagicMock()}):
                output = generate(self.manifest, base, "bg_valley", 42)
            self.assertTrue(output.is_file())
            with Image.open(output) as image:
                self.assertEqual(image.size, (3072, 2048))
            saved = load_json(base / "episode.json")
            asset = next(a for a in saved["assets"] if a["id"] == "bg_valley")
            self.assertFalse(asset["approved"])
            self.assertFalse(asset["license_reviewed"])
            self.assertEqual(asset["sha256"], digest(output))
            self.assertEqual(load_json(output.with_suffix(".generation.json"))["seed"], 42)

    def test_rejected_content_not_saved(self):
        with tempfile.TemporaryDirectory() as folder:
            pipeline = MagicMock(return_value=SimpleNamespace(images=[Image.new("RGB", (32, 32))], nsfw_content_detected=[True]))
            with patch("src.cartoon_artwork.load_pipeline", return_value=pipeline), patch.dict("sys.modules", {"torch": MagicMock()}):
                with self.assertRaisesRegex(ValueError, "Safety checker"):
                    generate(self.manifest, Path(folder), "bg_valley")
            self.assertFalse((Path(folder) / "assets/bg_valley-draft.png").exists())


if __name__ == "__main__":
    unittest.main()