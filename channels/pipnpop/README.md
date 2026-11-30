# Pip & Pop — Channel 3

This profile is separate from MAKOKOGW and Uriel. No existing channel secrets are changed.

The manual **Pip & Pop - setup check (no upload)** action checks the Season 1 directory only. Local production and approval-gated upload tools are now available; scheduled automation remains off. The Shorts bank is deliberately empty: cartoon episodes must never become narrated photo slideshows through the Shorts pipeline.

Episodes use the separate `episodes.json` directory, five-minute targets, 1920×1080 at 24 fps and made-for-kids designation. Seasons 1–50 normally have 12 episodes; special seasons may have 15 or 22. Actual future episodes have not been created.

Before implementing uploads:
1. Finish storyboard/animatic, rigs, voices, music and actual OpenToonz animation; Blender is optional. Use free tools. Hosted AI tools may consume credits and are not assumed unlimited or free.
2. Review every asset's license and keep ownership, attribution and commercial-use records. AI artwork alone does not prove copyright clearance or trademark availability.
3. Approve the final episode and its audio/visual quality; store the approved export separately.
4. Authorize this channel independently using `PIPPOP_YT_CLIENT_ID`, `PIPPOP_YT_CLIENT_SECRET` and `PIPPOP_YT_REFRESH_TOKEN`. Never copy either existing channel's refresh token or paste tokens in chat.
5. Use `src.cartoon_publish`, not the unchanged Shorts uploader. It verifies channel ownership/read-back and explicitly sets made-for-kids for episodes and teasers. Uncertain uploads are held for reconciliation rather than repeated.

## Episode studio and free local production

### Christmas 2026 campaign

The opening December stories build toward a Christmas party. **December 23, 2026** is the target for **S01E07: Pip & Pop Christmas Day** (the fictional valley's celebration, not the calendar date of Christmas). See `CHRISTMAS_2026_DIRECTORY.md` and `christmas-2026.json` for the seven target dates and search metadata. Dates are not active schedules. S01E01 and S01E07 have complete unapproved five-minute screenplay/timeline drafts; S01E02–S01E06 are outlines, not finished episodes. The original pilot and twelve-episode Season 1 directory remain unchanged. Campaign metadata overlays the same episode codes; never upload both versions of a code.

The browser opens on the December episode directory. Open a screenplay draft, import unchanged approved character references and artwork, review audio, and export the workspace before leaving. An original synthesized winter instrumental draft is available to hear and import; it is not a performed acoustic score or child singing chorus. No hosted paid generation is used.

### Original Christmas backing and synthetic choir

The Audio view now includes a new **30-second, 120 BPM** original bell/mallet theme with a **synthetic wordless vowel choir**. It is not real children, cloned voices, natural sung lyrics or a performed acoustic recording. No external samples, paid services or workspace generation credits are used. Click **Use Christmas music + choir**, then export: separate backing/choir WAVs carry hashes and unapproved cues at **0:00 and 4:30**. Review gains and timing, particularly under dialogue. Do not also bake these same stems into your scene exports or they will be doubled at final assembly.

From an exported or initialized Christmas workspace, `python3 -m src.cartoon_pipeline music ./episode-workspace` generates/attaches the same local stems and beat/frame CSV; `prepare` includes this step. Re-running it preserves existing cue edits and approvals, and refuses changed attached audio. The local animatic mixes hashed draft music even without dialogue; this is a rehearsal preview, not a completed episode. Final assembly still requires audio licence review. The preview mix and timing draft are supplied; subjective musical quality and commercial rights still need human review. Actual sung words require an authorized recording.

#### One connected local runner

From the production repository folder (Python 3.10+, FFmpeg/ffprobe):

```bash
python3 -m src.cartoon_pipeline init ./episode-workspace --code S01E01
python3 -m src.cartoon_pipeline prepare ./episode-workspace
python3 -m src.cartoon_pipeline status ./episode-workspace
python3 -m pip install -r requirements-artwork.txt
python3 -m src.cartoon_pipeline artwork ./episode-workspace --category background
python3 -m src.cartoon_pipeline artwork ./episode-workspace --category character
python3 -m src.cartoon_pipeline artwork ./episode-workspace --category storyboard
python3 -m src.cartoon_pipeline voices ./episode-workspace
python3 -m src.cartoon_pipeline animatic ./episode-workspace
```

If starting with a browser ZIP, extract it as `episode-workspace` and skip `init`. Initialization refuses to overwrite existing work. The same commands work for S01E07 with its own workspace. Local artwork needs a multi-GB model download, capable hardware and commercial-use review; generation is unapproved, upscaled concept art. Character/storyboard generation holds missing or changed original identity references; already-approved artwork is locked. It does not make native turnaround rigs, correct anatomical poses or professional animation automatically. Correct and layer artwork in Krita, and preserve editable `.kra` / `.tnz` files.

Voices are temporary computer speech. Their measured durations and draft offsets are saved in `audio/dialogue-cues.json`; timing overflow is reported, never silently cut off. A local animatic includes unchanged hashed dialogue and music drafts if present; without audio it is silent. It remains a storyboard preview. Review vocal performances, identity, lip-sync and licences; Kokoro cannot sing a child chorus. Do not assume Suno/Udio free outputs have commercial rights. An original authorized chorus recording or a verified commercial-use track is still required if using natural singing.

Animate scenes in OpenToonz, import/review their exports with the existing scene command below, then:

```bash
python3 -m src.cartoon_pipeline finish ./episode-workspace
python3 -m src.cartoon_publish approve ./episode-workspace --quality-reviewed --licenses-reviewed
python3 -m src.cartoon_pipeline upload ./episode-workspace --enable-upload
```

`finish` renders reviewed scenes and automatically cuts a 30–45s Short from that exact episode, never an unrelated or still-picture video. It does not approve or upload anything. Metadata is included in the approval hash, so directory edits invalidate publication approval. `status` reports actual file/hash readiness, not inferred completion or authorization. Separate Channel 3 credentials are still required; enabling Google APIs alone does not verify authorization. Final actual animation, artwork and singing chorus are not included. Made-for-kids videos cannot use pinned comments; the full-video link goes in the Short's description and on-screen callout, while YouTube's Related Video setting remains manual where available.

Open **Studio → Pip & Pop episode studio**. Review the seven intro cues and original screenplay; draft retiming reserves 30s inside the 300s total (270s story). Do not approve until dialogue fits. Existing channel images are reference only: the older screenplay differs in Pop/Flick design, so character art must be approved before production. Import your own/licensed PNG artwork and keep editable Krita `.kra` sources. No paid AI generation runs. Approvals require creator/source and commercial-use licence records; this is not legal clearance or a guarantee against Content ID.

Export the workspace ZIP before leaving the browser; images/timing are session-local, not shared cloud saves. The pack contains episode.json, artwork, timeline.csv and briefs. Extract it into an episode workspace. From this repository folder, with Python 3 and FFmpeg/ffprobe installed:

```bash
python3 -m src.cartoon_production prepare /path/to/workspace
python3 -m src.cartoon_production music /path/to/workspace
python3 -m src.cartoon_production voices /path/to/workspace
python3 -m src.cartoon_production animatic /path/to/workspace
```

The music command writes an original synthesized 30s instrumental draft, not a performed studio score. Voices uses local Kokoro for temporary speech, not sung child vocals; first use downloads open-source model files and needs RAM/network. Review the model/voice licence before final use. The local animatic adds unchanged hashed dialogue drafts when present, otherwise it is a silent storyboard assembly; browser preview is silent and uses imported storyboard frames. Final voice acting, chorus, SFX, lip-sync, rigging, continuity and animation remain manual work. Do not synthesize or clone a real child's voice without appropriate authorization.

Animation plans are JSON/CSV handoffs, **not fabricated native .tnz rigs**. In OpenToonz, create 1920×1080, 24fps scenes and import the artwork as levels. Keyframe acting, mouth changes, cameras and layers; optionally use Blender. Save editable projects in `projects/`. Export each animated scene with its dialogue/SFX as H.264/AAC MP4 at the exact cue duration. Import and review each scene:

```bash
python3 -m src.cartoon_production scene /path/to/workspace --id scene_01 --file /path/to/scene_01.mp4 --reviewed
python3 -m src.cartoon_production asset /path/to/workspace --id character_pip --file /path/to/pip.png --source "Your creator record" --license "Your commercial-use licence" --reviewed
python3 -m src.cartoon_production audio /path/to/workspace --id music --file /path/to/music.wav --source "Your creator record" --license "Your commercial-use licence" --reviewed
python3 -m src.cartoon_production render /path/to/workspace
python3 -m src.cartoon_production short /path/to/workspace
```

The render mixes optional separately imported audio (default gain 0.25/start 0; edit the cue manifest for other timings), saves final-mix.wav and a source-frame thumbnail. Final scenes must be approved and unchanged by hash, as must required character/background/storyboard art. Technical gates inspect codecs, dimensions, duration, fps, audio, decode errors and prolonged black footage; manual review remains essential for lip-sync, visual continuity, originality and acting.

The teaser is 30–45s **from the actual episode export**, ranked by screenplay action hints plus editable scores (not a semantic video-understanding AI). Spoiler scenes are excluded. Default framing fits the whole shot inside 9:16 to avoid cutting off friends; optional focal crop requires manual review. Original dialogue/music/SFX are retained, with a final episode CTA. Only reviewed dialogue timestamps become burned captions; untimed text is never fabricated. Teaser relationship includes episode ID, scene, start/end, hashes and publication URLs.

## Optional strictly-free local artwork concepts

The episode studio opens on the artwork library. Import an original design reference for each character and confirm its identity separately from final artwork/licence approval. References are exported with SHA-256 hashes; changed or missing references block character and storyboard generation. Approved final art is locked against regeneration.

Extract the exported pack to `episode-workspace` beside the production tools. From this repository folder:

```bash
python3 -m pip install -r requirements-artwork.txt
python3 -m src.cartoon_artwork plan ./episode-workspace --id bg_valley
python3 -m src.cartoon_artwork generate ./episode-workspace --id bg_valley
python3 -m src.cartoon_artwork generate ./episode-workspace --id character_pip
```

This optional engine runs Stable Diffusion v1.5 on your own CPU, Apple Silicon or CUDA GPU. First use downloads several GB; CPU generation may take a long time, and RAM/storage/electricity are not zero-resource. It never calls a paid API or consumes Lovable credits. Review the model's CreativeML OpenRAIL-M licence, reference rights and outputs before commercial use. Software being free is not a copyright guarantee.

Outputs are **768×512 concept drafts upscaled to 3072×2048**, not native high-detail layered assets. Reference conditioning does not guarantee consistent faces/proportions or correct turnaround views. Inspect and redraw in Krita, add approved poses/expressions and keep editable `.kra` sources. These drafts do not constitute finished character sheets, seven completed storyboard frames or animation. Reimport the PNGs into the browser for review/preview, or use the local `cartoon_production asset` command with source/licence records. Every generation saves seed/model/hash provenance and clears design/licence approval. Final child chorus remains an original authorized recording or verified licensed track; Kokoro speech is not singing. No actual model inference or completed art is included with the repository.

## Review and publish the pair

```bash
python3 -m src.cartoon_publish approve /path/to/workspace --quality-reviewed --licenses-reviewed
python3 -m src.cartoon_publish upload /path/to/workspace --enable-upload
```

Supply only Channel 3's `PIPPOP_YT_CLIENT_ID`, `PIPPOP_YT_CLIENT_SECRET`, `PIPPOP_YT_REFRESH_TOKEN` in your local environment or private Actions secrets. OAuth API enablement alone does not authorize uploads. Both exports upload privately by default; future timezone-qualified `schedule.episode` / `schedule.short` values use YouTube `publishAt`. Suggested dates: Tuesday/Friday episodes, Wednesday/Saturday teasers; no fixed time or automatic recurring schedule has been enabled. Google audit restrictions can keep API uploads private even with dates.

Publication approval binds to manifest and video hashes. A private state journal stores known IDs before read-back; never discard it to retry an uncertain upload. Use the same workspace/state for retries. Ambiguous outcomes need manual YouTube reconciliation. Full episode uploads first; its confirmed URL goes into the companion Short description. This stores an internal relationship, **not an API-set YouTube Related Video button** (select that manually in Studio where available). Custom thumbnail/playlist assignment and remote Actions execution are not yet automated. No finished Episode 1 or promotional cartoon exists until you animate and approve it.

Made-for-kids videos have restricted features, including comments and notifications; do not promise bell notifications or solicit comments. Search visibility, YouTube Kids inclusion and monetization are not guaranteed by keywords.