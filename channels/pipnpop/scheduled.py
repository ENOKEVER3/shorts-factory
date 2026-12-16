"""Independent scheduling of already approved Channel 3 exports; never renders."""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import tempfile
import shutil

from src.util import ROOT, load_json

BASE = ROOT / 'channels/pipnpop'
STATE = ROOT / 'out/channel3-scheduled'


def timestamp(value: str) -> datetime:
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Release times require an explicit timezone.')
    return result.astimezone(timezone.utc)


def facebook_window(now: datetime) -> str | None:
    """Provisional lunch/evening tests, not measured audience peaks; 2h catch-up."""
    now = now.astimezone(timezone.utc)
    for hour in (12, 18):
        start = now.replace(hour=hour, minute=0, second=0, microsecond=0)
        if start <= now < start + timedelta(hours=2):
            return start.isoformat()
    return None


def ready(platform: str, now: datetime) -> list[Path]:
    """Only reviewed manifests with explicit release times can enter the queue."""
    from src.cartoon_publish import verify_approval
    candidates = []
    codes = load_json(BASE / 'scheduled-releases.json', [])
    for release in sorted((BASE / 'releases').glob('*')):
        if release.name not in codes:
            continue
        if not (release / 'publication-approval.json').is_file():
            continue
        manifest = load_json(release / 'episode.json', {})
        schedule = manifest.get('schedule', {})
        try:
            short = timestamp(schedule['short'])
            if platform == 'youtube':
                episode = timestamp(schedule['episode'])
                # Upload in advance: YouTube publishes at the hash-reviewed times.
                # Never rewrite an overdue schedule or silently upload it privately.
                if not now + timedelta(minutes=30) < min(episode, short) <= now + timedelta(hours=48):
                    continue
            elif short > now:
                continue
            # Restore split approved footage without re-rendering or changing metadata.
            full = release / 'exports/episode.mp4'
            parts = sorted(full.parent.glob('episode.mp4.part*'))
            if not full.is_file() and parts:
                temp = full.with_suffix('.assembling')
                with temp.open('wb') as output:
                    for part in parts:
                        with part.open('rb') as source:
                            while chunk := source.read(1024 * 1024):
                                output.write(chunk)
                temp.replace(full)
            verify_approval(release)
        except (ValueError, KeyError, OSError) as exc:
            print(f'Skipping {release.name}: {exc}')
            continue
        candidates.append((short, release))
    return [path for _, path in sorted(candidates)]


def gh_json(path: str) -> dict:
    result = subprocess.run(['gh', 'api', path], capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def never_wrote(job: dict) -> bool:
    """True only when GitHub proves no upload/publish step ever started in this job."""
    if job.get('conclusion') in ('success', 'skipped'):
        return True
    steps = job.get('steps') or []
    writes = [s for s in steps if any(w in s.get('name', '').lower() for w in ('upload', 'publish'))
              and not s.get('name', '').lower().startswith(('restore', 'save', 'run pip', 'install'))]
    return bool(writes) and all(s.get('conclusion') == 'skipped' for s in writes)


def restore(platform: str) -> None:
    """Carry private history forward; refuse gaps after interrupted publishers."""
    repo = os.environ['GITHUB_REPOSITORY']
    name = 'facebook-ledger-pipnpop' if platform == 'facebook' else 'channel3-youtube-ledger'
    directory = ROOT / 'out/facebook-ledger' if platform == 'facebook' else BASE / 'state'
    directory.mkdir(parents=True, exist_ok=True)
    artifacts = []
    page = 1
    while True:
        rows = gh_json(f'repos/{repo}/actions/artifacts?per_page=100&page={page}')['artifacts']
        artifacts.extend(a for a in rows if a['name'] == name)
        if len(rows) < 100:
            break
        page += 1
    live = [a for a in artifacts if not a['expired']]
    artifact = max(live, key=lambda a: a['workflow_run']['id'], default=None)
    saved_run = artifact['workflow_run']['id'] if artifact else 0
    workflows = ['pipnpop-scheduled.yml', 'facebook.yml' if platform == 'facebook' else 'pipnpop-publish.yml']
    if platform == 'facebook':
        workflows += ['uriel-facebook.yml', 'pipnpop-builds.yml']
    # Pagination matters: repeated checks must not hide an older interrupted upload.
    for workflow in workflows:
        page = 1
        while True:
            rows = gh_json(f'repos/{repo}/actions/workflows/{workflow}/runs?per_page=100&page={page}')['workflow_runs']
            for run in rows:
                if run['id'] <= saved_run:
                    continue
                if run['conclusion'] in ('failure', 'cancelled', 'timed_out'):
                    jobs = gh_json(f'repos/{repo}/actions/runs/{run["id"]}/jobs?per_page=100')['jobs']
                    if workflow in ('pipnpop-scheduled.yml', 'pipnpop-builds.yml'):
                        jobs = [job for job in jobs if job['name'] == platform]
                    if all(never_wrote(job) for job in jobs) and jobs:
                        continue
                    raise ValueError('Interrupted publisher without newer private history. Reconcile before retrying.')
            if len(rows) < 100 or (rows and min(r['id'] for r in rows) <= saved_run):
                break
            page += 1
    if artifact:
        # gh run download has no overwrite flag and refuses existing files,
        # so fetch into an empty folder and replace the old history from there.
        with tempfile.TemporaryDirectory() as fresh:
            subprocess.run(['gh', 'run', 'download', str(saved_run), '-n', name, '-D', fresh], check=True)
            shutil.copytree(fresh, directory, dirs_exist_ok=True)
    elif artifacts:
        raise ValueError('Private publication history expired; restore it before publishing.')


def run(platform: str, dry_run: bool = False, now: datetime | None = None) -> None:
    now = now or datetime.now(timezone.utc)
    flag = 'PIPPOP_YT_SCHEDULE_ENABLED' if platform == 'youtube' else 'PIPPOP_FB_SCHEDULE_ENABLED'
    if not dry_run and os.environ.get(flag) != 'true':
        print(f'Channel 3 {platform} schedule disabled.')
        return
    slot = facebook_window(now) if platform == 'facebook' else None
    if platform == 'facebook' and slot is None:
        print('Outside the provisional Facebook viewing window.')
        return
    releases = ready(platform, now)
    if not releases:
        print('No complete hash-approved release is ready. No upload or rendering started.')
        return
    if dry_run:
        print(f'Eligible {platform} releases: ' + ', '.join(r.name for r in releases))
        return
    if platform == 'youtube':
        from src.cartoon_publish import publish
        for release in releases[:1]:
            publish(release, True)
        return
    from channels.pipnpop.facebook_reels import checked_release
    from src.facebook import Graph, check_media, publish
    ledger_path = ROOT / 'out/facebook-ledger/ledger.json'
    ledger = load_json(ledger_path, {'entries': {}})
    page = os.environ.get('PIPPOP_FB_PAGE_ID', '')
    if page != '192021378300953':
        raise ValueError('Scheduled Facebook publishing is restricted to Reelaimovies.')
    # One source per window, including pending intents; no burst after missed runs.
    entries = list(ledger['entries'].values())
    if any(e.get('page_id') == page and timestamp(e['started_at']) >= timestamp(slot) for e in entries):
        print('Facebook viewing window already has a submission; no duplicate.')
        return
    token = os.environ.get('PIPPOP_FB_PAGE_ACCESS_TOKEN') or os.environ.get('FACEBOOK_ACCESSTOKEN')
    if not token:
        raise ValueError('Channel 3 Page access is missing.')
    for release in releases:
        source, post, episode = checked_release(release.name, True, now)
        if f"{page}:{post['video_id']}" in ledger['entries']:
            continue
        work = STATE / 'facebook'
        work.mkdir(parents=True, exist_ok=True)
        video = work / 'reel.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(source), '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                        '-movflags', '+faststart', str(video)], check=True)
        info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                         '-show_format', '-of', 'json', str(video)]))
        check_media(info)
        from src.quality import inspect_video
        if not inspect_video(video, {'video': {'width': 1080, 'height': 1920, 'fps': 24}})['passed']:
            raise ValueError('Facebook companion failed measured video/audio quality checks.')
        description = f'Pip & Pop! {episode["title"]}\n\n#PipAndPop #KidsCartoon\nAI narration / animation illustration.'
        result = publish(video, post, description, page, Graph(token), ledger_path, now)
        print(f'Facebook outcome: {result["stage"]}')
        break


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', choices=['youtube', 'facebook'], required=True)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--restore-history', action='store_true')
    args = parser.parse_args()
    if args.restore_history:
        restore(args.platform)
    else:
        run(args.platform, args.dry_run)


if __name__ == '__main__':
    main()