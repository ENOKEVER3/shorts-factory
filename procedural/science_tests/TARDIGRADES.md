# e-036-tardigrades: how to reproduce

Run from `shorts-factory/`. Keep `--work` and `--out` outside the repository.

```sh
(cd procedural && bun install --frozen-lockfile)   # or THREE_DEP=<folder holding node_modules>
W=/path/outside/repo/tardigrades
R=procedural/science_tests/render_tardigrades.py
python $R voice  --work $W          # measured Kokoro am_adam, speed 1.0
python $R stills --work $W          # /tmp/tardigrade-stills, including fixed-camera pairs
python $R frames --work $W          # resumable; run again until remaining is 0
python $R mux    --work $W --out /path/outside/repo/tardigrades.mp4
python $R check  --work $W --out /path/outside/repo/tardigrades.mp4   # writes $W/report.json
```

- `tardigrades_narration.json` holds the nine bank lines plus one sourced addition. The script bank is unchanged.
- Captions come from `channels/pipnpop/builds/make.py`; the pad, ducking and loudness chain is copied from it, without the build thuds.

## What is conceptual

- The protein network is a generic picture of protection. Protective proteins differ between species and the mechanism is still being studied.
- The cell, organs, tun surface, satellite, lamp and trays are simplified and not to scale.
- The number of animals that recover or fail on screen illustrates "some", not measured survival rates.
