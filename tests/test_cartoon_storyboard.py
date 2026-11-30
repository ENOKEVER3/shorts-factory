import pytest
from src.cartoon_storyboard import layout_dialogue


def test_lines_fit_inside_scene_in_order():
    scene = {"id": "s", "duration": 22.5}
    offsets = layout_dialogue(scene, [8.0, 5.0, 4.0])
    assert offsets == sorted(offsets)
    assert offsets[-1] + 4.0 <= 22.5


def test_dialogue_longer_than_scene_fails_closed():
    with pytest.raises(ValueError):
        layout_dialogue({"id": "s", "duration": 5}, [3.0, 3.0])
