"""Channel 3 only: approved exports, made-for-kids uploads and durable retry guards."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

from .cartoon_production import digest, validate_timeline, probe_video
from .util import ROOT, load_json, save_json
from .youtube import verify_channel, RETRIABLE_STATUS, MAX_RETRIES

BASE = ROOT / "channels/pipnpop"


def episode_metadata(manifest: dict) -> dict:
    campaign = manifest.get("campaign")
    if campaign and campaign != "christmas-2026":
        raise ValueError("Unknown episode campaign.")
    if campaign:
        rows = load_json(BASE / "christmas-2026.json")["episodes"]
    else:
        rows = [e for s in load_json(BASE / "episodes.json")["seasons"] for e in s["episodes"]]
    episode = next((e for e in rows if e["code"] == manifest["code"]), None)
    if not episode or episode["title"] != manifest["title"]:
        raise ValueError("Episode title/code must match its reviewed directory.")
    return episode


def approval_snapshot(base: Path) -> dict:
    paths = {"manifest": base / "episode.json", "episode": base / "exports/episode.mp4",
             "short": base / "exports/promo-short.mp4", "promo": base / "exports/promo.json"}
    if any(not p.is_file() for p in paths.values()):
        raise ValueError("Render the completed episode and its companion Short first.")
    manifest = load_json(paths["manifest"])
    render = load_json(base / "exports/render.json", {})
    promo = load_json(paths["promo"])
    hashes = {key: digest(p) for key, p in paths.items()}
    hashes["metadata"] = hashlib.sha256(json.dumps(episode_metadata(manifest), sort_keys=True).encode()).hexdigest()
    if render.get("manifest_sha256") != hashes["manifest"] or render.get("episode_sha256") != hashes["episode"]:
        raise ValueError("Episode does not match the current assembled manifest.")
    if promo.get("source_sha256") != hashes["episode"] or promo.get("short_sha256") != hashes["short"]:
        raise ValueError("Companion Short must be extracted from this exact completed episode.")
    probe_video(paths["episode"], validate_timeline(manifest), 1920, 1080)
    probe_video(paths["short"], promo["duration"], 1080, 1920)
    if not 30 <= promo["duration"] <= 45:
        raise ValueError("Promotional Shorts must last 30–45 seconds.")
    return {"code": manifest["code"], "hashes": hashes}


def approve(base: Path, quality: bool, licenses: bool) -> None:
    if not quality or not licenses:
        raise ValueError("Confirm manual animation/audio/caption review and commercial-use licence review.")
    record = approval_snapshot(base)
    record.update({"quality_reviewed": True, "licenses_reviewed": True, "approved_at": datetime.now(timezone.utc).isoformat()})
    save_json(base / "publication-approval.json", record)


def verify_approval(base: Path) -> dict:
    current = approval_snapshot(base)
    approval = load_json(base / "publication-approval.json", {})
    if approval.get("hashes") != current["hashes"] or approval.get("code") != current["code"] or not approval.get("quality_reviewed") or not approval.get("licenses_reviewed"):
        raise ValueError("Publication approval is missing or stale. Review the current exports again.")
    return current


def scheduled_status(value: str) -> dict:
    status = {"privacyStatus": "private", "selfDeclaredMadeForKids": True, "embeddable": True}
    if value:
        when = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if when.tzinfo is None or when <= datetime.now(timezone.utc):
            raise ValueError("Schedule requires a future timezone-qualified timestamp.")
        status["publishAt"] = when.astimezone(timezone.utc).isoformat()
    return status


def upload_body(episode: dict, kind: str, full_url: str, scheduled: str) -> dict:
    if kind == "episode":
        title, description, tags = episode["youtube_title"], episode["description"], episode["tags"]
    else:
        if not full_url.startswith("https://www.youtube.com/watch?v="):
            raise ValueError("Upload and verify the full episode before its Short.")
        title = f'Pip & Pop! {episode["code"]}: {episode["title"]} | Adventure Preview #Shorts'
        description = f'An exciting moment from {episode["code"]}: {episode["title"]}.\nWatch the full adventure: {full_url}\n\n#PipAndPop #KidsCartoon #{episode["code"]} #Shorts'
        tags = episode["tags"] + ["episode preview", "shorts"]
    # Never claim unverified ownership of every generated asset in metadata.
    description = description.replace("All characters, music and sound are original.\n\n", "")
    if len(title) > 100 or sum(len(t) + 1 for t in tags) > 500:
        raise ValueError("YouTube metadata exceeds title/tag limits.")
    return {"snippet": {"title": title, "description": description[:4900], "tags": tags,
                        "categoryId": "1", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": scheduled_status(scheduled)}


def client():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    names = ("PIPPOP_YT_CLIENT_ID", "PIPPOP_YT_CLIENT_SECRET", "PIPPOP_YT_REFRESH_TOKEN")
    if any(not os.environ.get(n) for n in names):
        raise ValueError("Authorize Channel 3 and supply its separate PIPPOP_YT credentials.")
    credentials = Credentials(None, refresh_token=os.environ[names[2]], token_uri="https://oauth2.googleapis.com/token",
                              client_id=os.environ[names[0]], client_secret=os.environ[names[1]],
                              scopes=["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"])
    credentials.refresh(Request())
    return build("youtube", "v3", credentials=credentials, cache_discovery=False)


def read_back(yt, video_id: str, expected: str) -> dict:
    rows = yt.videos().list(part="snippet,status", id=video_id).execute().get("items", [])
    if len(rows) != 1 or rows[0]["snippet"].get("channelId") != expected or rows[0]["status"].get("selfDeclaredMadeForKids") is not True:
        raise RuntimeError("Upload ownership or made-for-kids verification failed; stop and reconcile manually.")
    return rows[0]


def publish(base: Path, allow_upload: bool) -> dict:
    """Local advisory lock prevents overlapping upload invocations sharing the journal."""
    import fcntl
    lock = BASE / "state/cartoon-publications.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open("a") as handle:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError("Another cartoon upload is running; wait for it to finish.") from exc
        try:
            return _publish_locked(base, allow_upload)
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _publish_locked(base: Path, allow_upload: bool) -> dict:
    if not allow_upload:
        raise ValueError("Uploading requires the explicit --enable-upload switch and current approval.")
    approved = verify_approval(base)
    cfg = load_json(BASE / "config.json")
    manifest = load_json(base / "episode.json")
    episode = episode_metadata(manifest)
    state_path = BASE / "state/cartoon-publications.json"
    state = load_json(state_path, {})
    pair = state.setdefault(approved["code"], {})
    yt = client()
    verify_channel(yt, cfg["expected_channel_id"])
    from googleapiclient.http import MediaFileUpload
    from googleapiclient.errors import HttpError
    for kind, filename in (("episode", "episode.mp4"), ("short", "promo-short.mp4")):
        existing = pair.get(kind, {})
        if existing.get("video_id"):
            read_back(yt, existing["video_id"], cfg["expected_channel_id"])
            if existing.get("sha256") != approved["hashes"][kind]:
                raise ValueError("Episode code already uploaded with different content; do not republish it.")
            continue
        if existing.get("status") in ("uploading", "unknown"):
            raise ValueError("A previous upload has an uncertain outcome. Reconcile it before retrying to avoid duplicates.")
        full_url = pair.get("episode", {}).get("url", "")
        body = upload_body(episode, kind, full_url, manifest.get("schedule", {}).get(kind, ""))
        pair[kind] = {"status": "uploading", "sha256": approved["hashes"][kind]}
        save_json(state_path, state)
        try:
            verify_channel(yt, cfg["expected_channel_id"])
            request = yt.videos().insert(part="snippet,status", body=body,
                                        media_body=MediaFileUpload(str(base / "exports" / filename), mimetype="video/mp4", resumable=True))
            response, attempts = None, 0
            while response is None:
                try:
                    progress, response = request.next_chunk()
                    if progress:
                        print(f'{kind}: {round(progress.progress()*100)}%')
                except HttpError as error:
                    if error.resp.status not in RETRIABLE_STATUS or attempts >= MAX_RETRIES:
                        raise
                    attempts += 1
                    time.sleep(min(2**attempts + random.random(), 120))
            video_id = response["id"]
            # Persist the known ID before verification: retries cannot create a second upload.
            pair[kind].update({"video_id": video_id, "url": f"https://www.youtube.com/watch?v={video_id}", "status": "verification_pending"})
            save_json(state_path, state)
            read_back(yt, video_id, cfg["expected_channel_id"])
            pair[kind]["status"] = "scheduled" if body["status"].get("publishAt") else "private"
            save_json(state_path, state)
        except Exception:
            if not pair[kind].get("video_id"):
                pair[kind]["status"] = "unknown"
                save_json(state_path, state)
            raise
    promo = load_json(base / "exports/promo.json")
    promo.update({"full_episode_url": pair["episode"]["url"], "short_url": pair["short"]["url"], "status": pair["short"]["status"]})
    save_json(base / "exports/promo-publication.json", promo)
    return pair


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["approve", "upload"])
    p.add_argument("workspace", type=Path)
    p.add_argument("--quality-reviewed", action="store_true")
    p.add_argument("--licenses-reviewed", action="store_true")
    p.add_argument("--enable-upload", action="store_true")
    args = p.parse_args()
    if args.action == "approve":
        approve(args.workspace, args.quality_reviewed, args.licenses_reviewed)
    else:
        publish(args.workspace, args.enable_upload)


if __name__ == "__main__":
    main()