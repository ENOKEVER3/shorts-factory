"""Original zero-service-cost musical timing draft; synthetic vowels, never real children."""
from __future__ import annotations

import csv
import wave
from pathlib import Path

import numpy as np

from .cartoon_production import digest, safe_file
from .util import save_json

RATE = 24000
SECONDS = 30
BPM = 120
SOURCE = "Original procedural Pip & Pop Christmas composition; no external samples or human voices"
LICENSE = "Original synthesized recording; review composition, recording and commercial-use rights before publication"


def samples() -> tuple[np.ndarray, np.ndarray]:
    """Compose a new bell/mallet theme and a high-register three-part vowel choir."""
    backing = np.zeros(RATE * SECONDS)
    choir = np.zeros_like(backing)
    rng = np.random.default_rng(20261223)
    melody = [72, 76, 79, 76, 74, 77, 81, 79, 76, 79, 84, 81, 79, 77, 74, 72]
    for beat in range(60):
        start = int(beat * .5 * RATE)
        length = min(int(.48 * RATE), len(backing) - start)
        t = np.arange(length) / RATE
        note = melody[beat % len(melody)]
        hz = 440 * 2 ** ((note - 69) / 12)
        env = np.minimum(t / .012, 1) * np.exp(-t * 7)
        bell = sum(np.sin(2 * np.pi * hz * ratio * t) / (i + 1) ** 2
                   for i, ratio in enumerate([1, 2, 2.76, 4.1]))
        backing[start:start+length] += .2 * env * bell
        # Gentle sleigh-like percussion made from seeded noise, not samples.
        backing[start:start+length] += .016 * rng.normal(size=length) * np.exp(-t * 38)
        if beat % 2 == 0:
            root = [48, 53, 55, 48][(beat // 4) % 4]
            bass_hz = 440 * 2 ** ((root - 69) / 12)
            backing[start:start+length] += .10 * np.sin(2*np.pi*bass_hz*t) * np.sin(np.pi*t/.48)**2
        if 4 <= beat < 56:
            # Formant-weighted harmonic oscillators create an unmistakably synthetic "ah/oo".
            envelope = np.sin(np.pi * t / .48) ** 2
            for shift, detune in [(0, .997), (-4, 1.003), (3, 1.001)]:
                f = hz * 2 ** (shift/12) * detune
                phase = 2*np.pi*f*t + .025*np.sin(2*np.pi*5*t)
                vowel = np.zeros_like(t)
                for harmonic in range(1, 15):
                    freq = f * harmonic
                    weight = .18/harmonic + sum(np.exp(-((freq-center)/width)**2)*strength
                        for center, width, strength in [(800, 260, .7), (1250, 320, .35), (2800, 400, .1)])
                    vowel += np.sin(harmonic*phase)*weight
                choir[start:start+length] += .035*vowel*envelope
    fade = np.minimum(np.arange(len(backing))/RATE/.3, 1) * np.minimum(np.arange(len(backing))[::-1]/RATE/1.5, 1)
    def stereo(signal):
        signal = signal * fade
        signal = signal / max(float(np.max(np.abs(signal))), .001) * .65
        return np.column_stack((signal, signal))
    return stereo(backing), stereo(choir)


def write_wav(path: Path, audio: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(RATE)
        f.writeframes((np.clip(audio, -.95, .95)*32767).astype('<i2').tobytes())


def generate(base: Path) -> dict[str, Path]:
    backing, choir = samples()
    files = {name: base / "audio/music" / f"christmas-{name}-draft.wav" for name in ("backing", "choir", "theme")}
    for name, audio in [("backing", backing), ("choir", choir), ("theme", .65*backing+.35*choir)]:
        # Never replace user recordings or already reviewed generated audio.
        if not files[name].exists():
            write_wav(files[name], audio)
    save_json(base / "audio/music/christmas-provenance.json", {
        "source": SOURCE, "license": LICENSE, "bpm": BPM, "duration": SECONDS,
        "synthetic_wordless_choir": True, "human_children": False, "approved": False,
        "files": {k: {"path": str(v.relative_to(base)), "sha256": digest(v)} for k,v in files.items()},
        "note": "Musical timing draft, not natural child singing or a copyright-clearance guarantee.",
    })
    with (base / "audio/music/christmas-beats.csv").open('w', newline='') as f:
        w = csv.writer(f); w.writerow(['beat', 'seconds', 'frame_24fps', 'chorus'])
        for beat in range(60):
            w.writerow([beat+1, beat*.5, beat*12, 4 <= beat < 56])
    return files


def attach(manifest: dict, base: Path) -> dict:
    if manifest.get('campaign') != 'christmas-2026':
        raise ValueError('Christmas audio is restricted to the seasonal cartoon workspace.')
    tracks = manifest.setdefault('audio_tracks', [])
    expected = {f'christmas_{part}_{cue}' for part in ('backing','choir') for cue in ('intro','finale')}
    # Re-running preparation must preserve user gain/timing/approval changes.
    if expected.issubset({t.get('id') for t in tracks}):
        for track in tracks:
            if track.get('id') in expected and digest(safe_file(base, track['path'])) != track.get('sha256'):
                raise ValueError('Christmas audio changed; reimport and review before continuing.')
        return manifest
    files = generate(base)
    for cue, start in [('intro', 0), ('finale', 270)]:
        for part, gain in [('backing', .28), ('choir', .22)]:
            identifier = f'christmas_{part}_{cue}'
            if any(t.get('id') == identifier for t in tracks):
                continue
            p = files[part]
            tracks.append({'id': identifier, 'path': str(p.relative_to(base)), 'sha256': digest(p),
                           'start': start, 'gain': gain, 'source': SOURCE, 'license': LICENSE,
                           'license_reviewed': False})
    save_json(base / 'episode.json', manifest)
    return manifest