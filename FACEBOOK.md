# Facebook Reels — channel 3 only

The owner selected **realaimovies** for **channel 3 (Pip & Pop)**, not MAKOKOGW or
Uriel. Its numeric Page identity and publishing access are not verified. No live
Facebook upload or separate production deployment has been performed.

## What is ready

- A reusable start → binary upload → finish → Page-status-read-back uploader.
- An isolated `channels/pipnpop/facebook_reels.py` adapter that accepts only an
  existing approved release's companion Short. It calls the current publication
  validator: manifest/episode/promo/metadata hashes, quality and licence review
  must still match. It rechecks the original Short bytes and respects its release time.
- A separate **manual**, disabled-by-default `facebook.yml`. No MAKOKOGW/Uriel
  triggers or credentials, no changes to their posting workflows, no episode
  production, no automatic footage approval and no full-episode Facebook upload.
- Independent Page-token identity verification and private hash-bound submission
  history; changed files and uncertain outcomes cannot be blindly replayed.

The procedural greenhouse sample is a silent, unapproved visual-style experiment,
not Pip & Pop footage and not eligible for this approved-release workflow.

## One-time setup

1. Verify that realaimovies is your Facebook **Page** and obtain its numeric Page ID.
   Personal profiles cannot use the Page Reels API. All Page Reels are public;
   enabling publication means accepting public distribution under Facebook policies.
2. Configure a Meta developer app with Facebook Login and Page publishing. The
   granting user must have the Page `CREATE_CONTENT` task and grant
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`. App Review,
   advanced access or business verification may be required for the intended use.
3. Obtain a Page access token through Meta's supported authorization flow. Tokens
   may lack a fixed expiry but can still be revoked; never promise permanent access.
4. In the standalone GitHub repository's **Settings → Secrets and variables → Actions**,
   save secrets `PIPPOP_FB_PAGE_ID` and `PIPPOP_FB_PAGE_ACCESS_TOKEN` (or `FACEBOOK_ACCESSTOKEN` as an accepted alias).
   Do not paste a token into chat, public files, logs or browser code. Hosted-app
   connectors/secrets do not automatically create GitHub repository secrets.
5. Leave variable `PIPPOP_FB_ENABLED` absent until Page access is verified and footage
   is approved. Then set it to `true`, and manually run **Facebook Reels - Channel 3
   approved preview only** with the release code and explicit upload confirmation.
   This does not bypass approval or start generation. Confirm the Reel on the Page;
   submitted is not the same as published. No unattended schedule is enabled yet.

The reusable uploader includes an unused, disabled CLI for future channel-1/2
cross-posting. It is not connected to this Page or their schedules. Do not assign
realaimovies or channel-3 secrets to those adapters.

## Safeguards and actual limits

- A separate Facebook copy normalizes audio to stereo AAC 192 kbps/48 kHz without
  altering the approved source. Supported output: H.264 yuv420p, vertical 9:16,
  minimum 540×960, 24–60 fps, 3–90 seconds. Current companion Shorts remain 30–45 seconds.
- Start intent is saved before network writes. A private Page/source hash ledger
  keeps returned Facebook video IDs; ambiguous starts/uploads/finishes do not
  automatically start new uploads. Re-running reconciles the same ID. Unknown
  initialization needs manual Page reconciliation, not deletion of the ledger.
- Ledger artifacts are private and retained for 90 days; regular runs carry history
  forward. Interrupted runs newer than the retained ledger and listed expired
  history block later submissions. Deleted history cannot be detected: preserve
  private backups and restore them before restarting an established Page.
- Meta documents **30 API-published Reels per Page per rolling 24 hours**. The local
  uploader conservatively caps submissions at 30; other apps consume the same Meta
  allowance. This is not a blanket 200-calls/hour guarantee.
- API access has no per-video rendering charge, but GitHub/private-runner allowances,
  permission review, outages and account restrictions still apply. No paid generation
  or advertising is invoked. Rights approved for YouTube are not automatically rights
  for Facebook: review cross-platform artwork/music permission before activation.
- YouTube made-for-kids metadata is not a Facebook API field. Facebook Page/audience
  policies need their own review; no children's personal data is collected here.

References checked 2026-12-06: Meta [Page Video Reels v27.0 reference](https://developers.facebook.com/docs/graph-api/reference/page/video_reels/)
and [Reels Publishing guide](https://developers.facebook.com/docs/video-api/guides/reels-publishing/).
