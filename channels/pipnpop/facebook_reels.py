"""Channel 3 only: explicitly publish a currently approved companion Short.

Never exports episodes, starts production, approves footage, or alters YouTube.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess

from src.facebook import FacebookError, Graph, check_media, publish
from src.util import ROOT, load_json

BASE = ROOT / 'channels' / 'pipnpop'


def checked_release(code: str, enabled: bool, now: datetime | None = None) -> tuple[Path, dict, dict]:
    if not enabled:
        raise FacebookError('Channel 3 Facebook upload requires explicit enable-upload and current footage approval.')
    if not code or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for c in code):
        raise FacebookError('Invalid channel 3 release code.')
    release = BASE / 'releases' / code
    from src.cartoon_publish import verify_approval, episode_metadata
    approval = verify_approval(release)  # existing manifest, footage, metadata, rights and quality gates
    manifest = load_json(release / 'episode.json')
    scheduled = manifest.get('schedule', {}).get('short')
    if scheduled:
        when = datetime.fromisoformat(scheduled.replace('Z', '+00:00'))
        if when.tzinfo is None or when > (now or datetime.now(timezone.utc)):
            raise FacebookError('The approved companion Short is not due yet; do not bypass its release time.')
    short = release / 'exports' / 'promo-short.mp4'
    sha = hashlib.sha256(short.read_bytes()).hexdigest()
    if sha != approval['hashes']['short']:
        raise FacebookError('Companion Short changed after approval; Facebook upload blocked.')
    episode = episode_metadata(manifest)
    # A stable approved-source identity; this is not a claim that YouTube published it.
    post = {'video_id': f'pipnpop-approved-{code}-{sha}', 'source_kind': 'approved_pipnpop_companion',
            'title': f'Pip & Pop! {code}: {episode["title"]} | Adventure Preview'}
    return short, post, episode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--code', required=True)
    parser.add_argument('--enable-upload', action='store_true')
    args = parser.parse_args()
    if os.environ.get('PIPPOP_FB_ENABLED') != 'true':
        print('Channel 3 Facebook disabled. MAKOKOGW and Uriel are not destinations for this Page.')
        return
    source, post, episode = checked_release(args.code, args.enable_upload)
    token = os.environ.get('PIPPOP_FB_PAGE_ACCESS_TOKEN', '') or os.environ.get('FACEBOOK_ACCESSTOKEN', '')
    page = os.environ.get('PIPPOP_FB_PAGE_ID', '')
    if not token or not page:
        raise FacebookError('realaimovies Page identity and publishing access still need verification.')
    work = ROOT / 'out' / 'facebook-pipnpop'
    work.mkdir(parents=True, exist_ok=True)
    video = work / 'facebook-companion.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(source), '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                    '-movflags', '+faststart', str(video)], check=True)
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                         '-show_format', '-of', 'json', str(video)]))
    check_media(info)
    description = f'An adventure preview from Pip & Pop! {args.code}: {episode["title"]}.\n\n#PipAndPop #KidsCartoon\nAI narration / animation illustration.'
    result = publish(video, post, description, page, Graph(token), ROOT / 'out/facebook-ledger/ledger.json')
    print(f'Channel 3 Facebook outcome: {result["stage"]}; Page read-back is required to confirm publication.')


if __name__ == '__main__':
    try:
        main()
    except (FacebookError, ValueError) as exc:
        raise SystemExit(str(exc)) from None