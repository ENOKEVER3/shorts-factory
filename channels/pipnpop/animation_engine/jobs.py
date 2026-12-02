"""Export a self-contained render job bundle for the free Kaggle GPU notebook."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from . import models, prompts, shots

HERE = Path(__file__).resolve().parent
PIPNPOP = HERE.parent

def build_job(
    episode: dict[str, Any],
    scene_ids: list[str] | None = None,
    model: str = "ltx-video-2b-distilled",
    measured_durations: dict[str, float] | None = None,
) -> dict[str, Any]:
    clip_len = models.clip_seconds(model)
    scenes = episode.get("scenes", [])
    if scene_ids:
        scenes = [s for s in scenes if s.get("id") in scene_ids]

    planned_shots: list[dict[str, Any]] = []
    for sc in scenes:
        scene_shots = shots.plan_scene(sc, clip_len, measured_durations)
        for sh in scene_shots:
            planned_shots.append({
                "scene_id": sc["id"],
                "shot_index": sh["shot_index"],
                "start": sh["start"],
                "end": sh["end"],
                "duration": sh["duration"],
                "characters": sh["characters"],
                "speaking": sh["speaking"],
                "dialogue_text": sh["dialogue_text"],
                "prompt": prompts.build_shot_prompt(sh, sc),
                "negative_prompt": prompts.NEGATIVE_PROMPT,
                "references": prompts.shot_references(sh["characters"]),
            })

    candidate = models.CANDIDATES[model]
    return {
        "format_version": "1.0",
        "episode_id": episode.get("episode_id", "S01E01"),
        "title": episode.get("title", ""),
        "model": {
            "name": model,
            "display_name": candidate.display_name,
            "architecture": candidate.architecture,
            "verified": candidate.verified,
            "verification_notes": candidate.verification_notes,
        },
        "publish": False,
        "is_draft": True,
        "total_shots": len(planned_shots),
        "shots": planned_shots,
    }

def export_job(job: dict[str, Any], episode_code: str = "S01E01") -> Path:
    out_dir = PIPNPOP / "production" / episode_code / "ai_animation"
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = job["model"]["name"].replace("/", "-").lower()
    dest = out_dir / f"job-{slug}.json"
    dest.write_text(json.dumps(job, indent=2))
    return dest

def validate(job: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    m = job.get("model", {})
    if not m.get("verified"):
        issues.append(f"Model {m.get('name')} claim is unverified: {m.get('verification_notes')}")
    if job.get("publish"):
        issues.append("Fatal: animation engine draft job has publish=True")
    if not job.get("shots"):
        issues.append("Job has no shots")
    return issues
