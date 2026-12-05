# Local action-word sound effects

MAKOKOGW and Uriel reuse aligned narration word times. Pip & Pop is excluded.
These are original synthesized accents, not recordings or literal simulations of
silent biological processes. No online sound service, API key or paid credits are used.

| Sound | Example triggers | Length |
| --- | --- | --- |
| Snap | snap, cracks | 0.12 s |
| Pop | pop, popped | 0.18 s |
| Impact | hit, slam, crash, drop | 0.25 s |
| Whoosh | rush, burst, expand | 0.35 s |
| Bubble | bubble, boil | 0.35 s |
| Electrical spark | spark, zap, arcing | 0.16 s |
| Hiss | hiss, steam, sizzle | 0.45 s |
| Rumble | rumble, roar, thunder | 0.55 s |
| Mechanical click | click, latch, tick | 0.10 s |

Inflected variants are listed in `src/sfx.py`. There is no broad substring matching,
and ordinary words such as “blood”, “brain” and “pressure” do not trigger sounds.
Short accents are mixed at restrained amplitude beneath speech. Existing ducking
and narration/music fallback are unchanged. Disable per profile with
`sound_effects: false`.

Safeguards: at most one cue per sentence, at least 1.2 seconds between cues, and
eight cues per video. Missing alignment means no guessed cues. A negation in the
previous three words suppresses a trigger; this is conservative token filtering,
not full grammatical understanding. Listen to real narration mixes when reviewing
new scripts. Source changes do not deploy to the separate production repository.