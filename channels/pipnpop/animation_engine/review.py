"""Approval gate: full-episode rendering waits for an approved benchmark scene.

Approval binds to the SHA-256 of the rendered MP4 file, so regenerating
the benchmark clip invalidates approval until reviewed again.
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path

def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def approve(state_file: Path, scene_id: str, clip_path: Path, reviewer: str = "Dean") -> None:
    data = json.loads(state_file.read_text()) if state_file.is_file() else {}
    data[scene_id] = {
        "approved": True,
        "reviewer": reviewer,
        "sha256": file_sha256(clip_path),
        "filename": clip_path.name,
    }
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(data, indent=2))

def is_approved(state_file: Path, scene_id: str, clip_path: Path) -> bool:
    if not (state_file.is_file() and clip_path.is_file()):
        return False
    data = json.loads(state_file.read_text()).get(scene_id, {})
    return data.get("approved") is True and data.get("sha256") == file_sha256(clip_path)

def full_episode_allowed(state_file: Path, benchmark_clips_dir: Path) -> bool:
    s2 = benchmark_clips_dir / "scene_02.mp4"
    return is_approved(state_file, "scene_02", s2)
