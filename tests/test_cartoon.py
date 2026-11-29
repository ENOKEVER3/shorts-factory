import copy
import unittest

from src.cartoon import BASE, validate_directory
from src.util import load_json


class CartoonDirectoryTest(unittest.TestCase):
    def setUp(self):
        self.cfg = load_json(BASE / "config.json")
        self.manifest = load_json(BASE / "episodes.json")

    def test_five_minute_target(self):
        self.assertEqual(self.cfg["target_duration_seconds"], 300)
        cfg = {**self.cfg, "target_duration_seconds": 60}
        self.assertIn("Episodes target five minutes (300 seconds).", validate_directory(cfg, self.manifest))

    def test_fifty_seasons(self):
        self.assertEqual(self.cfg["season_count"], 50)
        cfg = {**self.cfg, "season_count": 51}
        self.assertIn("The directory supports seasons 1 through 50.", validate_directory(cfg, self.manifest))

    def test_normal_season_twelve_episodes(self):
        self.assertEqual(self.cfg["default_episodes_per_season"], 12)
        self.assertEqual(len(self.manifest["seasons"][0]["episodes"]), 12)

    def test_special_season_sizes(self):
        self.assertEqual(self.cfg["allowed_episodes_per_season"], [12, 15, 22])
        cfg = {**self.cfg, "allowed_episodes_per_season": [12, 20]}
        self.assertIn("Only 12, 15 or 22 episodes are allowed per season.", validate_directory(cfg, self.manifest))

    def test_directory_valid_and_duplicate_rejected(self):
        self.assertEqual(validate_directory(self.cfg, self.manifest), [])
        invalid = copy.deepcopy(self.manifest)
        invalid["seasons"].append(invalid["seasons"][0])
        self.assertIn("Duplicate episode: S01E01.", validate_directory(self.cfg, invalid))

    def test_channel_isolation(self):
        self.assertEqual(self.cfg["expected_channel_id"], "UCWh0qTM8cB4rHugjUts37kA")
        self.assertEqual(self.cfg["secrets"]["refresh_token"], "PIPPOP_YT_REFRESH_TOKEN")
        self.assertFalse(self.cfg["publishing_enabled"])
        self.assertEqual(load_json(BASE / "scripts.json"), [])

    def test_child_audience_required(self):
        cfg = {**self.cfg, "made_for_kids": False}
        self.assertIn("Children's episodes must be marked made for kids.", validate_directory(cfg, self.manifest))


if __name__ == "__main__":
    unittest.main()