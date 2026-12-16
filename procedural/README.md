# Original procedural 3D build sample

This optional preview creates a 15-second greenhouse: foundations, deck boards,
stairs, framing, glass, plants, solar panels and a warm evening reveal. Individual
parts move with deterministic keyframes. It is not a downloaded/reposted video,
an AI video service, an engineering blueprint or a production-approved cutaway.
It does not import into scheduled rendering or replace NASA/photos.

## Optional setup and rendering

Only install these prerequisites in an environment you authorize for rendering:

```sh
cd procedural
bun install                         # or npm install; pinned Three.js 0.170.0 (MIT)
python -m pip install playwright
python -m playwright install chromium
python render.py --out ../out/procedural/greenhouse-draft.mp4
```

FFmpeg must already be available. No Blender, GPU service, model weights or paid
generation credits are required. Chromium may use a hardware renderer or software
WebGL; CPU time, browser download size and GitHub allowances are real constraints.
Do not promise seconds-per-render before measuring the machine in use.

Default output is silent 540×960 H.264, 24 fps, exactly 360 frames / 15 seconds.
For a higher-resolution comparison use `--width 1080 --height 1920 --fps 30`.
The adjacent JSON records actual elapsed time, renderer, SHA-256 and unapproved
status. Use `--preview-dir` to retain three fixed-camera inspection stills outside
your deliverable folder; otherwise temporary inspection stills are deleted. They
independently expose assembly changes; the video
also has a gentle orbit. Narration, Foley and editorial cues are not added yet.

Sandbox measurement (2026-12-06): the better-framed version rendered in 30.28 seconds
using Chromium SwiftShader software WebGL; ffprobe confirmed 540×960, 24 fps, 360
frames and exactly 15 seconds. Fixed-camera comparison showed deck-to-greenhouse
assembly changes, independent of the orbit. This is one machine's measured result,
not a guarantee for a user's Mac or a GitHub runner.

This trial intentionally tests the requested stylized build aesthetic; it does
not silently alter the channels' documentary visual standard. Review the sample
before approving similar geometry for anatomy or scientific explanations.
## Realistic-material treehouse (`treehouse_real.mjs`)

Same build timing as `treehouse.mjs`, but with code-generated bark, cedar/teak plank,
grass, leaf-card and solar-cell textures, organic trunk/root/limb geometry, instanced
foliage, black-steel/bronze/glass PBR materials, fog and warm interior lights at dusk.
Render with `python render.py --scene treehouse_real.mjs --width 720 --height 1280 --seconds 24 --out ...`.
Still stylised real-time 3D, not photoreal or an engineering design; output is unapproved.

## Narrated build reels (`kit.mjs`)

`kit.mjs` is the shared kit for Channel 3 build reels: scenes place parts on numbered
stages and `render.py` passes each stage's start time (`cues`), measured from the
narration by `channels/pipnpop/builds/make.py`. `flood_house.mjs` and
`storm_shelter.mjs` use it. Reels may run up to 58 seconds. Output is still an
unapproved draft until the owner approves the exact file.
