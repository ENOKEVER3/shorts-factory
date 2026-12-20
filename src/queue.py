"""Ready-to-post queue: Shorts are rendered and checked hours before their posting slot.

`python -m src.main` with MODE=prepare renders the next Short (voice, pictures, captions, quality
check) and the workflow stores the MP4 as a GitHub Actions artifact. state/queue.json lists what is
ready. A posting run only downloads and uploads; if a paid service runs out or fails, that happens
in the prepare run, never in the middle of a posting slot, and the slot falls back to a live free
render when the queue is empty.

`python -m src.queue fetch` (run by the workflow) downloads the oldest ready Short into out/queue/.
"""
from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import content
from .util import CONFIG, STATE_DIR, ROOT, load_json, log, save_json

QUEUE = STATE_DIR / "queue.json"
DIR = ROOT / "out" / "queue"


def load() -> dict:
    return load_json(QUEUE, {"items": []})


def save(q: dict) -> None:
    save_json(QUEUE, q)


def artifact_name(script_id: str) -> str:
    return f"queued-{script_id}"


def current_revision(item: dict, cfg: dict) -> bool:
    """A revised root story must be rendered again; never change other profiles' queues."""
    if content.PROFILE or cfg.get('channel_name') != 'MAKOKOGW':
        return True
    latest = next((s for s in content.all_scripts() if s['id'] == item['script_id']), None)
    if not latest or not str(latest.get('editorial_revision', '')).startswith('mak-motion-hooks-'):
        return True
    prepared = item.get('script', {})
    # Production normalizes photos through photo_plan.ensure; compare the authored inputs.
    photos = prepared.get('_authored_photos', prepared.get('photos'))
    return photos == latest.get('photos') and all(prepared.get(k) == latest.get(k) for k in (
        'editorial_revision', 'sentences', 'opening_text', 'require_matched_scenes'))


def prune(q: dict, used: set[str], cfg: dict, now: datetime) -> dict:
    """Drop items already posted or older than artifact retention allows."""
    max_age = timedelta(days=int(cfg.get("queue", {}).get("max_age_days", 10)))
    keep = []
    eligible = {s['id'] for s in content.allowed_scripts(cfg)} if cfg.get('priority_script_ids') and not content.PROFILE and cfg.get('channel_name') == 'MAKOKOGW' else None
    for it in q["items"]:
        try:
            age = now - datetime.fromisoformat(it["created_at"])
        except (KeyError, ValueError):
            continue
        if it["script_id"] in used or age > max_age:
            continue
        if eligible is not None and it['script_id'] not in eligible:
            continue
        if not current_revision(it, cfg):
            log(f"Revised story {it['script_id']} needs a fresh render; old artifact is retained on GitHub")
            continue
        keep.append(it)
    q["items"] = keep
    return q


def needs_more(q: dict, cfg: dict, used: set[str] | None = None) -> bool:
    priority = content.priority_ids(cfg, used or set())
    current = [it for it in q['items'] if current_revision(it, cfg)]
    count = sum(it['script_id'] in priority for it in current) if priority else len(current)
    target = int(cfg.get('queue', {}).get('target_ready', 2))
    return count < (min(len(priority), target) if priority else target)


def select_ready(q: dict, cfg: dict, used: set[str]) -> dict | None:
    """Defer older ready files while an explicit priority remains, without deleting them."""
    priority = content.priority_ids(cfg, used)
    candidates = {it['script_id']: it for it in q['items'] if current_revision(it, cfg) and ready_file(it).exists()}
    if priority:
        # Do not let a later prepared priority bypass the first requested story.
        return candidates.get(priority[0])
    return next((it for it in q['items'] if it['script_id'] in candidates), None)


def ready_file(item: dict) -> Path:
    return DIR / f"{item['script_id']}.mp4"


def fetch() -> None:
    """Download the oldest queued Short. Items whose artifact is gone are dropped."""
    q = load()
    cfg = load_json(CONFIG, {})
    q['items'] = [it for it in q['items'] if current_revision(it, cfg)]
    priority = content.priority_ids(cfg, {p['script_id'] for p in load_json(STATE_DIR / 'posted.json', {'posts': []})['posts']})
    if priority:
        rank = {sid: i for i, sid in enumerate(priority)}
        q['items'].sort(key=lambda it: rank.get(it['script_id'], len(rank)))
    DIR.mkdir(parents=True, exist_ok=True)
    while q["items"]:
        it = q["items"][0]
        if priority and it['script_id'] != priority[0]:
            break  # First requested story must render afresh; retain older artifacts.
        if ready_file(it).exists():
            log(f"Queued Short ready: {it['script_id']}")
            break
        cmd = ["gh", "run", "download", str(it["run_id"]), "-n", artifact_name(it["script_id"]), "-D", str(DIR)]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 and ready_file(it).exists():
            log(f"Downloaded queued Short {it['script_id']} from run {it['run_id']}")
            break
        log(f"Queued Short {it['script_id']} unavailable ({proc.stderr.strip()[:200]}); dropping it")
        q["items"].pop(0)
    save(q)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "fetch":
    if os.environ.get("DRY_RUN") == "1":
        log("Dry run: not touching the queue")
    else:
        fetch()
