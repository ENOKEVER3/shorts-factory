import unittest

from src.cartoon_storyboard import layout_dialogue


class LayoutDialogue(unittest.TestCase):
    def test_lines_fit_inside_scene_in_order(self):
        offsets = layout_dialogue({"id": "s", "duration": 22.5}, [8.0, 5.0, 4.0])
        self.assertEqual(offsets, sorted(offsets))
        self.assertLessEqual(offsets[-1] + 4.0, 22.5)

    def test_dialogue_longer_than_scene_fails_closed(self):
        with self.assertRaises(ValueError):
            layout_dialogue({"id": "s", "duration": 5}, [3.0, 3.0])
