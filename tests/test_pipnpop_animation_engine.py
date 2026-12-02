import json
import tempfile
import unittest
from pathlib import Path

from channels.pipnpop.animation_engine import jobs, models, review, shots

EP = json.loads((jobs.PIPNPOP / "production" / "S01E01" / "episode.json").read_text())


class AnimationEngineTest(unittest.TestCase):
    def test_shots_cover_scene_without_gaps_or_overlong_clips(self):
        clip = models.clip_seconds("ltx-video-2b-distilled")
        scene = next(s for s in EP["scenes"] if s["id"] == "scene_02")
        plan = shots.plan_scene(scene, clip)
        self.assertAlmostEqual(sum(s["duration"] for s in plan), scene["duration"], places=1)
        self.assertTrue(all(s["duration"] <= clip + 0.01 for s in plan))

    def test_each_line_starts_a_shot(self):
        scene = next(s for s in EP["scenes"] if s["id"] == "scene_02")
        starts = {round(s["start"] - scene["start"], 2) for s in shots.plan_scene(scene, 5.0)}
        for line in shots.dialogue_timeline(scene):
            if line["start"] < scene["duration"]:
                self.assertIn(line["start"], starts)

    def test_measured_voice_overrides_estimate(self):
        scene = {"id": "x", "start": 0, "duration": 10, "dialogue": [{"character": "Pip", "text": "Hi"}]}
        self.assertEqual(shots.dialogue_timeline(scene, {"x:0": 4.0})[0]["end"], 4.0)

    def test_job_never_publishes_and_flags_unverified_model(self):
        job = jobs.build_job(EP, scene_ids=["scene_02"])
        self.assertFalse(job["publish"])
        self.assertTrue(any("not yet verified" in p for p in jobs.validate(job)))

    def test_full_episode_blocked_until_hash_matched_approval(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); clips = d / "clips"; clips.mkdir()
            clip = clips / "scene_02.mp4"; clip.write_bytes(b"v1")
            state = d / "review.json"
            self.assertFalse(review.full_episode_allowed(state, clips))
            review.approve(state, "scene_02", clip, "Dean")
            self.assertTrue(review.full_episode_allowed(state, clips))
            clip.write_bytes(b"v2")
            self.assertFalse(review.full_episode_allowed(state, clips))


if __name__ == "__main__":
    unittest.main()
