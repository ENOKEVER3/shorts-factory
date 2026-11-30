"""Connected, local-only Pip & Pop production; no animation or approval is fabricated."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from .cartoon_production import (prepare, draft_instrumental, draft_dialogue,
                                render_animatic, assemble, promotional_short,
                                digest, safe_file, validate_timeline)
from .util import ROOT, load_json, save_json

PROFILE = ROOT / "channels/pipnpop"


def initialize(base: Path, code: str) -> dict:
    if not re.fullmatch(r"S\d{2}E\d{2}", code):
        raise ValueError("Choose an episode code such as S01E01.")
    if (base / "episode.json").exists():
        raise ValueError("Workspace already exists. Export or back it up; never overwrite approvals.")
    source = PROFILE / "production/christmas-2026" / code / "episode.json"
    if not source.is_file():
        raise ValueError("This episode is a story outline, not a completed screenplay workspace yet.")
    manifest = load_json(source)
    prepare(manifest, base)
    (base / "SCREENPLAY.md").write_text(source.with_name("SCREENPLAY.md").read_text())
    return manifest


def readiness(manifest: dict, base: Path) -> dict:
    validate_timeline(manifest)

    def unchanged(relative: str, sha: str) -> bool:
        path = safe_file(base, relative)
        return bool(sha and path.is_file() and digest(path) == sha)

    art = sum(bool(a.get("approved") and a.get("license_reviewed") and a.get("license")
                   and a.get("source") and unchanged(a.get("path", ""), a.get("sha256", "")))
              for a in manifest["assets"])
    scenes = sum(bool(s.get("approved") and unchanged(s.get("animation", ""), s.get("animation_sha256", "")))
                 for s in manifest["scenes"])
    render = load_json(base / "exports/render.json", {})
    rendered = bool(unchanged("exports/episode.mp4", render.get("episode_sha256", ""))
                    and unchanged("episode.json", render.get("manifest_sha256", "")))
    promo = load_json(base / "exports/promo.json", {})
    short = bool(rendered and promo.get("source_sha256") == render.get("episode_sha256")
                 and unchanged("exports/promo-short.mp4", promo.get("short_sha256", "")))
    report = {"code": manifest["code"], "screenplay_reviewed": bool(manifest.get("screenplay_approved")),
              "artwork": {"reviewed": art, "required": len(manifest["assets"])},
              "animation": {"reviewed": scenes, "required": len(manifest["scenes"])},
              "dialogue_drafts_present": (base / "audio/dialogue-cues.json").is_file(),
              "episode_rendered_current": rendered, "companion_short_current": short,
              "publication_approved": False, "channel_authorization": "not verified"}
    if short:
        from .cartoon_publish import verify_approval
        try:
            verify_approval(base)
            report["publication_approved"] = True
        except (ValueError, OSError):
            pass
    return report


def artwork_batch(manifest: dict, base: Path, category: str, device: str) -> dict:
    from .cartoon_artwork import generation_plan, generate
    results = {"generated": [], "held": [], "locked": []}
    for asset in manifest["assets"]:
        if category != "all" and asset["category"] != category:
            continue
        if asset.get("approved"):
            results["locked"].append(asset["id"])
            continue
        try:
            generation_plan(manifest, base, asset["id"])
        except ValueError as exc:
            results["held"].append({"id": asset["id"], "reason": str(exc)})
            continue
        generate(manifest, base, asset["id"], device=device)
        results["generated"].append(asset["id"])
        save_json(base / "artwork-batch.json", results)
    save_json(base / "artwork-batch.json", results)
    return results


def finish(manifest: dict, base: Path) -> dict:
    """Render and cut the actual source episode; never upload or grant approval."""
    episode = assemble(manifest, base)
    short = promotional_short(manifest, base)
    return {"episode": str(episode), "short": str(short), "publication": "awaiting manual review"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "status", "prepare", "music", "artwork", "voices", "animatic", "finish", "upload"])
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--code", default="S01E01")
    parser.add_argument("--category", choices=["all", "background", "character", "storyboard", "prop"], default="all")
    parser.add_argument("--device", choices=["auto", "cpu", "mps", "cuda"], default="auto")
    parser.add_argument("--enable-upload", action="store_true")
    args = parser.parse_args()
    if args.action == "init":
        initialize(args.workspace, args.code)
        print("Christmas screenplay workspace created; artwork and animation await review.")
        return
    manifest = load_json(args.workspace / "episode.json")
    if not manifest:
        parser.error("Initialize a workspace or extract an exported studio ZIP first.")
    if args.action == "status":
        result = readiness(manifest, args.workspace)
    elif args.action == "prepare":
        prepare(manifest, args.workspace)
        if manifest.get("campaign") == "christmas-2026":
            from .cartoon_music import attach
            attach(manifest, args.workspace)
        else:
            draft_instrumental(args.workspace)
        result = {"prepared": True, "music": "Christmas stems attached as unapproved timing drafts; synthetic wordless choir, not real children"}
    elif args.action == "music":
        from .cartoon_music import attach
        attach(manifest, args.workspace)
        result = {"music": "Original backing and synthetic wordless choir attached at 0s and 270s; review before publication"}
    elif args.action == "artwork":
        result = artwork_batch(manifest, args.workspace, args.category, args.device)
    elif args.action == "voices":
        draft_dialogue(manifest, args.workspace)
        result = {"dialogue": "temporary local speech; review timing and performances"}
    elif args.action == "animatic":
        result = {"animatic": str(render_animatic(manifest, args.workspace)), "animation": "storyboard only"}
    elif args.action == "finish":
        result = finish(manifest, args.workspace)
    else:
        from .cartoon_publish import publish
        result = publish(args.workspace, args.enable_upload)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()