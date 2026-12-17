# Reelaimovies 3D build reels (Channel 3)

Owner decision, 2026-12-15: Channel 3 also posts original 3D build reels (like the
treehouse penthouse) to the Pip & Pop YouTube channel and the Reelaimovies Facebook
Page. TikTok has no connection yet, so TikTok uploads stay manual.

Each build has a folder with `build.json` (title, description, recorded owner
approval, SHA-256 of the exact approved file) and the file itself split into
`reel.mp4.partNN`. `publish.py` rebuilds the file, refuses it if a single byte
differs, requires vertical 9:16 with sound, and posts it as **not made for kids**.

Run **Channel 3 - Reelaimovies 3D build reels** by hand. With `enable_upload` off it
only checks the file and the sign-in. With it on:

- YouTube: verifies the channel is @pipnpopkids, skips if a video with the same
  title already exists, uploads as Public, then reads the result back. Google can
  keep uploads from unaudited apps private; the log prints the real status.
- Facebook: Reelaimovies Page only, through the shared private Page history, so
  an uncertain upload is never repeated.

## Posting at the MAKOKOGW times

Owner decision, 2026-12-16: approved build reels post on Pip & Pop YouTube at exactly
the MAKOKOGW posting times until this channel's own viewer peaks are known. The
workflow carries the same start times as `shorts.yml`; a scheduled run posts the next
build listed in `queue.json`, at most one per MAKOKOGW window (windows are read from
the root `config.json`), and does nothing once every queued title is on the channel.
The queue refuses any entry without a recorded approval and matching file hash.
Scheduled runs never post to Facebook; that stays a manual run.

The owner does not need to be online or confirm each scheduled upload: GitHub
Actions publishes the already approved queue unattended. The workflow is active
on the live repository. The current queue contains the flood-proof house and
storm shelter reels, followed by sinking car, elevator cable and flooded road
(owner authorized automatic YouTube posting on 2026-12-17); once these have posted, it waits for more prepared,
hash-approved reels. It does not generate an endless supply of new videos, and
newly generated files still require review before entering the queue. GitHub
scheduled runs may be delayed; matching cron times is not a guarantee of
simultaneous uploads across channels.

Nothing here renders video or approves footage. Pip & Pop cartoon
releases, their journal and their made-for-kids rule are untouched. A channel-level
"made for kids" setting in YouTube Studio overrides the per-video choice.

## Making a new narrated build reel

`make.py` turns a script into a finished vertical reel in the treehouse style:

1. Add `builds/<name>/script.json`: title (70 characters or fewer), description,
   search tags, the 3D scene file in `procedural/`, and one narration line per build
   stage.
2. `python -m channels.pipnpop.builds.make --build <name>` records the narration
   with the free voice, measures it, and passes each line's start time to the scene,
   so every part appears while the narrator describes it. It then adds captions,
   the quiet music bed and soft build sounds. Needs Playwright Chromium, FFmpeg and
   `bun install` in `procedural/`. Output: `out/builds/<name>/reel.mp4` plus
   `draft.json` (unapproved, with the file's SHA-256).
3. The owner watches that exact file. Then
   `python -m channels.pipnpop.builds.make --build <name> --approve --sha256 <hash> --note "<where and when approved>"`
   writes `build.json` and the `reel.mp4.partNN` files. A file that changed after
   viewing is refused.
4. Commit the folder and run the posting workflow with that name.

Scenes are built with `procedural/kit.mjs` (shared sky, lights, materials, textures
drawn in code, staged parts, dusk, rain). Current scripted builds: `flood-proof-house`
(`flood_house.mjs`) and `storm-shelter` (`storm_shelter.mjs`). They are stylised
concepts, not engineering designs. A narration over 58 seconds is refused, not trimmed.

## Survival stories as 3D scenes (owner rule, 2026-12-16)

Channel 3 is 3D-only: every scene, survival stories included, is built in 3D. The
real-photo survival workflow stays switched off. A survival story becomes a reel by
giving it a build folder whose `script.json` names the banked story (`story`), uses
its sentences as the narration lines, and points at its own scene in `procedural/`.
`procedural/props.mjs` holds the shared car, figure, arrows, text boards and camera
track. First three: `sinking-car-escape` (`sinking_car.mjs`), `elevator-cable-snaps`
(`elevator_shaft.mjs`) and `flooded-road` (`flooded_road.mjs`). The other banked
stories have no scene yet; each needs one written before it can be made. These are
simplified explanations for general information, not simulations.

Facebook and TikTok remain paused. The three prepared 3D survival reels use the
existing YouTube-only schedule, with exact-file approvals and no new confirmation
at each scheduled upload. The photo survival workflow stays disabled.
