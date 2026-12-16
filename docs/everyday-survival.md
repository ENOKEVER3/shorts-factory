# Pip & Pop: everyday survival stories

Owner decision, 2026-12-16: the everyday survival stories post on the **Pip & Pop YouTube channel** (@pipnpopkids), not on MAKOKOGW.

## Where they live

`channels/pipnpop/survival/` is its own posting line (profile `pipnpop/survival`): `scripts.json` holds the stories, `config.json` the settings and `state/posted.json` the posting log. It holds 60 stories in the owner's order: roads, vehicles, lifts and escalators (`sv-001`…`sv-020`), water, nature and outdoor hazards (`sv-021`…`sv-040`), and sudden medical emergencies (`sv-041`…`sv-060`), each with a hook, the instinctive mistake, the mechanism and the step that helps. MAKOKOGW's bank and priority list no longer contain them, so MAKOKOGW continues with its Earth and space order; Uriel never sees them.

## Posting

**Pip & Pop - everyday survival Shorts** (`pipnpop-survival.yml`) posts two a day in bank order, back to back, at exactly the same times as MAKOKOGW (owner decision, 2026-12-16): the windows in the root `config.json` and the start times in `shorts.yml`. These are MAKOKOGW's times, borrowed until YouTube Studio shows when this channel's own viewers are online; change both files together until then. It signs in with the Channel 3 secrets only and refuses to upload unless Google confirms the Pip & Pop channel. A manual run defaults to render-only.

Uploads are public and marked **not made for kids**: the stories describe crashes, fire and drowning for adults. A channel-wide "made for kids" setting in YouTube Studio would override that per-video choice, so the channel must stay on "review each video". The Pip & Pop cartoons, their made-for-kids rule, hash-bound approvals, journals and schedule are untouched; this line cannot post a cartoon and the cartoon publisher cannot post a survival story.

## Timing, sound and pictures

Scripts have 140–160 words in eight or nine lines for a 50–55 second editorial target; the first render (138 words) measured 47.6 seconds, so the batch was lengthened. Runtime is measured from the synthesized narration, not guaranteed by word count; because the last line carries the safety step, a narration beyond the 58-second cap fails the render instead of being trimmed. The line asks for the same real-photo look, quiet cinematic bed (`music_volume` 0.16), captions and quality gates as the Earth stories through `documentary_style` in its config. Each sentence has its own real-photo search; pictures are illustrative context, not a record of a specific incident, and nobody has reviewed the retrieved images in advance.

## Safety review

Steps follow established road-safety and emergency guidance (NWS flood and winter guidance, FMCSA truck no-zones, NTSB wrong-way and electric-vehicle battery reports, USFA vehicle fires, AAA aggressive driving, Dutch Reach). Figures are approximate and vary by vehicle and place; several source sites block automated checks, so their links were not machine-verified. Stories give general information and never replace emergency services or training. Uploads use `#SurvivalTips #SafetyTips` rather than topic tags pulled from words like "escape".

## Water, outdoor and medical stories (2026-12-16)

The owner's topics 61–100 are written as `sv-021`…`sv-060`. Where the original topic idea rested on a popular myth, the story follows current guidance instead: delayed drowning symptoms follow a real water scare and are rare; the lightning crouch is a last resort, not protection; ticks are removed with tweezers, never heat; paper-bag breathing, steam for asthma and bread for a fish bone are named as things not to do. First-aid steps follow the CDC, NWS, Red Cross, Mayo Clinic, NHS, American Heart Association and Stop the Bleed pages linked in each story. Nobody medically qualified has reviewed the wording, and none of these 40 has been rendered yet, so their real running times are unmeasured.

Seventeen of these subjects (rip current, cold water shock, lightning, bees, heat stroke, stroke, anaphylaxis, nosebleed, frostbite, concussion and others) also exist in MAKOKOGW's `content/scripts_peril.json` under different wording and a "what happens to your body" angle; the owner asked for them on Pip & Pop as "what to do" stories. The two channels have separate logs, so each could post its own version.

Home and kitchen topics were dropped by the owner; crowds and buildings (41–60) were not chosen.

## Titles, descriptions, tags and hashtags

Each story carries its own search-phrased title (70 characters or fewer, so phones show it whole), ten or more search phrases in `tags`, and one subject `hashtag`. Uploads use that subject hashtag, `#SurvivalTips` and `#SafetyTips` (the three YouTube shows above the title), then `#Shorts #PipAndPop`. The description opens with the title question, then the full narration, a subscribe line, the disclosure, sources and photo credits. Descriptions never carry keyword lists: YouTube treats those as spam.
