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

Nothing here is scheduled, renders video or approves footage. Pip & Pop cartoon
releases, their journal and their made-for-kids rule are untouched. A channel-level
"made for kids" setting in YouTube Studio overrides the per-video choice.

To add another build: render it, have the owner approve the exact file, add a new
folder with its `build.json` and parts, then run the workflow with that name.
