"""Channel 3 only: make one narrated 3D build reel draft from a script.

Narration is measured first; each line's start time becomes the cue for its build stage,
so parts appear while the narrator describes them. Output is an unapproved draft in
out/builds/<name>/. Posting needs the owner's approval of that exact file (--approve),
which binds build.json to its SHA-256. Never uploads; never touches cartoon releases.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
from pathlib import Path
import random
import re
import shutil
import subprocess
import wave
from array import array

from channels.pipnpop.builds.publish import BUILDS, SLUG, BuildError, check_vertical, probe
from src.captions import _chunks, _clean, _ts, fit_scale, safe_zone
from src.util import ROOT, load_json, media_duration, save_json

SCENES = ROOT / 'procedural'
VOICE = {'kokoro': True, 'kokoro_voice': 'am_michael', 'kokoro_speed': 1.0,
         'edge_voice': 'en-US-ChristopherNeural', 'edge_rate': '+4%', 'piper_voice': 'en_US-ryan-high'}
FREE_ONLY = {'providers': {'enabled_paid': [], 'daily_limit_usd': 0, 'monthly_limit_usd': 0, 'max_paid_calls_per_video': 0}}
TAIL_SECONDS, MAX_SECONDS, PART_BYTES = 1.2, 58, 4 * 1024 * 1024
WHITE, YELLOW = '&H00FFFFFF', '&H0000D7FF'


def load_script(slug: str, root: Path | None = None) -> tuple[Path, dict]:
    if not SLUG.match(slug or ''):
        raise BuildError('Invalid build name.')
    folder = (root or BUILDS) / slug
    script = load_json(folder / 'script.json', None)
    if not isinstance(script, dict) or script.get('slug') != slug:
        raise BuildError('Build has no script.json.')
    lines = script.get('lines', [])
    if not 5 <= len(lines) <= 10 or not all(isinstance(x, str) and 3 <= len(x.split()) <= 45 for x in lines):
        raise BuildError('A build reel needs 5-10 narration lines, one per build stage.')
    if not re.fullmatch(r'[a-z0-9_]+\.mjs', script.get('scene', '')) or not (SCENES / script['scene']).exists():
        raise BuildError('Script names a 3D scene that does not exist.')
    title, tags = script.get('title', ''), script.get('tags', [])
    if not title or len(title) > 70 or not script.get('description') or sum(len(t) + 1 for t in tags) > 500 or len(tags) < 8:
        raise BuildError('Listing needs a title of 70 characters or fewer, a description and at least 8 search tags.')
    if script.get('made_for_kids') is not False:
        raise BuildError('3D build reels are general-audience; made_for_kids must be explicitly false.')
    return folder, script


def cues(timeline: list[tuple[float, float, str]]) -> tuple[list[float], float]:
    """Stage start times plus the end of the reel, from measured narration."""
    total = round(timeline[-1][1] + TAIL_SECONDS, 2)
    if total > MAX_SECONDS:
        raise BuildError(f'Narration runs {total:.1f}s; a build reel must stay under {MAX_SECONDS}s. Shorten the script.')
    return [round(start, 3) for start, _, _ in timeline] + [total], total


def captions(timeline, total: float, out: Path, w: int, h: int) -> Path:
    """Short white captions low in the safe area; the longest word of each chunk in yellow."""
    z = safe_zone(w, h)
    size, box = int(112 * w / 1080), z['right'] - z['left']
    cx, cy = (z['left'] + z['right']) // 2, z['bottom'] - int(h * 0.065)
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,Anton,{size},{WHITE},{WHITE},&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,{max(3, size // 17)},1,5,{z['left']},{w - z['right']},0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    rows = []
    for start, end, sentence in timeline:
        parts = _chunks(sentence, max_chars=14)
        weights = [len(p) + 2 for p in parts]
        t = start
        for part, weight in zip(parts, weights):
            a, t = t, t + (end - start) * weight / sum(weights)
            words = _clean(part.upper()).split()
            key = max(range(len(words)), key=lambda i: len(re.sub(r'\W', '', words[i])))
            if len(words) > 1 and len(re.sub(r'\W', '', words[key])) >= 4:
                words[key] = f'{{\\c{YELLOW}}}{words[key]}{{\\c{WHITE}}}'
            rows.append(f"Dialogue: 0,{_ts(a)},{_ts(min(t, total))},Cap,,0,0,0,,"
                        f"{{\\pos({cx},{cy})\\fscx{fit_scale(part, size, box)}\\fad(60,60)}}{' '.join(words)}")
    out.write_text(head + '\n'.join(rows) + '\n', encoding='utf-8')
    return out


def thuds(stage_times: list[float], total: float, out: Path, rate: int = 24000) -> Path:
    """Original soft build sounds: a low thump with a short tick as each stage starts."""
    rng, samples = random.Random(3), array('h', [0]) * int(total * rate)
    for at in stage_times[1:-1]:
        for offset, freq, gain, length in ((0.0, 62, 0.5, 0.32), (0.16, 880, 0.08, 0.05), (0.42, 1175, 0.06, 0.05)):
            first = int((at + offset) * rate)
            for i in range(int(length * rate)):
                if first + i >= len(samples):
                    break
                decay = math.exp(-i / rate / (length / 5))
                value = math.sin(2 * math.pi * freq * i / rate) * decay + (rng.random() - 0.5) * 0.25 * math.exp(-i / rate / 0.008)
                samples[first + i] = max(-32000, min(32000, samples[first + i] + int(value * gain * 32000)))
    with wave.open(str(out), 'wb') as handle:
        handle.setnchannels(1); handle.setsampwidth(2); handle.setframerate(rate); handle.writeframes(samples.tobytes())
    return out


def make(slug: str, width: int = 720, height: int = 1280, fps: int = 24, root: Path | None = None) -> dict:
    from procedural.render import render, settings
    from src import tts
    _, script = load_script(slug, root)
    work = ROOT / 'out' / 'builds' / slug
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    narration, timeline, engine = tts.synthesize(script['lines'], work / 'voice', VOICE, FREE_ONLY)
    stage_times, total = cues(timeline)
    cfg = settings(width, height, fps, total)
    silent = work / 'silent.mp4'
    asyncio.run(render(silent, cfg, None, script['scene'], stage_times))
    ass = captions(timeline, total, work / 'captions.ass', width, height)
    fx = thuds(stage_times, total, work / 'build_sounds.wav')
    fonts = work / 'fonts'
    shutil.copytree(ROOT / 'assets' / 'fonts', fonts)
    reel = work / 'reel.mp4'
    audio = (
        f"aevalsrc='0.35*sin(2*PI*55*t)+0.22*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.05*t))+0.18*sin(2*PI*164.8*t)*(0.5+0.5*sin(2*PI*0.07*t+1))"
        f"+0.15*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.09*t+2))+0.05*sin(2*PI*440*t)*(0.5+0.5*sin(2*PI*0.31*t))':s=44100:d={total:.2f},"
        f"lowpass=f=1400,aecho=0.8:0.7:420|780:0.35|0.22,afade=t=in:d=1.5,afade=t=out:st={max(total - 2, 0):.2f}:d=2,volume=0.16[pad];"
        f"[1:a]apad=whole_dur={total:.2f},highpass=f=70,acompressor=threshold=0.12:ratio=3:attack=5:release=120,volume=1.15,asplit=2[nar][key];"
        f"[pad][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=450[duck];"
        f"[2:a]apad=whole_dur={total:.2f},volume=0.5[fx];"
        f"[nar][duck][fx]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9,alimiter=limit=0.95[a]")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', silent.name, '-i', str(narration.resolve()), '-i', fx.name,
                    '-filter_complex', f'[0:v]ass={ass.name}:fontsdir=fonts[v];{audio}', '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(fps),
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{total:.2f}', '-movflags', '+faststart', reel.name],
                   check=True, cwd=work)
    check_vertical(probe(reel))
    draft = {'slug': slug, 'approved': False, 'sha256': hashlib.sha256(reel.read_bytes()).hexdigest(),
             'seconds': round(media_duration(reel), 2), 'width': width, 'height': height, 'fps': fps,
             'stage_starts': stage_times, 'voice': engine, 'scene': script['scene'],
             'note': 'Unapproved draft. Watch it, then approve this exact file before posting.'}
    save_json(work / 'draft.json', draft)
    print(json.dumps(draft, indent=2))
    return draft


def approve(slug: str, sha256: str, note: str, root: Path | None = None, work: Path | None = None) -> dict:
    """Record the owner's approval of one exact draft file and stage it for posting."""
    folder, script = load_script(slug, root)
    reel = (work or ROOT / 'out' / 'builds' / slug) / 'reel.mp4'
    if not reel.exists():
        raise BuildError('No draft to approve; make the reel first.')
    data = reel.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise BuildError('The file changed since the owner watched it; approval refused.')
    if len(note.strip()) < 12:
        raise BuildError('Record where and when the owner approved this reel.')
    for old in folder.glob('reel.mp4.part*'):
        old.unlink()
    for index in range(0, len(data), PART_BYTES):
        (folder / f'reel.mp4.part{index // PART_BYTES:02d}').write_bytes(data[index:index + PART_BYTES])
    meta = {'slug': slug, 'approved': True, 'approval': note.strip(), 'sha256': sha256, 'made_for_kids': False,
            **{key: script[key] for key in ('title', 'description', 'tags', 'facebook_title', 'facebook_description', 'rights') if key in script}}
    save_json(folder / 'build.json', meta)
    return meta


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', required=True)
    parser.add_argument('--width', type=int, default=720)
    parser.add_argument('--height', type=int, default=1280)
    parser.add_argument('--fps', type=int, default=24)
    parser.add_argument('--approve', action='store_true')
    parser.add_argument('--sha256', default='')
    parser.add_argument('--note', default='')
    args = parser.parse_args()
    try:
        if args.approve:
            approve(args.build, args.sha256, args.note)
            print('Approved and staged for posting.')
        else:
            make(args.build, args.width, args.height, args.fps)
    except (BuildError, ValueError) as exc:
        raise SystemExit(str(exc)) from None
