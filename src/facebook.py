"""Optional standalone Page Reels publisher. Never imported by YouTube posting.

Credentials belong to GitHub Secrets, not the hosted site. Ambiguous writes
retain their ledger entry and are never automatically replayed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

from .util import save_json, load_json

API_VERSION = 'v27.0'
PROFILES = {'makokogw': ('', 'Shorts Factory'), 'uriel': ('uriel', 'Uriel Shorts')}


class FacebookError(RuntimeError):
    pass


def upload_url_allowed(url: str) -> bool:
    parsed = urlparse(url)
    return (parsed.scheme == 'https' and parsed.hostname == 'rupload.facebook.com'
            and parsed.port in (None, 443) and not parsed.username and not parsed.password
            and parsed.path.startswith('/video-upload/'))


def published(status: dict) -> bool:
    return status.get('publishing_phase', {}).get('status') == 'complete'


def check_media(info: dict) -> None:
    streams = info.get('streams', [])
    video = next((s for s in streams if s.get('codec_type') == 'video'), {})
    audio = next((s for s in streams if s.get('codec_type') == 'audio'), {})
    width, height = int(video.get('width', 0)), int(video.get('height', 0))
    n, d = video.get('avg_frame_rate', '0/1').split('/')
    fps = float(n) / max(float(d), 1)
    duration = float(info.get('format', {}).get('duration', 0))
    if not (width >= 540 and height >= 960 and width * 16 == height * 9):
        raise FacebookError('Reels require a vertical 9:16 video, minimum 540 by 960.')
    if not (3 <= duration <= 90 and 24 <= fps <= 60):
        raise FacebookError('Reels require 3–90 seconds and 24–60 fps.')
    if video.get('codec_name') != 'h264' or video.get('pix_fmt') != 'yuv420p':
        raise FacebookError('This publisher accepts H.264, yuv420p video only.')
    if not (audio.get('codec_name') == 'aac' and int(audio.get('sample_rate', 0)) == 48000
            and int(audio.get('channels', 0)) == 2 and int(audio.get('bit_rate', 0)) >= 128000):
        raise FacebookError('Normalize a separate Facebook copy to stereo AAC, 48 kHz, >=128 kbps.')


class Graph:
    def __init__(self, token: str):
        import requests
        self.session = requests.Session()
        self.token = token

    def call(self, method: str, path: str, **kwargs) -> dict:
        try:
            response = self.session.request(method, f'https://graph.facebook.com/{API_VERSION}/{path}',
                                            headers={'Authorization': f'Bearer {self.token}'},
                                            timeout=(15, 90), allow_redirects=False, **kwargs)
            data = response.json()
        except Exception:
            raise FacebookError('Facebook request outcome unknown; retained ledger, no automatic replay.') from None
        if not response.ok or data.get('error'):
            code = data.get('error', {}).get('code', response.status_code)
            # Provider messages can echo request credentials; deliberately do not print them.
            raise FacebookError(f'Facebook rejected request (code {code}); check Page permissions, token and quota.')
        return data

    def upload(self, url: str, video: Path) -> None:
        if not upload_url_allowed(url):
            raise FacebookError('Facebook returned an untrusted upload destination.')
        try:
            with video.open('rb') as stream:
                response = self.session.post(url, data=stream, timeout=(15, 300), allow_redirects=False,
                    headers={'Authorization': f'OAuth {self.token}', 'offset': '0',
                             'file_size': str(video.stat().st_size), 'Content-Type': 'application/octet-stream'})
            if not response.ok or response.json().get('success') is not True:
                raise ValueError('upload not confirmed')
        except Exception:
            raise FacebookError('Upload outcome unknown; reconcile the saved video ID before retrying.') from None


def publish(video: Path, post: dict, description: str, page_id: str, graph,
            ledger_path: Path, now: datetime | None = None) -> dict:
    if not page_id.isdigit():
        raise FacebookError('A numeric Facebook Page ID is required.')
    identity = graph.call('GET', 'me', params={'fields': 'id,name'})
    if str(identity.get('id')) != page_id:
        raise FacebookError('Page token does not belong to the configured Page; nothing uploaded.')
    ledger = load_json(ledger_path, {'entries': {}})
    entries = ledger['entries']
    key = f"{page_id}:{post['video_id']}"
    digest = hashlib.sha256(video.read_bytes()).hexdigest()
    existing = entries.get(key)
    if existing:
        if existing['sha256'] != digest:
            raise FacebookError('Previously submitted video bytes changed; refusing duplicate publication.')
        if existing['stage'] == 'published':
            return existing
        if existing.get('video_id'):
            state = graph.call('GET', existing['video_id'], params={'fields': 'status'}).get('status', {})
            if published(state):
                existing['stage'] = 'published'
                save_json(ledger_path, ledger)
                return existing
        raise FacebookError('Previous submission is pending or uncertain; no new upload was made.')
    now = now or datetime.now(timezone.utc)
    recent = [e for e in entries.values() if e['page_id'] == page_id
              and datetime.fromisoformat(e['started_at']) > now - timedelta(hours=24)]
    if len(recent) >= 30:
        raise FacebookError('Local 30-Reels-per-rolling-24-hour allowance reached; other apps also count at Meta.')
    entry = {'page_id': page_id, 'source_id': post['video_id'], 'sha256': digest,
             'source_kind': post.get('source_kind', 'confirmed_youtube_upload'),
             'stage': 'initializing', 'started_at': now.isoformat()}
    entries[key] = entry
    save_json(ledger_path, ledger)  # persist intent before a potentially ambiguous write
    result = graph.call('POST', f'{page_id}/video_reels', json={'upload_phase': 'start'})
    video_id = str(result.get('video_id', ''))
    if not video_id.isdigit():
        raise FacebookError('Facebook did not return a valid video ID; reconcile initialization manually.')
    entry.update(video_id=video_id, stage='upload_pending')
    save_json(ledger_path, ledger)
    graph.upload(result.get('upload_url', ''), video)
    entry['stage'] = 'finish_pending'
    save_json(ledger_path, ledger)
    result = graph.call('POST', f'{page_id}/video_reels', json={
        'upload_phase': 'finish', 'video_id': video_id, 'video_state': 'PUBLISHED',
        'title': post['title'], 'description': description, 'is_ai_generated': True})
    if result.get('success') is not True:
        raise FacebookError('Facebook did not confirm publish submission; retained video ID for reconciliation.')
    entry['stage'] = 'submitted'
    save_json(ledger_path, ledger)
    state = graph.call('GET', video_id, params={'fields': 'status'}).get('status', {})
    if published(state):
        entry['stage'] = 'published'
        save_json(ledger_path, ledger)
    return entry


def eligible_posts(posts: list[dict], run: dict) -> list[dict]:
    start = datetime.fromisoformat(run['run_started_at'].replace('Z', '+00:00'))
    end = datetime.fromisoformat(run['updated_at'].replace('Z', '+00:00'))
    result = []
    for post in posts:
        try:
            timestamp = datetime.fromisoformat(post['uploaded_at'])
            if (start <= timestamp <= end and post.get('video_id')
                    and re.fullmatch(r'[A-Za-z0-9_-]+', post.get('script_id', ''))):
                result.append(post)
        except (KeyError, ValueError, TypeError):
            continue
    return result


def gh(*args) -> str:
    proc = subprocess.run(['gh', *args], capture_output=True, text=True)
    if proc.returncode:
        raise FacebookError('Required private GitHub artifact unavailable; no Facebook upload made.')
    return proc.stdout


def crosspost(profile_name: str, run_id: int, ledger_path: Path | None = None) -> None:
    from .util import ROOT
    if profile_name not in PROFILES or run_id <= 0:
        raise FacebookError('A supported profile and positive source run ID are required.')
    profile, workflow = PROFILES[profile_name]
    if os.environ.get('SF_PROFILE', '').strip() != profile:
        raise FacebookError('Selected channel and SF_PROFILE differ; refusing cross-channel bank access.')
    if os.environ.get('FB_ENABLED') != 'true':
        print('Facebook disabled; YouTube unaffected.')
        return
    token, page_id = os.environ.get('FB_PAGE_ACCESS_TOKEN', ''), os.environ.get('FB_PAGE_ID', '')
    if not token or not page_id:
        raise FacebookError('Facebook Page access is not configured; YouTube unaffected.')
    repo = os.environ['GITHUB_REPOSITORY']
    run = json.loads(gh('api', f'repos/{repo}/actions/runs/{run_id}'))
    if not (run.get('name') == workflow and run.get('head_branch') == 'main'
            and run.get('conclusion') == 'success' and run.get('event') in ('schedule', 'workflow_dispatch')
            and run.get('head_repository', {}).get('full_name') == repo):
        raise FacebookError('Only successful trusted main-branch YouTube posting runs are eligible.')
    base = ROOT / 'channels' / profile if profile else ROOT
    posts = eligible_posts(load_json(base / 'state' / 'posted.json', {}).get('posts', []), run)
    # No successful posting record means a dry run, no-op or failed upload: never cross-post.
    from . import content, metadata
    scripts = {s['id']: s for s in content.all_scripts()}
    cfg = load_json(base / 'config.json')
    graph = Graph(token)
    for post in posts:
        script = scripts.get(post['script_id'])
        if not script:
            raise FacebookError('Published script is absent from its own channel bank.')
        directory = ROOT / 'out' / 'facebook' / str(run_id) / post['script_id']
        directory.mkdir(parents=True, exist_ok=True)
        name = ('uriel-short-' if profile else 'short-') + str(run['run_number'])
        try:
            gh('run', 'download', str(run_id), '-R', repo, '-n', name, '-D', str(directory))
        except FacebookError:
            pass
        source = directory / f"{post['script_id']}.mp4"
        if not source.exists():
            # Ready-queue videos are not included in out/*.mp4 by the current posting workflows.
            artifacts = json.loads(gh('api', '--paginate', '--slurp', f'repos/{repo}/actions/artifacts?per_page=100'))
            artifact = next((a for page in artifacts for a in page.get('artifacts', [])
                if a['name'] == f"queued-{post['script_id']}" and not a['expired']), None)
            if not artifact:
                raise FacebookError('Rendered queue artifact expired or absent; no substitute video uploaded.')
            gh('run', 'download', str(artifact['workflow_run']['id']), '-R', repo,
               '-n', artifact['name'], '-D', str(directory))
        if not source.exists():
            raise FacebookError('Exact published script video could not be retrieved.')
        # Separate copy: do not change the YouTube video or its posting workflow.
        video = directory / 'facebook.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(source), '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                        '-movflags', '+faststart', str(video)], check=True)
        info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                            '-show_format', '-of', 'json', str(video)]))
        check_media(info)
        result = publish(video, post, metadata.description(script, cfg), page_id, graph,
                         ledger_path or ROOT / 'out' / 'facebook-ledger' / 'ledger.json')
        print(f"Facebook outcome: {result['stage']} (published requires confirmed read-back).")


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--profile', choices=PROFILES, required=True)
    parser.add_argument('--run-id', type=int, required=True)
    args = parser.parse_args()
    crosspost(args.profile, args.run_id)


if __name__ == '__main__':
    try:
        main()
    except FacebookError as exc:
        raise SystemExit(str(exc)) from None