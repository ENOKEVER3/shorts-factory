"""Free stock footage: subject-matched automatic B-roll plus hash-reviewed reuse.

Rendering asks `auto_clip` for a strictly tag-matched clip inside a time budget;
every miss returns None so the caller keeps its matched-photo path.
Stock footage is illustrative B-roll, not evidence of a historical crime.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

from src.util import ROOT

LICENSES = {
    'pexels': 'https://www.pexels.com/license/',
    'pixabay': 'https://pixabay.com/service/license-summary/',
}
MAX_BYTES = 40_000_000
STANDARD = (540, 720)   # (portrait width, landscape height) that survive a 9:16 centre crop
SHARP = (1080, 1440)     # profiles that ask for `"quality": "high"`: no visible upscaling on a phone


def _public_url(url: str, domains: tuple[str, ...]) -> bool:
    parsed = urllib.parse.urlsplit(url)
    host = parsed.hostname or ''
    return parsed.scheme == 'https' and not parsed.username and not parsed.password and any(
        host == d or host.endswith('.' + d) for d in domains)


def _matches(query: str, text: str) -> bool:
    import re
    terms = lambda s: {w.rstrip('s') for w in re.findall(r'[a-z0-9]+', s.lower())}
    wanted = terms(query)
    return bool(wanted) and wanted.issubset(terms(text))


def _usable(width: int, height: int, min_size: tuple[int, int] = STANDARD) -> bool:
    """Portrait needs enough width; landscape needs enough height to survive a 9:16 centre crop."""
    return (height > width >= min_size[0] or width >= height >= min_size[1]) and max(width, height) <= 2560


def candidates(provider: str, query: str, data: dict, limit: int = 2,
               min_size: tuple[int, int] = STANDARD, min_seconds: float = 0) -> list[dict]:
    """Accept tagged live-action files (portrait first); never trust search rank alone."""
    out = []
    for item in data.get('videos' if provider == 'pexels' else 'hits', []):
        page = item.get('url' if provider == 'pexels' else 'pageURL', '')
        text = item.get('tags', '') if provider == 'pixabay' else ' '.join([
            item.get('description', ''), item.get('title', ''),
            urllib.parse.unquote(urllib.parse.urlsplit(page).path).replace('-', ' ')])
        if not _matches(query, text) or (provider == 'pixabay' and item.get('type') != 'film'):
            continue
        if min_seconds and float(item.get('duration') or 0) < min_seconds:
            continue  # a clip shorter than its sentence would visibly loop
        files = item.get('video_files', []) if provider == 'pexels' else list(item.get('videos', {}).values())
        files = [f for f in files if _usable(f.get('width', 0), f.get('height', 0), min_size)
                 and f.get('size', 0) <= MAX_BYTES
                 and _public_url(f.get('link', f.get('url', '')), ('pexels.com', 'pixabay.com'))
                 and (provider != 'pexels' or f.get('file_type') == 'video/mp4')]
        if not files or not _public_url(page, (provider + '.com',)):
            continue
        # Nearest to a 1080 px short side: sharp after the crop without oversized downloads.
        f = min(files, key=lambda x: (abs(min(x['width'], x['height']) - 1080), x['width'] * x['height']))
        out.append({'provider': provider, 'query': query, 'source_page': page,
                    'license_url': LICENSES[provider], 'description': text,
                    'creator': (item.get('user') or {}).get('name', '') if provider == 'pexels' else item.get('user', ''),
                    'portrait': f['height'] > f['width'],
                    'download_url': f.get('link', f.get('url', ''))})
    out.sort(key=lambda c: not c['portrait'])
    return out[:limit]


def search(provider: str, query: str, cache: Path, limit: int = 2, **quality) -> list[dict]:
    key = os.environ.get('PEXELS_API_KEY' if provider == 'pexels' else 'PIXABAY_API_KEY')
    if not key:
        return []
    cache.mkdir(parents=True, exist_ok=True)
    dst = cache / (hashlib.sha256((provider + ':' + query).encode()).hexdigest() + '.json')
    if dst.exists() and time.time() - dst.stat().st_mtime < 86400:
        return candidates(provider, query, json.loads(dst.read_text()), limit, **quality)
    headers = {'User-Agent': 'shorts-factory/1.0'}
    if provider == 'pexels':
        url = 'https://api.pexels.com/v1/videos/search?' + urllib.parse.urlencode(
            {'query': query, 'per_page': 30})
        headers['Authorization'] = key
    else:
        url = 'https://pixabay.com/api/videos/?' + urllib.parse.urlencode(
            {'key': key, 'q': query, 'video_type': 'film', 'safesearch': 'true', 'per_page': 30})
    # Do not log URLs: Pixabay puts its private key in the query string.
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=10) as response:
        data = json.loads(response.read(2_000_000))
    dst.write_text(json.dumps(data))
    return candidates(provider, query, data, limit, **quality)


def download(candidate: dict, dst: Path, deadline: float | None = None,
             min_size: tuple[int, int] = STANDARD) -> str:
    url = candidate['download_url']
    if not _public_url(url, ('pexels.com', 'pixabay.com')):
        raise ValueError('Unsupported stock media host')
    try:
        data = bytearray()
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'shorts-factory/1.0'}),
                                    timeout=20) as response:
            if not _public_url(response.geturl(), ('pexels.com', 'pixabay.com')):
                raise ValueError('Unsupported redirect')
            while chunk := response.read(1_000_000):
                data += chunk
                if len(data) > MAX_BYTES:
                    raise ValueError('Stock clip exceeds 40 MB limit')
                if deadline is not None and time.monotonic() > deadline:
                    raise TimeoutError('Stock clip download exceeded the footage budget')
        dst.write_bytes(data)
        if not valid_clip(dst, min_size):
            raise ValueError('Invalid or undersized video')
        return hashlib.sha256(data).hexdigest()
    except Exception:
        dst.unlink(missing_ok=True)
        raise


def valid_clip(path: Path, min_size: tuple[int, int] = STANDARD) -> bool:
    try:
        result = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format',
                                 '-of', 'json', str(path)], capture_output=True, text=True, timeout=10, check=True)
        data = json.loads(result.stdout)
        stream = next(s for s in data['streams'] if s.get('codec_type') == 'video')
        return (_usable(int(stream['width']), int(stream['height']), min_size)
                and 0.5 <= float(data['format']['duration']) <= 180
                and path.stat().st_size <= MAX_BYTES)
    except (OSError, ValueError, KeyError, StopIteration, subprocess.SubprocessError):
        return False


def auto_clip(queries: list[str], ordinal: int, deadline: float, cache: Path | None = None, *,
              min_size: tuple[int, int] = STANDARD, min_seconds: float = 0,
              note: str = 'not case evidence') -> tuple[Path, str] | None:
    """Subject-matched clip for one sentence, or None so the caller keeps its matched photo.

    `ordinal` rotates through candidates so repeated subjects show different footage.
    Never raises: quotas, outages and budget overruns must not hold a Short.
    """
    cache = cache or Path.home() / '.cache/shorts-factory/stock-video'
    for query in queries:
        for provider in LICENSES:
            if time.monotonic() >= deadline:
                return None
            try:
                found = search(provider, query, cache, limit=8,
                               **({} if (min_size, min_seconds) == (STANDARD, 0)
                                  else {'min_size': min_size, 'min_seconds': min_seconds}))
            except Exception:
                continue
            for candidate in found[ordinal % len(found):] + found[:ordinal % len(found)] if found else []:
                if time.monotonic() >= deadline:
                    return None
                clips = cache / 'clips'
                clips.mkdir(parents=True, exist_ok=True)
                dst = clips / (hashlib.sha256(candidate['download_url'].encode()).hexdigest() + '.mp4')
                try:
                    if not (dst.exists() and valid_clip(dst, min_size)):
                        tmp = dst.with_name(f'{dst.stem}.{os.getpid()}.{ordinal}.part.mp4')
                        download(candidate, tmp, deadline, *(() if min_size == STANDARD else (min_size,)))
                        tmp.replace(dst)
                except Exception:
                    continue
                return dst, (f"Illustrative stock footage by {candidate['creator'] or 'a contributor'} on "
                             f"{provider.title()}: {candidate['source_page']} | {candidate['license_url']} "
                             f"({note})")
    return None


def reviewed_clip(script: dict, index: int, root: Path | None = None) -> tuple[Path, str] | None:
    directory = (root or ROOT / 'content' / 'stock-video') / script['id']
    manifest = directory / 'review.json'
    if not manifest.exists():
        return None
    try:
        records = json.loads(manifest.read_text())
        if not isinstance(records, list):
            return None
        for record in records:
            if not isinstance(record, dict):
                continue
            provider = record.get('provider')
            if record.get('scene') != index + 1 or record.get('sentence') != script['sentences'][index]:
                continue
            if (provider not in LICENSES or record.get('license_url') != LICENSES[provider]
                    or not _public_url(record.get('source_page', ''), (provider + '.com',))
                    or not record.get('creator') or not record.get('reviewed_by')
                    or any(record.get(k) is not True for k in
                           ('approved', 'subject_matches', 'commercial_use_checked', 'people_context_checked'))):
                continue
            # Resolve only a local basename, never an arbitrary path from a manifest.
            name = record.get('file', '')
            if not name or Path(name).name != name or not name.endswith('.mp4'):
                continue
            path = directory / name
            if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
                continue
            if hashlib.sha256(path.read_bytes()).hexdigest() != record.get('sha256') or not valid_clip(path):
                continue
            credit = (f"Illustrative stock footage by {record['creator']} on {provider.title()}: "
                      f"{record['source_page']} | {record['license_url']} (not case evidence)")
            return path, credit
    except (OSError, ValueError, TypeError, KeyError):
        return None
    return None


def main():
    parser = argparse.ArgumentParser(description='Download a small draft shortlist; never publish or approve it.')
    parser.add_argument('--script', required=True)
    parser.add_argument('--scene', required=True, type=int, help='One-based sentence number')
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    from channels.uriel.visual_plan import resolve
    bank = json.loads((ROOT / 'channels/uriel/scripts.json').read_text())
    script = next(s for s in bank if s['id'] == args.script)
    if not 1 <= args.scene <= len(script['sentences']):
        parser.error('Scene is outside this script')
    plan = resolve(script, list(zip(script['visuals'], script['photos'])))
    photo = plan[args.scene - 1][1]
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = args.out / 'review.json'
    if manifest.exists():
        parser.error('Use a new output folder; existing reviews must not be overwritten')
    records = []
    for provider in LICENSES:
        try:
            results = search(provider, photo['query'], Path.home() / '.cache/shorts-factory/stock-video')
        except Exception:
            print(f'{provider}: unavailable; no quota retries or paid fallback')
            continue
        for candidate in results:
            dst = args.out / f'scene_{args.scene:02d}_{provider}_{len(records):02d}.mp4'
            try:
                digest = download(candidate, dst)
            except Exception:
                continue
            records.append({**{k: v for k, v in candidate.items() if k != 'download_url'},
                'scene': args.scene, 'sentence': script['sentences'][args.scene - 1],
                'file': dst.name, 'sha256': digest, 'approved': False, 'reviewed_by': '',
                'subject_matches': False, 'commercial_use_checked': False, 'people_context_checked': False})
    manifest.write_text(json.dumps(records, indent=2))
    print(f'{len(records)} unapproved draft candidates; watch and check licences before approval.')


if __name__ == '__main__':
    main()