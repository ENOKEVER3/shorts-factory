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

## Twice-daily Channel 3 template

Owner decision, 2026-12-17: the uploaded weekly template replaces the previous
MAKOKOGW timing match. `schedule.json` is independent of the root configuration.
A scheduled run posts the next build listed in `queue.json`, at most one per slot
and two videos per template day, and does nothing once every queued title is on
the channel. The second post after midnight belongs to the preceding template day.
Other recent uploads also count toward the two-video limit.

| Template day | Post 1 (Nigeria/WAT) | Post 2 (Nigeria/WAT) | UTC targets |
| --- | --- | --- | --- |
| Monday | 18:00 | 00:00 Tuesday | 17:00, 23:00 Monday |
| Tuesday | 18:00 | 23:00 | 17:00, 22:00 Tuesday |
| Wednesday | 18:00 | 00:00 Thursday | 17:00, 23:00 Wednesday |
| Thursday | 18:00 | 23:00 | 17:00, 22:00 Thursday |
| Friday | 19:00 | 01:00 Saturday | 18:00 Friday, 00:00 Saturday |
| Saturday | 17:00 | 23:00 | 16:00, 22:00 Saturday |
| Sunday | 16:00 | 22:00 | 15:00, 21:00 Sunday |

The Nigeria times stay fixed year-round. The image's US Eastern labels match
winter EST (UTC−5); during EDT, US clocks show one hour later for these same slots.
These are owner-selected targets, not measured viewer-online peaks. GitHub can
start scheduled runs late or drop them (on 2026-12-17 it skipped every check for two
hours and the midnight post was lost), so Channel 3 now catches up the way MAKOKOGW
and Uriel do: a slot stays open until the next one starts (the evening slot until
06:00 WAT), and a check-in runs twice an hour from 15:00 to 05:00 UTC plus four
times in each target hour (minutes 2, 17, 32, 47, away from GitHub's busy :00/:30
marks). A late check posts the missed video; each slot still posts only once and a
template day never gets more than two. `makeup_titles` in `schedule.json` lists
owner-requested catch-up posts (2026-12-18: the sinking car video) that do not use
up a slot. An optional `hold_until_utc` is a one-off "not before" time. These are
target start times, not exact public-release guarantees.

MAKOKOGW remains unchanged: afternoon 12:00–18:00 UTC and evening 21:00–04:00 UTC
(13:00–19:00 and 22:00–05:00 WAT), with one Short per window. Channel 3 now uses
specific day-dependent targets rather than copying those broad windows.
The queue refuses any entry without a recorded approval and matching file hash.
Scheduled runs never post to Facebook; that stays a manual run.

The owner does not need to be online or confirm each scheduled upload: GitHub
Actions publishes the already approved queue unattended. The workflow is active
on the live repository. The current queue contains the flood-proof house and
storm shelter reels, followed by sinking car, elevator cable and flooded road
(owner authorized automatic YouTube posting on 2026-12-17); once these have posted, it waits for more prepared,
hash-approved reels. It does not generate an endless supply of new videos, and
newly generated files still require review before entering the queue. GitHub
scheduled runs may be delayed; the two daily targets depend on prepared reels,
successful runs and YouTube availability.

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

The guide's source ZIP contains code and manifests, not the large rendered video
parts. Approved video parts are committed in the production GitHub repository;
scheduled jobs check out that repository and verify the assembled file hashes.

## Week of 2026-12-19: sixteen road and transit stories

Owner request, 2026-12-18: have every channel ready for Saturday to next Saturday.
Channel 3 needed sixteen more reels (two a day for eight days). They are banked
survival stories `sv-002` to `sv-020` (the ones not already made), each with its own
scene in `procedural/` built from the shared pieces in `procedural/props.mjs` (road,
hillside, truck, train, rails, flames, smoke, cyclist, labels). A few narration lines
were shortened so every reel stays under 58 seconds.

The owner answered "Post by themselves" for this batch, so each reel's `build.json`
records that approval against the exact rendered file and the reels follow the first
five in `queue.json`. `python3 procedural/preview.py 0.85 <scene>.mjs` makes a quick
contact sheet of a scene before a full render. After Saturday 2026-12-26 the queue is
empty again until more reels are made; 41 banked stories still have no 3D scene.
