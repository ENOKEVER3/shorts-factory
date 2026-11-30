"""Local, free cartoon preparation. Static artwork is NEVER a finished animation."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import struct
import subprocess
import wave
from pathlib import Path

from .util import load_json, save_json, run, media_duration

CHARACTERS = ("Pip", "Pop", "Barnaby", "Flick")
SCENE_RE = re.compile(r'SCENE\s+(\d+)\s+[—-]\s+(.+?)\s*\((\d+):(\d+)\s*[-–]\s*(\d+):(\d+)\)', re.I)


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_file(base: Path, relative: str) -> Path:
    path = (base / relative).resolve()
    if not path.is_relative_to(base.resolve()):
        raise ValueError("Asset paths must stay inside the episode workspace.")
    return path


def parse_screenplay(text: str, code: str = "S01E01") -> dict:
    if not re.fullmatch(r"S\d{2}E\d{2}", code):
        raise ValueError("Use an episode code such as S01E01.")
    matches = list(SCENE_RE.finditer(text))
    if not matches:
        raise ValueError("Use SCENE 1 — LOCATION (0:00 - 0:25) headings.")
    scenes = []
    for i, match in enumerate(matches):
        body = text[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)]
        start = int(match[3]) * 60 + int(match[4])
        end = int(match[5]) * 60 + int(match[6])
        dialogue = []
        for dm in re.finditer(r'\*\*(PIP|POP|BARNABY|FLICK)\*\*\s*\n(?:\([^\n]+\)\s*\n)?([^\n]+)', body):
            dialogue.append({"character": dm[1].title(), "text": dm[2].strip().strip('*'), "offset": 0, "timing_reviewed": False})
        scenes.append({"id": f"scene_{int(match[1]):02d}", "title": match[2].strip(),
                       "start": start, "duration": end - start,
                       "characters": [c for c in CHARACTERS if re.search(r'\b' + c + r'\b', body, re.I)],
                       "dialogue": dialogue, "instructions": body.strip(),
                       "background": "", "storyboard": "", "animation": "", "approved": False,
                       "camera": re.findall(r'\[([^\]\n]*(?:SHOT|PAN|CAMERA|CUT)[^\]\n]*)\]', body),
                       "audio": re.findall(r'\*\*(?:MUSIC CUE[^*]*|SFX):?\*\*\s*([^\n]+)', body),
                       "promo_score": 0, "promo_start": 0, "promo_duration": 35,
                       "focal_x": 0.5, "spoiler": False})
    manifest = {"version": 1, "code": code, "title": "The Lost Star" if code == "S01E01" else code,
                "target_duration": 300, "intro_duration": 30, "intro_included": False,
                "screenplay_approved": False, "assets": [], "scenes": scenes, "audio_tracks": [],
                "promo": {"duration": 35, "scene_id": "", "mode": "fit", "cta": "Watch the full adventure on @pipnpopkids"},
                "schedule": {"episode": "", "short": ""}}
    validate_timeline(manifest)
    return manifest


def validate_timeline(manifest: dict) -> float:
    cursor = 0.0
    seen = set()
    for scene in manifest["scenes"]:
        if scene["id"] in seen or scene["duration"] <= 0 or abs(scene["start"] - cursor) > 0.05:
            raise ValueError("Scene IDs must be unique and timing contiguous with positive durations.")
        seen.add(scene["id"])
        cursor += scene["duration"]
    if abs(cursor - 300) > 5:
        raise ValueError(f"Episode must target five minutes including intro/outro; timeline is {cursor:.1f}s.")
    return cursor


def validate_assets(manifest: dict, base: Path) -> None:
    required = [f"character_{c.lower()}" for c in CHARACTERS]
    assets = {a["id"]: a for a in manifest["assets"]}
    for scene in manifest["scenes"]:
        required.extend([scene.get("background", ""), scene.get("storyboard", "")])
    for key in required:
        a = assets.get(key)
        if not a or not a.get("approved") or not a.get("license_reviewed") or not a.get("license") or not a.get("source"):
            raise ValueError(f"Missing approved/licence-reviewed asset: {key or 'scene background/storyboard'}")
        file = safe_file(base, a["path"])
        if not file.is_file() or digest(file) != a.get("sha256"):
            raise ValueError(f"Asset changed or missing: {key}")


def prepare(manifest: dict, base: Path) -> None:
    validate_timeline(manifest)
    base.mkdir(parents=True, exist_ok=True)
    save_json(base / "episode.json", manifest)
    for folder in ("assets", "storyboards", "audio/dialogue", "audio/music", "audio/sfx", "animation", "projects", "exports"):
        (base / folder).mkdir(parents=True, exist_ok=True)
    with (base / "timeline.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["scene", "start_seconds", "duration_seconds", "frames_24fps", "characters", "background", "instructions"])
        for s in manifest["scenes"]:
            writer.writerow([s["id"], s["start"], s["duration"], round(s["duration"] * 24), ', '.join(s["characters"]), s["background"], s["instructions"]])
            save_json(base / "projects" / f'{s["id"]}-animation-plan.json', {
                "scene": s["id"], "frames": round(s["duration"] * 24), "fps": 24,
                "resolution": [1920, 1080], "layers": ["background", *s["characters"], "props", "effects"],
                "instructions": s["instructions"], "camera": s.get("camera", []), "dialogue": s.get("dialogue", [])})
    (base / "OPEN_TOONZ_README.md").write_text(
        "# Manual animation handoff\nCreate an OpenToonz project at 1920×1080, 24 fps. Import approved PNG artwork as levels; "
        "keep Krita .kra originals and your editable .tnz files in projects/. The JSON plans are instructions, NOT native OpenToonz rigs or .tnz files.\n"
        "Use timeline.csv for frame counts. Keyframe character/camera motion, mouth substitutions and acting yourself. "
        "Export each scene as animation/scene_XX.mp4 without padding or retiming. Review lip-sync and scene continuity.\n"
        "Dialogue offsets are provisional until manually timed. Kokoro is temporary speech, not a singing child chorus. "
        "The draft intro is a synthesized instrumental, not a final performed theme.\n")


def select_moment(manifest: dict) -> dict:
    candidates = []
    for s in manifest["scenes"]:
        duration = float(s.get("promo_duration", 35))
        offset = float(s.get("promo_start", 0))
        if s.get("spoiler") or s["duration"] - offset < duration or not 30 <= duration <= 45:
            continue
        hints = len(re.findall(r'chase|surprise|SNATCH|CREAK|bridge|unexpected|laugh|mistake', s.get("instructions", ""), re.I))
        candidates.append((float(s.get("promo_score", 0)) + hints, s, duration, offset))
    requested = manifest.get("promo", {}).get("scene_id")
    if requested:
        candidates = [c for c in candidates if c[1]["id"] == requested]
    if not candidates:
        raise ValueError("Select a non-spoiler scene with a 30–45 second window inside its duration.")
    _, scene, duration, offset = max(candidates, key=lambda c: c[0])
    return {"episode_code": manifest["code"], "scene_id": scene["id"], "start": scene["start"] + offset,
            "duration": duration, "end": scene["start"] + offset + duration,
            "focal_x": scene.get("focal_x", 0.5), "full_episode_url": "", "short_url": "", "status": "draft"}


def probe_video(path: Path, duration: float, width: int, height: int) -> None:
    data = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]))
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), {})
    if (v.get("width"), v.get("height"), v.get("codec_name")) != (width, height, "h264"):
        raise ValueError("Export must be H.264 with the expected dimensions.")
    if not any(s["codec_type"] == "audio" and s.get("codec_name") == "aac" for s in data["streams"]):
        raise ValueError("Export needs an AAC audio track.")
    if abs(float(data["format"]["duration"]) - duration) > 0.5:
        raise ValueError("Export duration does not match the approved timeline.")
    numerator, _, denominator = str(v.get("avg_frame_rate", "0/1")).partition("/")
    if abs(float(numerator) / float(denominator or 1) - 24) > .1:
        raise ValueError("Animation export must be 24 fps.")
    result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"], capture_output=True, text=True)
    if result.returncode or result.stderr.strip():
        raise ValueError("Export contains decode errors.")
    analysis = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                               "-vf", "blackdetect=d=1:pix_th=0.04", "-af", "volumedetect", "-f", "null", "-"],
                              capture_output=True, text=True).stderr
    black = sum(float(s) for s in re.findall(r"black_duration:([\d.]+)", analysis))
    mean = re.search(r"mean_volume: (-?[\d.]+) dB", analysis)
    peak = re.search(r"max_volume: (-?[\d.]+) dB", analysis)
    if black > 2 or not mean or float(mean[1]) < -35 or not peak or float(peak[1]) > -.1:
        raise ValueError("Quality gate: blank footage, silent/quiet audio or clipping. Correct the export before approval.")


def motion_filter(index: int, seconds: float) -> str:
    """Gentle storybook camera move (push-in or pan) so draft boards are not static."""
    frames = max(1, round(seconds * 24))
    fit = "scale=2304:1296:force_original_aspect_ratio=increase,crop=2304:1296,"
    if index % 3 == 0:
        move = f"zoompan=z='1+0.12*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
    elif index % 3 == 1:
        move = f"zoompan=z=1.12:x='(iw-iw/zoom)*on/{frames}':y='ih/2-ih/zoom/2'"
    else:
        move = f"zoompan=z='1.12-0.12*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
    return fit + move + ":d=1:s=1920x1080:fps=24"


def render_animatic(manifest: dict, base: Path) -> Path:
    validate_timeline(manifest)
    assets = {a["id"]: a for a in manifest["assets"]}
    parts = []
    for i, s in enumerate(manifest["scenes"]):
        a = assets.get(s.get("storyboard"))
        if not a:
            raise ValueError(f'Import a storyboard for {s["id"]}.')
        part = base / "exports" / f"animatic-{i}.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(safe_file(base, a["path"])),
             "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(s["duration"]),
             "-vf", motion_filter(i, s["duration"]),
             "-r", "24", "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(part)])
        parts.append(part)
    silent = concat(parts, base / "exports" / "animatic-silent-draft.mp4")
    cues = load_json(base / "audio/dialogue-cues.json", [])
    tracks = manifest.get("audio_tracks", [])
    if not cues and not tracks:
        return silent
    inputs, filters, labels = [], [], ["[0:a]"]
    for i, cue in enumerate(cues, 1):
        path = safe_file(base, cue["path"])
        if not path.is_file() or digest(path) != cue.get("sha256"):
            raise ValueError("Dialogue draft changed or is missing; regenerate before preview.")
        scene = next((s for s in manifest["scenes"] if s["id"] == cue["scene"]), None)
        if not scene or cue["offset"] < 0 or cue["offset"] + cue["duration"] > scene["duration"]:
            raise ValueError("Review dialogue timing before making the voiced animatic.")
        ms = round((scene["start"] + cue["offset"]) * 1000)
        inputs += ["-i", str(path)]
        filters.append(f"[{i}:a]adelay={ms}|{ms}[voice{i}]")
        labels.append(f"[voice{i}]")
    for i, track in enumerate(tracks, len(cues) + 1):
        path = safe_file(base, track["path"])
        if not path.is_file() or digest(path) != track.get("sha256"):
            raise ValueError("Preview audio changed or is missing; reimport before animation.")
        start, gain = float(track.get("start", 0)), float(track.get("gain", .25))
        if not 0 <= start < 300 or not 0 <= gain <= 1:
            raise ValueError("Review preview audio timing and gain.")
        ms = round(start * 1000)
        inputs += ["-i", str(path)]
        filters.append(f"[{i}:a]adelay={ms}|{ms},volume={gain}[music{i}]")
        labels.append(f"[music{i}]")
    filters.append(''.join(labels) + f'amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[mix]')
    voiced = base / "exports/animatic-dialogue-draft.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(silent), *inputs, "-filter_complex", ';'.join(filters),
         "-map", "0:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", str(voiced)])
    return voiced


def concat(parts: list[Path], output: Path) -> Path:
    listing = output.with_suffix(".concat.txt")
    listing.write_text('\n'.join("file '" + str(p.resolve()).replace("'", "'\\''") + "'" for p in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac", str(output)])
    return output


def assemble(manifest: dict, base: Path) -> Path:
    duration = validate_timeline(manifest)
    if not manifest.get("screenplay_approved"):
        raise ValueError("Approve the screenplay and timing before final assembly.")
    validate_assets(manifest, base)
    parts = []
    for s in manifest["scenes"]:
        path = safe_file(base, s.get("animation", ""))
        if not s.get("approved") or not path.is_file() or digest(path) != s.get("animation_sha256"):
            raise ValueError(f'Approved animated export required: {s["id"]}')
        probe_video(path, s["duration"], 1920, 1080)
        parts.append(path)
    output = concat(parts, base / "exports" / "episode.mp4")
    tracks = manifest.get("audio_tracks", [])
    if tracks:
        inputs, filters, labels = [], [], ["[0:a]"]
        for i, track in enumerate(tracks, 1):
            p = safe_file(base, track["path"])
            if not track.get("license_reviewed") or not track.get("license") or digest(p) != track.get("sha256"):
                raise ValueError("Audio must have reviewed licence and unchanged content.")
            inputs += ["-i", str(p)]
            ms = round(float(track.get("start", 0)) * 1000)
            filters.append(f'[{i}:a]adelay={ms}|{ms},volume={float(track.get("gain", 0.25))}[a{i}]')
            labels.append(f"[a{i}]")
        filters.append(''.join(labels) + f'amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[mix]')
        mixed = base / "exports" / "episode-mixed.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(output), *inputs, "-filter_complex", ';'.join(filters),
             "-map", "0:v", "-map", "[mix]", "-c:v", "copy", "-c:a", "aac", str(mixed)])
        mixed.replace(output)
    probe_video(output, duration, 1920, 1080)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(output), "-vn", "-c:a", "pcm_s16le", str(base / "exports/final-mix.wav")])
    run(["ffmpeg", "-y", "-v", "error", "-ss", "35", "-i", str(output), "-frames:v", "1", str(base / "exports/thumbnail.png")])
    save_json(base / "exports/render.json", {"episode_sha256": digest(output), "manifest_sha256": digest(base / "episode.json"), "duration": duration})
    return output


def promotional_short(manifest: dict, base: Path) -> Path:
    source = base / "exports/episode.mp4"
    report = load_json(base / "exports/render.json", {})
    if digest(source) != report.get("episode_sha256") or digest(base / "episode.json") != report.get("manifest_sha256"):
        raise ValueError("Assemble the current approved episode before extracting its Short.")
    moment = select_moment(manifest)
    probe_video(source, validate_timeline(manifest), 1920, 1080)
    # Fit protects the whole cast; optional focal crop needs manual composition review.
    mode = manifest.get("promo", {}).get("mode", "fit")
    if mode == "crop":
        x = min(1, max(0, float(moment["focal_x"])))
        vf = f"crop=ih*9/16:ih:(iw-ow)*{x}:0,scale=1080:1920"
    else:
        # Whole cast stays visible; a blurred copy of the same frame fills the phone screen instead of black bars.
        vf = ("split[bg][fg];[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.08[b];"
              "[fg]scale=1080:-2[f];[b][f]overlay=(W-w)/2:(H-h)/2-160")
    cta = base / "exports/short-cta.txt"
    cta.write_text(f'{manifest["code"]} · {manifest["title"]}\nWatch the full adventure\non @pipnpopkids')
    # Text originates in a file, never interpolated into a filter expression.
    vf += f",drawtext=textfile='{cta.resolve()}':fontcolor=white:fontsize=56:borderw=4:bordercolor=black@0.6:line_spacing=12:x=(w-text_w)/2:y=220:enable='gte(t,{moment['duration']-5})'"
    output = base / "exports/promo-short.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(moment["start"]), "-i", str(source), "-t", str(moment["duration"]),
         "-vf", vf, "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", str(output)])
    probe_video(output, moment["duration"], 1080, 1920)
    moment.update({"source_sha256": digest(source), "short_sha256": digest(output)})
    save_json(base / "exports/promo.json", moment)
    # Only manually reviewed source-dialogue timing becomes captions.
    scene = next(s for s in manifest["scenes"] if s["id"] == moment["scene_id"])
    captions = []
    for line in scene.get("dialogue", []):
        at = scene["start"] + line.get("offset", 0) - moment["start"]
        if line.get("timing_reviewed") and 0 <= at < moment["duration"] and line.get("duration", 0) > 0:
            captions.append({"start": at, "end": min(at + line["duration"], moment["duration"]), "text": line["text"]})
    save_json(base / "exports/short-captions.json", captions)
    if captions:
        def stamp(seconds):
            milliseconds = round(seconds * 1000)
            return f'{milliseconds//3600000:02d}:{milliseconds//60000%60:02d}:{milliseconds//1000%60:02d},{milliseconds%1000:03d}'
        srt = base / "exports/short-captions.srt"
        srt.write_text('\n\n'.join(f'{i+1}\n{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}' for i, c in enumerate(captions)))
        captioned = base / "exports/promo-captioned.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", "promo-short.mp4", "-vf", "subtitles=short-captions.srt",
             "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-c:a", "copy", "promo-captioned.mp4"], cwd=base / "exports")
        captioned.replace(output)
        moment["short_sha256"] = digest(output)
        save_json(base / "exports/promo.json", moment)
    return output


def import_reviewed_file(manifest: dict, base: Path, kind: str, file: Path, identifier: str,
                         source: str, license: str, reviewed: bool) -> None:
    import shutil
    if not file.is_file():
        raise ValueError("Choose an existing file to import.")
    if kind == "scene":
        scene = next((s for s in manifest["scenes"] if s["id"] == identifier), None)
        if not scene:
            raise ValueError("Unknown scene ID.")
        destination = base / "animation" / (identifier + ".mp4")
        probe_video(file, scene["duration"], 1920, 1080)
        scene.update({"animation": str(destination.relative_to(base)), "animation_sha256": digest(file), "approved": reviewed})
    elif kind == "asset":
        asset = next((a for a in manifest["assets"] if a["id"] == identifier), None)
        if not asset or not source or not license:
            raise ValueError("Choose a known asset ID, source and licence.")
        destination = base / "assets" / (identifier + file.suffix)
        asset.update({"path": str(destination.relative_to(base)), "sha256": digest(file), "source": source,
                      "license": license, "license_reviewed": reviewed, "approved": reviewed})
    else:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", identifier) or not source or not license:
            raise ValueError("Audio requires a safe ID, source and licence.")
        destination = base / "audio" / (identifier + file.suffix)
        manifest["audio_tracks"] = [a for a in manifest.get("audio_tracks", []) if a.get("id") != identifier]
        manifest["audio_tracks"].append({"id": identifier, "path": str(destination.relative_to(base)), "start": 0,
                                         "gain": .25, "source": source, "license": license, "license_reviewed": reviewed, "sha256": digest(file)})
    destination.parent.mkdir(parents=True, exist_ok=True)
    if file.resolve() != destination.resolve():
        shutil.copyfile(file, destination)
    save_json(base / "episode.json", manifest)


def draft_instrumental(base: Path, winter: bool = False) -> Path:
    """Original synthesized 124 BPM melody. No external samples or borrowed song."""
    rate, seconds = 24000, 30
    samples = [0.0] * (rate * seconds)
    notes = ([72, 79, 76, 74, 77, 81, 79, 74, 76, 72, 79, 81, 77, 74, 76, 72] if winter else
             [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 81, 79, 76, 72])
    beat = 60 / 124
    for step in range(60):
        midi = notes[step % len(notes)]
        hz = 440 * 2 ** ((midi - 69) / 12)
        start = round(step * beat * rate)
        for j in range(round(beat * 0.8 * rate)):
            if start + j >= len(samples):
                break
            t = j / rate
            envelope = min(1, t * 180) * math.exp(-t * 8)
            samples[start + j] += 0.22 * envelope * (math.sin(2 * math.pi * hz * t) + 0.2 * math.sin(4 * math.pi * hz * t))
            if winter:
                samples[start + j] += 0.07 * math.exp(-t * 12) * math.sin(2 * math.pi * hz * 3 * t)
    output = base / ("audio/music/winter-intro-draft.wav" if winter else "audio/music/intro-instrumental-draft.wav")
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as f:
        f.setparams((1, 2, rate, len(samples), "NONE", "not compressed"))
        f.writeframes(b''.join(struct.pack('<h', round(max(-0.9, min(0.9, s)) * 32767)) for s in samples))
    return output


def draft_dialogue(manifest: dict, base: Path) -> None:
    from .tts import _synth_kokoro
    voices = {"Pip": "af_heart", "Barnaby": "am_michael", "Flick": "am_adam", "Pop": "af_bella"}
    cues, issues = [], []
    for scene in manifest["scenes"]:
        cursor = 0.0
        for i, line in enumerate(scene.get("dialogue", [])):
            work = base / "audio/dialogue" / f'{scene["id"]}-{i:02d}'
            work.mkdir(parents=True, exist_ok=True)
            paths = _synth_kokoro([line["text"]], work, {"kokoro_voice": voices[line["character"]]})
            seconds = media_duration(paths[0])
            at = max(cursor, float(line.get("offset", 0)))
            cues.append({**line, "offset": at, "start": scene["start"] + at,
                         "scene": scene["id"], "path": str(paths[0].relative_to(base)),
                         "duration": seconds, "sha256": digest(paths[0]), "temporary": True, "timing_reviewed": False,
                         "license_reviewed": False})
            cursor = at + seconds + 0.35
            if at + seconds > scene["duration"]:
                issues.append(f'{scene["id"]} line {i+1} exceeds the scene; adjust timing before animation.')
    save_json(base / "audio/dialogue-cues.json", cues)
    save_json(base / "audio/timing-review.json", {"issues": issues, "temporary": True})
    if issues:
        raise ValueError("Dialogue drafts saved, but timing needs review: " + " ".join(issues))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["import", "prepare", "animatic", "music", "voices", "render", "short", "asset", "scene", "audio"])
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--screenplay", type=Path)
    parser.add_argument("--code", default="S01E01")
    parser.add_argument("--file", type=Path)
    parser.add_argument("--id", default="")
    parser.add_argument("--source", default="")
    parser.add_argument("--license", default="")
    parser.add_argument("--reviewed", action="store_true")
    args = parser.parse_args()
    if args.action == "import":
        if not args.screenplay:
            parser.error("--screenplay is required")
        prepare(parse_screenplay(args.screenplay.read_text(), args.code), args.workspace)
        return
    manifest = load_json(args.workspace / "episode.json")
    if not manifest:
        parser.error("Import a screenplay or export the Studio workspace first.")
    if args.action in ("asset", "scene", "audio"):
        if not args.file:
            parser.error("--file is required")
        import_reviewed_file(manifest, args.workspace, args.action, args.file, args.id, args.source, args.license, args.reviewed)
        return
    actions = {"prepare": prepare, "animatic": render_animatic, "render": assemble, "short": promotional_short, "voices": draft_dialogue}
    if args.action == "music":
        draft_instrumental(args.workspace)
    else:
        actions[args.action](manifest, args.workspace)


if __name__ == "__main__":
    main()