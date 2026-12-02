"""Split episode scenes into model-length shots locked to dialogue timing."""
from __future__ import annotations
from typing import Any

WPM = 130.0

def estimate_line_duration(text: str) -> float:
    words = len(text.strip().split())
    return max(1.2, round((words / WPM) * 60.0, 2))

def dialogue_timeline(scene: dict[str, Any], measured: dict[str, float] | None = None) -> list[dict[str, Any]]:
    measured = measured or {}
    cur = 0.5
    res: list[dict[str, Any]] = []
    for idx, d in enumerate(scene.get("dialogue", [])):
        key = f"{scene['id']}:{idx}"
        dur = measured.get(key, estimate_line_duration(d.get("text", "")))
        res.append({
            "index": idx,
            "character": d.get("character", ""),
            "text": d.get("text", ""),
            "start": round(cur, 2),
            "end": round(cur + dur, 2),
            "duration": dur,
        })
        cur += dur + 0.3
    return res

def plan_scene(
    scene: dict[str, Any],
    max_clip_seconds: float = 5.0,
    measured: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    scene_dur = float(scene.get("duration", 30))
    timeline = dialogue_timeline(scene, measured)

    cuts: set[float] = {0.0, scene_dur}
    for line in timeline:
        if line["start"] < scene_dur:
            cuts.add(line["start"])

    ordered = sorted(cuts)
    refined: list[float] = []
    for i in range(len(ordered) - 1):
        a, b = ordered[i], ordered[i + 1]
        refined.append(a)
        while b - a > max_clip_seconds:
            a += max_clip_seconds
            refined.append(round(a, 2))
    refined.append(scene_dur)

    all_chars = sorted({d["character"] for d in scene.get("dialogue", []) if d.get("character")})
    shots: list[dict[str, Any]] = []
    for idx in range(len(refined) - 1):
        t0, t1 = refined[idx], refined[idx + 1]
        speaking = [l for l in timeline if not (l["end"] <= t0 or l["start"] >= t1)]
        spk_char = speaking[0]["character"] if speaking else None
        spk_text = speaking[0]["text"] if speaking else ""
        shots.append({
            "shot_index": idx,
            "start": round(scene.get("start", 0) + t0, 2),
            "end": round(scene.get("start", 0) + t1, 2),
            "duration": round(t1 - t0, 2),
            "characters": all_chars,
            "speaking": spk_char,
            "dialogue_text": spk_text,
        })
    return shots
