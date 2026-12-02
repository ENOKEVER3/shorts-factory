"""python -m channels.pipnpop.animation_engine.cli plan|export|validate"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from . import jobs, models, review, shots

def cmd_plan(args: argparse.Namespace) -> int:
    ep = json.loads((jobs.PIPNPOP / "production" / args.episode / "episode.json").read_text())
    scene = next((s for s in ep["scenes"] if s["id"] == args.scene), None)
    if not scene:
        sys.stderr.write(f"Scene {args.scene} not found in {args.episode}\n"); return 1
    clip_len = models.clip_seconds(args.model)
    plan = shots.plan_scene(scene, clip_len)
    print(f"Planned {len(plan)} shots for {scene['id']} ({scene['duration']}s, max clip {clip_len}s):")
    for s in plan:
        chars = ", ".join(s["characters"]) or "none"
        spk = f" speaking: {s['speaking']}" if s["speaking"] else ""
        print(f"  [{s['start']:5.1f}s - {s['end']:5.1f}s] ({s['duration']:.1f}s) chars: {chars}{spk}")
    return 0

def cmd_export(args: argparse.Namespace) -> int:
    ep = json.loads((jobs.PIPNPOP / "production" / args.episode / "episode.json").read_text())
    job = jobs.build_job(ep, [args.scene], model=args.model)
    out = jobs.export_job(job, args.episode)
    print(f"Exported render job ({len(job['shots'])} shots) -> {out}")
    return 0

def cmd_validate(args: argparse.Namespace) -> int:
    p = Path(args.job_file)
    if not p.is_file():
        sys.stderr.write(f"Job file not found: {p}\n"); return 1
    issues = jobs.validate(json.loads(p.read_text()))
    for iss in issues:
        print(f"  * {iss}")
    return 0

def main() -> None:
    ap = argparse.ArgumentParser(prog="animation_engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--episode", default="S01E01"); p.add_argument("--scene", default="scene_02"); p.add_argument("--model", default="ltx-video-2b-distilled"); p.set_defaults(func=cmd_plan)
    e = sub.add_parser("export"); e.add_argument("--episode", default="S01E01"); e.add_argument("--scene", default="scene_02"); e.add_argument("--model", default="ltx-video-2b-distilled"); e.set_defaults(func=cmd_export)
    v = sub.add_parser("validate"); v.add_argument("job_file"); v.set_defaults(func=cmd_validate)
    args = ap.parse_args(); sys.exit(args.func(args))

if __name__ == "__main__":
    main()
