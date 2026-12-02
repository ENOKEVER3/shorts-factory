# Pip & Pop AI animation engine (isolated)

Draft-only extension for Channel 3. It never touches MAKOKOGW or Uriel and never posts to YouTube.

## How it works

1. `shots.py` splits Episode 1 Scene 2 into 9 short clips (5s each). Each character line starts a new shot so lips and gestures can lock to dialogue.
2. `prompts.py` builds prompt text + reference artwork links for Pip, Pop, Barnaby and Flick. Character counts are explicitly specified to avoid extra characters.
3. `jobs.py export` outputs `channels/pipnpop/production/S01E01/ai_animation/job-ltx-video-2b-distilled.json`.
4. `notebooks/pipnpop_gpu_studio.ipynb` renders the job on Kaggle's free T4 GPU at $0.
5. `review.py` enforces SHA-256 approval of a benchmark scene clip before full-episode export is unlocked.

## Benchmark candidate models

- **LTX-Video 2B Distilled** (first candidate)
- **Wan 2.1**
- **CogVideoX-5B-I2V**
