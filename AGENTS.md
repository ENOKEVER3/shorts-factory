# Codex handover — Pip & Pop

- Treat this standalone Python repository as the production source; the Lovable checkout nests it under `shorts-factory/`, while ENOKEVER3/shorts-factory has `channels/` at its root. Resolve paths from the current checkout to avoid a duplicated prefix.
- Keep animation work on `pipnpop-animation-engine`; do not change the active branch or modify main without permission. Keep Pip & Pop work isolated under `channels/pipnpop/` because MAKOKOGW and Uriel must continue unchanged.
- Preserve all existing credentials, schedules, workflows, publication gates and Episode 1 content. Do not enable automatic publishing or start full-episode production. Benchmark approval must bind to the actual rendered file's SHA-256.
- Use the AI character-animation path, not the code-drawn puppet prototype. Genuine body movement must be evaluated separately from camera movement over a still.

## Immediate experiment

The requested experiment is `intro_01` — Valley spark: three seconds, no dialogue. Inspect `channels/pipnpop/production/S01E01/projects/intro_01-animation-plan.json` and `episode.json`. The existing plan contains 72 frames at 24 fps, a 1920×1080 target, and additional character layers; do not silently rewrite the scheduled episode to simplify this experiment.

Before generating anything:
1. Establish the creator, source, commercial-use permission and external-processing permission for the four supplied character sheets. Repository labels saying “original” are not licence evidence. Do not upload references externally until rights are documented.
2. Prepare one reviewed 16:9 valley image featuring the unchanged Pip & Pop designs. A still is an animation input, not a completed animation; 768×512 is not 16:9. Keep experimental inputs and approvals separate from existing releases.
3. Investigate FFmpeg/ffprobe compatibility, download size, integrity and available disk before proposing installation. Do not install or change the user's environment without permission.

## Hardware, models and costs

- Reported machine: Intel Mac, 8 GB RAM, about 1.5 GB shared graphics memory and 7.9 GB free disk; recheck current availability. Do not install PyTorch, Diffusers, ComfyUI or multi-GB weights locally.
- The latest supplied audit says no external GPU will be used. Do not assume Kaggle is authorized; resolve that constraint before any remote rendering. The notebook is a scaffold, not a proven working generator, and no genuine benchmark render has been verified here.
- LTX-Video 2B Distilled is the first candidate, not a verified solution. Verify the exact checkpoint, weight licence, dependencies and hardware compatibility. Do not label every LTX weight Apache 2.0 or call Wan 2.1 1.3B an official I2V model.
- Use only authorized zero-cost options; report actual account quotas and usage limits. Do not assume GPU hours, performance, guaranteed character identity or Pixar-standard output. Cloud AI/Codex usage can incur credits or subscription limits; open-source weights do not make hosted inference automatically free.
- After prerequisites are resolved, inspect `channels/pipnpop/animation_engine/README.md`, `cli.py`, `jobs.py` and the notebook before exporting. The CLI currently defaults to a different scene: explicitly select `--scene intro_01`. Export warnings are not proof of readiness or successful inference.
- Measure real render time, peak VRAM, resolution, motion and identity consistency before estimating a 49-shot five-minute episode. Run the original regression suite and report additional tests separately after implementation; do not present a draft or placeholder as a finished cartoon.
