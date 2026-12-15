"""Channel 3 only: post one owner-approved Reelaimovies 3D build reel.

Manual and hash-bound. Never renders, never approves footage, never touches the
Pip & Pop cartoon releases, their journal, or MAKOKOGW/Uriel.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from src.util import ROOT, load_json

BASE = ROOT / 'channels' / 'pipnpop'
BUILDS = BASE / 'builds'
PAGE_ID = '192021378300953'  # Reelaimovies; the only Facebook destination
SLUG = re.compile(r'^[a-z0-9][a-z0-9-]{0,60}$')


class BuildError(RuntimeError):
    pass


def load_build(slug: str, root: Path | None = None) -> tuple[Path, dict]:
    if not SLUG.match(slug or ''):
        raise BuildError('Invalid build name.')
    folder = (root or BUILDS) / slug
    meta = load_json(folder / 'build.json', None)
    if not isinstance(meta, dict) or meta.get('slug') != slug:
        raise BuildError('Build is not registered for Channel 3.')
    if meta.get('approved') is not True or not meta.get('approval'):
        raise BuildError('Build has no recorded owner approval; nothing posted.')
    if not re.fullmatch(r'[0-9a-f]{64}', meta.get('sha256', '')):
        raise BuildError('Build approval must name the exact file hash.')
    if meta.get('made_for_kids') is not False:
        raise BuildError('3D build reels are general-audience; made_for_kids must be explicitly false.')
    title, tags = meta.get('title', ''), meta.get('tags', [])
    if not title or len(title) > 100 or sum(len(t) + 1 for t in tags) > 500:
        raise BuildError('YouTube metadata is missing or exceeds title/tag limits.')
    return folder, meta


def assemble(folder: Path, meta: dict, work: Path) -> Path:
    """Rebuild the approved file from its committed parts and verify every byte."""
    parts = sorted(folder.glob('reel.mp4.part*'))
    if not parts:
        raise BuildError('Approved reel file is missing from the repository.')
    work.mkdir(parents=True, exist_ok=True)
    video = work / 'reel.mp4'
    digest = hashlib.sha256()
    with video.open('wb') as output:
        for part in parts:
            data = part.read_bytes()
            digest.update(data)
            output.write(data)
    if digest.hexdigest() != meta['sha256']:
        video.unlink()
        raise BuildError('Reel changed after approval; posting blocked.')
    return video


def probe(video: Path) -> dict:
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                               '-show_format', '-of', 'json', str(video)]))


def check_vertical(info: dict) -> None:
    video = next((s for s in info.get('streams', []) if s.get('codec_type') == 'video'), {})
    audio = next((s for s in info.get('streams', []) if s.get('codec_type') == 'audio'), None)
    width, height = int(video.get('width', 0)), int(video.get('height', 0))
    duration = float(info.get('format', {}).get('duration', 0))
    if not (width >= 540 and width * 16 == height * 9):
        raise BuildError('Only vertical 9:16 reels may be posted.')
    if not 3 <= duration <= 60 or audio is None:
        raise BuildError('Reel must run 3–60 seconds and carry sound.')


def channel_client():
    """Channel 3 credentials only, with the existing alternate key-pair fallback."""
    from src.cartoon_publish import client
    from src.youtube import verify_channel
    expected = load_json(BASE / 'config.json')['expected_channel_id']
    try:
        yt = client()
        verify_channel(yt, expected)
    except Exception:  # noqa: BLE001 - provider text may echo credentials
        if not os.environ.get('PIPPOP_ALT_CLIENT_ID'):
            raise BuildError('Channel 3 YouTube sign-in failed; nothing uploaded.') from None
        os.environ['PIPPOP_YT_CLIENT_ID'] = os.environ['PIPPOP_ALT_CLIENT_ID']
        os.environ['PIPPOP_YT_CLIENT_SECRET'] = os.environ.get('PIPPOP_ALT_CLIENT_SECRET', '')
        try:
            yt = client()
            verify_channel(yt, expected)
        except Exception:  # noqa: BLE001
            raise BuildError('Channel 3 YouTube sign-in failed with both key pairs; nothing uploaded.') from None
    return yt, expected


def existing_titles(yt, limit: int = 200) -> set[str]:
    rows = yt.channels().list(part='contentDetails', mine=True).execute().get('items', [])
    playlist = rows[0]['contentDetails']['relatedPlaylists']['uploads'] if rows else ''
    titles, token = set(), None
    while playlist and len(titles) < limit:
        try:
            page = yt.playlistItems().list(part='snippet', playlistId=playlist, maxResults=50, pageToken=token).execute()
        except Exception as exc:  # noqa: BLE001
            if getattr(getattr(exc, 'resp', None), 'status', None) == 404:
                break  # a channel with no uploads has no playlist yet
            raise
        titles.update(item['snippet']['title'] for item in page.get('items', []))
        token = page.get('nextPageToken')
        if not token:
            break
    return titles


def post_youtube(meta: dict, video: Path, enable: bool) -> str:
    yt, expected = channel_client()
    if meta['title'] in existing_titles(yt):
        print('YouTube: this build is already on the channel; no duplicate uploaded.')
        return 'duplicate'
    if not enable:
        print('YouTube check OK: Channel 3 verified, reel intact, not yet posted. No upload.')
        return 'checked'
    from src.youtube import upload
    cfg = {'expected_channel_id': expected, 'category_id': '1', 'language': 'en', 'privacy_status': 'public'}
    video_id = upload(yt, video, meta['title'], meta['description'], meta['tags'], cfg)
    rows = yt.videos().list(part='snippet,status', id=video_id).execute().get('items', [])
    if len(rows) != 1 or rows[0]['snippet'].get('channelId') != expected:
        raise BuildError(f'Uploaded video {video_id} could not be confirmed on Channel 3; reconcile manually.')
    status = rows[0]['status']
    print(f"YouTube uploaded: https://youtube.com/shorts/{video_id} "
          f"privacy={status.get('privacyStatus')} made_for_kids={status.get('madeForKids')}")
    if status.get('privacyStatus') != 'public':
        print('YouTube kept the upload non-public; switch it to Public in YouTube Studio.')
    return video_id


def post_facebook(meta: dict, video: Path, enable: bool, work: Path) -> str:
    from src.facebook import FacebookError, Graph, check_media, publish
    if os.environ.get('PIPPOP_FB_ENABLED') != 'true':
        print('Channel 3 Facebook is switched off.')
        return 'disabled'
    if os.environ.get('PIPPOP_FB_PAGE_ID', '') != PAGE_ID:
        raise BuildError('Build reels may only go to the Reelaimovies Page.')
    token = os.environ.get('PIPPOP_FB_PAGE_ACCESS_TOKEN', '') or os.environ.get('FACEBOOK_ACCESSTOKEN', '')
    if not token:
        raise BuildError('Reelaimovies Page access is missing.')
    copy = work / 'facebook-reel.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(video), '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                    '-movflags', '+faststart', str(copy)], check=True)
    check_media(probe(copy))
    graph = Graph(token)
    if not enable:
        if str(graph.call('GET', 'me', params={'fields': 'id,name'}).get('id')) != PAGE_ID:
            raise FacebookError('Saved Facebook access is not the Reelaimovies Page; nothing uploaded.')
        print('Facebook check OK: Reelaimovies Page verified, reel ready. No upload.')
        return 'checked'
    post = {'video_id': f"reelaimovies-build-{meta['slug']}-{meta['sha256']}",
            'source_kind': 'approved_reelaimovies_build', 'title': meta.get('facebook_title') or meta['title']}
    ledger = ROOT / 'out/facebook-ledger/ledger.json'
    # A changed normalised copy on retry is refused by the shared ledger rather than reposted.
    result = publish(copy, post, meta.get('facebook_description') or meta['description'], PAGE_ID, graph, ledger)
    print(f"Facebook outcome: {result['stage']}; confirm the Reel on the Page.")
    return result['stage']


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', required=True)
    parser.add_argument('--platform', choices=['youtube', 'facebook'], required=True)
    parser.add_argument('--enable-upload', action='store_true')
    args = parser.parse_args()
    folder, meta = load_build(args.build)
    work = ROOT / 'out' / 'builds' / args.build
    video = assemble(folder, meta, work)
    check_vertical(probe(video))
    if args.platform == 'youtube':
        post_youtube(meta, video, args.enable_upload)
    else:
        post_facebook(meta, video, args.enable_upload, work)


if __name__ == '__main__':
    from src.facebook import FacebookError
    try:
        main()
    except (BuildError, FacebookError, ValueError) as exc:
        raise SystemExit(str(exc)) from None
