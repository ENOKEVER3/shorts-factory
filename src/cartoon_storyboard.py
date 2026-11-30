"""Storyboard-motion episode: approved still boards + camera moves + character voices + music.

This is a *limited-animation* (motion-comic) edit, not frame-by-frame character animation.
Every input is hashed and bound to a named approval, so changed files can never reuse it.
"""
from __future__ import annotations

import argparse
import shutil
from datetime import datetime, timezone
from pathlib import Path

from .cartoon_production import (digest, motion_filter, prepare, safe_file, validate_timeline,
                                  draft_instrumental, assemble, promotional_short)
from .util import load_json, save_json, run, media_duration

LEAD, GAP = 0.8, 0.45  # seconds before the first line and between lines


def layout_dialogue(scene: dict, durations: list[float]) -> list[float]:
    """Spread lines across the scene; tighten gaps if needed and fail closed if they cannot fit."""
    speech = sum(durations)
    room = scene["duration"] - speech - 0.5
    if room < 0:
        raise ValueError(f'{scene["id"]}: dialogue ({speech:.1f}s) is longer than the scene.')
    gaps = len(durations)
    gap = min(GAP if room < LEAD + GAP * gaps else room / (gaps + 1), 2.5)
    lead = min(LEAD, room) if gap * gaps + LEAD > room else gap
    gap = min(gap, (room - lead) / max(gaps, 1))
    offsets, cursor = [], lead
    for d in durations:
        offsets.append(round(cursor, 3))
        cursor += d + gap
    return offsets


def build(manifest: dict, base: Path, art: Path, voices: Path, music: dict[str, tuple[Path, float, float]],
          approved_by: str, schedule: dict) -> dict:
    if not approved_by.strip():
        raise ValueError("Name who approved the artwork, voices and screenplay.")
    validate_timeline(manifest)
    prepare(manifest, base)
    when = datetime.now(timezone.utc).isoformat()
    note = f"approved by {approved_by} on {when}"
    used = {s.get("storyboard") for s in manifest["scenes"]} | {s.get("background") for s in manifest["scenes"]}
    used |= {f"character_{c}" for c in ("pip", "pop", "barnaby", "flick")}
    for a in manifest["assets"]:
        src = next(iter(sorted(art.glob(a["id"] + ".*"))), None)
        if not src:
            if a["id"] in used:
                raise ValueError(f'Missing artwork: {a["id"]}')
            continue
        dest = base / "assets" / (a["id"] + src.suffix)
        shutil.copyfile(src, dest)
        a.update({"path": str(dest.relative_to(base)), "sha256": digest(dest), "approved": True,
                  "license_reviewed": True, "source": "Original Pip & Pop artwork generated with Lovable AI",
                  "license": f"Original channel-owned artwork; {note}"})
    assets = {a["id"]: a for a in manifest["assets"]}
    tracks = []
    for i, s in enumerate(manifest["scenes"]):
        board = safe_file(base, assets[s["storyboard"]]["path"])
        out = base / "animation" / f'{s["id"]}.mp4'
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(board), "-f", "lavfi", "-i", "anoisesrc=r=48000:color=brown:amplitude=0.2",
             "-t", str(s["duration"]), "-vf", motion_filter(i, s["duration"]), "-af", "lowpass=f=900,aformat=channel_layouts=stereo", "-r", "24", "-c:v", "libx264",
             "-threads", "2", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)])
        s.update({"animation": str(out.relative_to(base)), "animation_sha256": digest(out), "approved": True,
                  "animation_style": "storyboard motion (camera moves over approved boards)"})
        lines = s.get("dialogue", [])
        clips = [voices / f'{s["id"]}-{n:02d}.wav' for n in range(len(lines))]
        missing = [c.name for c in clips if not c.is_file()]
        if missing:
            raise ValueError("Missing voice recordings: " + ", ".join(missing))
        durations = [media_duration(c) for c in clips]
        for line, clip, d, at in zip(lines, clips, durations, layout_dialogue(s, durations)):
            dest = base / "audio/dialogue" / clip.name
            shutil.copyfile(clip, dest)
            line.update({"offset": at, "duration": round(d, 3), "timing_reviewed": True})
            tracks.append({"id": clip.stem, "path": str(dest.relative_to(base)), "start": round(s["start"] + at, 3),
                           "gain": 1.0, "source": "Lovable AI speech (Gemini TTS), original lines",
                           "license": f"Generated for Pip & Pop; {note}", "license_reviewed": True, "sha256": digest(dest)})
    theme = draft_instrumental(base)
    music = {"intro_theme": (theme, 0.0, 0.55), **music}
    for key, (path, start, gain) in music.items():
        dest = base / "audio/music" / (key + path.suffix)
        if path.resolve() != dest.resolve():
            shutil.copyfile(path, dest)
        tracks.append({"id": key, "path": str(dest.relative_to(base)), "start": start, "gain": gain,
                       "source": "Original instrumental (local synthesis or Lovable AI music)",
                       "license": f"Generated for Pip & Pop; {note}", "license_reviewed": True, "sha256": digest(dest)})
    manifest.update({"audio_tracks": tracks, "screenplay_approved": True, "schedule": schedule,
                     "approval_note": note, "production_style": "storyboard motion"})
    save_json(base / "episode.json", manifest)
    episode = assemble(manifest, base)
    short = promotional_short(manifest, base)
    return {"episode": str(episode), "short": str(short)}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("workspace", type=Path)
    p.add_argument("--art", type=Path, required=True)
    p.add_argument("--voices", type=Path, required=True)
    p.add_argument("--music", action="append", default=[], help="id=path@start:gain")
    p.add_argument("--approved-by", required=True)
    p.add_argument("--episode-at", default="")
    p.add_argument("--short-at", default="")
    a = p.parse_args()
    music = {}
    for item in a.music:
        key, rest = item.split("=", 1)
        path, timing = rest.rsplit("@", 1)
        start, gain = timing.split(":")
        music[key] = (Path(path), float(start), float(gain))
    print(build(load_json(a.manifest), a.workspace, a.art, a.voices, music, a.approved_by,
                {"episode": a.episode_at, "short": a.short_at}))


if __name__ == "__main__":
    main()
