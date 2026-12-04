# MAKOKOGW photographic presentation update

## Included

- EXIF-aware photograph orientation.
- Near-portrait photos fill the frame; wide/square photos retain the complete source over softened extensions of the same photo. No fabricated details or AI upscaling.
- Gentle 3.5% push/pull motion rather than large crops or 12–14% zooms.
- Natural photographic colour with restrained sharpening, without the previous added saturation, darkening or vignette.
- Smaller captions below the principal visual area, with simple fades rather than repeated bounce. The large repeated opening title is removed; a brief channel mark remains.
- Portrait-oriented Pexels queries prefer `large2x` where available. Failed image-quality candidates try the next matching search result within the existing budget.
- Existing animated MP4 scenes retain aspect ratio rather than being stretched.

These changes apply only to MAKOKOGW real-only production. Uriel caption output and the legacy render filter chain were compared with their previous outputs and were identical. Pip & Pop assets, workflows and animation tools were not changed.

## Verification

A 12-second technical draft with actual Apollo 17 Earth and Apollo 11 lunar-horizon photographs rendered at 1080×1920, 30 fps, H.264/AAC. The existing video quality check passed at 100/100. Render plus quality check took 8.62 seconds in this sandbox, not a guarantee for longer Shorts or GitHub runners. Source/output frames were visually inspected. The fixture used tone audio, not narration; it is not a finished or published Short. It does not verify search relevance for every banked sentence.

Four dedicated checks cover channel gating, preserving photograph edges, orientation and rejecting a soft first candidate for the next result. Existing narration, alignment, photo-query planning, credits, quality gates, schedules, queues and upload credentials remain in place. The previous search/fallback policy is unchanged; a held photo is not new matched footage. The new selection checks improve technical image quality but cannot establish factual relevance or rights by themselves.

Full regression suite: 220 tests run, two skipped, no failures; this includes four new photographic-presentation checks. The technical fixture is additional to the test suite, not a complete narrated production benchmark.

## Rollout boundary

This updates the downloadable source, not the standalone production repository or live YouTube videos. Once the reviewed source is deployed there, newly rendered MAKOKOGW Shorts use the new presentation automatically. Existing queued Shorts keep their original renders, so the update does not discard ready videos or interrupt posting. No posting workflows were dispatched and no credentials changed. Roll back the three shared presentation edits and remove the documentary helper to restore the earlier look; leave state and schedules untouched.