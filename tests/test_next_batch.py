import json
import unittest
from pathlib import Path

BANK = Path(__file__).resolve().parents[1] / "content" / "scripts_next.json"


class NextBatchTest(unittest.TestCase):
    """The refined batch must stay publishable: search phrasing, a hook up front, real photos only."""

    def setUp(self):
        self.scripts = json.loads(BANK.read_text())

    def test_batch_is_ten_scripts_with_unique_ids(self):
        self.assertEqual(len(self.scripts), 10)
        ids = [s["id"] for s in self.scripts]
        self.assertEqual(len(set(ids)), 10)
        self.assertTrue(all(i.startswith("n-") for i in ids))

    def test_every_title_is_a_search_phrase(self):
        for s in self.scripts:
            with self.subTest(title=s["title"]):
                self.assertRegex(s["title"], r"^(Why|What|How|Should|Would) ")
                self.assertNotIn("#", s["title"])
                self.assertFalse(s["title"].endswith((".", "?")), "a title must not trail punctuation")
                self.assertTrue(10 <= len(s["title"]) <= 90)

    def test_first_sentence_is_a_short_hook(self):
        for s in self.scripts:
            with self.subTest(script=s["id"]):
                hook = s["sentences"][0]
                self.assertLessEqual(len(hook.split()), 20, "the opening line must land in two seconds")

    def test_only_real_photo_sources_are_planned(self):
        allowed = {"nasa", "stock"}
        for s in self.scripts:
            with self.subTest(script=s["id"]):
                self.assertEqual(len(s["photos"]), len(s["sentences"]))
                for photo in s["photos"]:
                    self.assertIsInstance(photo, dict, "every sentence needs an explicit photo plan")
                    self.assertIn(photo["source"], allowed)
                    self.assertTrue(photo["query"].strip())

    def test_no_script_ends_on_a_follow_or_subscribe_ask(self):
        for s in self.scripts:
            with self.subTest(script=s["id"]):
                last = s["sentences"][-1].lower()
                self.assertNotIn("subscribe", last)
                self.assertNotIn("follow", last)

    def test_retired_themes_stay_banked_but_cannot_post(self):
        cfg = json.loads((BANK.parents[1] / "config.json").read_text())
        from src import content
        active = {s['id'] for s in content.allowed_scripts(cfg)}
        for s in self.scripts:
            with self.subTest(script=s["id"]):
                if s['theme'] not in cfg['themes']:
                    self.assertNotIn(s['id'], active)
                else:
                    self.assertTrue(content._valid(s))


if __name__ == "__main__":
    unittest.main()
