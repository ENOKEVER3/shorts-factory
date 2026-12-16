"""Original, local Foley; narration timing is reused, never fetched or synthesized online."""
from __future__ import annotations

import math
import random
import re
import wave
from array import array
from pathlib import Path

CHANNELS = {'MAKOKOGW', 'Uriel.'}
SAMPLE_RATE = 24000
DICTIONARY = {
    'snap': {'words': ['snap', 'snaps', 'snapped', 'crack', 'cracks', 'cracked'], 'duration': .12},
    'pop': {'words': ['pop', 'pops', 'popped'], 'duration': .18},
    'impact': {'words': ['hit', 'hits', 'slam', 'slams', 'crash', 'crashes', 'drop', 'drops'], 'duration': .25},
    'whoosh': {'words': ['rush', 'rushes', 'rushing', 'burst', 'bursts', 'expand', 'expands', 'expanding'], 'duration': .35},
    'bubble': {'words': ['bubble', 'bubbles', 'bubbling', 'boil', 'boils', 'boiling'], 'duration': .35},
    'spark': {'words': ['spark', 'sparks', 'sparked', 'zap', 'zaps', 'zapped', 'arcs', 'arcing'], 'duration': .16},
    'hiss': {'words': ['hiss', 'hisses', 'hissing', 'steam', 'steaming', 'sizzle', 'sizzles', 'sizzling'], 'duration': .45},
    'rumble': {'words': ['rumble', 'rumbles', 'rumbling', 'roar', 'roars', 'roaring', 'thunder'], 'duration': .55},
    'click': {'words': ['click', 'clicks', 'clicked', 'clicking', 'latch', 'latches', 'latched', 'tick', 'ticks', 'ticking'], 'duration': .10},
}
LOOKUP = {word: kind for kind, item in DICTIONARY.items() for word in item['words']}
NEGATIONS = {'not', 'never', 'cannot', "can't", "don't", "doesn't", 'without', 'no'}


def enabled(cfg: dict) -> bool:
    named = cfg.get('channel_name') in CHANNELS or cfg.get('documentary_style') is True
    return named and cfg.get('sound_effects', True) is not False


def hook_enabled(cfg: dict) -> bool:
    if cfg.get('channel_name') == 'MAKOKOGW':
        return cfg.get('hook_sound', True) is not False
    return cfg.get('hook_sound') is True and cfg.get('documentary_style') is True


def events(timeline, words, total: float, hook: bool = False) -> list[dict]:
    """One cue per sentence, minimum 1.2s spacing, eight maximum. No word timing = no guess.
    hook=True opens with a short whoosh so the first second has an audio accent."""
    if not words:
        return []
    out = [{'effect': 'whoosh', 'time': 0.05, 'word': '(hook)', 'sentence_index': 0,
            'timing': 'opening hook'}] if hook and total > 1.5 else []
    for i, (start, end, text) in enumerate(timeline):
        if i >= len(words):
            break
        previous = []
        for a, b, word in words[i]:
            token = re.sub(r"[^a-z']", '', word.lower())
            kind = LOOKUP.get(token)
            negated = any(t in NEGATIONS for t in previous[-3:])
            previous.append(token)
            if not kind or negated or not (start <= a < min(end, total)):
                continue
            if out and a - out[-1]['time'] < 1.2:
                continue
            out.append({'effect': kind, 'time': round(a, 3), 'word': word,
                        'sentence_index': i, 'timing': 'aligned narration'})
            break
        if len(out) >= 8:
            break
    return out


def _samples(kind: str, seed: int):
    rng = random.Random(seed)
    duration = DICTIONARY[kind]['duration']
    for n in range(int(SAMPLE_RATE * duration)):
        t = n / SAMPLE_RATE
        envelope = math.sin(math.pi * t / duration) ** 2
        noise = rng.uniform(-1, 1)
        if kind == 'snap':
            value = noise * math.exp(-t * 60)
        elif kind == 'pop':
            value = math.sin(2 * math.pi * (250 * t - 400 * t * t)) * math.exp(-t * 20)
        elif kind == 'impact':
            value = (.8 * math.sin(2 * math.pi * 75 * t) + .2 * noise) * math.exp(-t * 18)
        elif kind == 'whoosh':
            value = noise * envelope * .7
        elif kind == 'spark':
            value = (noise * .55 + .25 * math.sin(2 * math.pi * 1800 * t)) * math.exp(-t * 26)
        elif kind == 'hiss':
            value = noise * envelope * .45
        elif kind == 'rumble':
            value = (.55 * math.sin(2 * math.pi * 55 * t) + .25 * math.sin(2 * math.pi * 83 * t) + .1 * noise) * envelope
        elif kind == 'click':
            value = (.6 * noise + .25 * math.sin(2 * math.pi * 1200 * t)) * math.exp(-t * 85)
        elif kind == 'bubble':
            value = math.sin(2 * math.pi * (500 * t + 120 * math.sin(t * 20) * t)) * envelope * .5
        else:
            raise ValueError('Unsupported sound effect')
        yield value


def track(cues: list[dict], total: float, destination: Path) -> Path | None:
    if not cues:
        return None
    samples = array('h', [0]) * int(total * SAMPLE_RATE)
    for i, cue in enumerate(cues):
        offset = int(cue['time'] * SAMPLE_RATE)
        for j, value in enumerate(_samples(cue['effect'], i)):
            k = offset + j
            if k >= len(samples):
                break
            samples[k] = max(-32767, min(32767, samples[k] + int(value * 32767 * .10)))
    import sys
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(str(destination), 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SAMPLE_RATE)
        out.writeframes(samples.tobytes())
    return destination