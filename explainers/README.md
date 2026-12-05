# Scientific 3D explainer library

NASA and documentary photos remain primary. `src/explainer_3d.py` and `scenes.json` define eleven
candidate cutaways, not eleven finished videos. Nine original Blender draft generators are supplied:
blood flow, joint cavitation, esophageal peristalsis, peroxide/catalase, lung expansion and plug-door
pressure, Mars entry, Earth geodynamo and submarine hull loading. No Blender installation, GPU,
hosted generation or paid service is required by posting.
Blender 4.2+ is required only on the separate machine used to render these drafts;
posting never installs or starts Blender. A temporary verified Blender copy can render
previews in the development sandbox without installing anything on the owner's computer.

## Render separately, review, then reuse

With an existing compatible Blender and FFmpeg installation, from the standalone repository root:

```bash
blender --background --python explainers/render_scene.py -- --scene blood_flow --preset preview --out /tmp/blood-flow-preview
ffmpeg -framerate 30 -i /tmp/blood-flow-preview/frame_%04d.png -c:v libx264 -pix_fmt yuv420p /tmp/blood-flow-preview/blood_flow.mp4
```

On a headless CPU-only machine, add `--engine cycles --samples 16 --look polished` after `--`.
Use Blender's `--threads 2` before `--python` to bound resource use. Eevee remains
the default; Cycles explicitly uses CPU, not an assumed GPU. Low sample counts are
preview settings, not final-quality approval. `--look draft` retains the cheap original
materials, geometry and two-light setup; its preview preset disables denoising.
The default `polished` look uses OpenImageDenoise in Cycles, three-point lighting,
subtle organic surface detail, tissue subsurface scattering and biconcave red-cell
schematics. Denoising reduces grain but cannot repair inaccurate anatomy or guarantee
artifact-free motion. Eevee does not use the Cycles denoiser.

For a single comparison image, add `--still-frame 60`. This renders one keyframe,
not an animated clip, and records `rendered_frames: 1` in the draft manifest.
The saved `.blend` retains the full four-second animation for separate rendering.

Preview is 540×960, 120 frames at 30fps (four seconds); `--preset final` is 1080×1920.
The generator saves a reusable `.blend`, frame sequence and measured draft manifest. The shapes are
simplified educational drafts, not validated anatomy, exact scale or a promise of creator-level quality.
Inspect both scientific accuracy and visual quality before using a clip. Do not install Blender or
large models on the owner's computer without permission. Rendered previews and their
measurements remain separate from `approved.json`; producing a clip never approves it.

Place a reviewed final clip here as `<scene>.mp4`. A human reviewer records an entry in `approved.json`:

```json
{
  "blood_flow": {
    "sha256": "SHA-256 OF THE ACTUAL REVIEWED FILE",
    "scientific_review": "Reviewer name and date; checked against sources",
    "rights_review": "Original geometry or documented commercial licence",
    "disclosure": true,
    "render_seconds": 123.45
  }
}
```

This is a schema example, not an approval or a measured benchmark. `disclosure` confirms the clip
visibly says “Scientific illustration”; `render_seconds` must be the actual measured time.
Changing the clip invalidates approval. On 2026-12-05 the owner accepted the six
existing simplified previews; their exact original hashes are now recorded and
the six original MP4s are included in this library. This is owner acceptance of
schematic drafts, not independent expert or medical certification. The new visual
upgrades remain separate and have not inherited those approvals.

## First preview batch

Six sandbox CPU previews were rendered on 2026-12-05 with Blender 4.2.9 LTS,
Cycles, two threads and eight samples: blood flow, joint cavitation, esophageal
peristalsis, catalase bubbles, air-sac expansion and plug-door pressure. Every
clip contains 120 frames, four seconds at 30fps, 540×960. Successful Blender
wall time totalled 630.07 seconds, excluding setup, interrupted quality probes
and encoding. These measurements apply only to this sandbox run, not the owner's
machine or future jobs. Per-file hashes and timings are in
`previews/first-batch-measurements.json`. The silent preview reel and reusable
Blender file pack are standalone review deliverables, not approved library assets.
Visual inspection found simplified geometry and visible preview grain; real
scientific, anatomy and visual review are still required before claiming validated
anatomy or final quality. The original batch was unapproved when generated.
Subsequent owner approval applies only to those six exact files; it is not approval
of future rerenders or a full Short.

## Polished keyframe comparison

All six scenes have separately rendered frame-60 comparisons at 540×960, Cycles,
16 samples and OpenImageDenoise. Cleaner surfaces and lighting were visually inspected.
These are single-frame previews, not six newly animated videos. Measurements live in
`previews/polished-keyframe-measurements.json`; CPU work used two threads and no paid service.
The remaining meshes are deliberately simplified. Better lighting does not replace
anatomical modeling, scientific review or checking temporal stability in a full render.
No live YouTube upload or separate production-repository deployment was performed.

## Insertion contract

An explicit `explainer_cues` entry must identify a scene and a sentence index in the script's
`mechanism` beat. Keywords only nominate review candidates; they never authorize insertion.
At most one approved cutaway per Short replaces up to four seconds of that line, after which the
photo sequence resumes. MAKOKOGW has initial cues; Uriel can use the same approved library only
with its own explicit, relevant cues. Its script bank is unchanged. Pip & Pop is excluded.
Missing, unapproved or modified assets preserve photos; rendering failure retries the original
photo/narration mix. No rendering or asset downloads occur in the scheduled workflow.

## Next physics batch — draft models only

The optional `physics_scenes.py` supplies three original procedural models and four-second
animations using the existing preview/final sizes and polished lighting. Each has explanatory
labels plus scientific sources and limitations in `scenes.json`. These models are not CFD,
magnetohydrodynamics or structural simulations. They do not inherit any of the six approvals.

Render separately using the same command above, replacing the scene with `mars_entry`,
`earth_dynamo` or `submarine_pressure`. Their motion is gas markers, liquid-core flow markers
and exaggerated elastic hull deformation respectively; the camera remains fixed.
Mars and magnetic-north scripts already contain relevant explicit mechanism cues.
The submarine-hatch script is **not** assigned a hull-compression asset: hatch equalization
and pressure-hull loading need different explanations. Keyword nomination alone adds no cue.

The production rollout checklist is in `../DEPLOYMENT.md`. Existing approved clips remain
usable; newly modeled or rerendered footage must be inspected and approved by its own hash.

On 2026-12-05 two sample frames (20 and 100) per new scene were rendered at 540×960,
Cycles/16 samples/OpenImageDenoise on two sandbox CPU threads. Final successful sampled
renders took 42.10 seconds total; this is **not** full-animation render time. Object transforms
changed while the camera stayed fixed. `previews/physics-keyframe-measurements.json` records
the sample timings and hashes. The reusable `.blend` files and sampled images are a separate
review pack; no new MP4 or approval was added to the posting library.
