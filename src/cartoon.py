"""Validate the separate cartoon setup; never render or upload a cartoon automatically."""
from __future__ import annotations

from .util import ROOT, load_json

BASE = ROOT / "channels" / "pipnpop"


def validate_directory(cfg: dict, manifest: dict) -> list[str]:
    errors = []
    if cfg.get("production_mode") != "approved_2d_episode":
        errors.append("Cartoons must use approved 2D episodes, not the Shorts renderer.")
    if cfg.get("made_for_kids") is not True:
        errors.append("Children's episodes must be marked made for kids.")
    if cfg.get("target_duration_seconds") != 300:
        errors.append("Episodes target five minutes (300 seconds).")
    if cfg.get("season_count") != 50:
        errors.append("The directory supports seasons 1 through 50.")
    if cfg.get("default_episodes_per_season") != 12:
        errors.append("Normal seasons contain 12 episodes.")
    if cfg.get("allowed_episodes_per_season") != [12, 15, 22]:
        errors.append("Only 12, 15 or 22 episodes are allowed per season.")
    seen = set()
    for season in manifest.get("seasons", []):
        number = season["season"]
        episodes = season["episodes"]
        if not 1 <= number <= 50 or len(episodes) not in [12, 15, 22]:
            errors.append("Invalid season number or episode count.")
        if season.get("episode_count") != len(episodes):
            errors.append("Episode count does not match the directory.")
        for index, episode in enumerate(episodes, 1):
            code = f"S{number:02d}E{index:02d}"
            expected = f"Pip & Pop! 🌟 {code}: {episode['title']} | Cartoon for Kids"
            if episode.get("code") != code or episode.get("youtube_title") != expected:
                errors.append(f"Incorrect episode naming: {code}.")
            if code in seen:
                errors.append(f"Duplicate episode: {code}.")
            seen.add(code)
            if len(expected) > 100:
                errors.append(f"Title exceeds YouTube's limit: {code}.")
            if episode.get("hashtags", [])[:3] != ["#PipAndPop", "#KidsCartoon", f"#{code}"]:
                errors.append(f"Incorrect episode hashtags: {code}.")
    if not seen:
        errors.append("No episodes in the directory.")
    return errors


def main() -> None:
    cfg = load_json(BASE / "config.json", {})
    manifest = load_json(BASE / "episodes.json", {})
    errors = validate_directory(cfg, manifest)
    if errors:
        raise RuntimeError("; ".join(errors))
    print("Pip & Pop directory validated. Publishing remains disabled.")
    print("No episode rendered or uploaded. Separate authorization and approved animation are still required.")


if __name__ == "__main__":
    main()