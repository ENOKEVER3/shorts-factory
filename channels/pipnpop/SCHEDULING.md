# Channel 3 approved-export scheduling

The owner authorized unattended publishing, not unattended footage approval.
`pipnpop-scheduled.yml` is independent of MAKOKOGW and Uriel and never generates,
renders or approves a video. It only accepts finished, hash-reviewed episode and
companion exports through the existing validators. The standalone Treehouse
draft is not an approved companion release and is not queued by this change.
`scheduled-releases.json` is an explicit opt-in list of approved release codes;
it starts empty so enabling the schedule cannot repost the old pilot or drafts.

## Viewing windows

YouTube uploads eligible approved pairs up to 48 hours ahead and uses the exact
timezone-qualified `episode.json` release times. Preserve the existing Lagos
schedule: Shorts Sunday 10:00, Tuesday/Friday 17:00; episodes Monday/Wednesday
17:00 and Saturday 10:00. The special Christmas release remains unchanged.
An overdue manifest must be reviewed with a new future schedule, not silently
rewritten or uploaded privately. Allow at least 30 minutes before release.

Facebook checks provisional **13:00 and 19:00 Africa/Lagos** windows, with two-hour
catch-up periods. At most one already-due approved companion is submitted per
window. These are test times, **not verified viewers-online peaks**. Actual
Channel 3 and Page audience-online data is needed to optimize them independently.
GitHub can delay or skip cron runs; exact-minute Facebook delivery is not promised.

## Activation and safety

Repository variables `PIPPOP_YT_SCHEDULE_ENABLED=true` and
`PIPPOP_FB_SCHEDULE_ENABLED=true` activate the independent jobs. Missing variables
disable them. Manual Facebook posting remains a separate, opt-in workflow.
Channel credentials are separate; Facebook is restricted to Reelaimovies Page
192021378300953. No channel 1/2 videos enter this queue.

The manual and scheduled publishers share platform concurrency locks and private
ledger artifacts. Missing/expired history or interrupted runs without newer
saved history block publishing for reconciliation. Returned IDs and pre-write
intents prevent uncertain uploads being retried as new videos. Artifacts retain
90 days; maintain private backups. A failed Facebook job does not block YouTube.
YouTube may restrict unaudited API uploads to private; credentials, quota and
public release must be verified rather than assumed. No paid inference is called;
GitHub runner allowance and API quotas still apply.

Run the workflow manually with `dry_run=true` to inspect eligibility without any
upload. Empty queues are successful no-ops, not proof of successful live posting.