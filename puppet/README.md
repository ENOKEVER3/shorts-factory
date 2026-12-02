# Pip & Pop puppet engine (free test)

Code-drawn 2D puppets for Pip, Pop, Barnaby and Flick. Each character is built
from layers (body, head, eyes, mouths, arms, tail) and animated per frame:
mouth shapes follow the loudness of that character's voice line, eyes blink and
look at whoever is talking, bodies bob, Pip waves, Barnaby opens a hug, Flick
hops and wags, Pop floats and glows, and the camera pushes in on the speaker.

Runs on a normal CPU (GitHub Actions) with Python, Pillow, numpy, edge-tts and
FFmpeg. No GPU, no paid service. Font: Baloo 2 (SIL Open Font License).

    python voices.py work
    python engine.py work out.mp4 ../channels/pipnpop/production/S01E01/audio/music/intro-instrumental-draft.wav

This is the 30-second test Short only; nothing here uploads anything.
