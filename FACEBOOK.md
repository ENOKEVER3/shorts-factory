# Facebook Reels — isolated Channel 2 and Channel 3 publishers

**Reelaimovies** is the confirmed destination for **Channel 3 (Pip & Pop)**.
The house-fire Reel was previously published there. On December 8, 2026, the
owner explicitly confirmed **Uriel (Channel 2)** should post to the **same Page**.
MAKOKOGW remains excluded.
The saved hosted Page token returned Meta error 190/subcode 463 (expired) on
December 8; no new Reel was uploaded during that check. GitHub credentials are
stored independently and their current validity is not established by this check.

## Uriel: independent cross-posting

`uriel-facebook.yml` listens only to completed successful **Uriel Shorts** runs
on the trusted main repository. It does not alter `uriel.yml`, render new footage,
or run within any YouTube job. Only confirmed uploads inside the selected run's
time range qualify; no-op runs and render-only runs produce no Facebook post.
It downloads the exact source video from retained private artifacts, normalizes
a separate audio copy, and checks Facebook media requirements and Page identity.

Set repository variable `URIEL_FB_PAGE_ID=192021378300953` and activate with
`URIEL_FB_ENABLED=true`. The workflow explicitly uses the same saved Reelaimovies
Page token, with an optional `URIEL_FB_PAGE_ACCESS_TOKEN` override. It refuses any
other Page identity. Both Page publishers share the private
`facebook-ledger-pipnpop` artifact, history restoration and `facebook-pipnpop`
concurrency lock. Expired or interrupted history blocks replay; Facebook failures
never block either channel's YouTube job. The workflow is disabled until configured.
Manual dispatch accepts a successful Uriel source run ID and explicit public
upload confirmation. Facebook follows confirmed YouTube uploads; this is not a
claim of measured Facebook viewer-online peaks.

## Owner-authorized scheduled posting

The independent `pipnpop-scheduled.yml` can now be enabled with
`PIPPOP_FB_SCHEDULE_ENABLED=true` and `PIPPOP_YT_SCHEDULE_ENABLED=true`.
It only consumes explicitly queued, completed, hash-approved Pip & Pop companion
releases, never unapproved procedural drafts or old releases selected by accident.
The manual workflow remains opt-in and shares the same private ledger and lock.
Provisional Facebook test windows are 13:00 and 19:00 Africa/Lagos, with two-hour
catch-up; actual audience-online peaks have not been measured. YouTube uses the
reviewed manifest times. See [scheduling safeguards](channels/pipnpop/SCHEDULING.md).
The earlier setup history below is not evidence of a currently valid token.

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
   submitted is not the same as published. Channel 3's approved-export schedule
   is separately enabled; an empty approved queue still posts nothing.

The reusable channel-1 CLI remains unconnected and disabled. Uriel uses only its
new independent adapter and the owner-confirmed shared destination. Shared Page
access is intentional; YouTube credentials, schedules and channel banks stay separate.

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

## 3D build reels

Owner-approved Reelaimovies 3D build reels post through the separate manual
`pipnpop-builds.yml`; see [channels/pipnpop/builds/README.md](channels/pipnpop/builds/README.md).
It shares this Page's private history and lock; its schedule posts to YouTube only, never to the Page.

